"""Solar Superstorm (video 16, photoreal remake): the big power transformer, whole and cut open.

Our own generic design, no maker's name (the nameplate is blank). The lab around it is xlab.py. Inside parts, flows and
the gauge are in xfmr_parts.py.

  build_transformer(name, col, at=(0,0,0), yaw=0.0, scale=1.0, cutaway=False, blocker=False) -> dict T
      Local frame: x along the tank (length), -y the front (control cabinet), +y the radiators, z up, origin on the ground
      in the middle of the tank. yaw in degrees around Z. Real size at scale 1: x -4.75..4.25, y -1.75..2.45, tank top
      z = 4.50, top of the high-voltage bushings z = 7.42.
      T: "root" (an empty: move, turn or scale the whole unit with it), "parts" {material key: mesh object} of the
      outside, "fans" [objects that turn about their own local Y: key rotation_euler[1]], "hv" / "lv" [local points of the
      terminals], "neutral" (local point), "ground" (local point of the ground plate), "lead" (local polyline of the
      copper ground lead), "p"(x, y, z) -> world point of a local point. With cutaway=True also the inside: see
      xfmr_parts.build_inside for the keys and the effect functions.
  materials() -> {key: material}, made once per scene and shared by every unit.
  copy_transformer(T, name, col, at, yaw, scale) -> root: a cheap second unit that shares the first one's meshes.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "lib"), os.path.join(HERE, "..", "newglenn"), HERE):
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import engine_parts as ep  # noqa: E402
from engine_parts import PI, Parts  # noqa: E402

# the tank, in meters at scale 1
TX, TY = 3.60, 1.25                 # half length, half depth (outside)
WALL = 0.06
Z0, SILL, ZT = 0.30, 0.78, 4.50     # underside of the tank, top of the sill left standing in the cutaway, tank top
CUT_X, CUT_Y = -2.10, 0.0           # the cutaway takes x > CUT_X, y < CUT_Y, z > SILL
HV_X = (-2.10, 0.0, 2.10)
HV_Y, LV_Y = 0.34, 0.92
HV_TOP, LV_TOP = 7.42, 5.72
NEUTRAL = (3.15, 0.34, 5.60)        # the neutral bushing's terminal
LEAD_X, LEAD_Y = 3.95, 0.62         # the ground lead runs down the +X end of the tank here
GROUND = (LEAD_X, LEAD_Y, 0.05)
LEAD = [(LEAD_X, LEAD_Y, 0.06), (LEAD_X, LEAD_Y, 5.62), (NEUTRAL[0], NEUTRAL[1], 5.80), (NEUTRAL[0], NEUTRAL[1], NEUTRAL[2])]
LEAD_R = 0.034
BLOCK_Z = (1.75, 2.75)              # where the blocker box sits on the lead (its bottom and top)


# ----------------------------------------------------------------------------- materials


def _paint(name, color, rough=0.38):
    """Shop-painted tank steel: even, a little orange peel, faint runs of dirt down the walls."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    mp = nd.new("ShaderNodeMapping")
    nd.l.new(co, mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (5.0, 5.0, 0.35)
    runs = nd.noise(1.0, 6.0, 0.65, mp.outputs[0])
    slow = nd.noise(0.7, 5.0, 0.6, co)
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", runs, slow), 0.95)
    nd.set(bsdf, "Base Color", nd.mix(k, e2f.rgba(*color), e2f.rgba(*(c * 0.42 for c in color))))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", runs, 0.5), 0.25)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(70.0, 3.0, 0.5, co), strength=0.05, distance=0.002))
    return mat


def _radiator(name, color):
    """Pressed radiator panels: shallow vertical flutes."""
    mat = _paint(name, color, 0.36)
    nd = e2f.Nodes(mat.node_tree)
    bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    f = nd.math("ABSOLUTE", nd.math("SINE", nd.math("MULTIPLY", nd.math("ADD", sep.outputs["Y"], sep.outputs["X"]), PI / 0.075)))
    nd.set(bsdf, "Normal", nd.bump(f, strength=0.6, distance=0.012))
    return mat


def _copper(name, color=(0.78, 0.30, 0.13), rough=0.27):
    mat, nd, bsdf = e2f.material(name, Metallic=1.0)
    co = e2f.object_coords(nd)
    n = nd.noise(3.0, 6.0, 0.62, co)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", n, 0.7), e2f.rgba(*color), e2f.rgba(color[0] * 0.45, color[1] * 0.38, color[2] * 0.36)))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 0.25)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(220.0, 3.0, 0.5, co), strength=0.05, distance=0.001))
    return mat


_OUTSIDE = {
    "xf_tank": lambda n: _paint(n, (0.30, 0.325, 0.335)),
    "xf_trim": lambda n: _paint(n, (0.20, 0.215, 0.225), 0.42),
    "xf_cab": lambda n: _paint(n, (0.36, 0.385, 0.39), 0.34),
    "xf_rad": lambda n: _radiator(n, (0.28, 0.305, 0.315)),
    "xf_base": lambda n: _paint(n, (0.045, 0.048, 0.052), 0.5),
    "xf_porc": lambda n: e2f.mat_plain(n, (0.070, 0.020, 0.010), rough=0.16, **{"Coat Weight": 0.8, "Coat Roughness": 0.05}),
    "xf_alu": lambda n: e2f.mat_metal(n, (0.62, 0.62, 0.63), rough=0.27, aniso=0.0),
    "xf_steel": lambda n: e2f.mat_metal(n, (0.40, 0.40, 0.41), rough=0.34, aniso=0.0),
    "xf_copper": lambda n: _copper(n),
    "xf_dark": lambda n: e2f.mat_plain(n, (0.014, 0.015, 0.017), rough=0.55),
    "xf_plate": lambda n: e2f.mat_metal(n, (0.70, 0.70, 0.69), rough=0.36, aniso=0.0),
    "xf_glass": lambda n: e2f.mat_plain(n, (0.55, 0.56, 0.55), rough=0.12, **{"Coat Weight": 1.0}),
    "xf_silica": lambda n: e2f.mat_plain(n, (0.55, 0.17, 0.03), rough=0.25, **{"Coat Weight": 1.0}),
}


def materials():
    out = {}
    for k, make in _OUTSIDE.items():
        m = bpy.data.materials.get(k)
        out[k] = m if m is not None else make(k)
    return out


# ----------------------------------------------------------------------------- the outside


def shed_profile(z0, z1, core, big, small, pitch):
    """A porcelain insulator's outline (height, radius), sheds alternating large and small, sloping down outward."""
    n = max(2, round((z1 - z0) / pitch))
    p = (z1 - z0) / n
    prof = [(z0, 0.0), (z0, core)]
    for i in range(n):
        z, r = z0 + i * p, big if i % 2 == 0 else small
        prof += [(z + p * 0.10, core), (z + p * 0.22, core + (r - core) * 0.55), (z + p * 0.16, r - 0.006), (z + p * 0.26, r), (z + p * 0.38, r - 0.008), (z + p * 0.74, core + 0.012), (z + p * 0.95, core)]
    return prof + [(z1, core), (z1, 0.0)]


def bushing(P, x, y, base, top, r=0.17, big=0.27, small=0.225, pitch=0.085, turret=0.30, ring=None, seg=48):
    """A bushing standing on the lid: turret, bolted flange, porcelain, cap, terminal, corona ring."""
    o = (x, y, 0)
    rt = big * 1.12
    if turret:
        P.lathe("xf_tank", [(base, 0), (base, rt), (base + turret, rt), (base + turret, 0)], o, seg=seg)
        P.lathe("xf_trim", [(base + turret - 0.03, rt), (base + turret - 0.03, rt + 0.055), (base + turret + 0.035, rt + 0.055), (base + turret + 0.035, 0.0), (base + turret - 0.03, 0.0)], o, seg=seg)
        P.bolts("xf_steel", (x, y, base + turret + 0.002), (0, 0, 1), rt + 0.028, 16, size=0.013, h=0.052)
    z = base + turret + 0.035
    P.lathe("xf_alu", [(z, 0), (z, r + 0.05), (z + 0.05, r + 0.05), (z + 0.09, r + 0.012), (z + 0.09, 0)], o, seg=seg)
    zt = top - (0.42 if ring else 0.16)
    P.lathe("xf_porc", shed_profile(z + 0.09, zt, r * 0.80, big, small, pitch), o, seg=seg)
    P.lathe("xf_alu", [(zt, 0), (zt, r * 1.02), (zt + 0.05, r * 1.02), (zt + 0.07, r * 0.8), (zt + (0.20 if ring else 0.07), r * 0.8), (zt + (0.24 if ring else 0.09), r * 0.55), (zt + (0.24 if ring else 0.09), 0)], o, seg=seg)
    P.cyl("xf_alu", (x, y, zt), (x, y, top), 0.032 if ring else 0.022, 20)
    if ring:
        zr = zt + 0.10
        P.torus("xf_alu", (x, y, zr), (0, 0, 1), ring, 0.036, 72, 16)
        for k in range(4):
            t = PI / 4 + k * PI / 2
            P.cyl("xf_alu", (x + math.cos(t) * r * 0.7, y + math.sin(t) * r * 0.7, zt + 0.14), (x + math.cos(t) * ring, y + math.sin(t) * ring, zr), 0.011, 10)
        P.box("xf_alu", (0.13, 0.03, 0.10), (x, y, top - 0.04))


def _panel(P, key, a, b, y, z0, z1, t=WALL, axis="x"):
    """A wall plate from a to b along an axis; y is the plate's middle across it."""
    if b - a < 1e-6:
        return
    size, loc = ((b - a), t, z1 - z0), ((a + b) / 2, y, (z0 + z1) / 2)
    if axis == "y":
        size, loc = (t, b - a, z1 - z0), (y, (a + b) / 2, (z0 + z1) / 2)
    P.box(key, size, loc)


def _tank(P, cut):
    yf, xe = TY - WALL / 2, TX - WALL / 2
    P.box("xf_tank", (2 * TX, 2 * TY, 0.08), (0, 0, Z0 + 0.04))
    zb, zl = Z0 + 0.08, ZT - 0.05
    _panel(P, "xf_tank", -TX, TX, yf, zb, zl)                                  # back
    _panel(P, "xf_tank", -TY + WALL, TY - WALL, -xe, zb, zl, axis="y")         # left end
    if cut:
        _panel(P, "xf_tank", -TX, CUT_X, -yf, zb, zl)
        _panel(P, "xf_tank", CUT_X, TX, -yf, zb, SILL)
        _panel(P, "xf_tank", -TY + WALL, CUT_Y, xe, zb, SILL, axis="y")
        _panel(P, "xf_tank", CUT_Y, TY - WALL, xe, zb, zl, axis="y")
    else:
        _panel(P, "xf_tank", -TX, TX, -yf, zb, zl)
        _panel(P, "xf_tank", -TY + WALL, TY - WALL, xe, zb, zl, axis="y")
    # stiffening ribs: box posts and two belts, only where the wall stands
    W, D = 0.13, 0.10
    n = 9
    xs = [-TX + 0.42 + i * (2 * TX - 0.84) / (n - 1) for i in range(n)]
    top = ZT - 0.16
    for s in (-1, 1):
        for x in xs:
            gone = cut and s < 0 and x + W / 2 > CUT_X
            lo, hi = zb + 0.05, (SILL - 0.05 if gone else top)
            P.box("xf_tank", (W, D, hi - lo), (x, s * (TY + D / 2), (hi + lo) / 2))
        for z in (1.72, 3.10):
            x1 = CUT_X if cut and s < 0 else TX
            P.box("xf_tank", (x1 + TX - 0.03, 0.055, 0.10), ((x1 - TX) / 2, s * (TY + 0.0275), z))
        for y in ((-0.80, 0.0, 0.80) if s < 0 else (-0.80, 0.22, 1.02)):
            gone = cut and s > 0 and y < 0.2
            lo, hi = zb + 0.05, (SILL - 0.05 if gone else top)
            P.box("xf_tank", (D, W, hi - lo), (s * (TX + D / 2), y, (hi + lo) / 2))
        for z in (1.72, 3.10):
            y0 = CUT_Y if cut and s > 0 else -TY
            P.box("xf_tank", (0.055, TY - y0 - 0.03, 0.10), (s * (TX + 0.0275), (TY + y0) / 2, z))
    # lid and its bolted rim
    F = 0.11
    z = ZT - 0.10
    if cut:
        P.box("xf_tank", (2 * (TX + F), TY + F - CUT_Y, 0.05), (0, (TY + F + CUT_Y) / 2, ZT - 0.025))
        P.box("xf_tank", (CUT_X + TX + F, TY + F + CUT_Y, 0.05), ((CUT_X - TX - F) / 2, (CUT_Y - TY - F) / 2, ZT - 0.025))
    else:
        P.box("xf_tank", (2 * (TX + F), 2 * (TY + F), 0.05), (0, 0, ZT - 0.025))
    for s in (-1, 1):
        x1 = CUT_X if cut and s < 0 else TX + F
        P.box("xf_trim", (x1 + TX + F, F, 0.05), ((x1 - TX - F) / 2, s * (TY + F / 2), ZT - 0.078))
        y0 = CUT_Y if cut and s > 0 else -TY
        P.box("xf_trim", (F, TY - y0, 0.05), (s * (TX + F / 2), (TY + y0) / 2, ZT - 0.078))
        for i in range(int((x1 + TX) / 0.19)):
            x = -TX + 0.09 + i * 0.19
            P.cyl("xf_steel", (x, s * (TY + F * 0.55), z - 0.03), (x, s * (TY + F * 0.55), ZT + 0.028), 0.017, 6)
        for i in range(int((TY - y0) / 0.19)):
            y = TY - 0.09 - i * 0.19
            P.cyl("xf_steel", (s * (TX + F * 0.55), y, z - 0.03), (s * (TX + F * 0.55), y, ZT + 0.028), 0.017, 6)


def _fan(name, col, M, root, loc, r=0.36, axis_y=1):
    """A radiator fan: a wire guard (still) and a rotor object that turns about its own Y."""
    P = Parts()
    ax = (0, axis_y, 0)
    P.lathe("xf_trim", [(-0.05, r), (-0.05, r + 0.025), (0.10, r + 0.025), (0.10, r)], loc, ax, 56)
    c = Vector(loc)
    for k in range(5):
        P.torus("xf_steel", c + Vector((0, axis_y * 0.105, 0)), ax, r * (0.24 + 0.18 * k), 0.0045, 48, 6)
    for k in range(6):
        t = PI * k / 6
        d = Vector((math.cos(t), 0, math.sin(t))) * r
        off = Vector((0, axis_y * 0.112, 0))
        P.cyl("xf_steel", c - d + off, c + d + off, 0.006, 6)
    P.finish(name + "_guard", col, M, root)
    R = Parts()
    R.cyl("xf_dark", (0, -0.04, 0), (0, 0.05, 0), 0.075, 24)
    for k in range(6):
        t = 2 * PI * k / 6
        d = Vector((math.cos(t), 0, math.sin(t)))
        rot = Matrix.Rotation(-t, 3, "Y") @ Matrix.Rotation(math.radians(28), 3, "X")
        R.box("xf_dark", (r * 0.78, 0.008, 0.17), d * (r * 0.52), rot=rot)
    out = R.finish(name, col, M, root)["xf_dark"]
    out.location = loc
    return out


def _radiators(P, name, col, M, root):
    fans = []
    z0, z1 = 0.85, 3.95
    # along the back: three banks of panels hung on headers
    for b, cx in enumerate((-2.3, 0.0, 2.3)):
        for z in (z0 + 0.10, z1 - 0.10):
            P.cyl("xf_trim", (cx - 0.98, 1.72, z), (cx + 0.98, 1.72, z), 0.075, 20)
            for sx in (-0.55, 0.55):
                P.cyl("xf_trim", (cx + sx, TY - 0.02, z), (cx + sx, 1.72, z), 0.07, 18)
                P.flange("xf_trim", (cx + sx, TY + 0.22, z), (0, 1, 0), 0.07, w=0.045, t=0.02, nb=8, bolt_key="xf_steel")
        for i in range(19):
            P.box("xf_rad", (0.028, 0.60, z1 - z0), (cx - 0.90 + i * 0.10, 1.83, (z0 + z1) / 2))
        for sx in (-0.48, 0.48):
            for k, z in enumerate((1.75, 3.05)):
                fans.append(_fan(f"{name}_fan_{b}_{'a' if sx < 0 else 'b'}{k}", col, M, root, (cx + sx, 2.24, z)))
        for z in (1.18, 2.40, 3.62):
            P.box("xf_trim", (1.98, 0.035, 0.05), (cx, 2.17, z))
    # at the left end: one deep bank whose fans face the front
    for y in (-0.55, 0.55):
        for z in (z0 + 0.10, z1 - 0.10):
            P.cyl("xf_trim", (-TX + 0.02, y, z), (-4.70, y, z), 0.075, 20)
            P.flange("xf_trim", (-TX - 0.13, y, z), (1, 0, 0), 0.075, w=0.045, t=0.02, nb=8, bolt_key="xf_steel")
    for i in range(10):
        P.box("xf_rad", (0.028, 1.90, z1 - z0), (-3.84 - i * 0.092, 0.0, (z0 + z1) / 2))
    for k, z in enumerate((1.75, 3.05)):
        fans.append(_fan(f"{name}_fan_end{k}", col, M, root, (-4.26, -1.02, z), 0.36, -1))
    for z in (1.18, 2.40, 3.62):
        P.box("xf_trim", (0.98, 0.035, 0.05), (-4.26, -0.97, z))
    return fans


def _conservator(P):
    """The oil expansion tank across the left end, its saddle, the pipe with the gas relay, the breather."""
    x, z, r = -3.36, 5.62, 0.43
    y0, y1 = -1.25, 1.35
    P.lathe("xf_tank", [(0, 0), (0, r * 0.55), (0.05, r * 0.86), (0.12, r), (y1 - y0 - 0.12, r), (y1 - y0 - 0.05, r * 0.86), (y1 - y0, r * 0.55), (y1 - y0, 0)], (x, y0, z), (0, 1, 0), 72)
    for y in (y0 + 0.14, y1 - 0.14):
        P.lathe("xf_trim", [(-0.02, r), (-0.02, r + 0.012), (0.02, r + 0.012), (0.02, r)], (x, y, z), (0, 1, 0), 72)
    for y in (-0.75, 0.85):
        for sx in (-0.19, 0.17):
            P.box("xf_trim", (0.09, 0.09, z - r * 0.80 - ZT), (x + sx, y, (z - r * 0.80 + ZT) / 2))
        P.box("xf_trim", (0.62, 0.12, 0.06), (x - 0.01, y, z - r))
        P.box("xf_trim", (0.52, 0.16, 0.03), (x - 0.01, y, ZT + 0.015))
    # sight glass on the front end
    P.cyl("xf_trim", (x, y0 - 0.05, z), (x, y0 + 0.02, z), 0.15, 36)
    P.cyl("xf_glass", (x, y0 - 0.056, z), (x, y0 - 0.04, z), 0.125, 36)
    P.box("xf_dark", (0.012, 0.004, 0.14), (x + 0.035, y0 - 0.059, z + 0.03), rot=(0, math.radians(38), 0))
    # the pipe
    pts = [(x + 0.30, 0.15, z - 0.36), (x + 0.75, 0.15, z - 0.42), (x + 0.75, 0.15, ZT - 0.02)]
    P.pipe("xf_tank", pts, 0.052, rb=0.14)
    P.flange("xf_trim", (x + 0.75, 0.15, ZT + 0.03), (0, 0, 1), 0.052, w=0.05, t=0.022, nb=6, bolt_key="xf_steel")
    P.box("xf_trim", (0.18, 0.18, 0.20), (x + 0.75, 0.15, ZT + 0.33))
    P.cyl("xf_glass", (x + 0.75, 0.055, ZT + 0.33), (x + 0.75, 0.05, ZT + 0.33), 0.05, 24)
    # the breather with its orange drying beads, hung on the left end
    bx, by = -TX - 0.09, -1.12
    P.pipe("xf_steel", [(x - 0.25, by, z - 0.30), (bx - 0.02, by, z - 0.42), (bx - 0.02, by, 2.55)], 0.018, rb=0.08)
    P.cyl("xf_silica", (bx - 0.02, by, 2.28), (bx - 0.02, by, 2.52), 0.062, 28)
    for zz in (2.24, 2.52):
        P.cyl("xf_dark", (bx - 0.02, by, zz), (bx - 0.02, by, zz + 0.045), 0.075, 28)


def _cabinet(P):
    x, yf, z0, z1 = -2.90, -TY - 0.10, 0.92, 2.55
    w, d = 0.98, 0.42
    yc = yf - d / 2
    P.box("xf_cab", (w, d, z1 - z0), (x, yc, (z0 + z1) / 2))
    P.box("xf_cab", (w + 0.08, d + 0.08, 0.035), (x, yc - 0.01, z1 + 0.016))
    y = yf - d
    for s in (-1, 1):
        P.box("xf_cab", (w / 2 - 0.035, 0.022, z1 - z0 - 0.08), (x + s * (w / 4 - 0.005), y - 0.012, (z0 + z1) / 2))
        for z in (z0 + 0.25, z1 - 0.25):
            P.cyl("xf_steel", (x + s * (w / 2 - 0.022), y - 0.025, z - 0.05), (x + s * (w / 2 - 0.022), y - 0.025, z + 0.05), 0.012, 12)
    P.box("xf_dark", (0.028, 0.03, 0.17), (x + 0.045, y - 0.038, 1.72))
    P.box("xf_steel", (0.022, 0.02, 0.13), (x + 0.045, y - 0.060, 1.72))
    P.box("xf_dark", (0.26, 0.006, 0.16), (x - 0.24, y - 0.025, 2.18))
    P.box("xf_glass", (0.24, 0.006, 0.14), (x - 0.24, y - 0.028, 2.18))
    for i in range(7):
        P.box("xf_dark", (0.26, 0.006, 0.010), (x + 0.24, y - 0.0245, 1.10 + i * 0.026))
    for sx in (-0.30, -0.12, 0.10):
        P.pipe("xf_steel", [(x + sx, yc, z1), (x + sx, yc, z1 + 0.35 + sx * 0.3), (x + sx, yf + 0.13, z1 + 0.35 + sx * 0.3)], 0.020, rb=0.08)
    # the blank nameplate on the wall above
    P.box("xf_trim", (0.56, 0.02, 0.40), (-2.62, -TY - 0.112, 3.62))
    P.box("xf_plate", (0.52, 0.008, 0.36), (-2.62, -TY - 0.126, 3.62))
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = (-2.62 + sx * 0.235, 3.62 + sz * 0.155)
            P.cyl("xf_steel", (c[0], -TY - 0.0, c[1]), (c[0], -TY - 0.136, c[1]), 0.010, 12)


def _fittings(P, cut):
    for y in (-0.72, 0.72):                                                    # skids
        P.box("xf_base", (2 * TX + 0.5, 0.26, 0.045), (0, y, 0.0225))
        P.box("xf_base", (2 * TX + 0.5, 0.07, 0.22), (0, y, 0.155))
        P.box("xf_base", (2 * TX + 0.5, 0.26, 0.036), (0, y, 0.281))
    for sx in (-1, 1):
        for sy in (-1, 1):                                                     # jacking pads low, lifting lugs high
            P.box("xf_tank", (0.34, 0.20, 0.05), (sx * (TX - 0.64), sy * (TY + 0.10), 0.62))
            for k in (-0.12, 0.12):
                P.box("xf_tank", (0.03, 0.18, 0.22), (sx * (TX - 0.64) + k, sy * (TY + 0.09), 0.49))
            if cut and sx > 0 and sy < 0:
                continue
            P.box("xf_tank", (0.055, 0.26, 0.46), (sx * (TX - 0.18), sy * (TY + 0.11), 4.12))
            P.cyl("xf_tank", (sx * (TX - 0.18) - 0.10, sy * (TY + 0.16), 4.16), (sx * (TX - 0.18) + 0.10, sy * (TY + 0.16), 4.16), 0.07, 24)
            P.cyl("xf_steel", (sx * (TX - 0.18) - 0.104, sy * (TY + 0.16), 4.16), (sx * (TX - 0.18) + 0.104, sy * (TY + 0.16), 4.16), 0.040, 24)
    # drain valve at the front, near the right end
    P.cyl("xf_steel", (2.0, -TY, 0.55), (2.0, -TY - 0.22, 0.55), 0.045, 20)
    P.flange("xf_steel", (2.0, -TY - 0.10, 0.55), (0, 1, 0), 0.045, w=0.035, t=0.015, nb=6, bolt_key="xf_steel")
    P.cyl("xf_steel", (2.0, -TY - 0.17, 0.55), (2.0, -TY - 0.17, 0.68), 0.014, 12)
    # hatches and a pressure relief valve on the lid
    for x in (-1.05, 1.05):
        P.lathe("xf_trim", [(ZT, 0), (ZT, 0.24), (ZT + 0.05, 0.24), (ZT + 0.05, 0)], (x, 0.62, 0), seg=40)
        P.bolts("xf_steel", (x, 0.62, ZT + 0.05), (0, 0, 1), 0.205, 12, size=0.013, h=0.016)
    P.lathe("xf_trim", [(ZT, 0), (ZT, 0.10), (ZT + 0.12, 0.10), (ZT + 0.12, 0.14), (ZT + 0.17, 0.14), (ZT + 0.21, 0.06), (ZT + 0.21, 0)], (2.72, 0.98, 0), seg=32)


def _ground(P, blocker):
    x, y = LEAD_X, LEAD_Y
    P.box("xf_plate", (0.62, 0.42, 0.030), (x + 0.02, y, 0.015))
    P.box("xf_copper", (0.26, 0.20, 0.022), (x, y, 0.041))
    for sx in (-0.09, 0.09):
        for sy in (-0.065, 0.065):
            P.cyl("xf_steel", (x + sx, y + sy, 0.04), (x + sx, y + sy, 0.075), 0.017, 6)
    for sx in (-0.24, 0.28):
        P.cyl("xf_steel", (x + sx, y, 0.02), (x + sx, y, 0.055), 0.022, 6)
    P.cyl("xf_copper", (x, y, 0.05), (x, y, 0.15), 0.055, 24)
    if blocker:
        P.sweep("xf_copper", [LEAD[0], (x, y, BLOCK_Z[0] + 0.02)], LEAD_R, 16)
        P.sweep("xf_copper", ep.fillet([(x, y, BLOCK_Z[1] - 0.02)] + LEAD[1:], 0.30, 12), LEAD_R, 16)
    else:
        P.sweep("xf_copper", ep.fillet(LEAD, 0.30, 12), LEAD_R, 16)
    for z in (0.95, 1.55, 3.35, 4.15):                                          # porcelain standoffs on brackets
        P.box("xf_trim", (0.05, 0.13, 0.13), (TX + 0.025, y, z))
        P.lathe("xf_porc", [(0, 0), (0, 0.040), (0.03, 0.055), (0.05, 0.036), (0.08, 0.055), (0.10, 0.036), (0.13, 0.055), (0.16, 0.036), (0.27, 0.036), (0.27, 0)], (TX + 0.05, y, z), (1, 0, 0), 28)
        P.box("xf_steel", (0.09, 0.11, 0.055), (x - 0.002, y, z))
    P.box("xf_copper", (0.10, 0.075, 0.075), (NEUTRAL[0], NEUTRAL[1], NEUTRAL[2] + 0.03))


def build_blocker(name, col, M, root):
    """The blocker: a gray steel box hung in the ground lead, a bushing where the lead enters and leaves."""
    P = Parts()
    x, y = LEAD_X, LEAD_Y
    z0, z1 = BLOCK_Z
    cx = x + 0.10
    P.box("xf_cab", (0.66, 0.92, z1 - z0 - 0.30), (cx, y, (z0 + z1) / 2))
    P.box("xf_cab", (0.72, 0.98, 0.03), (cx, y, z1 - 0.138))
    P.box("xf_cab", (0.020, 0.82, z1 - z0 - 0.42), (cx + 0.338, y, (z0 + z1) / 2))
    P.box("xf_steel", (0.02, 0.025, 0.14), (cx + 0.360, y + 0.33, (z0 + z1) / 2))
    P.box("xf_cab", (0.58, 0.016, z1 - z0 - 0.42), (cx, y - 0.466, (z0 + z1) / 2))
    for i in range(8):
        P.box("xf_dark", (0.36, 0.006, 0.014), (cx, y - 0.4755, z0 + 0.27 + i * 0.034))
        P.box("xf_dark", (0.006, 0.46, 0.014), (cx + 0.3495, y, z0 + 0.27 + i * 0.034))
    for z, s in ((z0 + 0.15, -1), (z1 - 0.13, 1)):
        P.lathe("xf_porc", [(0, 0), (0, 0.085), (0.02, 0.10), (0.05, 0.07), (0.07, 0.092), (0.10, 0.06), (0.12, 0.08), (0.15, 0.048), (0.17, 0.048), (0.17, 0)], (x, y, z), (0, 0, s), 32)
    for dy in (-0.30, 0.30):
        for z in (z0 + 0.32, z1 - 0.32):
            P.box("xf_trim", (0.14, 0.07, 0.07), (TX + 0.07, y + dy, z))
    return P.finish(name, col, M, root, bevel={"xf_cab": 0.012})


def build_transformer(name, col, at=(0, 0, 0), yaw=0.0, scale=1.0, cutaway=False, blocker=False):
    M = materials()
    root = e2f.empty(name, at, col)
    root.rotation_euler = (0, 0, math.radians(yaw))
    root.scale = (scale,) * 3
    T = {"name": name, "root": root, "col": col, "M": M, "cutaway": cutaway, "scale": scale,
         "hv": [(x, HV_Y, HV_TOP) for x in HV_X], "lv": [(x, LV_Y, LV_TOP) for x in HV_X], "neutral": NEUTRAL, "ground": GROUND, "lead": list(LEAD)}
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    T["p"] = lambda x, y, z: Vector((at[0] + scale * (x * ca - y * sa), at[1] + scale * (x * sa + y * ca), at[2] + scale * z))
    P = Parts()
    _tank(P, cutaway)
    T["fans"] = _radiators(P, name, col, M, root)
    _conservator(P)
    _cabinet(P)
    _fittings(P, cutaway)
    _ground(P, blocker)
    for x in HV_X:
        bushing(P, x, HV_Y, ZT, HV_TOP, ring=0.36)
        bushing(P, x, LV_Y, ZT, LV_TOP, r=0.105, big=0.155, small=0.135, pitch=0.075, turret=0.14, seg=36)
    bushing(P, NEUTRAL[0], NEUTRAL[1], ZT, NEUTRAL[2], r=0.10, big=0.15, small=0.13, pitch=0.075, turret=0.14, seg=36)
    T["parts"] = P.finish(name, col, M, root, bevel={"xf_tank": 0.010, "xf_cab": 0.012, "xf_trim": 0.006, "xf_base": 0.006})
    if blocker:
        T["blocker"] = build_blocker(name + "_blocker", col, M, root)
    if cutaway:
        import xfmr_parts
        xfmr_parts.build_inside(T, blocker)
    return T


def copy_transformer(T, name, col, at=(0, 0, 0), yaw=0.0, scale=1.0):
    """A second unit from the same meshes (linked, so it costs almost no memory)."""
    root = e2f.empty(name, at, col)
    root.rotation_euler = (0, 0, math.radians(yaw))
    root.scale = (scale,) * 3
    for o in T["root"].children_recursive:
        c = o.copy()
        c.animation_data_clear()
        c.name = f"{name}_{o.name}"
        c.parent = root
        col.objects.link(c)
    return root


if __name__ == "__main__":          # a plain look at the outside, 4 views (the lab stills are xlab.py's)
    argv = sys.argv[sys.argv.index("--") + 1:]
    scene = e2f.reset(frames=4)
    e2f.cycles(scene, samples=24, threshold=0.05)
    e2f.world(scene, (0.35, 0.42, 0.52), 0.6)
    c = e2f.collection("x")
    e2f.box("ground", (60, 60, 0.1), (0, 0, -0.05), c, e2f.mat_plain("g", (0.10, 0.10, 0.095), rough=0.8), bevel=0)
    e2f.area_light("sun", (9, -12, 14), (0, 0, 2), (3, 3), 5200, (1, 0.93, 0.84), c)
    build_transformer("xf", c)
    import engine
    for i, (az, d, h) in enumerate(((58, 19, 3), (100, 19, 2), (-50, 19, 4), (20, 15, 2))):
        e2f.cut_to(scene, engine.camera(f"c{i}", (0, 0, 3.2), az, d, h, 40), i)
    os.makedirs(os.path.dirname(os.path.abspath(argv[0])), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(argv[0]))
    print("SAVED faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
