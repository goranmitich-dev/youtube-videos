# New opening: hand-off to the desktop

**Status 2026-12-28:** voice and storyboard approved (see `approvals.md`). Next: the build, on the desktop. No video code changed: the approved version still renders as it was.

**What changes:** shots 1–10 only (0:00–0:40). Everything from "To understand this building" is the same, 2.84 s earlier (85–86 frames, by rounding). Running time 11:29 (was 11:32).

## Files
- `storyboard-v2.md`, `shots-v2.json`: written by `build-opening-v2.py` plus `scripts/storyboard.py`.
- `public/millennium/v2/`: `voiceover.mp3` (rebuilt from the original parts), `voiceover.captions.json`, `timeline.json`.
- `opening-v2-concepts.png`: test frames of shots 1, 2 (top) and 3, 9 (bottom). Lettering is a placeholder.

## Steps
1. Copy the three files in `public/millennium/v2/` over the ones in `public/millennium/`. Copy `shots-v2.json` over `shots.json` and `storyboard-v2.md` over `storyboard.md`. `shots.py` is then out of date: don't run it.
2. `python3 scripts/vo-level.py public/millennium/voiceover.mp3 src/millennium/vo-level.json`
3. Rebuild shots 1–10 in `src/millennium/shots/ChA.tsx`. **There must be exactly 10,** because later shots are looked up by number. Cameras that worked in the test frames (all cut south at 0):

   | Shot | Position | Target | fov | Mood |
   |---|---|---|---|---|
   | 1 | 40, -30, 520 | 30, -45, 0 | 42 | day (raise it slightly so the rock is out of frame) |
   | 2 | `CAM.pileTips` | | | underground |
   | 3, end | -20, -140, 420 | -10, -140, 0 | 40 | underground |
   | 9 | 60, 10, 1150, pulling back to `CAM.cutawayFull` | 60, 85, 0 | 42 | dusk |

   Shots 6, 7 and 8 rework old shots 4, 8 and 6. Give `MtTitleCard` the title `["THE MILLENNIUM TOWER", "SAN FRANCISCO"]`.
4. `src/millennium/sfxCues.ts`: replace the opening's cues, and move the fixed frame numbers under "The ground under San Francisco" (1915 to 3450) 85 frames earlier. The other cues follow the shots.
5. `npx tsx scripts/check-cues.mjs millennium`, then stills, a render of chapter 1 for the owner, and the full render with the usual QA (playbook §10).
6. Description: new title, first chapter name and chapter times (from the storyboard), and the photo times. **The 2016 photo (Frank Schulenburg) is no longer used:** remove its credit. Move the other photo times 3 s earlier.
7. The Shorts don't use the opening, so they don't change.

## Facts on screen
~950 piles, ~80 ft, tips in the sand, rock from ~220 ft, about 1 in + 5 in predicted, about 6 in by February 2008 (residents moved in from April 2009), about 16 in by June 2016. All in `research.md`.
