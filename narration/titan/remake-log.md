# Titan photoreal remake: wall-clock log

Clock times are the desktop's (`Mitich_Home`), 2026-12-30 unless a date is given. Slow commands are also in `timings.csv`.

| Stage | Start | End | Minutes | Notes |
|---|---|---|---|---|
| Planning (reading the brief, playbook, New Glenn record, Titan script and storyboard; set-and-shot plan) | 14:02 | 14:06 | | Plan sent to the owner at 14:06 |
| Waiting for the owner: plan (gate 1) | 14:06 | 14:30 | 24 | Work that every version of the plan needs goes on meanwhile |
| Scaffolding (Titan scene helpers `seq.py`, `previs.sh`, `slot.sh`; Remotion assembly `Remake.tsx` and remake Shorts; `storyboard-3d.md`; draft PR 11) | 14:06 | 14:19 | 13 | Done while waiting; tested in Blender and type-checked |
| Sets, first start (four helpers: lab, sea, table, desk) | 14:08 | 14:18 | 10 | Stopped at the owner's request (helpers were on Fable); kept: a first draft of `sub.py` |
| Sets, restart on cheaper models (lab and sea on Opus, table and desk props on Sonnet) | 14:19 | 15:16 | 57 | Four helpers in parallel: lab 14:19–15:03 (44 min), table 14:19–15:08 (49), sea 14:19–15:15 (56), desk papers 14:19–15:16 (57). Stills on the desktop CPU until 14:47 (8–21 s a half-size frame, three Blender slots shared), then on the pod (1–3 s full size) |
| Checking the sets, sheets sent (gate 2) | 15:03 | 15:16 | 13 | Overlaps the last helpers |
| Waiting for the owner: sets (gate 2) | 15:16 | 15:22 | 6 | Shot scripting runs meanwhile |
| Shot scripting: chapters 3, 5, 6, 8, 11, 12 (helpers; 3, 5, 8, 11 on Opus, 6 and 12 on Sonnet) | 15:17 | 15:53 | 36 | Per helper, start to report: ch11 15:17–15:45 (28 min), ch06 15:17–15:46 (29), ch12 15:17–15:48 (31), ch03 15:17–15:50 (33), ch08 15:17–15:51 (34), ch05 15:17–15:53 (36). All six done 15:53 |
| Shot scripting: chapters 1, 2, 4, 7, 9, 10, 13 (helpers; 13 on Sonnet, the rest on Opus), started when the sea set was in | 15:19 | 15:56 | 37 | Showpiece chapters: 1, 2, 3, 4, 5, 7, 8, 9, 11. Per helper: ch13 15:19–15:24 (5 min, plus 11 for a text fix), ch10 15:19–15:40 (21), ch01 15:19–15:48 (29), ch07 15:19–15:50 (31), ch09 15:19–15:50 (31), ch02 15:19–15:54 (35), ch04 15:19–15:56 (37). All 13 chapters scripted by 15:56: 39 minutes of wall clock for 152 shots with 13 helpers in parallel |
| Stills pod: tooling (`podrender.sh`, `pod_still.sh`, `fontfix.py`, stills branch in `previs.sh`), start, setup, test | 14:35 | 14:47 | 12 | Pod start 14:43 (second try; first try no capacity), setup 40 s, upload 10 s; half-size still about 1 s, full-size about 2 s on the pod (desktop CPU: about 30–60 s and 3–5 min) |
| Previs queue on the pod (`podprevis.sh`, `pod_queue.sh`, `clipcheck.sh`): chapters render at quarter size as their scripts pass the stills check | 15:25 | 16:25 | 60 | All 13 chapters (21,510 frames) rendered on the second pod 15:48–16:25 (37 min, chapter 10 twice), one chapter at a time with three render jobs sharing the card; about 2–3 min a chapter. Clip check: every jump is on a cut except one designed pop (chapter 6, frame 248). | Chapter 13 (1,127 frames): 3 min on the pod, 0.3–0.5 s a frame with three render jobs sharing the card |
| Faulty pod found and replaced | 15:41 | 15:50 | 9 | Helpers reported failed jobs ("Illegal address in CUDA queue") and stills with noise blocks or black areas that the job called DONE; chapter 10 lost frames three tries in a row. Second pod started 15:47 (first try), set up and tested by 15:50, first pod terminated 15:50. Lesson: test a new pod with a few hundred frames and look at them before trusting it |
| Titanic rebuilt as a detailed wreck (one helper on Opus; `titanic_bow.py`, used by the sea floor and the column miniature) | 15:23 | 15:58 | 35 | About 130,000 faces for the large wreck, 30,000 for the miniature; stills sent to the owner 15:59 |
| Checking chapter sheets, committing, queuing previs | 15:24 | 15:59 | | One contact sheet per chapter looked at as each helper reported; one fix sent back (chapter 13 text sizes) |
| Previs assembly in Remotion (`TitanRemakePrevis`, half size) and the copy for sending | 16:26 | 16:32 | 6 | Render 4.3 min on the desktop (12 threads), two-pass 480p copy 1 min |
| Waiting for the owner: previs (gate 3) | 16:32 | | | |
