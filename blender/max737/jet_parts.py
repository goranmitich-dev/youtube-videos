"""737 MAX (video 18, photoreal remake): parts of the airliner (see jet.py for the object and its API).

Meters. Inside this file a station is d = meters behind the nose tip (x = -d); +y is the plane's left; z = 0 is the
ground the tires stand on. Windows, doors, seams and paint are drawn by the skin's own material from object
coordinates, so they follow the skin exactly and can never float off it. Wings, tail and flaps carry a point attribute
"foil" = (chord fraction from the leading edge, span position, 1 on the lower side), which their paint reads.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("lib", "newglenn", "titan", "solarstorm", "gpsdown"):
    _d = os.path.abspath(os.path.join(HERE, "..", _p))
    if _d not in sys.path:
        sys.path.append(_d)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import yard_parts as Y  # noqa: E402
import airfield_parts as A  # noqa: E402

gray, rgba = e2f.gray, e2f.rgba
curve = A.curve
TAU = 2 * math.pi


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def mat_once(name, make):
    """One copy of a material per file, however many aircraft are built."""
    return bpy.data.materials.get(name) or make(name)


# ------------------------------------------------------------------ the variants
# body: d, top, bottom, half width, height of the widest line
NOSE = [(0.00, 2.68, 2.68, 0.00, 2.68), (0.06, 2.82, 2.53, 0.155, 2.68), (0.25, 2.97, 2.36, 0.35, 2.68), (0.50, 3.125, 2.19, 0.57, 2.70),
        (1.00, 3.395, 1.93, 0.91, 2.78), (1.50, 3.665, 1.72, 1.17, 2.88), (1.78, 3.855, 1.635, 1.285, 2.935), (2.10, 4.13, 1.555, 1.41, 2.99),
        (2.65, 4.52, 1.445, 1.565, 3.07), (3.20, 4.80, 1.37, 1.68, 3.15), (4.00, 5.05, 1.30, 1.79, 3.25), (5.00, 5.20, 1.26, 1.86, 3.33), (6.20, 5.25, 1.25, 1.88, 3.37)]
NOSE_R = [(0.00, 2.95, 2.95, 0.00, 2.95), (0.06, 3.19, 2.70, 0.27, 2.95), (0.25, 3.42, 2.43, 0.56, 2.96), (0.50, 3.62, 2.21, 0.82, 2.98),
          (1.00, 3.93, 1.91, 1.20, 3.02), (1.50, 4.22, 1.68, 1.47, 3.07), (1.78, 4.40, 1.59, 1.58, 3.10), (2.10, 4.60, 1.50, 1.68, 3.14),
          (2.65, 4.85, 1.39, 1.79, 3.20), (3.20, 5.02, 1.31, 1.87, 3.25), (4.00, 5.17, 1.24, 1.94, 3.28), (5.00, 5.24, 1.21, 1.97, 3.30), (6.20, 5.26, 1.20, 1.975, 3.30)]
TAIL = [(25.0, 5.25, 1.25, 1.88, 3.37), (27.0, 5.25, 1.38, 1.87, 3.40), (29.0, 5.24, 1.76, 1.80, 3.52), (31.5, 5.20, 2.42, 1.58, 3.80),
        (34.0, 5.11, 3.12, 1.20, 4.10), (36.0, 4.98, 3.68, 0.82, 4.33), (37.6, 4.84, 4.08, 0.50, 4.46), (38.6, 4.74, 4.34, 0.27, 4.54), (39.05, 4.68, 4.48, 0.12, 4.58), (39.22, 4.62, 4.56, 0.03, 4.59)]
TAIL_R = [(d, t + 0.01, b if i > 1 else b - 0.05, w * 1.05, c - 0.05 if i < 2 else c) for i, (d, t, b, w, c) in enumerate(TAIL)]

WING = [(13.20, 1.0, 1.80, 7.95, 0.135), (13.75, 1.9, 1.88, 7.30, 0.13), (15.05, 3.5, 2.05, 6.05, 0.125), (16.15, 4.95, 2.20, 5.00, 0.12), (16.55, 5.7, 2.28, 4.68, 0.118),
        (18.45, 9.3, 2.68, 3.72, 0.112), (20.40, 13.0, 3.10, 2.74, 0.105), (22.05, 16.15, 3.47, 1.91, 0.10)]
WING_C = [(13.30, 1.0, 1.80, 7.60, 0.135), (13.85, 1.9, 1.88, 6.95, 0.13), (15.20, 3.8, 2.08, 5.55, 0.125), (16.15, 5.2, 2.23, 4.55, 0.12), (17.75, 8.4, 2.58, 3.35, 0.112), (19.30, 11.4, 2.91, 2.30, 0.105), (20.60, 13.9, 3.18, 1.52, 0.10)]
TIP = {"MAX": [[(22.48, 16.75, 3.57, 1.68, 0.095), (22.80, 17.05, 3.72, 1.50, 0.09), (23.10, 17.25, 3.98, 1.34, 0.085), (23.50, 17.39, 4.42, 1.15, 0.08), (24.75, 17.72, 5.95, 0.46, 0.07)],
               [(22.55, 16.75, 3.555, 1.50, 0.05), (23.02, 17.15, 3.28, 1.14, 0.075), (23.35, 17.38, 3.00, 0.92, 0.075), (24.05, 17.84, 2.42, 0.42, 0.07)]],
       "NG": [[(22.48, 16.75, 3.57, 1.68, 0.095), (22.85, 17.10, 3.74, 1.49, 0.09), (23.20, 17.38, 4.08, 1.31, 0.085), (23.60, 17.53, 4.60, 1.11, 0.08), (24.90, 17.88, 6.15, 0.50, 0.07)]],
       "CLASSIC": [[(20.72, 14.1, 3.20, 1.38, 0.09), (20.95, 14.2, 3.21, 0.95, 0.06)]],
       "RIVAL": [[(22.30, 16.6, 3.52, 1.74, 0.095), (22.60, 16.95, 3.60, 1.50, 0.08)], [(22.80, 16.93, 3.55, 1.25, 0.05), (23.40, 16.99, 4.30, 0.50, 0.05)], [(22.80, 16.93, 3.65, 1.25, 0.05), (23.45, 16.97, 3.00, 0.42, 0.05)]]}
STAB = [(33.40, 0.35, 4.37, 4.40, 0.10), (34.05, 1.5, 4.50, 3.75, 0.095), (35.72, 4.3, 4.83, 2.60, 0.09), (37.40, 6.95, 5.14, 1.52, 0.085), (37.68, 7.17, 5.165, 1.15, 0.05)]
FIN = dict(z0=4.7, z1=12.3, le=(30.98, 37.12), te=(37.91, 38.98), ridge=[(4.7, 24.5), (5.0, 26.0), (5.25, 27.3), (5.45, 28.7), (5.75, 30.2), (6.15, 31.5), (6.6, 32.52)])

V = {
    "MAX": dict(nose=NOSE, tail=TAIL, s1=0.0, s2=0.0, wing=WING, lift=0.0, fin=1.0, stab=1.0, flap=((1.95, 5.05), (5.75, 11.6)), exits=(17.0, 18.0),
                eng=dict(y=4.83, lip=10.95, z=1.555, R=1.195, fan=0.88, L=3.85, flat=0.065, chev=True)),
    "NG": dict(nose=NOSE, tail=TAIL, s1=0.0, s2=0.0, wing=WING, lift=0.0, fin=1.0, stab=1.0, flap=((1.95, 5.05), (5.75, 11.6)), exits=(17.0, 18.0),
               eng=dict(y=4.83, lip=12.75, z=1.325, R=1.05, fan=0.775, L=3.45, flat=0.155, chev=False)),
    "CLASSIC": dict(nose=NOSE, tail=TAIL, s1=-4.4, s2=-9.3, wing=WING_C, lift=0.0, fin=0.86, stab=0.80, flap=((1.95, 4.2), (5.5, 9.8)), exits=(13.4,),
                    eng=dict(y=4.83, lip=14.15, z=1.40, R=0.555, fan=0.43, L=6.3, flat=0.0, chev=False, cigar=True)),
    "RIVAL": dict(nose=NOSE_R, tail=TAIL_R, s1=-0.9, s2=-1.7, wing=WING, lift=0.62, fin=0.93, stab=0.92, flap=((1.95, 5.05), (5.75, 11.6)), exits=(16.1, 17.1),
                  eng=dict(y=4.83, lip=11.9, z=1.43, R=1.08, fan=0.82, L=4.3, flat=0.0, chev=False)),
}


def body_table(variant="MAX"):
    v = V[variant]
    return np.array(v["nose"] + [(a[0] + v["s2"],) + tuple(a[1:]) for a in v["tail"]]).T


def section(d, variant="MAX"):
    """(top, bottom, half width, widest line) of the body at station(s) d."""
    T = body_table(variant)
    s, q = np.sqrt(T[0]), np.sqrt(d)
    return [curve(s, c, q) for c in T[1:5]]


def skin_point(d, ang, variant="MAX"):
    """A point on the skin: ang = 0 at the crown, pi/2 on the left side, pi at the keel. Plane coordinates (x = -d)."""
    t, b, w, c = [float(v[0]) for v in section(np.array([float(d)]), variant)]
    ca = math.cos(ang)
    return Vector((-d, w * math.sin(ang), c + ((t - c) if ca > 0 else (c - b)) * ca))


def skin_frame(d, ang, variant="MAX", e=0.01):
    """(point, outward normal) of the skin."""
    p = skin_point(d, ang, variant)
    a = skin_point(d + e, ang, variant) - skin_point(d - e, ang, variant)
    b = skin_point(d, ang + e, variant) - skin_point(d, ang - e, variant)
    n = a.cross(b).normalized()
    out = Vector((0, math.sin(ang), math.cos(ang)))
    return p, n if n.dot(out) > 0 else -n


def fuselage(g, n=128, mat=0, variant="MAX", fine=1.0, fairing=True):
    """The body skin (and the wing-to-body fairing) into Geo g."""
    v = V[variant]
    end = v["tail"][-1][0] + v["s2"]
    t0 = 25.0 + v["s2"]
    k = lambda m: max(6, int(m * fine))
    d = np.concatenate([np.linspace(0.02, math.sqrt(7), k(80)) ** 2, np.linspace(7.5, t0, k(22)), np.linspace(t0 + 0.5, end - 0.7, k(44)), np.linspace(end - 0.6, end - 0.01, k(8))])
    t, b, w, c = section(d, variant)
    a = np.linspace(0, TAU, n, endpoint=False)
    A.tube_rings(g, [[(-dd, float(w[i] * math.sin(q)), float(c[i] + ((t[i] - c[i]) if math.cos(q) > 0 else (c[i] - b[i])) * math.cos(q))) for q in a] for i, dd in enumerate(d)], mat)
    if fairing:
        rings, s1 = [], v["s1"]
        for q in np.linspace(0, 1, k(44)):
            e = max(0.0, math.sin(math.pi * q ** 0.85)) ** 0.85 * (0.50 + 0.50 * ease(q / 0.30))
            rings.append([(-(11.8 + s1 + 12.2 * q), 2.02 * (0.30 + 0.70 * e) * math.copysign(abs(math.sin(p)) ** 0.72, math.sin(p)), 2.05 + (0.96 if math.cos(p) < 0 else 0.45) * e * math.copysign(abs(math.cos(p)) ** 0.85, math.cos(p)))
                          for p in np.linspace(0, TAU, max(12, n // 2), endpoint=False)])
        A.tube_rings(g, rings, mat)


# ------------------------------------------------------------------ flying surfaces


def _th(u, t):
    return 5 * t * (0.2969 * math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1030 * u ** 4)


def _cam(u, k=0.018):
    return k * 4 * u * (1 - u)


CU, CL = 0.745, 0.66                                               # where the wing's upper and lower skins end over a flap


def profile(part, n=20, hinge=(CU, CL)):
    """The closed section of a part as [(u, side, scale)]: side +1 upper, -1 lower. part: full, front (cut off for a
    flap), rear (the flap itself, with a round nose that slides under the upper skin)."""
    cu, cl = hinge
    if part == "full":
        a = [1 - math.cos(math.pi / 2 * k / n) for k in range(n + 1)]
        return [(u, 1, 1) for u in a[::-1]] + [(u, -1, 1) for u in a[1:]]
    if part == "front":
        a = [1 - math.cos(math.pi / 2 * k / n) for k in range(n + 1)]
        up, lo = [u * cu for u in a], [u * cl for u in a]
        return [(u, 1, 1) for u in up[::-1]] + [(u, -1, 1) for u in lo[1:]]
    m = max(3, n // 3)
    a, b = cl + 0.005, cu + 0.004
    up = [1 - (1 - b) * k / m for k in range(m + 1)]
    return [(u, 1, 1.0) for u in up] + [((a + b) / 2 + 0.014, 1, 0.86), (a + 0.012, 1, 0.60), (a - 0.004, 1, 0.10), (a + 0.003, -1, 0.7)] + [(a + 0.02 + (1 - a - 0.02) * k / m, -1, 1.0) for k in range(m + 1)]


def at_span(st, y):
    ys = [s[1] for s in st]
    return tuple(float(np.interp(y, ys, [s[k] for s in st])) for k in range(5))


def smooth_tip(st, n=18):
    """Smooth stations along a curved tip: interpolated by distance along the span line."""
    L = [0.0]
    for a, b in zip(st, st[1:]):
        L.append(L[-1] + math.hypot(b[1] - a[1], b[2] - a[2]))
    q = np.linspace(0, L[-1], n)
    return list(zip(*[curve(L, [s[k] for s in st], q).tolist() for k in range(5)]))


def panel(name, col, mats, st, part="full", sd=1, n=20, hinge=(CU, CL), origin=None, parent=None, upright=False, span0=0.0, normal=None, cam=0.018, drop=0.0):
    """One skin through stations (d of the leading edge, y, z, chord, thickness), closed at both ends. origin: where the
    object's own origin goes (a hinge point). normal: a fixed across-the-thickness direction (y, z)."""
    pr = profile(part, n, hinge)
    m, pts = len(pr), [Vector((s[1], s[2])) for s in st]
    vs, at, span = [], [], span0
    for i, (d, y, z, c, t) in enumerate(st):
        a, b = pts[max(0, i - 1)], pts[min(len(st) - 1, i + 1)]
        tan = (b - a).normalized()
        nr = normal or (-tan.y, tan.x)
        if i:
            span += (pts[i] - pts[i - 1]).length
        for u, s, k in pr:
            h = (_cam(u, cam) + s * _th(u, t) * k) * c - drop * c * u
            if u >= 0.999:
                h += s * 0.004
            vs.append((-(d + u * c), sd * (y + nr[0] * h), z + nr[1] * h))
            at.append((u, span if span0 or upright else y, 1.0 if s < 0 else 0.0))
    fs = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(len(st) - 1) for k in range(m)]
    e = (len(st) - 1) * m
    fs += [tuple(range(m)), tuple(e + k for k in range(m))]
    if upright:
        vs = [(x, z, y) for x, y, z in vs]
    o0 = Vector(origin or (0, 0, 0))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(Vector(p) - o0) for p in vs], [], fs)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.attributes.new("foil", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [q for p in at for q in p])
    for q in mats:
        me.materials.append(q)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(38))
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.parent, o.location = parent, o0
    return o


