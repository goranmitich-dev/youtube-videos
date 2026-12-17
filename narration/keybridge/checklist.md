# Checklist: Key Bridge (video 11)

Copied from `VIDEO-CHECKLIST.md`. Section numbers point to `VIDEO-PLAYBOOK.md`. Owner approvals are in **bold**: don't pass one without the owner's words in `approvals.md`.

## 1. Start
- [x] Topic chosen by the owner; add a row to `CHANNEL-LOG.md` (status: in production)
- [x] Create `narration/<video>/`, `public/<video>/`, `src/<video>/`; copy this checklist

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
- [x] Transcribed, numbers realigned, aligned to the script; differences checked
- [x] `voice.md`, spend log in `approvals.md`, `CHANNEL-LOG.md` updated
- [x] **Voiceover approved**

## 4. Storyboard (§6)
- [x] `shots.py` → `shots.json` → `storyboard.md` + `timeline.json`; shots 2–10 s, average 3–7 s
- [x] Title pause, reminder hold, any key pauses, 20 s end screen
- [x] On-screen numbers checked against `research.md`
- [x] Archival photos found (§9): licenses checked, `photos/CREDITS.md`, no identifiable victims (four public-domain photos: Navy, USCG ×2, USACE)
- [x] **Storyboard approved**

## 5. Build (§7, §13)
- [x] Scaffold `src/<video>/` from the newest video (see `ASSETS.md`); register in `src/Root.tsx`
- [x] Each chapter: stills → fixes → render → flicker check → send → commit and push (owner: build all, no per-chapter review; 159 shots in six groups, stills checked)
- [x] Objects inside cutaways stay inside their walls; no shared planes in 3D
- [x] **Chapters approved** (or standing approval recorded) (standing approval, approvals.md)

## 6. Sound (§8)
- [x] SFX proposal (reuse first, `ASSETS.md`); no `stamp.mp3`; stamps in narration pauses
- [x] **SFX approved** before spending credits (library sounds only, nothing spent; the two optional new sounds not made)
- [x] Music leveled; voiceover leveled (music gain curve from ebur128; voiceover leveled per segment)

## 7. Full render and QA (§10)
- [x] Full render (one job at a time) (desktop, 37 fps, 9.8 min)
- [x] flicker-check (hits only on cuts/beats), zfight-check, 4 s sweep sheets, photos and title cards spot-checked (flicker: all 100 hits on cuts or beats; zfight: only thin truss and railings in motion; bow outline fixed)
- [x] Loudness steps ≤ 1.5 dB at chapter changes; `finish-audio.sh` → about -14 LUFS, peak ≤ -1 dBFS (steps ≤ 0.8 dB; -14.2 LUFS, peak -1.8 dBFS)
- [x] **Full video approved** (2026-12-14: "Approved, go ahead with the description and upload")

## 8. Publish (§11)
- [x] Description (chapters, sources, photo credits, music credit), titles, tags (`youtube-description.md`; memorial line without names)
- [x] Shorts cut (vertical), audio from the full video (5 clips, within 0.5 dB); **Shorts approved** (owner: "Yes, upload them", 2026-12-14). Never sent to YouTube: owner's new rule (2026-12-17), YouTube gets full videos only. Files in `C:\Users\goran\Videos\Engineered to Fail\11 Key Bridge\shorts\`
- [x] Uploaded **private** via vidIQ; IDs in `youtube-upload.json` and `CHANNEL-LOG.md` (Kj7V6YCKoj0, 2026-12-14)
- [x] Owner told it's ready to schedule in YouTube Studio

## 9. Wrap-up (§15)
- [x] "Lessons from video 11" in `PLAYBOOK-HISTORY.md`; rules folded into the playbook
- [x] New reusable parts added to `ASSETS.md` (no new sounds: library only)
- [ ] At release, +7 and +28 days: `PERFORMANCE.md` refreshed with one line on what we learned
