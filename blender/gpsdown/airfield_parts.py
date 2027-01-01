"""GPS Down (video 17, photoreal remake), set OUTDOORS, the airfield: its parts (see airfield.py for the set and its API).

Everything is generic: no badges, no lettering except runway numerals, no people, dark windows. Meters; every aircraft
points along its own +X. Windows, windshields, door outlines and stripes are painted by the body's own material (from
object coordinates), so they never float or z-fight and stay sharp at any distance.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("lib", "newglenn", "titan", "solarstorm"):
    _d = os.path.abspath(os.path.join(HERE, "..", _p))
    if _d not in sys.path:
        sys.path.append(_d)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import yard_parts as Y  # noqa: E402

gray, rgba = e2f.gray, e2f.rgba
smooth = Y.smooth


# ----------------------------------------------------------------------------- shapes


def curve(xs, ys, x):
    """Monotone cubic through the points: no overshoot, no kinks."""
    xs, ys, x = np.asarray(xs, float), np.asarray(ys, float), np.clip(np.asarray(x, float), xs[0], xs[-1])
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.zeros(len(xs))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1)
    t = (x - xs[i]) / h[i]
    return (2 * t**3 - 3 * t**2 + 1) * ys[i] + (t**3 - 2 * t**2 + t) * h[i] * m[i] + (-2 * t**3 + 3 * t**2) * ys[i + 1] + (t**3 - t**2) * h[i] * m[i + 1]


def tube_rings(g, rings, mat=0):
    """Skin over rings of points (all the same length); both ends are capped."""
    n = len(rings[0])
    vs = [tuple(p) for r in rings for p in r]
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)]
    fs += [tuple(range(n))[::-1], tuple((len(rings) - 1) * n + k for k in range(n))]
    g.add(vs, fs, mat)


def body(g, table, x_of, d, n=64, power=2.0, mat=0):
    """A fuselage: table = (stations, top z, bottom z, half width), interpolated in the square root of the station."""
    s = np.sqrt(np.asarray(table[0], float))
    q = np.sqrt(d)
    top, bot, w = (curve(s, c, q) for c in table[1:4])
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ca, sa = np.cos(a), np.sin(a)
    sy, sz = np.sign(sa) * np.abs(sa) ** (2 / power), np.sign(ca) * np.abs(ca) ** (2 / power)
    rings = []
    for i, dd in enumerate(d):
        c, h = (top[i] + bot[i]) / 2, (top[i] - bot[i]) / 2
        rings.append([(x_of(dd), float(w[i] * y), float(c + h * z)) for y, z in zip(sy, sz)])
    tube_rings(g, rings, mat)


FOIL_U = [1.0, 0.86, 0.722, 0.710, 0.55, 0.40, 0.28, 0.18, 0.10, 0.05, 0.02, 0.005]


def _foil(t):
    """An airfoil of thickness t: (u along the chord from the leading edge, height), upper side then lower."""
    th = lambda u: 5 * t * (0.2969 * math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u**3 - 0.1036 * u**4)
    cam = lambda u: 0.018 * 4 * u * (1 - u)
    return [(u, cam(u) + th(u)) for u in FOIL_U] + [(0.0, 0.0)] + [(u, cam(u) - th(u)) for u in reversed(FOIL_U)]


def wing(g, st, mats=(0, 1, 2), sides=(1, -1)):
    """A flying surface through stations (leading-edge x, y, z, chord, thickness). mats: skin, leading edge, hinge line."""
    pts = [Vector((s[1], s[2])) for s in st]
    m = 2 * len(FOIL_U) + 1
    band = []
    for k in range(m):
        a = min(k, m - 1 - k) if k != len(FOIL_U) else len(FOIL_U)
        u0 = FOIL_U[min(a, len(FOIL_U) - 1)]
        band.append(mats[1] if u0 <= 0.10 and k < m - 1 and 7 < k < m - 9 else mats[0])
    band[2] = mats[2]
    band[m - 4] = mats[2]
    for sd in sides:
        vs = []
        for i, (x, y, z, c, t) in enumerate(st):
            a, b = pts[max(0, i - 1)], pts[min(len(st) - 1, i + 1)]
            tan = (b - a).normalized()
            nrm = (-tan.y, tan.x)                                  # across the span, in the YZ plane
            for u, h in _foil(t):
                vs.append((x - u * c, sd * (y + nrm[0] * h * c), z + nrm[1] * h * c))
        for i in range(len(st) - 1):
            for k in range(m):
                k2 = (k + 1) % m
                g.add([vs[i * m + k], vs[i * m + k2], vs[(i + 1) * m + k2], vs[(i + 1) * m + k]], [(0, 1, 2, 3)], band[k])
        g.add(vs[:m], [tuple(range(m))], mats[0])
        g.add(vs[-m:], [tuple(range(m))], mats[0])


def weld(o, d=0.0005, angle=40):
    """Join the strips a wing is made of, so it shades as one skin."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.data.set_sharp_from_angle(angle=math.radians(angle))
    return o


# ----------------------------------------------------------------------------- aircraft materials


def _rrect(nd, u, v, hu, hv, p=4.0):
    """< 1 inside a rounded rectangle of half sizes hu, hv."""
    a = nd.math("POWER", nd.math("ABSOLUTE", nd.math("DIVIDE", u, hu)), p)
    b = nd.math("POWER", nd.math("ABSOLUTE", nd.math("DIVIDE", v, hv)), p)
    return nd.math("ADD", a, b)


def _within(nd, x, a, b):
    return nd.math("MULTIPLY", nd.math("GREATER_THAN", x, a), nd.math("LESS_THAN", x, b))


def _any(nd, *m):
    out = m[0]
    for k in m[1:]:
        out = nd.math("MAXIMUM", out, k)
    return out


def _all(nd, *m):
    out = m[0]
    for k in m[1:]:
        out = nd.math("MULTIPLY", out, k)
    return out


def _paint_out(nd, bsdf, c, glass, line, rough=0.30):
    n = nd.noise(0.9, 5.0, 0.6, e2f.object_coords(nd))
    c = nd.mix(nd.math("MULTIPLY", n, 0.16), c, rgba(0.36, 0.36, 0.35))
    c = nd.mix(nd.math("MULTIPLY", line, 0.55), c, gray(0.10))
    nd.set(bsdf, "Base Color", nd.mix(glass, c, rgba(0.010, 0.013, 0.017)))
    nd.set(bsdf, "Roughness", nd.mixf(glass, nd.math("ADD", rough, nd.math("MULTIPLY", n, 0.12)), 0.06))
    nd.set(bsdf, "Coat Weight", nd.mixf(glass, 0.35, 1.0))


def mat_airliner():
    mat, nd, bsdf = e2f.material("airliner_skin", **{"Coat Roughness": 0.08})
    s = P._sep(nd, e2f.object_coords(nd))
    d, y, z = nd.math("SUBTRACT", 19.0, s["X"]), nd.math("ABSOLUTE", s["Y"]), s["Z"]
    side = nd.math("GREATER_THAN", y, 1.0)
    # cabin windows, one row a side
    u = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("FRACT", nd.math("DIVIDE", d, 0.52)), 0.5), 0.52)
    win = nd.math("LESS_THAN", _rrect(nd, u, nd.math("SUBTRACT", z, 0.46), 0.125, 0.185, 3.0), 1.0)
    doors = [(5.3, 0.45, 1.00, 0.22), (16.9, 0.28, 0.55, 0.30), (18.3, 0.28, 0.55, 0.30), (29.6, 0.42, 0.95, 0.25)]
    clear, lines = side, nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", d, 2.6)), 0.006)
    for x, hu, hv, zc in doors:
        r = _rrect(nd, nd.math("SUBTRACT", d, x), nd.math("SUBTRACT", z, zc), hu, hv, 6.0)
        if hu > 0.4:
            clear = nd.math("MULTIPLY", clear, nd.math("GREATER_THAN", r, 1.3))
        lines = _any(nd, lines, _all(nd, side, _within(nd, r, 0.80, 1.12)))
    glass = _all(nd, win, clear, _within(nd, d, 6.24, 28.6))
    # the windshield: six panes round the nose, by the angle from a point inside the cockpit
    ang = nd.math("ARCTAN2", y, nd.math("SUBTRACT", 4.0, d))
    top = nd.math("SUBTRACT", 1.36, nd.math("MULTIPLY", ang, 0.13))
    ws = _all(nd, nd.math("GREATER_THAN", z, nd.math("ADD", 0.66, nd.math("MULTIPLY", ang, 0.05))), nd.math("LESS_THAN", z, top), nd.math("LESS_THAN", d, 3.9),
              _any(nd, _within(nd, ang, 0.025, 0.50), _within(nd, ang, 0.545, 0.98), _within(nd, ang, 1.03, 1.42)))
    glass = nd.math("MAXIMUM", glass, ws)
    belly = nd.math("LESS_THAN", z, nd.math("ADD", -0.62, nd.math("MULTIPLY", smooth(nd, d, 25.0, 37.0), 1.75)))
    pin = _within(nd, nd.math("SUBTRACT", z, nd.math("ADD", -0.62, nd.math("MULTIPLY", smooth(nd, d, 25.0, 37.0), 1.75))), 0.05, 0.15)
    c = nd.mix(belly, rgba(0.74, 0.745, 0.75), rgba(0.30, 0.315, 0.335))
    c = nd.mix(pin, c, rgba(0.13, 0.145, 0.165))
    _paint_out(nd, bsdf, c, glass, nd.math("MULTIPLY", lines, nd.math("SUBTRACT", 1.0, glass)))
    return mat


