#!/usr/bin/env bash
# A set builder's check stills, BUILT and rendered on the stills pod: only this folder's scripts travel (a few hundred
# KB), not a built .blend (tens of MB). The pod runs the set module's own demo and renders the frames on its GPU.
#
#   bash blender/max737/podset.sh <module.py> <STATE> <outdir> <frames a,b,c> [scale 50] [samples 16]
#   bash blender/max737/podset.sh jet.py FLIGHT out/max737/r3d/sets/jet/flight 0,1,2 50 24
#
# The module's demo must take `-- <file.blend> --state <STATE>` and print a line starting with SAVED when it is done.
# Exit 3: no pod (out/max737/r3d/pod.env missing, or it does not answer): build and render on the desktop instead.
# Exit 1: the build failed on the pod; the end of its log is printed.
set -u
cd "$(dirname "$0")/../.."
MOD="${1:?module.py}" STATE="${2:?state}" OUT="${3:?outdir}" FRAMES="${4:?frames}" SCALE="${5:-50}" SAMPLES="${6:-16}"
ENVF="${PODENV:-out/max737/r3d/pod.env}"
[ -f "$ENVF" ] || { echo "no stills pod ($ENVF is missing)"; exit 3; }
. "$ENVF"
O="-i $HOME/.ssh/runpod_ed25519 -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 -o LogLevel=ERROR"
H="root@$POD_HOST"
R="/workspace/e2f/work/stills/set-$$-$RANDOM"
ssh $O -p "$POD_PORT" "$H" "mkdir -p $R/out $R/src/blender && for d in /workspace/e2f/blender/*; do [ \"\$(basename \$d)\" = max737 ] || ln -s \$d $R/src/blender/; done" 2>/dev/null || { echo "the stills pod does not answer"; exit 3; }
tar czf - --exclude=__pycache__ --exclude="*.blend" --exclude="*.blend1" blender/max737 | ssh $O -p "$POD_PORT" "$H" "tar xzf - -C $R/src --no-same-owner" || { echo "upload failed"; exit 1; }
if ! ssh $O -p "$POD_PORT" "$H" "cd $R/src && /opt/blender-5.3.1-linux-x64/blender -b --factory-startup -P blender/max737/$MOD -- $R/s.blend --state $STATE > $R/build.log 2>&1; grep -q ^SAVED $R/build.log"; then
  echo "the build failed on the pod:"; ssh $O -p "$POD_PORT" "$H" "tail -25 $R/build.log; rm -rf $R"; exit 1
fi
ssh $O -p "$POD_PORT" "$H" "grep ^SAVED $R/build.log; GPU_SLOTS=${GPU_SLOTS:-6} bash /workspace/e2f/blender/cloud/pod_still.sh $R/s.blend $R/out $FRAMES $SCALE $SAMPLES"
mkdir -p "$OUT"
scp $O -q -P "$POD_PORT" "$H:$R/out/*.png" "$OUT/" || { echo "no stills came back"; ssh $O -p "$POD_PORT" "$H" "rm -rf $R"; exit 1; }
ssh $O -p "$POD_PORT" "$H" "rm -rf $R"
echo "stills in $OUT"
