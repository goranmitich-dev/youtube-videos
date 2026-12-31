#!/usr/bin/env bash
# Run a command while holding one of a few "Blender slots", so that several helpers scripting chapters at the same
# time never start more Blender processes than the desktop has memory for (large sets take about 8 GB each).
#
#   bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch04 --stills --shot 36 --jobs 1
#   SLOTS=4 bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch04.py -- --list
#
# Waits (quietly, checking every 5 s) until a slot is free. SLOTS (default 3) is how many may run at once; the locks
# are folders under out/solarstorm/r3d/slots/, each holding the shell's process id, and a lock whose process is gone is
# taken over. Sets THREADS=5 for previs.sh unless it is already set.
set -u
cd "$(dirname "$0")/../.."
# with a stills pod up (out/solarstorm/r3d/pod.env) the desktop only builds scenes (one thread each), so more may run
if [ -f out/solarstorm/r3d/pod.env ]; then SLOTS="${SLOTS:-8}"; else SLOTS="${SLOTS:-3}"; fi
DIR="out/solarstorm/r3d/slots"
mkdir -p "$DIR"
export THREADS="${THREADS:-5}"
mine=""
release() { [ -n "$mine" ] && rm -rf "$mine"; }
trap release EXIT INT TERM
while [ -z "$mine" ]; do
  for i in $(seq 1 "$SLOTS"); do
    d="$DIR/$i"
    if mkdir "$d" 2>/dev/null; then echo $$ > "$d/pid"; mine="$d"; break; fi
    p="$(cat "$d/pid" 2>/dev/null || true)"
    if [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then rm -rf "$d"; fi   # its owner is gone
  done
  [ -z "$mine" ] && sleep 5
done
"$@"
