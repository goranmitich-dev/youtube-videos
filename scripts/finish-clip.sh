#!/usr/bin/env bash
# Finish a vertical social clip: fade the video's own sound over the last 0.4 s
# before the 2.5 s end card (the end card has its own music), then bring the
# audio to -14 LUFS with peaks limited (scripts/finish-audio.sh).
# Usage: scripts/finish-clip.sh out/social/raw/<Clip>.mp4 out/social/<Clip>.mp4
set -euo pipefail
IN="$1"; OUT="$2"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
X=$(awk "BEGIN{print $DUR - 2.5}")
ffmpeg -v error -y -i "$IN" -c:v copy \
  -af "volume='if(between(t,$X-0.4,$X),($X-t)/0.4,1)':eval=frame" \
  -c:a aac -b:a 256k "$OUT"
"$(dirname "$0")/finish-audio.sh" "$OUT"
