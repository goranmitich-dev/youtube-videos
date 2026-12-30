"""New Glenn (video 18), set PAD: the launch complex, outdoors. Sizes are in meters.

Stills for the set sheet (desktop, Git Bash): see pad_states.py, which adds the effects and every state.
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/pad_states.py -- out/newglenn/pad2_night.blend --state NIGHT
  "$B" -b out/newglenn/pad2_night.blend -P blender/render.py -- --out out/newglenn/sets/pad2_night --frames 0,1,2 --scale 50 --samples 32

This file holds the complex itself: rocket, launch table over a flame trench, support tower, lightning tower,
transporter-erector, tank farm, water tower, hangar, ground, sea, sky, lights and the camera helper.

Layout: launch table at the origin (deck at DECK_Z), sea on the -Y side (shore near y = -380), the flame trench
runs toward -Y (below grade), support tower on the -X side, lightning tower at (-58, 46), road and hangar on +X.

Everything is our own generic design: a two-stage rocket with seven engines in plain white and dark gray, a lattice
support tower, a lightning mast, a transporter-erector, a water tower, a tank farm, a hangar. No logos, no lettering.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import e2f  # noqa: E402

DECK_Z = 6.0          # top of the launch table
HINGE = Vector((9.0, 0.0, DECK_Z))   # the transporter-erector tips up around this point
ROCKET_H = 98.0
R = 3.5               # rocket radius
TOWER = (-17.0, 0.0, 5.2, 108.0)     # x, y, half width, height
LIGHTNING = (-58.0, 46.0, 150.0)     # x, y, height
HANGAR_X = 470.0
TRENCH = (7.4, -92.0, 7.4, 7.0)      # half width, sea end (y), closed end (y), depth
SHORE_Y = -425.0
ENGINES = [(0.0, 0.0)] + [(2.42 * math.cos(math.radians(a)), 2.42 * math.sin(math.radians(a))) for a in range(0, 360, 60)]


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


def point(name, loc, power, color=(1, 1, 1), radius=0.3, col=None, shadow=True):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = power, color, radius
    li.use_shadow = shadow
    o = bpy.data.objects.new(name, li)
    o.location = loc
    return e2f.link(o, col)


_BOXF = ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))


class Geo:
    """Collects many small parts (bars, pipes, boxes) into one mesh, so thousands of parts stay one object."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def add(self, verts, faces, mat=0):
        n = len(self.v)
        self.v.extend(verts)
        self.f.extend(tuple(n + i for i in f) for f in faces)
        self.m.extend([mat] * len(faces))

    def beam(self, a, b, w, mat=0, h=None):
        """A bar from a to b. For a level bar w is its width and h its depth; h defaults to w."""
        a, b = Vector(a), Vector(b)
        z = b - a
        if z.length < 1e-6:
            return
        z.normalize()
        up = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
        x = z.cross(up).normalized()
        y = z.cross(x).normalized() * ((h or w) / 2)
        x *= w / 2
        self.add([tuple(p + sx * x + sy * y) for p in (a, b) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], _BOXF, mat)

    def box(self, c, size, mat=0, yaw=0.0):
        cx, cy, cz = c
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        co, si = math.cos(yaw), math.sin(yaw)
        vs = []
        for z in (-hz, hz):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                x, y = sx * hx, sy * hy
                vs.append((cx + x * co - y * si, cy + x * si + y * co, cz + z))
        self.add(vs, _BOXF, mat)

    def tube(self, a, b, r, mat=0, n=10, r2=None, caps=True):
        a, b = Vector(a), Vector(b)
        z = b - a
        if z.length < 1e-6:
            return
        z.normalize()
        up = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
        x = z.cross(up).normalized()
        y = z.cross(x).normalized()
        r2 = r if r2 is None else r2
        vs = []
        for p, rr in ((a, r), (b, r2)):
            for k in range(n):
                t = 2 * math.pi * k / n
                vs.append(tuple(p + x * (rr * math.cos(t)) + y * (rr * math.sin(t))))
        fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        if caps:
            fs.append(tuple(range(n - 1, -1, -1)))
            fs.append(tuple(range(n, 2 * n)))
        self.add(vs, fs, mat)

    def pipe(self, pts, r, mat=0, n=10):
        """A run of pipe through the points, with a ball at each bend."""
        pts = [Vector(p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            self.tube(a, b, r, mat, n, caps=False)
        for p in pts[1:-1]:
            self.ball(p, r * 1.02, mat, max(6, n))

    def hose(self, a, b, sag, r, mat=0, steps=10, n=8):
        a, b = Vector(a), Vector(b)
        pts = [a.lerp(b, t / steps) - Vector((0, 0, sag * 4 * (t / steps) * (1 - t / steps))) for t in range(steps + 1)]
        self.pipe(pts, r, mat, n)

    def ball(self, c, r, mat=0, n=8):
        c = Vector(c)
        m = max(3, n // 2)
        vs = [tuple(c + Vector((0, 0, r)))]
        for i in range(1, m):
            ph = math.pi * i / m
            for k in range(n):
                t = 2 * math.pi * k / n
                vs.append(tuple(c + Vector((r * math.sin(ph) * math.cos(t), r * math.sin(ph) * math.sin(t), r * math.cos(ph)))))
        vs.append(tuple(c + Vector((0, 0, -r))))
        fs = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
        for i in range(m - 2):
            o = 1 + i * n
            fs += [(o + k, o + n + k, o + n + (k + 1) % n, o + (k + 1) % n) for k in range(n)]
        o = 1 + (m - 2) * n
        last = len(vs) - 1
        fs += [(o + k, last, o + (k + 1) % n) for k in range(n)]
        self.add(vs, fs, mat)

    def ring(self, c, r0, r1, z0, z1, mat=0, n=48, a0=0.0, a1=2 * math.pi):
        """A flat ring (or an arc of one) around the vertical through c, from radius r0 to r1 and height z0 to z1."""
        cx, cy = c[0], c[1]
        full = abs(a1 - a0 - 2 * math.pi) < 1e-6
        cnt = n if full else n + 1
        vs = []
        for k in range(cnt):
            t = a0 + (a1 - a0) * k / n
            co, si = math.cos(t), math.sin(t)
            vs += [(cx + r0 * co, cy + r0 * si, z0), (cx + r1 * co, cy + r1 * si, z0), (cx + r1 * co, cy + r1 * si, z1), (cx + r0 * co, cy + r0 * si, z1)]
        fs = []
        for k in range(n):
            a, b = 4 * k, 4 * ((k + 1) % cnt)
            fs += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3), (a + 3, b + 3, b, a)]
        if not full:
            fs += [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)]
        self.add(vs, fs, mat)

    def quad(self, p0, p1, p2, p3, mat=0):
        self.add([tuple(p0), tuple(p1), tuple(p2), tuple(p3)], [(0, 1, 2, 3)], mat)

    def rail(self, pts, mat=0, h=1.1, post=2.0, w=0.05):
        """A handrail along the points: top rail, mid rail and posts."""
        pts = [Vector(p) for p in pts]
        up, mid = Vector((0, 0, h)), Vector((0, 0, h * 0.5))
        for a, b in zip(pts, pts[1:]):
            self.beam(a + up, b + up, w, mat)
            self.beam(a + mid, b + mid, w * 0.7, mat)
            n = max(1, int(round((b - a).length / post)))
            for i in range(n + 1):
                p = a.lerp(b, i / n)
                self.beam(p, p + up, w, mat)

    def stair(self, a, b, across, width=1.0, mat=0, rise=0.3, rail=True):
        """A flight of stairs from a to b; `across` is the direction of the treads."""
        a, b = Vector(a), Vector(b)
        wd = Vector(across).normalized() * (width / 2)
        for s in (-1, 1):
            self.beam(a + s * wd, b + s * wd, 0.07, mat, h=0.22)
        n = max(2, int(abs(b.z - a.z) / rise))
        for i in range(n):
            p = a.lerp(b, (i + 0.5) / n)
            self.beam(p - wd, p + wd, 0.26, mat, h=0.04)
        if rail:
            for s in (-1, 1):
                self.rail([a + s * wd, b + s * wd], mat, post=1.5, w=0.04)

    def finish(self, name, col, mats, smooth=False, parent=None, recalc=True, shadow=True, angle=40):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.polygons.foreach_set("material_index", self.m)
        if recalc:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        for m in mats:
            me.materials.append(m)
        if smooth:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=math.radians(angle))
        me.update()
        o = bpy.data.objects.new(name, me)
        e2f.link(o, col)
        if parent is not None:
            o.parent = parent
        o.visible_shadow = shadow
        return o


# ----------------------------------------------------------------------------- materials


def _sep(nd, vec):
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(vec, s.inputs[0])
    return s.outputs


def _map(nd, vec, scale=(1, 1, 1), loc=(0, 0, 0)):
    m = nd.new("ShaderNodeMapping")
    m.inputs["Scale"].default_value = scale
    m.inputs["Location"].default_value = loc
    nd.l.new(vec, m.inputs["Vector"])
    return m.outputs["Vector"]


def _scale(c, k):
    return e2f.rgba(c[0] * k, c[1] * k, c[2] * k)


def mat_pad_concrete(name, scorch=0.0, joint=8.0, tone=0.20, wet=0.0, marks=0.0, scorch_r=120.0, warm=1.0):
    """Outdoor concrete: stained, saw-cut joints, tire marks along X (`marks`); `scorch` blackens it around the
    origin and down the trench side; `wet` darkens it and leaves shiny puddles."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    big = nd.noise(0.02, 8.0, 0.6, co)
    mid = nd.noise(0.25, 6.0, 0.6, co)
    fine = nd.noise(6.0, 5.0, 0.7, co)
    sep = _sep(nd, co)

    def line(axis):
        fr = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", sep[axis], 1000.0), joint))
        return nd.math("LESS_THAN", fr, 0.09 / joint)

    crack = nd.math("MAXIMUM", line("X"), line("Y"))
    # each slab is a slightly different pour
    cell = nd.new("ShaderNodeVectorMath", operation="FLOOR")
    sc = nd.new("ShaderNodeVectorMath", operation="SCALE")
    nd.l.new(co, sc.inputs[0])
    sc.inputs["Scale"].default_value = 1.0 / joint
    nd.l.new(sc.outputs[0], cell.inputs[0])
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    nd.l.new(cell.outputs[0], wn.inputs["Vector"])
    slab = nd.math("ADD", 0.88, nd.math("MULTIPLY", wn.outputs["Value"], 0.24))
    base = nd.ramp(big, [(0.30, e2f.rgba(tone * 0.74 * warm, tone * 0.72, tone * 0.68)), (0.55, e2f.rgba(tone * warm, tone * 0.98, tone * 0.94)),
                         (0.75, e2f.rgba(tone * 1.18 * warm, tone * 1.16, tone * 1.12))])
    mul = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mul.inputs["Factor"].default_value = 1.0
    nd.l.new(base, mul.inputs["A"])
    nd.l.new(slab, mul.inputs["B"])
    col = mul.outputs["Result"]
    col = nd.mix(nd.math("MULTIPLY", mid, 0.40), col, e2f.gray(tone * 0.42))
    col = nd.mix(nd.math("MULTIPLY", fine, 0.18), col, e2f.gray(tone * 0.55))
    # long water and rust stains
    stain = nd.ramp(nd.noise(1.0, 6.0, 0.65, _map(nd, co, (0.03, 0.22, 1.0))), [(0.52, e2f.gray(0)), (0.70, e2f.gray(1))])
    col = nd.mix(nd.math("MULTIPLY", stain, 0.55), col, e2f.rgba(tone * 0.36, tone * 0.30, tone * 0.24))
    if marks:
        # rubber laid down along the road by the transporter's wheels
        ay = nd.math("ABSOLUTE", sep["Y"])
        tr = nd.math("MAXIMUM", nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", ay, 5.0)), 0.9),
                     nd.math("MULTIPLY", nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", ay, 2.6)), 0.35), 0.6))
        brk = nd.ramp(nd.noise(1.0, 4.0, 0.6, _map(nd, co, (0.012, 1.4, 1.0))), [(0.35, e2f.gray(0)), (0.62, e2f.gray(1))])
        col = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", tr, brk), 0.75 * marks), col, e2f.gray(0.022))
    col = nd.mix(crack, col, e2f.gray(0.02))
    rough = nd.math("ADD", 0.62, nd.math("MULTIPLY", mid, 0.25))
    height = nd.math("SUBTRACT", nd.math("MULTIPLY", fine, 0.3), crack)
    if scorch:
        # stretched toward the sea, where the trench blows
        ys = nd.math("MULTIPLY", sep["Y"], nd.mixf(nd.math("LESS_THAN", sep["Y"], 0.0), 1.0, 0.55))
        r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep["X"], 2.0), nd.math("POWER", ys, 2.0)))
        ang = nd.math("ARCTAN2", sep["Y"], sep["X"])
        rays = nd.new("ShaderNodeTexNoise", noise_dimensions="1D", inputs={"Scale": 9.0, "Detail": 3.0, "W": ang})
        wob = nd.math("ADD", nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(0.045, 6.0, 0.7, co), 0.5), scorch_r * 0.55),
                      nd.math("MULTIPLY", nd.math("SUBTRACT", rays.outputs[0], 0.5), scorch_r * 0.5))
        burn = nd.ramp(nd.math("DIVIDE", nd.math("ADD", r, wob), scorch_r), [(0.10, e2f.gray(1)), (0.55, e2f.gray(0.35)), (0.95, e2f.gray(0))])
        k = nd.math("MULTIPLY", burn, scorch, clamp=True)
        col = nd.mix(k, col, e2f.gray(0.010))
        rough = nd.mixf(k, rough, 0.9)
    if wet:
        puddle = nd.ramp(nd.noise(0.045, 5.0, 0.55, co), [(0.46, e2f.gray(0)), (0.56, e2f.gray(1))])
        pk = nd.math("MULTIPLY", puddle, wet)
        col = nd.mix(wet * 0.45, col, e2f.gray(0.012))
        col = nd.mix(nd.math("MULTIPLY", pk, 0.6), col, e2f.gray(0.008))
        rough = nd.mixf(pk, nd.math("MULTIPLY", rough, 1.0 - 0.55 * wet), 0.015)
        height = nd.math("MULTIPLY", height, nd.math("SUBTRACT", 1.0, pk))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Roughness", rough)
    nd.set(bsdf, "Normal", nd.bump(height, strength=0.25, distance=0.03))
    return mat


def mat_asphalt(name, wet=0.0, marks=1.0):
    """The road: dark, patched, with a worn pale strip down each wheel path."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    sep = _sep(nd, co)
    big = nd.noise(0.05, 6.0, 0.6, co)
    fine = nd.noise(9.0, 4.0, 0.7, co)
    col = nd.ramp(big, [(0.3, e2f.gray(0.030)), (0.7, e2f.gray(0.055))])
    col = nd.mix(nd.math("MULTIPLY", fine, 0.4), col, e2f.gray(0.085))
    ay = nd.math("ABSOLUTE", sep["Y"])
    path = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", ay, 5.0)), 1.4)
    brk = nd.ramp(nd.noise(1.0, 4.0, 0.6, _map(nd, co, (0.01, 1.2, 1.0))), [(0.3, e2f.gray(0.2)), (0.7, e2f.gray(1))])
    col = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", path, brk), 0.5 * marks), col, e2f.gray(0.10))
    patch = nd.ramp(nd.noise(0.12, 2.0, 0.4, co), [(0.63, e2f.gray(0)), (0.64, e2f.gray(1))])
    col = nd.mix(nd.math("MULTIPLY", patch, 0.5), col, e2f.gray(0.018))
    rough = nd.math("ADD", 0.7, nd.math("MULTIPLY", fine, 0.2))
    if wet:
        puddle = nd.ramp(nd.noise(0.06, 5.0, 0.55, co), [(0.44, e2f.gray(0)), (0.56, e2f.gray(1))])
        rough = nd.mixf(nd.math("MULTIPLY", puddle, wet), nd.math("MULTIPLY", rough, 1.0 - 0.6 * wet), 0.02)
        col = nd.mix(wet * 0.5, col, e2f.gray(0.01))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Roughness", rough)
    nd.set(bsdf, "Normal", nd.bump(fine, strength=0.3, distance=0.02))
    return mat


