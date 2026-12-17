# Video checklist

Copy to `narration/<video>/checklist.md` at the start and tick each box as it's done (`[x]`). Section numbers point to `VIDEO-PLAYBOOK.md`. Owner approvals are in **bold**: don't pass one without the owner's words in `approvals.md`.

## 1. Start
- [x] Topic chosen by the owner; add a row to `CHANNEL-LOG.md` (status: in production)
- [x] Create `narration/<video>/`, `public/<video>/`, `src/<video>/`; copy this checklist
- [x] Machine checked at each session start (`hostname`, cores): desktop, laptop or cloud (§10a)

## 2. Research and script (§4)
- [x] `research.md`: fact table from the main sources
- [x] Primary source read: not applicable (a scenario built on several sources, no single official report); sources checked in `research.md`
- [x] `script.md`: hook, framing, chapters, syndrome chapter, two like-and-subscribe lines, end line; length at ~175–180 wpm
- [x] Sensitivity rules: not applicable (no deaths; the blackout is fictional and labeled a scenario)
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
- [x] Archival photos: none used (original diagrams and 3D only)
- [x] **Storyboard approved** (standing approval, 2026-12-14)
- [x] Cloud hand-off: not needed (built on the desktop)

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
- [x] **Full video approved** (owner, 2026-12-16: "upload the full video")

## 8. Publish (§11)
- [x] Description (chapters, sources, photo credits, music credit), titles, tags
- [x] Shorts cut (vertical), audio from the full video (4 clips, within 1 dB); **Shorts approved** (unless the owner said to skip review)
- [x] Uploaded **private** via vidIQ; IDs in `youtube-upload.json` and `CHANNEL-LOG.md`
- [x] Release files on the desktop (2026-12-17): `C:\Users\goran\Videos\Engineered to Fail\12 AI Race\` (full video, description, 4 Shorts with captions); owner releases by hand. The 4 Shorts uploaded to YouTube on 2026-12-16 stay private (YouTube gets full videos only)

## 9. Wrap-up (§15)
- [x] "Lessons from video 12" in `PLAYBOOK-HISTORY.md`; rules folded into the playbook (rules 14 and 15, §11)
- [x] New reusable parts added to `ASSETS.md` (no new sounds)
- [x] `timings.csv` compared with the speed table (§10a); table updated (heavy 3D render 26 fps; transcription 2.5× realtime)
- [ ] At release, +7 and +28 days: `PERFORMANCE.md` refreshed with one line on what we learned