def mat_light(name, color):
    """The light plane's skin: white over the stripe color, cabin glass."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Roughness": 0.06})
    s = P._sep(nd, e2f.object_coords(nd))
    x, y, z = s["X"], nd.math("ABSOLUTE", s["Y"]), s["Z"]
    side = nd.math("GREATER_THAN", y, 0.30)
    w1 = nd.math("LESS_THAN", _rrect(nd, nd.math("SUBTRACT", x, -0.12), nd.math("SUBTRACT", z, 1.80), 0.40, 0.235, 5.0), 1.0)
    w2 = nd.math("LESS_THAN", _rrect(nd, nd.math("SUBTRACT", x, -0.95), nd.math("SUBTRACT", z, 1.80), 0.34, 0.225, 5.0), 1.0)
    w3 = _all(nd, _within(nd, x, -1.95, -1.42), nd.math("GREATER_THAN", z, 1.63), nd.math("LESS_THAN", z, nd.math("ADD", 2.02, nd.math("MULTIPLY", nd.math("ADD", x, 1.42), 0.42))))
    front = _all(nd, nd.math("GREATER_THAN", x, 0.36), nd.math("LESS_THAN", x, 1.2), nd.math("GREATER_THAN", z, nd.math("SUBTRACT", 1.72, nd.math("MULTIPLY", y, 0.10))), nd.math("GREATER_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", y, 0.0)), 0.012))
    glass = _any(nd, nd.math("MULTIPLY", side, _any(nd, w1, w2, w3)), front)
    door = _all(nd, side, _within(nd, _rrect(nd, nd.math("SUBTRACT", x, -0.12), nd.math("SUBTRACT", z, 1.42), 0.50, 0.68, 8.0), 0.86, 1.10))
    lines = _any(nd, door, nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", x, 0.98)), 0.006))
    line_z = nd.math("ADD", 1.20, nd.math("MULTIPLY", nd.math("SUBTRACT", 0.0, x), 0.045))
    band = _within(nd, nd.math("SUBTRACT", z, line_z), -0.10, 0.10)
    band2 = _within(nd, nd.math("SUBTRACT", z, line_z), -0.175, -0.135)
    low = nd.math("LESS_THAN", nd.math("SUBTRACT", z, line_z), -0.30)
    c = nd.mix(_any(nd, band, band2), rgba(0.70, 0.70, 0.685), rgba(*color))
    c = nd.mix(low, c, rgba(0.42, 0.42, 0.41))
    fin = _all(nd, nd.math("LESS_THAN", x, -3.6), nd.math("GREATER_THAN", nd.math("ADD", z, nd.math("MULTIPLY", x, 0.35)), 0.62))
    c = nd.mix(fin, c, rgba(*color))
    tip = nd.math("GREATER_THAN", y, 4.75)
    c = nd.mix(tip, c, rgba(*color))
    _paint_out(nd, bsdf, c, glass, lines)
    return mat


def mat_disc(name="prop_blur", r=0.96):
    """A turning propeller: a faint gray disc with a lighter rim."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.4, **{"Base Color": gray(0.10)})
    s = P._sep(nd, e2f.object_coords(nd))
    q = nd.math("DIVIDE", nd.math("SQRT", nd.math("ADD", nd.math("POWER", s["Y"], 2.0), nd.math("POWER", s["Z"], 2.0))), r)
    rim = _within(nd, q, 0.93, 0.985)
    nd.set(bsdf, "Base Color", nd.mix(rim, gray(0.09), rgba(0.62, 0.45, 0.08)))
    nd.set(bsdf, "Alpha", nd.math("ADD", 0.13, nd.math("ADD", nd.math("MULTIPLY", rim, 0.16), nd.math("MULTIPLY", nd.math("LESS_THAN", q, 0.4), 0.10))))
    return mat


# ----------------------------------------------------------------------------- the airliner


