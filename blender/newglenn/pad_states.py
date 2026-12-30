"""New Glenn (video 18), set PAD: the states of the launch complex and their camera views, for the set sheet and
for the sequence builds.

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/pad_states.py -- out/newglenn/pad2_night.blend --state NIGHT
  "$B" -b out/newglenn/pad2_night.blend -P blender/render.py -- --out out/newglenn/sets/pad2_night --frames 0,1,2 --scale 50 --samples 32

States: DAY, ROLLOUT (the rocket lying on the transporter-erector on the road), DUSK (the lift), NIGHT, HOTFIRE,
FIREBALL (the explosion seen from far across the water), AFTER (with the lost machines as glowing outlines),
REBUILD (the crane method), HANGAR (roof cut away). Each state's .blend has one camera per frame, in the order of
its VIEWS list. pad.py holds the complex itself, pad_fx.py the effects and the state dressing.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import pad_fx as FX  # noqa: E402
from pad_fx import (after_smoke, billows, bloom, dressing, fireball, ghostify, ghosts, glow_ball, hangar_inside, haze, hotfire,  # noqa: E402,F401
                    mat_billow, mat_ghost, mat_glow, mat_smoke, mat_volume, night_vapor, rebuild, smoke_plume, volume_box)

DECK_Z, R = P.DECK_Z, P.R
HX = P.HANGAR_X

# ----------------------------------------------------------------------------- views

# state: (build options, [(camera name, target, az, dist, height, lens, fstop)])
# az 0 puts the camera on +X looking at -X; negative az swings it toward +Y (the land side).
VIEWS = {
    "DAY": (dict(te="back"), [("aerial", (20, 0, 36), -124, 560, 215, 35, None), ("ground", (0, 0, 50), -82, 290, -43, 32, None),
                              ("apron", (-5, 0, 40), -52, 132, -36, 21, None)]),
    "ROLLOUT": (dict(te="rollout"), [("rollout", (250, 0, 12), -153, 150, -5, 40, None)]),
    "DUSK": (dict(te="raise"), [("raise", (26, 0, 34), -74, 175, -31, 30, None), ("hinge", (22, 0, 9), -58, 52, 2.5, 35, None)]),
    "NIGHT": (dict(te="back"), [("hero", (2, 0, 50), -76, 158, -48.4, 22, None), ("engines", (0.0, 0.3, 4.6), 82, 6.2, -7.4, 16, None),
                                ("holddown", (0, 0, DECK_Z + 1.5), -75, 10.6, 0.2, 26, 4.0)]),
    "HOTFIRE": (dict(te="back"), [("wide", (0, -40, 48), -62, 330, -44, 28, None), ("close", (0, -1, -1.0), 68.2, 32.3, 6.5, 24, None)]),
    "FIREBALL": (dict(te="back", rocket=False), [("water", (0, 0, 190), 104, 2700, -186, 45, None)]),
    "AFTER": (dict(te="upright", rocket=False, lightning=False, erector=False), [("aerial", (0, 0, 40), -124, 470, 190, 35, None), ("low", (0, 0, 40), -80, 235, -37, 28, None)]),
    "REBUILD": (dict(te="upright", rocket=False, lightning=False, erector=False), [("crane", (34, 10, 40), -76, 125, -36, 24, None), ("lift", (-58, 46, 60), -40, 170, -56, 28, None)]),
    "HANGAR": (dict(te="back", hangar_roof=False), [("inside", (HX + 60, 0, 4), 141.7, 121, 62, 30, None), ("floor", (HX + 70, -4, 6), -174.7, 64.3, -3.6, 30, None)]),
}

BASE = {"HOTFIRE": "NIGHT", "FIREBALL": "NIGHT", "REBUILD": "DAY", "HANGAR": "DUSK", "ROLLOUT": "DAY"}


def build(state):
    """Build one state into a fresh scene, with a camera per view. Returns (scene, pad)."""
    opts, views = VIEWS[state]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24
    base = BASE.get(state, state)
    pad = P.build_pad(base, **opts)
    col = pad["col"]
    dressing(pad, night=base == "NIGHT")
    if state == "REBUILD":
        P.sky(scene, 7.0, 285, 0.36, clouds=1.0, cover=0.5, cloud_lit=(1.6, 1.0, 0.6), cloud_dark=(0.28, 0.28, 0.36))
    elif state == "FIREBALL":
        P.night_sky(scene, (0.004, 0.006, 0.014), stars=0.6, clouds=0.0)
        P.practicals(pad, 1.0)
    elif state == "HANGAR":
        P.sky(scene, 1.0, 255, 0.22, clouds=1.0, cover=0.5, cloud_lit=(0.9, 0.42, 0.24), cloud_dark=(0.16, 0.14, 0.20))
        P.practicals(pad, 0.6)
    else:
        P.light_state(scene, base, pad)
    if state in ("DAY", "ROLLOUT", "DUSK", "REBUILD", "HANGAR"):
        haze(col, 0.00007, (0.75, 0.84, 1.0))
    if state == "AFTER":
        haze(col, 0.00011, (0.80, 0.84, 0.95))
    if state in ("NIGHT", "HOTFIRE"):
        haze(col, 0.00055, (0.85, 0.9, 1.0))
        night_vapor(pad)
    if state == "HOTFIRE":
        hotfire(pad)
    if state == "FIREBALL":
        haze(col, 0.00003, (0.9, 0.9, 1.0))
        fireball(pad)
        FX.cloud_deck(col, color=(0.05, 0.05, 0.055), glow_at=(0.0, 0.0), glow=1.0, reach=400.0, glow_color=(1.0, 0.32, 0.07))
        name, target, az, dist, height = views[0][:5]
        cam = (target[0] + dist * math.cos(math.radians(az)), target[1] - dist * math.sin(math.radians(az)))
        FX.far_shore(col, cam, (0.0, 0.0), pad["M"])
    if state == "AFTER":
        after_smoke(pad)
        ghosts(pad)
    if state == "REBUILD":
        rebuild(pad)
    if state == "HANGAR":
        hangar_inside(pad, lid_frames=(1,))
    bloom(scene)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, P.camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    return scene, pad


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "pad_states.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "NIGHT"
    build(STATE)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in VIEWS[STATE][1]])
