"""Titan (video 15, photoreal remake): the bow wreck of the old liner, shared by sea_parts.bow() (full size, on the sea
floor) and tank.bow_model() (the table miniature). Private to those two functions: call them, not this file.

build(col, parent, name, spec) -> (skin object, parts object, material). Units are the ship's meters: stem at x = 0,
running back toward -X, silt line near z = 0. One hull mesh and one mesh with everything else; one material, steered by
the face attribute "tint" (rust, hole, silt). The foremast lies back over the well deck; there is no funnel.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Vector, noise as mnoise

import e2f

V = Vector
BIG = dict(L=118.0, B=14.0, lift=0.0, wire=1.0, fit=1.0, post=1.5, rails=3, rail_h=1.15, ports=2.3, port_r=0.30, drips=1.0, drip=1.0, link=1.0,
           lap=0.09, sag=92.0, drop=4.0, tiers=2, bias=0.02, nscale=1.0, seams=0.55, mound=(20.0, 3.7, 1.7), mat="old_iron", gain=1.35, glow=0.0, silt=((0.042, 0.044, 0.042), (0.135, 0.135, 0.125)), silted=0.55)
MINI = dict(L=90.0, B=11.4, lift=8.6, wire=2.7, fit=1.25, post=2.7, rails=2, rail_h=1.7, ports=3.3, port_r=0.48, drips=0.16, drip=1.6, link=1.7,
            lap=0.13, sag=70.0, drop=1.5, tiers=1, bias=-0.075, nscale=0.42, seams=0.16, mound=(7.0, 3.0, 1.8), mat="bow_iron", gain=1.6, glow=0.05, silt=((0.085, 0.072, 0.050), (0.20, 0.17, 0.12)), silted=0.45)

STEEL, RUST, HOLE, DECK, SILT, PALE = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0.15, 0, 0.35), (0, 0, 1), (0.35, 0, 0.12)
FC, W0, W1, HOUSE, TIER2 = -32.5, -32.5, -50.5, -51.5, -60.0     # forecastle's end, the well deck, the two house fronts


class Geo:
    def __init__(self):
        self.v, self.f, self.t = [], [], []

    def add(self, vs, fs, tint):
        n = len(self.v)
        self.v += [tuple(p) for p in vs]
        self.f += [tuple(n + i for i in f) for f in fs]
        self.t += [tint] * len(fs)

    def tube(self, pts, r, tint, n=6, r2=None, closed=False):
        """A round bar along points (r to r2)."""
        pts = [V(p) for p in pts]
        m = len(pts)
        vs, u = [], None
        for i, p in enumerate(pts):
            a = pts[(i - 1) % m] if closed or i else p
            b = pts[(i + 1) % m] if closed or i < m - 1 else p
            d = (b - a).normalized()
            u = d.cross(V((0, 0, 1)) if abs(d.z) < 0.95 else V((1, 0, 0))) if u is None else u - d * u.dot(d)
            u = u.normalized()
            w = d.cross(u)
            q = r if r2 is None else r + (r2 - r) * i / (m - 1)
            vs += [p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * q for k in range(n)]
        fs = [(i * n + k, i * n + (k + 1) % n, ((i + 1) % m) * n + (k + 1) % n, ((i + 1) % m) * n + k) for i in range(m if closed else m - 1) for k in range(n)]
        if not closed:
            fs += [tuple(range(n))[::-1], tuple((m - 1) * n + k for k in range(n))]
        self.add(vs, fs, tint)

    def turn(self, at, prof, tint, n=16, axis=(0, 0, 1)):
        """A turned part: profile [(radius, height along axis)]."""
        ax = V(axis).normalized()
        u = ax.orthogonal().normalized()
        w = ax.cross(u)
        vs = [V(at) + ax * h + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r for r, h in prof for k in range(n)]
        fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
        fs.append(tuple((len(prof) - 1) * n + k for k in range(n)))
        self.add(vs, fs, tint)

    def box(self, at, size, tint, ax=None, taper=1.0):
        """A box on three axes; taper narrows its far end along the third axis."""
        a, b, c = [V(q) for q in (ax or ((1, 0, 0), (0, 1, 0), (0, 0, 1)))]
        vs = []
        for k in (-1, 1):
            s = taper if k > 0 else 1.0
            vs += [V(at) + a * (i * size[0] / 2 * s) + b * (j * size[1] / 2 * s) + c * (k * size[2] / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.add(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tint)

    def drip(self, p, out, r, length, rng):
        """A rusticle: a thin lumpy icicle of rust hanging down."""
        n, vs = 5, []
        a0 = rng.random() * 6
        for h, q in ((0.0, 0.8), (0.3, 1.0), (0.65, 0.55), (1.0, 0.08)):
            c = V(p) + V(out) * r * 0.5 + V((rng.uniform(-0.25, 0.25) * r, rng.uniform(-0.25, 0.25) * r, -length * h))
            vs += [c + V((math.cos(a0 + 2 * math.pi * k / n), math.sin(a0 + 2 * math.pi * k / n), 0)) * r * q for k in range(n)]
        self.add(vs, [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(3) for k in range(n)], (rng.uniform(0.7, 1.0), 0, 0))

    def finish(self, name, col, mat, parent, angle):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.materials.append(mat)
        at = me.attributes.new("tint", "FLOAT_VECTOR", "FACE")
        at.data.foreach_set("vector", np.array(self.t, dtype=np.float32).ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(angle))
        me.update()
        o = e2f.link(bpy.data.objects.new(name, me), col)
        o.parent = parent
        return o


def _material(s):
    """Old iron: dark steel, brown and orange rust in runs, silt lying on whatever faces up; dark toward the cut end."""
    mat, nd, bsdf = e2f.material(s["mat"], Roughness=0.9)
    co = e2f.object_coords(nd)

    def mapped(scale):
        m = nd.new("ShaderNodeMapping")
        m.inputs["Scale"].default_value = scale
        nd.l.new(co, m.inputs["Vector"])
        return m.outputs["Vector"]

    sc = s["nscale"]

    def step(x, a, b):
        n = nd.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        nd.set(n, "Value", x)
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
        return n.outputs["Result"]

    def sep(vec):
        n = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(vec, n.inputs[0])
        return n.outputs

    mul, add = (lambda a, b: nd.math("MULTIPLY", a, b)), (lambda a, b, **k: nd.math("ADD", a, b, **k))
    at = nd.new("ShaderNodeAttribute", attribute_name="tint")
    rust, hole, silt = sep(at.outputs["Vector"])
    p = sep(co)
    run = nd.noise(1.0, 6.0, 0.7, mapped((0.75 * sc, 0.75 * sc, 0.10 * sc)))          # runs down the sides
    blot = nd.noise(0.16 * sc, 7.0, 0.68, co)                                # great patches
    fine = nd.noise(1.7 * sc, 6.0, 0.7, co)
    g = s["gain"]
    c3 = lambda r, gg, b: e2f.rgba(r * g, gg * g, b * g)
    c = nd.mix(fine, c3(0.020, 0.021, 0.021), c3(0.072, 0.069, 0.064))
    low = mul(step(p["Z"], 9.0 + s["lift"], 1.0), 0.16)                 # browner toward the silt
    brown = step(add(add(mul(run, 0.55), mul(blot, 0.45)), add(add(low, s["bias"]), mul(rust, 0.30))), 0.47, 0.66)
    c = nd.mix(brown, c, nd.mix(fine, c3(0.060, 0.025, 0.013), c3(0.190, 0.072, 0.028)))
    orange = step(add(add(mul(run, 0.7), mul(fine, 0.3)), add(mul(rust, 0.14), s["bias"])), 0.60, 0.78)
    c = nd.mix(mul(orange, 0.85), c, c3(0.43, 0.165, 0.045))
    geo = nd.new("ShaderNodeNewGeometry")
    up = mul(step(sep(geo.outputs["Normal"])["Z"], 0.45, 0.9), mul(step(add(mul(blot, 0.5), mul(fine, 0.5)), 0.34, 0.58), s["silted"]))
    grain = add(mul(nd.noise(0.5, 6.0, 0.65, co), 0.7), mul(nd.noise(7.0, 5.0, 0.7, co), 0.3))
    c = nd.mix(add(up, silt, clamp=True), c, nd.mix(grain, e2f.rgba(*s["silt"][0]), e2f.rgba(*s["silt"][1])))
    c = nd.mix(hole, c, e2f.rgba(0.003, 0.003, 0.004))
    c = nd.mix(mul(step(p["X"], -s["L"] + 24.0, -s["L"] + 1.0), nd.math("SUBTRACT", 1.0, silt, clamp=True)), c, e2f.rgba(0.002, 0.002, 0.003))
    nd.set(bsdf, "Base Color", c)
    if s["glow"]:
        nd.set(bsdf, "Emission Color", c)
        nd.set(bsdf, "Emission Strength", s["glow"])
    # plate seams and pitted scale
    xz = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(p["X"], xz.inputs["X"])
    nd.l.new(p["Z"], xz.inputs["Y"])
    br = nd.new("ShaderNodeTexBrick", inputs={"Scale": 1.0, "Mortar Size": 0.045, "Mortar Smooth": 0.4, "Brick Width": 7.5, "Row Height": 1.55, "Color1": e2f.gray(1), "Color2": e2f.gray(1), "Mortar": e2f.gray(0)})
    nd.l.new(xz.outputs[0], br.inputs["Vector"])
    iron = nd.math("SUBTRACT", 1.0, step(silt, 0.8, 0.95))
    nd.set(bsdf, "Alpha", nd.math("SUBTRACT", 1.0, mul(step(silt, 0.8, 0.95), step(add(rust, mul(nd.math("SUBTRACT", fine, 0.5), 0.5)), 0.1, 0.9)), clamp=True))      # the drift thins out into the sea floor
    h = add(mul(mul(br.outputs["Color"], iron), 0.22), add(mul(fine, 0.55), mul(run, 0.30)))
    nd.set(bsdf, "Normal", nd.bump(h, strength=s["seams"], distance=0.22 * s["unit"]))
    return mat


def build(col, parent, name, spec, unit=1.0):
    s = dict(spec, unit=unit)
    L, B, lift, wr, ft = s["L"], s["B"], s["lift"], s["wire"], s["fit"]
    rng = random.Random(1912)
    mat = _material(s)

    def sag(x):                                             # the decks give way toward the after end
        return s["drop"] * max(0.0, (-s["sag"] - x) / (L - s["sag"])) ** 1.7

    def breadth(x, z):
        t = max(0.0, min(1.0, 1 + x / 46.0))                # 0 at 46 m aft, 1 at the stem
        return max(0.14, B * (1 - t ** max(1.25, 2.0 + 0.055 * (z - lift))))

    def deck(x):
        return 15.0 + lift + 3.0 * max(0.0, 1 + x / 60.0) ** 2 - sag(x)

    fdeck = lambda x: deck(x) + 0.85                        # the forecastle deck
    well = lambda x: deck(x) - 2.6
    top = lambda x: fdeck(x) + 0.25 if x >= FC else (deck(x) - 1.3 if x > W1 else deck(x) + 0.1)
    floor = lambda x: fdeck(x) if x >= FC else (well(x) if x > W1 else deck(x))

    def side_at(x, z, sd, off=0.0):
        """A point on the hull and the direction out of it."""
        dx, dz = 0.2, 0.2
        n = V(((breadth(x - dx, z) - breadth(x + dx, z)) / (2 * dx), 1.0, (breadth(x, z - dz) - breadth(x, z + dz)) / (2 * dz))).normalized()
        n = V((n.x, sd * n.y, n.z))
        return V((x, sd * breadth(x, z), z)) + n * off, n

    # ---- the hull: strakes of plating lapped in and out
    k = Geo()
    xs = []
    x = -L
    while x < -46.01:
        xs.append(x)
        x += 1.5
    xs += [-46.0 + i for i in range(36)] + [-10.0 + 0.5 * i for i in range(16)] + [-2.0 + 0.2 * i for i in range(11)]
    xs = sorted([q for q in xs if min(abs(q - W0), abs(q - W1)) > 0.3] + [W0 - 0.01, W0, W1, W1 + 0.01])
    ns = 13 if lift else 14
    rows = []
    for j in range(ns):
        rows += [(j / ns, j % 2), ((j + 1) / ns, j % 2)]
    nr = len(rows)
    z_of = lambda x, v: -4.0 + (top(x) + 4.0) * v
    for sd in (-1, 1):
        n0 = len(k.v)
        for x in xs:
            for v, odd in rows:
                z = z_of(x, v)
                wob = 0.05 * mnoise.noise(V((x * 0.35, z * 0.5, 3.0 * sd))) * min(1.0, -x / 6.0)       # tired plates
                k.v.append((x, sd * (breadth(x, z) + s["lap"] * odd * min(1.0, 0.05 - x / 3.0) + wob), z))
        for i in range(len(xs) - 1):
            for j in range(nr - 1):
                a = n0 + i * nr + j
                q = (a, a + nr, a + nr + 1, a + 1)
                k.f.append(q if sd < 0 else q[::-1])
                k.t.append((0.75, 0, 0) if j % 2 else (0.12 * (j // 2 % 3), 0, 0))
    half = len(xs) * nr
    for j in range(nr - 1):                                 # the stem bar and the plain dark end
        a, b = (len(xs) - 1) * nr + j, half + (len(xs) - 1) * nr + j
        k.f.append((a, b, b + 1, a + 1))
        k.t.append((0.4, 0, 0))
        k.f.append((j, j + 1, half + j + 1, half + j))
        k.t.append(HOLE)
    skin = k.finish(f"{name}_skin", col, mat, parent, 38)

    g = Geo()
    g.tube([(0.03, 0, z) for z in (-4, 4, 10, top(0) + 0.05)], 0.20, (0.5, 0, 0), 8)
    # ---- decks and the two steps of the well deck
    dx = [q for q in xs if not abs(q - W0 + 0.01) < 1e-6 and not abs(q - W1 - 0.01) < 1e-6]
    for a, b in zip(dx, dx[1:]):
        f = floor((a + b) / 2)
        off = f - {True: fdeck, False: deck}[(a + b) / 2 >= FC]((a + b) / 2)
        fn = (lambda x: fdeck(x) + off) if (a + b) / 2 >= FC else (lambda x: deck(x) + off)
        na, nb = breadth(a, fn(a)) - 0.02, breadth(b, fn(b)) - 0.02
        g.add([(a, -na, fn(a)), (b, -nb, fn(b)), (b, 0, fn(b) + 0.18), (a, 0, fn(a) + 0.18), (b, nb, fn(b)), (a, na, fn(a))], [(0, 1, 2, 3), (3, 2, 4, 5)], DECK)
    for x, hi in ((W0, fdeck(W0)), (W1, deck(W1))):
        lo, b = well(x), breadth(x, 15.0 + lift) - 0.05
        g.box((x, 0, (lo + hi) / 2), (0.25, 2 * b, hi - lo + 0.2), (0.35, 0, 0))
        sgn = -1 if x == W0 else 1
        for y in (-8.2, -4.4, 4.4, 8.2):                    # doors
            g.box((x + sgn * 0.14, y * B / 14, lo + 1.15), (0.08, 0.95 * ft, 1.9), HOLE)
        for i in range(-3, 4):
            g.turn((x + sgn * 0.12, i * 2.9 * B / 14 + 0.3, hi - 0.75), [(0.24, 0), (0.24, 0.05)], HOLE, 8, (sgn, 0, 0))

    # ---- portholes
    def port(x, z, sd, r, seg=10):
        p, n = side_at(x, z, sd, s["lap"] + 0.02)
        g.turn(p - n * 0.05, [(r * 1.38, 0), (r * 1.34, 0.10), (r * 1.02, 0.11)], (0.6, 0, 0), seg, n)
        g.turn(p - n * 0.05, [(r, 0.115), (r * 0.98, 0.12)], HOLE, seg, n)

    ports, drips = [], []                                   # (point, out, radius, length)
    for sd in (-1, 1):
        for row, (dz, x0, x1, every) in enumerate([(-2.9, -11.5, -L + 3, 1.0), (-5.6 if not lift else -7.0, -10.0, -L + 3, 1.0), (-8.3, -14.0, -L + 3, 1.6)][:2 if lift else 3] + []):
            x, i = x0, 0
            while x > x1:
                if (i + row) % 6 != 4 and (row or not W1 < x < W0):
                    z = deck(x) + dz
                    port(x, z, sd, s["port_r"])
                    ports.append((x, z, sd))
                    if rng.random() < 0.55 * s["drips"] ** 0.5:
                        p, n = side_at(x + rng.uniform(-0.2, 0.2), z - s["port_r"] * 1.2, sd, s["lap"])
                        drips.append((p, n, rng.uniform(0.05, 0.10), rng.uniform(0.6, 2.4)))
                x -= s["ports"] * every * rng.uniform(0.96, 1.04)
                i += 1
        # moulding along the sheer
        for a, b in ((-0.2, FC), (W0 - 0.05, W1), (W1 - 0.05, -L)):
            m = 26
            g.tube([side_at(a + (b - a) * i / m, top(a + (b - a) * i / m) - 0.12, sd, s["lap"] + 0.03)[0] for i in range(m + 1)], 0.11 * (1 + ft) / 2, (0.8, 0, 0), 6)

    # ---- anchors in their hawse pipes, high on the bow
    for sd in (-1, 1):
        p, n = side_at(-7.6, fdeck(-7.6) - 3.6, sd, s["lap"])
        al = n.cross(V((0, 0, 1))).normalized()
        upv = al.cross(n).normalized()
        if upv.z < 0:
            upv = -upv
        q = 1.15 * ft
        g.turn(p, [(1.12 * q, -0.1), (1.12 * q, 0.10), (1.02 * q, 0.22), (0.82 * q, 0.24), (0.70 * q, 0.06)], (0.7, 0, 0), 24, n)
        g.turn(p, [(0.72 * q, 0.05), (0.70 * q, 0.08)], HOLE, 20, n)
        g.tube([p + upv * 0.25, p + n * 0.40 - upv * 0.35 * q, p + n * 0.55 - upv * 1.3 * q], 0.25 * q, (0.6, 0, 0), 8)             # shank
        c = p + n * 0.55 - upv * 1.45 * q
        g.turn(c - al * 1.15 * q, [(0.26 * q, 0), (0.34 * q, 0.15 * q), (0.40 * q, 1.15 * q), (0.34 * q, 2.15 * q), (0.26 * q, 2.3 * q)], (0.7, 0, 0), 14, al)     # crown
        g.box(c - upv * 0.30 * q, (1.0 * q, 0.7 * q, 0.35 * q), (0.7, 0, 0), (al, n, upv))
        for e in (-1, 1):                                                                                        # flukes, up either side of the pipe
            tip = (upv * 0.95 + n * 0.10 + al * e * 0.30).normalized()
            wd = tip.cross(n).normalized()
            root_ = c + al * e * 0.98 * q + n * 0.05
            vs = [root_ + wd * a * q + tip * b * q + n * h * q for h in (-0.14, 0.16) for a, b in ((-0.34, -0.1), (0.34, -0.1), (0.52, 1.15), (0.0, 2.45), (-0.52, 1.15))]
            g.add(vs, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(m, (m + 1) % 5, (m + 1) % 5 + 5, m + 5) for m in range(5)], (0.8, 0, 0))
        for i in range(7):
            drips.append((c + al * rng.uniform(-1.2, 1.2) * q - upv * 0.3, n, rng.uniform(0.08, 0.14), rng.uniform(0.8, 3.0)))

    # ---- the forecastle: chains, capstans, crane, bollards, breakwater, hatch
    def chain(pts, a, r):
        pts = [V(p) for p in pts]
        cum = [0.0]
        for p, q in zip(pts, pts[1:]):
            cum.append(cum[-1] + (q - p).length)
        pitch, i = a * 1.45, 0
        while (i + 0.5) * pitch < cum[-1]:
            d = (i + 0.5) * pitch
            j = next(j for j in range(len(pts) - 1) if cum[j + 1] >= d)
            c = pts[j].lerp(pts[j + 1], (d - cum[j]) / (cum[j + 1] - cum[j]))
            t = (pts[j + 1] - pts[j]).normalized()
            sidev = t.cross(V((0, 0, 1))).normalized()
            u = sidev if i % 2 else (V((0, 0, 1)) * 0.8 + sidev * 0.6).normalized()
            ring = []
            for h in range(12):
                an = 2 * math.pi * h / 12
                ring.append(c + t * (math.cos(an) * a * 0.55 + (0.45 * a if math.cos(an) > 0.01 else -0.45 * a if math.cos(an) < -0.01 else 0)) + u * math.sin(an) * a * 0.62)
            g.tube(ring, r, (rng.uniform(0.6, 1.0), 0, 0), 6, closed=True)
            i += 1

    lk = s["link"]
    for sd in (-1, 1):
        yq = lambda y: y * min(1.0, B / 14 + 0.06)
        hx, hy = -9.6, yq(3.1)
        g.turn((hx, sd * hy, fdeck(hx)), [(0.95 * ft, 0), (0.95 * ft, 0.28), (0.62 * ft, 0.34)], (0.6, 0, 0), 18)              # deck end of the pipe
        g.turn((hx, sd * hy, fdeck(hx) + 0.335), [(0.62 * ft, 0), (0.6 * ft, 0.01)], HOLE, 18)
        path = [(hx, sd * hy, fdeck(hx) + 0.42), (hx - 1.2, sd * (hy + 0.05), fdeck(hx) + 0.38)] + [(x, sd * (hy + 0.10 * math.sin(x * 1.1 + sd)), fdeck(x) + 0.32) for x in (-12, -13, -14, -15, -16, -17)] + [(-18.2, sd * hy, fdeck(-18) + 0.7)]
        chain(path, 0.55 * lk, 0.115 * lk)
        cap = lambda q: [(1.25 * q, 0), (1.25 * q, 0.22 * q), (0.80 * q, 0.36 * q), (0.62 * q, 0.85 * q), (0.66 * q, 1.25 * q), (0.98 * q, 1.45 * q), (1.02 * q, 1.72 * q), (0.80 * q, 1.90 * q), (0.25 * q, 1.98 * q)]
        for cx, cy, q in ((-19.4, hy, 1.0), (-15.0, yq(6.1), 0.72)):
            g.turn((cx, sd * cy, fdeck(cx)), [(a * ft, b * ft) for a, b in cap(q)], (0.45, 0, 0), 22)
            for h in range(8):                                                                                                   # whelps
                an = 2 * math.pi * h / 8
                d = V((math.cos(an), math.sin(an), 0))
                g.box(V((cx, sd * cy, fdeck(cx) + 0.88 * q * ft)) + d * 0.72 * q * ft, (0.22 * q * ft, 0.14 * q * ft, 1.05 * q * ft), (0.6, 0, 0), (d, V((0, 0, 1)).cross(d), (0, 0, 1)))
        for bx in (-5.6, -12.6, -22.5, -29.5, -56.0):                                                                            # bollards
            z = floor(bx) + 0.1
            by = breadth(bx, z) - 1.15 * ft
            if by < 0.8 or (bx < W1 and lift):
                continue
            tx = V((breadth(bx - 0.6, z) - breadth(bx + 0.6, z), 0, 0)).x / 1.2
            d = V((1, -sd * tx, 0)).normalized()
            g.box(V((bx, sd * by, z + 0.06)), (2.3 * ft, 0.85 * ft, 0.14), (0.5, 0, 0), (d, V((0, 0, 1)).cross(d), (0, 0, 1)))
            for e in (-1, 1):
                g.turn(V((bx, sd * by, z)) + d * e * 0.62 * ft, [(0.27 * ft, 0), (0.26 * ft, 0.85 * ft), (0.35 * ft, 0.90 * ft), (0.33 * ft, 1.05 * ft)], (0.5, 0, 0), 12)
        # breakwater, a V across the deck
        a, b = V((-24.6, sd * yq(9.4), fdeck(-24.6) + 0.55 * ft)), V((-21.6, 0, fdeck(-21.6) + 0.65 * ft))
        d = (b - a).normalized()
        g.box((a + b) / 2, ((b - a).length, 0.16 * ft, 1.25 * ft), (0.4, 0, 0), (d, V((0, 0, 1)).cross(d).normalized(), (0, 0, 1)))
        for h in range(5):
            c = a.lerp(b, (h + 0.5) / 5) + V((-0.4, 0, -0.25))
            g.box(c, (0.8, 0.1 * ft, 0.7), (0.5, 0, 0))
        g.turn((-29.0, sd * yq(5.6), fdeck(-29)), [(0.55 * ft, 0), (0.50 * ft, 1.3 * ft), (0.62 * ft, 1.35 * ft), (0.50 * ft, 1.36 * ft), (0.46 * ft, 0.9 * ft)], (0.5, 0, 0), 14)      # ventilator stumps
    # the spare anchor's well and the crane at the prow
    g.box((-4.6, 0, fdeck(-4.6) + 0.12), (2.6, 1.5, 0.16), HOLE)
    g.box((-4.4, 0, fdeck(-4.4) + 0.30), (2.3, 0.30 * ft, 0.30 * ft), (0.8, 0, 0))
    g.box((-3.4, 0, fdeck(-3.4) + 0.34), (0.45 * ft, 1.3 * ft, 0.4 * ft), (0.8, 0, 0))
    cz = fdeck(-7.6)
    g.turn((-7.6, 0, cz), [(0.75 * ft, 0), (0.70 * ft, 0.4), (0.42 * ft, 0.7), (0.36 * ft, 2.3), (0.46 * ft, 2.4), (0.40 * ft, 2.7)], (0.5, 0, 0), 16)
    jib = [V((-7.9, 0, cz + 1.4)), V((-6.0, 0, cz + 2.3)), V((-3.6, 0, cz + 2.95)), V((-1.6, 0, cz + 3.0))]
    for sd in (-1, 1):
        g.tube([p + V((0, sd * 0.28 * ft * (1 - 0.22 * i), 0)) for i, p in enumerate(jib)], 0.13 * ft, (0.7, 0, 0), 6)
    for i in range(6):
        p = jib[0].lerp(jib[3], (i + 0.5) / 6) + V((0, 0, 0.45 * math.sin(math.pi * (i + 0.5) / 6)))
        g.box(p, (0.10 * ft, 0.55 * ft, 0.10 * ft), (0.7, 0, 0))
    g.tube([(-7.6, 0, cz + 2.7), (-1.6, 0, cz + 3.05)], 0.05 * wr, (0.8, 0, 0), 5)
    g.tube([(-1.7, 0, cz + 3.0), (-1.75, 0.05, cz + 1.3)], 0.05 * wr, (0.8, 0, 0), 5)

    def hatch(x, z, lx, ly, h):
        for e in (-1, 1):
            g.box((x + e * lx / 2, 0, z + h / 2), (0.22 * ft, ly + 0.22 * ft, h), (0.55, 0, 0))
            g.box((x, e * ly / 2, z + h / 2), (lx, 0.22 * ft, h), (0.55, 0, 0))
        g.box((x, 0, z + h * 0.35 + 0.1), (lx - 0.1, ly - 0.1, 0.05), HOLE)
        for e in (-0.25, 0.1):
            g.box((x + e * lx, 0, z + h - 0.2), (0.25 * ft, ly, 0.22 * ft), (0.7, 0, 0))

    hatch(-26.8, fdeck(-26.8), 4.4, 5.2, 1.0 * ft)
    hatch(-41.3, well(-41.3), 6.0, 5.6, 1.1 * ft)
    # cargo cranes folded down on the well deck
    for sd, cx, to in ((-1, -36.0, -1), (1, -36.6, -1), (-1, -47.4, 1), (1, -47.0, 1)):
        y = sd * 6.6 * B / 14
        z = well(cx)
        g.turn((cx, y, z), [(0.85 * ft, 0), (0.80 * ft, 1.3), (0.95 * ft, 1.4), (0.95 * ft, 2.3), (0.5 * ft, 2.7)], (0.5, 0, 0), 16)
        a, b = V((cx + to * 0.3, y, z + 2.1)), V((cx + to * 7.2, y + sd * 0.9, z + 1.15 + 0.5 * rng.random()))
        for e in (-1, 1):
            g.tube([a + V((0, e * 0.42 * ft, 0)), b + V((0, e * 0.16 * ft, 0))], 0.12 * ft, (0.7, 0, 0), 6)
        for i in range(7):
            g.box(a.lerp(b, (i + 0.5) / 7), (0.1 * ft, 0.7 * ft * (1 - 0.08 * i), 0.1 * ft), (0.7, 0, 0))

    # ---- the front of the house: two low decks, giving way toward the after end
    z1, z2 = (lambda x: deck(x) + 2.8 - 0.25 * sag(x)), (lambda x: deck(x) + 5.3 - 0.5 * sag(x))
    dip = lambda x, y, k: (0.42 if s["tiers"] > 1 else 0.30) * mnoise.noise(V((x * 0.16, y * 0.22, k)))
    for x0, hw, za, zb, kk in ((HOUSE, B - 1.0, deck, z1, 1.0), (TIER2, B - 2.7, z1, z2, 9.0))[:s["tiers"]]:
        nx, ny = (34, 16) if s["tiers"] > 1 else (24, 12)
        gx = [x0 + (-L + 0.3 - x0) * i / nx for i in range(nx + 1)]
        for i in range(nx):                                                                      # side walls
            for sd in (-1, 1):
                a, b = gx[i], gx[i + 1]
                q = [(a, sd * hw, za(a) - 0.1), (b, sd * hw, za(b) - 0.1), (b, sd * hw, zb(b) + dip(b, sd * hw, kk)), (a, sd * hw, zb(a) + dip(a, sd * hw, kk))]
                g.add(q, [(0, 1, 2, 3) if sd > 0 else (3, 2, 1, 0)], (0.25, 0, 0))
                w = 1.0 if kk > 5 else 0.62
                n = 1 if w * ft > 1.2 else 2
                for e in range(n):
                    xm = a + (b - a) * (e + 0.5) / n
                    if xm > -L + 2:
                        g.box((xm, sd * (hw + 0.02), (za(xm) + zb(xm)) / 2 + 0.15), (w * ft, 0.08, 1.15), HOLE)
                        if rng.random() < 0.6:
                            drips.append((V((xm + rng.uniform(-0.5, 0.5), sd * hw, (za(xm) + zb(xm)) / 2 - 0.4)), V((0, sd, 0)), 0.07, rng.uniform(0.4, 1.2)))
        for j in range(ny):                                                                      # front wall and its windows
            y, y2 = -hw + 2 * hw * j / ny, -hw + 2 * hw * (j + 1) / ny
            g.add([(x0, y, za(x0) - 0.1), (x0, y2, za(x0) - 0.1), (x0, y2, zb(x0) + dip(x0, y2, kk)), (x0, y, zb(x0) + dip(x0, y, kk))], [(0, 1, 2, 3)], (0.3, 0, 0))
            ym, zm = (y + y2) / 2, (za(x0) + zb(x0)) / 2 + 0.1
            g.box((x0 + 0.02, ym, zm), (0.08, 1.05, 1.35), HOLE)
            for e in (-1, 1):
                g.box((x0 + 0.07, ym + e * 0.57, zm), (0.12, 0.11 * ft, 1.5), (0.6, 0, 0))
                g.box((x0 + 0.07, ym, zm + e * 0.72), (0.12, 1.25, 0.11 * ft), (0.6, 0, 0))
        vs, fs = [], []                                                                          # roof, sagging, with its edge
        nx, ny = (90, 44) if s["tiers"] > 1 else (36, 20)
        gx = [x0 + (-L + 0.3 - x0) * i / nx for i in range(nx + 1)]
        for i in range(nx + 1):
            for j in range(ny + 1):
                y = (-1 + 2 * j / ny) * (hw + 0.45)
                x = gx[i] + (0.5 if i == 0 else 0)
                vs.append((x, y, zb(x) + dip(x, y, kk) - (0.0 if j in (0, ny) else 0.5 * max(0.0, mnoise.noise(V((x * 0.09, y * 0.12, kk + 4))))) + 0.02))
        for i in range(nx):
            for j in range(ny):
                a = i * (ny + 1) + j
                xm, ym = (gx[i] + gx[i + 1]) / 2, (-1 + 2 * (j + 0.5) / ny) * hw
                if 0 < j < ny - 1 and mnoise.noise(V((xm * 0.17, ym * 0.17, kk + 11))) + 0.22 * mnoise.noise(V((xm * 0.9, ym * 0.9, kk))) > (0.22 if s["tiers"] > 1 else 0.13):      # rusted through: the beams show
                    if j % 4:
                        continue
                    p, q = V(vs[a]), V(vs[a + ny + 1])
                    g.tube([p - V((0, 0, 0.12)), (p + q) / 2 - V((0, 0, 0.12 + 0.08 * rng.random())), q - V((0, 0, 0.12))], 0.09 * ft ** 2, (0.8, 0, 0), 5)
                    if rng.random() < 0.5:
                        drips.append((p.lerp(q, rng.random()) - V((0, 0, 0.2)), V((0, 0, 0)), 0.07, rng.uniform(0.3, 1.0)))
                    continue
                fs.append((a, a + 1, a + ny + 2, a + ny + 1))
        g.add(vs, fs, DECK)
        rim = [vs[i * (ny + 1)] for i in range(nx, -1, -1)] + [vs[j] for j in range(1, ny + 1)] + [vs[i * (ny + 1) + ny] for i in range(1, nx + 1)]
        g.tube(rim, 0.13 * (1 + ft) / 2, (0.8, 0, 0), 6)
        for p in rim:
            for _ in range(1 if s["tiers"] > 1 else 3):
                drips.append((V(p) + V((rng.uniform(-1, 1) if abs(p[1]) > hw else 0, rng.uniform(-0.9, 0.9) if abs(p[1]) < hw else 0, -0.05)), V((0, 0, 0)), rng.uniform(0.05, 0.10), rng.uniform(0.3, 1.3)))

    # ---- railings
    def rail(pts, gone=0.0, bend=0.12, keep=0.0):
        """Posts and bars along points at deck height; stretches are bent or gone, never within `keep` meters of the prow."""
        pts = [V(p) for p in pts]
        run = [0.0]
        for p, q in zip(pts, pts[1:]):
            run.append(run[-1] + (q - p).length)
        n = max(1, round(run[-1] / s["post"]))
        posts = []
        for i in range(n + 1):
            d = min(run[-1] - 1e-6, run[-1] * i / n)
            j = next(j for j in range(len(pts) - 1) if run[j + 1] >= d)
            p = pts[j].lerp(pts[j + 1], (d - run[j]) / max(1e-9, run[j + 1] - run[j]))
            t = pts[j + 1] - pts[j]
            o = V((t.y, -t.x, 0)).normalized()
            lean = bend * 2.4 * mnoise.noise(V((p.x * 0.21, p.y * 0.3, 7.7))) * (0.25 if p.x > -keep else 1.0)
            posts.append((p, p + V((0, 0, s["rail_h"] * (1 - abs(lean) * 0.35))) + o * lean * s["rail_h"] * 1.6))
        hole = lambda p: p.x < -keep and mnoise.noise(V((p.x * 0.13, p.y * 0.17, 2.2))) > 0.55 - gone
        for i, (a, b) in enumerate(posts):
            if not hole(a):
                g.tube([a, b], 0.055 * wr, (0.7, 0, 0), 5)
            if i and not hole(a) and not hole(posts[i - 1][0]):
                c, d = posts[i - 1]
                for h in range(s["rails"]):
                    u = 1.0 - h * (0.36 if s["rails"] == 3 else 0.48)
                    p, q = c.lerp(d, u), a.lerp(b, u)
                    m = (p + q) / 2 - V((0, 0, 0.10 * rng.random() * (1 if a.x < -keep else 0.2)))
                    g.tube([p, m, q], (0.058 if h == 0 else 0.038) * wr, (0.75, 0, 0), 5)
                    if s["drips"] > 0.5:
                        for _ in range(3):
                            drips.append((p.lerp(q, rng.random()) - V((0, 0, 0.03)), V((0, 0, 0)), rng.uniform(0.025, 0.05), rng.uniform(0.10, 0.42)))

    def edge(a, b, sd, step=1.0, inset=0.12):
        n = max(2, int(abs(b - a) / step))
        return [(x, sd * max(0.0, breadth(x, top(x)) - inset), top(x) - 0.02) for x in (a + (b - a) * i / n for i in range(n + 1))]

    rail(edge(FC + 0.3, -0.05, -1, 0.7) + edge(-0.05, FC + 0.3, 1, 0.7)[1:], 0.12, 0.14, 13.0)       # one run, right round the prow
    for sd in (-1, 1):
        rail(edge(W1 - 0.8, -L * 0.93, sd, 2.0), 0.32, 0.25)
    b = breadth(W0, 15 + lift) - 0.6
    rail([(FC + 0.2, -b, fdeck(FC)), (FC + 0.2, b, fdeck(FC))], 0.25, 0.2)
    rail([(HOUSE + 0.2, -B + 1.6, z1(HOUSE)), (HOUSE + 0.2, B - 1.6, z1(HOUSE))], 0.38, 0.3)

    # ---- the foremast, fallen back across the well deck onto the house
    base, rest = V((-34.6, 0.9, well(-34.6) + 0.7)), V((HOUSE + 0.2, 1.6, z1(HOUSE) + 0.75))
    d = rest - base
    mast = [base + d * (i / 8) - V((0, 0, 0.25 * math.sin(math.pi * i / 8))) for i in range(9)]
    end = V((-68.5, 2.9, z2(-68.5) + 0.40)) if s["tiers"] > 1 else V((-64.0, 2.6, z1(-64.0) + 0.55))
    mast += [rest.lerp(end, i / 6) + V((0, 0, 0.55 * math.sin(math.pi * i / 6))) for i in range(1, 7)]
    g.tube(mast, 0.62 * (1 + ft) / 2, (0.75, 0, 0), 16, 0.30 * (1 + ft) / 2)
    d = (mast[6] - mast[5]).normalized()
    g.turn(mast[5] - d * 0.7, [(0.7 * ft, 0), (1.10 * ft, 0.05), (1.15 * ft, 1.3), (1.0 * ft, 1.35), (0.7 * ft, 0.4)], (0.8, 0, 0), 16, d)      # the crow's nest
    for i in (2, 4, 8, 10, 12):
        d = (mast[i + 1] - mast[i]).normalized()
        g.turn(mast[i], [(0.72 * ft, 0), (0.72 * ft, 0.35)], (0.8, 0, 0), 16, d)
    g.turn((-31.0, 0, fdeck(-31.0)), [(0.95 * ft, 0), (0.90 * ft, 0.35), (0.66 * ft, 0.40), (0.60 * ft, 0.75), (0.45 * ft, 0.55)], (0.8, 0, 0), 16)  # its step
    for i, e in ((3, (-40, -B + 0.9)), (4, (-44.5, B - 0.9)), (6, (-48.5, -B + 0.9)), (7, (-49.0, B - 0.9)), (11, (-56.0, -B + 1.4))):              # slack shrouds
        a, b = mast[i], V((e[0], e[1], top(e[0])))
        if e[0] < HOUSE:
            b.z = z1(e[0]) + 0.3
        g.tube([a.lerp(b, t) - V((0, 0, 1.5 * 4 * t * (1 - t) * 0.7)) for t in [h / 10 for h in range(11)]], 0.05 * wr, (0.9, 0, 0), 5)
    for p, q in zip(mast, mast[1:]):
        for _ in range(9):
            c = p.lerp(q, rng.random())
            drips.append((c - V((0, 0, 0.45)), V((0, 0, 0)), rng.uniform(0.05, 0.11), rng.uniform(0.4, 1.7)))

    # ---- rusticles along the sheer, the plate laps and the stem
    for sd in (-1, 1):
        for _ in range(2100):
            x = -0.4 - (L - 6) * rng.random() ** 1.15
            thick = 0.5 + mnoise.noise(V((x * 0.22, sd * 4.0, 1.0)))
            if rng.random() > thick * 1.25:
                continue
            p, n = side_at(x, top(x) - 0.18, sd, s["lap"] + 0.05)
            drips.append((p, n, rng.uniform(0.035, 0.095), rng.uniform(0.25, 0.8) + 2.8 * rng.random() ** 4 * thick * 1.6))
        for _ in range(1000):
            x = -0.8 - (L - 8) * rng.random()
            j = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]) * 1.0
            if mnoise.noise(V((x * 0.16, j * 0.7, sd * 2.0 + 0.5))) < 0.02:
                continue
            z = z_of(x, j / ns)
            if (lift and j < 8) or any(q[2] == sd and abs(q[0] - x) < 0.8 and -0.8 < z - q[1] < 2.0 for q in ports):
                continue
            p, n = side_at(x, z, sd, s["lap"] * 0.8)
            drips.append((p, n, rng.uniform(0.045, 0.09), rng.uniform(0.3, 1.5)))
    for i in range(14):
        z = 5 + (top(0) - 5) * rng.random()
        drips.append((V((0.16, rng.uniform(-0.2, 0.2), z)), V((1, 0, 0)), rng.uniform(0.05, 0.1), rng.uniform(0.5, 2.0)))
    for p, o, r, ln in drips:
        if s["drips"] >= 1 or rng.random() < s["drips"]:
            g.drip(p, o, r * s["drip"], ln * (1 + 0.25 * (s["drip"] - 1)), rng)

    # ---- the silt it lies in: a great pushed-up mound at the stem, soft drifts along the sides
    W, h0, h1 = s["mound"]
    ring = []
    m = 60
    line = [-L * (0.92 if lift else 0.99) * (1 - i / m) ** 1.25 - 0.02 for i in range(m + 1)]
    for sd, seq in ((-1, line), (1, line[::-1])):
        part = []
        for x in seq:
            _, n = side_at(min(x, -0.5), lift * 0.3 + 1.0, sd)       # (the curve is clamped right at the stem)
            part.append((V((x, sd * max(0.0, breadth(x, 1.0) - 0.35), 0)), V((n.x, n.y, 0)).normalized()))
        if sd < 0:
            ring += part
        else:
            a0, a1 = math.atan2(ring[-1][1].y, ring[-1][1].x), math.atan2(part[0][1].y, part[0][1].x)
            ring += [(V((0.0, 0, 0)), V((math.cos(a0 + (a1 - a0) * i / 14), math.sin(a0 + (a1 - a0) * i / 14), 0))) for i in range(1, 14)] + part
    nd_ = 30
    vs, fs = [], []
    for p, n in ring:
        near = math.exp(-(p.x / 15.0) ** 2)
        far = max(0.12, min(1.0, (p.x + L * (0.95 if lift else 1.05)) / 22.0))
        for j in range(nd_ + 1):
            u = j / nd_
            q = p + n * (W * (1 + 0.55 * near) * far * u)
            hgt = (h1 + (h0 - h1) * near) * far * (1 + 0.45 * mnoise.noise(q * 0.13) + 0.12 * mnoise.noise(q * 0.6))
            z = hgt * (0.5 + 0.5 * math.cos(math.pi * min(1.0, u))) ** 1.3 - (1.0 if not lift else 2.6) * u ** 2 - 0.02
            vs.append((q.x, q.y, z))
    for i in range(len(ring) - 1):
        for j in range(nd_):
            a = i * (nd_ + 1) + j
            fs.append((a, a + 1, a + nd_ + 2, a + nd_ + 1))
    g.add(vs, fs, SILT)
    g.t[-len(fs):] = [(max(0.0, (j + 0.5) / nd_ - 0.42) / 0.55, 0, 1) for _ in range(len(ring) - 1) for j in range(nd_)]
    parts = g.finish(f"{name}_parts", col, mat, parent, 40)
    return skin, parts, mat
