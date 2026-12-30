"""Titan (video 15, photoreal remake): the submersible's exterior, as a reusable model.

Generic on purpose: no logos, no names, no lettering. The window is dark glass (an opaque black disc under a clear
coat): nothing and nobody is ever visible inside. Sizes follow the approved pressure hull of blender/titan_pilot
(cylinder radius 0.84 m, rings 0.88 m, dome radius 0.72 m, window 0.24 m).

    import sub
    S = sub.build_sub(col, name="sub", scale=1.0, lamps=0.0, beams=0.0)
    S["root"].location = (x, y, z)            # the hull axis; the skids' underside is sub.FOOT * scale below it
    D = sub.build_dome(col, name="dome", scale=1.0)

build_sub(col, name="sub", scale=1.0, lamps=0.0, beams=0.0, mats=None) -> dict
    The whole submersible, nose toward +X, 6.7 m long at scale 1 (nose at x = +NOSE_X, tail at x = TAIL_X, both
    measured from the root). Everything is parented to one empty, S["root"]: move, turn and scale that.
    scale   a miniature is the same model with scale=0.02 (13 cm long) and so on; textures and bevels scale along.
    lamps   0..1, how bright the six small exterior lamps glow (a Value node named "lamps" in S["lamp_mat"]; key it
            with seq.val_keys(S["lamp_mat"], "lamps", [(frame, value), ...])).
    beams   watts of each of the two real spot lights behind the top lamps (0 = none are made). They are only worth
            having under water, where the murk shows their cones; S["beams"] lists the light objects (key
            .data.energy).
    mats    a dict from an earlier build_sub()/build_dome() call (S["mats"]), to share materials between copies.
    Returns {"root", "fairing", "hump", "tail", "ring", "dome", "window", "thrusters" [4 empties: tail left, tail
    right, side left, side right], "props" [4 propeller objects, spin them about their local X], "skid", "lamps"
    [objects], "lamp_mat", "beams" [light objects], "mats" {name: material}, "objects" [every mesh object]}.

build_dome(col, name="dome", scale=1.0, mats=None) -> dict
    The titanium front dome alone, as a loose part: flange, 18 empty bolt holes, window ring and dark window.
    Its root is at the middle of the flange's seat (the face that bolts to the hull); the dome bulges toward +X.
    The flange is 0.86 m in radius and the dome reaches 0.83 m (DOME_DEPTH) in front of the seat. Lying on a
    surface with its window up, rotate the root so local +X points along the surface normal: its seat is then on
    the surface. Returns {"root", "dome", "window", "mats", "objects"}.

Constants: LENGTH 6.7, NOSE_X 2.13, TAIL_X -4.57, FOOT 1.42 (axis to the underside of the skids), R_FAIRING 1.0,
TOP 1.17 (axis to the top of the lamp bar), HALF_WIDTH 1.56 (axis to the outside of the side thrusters), DOME_DEPTH 0.83,
FLANGE_R 0.86.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import pad as P  # noqa: E402  (New Glenn's pad.py: the Geo mesh collector)

LENGTH = 6.7
NOSE_X = 2.13
TAIL_X = NOSE_X - LENGTH
FOOT = 1.42
R_FAIRING = 1.0
TOP = 1.17
HALF_WIDTH = 1.56

# the pressure hull's own measures (blender/titan_pilot/build.py)
R_OUT, HALF, RING_W, LIP = 0.84, 1.2, 0.12, 0.10
FLANGE, DOME_R, DOME_RI, WIN_R = 0.07, 0.72, 0.64, 0.24
FLANGE_R = 0.86
SEAT_X = HALF + RING_W                 # where the dome's flange meets the ring, from the sub's root
DOME_DEPTH = FLANGE + DOME_R + 0.04    # seat to the front of the window ring


# ----------------------------------------------------------------------------- materials


def _sep(nd, vec):
    n = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(vec, n.inputs[0])
    return n.outputs


def mat_fairing(name="sub_white"):
    """White gel-coated composite: a soft gloss, faint panel seams, a little grime running along the body."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": 0.22, "Coat Roughness": 0.14})
    co = e2f.object_coords(nd)
    sep = _sep(nd, co)
    seam = None
    for x0 in (-3.05, -1.45, -0.25, 0.70):
        s = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", sep["X"], x0)), 0.006)
        seam = s if seam is None else nd.math("MAXIMUM", seam, s)
    ang = nd.math("DIVIDE", nd.math("ARCTAN2", sep["Y"], sep["Z"]), 2 * math.pi)
    fr = nd.math("FRACT", nd.math("ADD", nd.math("MULTIPLY", ang, 4.0), 0.5))
    seam = nd.math("MAXIMUM", seam, nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", fr, 0.5)), 0.004))
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 2.2, 2.2)
    nd.l.new(co, mp.inputs["Vector"])
    streak = nd.noise(1.0, 5.0, 0.6, mp.outputs["Vector"])
    blot = nd.noise(1.3, 4.0, 0.55, co)
    grime = nd.math("MULTIPLY", nd.ramp(streak, [(0.45, e2f.gray(0)), (0.80, e2f.gray(1))]), 0.16)
    base = nd.mix(grime, e2f.rgba(0.70, 0.71, 0.70), e2f.rgba(0.36, 0.36, 0.33))
    base = nd.mix(nd.math("MULTIPLY", blot, 0.10), base, e2f.rgba(0.50, 0.51, 0.50))
    nd.set(bsdf, "Base Color", nd.mix(seam, base, e2f.rgba(0.10, 0.10, 0.10)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.30, nd.math("MULTIPLY", streak, 0.16)))
    h = nd.math("SUBTRACT", nd.math("MULTIPLY", blot, 0.04), nd.math("MULTIPLY", seam, 1.0))
    nd.set(bsdf, "Normal", nd.bump(h, strength=0.25, distance=0.004))
    return mat


