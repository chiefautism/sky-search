# Search Playbooks (5 Archival Hunt Tracks)

Choose the playbook matching your target class. Every playbook obeys the 7-Gate Protocol in `SKILL.md` (especially Gate 3 known-object recovery and Gate 4 synthetic injection-recovery).

---

## Track 1: Things That Move (TNOs, Dwarf Planets, Asteroids, Interstellar Objects)

*Inspired by TESS TNO-2 (`2010 WD81`, Koblischke + Claude) and the Rubin/DECam/CFHT galactic-plane dwarf planet candidate (Wolk, Farritor, DePue + Claude).*

### Where the Blind Spots Are
* **Crowded fields (Galactic plane / bulge):** Automated moving-object pipelines routinely mask or drop dense starfields.
* **Below single-frame detection limit:** Slow distant bodies ($>30$ AU) invisible in individual exposures that emerge only after **shift-and-stack** across hundreds/thousands of frames.

### Pipeline Architecture
1. **Image Preparation & Starlight Subtraction (Spend 60%+ of effort here!):**
   * *Why:* Residual starlight from imperfectly subtracted stationary stars aligns along trial motion vectors and creates realistic-looking moving false positives.
   * Build a per-pixel median/trimmed-mean or PCA/regression background model over each observing block (e.g., TESS orbit half), masking momentum dumps, Earth-shine ramps, and cosmic rays.
   * Mask saturated cores, bleed trails, and bright-star diffraction spikes.
   * Normalize per-frame noise variance (`1 / sigma^2` inverse-variance weighting) before stacking.
