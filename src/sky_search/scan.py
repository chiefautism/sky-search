"""End-to-end archival discovery scan: catalog fetch -> IRSA TAP UPLOAD -> residual model -> Gate 3/4."""

from __future__ import annotations

import csv
import io
import json
import math
import os
import time
import urllib.parse
import urllib.request
from typing import Any

from .archives import (
    IRSA_TAP_ASYNC,
    USER_AGENT,
    VIZIER_CFA_ASU,
    build_votable_coords,
    tap_async_csv,
)
from .astrometry import propagate_epoch, sep_arcsec
from .residual import score_ir_excess

SMOKE_TEST_WDS = {
    "2660358032257156736": "G 29-38",
    "325899163483416704": "LSPM J0207+3331",
}


def fetch_nearby_white_dwarfs(
    out_csv: str,
    dmax_pc: float = 125.0,
    min_abs_b: float = 20.0,
    g_max: float = 19.5,
) -> list[dict[str, str]]:
    """Fetch high-confidence Gaia white dwarfs from VizieR J/MNRAS/508/3877/maincat (cached)."""
    if os.path.exists(out_csv) and os.path.getsize(out_csv) > 1000:
        with open(out_csv, "r", encoding="utf-8") as fp:
            return list(csv.DictReader(fp))

    plx_min = 1000.0 / dmax_pc
    params = [
        ("-source", "J/MNRAS/508/3877/maincat"),
        ("-out", "GaiaEDR3,RA_ICRS,DE_ICRS,GLON,GLAT,Plx,e_Plx,pmRA,pmDE,RUWE,Gmag,BPmag,RPmag,BP-RP,Pwd,TeffH"),
        ("-out.max", "50000"),
        ("Plx", f">={plx_min:.3f}"),
        ("Pwd", ">=0.90"),
        ("RUWE", "<=1.25"),
        ("Gmag", f"<={g_max:.2f}"),
    ]
    url = f"{VIZIER_CFA_ASU}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as resp:
        text = resp.read().decode("utf-8", errors="replace")

    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    hdr = [h.strip() for h in lines[0].split("\t")]
    kept: list[dict[str, str]] = []
    for ln in lines[3:]:
        parts = [p.strip() for p in ln.split("\t")]
        if len(parts) < len(hdr):
            continue
        row = dict(zip(hdr, parts))
        try:
            plx, e_plx, glat = float(row["Plx"]), float(row["e_Plx"]), float(row["GLAT"])
            if e_plx <= 0 or (plx / e_plx) < 10.0 or abs(glat) <= min_abs_b:
                continue
            kept.append(row)
        except Exception:
            continue

    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=hdr)
        w.writeheader()
        w.writerows(kept)
    return kept


