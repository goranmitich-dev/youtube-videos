# Windows version of transcribe.sh.
# Usage: .\transcribe.ps1 path\to\voiceover.wav [extra whisperx args]
# Writes <name>.json (with word_segments: word/start/end in seconds) next to the input.
# Runs whisperX through scripts\nosk-run.py: Windows Smart App Control blocks scikit-learn's DLLs,
# which whisperX imports but doesn't use for transcription.
$ErrorActionPreference = "Stop"
$in, $rest = $args
$env:NLTK_DATA = "$PSScriptRoot\.venv-whisperx\share\nltk_data"
& "$PSScriptRoot\.venv-whisperx\Scripts\python.exe" "$PSScriptRoot\scripts\nosk-run.py" whisperx $in `
  --model small --language en --device cpu `
  --compute_type int8 --output_format json --output_dir (Split-Path $in) @rest
