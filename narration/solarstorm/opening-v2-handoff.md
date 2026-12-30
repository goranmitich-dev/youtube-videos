# Shorter opening: hand-off to the desktop

**Status 2026-12-28:** the owner asked for the cut ("Prepare Solar cut"). Tested here and reverted, so the previous version still renders as it was. Test clip approved. Next: the full render, on the desktop.

**What changes:** "I'm an engineer, and I like a failure I can study before it happens." is gone, with its shot (the PRE-MORTEM form). No new recording. The three REAL panels now run straight into the title card. Everything from the title card on is the same, 4.07 s earlier (121–123 frames, by rounding). Running time 11:35 (was 11:40).

Still 137 shots, so later shots keep their numbers: the tractor panel, once a beat in shot 6, is now shot 7, with no visible cut between them. "So let's run the whole storm," and "hour by hour…" count as two sentences, so S14 onward keep theirs.

## Steps
1. Copy `voiceover.mp3`, `voiceover.captions.json` and `timeline.json` from `public/solarstorm/v2/` over the ones in `public/solarstorm/`, and `vo-level.json` from the same folder over `src/solarstorm/vo-level.json`.
2. Copy `shots-v2.json` over `shots.json` and `storyboard-v2.md` over `storyboard.md`. `shots.py` is then out of date: don't run it. Don't rerun `build-opening-v2.py` either (it reads the old files).
3. `git apply narration/solarstorm/opening-v2.patch` (add `--ignore-whitespace` if Windows line endings get in the way). It changes shots 6 and 7, removes the pen sound, finds the reminder's pause by its length instead of its old time, and updates the script files and the chapter times in `description.txt`.
4. `npx tsc --noEmit` and `npx tsx scripts/check-cues.mjs solarstorm` (both passed here: 434 cues, 0 problems).
5. Full render with the usual QA (playbook §10). Check the reminder and comment lines around 3:19.
6. Replace the full video and `description.txt` in the release folder and its Drive mirror.
7. The Shorts use shots 87 and later, so they don't change.

## Checked in the cloud
- The join is in complete silence, with a 0.6 s pause.
- The rest of the narration matches the approved one at five points, 4.07 s earlier.
- Test render of 0:29–0:40: the only jumps are the two real shot cuts, none where shot 6 meets shot 7.
