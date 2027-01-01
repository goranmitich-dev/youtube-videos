#!/usr/bin/env bash
# Desktop side: send chapters to the pod for their previs clip (quarter size, 8 samples), and fetch finished clips.
#
#   bash blender/gpsdown/podprevis.sh ch13 ch06        upload blender/ as it is now and queue these chapters
#   bash blender/gpsdown/podprevis.sh --redo ch04      the same, after deleting the chapter's frames and clip on the pod
#   bash blender/gpsdown/podprevis.sh --status         what is queued, running, done; the last status lines
#   bash blender/gpsdown/podprevis.sh --fetch          download every finished clip not here yet
#                                                    -> public/gpsdown/r3d/previs-chNN.mp4 (frame count checked)
# Needs out/gpsdown/r3d/pod.env (POD_HOST, POD_PORT). Chapters render one after another on the pod (pod_queue.sh).
set -u
cd "$(dirname "$0")/../.."
. "${PODENV:-out/gpsdown/r3d/pod.env}"
O="-i $HOME/.ssh/runpod_ed25519 -o StrictHostKeyChecking=accept-new -o ConnectTimeout=20 -o LogLevel=ERROR"
H="root@$POD_HOST"
E="/workspace/e2f"
W="$E/work/gpsdown-s25"
Q="$E/work/queue-gpsdown"
run() { ssh $O -p "$POD_PORT" "$H" "$@"; }
case "${1:-}" in
--status)
  run "echo todo: \$(ls -tr $Q/todo 2>/dev/null | tr '\n' ' '); echo running: \$(cat $Q/running 2>/dev/null); echo done: \$(ls $Q/done 2>/dev/null | tr '\n' ' '); echo encoded: \$(cd $W 2>/dev/null && ls *.done 2>/dev/null | tr '\n' ' '); tail -${2:-6} $W/status.log 2>/dev/null"
  ;;
--fetch)
  mkdir -p public/gpsdown/r3d
  for ch in $(run "cd $W 2>/dev/null && ls *.done 2>/dev/null | sed 's/\.done//'"); do
    total="$(run "cat $W/$ch.done")"
    sum="$(run "md5sum < $W/$ch.mp4" | cut -d' ' -f1)"
    out="public/gpsdown/r3d/previs-$ch.mp4"
    [ -f "$out" ] && [ "$(md5sum < "$out" | cut -d' ' -f1)" = "$sum" ] && continue
    scp $O -q -P "$POD_PORT" "$H:$W/$ch.mp4" "$out.part" || { echo "$ch: download failed"; continue; }
    n="$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$out.part" | tr -dc 0-9)"
    if [ "$n" = "$total" ]; then mv "$out.part" "$out"; echo "fetched $ch ($total frames)"; else echo "$ch: $n of $total frames in the download"; fi
  done
  ;;
*)
  REDO=0
  [ "${1:-}" = "--redo" ] && { REDO=1; shift; }
  [ $# -gt 0 ] || { echo "which chapters?"; exit 2; }
  # Only this video's scripts by default (the other folders were uploaded at setup and do not change); FULL=1 sends all of blender/
  SRC="blender/gpsdown"; [ "${FULL:-0}" = 1 ] && SRC="blender"
  tar czf - --exclude=__pycache__ --exclude="*.blend" --exclude="*.blend1" $SRC public/gpsdown/timeline.json public/gpsdown/voiceover.captions.json | run "tar xzf - -C $E --no-same-owner" || { echo "upload failed"; exit 1; }
  for ch in "$@"; do
    [ "$REDO" = 1 ] && run "rm -rf $W/$ch $W/$ch.mp4 $W/$ch.done $W/$ch.part.mp4 $Q/done/$ch"
    run "mkdir -p $Q/todo && touch $Q/todo/$ch"
  done
  # ";" and not "&&": only the runner itself goes to the background, with no shell left holding the connection open
  run "cd $E; SCALE=25 SAMPLES=8 THRESHOLD=0.1 RENDERERS=3 setsid nohup bash blender/cloud/pod_queue.sh gpsdown > /dev/null 2>&1 < /dev/null &"
  echo "queued: $*"
  ;;
esac
