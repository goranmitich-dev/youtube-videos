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

## Waiting on the owner

| Gate | Asked | Answered | Minutes | Idle minutes |
|---|---|---|---|---|
| 1: plan and pod limit | 15:14 | 15:27 | 13 | 0 (sets, storyboard, chapter brief went on) |
| 2: set stills | 16:58 | 17:02 | 4 | 0 (chapter scripts went on) |
| 3: previs | 18:49 | | | |

## Pods

See the RunPod table in `approvals.md`.

## What to change for 737 MAX

(filled in at the end)
