"""New Glenn (video 18), set ENGINE: mesh and material helpers, the valve, the paper tags and the small props.

The set itself (workshop, engine, plume, cluster, states and views) is in engine.py, which has the build and render
commands. Everything here is our own generic design. Sizes are in meters.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import e2f  # noqa: E402

PI = math.pi


# ----------------------------------------------------------------------------- geometry helpers


def frame(axis, ref=None):
    """Two unit vectors across `axis` and the axis itself. `ref` picks where angle 0 points."""
    z = Vector(axis).normalized()
    if ref is None:
        ref = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
    ref = Vector(ref)
    x = (ref - z * ref.dot(z)).normalized()
    return x, z.cross(x), z


def fillet(pts, rb=0.12, n=7):
    """Round the corners of a polyline (rb = how far from the corner the bend starts)."""
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        d0, d1 = p0 - p1, p2 - p1
        r = min(rb, d0.length * 0.45, d1.length * 0.45)
        a, b = p1 + d0.normalized() * r, p1 + d1.normalized() * r
        for k in range(n + 1):
            t = k / n
            out.append((1 - t) ** 2 * a + 2 * (1 - t) * t * p1 + t * t * b)
    out.append(pts[-1])
    return out


def circle(center, radius, axis=(0, 0, 1), n=64, ref=None, a0=0.0):
    """A closed ring of points (the first one repeated at the end)."""
    x, y, _ = frame(axis, ref)
    c = Vector(center)
    return [c + (x * math.cos(a0 + 2 * PI * k / n) + y * math.sin(a0 + 2 * PI * k / n)) * radius for k in range(n + 1)]


def path_frames(pts):
    """Points, tangents and a twist-free pair of cross vectors along a polyline."""
    P = [Vector(pts[0])]
    for p in pts[1:]:
        if (Vector(p) - P[-1]).length > 1e-6:
            P.append(Vector(p))
    T = []
    for i in range(len(P)):
        if i == 0:
            t = P[1] - P[0]
        elif i == len(P) - 1:
            t = P[-1] - P[-2]
        else:
            t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
        T.append(t.normalized())
    x, y, _ = frame(T[0])
    F = [(x, y)]
    for i in range(1, len(P)):
        q = T[i - 1].rotation_difference(T[i])
        F.append((q @ F[-1][0], q @ F[-1][1]))
    return P, T, F


class Parts:
    """Collects geometry into one mesh per material key; finish() turns each into an object."""

    def __init__(self):
        self.bms = {}

    def bm(self, key):
        if key not in self.bms:
            self.bms[key] = bmesh.new()
        return self.bms[key]

    def lathe(self, key, prof, origin=(0, 0, 0), axis=(0, 0, 1), seg=48, ref=None, a0=0.0, a1=360.0, cap_key=None, closed=True):
        """Revolve a profile of (height along axis, radius), closed unless closed=False. a0..a1 < 360 leaves a
        cut-open wedge with flat cut faces."""
        bm = self.bm(key)
        x, y, z = frame(axis, ref)
        o = Vector(origin)
        full = abs((a1 - a0) - 360.0) < 1e-6
        n = seg if full else seg + 1

        def at(h, r, t):
            return o + z * h + (x * math.cos(t) + y * math.sin(t)) * r

        rings = []
        for h, r in prof:
            if r <= 1e-6:
                rings.append([bm.verts.new(o + z * h)])
            else:
                rings.append([bm.verts.new(at(h, r, math.radians(a0 + (a1 - a0) * k / seg))) for k in range(n)])
        m = len(prof)
        for i in range(m if closed else m - 1):
            a, b = rings[i], rings[(i + 1) % m]
            if len(a) == 1 and len(b) == 1:
                continue
            for k in range(seg):
                k2 = (k + 1) % n
                if len(a) == 1:
                    bm.faces.new((a[0], b[k], b[k2]))
                elif len(b) == 1:
                    bm.faces.new((a[k], b[0], a[k2]))
                else:
                    bm.faces.new((a[k], b[k], b[k2], a[k2]))
        if not full and closed:
            cb = self.bm(cap_key or key)
            for t in (math.radians(a0), math.radians(a1)):
                vs = [cb.verts.new(at(h, r, t)) for h, r in prof]
                cb.faces.new(vs)

    def cyl(self, key, a, b, r, seg=20, r2=None):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        self.lathe(key, [(0, 0), (0, r), (L, r if r2 is None else r2), (L, 0)], a, b - a, seg)

    def sphere(self, key, c, r, seg=24, squash=(1, 1)):
        n = max(6, seg // 2)
        prof = [(-r * math.cos(PI * k / n) * squash[0], r * math.sin(PI * k / n) * squash[1]) for k in range(n + 1)]
        self.lathe(key, prof, c, (0, 0, 1), seg)

    def torus(self, key, center, axis, R, r, seg=64, tseg=12):
        self.lathe(key, [(r * math.sin(2 * PI * k / tseg), R + r * math.cos(2 * PI * k / tseg)) for k in range(tseg)], center, axis, seg)

    def bolts(self, key, center, axis, R, n, size=0.012, h=0.02, ref=None, a0=0.0, a1=360.0, phase=0.5):
        """A ring of hex bolt heads sticking out `h` on both sides of the plane at `center`."""
        x, y, z = frame(axis, ref)
        c = Vector(center)
        for k in range(n):
            t = 360.0 * (k + phase) / n
            if not (a0 - 1e-6 <= t <= a1 + 1e-6) and not (a0 - 1e-6 <= t + 360 <= a1 + 1e-6):
                continue
            p = c + (x * math.cos(math.radians(t)) + y * math.sin(math.radians(t))) * R
            self.cyl(key, p - z * h, p + z * h, size, 6)

    def flange(self, key, center, axis, r_pipe, w=0.045, t=0.022, nb=10, bolt_key="bolt"):
        """A bolted pipe joint: two discs with a hairline gap and a ring of bolts."""
        c, z = Vector(center), Vector(axis).normalized()
        for s in (-1, 1):
            self.lathe(key, [(0.002, r_pipe * 0.97), (0.002, r_pipe + w), (t, r_pipe + w), (t, r_pipe * 0.97)], c, z * s, 40)
        self.bolts(bolt_key, c, z, r_pipe + w * 0.52, nb, size=min(0.016, w * 0.30), h=t + min(0.014, w * 0.28))

    def sweep(self, key, pts, r, seg=16, caps=True):
        bm = self.bm(key)
        P, _, F = path_frames(pts)
        rings = [[bm.verts.new(p + (x * math.cos(2 * PI * k / seg) + y * math.sin(2 * PI * k / seg)) * r) for k in range(seg)] for p, (x, y) in zip(P, F)]
        for a, b in zip(rings, rings[1:]):
            for k in range(seg):
                k2 = (k + 1) % seg
                bm.faces.new((a[k], b[k], b[k2], a[k2]))
        if caps:
            bm.faces.new(rings[0])
            bm.faces.new(list(reversed(rings[-1])))

    def pipe(self, key, pts, r, rb=0.12, seg=20, flanges=(), fw=None, flange_key="steel"):
        """A pipe with rounded bends; `flanges` lists distances (0..1 along the straight polyline) for bolted joints."""
        pts = [Vector(p) for p in pts]
        self.sweep(key, fillet(pts, rb), r, seg)
        segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
        total = sum(s[2] for s in segs)
        for f in flanges:
            d = f * total
            for a, b, L in segs:
                if d <= L + 1e-9:
                    self.flange(flange_key, a + (b - a) * (d / L), b - a, r, w=fw or max(0.028, r * 0.5), nb=max(6, int(r * 110)))
                    break
                d -= L

    def box(self, key, size, loc, rot=None):
        bm = self.bm(key)
        R = rot if isinstance(rot, Matrix) else (Euler(rot).to_matrix() if rot else Matrix.Identity(3))
        c = Vector(loc)
        v = [bm.verts.new(c + R @ Vector((sx * size[0] / 2, sy * size[1] / 2, sz * size[2] / 2))) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([v[i] for i in f])

    def beam(self, key, a, b, w, w2=None):
        """A rectangular bar from a to b (w wide, w2 deep)."""
        bm = self.bm(key)
        a, b = Vector(a), Vector(b)
        z = (b - a).normalized()
        up = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
        x = z.cross(up).normalized()
        y = z.cross(x).normalized() * ((w2 or w) / 2)
        x = x * (w / 2)
        v = [bm.verts.new(p + sx * x + sy * y) for p in (a, b) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([v[i] for i in f])

    def finish(self, name, col, M, parent=None, smooth=40, bevel=None):
        out = {}
        for key, bm in self.bms.items():
            o = e2f._finish(f"{name}_{key}", bm, col, smooth, (bevel or {}).get(key, 0.0), [M[key]])
            if parent is not None:
                o.parent = parent
            out[key] = o
        self.bms = {}
        return out


def flow_tube(name, pts, r, col, mat, seg=10, parent=None, u0=0.0):
    """A glowing tube whose UV.x is the distance along the path in meters, so mat_flow can run beads along it."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    P, _, F = path_frames(pts)
    arc = [u0]
    for a, b in zip(P, P[1:]):
        arc.append(arc[-1] + (b - a).length)
    rings = [[bm.verts.new(p + (x * math.cos(2 * PI * k / seg) + y * math.sin(2 * PI * k / seg)) * r) for k in range(seg)] for p, (x, y) in zip(P, F)]
    for i in range(len(P) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(seg):
            k2 = (k + 1) % seg
            f = bm.faces.new((a[k], b[k], b[k2], a[k2]))
            for loop, u in zip(f.loops, (arc[i], arc[i + 1], arc[i + 1], arc[i])):
                loop[uv].uv = (u, 0.5)
    for ring, u in ((rings[0], arc[0]), (list(reversed(rings[-1])), arc[-1])):
        f = bm.faces.new(ring)
        for loop in f.loops:
            loop[uv].uv = (u, 0.5)
    o = e2f._finish(name, bm, col, 60, 0.0, [mat])
    if parent is not None:
        o.parent = parent
    return o


def point_light(name, loc, power, color=(1, 1, 1), radius=0.1, col=None, parent=None):
    li = bpy.data.lights.new(name, "POINT")
    li.energy = power
    li.color = color
    li.shadow_soft_size = radius
    o = bpy.data.objects.new(name, li)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return e2f.link(o, col)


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


def axis_lathe(name, prof, col, mats, loc=(0, 0, 0), up=True, segments=96, edge_mats=None, parent=None):
    """e2f.lathe stood on end: the profile's x runs up (or down, for a plume) the world Z axis."""
    o = e2f.lathe(name, prof, segments, col, mats, edge_mats)
    o.rotation_euler = (0, -PI / 2 if up else PI / 2, 0)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


# ----------------------------------------------------------------------------- materials


def _output(nd):
    return next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")


def _value(nd, name, value):
    v = nd.new("ShaderNodeValue")
    v.name = v.label = name
    v.outputs[0].default_value = value
    return v.outputs[0]


def mat_cast(name, color, rough=0.5):
    """Cast or forged metal: a little mottled, fine grain."""
    mat, nd, bsdf = e2f.material(name, Metallic=1.0)
    n = nd.noise(9.0, 6.0, 0.6)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", n, 0.55), e2f.rgba(*color), e2f.rgba(*(c * 0.55 for c in color))))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 0.22)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(260.0, 3.0), strength=0.12, distance=0.0015))
    return mat


def mat_heat(name, rough=0.4):
    """Hot-section alloy with heat tint: straw, purple and blue patches."""
    mat, nd, bsdf = e2f.material(name, Metallic=1.0)
    n = nd.noise(3.5, 5.0, 0.6)
    col = nd.ramp(n, [(0.30, e2f.rgba(0.13, 0.11, 0.10)), (0.45, e2f.rgba(0.36, 0.23, 0.10)), (0.58, e2f.rgba(0.20, 0.13, 0.22)), (0.72, e2f.rgba(0.10, 0.14, 0.26))])
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(11.0, 5.0), 0.5), 0.2)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(300.0, 3.0), strength=0.08, distance=0.001))
    return mat


