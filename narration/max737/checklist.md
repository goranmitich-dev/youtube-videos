# Video checklist

Copy to `narration/<video>/checklist.md` at the start and tick each box as it's done (`[x]`). Section numbers point to `VIDEO-PLAYBOOK.md`. Owner approvals are in **bold**: don't pass one without the owner's words in `approvals.md`.

## 1. Start
- [x] Topic chosen by the owner; add a row to `CHANNEL-LOG.md` (status: in production)
- [x] Create `narration/<video>/`, `public/<video>/`, `src/<video>/`; copy this checklist
- [x] Machine checked at each session start (`hostname`, cores): desktop, laptop or cloud (§10a)

## 2. Research and script (§4)
- [x] `research.md`: fact table from the main sources
- [x] Primary source read (the official final report); corrections recorded in `research.md`
- [x] `script.md`: hook, framing, chapters, syndrome chapter, two like-and-subscribe lines, end line; length at ~175–180 wpm
- [x] Sensitivity rules written in the script header, if people died (§12)
- [x] **Script approved**

## 3. Voiceover (§5)
- [x] `narration-full.txt`, `tts/part*.txt` and `tts/remind.txt` (numbers spelled as said)
- [x] Cost estimate given in credits and dollars (~0.5 credit per character)
- [x] Recorded (Davith, eleven_v4, one flow), downloaded, joined with 0.65 s gaps
- [x] Transcribed (desktop if available, through `timed.mjs`), numbers realigned, aligned to the script; differences checked
- [x] `voice.md`, spend log in `approvals.md`, `CHANNEL-LOG.md` updated
- [x] **Voiceover approved**

## 4. Storyboard (§6)
- [x] `shots.py` → `shots.json` → `storyboard.md` + `timeline.json`; shots 2–10 s, average 3–7 s
- [x] Title pause, reminder hold, any key pauses, 20 s end screen
- [x] On-screen numbers checked against `research.md`
- [x] Archival photos found (none: drawn only, approved with the storyboard) (§9): licenses checked, `photos/CREDITS.md`, no identifiable victims
- [x] **Storyboard approved**
- [x] In a cloud session: committed and pushed, `build-plan.md` written, owner asked to start a desktop session for the build (unless the desktop is off) (§10a)

## 5. Build (§7, §13)
- [x] Scaffold `src/<video>/` from the newest video (see `ASSETS.md`); register in `src/Root.tsx`
- [x] Each chapter: batch stills (`stills.mjs`) → fixes → render → flicker check → send → commit and push (all 8 chapters: stills checked and fixed per chapter; one preview render of the whole video instead of chapter renders)
- [x] Objects inside cutaways stay inside their walls; no shared planes in 3D
- [x] **Chapters approved** (or standing approval recorded) (owner's standing instruction to work autonomously; full video approved 2026-12-21)

## 6. Sound (§8)
- [x] SFX proposal (reuse first, `ASSETS.md`); no `stamp.mp3`; stamps in narration pauses (`sfx-plan.md`, sent 2026-12-20)
- [x] **SFX approved** before spending credits (owner: "Add all sounds", 2026-12-21; 3 new sounds, 24 credits)
- [x] Music leveled; voiceover leveled (`music-loudness.json`, `vo-level.json`)

## 7. Full render and QA (§10)
- [x] Full render (one job at a time), run through `scripts/timed.mjs`; fixes re-render only the changed frames or the audio (2026-12-21, desktop, 7.1 min, 52 fps)
- [x] flicker-check (hits only on cuts/beats), zfight-check, 4 s sweep sheets, photos and title cards spot-checked (preview render 2026-12-20: 22,225 frames; flicker hits only on cuts and beats, after fixing the shot 80 page flip; zfight high only in shot 35 from the fast push-in, surfaces clean; sweep sheets clean)
- [x] Loudness steps ≤ 1.5 dB at chapter changes; `finish-audio.sh` → about -14 LUFS, peak ≤ -1 dBFS (steps ≤ 0.4 dB; -14.1 LUFS, peak -1.6 dBFS)
- [x] **Full video approved** (2026-12-21)

## 8. Publish (§11)
- [x] Description (chapters named for viewers, no "Hook"/"End"; sources, photo credits, music credit), titles, tags (`youtube-description.md`, 2026-12-21)
- [x] Shorts cut (vertical), audio from the full video; **Shorts approved** (unless the owner said to skip review) (5 approved 2026-12-21)
- [x] Upload file rendered **after** the last approved change to `src/<video>` (compare with `git log -1`); one version per video (playbook rule 15)
- [x] Release files on the desktop: full MP4 (after `finish-audio.sh`), `description.txt` (title, description, tags), vertical Shorts (playbook §11). **No uploads: the owner releases by hand; YouTube gets the full video only, Shorts go to other platforms**
- [x] Owner told the files are ready (2026-12-21); once they've uploaded, record the YouTube ID in `CHANNEL-LOG.md`

## 9. Wrap-up (§15)
- [x] "Lessons from video N" in `PLAYBOOK-HISTORY.md`; each rule folded into its playbook topic
- [x] New reusable parts and sounds added to `ASSETS.md`
- [x] `timings.csv` compared with the speed table (§10a); table updated if a rate moved (full render 52 fps added)
- [ ] At release, +7 and +28 days: `PERFORMANCE.md` refreshed with one line on what we learned
