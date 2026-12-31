"""Titan (video 15, photoreal remake), set LAB: New Glenn's approved test lab with the Titan pressure hull in it.

The room and its running equipment are New Glenn's (engine.build_room, engine_lab.dress_lab), without the engine, its
stand, the flame pit, the old engines, the crane chain, the ladder and the data cart. The hull is in hull.py, the
monitoring rack, test chamber, gauge, ring light and plot screens in lab_parts.py (read their docstrings for the API).

Build one state and render its stills (desktop, Git Bash, from the repo root):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/titan/lab.py -- out/titan/r3d/sets/lab_hull.blend --state HULL
  "$B" -b -t 5 out/titan/r3d/sets/lab_hull.blend -P blender/render.py -- --out out/titan/r3d/sets/lab_hull --frames 0,1,2 --scale 50 --samples 32 --overwrite

(With the stills pod up: bash blender/titan/podrender.sh <blend> <outdir> 0,1,2 100 48 in place of the last command.)

In a chapter:
    import lab, hull
    L = lab.build_lab("HULL")          # -> dict: "M" materials, "col" collection, "room", "lights", and the state's subject
    cam = lab.camera("c", target, az, dist, height, lens=50, fstop=4)     # an e2f.Rig (az 0 = camera on +X, 90 = on -Y)
or piece by piece: M = lab.materials(); lab.build_room(col, M); lab.light_lab(col, "HULL"); hull.build_hull("hull", col, M).
Every builder takes a position, so one scene can hold several subjects (show and hide them with seq.only()).

Where things are (meters; the floor is z = 0; the back wall is y = 8, the usual camera is on the -Y, +X side):
  BAY (0, 0)            the painted square (x +-4.6, y -3.4..4.5) where every large subject stands
  hull axis             along X through (0, 0, hull.AXIS_Z = 1.15); cylinder x +-1.2, front of the window x = 2.11
  RACK (-3.5, 0.7)      the monitoring rack (SENSORS), turned RACK_YAW = 40 degrees toward the camera, 2.06 m high
  BENCH (-9, -2)        the subject bench, 2.8 x 0.95 m, top at BENCH_TOP = 0.92; a second bench with gear stands behind it
  SAMPLE_AT             middle of the wall sample's underside, on its stand on the bench
  SWISS_AT              center of the sawn-off ring, standing on the bench, its holed face toward -Y

States (the subject is in the returned dict under the name in quotes; frames are VIEWS):
  HULL      "hull"                 EXPLODED  "hull" (parts apart)     GLASS   "hull" with five empty seats, clear wall
  SENSORS   "hull", "sensors", "rack"        LAYERS  "shells"         SLICE   "slice"
  SAMPLE    "sample", "ring_light"           SWISS   "swiss"          CHAMBER "chamber" (model, gauge)
  SPHERE    "sphere"               TUBE      "tube" (in the bay), "prepreg" (on the bench)
  BENCH     "plots" (two monitors: strain against time, strain against depth)
dress_stills() shows how to drive the changing parts: four bolts, counter and lamps, dead channels, ice, red outline.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "lib"), os.path.join(HERE, "..", "newglenn"), HERE):
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import engine  # noqa: E402
import engine_lab  # noqa: E402
import engine_parts as ep  # noqa: E402
import hull  # noqa: E402
import lab_parts as lp  # noqa: E402

BENCH, BENCH_TOP = engine.BENCH, engine.BENCH_TOP
AXIS_Z = hull.AXIS_Z
RACK, RACK_YAW = (-3.5, 0.7), 40.0
SAMPLE_AT = (BENCH[0], BENCH[1] - 0.10, BENCH_TOP + 0.10)
SWISS_AT = (BENCH[0], BENCH[1], BENCH_TOP + 0.92)
PREPREG_AT = (BENCH[0] + 0.62, BENCH[1] - 0.06, BENCH_TOP)
SPHERE_Z = 1.40
CHAMBER_Z = 1.15
STATES = ("HULL", "EXPLODED", "GLASS", "SENSORS", "LAYERS", "SLICE", "SAMPLE", "SWISS", "CHAMBER", "SPHERE", "TUBE", "BENCH")
BENCH_STATES = ("SAMPLE", "SWISS", "BENCH")


def materials(glass=0.0):
    """The room's, the hull's and the equipment's materials in one dictionary."""
    M = engine.materials()
    M.update(hull.materials(glass))
    M.update(lp.part_materials())
    return M


def build_room(col, M):
    """New Glenn's lab without its engine test gear."""
    keep = (ep.build_chain, engine._ladder, engine_lab.daq_cart)
    ep.build_chain = lambda *a, **k: None
    engine._ladder = lambda *a, **k: None
    engine_lab.daq_cart = lambda *a, **k: None
    try:
        out = engine.build_room(col, M, pit=False, old_engines=False)
    finally:
        ep.build_chain, engine._ladder, engine_lab.daq_cart = keep
    ep.build_bench(col, M, BENCH, lamp=False)
    return out


