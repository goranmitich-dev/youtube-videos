"""Solar Superstorm (video 16), set TOWN part 3, the substation yard: its parts (see yard.py for the set and its API).

Everything here is generic: no badges, no lettering, no people; cab windows are dark glass. Meters. Vehicles point
along their own +X; a vehicle is {"root": empty, "axles": [(empty, wheel radius)], ...}.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("lib", "newglenn"):
    _d = os.path.abspath(os.path.join(HERE, "..", _p))
    if _d not in sys.path:
        sys.path.append(_d)
import e2f  # noqa: E402
import pad as P  # noqa: E402

gray, rgba = e2f.gray, e2f.rgba
AIR = (0.62, 0.70, 0.80)          # the color distance fades to
AIR_K = 0.55                      # its strength in the sky's units


def smooth(nd, x, a, b):
    t = nd.math("DIVIDE", nd.math("SUBTRACT", x, a), b - a, clamp=True)
    return nd.math("MULTIPLY", nd.math("MULTIPLY", t, t), nd.math("SUBTRACT", 3.0, nd.math("MULTIPLY", t, 2.0)))


def cam_dist(nd):
    return nd.new("ShaderNodeCameraData").outputs["View Distance"]


def add_air(mat, reach=5200.0):
    """Distance haze painted into the material (no volume to render): fades to the horizon color, for the camera only."""
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    k = nd.math("SUBTRACT", 1.0, nd.math("EXPONENT", nd.math("DIVIDE", cam_dist(nd), -reach)))
    k = nd.math("MULTIPLY", k, nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"])
    em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*AIR), "Strength": AIR_K})
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(k, mx.inputs[0])
    nd.l.new(src, mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat


# ----------------------------------------------------------------------------- mesh helpers


def rev(g, base, axis, prof, n=12, mat=0, caps=True):
    """Revolve a profile [(distance along the axis, radius)] into Geo g."""
    base, z = Vector(base), Vector(axis).normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
    x = z.cross(up).normalized()
    y = z.cross(x).normalized()
    ring = [x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n) for k in range(n)]
    vs = [tuple(base + z * d + u * max(r, 1e-4)) for d, r in prof for u in ring]
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
    if caps:
        fs += [tuple(range(n - 1, -1, -1)), tuple(range((len(prof) - 1) * n, len(prof) * n))]
    g.add(vs, fs, mat)


def loft(g, secs, mat=0, k=4):
    """Skin over rounded rectangles: sections (x, z low, z high, half width low, half width high, corner radius)."""
    n = 4 * (k + 1)
    vs = []
    for x, z0, z1, w0, w1, r in secs:
        r = min(r, (z1 - z0) * 0.49, w1 * 0.9)
        for cx, cz, a0 in ((w1 - r, z1 - r, 0), (-(w1 - r), z1 - r, 90), (-(w0 - r), z0 + r, 180), (w0 - r, z0 + r, 270)):
            for i in range(k + 1):
                a = math.radians(a0 + 90 * i / k)
                vs.append((x, cx + r * math.cos(a), cz + r * math.sin(a)))
    fs = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(len(secs) - 1) for j in range(n)]
    fs += [tuple(range(n)), tuple(range((len(secs) - 1) * n, len(secs) * n))]
    g.add(vs, fs, mat)


def slab(g, pts, d, mat):
    """A thin plate: the polygon pts pushed out along d (a vector)."""
    n = len(pts)
    a = [tuple(Vector(p)) for p in pts]
    b = [tuple(Vector(p) + Vector(d)) for p in pts]
    g.add(a + b, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat)


def string(g, a, b, mat, metal, r=0.135, pitch=0.155):
    """A string of cap-and-pin insulator discs from a to b."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    n = max(2, int((L - 0.3) / pitch))
    d = (b - a).normalized()
    m0 = (L - n * pitch) / 2
    g.tube(a, a + d * m0, 0.022, metal, 6)
    g.tube(b - d * m0, b, 0.022, metal, 6)
    prof = []
    for i in range(n):
        z = m0 + i * pitch
        prof += [(z, 0.045), (z + 0.055, 0.055), (z + 0.075, r * 0.8), (z + 0.10, r), (z + 0.112, r * 0.95), (z + 0.10, 0.05), (z + 0.15, 0.04)]
    rev(g, a, d, prof, 14, mat)


def post(g, base, h, r, mat, metal, axis=(0, 0, 1), pitch=0.075, n=14, taper=1.0):
    """A shed-type porcelain column with metal end fittings; returns its tip."""
    base, ax = Vector(base), Vector(axis).normalized()
    rev(g, base, ax, [(0, r * 1.25), (0.04, r * 1.25), (0.05, r * 0.95), (0.12, r * 0.95)], n, metal)
    rev(g, base + ax * (h - 0.12), ax, [(0, r * 0.95 * taper), (0.08, r * 0.95 * taper), (0.09, r * 1.2 * taper), (0.12, r * 1.2 * taper)], n, metal)
    prof = []
    c = max(2, int((h - 0.2) / pitch))
    p = (h - 0.2) / c
    for i in range(c):
        k = 1 + (taper - 1) * i / c
        z = 0.10 + i * p
        big = 1.0 if i % 2 == 0 else 0.86
        prof += [(z, r * 0.62 * k), (z + p * 0.30, r * big * k), (z + p * 0.44, r * big * k), (z + p * 0.60, r * 0.64 * k)]
    rev(g, base, ax, prof, n, mat)
    return base + ax * h


