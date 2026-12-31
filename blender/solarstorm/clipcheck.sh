#!/usr/bin/env bash
# Check fetched chapter clips for bad frames: single-frame jumps that are not on a shot cut (a corrupted render
# shows as one), from scripts/flicker-check.py and the chapter's cuts in public/solarstorm/timeline.json.
#
#   bash blender/solarstorm/clipcheck.sh previs ch13 ch10      public/solarstorm/r3d/previs-chNN.mp4
#   bash blender/solarstorm/clipcheck.sh final ch13            public/solarstorm/r3d/chNN.mp4
set -u
cd "$(dirname "$0")/../.."
KIND="${1:?previs or final}"; shift
PY=".venv-whisperx/Scripts/python.exe"
for ch in "$@"; do
  if [ "$KIND" = previs ]; then f="public/solarstorm/r3d/previs-$ch.mp4"; else f="public/solarstorm/r3d/$ch.mp4"; fi
  [ -f "$f" ] || { echo "$ch: no clip"; continue; }
  "$PY" scripts/flicker-check.py "$f" 0 ${THR:-8} > "out/solarstorm/r3d/previs/${ch}_flicker_$KIND.txt" 2>&1
  node -e '
    const fs=require("fs");const ch=+process.argv[1].slice(2);
    const t=JSON.parse(fs.readFileSync("public/solarstorm/timeline.json","utf8"));
    const START=[];let prev="";                 // each chapter first frame, then the video end
    for(const s of t.shots){ if(s.chapter!==prev){ START.push(s.from); prev=s.chapter; } }
    START.push(t.durationInFrames);
    const c0=START[ch-1], c1=START[ch];
    const cuts=t.shots.filter(s=>s.from>=c0&&s.from<c1).map(s=>s.from-c0);
    const txt=fs.readFileSync(process.argv[2],"utf8");
    const hits=[...txt.matchAll(/^jump at frame (\d+).*$/gm)].map(m=>[+m[1],m[0].trim()]);
    const bad=hits.filter(([n])=>!cuts.some(c=>Math.abs(c-n)<=1));
    const last=txt.trim().split("\n").pop();
    console.log(process.argv[1]+": "+hits.length+" jumps, "+bad.length+" not on a cut ("+last+")"+(bad.length?":\n  "+bad.map(b=>b[1]).join("\n  "):""));
  ' "$ch" "out/solarstorm/r3d/previs/${ch}_flicker_$KIND.txt"
done
