# Visual style guide: Surfside (Champlain Towers South)

Same channel look as the earlier videos: low-poly 3D with flat toon shading and dark outlines, 2D overlays on top, parchment callout labels, black monospace data box, navy grid cards, subtle vignette. This one is a **structural post-mortem** of a deadly collapse, so it follows the Hyatt rules and is quieter than Ariane 5.

## Tone and sensitivity (Hyatt §15 rules)
- 98 people died. Humor only in the narration's few dry lines about engineering and paperwork; the visuals never joke.
- **No victims on screen, no people in distress.** People appear only as small faceless silhouettes, only in daytime scenes before the collapse (the pool deck in use, a car in the garage).
- **The tower never falls in 3D.** The collapse is told with 2D diagrams: a plan view where zones turn gray in sequence, and a cross-section through the deck and the tower joint. The night chapter ends on the building's footprint in outline, then a slow fade (music-only pause).
- The pool deck's first failures (weeks before) can be shown in 3D as a cutaway of one column under the deck: the slab cracks in a cone and sags an inch. No cars falling, no people.
- Rescue: no rubble close-ups. A wide, quiet view of the site as a diagram (outline of the standing west part, then the empty lot), plus counters for teams and days.
- Labels never claim more than NIST says; anything NIST calls "likely" or "a scenario" says so.

## Palette
- Shared: navy `#0b1329`, parchment `#dcd3b8`, ink `#1a1a1a`, red `#c0392b`, orange `#d97706`, gold `#d4a23a`.
- Surfside-specific:
  - **Concrete:** warm light gray `#c8c4bb`, shadow `#8f8a80`; aged/stained concrete `#a39a88`; rust stains `#8a4b2a`.
  - **Reinforcing steel (rebar):** dark rust-brown `#6b3b22`; the "as drawn" position in gold `#d4a23a` dashed, "as built" in red.
  - **Building facade:** off-white `#efe9dc` with sea-green glass `#6fa3a0` and white balcony rails.
  - **Beach and sea:** sand `#e6d3a3`, Atlantic turquoise `#2e9ab0` → deep `#1d5f7a`, palm green `#3f7f4a`, sky `#9fd0ea`; warm early-morning light for the end card.
  - **Water (leaks):** blue `#4aa3df` drips and streaks.
  - **Night:** deep navy `#0a1124` with sodium-orange garage light `#e0a040`; never pure black.
  - **Load/demand vs. capacity:** demand bars orange, capacity bars teal `#2fa39a`; margin shown as the gap between them.

## Shots (rough mix)
- ~30% 3D: the beachfront tower (12 stories + penthouse, west/middle/east parts) and the pool deck at street level in daylight; a cutaway of the pool deck over the garage showing the flat slab on columns; a close cutaway of one slab-column connection (punching cone, rebar mat); planters and palm trees added on the deck; pavers and sand layers; water pooling on flat waterproofing.
- ~40% 2D explainers: punching shear (column pushing up, cone crack, slab sliding down); demand vs. capacity bars (the margin); "design < 50% of code" map of the deck (yellow/red dots); rebar as drawn vs. as built (3/4" vs. ~2" cover; 4 bars vs. 2 over the column; wider spacing); added loads stacking on a scale; corrosion cycle (water → rust → crack → more water); the three-week timeline (planter crack, gate dropped < 1/2", then ~1", water down one column, leak → faucet); the night clock (−9 min to 1:22); plan view of the deck collapsing south to north; cross-section of the joint at the tower face (weaker floor concrete, no ties) crushing; plan view of the tower: middle part, then east part, collapse arrested at the west part.
- ~20% documents: the 2018 inspection excerpt ("exponentially", no firm named); the April 2021 letter ($15 million, "much worse"); a work-order stack of maintenance tickets; NIST's findings cover (plain text, no real logos, June 22, 2026); the ruled-out list with check boxes; Florida's 2022 law card (30 years, every 10, reserves).
- ~10% the investigation: lab replicas (a slab specimen with eight jacks; a salt-water bath; the 650,000 lb column test), two-dozen-scenarios grid narrowing to one.

## Key visuals to build once and reuse
- `Tower` (3D): low-poly L-free box tower in three parts (west, middle, east) with balconies, penthouse; `PoolDeck` with pool, hot tub, planter boxes, palms and the garage below (cutaway option).
- `SlabColumn` (2D, SVG): one connection in section with the rebar mat; props for crack progress, sag, cover depth, bar count.
- `PlanView` (2D, SVG): plan of tower + deck on a grid with zones that can be shaded in sequence (deck south→north, middle, east, west stays).
- `MarginBars`: demand vs. capacity with the gap labeled.
- `Clock`: monospace countdown "−9:00" → "1:22 A.M." for the night chapter, top-left.
- `Ticket`: a maintenance work-order card (GATE JAMMED, PLANTER CRACKED, LEAK).
- `Stamp`, `DataBox`, `Label`, `ChapterCard`, `ArchivePhoto`, `LikeSubscribe`: reuse.

## On-screen text
- American spelling. Digits on screen ("98", "136 UNITS", "1981", "< 50% OF CODE STRENGTH", "3/4 IN → ~2 IN", "4 BARS → 2", "+20–40% SPACING", "$15 MILLION", "1:16:27 A.M.", "650,000 LB"), words in narration. Inches with centimeters on first use ("2 IN / 5 CM").
- Place and date tag top-left in the hook: "SURFSIDE, FLORIDA · JUNE 24, 2021".
- Attribute findings: "NIST, JUNE 2026"; scenarios marked "MOST LIKELY (NIST)".
- Captions on, bottom-center; labels and data boxes stay in the top two-thirds.

## Sound
- Quiet: ocean surf and wind at the beach, a pool-deck daytime ambience (no voices), a garage drip and water trickle, a gate rattle, a low concrete creak, paper and stamp sounds for documents, a soft lab hydraulic hum for the tests. **No collapse crash, no sirens, no screams.** The night chapter is carried by music and a clock tick.
- Music: Kevin MacLeod, "Echoes of Time v2", same levels as before, looped at 276.4 s.

## Real photos
- Commons, where licenses allow: Champlain Towers South before the collapse (daytime exterior), Surfside's beach and Collins Avenue, the memorial wall or a memorial gathering without identifiable grieving people, NIST lab photos if public domain (U.S. government works). No photos of the rubble with rescuers working, no victims. Credit every photo; check licenses.
