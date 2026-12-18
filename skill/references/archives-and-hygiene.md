# Public Archives & Data Hygiene

Reference for choosing the right data tier, querying public archives without silent errors, and enforcing coordinate/time/bitmask hygiene.

---

## 1. The Three Data Tiers

| Tier | Typical Size | Access Pattern | Best For | Key Trap |
| :--- | :--- | :--- | :--- | :--- |
| **1. Catalogs / Tables** | KB–GB | Server-side TAP/ADQL (`astroquery`, `pyvo`) | Cross-archive anomalies, proper-motion brown dwarfs, target pre-selection, precovery | Only contains objects above single-frame catalog thresholds; silent row caps (`TOP 2000`) |
| **2. Time Series / Light Curves** | MB–GB | `lightkurve`, IRSA/ZTF forced photometry | Transits, ETVs, flares, dimming stars, variables | Pre-detrended flux (`PDCSAP`) can erase long signals or mask neighbor blends |
| **3. Raw Pixels / Image Cubes** | GB–TB | Targeted cutouts (`TESScut`, `SIA`, `hips2fits`, single tiles) | Sub-threshold shift-and-stack TNOs, crowded galactic plane, centroid/difference-image vetting | Never download full surveys; always cache per-tile locally |

---

## 2. Primary Public Archives Cheat Sheet

| Archive | What It Holds | Pixel / Angular Scale | Cadence & Baseline | Key Quality Flags & Gotchas | Primary Python Access |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TESS** | All-sky FFIs + 2-min / 20-sec target light curves | **21"/px** (huge! heavy blending) | 30m → 10m → **200s** (since 2022), 2018–present | `QUALITY == 0`; watch **13.7d / 6.85d / 27.4d** orbital harmonics, momentum dumps, scattered Earth/Moon light | `lightkurve`, `astroquery.mast` (`Tesscut`, `Observations`) |
| **Kepler / K2** | ~150k stars (Kepler) + ecliptic campaigns (K2) | 4"/px | 30m / 1m, 2009–2018 | `QUALITY == 0`; K2 6-hr thruster roll systematics | `lightkurve`, `astroquery.mast` |
| **Gaia DR3** | 1.8B sources, 1.46B parallaxes & proper motions, BP/RP spectra | ~0.1–0.4" effective | Epoch **J2016.0** | `ruwe` (>1.4 hints unresolved binary/astrometric noise), `ipd_frac_multi_peak`, default **2,000-row TAP cap** | `astroquery.gaia` |
| **ZTF** | Repeated northern-sky optical imaging + alert stream | 1.0"/px | ~2-night cadence, 2018–present | `catflags == 0` (critical!), `maglimit`, bright-star ghosts, cosmic rays | `astroquery.irsa`, Lasair/ALeRCE/ANTARES APIs, ZTF forced phot |
| **Pan-STARRS (PS1)** | 5-band ($grizy$) imaging of 3/4 sky, stacked + multi-epoch | 0.25"/px | 2010–2014 (great for TNO precovery) | Bright stars saturate ($<13.5$ mag) and drop out of catalogs | `astroquery.mast` (`Catalogs`), PS1 image cutout service |
| **DECam / DES** | Deep southern-sky imaging (~5,000 sq deg DES + public PI programs) | 0.26"/px | 2012–present | Chip gaps, bleed trails, scattered light; excellent for deep precovery | NOIRLab Astro Data Lab (`dl`), `pyvo` SIA/TAP |
| **Gaia DR4 (Dec 2026)** | 2.8B sources, **5.5-yr epoch astrometry/photometry/RVS**, `nss_two_body_orbit` (5.94M orbits), `bh_two_body_orbit` (126 BHs), `nss_masses` | ~0.1–0.4" effective | Epoch **J2017.5**, 5.5-yr baseline | **CRITICAL:** (1) Check `gaiadr4.spurious_signal` (`astro_scanangle_ampl35_over_error < 5` for $P<1$ yr); (2) **Always `LEFT JOIN` `nss_masses`** (1.58M rows NULL); (3) Apply `tentative_parallax_bias` (`+0.025..0.057` mas); (4) Check `has_systemic_rv = True`; (5) `vari_compact_companion` `harmonic_model_params_g` is in **mag**, not flux! | `https://gea.esac.esa.int/tap-server/tap/sync` + CDN77/ESA epoch Parquet |
| **SPHEREx DR1 (Nov 2026)** | All-sky 102–116 channel IR spectrophotometry (`0.75–5.0 µm`) | 6.2"/px | 2025–2026 all-sky spectral cube | Exclude flagged pixels; watch D5/D6 detector gap (`3.23–3.34 µm`); **always compute 3σ EW/flux sensitivity** (faint ~1 mJy PAH non-detections are only ~1.2–1.6σ!) | IRSA TAP `spherex.obscore` + S3 `nasa-irsa-spherex` |
| **Euclid DR1 (Nov 2026)** | 1,900 sq deg space-quality optical/NIR (900M galaxies, 160M spectra, 15k+ lenses) | 0.1"/px (`VIS`), 0.3"/px (`NISP`) | 2024–2025 (pre-2026 deep NIR reference) | Check `spurious_flag == 0` and **`point_like_prob`** (decisively separates resolved `z~1.5-2.5` ERO galaxies from point transients!) | IRSA TAP `euclid_dr1_mer_catalogue_wide_survey` / ESA TAP |
| **Roman WFI (Dec 2026)** | Public commissioning (`216.85 deg²`, 50 sky programs + 3 dark cal) | `0.110"/px` (L2), `0.055"/px` (L3 coadd) | 2026+ | Check 6-fold diffraction spiders (`r < 1.5"`), `F146` saturation (`G < 14.5`), predecessor-exposure SCA persistence, `_asn.json` `vparity` WCS, and **L2 heliocentric state vectors (`xobs-hel`)** for JPL `sb_ident`! | Anonymous S3 `s3://stpubdata/roman/public/` (HTTP-Range cutouts) |
| **Rubin DP2 / PPDB** | Deep wide-field southern-sky coadds, visit/diff images (`dp2.DiaSource`, `ppdb.DiaSource`) | 0.2"/px | 2025–present | Crowded galactic plane under-searched; moving-object ADES `.psv` linkages verified via `rubin-sarc-check` (`chi2/dof <= 2.0`, TAI→UTC 37s check) | Rubin RSP / `usdf-rsp-dev.slac.stanford.edu/verify-discovery/` |
| **LoTSS DR2 (LOFAR)** | Deep 144 MHz northern-sky radio (~0.1 mJy RMS — **25× deeper than NVSS!**) | 6" FWHM | Northern sky | **Mandatory deep radio veto** for IR-excess / passive-galaxy claims — catches 1–3 mJy radio AGNs that NVSS (`2.5 mJy`) misses! | ASTRON / VizieR LoTSS DR2 |
| **WISE / NEOWISE** | All-sky mid-IR (W1 3.4µm, W2 4.6µm; AllWISE also W3/W4) | ~6" FWHM | 2010–2011 + 2013–2024 (>20 passes) | `cc_flags == '0000'`, `ph_qual` (`A`/`B`), `qual_frame > 0`, `saa_sep > 0`, `moon_masked == '00'`; beware bright-star **latents/ghosts** | `astroquery.irsa`, `unWISE` coadds/cutouts, `CatWISE2020` |
| **HSC-SSP** | Deep Subaru 5-band optical (PDR3: 670–1,470 sq deg) | 0.17"/px | 2014–2021 | Requires free non-commercial registration | HSC PDR3 portal / SQL |
| **SDSS** | >1/3 sky optical imaging + millions of optical/IR spectra | 0.4"/px | 2000–present | Great for spectral classification & historical baseline | `astroquery.sdss` |

