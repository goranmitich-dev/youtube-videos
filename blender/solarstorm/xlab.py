"""Solar Superstorm (video 16, photoreal remake), set LAB: New Glenn's approved test lab with the big transformer in it.

The room and its running equipment are New Glenn's (engine.build_room, engine_lab.dress_lab) without the engine, its
stand, the pit, the old engines, the crane chain, the ladder and the data cart, as on Titan. The transformer is
xfmr.py (outside) and xfmr_parts.py (inside, effects, gauge: read its docstring for the effects).

Build a state and render its stills (Git Bash, from the repo root):
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/xlab.py -- out/solarstorm/r3d/sets/xfmr/CUT.blend --state CUT
  bash blender/solarstorm/podrender.sh out/solarstorm/r3d/sets/xfmr/CUT.blend out/solarstorm/r3d/sets/xfmr/CUT 0,1,2 50 24

In a chapter:
    import xlab, xfmr_parts as xp
    L = xlab.build_xlab("CUT")         # -> {"M" room materials, "col", "room", "lights", "xfmr" (T), "gauge" (or None)}
    T = L["xfmr"]                      # every state starts at its still's look; key over it:
    xp.key_fx(T, "dc", [(10, 0), (100, 1)]); xp.run_fx(T, "dc_phase", 0, 120, 0.9)
    xp.gauge_key(L["gauge"], [(60, .74), (120, .36)])
    xlab.key_dim(L, [(0, 1.0), (60, .35)])      # the lab's lamps (each state's own level is LAMPS[state])
    cam = xlab.camera("c", target, az, dist, height, lens=45, fstop=5.6)     # az 0 = camera on +X, 90 = on -Y

The unit stands in the bay at (0, 0) at SCALE = 0.5 (a half-size unit of the same design: at full size, 7.4 m, it would
touch the crane beam): 4.5 m long, tank top 2.25 m, bushings 3.71 m. T["p"](x, y, z) turns the unit's own full-size
coordinates into room coordinates. The gauge stands at GAUGE, front left.

States: WHOLE the closed unit; CUT cut open, gold current all the way in; HOT red-hot core, lopsided ribbon, sagging gauge,
smoke; BURN scorched windings and melted joints, no current; BLOCK the blocker box in the ground lead, gold stopped under
it, clean ribbon.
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
import xfmr  # noqa: E402
import xfmr_parts as xp  # noqa: E402

SCALE = 0.5
GAUGE, GAUGE_YAW = (-1.75, -2.05, 0.0), 24.0
STATES = ("WHOLE", "CUT", "HOT", "BURN", "BLOCK")
LAMPS = {"WHOLE": 1.0, "CUT": 0.80, "HOT": 0.42, "BURN": 0.85, "BLOCK": 0.85}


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
    ep.build_bench(col, M, engine.BENCH, lamp=False)
    return out


def light_lab(col, state):
    """The room's washes and the subject's lights: {name: (light object, full power)}."""
    A = {}
    k = LAMPS[state]

    def area(name, loc, aim, size, power, color=(1.0, 0.95, 0.88), spread=None):
        o = e2f.area_light(name, loc, aim, size, power * k, color, col, spread)
        o.visible_camera = False
        A[name] = (o, power)

    cool, warm = (0.78, 0.88, 1.0), (1.0, 0.93, 0.84)
    area("wall_wash", (0.0, 6.0, 8.2), (0.0, 8.0, 3.0), (20.0, 0.8), 330, cool)
    area("wall_wash_left", (-13.0, 6.0, 8.2), (-13.0, 8.0, 3.0), (10.0, 0.8), 200, cool)
    area("room_soft", (-4.0, -2.0, 8.6), (-4.0, 0.0, 0.0), (14.0, 6.0), 230, (0.95, 0.97, 1.0))
    C = Vector((0.0, 0.0, 1.5))
    area("key", (4.4, -5.6, 5.2), C, (3.6, 2.4), 620, warm)
    area("rim", (-3.0, 4.8, 5.2), Vector((0, 0, 2.2)), (5.0, 1.0), 900, cool)
    area("end", (6.2, 1.2, 3.0), (1.9, 0.2, 1.5), (1.6, 2.2), 110, (1.0, 0.96, 0.92))
    area("top", (0.0, -0.6, 6.6), C, (4.5, 0.7), 230, (0.96, 0.98, 1.0))
    if state != "WHOLE":
        area("inside", (0.75, -1.55, 2.75), (0.7, 0.0, 1.15), (3.0, 0.25), 62, (1.0, 0.95, 0.88))
    return A


def set_dim(L, v):
    for o, p in L["lights"].values():
        o.data.energy = p * v


def key_dim(L, pts):
    """Key the lab's lamps: 1 = full."""
    for o, p in L["lights"].values():
        for f, v in pts:
            e2f.key(o.data, "energy", f, p * v)


