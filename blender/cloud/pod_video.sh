#!/usr/bin/env bash
# Render a whole scene-per-set video (blender/<video>/chNN.py with seq.py) at full size on a rented Linux GPU
# pod (RunPod or similar, NVIDIA card). Scenes are built on the pod's CPU in the background while the GPU renders,
# and each chapter is encoded to an mp4 as soon as its last frame is there.
#
# Copy to the pod, keeping the paths:  blender/  and  public/<video>/timeline.json, public/<video>/voiceover.captions.json
#
#   bash blender/cloud/pod_video.sh newglenn setup                         install Blender, ffmpeg and fonts; print GPU, RAM, disk
#   bash blender/cloud/pod_video.sh newglenn bench "ch07:pad_gone:300-305 ch02:table_hero:100-105"
#                                                                          build those scenes, render those frames, print s/frame
#   bash blender/cloud/pod_video.sh newglenn run "ch01 ch02 ch03"          the chapters (default: every chNN.py)
#
# Environment: SCALE (100; 25 for the previs, which then works in its own folder work/<video>-s25), SAMPLES (24),
# THRESHOLD (0.06), BUILDERS (by RAM, at most 4), RENDERERS (1; 2 shares the card between
# two Blender processes), CHUNK (300 frames per render job), KEEP_FRAMES=1 (keep the PNGs after the chapter is encoded),
# HARD_STOP_MIN (stop the pod itself after this many minutes, whatever happens; needs runpodctl and RUNPOD_POD_ID),
# SKIP="ch01:1310-1416 ..." (frames to leave out, e.g. a shot whose previs is not approved yet; that chapter is then
# not encoded until a later run renders them), ONLY_FILE (a text file of lines "ch01 120 245": render just these
# frame ranges, inclusive, and encode each one to work/<video>/seg/<ch>_<a>_<b>.mp4 instead of whole chapters; for a
# change that touches parts of many shots, spliced into the finished chapter clips at home).
#
# Writes, under work/<video>/:  <ch>/blend/<scene>.blend, <ch>/frames/f_0000.png ... (chapter-local numbers),
#   <ch>/log/, <ch>.mp4 and <ch>.done (frame count) when the chapter is complete, status.log (one line per event),
#   finished (when a run has gone through every chapter).
# Frames, scenes and chapters that exist are skipped, so a stopped run can simply be started again.
set -uo pipefail
VIDEO="${1:?video folder under blender/, e.g. newglenn}"
MODE="${2:?setup, bench or run}"
ARG="${3:-}"
SCALE="${SCALE:-100}"
SAMPLES="${SAMPLES:-24}"
THRESHOLD="${THRESHOLD:-0.06}"
RENDERERS="${RENDERERS:-1}"
CHUNK="${CHUNK:-300}"
BLENDER_VERSION="5.3.1"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"   # the blender/ folder
if [ "$SCALE" = 100 ]; then WORK="${WORK:-$ROOT/../work/$VIDEO}"; else WORK="${WORK:-$ROOT/../work/$VIDEO-s$SCALE}"; fi
B="/opt/blender-$BLENDER_VERSION-linux-x64/blender"
mkdir -p "$WORK"
STATUS="$WORK/status.log"
say() { echo "$(date +%H:%M:%S) $*" | tee -a "$STATUS"; }

setup() {
  if ! command -v ffmpeg >/dev/null || [ ! -f /usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf ]; then
    apt-get update -qq
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fonts-liberation xz-utils python3 \
      libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 libice6 libegl1 >/dev/null
  fi
  if [ ! -x "$B" ]; then
    curl -fsSL "https://download.blender.org/release/Blender${BLENDER_VERSION%.*}/blender-$BLENDER_VERSION-linux-x64.tar.xz" | tar -xJ -C /opt
  fi
  nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | tee "$WORK/gpu.txt"
  echo "cpus $(nproc)  ram $(free -g | awk '/^Mem:/{print $2}') GB  disk free $(df -BG --output=avail "$WORK" | tail -1 | tr -d ' ')"
}