def lat_mast(g, x, y, z0, z1, w0, w1, step, b, mat=0):
    """A square lattice mast (legs, rings, zigzag braces) added to a Geo."""
    n = max(1, int(round((z1 - z0) / step)))
    lv = []
    for i in range(n + 1):
        t = i / n
        h = (w0 + (w1 - w0) * t) / 2
        lv.append([Vector((x + sx * h, y + sy * h, z0 + (z1 - z0) * t)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for i in range(4):
        g.beam(lv[0][i], lv[-1][i], b, mat)
    for a, c in zip(lv, lv[1:]):
        for i in range(4):
            j = (i + 1) % 4
            g.beam(c[i], c[j], b * 0.6, mat)
            g.beam(a[i], c[j], b * 0.55, mat)
            g.beam(a[j], c[i], b * 0.55, mat)


def lat_beam(g, a, b, w, h, step, t, mat=0):
    """A level lattice girder from a to b (centers), w wide and h deep."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    s = Vector((-d.y, d.x, 0)) * (w / 2)
    u = Vector((0, 0, h / 2))
    n = max(1, int(round((b - a).length / step)))
    cs = [-s - u, s - u, s + u, -s + u]
    for c in cs:
        g.beam(a + c, b + c, t, mat)
    for i in range(n):
        p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n)
        for k in range(4):
            j = (k + 1) % 4
            if i % 2:
                g.beam(p + cs[k], q + cs[j], t * 0.55, mat)
            else:
                g.beam(p + cs[j], q + cs[k], t * 0.55, mat)
            g.beam(q + cs[k], q + cs[j], t * 0.55, mat)


# ----------------------------------------------------------------------------- materials


def mat_galv(name="galv", tone=0.40, far=False):
    """Hot-dip galvanized steel gone dull: spangle, gray blotches, a little rust at the joints."""
    mat, nd, bsdf = e2f.material(name, Metallic=0.55)
    co = e2f.object_coords(nd)
    a, b = nd.noise(0.9, 5.0, 0.6, co), nd.noise(14.0, 3.0, 0.6, co)
    c = nd.mix(a, rgba(tone * 0.62, tone * 0.64, tone * 0.66), rgba(tone * 1.15, tone * 1.16, tone * 1.17))
    c = nd.mix(nd.math("MULTIPLY", b, 0.3), c, gray(tone * 0.55))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, nd.noise(1.7, 6.0, 0.72, co), 0.66, 0.76), 0.55), c, rgba(0.16, 0.08, 0.04))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.42, nd.math("MULTIPLY", a, 0.25)))
    return add_air(mat) if far else mat


def mat_porcelain(name, color):
    mat, nd, bsdf = e2f.material(name, Roughness=0.16, **{"Coat Weight": 0.5, "Coat Roughness": 0.08})
    n = nd.noise(1.3, 5.0, 0.6, e2f.object_coords(nd))
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", n, 0.55), rgba(*color), rgba(color[0] * 0.5 + 0.05, color[1] * 0.5 + 0.05, color[2] * 0.5 + 0.045)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.10, nd.math("MULTIPLY", n, 0.25)))
    return mat


def mat_gravel(name="gravel", stains=(), tracks=()):
    """Crushed stone: every stone its own gray, fine dirt between, faint wheel ruts and oil stains.
    stains = [(x, y, radius)], tracks = [(x0, y0, x1, y1)] (axis-aligned lanes)."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    vo = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 21.0, "Randomness": 1.0})
    nd.l.new(co, vo.inputs["Vector"])
    cell = P._sep(nd, vo.outputs["Color"])
    v2 = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 47.0})
    nd.l.new(co, v2.inputs["Vector"])
    big, mid = nd.noise(0.10, 6.0, 0.62, co), nd.noise(0.9, 6.0, 0.65, co)
    c = nd.ramp(cell["X"], [(0.0, rgba(0.15, 0.145, 0.135)), (0.35, rgba(0.27, 0.262, 0.245)), (0.7, rgba(0.37, 0.355, 0.33)), (1.0, rgba(0.54, 0.52, 0.48))])
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, vo.outputs["Distance"], 0.42, 0.72), 0.85), c, rgba(0.075, 0.068, 0.058))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, big, 0.42, 0.70), 0.45), c, rgba(0.25, 0.22, 0.175))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, mid, 0.50, 0.75), 0.35), c, rgba(0.15, 0.14, 0.122))
    # thin weeds
    weed = nd.math("MULTIPLY", smooth(nd, nd.noise(0.33, 5.0, 0.7, co), 0.63, 0.72), smooth(nd, nd.noise(9.0, 3.0, 0.7, co), 0.50, 0.62))
    c = nd.mix(nd.math("MULTIPLY", weed, 0.7), c, rgba(0.07, 0.085, 0.03))
    wob = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(0.25, 4.0, 0.6, co), 0.5), 1.3)
    for x0, y0, x1, y1 in tracks:
        along_y = abs(y1 - y0) > abs(x1 - x0)
        ctr, u = ((x0 + x1) / 2, s["X"]) if along_y else ((y0 + y1) / 2, s["Y"])
        lo, hi, v = (min(y0, y1), max(y0, y1), s["Y"]) if along_y else (min(x0, x1), max(x0, x1), s["X"])
        off = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("ABSOLUTE", nd.math("ADD", nd.math("SUBTRACT", u, ctr), wob)), 0.95))
        rut = nd.math("SUBTRACT", 1.0, smooth(nd, off, 0.16, 0.60))
        rut = nd.math("MULTIPLY", rut, nd.math("MULTIPLY", smooth(nd, v, lo, lo + 4.0), nd.math("SUBTRACT", 1.0, smooth(nd, v, hi - 4.0, hi))))
        c = nd.mix(nd.math("MULTIPLY", rut, 0.55), c, rgba(0.20, 0.178, 0.145))
    wet = 0.0
    for x, y, r in stains:
        d = nd.math("SQRT", nd.math("ADD", nd.math("POWER", nd.math("SUBTRACT", s["X"], x), 2.0), nd.math("POWER", nd.math("SUBTRACT", s["Y"], y), 2.0)))
        d = nd.math("ADD", d, nd.math("MULTIPLY", nd.math("SUBTRACT", mid, 0.5), r * 1.6))
        k = nd.math("SUBTRACT", 1.0, smooth(nd, d, r * 0.45, r))
        wet = k if wet == 0.0 else nd.math("MAXIMUM", wet, k)
    rough = 0.9
    if stains:
        c = nd.mix(nd.math("MULTIPLY", wet, 0.85), c, rgba(0.022, 0.018, 0.013))
        rough = nd.mixf(wet, 0.9, 0.42)
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", rough)
    h = nd.math("SUBTRACT", nd.math("MULTIPLY", mid, 0.6), nd.math("ADD", nd.math("MULTIPLY", vo.outputs["Distance"], 1.3), nd.math("MULTIPLY", v2.outputs["Distance"], 0.5)))
    near = nd.math("SUBTRACT", 1.0, smooth(nd, cam_dist(nd), 18.0, 70.0))
    b = nd.new("ShaderNodeBump", inputs={"Distance": 0.022})
    nd.l.new(nd.math("ADD", 0.15, nd.math("MULTIPLY", near, 0.6)), b.inputs["Strength"])
    nd.l.new(h, b.inputs["Height"])
    nd.set(bsdf, "Normal", b.outputs["Normal"])
    return mat


