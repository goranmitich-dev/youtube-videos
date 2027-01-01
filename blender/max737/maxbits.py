"""737 MAX (video 14, photoreal remake), set TABLE: the small models of chapters 4 to 11, on New Glenn's model table
(blender/newglenn/table.py, unchanged). Everything is procedural and generic: no people, logos or real designs.

    import maxbits
    B = maxbits.build_bits("LADDER", scene)              # the room and the model; room=False: only the model
    cam = seq.shot_cam(scene, s, maxbits.view_pose("LADDER", "ladder"), push=0.05)

World: table top z = 0, cameras stand on -Y (az 90 = straight in front). Meters, tabletop scale. Every state returns a
dict with "root" (an empty: move, turn, scale it), "col" and "room" (build_table's dict or None). Each model is also a
function model(col, loc=(0, 0, 0), yaw=0.0, parent=None, name=..., texts) that stands on any surface: on the DESK
pass loc = (x, y, D["top"]), or build_bits("SCALE", scene, room="DESK") and view_pose("SCALE", "scale", B). Text arguments go through build_bits as keywords.
Every key_...(B, frame, v) sets a value and keys it (eased between two calls); frame=None only sets it.

LADDER (43)   kw rungs=(4 texts, bottom to top), base="FAULT TREE"
    key_marker(B, frame, rung)   the brass cursor: 0..3 bottom to top, fractions between rungs; starts on 1 (MAJOR)
    key_gray(B, frame, v)        the base block: 0 wood .. 1 gray   (Value node "gray" in B["mat_base"] and B["mat_inlay"])
FRIDGE (98)   key_fall(B, f0)    the whole fall, 60 frames, every frame keyed; returns the frame it lands (f0 + 44)
    set_fall(B, t, frame=None)   one pose, t = frames since f0: 0 on the bed, 38 top edge meets the road, 44 flat, 60 at rest
ORG (116)     key_top(B, frame, v)   the top block: 0 wood .. 1 gray   (Value node "gray" in B["mat_top"], B["mat_top_plate"])
COINS (118)   kw tags=(3 texts), counts=(89, 12, 25)    one coin = $20 million, so the heights are in proportion
    key_light(B, frame, v, dim=0.5)  the spot on the FAMILIES stack, 0..1; if the room was built here the daylight goes
                                 down to `dim` of itself with it. B["spot"] is the lamp (data.energy, full = SPOT_W)
PLUG (119)    kw tag="OREGON"    nothing moves, nothing is missing: the plug stands 5 mm proud of its frame
SCALE (109)   kw titles=(2 texts), line="ERRONEOUS AOA -> MCAS" (a real arrow)    scale_set = balance() + two cover()s
    key_tip(B, frame, deg)       the beam: + = left pan down; use 0 to 6. The pans stay level
    key_mark(B, frame, v)        the highlighter stroke over the shared line on both covers, 0..1, from the left

    blender -b --factory-startup -P blender/max737/maxbits.py -- out/max737/r3d/sets/maxbits/LADDER.blend --state LADDER
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq  # noqa: E402  (sets the import path)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402
import tablebits as tb  # noqa: E402  (GPS Down's)
from track_parts import P, brass, bx, cached, multi, plate_brass, set_val, value  # noqa: E402

seq.fix_path()
rad = math.radians
SPOT_W = 62.0


# ----------------------------------------------------------------------------- materials


def pm(name, color, rough=0.45, metallic=0.0, emission=0.0, **kw):
    return cached("mb_" + name, lambda: e2f.mat_plain("mb_" + name, color, rough, metallic, emission, **kw))


def enamel(name, color, rough=0.34, coat=0.3):
    return cached("mb_" + name, lambda: tm.mat_enamel("mb_" + name, color, rough=rough, coat=coat))


def cherry():
    return cached("mb_cherry", lambda: tm.mat_wood("mb_cherry", (0.150, 0.058, 0.024), (0.300, 0.135, 0.060), rough=0.42, coat=0.18, grain=1.5))


def chrome():
    return cached("mb_chrome", lambda: e2f.mat_metal("mb_chrome", (0.62, 0.63, 0.64), rough=0.16, aniso=0.0))


def grayable(mat, name, gray=(0.146, 0.162, 0.188), keep=0.08):
    """A copy of `mat` whose color goes to a flat gray with its Value node "gray" (0..1); a little grain stays."""
    m = mat.copy()
    m.name = name
    nd = e2f.Nodes(m.node_tree)
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    inp = bsdf.inputs["Base Color"]
    was = inp.links[0].from_socket if inp.links else tuple(inp.default_value)
    v = value(nd, "gray", 0.0)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", v, 1.0 - keep), was, e2f.rgba(*gray)))
    if not bsdf.inputs["Metallic"].links:
        nd.set(bsdf, "Metallic", nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, v), bsdf.inputs["Metallic"].default_value))
    return m


def _k(o, path, frame, index=-1):
    if frame is not None:
        o.keyframe_insert(path, frame=frame, index=index)


# ----------------------------------------------------------------------------- LADDER

RUNGS = ("MINOR", "MAJOR", "HAZARDOUS", "CATASTROPHIC")
RUNG_Z0, RUNG_DZ = 0.040, 0.058


def ladder(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="ladder", rungs=RUNGS, base="FAULT TREE"):
    """A wooden stepladder with four lettered rungs on a block lettered FAULT TREE. 0.33 wide, 0.33 high."""
    r = tm.root_at(name, loc, yaw, col, parent)
    wood, ink = tb.beech(), tm.mats()["ink"]
    # the block below
    W, D, H = 0.340, 0.170, 0.064
    mb = grayable(cherry(), name + "_basewood")
    mi = grayable(pm("inlay", (0.60, 0.53, 0.40), 0.5), name + "_inlay", gray=(0.34, 0.35, 0.37), keep=0.0)
    bx(name + "_block", (W, D, H), (0, 0, H / 2), col, mb, r, 0.0035)
    yf = -D / 2 - 0.00015
    tx = 0.046
    tm.label(name + "_basetext", base, min(0.038, tm.fit(base, 0.225, 1.0, 0.49)), (tx, yf, H / 2), col, mi, r, extrude=0.0002)
    # a little fault tree, inlaid beside the words: one event above, three causes below
    cx, t = -0.117, 0.0013
    bar = lambda x0, x1, z0, z1: ((x1 - x0, 0.0004, z1 - z0), ((x0 + x1) / 2, yf, (z0 + z1) / 2))
    q = [bar(cx - 0.010, cx + 0.010, 0.0415, 0.0505), bar(cx - t / 2, cx + t / 2, 0.0305, 0.0415), bar(cx - 0.0245 - t / 2, cx + 0.0245 + t / 2, 0.0292, 0.0305)]
    for dx in (-0.0245, 0.0, 0.0245):
        q += [bar(cx + dx - t / 2, cx + dx + t / 2, 0.0220, 0.0292), bar(cx + dx - 0.0080, cx + dx + 0.0080, 0.0130, 0.0220)]
    tb.boxes(name + "_tree", q, col, mi, r)
    # the ladder leans back 8 degrees on two rear legs
    L, lean = 0.268, 8.0
    f = tm.root_at(name + "_front", (0, -0.040, H), 0, col, r)
    f.rotation_euler = (-rad(lean), 0, 0)
    wz = cached("mb_beech_z", lambda: tm.mat_wood("mb_beech_z", (0.36, 0.235, 0.125), (0.56, 0.405, 0.245), rough=0.48, coat=0.12, grain=1.6, along="Z"))
    for s in (-1, 1):
        bx(f"{name}_rail{s}", (0.015, 0.018, L), (s * 0.1185, 0, L / 2 + 0.0004), col, wz, f, 0.0018)
    bx(name + "_cap", (0.268, 0.046, 0.010), (0, 0.008, L + 0.005), col, wood, f, 0.0022)
    for i, t_ in enumerate(rungs):
        z = RUNG_Z0 + i * RUNG_DZ
        bx(f"{name}_rung{i}", (0.2235, 0.012, 0.038), (0, 0, z), col, wood, f, 0.0016)
        tm.label(f"{name}_rungtext{i}", t_, min(0.030, tm.fit(t_, 0.215, 1.0, 0.49)), (0, -0.0061, z), col, ink, f, extrude=0.0002)
        tb.rods(f"{name}_pegs{i}", [((s * 0.1255, 0, z), (s * 0.1268, 0, z), 0.0026) for s in (-1, 1)], col, brass(), f, 16)
    c, s_ = math.cos(rad(lean)), math.sin(rad(lean))
    top = Vector((0, -0.040 + (L - 0.0005) * s_, H + (L - 0.0005) * c))
    for s in (-1, 1):
        a, b = top + Vector((s * 0.1005, 0.012, 0)), Vector((s * 0.1005, 0.066, H + 0.0005))
        leg = bx(f"{name}_leg{s}", (0.013, 0.011, (a - b).length), (a + b) / 2, col, wz, r, 0.0015)
        leg.rotation_euler = (math.atan2(b.y - a.y, a.z - b.z), 0, 0)
    tb.rods(name + "_stay", [((s * 0.109, -0.040 + 0.105 * s_ + 0.004, H + 0.105 * c), (s * 0.109, 0.041, H + 0.105), 0.0011) for s in (-1, 1)], col, brass(), r, 10)
    bx(name + "_tie", (0.190, 0.008, 0.014), (0, 0.0505, H + 0.072), col, wood, r, 0.0014)
    # the cursor: a brass window that slides on a rod beside the ladder
    X = -0.150
    tb.rods(name + "_slide", [((X, -0.004, 0.0), (X, -0.004, L + 0.004), 0.0022)] + [((X, -0.004, z), (-0.125, -0.001, z), 0.0016) for z in (0.006, L - 0.004)], col, brass(), f, 20)
    tm.ball(name + "_knob", 0.0046, (X, -0.004, L + 0.007), col, brass(), 24, f)
    mk = tm.root_at(name + "_marker", (0, 0, RUNG_Z0 + RUNG_DZ), 0, col, f)
    pb = plate_brass()
    tm.tube(name + "_collar", 0.0023, 0.0070, -0.010, 0.010, col, brass(), (X, -0.004, 0), 32, mk)
    tm.tube(name + "_collar2", 0.0023, 0.0082, -0.0035, 0.0035, col, brass(), (X, -0.004, 0), 32, mk)
    w2, h2, b_ = 0.1215, 0.0245, 0.0042
    y0, y1 = -0.0142, -0.0104
    for nm, x0, x1, z0, z1 in (("t", -w2, w2, h2 - b_, h2), ("b", -w2, w2, -h2, -h2 + b_), ("r", w2 - b_, w2, -h2 + b_, h2 - b_), ("l", -w2, -w2 + b_, -h2 + b_, h2 - b_)):
        bx(f"{name}_win_{nm}", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), col, pb, mk, 0.0005)
    tb.xz_solid(name + "_arrow", [(X + 0.002, 0.0060), (X + 0.016, 0.0060), (X + 0.016, 0.0125), (-w2 + 0.001, 0.0), (X + 0.016, -0.0125), (X + 0.016, -0.0060), (X + 0.002, -0.0060)], y0 + 0.0004, y1 - 0.0004, col, brass(), mk, 0.0006)
    d = {"root": r, "marker": mk, "mat_base": mb, "mat_inlay": mi, "top": H + L + 0.01}
    return d


def key_marker(B, frame, rung):
    B["marker"].location.z = RUNG_Z0 + RUNG_DZ * rung
    _k(B["marker"], "location", frame)


def key_gray(B, frame, v):
    set_val(B["mat_base"], "gray", v, frame)
    set_val(B["mat_inlay"], "gray", v, frame)


# ----------------------------------------------------------------------------- FRIDGE

TAIL, DECK = -0.150, 0.0470             # the bed's rear edge and its top, above the road
FR_D, FR_W, FR_H = 0.037, 0.039, 0.088  # the fridge: along the truck, across it, height
AXLE_R = -0.098
LAND = 44


def _wheel(col, parent, name, x, y, r=0.0195, w=0.011, side=-1):
    """A tire and its hub, axle along Y; side = -1: the hub faces the camera."""
    m = tm.mats()
    k = r / 0.0195
    hw = w / 2
    tire = [(-hw, 0.0115 * k), (-hw, 0.0176 * k), (-hw * 0.72, 0.0193 * k), (-hw * 0.15, r), (hw * 0.15, r), (hw * 0.72, 0.0193 * k), (hw, 0.0176 * k), (hw, 0.0115 * k)]
    o = tm.root_at(name, (x, y, r), 0 if side < 0 else 180, col, parent)
    tb.disc_y(name + "_tire", tire, col, [pm("rubber", (0.016, 0.016, 0.017), 0.72)], o, seg=56)
    rim = [(hw * 0.2, 0.0), (hw * 1.18, 0.0), (hw * 1.18, 0.0026 * k), (hw * 0.95, 0.0040 * k), (hw * 0.30, 0.0062 * k), (hw * 0.30, 0.0092 * k), (hw * 0.92, 0.0112 * k), (hw * 0.96, 0.0119 * k), (hw * 0.2, 0.0119 * k)]
    tb.disc_y(name + "_rim", rim, col, [m["alu"]], o, seg=48)
    nuts = [((0.0052 * k * math.cos(a), -hw * 0.5, 0.0052 * k * math.sin(a)), (0.0052 * k * math.cos(a), -hw * 1.0, 0.0052 * k * math.sin(a)), 0.0007 * k) for a in [math.tau * i / 6 for i in range(6)]]
    tb.rods(name + "_nuts", nuts, col, chrome(), o, 6)
    return o


def _truck(col, r, name, paint):
    m = tm.mats()
    b = tm.root_at(name + "_body", (AXLE_R, 0, 0.0195), 0, col, r)       # pitches about the rear axle
    g = tm.root_at(name + "_bodyat", (-AXLE_R, 0, -0.0195), 0, col, b)
    black = pm("chassis", (0.022, 0.023, 0.025), 0.5)
    # cab and hood, with the wheel arch cut out of the outline
    wx, wz, ar = 0.126, 0.0195, 0.0245
    z0 = 0.0260
    a0 = math.asin((z0 - wz) / ar)
    arch = [(wx + ar * math.cos(a), wz + ar * math.sin(a)) for a in [a0 + (math.pi - 2 * a0) * i / 18 for i in range(19)]]
    cab = [(0.054, z0), (0.054, 0.1150), (0.0575, 0.1205), (0.0630, 0.1225), (0.0860, 0.1225), (0.0905, 0.1200), (0.1060, 0.0875), (0.1110, 0.0845), (0.1440, 0.0790), (0.1520, 0.0745), (0.1550, 0.0660), (0.1550, z0)] + arch
    tb.xz_solid(name + "_cab", cab, -0.0435, 0.0435, col, paint, g, 0.0022)
    glass = pm("truckglass", (0.012, 0.016, 0.020), 0.10, **{"Specular IOR Level": 0.05})
    gasket = pm("gasket", (0.018, 0.018, 0.019), 0.6)
    for s in (-1, 1):
        y = s * 0.0435
        win = [(0.0625, 0.0885), (0.0625, 0.1145), (0.0850, 0.1145), (0.0975, 0.0885)]
        big = [(0.0610, 0.0870), (0.0610, 0.1160), (0.0860, 0.1160), (0.0999, 0.0870)]
        tb.xz_solid(f"{name}_gasket{s}", big, min(y, y + s * 0.0003), max(y, y + s * 0.0003), col, gasket, g, 0)
        tb.xz_solid(f"{name}_side{s}", win, min(y, y + s * 0.0006), max(y, y + s * 0.0006), col, glass, g, 0.0002)
        ln = [((0.0005, 0.0003, 0.0820), (0.0590, y, 0.0760)), ((0.0005, 0.0003, 0.0500), (0.1005, y, 0.0610)), ((0.0415, 0.0003, 0.0005), (0.0797, y, 0.0352))]
        tb.boxes(f"{name}_doorline{s}", ln, col, gasket, g)
        bx(f"{name}_handle{s}", (0.0075, 0.0018, 0.0016), (0.0655, y + s * 0.0010, 0.0800), col, chrome(), g, 0.0005)
        bx(f"{name}_step{s}", (0.030, 0.010, 0.003), (0.080, s * 0.0400, 0.0235), col, black, g, 0.0006)
        tb.rods(f"{name}_mirrorarm{s}", [((0.0985, s * 0.0430, 0.0900), (0.1010, s * 0.0530, 0.0960), 0.0006), ((0.0960, s * 0.0430, 0.1060), (0.1010, s * 0.0530, 0.1020), 0.0006)], col, black, g)
        bx(f"{name}_mirror{s}", (0.0028, 0.0072, 0.0150), (0.1010, s * 0.0545, 0.0985), col, black, g, 0.0009)
        tb.boxes(f"{name}_fender{s}", [((0.0560, 0.0006, 0.0008), (0.1265, s * 0.0436, 0.0520))], col, gasket, g)
        o = e2f.lathe(f"{name}_lampring{s}", [(0, 0), (0, 0.0062), (0.0016, 0.0058), (0.0016, 0.0049), (0.0006, 0.0047), (0.0006, 0)], 32, col, [chrome()])
        o.location = (0.1549, s * 0.0330, 0.0560)
        P(o, g)
        o = tm.ball(f"{name}_lens{s}", 0.0048, (0.1553, s * 0.0330, 0.0560), col, pm("lens", (0.62, 0.62, 0.58), 0.08, **{"Coat Weight": 1.0}), 24, g, squash=0.35)
        bx(f"{name}_blinker{s}", (0.0016, 0.0072, 0.0032), (0.1554, s * 0.0330, 0.0455), col, pm("blinker", (0.50, 0.20, 0.03), 0.25), g, 0.0005)
    sl = math.degrees(math.atan2(0.0155, 0.0325))
    bx(name + "_wsgasket", (0.0008, 0.0790, 0.0330), (0.0984, 0, 0.1040), col, gasket, g, 0, rot=(0, -sl, 0))
    bx(name + "_windshield", (0.0016, 0.0760, 0.0300), (0.0984, 0, 0.1040), col, glass, g, 0.0003, rot=(0, -sl, 0))
    bx(name + "_rearwindow", (0.0012, 0.0480, 0.0200), (0.0537, 0, 0.1020), col, glass, g, 0.0003)
    bx(name + "_grille", (0.0012, 0.0460, 0.0250), (0.1552, 0, 0.0560), col, gasket, g, 0.0004)
    tb.boxes(name + "_grillebars", [((0.0016, 0.0450, 0.0016), (0.1558, 0, 0.0460 + 0.0040 * i)) for i in range(6)], col, chrome(), g, 0.0003)
    bx(name + "_bumper", (0.0055, 0.0920, 0.0110), (0.1575, 0, 0.0325), col, chrome(), g, 0.0014)
    for i, y in enumerate((-0.022, 0.0, 0.022)):
        bx(f"{name}_marker{i}", (0.0040, 0.0050, 0.0018), (0.0835, y, 0.1232), col, pm("blinker", (0.50, 0.20, 0.03), 0.25), g, 0.0005)
    # chassis and bed
    tb.boxes(name + "_rails", [((0.290, 0.0060, 0.0100), (0.002, s * 0.0170, 0.0310)) for s in (-1, 1)], col, black, g, 0.0006)
    tb.boxes(name + "_cross", [((0.0050, 0.0920, 0.0060), (x, 0, 0.0385)) for x in (-0.140, -0.105, -0.070, -0.035, 0.0, 0.035)], col, black, g, 0.0005)
    tm.cyl(name + "_tank", 0.0095, -0.018, 0.018, col, m["alu"], seg=32).matrix_world
    tank = bpy.data.objects[name + "_tank"]
    tank.rotation_euler = (0, 0, 0)
    tank.location = (0.012, -0.0292, 0.0270)
    P(tank, g)
    x0, x1, hw = TAIL, 0.047, 0.0490
    steel = enamel("bedsteel", (0.060, 0.064, 0.070), 0.45, 0.15)
    n = 7
    pw = (2 * hw - 0.006) / n
    bedwood = cached("mb_bedwood", lambda: tm.mat_wood("mb_bedwood", (0.17, 0.105, 0.055), (0.33, 0.225, 0.130), rough=0.68, coat=0.0, grain=2.2))
    for i in range(n):
        bx(f"{name}_plank{i}", (x1 - x0 - 0.005, pw - 0.0006, 0.0046), ((x0 + x1) / 2, -hw + 0.003 + pw * (i + 0.5), DECK - 0.0024 - 0.0001 * (i % 2)), col, bedwood, g, 0.0004)
    for s in (-1, 1):
        bx(f"{name}_sill{s}", (x1 - x0, 0.0030, 0.0088), ((x0 + x1) / 2, s * (hw - 0.0015), DECK - 0.0044), col, steel, g, 0.0005)
        tb.boxes(f"{name}_pockets{s}", [((0.0060, 0.0022, 0.0070), (x, s * (hw + 0.0010), DECK - 0.0048)) for x in (-0.135, -0.090, -0.045, 0.0, 0.035)], col, steel, g, 0.0004)
    bx(name + "_tailbar", (0.0030, 2 * hw, 0.0088), (x0 + 0.0016, 0, DECK - 0.0045), col, steel, g, 0.0005)
    for s in (-1, 1):
        bx(f"{name}_taillamp{s}", (0.0022, 0.0090, 0.0040), (x0 - 0.0006 + 0.0006, s * 0.0385, DECK - 0.0106), col, pm("taillamp", (0.20, 0.010, 0.010), 0.2), g, 0.0004)
        bx(f"{name}_flap{s}", (0.0010, 0.0230, 0.0200), (-0.1260, s * 0.0345, 0.0240), col, pm("rubber", (0.016, 0.016, 0.017), 0.72), g, 0)
    head = [((x1 - 0.0005, s * y, DECK - 0.002), (x1 - 0.0005, s * y, DECK + 0.050), 0.0017) for s in (-1, 1) for y in (0.0160, 0.0465)]
    head += [((x1 - 0.0005, -0.0465, DECK + z), (x1 - 0.0005, 0.0465, DECK + z), 0.0015) for z in (0.016, 0.033, 0.050)]
    tb.rods(name + "_headrack", head, col, steel, g, 12)
    # wheels stay on the road
    for s in (-1, 1):
        _wheel(col, r, f"{name}_wf{s}", 0.126, s * 0.0375, side=s)
        _wheel(col, r, f"{name}_wr{s}", AXLE_R, s * 0.0415, side=s)
        _wheel(col, r, f"{name}_wi{s}", AXLE_R, s * 0.0290, side=s)
    tb.rods(name + "_axles", [((x, -0.036, 0.0195), (x, 0.036, 0.0195), 0.0028) for x in (AXLE_R, 0.126)], col, black, r, 12)
    return b


def _fridge(col, r, name):
    """Its root is the lower edge at the truck's tail; the body goes toward +x and up."""
    f = tm.root_at(name, (TAIL, 0, DECK), 0, col, r)
    white = enamel("fridge", (0.56, 0.565, 0.56), 0.22, 0.6)
    dark = pm("gasket", (0.018, 0.018, 0.019), 0.6)
    D, W, H = FR_D, FR_W, FR_H
    dt = 0.0052
    bx(name + "_case", (D, W - dt, H - 0.0016), (D / 2, dt / 2, 0.0016 + (H - 0.0016) / 2), col, white, f, 0.0014)
    bx(name + "_seal", (D - 0.0024, 0.0016, H - 0.0060), (D / 2, -W / 2 + dt + 0.0000, 0.0016 + (H - 0.0016) / 2), col, dark, f, 0)
    split = H * 0.66
    for nm, z0, z1 in (("low", 0.0050, split - 0.0007), ("high", split + 0.0007, H)):
        bx(f"{name}_door_{nm}", (D, dt - 0.0010, z1 - z0), (D / 2, -W / 2 + (dt - 0.0010) / 2, (z0 + z1) / 2), col, white, f, 0.0015)
    bx(name + "_kick", (D - 0.003, 0.0016, 0.0032), (D / 2, -W / 2 + dt - 0.0006, 0.0030), col, dark, f, 0)
    hx = 0.0050
    for nm, z0, z1 in (("low", split - 0.0260, split - 0.0045), ("high", split + 0.0045, split + 0.0185)):
        y = -W / 2 - 0.0022
        tb.rods(f"{name}_handle_{nm}", [((hx, y, z0), (hx, y, z1), 0.0009), ((hx, y, z0 + 0.0015), (hx, -W / 2 + 0.0003, z0 + 0.0015), 0.0008), ((hx, y, z1 - 0.0015), (hx, -W / 2 + 0.0003, z1 - 0.0015), 0.0008)], col, chrome(), f, 12)
    bx(name + "_hinge", (0.0060, 0.0050, 0.0009), (D - 0.0055, -W / 2 + 0.0034, H + 0.0002), col, chrome(), f, 0.0003)
    bx(name + "_coil", (D - 0.006, 0.0014, H * 0.72), (D / 2, W / 2 + 0.0004, H * 0.46), col, dark, f, 0)
    tb.rods(name + "_feet", [((x, y, 0.0), (x, y, 0.0022), 0.0018) for x in (0.0050, D - 0.0050) for y in (-W / 2 + 0.009, W / 2 - 0.005)], col, dark, f, 12)
    return f


