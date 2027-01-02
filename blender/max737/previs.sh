#!/usr/bin/env bash
# 737 MAX (video 14, photoreal remake): build, render and encode one chapter's previs clip.
#
#   bash blender/max737/previs.sh ch04                 build every scene, render every frame not yet there, encode
#   bash blender/max737/previs.sh ch04 --shot 36       render shot 36 again (rebuilds its scene, deletes its frames first)
#   bash blender/max737/previs.sh ch04 --shot 34-39    the same for a run of shots
#   bash blender/max737/previs.sh ch04 --scene eng_glass   rebuild one scene and render all its shots again
#   bash blender/max737/previs.sh ch04 --stills        half-size stills at each shot's key frames (start, middle, end, beats)
#   bash blender/max737/previs.sh ch04 --stills --shot 36      ... of one shot (or --scene, or --frames 829,915)
#   bash blender/max737/previs.sh ch04 --encode        only encode the frames that are there
#   bash blender/max737/previs.sh ch04 --list          print the plan (scenes, frame ranges, shots)
# Stills size and quality: STILL_SCALE (50) and STILL_SAMPLES (16), e.g. STILL_SCALE=25 STILL_SAMPLES=8 for fast drafts.
# Options: --no-build (use the .blend files as they are), --jobs N (Blender processes at the same time, default 4).
#
# The chapter file blender/max737/<ch>.py names the scenes (see seq.py). Results, under out/max737/r3d/previs/:
#   <ch>_blend/<scene>.blend   the built scenes          <ch>/f_0000.png ...   frames, chapter-local numbers
#   <ch>.mp4                   the clip (H.264, yuv420p, 30 fps, no audio)       <ch>_stills/f_NNNN.png   the stills
#   <ch>_log/                  build and render logs     <ch>_plan.json         the plan
# Rendering skips frames that exist, so an interrupted run can simply be started again.
# Timed run:  node scripts/timed.mjs max737 previs-ch04 --units=3044 --unit=frames -- "C:\Program Files\Git\bin\bash.exe" blender/max737/previs.sh ch04
set -u
cd "$(dirname "$0")/../.."
CH="${1:?usage: previs.sh <chapter, e.g. ch04> [--shot N[-M]] [--scene NAME] [--stills] [--encode] [--list] [--no-build] [--jobs N] [--frames a,b,c]}"
shift
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
TH="${THREADS:-0}"   # CPU threads per Blender process (0 = all); set THREADS=5 when several sessions render at once
[ -x "$BLENDER" ] || BLENDER="$(command -v blender)"
SHOT="" SCENE="" MODE="render" BUILD=1 JOBS=4 FRAMES=""
while [ $# -gt 0 ]; do
  case "$1" in
    --shot) SHOT="$2"; shift ;;
    --scene) SCENE="$2"; shift ;;
    --frames) FRAMES="$2"; shift ;;
    --jobs) JOBS="$2"; shift ;;
    --stills) MODE="stills" ;;
    --encode) MODE="encode" ;;
    --list) MODE="list" ;;
    --no-build) BUILD=0 ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
  shift
done
SRC="blender/max737/$CH.py"
OUT="out/max737/r3d/previs"
FR="$OUT/$CH" BL="$OUT/${CH}_blend" LOG="$OUT/${CH}_log" ST="$OUT/${CH}_stills" PLAN="$OUT/${CH}_plan.json"
mkdir -p "$FR" "$BL" "$LOG"

"$BLENDER" -b --factory-startup -P "$SRC" -- --list 2>&1 | grep '^PLAN ' | sed 's/^PLAN //' > "$PLAN"
[ -s "$PLAN" ] || { echo "could not read the plan from $SRC"; "$BLENDER" -b --factory-startup -P "$SRC" -- --list 2>&1 | tail -20; exit 1; }
if [ "$MODE" = list ]; then
  node -e 'const p=JSON.parse(require("fs").readFileSync(process.argv[1],"utf8"));console.log(p.chapter,p.title,p.frames+" frames, shots start at",p.cuts.join(" "));for(const s of p.scenes)console.log(" ",s.name.padEnd(14),"shots",s.shots.join(","),"  frames",s.ranges.map(r=>r.join("-")).join(" "));for(const s of p.shots)console.log("  shot",s.n,String(s.from).padStart(5)+"-"+String(s.to).padEnd(5),s.scene.padEnd(13),s.text)' "$PLAN"
  exit 0
fi

