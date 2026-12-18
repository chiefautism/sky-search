# Case Study 02 — `WISEA J131338.96-193804.5` (`TIC 203332157`)

- **Live Skydex Entry:** https://skydex.org/tic-203332157-mid-ir-excess
- **Gaia DR3/DR4:** `3507313007364356608` (`d = 105.43 pc`, old single K6V dwarf, `V_tot_LSR = 65.65 km/s`, `RUWE = 1.129`, `0` Gaia neighbors in `15"`)
- **Discovery Method:** All-sky high-latitude (`|b| > 30°`, 20,626 sq deg) AllWISE × Gaia search via NASA IRSA UWS async TAP (`job 33875181`), blindly recovering `BD+20 307`, `IRAS F15452-0120`, `TYC 8830-410-1`, `Hestia-1`, and `ELG-4`, and isolating `TIC 203332157`.
- **Key Vetting Results:**
  - Pure photosphere through `4.6 μm` (`W1 - W2 = +0.018`), followed by a `50.7σ` `W3` and `21.7σ` `W4` excess (`T_excess ≈ 228 K`, `f_IR = 1.40%`).
  - `W3` and `W4` FITS centroids aligned to `W1` within `0.32"` and `0.22"` (`w3rchi2 = 1.004`, `w4rchi2 = 1.137`).
  - `183` clean NEOWISE-R exposures over `10.44 yr`: rock-steady `W1 = 9.7855 ± 0.0076 mag RMS`, `W2 = 9.7859 ± 0.0197 mag RMS`.
  - Clean TESS Sector 64 2-minute light curve (`775.9 ppm` 30-min RMS), `eROSITA = 0`, `GALEX = 0`, `FIRST = 0`, `NVSS = 0`.
- **Honest Gate 6 Status:** `NEEDS_FOLLOWUP` (rare old-star warm extreme debris disk candidate vs. very low-probability optically dark background galaxy aligned within `0.3"`).

## Reproduce in 3 Commands

```bash
# 1. Multi-archive prior-art & Gaia DR4 / AllWISE check
sky-search check 198.412333 -19.634583

# 2. Legacy Survey DR10 optical/residual + unWISE cutouts & g-vs-z FITS check
sky-search cutouts 198.412333 -19.634583 --out cutouts_tic203332157 --prefix tic203332157

# 3. 10-year NEOWISE-R stability check
sky-search neowise 198.412333 -19.634583
```