def mat_ground(name="ground", burn=0.0):
    """Coastal scrub seen from far away: pale sand with olive and dry-grass patches. `burn` chars it round the pad."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.92)
    co = e2f.object_coords(nd)
    big = nd.noise(0.004, 9.0, 0.62, co)
    mid = nd.noise(0.028, 8.0, 0.68, co)
    fine = nd.noise(0.5, 6.0, 0.7, co)
    grain = nd.noise(7.0, 3.0, 0.6, co)
    scrub = nd.ramp(mid, [(0.30, e2f.rgba(0.030, 0.050, 0.020)), (0.46, e2f.rgba(0.055, 0.080, 0.030)), (0.60, e2f.rgba(0.105, 0.115, 0.050)),
                          (0.74, e2f.rgba(0.19, 0.165, 0.085))])
    # close up the scrub is not one green: dry tufts and dark gaps between the plants
    tuft = nd.noise(1.1, 5.0, 0.7, co)
    speck = nd.noise(4.5, 3.0, 0.6, co)
    scrub = nd.mix(nd.math("MULTIPLY", nd.ramp(tuft, [(0.40, e2f.gray(0)), (0.60, e2f.gray(1))]), 0.75), scrub, e2f.rgba(0.20, 0.17, 0.08))
    scrub = nd.mix(nd.math("MULTIPLY", nd.ramp(speck, [(0.36, e2f.gray(1)), (0.54, e2f.gray(0))]), 0.8), scrub, e2f.rgba(0.010, 0.018, 0.007))
    sand = nd.ramp(fine, [(0.3, e2f.rgba(0.33, 0.28, 0.20)), (0.7, e2f.rgba(0.46, 0.41, 0.31))])
    sand = nd.mix(nd.math("MULTIPLY", grain, 0.25), sand, e2f.rgba(0.20, 0.17, 0.12))
    bare = nd.ramp(nd.math("ADD", big, nd.math("MULTIPLY", nd.math("SUBTRACT", fine, 0.5), 0.10)), [(0.54, e2f.gray(0)), (0.62, e2f.gray(1))])
    col = nd.mix(bare, scrub, sand)
    if burn:
        sep = _sep(nd, co)
        r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep["X"], 2.0), nd.math("POWER", sep["Y"], 2.0)))
        k = nd.ramp(nd.math("DIVIDE", nd.math("ADD", r, nd.math("MULTIPLY", nd.math("SUBTRACT", mid, 0.5), 160.0)), 330.0), [(0.25, e2f.gray(1)), (1.0, e2f.gray(0))])
        col = nd.mix(nd.math("MULTIPLY", k, burn), col, e2f.rgba(0.016, 0.014, 0.012))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", nd.math("ADD", mid, nd.math("MULTIPLY", fine, 0.3)), nd.math("MULTIPLY", tuft, 0.6)), strength=0.6, distance=0.6))
    return mat


def mat_sand(name="sand"):
    """The beach: dry and pale up the slope, dark and smooth where the water reaches."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    sep = _sep(nd, co)
    fine = nd.noise(0.8, 5.0, 0.7, co)
    wetline = nd.ramp(nd.math("ADD", nd.math("DIVIDE", nd.math("SUBTRACT", sep["Y"], SHORE_Y), 26.0), nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(0.03, 3.0, 0.5, co), 0.5), 0.5)),
                      [(0.0, e2f.gray(1)), (0.55, e2f.gray(0))])
    dry = nd.ramp(fine, [(0.3, e2f.rgba(0.42, 0.36, 0.26)), (0.7, e2f.rgba(0.55, 0.49, 0.37))])
    nd.set(bsdf, "Base Color", nd.mix(wetline, dry, e2f.rgba(0.13, 0.11, 0.08)))
    nd.set(bsdf, "Roughness", nd.mixf(wetline, 0.9, 0.18))
    nd.set(bsdf, "Normal", nd.bump(fine, strength=0.2, distance=0.1))
    return mat


def mat_sea(name="sea", night=False):
    """Open water: swell, chop and ripples, paler and greener near the shore, a few lines of surf at the beach."""
    mat, nd, bsdf = e2f.material(name, IOR=1.33)
    co = e2f.object_coords(nd)
    sep = _sep(nd, co)
    swell = nd.noise(1.0, 3.0, 0.5, _map(nd, co, (0.010, 0.030, 1.0)))
    chop = nd.noise(1.0, 4.0, 0.6, _map(nd, co, (0.10, 0.22, 1.0)))
    ripple = nd.noise(1.6, 3.0, 0.6, co)
    h = nd.math("ADD", nd.math("ADD", swell, nd.math("MULTIPLY", chop, 0.38)), nd.math("MULTIPLY", ripple, 0.07))
    d = nd.math("SUBTRACT", SHORE_Y, sep["Y"])          # meters out from the shoreline
    k = 0.5 if night else 1.0
    depth = nd.ramp(nd.math("DIVIDE", d, 420.0), [(0.0, e2f.rgba(0.060 * k, 0.130 * k, 0.110 * k)), (0.25, e2f.rgba(0.018 * k, 0.070 * k, 0.085 * k)),
                                                    (1.0, e2f.rgba(0.006 * k, 0.026 * k, 0.045 * k))])
    wob = nd.math("MULTIPLY", nd.noise(0.018, 3.0, 0.5, co), 34.0)
    band = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", d, wob), 17.0))
    near = nd.ramp(nd.math("DIVIDE", d, 62.0), [(0.0, e2f.gray(1)), (0.7, e2f.gray(0.7)), (1.0, e2f.gray(0))])
    lace = nd.ramp(nd.noise(0.7, 4.0, 0.7, co), [(0.42, e2f.gray(0)), (0.60, e2f.gray(1))])
    foam = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("LESS_THAN", band, 0.17), near), lace)
    caps = nd.math("MULTIPLY", nd.ramp(nd.noise(0.55, 3.0, 0.75, _map(nd, co, (0.6, 1.6, 1.0))), [(0.76, e2f.gray(0)), (0.80, e2f.gray(1))]), 0.5)
    foam = nd.math("MAXIMUM", foam, caps)
    nd.set(bsdf, "Base Color", nd.mix(foam, depth, e2f.gray(0.75 * k)))
    nd.set(bsdf, "Roughness", nd.mixf(foam, 0.045, 0.6))
    nd.set(bsdf, "Normal", nd.bump(h, strength=0.4, distance=0.9))
    return mat


def mat_siding(name, color, rib=7.0):
    """Ribbed metal siding for the big buildings, weathered: streaks running down, a dirty band at the foot."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.5, Metallic=0.0)
    co = e2f.object_coords(nd)
    sep = _sep(nd, co)
    ribs = nd.math("SINE", nd.math("MULTIPLY", nd.math("ADD", sep["X"], sep["Y"]), rib))
    dirt = nd.noise(0.05, 7.0, 0.6, co)
    streak = nd.ramp(nd.noise(1.0, 5.0, 0.6, _map(nd, co, (0.9, 0.9, 0.04))), [(0.45, e2f.gray(0)), (0.75, e2f.gray(1))])
    col = nd.mix(nd.math("MULTIPLY", dirt, 0.30), e2f.rgba(*color), _scale(color, 0.55))
    col = nd.mix(nd.math("MULTIPLY", streak, 0.28), col, _scale(color, 0.35))
    panel = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", sep["Z"], 6.0)), 0.012)
    col = nd.mix(panel, col, _scale(color, 0.4))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.42, nd.math("MULTIPLY", dirt, 0.25)))
    nd.set(bsdf, "Normal", nd.bump(ribs, strength=0.5, distance=0.08))
    return mat


def mat_hull(name, color, rough=0.34, soot=0.0, panel=3.2):
    """Rocket skin: slightly glossy paint with panel seams (rings and staggered vertical joints), each panel a
    hair different, and faint streaks running along the body; `soot` dirties it, most of all toward the tail."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": 0.35, "Coat Roughness": 0.10})
    co = e2f.object_coords(nd)
    sep = _sep(nd, co)
    row = nd.math("DIVIDE", sep["X"], panel)
    ring = nd.math("LESS_THAN", nd.math("FRACT", row), 0.09 / panel)
    ang = nd.math("DIVIDE", nd.math("ARCTAN2", sep["Y"], sep["Z"]), 2 * math.pi)
    par = nd.math("FRACT", nd.math("MULTIPLY", nd.math("FLOOR", row), 0.5))
    u = nd.math("ADD", nd.math("MULTIPLY", ang, 8.0), par)
    vert = nd.math("LESS_THAN", nd.math("FRACT", u), 0.012)
    seam = nd.math("MAXIMUM", ring, vert)
    cell = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("FLOOR", row), cell.inputs["X"])
    nd.l.new(nd.math("FLOOR", u), cell.inputs["Y"])
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    nd.l.new(cell.outputs[0], wn.inputs["Vector"])
    streak = nd.noise(1.0, 5.0, 0.62, _map(nd, co, (0.045, 1.5, 1.5)))
    blot = nd.noise(0.35, 4.0, 0.5, co)
    tone = nd.math("ADD", 0.90, nd.math("MULTIPLY", wn.outputs["Value"], 0.10))
    mul = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs["A"].default_value = e2f.rgba(*color)
    nd.l.new(tone, mul.inputs["B"])
    base = mul.outputs["Result"]
    grime = nd.math("MULTIPLY", nd.ramp(streak, [(0.42, e2f.gray(0)), (0.78, e2f.gray(1))]), 0.16)
    base = nd.mix(grime, base, e2f.rgba(0.10, 0.095, 0.085))
    if soot:
        aft = nd.ramp(nd.math("DIVIDE", sep["X"], 46.0), [(0.0, e2f.gray(1)), (0.45, e2f.gray(0.45)), (1.0, e2f.gray(0.12))])
        sk = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("ADD", nd.math("MULTIPLY", streak, 1.1), nd.math("MULTIPLY", blot, 0.5)), aft), soot * 1.6, clamp=True)
        base = nd.mix(sk, base, e2f.rgba(0.022, 0.020, 0.018))
        rough_s = nd.mixf(sk, rough, 0.75)
    else:
        rough_s = rough
    nd.set(bsdf, "Base Color", nd.mix(seam, base, _scale(color, 0.42)))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough_s, nd.math("MULTIPLY", streak, 0.12)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("SUBTRACT", nd.math("MULTIPLY", blot, 0.05), seam), strength=0.35, distance=0.02))
    return mat


