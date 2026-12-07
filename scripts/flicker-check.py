#!/usr/bin/env python3
"""Find single-frame flicker/jumps in a rendered clip.

Usage: python3 scripts/flicker-check.py out/clip.mp4 [first_frame] [threshold]

first_frame: absolute frame number of the clip's first frame, so reported
frames match the composition timeline (e.g. 11600 for a chapter render
started with --frames=11600-...). Default 0.
threshold:   mean gray-level difference that counts as a jump. Default 8.

Prints frames where the picture changes much more than on the frames around
it. Expect hits at shot cuts (compare with public/<video>/timeline.json);
anything else is a flicker to fix.
"""
import subprocess
import sys

import numpy as np

path = sys.argv[1]
first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
thr = float(sys.argv[3]) if len(sys.argv) > 3 else 8.0
W, H = 480, 270
# Stream frames so long videos (a full render) fit in memory
proc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
    stdout=subprocess.PIPE,
)
size = W * H
prev = None
diffs = []
while True:
    buf = proc.stdout.read(size)
    if len(buf) < size:
        break
    f = np.frombuffer(buf, np.uint8).astype(np.float32)
    if prev is not None:
        diffs.append(float(np.abs(f - prev).mean()))
    prev = f
proc.wait()
if proc.returncode:
    sys.exit(f"ffmpeg failed ({proc.returncode})")
d = np.array(diffs)
n_frames = len(d) + 1
hits = 0
for i in range(1, len(d) - 1):
    if d[i] > thr and d[i] > 2.5 * max(d[i - 1], d[i + 1]):
        print(f"jump at frame {first + i + 1}  (diff {d[i]:.1f})")
        hits += 1
print(f"{n_frames} frames checked, {hits} jumps; largest change {d.max():.1f} at frame {first + int(d.argmax()) + 1}")
