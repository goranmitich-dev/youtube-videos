"""New Glenn (video 18), set ENGINE: a dark workshop with one rocket engine on a stand. Sizes are in meters.

Build one state and render its stills (desktop, Git Bash, from the repo root):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/engine.py -- out/newglenn/engine_hero.blend --state HERO
  "$B" -b out/newglenn/engine_hero.blend -P blender/render.py -- --out out/newglenn/sets/engine_hero --frames 0,1 --scale 50 --samples 32 --overwrite

Every state, with the frames it has (the .blend and the stills folder are named after the state in lower case):
  for S in HERO:0,1 FIRING:0 CUTAWAY:0,1,2,3 CLUSTER:0 CLUSTER_DARK:0 VALVE:0,1,2,3 PROPS:0,1,2,3,4; do
    n=$(echo "${S%%:*}" | tr A-Z a-z)
    "$B" -b --factory-startup -P blender/newglenn/engine.py -- out/newglenn/engine_$n.blend --state "${S%%:*}"
    "$B" -b out/newglenn/engine_$n.blend -P blender/render.py -- --out out/newglenn/sets/engine_$n --frames "${S##*:}" --scale 50 --samples 32 --overwrite
  done
The sheet of all stills (3 columns, 1920 wide): see the ffmpeg line at the bottom of this docstring.

States (each saves a .blend with one camera per frame, so a stills sheet is just those frames; see VIEWS):
  HERO          the engine on its stand: 0 three-quarter, 1 the powerhead closer
  FIRING        the same with the plume lit: 0 three-quarter
  CUTAWAY       glass shell, glowing flow paths: 0 whole engine, 1 inside the preburner, 2 turbine, shaft and pumps,
                3 the oxygen line and its valve
  CLUSTER       seven bells from below, lit: 0        CLUSTER_DARK: the same unlit, an amber ring on one bell
  VALVE         the main oxygen valve on the bench: 0 whole with its tags, 1 exploded, 2 cut open with oxygen
                running through, 3 cut and frosted, close on the tag
  PROPS         0 bolt in the hot jet, 1 chain with a glowing link, 2 the row of old engines, 3 the engine-bay
                cutaway with the frosted line, 4 two valves, one with a green tag

Everything is our own generic design: an oxygen-rich staged-combustion methane engine that is NOT a copy of the
BE-4 (a bell nozzle, a main chamber, and beside it one vertical shaft carrying the fuel pump, the oxygen pump and the
turbine, with a small preburner on top). No logos; the only lettering is the tags and labels named in the storyboard.
Flow colors: fuel green, liquid oxygen blue, hot oxygen-rich gas orange-white.

For the sequence builds: import build_room, light_room, build_stand, build_engine, build_plume, build_cluster and
materials from this file, and build_valve, paper_tag, build_bench, build_bolt_jet, build_chain, build_bay, label from
engine_parts.py (this set does not import pad.py).
  - glass shell: materials(glass=True), or keyframe the Value node "glass" in the materials listed in SHELL_KEYS
  - moving beads: keyframe the Value node "phase" (meters) in the flow_fuel / flow_lox / flow_hot / flow_valve materials
  - frost: keyframe the Value node "frost" in the valve's and the bay's materials ("mats" in what they return)
  - plume and glows: the Value node "power" in the plume_* / glow_* / cl_* / jet materials
  - exploded valve: build_valve(explode=0) and move the empties in "parts" by the vectors in "offsets"
  - labels in VIEWS are placement examples for the stills; the sequence builds place their own

Sheet (after the loop above):
  T=out/newglenn/sets/engine_sheet_tiles; mkdir -p $T; i=0
  for f in hero/f_0000 hero/f_0001 firing/f_0000 cluster/f_0000 cluster_dark/f_0000 cutaway/f_0000 cutaway/f_0001 \
           cutaway/f_0002 cutaway/f_0003 valve/f_0000 valve/f_0001 valve/f_0002 valve/f_0003 props/f_0000 props/f_0001 \
           props/f_0002 props/f_0003 props/f_0004; do cp out/newglenn/sets/engine_$f.png $T/$(printf %02d $i).png; i=$((i+1)); done
  ffmpeg -y -start_number 0 -i $T/%02d.png -vf "scale=640:360,tile=3x6" -frames:v 1 out/newglenn/sets/engine_sheet.png
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import engine_parts as ep  # noqa: E402
from engine_parts import PI, Parts, axis_lathe, circle, fillet, flow_tube, point_light, spot  # noqa: E402

ROOM = (-32.0, 14.0, -16.0, 8.0, 9.0)      # X0, X1, Y0, Y1, height
EXIT_Z = 2.2                               # the nozzle exit plane above the floor (the engine hangs over a flame pit)
Z_T, R_T, R_E = 2.05, 0.21, 0.95           # throat height above the exit plane, throat and exit radius
Z_C0, Z_C1, R_C = 2.38, 2.80, 0.33         # main chamber: start and end of the cylinder, radius
Z_MAN = 1.27                               # fuel manifold ring on the nozzle
Z_TOP = 3.90                               # top of the engine's mount plate
TPX = 1.15                                 # the turbopump shaft stands this far to the +X side of the engine axis
BENCH = (-9.0, -2.0)                       # the bench for the valve and the small props
BENCH_TOP = 0.92
CHAIN_TOP = (-6.0, 3.2, 7.3)
SHELL_KEYS = ("nozzle", "nozzle_ext", "nozzle_in", "housing", "hot", "pipe")
Z = (0, 0, 1)

# flow paths, in the engine's own coordinates (origin at the middle of the exit plane)
LOX_FEED = [(TPX + 0.22, 0.50, 3.98), (TPX + 0.22, 0.50, 2.765), (TPX + 0.03, 0.20, 2.765)]
FUEL_FEED = [(TPX - 0.27, 0.52, 3.98), (TPX - 0.27, 0.52, 1.97), (TPX, 0.0, 1.97), (TPX, 0.0, 2.21)]
LOX_OUT = [(TPX + 0.29, 0.0, 2.98), (TPX + 0.52, 0.0, 2.98), (TPX + 0.52, 0.0, 3.74), (TPX + 0.17, 0.0, 3.74)]
FUEL_OUT = [(TPX, -0.27, 2.40), (TPX, -0.56, 2.40), (TPX, -0.56, Z_MAN), (0.665, -0.324, Z_MAN)]
PB_FUEL = [(TPX, -0.44, 2.40), (0.73, -0.44, 2.40), (0.73, -0.44, 3.74), (TPX - 0.13, -0.13, 3.74)]
HOT_DUCT = [(TPX - 0.31, 0.0, 3.23), (0.62, 0.0, 3.23), (0.34, 0.0, 3.02)]
VALVE_AT = (TPX + 0.52, 0.0, 3.36)
VALVE_SCALE = 0.72


# ----------------------------------------------------------------------------- materials


def materials(glass=False):
    g = 1.0 if glass else 0.0
    em = lambda name, color, s: e2f.mat_emission(name, color, s)[0]  # noqa: E731
    M = {
        # the room
        "floor": e2f.mat_concrete(),
        "wall": e2f.mat_plain("wall", (0.018, 0.026, 0.050), rough=0.65),
        "band": e2f.mat_plain("band", (0.05, 0.05, 0.055), rough=0.5),
        "ceiling": e2f.mat_plain("ceiling", (0.02, 0.02, 0.022), rough=0.8),
        "pit": e2f.mat_plain("pit", (0.022, 0.021, 0.020), rough=0.9),
        "fixture": e2f.mat_plain("fixture", (0.6, 0.6, 0.58), rough=0.5),
        "tube_light": em("tube_light", (1.0, 0.97, 0.92), 5.0),
        "tube_dim": em("tube_dim", (1.0, 0.97, 0.92), 0.5),
        "steel": e2f.mat_metal("steel", (0.25, 0.25, 0.26), rough=0.38, aniso=0.0),
        "bright": e2f.mat_metal("bright", (0.56, 0.56, 0.57), rough=0.24, aniso=0.0),
        "bolt": e2f.mat_metal("bolt", (0.44, 0.44, 0.45), rough=0.3, aniso=0.0),
        "alu": e2f.mat_metal("alu", (0.60, 0.60, 0.61), rough=0.36, aniso=0.0),
        "tube": e2f.mat_metal("tube", (0.50, 0.33, 0.16), rough=0.3, aniso=0.0),
        "boxgray": e2f.mat_paint("boxgray", (0.10, 0.11, 0.115), rough=0.45, wear=0.6),
        "stand": ep.mat_struct("stand", (0.030, 0.050, 0.085)),
        "yellow": ep.mat_struct("yellow", (0.40, 0.235, 0.015)),
        "cart": e2f.mat_paint("cart", (0.30, 0.03, 0.02), wear=0.3),
        "drum_blue": e2f.mat_paint("drum_blue", (0.03, 0.10, 0.28), wear=0.8),
        "drum_orange": e2f.mat_paint("drum_orange", (0.62, 0.13, 0.008)),
        "crate": e2f.mat_plain("crate", (0.17, 0.11, 0.06), rough=0.7),
        "bench_top": ep.mat_wood("bench_top"),
        "rubber": e2f.mat_plain("rubber", (0.012, 0.012, 0.012), rough=0.8),
        "pipe_fac": e2f.mat_metal("pipe_fac", (0.40, 0.40, 0.41), rough=0.3, aniso=0.0),
        "gauge_face": e2f.mat_plain("gauge_face", (0.50, 0.49, 0.45), rough=0.5),
        "gauge_ink": e2f.mat_plain("gauge_ink", (0.01, 0.01, 0.01), rough=0.5),
        "needle": e2f.mat_plain("needle", (0.55, 0.03, 0.02), rough=0.4, emission=0.3),
        "lamp_shade": e2f.mat_paint("lamp_shade", (0.02, 0.07, 0.05), wear=0.5),
        "lamp_bulb": em("lamp_bulb", (1.0, 0.85, 0.62), 40.0),
        # the engine (the shell keys turn to glass)
        "nozzle": ep.ghostable(ep.mat_ribbed("nozzle", (0.58, 0.29, 0.14)), g),
        "nozzle_ext": ep.ghostable(ep.mat_ribbed("nozzle_ext", (0.21, 0.18, 0.16), rough=0.38, bump=0.45), g),
        "nozzle_in": ep.ghostable(e2f.mat_plain("nozzle_in", (0.06, 0.045, 0.04), rough=0.5, metallic=0.8), g),
        "housing": ep.ghostable(ep.mat_cast("housing", (0.37, 0.36, 0.35)), g),
        "hot": ep.ghostable(ep.mat_heat("hot"), g),
        "pipe": ep.ghostable(e2f.mat_metal("pipe", (0.47, 0.47, 0.48), rough=0.26, aniso=0.0), g),
        "rotor": e2f.mat_metal("rotor", (0.64, 0.63, 0.60), rough=0.2, aniso=0.0),
        "rotor_hot": e2f.mat_metal("rotor_hot", (0.64, 0.43, 0.20), rough=0.25, aniso=0.0),
        # flows: fuel green, liquid oxygen blue, hot oxygen-rich gas orange-white
        "flow_fuel": ep.mat_flow("flow_fuel", (0.04, 1.0, 0.20)),
        "flow_lox": ep.mat_flow("flow_lox", (0.06, 0.36, 1.0)),
        "flow_hot": ep.mat_flow("flow_hot", (1.0, 0.36, 0.05), hot=(1.0, 0.90, 0.65), whiten=0.6),
        "glow_hot": ep.mat_flame("glow_hot", (1.0, 0.45, 0.10), 1.1, length=100.0, fade=(0.9, 1.0)),
        "glow_white": ep.mat_flame("glow_white", (1.0, 0.72, 0.42), 2.6, length=100.0, fade=(0.9, 1.0), face_pow=2.5),
        "glow_flame": ep.mat_flame("glow_flame", (1.0, 0.40, 0.09), 1.9, length=2.6, face_pow=1.5, tip=(0.22, 0.42, 1.0)),
        # the plume
        "plume_sheath": ep.mat_flame("plume_sheath", (0.16, 0.36, 1.0), 1.8, length=6.0, face_pow=1.2, fade=(0.0, 1.0), tip=(0.55, 0.32, 0.85)),
        "plume_mid": ep.mat_flame("plume_mid", (0.32, 0.52, 1.0), 3.8, length=6.0, face_pow=2.0, fade=(0.0, 0.95)),
        "plume_core": ep.mat_flame("plume_core", (0.62, 0.80, 1.0), 11.0, length=6.0, face_pow=2.2, fade=(0.0, 0.9)),
        "nozzle_glow": ep.mat_flame("nozzle_glow", (0.50, 0.68, 1.0), 1.4, length=100.0, fade=(0.9, 1.0)),
        # props
        "chain": ep.mat_cast("chain", (0.21, 0.20, 0.19), rough=0.5),
        "chain_hot": em("chain_hot", (1.0, 0.22, 0.02), 2.6),
        "bolt_steel": e2f.mat_metal("bolt_steel", (0.42, 0.42, 0.43), rough=0.3, aniso=0.0),
        "bolt_hot": em("bolt_hot", (1.0, 0.30, 0.04), 3.0),
        "bolt_warm": e2f.mat_plain("bolt_warm", (0.45, 0.05, 0.015), rough=0.45, metallic=0.5, emission=1.2),
        "spark": em("spark", (1.0, 0.62, 0.22), 10.0),
        "jet": ep.mat_flame("jet", (1.0, 0.40, 0.10), 0.9, length=0.62, face_pow=2.2, fade=(0.0, 1.0)),
        "jet_core": ep.mat_flame("jet_core", (0.70, 0.82, 1.0), 6.0, length=0.16, face_pow=2.0, fade=(0.0, 1.0)),
        "vapor": ep.mat_vapor(),
        "hull": e2f.mat_plain("hull", (0.30, 0.30, 0.29), rough=0.45, **{"Coat Weight": 0.2}),
        "foil": e2f.mat_metal("foil", (0.72, 0.52, 0.20), rough=0.28, aniso=0.0),
        "v_cut": e2f.mat_metal("cutface", (0.62, 0.62, 0.63), rough=0.3, aniso=0.0),
        "bay_flame": ep.mat_flame("bay_flame", (0.45, 0.62, 1.0), 5.0, length=1.5, face_pow=1.6, fade=(0.0, 1.0)),
        "ring_amber": em("ring_amber", (1.0, 0.50, 0.05), 7.0),
        "cl_glow": ep.mat_flame("cl_glow", (0.30, 0.50, 1.0), 1.5, length=100.0, fade=(0.9, 1.0), radial=0.97),
        "cl_flame": ep.mat_flame("cl_flame", (0.14, 0.30, 1.0), 0.10, length=2.2, face_pow=1.2),
        "cl_core": ep.mat_flame("cl_core", (0.62, 0.80, 1.0), 0.9, length=100.0, fade=(0.9, 1.0), face_pow=2.0),
        "flow_valve": ep.mat_flow("flow_valve", (0.06, 0.36, 1.0), base=0.55, peak=2.0, spacing=0.16, whiten=0.04),
        "old_dark": ep.mat_dusty("old_dark", (0.11, 0.11, 0.12), rough=0.42, dust=0.5),
        "old_bell": ep.mat_dusty("old_bell", (0.34, 0.19, 0.10), rough=0.40, dust=0.5),
        "old_steel": ep.mat_dusty("old_steel", (0.22, 0.22, 0.23), rough=0.45, dust=0.55),
        "old_pipe": ep.mat_dusty("old_pipe", (0.42, 0.40, 0.36), rough=0.32, dust=0.5),
        "old_stand": ep.mat_dusty("old_stand", (0.035, 0.05, 0.04), rough=0.6, metallic=0.0, dust=0.4),
        "aft_dark": e2f.mat_plain("aft_dark", (0.030, 0.032, 0.036), rough=0.5, metallic=0.3),
    }
    return M


# ----------------------------------------------------------------------------- the engine


def bell_r(z):
    s = (Z_T - z) / Z_T
    return R_T + (R_E - R_T) * (0.25 * s + 0.75 * (1 - (1 - s) ** 2))


def inner_r(z):
    """Inside radius of the nozzle and chamber at height z above the exit plane."""
    if z <= Z_T:
        return bell_r(z)
    if z < Z_C0:
        t = (z - Z_T) / (Z_C0 - Z_T)
        return R_T + (R_C - R_T) * (0.5 - 0.5 * math.cos(PI * t))
    return R_C


def wall_t(z):
    return 0.02 + 0.03 * min(1.0, max(0.0, z / Z_T))


def outer_r(z):
    return inner_r(z) + wall_t(z)


def thrust_chamber(name, col, M, parent=None, loc=(0, 0, 0)):
    """Nozzle and main chamber as one turned part: copper-toned cooling tubes above the manifold, a darker skirt below."""
    n = 36
    zs = [Z_T * (1 - (1 - k / n) ** 1.6) for k in range(n + 1)] + [Z_T + (Z_C0 - Z_T) * k / 8 for k in range(1, 9)] + [Z_C1]
    inner = [(z, inner_r(z)) for z in zs]
    outer = [(z, outer_r(z)) for z in reversed(zs)]
    m = len(zs)
    mats = [2] * (m - 1) + [0] + [0 if (a[0] + b[0]) / 2 > Z_MAN else 1 for a, b in zip(outer, outer[1:])] + [1]
    return axis_lathe(name, inner + outer, col, [M["nozzle"], M["nozzle_ext"], M["nozzle_in"]], loc, True, 128, mats, parent)


def build_engine(col, M, loc=(0, 0, EXIT_Z), name="engine", glass=False, valve=True, clutter=None):
    """The engine, hanging from its mount plate. `loc` is the middle of the nozzle exit plane. With glass=True (and
    materials(glass=True)) the shell is see-through and the flow paths glow inside.
    Returns {"root", "chamber", "parts", "valve", "flows": {name: object}}."""
    clutter = (not glass) if clutter is None else clutter
    root = e2f.empty(name, loc, col)
    out = {"root": root, "flows": {}}
    out["chamber"] = thrust_chamber(name + "_chamber", col, M, root)
    P = Parts()
    T = Vector((TPX, 0, 0))

    # nozzle: exit stiffener, hat bands, the fuel manifold ring
    P.torus("steel", (0, 0, 0.04), Z, outer_r(0.04) + 0.022, 0.032, 128, 10)
    for z in (0.50, 0.92):
        P.torus("steel", (0, 0, z), Z, outer_r(z) + 0.012, 0.02, 128, 8)
    P.torus("pipe", (0, 0, Z_MAN), Z, outer_r(Z_MAN) + 0.05, 0.065, 128, 12)
    for z in (1.60, 1.86):
        P.torus("steel", (0, 0, z), Z, outer_r(z) + 0.010, 0.016, 96, 8)
    # chamber: throat ring with actuator lugs, the bolted injector flange, the hot-gas dome on top
    P.lathe("steel", [(2.36, 0.375), (2.36, 0.47), (2.42, 0.47), (2.42, 0.375)], seg=72)
    P.lathe("steel", [(2.78, 0.37), (2.78, 0.47), (2.86, 0.47), (2.86, 0.37)], seg=72)
    P.bolts("bolt", (0, 0, 2.82), Z, 0.43, 26, size=0.013, h=0.055)
    P.lathe("hot", [(2.86, 0), (2.86, 0.40), (3.10, 0.40), (3.19, 0.33), (3.24, 0.22), (3.24, 0)], seg=72)
    P.lathe("rotor", [(2.785, 0), (2.785, 0.322), (2.815, 0.322), (2.815, 0)], seg=64)             # main injector plate
    # thrust cone, gimbal, mount plate
    P.lathe("steel", [(3.24, 0.19), (3.24, 0.24), (3.56, 0.15), (3.56, 0.10)], seg=48)
    for k in range(8):
        a = 2 * PI * k / 8
        P.beam("steel", (0.23 * math.cos(a), 0.23 * math.sin(a), 3.25), (0.15 * math.cos(a), 0.15 * math.sin(a), 3.55), 0.018, 0.05)
    P.lathe("steel", [(3.55, 0), (3.55, 0.17), (3.61, 0.19), (3.61, 0)], seg=40)
    P.sphere("bright", (0, 0, 3.67), 0.135, 32)
    P.cyl("bright", (-0.22, 0, 3.67), (0.22, 0, 3.67), 0.035, 16)
    P.cyl("bright", (0, -0.22, 3.67), (0, 0.22, 3.67), 0.035, 16)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        P.box("steel", (0.07, 0.07, 0.22), (sx * 0.22, sy * 0.22, 3.73))
    P.lathe("steel", [(3.73, 0), (3.73, 0.17), (3.84, 0.20), (3.84, 0)], seg=40)
    P.box("steel", (0.66, 0.66, 0.06), (0, 0, Z_TOP - 0.03))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.cyl("bolt", (sx * 0.27, sy * 0.27, Z_TOP - 0.085), (sx * 0.27, sy * 0.27, Z_TOP - 0.06), 0.022, 6)
    # two gimbal actuators, on the -X and -Y sides
    for d in (Vector((-1, 0, 0)), Vector((0, -1, 0))):
        a, b = d * 0.30 + Vector((0, 0, 3.82)), d * 0.47 + Vector((0, 0, 2.40))
        mid = a + (b - a) * 0.58
        P.cyl("boxgray", a, mid, 0.042, 20)
        P.cyl("bright", mid, b, 0.02, 14)
        P.sphere("steel", a, 0.05, 14)
        P.sphere("steel", b, 0.045, 14)

    # the turbopump: one vertical shaft; from the bottom: fuel pump, oxygen pump, turbine, and the preburner on top
    P.lathe("housing", [(2.20, 0), (2.20, 0.11), (2.25, 0.13), (2.29, 0.25), (2.35, 0.28), (2.45, 0.28), (2.51, 0.25), (2.55, 0.14), (2.68, 0.14),
                        (2.68, 0.21), (2.85, 0.21), (2.88, 0.28), (2.93, 0.31), (3.03, 0.31), (3.08, 0.28), (3.11, 0.20), (3.11, 0)], T, seg=72)
    P.lathe("hot", [(3.11, 0), (3.11, 0.20), (3.16, 0.30), (3.20, 0.34), (3.26, 0.34), (3.30, 0.30), (3.32, 0.25), (3.41, 0.25), (3.45, 0.15),
                    (3.53, 0.15), (3.55, 0.19), (3.85, 0.19), (3.90, 0.15), (3.93, 0.08), (3.93, 0)], T, seg=72)
    for z, r, w, nb in ((2.555, 0.14, 0.03, 12), (2.68, 0.21, 0.03, 16), (3.11, 0.20, 0.04, 16), (3.43, 0.24, 0.035, 18), (3.54, 0.185, 0.035, 14), (3.87, 0.18, 0.03, 14)):
        P.flange("steel", T + Vector((0, 0, z)), Z, r, w=w, t=0.014, nb=nb)
    P.cyl("housing", T + Vector((0.18, 0, 2.98)), T + Vector((0.33, 0, 2.98)), 0.088, 24)                 # oxygen pump outlet
    P.cyl("housing", T + Vector((0, -0.16, 2.40)), T + Vector((0, -0.30, 2.40)), 0.082, 24)               # fuel pump outlet
    P.cyl("housing", T + Vector((0.0, 0.10, 2.765)), T + Vector((0.035, 0.235, 2.765)), 0.105, 24)        # oxygen pump inlet
    P.cyl("steel", T + Vector((0, 0, 3.93)), T + Vector((0, 0, 4.0)), 0.032, 12)                          # igniter
    P.cyl("bright", T + Vector((0, 0, 4.0)), T + Vector((0, 0, 4.03)), 0.02, 6)
    for sy in (-1, 1):   # mounts from the pump to the chamber
        P.cyl("steel", (TPX - 0.13, sy * 0.10, 2.62), (0.40, sy * 0.20, 2.83), 0.022, 12)
        P.cyl("steel", (TPX - 0.19, sy * 0.13, 3.10), (0.38, sy * 0.16, 3.02), 0.022, 12)
    # the rotor inside: shaft, two impellers, the turbine wheel, the nozzle ring above it, the preburner injector
    P.cyl("rotor", T + Vector((0, 0, 2.27)), T + Vector((0, 0, 3.385)), 0.032, 20)
    P.lathe("rotor", [(2.31, 0.032), (2.31, 0.07), (2.39, 0.185), (2.43, 0.185), (2.43, 0.032)], T, seg=48)
    P.lathe("rotor", [(2.90, 0.032), (2.90, 0.08), (2.975, 0.205), (3.015, 0.205), (3.015, 0.032)], T, seg=48)
    P.lathe("rotor", [(2.70, 0.032), (2.70, 0.05), (2.86, 0.065), (2.86, 0.032)], T, seg=32)
    for k in range(8):
        a = 2 * PI * k / 8
        for z, r0 in ((2.345, 0.12), (2.935, 0.135)):
            P.box("rotor", (0.13, 0.008, 0.07), T + Vector((r0 * math.cos(a), r0 * math.sin(a), z)), rot=(0.5, 0, a + 0.6))
    for k in range(4):
        a = 2 * PI * k / 4
        P.box("rotor", (0.09, 0.006, 0.12), T + Vector((0.085 * math.cos(a), 0.085 * math.sin(a), 2.78)), rot=(0.9, 0, a))
    P.lathe("rotor_hot", [(3.335, 0.032), (3.335, 0.175), (3.38, 0.175), (3.38, 0.032)], T, seg=64)
    P.lathe("rotor_hot", [(3.31, 0.032), (3.31, 0.07), (3.335, 0.10), (3.335, 0.032)], T, seg=32)
    for k in range(46):
        a = 2 * PI * k / 46
        P.box("rotor_hot", (0.042, 0.005, 0.045), T + Vector((0.196 * math.cos(a), 0.196 * math.sin(a), 3.357)), rot=(0.55, 0, a))
    for k in range(30):
        a = 2 * PI * (k + 0.5) / 30
        P.box("rotor", (0.042, 0.005, 0.035), T + Vector((0.196 * math.cos(a), 0.196 * math.sin(a), 3.415)), rot=(-0.6, 0, a))
    P.lathe("rotor", [(3.40, 0.0), (3.40, 0.172), (3.43, 0.172), (3.47, 0.0)], T, seg=48)
    P.lathe("rotor", [(3.845, 0), (3.845, 0.178), (3.86, 0.178), (3.86, 0)], T, seg=48)

    # pipes: feeds from above, pump outlets, the preburner's fuel line, the hot-gas duct
    P.pipe("pipe", LOX_FEED, 0.09, rb=0.16, flanges=(0.02, 0.62))
    P.pipe("pipe", FUEL_FEED, 0.085, rb=0.11, flanges=(0.02, 0.45))
    for path, r in ((LOX_FEED, 0.09), (FUEL_FEED, 0.085)):           # bellows near the top of each feed line
        for k in range(7):
            P.torus("bright", (path[0][0], path[0][1], 3.62 + 0.03 * k), Z, r + 0.012, 0.014, 40, 8)
    vz0, vz1 = VALVE_AT[2] - 0.31 * VALVE_SCALE, VALVE_AT[2] + 0.31 * VALVE_SCALE
    if valve:
        P.pipe("pipe", [LOX_OUT[0], LOX_OUT[1], (LOX_OUT[1][0], 0, vz0)], 0.07, rb=0.11, flanges=(0.05,))
        P.pipe("pipe", [(LOX_OUT[2][0], 0, vz1), LOX_OUT[2], LOX_OUT[3]], 0.07, rb=0.11, flanges=(0.97,))
    else:
        P.pipe("pipe", LOX_OUT, 0.07, rb=0.11, flanges=(0.05, 0.97))
    P.pipe("pipe", FUEL_OUT, 0.065, rb=0.12, flanges=(0.03, 0.55))
    P.pipe("pipe", PB_FUEL, 0.028, rb=0.08, seg=12, flanges=(0.12, 0.55, 0.97), fw=0.02)
    P.pipe("hot", HOT_DUCT, 0.125, rb=0.14, seg=28, flanges=(0.22,), fw=0.04)

    if clutter:   # small lines, a harness and junction boxes: what makes it read as machinery
        P.sweep("tube", fillet([(TPX, 0.0, 4.02), (TPX - 0.24, -0.20, 4.02), (0.36, -0.30, 3.40), (0.33, -0.27, 3.00)], 0.08, 5), 0.009, 8)
        P.sweep("tube", fillet([(TPX + 0.52, -0.03, 3.74), (TPX + 0.62, -0.20, 3.74), (TPX + 0.62, -0.20, 2.70), (TPX + 0.30, -0.26, 2.62)], 0.06, 5), 0.008, 8)
        ring = [Vector((0.415 * math.cos(a), 0.415 * math.sin(a), 2.62)) for a in [math.radians(100 + 5 * k) for k in range(34)]]
        P.sweep("tube", ring + fillet([ring[-1], (0.05, -0.62, 2.30), (0.10, -0.80, Z_MAN + 0.08)], 0.1, 5)[1:], 0.008, 8)
        ring = [Vector((0.44 * math.cos(a), 0.44 * math.sin(a), 2.70)) for a in [math.radians(110 + 5 * k) for k in range(40)]]
        P.sweep("bolt", ring, 0.012, 8)
        P.sweep("bolt", fillet([(-0.44, 0.02, 2.70), (-0.47, 0.02, 3.05), (-0.36, 0.0, 3.50), (-0.30, 0.0, 3.80)], 0.1, 5), 0.012, 8)
        P.box("boxgray", (0.07, 0.16, 0.20), (-0.445, 0.0, 3.02))
        P.box("boxgray", (0.12, 0.06, 0.10), (0.10, -0.445, 3.00))
        P.sweep("tube", fillet([(0.10, -0.46, 2.95), (0.10, -0.50, 2.50), (0.0, -0.40, 2.10), (0.0, -0.33, 1.95)], 0.08, 5), 0.007, 8)
        for a in (20, 140, 200, 250, 310):   # sensor bosses on the manifold and chamber
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            P.cyl("bright", (0.40 * c, 0.40 * s, 2.55), (0.46 * c, 0.46 * s, 2.55), 0.014, 8)
    out["parts"] = P.finish(name, col, M, parent=root)

    if valve:
        rot = Matrix(((0, -1, 0), (0, 0, -1), (1, 0, 0))).to_euler()      # valve X -> up, stem -> toward -Y
        out["valve"] = ep.build_valve(name + "_valve", col, M, VALVE_AT, VALVE_SCALE, rot, parent=root)
    if glass:
        out["flows"] = build_flows(col, M, root, name)
    return out


def build_flows(col, M, root, name="engine"):
    """The glowing flow paths inside the glass engine. Fuel green, liquid oxygen blue, hot oxygen-rich gas orange-white."""
    F = {}
    T = Vector((TPX, 0, 0))

    def tube(key, pts, r, mat, rb=None, seg=10):
        F[key] = flow_tube(f"{name}_flow_{key}", fillet(pts, rb) if rb else pts, r, col, M[mat], seg, parent=root)

    # liquid oxygen: down the feed line, around the pump, up through the valve into the top of the preburner
    tube("lox_feed", LOX_FEED, 0.055, "flow_lox", 0.16)
    tube("lox_pump", circle(T + Vector((0, 0, 2.98)), 0.27, Z, 48), 0.024, "flow_lox")
    tube("lox_out", [(TPX + 0.24, 0, 2.98)] + LOX_OUT[1:3] + [(TPX + 0.02, 0, 3.74)], 0.044, "flow_lox", 0.11)
    # fuel: down its feed line into the pump; most goes to the manifold and up the nozzle wall, a little to the preburner
    tube("fuel_feed", FUEL_FEED, 0.052, "flow_fuel", 0.11)
    tube("fuel_pump", circle(T + Vector((0, 0, 2.40)), 0.24, Z, 48), 0.022, "flow_fuel")
    tube("fuel_out", [(TPX, -0.22, 2.40)] + FUEL_OUT[1:], 0.040, "flow_fuel", 0.12)
    tube("fuel_manifold", circle((0, 0, Z_MAN), outer_r(Z_MAN) + 0.05, Z, 96, a0=-0.45), 0.038, "flow_fuel")
    walls = []
    for k in range(18):
        a = 2 * PI * (k + 0.5) / 18
        zs = [Z_MAN + (2.76 - Z_MAN) * i / 24 for i in range(25)]
        walls.append([Vector(((inner_r(z) + wall_t(z) * 0.5) * math.cos(a), (inner_r(z) + wall_t(z) * 0.5) * math.sin(a), z)) for z in zs])
    bm_name = f"{name}_flow_fuel_wall"
    for k, pts in enumerate(walls):
        F[f"fuel_wall_{k}"] = flow_tube(f"{bm_name}_{k}", pts, 0.011, col, M["flow_fuel"], 6, parent=root, u0=0.05 * (k % 4))
    tube("pb_fuel", PB_FUEL[:3] + [(TPX - 0.02, -0.02, 3.74)], 0.017, "flow_fuel", 0.08, seg=8)
    # hot gas: preburner -> down through the turbine -> collector -> duct -> main chamber -> nozzle
    tube("hot_pb", [T + Vector((0, 0, 3.72)), T + Vector((0, 0, 3.44))], 0.085, "flow_hot", seg=14)
    tube("hot_collector", circle(T + Vector((0, 0, 3.23)), 0.275, Z, 48, a0=PI), 0.045, "flow_hot")
    tube("hot_duct", [(TPX - 0.27, 0, 3.23)] + HOT_DUCT[1:] + [(0.16, 0, 2.98), (0.0, 0, 2.92)], 0.075, "flow_hot", 0.14, seg=14)
    tube("hot_chamber", [(0, 0, 2.90), (0, 0, 2.42), (0, 0, Z_T - 0.05)], 0.12, "flow_hot", seg=16)
    # glows: the flame ball in the preburner, the dome and chamber, and the flame running out through the nozzle
    Pg = Parts()
    Pg.sphere("glow_white", T + Vector((0, 0, 3.72)), 0.075, 20, squash=(1.3, 1.0))
    Pg.lathe("glow_hot", [(3.46, 0), (3.48, 0.12), (3.57, 0.16), (3.70, 0.14), (3.80, 0.0)], T, seg=32)
    Pg.lathe("glow_hot", [(2.88, 0), (2.88, 0.36), (3.08, 0.36), (3.18, 0.28), (3.21, 0)], seg=40)
    Pg.lathe("glow_white", [(Z_T - 0.2, 0.0)] + [(z, inner_r(z) * 0.88) for z in (Z_T, 2.2, Z_C0, 2.76)] + [(2.76, 0)], seg=40)
    for key, o in Pg.finish(name + "_glow", col, M, parent=root, smooth=180).items():
        F[key] = o
    prof = [(0.0, 0.0)] + [(Z_T - z, inner_r(z) * (0.80 if z > 0.4 else 0.80 - 0.25 * (0.4 - z))) for z in [Z_T - 0.02 - (Z_T - 0.02) * i / 20 for i in range(21)]] + [(Z_T + 0.5, 0.52), (Z_T + 1.1, 0.0)]
    F["flame"] = axis_lathe(name + "_flame", prof, col, [M["glow_flame"]], (0, 0, Z_T), False, 64, None, root)
    return F


def build_plume(col, M, loc=(0, 0, EXIT_Z), length=5.8, lam=0.80, name="plume", lights=True, power=1.0):
    """The exhaust: a see-through blue sheath, a brighter core and a row of shock diamonds, pointing down from `loc`.
    Built from glowing surfaces (no smoke volumes), plus lamps that light the room. Returns {"root", "lights", ...}."""
    root = e2f.empty(name, loc, col)
    n = 90
    xs = [length * k / n for k in range(n + 1)]

    def r_sheath(x):
        return R_E * (0.76 + 0.20 * math.cos(2 * PI * x / lam) * math.exp(-x / (2.2 * lam)) + 0.04 * x / length)

    out = {"root": root}
    out["sheath"] = axis_lathe(name + "_sheath", [(0, 0)] + [(x, r_sheath(x)) for x in xs] + [(length, 0)], col, [M["plume_sheath"]], (0, 0, 0), False, 64, None, root)
    out["mid"] = axis_lathe(name + "_mid", [(0, 0)] + [(x, r_sheath(x) * (0.66 - 0.2 * x / length)) for x in xs] + [(length, 0)], col, [M["plume_mid"]], (0, 0, 0), False, 64, None, root)
    prof = [(0.0, 0.0), (0.0, 0.05)]
    k = 0
    while lam * (k + 0.55) + 0.32 * lam < length:
        c = lam * (k + 0.55)
        rm = 0.36 * (0.86 ** k)
        prof += [(c - 0.34 * lam, 0.05), (c - 0.05 * lam, rm), (c + 0.02 * lam, rm * 0.93), (c + 0.36 * lam, 0.05)]
        k += 1
    prof += [(length, 0.03), (length, 0.0)]
    out["core"] = axis_lathe(name + "_core", prof, col, [M["plume_core"]], (0, 0, 0), False, 48, None, root)
    # the fire inside the nozzle
    glow = [(-(Z_T - 0.05), 0.0)] + [(-z, inner_r(z) * 0.93) for z in [Z_T - 0.05 - (Z_T - 0.05) * i / 16 for i in range(17)]] + [(0.0, 0.0)]
    out["inside"] = axis_lathe(name + "_inside", glow, col, [M["nozzle_glow"]], (0, 0, 0), False, 64, None, root)
    out["lights"] = []
    if lights:
        blue = (0.55, 0.70, 1.0)
        for i, (z, w, rad) in enumerate(((-0.5, 2600.0, 0.5), (-1.6, 2600.0, 0.5), (0.9, 400.0, 0.3), (-3.6, 1300.0, 0.8))):
            out["lights"].append(point_light(f"{name}_light_{i}", (0, 0, z), w * power, blue, rad, col, parent=root))
    return out


def build_stand(col, M, name="stand"):
    """A steel test stand over a flame pit: two A-frames (left and right, so the front is open to the camera) carry a
    pair of thrust beams that the engine hangs from; a service platform behind, the facility's feed pipes, and a dial
    gauge on the front right leg. Returns {"needle": the gauge's needle (turn its rotation_euler.y), "gauge_at"}."""
    SX, SY = 3.2, 1.7
    za = EXIT_Z + Z_TOP                # top of the engine's mount plate
    zt = za + 0.25 + 0.13              # middle of the thrust beams
    P = Parts()

    def leg_y(z, sy):
        return sy * SY * (1 - z / zt)

    for sx in (-1, 1):
        for sy in (-1, 1):
            P.beam("stand", (sx * SX, sy * SY, 0.03), (sx * SX, sy * 0.05, zt + 0.05), 0.22)
            P.box("steel", (0.56, 0.56, 0.03), (sx * SX, sy * SY, 0.015))
            for bx in (-1, 1):
                for by in (-1, 1):
                    P.cyl("bolt", (sx * SX + bx * 0.21, sy * SY + by * 0.21, 0.03), (sx * SX + bx * 0.21, sy * SY + by * 0.21, 0.06), 0.022, 6)
        for z, w in ((1.9, 0.14), (4.3, 0.14)):
            P.beam("stand", (sx * SX, leg_y(z, -1), z), (sx * SX, leg_y(z, 1), z), w, 0.16)
        P.box("stand", (0.34, 0.80, 0.50), (sx * SX, 0, zt))
        P.beam("stand", (sx * SX, 0, 4.3), (sx * (SX - 1.3), 0, zt - 0.1), 0.12)        # knee brace under the beams
    for sy in (-1, 1):
        P.beam("stand", (-SX - 0.25, sy * 0.2, zt), (SX + 0.25, sy * 0.2, zt), 0.16, 0.26)
    for x in (-1.6, -0.5, 0.5, 1.6):
        P.box("stand", (0.10, 0.24, 0.20), (x, 0, zt))
    P.box("steel", (0.50, 0.56, 0.25), (0, 0, za + 0.125))                               # adapter under the beams
    P.bolts("bolt", (0, 0, za + 0.25), Z, 0.30, 8, size=0.02, h=0.03)
    # cross bracing between the two back legs
    for s in (-1, 1):
        P.beam("stand", (s * SX, leg_y(0.4, 1), 0.4), (-s * SX, leg_y(4.3, 1), 4.3), 0.07)
    # service platform at the back, on its own posts, with a railing and a fixed ladder
    pz, py0, py1 = 3.3, 2.0, 2.9
    P.box("steel", (4.3, py1 - py0, 0.05), (0, (py0 + py1) / 2, pz))
    for x in (-2.1, 0.0, 2.1):
        P.beam("stand", (x, py0, pz - 0.06), (x, py1, pz - 0.06), 0.08)
        for y in (py0 + 0.05, py1 - 0.05):
            P.beam("stand", (x, y, 0.0), (x, y, pz - 0.03), 0.08)
    for x in (-2.1, -1.05, 0.0, 1.05, 2.1):
        P.beam("yellow", (x, py1 - 0.03, pz), (x, py1 - 0.03, pz + 1.05), 0.04)
    for z in (pz + 0.55, pz + 1.05):
        P.beam("yellow", (-2.1, py1 - 0.03, z), (2.1, py1 - 0.03, z), 0.04)
    lx = -2.45
    for s in (-0.2, 0.2):
        P.beam("yellow", (lx + s, py0 + 0.4, 0.0), (lx + s, py0 + 0.4, pz + 1.0), 0.04)
    for i in range(12):
        P.beam("yellow", (lx - 0.2, py0 + 0.4, 0.28 + i * 0.28), (lx + 0.2, py0 + 0.4, 0.28 + i * 0.28), 0.025)
    # facility feed pipes: up from the engine's two inlets, over the back and down to the floor
    lo, fu = LOX_FEED[0], FUEL_FEED[0]
    P.pipe("pipe_fac", [(lo[0], lo[1], EXIT_Z + lo[2]), (lo[0], lo[1], 6.95), (lo[0], 3.35, 6.95), (lo[0], 3.35, 0.0)], 0.09, rb=0.2, flanges=(0.0, 0.1, 0.6))
    P.pipe("pipe_fac", [(fu[0], fu[1], EXIT_Z + fu[2]), (fu[0], fu[1], 7.2), (fu[0], 3.35, 7.2), (fu[0], 3.35, 0.0)], 0.085, rb=0.2, flanges=(0.0, 0.1, 0.62))
    # the dial gauge on the front right leg (no lettering)
    gdir = Vector((0.30, -0.95, 0)).normalized()
    post = Vector((SX, leg_y(1.7, -1), 1.7))
    gc = post + gdir * 0.24
    up, right, _ = ep.frame(gdir, Z)
    P.cyl("steel", post, gc - gdir * 0.05, 0.05, 12)
    P.lathe("steel", [(-0.06, 0), (-0.06, 0.27), (0.035, 0.27), (0.035, 0.245), (0.0, 0.245), (0.0, 0)], gc, gdir, 56)
    P.lathe("gauge_face", [(0.002, 0), (0.002, 0.244)], gc, gdir, 56, closed=False)
    for k in range(13):
        a = math.radians(-120 + 20 * k)
        d = up * math.cos(a) - right * math.sin(a)
        P.beam("gauge_ink", gc + gdir * 0.004 + d * (0.17 if k % 3 == 0 else 0.195), gc + gdir * 0.004 + d * 0.225, 0.012 if k % 3 == 0 else 0.007, 0.003)
    P.cyl("steel", gc, gc + gdir * 0.02, 0.022, 16)
    objs = P.finish(name, col, M, bevel={"stand": 0.008})
    pivot = e2f.empty(name + "_gauge_pivot", gc + gdir * 0.012, col)
    pivot.rotation_euler = Matrix((gdir.cross(up), gdir, up)).transposed().to_euler()
    needle = e2f.empty(name + "_gauge_needle", (0, 0, 0), col)
    needle.parent = pivot
    needle.rotation_euler = (0, math.radians(-110), 0)
    nb = e2f.box(name + "_gauge_needle_mesh", (0.014, 0.004, 0.24), (0, 0, 0.085), col, M["needle"], bevel=0)
    nb.parent = needle
    return {"objs": objs, "needle": needle, "gauge_at": gc}


# ----------------------------------------------------------------------------- the workshop


DRUM = [(0, 0), (0, 0.285), (0.015, 0.295), (0.28, 0.295), (0.29, 0.305), (0.30, 0.295), (0.58, 0.295), (0.59, 0.305), (0.60, 0.295), (0.865, 0.295), (0.88, 0.285), (0.88, 0.27), (0.865, 0.27), (0.865, 0)]


def _rack(P, x, y, w=2.4, d=0.6, h=2.8, seed=1):
    rnd = random.Random(seed)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.box("stand", (0.05, 0.05, h), (x + sx * w / 2, y + sy * d / 2, h / 2))
    for z in (0.15, 0.9, 1.65, 2.4):
        P.box("steel", (w, d, 0.03), (x, y, z))
        px = x - w / 2 + 0.2
        while px < x + w / 2 - 0.25:
            bw, bh = rnd.uniform(0.25, 0.55), rnd.uniform(0.18, 0.5)
            kind = rnd.choice(["crate", "boxgray", "boxgray", "cart", "drum_blue", "skip"])
            if kind == "drum_blue":
                P.cyl(kind, (px + 0.14, y, z + 0.015), (px + 0.14, y, z + 0.015 + bh), 0.13, 20)
            elif kind != "skip":
                P.box(kind, (bw, d * 0.7, bh), (px + bw / 2, y + rnd.uniform(-0.04, 0.04), z + 0.015 + bh / 2))
            px += bw + rnd.uniform(0.05, 0.25)


def _ladder(P, x, y, h=3.1, w=0.55, yaw=0.0, spread=1.35):
    R = Matrix.Rotation(yaw, 3, "Z")
    o = Vector((x, y, 0))

    def p(dx, dy, dz):
        return o + R @ Vector((dx, dy, dz))

    for s in (-1, 1):
        P.beam("alu", p(s * w / 2, -spread / 2, 0), p(s * w * 0.36, 0, h), 0.07, 0.03)
        P.beam("alu", p(s * w / 2, spread / 2, 0), p(s * w * 0.36, 0, h), 0.05, 0.03)
    n = int(h / 0.28)
    for i in range(1, n):
        t = i * 0.28 / h
        hw = w / 2 + (w * 0.36 - w / 2) * t
        P.beam("alu", p(-hw, -spread / 2 * (1 - t), h * t), p(hw, -spread / 2 * (1 - t), h * t), 0.08, 0.025)
    for t in (0.3, 0.6):
        P.beam("alu", p(-w * 0.4, spread / 2 * (1 - t), h * t), p(w * 0.4, spread / 2 * (1 - t), h * t), 0.03, 0.02)
    P.box("cart", (w * 0.8, 0.14, 0.05), p(0, 0, h + 0.02), rot=(0, 0, yaw))


def _cart(P, x, y, yaw=0.0):
    R = Matrix.Rotation(yaw, 3, "Z")
    o = Vector((x, y, 0))

    def p(dx, dy, dz):
        return o + R @ Vector((dx, dy, dz))

    rot = (0, 0, yaw)
    P.box("cart", (0.78, 0.46, 0.70), p(0, 0, 0.53), rot)
    P.box("steel", (0.82, 0.50, 0.025), p(0, 0, 0.895), rot)
    for i in range(5):
        P.box("steel", (0.70, 0.006, 0.012), p(0, -0.232, 0.26 + i * 0.13), rot)
        P.box("bright", (0.30, 0.012, 0.012), p(0, -0.24, 0.30 + i * 0.13), rot)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.cyl("rubber", p(sx * 0.32 - 0.02, sy * 0.19, 0.07), p(sx * 0.32 + 0.02, sy * 0.19, 0.07), 0.07, 16)
            P.box("steel", (0.05, 0.05, 0.08), p(sx * 0.32, sy * 0.19, 0.15), rot)
    P.beam("bright", p(0.42, -0.2, 0.86), p(0.42, 0.2, 0.86), 0.02)
    P.box("boxgray", (0.30, 0.20, 0.09), p(-0.18, 0.05, 0.95), rot)
    P.cyl("bright", p(0.05, -0.12, 0.92), p(0.33, 0.02, 0.92), 0.012, 8)
    P.cyl("cart", p(0.20, 0.12, 0.908), p(0.20, 0.12, 1.06), 0.035, 12)


def build_old_engine(col, M, loc, variant=0, name="old"):
    """An older engine on a low stand (generic shapes, each variant a little different), under dust."""
    n_ch, re, hb, sp, bell_key = ((1, 0.72, 1.9, 0.0, "old_bell"), (4, 0.40, 1.25, 0.58, "old_dark"), (1, 0.80, 1.35, 0.0, "old_bell"), (2, 0.50, 1.6, 0.66, "old_dark"), (1, 0.52, 2.2, 0.0, "old_bell"))[variant % 5]
    root = e2f.empty(name, loc, col)
    P = Parts()
    z0 = 0.45
    centers = {1: [(0.0, 0.0)], 2: [(-sp, 0.0), (sp, 0.0)], 4: [(sp, sp), (-sp, sp), (-sp, -sp), (sp, -sp)]}[n_ch]
    rt, rc = re * 0.24, re * 0.37

    def r_out(z):
        s = (hb - z) / hb
        return rt + (re - rt) * (0.25 * s + 0.75 * (1 - (1 - s) ** 2))

    zs = [hb * (1 - (1 - k / 14) ** 1.5) for k in range(15)]
    for cx, cy in centers:
        prof = [(z, r_out(z)) for z in zs] + [(hb + 0.10, rc), (hb + 0.45, rc), (hb + 0.55, rc * 0.6), (hb + 0.55, 0.0), (hb + 0.05, 0.0)] + [(z, r_out(z) - 0.02) for z in reversed(zs)]
        P.lathe(bell_key, prof, (cx, cy, z0), Z, 48)
        P.torus("old_steel", (cx, cy, z0 + 0.03), Z, re + 0.018, 0.024, 48, 8)
        k = 1
        while k * 0.24 < hb - 0.1:       # hoops up the bell
            P.torus("old_steel", (cx, cy, z0 + k * 0.24), Z, r_out(k * 0.24) + 0.008, 0.012, 48, 6)
            k += 1
        P.lathe("old_steel", [(hb + 0.44, rc), (hb + 0.44, rc + 0.06), (hb + 0.49, rc + 0.06), (hb + 0.49, rc)], (cx, cy, z0), Z, 32)
    top = z0 + hb + 0.55
    span = sp + 0.25 if n_ch > 1 else 0.3
    # powerhead: a pump body with a turbine on it, a gas bottle or two, a pipe to each chamber, a mount frame
    px, py = (0.0, 0.0) if n_ch == 4 else ((0.0, 0.52) if n_ch == 2 else (0.58, 0.0))
    pz = top - (0.05 if n_ch > 1 else 0.75)
    P.lathe("old_steel", [(0, 0), (0, 0.20), (0.10, 0.29), (0.30, 0.29), (0.38, 0.18), (0.50, 0.18), (0.56, 0.26), (0.72, 0.26), (0.78, 0.14), (0.92, 0.14), (0.95, 0)], (px, py, pz), Z, 36)
    for bx, by in (((-0.50, 0.30), (-0.42, -0.36)) if n_ch == 1 else ((0.0, -0.60),)):
        P.sphere("old_pipe", (bx, by, top - 0.12), 0.19, 20)
    for cx, cy in centers:
        P.sweep("old_pipe", fillet([(px, py, pz + 0.64), (px + (cx - px) * 0.5, py + (cy - py) * 0.5, top + 0.42), (cx, cy, top + 0.30), (cx, cy, top - 0.02)], 0.15, 5), 0.06, 12)
        P.sweep("old_pipe", fillet([(px, py, pz + 0.20), (px + (cx - px) * 0.6, py + (cy - py) * 0.6 - 0.3, pz + 0.10), (cx + rc + 0.05, cy - 0.05, z0 + hb + 0.30)], 0.12, 5), 0.035, 10)
    P.box("old_steel", (2 * span + 0.5, 2 * span + 0.5, 0.06), (0, 0, top + 0.72))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.beam("old_steel", (sx * (span + 0.15), sy * (span + 0.15), top + 0.7), (sx * 0.12, sy * 0.12, top + 0.05), 0.04)
    # stand
    w = max(re + 0.25, span + re * 0.6 + 0.3)
    ht = top + 0.75
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.beam("old_stand", (sx * w, sy * w, 0), (sx * w, sy * w, ht), 0.10)
        P.beam("old_stand", (sx * w, -w, ht), (sx * w, w, ht), 0.10)
        P.beam("old_stand", (-w, sx * w, ht), (w, sx * w, ht), 0.10)
        P.beam("old_stand", (sx * w, -w, 0.3), (sx * w, w, 0.3), 0.07)
        P.beam("old_stand", (-w, w, 0.3 if sx < 0 else ht - 0.1), (w, w, ht - 0.1 if sx < 0 else 0.3), 0.05)
    P.finish(name, col, M, parent=root)
    return root


def build_room(col, M, pit=True, old_engines=True, chain_glow=None, dressing=True):
    """The dark workshop: floor with a flame pit at the origin, walls, rows of tube lights (dark toward the far -X end),
    an overhead crane with a hanging chain, benches, racks, drums, a ladder and a tool cart, the row of old engines."""
    X0, X1, Y0, Y1, H = ROOM
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    out = {}
    # floor (one mesh at the origin, so the concrete pattern is in room coordinates), with a round hole for the pit
    r_pit, n = 1.55, 72
    bm = bmesh.new()
    angs = sorted(set([2 * PI * k / n for k in range(n)] + [math.atan2(y, x) % (2 * PI) for x in (X0, X1) for y in (Y0, Y1)]))

    def edge(t):
        c, s = math.cos(t), math.sin(t)
        k = min(v for v in (X1 / c if c > 1e-9 else 1e9, X0 / c if c < -1e-9 else 1e9, Y1 / s if s > 1e-9 else 1e9, Y0 / s if s < -1e-9 else 1e9))
        return (c * k, s * k, 0.0)

    if pit:
        inner = [bm.verts.new((r_pit * math.cos(t), r_pit * math.sin(t), 0.0)) for t in angs]
        outer = [bm.verts.new(edge(t)) for t in angs]
        for i in range(len(angs)):
            j = (i + 1) % len(angs)
            bm.faces.new((inner[i], outer[i], outer[j], inner[j]))
    else:
        bm.faces.new([bm.verts.new((x, y, 0.0)) for x, y in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))])
    out["floor"] = e2f._finish("floor", bm, col, 0, 0.0, [M["floor"]])
    P = Parts()
    if pit:
        P.lathe("pit", [(0.0, r_pit), (-4.6, r_pit), (-4.6, 0.0)], seg=72, closed=False)
        P.lathe("yellow", [(0.0, r_pit - 0.015), (0.13, r_pit - 0.015), (0.13, r_pit + 0.17), (0.0, r_pit + 0.17)], seg=72)
    e2f.box("ceiling", (X1 - X0, Y1 - Y0, 0.2), (cx, cy, H + 0.1), col, M["ceiling"], bevel=0)
    e2f.box("wall_back", (X1 - X0, 0.2, H), (cx, Y1 + 0.1, H / 2), col, M["wall"], bevel=0)
    e2f.box("wall_front", (X1 - X0, 0.2, H), (cx, Y0 - 0.1, H / 2), col, M["wall"], bevel=0)
    e2f.box("wall_left", (0.2, Y1 - Y0, H), (X0 - 0.1, cy, H / 2), col, M["wall"], bevel=0)
    e2f.box("wall_right", (0.2, Y1 - Y0, H), (X1 + 0.1, cy, H / 2), col, M["wall"], bevel=0)
    e2f.box("wall_band", (X1 - X0, 0.02, 1.1), (cx, Y1 - 0.01, 0.55), col, M["band"], bevel=0)
    e2f.box("wall_band_r", (0.02, Y1 - Y0, 1.1), (X1 - 0.01, cy, 0.55), col, M["band"], bevel=0)
    # wall columns and pipe runs, so the walls are not blank cards
    x = X0 + 3.0
    while x < X1:
        P.box("band", (0.35, 0.25, H), (x, Y1 - 0.125, H / 2))
        x += 5.75
    for z, r in ((3.1, 0.06), (3.35, 0.04), (5.6, 0.09)):
        P.cyl("steel", (X0, Y1 - 0.38, z), (X1, Y1 - 0.38, z), r, 16)
    # tube lights: bright near the engine, off toward the far end
    ix = 0
    x = X1 - 2.0
    while x > X0 + 1.0:
        for iy in range(4):
            y = -8.0 + iy * 4.6
            P.box("fixture", (1.6, 0.28, 0.06), (x, y, H - 0.05))
            P.box("tube_light" if x > -11.5 else "tube_dim", (1.4, 0.08, 0.04), (x, y, H - 0.10))
        x -= 4.5
        ix += 1
    # overhead crane beam with a trolley; the chain hangs from it
    P.box("yellow", (X1 - X0, 0.30, 0.62), (cx, CHAIN_TOP[1], H - 0.75))
    P.box("boxgray", (0.9, 0.7, 0.55), (CHAIN_TOP[0], CHAIN_TOP[1], H - 1.3))
    P.cyl("steel", (CHAIN_TOP[0], CHAIN_TOP[1], CHAIN_TOP[2]), (CHAIN_TOP[0], CHAIN_TOP[1], H - 1.3), 0.06, 12)
    if dressing:
        _rack(P, 6.2, Y1 - 0.75, seed=3)
        _rack(P, -11.5, Y1 - 0.75, seed=5)
        _rack(P, 11.0, Y1 - 0.75, w=2.0, seed=8)
        _ladder(P, -5.2, 0.6, yaw=0.35)
        _cart(P, 4.5, -0.2, yaw=-0.5)
        _cart(P, -6.6, 6.6, yaw=0.2)
        for x, y, s in ((8.6, 6.9, 0.9), (2.2, 7.1, 1.2), (-4.0, 6.9, 0.8), (-15.5, 7.0, 1.1), (12.5, -3.0, 1.0), (12.6, 1.5, 0.7)):
            P.box("crate", (1.2 * s, 0.9 * s, 0.8 * s), (x, y, 0.4 * s))
        for i in range(4):      # gas bottles chained to the right wall
            bx, by = X1 - 0.45, 4.0 + i * 0.36
            P.lathe("drum_blue" if i % 2 else "boxgray", [(0, 0), (0, 0.115), (1.25, 0.115), (1.38, 0.06), (1.42, 0.035), (1.52, 0.035), (1.52, 0)], (bx, by, 0), Z, 20)
        P.beam("steel", (X1 - 0.45, 3.8, 1.0), (X1 - 0.45, 5.3, 1.0), 0.02)
        ep.build_bench(col, M, (-1.0, Y1 - 0.75), name="bench_back", lamp=False)
        ep.build_bench(col, M, (9.5, -6.5), name="bench_side", lamp=False)
    P.finish("room", col, M)
    if dressing:
        for i, (x, y, m) in enumerate([(3.6, 7.2, "drum_blue"), (4.3, 7.35, "drum_orange"), (4.0, 6.6, "drum_blue"), (-8.6, 7.3, "drum_blue"), (-9.3, 7.1, "drum_orange"), (13.2, 6.9, "drum_blue"),
                                       (13.3, -0.6, "drum_blue"), (13.2, 0.2, "drum_orange"), (-5.2, -9.9, "drum_blue"), (-18.0, 7.2, "drum_blue")]):
            d = e2f.lathe(f"drum_{i}", DRUM, 40, col, [M[m]], bevel=0.004)
            d.location = (x, y, 0)
            d.rotation_euler = (0, -PI / 2, 0)
    out["chain"] = ep.build_chain(col, M, CHAIN_TOP, glow=chain_glow)
    if old_engines:
        out["old"] = [build_old_engine(col, M, (-14.0 - 3.7 * i, 4.3, 0), i, f"old_{i}") for i in range(5)]
    return out


