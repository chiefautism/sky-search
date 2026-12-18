# sky-search

archival astronomy discovery and vetting toolkit for humans and AI agents.

public sky archives (Gaia DR4, SPHEREx DR1, AllWISE, NEOWISE-R, ZTF, TESS, Legacy Survey DR10, Pan-STARRS, DECam, Rubin) are free. `sky-search` gives you a `numpy`-only python CLI, a 7-gate vetting protocol, and a drop-in AI agent skill (Claude Code, Codex, Cursor, Gemini CLI, Antigravity).

## live discoveries

| candidate | skydex | summary | status |
|---|---|---|---|
| `WISEA J044018.26-074457.4` (`Gaia DR4 3186241382826673280`) | [wdj044018-dusty-wd](https://skydex.org/wdj044018-dusty-wd) | 119.7 pc white dwarf (`8,073 K`), `14.7σ` W2 excess, `0.011"` 10-yr NEOWISE-R alignment, 1,242 flat ZTF epochs, `0.047"` LS DR10 `z-g` shift, 60-frame SPHEREx DR1 (`0.75-5.01 μm`) trough + `+4.7σ` thermal rise | `NEEDS_FOLLOWUP` |
| `WISEA J131338.96-193804.5` (`TIC 203332157`) | [tic-203332157-mid-ir-excess](https://skydex.org/tic-203332157-mid-ir-excess) | old single K6V dwarf at 105.4 pc, `50.7σ` W3 / `21.7σ` W4 excess (`T ~ 228 K`, `f_IR = 1.4%`), `<0.32"` W3/W4 centroids, 10.44 yr flat NEOWISE-R (183 frames) | `NEEDS_FOLLOWUP` |

reproduction commands in [`examples/`](./examples/).

## target tier list (2026 archives)

| tier | target | archives | main trap |
|---|---|---|---|
| **LEGENDARY** | Dyson swarms / waste-heat technosignatures | Gaia DR4, AllWISE, NEOWISE-R, SPHEREx DR1, FIRST/VLASS | `<1"` Hot DOGs (`z ~ 0.9`) & starbursts (`z ~ 0.4`) in WISE beam (2026 JWST/MIRI Hephaistos follow-up) |
| **SSS** | dormant black holes & neutron stars (`M2 > 1.4 M_sun`) | Gaia DR4 (`nss_two_body_orbit`), ZTF, TESS, LS DR10 | Gaia scan-law aliases (`91d/182d/365d`) & triple stars |
| **SSS** | distant TNOs, dwarf planets & interstellar objects | Rubin, DECam, Roman WFI, Pan-STARRS | cosmic rays, diffraction spikes, starlight residuals |
| **SS** | extreme dusty white dwarfs (debris disks) | Gaia DR4, AllWISE, NEOWISE-R, SPHEREx DR1 | optically dark Type-2 AGN / DOGs within `<0.3"` |
| **SS** | white dwarf deep-obscuration dippers | ZTF, TESS, Roman WFI | bad frames, cloud/moon masks, saturation |
| **SS** | ultra-cold Y dwarfs & free-floating planets | CatWISE2020, unWISE, Euclid DR1, Roman WFI | WISE ghosts & fake catalog proper motion |
| **S** | long-period / single-transit exoplanets & ETVs | TESS FFI, Kepler/K2, ZTF | nearby eclipsing binaries in 21" TESS pixels |
| **S** | hypervelocity stars & runaway white dwarfs | Gaia DR4, ZTF, Pan-STARRS | high `RUWE` blends faking large `v_tan` |
| **S** | strong gravitational lenses & dual quasars | Euclid DR1, LS DR10, Roman WFI | star-forming ring galaxies & chance alignments |
| **A** | old-star warm extreme debris disks | AllWISE, Gaia DR4, NEOWISE-R, TESS | background starburst galaxies |
| **A** | nearby L/T brown dwarfs & wide substellar binaries | CatWISE2020, unTimely, Gaia DR4, SPHEREx DR1 | reddened M-dwarf blends near galactic plane |
| **A** | missed transients, microlensing & odd variables | ZTF, TESS, Rubin (`SNAD` / `coniferest`) | subtraction dipoles, asteroids, satellite glints |
| **B** | hierarchical multiples, heartbeat binaries, AM CVn | Gaia DR4, TESS, ZTF, eROSITA | blended eclipsers & orbital harmonics |
| **B** | calibrated null results & exclusion maps | any survey + injection-recovery | claiming a null without measuring completeness |
| **C** | routine short-period eclipsers & pulsators | TESS, ZTF, Roman WFI | already in VSX / OGLE / Gaia DR4 |
| **D** | unlinked single-night main-belt asteroids | ZTF, DECam, Pan-STARRS | known MPC asteroids missed by bad epoch propagation |
| **F** | bright-star ghosts & unvetted 1-metric outliers | naive SQL cuts | saturated stars, unpropagated blends, p-hacking |

## 7-gate protocol

```text
1. lock hypothesis & config.yaml before scanning
2. enforce hygiene (no truncation, bitmasks, unified time, epoch propagation)
3. smoke test: blindly recover known objects of the same class
4. inject synthetic signals into real data (completeness + empirical FAR)
5. run scan, check prior art, inspect optical/residual/IR cutouts
6. fresh-agent skeptic tries to kill every survivor in a zero-context session
7. publish reproducible code, caveats, or calibrated null
```

## quickstart

```bash
git clone https://github.com/chiefautism/sky-search.git
cd sky-search
pip install -e .
```

```bash
# multi-archive check (Gaia DR4, AllWISE, SIMBAD, VSX, FIRST, Milliquas, eROSITA, ZTF, SPHEREx)
sky-search check 70.0761734 -7.7492523

# LS DR10 + unWISE cutouts and g-vs-z FITS centroid/PSF test
sky-search cutouts 70.0761734 -7.7492523 --out cutouts_wdj044018 --prefix wdj044018

# 10-yr NEOWISE-R variability & co-movement chi2 test (IRSA async)
sky-search neowise 70.0761734 -7.7492523 --pmra 24.15 --pmdec -18.24

# 60-frame SPHEREx DR1/QR3 (0.75-5.01 um) spectrum in RAM (0 bytes FITS on disk)
sky-search spherex 70.0761734 -7.7492523 --per-band 10 --out spherex.json

# scaffold a 7-gate run
sky-search init-run run_001_hunt
```

## agent skill

```bash
ln -s "$(pwd)/skill" ~/.agents/skills/sky-search
# or project-local for Claude Code:
ln -s "$(pwd)/skill" .claude/skills/sky-search
```

## layout

```text
src/sky_search/   # astrometry, archives, prior_art, cutouts, neowise, spherex, residual, cli
skill/            # SKILL.md + 5 archive/vetting/pipeline reference guides
examples/         # live skydex case studies
templates/        # fresh-agent skeptic prompt
```

## rules

- candidates stay `candidate` until independent follow-up confirms them.
- calibrated nulls with completeness curves are publishable results.
- disclose AI assistance in every report.

MIT license ([`LICENSE`](./LICENSE)).