# the jobs: lines of "scene a b" (inclusive frame ranges), narrowed by --shot or --scene
jobs_list() {
  node -e '
    const [file, shot, scene] = process.argv.slice(1);
    const p = JSON.parse(require("fs").readFileSync(file, "utf8"));
    if (shot) {
      const [a, b] = shot.split("-").map(Number);
      for (const s of p.shots) if (s.n >= a && s.n <= (b || a)) console.log(s.scene, s.from, s.to);
    } else for (const s of p.scenes) if (!scene || s.name === scene) for (const r of s.ranges) console.log(s.name, r[0], r[1]);
  ' "$PLAN" "$SHOT" "$SCENE"
}
keys_of() {   # the key frames of the selected shots that belong to scene $1 (or those of --frames that it owns), comma separated
  node -e '
    const [file, shot, scene, frames] = process.argv.slice(1);
    const p = JSON.parse(require("fs").readFileSync(file, "utf8"));
    const [a, b] = shot ? shot.split("-").map(Number) : [0, 1e9];
    const ks = new Set();
    if (frames) {
      const rs = p.scenes.find((s) => s.name === scene).ranges;
      for (const f of frames.split(",").map(Number)) if (rs.some((r) => f >= r[0] && f <= r[1])) ks.add(f);
    } else for (const s of p.shots) if (s.scene === scene && s.n >= a && s.n <= (b || a)) for (const k of s.keys) ks.add(k);
    console.log([...ks].sort((x, y) => x - y).join(","));
  ' "$PLAN" "$SHOT" "$1" "$FRAMES"
}
JOBLIST="$(jobs_list)"
[ -n "$JOBLIST" ] || { echo "nothing matches --shot '$SHOT' --scene '$SCENE'"; exit 1; }
SCENES="$(echo "$JOBLIST" | cut -d' ' -f1 | sort -u)"

build() {
  "$BLENDER" -b --factory-startup -P "$SRC" -- "$BL" --scene "$1" > "$LOG/build_$1.log" 2>&1
  if grep -q '^SAVED ' "$LOG/build_$1.log"; then echo "built $1"; else echo "BUILD FAILED: $1 (see $LOG/build_$1.log)"; tail -15 "$LOG/build_$1.log"; return 1; fi
}
encode() {
  local n total
  total="$(node -e 'console.log(JSON.parse(require("fs").readFileSync(process.argv[1],"utf8")).frames)' "$PLAN")"
  n="$(ls "$FR" | grep -c '^f_[0-9]*\.png$')"
  if [ "$n" != "$total" ]; then echo "NOT ENCODED: $n of $total frames are rendered"; return 1; fi
  ffmpeg -y -v error -framerate 30 -start_number 0 -i "$FR/f_%04d.png" -frames:v "$total" -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -an -movflags +faststart "$OUT/$CH.mp4" || return 1
  echo "encoded $OUT/$CH.mp4: $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames,width,height,r_frame_rate -of csv=p=0 "$OUT/$CH.mp4")"
}

if [ "$MODE" = encode ]; then encode; exit $?; fi

# --frames without --shot or --scene: only the scenes that own one of those frames
if [ "$MODE" = stills ] && [ -n "$FRAMES" ]; then
  SCENES="$(for s in $SCENES; do [ -n "$(keys_of "$s")" ] && echo "$s"; done)"
fi

if [ "$BUILD" = 1 ]; then
  fail=0; running=0
  for s in $SCENES; do
    build "$s" & running=$((running + 1))
    if [ "$running" -ge "$JOBS" ]; then wait -n || fail=1; running=$((running - 1)); fi
  done
  while [ "$running" -gt 0 ]; do wait -n || fail=1; running=$((running - 1)); done
  [ "$fail" = 0 ] || exit 1
fi

