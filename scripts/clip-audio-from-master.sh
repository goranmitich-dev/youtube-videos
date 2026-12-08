#!/usr/bin/env bash
# Give a vertical clip the sound of the finished full video (voice, music,
# effects as published), cut to the clip's frames, faded over 0.4 s into the
# end card, which keeps its own music. Then level it (finish-audio.sh).
# Usage: scripts/clip-audio-from-master.sh <raw clip.mp4> <master full.mp4> <startFrame> <endFrame> <out.mp4>
set -euo pipefail
RAW="$1"; MASTER="$2"; S="$3"; E="$4"; OUT="$5"
A=$(awk "BEGIN{print $S/30}"); L=$(awk "BEGIN{print ($E-$S)/30}"); F=$(awk "BEGIN{print $L-0.4}")
ffmpeg -v error -y -i "$RAW" -ss "$A" -t "$L" -i "$MASTER" -filter_complex \
 "[1:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st=$F:d=0.4[m];[0:a]atrim=start=$L,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[c];[m][c]concat=n=2:v=0:a=1[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -movflags +faststart "$OUT"
"$(dirname "$0")/finish-audio.sh" "$OUT"
