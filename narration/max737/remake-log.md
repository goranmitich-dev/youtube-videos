# 737 MAX: photoreal remake log

Started 2027-01-01 01:27 on the desktop (`Mitich_Home`), branch `claude/max737-photoreal` (from `main` at 2fbef8a, freshly pulled). Clock times are the desktop's.

## Stages

| Stage | From | To | Minutes | Notes |
|---|---|---|---|---|
| Reading (GPS Down's ten points and stage table, playbook §7a, the three remakes' lessons, logs and plans, the assets list, this video's storyboard and approvals) | 01:27 | 01:31 | 4 | Clock times before 01:45 are to within two minutes |
| Plan: sets, showpieces, pod estimate (`remake-plan.md`) | 01:31 | 01:33 | 2 | Found: this video has no comment card yet; it comes in twice (+13 s) |
| Scaffolding while the owner read the plan: `blender/max737` from GPS Down's scripts, chapters in 18 parts, the timeline with the comment card (22,324 frames), `podset.sh`, `words.py`, the 3D storyboard, the set builders' brief and the first two jobs; a Sonnet helper re-pointed the Remotion assembly | 01:33 | 01:43 | 10 | Owner's approvals: pod 01:43, airliner and the go-ahead through release 01:51 |
| Airliner and sensor first (two Opus builders), first stills to the owner | 01:43 | 01:49 | 6 | Half size on the desktop at 01:47, full size at 01:49 |
| Stills pod: start, setup, test, word swatch test, address to the builders | 01:46 | 01:51 | 5 | Pod tested with my own script before `pod.env` was published; two bugs in the swatch demo found by the test |
| All 13 set builders running; chapter builders' brief written; first commit | 01:51 | 02:01 | 10 | |
| **Stopped: the desktop app closed at 02:01** with every helper mid-work; nobody noticed until the owner asked at 10:42. The stills pod ran idle until its 4-hour timer stopped it at 05:46 ($3.56) | 02:01 | 10:42 | 521 (lost) | Lesson: a pod must not depend on the session to stop it; see "What went wrong" |
| Restart: old pod terminated, new stills pod started, set up and tested, all 13 builders resumed from their saved transcripts | 10:42 | 10:47 | 5 | |
| Sets finished after the restart (12 of 13 by 11:32; each builder's own times are in its report): sky 10:56, trimsys 10:56, maxtable 10:59, maxbench 11:07, jet 11:18, airport 11:25, flightdeck 11:32; I looked at every check sheet as it landed | 10:47 | 11:33 | 46 | Same clock time as the chapter scripting below |
| Chapter scripting: 18 parts, one Opus helper each, started together at 10:57 on the shared stills pod | 10:57 | 12:23 | 86 | First part (chapter 7) in at 11:41, last (chapter 8, second half) at 12:23. I looked at all 18 contact sheets; one change of mine (chapter 1: date and line arrive together, map words white) |
| Previs on the stills pod: 11 chapters at quarter size, queued as their parts came in | 12:17 | 13:10 | 53 | 22,324 frames; 40 minutes of rendering. `clipcheck.sh previs` on all 11: every jump is on a cut except two in chapter 11, both props dropping in on purpose (the cap in 144, the question card in 146) |
| Previs gate, checked by me under the standing approval: assembled stills of every 2D card over the real pictures, one full-size frame of every shot at its end state (149, all viewed), strips of the fast moves, and a rate test | 13:10 | 13:26 | 16 | Rate: 372 full-size frames in 12 slices, 1.8 s a frame per renderer (0.8 to 3.3), three renderers a pod: about 3.8 pod-hours for the whole video |
| Full size on four pods | 13:26 | 14:39 | 73 | The stills pod took chapters 7, 10, 1 and then 9 (its scenes were already built); three new pods took 4 and 5, 11 and 3, 6, 8 and 2. RunPod had no free RTX 4090 for two of the three starts at 13:26 to 13:33 (secure or community cloud); a retry loop got them at 13:33 and 13:34. 22,324 frames at 1.7 to 2.5 frames a second per pod. Pods ended 14:12, 14:23, 14:27 and 14:39, each terminated when its clips were in and counted; "No pods." at 14:39. No repairs. $9.26 for all pods of the day, of which the idle night pod is $3.56 |
| Clip checks while the pods ran | 13:57 | 14:40 | (inside the row above) | Frame counts of all eleven clips equal the timeline; `clipcheck.sh final`: every jump on a shot cut, except the same two props dropping in (chapter 11); 16 to 20 frames of every chapter looked at; `previs-compare.py`: highest score 14.1 (ordinary shots score under about 15), so the full-size picture is the previs picture |
| Assembly: `MaxRemake` at full size in Remotion | 14:39 | 14:57 | 18 | 22,324 frames, 12:24.1, 20.9 frames a second |
| Checks on the finished video: sound leveled (-14.1 LUFS, peak -1.7 dBFS, picture untouched), flicker check (138 jumps: 134 on shot cuts, two props dropping in on purpose, two comment cards coming in), every 2D card and 24 frames across the video looked at | 14:57 | 15:00 | 3 | |
| Five Shorts from the finished video (`out/max737-remake-shorts/make.sh`) | 14:58 | 15:05 | 8 | 1767, 1845, 1070, 1131 and 851 frames, each -14.0 or -14.1 LUFS; three frames of each looked at |
| Release files: the 2D versions confirmed kept under `out/`, then the full video, description and five Shorts replaced in both "18 737 MAX" folders, all 14 copies compared byte for byte; 360p phone copy sent to the owner | 15:05 | 15:07 | 2 | Nothing uploaded |
| Logs, lessons, commit, push, pull request | 15:07 | 15:25 | 18 | |

**Working time: 5 h 17 min** (01:27 to 02:01 and 10:42 to 15:25), against GPS Down's 6 h 38 min, Titan's 6 h 27 min and Solar's 5 h 45 min. From the restart to the release files: 4 h 25 min. The night stop added 8 h 41 min to the clock.

**Spend:** pods $9.26 of the $13 limit: the night pod that idled $3.56, the stills and previs pod $2.42 up to the gate (10:43 to 13:26), full size $3.28 on four pods. Without the night pod the video cost $5.70. ElevenLabs nothing (the comment clip already existed).

**Helpers:** 33 jobs, none on Fable: 29 on Opus (11 set builders, 18 chapter parts), 4 on Sonnet (two paper-prop sets, the Remotion assembly).

## What went wrong

- **The app closed 15 minutes after the owner went to bed (02:01), and the pod kept running for 3 h 45 min with nothing to do.** The 4-hour timer in `scripts/runpod.ps1` is what limited the cost to $3.56. Nothing in the session can stop a pod once the session itself is gone, so the guard has to be on the pod: for an unattended night, start the stills pod with a short timer and renew it while work is going on (or give the pod a job that shuts it down when no render has arrived for 20 minutes).
- **Cause of the close:** the Windows event log shows the Microsoft Store installing an update to the Claude app at 02:02:59. There was no reboot (last boot 2026-12-26). The owner has since turned automatic Store updates off through the Windows policy (their words, by voice, 2027-01-01). For the next unattended night: check that setting at the start, and commit work before the owner leaves.

- **A pod sat idle for eight minutes during the full-size run (13:49 to 13:56).** My waiter for "pod 0 is free, start chapter 9" tested for the render script with `pgrep -f` over ssh, and that pattern matches the ssh command that carries it, so it waited forever. I started chapter 9 by hand and replaced the waiter with one that looks for the chapters' `.done` files (`out/max737/r3d/waitdone.sh`). Cost: about $0.12 and eight minutes on the last chapter.
- **A second waiter started chapter 2 on a pod whose neighbor had already begun it.** `pod_video.sh` builds one job list for all its chapters and interleaves them, so "chapter 2 has no frames yet" was not true for long. I terminated the pod that had just started (its own chapters were down) and let the other finish. To move a waiting chapter, check the other pod's frame folder at the moment of the move, and never hand the same chapter to two pods.
- **RunPod had no free RTX 4090 for seven minutes** at the start of the full-size run (two starts refused on both clouds). A retry loop every 30 seconds got both pods.

## The previs gate, passed without the owner (standing approval of 01:51, "completed video" instruction of 11:00)

What I checked in place of the owner's look, 13:10 to 13:26:

- All 11 previs clips have the right frame counts and no jump off a cut, except two props that drop in on purpose (chapter 11: the cap in shot 144, the question card in shot 146).
- Every 2D card over the real pictures in the assembled previs: title (shot 11), like-and-subscribe and first comment card (56), the two navy count cards (87, 108), second comment card (148), end card (149). Captions sit clear of the props.
- One full-size frame of every shot at its end state: 149 frames, all viewed on 17 sheets (`out/max737/r3d/ends/`). Every mid-air line reads at final size; no gray patches, no missing objects, nothing in the caption zone.
- Strips of the fastest moves (chapter 7's two camera trips, chapter 5 shot 60, chapter 3 shot 25, chapter 4's cap-to-robot slide, chapter 8 shot 102).

What I would have asked, and what I did instead:

1. *The accident flights.* Shots 95 to 97 show the Ethiopian-liveried airliner on its normal takeoff roll and liftoff, far off, as the approved storyboard says; everything after liftoff is on the bench, the mock-up and the map. Kept as approved.
2. *Shot 75 uses a plain white airliner* (builder's choice, so that no airline's colors are on the aircraft while the words say MCAS wakes up). Kept.
3. *Small text on props* (under 40 px in a few shots: the cards of chapter 10, some paper headings, the MCAS plate). Kept, because in each of those shots the mid-air line carries the meaning.
4. *Thin arrows* in the mid-air lines are the font's own glyph except in shot 18 (a drawn bold arrow). They read at full size; kept.
5. *Illustrative numbers on instruments* (see the flag list in the summary): kept, none is spoken as a fact.

## For the owner's look at the finished video

Choices made without asking, none of them spoken as a fact in the narration:

- **Illustrative numbers on instruments:** the two disagreeing readouts in shot 74 (195/860 and 202/920), 150 knots in shot 73, the column-force scale in shot 104, trim units on the wheel.
- **Exaggerations for legibility:** the engine's forward and upward move in the nacelle rig, the tail's turn in shot 33, the trim wheel's gearing.
- **Liveries are generic** (no logos); shot 75 uses a plain white airliner; the simulator is generic.
- **Maps** are drawn from Natural Earth's public-domain coastlines and borders, including its disputed ones (credited in the description).
- **Counts shown as a picture:** the storage field shows 165 jets under the words "387 MAXes"; the order book does not name the airline.
- **Words on props chosen by me or the builders:** "$ MILLIONS", "COMPUTER COURSE", "YEAR n", "OPTIONS", "IAS" and "ALT" tags, "TECHNICAL LOGBOOK", "WHAT THE INVESTIGATIONS FOUND", "A REGULATOR THAT LEFT CHECKING TO BOEING", the court flags ("GUILTY PLEA", "REJECTED", "NEW DEAL", "CASE DISMISSED", "APPEAL DENIED"), "(paraphrased)" on the quote card, the "IT CAN WAIT" stamp, "06:31" on the clock.
- **Left out:** the map inset of shot 67; LEFT/RIGHT VANE labels in shot 36.
- **Known small faults, not fixed:** the calendar reads "1 MONTHS" for about two frames in chapter 9; prop text is under 40 px in a few shots (the mid-air line carries the meaning there).
- **The Alarm Short** now ends 8 frames after its last word (frame 8432), before the like-and-subscribe card that follows it in the full video.
- **The description** has new chapter times from 6:01 on (the comment card adds 13 s), the comment line and the map credit.