def light_lab(col, state="HULL"):
    """The room's washes plus the lights of a state; returns {name: light object}. The lamps are never seen directly."""
    A = {}

    def area(name, loc, aim, size, power, color=(1.0, 0.95, 0.88), spread=None):
        o = e2f.area_light(name, loc, aim, size, power, color, col, spread)
        o.visible_camera = False
        A[name] = o
        return o

    cool, warm = (0.78, 0.88, 1.0), (1.0, 0.93, 0.84)
    area("wall_wash", (0.0, 6.0, 8.2), (0.0, 8.0, 3.0), (20.0, 0.8), 330, cool)
    area("wall_wash_left", (-13.0, 6.0, 8.2), (-13.0, 8.0, 3.0), (10.0, 0.8), 200, cool)
    area("room_soft", (-4.0, -2.0, 8.6), (-4.0, 0.0, 0.0), (14.0, 6.0), 230, (0.95, 0.97, 1.0))
    if state in BENCH_STATES:
        b = Vector((BENCH[0], BENCH[1], BENCH_TOP + 0.3))
        z = 0.6 if state == "SWISS" else 0.0
        k = {"SAMPLE": 0.55, "SWISS": 1.5, "BENCH": 0.8}[state]
        area("bench_key", (b.x + 1.9, b.y - 2.4, b.z + 1.7 + z), b + Vector((0, 0, z)), (1.4, 1.4), 120 * k)
        area("bench_rim", (b.x - 2.4, b.y + 2.8, b.z + 2.2), b + Vector((0, 0, z)), (2.4, 0.8), 150 * k, cool)
        area("bench_top", (b.x, b.y, b.z + 2.6), b, (1.6, 0.6), 60 * k)
        return A
    C = Vector((0.0, 0.0, AXIS_Z))
    k = {"GLASS": 0.75, "SPHERE": 0.7, "SENSORS": 0.8, "CHAMBER": 0.9}.get(state, 1.0)
    area("key", (3.6, -5.2, 4.6), C, (4.0, 2.4), 620 * k, warm)
    area("rim", (-2.5, 5.0, 4.2), C, (5.0, 1.0), 950 * k, cool)
    area("front", (6.0, 1.8, 2.6), (hull.POLE_X, 0, AXIS_Z), (2.0, 2.0), 75 * k, (1.0, 0.96, 0.92))
    area("top", (0.0, -0.4, 6.0), C, (4.5, 0.7), 240 * k, (0.96, 0.98, 1.0))
    if state == "SLICE":
        area("slice_face", (3.4, -1.6, 2.4), C, (1.4, 1.4), 90, (1.0, 0.97, 0.94))
    if state == "GLASS":
        area("inside", (0.0, 0.0, AXIS_Z + 0.62), (0.0, 0.0, 0.0), (1.9, 0.10), 26, (0.92, 0.96, 1.0))
    if state == "CHAMBER":
        area("in_vessel", (0.0, -0.30, CHAMBER_Z + 0.40), (0.0, 0.05, CHAMBER_Z - 0.1), (1.5, 0.06), 16, (0.75, 0.90, 1.0))
    return A


