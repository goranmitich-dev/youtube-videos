# Key Bridge: brief for building a chapter group

You are building some of the shots of a ~12-minute Remotion (v4) documentary, "The Day a Cargo Ship Brought Down a Major American Bridge" (Francis Scott Key Bridge, Baltimore, March 26, 2024). The voiceover, captions, timeline, 3D scene and 2D kit already exist. Your job: write the shot components for your chapter group in **one file**, `src/keybridge/shots/Ch<X>.tsx`, which already exists as a stub exporting `CH<X>: Record<number, React.FC>`. `src/keybridge/shots/index.ts` already merges every group into `SHOTS`, so a shot shows up in the `KeyBridge` composition as soon as you register it.

## Read first
- `VIDEO-PLAYBOOK.md` §7 (visual style), §12 (disasters with deaths: sensitivity rules), §13 (visual pitfalls).
- `narration/keybridge/storyboard.md`: your rows (what we see, on-screen text, narration). `narration/keybridge/shots.json`: each shot's cue (`S#` or `S#:word`); beats are rows with `"beat": true` inside the shot before them.
- `narration/keybridge/script.md` (header rules and narration), `narration/keybridge/research.md` (numbers: on-screen numbers must match it).
- Code: `src/keybridge/shots/kb.tsx` (2D kit; see the doc comments), `src/keybridge/three/Harbor.tsx` (3D: `HarborScene`, `KeyBridge`, `Dali`, `Tug`, `PoliceCar`, `WorkTruck`, `Car`, `Terminal`, `Crane`, `NewBridge`, `camAt`, `orbit`, `onDali`, constants `BRIDGE`, `SW_PIER`, `DALI`), `src/keybridge/three/Preview.tsx` (usage examples of both), `src/keybridge/shots/common.tsx` (`at`, `beatAt`, `shotLen`, `ramp`, `TopTag`, `Statement`, `SideTag`, `PhotoPrint`, `Typewriter`), `src/keybridge/data.ts`, `src/keybridge/theme.ts`. Pattern to copy: `src/soyuz11/shots/Chapter1.tsx` (one component per shot, `const ShotN: React.FC`, registered in the record).
- Reusable parts elsewhere (import them, don't copy): `useEnter`, `ParchmentCard`, `GridBackground` (`src/grid/ui.tsx`); `Checklist`, `Calendar`, `Clock`, `Doc`, `TimelineBar` (`src/surfside/shots/cards.tsx`); `Stamp` (`src/orbit/ui.tsx`); `StatBox`, `PinLabel`, `ChapterOpen` (`src/soyuz11/shots/kit.tsx`); `Navy`, `Big`, `Mark`, `SpecSheet`, `Dial`, `PressureGauge` (`src/soyuz11/shots/parts.tsx`); `toScreen` (`src/gimli/three/World.tsx`, for pinning 2D labels to 3D points). See `ASSETS.md` for the full index.

## Timing
- Inside a shot, frames are local (0 = shot start). `at(n, "S12:forty")` gives the local frame of a word; `beatAt(n, i)` the local frame of the shot's i-th beat; `shotLen(n)` its length. Make each label or element appear on the word that names it.
- Absolute frames (for test stills): `public/keybridge/timeline.json` → `shots[].from` and `durationInFrames`.
- Shots crossfade or cut; a shot fades in over ~8–12 frames when it follows a different look. Ease everything; nothing snaps (except the blackout, which is a snap).

## Look and rules
- Channel look: navy grid backgrounds (`Navy`) for 2D cards, gold/parchment accents, IBM Plex Mono for data, EB Garamond for titles, low-poly toon 3D. Captions run bottom-center (y > ~880): keep labels and data boxes in the top two-thirds.
- **Sensitivity (non-negotiable):** nobody is shown on the bridge as it falls: static dashed line drawings only, **no falling motion, no vehicles, no people** in collapse drawings. The road crew appears only as parked work trucks (amber lights) **before** the impact, nobody visible. No names of the victims anywhere. Nobody blamed by name. Legal cases only as "still in court". No people in any 3D shot (silhouettes far back in a lit bridge window at most).
- Numbers on screen must match `research.md` and the storyboard's on-screen text (Dali ~980 ft; 8.9 kn at the first blackout; impact 01:29:09 at ~6.4 kn; 48 s to spare; 58 s lights; etc.).
- Photos (if your group has one): `PhotoPrint` or a full-frame `Img` with a slow zoom and a credit line. Files and credits are in `public/keybridge/photos/CREDITS.md`.
- 3D: `HarborScene` mood `"night"` | `"day"` | `"dawn"`. Bridge x along the deck, ship channel along z (outbound ships sail +z toward the bridge at z = 0, main span between x = ±183). `Dali` heading `-Math.PI/2` = bow toward +z. Keep the camera outside geometry; check stills for props in front of the subject.

## Constraints
- Edit **only your own Ch<X>.tsx**. Do not edit `kb.tsx`, `Harbor.tsx`, `common.tsx`, `index.ts`, `data.ts`, `Root.tsx`, or another group's file. Put any new helper drawing in your own file. If a shared part has a bug or is missing something, work around it locally and report it.
- No git commands (no commit, no stash, no checkout). Other agents are editing other Ch files at the same time.
- Typecheck: `npx tsc --noEmit -p .` and only care about errors in your own file.
- Verify visually: render stills of every shot (middle and near the end, plus each beat) with `npx remotion still KeyBridge out/kb/<X>/s<n>-<f>.png --frame=<absolute frame> --scale=0.5`, look at them, and fix overlaps, empty frames, labels under the captions, unreadable text. Render one still at a time (other agents share the CPU). No full renders.
- When done, report: shots built, anything left out or uncertain, and any shared-kit problems.
