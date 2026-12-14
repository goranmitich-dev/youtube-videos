# Key Bridge: build plan (handoff)

Status 2026-12-14: script, voiceover and storyboard approved. Owner: **build every chapter and render the whole video in one go; no per-chapter review**; send the full render for proofing (see `approvals.md`). Next: build → SFX proposal (ask before spending) → full render → QA (playbook §10) → send.

## Done
- `src/keybridge/` scaffold copied from soyuz11: `KeyBridgeVideo.tsx` (compositions `KeyBridge`, `KeyBridgeChapter1..10`, registered in `src/Root.tsx`), `data.ts`, `remind.ts` (6.1 s hold after S55), `Captions.tsx`, `Sfx.tsx`, `sfxCues.ts` (empty), `theme.ts` (night-harbor palette), `vo-level.json` (from new `scripts/vo-level.py`), `music-loudness.json`, `shots/common.tsx`, `shots/index.ts` (empty SHOTS: every shot is a placeholder).
- Typecheck passes.

## 3D to build: `src/keybridge/three/Harbor.tsx`
Units meters. Bridge along x at z = 0; ship channel along z (ship sails +z toward the bridge).
- **Bridge:** main span 366 m, main piers at x = ±183 (southwest pier = x −183, Pier 17); side truss spans to x = ±403; deck at y = 56 (185 ft clearance), 4 lanes; through truss, two planes at z = ±11; top chord height above deck: 14 at |x| = 403 rising to 40 at the main piers, arching to about 58 at midspan. Members as instanced thin boxes between node points (verticals every ~20 m, alternating diagonals). Approach spans on paired columns every ~50 m out to |x| ≈ 1300, deck descending to ~8 m. Four round concrete dolphins per main pier and a concrete-and-timber fender around each main pier base. Roadway lights (emissive dots) along both edges.
- **Dali:** 300 m long, 48 m beam; hull from an extruded top-view shape (pointed bow, square stern), dark hull; deckhouse **forward** (about a third back from the bow), funnel aft; container stacks as instanced columns with per-instance colors; `lit` prop (0..1) for windows and deck lights (blackouts).
- **Tug** (~30 m), **police car** (light bar), **work truck** (amber beacon), **new cable-stayed bridge** (two towers, fan cables).
- **Scene:** `HarborScene({ camera, mood: "night" | "day" | "dawn", bridge?: boolean | "new" })`, built on `gimli/three/World` `Scene3D` (far ≈ 6000); night = dark sky/fog and dimmed material colors (a context factor), water plane y = −0.3, land y = +0.5 (keep ≥ 0.2 m between layers, playbook §13). Reuse `camAt`/`orbit` from `molasses/three/Waterfront`, toon materials and `Outlines` as there.

## 2D to build: `src/keybridge/shots/kb.tsx`
Reuse: `Navy`, `Big`, `Mark` (soyuz11/shots/parts), `Doc`, `Checklist`, `TimelineBar`, `Stamp` (surfside/shots/cards), `TopTag`, `Statement`, `PhotoPrint` (soyuz11/shots/common), `StatBox`, `PinLabel`, `ChapterOpen` (soyuz11/shots/kit), `LikeSubscribe` (gimli/shots/Chapter4), `USMap` + `project` (grid). Title card and end card: follow soyuz11 Chapter1 Shot13 and Chapter8 Shot125.
New: schematic Baltimore harbor map (river to the bay, bridge line, Fort McHenry, the two tunnels); bridge elevation line drawing (spans can go dashed, ship outline, force arrows); top-down bridge (lanes, car icons, police at both ends, work trucks mid-span, ship outline); ship electrical one-line (4 generators → HV switchboard → TR1/TR2 with breakers → LV switchboard → loads: lights, engine cooling pumps, steering pumps, fuel pump), with states; fuel diagram (flushing pump vs supply pumps, AUTO-RESTART tags); terminal-block macro (clamps, wires, label sleeves, the bad wire short of its clamp); thermal view (iron palette, one hot spot); horizontal comparison bars (force 4×+, risk ~30×); ship side silhouettes with scale (1970s ship vs Dali, 1/10); post-mortem form; six gold work lights; U.S. map with 68 dots in 19 states.

## Rules to keep (from the script header and playbook §12)
Nobody shown on the bridge as it falls (static dashed line drawing, no falling motion, no vehicles); road crew only as parked trucks before the impact; names only in the description's memorial line; nobody blamed by name; legal cases "still in court"; no crash/collapse SFX. On-screen numbers must match `research.md` (Dali ~980 ft; 8.9 kn at the first blackout; impact 01:29:09 at ~6.4 kn).

## Still open
- Public-domain photos for the four "Archive photo" shots (8, 115, 137, 181): the Commons search was running in the original session; check `public/keybridge/photos/` and `CREDITS.md`; if missing, redo the search (playbook §9; U.S. government sources; no identifiable people). Show the owner the picks.
- SFX proposal (reuse first, `ASSETS.md`; never `stamp.mp3`), then render, QA, send.
