# GPS Down: photoreal remake log

Started 2026-12-31 15:07 on the desktop (`Mitich_Home`), branch `claude/gpsdown-photoreal`. Clock times are the desktop's.

## Stages

| Stage | From | To | Minutes | Notes |
|---|---|---|---|---|
| Reading (playbook, the two remake logs, hand-over note, the video as it stands) | 15:07 | 15:12 | 5 | |
| Plan: sets, showpieces, pod estimate; posted in chat | 15:10 | 15:14 | 4 | Written file at 15:20 |
| Scaffolding (`blender/gpsdown/seq.py`, drivers, pod scripts, 225 reference frames) | 15:10 | 15:18 | 8 | Chapters scripted in parts this time: 22 part files, gray placeholder for a missing part |
| Remake compositions and cards (helper, Sonnet) | 15:14 | 15:19 | 5 | Card stills compared with the old video at four frames by me |
| Set builders (20 helpers: 18 Opus, 2 Sonnet), desktop only | 15:19 | 16:57 | 98 | Started before the plan's approval, as on Titan and Solar. First report 15:46, last (orbit stills) 16:55. Most builders were done building by 15:50 and spent the rest waiting: 3 GPU slots on the pod, 50 MB scene uploads over the home line, 8 desktop slots. Next time: build stills on the pod from the first minute |
| 3D storyboard, shot by shot (`storyboard-3d.md`) | 15:19 | 15:21 | 2 | |
| **Wait: gate 1 (plan, pod limit, NASA pictures, wording)** | 15:14 | 15:27 | 13 | Plan and $12 limit approved by the button; NASA pictures and wording not answered |
| Stills pod: start, setup, test | 15:27 | 15:41 | 14 | Start to SSH under a minute; setup 5.8 min (Solar: 47 s); the six test frames waited 5 min behind the set builders' stills, because `pod.env` was written before the test: next time test first through a private env file |
| Chapter scripts (22 part builders: 17 Opus, 5 Sonnet) | 15:43 | 17:43 | 120 | Started as soon as every set module existed as a file, 24 min after the set builders, without waiting for the sets to be finished | First report 16:54, last 17:43. Most of each builder's two hours was waiting for a Blender slot or a pod upload, not writing: next time more slots or stills built on the pod. Four fix rounds by me after the sheets (shots 82, 113, 114, 178/182/184), each 3 to 7 min. |
| **Wait: gate 2 (set stills)** | 16:58 | 17:02 | 4 | Approved by the button; chapter scripts went on meanwhile |
| Previs on the pod (quarter size, 8 samples) | 17:06 | 18:39 | 93 | Chapter 12 first as the end-to-end test: 1,271 frames in 2 min. Tag colors deepened at 17:43 after a swatch test, so the first four chapters were rendered twice. All twelve chapters in one queue run took about 50 min on one pod with three renderers (about 8.4 frames a second); waiting for the last parts took the rest |
| Full-size check: one frame per shot (186) on the pod, looked at on eight sheets; 360-frame speed test | 18:41 | 19:01 | 20 | All clean: no noise blocks, no black areas. One frame is plain white by design (the climb through cloud in shot 86). Mean 2.8 s a frame with scene load; 2.3 frames a second steady with three renderers, so about 3.3 pod-hours for the full run |
| Previs assembly (Remotion, half size), phone copy, frame and card checks, flicker check | 18:39 | 18:49 | 10 | 5.9 min render at 71 frames a second; 360p copy 27 MiB |
| **Wait: gate 3 (previs, and the go-ahead through release)** | 19:02 | 19:49 | 47 | "Approve through release". The pod was terminated at 19:01, so the wait cost no pod time; nothing else could run |
| Full size on four pods | 19:49 | 21:04 | 75 | Four pods up in under a minute (two needed a second try: no free machine), setup 3 min, run 19:54 to 20:51: 25,321 frames at about 2 frames a second per pod (1.0 to 1.6 s a frame per renderer). Pods ended 20:40, 20:42, 20:57 and 21:04, each terminated when its clips were in. Two repairs: 72 frames of chapter 10 lost to a graphics-card error and rendered again; chapter 8 rendered again (13 min) because the Day 7 title ran off the frame in shot 137 (my day bar size change of the afternoon, found only on the full-size clip). $3.61 |
| Clip checks while the pods ran | 20:24 | 21:05 | (inside the row above) | Frame counts of all twelve clips equal the plan; `clipcheck.sh final`: every jump on a shot cut in every chapter; 16 frames per chapter looked at |
| Assembly in Remotion (`GpsRemake`, full size) | 21:04 | 21:27 | 23 | 22.5 min at 18.8 frames a second with 12 threads: 25,321 frames, 14:04.05, 915 MiB |
| Checks on the full video | 21:27 | 21:33 | 6 | Sound leveled (-17.4 to -14.2 LUFS, peak -1.8 dBFS). Flicker check: 176 jumps, 174 on shot cuts, 2 inside the 2D cards 73 and 188 (as in the old video). Twelve card frames and sixteen frames across the video looked at. Previs compare: highest score 21.7, the top of the list looked at side by side. Shimmer check on 18 shots: no verdict (moving cameras and star fields score as shimmer) |
| Five Shorts | 21:29 | 21:35 | 6 | 5.7 min; lengths as planned (771, 1252, 548, 596, 674 frames), -14.0 LUFS; three frames of each looked at |
| Release files | 21:35 | 21:38 | 3 | Old 2D files confirmed identical to the copies under `out/` first; full video, description and five Shorts replaced in both `17 GPS Down` folders; 14 files compared byte for byte; 360p phone copy (26.9 MiB) and the Shorts sent to the owner |
| Logs, playbook, PR | 21:38 | 21:55 | 17 | |

