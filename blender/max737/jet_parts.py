"""737 MAX (video 18, photoreal remake): parts of the airliner (see jet.py for the object and its API).

Meters. Inside this file a station is d = meters behind the nose tip (x = -d); +y is the plane's left; z = 0 is the
ground the tires stand on. Windows, doors, seams and paint are drawn by the skin's own material from object
coordinates, so they follow the skin exactly and can never float off it.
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

# ------------------------------------------------------------------ the fuselage (737 family, 737-800 length)
#        d,    top,  bottom, half width, height of the widest line
BODY = np.array([
    (0.00, 2.66, 2.66, 0.00, 2.66), (0.06, 2.86, 2.47, 0.20, 2.66), (0.25, 3.05, 2.27, 0.43, 2.67), (0.50, 3.22, 2.10, 0.65, 2.70),
    (1.00, 3.48, 1.86, 0.97, 2.78), (1.65, 3.79, 1.64, 1.27, 2.90), (2.10, 4.12, 1.53, 1.43, 2.98), (2.65, 4.52, 1.43, 1.57, 3.07),
    (3.20, 4.80, 1.36, 1.68, 3.15), (4.00, 5.05, 1.30, 1.79, 3.25), (5.00, 5.20, 1.26, 1.86, 3.33), (6.20, 5.25, 1.25, 1.88, 3.37),
    (25.0, 5.25, 1.25, 1.88, 3.37), (27.0, 5.25, 1.40, 1.87, 3.40), (29.0, 5.24, 1.78, 1.80, 3.52), (31.5, 5.21, 2.42, 1.58, 3.80),
    (34.0, 5.13, 3.10, 1.20, 4.10), (36.0, 5.02, 3.68, 0.80, 4.34), (37.4, 4.90, 4.12, 0.48, 4.50), (38.3, 4.78, 4.43, 0.22, 4.60),
    (38.75, 4.66, 4.60, 0.03, 4.63)]).T


def section(d):
    """(top, bottom, half width, widest line) of the body at station(s) d."""
    s, q = np.sqrt(BODY[0]), np.sqrt(d)
    return [curve(s, c, q) for c in BODY[1:5]]


def skin_point(d, ang):
    """A point on the skin: ang = 0 at the crown, pi/2 on the left side, pi at the keel. Plane coordinates."""
    t, b, w, c = (float(v) for v in section(np.array([d]))) if False else [float(v[0]) for v in section(np.array([float(d)]))]
    ca = math.cos(ang)
    return Vector((-d, w * math.sin(ang), c + ((t - c) if ca > 0 else (c - b)) * ca))


def skin_frame(d, ang, e=0.01):
    """(point, outward normal) of the skin."""
    p = skin_point(d, ang)
    a = skin_point(d + e, ang) - skin_point(d - e, ang)
    b = skin_point(d, ang + e) - skin_point(d, ang - e)
    n = a.cross(b).normalized()
    c = Vector((-d, 0, p.z * 0.5 + 1.6))
    return p, n if n.dot(p - c) > 0 else -n


def fuselage(g, n=128, mat=0):
    d = np.concatenate([np.linspace(0.03, math.sqrt(7), 70) ** 2, np.linspace(7.5, 25, 24), np.linspace(25.5, 38.0, 40), [38.3, 38.55, 38.72]])
    t, b, w, c = section(d)
    a = np.linspace(0, TAU, n, endpoint=False)
    rings = [[(-dd, float(w[i] * math.sin(k)), float(c[i] + ((t[i] - c[i]) if math.cos(k) > 0 else (c[i] - b[i])) * math.cos(k))) for k in a] for i, dd in enumerate(d)]
    A.tube_rings(g, rings, mat)
    # the wing-to-body fairing
    rings = []
    for k in np.linspace(0, 1, 44):
        e = max(0.0, math.sin(math.pi * k ** 0.85)) ** 0.85
        rings.append([(-(12.0 + 11.6 * k), 0.25 * math.copysign(1, math.sin(p)) * 0 + 2.02 * (0.35 + 0.65 * e) * math.copysign(abs(math.sin(p)) ** 0.72, math.sin(p)), 2.05 + (0.96 * e if math.cos(p) < 0 else 0.75 * e) * math.copysign(abs(math.cos(p)) ** 0.85, math.cos(p)))
                      for p in np.linspace(0, TAU, 72, endpoint=False)])
    A.tube_rings(g, rings, mat)


# ------------------------------------------------------------------ surfaces (stations: d of the leading edge, y, z, chord, thickness)
WING = [(13.20, 1.0, 1.80, 7.95, 0.135), (13.75, 1.9, 1.88, 7.30, 0.13), (15.05, 3.5, 2.05, 6.05, 0.125), (16.15, 4.95, 2.20, 5.00, 0.12), (16.55, 5.7, 2.28, 4.68, 0.118),
        (18.45, 9.3, 2.68, 3.72, 0.112), (20.40, 13.0, 3.10, 2.74, 0.105), (22.15, 16.35, 3.50, 1.86, 0.10)]
TIPS = {"MAX": ([(22.50, 16.75, 3.58, 1.66, 0.095), (22.83, 17.05, 3.74, 1.48, 0.09), (23.12, 17.24, 4.00, 1.32, 0.085), (23.50, 17.38, 4.42, 1.14, 0.08), (24.75, 17.72, 5.95, 0.46, 0.07)],
                [(22.62, 16.80, 3.56, 1.45, 0.07), (23.05, 17.15, 3.28, 1.12, 0.075), (23.35, 17.38, 3.02, 0.92, 0.075), (24.05, 17.86, 2.42, 0.42, 0.07)]),
        "NG": ([(22.50, 16.75, 3.58, 1.66, 0.095), (22.85, 17.08, 3.74, 1.48, 0.09), (23.20, 17.36, 4.08, 1.30, 0.085), (23.60, 17.52, 4.60, 1.10, 0.08), (24.90, 17.88, 6.15, 0.50, 0.07)], None)}
STAB = [(33.35, 0.45, 4.38, 4.35, 0.10), (34.00, 1.5, 4.50, 3.75, 0.095), (35.70, 4.3, 4.83, 2.55, 0.09), (37.45, 7.0, 5.16, 1.45, 0.085), (37.62, 7.17, 5.18, 1.15, 0.05)]
FIN = [(31.0, 4.75, 0, 7.00, 0.085), (31.95, 5.9, 0, 5.95, 0.09), (33.9, 8.3, 0, 4.25, 0.092), (36.9, 12.0, 0, 1.95, 0.088), (37.15, 12.3, 0, 1.55, 0.05)]


def surface(g, st, mats=(0, 1, 2), sides=(1, -1)):
    A.wing(g, [(-d, y, z, c, t) for d, y, z, c, t in st], mats, sides)


def fin(g, mats=(0, 1, 2)):
    a = len(g.v)
    surface(g, FIN, mats, (1,))
    # the dorsal fillet: a thin ridge that grows out of the crown and runs into the leading edge
    surface(g, [(27.2, 5.10, 0, 9.0, 0.010), (28.4, 5.38, 0, 7.6, 0.020), (30.2, 5.80, 0, 5.4, 0.036), (31.75, 6.35, 0, 3.6, 0.058), (32.6, 6.85, 0, 2.6, 0.07)], (mats[0], mats[0], mats[0]), (1,))
    g.v[a:] = [(x, z, y) for x, y, z in g.v[a:]]


# ------------------------------------------------------------------ engines
# lip: d of the intake lip; z: center height; R: outer radius; flat: how much the bottom is flattened; fan radius
ENG = {"MAX": dict(y=4.83, lip=11.55, z=1.60, R=1.16, fan=0.88, L=4.05, flat=0.05, chev=True),
       "NG": dict(y=4.83, lip=12.35, z=1.47, R=1.06, fan=0.775, L=3.55, flat=0.16, chev=False)}


def A_smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nac_ring(c, d, r, n, flat, chev=0.0, nch=18):
    """One ring of a nacelle; flat > 0 squashes the lower half into the flattened-bottom shape."""
    out = []
    for k in range(n):
        a = TAU * k / n
        s, h = math.sin(a), math.cos(a)
        y, z = r * s, r * h
        if flat and h < 0:
            z *= 1 - flat
            y *= 1 + 0.30 * flat * math.sin(math.pi * min(1, -h)) ** 0.8 * 1.6
        dd = d
        if chev:
            dd = d + chev * (2 * abs(((k / n * nch) % 1) - 0.5) * 2 - 1)
        out.append((-dd, c.y + y, c.z + z))
    return out


def loft(g, rings, mat):
    n = len(rings[0])
    vs = [p for r in rings for p in r]
    g.add(vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)], mat)


def nacelle(col, name, variant, sd, mats, parent):
    """Cowl, intake, core and pylon. mats: 0 white, 1 bare metal, 2 dark, 3 hot metal, 4 liner."""
    q = ENG[variant]
    c = Vector((0, sd * q["y"], q["z"]))
    root = e2f.empty(name, (0, 0, 0), col)
    root.parent = parent
    g, n = P.Geo(), 144
    R, f, L, x0 = q["R"], q["fan"], q["L"], q["lip"]
    thr = f * 0.955
    fl = lambda t: q["flat"] * max(0.0, 1 - max(0, t) / (0.75 * L))
    ring = lambda t, r, ch=0.0: nac_ring(c, x0 + t, r, n, fl(t), ch)
    rh = R * 0.865
    loft(g, [ring(t, r) for t, r in ((0.95, f), (0.60, thr), (0.34, thr), (0.16, thr + 0.03), (0.05, rh - 0.075), (0.012, rh - 0.035), (0.0, rh), (0.012, rh + 0.03), (0.05, rh + 0.06), (0.13, rh + 0.095), (0.22, rh + 0.118))], 1)
    ch = 0.085 if q["chev"] else 0.0
    re = R * 0.80
    loft(g, [ring(t, r, k) for t, r, k in ((0.22, rh + 0.118, 0), (0.40, R * 0.985 - 0.005, 0), (0.75, R, 0), (1.35, R * 1.005, 0), (2.0, R * 0.985, 0), (2.7, R * 0.935, 0), (L * 0.84, R * 0.88, 0), (L - 0.10, re + 0.02, 0), (L, re, ch), (L - 0.005, re - 0.018, ch), (L - 0.5, re + 0.02, 0), (L - 1.3, re + 0.01, 0))], 0)
    loft(g, [ring(t, r) for t, r in ((L - 1.3, re + 0.01), (L - 1.3, 0.3))], 2)
    k = f / 0.88
    loft(g, [ring(t, r * k, e * ch * 0.8) for t, r, e in ((L - 1.3, 0.62, 0), (L - 0.4, 0.66, 0), (L + 0.15, 0.60, 0), (L + 0.62, 0.49, 1), (L + 0.61, 0.475, 1), (L + 0.1, 0.47, 0))], 3)
    loft(g, [ring(t, r * k) for t, r in ((L + 0.1, 0.47), (L + 0.1, 0.36), (L + 0.5, 0.36), (L + 0.9, 0.27), (L + 1.25, 0.13), (L + 1.36, 0.02))], 3)
    loft(g, [ring(1.02, f * 1.02), ring(1.02, 0.05)], 2)
    # the pylon: lens-shaped sections from the cowl's top back under the wing
    top = lambda t: c.z + float(np.interp(t, [0.9, 1.35, 2.0, 2.7, L * 0.84, L], [R, R * 1.005, R * 0.985, R * 0.935, R * 0.88, re]))
    low = lambda t: c.z + k * float(np.interp(t, [L - 1.3, L - 0.4, L + 0.15, L + 0.62, L + 0.9, L + 1.36], [0.62, 0.66, 0.60, 0.49, 0.27, 0.02]))
    le, zw = 16.05, lambda d: 2.17 + 0.30 * min(1.0, max(0.0, (d - 16.05) / 0.9)) ** 0.5      # the wing's upper surface here
    rings, t0 = [], 1.0
    for d in np.linspace(x0 + t0, 20.2, 60):
        t = d - x0
        w1 = A_smooth((t - t0) / (le + 0.35 - x0 - t0))
        up = (top(min(t, L)) - 0.02) * (1 - w1) + (zw(le + 0.35) + 0.03) * w1 + 0.10 * math.sin(math.pi * w1) if d < le + 0.35 else zw(d) - 0.12 * min(1, (d - le - 0.35) / 0.5)
        lo = top(t) - 0.12 if t < L - 0.15 else low(t) - 0.05 if t < L + 0.9 else low(L + 0.9) + (2.08 - low(L + 0.9)) * (d - x0 - L - 0.9) / (20.2 - x0 - L - 0.9)
        up = max(up, lo + 0.03)
        w = 0.21 * min(1, (t - t0) / 1.1 + 0.04) ** 0.6 * min(1, (20.25 - d) / 2.6)
        rings.append([(-d, c.y + w * yy, lo + (up - lo) * zz) for yy, zz in ((-1, 0), (-1, 0.5), (-0.95, 0.78), (-0.75, 0.92), (-0.4, 0.985), (0, 1), (0.4, 0.985), (0.75, 0.92), (0.95, 0.78), (1, 0.5), (1, 0))])
    A.tube_rings(g, rings, 0)
    o = g.finish(name + "_cowl", col, mats, smooth=True, parent=root, angle=32)
    return root, o, Vector((-(x0 + 0.98), c.y, c.z))


def fan(col, name, at, r, mats, parent, blades=18):
    """The fan: wide swept blades, a spinner with the white spiral. Turns about its own x axis."""
    g = P.Geo()
    for k in range(blades):
        a0, vs, rs = TAU * k / blades, [], np.linspace(0.27 * r, 0.985 * r, 9)
        for q in rs:
            s = (q / r - 0.27) / 0.73
            tw, half = 0.45 + 0.72 * s, r * (0.15 + 0.10 * math.sin(math.pi * min(1, 0.25 + 0.6 * s)))
            for u in (-1, -0.33, 0.33, 1):
                h = u * half
                ang = a0 + h * math.sin(tw) / q + 0.22 * s * s
                vs.append((-h * math.cos(tw) + 0.05 * (1 - u * u) - 0.10 * s * s * r, q * math.cos(ang), q * math.sin(ang)))
        g.add(vs, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(8) for j in range(3)], 0)
    Y.rev(g, (-0.12, 0, 0), (1, 0, 0), [(0, 0.30 * r), (0.16, 0.285 * r), (0.34, 0.20 * r), (0.47, 0.09 * r), (0.52, 0.01)], 48, 1)
    o = g.finish(name, col, mats, smooth=True, parent=parent, recalc=False)
    o.location = at
    return o


# ------------------------------------------------------------------ landing gear


def wheel(g, c, r, w, tire=0, rim=1):
    """A tire and its hub, axis along y."""
    Y.rev(g, (c[0], c[1] - w / 2, c[2]), (0, 1, 0), [(0.02, r * 0.58), (0.0, r * 0.72), (0.02, r * 0.90), (0.09 * w / 0.4, r * 0.98), (w * 0.5, r), (w - 0.09 * w / 0.4, r * 0.98), (w - 0.02, r * 0.90), (w, r * 0.72), (w - 0.02, r * 0.58)], 56, tire, caps=False)
    for s in (-1, 1):
        y = c[1] + s * (w / 2 - 0.03)
        Y.rev(g, (c[0], y, c[2]), (0, s, 0), [(0.0, r * 0.60), (0.01, r * 0.54), (-0.06, r * 0.48), (-0.07, r * 0.25), (0.02, r * 0.20), (0.03, 0.01)], 40, rim, caps=False)


def rod(g, a, b, r, mat, n=20):
    a, b = Vector(a), Vector(b)
    Y.rev(g, a, (b - a).normalized(), [(0, r), ((b - a).length, r)], n, mat)


def main_gear(g, sd):
    """mats: 0 tire, 1 rim, 2 strut paint, 3 chrome"""
    y, d, r = sd * 2.86, 19.6, 0.565
    for s in (-1, 1):
        wheel(g, (-d, y + s * 0.43, r), r, 0.42)
    rod(g, (-d, y - 0.30, r), (-d, y + 0.30, r), 0.075, 2)
    rod(g, (-d, y, r - 0.05), (-d + 0.02, y, 1.15), 0.085, 3)
    rod(g, (-d + 0.02, y, 1.05), (-d + 0.10, y + sd * 0.06, 2.10), 0.13, 2)
    rod(g, (-d, y, 1.25), (-d + 0.05, sd * 1.25, 1.75), 0.06, 2)
    rod(g, (-d - 0.05, y, 0.62), (-d - 0.34, y, 0.90), 0.035, 2)
    rod(g, (-d - 0.34, y, 0.90), (-d - 0.03, y, 1.20), 0.035, 2)
    # the strut door that covers the leg when it is up
    Y.slab(g, [(-d + 0.42, y + sd * 0.24, 0.98), (-d - 0.36, y + sd * 0.24, 0.98), (-d - 0.46, y + sd * 0.34, 2.02), (-d + 0.52, y + sd * 0.34, 2.02)], (0, sd * 0.03, 0), 4)


def nose_gear(g):
    d, r = 4.05, 0.345
    for s in (-1, 1):
        wheel(g, (-d, s * 0.20, r), r, 0.20)
    rod(g, (-d, -0.16, r), (-d, 0.16, r), 0.045, 2)
    rod(g, (-d, 0, r), (-d + 0.02, 0, 0.85), 0.05, 3)
    rod(g, (-d + 0.02, 0, 0.78), (-d + 0.06, 0, 1.75), 0.08, 2)
    rod(g, (-d + 0.03, 0, 0.95), (-d + 0.85, 0, 1.42), 0.04, 2)
    for s in (-1, 1):
        Y.slab(g, [(-d + 1.05, s * 0.40, 1.36), (-d - 0.42, s * 0.40, 1.34), (-d - 0.42, s * 0.47, 0.84), (-d + 1.05, s * 0.47, 0.86)], (0, s * 0.02, 0), 4)


# ------------------------------------------------------------------ the skin's paint


def _poly(nd, u, v, pts):
    """1 inside a convex polygon of (u, v) points given counter-clockwise."""
    m = None
    for (a, b), (c, e) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(c - a, e - b)
        k = nd.math("SUBTRACT", nd.math("MULTIPLY", nd.math("SUBTRACT", v, b), (c - a) / L), nd.math("MULTIPLY", nd.math("SUBTRACT", u, a), (e - b) / L))
        m = k if m is None else nd.math("MINIMUM", m, k)
    return m                                                       # distance to the nearest edge, > 0 inside


# the six windshield panes, by (angle round a vertical axis 3.6 m behind the nose, height)
PANES = [[(0.030, 3.88), (0.50, 3.83), (0.53, 4.47), (0.030, 4.50)],
         [(0.56, 3.82), (1.04, 3.74), (1.06, 4.44), (0.59, 4.465)],
         [(1.10, 3.76), (1.46, 4.06), (1.44, 4.38), (1.12, 4.43)]]


def mat_skin(livery="WHITE"):
    mat, nd, bsdf = e2f.material("jet_skin_" + livery, **{"Coat Roughness": 0.06})
    s = P._sep(nd, e2f.object_coords(nd))
    d, y, z = nd.math("MULTIPLY", s["X"], -1.0), nd.math("ABSOLUTE", s["Y"]), s["Z"]
    side = nd.math("GREATER_THAN", y, 1.0)
    u = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("FRACT", nd.math("DIVIDE", d, 0.508)), 0.5), 0.508)
    rw = A._rrect(nd, u, nd.math("SUBTRACT", z, 3.86), 0.125, 0.180, 3.0)
    win, frame = nd.math("LESS_THAN", rw, 1.0), A._within(nd, rw, 1.0, 2.1)
    doors = [(5.05, 0.43, 0.92, 3.55), (17.0, 0.26, 0.50, 3.72), (18.0, 0.26, 0.50, 3.72), (32.0, 0.38, 0.84, 3.75)]
    seam = lambda a: nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", d, a)), 0.006)
    clear, lines = side, seam(0.95)
    for a in (3.9, 6.9, 9.6, 12.2, 23.6, 26.2, 29.0, 33.4, 36.9):
        lines = nd.math("MAXIMUM", lines, seam(a))
    for a in (2.45, 4.45):
        lines = nd.math("MAXIMUM", lines, nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", z, a)), 0.004))
    for x, hu, hv, zc in doors:
        r = A._rrect(nd, nd.math("SUBTRACT", d, x), nd.math("SUBTRACT", z, zc), hu, hv, 6.0)
        if hu > 0.3:
            clear = nd.math("MULTIPLY", clear, nd.math("GREATER_THAN", r, 1.6))
        lines = A._any(nd, lines, A._all(nd, side, A._within(nd, r, 0.86, 1.10)))
    row = A._all(nd, clear, A._within(nd, d, 6.10, 31.2))
    glass, frame = nd.math("MULTIPLY", win, row), nd.math("MULTIPLY", frame, row)
    ang = nd.math("ARCTAN2", y, nd.math("SUBTRACT", 3.6, d))
    inside = None
    for p in PANES:
        k = _poly(nd, ang, z, p)
        inside = k if inside is None else nd.math("MAXIMUM", inside, k)
    front = nd.math("LESS_THAN", d, 3.75)
    ws = nd.math("MULTIPLY", nd.math("GREATER_THAN", inside, 0.0), front)
    rim = A._all(nd, A._within(nd, inside, -0.028, 0.0), front)
    glass = nd.math("MAXIMUM", glass, ws)
    frame = nd.math("MAXIMUM", frame, rim)
    belly_z = nd.math("ADD", 2.30, nd.math("MULTIPLY", A.smooth(nd, d, 24.5, 38.0), 2.1))
    c = nd.mix(nd.math("LESS_THAN", z, belly_z), rgba(0.80, 0.805, 0.81), rgba(0.42, 0.435, 0.45))
    c = nd.mix(frame, c, rgba(0.34, 0.35, 0.36))
    A._paint_out(nd, bsdf, c, glass, nd.math("MULTIPLY", lines, nd.math("SUBTRACT", 1.0, glass)), 0.24)
    return mat
