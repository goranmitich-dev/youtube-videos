#!/usr/bin/env bash
# Measure a finished video's loudness and, if the true peak is above -1 dBFS,
# limit the peaks and rebuild the audio track without re-encoding the picture.
# Usage: scripts/finish-audio.sh out/<video>-full.mp4
# Target: about -14 LUFS integrated (YouTube's playback level), peak <= -1 dBFS.
set -euo pipefail
IN="$1"
measure() {
  ffmpeg -nostats -i "$1" -vn -af ebur128=peak=true -f null - 2>&1 | grep -A15 "Summary:" | grep -E "I:|Peak:"
}
echo "Before:"; measure "$IN"
PEAK=$(ffmpeg -nostats -i "$IN" -vn -af ebur128=peak=true -f null - 2>&1 | grep -A15 "Summary:" | awk '/Peak:/{print $2}')
if awk "BEGIN{exit !($PEAK > -1.0)}"; then
  TMP="${IN%.mp4}.limited.mp4"
  ffmpeg -v error -y -i "$IN" -map 0:v -map 0:a -c:v copy \
    -af "alimiter=limit=0.8:attack=2:release=60:level=false,aresample=48000" \
    -c:a aac -b:a 192k -movflags +faststart "$TMP"
  mv "$TMP" "$IN"
  echo "After limiting:"; measure "$IN"
else
  echo "Peak is fine; nothing changed."
fi
