# field guide and lore

new to astronomy? this is the plain-english guide to why ordinary people with a laptop and an ai agent are finding real cosmic objects in free public data right now, what everyone is actually hunting for, and why it matters.

![visual field guide to archival astronomy targets](./assets/guide_targets.svg)

## the lore: why laptops can beat nasa pipelines

space telescopes like gaia, wise, tess, spherex, euclid, and rubin dump **petabytes** of raw sky data onto public servers for free. anyone on earth can download the exact same pixels and catalogs that professional astronomers use.

so why is anything left to find? because official telescope pipelines are built to process billions of "normal" stars automatically. anything that sits in a weird corner of parameter space, moves too fast or too slow, hides in a crowded field, or only looks strange when you combine two different telescopes gets dropped on the floor.

a few real stories that started this wave:

- **dan caselden** (a computer security researcher, not an academic) wrote his own infrared blink tool (`wiseview`) and found *"the accident"* (`WISEA J1534-1043`), a 10+ billion year old mutant brown dwarf that every official nasa pipeline missed.
- **melina thevenot** (a citizen scientist in germany) searched public wise data and found `LSPM J0207+3331`, a 3-billion-year-old dead white dwarf still eating a glowing dusty ring of planetary debris.
- **frank kiwy** (a software developer in luxembourg) wrote multi-catalog fusion scripts over billions of rows and discovered 34 new ultracool dwarf binary systems.
- **kareem el-badry** (caltech) mined public gaia astrometry to discover dormant black holes (`gaia bh1`, `bh2`, and the 33 solar-mass `gaia bh3` just 2,000 light-years away) while becoming famous for debunking false-positive black hole claims.
- **the 2025-2026 ai wave** (claudestronomy and [skydex](https://skydex.org)): small teams and solo builders started pairing coding agents with public archives, finding trans-neptunian dwarf planet candidates in rubin/decam/tess data, winning real nasa tess telescope time (`TIC 4206066`), and logging over 1,450 open community findings.

## what people are hunting (and why it matters)

### 1. dormant black holes and neutron stars
**what it is:** dead cores of massive stars that are completely dark because they are not eating gas from a neighbor.  
**how you spot it:** you never see the black hole or neutron star directly. you watch a normal visible star in `gaia dr4` wobble in an ellipse around empty space for years.  
**why it matters:** tells us how massive stars die without blowing their binary partner away, and maps the hidden population of dark remnants in the milky way.  
**example from this repo:** [gaia-dr4-312367065858785024](https://skydex.org/gaia-dr4-312367065858785024) (a 1.86 solar-mass dark companion candidate in a 1,173-day orbit).

### 2. shredded solar systems (dusty white dwarfs)
**what it is:** an earth-sized dead star (white dwarf) surrounded by a glowing warm ring of pulverized asteroids or planets.  
**how you spot it:** the white dwarf is hot and blue in optical light (`legacy survey`, `gaia`), but way too bright in mid-infrared (`allwise`, `neowise-r`, `spherex dr1`) because warm dust (`600-1,200 k`) glows in the infrared.  
**why it matters:** it is a direct preview of what happens to our own solar system in 5 billion years, and spectroscopy of the dust reveals the exact rock chemistry of alien planets.  
**example from this repo:** [wdj044018-dusty-wd](https://skydex.org/wdj044018-dusty-wd) (14.7 sigma w2 excess confirmed with a 60-frame spherex dr1 spectrum).

### 3. distant dwarf planets, tnos, and interstellar visitors
**what it is:** frozen worlds beyond neptune (trans-neptunian objects), hypothetical planet nine, or rocks passing through from other star systems.  
**how you spot it:** they are too faint to see in a single photo. you shift and stack dozens of telescope frames (`rubin`, `decam`, `roman`, `pan-starrs`) along thousands of trial speeds until a faint moving dot pops out of the noise.  
**why it matters:** traces the gravitational history of the outer solar system and catches rare interstellar messengers before they leave forever.

### 4. single-transit exoplanets and white dwarf dippers
**what it is:** planets on wide orbits that cross in front of their star only once during a survey, or clouds of disintegrating planetary debris blocking a dead star for weeks.  
**how you spot it:** a sudden, clean dip in brightness inside `tess` or `ztf` light curves that is not caused by clouds, bad pixels, or a nearby eclipsing star.  
**why it matters:** automated planet finders require 3+ repeating transits, so they miss long-period temperate worlds.

### 5. ultra-cold brown dwarfs and rogue planets
**what it is:** "failed stars" too small to ignite hydrogen fusion, cooling down to room temperature as they drift through the solar neighborhood.  
**how you spot it:** almost invisible in optical telescopes, but visible as tiny dots moving across the sky over 10 years of infrared images (`catwise2020`, `unwise`, `euclid dr1`, `roman`).  
**why it matters:** completes the census of our nearest cosmic neighbors within 20-50 light-years.

### 6. strong gravitational lenses
**what it is:** a massive foreground galaxy whose gravity bends light from a distant background galaxy into a glowing blue arc or ring (an einstein ring).  
**how you spot it:** visual computer-vision search (`zoobot`, `aion-1`) over sharp space/ground cutouts (`euclid dr1`, `legacy survey dr10`, `roman`).  
**why it matters:** weighs dark matter directly and acts as a natural cosmic magnifying glass for the early universe.

### 7. dyson swarms (legendary tier)
**what it is:** a hypothetical megastructure collecting starlight. by the second law of thermodynamics, any collector must radiate `100-700 k` waste heat in the mid-infrared.  
**how you spot it:** an old, quiet main-sequence star with a huge `w3`/`w4` mid-infrared excess and zero optical or radio contaminants.  
**the catch:** in 2026, jwst/miri proved that top wise candidates (`project hephaistos d and e`) were actually background dusty galaxies (`hot dogs` at `z ~ 0.9` and starbursts at `z ~ 0.4`) hiding within 1 arcsecond of the star. even so, the exact same search finds real extreme planetary collisions (like our [tic-203332157-mid-ir-excess](https://skydex.org/tic-203332157-mid-ir-excess)) and sets real scientific upper limits.

## why 99% of newbie "discoveries" are fake

before getting excited about an outlier, check the 4 classic traps:

1. **unpropagated proper motion:** nearby stars move across the sky. matching a 2017 gaia star to a 2010 wise catalog without moving the coordinates backward misses the star and grabs a random background galaxy.
2. **background galaxy photobombs:** wise pixels are huge (6-12 arcseconds). a faint red galaxy sitting right behind a star looks identical to a dusty disk or dyson swarm until you check high-resolution optical residuals (`ls dr10`) and sub-pixel centroids.
3. **trials-factor illusion:** if you scan 100,000 stars, a "1 in 50,000" coincidence will happen twice by pure luck. always calculate chance-alignment odds against the full parent sample.
4. **ai confirmation bias:** never let the same chat session that found a candidate sign off on it. hand the raw data and cutouts to a brand-new skeptical agent session whose only job is to kill it.

## try your first real check in 2 minutes

```bash
git clone https://github.com/chiefautism/sky-search.git
cd sky-search
pip install -e .

# pull live gaia dr4, allwise, catwise, simbad, radio, ztf, and spherex data for a real dusty white dwarf:
sky-search check 70.0761734 -7.7492523

# download real legacy survey dr10 optical + residual cutouts and measure sub-pixel centroid shift:
sky-search cutouts 70.0761734 -7.7492523 --out my_first_check
```

for the full CLI and 7-gate protocol, go back to [`readme.md`](./readme.md).