MEM_GB="$(free -g | awk '/^Mem:/{print $2}')"
BUILDERS="${BUILDERS:-$(( (MEM_GB - 14) / 9 ))}"
[ "$BUILDERS" -lt 1 ] && BUILDERS=1
[ "$BUILDERS" -gt 4 ] && BUILDERS=4

plan() {   # plan <ch>: writes <ch>/plan.json and <ch>/total
  local ch="$1" d="$WORK/$1"
  mkdir -p "$d/frames" "$d/blend" "$d/log"
  "$B" -b --factory-startup -P "$ROOT/$VIDEO/$ch.py" -- --list 2>&1 | grep '^PLAN ' | sed 's/^PLAN //' > "$d/plan.json"
  [ -s "$d/plan.json" ] || { say "NO PLAN for $ch"; return 1; }
  python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["frames"])' "$d/plan.json" > "$d/total"
}

build_one() {   # build_one <ch> <scene>
  local ch="$1" s="$2" d="$WORK/$1" t
  [ -f "$d/blend/$s.ok" ] && return 0
  t=$(date +%s)
  "$B" -b --factory-startup -P "$ROOT/$VIDEO/$ch.py" -- "$d/blend" --scene "$s" > "$d/log/build_$s.log" 2>&1
  if grep -q '^SAVED ' "$d/log/build_$s.log"; then
    touch "$d/blend/$s.ok"; say "built $ch $s in $(( $(date +%s) - t )) s"
  else
    touch "$d/blend/$s.fail"; say "BUILD FAILED $ch $s: $(grep -E 'Error|Traceback' "$d/log/build_$s.log" | tail -2 | tr '\n' ' ')"
  fi
}

missing() {   # missing <ch> <a> <b>: how many frames of a..b are not rendered yet
  local d="$WORK/$1/frames" n=0 f
  for f in $(seq "$2" "$3"); do [ -f "$d/$(printf 'f_%04d.png' "$f")" ] || n=$((n + 1)); done
  echo "$n"
}

render_job() {   # render_job <ch> <scene> <a> <b>
  local ch="$1" s="$2" a="$3" b="$4" d="$WORK/$1" t n dt log
  [ -f "$WORK/$ch.done" ] && return 0
  [ "$(missing "$ch" "$a" "$b")" = 0 ] && return 0
  while [ ! -f "$d/blend/$s.ok" ] && [ ! -f "$d/blend/$s.fail" ]; do sleep 5; done
  [ -f "$d/blend/$s.fail" ] && { say "SKIPPED $ch $s $a-$b (its build failed)"; return 0; }
  t=$(date +%s); log="$d/log/render_${s}_$a.log"
  "$B" -b "$d/blend/$s.blend" -P "$ROOT/render.py" -- --out "$d/frames" --range "$a-$b" \
    --scale "$SCALE" --samples "$SAMPLES" --threshold "$THRESHOLD" --device GPU < /dev/null 2>&1 \
    | grep -E "^FRAME|^DONE|^BACKEND|^DEVICES|Error|Traceback|out of memory|Out of memory" > "$log" || true
  n=$(grep -c '^FRAME' "$log" || true); dt=$(( $(date +%s) - t ))
  say "rendered $ch $s $a-$b: $n frames in $dt s ($(grep '^DONE' "$log" | sed 's/.*= //;s/ at.*//'))"
  grep -E "Error|Traceback|ut of memory" "$log" | grep -v "HIPEW initialization failed" | head -3 | while read -r l; do say "  ! $l"; done
}

