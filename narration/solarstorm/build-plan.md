# Solar superstorm: build plan (hand-off to the desktop)

Status 2026-12-27 (cloud session): topic chosen with "proceed autonomously". Research checked at the primary sources, script written and sent to the owner, voiceover recorded, transcribed and aligned here (`public/solarstorm/voiceover.*`, `voiceover.captions.json`, 213 sentences). Storyboard and timeline generated with real times: **137 shots + 43 beats, 11:39.5** (`storyboard.md`, `public/solarstorm/timeline.json`). Nothing needs re-timing; start at the build.

## Owner's instruction for this video
Proceed autonomously: build all shots, self-QA, and send **one full render** for the owner's proofing. No per-chapter reviews. Still propose any new paid sound effect with its cost first (library sounds are free to use), and never upload.

## 1. Scaffold
Copy the newest video (`src/titan/`; see `ASSETS.md`) to `src/solarstorm/`: `SolarStormVideo`, compositions `SolarStorm` and `SolarStormChapter1..13`, `Captions.tsx`, `remind.ts`, `Sfx.tsx`, `Shorts.tsx`. Register in `src/Root.tsx`. Remake `public/solarstorm/voiceover.wav` from the `.mp3` if a step needs it.
- **Reminder and comment clips are already in `public/solarstorm/`** (`remind.mp3` 5.15 s, `comment.mp3` 6.72 s, with their `.words.json`), copied from Titan. Mid-video: a 13.2 s hold after S66 (reminder, then comment card). End: a 7.5 s hold after S212 for the comment card, as in Titan (`COMMENT_STARTS` in `src/titan/remind.ts`).
- Music-only holds: 2 s title card after S13; 2 s on the aurora after S86; 2 s on "A VERY BAD YEAR" after S161; 1.5 s on "BORING IS THE GOAL" after S208; the end card holds 21 s after S213.
- Voiceover part starts: 0, 202.01, 434.90, 600.75 s.
- whisperX heard an extra "It's" before "Three forty in the morning" (S67, 202.06 s). The captions follow the script. Listen there; if the word is really spoken, add it to the caption.

## 2. The two on-screen states (the format's core)
- **SCENARIO** shots carry the scenario clock (top left): time of day plus T+ hours, under a SCENARIO tag. Timeline: flare 10:04 a.m. (T+0) · protons ~10:45 · forecast 12:30 p.m. · L1 reading 3:40 a.m. (T+17:36) · arrival 4:00 a.m. · collapse 4:31 a.m. The replay (chapter 12) adds a REPLAY tag.
- **REAL** shots carry a gold tag "REAL · <year>" (with the place) and never the clock. Make the two looks distinct at a glance (for example: scenario shots on navy with the clock; real shots with a parchment-gold border).

## 3. 3D (`src/solarstorm/three/`)
- `Sun`: toon sphere, slow granulation bands, a sunspot group, a white flash patch (`flash` 0..1). `Cloud`: translucent gold shell/arc that expands from the Sun with looped field lines inside and a field-direction arrow (`dir`: north, south, undecided).
- `Earth`: toon globe with a day/night line, thin blue field lines that can shake, aurora rings whose latitude is a prop, city lights on the night side. Reuse what fits from the orbit video's Earth and satellites (`src/orbit/`, see `ASSETS.md`).
- Spacecraft: a coronagraph satellite (disk in front of the Sun), an older weathered one, two or three small monitors at the lookout point, a flat-panel satellite for the stack of 49 and for the orbit-dot fields (instanced), a toon space station with one highlighted module. No logos or names on any of them.
- `NightTown`: small town at night (houses, water tower, transmission line on the horizon, phones on tripods in yards, no people) with aurora curtains (red and green, animated ribbons); a morning version.
- `Transformer`: big power transformer on a pad (tank, radiators, bushings), a pickup for scale, a heavy-haul trailer; three smaller units on road trailers.

## 4. 2D kit (`src/solarstorm/shots/kit.tsx`)
Reuse: the incident form, `QDoc`/`Cover` (quote and report cards with a source line), `CalStrip`, `Row`/`CheckBox`, `Badge`-style tags, `LikeSubscribe`, `CommentCard`, the map projection (`src/grid`, `src/gimli/map.tsx`) for North America, Québec, New Zealand, South Africa and the world.
New:
- `Track`: the Sun-to-Earth strip with three lanes (LIGHT 8 min · PROTONS within the hour · CLOUD ~18 h), the L1 mark, clocks per lane. Labeled NOT TO SCALE.
- `ScenarioClock` and `RealTag`.
- `GridLine`: one-line diagram (plant, step-up transformer, long line on towers, step-down transformer, town) over a ground band; blue sine ribbon for AC, flat gold ribbon for the storm current entering through the transformer neutrals; lines that can open (gray), load bars, maintenance cones.
- `XfmrCut`: transformer cutaway (core, windings, tank, neutral lead to ground) with heat, a lopsided output wave, and the blocker box on the neutral.
- `Compass` (N/S needle that swings, locks and pins), `WarnBar` (60 min vs 15 min; 18 h vs 15 min), `StormScale` (five steps, MINOR at the bottom), `RangeBar` (A BAD WEEK … A BAD DECADE with pins for Lloyd's, NERC and "our pick"), `Dial` (1%–12% per decade), `HazardMap` (two-tone US map; Maine and Idaho pins).
- Period pieces: the 1859 telescope projecting the Sun (two white patches on the sunspot sketch), the telegraph desk (key, sounder, battery jars, paper tape), the mountain camp at "dawn".

## 5. Rules for this video (script header, playbook §1 "what if" variant)
- No people on screen: operators are empty chairs and headsets; the yards have tripods and porch lights.
- No death counts, no hospitals in trouble, no panic scenes. The blackout is a map going dark and coming back.
- Every REAL tag's year, place and numbers must match `research.md`. Quotes word for word with their source line: "extremely compromised" (dealer notice, May 2024); "Better than with our batteries on" (Boston–Portland, 1859); Baker's "one week earlier" line is narrated as a paraphrase, so the card says: D. Baker, via NASA (2014), and uses his words from `research.md`.
- Real organizations in plain type only (Lloyd's, NERC, USGS, NASA, Wood Mackenzie as a source line). No logos, no agency seals, no SpaceX or Starlink branding (say "49 new satellites" on screen; the narration names Starlink).
- The scenario's own damage (chapter 9, S156–S161) is tagged SCENARIO · OUR PICK: THE MIDDLE.
- No alarm sounds. Sound ideas from the library: wind, typewriter (date tags), pen, pages, servo, click, ink-stamp (once, on a REAL tag if it lands in a pause); a low hum for the grid and a soft shimmer for the aurora would be new sounds: propose them with cost first.
- Chapter titles in the description are the storyboard's (viewer-facing).

## 6. Then
SFX plan (library first; ask before spending; never `stamp.mp3`) → full render on the desktop (`--concurrency=12`, through `timed.mjs`) → QA (playbook §10: flicker-check, zfight-check, sweep sheets, loudness, `finish-audio.sh`) → send the full render to the owner. After approval: description (sources from `research.md`), release folder `16 Solar Superstorm`, five vertical Shorts (for other platforms), checklist, log and wrap-up notes.
