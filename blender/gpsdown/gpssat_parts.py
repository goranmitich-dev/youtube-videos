"""GPS Down (video 17): the pieces of the navigation satellite in gpssat.py (its materials, the cutaway with the atomic
clock, the helix antennas, the flag, the tag, the pin and the dial, the signal's and the ghost's glow).
gpssat.py is the file chapters import; its docstring has the public API. Spacecraft basics (foil, wings, thrusters)
come from Solar Superstorm's craft_parts.py."""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("solarstorm", "newglenn", "lib"):
    _p = os.path.abspath(os.path.join(HERE, "..", _p))
    if _p not in sys.path:
        sys.path.append(_p)
import craft_parts as K  # noqa: E402
import e2f  # noqa: E402
import pad as P  # noqa: E402

GOLD, BLACK, WHITE, METAL, DARK, SILVER, LENS, CELLS, BACK, MIRROR, AMBERF, HOLE = range(12)
COPPER, TEFLON, COMB, LAMP, INNER, BOARD, BRASS = range(12, 19)
AMBER_RGB = (1.0, 0.42, 0.05)


# ----------------------------------------------------------------------------- materials


def _state(mat):
    """Values "amber" (tinted, faintly glowing) and "dark" (switched off, gray) on a finished Principled material."""
    nd = e2f.Nodes(mat.node_tree)
    bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    am, dk = K.value(nd, "amber"), K.value(nd, "dark")
    sock = bsdf.inputs["Base Color"]
    base = sock.links[0].from_socket if sock.links else tuple(sock.default_value)
    if isinstance(base, tuple):
        rgb = nd.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = base
        base = rgb.outputs[0]
    bw = nd.new("ShaderNodeRGBToBW")
    nd.l.new(base, bw.inputs[0])
    lum = nd.math("ADD", nd.math("MULTIPLY", bw.outputs[0], 1.25), 0.02)
    tint = nd.new("ShaderNodeVectorMath", operation="SCALE", inputs={0: AMBER_RGB})
    nd.l.new(lum, tint.inputs["Scale"])
    c = nd.mix(nd.math("MULTIPLY", am, 0.80), base, tint.outputs[0])
    gray = nd.new("ShaderNodeVectorMath", operation="SCALE", inputs={0: (0.9, 0.95, 1.0)})
    nd.l.new(nd.math("MULTIPLY", bw.outputs[0], 0.30), gray.inputs["Scale"])
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", dk, 0.92), c, gray.outputs[0]))
    es = bsdf.inputs["Emission Strength"]
    if not es.links and es.default_value == 0.0:
        nd.set(bsdf, "Emission Color", e2f.rgba(*AMBER_RGB))
        nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", am, 0.030))
    return mat


def _grime(mat, weathered, rough=0.35):
    """25 years in orbit, with "weathered": blotched, browned and dulled, peppered with small dark pits."""
    nd = e2f.Nodes(mat.node_tree)
    bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    if "weathered" in nd.n:
        w = nd.n["weathered"].outputs[0]
    else:
        w = K.value(nd, "weathered", weathered)
    co = e2f.object_coords(nd)
    blot = nd.ramp(nd.noise(2.3, 7.0, 0.66, co), [(0.38, e2f.gray(0.15)), (0.66, e2f.gray(1))])
    vo = nd.new("ShaderNodeTexVoronoi", feature="F1", inputs={"Scale": 15.0})
    nd.l.new(co, vo.inputs["Vector"])
    size = nd.math("MULTIPLY", K.sep(nd, vo.outputs["Color"])["X"], 0.13)
    pit = nd.math("LESS_THAN", vo.outputs["Distance"], size)
    s = bsdf.inputs["Base Color"]
    base = s.links[0].from_socket if s.links else None
    if base is None:
        rgb = nd.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = tuple(s.default_value)
        base = rgb.outputs[0]
    worn = nd.new("ShaderNodeVectorMath", operation="MULTIPLY", inputs={0: base, 1: (0.42, 0.35, 0.27)})
    c = nd.mix(nd.math("MULTIPLY", w, nd.math("MULTIPLY", blot, 0.85)), base, worn.outputs[0])
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", w, pit), 0.8), c, e2f.gray(0.02)))
    r = bsdf.inputs["Roughness"]
    r0 = r.links[0].from_socket if r.links else r.default_value
    nd.set(bsdf, "Roughness", nd.math("ADD", r0, nd.math("MULTIPLY", w, nd.math("MULTIPLY", blot, rough)), clamp=True))


