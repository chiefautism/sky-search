# sky-search

open-source archival astronomy discovery & adversarial vetting toolkit for humans and AI agents.

petabytes of public sky data — Gaia DR4, SPHEREx DR1, AllWISE / NEOWISE-R, ZTF, TESS, Legacy Survey DR10, Pan-STARRS, DECam, and Rubin — are sitting online for free. you don't need an observatory grant to find real astronomical anomalies or publish calibrated null results; you need a laptop, an AI coding agent, and strict false-positive discipline.

`sky-search` packages the 7-gate discovery protocol, a lightweight python CLI (`numpy`-only, no `astropy` install headaches), and a drop-in AI agent skill (for Claude Code, Codex, Cursor, Gemini CLI, and Antigravity) used to find and vet live entries on [skydex](https://skydex.org).

---

## live discoveries built with this pipeline

| candidate | live skydex entry | summary | status |
|---|---|---|---|
| **`WISEA J044018.26-074457.4`** (`WDJ044018.25-074456.99`, `Gaia DR4 3186241382826673280`) | [skydex.org/wdj044018-dusty-wd](https://skydex.org/wdj044018-dusty-wd) | 119.7 pc white dwarf (`8,073 K`) with `14.7σ` W2 excess, `0.011"` 10-yr NEOWISE-R alignment (200 frames), 1,242 flat ZTF epochs, `0.047"` LS DR10 `z-g` centroid shift, and a 60-frame SPHEREx DR1 (`0.75–5.01 μm`) photospheric trough + `+4.7σ` thermal turn-up. | `candidate` (`NEEDS_FOLLOWUP`) |
| **`WISEA J131338.96-193804.5`** (`TIC 203332157`, `Gaia 3507313007364356608`) | [skydex.org/tic-203332157-mid-ir-excess](https://skydex.org/tic-203332157-mid-ir-excess) | old single K6V dwarf at 105.4 pc (`V_LSR = 65.7 km/s`) with pure photosphere to 4.6 μm, `50.7σ` W3 / `21.7σ` W4 excess (`T ~ 228 K`, `f_IR = 1.4%`), sub-0.32" W3/W4 FITS centroids, and 10.44 yr rock-steady NEOWISE-R (183 frames). | `candidate` (`NEEDS_FOLLOWUP`) |

see [`examples/`](./examples/) for copy-paste reproduction commands for both discoveries.

---

## why most AI-assisted astronomy fails

AI agents are great at finding "exciting" outliers — and terrible at resisting confirmation bias. almost every naive AI sky search gets fooled by:

1. **unpropagated proper motion** — matching Gaia `J2017.5` to AllWISE `J2010.5` without epoch propagation misses high-PM stars and grabs random background galaxies.
2. **hidden trials-factor bias** — computing chance-alignment odds against the filtered subset instead of the full parent catalog.
3. **uninspected pixels** — trusting catalog flags without looking at optical + model-subtracted residual cutouts and sub-pixel band centroids.
4. **same-session self-congratulation** — letting the agent that found a candidate also sign off on it.

### the 7-gate discovery protocol

```text
gate 1: pre-register hypothesis & locked config.yaml before scanning
  ↓
gate 2: data hygiene (no silent truncation, bitmasks, unified time, epoch propagation)
  ↓
gate 3: mandatory known-object smoke test (blindly recover known objects of same class)
  ↓
gate 4: mandatory synthetic injection-recovery (completeness curve + empirical FAR)
  ↓
gate 5: discovery scan + multi-archive precovery + visual cutout inspection
  ↓
gate 6: fresh-agent adversarial vetting ("kill the candidate" in a zero-context session)
  ↓
gate 7: reproducible packaging (code, manifests, honest caveats, or calibrated null)
```

---

## quickstart

### 1. install the CLI (python ≥ 3.10 & `numpy` only)

```bash
git clone https://github.com/chiefautism/sky-search.git
cd sky-search
pip install -e .
```

### 2. vet any sky coordinate

```bash
# multi-archive check: Gaia DR4, epoch-propagated AllWISE, SIMBAD, VSX, FIRST, Milliquas, eROSITA, ZTF, SPHEREx DR1
sky-search check 70.0761734 -7.7492523

# download Legacy Survey DR10 optical + residual + unWISE cutouts and measure g-vs-z FITS centroid & PSF width
sky-search cutouts 70.0761734 -7.7492523 --out cutouts_wdj044018 --prefix wdj044018

# 10-year NEOWISE-R light curve + linear astrometric co-movement vs. stationary chi2 test (IRSA async UWS)
sky-search neowise 70.0761734 -7.7492523 --pmra 24.15 --pmdec -18.24

# stream a 60-frame SPHEREx DR1/QR3 (0.75-5.01 um) 6-band spectrum purely in RAM (0 bytes FITS on disk)
sky-search spherex 70.0761734 -7.7492523 --per-band 10 --out spherex.json

# scaffold a new pre-registered 7-gate hunt
sky-search init-run run_001_my_hunt
```

### 3. install the AI agent skill

drop [`skill/`](./skill/) into your agent's skill directory so your agent follows the 7-gate protocol, archive hygiene rules, veteran open-source pipelines (`KBMOD`, `THOR`, `ExoMiner`, `TRICERATOPS`, `gaiamock`, `SNAD/coniferest`, `AstroCLIP/AION`), and gate 6 adversarial vetting:

```bash
# Claude Code / Codex / Antigravity
ln -s "$(pwd)/skill" ~/.agents/skills/sky-search
# or project-local for Claude Code:
ln -s "$(pwd)/skill" .claude/skills/sky-search
```

---

## repo layout

```text
sky-search/
├── src/sky_search/
│   ├── astrometry.py    # epoch propagation, angular separation, Planck blackbody helpers
│   ├── archives.py      # ESA Gaia DR4, NASA IRSA TAP/UWS async & TAP UPLOAD, VizieR CfA, SIMBAD, ZTF
│   ├── prior_art.py     # parallel multi-archive sanity & contaminant checker
│   ├── cutouts.py       # Legacy Survey DR10 / unWISE JPEGs + pure-numpy griz FITS centroid/PSF checker
│   ├── neowise.py       # 10-yr NEOWISE-R variability & co-movement vs. stationary astrometric fitter
│   ├── spherex.py       # zero-disk-footprint in-memory SPHEREx DR1/QR3 6-band spectrum extractor
│   ├── residual.py      # Contardo-Hogg iterative sigma-clipped photospheric residual model
│   └── cli.py           # unified `sky-search` CLI
├── skill/               # drop-in AI agent skill (SKILL.md + 5 reference guides)
├── examples/            # reproducible case studies for live skydex discoveries
└── templates/           # gate 1 config & gate 6 fresh-agent adversarial referee prompt
```

---

## scientific honesty policy

- **candidates are candidates, not discoveries** until confirmed by independent follow-up (spectroscopy, AO/JWST imaging, or multi-epoch orbit recovery).
- **calibrated null results matter** — if a clean search finds zero survivors, publish the exact sky coverage and injection-recovery completeness curve so nobody repeats the same search.
- **disclose AI assistance transparently** in every report and PR.

inspired by [claudestronomy](https://claudestronomy.com), [skydex](https://skydex.org), Backyard Worlds, SNAD, and the open-source archival astronomy community.

## license

MIT — see [`LICENSE`](./LICENSE).
