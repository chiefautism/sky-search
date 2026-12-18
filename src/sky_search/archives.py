"""Resilient HTTP/TAP/UWS clients for public astronomy archives (stdlib only)."""

from __future__ import annotations

import csv
import io
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

USER_AGENT = "sky-search/0.1 (https://github.com/chiefautism/sky-search)"

ESA_GAIA_SYNC = "https://gea.esac.esa.int/tap-server/tap/sync"
ESA_GAIA_ASYNC = "https://gea.esac.esa.int/tap-server/tap/async"
IRSA_TAP_SYNC = "https://irsa.ipac.caltech.edu/TAP/sync"
IRSA_TAP_ASYNC = "https://irsa.ipac.caltech.edu/TAP/async"
SIMBAD_CFA_TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
VIZIER_CFA_ASU = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
ZTF_LC_API = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def tap_sync_csv(
    url: str,
    adql: str,
    timeout: int = 45,
    retries: int = 3,
) -> list[dict[str, str]]:
    """Run a synchronous IVOA TAP query requesting CSV output with retry/backoff."""
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}
    ).encode("utf-8")
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                text = resp.read().decode("utf-8", errors="replace")
            if text.lstrip().startswith("<?xml") and "ERROR" in text[:1200]:
                raise RuntimeError(f"TAP XML error from {url}: {text[:300]}")
            return list(csv.DictReader(io.StringIO(text)))
        except Exception as exc:
            last_err = exc
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"TAP query failed after {retries} attempts ({url}): {last_err}")


def tap_async_csv(
    url: str,
    adql: str,
    upload: tuple[str, bytes, str] | None = None,
    max_wait: int = 300,
    poll_sec: int = 4,
) -> tuple[str, str]:
    """Submit an IVOA UWS async TAP job (optionally with TAP_UPLOAD VOTable) and return (job_url, csv_text)."""
    opener = urllib.request.build_opener(_NoRedirect)
    fields: dict[str, str] = {
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "csv",
        "PHASE": "RUN",
        "QUERY": adql,
    }
    if upload is not None:
        table_name, vot_bytes, filename = upload
        fields["UPLOAD"] = f"{table_name},param:{table_name}"
        boundary = "----SkySearchTapUploadBoundary98765"
        parts: list[bytes] = []
        for k, v in fields.items():
            parts.extend(
                [
                    f"--{boundary}".encode(),
                    f'Content-Disposition: form-data; name="{k}"'.encode(),
                    b"",
                    v.encode("utf-8"),
                ]
            )
        parts.extend(
            [
                f"--{boundary}".encode(),
                f'Content-Disposition: form-data; name="{table_name}"; filename="{filename}"'.encode(),
                b"Content-Type: application/x-votable+xml",
                b"",
                vot_bytes,
                f"--{boundary}--".encode(),
                b"",
            ]
        )
        body = b"\r\n".join(parts)
        headers = {
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": USER_AGENT,
        }
    else:
        body = urllib.parse.urlencode(fields).encode("utf-8")
        headers = {"User-Agent": USER_AGENT}

    req = urllib.request.Request(url, data=body, headers=headers)
    try:
        resp = opener.open(req, timeout=90)
        job_url = resp.headers.get("Location") or resp.geturl()
    except urllib.error.HTTPError as exc:
        if exc.code in (301, 302, 303, 307, 308):
            job_url = exc.headers.get("Location")
        else:
            err_txt = exc.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"UWS submit HTTP {exc.code}: {err_txt}") from exc

    if not job_url:
        raise RuntimeError(f"No UWS Location returned by {url}")

    t0 = time.time()
    while time.time() - t0 < max_wait:
        phase_req = urllib.request.Request(f"{job_url}/phase", headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(phase_req, timeout=30) as r:
            phase = r.read().decode("utf-8", errors="replace").strip()
        if phase == "COMPLETED":
            res_req = urllib.request.Request(
                f"{job_url}/results/result", headers={"User-Agent": USER_AGENT}
            )
            with urllib.request.urlopen(res_req, timeout=180) as r2:
                return job_url, r2.read().decode("utf-8", errors="replace")
        if phase in ("ERROR", "ABORTED"):
            try:
                err = urllib.request.urlopen(f"{job_url}/error", timeout=20).read().decode()[:400]
            except Exception:
                err = "unknown"
            raise RuntimeError(f"UWS job {phase} ({job_url}): {err}")
        time.sleep(poll_sec)
    raise TimeoutError(f"UWS job timed out after {max_wait}s: {job_url}")


def vizier_cfa_cone(
    catalog: str,
    ra_deg: float,
    dec_deg: float,
    radius_arcsec: float = 6.0,
    max_rows: int = 5,
    timeout: int = 25,
) -> list[dict[str, str]]:
    """Query Harvard CfA VizieR ASU-TSV endpoint (faster and more reliable than CDS TAP)."""
    params = [
        ("-source", catalog),
        ("-c", f"{ra_deg:.6f} {dec_deg:+.6f}"),
        ("-c.rs", str(radius_arcsec)),
        ("-out.max", str(max_rows)),
    ]
    url = f"{VIZIER_CFA_ASU}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        txt = resp.read().decode("utf-8", errors="replace")
    lines = [ln for ln in txt.splitlines() if ln and not ln.startswith("#")]
    if len(lines) <= 3:
        return []
    hdr = [h.strip() for h in lines[0].split("\t")]
    return [dict(zip(hdr, [p.strip() for p in ln.split("\t")])) for ln in lines[3:]]


def build_votable_coords(
    rows: list[dict[str, Any]],
    id_col: str,
    ra_col: str,
    dec_col: str,
    table_name: str = "targets",
) -> bytes:
    """Serialize an ID + (RA, Dec) list into an IVOA VOTable 1.3 for IRSA TAP UPLOAD."""
    out = io.StringIO()
    out.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    out.write('<VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3">\n')
    out.write(f'<RESOURCE><TABLE name="{table_name}">\n')
    out.write(f'<FIELD name="{id_col}" datatype="char" arraysize="*"/>\n')
    out.write(f'<FIELD name="{ra_col}" datatype="double"/>\n')
    out.write(f'<FIELD name="{dec_col}" datatype="double"/>\n')
    out.write("<DATA><TABLEDATA>\n")
    for r in rows:
        out.write(f"<TR><TD>{r[id_col]}</TD><TD>{r[ra_col]}</TD><TD>{r[dec_col]}</TD></TR>\n")
    out.write("</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>\n")
    return out.getvalue().encode("utf-8")