def fridge_truck(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="ftruck"):
    """A small flatbed truck (cab to the right) on a strip of road, a fridge at the end of its bed. Strip 0.56 x 0.19."""
    r = tm.root_at(name, loc, yaw, col, parent)
    W, D = 0.560, 0.190
    z = tb.board(col, r, name + "_base", W, D, 0.018, loc=(-0.045, 0, 0))
    bx(name + "_tar", (W - 0.010, D - 0.010, 0.0016), (-0.045, 0, z + 0.0008), col, tb.asphalt(), r, 0.0003)
    z += 0.0016
    line = pm("roadline", (0.55, 0.54, 0.50), 0.75)
    tb.boxes(name + "_lines", [((W - 0.010, 0.0022, 0.0002), (-0.045, s * 0.0830, z + 0.0001)) for s in (-1, 1)], col, line, r)
    on = tm.root_at(name + "_on", (0, 0, z), 0, col, r)
    body = _truck(col, on, name, enamel("truckblue", (0.030, 0.135, 0.165), 0.26, 0.7))
    fr = _fridge(col, on, name + "_fridge")
    d = {"root": r, "body": body, "fridge": fr, "top": z + 0.124}
    set_fall(d, 0)
    return d


def _fall(t):
    """(x, z, angle, pitch of the truck) at t frames: tips over the tail, its top edge meets the road, the foot slides off."""
    squat = 0.9
    ta = math.acos(-DECK / FR_H)
    A, land = 38.0, float(LAND)
    if t <= A:
        k = 3.0
        s = max(0.0, t) / A
        th = ta * (math.cosh(k * s) - 1) / (math.cosh(k) - 1)
        pitch = -squat * (1 - tm.smoothstep(0.75, 1.0, s) * 0.6)
        return TAIL, DECK + (AXLE_R - TAIL) * math.sin(rad(pitch)), th, pitch
    q = t - A
    pitch = 0.75 * math.exp(-q / 7.0) * math.sin(q / 2.6) - 0.4 * squat * math.exp(-q / 2.0)
    if t <= land:
        u = (q / (land - A)) ** 2
        x, th = TAIL - 0.0075 * math.sqrt(u), ta + (math.pi / 2 - ta) * u
    else:
        x, th = TAIL - 0.0075, math.pi / 2
        for a, b, amp in ((land, land + 8, 5.5), (land + 8, land + 13, 1.6)):
            if a < t < b:
                th += rad(amp) * math.sin(math.pi * (t - a) / (b - a))
        x -= 0.006 * tm.smoothstep(land, land + 9, t)
    return x, -FR_H * math.cos(th), th, pitch


