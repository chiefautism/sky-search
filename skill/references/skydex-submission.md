# Skydex Packaging & Submission Guide

**Skydex** (`https://skydex.org/`, GitHub repo `macrogrants/skydex`) is the open, timestamped public index for archival astronomical discoveries, independent audits/refutations, and calibrated null results.

---

## 1. Before Preparing a Submission

1. **Fetch the latest official spec first:** Before opening a PR or finalizing markdown frontmatter, always check the live machine-readable instructions at:
   * `https://skydex.org/submit.txt`
   * `findings/_template.md` in `macrogrants/skydex`
2. **Verify data eligibility:** All supporting data must come from **public, non-embargoed** telescope archives (e.g., MAST/TESS/Kepler/HST/JWST/Roman, ESA Gaia, NOIRLab DECam, Rubin public releases, ZTF, Pan-STARRS, WISE/NEOWISE, SDSS, Euclid, SPHEREx).
3. **Check for duplicates on Skydex itself:** Search existing `macrogrants/skydex` entries before submitting. If the object is already listed, consider submitting an **independent follow-up, audit, or refutation** instead of a duplicate discovery.

---

## 2. Four Supported Submission Types

| Type | When to Use | Key Requirements |
| :--- | :--- | :--- |
| **Single Discovery / Candidate** | 1–a few high-confidence vetted objects | Coordinates (ICRS + epoch), survey/data IDs, diagnostic plots/cutouts, reality checks, prior-art check, explicit caveats |
| **Batched Catalog** | Dozens or hundreds of candidates from one search | **Do NOT open separate PRs per object.** Group into ONE entry using `batch_count` + attached CSV/JSON catalog (Solar System batches with orbital elements render in 3D on Skydex) |
| **Independent Audit / Refutation** | You re-tested a published or Skydex candidate and confirmed or falsified it | Link to original entry/paper, reproducible counter-evidence (e.g., centroid shift, precovery mismatch, prior-art ID) |
| **Calibrated Null Result** | Your search found no new objects, with well-measured sensitivity | Exact sky/target coverage, parameter space searched, injection-recovery completeness curve, and empirical false-alarm calibration |

---

## 3. Mandatory Content Checklist (Claudestronomy + Skydex Standards)

Every packaged entry in `runs/<run_id>/skydex/` must include:

- [ ] **Clear title & category** (Solar System, Exoplanet, Compact Object, Star/Transient, Extragalactic/Lens, Audit, or Null Result).
- [ ] **Exact provenance:** Archive names, target/sector/exposure IDs, observation epochs, and canonical coordinates/time system (`BJD_TDB` / `MJD`).
- [ ] **Method summary & reproducibility:** Link to code/config (or exact query/algorithm parameters) so another researcher can reproduce the result from scratch.
- [ ] **Calibration evidence:** Known-object recovery proof + synthetic injection-recovery summary (especially critical for nulls and shift-and-stack finds).
- [ ] **Reality & prior-art checks:** Explicit results of SIMBAD, VSX, ExoFOP-TESS, TNS, MPC/SkyBoT, and Skydex cross-checks, plus pixel/cutout/centroid checks.
- [ ] **Honest caveats:** Explicitly list **what has NOT been ruled out** (e.g., "not statistically validated as a planet; unresolved companion within 1" not ruled out by speckle imaging"). Never overclaim a candidate as confirmed.
- [ ] **Visual evidence:** Clean, labeled PNG cutouts, phase folds, or blink panels committed alongside the entry.
- [ ] **AI-assistance credit:** Brief, transparent acknowledgment of which AI agent/model assisted in coding, data processing, or vetting.

---

## 4. Public-Record Etiquette (Retractions)

* **Never delete a published finding** if it later turns out to be an artifact, blend, or previously known object.
* Instead, open an update PR setting `withdrawn: true` in the entry's frontmatter and add a brief note explaining *why* it was withdrawn. Preserving the timestamped history and failure reason helps the whole community avoid the same false positive.
