# Video checklist

Copy to `narration/<video>/checklist.md` at the start and tick each box as it's done (`[x]`). Section numbers point to `VIDEO-PLAYBOOK.md`. Owner approvals are in **bold**: don't pass one without the owner's words in `approvals.md`.

## 1. Start
- [x] Topic chosen by the owner; add a row to `CHANNEL-LOG.md` (status: in production)
- [x] Create `narration/<video>/`, `public/<video>/`, `src/<video>/`; copy this checklist
- [x] Machine checked at each session start (`hostname`, cores): desktop, laptop or cloud (§10a)

## 2. Research and script (§4)
- [x] `research.md`: fact table from the main sources
- [ ] Primary source read (the official final report); corrections recorded in `research.md`
- [x] `script.md`: hook, framing, chapters, syndrome chapter, two like-and-subscribe lines, end line; length at ~175–180 wpm
- [ ] Sensitivity rules written in the script header, if people died (§12)
- [x] **Script approved** (2026-12-14)

## 3. Voiceover (§5)
- [x] `narration-full.txt`, `tts/part*.txt` and `tts/remind.txt` (numbers spelled as said)
- [x] Cost estimate given in credits and dollars (~0.5 credit per character)
- [x] Recorded (Davith, eleven_v4, one flow), downloaded, joined with 0.65 s gaps
- [x] Transcribed (desktop if available, through `timed.mjs`), numbers realigned, aligned to the script; differences checked
- [x] `voice.md`, spend log in `approvals.md`, `CHANNEL-LOG.md` updated
- [x] **Voiceover approved** (2026-12-14)

## 4. Storyboard (§6)
- [x] `shots.py` → `shots.json` → `storyboard.md` + `timeline.json`; shots 2–10 s, average 3–7 s
- [x] Title pause, reminder hold, any key pauses, 20 s end screen
- [x] On-screen numbers checked against `research.md`
- [ ] Archival photos found (§9): licenses checked, `photos/CREDITS.md`, no identifiable victims
- [x] **Storyboard approved** (standing approval, 2026-12-14)
- [ ] In a cloud session: committed and pushed, `build-plan.md` written, owner asked to start a desktop session for the build (unless the desktop is off) (§10a)

## 5. Build (§7, §13)
- [x] Scaffold `src/<video>/` from the newest video (see `ASSETS.md`); register in `src/Root.tsx`
- [x] Each chapter: batch stills (`stills.mjs`) → fixes → render → flicker check → send → commit and push
- [x] Objects inside cutaways stay inside their walls; no shared planes in 3D
- [x] **Chapters approved** (or standing approval recorded): standing approval; stills checked per chapter, fixes made

## 6. Sound (§8)
- [x] SFX proposal (reuse first, `ASSETS.md`); no `stamp.mp3`; stamps in narration pauses
- [x] **SFX approved** before spending credits: no spend (all 27 sounds reused), standing approval
- [x] Music leveled; voiceover leveled

## 7. Full render and QA (§10)
- [x] Full render (one job at a time), run through `scripts/timed.mjs`; fixes re-render only the changed frames or the audio
- [x] flicker-check (hits only on cuts/beats), zfight-check, 4 s sweep sheets, photos and title cards spot-checked
- [x] Loudness steps ≤ 1.5 dB at chapter changes; `finish-audio.sh` → about -14 LUFS, peak ≤ -1 dBFS (done: -14.2 LUFS, -1.6 dBFS; three steps of 1.8–2.1 dB kept, two at music-only pauses, one the narration's own level)
- [ ] **Full video approved**

## 8. Publish (§11)
- [x] Description (chapters, sources, photo credits, music credit), titles, tags
- [x] Shorts cut (vertical), audio from the full video (4 clips, within 1 dB); **Shorts approved** (unless the owner said to skip review)
- [x] Uploaded **private** via vidIQ; IDs in `youtube-upload.json` and `CHANNEL-LOG.md`
- [ ] Owner told it's ready to schedule in YouTube Studio

## 9. Wrap-up (§15)
- [ ] "Lessons from video N" in `PLAYBOOK-HISTORY.md`; each rule folded into its playbook topic
- [ ] New reusable parts and sounds added to `ASSETS.md`
- [ ] `timings.csv` compared with the speed table (§10a); table updated if a rate moved
- [ ] At release, +7 and +28 days: `PERFORMANCE.md` refreshed with one line on what we learned
