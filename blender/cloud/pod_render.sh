#!/usr/bin/env bash
# Render a Blender shot on a rented Linux GPU pod (RunPod or similar, NVIDIA card).
# Copy the repo's blender/ folder to the pod, then:
#   bash blender/cloud/pod_render.sh titan_pilot 0-669 [samples] [threshold]
# Writes work/<shot>/frames/f_0000.png ..., work/<shot>/<shot>.mp4 and work/<shot>/render.log.
set -euo pipefail
SHOT="${1:?shot folder under blender/, e.g. titan_pilot}"
RANGE="${2:?frame range, e.g. 0-669}"
SAMPLES="${3:-24}"
THRESHOLD="${4:-0.06}"
BLENDER_VERSION="5.3.1"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"   # the blender/ folder
WORK="$ROOT/../work/$SHOT"
mkdir -p "$WORK"

if ! command -v ffmpeg >/dev/null || [ ! -f /usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf ]; then
  apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fonts-liberation xz-utils \
    libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 libice6 libegl1 >/dev/null
fi
B="/opt/blender-$BLENDER_VERSION-linux-x64/blender"
if [ ! -x "$B" ]; then
  curl -fsSL "https://download.blender.org/release/Blender${BLENDER_VERSION%.*}/blender-$BLENDER_VERSION-linux-x64.tar.xz" | tar -xJ -C /opt
fi
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | tee "$WORK/gpu.txt"

T0=$(date +%s)
"$B" -b --factory-startup -P "$ROOT/$SHOT/build.py" -- "$WORK/$SHOT.blend" 2>&1 | grep -E "SAVED|Error|Traceback" || true
T1=$(date +%s)
"$B" -b "$WORK/$SHOT.blend" -P "$ROOT/render.py" -- --out "$WORK/frames" --range "$RANGE" \
  --samples "$SAMPLES" --threshold "$THRESHOLD" --device GPU 2>&1 | grep -E "^FRAME|^DONE|^BACKEND|^DEVICES|Error|Traceback" | tee "$WORK/render.log"
T2=$(date +%s)
ffmpeg -nostdin -v error -y -framerate 30 -start_number "${RANGE%-*}" -i "$WORK/frames/f_%04d.png" \
  -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -vf "scale=out_color_matrix=bt709" "$WORK/$SHOT.mp4"
T3=$(date +%s)
echo "TIMES build=$((T1-T0))s render=$((T2-T1))s encode=$((T3-T2))s" | tee -a "$WORK/render.log"
