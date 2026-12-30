"""Titan (video 15, photoreal remake): the bow wreck of the old liner, shared by sea_parts.bow() (full size, on the sea
floor) and tank.bow_model() (the table miniature). Private to those two functions: call them, not this file.

build(col, parent, name, spec) -> (skin object, parts object, material). Units are the ship's meters: stem at x = 0,
running back toward -X, silt line near z = 0. Real proportions of the forward 140 m (the miniature: 104 m): plumb stem and
flaring bow, forecastle, well deck, the stepped house. Two meshes, the shell (point attributes "tint", "plate", "band") and
everything else (face attribute "tint": rust, hole, silt); one material. The foremast lies back onto the bridge front; the
funnel is gone, only its opening shows.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Vector, noise as mnoise

import e2f

V = Vector
# Ship's meters. L the length left standing, step the spacing along the hull, wire/fit how much thin and small things are
# thickened (the miniature's would vanish at true size), drips the share of the rusticles, drip their thickness.
BIG = dict(L=140.0, lift=0.0, step=0.7, wire=1.0, fit=1.0, post=1.5, rails=3, rail_h=1.12, port_r=0.24, port_n=12, drips=1.0, drip=1.0, link=1.0,
           lap=0.055, sag=104.0, bay=1.0, grid=1.0, bias=0.10, nscale=1.0, seams=0.6, butt=0.55, thin=False, mound=(27.0, 5.8, 1.6), mat="old_iron", gain=1.45, glow=0.0,
           silt=((0.042, 0.044, 0.042), (0.135, 0.135, 0.125)), silted=0.72)
MINI = dict(L=104.0, lift=2.0, step=1.6, wire=2.3, fit=1.25, post=2.6, rails=2, rail_h=1.45, port_r=0.36, port_n=8, drips=0.17, drip=1.7, link=1.7,
            lap=0.10, sag=86.0, bay=1.55, grid=0.52, bias=0.03, nscale=0.55, seams=0.20, butt=0.15, thin=True, mound=(9.0, 3.0, 1.2), mat="bow_iron", gain=1.75, glow=0.05,
            silt=((0.085, 0.072, 0.050), (0.20, 0.17, 0.12)), silted=0.45)

STEEL, RUST, HOLE, DECK, SILT, PALE = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0.15, 0, 0.30), (0, 0, 1), (0.30, 0, 0.10)
BEAM = 14.1                                              # half the ship's breadth
FC, HOUSE, AFRONT, BRIDGE = -38.0, -55.0, -58.0, -60.5   # forecastle's end, front of the house, front of A deck, the bridge
TIER = 2.75                                              # deck to deck
FUNNEL, STAIR = (-80.5, 3.7, 2.9), (-93.0, 3.2, 2.7)     # openings in the roof: x, half length, half width
ANCHOR = -10.5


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
        self.add(vs, [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(3) for k in range(n)], (rng.uniform(0.32, 1.0), 0, 0))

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
    """Old iron: brown and orange rust running down the sides over what is left of the black hull paint and the light band
    above it; silt on whatever faces up; plate seams and rivets on the shell (attributes "plate" and "band")."""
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
    sub = lambda a, b, **k: nd.math("SUBTRACT", a, b, **k)  # noqa: E731
    rust, hole, silt = sep(nd.new("ShaderNodeAttribute", attribute_name="tint").outputs["Vector"])
    plate = nd.new("ShaderNodeAttribute", attribute_name="plate").outputs["Vector"]
    pl = sep(plate)
    band = nd.new("ShaderNodeAttribute", attribute_name="band").outputs["Fac"]
    p = sep(co)
    run = nd.noise(1.0, 6.0, 0.7, mapped((0.95 * sc, 0.95 * sc, 0.075 * sc)))          # runs down the sides
    thin = nd.noise(1.0, 5.0, 0.7, mapped((3.4 * sc, 3.4 * sc, 0.16 * sc)))            # thin streaks
    blot = nd.noise(0.16 * sc, 7.0, 0.68, co)                                          # great patches
    fine = nd.noise(1.7 * sc, 6.0, 0.7, co)
    g = s["gain"]
    c3 = lambda r, gg, b: e2f.rgba(r * g, gg * g, b * g)  # noqa: E731
    # plates of the shell: a seam every strake and butt, each plate a little different
    br = nd.new("ShaderNodeTexBrick", inputs={"Scale": 1.0, "Mortar Size": 0.022, "Mortar Smooth": 0.3, "Brick Width": 8.5, "Row Height": 1.0, "Color1": e2f.gray(0.0), "Color2": e2f.gray(1.0), "Mortar": e2f.gray(0.5)})
    nd.l.new(plate, br.inputs["Vector"])
    each = mul(sub(br.outputs["Color"], 0.5), pl["Z"])
    seam = mul(br.outputs["Fac"], pl["Z"])
    # the anchors weep rust down the side
    ax = nd.math("ABSOLUTE", sub(p["X"], ANCHOR))
    weep = mul(mul(step(ax, 2.3, 0.3), step(p["Z"], 11.4 + s["lift"], 10.2 + s["lift"])), step(thin, 0.36, 0.56))
    paint = nd.mix(step(blot, 0.35, 0.65), c3(0.012, 0.013, 0.014), c3(0.030, 0.029, 0.028))
    light = nd.mix(fine, c3(0.105, 0.095, 0.078), c3(0.250, 0.232, 0.195))
    c = nd.mix(band, paint, light)
    amount = add(add(add(mul(run, 0.36), mul(fine, 0.18)), add(mul(thin, 0.10), mul(blot, 0.36))), add(add(mul(rust, 0.26), s["bias"]), add(mul(mul(each, sub(1.0, band)), 0.18 * s["butt"]), mul(weep, 0.25))))
    amount = sub(amount, mul(band, 0.05))
    brown = step(amount, 0.50, 0.66)
    c = nd.mix(brown, c, nd.mix(step(add(mul(fine, 0.8), mul(thin, 0.2)), 0.28, 0.72), c3(0.048, 0.016, 0.010), c3(0.225, 0.070, 0.028)))
    orange = step(add(add(add(mul(run, 0.38), mul(thin, 0.17)), mul(fine, 0.45)), add(add(mul(rust, 0.16), s["bias"] * 0.5), mul(weep, 0.12))), 0.55, 0.74)
    c = nd.mix(mul(orange, 0.85), c, nd.mix(fine, c3(0.270, 0.080, 0.026), c3(0.520, 0.180, 0.050)))
    # dark, sheltered iron behind the anchors, so that they stand out
    az = nd.math("ABSOLUTE", sub(p["Z"], 12.2 + s["lift"]))
    c = nd.mix(mul(mul(step(ax, 2.0, 1.1), step(az, 2.5, 1.4)), mul(pl["Z"], 0.85)), c, c3(0.018, 0.012, 0.010))
    c = nd.mix(mul(seam, s["butt"]), c, c3(0.030, 0.014, 0.009))
    up = mul(step(sep(nd.new("ShaderNodeNewGeometry").outputs["Normal"])["Z"], 0.45, 0.9), mul(step(add(mul(blot, 0.5), mul(fine, 0.5)), 0.38, 0.60), s["silted"]))
    grain = add(mul(nd.noise(0.5, 6.0, 0.65, co), 0.7), mul(nd.noise(7.0, 5.0, 0.7, co), 0.3))
    c = nd.mix(add(up, silt, clamp=True), c, nd.mix(grain, e2f.rgba(*s["silt"][0]), e2f.rgba(*s["silt"][1])))
    c = nd.mix(mul(step(rust, 0.62, 0.30), mul(step(rust, 0.0, 0.2), mul(step(thin, 0.55, 0.35), 0.45))), c, c3(0.030, 0.015, 0.010))
    c = nd.mix(hole, c, e2f.rgba(0.002, 0.002, 0.003))
    nd.set(bsdf, "Base Color", c)
    if s["glow"]:
        nd.set(bsdf, "Emission Color", c)
        nd.set(bsdf, "Emission Strength", s["glow"])
    iron = sub(1.0, step(silt, 0.8, 0.95))
    if s["thin"]:                                        # the miniature's drift thins out into the sand; at sea the set's distance fade
        thinned = step(add(rust, mul(sub(fine, 0.5), 0.5)), 0.1, 0.9)      # would paint the clear part dark, so there it dips under the floor
        nd.set(bsdf, "Alpha", sub(1.0, mul(step(silt, 0.8, 0.95), thinned), clamp=True))
    # rivets: a double row along every seam
    fy = nd.math("FRACT", pl["Y"])
    near = nd.math("MINIMUM", fy, sub(1.0, fy))
    row = mul(step(near, 0.035, 0.055), step(near, 0.095, 0.075))
    dot = step(nd.math("SINE", mul(pl["X"], 21.0)), 0.1, 0.8)
    h = add(add(mul(seam, -0.30), mul(mul(row, dot), mul(pl["Z"], 0.16))), add(mul(mul(fine, iron), 0.80), add(mul(mul(run, iron), 0.20), mul(mul(thin, iron), 0.12))))
    h = add(h, mul(sub(1.0, iron), mul(fine, 0.5)))
    nd.set(bsdf, "Normal", nd.bump(h, strength=s["seams"], distance=0.22 * s["unit"]))
    return mat


def build(col, parent, name, spec, unit=1.0):
    s = dict(spec, unit=unit)
    L, lift, wr, ft = s["L"], s["lift"], s["wire"], s["fit"]
    rng = random.Random(1912)
    mat = _material(s)
    N = lambda *p: mnoise.noise(V(p))  # noqa: E731

    # ---- the lines of the ship
    def sag(x, k=1.0):                                      # the decks give way toward the torn end
        return 7.5 * k * max(0.0, (-s["sag"] - x) / (L - s["sag"])) ** 1.6

    def cdeck(x):                                           # C deck: the well deck, and the line where the light paint began
        return 11.6 + lift + 3.1 * max(0.0, 1 + x / 72.0) ** 2

    fdeck = lambda x: cdeck(x) + TIER  # noqa: E731

    def level(x, n, y=0.0):                                 # n decks above C deck, aft of the bridge
        return cdeck(x) + TIER * n - sag(x, 0.45 + 0.28 * n) + (0.0 if n < 2 else 0.22 * N(x * 0.13, y * 0.2, n * 3.0))

    def top(x):                                             # the upper edge of the shell
        ease = lambda t: t * t * (3 - 2 * t)  # noqa: E731
        c = cdeck(x)
        if x >= FC:
            return c + TIER + 0.12
        if x > FC - 2.2:
            return c + TIER + 0.12 - (TIER - 1.0) * ease((FC - x) / 2.2)
        if x > HOUSE + 1.6:
            return c + 1.12
        if x > HOUSE:
            return c + 1.12 + (TIER - 1.12) * ease((HOUSE + 1.6 - x) / 1.6)
        return level(x, 1)

    def breadth(x, z):
        """Half breadth: fine and nearly straight low down, full and rounded at the deck, so the bow flares."""
        w = max(0.0, min(1.15, (z + 6.0) / (fdeck(max(x, -60.0)) + 6.0))) ** 1.7
        t = max(0.0, min(1.0, -x / (92.0 - 33.0 * w)))
        b = BEAM * (1 - (1 - t) ** (1.62 + 0.95 * w))
        return max(0.10 + 0.05 * w, b)

    def rake(x, z):                                         # the stem leans forward a very little
        return -0.03 * (fdeck(0) - z) * max(0.0, 1 + x / 26.0)

    def buckle(x, z, sd):
        """Tired plates, and the folds where the bow dug in and the hull bent."""
        w = 0.06 * N(x * 0.30, z * 0.45, 3.0 * sd) + 0.05 * N(x * 0.9, z * 0.9, 5.0 * sd)
        w += 0.42 * math.exp(-((x + 50.0 + 0.6 * z) / 4.2) ** 2) * math.sin(z * 0.75 + 1.3 * sd) * min(1.0, z / 9.0 if z > 0 else 0.0)
        w += 0.30 * math.exp(-((x + 26.0 - 0.8 * z) / 3.0) ** 2) * math.sin(z * 0.9 + sd) * max(0.0, 1 - z / 10.0)
        return w * min(1.0, -x / 5.0)

    def side_at(x, z, sd, off=0.0):
        """A point on the hull and the direction out of it."""
        d = 0.2
        n = V(((breadth(x - d, z) - breadth(x + d, z)) / (2 * d), 1.0, (breadth(x, z - d) - breadth(x, z + d)) / (2 * d))).normalized()
        n = V((n.x, sd * n.y, n.z))
        return V((x + rake(x, z), sd * (breadth(x, z) + buckle(x, z, sd)), z)) + n * off, n

    # ---- the shell: strakes of plating lapped in and out, ten below the light band and two in it
    xs, x = [], 0.0
    while x > -L:
        xs.append(x)
        x -= 0.2 if x > -2 else 0.45 * max(1.0, s["step"]) if x > -12 else 0.42 if (FC - 2.3 < x < FC + 0.3 or HOUSE - 0.3 < x < HOUSE + 1.8) else s["step"]
    xs = xs[::-1]
    LOW, UP, SUB = 10, 2, 2
    rows = [(j, q / SUB) for j in range(LOW + UP) for q in range(SUB + 1)]
    nr = len(rows)

    def z_of(x, u):                                         # u counts strakes from the bottom
        c = min(cdeck(x), top(x) - 0.2)
        return -5.0 + (c + 5.0) * u / LOW if u <= LOW else c + (top(x) - c) * (u - LOW) / UP

    vs, tint, plate, band, fs = [], [], [], [], []
    for sd in (-1, 1):
        n0 = len(vs)
        for x in xs:
            far = max(0.0, (-x - (L - 9.0)) / 9.0)
            for j, q in rows:
                z = z_of(x, j + q)
                p, _ = side_at(x, z, sd)
                y = p.y + sd * (s["lap"] * (j % 2) * min(1.0, 0.1 - x / 4.0) + far ** 2 * (1.3 + 1.6 * N(z * 0.3, sd * 3.0, 8.0)))
                vs.append((p.x + far * 7.0 * N(z * 0.42, sd * 5.0, 1.0), y, z - far ** 2 * 0.8 * N(z * 0.2, x * 0.3, 2.0)))
                h = top(x) - z
                tint.append((0.55 * math.exp(-h / 1.3) + 0.45 * far + (0.45 * s["butt"] if q in (0, 1) else 0.0), 0, 0))
                plate.append((x + 40 * sd, j + q * 0.998 + 0.001, 1.0))
                band.append(1.0 if j >= LOW else 0.0)
        for i in range(len(xs) - 1):
            for j in range(nr - 1):
                a = n0 + i * nr + j
                q = (a, a + nr, a + nr + 1, a + 1)
                fs.append(q if sd < 0 else q[::-1])
    half = len(xs) * nr
    for j in range(nr - 1):                                 # the stem bar
        a, b = (len(xs) - 1) * nr + j, half + (len(xs) - 1) * nr + j
        fs.append((a, b, b + 1, a + 1))
    me = bpy.data.meshes.new(f"{name}_skin")
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    for key, kind, field, data in (("tint", "FLOAT_VECTOR", "vector", tint), ("plate", "FLOAT_VECTOR", "vector", plate), ("band", "FLOAT", "value", band)):
        me.attributes.new(key, kind, "POINT").data.foreach_set(field, np.array(data, dtype=np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(38))
    me.update()
    skin = e2f.link(bpy.data.objects.new(f"{name}_skin", me), col)
    skin.parent = parent

    g = Geo()
    drips = []                                              # (point, out, radius, length)
    O = V((0, 0, 0))
    lx = -L + 5.0                                           # the dark inside of the torn end
    g.add([(lx, -13.2, -5), (lx, 13.2, -5), (lx, 13.2, level(lx, 1)), (lx, -13.2, level(lx, 1))], [(0, 1, 2, 3)], HOLE)
    for n in (-3, -2, -1, 0):                               # the edges of the decks, hanging out of it
        m = 16
        z = cdeck(-L) - sag(-L, 0.45) + TIER * n
        a = [V((-L + 5.2 + dx, -12.8 + 25.6 * i / m, z - dz * (1 + N(i * 0.5, n * 2.0, 4.0)))) for dx, dz in ((0, 0), (-5.0 - 2 * n * 0.3, 0.9)) for i in range(m + 1)]
        a = [p + V((1.8 * N(p.y * 0.4, n * 3.0, 1.0) if p.x < -L + 4 else 0, 0, 0)) for p in a]
        g.add(a, [(i, i + 1, i + m + 2, i + m + 1) for i in range(m)], (0.7, 0, 0.1))
        g.tube(a[m + 1:], 0.14 * ft, (0.9, 0, 0), 5)
    g.tube([(rake(0, z) + 0.03, 0, z) for z in (-5, 0, 4, 8, 12, top(0) + 0.05)], 0.17, (0.6, 0, 0), 8)

    # ---- decks
    def deck_grid(x0, x1, hw, z, step, rot, kk, keep=None, under=1.0):
        """A steel deck, sagging, rusted through in places (the beams show, and the dark under them)."""
        nx, ny = max(2, round((x0 - x1) / step)), max(6, round(2 * abs(hw((x0 + x1) / 2)) / step))
        vs, fs = [], []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            for j in range(ny + 1):
                y = (-1 + 2 * j / ny) * hw(x)
                sink = 0.0 if j in (0, ny) else 0.35 * max(0.0, N(x * 0.09, y * 0.12, kk + 4))
                if 0 < i < nx and 0 < j < ny:                                                    # (uneven, so that the holes are ragged)
                    y += 0.75 * step * N(x * 1.7, y * 1.7, kk + 20)
                    vs.append((x + 0.75 * step * N(x * 1.7, y * 1.7, kk + 30), y, z(x, y) - sink))
                else:
                    vs.append((x, y, z(x, y) - sink))
        for i in range(nx):
            for j in range(ny):
                a = i * (ny + 1) + j
                c = (V(vs[a]) + V(vs[a + ny + 2])) / 2
                if keep and keep(c.x, c.y):
                    continue
                if rot and 0 < j < ny - 1 and N(c.x * 0.15, c.y * 0.15, kk + 11) + 0.25 * N(c.x * 0.8, c.y * 0.8, kk) > rot:
                    if j % 3 == 0:
                        p, q = V(vs[a]), V(vs[a + ny + 1])
                        g.tube([p - V((0, 0, 0.12)), (p + q) / 2 - V((0, 0, 0.12 + 0.08 * rng.random())), q - V((0, 0, 0.12))], 0.07 * ft ** 2, (0.8, 0, 0), 4)
                    continue
                fs.append((a, a + ny + 1, a + ny + 2, a + 1))
        g.add(vs, fs, DECK)
        if rot or keep:
            m = 12
            low = [(x, y * hw(x) * 0.97, z(x, 0) - under) for x in (x0 + (x1 - x0) * i / m for i in range(m + 1)) for y in (-1, 1)]
            g.add(low, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m)], HOLE)
        return vs, nx, ny

    st = 1.0 / s["grid"]
    ins = lambda z: (lambda x: max(0.02, breadth(x, z(x, 0)) - 0.05))  # noqa: E731
    fz = lambda x, y: fdeck(x) + 0.12 * (1 - (y / 14.0) ** 2) + 0.05 * N(x * 0.3, y * 0.3, 1.0)  # noqa: E731
    wz = lambda x, y: cdeck(x) + 0.12 * (1 - (y / 14.0) ** 2) + 0.06 * N(x * 0.3, y * 0.3, 2.0)  # noqa: E731
    deck_grid(-0.05, FC, ins(fz), fz, 0.8 * st, 0.40, 21.0, under=0.8)
    deck_grid(FC, HOUSE, ins(wz), wz, 0.9 * st, 0.42, 27.0, under=0.8)

    # ---- walls with real window openings
    def wall(at, n, z0, z1, sill, head, pillar, tint, gone=0.0, bars=False, depth=0.28, dr=0.0):
        """n bays between at(0) and at(1) (x, y); z0, z1 are functions of (x, y); sill and head are shares of the height."""
        P = [V((*at(i / n), 0)) for i in range(n + 1)]
        for a, b in zip(P, P[1:]):
            d = (b - a).normalized()
            inn = V((-d.y, d.x, 0))
            if inn.dot(V((-75.0, 0, 0)) - (a + b) / 2) < 0:
                inn = -inn
            pt = lambda t, h, o=0.0: a.lerp(b, t) + inn * o + V((0, 0, (z0(*a.lerp(b, t).xy) * (1 - h) + z1(*a.lerp(b, t).xy) * h)))  # noqa: E731
            t0, t1 = pillar / 2, 1 - pillar / 2
            c = pt(0.5, sill)
            if gone and N(c.x * 0.16, c.y * 0.16, c.z * 0.5 + 40) > 0.62 - gone:              # a wall that has fallen away
                g.tube([pt(0, 0), pt(0, 0.6) + V((0, 0, 0.2)) - inn * 0.3, pt(0, 1)], 0.07 * ft, (0.8, 0, 0), 4)
                g.add([pt(0, 0, 0.6), pt(1, 0, 0.6), pt(1, 0.95, 0.6), pt(0, 0.95, 0.6)], [(0, 1, 2, 3)], HOLE)
                continue
            q = [pt(0, 0), pt(1, 0), pt(1, 1), pt(0, 1), pt(t0, sill), pt(t1, sill), pt(t1, head), pt(t0, head)]
            q += [pt(t0, sill, depth), pt(t1, sill, depth), pt(t1, head, depth), pt(t0, head, depth)]
            g.add(q, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11)], tint)
            g.add(q[8:], [(0, 1, 2, 3)], HOLE)
            if bars and rng.random() < 0.6:
                g.tube([pt(0.5, sill, 0.1), pt(0.5, head, 0.1)], 0.045 * ft, (0.7, 0, 0), 4)
            if rng.random() < 0.75 * (1 if dr == 0 else dr):
                drips.append((pt(rng.uniform(t0, t1), sill, -0.03), -inn, rng.uniform(0.03, 0.07), rng.uniform(0.3, 1.1)))
            for _ in range(2):
                drips.append((pt(rng.random(), 1.0, -0.05), -inn, rng.uniform(0.03, 0.08), rng.uniform(0.2, 0.7) + 0.9 * rng.random() ** 4))

    lz = lambda n: (lambda x, y: level(x, n, y))  # noqa: E731
    e0 = -L + 3.0
    shell = lambda x: breadth(x, cdeck(x) + 3.0)  # noqa: E731
    bay = s["bay"]
    BAND = (0.12, 0, 0.16)                                  # the light paint of the house, under the rust
    lerp = lambda a, b, t: a + (b - a) * t  # noqa: E731
    # the forecastle's after end and the tall front of the house
    b = shell(FC) - 0.1
    wall(lambda t: (FC, lerp(-b, b, t)), round(13 / bay), wz, fz, 0.22, 0.80, 0.62, BAND)
    b = shell(HOUSE) - 0.05
    wall(lambda t: (HOUSE, lerp(-b, b, t)), round(13 / bay), wz, lz(1), 0.40, 0.72, 0.70, BAND)
    wall(lambda t: (HOUSE, lerp(-b, b, t)), round(17 / bay), lz(1), lz(2), 0.30, 0.82, 0.42, BAND)
    ab = b - 0.9
    bow_out = lambda y: 0.9 * (1 - (y / 14.0) ** 2)  # noqa: E731     A deck's front is slightly rounded
    wall(lambda t: (AFRONT + bow_out(lerp(-ab, ab, t)), lerp(-ab, ab, t)), round(19 / bay), lz(2), lz(3), 0.32, 0.84, 0.34, BAND, 0.06)
    for sd in (-1, 1):
        side = lambda x0, x1, dy: (lambda t: (lerp(x0, x1, t), sd * (shell(lerp(x0, x1, t)) - dy)))  # noqa: E731, B023
        wall(side(HOUSE, e0, 0.02), round((HOUSE - e0) / 1.9 / bay), lz(1), lz(2), 0.34, 0.78, 0.44, BAND, 0.02)
        wall(side(HOUSE, AFRONT, 0.10), 2, lz(2), lambda x, y: level(x, 2, y) + 1.1, 0.4, 0.6, 0.9, BAND)
        wall(side(AFRONT, -96.0, 0.30), round(38.0 / 1.35 / bay), lz(2), lz(3), 0.36, 0.86, 0.24, BAND, 0.03)       # A deck's screen of windows
        wall(side(-96.0, e0, 0.30), round((-96.0 - e0) / 3.2 / bay), lz(2), lz(3), 0.36, 0.95, 0.10, BAND, 0.16, depth=1.6)     # the open promenade
        for n, dy in ((1, -0.06), (2, 0.0), (3, 0.10)):                                                              # moldings at the decks
            m = 50
            g.tube([(x, sd * (shell(x) - dy), level(x, n, sd * 13.0) + 0.02) for x in (lerp(HOUSE if n < 3 else AFRONT, -L + 2.0, i / m) for i in range(m + 1))], 0.11 * ft, (0.75, 0, 0), 5)
    deck_grid(HOUSE, AFRONT - 1.5, lambda x: shell(x) - 0.15, lz(2), 1.0 * st, 0, 33.0)

    def opening(x, y):                                      # the first funnel's round opening, the grand staircase, the second funnel
        f = FUNNEL
        return ((x - f[0]) / f[1]) ** 2 + (y / f[2]) ** 2 < 1 or (abs(x - STAIR[0]) < STAIR[1] and abs(y) < STAIR[2]) or ((x + 117.0) / 3.9) ** 2 + (y / 3.0) ** 2 < 1

    vs, nx, ny = deck_grid(AFRONT + 0.6, -L + 1.0, lambda x: shell(x) - 0.10, lz(3), 0.62 * st, 0.30, 9.0, opening, 1.6)
    rim = [vs[i * (ny + 1)] for i in range(nx, -1, -1)] + [vs[j] for j in range(1, ny + 1)] + [vs[i * (ny + 1) + ny] for i in range(1, nx + 1)]
    g.tube(rim, 0.13 * ft, (0.8, 0, 0), 5)
    for p in rim:
        for _ in range(2):
            drips.append((V(p) + V((rng.uniform(-0.5, 0.5), 0, -0.05)), O, rng.uniform(0.035, 0.08), rng.uniform(0.2, 1.3)))
    # the officers' quarters: a long low house with square windows, its roof falling in round the funnel's opening
    q0, q1, qw = -65.5, -90.0, 6.1
    zr = lambda x, y: level(x, 3, y) + 2.45 - 0.9 * max(0.0, N(x * 0.12, y * 0.2, 71.0)) - 0.8 * math.exp(-((x - q1) / 5.0) ** 2)  # noqa: E731
    for sd in (-1, 1):
        wall(lambda t: (lerp(q0, q1, t), sd * qw), round(12 / bay), lz(3), zr, 0.42, 0.80, 0.55, BAND, 0.10)        # noqa: B023
    wall(lambda t: (q0 + 0.7 * (1 - (2 * t - 1) ** 2), lerp(-qw, qw, t)), round(8 / bay), lz(3), zr, 0.42, 0.82, 0.40, BAND, 0.05)
    deck_grid(q0 + 0.5, q1, lambda x: qw + 0.2, zr, 0.62 * st, 0.22, 52.0, opening, 1.9)
    for x0, ax, ay, zf in ((FUNNEL[0], FUNNEL[1], FUNNEL[2], zr), (-117.0, 3.9, 3.0, lz(3)))[:1 if L < 125 else 2]:                       # the collar the funnel stood on
        m = 28
        ring = [V((x0 + ax * 1.06 * math.cos(2 * math.pi * i / m), ay * 1.06 * math.sin(2 * math.pi * i / m), 0)) for i in range(m)]
        ring = [p + V((0, 0, zf(p.x, p.y) + 0.05)) for p in ring]
        hi = [p + V((0, 0, 0.55 + 0.35 * N(p.x * 0.6, p.y * 0.6, 5.0))) for p in ring]
        g.add(ring + hi, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], (0.7, 0, 0))
        g.tube(hi, 0.08 * ft, (0.9, 0, 0), 5, closed=True)
    for sx, sy, hx, hy in ((STAIR[0] + STAIR[1], 0, 0.12, STAIR[2]), (STAIR[0] - STAIR[1], 0, 0.12, STAIR[2]), (STAIR[0], STAIR[2], STAIR[1], 0.12), (STAIR[0], -STAIR[2], STAIR[1], 0.12)):
        g.box((sx, sy, level(sx, 3, sy) + 0.2), (2 * hx * ft, 2 * hy * ft if hy < 1 else 2 * hy, 0.6), (0.7, 0, 0))
    # the bridge: only the telemotor's post on a low sill
    g.box((BRIDGE - 0.6, 0, level(BRIDGE, 3) + 0.12), (0.3 * ft, 9.0, 0.3), (0.5, 0, 0.2))
    g.turn((BRIDGE - 1.6, 0, level(BRIDGE - 1.6, 3)), [(0.36 * ft, 0), (0.30 * ft, 0.15), (0.15 * ft, 0.3), (0.14 * ft, 0.85), (0.24 * ft, 0.95), (0.24 * ft, 1.25), (0.10 * ft, 1.32)], (0.35, 0, 0), 12)

    # ---- the lifeboats' curved davits along the boat deck
    for sd in (-1, 1):
        for i, x in enumerate((-66.5, -73.0, -75.0, -81.5, -83.5, -90.0, -92.0, -98.5)):
            if x < -s["sag"] + 4 or rng.random() < 0.16:
                continue
            y = sd * (shell(x) - 0.75)
            z = level(x, 3, y)
            lean = rng.choice([0.0, 0.05, 0.12, 0.3])
            d = V((-0.25 * lean, sd * (0.16 + lean), 1)).normalized()
            out = V((0, sd, 0))
            pts = [V((x, y, z + 0.5)) + d * (2.4 * math.sin(q * 1.4)) + out * (0.95 * (1 - math.cos(q * 1.5))) for q in [h / 9 for h in range(10)]]
            g.tube(pts, 0.20 * ft, (0.75, 0, 0), 7, 0.11 * ft)
            g.box((x, y - sd * 0.4, z + 0.32), (0.55 * ft, 2.0, 0.62), (0.55, 0, 0), taper=0.8)
            g.turn((x, y - sd * 0.1, z + 0.6), [(0.42 * ft, -0.09), (0.42 * ft, 0.09)], (0.7, 0, 0), 12, (1, 0, 0))
            for _ in range(5):
                drips.append((rng.choice(pts[2:]), O, rng.uniform(0.03, 0.06), rng.uniform(0.2, 0.8)))

    # ---- portholes, in pairs, following the sheer; under many of them a rusticle
    ports = []

    def port(x, z, sd, r):
        p, n = side_at(x, z, sd, s["lap"] + 0.015)
        g.turn(p - n * 0.05, [(r * 1.32, 0), (r * 1.28, 0.085), (r, 0.09), (r * 0.98, 0.0)], (0.75, 0, 0), s["port_n"], n)
        g.turn(p - n * 0.05, [(r, 0.055), (r * 0.98, 0.06)], HOLE, s["port_n"], n)
        ports.append((x, z, sd))
        if rng.random() < 0.6:
            q, n = side_at(x + rng.uniform(-0.15, 0.15), z - r * 1.2, sd, s["lap"])
            drips.append((q, n, rng.uniform(0.03, 0.07), rng.uniform(0.4, 1.9)))

    for sd in (-1, 1):
        for dz, x0, gap, pair in ((1.45, -15.0, 3.1, 0), (-1.25, -13.5, 3.4, 1.15), (-3.95, -15.5, 3.4, 1.15), (-6.6, -19.0, 4.4, 0)):
            x, i = x0, 0
            gap, pair = gap * bay, pair * bay
            while x > -L + 8:
                if (i * 7 + int(abs(dz) * 3)) % 11 not in (4, 9) and not (dz > 0 and x < FC + 1.5 and x > HOUSE + 0.6):
                    for q in ((x, x - pair) if pair else (x,)):
                        port(q, cdeck(q) + dz, sd, s["port_r"])
                x -= gap * rng.uniform(0.97, 1.03)
                i += 1
        p, n = side_at(-62.5, cdeck(-62.5) - 4.0, sd, s["lap"] + 0.02)                                                # a gangway door, standing open
        al = n.cross(V((0, 0, 1))).normalized()
        g.box(p, (1.5, 0.08, 2.1), HOLE, (al, n, (0, 0, 1)))
        for e in (-1, 1):
            g.box(p + al * e * 0.82, (0.14 * ft, 0.16, 2.3), (0.8, 0, 0), (al, n, (0, 0, 1)))
        for a, b in ((-0.1, FC - 2.2), (FC - 2.2, HOUSE + 0.1)):                                                      # molding along the sheer
            m = 40
            g.tube([side_at(x, top(x) - 0.05, sd, s["lap"] + 0.02)[0] for x in (lerp(a, b, i / m) for i in range(m + 1))], 0.085 * ft, (0.8, 0, 0), 6)
        m = 60                                                                                                       # the half-round where the light paint began
        g.tube([side_at(x, cdeck(x) + 0.02, sd, s["lap"] + 0.02)[0] for x in (lerp(-0.1, HOUSE, i / m) for i in range(m + 1))], 0.05 * ft, (0.6, 0, 0), 5)

    # ---- the anchors, stowed in their hawse pipes: small against the hull
    for sd in (-1, 1):
        p, n = side_at(ANCHOR, cdeck(ANCHOR) - 1.0, sd, s["lap"])
        al = n.cross(V((0, 0, 1))).normalized()
        upv = al.cross(n).normalized()
        upv = -upv if upv.z < 0 else upv
        q = 0.9 * ft
        for r0, r1, h0, h1, tn in ((0.98, 0.66, 0.02, 0.20, (0.7, 0, 0)), (0.68, 0.60, 0.10, 0.11, HOLE)):            # an oval bolster round a dark pipe
            m = 22
            e = lambda r, h: [p + (al * math.cos(2 * math.pi * i / m) + upv * 1.25 * math.sin(2 * math.pi * i / m)) * r * q + n * h for i in range(m)]  # noqa: E731, B023
            a = e(r0, h0 - 0.1) + e(r0 * 0.95, h1) + e(r1, h1 * 0.9)
            g.add(a, [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(2) for i in range(m)] + [tuple(range(2 * m, 3 * m))], tn)
        c = p + n * 0.42 - upv * 1.95 * q                                                                             # the crown
        g.tube([p + upv * 0.35 - n * 0.1, p + n * 0.30 - upv * 0.4 * q, c], 0.21 * q, (0.75, 0, 0), 8)
        g.turn(c - al * 1.20 * q, [(0.10 * q, 0), (0.24 * q, 0.05 * q), (0.30 * q, 0.9 * q), (0.34 * q, 1.2 * q), (0.30 * q, 1.5 * q), (0.24 * q, 2.35 * q), (0.10 * q, 2.4 * q)], (0.75, 0, 0), 12, al)
        g.box(c - upv * 0.24 * q, (1.0 * q, 0.62 * q, 0.34 * q), (0.7, 0, 0), (al, n, upv))
        for e in (-1, 1):                                                                                             # the two flukes, points up either side of the shank
            tip = (upv + al * e * 0.13 + n * 0.02).normalized()
            wd = tip.cross(n).normalized()
            ro = c + al * e * 0.88 * q
            a = [ro + wd * a * q + tip * b * q + n * h * q for h in (-0.13, 0.13) for a, b in ((-0.27, -0.05), (0.27, -0.05), (0.36, 0.75), (0.04, 2.15), (-0.32, 0.75))]
            a[5:] = [v + n * 0.08 * q if i in (0, 1) else v for i, v in enumerate(a[5:])]
            g.add(a, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(m, (m + 1) % 5, (m + 1) % 5 + 5, m + 5) for m in range(5)], (0.75, 0, 0))
        for i in range(26):
            u = rng.uniform(-1.2, 1.2)
            drips.append((c + al * u * q - upv * 0.25 * q - n * rng.uniform(0, 0.2), n, rng.uniform(0.04, 0.09), rng.uniform(0.4, 1.6) + 1.4 * rng.random() ** 3))

    # ---- the forecastle: chains, windlass drums, capstans, bollards, breakwater, hatch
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
            ring = [c + t * (math.cos(an) * a * 0.55 + math.copysign(0.45 * a if abs(math.cos(an)) > 0.01 else 0, math.cos(an))) + u * math.sin(an) * a * 0.62 for an in (2 * math.pi * h / 10 for h in range(10))]
            g.tube(ring, r, (rng.uniform(0.6, 1.0), 0, 0), 5, closed=True)
            i += 1

    lk = s["link"]
    F = lambda x, y=0.0: fz(x, y)  # noqa: E731
    cap = lambda q: [(1.25 * q, 0), (1.25 * q, 0.22 * q), (0.80 * q, 0.36 * q), (0.62 * q, 0.85 * q), (0.66 * q, 1.25 * q), (0.98 * q, 1.45 * q), (1.02 * q, 1.72 * q), (0.80 * q, 1.90 * q), (0.25 * q, 1.98 * q)]  # noqa: E731
    for sd in (-1, 1):
        hx, hy = -13.0, 2.5
        g.turn((hx, sd * hy, F(hx)), [(0.85 * ft, 0), (0.85 * ft, 0.26), (0.55 * ft, 0.32)], (0.6, 0, 0), 16)                    # deck end of the pipe
        g.turn((hx, sd * hy, F(hx) + 0.315), [(0.55 * ft, 0), (0.53 * ft, 0.01)], HOLE, 16)
        chain([(hx, sd * hy, F(hx) + 0.4), (hx - 1.0, sd * hy, F(hx) + 0.36)] + [(x, sd * (hy + 0.12 * math.sin(x * 1.1 + sd)), F(x) + 0.26) for x in (-15, -16, -17, -18, -19, -20)] + [(-21.4, sd * hy, F(-21) + 0.6)], 0.42 * lk, 0.09 * lk)
        for cx, cy, q in ((-22.4, hy, 1.0), (-18.0, 6.3, 0.62), (-26.2, 4.6, 0.72)):
            g.turn((cx, sd * cy, F(cx)), [(a * ft, b * ft) for a, b in cap(q)], (0.45, 0, 0), 18)
            for h in range(8):                                                                                                   # whelps
                an = 2 * math.pi * h / 8
                d = V((math.cos(an), math.sin(an), 0))
                g.box(V((cx, sd * cy, F(cx) + 0.88 * q * ft)) + d * 0.72 * q * ft, (0.22 * q * ft, 0.14 * q * ft, 1.05 * q * ft), (0.6, 0, 0), (d, V((0, 0, 1)).cross(d), (0, 0, 1)))
        for bx in (-7.5, -15.5, -24.0, -33.5, -45.0):                                                                            # bollards
            z = (F(bx) if bx > FC else wz(bx, 9)) + 0.02
            by = breadth(bx, z) - 1.05 * ft
            if by < 0.8:
                continue
            d = V((1, -sd * (breadth(bx - 0.6, z) - breadth(bx + 0.6, z)) / 1.2, 0)).normalized()
            g.box(V((bx, sd * by, z + 0.06)), (2.0 * ft, 0.75 * ft, 0.14), (0.5, 0, 0), (d, V((0, 0, 1)).cross(d), (0, 0, 1)))
            for e in (-1, 1):
                g.turn(V((bx, sd * by, z)) + d * e * 0.55 * ft, [(0.24 * ft, 0), (0.23 * ft, 0.75 * ft), (0.31 * ft, 0.80 * ft), (0.29 * ft, 0.92 * ft)], (0.5, 0, 0), 10)
        # the breakwater, a V across the deck with its point forward
        a, b = V((-31.0, sd * 10.6, F(-31.0) + 0.55)), V((-27.4, 0, F(-27.4) + 0.65))
        d = (b - a).normalized()
        g.box((a + b) / 2, ((b - a).length, 0.12 * ft, 1.25), (0.4, 0, 0.1), (d, V((0, 0, 1)).cross(d).normalized(), (0, 0, 1)))
        for h in range(7):
            g.box(a.lerp(b, (h + 0.5) / 7) + V((-0.4, 0, -0.2)), (0.8, 0.09 * ft, 0.75), (0.6, 0, 0))
        for vx, vy in ((-35.6, 5.8), (-24.8, 8.6)):                                                                              # ventilator stumps
            g.turn((vx, sd * vy, F(vx)), [(0.50 * ft, 0), (0.45 * ft, 1.2 * ft), (0.56 * ft, 1.25 * ft), (0.45 * ft, 1.26 * ft), (0.42 * ft, 0.9 * ft)], (0.5, 0, 0), 12)
    # the spare anchor's well at the tip and its small crane
    g.box((-4.6, 0, F(-4.6) + 0.03), (3.0, 1.4, 0.10), HOLE)
    g.box((-4.5, 0, F(-4.5) + 0.20), (2.6, 0.26 * ft, 0.26 * ft), (0.8, 0, 0))
    g.box((-3.3, 0, F(-3.3) + 0.24), (0.40 * ft, 1.5 * ft, 0.36 * ft), (0.8, 0, 0))
    cz = F(-8.4)
    g.turn((-8.4, 0, cz), [(0.60 * ft, 0), (0.56 * ft, 0.3), (0.30 * ft, 0.5), (0.26 * ft, 1.7), (0.34 * ft, 1.8), (0.28 * ft, 2.0)], (0.5, 0, 0), 14)
    jib = [V((-8.5, 0, cz + 1.0)), V((-6.8, 0, cz + 1.22)), V((-5.1, 0, cz + 1.40)), V((-3.4, 0, cz + 1.46))]
    for sd in (-1, 1):
        g.tube([p + V((0, sd * 0.22 * ft * (1 - 0.22 * i), 0)) for i, p in enumerate(jib)], 0.085 * ft, (0.7, 0, 0), 6)
    for i in range(6):
        p = jib[0].lerp(jib[3], (i + 0.5) / 6)
        g.box(p, (0.08 * ft, 0.42 * ft, 0.08 * ft), (0.7, 0, 0))

    def hatch(x, z, ln, wd, h):
        for e in (-1, 1):
            g.box((x + e * ln / 2, 0, z + h / 2), (0.18 * ft, wd + 0.18 * ft, h), (0.55, 0, 0))
            g.box((x, e * wd / 2, z + h / 2), (ln, 0.18 * ft, h), (0.55, 0, 0))
        g.box((x, 0, z + h * 0.35 + 0.1), (ln - 0.1, wd - 0.1, 0.05), HOLE)
        for e in (-0.25, 0.1):
            g.box((x + e * ln, 0, z + h - 0.2), (0.2 * ft, wd, 0.2 * ft), (0.7, 0, 0))

    hatch(-32.8, F(-32.8), 4.2, 4.6, 0.9)
    hatch(-43.6, wz(-43.6, 0), 5.6, 5.2, 1.0)
    hatch(-51.2, wz(-51.2, 0), 3.4, 4.6, 1.0)
    for sd, cx, to in ((-1, -48.0, 1), (1, -48.4, 1)):                                                                         # the cargo cranes
        y, z = sd * 8.6, wz(cx, 8)
        g.turn((cx, y, z), [(0.80 * ft, 0), (0.72 * ft, 1.6), (0.95 * ft, 1.7), (0.95 * ft, 2.7), (0.45 * ft, 3.1)], (0.5, 0, 0), 14)
        a, b = V((cx + to * 0.3, y, z + 2.2)), V((cx + to * 8.0, y - sd * 1.6, z + (3.8 if sd > 0 else 1.5)))
        for e in (-1, 1):
            g.tube([a + V((0, e * 0.42 * ft, 0)), b + V((0, e * 0.14 * ft, 0))], 0.10 * ft, (0.7, 0, 0), 5)
        for i in range(8):
            g.box(a.lerp(b, (i + 0.5) / 8), (0.09 * ft, 0.7 * ft * (1 - 0.08 * i), 0.09 * ft), (0.7, 0, 0))

    # ---- railings
    def rail(pts, gone=0.0, bend=0.12, keep=0.0, dens=3):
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
            lean = bend * 2.4 * N(p.x * 0.21, p.y * 0.3, 7.7) * (0.3 if p.x > -keep else 1.0)
            posts.append((p, p + V((0, 0, s["rail_h"] * (1 - abs(lean) * 0.35))) + o * lean * s["rail_h"] * 1.6))
        hole = lambda p: p.x < -keep and N(p.x * 0.13, p.y * 0.17, 2.2) > 0.55 - gone  # noqa: E731
        for i, (a, b) in enumerate(posts):
            if not hole(a):
                g.tube([a, b], 0.040 * wr, (0.7, 0, 0), 5)
            if i and not hole(a) and not hole(posts[i - 1][0]):
                c, d = posts[i - 1]
                for h in range(s["rails"]):
                    u = 1.0 - h * (0.34 if s["rails"] == 3 else 0.48)
                    p, q = c.lerp(d, u), a.lerp(b, u)
                    m = (p + q) / 2 - V((0, 0, 0.10 * rng.random() * (1 if a.x < -keep else 0.3)))
                    g.tube([p, m, q], (0.044 if h == 0 else 0.030) * wr, (0.75, 0, 0), 5)
                    if s["drips"] > 0.5:
                        thick = 0.55 + N(a.x * 0.3, a.y * 0.3, 60.0)
                        for _ in range(round((dens + 3 * (h == 0)) * max(0.3, 1.5 * thick))):
                            drips.append((p.lerp(q, rng.random()) - V((0, 0, 0.02)), O, rng.uniform(0.020, 0.045), rng.uniform(0.08, 0.34) + 0.45 * rng.random() ** 5))

    def edge(a, b, sd, step=0.7, inset=0.10):
        n = max(2, int(abs(b - a) / step))
        return [(x + rake(x, top(x)), sd * max(0.0, breadth(x, top(x)) - inset), top(x) - 0.02) for x in (a + (b - a) * i / n for i in range(n + 1))]

    rail(edge(FC + 0.3, -0.05, -1) + edge(-0.05, FC + 0.3, 1)[1:], 0.12, 0.16, 27.0)                      # one run, right round the prow
    b = shell(FC) - 0.5
    rail([(FC + 0.2, -b, F(FC)), (FC + 0.2, b, F(FC))], 0.25, 0.25)
    rail([(HOUSE - 0.2, -b, level(HOUSE, 2, -b)), (HOUSE - 0.2, 0, level(HOUSE, 2)), (HOUSE - 0.2, b, level(HOUSE, 2, b))], 0.20, 0.3)
    rail([(AFRONT + 0.4, -b, level(AFRONT, 3, -b)), (AFRONT + 0.4, 0, level(AFRONT, 3)), (AFRONT + 0.4, b, level(AFRONT, 3, b))], 0.38, 0.4)
    for sd in (-1, 1):
        pts = [(x, sd * (shell(x) - 0.3), level(x, 3, sd * (shell(x) - 0.3))) for x in (lerp(-59.0, -L + 12, i / 40) for i in range(41))]
        rail(pts, 0.42, 0.5)

    # ---- the foremast, fallen back across the well deck: its top lies on the front of the bridge
    base, rest = V((FC - 1.0, 0.5, wz(FC - 1, 0) + 0.9)), V((AFRONT + 0.3, 3.6, level(AFRONT, 3, 3.6) + 0.75))
    d = rest - base
    mast = [base + d * (i / 10) - V((0, 0, 0.30 * math.sin(math.pi * i / 10))) for i in range(11)]
    mast += [rest + d * (0.045 * i) - V((0, 0, 0.035 * i * i)) for i in range(1, 5)]
    g.tube(mast, 0.52 * ft ** 0.7, (0.75, 0, 0), 16, 0.27 * ft ** 0.7)
    d = d.normalized()
    up = (V((0, 0, 1)) - d * d.z).normalized()
    c = mast[6] + up * 0.41 * ft ** 0.7
    g.turn(c - up * 0.04, [(0.42 * ft, 0), (0.42 * ft, 0.07), (0.32 * ft, 0.08)], (0.9, 0, 0), 14, up)                          # the crow's nest's opening ...
    g.turn(c - up * 0.04, [(0.32 * ft, 0.082), (0.30 * ft, 0.085)], HOLE, 14, up)
    m = 12                                                                                                                     # ... and what is left of the nest round it
    w = d.cross(up)
    arc = [mast[6] - d * 0.9 + (w * math.cos(a) + up * math.sin(a)) * 1.05 * ft for a in (-0.4 + 3.6 * i / m for i in range(m + 1))]
    hi = [p + d * (1.1 + 0.35 * N(i * 0.7, 3.0, 1.0)) for i, p in enumerate(arc)]
    g.add(arc + hi, [(i, i + 1, m + i + 2, m + i + 1) for i in range(m)], (0.85, 0, 0))
    g.tube(arc, 0.07 * ft, (0.9, 0, 0), 5)
    g.box(mast[8] + up * 0.55, (0.5 * ft, 0.3 * ft, 0.5 * ft), (0.8, 0, 0), (d, w, up))                                         # the mast light's bracket
    for i in (2, 4, 9):
        g.turn(mast[i], [(0.58 * ft ** 0.7, 0), (0.58 * ft ** 0.7, 0.3)], (0.8, 0, 0), 14, d)
    g.turn((FC + 1.6, 0, F(FC)), [(0.80 * ft, 0), (0.76 * ft, 0.30), (0.56 * ft, 0.35), (0.50 * ft, 0.7), (0.38 * ft, 0.5)], (0.8, 0, 0), 14)      # its step
    for i, ex, sd in ((3, -42.0, -1), (4, -46.0, 1), (6, -49.0, -1), (7, -53.0, 1)):                                           # slack shrouds
        a, b = mast[i], V((ex, sd * (breadth(ex, top(ex)) - 0.2), top(ex)))
        g.tube([a.lerp(b, t) - V((0, 0, 4.0 * t * (1 - t))) for t in [h / 10 for h in range(11)]], 0.035 * wr, (0.9, 0, 0), 4)
    for p, q in zip(mast, mast[1:]):
        for _ in range(16):
            drips.append((p.lerp(q, rng.random()) - V((0, rng.uniform(-0.25, 0.25), 0.36)), O, rng.uniform(0.03, 0.08), rng.uniform(0.2, 1.3)))

    # ---- rusticles: curtains along the sheer, tufts on the plate laps, runs on the stem
    def curtain(x, z, sd, k, k2):
        thick = 0.42 + 1.1 * N(x * 0.17, sd * 4.0, k) + 0.35 * N(x * 0.9, sd * 2.0, k)
        if rng.random() < thick * 1.3:
            p, n = side_at(x, z, sd, s["lap"] + 0.04)
            drips.append((p, n, rng.uniform(0.018, 0.058), (rng.uniform(0.15, 0.7) + 2.6 * rng.random() ** 3 * max(0.1, thick)) * k2))

    for sd in (-1, 1):
        for _ in range(4600):
            x = HOUSE * rng.random() ** 1.1
            curtain(x, top(x) - 0.10, sd, 1.0, 1.0)
        for _ in range(900):
            x = HOUSE - (L + HOUSE - 6) * rng.random()
            curtain(x, level(x, 1) - 0.05, sd, 9.0, 0.8)
        for _ in range(900):
            x = -0.5 + (HOUSE + 0.5) * rng.random()
            curtain(x, cdeck(x) - 0.04, sd, 5.0, 0.55)
        for _ in range(1500):
            x = -0.8 - (L - 10) * rng.random()
            j = rng.randint(3, 9)
            if N(x * 0.16, j * 0.7, sd * 2.0 + 0.5) < 0.05:
                continue
            z = z_of(x, j)
            if any(q[2] == sd and abs(q[0] - x) < 0.5 and -0.4 < z - q[1] < 1.4 for q in ports):
                continue
            p, n = side_at(x, z, sd, s["lap"] * 0.8)
            drips.append((p, n, rng.uniform(0.025, 0.06), rng.uniform(0.2, 1.2)))
    for i in range(46):
        z = 5 + (top(0) - 5) * rng.random() ** 0.7
        drips.append((V((rake(0, z) + 0.14, rng.uniform(-0.18, 0.18), z)), V((1, 0, 0)), rng.uniform(0.03, 0.08), rng.uniform(0.4, 1.9)))
    for p, o, r, ln in drips:
        if s["drips"] >= 1 or rng.random() < s["drips"]:
            g.drip(p, o, r * s["drip"], ln * (1 + 0.25 * (s["drip"] - 1)), rng)

    # ---- the silt it lies in: a great pushed-up mound at the stem, soft drifts along the sides
    W, h0, h1 = s["mound"]
    ring = []
    m = 70
    line = [-L * (0.95 if lift else 0.99) * (1 - i / m) ** 1.25 - 0.02 for i in range(m + 1)]
    for sd, seq in ((-1, line), (1, line[::-1])):
        part = []
        for x in seq:
            xc = min(x, -1.2)                               # (the curve is clamped right at the stem; a turn back there would fold the mound)
            b0, b1 = breadth(xc - 1.0, 2.0), breadth(xc + 1.0, 2.0)
            n = V(((b0 - b1) / 2, sd, 0)).normalized()
            part.append((V((x + rake(x, 2.0), sd * max(0.0, breadth(x, 1.0) - 0.8), 0)), n))
        if sd < 0:
            ring += part
        else:
            a0, a1 = math.atan2(ring[-1][1].y, ring[-1][1].x), math.atan2(part[0][1].y, part[0][1].x)
            ring += [(V((rake(0, 2.0), 0, 0)), V((math.cos(a0 + (a1 - a0) * i / 16), math.sin(a0 + (a1 - a0) * i / 16), 0))) for i in range(1, 16)] + part
    nd_ = 30
    vs, fs = [], []
    for p, n in ring:
        near = math.exp(-(p.x / 24.0) ** 2)
        far = max(0.12, min(1.0, (p.x + L * (0.97 if lift else 1.05)) / 22.0))
        for j in range(nd_ + 1):
            u = j / nd_
            q = p + n * (W * (1 + 0.45 * near) * far * u)
            hgt = (h1 + (h0 - h1) * near) * far * (1 + (0.10 + 0.28 * min(1.0, 2.5 * u)) * mnoise.noise(q * 0.11) + 0.10 * mnoise.noise(q * 0.5))
            z = hgt * (0.5 + 0.5 * math.cos(math.pi * min(1.0, u))) ** 1.3 - (2.2 if not lift else 2.6) * u ** 2 - 0.02
            vs.append((q.x, q.y, z))
    for i in range(len(ring) - 1):
        for j in range(nd_):
            a = i * (nd_ + 1) + j
            fs.append((a, a + 1, a + nd_ + 2, a + nd_ + 1))
    g.add(vs, fs, SILT)
    g.t[-len(fs):] = [(max(0.0, (j + 0.5) / nd_ - 0.20) / 0.46, 0, 1) for _ in range(len(ring) - 1) for j in range(nd_)]
    parts = g.finish(f"{name}_parts", col, mat, parent, 40)
    return skin, parts, mat