def light_room(col, state):
    """Moody workshop light: a big soft key over the engine, a cool rim, a wash on the back wall, a little by the bench."""
    firing = state == "FIRING"
    k = {"FIRING": 0.2, "CUTAWAY": 0.5}.get(state, 1.0)
    c = (0, 0, EXIT_Z + 2.0)
    e2f.area_light("key", (3.0, -4.0, 8.6), c, (5.0, 5.0), 1700 * k, (1.0, 0.93, 0.84), col)
    e2f.area_light("rim", (-5.0, 5.5, 7.0), c, (6.0, 1.4), 2000 * k, (0.74, 0.86, 1.0), col)
    e2f.area_light("front_fill", (7.0, -7.5, 2.2), c, (3.0, 3.0), 160 * k, (1.0, 0.96, 0.92), col)
    e2f.area_light("wall_wash", (0.0, 6.0, 8.2), (0.0, 8.0, 3.0), (20.0, 0.8), 420 * k, (0.80, 0.88, 1.0), col)
    e2f.area_light("wall_wash_left", (-13.0, 6.0, 8.2), (-13.0, 8.0, 3.0), (10.0, 0.8), 140 * k, (0.80, 0.88, 1.0), col)
    e2f.area_light("bench_rim", (-11.5, 2.5, 3.6), (BENCH[0], BENCH[1], 1.1), (2.4, 0.8), 120, (0.76, 0.87, 1.0), col)
    e2f.area_light("old_row", (-15.0, 0.5, 6.5), (-17.0, 4.3, 1.6), (3.0, 3.0), 600, (1.0, 0.90, 0.76), col)


