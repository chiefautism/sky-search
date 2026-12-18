"""Unified command-line interface for sky-search."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from typing import Sequence

from .cutouts import download_cutouts, measure_ls_dr10_griz_centroids
from .neowise import analyze_neowise
from .prior_art import check_target
from .scan import run_dusty_wd_scan
from .spherex import extract_spherex_spectrum

CONFIG_TEMPLATE = """run_id: {run_id}
created_utc: "{created_utc}"
hypothesis: >-
  Describe the exact target class, sky footprint, and physical anomaly you are searching for.
blind_spot: >-
  Explain why previous automated survey pipelines may have missed this population.
surveys:
  primary_astrometry: "ESA Gaia DR4 (gaiadr4.gaia_source)"
  primary_ir: "NASA IRSA AllWISE / NEOWISE-R / SPHEREx DR1"
  optical_vetting: "Legacy Survey DR10 (image + residual + griz FITS), ZTF"
selection_cuts:
  parallax_over_error_min: 10.0
  ruwe_max: 1.25
  galactic_lat_abs_min: 20.0
smoke_test_targets:
  - name: "Known object of exact same class in same survey"
    ra_deg: 0.0
    dec_deg: 0.0
"""


def _cmd_init_run(args: argparse.Namespace) -> int:
    run_dir = os.path.join(args.root, args.run_id)
    for sub in ("data", "calibration", "candidates", "skydex"):
        os.makedirs(os.path.join(run_dir, sub), exist_ok=True)
    cfg_path = os.path.join(run_dir, "config.yaml")
    if not os.path.exists(cfg_path):
        with open(cfg_path, "w", encoding="utf-8") as fp:
            fp.write(
                CONFIG_TEMPLATE.format(
                    run_id=args.run_id,
                    created_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                )
            )
    print(f"Initialized 7-Gate run directory: {run_dir}")
    print(f"  Locked config template: {cfg_path}")
    return 0


def _cmd_check(args: argparse.Namespace) -> int:
    rep = check_target(args.ra, args.dec, radius_arcsec=args.radius)
    print(json.dumps(rep, indent=2))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fp:
            json.dump(rep, fp, indent=2)
    return 0


def _cmd_cutouts(args: argparse.Namespace) -> int:
    saved = download_cutouts(args.ra, args.dec, args.out, prefix=args.prefix)
    res: dict[str, object] = {"cutouts": saved}
    if not args.no_fits:
        try:
            res["ls_dr10_griz_fits"] = measure_ls_dr10_griz_centroids(args.ra, args.dec)
        except Exception as exc:
            res["ls_dr10_griz_fits"] = {"error": str(exc)}
    print(json.dumps(res, indent=2))
    return 0


def _cmd_neowise(args: argparse.Namespace) -> int:
    rep = analyze_neowise(
        args.ra,
        args.dec,
        ref_epoch=args.epoch,
        pmra_gaia=args.pmra,
        pmdec_gaia=args.pmdec,
        radius_arcsec=args.radius,
    )
    print(json.dumps(rep, indent=2))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fp:
            json.dump(rep, fp, indent=2)
    return 0


def _cmd_scan(args: argparse.Namespace) -> int:
    rep = run_dusty_wd_scan(args.out, dmax_pc=args.dmax, min_abs_b=args.min_b)
    print(f"Scan complete ({rep['preset']}): {rep['n_parent_trials']} parent WDs -> {rep['n_clean_matched']} clean AllWISE matches")
    print(f"Model MAD: G-W1={rep['mad']['G_W1']} | G-W2={rep['mad']['G_W2']} | W1-W2={rep['mad']['W1_W2']}")
    print(f"Gate 3 blind smoke recoveries: {[x['name'] for x in rep['gate3_smoke_recovered']]}")
    print(f"Gate 4 negative-tail false alarms: {rep['negative_tail_false_alarms']} / {rep['n_clean_matched']}")
    print(f"Survivors ({len(rep['survivors'])} total; {rep['empirical_annulus_1_2_arcsec_blends']} empirical 1-2\" bg blends):")
    for i, r in enumerate(rep["survivors"][:15], 1):
        print(
            f"  {i:2d}. {r['wise_designation']} | Gaia {r['gaia_id']} | d={r['d_pc']:5.1f}pc | "
            f"W1-W2={r['W1_W2']:+5.2f} | zW2={r['z_W2']:5.1f}s | sep={r['sep_arcsec']:.2f}\" | "
            f"exp_bg={r['empirical_expected_bg_blends_in_sep']:.3f}"
        )
    print(f"\nFull report saved to {os.path.join(args.out, 'scan_report.json')}")
    return 0


def _cmd_spherex(args: argparse.Namespace) -> int:
    rep = extract_spherex_spectrum(
        args.ra,
        args.dec,
        per_band=args.per_band,
        max_workers=args.workers,
        ap_radius_px=args.ap_radius,
    )
    print(
        f"SPHEREx DR1/QR3 ({rep['extracted_frames']}/{rep['total_obscore_frames']} frames, 0 bytes FITS on disk):"
    )
    print("Band |  Range (um) |  N | Raw (mJy) | PSF-Corr (mJy)   |  SNR")
    print("-" * 64)
    for b in rep["bands"]:
        print(
            f" {b['band']}  |  {b['wavelength_range_um']}  | {b['n_frames']:2d} | "
            f"{b['raw_flux_mjy']:+9.4f} | {b['ap_corr_flux_mjy']:+7.4f} ± {b['err_mjy']:6.4f} | {b['snr']:+5.1f}"
        )
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fp:
            json.dump(rep, fp, indent=2)
        print(f"\nSaved full JSON to {args.out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="sky-search",
        description="Open-source archival astronomy discovery & adversarial vetting CLI.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init-run", help="Scaffold a pre-registered 7-Gate run directory")
    p_init.add_argument("run_id", help="Run identifier (e.g. run_001_dusty_wds)")
    p_init.add_argument("--root", default="runs", help="Parent directory for runs (default: runs)")
    p_init.set_defaults(func=_cmd_init_run)

    p_chk = sub.add_parser("check", help="Run multi-archive sanity & prior-art check on (RA, Dec)")
    p_chk.add_argument("ra", type=float, help="ICRS Right Ascension (degrees)")
    p_chk.add_argument("dec", type=float, help="ICRS Declination (degrees)")
    p_chk.add_argument("--radius", type=float, default=10.0, help="Cone radius in arcsec (default: 10)")
    p_chk.add_argument("--out", help="Optional path to save JSON report")
    p_chk.set_defaults(func=_cmd_check)

    p_cut = sub.add_parser("cutouts", help="Download LS DR10/unWISE cutouts and measure g-vs-z FITS centroids")
    p_cut.add_argument("ra", type=float, help="ICRS Right Ascension (degrees)")
    p_cut.add_argument("dec", type=float, help="ICRS Declination (degrees)")
    p_cut.add_argument("--out", default="cutouts", help="Output directory for JPEG cutouts")
    p_cut.add_argument("--prefix", default="target", help="Filename prefix")
    p_cut.add_argument("--no-fits", action="store_true", help="Skip g-vs-z FITS centroid measurement")
    p_cut.set_defaults(func=_cmd_cutouts)

    p_neo = sub.add_parser("neowise", help="Run 10-year NEOWISE-R light-curve & co-movement analysis (IRSA async)")
    p_neo.add_argument("ra", type=float, help="ICRS Right Ascension (degrees)")
    p_neo.add_argument("dec", type=float, help="ICRS Declination (degrees)")
    p_neo.add_argument("--epoch", type=float, default=2017.5, help="Reference epoch (default: 2017.5 Gaia DR4)")
    p_neo.add_argument("--pmra", type=float, default=None, help="Gaia pmRA (mas/yr) for co-movement chi2")
    p_neo.add_argument("--pmdec", type=float, default=None, help="Gaia pmDec (mas/yr) for co-movement chi2")
    p_neo.add_argument("--radius", type=float, default=3.6, help="Cone radius in arcsec (default: 3.6)")
    p_neo.add_argument("--out", help="Optional path to save JSON report")
    p_neo.set_defaults(func=_cmd_neowise)

    p_scan = sub.add_parser("scan", help="Run end-to-end discovery scan (Gate 2-5 + Gate 3/4 + trials-factor)")
    p_scan.add_argument("--preset", default="dusty-wds", choices=["dusty-wds"], help="Discovery scan preset")
    p_scan.add_argument("--dmax", type=float, default=125.0, help="Max distance in pc (default: 125)")
    p_scan.add_argument("--min-b", type=float, default=20.0, help="Min |galactic latitude| in deg (default: 20)")
    p_scan.add_argument("--out", default="runs/scan_dusty_wds", help="Output directory for cached data & report")
    p_scan.set_defaults(func=_cmd_scan)

    p_spx = sub.add_parser("spherex", help="Stream SPHEREx DR1/QR3 0.75-5.01 um spectrum in RAM (zero disk FITS)")
    p_spx.add_argument("ra", type=float, help="ICRS Right Ascension (degrees)")
    p_spx.add_argument("dec", type=float, help="ICRS Declination (degrees)")
    p_spx.add_argument("--per-band", type=int, default=10, help="Frames per detector band D1-D6 (default: 10)")
    p_spx.add_argument("--workers", type=int, default=10, help="Parallel download threads (default: 10)")
    p_spx.add_argument("--ap-radius", type=float, default=1.25, help="Aperture radius in SPHEREx pixels (default: 1.25)")
    p_spx.add_argument("--out", help="Optional path to save full JSON spectrum")
    p_spx.set_defaults(func=_cmd_spherex)

    return p


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
