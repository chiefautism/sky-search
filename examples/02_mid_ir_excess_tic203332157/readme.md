# 02: `WISEA J131338.96-193804.5` (`TIC 203332157`)

- skydex: https://skydex.org/tic-203332157-mid-ir-excess
- Gaia: `3507313007364356608` (`d = 105.43 pc`, old single K6V dwarf, `RUWE = 1.129`, `0` neighbors in `15"`)
- signal: pure photosphere to `4.6 μm` (`W1-W2 = +0.018`), `50.7σ` W3 / `21.7σ` W4 excess (`T ~ 228 K`, `f_IR = 1.40%`), `<0.32"` W3/W4 centroids, 10.44 yr flat NEOWISE-R (183 frames), clean TESS S64 light curve (`775.9 ppm`), `eROSITA=0`, `FIRST=0`
- status: `NEEDS_FOLLOWUP` (old-star extreme debris disk vs. low-probability `<0.3"` dark background galaxy)

## reproduce

```bash
sky-search check 198.412333 -19.634583
sky-search cutouts 198.412333 -19.634583 --out cutouts_tic203332157 --prefix tic203332157
sky-search neowise 198.412333 -19.634583
```
