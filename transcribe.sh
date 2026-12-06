#!/usr/bin/env bash
# Usage: ./transcribe.sh path/to/voiceover.wav [extra whisperx args]
# Writes <name>.json (with word_segments: word/start/end in seconds) next to the input.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
IN="$1"; shift
"$DIR/.venv-whisperx/bin/whisperx" "$IN" --model small --language en --device cpu \
  --compute_type int8 --output_format json --output_dir "$(dirname "$IN")" "$@"
