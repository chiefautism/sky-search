# Adversarial Vetting ("Kill the Candidate")

AI agents suffer from confirmation bias: once a pipeline flags an exciting signal, the same session tends to explain away red flags. **Gate 6 requires a fresh, unprimed subagent session** whose sole objective is to falsify the candidate.

---

## 1. Universal Kill Checklist (Run Every Applicable Check)

### A. Data & Code Integrity
- [ ] **Time-system bug?** Were `JD`, `MJD`, `HJD`, `BTJD`, `BKJD`, or `UTC`/`TDB` mixed anywhere?
- [ ] **Coordinate / epoch bug?** Was Gaia `J2016.0` proper motion propagated before cross-matching? Are `pmra` ($\mu_\alpha \cos\delta$) conventions handled properly?
- [ ] **Silent truncation?** Did any TAP/ADQL query hit its row limit (e.g. 2,000 rows)?
- [ ] **Quality flags respected?** Were `QUALITY != 0` (TESS), `catflags != 0` (ZTF), or `cc_flags != '0000'` (WISE) points accidentally kept?
- [ ] **Detrending artifact?** Does the signal survive in raw/un-detrended data (`SAP_FLUX` or un-smoothed pixels), or only after aggressive filtering?

### B. Instrumental & Environmental Artifacts
- [ ] **Survey orbital/cadence harmonic?** (TESS 13.7d, 6.85d, 27.4d; K2 6-hr thruster roll; sidereal 1-day alias in ground surveys like ZTF.)
- [ ] **Momentum dump / stray light / planet scatter / SAA?** Does the event coincide with a TESS downlink/momentum dump, Moon proximity, **bright-planet scatter (e.g., Venus/Jupiter)**, telescope refocusing, or WISE SAA passage?
- [ ] **Detector geometry & grazing cosmic rays?** Does the anomaly align with detector rows/columns, across-scan pixel offsets, or optical ghost lines? For single-epoch/transient claims, compare against grazing cosmic-ray morphology and require **cross-CCD / multi-epoch** repeatability.
- [ ] **Residual starlight / ghost / diffraction spike?** In shift-and-stack or cutouts, does the track cross a bright star, spike, bad column, or chip edge? Does it survive a **trimmed-mean / median stack** and **split-half time test**?
- [ ] **Pipeline-only or velocity-alignment spectral artifact?** For spectral features or biosignature claims, verify the signal survives an **independent reduction pipeline** and is not created by telluric/detector features aligning during velocity shifting.
- [ ] **Single-frame cosmic ray / satellite?** Does removing the single highest-weight frame destroy the detection?

### C. Astrophysical False Positives
- [ ] **Nearby/Background Eclipsing Binary (NEB/BEB)?** Check Gaia DR3 neighbors within 2× PSF FWHM (60–100" for TESS; 15" for WISE). Compare small vs. large aperture depth and inspect the **in-transit vs. out-of-transit difference image centroid**.
- [ ] **Eclipsing binary masquerading as a planet?** Check odd vs. even transit depths, secondary eclipse at phase 0.5, V-shape, and Gaia `ruwe > 1.4`.
- [ ] **Passing solar-system body?** Check **MPC / SkyBoT** at the exact epoch of any single transit, flare, or transient.
- [ ] **Saturation dropout?** If an IR source appears "optically invisible," check DSS2/Gaia/2MASS—is there a bright saturated star right on top of it?

### D. Statistical, Control-Experiment & Look-Elsewhere Sanity
- [ ] **Look-elsewhere / red noise:** Is the claimed significance calibrated against **empirical shuffled/control data** (not just white-noise Gaussian sigma)?
- [ ] **Forensic control suite (gold standard for serious surveys):**
  * *Displaced footprints:* Shift exact detector polygons by `Δl ∈ {+20°, -20°, +35°, -35°}` at fixed Galactic latitude `b` to measure empirical background yield.
  * *Reverse archival control:* Run the pipeline backward (archival present → new epoch absent) to expose single-epoch streaks and uncatalogued high-PM M-dwarfs.
  * *Predecessor-exposure persistence:* Check chronologically preceding exposures on the same detector/SCA for bright-star latents.
  * *Scan-law beat aliases (Gaia DR4):* Check `gaiadr4.spurious_signal` (`astro_scanangle_ampl35_over_error < 5` for $P < 1$ yr), run a blind periodogram to `2,000 d` on raw epoch astrometry, and test `K_1,RVS / K_1,pred ≈ 1.0` (only when `has_systemic_rv = True`).
  * *Parallax zero-point & magnitude-vs-flux hygiene:* Recompute mass/velocity floors with Gaia DR4 `tentative_parallax_bias`; verify harmonic amplitudes are converted from mag to flux before compact-companion mass cuts.
- [ ] **Post-hoc tuning & deterministic verification:** Was the candidate found using pre-registered `RULES.md` / `config.yaml` thresholds? Does a fast, stdlib-only `verify_offline.py` script reproduce every quoted number from bundled tables?
- [ ] **Sensitivity honesty:** For any non-detection veto (e.g., NVSS radio, SPHEREx 3.3 µm PAH), did you verify the **actual 3σ depth** (shallow ~1.5σ non-detections or 2.5 mJy NVSS limits do NOT rule out 1 mJy LoTSS AGNs or faint PAH!)?

### E. Prior-Art & Rediscovery
- [ ] **Already known?** Checked **SIMBAD**, **VSX**, **ExoFOP-TESS** (TOIs, CTOIs, known FPs), **TNS**, **MPC/SkyBoT**, **arXiv**, and existing **Skydex** (`macrogrants/skydex`) entries?

---

## 2. Fresh-Agent Skeptic Prompt Template

When delegating Gate 6 to a fresh subagent (e.g., `invoke_subagent` with `research` or `self` in a clean context), use this exact prompt structure:

```text
You are an adversarial astronomy referee. Your ONLY job is to FALSIFY the candidate
in `runs/<run_id>/candidates/<candidate_id>/`. Assume the signal is an artifact,
a blend, a code bug, or an already-known object until proven otherwise.

Inspect:
1. `runs/<run_id>/config.yaml` (were thresholds locked or tuned post-hoc?)
2. `data/raw/.../manifest.json` (any truncation, missing quality masks, time-system mismatch?)
3. The candidate's code, diagnostic plots, cutouts, and difference images.
4. Prior-art logs (SIMBAD, VSX, ExoFOP, TNS, MPC, Skydex).

Work through every applicable item in the Universal Kill Checklist.
Return a blunt referee report ending with ONE verdict:
- KILLED: <exact failure mode and evidence>
- NEEDS_FOLLOWUP: <what survived, and the exact unresolved false-positive hypotheses>
- SURVIVED: <why every standard false positive was quantitatively ruled out, plus remaining caveats>
```

---

## 3. Human Eye Check (Before Publishing)

Even if a fresh skeptic agent marks a candidate `SURVIVED`, **never skip human/expert eyes**—separate AI agents can share blind spots. Always include clean visual cutouts, difference images, and light curves so a human astronomer (or the Claudestronomy/Skydex community) can verify the signal in 30 seconds.