def build_lab(state="HULL"):
    """Build a whole state into the current scene; see the module docstring for what comes back."""
    if state not in STATES:
        raise SystemExit(f"unknown state {state}: {STATES}")
    col = e2f.collection("lab_set")
    M = materials(1.0 if state == "GLASS" else 0.0)
    out = {"M": M, "col": col, "room": build_room(col, M), "lights": light_lab(col, state)}
    if state in ("HULL", "EXPLODED", "GLASS", "SENSORS"):
        h = out["hull"] = hull.build_hull("hull", col, M, seats=state == "GLASS")
        if state == "EXPLODED":
            for end in (h["front"], h["rear"]):
                hull.explode_end(end, ring=0.32, dome=0.72, bolts=0.24, window=0.30)
        if state == "SENSORS":
            R = out["rack"] = lp.build_monitor_rack(col, M, (*RACK, 0.0), RACK_YAW, count=12)
            out["sensors"] = hull.build_sensors("sensors", col, M, rack_at=R["cable_in"])
            for key in [f"h_ac_{k}" for k in range(1, 9)] + [f"h_sg_{k}" for k in range(1, 17)]:
                hull.val(M[key]).default_value = 1.0
    elif state == "LAYERS":
        s = out["shells"] = hull.build_shells("shell", col, M, apart=0.30)
        hull.build_cradles("shell_cradle", col, M, (-0.60, 0, AXIS_Z), xs=(-0.80, 0.80))
        hull.val(M["h_shell_4"], "cure").default_value = 0.6          # a sample of the curing glow
        s["films"][3].scale.x = 0.16
    elif state == "SLICE":
        s = out["slice"] = hull.build_slice("slice", col, M)
        for k in s["bow"]:
            k.value = 0.8
        hull.val(M["h_gap"]).default_value = 0.9
    elif state == "SAMPLE":
        S = out["sample"] = hull.build_sample("sample", col, M, SAMPLE_AT)
        aim = (SAMPLE_AT[0], SAMPLE_AT[1] - 0.03, SAMPLE_AT[2] + hull.SAMPLE_H)
        out["ring_light"] = lp.build_ring_light("ringlight", col, M, (aim[0] + 0.02, aim[1] - 0.14, aim[2] + 0.42), aim, r=0.16, power=7.0,
                                               foot=(SAMPLE_AT[0] + 0.02, SAMPLE_AT[1] + 0.30, BENCH_TOP))
    elif state == "SWISS":
        out["swiss"] = hull.build_swiss("swiss", col, M, SWISS_AT, cradle_top=BENCH_TOP)
    elif state == "CHAMBER":
        out["chamber"] = lp.build_chamber("chamber", col, M, (0, 0, CHAMBER_Z), value=4200)
    elif state == "SPHERE":
        out["sphere"] = hull.build_sphere("sphere", col, M, (0, 0, SPHERE_Z), az=38, arrows=30)
        for a in out["sphere"]["arrows"]:
            e2f.visible(a, 1, 2)
    elif state == "TUBE":
        out["tube"] = hull.build_tube("tube", col, M)
        out["prepreg"] = hull.build_prepreg("prepreg", col, M, PREPREG_AT)
        for name, loc, size, p, c in (("roll_key", (-7.2, -4.3, 2.9), (1.4, 1.4), 90, (1.0, 0.95, 0.88)), ("roll_rim", (-11.2, 0.8, 3.0), (2.4, 0.8), 130, (0.78, 0.88, 1.0))):
            o = e2f.area_light(name, loc, (BENCH[0], BENCH[1], 1.2), size, p, c, col)
            o.visible_camera = False
            out["lights"][name] = o
    elif state == "BENCH":
        y = BENCH[1] + 0.12
        out["plots"] = [lp.build_plot_monitor("mon_time", col, M, (BENCH[0] - 0.56, y, BENCH_TOP), "scr_strain_time", yaw=6),
                        lp.build_plot_monitor("mon_depth", col, M, (BENCH[0] + 0.56, y, BENCH_TOP), "scr_strain_depth", yaw=-6)]
        P = ep.Parts()
        for x in (-0.56, 0.56):
            P.box("lab_dark", (0.40, 0.13, 0.014), (BENCH[0] + x, BENCH[1] - 0.27, BENCH_TOP + 0.007))
            for r in range(4):
                P.box("lab_mid", (0.37, 0.022, 0.006), (BENCH[0] + x, BENCH[1] - 0.225 - r * 0.030, BENCH_TOP + 0.015))
        P.finish("keyboards", col, M, bevel={"lab_dark": 0.003})
    return out


camera = engine.camera      # camera(name, target, az, dist, height, lens=35, fstop=None) -> e2f.Rig, posed at frame 0

_H = (0.0, 0.0, AXIS_Z)
_S = SAMPLE_AT
_W = SWISS_AT
_SW = (_W[0], _W[1] - 0.055, _W[2])


def _spot(x, k):
    """A point on the sample's sawn face: x along it, k = height in layers from the bottom."""
    return (_S[0] + x, _S[1] - hull.SAMPLE_D / 2, _S[2] + k * (hull.S_LAY + hull.S_FILM))


