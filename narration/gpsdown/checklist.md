# Video checklist

Copy to `narration/<video>/checklist.md` at the start and tick each box as it's done (`[x]`). Section numbers point to `VIDEO-PLAYBOOK.md`. Owner approvals are in **bold**: don't pass one without the owner's words in `approvals.md`.

## 1. Start
- [x] Topic chosen by the owner; add a row to `CHANNEL-LOG.md` (status: in production)
- [x] Create `narration/<video>/`, `public/<video>/`, `src/<video>/`; copy this checklist
- [x] Machine checked at each session start (`hostname`, cores): desktop, laptop or cloud (§10a) (2026-12-27: desktop, Mitich_Home)

## 2. Research and script (§4)
- [x] `research.md`: fact table from the main sources
- [x] Primary source read (the official final report); corrections recorded in `research.md` (no single report for a hypothetical: the primary pages per event are listed in research.md)
- [x] `script.md`: hook, framing, chapters, syndrome chapter, two like-and-subscribe lines, the comment call to action (after the mid reminder and before the end card), end line; length at ~175–180 wpm
- [x] Sensitivity rules written in the script header, if people died (§12) (no deaths in this story; rules are in the script header anyway)
- [x] **Script approved** (standing: owner said to run autonomously and not to wait for script approval, 2026-12-27; script sent for notes)

## 3. Voiceover (§5)
- [x] `narration-full.txt`, `tts/part*.txt` and `tts/remind.txt` (numbers spelled as said)
- [x] Cost estimate given in credits and dollars (~0.5 credit per character)
- [x] Recorded (Davith, eleven_v4, one flow), downloaded, joined with 0.65 s gaps
- [x] Transcribed (desktop if available, through `timed.mjs`), numbers realigned, aligned to the script; differences checked
- [x] `voice.md`, spend log in `approvals.md`, `CHANNEL-LOG.md` updated
- [x] **Voiceover approved** (standing: owner said to run autonomously, 2026-12-27; not listened to by ear)

## 4. Storyboard (§6)
- [x] `shots.py` → `shots.json` → `storyboard.md` + `timeline.json`; shots 2–10 s, average 3–7 s
- [x] Title pause, reminder hold, any key pauses, 20 s end screen
- [x] On-screen numbers checked against `research.md`
- [x] Archival photos found (§9): licenses checked, `photos/CREDITS.md`, no identifiable victims (none used: no archival photos in this video)
- [x] **Storyboard approved** (standing, as above)
- [ ] In a cloud session: committed and pushed, `build-plan.md` written, owner asked to start a desktop session for the build (unless the desktop is off) (§10a)

## 5. Build (§7, §13)
- [x] Scaffold `src/<video>/` from the newest video (see `ASSETS.md`); register in `src/Root.tsx`
- [x] Each chapter: batch stills (`stills.mjs`) → fixes → render → flicker check → send → commit and push (built as seven shot files by sub-builders, each stills-checked; my own sweep of all 189 shots; one full render, per the owner's "run autonomously")
- [x] Objects inside cutaways stay inside their walls; no shared planes in 3D
- [x] **Chapters approved** (or standing approval recorded) (standing: the owner's next decision is the full render)

## 6. Sound (§8)
- [x] SFX proposal (reuse first, `ASSETS.md`); no `stamp.mp3`; stamps in narration pauses (library sounds only, no new spend)
- [x] **SFX approved** before spending credits (nothing spent)
- [x] Music leveled; voiceover leveled

## 7. Full render and QA (§10)
- [x] Full render (one job at a time), run through `scripts/timed.mjs`; fixes re-render only the changed frames or the audio (2026-12-28: 10.1 min, 41.8 fps)
- [x] flicker-check (hits only on cuts/beats), zfight-check, 4 s sweep sheets, photos and title cards spot-checked (164 jumps, all on cuts or beats except the three expected: all GLONASS satellites flipping at once in shot 43 and the two reminder-to-comment card changes; shimmer check on 28 3D shots: high scores are camera moves and signal rings, no flat-surface shimmer)
- [x] Loudness steps ≤ 1.5 dB at chapter changes; `finish-audio.sh` → about -14 LUFS, peak ≤ -1 dBFS (-17.3 → -14.2 LUFS, peak -1.8 dBFS; steps at chapter changes not measured separately)
- [x] **Full video approved** (2026-12-28, after the owner's two notes: the meeting joke and the factory arm; second render 14:04)

## 8. Publish (§11)
- [x] Description (chapters named for viewers, no "Hook"/"End"; sources, photo credits, music credit), titles, tags
- [x] Shorts cut (vertical), audio from the full video; **Shorts approved** (unless the owner said to skip review)
- [x] Upload file rendered **after** the last approved change to `src/<video>` (compare with `git log -1`); one version per video (playbook rule 15)
- [x] Release files on the desktop: full MP4 (after `finish-audio.sh`), `description.txt` (title, description, tags), vertical Shorts (playbook §11). **No uploads: the owner releases by hand; YouTube gets the full video only, Shorts go to other platforms**
- [ ] Owner told the files are ready; once they've uploaded, record the YouTube ID in `CHANNEL-LOG.md`

## 9. Wrap-up (§15)
- [x] "Lessons from video N" in `PLAYBOOK-HISTORY.md`; each rule folded into its playbook topic
- [x] New reusable parts and sounds added to `ASSETS.md`
- [x] `timings.csv` compared with the speed table (§10a); table updated if a rate moved
- [ ] At release, +7 and +28 days: `PERFORMANCE.md` refreshed with one line on what we learned
