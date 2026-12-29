#!/usr/bin/env bash
# Render one chapter of a scene-per-set video (blender/<video>/chNN.py with seq.py) at full size on a rented
# Linux GPU pod (RunPod or similar, NVIDIA card).
#
# Copy to the pod, keeping the paths:  blender/  and  public/<video>/timeline.json, public/<video>/voiceover.captions.json
# Then:   bash blender/cloud/pod_chapter.sh newglenn ch04 [samples] [threshold] [first-last]
# The optional frame range (chapter-local, e.g. 379-1553) renders only those frames; without it, the whole chapter.
#
# Writes work/<video>/<ch>/frames/f_0000.png ... (chapter-local numbers), work/<video>/<ch>.mp4 (only when every
# frame of the chapter is there) and work/<video>/<ch>/render.log. Frames that exist are skipped, so a stopped
# run can be started again.
set -euo pipefail
VIDEO="${1:?video folder under blender/, e.g. newglenn}"
CH="${2:?chapter, e.g. ch04}"
SAMPLES="${3:-24}"
THRESHOLD="${4:-0.06}"
ONLY="${5:-}"
BLENDER_VERSION="5.3.1"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"   # the blender/ folder
WORK="$ROOT/../work/$VIDEO/$CH"
mkdir -p "$WORK/frames" "$WORK/blend" "$WORK/log"

if ! command -v ffmpeg >/dev/null || [ ! -f /usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf ]; then
  apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fonts-liberation xz-utils python3 \
    libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 libice6 libegl1 >/dev/null
fi
B="/opt/blender-$BLENDER_VERSION-linux-x64/blender"
if [ ! -x "$B" ]; then
  curl -fsSL "https://download.blender.org/release/Blender${BLENDER_VERSION%.*}/blender-$BLENDER_VERSION-linux-x64.tar.xz" | tar -xJ -C /opt
fi
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | tee "$WORK/gpu.txt"

SRC="$ROOT/$VIDEO/$CH.py"
"$B" -b --factory-startup -P "$SRC" -- --list 2>&1 | grep '^PLAN ' | sed 's/^PLAN //' > "$WORK/plan.json"
[ -s "$WORK/plan.json" ] || { echo "could not read the plan from $SRC"; exit 1; }
# lines of "scene first last" (inclusive), cut down to the optional range
JOBS="$(python3 - "$WORK/plan.json" "$ONLY" <<'EOF'
import json, sys
p = json.load(open(sys.argv[1]))
lo, hi = (int(x) for x in sys.argv[2].split("-")) if sys.argv[2] else (0, p["frames"] - 1)
for s in p["scenes"]:
    for a, b in s["ranges"]:
        a, b = max(a, lo), min(b, hi)
        if a <= b:
            print(s["name"], a, b)
EOF
)"
TOTAL="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["frames"])' "$WORK/plan.json")"
: > "$WORK/render.log"

T0=$(date +%s)
for s in $(echo "$JOBS" | cut -d' ' -f1 | sort -u); do
  "$B" -b --factory-startup -P "$SRC" -- "$WORK/blend" --scene "$s" > "$WORK/log/build_$s.log" 2>&1 || true
  grep -q '^SAVED ' "$WORK/log/build_$s.log" || { echo "BUILD FAILED: $s"; tail -20 "$WORK/log/build_$s.log"; exit 1; }
  echo "built $s" | tee -a "$WORK/render.log"
done
T1=$(date +%s)
echo "$JOBS" | while read -r s a b; do
  t=$(date +%s)
  "$B" -b "$WORK/blend/$s.blend" -P "$ROOT/render.py" -- --out "$WORK/frames" --range "$a-$b" \
    --samples "$SAMPLES" --threshold "$THRESHOLD" --device GPU < /dev/null 2>&1 \
    | grep -E "^FRAME|^DONE|^BACKEND|^DEVICES|Error|Traceback" > "$WORK/log/render_${s}_$a.log" || true
  n=$(grep -c '^FRAME' "$WORK/log/render_${s}_$a.log" || true)
  echo "SCENE $s $a-$b: $n frames in $(( $(date +%s) - t )) s" | tee -a "$WORK/render.log"
  grep -E "Error|Traceback" "$WORK/log/render_${s}_$a.log" | head -5 | tee -a "$WORK/render.log" || true
done
T2=$(date +%s)
HAVE=$(ls "$WORK/frames" | grep -c '^f_[0-9]*\.png$' || true)
if [ "$HAVE" = "$TOTAL" ]; then
  ffmpeg -nostdin -v error -y -framerate 30 -start_number 0 -i "$WORK/frames/f_%04d.png" -frames:v "$TOTAL" \
    -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -vf "scale=out_color_matrix=bt709" "$WORK/../$CH.mp4"
  echo "ENCODED $CH.mp4 ($TOTAL frames)" | tee -a "$WORK/render.log"
else
  echo "NOT ENCODED: $HAVE of $TOTAL frames are rendered" | tee -a "$WORK/render.log"
fi
T3=$(date +%s)
echo "TIMES build=$((T1-T0))s render=$((T2-T1))s encode=$((T3-T2))s" | tee -a "$WORK/render.log"
