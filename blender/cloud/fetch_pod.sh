#!/usr/bin/env bash
# Desktop side of pod_video.sh (Git Bash): watch a pod run and download each chapter's mp4 as soon as it is encoded.
#
#   bash blender/cloud/fetch_pod.sh newglenn <host> <port> [remote folder, default /workspace/e2f]
#
# Writes out/<video>/full/<ch>.mp4 and <ch>.ok (after the frame count is checked against the pod's). Prints a line
# when something changes. Ends with exit 0 when the pod's run has finished and every encoded chapter is downloaded,
# exit 1 after ten failed connections in a row (the pod stopped or the network is down).
set -u
VIDEO="${1:?video}" HOST="${2:?host}" PORT="${3:?port}" REMOTE="${4:-/workspace/e2f}"
KEY="$HOME/.ssh/runpod_ed25519"
OPTS="-i $KEY -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 -o ServerAliveInterval=30 -o LogLevel=ERROR"
OUT="out/$VIDEO/full"
mkdir -p "$OUT"
fails=0 last=""
while :; do
  st="$(ssh $OPTS -p "$PORT" "root@$HOST" "cd $REMOTE/work/$VIDEO 2>/dev/null && { for d in *.done; do [ -f \"\$d\" ] && echo \"DONE \${d%.done} \$(cat \$d)\"; done; [ -f finished ] && echo FINISHED; echo \"LAST \$(tail -1 status.log)\"; }" 2>/dev/null)"
  if [ -z "$st" ]; then
    fails=$((fails + 1)); [ "$fails" -ge 10 ] && { echo "$(date +%H:%M) no connection to the pod ten times in a row"; exit 1; }
    sleep 30; continue
  fi
  fails=0
  while read -r tag ch total; do
    [ "$tag" = DONE ] || continue
    [ -f "$OUT/$ch.ok" ] && continue
    if scp $OPTS -P "$PORT" "root@$HOST:$REMOTE/work/$VIDEO/$ch.mp4" "$OUT/$ch.mp4" >/dev/null 2>&1; then
      n="$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$OUT/$ch.mp4" | tr -dc 0-9)"
      if [ "$n" = "$total" ]; then echo "$total" > "$OUT/$ch.ok"; echo "$(date +%H:%M) fetched $ch ($total frames, $(du -m "$OUT/$ch.mp4" | cut -f1) MB)"
      else echo "$(date +%H:%M) $ch download has $n of $total frames; will try again"; fi
    fi
  done <<< "$st"
  now="$(echo "$st" | grep '^LAST ' | cut -c6-)"
  if echo "$st" | grep -q '^FINISHED'; then
    left=0
    while read -r tag ch total; do [ "$tag" = DONE ] && [ ! -f "$OUT/$ch.ok" ] && left=$((left + 1)); done <<< "$st"
    [ "$left" = 0 ] && ssh $OPTS -p "$PORT" "root@$HOST" "touch $REMOTE/work/$VIDEO/downloaded.ok" 2>/dev/null
    [ "$left" = 0 ] && { echo "$(date +%H:%M) pod run finished; downloaded: $(ls "$OUT" | grep -c '\.ok$') chapters. $now"; exit 0; }
  fi
  [ "$now" != "$last" ] && last="$now"
  sleep 60
done