def mat_conc(name="yard_concrete", tone=0.30, stains=()):
    """Weathered cast concrete: pores, water streaks down the sides, dark oil spots on top."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    a, b, f = nd.noise(0.5, 6.0, 0.62, co), nd.noise(5.0, 5.0, 0.7, co), nd.noise(60.0, 3.0, 0.7, co)
    c = nd.mix(a, rgba(tone * 0.70, tone * 0.68, tone * 0.63), rgba(tone * 1.2, tone * 1.18, tone * 1.12))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, b, 0.5, 0.75), 0.4), c, gray(tone * 0.42))
    run = smooth(nd, nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (3.2, 3.2, 0.25))), 0.50, 0.72)
    c = nd.mix(nd.math("MULTIPLY", run, 0.35), c, gray(tone * 0.35))
    rough = 0.82
    if stains:
        wet = 0.0
        for x, y, r in stains:
            d = nd.math("SQRT", nd.math("ADD", nd.math("POWER", nd.math("SUBTRACT", s["X"], x), 2.0), nd.math("POWER", nd.math("SUBTRACT", s["Y"], y), 2.0)))
            d = nd.math("ADD", d, nd.math("MULTIPLY", nd.math("SUBTRACT", a, 0.5), r * 2.4))
            k = nd.math("SUBTRACT", 1.0, smooth(nd, d, r * 0.4, r))
            wet = k if wet == 0.0 else nd.math("MAXIMUM", wet, k)
        c = nd.mix(nd.math("MULTIPLY", wet, 0.82), c, rgba(0.030, 0.024, 0.017))
        rough = nd.mixf(wet, 0.82, 0.35)
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", rough)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", f, b), strength=0.25, distance=0.006))
    return mat


def mat_road(yc, half, name="yard_road"):
    """Two-lane country asphalt along X, centered on y = yc: worn double yellow line, white edges, patches, cracks."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    y = nd.math("SUBTRACT", s["Y"], yc)
    ay = nd.math("ABSOLUTE", y)
    big, fine = nd.noise(0.12, 6.0, 0.6, co), nd.noise(26.0, 4.0, 0.75, co)
    c = nd.mix(big, gray(0.050), rgba(0.105, 0.103, 0.098))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.48, 0.75), 0.4), c, gray(0.19))
    path = nd.math("SUBTRACT", 1.0, smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("ABSOLUTE", nd.math("SUBTRACT", ay, half * 0.5)), 0.95)), 0.15, 0.55))
    c = nd.mix(nd.math("MULTIPLY", path, 0.35), c, gray(0.045))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, nd.noise(0.14, 1.0, 0.3, co), 0.60, 0.606), 0.55), c, gray(0.030))
    vo = nd.new("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", inputs={"Scale": 0.30})
    wob = nd.new("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nd.l.new(nd.noise(0.9, 5.0, 0.6, co, out="Color"), wob.inputs[0])
    wob.inputs[1].default_value = (1.6, 1.6, 1.6)
    nd.l.new(co, wob.inputs[2])
    nd.l.new(wob.outputs[0], vo.inputs["Vector"])
    crack = nd.math("MULTIPLY", nd.math("LESS_THAN", vo.outputs["Distance"], 0.006), smooth(nd, nd.noise(0.13, 3.0, 0.5, co), 0.44, 0.54))
    c = nd.mix(crack, c, gray(0.012))
    worn = smooth(nd, nd.noise(3.0, 6.0, 0.7, co), 0.30, 0.50)
    yel = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", ay, 0.13)), 0.055)
    whi = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", ay, half - 0.35)), 0.06)
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", yel, worn), 0.85), c, rgba(0.50, 0.30, 0.035))
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", whi, worn), 0.8), c, gray(0.50))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, nd.math("ADD", ay, nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(0.8, 5.0, 0.7, co), 0.5), 0.9)), half - 0.25, half), 0.85), c, rgba(0.17, 0.15, 0.12))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.68, nd.math("MULTIPLY", fine, 0.22)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("SUBTRACT", fine, crack), strength=0.35, distance=0.012))
    return add_air(mat)


def mat_fields(name="fields", near=95.0):
    """Farm country: rectangular fields of pasture, stubble, dry grass and turned soil with crop rows; round the yard
    (within `near` meters) plain rough grass."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.95)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    ca, sa = math.cos(0.16), math.sin(0.16)
    u = nd.math("ADD", nd.math("MULTIPLY", s["X"], ca), nd.math("MULTIPLY", s["Y"], sa))
    v = nd.math("SUBTRACT", nd.math("MULTIPLY", s["Y"], ca), nd.math("MULTIPLY", s["X"], sa))
    row = nd.math("FLOOR", nd.math("DIVIDE", v, 175.0))
    uu = nd.math("ADD", nd.math("DIVIDE", u, 290.0), nd.math("MULTIPLY", nd.math("FRACT", nd.math("MULTIPLY", row, 0.618)), 1.0))
    cell = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("FLOOR", uu), cell.inputs["X"])
    nd.l.new(row, cell.inputs["Y"])
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    nd.l.new(cell.outputs[0], wn.inputs["Vector"])
    w = wn.outputs["Value"]
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    stops = [(0.0, (0.085, 0.115, 0.040)), (0.24, (0.27, 0.215, 0.105)), (0.42, (0.115, 0.135, 0.050)), (0.60, (0.20, 0.175, 0.080)), (0.74, (0.115, 0.080, 0.050)), (0.84, (0.055, 0.095, 0.032))]
    els = ramp.color_ramp.elements
    while len(els) < len(stops):
        els.new(0.5)
    for el, (p, c) in zip(els, stops):
        el.position, el.color = p, (*c, 1)
    nd.l.new(w, ramp.inputs["Fac"])
    a, b, f = nd.noise(0.012, 6.0, 0.62, co), nd.noise(0.16, 6.0, 0.68, co), nd.noise(2.6, 6.0, 0.75, co)
    c = ramp.outputs["Color"]
    dist = cam_dist(nd)
    rows = nd.math("MULTIPLY", nd.math("ADD", 0.5, nd.math("MULTIPLY", nd.math("SINE", nd.math("MULTIPLY", u, 2.1)), 0.5)), nd.math("SUBTRACT", 1.0, smooth(nd, dist, 150.0, 420.0)))
    c = nd.mix(nd.math("MULTIPLY", rows, 0.35), c, rgba(0.075, 0.066, 0.036))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, a, 0.40, 0.68), 0.40), c, rgba(0.20, 0.175, 0.085))
    c = nd.mix(nd.math("MULTIPLY", b, 0.35), c, rgba(0.045, 0.055, 0.022))
    grass = nd.mix(smooth(nd, b, 0.34, 0.66), rgba(0.070, 0.092, 0.030), rgba(0.205, 0.175, 0.082))
    grass = nd.mix(nd.math("MULTIPLY", smooth(nd, f, 0.45, 0.70), 0.6), grass, rgba(0.030, 0.040, 0.014))
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", s["X"], 2.0), nd.math("POWER", nd.math("SUBTRACT", s["Y"], 0.0), 2.0)))
    c = nd.mix(smooth(nd, nd.math("ADD", r, nd.math("MULTIPLY", nd.math("SUBTRACT", b, 0.5), 16.0)), near, near + 6.0), grass, c)
    # woods on the far hills
    wood = nd.math("MULTIPLY", smooth(nd, s["Z"], 14.0, 34.0), smooth(nd, nd.noise(0.0042, 5.0, 0.6, co), 0.44, 0.50))
    c = nd.mix(nd.math("MULTIPLY", wood, 0.9), c, nd.mix(nd.noise(0.07, 4.0, 0.7, co), rgba(0.014, 0.024, 0.010), rgba(0.050, 0.064, 0.024)))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", f, b), strength=0.7, distance=0.14))
    return add_air(mat)


def mat_mesh(name="yard_chain_link"):
    """Chain link: real wires close up, an even gray veil where they are too fine for the picture (no shimmer)."""
    mat, nd, bsdf = e2f.material(name, Metallic=0.5, Roughness=0.45, **{"Base Color": gray(0.30)})
    s = P._sep(nd, e2f.object_coords(nd))
    u = nd.math("ADD", s["X"], s["Y"])

    def wires(op):
        fr = nd.math("FRACT", nd.math("MULTIPLY", nd.math(op, u, s["Z"]), 11.0))
        return nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", fr, 0.5)), 0.040)

    near = nd.math("MAXIMUM", wires("ADD"), wires("SUBTRACT"))
    nd.set(bsdf, "Alpha", nd.mixf(smooth(nd, cam_dist(nd), 9.0, 24.0), near, 0.15))
    return mat


def mat_vehicle(name, color, dirt=0.8, rough=0.32, coat=0.7):
    """Automotive paint with road dust low down."""
    mat, nd, bsdf = e2f.material(name, Roughness=rough, **{"Coat Weight": coat, "Coat Roughness": 0.08})
    co = e2f.object_coords(nd)
    z = P._sep(nd, co)["Z"]
    n = nd.noise(2.6, 6.0, 0.65, co)
    k = nd.math("ADD", nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, smooth(nd, z, 0.35, 1.5)), nd.math("ADD", 0.25, n)), nd.math("MULTIPLY", smooth(nd, n, 0.5, 0.8), 0.18))
    k = nd.math("MULTIPLY", k, dirt, clamp=True)
    nd.set(bsdf, "Base Color", nd.mix(k, rgba(*color), rgba(0.19, 0.165, 0.13)))
    nd.set(bsdf, "Roughness", nd.mixf(k, rough, 0.8))
    nd.set(bsdf, "Coat Weight", nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, k), coat))
    return mat


def value_emission(name, color, strength, vname="on", power=0.0, alpha=1.0):
    """An emitter scaled by the Value node `vname` (0..1). power > 0: a soft see-through ball of light instead."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    v = nd.new("ShaderNodeValue")
    v.name = v.label = vname
    v.outputs[0].default_value = 0.0
    if power:
        lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
        core = nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), power), alpha)
        em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*color), "Strength": strength})
        mx = nd.new("ShaderNodeMixShader")
        nd.l.new(nd.math("MULTIPLY", core, v.outputs[0]), mx.inputs[0])
        nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
        nd.l.new(em.outputs[0], mx.inputs[2])
        nd.l.new(mx.outputs[0], out.inputs["Surface"])
        mat.cycles.emission_sampling = "NONE"
    else:
        base = nd.new("ShaderNodeBsdfPrincipled", inputs={"Base Color": rgba(*[0.10 + 0.25 * c for c in color]), "Roughness": 0.2, "Emission Color": rgba(*color)})
        nd.l.new(nd.math("MULTIPLY", v.outputs[0], strength), base.inputs["Emission Strength"])
        nd.l.new(base.outputs[0], out.inputs["Surface"])
    return mat


_SHARED = {}


def M(key):
    """Materials shared by everything in the yard, made on first use in this file."""
    m = _SHARED.get(key)
    try:
        if m is not None and m.name:
            return m
    except ReferenceError:
        pass
    pl = e2f.mat_plain
    m = {
        "galv": lambda: mat_galv(), "galv_far": lambda: mat_galv("galv_far", 0.33, far=True),
        "alu": lambda: pl("aluminum", (0.56, 0.57, 0.58), rough=0.38, metallic=0.85),
        "wire": lambda: add_air(pl("conductor", (0.20, 0.205, 0.21), rough=0.5, metallic=0.5)),
        "brown": lambda: mat_porcelain("porcelain_brown", (0.115, 0.036, 0.020)), "glaze": lambda: mat_porcelain("porcelain_gray", (0.36, 0.40, 0.42)),
        "conc": lambda: mat_conc(), "glass": lambda: pl("cab_glass", (0.008, 0.011, 0.013), rough=0.06, **{"Coat Weight": 1.0}),
        "rubber": lambda: _rubber(), "chrome": lambda: pl("chrome", (0.62, 0.63, 0.64), rough=0.16, metallic=1.0),
        "rim": lambda: P.mat_steel("rim_steel", (0.42, 0.42, 0.41), rough=0.4, metallic=0.6, rust=0.2), "black": lambda: pl("trim_black", (0.018, 0.018, 0.019), rough=0.55),
        "lens": lambda: pl("lamp_lens", (0.62, 0.64, 0.66), rough=0.10, **{"Coat Weight": 1.0}), "amber": lambda: pl("lamp_amber", (0.62, 0.20, 0.010), rough=0.2),
        "red": lambda: pl("lamp_red", (0.30, 0.010, 0.008), rough=0.2), "frame": lambda: P.mat_steel("truck_frame", (0.040, 0.041, 0.043), rough=0.6, metallic=0.2, rust=0.4),
        "wood": lambda: _planks(), "yellow": lambda: P.mat_steel("safety_yellow", (0.62, 0.38, 0.020), rough=0.5, metallic=0.0, rust=0.25),
        "tan": lambda: P.mat_siding("precast_tan", (0.46, 0.41, 0.32), rib=22.0), "gray_paint": lambda: P.mat_steel("cabinet_gray", (0.36, 0.38, 0.38), rough=0.45, metallic=0.0, rust=0.35),
        "chain": lambda: P.mat_steel("chain_steel", (0.12, 0.11, 0.10), rough=0.55, metallic=0.6, rust=0.7),
    }[key]()
    _SHARED[key] = m
    return m


def _rubber():
    mat, nd, bsdf = e2f.material("tire_rubber", Roughness=0.88)
    n = nd.noise(6.0, 5.0, 0.65, e2f.object_coords(nd))
    nd.set(bsdf, "Base Color", nd.mix(smooth(nd, n, 0.42, 0.72), gray(0.020), rgba(0.085, 0.075, 0.060)))
    return mat


