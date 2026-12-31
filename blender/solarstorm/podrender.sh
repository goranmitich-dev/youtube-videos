#!/usr/bin/env bash
# Render stills of a .blend that was built on the desktop on the stills pod's GPU (about 1-3 s a frame, any size),
# and bring the PNGs back. Same frame names as blender/render.py writes (f_0000.png ...); existing ones are replaced.
#
#   bash blender/solarstorm/podrender.sh <file.blend> <outdir> <frames a,b,c> [scale 50] [samples 16]
#   bash blender/solarstorm/podrender.sh out/solarstorm/r3d/sets/lab_hull.blend out/solarstorm/r3d/sets/lab_hull 0,1,2 100 48
#
# Needs out/solarstorm/r3d/pod.env (POD_HOST, POD_PORT), written when the pod is started; exits 3 when there is no pod or
# it does not answer, so the caller can render on the desktop instead. No slot.sh needed: this uses no desktop CPU.
set -u
cd "$(dirname "$0")/../.."
BLEND="${1:?blend}" OUT="${2:?outdir}" FRAMES="${3:?frames}" SCALE="${4:-50}" SAMPLES="${5:-16}"
[ -f out/solarstorm/r3d/pod.env ] || { echo "no stills pod (out/solarstorm/r3d/pod.env is missing)"; exit 3; }
. out/solarstorm/r3d/pod.env
O="-i $HOME/.ssh/runpod_ed25519 -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 -o LogLevel=ERROR"
H="root@$POD_HOST"
R="/workspace/e2f/work/stills/r-$$-$RANDOM"
ssh $O -p "$POD_PORT" "$H" "mkdir -p $R/out" 2>/dev/null || { echo "the stills pod does not answer"; exit 3; }
scp $O -q -P "$POD_PORT" "$BLEND" "$H:$R/s.blend" || { echo "upload failed"; exit 1; }
ssh $O -p "$POD_PORT" "$H" "bash /workspace/e2f/blender/cloud/pod_still.sh $R/s.blend $R/out $FRAMES $SCALE $SAMPLES"
mkdir -p "$OUT"
scp $O -q -P "$POD_PORT" "$H:$R/out/*.png" "$OUT/" || { echo "no stills came back"; ssh $O -p "$POD_PORT" "$H" "rm -rf $R"; exit 1; }
ssh $O -p "$POD_PORT" "$H" "rm -rf $R"
echo "stills in $OUT"
