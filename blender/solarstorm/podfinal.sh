#!/usr/bin/env bash
# Solar Superstorm (video 16, photoreal remake): the full-size render on up to four pods, driven from the desktop (Git Bash).
# Each pod's address is in out/solarstorm/r3d/pod<N>.env (POD_HOST, POD_PORT, POD_ID), written when the pod is started.
#
#   bash blender/solarstorm/podfinal.sh 1 setup              upload blender/, the timeline and the captions; install Blender
#   bash blender/solarstorm/podfinal.sh 1 stills <list>      render single frames at full size (lines "ch01 120 120"); keeps the PNGs
#   bash blender/solarstorm/podfinal.sh 1 getstills <dir>    download those frames as JPEGs (<dir>/ch01_f0120.jpg)
#   bash blender/solarstorm/podfinal.sh 1 run "ch01 ch02"    start the full-size run of these chapters in the background
#   bash blender/solarstorm/podfinal.sh 1 status [n]         last n status lines, the card's load, frames there per chapter
#   bash blender/solarstorm/podfinal.sh 1 fetch              download every encoded chapter to public/solarstorm/r3d/, check frame counts
#
# The run uses blender/cloud/pod_video.sh with RENDERERS (default 3: three Blender processes share the card).
# Frames and built scenes of the stills pass are reused by the run (same size and samples).
set -u
cd "$(dirname "$0")/../.."
N="${1:?pod number}" MODE="${2:?setup, stills, getstills, run, status or fetch}" ARG="${3:-}"
ENV="out/solarstorm/r3d/pod$N.env"
[ -f "$ENV" ] || { echo "no $ENV"; exit 3; }
. "$ENV"
O="-i $HOME/.ssh/runpod_ed25519 -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 -o ServerAliveInterval=30 -o LogLevel=ERROR"
H="root@$POD_HOST" E=/workspace/e2f W=/workspace/e2f/work/solarstorm
run() { ssh $O -p "$POD_PORT" "$H" "$@"; }
R="${RENDERERS:-3}"

case "$MODE" in
setup)
  run "mkdir -p $E" || { echo "pod $N does not answer"; exit 3; }
  tar czf - --exclude=__pycache__ blender public/solarstorm/timeline.json public/solarstorm/voiceover.captions.json | run "tar xzf - -C $E --no-same-owner" || { echo "upload failed"; exit 1; }
  run "cd $E && bash blender/cloud/pod_video.sh solarstorm setup 2>&1 | tail -3" ;;
stills)
  scp $O -q -P "$POD_PORT" "$ARG" "$H:$E/only.txt" || { echo "upload failed"; exit 1; }
  run "cd $E; RENDERERS=$R ONLY_FILE=$E/only.txt setsid nohup bash blender/cloud/pod_video.sh solarstorm run > $E/stills.out 2>&1 < /dev/null & sleep 1; echo started" ;;
getstills)
  mkdir -p "$ARG"
  run "cd $W && rm -rf jpg && mkdir jpg && while read -r ch a b; do f=\$(printf 'f_%04d' \$a); [ -f \$ch/frames/\$f.png ] && ffmpeg -nostdin -v error -y -i \$ch/frames/\$f.png -q:v 2 jpg/\${ch}_\$f.jpg; done < $E/only.txt; ls jpg | wc -l >&2; tar cf - -C jpg ." | tar xf - -C "$ARG" ;;
run)
  run "cd $E; RENDERERS=$R setsid nohup bash blender/cloud/pod_video.sh solarstorm run '$ARG' > $E/run.out 2>&1 < /dev/null & sleep 1; echo started pod $N: $ARG" ;;
status)
  run "cd $W 2>/dev/null && { tail -${ARG:-6} status.log; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; for d in ch??; do [ -d \$d/frames ] && echo \"\$d \$(ls \$d/frames | wc -l)/\$(cat \$d/total 2>/dev/null)\"; done | tr '\n' ' '; echo; ls *.done 2>/dev/null | tr '\n' ' '; [ -f finished ] && echo FINISHED; df -BG --output=avail . | tail -1; }" ;;
fetch)
  mkdir -p public/solarstorm/r3d
  for ch in $(run "cd $W && ls *.done 2>/dev/null | sed 's/\.done//'"); do
    total="$(run "cat $W/$ch.done")"
    [ -f "public/solarstorm/r3d/$ch.ok" ] && [ "$(cat "public/solarstorm/r3d/$ch.ok")" = "$total" ] && continue
    scp $O -q -P "$POD_PORT" "$H:$W/$ch.mp4" "public/solarstorm/r3d/$ch.mp4.part" || { echo "$ch download failed"; continue; }
    n="$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "public/solarstorm/r3d/$ch.mp4.part" | tr -dc 0-9)"
    if [ "$n" = "$total" ]; then mv "public/solarstorm/r3d/$ch.mp4.part" "public/solarstorm/r3d/$ch.mp4"; echo "$total" > "public/solarstorm/r3d/$ch.ok"; echo "$(date +%H:%M) fetched $ch ($total frames, $(du -m "public/solarstorm/r3d/$ch.mp4" | cut -f1) MB)"
    else echo "$ch download has $n of $total frames"; fi
  done ;;
*) echo "unknown mode $MODE"; exit 2 ;;
esac