def _planks():
    mat, nd, bsdf = e2f.material("deck_planks", Roughness=0.85)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    r = nd.math("DIVIDE", s["Y"], 0.20)
    gap = nd.math("LESS_THAN", nd.math("FRACT", r), 0.07)
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    nd.l.new(nd.math("FLOOR", r), wn.inputs["W"])
    c = nd.mix(wn.outputs["Value"], rgba(0.10, 0.072, 0.046), rgba(0.19, 0.145, 0.10))
    c = nd.mix(nd.math("MULTIPLY", nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (0.8, 14.0, 1.0))), 0.5), c, rgba(0.045, 0.034, 0.024))
    nd.set(bsdf, "Base Color", nd.mix(gap, c, gray(0.008)))
    return mat


# ----------------------------------------------------------------------------- wheels


WM = ("rubber", "rim", "black", "chrome")


def _wheel(g, y, side, r, w, dish):
    """One wheel centered at height 0, its outer face at y, facing `side` (+1/-1). dish > 0: a deep-set rear rim."""
    o = Vector((0, y, 0))
    ax = Vector((0, -side, 0))       # depth runs inward
    rr = r * 0.58
    rev(g, o, ax, [(0.02, rr), (0.0, r * 0.80), (0.012, r * 0.93), (0.035, r * 0.985), (0.06, r), (w - 0.06, r), (w - 0.035, r * 0.985), (w - 0.012, r * 0.93), (w, r * 0.80), (w - 0.02, rr)], 36, 0, caps=False)
    for z in (0.09, w / 2, w - 0.09):                   # tread grooves
        rev(g, o + ax * (z - 0.007), ax, [(0, r + 0.002), (0.014, r + 0.002)], 36, 2)
    prof = [(0.012, rr), (0.0, rr * 0.985), (0.02, rr * 0.93), (dish, rr * 0.80), (dish + 0.01, rr * 0.46), (max(0.0, dish - 0.07), rr * 0.42), (max(-0.02, dish - 0.09), rr * 0.30), (max(-0.03, dish - 0.11), 0.0)]
    rev(g, o, ax, prof, 28, 1, caps=False)
    for k in range(10):
        a = 2 * math.pi * k / 10
        p = o + Vector((math.cos(a) * rr * 0.55, 0, math.sin(a) * rr * 0.55)) + ax * (dish + 0.002)
        g.tube(p, p - ax * 0.035, r * 0.026, 3, 6)
        b = a + math.pi / 10
        q = o + Vector((math.cos(b) * rr * 0.70, 0, math.sin(b) * rr * 0.70)) + ax * (dish - 0.012)
        g.tube(q, q + ax * 0.02, r * 0.065, 2, 10)


_AXLE = {}


def axle(col, name, parent, x, r=0.52, half=1.24, dual=True, w=0.28, z=None):
    """A whole axle (wheels both sides) as one object; it spins about its own Y. Meshes are shared."""
    key = (r, half, dual, w)
    me = _AXLE.get(key)
    try:
        ok = me is not None and bool(me.name)
    except ReferenceError:
        ok = False
    if not ok:
        g = P.Geo()
        for sd in (-1, 1):
            _wheel(g, sd * half, sd, r, w, w * 0.62 if dual else 0.035)
            if dual:
                _wheel(g, sd * (half - w - 0.05), sd, r, w, 0.05)
        g.tube((0, -half + 0.2, 0), (0, half - 0.2, 0), 0.07, 2, 12)
        o = g.finish(name, col, [M(k) for k in WM], smooth=True, angle=38)
        me = _AXLE[key] = o.data
    else:
        o = e2f.link(bpy.data.objects.new(name, me), col)
    o.parent = parent
    o.location = (x, 0, r if z is None else z)
    return (o, r)


# ----------------------------------------------------------------------------- vehicles

VM = ("glass", "black", "chrome", "lens", "amber", "red", "frame", "rim", "rubber")
GL, BK, CH, LE, AM, RD, FR, RI, RU = range(1, 10)      # slot 0 is the paint


def _side_glass(g, pts, y_at, sd, mat=GL, t=0.012):
    """A window in a cab's side: pts = [(x, z)], y_at(z) the half width there."""
    slab(g, [(x, sd * (y_at(z) + 0.002), z) for x, z in pts], (0, sd * t, 0), mat)


def pickup(col, name, color, loc=(0, 0, 0), yaw=0.0):
    """A full-size crew-cab pickup, 5.9 m long, 1.95 high. No badges, blank plates."""
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, yaw)
    mats = [mat_vehicle(f"{name}_paint", color)] + [M(k) for k in VM]
    b = P.Geo()
    loft(b, [(2.93, 0.62, 1.00, 0.80, 0.78, 0.10), (2.88, 0.52, 1.10, 0.91, 0.88, 0.10), (2.70, 0.48, 1.17, 0.965, 0.92, 0.10), (2.2, 0.47, 1.215, 1.0, 0.95, 0.09), (1.30, 0.47, 1.25, 1.0, 0.97, 0.07),
             (1.22, 0.47, 1.26, 1.0, 0.975, 0.06), (-0.93, 0.47, 1.27, 1.0, 0.98, 0.06)], 0)
    loft(b, [(-0.97, 0.50, 1.33, 1.0, 0.985, 0.05), (-2.86, 0.52, 1.34, 1.0, 0.985, 0.05), (-2.92, 0.56, 1.32, 0.97, 0.96, 0.05)], 0)
    zt = 1.95
    # greenhouse: half width runs from 0.95 at the belt to 0.74 at the roof
    y_at = lambda z: 0.945 - (z - 1.24) / (zt - 1.24) * 0.205
    loft(b, [(1.28, 1.20, 1.255, 0.945, 0.94, 0.02), (0.44, 1.20, 1.875, 0.945, 0.76, 0.06), (0.22, 1.20, 1.94, 0.945, 0.74, 0.08), (-0.30, 1.20, zt, 0.945, 0.74, 0.09), (-0.66, 1.20, 1.93, 0.945, 0.74, 0.08), (-0.80, 1.20, 1.87, 0.945, 0.76, 0.06), (-0.92, 1.20, 1.28, 0.945, 0.94, 0.02)], 0, 3)
    body = b.finish(f"{name}_body", col, mats, smooth=True, parent=root, angle=28)
    body.modifiers.new("Bevel", "BEVEL").width = 0.012
    g = P.Geo()
    n = Vector((0.62, 0, 0.84)).normalized() * 0.012
    slab(g, [(1.19, -0.84, 1.335), (1.19, 0.84, 1.335), (0.50, 0.68, 1.84), (0.50, -0.68, 1.84)], n, GL)
    slab(g, [(-0.905, -0.80, 1.36), (-0.905, 0.80, 1.36), (-0.81, 0.67, 1.83), (-0.81, -0.67, 1.83)], (-0.014, 0, 0.004), GL)
    for sd in (-1, 1):
        _side_glass(g, [(1.02, 1.31), (0.44, 1.76), (0.26, 1.82), (0.22, 1.31)], y_at, sd)
        _side_glass(g, [(0.14, 1.31), (0.12, 1.83), (-0.58, 1.81), (-0.72, 1.31)], y_at, sd)
        for x, z0, z1 in ((0.18, 0.55, 1.26), (-0.80, 0.80, 1.26), (1.14, 0.62, 1.24)):         # door shuts
            g.box((x, sd * 0.994, (z0 + z1) / 2), (0.012, 0.016, z1 - z0), BK)
        for x in (0.38, -0.58):
            g.box((x, sd * 1.005, 1.13), (0.17, 0.03, 0.035), BK)
        g.box((0.95, sd * 1.11, 1.36), (0.13, 0.24, 0.20), BK)
        g.beam((0.98, sd * 0.93, 1.28), (0.95, sd * 1.05, 1.32), 0.05, BK)
        g.box((0.15, sd * 0.98, 0.44), (2.1, 0.12, 0.05), BK)
        slab(g, [(2.90, sd * 0.55, 0.82), (2.90, sd * 0.90, 0.82), (2.84, sd * 0.93, 1.09), (2.87, sd * 0.55, 1.09)], (0.045, 0, 0), BK)
        slab(g, [(2.952, sd * 0.60, 0.87), (2.952, sd * 0.85, 0.87), (2.905, sd * 0.87, 1.05), (2.925, sd * 0.60, 1.05)], (0.012, 0, 0), LE)
        g.box((-2.90, sd * 0.90, 1.08), (0.06, 0.13, 0.36), RD)
        for x in (1.86, -1.80):                         # wheel openings
            rev(g, (x, sd * 0.80, 0.42), (0, sd, 0), [(0, 0.47), (0.197, 0.47), (0.203, 0.455)], 32, BK)
    slab(g, [(2.915, -0.54, 0.80), (2.915, 0.54, 0.80), (2.885, 0.54, 1.07), (2.885, -0.54, 1.07)], (0.03, 0, 0), BK)
    for z in (0.86, 0.94, 1.02):
        g.box((2.945, 0, z), (0.02, 1.04, 0.022), CH)
    g.box((2.96, 0, 0.60), (0.14, 1.80, 0.19), CH)
    g.box((2.94, 0, 0.44), (0.10, 1.6, 0.12), BK)
    g.box((-2.99, 0, 0.60), (0.16, 1.86, 0.17), CH)
    g.box((-2.935, 0, 1.10), (0.012, 0.30, 0.08), BK)
    g.box((3.035, 0, 0.60), (0.01, 0.31, 0.15), LE)
    g.box((-3.075, 0, 0.62), (0.01, 0.31, 0.15), LE)
    g.box((-1.93, 0, 1.343), (1.72, 1.66, 0.012), BK)    # the bed's dark inside, with rails around it
    for sd in (-1, 1):
        g.box((-1.93, sd * 0.90, 1.352), (1.86, 0.13, 0.035), BK)
    g.box((-1.22, 0, 1.44), (0.46, 1.74, 0.20), CH)      # a tool box behind the cab
    g.box((-0.1, 0, 0.36), (4.6, 0.9, 0.16), FR)
    g.finish(f"{name}_trim", col, mats, smooth=True, parent=root, angle=30)
    ax = [axle(col, f"{name}_axle_{i}", root, x, 0.40, 1.012, False, 0.27) for i, x in enumerate((1.86, -1.80))]
    return {"root": root, "axles": ax, "length": 5.9}


