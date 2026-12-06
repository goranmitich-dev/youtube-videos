# YouTube video workspace

- Remotion project (v4) in this folder. Official Remotion skills live in `.agents/skills` (linked as `.claude/skills`); use them.
- Studio: `npm run dev` (port 3000). Render: `npx remotion render`.
- Voiceover transcription: `./transcribe.sh public/voiceover.wav` → `public/voiceover.json` with `word_segments` (word, start, end in seconds) for caption/animation timing. Add `--model medium` for better accuracy, `--initial_prompt "Remotion, ..."` to help with names.
- whisperX lives in `.venv-whisperx` (Python 3.12, standard PyPI PyTorch, run on CPU). NLTK punkt_tab is in `.venv-whisperx/share/nltk_data`.
- ffmpeg is at /usr/bin/ffmpeg.
