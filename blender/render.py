"""Render stills or a frame range from a built .blend, with the time per frame printed.

  blender -b <file.blend> -P blender/render.py -- --out out/pilot/stills --frames 30,120,500 --scale 50 --samples 32
  blender -b <file.blend> -P blender/render.py -- --out out/pilot/frames --range 0-669

Frames are written as f_0000.png (0-based, the same numbers as in Remotion). Frames that already
exist are skipped, so an interrupted render can be started again.
"""
import argparse
import os
import sys
import time

import bpy

p = argparse.ArgumentParser()
p.add_argument("--out", required=True)
p.add_argument("--frames", default="")
p.add_argument("--range", default="")
p.add_argument("--scale", type=int, default=100)
p.add_argument("--samples", type=int, default=0)
p.add_argument("--threshold", type=float, default=0.0)
p.add_argument("--engine", default="")
p.add_argument("--device", default="", help="CPU, GPU or BOTH (Cycles); GPU uses OptiX, else CUDA, else oneAPI")
p.add_argument("--overwrite", action="store_true")
a = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])

scene = bpy.context.scene
scene.render.resolution_percentage = a.scale
if a.engine:
    scene.render.engine = a.engine
if a.samples:
    scene.cycles.samples = a.samples
if a.threshold:
    scene.cycles.adaptive_threshold = a.threshold

if a.device and a.device != "CPU":
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "ONEAPI"):
        try:
            prefs.compute_device_type = backend
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == backend for d in prefs.devices):
            break
    print("BACKEND", prefs.compute_device_type, flush=True)
    for d in prefs.devices:
        d.use = d.type != "CPU" or a.device == "BOTH"
    scene.cycles.device = "GPU"
    try:
        scene.cycles.denoising_use_gpu = True
    except AttributeError:
        pass
    print("DEVICES", [(d.name, d.use) for d in prefs.devices], flush=True)

if a.range:
    lo, hi = (int(x) for x in a.range.split("-"))
    frames = list(range(lo, hi + 1))
else:
    frames = [int(x) for x in a.frames.split(",") if x]

os.makedirs(a.out, exist_ok=True)
t_all = time.time()
done = 0
for f in frames:
    path = os.path.join(os.path.abspath(a.out), f"f_{f:04d}.png")
    if os.path.exists(path) and not a.overwrite:
        continue
    scene.frame_set(f)
    scene.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    done += 1
    print(f"FRAME {f} {time.time() - t:.1f}s", flush=True)
total = time.time() - t_all
if done:
    print(f"DONE {done} frames in {total:.0f}s = {total / done:.1f} s/frame at {a.scale}% {scene.render.engine}", flush=True)