---

## 3. Non-Negotiable Data Hygiene Rules

### A. Time Systems (Never Mix Silently)
Always convert timestamps to a single canonical scale—preferably **`BJD_TDB`** (for periodic/transit/ETV work) or **`MJD_UTC` / `JD_TDB`** (for solar-system astrometry, clearly labeled):
* TESS `BTJD` = `BJD_TDB - 2457000.0`
* Kepler `BKJD` = `BJD_TDB - 2454833.0`
* `MJD` = `JD - 2400000.5`
* **Warning:** Light-travel time across Earth's orbit is **±8.3 minutes** (~500 s). Mixing `JD_UTC` and `BJD_TDB` destroys ETV curves and multi-year phase folding. Use `astropy.time.Time` with explicit `scale` and `light_travel_time(..., kind='barycentric')`.

### B. Epoch-Propagated Cross-Matching
When matching Gaia DR3 (`epoch = J2016.0`) to 2MASS (~2000), Pan-STARRS (~2012), WISE (2010–2024), or Rubin (2025+):
1. Propagate Gaia `(ra, dec)` using `pmra`, `pmdec` (remember `pmra` in Gaia already includes $\cos\delta$!) via `astropy.coordinates.SkyCoord.apply_space_motion(new_obstime=...)`.
2. **Never** run a naive 1–2" static cone search across a 10-year baseline without proper-motion propagation, or high-PM nearby stars will falsely appear as "optical dropouts" or "new IR-only objects."

### C. Saturation & Crowding Awareness
* If an IR source (WISE) has "no optical counterpart" in Pan-STARRS or ZTF, **always check DSS / Gaia / 2MASS / image cutouts** first—very bright stars ($r \lesssim 13$) saturate and are omitted from deep optical catalogs.
* Always query Gaia DR3 within **at least 2× the PSF FWHM** (e.g., 60–100" around a TESS target; 15–20" around a WISE target) to map all potential blending neighbors and compute dilution factors.

### D. Server-Side Query Safety & Local Caching
1. **Row-cap guard:** After every TAP/ADQL query, assert `len(table) < row_limit`. If equal, partition the query by sky tile (HEALPix or RA/Dec boxes) rather than proceeding with truncated data.
2. **Read-only raw cache:** Save raw fetched files in `data/raw/<survey>/<query_hash>/` with a `manifest.json`:
   ```json
   {
     "survey": "TESS",
     "query": "sector=72, ra=..., dec=..., size=64x64",
     "fetched_utc": "2026-12-13T20:00:00Z",
     "row_count": 12450,
     "truncated": false,
     "time_system": "BTJD (BJD_TDB - 2457000)",
     "quality_filter": "QUALITY == 0",
     "dropped_fraction": 0.042
   }
   ```
3. **Instant visual cutouts:** Use `astroquery.hips2fits` to pull aligned PNG/FITS cutouts across Pan-STARRS, DECam, DSS2, 2MASS, and unWISE in seconds for human + skeptic inspection.