# ----------------------------------------------------------------------------- the seven-engine cluster


def build_cluster(col, M, loc=(0, 0, 8.0), lit=True, ring_at=None, name="cluster"):
    """The aft end of a first stage seen from below: seven engines (one in the middle, six around) hanging under a
    dark closeout inside the skirt. `loc` is the middle of the bells' exit plane. ring_at = index of a bell to circle
    with an amber ring (0 = middle). Returns {"root", "bells": [positions], "ring", "lights", "glows"}."""
    root = e2f.empty(name, loc, col)
    spots = [(0.0, 0.0)] + [(2.42 * math.cos(math.radians(a)), 2.42 * math.sin(math.radians(a))) for a in range(30, 390, 60)]
    first = thrust_chamber(name + "_bell_0", col, M, root, (0, 0, 0))
    for i, (x, y) in enumerate(spots[1:], 1):
        o = first.copy()
        o.name = f"{name}_bell_{i}"
        o.location = (x, y, 0)
        e2f.link(o, col)
    P = Parts()
    RS, ZC = 3.85, 3.0
    P.lathe("aft_dark", [(0.95, RS - 0.05), (0.95, RS), (1.25, RS), (2.4, RS - 0.25), (16.0, RS - 0.35), (16.0, RS - 0.40), (2.4, RS - 0.30), (1.25, RS - 0.05)], seg=128)
    P.lathe("aft_dark", [(ZC, 0), (ZC, RS - 0.2), (ZC + 0.1, RS - 0.2), (ZC + 0.1, 0)], seg=96)
    for r in (1.21, 2.42, 3.50):
        P.torus("steel", (0, 0, ZC - 0.04), Z, r, 0.04, 96, 8)
    for k in range(12):
        a = 2 * PI * (k + 0.5) / 12
        P.beam("steel", (1.21 * math.cos(a), 1.21 * math.sin(a), ZC - 0.04), (3.55 * math.cos(a), 3.55 * math.sin(a), ZC - 0.04), 0.06, 0.08)
    for i, (x, y) in enumerate(spots):
        c = Vector((x, y, 0))
        P.torus("steel", c + Vector((0, 0, 0.04)), Z, outer_r(0.04) + 0.022, 0.032, 96, 10)
        for z in (0.50, 0.92):
            P.torus("steel", c + Vector((0, 0, z)), Z, outer_r(z) + 0.012, 0.02, 96, 8)
        P.torus("pipe", c + Vector((0, 0, Z_MAN)), Z, outer_r(Z_MAN) + 0.05, 0.06, 96, 10)
        P.lathe("steel", [(2.78, 0.37), (2.78, 0.47), (2.86, 0.47), (2.86, 0.37)], c, seg=48)
        P.lathe("hot", [(2.76, 0), (2.76, 0.30), (2.86, 0.40), (ZC, 0.40), (ZC, 0)], c, seg=48)
        # a pump beside each chamber, a feed pipe up through the closeout, a line down to the manifold
        a = math.atan2(y, x) + 1.9 if i else 0.0
        t = c + Vector((0.80 * math.cos(a), 0.80 * math.sin(a), 0))
        P.lathe("housing", [(2.05, 0), (2.05, 0.12), (2.15, 0.26), (2.40, 0.28), (2.50, 0.18), (2.62, 0.18), (2.70, 0.30), (2.90, 0.30), (ZC, 0.2), (ZC, 0)], t, seg=40)
        m = c + Vector((0.74 * math.cos(a + 0.5), 0.74 * math.sin(a + 0.5), Z_MAN))
        P.sweep("pipe", fillet([t + Vector((0, 0, 2.30)), t + Vector((0.2 * math.cos(a + 1.2), 0.2 * math.sin(a + 1.2), 2.30)) + (m - t) * 0.5, m + Vector((0, 0, 0.5)), m], 0.12, 5), 0.055, 12)
        P.cyl("hot", t + Vector((0, 0, 2.8)), c + Vector((0, 0, 2.92)), 0.10, 16)
        for da in (2.2, 4.1):   # two struts (gimbal actuators) from the closeout down to the throat ring
            P.cyl("bright", c + Vector((0.75 * math.cos(a + da), 0.75 * math.sin(a + da), ZC)), c + Vector((0.40 * math.cos(a + da), 0.40 * math.sin(a + da), 2.40)), 0.03, 10)
        P.lathe("steel", [(2.36, 0.375), (2.36, 0.45), (2.42, 0.45), (2.42, 0.375)], c, seg=48)
    out = {"root": root, "bells": [Vector((x, y, 0)) + Vector(loc) for x, y in spots], "lights": [], "glows": []}
    out["parts"] = P.finish(name, col, M, parent=root)
    if lit:
        glow = [(-(Z_T - 0.05), 0.0)] + [(-z, inner_r(z) * 0.93) for z in [Z_T - 0.05 - (Z_T - 0.05) * i / 14 for i in range(15)]] + [(0.0, 0.0)]
        flame = [(0.0, 0.0), (0.0, 0.9), (0.4, 0.62), (0.8, 0.74), (1.3, 0.55), (2.2, 0.0)]
        for i, (x, y) in enumerate(spots):
            g = axis_lathe(f"{name}_glow_{i}", glow, col, [M["cl_glow"]], (x, y, 0), False, 48, None, root)
            f = axis_lathe(f"{name}_flame_{i}", flame, col, [M["cl_flame"]], (x, y, 0), False, 48, None, root)
            c = axis_lathe(f"{name}_core_{i}", [(-2.3, 0.0), (-2.0, 0.19), (-1.2, 0.20), (-0.2, 0.30), (0.5, 0.22), (1.2, 0.0)], col, [M["cl_core"]], (x, y, 0), False, 32, None, root)
            out["lights"].append(point_light(f"{name}_light_{i}", (x, y, -0.6), 90.0, (0.45, 0.62, 1.0), 0.3, col, parent=root))
            out["glows"].append((g, f, c))
    if ring_at is not None:
        x, y = spots[ring_at]
        Pr = Parts()
        Pr.torus("ring_amber", (x, y, -0.06), Z, R_E + 0.13, 0.028, 96, 8)
        out["ring"] = Pr.finish(name + "_ring", col, M, parent=root)["ring_amber"]
        out["lights"].append(point_light(f"{name}_ring_light", (x, y, -0.3), 160.0, (1.0, 0.6, 0.15), 0.6, col, parent=root))
    return out