if [ "$MODE" = stills ]; then
  mkdir -p "$ST"
  # A stills pod is up (out/max737/r3d/pod.env: POD_HOST=..., POD_PORT=...): the scenes built here are rendered on its
  # GPU and the PNGs come back to the same folder. NO_POD=1, or a pod that does not answer, renders here instead.
  if [ -f out/max737/r3d/pod.env ] && [ "${NO_POD:-0}" != 1 ]; then
    . out/max737/r3d/pod.env
    SSHO="-i $HOME/.ssh/runpod_ed25519 -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 -o LogLevel=ERROR"
    R="/workspace/e2f/work/stills/$CH-$$"
    if ssh $SSHO -p "$POD_PORT" "root@$POD_HOST" "mkdir -p $R/out" 2>/dev/null; then
      for s in $SCENES; do
        ks="$(keys_of "$s")"
        [ -n "$ks" ] || continue
        # POD_BUILD=1 (default): the pod builds the scene itself from this folder s scripts (a few KB to send), so the
        # .blend (tens of MB) is not uploaded; POD_BUILD=0, or a build that fails there, uploads the desktop s .blend.
        sent=0
        if [ "${POD_BUILD:-1}" = 1 ]; then
          if [ ! -f "$LOG/.podsrc-$$" ]; then
            ssh $SSHO -p "$POD_PORT" "root@$POD_HOST" "mkdir -p $R/src/blender $R/src/public && for d in /workspace/e2f/blender/*; do [ \"\$(basename \$d)\" = max737 ] || ln -s \$d $R/src/blender/; done && ln -s /workspace/e2f/public/max737 $R/src/public/max737" \
              && tar czf - --exclude=__pycache__ --exclude="*.blend" --exclude="*.blend1" blender/max737 | ssh $SSHO -p "$POD_PORT" "root@$POD_HOST" "tar xzf - -C $R/src --no-same-owner" && : > "$LOG/.podsrc-$$"
          fi
          if [ -f "$LOG/.podsrc-$$" ] && ssh $SSHO -p "$POD_PORT" "root@$POD_HOST" "/opt/blender-5.3.1-linux-x64/blender -b --factory-startup -P $R/src/blender/max737/$CH.py -- $R --scene $s > $R/build_$s.log 2>&1; grep -q ^SAVED $R/build_$s.log"; then sent=1; else echo "$s: not built on the pod, uploading the .blend"; fi
        fi
        [ "$sent" = 1 ] || scp $SSHO -q -P "$POD_PORT" "$BL/$s.blend" "root@$POD_HOST:$R/$s.blend" || { echo "$s: upload failed"; continue; }
        ssh $SSHO -p "$POD_PORT" "root@$POD_HOST" "GPU_SLOTS=${GPU_SLOTS:-6} bash /workspace/e2f/blender/cloud/pod_still.sh $R/$s.blend $R/out $ks ${STILL_SCALE:-50} ${STILL_SAMPLES:-16}" | sed "s/^/$s (pod): /"
      done
      scp $SSHO -q -P "$POD_PORT" "root@$POD_HOST:$R/out/*.png" "$ST/" || echo "no stills came back from the pod"
      ssh $SSHO -p "$POD_PORT" "root@$POD_HOST" "rm -rf $R"; rm -f "$LOG/.podsrc-$$"
      echo "stills in $ST"
      exit 0
    fi
    echo "the stills pod does not answer; rendering here"
  fi
  running=0
  for s in $SCENES; do
    ks="$(keys_of "$s")"
    [ -n "$ks" ] || continue
    "$BLENDER" -b -t "$TH" "$BL/$s.blend" -P blender/render.py -- --out "$ST" --frames "$ks" --scale "${STILL_SCALE:-50}" --samples "${STILL_SAMPLES:-16}" --threshold 0.05 --overwrite 2>&1 | grep -E '^(DONE|Error|Traceback)' | sed "s/^/$s: /" &
    running=$((running + 1))
    if [ "$running" -ge "$JOBS" ]; then wait -n; running=$((running - 1)); fi
  done
  wait
  echo "stills in $ST"
  exit 0
fi

# a rebuilt shot or scene is rendered again: its old frames go first
if [ -n "$SHOT" ] || [ -n "$SCENE" ]; then
  echo "$JOBLIST" | while read -r s a b; do for f in $(seq "$a" "$b"); do rm -f "$FR/$(printf 'f_%04d.png' "$f")"; done; done
fi

# the work is cut into chunks ("scene a b", at most CHUNK frames) that JOBS Blender processes share
CHUNK=300
CHUNKS="$(echo "$JOBLIST" | while read -r s a b; do
  while [ $((b - a + 1)) -gt "$CHUNK" ]; do echo "$s $a $((a + CHUNK - 1))"; a=$((a + CHUNK)); done
  echo "$s $a $b"
done)"
render_chunk() {
  local s="$1" a="$2" b="$3"
  "$BLENDER" -b -t "$TH" "$BL/$s.blend" -P blender/render.py -- --out "$FR" --range "$a-$b" --scale 25 --samples 8 --threshold 0.1 > "$LOG/render_${s}_$a.log" 2>&1 < /dev/null
  echo "$s $a-$b: $(grep '^DONE' "$LOG/render_${s}_$a.log" | tail -1)"
}
for s in $SCENES; do rm -f "$LOG"/render_"$s"_*.log; done
T0=$(date +%s)
running=0
while read -r s a b; do
  render_chunk "$s" "$a" "$b" &
  running=$((running + 1))
  if [ "$running" -ge "$JOBS" ]; then wait -n; running=$((running - 1)); fi
done <<< "$CHUNKS"
wait
T1=$(date +%s)
N=$(for s in $SCENES; do cat "$LOG"/render_"$s"_*.log 2>/dev/null; done | grep -c '^FRAME ')
if [ "$N" -gt 0 ]; then
  echo "rendered $N frames in $((T1 - T0)) s with $JOBS processes: $(node -e 'console.log((process.argv[1]/process.argv[2]).toFixed(2))' $((T1 - T0)) "$N") s per frame overall"
fi
if grep -l -E 'Traceback|Error:' "$LOG"/render_*.log > /dev/null 2>&1; then echo "RENDER ERRORS in:"; grep -l -E 'Traceback|Error:' "$LOG"/render_*.log; fi
encode