def fin_mesh(name, col, mat, variant, parent, n=16, nz=34):
    """The fin and its dorsal fillet as one skin: each level is the fin's airfoil with the fillet's thin ridge ahead of it."""
    v, F = V[variant], FIN
    k, s2 = v["fin"], v["s2"]
    rz, rd = [a for a, _ in F["ridge"]], [b for _, b in F["ridge"]]
    zs = sorted(set(np.linspace(F["z0"], 6.7, nz // 2).tolist() + [6.58, 6.6] + np.linspace(6.9, F["z1"] - 0.25, nz // 2).tolist() + [F["z1"] - 0.12, F["z1"] - 0.04, F["z1"]]))
    nd_, vs, at, m = n, [], [], None
    for z in zs:
        f = (z - F["z0"]) / (F["z1"] - F["z0"])
        le, te = F["le"][0] + f * (F["le"][1] - F["le"][0]), F["te"][0] + f * (F["te"][1] - F["te"][0])
        cap = max(0.0, (z - (F["z1"] - 0.25)) / 0.25)
        le += 0.5 * cap ** 2.5
        c = te - le
        r = float(curve(rz, rd, z)) if z < 6.58 and variant != "RIVAL" else le
        if variant == "CLASSIC":
            r = le + (r - le) * 0.55
        r = min(r, le - 1e-4)
        ds = [r + (le - r) * (q / nd_) ** 1.6 for q in range(nd_)] + [le + c * (1 - math.cos(math.pi / 2 * q / (2 * nd_))) for q in range(2 * nd_ + 1)]
        half = []
        for d in ds:
            a = _th((d - le) / c, 0.092 * (1 - 0.75 * cap ** 2)) * c if d > le else 0.0
            q = (d - r) / max(0.3, le - r + 0.6)
            ridge = 0.13 * ease((le - r) / 1.5) * min(1.0, math.sqrt(max(0, d - r) * 1.2)) * (1.0 if d < le else max(0.0, 1 - (d - le) / 1.6)) if d > r else 0.0
            half.append((a ** 3 + ridge ** 3) ** (1 / 3) + (0.004 if d >= te - 1e-6 else 0))
        zz = F["z0"] + (z - F["z0"]) * k
        # shrink about the trailing edge for the smaller fins
        X = lambda d: -(F["te"][0] + (d - F["te"][0]) * k + s2)
        ring = [(X(d), h, zz) for d, h in zip(ds[::-1], half[::-1])] + [(X(d), -h, zz) for d, h in zip(ds[1:], half[1:])]
        uu = [(d - le) / c for d in ds]
        at += [(u, z, 0.0) for u in uu[::-1]] + [(u, z, 1.0) for u in uu[1:]]
        m = len(ring)
        vs += ring
    fs = [(i * m + q, i * m + (q + 1) % m, (i + 1) * m + (q + 1) % m, (i + 1) * m + q) for i in range(len(zs) - 1) for q in range(m)]
    e = (len(zs) - 1) * m
    fs += [tuple(e + q for q in range(m))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.attributes.new("foil", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [q for p in at for q in p])
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(50))
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.parent = parent
    return o


def shifted(st, s1=0.0, k=1.0):
    return [(d + s1, y, z, c, t) for d, y, z, c, t in st]


# ------------------------------------------------------------------ engines


def nac_ring(c, d, r, n, flat, chev=0.0, nch=16):
    """One ring of a nacelle; flat > 0 squashes the lower half into the flattened-bottom shape."""
    out = []
    for k in range(n):
        a = TAU * k / n
        s, h = math.sin(a), math.cos(a)
        y, z = r * s, r * h
        if flat and h < 0:
            e = 2 / (2 + 2.4 * flat)                                # a squarer lower half, lower corners still round
            y, z = math.copysign(abs(s) ** e, s) * r, -(abs(h) ** e) * r * (1 - flat)
        dd = d + (chev * (2 * abs(((k / n * nch) % 1) - 0.5) * 2 - 1) if chev else 0.0)
        out.append((-dd, c.y + y, c.z + z))
    return out


def loft(g, rings, mat):
    n = len(rings[0])
    g.add([p for r in rings for p in r], [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)], mat)


def wing_top(variant, d, y=4.83):
    """Height of the wing's upper skin at station d on the engine's line (None ahead of the leading edge)."""
    v = V[variant]
    le, _, z, c, t = at_span(shifted(v["wing"], v["s1"]), y)
    u = (d - le) / c
    return None if u < 0 or u > 1 else z + (_cam(u) + _th(u, t)) * c


def nacelle(col, name, variant, sd, mats, parent, n=144, np_=72):
    """Cowl, intake, core and pylon. mats: 0 white, 1 bare metal, 2 dark, 3 hot metal, 4 intake liner, 5 seam, 6 fan duct (optional; 4 is used without it).
    Returns (root empty, cowl object, fan place, (lip place, lip radius))."""
    q, v = V[variant]["eng"], V[variant]
    c = Vector((0, sd * q["y"], q["z"]))
    root = e2f.empty(name, (0, 0, 0), col)
    root.parent = parent
    g = P.Geo()
    R, f, L, x0 = q["R"], q["fan"], q["L"], q["lip"] + (v["s1"] if variant != "RIVAL" else 0)
    le, _, wz, wc, wt = at_span(shifted(v["wing"], v["s1"]), q["y"])
    fl = lambda t: q["flat"] * max(0.0, 1 - max(0, t) / (0.8 * L))
    ring = lambda t, r, ch=0.0: nac_ring(c, x0 + t, r, n, fl(t), ch)
    k = f / 0.88
    if q.get("cigar"):
        rh = R * 0.90
        loft(g, [ring(t, r) for t, r in ((0.9, f), (0.4, f * 0.97), (0.14, f * 0.99), (0.03, rh - 0.05), (0.0, rh - 0.02), (0.03, rh + 0.005), (0.14, rh + 0.03))], 1)
        loft(g, [ring(t, r) for t, r in ((0.14, rh + 0.03), (0.5, R * 0.985), (1.0, R), (3.4, R), (4.4, R * 0.97), (5.2, R * 0.88))], 0)
        loft(g, [ring(t, r) for t, r in ((5.2, R * 0.88), (5.21, R * 0.865), (5.9, R * 0.78), (L, R * 0.70), (L, R * 0.67), (L - 0.6, R * 0.70))], 3)
        loft(g, [ring(L - 0.6, R * 0.72), ring(L - 0.6, 0.02)], 2)
        loft(g, [ring(0.92, f * 1.02), ring(0.92, 0.05)], 2)
        top = lambda t: c.z + R * 0.93
        rings = []
        for d in np.linspace(x0 + 0.7, x0 + 5.0, 24):
            s = (d - x0 - 0.7) / 4.3
            up = max(top(0) + 0.02, (wz - 0.05) if d > le else top(0) + (wz - 0.05 - top(0)) * ease((d - x0 - 0.7) / max(0.2, le - x0 - 0.7)))
            w = 0.22 * max(0.04, math.sin(math.pi * min(1, max(0, s)) ** 0.7)) ** 0.5
            rings.append([(-d, c.y + w * yy, top(0) - 0.12 + (up - top(0) + 0.12) * zz) for yy, zz in ((-1, 0), (-1, 0.6), (-0.7, 0.93), (0, 1), (0.7, 0.93), (1, 0.6), (1, 0))])
        A.tube_rings(g, rings, 0)
    else:
        thr, rh = f * 0.955, R * 0.865
        loft(g, [ring(t, r) for t, r in ((1.06, f * 1.005), (0.62, thr), (0.34, thr + 0.005), (0.17, thr + 0.03))], 4)
        loft(g, [ring(t, r) for t, r in ((0.17, thr + 0.03), (0.09, rh - 0.090), (0.045, rh - 0.062), (0.012, rh - 0.030), (0.0, rh), (0.012, rh + 0.03), (0.05, rh + 0.062), (0.11, rh + 0.09), (0.19, rh + 0.115))], 1)
        ch = 0.075 if q["chev"] else 0.0
        re = R * 0.79
        loft(g, [ring(t, r, e) for t, r, e in ((0.19, rh + 0.115, 0), (0.40, R * 0.988, 0), (0.75, R, 0), (1.35, R * 1.0, 0), (2.0, R * 0.975, 0), (2.7, R * 0.92, 0), (L * 0.86, R * 0.86, 0), (L - 0.14, re + 0.025, 0), (L, re, ch), (L - 0.005, re - 0.016, ch))], 0)
        dk = 6 if len(mats) > 6 else 4
        # the fan duct seen from behind: a lined outer wall, the guide vanes and a wall behind them
        loft(g, [ring(t, r, e) for t, r, e in ((L - 0.005, re - 0.016, ch), (L - 0.16, re - 0.004, 0), (L - 0.62, re + 0.01, 0))], dk)
        loft(g, [ring(L - 0.62, re + 0.01), ring(L - 0.62, 0.3)], dk)
        if n > 60:
            for j in range(36):
                q0, q1 = TAU * j / 36, TAU * j / 36 + 0.07
                pv = lambda t, r, w: (-(x0 + t), c.y + r * math.sin(w), c.z + r * math.cos(w) * (1 - fl(t) if math.cos(w) < 0 else 1))
                g.add([pv(L - 0.61, 0.60 * k, q1), pv(L - 0.61, re, q1), pv(L - 0.38, re, q0), pv(L - 0.38, 0.60 * k, q0)], [(0, 1, 2, 3)], dk)
        loft(g, [ring(t, r * k) for t, r in ((L - 0.62, 0.65), (L - 0.4, 0.66), (L - 0.1, 0.64), (L + 0.15, 0.60))], dk)   # the core cowl, painted
        loft(g, [ring(t, r * k) for t, r in ((L + 0.15, 0.60), (L + 0.58, 0.50), (L + 0.575, 0.485), (L + 0.1, 0.48), (L + 0.1, 0.36), (L + 0.5, 0.355), (L + 0.85, 0.26), (L + 1.15, 0.13), (L + 1.25, 0.02))], 3)
        loft(g, [ring(1.06, f * 1.02), ring(1.06, 0.05)], 2)
        if variant != "CLASSIC":                                   # seams: intake / fan cowl / reverser
            for t in (0.98, 2.05):
                r = float(np.interp(t, [0.75, 1.35, 2.0, 2.7], [R, R, R * 0.975, R * 0.92])) + 0.0012
                loft(g, [ring(t - 0.006, r), ring(t + 0.006, r)], 5)
        # the pylon: from the cowl's top back to the wing's upper skin, and under the wing behind the core
        top = lambda t: c.z + float(np.interp(t, [0.9, 1.35, 2.0, 2.7, L * 0.86, L], [R, R, R * 0.975, R * 0.92, R * 0.86, re]))
        low = lambda t: c.z + k * float(np.interp(t, [L - 1.3, L - 0.4, L + 0.15, L + 0.58, L + 0.85, L + 1.25], [0.62, 0.66, 0.60, 0.50, 0.26, 0.02]))
        join, t0, end = le + 0.42, 1.25, le + wc * 0.72
        zj = wing_top(variant, join) + 0.03
        und = lambda d: wz + (_cam((d - le) / wc) - _th(min(1, max(0, (d - le) / wc)), wt)) * wc
        rings = []
        for d in np.linspace(x0 + t0, end, np_):
            t = d - x0
            w1 = ease((t - t0) / (join - x0 - t0))
            if d < join:
                up = (top(min(t, L)) - 0.03) * (1 - w1) + zj * w1 + 0.07 * math.sin(math.pi * w1)
            else:
                up = max(und(d) + 0.08, wing_top(variant, d) + 0.03 - 0.30 * ease((d - join) / 0.9))
            t1 = L + 0.62
            lo = top(t) - 0.12 if t < L - 0.2 else low(t) - 0.05 if t < t1 else low(t1) - 0.05 + (und(end) + 0.03 - low(t1) + 0.05) * ((d - x0 - t1) / (end - x0 - t1)) ** 0.8
            up = max(up, lo + 0.03)
            w = 0.20 * min(1, (t - t0) / 1.0 + 0.03) ** 0.6 * (1 if d < end - 2.2 else max(0.03, (end - d) / 2.2) ** 0.7)
            rings.append([(-d, c.y + w * yy, lo + (up - lo) * zz) for yy, zz in ((-0.8, 0), (-1, 0.12), (-1, 0.5), (-0.95, 0.78), (-0.75, 0.92), (-0.4, 0.985), (0, 1), (0.4, 0.985), (0.75, 0.92), (0.95, 0.78), (1, 0.5), (1, 0.12), (0.8, 0))])
        A.tube_rings(g, rings, 0)
        # the strake on the inboard shoulder of the cowl
        a = -sd * math.radians(48)
        pt = lambda t, r: (-(x0 + t), c.y + r * math.sin(a), c.z + r * math.cos(a))
        Y.slab(g, [pt(1.15, R - 0.02), pt(1.75, R + 0.20), pt(1.95, R + 0.20), pt(2.02, R - 0.04)], (0, 0.018, 0.010 * sd), 0)
    o = g.finish(name + "_cowl", col, mats, smooth=True, parent=root, angle=32)
    return root, o, Vector((-(x0 + (0.98 if not q.get("cigar") else 0.85)), c.y, c.z)), (Vector((-x0, c.y, c.z)), (R * 0.865, fl(0)))


def fan(col, name, at, r, mats, parent, blades=18, fine=True):
    """The fan: wide swept blades, a spinner with the white spiral. Turns about its own x axis. mats: blade, spinner, white."""
    g = P.Geo()
    ns, us = (9, (-1, -0.33, 0.33, 1)) if fine else (3, (-1, 1))
    for k in range(blades):
        a0, vs, rs = TAU * k / blades, [], np.linspace(0.27 * r, 0.985 * r, ns)
        for q in rs:
            s = (q / r - 0.27) / 0.73
            tw, half = 0.45 + 0.72 * s, r * (0.15 + 0.10 * math.sin(math.pi * min(1, 0.25 + 0.6 * s)))
            for u in us:
                h = u * half
                ang = a0 + h * math.sin(tw) / q + 0.22 * s * s
                vs.append((-h * math.cos(tw) + 0.05 * (1 - u * u) - 0.10 * s * s * r, q * math.cos(ang), q * math.sin(ang)))
        w = len(us)
        g.add(vs, [(i * w + j, i * w + j + 1, i * w + j + w + 1, i * w + j + w) for i in range(ns - 1) for j in range(w - 1)], 0)
    prof = [(0, 0.30 * r), (0.16, 0.285 * r), (0.34, 0.20 * r), (0.47, 0.09 * r), (0.52, 0.01)]
    Y.rev(g, (-0.12, 0, 0), (1, 0, 0), prof, 48 if fine else 12, 1)
    if fine:                                                       # the spiral that shows a fan is turning
        a, b = [], []
        for i in range(25):
            s = i / 24
            x = 0.10 + 0.34 * s
            rr = float(np.interp(x, [p[0] for p in prof], [p[1] for p in prof])) + 0.004
            t, w = 3.6 * s, 0.05 * math.sin(math.pi * min(1, 0.12 + 0.88 * s)) + 0.006
            a.append((x - 0.12 - w / 2, (rr + 0.004) * math.cos(t), (rr + 0.004) * math.sin(t)))
            b.append((x - 0.12 + w / 2, rr * math.cos(t + 0.12), rr * math.sin(t + 0.12)))
        g.add(a + b, [(i, i + 1, 26 + i, 25 + i) for i in range(24)], 2)
    o = g.finish(name, col, mats, smooth=True, parent=parent, recalc=False)
    o.location = at
    return o


# ------------------------------------------------------------------ landing gear


def wheel(g, c, r, w, tire=0, rim=1, n=56):
    """A tire and its hub, axis along y."""
    e = 0.09 * w / 0.4
    Y.rev(g, (c[0], c[1] - w / 2, c[2]), (0, 1, 0), [(0.03, r * 0.57), (0.0, r * 0.70), (0.012, r * 0.86), (e, r * 0.965), (w * 0.3, r), (w * 0.7, r), (w - e, r * 0.965), (w - 0.012, r * 0.86), (w, r * 0.70), (w - 0.03, r * 0.57)], n, tire, caps=False)
    if n < 30:
        for s in (-1, 1):
            Y.rev(g, (c[0], c[1] + s * (w / 2 - 0.05), c[2]), (0, s, 0), [(0, r * 0.6), (0.0, 0.01)], n, rim, caps=False)
        return
    for s in (-1, 1):
        y = c[1] + s * (w / 2 - 0.03)
        Y.rev(g, (c[0], y, c[2]), (0, s, 0), [(-0.02, r * 0.60), (0.012, r * 0.575), (0.008, r * 0.53), (-0.07, r * 0.47), (-0.08, r * 0.27), (0.015, r * 0.21), (0.03, r * 0.17), (0.032, 0.01)], 44, rim, caps=False)
        for k in range(12):                                        # the dark slots round the rim
            a = TAU * k / 12
            Y.rev(g, (c[0] + r * 0.37 * math.cos(a), y - s * 0.085, c[2] + r * 0.37 * math.sin(a)), (0, s, 0), [(0, r * 0.045), (0.012, r * 0.045)], 10, tire)


def rod(g, a, b, r, mat, n=20):
    a, b = Vector(a), Vector(b)
    Y.rev(g, a, (b - a).normalized(), [(0, r), ((b - a).length, r)], n, mat)


GEAR_Z = 1.72                                                      # the height the main legs fold about


def main_gear(col, name, sd, mats, parent, s1=0.0, lift=0.0, fine=True):
    """One main leg on its hinge empty (rotation x folds it inboard). mats: tire, rim, strut, chrome, white."""
    h = e2f.empty(name, (-(19.6 + s1), sd * 2.86, GEAR_Z), col)
    h.parent = parent
    g = P.Geo()
    r, a = 0.565, -GEAR_Z - lift                                   # a = the ground, seen from the hinge
    for s in (-1, 1):
        wheel(g, (0, s * 0.43, a + r), r, 0.42, n=56 if fine else 16)
    rod(g, (0, -0.30, a + r), (0, 0.30, a + r), 0.075, 2)
    rod(g, (0, 0, a + r - 0.05), (0.02, 0, a + 1.18), 0.072, 3)
    rod(g, (0.02, 0, a + 1.06), (0.08, 0, 0.34), 0.115, 2)
    if fine:
        rod(g, (0.02, 0, a + 1.02), (0.02, 0, a + 1.12), 0.135, 2)
        b = P.Geo()                                                # braces and leg door: hidden once the leg is folded
        rod(b, (0.02, -sd * 0.05, a + 1.35), (0.06, -sd * 1.30, 0.10), 0.055, 2)
        rod(b, (0.05, 0, a + 1.30), (0.75, 0, 0.22), 0.045, 2)
        Y.slab(b, [(0.40, sd * 0.25, a + 0.98), (-0.34, sd * 0.25, a + 0.98), (-0.46, sd * 0.33, 0.30), (0.52, sd * 0.33, 0.30)], (0, sd * 0.022, 0), 4)
        b.finish(name + "_brace", col, mats, smooth=True, parent=h, angle=35)
        for s in (-1, 1):                                          # the scissor link behind the leg
            rod(g, (-0.06, s * 0.05, a + 0.64), (-0.34, 0, a + 0.92), 0.028, 2, 10)
            rod(g, (-0.34, 0, a + 0.92), (-0.08, s * 0.05, a + 1.20), 0.028, 2, 10)
        rod(g, (0.10, 0.06, a + 0.6), (0.14, 0.06, 0.1), 0.014, 0, 8)                  # a brake hose
        for s in (-1, 1):
            Y.rev(g, (0, s * 0.19, a + r), (0, s, 0), [(0, 0.21), (0.10, 0.21), (0.10, 0.02)], 24, 2)
    o = g.finish(name + "_leg", col, mats, smooth=True, parent=h, angle=35)
    return h, o


def nose_gear(col, name, mats, parent, lift=0.0, fine=True):
    """The nose leg on its hinge empty (rotation y folds it forward), and its two thin doors on theirs (rotation x)."""
    h = e2f.empty(name, (-4.05, 0, 1.78), col)
    h.parent = parent
    g, r, a = P.Geo(), 0.345, -1.78 - lift
    for s in (-1, 1):
        wheel(g, (0, s * 0.20, a + r), r, 0.20, n=48 if fine else 14)
    rod(g, (0, -0.16, a + r), (0, 0.16, a + r), 0.045, 2)
    rod(g, (0, 0, a + r - 0.03), (0.015, 0, a + 0.86), 0.045, 3)
    rod(g, (0.015, 0, a + 0.78), (0.05, 0, 0.05), 0.075, 2)
    if fine:
        rod(g, (0.02, 0, a + 1.02), (0.80, 0, -0.02), 0.035, 2)
        for s in (-1, 1):
            rod(g, (0.05, s * 0.03, a + 0.42), (0.24, 0, a + 0.60), 0.018, 2, 8)
            rod(g, (0.24, 0, a + 0.60), (0.06, s * 0.03, a + 0.82), 0.018, 2, 8)
            Y.rev(g, (0.06, s * 0.13, a + 1.03), (1, 0, 0), [(0, 0.03), (0.02, 0.075), (0.07, 0.085), (0.075, 0.07), (0.05, 0.01)], 24, 2)   # taxi lights
    o = g.finish(name + "_leg", col, mats, smooth=True, parent=h, angle=35)
    doors = []
    for s in (-1, 1):
        e = e2f.empty(f"{name}_door_{'L' if s > 0 else 'R'}", (0, s * 0.37, 1.43), col)
        e.parent = parent
        q = P.Geo()
        zt = lambda d: float(skin_point(d, math.pi - s * 0.22).z) - 1.43 + 0.02
        ds = np.linspace(2.35, 4.20, 9)
        rows = [[(-d, s * (0.015 + 0.16 * f), zt(d) - 0.36 * f - 0.04 * math.sin(f * 3.1)) for d in ds] for f in (0, 0.33, 0.67, 1.0)]
        vs = [p for r_ in rows for p in r_] + [(x, y + s * 0.016, z) for r_ in rows for x, y, z in r_]
        m = len(ds)
        N = 4 * m
        q.add(vs, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(3) for j in range(m - 1)], 2)
        q.add(vs, [(N + i * m + j, N + i * m + j + 1, N + (i + 1) * m + j + 1, N + (i + 1) * m + j) for i in range(3) for j in range(m - 1)], 4)
        rim = [j for j in range(m)] + [i * m + m - 1 for i in range(1, 4)] + [3 * m + j for j in range(m - 2, -1, -1)] + [i * m for i in (2, 1)]
        q.add(vs, [(a1, b1, N + b1, N + a1) for a1, b1 in zip(rim, rim[1:] + rim[:1])], 4)
        q.finish(f"{name}_door_{s}", col, mats, smooth=True, parent=e, angle=35)
        doors.append(e)
    return h, o, doors


# ------------------------------------------------------------------ paint


def _poly(nd, u, v, pts):
    """Distance to the nearest edge of a convex polygon of (u, v) points given counter-clockwise; > 0 inside."""
    m = None
    for (a, b), (c, e) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(c - a, e - b)
        k = nd.math("SUBTRACT", nd.math("MULTIPLY", nd.math("SUBTRACT", v, b), (c - a) / L), nd.math("MULTIPLY", nd.math("SUBTRACT", u, a), (e - b) / L))
        if m is None:
            m = k
        else:                                                      # rounded corners
            q = nd.new("ShaderNodeMath", operation="SMOOTH_MIN", inputs={0: m, 1: k, 2: 0.045})
            m = q.outputs[0]
    return m


# the six windshield panes, by (angle round a vertical axis 3.6 m behind the nose, height): two wide front panes, a side
# pane whose sill slopes down toward the rear, and a last one whose sill climbs again (the type's pointed "V" at the side)
PANES = [[(0.022, 3.745), (0.455, 3.71), (0.492, 4.120), (0.022, 4.135)],
         [(0.505, 3.695), (0.955, 3.555), (0.965, 4.085), (0.540, 4.115)],
         [(1.005, 3.560), (1.395, 3.760), (1.320, 4.040), (1.010, 4.080)]]
PANES_R = [[(0.022, 4.02), (0.40, 3.98), (0.42, 4.52), (0.022, 4.56)], [(0.445, 3.97), (0.83, 3.88), (0.85, 4.45), (0.465, 4.515)], [(0.875, 3.87), (1.24, 3.84), (1.10, 4.36), (0.895, 4.44)]]
EYEBROW = [[(0.50, 4.30), (0.72, 4.29), (0.74, 4.42), (0.54, 4.44)], [(0.80, 4.28), (1.00, 4.26), (1.00, 4.37), (0.82, 4.41)]]

COL = dict(white=(0.75, 0.755, 0.76), belly=(0.42, 0.435, 0.45), red=(0.28, 0.003, 0.006), blue=(0.007, 0.024, 0.105), green=(0.004, 0.125, 0.030), yellow=(0.72, 0.36, 0.004), pale=(0.52, 0.55, 0.575), teal=(0.002, 0.085, 0.10))


def livery_color(nd, livery, d, y, z, part, s2=0.0, finK=1.0):
    """The paint of the body and of the fin, as one function of place, so that a sweep runs on from one to the other."""
    C = {k: rgba(*v) for k, v in COL.items()}
    m = nd.math
    D = m("SUBTRACT", d, s2) if s2 else d
    low = m("ADD", 2.30, m("MULTIPLY", A.smooth(nd, D, 24.5, 38.0), 2.1))
    c = nd.mix(m("LESS_THAN", z, low), C["white"], C["belly"]) if part == "body" else C["white"]
    if livery == "RED":
        h = m("MAXIMUM", 0.0, m("DIVIDE", m("SUBTRACT", 5.25, z), 4.0))
        edge = m("ADD", 26.3, m("MULTIPLY", m("POWER", h, 1.45), 7.6))
        q = m("SUBTRACT", D, edge)
        c = C["red"] if part == "fin" else nd.mix(m("MAXIMUM", m("GREATER_THAN", q, 0.0), A._within(nd, q, -0.55, -0.32)), c, C["red"])
    elif livery == "STRIPES":
        if part == "fin":
            q = m("SUBTRACT", z, m("MULTIPLY", m("SUBTRACT", D, 33.0), 0.42))
            c = nd.mix(m("GREATER_THAN", q, 6.55), C["green"], C["yellow"])
            c = nd.mix(m("GREATER_THAN", q, 8.35), c, C["red"])
        else:
            rise = m("MULTIPLY", A.smooth(nd, D, 31.0, 39.5), 1.25)
            fade = m("GREATER_THAN", D, 2.6)
            for k, zz in (("green", 3.46), ("yellow", 3.27), ("red", 3.08)):
                c = nd.mix(m("MULTIPLY", fade, m("LESS_THAN", m("ABSOLUTE", m("SUBTRACT", z, m("ADD", zz, rise))), 0.072)), c, C[k])
    elif livery == "BLUE":
        edge = m("ADD", 2.02, m("MULTIPLY", A.smooth(nd, D, 20.0, 32.5), 3.5))
        q = m("SUBTRACT", z, edge)
        c = C["blue"] if part == "fin" else nd.mix(m("MAXIMUM", m("LESS_THAN", q, 0.0), A._within(nd, q, 0.07, 0.13)), C["white"], C["blue"])
    elif livery == "RIVAL":
        c = C["teal"] if part == "fin" else C["pale"]
    return c


def mat_skin(livery="WHITE", variant="MAX"):
    return mat_once(f"jet_skin_{livery}_{variant}", lambda n: _mat_skin(n, livery, variant))


def _mat_skin(name, livery, variant, sheets=True):
    mat, nd, bsdf = e2f.material(name, **{"Coat Roughness": 0.06})
    v, m = V[variant], nd.math
    s1, s2 = v["s1"], v["s2"]
    s = P._sep(nd, e2f.object_coords(nd))
    d, y, z = m("MULTIPLY", s["X"], -1.0), m("ABSOLUTE", s["Y"]), s["Z"]
    side = m("GREATER_THAN", y, 1.0)
    u = m("MULTIPLY", m("SUBTRACT", m("FRACT", m("DIVIDE", d, 0.508)), 0.5), 0.508)
    rw = A._rrect(nd, u, m("SUBTRACT", z, 3.86), 0.118, 0.172, 3.0)
    win, frame = m("LESS_THAN", rw, 1.0), A._within(nd, rw, 1.0, 1.9)
    doors = [(5.05, 0.43, 0.92, 3.55), (32.0 + s2, 0.38, 0.84, 3.75)] + [(x, 0.27, 0.51, 3.74) for x in v["exits"]]
    at = lambda a, w=0.0045: m("LESS_THAN", m("ABSOLUTE", m("SUBTRACT", d, a)), w)
    clear = side
    lines = m("LESS_THAN", m("ABSOLUTE", m("SUBTRACT", m("ADD", d, m("MULTIPLY", m("SUBTRACT", z, 2.7), 0.16)), 1.02)), 0.006)     # the radome's joint, leaning
    for a in (3.95, 6.9, 9.6, 12.2, 23.6 + s2 * 0.5, 26.2 + s2, 29.0 + s2, 33.4 + s2, 37.1 + s2):
        lines = m("MAXIMUM", lines, at(a))
    for a in (2.45, 4.62):
        lines = m("MAXIMUM", lines, m("MULTIPLY", m("GREATER_THAN", d, 3.95), m("LESS_THAN", m("ABSOLUTE", m("SUBTRACT", z, a)), 0.0035)))
    for x, hu, hv, zc in doors:
        r = A._rrect(nd, m("SUBTRACT", d, x), m("SUBTRACT", z, zc), hu, hv, 6.0)
        if hu > 0.3:
            clear = m("MULTIPLY", clear, m("GREATER_THAN", r, 2.2))
            lines = A._any(nd, lines, A._all(nd, side, A._within(nd, m("ABSOLUTE", m("SUBTRACT", d, x)), -1, 0.11), A._within(nd, z, zc - 0.13, zc - 0.10)))
        lines = A._any(nd, lines, A._all(nd, side, A._within(nd, r, 0.945, 1.055)))
    for right, x, hu, hv, zc in ((1, 9.3, 0.62, 0.46, 2.10), (1, 27.0 + s2, 0.60, 0.42, 2.30), (-1, 7.9, 0.26, 0.20, 2.02), (-1, 10.6, 0.34, 0.15, 1.86), (-1, 6.15, 0.14, 0.14, 2.72), (1, 5.05, 0.41, 0.88, 3.55)):
        r = A._rrect(nd, m("SUBTRACT", d, x), m("SUBTRACT", z, zc), hu, hv, 7.0)
        on = m("LESS_THAN" if right > 0 else "GREATER_THAN", s["Y"], 0.0)
        lines = A._any(nd, lines, A._all(nd, on, A._within(nd, r, 0.90, 1.10)))
    port = m("ADD", m("POWER", m("SUBTRACT", d, 6.45), 2.0), m("POWER", m("SUBTRACT", z, 3.02), 2.0))
    lines = A._any(nd, lines, A._all(nd, side, A._within(nd, port, 0.0060, 0.0075)), A._all(nd, side, m("LESS_THAN", port, 0.0003)))
    k0, k1 = math.ceil(5.95 / 0.508), math.floor((31.45 + s2) / 0.508)
    row = A._all(nd, clear, A._within(nd, d, k0 * 0.508, k1 * 0.508))
    glass, frame = m("MULTIPLY", win, row), m("MULTIPLY", frame, row)
    ang = m("ARCTAN2", y, m("SUBTRACT", 3.6, d))
    inside = None
    for p in (PANES_R if variant == "RIVAL" else PANES) + (EYEBROW if variant == "CLASSIC" else []):
        k = _poly(nd, ang, z, p)
        inside = k if inside is None else m("MAXIMUM", inside, k)
    front = m("LESS_THAN", d, 3.75)
    ws = m("MULTIPLY", m("GREATER_THAN", inside, 0.0), front)
    frame = m("MAXIMUM", frame, A._all(nd, A._within(nd, inside, -0.022, 0.0), front))
    glass = m("MAXIMUM", glass, ws)
    c = livery_color(nd, livery, d, y, z, "body", s2)
    # the open wells in the belly: round for the main wheels, a slot for the nose leg
    wd = m("SUBTRACT", d, 19.6 + s1)
    wy = m("SUBTRACT", y, 0.62)
    well = m("MULTIPLY", m("LESS_THAN", m("ADD", m("POWER", wd, 2.0), m("POWER", wy, 2.0)), 0.60 ** 2), m("LESS_THAN", z, 1.5))
    nose = A._all(nd, A._within(nd, d, 2.38, 4.28), m("LESS_THAN", y, 0.37), m("LESS_THAN", z, 1.75))
    open_ = nd.new("ShaderNodeValue")
    open_.name = open_.label = "nose_well"
    open_.outputs[0].default_value = 0.0
    lines = m("MAXIMUM", lines, A._all(nd, A._within(nd, d, 2.38, 4.28), m("LESS_THAN", z, 1.75), m("MAXIMUM", A._within(nd, y, 0.362, 0.37), m("LESS_THAN", y, 0.004))))
    dark = m("MAXIMUM", well, m("MULTIPLY", nose, open_.outputs[0]))
    c = nd.mix(frame, c, rgba(0.30, 0.31, 0.32))
    _finish_paint(nd, bsdf, c, glass, m("MULTIPLY", lines, m("SUBTRACT", 1.0, glass)), dark, sheets=sheets)
    return mat


def _finish_paint(nd, bsdf, c, glass, line, dark=None, rough=0.26, sheets=True):
    """Clean airline paint: a little uneven, faint streaks, thin gray joints; cockpit glass dark and glossy."""
    m, co = nd.math, e2f.object_coords(nd)
    n = nd.noise(0.7, 5.0, 0.6, co)
    st = nd.new("ShaderNodeMapping", inputs={"Scale": (0.25, 3.0, 3.0)})
    nd.l.new(co, st.inputs["Vector"])
    n2 = nd.noise(1.0, 4.0, 0.6, st.outputs[0])
    dirt = m("ADD", m("MULTIPLY", n, 0.07), m("MULTIPLY", n2, 0.07))
    sc = nd.new("ShaderNodeVectorMath", operation="SCALE")         # darkens the paint without graying a strong color
    nd.set(sc, 0, c if isinstance(c, bpy.types.NodeSocket) else c[:3])
    nd.set(sc, "Scale", m("SUBTRACT", 1.0, m("MULTIPLY", dirt, 0.85)))
    c = sc.outputs[0]
    c = nd.mix(m("MULTIPLY", line, 0.50), c, gray(0.10))
    gl = glass if glass is not None else 0.0
    c = nd.mix(gl, c, rgba(0.010, 0.013, 0.017))
    r = nd.mixf(gl, m("ADD", rough, m("MULTIPLY", n, 0.12)), 0.05)
    coat = nd.mixf(gl, 0.35, 1.0)
    # the skin is never quite flat: sheets between frames and stringers
    if sheets:
        nd.set(bsdf, "Normal", nd.bump(nd.noise(1.6, 2.0, 0.5, co), 0.10, 0.02))
    if dark is not None:
        c = nd.mix(dark, c, gray(0.006))
        r = nd.mixf(dark, r, 0.9)
        coat = nd.mixf(dark, coat, 0.0)
        nd.set(bsdf, "Specular IOR Level", nd.mixf(dark, 0.5, 0.0))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", r)
    nd.set(bsdf, "Coat Weight", coat)


def _foil(nd):
    a = nd.new("ShaderNodeAttribute", attribute_name="foil")
    return P._sep(nd, a.outputs["Vector"])


def mat_wing(variant="MAX"):
    return mat_once("jet_wing_" + variant, lambda n: _mat_wing(n, variant))


def _mat_wing(name, variant):
    """Light gray paint, a narrow polished leading edge outboard, the slats, spoilers and aileron as thin joints."""
    mat, nd, bsdf = e2f.material(name)
    m, f, v = nd.math, _foil(nd), V[variant]
    u, y, lo = f["X"], f["Y"], f["Z"]
    up = m("SUBTRACT", 1.0, lo)
    (a0, a1), (b0, b1) = v["flap"]
    co = e2f.object_coords(nd)
    n = nd.noise(0.8, 5.0, 0.6, co)
    box = A._all(nd, up, A._within(nd, u, 0.15, 0.60), m("GREATER_THAN", y, 2.4))
    c = nd.mix(box, rgba(0.47, 0.48, 0.49), rgba(0.40, 0.413, 0.425))
    near = lambda q, a, w: m("LESS_THAN", m("ABSOLUTE", m("SUBTRACT", q, a)), w)
    ln = A._all(nd, up, near(u, 0.11, 0.0012), m("GREATER_THAN", y, b0 - 0.2))
    ln = m("MAXIMUM", ln, A._all(nd, up, near(u, 0.60, 0.0012), m("LESS_THAN", y, b1), m("GREATER_THAN", y, 2.6)))
    for a in np.linspace(b0, b1, 6).tolist() + [3.3]:
        ln = m("MAXIMUM", ln, A._all(nd, up, near(y, a, 0.007), A._within(nd, u, 0.60, 0.75)))
    for a in np.linspace(b0 - 0.2, b1 + 4.3, 5).tolist():
        ln = m("MAXIMUM", ln, A._all(nd, near(y, a, 0.007), m("LESS_THAN", u, 0.11)))
    ail = (b1 + 0.25, b1 + 3.6)
    ln = m("MAXIMUM", ln, m("MULTIPLY", near(u, 0.77, 0.0022), A._within(nd, y, *ail)))
    for a in ail:
        ln = m("MAXIMUM", ln, m("MULTIPLY", near(y, a, 0.009), m("GREATER_THAN", u, 0.77)))
    ln = m("MAXIMUM", ln, A._all(nd, lo, near(u, 0.16, 0.0012)))
    c = nd.mix(m("MULTIPLY", n, 0.14), c, rgba(0.28, 0.275, 0.265))
    c = nd.mix(m("MULTIPLY", ln, 0.6), c, gray(0.09))
    le = m("MULTIPLY", m("LESS_THAN", u, 0.016), m("GREATER_THAN", y, b0 - 0.2))
    nd.set(bsdf, "Base Color", nd.mix(le, c, rgba(0.66, 0.67, 0.68)))
    nd.set(bsdf, "Metallic", le)
    nd.set(bsdf, "Roughness", nd.mixf(le, m("ADD", 0.38, m("MULTIPLY", n, 0.10)), 0.34))
    return mat


def mat_tail(livery="WHITE", variant="MAX", sheets=True):
    return mat_once(f"jet_fin_{livery}_{variant}{'' if sheets else '_far'}", lambda n: _mat_fin(n, livery, variant, sheets))


def _mat_fin(name, livery, variant, sheets=True):
    mat, nd, bsdf = e2f.material(name, **{"Coat Roughness": 0.06})
    m, f = nd.math, _foil(nd)
    s = P._sep(nd, e2f.object_coords(nd))
    u, zz = f["X"], f["Y"]                                          # zz = the height on the full-size fin
    near = lambda q, a, w: m("LESS_THAN", m("ABSOLUTE", m("SUBTRACT", q, a)), w)
    c = livery_color(nd, livery, m("MULTIPLY", s["X"], -1.0), s["Y"], zz, "fin", V[variant]["s2"])
    ln = m("MULTIPLY", near(u, 0.70, 0.0022), A._within(nd, zz, 5.5, 11.75))
    for a in (5.5, 11.75):
        ln = m("MAXIMUM", ln, m("MULTIPLY", near(zz, a, 0.009), m("GREATER_THAN", u, 0.70)))
    ln = m("MAXIMUM", ln, A._all(nd, near(u, 0.075, 0.0012), m("GREATER_THAN", zz, 5.3 if variant == "RIVAL" else 6.75)))
    _finish_paint(nd, bsdf, c, None, ln, sheets=sheets)
    le = A._all(nd, A._within(nd, u, -0.001, 0.010), m("GREATER_THAN", zz, 5.3 if variant == "RIVAL" else 6.75))
    nd.set(bsdf, "Metallic", m("MULTIPLY", le, 0.9))
    nd.set(bsdf, "Base Color", nd.mix(le, bsdf.inputs["Base Color"].links[0].from_socket, rgba(0.62, 0.63, 0.64)))
    nd.set(bsdf, "Roughness", nd.mixf(le, bsdf.inputs["Roughness"].links[0].from_socket, 0.32))
    return mat


def mat_plain_foil(name, color, le=True):
    """The horizontal tail, winglets: plain paint with a narrow metal edge."""
    def make(n_):
        mat, nd, bsdf = e2f.material(n_, **{"Coat Weight": 0.15})
        m, f = nd.math, _foil(nd)
        n = nd.noise(0.8, 5.0, 0.6, e2f.object_coords(nd))
        e = m("LESS_THAN", f["X"], 0.022 if le else -1.0)
        ln = m("LESS_THAN", m("ABSOLUTE", m("SUBTRACT", f["X"], 0.10)), 0.0016)
        c = nd.mix(m("MULTIPLY", n, 0.13), rgba(*color), rgba(0.28, 0.275, 0.265))
        c = nd.mix(m("MULTIPLY", ln, 0.45), c, gray(0.09))
        nd.set(bsdf, "Base Color", nd.mix(e, c, rgba(0.64, 0.65, 0.66)))
        nd.set(bsdf, "Metallic", e)
        nd.set(bsdf, "Roughness", nd.mixf(e, m("ADD", 0.36, m("MULTIPLY", n, 0.1)), 0.32))
        return mat
    return mat_once(name, make)
