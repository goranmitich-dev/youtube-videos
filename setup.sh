#!/bin/bash
# YouTube video workspace: Remotion + its skills, whisperX (Python 3.12), ffmpeg.
# Idempotent. Installs into the youtube-videos checkout if present, else the starting folder.
set -u
W="$PWD"
[ -d "$W/youtube-videos" ] && W="$W/youtube-videos"
export PATH="$PATH:/root/.local/bin"
command -v ffmpeg >/dev/null || apt-get install -y -q ffmpeg || echo "ffmpeg install failed"
if [ ! -f "$W/package.json" ]; then
  npx --yes create-video@latest --yes --blank --skills "$W" || echo "Remotion scaffold failed"
elif [ ! -d "$W/node_modules" ]; then
  (cd "$W" && npm ci --no-audit --no-fund) || echo "npm install failed"
fi
if [ ! -x "$W/.venv-whisperx/bin/whisperx" ]; then
  uv venv --python /usr/bin/python3.12 "$W/.venv-whisperx" \
    && VIRTUAL_ENV="$W/.venv-whisperx" uv pip install -q whisperx==3.8.6 \
    || echo "whisperX install failed"
fi
D="$W/.venv-whisperx/share/nltk_data/tokenizers"
if [ -d "$W/.venv-whisperx" ] && [ ! -d "$D/punkt_tab" ]; then
  mkdir -p "$D" && curl -fsSL -o "$D/p.zip" \
    https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt_tab.zip \
    && (cd "$D" && unzip -q -o p.zip && rm p.zip) || echo "NLTK data download failed"
fi
grep -qs venv-whisperx "$W/.gitignore" || echo ".venv-whisperx/" >> "$W/.gitignore"
cat > "$W/transcribe.sh" <<'EOF'
#!/usr/bin/env bash
# Usage: ./transcribe.sh path/to/voiceover.wav [extra whisperx args]
# Writes <name>.json (with word_segments: word/start/end in seconds) next to the input.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
IN="$1"; shift
"$DIR/.venv-whisperx/bin/whisperx" "$IN" --model small --language en --device cpu \
  --compute_type int8 --output_format json --output_dir "$(dirname "$IN")" "$@"
EOF
chmod +x "$W/transcribe.sh"
[ -f "$W/CLAUDE.md" ] || cat > "$W/CLAUDE.md" <<'EOF'
# YouTube video workspace

- Remotion project (v4) in this folder. Official Remotion skills live in `.agents/skills` (linked as `.claude/skills`); use them.
- Studio: `npm run dev` (port 3000). Render: `npx remotion render`.
- Voiceover transcription: `./transcribe.sh public/voiceover.wav` -> `public/voiceover.json` with `word_segments` (word, start, end in seconds).
  Add `--model medium` for better accuracy, `--initial_prompt "Remotion, ..."` to help with names.
- whisperX lives in `.venv-whisperx` (Python 3.12, standard PyPI PyTorch, run on CPU). NLTK punkt_tab is in `.venv-whisperx/share/nltk_data`.
- Environment setup is `setup.sh` (also saved as the cloud environment's setup script).
- ffmpeg is at /usr/bin/ffmpeg.
EOF
exit 0