def mat_steel(name, color, rough=0.55, metallic=0.25, rust=0.25, soot=0.0, soot_h=80.0, bands=0.0, band_color=(0.62, 0.62, 0.60)):
    """Painted or galvanized structural steel outdoors: blotchy, streaked down, rust starting at spots.
    bands > 0 paints alternating bands that many meters tall (aviation marking); `soot` blackens it from the
    ground up to about soot_h."""
    mat, nd, bsdf = e2f.material(name, Metallic=metallic)
    co = e2f.object_coords(nd)
    sep = _sep(nd, co)
    var = nd.noise(0.13, 5.0, 0.6, co)
    streak = nd.ramp(nd.noise(1.0, 5.0, 0.6, _map(nd, co, (1.6, 1.6, 0.07))), [(0.40, e2f.gray(0)), (0.78, e2f.gray(1))])
    if bands:
        b = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", sep["Z"], 2 * bands)), 0.5)
        base = nd.mix(b, e2f.rgba(*band_color), e2f.rgba(*color))
    else:
        base = e2f.rgba(*color)
    col = nd.mix(nd.math("MULTIPLY", var, 0.35), base, e2f.rgba(color[0] * 0.55, color[1] * 0.55, color[2] * 0.58))
    col = nd.mix(nd.math("MULTIPLY", streak, 0.30), col, e2f.rgba(0.045, 0.040, 0.035))
    spots = nd.math("MULTIPLY", nd.ramp(nd.noise(0.9, 6.0, 0.72, co), [(0.63, e2f.gray(0)), (0.74, e2f.gray(1))]), rust)
    col = nd.mix(spots, col, e2f.rgba(0.17, 0.075, 0.03))
    r = nd.math("ADD", rough, nd.math("MULTIPLY", var, 0.2))
    if soot:
        s = nd.ramp(nd.math("ADD", nd.math("DIVIDE", sep["Z"], soot_h), nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(0.06, 5.0, 0.6, co), 0.5), 0.7)),
                    [(0.0, e2f.gray(1)), (0.55, e2f.gray(0.75)), (1.0, e2f.gray(0.12))])
        k = nd.math("MULTIPLY", s, soot, clamp=True)
        col = nd.mix(k, col, e2f.rgba(0.012, 0.011, 0.010))
        r = nd.mixf(k, r, 0.92)
        nd.set(bsdf, "Metallic", nd.mixf(k, metallic, 0.0))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Roughness", r)
    return mat


def mat_tank(name, color=(0.66, 0.67, 0.68), upright=True, seam=2.6):
    """White storage tank: weld seams, rust and grime running down from the seams and fittings."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": 0.25, "Coat Roughness": 0.2})
    co = e2f.object_coords(nd)
    sep = _sep(nd, co)
    ring = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", sep["X"], seam)), 0.05 / seam)
    streak = nd.ramp(nd.noise(1.0, 5.0, 0.62, _map(nd, co, (0.05, 1.3, 1.3) if upright else (1.2, 1.2, 0.06))), [(0.45, e2f.gray(0)), (0.80, e2f.gray(1))])
    blot = nd.noise(0.12, 5.0, 0.6, co)
    col = nd.mix(nd.math("MULTIPLY", blot, 0.22), e2f.rgba(*color), _scale(color, 0.62))
    col = nd.mix(nd.math("MULTIPLY", streak, 0.34), col, e2f.rgba(0.20, 0.13, 0.07))
    col = nd.mix(ring, col, _scale(color, 0.5))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.32, nd.math("MULTIPLY", blot, 0.2)))
    nd.set(bsdf, "Normal", nd.bump(ring, strength=0.3, distance=0.02))
    return mat


def mat_grating(name="grating", color=(0.09, 0.09, 0.095)):
    """Open steel floor grating, seen as a dark ribbed plate."""
    mat, nd, bsdf = e2f.material(name, Metallic=0.6, Roughness=0.55, **{"Base Color": e2f.rgba(*color)})
    sep = _sep(nd, e2f.object_coords(nd))
    ribs = nd.math("MAXIMUM", nd.math("SINE", nd.math("MULTIPLY", sep["X"], 60.0)), nd.math("SINE", nd.math("MULTIPLY", sep["Y"], 20.0)))
    nd.set(bsdf, "Normal", nd.bump(ribs, strength=0.6, distance=0.02))
    return mat


def mat_scrub(name="bush", burn=0.0):
    """Leaves of the low coastal scrub; each clump brings its own color in the `tint` attribute."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.75)
    at = nd.new("ShaderNodeAttribute", attribute_name="tint")
    co = e2f.object_coords(nd)
    leaf = nd.noise(3.0, 3.0, 0.7, co)
    col = nd.mix(nd.math("MULTIPLY", leaf, 0.55), at.outputs["Color"], e2f.rgba(0.012, 0.018, 0.008))
    if burn:
        sep = _sep(nd, co)
        r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep["X"], 2.0), nd.math("POWER", sep["Y"], 2.0)))
        k = nd.ramp(nd.math("DIVIDE", r, 330.0), [(0.3, e2f.gray(1)), (1.0, e2f.gray(0))])
        col = nd.mix(nd.math("MULTIPLY", k, burn), col, e2f.rgba(0.014, 0.012, 0.010))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Normal", nd.bump(leaf, strength=0.8, distance=0.15))
    return mat


# ----------------------------------------------------------------------------- the rocket


BELL = [(0.55, 0.0), (0.55, 0.42), (0.20, 0.36), (-0.30, 0.50), (-0.62, 0.62), (-0.66, 0.67), (-0.74, 0.69), (-0.78, 0.68), (-1.00, 0.76),
        (-1.32, 0.84), (-1.36, 0.885), (-1.44, 0.905), (-1.48, 0.885), (-1.70, 0.92), (-2.14, 0.97), (-2.18, 1.01), (-2.30, 1.01),
        (-2.30, 0.93), (-1.70, 0.87), (-1.00, 0.71), (-0.30, 0.45), (0.20, 0.30), (0.45, 0.0)]


def build_rocket(col, M, fairing=True):
    """Two stages, seven engines, 98 m. Returns the root empty (base of the aft skirt, axis up).
    fairing=False leaves the nose cone off (the two stages end flat at 74 m).
    M needs "white", "dark", "bell" and "steel". Parts of the upper stage have names starting with "stage2"."""
    root = e2f.empty("rocket", (0, 0, DECK_Z), col)
    # first stage: dark aft section, white tank, dark interstage
    vlathe("stage1", [(0.0, 0.0), (0.0, R + 0.25), (1.2, R + 0.25), (2.2, R), (7.0, R), (52.0, R), (57.6, R), (57.6, 0.0)],
           96, col, [M["white"], M["dark"]], [1, 1, 1, 1, 0, 1, 1, 1], parent=root)
    # upper stage and fairing
    nose = [(74.0 + 24.0 * t, R * math.cos(t * math.pi / 2) ** 0.62) for t in [i / 14 for i in range(15)]]
    prof = [(57.6, 0.0), (57.6, R - 0.03), (58.0, R), (74.0, R)] + (nose[1:-1] + [(ROCKET_H, 0.0)] if fairing else [(74.0, 0.0)])
    vlathe("stage2", prof, 96, col, [M["white"], M["dark"]], [1, 1, 0] + [0] * (len(prof) - 3), parent=root)
    vlathe("fairing_seam", [(74.0, R + 0.02), (74.0, R + 0.05), (74.35, R + 0.05), (74.35, R + 0.02)], 96, col, [M["dark"]], parent=root)
    # weld lands, stiffener rings and a few fittings: small, but they catch the light and give the hull its scale
    g1, g2 = Geo(), Geo()
    for z in (9.5, 14.0, 21.0, 27.5, 34.0, 40.5, 47.0, 51.4):
        g1.ring((0, 0), R - 0.02, R + 0.035, z, z + 0.22, 0, 96)
    g1.ring((0, 0), R - 0.02, R + 0.05, 7.0, 7.3, 1, 96)
    g1.ring((0, 0), R - 0.02, R + 0.06, 51.9, 52.2, 1, 96)
    g1.ring((0, 0), R - 0.02, R + 0.06, 57.2, 57.55, 1, 96)
    for a in (35, 145, 215, 325):   # vent and fill fittings, access doors
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        g1.box(((R + 0.02) * c, (R + 0.02) * s, 5.0), (0.16, 0.9, 1.3), 1, math.radians(a))
        g1.tube(((R - 0.1) * c, (R - 0.1) * s, 30.0 + a * 0.02), ((R + 0.16) * c, (R + 0.16) * s, 30.0 + a * 0.02), 0.14, 1, 10)
    for z in (61.5, 65.5, 69.5):
        g2.ring((0, 0), R - 0.02, R + 0.03, z, z + 0.2, 0, 96)
    for a in (60, 240):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        g2.box(((R + 0.01) * c, (R + 0.01) * s, 60.0), (0.12, 0.9, 0.7), 1, math.radians(a))
    g2.box((R * 0.0, R + 0.03, 68.0), (0.5, 0.14, 11.0), 0)       # upper-stage systems tunnel
    g1.finish("stage1_fittings", col, [M["white"], M["dark"]], smooth=True, parent=root)
    g2.finish("stage2_fittings", col, [M["white"], M["dark"]], smooth=True, parent=root)
    # seven engines: one in the middle, six around it
    for i, (x, y) in enumerate(ENGINES):
        vlathe(f"bell_{i}", BELL, 48, col, [M["bell"]], loc=(x, y, -0.25), parent=root)
        vlathe(f"powerhead_{i}", [(0.3, 0.0), (0.3, 0.52), (0.42, 0.62), (0.52, 0.62), (0.56, 0.50), (0.80, 0.50), (0.84, 0.66), (0.96, 0.70), (1.2, 0.70), (1.2, 0.0)],
               24, col, [M["steel"]], loc=(x, y, -0.25), parent=root)
    vlathe("heat_shield", [(0.0, 0.0), (0.0, R + 0.2), (0.25, R + 0.2), (0.25, 0.0)], 96, col, [M["dark"]], loc=(0, 0, 0.05), parent=root)
    # under the heat shield: a closeout boot round each engine, ribs, and the pipes that feed the engines
    gp = Geo()
    for i, (x, y) in enumerate(ENGINES):
        gp.ring((x, y), 0.62, 1.12, -0.02, 0.07, 1, 32)
        gp.ring((x, y), 0.55, 0.80, -0.22, 0.0, 1, 24)
        a0 = math.atan2(y, x) if i else 0.5
        for k, (da, rr, zl) in enumerate(((0.9, 0.11, -0.62), (-0.9, 0.09, -0.62), (2.6, 0.07, -1.75))):
            a = a0 + da
            ca, sa = math.cos(a), math.sin(a)
            rb = 0.56 if k < 2 else 0.99      # where the pipe meets the bell
            gp.pipe([(x + 0.98 * ca, y + 0.98 * sa, 0.06), (x + 0.98 * ca, y + 0.98 * sa, -0.30), (x + rb * ca, y + rb * sa, zl)], rr, 0, 8)
        for da in (math.pi / 2, math.pi):   # gimbal actuators
            a = a0 + da + 0.4
            gp.tube((x + 1.02 * math.cos(a), y + 1.02 * math.sin(a), 0.02), (x + 0.58 * math.cos(a), y + 0.58 * math.sin(a), -0.72), 0.045, 0, 6)
    for k in range(12):
        a = math.radians(30 * k + 15)
        gp.beam((1.3 * math.cos(a), 1.3 * math.sin(a), 0.03), ((R + 0.1) * math.cos(a), (R + 0.1) * math.sin(a), 0.03), 0.10, 0, h=0.10)
    gp.ring((0, 0), R - 0.25, R + 0.15, -0.06, 0.06, 0, 72)
    gp.ring((0, 0), 1.22, 1.34, -0.03, 0.06, 0, 48)
    gp.finish("engine_plumbing", col, [M["steel"], M["dark"]], smooth=True, parent=root).location = (0, 0, 0)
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


# ----------------------------------------------------------------------------- ground, sea, vegetation


def _vnoise(x, y, scale, seed=0.0):
    """Smooth 2D value noise on numpy arrays, 0..1."""
    x, y = x * scale, y * scale
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(a, b):
        v = np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453
        return v - np.floor(v)

    return (h(ix, iy) * (1 - fx) + h(ix + 1, iy) * fx) * (1 - fy) + (h(ix, iy + 1) * (1 - fx) + h(ix + 1, iy + 1) * fx) * fy