def mat_lamp(name):
    """The status lamps: cool white, amber with "amber", out with "dark"."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.25, **{"Base Color": e2f.gray(0.12), "Coat Weight": 1.0})
    am, dk = K.value(nd, "amber"), K.value(nd, "dark")
    nd.set(bsdf, "Emission Color", nd.mix(am, e2f.rgba(0.80, 0.92, 1.0), e2f.rgba(*AMBER_RGB)))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, dk, clamp=True), 5.0))
    return mat


def mat_comb(name):
    """The cut edge of a honeycomb panel: small cells between two skins."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.42, Metallic=0.75)
    vo = nd.new("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", inputs={"Scale": 46.0, "Randomness": 0.12})
    nd.l.new(e2f.object_coords(nd), vo.inputs["Vector"])
    w = nd.math("LESS_THAN", vo.outputs["Distance"], 0.10)
    nd.set(bsdf, "Base Color", nd.mix(w, e2f.gray(0.045), e2f.rgba(0.62, 0.60, 0.56)))
    return mat


def mat_inner(name):
    """Bare structure inside the body: chem-filmed aluminum, a faint gold-gray, milled marks."""
    mat, nd, bsdf = e2f.material(name, Metallic=0.65)
    co = e2f.object_coords(nd)
    n = nd.noise(5.0, 6.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.mix(n, e2f.rgba(0.20, 0.19, 0.165), e2f.rgba(0.34, 0.32, 0.27)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.38, nd.math("MULTIPLY", n, 0.2)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(160.0, 3.0, 0.6, co), 0.08, 0.002))
    return mat


def mats(name, weathered=0.0):
    """K.mats plus this satellite's own slots; every material carries "amber" and "dark"."""
    M = K.mats(weathered, name, cell=0.082, foil=(0.88, 0.52, 0.16), pitch=0.50)
    M["cells"] = K.mat_cells(f"{name}_solar", cw=0.082, ch=0.082, color=(0.0055, 0.016, 0.066), gap=0.0032, weathered=weathered)
    M["list"][CELLS] = M["cells"]
    M["aging"] = [M[s] for s in ("gold", "black", "white", "silver", "cells", "back")]
    own = {
        "copper": e2f.mat_metal(f"{name}_copper", (0.86, 0.37, 0.16), rough=0.42, aniso=0.0),
        "teflon": K.mat_white(f"{name}_teflon", (0.74, 0.74, 0.72), pitch=5.0, weathered=weathered, rough=0.38),
        "comb": mat_comb(f"{name}_comb"),
        "lamp": mat_lamp(f"{name}_lamp"),
        "inner": mat_inner(f"{name}_inner"),
        "board": e2f.mat_plain(f"{name}_board", (0.012, 0.060, 0.036), rough=0.35, **{"Coat Weight": 0.6}),
        "brass": e2f.mat_metal(f"{name}_brass", (0.72, 0.52, 0.24), rough=0.24, aniso=0.0),
    }
    M.update(own)
    M["list"] = M["list"] + list(own.values())
    M["aging"] = M["aging"] + [M["teflon"]]
    for s in ("gold", "silver", "white", "metal", "mirror", "copper"):
        _grime(M[s], weathered, 0.12 if s in ("gold", "silver") else 0.35)
    M["aging"] = M["aging"] + [M[s] for s in ("metal", "mirror", "copper")]
    for m in M["list"]:
        if m is not M["lamp"]:
            _state(m)
    return M


# ----------------------------------------------------------------------------- shapes


