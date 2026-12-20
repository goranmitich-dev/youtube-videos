# Millennium Tower: build notes for the shot builders

Shell: `src/millennium/MillenniumVideo.tsx` (composition `Millennium`, chapters `MillenniumChapter1..11`), `data.ts` (`timeline`, `cueFrame("S12")`, `cueFrame("S12:word")`, `shotByNumber(n)`, `sentenceEndFrame(n)`), `shots/common.tsx` (`at(n, cue)` = cue frame local to shot n, `beatAt(n, i)`, `shotLen(n)`, `ramp(f, a, b, from?, to?)`, `TopTag`, `PlaceTag`, `Blueprint`, `Statement`, `SideTag`, `PhotoPrint`, `Tag`, `Typewriter`, `Center`), `theme.ts` (`colors`, `fonts`), `remind.ts`.

Shots are registered by storyboard number in `shots/index.ts` (the lead session wires each chapter file in). A chapter file exports `export const CHX: Record<number, React.FC> = { 1: Shot1, ... }`. Every shot component is full-frame and uses `useCurrentFrame()` local to the shot (frame 0 = shot start). Narration timing: animate each label to the word that names it (`at(n, "S12:word")`). Beats in the storyboard (↳ rows) are `beatAt(n, i)`.

Captions are drawn by the shell at the bottom: keep on-screen text in the top two-thirds.

## 3D (`src/millennium/three/Tower.tsx`, `Ground.tsx`; previews `MtPreview-<Name>`, stills `out/mt/preview-*.png`)

Units: **1 scene unit = 1 ft**, true scale. Street level y = 0, depth negative y. +x east, −z north. Mission Street along x on the north side (z −155..−85), Fremont Street along z on the west side (x −145..−75), sidewalks 15 ft.
Tower footprint x ±48, z ±60 (chamfered), NW base corner (−48, 0, −60); floor 9.8 ft; crown 605 → 645 ft. Mat x ±55, z ±66, y −1.5..−11.5. 945 piles, 75 ft long, y −11..−86.5 (tips in the sand). Soil: fill 0–20, bay mud 20–40, sand 40–90, clay 90–220 (blue-gray), rock 220+. Fix piles: Mission row z −74, Fremont row x −63, heads −17, tips −300, casing to −100, collar y −2..−12. Transit pit to the south (z 91.5..240, 60 ft deep), north wall of 181 piles 7 ft across at z = 95, to −230.