def on_pavement(x, y):
    """True where the ground is paved, built on or dug out, so nothing grows there (numpy arrays)."""
    apron = (x > -136) & (x < 116) & (y > -116) & (y < 166)
    road = (x > 100) & (x < HANGAR_X + 150) & (np.abs(y) < 17)
    hangar = (x > HANGAR_X - 60) & (x < HANGAR_X + 140) & (y > -48) & (y < 112)
    side = (x > -168) & (x < -132) & (y > -360) & (y < -40)
    farm = (x > -190) & (x < -100) & (y > 30) & (y < 125)
    trench = (np.abs(x) < 16) & (y > -150) & (y < 0)
    tracks = (np.abs(x - 160) < 6) & (y > 0) & (y < 520) | (np.abs(y - 330) < 6) & (x > 90) & (x < 1000)
    return apron | road | hangar | side | farm | trench | tracks


def scrub(col, burn=0.0, seed=7, count=400000):
    """Low coastal vegetation as one mesh: flat leafy mounds with blades standing out of them, clustered in drifts
    with bare sand between. Built with numpy (a loop of mesh operators took minutes)."""
    rng = np.random.default_rng(seed)
    # denser near the pad and the road, where the cameras are
    n_near = int(count * 0.6)
    x = np.concatenate([rng.uniform(-420, 640, n_near), rng.uniform(-1100, 1300, count - n_near)])
    y = np.concatenate([rng.uniform(-372, 420, n_near), rng.uniform(-372, 1100, count - n_near)])
    drift = _vnoise(x, y, 0.012, 1.0) * 0.65 + _vnoise(x, y, 0.05, 2.0) * 0.35
    keep = (drift > 0.18) & ~on_pavement(x, y)
    x, y, drift = x[keep], y[keep], drift[keep]
    n = len(x)
    size = rng.uniform(0.35, 0.95, n) * np.where(rng.random(n) < 0.06, 2.0, 1.0) * (0.7 + drift)
    # per-clump color: olive, sage, yellow-green, with some dry tan
    hue = rng.random(n)
    val = rng.uniform(0.55, 1.25, n)
    green = np.stack([0.050 + 0.07 * hue, 0.085 + 0.05 * hue, 0.030 + 0.012 * hue], 1) * val[:, None]
    dry = np.stack([0.26 * val, 0.21 * val, 0.11 * val], 1)
    is_dry = (rng.random(n) < 0.22)[:, None]
    tint = green * 0.8
    # mounds: a jittered icosahedron, flattened
    t = (1 + 5 ** 0.5) / 2
    tv = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)
    tv /= np.linalg.norm(tv[0])
    tf = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
                   (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    jit = rng.uniform(0.45, 1.6, (n, 12, 1))
    sc = np.stack([size * rng.uniform(0.8, 1.3, n), size * rng.uniform(0.8, 1.3, n), size * rng.uniform(0.16, 0.30, n)], 1)
    mv = tv[None] * jit * sc[:, None, :]
    mv[:, :, 0] += x[:, None]
    mv[:, :, 1] += y[:, None]
    mv[:, :, 2] += (size * 0.06)[:, None]
    mf = tf[None] + (np.arange(n) * 12)[:, None, None]
    # blades: thin triangles fanning up and out of each mound
    nb = 24
    az = rng.uniform(0, 2 * np.pi, (n, nb))
    el = rng.uniform(0.22, 1.45, (n, nb))
    ln = rng.uniform(0.5, 1.15, (n, nb)) * size[:, None]
    d = np.stack([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)], 2)
    side = np.stack([-np.sin(az), np.cos(az), np.zeros_like(az)], 2) * (0.045 * size)[:, None, None]
    base = np.stack([x, y, size * 0.12], 1)[:, None, :] + d * (0.12 * size)[:, None, None]
    tip = base + d * ln[:, :, None]
    bv = np.stack([base - side, base + side, tip], 2).reshape(n, nb * 3, 3)
    bf = (np.arange(nb * 3).reshape(nb, 3))[None] + (n * 12 + np.arange(n) * nb * 3)[:, None, None]
    verts = np.concatenate([mv.reshape(-1, 3), bv.reshape(-1, 3)])
    faces = np.concatenate([mf.reshape(-1, 3), bf.reshape(-1, 3)])
    me = bpy.data.meshes.new("scrub")
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 3, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), 3, dtype=np.int32))
    smooth = np.zeros(len(faces), bool)
    smooth[: n * 20] = True
    me.polygons.foreach_set("use_smooth", smooth)
    me.update(calc_edges=True)
    ca = me.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
    blade_tint = np.repeat(np.where(is_dry, dry, green) * rng.uniform(0.9, 1.7, (n, 1)), nb * 3, axis=0)
    cols = np.concatenate([np.repeat(tint, 12, axis=0), blade_tint])
    ca.data.foreach_set("color", np.concatenate([cols, np.ones((len(cols), 1))], 1).ravel())
    me.materials.append(mat_scrub("bush", burn))
    return e2f.link(bpy.data.objects.new("scrub", me), col)


def terrain(col, M):
    """Ground with the trench cut out of it, the beach, the sea, the apron and the roads."""
    hw, y0, y1, depth = TRENCH
    g = Geo()
    xs = [-8000.0, -hw, hw, 8000.0]
    ys = [-380.0, y0, y1, 15600.0]
    for i in range(3):
        for j in range(3):
            if i == 1 and j == 1:
                continue
            g.quad((xs[i], ys[j], 0.0), (xs[i + 1], ys[j], 0.0), (xs[i + 1], ys[j + 1], 0.0), (xs[i], ys[j + 1], 0.0))
    g.finish("ground", col, [M["ground"]], recalc=False)
    g = Geo()
    g.quad((-8000, -470.0, -2.4), (8000, -470.0, -2.4), (8000, -380.0, 0.0), (-8000, -380.0, 0.0))
    g.finish("beach", col, [M["sand"]], recalc=False)
    g = Geo()
    g.quad((-15000, -30000.0, -1.2), (15000, -30000.0, -1.2), (15000, -400.0, -1.2), (-15000, -400.0, -1.2))
    g.finish("sea", col, [M["sea"]], recalc=False)
    # apron: one slab with the trench cut out, so the joints and stains line up across it
    g = Geo()
    xs = [-130.0, -hw, hw, 110.0]
    ys = [-110.0, y0, y1, 160.0]
    for i in range(3):
        for j in range(3):
            if i == 1 and j == 1:
                continue
            g.quad((xs[i], ys[j], 0.03), (xs[i + 1], ys[j], 0.03), (xs[i + 1], ys[j + 1], 0.03), (xs[i], ys[j + 1], 0.03))
    for a, b in (((-130, -110), (110, -110)), ((110, -110), (110, 160)), ((110, 160), (-130, 160)), ((-130, 160), (-130, -110))):
        g.quad((a[0], a[1], -0.3), (b[0], b[1], -0.3), (b[0], b[1], 0.03), (a[0], a[1], 0.03))
    g.finish("apron", col, [M["apron"]], recalc=False)
    road = e2f.box("road", (HANGAR_X - 110 + 20, 26, 0.6), ((HANGAR_X + 130) / 2, 0, -0.26), col, M["road"], bevel=0)
    e2f.box("road_side", (26, 300, 0.6), (-150, -200, -0.27), col, M["road"], bevel=0)
    # the trench: walls, floor, the ramp up to grade at the sea end
    g = Geo()
    yr = -46.0   # the ramp starts here
    for sx in (-1, 1):
        x = sx * hw
        g.quad((x, y1, 0.03), (x, yr, 0.03), (x, yr, -depth), (x, y1, -depth))
        g.add([(x, yr, 0.03), (x, y0, 0.03), (x, yr, -depth)], [(0, 1, 2)])
    g.quad((-hw, y1, 0.03), (hw, y1, 0.03), (hw, y1, -depth), (-hw, y1, -depth))
    g.quad((-hw, y1, -depth), (hw, y1, -depth), (hw, yr, -depth), (-hw, yr, -depth))
    g.quad((-hw, yr, -depth), (hw, yr, -depth), (hw, y0, 0.03), (-hw, y0, 0.03))
    g.finish("trench", col, [M["trench"]], recalc=False)
    return road


# ----------------------------------------------------------------------------- the complex


