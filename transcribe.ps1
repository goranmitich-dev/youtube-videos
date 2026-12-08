# Windows version of transcribe.sh.
# Usage: .\transcribe.ps1 path\to\voiceover.wav [extra whisperx args]
# Writes <name>.json (with word_segments: word/start/end in seconds) next to the input.
$ErrorActionPreference = "Stop"
$in, $rest = $args
$env:NLTK_DATA = "$PSScriptRoot\.venv-whisperx\share\nltk_data"
& "$PSScriptRoot\.venv-whisperx\Scripts\whisperx.exe" $in --model small --language en --device cpu `
  --compute_type int8 --output_format json --output_dir (Split-Path $in) @rest
