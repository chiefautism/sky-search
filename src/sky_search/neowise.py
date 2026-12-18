"""10-year NEOWISE-R light-curve variability and astrometric co-movement fitter."""

from __future__ import annotations

import csv
import io
import math
import statistics
from typing import Any

import numpy as np

from .archives import IRSA_TAP_ASYNC, tap_async_csv


def analyze_neowise(
    ra_deg: float,
    dec_deg: float,
    ref_epoch: float = 2017.5,
    pmra_gaia: float | None = None,
    pmdec_gaia: float | None = None,
    radius_arcsec: float = 3.6,
) -> dict[str, Any]:
    """Fetch 10-year NEOWISE-R exposures via IRSA UWS async and test variability & co-movement."""
    rad_deg = radius_arcsec / 3600.0
    adql = f"""
    SELECT mjd, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro,
           qual_frame, qi_fact, saa_sep, moon_masked
    FROM neowiser_p1bs_psd
    WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', {ra_deg:.6f}, {dec_deg:.6f}, {rad_deg:.6f})) = 1
      AND qual_frame > 0 AND qi_fact > 0.5 AND saa_sep > 5
    """
    job_url, csv_text = tap_async_csv(IRSA_TAP_ASYNC, adql, max_wait=180)
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    if not rows:
        return {"irsa_job_url": job_url, "n_exposures": 0}

    mjds = np.array([float(r["mjd"]) for r in rows])
    yrs = 2000.0 + (mjds - 51544.5) / 365.25
    cosd = math.cos(math.radians(dec_deg))
    dra = (np.array([float(r["ra"]) for r in rows]) - ra_deg) * cosd * 3_600_000.0
    ddec = (np.array([float(r["dec"]) for r in rows]) - dec_deg) * 3_600_000.0

    w1s = [float(r["w1mpro"]) for r in rows if r.get("w1mpro")]
    w2s = [float(r["w2mpro"]) for r in rows if r.get("w2mpro")]

    out: dict[str, Any] = {
        "irsa_job_url": job_url,
        "n_exposures": len(rows),
        "baseline_years": round(float(yrs.max() - yrs.min()), 2),
        "mjd_range": [round(float(mjds.min()), 1), round(float(mjds.max()), 1)],
        "W1": {
            "n": len(w1s),
            "median": round(statistics.median(w1s), 3) if w1s else None,
            "stdev": round(statistics.stdev(w1s), 3) if len(w1s) > 1 else None,
        },
        "W2": {
            "n": len(w2s),
            "median": round(statistics.median(w2s), 3) if w2s else None,
            "stdev": round(statistics.stdev(w2s), 3) if len(w2s) > 1 else None,
        },
    }

    if len(rows) >= 6:
        t = yrs - ref_epoch
        A = np.vstack([np.ones_like(t), t]).T
        coef_ra, _, _, _ = np.linalg.lstsq(A, dra, rcond=None)
        coef_dec, _, _, _ = np.linalg.lstsq(A, ddec, rcond=None)
        res_ra = dra - A @ coef_ra
        res_dec = ddec - A @ coef_dec
        inv_ata = np.linalg.inv(A.T @ A)
        se_ra0, se_pmra = np.sqrt(np.diag(np.var(res_ra, ddof=2) * inv_ata))
        se_dec0, se_pmdec = np.sqrt(np.diag(np.var(res_dec, ddof=2) * inv_ata))

        astro: dict[str, Any] = {
            "ref_epoch": ref_epoch,
            "offset_mas": {
                "dRA": round(float(coef_ra[0]), 1),
                "se_dRA": round(float(se_ra0), 1),
                "dDec": round(float(coef_dec[0]), 1),
                "se_dDec": round(float(se_dec0), 1),
                "total_arcsec": round(math.hypot(float(coef_ra[0]), float(coef_dec[0])) / 1000.0, 4),
            },
            "fitted_pm_mas_yr": {
                "pmra": round(float(coef_ra[1]), 1),
                "se_pmra": round(float(se_pmra), 1),
                "pmdec": round(float(coef_dec[1]), 1),
                "se_pmdec": round(float(se_pmdec), 1),
            },
            "chi2_stationary_2dof": round(
                float((coef_ra[1] / se_pmra) ** 2 + (coef_dec[1] / se_pmdec) ** 2), 2
            ),
        }
        if pmra_gaia is not None and pmdec_gaia is not None:
            astro["chi2_comoving_2dof"] = round(
                float(((coef_ra[1] - pmra_gaia) / se_pmra) ** 2 + ((coef_dec[1] - pmdec_gaia) / se_pmdec) ** 2),
                2,
            )
        out["astrometry"] = astro

    return out
