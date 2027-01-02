# Reusable assets

An index of parts already built for the channel's videos (vasa, gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses, soyuz11). Check here before building a new component or paying for a new sound effect. Paths are relative to the repo root; `file:line` points at the definition.

**Two Molasses versions:** the video was built twice in parallel. `src/molasses` (+ `narration/molasses`, `public/molasses`) is the desktop version, the one uploaded as `_w3Q_xxxUFc`. `src/molasses-alt` (+ `narration/molasses-alt`, `public/molasses-alt`) is the cloud session's version: the Molasses Shorts were cut from it, and the parts indexed below as "molasses" point there. Its compositions are `MolassesAlt`, `MolassesAltChapterN`, `MolShort*Vertical`, `MolAltPreview-*`.

**Copy-from rule:** for anything that exists in several videos, copy from (or import) the newest version: soyuz11, then molasses. Newer videos already import shared parts across folders (for example `gimli/three/World`, `grid/ui`, `surfside/shots/cards`), so importing is fine.

## 1. Sound effects

All files are in `public/<video>/sfx/`. Many are byte-identical copies, so each sound is listed once with its newest copy. To reuse one, copy it into the new video's `sfx/` folder, or point `staticFile()` at the existing path. Cue lists live in `src/<video>/Sfx.tsx` (`sfxCues.ts` in molasses and soyuz11; vasa's list is inside `src/vasa/VasaVideo.tsx`).

**Known-bad and suspect files**

- **`stamp.mp3` (1.03 s; same file in gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses and soyuz11): don't use it.** It's a single ~10 ms spike in a second of silence, and it sounds like a digital click. Use `ink-stamp.mp3` for every stamp. Soyuz 11 switched all its stamps to ink-stamp (commit 0e39940). The eight earlier videos still cue `stamp`.
- `public/vasa/sfx/stamp.mp3` has the same name but is a different file (a 2 s wax-seal press) and sounds fine.
- No file is shorter than 50 ms by ffprobe: the shortest container is 1.03 s (`breaker`, `click`, `stamp`). Measured by audible energy, `stamp` is the only file whose whole hit is under ~50 ms. `breaker` (~90 ms) and `click` (~200 ms) are short on purpose and sound fine.
- `alarm.mp3` comes in two different files: grid's 4.05 s trip alarm, and the 3.02 s alert beeps in orbit, ariane5 and aiteam.