def set_fall(B, t, frame=None):
    x, z, th, pitch = _fall(t)
    f, b = B["fridge"], B["body"]
    f.location = (x, 0, z + 0.0002)
    f.rotation_euler = (0, -th, 0)
    b.rotation_euler = (0, rad(pitch), 0)
    _k(f, "location", frame)
    _k(f, "rotation_euler", frame)
    _k(b, "rotation_euler", frame)


def key_fall(B, f0, dur=60):
    for t in range(dur + 1):
        set_fall(B, t, f0 + t)
    for o in (B["fridge"], B["body"]):
        seq.set_linear(o, set(range(f0, f0 + dur + 1)))
    return f0 + LAND


# ----------------------------------------------------------------------------- ORG


def org_chart(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="org"):
    """Ten blank wooden blocks on thin brass rods, three levels, on a walnut board. 0.62 wide, 0.29 high."""
    r = tm.root_at(name, loc, yaw, col, parent)
    z0 = tb.board(col, r, name + "_base", 0.640, 0.130, 0.018)
    wood = tb.beech()
    mt = grayable(wood, name + "_topwood")
    mp = grayable(plate_brass(), name + "_topplate", gray=(0.215, 0.225, 0.245), keep=0.0)
    S = ((0.100, 0.040, 0.050), (0.082, 0.036, 0.042), (0.066, 0.034, 0.036))
    Z = (z0 + 0.222, z0 + 0.116, z0)
    top_x, mid_x = 0.0, (-0.205, 0.0, 0.205)

    def block(nm, lvl, x, mat, pl):
        w, d_, h = S[lvl]
        o = bx(nm, (w, d_, h), (x, 0, Z[lvl] + h / 2), col, mat, r, 0.0026)
        bx(nm + "_plate", (w * 0.66, 0.0012, h * 0.40), (x, -d_ / 2 - 0.0004, Z[lvl] + h / 2), col, pl, r, 0.0004)
        return o
    top = block(name + "_top", 0, top_x, mt, mp)
    rods, joints = [], []
    bus = (Z[0] + Z[1] + S[1][2]) / 2
    R = 0.0019
    rods.append(((0, 0, Z[0] + 0.004), (0, 0, bus), R))
    rods.append(((mid_x[0], 0, bus), (mid_x[2], 0, bus), R))
    joints += [(x, 0, bus) for x in mid_x]
    for i, x in enumerate(mid_x):
        block(f"{name}_mid{i}", 1, x, wood, plate_brass())
        rods.append(((x, 0, bus), (x, 0, Z[1] + S[1][2] - 0.004), R))
        b2 = (Z[1] + Z[2] + S[2][2]) / 2
        rods.append(((x, 0, Z[1] + 0.004), (x, 0, b2), R))
        rods.append(((x - 0.049, 0, b2), (x + 0.049, 0, b2), R))
        joints.append((x, 0, b2))
        for j, s in enumerate((-1, 1)):
            block(f"{name}_low{i}{j}", 2, x + s * 0.049, wood, plate_brass())
            rods.append(((x + s * 0.049, 0, b2), (x + s * 0.049, 0, Z[2] + S[2][2] - 0.004), R))
            joints.append((x + s * 0.049, 0, b2))
    tb.rods(name + "_rods", rods, col, brass(), r, 16)
    for i, p in enumerate(joints):
        tm.ball(f"{name}_joint{i}", 0.0034, p, col, brass(), 20, r)
    return {"root": r, "top_block": top, "mat_top": mt, "mat_top_plate": mp, "top": Z[0] + S[0][2]}