def tractor(col, name, color, loc=(0, 0, 0), yaw=0.0, rear=2, stacks=True):
    """A conventional long-nose truck tractor (generic). The fifth wheel is at x = 0, 1.25 high; the nose is at
    x = 6.35, the frame ends at x = -1.6 (rear=2) or -2.9 (rear=3)."""
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, yaw)
    mats = [mat_vehicle(f"{name}_paint", color, dirt=0.6)] + [M(k) for k in VM]
    b = P.Geo()
    loft(b, [(6.16, 0.80, 1.62, 0.66, 0.60, 0.12), (6.10, 0.74, 1.76, 0.74, 0.66, 0.14), (5.7, 0.74, 1.88, 0.80, 0.70, 0.14), (4.40, 0.74, 2.10, 0.92, 0.80, 0.12)], 0, 5)      # hood
    y_at = lambda z: 1.10 - max(0.0, z - 1.95) * 0.09
    loft(b, [(4.46, 0.80, 2.02, 1.10, 1.095, 0.05), (4.34, 0.80, 2.10, 1.10, 1.09, 0.05), (3.86, 0.80, 2.90, 1.10, 1.015, 0.10), (3.66, 0.80, 2.98, 1.10, 1.01, 0.12), (2.66, 0.80, 3.02, 1.10, 1.01, 0.12)], 0)
    loft(b, [(2.62, 0.95, 3.30, 1.16, 1.14, 0.10), (1.10, 0.95, 3.42, 1.16, 1.14, 0.10)], 0)                                # sleeper
    loft(b, [(3.70, 2.90, 3.02, 0.80, 0.70, 0.05), (3.30, 2.90, 3.32, 0.98, 0.90, 0.12), (2.70, 2.90, 3.66, 1.06, 1.00, 0.16), (1.12, 2.90, 3.80, 1.08, 1.02, 0.16)], 0)      # roof fairing
    for sd in (-1, 1):                                   # front fenders: an arch over the wheel, flat top
        vs, n = [], 14
        for i in range(n + 1):
            a = math.pi * (0.02 + 0.96 * i / n)
            for r in (0.62, 0.70):
                for y in (0.74, 1.24):
                    vs.append((5.05 + r * 1.10 * math.cos(a), sd * y, 0.55 + r * math.sin(a) * (1.16 if r > 0.65 else 1.10)))
        fs = []
        for i in range(n):
            p, q = 4 * i, 4 * (i + 1)
            fs += [(p, p + 1, q + 1, q), (p + 2, p + 3, q + 3, q + 2), (p, p + 2, q + 2, q), (p + 1, p + 3, q + 3, q + 1)]
        fs += [(0, 1, 3, 2), (4 * n, 4 * n + 1, 4 * n + 3, 4 * n + 2)]
        b.add(vs, fs, 0)
        b.box((6.02, sd * 1.0, 0.98), (0.34, 0.46, 0.52), 0)
    body = b.finish(f"{name}_body", col, mats, smooth=True, parent=root, angle=30)
    m = body.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments, m.limit_method = 0.018, 2, "ANGLE"
    g = P.Geo()
    n = Vector((0.86, 0, 0.5)).normalized() * 0.014
    for sd in (-1, 1):                                   # the split windshield
        slab(g, [(4.285, sd * 0.03, 2.20), (4.285, sd * 1.00, 2.20), (3.925, sd * 0.93, 2.80), (3.925, sd * 0.03, 2.80)], n, GL)
        _side_glass(g, [(4.16, 2.06), (3.84, 2.66), (3.72, 2.76), (2.92, 2.76), (2.92, 2.02), (3.6, 2.02)], y_at, sd)
        _side_glass(g, [(2.36, 2.35), (2.36, 2.75), (1.86, 2.75), (1.86, 2.35)], lambda z: 1.153, sd)
        for x, z0, z1 in ((4.24, 0.95, 2.05), (2.84, 0.95, 2.86)):
            g.box((x, sd * 1.095, (z0 + z1) / 2), (0.014, 0.022, z1 - z0), BK)
        g.box((2.98, sd * 1.112, 1.80), (0.18, 0.03, 0.04), CH)
        g.tube((2.75, sd * 1.15, 1.35), (2.75, sd * 1.15, 2.5), 0.018, CH, 8)
        # tall mirrors on brackets
        g.box((4.05, sd * 1.42, 2.36), (0.09, 0.20, 0.52), CH)
        for z in (2.16, 2.58):
            g.tube((3.98, sd * 1.05, z), (4.05, sd * 1.40, z), 0.014, CH, 6)
        g.tube((2.95, sd * 0.98, 0.78), (1.25, sd * 0.98, 0.78), 0.31, CH, 26)      # tank, straps, steps
        for x in (2.7, 2.1, 1.5):
            g.tube((x - 0.03, sd * 0.98, 0.78), (x + 0.03, sd * 0.98, 0.78), 0.318, BK, 26)
        for z in (0.48, 0.82):
            g.box((3.55, sd * 1.10, z), (0.85, 0.26, 0.05), CH)
        g.box((3.55, sd * 0.98, 0.66), (0.95, 0.10, 0.50), BK)
        if stacks:
            g.tube((0.98, sd * 1.02, 1.0), (0.98, sd * 1.02, 2.2), 0.115, CH, 18)
            g.tube((0.98, sd * 1.02, 2.2), (0.98, sd * 1.02, 3.95), 0.075, CH, 16)
            g.tube((0.98, sd * 1.02, 3.95), (0.90, sd * 1.02, 4.12), 0.075, CH, 16)
        slab(g, [(6.17, sd * 0.80, 0.98), (6.17, sd * 1.20, 0.98), (6.17, sd * 1.20, 1.18), (6.17, sd * 0.80, 1.18)], (0.045, 0, 0), LE)
        g.box((6.12, sd * 1.225, 1.08), (0.18, 0.03, 0.16), AM)
        g.box((-1.55 if rear == 2 else -2.85, sd * 0.62, 0.95), (0.06, 0.16, 0.12), RD)
        for x in ([-1.55] if rear == 2 else [-2.85]):
            g.box((x - 0.05, sd * 0.93, 0.62), (0.02, 0.60, 0.62), RU)
    # grille, bumper, roof lamps, visor
    g.box((6.165, 0, 1.22), (0.05, 1.20, 0.86), CH)
    g.box((6.195, 0, 1.22), (0.03, 1.08, 0.76), BK)
    for i in range(13):
        g.box((6.215, -0.48 + i * 0.08, 1.22), (0.022, 0.020, 0.76), CH)
    g.box((6.29, 0, 0.62), (0.13, 2.46, 0.40), CH)
    g.box((6.362, 0, 0.62), (0.012, 0.31, 0.15), LE)
    slab(g, [(3.97, -1.02, 2.80), (3.97, 1.02, 2.80), (4.14, 1.02, 2.74), (4.14, -1.02, 2.74)], (0, 0, 0.025), BK)
    for y in (-0.62, -0.31, 0, 0.31, 0.62):
        g.box((3.62, y, 3.10), (0.10, 0.11, 0.06), AM)
    # frame, fifth wheel, axle parts
    end = -1.6 if rear == 2 else -2.9
    for sd in (-1, 1):
        g.beam((6.1, sd * 0.42, 0.86), (end, sd * 0.42, 0.86), 0.09, FR, h=0.26)
    g.box((1.0 + 0.0, 0, 0.90), (0.5, 1.9, 0.10), BK)
    g.box((0, 0, 1.12), (0.95, 0.92, 0.10), BK)
    g.tube((0, 0, 1.16), (0, 0, 1.215), 0.46, FR, 28)
    g.box((3.6, 0, 0.62), (3.2, 0.8, 0.42), BK)
    g.finish(f"{name}_trim", col, mats, smooth=True, parent=root, angle=30)
    xs = [5.05] + ([0.66, -0.72] if rear == 2 else [0.72, -0.62, -1.96])
    ax = [axle(col, f"{name}_axle_0", root, xs[0], 0.52, 1.21, False, 0.30)] + [axle(col, f"{name}_axle_{i + 1}", root, x) for i, x in enumerate(xs[1:])]
    return {"root": root, "axles": ax, "rear_x": sum(xs[1:]) / len(xs[1:]), "nose": 6.35}