# ----------------------------------------------------------------------------- the stills sheet


def _only(objs, frame):
    """Render these objects (and their children) on one frame only."""
    for o in objs:
        e2f.visible(o, frame, frame + 1)


def _valve_tags(col, loc, amber=True, name="tag", at_end=False):
    """The paper tags wired to the bench valve at `loc`: MAIN OXYGEN VALVE (on the body, or hanging by the right
    flange with at_end=True so it leaves the cut open) and the amber NOT PUBLIC."""
    lines = [("MAIN OXYGEN", 0.031, 0.068, None), ("VALVE", 0.031, 0.112, None)]
    if at_end:
        tags = [ep.paper_tag(name + "_main", lines, col, (loc[0] + 0.50, loc[1] - 0.105, loc[2] + 0.115), yaw=-90, tilt=(0, 4), w=0.27, h=0.135, string_to=(0.015, -0.17, 0.03))]
    else:
        tags = [ep.paper_tag(name + "_main", lines, col, (loc[0] + 0.09, loc[1] - 0.20, loc[2] + 0.125), yaw=-90, tilt=(0, 5), w=0.27, h=0.135, string_to=(-0.20, -0.09, 0.20))]
    if amber:
        tags.append(ep.paper_tag(name + "_amber", [("NOT PUBLIC", 0.030, 0.088, (0.05, 0.012, 0.0))], col, (loc[0] - 0.22, loc[1] - 0.19, loc[2] + 0.075), yaw=-90, tilt=(0, -7), w=0.24, h=0.13,
                                 paper=(0.72, 0.36, 0.02), string_to=(-0.19, 0.22, 0.24)))
    return tags


