"""New Glenn (video 18), set PAD: the launch complex, outdoors. Sizes are in meters.

Stills for the set sheet (desktop, Git Bash):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/pad.py -- out/newglenn/pad_night.blend --state NIGHT
  "$B" -b out/newglenn/pad_night.blend -P blender/render.py -- --out out/newglenn/sets/pad_night --frames 0,1 --scale 50 --samples 32

States: DAY, DUSK, NIGHT, AFTER (HOTFIRE and REBUILD come with their sequences). Each state saves a .blend with one
camera per frame (frame 0, 1, ...), so a stills sheet is just those frames.

Everything is our own generic design: a two-stage rocket with seven engines in plain white and dark gray, a lattice
support tower, a lightning mast, a transporter-erector, a water tower, a tank farm, a hangar. No logos, no lettering.
The sequence builds import build_pad() from this file.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import e2f  # noqa: E402

DECK_Z = 6.0          # top of the launch table
HINGE = Vector((9.0, 0.0, DECK_Z))   # the transporter-erector tips up around this point
ROCKET_H = 98.0
R = 3.5               # rocket radius


# ----------------------------------------------------------------------------- mesh helpers


def beam(bm, a, b, w):
    """A square bar of width w from a to b, added to a bmesh."""
    a, b = Vector(a), Vector(b)
    z = (b - a).normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
    x = z.cross(up).normalized() * (w / 2)
    y = z.cross(x).normalized() * (w / 2)
    v = [bm.verts.new(p + sx * x + sy * y) for p in (a, b) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v[i] for i in f])


def lattice(name, corners_at, z0, z1, step, w, col, mat, diag=True):
    """A lattice mast: corners_at(z) gives the leg points at height z; bars and X-braces every `step`."""
    bm = bmesh.new()
    zs = [z0]
    while zs[-1] + step < z1 - 0.01:
        zs.append(zs[-1] + step)
    zs.append(z1)
    for za, zb in zip(zs, zs[1:]):
        A, B = corners_at(za), corners_at(zb)
        n = len(A)
        for i in range(n):
            j = (i + 1) % n
            beam(bm, A[i], B[i], w)
            beam(bm, B[i], B[j], w * 0.7)
            if diag:
                beam(bm, A[i], B[j], w * 0.55)
                beam(bm, A[j], B[i], w * 0.55)
    return e2f._finish(name, bm, col, 0, 0.0, [mat])


def bars(name, segments, col, mat):
    bm = bmesh.new()
    for a, b, w in segments:
        beam(bm, a, b, w)
    return e2f._finish(name, bm, col, 0, 0.0, [mat])


def vlathe(name, profile_zr, segments, col, mats, edge_mats=None, loc=(0, 0, 0), parent=None):
    """Revolve a (z, r) profile around the vertical axis."""
    o = e2f.lathe(name, profile_zr, segments, col, mats, edge_mats)
    o.rotation_euler = (0, -math.pi / 2, 0)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


def plate_with_hole(name, size, hole_r, z0, z1, col, mat, n=48):
    """A square slab with a round hole in the middle."""
    bm = bmesh.new()
    h = size / 2

    def sq(t):
        c, s = math.cos(t), math.sin(t)
        k = h / max(abs(c), abs(s))
        return c * k, s * k

    rings = {}
    for key, (z, outer) in {"it": (z1, False), "ot": (z1, True), "ib": (z0, False), "ob": (z0, True)}.items():
        rings[key] = []
        for i in range(n):
            t = 2 * math.pi * (i + 0.5) / n
            x, y = sq(t) if outer else (hole_r * math.cos(t), hole_r * math.sin(t))
            rings[key].append(bm.verts.new((x, y, z)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings["it"][i], rings["ot"][i], rings["ot"][j], rings["it"][j]))
        bm.faces.new((rings["ib"][j], rings["ob"][j], rings["ob"][i], rings["ib"][i]))
        bm.faces.new((rings["ot"][i], rings["ob"][i], rings["ob"][j], rings["ot"][j]))
        bm.faces.new((rings["it"][j], rings["ib"][j], rings["ib"][i], rings["it"][i]))
    return e2f._finish(name, bm, col, 30, 0.0, [mat])


def spot(name, loc, aim, power, angle=40, blend=0.5, color=(1, 1, 1), col=None, radius=0.5):
    li = bpy.data.lights.new(name, "SPOT")
    li.energy = power
    li.spot_size = math.radians(angle)
    li.spot_blend = blend
    li.color = color
    li.shadow_soft_size = radius
    o = bpy.data.objects.new(name, li)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return e2f.link(o, col)


# ----------------------------------------------------------------------------- materials


def mat_pad_concrete(name, scorch=0.0, joint=8.0, tone=0.20):
    """Outdoor concrete: light, stained, saw-cut joints; `scorch` blackens it around the origin."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    big = nd.noise(0.02, 8.0, 0.6, co)
    mid = nd.noise(0.25, 6.0, 0.6, co)
    fine = nd.noise(6.0, 5.0, 0.7, co)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])

    def line(axis):
        fr = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", sep.outputs[axis], 1000.0), joint))
        return nd.math("LESS_THAN", fr, 0.07 / joint)

    crack = nd.math("MAXIMUM", line("X"), line("Y"))
    col = nd.ramp(big, [(0.30, e2f.gray(tone * 0.72)), (0.55, e2f.gray(tone)), (0.75, e2f.gray(tone * 1.2))])
    col = nd.mix(nd.math("MULTIPLY", mid, 0.35), col, e2f.gray(tone * 0.45))
    col = nd.mix(nd.math("MULTIPLY", fine, 0.15), col, e2f.gray(tone * 0.6))
    col = nd.mix(crack, col, e2f.gray(0.03))
    rough = nd.math("ADD", 0.62, nd.math("MULTIPLY", mid, 0.25))
    if scorch:
        r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep.outputs["X"], 2.0), nd.math("POWER", sep.outputs["Y"], 2.0)))
        wob = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(0.045, 6.0, 0.7, co), 0.5), 70.0)
        burn = nd.ramp(nd.math("DIVIDE", nd.math("ADD", r, wob), 120.0), [(0.10, e2f.gray(1)), (0.85, e2f.gray(0))])
        col = nd.mix(nd.math("MULTIPLY", burn, scorch), col, e2f.gray(0.012))
        rough = nd.mixf(nd.math("MULTIPLY", burn, scorch), rough, 0.9)
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Roughness", rough)
    nd.set(bsdf, "Normal", nd.bump(nd.math("SUBTRACT", nd.math("MULTIPLY", fine, 0.3), crack), strength=0.25, distance=0.03))
    return mat


