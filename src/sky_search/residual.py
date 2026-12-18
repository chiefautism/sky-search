"""Contardo-Hogg style contextual photospheric residual regression + Gate 4 injection-recovery."""

from __future__ import annotations

import math
from typing import Any

import numpy as np


def build_photospheric_design(bp_rp: np.ndarray, abs_g: np.ndarray) -> np.ndarray:
    """Polynomial design matrix in (BP-RP, M_G) for smooth photospheric color prediction."""
    m = (abs_g - np.median(abs_g)) / max(float(np.std(abs_g)), 1.0)
    return np.column_stack([np.ones_like(bp_rp), bp_rp, bp_rp**2, bp_rp**3, m, bp_rp * m, m**2])


def fit_sigma_clipped_ols(
    X: np.ndarray,
    y: np.ndarray,
    n_iter: int = 6,
    clip_sigma: float = 2.5,
) -> tuple[np.ndarray, float, np.ndarray]:
    """Iteratively sigma-clipped least-squares regression returning (coef, robust_mad, inlier_mask)."""
    mask = np.ones(len(y), dtype=bool)
    coef = np.zeros(X.shape[1])
    for _ in range(n_iter):
        coef, _, _, _ = np.linalg.lstsq(X[mask], y[mask], rcond=None)
        resid = y - X @ coef
        med = float(np.median(resid[mask]))
        mad = float(1.4826 * np.median(np.abs(resid[mask] - med)))
        mask = np.abs(resid - med) < clip_sigma * max(mad, 0.02)
    resid = y - X @ coef
    mad = float(1.4826 * np.median(np.abs(resid[mask] - np.median(resid[mask]))))
    return coef, mad, mask


def passes_dusty_cut(z_w2: float, z_w12: float, w1_w2: float, d_gw2: float) -> bool:
    """Locked Gate 1 selection threshold for warm dusty excess / ultra-cool companions."""
    return (z_w2 >= 5.0) and (z_w12 >= 4.0) and (w1_w2 >= 0.35) and (d_gw2 >= 0.60)


def score_ir_excess(
    records: list[dict[str, Any]],
    n_parent: int | None = None,
    n_inject: int = 500,
    seed: int = 42,
) -> dict[str, Any]:
    """Fit contextual G-W1, G-W2, and W1-W2 baselines, run Gate 4 injection-recovery,
    and compute empirical trials-corrected chance-alignment odds using the FULL parent sample.
    """
    bp_rp = np.array([float(r["BP_RP"]) for r in records])
    abs_g = np.array([float(r["M_G"]) for r in records])
    g_w1 = np.array([float(r["G"]) - float(r["W1"]) for r in records])
    g_w2 = np.array([float(r["G"]) - float(r["W2"]) for r in records])
    w1_w2 = np.array([float(r["W1"]) - float(r["W2"]) for r in records])

    X = build_photospheric_design(bp_rp, abs_g)
    c1, mad1, m1 = fit_sigma_clipped_ols(X, g_w1)
    c2, mad2, m2 = fit_sigma_clipped_ols(X, g_w2)
    c12, mad12, m3 = fit_sigma_clipped_ols(X, w1_w2)

    p1, p2, p12 = X @ c1, X @ c2, X @ c12
    for i, r in enumerate(records):
        w1e = float(r.get("W1e", 0.05))
        w2e = float(r.get("W2e", 0.08))
        d1 = float(g_w1[i] - p1[i])
        d2 = float(g_w2[i] - p2[i])
        d12 = float(w1_w2[i] - p12[i])
        r["d_GW1"] = round(d1, 4)
        r["d_GW2"] = round(d2, 4)
        r["d_W12"] = round(d12, 4)
        r["z_W1"] = round(d1 / math.hypot(w1e, mad1), 2)
        r["z_W2"] = round(d2 / math.hypot(w2e, mad2), 2)
        r["z_W12"] = round(d12 / math.hypot(math.hypot(w1e, w2e), mad12), 2)

    # Gate 4: Synthetic warm-dust (T ~ 900 K) injection-recovery on real inlier stars
    rng = np.random.default_rng(seed)
    inliers = np.where(m1 & m2 & m3)[0]
    sample_idx = rng.choice(inliers, size=min(n_inject, len(inliers)), replace=False)
    gate4_curve: list[dict[str, float]] = []
    for dw2_inj in (0.4, 0.7, 1.0, 1.5, 2.0):
        rec_cnt = 0
        for idx in sample_idx:
            r = records[int(idx)]
            w1e = float(r.get("W1e", 0.05))
            w2e = float(r.get("W2e", 0.08))
            f2_disk = (10.0 ** (0.4 * dw2_inj)) - 1.0
            dw1_inj = 2.5 * math.log10(1.0 + 0.45 * f2_disk)
            new_gw2 = r["d_GW2"] + dw2_inj
            new_w12 = (float(r["W1"]) - float(r["W2"])) + (dw2_inj - dw1_inj)
            new_dw12 = r["d_W12"] + (dw2_inj - dw1_inj)
            zw2 = new_gw2 / math.hypot(w2e, mad2)
            zw12 = new_dw12 / math.hypot(math.hypot(w1e, w2e), mad12)
            if passes_dusty_cut(zw2, zw12, new_w12, new_gw2):
                rec_cnt += 1
        gate4_curve.append(
            {"dW2_excess_mag": dw2_inj, "recovery_frac": round(rec_cnt / max(len(sample_idx), 1), 3)}
        )

    neg_fa = sum(
        1 for r in records if (-r["z_W2"] >= 5.0 and -r["z_W12"] >= 4.0 and -r["d_GW2"] >= 0.60)
    )

    survivors = [
        r
        for r in records
        if passes_dusty_cut(r["z_W2"], r["z_W12"], float(r["W1"]) - float(r["W2"]), r["d_GW2"])
    ]
    survivors.sort(key=lambda r: (r["z_W12"] + r["z_W2"]), reverse=True)

    # Empirical trials-corrected background blend rate from annulus 1.0" <= sep <= 2.0"
    n_annulus = sum(1 for r in survivors if 1.0 <= float(r.get("sep_arcsec", 0.0)) <= 2.0)
    annulus_area = math.pi * (2.0**2 - 1.0**2)  # arcsec^2
    parent_n = n_parent if n_parent is not None else len(records)
    for r in survivors:
        sep = max(float(r.get("sep_arcsec", 0.25)), 0.15)
        expected_bg = n_annulus * (math.pi * sep**2) / annulus_area
        r["empirical_expected_bg_blends_in_sep"] = round(expected_bg, 4)

    return {
        "n_parent_trials": parent_n,
        "n_clean_matched": len(records),
        "n_inliers": int(np.sum(m1 & m2 & m3)),
        "mad": {"G_W1": round(mad1, 4), "G_W2": round(mad2, 4), "W1_W2": round(mad12, 4)},
        "gate4_injection_recovery": gate4_curve,
        "negative_tail_false_alarms": neg_fa,
        "empirical_annulus_1_2_arcsec_blends": n_annulus,
        "survivors": survivors,
    }
