"""Solar Superstorm (video 16), set TABLE part 3: the materials, small turned parts and generated drawings that
period.py builds the 1859 pieces from. Nothing here is a finished model; a chapter imports period.py."""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402

rad = math.radians
V = Vector
_cache = {}


def P(o, parent):
    if parent is not None:
        o.parent = parent
    return o


def cached(key, make):
    m = _cache.get(key)
    if m is not None:
        try:
            m.name
            return m
        except ReferenceError:
            pass
    _cache[key] = make()
    return _cache[key]


# ----------------------------------------------------------------------------- materials


def value_node(nd, name, v=0.0):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def attr(nd, name):
    return nd.new("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]


def _metal(name, color, dark, rough, coat=0.0, scale=60.0, patina=0.5):
    """Old metal: a tarnish cloud, fine scratches and finger smudges in the gloss; coat = lacquer."""
    mat, nd, b = e2f.material(name, Metallic=1.0, **{"Coat Weight": coat, "Coat Roughness": 0.10})
    co = e2f.object_coords(nd)
    cloud = nd.noise(scale, 6.0, 0.62, co)
    k = nd.ramp(cloud, [(0.42, e2f.gray(0)), (0.72, e2f.gray(1))])
    nd.set(b, "Base Color", nd.mix(nd.math("MULTIPLY", k, patina), e2f.rgba(*color), e2f.rgba(*dark)))
    smudge = nd.noise(scale * 2.6, 4.0, 0.6, co)
    nd.set(b, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", smudge, 0.42), 0.30), clamp=True))
    nd.set(b, "Normal", nd.bump(nd.noise(1500.0, 2.0, 0.5, co), strength=0.025, distance=0.0003))
    return mat


def _glass(name, tint, ior=1.5, rough=0.01):
    """Refracting glass that lets light through for shadow rays (no black shadows with caustics off)."""
    mat, nd, b = e2f.material(name, Roughness=rough, IOR=ior, **{"Base Color": e2f.rgba(*tint), "Transmission Weight": 1.0})
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    lp = nd.new("ShaderNodeLightPath")
    tr = nd.new("ShaderNodeBsdfTransparent", inputs={"Color": e2f.rgba(*[0.25 + 0.7 * c for c in tint])})
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    nd.l.new(b.outputs[0], mx.inputs[1])
    nd.l.new(tr.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


def _cloth(name, color, light, pitch=0.0017):
    """Braided cotton over a wire. Reads the sweep's attributes s (meters along it) and a (angle, 0..2 pi)."""
    mat, nd, b = e2f.material(name, Roughness=0.92)
    s, a = attr(nd, "s"), attr(nd, "a")
    u = nd.math("MULTIPLY", s, 2 * math.pi / pitch)
    v = nd.math("MULTIPLY", a, 4.0)
    h = nd.math("MULTIPLY", nd.math("SINE", nd.math("ADD", u, v)), nd.math("SINE", nd.math("SUBTRACT", u, v)))
    h01 = nd.math("ADD", nd.math("MULTIPLY", h, 0.5), 0.5)
    fuzz = nd.noise(2600.0, 2.0, 0.6, e2f.object_coords(nd))
    c = nd.mix(h01, e2f.rgba(*color), e2f.rgba(*light))
    nd.set(b, "Base Color", nd.mix(nd.math("MULTIPLY", fuzz, 0.5), c, e2f.rgba(*color)))
    nd.set(b, "Normal", nd.bump(nd.math("ADD", h01, nd.math("MULTIPLY", fuzz, 0.5)), strength=0.55, distance=0.00035))
    return mat


def _winding(name, color, light, pitch=0.0011):
    """A coil wound with covered wire; the lathe's X is its axis."""
    mat, nd, b = e2f.material(name, Roughness=0.42, **{"Coat Weight": 0.4, "Coat Roughness": 0.25})
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    w = nd.math("ABSOLUTE", nd.math("SINE", nd.math("MULTIPLY", sep.outputs["X"], math.pi / pitch)))
    nd.set(b, "Base Color", nd.mix(w, e2f.rgba(*color), e2f.rgba(*light)))
    nd.set(b, "Normal", nd.bump(w, strength=0.7, distance=0.0005))
    return mat


def _liquid(name, height):
    """Blue vitriol solution: deep blue below, paler on top (object Z = up)."""
    mat = _glass(name, (0.25, 0.55, 0.9), 1.33, 0.0)
    nd = e2f.Nodes(mat.node_tree)
    b = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    t = nd.math("DIVIDE", sep.outputs["Z"], height, clamp=True)
    nd.set(b, "Base Color", nd.ramp(t, [(0.0, e2f.rgba(0.030, 0.23, 0.72)), (0.55, e2f.rgba(0.085, 0.40, 0.80)), (0.90, e2f.rgba(0.50, 0.80, 0.94))]))
    nd.set(b, "Transmission Weight", 0.82)
    return mat


def _copper_old(name):
    mat = _metal(name, (0.62, 0.30, 0.17), (0.20, 0.09, 0.05), 0.38, 0.0, 45.0, 0.8)
    nd = e2f.Nodes(mat.node_tree)
    b = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    prev = b.inputs["Base Color"].links[0].from_socket
    k = nd.ramp(nd.noise(38.0, 6.0, 0.7, e2f.object_coords(nd)), [(0.60, e2f.gray(0)), (0.70, e2f.gray(0.75))])
    nd.set(b, "Base Color", nd.mix(k, prev, e2f.rgba(0.12, 0.33, 0.27)))
    nd.set(b, "Metallic", nd.math("SUBTRACT", 1.0, k))
    return mat


def mats():
    """This file's own materials by name, made on first use."""
    make = {
        "brass": lambda: _metal("pd_brass", (0.76, 0.57, 0.27), (0.40, 0.25, 0.10), 0.20, 0.65, 26.0, 0.55),
        "brass_dull": lambda: _metal("pd_brass_dull", (0.58, 0.42, 0.19), (0.22, 0.14, 0.060), 0.34, 0.15, 60.0, 0.8),
        "silvered": lambda: _metal("pd_silvered", (0.70, 0.68, 0.62), (0.42, 0.38, 0.30), 0.38, 0.2, 60.0, 0.5),
        "steel": lambda: _metal("pd_steel", (0.42, 0.42, 0.43), (0.18, 0.16, 0.14), 0.30, 0.0, 70.0, 0.6),
        "platinum": lambda: _metal("pd_platinum", (0.72, 0.71, 0.69), (0.40, 0.38, 0.36), 0.22, 0.0, 200.0, 0.5),
        "iron": lambda: _metal("pd_iron", (0.13, 0.13, 0.135), (0.06, 0.05, 0.045), 0.45, 0.0, 60.0, 0.6),
        "zinc": lambda: _metal("pd_zinc", (0.42, 0.44, 0.46), (0.16, 0.17, 0.18), 0.55, 0.0, 90.0, 0.9),
        "copper": lambda: _copper_old("pd_copper"),
        "oak": lambda: tm.mat_wood("pd_oak", (0.115, 0.058, 0.022), (0.300, 0.175, 0.078), rough=0.42, coat=0.25, grain=2.6),
        "mahogany": lambda: tm.mat_wood("pd_mahogany", (0.050, 0.013, 0.006), (0.170, 0.052, 0.022), rough=0.34, coat=0.6, grain=3.4),
        "ebonite": lambda: e2f.mat_plain("pd_ebonite", (0.012, 0.011, 0.011), rough=0.24, **{"Coat Weight": 0.5, "Coat Roughness": 0.08}),
        "black": lambda: e2f.mat_plain("pd_black", (0.006, 0.006, 0.006), rough=0.7),
        "ink": lambda: e2f.mat_plain("pd_ink", (0.012, 0.010, 0.009), rough=0.6),
        "glass": lambda: _glass("pd_glass", (0.84, 0.95, 0.90), 1.5),
        "aqua": lambda: _glass("pd_aqua", (0.36, 0.80, 0.70), 1.5, 0.02),
        "lens": lambda: _glass("pd_lens", (0.93, 0.98, 0.97), 1.5, 0.0),
        "cloth_green": lambda: _cloth("pd_cloth_green", (0.012, 0.040, 0.020), (0.050, 0.120, 0.060)),
        "cloth_red": lambda: _cloth("pd_cloth_red", (0.080, 0.010, 0.008), (0.260, 0.045, 0.030)),
        "cloth_tan": lambda: _cloth("pd_cloth_tan", (0.170, 0.110, 0.050), (0.420, 0.310, 0.180)),
        "twine": lambda: _cloth("pd_twine", (0.200, 0.135, 0.065), (0.520, 0.400, 0.240), pitch=0.0024),
        "coil": lambda: _winding("pd_coil", (0.006, 0.030, 0.014), (0.030, 0.105, 0.050)),
        "paper": lambda: tm.mat_paper("pd_paper", (0.60, 0.52, 0.37)),
        "manila": lambda: tm.mat_paper("pd_manila", (0.58, 0.43, 0.22)),
        "spool": lambda: _winding("pd_spool", (0.30, 0.25, 0.17), (0.58, 0.50, 0.36), pitch=0.0008),
    }

    class M(dict):
        def __missing__(self, k):
            return cached(k, make[k])
    return M()


def mat_glow(name, color, strength, value_name, power=2.0, along=None):
    """A soft light shell: pure added light (never a surface), strongest where it is seen face-on.
    `along` = length in meters: it also fades with object X (the light cone)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    nd.n.remove(next(n for n in nd.n if n.type == "BSDF_PRINCIPLED"))
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    v = value_node(nd, value_name, 0.0)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    face = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), power)
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", face, strength), v)
    if along:
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(e2f.object_coords(nd), sep.inputs[0])
        t = nd.math("DIVIDE", sep.outputs["X"], along, clamp=True)
        k = nd.math("MULTIPLY", k, nd.math("ADD", 0.35, nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, t), 3.0), 2.2)))
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color)})
    nd.set(em, "Strength", k)
    tr = nd.new("ShaderNodeBsdfTransparent")
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], ad.inputs[0])
    nd.l.new(tr.outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Surface"])
    return mat


def mat_flame(height=0.062, width=0.0105):
    """A small flame as a glowing volume in a box whose origin is the flame's foot. Values: flame 0..1 (size and
    light), flame_time (seconds: run it linearly and the flame moves)."""
    mat = bpy.data.materials.new("pd_flame")
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    nd.n.remove(next(n for n in nd.n if n.type == "BSDF_PRINCIPLED"))
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    v, tm_ = value_node(nd, "flame", 0.0), value_node(nd, "flame_time", 0.0)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    x, y, z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    size = nd.math("MAXIMUM", nd.math("POWER", v, 0.6), 0.02)
    t = nd.math("DIVIDE", z, nd.math("MULTIPLY", size, height))

    def sway(seed, amp):
        c = nd.new("ShaderNodeCombineXYZ")
        nd.set(c, "X", seed)
        nd.set(c, "Z", nd.math("SUBTRACT", nd.math("MULTIPLY", z, 48.0), nd.math("MULTIPLY", tm_, 5.0)))
        n = nd.noise(1.0, 2.0, 0.5, c.outputs[0])
        return nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), amp), nd.math("MULTIPLY", t, size))

    dx, dy = nd.math("ADD", x, sway(3.1, 0.030)), nd.math("ADD", y, sway(9.7, 0.022))
    r = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", dx, dx), nd.math("MULTIPLY", dy, dy)))
    tc = nd.math("MINIMUM", nd.math("MAXIMUM", t, 0.0), 1.0)
    prof = nd.math("MULTIPLY", nd.math("POWER", nd.math("ADD", tc, 0.04), 0.42), nd.math("POWER", nd.math("SUBTRACT", 1.0, tc), 0.85))
    q = nd.math("DIVIDE", r, nd.math("ADD", nd.math("MULTIPLY", nd.math("MULTIPLY", prof, size), width * 1.75), 1e-5))
    body = nd.ramp(q, [(0.10, e2f.gray(1)), (0.62, e2f.gray(0.50)), (1.0, e2f.gray(0))])
    low = nd.ramp(t, [(0.0, e2f.gray(0.10)), (0.30, e2f.gray(1.0)), (1.0, e2f.gray(0.75))])
    col = nd.ramp(q, [(0.0, e2f.rgba(1.0, 0.60, 0.16)), (0.6, e2f.rgba(1.0, 0.30, 0.030)), (1.0, e2f.rgba(1.0, 0.12, 0.008))])
    col = nd.mix(nd.ramp(t, [(0.03, e2f.gray(1)), (0.22, e2f.gray(0))]), col, e2f.rgba(0.10, 0.28, 1.0))
    st = nd.math("MULTIPLY", nd.math("MULTIPLY", body, low), nd.math("MULTIPLY", nd.math("GREATER_THAN", v, 0.001), 260.0))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", col)
    nd.set(em, "Strength", st)
    ab = nd.new("ShaderNodeVolumeAbsorption", inputs={"Color": e2f.rgba(1.0, 0.50, 0.12)})   # it tints what is behind it
    nd.set(ab, "Density", nd.math("MULTIPLY", st, 0.5))
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], ad.inputs[0])
    nd.l.new(ab.outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Volume"])
    return mat


# ----------------------------------------------------------------------------- swept wires and ribbons


def smooth(pts, n):
    """n+1 points at even spacing along a Catmull-Rom curve through pts."""
    p = [V(q) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    dense = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(24):
            t = k / 24
            dense.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    dense.append(p[-2])
    acc = [0.0]
    for a, b in zip(dense, dense[1:]):
        acc.append(acc[-1] + (b - a).length)
    out, j = [], 0
    for i in range(n + 1):
        s = acc[-1] * i / n
        while j < len(acc) - 2 and acc[j + 1] < s:
            j += 1
        f = (s - acc[j]) / max(1e-9, acc[j + 1] - acc[j])
        out.append(dense[j].lerp(dense[j + 1], min(1.0, max(0.0, f))))
    return out, acc[-1]


def _tube_verts(line, r, seg):
    verts, nrm = [], None
    for i, p in enumerate(line):
        t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        if nrm is None:
            nrm = t.orthogonal().normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bi = t.cross(nrm)
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg
            verts.append(p + r * (math.cos(a) * nrm + math.sin(a) * bi))
    return verts


def cloth_wire(name, poses, r, col, mat, parent=None, n=90, seg=12, keys=()):
    """A covered wire through points. `poses` = one list of points, or several (the first is the basis, the others
    become the shape keys named in `keys`)."""
    if not isinstance(poses[0][0], (list, tuple, Vector)):
        poses = [poses]
    lines = [smooth(p, n) for p in poses]
    verts = _tube_verts(lines[0][0], r, seg)
    w = seg + 1
    faces = [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(n) for k in range(seg)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    s, a = me.attributes.new("s", "FLOAT", "POINT"), me.attributes.new("a", "FLOAT", "POINT")
    s.data.foreach_set("value", [lines[0][1] * i / n for i in range(n + 1) for _ in range(w)])
    a.data.foreach_set("value", [2 * math.pi * k / seg for _ in range(n + 1) for k in range(w)])
    me.materials.append(mat)
    o = P(e2f.link(bpy.data.objects.new(name, me), col), parent)
    if len(poses) > 1:
        o.shape_key_add(name="Basis", from_mix=False)
        for kn, (ln, _) in zip(keys, lines[1:]):
            sk = o.shape_key_add(name=kn, from_mix=False)
            sk.data.foreach_set("co", [c for q in _tube_verts(ln, r, seg) for c in q])
            sk.value = 0.0
    return o


def ribbon(name, pts_xz, y, w, col, mat, parent=None, n=300, thick=0.00012):
    """A paper strip of width w along an (x, z) path in the plane y; attributes s (meters) and v (0..1 across,
    0 = the edge nearest the camera). Returns (object, points, length)."""
    line, length = smooth([(x, y, z) for x, z in pts_xz], n)
    me = bpy.data.meshes.new(name)
    m = 4
    verts = [(p.x, y - w / 2 + w * k / m, p.z) for p in line for k in range(m + 1)]
    faces = [(i * (m + 1) + k, i * (m + 1) + k + 1, (i + 1) * (m + 1) + k + 1, (i + 1) * (m + 1) + k) for i in range(n) for k in range(m)]
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    s, v = me.attributes.new("s", "FLOAT", "POINT"), me.attributes.new("v", "FLOAT", "POINT")
    s.data.foreach_set("value", [length * i / n for i in range(n + 1) for _ in range(m + 1)])
    v.data.foreach_set("value", [k / m for _ in range(n + 1) for k in range(m + 1)])
    me.materials.append(mat)
    return P(e2f.link(bpy.data.objects.new(name, me), col), parent), line, length


# ----------------------------------------------------------------------------- turned and cut parts


def turn(name, prof, loc, axis, col, mat, parent=None, seg=48, bevel=0.0):
    """A turned part: profile (x, r) along `axis` from `loc`."""
    p = list(prof)
    if p[0][1] > 1e-6:
        p = [(p[0][0], 0.0)] + p
    if p[-1][1] > 1e-6:
        p = p + [(p[-1][0], 0.0)]
    o = e2f.lathe(name, p, seg, col, [mat], bevel=bevel)
    o.location = loc
    o.rotation_euler = V(axis).to_track_quat("X", "Z").to_euler()
    return P(o, parent)


def pipe(name, prof, loc, axis, col, mat, parent=None, seg=64):
    """Like turn(), but the profile is a closed loop (a ring or a hollow tube)."""
    o = e2f.lathe(name, prof, seg, col, [mat])
    o.location = loc
    o.rotation_euler = V(axis).to_track_quat("X", "Z").to_euler()
    return P(o, parent)


def bar(name, a, b, w, t, col, mat, parent=None, bevel=0.0006, up="Z"):
    """A rectangular bar from a to b, w wide (its Y) and t thick (its Z)."""
    a, b = V(a), V(b)
    o = e2f.box(name, ((b - a).length, w, t), (a + b) / 2, col, mat, bevel=bevel)
    o.rotation_euler = (b - a).to_track_quat("X", up).to_euler()
    return P(o, parent)


def bx(name, size, loc, col, mat, parent=None, bevel=0.0008):
    return P(e2f.box(name, size, loc, col, mat, bevel=bevel), parent)


def star(name, r, depth, teeth, x0, x1, loc, axis, col, mat, parent=None, bevel=0.0, square=False):
    """A knurled knob or a gear: a toothed outline extruded along `axis`."""
    pts, n = [], teeth * (4 if square else 2)
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = (r if (i % 4) in (0, 1) else r - depth) if square else (r if i % 2 else r - depth)
        pts.append((rr * math.sin(a), rr * math.cos(a)))
    o = e2f.prism(name, pts, x0, x1, col, mat, bevel=bevel)
    o.location = loc
    o.rotation_euler = V(axis).to_track_quat("X", "Z").to_euler()
    return P(o, parent)


def xz_plate(name, pts, y0, y1, col, mat, parent=None, bevel=0.0005):
    """An (x, z) outline cut from sheet, from y0 to y1."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    return P(e2f._finish(name, bm, col, 40, bevel, [mat]), parent)


def screw(name, loc, axis, r, col, mat, parent=None, turn_deg=20.0):
    """A domed slotted screw head standing on a surface at loc, its axis pointing out."""
    h = r * 0.55
    e = e2f.empty(name, loc, col)
    e.empty_display_size = 0.002
    e.rotation_euler = V(axis).to_track_quat("X", "Z").to_euler()
    P(e, parent)
    turn(name + "_h", [(0, r), (h * 0.5, r * 0.97), (h * 0.85, r * 0.75), (h, r * 0.40)], (0, 0, 0), (1, 0, 0), col, mat, e, 24)
    s = bx(name + "_s", (h * 0.5, r * 1.75, r * 0.24), (h * 0.80, 0, 0), col, mats()["black"], e, 0)
    s.rotation_euler = (rad(turn_deg), 0, 0)
    return e


def post(name, loc, col, parent=None, size=1.0):
    """A brass binding post with a knurled nut; the wire goes in at z = +0.0085 x size. Returns that height."""
    m, k = mats(), size
    turn(name, [(0, 0.0052 * k), (0.0012 * k, 0.0052 * k), (0.0020 * k, 0.0034 * k), (0.0110 * k, 0.0034 * k), (0.0118 * k, 0.0018 * k), (0.0200 * k, 0.0018 * k), (0.0205 * k, 0.0012 * k)],
         loc, (0, 0, 1), col, m["brass"], parent, 28)
    star(name + "_nut", 0.0050 * k, 0.0005 * k, 26, 0.0122 * k, 0.0162 * k, loc, (0, 0, 1), col, m["brass"], parent)
    return loc[2] + 0.0085 * k


def coil(name, loc, axis, r, length, col, parent=None):
    """An electromagnet spool: ebonite cheeks, covered wire, an iron core showing at the far end."""
    m = mats()
    ch = 0.0028
    pipe_ = [(0, 0), (0, r), (ch, r), (ch, 0)]
    e = e2f.empty(name, loc, col)
    e.empty_display_size = 0.002
    e.rotation_euler = V(axis).to_track_quat("X", "Z").to_euler()
    P(e, parent)
    for i, x in enumerate((0, length - ch)):
        c = e2f.lathe(f"{name}_ch{i}", pipe_, 40, col, [m["ebonite"]], bevel=0.0004)
        c.location = (x, 0, 0)
        P(c, e)
    turn(name + "_wind", [(ch, r * 0.86), (length - ch, r * 0.86)], (0, 0, 0), (1, 0, 0), col, m["coil"], e, 40)
    turn(name + "_core", [(length - 0.001, r * 0.40), (length + 0.0022, r * 0.40), (length + 0.0026, r * 0.36)], (0, 0, 0), (1, 0, 0), col, m["iron"], e, 24)
    return e


def helix(name, r, wire_r, h, turns, loc, col, mat, parent=None):
    pts = [(r * math.cos(2 * math.pi * turns * i / (turns * 14)), r * math.sin(2 * math.pi * turns * i / (turns * 14)), h * i / (turns * 14)) for i in range(int(turns * 14) + 1)]
    o = tm.wire(name, pts, wire_r, col, mat, parent)
    o.location = loc
    return o


def ticks(name, n, r0, r1, col, mat, parent, x=0.0, w=0.00022, long_every=10, long=0.0):
    """Engraved graduations: flat strokes in the YZ plane at height x."""
    verts, faces = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        ra = r0 - (long if i % long_every == 0 else (long * 0.5 if i % (long_every // 2) == 0 else 0))
        c, s = math.cos(a), math.sin(a)
        k = len(verts)
        for rr, o in ((ra, -w), (r1, -w), (r1, w), (ra, w)):
            verts.append((x, rr * c - o * s, rr * s + o * c))
        faces.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    return P(e2f.link(bpy.data.objects.new(name, me), col), parent)


# ----------------------------------------------------------------------------- generated drawings (numpy)


def _image(name, arr):
    """A packed non-color image from an (h, w, 3) float array, row 0 at the bottom."""
    h, w, _ = arr.shape
    img = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(arr, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.pack()
    return img


def _blur(a, k):
    ker = np.hanning(2 * k + 3)[1:-1]
    ker /= ker.sum()
    a = np.apply_along_axis(lambda r: np.convolve(np.pad(r, k, "wrap"), ker, "valid"), 0, a)
    return np.apply_along_axis(lambda r: np.convolve(np.pad(r, k, "wrap"), ker, "valid"), 1, a)


class Sketch:
    """A square sheet, `span` mm wide and centered on 0, drawn on with a pencil. a = darkness 0..1."""

    def __init__(self, px, span, seed):
        self.n, self.span = px, span
        self.a = np.zeros((px, px), np.float32)
        g = np.random.default_rng(seed).random((512, 512))
        g = _blur(g, 1)
        g = (g - g.min()) / (g.max() - g.min())
        rep = int(np.ceil(px / 512))
        self.grain = np.tile(g, (rep, rep))[:px, :px].astype(np.float32)

    def win(self, x0, x1, y0, y1):
        k = self.n / self.span
        i0, i1 = int((x0 / self.span + 0.5) * self.n), int((x1 / self.span + 0.5) * self.n) + 2
        j0, j1 = int((y0 / self.span + 0.5) * self.n), int((y1 / self.span + 0.5) * self.n) + 2
        i0, j0, i1, j1 = max(0, i0), max(0, j0), min(self.n, i1), min(self.n, j1)
        if i1 <= i0 or j1 <= j0:
            return None
        X, Y = np.meshgrid((np.arange(i0, i1) + 0.5) / k - self.span / 2, (np.arange(j0, j1) + 0.5) / k - self.span / 2)
        return (slice(j0, j1), slice(i0, i1)), X, Y

    def lay(self, sl, cover, dark, solid=0.0):
        g = self.grain[sl]
        c = cover * dark * np.clip((0.35 + 0.65 * solid) + (1.25 - 1.05 * solid) * g, 0, 1.15)
        self.a[sl] = 1 - (1 - self.a[sl]) * (1 - np.clip(c, 0, 0.98))

    def stroke(self, p, q, w=0.16, dark=0.6, taper=True):
        (x0, y0), (x1, y1) = p, q
        z = self.win(min(x0, x1) - w, max(x0, x1) + w, min(y0, y1) - w, max(y0, y1) + w)
        if z is None:
            return
        sl, X, Y = z
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy + 1e-12
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0, 1)
        d = np.hypot(X - x0 - t * dx, Y - y0 - t * dy)
        ww = w * 0.5 * ((1 - 0.6 * t) if taper else 1.0)
        self.lay(sl, np.clip((ww - d) / (0.45 * w) + 0.5, 0, 1), dark * ((1 - 0.5 * t) if taper else 1.0))

    def path(self, pts, w=0.16, dark=0.6):
        for p, q in zip(pts, pts[1:]):
            self.stroke(p, q, w, dark, False)


def _blob(rnd, R, stretch, ang, wob):
    ks = [(k, rnd.uniform(0.3, 1.0) * wob / k ** 0.7, rnd.uniform(0, 6.28)) for k in range(2, 7)]
    ca, sa = math.cos(ang), math.sin(ang)

    def f(a, scale=1.0):
        r = R * scale * (1 + sum(m * math.cos(k * a + ph) for k, m, ph in ks))
        x, y = r * stretch * math.cos(a), r / stretch * math.sin(a)
        return x * ca - y * sa, x * sa + y * ca
    return f


# the drawn group in millimeters from the group's center: (x, y, umbra radius, stretch, angle, penumbra scale)
SPOTS = [(-6.3, 1.6, 2.7, 1.18, 0.5, 2.05), (5.6, -1.2, 2.35, 1.25, -0.4, 2.1), (-0.2, 5.6, 1.05, 1.2, 0.2, 2.0), (11.6, 3.4, 0.95, 1.3, 0.8, 1.9),
         (-12.4, -3.2, 0.80, 1.2, 1.2, 1.9), (0.6, -5.6, 0.70, 1.3, 0.1, 1.8), (-2.4, 0.4, 0.55, 1.5, 0.9, 1.0), (1.2, 1.7, 0.45, 1.3, 0.2, 1.0),
         (-9.0, 7.0, 0.38, 1.2, 0.3, 1.0), (8.2, 5.8, 0.42, 1.4, 1.0, 1.0), (13.4, -1.5, 0.35, 1.0, 0.0, 1.0), (-4.6, -5.4, 0.40, 1.2, 0.0, 1.0)]
# the two white patches: (center of the arc x, y, arc radius, from angle, to angle, half width)
FLARES = [(-4.7, -5.2, 5.0, 0.95, 1.95, 0.95), (5.0, 5.6, 4.7, 3.95, 5.00, 0.90)]


def _draw_group(sk, rnd, ox=0.0, oy=0.0, fine=True):
    for x, y, R, st, ang, pen in [(1.45 * a, 1.45 * b, 1.5 * c, d, e, f) for a, b, c, d, e, f in SPOTS]:
        x, y = x + ox, y + oy
        f = _blob(rnd, R, st, ang, 0.16)
        m = max(14, int(R * 26))
        poly = [f(2 * math.pi * i / 48) for i in range(48)]
        # the umbra: solid lead, laid on in many short strokes
        ext = R * 1.7
        z = sk.win(x - ext, x + ext, y - ext, y + ext)
        if z:
            sl, X, Y = z
            A = np.arctan2(Y - y, X - x)
            rr = np.hypot(X - x, Y - y)
            pa = np.array([math.atan2(q[1], q[0]) for q in poly])
            pr = np.array([math.hypot(*q) for q in poly])
            o = np.argsort(pa)
            edge = np.interp(A, pa[o], pr[o], period=2 * math.pi)
            sk.lay(sl, np.clip((edge - rr) / 0.14, 0, 1), 0.90, 0.85)
        for i in range(m):
            a = rnd.uniform(0, 6.28)
            px, py = f(a, rnd.uniform(0.3, 0.95))
            L, h = R * rnd.uniform(0.25, 0.6), 0.75 + rnd.uniform(-0.12, 0.12)
            sk.stroke((x + px - L * math.cos(h), y + py - L * math.sin(h)), (x + px + L * math.cos(h), y + py + L * math.sin(h)), 0.13, 0.55)
        if pen <= 1.0:
            continue
        # the penumbra: hatching that runs outward from the umbra, and a light outline
        g = _blob(rnd, R * pen, st * 0.95, ang, 0.10)
        n = int(R * pen * 34)
        for i in range(n):
            a = 2 * math.pi * (i + rnd.uniform(-0.4, 0.4)) / n
            p, q = f(a, 1.02), g(a, rnd.uniform(0.74, 1.0))
            sk.stroke((x + p[0], y + p[1]), (x + q[0], y + q[1]), rnd.uniform(0.13, 0.24), rnd.uniform(0.55, 0.92))
        for k in range(2):
            j = rnd.uniform(0.98, 1.02)
            pts = [g(2 * math.pi * i / 70, j + 0.012 * math.sin(i * 0.9 + k)) for i in range(71)]
            sk.path([(x + a_, y + b_) for a_, b_ in pts], 0.18, 0.60)


def _flare_mask(sk, ox=0.0, oy=0.0):
    out = np.zeros_like(sk.a)
    for cx, cy, R, a0, a1, w in [(1.45 * a, 1.45 * b, 1.45 * c, d, e, 1.55 * f) for a, b, c, d, e, f in FLARES]:
        z = sk.win(cx + ox - R - 3, cx + ox + R + 3, cy + oy - R - 3, cy + oy + R + 3)
        sl, X, Y = z
        A = np.mod(np.arctan2(Y - cy - oy, X - cx - ox), 2 * math.pi)
        t = np.clip((A - a0) / (a1 - a0), 0, 1)
        ac = a0 + t * (a1 - a0)
        d = np.hypot(X - cx - ox - R * np.cos(ac), Y - cy - oy - R * np.sin(ac))
        ww = w * (0.92 + 0.30 * np.cos((t - 0.15) * 2.2))
        out[sl] = np.maximum(out[sl], np.clip((ww - d) / 0.22 + 0.5, 0, 1))
    return out


DISK_R = 0.046              # the Sun's disk on the card, meters
SHEET = 0.140               # the card, meters square
GROUP = (-6.0, 6.0)         # the drawn group's center on the card, millimeters (right, up)
INSET = 54.0                # the fine picture's span, millimeters


def mat_card():
    """The projection card: paper, the Sun's disk as light on it, the pencil drawing, the two patches.
    Values: flare 0..1, sun 0..1 (the projected disk's light)."""
    rnd = random.Random(1859)
    whole = Sketch(2048, SHEET * 1000, 1)
    _draw_group(whole, random.Random(7), *GROUP)
    R = DISK_R * 1000
    whole.path([((R + 0.25) * math.cos(i / 180 * math.pi), (R + 0.25) * math.sin(i / 180 * math.pi)) for i in range(361)], 0.22, 0.42)
    for a in (rad(38), rad(128)):      # the crosswires, drawn through the center
        sk_c, sk_s = math.cos(a), math.sin(a)
        whole.stroke((-(R + 5) * sk_c, -(R + 5) * sk_s), ((R + 5) * sk_c, (R + 5) * sk_s), 0.17, 0.34, False)
    for _ in range(40):                # stray specks of lead
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0, 60)
        x, y = r * math.cos(a), r * math.sin(a)
        whole.stroke((x, y), (x + rnd.uniform(-0.3, 0.3), y + rnd.uniform(-0.3, 0.3)), 0.12, 0.25)
    fine = Sketch(2048, INSET, 2)
    _draw_group(fine, random.Random(7))
    for a in (rad(38), rad(128)):
        c, s = math.cos(a), math.sin(a)
        p = [(t * c - GROUP[0], t * s - GROUP[1]) for t in (-60, 60)]
        fine.stroke(p[0], p[1], 0.17, 0.34, False)
    img_w = _image("pd_sketch", np.dstack([1 - whole.a, _flare_mask(whole, *GROUP), np.zeros_like(whole.a)]))
    img_f = _image("pd_sketch_fine", np.dstack([1 - fine.a, _flare_mask(fine), np.zeros_like(fine.a)]))

    mat, nd, b = e2f.material("pd_card", Roughness=0.85)
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    y, z = sep.outputs["Y"], sep.outputs["Z"]

    def pic(img, cx, cy, span):
        c = nd.new("ShaderNodeCombineXYZ")
        nd.set(c, "X", nd.math("ADD", nd.math("DIVIDE", nd.math("SUBTRACT", y, cx), span), 0.5))
        nd.set(c, "Y", nd.math("ADD", nd.math("DIVIDE", nd.math("SUBTRACT", z, cy), span), 0.5))
        t = nd.new("ShaderNodeTexImage", interpolation="Cubic", extension="EXTEND")
        t.image = img
        nd.l.new(c.outputs[0], t.inputs["Vector"])
        s = nd.new("ShaderNodeSeparateColor")
        nd.l.new(t.outputs["Color"], s.inputs[0])
        return s.outputs["Red"], s.outputs["Green"]

    lead_w, flare_w = pic(img_w, 0.0, 0.0, SHEET)
    gx, gy, sp = GROUP[0] / 1000, GROUP[1] / 1000, INSET / 1000
    lead_f, flare_f = pic(img_f, gx, gy, sp)
    inside = nd.math("MULTIPLY", nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", y, gx)), sp * 0.49),
                     nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", z, gy)), sp * 0.49))
    lead, patch = nd.mixf(inside, lead_w, lead_f), nd.mixf(inside, flare_w, flare_f)
    v, sun = value_node(nd, "flare", 0.0), value_node(nd, "sun", 1.0)
    on = nd.math("MULTIPLY", patch, v)
    lead = nd.mixf(on, lead, 1.0)
    cloud = nd.noise(28.0, 5.0, 0.6, co)
    paper = nd.mix(nd.math("MULTIPLY", cloud, 0.35), e2f.rgba(0.36, 0.315, 0.235), e2f.rgba(0.29, 0.24, 0.165))
    nd.set(b, "Base Color", nd.mix(lead, e2f.rgba(0.022, 0.021, 0.022), paper))
    nd.set(b, "Normal", nd.bump(nd.noise(2200.0, 3.0, 0.6, co), strength=0.10, distance=0.0002))
    r = nd.math("DIVIDE", nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", y, y), nd.math("MULTIPLY", z, z))), DISK_R)
    limb = nd.math("ADD", 0.52, nd.math("MULTIPLY", 0.48, nd.math("SQRT", nd.math("MAXIMUM", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", r, r)), 0.0))))
    edge = nd.ramp(r, [(0.982, e2f.gray(1)), (0.9995, e2f.gray(0))])
    gran = nd.math("ADD", 0.95, nd.math("MULTIPLY", nd.noise(700.0, 3.0, 0.6, co), 0.10))
    disk = nd.math("MULTIPLY", nd.math("MULTIPLY", limb, edge), nd.math("MULTIPLY", gran, nd.math("MULTIPLY", sun, 1.9)))
    disk = nd.math("MULTIPLY", disk, nd.math("ADD", 0.05, nd.math("MULTIPLY", lead, 0.95)))
    nd.set(b, "Emission Color", nd.mix(on, e2f.rgba(1.0, 0.80, 0.46), e2f.rgba(0.95, 0.98, 1.0)))
    nd.set(b, "Emission Strength", nd.math("ADD", disk, nd.math("MULTIPLY", on, 9.0)))
    return mat


MORSE = {  # the American Morse code of 1859 (o = a gap inside the letter; the long L and zero are not needed)
    "A": ".-", "B": "-...", "E": ".", "H": "....", "I": "..", "N": "-.", "O": ".o.", "R": ".o..", "S": "...", "T": "-", "U": "..-", "W": ".--"}
UNIT = 0.00190              # one dot's length on the tape, meters
TAPE_W = 0.020


def morse_marks(text):
    """[(start, length)] in units, and the total length in units."""
    out, x = [], 0.0
    for ch in text:
        if ch == " ":
            x += 3
            continue
        for c in MORSE[ch]:
            if c == "o":
                x += 1.0
                continue
            n = 1.0 if c == "." else 3.0
            out.append((x, n))
            x += n + 1.0
        x += 2.0
    return out, x + 5.0


def mat_tape(text, blank=False, s_burn=0.05):
    """The paper tape: dots and dashes pressed into it by the register's point. Values: feed (meters of tape that
    have run out), scorch 0..1. s_burn = where on the ribbon it burns."""
    mat, nd, b = e2f.material("pd_tape_blank" if blank else "pd_tape", Roughness=0.80)
    s, v = attr(nd, "s"), attr(nd, "v")
    co = e2f.object_coords(nd)
    feed = value_node(nd, "feed", 0.0)
    m_ = nd.math("SUBTRACT", s, feed)
    comb = nd.new("ShaderNodeCombineXYZ")
    nd.set(comb, "X", m_)
    nd.set(comb, "Y", nd.math("MULTIPLY", v, TAPE_W))
    fib = nd.noise(1500.0, 3.0, 0.6, comb.outputs[0])
    cloud = nd.noise(60.0, 4.0, 0.6, comb.outputs[0])
    paper = nd.mix(nd.math("MULTIPLY", cloud, 0.4), e2f.rgba(0.60, 0.52, 0.37), e2f.rgba(0.44, 0.35, 0.21))
    height = nd.math("MULTIPLY", fib, 0.05)
    if not blank:
        marks, total = morse_marks(text)
        W, H = 8192, 128
        L = total * UNIT
        x = (np.arange(W) + 0.5) / W * total
        yy = ((np.arange(H) + 0.5) / H - 0.5) * TAPE_W / UNIT
        prof = np.zeros((H, W), np.float32)
        for a, n in marks:
            sel = (x > a - 1) & (x < a + n + 1)
            dx = np.maximum(np.maximum(a + 0.32 - x[sel], x[sel] - (a + n - 0.32)), 0)
            d = np.hypot(dx[None, :], yy[:, None])
            prof[:, sel] = np.maximum(prof[:, sel], np.clip((0.78 - d) / 0.45, 0, 1))
        prof = prof * prof * (3 - 2 * prof)
        img = _image("pd_morse", np.dstack([prof] * 3))
        c2 = nd.new("ShaderNodeCombineXYZ")
        nd.set(c2, "X", nd.math("DIVIDE", nd.math("MULTIPLY", m_, -1.0), L))
        nd.set(c2, "Y", v)
        t = nd.new("ShaderNodeTexImage", interpolation="Cubic", extension="REPEAT")
        t.image = img
        nd.l.new(c2.outputs[0], t.inputs["Vector"])
        mk = t.outputs["Color"]
        height = nd.math("SUBTRACT", height, mk)
        paper = nd.mix(nd.math("MULTIPLY", mk, 0.55), paper, e2f.rgba(0.13, 0.095, 0.055))
        mat["message_length"] = L
    # the burn
    sc = value_node(nd, "scorch", 0.0)
    ragged = nd.math("SUBTRACT", nd.noise(210.0, 5.0, 0.65, co), 0.5)
    dist = nd.math("ADD", nd.math("ABSOLUTE", nd.math("SUBTRACT", s, s_burn)), nd.math("MULTIPLY", ragged, 0.022))
    dist = nd.math("ADD", dist, nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", v, 0.35)), 0.007))
    heat = nd.math("SUBTRACT", nd.math("MULTIPLY", sc, 0.045), dist)       # > 0 inside the browned area (meters)
    k = nd.math("MULTIPLY", heat, 1 / 0.045)
    brown = nd.ramp(k, [(0.0, e2f.gray(0)), (0.22, e2f.gray(1))])
    burnt = nd.ramp(k, [(0.0, e2f.rgba(0.50, 0.38, 0.21)), (0.16, e2f.rgba(0.27, 0.13, 0.040)), (0.34, e2f.rgba(0.070, 0.028, 0.010)), (0.50, e2f.rgba(0.010, 0.008, 0.007))])
    nd.set(b, "Base Color", nd.mix(brown, paper, burnt))
    nd.set(b, "Normal", nd.bump(height, strength=0.9, distance=0.0005))
    if not blank:
        nd.set(b, "Emission Color", e2f.rgba(1.0, 0.20, 0.025))
        rim = nd.ramp(k, [(0.60, e2f.gray(0)), (0.655, e2f.gray(1)), (0.70, e2f.gray(1))])
        nd.set(b, "Emission Strength", nd.math("MULTIPLY", rim, nd.math("MULTIPLY", nd.noise(500.0, 2.0, 0.5, co), 5.0)))
        out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
        tr = nd.new("ShaderNodeBsdfTransparent")
        mx = nd.new("ShaderNodeMixShader")
        nd.l.new(nd.math("GREATER_THAN", k, 0.70), mx.inputs[0])
        nd.l.new(b.outputs[0], mx.inputs[1])
        nd.l.new(tr.outputs[0], mx.inputs[2])
        nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


# ----------------------------------------------------------------------------- sparks and smoke


def bolt(rnd, a, b, rough=0.16, levels=5, bow=None):
    """A lightning path from a to b by midpoint displacement (2**levels + 1 points); bow = a vector the middle leans to."""
    pts = [V(a), V(b)]
    first = True
    for _ in range(levels):
        out = [pts[0]]
        for p, q in zip(pts, pts[1:]):
            L = (q - p).length
            j = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))) * L * rough
            mid = (p + q) / 2 + j + (V(bow) if first and bow is not None else V((0, 0, 0)))
            first = False
            out += [mid, q]
        pts = out
    return pts


def branches(rnd, pts, n, reach, rough=0.2, down=0.0, floor=0.0):
    """Dead-end forks off a path: [(points, thickness)], each with a finer fork of its own now and then."""
    out = []
    for _ in range(n):
        i = rnd.randint(3, len(pts) - 5)
        t = (pts[i + 2] - pts[i - 2]).normalized()
        d = (t * rnd.uniform(0.2, 0.9) + V((rnd.gauss(0, 1), -abs(rnd.gauss(0, 0.6)), rnd.gauss(0, 1) - down)) * 0.65).normalized()
        L = reach * rnd.uniform(0.35, 1.0)
        fork = bolt(rnd, pts[i], pts[i] + d * L, rough, 4)
        cut = next((i for i, q in enumerate(fork) if q.z < floor), len(fork))     # none of it goes into the metal
        if cut < 12:
            continue
        fork = fork[:cut]
        out.append((fork, 0.55))
        if rnd.random() < 0.6:
            j = rnd.randint(4, 10)
            e = (d + V((rnd.gauss(0, 1), rnd.gauss(0, 0.5), rnd.gauss(0, 1))) * 0.7).normalized()
            out.append((bolt(rnd, fork[j], fork[j] + e * L * 0.45, rough, 3), 0.32))
    return out


def lines(name, paths, r, col, mat, parent=None, taper=True, res=1):
    """Many thin round lines in one curve object: paths = [(points, thickness factor)]; a fork thins to its tip."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = r, res
    cu.use_fill_caps = True
    for pts, k in paths:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, (p, co) in enumerate(zip(sp.points, pts)):
            p.co = (*co, 1.0)
            p.radius = k * ((1.0 - 0.75 * i / (len(pts) - 1)) if taper and k < 0.9 else 1.0)
    cu.materials.append(mat)
    o = P(e2f.link(bpy.data.objects.new(name, cu), col), parent)
    o.visible_diffuse = o.visible_shadow = False
    return o


def mat_smoke(height=0.150):
    """A thin wisp rising from the box's foot (object origin). Values: smoke 0..1, smoke_time (seconds). It dims and
    grays what is behind it and carries a little light of its own, so it costs no scattering noise."""
    mat = bpy.data.materials.new("pd_smoke")
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    nd.n.remove(next(n for n in nd.n if n.type == "BSDF_PRINCIPLED"))
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    v, tm_ = value_node(nd, "smoke", 0.0), value_node(nd, "smoke_time", 0.0)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    x, y, z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    t = nd.math("DIVIDE", z, height, clamp=True)
    rise = nd.math("SUBTRACT", z, nd.math("MULTIPLY", tm_, 0.055))

    def field(seed, sx, sz, detail):
        c = nd.new("ShaderNodeCombineXYZ")
        nd.set(c, "X", nd.math("ADD", nd.math("MULTIPLY", x, sx), seed))
        nd.set(c, "Y", nd.math("MULTIPLY", y, sx))
        nd.set(c, "Z", nd.math("MULTIPLY", rise, sz))
        return nd.math("SUBTRACT", nd.noise(1.0, detail, 0.55, c.outputs[0]), 0.5)

    lean = nd.math("MULTIPLY", nd.math("POWER", t, 0.8), 0.075)
    dx = nd.math("ADD", x, nd.math("MULTIPLY", field(1.7, 6.0, 26.0, 1.0), lean))
    dy = nd.math("ADD", y, nd.math("MULTIPLY", field(8.3, 6.0, 22.0, 1.0), nd.math("MULTIPLY", lean, 0.7)))
    # two strands that wind round each other and spread
    wide = nd.math("ADD", 0.0022, nd.math("MULTIPLY", t, 0.0095))
    dens = 0.0
    for sg in (-1, 1):
        off = nd.math("MULTIPLY", nd.math("SINE", nd.math("ADD", nd.math("MULTIPLY", rise, 95.0), 1.6 * sg)), nd.math("MULTIPLY", t, 0.008))
        ex = nd.math("ADD", dx, off)
        q = nd.math("DIVIDE", nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", ex, ex), nd.math("MULTIPLY", dy, dy))), wide)
        dens = nd.math("ADD", nd.ramp(q, [(0.10, e2f.gray(1)), (1.0, e2f.gray(0))]), dens)
    curl = nd.math("MAXIMUM", nd.math("ADD", 0.55, nd.math("MULTIPLY", field(4.0, 210.0, 120.0, 3.0), 3.0)), 0.0)
    fade = nd.ramp(t, [(0.0, e2f.gray(0.5)), (0.10, e2f.gray(1)), (0.55, e2f.gray(0.55)), (0.97, e2f.gray(0))])
    dens = nd.math("MULTIPLY", nd.math("MULTIPLY", dens, curl), nd.math("MULTIPLY", fade, nd.math("MULTIPLY", v, 170.0)))
    ab = nd.new("ShaderNodeVolumeAbsorption", inputs={"Color": e2f.gray(0.0)})
    nd.set(ab, "Density", dens)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(0.80, 0.83, 0.90)})
    nd.set(em, "Strength", nd.math("MULTIPLY", dens, 0.30))
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(ab.outputs[0], ad.inputs[0])
    nd.l.new(em.outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Volume"])
    return mat
