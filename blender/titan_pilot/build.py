"""Pilot: Titan shots 27-30 (video frames 3336-4005) rebuilt as photoreal 3D.

Run:  blender -b --factory-startup -P blender/titan_pilot/build.py -- out/pilot/titan_pilot.blend
Timing comes from cues.json (exported from src/titan/data.ts), so every move lands on its word.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import e2f  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "titan_pilot.blend")

CUES = json.load(open(os.path.join(HERE, "cues.json")))


def W(sentence, word, nth=1):
    """Frame (0-based, local to the pilot) of a spoken word."""
    hits = [w for w in CUES["words"] if w["s"] == sentence and w["w"].lower().strip(".,") == word.lower()]
    return hits[nth - 1]["f"]


SHOT = {s["n"]: s for s in CUES["shots"]}
CUT = SHOT[28]["from"]  # slice shot ends, hull shots begin

scene = e2f.reset(fps=CUES["fps"], frames=CUES["frames"])
e2f.cycles(scene, samples=64, threshold=0.03)
e2f.world(scene)

room = e2f.collection("room")
hull_set = e2f.collection("hull")
slice_set = e2f.collection("slice")

# ----------------------------------------------------------------------------- materials
carbon = e2f.mat_carbon()
cutface = e2f.mat_cutface()
adhesive = e2f.mat_plain("adhesive", (0.30, 0.22, 0.11), rough=0.45)
titanium = e2f.mat_metal("titanium", (0.50, 0.49, 0.47), rough=0.31)
steel = e2f.mat_metal("steel", (0.25, 0.25, 0.26), rough=0.36, aniso=0.0)
orange = e2f.mat_paint("paint_orange", (0.62, 0.13, 0.008))
blue = e2f.mat_paint("paint_blue", (0.03, 0.10, 0.28), wear=0.8)
concrete = e2f.mat_concrete()
wall = e2f.mat_plain("wall", (0.018, 0.026, 0.050), rough=0.65)
ceiling = e2f.mat_plain("ceiling", (0.02, 0.02, 0.022), rough=0.8)
white = e2f.mat_plain("fixture", (0.6, 0.6, 0.58), rough=0.5)
label = e2f.mat_plain("label", (0.80, 0.74, 0.58), rough=0.55, emission=0.55)
arrow_mat = e2f.mat_plain("arrow", (0.50, 0.03, 0.02), rough=0.35, emission=0.08, **{"Coat Weight": 0.6})
acrylic = e2f.mat_glass()
black = e2f.mat_plain("black", (0.004, 0.004, 0.004), rough=0.9)
tube_mat, _ = e2f.mat_emission("tube_light", (1.0, 0.97, 0.92), 9.0)
ink = e2f.mat_plain("ink", (0.012, 0.010, 0.010), rough=0.6)
manila = e2f.mat_plain("manila", (0.55, 0.42, 0.22), rough=0.75)
string_mat = e2f.mat_plain("string", (0.30, 0.24, 0.16), rough=0.9)
glue_mat, glue_glow = e2f.mat_emission("glue_glow", (1.0, 0.50, 0.08), 0.0)
gap_mat, gap_glow = e2f.mat_emission("gap_glow", (1.0, 0.55, 0.10), 0.0)

# ----------------------------------------------------------------------------- room
X0, X1, Y0, Y1, H = -24.0, 12.0, -10.0, 7.0, 4.6
floor = e2f.box("floor", (X1 - X0, Y1 - Y0, 0.2), ((X0 + X1) / 2, (Y0 + Y1) / 2, -0.1), room, concrete, bevel=0)
e2f.box("ceiling", (X1 - X0, Y1 - Y0, 0.2), ((X0 + X1) / 2, (Y0 + Y1) / 2, H + 0.1), room, ceiling, bevel=0)
e2f.box("wall_back", (X1 - X0, 0.2, H), ((X0 + X1) / 2, Y1 + 0.1, H / 2), room, wall, bevel=0)
e2f.box("wall_front", (X1 - X0, 0.2, H), ((X0 + X1) / 2, Y0 - 0.1, H / 2), room, wall, bevel=0)
e2f.box("wall_left", (0.2, Y1 - Y0, H), (X0 - 0.1, (Y0 + Y1) / 2, H / 2), room, wall, bevel=0)
e2f.box("wall_right", (0.2, Y1 - Y0, H), (X1 + 0.1, (Y0 + Y1) / 2, H / 2), room, wall, bevel=0)
# a painted band and a pipe run along the back wall, so the wall is not a blank card
e2f.box("wall_band", (X1 - X0, 0.02, 1.1), ((X0 + X1) / 2, Y1 - 0.01, 0.55), room, e2f.mat_plain("band", (0.05, 0.05, 0.055), rough=0.5), bevel=0)
pipe = e2f.lathe("pipe", [(X0, 0.0), (X0, 0.05), (X1, 0.05), (X1, 0.0)], 24, room, [steel])
pipe.location = (0, Y1 - 0.12, 2.9)

# rows of fluorescent tubes: they light the room and draw long highlights on the hull
for ix in range(9):
    for iy in range(4):
        x = -21.0 + ix * 4.0
        y = -6.5 + iy * 3.6
        e2f.box(f"fixture_{ix}_{iy}", (1.5, 0.26, 0.06), (x, y, H - 0.05), room, white, bevel=0.004)
        e2f.box(f"tube_{ix}_{iy}", (1.3, 0.07, 0.035), (x, y, H - 0.1), room, tube_mat, bevel=0)

# drums and a crate by the back wall (out of focus set dressing)
DRUM = [(0, 0), (0, 0.285), (0.015, 0.295), (0.28, 0.295), (0.29, 0.305), (0.30, 0.295), (0.58, 0.295), (0.59, 0.305), (0.60, 0.295), (0.865, 0.295), (0.88, 0.285), (0.88, 0.27), (0.865, 0.27), (0.865, 0)]
for i, (x, y, m) in enumerate([(-3.4, 6.2, blue), (-2.7, 6.35, orange), (-3.0, 5.6, blue), (4.6, 6.3, blue), (-15.5, 6.3, blue), (-16.3, 6.1, orange)]):
    d = e2f.lathe(f"drum_{i}", DRUM, 48, room, [m], bevel=0.004)
    d.location = (x, y, 0)
    d.rotation_euler = (0, -math.pi / 2, 0)
for i, (x, y, m) in enumerate([(-22.6, -6.4, blue), (-22.9, -5.6, orange), (-22.5, 2.4, blue), (-22.8, 3.3, blue)]):
    d = e2f.lathe(f"drum_w{i}", DRUM, 48, room, [m], bevel=0.004)
    d.location = (x, y, 0)
    d.rotation_euler = (0, -math.pi / 2, 0)
e2f.box("crate_w", (0.9, 1.6, 1.1), (-22.9, 4.9, 0.55), room, e2f.mat_plain("wood2", (0.16, 0.10, 0.05), rough=0.7), bevel=0.01)
e2f.box("band_left", (0.02, Y1 - Y0, 1.1), (X0 + 0.01, (Y0 + Y1) / 2, 0.55), room, e2f.mat_plain("band2", (0.05, 0.05, 0.055), rough=0.5), bevel=0)
e2f.box("crate", (1.2, 0.9, 0.8), (5.9, 6.2, 0.4), room, e2f.mat_plain("wood", (0.20, 0.13, 0.07), rough=0.7), bevel=0.01)

# ----------------------------------------------------------------------------- shared dimensions
R_IN, R_OUT, HALF = 0.71, 0.84, 1.2  # carbon cylinder: 5 in wall
AXIS_Z = 1.15


def saddle(name, x, thickness, col, mat=orange, R=R_OUT + 0.004, w=0.75):
    """A cradle that the cylinder rests in."""
    pts = [(-w, 0.04), (w, 0.04), (w, AXIS_Z - math.sqrt(R * R - w * w))]
    n = 40
    for k in range(1, n):
        y = w - 2 * w * k / n
        pts.append((y, AXIS_Z - math.sqrt(R * R - y * y)))
    pts.append((-w, AXIS_Z - math.sqrt(R * R - w * w)))
    s = e2f.prism(name, pts, x - thickness / 2, x + thickness / 2, col, mat, bevel=0.008)
    e2f.box(name + "_base", (thickness + 0.25, 2 * w + 0.3, 0.04), (x, 0, 0.02), col, mat, bevel=0.006)
    return s


# ----------------------------------------------------------------------------- shot 27: a slice of the wall
SC = Vector((-14.0, 0.0, AXIS_Z))
SLICE_HALF = 0.175
LAYER = (R_OUT - R_IN) / 5
BOW_AT = math.radians(50)  # where the inner layers let go (up and to the right from the camera)
BOW_SIGMA = math.radians(13)

layers = []
for i in range(5):
    r0 = R_IN + i * LAYER + 0.0003
    r1 = R_IN + (i + 1) * LAYER - 0.0003
    prof = [(-SLICE_HALF, r0), (-SLICE_HALF, r1), (SLICE_HALF, r1), (SLICE_HALF, r0)]
    side = carbon if i in (0, 4) else adhesive
    lay = e2f.lathe(f"layer_{i}", prof, 360, slice_set, [side, cutface, adhesive], edge_mats=[1, 2 if i < 4 else 0, 1, 2 if i > 0 else 0])
    lay.location = SC
    layers.append(lay)

# the two inner layers bow inward at one place: a shape key, driven on "separate" and "buckle"
bow_keys = []
for lay in layers[:2]:
    lay.shape_key_add(name="Basis")
    k = lay.shape_key_add(name="bow")
    for v, kd in zip(lay.data.vertices, k.data):
        th = math.atan2(v.co.y, v.co.z)
        g = math.exp(-(((th - BOW_AT) / BOW_SIGMA) ** 2))
        r = math.hypot(v.co.y, v.co.z)
        r2 = r - 0.058 * g
        kd.co = (v.co.x, r2 * math.sin(th), r2 * math.cos(th))
    bow_keys.append(k)

# a thin glowing film on the underside of layer 3: the "gold line" where the layers part
rg = R_IN + 2 * LAYER
gap = e2f.lathe("gap_glow", [(-SLICE_HALF, rg - 0.00025), (-SLICE_HALF, rg + 0.00025), (SLICE_HALF, rg + 0.00025), (SLICE_HALF, rg - 0.00025)], 360, slice_set, [gap_mat])
gap.location = SC

saddle("slice_cradle", SC.x, 0.30, slice_set)

ARROW = [(0, 0), (0, 0.017), (0.15, 0.017), (0.15, 0.048), (0.25, 0.0)]
arrows = []
for k in range(12):
    th = math.radians(k * 30)
    if 140 < k * 30 < 220:
        continue  # the cradle is there
    a = e2f.lathe(f"arrow_{k}", ARROW, 24, slice_set, [arrow_mat], bevel=0.002)
    inward = Vector((0, -math.sin(th), -math.cos(th)))
    a.rotation_euler = inward.to_track_quat("X", "Z").to_euler()
    a["theta"] = th
    arrows.append(a)

f_out = W(37, "outside")
f_sep = W(37, "separate")
f_buck = W(37, "buckle")
for a in arrows:
    th = a["theta"]

    def at(tip_r, a=a, th=th):
        r = tip_r + 0.25
        return (SC.x, r * math.sin(th), AXIS_Z + r * math.cos(th))

    e2f.pop(a, f_out - 14, 10)
    e2f.key(a, "location", f_out - 14, at(R_OUT + 0.20))
    e2f.key(a, "location", f_out - 2, at(R_OUT + 0.20))
    e2f.key(a, "location", f_out + 22, at(R_OUT + 0.035))
    # a slow second push as the wall gives
    e2f.key(a, "location", f_sep, at(R_OUT + 0.035))
    e2f.key(a, "location", f_buck + 24, at(R_OUT + 0.012))

for k in bow_keys:
    e2f.key(k, "value", f_sep - 2, 0.0)
    e2f.key(k, "value", f_sep + 20, 0.30)
    e2f.key(k, "value", f_buck, 0.34)
    e2f.key(k, "value", f_buck + 24, 1.0)
e2f.key_socket(gap_glow, f_sep - 6, 0.0)
e2f.key_socket(gap_glow, f_sep + 16, 7.0)
e2f.key_socket(gap_glow, CUT - 1, 5.0)

t_sep = e2f.text("t_separate", "Layers separate", 0.050, (SC.x + SLICE_HALF + 0.004, 0.05, 1.53), 90, slice_set, label, align="LEFT")
t_buck = e2f.text("t_buckle", "and buckle", 0.050, (SC.x + SLICE_HALF + 0.004, 0.05, 1.46), 90, slice_set, label, align="LEFT")
e2f.pop(t_sep, f_sep, 8)
e2f.pop(t_buck, f_buck, 8)

e2f.area_light("slice_key", (-11.2, 2.6, 3.4), SC, (2.6, 1.6), 520, (1.0, 0.94, 0.86), slice_set)
e2f.area_light("slice_rim", (-16.5, -2.8, 3.2), SC, (3.0, 0.8), 700, (0.78, 0.88, 1.0), slice_set)
e2f.area_light("slice_wall", (-21.0, 0.5, 4.2), (-24.0, 0.5, 1.6), (6.0, 0.6), 420, (0.80, 0.88, 1.0), slice_set)
e2f.area_light("slice_front", (-11.0, -1.2, 1.2), SC, (1.2, 1.2), 45, (1.0, 0.97, 0.94), slice_set)

# ----------------------------------------------------------------------------- shots 28-30: the pressure hull
C = Vector((0.0, 0.0, AXIS_Z))

tube = e2f.lathe("cylinder", [(-HALF, R_IN), (-HALF, R_OUT), (HALF, R_OUT), (HALF, R_IN)], 256, hull_set, [carbon, cutface], edge_mats=[1, 0, 1, 0])
tube.location = C
saddle("cradle_a", -0.72, 0.18, hull_set)
saddle("cradle_b", 0.72, 0.18, hull_set)
e2f.box("cradle_rail_a", (1.6, 0.10, 0.10), (0, -0.55, 0.09), hull_set, orange)
e2f.box("cradle_rail_b", (1.6, 0.10, 0.10), (0, 0.55, 0.09), hull_set, orange)

RING_W, LIP = 0.12, 0.10
RING = [(-LIP, R_OUT + 0.005), (-LIP, 0.88), (RING_W, 0.88), (RING_W, 0.66), (0.0, 0.66), (0.0, R_OUT + 0.005)]
FLANGE, DOME_R, DOME_RI, WIN_R = 0.07, 0.72, 0.64, 0.24


def dome_profile(window):
    pts = [(0.0, DOME_RI), (0.0, 0.86), (FLANGE, 0.86), (FLANGE, DOME_R)]
    lo = math.degrees(math.asin(WIN_R / DOME_R)) if window else 0.0
    lo_in = math.degrees(math.asin(WIN_R / DOME_RI)) if window else 0.0
    steps = 30
    for s in range(1, steps + 1):
        phi = math.radians(90 - (90 - lo) * s / steps)
        pts.append((FLANGE + DOME_R * math.cos(phi), DOME_R * math.sin(phi)))
    for s in range(steps, -1, -1):
        phi = math.radians(90 - (90 - lo_in) * s / steps)
        pts.append((FLANGE + DOME_RI * math.cos(phi), DOME_RI * math.sin(phi)))
    return pts


BOLT = [(0, 0), (0, 0.045), (0.006, 0.045), (0.006, 0.0)]  # washer
HEX = [(0.006, 0), (0.006, 0.032), (0.040, 0.032), (0.040, 0)]


def end_assembly(sign):
    """Ring, dome and bolts for one end; sign=+1 is the front (window) end."""
    root = e2f.empty(f"end_{'front' if sign > 0 else 'rear'}", (C.x + sign * HALF, C.y, C.z), hull_set)
    if sign < 0:
        root.rotation_euler = (0, 0, math.pi)  # mirror by turning the whole end around
    ring = e2f.lathe(f"ring_{sign}", RING, 256, hull_set, [titanium], bevel=0.004)
    ring.parent = root
    glue = e2f.lathe(f"glue_{sign}", [(-LIP - 0.004, R_OUT), (-LIP - 0.004, R_OUT + 0.007), (-LIP + 0.004, R_OUT + 0.007), (-LIP + 0.004, R_OUT)], 256, hull_set, [glue_mat])
    glue.parent = root
    dome = e2f.lathe(f"dome_{sign}", dome_profile(sign > 0), 256, hull_set, [titanium], bevel=0.004)
    dome.parent = root
    dome.location = (RING_W, 0, 0)
    parts = {"root": root, "ring": ring, "glue": glue, "dome": dome, "bolts": [], "trim": []}
    if sign > 0:
        xw = FLANGE + DOME_R * math.cos(math.asin(WIN_R / DOME_R))
        ret = e2f.lathe("window_ring", [(xw - 0.03, 0.185), (xw - 0.03, 0.295), (xw + 0.035, 0.295), (xw + 0.05, 0.28), (xw + 0.05, 0.185)], 128, hull_set, [titanium], bevel=0.003)
        ret.parent = dome
        win = e2f.lathe("window", [(xw - 0.14, 0), (xw - 0.14, 0.13), (xw + 0.04, 0.185), (xw + 0.04, 0)], 128, hull_set, [acrylic], bevel=0.002)
        win.parent = dome
        back = e2f.lathe("window_back", [(xw - 0.16, 0), (xw - 0.16, 0.24), (xw - 0.15, 0.24), (xw - 0.15, 0)], 64, hull_set, [black])
        back.parent = dome
        parts["trim"] = [ret, win, back]
    for k in range(18):
        th = 2 * math.pi * (k + 0.5) / 18
        b = e2f.empty(f"bolt_{sign}_{k}", (FLANGE, 0.79 * math.sin(th), 0.79 * math.cos(th)), hull_set)
        b.parent = dome
        w = e2f.lathe(f"washer_{sign}_{k}", BOLT, 24, hull_set, [steel])
        h = e2f.lathe(f"hex_{sign}_{k}", HEX, 6, hull_set, [steel], bevel=0.003, smooth_angle=20)
        w.parent = b
        h.parent = b
        h.rotation_euler = (th, 0, 0)
        parts["bolts"].append(b)
    return parts


front = end_assembly(+1)
rear = end_assembly(-1)

f_ring = W(38, "titanium")
f_glue = W(38, "glued")
f_dome = W(39, "dome")
f_bolts = W(39, "eighteen")
f_window = SHOT[29]["from"] + SHOT[29]["beats"][0]
f_cert = W(41, "certified")
f_thousand = W(41, "one")

for end in (front, rear):
    ring, dome, glue = end["ring"], end["dome"], end["glue"]
    # the ring slides onto the end of the cylinder
    e2f.visible(ring, f_ring - 6, None, children=False)
    e2f.move(ring, "location", f_ring - 6, (1.3, 0, 0), f_ring + 30, (0, 0, 0))
    e2f.visible(glue, f_ring + 28, None, children=False)
    # the dome closes on the ring
    for o in [dome] + end["trim"]:
        e2f.visible(o, f_dome - 22, None, children=False)
    e2f.move(dome, "location", f_dome - 22, (RING_W + 5.0, 0, 0), f_dome + 20, (RING_W, 0, 0))  # starts outside the frame
    for k, b in enumerate(end["bolts"]):
        f = f_bolts + round(k * 30 / 18)
        for o in [b] + list(b.children):
            for path in ("hide_render", "hide_viewport"):
                e2f.key(o, path, f - 1, True)
                e2f.key(o, path, f, False)
        x = b.location.x
        e2f.key(b, "location", f, (x + 0.22, b.location.y, b.location.z))
        e2f.key(b, "location", f + 7, (x, b.location.y, b.location.z))

e2f.key_socket(glue_glow, f_ring + 28, 0.0)
e2f.key_socket(glue_glow, f_glue + 6, 22.0)
e2f.key_socket(glue_glow, f_glue + 34, 6.0)
e2f.key_socket(glue_glow, f_dome + 20, 0.0)

# labels: letters standing in the scene, in the top part of the frame (captions own the bottom)
t1 = e2f.text("t_carbon", "Carbon fiber cylinder", 0.17, (0.0, 0.0, 2.36), 36, hull_set, label)
t2 = e2f.text("t_thick", "5 in thick", 0.17, (0.0, 0.0, 2.12), 36, hull_set, label)
e2f.pop(t1, W(38, "carbon"), 9)
e2f.pop(t2, W(38, "five"), 9)
e2f.pop_out(t1, f_dome - 34)
e2f.pop_out(t2, f_dome - 34)
t3 = e2f.text("t_bolts", "18 bolts", 0.17, (1.55, 0.0, 2.07), 55, hull_set, label)
e2f.pop(t3, f_bolts, 9)
e2f.pop_out(t3, f_window - 6)
POLE = Vector((C.x + HALF + RING_W + FLANGE + DOME_R, 0.0, AXIS_Z))
# the certification is an inspection tag tied to the window ring (readable on the push-in)
TAG_Y, TAG_Z, TAG_W, TAG_H = 0.33, AXIS_Z + 0.10, 0.27, 0.31
RET_X = C.x + HALF + RING_W + FLANGE + DOME_R * math.cos(math.asin(WIN_R / DOME_R)) + 0.05  # front of the window ring
tag = e2f.empty("tag", (RET_X - 0.03, TAG_Y + TAG_W / 2, TAG_Z), hull_set)
tag.rotation_euler = (math.radians(-3), 0, math.radians(-7))
card = e2f.box("tag_card", (0.002, TAG_W, TAG_H), (0, 0, -TAG_H / 2), hull_set, manila, bevel=0)
card.parent = tag
eyelet = e2f.lathe("tag_eyelet", [(0.0, 0.006), (0.0, 0.012), (0.003, 0.012), (0.003, 0.006)], 24, hull_set, [steel])
eyelet.parent = tag
eyelet.location = (0.001, 0, -0.022)
t4 = e2f.text("t_cert", "CERTIFIED TO", 0.033, (0.0016, 0, -0.105), 90, hull_set, ink, extrude=0.0004)
t5 = e2f.text("t_1000", "1,000 m", 0.066, (0.0016, 0, -0.225), 90, hull_set, e2f.mat_plain("stamp_ink", (0.30, 0.012, 0.010), rough=0.55), extrude=0.0004)
t6 = e2f.text("t_window", "WINDOW", 0.022, (0.0016, 0, -0.058), 90, hull_set, ink, extrude=0.0004)
for t in (t4, t5, t6):
    t.parent = tag
# string from the eyelet up to the window ring
p0 = Vector((RET_X - 0.028, TAG_Y + TAG_W / 2, TAG_Z - 0.022))
p1 = Vector((RET_X - 0.01, 0.262, AXIS_Z + 0.135))
cu = bpy.data.curves.new("tag_string", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = 0.0016
sp = cu.splines.new("BEZIER")
sp.bezier_points.add(1)
for bp, pt, sag in zip(sp.bezier_points, (p0, p1), (Vector((0, -0.01, 0.05)), Vector((0, 0.03, -0.03)))):
    bp.co = pt
    bp.handle_left = pt - sag
    bp.handle_right = pt + sag
cu.materials.append(string_mat)
string = e2f.link(bpy.data.objects.new("tag_string", cu), hull_set)
tag_parts = [tag, card, eyelet, t4, t6, string]
for o in tag_parts:
    e2f.visible(o, f_dome + 20, None, children=False)
e2f.pop(t5, f_thousand, 7)

e2f.area_light("hull_key", (3.6, -5.2, 4.2), C, (4.0, 2.4), 1500, (1.0, 0.93, 0.84), hull_set)
e2f.area_light("hull_rim", (-2.5, 5.0, 3.8), C, (5.0, 1.0), 1500, (0.78, 0.88, 1.0), hull_set)
e2f.area_light("hull_wall", (0.0, 5.2, 4.2), (0.0, 7.0, 1.8), (9.0, 0.6), 520, (0.80, 0.88, 1.0), hull_set)
e2f.area_light("hull_front", (6.0, 1.8, 2.4), POLE, (2.0, 2.0), 260, (1.0, 0.96, 0.92), hull_set)

# ----------------------------------------------------------------------------- which set renders when
for o in list(slice_set.objects):
    if o.animation_data is None or not any(True for _ in [1] if o.name.startswith(("arrow_", "t_"))):
        e2f.visible(o, None, CUT, children=False)
    else:
        for path in ("hide_render", "hide_viewport"):
            e2f.key(o, path, CUT - 1, False)
            e2f.key(o, path, CUT, True)
animated = {front["ring"], rear["ring"], front["glue"], rear["glue"], t1, t2, t3, t5, *tag_parts}
for end in (front, rear):
    animated.add(end["dome"])
    animated.update(end["dome"].children_recursive)
for o in list(hull_set.objects):
    if o not in animated:
        e2f.visible(o, CUT, None, children=False)

# ----------------------------------------------------------------------------- cameras
cam_a = e2f.Rig("cam_slice", lens=50, fstop=2.8)
cam_a.pose(0, (SC.x, 0.0, 1.02), -11, 5.0, 0.42)
cam_a.pose(f_out + 30, (SC.x + SLICE_HALF, 0.30, 1.48), -9, 2.7, 0.26)
cam_a.pose(CUT - 1, (SC.x + SLICE_HALF, 0.47, 1.59), -6, 1.45, 0.15)

cam_b = e2f.Rig("cam_hull", lens=50, fstop=5.6)
T0 = (0.0, 0.0, 1.40)
TW = (POLE.x, 0.21, AXIS_Z)
cam_b.pose(CUT, T0, 60, 6.4, 1.0)
cam_b.pose(SHOT[29]["from"], T0, 47, 6.1, 1.0)
cam_b.pose(f_bolts - 10, T0, 43, 6.15, 1.0)
cam_b.pose(f_window + 38, TW, 12, 3.0, 0.25, fstop=4.0)
cam_b.pose(CUES["frames"] - 1, TW, 7, 1.9, 0.12, fstop=4.0)

e2f.cut_to(scene, cam_a, 0)
e2f.cut_to(scene, cam_b, CUT)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, "frames", CUES["frames"])