finish() {   # finish <ch>: encode the chapter when every frame is there
  local ch="$1" d="$WORK/$1" total have
  [ -f "$WORK/$ch.done" ] && return 0
  total="$(cat "$d/total")"; have=$(ls "$d/frames" | grep -c '^f_[0-9]*\.png$' || true)
  [ "$have" = "$total" ] || { say "NOT ENCODED $ch: $have of $total frames"; return 1; }
  ffmpeg -nostdin -v error -y -framerate 30 -start_number 0 -i "$d/frames/f_%04d.png" -frames:v "$total" \
    -c:v libx264 -crf 12 -preset medium -g 15 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709" "$WORK/$ch.part.mp4"
  have=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$WORK/$ch.part.mp4")
  [ "$have" = "$total" ] || { say "ENCODE WRONG $ch: $have of $total frames in the mp4"; return 1; }
  mv "$WORK/$ch.part.mp4" "$WORK/$ch.mp4"; echo "$total" > "$WORK/$ch.done"
  [ "${KEEP_FRAMES:-0}" = 1 ] || rm -rf "$d/frames" "$d/blend"
  say "ENCODED $ch.mp4 ($total frames, $(du -m "$WORK/$ch.mp4" | cut -f1) MB)"
}

export -f build_one render_job missing say finish
export WORK ROOT VIDEO B SCALE SAMPLES THRESHOLD STATUS

case "$MODE" in
setup)
  setup ;;

bench)
  setup >/dev/null
  for item in $ARG; do
    IFS=: read -r ch s r <<< "$item"
    [ -f "$WORK/$ch/plan.json" ] || plan "$ch"
    build_one "$ch" "$s"
    d="$WORK/$ch"; log="$d/log/bench_$s.log"
    "$B" -b "$d/blend/$s.blend" -P "$ROOT/render.py" -- --out "$d/frames" --range "$r" \
      --scale "$SCALE" --samples "$SAMPLES" --threshold "$THRESHOLD" --device GPU --overwrite < /dev/null 2>&1 \
      | grep -E "^FRAME|^DONE|^BACKEND|Error|Traceback|ut of memory" > "$log" || true
    say "BENCH $ch $s $r: $(grep '^FRAME' "$log" | awk '{printf "%s ", $3}') | $(grep '^DONE' "$log" | sed 's/^DONE //') | gpu mem $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"
    grep -E "Error|Traceback|ut of memory" "$log" | grep -v "HIPEW initialization failed" | head -3
  done ;;

run)
  setup
  CHS="${ARG:-$(cd "$ROOT/$VIDEO" && ls ch[0-9][0-9].py | sed 's/\.py$//' | tr '\n' ' ')}"
  if [ -n "${HARD_STOP_MIN:-}" ] && command -v runpodctl >/dev/null && [ -n "${RUNPOD_POD_ID:-}" ]; then
    ( sleep $(( HARD_STOP_MIN * 60 )); echo "$(date +%H:%M:%S) HARD STOP after $HARD_STOP_MIN min" >> "$STATUS"; runpodctl stop pod "$RUNPOD_POD_ID" ) &
    say "hard stop armed: $HARD_STOP_MIN min"
  fi
  rm -f "$WORK/finished" "$WORK/builds.txt" "$WORK/jobs.txt"; rm -rf "$WORK/claims"; mkdir -p "$WORK/claims"
  for ch in $CHS; do
    [ -f "$WORK/$ch.done" ] && continue
    plan "$ch" || continue
    rm -f "$WORK/$ch/blend/"*.fail
    python3 - "$WORK/$ch/plan.json" "$ch" "$CHUNK" "$WORK/builds.txt" "$WORK/jobs.txt" "${SKIP:-}" "${ONLY_FILE:-}" <<'EOF'
import json, sys
p = json.load(open(sys.argv[1])); ch, chunk = sys.argv[2], int(sys.argv[3])
skip = [tuple(int(x) for x in t.split(":")[1].split("-")) for t in sys.argv[6].split() if t.split(":")[0] == ch]
only = None
if sys.argv[7]:
    only = [(int(a), int(b)) for c, a, b in (l.split() for l in open(sys.argv[7]) if l.strip()) if c == ch]
