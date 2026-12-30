# Compare the full-size chapter clips of a Blender-built video with its approved previs clips, shot by shot.
# The pod and the desktop can render different things from the same scripts (a missing input file, a font);
# this finds the shots where they do. Run from the repo root, with a Python that has numpy:
#
#   .venv-whisperx/Scripts/python.exe scripts/previs-compare.py newglenn [top]
#
# Reads out/<video>/previs/chNN.mp4 and out/<video>/full/chNN.mp4 (same frame counts, chapter by chapter) and
# public/<video>/timeline.json. Frames are sampled 3 a second, shrunk to 96x54 and blurred, so render noise and
# sharpness don't count; each shot's score is the median over its frames of the largest difference in any of
# 36 tiles (0-255). Prints the `top` shots (default 25), worst first, with their time in the video. Look at the
# top of the list side by side: on video 18, blank photo prints scored 11-52, shots changed on purpose 20-31,
# and ordinary shots under about 15.
import glob
import json
import subprocess
import sys

import numpy as np

W, H = 96, 54


def frames(path):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vf", f"fps=3,scale={W}:{H}:flags=area,gblur=sigma=2",
                          "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    d = np.frombuffer(p.stdout.read(), np.uint8)
    p.wait()
    return d.reshape(-1, H, W, 3).astype(np.float32)


def count(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return int("".join(c for c in out if c.isdigit()))


def main():
    video = sys.argv[1]
    top = int(sys.argv[2]) if len(sys.argv) > 2 else 25
    tl = json.load(open(f"public/{video}/timeline.json", encoding="utf-8"))
    fps = tl["fps"]
    step = fps // 3
    samples = []          # (video frame, largest tile difference)
    start = 0
    for full in sorted(glob.glob(f"out/{video}/full/ch[0-9][0-9].mp4")):
        ch = full[-8:-4]
        a, b = frames(f"out/{video}/previs/{ch}.mp4"), frames(full)
        n = min(len(a), len(b))
        if abs(len(a) - len(b)) > 1:
            print(f"{ch}: previs has {len(a)} samples, full size {len(b)}: different lengths")
        d = np.abs(a[:n] - b[:n]).mean(axis=3)
        tiles = d.reshape(n, 6, H // 6, 6, W // 6).mean(axis=(2, 4)).reshape(n, -1).max(axis=1)
        samples += [(start + k * step, float(tiles[k])) for k in range(n)]
        start += count(full)
    rows = []
    for s in tl["shots"]:
        a, b = s["from"], s["from"] + s["durationInFrames"]
        v = [m for g, m in samples if a <= g < b]
        if v:
            rows.append((float(np.median(v)), float(np.max(v)), s.get("n"), a, s.get("visual", "")[:70]))
    rows.sort(reverse=True)
    print(f"{video}: {len(rows)} shots, {start} frames")
    for med, mx, n, a, visual in rows[:top]:
        sec = a // fps
        print(f"{med:5.1f} (max {mx:5.1f})  shot {n}  {sec // 60}:{sec % 60:02d}  {visual}".encode("ascii", "replace").decode())


main()