def build_xlab(state="CUT"):
    if state not in STATES:
        raise SystemExit(f"unknown state {state}: {STATES}")
    col = e2f.collection("lab_set")
    M = engine.materials()
    L = {"M": M, "col": col, "room": build_room(col, M), "lights": light_lab(col, state), "gauge": None}
    T = L["xfmr"] = xfmr.build_transformer("xf", col, (0, 0, 0), 0.0, SCALE, cutaway=state != "WHOLE", blocker=state == "BLOCK")
    if state == "WHOLE":
        return L
    fx = {"CUT": {"dc": 1.0, "ac": 0.0}, "HOT": {"heat": 1.0, "distort": 1.0}, "BURN": {"burn": 1.0, "ac": 0.0}, "BLOCK": {"dc": 1.0}}[state]
    for k, v in fx.items():
        xp.set_fx(T, k, v)
    if state == "HOT":
        L["gauge"] = xp.build_gauge("gauge", col, T["M"], GAUGE, GAUGE_YAW, value=0.34)
    return L


camera = engine.camera      # camera(name, target, az, dist, height, lens=35, fstop=None) -> e2f.Rig, posed at frame 0

VIEWS = {
    # state: [(camera name, target, az, dist, height, lens, f-stop)]
    "WHOLE": [("hero", (-0.05, 0.0, 1.45), 60, 10.2, 0.8, 42, 5.6), ("low", (0.2, 0.0, 1.9), 42, 8.0, -1.0, 35, 5.6), ("fans", (-0.2, 0.3, 1.7), -48, 9.0, 1.2, 40, 5.6)],
    "CUT": [("hero", (0.25, 0.0, 1.20), 60, 7.8, 0.95, 45, 5.6), ("ground", (1.45, 0.0, 1.45), 34, 5.4, 0.55, 42, 4.0), ("windings", (0.70, -0.30, 1.22), 64, 3.5, 0.60, 42, 4.0),
            ("layers", (1.05, -0.15, 1.42), 58, 1.75, 0.35, 45, 4.0)],
    "HOT": [("hero", (-0.25, 0.0, 1.50), 62, 10.0, 0.75, 42, 5.6), ("core", (0.70, -0.20, 1.25), 58, 4.6, 0.55, 45, 4.0), ("ribbon", (-1.6, 0.0, 2.35), 74, 8.4, 0.2, 40, 5.6),
            ("gauge", (GAUGE[0], GAUGE[1], 1.60), 66, 2.4, 0.05, 45, 2.8)],
    "BURN": [("hero", (0.30, 0.0, 1.25), 64, 6.4, 0.75, 45, 5.6), ("marks", (0.10, -0.40, 1.55), 68, 2.3, 0.25, 45, 4.0), ("joint", (0.20, -0.41, 1.88), 72, 1.05, 0.10, 50, 4.0)],
    "BLOCK": [("hero", (0.10, 0.0, 1.50), 52, 9.8, 0.7, 42, 5.6), ("box", (1.90, 0.20, 0.90), 24, 3.4, 0.35, 45, 4.0)],
}


def settings(scene):
    """The render settings the stills use (seq.start(ch, "LAB") sets the same)."""
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 32
    scene.cycles.max_bounces = 8
    e2f.world(scene, (0.006, 0.008, 0.012))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(os.getcwd(), "out/solarstorm/r3d/sets/xfmr/lab.blend")
    STATE = argv[argv.index("--state") + 1].upper() if "--state" in argv else "CUT"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    settings(scene)
    made = build_xlab(STATE)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
