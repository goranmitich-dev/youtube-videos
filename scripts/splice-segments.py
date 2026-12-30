# splice-segments.py <video> <chNN> <segdir> <keep> [check]
# Put every <segdir>/chNN_<a>_<b>.mp4 (frames a..b of the chapter, inclusive; pod_video.sh ONLY_FILE writes them) into
# out/<video>/full/chNN.mp4 in one encode, and copy the result to public/<video>/r3d/. The clip as it was is kept as
# chNN_<keep>.mp4 (for example v3) and is the base of the splice, so a second run starts from the same base.
# Checks the frame count, and at every joint that the frame before and after is the base's and the first and last
# new frame are the segment's (PSNR; "LOW" lines are joints to look at). "check" only checks the clip that is there.
# Run from the repo root with a Python that has numpy (the whisperX environment).
import glob
import os
import re
import shutil
import subprocess
import sys

import numpy as np

video, ch, segdir, keep = sys.argv[1:5]
D = f"out/{video}/full"
base, cur = f"{D}/{ch}_{keep}.mp4", f"{D}/{ch}.mp4"
if not os.path.exists(base):
    shutil.copy2(cur, base)
total = int(open(f"{D}/{ch}.ok").read().strip())
segs = sorted((int(m.group(1)), int(m.group(2)), p) for p in glob.glob(f"{segdir}/{ch}_*_*.mp4")
              for m in [re.search(r"_(\d+)_(\d+)\.mp4$", p)] if m)
assert segs, "no segments"


def count(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                          "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    return int(re.sub(r"\D", "", out))


for a, b, p in segs:
    assert count(p) == b - a + 1, f"{p}: {count(p)} frames, want {b - a + 1}"
inputs, parts, at = [], [], 0


def add(path, start, n):
    """n frames of `path` from its frame `start`."""
    k = sum(1 for x in inputs if x == "-i")
    if start > 0:
        inputs.extend(["-ss", f"{(start - 0.5) / 30:.6f}"])
    inputs.extend(["-i", path])
    parts.append(f"[{k}:v]trim=end_frame={n},setpts=N/(30*TB),fps=30,scale=out_color_matrix=bt709,format=yuv420p[p{k}]")


for a, b, p in segs:
    assert a >= at, f"segments overlap at {a}"
    if a > at:
        add(base, at, a - at)
    add(p, 0, b - a + 1)
    at = b + 1
if at < total:
    add(base, at, total - at)
n = len(parts)
graph = ";".join(parts) + ";" + "".join(f"[p{k}]" for k in range(n)) + f"concat=n={n}:v=1,setpts=N/(30*TB)[o]"
new = f"{D}/{ch}.new.mp4"
CHECK = len(sys.argv) > 5 and sys.argv[5] == "check"
if CHECK:
    new = cur
else:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *inputs, "-filter_complex", graph, "-map", "[o]", "-r", "30", "-c:v", "libx264", "-crf", "10",
                "-preset", "medium", "-g", "15", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", new],
               check=True)
assert count(new) == total, f"{ch}: new clip has {count(new)} frames, want {total}"


def frame(path, f):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *(["-ss", f"{(f - 0.5) / 30:.6f}"] if f > 0 else []), "-i", path, "-frames:v", "1",
                          "-vf", "scale=480:270", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).astype(np.float32)


def psnr(x, y):
    assert x.size == y.size == 480 * 270, "a frame could not be read"
    return float(10 * np.log10(255 ** 2 / max(1e-6, np.mean((x - y) ** 2))))


worst = 99.0
for a, b, p in segs:
    checks = [("seg first", frame(new, a), frame(p, 0)), ("seg last", frame(new, b), frame(p, b - a))]
    if a > 0 and not any(y == a - 1 for _, y, _ in segs):
        checks.append(("before", frame(new, a - 1), frame(base, a - 1)))
    if b + 1 < total and not any(x == b + 1 for x, _, _ in segs):
        checks.append(("after", frame(new, b + 1), frame(base, b + 1)))
    for what, x, y in checks:
        v = psnr(x, y)
        worst = min(worst, v)
        if v < 38:
            print(f"  LOW {ch} {a}-{b} {what}: {v:.1f} dB")
if not CHECK:
    os.replace(new, cur)
    shutil.copy2(cur, f"public/{video}/r3d/{ch}.mp4")
print(f"{ch} spliced: {len(segs)} segments, {sum(b - a + 1 for a, b, _ in segs)} frames replaced of {total}, worst joint {worst:.1f} dB, {os.path.getsize(cur) // 2**20} MB")
