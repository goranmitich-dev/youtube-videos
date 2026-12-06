# YouTube video workspace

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