2. **Shift-and-Stack Grid Search:**
   * Parameterize motion either in local linear velocity `(v_ra, v_dec)` over short baselines (few days) or **barycentric/heliocentric orbital elements / distance-parallax grids** over 27-day TESS sectors (reflex motion from Earth's orbit dominates TNO tracks over >5 days!).
   * Use sigma-clipped or median/trimmed-mean stacks alongside mean stacks—if a detection vanishes in a trimmed-mean stack, it was a single-frame cosmic ray or bright-star residual!
   * **Split-half consistency check:** Require the stacked signal to appear in both the first half and second half of the time baseline independently.
3. **Gate 3 & Gate 4 Calibration:**
   * **Known-object test:** Recover a known TNO/Centaur/MBA in the *same* survey and similar stellar density (validates WCS, parallax/reflex-motion math, and orbit propagator—prevents week-long orbital-code bugs).
   * **Synthetic injection:** Inject fake PSF sources moving on realistic Keplerian orbits directly into raw frames *before* starlight subtraction. Tune subtraction until fake recovery is high and residual-star false alarms drop to near zero.
4. **Multi-Year Archival Precovery (The Gold Standard):**
   * Fit candidate orbits (e.g., `bernstein`/`orbit_fit`/`rebound`/`find_orb` or grid search over compatible orbits) and propagate backward/forward 5–15 years.
   * Query historical image archives (**Pan-STARRS**, **DECam**, **CFHT**, **ZTF**, **SDSS**, **HSC**) for overlapping exposures and extract cutouts at predicted positions.
   * A genuine outer solar system body locks across multiple years with sub-arcsecond astrometric residuals (e.g., $\lesssim 0.1\text{–}0.3"$), ruling out all instrumental artifacts at once.
5. **Prior-Art Check:** Always run **MPC / MPChecker / SkyBoT** at the exact observation epochs before claiming a new body.

---

## Track 2: Things That Transit (Exoplanets, Single Transits, ETVs, Faint/Blended Hosts)

*Inspired by TIC 4206066 (Rabtsevich), RAVEN (Warwick), ExoMiner++ (NASA Ames), and TESS ETV searches (Thornton et al.).*

### Where the Blind Spots Are
* **Single transits & long-period planets** ($P > 27$ d) missed by standard 2-transit TESS SPOC triggers.
* **Faint stars ($T > 13$)** or crowded apertures where QLP/SPOC pipelines are noisier.
* **Eclipse Timing Variations (ETVs)** in known eclipsing binaries (indicating circumbinary or tertiary companions).
* **Vetting open ML candidate lists** (e.g., ExoMiner++'s ~7,000 flagged TESS targets).

### Pipeline Architecture
1. **Light Curve Hygiene:**
   * Inspect **both `SAP_FLUX` and `PDCSAP_FLUX`** (and raw TPF pixel light curves). Never rely solely on `PDCSAP_FLUX`.
   * Filter `QUALITY == 0`; mask known momentum dumps and orbit-edge scattered light ramps.
   * Detrend with an explicit, pre-registered method (e.g., `wotan` biweight/cosine or GP) whose window is $\ge 3\times$ the maximum transit duration.
2. **Search:**
   * Periodic transits: **TLS** (Transit Least Squares, preferred over BLS for limb-darkened shapes) or BLS.
   * Single transits: matched-filter template scan with strict red-noise local scatter normalization.
   * ETVs: measure individual mid-eclipse times in **`BJD_TDB`** with symmetric eclipse models and test O-C residuals against linear ephemeris.
3. **Mandatory Transit Vetting Suite (Before Calling Anything a Candidate):**
   * **Orbital harmonic check:** Reject or heavily scrutinize periods near TESS's 13.7 d orbit ($P \approx 13.7, 6.85, 4.57, 27.4$ d).
   * **Odd vs. Even depth test:** Significant depth difference ⇒ eclipsing binary at $2P$.
   * **Secondary eclipse check:** Inspect phase 0.5 (and eccentric phases) for a secondary dip.
   * **V-shaped vs. U-shaped:** Grazing eclipsing binaries produce V-shaped dips and high impact parameters.
   * **Aperture dependence test:** Compare transit depth in a small aperture vs. a large aperture; if depth *increases* with aperture size, the signal is on a neighbor!
   * **Difference-image centroid check:** Compute `(out-of-transit mean image) - (in-transit mean image)` on the TPF. Verify the dip centroid aligns with the target star (and overlay Gaia DR3 neighbors).
   * **Dilution & Gaia RUWE check:** Compute contamination from all Gaia DR3 stars within 60"; check `ruwe > 1.4` (possible unresolved stellar companion).
   * **Prior-art check:** Query **ExoFOP-TESS** (TOIs, CTOIs, known false positives), SIMBAD, and VSX.

---

## Track 3: Things That Change (Variables, Flares, Deep Dimmings, Transients)

*Inspired by ZTF fading white dwarfs (debris-obscuration events) and Gaia+TESS microlensing (`Gaia23bra b`).*

### Where the Blind Spots Are
* **Fading / disappearing sources** (most alert filters optimize for *brightening* supernovae/flares, missing slow or deep dimmings!).
* **Multi-timescale events** where one survey has sparse multi-year coverage (Gaia/ZTF/WISE) and another has dense short-cadence snapshots (TESS).

### Pipeline Architecture
1. **Forced Photometry Over Alert Streams:** Alert streams drop out when a source fades below detection limit. Always run **forced photometry** (ZTF forced phot, TESS TPF, NEOWISE single-exposure) to measure the true flux floor and upper limits.
2. **Artifact Rejection:**
   * Check per-epoch `catflags == 0`, seeing/FWHM, airmass, moon distance, and sky background correlation.
   * Inspect raw science + difference cutouts at peak/trough epochs to rule out cosmic rays, bad columns, satellite trails, or passing asteroids (check MPC/SkyBoT!).
3. **Cross-Wavelength Diagnostics:**
   * Pair optical dimming (ZTF/Gaia) with mid-IR behavior (**NEOWISE W1/W2**): optical fading + IR brightening is a classic signature of dust/debris obscuration!
   * Place the host on a **Gaia DR3 Color-Magnitude Diagram** ($M_G$ vs $BP - RP$) to classify host type (white dwarf, M-dwarf, giant, YSO).

---

## Track 4: Things That Are Nearby (Brown Dwarfs & Faint High-Proper-Motion Stars)

*Inspired by Backyard Worlds (3,006 L- and T-dwarf candidates from WISE/NEOWISE).*

### Where the Blind Spots Are
* Faint, cold L/T/Y dwarfs invisible in optical surveys (Gaia/Pan-STARRS) that appear only in mid-IR (**unWISE / CatWISE2020 / NEOWISE**) and reveal themselves via **proper motion** across 10–14 years (2010–2024).

### Pipeline Architecture
1. **Selection:** Query **CatWISE2020** / **AllWISE** for significant proper motion (`pmra`, `pmdec` SNR $\ge 5$), red mid-IR color (`W1 - W2 > 0.5` for T/Y dwarfs; check W1/W2 + J/H/K from 2MASS/VHS/UHS for L dwarfs), and clean flags (`cc_flags == '0000'`, `ab_flags == '00'`).
2. **Blink Verification (Non-Negotiable):**
   * Generate time-ordered **unWISE** epoch blink frames (2010 → 2024) + optical overlays (Pan-STARRS / DECam / DSS2).
   * Visually confirm linear, coherent motion across multiple epochs—eliminates blended stationary pairs, diffraction spikes, and WISE latent artifacts.
3. **Optical Non-Detection vs. Saturation Check:** Confirm optical non-detection is genuinely faint (not a saturated bright star or masked region).
4. **Prior-Art Check:** Cross-match against SIMBAD, UltracoolSheet, and CatWISE/Backyard Worlds published catalogs (propagating proper motion to J2000/J2016!).

---

## Track 5: Cross-Archive Anomalies & Dormant Compact Objects (Gaia DR4 / IR-Excess / Roman)

### A. IR-Excess & Dyson-Swarm Candidates (Hardened Against All 9 Skydex Withdrawals)
1. **Cross-Modal Misalignment & Blind Recovery:** Pair Optical/Gaia `(BP-RP, M_G, G-W1)` against Mid-IR `(W1-W2, W2-W3, W3-W4)` and verify blind recovery of known analogs (`BD+20 307`, `TYC 8830-410-1`, `ELG-4`) before trusting new hits.
2. **Mandatory Killers:**
   * **Sub-arcsecond W3/W4 FITS centroiding** against W1/W2 (`hips2fits` `CDS/P/allWISE/W1..W4` or `unWISE`) — kills off-axis Hot DOGs (`2–3"` shifts killed `elg-2`).
   * **Deep radio veto:** Check **LoTSS DR2 (144 MHz)** / **VLASS** / **RACS**, not just shallow NVSS (`2.5 mJy` missed 1–3 mJy AGNs in `elg-2`/`elg-3`).
   * **10-year NEOWISE-R (async TAP) + TESS/ZTF light curves + 3D `(U,V,W)_LSR` kinematics + eROSITA/GALEX:** Separate old quiet field stars from young YSOs/T Tauri stars and variable AGNs.
   * **SPHEREx DR1 (`0.75–5.0 µm`) spectral check WITH 3σ sensitivity calculation:** Never claim PAH exclusion when 3.3 µm sensitivity is only `~1.2–1.6σ`.
   * **Empirical local `P_chance`:** Count actual AllWISE sources matching target `W3` mag & `W1-W3` color in a `1°` cone. Remember: *"unexplained by background contamination ≠ artificial"* (5 of 6 natural debris disks also pass contamination checks!).

### B. Dormant Black Holes & Neutron Stars (Gaia DR4 `nss_two_body_orbit` + `nss_masses`)
1. **Always `LEFT JOIN` `gaiadr4.nss_masses` (+ `_supp`):** `1.58M` rows are NULL (`INNER JOIN` silently drops A-star BH hosts!).
2. **Mandatory Scan-Law & Zero-Point Gates:**
   * Enforce `gaiadr4.spurious_signal` (`astro_scanangle_ampl35_over_error < 5` for $P < 1$ yr).
   * Apply `tentative_parallax_bias` (`+0.025` to `+0.057 mas`) and report the `3σ` lower mass floor.
   * Run **blind global periodogram up to `2,000 d`** on raw epoch astrometry to test long-period scan-law beat aliases (killed `elg-6`, `elg-27`, `elg-29`), plus 9-param scan-angle harmonic (`2ψ, 3ψ`) null and 5-fold CV.
3. **RVS & Triple-Star Exclusion:**
   * Verify `has_systemic_rv = True` before trusting RV dispersion. Check `K_1,RVS / K_1,pred`: `< 0.5×` ⇒ variability artifact; `> 1.45×` ⇒ luminous secondary photocenter dilution (`a_0 < a_1`).
   * Fit UV-to-MIR SED against both a single MS companion (`Δχ²_MS ≥ 100`) and a twin `0.5 M_2 + 0.5 M_2` MS+MS inner binary (`Δχ²_triple ≥ 25`). For giants (`R_1 > 3 R_sun`), anchor `M_1` with asteroseismology (TESS/Kepler) rather than isochrones alone.
   * For `vari_compact_companion`, convert `harmonic_model_params_g` from **magnitudes to relative flux** (`10^(-0.4 Δm)`) before computing Gomel+2021 `m2_min`.

### C. Space-vs-Ground Cross-Survey Transients (Roman / Euclid / Rubin vs Legacy/PS1)
* **Never subtract high-res space catalogs (`0.055"`) from smooth ground Tractor models (`1.2"`)** — 98.4% of hits are pre-existing H II knots/clumps! Always do **2D forward-modeled PSF-convolved pixel subtraction in physical `nJy/px`** in **matched bandpasses** (e.g., `F087` vs `z`, not wide `F062` vs `r` on M-dwarfs), check `Euclid DR1 point_like_prob`, require `≥3` dithers (`Δpix > 10 px`), check predecessor-exposure SCA persistence, and use **L2 heliocentric state vectors (`xobs-hel`)** for JPL `sb_ident`.
