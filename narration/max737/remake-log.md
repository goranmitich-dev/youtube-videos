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
| Chapter scripting: 18 parts, one Opus helper each, started together at 10:57 on the shared stills pod | 10:57 | | | |

## What went wrong

- **The app closed 15 minutes after the owner went to bed (02:01), and the pod kept running for 3 h 45 min with nothing to do.** The 4-hour timer in `scripts/runpod.ps1` is what limited the cost to $3.56. Nothing in the session can stop a pod once the session itself is gone, so the guard has to be on the pod: for an unattended night, start the stills pod with a short timer and renew it while work is going on (or give the pod a job that shuts it down when no render has arrived for 20 minutes).
- **Cause of the close:** the Windows event log shows the Microsoft Store installing an update to the Claude app at 02:02:59. There was no reboot (last boot 2026-12-26). The owner has since turned automatic Store updates off through the Windows policy (their words, by voice, 2027-01-01). For the next unattended night: check that setting at the start, and commit work before the owner leaves.