def mat_lamp(name="sub_lamp", lamps=0.0):
    """A lamp lens: pale glass that glows by the Value node "lamps" (0..1)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.12, **{"Base Color": e2f.rgba(0.55, 0.58, 0.60), "Coat Weight": 0.5})
    val = nd.new("ShaderNodeValue")
    val.name = val.label = "lamps"
    val.outputs[0].default_value = lamps
    nd.set(bsdf, "Emission Color", e2f.rgba(0.82, 0.92, 1.0))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", val.outputs[0], 60.0))
    return mat


def materials(lamps=0.0):
    """Every material of the sub and the loose dome, by name."""
    return {
        "white": mat_fairing(),
        "titanium": e2f.mat_metal("sub_titanium", (0.50, 0.49, 0.47), rough=0.31),
        "steel": e2f.mat_metal("sub_steel", (0.30, 0.30, 0.31), rough=0.40, aniso=0.0),
        "glass": e2f.mat_plain("sub_window", (0.004, 0.005, 0.006), rough=0.04, **{"Coat Weight": 1.0, "Coat Roughness": 0.02}),
        "dark": e2f.mat_plain("sub_dark", (0.020, 0.021, 0.023), rough=0.45),
        "frame": e2f.mat_paint("sub_frame", (0.52, 0.53, 0.53), rough=0.45, wear=0.5),
        "hole": e2f.mat_plain("sub_hole", (0.006, 0.006, 0.006), rough=0.8),
        "lamp": mat_lamp(lamps=lamps),
    }


# ----------------------------------------------------------------------------- parts


def _dome_profile():
    """The front dome as a closed (x, r) outline: flange at x = 0..FLANGE, the shell, the hole for the window."""
    pts = [(0.0, DOME_RI), (0.0, FLANGE_R), (FLANGE, FLANGE_R), (FLANGE, DOME_R)]
    lo = math.degrees(math.asin(WIN_R / DOME_R))
    lo_in = math.degrees(math.asin(WIN_R / DOME_RI))
    steps = 30
    for s in range(1, steps + 1):
        phi = math.radians(90 - (90 - lo) * s / steps)
        pts.append((FLANGE + DOME_R * math.cos(phi), DOME_R * math.sin(phi)))
    for s in range(steps, -1, -1):
        phi = math.radians(90 - (90 - lo_in) * s / steps)
        pts.append((FLANGE + DOME_RI * math.cos(phi), DOME_RI * math.sin(phi)))
    return pts


def _dome_parts(name, col, M, root, x0, holes):
    """Dome, window ring, dark window (and the flange's 18 empty bolt holes) with the seat at x0 in root's space."""
    objs = []
    dome = e2f.lathe(f"{name}_dome", _dome_profile(), 128, col, [M["titanium"]], bevel=0.004)
    xw = FLANGE + DOME_R * math.cos(math.asin(WIN_R / DOME_R))
    ring = e2f.lathe(f"{name}_window_ring", [(xw - 0.03, 0.185), (xw - 0.03, 0.295), (xw + 0.035, 0.295), (xw + 0.05, 0.28), (xw + 0.05, 0.185)],
                     96, col, [M["titanium"]], bevel=0.003)
    win = e2f.lathe(f"{name}_window", [(xw - 0.10, 0.0), (xw - 0.10, 0.19), (xw + 0.028, 0.19), (xw + 0.040, 0.0)], 96, col, [M["glass"]])
    objs += [dome, ring, win]
    g = P.Geo()
    for k in range(18):
        th = 2 * math.pi * (k + 0.5) / 18
        y, z = 0.79 * math.sin(th), 0.79 * math.cos(th)
        if holes:
            g.tube((FLANGE - 0.02, y, z), (FLANGE + 0.0015, y, z), 0.021, 0, 14)
        else:
            g.tube((FLANGE - 0.01, y, z), (FLANGE + 0.006, y, z), 0.045, 1, 20)
            g.tube((FLANGE, y, z), (FLANGE + 0.040, y, z), 0.032, 1, 6)
    bolts = g.finish(f"{name}_bolts", col, [M["hole"], M["steel"]], smooth=not holes, angle=30)
    objs.append(bolts)
    for o in objs:
        o.parent = root
        o.location = (x0, 0, 0)
    return dome, win, objs


def _thruster(name, col, M, root, loc, vertical):
    """A small ducted thruster: shroud, hub, three blades, a bracket toward the body. Returns (empty, propeller)."""
    e = e2f.empty(name, loc, col)
    e.parent = root
    if vertical:
        e.rotation_euler = (0, -math.pi / 2, 0)
    duct = e2f.lathe(f"{name}_duct", [(-0.17, 0.200), (-0.17, 0.238), (-0.06, 0.252), (0.12, 0.252), (0.17, 0.226), (0.17, 0.205), (0.10, 0.214), (-0.10, 0.214)],
                     48, col, [M["dark"]], bevel=0.003)
    duct.parent = e
    hub = e2f.lathe(f"{name}_hub", [(-0.13, 0.0), (-0.13, 0.045), (0.06, 0.058), (0.13, 0.040), (0.16, 0.0)], 24, col, [M["steel"]])
    hub.parent = e
    g = P.Geo()
    for k in range(3):
        a = 2 * math.pi * k / 3
        c, s = math.cos(a), math.sin(a)
        # a flat blade from the hub to just inside the shroud, twisted a little
        p0, p1 = Vector((0.0, 0.05 * c, 0.05 * s)), Vector((0.0, 0.205 * c, 0.205 * s))
        side = Vector((0.045, -0.055 * s, 0.055 * c))
        g.add([tuple(p0 - side * 0.6), tuple(p0 + side * 0.6), tuple(p1 + side), tuple(p1 - side)], [(0, 1, 2, 3)], 0)
    for k in range(3):                                   # the three stays that hold the hub in the shroud
        a = 2 * math.pi * (k + 0.5) / 3
        g.beam((-0.11, 0.04 * math.cos(a), 0.04 * math.sin(a)), (-0.11, 0.214 * math.cos(a), 0.214 * math.sin(a)), 0.022, 1)
    prop = g.finish(f"{name}_prop", col, [M["steel"], M["dark"]])
    prop.parent = e
    return e, prop, [duct, hub, prop]


def build_sub(col, name="sub", scale=1.0, lamps=0.0, beams=0.0, mats=None):
    """The whole submersible (see the module docstring). Returns a dict of its parts; S["root"] carries it."""
    M = mats or materials(lamps)
    root = e2f.empty(name, (0, 0, 0), col)
    objs = []

    def own(o, loc=None, rot=None):
        o.parent = root
        if loc is not None:
            o.location = loc
        if rot is not None:
            o.rotation_euler = rot
        objs.append(o)
        return o

    # the white fairing: a shell round the pressure hull, open at the front where the titanium shows
    x_lip, x_aft = 1.17, -1.45
    fair = own(e2f.lathe(f"{name}_fairing", [(x_lip + 0.045, 0.892), (x_lip + 0.06, 0.93), (x_lip + 0.045, 0.975), (x_lip, R_FAIRING), (x_aft, R_FAIRING),
                                              (x_aft, 0.0), (x_lip - 0.2, 0.0), (x_lip - 0.2, 0.892)], 128, col, [M["white"]], bevel=0.004))
    # the tail cone, a separate molding (its joint with the body is a real line)
    tail_pts = [(x_aft - 0.012, 0.0), (x_aft - 0.012, R_FAIRING - 0.004)]
    n = 22
    for i in range(1, n + 1):
        t = i / n
        x = x_aft - 0.012 - t * 2.86
        r = (R_FAIRING - 0.004) - (R_FAIRING - 0.004 - 0.33) * (t ** 1.25)
        tail_pts.append((x, r))
    tail_pts += [(TAIL_X + 0.16, 0.30), (TAIL_X + 0.05, 0.20), (TAIL_X, 0.0)]
    tail = own(e2f.lathe(f"{name}_tail", tail_pts, 128, col, [M["white"]], bevel=0.003))
    # the hump along the top: a long low molding
    r_h, half_h = 0.42, 1.28
    hump_pts = [(-half_h - r_h, 0.0)]
    for i in range(1, 12):
        a = math.pi / 2 * i / 12
        hump_pts.append((-half_h - r_h * math.cos(a), r_h * math.sin(a)))
    hump_pts += [(-half_h, r_h), (half_h, r_h)]
    for i in range(1, 12):
        a = math.pi / 2 * (1 - i / 12)
        hump_pts.append((half_h + r_h * math.cos(a), r_h * math.sin(a)))
    hump_pts.append((half_h + r_h, 0.0))
    hump = own(e2f.lathe(f"{name}_hump", hump_pts, 64, col, [M["white"]]), loc=(-0.86, 0.0, 0.80))
    hump.scale = (1.0, 1.25, 0.78)

    # titanium: the front ring of the hull, then the dome with its window
    ring = own(e2f.lathe(f"{name}_ring", [(HALF - LIP, 0.70), (HALF - LIP, 0.88), (SEAT_X, 0.88), (SEAT_X, 0.70)], 128, col, [M["titanium"]], bevel=0.004))
    dome, win, dparts = _dome_parts(name, col, M, root, SEAT_X, holes=False)
    objs += dparts

    # four thrusters: two at the tail pushing fore and aft, two amidships pushing up and down
    thr, props = [], []
    spots = [((-2.75, 1.13, 0.05), False), ((-2.75, -1.13, 0.05), False), ((0.25, 1.30, 0.10), True), ((0.25, -1.30, 0.10), True)]
    g = P.Geo()
    for i, (loc, vertical) in enumerate(spots):
        e, prop, parts = _thruster(f"{name}_thruster_{i}", col, M, root, loc, vertical)
        thr.append(e)
        props.append(prop)
        objs += parts
        s = 1 if loc[1] > 0 else -1
        if vertical:                                     # an arm out from the body
            g.beam((loc[0], s * 0.90, loc[2]), (loc[0], s * (loc[1] * s - 0.24), loc[2]), 0.10, 0, h=0.07)
        else:                                            # a short pylon from the tail cone
            g.beam((loc[0], s * 0.45, loc[2]), (loc[0], s * (loc[1] * s - 0.24), loc[2]), 0.16, 0, h=0.06)
    # the skid frame: two runners with turned-up fronts, posts into the body, cross tubes, braces
    zr, yr, rt = -FOOT + 0.05, 0.80, 0.05
    for s in (-1, 1):
        y = s * yr
        g.pipe([(-2.75, y, zr + 0.16), (-2.55, y, zr), (1.45, y, zr), (1.72, y, zr + 0.20)], rt, 1, 12)
        for x in (-2.2, -0.9, 0.4, 1.3):
            top = -0.52 if x > -1.6 else -0.30
            g.tube((x, y, zr), (x, s * 0.70, top), rt * 0.9, 1, 10)
        g.tube((-2.2, y, zr), (-0.9, s * 0.72, -0.56), rt * 0.7, 1, 8)
        g.tube((1.3, y, zr), (0.4, s * 0.72, -0.56), rt * 0.7, 1, 8)
    for x in (-2.2, -0.9, 0.4, 1.3):
        g.tube((x, -yr, zr), (x, yr, zr), rt * 0.9, 1, 10)
    # two lifting eyes and a rail on the hump
    for x in (-1.75, 0.05):
        g.ring((x, 0.0), 0.05, 0.085, 1.10, 1.125, 2, 16)
        g.tube((x, 0.0, 1.05), (x, 0.0, 1.11), 0.035, 2, 8)
    # the lamp bar across the top front, and its lamps; two more low on the frame
    g.tube((1.02, -0.52, 1.10), (1.02, 0.52, 1.10), 0.028, 2, 10)
    for y in (-0.36, 0.36):
        g.tube((1.02, y, 0.88), (1.02, y, 1.10), 0.024, 2, 8)
    lamp_at = [(1.02, -0.45, 1.10), (1.02, -0.15, 1.10), (1.02, 0.15, 1.10), (1.02, 0.45, 1.10), (1.52, -yr, zr + 0.26), (1.52, yr, zr + 0.26)]
    for x, y, z in lamp_at:
        g.tube((x - 0.07, y, z), (x + 0.10, y, z), 0.062, 3, 16)
        g.tube((x + 0.10, y, z), (x + 0.118, y, z), 0.068, 3, 16)
    for y in (-yr, yr):
        g.tube((1.52, y, zr + 0.05), (1.52, y, zr + 0.26), 0.024, 2, 8)
    frame = own(g.finish(f"{name}_frame", col, [M["white"], M["frame"], M["steel"], M["dark"]], smooth=True, angle=50))
    lg = P.Geo()
    for x, y, z in lamp_at:
        lg.tube((x + 0.118, y, z), (x + 0.124, y, z), 0.054, 0, 16)
    lens = own(lg.finish(f"{name}_lamps", col, [M["lamp"]]))

    lights = []
    if beams:
        for i, y in enumerate((-0.30, 0.30)):
            li = bpy.data.lights.new(f"{name}_beam_{i}", "SPOT")
            li.energy = beams
            li.spot_size = math.radians(38)
            li.spot_blend = 0.55
            li.color = (0.82, 0.92, 1.0)
            li.shadow_soft_size = 0.05
            o = bpy.data.objects.new(f"{name}_beam_{i}", li)
            e2f.link(o, col)
            o.parent = root
            o.location = (1.18, y, 1.10)
            o.rotation_euler = (Vector((1.0, 0.0, -0.10))).to_track_quat("-Z", "Y").to_euler()
            lights.append(o)

    root.scale = (scale, scale, scale)
    return {"root": root, "fairing": fair, "hump": hump, "tail": tail, "ring": ring, "dome": dome, "window": win, "thrusters": thr, "props": props,
            "skid": frame, "lamps": [lens], "lamp_mat": M["lamp"], "beams": lights, "mats": M, "objects": objs}


def build_dome(col, name="dome", scale=1.0, mats=None):
    """The front dome alone, as a loose part (see the module docstring)."""
    M = mats or materials()
    root = e2f.empty(name, (0, 0, 0), col)
    dome, win, objs = _dome_parts(name, col, M, root, 0.0, holes=True)
    root.scale = (scale, scale, scale)
    return {"root": root, "dome": dome, "window": win, "mats": M, "objects": objs}


# ----------------------------------------------------------------------------- a quick look at the model alone

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "sub.blend")
    scene = e2f.reset(frames=2)
    e2f.cycles(scene, samples=48, threshold=0.03)
    P.sky(scene, 35, 120, 0.05, clouds=1.0, cover=0.5)
    col = e2f.collection("sub")
    e2f.box("floor", (60, 60, 0.2), (0, 0, -FOOT - 0.1), col, e2f.mat_concrete(), bevel=0)
    S = build_sub(col, lamps=0.4)
    D = build_dome(col, mats=S["mats"])
    D["root"].location = (2.2, -3.2, -FOOT)
    D["root"].rotation_euler = (0, -math.pi / 2, 0)
    for i, (az, dist, h, lens) in enumerate([(-55, 11.0, 1.6, 50), (62, 8.5, 0.6, 40)]):
        rig = e2f.Rig(f"cam_{i}", lens=lens, fstop=8)
        rig.cam.data.dof.use_dof = False
        rig.pose(0, (-0.6, 0, -0.2), az, dist, h)
        e2f.cut_to(scene, rig, i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT)