LOWBED = {"kingpin_z": 1.22, "deck_z": 0.80, "load_x": -6.35, "axle_x": -12.0, "tail": -13.9}


def lowbed(col, name, color, loc=(0, 0, 0), yaw=0.0):
    """A three-axle low-bed road trailer; its kingpin is at x = 0 (over the tractor's fifth wheel), the load sits at
    LOWBED['load_x'] on a deck LOWBED['deck_z'] high."""
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, yaw)
    mats = [P.mat_steel(f"{name}_paint", color, rough=0.5, metallic=0.0, rust=0.5)] + [M(k) for k in VM] + [M("wood")]
    WD = 10
    g = P.Geo()
    dz, tail = LOWBED["deck_z"], LOWBED["tail"]
    # gooseneck
    for sd in (-1, 1):
        slab(g, [(0.75, sd * 0.50, 1.24), (0.75, sd * 0.50, 1.44), (-2.35, sd * 0.50, 1.50), (-3.05, sd * 0.50, dz + 0.02), (-3.05, sd * 0.50, 0.42), (-2.65, sd * 0.50, 0.42), (-2.10, sd * 0.50, 1.24)], (0, sd * 0.14, 0), 0)
    g.box((-0.80, 0, 1.36), (3.1, 1.02, 0.10), 0)
    g.box((-0.3, 0, 1.29), (1.3, 1.0, 0.09), FR)
    slab(g, [(-2.45, -1.27, dz), (-3.05, -1.27, dz), (-3.05, 1.27, dz), (-2.45, 1.27, dz)], (0, 0, -0.30), 0)
    # deck
    for sd in (-1, 1):
        g.beam((-2.9, sd * 1.21, dz - 0.15), (-10.1, sd * 1.21, dz - 0.15), 0.12, 0, h=0.28)
        g.beam((-2.9, sd * 0.45, dz - 0.19), (-10.1, sd * 0.45, dz - 0.19), 0.14, 0, h=0.34)
        for i in range(7):
            g.box((-3.3 - i * 1.08, sd * 1.285, dz - 0.10), (0.10, 0.05, 0.10), FR)
            g.box((-3.8 - i * 1.08, sd * 1.274, dz - 0.16), (0.10, 0.02, 0.05), AM if i < 5 else RD)
    g.box((-6.5, 0, dz - 0.015), (7.2, 2.30, 0.05), WD)
    # rear: a short slope up over the wheels
    slab(g, [(-9.95, -1.27, dz + 0.01), (-9.95, 1.27, dz + 0.01), (-10.65, 1.27, 1.06), (-10.65, -1.27, 1.06)], (0, 0, -0.14), 0)
    g.box(((-10.65 + tail) / 2, 0, 1.00), (-tail - 10.65, 2.54, 0.12), 0)
    g.box(((-10.65 + tail) / 2, 0, 1.066), (-tail - 10.75, 1.20, 0.02), WD)
    for sd in (-1, 1):
        g.beam((-9.9, sd * 0.42, 0.72), (tail + 0.1, sd * 0.42, 0.80), 0.12, 0, h=0.30)
        g.box((tail - 0.02, sd * 0.95, 0.92), (0.05, 0.42, 0.13), RD)
        g.box((tail - 0.10, sd * 0.92, 0.55), (0.02, 0.62, 0.55), RU)
        for x in (-11.32, -12.68):
            g.box((x, sd * 1.274, 1.0), (0.10, 0.02, 0.06), AM)
    g.box((tail - 0.02, 0, 0.92), (0.06, 2.5, 0.20), 0)
    g.box((tail - 0.055, 0, 0.92), (0.01, 0.31, 0.15), LE)
    g.finish(f"{name}_mesh", col, mats, parent=root)
    ax = [axle(col, f"{name}_axle_{i}", root, x, 0.42, 1.24, True, 0.25) for i, x in enumerate((-10.95, -12.0, -13.05))]
    return {"root": root, "axles": ax, "axle_x": LOWBED["axle_x"]}


def tie_downs(col, parent, pairs, name="chains"):
    g = P.Geo()
    for a, b in pairs:
        a, b = Vector(a), Vector(b)
        n = max(3, int((b - a).length / 0.075))
        d = (b - a) / n
        for i in range(n):
            p = a + d * i
            w = 0.045 if i % 2 else 0.018
            g.beam(p - d * 0.12, p + d * 1.12, w, 0, h=0.018 if i % 2 else 0.045)
        g.beam(a.lerp(b, 0.42), a.lerp(b, 0.60), 0.055, 1)
    return g.finish(name, col, [M("chain"), M("yellow")], parent=parent)


HAUL = {"lines": 10, "pitch": 1.45, "gap": 12.4, "bed_z": 0.86}


def girder_trailer(col, name="girder", color=(0.050, 0.105, 0.135)):
    """A heavy-haul girder trailer centered on x = 0: two platforms of HAUL['lines'] axle lines each, and between them a
    pair of deep girders with a low bed (top HAUL['bed_z']) that carries the transformer. Couplings at x = +-reach."""
    root = e2f.empty(name, (0, 0, 0), col)
    mats = [P.mat_steel(f"{name}_paint", color, rough=0.45, metallic=0.0, rust=0.35)] + [M(k) for k in VM] + [M("chain")]
    n, p, gap, bz = HAUL["lines"], HAUL["pitch"], HAUL["gap"], HAUL["bed_z"]
    g = P.Geo()
    ax = []
    hw = 1.52
    top = 1.12
    for sx in (-1, 1):
        x0 = sx * (gap / 2 + 0.4)
        x1 = x0 + sx * (n * p)
        xm = (x0 + x1) / 2
        g.box((xm, 0, top - 0.13), (n * p, 2 * hw, 0.22), 0)
        for y in (-0.55, 0.55):
            g.beam((x0, y, top + 0.05), (x1, y, top + 0.05), 0.26, 0, h=0.24)
        for sd in (-1, 1):
            g.beam((x0, sd * (hw + 0.03), top - 0.13), (x1, sd * (hw + 0.03), top - 0.13), 0.06, FR, h=0.16)
        for i in range(n):
            x = x0 + sx * (i + 0.5) * p
            ax.append(axle(col, f"{name}_axle_{len(ax)}", root, x, 0.41, 1.49, True, 0.24))
            ax.append(axle(col, f"{name}_axle_{len(ax)}", root, x, 0.41, 0.72, True, 0.24))
            for sd in (-1, 1):
                g.box((x, sd * 1.10, 0.78), (0.30, 0.16, 0.42), FR)       # suspension legs and rams
                g.tube((x + 0.26, sd * 1.10, 0.52), (x + 0.12, sd * 1.10, 0.95), 0.045, CH, 10)
                g.box((x + p / 2, sd * (hw + 0.065), top - 0.13), (0.09, 0.02, 0.06), AM)
        # power pack, hoses and tool boxes on the outer end
        g.box((x1 - sx * 1.3, 0, top + 0.62), (1.5, 1.9, 0.82), 0)
        g.box((x1 - sx * 1.3, 0.96, top + 0.62), (1.2, 0.03, 0.60), BK)
        g.box((x1 - sx * 1.3, -0.96, top + 0.62), (1.2, 0.03, 0.60), BK)
        g.tube((x1 - sx * 0.8, 0.5, top + 1.0), (x1 - sx * 0.8, 0.5, top + 1.45), 0.06, CH, 12)
        # the turntable carrying the neck
        xt = xm - sx * 0.5
        g.tube((xt, 0, top + 0.1), (xt, 0, top + 0.50), 0.98, FR, 40)
        g.tube((xt, 0, top + 0.50), (xt, 0, top + 0.60), 1.08, 0, 40)
        g.box((xt, 0, top + 0.86), (2.4, 3.5, 0.52), 0)
        for sd in (-1, 1):
            y = sd * 1.98
            zt = top + 1.42
            xi = sx * (gap / 2 - 0.9)
            # the neck: a deep tapering side plate, down to the bed girder
            slab(g, [(xt + sx * 1.1, y - 0.13, top + 0.60), (xt + sx * 1.1, y - 0.13, top + 1.12), (xt - sx * 1.2, y - 0.13, zt), (xi + sx * 1.3, y - 0.13, zt), (xi, y - 0.13, 1.62), (xi, y - 0.13, 0.46),
                     (xi + sx * 0.9, y - 0.13, 0.46), (xi + sx * 1.7, y - 0.13, top + 0.60)], (0, 0.26, 0), 0)
            for k in range(6):
                xx = xi + sx * 1.7 + (xt + sx * 1.0 - xi - sx * 1.7) * k / 5
                g.box((xx, y + sd * 0.15, top + 0.98), (0.05, 0.06, 0.70), 0)
            for zz in (0.72, 1.32):
                g.tube((xi + sx * 0.12, y - 0.24, zz), (xi + sx * 0.12, y + 0.24, zz), 0.13, CH, 18)       # pins
            g.tube((xt - sx * 0.7, sd * 1.35, top + 0.5), (xt - sx * 1.9, sd * 1.35, top + 1.2), 0.085, CH, 14)
        for y in (-0.55, 0.55):
            g.beam((x1, y, top - 0.05), (x1 + sx * 1.5, y * 0.35, 1.0), 0.16, 0)
        g.box((x1 + sx * 1.55, 0, 1.0), (0.35, 0.5, 0.2), FR)
        for sd in (-1, 1):
            g.box((x1 + sx * 0.02, sd * 1.25, 0.95), (0.05, 0.30, 0.14), RD if sx < 0 else AM)
    xi = gap / 2 - 0.9
    for sd in (-1, 1):
        y = sd * 1.98
        g.beam((-xi, y, 1.04), (xi, y, 1.04), 0.30, 0, h=1.16)
        g.beam((-xi, y, 1.62), (xi, y, 1.62), 0.46, 0, h=0.06)
        g.beam((-xi, y, 0.46), (xi, y, 0.46), 0.46, 0, h=0.06)
        for k in range(9):
            g.box((-xi + 2 * xi * (k + 0.5) / 9, y + sd * 0.17, 1.04), (0.05, 0.08, 1.10), 0)
        for k in range(5):
            g.box((-xi + 2 * xi * (k + 0.5) / 5, y + sd * 0.215, 0.60), (0.09, 0.02, 0.06), AM)
    for k in range(7):                                     # cross beams under the load
        g.box((-xi + 0.5 + (2 * xi - 1.0) * k / 6, 0, bz - 0.16), (0.36, 3.9, 0.30), 0)
    g.finish(f"{name}_mesh", col, mats, smooth=True, parent=root, angle=30)
    reach = gap / 2 + 0.4 + n * p + 1.55
    return {"root": root, "axles": ax, "reach": reach}


