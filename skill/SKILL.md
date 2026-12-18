---
name: sky-search
description: >-
  End-to-end scientific workflow for discovering, vetting, and publishing new
  astronomical objects (moving bodies/TNOs, transits/ETVs, variables/transients,
  nearby brown dwarfs, and cross-archive anomalies) or calibrated null results in
  public sky archives (TESS, Gaia, ZTF, Pan-STARRS, DECam, Rubin, WISE/NEOWISE,
  SDSS, HSC) and packaging findings for Skydex (skydex.org) and Claudestronomy.
  Use when searching public astronomy data, building shift-and-stack or transit
  pipelines, vetting astronomical candidates, running precovery searches, or
  preparing Skydex submissions.
---

# Sky Search (Archival Astronomy Discovery & Vetting)

Rigorous, reproducible workflow for finding real astronomical objects—or publishing calibrated null results and independent audits—in public telescope archives. Designed to prevent the classic failure modes of AI-assisted astronomy: residual starlight artifacts, blending/NEBs, proper-motion mismatches, look-elsewhere p-hacking, and agent confirmation bias.

---

## Reference Map (Load Only What You Need)

* **Data tiers, archive endpoints, bitmasks, time systems & caching:** [archives-and-hygiene.md](./references/archives-and-hygiene.md)
* **Hunt-specific technical playbooks (Moving/TNOs, Transits/ETVs, Variables/Dimmings, Brown Dwarfs, Cross-Archive):** [search-playbooks.md](./references/search-playbooks.md)
* **Veteran open-source pipelines & reusable patterns (KBMOD, THOR, ExoMiner, TRICERATOPS, gaiamock, SNAD, AstroCLIP/AION):** [veteran-pipelines.md](./references/veteran-pipelines.md)
* **Adversarial false-positive vetting & fresh-agent skeptic protocol:** [adversarial-vetting.md](./references/adversarial-vetting.md)
* **Skydex packaging, batching, calibrated nulls & submission rules:** [skydex-submission.md](./references/skydex-submission.md)
* **CLI prior-art & coordinate/time sanity helper:** [check_known_objects.py](./scripts/check_known_objects.py)

---

## Core Operating Principles

1. **Hunt the blind spots, not the clean catalogs.** Automated pipelines already swept bright, isolated sources. Real upside lives in crowded fields (galactic plane/bulge), sub-threshold signals revealed by **shift-and-stack** or phase-folding, multi-archive seams (optical + IR, high-cadence + deep archival precovery), and freshly released surveys.
2. **Pre-register before scanning.** Write target selection, quality cuts, and detection thresholds to a versioned config file *before* inspecting candidates. Document any later change as a new version—never tweak detrending or sigma-clips post-hoc to make one candidate look prettier.
3. **Cache once, manifest everything.** Never re-download the same FITS/TAP data while debugging. Keep raw downloads read-only in `data/raw/` with a `manifest.json` recording exact query, timestamp, row count, truncation check, coordinate frame, and time system.
4. **Never trust a scalar without eyes.** Every candidate must produce visual evidence (cutouts, difference images, phase folds, odd/even splits, multi-survey blinks) that is actually inspected.
5. **Try to kill every candidate.** Treat every detection as an artifact or known object until it survives independent precovery and a fresh-session adversarial skeptic.
6. **Calibrated nulls are first-class results.** A clean non-detection with a measured injection-recovery completeness curve and exact sky/parameter coverage is publishable on Skydex and saves the next researcher from repeating the search.

---

## The 7-Gate Discovery Protocol

Follow these gates in order. **Do not skip Gate 3 or Gate 4 before running Gate 5.**

### Gate 1 — Hypothesis, Blind Spot & Locked Config
* Define the exact target class, sky region, survey(s), and parameter bounds (e.g., period range, motion rate, magnitude limit, color cut).
* Create a run directory (`runs/<run_id>/`) containing `config.yaml` with locked detection thresholds, quality masks, and vetting rules before touching discovery targets.
* Read the relevant track in [search-playbooks.md](./references/search-playbooks.md) and archive rules in [archives-and-hygiene.md](./references/archives-and-hygiene.md).