def sweep(g, pts, r, mat, n=6):
    """A smooth wire through many close points (no balls at the bends)."""
    pts = [Vector(p) for p in pts]
    base = len(pts)
    vs, fs = [], []
    up = Vector((0, 0, 1))
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, base - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = up if abs(t.z) < 0.92 else Vector((1, 0, 0))
        x = t.cross(ref).normalized()
        y = t.cross(x)
        vs += [tuple(p + x * (r * math.cos(2 * math.pi * k / n)) + y * (r * math.sin(2 * math.pi * k / n))) for k in range(n)]
    for i in range(base - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            fs.append((a, b, b + n, a + n))
    fs += [tuple(range(n - 1, -1, -1)), tuple(range((base - 1) * n, base * n))]
    g.add(vs, fs, mat)


def arc(p0, p1, bulge, n=14):
    """A slack cable's path from p0 to p1, pushed out by the vector `bulge` in the middle."""
    p0, p1, b = Vector(p0), Vector(p1), Vector(bulge)
    return [p0.lerp(p1, i / n) + b * math.sin(math.pi * i / n) for i in range(n + 1)]


def helix_antenna(g, x, y, z, length=0.74):
    """One helix antenna hanging from the deck at height z: a cup, a tapered white core and the copper winding."""
    g.tube((x, y, z), (x, y, z - 0.018), 0.125, METAL, 28)
    g.tube((x, y, z - 0.018), (x, y, z - 0.085), 0.098, WHITE, 28, r2=0.104)
    g.tube((x, y, z - 0.085), (x, y, z - 0.095), 0.108, METAL, 28)
    z0, z1 = z - 0.095, z - 0.095 - length
    r0, r1 = 0.060, 0.036
    g.tube((x, y, z0), (x, y, z1), r0, TEFLON, 24, r2=r1)
    g.tube((x, y, z1), (x, y, z1 - 0.03), r1, TEFLON, 24, r2=r1 * 0.45)
    turns, per = 10, 18
    pts = []
    for i in range(turns * per + 1):
        f = i / (turns * per)
        t = 2 * math.pi * turns * f + x * 3
        rr = r0 + (r1 - r0) * f + 0.0065
        pts.append((x + rr * math.cos(t), y + rr * math.sin(t), z0 - 0.02 + (z1 + 0.03 - z0) * f))
    sweep(g, pts, 0.0075, COPPER, 6)


def rrect(cy, cz, w, h, r, n=7):
    """A rounded rectangle as (y, z) points, counterclockwise seen from +X."""
    out = []
    for sy, sz, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            t = math.radians(a + 90 * i / n)
            out.append((cy + sy * (w / 2 - r) + r * math.cos(t), cz + sz * (h / 2 - r) + r * math.sin(t)))
    return out


def loft(g, loops, mat, close=False):
    """Skin between loops of equal length."""
    n = len(loops[0])
    vs = [tuple(p) for lp in loops for p in lp]
    m = len(loops)
    for i in range(m if close else m - 1):
        g_mat = mat[i] if isinstance(mat, (list, tuple)) else mat
        j = (i + 1) % m
        g.add([vs[i * n + k] for k in range(n)] + [vs[j * n + k] for k in range(n)], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], g_mat)


def bolts(g, pts, axis=(1, 0, 0), r=0.013, h=0.010, mat=METAL):
    a = Vector(axis)
    for p in pts:
        g.tube(Vector(p), Vector(p) + a * h, r, mat, 6)


# ----------------------------------------------------------------------------- the atomic clock in its window

WIN = (0.02, -0.02, 1.34, 1.12)                 # the window in the +X face: center y, center z, width, height
CLOCK_AT = Vector((0.60, 0.02, 0.05))           # center of the glowing cell


def window_frame(g, x):
    """The cut through the panel: a clean lip, and the honeycomb in the thickness of the cut."""
    cy, cz, w, h = WIN
    L = lambda dw, xx, r: [(xx, y, z) for y, z in rrect(cy, cz, w + dw, h + dw, r)]  # noqa: E731
    loft(g, [L(0.13, x - 0.01, 0.15), L(0.13, x + 0.016, 0.15), L(0.012, x + 0.016, 0.10), L(0.0, x + 0.012, 0.095), L(0.0, x + 0.004, 0.095)], WHITE)
    loft(g, [L(0.0, x + 0.004, 0.095), L(0.0, x - 0.062, 0.095)], COMB)
    loft(g, [L(0.0, x - 0.062, 0.095), L(0.0, x - 0.070, 0.095), L(0.30, x - 0.070, 0.14)], METAL)