# ----------------------------------------------------------------------------- the small emergency units

UNIT = {"size": (4.7, 2.2, 2.55), "hv": [(-1.25, -0.42), (0.0, -0.42), (1.25, -0.42)], "lv": [(-1.0, 0.62), (0.0, 0.62), (1.0, 0.62)], "hv_tip": 4.35, "lv_tip": 3.35}


def small_unit(col, name, color=(0.47, 0.50, 0.49), loc=(0, 0, 0), yaw=0.0, bushings=True):
    """A compact emergency transformer on skids, 4.7 x 2.2 m, tank top at 2.55, bushing tips at UNIT['hv_tip'].
    Returns {"root", "on": the sockets of its Value nodes "on", "bushings": the object to hide for the road}."""
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, yaw)
    lamp = value_emission(f"{name}_lamp", (0.10, 1.0, 0.25), 9.0)
    lampw = value_emission(f"{name}_lampw", (1.0, 0.62, 0.22), 7.0)
    hum = value_emission(f"{name}_hum", (0.45, 0.62, 1.0), 2.2, power=3.6, alpha=0.30)
    mats = [mat_unit(f"{name}_paint", color), M("galv"), M("black"), M("brown"), M("chrome"), lamp, lampw, M("gray_paint"), M("yellow"), M("frame")]
    L, W, H = UNIT["size"]
    b = P.Geo()
    b.box((0, 0, 0.30 + (H - 0.42) / 2), (L * 0.70, W * 0.62, H - 0.42), 0)
    b.box((0, 0, H - 0.08), (L * 0.76, W * 0.70, 0.10), 0)
    b.box((0, 0, H - 0.20), (L * 0.75, W * 0.68, 0.06), 0)
    b.box((L * 0.35 + 0.42, -0.25, 1.32), (0.62, 1.15, 1.72), 7)      # the control cabinet at the front end
    o = b.finish(f"{name}_tank", col, mats, parent=root)
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments = 0.02, 2
    g = P.Geo()
    for i in range(8):                                                   # stiffeners
        x = -L * 0.35 + 0.18 + i * (L * 0.70 - 0.36) / 7
        for sd in (-1, 1):
            g.box((x, sd * (W * 0.31 + 0.03), 1.28), (0.05, 0.08, 1.9), 0)
    for i in range(26):                                                  # flange bolts
        for sd in (-1, 1):
            x = -L * 0.36 + i * L * 0.72 / 25
            g.tube((x, sd * W * 0.335, H - 0.03), (x, sd * W * 0.335, H + 0.0), 0.022, 4, 6)
    # radiators with fans along the back and the -Y side
    for sd in (-1, 1):
        for j in range(3):
            cx = -1.10 + j * 1.10
            for k in range(11):
                g.box((cx - 0.40 + k * 0.08, sd * (W * 0.31 + 0.27), 1.38), (0.022, 0.34, 1.55), 0)
            for z in (0.68, 2.08):
                g.tube((cx - 0.45, sd * (W * 0.31 + 0.22), z), (cx + 0.45, sd * (W * 0.31 + 0.22), z), 0.05, 0, 10)
                g.tube((cx, sd * (W * 0.29), z), (cx, sd * (W * 0.31 + 0.24), z), 0.05, 0, 10)
            for z in (1.05, 1.72):
                yy = sd * (W * 0.31 + 0.475)
                rev(g, (cx, yy, z), (0, sd, 0), [(0, 0.29), (0.07, 0.29), (0.07, 0.27), (0.02, 0.27)], 24, 2, caps=False)
                g.tube((cx, yy, z), (cx, yy + sd * 0.05, z), 0.06, 2, 12)
                for a in range(6):
                    t = a * math.pi / 3
                    g.beam((cx, yy + sd * 0.03, z), (cx + 0.26 * math.cos(t), yy + sd * 0.03, z + 0.26 * math.sin(t)), 0.055, 2, h=0.008)
                for rr in (0.10, 0.19, 0.28):
                    rev(g, (cx, yy + sd * 0.072, z), (0, sd, 0), [(0, rr), (0, rr + 0.006)], 20, 4, caps=False)
    # conservator, pipes, skids, cabinet door, lifting eyes
    g.tube((-L * 0.35 - 0.30, -0.72, H + 0.48), (-L * 0.35 - 0.30, 0.72, H + 0.48), 0.27, 0, 26)
    for y in (-0.45, 0.45):
        g.beam((-L * 0.35 - 0.30, y, 0.4), (-L * 0.35 - 0.30, y, H + 0.25), 0.09, 0)
        g.beam((-L * 0.35, y, H - 0.4), (-L * 0.35 - 0.30, y, H + 0.1), 0.06, 0)
    g.pipe([(-L * 0.35 - 0.30, 0.2, H + 0.25), (-L * 0.35 - 0.30, 0.2, H + 0.09), (-L * 0.30, 0.2, H + 0.09), (-L * 0.30, 0.2, H - 0.1)], 0.045, 0, 10)
    for sd in (-1, 1):
        g.beam((-L / 2, sd * 0.62, 0.15), (L / 2, sd * 0.62, 0.15), 0.18, 9, h=0.30)
    for x in (-1.9, -0.6, 0.6, 1.9):
        g.box((x, 0, 0.16), (0.14, 1.3, 0.22), 9)
    fx = L * 0.35 + 0.735
    for y in (-0.54, 0.04):
        g.box((fx, y, 1.32), (0.02, 0.54, 1.62), 7)
        g.box((fx + 0.02, y + 0.20, 1.30), (0.03, 0.03, 0.16), 2)
    g.box((fx + 0.012, -0.54, 1.86), (0.012, 0.34, 0.24), 2)
    for y, mm in ((-0.10, 5), (0.02, 5), (0.14, 6)):
        rev(g, (fx + 0.008, y, 1.92), (1, 0, 0), [(0, 0.036), (0.03, 0.036), (0.045, 0.022), (0.05, 0.0)], 14, mm)
    # the same lamps on the side a camera at -Y sees
    for x, mm in ((L * 0.35 + 0.28, 5), (L * 0.35 + 0.42, 5), (L * 0.35 + 0.56, 6)):
        rev(g, (x, -0.825, 1.92), (0, -1, 0), [(0, 0.045), (0.03, 0.045), (0.05, 0.026), (0.055, 0.0)], 14, mm)
    g.box((L * 0.35 + 0.42, -0.830, 1.45), (0.42, 0.012, 0.30), 2)
    g.finish(f"{name}_parts", col, mats, smooth=True, parent=root, angle=35)
    # bushings: hidden for the road, blanking plates stay
    h = P.Geo()
    for x, y in UNIT["hv"]:
        g2 = Vector((x, y, H - 0.02))
        rev(h, g2, (0, 0, 1), [(0, 0.20), (0.30, 0.17), (0.34, 0.21), (0.38, 0.21)], 20, 0)
        tip = post(h, g2 + Vector((0, 0, 0.36)), UNIT["hv_tip"] - H - 0.34, 0.15, 3, 4, n=18, taper=0.72)
        h.tube(tip, tip + Vector((0, 0, 0.12)), 0.03, 4, 10)
    for x, y in UNIT["lv"]:
        tip = post(h, (x, y, H - 0.02), UNIT["lv_tip"] - H + 0.02, 0.10, 3, 4, n=16, taper=0.8)
    bo = h.finish(f"{name}_bushings", col, mats, smooth=True, parent=root, angle=38)
    glow = P.Geo()
    for x, y in UNIT["hv"]:
        glow.ball((x, y, UNIT["hv_tip"] - 0.05), 0.55, 0, 20)
    go = glow.finish(f"{name}_glow", col, [hum], smooth=True, parent=root, angle=180)
    go.visible_shadow = False
    if not bushings:
        for ob in (bo, go):
            ob.hide_render = ob.hide_viewport = True
        c = P.Geo()
        for x, y in UNIT["hv"] + UNIT["lv"]:
            c.tube((x, y, H - 0.02), (x, y, H + 0.16), 0.17 if y < 0 else 0.12, 0, 20)
        c.finish(f"{name}_blanks", col, mats, smooth=True, parent=root)
    on = [m.node_tree.nodes["on"].outputs[0] for m in (lamp, lampw, hum)]
    return {"root": root, "on": on, "bushings": bo, "glow": go}