def run_dusty_wd_scan(
    out_dir: str,
    dmax_pc: float = 125.0,
    min_abs_b: float = 20.0,
) -> dict[str, Any]:
    """Run full Gate 2 -> Gate 3 -> Gate 4 -> Gate 5 dusty white dwarf scan."""
    data_dir = os.path.join(out_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    # Gate 2a: parent WD catalog
    wd_csv = os.path.join(data_dir, f"parent_wds_{int(dmax_pc)}pc.csv")
    wds = fetch_nearby_white_dwarfs(wd_csv, dmax_pc=dmax_pc, min_abs_b=min_abs_b)
    n_parent = len(wds)

    wd_by_id: dict[str, dict[str, Any]] = {}
    upload_rows: list[dict[str, Any]] = []
    for r in wds:
        ra, dec = float(r["RA_ICRS"]), float(r["DE_ICRS"])
        pmra, pmdec = float(r["pmRA"] or 0.0), float(r["pmDE"] or 0.0)
        plx, g = float(r["Plx"]), float(r["Gmag"])
        ra10, dec10 = propagate_epoch(ra, dec, pmra, pmdec, 2016.0, 2010.5)
        rec = {
            "gaia_id": r["GaiaEDR3"],
            "ra": ra,
            "dec": dec,
            "ra_2010": ra10,
            "dec_2010": dec10,
            "d_pc": round(1000.0 / plx, 2),
            "G": g,
            "BP_RP": float(r["BP-RP"]),
            "M_G": round(g + 5.0 * math.log10(plx / 100.0), 4),
            "ruwe": float(r["RUWE"]),
        }
        wd_by_id[r["GaiaEDR3"]] = rec
        upload_rows.append({"gaia_id": r["GaiaEDR3"], "ra_2010": f"{ra10:.7f}", "dec_2010": f"{dec10:.7f}"})

    # Gate 2b: NASA IRSA TAP UPLOAD AllWISE cross-match (cached)
    wise_csv = os.path.join(data_dir, f"allwise_xmatch_{int(dmax_pc)}pc.csv")
    irsa_job_url = "cached"
    if not os.path.exists(wise_csv) or os.path.getsize(wise_csv) < 500:
        vot = build_votable_coords(upload_rows, "gaia_id", "ra_2010", "dec_2010", table_name="wds")
        adql = """
        SELECT w.gaia_id, a.designation, a.ra AS wise_ra, a.dec AS wise_dec,
               a.w1mpro, a.w1sigmpro, a.w1snr, a.w2mpro, a.w2sigmpro, a.w2snr,
               a.w3mpro, a.w3snr, a.cc_flags, a.ext_flg, a.nb
        FROM TAP_UPLOAD.wds AS w, allwise_p3as_psd AS a
        WHERE CONTAINS(POINT('J2000', a.ra, a.dec), CIRCLE('J2000', w.ra_2010, w.dec_2010, 0.0006944)) = 1
        """
        irsa_job_url, csv_text = tap_async_csv(
            IRSA_TAP_ASYNC, adql, upload=("wds", vot, "wds.xml"), max_wait=300
        )
        with open(wise_csv, "w", encoding="utf-8") as fp:
            fp.write(csv_text)

    # Join nearest AllWISE match per WD + apply locked hygiene cuts
    best_wise: dict[str, dict[str, Any]] = {}
    with open(wise_csv, "r", encoding="utf-8") as fp:
        for wr in csv.DictReader(fp):
            gid = wr["gaia_id"]
            if gid not in wd_by_id:
                continue
            wd = wd_by_id[gid]
            s = sep_arcsec(wd["ra_2010"], wd["dec_2010"], float(wr["wise_ra"]), float(wr["wise_dec"]))
            wr["_sep"] = s
            if gid not in best_wise or s < best_wise[gid]["_sep"]:
                best_wise[gid] = wr

    clean_joined: list[dict[str, Any]] = []
    for gid, wr in best_wise.items():
        try:
            w1, w1e, w1snr = float(wr["w1mpro"]), float(wr["w1sigmpro"]), float(wr["w1snr"])
            w2, w2e, w2snr = float(wr["w2mpro"]), float(wr["w2sigmpro"]), float(wr["w2snr"])
            ext = int(wr["ext_flg"]) if wr["ext_flg"] else 0
            cc = wr["cc_flags"] or "    "
        except Exception:
            continue
        if wr["_sep"] > 2.0 or cc[:2] != "00" or ext > 0 or w1snr < 7.0 or w2snr < 5.0:
            continue
        rec = dict(wd_by_id[gid])
        rec.update(
            {
                "wise_designation": wr["designation"],
                "sep_arcsec": round(wr["_sep"], 3),
                "W1": w1,
                "W1e": w1e,
                "W1snr": w1snr,
                "W2": w2,
                "W2e": w2e,
                "W2snr": w2snr,
                "W1_W2": round(w1 - w2, 3),
                "W3": float(wr["w3mpro"]) if wr["w3mpro"] else None,
                "W3snr": float(wr["w3snr"]) if wr["w3snr"] else 0.0,
            }
        )
        clean_joined.append(rec)

    # Gate 3/4/5: Contardo-Hogg residual model + Gate 4 injection-recovery + trials-factor
    scored = score_ir_excess(clean_joined, n_parent=n_parent)
    recovered_smoke = [
        {"name": SMOKE_TEST_WDS[r["gaia_id"]], "gaia_id": r["gaia_id"], "z_W2": r["z_W2"], "z_W12": r["z_W12"]}
        for r in scored["survivors"]
        if r["gaia_id"] in SMOKE_TEST_WDS
    ]

    report = {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "preset": "dusty-wds",
        "params": {"dmax_pc": dmax_pc, "min_abs_b": min_abs_b},
        "irsa_job_url": irsa_job_url,
        "gate3_smoke_recovered": recovered_smoke,
        **scored,
    }
    out_json = os.path.join(out_dir, "scan_report.json")
    with open(out_json, "w", encoding="utf-8") as fp:
        json.dump(report, fp, indent=2)
    return report
