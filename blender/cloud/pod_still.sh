#!/usr/bin/env bash
# Pod side of "stills on the GPU": render a few frames of one built .blend that the desktop uploaded.
#
#   bash blender/cloud/pod_still.sh <file.blend> <outdir> <frames a,b,c> [scale 50] [samples 16]
#
# At most GPU_SLOTS (default 3) of these render at once (several helpers share the pod); the rest wait.
# Needs `pod_video.sh <video> setup` to have run once (Blender, fonts). Prints render.py's DONE line.
set -u
BLEND="${1:?blend}" OUT="${2:?outdir}" FRAMES="${3:?frames}" SCALE="${4:-50}" SAMPLES="${5:-16}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
B="/opt/blender-5.3.1-linux-x64/blender"
mkdir -p "$OUT" /tmp/gpuslots
got=""
while [ -z "$got" ]; do
  for i in $(seq 1 "${GPU_SLOTS:-3}"); do
    exec 9>"/tmp/gpuslots/$i"
    if flock -n 9; then got="$i"; break; fi
    exec 9>&-
  done
  [ -z "$got" ] && sleep 1
done
"$B" -b "$BLEND" -P "$ROOT/cloud/fontfix.py" -P "$ROOT/render.py" -- --out "$OUT" --frames "$FRAMES" \
  --scale "$SCALE" --samples "$SAMPLES" --threshold 0.05 --device GPU --overwrite < /dev/null 2>&1 \
  | grep -E '^(DONE|FONTFIX no|Error|Traceback)|ut of memory'