VIEWS = {
    # state: [(camera name, target, az, dist, height, lens, f-stop)]
    "HULL": [
        ("hero", (0.15, 0.0, 1.25), 58, 6.6, 0.85, 45, 5.6),
        ("dome", (1.45, 0.0, 1.20), 30, 4.1, 0.35, 50, 4.0),
        ("bolts", (1.40, -0.45, 1.62), 38, 1.55, 0.30, 50, 4.0),
        ("window", (hull.POLE_X, 0.0, AXIS_Z), 20, 1.55, 0.15, 50, 4.0),
        ("four_bolts", (1.50, 0.0, 1.15), 13, 3.9, 0.12, 45, 4.0),
    ],
    "EXPLODED": [("exploded", (0.0, 0.0, 1.30), 62, 8.6, 1.1, 42, 5.6)],
    "GLASS": [("glass", (0.05, 0.0, 1.20), 68, 6.0, 0.55, 45, 5.6), ("seats", (0.0, 0.0, 1.15), 80, 3.6, 0.35, 45, 4.0)],
    "SENSORS": [                      # the last one shows 30 hits, a yellow lamp and three dead channels
        ("sensors", (-0.75, 0.0, 1.45), 66, 7.0, 1.05, 45, 5.6),
        ("close", (0.35, -0.60, 1.65), 62, 1.9, 0.55, 50, 4.0),
        ("rack", (-3.72, 0.44, 1.86), 50, 3.6, 0.12, 42, 5.6),
    ],
    "LAYERS": [("layers", (0.15, 0.0, 1.20), 38, 6.4, 0.9, 45, 5.6), ("edges", (1.35, -0.45, 1.55), 32, 2.1, 0.45, 50, 4.0)],
    "SLICE": [("slice", (0.0, 0.0, 1.12), 18, 5.2, 0.45, 50, 4.0), ("bow", (0.175, 0.47, 1.59), -6, 1.45, 0.15, 50, 2.8)],
    "SAMPLE": [
        ("sample", (_S[0] + 0.05, _S[1], _S[2] + 0.17), 74, 1.65, 0.42, 50, 5.6),
        ("voids", _spot(-0.215, 2.0), 88, 0.24, 0.035, 60, 11),
        ("pores", _spot(-0.075, 2.5), 90, 0.24, 0.02, 60, 11),
        ("wrinkles", _spot(0.045, 4.7), 88, 0.30, 0.11, 60, 11),
        ("joints", _spot(0.235, 2.2), 74, 0.38, 0.06, 60, 11),
        ("rub", (_S[0] + 0.335, _S[1] - 0.02, _S[2] + 0.024), 55, 0.33, 0.16, 60, 11),
        ("ice", _spot(0.245, 3.1), 80, 0.22, 0.03, 60, 11),
    ],
    "SWISS": [("ring", (_W[0], _W[1], _W[2] + 0.02), 74, 4.3, 0.35, 45, 5.6), ("holes", (_W[0] + 0.50, _SW[1], _W[2] + 0.58), 76, 0.75, 0.10, 60, 8)],
    "CHAMBER": [("chamber", (0.0, 0.0, 1.55), 70, 6.1, 0.9, 45, 5.6), ("model", (0.05, -0.05, 1.18), 66, 2.6, 0.75, 45, 5.6), ("gauge", (-0.52, 0.10, 2.43), 60, 1.6, 0.0, 50, 4.0), ("outline", (0.05, -0.05, 1.18), 70, 2.9, 0.7, 45, 5.6)],
    "SPHERE": [("sphere", (0.0, 0.0, 1.22), 54, 6.7, 0.5, 50, 5.6), ("arrows", (0.0, 0.0, 1.32), 54, 6.0, 0.6, 45, 5.6)],
    "TUBE": [("tube", (0.0, 0.0, 1.20), 62, 3.9, 1.15, 50, 4.0), ("prepreg", (BENCH[0] + 0.12, BENCH[1] - 0.06, BENCH_TOP + 0.20), 108, 2.3, 0.62, 45, 4.0)],
    "BENCH": [("both", (BENCH[0], BENCH[1], BENCH_TOP + 0.42), 90, 3.0, 0.22, 42, 5.6), ("depth", (BENCH[0] + 0.56, BENCH[1] + 0.1, BENCH_TOP + 0.42), 80, 1.5, 0.05, 42, 5.6)],
}


def settings(scene):
    """The render settings the stills use (seq.start(ch, "LAB") sets the same)."""
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 32
    scene.cycles.max_bounces = 8
    e2f.world(scene, (0.006, 0.008, 0.012))


def dress_stills(state, made):
    """What changes between a state's stills (examples of driving the parts; chapters do their own)."""
    M = made["M"]

    def flip(mat, node, frame, a, b):
        s = hull.val(M[mat], node)
        e2f.key_socket(s, frame - 1, a)
        e2f.key_socket(s, frame, b)

    if state == "HULL":
        for k, b in enumerate(made["hull"]["front"]["bolts"]):
            if k not in hull.FOUR_BOLTS:
                e2f.visible(b, None, 4)
    elif state == "SENSORS":
        lp.count_steps(made["rack"], [(0, 12), (2, 30)])
        flip("sig_green", "glow", 2, 1.0, 0.0)
        flip("sig_yellow", "glow", 2, 0.0, 1.0)
        for k in (3, 5, 8):
            flip(f"ch_{k}", "live", 2, 1.0, 0.0)
    elif state == "SAMPLE":
        e2f.visible(made["sample"]["ice"], 6, None)
    elif state == "CHAMBER":
        for key in hull.MODEL_KEYS:
            flip(key, "glass", 3, 0.0, 1.0)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(os.getcwd(), "out/titan/r3d/sets/lab.blend")
    STATE = argv[argv.index("--state") + 1].upper() if "--state" in argv else "HULL"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    settings(scene)
    made = build_lab(STATE)
    dress_stills(STATE, made)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views])
