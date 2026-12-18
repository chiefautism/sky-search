"""Legacy Survey DR10 / unWISE cutout downloader and g-vs-z FITS centroid/PSF checker."""

from __future__ import annotations

import math
import os
import urllib.request
from typing import Any

import numpy as np

from .archives import USER_AGENT


def download_cutouts(
    ra_deg: float,
    dec_deg: float,
    out_dir: str,
    prefix: str = "target",
    ra_wise: float | None = None,
    dec_wise: float | None = None,
) -> dict[str, str]:
    """Download Legacy Survey DR10 optical, LS DR10 model residual, and unWISE NEO7 JPEGs."""
    os.makedirs(out_dir, exist_ok=True)
    rw = ra_deg if ra_wise is None else ra_wise
    dw = dec_deg if dec_wise is None else dec_wise
    urls = {
        "ls_dr10": f"https://www.legacysurvey.org/viewer/jpeg-cutout?ra={ra_deg:.6f}&dec={dec_deg:.6f}&size=180&layer=ls-dr10&pixscale=0.262",
        "ls_dr10_resid": f"https://www.legacysurvey.org/viewer/jpeg-cutout?ra={ra_deg:.6f}&dec={dec_deg:.6f}&size=180&layer=ls-dr10-resid&pixscale=0.262",
        "unwise_neo7": f"https://www.legacysurvey.org/viewer/jpeg-cutout?ra={rw:.6f}&dec={dw:.6f}&size=120&layer=unwise-neo7&pixscale=0.5",
    }
    saved: dict[str, str] = {}
    for key, url in urls.items():
        path = os.path.join(out_dir, f"{prefix}_{key}.jpg")
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
        with open(path, "wb") as fp:
            fp.write(raw)
        saved[key] = path
    return saved


def measure_ls_dr10_griz_centroids(
    ra_deg: float,
    dec_deg: float,
    size_px: int = 64,
    pixscale: float = 0.262,
) -> dict[str, Any]:
    """Fetch Legacy Survey DR10 g,r,i,z FITS cube in RAM and measure AB mag, PSF width, and z-vs-g centroid shift."""
    url = (
        f"https://www.legacysurvey.org/viewer/fits-cutout?"
        f"ra={ra_deg:.6f}&dec={dec_deg:.6f}&size={size_px}&layer=ls-dr10&pixscale={pixscale}&bands=griz"
    )
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=35) as resp:
        raw = resp.read()

    hdr_end = raw.find(b"END" + b" " * 77)
    if hdr_end < 0:
        raise RuntimeError("Invalid FITS header returned by Legacy Survey cutout service")
    data_start = ((hdr_end + 80 + 2879) // 2880) * 2880
    n_pix = 4 * size_px * size_px
    cube = np.frombuffer(raw[data_start : data_start + n_pix * 4], dtype=">f4").reshape(
        4, size_px, size_px
    )

    bands = ("g", "r", "i", "z")
    cx0 = cy0 = size_px // 2
    yy, xx = np.mgrid[0:size_px, 0:size_px]
    rr = np.hypot(xx - cx0, yy - cy0)
    mask_ap = rr <= 6.0
    mask_sky = (rr >= 12.0) & (rr <= 22.0)

    out: dict[str, Any] = {"bands": {}}
    for bi, band in enumerate(bands):
        img = cube[bi].astype(np.float64)
        sky = float(np.median(img[mask_sky]))
        sub = img - sky
        box = np.maximum(sub[cy0 - 4 : cy0 + 5, cx0 - 4 : cx0 + 5], 0.0)
        by, bx = np.mgrid[cy0 - 4 : cy0 + 5, cx0 - 4 : cx0 + 5]
        tot = float(box.sum())
        if tot <= 0:
            out["bands"][band] = {"detected": False}
            continue
        xc = float((bx * box).sum() / tot)
        yc = float((by * box).sum() / tot)
        rms_arcsec = math.sqrt(float((((bx - xc) ** 2 + (by - yc) ** 2) * box).sum() / tot)) * pixscale
        flux_nmgy = float(sub[mask_ap].sum())
        ab_mag = 22.5 - 2.5 * math.log10(max(flux_nmgy, 1e-6))
        out["bands"][band] = {
            "detected": True,
            "ab_mag": round(ab_mag, 3),
            "flux_nmgy": round(flux_nmgy, 3),
            "centroid_px": [round(xc, 3), round(yc, 3)],
            "rms_radius_arcsec": round(rms_arcsec, 3),
        }

    g_b, z_b = out["bands"].get("g", {}), out["bands"].get("z", {})
    if g_b.get("detected") and z_b.get("detected"):
        dx = (z_b["centroid_px"][0] - g_b["centroid_px"][0]) * pixscale
        dy = (z_b["centroid_px"][1] - g_b["centroid_px"][1]) * pixscale
        out["z_minus_g_shift_arcsec"] = {
            "dx": round(dx, 3),
            "dy_north": round(dy, 3),
            "total": round(math.hypot(dx, dy), 3),
        }
    return out