def mat_ribbed(name, color, ribs=200, rough=0.33, bump=0.55):
    """Nozzle wall made of brazed cooling tubes: fine ribs running along the axis (object X), with heat discoloring."""
    mat, nd, bsdf = e2f.material(name, Metallic=1.0)
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    ang = nd.math("ARCTAN2", sep.outputs["Y"], sep.outputs["Z"])
    rib = nd.math("ABSOLUTE", nd.math("SINE", nd.math("MULTIPLY", ang, ribs / 2)))
    n = nd.noise(2.6, 6.0, 0.62, co)
    bands = nd.noise(1.2, 3.0, 0.5, nd.new("ShaderNodeCombineXYZ", inputs={"X": nd.math("MULTIPLY", sep.outputs["X"], 6.0)}).outputs[0])
    dark = e2f.rgba(*(c * 0.45 for c in color))
    base = nd.mix(nd.math("MULTIPLY", n, 0.6), e2f.rgba(*color), dark)
    base = nd.mix(nd.math("MULTIPLY", bands, 0.25), base, e2f.rgba(color[0] * 0.5, color[1] * 0.45, color[2] * 0.6))
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, rib), 0.35), base, dark))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 0.18)))
    nd.set(bsdf, "Normal", nd.bump(rib, strength=bump, distance=0.004))
    return mat


