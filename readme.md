![sky-search](./assets/hero.svg)

archival astronomy discovery and vetting toolkit for humans and ai agents. new here? read the [field guide and lore](./guide.md).

![sky-search 7-gate pipeline](./assets/pipeline.svg)

`sky-search` is a `numpy`-only python cli, a 7-gate vetting protocol, and a drop-in ai agent skill built on free public sky archives.

## live discoveries

| object | what | status |
|---|---|---|
| [wdj044018-dusty-wd](https://skydex.org/wdj044018-dusty-wd) | dusty white dwarf with spherex mid-ir rise | `candidate` |
| [gaia-dr4-312367065858785024](https://skydex.org/gaia-dr4-312367065858785024) | 1.86 m_sun dark companion in gaia dr4 | `candidate` |
| [tic-203332157-mid-ir-excess](https://skydex.org/tic-203332157-mid-ir-excess) | old k6v star with 228 k mid-ir excess | `candidate` |

## target tier list

| tier | example | target | main archive | main trap |
|---|---|---|---|---|
| **legendary** | <img src="./assets/tiers/dyson.jpg" width="48" height="48" /> | dyson swarms | gaia dr4, allwise, spherex | `<1"` background hot dogs and starbursts in wise beam |
| **sss** | <img src="./assets/tiers/ns.jpg" width="48" height="48" /> | dormant black holes and neutron stars | gaia dr4 | scan-law period aliases and inner triple stars |
| **sss** | <img src="./assets/tiers/tno.webp" width="48" height="48" /> | distant tnos and dwarf planets | rubin, decam, roman | cosmic rays, diffraction spikes, starlight residuals |
| **ss** | <img src="./assets/tiers/dusty_wd.jpg" width="48" height="48" /> | extreme dusty white dwarfs | gaia dr4, allwise, spherex | optically dark type-2 agn within `<0.3"` |
| **ss** | <img src="./assets/tiers/dipper.webp" width="48" height="48" /> | white dwarf dippers | ztf, tess, roman | bad frames, cloud masks, saturation |
| **ss** | <img src="./assets/tiers/ydwarf.webp" width="48" height="48" /> | ultra-cold y dwarfs and rogue planets | catwise, unwise, euclid | wise ghosts and fake proper motion |
| **s** | <img src="./assets/tiers/transit.webp" width="48" height="48" /> | single-transit exoplanets | tess, ztf | nearby eclipsing binaries in 21" tess pixels |
| **s** | <img src="./assets/tiers/hvs.webp" width="48" height="48" /> | hypervelocity stars | gaia dr4 | high `ruwe` blends faking large velocities |
| **s** | <img src="./assets/tiers/lens.webp" width="48" height="48" /> | strong gravitational lenses | euclid dr1, ls dr10 | star-forming ring galaxies |
| **a** | <img src="./assets/tiers/debris.jpg" width="48" height="48" /> | old-star extreme debris disks | allwise, neowise-r | background starburst galaxies |
| **a** | <img src="./assets/tiers/bd.webp" width="48" height="48" /> | nearby l/t brown dwarfs | catwise, gaia dr4 | reddened m-dwarf blends |
| **a** | <img src="./assets/tiers/transient.webp" width="48" height="48" /> | missed transients and microlensing | ztf, rubin | subtraction dipoles and asteroids |
| **b** | <img src="./assets/tiers/triple.webp" width="48" height="48" /> | hierarchical multiples and am cvn | gaia dr4, tess, ztf | blended eclipsers |
| **b** | <img src="./assets/tiers/null.webp" width="48" height="48" /> | calibrated null results | any archive | claiming a null without completeness curves |
| **c** | <img src="./assets/tiers/eb.webp" width="48" height="48" /> | routine short-period eclipsers | tess, ztf | already cataloged in vsx or gaia |
| **d** | <img src="./assets/tiers/asteroid.webp" width="48" height="48" /> | unlinked single-night asteroids | ztf, decam | known mpc asteroids |
| **f** | <img src="./assets/tiers/ghost.webp" width="48" height="48" /> | bright-star ghosts and unvetted outliers | naive sql cuts | saturated stars, unpropagated blends, p-hacking |

## quickstart

```bash
git clone https://github.com/chiefautism/sky-search.git
cd sky-search
pip install -e .
```

```bash
sky-search scan --preset dusty-wds --dmax 125 --out runs/wd_scan
sky-search check 70.0761734 -7.7492523
sky-search cutouts 70.0761734 -7.7492523 --out cutouts_wdj044018
sky-search neowise 70.0761734 -7.7492523 --pmra 24.15 --pmdec -18.24
sky-search spherex 70.0761734 -7.7492523 --per-band 10 --out spherex.json
sky-search init-run run_001_hunt
```

## agent skill

```bash
ln -s "$(pwd)/skill" ~/.agents/skills/sky-search
```

## rules

- candidates stay `candidate` until independent follow-up confirms them.
- calibrated nulls with completeness curves are publishable results.
- disclose ai assistance in every report.

mit license.