def build_set(state):
    """Build one state of the set into the current scene (see the docstring for the states). Returns the main objects."""
    col = e2f.collection("engine_set")
    glass = state == "CUTAWAY"
    M = materials(glass=glass)
    out = {"M": M, "col": col}
    if state in ("CLUSTER", "CLUSTER_DARK"):
        lit = state == "CLUSTER"
        out["cluster"] = build_cluster(col, M, lit=lit, ring_at=None if lit else 2)
        c = (0, 0, 8.0)
        e2f.area_light("under", (3.5, -4.0, 0.5), c, (6.0, 6.0), 500 if lit else 2600, (0.72, 0.84, 1.0), col)
        e2f.area_light("side", (-9.0, 5.0, 4.0), c, (5.0, 2.0), 500 if lit else 3000, (1.0, 0.88, 0.74), col)
        return out
    out["room"] = build_room(col, M, chain_glow=20 if state == "PROPS" else None)
    light_room(col, state)
    bench = ep.build_bench(col, M, BENCH)
    bt = Vector((BENCH[0], BENCH[1], BENCH_TOP))
    if state in ("HERO", "FIRING", "CUTAWAY"):
        out["stand"] = build_stand(col, M)
        out["engine"] = build_engine(col, M, glass=glass)
        if state == "FIRING":
            out["plume"] = build_plume(col, M)
            out["stand"]["needle"].rotation_euler = (0, math.radians(95), 0)
        if glass:
            out["flame"] = build_plume(col, M, length=3.0, lights=False, name="tail")
            for o in (out["flame"]["inside"], out["flame"]["core"]):
                o.hide_render = True
            for key in ("plume_sheath", "plume_mid"):
                M[key].node_tree.nodes["power"].outputs[0].default_value = 0.35
            point_light("tail_light", (0, 0, 1.2), 900.0, (0.6, 0.72, 1.0), 0.5, col)
    else:
        # keep the stand and engine in the room for the background of the bench shots
        out["stand"] = build_stand(col, M)
        out["engine"] = build_engine(col, M)
    if state == "VALVE":
        vloc = bt + Vector((0, 0, 0.19))
        a = ep.build_valve("valve_whole", col, M, vloc)
        _only([a["root"]] + _valve_tags(col, vloc, name="tag_a"), 0)
        b = ep.build_valve("valve_exploded", col, M, vloc + Vector((0.05, 0, 0.62)), explode=1.0)
        _only([b["root"]], 1)
        c = ep.build_valve("valve_cut", col, M, vloc, cut=True, flow=True)
        _only([c["root"]], 2)
        d = ep.build_valve("valve_frost", col, M, vloc, cut=True, flow=True, frost=0.37)
        _only([d["root"]] + _valve_tags(col, vloc, amber=False, name="tag_d", at_end=True), 3)
        out["valves"] = (a, b, c, d)
    if state == "PROPS":
        j = ep.build_bolt_jet(col, M, bt + Vector((0.1, -0.1, 0)))
        _only([j["root"]], 0)
        bay = ep.build_bay(col, M, bt, frost=0.36, flame=False)
        _only([bay["root"]], 3)
        v1 = ep.build_valve("valve_old", col, M, bt + Vector((-0.50, 0.05, 0.19 * 0.8)), scale=0.8)
        v2 = ep.build_valve("valve_new", col, M, bt + Vector((0.50, 0.05, 0.19 * 0.8)), scale=0.8)
        green = ep.paper_tag("tag_green", [], col, (bt.x + 0.56, bt.y - 0.11, bt.z + 0.26), yaw=-90, tilt=(0, 6), w=0.15, h=0.09, paper=(0.05, 0.36, 0.10), string_to=(-0.16, -0.06, 0.13))
        _only([v1["root"], v2["root"], green], 4)
        out.update(jet=j, bay=bay, valves=(v1, v2))
    if state in ("VALVE", "PROPS"):
        e2f.area_light("bench_key", (BENCH[0] + 1.9, BENCH[1] - 2.6, 2.7), (BENCH[0], BENCH[1], BENCH_TOP + 0.4), (1.6, 1.6), 130, (1.0, 0.95, 0.88), col)
    out["bench"] = bench
    return out


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8)
    rig.cam.data.clip_start = 0.02
    rig.cam.data.clip_end = 200
    rig.cam.data.dof.use_dof = fstop is not None
    rig.pose(0, target, az, dist, height)
    return rig


