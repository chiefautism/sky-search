"""Astrometric utilities: epoch propagation, angular separation, and blackbody helpers."""

from __future__ import annotations

import math

C_CGS = 2.99792458e10
H_CGS = 6.62607015e-27
K_CGS = 1.380649e-16


def propagate_epoch(
    ra_deg: float,
    dec_deg: float,
    pmra_mas_yr: float,
    pmdec_mas_yr: float,
    epoch_from: float,
    epoch_to: float,
) -> tuple[float, float]:
    """Propagate ICRS coordinates from ``epoch_from`` to ``epoch_to`` (Julian years).

    ``pmra_mas_yr`` is the Gaia convention ``pmra = d(RA)/dt * cos(Dec)`` in mas/yr.
    """
    dt = epoch_to - epoch_from
    cos_dec = max(math.cos(math.radians(dec_deg)), 1e-6)
    ra_new = (ra_deg + (pmra_mas_yr * dt / 3_600_000.0) / cos_dec) % 360.0
    dec_new = max(-90.0, min(90.0, dec_deg + (pmdec_mas_yr * dt / 3_600_000.0)))
    return ra_new, dec_new


def sep_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    """Small-angle separation in arcseconds between two ICRS positions (degrees)."""
    ddec = dec2 - dec1
    dra = (ra2 - ra1) * math.cos(math.radians(0.5 * (dec1 + dec2)))
    if dra > 180.0:
        dra -= 360.0
    elif dra < -180.0:
        dra += 360.0
    return math.hypot(dra, ddec) * 3600.0


def planck_b_nu(wavelength_um: float, temp_k: float) -> float:
    """Planck radiance B_nu (erg s^-1 cm^-2 Hz^-1 sr^-1) at ``wavelength_um`` and ``temp_k``."""
    nu = C_CGS / (wavelength_um * 1e-4)
    x = H_CGS * nu / (K_CGS * temp_k)
    if x > 500.0:
        return 0.0
    return (2.0 * H_CGS * nu**3 / C_CGS**2) / (math.exp(x) - 1.0)


def ab_mag_to_mjy(mag: float) -> float:
    """Convert AB magnitude to flux density in mJy."""
    return 3_631_000.0 * (10.0 ** (-0.4 * mag))


def vega_mag_to_mjy(mag: float, f0_jy: float) -> float:
    """Convert Vega magnitude to flux density in mJy given zero-point ``f0_jy``."""
    return f0_jy * 1000.0 * (10.0 ** (-0.4 * mag))
