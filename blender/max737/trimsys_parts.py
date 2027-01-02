"""737 MAX (video 14), HANGAR set: the pieces of trimsys.py (read that file's docstring for the API).

Everything here is generic, our own design: a trim wheel, a cable loop, a drum and gears, a jackscrew, a cut slice of a
horizontal tail, a brass protractor, rolling-digit counters, swivel plates. Meters; x aft, -y toward the camera, z up.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import e2f
import engine_parts as ep
import words
from engine_parts import PI, Parts

CAPK = 0.716                         # capital height of the lettering font as a fraction of its size


# ----------------------------------------------------------------------------- materials


def _alu(name, tone=0.52, rough=0.32, scale=9.0):
    """Machined aluminum or steel: cloudy gloss, fine scratches."""
    m, nd, b = e2f.material(name, Metallic=1.0)
    co = e2f.object_coords(nd)
    n = nd.noise(scale, 6.0, 0.62, co)
    s = nd.noise(160.0, 3.0, 0.6, co)
    nd.set(b, "Base Color", nd.mix(n, e2f.gray(tone * 0.78), e2f.gray(tone * 1.15)))
    nd.set(b, "Roughness", nd.math("ADD", rough - 0.10, nd.math("ADD", nd.math("MULTIPLY", n, 0.16), nd.math("MULTIPLY", s, 0.08))))
    return m


def _paint(name, color, rough=0.42, dirt=0.35, coat=0.0):
    """Shop paint: a little grime in the color, uneven gloss, faint orange peel."""
    m, nd, b = e2f.material(name, **{"Coat Weight": coat, "Coat Roughness": 0.08})
    co = e2f.object_coords(nd)
    n = nd.noise(2.6, 7.0, 0.62, co)
    f = nd.noise(38.0, 4.0, 0.6, co)
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", n, nd.math("ADD", f, 0.45)), dirt * 2.0, clamp=True)
    nd.set(b, "Base Color", nd.mix(k, e2f.rgba(*color), e2f.rgba(*(c * 0.45 for c in color))))
    nd.set(b, "Roughness", nd.math("ADD", rough - 0.08, nd.math("MULTIPLY", n, 0.20)))
    nd.set(b, "Normal", nd.bump(nd.noise(260.0, 2.0, 0.5, co), strength=0.04, distance=0.0006))
    return m


def _brass(name, tone=1.0, rough=0.34):
    """Brushed brass plate, a little browned by handling."""
    m, nd, b = e2f.material(name, Metallic=1.0)
    co = e2f.object_coords(nd)
    mp = nd.new("ShaderNodeMapping", inputs={"Scale": (14.0, 600.0, 2400.0)})
    nd.l.new(co, mp.inputs["Vector"])
    brush = nd.noise(1.0, 2.0, 0.5, mp.outputs[0])
    n = nd.noise(3.2, 7.0, 0.66, co)
    spot = nd.ramp(nd.noise(21.0, 5.0, 0.7, co), [(0.56, e2f.gray(0)), (0.78, e2f.gray(1))])
    col = nd.mix(n, e2f.rgba(0.74 * tone, 0.52 * tone, 0.20 * tone), e2f.rgba(0.58 * tone, 0.37 * tone, 0.12 * tone))
    nd.set(b, "Base Color", nd.mix(nd.math("MULTIPLY", spot, 0.10), col, e2f.rgba(0.20 * tone, 0.11 * tone, 0.045 * tone)))
    nd.set(b, "Roughness", nd.math("ADD", rough - 0.16, nd.math("ADD", nd.math("MULTIPLY", n, 0.20), nd.math("MULTIPLY", spot, 0.035))))
    nd.set(b, "Anisotropic", 0.4)
    nd.set(b, "Normal", nd.bump(brush, strength=0.025, distance=0.0003))
    return m


def _cable(name):
    """Stranded steel cable: UV.x = meters along the loop, UV.y = round it. Value node "phase" (meters) moves it along;
    a white band painted every half meter shows that it moves."""
    m, nd, b = e2f.material(name, Metallic=1.0)
    uv = nd.new("ShaderNodeUVMap")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(uv.outputs[0], sep.inputs[0])
    u = nd.math("SUBTRACT", sep.outputs["X"], ep._value(nd, "phase", 0.0))
    strand = nd.math("FRACT", nd.math("ADD", nd.math("MULTIPLY", u, 1 / 0.016), nd.math("MULTIPLY", sep.outputs["Y"], 2.0)))
    h = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("MULTIPLY", strand, 2.0), 1.0))
    band = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", u, 0.5)), 0.07)
    steel = nd.mix(h, e2f.gray(0.62), e2f.gray(0.16))
    nd.set(b, "Base Color", nd.mix(band, steel, e2f.gray(0.80)))
    nd.set(b, "Metallic", nd.math("SUBTRACT", 1.0, band))
    nd.set(b, "Roughness", 0.36)
    nd.set(b, "Normal", nd.bump(nd.math("SUBTRACT", 1.0, h), strength=0.7, distance=0.002))
    return m


def _chain(name):
    """Roller chain: links and rollers as a pattern along UV.x; Value node "phase" moves it."""
    m, nd, b = e2f.material(name, Metallic=1.0)
    uv = nd.new("ShaderNodeUVMap")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(uv.outputs[0], sep.inputs[0])
    u = nd.math("SUBTRACT", sep.outputs["X"], ep._value(nd, "phase", 0.0))
    f = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("MULTIPLY", nd.math("FRACT", nd.math("DIVIDE", u, 0.0127)), 2.0), 1.0))
    link = nd.math("GREATER_THAN", f, 0.45)
    nd.set(b, "Base Color", nd.mix(link, e2f.gray(0.045), e2f.gray(0.50)))
    nd.set(b, "Roughness", 0.34)
    nd.set(b, "Normal", nd.bump(f, strength=0.8, distance=0.003))
    return m


def _flat(m):
    return m[0] if isinstance(m, tuple) else m


_MAKE = {
    "ts_alu": lambda n: _alu(n),
    "ts_bright": lambda n: _alu(n, 0.66, 0.24, 6.0),
    "ts_steel": lambda n: _alu(n, 0.34, 0.36),
    "ts_screw": lambda n: _alu(n, 0.60, 0.22, 20.0),
    "ts_primer": lambda n: _paint(n, (0.135, 0.155, 0.058), 0.48, 0.45),
    "ts_primer2": lambda n: _paint(n, (0.180, 0.200, 0.085), 0.44, 0.35),
    "ts_skin": lambda n: _paint(n, (0.54, 0.55, 0.565), 0.32, 0.20, 0.4),
    "ts_frame": lambda n: _paint(n, (0.050, 0.066, 0.086), 0.40, 0.35),
    "ts_deck": lambda n: _paint(n, (0.060, 0.064, 0.070), 0.52, 0.5),
    "ts_console": lambda n: _paint(n, (0.105, 0.112, 0.112), 0.50, 0.3),
    "ts_panel": lambda n: _paint(n, (0.030, 0.032, 0.035), 0.46, 0.2),
    "ts_black": lambda n: _paint(n, (0.014, 0.014, 0.015), 0.34, 0.2, 0.25),
    "ts_white": lambda n: _paint(n, (0.78, 0.77, 0.74), 0.40, 0.12),
    "ts_cream": lambda n: e2f.mat_plain(n, (0.80, 0.77, 0.68), rough=0.5),
    "ts_ink": lambda n: e2f.mat_plain(n, (0.020, 0.014, 0.008), rough=0.6),
    "ts_rubber": lambda n: e2f.mat_plain(n, (0.016, 0.016, 0.016), rough=0.75),
    "ts_brass": lambda n: _brass(n),
    "ts_bronze": lambda n: _brass(n, 0.62, 0.38),
    "ts_cable": _cable,
    "ts_chain": _chain,
    "ts_floor": lambda n: _paint(n, (0.20, 0.205, 0.20), 0.55, 0.3),
    "ts_red": lambda n: _flat(words.glow(words.RED)),
}


def materials():
    return {k: (bpy.data.materials.get(k) or f(k)) for k, f in _MAKE.items()}


# ----------------------------------------------------------------------------- mesh helpers


def circ(cx, cz, r, n=32):
    return [(cx + r * math.cos(2 * PI * k / n), cz + r * math.sin(2 * PI * k / n)) for k in range(n)]


def extrude(P, key, outline, y0, y1, holes=()):
    """A flat plate with holes: outlines are closed lists of (x, z); the plate reaches from y0 to y1."""
    bm = P.bm(key)
    tmp = bmesh.new()
    loops = []
    for pts in [outline] + list(holes):
        vs = [tmp.verts.new((x, 0, z)) for x, z in pts]
        loops.append([tuple(p) for p in pts])
        for i in range(len(vs)):
            tmp.edges.new((vs[i], vs[(i + 1) % len(vs)]))
    bmesh.ops.triangle_fill(tmp, use_beauty=True, use_dissolve=False, edges=list(tmp.edges))
    tmp.verts.index_update()
    for y in (y0, y1):
        vmap = [bm.verts.new((v.co.x, y, v.co.z)) for v in tmp.verts]
        for f in tmp.faces:
            bm.faces.new([vmap[v.index] for v in f.verts])
    for pts in loops:
        a = [bm.verts.new((x, y0, z)) for x, z in pts]
        b = [bm.verts.new((x, y1, z)) for x, z in pts]
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    tmp.free()


def band(P, key, outer, inner, y0, y1, closed=False):
    """A strip of sheet between two matching polylines of (x, z), from y0 to y1."""
    bm = P.bm(key)
    n = len(outer)
    R = [[bm.verts.new((p[0], y, p[1])) for p in line] for line, y in ((outer, y0), (outer, y1), (inner, y1), (inner, y0))]
    for a, b in zip(R, R[1:] + R[:1]):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if not closed:
        for i in (0, n - 1):
            bm.faces.new([r[i] for r in R])


def thread(P, key, r0, r1, lead, z0, z1, seg=40):
    """A right-handed trapezoidal thread about the z axis (root r0, crest r1), on its own core."""
    P.cyl(key, (0, 0, z0), (0, 0, z1), r0 * 1.001, seg)
    bm = P.bm(key)
    prof = [(0.0, r0), (0.20, r1), (0.50, r1), (0.70, r0)]
    turns = (z1 - z0) / lead - 0.75
    n = int(turns * seg)
    prev = None
    for k in range(n + 1):
        t = 2 * PI * k / seg
        row = [bm.verts.new((r * math.cos(t), r * math.sin(t), z0 + lead * (k / seg + p))) for p, r in prof]
        if prev:
            for i in range(3):
                bm.faces.new((prev[i], row[i], row[i + 1], prev[i + 1]))
        prev = row


def gear_outline(r, n, h):
    pts = []
    for k in range(n):
        for f, q in ((0.0, r - h * 0.55), (0.24, r - h * 0.55), (0.36, r + h * 0.45), (0.60, r + h * 0.45), (0.74, r - h * 0.55)):
            t = 2 * PI * (k + f) / n
            pts.append((q * math.cos(t), q * math.sin(t)))
    return pts


def spin_obj(name, P, col, M, at, parent=None, bevel=None):
    """Finish a Parts set built around the origin under one empty, which turns."""
    e = e2f.empty(name, at, col)
    if parent is not None:
        e.parent = parent
    P.finish(name, col, M, e, bevel=bevel)
    return e


def loop_path(circles, seg=20):
    """The belt line round circles (x, z, r), all passed the same way (clockwise seen from the -Y side: over the top
    toward +x). Returns a closed list of (x, z)."""
    n = len(circles)
    tang = []
    for i in range(n):
        (x0, z0, r0), (x1, z1, r1) = circles[i], circles[(i + 1) % n]
        dx, dz = x1 - x0, z1 - z0
        d = math.hypot(dx, dz)
        base = math.atan2(dz, dx)
        a = base + math.acos(max(-1, min(1, (r0 - r1) / d)))     # the normal on the left of the way
        tang.append((a, a))
    out = []
    for i in range(n):
        x, z, r = circles[i]
        a_in, a_out = tang[i - 1][1], tang[i][0]
        while a_out > a_in + 1e-6:
            a_out -= 2 * PI
        if a_in - a_out > 2 * PI - 0.02:
            a_out = a_in
        m = max(1, int(seg * (a_in - a_out) / PI))
        for k in range(m + 1):
            t = a_in + (a_out - a_in) * k / m
            out.append((x + r * math.cos(t), z + r * math.sin(t)))
    return out


def belt(name, pts, y, r, col, mat, half=None, seg=10, step=0.05, sag=0.0, supports=()):
    """A closed tube (or flat band: half = (half width in y, half thickness)) along the (x, z) loop with UVs in meters.
    With sag, a shape key "sag" lets the long runs hang by up to that much between the supports (x positions)."""
    fine = []
    n = len(pts)
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n])
        L = (b - a).length
        if L < 1e-7:
            continue
        m = max(1, int(L / step))
        fine += [a.lerp(b, k / m) for k in range(m)]
    n = len(fine)
    arc = [0.0]
    for i in range(n):
        arc.append(arc[-1] + (fine[(i + 1) % n] - fine[i]).length)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    rings = []
    for i in range(n):
        t = (fine[(i + 1) % n] - fine[i - 1]).normalized()
        nx, nz = -t.y, t.x
        ring = []
        for k in range(seg if not half else 4):
            if half:
                c, s = ((1, 1), (-1, 1), (-1, -1), (1, -1))[k]
                oy, on = c * half[0], s * half[1]
            else:
                a = 2 * PI * k / seg
                oy, on = math.cos(a) * r, math.sin(a) * r
            ring.append(bm.verts.new((fine[i].x + nx * on, y + oy, fine[i].y + nz * on)))
        rings.append(ring)
    q = len(rings[0])
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(q):
            f = bm.faces.new((a[k], b[k], b[(k + 1) % q], a[(k + 1) % q]))
            for lp, c in zip(f.loops, ((arc[i], k / q), (arc[i + 1], k / q), (arc[i + 1], (k + 1) / q), (arc[i], (k + 1) / q))):
                lp[uv].uv = c
    o = e2f._finish(name, bm, col, 50, 0.0, [mat])
    o["length"] = arc[-1]
    if sag:
        o.shape_key_add(name="Basis")
        k = o.shape_key_add(name="sag")
        xs = sorted(supports)
        for i, v in enumerate(o.data.vertices):
            for x0, x1 in zip(xs, xs[1:]):
                if x0 < v.co.x < x1:
                    f = (v.co.x - x0) / (x1 - x0)
                    k.data[i].co.z = v.co.z - sag * 4 * f * (1 - f) * ((x1 - x0) / 1.5) ** 2
    return o


# ----------------------------------------------------------------------------- lettering, plates, rolling digits


def letters(name, body, cap, col, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), deep=0.0004, width=None):
    """Flat engraved-and-filled lettering as a mesh, centered on loc, facing -Y, capitals `cap` high."""
    t = e2f.text(name + "_cu", body, cap / CAPK, (0, 0, 0), 0, None, mat, extrude=deep)
    t.data.bevel_depth = 0
    t.data.offset = 0
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
    bpy.data.objects.remove(t)
    xs = [v.co.x for v in me.vertices]
    w = max(xs) - min(xs)
    s = min(1.0, width / w) if width else 1.0
    me.transform(Matrix.Translation((-(max(xs) + min(xs)) / 2, -cap / 2, 0)))
    me.transform(Matrix.Scale(s, 4))
    me.transform(Matrix.Rotation(PI / 2, 4, "X"))
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler = loc, rot
    if parent is not None:
        o.parent = parent
    return e2f.link(o, col)


def plate_frame(P, w, h, t=0.006):
    """A black engraving plate with a bright edge, centered on the origin."""
    P.box("ts_bright", (w, t * 0.9, h), (0, 0, 0))
    P.box("ts_panel", (w - 0.010, t, h - 0.010), (0, 0, 0))


def swivel_plate(name, col, M, at, w, h, front, back=None, cap=0.055, parent=None):
    """A two-sided plate that turns about its long axis between two posts. Returns the empty to turn: rotation x
    0 = front, 180 = back, 90 = edge-on."""
    e = e2f.empty(name, at, col)
    if parent is not None:
        e.parent = parent
    P = Parts()
    plate_frame(P, w, h)
    for s in (-1, 1):
        P.cyl("ts_bright", (s * w / 2, 0, 0), (s * (w / 2 + 0.022), 0, 0), 0.0055, 16)
        for sz in (-1, 1):
            for sy in (-1, 1):
                c = (s * (w / 2 - 0.016), sy * 0.0032, sz * (h / 2 - 0.016))
                P.cyl("ts_bright", c, (c[0], sy * 0.0046, c[2]), 0.0042, 14)
    P.finish(name, col, M, e, bevel={"ts_bright": 0.001})
    letters(name + "_f", front, cap, col, M["ts_cream"], e, (0, -0.0032, 0), width=w - 0.07)
    if back:
        letters(name + "_b", back, cap, col, M["ts_cream"], e, (0, 0.0032, 0), (PI, 0, 0), width=w - 0.07)
    return e


class Tally:
    """A mechanical counter with rolling digit drums behind a window. key(frame, n) rolls to a whole number,
    run(f0, f1, v0, v1) rolls steadily like a speed drum."""

    def __init__(self, name, col, M, at, digits=3, h=0.085, label=None, parent=None, lever=True):
        self.name, self.drums, self.h = name, [], h
        root = self.root = e2f.empty(name, at, col)
        if parent is not None:
            root.parent = parent
        r = h * 1.02
        w = h * 0.78
        W = digits * w * 1.10 + h * 0.50
        H = h * 2.15 + (h * 0.50 if label else 0)
        zc = -(h * 0.25 if label else 0)
        P = Parts()
        face = r * math.cos(PI / 10)
        y0 = -face - h * 0.10
        wx, wz = digits * w * 1.10 / 2 + h * 0.05, h * 0.62
        out = [(-W / 2, zc - H / 2), (W / 2, zc - H / 2), (W / 2, zc + H / 2), (-W / 2, zc + H / 2)]
        win = [(-wx, -wz), (wx, -wz), (wx, wz), (-wx, wz)]
        extrude(P, "ts_black", out, y0 - h * 0.06, y0, [win])
        D = 2 * r + h * 0.25
        for sx in (-1, 1):
            P.box("ts_black", (h * 0.06, D, H), (sx * (W / 2 - h * 0.03), y0 + D / 2, zc))
        P.box("ts_black", (W, D, h * 0.06), (0, y0 + D / 2, zc + H / 2 - h * 0.03))
        P.box("ts_black", (W, D, h * 0.06), (0, y0 + D / 2, zc - H / 2 + h * 0.03))
        P.box("ts_black", (W, h * 0.06, H), (0, y0 + D, zc))
        band(P, "ts_bright", [(x * 1.0, z) for x, z in win], [(x * 0.965, z * 0.955) for x, z in win], y0 - h * 0.085, y0 - h * 0.02, True)
        for sx in (-1, 1):
            for sz in (-1, 1):
                c = Vector((sx * (W / 2 - h * 0.13), y0 - h * 0.06, zc + sz * (H / 2 - h * 0.13)))
                P.cyl("ts_bright", c, c - Vector((0, h * 0.03, 0)), h * 0.055, 16)
        if lever:
            P.cyl("ts_bright", (W / 2, 0, 0), (W / 2 + h * 0.22, 0, 0), h * 0.10, 20)
            P.beam("ts_bright", (W / 2 + h * 0.17, 0, 0), (W / 2 + h * 0.17, -h * 0.25, h * 0.85), h * 0.06, h * 0.11)
            P.sphere("ts_black", (W / 2 + h * 0.17, -h * 0.25, h * 0.90), h * 0.12)
        P.finish(name + "_box", col, M, root, bevel={"ts_black": h * 0.018})
        if label:
            letters(name + "_label", label, h * 0.26, col, M["ts_cream"], root, (0, y0 - h * 0.064, -h * 0.98), width=W - h * 0.4)
        digs = []
        for d in range(10):
            o = letters(f"{name}_d{d}", str(d), h * 0.50, col, M["ts_ink"], deep=0.0003)
            digs.append(o.data)
            bpy.data.objects.remove(o)
        for k in range(digits):                    # k = 0 the units, on the right
            x = (digits - 1) * w * 1.10 / 2 - k * w * 1.10
            Q = Parts()
            bm = Q.bm("ts_white")
            ring = [[bm.verts.new((sx * w / 2, -r * math.cos(PI / 5 * (i + 0.5)), -r * math.sin(PI / 5 * (i + 0.5)))) for i in range(10)] for sx in (-1, 1)]
            for i in range(10):
                j = (i + 1) % 10
                bm.faces.new((ring[0][i], ring[0][j], ring[1][j], ring[1][i]))
            for q in ring:
                bm.faces.new(q)
            e = spin_obj(f"{name}_drum{k}", Q, col, M, (x, 0, 0), root)
            for d in range(10):
                o = bpy.data.objects.new(f"{name}_{k}_{d}", digs[d])
                a = PI / 5 * d
                o.location = (0, -(face + 0.0002) * math.cos(a), -(face + 0.0002) * math.sin(a))
                o.rotation_euler = (a, 0, 0)
                o.parent = e
                e2f.link(o, col)
            self.drums.append(e)
        self.value = 0
        self.size = (W, D, H)

    def _pose(self, v):
        """Turns of each drum for a value: the units run smoothly, the others follow on the last tenth."""
        out, f = [], v
        for k in range(len(self.drums)):
            lo = math.floor(v / 10 ** k)
            if k == 0:
                x = v
            else:
                below = (v / 10 ** (k - 1)) % 10
                x = lo + max(0.0, below - 9.0)
            out.append(x)
        return out

    def key(self, frame, n, frames=6):
        """Roll from the last value to n, landing at frame + frames."""
        for d, a, b in zip(self.drums, self._pose(self.value), self._pose(n)):
            if a != b:
                e2f.key(d, "rotation_euler", frame, -PI / 5 * a, 0)
                e2f.key(d, "rotation_euler", frame + frames, -PI / 5 * b, 0)
        self.value = n

    def put(self, n):
        for d, a in zip(self.drums, self._pose(n)):
            d.rotation_euler[0] = -PI / 5 * a
        self.value = n

    def run(self, f0, f1, v0, v1):
        for f in range(int(f0), int(f1) + 1):
            s = (f - f0) / max(1, f1 - f0)
            s = s * s * (3 - 2 * s)
            for d, a in zip(self.drums, self._pose(v0 + (v1 - v0) * s)):
                e2f.key(d, "rotation_euler", f, -PI / 5 * a, 0)
        self.value = v1


# ----------------------------------------------------------------------------- the tail section


def foil(f, thick=0.115):
    """Half thickness of a symmetric section at chord fraction f, as a fraction of the chord."""
    f = max(0.0, min(1.0, f))
    return thick / 0.2 * (0.2969 * math.sqrt(f) - 0.1260 * f - 0.3516 * f * f + 0.2843 * f ** 3 - 0.1030 * f ** 4)


def _fr(a, b, n=28):
    """Chord fractions from a to b, close together near the leading edge."""
    return [a + (b - a) * (k / n) ** (1.8 if a < 0.001 else 1.0) for k in range(n + 1)]


def build_tail(name, col, M, chord, width, hinge, parent=None, elev=0.72, slot=None):
    """A slice of a horizontal tail, sawn open on the near side: skin, ribs with lightening holes, two spars, a bare-metal
    leading edge, the elevator on its own hinge. Local origin = the pivot (chord fraction `hinge`); x aft.
    slot = half width of a gap in the leading edge for the actuator arms. Returns the tail and elevator empties."""
    root = e2f.empty(name, (0, 0, 0), col)
    if parent is not None:
        root.parent = parent
    X = lambda f: (f - hinge) * chord                                              # noqa: E731
    H = lambda f: foil(f) * chord                                                  # noqa: E731
    y0, y1 = -width / 2, width / 2
    t = 0.0042
    P = Parts()
    le, sp1, sp2, end = 0.055, 0.16, 0.60, elev - 0.035

    def surf(a, b, off, s):
        return [(X(f), s * (H(f) - off)) for f in _fr(a, b)]

    def nose(off):
        up = [(X(f) + (off if f < 1e-6 else off * max(0, 1 - f / le) ** 2), max(0.0, H(f) - off)) for f in _fr(0.0, le, 14)]
        return [(x, -z) for x, z in reversed(up[1:])] + up

    spans = [(y0, y1)] if slot is None else [(y0, -slot), (slot, y1)]
    for a, b in spans:
        band(P, "ts_bright", nose(0.0), nose(0.0062), a, b)
    for s in (-1, 1):
        band(P, "ts_skin", surf(le, end, 0.0, s), surf(le, end, t, s), y0, y1)
        band(P, "ts_primer", surf(le, end, t, s), surf(le, end, t + 0.0028, s), y0 + 0.001, y1)
        n = 9                                                                        # stringers
        for k in range(n):
            f = sp1 + 0.045 + (sp2 - sp1 - 0.09) * k / (n - 1)
            z = s * (H(f) - t - 0.014)
            P.box("ts_primer2", (0.004, width - 0.01, 0.024), (X(f), 0.004, z))
            P.box("ts_primer2", (0.020, width - 0.01, 0.003), (X(f) + 0.009, 0.004, z - s * 0.011))
    for f in (sp1, 0.38, sp2):                                                       # panel joints in the skin
        for s in (-1, 1):
            band(P, "ts_ink", [(X(f + e), s * (H(f + e) + 0.0002)) for e in (0, 0.0009)], [(X(f + e), s * (H(f + e) - 0.001)) for e in (0, 0.0009)], y0, y1)
    for s in (-1, 1):
        band(P, "ts_ink", surf(le, end, -0.0002, s), surf(le, end, 0.001, s), 0.0995, 0.1010)
        for f in (sp1 - 0.008, sp1 + 0.008, 0.372, 0.388, sp2 - 0.008, sp2 + 0.008):  # flush rivets along them
            for k in range(int(width / 0.028)):
                c = (X(f), y0 + 0.014 + 0.028 * k, s * (H(f) - 0.0006))
                P.cyl("ts_alu", c, (c[0], c[1], c[2] + s * 0.0009), 0.0030, 8)
    # spars: channels with flanges
    for f in (sp1, sp2):
        h = H(f) - t - 0.003
        if f == sp1 and slot:
            for a, b in spans:
                P.box("ts_primer2", (0.008, b - a - 0.004, 2 * h), (X(f), (a + b) / 2, 0))
        else:
            P.box("ts_primer2", (0.008, width - 0.004, 2 * h), (X(f), 0, 0))
        for s in (-1, 1):
            P.box("ts_primer2", (0.046, width - 0.004, 0.006), (X(f) + 0.020, 0, s * (h - 0.006)))
    # ribs: webs with lightening holes, a flange lip round the near one
    ys = [y0 + 0.012 + (width - 0.03) * k / 4 for k in range(5)]
    d = t + 0.0035
    up = surf(sp1 + 0.006 / chord, sp2 - 0.004 / chord, d, 1)
    web = up + [(x, -z) for x, z in reversed(up)]
    holes, fs = [], [0.225, 0.305, 0.385, 0.463, 0.540]
    for f in fs:
        holes.append(circ(X(f), 0, (H(f) - d) * 0.60, 30))
    fn = surf(0.0035, sp1 - 0.006 / chord, d - 0.0022, 1)
    nweb = fn + [(x, -z) for x, z in reversed(fn)]
    fa = surf(sp2 + 0.03, end - 0.004, d, 1)
    aweb = fa + [(x, -z) for x, z in reversed(fa)]
    for i, y in enumerate(ys):
        key = "ts_primer"
        extrude(P, key, web, y, y + 0.004, holes)
        if not (slot and abs(y) < slot):
            extrude(P, key, nweb, y, y + 0.004, [circ(X(0.095), 0, H(0.095) * 0.50, 26)])
        extrude(P, key, aweb, y, y + 0.004)
        if i == 0:
            for hx, f in zip(holes, fs):                                             # pressed lips round the holes
                r = (H(f) - d) * 0.60
                P.lathe(key, [(0, r), (0.0, r + 0.010), (-0.007, r + 0.004), (-0.007, r)], (X(f), y, 0), (0, 1, 0), 30)
            for s in (-1, 1):                                                        # rivets along the edge of the web
                for k in range(34):
                    f = sp1 + 0.02 + (sp2 - sp1 - 0.04) * k / 33
                    c = (X(f), y, s * (H(f) - d - 0.011))
                    P.cyl("ts_bright", c, (c[0], y - 0.0022, c[2]), 0.0032, 8)
            for f in (sp1 + 0.016, sp2 - 0.014):
                for k in range(5):
                    z = (k - 2) / 2.6 * (H(f) - 0.02)
                    P.cyl("ts_bright", (X(f), y, z), (X(f), y - 0.0022, z), 0.0032, 8)
    P.finish(name, col, M, root)
    # the elevator
    E = e2f.empty(name + "_elevator", (X(elev), 0, 0), col)
    E.parent = root
    Q = Parts()
    rn = H(elev) - 0.0005
    top = [(X(f) - X(elev), H(f)) for f in _fr(elev, 0.995, 14)]
    nose_arc = [(-rn * math.sin(a), rn * math.cos(a)) for a in [PI * k / 14 for k in range(1, 14)]]
    outl = list(reversed(top)) + nose_arc + [(x, -z) for x, z in top]
    inn = [(x * 0.985 + 0.002, z * 0.90) for x, z in outl]
    band(Q, "ts_skin", outl, inn, y0 + 0.004, y1)
    eh = [circ((X(f) - X(elev)), 0, H(f) * 0.52, 24) for f in (0.765, 0.825, 0.88)]
    for y in (y0 + 0.014, 0.0, y1 - 0.02):
        extrude(Q, "ts_primer", [(x * 0.975 + 0.002, z * 0.885) for x, z in outl], y, y + 0.004, eh)
    Q.cyl("ts_bright", (0, y0 - 0.012, 0), (0, y1, 0), 0.011, 20)
    for y in (y0 + 0.0, 0.03, y1 - 0.03):
        Q.box("ts_alu", (0.05, 0.012, 0.030), (-0.01, y, 0))
    Q.finish(name + "_elev", col, M, E)
    # elevator hinge brackets on the rear of the fixed part
    R = Parts()
    for y in (y0 - 0.006, y1 - 0.045):
        R.beam("ts_alu", (X(end) - 0.03, y, 0), (X(elev), y, 0), 0.008, 0.034)
        R.cyl("ts_steel", (X(elev), y - 0.008, 0), (X(elev), y + 0.008, 0), 0.020, 24)
    R.finish(name + "_brk", col, M, root)
    return root, E


def arrow(name, L, w, col, mat, parent, at, down=False, tip=True):
    """A flat arrow facing -Y. Its origin is its tip (tip=True: it grows out from the point it pushes on) or its foot.
    Points up, or down. Grows with scale (all three axes)."""
    hl = min(0.5 * L, w * 1.5)
    o0 = -L if tip else 0.0
    pts = [(-w * 0.20, 0), (w * 0.20, 0), (w * 0.20, L - hl), (w * 0.5, L - hl), (0, L), (-w * 0.5, L - hl), (-w * 0.20, L - hl)]
    s = -1 if down else 1
    P = Parts()
    extrude(P, "a", [(x, s * (z + o0)) for x, z in pts], -0.003, 0.003)
    o = P.finish(name, col, {"a": mat}, parent, smooth=0)["a"]
    o.location = at
    return o
