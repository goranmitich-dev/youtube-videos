#!/usr/bin/env python3
"""Find shimmer that flicker-check.py misses (z-fighting, coplanar faces).

Counts "flip" pixels: a pixel that changes by more than 25 levels and changes back
within three frames. Reports max and mean per frame for a 90-frame clip at each start
frame, and with --heat writes a PNG per clip with the flipping pixels in red.

  python3 scripts/zfight-check.py out/video.mp4 740 2190 9685 [--heat outdir]

A clean 3D shot scores a mean of about 15-40. Hits on swaying palms or window grids
under a moving camera are normal motion; red patches on flat surfaces (a deck, a floor,
a slab) mean two faces share a plane.
"""
import subprocess, sys, os
import numpy as np

W, H, N = 960, 540, 90


def frames(path, start):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(start / 30), '-i', path, '-frames:v', str(N),
                          '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(int)


def main():
    args = sys.argv[1:]
    heat = None
    if '--heat' in args:
        i = args.index('--heat'); heat = args[i + 1]; del args[i:i + 2]
        os.makedirs(heat, exist_ok=True)
    path, starts = args[0], [int(a) for a in args[1:]]
    for s in starts:
        a = frames(path, s)
        acc = np.zeros((H, W))
        counts = []
        for i in range(1, len(a) - 1):
            m = (abs(a[i] - a[i - 1]) > 25) & (abs(a[i + 1] - a[i]) > 25) & (abs(a[i + 1] - a[i - 1]) < 8)
            counts.append(int(m.sum())); acc += m
        print(f'{s}: max {max(counts)}  mean {sum(counts) / len(counts):.1f}')
        if heat:
            from PIL import Image
            rgb = np.stack([a[len(a) // 2] // 2] * 3, -1).astype(np.uint8)
            rgb[acc > 0] = [255, 0, 0]
            Image.fromarray(rgb).save(os.path.join(heat, f'zfight-{s}.png'))


if __name__ == '__main__':
    main()