def airliner(col, name="airliner", at=(0, 0, 0)):
    """A 38 m twin-engine airliner, gear up, nose at x = +19; the origin is the middle of the body."""
    root = e2f.empty(name, at, col)
    skin = mat_airliner()
    g = P.Geo()
    tab = ([0, 0.25, 0.7, 1.4, 2.4, 3.6, 5.0, 6.8, 24, 27, 30, 34, 37, 38],
           [-0.50, -0.08, 0.20, 0.56, 1.22, 1.72, 1.94, 2.0, 2.0, 2.0, 1.99, 1.86, 1.55, 1.30],
           [-0.50, -0.92, -1.20, -1.47, -1.72, -1.89, -1.98, -2.0, -2.0, -1.62, -0.85, 0.28, 0.92, 1.08],
           [0.0, 0.42, 0.76, 1.10, 1.44, 1.72, 1.89, 1.95, 1.95, 1.88, 1.58, 0.92, 0.36, 0.13])
    d = np.concatenate([np.linspace(0.02, math.sqrt(7), 46) ** 2, np.linspace(7.4, 24, 26), np.linspace(24.4, 38, 38)])
    body(g, tab, lambda q: 19.0 - q, d, 96)
    # the belly fairing where the wing passes through
    a = np.linspace(0, math.pi, 25)
    tube_rings(g, [[(1.9 + 6.6 * math.cos(t), 2.10 * max(0.02, math.sin(t)) ** 0.55 * math.cos(p), -1.42 + 0.86 * max(0.02, math.sin(t)) ** 0.55 * math.sin(p)) for p in np.linspace(0, 2 * math.pi, 48, endpoint=False)] for t in a])
    o = g.finish(name + "_body", col, [skin], smooth=True, parent=root, angle=60)

    grayp = e2f.mat_plain("wing_gray", (0.47, 0.485, 0.505), rough=0.34, **{"Coat Weight": 0.3})
    alu = e2f.mat_plain("bare_metal", (0.70, 0.71, 0.72), rough=0.20, metallic=1.0)
    dark = e2f.mat_plain("seam_dark", (0.09, 0.095, 0.10), rough=0.6)
    white = e2f.mat_plain("tail_white", (0.70, 0.705, 0.71), rough=0.30, **{"Coat Weight": 0.35})
    hot = e2f.mat_plain("exhaust_metal", (0.23, 0.205, 0.185), rough=0.38, metallic=1.0)
    M = [grayp, alu, dark, white, hot]
    w = P.Geo()
    wing(w, [(6.4, 1.2, -1.22, 7.6, 0.145), (5.9, 1.95, -1.16, 7.0, 0.14), (4.0, 5.6, -0.82, 4.95, 0.12), (1.0, 11.4, -0.22, 3.2, 0.11), (-1.75, 16.8, 0.36, 1.62, 0.10),
             (-2.10, 17.25, 0.50, 1.40, 0.10), (-2.50, 17.52, 0.84, 1.22, 0.09), (-3.15, 17.72, 1.55, 0.92, 0.09), (-3.95, 17.90, 2.55, 0.50, 0.08)])
    wing(w, [(-13.0, 0.5, 0.92, 3.7, 0.10), (-16.2, 6.3, 1.45, 1.35, 0.09)])
    weld(w.finish(name + "_wings", col, M, parent=root))
    f = P.Geo()
    # the fin: same section, its span standing up (built lying down, then turned)
    wing(f, [(-7.6, 1.70, 0, 8.7, 0.018), (-9.7, 2.05, 0, 6.8, 0.05), (-11.1, 2.75, 0, 5.4, 0.09), (-16.3, 7.7, 0, 2.0, 0.085)], (3, 1, 2), (1,))
    f.v = [(x, z - 0.0, y) for x, y, z in f.v]
    weld(f.finish(name + "_fin", col, M, parent=root))
    # nacelles, pylons, flap-track fairings
    e = P.Geo()
    fans = []
    for sd in (-1, 1):
        c = Vector((7.1, sd * 5.45, -2.32))
        ax = (-1, 0, 0)
        Y.rev(e, c, ax, [(0.80, 0.84), (0.42, 0.82), (0.16, 0.845), (0.05, 0.885), (0.0, 0.935), (0.03, 0.985), (0.12, 1.035), (0.26, 1.075)], 64, 1, caps=False)
        Y.rev(e, c, ax, [(0.26, 1.075), (0.62, 1.13), (1.2, 1.165), (1.9, 1.14), (2.7, 1.02), (3.35, 0.875), (3.35, 0.850), (2.6, 0.90), (2.0, 0.88)], 64, 3, caps=False)
        Y.rev(e, c, ax, [(2.0, 0.90), (2.0, 0.64), (2.9, 0.63), (3.6, 0.53), (4.25, 0.405), (4.25, 0.375), (3.7, 0.38), (3.7, 0.29), (4.3, 0.24), (4.95, 0.03)], 48, 4, caps=False)
        Y.rev(e, c, ax, [(0.98, 0.86), (0.98, 0.0)], 48, 2, caps=False)
        # pylon: a thin blade from the cowl up into the wing
        prof = [(5.9, -1.22), (4.9, -0.86), (3.9, -0.74), (1.6, -0.95), (1.4, -1.25), (2.6, -1.75), (3.9, -1.62), (5.9, -1.28)]
        Y.slab(e, [(x, c.y + 0.17, z) for x, z in prof], (0, -0.34, 0), 0)
        for yy, xx, zz, L in ((3.6, -0.6, -1.32, 3.0), (7.9, -0.55, -0.80, 2.6), (11.0, -1.55, -0.47, 2.2)):
            rings = [[(xx + L * (0.5 - t), sd * yy + 0.17 * k * math.cos(p), zz + 0.24 * k * math.sin(p) + 0.10 * (t - 0.5)) for p in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
                     for t in np.linspace(0, 1, 14) for k in [max(0.03, math.sin(math.pi * t ** 0.8)) ** 0.7]]
            tube_rings(e, rings, 0)
        fan = P.Geo()
        for k in range(24):
            a0 = 2 * math.pi * k / 24
            vs = []
            for r in (0.24, 0.5, 0.80):
                tw = 0.55 + 0.75 * (r - 0.24)
                for s in (-1, 1):
                    u = s * (0.075 + 0.05 * (r - 0.24))
                    ang = a0 + u * math.sin(tw) / r + 0.18 * (r - 0.24)
                    vs.append((u * math.cos(tw) * 1.4, r * math.cos(ang), r * math.sin(ang)))
            fan.add(vs, [(0, 1, 3, 2), (2, 3, 5, 4)], 0)
        Y.rev(fan, (-0.10, 0, 0), (1, 0, 0), [(0, 0.27), (0.18, 0.24), (0.36, 0.14), (0.46, 0.02)], 32, 1)
        fan.quad((0.20, 0.20, -0.02), (0.31, 0.155, 0.05), (0.32, 0.15, 0.09), (0.21, 0.195, 0.04), 2)
        fo = fan.finish(f"{name}_fan_{'RL'[sd > 0]}", col, [e2f.mat_plain("fan_blade", (0.42, 0.43, 0.45), rough=0.38, metallic=0.6), dark, white], smooth=True, parent=root, recalc=False)
        fo.location = c + Vector((-0.80, 0, 0))
        fans.append(fo)
    e.finish(name + "_engines", col, M, smooth=True, parent=root)
    s = P.Geo()
    for sd, m in ((-1, 0), (1, 1)):                                 # wing-tip lamps, antennas
        s.ball((-2.05, sd * 17.38, 0.62), 0.07, m, 10)
    Y.slab(s, [(9.0, 0.02, 1.98), (8.6, 0.02, 2.36), (8.35, 0.02, 2.36), (8.4, 0.02, 1.98)], (0, -0.04, 0), 2)
    Y.slab(s, [(4.0, 0.02, -1.98), (3.6, 0.02, -2.6), (3.35, 0.02, -2.6), (3.4, 0.02, -1.98)], (0, -0.04, 0), 2)
    s.finish(name + "_bits", col, [e2f.mat_emission("nav_green", (0.05, 1.0, 0.35), 4.0)[0], e2f.mat_emission("nav_red", (1.0, 0.06, 0.04), 4.0)[0], white], parent=root)
    return {"root": root, "fans": fans, "body": o}


# ----------------------------------------------------------------------------- the light plane


_LIGHT = {}


def light_plane(col, name="light_plane", color=(0.42, 0.030, 0.022), at=(0, 0, 0), yaw=0.0, flying=False):
    """A high-wing single, 8 m long, 10.9 m span, on fixed tricycle gear: wheels touch z = 0, the origin is between the
    main wheels. flying: the propeller is a faint disc instead of standing blades."""
    root = e2f.empty(name, at, col)
    root.rotation_euler = (0, 0, yaw)
    key = tuple(color)
    try:
        meshes = _LIGHT.get(key)
        if meshes:
            [m.name for m in meshes]
    except ReferenceError:
        meshes = None
    if not meshes:
        skin = mat_light(name + "_skin", color)
        g = P.Geo()
        #        nose                cowl       screen           cabin              tail cone
        tab = ([0, 0.05, 0.25, 0.7, 1.15, 1.42, 1.62, 1.85, 2.05, 2.4, 3.5, 4.0, 4.8, 6.0, 7.4],
               [1.42, 1.50, 1.60, 1.67, 1.71, 1.75, 1.92, 2.10, 2.18, 2.22, 2.20, 2.08, 1.80, 1.62, 1.50],
               [1.02, 0.94, 0.82, 0.72, 0.67, 0.65, 0.645, 0.64, 0.64, 0.64, 0.68, 0.74, 0.87, 1.05, 1.24],
               [0.26, 0.36, 0.46, 0.53, 0.56, 0.57, 0.575, 0.58, 0.58, 0.58, 0.55, 0.50, 0.38, 0.22, 0.07])
        body(g, tab, lambda q: 2.0 - q, np.concatenate([np.linspace(0, 1.4, 20), np.linspace(1.45, 2.6, 24), np.linspace(2.7, 7.4, 44)]), 72, 3.2)
        parts = [g.finish(name + "_body", col, [skin], smooth=True, angle=50)]
        k = e2f.mat_plain("light_dark", (0.03, 0.03, 0.032), rough=0.6)
        w = P.Geo()
        wing(w, [(0.42, 0.0, 2.24, 1.62, 0.125), (0.42, 2.7, 2.29, 1.62, 0.125), (0.27, 5.1, 2.35, 1.22, 0.115), (0.12, 5.42, 2.37, 0.80, 0.07)], (0, 0, 1))
        wing(w, [(-4.35, 0.0, 1.44, 1.06, 0.09), (-4.62, 1.72, 1.44, 0.74, 0.08)], (0, 0, 1))
        parts.append(weld(w.finish(name + "_wings", col, [skin, k])))
        f = P.Geo()
        wing(f, [(-3.0, 1.45, 0, 2.35, 0.02), (-3.75, 1.72, 0, 1.70, 0.06), (-4.75, 2.82, 0, 0.80, 0.08)], (0, 0, 1), (1,))
        f.v = [(x, z, y) for x, y, z in f.v]
        parts.append(weld(f.finish(name + "_fin", col, [skin, k])))
        b = P.Geo()
        for sd in (-1, 1):
            b.beam((0.02, sd * 0.56, 0.78), (-0.16, sd * 2.45, 2.20), 0.10, 0, h=0.045)        # struts, main gear legs
            b.beam((-0.42, sd * 0.40, 0.70), (-0.46, sd * 1.20, 0.24), 0.13, 0, h=0.035)
            b.tube((-0.46, sd * 1.16, 0.21), (-0.46, sd * 1.32, 0.21), 0.09, 2, 16)
            Y.rev(b, (-0.46, sd * 1.19, 0.21), (0, sd, 0), [(0.0, 0.12), (0.0, 0.18), (0.03, 0.21), (0.11, 0.21), (0.14, 0.18), (0.14, 0.12)], 28, 1)
            Y.rev(b, (2.01, sd * 0.24, 1.38), (1, 0, 0), [(0, 0.10), (0.012, 0.10)], 20, 1)          # cowl air inlets
        b.tube((1.32, 0, 0.72), (1.38, 0, 0.22), 0.035, 2, 12)
        b.tube((1.38, -0.09, 0.20), (1.38, 0.09, 0.20), 0.05, 2, 12)
        Y.rev(b, (1.38, -0.06, 0.175), (0, 1, 0), [(0.0, 0.10), (0.0, 0.15), (0.025, 0.175), (0.095, 0.175), (0.12, 0.15), (0.12, 0.10)], 26, 1)
        b.tube((0.9, 0.22, 0.72), (0.72, 0.24, 0.55), 0.03, 2, 10)
        b.tube((-1.0, 0, 2.22), (-1.15, 0, 2.72), 0.008, 1, 6)
        Y.rev(b, (1.98, 0, 1.24), (1, 0, 0), [(0, 0.17), (0.10, 0.165), (0.24, 0.10), (0.33, 0.02)], 28, 0)
        white = e2f.mat_plain("light_white", (0.68, 0.68, 0.665), rough=0.32, **{"Coat Weight": 0.3})
        parts.append(b.finish(name + "_gear", col, [white, Y.M("rubber"), Y.M("alu")], smooth=True))
        meshes = [p.data for p in parts]
        for p in parts:
            bpy.data.objects.remove(p)
        _LIGHT[key] = meshes
    for i, me in enumerate(meshes):
        o = e2f.link(bpy.data.objects.new(f"{name}_{i}", me), col)
        o.parent = root
    pr = P.Geo()
    if flying:
        pr.add([(0, 0.96 * math.cos(2 * math.pi * k / 48), 0.96 * math.sin(2 * math.pi * k / 48)) for k in range(48)], [tuple(range(48))], 0)
        mats = [mat_disc()]
    else:
        for s in (-1, 1):
            vs = []
            for r, c, tw in ((0.12, 0.045, 0.9), (0.4, 0.075, 0.6), (0.75, 0.065, 0.38), (0.95, 0.03, 0.3)):
                for q in (-1, 1):
                    vs += [(q * c * math.sin(tw) + 0.008, s * q * c * math.cos(tw), s * r), (q * c * math.sin(tw) - 0.008, s * q * c * math.cos(tw), s * r)]
            fs = []
            for i in range(3):
                a, n = i * 4, (i + 1) * 4
                fs += [(a, a + 2, n + 2, n), (a + 1, a + 3, n + 3, n + 1), (a, a + 1, n + 1, n), (a + 2, a + 3, n + 3, n + 2)]
            fs.append((12, 14, 15, 13))
            pr.add(vs, fs, 0)
        mats = [e2f.mat_plain("prop_metal", (0.09, 0.09, 0.095), rough=0.4)]
    prop = pr.finish(name + "_prop", col, mats, parent=root, shadow=not flying)
    prop.location = (2.09, 0, 1.24)
    return {"root": root, "prop": prop}


# ----------------------------------------------------------------------------- ground materials


RW = (450.0, 11.5)         # half length and half width of the runway


def mat_airfield(name="airfield_ground"):
    """Farm country round a mown airfield: Y.mat_fields outside, short striped grass inside the boundary."""
    mat = Y.mat_fields(name, near=1.0)
    nd = e2f.Nodes(mat.node_tree)
    bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    old = bsdf.inputs["Base Color"].links[0].from_socket
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    b, f, a = nd.noise(0.11, 6.0, 0.66, co), nd.noise(2.2, 6.0, 0.75, co), nd.noise(0.016, 5.0, 0.6, co)
    g = nd.mix(smooth(nd, b, 0.32, 0.68), rgba(0.070, 0.105, 0.030), rgba(0.155, 0.160, 0.062))
    g = nd.mix(nd.math("MULTIPLY", smooth(nd, a, 0.45, 0.66), 0.5), g, rgba(0.215, 0.190, 0.090))
    mow = nd.math("GREATER_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", s["Y"], nd.math("MULTIPLY", a, 3.0)), 9.0)), 0.5)
    g = nd.mix(nd.math("MULTIPLY", mow, 0.22), g, rgba(0.045, 0.080, 0.020))
    g = nd.mix(nd.math("MULTIPLY", smooth(nd, f, 0.45, 0.72), 0.45), g, rgba(0.035, 0.050, 0.016))
    j = nd.math("MULTIPLY", nd.math("SUBTRACT", b, 0.5), 7.0)
    ax, ay = nd.math("ADD", nd.math("ABSOLUTE", s["X"]), j), nd.math("ADD", nd.math("ABSOLUTE", nd.math("SUBTRACT", s["Y"], 55.0)), j)
    inside = nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, smooth(nd, ax, 536.0, 540.0)), nd.math("SUBTRACT", 1.0, smooth(nd, ay, 146.0, 150.0)))
    nd.set(bsdf, "Base Color", nd.mix(inside, old, g))
    return mat