- `MillenniumScene` (Tower.tsx:706): `camera`, `mood` ("dusk" | "day" | "night" | "underground"), `cut?: {face: "south"|"north"|"east"|"west", at}` (removes ground on the camera's side; at = world z for south/north, x for east/west), `streets`, `streetProps`, `pit`, `children`. Log depth on, far 30000.
- `Tower` (:368, props :327): `tilt` (deg, pivot NW base edge, leans 14 W : 6 N), `sink` (ft; negative = risen), `floors` (0–58 fractional, crane while < 58), `lit` 0–1, `opacity` (ghost), `wire` (cyan wireframe), `sway` (ft at roof), `leanDir`, `children` follow tilt and sway. `towerFrame(tilt, sink).at(p)` (:350) maps an upright point; use for labels and plumb lines.
- `MidRise` (:448) `lit`, `opacity`. `NeighborTower` (:472) `x,z,w,d,h,color,opacity,lit,pileTo,piles,friction,pileColor` (ghost buildings for "two choices", neighbors with piles to rock). `PileGroup` (:506). `Streets` (:582) `context, contextOpacity, clearRadius, towers, pit, lit`.
- `CAM` presets (:723): `streetDusk`→`streetDuskEnd` (just above the roofs from the west; street-level cameras get hidden by buildings), `riseStart`→`riseEnd` (facade rise to the crown), `tiltWide` (from the north; lean goes screen-right), `cutawayFull` and `cutawaySoil` (cut south at 0), `pileTips` (cut south at 0), `topDown` (north up; leave the Tower out, `streetProps={{context:false}}`), `fixCorner` (cut north at −74), `digAerial` (needs `pit`). Build time-lapse: pos (−1000, 520, 1000), target (0, 220, 0), fov 38, `streetProps={{clearRadius: 700}}`. `camAt`, `orbit`, `toScreen` are re-exported (`toScreen(cam, [x,y,z])` → 1920×1080 px for 2D labels pinned to 3D).
- `GroundCutaway` (Ground.tsx:155, props :42): `face, at, span, back, bottom, layers` (0–1 reveal per layer: fill, mud, sand, clay, rock), `blank`, `clayGlow`, `opacity`, `ruler` (0–1), `rulerTo` (300), `rulerX`. Label anchors: `facePoint(cut, x, depth)` :66, `rulerPoint(cut, depth)` :68, `layerPoint(cut, layer)` :70. No 3D text: draw labels in 2D over the canvas.
- `Foundation` (:268, props :248): `mat`, `piles` (0–1, random drive order), `count` (0–945), `friction`, `bulb` (pressure bulb in the clay), `load` (down arrows), `tips`, `heat` (settlement heat map, red to NW, plane at y = 1.2), `opacity`.
- `Fix` (:421, props :397): `plan` (52 | 18), `count`, `drill`, `trim` (fades the 34 dropped piles), `collar`, `jacks`, `load: {mission, fremont}`, `tipDepth`, `fat`, `markers` (street-level dots for the top-down plan), `opacity`. `FIX_PILES` (:390).
- `TransitDig` (:510): `wall` (0–1), `wallTo`, `dig`, `pumps`, `timber`, `pull`, `frame`. Needs `pit` on the scene; `cut={{face:"south", at:95}}` shows the pile wall in section.
- Props: `DrillRig` (:618), `Worker` (:646, faceless), `SurveyLevel` (:662 `laser`), `Basement` (:681 crack gauges `count` 0–103), `Sensors` (:721, 32 dots on 10 floors; put inside `<Tower opacity={0.3}>`), `FloorInterior` (:754).
- 3D notes: ghosts are transparent without outlines; the dusk city is busy, so use `contextOpacity` / `clearRadius` when the tower must stand out. Always add the 2D `TiltTag` on tilt shots.

## 2D kit (`src/millennium/shots/mt.tsx`; previews `MtKit-<Name>`, stills `out/mt/kit-*.png`)

Import from `./mt`. All in 1920×1080 px; every `p` runs 0..1 (drive with `ramp`).
- Re-exports: `PostMortem, Timer, StatusPanel, Svg, Draw, DataTag` (keybridge); `Doc, SourceTag, Gauge, VBar, Icon, Quote, BigQuote` (airace parts); `ChapterOpen, Panel, Toggle, LineChart, Gavel` (airace kit); `Stamp, Checklist, Calendar, Ticket` (surfside; Stamp sound is ink-stamp only); `Navy, Big, Mark, Struck, StatBox, PinLabel` (soyuz11); `DataBox, DateBox, Label` (grid).
- Helpers: `Tx` (:46), `BoxTag` (:65), `ArrowLine` (:84), `TiltTag` (:116), `valueAt` (:130), `SERIES` (:147).
- Charts: `TimeChart` (:159); `SettlementChart` (:343: `reveal` or `until`, `tags`, `markers` (e.g. DIG STARTS 2010.5), `rings` (Feb 2008 at 2008.1), `brackets` (15 YEARS DOWN 2006.6→2021.7, 3 YEARS FLAT 2023.46→2026.55), `highlight` (2021.35→2021.7), `projection`, `check`, `shade`, `head`, `p`); `RoofLeanChart` (:357, plus `parts`); `LeanBar` (:374, total 30, repair 7, back 2).
- Ground: `LAYERS` (:427), `SoilColumn` (:463), `ClayParticles` (:554 `press, squeeze, clock`), `ClockDial` (:638), `Sponge` (:645), `OldShorelineMap` (:730 `oldLine, fill, hull, blocks, pin`).
- Lean and gauges: `LeverDiagram` (:831), `RoofPlanArrows` (:871), `ToleranceGauge` (:967), `RateDial` (:988), `DepthGauge` (:1015), `BarCompare` (:1044), `BudgetBar` (:1074).
- Calendars: `YearStrip` (:1116), `YearFlip` (:1133).
- Arguments: `SpeechCard` (:1159), `Courthouse` (:1190), `TwoStories` (:1200), `LawsuitWeb` (:1276).
- Fix: `BumperJack` (:1326), `CasingSection` (:1374), `PileCountOptions` (:1435), `LoadStepsChart` (:1477), `KipCard` (:1552).
- Paperwork: `AwardPlaque` (:1581), `ReportStack` (:1616), `HeadlineCards` (:1657), `CityLetter` (:1685), `Envelope` (:1713).
- Cards: `MtTitleCard` (:1746), `MtEndCard` (:1763, `at` = frames of S183–S185, `thanks` = S186; text out at least 20 s before the end), `MtLikeSubscribe` (:1789; S53: `g = f + shotByNumber(53).from - REMIND_FROM`, clicks default `remindClicks()`; S144: clicks at S181:like, S181:subscribe, S182:helps, title "WORTH YOUR TIME?").

## Rules
- Nobody hurt; humor on soil, numbers, paperwork and the fix, never on residents. No company, lawyer or person names on screen ("the developer", "the transit agency"); no real city seal or logos; no identifiable people.
- Lean always drawn exaggerated with `TiltTag`. On-screen numbers match `research.md` and the storyboard.
- Photos: `public/millennium/photos/*.jpg` via `PhotoPrint` (credits in CREDITS.md; the credit line shows on screen as in earlier videos).
- Unicode superscripts don't render: use `<sup>`. Keep list rows clear of header boxes. Every frame must have something on screen (no black frames).