def bay(k):
    """The compartment behind the window: ribbed walls, boxes, harness."""
    g = P.Geo()
    x0, x1, y0, y1, z0, z1 = 0.06, 0.875, -0.86, 0.86, -0.80, 0.78
    g.quad((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), INNER)
    g.quad((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), INNER)
    g.quad((x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1), INNER)
    g.quad((x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0), INNER)
    g.quad((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), INNER)
    k.geo(g, "bay", smooth=False, recalc=False)
    g = P.Geo()
    xb = x0 + 0.018                              # an isogrid on the back wall
    s = 0.245
    for i in range(-1, 9):
        y = y0 + i * s
        if y0 < y < y1:
            g.beam((xb, y, z0), (xb, y, z1), 0.016, INNER, h=0.036)
        for d in (1, -1):
            a, b = Vector((xb, y, z0)), Vector((xb, y + d * (z1 - z0) * 0.577, z1))
            t0 = max(0.0, min(1.0, ((y0 if d > 0 else y1) - a.y) / (b.y - a.y)))
            t1 = max(0.0, min(1.0, ((y1 if d > 0 else y0) - a.y) / (b.y - a.y)))
            if t1 > t0 + 0.02:
                g.beam(a.lerp(b, t0), a.lerp(b, t1), 0.014, INNER, h=0.032)
    for y in (-0.62, 0.62):                      # frames on the floor and the ceiling
        g.box((0.46, y, z1 - 0.03), (0.80, 0.05, 0.05), METAL)
    k.geo(g, "bay_ribs", bevel=0.002)
    # electronics behind and beside the clock
    g = P.Geo()
    g.box((0.24, -0.52, 0.42), (0.26, 0.50, 0.36), DARK)
    g.box((0.24, 0.50, 0.44), (0.26, 0.56, 0.30), WHITE)
    g.box((0.26, 0.60, -0.28), (0.28, 0.34, 0.62), DARK)
    g.box((0.26, -0.64, -0.30), (0.28, 0.30, 0.50), INNER)
    for i in range(6):
        g.box((0.378, -0.71 + i * 0.075, 0.42), (0.016, 0.018, 0.30), DARK)       # cooling fins
        g.box((0.408, 0.60, -0.52 + i * 0.095), (0.016, 0.28, 0.020), DARK)
    for y in (0.30, 0.42, 0.54, 0.66):           # connectors with cables
        g.tube((0.37, y, 0.37), (0.415, y, 0.37), 0.030, METAL, 18)
        g.tube((0.415, y, 0.37), (0.45, y, 0.37), 0.022, BRASS, 14)
    for i, y in enumerate((0.30, 0.42, 0.54, 0.66)):
        sweep(g, arc((0.45, y, 0.37), (0.30, 0.30 + i * 0.045, -0.62), (0.13 + 0.02 * i, 0.06, 0.0)), 0.012, (AMBERF, DARK, WHITE, AMBERF)[i], 8)
    for i in range(3):
        sweep(g, arc((0.38, -0.60 + i * 0.05, 0.24), (0.36, -0.66 + i * 0.05, -0.08), (0.10, -0.02, 0)), 0.010, (DARK, AMBERF, COPPER)[i], 8)
    for i in range(5):                           # small lamps on the white box
        g.box((0.373, 0.33 + i * 0.075, 0.53), (0.008, 0.030, 0.012), LAMP)
    bolts(g, [(0.37, y, z) for y in (-0.74, -0.30) for z in (0.27, 0.57)] + [(0.37, y, z) for y in (0.25, 0.75) for z in (0.32, 0.56)])
    k.geo(g, "bay_boxes", bevel=0.004)