def build_pad(state="DAY", te="upright", rocket=True, lightning=True, erector=True, hangar_roof=True, wet=None, vegetation=True, door_open=None):
    """Build the whole complex into the current scene. te: 'upright', 'back' (leaned back), 'raise' (halfway) or
    'rollout' (lying on the road with the rocket on it). wet: 0..1, rain on the concrete (default: a little at night).
    Returns a dict of the main objects, the materials ("M"), the collection ("col"), the floodlight positions
    ("floods"), the work-lamp positions ("lamps") and the red aviation lights ("beacons")."""
    after = state == "AFTER"
    night = state in ("NIGHT", "HOTFIRE", "FIREBALL")
    dusk = state == "DUSK"
    if wet is None:
        wet = 0.75 if night else 0.0
    if door_open is None:
        door_open = te == "rollout" or not hangar_roof
    col = e2f.collection("pad")
    burnt = 1.0 if after else 0.0
    M = {
        "white": mat_hull("hull_white", (0.70, 0.70, 0.68)),
        "dark": mat_hull("hull_dark", (0.035, 0.037, 0.042), rough=0.42),
        "bell": e2f.mat_metal("bell", (0.33, 0.27, 0.23), rough=0.38, aniso=0.3),
        "steel": e2f.mat_metal("steel", (0.30, 0.30, 0.31), rough=0.45, aniso=0.0),
        "tower": mat_steel("tower_paint", (0.30, 0.31, 0.33), rough=0.55, metallic=0.3, rust=0.3, soot=0.9 * burnt, soot_h=62.0),
        "grating": mat_grating(),
        "pipe": e2f.mat_plain("pipe_silver", (0.55, 0.56, 0.57), rough=0.32, metallic=0.9),
        "rail": mat_steel("rail_yellow", (0.50, 0.36, 0.03), rough=0.5, metallic=0.0, rust=0.2, soot=0.9 * burnt, soot_h=62.0),
        "erector": mat_steel("erector_paint", (0.13, 0.20, 0.30), rough=0.5, metallic=0.2, rust=0.2),
        "mast": mat_steel("mast_paint", (0.26, 0.26, 0.25), rough=0.55, metallic=0.4, rust=0.3),
        "aviation": mat_steel("aviation_paint", (0.55, 0.07, 0.03), rough=0.5, metallic=0.1, rust=0.15, bands=18.75),
        "tank": mat_tank("tank_white"),
        "tank_h": mat_tank("tank_white_h", upright=False),
        "apron": mat_pad_concrete("apron", scorch=1.0 if after else 0.5, scorch_r=150.0 if after else 46.0, tone=0.27, wet=wet, marks=1.0, warm=1.04),
        "road": mat_asphalt("road", wet=wet),
        "mount": mat_pad_concrete("mount", scorch=1.0 if after else 0.6, joint=5.0, tone=0.20, scorch_r=150.0 if after else 30.0, wet=wet * 0.6),
        "trench": mat_pad_concrete("trench_wall", scorch=1.0, joint=6.0, tone=0.15, scorch_r=140.0),
        "floor": mat_pad_concrete("hangar_floor", joint=10.0, tone=0.16),
        "ground": mat_ground(burn=0.9 * burnt),
        "sand": mat_sand(),
        "sea": mat_sea(night=night),
        "hangar": mat_siding("hangar_siding", (0.50, 0.54, 0.58)),
        "roof": mat_siding("roof", (0.24, 0.25, 0.26), rib=3.0),
        "door": mat_siding("door", (0.16, 0.19, 0.22), rib=2.0),
        "plinth": mat_pad_concrete("plinth", joint=6.0, tone=0.12),
        "soot": e2f.mat_plain("soot", (0.012, 0.012, 0.012), rough=0.9),
        "rubber": e2f.mat_plain("rubber", (0.016, 0.016, 0.017), rough=0.8),
        "chrome": e2f.mat_plain("chrome", (0.75, 0.75, 0.76), rough=0.12, metallic=1.0),
        "yellow": e2f.mat_paint("machine_yellow", (0.55, 0.36, 0.04), rough=0.5, wear=0.5),
        "line": e2f.mat_plain("line_yellow", (0.50, 0.37, 0.04), rough=0.6),
        "hose": e2f.mat_plain("hose", (0.03, 0.03, 0.032), rough=0.55),
    }
    lit = 60.0 if night else (22.0 if dusk else 0.5)
    lamp_mat, _ = e2f.mat_emission("lamp", (1.0, 0.95, 0.86), lit)
    work_mat, _ = e2f.mat_emission("work_lamp", (1.0, 0.80, 0.55), 20.0 if night else (9.0 if dusk else 0.4))
    red_mat, _ = e2f.mat_emission("beacon_red", (1.0, 0.04, 0.02), 90.0 if (night or dusk) else 3.0)
    M["lamp"], M["work_lamp"], M["beacon"] = lamp_mat, work_mat, red_mat
    out = {"M": M, "col": col, "lamps": [], "beacons": []}
    standing = rocket and te in ("upright", "back")     # the rocket is on the table

    out["road"] = terrain(col, M)
    if vegetation:
        scrub(col, burn=0.85 * burnt)
    hw, ty0, ty1, depth = TRENCH

    # ---- launch table: a slab with a round hole on four legs, standing over the head of the trench
    plate_with_hole("deck", 22.0, 4.6, DECK_Z - 1.6, DECK_Z, col, M["mount"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            e2f.box(f"deck_leg_{sx}_{sy}", (3.2, 3.2, DECK_Z - 1.6), (sx * 9.2, sy * 9.2, (DECK_Z - 1.6) / 2), col, M["mount"], bevel=0.08)
    g = Geo()   # 0 steel, 1 clamp yellow, 2 rail yellow, 3 chrome, 4 hose, 5 line
    # hold-down ring with bolts, steel deck plates round it, a painted keep-out ring
    g.ring((0, 0), R + 0.15, R + 0.95, DECK_Z, DECK_Z + 0.9, 0, 96)
    g.ring((0, 0), R + 0.95, R + 1.45, DECK_Z, DECK_Z + 0.14, 0, 96)
    g.ring((0, 0), 4.55, 4.75, DECK_Z - 1.75, DECK_Z + 0.02, 0, 96)
    g.ring((0, 0), 7.9, 8.2, DECK_Z, DECK_Z + 0.012, 5, 96)
    for k in range(64):
        a = 2 * math.pi * (k + 0.5) / 64
        g.tube(((R + 1.22) * math.cos(a), (R + 1.22) * math.sin(a), DECK_Z + 0.12), ((R + 1.22) * math.cos(a), (R + 1.22) * math.sin(a), DECK_Z + 0.24), 0.07, 0, 6)
        g.tube(((R + 0.55) * math.cos(a), (R + 0.55) * math.sin(a), DECK_Z + 0.88), ((R + 0.55) * math.cos(a), (R + 0.55) * math.sin(a), DECK_Z + 0.98), 0.06, 0, 6)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        ca, sa = math.cos(a), math.sin(a)

        def P3(r, t, z, ca=ca, sa=sa):   # a point at radius r, sideways offset t, height z
            return Vector((r * ca - t * sa, r * sa + t * ca, DECK_Z + z))

        g.box(P3(R + 1.25, 0, 0.55), (1.5, 1.1, 1.1), 1, a)                      # clamp housing
        g.box(P3(R + 1.6, 0, 0.09), (2.4, 1.8, 0.18), 0, a)                        # its base plate, bolted down
        for (dr, dt) in ((0.6, -0.75), (0.6, 0.75), (2.6, -0.75), (2.6, 0.75), (1.6, -0.75), (1.6, 0.75)):
            g.tube(P3(R + dr, dt, 0.18), P3(R + dr, dt, 0.30), 0.075, 3, 6)
        for t in (-0.62, 0.62):                                                    # gussets on the housing's sides
            g.beam(P3(R + 2.0, t, 0.18), P3(R + 2.55, t, 0.18), 0.08, 0, h=0.0)
            g.beam(P3(R + 2.0, t, 0.95), P3(R + 2.6, t, 0.2), 0.08, 0, h=0.12)
        for t in (-0.42, 0.42):                                                    # two cheek plates and the jaw between them
            g.beam(P3(R + 1.7, t, 0.5), P3(R + 0.55, t, 1.75), 0.14, 0, h=0.75)
        g.beam(P3(R + 0.95, 0, 1.45), P3(R + 0.22, 0, 1.52), 0.62, 1, h=0.5)       # the jaw on the rocket's base ring
        g.tube(P3(R + 0.75, -0.6, 1.6), P3(R + 0.75, 0.6, 1.6), 0.11, 3, 10)       # pivot pin
        g.tube(P3(R + 2.35, 0, 0.35), P3(R + 1.75, 0, 1.0), 0.20, 0, 10)           # hydraulic cylinder and its rod
        g.tube(P3(R + 1.75, 0, 1.0), P3(R + 1.25, 0, 1.55), 0.09, 3, 8)
        g.box(P3(R + 2.45, 0, 0.2), (0.6, 0.8, 0.4), 0, a)
        g.hose(P3(R + 2.4, 0.3, 0.45), P3(R + 3.6, 0.9, 0.08), 0.25, 0.035, 4, 6, 6)
    # handrail round the deck (open toward the transporter-erector), kick plates
    e = 10.8
    g.rail([(e, 3.5, DECK_Z), (e, e, DECK_Z), (-e, e, DECK_Z), (-e, -e, DECK_Z), (e, -e, DECK_Z), (e, -3.5, DECK_Z)], 2, post=1.8, w=0.06)
    # deluge: a ring main on the deck with six tall nozzles ("rainbirds") aimed at the base of the rocket
    ringp = [(8.9 * math.cos(math.radians(a)), 8.9 * math.sin(math.radians(a)), DECK_Z + 0.45) for a in range(20, 341, 10)]
    g.pipe(ringp, 0.28, 0, 10)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        b = Vector((8.9 * math.cos(a), 8.9 * math.sin(a), DECK_Z + 0.45))
        elbow = b + Vector((0, 0, 3.0))
        g.pipe([b, elbow, elbow + Vector((-1.5 * math.cos(a), -1.5 * math.sin(a), 0.7))], 0.22, 0, 10)
        g.tube(elbow + Vector((-1.5 * math.cos(a), -1.5 * math.sin(a), 0.7)), elbow + Vector((-1.9 * math.cos(a), -1.9 * math.sin(a), 0.88)), 0.22, 3, 10, r2=0.34)
    # two tail service masts with umbilicals to the aft skirt
    for sy in (-1, 1):
        g.box((-1.6, sy * 7.0, DECK_Z + 1.7), (1.1, 0.9, 3.4), 0)
        g.box((-1.6, sy * 6.45, DECK_Z + 2.9), (0.9, 0.3, 0.9), 1)
        g.beam((-1.6, sy * 7.5, DECK_Z), (-1.6, sy * 9.6, DECK_Z + 2.6), 0.2, 0)
        if standing:
            for dx, rr in ((-0.35, 0.10), (0.0, 0.14), (0.35, 0.08)):
                g.hose((-1.6 + dx, sy * 6.3, DECK_Z + 2.9), (-1.0 + dx, sy * (R + 0.15), DECK_Z + 2.5), 0.6, rr, 4, 8, 8)
    # under the deck: girders round the hole, a pipe header, stairs up from the ground
    for k in range(8):
        a = math.radians(45 * k)
        g.beam((4.9 * math.cos(a), 4.9 * math.sin(a), DECK_Z - 1.9), (10.2 * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), 10.2 * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a))), DECK_Z - 1.9), 0.35, 0, h=0.6)
    g.pipe([(-6.6, -7.2, DECK_Z - 2.1), (-6.6, 7.0, DECK_Z - 2.1), (6.6, 7.0, DECK_Z - 2.1), (6.6, -7.2, DECK_Z - 2.1)], 0.2, 0, 8)
    g.stair((-6.0, 12.6, 0.05), (2.0, 12.6, DECK_Z), (0, 1, 0), 1.3, 0)
    g.box((3.2, 12.6, DECK_Z - 0.06), (2.4, 3.4, 0.12), 0)
    g.finish("deck_fittings", col, [M["steel"], M["yellow"], M["rail"], M["chrome"], M["hose"], M["line"]], smooth=True)
    lg = Geo()   # every small work lamp of the complex: 0 housing, 1 lens
    for (x, y) in ((6.2, 6.2), (-6.2, 6.2), (6.2, -6.2), (-6.2, -6.2), (0, 7.0), (0, -7.0)):
        lg.box((x, y, DECK_Z - 1.72), (0.7, 0.35, 0.18), 0)
        lg.box((x, y, DECK_Z - 1.83), (0.6, 0.28, 0.05), 1)
    out["lamps"] += [(5.5, 5.5, DECK_Z - 2.2, 1.0), (-5.5, -5.5, DECK_Z - 2.2, 1.0)]

    # ---- the flame trench: a steel-faced deflector under the table, curbs and rails along the open trench
    e2f.prism("deflector", [(ty1, -depth), (ty1, -0.4), (5.0, -0.9), (2.0, -2.2), (-2.0, -4.2), (-7.0, -6.0), (-14.0, -6.9), (-14.0, -depth)],
              -hw + 0.05, hw - 0.05, col, e2f.mat_plain("deflector_steel", (0.02, 0.02, 0.022) if after else (0.05, 0.045, 0.04), rough=0.55, metallic=0.7), bevel=0.05)
    g = Geo()
    for sx in (-1, 1):
        g.box((sx * (hw + 0.3), (ty0 - 11.5) / 2, 0.55), (0.5, abs(ty0) - 11.5, 1.1), 0)
        g.rail([(sx * (hw + 0.3), -11.5, 1.1), (sx * (hw + 0.3), ty0, 1.1)], 1, h=0.5, post=3.0, w=0.06)
        g.pipe([(sx * (hw + 1.5), -11.5, 0.5), (sx * (hw + 1.5), ty0 + 6, 0.5)], 0.25 if sx > 0 else 0.18, 2, 8)
        for y in range(-16, int(ty0), -12):
            g.box((sx * (hw + 1.5), y, 0.14), (0.7, 0.5, 0.28), 0)
    g.box((0, ty0 - 0.3, 0.55), (2 * hw + 1.1, 0.5, 1.1), 0)
    # water bars across the trench: the deluge pipes that drown the exhaust
    for y in (-13.0, -19.0):
        g.pipe([(-hw, y, -1.2), (hw, y, -1.2)], 0.22, 2, 8)
    g.finish("trench_fittings", col, [M["mount"], M["rail"], M["pipe"]], smooth=True)

    # ---- support tower on the -X side, three arms to the rocket
    TX, TY, TS, TH = TOWER
    tower = lattice("tower", lambda z: [Vector((TX + sx * TS, TY + sy * TS, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.0, TH, 6.0, 0.55, col, M["tower"])
    e2f.box("tower_core", (4.2, 4.2, TH - 2), (TX - 1.0, TY, TH / 2), col, mat_siding("tower_core_siding", (0.16, 0.16, 0.16) if after else (0.42, 0.44, 0.46), rib=5.0), bevel=0.05)
    e2f.box("tower_top", (12.5, 12.5, 1.0), (TX, TY, TH + 0.5), col, M["tower"], bevel=0.05)
    g = Geo()    # 0 tower steel, 1 grating, 2 pipe, 3 rail, 4 dark tray
    h = TS + 0.5
    for z in range(6, int(TH), 6):
        g.box((TX, TY, z - 0.07), (2 * h, 2 * h, 0.14), 1)
        g.rail([(TX - h, TY - h, z), (TX + h, TY - h, z), (TX + h, TY + h, z), (TX - h, TY + h, z), (TX - h, TY - h, z)], 3, post=2.6, w=0.06)
    g.rail([(TX - 6.1, TY - 6.1, TH + 1), (TX + 6.1, TY - 6.1, TH + 1), (TX + 6.1, TY + 6.1, TH + 1), (TX - 6.1, TY + 6.1, TH + 1), (TX - 6.1, TY - 6.1, TH + 1)], 3, post=2.4, w=0.06)
    # stairs up the land side (+Y), in their own slim frame
    sy0, sy1 = TY + h + 0.8, TY + h + 2.2
    for z in range(0, int(TH), 6):
        g.stair((TX - 3.8, sy0, z), (TX + 3.8, sy0, z + 3.0), (0, 1, 0), 1.1, 0)
        g.stair((TX + 3.8, sy1, z + 3.0), (TX - 3.8, sy1, z + 6.0), (0, 1, 0), 1.1, 0)
        g.box((TX + 4.6, (sy0 + sy1) / 2, z + 2.95), (1.6, 2.6, 0.1), 1)
        g.box((TX - 4.6, (sy0 + sy1) / 2, z + 5.95), (1.6, 2.6, 0.1), 1)
    for sx in (-5.4, 5.4):
        for y in (TY + h + 0.15, TY + h + 2.9):
            g.beam((TX + sx, y, 0), (TX + sx, y, TH), 0.22, 0)
    for z in range(6, int(TH) + 1, 6):
        g.beam((TX - 5.4, TY + h + 2.9, z), (TX + 5.4, TY + h + 2.9, z), 0.16, 0)
        for sx in (-5.4, 5.4):
            g.beam((TX + sx, TY + h + 0.15, z), (TX + sx, TY + h + 2.9, z), 0.16, 0)
    # propellant and water lines up the face toward the rocket, cable trays beside them
    px = TX + TS + 0.55
    for y, rr, top in ((-3.9, 0.30, 86.0), (-3.1, 0.22, 68.0), (-2.4, 0.16, 86.0), (-1.8, 0.12, 100.0)):
        g.tube((px, y, 0.3), (px, y, top), rr, 2, 10)
        for z in range(6, int(top), 6):
            g.tube((px, y, z - 0.12), (px, y, z + 0.12), rr * 1.45, 2, 10)
            g.beam((px - 0.6, y, z - 0.5), (px + rr, y, z - 0.5), 0.1, 0)
    for y in (2.4, 3.4):
        g.beam((px, y, 0.3), (px, y, 102.0), 0.6, 4, h=0.12)
    for y in (-2.0, 0.0, 2.0):          # the sea side carries its share too
        g.tube((TX + y, TY - TS - 0.55, 0.3), (TX + y, TY - TS - 0.55, 96.0), 0.2, 2, 8)
    # crown: a small jib crane and the lightning rod's footing
    g.beam((TX - 2.0, TY + 2.5, TH + 1.0), (TX - 2.0, TY + 2.5, TH + 6.0), 0.5, 0)
    g.beam((TX - 2.0, TY + 2.5, TH + 5.6), (TX + 7.5, TY + 2.5, TH + 5.6), 0.4, 0, h=0.5)
    g.beam((TX - 2.0, TY + 2.5, TH + 1.5), (TX + 4.0, TY + 2.5, TH + 5.4), 0.2, 0)
    g.box((TX, TY, TH + 1.6), (2.0, 2.0, 1.2), 0)
    # three arms to the rocket: box trusses with a walkway, an umbilical plate, and hoses drooping across the gap
    for i, z in enumerate((30.0, 66.0, 84.0)):
        x0 = TX + TS
        x1 = -R - 0.5
        if not standing:
            x1 = x0 + (x1 - x0) * (0.4 if after else 0.55)
        drop = (2.4 + i) if after else 0.0
        A = lambda x, y, dz: Vector((x, y, z + dz - drop * (x - x0) / max(0.1, x1 - x0)))  # noqa: E731
        for sy in (-1.5, 1.5):
            g.beam(A(x0, sy, 0), A(x1, sy, 0), 0.32, 0)
            g.beam(A(x0, sy, 2.6), A(x1, sy, 2.6), 0.26, 0)
            n = max(2, int((x1 - x0) / 2.0))
            for k in range(n + 1):
                xa = x0 + (x1 - x0) * k / n
                g.beam(A(xa, sy, 0), A(xa, sy, 2.6), 0.16, 0)
                if k < n:
                    xb = x0 + (x1 - x0) * (k + 1) / n
                    g.beam(A(xa, sy, 0), A(xb, sy, 2.6), 0.12, 0)
        g.beam(A(x0, 0, 0.1), A(x1, 0, 0.1), 2.9, 1, h=0.1)
        g.beam(A(x0, 0, 6.0), A(x1, 1.5, 2.6), 0.2, 0)
        g.beam(A(x0, 0, 6.0), A(x1, -1.5, 2.6), 0.2, 0)
        g.box(tuple(A(x1 + 0.1, 0, 1.3)), (0.5, 3.4, 2.9), 0)
        if standing:
            for y, rr in ((-1.1, 0.11), (-0.5, 0.16), (0.3, 0.09), (1.0, 0.13)):
                g.hose(A(x0, y, -0.2), (-R - 0.05, y * 0.7, z - 0.6), 2.2, rr, 4, 10, 8)
    g.finish("tower_fittings", col, [M["tower"], M["grating"], M["pipe"], M["rail"], M["soot"] if after else M["door"]], smooth=False)
    # work lamps on every level (a lens that glows; pad lights are added for some of them in light_state)
    for z in range(6, int(TH) + 1, 6):
        for (x, y) in ((TX - h + 0.5, TY + h + 0.2), (TX + h - 0.5, TY + h + 0.2), (TX + h + 0.2, TY - h + 0.6), (TX - h + 0.5, TY - h - 0.2)):
            lg.box((x, y, z + 2.5), (0.55, 0.3, 0.16), 0)
            lg.box((x, y, z + 2.40), (0.46, 0.22, 0.05), 1)
        if z % 12 == 0:
            out["lamps"].append((TX + 0.5, TY + h + 1.6, z + 2.2, 1.0))
            out["lamps"].append((TX + h + 1.2, TY - 1.0, z + 2.2, 0.7))
    vlathe("tower_rod", [(0.0, 0.0), (0.0, 0.35), (16.0, 0.08), (16.0, 0.0)], 12, col, [M["mast"]], loc=(TX, TY, TH + 1.0))
    out["beacons"] += [(TX, TY, TH + 17.2), (TX - 6.0, TY - 6.0, TH + 2.3), (TX + 6.0, TY + 6.0, TH + 2.3), (TX + 6.0, TY - 6.0, TH + 2.3), (TX - 6.0, TY + 6.0, TH + 2.3)]
    out["tower"] = tower

    # ---- lightning tower: a slim three-legged mast in aviation red and white
    LX, LY, LH = LIGHTNING
    if lightning:
        def tri(z):
            s = 5.5 * (1 - z / LH) + 1.0
            return [Vector((LX + s * math.cos(a), LY + s * math.sin(a), z)) for a in (math.radians(90), math.radians(210), math.radians(330))]
        out["lightning"] = lattice("lightning_tower", tri, 0.0, LH, 7.5, 0.42, col, M["aviation"])
        vlathe("lightning_rod", [(0.0, 0.0), (0.0, 0.3), (14.0, 0.06), (14.0, 0.0)], 12, col, [M["mast"]], loc=(LX, LY, LH))
        g = Geo()
        g.tube((LX, LY, 0), (LX, LY, LH), 0.16, 0, 8)      # down conductor and ladder
        for z in (52.5, 105.0):
            g.ring((LX, LY), 0.3, 5.5 * (1 - z / LH) + 2.2, z, z + 0.12, 0, 24)
        g.finish("lightning_fittings", col, [M["mast"]])
        out["beacons"] += [(LX, LY, LH + 14.4), (LX + 2.6, LY, 105.6), (LX - 2.6, LY, 105.6), (LX + 4.2, LY, 53.1), (LX - 4.2, LY, 53.1)]
    e2f.box("lightning_base", (11, 11, 0.8), (LX, LY, 0.4), col, M["mount"], bevel=0.05)

    # ---- transporter-erector: a wheeled carriage on the road and a strongback that tips up around the hinge
    angle = {"upright": 0.0, "back": 14.0, "raise": 48.0, "rollout": 90.0}[te]
    shift = 190.0 if te == "rollout" else 0.0
    if erector:
        car = e2f.empty("te_carriage", (shift, 0, 0), col)
        g = Geo()   # 0 paint, 1 rubber, 2 steel, 3 chrome, 4 yellow
        top = DECK_Z + 0.4
        for sy in (-1, 1):
            g.beam((10, sy * 5.0, top), (94, sy * 5.0, top), 0.9, 0, h=1.0)
            g.beam((10, sy * 5.0, 2.3), (94, sy * 5.0, 2.3), 1.1, 0, h=1.2)
            for x in range(12, 93, 10):
                g.beam((x, sy * 5.0, 2.3), (x, sy * 5.0, top), 0.8, 0)
                if x < 92:
                    g.beam((x, sy * 5.0, 2.6), (x + 10, sy * 5.0, top - 0.2), 0.4, 0)
            for x in range(14, 93, 6):          # bogies: twin wheels under each side beam
                g.box((x, sy * 5.0, 1.45), (2.6, 1.5, 0.7), 2)
                for dx in (-0.95, 0.95):
                    g.tube((x + dx, sy * 5.0 - 0.75, 0.85), (x + dx, sy * 5.0 + 0.75, 0.85), 0.82, 1, 18)
                    g.tube((x + dx, sy * 5.0 - 0.80, 0.85), (x + dx, sy * 5.0 + 0.80, 0.85), 0.32, 2, 10)
            g.rail([(22, sy * 5.4, top + 0.5), (92, sy * 5.4, top + 0.5)], 4, post=5.0, w=0.07)
        for x in range(12, 93, 10):
            g.beam((x, -5.0, top), (x, 5.0, top), 0.7, 0)
            g.beam((x, -5.0, 2.3), (x, 5.0, 2.3), 0.6, 0)
            if x < 92:
                g.beam((x, -5.0, top), (x + 10, 5.0, top), 0.3, 0)
        # power packs, a cab, the cradle the strongback rests in when it is down
        g.box((78, 0, top + 1.6), (9, 6.5, 2.6), 0)
        g.box((88, 0, top + 1.3), (5, 5, 2.0), 4)
        g.box((90.2, 3.4, top + 1.6), (3.2, 2.6, 2.6), 2)
        for x in (40, 66):
            g.box((x, 0, top + 0.6), (1.4, 8.0, 1.4), 4)
        # hinge: two bearing blocks and the pin
        for sy in (-1, 1):
            g.box((HINGE.x + 0.6, sy * 3.9, DECK_Z - 0.2), (3.4, 1.2, 3.4), 0)
        g.tube((HINGE.x, -4.8, HINGE.z), (HINGE.x, 4.8, HINGE.z), 0.55, 3, 20)
        th = math.radians(angle)
        for sy in (-3.6, 3.6):
            foot = Vector((HINGE.x + 27.0, sy, top + 0.9))
            # the point on the arm 24 m up from the hinge, on its road-side face
            tip = HINGE + Vector((-1.0 * math.cos(th) + 24.0 * math.sin(th), sy, 1.0 * math.sin(th) + 24.0 * math.cos(th)))
            mid = foot + (tip - foot) * 0.56
            g.tube(foot, mid, 0.78, 0, 20)
            g.tube(mid, mid + (tip - foot).normalized() * 0.5, 0.86, 2, 20)
            g.tube(mid, tip, 0.40, 3, 16)
            g.ball(foot, 0.95, 2, 10)
            g.ball(tip, 0.6, 2, 10)
            g.box((foot.x, foot.y, top + 0.5), (2.4, 1.8, 1.0), 2)
        g.finish("te_carriage_frame", col, [M["erector"], M["rubber"], M["steel"], M["chrome"], M["yellow"]], smooth=True, parent=car)
        arm = e2f.empty("te_arm", tuple(HINGE), col)
        arm.parent = car
        arm.rotation_euler = (0, math.radians(angle), 0)
        sb = lattice("te_strongback", lambda z: [Vector((x, y, z)) for x, y in ((-5.0, -2.6), (-1.0, -2.6), (-1.0, 2.6), (-5.0, 2.6))], 1.0, 80.0, 5.0, 0.5, col, M["erector"])
        sb.parent = arm
        g = Geo()
        for z in (8.0, 30.0, 52.0, 68.0):          # cradle arms that hold the rocket
            for s in (-1, 1):
                pts = [Vector((-9.0 + (R + 0.45) * math.cos(math.radians(p)), s * (R + 0.45) * math.sin(math.radians(p)), z)) for p in range(8, 96, 11)]
                for a, b in zip(pts, pts[1:]):
                    g.beam(a, b, 0.55, 1, h=0.9)
                g.beam((-5.0, s * 2.6, z), pts[2], 0.5, 0)
                g.beam((-5.0, s * 2.6, z + 3.0), pts[5], 0.35, 0)
            g.box((-5.5, 0, z), (0.5, 4.0, 1.2), 2)
        g.box((-3.0, 0, 81.0), (4.6, 6.0, 2.0), 0)
        g.box((-3.0, 0, 0.6), (4.8, 6.4, 1.2), 0)
        for y, rr in ((-2.0, 0.22), (-1.4, 0.14), (1.6, 0.18)):   # propellant lines up the strongback
            g.tube((-0.7, y, 2.0), (-0.7, y, 79.0), rr, 3, 8)
        g.finish("te_grips", col, [M["erector"], M["yellow"], M["rubber"], M["pipe"]], smooth=False, parent=arm)
        out["te_carriage"], out["te_arm"] = car, arm

    if rocket:
        rk = build_rocket(col, M)
        if erector and te in ("raise", "rollout"):
            rk.parent = out["te_arm"]
            rk.location = (-9.0, 0, 0)
        out["rocket"] = rk

    # ---- water tower, with the big main that feeds the deluge
    WX, WY = -118.0, -78.0
    vlathe("water_tower", [(0.0, 0.0), (0.0, 5.0), (2.0, 3.4), (70.0, 3.0), (82.0, 9.5), (88.0, 12.5), (96.0, 12.5), (101.0, 9.0), (103.0, 0.0)],
           64, col, [M["tank"]], loc=(WX, WY, 0))
    g = Geo()
    g.ring((WX, WY), 12.5, 13.6, 87.9, 88.0, 1, 48)
    ringpts = [(WX + 13.5 * math.cos(math.radians(a)), WY + 13.5 * math.sin(math.radians(a)), 88.0) for a in range(0, 361, 15)]
    g.rail(ringpts, 0, post=3.0, w=0.07)
    g.tube((WX + 3.6, WY, 0.2), (WX + 3.6, WY, 80.0), 0.5, 2, 10)
    g.pipe([(WX + 3.6, WY, 1.0), (WX + 30, WY, 1.0), (WX + 30, -16.0, 1.0), (-12.0, -16.0, 1.0), (-12.0, -11.5, 1.0), (-12.0, -11.5, DECK_Z + 0.45), (-8.2, -8.2 * 0.42, DECK_Z + 0.45)], 0.55, 2, 12)
    for x in range(int(WX) + 34, -12, 9):
        g.box((x, -16.0, 0.25), (1.0, 1.6, 0.5), 3)
    for y in range(int(WY) + 6, -16, 9):
        g.box((WX + 30, y, 0.25), (1.6, 1.0, 0.5), 3)
    g.finish("water_fittings", col, [M["mast"], M["grating"], M["tank"], M["mount"]], smooth=True)
    out["beacons"].append((WX, WY, 103.6))

    # ---- tank farm inside a low containment wall
    FX, FY = -150.0, 70.0
    g = Geo()   # 0 mast steel, 1 grating, 2 pipe, 3 concrete, 4 rail
    for i in range(3):
        t = e2f.lathe(f"tank_h{i}", [(-17.0, 0.0), (-15.0, 3.6), (-13.5, 4.5), (13.5, 4.5), (15.0, 3.6), (17.0, 0.0)], 48, col, [M["tank_h"]])
        ty = FY + i * 14.0
        t.location = (FX, ty, 6.2)
        for sx in (-9, 9):
            e2f.box(f"tank_h{i}_saddle{sx}", (1.6, 7.0, 3.4), (FX + sx, ty, 1.7), col, M["mount"], bevel=0.05)
        g.box((FX, ty, 10.85), (27.0, 1.1, 0.1), 1)
        g.rail([(FX - 13.5, ty - 0.55, 10.9), (FX + 13.5, ty - 0.55, 10.9)], 4, post=2.7, w=0.05)
        g.rail([(FX - 13.5, ty + 0.55, 10.9), (FX + 13.5, ty + 0.55, 10.9)], 4, post=2.7, w=0.05)
        g.stair((FX + 20.5, ty, 0.1), (FX + 14.0, ty, 10.85), (0, 1, 0), 1.0, 0)
        g.tube((FX - 6, ty, 10.5), (FX - 6, ty, 13.5), 0.18, 2, 8)
        g.pipe([(FX + 8, ty + 2.5, 3.0), (FX + 8, ty + 6.0, 3.0), (FX + 8, ty + 6.0, 4.6), (FX + 24, ty + 6.0, 4.6)], 0.22, 2, 8)
    for i in range(2):
        vx, vy = FX + 34.0, FY + 4 + i * 20.0
        vlathe(f"tank_v{i}", [(0.0, 0.0), (0.0, 5.5), (22.0, 5.5), (24.5, 4.2), (26.0, 0.0)], 48, col, [M["tank"]], loc=(vx, vy, 0))
        g.tube((vx + 5.7, vy, 0), (vx + 5.7, vy, 23.0), 0.07, 0, 6)
        g.tube((vx + 5.7, vy + 0.6, 0), (vx + 5.7, vy + 0.6, 23.0), 0.07, 0, 6)
        for z in range(1, 23):
            g.beam((vx + 5.7, vy, z), (vx + 5.7, vy + 0.6, z), 0.05, 0)
        g.ring((vx, vy), 3.0, 4.4, 24.3, 24.4, 1, 24)
        g.tube((vx, vy, 25.6), (vx, vy, 29.0), 0.25, 2, 8)
    SXc, SYc = FX - 4.0, FY - 26.0
    vlathe("tank_sphere", [(4.0, 0.0), (4.6, 3.5), (7.0, 6.9), (11.0, 8.9), (14.0, 9.2), (17.0, 8.9), (21.0, 6.9), (23.4, 3.5), (24.0, 0.0)], 48, col, [M["tank"]], loc=(SXc, SYc, 0))
    legs = [math.radians(60 * k) for k in range(6)]
    for i, a in enumerate(legs):
        b = legs[(i + 1) % 6]
        pa0, pa1 = (SXc + 7.5 * math.cos(a), SYc + 7.5 * math.sin(a), 0.0), (SXc + 8.6 * math.cos(a), SYc + 8.6 * math.sin(a), 12.0)
        pb0, pb1 = (SXc + 7.5 * math.cos(b), SYc + 7.5 * math.sin(b), 0.0), (SXc + 8.6 * math.cos(b), SYc + 8.6 * math.sin(b), 12.0)
        g.tube(pa0, pa1, 0.38, 0, 10)
        g.beam(pa0, pb1, 0.14, 0)
        g.beam(pb0, pa1, 0.14, 0)
    g.ring((SXc, SYc), 9.25, 10.3, 13.9, 14.0, 1, 36)
    g.rail([(SXc + 10.2 * math.cos(math.radians(a)), SYc + 10.2 * math.sin(math.radians(a)), 14.0) for a in range(0, 361, 20)], 4, post=3.5, w=0.05)
    g.stair((SXc + 16.0, SYc - 9.0, 0.1), (SXc + 10.0, SYc - 2.0, 14.0), (1, 1, 0), 1.0, 0)
    g.tube((SXc, SYc, 23.5), (SXc, SYc, 27.0), 0.3, 2, 8)
    # the pipe rack to the pad: portal frames carrying four lines, run square to the buildings
    rack = [(FX + 24, FY + 48), (-34.0, FY + 48), (-34.0, 14.0), (TX - TS - 1.0, 14.0)]
    for (ax, ay), (bx, by) in zip(rack, rack[1:]):
        L = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / L, (by - ay) / L
        nx, ny = -dy, dx
        for k, (off, rr, m) in enumerate(((-1.2, 0.30, 2), (-0.4, 0.22, 2), (0.3, 0.16, 4), (1.0, 0.24, 2))):
            g.tube((ax + nx * off - dx * 1.2, ay + ny * off - dy * 1.2, 4.6 + rr), (bx + nx * off + dx * 1.2, by + ny * off + dy * 1.2, 4.6 + rr), rr, m, 10)
        for i in range(int(L / 9) + 1):
            px_, py_ = ax + dx * i * 9, ay + dy * i * 9
            for s in (-1.7, 1.7):
                g.beam((px_ + nx * s, py_ + ny * s, 0), (px_ + nx * s, py_ + ny * s, 5.6), 0.3, 0)
            g.beam((px_ - nx * 1.9, py_ - ny * 1.9, 4.5), (px_ + nx * 1.9, py_ + ny * 1.9, 4.5), 0.3, 0)
            g.beam((px_ - nx * 1.9, py_ - ny * 1.9, 5.6), (px_ + nx * 1.9, py_ + ny * 1.9, 5.6), 0.2, 0)
    g.pipe([(FX + 24, FY + 6.0, 4.6), (FX + 24, FY + 48, 4.9)], 0.3, 2, 10)
    for (x, y) in ((TX - TS - 1.0, 14.0),):
        g.pipe([(x, y - 1.2, 4.9), (x + 2.0, y - 1.2, 4.9), (x + 2.0, TY + TS + 0.3, 4.9), (px, -3.9, 4.9)], 0.3, 2, 10)
    # containment wall round the farm
    for (ax, ay), (bx, by) in zip([(FX - 24, FY - 42), (FX + 46, FY - 42), (FX + 46, FY + 42), (FX - 24, FY + 42)], [(FX + 46, FY - 42), (FX + 46, FY + 42), (FX - 24, FY + 42), (FX - 24, FY - 42)]):
        g.beam((ax, ay, 0.6), (bx, by, 0.6), 0.4, 3, h=1.2)
    g.finish("farm_fittings", col, [M["mast"], M["grating"], M["pipe"], M["mount"], M["rail"]], smooth=True)
    e2f.box("farm_slab", (72, 86, 0.3), (FX + 11, FY, 0.0), col, M["plinth"], bevel=0)
    for (x, y) in ((FX - 22, FY - 40), (FX + 44, FY - 40), (FX + 44, FY + 40), (FX - 22, FY + 40)):
        lg.tube((x, y, 0), (x, y, 12.0), 0.12, 0, 6)
        lg.box((x, y, 12.1), (0.9, 0.5, 0.2), 0)
        lg.box((x, y, 11.98), (0.8, 0.4, 0.05), 1)
        out["lamps"].append((x, y, 11.6, 2.0))
    out["beacons"].append((SXc, SYc, 27.3))

    # ---- floodlight masts: a tapered pole with a bank of lamps
    out["floods"] = []
    fg, fl = Geo(), Geo()
    for i, (x, y) in enumerate([(95, 75), (95, -75), (-70, 100), (-95, -70), (-25, 132), (20, -118)]):
        yaw = math.atan2(y, x) + math.pi / 2
        fg.tube((x, y, 0.0), (x, y, 42.0), 0.55, 0, 12, r2=0.28)
        fg.box((x, y, 0.3), (1.6, 1.6, 0.6), 0)
        fg.box((x, y, 43.0), (5.2, 0.35, 2.4), 0, yaw)
        ux, uy = math.cos(yaw), math.sin(yaw)
        nx, ny = -x / math.hypot(x, y), -y / math.hypot(x, y)
        for a in (-1.9, -0.95, 0.0, 0.95, 1.9):
            for dz in (-0.55, 0.55):
                fg.box((x + ux * a + nx * 0.25, y + uy * a + ny * 0.25, 43.0 + dz), (0.8, 0.45, 0.8), 0, yaw)
                fl.box((x + ux * a + nx * 0.50, y + uy * a + ny * 0.50, 43.0 + dz), (0.66, 0.06, 0.66), 0, yaw)
        fg.ring((x, y), 0.3, 1.3, 40.4, 40.5, 0, 12)
        out["floods"].append((x, y, 43.6))
    fg.finish("flood_masts", col, [M["mast"]], smooth=True)
    fl.finish("flood_heads", col, [lamp_mat], shadow=False)

    # ---- hangar (integration building) at the end of the road, annex, and the far processing building
    HX = HANGAR_X
    cut_h = 34.0 if hangar_roof else 8.0      # the south and west walls of the cut-away
    for name, size, loc in (("hangar_wall_n", (130, 1.0, 34), (HX + 65, 39, 17)), ("hangar_wall_s", (130, 1.0, cut_h), (HX + 65, -39, cut_h / 2)),
                            ("hangar_wall_e", (1.0, 78, 34), (HX + 130, 0, 17)), ("hangar_wall_w-1", (1.0, 29, cut_h), (HX, -24.5, cut_h / 2)),
                            ("hangar_wall_w1", (1.0, 29, cut_h), (HX, 24.5, cut_h / 2))):
        e2f.box(name, size, loc, col, M["hangar"], bevel=0)
    if hangar_roof:
        e2f.box("hangar_wall_w_top", (1.0, 20, 6), (HX, 0, 31), col, M["hangar"], bevel=0)
    e2f.box("hangar_floor", (129, 77, 0.4), (HX + 65, 0, 0.1), col, M["floor"], bevel=0)
    g = Geo()   # 0 plinth concrete, 1 dark trim, 2 roof, 3 mast steel, 4 door
    for (cx, cy, sx, sy, low) in ((HX + 65, 39.6, 131, 0.3, False), (HX + 65, -39.6, 131, 0.3, True), (HX + 130.6, 0, 0.3, 79, False), (HX - 0.6, 24.5, 0.3, 29, True), (HX - 0.6, -24.5, 0.3, 29, True)):
        g.box((cx, cy, 1.5), (sx, sy, 3.0), 0)
        if hangar_roof or not low:
            g.box((cx, cy, 33.6), (sx, sy, 0.9), 1)
    if hangar_roof:
        for sy in (-10.3, 10.3):           # door posts and the track beam
            g.box((HX - 0.7, sy, 14.0), (0.8, 0.8, 28.0), 1)
        g.box((HX - 0.7, 0, 28.3), (0.8, 21.5, 0.9), 1)
    else:
        for (cx, cy, sx, sy) in ((HX + 65, -39, 130.4, 1.3), (HX, -24.5, 1.3, 29.4), (HX, 24.5, 1.3, 29.4)):     # the cut faces
            g.box((cx, cy, cut_h + 0.05), (sx, sy, 0.1), 1)
    for x in range(int(HX) + 10, int(HX) + 130, 20):      # downpipes
        for sy in (-39.8, 39.8):
            if hangar_roof or sy > 0:
                g.tube((x, sy, 3.0), (x, sy, 33.0), 0.18, 3, 6)
    dh = min(28.0, cut_h - 0.2)
    if door_open:
        # the door leaves slid aside
        for sy in (-1, 1):
            g.box((HX - 1.3, sy * 20.2, dh / 2), (0.5, 10.2, dh), 4)
    else:
        g.box((HX - 0.5, 0, 14.0), (0.5, 20, 28.0), 4)
    if hangar_roof:
        g.box((HX + 65, 0, 34.6), (134, 82, 1.2), 2)
        g.box((HX + 65, 0, 35.5), (126, 10, 1.0), 2)
        for x in range(int(HX) + 15, int(HX) + 130, 25):
            g.box((x, 22, 35.9), (5, 5, 1.6), 3)
            g.box((x, -22, 35.9), (5, 5, 1.6), 3)
    g.finish("hangar_trim", col, [M["plinth"], M["door"], M["roof"], M["mast"], M["door"]])
    e2f.box("annex", (60, 40, 14), (HX + 40, 62, 7), col, M["hangar"], bevel=0)
    e2f.box("annex_roof", (62, 42, 0.8), (HX + 40, 62, 14.4), col, M["roof"], bevel=0)
    e2f.box("processing", (90, 60, 26), (980, 520, 13), col, mat_siding("processing_siding", (0.58, 0.58, 0.55)), bevel=0)
    e2f.box("processing_roof", (94, 64, 1.2), (980, 520, 26.6), col, M["roof"], bevel=0)
    for sy in ((-39.9, 39.9) if hangar_roof else (39.9,)):
        for x in range(int(HX) + 20, int(HX) + 130, 30):
            lg.box((x, sy * 1.012, 20.0), (1.2, 0.5, 0.3), 0)
            lg.box((x, sy * 1.012, 19.82), (1.0, 0.4, 0.06), 1)
            out["lamps"].append((x, sy * 1.03, 19.3, 2.5))
    for sy in ((-13.5, 13.5) if hangar_roof else ()):
        lg.box((HX - 1.0, sy, 30.0), (0.5, 1.2, 0.3), 0)
        lg.box((HX - 1.0, sy, 29.82), (0.4, 1.0, 0.06), 1)
        out["lamps"].append((HX - 2.2, sy, 29.2, 3.0))
    lg.finish("work_lamps", col, [M["mast"], work_mat], shadow=False)
    # red aviation lights on everything tall
    bg = Geo()
    for (x, y, z) in out["beacons"]:
        bg.ball((x, y, z), 0.45, 0, 10)
    bg.finish("beacons", col, [red_mat], smooth=True, shadow=False)

    if after:
        wreckage(col, M, random.Random(36))
    return out


# ----------------------------------------------------------------------------- wreckage (the morning after)


def bent_lattice(g, start, heading, length, width, rnd, mat=0, bay=5.0, w=0.45, lift=3.0):
    """A lattice mast that fell and buckled: its bays follow a wandering line along the ground."""
    p = Vector(start)
    d = Vector((math.cos(heading), math.sin(heading), 0))
    prev = None
    n = int(length / bay)
    for k in range(n + 1):
        side = Vector((-d.y, d.x, 0))
        roll = rnd.uniform(-0.5, 0.5)
        sq = width * rnd.uniform(0.45, 1.0)
        hgt = max(0.3, lift * math.sin(math.pi * min(1.0, k / max(1, n) * 1.4)) * rnd.uniform(0.3, 1.0))
        cur = [p + side * (sx * sq * 0.5) + Vector((0, 0, max(0.15, hgt + sz * sq * 0.5 * math.cos(roll) + sx * sq * 0.3 * math.sin(roll))))
               for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            g.beam(cur[i], cur[(i + 1) % 4], w * 0.6, mat)
        if prev:
            for i in range(4):
                g.beam(prev[i], cur[i], w, mat)
                g.beam(prev[i], cur[(i + 1) % 4], w * 0.5, mat)
        prev = cur
        heading += rnd.uniform(-0.22, 0.22)
        d = Vector((math.cos(heading), math.sin(heading), 0))
        p = p + d * bay * rnd.uniform(0.75, 1.0)


def wreckage(col, M, rnd):
    """What the fire left: the buckled strongback along the road side, the fallen lightning mast, torn sheets of
    tank skin, a few engine bells, and small scrap everywhere."""
    g = Geo()   # 0 soot steel, 1 scorched skin
    bent_lattice(g, (11, 0, 0), 0.06, 78, 5.0, rnd, 0, bay=5.0, w=0.5, lift=5.0)
    LX, LY, LH = LIGHTNING
    bent_lattice(g, (LX, LY, 0), math.radians(128), 118, 4.5, rnd, 0, bay=7.0, w=0.4, lift=2.0)
    # carriage remains: side beams and a few uprights, askew
    for sy in (-5.0, 5.0):
        g.beam((14, sy + rnd.uniform(-1, 1), 0.9), (88, sy + rnd.uniform(-3, 3), 0.7), 1.1, 0)
        for x in range(18, 90, 14):
            g.beam((x, sy, 0.8), (x + rnd.uniform(-2, 2), sy + rnd.uniform(-2, 2), rnd.uniform(2.5, 6.0)), 0.7, 0)
    # torn tank skin: curved sheets, crumpled
    for _ in range(46):
        r = rnd.uniform(9, 105) * rnd.uniform(0.35, 1.0)
        a = rnd.uniform(0, 2 * math.pi)
        c = Vector((r * math.cos(a), r * math.sin(a), 0))
        if abs(c.x) < 8.5 and -95 < c.y < 9:
            continue
        yaw, span, ln, rad = rnd.uniform(0, math.pi), rnd.uniform(0.4, 1.6), rnd.uniform(2.5, 11.0), rnd.uniform(2.2, 4.5)
        nu, nv = 5, 4
        vs = []
        for i in range(nu + 1):
            for j in range(nv + 1):
                t = (i / nu - 0.5) * span
                u = (j / nv - 0.5) * ln
                x_, z_ = rad * math.sin(t), rad * (1 - math.cos(t)) + rnd.uniform(0.0, 0.5)
                vs.append((c.x + x_ * math.cos(yaw) - u * math.sin(yaw) + rnd.uniform(-0.3, 0.3), c.y + x_ * math.sin(yaw) + u * math.cos(yaw) + rnd.uniform(-0.3, 0.3), 0.12 + z_))
        fs = [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]
        g.add(vs, fs, 1)
    # small scrap
    for _ in range(260):
        r = rnd.uniform(6, 120) * rnd.uniform(0.3, 1.0)
        a = rnd.uniform(0, 2 * math.pi)
        p = Vector((r * math.cos(a), r * math.sin(a), 0.15))
        if abs(p.x) < 8.5 and -95 < p.y < 9:
            continue
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.0, 0.45))).normalized() * rnd.uniform(0.8, 6.0)
        g.beam(p, p + d, rnd.uniform(0.15, 0.6), 0, h=rnd.uniform(0.1, 0.5))
    skin = mat_hull("hull_burnt", (0.30, 0.29, 0.27), rough=0.6, soot=0.9)
    g.finish("debris", col, [M["soot"], skin], smooth=False, recalc=False)
    # the engine section: bells thrown clear, the thrust structure slumped by the table
    for i, (x, y, rz) in enumerate(((14, -18, 0.4), (-9, 17, 2.1), (21, 9, 4.0), (30, -31, 1.2))):
        b = vlathe(f"wreck_bell_{i}", BELL, 32, col, [M["bell"]], loc=(x, y, 1.0))
        b.rotation_euler = (rnd.uniform(1.2, 1.9), -math.pi / 2 + rnd.uniform(-0.3, 0.3), rz)
    e2f.box("deck_soot", (19, 19, 0.08), (0, 0, DECK_Z + 0.04), col, M["soot"], bevel=0)


# ----------------------------------------------------------------------------- light


def sky(scene, elevation, rotation, strength, exposure=0.0, clouds=0.0, cover=0.5, cloud_lit=(30.0, 29.0, 27.5), cloud_dark=(9.0, 10.0, 12.0), cloud_scale=1.0):
    """A physical sky with the sun at `elevation` degrees; rotation turns the sun about the vertical (0 = toward +Y,
    90 = toward +X). clouds 0..1 adds a broken layer of cloud painted on the sky: `cover` is how much of it is
    cloud, cloud_lit and cloud_dark are its sunlit and shaded colors in the sky's own units (before `strength`)."""
    w = bpy.data.worlds.new("Sky")
    w.use_nodes = True
    nt = w.node_tree
    nd = e2f.Nodes(nt)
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
    color = tex.outputs[0]
    if clouds:
        tc = nd.new("ShaderNodeTexCoord")
        sep = _sep(nd, tc.outputs["Generated"])
        up = nd.math("MAXIMUM", sep["Z"], 0.0)
        den = nd.math("ADD", up, 0.10)
        uv = nd.new("ShaderNodeCombineXYZ")
        nd.l.new(nd.math("DIVIDE", sep["X"], den), uv.inputs["X"])
        nd.l.new(nd.math("DIVIDE", sep["Y"], den), uv.inputs["Y"])
        sx, sy = math.sin(math.radians(rotation)), math.cos(math.radians(rotation))
        n1 = nd.noise(0.8 * cloud_scale, 9.0, 0.58, _map(nd, uv.outputs[0], (1.0, 1.25, 1.0)))
        n2 = nd.noise(0.8 * cloud_scale, 9.0, 0.58, _map(nd, uv.outputs[0], (1.0, 1.25, 1.0), (sx * 0.10, sy * 0.125, 0.0)))
        lo, hi = 1.0 - cover - 0.05, 1.0 - cover + 0.07
        m1 = nd.ramp(n1, [(max(0.0, lo), e2f.gray(0)), (min(1.0, hi), e2f.gray(1))])
        shade = nd.math("ADD", 0.5, nd.math("MULTIPLY", nd.math("SUBTRACT", n2, n1), 7.0), clamp=True)
        body = nd.mix(shade, e2f.rgba(*cloud_dark), e2f.rgba(*cloud_lit))
        # the direction's Z runs -1..1; fade the layer out toward the horizon so it melts into the haze
        fade = nd.math("MULTIPLY", nd.math("MULTIPLY", up, 9.0, clamp=True), nd.math("GREATER_THAN", sep["Z"], 0.0))
        color = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", m1, fade), clouds), color, body)
    nt.links.new(color, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    scene.world = w
    scene.view_settings.exposure = exposure
    return w


def night_sky(scene, color=(0.006, 0.010, 0.022), stars=1.0, clouds=0.35):
    """A dark sky with stars and a little moonlit cloud low down."""
    w = e2f.world(scene, color, 1.0)
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    st = nd.ramp(nd.noise(700.0, 2.0, 0.5), [(0.74, e2f.gray(0)), (0.77, e2f.gray(1))])
    c = nd.mix(nd.math("MULTIPLY", st, stars), e2f.rgba(*color), e2f.rgba(0.55, 0.62, 0.80))
    tc = nd.new("ShaderNodeTexCoord")
    sep = _sep(nd, tc.outputs["Generated"])
    up = nd.math("MAXIMUM", sep["Z"], 0.0)
    den = nd.math("ADD", up, 0.10)
    uv = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("DIVIDE", sep["X"], den), uv.inputs["X"])
    nd.l.new(nd.math("DIVIDE", sep["Y"], den), uv.inputs["Y"])
    n1 = nd.noise(0.9, 8.0, 0.62, _map(nd, uv.outputs[0], (1.0, 2.2, 1.0)))
    m = nd.math("MULTIPLY", nd.ramp(n1, [(0.48, e2f.gray(0)), (0.72, e2f.gray(1))]), nd.math("MULTIPLY", up, 8.0, clamp=True))
    c = nd.mix(nd.math("MULTIPLY", m, clouds), c, e2f.rgba(color[0] * 5.5, color[1] * 5.5, color[2] * 5.0))
    nd.set(bg, "Color", c)
    return w


def practicals(pad, power=1.0, color=(1.0, 0.78, 0.52)):
    """Real light from the work lamps and the red aviation lights (their glowing lenses are part of the pad)."""
    col = pad["col"]
    for i, (x, y, z, k) in enumerate(pad["lamps"]):
        point(f"lamp_{i}", (x, y, z), 420.0 * k * power, color, 0.25, col)
    for i, (x, y, z) in enumerate(pad["beacons"]):
        point(f"beacon_{i}", (x, y, z + 0.9), 420.0 * power, (1.0, 0.05, 0.02), 0.3, col, shadow=False)


def light_state(scene, state, pad):
    if state == "DAY":
        sky(scene, 27, 56, 0.042, clouds=1.0, cover=0.44)
    elif state == "DUSK":
        sky(scene, 2.2, 255, 0.5, clouds=1.0, cover=0.5, cloud_lit=(0.95, 0.42, 0.22), cloud_dark=(0.16, 0.14, 0.20))
        practicals(pad, 0.5)
    elif state == "AFTER":
        sky(scene, 5.0, 80, 0.30, clouds=1.0, cover=0.40, cloud_lit=(1.6, 1.0, 0.7), cloud_dark=(0.40, 0.42, 0.55))
    else:  # NIGHT
        night_sky(scene)
        for i, (x, y, z) in enumerate(pad["floods"]):
            spot(f"flood_{i}", (x * 0.97, y * 0.97, z), (0, 0, 40), 2.6e5, angle=62, blend=0.6, color=(1.0, 0.95, 0.86), col=pad["col"], radius=1.5)
        # work lights on the tower and under the deck, a moonlit fill
        spot("tower_light", (-22, 0, 112), (-6, 0, 40), 5.0e4, angle=50, color=(0.85, 0.92, 1.0), col=pad["col"], radius=1.0)
        e2f.area_light("deck_fill", (0, -13, 1.5), (0, 0, DECK_Z), (10, 3), 9000, (1.0, 0.9, 0.75), pad["col"])
        practicals(pad, 1.0)
        point("bell_fill", (0.0, 0.0, -0.5), 2600.0, (1.0, 0.86, 0.70), 1.5, pad["col"], shadow=False)   # up into the engine bells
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


# ----------------------------------------------------------------------------- a quick look at the bare complex

VIEWS = {
    # state: (build options, [(camera name, target, az, dist, height, lens, fstop)])
    "DAY": (dict(te="back"), [("aerial", (20, 0, 36), -124, 560, 215, 35, None), ("ground", (0, 0, 50), -82, 250, -46, 28, None)]),
    "ROLLOUT": (dict(te="rollout"), [("rollout", (215, 0, 12), -68, 200, 22, 40, None)]),
    "DUSK": (dict(te="raise"), [("raise", (24, 0, 38), -112, 190, -34, 30, None)]),
    "NIGHT": (dict(te="back"), [("hero", (0, -4, 48), -78, 265, -45, 28, None)]),
    "AFTER": (dict(te="upright", rocket=False, lightning=False, erector=False), [("aerial", (0, 0, 20), -52, 430, 190, 35, None)]),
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
