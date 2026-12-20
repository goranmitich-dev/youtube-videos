# Millennium Tower: build plan (hand-off to the desktop)

Status 2026-12-20: script, voiceover and storyboard approved (`approvals.md`). Built so far in a cloud session: research, script, voiceover, captions, storyboard, timeline, chart data, photo picks. **Nothing in `src/millennium/` yet.**

Owner's working style on the last videos: build all chapters, self-QA, then send **one full render** for proofing. Confirm that at the start ("build it all and send the full render, like Key Bridge?") and record the answer in `approvals.md`.

Next: scaffold → 3D → 2D kit → chapters → stills check → SFX proposal (ask before spending; reuse first) → full render → QA (playbook §10) → send. Then description, chapters list and release files (§11).

## Inputs (all committed)
- `narration/millennium/script.md`, `research.md` (every on-screen number's source), `storyboard.md`, `shots.json` (145 shots + 35 beats, 11:32).
- `public/millennium/voiceover.mp3` (11:02; remake `voiceover.wav` from it on Windows, see `WINDOWS-SETUP.md`), `voiceover.captions.json` (186 sentences), `timeline.json`, `remind.mp3` (5.33 s) + `remind.words.json` (hold 5.8 s after S65), `chart-data.json`.
- Photos: `public/millennium/photos/` + `CREDITS.md`. Only `tower-2019.jpg` is downloaded (Commons rate-limited the cloud). **Fetch the other six by their Commons titles in `CREDITS.md`**, scale to ≤ 2400 px, and check each for identifiable people (crop or skip if any). Shots: S2 tower-2016, S36 a construction photo, S52 construction-2008-jan, S63/S64 tower-2019, S78 transit-dig-2017, S115 pile-2022.

## Scaffold
Copy the newest shell (`src/keybridge/`: `KeyBridgeVideo.tsx`, `data.ts`, `remind.ts`, `Captions.tsx`, `Sfx.tsx`, `sfxCues.ts`, `shots/common.tsx`, `shots/index.ts`) to `src/millennium/` with renames (`MillenniumVideo`, compositions `Millennium`, `MillenniumChapter1..11`), register in `src/Root.tsx`. Set the reminder hold to S65 / 5.8 s. Run `python3 scripts/vo-level.py` for `vo-level.json` (as Key Bridge) and copy the music-loudness approach. Check the music loop point (§8) and the pause cut tails (§13, "Pause cuts clip words").

## 3D: `src/millennium/three/Tower.tsx`
Units feet or meters, but keep the soil depths true to scale against the tower (the cutaway is a key image). Reuse `gimli/three/World` `Scene3D`, toon materials, `Outlines`, `camAt`/`orbit` from `molasses/three/Waterfront`.
- **Tower:** 58 stories, 605 ft roof / 645 ft top; slender blue-gray glass prism with chamfered corners and a stepped, crystal-cut crown (see `tower-2019.jpg`); lit windows by night. A `tilt` prop (degrees, exaggerated, about the base's northwest edge) and a `sink` prop (moves it into the ground). Always label tilt shots "TILT EXAGGERATED".
- **Mid-rise:** 12-story neighbor on the northeast; a two-story glass atrium between.
- **Streets:** Mission Street (north side) and Fremont Street (west side) with sidewalks; a generic downtown block around; the transit center site to the south (a deep pit with pumps and a buttress wall of large round piles for S79/S82; later its park roof, optional).
- **Ground cutaway:** a soil block under the tower with layers at true depth: fill (0–~20 ft), bay mud (~20–40), dense sand (40–90), old clay (90–220), bedrock (220+). Layer colors distinct and labeled; a depth ruler on the side. Layers must be able to appear one by one (S19–S23).
- **Foundation:** 10-ft mat; ~950 precast piles about 80 ft long (instanced) with tips in the sand; optional friction arrows; a pressure bulb in the clay (S100).
- **Fix:** perimeter piles under the Mission and Fremont sidewalks, ~300 ft to rock (52 in the first plan, 6 + 12 = 18 in the final), each a 24-in pipe inside a 36-in casing through the top ~100 ft; a concrete collar along those two edges tied to the mat; hydraulic jacks on the pile heads with a load readout.
- **Other:** survey tripod and level (no faces), crack gauges on basement walls, drill rig beside the slab, ghost buildings for the "two choices" shot (S31–S33), wireframe tower for the earthquake model (S92), 32 sensor dots on 10 floors (S96).

## 2D kit: `src/millennium/shots/mt.tsx`
Reuse from `ASSETS.md`: `PostMortem` (keybridge kb.tsx), `Doc`, `SourceTag`, `Gauge`, `VBar`, `Icon` (airace parts.tsx), `Stamp` (surfside cards; **ink-stamp sound only, never `stamp.mp3`**), `TopTag`, `StatBox`, `PinLabel`, `PhotoPrint` / `ArchivePhoto`, `LikeSubscribe` (gimli Chapter4), title card and end card patterns (soyuz11 Chapter1 Shot13 and Chapter8 Shot125).
New:
- **Settlement chart** and **roof-lean chart** from `chart-data.json` (read its notes: line = average; tags carry the script's numbers). Label "Redrawn from city monitoring data (approximate)".
- **Soil column** (2D version), **clay particles** with water (S25–S27, S101), **sponge** under a book (S30).
- **Old shoreline map** of San Francisco (dashed 1850s shoreline, site pinned in former water, buried hull outline).
- **Lever diagram** (2 in at the base → over a foot at the roof), **roof plan arrows** (14 W, 6 N), **tolerance gauge** (green to 6 in).
- **Two-stories split screen** with speech cards; **lawsuit web** of generic role boxes (no names).
- **Bumper jack** line drawing (car, flat tire, jack); **casing section**; **rate dial** (1/8 → ~1 in a year); **pile-count options** (6 … 52, 18 circled); **load-steps chart** (500 → 1,000 kips, 100 a day); **kip conversion** card.
- **Award plaque** (generic, no logo), **report stack** (Report 143 on top), **generic headline cards** (no outlet logos), **city letter** (no names).

## Rules for this video
- Nobody hurt; the city found it safe: humor on soil, numbers, paperwork and the fix, never on residents.
- No company, lawyer or person names on screen; "the developer" and "the transit agency" only. No real city seal or logos.
- Lean always drawn exaggerated and labeled.
- On-screen numbers must match `research.md` and the storyboard text.
- Photos: credit every one in the description (CC BY-SA needs it).
- Chapter titles in the description are the storyboard's (viewer-facing), never "Hook" or "End" (rule 14).
