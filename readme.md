# sky-search

archival astronomy discovery and vetting toolkit for humans and ai agents. new here? read the [field guide and lore](./guide.md).

![sky-search 7-gate pipeline](./assets/pipeline.svg)

`sky-search` is a `numpy`-only python cli, a 7-gate vetting protocol, and a drop-in ai agent skill built on free public sky archives.

## live discoveries

| candidate | skydex | summary | status |
|---|---|---|---|
| `WISEA J044018.26-074457.4` | [wdj044018-dusty-wd](https://skydex.org/wdj044018-dusty-wd) | 119.7 pc white dwarf, `14.7σ` w2 excess, `0.011"` 10-yr neowise-r alignment, 1,242 flat ztf epochs, 60-frame spherex dr1 trough and `+4.7σ` thermal rise | `needs_followup` |
| `Gaia DR4 312367065858785024` | [gaia-dr4-312367065858785024](https://skydex.org/gaia-dr4-312367065858785024) | 1,611 pc g-type star in a 1,173-day orbit around a `1.86 m_sun` dark companion, `tuwe 0.925`, 3,757 flat ztf epochs | `needs_followup` |
| `WISEA J131338.96-193804.5` | [tic-203332157-mid-ir-excess](https://skydex.org/tic-203332157-mid-ir-excess) | 106.5 pc old k6v dwarf, `50.7σ` w3 and `21.7σ` w4 excess, `<0.32"` centroids, 10.44 yr flat neowise-r | `needs_followup` |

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
| **b** | | calibrated null results | any archive | claiming a null without completeness curves |
| **c** | <img src="./assets/tiers/eb.webp" width="48" height="48" /> | routine short-period eclipsers | tess, ztf | already cataloged in vsx or gaia |
| **d** | | unlinked single-night asteroids | ztf, decam | known mpc asteroids |
| **f** | | bright-star ghosts and unvetted outliers | naive sql cuts | saturated stars, unpropagated blends, p-hacking |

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