def mat_cell(name):
    """The vapor cell: glass filled with a warm glow. Value "clock" 0..1.5 is its brightness."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.05, **{"Base Color": e2f.rgba(0.10, 0.035, 0.010), "Coat Weight": 1.0, "Coat Roughness": 0.02})
    v = K.value(nd, "clock", 1.0)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    f = lw.outputs["Facing"]
    s = K.sep(nd, e2f.object_coords(nd))
    along = nd.math("ABSOLUTE", nd.math("DIVIDE", s["Z"], 0.19))
    hot = nd.math("SUBTRACT", 1.0, nd.math("ADD", nd.math("MULTIPLY", f, 0.95), nd.math("MULTIPLY", nd.math("POWER", along, 3.0), 0.45)), clamp=True)
    nd.set(bsdf, "Emission Color", nd.ramp(hot, [(0.0, (0.75, 0.10, 0.015)), (0.45, (1.0, 0.33, 0.07)), (1.0, (1.0, 0.66, 0.32))]))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", v, nd.math("ADD", 0.5, nd.math("MULTIPLY", nd.math("POWER", hot, 1.6), 3.8))))
    return mat


def mat_halo(name, color, value_name, gain):
    """A soft camera-only bloom on a sphere shell round a lamp (brightest over its center)."""
    mat, nd, em = K.emit_over(name)
    v = K.value(nd, value_name, 1.0)
    ge = nd.new("ShaderNodeNewGeometry")
    dt = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nd.l.new(ge.outputs["Normal"], dt.inputs[0])
    nd.l.new(ge.outputs["Incoming"], dt.inputs[1])
    front = nd.math("SUBTRACT", 1.0, ge.outputs["Backfacing"])
    nd.set(em, "Color", e2f.rgba(*color))
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("POWER", nd.math("MAXIMUM", dt.outputs["Value"], 0.0), 4.5), front), nd.math("MULTIPLY", v, gain)))
    return mat


def atomic_clock(k):
    """The physics package: two nested shields cut open, the copper cavity and coil round a glowing glass cell, a lamp
    at one end, a detector at the other. Built round local Z, then laid along Y."""
    e = k.pivot("clock", CLOCK_AT, (math.pi / 2, 0, 0))   # local x = +X, local y = +Z, local z = -Y
    a0, a1 = math.radians(98), math.radians(318)          # what is left of the shields (the opening faces the viewer)
    g = P.Geo()
    g.ring((0, 0), 0.292, 0.304, -0.47, 0.47, METAL, 64, a0, a1)
    g.ring((0, 0), 0.236, 0.246, -0.41, 0.41, BRASS, 64, a0 + 0.10, a1 - 0.10)
    for z in (-0.47, 0.455):                              # end plates, with stiffening rims
        g.ring((0, 0), 0.10, 0.304, z, z + 0.015, METAL, 64, a0, a1)
        g.ring((0, 0), 0.292, 0.318, z - 0.006, z + 0.021, METAL, 64, a0, a1)
    for z in (-0.24, 0.0, 0.24):
        g.ring((0, 0), 0.302, 0.314, z - 0.012, z + 0.012, METAL, 64, a0, a1)
    k.geo(g, "clock_shield", e, bevel=0.0015)
    g = P.Geo()
    for z in (-0.235, 0.215):                             # the cavity's end rings, and the rods that hold them
        g.ring((0, 0), 0.105, 0.190, z, z + 0.020, COPPER, 64)
        g.ring((0, 0), 0.180, 0.196, z - 0.006, z + 0.026, BRASS, 64)
        for i in range(8):
            t = 2 * math.pi * (i + 0.5) / 8
            g.tube((0.150 * math.cos(t), 0.150 * math.sin(t), z - 0.008), (0.150 * math.cos(t), 0.150 * math.sin(t), z + 0.028), 0.010, METAL, 6)
    for t in (100, 172, 244, 316):
        t = math.radians(t)
        g.tube((0.172 * math.cos(t), 0.172 * math.sin(t), -0.22), (0.172 * math.cos(t), 0.172 * math.sin(t), 0.22), 0.009, METAL, 12)
    coil = []                                             # the open coil round the cell
    turns, per = 9, 40
    for i in range(turns * per + 1):
        f = i / (turns * per)
        t = 2 * math.pi * turns * f
        coil.append((0.146 * math.cos(t), 0.146 * math.sin(t), -0.205 + 0.41 * f))
    sweep(g, coil, 0.0052, COPPER, 8)
    # the lamp housing (one end), the detector (the other)
    g.tube((0, 0, -0.44), (0, 0, -0.36), 0.105, DARK, 40)
    g.tube((0, 0, -0.36), (0, 0, -0.34), 0.085, BRASS, 40)
    g.tube((0, 0, 0.30), (0, 0, 0.42), 0.090, DARK, 40)
    g.tube((0, 0, 0.285), (0, 0, 0.30), 0.070, BRASS, 40)
    g.tube((0, 0, 0.42), (0, 0, 0.52), 0.028, BRASS, 18)
    g.tube((0, 0, -0.52), (0, 0, -0.44), 0.028, BRASS, 18)
    k.geo(g, "clock_works", e, bevel=0.001)
    cell_mat, lamp_mat = mat_cell(f"{k.name}_cell"), mat_cell(f"{k.name}_rf_lamp")
    prof = [(0.0, -0.200), (0.070, -0.198), (0.094, -0.184), (0.100, -0.165), (0.100, 0.165), (0.094, 0.184), (0.070, 0.198), (0.0, 0.200)]
    o = _spin(f"{k.name}_cell", prof, 48, k.col, [cell_mat])
    k.own(o, e)
    o2 = _spin(f"{k.name}_rf_lamp", [(0.0, -0.045), (0.022, -0.040), (0.036, -0.022), (0.040, 0.0), (0.036, 0.022), (0.022, 0.040), (0.0, 0.045)], 32, k.col, [lamp_mat])
    k.own(o2, e, loc=(0, 0, -0.290))
    halo = mat_halo(f"{k.name}_halo", (1.0, 0.42, 0.12), "clock", 0.34)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.42)
    h = _take(bpy.context.object, f"{k.name}_halo", k.col, halo)
    h.scale = (0.80, 0.80, 1.05)
    k.own(h, e)
    K.glow_only(h)
    # the cradle: a machined base plate, saddles, feet, cables
    g = P.Geo()
    cx, cy, cz = CLOCK_AT
    g.box((cx, cy, cz - 0.405), (0.52, 1.10, 0.035), METAL)
    for y in (-0.33, 0.33):
        g.box((cx, cy + y, cz - 0.345), (0.40, 0.055, 0.10), INNER)
        for s in (-1, 1):
            g.beam((cx + s * 0.20, cy + y, cz - 0.39), (cx + s * 0.245, cy + y, cz - 0.17), 0.055, INNER, h=0.03)
    bolts(g, [(cx + sx * 0.225, cy + y, cz - 0.388) for sx in (-1, 1) for y in (-0.50, -0.25, 0.0, 0.25, 0.50)], (0, 0, 1), 0.016, 0.014)
    for y in (-0.45, 0.45):
        for s in (-1, 1):
            g.tube((cx + s * 0.20, cy + y, cz - 0.42), (cx + s * 0.20, cy + y, -0.80), 0.026, METAL, 16)
    g.box((cx + 0.02, cy + 0.02, -0.665), (0.30, 0.62, 0.012), BOARD)           # its circuit board, under the plate
    for i, (dx, dy, sx, sy, m) in enumerate(((0.06, -0.20, 0.09, 0.09, DARK), (0.05, -0.05, 0.12, 0.07, METAL), (0.07, 0.10, 0.06, 0.10, DARK), (0.08, 0.23, 0.05, 0.05, BRASS), (-0.05, 0.02, 0.05, 0.20, DARK))):
        g.box((cx + dx, cy + 0.02 + dy, -0.645), (sx, sy, 0.030), m)
    for i in range(7):
        g.tube((cx + 0.145, cy - 0.24 + i * 0.022, -0.66), (cx + 0.145, cy - 0.24 + i * 0.022, -0.635), 0.007, COPPER, 8)
    sweep(g, arc((cx, cy - 0.52, cz), (cx - 0.12, cy - 0.60, cz - 0.62), (0.05, -0.12, 0.04)), 0.013, AMBERF, 10)
    sweep(g, arc((cx, cy + 0.52, cz), (cx - 0.10, cy + 0.46, cz - 0.60), (0.06, 0.12, 0.05)), 0.013, DARK, 10)
    k.geo(g, "clock_cradle", bevel=0.003)
    li = bpy.data.lights.new(f"{k.name}_clock_light", "POINT")
    li.energy, li.color, li.shadow_soft_size = CLOCK_WATTS, (1.0, 0.50, 0.19), 0.07
    lo = e2f.link(bpy.data.objects.new(f"{k.name}_clock_light", li), k.col)
    k.own(lo, loc=CLOCK_AT + Vector((0.20, 0.0, 0.02)))
    lo.visible_camera = False
    k.objects.remove(lo)
    return {"pivot": e, "mats": [cell_mat, lamp_mat, halo], "light": lo}


CLOCK_WATTS = 5.0


def _spin(name, prof, n, col, mats):
    """A lathe round Z: profile of (r, z)."""
    g = P.Geo()
    for i in range(len(prof) - 1):
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        ring = lambda r, z: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]  # noqa: E731
        if r0 < 1e-6:
            g.add([(0, 0, z0)] + ring(r1, z1), [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)])
        elif r1 < 1e-6:
            g.add([(0, 0, z1)] + ring(r0, z0), [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)])
        else:
            g.add(ring(r0, z0) + ring(r1, z1), [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)])
    import bmesh
    o = g.finish(name, col, mats, smooth=True, recalc=False)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def _take(o, name, col, mat):
    o.name = name
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.data.materials.append(mat)
    return o


def plate(name, outline, thick, col, mat, bevel=0.004):
    """A flat plate from an outline of (y, z) points, facing +X, centered on x = 0."""
    return e2f.prism(name, outline, -thick / 2, thick / 2, col, mat, bevel)


def letters(name, body, size, loc, col, mat, parent):
    """Flat print facing +X."""
    t = e2f.text(name, body, size, loc, 90, col, mat, extrude=0.0008)
    t.data.bevel_depth = 0
    t.data.align_y = "CENTER"
    t.parent = parent
    return t


# ----------------------------------------------------------------------------- flag, tag, pin, dial


def flag(k):
    """The red UNHEALTHY flag on its hinge at the roof's front edge. Folded it lies on the roof (and is hidden)."""
    g = P.Geo()
    at = Vector((0.90, -0.02, 1.055))
    g.box((at.x, at.y, at.z - 0.045), (0.10, 0.26, 0.05), METAL)
    for s in (-1, 1):
        g.box((at.x, at.y + s * 0.075, at.z), (0.07, 0.025, 0.09), METAL)
    g.tube((at.x, at.y - 0.11, at.z), (at.x, at.y + 0.11, at.z), 0.016, BRASS, 16)
    k.geo(g, "flag_hinge", bevel=0.003)
    e = k.pivot("flag", at, (0, -math.pi / 2, 0))
    red = e2f.mat_plain(f"{k.name}_flag_red", (0.42, 0.006, 0.005), rough=0.45, **{"Coat Weight": 0.25, "Coat Roughness": 0.2})
    n = e2f.Nodes(red.node_tree)
    b = next(x for x in n.n if x.type == "BSDF_PRINCIPLED")
    n.set(b, "Emission Color", e2f.rgba(1.0, 0.03, 0.015))
    n.set(b, "Emission Strength", 0.03)
    white = e2f.mat_plain(f"{k.name}_flag_white", (0.86, 0.86, 0.84), rough=0.5, emission=0.12)
    p = plate(f"{k.name}_flag_plate", rrect(0.50, 0.92, 1.16, 0.44, 0.035), 0.022, k.col, red)
    p.parent = e
    g = P.Geo()
    g.tube((0, -0.05, -0.02), (0, -0.05, 1.18), 0.022, METAL, 16)
    g.ball((0, -0.05, 1.19), 0.034, METAL, 16)
    g.tube((0, -0.05, 0.0), (0, 0.05, 0.0), 0.030, METAL, 16)
    m = k.geo(g, "flag_mast", e)
    t = letters(f"{k.name}_flag_word", "UNHEALTHY", 0.180, (0.0125, 0.51, 0.92), k.col, white, e)
    for o in (p, m, t):
        o.hide_render = o.hide_viewport = True
    return {"pivot": e, "parts": [p, m, t]}