def mat_tarmac(name="tarmac", runway=False):
    """Worn asphalt with sealed cracks and patches; on the runway, tire marks where airplanes touch down."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    big, mid, fine = nd.noise(0.03, 6.0, 0.6, co), nd.noise(0.5, 6.0, 0.65, co), nd.noise(24.0, 4.0, 0.75, co)
    c = nd.mix(big, gray(0.060), rgba(0.128, 0.126, 0.120))
    c = nd.mix(nd.math("MULTIPLY", mid, 0.35), c, gray(0.050))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.5, 0.75), 0.35), c, gray(0.19))
    joint = _any(nd, nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", s["Y"], 5.75)), 0.012), nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", s["X"], nd.math("MULTIPLY", mid, 0.7)), 37.0)), 0.0028))
    vo = nd.new("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", inputs={"Scale": 0.16})
    wob = nd.new("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nd.l.new(nd.noise(0.5, 5.0, 0.6, co, out="Color"), wob.inputs[0])
    wob.inputs[1].default_value = (3.0, 3.0, 3.0)
    nd.l.new(co, wob.inputs[2])
    nd.l.new(wob.outputs[0], vo.inputs["Vector"])
    crack = nd.math("MULTIPLY", nd.math("LESS_THAN", vo.outputs["Distance"], 0.007), smooth(nd, nd.noise(0.05, 3.0, 0.5, co), 0.45, 0.55))
    c = nd.mix(nd.math("MULTIPLY", _any(nd, joint, crack), 0.75), c, gray(0.020))
    if runway:
        ax, ay = nd.math("ABSOLUTE", s["X"]), nd.math("ABSOLUTE", s["Y"])
        st = nd.noise(1.0, 4.0, 0.6, P._map(nd, co, (0.012, 2.2, 1.0)))
        zone = nd.math("MULTIPLY", _all(nd, smooth(nd, ax, 235.0, 330.0), nd.math("SUBTRACT", 1.0, smooth(nd, ax, 375.0, 415.0))), nd.math("SUBTRACT", 1.0, smooth(nd, ay, 1.5, 5.0)))
        c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", zone, smooth(nd, st, 0.36, 0.62)), 0.75), c, gray(0.016))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.70, nd.math("MULTIPLY", fine, 0.2)))
    nd.set(bsdf, "Normal", nd.bump(fine, strength=0.3, distance=0.01))
    return Y.add_air(mat)


def mat_marking(name="runway_paint", c=0.62):
    mat, nd, bsdf = e2f.material(name, Roughness=0.75)
    co = e2f.object_coords(nd)
    n, m = nd.noise(1.8, 7.0, 0.72, co), nd.noise(0.07, 4.0, 0.6, co)
    worn = smooth(nd, nd.math("ADD", n, nd.math("MULTIPLY", nd.math("SUBTRACT", m, 0.5), 0.5)), 0.56, 0.70)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", worn, 0.7), gray(c), gray(0.14)))
    return Y.add_air(mat)


def ground_text(col, body_, size, loc, yaw, mat):
    """Letters painted on the ground, read by someone looking along +X turned by yaw."""
    o = e2f.text("rw_" + body_, body_, size, loc, 0, col, mat, extrude=0.0)
    o.data.bevel_depth = 0
    o.rotation_euler = (0, 0, yaw - math.pi / 2)
    o.scale = (0.62, 1.0, 1.0)
    return o


def runway(col):
    L, W = RW
    asp, tw, mk, yel = mat_tarmac("runway_asphalt", True), mat_tarmac("taxi_asphalt"), mat_marking(), mat_marking("taxi_paint", 0.45)
    next(n for n in yel.node_tree.nodes if n.type == "MIX" and not n.inputs["A"].is_linked).inputs["A"].default_value = (0.55, 0.36, 0.03, 1)
    for n in yel.node_tree.nodes:
        if n.type == "MIX":
            for q in n.inputs:
                if q.type == "RGBA" and not q.is_linked and abs(q.default_value[0] - 0.45) < 1e-3:
                    q.default_value = (0.55, 0.34, 0.03, 1)
    g = P.Geo()
    for i in range(18):
        a, b = -L - 12 + (2 * L + 24) * i / 18, -L - 12 + (2 * L + 24) * (i + 1) / 18
        g.quad((a, -W, 0.03), (b, -W, 0.03), (b, W, 0.03), (a, W, 0.03))
    g.finish("runway", col, [asp], recalc=False)
    g = P.Geo()
    q = lambda x0, y0, x1, y1, z=0.026, m=0: g.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), m)
    q(112, W - 0.5, 124, 70)                                       # the taxiway, with its fillets, and the apron
    for sx, x in ((-1, 112), (1, 124)):
        for y0, dy in ((W - 0.5, 1), (70.0, -1)):
            arc = [(x + sx * 12 * (1 - math.sin(t)), y0 + dy * 12 * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 9)]
            g.add([(x, y0, 0.024)] + [(px, py, 0.024) for px, py in arc], [tuple(range(10)) if sx * dy < 0 else tuple(range(10))[::-1]], 0)
    q(40, 70, 236, 122)
    q(56, 122, 100, 131)
    q(116, 122, 160, 131)
    g.finish("taxiway", col, [tw], recalc=True)
    g = P.Geo()
    z = 0.055
    r = lambda x0, y0, x1, y1, m=0: g.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), m)
    for sy in (-1, 1):
        r(-L, sy * (W - 0.75) - 0.35, L, sy * (W - 0.75) + 0.35)
    for sx in (-1, 1):
        for k in range(4):
            for sy in (-1, 1):
                y = sy * (1.6 + 2.4 * k)
                a, b = sorted((sx * (L - 4), sx * (L - 34)))
                r(a, y - 0.75, b, y + 0.75)
        a, b = sorted((sx * (L - 150), sx * (L - 180)))
        for sy in (-1, 1):
            r(a, sy * 5.0 - 1.5, b, sy * 5.0 + 1.5)
    x = -L + 74
    while x < L - 90:
        r(x, -0.28, x + 28, 0.28)
        x += 48
    r(117.9, W - 0.4, 118.1, 96, 1)
    r(56, 95.9, 222, 96.1, 1)
    for k in range(2):
        r(112.3, 34 + k * 0.6, 123.7, 34.25 + k * 0.6, 1)
    g.finish("markings", col, [mk, yel], recalc=False)
    ground_text(col, "08", 15, (-L + 44, 0, z), 0.0, mk)
    ground_text(col, "26", 15, (L - 44, 0, z), math.pi, mk)
    # edge lamps and threshold lamps
    g = P.Geo()
    lamp = lambda x, y, m: (g.tube((x, y, 0), (x, y, 0.30), 0.05, 0, 8), Y.rev(g, (x, y, 0.30), (0, 0, 1), [(0, 0.09), (0.05, 0.10), (0.16, 0.08), (0.22, 0.02)], 12, m))
    for i in range(16):
        x = -L + 2 * L * i / 15
        for sy in (-1, 1):
            lamp(x, sy * (W + 1.6), 1)
    for sx in (-1, 1):
        for k in range(8):
            lamp(sx * (L + 2.5), (k - 3.5) * 2.9, 2)
    g.finish("runway_lamps", col, [Y.M("yellow"), e2f.mat_emission("edge_lamp", (1.0, 0.86, 0.62), 3.0)[0], e2f.mat_emission("threshold_lamp", (0.10, 1.0, 0.42), 2.5)[0]], smooth=True)


# ----------------------------------------------------------------------------- airfield buildings and furniture


def hangar(col, name, x, y, w=36.0, d=30.0, h=6.6, rise=3.6, color=(0.42, 0.45, 0.47), open_=0.35):
    """A steel hangar with its doors toward -Y, one leaf slid aside: a dark, real interior behind it."""
    root = e2f.empty(name, (x, y, 0), col)
    g = P.Geo()
    n = 12
    rf = [(w / 2 * (1 - 2 * i / n), h + rise * (1 - (1 - 2 * i / n) ** 2) ** 0.8) for i in range(n + 1)]
    for (xa, za), (xb, zb) in zip(rf, rf[1:]):                       # roof skin, inside and out
        g.quad((xa, -d / 2 - 0.5, za), (xa, d / 2 + 0.3, za), (xb, d / 2 + 0.3, zb), (xb, -d / 2 - 0.5, zb), 1)
        g.quad((xa, -d / 2 - 0.5, za - 0.18), (xa, d / 2 + 0.3, za - 0.18), (xb, d / 2 + 0.3, zb - 0.18), (xb, -d / 2 - 0.5, zb - 0.18), 2)
        g.quad((xa, -d / 2 - 0.5, za - 0.18), (xa, -d / 2 - 0.5, za), (xb, -d / 2 - 0.5, zb), (xb, -d / 2 - 0.5, zb - 0.18), 2)
    for s in (-1, 1):
        g.box((s * w / 2, 0, h / 2), (0.16, d, h), 0)
    gable = [(px, pz - 0.18) for px, pz in rf]
    dh = 5.7
    for yy, z0 in ((-d / 2, dh), (d / 2, 0.0)):
        g.add([(w / 2, yy, z0)] + [(px, yy, pz) for px, pz in gable] + [(-w / 2, yy, z0)], [tuple(range(n + 3))], 0)
    k = 6                                                             # door leaves on two tracks
    lw = (w - 1.2) / k
    for i in range(k):
        xx = -w / 2 + 0.6 + lw * (i + 0.5)
        yy = -d / 2 - 0.12 - 0.14 * (i % 2)
        if i in (2, 3) and open_ > 0:
            xx += (-1 if i == 2 else 1) * lw * min(0.96, open_ * 2.7)
            yy -= 0.28
        g.box((xx, yy, dh / 2), (lw + 0.05, 0.09, dh), 3)
        for s in (-1, 1):
            g.box((xx + s * lw / 2, yy - 0.05, dh / 2), (0.10, 0.05, dh), 2)
        g.box((xx, yy - 0.05, dh * 0.72), (lw * 0.62, 0.05, 0.75), 4)
    g.box((0, -d / 2 - 0.30, dh + 0.10), (w + 0.2, 0.55, 0.30), 2)
    g.box((0, 0, 0.05), (w, d, 0.10), 5)
    for s in (-1, 1):
        g.box((s * (w / 2 + 0.05), -d / 2, h / 2), (0.28, 0.28, h), 2)
        g.box((s * w * 0.30, -d / 2 - 0.55, dh + 0.62), (0.42, 0.42, 0.22), 2)
    sid = P.mat_siding(name + "_siding", color, rib=14.0)
    roof = P.mat_siding(name + "_roof", tuple(c * 0.75 for c in color), rib=9.0)
    g.finish(name + "_shell", col, [sid, roof, e2f.mat_plain(name + "_trim", (0.10, 0.11, 0.12), rough=0.6), P.mat_siding(name + "_doors", tuple(min(0.6, c * 1.2) for c in color), rib=22.0),
                                   Y.M("glass"), Y.M("conc")], parent=root)
    return root


def clubhouse(col, x, y):
    g = P.Geo()
    g.box((x, y, 0.1), (16.6, 8.6, 0.3), 3)
    g.box((x, y, 1.75), (16, 8, 3.1), 0)
    g.add([(x - 8.6, y - 4.7, 3.2), (x + 8.6, y - 4.7, 3.2), (x + 8.6, y + 4.7, 3.2), (x - 8.6, y + 4.7, 3.2), (x - 8.6, y, 5.0), (x + 8.6, y, 5.0)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)], 1)
    for k in range(5):
        xx = x - 6.2 + k * 3.1
        if k == 2:
            g.box((xx, y - 4.02, 1.3), (1.1, 0.08, 2.2), 1)
            continue
        g.box((xx, y - 4.02, 1.9), (2.1, 0.08, 1.35), 2)
        g.box((xx, y - 4.0, 1.9), (2.3, 0.10, 1.55), 4)
    g.finish("clubhouse", col, [P.mat_siding("club_wall", (0.50, 0.47, 0.40), 18.0), e2f.mat_plain("club_roof", (0.11, 0.055, 0.042), rough=0.85), Y.M("glass"), Y.M("conc"), e2f.mat_plain("club_trim", (0.6, 0.6, 0.58), rough=0.5)], recalc=True)
    # the fuel tank on its cradles
    t = P.Geo()
    fx, fy = x + 34, y - 1
    t.box((fx, fy, 0.15), (9, 4.4, 0.4), 1)
    Y.rev(t, (fx - 3.4, fy, 1.75), (1, 0, 0), [(-0.25, 0.4), (-0.15, 0.9), (0.0, 1.1), (6.8, 1.1), (6.95, 0.9), (7.05, 0.4)], 32, 0)
    for dx in (-2.2, 2.2):
        t.box((fx + dx, fy, 0.65), (0.4, 1.7, 0.9), 1)
    t.box((fx + 2.8, fy - 1.9, 1.05), (0.8, 0.5, 1.5), 2)
    t.finish("fuel_tank", col, [e2f.mat_plain("tank_white", (0.62, 0.62, 0.60), rough=0.4), Y.M("conc"), e2f.mat_plain("pump_red", (0.30, 0.03, 0.02), rough=0.45)], smooth=True)


def windsock(col, x, y, name="windsock"):
    """A windsock on its pole inside a painted ring; the sock is its own object (turn root, z, to swing it)."""
    g = P.Geo()
    g.tube((x, y, 0), (x, y, 6.0), 0.07, 0, 14, r2=0.045)
    g.box((x, y, 0.1), (0.8, 0.8, 0.3), 1)
    g.ring((x, y), 6.6, 7.5, 0.02, 0.05, 2, 64)
    g.finish(name + "_pole", col, [Y.M("galv"), Y.M("conc"), e2f.mat_plain("ring_white", (0.55, 0.55, 0.53), rough=0.8)], smooth=True)
    root = e2f.empty(name, (x, y, 5.9), col)
    root.rotation_euler = (0, 0, math.radians(202))
    s = P.Geo()
    rings = []
    m, n = 41, 28
    for i in range(m):
        t = i / (m - 1)
        r = 0.46 - 0.24 * t
        cx, cz = 0.12 + 3.5 * t, -0.95 * t ** 1.7 + 0.05 * math.sin(9 * t)
        rings.append([(cx, r * math.cos(a) * (1 + 0.05 * math.sin(3 * a + 11 * t) * t), cz + r * math.sin(a) * (1 - 0.10 * t)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    s.v = [p for r in rings for p in r]
    s.f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)]
    s.m = [(i * 5 // (m - 1)) % 2 for i in range(m - 1) for _ in range(n)]
    cloth = [e2f.mat_plain("sock_orange", (0.72, 0.17, 0.015), rough=0.85), e2f.mat_plain("sock_white", (0.66, 0.65, 0.62), rough=0.85)]
    s.finish(name + "_sock", col, cloth, smooth=True, parent=root, recalc=False)
    h = P.Geo()
    h.ring((0, 0), 0.45, 0.49, -0.02, 0.02, 0, 32)
    h.v = [(0.12 + b * 0, a, c0) for (a, c0, b) in h.v]
    h.tube((0, 0, -0.5), (0, 0, 0.5), 0.03, 0, 8)
    h.finish(name + "_hoop", col, [Y.M("galv")], parent=root)
    return root


def tarmac_bits(col):
    """Tie-down ropes' anchors, cones by the apron edge."""
    g = P.Geo()
    for i in range(7):
        x = 60 + i * 26
        Y.rev(g, (x, 72.0, 0.03), (0, 0, 1), [(0, 0.20), (0.03, 0.20), (0.03, 0.14), (0.50, 0.03)], 16, 0)
    g.finish("cones", col, [e2f.mat_plain("cone_orange", (0.60, 0.12, 0.015), rough=0.6)], smooth=True)


