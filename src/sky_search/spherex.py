"""Zero-disk-footprint in-memory SPHEREx DR1/QR3 (0.75-5.01 um) 6-band spectrum extractor."""

from __future__ import annotations

import concurrent.futures
import math
import re
import urllib.request
from typing import Any

import numpy as np

from .archives import IRSA_TAP_SYNC, USER_AGENT, tap_sync_csv

SPHEREX_BANDS = [
    ("D1", 0.93, "0.75-1.12"),
    ("D2", 1.37, "1.10-1.65"),
    ("D3", 2.03, "1.63-2.43"),
    ("D4", 3.12, "2.40-3.85"),
    ("D5", 4.12, "3.81-4.43"),
    ("D6", 4.71, "4.41-5.01"),
]


def parse_spherex_cutout_bytes(raw: bytes, ap_radius_px: float = 1.25) -> dict[str, Any] | None:
    """Parse a SPHEREx Level-2 MEF FITS cutout in RAM (no astropy required) and extract flux in mJy."""
    pos = 0
    hdus: dict[str, tuple[dict[str, str], bytes]] = {}
    while pos < len(raw):
        hdr_bytes = b""
        while pos < len(raw):
            blk = raw[pos : pos + 2880]
            pos += 2880
            hdr_bytes += blk
            if any(blk[i : i + 8] == b"END     " for i in range(0, 2880, 80)):
                break
        cards = [hdr_bytes[i : i + 80].decode("ascii", errors="ignore") for i in range(0, len(hdr_bytes), 80)]
        kv: dict[str, str] = {}
        for card in cards:
            if "=" in card[:10]:
                k = card[:8].strip()
                vp = card[10:]
                kv[k] = vp.split("'")[1].strip() if vp.lstrip().startswith("'") else vp.split("/")[0].strip()
        naxis = int(kv.get("NAXIS", 0))
        bitpix = int(kv.get("BITPIX", 8))
        dims = [int(kv.get(f"NAXIS{d}", 0)) for d in range(1, naxis + 1)]
        pcount = int(kv.get("PCOUNT", 0))
        gcount = int(kv.get("GCOUNT", 1))
        prod = 1
        for d in dims:
            prod *= d
        nbytes = (abs(bitpix) // 8) * gcount * (pcount + (prod if naxis else 0))
        padded = ((nbytes + 2879) // 2880) * 2880
        hdus[kv.get("EXTNAME", "PRIMARY")] = (kv, raw[pos : pos + nbytes])
        pos += padded

    if "IMAGE" not in hdus or "FLAGS" not in hdus or "VARIANCE" not in hdus or "ZODI" not in hdus:
        return None

    kv_img, b_img = hdus["IMAGE"]
    nx, ny = int(kv_img["NAXIS1"]), int(kv_img["NAXIS2"])
    if nx < 11 or ny < 11:
        return None
    img = np.frombuffer(b_img, dtype=">f4").reshape(ny, nx).astype(np.float64)
    flags = np.frombuffer(hdus["FLAGS"][1], dtype=">i4").reshape(ny, nx)
    var = np.frombuffer(hdus["VARIANCE"][1], dtype=">f4").reshape(ny, nx).astype(np.float64)
    zodi = np.frombuffer(hdus["ZODI"][1], dtype=">f4").reshape(ny, nx).astype(np.float64)

    pc11 = float(kv_img.get("PC1_1", kv_img.get("CD1_1", 6.2 / 3600.0)))
    pc12 = float(kv_img.get("PC1_2", kv_img.get("CD1_2", 0.0)))
    pc21 = float(kv_img.get("PC2_1", kv_img.get("CD2_1", 0.0)))
    pc22 = float(kv_img.get("PC2_2", kv_img.get("CD2_2", 6.2 / 3600.0)))
    pix_sr = abs(pc11 * pc22 - pc12 * pc21) * (math.pi / 180.0) ** 2

    cx, cy = (nx - 1) / 2.0, (ny - 1) / 2.0
    sub = img - zodi
    yy, xx = np.mgrid[0:ny, 0:nx]
    rr = np.hypot(xx - cx, yy - cy)
    good = np.isfinite(sub) & np.isfinite(var) & (var > 0) & ((flags & 0x0CFF) == 0)
    sky_mask = good & (rr >= 4.5) & (rr <= 8.5)
    ap_mask = good & (rr <= ap_radius_px)
    if int(sky_mask.sum()) < 15 or int(ap_mask.sum()) < 4:
        return None

    sky = float(np.median(sub[sky_mask]))
    flux_mjy = float(np.sum(sub[ap_mask] - sky) * pix_sr * 1e9)
    err_mjy = float(math.sqrt(np.sum(var[ap_mask])) * pix_sr * 1e9)
    sky_mad = float(1.4826 * np.median(np.abs(sub[sky_mask] - sky)) * pix_sr * 1e9)
    err_tot = math.hypot(err_mjy, sky_mad * math.sqrt(int(ap_mask.sum())))
    return {
        "flux_mjy": round(flux_mjy, 5),
        "err_mjy": round(err_tot, 5),
        "n_ap": int(ap_mask.sum()),
    }


def extract_spherex_spectrum(
    ra_deg: float,
    dec_deg: float,
    per_band: int = 10,
    max_workers: int = 10,
    ap_radius_px: float = 1.25,
) -> dict[str, Any]:
    """Stream SPHEREx DR1/QR3 cutouts in RAM across bands D1-D6 and return 6-band stacked fluxes."""
    q = f"""
    SELECT TOP 500 obs_id, em_min, em_max, t_min, access_url
    FROM spherex.obscore
    WHERE CONTAINS(POINT('ICRS', {ra_deg:.6f}, {dec_deg:.6f}), s_region) = 1
    ORDER BY em_min ASC
    """
    obscore = tap_sync_csv(IRSA_TAP_SYNC, q, timeout=45)
    by_band: dict[str, list[dict[str, str]]] = {}
    for row in obscore:
        m = re.search(r"/(D[1-6])$", row.get("access_url", ""))
        if m:
            by_band.setdefault(m.group(1), []).append(row)

    selected: list[dict[str, str]] = []
    for b in sorted(by_band):
        frames = by_band[b]
        frames.sort(key=lambda r: (0 if "spherex_dr1" in r["access_url"] else 1, float(r.get("t_min") or 0)))
        step = max(1, len(frames) // max(per_band, 1))
        for item in frames[::step][:per_band]:
            item["_band"] = b
            selected.append(item)

    def _fetch_one(row: dict[str, str]) -> dict[str, Any] | None:
        try:
            dl_req = urllib.request.Request(row["access_url"], headers={"User-Agent": USER_AGENT})
            dl_txt = urllib.request.urlopen(dl_req, timeout=25).read().decode("utf-8", errors="replace")
            m = re.search(r"<TD>(https://irsa\.ipac\.caltech\.edu/ibe/data/spherex/[^<]+\.fits)</TD>", dl_txt)
            if not m:
                return None
            cut_url = f"{m.group(1)}?center={ra_deg:.6f},{dec_deg:.6f}&size=2arcmin"
            raw = urllib.request.urlopen(
                urllib.request.Request(cut_url, headers={"User-Agent": USER_AGENT}), timeout=35
            ).read()
            res = parse_spherex_cutout_bytes(raw, ap_radius_px=ap_radius_px)
            if res:
                res["obs_id"] = row["obs_id"]
                res["band"] = row["_band"]
            return res
        except Exception:
            return None

    points: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        for res in pool.map(_fetch_one, selected):
            if res is not None:
                points.append(res)

    bands_summary: list[dict[str, Any]] = []
    for b, lam_c, rng in SPHEREX_BANDS:
        sub = [p for p in points if p["band"] == b]
        if not sub:
            continue
        fs = np.array([p["flux_mjy"] for p in sub], dtype=np.float64)
        es = np.array([p["err_mjy"] for p in sub], dtype=np.float64)
        w = 1.0 / (es**2)
        f_w = float(np.sum(w * fs) / np.sum(w))
        e_w = float(1.0 / math.sqrt(np.sum(w)))
        sem = float(np.std(fs, ddof=1) / math.sqrt(len(fs))) if len(fs) > 1 else e_w
        e_use = max(e_w, sem)
        bands_summary.append(
            {
                "band": b,
                "wavelength_range_um": rng,
                "center_um": lam_c,
                "n_frames": len(sub),
                "raw_flux_mjy": round(f_w, 4),
                "err_mjy": round(e_use, 4),
                "snr": round(f_w / max(e_use, 1e-9), 2),
            }
        )

    return {
        "ra_deg": ra_deg,
        "dec_deg": dec_deg,
        "total_obscore_frames": len(obscore),
        "extracted_frames": len(points),
        "ap_radius_px": ap_radius_px,
        "bands": bands_summary,
        "points": points,
    }
