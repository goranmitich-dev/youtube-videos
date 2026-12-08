# Visual style guide: the orbit chain-reaction scenario

Same channel look as the earlier videos: low-poly 3D with flat toon shading and dark outlines, 2D overlays on top, black monospace data box, navy grid cards, subtle vignette. Like the grid video, it is a **scenario**: a small "SCENARIO" tag sits in a corner throughout, and "THIS REALLY HAPPENED" tags mark the real events.

## Sensitivity rules
- Nobody dies on screen. The astronauts shelter and come home safely.
- The attacker is a **fictional, unnamed adversary**: no flags, no country shapes, no real leaders. The launch site is generic (desert pad at dawn, silhouetted missile).
- Real ASAT tests are named only as historical facts, with all four testing countries listed on screen (USA, China, India, Russia).
- No impacts on cities; the ground story is about systems going quiet (ships, planes, rural towns, forecasts, markets).

## Palette
- Shared: navy `#0b1329`, parchment `#dcd3b8`, ink `#1a1a1a`, red `#c0392b`, orange `#d97706`, gold `#d4a23a`.
- Orbit-specific:
  - **Space:** near-black blue `#050a18` with sparse stars (never pure black on a thumbnail).
  - **Earth:** deep ocean `#123a6b`, land `#3f6b45`/`#b59a68`, cloud white, a thin cyan atmosphere rim `#7fd3ff`.
  - **Working satellites:** small white dots / simple low-poly sats with blue solar panels `#2f6fd6`.
  - **Dead objects and debris:** orange `#d97706`; new debris from the attack: hot red `#e2452f` cooling to orange over time.
  - **Orbit shells:** thin rings; the ~550 km layer cyan, the ~800 km layer amber.
  - **Warnings / collision alerts:** red pulses on a dark tracking-room screen.

## Shots (rough mix)
- ~40% 3D orbit: a slowly turning low-poly Earth with satellite swarms in shells; the debris cloud from a hit stretching into a ring; close-ups of a satellite drifting past fragments; the ISS (generic station silhouette) with its crew capsule docked; the night side with city lights.
- ~25% 2D explainers: orbit as "falling sideways" (cannonball diagram); speed comparison bars; size cards (fingernail chip = small car at 25 mph); counts (15,800 working / ~31,500 tracked dead / 1.5 million untracked); the Kessler chain (1 → 2 → 4 → 8 collisions); decay-time chart by altitude.
- ~15% headline and evidence cards: plain-text headline cards with outlet name and date (no logos); "THIS REALLY HAPPENED" event cards (2007, 2009, 2021, Feb 2022 Starlink loss); the UN vote card.
- ~20% ground impact: tracking room with warning list; ship at sea losing its signal icon; airplane over the ocean; rural house with a dish; weather map getting fuzzier; launch pad with a rocket waiting; stock ticker sliding.

## Key visuals to build once and reuse
- `Earth3D`: low-poly globe, slow spin, day/night terminator, atmosphere rim; city lights on the night side.
- `Shells`: instanced satellites in two shells (550 km, 800 km) moving at realistic relative speeds (visually sped up), with a per-satellite state (alive / dead / debris).
- `DebrisCloud`: particles from a hit point that spread along the orbit into a ring over time (parameter `t` from 0 to 1).
- `TrackingScreen`: dark radar room UI with a growing object count and collision warnings.
- `HeadlineCard`: plain headline text, outlet name and date in small type.
- `ChainDiagram`: the Kessler doubling diagram.
- `LikeSubscribe`: reuse for both reminders.

## On-screen text
- American spelling. Digits on screen ("15,800", "1,000,000", "~550 KM / 340 MI"), words in narration. Altitudes in miles first, kilometers small.
- Time tags top-left in the scenario chapters: "HOUR 0 · 6:00 A.M. ET", "DAY 1", "DAY 3", "WEEK 2", "YEAR 1+".
- Captions on, bottom-center.

## Sound
- Low space drone only under 3D orbit shots, very quiet; launch rumble (distant); impact = a dull thud plus a high metallic ping (no explosion boom in space); radar room beeps and alarm chirps; ship horn and wind; airplane cabin hum (short); stock-ticker clicks; a crowd-free control room murmur. No droning beds under talking for long stretches.
- Music: Kevin MacLeod, "Echoes of Time v2", same levels as before, looped with crossfades.

## Real images
- Public-domain NASA images where they help: Earth from the ISS, the ISS itself, NASA's debris visualization (check its license), Donald Kessler's portrait (NASA, if public domain). Credit every one.