# ----------------------------------------------------------------------------- the beacon and the radar


def beacon(col, name="beacon"):
    """A radio beacon site: a round white hut under a wide flat disk roof, a white cone antenna in the middle of it and
    a ring of small domed antennas; disk top z 4.3, radius 9, cone tip z 9.7."""
    root = e2f.empty(name, (0, 0, 0), col)
    white, steel, conc, dark, roof, glass = range(6)
    g = P.Geo()
    Y.rev(g, (0, 0, -0.1), (0, 0, 1), [(0, 5.4), (0.28, 5.4), (0.32, 5.35), (0.32, 0)], 72, conc)
    Y.rev(g, (0, 0, 0.2), (0, 0, 1), [(0, 4.3), (3.6, 4.3)], 72, white, caps=False)
    for z in (0.30, 3.72):
        Y.rev(g, (0, 0, z), (0, 0, 1), [(0, 4.3), (0, 4.38), (0.14, 4.38), (0.14, 4.3)], 72, steel, caps=False)
    for k in range(24):                                              # panel battens on the wall
        a = 2 * math.pi * k / 24
        g.box((4.32 * math.cos(a), 4.32 * math.sin(a), 2.0), (0.07, 0.07, 3.4), white, a)
    Y.rev(g, (0, 0, 3.92), (0, 0, 1), [(0, 4.4), (0.02, 8.9), (0.06, 9.0), (0.34, 9.0), (0.38, 8.95), (0.40, 0)], 96, roof)
    for k in range(36):                                              # ribs under the disk, props to the ground
        a = 2 * math.pi * k / 36
        c, s = math.cos(a), math.sin(a)
        g.beam((4.35 * c, 4.35 * s, 3.80), (8.85 * c, 8.85 * s, 3.88), 0.07, steel, h=0.16)
        if k % 3 == 0:
            g.tube((8.3 * c, 8.3 * s, 0), (8.3 * c, 8.3 * s, 3.85), 0.06, steel, 10)
            g.box((8.3 * c, 8.3 * s, 0.05), (0.5, 0.5, 0.22), conc, a)
            g.beam((8.3 * c, 8.3 * s, 2.7), (6.8 * c, 6.8 * s, 3.80), 0.05, steel)
    Y.rev(g, (0, 0, 4.32), (0, 0, 1), [(0, 1.75), (0.35, 1.75), (0.40, 1.68), (4.2, 0.52), (4.75, 0.40), (5.1, 0.24), (5.28, 0.03)], 64, white)
    for z in (1.6, 2.9):
        r = 1.68 - (z - 0.4) * 0.305
        Y.rev(g, (0, 0, 4.32 + z), (0, 0, 1), [(0, r), (0, r + 0.02), (0.05, r + 0.005), (0.05, r - 0.02)], 64, steel, caps=False)
    for k in range(24):                                              # the ring of small antennas
        a = 2 * math.pi * k / 24 + 0.13
        p = (7.3 * math.cos(a), 7.3 * math.sin(a))
        g.tube((*p, 4.3), (*p, 4.72), 0.07, steel, 8)
        Y.rev(g, (*p, 4.72), (0, 0, 1), [(0, 0.20), (0.05, 0.27), (0.42, 0.27), (0.60, 0.20), (0.70, 0.05)], 20, white)
    g.tube((0, 0, 9.55), (0, 0, 10.3), 0.02, steel, 6)
    # door, steps, lamp, air conditioner (toward the camera, -Y and a little left)
    a = math.radians(-112)
    c, s = math.cos(a), math.sin(a)
    f = lambda r, t: (r * c - t * s, r * s + t * c)
    for r, wd, h0, h1, m in ((4.36, 1.25, 0.22, 2.55, steel), (4.40, 1.05, 0.30, 2.45, roof)):
        g.box((*f(r, 0), (h0 + h1) / 2), (0.12, wd, h1 - h0), m, a)
    g.box((*f(4.48, 0.38), 1.35), (0.05, 0.05, 0.18), dark, a)
    g.box((*f(4.45, 0), 1.95), (0.05, 0.42, 0.42), glass, a)
    for k in range(2):
        g.box((*f(5.75 + 0.35 * k, 0), 0.12 - 0.08 * k), (0.4, 1.6, 0.22), conc, a)
    g.box((*f(4.5, 0), 2.85), (0.30, 0.32, 0.14), dark, a)
    g.box((*f(4.75, 1.9), 1.55), (0.75, 1.05, 0.95), steel, a)
    for k in range(6):
        g.box((*f(5.13, 1.9), 1.22 + k * 0.13), (0.02, 0.85, 0.05), dark, a)
    g.pipe([(*f(4.4, -1.5), 0.2), (*f(4.4, -1.5), 3.7)], 0.05, steel, 8)
    wh = P.mat_steel("beacon_white", (0.66, 0.665, 0.65), rough=0.45, metallic=0.0, rust=0.10)
    rf = P.mat_steel("beacon_roof", (0.52, 0.53, 0.53), rough=0.55, metallic=0.1, rust=0.22)
    g.finish(name + "_hut", col, [wh, Y.M("galv"), Y.M("conc"), Y.M("black"), rf, Y.M("glass")], smooth=True, parent=root, angle=35)
    return root


