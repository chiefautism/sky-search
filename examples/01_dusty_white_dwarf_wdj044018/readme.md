# Case Study 01 — `WISEA J044018.26-074457.4` (`WDJ044018.25-074456.99`)

- **Live Skydex Entry:** https://skydex.org/wdj044018-dusty-wd
- **Gaia DR4:** `3186241382826673280` (`d = 119.7 pc`, `T_eff ≈ 8,073 K`, `RUWE = 0.974`, `0` neighbors in `10"`)
- **Discovery Method:** Contardo–Hogg style contextual photospheric residual regression across 13,930 nearby high-latitude white dwarfs (`d <= 125 pc`, `|b| > 20°`) cross-matched via NASA IRSA `TAP UPLOAD` against AllWISE. Blindly recovered 8/8 famous known dusty/interacting white dwarfs (`G 29-38`, `LSPM J0207+3331`, `GD 56`, `WD 1150-153`, `EC 22211-2525`, `KX Dra`, `Wolf 88`, `GP Com`) with `0` negative-tail false alarms, and surfaced `WDJ044018.25-074456.99`.
- **Key Vetting Results:**
  - `14.7σ` AllWISE `W2` excess (`W1 = 16.20`, `W2 = 14.99`, `W3 = 11.99 SNR 4.1`, `W1 - W2 = +1.21`).
  - `200` clean NEOWISE-R frames (`9.95 yr`): steady `W1/W2` and **`0.011"`** centroid alignment to Gaia DR4 at `2017.5`.
  - `1,242` clean ZTF epochs: flat optical light curve (no CV outbursts).
  - Legacy Survey DR10 `griz` FITS: `z - g` centroid shift `0.047"`, sharper `z`-band PSF (`0.609"` vs `0.688"`).
  - **SPHEREx DR1/QR3 (`60` frames, `0.75–5.01 μm`):** clean photospheric trough at `D3 (1.63–2.43 μm)` followed by `+4.7σ` thermal turn-up at `D4 (2.40–3.85 μm)` matching `T ~ 705 K` dust.
- **Honest Gate 6 Status:** `NEEDS_FOLLOWUP` (extreme two-ring dusty WD vs. rare `<0.16"` optically dark background Type-2 AGN/DOG).

## Reproduce in 4 Commands

```bash
# 1. Multi-archive prior-art, Gaia DR4, AllWISE, SIMBAD, ZTF, and SPHEREx frame count
sky-search check 70.0761734 -7.7492523

# 2. Legacy Survey DR10 optical/residual + unWISE cutouts & g-vs-z FITS centroid check
sky-search cutouts 70.0761734 -7.7492523 --out cutouts_wdj044018 --prefix wdj044018

# 3. 10-year NEOWISE-R variability & astrometric co-movement fit
sky-search neowise 70.0761734 -7.7492523 --pmra 24.15 --pmdec -18.24

# 4. In-memory 60-frame SPHEREx DR1/QR3 (0.75-5.01 um) spectrum (0 bytes FITS on disk)
sky-search spherex 70.0761734 -7.7492523 --per-band 10 --out spherex_wdj044018.json
```