with open(sys.argv[4], "a") as fb, open(sys.argv[5], "a") as fj:
    for s in p["scenes"]:
        runs = []                       # the scene's frames, less the skipped ones, as inclusive runs
        for a, b in s["ranges"]:
            for f in range(a, b + 1):
                if any(lo <= f <= hi for lo, hi in skip) or (only is not None and not any(lo <= f <= hi for lo, hi in only)):
                    continue
                if runs and runs[-1][1] == f - 1 and f - runs[-1][0] < chunk:
                    runs[-1][1] = f
                else:
                    runs.append([f, f])
        if runs:
            fb.write(f"{ch} {s['name']}\n")
        for a, b in runs:
            fj.write(f"{ch} {s['name']} {a} {b}\n")
EOF
  done
  say "run: chapters [$CHS] $(wc -l < "$WORK/jobs.txt") render jobs, $(wc -l < "$WORK/builds.txt") scenes, builders $BUILDERS, renderers $RENDERERS, scale $SCALE, samples $SAMPLES, threshold $THRESHOLD"
  T0=$(date +%s)
  xargs -P "$BUILDERS" -L 1 bash -c 'build_one "$@"' _ < "$WORK/builds.txt" &
  for k in $(seq 1 "$RENDERERS"); do
    (
      i=0
      while read -r ch s a b; do
        i=$((i + 1))
        mkdir "$WORK/claims/$i" 2>/dev/null || continue
        render_job "$ch" "$s" "$a" "$b"
      done < "$WORK/jobs.txt"
    ) &
    sleep 2
  done
  (   # encode each chapter as soon as its frames are all there
    [ -n "${ONLY_FILE:-}" ] && exit 0
    for ch in $CHS; do
      [ -f "$WORK/$ch.done" ] && continue
      [ -f "$WORK/$ch/total" ] || continue
      total="$(cat "$WORK/$ch/total")"
      while [ "$(ls "$WORK/$ch/frames" 2>/dev/null | grep -c '^f_[0-9]*\.png$')" != "$total" ] && [ ! -f "$WORK/renders.over" ]; do sleep 20; done
      sleep 8
      finish "$ch"
    done
  ) &
  ENC=$!
  wait $(jobs -p | grep -v "^$ENC$") 2>/dev/null
  touch "$WORK/renders.over"
  wait "$ENC"
  rm -f "$WORK/renders.over"
  if [ -n "${ONLY_FILE:-}" ]; then   # one clip per asked range
    mkdir -p "$WORK/seg"
    while read -r ch a b; do
      [ -n "$ch" ] || continue
      case " $CHS " in *" $ch "*) ;; *) continue ;; esac
      [ -f "$WORK/seg/${ch}_${a}_${b}.ok" ] && continue
      [ "$(missing "$ch" "$a" "$b")" = 0 ] || { say "SEGMENT MISSING FRAMES $ch $a-$b: $(missing "$ch" "$a" "$b")"; continue; }
      ffmpeg -nostdin -v error -y -framerate 30 -start_number "$a" -i "$WORK/$ch/frames/f_%04d.png" -frames:v $(( b - a + 1 )) \
        -c:v libx264 -crf 8 -preset medium -g 15 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
        -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709" "$WORK/seg/${ch}_${a}_${b}.mp4" && touch "$WORK/seg/${ch}_${a}_${b}.ok"
    done < "$ONLY_FILE"
    say "SEGMENTS: $(ls "$WORK/seg"/*.ok 2>/dev/null | wc -l) encoded, $(du -sm "$WORK/seg" | cut -f1) MB"
  fi
  say "FINISHED in $(( ($(date +%s) - T0) / 60 )) min: $(ls "$WORK"/*.done 2>/dev/null | wc -l) chapters encoded"
  touch "$WORK/finished" ;;

*)
  echo "unknown mode $MODE"; exit 2 ;;
esac
