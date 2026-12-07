#!/usr/bin/env bash
# Bring a finished video's audio to about -14 LUFS (YouTube's playback level)
# with the true peak at or below -1 dBFS, without re-encoding the picture.
# Gain to the target, then a peak limiter at 4x oversampling (a limiter at
# 48 kHz lets intersample and AAC peaks through, up to +0.9 dBFS here).
# Usage: scripts/finish-audio.sh out/<video>-full.mp4
set -euo pipefail
IN="$1"
TARGET=-14
measure() {
  ffmpeg -nostats -i "$1" -vn -af ebur128=peak=true -f null - 2>&1 | grep -A15 "Summary:" | grep -E "I:|Peak:"
}
echo "Before:"; M=$(measure "$IN"); echo "$M"
I=$(echo "$M" | awk '/I:/{print $2}')
GAIN=$(awk "BEGIN{print $TARGET - ($I)}")
TMP="${IN%.mp4}.finished.mp4"
ffmpeg -v error -y -i "$IN" -map 0:v -map 0:a -c:v copy \
  -af "volume=${GAIN}dB,aresample=192000,alimiter=limit=0.79:attack=1:release=80:level=false,aresample=48000" \
  -c:a aac -b:a 256k -movflags +faststart "$TMP"
mv "$TMP" "$IN"
echo "After (gain ${GAIN} dB, limited):"; measure "$IN"