_BT = (BENCH[0], BENCH[1], BENCH_TOP)
_TP = (TPX, 0.0, EXIT_Z)
VIEWS = {
    # state: [(camera name, target, az, dist, height, lens, f-stop, label or None)]
    # label = (text, letter size and lift above the target as fractions of the frame height, how far toward the camera 0..1,
    #          optional shift to the right as a fraction of the frame height)
    "HERO": [
        ("hero", (0.25, 0.0, 3.9), 60, 11.0, -1.7, 35, 5.6, None),
        ("powerhead", (0.85, 0.0, EXIT_Z + 3.0), 62, 4.8, 0.5, 50, 4.0, None),
    ],
    "FIRING": [
        ("firing", (0.3, 0.0, 3.3), 62, 13.5, -1.6, 32, 5.6, ("640,000 POUNDS OF THRUST", 0.062, 0.37, 0.45)),
    ],
    "CUTAWAY": [
        ("glass", (0.45, 0.0, 3.75), 60, 12.5, -1.0, 40, 5.6, ("ENORMOUS PRESSURE", 0.055, 0.385, 0.45)),
        ("preburner", (TPX, 0.0, EXIT_Z + 3.70), 40, 1.25, 0.30, 35, 2.8, ("PREBURNER", 0.062, 0.37, 0.12)),
        ("turbopump", (TPX, 0.0, EXIT_Z + 2.84), 66, 3.7, 0.35, 50, 4.0, ("THE TURBINE DRIVES THE PUMPS", 0.052, 0.40, 0.12, -0.30)),
        ("oxygen_valve", (TPX + 0.45, -0.1, EXIT_Z + 3.36), 50, 1.9, 0.15, 50, 2.8, None),
    ],
    "CLUSTER": [("below", (0.0, 0.0, 8.5), 75, 2.8, -8.6, 24, None, None)],
    "CLUSTER_DARK": [("below", (0.0, 0.0, 8.5), 75, 2.8, -8.6, 24, None, None)],
    "VALVE": [
        ("whole", (_BT[0], _BT[1], _BT[2] + 0.33), 118, 2.5, 0.50, 50, 2.8, None),
        ("exploded", (_BT[0] + 0.02, _BT[1], _BT[2] + 0.84), 92, 3.6, 0.25, 50, 1.4, ("MAIN OXYGEN VALVE", 0.062, 0.30, 0.0)),
        ("cut", (_BT[0], _BT[1], _BT[2] + 0.50), 100, 2.6, 0.45, 50, 2.8, ("THE GATE FOR LIQUID OXYGEN", 0.055, 0.40, 0.0)),
        ("frost", (_BT[0] + 0.14, _BT[1] - 0.1, _BT[2] + 0.22), 97, 1.85, 0.32, 50, 4.0, None),
    ],
    "PROPS": [
        ("bolt", (_BT[0] + 0.16, _BT[1] - 0.1, _BT[2] + 0.17), 104, 1.0, 0.14, 50, 2.8, None),
        ("chain", (CHAIN_TOP[0], CHAIN_TOP[1], 4.15), 96, 4.6, -0.5, 50, 2.0, ("A SINGLE POINT OF FAILURE", 0.050, 0.34, 0.0, 0.47)),
        ("old_engines", (-18.5, 4.3, 2.0), 20, 12.0, 0.2, 40, 4.0, None),
        ("bay", (_BT[0] + 0.04, _BT[1], _BT[2] + 0.40), 98, 2.75, 0.95, 50, 4.0, None),
        ("two_valves", (_BT[0], _BT[1], _BT[2] + 0.22), 96, 2.5, 0.45, 50, 4.0, None),
    ],
}

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "engine.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "HERO"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 32      # the glass shell and the flames are stacks of see-through surfaces
    scene.cycles.max_bounces = 8
    e2f.world(scene, (0.006, 0.008, 0.012))
    made = build_set(STATE)
    for i, (name, target, az, dist, height, lens, fstop, lab) in enumerate(views):
        rig = camera(f"cam_{name}", target, az, dist, height, lens, fstop)
        e2f.cut_to(scene, rig, i)
        if lab:
            text, size, lift, near = lab[:4]
            side = lab[4] if len(lab) > 4 else 0.0      # shift to the camera's right, as a fraction of the frame height
            to_cam = Vector((dist * math.cos(math.radians(az)), -dist * math.sin(math.radians(az)), height))
            fh = to_cam.length * 20.25 / lens * (1 - near)       # frame height where the label stands
            at = Vector(target) + to_cam * near + Vector((0, 0, lift * fh)) + Vector((math.sin(math.radians(az)), math.cos(math.radians(az)), 0)) * (side * fh)
            t = ep.label(f"label_{name}", text, made["col"], tuple(at), size * fh, az)
            e2f.visible(t, i, i + 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views])
