# New opening: hand-off to the desktop

**Status 2026-12-28:** voice and storyboard approved (see `approvals.md`). Next: the build, on the desktop. No video code changed: the approved version still renders as it was.

**What changes:** shots 1–9 only (0:00–0:35). The title card and everything from "Start with the physics" are the same, 10.3 s earlier (308–310 frames, by rounding). Running time 11:57 (was 12:07).

## Files
- `storyboard-v2.md`, `shots-v2.json`: written by `build-opening-v2.py` plus `scripts/storyboard.py`.
- `public/titan/v2/`: `voiceover.mp3`, `voiceover.captions.json`, `timeline.json`.
- `opening-v2-concepts.png`: test frames of shots 1, 2 / 3, 4 / 6, 8. `opening-v2-testframes.tsx.txt` is their code (cameras, plot, positions), to copy from. The text there has no animation.

## Steps
1. Copy the three files in `public/titan/v2/` over the ones in `public/titan/`. Copy `shots-v2.json` over `shots.json` and `storyboard-v2.md` over `storyboard.md`. After that don't run `shots.py` or `build-opening-v2.py`. Update the first 14 lines of `sentences.txt` and the opening of `narration-full.txt` and `script.md` from `tts/hook-v2.txt`. (Its 9 sentences are split into 14 caption pages so S15 onward keep their numbers.)
2. `python3 scripts/vo-level.py public/titan/voiceover.mp3 src/titan/vo-level.json`
3. `src/titan/remind.ts`: it finds the reminder's pause by its old time (294.446). Change the test to `p.seconds === 13.2`, or the build stops with an error.
4. Rebuild shots 1–9 in `src/titan/shots/ChA.tsx`. **There must be exactly 9 plus the title card (10),** because later shots are looked up by number. Keep the exports `ST_JOHNS`, `SITE`, `MSG_V`, `FAIL_M` and `MsgScene`: chapters D and E use them.
   - Shots 2, 3 and 5 rework shots 94–95, 79 and 97 in `ChD.tsx`. Those shots stay as they are.
   - Shot 7: `Capsule` with `outline` at `FAIL_M`, as in old shots 4 and 6. Nothing else moves.
5. `src/titan/sfxCues.ts`, "A message with no reply":
   - "Underwater" and "Deep hum" move to shot 1 and stop before shot 2.
   - The paper sound goes on shot 5's quote card and shot 9's documents.
   - Remove the wind, the message tick, the flap on 7 and the pen on 9. (The tick would fall back to a fixed frame, not fail.)
   - **Shots 2, 6 and 7 are music only:** the bang, the last descent and the hull failing. Update the file's header comment, which lists the silent shots.
6. `npx tsc --noEmit`, `npx tsx scripts/check-cues.mjs titan`, then stills, a render of 0:00–0:45 for the owner, and the full render with the usual QA (playbook §10). Check the reminder and comment lines around 4:46.
7. `description.txt`: new title, first chapter name "A bang on the way up", and chapter times from the storyboard. The rest still fits.
8. The Shorts start after the opening, so they don't change.

## Rules that still apply (`build-plan.md` §4)
No people on screen, no wreckage or debris of Titan, no implosion, and no bang, cracking, alarm or implosion sounds. The bang is one plain ring. Plots are shapes only, with no values. The quote is word for word, credited to "the CEO".

## Facts on screen
All in `research.md`, from NTSB MIR-25-36: the dive 80 row (July 15, 2022, the bang, the quote, the burst of sound and the jump in strain at the same time) and June 18, 2023 with five people on board.