def mat_struct(name, color, rough=0.5):
    """Painted structural steel for big frames: even paint with slow grime and thin bare edges (mat_paint's worn
    patches are sized for small parts and read as camouflage on a 6 m frame)."""
    mat, nd, bsdf = e2f.material(name)
    grime = nd.noise(0.9, 7.0, 0.6)
    streak = nd.noise(14.0, 4.0, 0.6)
    painted = nd.mix(nd.math("MULTIPLY", grime, 0.45), e2f.rgba(*color), e2f.rgba(*(c * 0.45 for c in color)))
    nd.set(bsdf, "Base Color", painted)
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", streak, 0.5), 0.2)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(160.0, 3.0), strength=0.05, distance=0.001))
    return mat


def mat_dusty(name, color, rough=0.5, metallic=1.0, dust=0.8):
    """Old hardware under dust: surfaces that face up are gray and matte."""
    mat, nd, bsdf = e2f.material(name)
    geo = nd.new("ShaderNodeNewGeometry")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(geo.outputs["Normal"], sep.inputs[0])
    n = nd.noise(5.0, 6.0, 0.65)
    mask = nd.math("MULTIPLY", nd.math("ADD", nd.math("MULTIPLY", sep.outputs["Z"], 0.75), nd.math("SUBTRACT", nd.math("MULTIPLY", n, 0.9), 0.15)), dust * 1.5, clamp=True)
    nd.set(bsdf, "Base Color", nd.mix(mask, e2f.rgba(*color), e2f.rgba(0.15, 0.135, 0.115)))
    nd.set(bsdf, "Metallic", nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, mask), metallic))
    nd.set(bsdf, "Roughness", nd.mixf(mask, rough, 0.93))
    return mat


def ghostable(mat, glass=0.0, tint=(0.62, 0.82, 1.0), rim=0.55, glow=0.35):
    """Add a see-through 'glass shell' look to a material, mixed in by a Value node named "glass" (0 = solid, 1 = glass).

    The glass does not bend light (so what is inside stays readable): it is clear face-on and reflective at grazing angles.
    """
    nd = e2f.Nodes(mat.node_tree)
    out = _output(nd)
    src = out.inputs["Surface"].links[0].from_socket
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    facing = lw.outputs["Facing"]
    transp = nd.new("ShaderNodeBsdfTransparent", inputs={"Color": (0.93, 0.96, 1.0, 1)})
    gloss = nd.new("ShaderNodeBsdfGlossy", inputs={"Color": e2f.rgba(*tint), "Roughness": 0.10})
    m1 = nd.new("ShaderNodeMixShader")
    nd.set(m1, 0, nd.math("ADD", 0.035, nd.math("MULTIPLY", nd.math("POWER", facing, 2.2), rim), clamp=True))
    nd.l.new(transp.outputs[0], m1.inputs[1])
    nd.l.new(gloss.outputs[0], m1.inputs[2])
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*tint)})
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("POWER", facing, 3.0), glow))
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(m1.outputs[0], add.inputs[0])
    nd.l.new(em.outputs[0], add.inputs[1])
    m2 = nd.new("ShaderNodeMixShader")
    nd.l.new(_value(nd, "glass", glass), m2.inputs[0])
    nd.l.new(src, m2.inputs[1])
    nd.l.new(add.outputs[0], m2.inputs[2])
    nd.l.new(m2.outputs[0], out.inputs["Surface"])
    return mat


def frostable(mat, frost=0.0, scale=22.0, creep=None):
    """Add hoarfrost to a material, grown by a Value node named "frost" (0 = bare, 1 = white all over).

    creep = (axis, start, length) in object coordinates makes the frost advance along that axis as the value rises.
    """
    nd = e2f.Nodes(mat.node_tree)
    out = _output(nd)
    src = out.inputs["Surface"].links[0].from_socket
    co = e2f.object_coords(nd)
    n = nd.noise(scale, 5.0, 0.65, co)
    grain = nd.noise(scale * 14, 3.0, 0.6, co)
    val = _value(nd, "frost", frost)
    level = nd.math("MULTIPLY", val, 1.7)
    if creep:
        axis, start, length = creep
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(co, sep.inputs[0])
        g = nd.math("DIVIDE", nd.math("ABSOLUTE", nd.math("SUBTRACT", sep.outputs[axis], start)), length)
        level = nd.math("SUBTRACT", nd.math("MULTIPLY", val, 2.0), g)
    mask = nd.math("MULTIPLY", nd.math("SUBTRACT", level, nd.math("MULTIPLY", n, 0.7)), 5.0, clamp=True)
    ice = nd.new("ShaderNodeBsdfPrincipled")
    nd.set(ice, "Base Color", nd.mix(grain, e2f.rgba(0.50, 0.58, 0.68), e2f.rgba(0.84, 0.88, 0.92)))
    nd.set(ice, "Roughness", nd.mixf(grain, 0.35, 0.85))
    nd.set(ice, "Normal", nd.bump(nd.math("ADD", grain, nd.math("MULTIPLY", n, 0.6)), strength=0.9, distance=0.004))
    m = nd.new("ShaderNodeMixShader")
    nd.l.new(mask, m.inputs[0])
    nd.l.new(src, m.inputs[1])
    nd.l.new(ice.outputs[0], m.inputs[2])
    nd.l.new(m.outputs[0], out.inputs["Surface"])
    return mat


