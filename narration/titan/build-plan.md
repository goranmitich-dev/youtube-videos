# Titan: build plan (hand-off to the desktop)

Status 2026-12-23 (cloud session): script approved, with "move forward as autonomously as possible". Voiceover recorded, transcribed and aligned here (`public/titan/voiceover.*`, `voiceover.captions.json`, 198 sentences). Storyboard and timeline generated with real times: **151 shots + 30 beats, 11:52.5** (`storyboard.md`, `public/titan/timeline.json`). Nothing on the desktop needs re-timing; start at the build.

## Owner's instruction for this video
Work as autonomously as possible: build all chapters, self-QA, and send **one full render** for the owner's proofing. Don't stop for per-chapter reviews. Still ask before spending on sound effects (library sounds are free to use), and never upload.

## 1. Scaffold
Copy the newest video (`src/max737/`; see `ASSETS.md`) to `src/titan/`: `TitanVideo`, compositions `Titan` and `TitanChapter1..13`, `Captions.tsx`, `remind.ts`, `Sfx.tsx`, `vo-level.py` output. Register in `src/Root.tsx`.
- Reminder: a 5.9 s hold after S82 (`remind.mp3`, 5.15 s, starts 0.4 s in; words in `public/titan/remind.words.json`).
- Music-only: 2 s title card after S14; 2 s hold on "A RESCUE WAS NEVER POSSIBLE" after S157; end card holds 21 s after S198 (end-screen space).
- `S129`/`S130`: the caption regex ends a sentence at "St."; shot S129 covers both. Join the two caption pages in `Captions.tsx` so "St. John's." stays together.

## 2. 3D (`src/titan/three/`)
- `Sub`: low-poly toon Titan. White capsule fairing about 22 ft long, tail cone, four small thrusters, skid frame, one round window in the front dome (dark glass; **never anyone visible inside**). No logos or lettering.
- `Hull`: the pressure vessel alone. Dark carbon fiber cylinder (8 ft long, 5 in wall), a titanium ring on each end with a glowing glue line, a titanium dome on each ring with 18 bolts (`boltsOn` prop: 4 or 18), window in the front dome. Props for exploded view and for the five nested layers building up one at a time.
- `Sphere`: a plain metal sphere hull with a window, for the "usual answer" shots.
- Scenes: calm North Atlantic (morning, and dusk for the end card); a support ship with a stern ramp and the flat launch platform, always seen from far (generic ship, no name); the tow (ship, line, platform with the sub, choppy sea); a parking lot in winter (a few parked cars, two containers, snow settling on the sub).

## 3. 2D kit (`src/titan/shots/kit.tsx`)
Reuse: `PostMortem`/FORM, `Doc` (quote cards with a source line), `Stamp` (ink-stamp sound only), `TimelineBar`, `Checklist`, `LikeSubscribe`, the map projection, gauges.
New:
- `DepthColumn`: surface at top, Titanic silhouette at 3,840 m; markers (1,000 m window certificate; 2,500 and 2,800 m model tests; 4,200 m hull test; 3,363 m last message); dive tracks; the sub as a small white capsule icon; message bubbles on a dotted line to a ship icon.
- `WallSection`: cross-section of the cylinder wall, five 1-inch layers and four glue lines. Props: wrinkles, voids in the glue, porosity, a caliper, a delamination gap (gold line that opens), rub marks, the inward bow (local buckling). **This is the only place the failure is drawn**, as a line diagram, in chapter 11.
- `StrainPlot`: strain vs time (humps of different lengths) and strain vs depth (dives up to 80 on one straight line; 81–83 bent near the surface, after NTSB figure 21; shapes only, no invented values on the axes).
- `HitCounter` with a green/yellow/red light (30 yellow, 50 red), eight channel meters (three flat).
- `Badge`: a job-title ID badge with no face and no name (DIRECTOR OF MARINE OPERATIONS, DIRECTOR OF ENGINEERING, OPERATIONS TECHNICIAN).
- `Seats`: five empty seats (the only stand-in for the people on board), with a label that changes from PASSENGER to "MISSION SPECIALIST".
- Small pieces: thumbnail and pickup truck, nine generic deep-sub silhouettes, rule book dated 1993, bolt ring (4 of 18), stern-ramp side diagram, tow map with odometer, calendar strips.

## 4. Rules for this video (script header, playbook §12)
- No people on screen. No wreckage, no debris, no photos. The find on June 22 is a single map dot.
- No implosion animation and no implosion, alarm, cracking or bang sound effects. At S6 and S146 the capsule icon fades to an outline and the frame holds still. The "loud bang" on dive 80 is a plain ring on the dive track, silent.
- No names anywhere. OceanGate is named in plain type (no logo). The CEO only as "the CEO" in quote sources. NTSB and Coast Guard in plain type: no seals or logos.
- Quotes on screen must match `research.md` word for word; the paraphrased guidance line (S154) is marked "paraphrased".
- On-screen numbers must match `research.md`. "About 1.1" is always shown with "tested 4,200 m · needed 3,840 m".
- Music: calm; drop it lower under chapter 10 (the last dive) and keep the 2 s hold after S157 quiet.
- Chapter titles in the description are the storyboard's (viewer-facing).

## 5. Then
SFX plan (library first; ask before spending; never `stamp.mp3`) → full render on the desktop (`--concurrency=12`, through `timed.mjs`) → QA (playbook §10: flicker-check, zfight-check, sweep sheets, loudness, `finish-audio.sh`) → send the full render to the owner. After approval: description, release folder, five vertical Shorts (for other platforms), checklist and log.