def tag(k, word="RETIRED"):
    """A manila paper tag on a loop of string, hung from an eye on the front face; it floats a little off the foil."""
    hold = k.pivot("tag_holder")
    at = Vector((1.075, -0.60, 0.62))
    e = k.pivot("tag", at, (0, 0, 0), hold)
    paper, nd, bsdf = e2f.material(f"{k.name}_paper", Roughness=0.85, **{"Specular IOR Level": 0.2})
    co = e2f.object_coords(nd)
    fib = nd.noise(60.0, 6.0, 0.7, co)
    st = nd.noise(4.0, 5.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("ADD", nd.math("MULTIPLY", fib, 0.3), nd.math("MULTIPLY", st, 0.35)), e2f.rgba(0.70, 0.52, 0.29), e2f.rgba(0.50, 0.34, 0.16)))
    nd.set(bsdf, "Normal", nd.bump(fib, 0.12, 0.003))
    ink = e2f.mat_plain(f"{k.name}_ink", (0.36, 0.018, 0.014), rough=0.7)
    string = e2f.mat_plain(f"{k.name}_string", (0.62, 0.55, 0.42), rough=0.95)
    W, H, c = 1.12, 0.42, 0.11                    # the tag runs to +Y from its hole at local (0.16, -0.14)
    y0, z0 = 0.06, -0.14
    out = [(y0, z0 - H / 2 + c), (y0 + c, z0 - H / 2), (y0 + W, z0 - H / 2), (y0 + W, z0 + H / 2), (y0 + c, z0 + H / 2), (y0, z0 + H / 2 - c)]
    body = plate(f"{k.name}_tag", out, 0.006, k.col, paper, 0.001)
    body.parent = e
    g = P.Geo()
    ring = [(0.0, y0 + 0.10 + 0.036 * math.cos(t), z0 + 0.036 * math.sin(t)) for t in (2 * math.pi * i / 24 for i in range(25))]
    sweep(g, [(0.004, y, z) for _, y, z in ring], 0.010, 0, 8)
    eye = g.finish(f"{k.name}_eyelet", k.col, [k.M["brass"]], smooth=True)
    eye.parent = e
    g = P.Geo()
    h = Vector((0, y0 + 0.10, z0))
    sweep(g, arc((-0.10, 0, 0.02), h + Vector((0.012, 0, 0)), (0.05, -0.035, 0.0), 12), 0.0065, 0, 8)
    sweep(g, arc((-0.10, 0, 0.02), h + Vector((-0.012, 0, 0)), (0.02, 0.03, 0.01), 12), 0.0065, 0, 8)
    s = g.finish(f"{k.name}_string", k.col, [string], smooth=True)
    s.parent = e
    w = letters(f"{k.name}_tag_word", word, 0.215, (0.0042, y0 + 0.62, z0), k.col, ink, e)
    border = P.Geo()
    for dz in (-0.165, 0.165):
        border.box((0.0036, y0 + 0.62, z0 + dz), (0.0008, 0.90, 0.010))
    b = border.finish(f"{k.name}_tag_lines", k.col, [ink])
    b.parent = e
    parts = [body, eye, s, w, b]
    g = P.Geo()
    g.box((at.x - 0.10, at.y, at.z + 0.02), (0.05, 0.05, 0.05), METAL)
    k.geo(g, "tag_eye", bevel=0.004)
    return {"holder": hold, "pivot": e, "parts": parts}


