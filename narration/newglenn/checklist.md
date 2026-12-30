# Video checklist

Copy to `narration/<video>/checklist.md` at the start and tick each box as it's done (`[x]`). Section numbers point to `VIDEO-PLAYBOOK.md`. Owner approvals are in **bold**: don't pass one without the owner's words in `approvals.md`.

## 1. Start
- [x] Topic chosen by the owner; add a row to `CHANNEL-LOG.md` (status: in production)
- [ ] Create `narration/<video>/`, `public/<video>/`, `src/<video>/`; copy this checklist (`narration/newglenn/` done; the other two are made with their first files)
- [x] Machine checked at each session start (`hostname`, cores): desktop, laptop or cloud (§10a): 2026-12-28 desktop (`Mitich_Home`, 20 cores)

## 2. Research and script (§4)
- [x] `research.md`: fact table from the main sources
- [x] Primary source read (no official report exists: Blue Origin's own pages and its CEO's posts, read 2026-12-28); corrections recorded in `research.md`
- [x] `script.md`: hook, framing, chapters, syndrome chapter, two like-and-subscribe lines, the comment call to action (after the mid reminder and before the end card), end line; length at ~175–180 wpm
- [x] Sensitivity rules written in the script header, if people died (§12): nobody was hurt; the video's own rules are in the header
- [x] **Script approved** (2026-12-28: "Approve the script")

## 3. Voiceover (§5)
- [x] `narration-full.txt`, `tts/part*.txt` and `tts/remind.txt` (numbers spelled as said)
- [x] Cost estimate given in credits and dollars (~0.5 credit per character): about 5,400 stated; 5,620 spent
- [x] Recorded (Davith, eleven_v4, one flow), downloaded, joined with 0.65 s gaps (11:31)
- [x] Transcribed (desktop if available, through `timed.mjs`), numbers realigned, aligned to the script; differences checked (three words timed by hand, `caption-fixes.json`)
- [x] `voice.md`, spend log in `approvals.md`, `CHANNEL-LOG.md` updated
- [x] **Voiceover approved** (2026-12-28: "Approve the voiceover", after the three date patches)

## 4. Storyboard (§6)
- [x] `shots.py` → `shots.json` → `storyboard.md` + `timeline.json`; shots 2–10 s, average 3–7 s (156 shots + 81 beats, average 4.7 s, 12:25)
- [x] Title pause, reminder hold, any key pauses, 20 s end screen
- [x] On-screen numbers checked against `research.md`
- [x] Archival photos found (§9): none used; every picture is our own 3D render
- [x] Photoreal video (§7a): every shot's visual line names its set (PAD, ENGINE, DESK, TABLE)
- [x] **Storyboard approved** (2026-12-28: "Approve the storyboard", the reworked version with 33 showpiece shots)
- [x] In a cloud session: not applicable, this session is on the desktop

## 5. Build (§7, §13)
- [ ] Scaffold `src/<video>/` from the newest video (see `ASSETS.md`); register in `src/Root.tsx`
- [ ] Each chapter: batch stills (`stills.mjs`) → fixes → render → flicker check → send → commit and push
- [ ] Objects inside cutaways stay inside their walls; no shared planes in 3D
- [x] Photoreal video (§7a): each set built by script, stills sheet sent, **sets approved** (2026-12-28: engine, model table and desk, "Approve all three"; 2026-12-29: launch pad, "Approve the new pad")
- [x] Photoreal video: each chapter as a **previs video** (quarter size, on the desktop, with narration and captions) → sent → notes fixed in previs → **previs approved** (all ten chapters sent 2026-12-29; approved so far: chapter 4, 2026-12-29, since touched up; label fixes on chapters 5, 7 and 8 done; owner's notes of 2026-12-29 done: model-table set restyled bright ("Looks good"), all table shots redone, comment and like/subscribe cards added to chapters 5 and 10, nine chapters re-sent; **all ten approved 2026-12-29: "Approve all ten"**)
- [x] Photoreal video: full-size frames rendered on the pod only after the previs is approved; pod and price shown to the owner first; pod stopped and terminated after the download (2026-12-29: two RTX 4090 pods under the standing approval, $4.77; both stopped and terminated, Pods page empty)
- [x] **Chapters approved** (or standing approval recorded) (2026-12-29: previs of all ten approved, "Approve all ten"; the full-size chapters were reviewed as the full video)

## 6. Sound (§8)
- [x] SFX proposal (reuse first, `ASSETS.md`); no `stamp.mp3`; stamps in narration pauses (2026-12-29: 26 library sounds reused, seven new ones made)
- [x] **SFX approved** before spending credits (the seven new sounds, 56 credits, fall under the owner's standing approval of 2026-12-27 for sound effects under $1; logged in `approvals.md`)
- [x] Music leveled; voiceover leveled (2026-12-29: chapters within 1.5 dB of each other)

## 7. Full render and QA (§10)
- [x] Full render (one job at a time), run through `scripts/timed.mjs`; fixes re-render only the changed frames or the audio (2026-12-29: 15.1 min, 24.7 frames/s)
- [x] flicker-check (hits only on cuts/beats), zfight-check, 4 s sweep sheets, photos and title cards spot-checked (2026-12-29: 147 jumps, all planned; sweep sheets viewed; the shimmer check is not a clean pass: it cannot tell fast motion from shimmer, and the maps looked at show no fixed patch)
- [x] Loudness steps ≤ 1.5 dB at chapter changes; `finish-audio.sh` → about -14 LUFS, peak ≤ -1 dBFS (2026-12-29: largest step 1.5 dB; -14.2 LUFS, peak -1.9 dBFS)
- [x] **Full video approved** (2026-12-29: "Approve the video", on version 2 after the label and cross-out fixes)
- [x] Version 3 (five photo prints restored after the owner found them blank, 2026-12-29) approved by the owner ("Approve it")

## 8. Publish (§11)
- [x] Description (chapters named for viewers, no "Hook"/"End"; sources, photo credits, music credit), titles, tags (2026-12-29: `description.txt`; chapter times checked against the chapter frames; no photos used)
- [x] Shorts cut (vertical), audio from the full video; **Shorts approved** (unless the owner said to skip review) (2026-12-29: five; "Approve the Shorts")
- [x] Upload file rendered **after** the last approved change to `src/<video>` (compare with `git log -1`); one version per video (playbook rule 15) (2026-12-29: rendered 20:43; the later commit to `src/newglenn` is for the Shorts only, checked with three stills)
- [x] Release files on the desktop: full MP4 (after `finish-audio.sh`), `description.txt` (title, description, tags), vertical Shorts (playbook §11). **No uploads: the owner releases by hand; YouTube gets the full video only, Shorts go to other platforms** (2026-12-29: full video, description, five Shorts and `captions.txt` are in `18 New Glenn`, mirrored to Google Drive; 2026-12-30: version 4 replaced them and the folder is now `14 New Glenn`)
- [ ] Owner told the files are ready; once they've uploaded, record the YouTube ID in `CHANNEL-LOG.md` (2026-12-29: owner told; YouTube ID still to record)

## 9. Wrap-up (§15)
- [x] "Lessons from video N" in `PLAYBOOK-HISTORY.md`; each rule folded into its playbook topic (2026-12-29: §7a, §10, §10a, rule 7)
- [x] New reusable parts and sounds added to `ASSETS.md` (seven sounds, the four Blender sets, the pod scripts, the card and title components)
- [x] `timings.csv` compared with the speed table (§10a); table updated if a rate moved (Blender and full-render rows updated)
- [ ] At release, +7 and +28 days: `PERFORMANCE.md` refreshed with one line on what we learned
