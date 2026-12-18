# 01: `WISEA J044018.26-074457.4` (`WDJ044018.25-074456.99`)

- skydex: https://skydex.org/wdj044018-dusty-wd
- Gaia DR4: `3186241382826673280` (`d = 119.7 pc`, `8,073 K`, `RUWE = 0.974`, `0` neighbors in `10"`)
- signal: `14.7σ` W2 excess (`W1 = 16.20`, `W2 = 14.99`, `W3 = 11.99 SNR 4.1`), `0.011"` 10-yr NEOWISE-R alignment (200 frames), 1,242 flat ZTF epochs, `0.047"` LS DR10 `z-g` centroid shift, 60-frame SPHEREx DR1 (`0.75-5.01 μm`) trough at `D3` + `+4.7σ` rise at `D4`
- status: `NEEDS_FOLLOWUP` (extreme dusty WD vs. `<0.16"` optically dark Type-2 AGN/DOG)

## reproduce

```bash
sky-search check 70.0761734 -7.7492523
sky-search cutouts 70.0761734 -7.7492523 --out cutouts_wdj044018 --prefix wdj044018
sky-search neowise 70.0761734 -7.7492523 --pmra 24.15 --pmdec -18.24
sky-search spherex 70.0761734 -7.7492523 --per-band 10 --out spherex_wdj044018.json
```