def pin(k):
    """A red map pin, 0.95 m tall, its tip at the pivot's origin."""
    e = k.pivot("pin", (0, 0, -1.2))
    red = e2f.mat_plain(f"{k.name}_pin_red", (0.60, 0.022, 0.016), rough=0.22, **{"Coat Weight": 1.0, "Coat Roughness": 0.05})
    white = e2f.mat_plain(f"{k.name}_pin_white", (0.80, 0.80, 0.78), rough=0.35, **{"Coat Weight": 0.6})
    R, c = 0.30, 0.65
    t = math.asin(R / c)                          # a sphere with its tangent cone down to the tip
    prof = [(0.0, 0.0), (0.012, 0.012 / math.tan(t))]
    a0 = -math.pi / 2 + (math.pi / 2 - t)
    for i in range(25):
        a = a0 + (math.pi / 2 - a0) * i / 24
        prof.append((max(0.0, R * math.cos(a)), c + R * math.sin(a)))
    prof[-1] = (0.0, c + R)
    o = _spin(f"{k.name}_pin_body", prof, 64, k.col, [red])
    o.scale = (0.62, 1, 1)
    o.parent = e
    d = e2f.lathe(f"{k.name}_pin_dot", [(0.155, 0.0), (0.155, 0.13), (0.186, 0.124), (0.186, 0.0)], 48, k.col, [white], bevel=0.004)
    d.location = (0, 0, c)
    d.parent = e
    return {"pivot": e, "parts": [o, d]}