### Gate 2 — Data Acquisition & Hygiene
* Use server-side filtering (ADQL `WHERE`) for catalogs and targeted cutouts (`TESScut`, `SIA`, `hips2fits`) for pixels; never mirror full surveys blindly.
* Explicitly verify:
  * **No silent truncation** (e.g., Gaia TAP default 2,000-row cap).
  * **Quality bitmasks applied & logged** (`QUALITY`, `cc_flags`, `ph_qual`, `catflags`).
  * **Unified time system** (`BJD_TDB` or `MJD`—never mix `BTJD`, `BKJD`, `HJD`, `JD`, `MJD`).
  * **Epoch-propagated cross-matching** (propagate Gaia DR3 `J2016.0` proper motions to each target survey's observation epoch before cone-matching).
  * **Saturation/crowding checks** so bright saturated stars are not misclassified as "missing optical counterparts."

### Gate 3 — Known-Object Smoke Test (Mandatory)
* Pick at least **one known object** of the exact same class inside the same survey (and ideally a similarly crowded field).
* Run the *unmodified* pipeline on it and verify it recovers the object's published position/orbit/period/depth within expected tolerances.
* *Why:* Catches coordinate-frame flips, orbital-propagation bugs, time-offset errors, and detrending bugs immediately instead of wasting days on silent misses.

### Gate 4 — Synthetic Injection-Recovery Calibration (Mandatory)
* Plant realistic synthetic sources (fake moving PSFs, synthetic transits, synthetic variables) directly into **real archival frames or light curves** (preserving real starfields, correlated red noise, and observing gaps).
* Tune background/starlight subtraction and detrending *on the injections*, not on real candidates.
* Record:
  1. **Completeness curve** (recovery fraction across magnitude/depth/period/rate).
  2. **Empirical false-alarm rate** on shuffled/inverted/control data (do not rely on white-noise Gaussian sigma alone).

### Gate 5 — Discovery Scan & Multi-Survey Precovery
* Run the locked pipeline on the target dataset and log all threshold crossings.
* For every surviving candidate, immediately attempt **independent-archive confirmation or precovery** (e.g., TESS/Rubin discovery → Pan-STARRS/DECam/CFHT/ZTF/WISE archival cutouts spanning years).
* Generate a **diagnostic bundle** per candidate (`runs/<run_id>/candidates/<id>/`):
  * Raw vs. detrended/subtracted data,
  * Pixel cutouts & in-vs-out difference images / blink frames,
  * Multi-survey optical + IR cutouts (`hips2fits` / Pan-STARRS / DECam / WISE),
  * Prior-art query log from [check_known_objects.py](./scripts/check_known_objects.py) (SIMBAD, VSX, ExoFOP-TESS, TNS, MPC, and existing Skydex entries).

### Gate 6 — Fresh-Agent Adversarial Vetting ("Kill the Candidate")
* **Never let the same agent session that found a candidate sign off on it.**
* Launch a fresh subagent (zero prior enthusiasm/context) using the skeptic protocol in [adversarial-vetting.md](./references/adversarial-vetting.md), handing it only the candidate's diagnostic bundle and code paths.
* Its sole mandate is to falsify the candidate (residual starlight, orbital harmonics, NEB centroid shift, odd/even depth mismatch, passing asteroid, saturation dropout, proper-motion mismatch, or prior discovery).
* Every candidate exits Gate 6 with an explicit status: `SURVIVED`, `KILLED (<reason>)`, or `NEEDS_FOLLOWUP (<specific unresolved caveat>)`.

### Gate 7 — Reproducible Packaging & Skydex Output
* Package surviving candidates, candidate batches, independent audits of existing findings, or calibrated null results using [skydex-submission.md](./references/skydex-submission.md).
* Match top-tier Skydex schema standards (zero `ADVISORY` in `scripts/check_finding.py --offline`):
  * Include structured `reproduce:` (`repo`, `command`, `files: [{path, label}]`, `data_inputs`) backed by a frozen `bundle.json` and a stdlib-only offline `reproduce.py`.
  * Include structured `known_check:` (`date`, `sources` including SIMBAD, Gaia DR3/DR4, VSX, eROSITA/NVSS, Skydex dedup, and Zenodo, `result`) and 1–4 `uat:` concepts.
  * For Gaia DR4 astrometric binaries, always report the **5-parameter `RUWE`/`gof` → 12-parameter `TUWE`/`gof` collapse** and apply the official DPAC **`tentative_parallax_bias`** (`plx_corr = plx_raw - bias`) when reconciling raw `f(M)` with `nss_masses`.
* Before publishing, verify:
  * Code, configs, and query manifests reproduce every plot and number.
  * Caveats explicitly state **what has and has not been ruled out**.
  * AI-agent assistance is disclosed transparently.
  * Bulk candidates are grouped into a single batch entry (`batch_count` + CSV/JSON catalog) rather than separate PRs.

---

## Recommended Workspace Layout

When starting a new search project, scaffold this clean structure:

```text
<project>/
├── data/
│   ├── raw/              # Read-only cached FITS/TAP downloads + manifest.json
│   └── processed/        # Subtracted cubes, calibrated light curves
├── src/                  # Reusable fetch, subtraction, injection, search, vetting modules
├── runs/
│   └── <run_id>/
│       ├── config.yaml   # Locked pre-registered parameters
│       ├── calibration/  # Gate 3 known-object + Gate 4 injection-recovery plots/metrics
│       ├── candidates/   # Gate 5 diagnostic bundles + Gate 6 skeptic reports
│       └── skydex/       # Gate 7 PR-ready markdown, cutouts, and catalog CSV/JSON
└── tests/                # Unit tests for time conversions, epoch propagation, orbit math
```
