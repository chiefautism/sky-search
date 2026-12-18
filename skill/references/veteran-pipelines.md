# Veteran Open-Source Discovery Pipelines & Patterns

Battle-tested open-source pipelines maintained by professional survey teams and active discovery groups. **Check this map before writing a new search or vetting script from scratch**—either install the library directly or adopt its core architectural pattern.

---

## 1. Dormant Compact Objects & Gaia Astrometric Binaries

* **`gaiamock`** — [kareemelbadry/gaiamock](https://github.com/kareemelbadry/gaiamock) *(Kareem El-Badry et al. — Gaia BH1/BH2/BH3 & dormant NS searches)*
  * **What it does:** Forward-models realistic 1D Gaia epoch astrometry under the actual Gaia scanning law, passes synthetic binaries/planets/noise through the Gaia astrometric fitting cascade, and calibrates false-positive rates for `nss_two_body_orbit` and high-`RUWE` sources.
  * **Pattern to adopt:** Never trust `nss_two_body_orbit` or `nss_masses` at face value. Forward-model (or stress-test) whether the Gaia scan law, observation count (`N_obs`), and period (`P` near 91d / 182d / 365d aliases) can produce a spurious orbit from noise or an unresolved blend. Always pair astrometric mass inference with SED triple-star exclusion (e.g., two main-sequence stars mimicking a dark companion).

---

## 2. Mid-IR Excess, Extreme Debris Disks & Technosignatures

* **Contardo & Hogg (2024)** — Contextual data-driven mid-IR excess search across 5M FGK stars (Gaia DR3 + 2MASS + unWISE).
  * **Pattern to adopt:** Replace brittle hard color cuts (`W1 - W4 > threshold`) with a contextual regressor/anomaly detector predicting `(W3, W4)` from `(G, BP, RP, J, H, K, W1, W2, parallax, E(B-V))` and ranking by standardized residual. This automatically accounts for spectral type and interstellar reddening.
* **Project Hephaistos** *(Suazo et al. 2024 + JWST follow-up lessons)*
  * **Pattern to adopt:** The dominant contaminant for mid-IR excess stars—especially M dwarfs—is a faint, optically invisible **background dusty starburst galaxy (DOGs/SMGs)** aligned within the 6"–12" WISE beam. Mandatory kills:
    1. Sub-arcsecond FITS centroid comparison between `W1/W2` and `W3/W4`.
    2. Radio cross-match (`FIRST`, `NVSS`, `VLASS`, `LoTSS`) to catch radio-loud AGN/starbursts.
    3. Deep optical residual inspection (`Legacy Survey DR10` model-subtracted residuals, `Pan-STARRS`, `HSC`).

---

## 3. Nearby Brown Dwarfs & Faint Moving IR Sources

* **`WiseView`** — [backyardworlds/wiseview](https://github.com/backyardworlds/wiseview) *(Dan Caselden / Backyard Worlds)*
  * **What it does:** Interactive and API-driven multi-epoch unWISE/NEOWISE flipbooks with background subtraction and local contrast stretching to expose sub-pixel proper motion and variability.
* **`unWISE-verse`** — [coolneighbors/unWISE-verse](https://github.com/coolneighbors/unWISE-verse)
  * **What it does:** Python pipeline pulling multi-epoch unWISE cutouts via the WiseView API to build motion flipbooks for ultracool dwarf vetting.
* **`sedkit`** — [BDNYC/sedkit](https://github.com/BDNYC/sedkit) & **`astrodb-template-db`** — [astrodbtoolkit/astrodb-template-db](https://github.com/astrodbtoolkit/astrodb-template-db)
  * **What they do:** Standard Python SED fitting (`L_bol`, `T_eff`, spectral type) and schema management for brown dwarfs and ultracool stars.
  * **Pattern to adopt:** Never confirm a CatWISE/AllWISE proper-motion candidate from catalog `pm` alone; always verify coherent motion across multi-epoch unWISE image flipbooks and check against optical non-detections (`Pan-STARRS`/`DECam`) with saturation guards.

---

## 4. Moving Solar System Objects (TNOs, Asteroids, Interstellar Visitors)

* **`KBMOD`** — [dirac-institute/kbmod](https://github.com/dirac-institute/kbmod) *(UW DiRAC Institute — Kernel-Based Moving Object Detection)*
  * **What it does:** GPU-accelerated maximum-likelihood shift-and-stack across dozens of exposures along thousands of trial linear trajectories, reaching 1–2 mag deeper than single-frame limits.
  * **Pattern to adopt:** Standard shift-and-stack cascade: `difference imaging → σ-clipped outlier/cosmic-ray rejection → GPU likelihood shift-and-stack → PSF-shape / CNN stamp vetting` to kill diffraction spikes and stationary residuals.
* **`THOR`** — [moeyensj/thor](https://github.com/moeyensj/thor) *(B612 Asteroid Institute — Tracklet-less Heliocentric Orbit Recovery)*
  * **What it does:** Links single-detection nights across sparse surveys without requiring intra-night tracklets.
  * **Pattern to adopt:** Project sky detections onto a heliocentric test-orbit frame at trial heliocentric distances `r`; curved topocentric arcs collapse into nearly straight lines, making cross-night and cross-survey linking dramatically cleaner.

---

## 5. Exoplanet Transits & Statistical Vetting (TESS / Kepler)

* **`ExoMiner`** — [nasa/ExoMiner](https://github.com/nasa/ExoMiner) *(NASA Ames — 300+ validated planets, ~7,000 TESS candidates)*
  * **What it does:** Multi-branch deep CNN ingesting **5 synchronized views** of every transit signal: full-orbit phase fold, local transit zoom, odd-vs-even transits, secondary eclipse check, and **pixel centroid shift**—with per-branch explainability scores.
  * **Pattern to adopt:** Never vet a transit from a 1D phase-folded light curve alone; always evaluate odd/even depth consistency, secondary eclipse, and in-vs-out-of-transit pixel difference centroid shift together.
* **`TRICERATOPS`** — [stevengiacalone/triceratops](https://github.com/stevengiacalone/triceratops)
  * **What it does:** Community-standard Bayesian statistical validator for TESS candidates, computing `FPP` (False Positive Probability) and `NFPP` (Nearby False Positive Probability) using every real Gaia neighbor inside the TESS aperture.
* **Companion TESS/Kepler stack:**
  * `Wotan` — robust biweight/spline detrending (outperforms naive Savitzky-Golay for transit preservation).
  * `TLS` (Transit Least Squares) — limb-darkened transit search (~10–15% higher SNR than box-shaped BLS).
  * `eleanor` — FFI light-curve extraction with background and PSF/aperture options.

---

## 6. Transients, Variables & Active Anomaly Detection (ZTF / Rubin LSST)

* **SNAD Virtual Laboratory** — [snad-space](https://github.com/snad-space) (`light-curve`, `coniferest`)
  * **What it does:** High-speed Rust/C++ light-curve feature extractor (`light-curve`) paired with **Active Anomaly Detection** (`coniferest`: Isolation Forest / Pine Forest with human-in-the-loop feedback).
  * **Pattern to adopt:** Instead of writing 20 fragile heuristic cuts to suppress artifacts, label 20–50 top outliers as `artifact` vs. `interesting` in an active-learning loop; the model reweights feature space and eliminates recurring survey junk far faster than manual rules.
* **Fink Broker** — [astrolabsoftware/fink-broker](https://github.com/astrolabsoftware/fink-broker) & [fink-science](https://github.com/astrolabsoftware/fink-science)
  * **What it does:** Spark-based ZTF/LSST alert broker integrating SNAD's `light-curve` features and unsupervised anomaly scoring into real-time alert streams.
* **ALeRCE & AMPEL** — [alercebroker](https://github.com/alercebroker) (plus `AnomalyALeRCE`), [AmpelProject](https://github.com/AmpelProject)
  * **What they do:** Modular multi-stage alert brokers separating transient, periodic, and stochastic variability classes before outlier scoring.
* **`Astronomaly`** — [MichelleLochner/astronomaly](https://github.com/MichelleLochner/astronomaly)
  * **What it does:** General-purpose active-learning anomaly detection framework supporting both **image cutouts** and **light curves / spectra**.

---

## 7. Astronomical Foundation Models & Cross-Modal Embeddings

* **`AstroCLIP`** — [PolymathicAI/AstroCLIP](https://github.com/PolymathicAI/AstroCLIP)
  * **What it does:** Contrastive self-supervised foundation model aligning Legacy Survey optical image cutouts with DESI galaxy/stellar spectra in a shared embedding space.
* **`AION`** — [PolymathicAI/AION](https://github.com/PolymathicAI/AION)
  * **What it does:** Omnimodal astronomical foundation model encoding images, spectra, photometry, and catalog scalars into a unified latent space.
  * **Pattern to adopt:** For cross-archive discovery, rank sources by **cross-modal disagreement** (high cosine distance between image embedding and photometric/spectral/catalog embedding) rather than raw single-modality distance, which is dominated by bright/saturated artifacts.

---

## Cross-Cutting Engineering Principles from Veteran Teams

1. **Multi-view vetting beats single-metric thresholds:** Combine photometry/time-series + pixel centroid/difference image + Gaia neighborhood + multi-wavelength archival checks (the `ExoMiner` & `AstroCLIP` lesson).
2. **Active learning beats infinite manual cuts:** Use 20–50 labeled `artifact` vs. `real` examples (`coniferest` / `Astronomaly`) to carve away systematic junk.
3. **Forward-model the instrument:** Without modeling the telescope's failure modes (`gaiamock` for Gaia scan-law aliases, `TRICERATOPS` for TESS apertures, injection-recovery in real frames for `KBMOD`), top-ranked outliers are almost always instrumental artifacts.
4. **Tiered compute funnel:** Cheap vectorized/SQL/Rust filtering on millions of rows → expensive cutouts, Bayesian FPP, orbit fitting, and visual inspection only on the top tens to hundreds.

---

## Top Practitioners, GitHub Profiles & Distilled Lessons

### A. Professional Archival & Anomaly Leaders

| Person | GitHub | Key Repos | Core Lesson to Steal |
|---|---|---|---|
| **Kareem El-Badry** *(Caltech)* | [github.com/kareemelbadry](https://github.com/kareemelbadry) | `gaiamock`, `binspec` | Be an active **debunker** of your own candidates: forward-model the Gaia scan law and test whether an unresolved double/triple star explains the signal before claiming a dark companion. |
| **David W. Hogg** *(NYU / Flatiron)* | [github.com/davidwhogg](https://github.com/davidwhogg) | `DataAnalysisRecipes`, `AstronomyChallenges`, [astrometrynet/astrometry.net](https://github.com/astrometrynet/astrometry.net) | *"Telescopes don't make catalogues, data analysis does."* Model the generative/noise process and search **residuals**, not brittle hand-picked color thresholds. |
| **Michelle Lochner** *(UWC / SARAO)* | [github.com/MichelleLochner](https://github.com/MichelleLochner) | `astronomaly`, `mgcls.protege` | Pair unsupervised feature extraction with **human-in-the-loop active learning**—a few dozen feedback labels outperform hundreds of static cuts. |
| **Konstantin Malanchev & SNAD** *(CMU / LINCC)* | [github.com/snad-space](https://github.com/snad-space) | `coniferest`, `ztf-viewer`, `zwad`, `snad-ztf-db` | Extract fast vectorized/Rust light-curve features first, run streaming/active isolation forests (`coniferest`), and always inspect raw image cutouts alongside light curves (`ztf-viewer`). |

### B. Citizen-Science Legends (Non-Academic Discoverers Who Beat Official Pipelines)

| Person | GitHub | Key Repos | Core Lesson to Steal |
|---|---|---|---|
| **Dan Caselden** *(Backyard Worlds)* | [github.com/dancaselden](https://github.com/dancaselden) | [backyardworlds/wiseview](https://github.com/backyardworlds/wiseview) | Build a **domain-specific visual blink tool** (`WiseView`) for the exact artifact/signal regime you hunt; human + ML eyes on multi-epoch flipbooks find extreme outliers (`The Accident`) that catalog pipelines drop. |
| **Frank Kiwy** *(Backyard Worlds / unTimely)* | [github.com/fkiwy](https://github.com/fkiwy) | `AstroToolBox`, `unTimely_Catalog_explorer`, `SPExPI` | Move from manual clicking to **programmatic multi-catalog fusion** (Gaia + CatWISE + unTimely + SPHEREx spectra) to scale from 1 object to 30+ peer-reviewed discoveries. |

### C. 2025–2026 AI-Assisted & Skydex Front-Runners

| Person / Handle | GitHub | Notable Work / Specialty | Core Lesson to Steal |
|---|---|---|---|
| **Nolan Koblischke** *(U. Toronto)* | [github.com/astronolan](https://github.com/astronolan) | `AION-Search`, `Gravity-Bench`, `TESS TNO-2` | Use multimodal foundation-model embeddings (`AION`) for semantic sky search, and target **crowded Milky Way fields** that standard pipelines mask out. |
| **Pavel Rabtsevich** | [github.com/MrBoostie](https://github.com/MrBoostie) | `TIC 4206066` (won TESS DDT Program 100) | Pit two independent agent sessions against each other (builder vs. skeptic) and check deep archival precovery—rigorous vetting can win real NASA telescope time. |
| **Anna & Alex Cao** *(Skydex #1, 138+)* | [github.com/pmcao](https://github.com/pmcao) | Fresh **Roman WFI / HST / COSMOS** movers, transients, ELGs | **First-mover advantage on brand-new data releases** (Roman commissioning, Euclid DR1, Gaia DR4, SPHEREx DR1) + disciplined batching and pixel-level diffs. |
| **Varun Mathur** *(Skydex #2, 89+)* | [github.com/twobitapps](https://github.com/twobitapps) | Gaia compact objects / NS, WD debris disks, co-orbitals | Combine automated catalog funnels with multi-survey SED & archival null checks. |
| **@SinatrasC** *(Skydex, 32+)* | [github.com/SinatrasC](https://github.com/SinatrasC) | Roman WFI eclipsing binaries & high-velocity WDs | **Holdout observing-block test:** always validate a time-series detection on raw pixels and a held-out observing block the search never touched. |
| **Nikhil Vinay Sharma / @pharaouk / @hparadiz / @Belzedar94 / @MarceColl** | [github.com/nnnvs](https://github.com/nnnvs), [github.com/pharaouk](https://github.com/pharaouk), [github.com/hparadiz](https://github.com/hparadiz), [github.com/Belzedar94](https://github.com/Belzedar94), [github.com/MarceColl](https://github.com/MarceColl) | Dark companions, hypervelocity stars, TNOs/movers, calibrated exclusion maps | Publish both clean multi-epoch arcs **and** calibrated exclusion/null maps (e.g. Planet Nine / Dyson sphere limits) with reproducible code in `code/<id>/`. |

