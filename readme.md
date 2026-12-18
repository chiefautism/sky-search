# sky-search

archival astronomy discovery and vetting toolkit for humans and ai agents. new to this? read the [field guide and lore](./guide.md).

![sky-search 7-gate pipeline](./assets/pipeline.svg)

public sky archives (gaia dr4, spherex dr1, allwise, neowise-r, ztf, tess, legacy survey dr10, pan-starrs, decam, rubin) are free. `sky-search` gives you a `numpy`-only python cli, a 7-gate vetting protocol, and a drop-in ai agent skill (claude code, codex, cursor, gemini cli, antigravity).

## live discoveries

| candidate | skydex | summary | status |
|---|---|---|---|
| `WISEA J044018.26-074457.4` (`gaia dr4 3186241382826673280`) | [wdj044018-dusty-wd](https://skydex.org/wdj044018-dusty-wd) | 119.7 pc white dwarf (`8,073 k`), `14.7σ` w2 excess, `0.011"` 10-yr neowise-r alignment, 1,242 flat ztf epochs, `0.047"` ls dr10 `z-g` shift, 60-frame spherex dr1 (`0.75-5.01 μm`) trough + `+4.7σ` thermal rise | `needs_followup` |
| `WISEA J131338.96-193804.5` (`tic 203332157`) | [tic-203332157-mid-ir-excess](https://skydex.org/tic-203332157-mid-ir-excess) | old single k6v dwarf at 105.4 pc, `50.7σ` w3 / `21.7σ` w4 excess (`t ~ 228 k`, `f_ir = 1.4%`), `<0.32"` w3/w4 centroids, 10.44 yr flat neowise-r (183 frames) | `needs_followup` |

reproduction commands in [`examples/`](./examples/).

## target tier list (2026 archives)

| tier | target | archives | main trap |
|---|---|---|---|
| **legendary** | dyson swarms / waste-heat technosignatures | gaia dr4, allwise, neowise-r, spherex dr1, first/vlass | `<1"` hot dogs (`z ~ 0.9`) & starbursts (`z ~ 0.4`) in wise beam (2026 jwst/miri hephaistos follow-up) |
| **sss** | dormant black holes & neutron stars (`m2 > 1.4 m_sun`) | gaia dr4 (`nss_two_body_orbit`), ztf, tess, ls dr10 | gaia scan-law aliases (`91d/182d/365d`) & triple stars |
| **sss** | distant tnos, dwarf planets & interstellar objects | rubin, decam, roman wfi, pan-starrs | cosmic rays, diffraction spikes, starlight residuals |
| **ss** | extreme dusty white dwarfs (debris disks) | gaia dr4, allwise, neowise-r, spherex dr1 | optically dark type-2 agn / dogs within `<0.3"` |
| **ss** | white dwarf deep-obscuration dippers | ztf, tess, roman wfi | bad frames, cloud/moon masks, saturation |
| **ss** | ultra-cold y dwarfs & free-floating planets | catwise2020, unwise, euclid dr1, roman wfi | wise ghosts & fake catalog proper motion |
| **s** | long-period / single-transit exoplanets & etvs | tess ffi, kepler/k2, ztf | nearby eclipsing binaries in 21" tess pixels |
| **s** | hypervelocity stars & runaway white dwarfs | gaia dr4, ztf, pan-starrs | high `ruwe` blends faking large `v_tan` |
| **s** | strong gravitational lenses & dual quasars | euclid dr1, ls dr10, roman wfi | star-forming ring galaxies & chance alignments |
| **a** | old-star warm extreme debris disks | allwise, gaia dr4, neowise-r, tess | background starburst galaxies |
| **a** | nearby l/t brown dwarfs & wide substellar binaries | catwise2020, untimely, gaia dr4, spherex dr1 | reddened m-dwarf blends near galactic plane |
| **a** | missed transients, microlensing & odd variables | ztf, tess, rubin (`snad` / `coniferest`) | subtraction dipoles, asteroids, satellite glints |
| **b** | hierarchical multiples, heartbeat binaries, am cvn | gaia dr4, tess, ztf, erosita | blended eclipsers & orbital harmonics |
| **b** | calibrated null results & exclusion maps | any survey + injection-recovery | claiming a null without measuring completeness |
| **c** | routine short-period eclipsers & pulsators | tess, ztf, roman wfi | already in vsx / ogle / gaia dr4 |
| **d** | unlinked single-night main-belt asteroids | ztf, decam, pan-starrs | known mpc asteroids missed by bad epoch propagation |
| **f** | bright-star ghosts & unvetted 1-metric outliers | naive sql cuts | saturated stars, unpropagated blends, p-hacking |

## 7-gate protocol

```text
1. lock hypothesis & config.yaml before scanning
2. enforce hygiene (no truncation, bitmasks, unified time, epoch propagation)
3. smoke test: blindly recover known objects of the same class
4. inject synthetic signals into real data (completeness + empirical far)
5. run scan, check prior art, inspect optical/residual/ir cutouts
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
# full end-to-end discovery scan (gate 2-5 + gate 3/4 + trials-factor)
sky-search scan --preset dusty-wds --dmax 125 --out runs/wd_scan

# multi-archive check (gaia dr4, allwise, catwise2020, simbad, vsx, first, nvss, milliquas, erosita, ztf, spherex)
sky-search check 70.0761734 -7.7492523

# ls dr10 + unwise cutouts and g-vs-z fits centroid/psf test
sky-search cutouts 70.0761734 -7.7492523 --out cutouts_wdj044018 --prefix wdj044018

# 10-yr neowise-r variability & co-movement chi2 test (irsa async)
sky-search neowise 70.0761734 -7.7492523 --pmra 24.15 --pmdec -18.24

# 60-frame spherex dr1/qr3 (0.75-5.01 um) spectrum in ram (0 bytes fits on disk)
sky-search spherex 70.0761734 -7.7492523 --per-band 10 --out spherex.json

# scaffold a 7-gate run
sky-search init-run run_001_hunt
```

## agent skill

```bash
ln -s "$(pwd)/skill" ~/.agents/skills/sky-search
# or project-local for claude code:
ln -s "$(pwd)/skill" .claude/skills/sky-search
```

## layout

```text
src/sky_search/   # astrometry, archives, prior_art, cutouts, neowise, spherex, residual, cli
skill/            # skill.md + 5 archive/vetting/pipeline reference guides
examples/         # live skydex case studies
templates/        # fresh-agent skeptic prompt
```

## rules

- candidates stay `candidate` until independent follow-up confirms them.
- calibrated nulls with completeness curves are publishable results.
- disclose ai assistance in every report.

mit license ([`LICENSE`](./LICENSE)).