def mat_ground(name="ground"):
    """Coastal scrub seen from far away: sand with dark green and brown patches."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.9)
    co = e2f.object_coords(nd)
    big = nd.noise(0.004, 9.0, 0.62, co)
    mid = nd.noise(0.03, 8.0, 0.65, co)
    fine = nd.noise(0.6, 6.0, 0.7, co)
    scrub = nd.ramp(mid, [(0.36, e2f.rgba(0.012, 0.022, 0.008)), (0.52, e2f.rgba(0.028, 0.040, 0.014)), (0.72, e2f.rgba(0.070, 0.072, 0.035))])
    sand = nd.ramp(fine, [(0.3, e2f.rgba(0.11, 0.095, 0.065)), (0.7, e2f.rgba(0.17, 0.15, 0.105))])
    nd.set(bsdf, "Base Color", nd.mix(nd.ramp(big, [(0.56, e2f.gray(0)), (0.68, e2f.gray(1))]), scrub, sand))
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", mid, nd.math("MULTIPLY", fine, 0.3)), strength=0.5, distance=0.6))
    return mat


def mat_sea(name="sea"):
    mat, nd, bsdf = e2f.material(name, Roughness=0.06, IOR=1.33, **{"Base Color": e2f.rgba(0.006, 0.020, 0.030)})
    co = e2f.object_coords(nd)
    swell = nd.noise(0.05, 4.0, 0.55, co)
    chop = nd.noise(0.9, 5.0, 0.6, co)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", nd.math("MULTIPLY", swell, 1.0), nd.math("MULTIPLY", chop, 0.25)), strength=0.35, distance=0.5))
    return mat


def mat_siding(name, color):
    """Ribbed metal siding for the big buildings."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.5, Metallic=0.0, **{"Base Color": e2f.rgba(*color)})
    co = e2f.object_coords(nd)
    comb = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, comb.inputs[0])
    ribs = nd.math("SINE", nd.math("MULTIPLY", nd.math("ADD", comb.outputs["X"], comb.outputs["Y"]), 7.0))
    dirt = nd.noise(0.05, 7.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", dirt, 0.35), e2f.rgba(*color), e2f.rgba(color[0] * 0.5, color[1] * 0.5, color[2] * 0.5)))
    nd.set(bsdf, "Normal", nd.bump(ribs, strength=0.5, distance=0.08))
    return mat


def mat_hull(name, color, rough=0.34, soot=0.0):
    """Rocket skin: clean paint with faint panel rings; `soot` darkens it."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": 0.25, "Coat Roughness": 0.15})
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    ring = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", sep.outputs["X"], 4.6)), 0.006)
    streak = nd.noise(0.6, 5.0, 0.6, co)
    base = nd.mix(nd.math("MULTIPLY", streak, 0.10 + soot), e2f.rgba(*color), e2f.gray(0.02))
    nd.set(bsdf, "Base Color", nd.mix(ring, base, e2f.rgba(color[0] * 0.55, color[1] * 0.55, color[2] * 0.55)))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", streak, 0.12)))
    return mat


# ----------------------------------------------------------------------------- the rocket


def build_rocket(col, M, fairing=True):
    """Two stages, seven engines, 98 m. Returns the root empty (base of the aft skirt, axis up).
    fairing=False leaves the nose cone off (the two stages end flat at 74 m)."""
    root = e2f.empty("rocket", (0, 0, DECK_Z), col)
    # first stage: dark aft section, white tank, dark interstage
    vlathe("stage1", [(0.0, 0.0), (0.0, R + 0.25), (1.2, R + 0.25), (2.2, R), (7.0, R), (52.0, R), (57.6, R), (57.6, 0.0)],
           96, col, [M["white"], M["dark"]], [1, 1, 1, 1, 0, 1, 1, 1], parent=root)
    # upper stage and fairing
    nose = [(74.0 + 24.0 * t, R * math.cos(t * math.pi / 2) ** 0.62) for t in [i / 14 for i in range(15)]]
    prof = [(57.6, 0.0), (57.6, R - 0.03), (58.0, R), (74.0, R)] + (nose[1:-1] + [(ROCKET_H, 0.0)] if fairing else [(74.0, 0.0)])
    vlathe("stage2", prof, 96, col, [M["white"], M["dark"]], [1, 1, 0] + [0] * (len(prof) - 3), parent=root)
    vlathe("fairing_seam", [(74.0, R + 0.02), (74.0, R + 0.05), (74.35, R + 0.05), (74.35, R + 0.02)], 96, col, [M["dark"]], parent=root)
    # seven engines: one in the middle, six around it
    bell = [(0.55, 0.0), (0.55, 0.42), (0.20, 0.36), (-0.30, 0.50), (-1.00, 0.76), (-1.70, 0.92), (-2.30, 0.98),
            (-2.30, 0.93), (-1.70, 0.87), (-1.00, 0.71), (-0.30, 0.45), (0.20, 0.30), (0.45, 0.0)]
    spots = [(0.0, 0.0)] + [(2.42 * math.cos(math.radians(a)), 2.42 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    for i, (x, y) in enumerate(spots):
        vlathe(f"bell_{i}", bell, 48, col, [M["bell"]], loc=(x, y, -0.25), parent=root)
        vlathe(f"powerhead_{i}", [(0.3, 0.0), (0.3, 0.6), (1.2, 0.7), (1.2, 0.0)], 24, col, [M["steel"]], loc=(x, y, -0.25), parent=root)
    vlathe("heat_shield", [(0.0, 0.0), (0.0, R + 0.2), (0.25, R + 0.2), (0.25, 0.0)], 96, col, [M["dark"]], loc=(0, 0, 0.05), parent=root)
    # four fins at the top of the first stage, two long strakes low down, a cable tunnel
    for k in range(4):
        a = math.radians(45 + 90 * k)
        fin = e2f.prism(f"fin_{k}", [(0.0, 0.0), (2.6, -0.6), (2.6, 2.2), (0.0, 3.6)], -0.12, 0.12, col, M["dark"], bevel=0.03)
        fin.parent = root
        fin.location = ((R - 0.05) * math.cos(a), (R - 0.05) * math.sin(a), 52.4)
        fin.rotation_euler = (0, 0, a - math.pi / 2)
    for k in range(2):
        a = math.radians(90 + 180 * k)
        st = e2f.prism(f"strake_{k}", [(0.0, 0.0), (1.9, 0.0), (1.9, 6.0), (0.0, 17.0)], -0.15, 0.15, col, M["dark"], bevel=0.03)
        st.parent = root
        st.location = ((R - 0.05) * math.cos(a), (R - 0.05) * math.sin(a), 1.4)
        st.rotation_euler = (0, 0, a - math.pi / 2)
    tunnel = e2f.box("cable_tunnel", (0.5, 0.9, 49.0), (-(R + 0.18), 0, 30.5), col, M["white"], bevel=0.05)
    tunnel.parent = root
    return root


# ----------------------------------------------------------------------------- the complex


def build_pad(state="DAY", te="upright", rocket=True, lightning=True, erector=True, hangar_roof=True):
    """Build the whole complex into the current scene. te: 'upright', 'back' (leaned back), 'raise' (halfway) or
    'rollout' (lying on the road with the rocket on it). Returns a dict of the main objects."""
    after = state == "AFTER"
    night = state in ("NIGHT", "HOTFIRE")
    col = e2f.collection("pad")
    M = {
        "white": mat_hull("hull_white", (0.78, 0.78, 0.76)),
        "dark": mat_hull("hull_dark", (0.035, 0.037, 0.042), rough=0.42),
        "bell": e2f.mat_metal("bell", (0.33, 0.27, 0.23), rough=0.38, aniso=0.3),
        "steel": e2f.mat_metal("steel", (0.30, 0.30, 0.31), rough=0.45, aniso=0.0),
        "tower": e2f.mat_plain("tower_paint", (0.05, 0.05, 0.055) if after else (0.15, 0.16, 0.18), rough=0.6, metallic=0.35),
        "erector": e2f.mat_plain("erector_paint", (0.20, 0.25, 0.32), rough=0.55, metallic=0.2),
        "mast": e2f.mat_plain("mast_paint", (0.20, 0.20, 0.19), rough=0.55, metallic=0.4),
        "tank": e2f.mat_plain("tank_white", (0.52, 0.53, 0.54), rough=0.38, **{"Coat Weight": 0.2}),
        "apron": mat_pad_concrete("apron", scorch=1.0 if after else 0.0),
        "road": mat_pad_concrete("road", joint=12.0, tone=0.15),
        "mount": mat_pad_concrete("mount", scorch=1.0 if after else 0.0, joint=5.0, tone=0.17),
        "ground": mat_ground(),
        "sea": mat_sea(),
        "hangar": mat_siding("hangar_siding", (0.46, 0.50, 0.54)),
        "roof": e2f.mat_plain("roof", (0.30, 0.31, 0.32), rough=0.6),
        "door": e2f.mat_plain("door", (0.10, 0.11, 0.12), rough=0.5, metallic=0.4),
        "soot": e2f.mat_plain("soot", (0.012, 0.012, 0.012), rough=0.9),
    }
    lamp_mat, _ = e2f.mat_emission("lamp", (1.0, 0.95, 0.86), 60.0 if night else 0.4)
    out = {"M": M, "col": col}

    # ground, sea, apron, road
    # the sea is on the -Y side (shore at y = -380), so a camera on the land side sees rocket, tower, then water
    e2f.box("ground", (16000, 16000, 2.0), (0, -380 + 8000, -1.0), col, M["ground"], bevel=0)
    e2f.box("beach", (16000, 130, 2.0), (0, -440, -1.25), col, e2f.mat_plain("sand", (0.22, 0.19, 0.14), rough=0.9), bevel=0)
    e2f.box("sea", (30000, 30000, 1.0), (0, -480 - 15000, -1.4), col, M["sea"], bevel=0)
    e2f.box("apron", (240, 220, 0.6), (-10, 0, -0.28), col, M["apron"], bevel=0)
    e2f.box("road", (440, 26, 0.6), (300, 0, -0.26), col, M["road"], bevel=0)
    e2f.box("road_side", (26, 300, 0.6), (-150, -200, -0.27), col, M["road"], bevel=0)

    # launch table: a slab with a round hole on four legs, a hold-down ring, a flame deflector and trench to -X
    plate_with_hole("deck", 22.0, 4.6, DECK_Z - 1.6, DECK_Z, col, M["mount"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            e2f.box(f"deck_leg_{sx}_{sy}", (3.2, 3.2, DECK_Z - 1.6), (sx * 9.2, sy * 9.2, (DECK_Z - 1.6) / 2), col, M["mount"], bevel=0.08)
    vlathe("holddown_ring", [(0.0, R + 0.15), (0.0, R + 0.95), (0.9, R + 0.95), (0.9, R + 0.15)], 96, col, [M["steel"]], loc=(0, 0, DECK_Z))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        c = e2f.box(f"clamp_{k}", (1.3, 0.9, 1.5), ((R + 0.75) * math.cos(a), (R + 0.75) * math.sin(a), DECK_Z + 0.75), col, M["erector"], bevel=0.05)
        c.rotation_euler = (0, 0, a)
    # the flame goes out toward the sea (-Y)
    e2f.prism("deflector", [(-11.0, 0.0), (9.0, 0.0), (9.0, 4.2), (4.0, 3.9), (-3.0, 1.6)], -7.5, 7.5, col, M["mount"], bevel=0.05)
    for sx in (-1, 1):
        e2f.box(f"trench_wall_{sx}", (1.6, 70, 4.4), (sx * 8.6, -47, 2.2), col, M["mount"], bevel=0.05)
    e2f.box("trench_floor", (16, 70, 0.3), (0, -47, 0.16), col, M["soot"] if after else M["road"], bevel=0)

    # support tower on the -X side (to the right of the rocket for a camera on the land side), three arms to the rocket
    TX, TY, TS, TH = -17.0, 0.0, 5.2, 108.0
    tower = lattice("tower", lambda z: [Vector((TX + sx * TS, TY + sy * TS, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.0, TH, 6.0, 0.55, col, M["tower"])
    e2f.box("tower_core", (4.2, 4.2, TH - 2), (TX - 1.0, TY, TH / 2), col, M["tower"], bevel=0.05)
    e2f.box("tower_top", (12.5, 12.5, 1.0), (TX, TY, TH + 0.5), col, M["tower"], bevel=0.05)
    arms = []
    for i, z in enumerate((30.0, 66.0, 84.0)):
        if after and i > 0:
            continue
        for sy in (-1.5, 1.5):
            arms.append((Vector((TX + TS, sy, z)), Vector((-R - 0.6, sy, z)), 1.1))
            arms.append((Vector((TX + TS, sy, z + 2.5)), Vector((-R - 0.6, sy, z)), 0.5))
    if not rocket:
        arms = [(a, a + (b - a) * 0.55, w) for a, b, w in arms]
    bars("tower_arms", arms, col, M["tower"])
    vlathe("tower_rod", [(0.0, 0.0), (0.0, 0.35), (16.0, 0.08), (16.0, 0.0)], 12, col, [M["mast"]], loc=(TX, TY, TH + 1.0))
    out["tower"] = tower

    # lightning tower: a slim three-legged mast
    LX, LY, LH = -58.0, 46.0, 150.0
    if lightning:
        def tri(z):
            s = 5.5 * (1 - z / LH) + 1.0
            return [Vector((LX + s * math.cos(a), LY + s * math.sin(a), z)) for a in (math.radians(90), math.radians(210), math.radians(330))]
        out["lightning"] = lattice("lightning_tower", tri, 0.0, LH, 7.5, 0.42, col, M["mast"])
        vlathe("lightning_rod", [(0.0, 0.0), (0.0, 0.3), (14.0, 0.06), (14.0, 0.0)], 12, col, [M["mast"]], loc=(LX, LY, LH))
    else:
        e2f.box("lightning_base", (9, 9, 0.8), (LX, LY, 0.4), col, M["mount"], bevel=0.05)

    # transporter-erector: a carriage on the road and a strongback that tips up around the hinge
    angle = {"upright": 0.0, "back": 14.0, "raise": 48.0, "rollout": 90.0}[te]
    shift = 190.0 if te == "rollout" else 0.0
    if erector:
        car = e2f.empty("te_carriage", (shift, 0, 0), col)
        segs = []
        for x in range(12, 92, 10):
            for sy in (-1, 1):
                segs.append(((x, sy * 5.0, 0.6), (x, sy * 5.0, DECK_Z + 0.4), 0.9))
                segs.append(((x, sy * 5.0, 0.9), (x + 10, sy * 5.0, DECK_Z + 0.2), 0.45))
            segs.append(((x, -5.0, DECK_Z + 0.4), (x, 5.0, DECK_Z + 0.4), 0.7))
        for sy in (-1, 1):
            segs.append(((10, sy * 5.0, DECK_Z + 0.4), (94, sy * 5.0, DECK_Z + 0.4), 1.0))
            segs.append(((10, sy * 5.0, 0.9), (94, sy * 5.0, 0.9), 1.2))
        b = bars("te_carriage_frame", segs, col, M["erector"])
        b.parent = car
        arm = e2f.empty("te_arm", tuple(HINGE), col)
        arm.parent = car
        arm.rotation_euler = (0, math.radians(angle), 0)
        sb = lattice("te_strongback", lambda z: [Vector((x, y, z)) for x, y in ((-5.0, -2.6), (-1.0, -2.6), (-1.0, 2.6), (-5.0, 2.6))], 1.0, 80.0, 5.0, 0.5, col, M["erector"])
        sb.parent = arm
        grips = []
        for z in (8.0, 30.0, 52.0, 68.0):
            grips.append(((-5.0, -2.6, z), (-7.2, -3.6, z), 0.7))
            grips.append(((-5.0, 2.6, z), (-7.2, 3.6, z), 0.7))
        g = bars("te_grips", grips, col, M["erector"])
        g.parent = arm
        e2f.box("te_head", (4.6, 6.0, 2.0), (-3.0, 0, 81.0), col, M["erector"], bevel=0.05).parent = arm
        th = math.radians(angle)
        cyl = []
        for sy in (-3.6, 3.6):
            foot = Vector((HINGE.x + 27.0, sy, 1.4))
            # the point on the arm 24 m up from the hinge, on its road-side face
            top = HINGE + Vector((-1.0 * math.cos(th) + 24.0 * math.sin(th), sy, 1.0 * math.sin(th) + 24.0 * math.cos(th)))
            mid = foot + (top - foot) * 0.55
            cyl.append((foot, mid, 1.5))
            cyl.append((mid, top, 0.8))
        hc = bars("te_cylinders", cyl, col, M["steel"])
        hc.parent = car
        out["te_carriage"], out["te_arm"] = car, arm

    if rocket:
        rk = build_rocket(col, M)
        if erector and te in ("raise", "rollout"):
            rk.parent = out["te_arm"]
            rk.location = (-9.0, 0, 0)
        out["rocket"] = rk

    # water tower, tank farm
    vlathe("water_tower", [(0.0, 0.0), (0.0, 5.0), (2.0, 3.4), (70.0, 3.0), (82.0, 9.5), (88.0, 12.5), (96.0, 12.5), (101.0, 9.0), (103.0, 0.0)],
           64, col, [M["tank"]], loc=(-118.0, -78.0, 0))
    FX, FY = -150.0, 70.0
    for i in range(3):
        t = e2f.lathe(f"tank_h{i}", [(-17.0, 0.0), (-15.0, 3.6), (-13.5, 4.5), (13.5, 4.5), (15.0, 3.6), (17.0, 0.0)], 48, col, [M["tank"]])
        t.location = (FX, FY + i * 14.0, 6.2)
        for sx in (-9, 9):
            e2f.box(f"tank_h{i}_saddle{sx}", (1.6, 7.0, 3.4), (FX + sx, FY + i * 14.0, 1.7), col, M["mount"], bevel=0.05)
    for i in range(2):
        vlathe(f"tank_v{i}", [(0.0, 0.0), (0.0, 5.5), (22.0, 5.5), (24.5, 4.2), (26.0, 0.0)], 48, col, [M["tank"]], loc=(FX + 34.0, FY + 4 + i * 20.0, 0))
    vlathe("tank_sphere", [(4.0, 0.0), (4.6, 3.5), (7.0, 6.9), (11.0, 8.9), (14.0, 9.2), (17.0, 8.9), (21.0, 6.9), (23.4, 3.5), (24.0, 0.0)], 48, col, [M["tank"]], loc=(FX - 4.0, FY - 26.0, 0))
    bars("sphere_legs", [((FX - 4 + 7.5 * math.cos(a), FY - 26 + 7.5 * math.sin(a), 0.0), (FX - 4 + 8.6 * math.cos(a), FY - 26 + 8.6 * math.sin(a), 12.0), 0.7) for a in [math.radians(60 * k) for k in range(6)]], col, M["tank"])
    bars("pipe_rack", [((FX + 20, FY + 14, 3.0), (-12, 12, 3.0), 0.8), ((FX + 20, FY + 16, 3.6), (-12, 14, 3.6), 0.5)]
         + [((x, FY + 15 - (x - FX - 20) * (FY + 2) / (-12 - FX - 20), 0.0), (x, FY + 15 - (x - FX - 20) * (FY + 2) / (-12 - FX - 20), 3.4), 0.5) for x in range(int(FX) + 30, -12, 14)], col, M["mast"])

    # floodlight masts
    out["floods"] = []
    for i, (x, y) in enumerate([(95, 75), (95, -75), (-70, 100), (-95, -70), (20, 118), (20, -118)]):
        bars(f"flood_mast_{i}", [((x, y, 0.0), (x, y, 42.0), 0.6)], col, M["mast"])
        head = e2f.box(f"flood_head_{i}", (4.4, 0.3, 1.5), (x, y, 43.0), col, lamp_mat, bevel=0)
        head.rotation_euler = (0, 0, math.atan2(y, x) + math.pi / 2)
        back = e2f.box(f"flood_back_{i}", (4.8, 0.4, 1.9), (x * 1.004, y * 1.004, 43.0), col, M["mast"], bevel=0)
        back.rotation_euler = head.rotation_euler
        out["floods"].append((x, y, 43.6))

    # hangar (integration building) at the end of the road, and the far processing building
    HX = 470.0
    e2f.box("hangar_wall_n", (130, 1.0, 34), (HX + 65, 39, 17), col, M["hangar"], bevel=0)
    e2f.box("hangar_wall_s", (130, 1.0, 34), (HX + 65, -39, 17), col, M["hangar"], bevel=0)
    e2f.box("hangar_wall_e", (1.0, 78, 34), (HX + 130, 0, 17), col, M["hangar"], bevel=0)
    for sy in (-1, 1):
        e2f.box(f"hangar_wall_w{sy}", (1.0, 29, 34), (HX, sy * 24.5, 17), col, M["hangar"], bevel=0)
    e2f.box("hangar_wall_w_top", (1.0, 20, 6), (HX, 0, 31), col, M["hangar"], bevel=0)
    e2f.box("hangar_floor", (129, 77, 0.4), (HX + 65, 0, 0.1), col, M["road"], bevel=0)
    if hangar_roof:
        e2f.box("hangar_roof", (134, 82, 1.5), (HX + 65, 0, 34.7), col, M["roof"], bevel=0)
    if hangar_roof:
        e2f.box("hangar_door", (0.6, 20, 28), (HX - 0.2, 0, 14), col, M["door"], bevel=0)
    e2f.box("annex", (60, 40, 14), (HX + 40, 62, 7), col, M["hangar"], bevel=0)
    e2f.box("processing", (90, 60, 26), (980, 520, 13), col, mat_siding("processing_siding", (0.55, 0.55, 0.52)), bevel=0)
    e2f.box("processing_roof", (94, 64, 1.2), (980, 520, 26.6), col, M["roof"], bevel=0)

    if after:
        rnd = random.Random(36)
        debris = []
        for _ in range(140):
            r = rnd.uniform(6, 95) * rnd.uniform(0.3, 1.0)
            a = rnd.uniform(0, 2 * math.pi)
            p = Vector((r * math.cos(a), r * math.sin(a), 0.15))
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.0, 0.5))).normalized() * rnd.uniform(1.5, 9.0)
            debris.append((p, p + d, rnd.uniform(0.25, 0.8)))
        # the fallen strongback: bent runs of lattice lying across the road side of the pad
        for k in range(9):
            x0 = 12 + k * 8.0
            y0 = rnd.uniform(-9, 9)
            debris.append(((x0, y0, 0.4), (x0 + 9, y0 + rnd.uniform(-4, 4), rnd.uniform(0.4, 3.5)), 0.9))
            debris.append(((x0, y0 + 4, 0.4), (x0 + 8, y0 + 4 + rnd.uniform(-4, 4), rnd.uniform(0.4, 2.5)), 0.7))
        bars("debris", debris, col, M["soot"])
        e2f.box("deck_soot", (19, 19, 0.08), (0, 0, DECK_Z + 0.04), col, M["soot"], bevel=0)
    return out


# ----------------------------------------------------------------------------- light


def sky(scene, elevation, rotation, strength, exposure=0.0):
    """A physical sky with the sun at `elevation` degrees; rotation 0 puts the sun toward +Y... turn it to taste."""
    w = bpy.data.worlds.new("Sky")
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    tex = nt.nodes.new("ShaderNodeTexSky")
    for kind in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING"):
        try:
            tex.sky_type = kind
            break
        except TypeError:
            continue
    for attr, val in (("sun_elevation", math.radians(elevation)), ("sun_rotation", math.radians(rotation)), ("sun_size", math.radians(0.8)),
                      ("air_density", 1.0), ("dust_density", 1.6), ("aerosol_density", 1.6), ("ozone_density", 1.0)):
        if hasattr(tex, attr):
            setattr(tex, attr, val)
    nt.links.new(tex.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    scene.world = w
    scene.view_settings.exposure = exposure
    return w


def light_state(scene, state, pad):
    if state == "DAY":
        sky(scene, 42, 205, 0.075)
    elif state == "DUSK":
        sky(scene, 2.2, 255, 0.5)
    elif state == "AFTER":
        sky(scene, 6.0, 80, 0.30)
    else:  # NIGHT
        w = e2f.world(scene, (0.006, 0.010, 0.022), 1.0)
        nd = e2f.Nodes(w.node_tree)
        bg = next(n for n in nd.n if n.type == "BACKGROUND")
        stars = nd.ramp(nd.noise(700.0, 2.0, 0.5), [(0.74, e2f.gray(0)), (0.77, e2f.gray(1))])
        nd.set(bg, "Color", nd.mix(stars, e2f.rgba(0.006, 0.010, 0.022), e2f.rgba(0.55, 0.62, 0.80)))
        for i, (x, y, z) in enumerate(pad["floods"]):
            spot(f"flood_{i}", (x * 0.97, y * 0.97, z), (0, 0, 40), 5.5e5, angle=62, blend=0.6, color=(1.0, 0.95, 0.86), col=pad["col"], radius=1.5)
        # work lights on the tower and under the deck, a moonlit fill
        spot("tower_light", (-22, 0, 112), (-6, 0, 40), 1.2e5, angle=50, color=(0.85, 0.92, 1.0), col=pad["col"], radius=1.0)
        e2f.area_light("deck_fill", (0, -13, 1.5), (0, 0, DECK_Z), (10, 3), 9000, (1.0, 0.9, 0.75), pad["col"])
        sun = bpy.data.lights.new("moon", "SUN")
        sun.energy = 0.09
        sun.color = (0.6, 0.72, 1.0)
        o = bpy.data.objects.new("moon", sun)
        o.rotation_euler = (math.radians(55), 0, math.radians(140))
        e2f.link(o, pad["col"])


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 11)
    rig.cam.data.clip_start = 0.5
    rig.cam.data.clip_end = 40000
    rig.cam.data.dof.use_dof = fstop is not None
    rig.pose(0, target, az, dist, height)
    return rig


# ----------------------------------------------------------------------------- stills sheet

VIEWS = {
    # state: (build options, [(camera name, target, az, dist, height, lens, fstop)])
    "DAY": (dict(te="upright"), [
        ("aerial", (10, 0, 40), -52, 520, 210, 35, None),
        ("ground", (0, -4, 50), -100, 250, -46, 28, None),
    ]),
    "ROLLOUT": (dict(te="rollout"), [
        ("rollout", (215, 0, 12), -68, 200, 22, 40, None),
    ]),
    "DUSK": (dict(te="raise"), [
        ("raise", (24, 0, 38), -112, 190, -34, 30, None),
    ]),
    "NIGHT": (dict(te="back"), [
        ("hero", (0, -4, 48), -78, 265, -45, 28, None),
        ("engines", (0.0, 0.6, DECK_Z + 1.0), 90, 6.5, -4.6, 17, None),
        ("holddown", (0, 0, DECK_Z + 1.2), -62, 21, 2.2, 32, 5.6),
    ]),
    "AFTER": (dict(te="upright", rocket=False, lightning=False, erector=False), [
        ("aerial", (0, 0, 20), -52, 430, 190, 35, None),
        ("low", (0, -6, 26), -96, 190, -22, 28, None),
    ]),
}

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "pad.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "DAY"
    opts, views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    pad = build_pad("DAY" if STATE == "ROLLOUT" else STATE, **opts)
    light_state(scene, "DAY" if STATE == "ROLLOUT" else STATE, pad)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        rig = camera(f"cam_{name}", target, az, dist, height, lens, fstop)
        e2f.cut_to(scene, rig, i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views])