def mat_unit(name, color):
    """Transformer paint outdoors: nearly even, streaked and dusty."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.42, **{"Coat Weight": 0.15})
    co = e2f.object_coords(nd)
    a = nd.noise(0.8, 6.0, 0.62, co)
    st = smooth(nd, nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (4.0, 4.0, 0.22))), 0.48, 0.76)
    c = nd.mix(nd.math("MULTIPLY", a, 0.28), rgba(*color), P._scale(color, 0.6))
    c = nd.mix(nd.math("MULTIPLY", st, 0.24), c, rgba(0.11, 0.095, 0.075))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.34, nd.math("MULTIPLY", a, 0.25)))
    return mat


# ----------------------------------------------------------------------------- plants


def mat_leaf(name="leaf", light=0.35):
    mat, nd, bsdf = e2f.material(name, Roughness=0.7)
    at = nd.new("ShaderNodeAttribute", attribute_name="tint")
    oi = nd.new("ShaderNodeObjectInfo")
    c = nd.mix(nd.math("MULTIPLY", oi.outputs["Random"], 0.35), at.outputs["Color"], rgba(0.105, 0.085, 0.030))
    nd.set(bsdf, "Base Color", c)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    tr = nd.new("ShaderNodeBsdfTranslucent")
    nd.l.new(c, tr.inputs["Color"])
    mx = nd.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = light
    nd.l.new(bsdf.outputs[0], mx.inputs[1])
    nd.l.new(tr.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return add_air(mat)


def _raw_mesh(name, verts, faces, tint, mats, mat_idx=None):
    """A mesh from numpy arrays: faces all have the same corner count; tint is a color per vertex."""
    k = faces.shape[1]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), k, dtype=np.int32))
    for m in mats:
        me.materials.append(m)
    if mat_idx is not None:
        me.polygons.foreach_set("material_index", mat_idx.astype(np.int32))
    me.update(calc_edges=True)
    ca = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.concatenate([tint, np.ones((len(tint), 1))], 1).astype(np.float32).ravel())
    return me


def tree_mesh(name, seed, h=9.0, leaves=5200):
    """A broadleaf tree: trunk and limbs, and a crown of leaf clumps made of small quads."""
    rng = np.random.default_rng(seed)
    n_b = 15
    cen = np.stack([rng.normal(0, h * 0.17, n_b), rng.normal(0, h * 0.17, n_b), rng.uniform(h * 0.38, h * 0.86, n_b)], 1)
    rad = rng.uniform(h * 0.12, h * 0.21, n_b) * (1.25 - 0.55 * (cen[:, 2] - h * 0.38) / (h * 0.48))
    which = rng.integers(0, n_b, leaves)
    d = rng.normal(size=(leaves, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    p = cen[which] + d * (rad[which] * rng.uniform(0.62, 1.05, leaves))[:, None] * np.array([1.1, 1.1, 0.85])
    a = rng.normal(size=(leaves, 3)) + d * 0.2
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(a, rng.normal(size=(leaves, 3)))
    b /= np.linalg.norm(b, axis=1)[:, None]
    s = (rng.uniform(0.16, 0.36, leaves) * h / 9.0)[:, None]
    v = np.stack([p - a * s - b * s * 0.7, p + a * s - b * s * 0.7, p + a * s + b * s * 0.7, p - a * s + b * s * 0.7], 1).reshape(-1, 3)
    f = np.arange(leaves * 4).reshape(-1, 4)
    shade = 0.45 + 0.75 * np.clip((p[:, 2] - h * 0.3) / (h * 0.6), 0, 1) * rng.uniform(0.6, 1.25, leaves)
    t = np.stack([0.060 * shade, 0.088 * shade, 0.026 * shade], 1)
    g = P.Geo()
    rev(g, (0, 0, -0.4), (0, 0, 1), [(0, h * 0.035), (0.5, h * 0.025), (h * 0.35, h * 0.018), (h * 0.7, h * 0.006)], 8, 0, caps=False)
    for c in cen[:10]:
        g.tube((0, 0, h * 0.24 + 0.2 * c[2]), tuple(c), h * 0.010, 0, 5, r2=h * 0.003, caps=False)
    tv, tf = np.array(g.v), np.array(g.f)
    vv, ff = np.concatenate([v, tv]), np.concatenate([f, tf + len(v)])
    tint = np.concatenate([np.repeat(t, 4, axis=0), np.tile([[0.05, 0.04, 0.03]], (len(tv), 1))])
    mats = [_leaf(), _bark()]
    return _raw_mesh(name, vv, ff, tint, mats, np.concatenate([np.zeros(len(f)), np.ones(len(tf))]))


def _leaf():
    return bpy.data.materials.get("leaf") or mat_leaf()


def _bark():
    return bpy.data.materials.get("bark") or add_air(e2f.mat_plain("bark", (0.070, 0.056, 0.042), rough=0.95))


def tufts(col, x, y, z, name="grass", seed=3, height=(0.12, 0.36), blades=9):
    """Rough grass: a fan of thin blades at every point, green to dry."""
    rng = np.random.default_rng(seed)
    n = len(x)
    size = rng.uniform(*height, n)
    az, el = rng.uniform(0, 2 * np.pi, (n, blades)), rng.uniform(0.55, 1.5, (n, blades))
    ln = rng.uniform(0.5, 1.1, (n, blades)) * size[:, None]
    d = np.stack([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)], 2)
    side = np.stack([-np.sin(az), np.cos(az), np.zeros_like(az)], 2) * 0.011
    foot = np.stack([x, y, z - 0.02], 1)[:, None, :] + d * np.array([1, 1, 0]) * rng.uniform(0, 0.30, (n, blades))[:, :, None]
    v = np.stack([foot - side, foot + side, foot + d * ln[:, :, None]], 2).reshape(-1, 3)
    f = np.arange(len(v)).reshape(-1, 3)
    dry = rng.random((n, 1)) * 0.7 + rng.random((n, blades)) * 0.4
    k = rng.uniform(0.7, 1.3, (n, blades))[:, :, None]
    t = ((1 - dry[:, :, None]) * np.array([0.080, 0.115, 0.034]) + dry[:, :, None] * np.array([0.30, 0.25, 0.125])) * k
    me = _raw_mesh(name, v, f, np.repeat(np.clip(t, 0, 1).reshape(-1, 3), 3, axis=0), [_leaf()])
    return e2f.link(bpy.data.objects.new(name, me), col)
