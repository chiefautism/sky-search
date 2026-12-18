# sky-search

**Open-source archival astronomy discovery & adversarial vetting toolkit for humans and AI agents.**

Petabytes of public sky data—**Gaia DR4**, **SPHEREx DR1**, **AllWISE / NEOWISE-R**, **ZTF**, **TESS**, **Legacy Survey DR10**, **Pan-STARRS**, **DECam**, and **Rubin**—are sitting online for free. You no longer need an observatory grant to discover real astronomical anomalies or publish calibrated null results; you need a laptop, an AI coding agent, and **rigorous false-positive discipline**.

`sky-search` packages the exact **7-Gate Discovery Protocol**, lightweight Python CLI (`numpy`-only, zero `astropy` install headaches), and drop-in **AI Agent Skill** (for Claude Code, Codex, Cursor, Gemini CLI, and Antigravity) used to discover and vet live entries on [Skydex](https://skydex.org).

---

## Live Discoveries Built With This Pipeline

| Candidate | Live Skydex Entry | Summary | Status |
|---|---|---|---|
| **`WISEA J044018.26-074457.4`** (`WDJ044018.25-074456.99`, `Gaia DR4 3186241382826673280`) | [skydex.org/wdj044018-dusty-wd](https://skydex.org/wdj044018-dusty-wd) | 119.7 pc white dwarf (`8,073 K`) with `14.7σ` W2 excess, `0.011"` 10-yr NEOWISE-R alignment (200 frames), 1,242 flat ZTF epochs, `0.047"` LS DR10 `z-g` centroid shift, and a **60-frame SPHEREx DR1 (`0.75–5.01 μm`)** photospheric trough + `+4.7σ` thermal turn-up. | `candidate` (`NEEDS_FOLLOWUP`) |
| **`WISEA J131338.96-193804.5`** (`TIC 203332157`, `Gaia 3507313007364356608`) | [skydex.org/tic-203332157-mid-ir-excess](https://skydex.org/tic-203332157-mid-ir-excess) | Old single K6V dwarf at 105.4 pc (`V_LSR = 65.7 km/s`) with pure photosphere to 4.6 μm, `50.7σ` W3 / `21.7σ` W4 excess (`T ~ 228 K`, `f_IR = 1.4%`), sub-0.32" W3/W4 FITS centroids, and 10.44 yr rock-steady NEOWISE-R (`183` frames). | `candidate` (`NEEDS_FOLLOWUP`) |

See [`examples/`](./examples/) for copy-paste reproduction commands for both discoveries.

---

## Why Most AI-Assisted Astronomy Fails (and How `sky-search` Prevents It)

AI agents are great at finding "exciting" outliers—and terrible at resisting confirmation bias. Almost every naive AI sky search gets fooled by:
1. **Unpropagated proper motion** (matching Gaia `J2017.5` to AllWISE `J2010.5` without epoch propagation misses high-PM stars and grabs random background galaxies).
2. **Hidden trials-factor / look-elsewhere bias** (computing chance-alignment odds against the filtered subset instead of the full parent catalog).
3. **Uninspected pixels** (trusting catalog flags without looking at optical + model-subtracted residual cutouts and sub-pixel band centroids).
4. **Same-session self-congratulation** (letting the agent that found a candidate also sign off on it).

### The 7-Gate Discovery Protocol

```text
Gate 1: Pre-register hypothesis & locked config.yaml BEFORE scanning
  ↓
Gate 2: Data hygiene (no silent truncation, bitmasks, unified time, epoch propagation)
  ↓
Gate 3: Mandatory Known-Object Smoke Test (blindly recover known objects of same class)
  ↓
Gate 4: Mandatory Synthetic Injection-Recovery (completeness curve + empirical FAR)
  ↓
Gate 5: Discovery scan + multi-archive precovery + visual cutout inspection
  ↓
Gate 6: Fresh-Agent Adversarial Vetting ("Kill the Candidate" in a zero-context session)
  ↓
Gate 7: Reproducible packaging (code, manifests, honest caveats, or calibrated null)
```

---

## Quickstart (2 Minutes)

### 1. Install the Python CLI (only requires Python ≥ 3.10 & `numpy`)

```bash
git clone https://github.com/chiefautism/sky-search.git
cd sky-search
pip install -e .
```

### 2. Vet any sky coordinate right now

```bash
# Multi-archive check: Gaia DR4, epoch-propagated AllWISE, SIMBAD, VSX, FIRST, Milliquas, eROSITA, ZTF, SPHEREx DR1
sky-search check 70.0761734 -7.7492523

# Download Legacy Survey DR10 optical + residual + unWISE cutouts AND measure g-vs-z FITS centroid & PSF width
sky-search cutouts 70.0761734 -7.7492523 --out cutouts_wdj044018 --prefix wdj044018

# 10-year NEOWISE-R light curve + linear astrometric co-movement vs. stationary chi2 test (IRSA async UWS)
sky-search neowise 70.0761734 -7.7492523 --pmra 24.15 --pmdec -18.24

# Stream a 60-frame SPHEREx DR1/QR3 (0.75-5.01 um) 6-band spectrum purely in RAM (0 bytes FITS written to disk!)
sky-search spherex 70.0761734 -7.7492523 --per-band 10 --out spherex.json

# Scaffold a new pre-registered 7-Gate hunt
sky-search init-run run_001_my_hunt
```

### 3. Install the AI Agent Skill

Drop [`skill/`](./skill/) into your agent's skill directory so your agent automatically follows the 7-Gate Protocol, archive hygiene rules, veteran open-source pipelines (`KBMOD`, `THOR`, `ExoMiner`, `TRICERATOPS`, `gaiamock`, `SNAD/coniferest`, `AstroCLIP/AION`), and Gate 6 adversarial vetting:

```bash
# Claude Code / Codex / Antigravity
ln -s "$(pwd)/skill" ~/.agents/skills/sky-search
# or for Claude Code project-local:
ln -s "$(pwd)/skill" .claude/skills/sky-search
```

---

## Repository Structure

```text
sky-search/
├── src/sky_search/
│   ├── astrometry.py    # Epoch propagation, small-angle separation, Planck blackbody helpers
│   ├── archives.py      # Resilient ESA Gaia DR4, NASA IRSA TAP/UWS async & TAP UPLOAD, VizieR CfA, SIMBAD, ZTF
│   ├── prior_art.py     # Unified multi-archive sanity & contaminant checker
│   ├── cutouts.py       # Legacy Survey DR10 / unWISE JPEGs + pure-numpy griz FITS centroid/PSF checker
│   ├── neowise.py       # 10-yr NEOWISE-R variability & co-movement vs. stationary astrometric fitter
│   ├── spherex.py       # Zero-disk-footprint in-memory SPHEREx DR1/QR3 6-band spectrum extractor
│   ├── residual.py      # Contardo-Hogg style iterative sigma-clipped photospheric residual model
│   └── cli.py           # Unified `sky-search` CLI
├── skill/               # Drop-in AI Agent Skill (SKILL.md + 5 deep reference guides)
├── examples/            # Reproducible case studies for live Skydex discoveries
└── templates/           # Gate 1 config & Gate 6 fresh-agent adversarial referee prompt
```

---

## Scientific Honesty Policy

- **Candidates are candidates, not discoveries** until confirmed by independent follow-up (spectroscopy, AO/JWST imaging, or multi-epoch orbit recovery).
- **Calibrated null results matter:** if a clean search finds zero survivors, publish the exact sky coverage and injection-recovery completeness curve so the community doesn't repeat the same search.
- **Disclose AI assistance transparently** in every report and PR.

Inspired by [Claudestronomy](https://claudestronomy.com), [Skydex](https://skydex.org), Backyard Worlds, SNAD, and the open-source archival astronomy community.

## License

MIT — see [`LICENSE`](./LICENSE).
