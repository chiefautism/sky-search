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


def score_ir_excess(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Fit contextual G-W1, G-W2, and W1-W2 baselines and compute standardized excess scores."""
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

    neg_fa = sum(
        1 for r in records if (-r["z_W2"] >= 5.0 and -r["z_W12"] >= 4.0 and -r["d_GW2"] >= 0.60)
    )
    return {
        "n_records": len(records),
        "n_inliers": int(np.sum(m1 & m2 & m3)),
        "mad": {"G_W1": round(mad1, 4), "G_W2": round(mad2, 4), "W1_W2": round(mad12, 4)},
        "negative_tail_false_alarms": neg_fa,
    }