def dial(k):
    """A clock face 1.1 m across, facing +X: enamel, steel rim, black hands, an amber second hand."""
    e = k.pivot("dial", (0, 0, -1.2))
    R = 0.55
    face = e2f.mat_plain(f"{k.name}_dial_face", (0.78, 0.775, 0.75), rough=0.32, **{"Coat Weight": 0.8, "Coat Roughness": 0.06})
    rim = e2f.mat_metal(f"{k.name}_dial_rim", (0.62, 0.62, 0.63), rough=0.20, aniso=0.0)
    ink = e2f.mat_plain(f"{k.name}_dial_ink", (0.012, 0.013, 0.016), rough=0.35)
    amb = e2f.mat_plain(f"{k.name}_dial_second", (0.80, 0.26, 0.02), rough=0.35, emission=0.25)
    parts = [e2f.lathe(f"{k.name}_dial_case", [(-0.07, 0), (-0.07, R * 0.97), (-0.04, R * 1.05), (0.045, R * 1.05), (0.055, R * 1.03), (0.045, R * 0.975), (0.012, R * 0.965), (0.0, R * 0.96), (0.0, 0)], 96, k.col, [rim, face],
                       edge_mats=[0, 0, 0, 0, 0, 0, 0, 1, 0], bevel=0.0)]
    g = P.Geo()
    for i in range(60):
        t = 2 * math.pi * i / 60
        a, w = (0.80, 0.020) if i % 5 == 0 else (0.88, 0.006)
        if i % 15 == 0:
            a, w = 0.74, 0.030
        u = Vector((0, math.sin(t), math.cos(t)))
        x = Vector((0.003, 0, 0))
        s = Vector((0, math.cos(t), -math.sin(t))) * w / 2
        p, q = u * R * a + x, u * R * 0.925 + x
        g.add([tuple(p - s), tuple(p + s), tuple(q + s), tuple(q - s)], [(0, 1, 2, 3)])
    parts.append(g.finish(f"{k.name}_dial_ticks", k.col, [ink]))
    hands = {}
    for nm, ln, w0, w1, x, m, back in (("hour", 0.30, 0.036, 0.024, 0.016, ink, 0.08), ("minute", 0.45, 0.026, 0.015, 0.026, ink, 0.09), ("second", 0.47, 0.008, 0.006, 0.036, amb, 0.13)):
        h = k.pivot(f"dial_{nm}", (x, 0, 0), (0, 0, 0), e)
        o = plate(f"{k.name}_dial_{nm}_hand", [(-w0 / 2, -back), (w0 / 2, -back), (w1 / 2, ln), (-w1 / 2, ln)], 0.007, k.col, m, 0.0015)
        o.parent = h
        hands[nm] = h
        parts.append(o)
    c = e2f.lathe(f"{k.name}_dial_cap", [(0.0, 0.0), (0.0, 0.032), (0.046, 0.032), (0.050, 0.026), (0.050, 0.0)], 32, k.col, [rim])
    parts.append(c)
    for o in (parts[0], parts[1], c):
        o.parent = e
    return {"pivot": e, "parts": parts, "hands": hands}
