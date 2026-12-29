# GPS down (video 17): build plan

Status 2026-12-27 (desktop): research checked at primary sources, script written, voiceover recorded and timed, storyboard and timeline generated with real times: **189 shots + 36 beats, 14:02** (`storyboard.md`, `public/gpsdown/timeline.json`, 285 sentences in `sentences.txt`).

## Owner's instruction
Run autonomously (voice, 2026-12-27): build all shots, self-check, and send **one full render** for proofing. No per-chapter reviews. Sound effects under $1 need no ask (log the spend); never upload.

## Code layout (`src/gpsdown/`)
- `GpsDownVideo.tsx`: compositions `GpsDown` and `GpsDownChapter1..12`. `data.ts`, `Captions.tsx`, `remind.ts`, `Sfx.tsx`, `sfxCues.ts`, `theme.ts` as in video 16.
- `shots/kit.tsx`: everything from the solar superstorm kit, plus `DayBar`, `CapR`, `Lower`, `Sat2D`, `SigArcs`, `ClockFace`, `Phone`, `CellTower`, `Receiver`, `UploadCard`, `Flow`, `ErrorGraph`, `WeekStrip`, `HBar`, `DishSite`, `Rack`, `Mast`, `Beacon`, `Airliner`, `TractorTop`, `Pager`, `Dusk`. Preview comps: `GpsKit-A..E`.
- `three/Orbit.tsx`: `Constellation` (layouts `GPS`, `GLONASS`, `GALILEO`; satellite state 0 OK, 1 BAD amber, 2 UNHEALTHY gray with a red flag), `GpsSat` (close-up), `SignalRings`, `Dish`, `Beam`, `surface`, `satPos`, `wideCam`, `DAY`, and `Earth`/`SpaceCanvas`/`Stars`/`spinFor` re-exported.
- `three/Port.tsx`: the container terminal (`Port`, `PORT_CAMS`).
- Shots by file: `ChA` 1–25 · `ChB` 26–47 · `ChC` 48–73 · `ChD` 74–99 · `ChE` 100–131 · `ChF` 132–160 · `ChG` 161–189.

## The two on-screen states (the format's core)
- **SCENARIO** shots carry the day counter (`DayBar`, top left): DAY 0 Monday (the upload) · DAY 1 Tuesday (switched off; where am I?) · DAY 2 Wednesday (time) · DAY 3 Thursday and DAY 4 Friday (what doesn't break; the pile-up) · DAY 6 Sunday (found) · DAY 7 Monday (back). The replay (shots 175–184) adds the REPLAY tag.
- **REAL** shots carry the gold `RealTag` ("REAL · year" + place or detail) with `RealFrame`/`RealBg`, and never the day counter. Every REAL tag's year, place and numbers must match `research.md` and the script's fact-check table.
- Shots that are neither (how GPS works, the fixes list, the bill's frame) carry no tag.

## Rules
- No people on screen: operators are empty chairs and headsets, vehicles have no visible drivers. No death counts, no panic, no alarm sounds.
- Real organizations in plain type only; no logos, seals, liveries or brand names. The Russian and European systems are drawn with a different ring layout and gold rings so they don't read as GPS.
- Quotes word for word with a source line (they are in the storyboard's text column and `script.md`'s fact-check table).
- Captions own the bottom of the frame (below y ≈ 900): keep labels and data in the top two-thirds. Top left belongs to the DayBar or the RealTag; use `CapR` (top right) or `Cap` (top center) for a shot's label.
- American English. Text large enough to read at half size.
- Every animation is a function of `useCurrentFrame()`; cues come from `at(n, "S12:word")`, `beatAt(n, i)`, `shotLen(n)` in `shots/common.tsx`.
- Music-only holds: title card (pause shot 11, 3.5 s), factory (131, 2 s), "A VERY EXPENSIVE WEEK" (154, 2 s), "BORING IS THE GOAL" (184, 1.5 s). Reminder + comment hold: pause shot 73 (13.2 s). Comment hold: pause shot 188 (7.5 s). End card 189 holds 21 s (the last 20 s visually quiet).

## Then
Stills check of every shot → sound cue list (library first; never `stamp.mp3`) → full render on the desktop (`--concurrency=12`, through `timed.mjs`) → QA (flicker-check, zfight-check, sweep sheets, loudness, `finish-audio.sh`) → send the full render to the owner. After approval: description, release folder, Shorts, checklist, log, lessons.