def radar(col, at=(46.0, 34.0), name="radar", h=15.0):
    """A radar tower: a lattice tower, a railed deck, and the turning dish; returns the dish's empty (spin its z)."""
    x, y = at
    g = P.Geo()
    Y.lat_mast(g, x, y, 0.3, h, 5.6, 4.2, 2.9, 0.17, 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((x + sx * 2.8, y + sy * 2.8, 0.2), (1.1, 1.1, 0.7), 1)
    g.box((x, y, h + 0.12), (6.6, 6.6, 0.24), 0)
    q = 3.2
    g.rail([(x - q, y - q, h + 0.24), (x + q, y - q, h + 0.24), (x + q, y + q, h + 0.24), (x - q, y + q, h + 0.24), (x - q, y - q, h + 0.24)], 2, post=1.6)
    g.box((x + 1.9, y + 1.6, h + 1.1), (1.5, 1.8, 1.8), 3)
    Y.rev(g, (x, y, h + 0.24), (0, 0, 1), [(0, 1.0), (0.25, 1.0), (0.35, 0.72), (1.7, 0.60), (1.75, 0.85), (2.0, 0.85)], 40, 3)
    for k in range(int(h / 0.32)):                                   # the ladder, in a cage
        g.beam((x - 0.25, y - 2.75 + 0.7 * k * 0.32 / h, 0.6 + k * 0.32), (x + 0.25, y - 2.75 + 0.7 * k * 0.32 / h, 0.6 + k * 0.32), 0.035, 2)
    for s in (-1, 1):
        g.beam((x + s * 0.27, y - 2.78, 0.3), (x + s * 0.27, y - 2.08, h + 1.2), 0.05, 2)
    g.box((x - 6.8, y + 1, 1.6), (5.0, 3.4, 3.0), 3)                # equipment shelter
    g.box((x - 6.8, y + 1, 3.15), (5.3, 3.7, 0.14), 0)
    g.box((x - 6.8, y + 1, 0.06), (5.6, 4.0, 0.24), 1)
    g.box((x - 7.6, y - 0.72, 1.3), (0.95, 0.06, 2.0), 0)
    g.box((x - 5.6, y - 0.76, 2.0), (0.9, 0.12, 0.7), 2)
    cab = P.mat_steel("radar_cabinet", (0.58, 0.585, 0.57), rough=0.45, metallic=0.0, rust=0.12)
    g.finish(name + "_tower", col, [Y.M("galv"), Y.M("conc"), Y.M("galv"), cab], smooth=True, angle=35)
    dish = e2f.empty(name + "_dish", (x, y, h + 2.24), col)
    d = P.Geo()
    # the reflector: a curved grille of horizontal rods on ribs, 9 m wide, 4.6 m high, facing +X
    F = 3.4
    sx = lambda yy, zz: (yy * yy + zz * zz) / (4 * F) - 1.0
    W, H = 4.5, 2.3
    nz, ny = 34, 30
    for i in range(nz + 1):
        zz = -H + 2 * H * i / nz
        lim = W * math.sqrt(max(0.05, 1 - (abs(zz) / (H * 1.12)) ** 2.6))
        ys = np.linspace(-lim, lim, ny + 1)
        for a, b in zip(ys, ys[1:]):
            d.beam((sx(a, zz), a, zz + 2.7), (sx(b, zz), b, zz + 2.7), 0.075 if i not in (0, nz) else 0.12, 0, h=0.05)
    for k in range(11):
        yy = -4.2 + 0.84 * k
        lim = H * min(1.0, 1.12 * (max(0.0, 1 - (abs(yy) / W) ** 2)) ** (1 / 2.6))
        zs = np.linspace(-lim, lim, 13)
        for a, b in zip(zs, zs[1:]):
            d.beam((sx(yy, a) - 0.06, yy, a + 2.7), (sx(yy, b) - 0.06, yy, b + 2.7), 0.09, 1, h=0.14)
    for yy in (-2.6, 0.0, 2.6):                                      # the back truss
        d.beam((-1.6, yy, 1.2), (-1.6, yy, 4.2), 0.10, 1)
        for zz in (1.2, 2.7, 4.2):
            d.beam((-1.6, yy, zz), (sx(yy, zz - 2.7) - 0.1, yy, zz), 0.08, 1)
    for zz in (1.2, 2.7, 4.2):
        d.beam((-1.6, -2.6, zz), (-1.6, 2.6, zz), 0.10, 1)
    for s in (-1, 1):
        d.beam((-1.6, s * 2.6, 1.2), (-0.2, s * 0.5, 0.1), 0.14, 1)
        d.beam((-1.6, s * 2.6, 4.2), (-1.6, 0, 1.2), 0.07, 1)
        d.beam((0.2, s * 0.35, 0.15), (F - 1.15, s * 0.10, 1.75), 0.11, 1)
    d.box((0, 0, 0.06), (1.7, 1.5, 0.22), 1)
    d.beam((-1.6, 0, 1.2), (-0.4, 0, 0.1), 0.16, 1)
    Y.slab(d, [(F - 1.15, -0.26, 1.72), (F - 1.15, 0.26, 1.72), (F - 1.35, 0.42, 2.45), (F - 1.35, -0.42, 2.45)], (0.35, 0, 0.1), 2)
    d.box((-0.5, 0, 5.35), (0.34, 7.6, 0.42), 2)                      # the flat bar antenna on top
    for s in (-2.2, 2.2):
        d.beam((-0.6, s, 5.15), (sx(s, 2.0) - 0.05, s, 4.75), 0.08, 1)
    red = P.mat_steel("radar_mesh", (0.44, 0.12, 0.035), rough=0.5, metallic=0.1, rust=0.25)
    d.finish(name + "_reflector", col, [red, P.mat_steel("radar_frame", (0.46, 0.13, 0.04), rough=0.5, metallic=0.1, rust=0.25), cab], parent=dish)
    return dish


def small_mast(col, name="mast"):
    """The small beacon mast: an 11 m lattice mast with a white dome antenna on top, its cabinet and a fence of posts."""
    root = e2f.empty(name, (0, 0, 0), col)
    g = P.Geo()
    Y.lat_mast(g, 0, 0, 0.35, 10.0, 0.95, 0.55, 0.85, 0.075, 0)
    g.box((0, 0, 0.15), (2.0, 2.0, 0.5), 1)
    g.box((0, 0, 10.03), (0.9, 0.9, 0.08), 0)
    Y.rev(g, (0, 0, 10.07), (0, 0, 1), [(0, 0.30), (0.12, 0.34), (2.1, 0.34), (2.35, 0.27), (2.5, 0.08)], 32, 2)
    g.ball((0, 0, 12.72), 0.13, 4, 14)
    g.box((2.6, 0.2, 1.25), (1.9, 1.4, 2.0), 2)
    g.box((2.6, 0.2, 2.32), (2.15, 1.65, 0.12), 2)
    g.box((2.6, 0.2, 0.1), (2.5, 2.0, 0.4), 1)
    g.box((2.6, -0.52, 1.25), (0.9, 0.05, 1.7), 5)
    g.box((2.95, -0.56, 1.3), (0.05, 0.05, 0.16), 3)
    g.pipe([(1.7, 0.2, 0.7), (0.55, 0.1, 0.7), (0.4, 0.1, 9.8)], 0.035, 3, 8)
    wh = P.mat_steel("mast_white", (0.66, 0.665, 0.65), rough=0.45, metallic=0.0, rust=0.06)
    red = P.mat_steel("mast_red", (0.52, 0.055, 0.025), rough=0.5, metallic=0.0, rust=0.08, bands=1.45)
    g.finish(name + "_body", col, [red, Y.M("conc"), wh, Y.M("black"), e2f.mat_emission("mast_lamp", (1.0, 0.08, 0.04), 5.0)[0], Y.M("galv")], smooth=True, parent=root, angle=35)
    return root


# ----------------------------------------------------------------------------- signals


def value(nd, name, v=0.0):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def _see_through(mat, nd, alpha, color, strength):
    """Adds light over whatever is behind; seen by the camera only (lights nothing, casts nothing)."""
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*color) if isinstance(color, tuple) else color, "Strength": strength})
    mx = nd.new("ShaderNodeMixShader")
    a = nd.math("MULTIPLY", alpha, nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"], clamp=True)
    nd.l.new(a, mx.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"


def mat_rings(name, prefix, color, reach, spacing, axis="R", width=0.13, alpha=0.8, start=2.0, strength=1.5, fill=0.010):
    """Soft rings moving outward. Value nodes <prefix>_on (0..1) and <prefix>_phase (1 = one spacing farther).
    axis R = distance from the object's origin, H = distance along the ground."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    on, ph = value(nd, prefix + "_on", 1.0), value(nd, prefix + "_phase", 0.0)
    s = P._sep(nd, e2f.object_coords(nd))
    q = nd.math("ADD", nd.math("POWER", s["X"], 2.0), nd.math("POWER", s["Y"], 2.0))
    if axis == "R":
        q = nd.math("ADD", q, nd.math("POWER", s["Z"], 2.0))
    r = nd.math("SQRT", q)
    t = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("SUBTRACT", nd.math("DIVIDE", r, spacing), ph)), 0.5))
    band = nd.math("SUBTRACT", 1.0, smooth(nd, t, 0.0, width))
    far = nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, smooth(nd, r, reach * 0.35, reach)), smooth(nd, r, start, start * 2))
    a = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("ADD", nd.math("MULTIPLY", band, alpha), fill), far), on)
    _see_through(mat, nd, a, color, strength)
    return mat


def cone_shell(name, col, mat, h0, h1, r0, r1, power=1.0, n=96, m=24, parent=None):
    """An open bowl standing on its tip: radius r0 at height h0 to r1 at h1."""
    g = P.Geo()
    for i in range(m + 1):
        t = i / m
        r, z = r0 + (r1 - r0) * t ** power, h0 + (h1 - h0) * t
        g.v += [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    g.f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m) for k in range(n)]
    g.m = [0] * len(g.f)
    o = g.finish(name, col, [mat], smooth=True, recalc=False, parent=parent, shadow=False)
    return o


def fan_shell(name, col, mat, length, half_deg, up_deg, parent):
    """The radar's beam: a thin upright fan along +X, as two crossed sheets."""
    g = P.Geo()
    n, m = 24, 10
    for sheet in range(2):
        b = len(g.v)
        for i in range(n + 1):
            r = 3.0 + (length - 3.0) * i / n
            for j in range(m + 1):
                f = 2 * j / m - 1
                if sheet == 0:
                    el, az = math.radians(up_deg * (f + 1) / 2 + 4), 0.0
                else:
                    el, az = math.radians(up_deg * 0.5 + 4), math.radians(half_deg) * f
                g.v.append((r * math.cos(el) * math.cos(az), r * math.cos(el) * math.sin(az), r * math.sin(el)))
        fs = [(b + i * (m + 1) + j, b + (i + 1) * (m + 1) + j, b + (i + 1) * (m + 1) + j + 1, b + i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
        g.f += fs
        g.m += [0] * len(fs)
    return g.finish(name, col, [mat], smooth=True, recalc=False, parent=parent, shadow=False)


def mat_gate(name="gate_light"):
    """The light gates. path_on lights them (0..1), path_bad turns them from green-white to red and makes them flicker,
    each at its own beat (path_beat moves the flicker: key it linearly, 1 = one beat)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    on, bad, beat = value(nd, "path_on", 1.0), value(nd, "path_bad", 0.0), value(nd, "path_beat", 0.0)
    rnd = nd.new("ShaderNodeObjectInfo").outputs["Random"]
    nz = nd.new("ShaderNodeTexNoise", noise_dimensions="1D", inputs={"Scale": 1.0, "Detail": 1.0})
    nd.l.new(nd.math("ADD", nd.math("MULTIPLY", rnd, 71.0), beat), nz.inputs["W"])
    fl = smooth(nd, nz.outputs[0], 0.38, 0.62)
    k = nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", bad, nd.math("SUBTRACT", 1.0, nd.math("ADD", 0.12, nd.math("MULTIPLY", fl, 0.88)))))
    c = nd.mix(bad, rgba(0.16, 1.0, 0.55), rgba(1.0, 0.10, 0.035))
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    em = nd.new("ShaderNodeEmission")
    nd.l.new(c, em.inputs["Color"])
    nd.l.new(nd.math("MULTIPLY", nd.math("MULTIPLY", on, k), 1.9), em.inputs["Strength"])
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("MULTIPLY", on, nd.math("ADD", 0.25, nd.math("MULTIPLY", k, 0.75)), clamp=True), mx.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat


def gate_mesh(name, mat, w=30.0, h=17.0, r=0.32, gap=90.0, slope=0.07, beads=5):
    """One gate: a rounded frame square to the path, and the row of short dashes that leads to the next gate."""
    g = P.Geo()
    c, pts = 4.0, []
    for cx, cz, a0 in ((w / 2 - c, h / 2 - c, 0), (-w / 2 + c, h / 2 - c, 90), (-w / 2 + c, -h / 2 + c, 180), (w / 2 - c, -h / 2 + c, 270)):
        for k in range(7):
            a = math.radians(a0 + 15 * k)
            pts.append(Vector((0, cx + c * math.cos(a), cz + c * math.sin(a))))
    for a, b in zip(pts, pts[1:] + pts[:1]):
        g.tube(a, b, r, 0, 8, caps=False)
    for k in range(beads):
        x = gap * (k + 0.5) / beads
        g.beam((x - 3.2, 0, -slope * (x - 3.2)), (x + 3.2, 0, -slope * (x + 3.2)), 0.55, 0, h=0.16)
    o = g.finish(name, None, [mat], recalc=False, shadow=False)
    me = o.data
    bpy.data.objects.remove(o)
    return me


# ----------------------------------------------------------------------------- clouds


def _billow(x, y, seed):
    """Round domes packed over the plane (1 at a dome's top, 0 in the creases)."""
    ix, iy = np.floor(x), np.floor(y)
    best = np.full(x.shape, 9.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy
            h1 = np.modf(np.abs(np.sin(cx * 127.1 + cy * 311.7 + seed * 17.3)) * 43758.5453)[0]
            h2 = np.modf(np.abs(np.sin(cx * 269.5 + cy * 183.3 + seed * 29.1)) * 43758.5453)[0]
            h3 = np.modf(np.abs(np.sin(cx * 419.2 + cy * 371.9 + seed * 41.7)) * 43758.5453)[0]
            d2 = (cx + 0.1 + 0.8 * h1 - x) ** 2 + (cy + 0.1 + 0.8 * h2 - y) ** 2
            best = np.minimum(best, d2 * (0.75 + 0.7 * h3))
    return np.sqrt(np.clip(1.0 - best / 0.95, 0.0, 1.0))


def _soft(x, y, seed):
    """Smooth value noise, about -1..1."""
    v = 0
    for k, (a, b) in enumerate(((1.0, 0.35), (-0.55, 0.9), (0.8, -0.72), (0.27, 1.21))):
        v = v + np.sin(a * x + b * y + seed * (1.7 + k)) * (0.42 if k < 2 else 0.30)
    return v


def cloud_height(x, y, L=1400.0, H=300.0, seed=1.0, px=None, gain=1.0):
    """Height of the cloud tops. L = size of the largest heaps, H = their height; px = grid spacing at each point (finer
    detail than the grid can hold is left out)."""
    wx, wy = x + 0.10 * L * _soft(x * 5 / L, y * 5 / L, seed), y + 0.10 * L * _soft(x * 5 / L + 9, y * 5 / L - 4, seed + 3)
    big = 0.5 + 0.5 * _soft(x * 1.7 / L, y * 1.7 / L, seed + 5)
    z = H * 0.55 * big + H * 0.50 * _billow(wx / L, wy / L, seed) * (0.35 + 0.65 * big)
    s, h = L, H * 0.50 * gain
    for k, (div, g) in enumerate(((2.6, 0.50), (2.4, 0.50), (2.3, 0.56), (2.3, 0.58), (2.2, 0.55))):
        s, h = s / div, h * g
        a = 1.0 if px is None else np.clip(s / (px * 3.0) - 0.4, 0, 1)
        ca, sa = math.cos(k + 1.0), math.sin(k + 1.0)
        wx2, wy2 = wx + 0.14 * s * _soft(wx * 6 / s, wy * 6 / s, seed + k), wy + 0.14 * s * _soft(wy * 6 / s, wx * 6 / s, seed - k)
        z = z + a * h * _billow((wx2 * ca - wy2 * sa) / s + 3.7 * k, (wx2 * sa + wy2 * ca) / s, seed + k + 1)
    return z


def mat_cloud(name="cloud_tops", haze=16000.0, air=(0.62, 0.72, 0.86), air_k=0.9, shade=(0.40, 0.50, 0.66), glow=0.16):
    """Sunlit cloud: very white, creases filled with sky light, thin at its outlines, fading into the distance."""
    mat, nd, bsdf = e2f.material(name, Roughness=1.0, **{"Specular IOR Level": 0.0})
    co = e2f.object_coords(nd)
    n = nd.noise(0.035, 8.0, 0.68, co)
    nd.set(bsdf, "Base Color", nd.mix(n, gray(0.80), gray(0.93)))
    nd.set(bsdf, "Emission Color", rgba(*shade))
    nd.set(bsdf, "Emission Strength", glow)
    nd.set(bsdf, "Normal", nd.bump(n, strength=0.55, distance=9.0))
    out = next(q for q in nd.n if q.type == "OUTPUT_MATERIAL")
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    lp = nd.new("ShaderNodeLightPath")
    thin = nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, smooth(nd, nd.math("ADD", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 0.25)), 0.02, 0.24)), lp.outputs["Is Camera Ray"])
    k = nd.math("SUBTRACT", 1.0, nd.math("EXPONENT", nd.math("DIVIDE", Y.cam_dist(nd), -haze)))
    k = nd.math("MULTIPLY", k, lp.outputs["Is Camera Ray"])
    em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*air), "Strength": air_k})
    a, b = nd.new("ShaderNodeMixShader"), nd.new("ShaderNodeMixShader")
    nd.l.new(k, a.inputs[0])
    nd.l.new(bsdf.outputs[0], a.inputs[1])
    nd.l.new(em.outputs[0], a.inputs[2])
    nd.l.new(nd.math("MULTIPLY", thin, 0.8), b.inputs[0])
    nd.l.new(a.outputs[0], b.inputs[1])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], b.inputs[2])
    nd.l.new(b.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat


def mat_cloud_volume(name="cloud_volume", density=0.02, ambient=(0.40, 0.52, 0.72), glow=0.10, aniso=0.25):
    """Cloud as an even mist filling the mesh: thin parts are see-through, so outlines are soft. No noise and no ray
    marching inside, so it is cheap. glow = the sky's light inside it."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    sc = nd.new("ShaderNodeVolumeScatter", inputs={"Color": gray(0.995), "Density": density, "Anisotropy": aniso})
    em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*ambient), "Strength": glow * density})
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(sc.outputs[0], ad.inputs[0])
    nd.l.new(em.outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Volume"])
    mat.cycles.emission_sampling = "NONE"
    return mat


def cloud_deck(col, mat, name="cloud_deck", base=0.0, L=1400.0, H=300.0, seed=1.0, n=900, reach=40000.0, grow=5.6, center=(0.0, 0.0), depth=0.0, rise=0.0, gain=1.0):
    """A field of cloud tops, finest round `center`, out to the horizon. One mesh of n x n points. depth > 0 closes it
    into a solid that deep (for mat_cloud_volume); rise lifts its far edge by that much, to meet the horizon."""
    u = np.linspace(-1, 1, n)
    ax = np.sinh(u * grow) / math.sinh(grow) * reach
    dx = np.gradient(ax)
    X, Y_ = np.meshgrid(ax + center[0], ax + center[1], indexing="ij")
    px = np.maximum(*np.meshgrid(dx, dx, indexing="ij"))
    Z = cloud_height(X, Y_, L, H, seed, px, gain) + rise * np.minimum(1.0, (X * X + Y_ * Y_) / reach**2)
    v = np.stack([X, Y_, Z], 2).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij")
    a = (i * n + j).ravel()
    f = np.stack([a, a + n, a + n + 1, a + 1], 1)
    if depth:
        k = np.arange(n - 1)
        rim = np.concatenate([k * n, (n - 1) * n + k, (n - 1 - k) * n + n - 1, (n - 1 - k)])       # once round, seen from above
        m, N = len(rim), len(v)
        low = v[rim].copy()
        low[:, 2] = -depth
        low = np.concatenate([low, [[center[0], center[1], -depth]]])
        r = np.arange(m)
        r2 = (r + 1) % m
        skirt = np.stack([rim[r2], rim[r], N + r, N + r2], 1)
        half = r[::2]
        foot = np.stack([N + half, N + (half + 2) % m, N + (half + 1) % m, np.full(len(half), N + m)], 1)[:, [0, 3, 1, 2]]
        v = np.concatenate([v, low])
        f = np.concatenate([f, skirt, foot])
    me = Y._raw_mesh(name, v, f, np.ones((len(v), 3)), [mat])
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.location = (0, 0, base)
    return o


def haze_ring(col, name, radius, z, color, strength, alpha, up=0.030, down=0.075):
    """Distance haze round the horizon: an upright wall, thickest at height z, clear above and below."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    s = P._sep(nd, e2f.object_coords(nd))
    q = nd.math("DIVIDE", s["Z"], radius)
    a = nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, smooth(nd, q, 0.0, up)), nd.math("SUBTRACT", 1.0, smooth(nd, nd.math("MULTIPLY", q, -1.0), 0.0, down)))
    _see_through(mat, nd, nd.math("MULTIPLY", a, alpha), color, strength)
    g = P.Geo()
    n = 96
    zs = [-down * radius * 1.02 + (up + down) * 1.04 * radius * k / 6 for k in range(7)]
    g.v = [(radius * math.cos(2 * math.pi * k / n), radius * math.sin(2 * math.pi * k / n), zz) for zz in zs for k in range(n)]
    g.f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(6) for k in range(n)]
    g.m = [0] * len(g.f)
    o = g.finish(name, col, [mat], smooth=True, recalc=False, shadow=False, angle=180)
    o.location.z = z
    return o
