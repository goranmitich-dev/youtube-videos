#!/usr/bin/env bash
# Pod side: render chapters one after another as they are queued, so chapters can be sent while others are still
# being scripted. One runner at a time; it ends after five idle minutes and is started again by the next queue call.
#
#   SCALE=25 SAMPLES=8 THRESHOLD=0.1 RENDERERS=3 nohup bash blender/cloud/pod_queue.sh titan >/dev/null 2>&1 &
#
# Queue: empty files named after chapters in work/queue-<video>/todo/ (oldest first). When a chapter's run has ended,
# its name moves to done/. Each run is `pod_video.sh <video> run <chapter>`; its output goes to work/queue-<video>/log.txt.
set -u
VIDEO="${1:?video}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
Q="$ROOT/../work/queue-$VIDEO"
mkdir -p "$Q/todo" "$Q/done"
if [ "${SCALE:-100}" = 100 ]; then W="$ROOT/../work/$VIDEO"; else W="$ROOT/../work/$VIDEO-s$SCALE"; fi
exec 8>"$Q/lock"
flock -n 8 || exit 0
idle=0
while [ "$idle" -lt 30 ]; do
  f="$(ls -tr "$Q/todo" | head -1)"
  if [ -z "$f" ]; then idle=$((idle + 1)); sleep 10; continue; fi
  idle=0
  echo "$f" > "$Q/running"
  rm -f "$Q/todo/$f"
  echo "=== $(date +%H:%M:%S) $f" >> "$Q/log.txt"
  for try in 1 2 3; do   # a run that leaves frames missing (a GPU error in one render job) is simply run again
    bash "$ROOT/cloud/pod_video.sh" "$VIDEO" run "$f" >> "$Q/log.txt" 2>&1
    [ -f "$W/$f.done" ] && break
    echo "=== $(date +%H:%M:%S) $f not complete after try $try" >> "$Q/log.txt"
  done
  touch "$Q/done/$f"
  rm -f "$Q/running"
done