def mat_flow(name, color, base=0.7, peak=5.0, spacing=0.22, bead=0.42, hot=(1.0, 1.0, 1.0), whiten=0.22):
    """A glowing stream with brighter beads running along it. Keyframe the Value node "phase" (meters) to move them."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = _output(nd)
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["UV"], sep.inputs[0])
    t = nd.math("FRACT", nd.math("DIVIDE", nd.math("SUBTRACT", sep.outputs["X"], _value(nd, "phase", 0.0)), spacing))
    d = nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", t, 0.5)), 2.0)
    mr = nd.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP", inputs={"From Min": 0.0, "From Max": bead, "To Min": 1.0, "To Max": 0.0})
    nd.l.new(d, mr.inputs["Value"])
    b = mr.outputs[0]
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", nd.mix(nd.math("MULTIPLY", b, whiten), e2f.rgba(*color), e2f.rgba(*hot)))
    power = _value(nd, "power", 1.0)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})          # dimmer toward the edges, so the stream looks round
    limb = nd.math("ADD", 0.30, nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 1.3), 0.70))
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("ADD", base, nd.math("MULTIPLY", b, peak)), power), limb))
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    return mat


def mat_flame(name, color, strength, length=1.0, face_pow=2.0, fade=(0.0, 1.0), tip=None, radial=None):
    """See-through glow for flames and jets (adds light, hides nothing). Brightest where you look through the most
    flame; fades along object X over `length`, and with radial=R also away from the X axis (bright middle, dark at
    radius R: for looking straight up a nozzle). The Value node "power" scales it."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = _output(nd)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    core = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), face_pow)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    t = nd.math("DIVIDE", sep.outputs["X"], length)
    axial = nd.ramp(t, [(fade[0], e2f.gray(1)), (fade[1], e2f.gray(0))])
    if radial:
        r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep.outputs["Y"], 2.0), nd.math("POWER", sep.outputs["Z"], 2.0)))
        axial = nd.math("MULTIPLY", axial, nd.math("POWER", nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", r, radial), clamp=True), 2.2))
    s = nd.math("MULTIPLY", nd.math("MULTIPLY", core, axial), nd.math("MULTIPLY", _value(nd, "power", 1.0), strength))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", nd.mix(t, e2f.rgba(*color), e2f.rgba(*tip)) if tip else e2f.rgba(*color))
    nd.set(em, "Strength", s)
    tr = nd.new("ShaderNodeBsdfTransparent")
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(tr.outputs[0], add.inputs[0])
    nd.l.new(em.outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], out.inputs["Surface"])
    return mat


def mat_wood(name, color=(0.060, 0.040, 0.026)):
    """A dark, oiled workbench top: long grain along X, a few lighter scuffs."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.2, 22.0, 22.0)
    nd.l.new(co, mp.inputs["Vector"])
    grain = nd.noise(6.0, 7.0, 0.65, mp.outputs[0])
    scuff = nd.ramp(nd.noise(9.0, 6.0, 0.7, co), [(0.62, e2f.gray(0)), (0.78, e2f.gray(1))])
    base = nd.mix(grain, e2f.rgba(*(c * 0.55 for c in color)), e2f.rgba(*(c * 1.5 for c in color)))
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", scuff, 0.35), base, e2f.rgba(0.16, 0.13, 0.10)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.38, nd.math("MULTIPLY", grain, 0.3)))
    nd.set(bsdf, "Normal", nd.bump(grain, strength=0.15, distance=0.002))
    return mat


def mat_vapor(name="vapor", density=0.5):
    """Soft white puffs of cold vapor: opaque in the middle, gone at the edges."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = _output(nd)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    a = nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 2.5), density, clamp=True)
    a = nd.math("MULTIPLY", a, nd.ramp(nd.noise(14.0, 4.0, 0.6), [(0.25, e2f.gray(0.3)), (0.7, e2f.gray(1))]))
    tr = nd.new("ShaderNodeBsdfTransparent")
    di = nd.new("ShaderNodeBsdfDiffuse", inputs={"Color": (0.9, 0.93, 0.97, 1)})
    em = nd.new("ShaderNodeEmission", inputs={"Color": (0.8, 0.88, 1.0, 1), "Strength": 0.25})
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(di.outputs[0], add.inputs[0])
    nd.l.new(em.outputs[0], add.inputs[1])
    m = nd.new("ShaderNodeMixShader")
    nd.l.new(a, m.inputs[0])
    nd.l.new(tr.outputs[0], m.inputs[1])
    nd.l.new(add.outputs[0], m.inputs[2])
    nd.l.new(m.outputs[0], out.inputs["Surface"])
    return mat


# ----------------------------------------------------------------------------- paper tags


def paper_tag(name, lines, col, loc, yaw=0.0, tilt=(0.0, 0.0), w=0.20, h=0.115, paper=(0.55, 0.42, 0.22), string_to=None, parent=None):
    """A paper tag with an eyelet and a string, hanging from `loc` (the top middle of the card).

    The printed side faces +X at yaw 0 (so yaw -90 faces the -Y camera side). lines = [(text, size, z below the top,
    ink color or None)]; string_to is where the string is tied, in the tag's own coordinates.
    """
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw))
    if parent is not None:
        root.parent = parent
    card_mat = e2f.mat_plain(name + "_paper", paper, rough=0.8)
    c = min(0.022, w * 0.12)
    outline = [(-w / 2, -h), (w / 2, -h), (w / 2, -c), (w / 2 - c, 0.0), (-w / 2 + c, 0.0), (-w / 2, -c)]
    card = e2f.prism(name + "_card", outline, -0.0007, 0.0007, col, card_mat, bevel=0)
    card.parent = root
    eye_z = -0.016
    eye = e2f.lathe(name + "_eyelet", [(0.0, 0.0045), (0.0, 0.009), (0.0022, 0.009), (0.0022, 0.0045)], 20, col, [e2f.mat_metal(name + "_brass", (0.55, 0.42, 0.18), rough=0.3, aniso=0.0)])
    eye.parent = root
    eye.location = (0.0, 0, eye_z)
    for i, (body, size, z, ink) in enumerate(lines):
        t = e2f.text(f"{name}_t{i}", body, size, (0.0010, 0, -z), 90, col, e2f.mat_plain(f"{name}_ink{i}", ink or (0.012, 0.010, 0.010), rough=0.6), extrude=0.0003)
        t.parent = root
    if string_to is not None:
        p0, p1 = Vector((0.0012, 0, eye_z)), Vector(string_to)
        cu = bpy.data.curves.new(name + "_string", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0013
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(1)
        d = p1 - p0
        for bp, pt, sag in zip(sp.bezier_points, (p0, p1), (Vector((0.0, 0.0, d.length * 0.25)), Vector((d.x * 0.2, d.y * 0.2, -d.length * 0.15)))):
            bp.co = pt
            bp.handle_left = pt - sag
            bp.handle_right = pt + sag
        cu.materials.append(e2f.mat_plain(name + "_twine", (0.30, 0.24, 0.16), rough=0.9))
        s = e2f.link(bpy.data.objects.new(name + "_string", cu), col)
        s.parent = root
    return root


def label(name, body, col, loc, size=0.22, az=90.0, mat=None, align="CENTER"):
    """Letters standing in the scene, turned to face a camera at orbit azimuth `az` (see e2f.Rig)."""
    mat = mat or bpy.data.materials.get("label") or e2f.mat_plain("label", (0.80, 0.74, 0.58), rough=0.55, emission=0.55)
    return e2f.text(name, body, size, loc, 90.0 - az, col, mat, align=align)


# ----------------------------------------------------------------------------- the valve


VALVE_BODY = [(-0.31, 0.075), (-0.31, 0.165), (-0.275, 0.165), (-0.275, 0.105), (-0.185, 0.105), (-0.135, 0.17), (0.135, 0.17), (0.185, 0.105),
              (0.275, 0.105), (0.275, 0.165), (0.31, 0.165), (0.31, 0.075), (0.127, 0.075), (0.127, 0.138), (-0.127, 0.138), (-0.127, 0.075)]
VALVE_EXPLODE = {"actuator": (-0.74, 0, -0.43), "stem": (-0.45, 0, -0.27), "seal_a": (-0.17, 0, 0), "ball": (0, 0, 0), "seal_b": (0.17, 0, 0), "body": (0.62, 0, 0)}


def valve_materials(prefix, frost=0.0):
    return {
        "v_body": frostable(mat_cast(prefix + "_body", (0.36, 0.36, 0.37), rough=0.42), frost),
        "v_cut": e2f.mat_plain(prefix + "_cut", (0.40, 0.40, 0.42), rough=0.45),
        "v_ball": frostable(e2f.mat_metal(prefix + "_ball", (0.70, 0.70, 0.71), rough=0.16, aniso=0.0), frost * 0.4),
        "v_seal": e2f.mat_plain(prefix + "_seal", (0.72, 0.72, 0.68), rough=0.42),
        "v_stem": frostable(e2f.mat_metal(prefix + "_stem", (0.50, 0.50, 0.51), rough=0.22, aniso=0.0), frost * 0.8),
        "v_act": frostable(e2f.mat_paint(prefix + "_act", (0.05, 0.075, 0.11), rough=0.4, wear=0.7), frost * 0.9),
        "v_ind": e2f.mat_plain(prefix + "_ind", (0.55, 0.36, 0.02), rough=0.45),
        "v_bolt": frostable(e2f.mat_metal(prefix + "_bolt", (0.45, 0.45, 0.46), rough=0.3, aniso=0.0), frost),
        "v_pipe": frostable(e2f.mat_metal(prefix + "_pipe", (0.47, 0.47, 0.48), rough=0.26, aniso=0.0), frost),
    }


def build_valve(name, col, M, loc=(0, 0, 0), scale=1.0, rot=None, explode=0.0, cut=False, frost=0.0, flow=False, turn=0.0, parent=None, actuator=True, stubs=None):
    """A generic ball valve, 0.62 m between flange faces at scale 1, flow along its X axis, stem up (+Z).

    explode 0..1 pulls the parts out into a line along X; cut=True removes the upper front quarter (toward -Y and +Z)
    of the body, seals and ball, so the bore shows; frost 0..1 whitens it; flow=True runs blue beads through the bore;
    turn (degrees) rotates the ball; stubs (default: when cut) adds a short length of pipe on each flange.
    Returns {"root", "parts": {name: empty}, "offsets": {name: where it goes at explode=1}, "mats"}; keyframe the
    Value node "frost" in the materials in "mats" to grow the frost.
    """
    root = e2f.empty(name, loc, col)
    root.scale = (scale, scale, scale)
    if rot is not None:
        root.rotation_euler = rot
    if parent is not None:
        root.parent = parent
    VM = dict(M)
    VM.update(valve_materials(name, frost))
    parts = {}
    X, Z = (1, 0, 0), (0, 0, 1)
    # angles around +X start at +Z and turn toward -Y; around -X they turn toward +Y; around +Z they start at +X
    side = dict(ref=Z, a0=90.0, a1=360.0, cap_key="v_cut") if cut else {}
    side_neg = dict(ref=Z, a0=0.0, a1=270.0, cap_key="v_cut") if cut else {}
    up = dict(a0=0.0, a1=180.0, cap_key="v_cut") if cut else {}
    stubs = cut if stubs is None else stubs

    def part(pname, P):
        e = e2f.empty(f"{name}_{pname}", Vector(VALVE_EXPLODE[pname]) * explode, col)
        e.parent = root
        P.finish(f"{name}_{pname}", col, VM, parent=e)
        parts[pname] = e
        return e

    P = Parts()
    P.lathe("v_body", VALVE_BODY, (0, 0, 0), X, 72, **side)
    for s in (-1, 1):
        P.bolts("v_bolt", (s * 0.2925, 0, 0), X, 0.137, 8, size=0.014, h=0.03, ref=Z, a0=90.0 if cut else 0.0, a1=360.0)
        if stubs:
            P.lathe("v_pipe", [(0.312, 0.075), (0.312, 0.165), (0.345, 0.165), (0.345, 0.092), (0.56, 0.092), (0.56, 0.075)], (0, 0, 0), (s, 0, 0), 72, **(side if s > 0 else side_neg))
            P.box("v_body", (0.04, 0.13, 0.10), (s * 0.50, 0.0, -0.139))
    P.lathe("v_body", [(0.13, 0.026), (0.13, 0.072), (0.25, 0.072), (0.25, 0.102), (0.275, 0.102), (0.275, 0.05), (0.315, 0.05), (0.315, 0.026)], (0, 0, 0), Z, 48, **up)
    P.bolts("v_bolt", (0, 0, 0.2625), Z, 0.085, 6, size=0.010, h=0.022, a0=0.0, a1=180.0 if cut else 360.0)
    for sx in (-1, 1):   # feet
        P.box("v_body", (0.05, 0.16, 0.03), (sx * 0.10, 0.0, -0.172))
    part("body", P)

    P = Parts()
    a = 0.1
    th0 = math.acos(-a / 0.125)
    arc = [(0.125 * math.cos(th0 + (PI - 2 * th0) * k / 20), 0.125 * math.sin(th0 + (PI - 2 * th0) * k / 20)) for k in range(21)]
    P.lathe("v_ball", arc, (0, 0, 0), X, 64, **side)
    ball = part("ball", P)
    ball.rotation_euler = (0, 0, math.radians(turn))

    for pname, s in (("seal_a", -1), ("seal_b", 1)):
        P = Parts()
        P.lathe("v_seal", [(0.084, 0.097), (0.084, 0.133), (0.124, 0.133), (0.124, 0.078), (0.103, 0.078)], (0, 0, 0), (s, 0, 0), 64, **(side if s > 0 else side_neg))
        part(pname, P)

    P = Parts()
    P.cyl("v_stem", (0, 0, 0.118), (0, 0, 0.40), 0.022, 24)
    P.box("v_stem", (0.06, 0.018, 0.02), (0, 0, 0.123))
    P.box("v_stem", (0.028, 0.028, 0.03), (0, 0, 0.41))
    P.lathe("v_seal", [(0.30, 0.023), (0.30, 0.04), (0.33, 0.04), (0.33, 0.023)], (0, 0, 0), Z, 24)
    part("stem", P)

    if actuator:
        P = Parts()
        P.box("v_stem", (0.20, 0.14, 0.016), (0, 0, 0.352))
        for sx in (-1, 1):
            for sy in (-1, 1):
                P.cyl("v_stem", (sx * 0.075, sy * 0.05, 0.275), (sx * 0.075, sy * 0.05, 0.352), 0.008, 10)
        cz = 0.44
        P.lathe("v_act", [(-0.20, 0), (-0.20, 0.082), (-0.172, 0.082), (-0.172, 0.068), (0.172, 0.068), (0.172, 0.082), (0.20, 0.082), (0.20, 0)], (0, 0, cz), X, 40)
        P.box("v_act", (0.11, 0.15, 0.15), (0, 0, cz))
        for k in range(4):
            t = PI / 4 + k * PI / 2
            P.cyl("v_bolt", (-0.212, 0.090 * math.cos(t), cz + 0.090 * math.sin(t)), (0.212, 0.090 * math.cos(t), cz + 0.090 * math.sin(t)), 0.006, 8)
        P.cyl("v_ind", (0, 0, cz + 0.075), (0, 0, cz + 0.10), 0.03, 20)
        P.box("v_stem", (0.065, 0.04, 0.05), (0.105, -0.092, cz))
        P.sweep("v_bolt", fillet([(0.105, -0.115, cz), (0.105, -0.14, cz), (0.105, -0.14, cz - 0.11), (0.16, -0.14, cz - 0.11)], 0.02, 4), 0.005, 8)
        part("actuator", P)

    out = {"root": root, "parts": parts, "offsets": dict(VALVE_EXPLODE), "mats": VM}
    if flow:
        L = 0.56 if stubs else 0.31
        out["flow"] = flow_tube(name + "_flow", [(-L, 0, 0), (L, 0, 0)], 0.060, col, M.get("flow_valve", M["flow_lox"]), seg=20, parent=root)
    return out


# ----------------------------------------------------------------------------- small props


def build_bench(col, M, loc, name="bench", size=(2.8, 0.95), top_z=0.92, lamp=True, lamp_power=220.0, vise=False):
    """A modern lab bench: a white top with a dark ESD mat on a slim steel frame, a drawer unit under one end, and a
    slim LED task light hanging over it (vise=True adds a small bench vise). Returns {"top": height of the top, "lamp"}."""
    x0, y0 = loc[0], loc[1]
    P = Parts()
    L, W = size
    P.box("lab_white", (L, W, 0.031), (x0, y0, top_z - 0.0195))
    P.box("esd", (L - 0.08, W - 0.08, 0.005), (x0, y0, top_z - 0.0025))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.box("lab_white", (0.04, 0.04, top_z - 0.035), (x0 + sx * (L / 2 - 0.06), y0 + sy * (W / 2 - 0.06), (top_z - 0.035) / 2))
        P.box("lab_white", (0.03, W - 0.16, 0.03), (x0 + sx * (L / 2 - 0.06), y0, 0.14))
    P.box("lab_white", (L - 0.16, 0.03, 0.03), (x0, y0 + W / 2 - 0.06, 0.14))
    dx = x0 + L / 2 - 0.34
    P.box("lab_white", (0.44, W - 0.20, 0.52), (dx, y0 + 0.01, top_z - 0.035 - 0.26))
    for i in range(3):
        P.box("trim", (0.38, 0.006, 0.008), (dx, y0 - W / 2 + 0.108, top_z - 0.07 - i * 0.165))
        P.box("bright", (0.14, 0.012, 0.010), (dx, y0 - W / 2 + 0.102, top_z - 0.12 - i * 0.165))
    if vise:
        vx = x0 + L / 2 - 0.35
        P.box("steel", (0.16, 0.12, 0.10), (vx, y0 + 0.18, top_z + 0.05))
        P.box("steel", (0.03, 0.16, 0.08), (vx - 0.10, y0 + 0.18, top_z + 0.13))
        P.box("steel", (0.03, 0.16, 0.08), (vx + 0.02, y0 + 0.18, top_z + 0.13))
        P.cyl("bright", (vx - 0.30, y0 + 0.18, top_z + 0.07), (vx - 0.08, y0 + 0.18, top_z + 0.07), 0.012, 12)
    objs = P.finish(name, col, M, bevel={"lab_white": 0.004, "steel": 0.003})
    out = {"top": top_z, "objs": objs}
    if lamp:
        lz = top_z + 2.3
        P = Parts()
        P.box("lab_dark", (1.50, 0.10, 0.045), (x0, y0, lz + 0.0225))
        P.box("led", (1.40, 0.06, 0.008), (x0, y0, lz - 0.004))
        for sx in (-1, 1):
            P.cyl("bright", (x0 + sx * 0.6, y0, lz + 0.045), (x0 + sx * 0.6, y0, lz + 5.0), 0.003, 6)
        P.finish(name + "_lamp", col, M)
        out["lamp"] = spot(name + "_lamp_light", (x0, y0, lz - 0.05), (x0, y0, top_z), lamp_power, angle=70, blend=0.7, color=(1.0, 0.95, 0.88), col=col, radius=0.10)
    return out


def build_chain(col, M, top, n=34, glow=None, name="chain", link=(0.24, 0.13, 0.021)):
    """A heavy chain hanging from `top`, with a hook. glow = index of the link that glows (None for none)."""
    L, W, r = link
    pitch = L - 4 * r
    P = Parts()
    for i in range(n):
        c = Vector(top) - Vector((0, 0, L / 2 + i * pitch))
        side = Vector((0, 1, 0)) if i % 2 == 0 else Vector((1, 0, 0))
        h = (L - W) / 2
        pts = []
        for k in range(13):
            a = PI * k / 12
            pts.append(c + Vector((0, 0, h)) + (side * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * (W / 2 - r))
        for k in range(13):
            a = PI + PI * k / 12
            pts.append(c - Vector((0, 0, h)) + (side * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * (W / 2 - r))
        pts.append(pts[0])
        P.sweep("chain_hot" if glow == i else "chain", pts, r, 10, caps=False)
    end = Vector(top) - Vector((0, 0, L + (n - 1) * pitch))
    P.lathe("chain", [(0, 0), (0, 0.05), (0.10, 0.06), (0.16, 0.04), (0.16, 0)], end, (0, 0, -1), 20)
    hook = [end + Vector((0, 0, -0.16)), end + Vector((0, 0, -0.30))] + [end + Vector((0.12 - 0.12 * math.cos(a), 0, -0.30 - 0.14 * math.sin(a))) for a in [PI * k / 14 for k in range(1, 15)]] + [end + Vector((0.24, 0, -0.22))]
    P.sweep("chain", hook, 0.028, 12)
    objs = P.finish(name, col, M)
    out = {"objs": objs, "pitch": pitch}
    if glow is not None:
        c = Vector(top) - Vector((0, 0, L / 2 + glow * pitch))
        out["light"] = point_light(name + "_glow", c + Vector((0, -0.14, 0)), 9.0, (1.0, 0.40, 0.08), 0.08, col)
        out["glow_at"] = c
    return out


def build_bolt_jet(col, M, loc, name="boltjet", sparks=260, seed=7):
    """An ordinary steel bolt held in a clamp across a jet of hot gas, its end glowing and throwing sparks.
    `loc` is on the bench top; the jet blows along +X and the bolt's hot end is at (0, 0, 0.17) above it."""
    root = e2f.empty(name, loc, col)
    P = Parts()
    jz = 0.17
    # burner: a block, a tube and a small nozzle
    P.box("steel", (0.12, 0.09, 0.11), (-0.44, 0, 0.055))
    P.box("steel", (0.05, 0.05, jz - 0.03), (-0.40, 0, (jz - 0.03) / 2 + 0.03))
    P.cyl("pipe", (-0.42, 0, jz), (-0.21, 0, jz), 0.014, 16)
    P.lathe("hot", [(0, 0.008), (0, 0.017), (0.035, 0.023), (0.055, 0.015), (0.055, 0.009)], (-0.235, 0, jz), (1, 0, 0), 24)
    P.sweep("pipe", fillet([(-0.50, 0, 0.07), (-0.62, 0, 0.07), (-0.62, 0.22, 0.07), (-0.62, 0.22, 0.004)], 0.03, 5), 0.008, 10)
    # lab stand behind the jet, an arm over it, and a clamp holding the bolt by its head, threads down in the gas
    bx = 0.0
    hz = jz + 0.078                     # underside of the bolt's head
    P.box("steel", (0.20, 0.13, 0.012), (bx - 0.03, 0.17, 0.006))
    P.cyl("bright", (bx - 0.03, 0.19, 0.0), (bx - 0.03, 0.19, 0.46), 0.007, 12)
    P.box("steel", (0.03, 0.035, 0.03), (bx - 0.03, 0.19, hz + 0.012))
    P.cyl("bright", (bx - 0.03, 0.19, hz + 0.012), (bx - 0.03, 0.045, hz + 0.012), 0.006, 10)
    for sx in (-1, 1):
        P.box("steel", (0.007, 0.07, 0.034), (bx + sx * 0.031, 0.012, hz + 0.012))
    P.cyl("bright", (bx - 0.05, 0.035, hz + 0.012), (bx + 0.06, 0.035, hz + 0.012), 0.004, 8)
    P.cyl("bright", (bx + 0.06, 0.035, hz + 0.012), (bx + 0.075, 0.035, hz + 0.012), 0.010, 8)
    # the bolt: hex head in the clamp, shank down across the jet, the threaded end glowing in the gas
    P.cyl("bolt_steel", (bx, 0, hz), (bx, 0, hz + 0.024), 0.0275, 6)
    P.cyl("bolt_steel", (bx, 0, hz - 0.004), (bx, 0, hz), 0.029, 24)
    z_end, z_hot, z_warm = jz - 0.045, jz + 0.016, jz + 0.040
    P.cyl("bolt_steel", (bx, 0, z_warm), (bx, 0, hz - 0.004), 0.016, 20)
    P.cyl("bolt_warm", (bx, 0, z_hot), (bx, 0, z_warm), 0.0159, 20)
    P.cyl("bolt_hot", (bx, 0, z_end + 0.004), (bx, 0, z_hot), 0.0158, 20)
    P.cyl("bolt_hot", (bx, 0, z_end), (bx, 0, z_end + 0.004), 0.013, 20)
    for k in range(13):        # thread rings
        z = z_end + 0.006 + k * 0.006
        P.torus("bolt_hot" if z < z_hot else ("bolt_warm" if z < z_warm else "bolt_steel"), (bx, 0, z), (0, 0, 1), 0.0162, 0.0016, 20, 6)
    # sparks: thin bright streaks torn off downstream, on falling arcs
    rnd = random.Random(seed)
    g = Vector((0, 0, -3.0))
    for _ in range(sparks):
        v = Vector((rnd.uniform(0.35, 1.7), rnd.gauss(0, 0.30), rnd.gauss(0.15, 0.40)))
        p0 = Vector((bx + 0.016, rnd.uniform(-0.012, 0.012), jz + rnd.uniform(-0.04, 0.015)))
        t = rnd.uniform(0.0, 0.30) ** 1.6
        dt = rnd.uniform(0.004, 0.014)
        a = p0 + v * t + g * (t * t / 2)
        b = p0 + v * (t + dt) + g * ((t + dt) ** 2 / 2)
        if a.z < 0.003 or b.z < 0.003:
            continue
        P.cyl("spark", a, b, rnd.uniform(0.00018, 0.00045), 4)
    P.finish(name, col, M, parent=root)
    jet = e2f.lathe(name + "_jet", [(0, 0), (0, 0.008), (0.08, 0.014), (0.18, 0.024), (0.34, 0.036), (0.52, 0.026), (0.62, 0)], 32, col, [M["jet"]])
    jet.parent = root
    jet.location = (-0.18, 0, jz)
    core = e2f.lathe(name + "_jetcore", [(0, 0), (0, 0.006), (0.05, 0.009), (0.11, 0.006), (0.16, 0)], 24, col, [M["jet_core"]])
    core.parent = root
    core.location = (-0.18, 0, jz)
    li = point_light(name + "_light", (bx + 0.03, -0.06, jz - 0.01), 1.2, (1.0, 0.50, 0.18), 0.02, col, parent=root)
    return {"root": root, "jet": jet, "light": li, "bolt_at": Vector(loc) + Vector((bx, 0, jz))}


def build_bay(col, M, loc, name="bay", frost=0.8, leak=True, flame=True):
    """A cutaway bench model of an upper stage's engine bay, axis along X: the bottom of a tank, a small engine, a
    cold pipe with a leaking joint, and a thin hydraulic line beside it that frost creeps along (the Value node
    "frost" in mats["hyd"]). `loc` is on the bench top."""
    R = 0.42
    root = e2f.empty(name, (loc[0], loc[1], loc[2] + R + 0.06), col)
    BM = dict(M)
    BM["hyd"] = frostable(e2f.mat_metal(name + "_hyd", (0.55, 0.40, 0.18), rough=0.3, aniso=0.0), frost, scale=60.0, creep=("X", -0.18, 0.60))
    BM["cold"] = frostable(e2f.mat_metal(name + "_cold", (0.60, 0.60, 0.62), rough=0.22, aniso=0.0), min(1.0, frost * 0.45), scale=45.0)
    P = Parts()
    X, Z = (1, 0, 0), (0, 0, 1)
    cutaway = dict(ref=Z, a0=150.0, a1=385.0)       # open toward the camera side (-Y) and above
    P.lathe("hull", [(-0.62, R - 0.014), (-0.62, R), (0.48, R), (0.48, R - 0.014)], (0, 0, 0), X, 72, cap_key="v_cut", **cutaway)
    for x in (-0.60, -0.25, 0.10, 0.45):       # ring frames inside the skin
        P.lathe("steel", [(x - 0.012, R - 0.05), (x - 0.012, R - 0.014), (x + 0.012, R - 0.014), (x + 0.012, R - 0.05)], (0, 0, 0), X, 72, **cutaway)
    dome = [(-0.62, 0.0)] + [(-0.62 + 0.20 * math.sin(a), (R - 0.016) * math.cos(a)) for a in [PI / 2 * k / 14 for k in range(14, -1, -1)]] + [(-0.62, R - 0.016)]
    P.lathe("foil", dome, (0, 0, 0), X, 64)
    # thrust cone from the tank to the engine, the small engine with its nozzle out the back
    P.lathe("steel", [(-0.43, 0.15), (-0.43, 0.165), (-0.14, 0.075), (-0.14, 0.06)], (0, 0, 0), X, 32)
    P.sphere("bright", (-0.12, 0, 0), 0.05, 16)
    eng = e2f.lathe(name + "_engine", [(-0.10, 0.0), (-0.10, 0.06), (0.03, 0.065), (0.07, 0.035), (0.14, 0.075), (0.30, 0.15), (0.50, 0.215), (0.70, 0.25), (0.70, 0.24), (0.50, 0.205), (0.30, 0.14), (0.14, 0.065), (0.07, 0.022), (0.03, 0.05), (-0.08, 0.05), (-0.08, 0.0)],
                    64, col, [M["nozzle"]])
    eng.parent = root
    P.torus("steel", (0.30, 0, 0), X, 0.155, 0.012, 48, 8)
    # the cold pipe (with a flanged joint that leaks) and the thin hydraulic line beside it, low along the open side
    py, pz = -0.05, -0.305
    cold = [(-0.46, py, -0.16), (-0.46, py, pz), (-0.02, py, pz), (0.0, 0.0, -0.05)]
    P.pipe("cold", cold, 0.030, rb=0.05, seg=16)
    P.flange("cold", (-0.18, py, pz), X, 0.030, w=0.022, t=0.008, nb=6, bolt_key="bolt")
    hy, hz = -0.155, -0.31
    hyd = [(-0.60, hy, hz), (0.13, hy, hz), (0.13, -0.215, -0.235)]
    P.sweep("hyd", fillet(hyd, 0.035, 5), 0.011, 12)
    P.cyl("bright", (0.10, -0.24, -0.25), (0.27, -0.10, -0.095), 0.015, 12)        # the gimbal actuator the line feeds
    P.cyl("boxgray", (0.10, -0.24, -0.25), (0.18, -0.174, -0.177), 0.024, 12)
    for x in (-0.52, -0.33, 0.05):
        P.box("steel", (0.014, 0.16, 0.016), (x, -0.105, -0.345))
        P.box("steel", (0.014, 0.016, 0.03), (x, -0.105, -0.365))
    for x in (-0.45, 0.25):       # cradles on the bench
        P.box("lab_mid", (0.07, 0.50, 0.07), (x, 0.0, -R - 0.03))
    P.finish(name, col, BM, parent=root)
    out = {"root": root, "mats": BM, "engine": eng}
    if leak:
        rnd = random.Random(4)
        Pv = Parts()
        for i in range(8):
            t = i / 7
            c = Vector((-0.18 + rnd.uniform(-0.03, 0.04) + 0.03 * t, py - 0.03 - 0.10 * t + rnd.uniform(-0.015, 0.015), pz + 0.01 - 0.03 * t + rnd.uniform(-0.012, 0.012)))
            Pv.sphere("vapor", c, 0.020 + 0.022 * t + rnd.uniform(0, 0.008), 16, squash=(0.8, 1.0))
        out["vapor"] = Pv.finish(name + "_leak", col, M, parent=root, smooth=180)["vapor"]
    if flame:
        fl = e2f.lathe(name + "_flame", [(0, 0), (0, 0.02), (0.56, 0.20), (0.9, 0.24), (1.25, 0.16), (1.5, 0)], 40, col, [M["bay_flame"]])
        fl.parent = root
        fl.location = (0.08, 0, 0)
        out["flame"] = fl
    return out