**Total: 15:07 to 21:55, 6 h 48 min** (Titan 6 h 27 min, Solar 5 h 45 min). Waiting for the owner: 64 min over three gates, 47 of them idle (gate 3). Gates 4 and 5 were not stopped at (the owner's go-ahead through release). Pods: $6.78 of the $12 limit (stills, previs and check frames $3.17; full size $3.61). ElevenLabs: nothing.

## Waiting on the owner

| Gate | Asked | Answered | Minutes | Idle minutes |
|---|---|---|---|---|
| 1: plan and pod limit | 15:14 | 15:27 | 13 | 0 (sets, storyboard, chapter brief went on) |
| 2: set stills | 16:58 | 17:02 | 4 | 0 (chapter scripts went on) |
| 3: previs (and the go-ahead through release) | 19:02 | 19:49 | 47 | 47 (nothing could go on: the full render needs the approval; the pod was terminated at 19:01) |

## Pods

See the RunPod table in `approvals.md`.

## What to change for 737 MAX

1. **Build the set stills on the pod from the first minute.** Twenty set builders were done writing by about 15:50 and then waited an hour for three GPU slots, 50 MB scene uploads over the home line and eight desktop Blender slots. Start the stills pod with the set builders, let each builder run its own script on the pod (upload the script, not the built scene), and give the pod five or six render slots.
2. **Test the pod before its address file exists.** The six test frames waited five minutes behind the builders' stills because `pod.env` was written first. Test through a private file, then publish it.
3. **Decide the on-screen word system in the brief, with a swatch test under AgX, before any builder starts:** tag colors on black, on sky and on a bright desk; the day bar's size and when it shows; numbers that lead a line. Here the tag colors changed at 17:43 (four chapters rendered twice) and the ink color and the fix numbers changed after the previs.
4. **Chapters in parts worked; keep it.** 22 part files for 12 chapters let the long chapters finish with the short ones (first report 16:54, last 17:43; Solar's long chapters took 80 to 102 min each). Give each part its own plan file: two runs of the same chapter overwrote `chNN_plan.json`.
5. **Upload only the video's folder to the pod** (`podprevis.sh` now does; `FULL=1` for all of `blender/`).
6. **Use fonts the pod has.** The Windows handwriting font is missing there, so handwriting fell back to slanted print. Pick a font that ships with Blender or upload one that may be shared.
7. **Ask for the go-ahead through release in the same message as the previs,** not 13 minutes later. The previs went out at 18:49; the question came at 19:02 after the full-size check; the answer came at 19:49. Nothing could run in those 47 minutes.
8. **Look at the full-size frame of every animated title at its end state, not only at 60% of the shot.** The Day 7 title that ran off the frame grows late in its shot; the one-frame-per-shot pass missed it and so did the previs frames I sampled. `hud.check` should test a moved or scaled day bar against the frame edge on its last frame.
9. **A size default changed in a shared module needs a search for hand-copied values** (`0.040` in a chapter script that scaled the bar by hand).
10. **Keep the gate wait useful, then stop paying:** one full-size frame per shot and a rate test took 20 minutes of pod time, and the pod was terminated before the wait, not after.