| File (newest copy) | Dur (s) | Sounds like | Cued in | Copies in public/<video>/sfx/ |
|---|---|---|---|---|
| `public/aiteam/sfx/alarm.mp3` | 3.02 | Electronic alarm beeps (station / control-room alert) | orbit, ariane5, aiteam | orbit, ariane5, aiteam |
| `public/grid/sfx/alarm.mp3` | 4.05 | Grid control-room trip alarm (different file from the other alarm.mp3) | grid | grid |
| `public/grid/sfx/arc.mp3` | 3.03 | Electric arc crackle and buzz | grid | grid |
| `public/surfside/sfx/blips.mp3` | 3.02 | Computer data blips (counters, tracking screens) | orbit, ariane5, aiteam, surfside | orbit, ariane5, aiteam, surfside |
| `public/aiteam/sfx/boom.mp3` | 5.04 | Distant, muffled explosion / cannon boom | hyatt, orbit, ariane5 (copy unused in aiteam) | hyatt, orbit, ariane5, aiteam |
| `public/aiteam/sfx/breaker.mp3` | 1.03 | Heavy circuit-breaker clunk | gimli, grid, ariane5, aiteam | gimli, grid, ariane5, aiteam |
| `public/soyuz11/sfx/burnup.mp3` | 5.04 | Re-entry roar / burn-up rumble | orbit, soyuz11 (copy unused in aiteam) | orbit, aiteam, soyuz11 |
| `public/grid/sfx/burst.mp3` | 3.03 | Pipe bursting (bang plus spray) | grid | grid |
| `public/molasses-alt/sfx/chime.mp3` | 2.04 | Soft notification / caution chime | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses |
| `public/soyuz11/sfx/click.mp3` | 1.03 | Short mechanical click (switches, cursor clicks in like/subscribe) | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses, soyuz11 | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses, soyuz11 |
| `public/molasses-alt/sfx/coins.mp3` | 2.04 | Coins clinking (money, cost, price) | grid, hyatt, orbit, ariane5, aiteam, surfside, molasses | grid, hyatt, orbit, ariane5, aiteam, surfside, molasses |
| `public/surfside/sfx/construction.mp3` | 8.05 | Construction-site ambience (steel shop, floors going up) | hyatt, surfside | hyatt, surfside |
| `public/soyuz11/sfx/controlroom.mp3` | 10.03 | Control-room hum / murmur bed | grid, soyuz11 | grid, soyuz11 |
| `public/molasses-alt/sfx/creak-slow.mp3` | 5.93 | Slow wood/steel creak under strain (mono) | vasa, molasses | vasa, molasses |
| `public/gimli/sfx/cruise.mp3` | 10.03 | Jet cabin cruise hum | gimli | gimli |
| `public/surfside/sfx/dawn.mp3` | 6.03 | Dawn ambience (birds, quiet) | hyatt (copy unused in surfside) | hyatt, surfside |
| `public/titan/sfx/deep-hum.mp3` | 8.0 | Deep underwater hum: one slow low swell, not a steady bed (play once, don't loop) | titan | titan |
| `public/solarstorm/sfx/grid-hum.mp3` | 8.0 | Low steady electrical hum of a power transformer (1 s fade-in); use a few seconds at about 0.09, not as a bed | solarstorm | solarstorm |
| `public/solarstorm/sfx/aurora-shimmer.mp3` | 8.0 | Soft airy shimmer: one swell that peaks about 3 s in and fades (play once, don't loop) | solarstorm | solarstorm |
| `public/aiteam/sfx/dominoes.mp3` | 6.03 | Dominoes tapping and falling in a chain | grid (copy unused in aiteam) | grid, aiteam |
| `public/surfside/sfx/drawer.mp3` | 2.04 | Drawer sliding open | vasa, surfside | vasa, surfside |
| `public/molasses-alt/sfx/drip-long.mp3` | 36.55 | Long drip / leak loop (36 s) | molasses | molasses |
| `public/molasses-alt/sfx/drip.mp3` | 5.04 | Water drips | surfside (copy unused in molasses) | surfside, molasses |
| `public/molasses-alt/sfx/eltrain.mp3` | 6.03 | Elevated train rumbling over a street | molasses | molasses |
| `public/gimli/sfx/extinguisher.mp3` | 3.02 | Fire-extinguisher spray | gimli | gimli |
| `public/soyuz11/sfx/flap.mp3` | 3.02 | Card / split-flap flip; also used for a parachute opening | orbit, ariane5, aiteam, surfside, molasses, soyuz11 | orbit, ariane5, aiteam, surfside, molasses, soyuz11 |
| `public/molasses-alt/sfx/folder.mp3` | 2.04 | Folder or report sliding onto a desk | gimli, grid, hyatt, orbit, ariane5, aiteam, molasses (copy unused in surfside) | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses |
| `public/aiteam/sfx/footsteps.mp3` | 6.03 | Running footsteps / wading | vasa, hyatt, ariane5, aiteam (copy unused in grid, orbit) | vasa, grid, hyatt, orbit, ariane5, aiteam |
| `public/grid/sfx/frost.mp3` | 3.03 | Icy crackle (frost creeping, ice forming) | vasa, grid | vasa, grid |
| `public/molasses-alt/sfx/gavel.mp3` | 2.04 | Gavel strike | molasses | molasses |
| `public/gimli/sfx/gear.mp3` | 3.02 | Landing gear dropping, clunk | gimli | gimli |
| `public/aiteam/sfx/generator.mp3` | 8.05 | Diesel generator running (loopable) | grid (copy unused in aiteam) | grid, aiteam |
| `public/titan/sfx/grinder.mp3` | 3.0 | Short pass of a hand grinder on a hard surface | titan | titan |
| `public/molasses-alt/sfx/groan.mp3` | 5.04 | Deep metal groan | molasses | molasses |
| `public/surfside/sfx/gush.mp3` | 5.04 | Water gushing in | vasa, grid, surfside | vasa, grid, surfside |
| `public/molasses-alt/sfx/harbor-long.mp3` | 42.03 | Same harbor bed, 42 s (loops cleanly) | molasses | molasses |
| `public/molasses-alt/sfx/harbor.mp3` | 12.04 | Harbor ambience: water, gulls (12 s) | vasa (copy unused in molasses) | vasa, molasses |
| `public/surfside/sfx/impact.mp3` | 3.02 | Heavy impact / crack hit | orbit, ariane5, aiteam, surfside | orbit, ariane5, aiteam, surfside |
| `public/soyuz11/sfx/ink-stamp.mp3` | 1.52 | Rubber ink-stamp thump; hit is about 14 frames in (cue 14 frames early). **Use this for every stamp.** | vasa, soyuz11 | vasa, soyuz11 |
| `public/max737/sfx/jet-spool.mp3` | 6.0 | Airliner engines spooling up for a takeoff roll, heard from a distance | max737 | max737 |
| `public/aiteam/sfx/knock.mp3` | 2.04 | Door knock | grid (copy unused in aiteam) | grid, aiteam |
| `public/soyuz11/sfx/launch.mp3` | 6.02 | Rocket launch / engine roar | orbit, ariane5, soyuz11 (copy unused in aiteam) | orbit, ariane5, aiteam, soyuz11 |
| `public/titan/sfx/msg-tick.mp3` | 1.0 | Soft text-message tick | titan | titan |
| `public/surfside/sfx/nightstreet.mp3` | 10.03 | Night city street, distant sirens | hyatt, orbit, surfside (copy unused in aiteam) | hyatt, orbit, aiteam, surfside |
| `public/soyuz11/sfx/pages.mp3` | 3.02 | Paper pages flipping / rustle | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses, soyuz11 | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses, soyuz11 |
| `public/hyatt/sfx/party.mp3` | 10.03 | Distant crowd and dance band (tea dance) | hyatt | hyatt |
| `public/soyuz11/sfx/pen.mp3` | 2.04 | Pen writing a mark / cross | molasses, soyuz11 | molasses, soyuz11 |
| `public/aiteam/sfx/phone.mp3` | 3.02 | Old telephone ringing | gimli, grid, hyatt, aiteam (copy unused in orbit, ariane5) | gimli, grid, hyatt, orbit, ariane5, aiteam |
| `public/molasses-alt/sfx/ping.mp3` | 3.02 | Sonar / radar ping | orbit, ariane5, aiteam, surfside, molasses | orbit, ariane5, aiteam, surfside, molasses |
| `public/hyatt/sfx/pops.mp3` | 3.03 | Sharp structural pops and cracks | hyatt | hyatt |
| `public/hyatt/sfx/projector.mp3` | 6.03 | Film-projector whir | hyatt | hyatt |
| `public/molasses-alt/sfx/pump.mp3` | 6.03 | Mechanical pump, filling | molasses | molasses |
| `public/gimli/sfx/race.mp3` | 10.03 | Drag-race engines and crowd | gimli | gimli |
| `public/aiteam/sfx/rain.mp3` | 6.02 | Rain | orbit (copy unused in aiteam) | orbit, aiteam |
| `public/gimli/sfx/rat.mp3` | 4.03 | Ram-air-turbine propeller whine | gimli | gimli |
| `public/molasses-alt/sfx/roller.mp3` | 4.05 | Paint roller swipe | molasses | molasses |
| `public/gimli/sfx/scrape.mp3` | 7.03 | Metal scraping along a runway | gimli | gimli |
| `public/soyuz11/sfx/servo.mp3` | 4.03 | Servo / mechanism whir (hatch, arm, gauge needle) | orbit, ariane5, aiteam, surfside, soyuz11 | orbit, ariane5, aiteam, surfside, soyuz11 |
| `public/molasses-alt/sfx/shiphorn.mp3` | 5.04 | Ship horn | orbit, molasses (copy unused in aiteam) | orbit, aiteam, molasses |
| `public/vasa/sfx/shipyard.mp3` | 12.04 | 17th-century shipyard: hammers, saws (12 s) | vasa | vasa |
| `public/vasa/sfx/sink.mp3` | 9.04 | Ship sinking: water rush, bubbles, creaks | vasa | vasa |
| `public/gimli/sfx/slide.mp3` | 3.02 | Evacuation slides inflating (hiss) | gimli | gimli |
| `public/aiteam/sfx/spooldown.mp3` | 5.04 | Turbine / engine spool-down whine | gimli, grid, ariane5, aiteam | gimli, grid, ariane5, aiteam |
| `public/grid/sfx/sputter.mp3` | 5.04 | Generator sputtering out | grid | grid |
| `public/soyuz11/sfx/stamp.mp3` | 1.03 | **BAD:** a single ~10 ms spike (about 40 ms of energy) inside 1 s of silence; reads as a digital click. Use ink-stamp. | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses (copy unused in soyuz11) | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside, molasses, soyuz11 |
| `public/vasa/sfx/stamp.mp3` | 2.04 | Wax-seal stamp press (different file from the other stamp.mp3; fine) | vasa | vasa |
| `public/aiteam/sfx/static.mp3` | 2.04 | Radio static / signal dropout | orbit, aiteam (copy unused in ariane5) | orbit, ariane5, aiteam |
| `public/surfside/sfx/stones.mp3` | 8.05 | Stones / rubble clattering | vasa, surfside | vasa, surfside |
| `public/surfside/sfx/storm.mp3` | 7.03 | Storm: wind and rain bed | vasa, grid (copy unused in surfside) | vasa, grid, surfside |
| `public/surfside/sfx/surf.mp3` | 8.05 | Ocean surf | surfside | surfside |
| `public/vasa/sfx/surface.mp3` | 6.03 | Breaking the water surface, splash and drain | vasa | vasa |
| `public/surfside/sfx/tear.mp3` | 3.03 | Tearing / cracking (nut pulling through, concrete crack) | hyatt, surfside | hyatt, surfside |
| `public/gimli/sfx/tires.mp3` | 4.03 | Tire screech and blowout | gimli | gimli |
| `public/surfside/sfx/tone.mp3` | 4.03 | Long sustained warning tone | gimli, grid, ariane5 (copy unused in hyatt, orbit, aiteam, surfside) | gimli, grid, hyatt, orbit, ariane5, aiteam, surfside |
| `public/titan/sfx/tow.mp3` | 8.0 | Tow rope creaking with choppy water | titan | titan |
| `public/max737/sfx/trim-stop.mp3` | 2.0 | Heavy metal wheel straining to a stop; the clunk is about 1.45 s (44 frames) in | max737 | max737 |
| `public/max737/sfx/trim-wheel.mp3` | 4.0 | Mechanical trim wheel spinning, steady ratcheting clack | max737 | max737 |
| `public/soyuz11/sfx/typewriter.mp3` | 3.03 | Typewriter typing | grid, hyatt, orbit, ariane5, aiteam, surfside, molasses, soyuz11 | grid, hyatt, orbit, ariane5, aiteam, surfside, molasses, soyuz11 |
| `public/vasa/sfx/underwater.mp3` | 15.05 | Underwater ambience loop (15 s) | vasa | vasa |
| `public/hyatt/sfx/weld.mp3` | 3.03 | Welding crackle | hyatt | hyatt |
| `public/molasses-alt/sfx/whoosh.mp3` | 2.04 | Whoosh transition | orbit, ariane5, aiteam, surfside, molasses | orbit, ariane5, aiteam, surfside, molasses |
| `public/vasa/sfx/winch.mp3` | 8.05 | Winch / chain cranking | vasa | vasa |
| `public/soyuz11/sfx/wind.mp3` | 10.03 | Wind bed (10 s) | gimli, grid, hyatt, orbit, ariane5, soyuz11 (copy unused in aiteam) | gimli, grid, hyatt, orbit, ariane5, aiteam, soyuz11 |
| `public/newglenn/sfx/blast-far.mp3` | 6.0 | Explosion heard from far across water, low boom with a long tail | newglenn | newglenn |
| `public/newglenn/sfx/brass-tap.mp3` | 1.0 | A brass marker tapped down on a table | newglenn | newglenn |
| `public/newglenn/sfx/cryo-vent.mp3` | 5.0 | Cryogenic vent hiss | newglenn | newglenn |
| `public/newglenn/sfx/night-coast.mp3` | 10.0 | Night coast ambience (10 s bed) | newglenn | newglenn |
| `public/newglenn/sfx/static-fire.mp3` | 8.0 | Rocket engines firing on the pad, heard from a distance | newglenn | newglenn |
| `public/newglenn/sfx/transporter-hum.mp3` | 4.7 | Heavy hydraulic transporter moving | newglenn | newglenn |
| `public/newglenn/sfx/window-rattle.mp3` | 4.0 | Window panes rattling | newglenn | newglenn |

Leveling and cue format: see VIDEO-PLAYBOOK.md section 8. Files are pre-leveled with `loudnorm` so they sit under the narration. In `soyuz11/sfxCues.ts`, stamps sit at about vol 0.3 and beds at 0.1–0.2.

## 2. Music

| File | Dur (s) | Track / license | Notes |
|---|---|---|---|
| `public/music/echoes-of-time-v2.mp3` | 285.15 | Kevin MacLeod, "Echoes of Time v2" (incompetech.com), CC BY 4.0. Credit it in the description in his exact format. | The file ends in 8.5 s of silence (276.6–285.15 s), so loop it at **276.4 s** (`MUSIC_FRAMES` with a 90-frame crossfade in `src/soyuz11/SoyuzVideo.tsx:43`). The track swings up to 10 dB, so level it with a per-second profile (`src/<video>/music-loudness.json`, used in surfside, molasses and soyuz11). |

It's the only music file in the repo. VIDEO-PLAYBOOK.md section 8 notes that Scott Buckley (also CC BY 4.0) fits the style but was never used.

## 3. 3D models and scene parts

The shared base is `src/gimli/three/World.tsx` (Scene3D, CameraSpec, toScreen) and `src/gimli/three/toon.ts`. Every later 3D video imports them. `vasa/three/World.tsx` and `vasa/three/toon.ts` are older copies: toon.ts is identical, but vasa's Scene3D lacks fogRange, sun, logDepth and supersample.

| Component | File:line | What it draws | Notable props |
|---|---|---|---|
| `Scene3D` | src/gimli/three/World.tsx:48 | R3F canvas with a gradient sky, fog, sun and a golden or studio light rig; frame-synced rendering | camera, sky, fog, fogRange, sun, studio, logDepth (no z-fight in huge scenes), supersample |
| `CanvasSize` | src/gimli/three/World.tsx:46 | Context that sets the canvas size when a 1920×1080 scene sits in another frame shape (Shorts) | {width, height} |
| `toScreen` | src/gimli/three/World.tsx:129 | Projects a world point to 1920×1080 pixels, for 2D labels pinned to 3D | (cam, [x,y,z]) |
| `useT` | src/gimli/three/World.tsx:126 | Seconds from the frame (frame / 30) | — |
| `toonGradient`, `rand` | src/gimli/three/toon.ts:6, :19 | Three-tone cel-shading ramp for meshToonMaterial; seeded random | — |
| `camAt`, `orbit` | src/molasses-alt/three/Waterfront.tsx:415, :422 | Eased camera move from→to, and an orbiting camera (re-exported by soyuz11/three/scenes.tsx) | from, to, d, f / target, r, h, a0, a1 |
| `Ol`, `useToon` | src/soyuz11/three/Craft.tsx:11, :13 | Ink outline with a polygon offset (no shimmer on moving craft); memoized toon material | color, extra |
| `Ship` | src/vasa/three/Ship.tsx:446 | Vasa: 17th-century warship with gunports, guns, sails, carvings | sailsSet, gunportsOpen, gunsOut, build (time-lapse), ensign, highlight, wave |
| `HullSection` | src/vasa/three/Section.tsx:231 | Cutaway hull cross-section with decks and ballast | see HullSectionProps :74 |
| `Water`, `waveHeight` | src/vasa/three/World.tsx:17, :11 | Frame-driven swell surface; ships bob on the same function | t, amp, color |
| `Harbor` | src/vasa/three/World.tsx:48 | Low-poly 1620s Stockholm skyline (spires, Tre Kronor, hills) | — |
| `Shipyard`, `Quay`, `Person`, `Crown3D` | src/vasa/three/Props.tsx:152, :220, :93, :10 | Naval yard with slipway and scaffold; stone quay; faceless 1620s figure; crown on a cushion | scaffold; coat, hat, rotY; spin |
| `GunportWall`, `WardrobeOnSkateboard`, `ChoppyWater` | src/vasa/three/Closeups.tsx:15, :70, :134 | Close-up hull side with a gunport; stability analogy; fine chop | lidOpen; tilt, roll; level, surge |
| `Jet767` | src/gimli/three/Jet767.tsx:334 | Boeing 767 airliner | fanLeft/Right, gear, noseGear, noseCollapse, rat, ratSpin, lit; `fanAngleAt()` :395 |
| `Cockpit` | src/gimli/three/Cockpit.tsx:280 | Glass or classic cockpit with screens and seats | classic, screens[], fuelGauges, engineerSeat, pilots, warn |
| `Sailplane` | src/gimli/three/Sailplane.tsx:10 | Glider | — |
| `Airfield`, `RaceDay`, `PersonFig` | src/gimli/three/Airfield.tsx:281, :212, :137 | Prairie airfield with runways and drag strip; race-day crowd; standing person / cyclist | frame, crowd; shirt, h, bike |
| `CloudLayer`, `Contrail`, sky consts | src/gimli/three/Sky.tsx:18, :57, :6 | Cloud deck; engine contrail; SKY_/FOG_ cruise and dusk colors | — |
| `Plume`, `Sparks` | src/gimli/three/Effects.tsx:13, :60 | Smoke plume; spark spray | origin, dir, age, strength |
| `Atrium` / `AtriumShot` | src/hyatt/three/Atrium.tsx:110, AtriumScene.tsx:17 | Hotel atrium with stacked skywalks, crowd silhouettes | mood, dancers, walkers, glow2/3/4, rebuilt, rodsBright |
| `SpaceCanvas` | src/orbit/three/Space.tsx:68 | Dark space canvas, one sun, no fog | camera, sun, bg |
| `Earth`, `Stars` | src/orbit/three/Space.tsx:254, :303 | Low-poly globe with an atmosphere rim and night-side city lights; star field | spin, lights, sun |
| `Satellites`, `Dots`, `Haze`, `DebrisCloud`, `Flash`, `OrbitLine`, `Trail` | src/orbit/three/Space.tsx:353, :151, :373, :417, :443, :457, :472 | Satellite swarm (working/dead), point clouds, debris haze and clouds, impact flash, orbit ring, missile trail | t, fill, dead, lost; r, inc, color |
| `SatModel`, `DataCenterSat`, `Station`, `Shard` | src/orbit/three/Space.tsx:506, :539, :573, :632 | Small satellite; orbital data center; generic space station with docked capsule; debris chunk | dead, wing, lit; alert, capsuleLight |
| `OrbitView` | src/orbit/three/OrbitView.tsx:24 | Earth + satellites with a smooth camera move | from, to, sats, haze, lights |
| `CloseUp`, `ShardField`, `AttackLayer` | src/orbit/three/scenes.tsx:35, :65; attack.tsx:31 | Local close-up frame; flying shards; ASAT trails and flashes | — |
| `Ariane5`, `Ariane4`, `FlyingA5` | src/ariane5/three/Kourou.tsx:200, :296, :569 | Low-poly rockets; A5 placed on its flight path | main, t, extraPitch |
| `Pad`, `KourouScene`, `Swamp` | src/ariane5/three/Kourou.tsx:124, :552, :499 | Launch pad with towers; launch-site scene with moods; mangrove swamp with debris | mood, ground, pad, fog |
| `Puffs`, `trailPuffs`, `blastPuffs`, `Fragments`, `ClusterSat` | src/ariane5/three/Kourou.tsx:369, :413, :457, :474, :342 | Instanced toon smoke, exhaust trail, explosion cloud, burning debris; Cluster satellite | puffs, color; center, k |
| `City`, `CityShot`, `Chip` | src/aiteam/three/City.tsx:282, :323, :195 | Night city of block buildings with glowing links and rooftop "agent" chips | mood, link, chip; from, to, overlay |
| `Tower`, `PoolDeck`, `BeachScene` | src/surfside/three/Beach.tsx:217, :337, :491 | 12-story condo tower (x-ray mode), pool deck and garage, beachfront scene | built, facade, floorHighlight, onlyFloor; crack, planters; mood |
| `WaterfrontScene` (+ private Tank, Elevated, Firehouse, Tenements, Ship) | src/molasses-alt/three/Waterfront.tsx:387 (Tank :110) | 1919 Boston waterfront: molasses tank, elevated railway, brick blocks, firehouse, tanker | mood (winter/warm), tank {built, streaks, paint, bottomRing}, ship |
| `Soyuz` | src/soyuz11/three/Craft.tsx:68 | Soyuz spacecraft (orbital, descent, service modules) | explode, sepFront, sepBack, hiOrbital/Descent/Service, descentOnly, char, glow, burn |
| `Salyut`, `Rocket`, `Moon`, `Helicopter`, `Parachute`, `Steppe`, `Figure` | src/soyuz11/three/Craft.tsx:153, :210, :265, :305, :331, :378, :402 | Space station; launcher; Moon; recovery helicopter; canopy with shroud lines; steppe ground; tiny far figure | lights, shake, fire; flame; rotor; open, collapse |
| `OrbitScene`, `SoyuzFlying`, `SalyutFlying`, `SteppeScene`, `LandedCapsule` | src/soyuz11/three/scenes.tsx:17, :30, :39, :54, :62 | Low-orbit backdrop with Earth curving below; craft posed for flight; dawn steppe; capsule on the ground with chute | spin, earth, sun; yaw, pitch, roll; light |
| `HarborScene` | src/keybridge/three/Harbor.tsx:773 | Night or day Baltimore-style harbor: water, shores, terminal, optional Key Bridge; children go inside | camera, mood, bridge, bridgeProps |
| `KeyBridge`, `NewBridge` | src/keybridge/three/Harbor.tsx:309, :332 | Continuous steel truss bridge with piers, dolphins, fenders and deck lights; planned cable-stayed replacement | spans (sw/main/ne), dolphins, fender, lights, approaches |
| `Dali` | src/keybridge/three/Harbor.tsx:440 | Large container ship with deckhouse, container stacks, windows and deck lights | position, heading, lit, dim |
| `Tug`, `PoliceCar`, `WorkTruck`, `Car` | src/keybridge/three/Harbor.tsx:545, :588, :620, :646 | Tugboat; police car with light bar; parked road-crew truck with turning amber beacon; plain car with head/taillights | position, heading, lit / x, z, frame, lights |
| `Crane`, `Terminal` | src/keybridge/three/Harbor.tsx:671, :696 | Ship-to-shore container crane; container terminal along a quay with berth depth shading | position, h, boom / zEdge, deep, cranes |
| `Track`, `Car`, `Cable` | src/airace/three/Track.tsx:177, :30, :106 | Endless scrolling race track with lanes and gantry; low-poly car in a lab color with brake lights; glowing cable between two cars that can snap | t, scroll, cars, cables / color, brake, spin / lit, draw, cut |
| `Region` | src/airace/three/Region.tsx:241 | Dusk or night power region: data-center campuses, power plants, lines with flowing current, fault and blackout | mood, campus, dark, plants, lineFlow, fault, units |
| `Sub`, `Hull`, `LayeredCylinder`, `Sphere` | src/titan/three/Sub.tsx:257, :124, :191, :225 | Toon submersible (white fairing, skids, one dark window; nobody inside); pressure hull alone (carbon cylinder, titanium rings and domes, bolts) with exploded view; cylinder built from nested layers; plain metal sphere hull | snow, outline / cyl, ringOff, domeOff, bolts, glue / layers, glue / r |
| `Ocean`, `Studio`, `SupportShip`, `Platform`, `TowLine`, `ParkingLot` | src/titan/three/scenes.tsx:67, :79, :100, :169, :195, :238 | Open-sea scene by mood with `swell()`; neutral studio with optional table; generic support ship with stern ramp; launch platform with or without the sub; sagging tow line; winter parking lot with snow | mood, camera, frame / table / position, heading / sub, sink / a, b / snow |
| `Sun`, `Cloud`, `Earth`, `FieldLines`, `AuroraRing`, `OrbitDots`, `CoronagraphSat`, `MonitorSat`, `Station` | src/solarstorm/three/Space.tsx | Toon Sun with a flare; a CME cloud with an arrow; Earth with outlined continents (markers go inside `<Earth>` so they spin with it); magnetic field lines; aurora ring; satellites as dots; three generic spacecraft | see file |
| `Aurora`, `Town`, `Tower`, `Wires`, `Transformer`, `HeavyHaul`, `Substation`, `Yard`, `Tractor`, `Pickup`, `Tripod` | src/solarstorm/three/Ground.tsx | Night-sky aurora curtains (green with a red top); small town with lit windows; transmission towers and wires; large power transformer; heavy-haul trailer with truck; substation bay and yard | see file |
| `Constellation`, `GpsSat`, `Dish`, `Beam`, `SignalRings` (layouts `GPS`, `GLONASS`, `GALILEO`); `Port` | src/gpsdown/three/Orbit.tsx, Port.tsx | Navigation constellation on tilted rings around the solarstorm `Earth`, each satellite with a state (OK, bad, unhealthy, fixed); close-up satellite; ground dish with an upload beam; toon container terminal with cranes, stacks, a ship and yard trucks | see file |
| `*Previews` | src/<video>/three/Preview.tsx | Test-still compositions of each video's 3D scenes (not in the video) | — |

2D "scene" art (SVG, not 3D) in grid: `Street`, `Car`, `ControlRoom`, `Kitchen`, `WallClock`, `Snow` (src/grid/scenes.tsx:57, :172, :208, :297, :280, :17); `Room`, `Thermostat`, `LightSwitch`, appliances (src/grid/interiors.tsx:15, :219, :242); `DominoRow`, `DominoField` (src/grid/dominoes.tsx:13, :94). Hyatt: `HotelExterior`, `CityMap`, `Memorial` (src/hyatt/scenes.tsx:32, :174, :218).

### Photoreal 3D (Blender), from the Titan pilot (2026-12-28)

Built by script; see playbook §7a.

| Part | Where | Notes |
|---|---|---|
| Helper library | `blender/lib/e2f.py` | Cycles setup, `lathe`/`box`/`prism`/`text` meshes, materials (`mat_carbon`, `mat_cutface`, `mat_metal`, `mat_paint`, `mat_concrete`, `mat_glass`, `mat_emission`), `area_light`, orbit camera `Rig`, `pop`/`pop_out`/`visible`/`move` animation helpers |
| Render helper | `blender/render.py` | `--frames` or `--range`, `--scale`, `--samples`, `--device GPU`; frame files use the video's frame numbers |
| Pod render script | `blender/cloud/pod_render.sh` | One command on a rented Linux GPU pod: install, build, render, encode, log |
| Workshop set | `blender/titan_pilot/build.py` | Concrete floor, navy walls, tube lights, drums, crate, painted steel cradles; the Titan hull (carbon cylinder, titanium rings and domes, 18 bolts per end, window, inspection tag) and a layered wall slice that buckles |
| Assembly example | `src/pilot/TitanPilot.tsx` | Plays a Blender clip under the video's captions and sound; includes a side-by-side composition for comparing old and new |

### Photoreal 3D (Blender), whole video: New Glenn (video 18, 2026-12-29)

Four sets carry the whole video; see playbook §7a.

| Part | Where | Notes |
|---|---|---|
| Sequence helper | `blender/newglenn/seq.py` | Shots and beats from the timeline, `shot_cam`, `labels` (mid-air words that follow the camera: thin, flat, self-lit letters seen only by the camera, the "crisp" style the owner chose 2026-12-30; `edge` for an outline, a dark material for ink, `style="classic"` for the old raised letters), key helpers, one scene per `.blend`, `--scene` and `--list` |
| Chapter scripts | `blender/newglenn/ch01.py` … `ch10.py` | One per chapter; each scene function builds its shots on a set |
| Launch pad set | `blender/newglenn/pad.py`, `pad_fx.py`, `pad_states.py` | Pad, towers, tank farm, hangar, transporter-erector and rocket; states (day, night, after the fire); fire, steam, smoke, haze and outline "ghosts" of lost machines |
| Engine lab set | `blender/newglenn/engine.py`, `engine_parts.py`, `engine_lab.py` | BE-4-style engine with a cutaway (preburner, turbine, pumps, main valve) in a modern test lab |
| Model table set | `blender/newglenn/table.py`, `table_models.py` | Bright room, light oak table; scale models (rockets, coast, desert test stand, crates, dominoes) |
| Desk set | `blender/newglenn/desk.py`, `desk_props.py` | Bright modern office; paper props (calendar, reports, cards, planner, prints) |
| Whole-video pod scripts | `blender/cloud/pod_video.sh`, `fetch_pod.sh` | `setup`, `bench` (chosen frames, keeps the PNGs) and `run` (chapters, encodes each to mp4) on the pod; the desktop side downloads and checks each clip. `RENDERERS=3` runs three renders on one card; `ONLY_FILE` renders listed frame ranges only and encodes one small clip per range |
| RunPod helper | `scripts/runpod.ps1` (runs `scripts/runpod.py`) | `check`, `pods`, `start <name>`, `ssh <id>`, `stop <id>`, `terminate <id>` through RunPod's REST API with the owner's own key (stored by the owner outside the project). RTX 4090 only, at most $1.00 an hour, at most four pods, each pod stops itself after a few hours |
| Segment splice | `scripts/splice-segments.py <video> <chNN> <segdir> <keep>` | Puts the `ONLY_FILE` clips into a finished chapter clip in one encode, keeps the old clip, checks the frame count and every joint |
| Previs script | `blender/newglenn/previs.sh` | Quarter-size frames of a chapter on the desktop, encoded for the previs composition |
| Assembly | `src/newglenn/Video.tsx`, `Previs.tsx` | Chapter clips back to back under the cards, title, captions and sound; a previs composition per chapter |

### Photoreal 3D (Blender), whole video: Titan remake (video 15, 2026-12-30)

Four sets; the lab, model table and desk rooms are New Glenn's. Generic throughout: no names, no logos, nobody visible. See playbook §7a.

| Part | Where | Notes |
|---|---|---|
| Sequence helper | `blender/titan/seq.py` | New Glenn's `seq.py` pointed at Titan's timeline and captions |
| Chapter scripts | `blender/titan/ch01.py` … `ch13.py` | One per chapter, 90 scenes in all |
| Sea set | `blender/titan/sea.py`, `sea_parts.py` | Open water above and below the surface (deep, blue, dusk, morning), marine snow, light shafts, support ship, launch platform, tow, winter parking lot |
| Liner wreck | `blender/titan/titanic_bow.py` | Bow wreck on the sea floor (242,539 faces) and its table miniature (54,775); call it through `sea_parts.bow()` or `tank.bow_model()` |
| Submersible and pressure hull | `blender/titan/sub.py`, `hull.py` | Exterior model with a dark window; hull, rings, domes, layered wall and cut sections, same sizes as the pilot |
| Lab set | `blender/titan/lab.py`, `lab_parts.py` | New Glenn's test lab with the hull, sensor racks, counters, monitors, a pull tester |
| Model table with a water column | `blender/titan/tank.py`, `tank_models.py` | A tall glass column with a depth scale replaces every flat depth diagram; small models (press, gauge, truck, scale hulls, ships) |
| Desk papers | `blender/titan/papers.py` | Cards, quotes, checklists, calendars, badges, books, plots on New Glenn's desk |
| Stills and previs | `blender/titan/previs.sh`, `slot.sh`, `podrender.sh`, `podprevis.sh`; `blender/cloud/pod_still.sh`, `pod_queue.sh`, `fontfix.py` | Desktop builds with a memory limit; stills and the quarter-size previs rendered on a pod as chapters are queued |
| Full-size run | `blender/titan/podfinal.sh`, `clipcheck.sh` | Up to four pods: setup, one check frame per shot, run, status, fetch; clips checked for jumps off a cut |
| Assembly | `src/titan/Remake.tsx`, `src/titan/Shorts.tsx` | `TitanRemake`, `TitanRemakePrevis` (and per chapter), `TitanRemakeShort<Id>Vertical` |


### Photoreal 3D (Blender), whole video: Solar Superstorm remake (video 16, 2026-12-31)

Thirteen set modules, 137 shots. The lab, model table and desk rooms are New Glenn's, unchanged. Generic throughout: no names, no logos, nobody visible. The Earth uses two NASA pictures (Blue Marble day map, 2016 night lights; credit in the description). See playbook §7a.

| Part | Where | Notes |
|---|---|---|
| Sequence helper, chapter scripts | `blender/solarstorm/seq.py`, `ch01.py` … `ch13.py` | Titan's `seq.py` pointed at this timeline; `chNN.py --list` prints the shots and frames |
| Pod and check scripts | `blender/solarstorm/podprevis.sh`, `podfinal.sh`, `podrender.sh`, `clipcheck.sh`, `previs.sh`, `slot.sh` | `podprevis.sh` takes `PODENV=<env file>` for a second pod; `podfinal.sh N setup|stills|getstills|run|status|fetch` |
| Sun, flare, loops, coronal cloud | `blender/solarstorm/sun.py`, `sun_parts.py` | Granulated surface that stays calm (`calm_surface`), active region, magnetic loops, flare, the cloud leaving and in flight. Volumes: the most expensive frames of the video |
| Earth | `blender/solarstorm/earth.py`, `earth_cities.py`, `bake_earth.mjs`, `data/` | Day and night sides, clouds, city lights that can go dark by region |
| Around the Earth | `blender/solarstorm/magneto.py`, `spacekit.py` | Magnetic bubble with field lines and the cloud's field pointing north or south, drawn as thin light round the globe; the star field every space scene shares |
| Northern lights | `blender/solarstorm/aurora.py` | Aurora curtains and night sky with keyed strength, reach and red, for any outdoor night scene |
| Spacecraft | `blender/solarstorm/craft.py`, `craft_parts.py` | Generic satellites (flat stacked ones, a GPS type, a Sun watcher), thruster puffs, re-entry streaks |
| Town at night and morning | `blender/solarstorm/town.py`, `town_parts.py` | Street of houses under an aurora, barn and field with a tractor, lit windows, morning light |
| Ground and field | `blender/solarstorm/land.py`, `land_parts.py` | Cut-away ground layers with current paths, a long wire grounded at both ends, planted rows from above |
| Transformer and lab | `blender/solarstorm/xfmr.py`, `xfmr_parts.py`, `xlab.py` | Cutaway power transformer with windings that glow, gauges, heat damage, a blocking device on the neutral |
| Substation yard | `blender/solarstorm/yard.py`, `yard_parts.py` | Substation yard at the edge of a small town by day: a large transformer, a heavy-haul trailer, spares |
| Track and orrery | `blender/solarstorm/track.py`, `track_parts.py` | Brass Sun-to-Earth track with three lanes (light, particles, cloud) and labels on stands; a table orrery |
| Relief maps | `blender/solarstorm/maps.py`, `maps_data.py` | Table maps of North America, Québec, New England, South Africa with lines, lights and markers (coasts and borders real, the rest schematic) |
| 1859 pieces | `blender/solarstorm/period.py`, `period_parts.py` | A telegraph set (key, sounder, battery jars, paper tape, sparks), a telegraph wire with a sales tag, a brass telescope that throws the Sun's image on a card |
| Model grid | `blender/solarstorm/gridmodel.py` | Table model of plants, lines, towers, substations and a town, with lines that switch off and blockers |
| Desk papers | `blender/solarstorm/forecast.py` | Forecast sheets, storm scale, binders, dial, compass, clock, tags and report covers |
| Assembly and Shorts | `src/solarstorm/Remake.tsx`, `Shorts.tsx`, `out/solarstorm-remake-shorts/make.sh` | `SolarRemake`, `SolarRemakePrevis`, five `SolarRemakeShort…Vertical`; everything from `timeline.json` |
| Comment clip (all later videos) | `public/solarstorm/comment.mp3`, `comment.words.json` | "Drop me a comment! I'd love to hear from you!"; `CommentCard` takes a `word` function for its timings |

### Photoreal 3D (Blender), whole video: GPS Down remake (video 17, 2026-12-31)

Twenty set modules, 189 shots (186 in Blender, three cards in 2D). The lab, model table and desk rooms are New Glenn's, unchanged; the globe and the relief-map look are Solar Superstorm's. Generic throughout: no names, no logos, nobody visible. The Earth uses the same two NASA pictures as Solar (credit in the description). See playbook §7a.

| Part | Where | Notes |
|---|---|---|
| Sequence helper, chapters in parts | `blender/gpsdown/seq.py`, `ch01.py` … `ch12.py`, `chNN_a.py` / `_b` / `_c` | A chapter is two or three part files (22 in all), one builder each; `chNN.py` runs them through `seq.parts_main(N)`; a missing part renders as a gray placeholder; `chNN.py --list` prints shots and frames |
| On-screen words and day bar | `blender/gpsdown/hud.py` | `hud.words`, `hud.daybar`, `hud.check(scene)`: mid-air lines sized by capital height on screen (4.5% of the frame, 49 px at 1080p), split in two before they shrink; SCENARIO / REAL / REPLAY tags in colors tested under AgX (`GOLD`, `PALE`, `INK_GOLD`); a fix number leads its line |
| Pod and check scripts | `blender/gpsdown/podprevis.sh`, `podfinal.sh`, `podrender.sh`, `clipcheck.sh`, `previs.sh`, `slot.sh` | `podprevis.sh` uploads only this video's folder and takes a queue of chapters (`--redo`, `--status`, `--fetch`); `podfinal.sh N setup|stills|getstills|run|status|fetch` |
| Earth and constellation | `blender/gpsdown/orbit.py`, `orbit_parts.py`, `data/` | Solar's globe with about 30 navigation satellites on six orbit rings at true distance (drawn far larger than life); satellites can glow amber, carry flags, take an upload beam, send rings |
| Navigation satellite, close up | `blender/gpsdown/gpssat.py`, `gpssat_parts.py` | Generic satellite with foil body, antenna deck, two wings, a clock bay that opens on an atomic clock, a RETIRED tag, an UNHEALTHY flag |
| Ground station | `blender/gpsdown/station.py`, `station_parts.py` | A dish and low buildings under mountains at dusk |
| Control rooms | `blender/gpsdown/opsroom.py`, `opsroom_parts.py` | Modern control room with a wall of screens (track, predict, upload table, status grid, amber state), an old room with tape cabinets, a network wall |
| Container port | `blender/gpsdown/port.py`, `port_parts.py` | Terminal with cranes, stacks and straddle carriers by day and at dusk, ships waiting offshore, a ship's bridge |
| Airfield | `blender/gpsdown/airfield.py`, `airfield_parts.py` | Airliner above cloud, radio beacon and radar, a small airport with a light plane, a cloud deck |
| Cell towers | `blender/gpsdown/towers.py`, `towers_parts.py` | Three towers with clock faces, a roadside cabinet with a GPS antenna, a fork in a country road with signs |
| Night outdoors | `blender/gpsdown/nightline.py`, `nightline_parts.py`, `city.py` | Power line over hills and a town at night, a tall radio mast at dawn with ground rings, an empty staked field; a made-up city with rooftop wireless links |
| Bench instruments | `blender/gpsdown/clocks.py`, `clocks_parts.py`, `racks.py`, `racks_parts.py` | Clocks and counters (24-hour dial, frequency counter, rack clock, week counter, oscillator board), receiver shelves, three bench receivers, chart recorder, gauge, cutaway generator, panels with switches |
| Small rooms | `blender/gpsdown/rooms.py`, `boards.py`, `data/boards_glyphs.png` | Meeting room with a ticking wall clock, nightstand with a pager, emergency dispatch desk with a wall map; a split-flap arrivals board (`key_flip`), a stock ticker wall, a factory cell with a robot arm |
| Table models | `blender/gpsdown/phone.py`, `phone_parts.py`, `flow.py`, `tablebits.py` | Phone with a map and five arcs of satellites, a model city with pins; "the upload line" machine (list board, GROUND SOFTWARE box with gears, CHECK gate, dish); a pin and a clock on stands, a ruler with drop-in blocks, bars, cracked twin boxes, a corn jar, a row of everyday users under a satellite |
| Relief maps | `blender/gpsdown/gpsmaps.py`, `gpsmaps_data.py` | United States (main and backup station, ports, LORAN stations), Europe, Estonia, the United Kingdom, the Denver area |
| Desk papers | `blender/gpsdown/gpspapers.py`, `gpscharts.py` | REAL cards, reports with highlighted quotes, the pre-mortem form, calendars, the invoice, bar charts, checklists |
| Assembly and Shorts | `src/gpsdown/Remake.tsx`, `Shorts.tsx`, `out/gpsdown-remake-shorts/make.sh` | `GpsRemake`, `GpsRemakePrevis`, twelve `GpsRemakePrevis-chNN`, five `GpsRemakeShort…Vertical`; everything from `timeline.json` |

### Photoreal 3D (Blender), whole video: 737 MAX remake (video 18, 2027-01-01)

Thirteen set modules, 149 shots, every picture from Blender; six shots carry a 2D card on top (title, like and subscribe, two count cards, comment card, end card). The lab, model table and desk rooms are New Glenn's, unchanged; the relief-map look is Solar Superstorm's; the word system is GPS Down's `hud.py`. Generic throughout: no names, no logos, made-up liveries, nobody visible, empty seats. No aircraft in trouble anywhere: the accident flights are told on the bench, the flight-deck mock-up and the map tables. See playbook §7a.

| Part | Where | Notes |
|---|---|---|
| Sequence helper, chapters in parts | `blender/max737/seq.py`, `ch01.py` … `ch11.py`, `chNN_a.py` / `_b` | 18 part files of 7 to 11 shots, one builder each; `seq.hold` for a shot that only waits under a 2D card |
| On-screen words | `blender/max737/words.py` (over `blender/gpsdown/hud.py`) | `words.say`, `words.check`, `words.glow`, `words.paint`; RED / GOLD / GREEN / AMBER tested under AgX; gold date tags that lead their line; `ink=True` for dark words in the bright table and desk rooms, white with a dark rim everywhere else |
| Pod and check scripts | `blender/max737/podset.sh`, `previs.sh`, `slot.sh`, `podprevis.sh`, `podfinal.sh`, `clipcheck.sh` | `previs.sh --stills` builds and renders on the pod when `out/max737/r3d/pod.env` exists; the rest as GPS Down's |
| Airliner | `blender/max737/jet.py`, `jet_parts.py` | `build_jet("MAX" / "NG" / "CLASSIC" / "RIVAL", livery, gear=True)`: narrow-body twin with real proportions, four engine and nose variants, five made-up liveries (`WHITE`, `RED`, `STRIPES`, `BLUE`, `RIVAL`), gear up or down, flaps; scaled copies serve as desk and table models |
| Angle-of-attack vane | `blender/max737/vane.py`, `vane_parts.py` | The vane on the nose skin with its mounting plate and rivets, a flat dashed hand-size mark, airflow lines, a bench calibration stand with a big dial, a cardboard box with a REPAIRED tag |
| Skies | `blender/max737/sky.py` | Dawn sea, cloud deck, blue day sky, dusk; the empty dawn sea of the closing cards |
| Airport | `blender/max737/airport.py`, `airport_parts.py` | Apron and gate at dusk, runway at dawn, a high-plateau runway with mountains, a storage field of parked jets, a taxiway, a big hangar with a sign board (letter and stamp) |
| Engines and wing rig | `blender/max737/nacelle.py` | An old narrow engine and a new wide one on wheeled stands, and a wing section on a rig over a GROUND deck where the engine moves forward and up |
| Trim system | `blender/max737/trimsys.py`, `trimsys_parts.py` | Cutaway exhibit: trim wheel, cable run, jackscrew and horizontal tail, with air-load arrows and a padlock; the tail on a rig with a brass protractor and a speed counter (`RIG`) |
| Flight-deck mock-up | `blender/max737/flightdeck.py`, `flightdeck_parts.py` | A procedures trainer standing in the lab: displays with speed and altitude tapes, AOA DISAGREE light, control columns, trim wheels, STAB TRIM cutout switches, an options sign and an indicator with a price tag; no windows, empty seats |
| Instrument bench | `blender/max737/maxbench.py`, `maxbench_parts.py` | Chart recorder with a pen (trim traces in red and amber), nose-up / nose-down gauge, MCAS box with a lamp and a RESET flag, flip counters, column-force meters, a stopwatch, a toy robot, a pilot's cap, a digital timer, a crossed speech bubble, a maintenance cart |
| Relief maps | `blender/max737/maxmaps.py`, `maxmaps_data.py`, `data/bake_maxmaps.mjs` | Java (Jakarta, Bali, a route, a small jet on a stand, a clock), Ethiopia (Addis Ababa), both side by side, and a world map whose countries turn red group by group with model jets that settle; a flight line that stops and turns dashed; coasts and borders from Natural Earth |
| Table models | `blender/max737/maxtable.py`, `maxtable_parts.py`, `maxbits.py` | Desk models of the rival jets with a fuel gauge, an order book and a tray of tiny jets, two doors (A and B), a field of pilot caps, a simulator on its motion base with a laptop, a 1960s airport diorama with airstairs, a truck; a hazard ladder, option cards, an organization chart, coin stacks, a fuselage section with a door plug, cost tags, a timeline rail with flags |
| Desk papers | `blender/max737/maxpapers.py`, `maxdocs.py` | Approval form with a stamp, brass plaque on an easel, contract clause, project form, flight-test page, design and safety-analysis pages with a red thread, simulator-test checklist, pilot manual and glossary, work ticket, options price list, logbook, installation test, bulletin, final reports, findings form, settlement, judge's card, diagnosis clipboard, blueprint, troubleshooting chart, signed checklist, nameplates |
| Assembly and Shorts | `src/max737/Remake.tsx`, `cards.tsx`, `Shorts.tsx`, `out/max737-remake-shorts/make.sh` | `MaxRemake`, `MaxRemakePrevis`, eleven `MaxRemakePrevis-chNN`, five `MaxRemakeShort…Vertical`; everything from `timeline.json` |

## 4. 2D components

Newest and best to copy: `grid/ui.tsx` (superset of vasa/gimli ui.tsx and the one later videos import), `soyuz11/shots/common.tsx` and `kit.tsx` (identical in molasses), `soyuz11/shots/parts.tsx`, `surfside/shots/cards.tsx`.

**Core UI and helpers**

| Name | File:line | What it does |
|---|---|---|
| `useEnter`, `useProgress` | src/grid/ui.tsx:13, :25 | Spring 0→1 entrance from a local frame; eased linear progress |
| `GridBackground` | src/grid/ui.tsx:34 | Dark navy grid backdrop |
| `Finish` | src/grid/ui.tsx:49 | Vignette and thin letterbox over everything except captions |
| `DateBox` | src/grid/ui.tsx:71 | Parchment date stamp, top-left |
| `DataBox` | src/grid/ui.tsx:97 | Black monospace data box, top-right |
| `Label` | src/grid/ui.tsx:134 | Parchment callout with a red pin and a draw-on leader line |
| `ParchmentCard` | src/grid/ui.tsx:196 | Centered parchment card for titles, quotes, kinetic text |
| `Fade`, `SlowZoom`, `lerp`, `clamp` | src/grid/ui.tsx:218, :236, :233, :232 | Fade a shot in/out; slow push-in (no static holds); math helpers |
| `ClockBox`, `ScenarioTag`, `HappenedTag` | src/grid/ui.tsx:259, :292, :314 | Clock/temperature/frequency box; "SCENARIO" tag; red "THIS HAPPENED" tag |
| `shotLen`, `at`, `beatAt`, `ramp` | src/soyuz11/shots/common.tsx:11, :13, :15, :18 | Shot length; cue (S#:word) or beat as a local frame; clamped ramp |
| `TopTag`, `PlaceTag`, `SideTag` | src/soyuz11/shots/common.tsx:22, :31, :82 | Top-center label; place/date tag top-left; right-half label |
| `Blueprint`, `Statement` | src/soyuz11/shots/common.tsx:57, :72 | Blueprint paper with a grid; big serif statement |
| `PhotoPrint` | src/soyuz11/shots/common.tsx:91 | Real photo as a white-bordered print with a credit line |
| `Tag`, `Typewriter`, `Center` | src/grid/shots/common.tsx:28, :14, :278 | Bold mono label; type-on text; centering wrapper (re-exported by every later common.tsx) |
| `PlaceDate` | src/soyuz11/shots/Chapter1.tsx:17 | Date types on top-left, then the place in gold (molasses copy: Chapter1.tsx:12) |
| `BeatTag` | src/soyuz11/shots/Chapter3.tsx:13 | Top tag that swaps text at beats |
| `Navy`, `Struck`, `Big`, `Mark`, `Caption2`, `usePop` | src/soyuz11/shots/parts.tsx:15, :32, :40, :47, :489, :486 | Navy grid card backdrop; red strike-through line; big mono headline; draw-on check/cross; two-line label; pop-in |
| `Captions` (`SoyCaptions`) | src/soyuz11/Captions.tsx:33 | Sentence captions split into ≤7-word pages, with the remind line; each video has its own copy (`<Video>Captions`). Base element: src/basic-captions.element.tsx (don't edit) |

**Chapter cards, stamps, photos, end cards**

| Name | File:line | What it does |
|---|---|---|
| `ChapterOpen` | src/soyuz11/shots/kit.tsx:8 | Newest chapter card: parchment title over a dark backdrop, fades into the shot's content at `until` |
| `ChapterCard` | src/gimli/shots/common.tsx:10; src/vasa/shots/Chapter1_3D.tsx:26 | Older chapter card over a chapter's first frames (number + title) |
| `Dark`, `PinLabel`, `StatBox` | src/soyuz11/shots/kit.tsx:29, :34, :48 | Dark backdrop; parchment label pinned to a `toScreen` point; dark data box with a big value |
| `StampBox` | src/soyuz11/shots/Chapter2.tsx:79 | Newest rubber stamp: slams in, optional red strike-through (pair with `ink-stamp.mp3`) |
| `Stamp` | src/orbit/ui.tsx:166 (= aiteam/ui.tsx:166; re-exported by surfside/shots/cards.tsx, soyuz11/shots/parts.tsx) | Red rotated stamp box that slams in at `at` |
| `Stamp` (vasa) / `ReviewStamp` | src/vasa/shots/Chapter2.tsx:21; src/hyatt/diagrams.tsx:436 | Original red stamp; stamp with uneven ink and a sub-line |
| `ArchivePhoto` | src/vasa/shots/Chapter7.tsx:712; src/gimli/shots/Chapter7.tsx:652 | Full-frame archival photo with a Ken Burns move, vignette, optional date tag, credit (gimli version takes f, dur, zoom, pan, tag) |
| `LikeSubscribe` | src/gimli/shots/Chapter4.tsx:964 | Like / subscribe / bell demo with cursor clicks on the spoken words. Still the current one: soyuz11 imports it. Click frames come from `src/soyuz11/remind.ts` (`remindClicks`) |
| End card | src/soyuz11/shots/Chapter8.tsx:351 (Shot125); src/molasses-alt/shots/Chapter9.tsx:427 (Shot101) | Closing card (names, thanks), then 20 s of quiet end-screen space |
| `VerticalClip` (+ `Hook`, `EndCard`) | src/social/VerticalClip.tsx:263 (:199, :239) | 1080×1920 Shorts/Reels wrapper: hook title, big word captions, end card. Per-video lists in `src/<video>/Shorts.tsx` |
| `Crown` | src/vasa/shots/Opening2D.tsx:213 | 2D royal crown icon |

**Documents, post-mortem forms, cards**

| Name | File:line | What it does |
|---|---|---|
| `Doc` | src/ariane5/parts.tsx:168 (re-exported by surfside/shots/cards.tsx:6) | Parchment document with a title and ruled lines; rows can highlight or strike |
| `Checklist` | src/surfside/shots/cards.tsx:101 | Checklist card whose rows tick or cross in at frames (used for the post-mortem diagnosis in molasses and soyuz11) |
| Diagnosis chart (`Chart`, `ChartThenFlash`) | src/soyuz11/shots/Chapter7.tsx:19, :37 | "DIAGNOSIS: ... SYNDROME" five-symptom list; each symptom checks in, then a flash visual |
| `Symptom`, `SignSheet` | src/molasses-alt/shots/Chapter9.tsx:23, :264 | Symptom header strip with progress dots; design sheet with a signature line and seal |
| `Sheet` | src/soyuz11/shots/Chapter6.tsx:18 | Typed parchment sheet (investigation report, no real letterhead) |
| `SpecSheet`, `CrewCard` | src/soyuz11/shots/parts.tsx:454, :438 | Design spec sheet; crew name card with an optional portrait |
| `Ticket`, `Calendar`, `QuoteCard`, `TimelineBar`, `Board`, `Clock` | src/surfside/shots/cards.tsx:24, :56, :125, :135, :157, :13 | Work order; month calendar with marks; parchment quote card; labeled timeline; status board; night clock |
| `NameCard`, `Ledger` | src/molasses-alt/shots/diagrams.tsx:495, :505 | Name card with a stamped title; ledger page with amounts |
| `HeadlineCard`, `EvidenceCard`, `CheckRow`, `BigStat`, `CountUp`, `IconTile`, `SectionCard`, `TimeTag`, `SpaceBg` | src/aiteam/ui.tsx:24, :53, :134, :108, :98, :120, :153, :74, :11 | News headline (no logos); "THIS REALLY HAPPENED" card; tick row; big stat; counting number; icon tile; section card; "DAY 3" tag; space backdrop |
| `Report` / `ReportCover` | src/vasa/shots/Chapter4.tsx:372; src/gimli/shots/Chapter8.tsx:173; src/hyatt/shots/Chapter8.tsx:139; src/ariane5/shots/Chapter6.tsx:188 | Inquiry report forms and covers (file-private; copy them out) |
| `Panel`, `Toggle`, `LineChart`, `Gavel` | src/aiteam/shots/kit.tsx:31, :44, :51, :76 | Made-up dashboard panel; toggle switch; simple line chart; gavel icon |
| `Term`, `NumberBox`, `Plot`, `Person`, `Bubble`, `PriceTag`, `HexDump`, `FlightClock` | src/ariane5/parts.tsx:148, :56, :245, :225, :234, :357, :370, :305 | Typing terminal; number box; plot frame; faceless bust; speech bubble; price tag; noise digits; T+ clock |

**Gauges, diagrams, maps**

| Name | File:line | What it does |
|---|---|---|
| `PressureGauge`, `Dial` | src/soyuz11/shots/parts.tsx:414, :390 | Cabin-pressure gauge (v 0..1); countdown dial |
| `CapsuleCut`, `Profile`, `BoltChart`, `Gear` | src/soyuz11/shots/parts.tsx:142, :258, :355, :467 | Capsule cutaway with couches and valves; orbit-to-ground profile; bolt-timing chart; gear |
| `HeelGauge` | src/vasa/shots/Chapter4.tsx:176 | Half dial with green/amber/red zones and a needle |
| `Gauge` | src/molasses-alt/shots/diagrams.tsx:592; src/ariane5/parts.tsx:201 | Needle gauge (RUNNY→THICK); 0–100% load gauge with a red line |
| `Thermometer`, `ClockFace`, `FactorBars`, `TankSection`, `Arrow` | src/molasses-alt/shots/diagrams.tsx:430, :449, :467, :58, :227 | °F thermometer; analog clock; factor-of-safety bars; tank wall cross-section; arrow |
| Icons: `PaintCan`, `Bucket`, `Bomb`, `Rivet`, `ShipIcon`, `TankIcon` | src/molasses-alt/shots/diagrams.tsx:537–611 | Small SVG icons |
| `SlabSection`, `MarginBars`, `PlanView`, `JointSection`, `GateDiagram` | src/surfside/shots/diagrams.tsx:55, :251, :345, :498, :548 | Structural sections, margin bars, floor plan |
| `RodDiagram`, `BoxBeam`, `LoadArrow`, `CapacityBars`, `Rope` | src/hyatt/diagrams.tsx:133, :262, :14, :472, :388 | Hanger-rod connection, box beam, load arrows, capacity bars, rope analogy |
| `CannonDiagram`, `ChainDiagram`, `RadarScreen`, `DecayChart`, `TimelineBar`, `Skyline` | src/orbit/diagrams.tsx:14, :73, :116, :321, :229, :288 | Orbit explainer diagrams, radar screen, decay chart |
| `TrackMap`, `WarningList`, `OpsRoom` | src/orbit/ops.tsx:10, :36, :63 | Ground-track map, warning list, operations room |
| `BalanceScale`, `PowerLine`, Plant/House/Battery icons | src/grid/shots/common.tsx:227, :193, :154–184 | Supply/demand scale; wire with flowing dashes; icons |
| `HarborMap` (+ `seaProject`, `BOSTON`) | src/molasses-alt/shots/diagrams.tsx:312; src/molasses-alt/shots/seaMap.tsx:20, :49 | Neighborhood map with spreading flood; sea-route projection |
| `GenericMap` | src/orbit/diagrams.tsx:242 | Unnamed land/ocean map (no real borders) |
| `USMap`, `NightLights`, `Pin`, `MapLabel` (+ `project`, paths) | src/grid/shots/common.tsx:62, :95, :116, :131; src/grid/map.tsx:25 | US map (d3-geo), city lights, pulsing pin, label box |
| `CanadaMap` / `useCanadaMap` | src/gimli/map.tsx:77, :36 | Canada map with places |
| `BalticMap`, `City`, `ShipIcon` | src/vasa/map.tsx:89, :145, :162 | Baltic map (d3-geo + world-atlas) |
| `CityMap` | src/hyatt/scenes.tsx:174 | Stylized city map with a pin |

**Key Bridge (`src/keybridge/shots/kb.tsx`)**

| Name | File:line | What it does |
|---|---|---|
| `HarborMap`, `MapPin` | src/keybridge/shots/kb.tsx:94, :144 | Harbor map with the ship's track drawing on; pin |
| `BridgeElevation` | src/keybridge/shots/kb.tsx:207 | Bridge in elevation (truss, piers, approaches); spans solid, dashed or hidden; no vehicles or motion |
| `OneLine`, `FuelDiagram`, `TerminalBlock` | src/keybridge/shots/kb.tsx:409, :491, :562 | Ship electrical one-line diagram with breakers; fuel tank → pumps → generators; terminal block with one bad wire |
| `Thermal`, `StatusPanel`, `Timer` | src/keybridge/shots/kb.tsx:651, :841, :833 | Thermal-camera view with one hot spot; green/red status rows; countdown timer |
| `PostMortem` | src/keybridge/shots/kb.tsx:721 | Project post-mortem form whose fields fill in |
| `USBridges` | src/keybridge/shots/kb.tsx:795 | US map of bridges as dots, with envelopes and a calculation overlay |
| `ShipSide`, `ShipTop`, `TopDown`, vehicle icons | src/keybridge/shots/kb.tsx:693, :329, :343, :296–315 | Ship profile and plan; top-down bridge with cars, police and trucks |

**AI race (`src/airace/shots/parts.tsx`, `kit.tsx`)**

| Name | File:line | What it does |
|---|---|---|
| `Doc`, `SourceTag` | src/airace/shots/parts.tsx:56, :16 | Plain paper document (source · date header, no logos); source tag |
| `Quote`, `BigQuote` | src/airace/shots/parts.tsx:108, :144 | Quote that types on word by word with red underlines on key words; big serif quote with its source |
| `LabPlate`, `Gauge`, `VBar` | src/airace/shots/parts.tsx:182, :208, :242 | Name plate in a lab color; semicircle gauge with red zone; labeled vertical bar |
| `Icon` | src/airace/shots/parts.tsx:251 | Flat icon set: tower, plant, reactor, data center, chip, clipboard, gavel, book, phone and more |
| `ChapterOpen`, `Panel`, `Toggle`, `LineChart`, `Gavel` | src/airace/shots/kit.tsx:9, :31, :44, :51, :76 | Chapter card that fades into the shot; made-up dashboard panel; toggle switch; simple line chart; gavel |

**Titan (`src/titan/shots/kit.tsx`, `bits.tsx`)**

| Name | File:line | What it does |
|---|---|---|
| `DepthColumn`, `DMark`, `diveD`, `Titanic`, `Capsule`, `ShipIcon`, `Bubble` | src/titan/shots/kit.tsx:123, :179, :201, :72, :88, :98, :109 | Depth scale from the surface to a wreck silhouette, with a zoomable view (`DV`, `mixDV`); depth markers; dive-track path; sub and ship icons; message bubble |
| `WallSection` | src/titan/shots/kit.tsx:242 | Cross-section of a layered wall with glue lines: wrinkles, voids, porosity, a gap that opens, an inward bow |
| `PlotFrame`, `humpD`, `depthLineD` | src/titan/shots/kit.tsx:350, :376, :388 | Plain plot axes; hump curves over time; a line against depth that can bend near one end (shapes only, no values) |
| `TrafficLight`, `HitCounter`, `Meters` | src/titan/shots/kit.tsx:398, :415, :428 | Green/yellow/red light; event counter; row of channel meters, some dead |
| `Badge`, `Seats` | src/titan/shots/kit.tsx:454, :469 | Job-title ID badge with no face or name; row of empty seats (stand-ins for people, §12) |
| `QDoc`, `Cover`, `Folder`, `Row`, `CheckBox`, `Sticker`, `Pane` | src/titan/shots/kit.tsx:483, :503, :514, :540, :526, :659, :665 | Quote document with a source line; report cover in plain type; folder that opens; check/cross rows; sticker label; framed pane |
| `CalStrip`, `BoltRing`, `HullSide`, `SubSide`, `SubSil` | src/titan/shots/kit.tsx:556, :625, :587, :606, :648 | Calendar strip; ring of bolts, any subset filled; side views of the hull and the sub; generic deep-sub silhouettes |
| `ScenarioClock`, `RealTag`, `RealFrame` | src/solarstorm/shots/kit.tsx | What-if markers: a scenario clock (time and T+) for SCENARIO shots; a gold REAL tag and frame for shots of real events |
| `Track`, `GridLine`, `XfmrCut`, `Compass`, `Console`, `Binder`, `GeoMap`, `USMap`, `Pin`, `WarnBar` | src/solarstorm/shots/kit.tsx | Sun-to-Earth track with lanes; power-line diagram (plant, towers, transformers, town, load bars); transformer cutaway; north/south compass; control console; binder; outline maps by view (`VIEWS`) and a US region map; map pin; warning-time bar |
| `DayBar`, `Phone`, `CellTower`, `Receiver`, `UploadCard`, `Flow`, `ErrorGraph`, `WeekStrip`, `HBar`, `DishSite`, `Rack`, `Mast`, `Beacon`, `Airliner`, `TractorTop`, `Pager`, `ClockFace`, `Sat2D`, `SigArcs` | src/gpsdown/shots/kit.tsx | What-if day counter (DAY 0–7 with pips); phone with a map and five signal bars; cell tower with a GPS puck and a clock; timing receiver; upload table card; ground-to-satellite flow diagram; growing-error graph; week strip; horizontal bar; dish site at dusk; equipment rack; radio mast and beacon; airliner and tractor from above; pager; clock face; 2D satellite with signal arcs |
| `NewGlennCards`, `NewGlennTitle` | src/newglenn/shots/Cards.tsx, Title.tsx | Comment card, mid-video reminder and like/subscribe card over a held frame of a video clip; title lettering over a 3D shot |
| `CommentCard` | src/titan/shots/bits.tsx:58 | Comment call-to-action card for the spoken comment line (`public/titan/comment.mp3`, timings in `src/titan/remind.ts`: `COMMENT_STARTS`, `commentWord`) |
| `DateType`, `Inset`, `SymptomCard`, `Big`, `Hdr` | src/titan/shots/bits.tsx:9, :20, :33, :44; kit.tsx:43 | Typed date tag; inset frame; numbered symptom card; big kinetic line; chapter header that sits on a shot (replaces a short title card) |

## 5. Scripts (`scripts/`)

| Script | What it does |
|---|---|
| align-script.py | Script-accurate captions: approved script wording with whisperX timings; lists differences |
| clip-audio-from-master.sh | Gives a vertical clip the finished video's sound for its frames, fades into the end card, levels it |
| finish-audio.sh | Brings a full render to about -14 LUFS with true peak ≤ -1 dBFS, without re-encoding video |
| finish-clip.sh | Finishes a vertical clip: fades the sound before the 2.5 s end card, then runs finish-audio |
| flicker-check.py | Finds single-frame jumps in a render (hits should be shot cuts only) |
| previs-compare.py | Blender videos: compares the full-size chapter clips with the approved previs clips, shot by shot, and lists the shots that differ most (catches an input missing on the pod) |
| nosk-run.py | Runs whisperX scripts without loading scikit-learn (Windows Smart App Control workaround) |
| realign-words.py | Re-runs whisperX forced alignment with numbers spelled as words |
| stills.mjs | Renders many stills from one bundle (`<Comp>:<frame>` list) |
| timed.mjs | Runs a slow step and logs machine, cores and rate (fps, s/still, × realtime) to `narration/<video>/timings.csv` |
| storyboard.py | shots.json + captions → timed storyboard.md and frame-accurate timeline.json |
| whisperx-to-captions.mjs | whisperX JSON → Remotion `Caption[]` (page break per sentence) |
| zfight-check.py | Detects shimmer on flat 3D surfaces (z-fighting) that flicker-check misses |
