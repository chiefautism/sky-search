# field guide and lore

why people with a laptop and an ai agent are finding real cosmic objects in free public sky data, what they are hunting for, and why it matters.

![visual field guide to archival astronomy targets](./assets/guide_targets.svg)

## the lore

space telescopes dump petabytes of raw sky data online for free. anyone can download the exact same pixels and catalogs professionals use.

things are still left to find because automated survey pipelines are tuned for the average 99.9% of stars. anything unusual, faint, fast-moving, or only strange when two archives are combined falls through the cracks.

- **dan caselden**, a security researcher, built his own infrared blink tool and found *"the accident"*, a 10-billion-year-old brown dwarf missed by nasa pipelines.
- **melina thevenot**, a citizen scientist in germany, found a 3-billion-year-old white dwarf still eating a glowing dusty ring of planetary debris.
- **frank kiwy**, a software developer in luxembourg, crossed billions of catalog rows and discovered 34 new ultracool dwarf binary systems.
- **kareem el-badry** at caltech mined gaia astrometry to uncover dormant black holes like `gaia bh3` while debunking false-positive claims.
- in 2025 and 2026, solo builders using ai agents found dwarf planet candidates in public rubin and tess data, won nasa telescope time, and logged over 1,450 open findings on [skydex](https://skydex.org).

## what people hunt and why

### dormant black holes and neutron stars
dead cores of massive stars that emit no light because they are not accreting gas. you spot them by watching a visible star in gaia dr4 wobble in an ellipse around empty space. they show how massive stars die without breaking apart their binary.

### shredded solar systems
earth-sized dead white dwarfs surrounded by warm rings of crushed asteroids or planets. the star looks blue in optical images but glows anomalously bright in mid-infrared. this is a direct preview of our own solar system in 5 billion years.

### distant dwarf planets and interstellar visitors
frozen worlds past neptune or rocks passing through from other star systems. too faint for a single exposure, they appear when you shift and stack dozens of frames along trial speeds.

### single-transit exoplanets and white dwarf dippers
temperate planets on wide orbits that blink only once during a survey, or debris clouds blocking a dead star for weeks. automated planet finders demand three repeating transits and skip them.

### ultra-cold brown dwarfs and rogue planets
failed stars too small to ignite fusion, drifting near the sun at room temperature. invisible in optical light, they reveal themselves as tiny dots creeping across ten years of infrared sky.

### strong gravitational lenses
massive foreground galaxies bending light from a distant background galaxy into a blue einstein ring. they let us weigh dark matter directly.

### dyson swarms
hypothetical megastructures harvesting starlight. thermodynamics forces any collector to radiate warm mid-infrared waste heat. in 2026, jwst proved the top wise candidates were background dusty galaxies hiding behind the stars, yet the same search finds real extreme planetary collisions and sets hard physical upper limits.

## four traps that kill 99% of newbie finds

1. **unpropagated motion.** nearby stars move. matching a 2017 gaia star to a 2010 wise source without moving the coordinates backward misses the star and grabs a background galaxy.
2. **background galaxy photobombs.** wise pixels are huge. a faint red galaxy behind a star mimics a debris disk until you inspect optical residuals and sub-pixel centroids.
3. **trials-factor illusion.** scan 100,000 stars and a 1-in-50,000 coincidence happens twice by pure luck. always compute odds against the full parent catalog.
4. **ai confirmation bias.** never let the session that found an object sign off on it. hand the raw data to a fresh skeptical agent whose only job is to kill it.

## try it in 2 minutes

```bash
git clone https://github.com/chiefautism/sky-search.git
cd sky-search
pip install -e .

sky-search check 70.0761734 -7.7492523
sky-search cutouts 70.0761734 -7.7492523 --out my_first_check
```

back to [`readme.md`](./readme.md).
