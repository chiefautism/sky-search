"""Multi-archive prior-art and sanity vetting for a sky coordinate (ICRS)."""

from __future__ import annotations

import concurrent.futures
import csv
import io
import statistics
import urllib.request
from typing import Any

from .archives import (
    ESA_GAIA_SYNC,
    IRSA_TAP_SYNC,
    SIMBAD_CFA_TAP,
    USER_AGENT,
    ZTF_LC_API,
    tap_sync_csv,
    vizier_cfa_cone,
)
from .astrometry import propagate_epoch, sep_arcsec


def check_target(ra_deg: float, dec_deg: float, radius_arcsec: float = 10.0) -> dict[str, Any]:
    """Run an end-to-end parallel multi-archive sanity & prior-art check around ``(ra_deg, dec_deg)``."""
    report: dict[str, Any] = {
        "query": {"ra_deg": ra_deg, "dec_deg": dec_deg, "radius_arcsec": radius_arcsec}
    }
    rad_deg = radius_arcsec / 3600.0

    def _gaia_and_wise() -> tuple[dict[str, Any], dict[str, Any]]:
        pmra, pmdec, ref_ep = 0.0, 0.0, 2017.5
        ra_ref, dec_ref = ra_deg, dec_deg
        try:
            q_gaia = f"""
            SELECT TOP 15 source_id, ra, dec, ref_epoch, parallax, parallax_error,
                   parallax_over_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp
            FROM gaiadr4.gaia_source
            WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.6f}, {dec_deg:.6f}, {rad_deg:.6f}))
            """
            grows = tap_sync_csv(ESA_GAIA_SYNC, q_gaia, timeout=20, retries=2)
            for r in grows:
                r["_sep"] = sep_arcsec(ra_deg, dec_deg, float(r["ra"]), float(r["dec"]))
            grows.sort(key=lambda r: r["_sep"])
            if grows:
                t = grows[0]
                pmra = float(t["pmra"] or 0.0)
                pmdec = float(t["pmdec"] or 0.0)
                ref_ep = float(t["ref_epoch"] or 2017.5)
                plx = float(t["parallax"]) if t["parallax"] else None
                ra_ref, dec_ref = float(t["ra"]), float(t["dec"])
                gaia_res: dict[str, Any] = {
                    "source_id": t["source_id"],
                    "sep_arcsec": round(t["_sep"], 3),
                    "ra": ra_ref,
                    "dec": dec_ref,
                    "ref_epoch": ref_ep,
                    "parallax_mas": round(plx, 3) if plx is not None else None,
                    "d_pc": round(1000.0 / plx, 2) if plx and plx > 0 else None,
                    "pmra_mas_yr": round(pmra, 2),
                    "pmdec_mas_yr": round(pmdec, 2),
                    "ruwe": round(float(t["ruwe"]), 3) if t["ruwe"] else None,
                    "G": round(float(t["phot_g_mean_mag"]), 3) if t["phot_g_mean_mag"] else None,
                    "bp_rp": round(float(t["bp_rp"]), 3) if t["bp_rp"] else None,
                    "neighbors_in_cone": len(grows) - 1,
                }
            else:
                gaia_res = {"match": None, "neighbors_in_cone": 0}
        except Exception as exc:
            gaia_res = {"error": str(exc)}

        ra_2010, dec_2010 = propagate_epoch(ra_ref, dec_ref, pmra, pmdec, ref_ep, 2010.5)
        try:
            q_wise = f"""
            SELECT TOP 5 designation, ra, dec, w1mpro, w1sigmpro, w1snr, w1rchi2,
                   w2mpro, w2sigmpro, w2snr, w2rchi2, w3mpro, w3snr, w4mpro, w4snr,
                   cc_flags, ph_qual, ext_flg, nb
            FROM allwise_p3as_psd
            WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', {ra_2010:.6f}, {dec_2010:.6f}, 0.002)) = 1
            """
            wrows = tap_sync_csv(IRSA_TAP_SYNC, q_wise, timeout=20, retries=2)
            for wr in wrows:
                wr["_sep"] = sep_arcsec(ra_2010, dec_2010, float(wr["ra"]), float(wr["dec"]))
            wrows.sort(key=lambda r: r["_sep"])
            if wrows:
                w = wrows[0]
                w1 = float(w["w1mpro"]) if w["w1mpro"] else None
                w2 = float(w["w2mpro"]) if w["w2mpro"] else None
                wise_res: dict[str, Any] = {
                    "designation": w["designation"],
                    "sep_propagated_2010_arcsec": round(w["_sep"], 3),
                    "W1": w1,
                    "W1snr": float(w["w1snr"]) if w["w1snr"] else None,
                    "W2": w2,
                    "W2snr": float(w["w2snr"]) if w["w2snr"] else None,
                    "W1_W2": round(w1 - w2, 3) if w1 is not None and w2 is not None else None,
                    "W3": float(w["w3mpro"]) if w["w3mpro"] else None,
                    "W3snr": float(w["w3snr"]) if w["w3snr"] else None,
                    "W4": float(w["w4mpro"]) if w["w4mpro"] else None,
                    "W4snr": float(w["w4snr"]) if w["w4snr"] else None,
                    "cc_flags": w["cc_flags"],
                    "ph_qual": w["ph_qual"],
                    "ext_flg": w["ext_flg"],
                }
            else:
                wise_res = {"match": None}
        except Exception as exc:
            wise_res = {"error": str(exc)}
        return gaia_res, wise_res

    def _simbad() -> dict[str, Any]:
        try:
            q_sim = f"""
            SELECT TOP 3 main_id, otype, otype_txt, nbref,
                   DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_deg:.6f}, {dec_deg:.6f})) * 3600.0 AS dist_arcsec
            FROM basic
            WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.6f}, {dec_deg:.6f}, {rad_deg:.6f})) = 1
            ORDER BY dist_arcsec ASC
            """
            srows = tap_sync_csv(SIMBAD_CFA_TAP, q_sim, timeout=18, retries=2)
            if not srows:
                return {"match": None}
            s = srows[0]
            return {
                "main_id": s["main_id"],
                "otype": s.get("otype"),
                "otype_txt": s.get("otype_txt"),
                "nbref": int(s["nbref"]) if s.get("nbref") else 0,
                "sep_arcsec": round(float(s["dist_arcsec"]), 2),
            }
        except Exception as exc:
            return {"error": str(exc)}

    def _vizier_one(cat: str, rad: float) -> dict[str, Any]:
        try:
            rows = vizier_cfa_cone(cat, ra_deg, dec_deg, radius_arcsec=rad, max_rows=3, timeout=15)
            return {"count": len(rows), "sample": rows[0] if rows else None}
        except Exception as exc:
            return {"error": str(exc)}

    def _spherex() -> Any:
        try:
            q_spx = f"""
            SELECT COUNT(*) AS n_frames
            FROM spherex.obscore
            WHERE CONTAINS(POINT('ICRS', {ra_deg:.6f}, {dec_deg:.6f}), s_region) = 1
            """
            spx = tap_sync_csv(IRSA_TAP_SYNC, q_spx, timeout=18, retries=2)
            return int(spx[0]["n_frames"]) if spx else 0
        except Exception as exc:
            return {"error": str(exc)}

    def _ztf() -> dict[str, Any]:
        try:
            ztf_url = f"{ZTF_LC_API}?POS=CIRCLE+{ra_deg:.6f}+{dec_deg:.6f}+0.0006&BAD_CATFLAGS_MASK=32768&FORMAT=CSV"
            req = urllib.request.Request(ztf_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=20) as resp:
                zrows = list(csv.DictReader(io.StringIO(resp.read().decode("utf-8", errors="replace"))))
            z_summary: dict[str, Any] = {"total_epochs": len(zrows)}
            for filt in ("zg", "zr", "zi"):
                mags = [float(r["mag"]) for r in zrows if r.get("filtercode") == filt and r.get("mag")]
                if mags:
                    z_summary[filt] = {
                        "n": len(mags),
                        "median": round(statistics.median(mags), 3),
                        "stdev": round(statistics.stdev(mags), 3) if len(mags) > 1 else 0.0,
                    }
            return z_summary
        except Exception as exc:
            return {"error": str(exc)}

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        f_gw = pool.submit(_gaia_and_wise)
        f_sim = pool.submit(_simbad)
        f_spx = pool.submit(_spherex)
        f_ztf = pool.submit(_ztf)
        f_viz = {
            key: pool.submit(_vizier_one, cat, rad)
            for key, cat, rad in [
                ("vsx", "B/vsx/vsx", 6.0),
                ("first_radio", "VIII/92/first14", 8.0),
                ("nvss_radio", "VIII/65/nvss", 15.0),
                ("catwise2020", "II/365/catwise", 4.0),
                ("milliquas", "VII/294/catalog", 5.0),
                ("erosita_erass1", "J/A+A/682/A34/erass1-m", 8.0),
            ]
        }

        report["gaia_dr4"], report["allwise"] = f_gw.result()
        report["simbad"] = f_sim.result()
        viz = {k: fut.result() for k, fut in f_viz.items()}
        if dec_deg < -10.5 and isinstance(viz.get("first_radio"), dict):
            viz["first_radio"]["footprint_note"] = "outside_typical_first_footprint_dec_lt_-10.5"
        if dec_deg < -40.0 and isinstance(viz.get("nvss_radio"), dict):
            viz["nvss_radio"]["footprint_note"] = "outside_nvss_footprint_dec_lt_-40"
        report["vizier"] = viz
        report["spherex_dr1_frames"] = f_spx.result()
        report["ztf"] = f_ztf.result()

    return report
