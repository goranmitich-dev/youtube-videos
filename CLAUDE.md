# YouTube video workspace

- **Starting or continuing a video? Read `VIDEO-PLAYBOOK.md` first** (start with its "Rules at a glance"). It records how the channel's videos are made, by topic, with the owner's preferences and the rules we've learned.
- Other channel notes: `VIDEO-CHECKLIST.md` (copy to `narration/<video>/checklist.md` and tick it off), `CHANNEL-LOG.md` (every video's status, YouTube IDs, credits; update at each milestone), `PERFORMANCE.md` (YouTube results and what we learn from them), `ASSETS.md` (reusable sounds, models, components), `PLAYBOOK-HISTORY.md` (lessons by video). When a video wraps, fold its lessons into the playbook's topics (playbook §15).

- Write scripts, narration, captions and on-screen text in **American English** (math, center, meter, color, harbor).

- Remotion project (v4) in this folder. Official Remotion skills live in `.agents/skills` (linked as `.claude/skills`); use them.
- Studio: `npm run dev` (port 3000). Render: `npx remotion render`.
- Voiceover transcription: `./transcribe.sh public/voiceover.wav` → `public/voiceover.json` with `word_segments` (word, start, end in seconds) for caption/animation timing. Add `--model medium` for better accuracy, `--initial_prompt "Remotion, ..."` to help with names.
- Captions: `node scripts/whisperx-to-captions.mjs public/voiceover.json` prints Remotion `Caption[]` JSON (page break after each sentence). Display with the Basic Captions element (`src/basic-captions.element.tsx`, don't edit it); see `src/CaptionTest.tsx` for an example.
- Script-accurate captions: `.venv-whisperx/bin/python scripts/align-script.py script.txt voiceover.json out.captions.json` uses the approved script's wording with whisperX timings and lists any differences.
- Storyboard: shot list in `narration/<video>/shots.json` (cues = sentence numbers S# or S#:word; `beat` = event inside a shot; `pause_after` = music-only gap). `python3 scripts/storyboard.py shots.json captions.json storyboard.md timeline.json` writes the timed storyboard and a frame-accurate timeline for Remotion.
- Remotion CLI commands that download (e.g. `npx remotion elements use ...`) need `NODE_USE_ENV_PROXY=1` in cloud sessions. Rendering uses the preinstalled headless Chrome (set in `remotion.config.ts`).
- whisperX lives in `.venv-whisperx` (Python 3.12, standard PyPI PyTorch, run on CPU). NLTK punkt_tab is in `.venv-whisperx/share/nltk_data`.
- ffmpeg is at /usr/bin/ffmpeg.
- On the owner's two Windows computers, the desktop (main) and the laptop, both set up with `setup-windows.ps1` (see `WINDOWS-SETUP.md`): use `.\transcribe.ps1` and `.venv-whisperx\Scripts\python.exe` in place of `./transcribe.sh` and `.venv-whisperx/bin/python`; run `.sh` scripts in Git Bash.
- On the desktop, Windows Smart App Control blocks scikit-learn's DLLs, which whisperX imports at load time. `transcribe.ps1` already runs whisperX through `scripts/nosk-run.py`; run other whisperX scripts the same way: `.venv-whisperx\Scripts\python.exe scripts/nosk-run.py scripts/realign-words.py ...`. Don't turn the Windows protection off.
- Rendering on the desktop (Core Ultra 7 265, 20 cores): use `--concurrency=12`; measured 36–41 frames/s on full and chapter renders (vs about 5–12 in the cloud).
- **Where steps run:** check the machine at session start (`hostname`: `Mitich_Home` is the desktop). CPU steps (whisperX, stills, renders, QA on renders) belong on the desktop; a cloud session pushes and hands off at the build. Run slow steps through `node scripts/timed.mjs <video> <step> -- <command>`, which logs machine and rate to `narration/<video>/timings.csv`. See playbook §10a.
- **Open task, laptop (owner's request, 2026-12-14):** the first time a session runs on the laptop (Windows, `hostname` not `Mitich_Home`), before anything else: `git pull`, `npm install`, then run the laptop benchmark in playbook §10a, put the numbers in §10a's table, delete this bullet, and commit and push.
- QA scripts: `python3 scripts/flicker-check.py out/<clip>.mp4 <first_frame>` (single-frame jumps; hits should be shot cuts only) and `python3 scripts/zfight-check.py out/<clip>.mp4 <start frames> --heat <dir>` (shimmer on flat 3D surfaces, which flicker-check misses) and `scripts/finish-audio.sh out/<video>-full.mp4` (loudness check; limits peaks to about -1 dBFS without re-encoding video).