def key_top(B, frame, v):
    set_val(B["mat_top"], "gray", v, frame)
    set_val(B["mat_top_plate"], "gray", v, frame)


# ----------------------------------------------------------------------------- COINS

COIN_R, COIN_T = 0.0240, 0.0031
STACK_X = (-0.135, 0.020, 0.165)


def _mat_coin():
    """Worn brass-gold: reeded edge (bump), finger-dull faces."""
    def make():
        mat, nd, bsdf = e2f.material("mb_coin", Metallic=0.88, Roughness=0.3)
        co = e2f.object_coords(nd)
        info = nd.new("ShaderNodeObjectInfo")
        rnd = info.outputs["Random"]
        n = nd.noise(140.0, 4.0, 0.6, co)
        c = nd.mix(rnd, e2f.rgba(0.80, 0.62, 0.33), e2f.rgba(0.88, 0.73, 0.45))
        nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", n, 0.40), c, e2f.rgba(0.52, 0.36, 0.16)))
        nd.set(bsdf, "Roughness", nd.math("ADD", 0.28, nd.math("MULTIPLY", n, 0.26)))
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(co, sep.inputs[0])
        ang = nd.math("ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
        rr = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", sep.outputs["X"], sep.outputs["X"]), nd.math("MULTIPLY", sep.outputs["Y"], sep.outputs["Y"])))
        edge = nd.math("GREATER_THAN", rr, COIN_R - 0.0004)
        h = nd.math("MULTIPLY", nd.math("SINE", nd.math("MULTIPLY", ang, 72.0)), edge)
        nd.set(bsdf, "Normal", nd.bump(h, strength=0.35, distance=0.0003))
        return mat
    return cached("mb_coin", make)


def _coin_mesh(col):
    """One coin, its bottom at z = 0, axis Z, as a mesh that every coin shares: a raised rim and one raised ring, no design."""
    R, T = COIN_R, COIN_T
    prof = [(0.0003, 0), (0.0003, R - 0.0040), (0.0, R - 0.0034), (0.0, R - 0.0008), (0.0005, R), (T - 0.0005, R), (T, R - 0.0008), (T, R - 0.0034), (T - 0.0003, R - 0.0040), (T - 0.0003, R - 0.0085), (T, R - 0.0090), (T, R - 0.0096), (T - 0.0003, R - 0.0101), (T - 0.0003, 0)]
    bm = bmesh.new()
    seg = 72
    rings = []
    for z, q in prof:
        rings.append([bm.verts.new((0, 0, z))] if q == 0 else [bm.verts.new((q * math.cos(math.tau * i / seg), q * math.sin(math.tau * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new([a[0], b[j], b[i]] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]])
    o = e2f._finish("coin_proto", bm, col, 35, 0.0, [_mat_coin()])
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    return me


def coins(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="coins", tags=("AIRLINES\n$1.77B", "FINE\n$0.24B", "FAMILIES\n$500M"), counts=(89, 12, 25)):
    """Three stacks on a dark felt pad, one coin for every $20 million: 0.276, 0.037 and 0.078 high."""
    r = tm.root_at(name, loc, yaw, col, parent)
    felt = cached("mb_felt", lambda: tm.mat_flock("mb_felt", [(0.3, e2f.rgba(0.014, 0.018, 0.027)), (0.55, e2f.rgba(0.022, 0.027, 0.038)), (0.75, e2f.rgba(0.036, 0.042, 0.055))], scale=260.0, rough=1.0, bump=0.35))
    w, d_, c = 0.250, 0.125, 0.016
    pts = [(sx * (w - c) + c * math.cos(a), sy * (d_ - c) + c * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [rad(a0 + 15 * i) for i in range(7)]]
    tm.slab(name + "_pad", pts, 0.0, 0.005, col, felt, 0.0012, r)
    me = _coin_mesh(col)
    rnd = random.Random(7)
    stacks = []
    for k, (x, n) in enumerate(zip(STACK_X, counts)):
        s = tm.root_at(f"{name}_stack{k}", (x, 0.045, 0.005), 0, col, r)
        ox = oy = 0.0
        for i in range(n):
            ox = ox * 0.86 + rnd.uniform(-0.00035, 0.00035)
            oy = oy * 0.86 + rnd.uniform(-0.00035, 0.00035)
            o = e2f.link(bpy.data.objects.new(f"{name}_c{k}_{i}", me), col)
            o.location = (ox, oy, i * COIN_T)
            o.rotation_euler = (0, 0, rnd.uniform(0, math.tau))
            P(o, s)
        stacks.append(s)
        if tags and tags[k]:
            tm.tent_label(col, tags[k], (x, -0.084, 0.005), 0.104, 0.040, 0.0, r, f"{name}_tag{k}")
            bpy.data.objects[f"{name}_tag{k}_front_text"].data.size = min(0.0185, tm.fit(tags[k], 0.100, 1.0, 0.49))
    h = counts[2] * COIN_T
    sp = tm.spot(name + "_spot", (STACK_X[2] - 0.07, -0.25, 0.74), (STACK_X[2] - 0.004, 0.022, h * 0.5), 0.0, 13, 0.55, (1.0, 0.88, 0.70), col, 0.030)
    P(sp, r)
    return {"root": r, "stacks": stacks, "spot": sp, "top": 0.005 + counts[0] * COIN_T}


def key_light(B, frame, v, dim=0.5):
    li = B["spot"].data
    li.energy = SPOT_W * v
    _k(li, "energy", frame)
    if B.get("room"):
        if "_lights" not in B:
            B["_lights"] = [(o.data, o.data.energy) for o in B["room"]["col"].all_objects if o.type == "LIGHT"]
        for d, e in B["_lights"]:
            d.energy = e * (1 - v * (1 - dim))
            _k(d, "energy", frame)


# ----------------------------------------------------------------------------- PLUG

FUS_R, FUS_L, SKIN = 0.110, 0.380, 0.0032
WIN_Z = 0.026


def _rr(cx, cz, w, h, c, n=8):
    """A rounded rectangle in (x, z)."""
    return [(cx + sx * (w / 2 - c) + c * math.cos(a), cz + sz * (h / 2 - c) + c * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [rad(a0 + 90 * i / n) for i in range(n + 1)]]


def _prisms(outlines, name="cut"):
    """A cutter: every outline extruded along -Y, through the near side of the barrel only."""
    bm = bmesh.new()
    for pts in outlines:
        a = [bm.verts.new((x, -FUS_R * 1.4, z)) for x, z in pts]
        b = [bm.verts.new((x, -FUS_R * 0.30, z)) for x, z in pts]
        bm.faces.new(a)
        bm.faces.new(list(reversed(b)))
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((a[i], b[i], b[j], a[j]))
    return e2f._finish(name, bm, None, 0, 0.0, [])


def _shell(name, r0, r1, col, mat, length=FUS_L):
    return e2f.lathe(name, [(-length / 2, r0), (-length / 2, r1), (length / 2, r1), (length / 2, r0)], 256, col, [mat])


def _bool(o, steps):
    """Apply boolean cutters [(outlines, op)] to o, then give the curved faces the barrel's own true normals."""
    tmp = []
    for outl, op in steps:
        c = _prisms(outl)
        tmp.append(c)
        md = o.modifiers.new("b", "BOOLEAN")
        md.operation, md.object, md.solver = op, c, "EXACT"
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    o.modifiers.clear()
    old = o.data
    o.data = me
    bpy.data.meshes.remove(old)
    for c in tmp:
        bpy.data.objects.remove(c, do_unlink=True)
    radii = [math.hypot(v.co.y, v.co.z) for v in me.vertices]
    nors = [None] * len(me.loops)
    for p in me.polygons:
        p.use_smooth = True
        rs = [radii[i] for i in p.vertices]
        curved = max(rs) - min(rs) < 2e-4 and abs(p.normal.x) < 0.5
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            n = Vector((0, co.y, co.z)).normalized() if curved else p.normal.copy()
            nors[li] = -n if curved and n.dot(p.normal) < 0 else n
    me.normals_split_custom_set(nors)
    return o


def _mat_fuselage(marks=1.0):
    """Generic paint: white above, a slim slate line, pale gray belly; lap joints and rivet rows pressed in."""
    def make():
        mat, nd, bsdf = e2f.material(f"mb_fuselage{marks:g}", Roughness=0.27, **{"Coat Weight": 0.5, "Coat Roughness": 0.08})
        co = e2f.object_coords(nd)
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(co, sep.inputs[0])
        x, y, z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
        n = nd.noise(30.0, 4.0, 0.6, co)
        white = nd.mix(nd.math("MULTIPLY", n, 0.25), e2f.rgba(0.60, 0.605, 0.60), e2f.rgba(0.50, 0.505, 0.505))
        below = nd.math("LESS_THAN", z, -0.0480)
        band = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("ADD", z, 0.0455)), 0.0030)
        c = nd.mix(below, white, e2f.rgba(0.30, 0.315, 0.33))
        c = nd.mix(band, c, e2f.rgba(0.035, 0.085, 0.130))

        def near(v, pitch, off, half):
            f = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", v, 10 * pitch + off), pitch))
            return nd.math("LESS_THAN", nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", f, 0.5)), pitch), half)
        s = nd.math("MULTIPLY", nd.math("ARCTAN2", z, nd.math("MULTIPLY", y, -1.0)), FUS_R)     # arc length around the barrel
        seam = nd.math("MAXIMUM", near(x, 0.126, 0.063 + 0.021, 0.00035), near(s, 0.068, 0.034 + 0.015, 0.00035))
        riv_x = nd.math("MULTIPLY", near(x, 0.0315, 0.0, 0.00055), near(s, 0.0050, 0.0, 0.00055))
        riv_s = nd.math("MULTIPLY", near(s, 0.068, 0.034 + 0.015 + 0.0028, 0.00055), near(x, 0.0050, 0.0, 0.00055))
        riv = nd.math("MAXIMUM", riv_x, riv_s)
        mark = nd.math("ADD", nd.math("MULTIPLY", seam, 0.55), nd.math("MULTIPLY", riv, 0.22), clamp=True)
        nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", mark, marks), c, e2f.rgba(0.10, 0.105, 0.11)))
        nd.set(bsdf, "Roughness", nd.math("ADD", 0.24, nd.math("MULTIPLY", n, 0.12)))
        return mat
    return cached(f"mb_fuselage{marks:g}", make)


def plug_model(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="plug", tag="OREGON"):
    """A cabin section on two cradles: eleven windows, the eighth one in a door-sized plug that stands 5 mm proud of its
    frame with a dark gap all around. 0.42 wide, 0.32 high (about 1:17)."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    z0 = tb.board(col, r, name + "_base", 0.430, 0.190, 0.018)
    b = tm.root_at(name + "_barrel", (0, 0, z0 + 0.066 + FUS_R), 0, col, r)
    paint, glass = _mat_fuselage(), tb.dark_glass()
    primer = enamel("primer", (0.20, 0.235, 0.12), 0.55, 0.05)
    cream = pm("lining", (0.46, 0.45, 0.42), 0.7)
    dark = pm("gap", (0.006, 0.006, 0.007), 0.9)
    pitch, ww, wh, wc = 0.0315, 0.0150, 0.0215, 0.0062
    xs = [(i - 5) * pitch for i in range(11)]
    PX = xs[7]
    pw, ph, pz = 0.0420, 0.0800, 0.0135
    hole, body = _rr(PX, pz, pw + 0.0030, ph + 0.0030, 0.0075), _rr(PX, pz, pw, ph, 0.0062)
    others = [x for x in xs if x != PX]
    win = lambda x, g=0.0: _rr(x, WIN_Z, ww + 2 * g, wh + 2 * g, wc + g)
    R = FUS_R

    def part(nm, r0, r1, mat, steps, par):
        return P(_bool(_shell(f"{name}_{nm}", r0, r1, col, mat), steps), par)
    part("skin", R - SKIN, R, paint, [([win(x) for x in others] + [hole], "DIFFERENCE")], b)
    part("bezels", R - 0.0005, R + 0.00035, m["alu"], [([win(x, 0.0011) for x in others], "INTERSECT"), ([win(x) for x in others], "DIFFERENCE")], b)
    part("panes", R - 0.0030, R - 0.0018, glass, [([win(x, 0.0016) for x in others], "INTERSECT")], b)
    part("well", R - 0.0130, R - 0.0118, dark, [([_rr(PX, pz, pw + 0.014, ph + 0.014, 0.008)], "INTERSECT")], b)
    part("jamb", R - 0.0125, R - SKIN + 0.0003, dark, [([_rr(PX, pz, pw + 0.014, ph + 0.014, 0.008)], "INTERSECT"), ([_rr(PX, pz, pw + 0.0032, ph + 0.0032, 0.0076)], "DIFFERENCE")], b)
    # the plug: the same skin, its own window, moved straight out
    a = math.asin(pz / R)
    pl = tm.root_at(name + "_panel", (0, -0.0050 * math.cos(a), 0.0050 * math.sin(a)), 0, col, b)
    part("panel", R - 0.0052, R, _mat_fuselage(0.0), [([body], "INTERSECT"), ([win(PX)], "DIFFERENCE")], pl)
    part("panel_bezel", R - 0.0005, R + 0.00035, m["alu"], [([win(PX, 0.0011)], "INTERSECT"), ([win(PX)], "DIFFERENCE")], pl)
    part("panel_pane", R - 0.0030, R - 0.0018, glass, [([win(PX, 0.0016)], "INTERSECT")], pl)
    # inside, as the open ends show it: lining, frames, floor, hold
    P(_shell(name + "_lining", R - 0.0165, R - 0.0150, col, cream, FUS_L - 0.010), b)
    for i, x in enumerate((-FUS_L / 2 + 0.0030, FUS_L / 2 - 0.0030)):
        o = e2f.lathe(f"{name}_frame{i}", [(x - 0.0016, R - 0.0150), (x - 0.0016, R - SKIN), (x + 0.0016, R - SKIN), (x + 0.0016, R - 0.0150)], 128, col, [primer])
        P(o, b)
    fw = math.sqrt((R - 0.0165) ** 2 - 0.030 ** 2)
    bx(name + "_floor", (FUS_L - 0.012, 2 * fw - 0.0015, 0.0050), (0, 0, -0.0300), col, pm("floor", (0.15, 0.16, 0.18), 0.85), b, 0.0004)
    st = []
    for i in range(36):
        q = math.tau * i / 36
        st.append(((-FUS_L / 2 + 0.0008, (R - 0.0058) * math.cos(q), (R - 0.0058) * math.sin(q)), (FUS_L / 2 - 0.0008, (R - 0.0058) * math.cos(q), (R - 0.0058) * math.sin(q)), 0.0013))
    yh, zh = pw, ph      # stringers stop short of the plug's well
    st = [s for s in st if not (s[0][1] < 0 and pz - zh / 2 - 0.012 < s[0][2] < pz + zh / 2 + 0.012)]
    tb.rods(name + "_stringers", st, col, primer, b, 8)
    # cradles: satin steel saddles with a felt edge
    for i, x in enumerate((-0.125, 0.125)):
        arc = [(q * math.cos(t), q * math.sin(t)) for q in [R + 0.0024] for t in [rad(222 + (318 - 222) * j / 24) for j in range(25)]]
        zb = -(0.066 + R)
        out = arc + [(0.060, zb), (-0.060, zb)]
        P(e2f.prism(f"{name}_cradle{i}", out, x - 0.0050, x + 0.0050, col, m["matte_black"], 0.0010), b)
        ft = [(q * math.cos(t), q * math.sin(t)) for q, rng in ((R + 0.0003, range(25)), (R + 0.0026, range(24, -1, -1))) for t in [rad(222 + 96 * j / 24) for j in rng]]
        P(e2f.prism(f"{name}_pad{i}", ft, x - 0.0062, x + 0.0062, col, pm("saddlefelt", (0.055, 0.058, 0.062), 0.95), 0), b)
    d = {"root": r, "barrel": b, "panel": pl, "panel_at": (PX, -R, z0 + 0.066 + R + pz), "top": z0 + 0.066 + 2 * R}
    if tag:
        t = tm.tag_on_stand(col, tag, (0.262, -0.075, 0), 0.052, max(0.086, 0.0135 * len(tag) + 0.012), 0.036, "white_paper", 0, 8, r, name + "_tag")
        d["tag"] = t
    return d


# ----------------------------------------------------------------------------- SCALE

ARROW_LINE = "ERRONEOUS AOA \u2192 MCAS"


def balance(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="balance"):
    """A small brass balance: turned foot, column, beam, needle and two hanging pans. 0.25 wide, 0.27 high."""
    r = tm.root_at(name, loc, yaw, col, parent)
    br, sat = brass(), plate_brass()
    bx(name + "_foot", (0.150, 0.092, 0.016), (0, 0, 0.010), col, tb.walnut(), r, 0.0030)
    tb.rods(name + "_feet", [((x, y, 0), (x, y, 0.003), 0.006) for x in (-0.062, 0.062) for y in (-0.033, 0.033)], col, tm.mats()["matte_black"], r, 20)
    H = 0.238
    prof = [(0.018, 0), (0.018, 0.0230), (0.021, 0.0230), (0.0245, 0.0190), (0.0270, 0.0110), (0.0330, 0.0068), (0.0400, 0.0060), (0.0440, 0.0088), (0.0480, 0.0060), (0.0560, 0.0050), (0.1300, 0.0042), (0.1700, 0.0040), (0.1740, 0.0066), (0.1780, 0.0042),
            (H - 0.014, 0.0038), (H - 0.010, 0.0062), (H - 0.004, 0.0062), (H - 0.001, 0.0040), (H - 0.001, 0)]
    tm.vlathe(name + "_column", prof, 48, col, [br], parent=r)
    bm_y = -0.0105                                                    # beam and needle hang in front of the column
    tb.rods(name + "_pivot", [((0, 0.006, H - 0.007), (0, bm_y - 0.006, H - 0.007), 0.0026)], col, tm.mats()["steel"], r, 20)
    beam = tm.root_at(name + "_beam", (0, bm_y, H - 0.007), 0, col, r)
    A = 0.100
    up = [(-A, 0.0030), (-A * 0.55, 0.0072), (-0.016, 0.0088), (0, 0.0135), (0.016, 0.0088), (A * 0.55, 0.0072), (A, 0.0030)]
    lo = [(A, -0.0022), (A * 0.5, -0.0008), (0.012, -0.0052), (-0.012, -0.0052), (-A * 0.5, -0.0008), (-A, -0.0022)]
    tb.xz_solid(name + "_bar", up + lo, -0.0019, 0.0019, col, sat, beam, 0.0006)
    o = tb.disc_y(name + "_hub", [(0, 0), (0, 0.0074), (0.0016, 0.0068), (0.0026, 0.0030), (0.0026, 0)], col, [br], beam, loc=(0, -0.0019, 0.0006), seg=32)
    tm.ball(name + "_finial", 0.0036, (0, 0, 0.0160), col, br, 20, beam)
    tb.xz_solid(name + "_needle", [(-0.0015, -0.004), (0.0015, -0.004), (0.0004, -0.066), (-0.0004, -0.066)], -0.0012, -0.0004, col, tm.mats()["matte_black"], beam, 0)
    arc = [(q * math.sin(t), -q * math.cos(t)) for q, rng in ((0.073, range(17)), (0.062, range(16, -1, -1))) for t in [rad(-20 + 40 * j / 16) for j in rng]]
    dial = tb.xz_solid(name + "_dial", [(x, z + H - 0.007) for x, z in arc], bm_y + 0.0026, bm_y + 0.0038, col, pm("dialface", (0.60, 0.57, 0.48), 0.5), r, 0.0002)
    tb.rods(name + "_dialarm", [((0, 0.0, H - 0.007 - 0.067), (0, bm_y + 0.003, H - 0.007 - 0.067), 0.0018)], col, br, r, 12)
    tk = []
    for j in range(-6, 7):
        t = rad(j * 3.0)
        q0 = 0.0645 if j % 2 == 0 else 0.0675
        tk.append(((q0 * math.sin(t), bm_y + 0.0025, H - 0.007 - q0 * math.cos(t)), (0.0715 * math.sin(t), bm_y + 0.0025, H - 0.007 - 0.0715 * math.cos(t)), 0.00035))
    tb.rods(name + "_ticks", tk, col, tm.mats()["ink"], r, 6)
    pans = []
    for s in (-1, 1):
        p = tm.root_at(f"{name}_pan{s}", (s * (A - 0.003), 0, 0.0004), 0, col, beam)
        Lp, Rp = 0.118, 0.036
        tb.rods(f"{name}_hook{s}", [((0, -0.0045, 0), (0, 0.0045, 0), 0.0011), ((0, -0.0040, 0), (0, -0.0040, -0.010), 0.0008), ((0, 0.0040, 0), (0, 0.0040, -0.010), 0.0008), ((0, -0.0048, -0.010), (0, 0.0048, -0.010), 0.0011)], col, br, p, 10)
        ch = []
        for k in range(3):
            a = math.tau * (k / 3) + rad(90)
            ch.append(((0, 0, -0.0100), (Rp * 0.965 * math.cos(a), Rp * 0.965 * math.sin(a), -Lp), 0.00060))
        tb.rods(f"{name}_wires{s}", ch, col, br, p, 8)
        dish = [(-Lp - 0.0080, 0), (-Lp - 0.0078, 0.0180), (-Lp - 0.0052, 0.0290), (-Lp + 0.0002, Rp), (-Lp + 0.0012, Rp + 0.0004), (-Lp + 0.0014, Rp - 0.0008), (-Lp - 0.0040, 0.0282), (-Lp - 0.0064, 0.0178), (-Lp - 0.0066, 0)]
        tm.vlathe(f"{name}_dish{s}", dish, 64, col, [sat], parent=p)
        wz = -Lp - 0.0066
        wt = [(wz, 0), (wz, 0.0092), (wz + 0.0005, 0.0098), (wz + 0.0125, 0.0098), (wz + 0.0135, 0.0086), (wz + 0.0140, 0.0036), (wz + 0.0165, 0.0030), (wz + 0.0180, 0.0050), (wz + 0.0200, 0.0052), (wz + 0.0212, 0.0036), (wz + 0.0212, 0)]
        tm.vlathe(f"{name}_weight{s}", wt, 40, col, [br], parent=p)
        pans.append(p)
    return {"root": r, "beam": beam, "pans": pans, "top": H + 0.012}


def key_tip(B, frame, deg):
    B["beam"].rotation_euler = (0, -rad(deg), 0)
    _k(B["beam"], "rotation_euler", frame)
    for p in B["pans"]:
        p.rotation_euler = (0, rad(deg), 0)
        _k(p, "rotation_euler", frame)


def cover(col, title="FINAL REPORT", line=ARROW_LINE, loc=(0, 0, 0), yaw=0.0, parent=None, name="cover", size=(0.175, 0.235), strip=(0.045, 0.095, 0.150)):
    """A bound report lying flat (read from -Y): title, gray text lines, one shared line that a highlighter can cross.
    Returns root, mark (the stroke)."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    W, D = size
    th = 0.0090
    bx(name + "_back", (W, D, 0.0008), (0, 0, 0.0004), col, m["box_dark"], r, 0)
    bx(name + "_pages", (W - 0.004, D - 0.004, th - 0.0016), (0, 0, th / 2), col, m["white_paper"], r, 0)
    bx(name + "_sheet", (W, D, 0.0008), (0, 0, th - 0.0004), col, m["white_paper"], r, 0.0002)
    sw = 0.017
    bx(name + "_spine", (sw, D + 0.0006, th + 0.0010), (-W / 2 + sw / 2 - 0.0008, 0, (th + 0.0010) / 2), col, pm(name + "_strip", strip, 0.55), r, 0.0008)
    x0, x1 = -W / 2 + sw + 0.011, W / 2 - 0.012
    w, xc, z = x1 - x0, (x0 + x1) / 2, th
    ink = m["ink"]
    tl = title.split("\n")
    ts = min(0.0240, tm.fit(title, w, 1.0, 0.49))
    yt = D / 2 - 0.016 - ts * len(tl) / 2
    tm.label(name + "_title", title, ts, (x0, yt, z + 0.0001), col, ink, r, pitch=0, extrude=0.00006, align="LEFT")
    yr = yt - ts * len(tl) / 2 - 0.007
    gray = pm("textbar", (0.34, 0.335, 0.32), 0.8)
    rnd = random.Random(title)
    yl = yr - 0.066
    bars = [((w, 0.0011, 0.0002), (xc, yr, z + 0.0001))]
    tb.boxes(name + "_rule", bars, col, ink, r)
    q = []
    for y in [yr - 0.014 - 0.0105 * i for i in range(4)] + [yl - 0.019 - 0.0105 * i for i in range(int((yl - 0.019 + D / 2 - 0.016) / 0.0105))]:
        ww = w * rnd.uniform(0.72, 1.0)
        q.append(((ww, 0.0030, 0.0002), (x0 + ww / 2, y, z + 0.0001)))
    tb.boxes(name + "_bars", q, col, gray, r)
    ls = min(0.0160, tm.fit(line, w - 0.002, 1.0, 0.475))
    tm.label(name + "_line", line, ls, (x0 + 0.002, yl, z + 0.0004), col, ink, r, pitch=0, extrude=0.00006, align="LEFT")
    k = tm.root_at(name + "_mark", (x0 - 0.002, yl, z + 0.00016), 0, col, r)
    bx(name + "_stroke", (w + 0.004, ls * 1.35, 0.0001), ((w + 0.004) / 2, 0, 0), col, pm("marker_ink", (0.78, 0.66, 0.06), 0.6), k, 0)
    d = {"root": r, "mark": k}
    k.scale = (0.0001, 1, 1)
    return d


def scale_set(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="scaleset", titles=("FINAL REPORT", "COMMENTS"), line=ARROW_LINE):
    """The balance between and just behind two reports lying on the table. 0.56 wide, 0.36 deep."""
    r = tm.root_at(name, loc, yaw, col, parent)
    d = balance(col, (0, 0.085, 0), 0, r, name + "_balance")
    a = cover(col, titles[0], line, (-0.172, -0.060, 0), 4, r, name + "_coverL")
    b = cover(col, titles[1], line, (0.172, -0.060, 0), -4, r, name + "_coverR", strip=(0.15, 0.16, 0.175))
    return {**d, "root": r, "balance": d["root"], "covers": [a, b]}


def key_mark(B, frame, v):
    for c in B["covers"]:
        c["mark"].scale = (max(0.0001, v), 1, 1)
        _k(c["mark"], "scale", frame)


# ----------------------------------------------------------------------------- states

ROOM = dict(tb.ROOM)
AT = (0.0, -0.08, 0.0)
MODELS = {"LADDER": (ladder, -8), "FRIDGE": (fridge_truck, 0), "ORG": (org_chart, 0), "COINS": (coins, 0), "PLUG": (plug_model, 0), "SCALE": (scale_set, 0)}
ROOM_OVER = {}


def build_bits(state, scene=None, room=True, **kw):
    """The table room (room=True; "DESK" = the bright desk instead) and one state's model at AT. Returns the model's dict plus "col" and "room"."""
    rm, at = None, AT
    if room == "DESK":
        import desk
        desk.daylight_world(scene or bpy.context.scene)
        rm = desk.build_desk("BARE", calendar=False, planner=False, dressing="back")
        at = (0.0, -0.10, rm["top"])
        seq.fix_path()
    elif room:
        from table import build_table
        rm = build_table(**{**ROOM, **ROOM_OVER.get(state, {})})
        seq.fix_path()
    col = e2f.collection("maxbits_" + state.lower())
    fn, yaw = MODELS[state]
    d = fn(col, at, yaw, **kw)
    d["col"], d["room"] = col, rm
    return d


VIEWS = {   # state: [(view, target, az, dist, height above target, lens, fstop)]
    "LADDER": [("ladder", (0.0, -0.08, 0.182), 94, 1.36, 0.17, 50, 2.8), ("rungs", (0.0, -0.10, 0.215), 100, 0.92, 0.07, 50, 4.0), ("base", (0.0, -0.12, 0.098), 84, 0.86, 0.13, 50, 4.0)],
    "FRIDGE": [("truck", (-0.045, -0.08, 0.072), 80, 1.08, 0.20, 50, 2.8), ("fridge", (-0.150, -0.08, 0.070), 103, 0.72, 0.13, 50, 4.0)],
    "ORG": [("org", (0.0, -0.08, 0.150), 92, 1.42, 0.17, 50, 2.8), ("top", (0.0, -0.08, 0.235), 103, 0.80, 0.05, 50, 4.0)],
    "COINS": [("coins", (0.0, -0.08, 0.140), 94, 1.16, 0.30, 50, 2.8), ("families", (0.120, -0.08, 0.052), 80, 0.72, 0.22, 50, 4.0)],
    "PLUG": [("plug", (0.025, -0.08, 0.150), 80, 1.30, 0.17, 50, 2.8), ("gap", (0.063, -0.19, 0.205), 116, 0.52, 0.06, 50, 5.6)],
    "SCALE": [("scale", (0.0, -0.08, 0.072), 91, 1.20, 0.47, 50, 3.2), ("covers", (0.0, -0.155, 0.015), 91, 0.62, 0.66, 50, 5.6)],
}


def view(state, name):
    return next(v[1:] for v in VIEWS[state] if v[0] == name)


def on(v, B):
    """A view moved from the model table to where build_bits put the model in another room."""
    if B is None:
        return v
    d = B["root"].location - Vector(AT)
    return (tuple(a + b for a, b in zip(v[0], d)), *v[1:])


def view_pose(state, name, B=None):
    """A view as a pose for seq.shot_cam; give B when it was built with room="DESK"."""
    t, az, dist, h, lens, fs = on(view(state, name), B)
    return seq.pose(t, az, dist, h, lens=lens, fstop=fs)


def camera(name, target, az, dist, height, lens=50, fstop=2.8):
    from table import camera as cam
    return cam(name, target, az, dist, height, lens, fstop)


# what each frame of a state's test .blend shows: (view, its pose of the moving parts)
DEMO = {
    "LADDER": [("ladder", 0), ("ladder", 1), ("rungs", 0.5), ("base", 1)],
    "FRIDGE": [("truck", 0), ("truck", 26), ("truck", 34), ("truck", 41), ("truck", 60), ("fridge", 0), ("fridge", 30), ("fridge", 38), ("fridge", 41), ("fridge", 48), ("fridge", 60)],
    "ORG": [("org", 0), ("org", 1), ("top", 1)],
    "COINS": [("coins", 0), ("coins", 1), ("families", 0), ("families", 1)],
    "PLUG": [("plug", 0), ("gap", 0)],
    "SCALE": [("scale", 0), ("scale", 1), ("covers", 1)],
}


DEMO["SCALE_DESK"] = [("scale", 1)]       # the same model on the DESK


def demo(state, B, i, v):
    if state == "LADDER":
        key_marker(B, i, 1 + (1.0 if v == 0.5 else 0.0))
        key_gray(B, i, 1.0 if v == 1 else 0.0)
    elif state == "FRIDGE":
        set_fall(B, v, i)
    elif state == "ORG":
        key_top(B, i, v)
    elif state == "COINS":
        key_light(B, i, v)
    elif state.startswith("SCALE"):
        key_tip(B, i, 4.0 * v)
        key_mark(B, i, v)


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:]
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1]
    rows = DEMO[STATE]
    scene = e2f.reset(frames=len(rows))
    e2f.cycles(scene, samples=48, threshold=0.03)
    ON_DESK = STATE.endswith("_DESK")
    STATE_ = STATE.replace("_DESK", "")
    B = build_bits(STATE_, scene, room="DESK" if ON_DESK else True)
    for i, (nm, v) in enumerate(rows):
        e2f.cut_to(scene, camera(f"cam_{i}_{nm}", *on(view(STATE_, nm), B if ON_DESK else None)), i)
        demo(STATE, B, i, v)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, [f"{i}:{n}" for i, (n, _) in enumerate(rows)], f"build {time.time() - t0:.1f}s", "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), flush=True)
