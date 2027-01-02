"""737 MAX remake, set AIRPORT: its parts (see airport.py for the set and its API).

Meters, z = 0 the pavement. Everything is generic: no airline signs, no lettering, no people, dark or lit-but-empty
windows. Runway, taxiway and apron markings are painted by the pavement's own material, so they never z-fight and stay
sharp at any distance. Distance haze is in the materials (Y.add_air); each state sets its color with set_air().
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils import noise as mnoise

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in ("lib", "newglenn", "titan", "solarstorm", "gpsdown"):
    _p = os.path.abspath(os.path.join(HERE, "..", _d))
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import yard_parts as Y  # noqa: E402
import airfield_parts as AF  # noqa: E402

gray, rgba = e2f.gray, e2f.rgba
smooth = Y.smooth
REACH = [5200.0]


def set_air(color, k, reach):
    """The color distance fades to (also for the trees and grass of yard_parts), its strength, and how far one sees."""
    Y.AIR, Y.AIR_K = color, k
    REACH[0] = reach


def air(mat):
    return Y.add_air(mat, REACH[0])


def nz(x, y, s, seed=0.0):
    return mnoise.noise(Vector((x / s, y / s, seed)))


def value(nd, name, v=1.0):
    return AF.value(nd, name, v)


# ----------------------------------------------------------------------------- sky


def grad_sky(scene, stops, strength, sun_az, sun_el, glow=(1.0, 0.6, 0.3), glow_k=0.8, tight=18.0, disc=0.0, streaks=0.0, streak_col=(1.0, 0.6, 0.45)):
    """A painted sky: color stops by the sine of the elevation (0 = horizon), a glow round the sun, thin streaks of high
    cloud. sun_az in the set's camera convention: the sun stands where a camera at this az would stand (0 = +X, 90 = -Y)."""
    w = e2f.world(scene)
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    d = nd.new("ShaderNodeTexCoord").outputs["Generated"]
    s = P._sep(nd, d)
    c = nd.ramp(nd.math("MAXIMUM", s["Z"], 0.0), [(p, rgba(*q)) for p, q in stops])
    a, e = math.radians(sun_az), math.radians(sun_el)
    sd = Vector((math.cos(a) * math.cos(e), -math.sin(a) * math.cos(e), math.sin(e)))
    dot = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nd.l.new(d, dot.inputs[0])
    dot.inputs[1].default_value = sd
    q = nd.math("MAXIMUM", dot.outputs["Value"], 0.0)
    if streaks:
        v = nd.new("ShaderNodeCombineXYZ")
        nd.l.new(nd.math("ARCTAN2", s["Y"], s["X"]), v.inputs["X"])
        nd.l.new(nd.math("MULTIPLY", s["Z"], 9.0), v.inputs["Y"])
        n = nd.noise(2.3, 8.0, 0.6, v.outputs[0])
        band = nd.math("MULTIPLY", smooth(nd, s["Z"], 0.03, 0.10), nd.math("SUBTRACT", 1.0, smooth(nd, s["Z"], 0.25, 0.55)))
        k = nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, n, 0.48, 0.74), band), streaks)
        c = nd.mix(k, c, rgba(*streak_col))
    for p, k in ((tight * 0.28, glow_k * 0.30), (tight * 3.0, glow_k * 0.55), (tight * 40.0, glow_k * 0.9)):
        g = nd.math("MULTIPLY", nd.math("POWER", q, p), k)
        m = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="ADD")
        nd.set(m, "Factor", g)
        nd.set(m, "A", c)
        nd.set(m, "B", rgba(*glow))
        c = m.outputs["Result"]
    if disc:
        m = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="ADD")
        nd.set(m, "Factor", smooth(nd, q, math.cos(math.radians(0.42)), math.cos(math.radians(0.30))))
        nd.set(m, "A", c)
        nd.set(m, "B", rgba(disc, disc * 0.72, disc * 0.42))
        c = m.outputs["Result"]
    nd.set(bg, "Color", c)
    bg.inputs["Strength"].default_value = strength
    return sd


def sun(scene, az, el, energy, color, angle=0.6, col=None):
    """A sun lamp standing at az (the camera convention) and elevation el."""
    a, e = math.radians(az), math.radians(el)
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.color, li.angle = energy, color, math.radians(angle)
    o = e2f.link(bpy.data.objects.new("sun", li), col)
    o.rotation_euler = (-Vector((math.cos(a) * math.cos(e), -math.sin(a) * math.cos(e), math.sin(e)))).to_track_quat("-Z", "Y").to_euler()
    return o


# ----------------------------------------------------------------------------- ground


GROUNDS = {  # two main colors, a bare color, a dark fleck
    "green": ((0.062, 0.094, 0.028), (0.140, 0.150, 0.055), (0.200, 0.175, 0.085), (0.028, 0.042, 0.014)),
    "dry": ((0.300, 0.235, 0.115), (0.420, 0.340, 0.180), (0.300, 0.210, 0.125), (0.130, 0.105, 0.045)),
    "sand": ((0.420, 0.315, 0.200), (0.560, 0.440, 0.300), (0.330, 0.240, 0.155), (0.230, 0.180, 0.110)),
}


def mat_country(kind, name=None):
    """Open ground: patches at three scales, flecks of plants; a little greener or barer from place to place."""
    a, b, bare, dark = GROUNDS[kind]
    mat, nd, bsdf = e2f.material(name or f"ground_{kind}", Roughness=0.95)
    co = e2f.object_coords(nd)
    big, mid, fine = nd.noise(0.0035, 7.0, 0.62, co), nd.noise(0.05, 7.0, 0.68, co), nd.noise(1.6, 6.0, 0.75, co)
    c = nd.mix(smooth(nd, mid, 0.34, 0.66), rgba(*a), rgba(*b))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, big, 0.44, 0.66), 0.65), c, rgba(*bare))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.50, 0.74), 0.55), c, rgba(*dark))
    if kind == "sand":                                   # creosote dots and dry washes, as the desert looks from the air
        vo = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 0.16, "Randomness": 1.0})
        nd.l.new(co, vo.inputs["Vector"])
        sz = P._sep(nd, vo.outputs["Color"])
        dot = nd.math("LESS_THAN", vo.outputs["Distance"], nd.math("MULTIPLY", sz["X"], 0.24))
        c = nd.mix(nd.math("MULTIPLY", dot, 0.75), c, rgba(0.105, 0.098, 0.050))
        wash = nd.noise(0.006, 6.0, 0.7, P._map(nd, co, (1.0, 0.35, 1.0)))
        k = nd.math("SUBTRACT", 1.0, smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", wash, 0.5)), 0.004, 0.03))
        c = nd.mix(nd.math("MULTIPLY", k, 0.45), c, rgba(0.66, 0.55, 0.40))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", fine, mid), strength=0.6, distance=0.10))
    return air(mat)


def country(col, mat, zf=None, n=170, reach=40000.0, flat=900.0):
    zf = zf or (lambda x, y: -0.05 + min(1.0, max(0.0, (math.hypot(x * 0.55, y) - flat) / 2500.0)) * (22.0 + 40.0 * nz(x, y, 2200.0, 3.3) + 12.0 * nz(x, y, 600.0, 8.0)))
    ax = np.sinh(np.linspace(-1, 1, n) * 4.6) / math.sinh(4.6) * reach
    g = P.Geo()
    g.v = [(float(x), float(y), zf(float(x), float(y))) for x in ax for y in ax]
    g.f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    g.m = [0] * len(g.f)
    return g.finish("country", col, [mat], smooth=True, recalc=False, angle=180)


def mountains(col, r0, r1, height, rock, scrub, seed=1.0, low=0.15, n_a=900, n_r=54, soft=False):
    """A ring of eroded mountains between the radii; `low` is how low the gaps between the massifs go (0..1)."""
    mat, nd, bsdf = e2f.material(f"mountain_{int(seed)}", Roughness=0.95)
    co = e2f.object_coords(nd)
    ge = P._sep(nd, nd.new("ShaderNodeNewGeometry").outputs["Normal"])
    a = nd.noise(0.0016, 8.0, 0.65, co)
    k = nd.math("ADD", ge["Z"], nd.math("MULTIPLY", nd.math("SUBTRACT", a, 0.5), 0.6))
    c = nd.mix(smooth(nd, k, 0.62, 0.90), rgba(*rock), rgba(*scrub))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, nd.noise(0.012, 7.0, 0.7, co), 0.42, 0.70), 0.5), c, rgba(*(q * 0.45 for q in scrub)))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(nd.noise(0.008, 9.0, 0.7, co), strength=0.9, distance=40.0))
    air(mat)
    g = P.Geo()
    for i in range(n_r):
        t = i / (n_r - 1)
        r = r0 + (r1 - r0) * t
        for j in range(n_a):
            th = 2 * math.pi * j / n_a
            x, y = r * math.cos(th), r * math.sin(th)
            env = math.sin(math.pi * min(1.0, t * 1.25)) ** 0.8 if t < 0.8 else 0.0
            mass = min(1.0, max(low, 0.55 + 1.3 * nz(x, y, 7000.0, seed)))
            h, amp, f = 0.0, 1.0, 1.0 / 3600.0
            for o in range(8 if soft else 6):
                v = 1.0 - abs(mnoise.noise(Vector((x * f + seed * 3, y * f, o * 7.7)))) * 2.0
                h += amp * v * v * (0.35 + 0.65 * min(1.0, h + 0.3) if o else 1.0) if not soft else amp * (v * 0.62 + 0.10)
                amp, f = amp * 0.48, f * 2.05
            g.v.append((x, y, -12.0 + height * env * mass * max(0.0, h - 0.35) / 1.2))
    g.f = [(i * n_a + j, (i + 1) * n_a + j, (i + 1) * n_a + (j + 1) % n_a, i * n_a + (j + 1) % n_a) for i in range(n_r - 1) for j in range(n_a)]
    g.m = [0] * len(g.f)
    return g.finish(f"mountains_{int(seed)}", col, [mat], smooth=True, recalc=False, angle=180)


def trees(col, spots, seed=9, size=1.0, kinds=3, leaves=1600):
    """Instanced broadleaf trees. spots = [(x, y, scale)]."""
    ms = [Y.tree_mesh(f"apt_tree_{i}", 20 + i, h, leaves=leaves) for i, h in enumerate((9.5, 7.5, 11.5)[:kinds])]
    rng = random.Random(seed)
    for x, y, q in spots:
        o = e2f.link(bpy.data.objects.new("tree", ms[rng.randrange(kinds)]), col)
        s = q * size * rng.uniform(0.75, 1.3)
        o.location = (x, y, -0.3)
        o.scale = (s * rng.uniform(1.0, 1.35), s * rng.uniform(1.0, 1.35), s)
        o.rotation_euler = (0, 0, rng.uniform(0, 6.28))


def tree_belt(a, b, step, rng, depth=14.0, gap=-0.25):
    """Spots for trees(): a ragged belt from a to b with gaps."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    out = []
    for i in range(int(L / step)):
        if nz(i, a[0], 6.0, a[1] * 0.01) < gap:
            continue
        t = (i + rng.uniform(-0.4, 0.4)) * step / L
        out.append((a[0] + (b[0] - a[0]) * t + rng.gauss(0, 3), a[1] + (b[1] - a[1]) * t + rng.gauss(0, depth), rng.uniform(0.8, 1.35)))
    return out


def grass(col, boxes, kind="green", seed=5, height=(0.07, 0.24), name="apt_grass"):
    """Real blades near the camera: boxes = [(x0, x1, y0, y1, count)]."""
    rng = np.random.default_rng(seed)
    X = np.concatenate([rng.uniform(b[0], b[1], b[4]) for b in boxes])
    Z = np.concatenate([rng.uniform(b[2], b[3], b[4]) for b in boxes])
    o = Y.tufts(col, X, Z, np.full(len(X), -0.04), name, seed, height, 8)
    if kind == "dry":
        ca = o.data.color_attributes["tint"]
        v = np.empty(len(ca.data) * 4, np.float32)
        ca.data.foreach_get("color", v)
        v = v.reshape(-1, 4)
        v[:, :3] = v[:, :3].mean(axis=1, keepdims=True) * np.array([2.5, 1.95, 1.0])
        ca.data.foreach_set("color", v.ravel())
    return o


# ----------------------------------------------------------------------------- pavement


def _band(nd, x, a, b):
    return nd.math("MULTIPLY", nd.math("GREATER_THAN", x, a), nd.math("LESS_THAN", x, b))


def _pavement(nd, co, s, dark=(0.060, 0.060, 0.060), light=(0.128, 0.126, 0.120), fine_k=0.35):
    big, mid, fine = nd.noise(0.03, 6.0, 0.6, co), nd.noise(0.5, 6.0, 0.65, co), nd.noise(24.0, 4.0, 0.75, co)
    c = nd.mix(smooth(nd, big, 0.3, 0.7), rgba(*dark), rgba(*light))
    c = nd.mix(nd.math("MULTIPLY", mid, 0.35), c, rgba(*(q * 0.8 for q in dark)))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.5, 0.75), fine_k), c, rgba(*(q * 1.5 for q in light)))
    return c, mid, fine


def _worn(nd, co, k=0.65):
    n, m = nd.noise(1.8, 7.0, 0.72, co), nd.noise(0.07, 4.0, 0.6, co)
    w = smooth(nd, nd.math("ADD", n, nd.math("MULTIPLY", nd.math("SUBTRACT", m, 0.5), 0.5)), 0.56, 0.72)
    return nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", w, k))


def mat_runway(L, W, name="runway", tone=1.0, wet=0.0):
    """A grooved asphalt runway along X (half length L, half width W): edge lines, centerline dashes, threshold bars,
    aiming points, rubber down the middle where wheels land and roll. `wet` 0..1 = a damp early-morning sheen."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    c, mid, fine = _pavement(nd, co, s, tuple(0.055 * tone for _ in range(3)), (0.118 * tone, 0.116 * tone, 0.110 * tone))
    ax, ay = nd.math("ABSOLUTE", s["X"]), nd.math("ABSOLUTE", s["Y"])
    joint = nd.math("MAXIMUM", nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", s["Y"], 100.0), 7.5)), 0.008),
                    nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", s["X"], nd.math("MULTIPLY", mid, 0.6)), 45.0)), 0.002))
    c = nd.mix(nd.math("MULTIPLY", joint, 0.7), c, gray(0.02))
    st = nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (0.010, 2.4, 1.0)))
    lane = nd.math("SUBTRACT", 1.0, smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", ay, 3.2)), 0.6, 4.2))
    zone = nd.math("ADD", 0.35, nd.math("MULTIPLY", smooth(nd, ax, L * 0.45, L * 0.75), 0.6))
    rub = nd.math("MULTIPLY", nd.math("MULTIPLY", lane, zone), smooth(nd, st, 0.30, 0.62))
    dash = nd.math("MULTIPLY", nd.math("LESS_THAN", ay, 0.45), nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", s["X"], 15.0), 50.0)), 0.6))
    dash = nd.math("MULTIPLY", dash, nd.math("LESS_THAN", ax, L - 70.0))
    edge = _band(nd, ay, W - 1.4, W - 0.5)
    keys = nd.math("MULTIPLY", _band(nd, ax, L - 42.0, L - 10.0), nd.math("MULTIPLY", _band(nd, ay, 1.8, W - 2.6), nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("SUBTRACT", ay, 1.8), 3.6)), 0.5)))
    aim = nd.math("MULTIPLY", _band(nd, ax, L - 445.0, L - 400.0), _band(nd, ay, 9.0, 15.0))
    paint = nd.math("MAXIMUM", nd.math("MAXIMUM", dash, edge), nd.math("MAXIMUM", keys, aim))
    c = nd.mix(nd.math("MULTIPLY", paint, _worn(nd, co)), c, gray(0.62))
    c = nd.mix(nd.math("MULTIPLY", rub, 0.78), c, gray(0.018))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", nd.math("SUBTRACT", nd.math("ADD", 0.66, nd.math("MULTIPLY", fine, 0.2)), nd.math("MULTIPLY", wet, nd.math("ADD", 0.18, nd.math("MULTIPLY", mid, 0.3)))))
    nd.set(bsdf, "Normal", nd.bump(fine, strength=0.25, distance=0.01))
    return air(mat)


def mat_taxiway(W, name="taxiway", axis="Y", hold=None):
    """Asphalt with the yellow centerline (edged in black) and double yellow edge lines; runs along X at y 0 of its
    object (axis="Y") or along Y (axis="X"). hold = a coordinate along the taxiway with a runway holding mark."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    u, v = (s["Y"], s["X"]) if axis == "Y" else (s["X"], s["Y"])
    c, mid, fine = _pavement(nd, co, s, (0.070, 0.070, 0.069), (0.145, 0.142, 0.135))
    au = nd.math("ABSOLUTE", u)
    joint = nd.math("MAXIMUM", nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", u, 101.25), 7.5)), 0.007), nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", v, 30.0)), 0.0025))
    c = nd.mix(nd.math("MULTIPLY", joint, 0.7), c, gray(0.02))
    track = nd.math("SUBTRACT", 1.0, smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", au, 2.86)), 0.3, 1.3))
    c = nd.mix(nd.math("MULTIPLY", track, 0.30), c, gray(0.030))
    c = nd.mix(nd.math("LESS_THAN", au, 0.26), c, gray(0.025))
    line = nd.math("LESS_THAN", au, 0.11)
    for a in (W - 1.15, W - 0.75):
        line = nd.math("MAXIMUM", line, _band(nd, au, a, a + 0.16))
    if hold is not None:
        q = nd.math("SUBTRACT", v, hold)
        solid = nd.math("MAXIMUM", _band(nd, q, 0.0, 0.3), _band(nd, q, 0.6, 0.9))
        dsh = nd.math("MULTIPLY", nd.math("MAXIMUM", _band(nd, q, 1.2, 1.5), _band(nd, q, 1.8, 2.1)), nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", au, 1.8)), 0.5))
        line = nd.math("MAXIMUM", line, nd.math("MULTIPLY", nd.math("MAXIMUM", solid, dsh), nd.math("LESS_THAN", au, W - 1.3)))
    c = nd.mix(nd.math("MULTIPLY", line, _worn(nd, co, 0.45)), c, rgba(0.62, 0.39, 0.03))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.68, nd.math("MULTIPLY", fine, 0.2)))
    nd.set(bsdf, "Normal", nd.bump(fine, strength=0.25, distance=0.01))
    return air(mat)


def mat_apron(name="apron", tone=0.34, joint=7.5, lines=(), stains=(), warm=1.02, wet=0.0):
    """Jointed concrete. lines = [(x0, y0, x1, y1, half width, color)] axis-aligned painted lines; stains = [(x, y, r)]."""
    mat = P.mat_pad_concrete(name, joint=joint, tone=tone, warm=warm)
    nd = e2f.Nodes(mat.node_tree)
    b = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    c = b.inputs["Base Color"].links[0].from_socket
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    mid = nd.noise(0.7, 6.0, 0.65, co)
    for x, y, r in stains:
        d = nd.math("SQRT", nd.math("ADD", nd.math("POWER", nd.math("SUBTRACT", s["X"], x), 2.0), nd.math("POWER", nd.math("SUBTRACT", s["Y"], y), 2.0)))
        d = nd.math("ADD", d, nd.math("MULTIPLY", nd.math("SUBTRACT", mid, 0.5), r * 1.8))
        c = nd.mix(nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, smooth(nd, d, r * 0.3, r)), 0.62), c, rgba(0.045, 0.040, 0.034))
    if lines:
        w = _worn(nd, co, 0.5)
        for x0, y0, x1, y1, hw, k in lines:
            box = lambda e: nd.math("MULTIPLY", _band(nd, s["X"], min(x0, x1) - (hw + e), max(x0, x1) + hw + e), _band(nd, s["Y"], min(y0, y1) - (hw + e), max(y0, y1) + hw + e))
            if k[0] > k[2] * 2:
                c = nd.mix(box(0.09), c, gray(0.05))
            c = nd.mix(nd.math("MULTIPLY", box(0.0), w), c, rgba(*k))
    nd.set(b, "Base Color", c)
    if wet:
        r0 = b.inputs["Roughness"].links[0].from_socket
        nd.set(b, "Roughness", nd.math("SUBTRACT", r0, nd.math("MULTIPLY", wet, smooth(nd, nd.noise(0.06, 6.0, 0.6, co), 0.38, 0.62))))
    return air(mat)


YEL, WHT, RDL = (0.62, 0.39, 0.03), (0.62, 0.62, 0.60), (0.50, 0.035, 0.025)


def rect(col, name, x0, x1, y0, y1, z, mat, cell=60.0):
    g = P.Geo()
    nx, ny = max(1, int((x1 - x0) / cell)), max(1, int((y1 - y0) / cell))
    xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)
    for i in range(nx):
        for j in range(ny):
            g.quad((xs[i], ys[j], z), (xs[i + 1], ys[j], z), (xs[i + 1], ys[j + 1], z), (xs[i], ys[j + 1], z))
    return g.finish(name, col, [mat], recalc=False)


def runway_lamps(col, L, W, step=60.0, halo=0.95, color=(1.0, 0.72, 0.40), on="edge_on", center=False):
    """Edge lamps on both sides: a small post, a bright lens and a soft round halo (camera only). Node `edge_on`."""
    lens = bpy.data.materials.new("edge_lens")
    lens.use_nodes = True
    halo_m = bpy.data.materials.new("edge_halo")
    halo_m.use_nodes = True
    for m, k in ((lens, 14.0), (halo_m, 2.2)):
        nd = e2f.Nodes(m.node_tree)
        v = nd.math("MULTIPLY", value(nd, on), k)
        if m is halo_m:
            f = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"]
            a = nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, f), 10.0), 0.16)
            AF._see_through(m, nd, nd.math("MULTIPLY", a, nd.math("MINIMUM", v, 1.0)), color, v)
        else:
            for n in list(nd.n):
                if n.type == "BSDF_PRINCIPLED":
                    nd.n.remove(n)
            em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*color), "Strength": v})
            nd.l.new(em.outputs[0], next(n for n in nd.n if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
            m.cycles.emission_sampling = "NONE"
    g, h = P.Geo(), P.Geo()
    n = int(2 * L / step)
    for i in range(n + 1):
        x = -L + i * step
        for sy in (-1, 1):
            y = sy * (W + 1.5)
            g.tube((x, y, -0.02), (x, y, 0.26), 0.035, 0, 8)
            Y.rev(g, (x, y, 0.26), (0, 0, 1), [(0, 0.07), (0.05, 0.085), (0.14, 0.07), (0.20, 0.02)], 12, 1)
            h.ball((x, y, 0.36), halo, 0, 18)
    g.finish("edge_lamps", col, [Y.M("yellow"), lens], smooth=True)
    return h.finish("edge_halos", col, [halo_m], smooth=True, recalc=True, shadow=False)


# ----------------------------------------------------------------------------- buildings


def mat_pane(name, tint=(0.03, 0.04, 0.05), see=0.0):
    """Window glass: a dark mirror by day, or see-through with a reflection (see > 0)."""
    mat, nd, b = e2f.material(name, Roughness=0.04, **{"Base Color": rgba(*tint), "Specular IOR Level": 0.8})
    if see:
        out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
        gl = nd.new("ShaderNodeBsdfGlossy", inputs={"Color": gray(0.9), "Roughness": 0.03})
        fr = nd.math("ADD", 0.05, nd.math("MULTIPLY", nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.35}).outputs["Fresnel"], 0.7), clamp=True)
        mx = nd.new("ShaderNodeMixShader")
        nd.l.new(fr, mx.inputs[0])
        nd.l.new(nd.new("ShaderNodeBsdfTransparent", inputs={"Color": gray(see)}).outputs[0], mx.inputs[1])
        nd.l.new(gl.outputs[0], mx.inputs[2])
        nd.l.new(mx.outputs[0], out.inputs["Surface"])
        nd.n.remove(b)
    return mat


def lit(name, color, strength, vname=None, sample=True):
    """An emitter whose strength is strength x a Value node (when vname is given)."""
    m, sock = e2f.mat_emission(name, color, strength)
    if vname:
        nd = e2f.Nodes(m.node_tree)
        nd.l.new(nd.math("MULTIPLY", value(nd, vname), strength), sock)
    if not sample:
        m.cycles.emission_sampling = "NONE"
    return m


def terminal(col, name, L, at, yaw, night=True, doors=()):
    """A glass-fronted terminal wing: local X along the facade (length L), the facade at local y 0 facing -Y, 14 m deep,
    12.6 m high: a plain ground floor with service doors, a tall glazed hall above with real ceiling lights, columns and
    a back wall inside, a deep roof edge."""
    root = e2f.empty(name, at, col)
    root.rotation_euler = (0, 0, yaw)
    mats = [air(e2f.mat_plain(name + "_wall", (0.46, 0.47, 0.475), rough=0.6)), air(e2f.mat_plain(name + "_frame", (0.16, 0.17, 0.18), rough=0.4, metallic=0.5)),
            mat_pane(name + "_glass", see=0.92) if night else air(mat_pane(name + "_glass")), e2f.mat_plain(name + "_floor", (0.20, 0.19, 0.18), rough=0.25),
            e2f.mat_plain(name + "_back", (0.60, 0.50, 0.38), rough=0.7), lit(name + "_strip", (1.0, 0.80, 0.56), 9.0, "lamps_on"),
            air(e2f.mat_plain(name + "_roof", (0.56, 0.57, 0.58), rough=0.5)), e2f.mat_plain(name + "_door", (0.09, 0.10, 0.11), rough=0.5), lit(name + "_bulkhead", (1.0, 0.74, 0.45), 16.0, "lamps_on", False)]
    g = P.Geo()
    h = L / 2
    g.box((0, 7, 2.1), (L, 14, 4.2), 0)
    g.box((0, -0.25, 4.35), (L + 0.4, 0.7, 0.35), 1)
    g.box((0, 6.6, 12.35), (L + 2.4, 17.0, 0.55), 6)
    g.box((0, 6.4, 11.9), (L + 0.6, 14.8, 0.40), 1)
    bay = 3.0
    n = int(L / bay)
    for i in range(n + 1):
        x = -h + L * i / n
        g.box((x, -0.06, 8.1), (0.11, 0.24, 7.2), 1)
        if i % 3 == 0 and night:
            g.tube((x + 0.8, 3.2, 4.3), (x + 0.8, 3.2, 11.7), 0.28, 0, 16)
        if i % 4 == 1:
            g.box((x + 1.5, -0.03, 1.35), (2.2, 0.08, 2.7), 7)
            g.box((x + 1.5, -0.16, 3.05), (0.5, 0.26, 0.16), 8)
    for z in (6.6, 9.0):
        g.box((0, -0.05, z), (L, 0.16, 0.09), 1)
    g.quad((-h, 0.0, 4.5), (h, 0.0, 4.5), (h, 0.0, 11.7), (-h, 0.0, 11.7), 2)
    if night:
        g.box((0, 7, 4.32), (L, 13.8, 0.2), 3)
        g.box((0, 13.6, 8.0), (L, 0.3, 7.4), 4)
        for sx in (-1, 1):
            g.box((sx * (h - 0.1), 7, 8.0), (0.2, 13.6, 7.4), 4)
        for y in (2.4, 5.6, 8.8):
            for i in range(n // 2):
                g.box((-h + (i + 0.5) * 2 * L / n, y, 11.45), (3.6, 0.16, 0.08), 5)
        for i in range(n // 2):                                  # rows of empty seats, backs to the glass
            x = -h + (i + 0.5) * 2 * L / n
            if i % 3:
                g.box((x, 1.7, 4.95), (4.2, 0.10, 0.75), 7)
                g.box((x, 2.0, 4.78), (4.2, 0.55, 0.10), 7)
    else:
        g.box((0, 7, 8.0), (L - 0.4, 13.6, 7.2), 1)
    g.finish(name + "_body", col, mats, parent=root, recalc=False)
    return root


def jet_bridge(col, door=(-5.0, 1.95, 2.62), hub=(9.5, 17.5), face=20.0, name="jet_bridge"):
    """A passenger bridge to the plane's forward left door: fixed walkway from the facade (x = face) to a round hub on a
    column, two telescoping tunnels, the wheeled lift and a cab with its folded canopy pressed to the door. No signs."""
    shell = e2f.mat_plain(name + "_shell", (0.50, 0.515, 0.53), rough=0.42)
    nd = e2f.Nodes(shell.node_tree)
    s = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    mats = [shell, e2f.mat_plain(name + "_steel", (0.20, 0.21, 0.22), rough=0.45, metallic=0.4), e2f.mat_plain(name + "_rubber", (0.022, 0.022, 0.024), rough=0.85), mat_pane(name + "_glass"),
            lit(name + "_win", (1.0, 0.78, 0.52), 2.2, "lamps_on", False), Y.M("yellow"), Y.M("rubber"), lit(name + "_beacon", (1.0, 0.42, 0.04), 6.0, "lamps_on", False)]
    g = P.Geo()
    fl = door[2]
    hz = fl + 1.0                                                  # the hub's floor is a little higher: the tunnel slopes to the door
    cab = Vector((door[0], door[1] + 2.1, fl))
    hb = Vector((hub[0], hub[1], hz))

    def tunnel(a, b, w, h, ribs, mat=0):
        a, b = Vector(a), Vector(b)
        d = b - a
        yaw = math.atan2(d.y, d.x)
        u, v = d.normalized(), Vector((-math.sin(yaw), math.cos(yaw), 0))
        up = Vector((0, 0, 1))
        c = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
        vs = [tuple(p + v * q + up * r) for p in (a, b) for q, r in c]
        g.add(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], mat)
        n = int(d.length / ribs)
        for i in range(n + 1):
            p = a + u * (d.length * i / n)
            for sd in (-1, 1):
                g.beam(p + v * sd * (w / 2 + 0.03) + up * 0.1, p + v * sd * (w / 2 + 0.03) + up * (h - 0.05), 0.07, mat)
        for sd in (-1, 1):
            g.beam(a + v * sd * (w / 2 + 0.05) + up * 0.02, b + v * sd * (w / 2 + 0.05) + up * 0.02, 0.14, 1, h=0.28)
            g.beam(a + v * sd * (w / 2 + 0.05) + up * (h + 0.02), b + v * sd * (w / 2 + 0.05) + up * (h + 0.02), 0.12, 1)
            for i in range(1, n, 2):                               # small windows
                p = a + u * (d.length * (i + 0.5) / n) + v * sd * (w / 2 + 0.012) + up * 1.55
                g.beam(p - u * 0.42, p + u * 0.42, 0.03, 4, h=0.55)
        return u, v

    tunnel((face, hub[1], hz), (hub[0] + 1.6, hub[1], hz), 2.6, 2.75, 1.2)
    Y.rev(g, (hub[0], hub[1], hz - 0.25), (0, 0, 1), [(0, 2.05), (0.25, 2.15), (3.1, 2.15), (3.3, 2.0), (3.45, 0.3)], 40, 0)
    Y.rev(g, (hub[0], hub[1], 0), (0, 0, 1), [(0, 0.95), (0.25, 0.95), (0.3, 0.45), (hz - 0.3, 0.45)], 28, 1)
    d = (cab - hb)
    u = d.normalized()
    mid = hb + d * 0.56
    tunnel(hb + u * 1.7, mid + u * 1.0, 2.75, 2.75, 1.1)
    tunnel(mid, cab - u * 1.2, 2.35, 2.45, 1.1)
    Y.rev(g, cab + Vector((0, 0, -0.2)), (0, 0, 1), [(0, 1.62), (0.2, 1.72), (2.75, 1.72), (2.95, 1.5), (3.0, 0.2)], 36, 0)
    yd = door[1]
    for z0, z1, x in ((fl - 0.1, fl + 2.5, -1.25), (fl - 0.1, fl + 2.5, 1.25)):   # the canopy: black bellows to the skin
        for k in range(5):
            g.box((door[0] + x, yd + 0.10 + k * 0.20, (z0 + z1) / 2), (0.16, 0.12, z1 - z0), 2)
    for k in range(5):
        g.box((door[0], yd + 0.10 + k * 0.20, fl + 2.52), (2.66, 0.12, 0.16), 2)
    g.box((door[0], yd + 0.62, fl - 0.08), (2.6, 1.15, 0.12), 2)
    g.box((door[0] + 1.66, cab.y + 0.2, fl + 1.5), (0.10, 1.3, 1.0), 3)           # the operator's window
    p = hb + d * 0.74                                                              # the lift and its two wheels
    v = Vector((-u.y, u.x, 0)).normalized()
    for sd in (-1, 1):
        q = p + v * sd * 1.55
        g.beam((q.x, q.y, 0.9), (q.x, q.y, q.z + 2.6), 0.34, 1)
        g.beam((q.x, q.y, 0.9), (q.x, q.y, q.z + 0.6), 0.22, 0)
        w = p + v * sd * 0.75
        Y.rev(g, (w.x, w.y, 0.52), v * sd, [(-0.16, 0.44), (-0.12, 0.52), (0.12, 0.52), (0.16, 0.44)], 26, 6)
    a, b = p + v * 1.6, p - v * 1.6
    g.beam((a.x, a.y, 1.15), (b.x, b.y, 1.15), 0.5, 5)
    g.beam((a.x, a.y, p.z - 0.15), (b.x, b.y, p.z - 0.15), 0.4, 1)
    g.ball((p.x, p.y, p.z + 3.15), 0.12, 7, 10)
    st = cab + v * 1.75 + u * -0.8                                                 # the service stair
    g.stair((st.x + 3.2, st.y + 1.9, 0.0), (st.x, st.y + 0.5, fl), (0.5, -0.85, 0), 0.9, 1)
    return g.finish(name, col, mats, smooth=True, angle=30)


def tower(col, x, y, h=42.0, lamps=False, name="control_tower"):
    """A control tower: a slim concrete shaft, a flared neck, the glass cab leaning outward, a flat roof with aerials."""
    g = P.Geo()
    Y.rev(g, (x, y, 0), (0, 0, 1), [(0, 3.6), (h * 0.8, 3.0), (h * 0.88, 4.9), (h * 0.90, 5.3)], 16, 0)
    Y.rev(g, (x, y, h * 0.90), (0, 0, 1), [(0, 4.5), (0.3, 4.5), (3.4, 5.5)], 8, 1)
    Y.rev(g, (x, y, h * 0.90 + 3.4), (0, 0, 1), [(0, 6.1), (0.55, 6.1), (0.7, 5.0)], 8, 2)
    for k in range(8):
        a = 2 * math.pi * k / 8
        g.beam((x + 4.52 * math.cos(a), y + 4.52 * math.sin(a), h * 0.90), (x + 5.55 * math.cos(a), y + 5.55 * math.sin(a), h * 0.90 + 3.4), 0.18, 2)
    for dx, q in ((-1.5, 4.5), (1.2, 6.5), (0.2, 3.0)):
        g.tube((x + dx, y, h * 0.90 + 4.0), (x + dx, y, h * 0.90 + 4.0 + q), 0.06, 2, 6)
    return g.finish(name, col, [air(e2f.mat_plain(name + "_conc", (0.46, 0.45, 0.43), rough=0.8)), lit(name + "_cab", (0.9, 0.75, 0.5), 0.6, "lamps_on", False) if lamps else air(mat_pane(name + "_glass")),
                                air(e2f.mat_plain(name + "_trim", (0.62, 0.62, 0.61), rough=0.5))], smooth=True, angle=30)


def big_hangar(col, name, x, y, yaw, w=70.0, d=55.0, h=19.0, color=(0.44, 0.46, 0.48)):
    """A wide maintenance hangar seen from outside: ribbed siding, tall door leaves, a shallow roof."""
    g = P.Geo()
    for sx in (-1, 1):
        g.box((sx * w / 2, 0, h / 2), (0.4, d, h), 0)
    g.box((0, d / 2, h / 2), (w, 0.4, h), 0)
    g.box((0, -d / 2, h - 1.6), (w, 0.5, 3.2), 0)
    k = 8
    for i in range(k):
        g.box((-w / 2 + w * (i + 0.5) / k, -d / 2 + 0.25 + 0.3 * (i % 2), (h - 3.2) / 2), (w / k + 0.1, 0.25, h - 3.2), 1)
        g.box((-w / 2 + w * (i + 0.5) / k, -d / 2 + 0.10 + 0.3 * (i % 2), (h - 3.2) * 0.36), (w / k * 0.7, 0.08, 1.3), 3)
    g.add([(-w / 2 - 0.6, -d / 2 - 0.6, h), (w / 2 + 0.6, -d / 2 - 0.6, h), (w / 2 + 0.6, d / 2 + 0.6, h), (-w / 2 - 0.6, d / 2 + 0.6, h), (-w / 2 - 0.6, 0, h + 3.0), (w / 2 + 0.6, 0, h + 3.0)],
          [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], 2)
    o = g.finish(name, col, [air(P.mat_siding(name + "_siding", color, rib=9.0)), air(P.mat_siding(name + "_doors", tuple(min(0.7, c * 1.25) for c in color), rib=14.0)),
                             air(e2f.mat_plain(name + "_roof", (0.40, 0.41, 0.42), rough=0.6)), air(mat_pane(name + "_glass"))], recalc=True)
    o.location, o.rotation_euler = (x, y, 0), (0, 0, yaw)
    return o


def light_mast(col, x, y, h=19.0, aim=(0, -1), name="apron_mast", vname="lamps_on"):
    """An apron light mast: a tapered pole and a rack of six floodlights tilted down toward `aim` (glow only)."""
    g = P.Geo()
    g.tube((x, y, 0), (x, y, h), 0.24, 0, 14, r2=0.13)
    g.box((x, y, 0.3), (0.9, 0.9, 0.6), 1)
    a = Vector((aim[0], aim[1], 0)).normalized()
    s = Vector((-a.y, a.x, 0))
    for z in (h - 0.9, h):
        g.beam(Vector((x, y, z)) - s * 1.9, Vector((x, y, z)) + s * 1.9, 0.11, 0)
        for k in (-1.4, 0.0, 1.4):
            c = Vector((x, y, z)) + s * k + a * 0.22
            n = (a * 0.80 - Vector((0, 0, 0.6))).normalized()
            t = n.cross(s).normalized()
            g.add([tuple(c + s * i * 0.44 + t * j * 0.30 - n * 0.16) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [tuple(c + s * i * 0.50 + t * j * 0.36) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                  [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 0)
            g.add([tuple(c + n * 0.01 + s * i * 0.44 + t * j * 0.31) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], 2)
    return g.finish(name, col, [Y.M("galv"), Y.M("conc"), lit(name + "_lamp", (1.0, 0.90, 0.74), 22.0, vname, False)], smooth=True, angle=30)


# ----------------------------------------------------------------------------- vehicles and bits


def _wheel(g, x, y, sd, r, w, m=1, rim=2):
    Y.rev(g, (x, y, r), (0, sd, 0), [(-w, r * 0.9), (-w * 0.85, r), (-w * 0.15, r), (0, r * 0.9), (0.0, r * 0.62)], 28, m)
    Y.rev(g, (x, y, r), (0, sd, 0), [(-w * 0.5, r * 0.62), (-0.03, r * 0.60), (-0.05, r * 0.3), (0.01, r * 0.2), (0.015, 0.01)], 24, rim)


def _vmats(name, color):
    return [Y.mat_vehicle(name + "_paint", color, dirt=0.6), Y.M("rubber"), Y.M("rim"), Y.M("glass"), Y.M("black"), Y.M("yellow"), Y.M("lens"), Y.M("red")]


def pushback(col, at=(0, 0, 0), yaw=0.0, color=(0.66, 0.67, 0.66), name="pushback_tug"):
    """A low pushback tractor, 5.4 m long, empty cab, tow bar eye at the front (+X)."""
    root = e2f.empty(name, at, col)
    root.rotation_euler = (0, 0, yaw)
    g = P.Geo()
    Y.loft(g, [(2.70, 0.50, 0.98, 1.10, 1.06, 0.08), (2.60, 0.36, 1.10, 1.22, 1.18, 0.10), (0.9, 0.34, 1.16, 1.25, 1.20, 0.08), (-2.55, 0.34, 1.16, 1.25, 1.20, 0.08), (-2.70, 0.44, 1.06, 1.16, 1.12, 0.08)], 0)
    Y.loft(g, [(-0.55, 1.10, 1.20, 0.62, 0.60, 0.05), (-0.62, 1.10, 1.95, 0.62, 0.55, 0.08), (-1.75, 1.10, 1.95, 0.62, 0.55, 0.08), (-1.85, 1.10, 1.20, 0.62, 0.60, 0.05)], 0)
    for sd in (-1, 1):
        g.box((-1.2, sd * 0.60, 1.56), (0.90, 0.05, 0.50), 3)
        for x in (1.65, -1.65):
            _wheel(g, x, sd * 1.27, sd, 0.47, 0.34)
            Y.rev(g, (x, sd * 1.0, 0.50), (0, sd, 0), [(0, 0.56), (0.255, 0.56), (0.258, 0.54)], 28, 4)
        g.box((2.66, sd * 0.85, 0.82), (0.10, 0.26, 0.14), 6)
        g.box((-2.70, sd * 0.95, 0.85), (0.06, 0.16, 0.16), 7)
        g.box((0, sd * 1.235, 0.44), (2.2, 0.04, 0.16), 5)
    g.box((-0.56, 0, 1.58), (0.06, 1.0, 0.48), 3)
    g.box((-1.82, 0, 1.58), (0.06, 1.0, 0.46), 3)
    g.box((1.0, 0, 1.17), (1.5, 1.5, 0.05), 4)
    for k in range(6):
        g.box((0.4 + k * 0.24, 0, 1.20), (0.05, 1.4, 0.03), 0)
    g.box((2.78, 0, 0.55), (0.22, 0.5, 0.22), 4)
    g.tube((-1.2, 0, 1.95), (-1.2, 0, 2.12), 0.07, 5, 12)
    g.finish(name + "_body", col, _vmats(name, color), smooth=True, parent=root, angle=32)
    return root


def tow_bar(col, a, b, name="tow_bar"):
    g = P.Geo()
    a, b = Vector(a), Vector(b)
    g.tube(a, b, 0.06, 0, 14)
    for p in (a, b):
        g.ball(p, 0.10, 1, 12)
    m = a.lerp(b, 0.35)
    for sd in (-1, 1):
        g.beam((m.x, m.y, m.z), (m.x, m.y + sd * 0.45, 0.17), 0.05, 1)
        _wheel(g, m.x, m.y + sd * 0.48, sd, 0.17, 0.10, 2, 1)
    return g.finish(name, col, [Y.M("yellow"), Y.M("frame"), Y.M("rubber")], smooth=True, angle=35)


def baggage_train(col, at=(0, 0, 0), yaw=0.0, carts=2, color=(0.62, 0.63, 0.62), name="baggage"):
    """A small baggage tractor with empty covered carts behind it (+X is forward). Curtains drawn back, no bags."""
    root = e2f.empty(name, at, col)
    root.rotation_euler = (0, 0, yaw)
    g = P.Geo()
    Y.loft(g, [(1.55, 0.42, 0.85, 0.60, 0.56, 0.08), (1.45, 0.30, 1.00, 0.66, 0.62, 0.10), (0.45, 0.30, 1.05, 0.68, 0.64, 0.08), (0.40, 0.30, 0.62, 0.68, 0.66, 0.05), (-1.0, 0.30, 0.62, 0.68, 0.66, 0.05), (-1.45, 0.34, 0.80, 0.66, 0.62, 0.06)], 0)
    g.box((-0.55, 0, 0.78), (0.50, 1.0, 0.14), 4)
    g.box((-0.82, 0, 1.05), (0.10, 1.0, 0.50), 4)
    g.tube((0.42, 0.28, 0.98), (0.15, 0.28, 1.20), 0.02, 4, 8)
    Y.rev(g, (0.14, 0.28, 1.20), (-0.75, 0, 0.66), [(0, 0.17), (0.02, 0.19), (0.04, 0.17)], 22, 4)
    for sd in (-1, 1):
        for x, h0 in ((0.38, 1.0), (-1.05, 0.62)):
            g.beam((x, sd * 0.58, h0), (x, sd * 0.55, 1.92), 0.05, 4)
        for x in (1.0, -0.98):
            _wheel(g, x, sd * 0.72, sd, 0.30, 0.22)
        g.box((1.53, sd * 0.42, 0.74), (0.06, 0.16, 0.12), 6)
    g.box((-0.33, 0, 1.95), (1.65, 1.28, 0.06), 0)
    for c in range(carts):
        x0 = -2.4 - 1.7 - c * 4.1
        g.box((x0, 0, 0.48), (3.1, 1.5, 0.12), 4)
        g.box((x0, 0, 2.02), (3.2, 1.62, 0.07), 0)
        for sx in (-1, 1):
            g.box((x0 + sx * 1.53, 0, 1.27), (0.05, 1.46, 1.44), 0)
            for sd in (-1, 1):
                _wheel(g, x0 + sx * 1.0, sd * 0.66, sd, 0.22, 0.14)
                for k in range(5):                                # the drawn curtain's folds
                    g.tube((x0 + sx * (1.46 - k * 0.07), sd * 0.74, 0.58), (x0 + sx * (1.46 - k * 0.07), sd * 0.74, 1.98), 0.035, 4, 7)
        g.box((x0, 0, 1.25), (0.05, 1.40, 1.40), 0)
        g.beam((x0 + 1.55, 0, 0.40), (x0 + 2.45, 0, 0.40), 0.06, 4)
    g.finish(name + "_body", col, _vmats(name, color), smooth=True, parent=root, angle=32)
    return root


def cones(col, spots, name="cones"):
    g = P.Geo()
    for x, y in spots:
        g.box((x, y, 0.02), (0.38, 0.38, 0.04), 1)
        Y.rev(g, (x, y, 0.04), (0, 0, 1), [(0, 0.14), (0.22, 0.105)], 18, 0, False)
        Y.rev(g, (x, y, 0.26), (0, 0, 1), [(0, 0.105), (0.14, 0.078)], 18, 2, False)
        Y.rev(g, (x, y, 0.40), (0, 0, 1), [(0, 0.078), (0.28, 0.03), (0.29, 0.0)], 18, 0, False)
    return g.finish(name, col, [e2f.mat_plain(name + "_orange", (0.72, 0.13, 0.015), rough=0.5), Y.M("black"), e2f.mat_plain(name + "_band", (0.72, 0.72, 0.70), rough=0.4)], smooth=True, angle=30)


def chocks(col, spots, name="chocks"):
    g = P.Geo()
    for x, y in spots:
        for sx in (-1, 1):
            g.add([(x + sx * 0.52, y - 0.35, 0), (x + sx * 0.80, y - 0.35, 0), (x + sx * 0.72, y - 0.35, 0.17), (x + sx * 0.52, y + 0.35, 0), (x + sx * 0.80, y + 0.35, 0), (x + sx * 0.72, y + 0.35, 0.17)],
                  [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], 0)
    return g.finish(name, col, [Y.M("yellow")])


# ----------------------------------------------------------------------------- the maintenance hangar, inside

HX, HY, HH = 54.0, 42.0, 21.0            # half length along X, half depth along Y, height under the trusses
RING = 17.0                              # the turntable's radius


def mat_floor(name="hangar_floor"):
    """Pale sealed floor: a soft sheen, faint tire tracks, painted aisle lines and a marked ring round the turntable."""
    mat, nd, b = e2f.material(name)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    slow, mid, fine = nd.noise(0.12, 5.0, 0.55, co), nd.noise(0.8, 6.0, 0.6, co), nd.noise(9.0, 4.0, 0.6, co)
    c = nd.mix(smooth(nd, slow, 0.3, 0.7), rgba(0.135, 0.145, 0.152), rgba(0.190, 0.200, 0.206))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, mid, 0.5, 0.8), 0.25), c, rgba(0.085, 0.085, 0.083))
    st = nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (0.05, 1.6, 1.0)))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, st, 0.60, 0.74), 0.30), c, gray(0.10))
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", s["X"], 2.0), nd.math("POWER", s["Y"], 2.0)))
    joint = nd.math("MAXIMUM", *[nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", s[a], 100.0), 6.0)), 0.0025) for a in "XY"])
    c = nd.mix(nd.math("MULTIPLY", joint, 0.7), c, gray(0.05))
    ax, ay = nd.math("ABSOLUTE", s["X"]), nd.math("ABSOLUTE", s["Y"])
    yel = nd.math("MAXIMUM", nd.math("MULTIPLY", _band(nd, ax, 44.0, 44.14), nd.math("LESS_THAN", ay, 34.14)), nd.math("MULTIPLY", _band(nd, ay, 34.0, 34.14), nd.math("LESS_THAN", ax, 44.14)))
    yel = nd.math("MAXIMUM", yel, _band(nd, r, 22.4, 22.54))
    wear = _worn(nd, co, 0.35)
    c = nd.mix(nd.math("MULTIPLY", yel, wear), c, rgba(0.66, 0.43, 0.03))
    th = nd.math("DIVIDE", nd.math("ARCTAN2", s["Y"], s["X"]), 2 * math.pi)
    hz = nd.math("MULTIPLY", _band(nd, r, RING + 0.18, RING + 0.62), nd.math("LESS_THAN", nd.math("FRACT", nd.math("ADD", nd.math("MULTIPLY", th, 110.0), nd.math("MULTIPLY", r, 0.9))), 0.5))
    c = nd.mix(_band(nd, r, RING + 0.18, RING + 0.62), c, gray(0.045))
    c = nd.mix(nd.math("MULTIPLY", hz, wear), c, rgba(0.66, 0.43, 0.03))
    nd.set(b, "Base Color", c)
    nd.set(b, "Roughness", nd.math("ADD", 0.16, nd.math("MULTIPLY", mid, 0.26)))
    nd.set(b, "Coat Weight", 0.3)
    nd.set(b, "Coat Roughness", 0.08)
    nd.set(b, "Normal", nd.bump(slow, strength=0.05, distance=0.05))
    return mat


def turntable(col, parent):
    """The turning floor: a shallow steel-edged disc (radius RING) with radial plate joints and a painted cross line."""
    mat, nd, b = e2f.material("turntable_plate", Metallic=0.0)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", s["X"], 2.0), nd.math("POWER", s["Y"], 2.0)))
    th = nd.math("DIVIDE", nd.math("ARCTAN2", s["Y"], s["X"]), 2 * math.pi)
    mid = nd.noise(0.9, 6.0, 0.6, co)
    cell = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    v = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("FLOOR", nd.math("MULTIPLY", th, 24.0)), v.inputs["X"])
    nd.l.new(nd.math("FLOOR", nd.math("DIVIDE", r, RING / 4)), v.inputs["Y"])
    nd.l.new(v.outputs[0], cell.inputs["Vector"])
    c = nd.mix(cell.outputs["Value"], rgba(0.085, 0.094, 0.104), rgba(0.118, 0.128, 0.138))
    c = nd.mix(nd.math("MULTIPLY", mid, 0.4), c, gray(0.055))
    fr = nd.math("FRACT", nd.math("MULTIPLY", th, 24.0))
    jr = nd.math("LESS_THAN", nd.math("MULTIPLY", nd.math("MINIMUM", fr, nd.math("SUBTRACT", 1.0, fr)), nd.math("MULTIPLY", r, 2 * math.pi / 24)), 0.018)
    jc = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", r, RING / 4)), 0.008)
    c = nd.mix(nd.math("MULTIPLY", nd.math("MAXIMUM", jr, jc), 0.85), c, gray(0.02))
    line = nd.math("LESS_THAN", nd.math("ABSOLUTE", s["Y"]), 0.08)
    c = nd.mix(nd.math("MULTIPLY", line, _worn(nd, co, 0.4)), c, rgba(0.66, 0.43, 0.03))
    nd.set(b, "Base Color", c)
    nd.set(b, "Roughness", nd.math("ADD", 0.26, nd.math("MULTIPLY", mid, 0.22)))
    steel = e2f.mat_plain("turntable_rim", (0.45, 0.46, 0.47), rough=0.28, metallic=1.0)
    g = P.Geo()
    Y.rev(g, (0, 0, -0.02), (0, 0, 1), [(0.0, RING - 0.10), (0.032, RING - 0.10)], 160, 0)
    g.ring((0, 0), RING - 0.10, RING + 0.06, -0.02, 0.020, 1, 160)
    return g.finish("turntable", col, [mat, steel], parent=parent)


def hangar_inside(col, night=False, open_=(8.0, 32.0)):
    """The hangar shell seen from inside: door wall on +Y (open between the two x values), trusses, lights, walls, docks."""
    g = P.Geo()
    wall = P.mat_siding("hangar_wall", (0.235, 0.270, 0.295), rib=6.0)
    door = P.mat_siding("hangar_door", (0.290, 0.325, 0.345), rib=4.0)
    steel = e2f.mat_plain("hangar_steel", (0.34, 0.36, 0.375), rough=0.45)
    roof = e2f.mat_plain("hangar_roof", (0.17, 0.185, 0.20), rough=0.7)
    lower = e2f.mat_plain("hangar_dado", (0.075, 0.125, 0.170), rough=0.45)
    lamp = lit("hangar_lamp", (1.0, 0.965, 0.90), 0.0 if night else 8.0, "lights_on")
    wind = e2f.mat_plain("hangar_light_sheet", (0.62, 0.66, 0.68), rough=0.5, **{"Emission Color": rgba(0.80, 0.90, 1.0), "Emission Strength": 0.02 if night else 1.1})
    mats = [wall, door, steel, roof, lower, lamp, wind, Y.M("yellow"), e2f.mat_plain("hangar_red", (0.42, 0.02, 0.015), rough=0.35), Y.M("black"), e2f.mat_plain("hangar_cabinet", (0.10, 0.16, 0.22), rough=0.4)]
    top = HH + 5.0
    for sx in (-1, 1):
        g.box((sx * (HX + 0.2), 0, top / 2), (0.4, 2 * HY, top), 0)
        g.box((sx * (HX - 0.03), 0, 1.5), (0.10, 2 * HY - 0.4, 3.0), 4)
        g.box((sx * (HX - 0.02), 0, HH - 2.6), (0.06, 2 * HY - 6, 2.6), 6)
    g.box((0, -HY - 0.2, top / 2), (2 * HX, 0.4, top), 0)
    g.box((0, -HY + 0.03, 1.5), (2 * HX - 0.4, 0.10, 3.0), 4)
    g.box((0, 0, top + 0.1), (2 * HX + 1, 2 * HY + 1, 0.2), 3)
    dh = 16.5                                                       # the door opening's height
    g.box((0, HY + 0.2, (top + dh) / 2), (2 * HX, 0.4, top - dh), 0)
    g.box((0, HY - 0.15, dh + 0.3), (2 * HX, 0.5, 0.7), 2)
    lw = 9.0                                                        # door leaves, parked to the sides of the opening
    a, b = open_
    xs = [(-HX + lw * (i + 0.5), i) for i in range(12)]
    for x, i in xs:
        inside = a < x < b
        if inside:
            x = (a - lw / 2 - 0.3) if x < (a + b) / 2 else (b + lw / 2 + 0.3)
        y = HY + 0.10 + (0.45 if i % 2 else 0.0) + (0.9 if inside else 0.0)
        g.box((x, y, dh / 2), (lw + 0.1, 0.22, dh), 1)
        for sx in (-1, 1):
            g.box((x + sx * (lw / 2 - 0.15), y - 0.16, dh / 2), (0.28, 0.14, dh), 2)
        for z in (0.5, 5.4, 10.8, 16.0):
            g.box((x, y - 0.15, z), (lw - 0.5, 0.10, 0.22), 2)
        g.box((x, y - 0.13, 13.4), (lw * 0.72, 0.03, 1.5), 6)
    for x in np.arange(-HX + 6, HX, 12.0):                          # trusses across the span, columns, purlins
        Y.lat_beam(g, (x, -HY, HH + 2.0), (x, HY, HH + 2.0), 0.9, 3.0, 3.5, 0.20, 2)
        for sy in (-1, 1):
            g.box((x, sy * (HY - 0.45), (HH + 1) / 2), (0.55, 0.45, HH + 1), 2)
    for y in np.arange(-HY + 7, HY, 7.0):
        g.beam((-HX, y, HH + 4.2), (HX, y, HH + 4.2), 0.16, 2, h=0.32)
    for x in np.arange(-HX + 12, HX - 6, 12.0):                     # the lights: long soft panels between the trusses
        for y in np.arange(-HY + 8.0, HY - 4, 11.0):
            g.box((x, y, HH + 0.75), (1.5, 6.4, 0.10), 5)
            g.box((x, y, HH + 0.86), (1.7, 6.6, 0.10), 2)
            for sy in (-1, 1):
                g.beam((x, y + sy * 2.6, HH + 0.9), (x, y + sy * 2.6, HH + 4.2), 0.03, 2)
    g.beam((-HX, -HY + 3.0, HH - 0.6), (HX, -HY + 3.0, HH - 0.6), 0.5, 7, h=0.9)      # a crane rail and its bridge
    g.beam((-HX, HY - 3.0, HH - 0.6), (HX, HY - 3.0, HH - 0.6), 0.5, 7, h=0.9)
    for dx in (-0.9, 0.9):
        g.beam((-40 + dx, -HY + 3, HH + 0.1), (-40 + dx, HY - 3, HH + 0.1), 0.4, 7, h=1.0)
    rng = random.Random(4)
    for sx in (-1, 1):                                               # cabinets, racks and docks along the walls
        y = -HY + 5
        while y < HY - 6:
            w, h = rng.choice(((1.2, 2.0), (2.4, 1.1), (1.8, 2.2), (3.0, 1.0)))
            g.box((sx * (HX - 0.75), y, h / 2), (0.9, w, h), 10)
            for k in range(int(h / 0.28)):
                g.box((sx * (HX - 1.21), y, 0.16 + k * 0.28), (0.02, w * 0.9, 0.012), 2)
            y += w + rng.uniform(0.3, 3.5)
        g.box((sx * (HX - 0.25), -12, 1.2), (0.3, 0.5, 0.9), 8)
        g.box((sx * (HX - 0.25), 20, 1.2), (0.3, 0.5, 0.9), 8)
    for x in (-50, -47, 43, 46.5, 50):
        g.box((x, HY - 2.2, 1.0), (1.7, 0.9, 2.0), 10)
    g.finish("hangar_shell", col, mats, recalc=True)
    for i, (x, y, yaw, h) in enumerate(((-38, 30, 0.2, 4.4), (-44, 14, 1.4, 3.2), (43, 24, 2.9, 3.2), (-46, -6, 1.5, 4.4), (47, -4, 1.6, 2.4))):
        dock_stair(col, x, y, yaw, h, f"dock_stair_{i}")
    return mats


def dock_stair(col, x, y, yaw, h, name):
    """A rolling maintenance stair with a platform and rails."""
    g = P.Geo()
    L = h * 0.95
    g.stair((-L / 2 - 0.6, 0, 0.35), (L / 2 - 0.6, 0, h), (0, 1, 0), 1.0, 0, 0.26)
    g.box((L / 2 + 0.3, 0, h), (1.8, 1.3, 0.07), 1)
    for sy in (-0.6, 0.6):
        g.rail([(L / 2 - 0.6, sy, h), (L / 2 + 1.2, sy, h)], 0, post=0.9)
        for xx in (L / 2 - 0.55, L / 2 + 1.15):
            g.beam((xx, sy, 0.25), (xx, sy, h), 0.07, 0)
        g.beam((-L / 2 - 0.6, sy, 0.25), (L / 2 + 1.2, sy, 0.25), 0.08, 0)
        g.beam((L / 2 - 0.55, sy, 0.3), (L / 2 + 1.15, sy, h - 0.2), 0.05, 0)
        for xx in (-L / 2 - 0.4, L / 2 + 1.0):
            _wheel(g, xx, sy + 0.04, 1, 0.13, 0.07, 2, 1)
    g.rail([(L / 2 + 1.2, -0.6, h), (L / 2 + 1.2, 0.6, h)], 0, post=0.6)
    o = g.finish(name, col, [Y.M("yellow"), Y.M("alu"), Y.M("black")], recalc=True)
    o.location, o.rotation_euler = (x, y, 0), (0, 0, yaw)
    return o


def placard(col, at, yaw, letter="B", stamp="CHOSEN", name="placard"):
    """A floor stand with a white board 1.5 x 2.0 m (its face toward local -Y): one big letter, and a stamp mark (its own
    empty, hidden small until airport.stamp keys it)."""
    root = e2f.empty(name, at, col)
    root.rotation_euler = (0, 0, yaw)
    g = P.Geo()
    Y.rev(g, (0, 0, 0), (0, 0, 1), [(0, 0.55), (0.05, 0.55), (0.07, 0.50), (0.08, 0.05)], 40, 1)
    g.tube((0, 0.03, 0.05), (0, 0.03, 1.2), 0.035, 1, 14)
    g.box((0, 0, 1.95), (1.56, 0.05, 2.06), 1)
    g.box((0, -0.03, 1.95), (1.48, 0.02, 1.98), 0)
    g.finish(name + "_stand", col, [e2f.mat_plain(name + "_board", (0.78, 0.78, 0.76), rough=0.45), e2f.mat_plain(name + "_frame", (0.10, 0.105, 0.11), rough=0.35, metallic=0.5)], parent=root, smooth=True, angle=30)
    ink = e2f.mat_plain(name + "_ink", (0.022, 0.030, 0.045), rough=0.6)
    t = e2f.text(name + "_letter", letter, 1.50, (0, -0.045, 1.60), 0, col, ink, extrude=0.002)
    t.parent = root
    st = e2f.empty(name + "_stamp", (0.02, -0.056, 1.34), col)
    st.parent = root
    st.rotation_euler = (0, math.radians(-9), 0)
    blue = e2f.mat_plain(name + "_stamp_ink", (0.020, 0.085, 0.300), rough=0.6)
    s = e2f.text(name + "_stamp_word", stamp, 0.27, (0, 0, -0.095), 0, col, blue, extrude=0.002)
    bpy.context.view_layer.update()
    w = max(0.4, s.dimensions.x)
    k = min(1.0, 1.16 / w)
    s.scale = (k, k, k)
    s.parent = st
    fr = P.Geo()
    W, H = w * k / 2 + 0.07, 0.20
    for sz in (-1, 1):
        fr.box((0, 0, sz * H), (2 * W + 0.035, 0.005, 0.035), 0)
        fr.box((sz * W, 0, 0), (0.035, 0.005, 2 * H + 0.035), 0)
    pl = P.Geo()
    pl.box((0, 0.004, 0), (2 * W, 0.003, 2 * H), 0)
    fr.finish(name + "_stamp_frame", col, [blue], parent=st)
    pl.finish(name + "_stamp_ground", col, [e2f.mat_plain(name + "_stamp_paper", (0.74, 0.75, 0.76), rough=0.5)], parent=st)
    return root, st


def tool_cart(col, at, yaw, tags=("", ""), name="tool_cart"):
    """A steel work cart 1.3 x 0.75 m, top at 0.92: two small aircraft units, each with a tied paper tag, and tools."""
    root = e2f.empty(name, at, col)
    root.rotation_euler = (0, 0, yaw)
    red = P.mat_steel(name + "_paint", (0.085, 0.135, 0.185), rough=0.4, metallic=0.1, rust=0.12)
    mats = [red, Y.M("alu"), Y.M("black"), Y.M("chrome"), e2f.mat_plain(name + "_mat", (0.035, 0.038, 0.042), rough=0.85), Y.M("rubber"), e2f.mat_plain(name + "_unit", (0.16, 0.165, 0.17), rough=0.42, metallic=0.3),
            e2f.mat_plain(name + "_brass", (0.62, 0.43, 0.17), rough=0.28, metallic=1.0), e2f.mat_plain(name + "_grip", (0.05, 0.12, 0.30), rough=0.5)]
    g = P.Geo()
    g.box((0, 0, 0.89), (1.30, 0.75, 0.05), 0)
    g.box((0, 0, 0.918), (1.22, 0.67, 0.008), 4)
    for sy in (-1, 1):
        g.box((0, sy * 0.365, 0.935), (1.30, 0.02, 0.05), 0)
    for sx in (-1, 1):
        g.box((sx * 0.64, 0, 0.935), (0.02, 0.75, 0.05), 0)
    g.box((0, 0, 0.60), (1.22, 0.68, 0.50), 0)
    for k in range(4):
        g.box((0, -0.345, 0.79 - 0.125 * k), (1.14, 0.012, 0.112), 0)
        g.beam((-0.42, -0.372, 0.815 - 0.125 * k), (0.42, -0.372, 0.815 - 0.125 * k), 0.016, 3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.beam((sx * 0.60, sy * 0.33, 0.16), (sx * 0.60, sy * 0.33, 0.90), 0.05, 0)
            _wheel(g, sx * 0.60, sy * 0.33 + 0.02, 1, 0.08, 0.05, 5, 3)
    g.box((0, 0, 0.20), (1.22, 0.68, 0.03), 0)
    g.tube((0.66, -0.33, 1.02), (0.66, 0.33, 1.02), 0.016, 3, 12)
    T = 0.922
    # unit 1: a round instrument case with a flange and two connectors; unit 2: a square box with fittings
    Y.rev(g, (-0.33, 0.10, T), (0, 0, 1), [(0, 0.098), (0.010, 0.105), (0.018, 0.105), (0.022, 0.085), (0.155, 0.085), (0.165, 0.075), (0.166, 0.02)], 44, 6)
    for dx in (-0.035, 0.035):
        Y.rev(g, (-0.33 + dx, 0.10, T + 0.165), (0, 0, 1), [(0, 0.021), (0.03, 0.021), (0.032, 0.017), (0.034, 0.003)], 20, 7)
    for k in range(6):
        a = math.pi * k / 3
        Y.rev(g, (-0.33 + 0.094 * math.cos(a), 0.10 + 0.094 * math.sin(a), T + 0.018), (0, 0, 1), [(0, 0.007), (0.006, 0.007), (0.007, 0.001)], 6, 3)
    g.box((0.13, 0.12, T + 0.075), (0.24, 0.17, 0.15), 6)
    g.box((0.13, 0.12, T + 0.004), (0.30, 0.19, 0.008), 1)
    g.box((0.13, 0.12, T + 0.152), (0.20, 0.13, 0.006), 1)
    for dx in (-0.06, 0.02, 0.08):
        Y.rev(g, (0.13 + dx, 0.034, T + 0.085), (0, -1, 0), [(0, 0.019), (0.03, 0.019), (0.032, 0.014), (0.045, 0.014), (0.046, 0.003)], 20, 7)
    # tools: two open wrenches, a screwdriver, a ratchet
    for x, y, L, a in ((-0.20, -0.17, 0.24, 0.15), (-0.14, -0.235, 0.19, 0.10)):
        c, s_ = math.cos(a), math.sin(a)
        g.box((x, y, T + 0.006), (L, 0.020, 0.008), 3, a)
        for e in (-1, 1):
            px, py = x + e * c * L / 2, y + e * s_ * L / 2
            g.ring((px + e * c * 0.014, py + e * s_ * 0.014), 0.012, 0.026, T + 0.001, T + 0.011, 3, 20, a + (0 if e > 0 else math.pi) + 0.75, a + (0 if e > 0 else math.pi) + 2 * math.pi - 0.75)
    Y.rev(g, (0.12, -0.20, T + 0.018), (1, 0.12, 0), [(0, 0.008), (0.005, 0.017), (0.10, 0.018), (0.115, 0.010), (0.12, 0.0045), (0.25, 0.0045), (0.252, 0.002)], 16, 8)
    Y.rev(g, (0.36, -0.13, T + 0.022), (0.3, 1, 0), [(0, 0.014), (0.11, 0.015), (0.115, 0.008), (0.20, 0.008), (0.205, 0.022), (0.245, 0.022), (0.25, 0.005)], 18, 3)
    g.finish(name + "_body", col, mats, smooth=True, parent=root, angle=32)
    paper = e2f.mat_plain(name + "_tag", (0.70, 0.58, 0.36), rough=0.8)
    ink = e2f.mat_plain(name + "_tag_ink", (0.02, 0.02, 0.025), rough=0.7)
    for i, (x, y, z, tx, ty, ya) in enumerate(((-0.33, 0.03, T + 0.13, -0.40, -0.16, 0.12), (0.13, 0.03, T + 0.10, 0.06, -0.10, -0.10))):
        q = P.Geo()
        w, h = 0.135, 0.075                                       # the tag leans on the cart's top, tilted up to the camera
        q.add([(-w / 2, -h / 2, 0), (w / 2 - 0.02, -h / 2, 0), (w / 2, -h / 2 + 0.02, 0), (w / 2, h / 2 - 0.02, 0), (w / 2 - 0.02, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3, 4, 5)], 0)
        for k in range(3 if not tags[i] else 1):
            q.box((-0.012, (0.016 if not tags[i] else -0.024) - 0.017 * k, 0.0004), (w * 0.66, 0.0022, 0.0004), 1)
        q.ring((w / 2 - 0.016, 0), 0.004, 0.008, 0.0, 0.0008, 1, 18)
        o = q.finish(f"{name}_tag_{i}", col, [paper, ink], parent=root)
        o.location, o.rotation_euler = (tx, ty, T + 0.040), (math.radians(52), 0, ya)
        if tags[i]:
            t = e2f.text(f"{name}_tag_word_{i}", tags[i], 0.034, (-0.012, -0.006, 0.0008), 0, col, ink, extrude=0.0)
            t.data.bevel_depth = 0
            t.rotation_euler = (0, 0, 0)
            t.parent = o
        s = P.Geo()
        end = Vector((tx, ty, T + 0.040)) + Vector((math.cos(ya) * (w / 2 - 0.016), math.sin(ya) * (w / 2 - 0.016), 0))
        s.hose((x, y, z), tuple(end), 0.02, 0.0013, 0, 10, 6)
        s.finish(f"{name}_string_{i}", col, [e2f.mat_plain(f"{name}_string", (0.55, 0.50, 0.40), rough=0.9)], parent=root)
    return root


def work_light(col, at, aim, name="work_light"):
    """A tripod work light: one bright head (node `work_on`), aimed at a point. Returns the lamp object."""
    x, y, _ = at
    g = P.Geo()
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        g.tube((x, y, 0.75), (x + 0.55 * math.cos(a), y + 0.55 * math.sin(a), 0.0), 0.016, 0, 10)
    g.tube((x, y, 0.45), (x, y, at[2] - 0.12), 0.019, 0, 12)
    c = Vector(at)
    n = (Vector(aim) - c).normalized()
    s = n.cross(Vector((0, 0, 1))).normalized()
    t = s.cross(n)
    pt = lambda d, w, h: [tuple(c + n * d + s * i * w + t * j * h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    g.add(pt(-0.07, 0.11, 0.08) + pt(0.04, 0.17, 0.125), [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 1)
    g.add(pt(0.035, 0.155, 0.110), [(0, 1, 2, 3)], 2)
    for k in range(5):
        a = c - n * 0.075 - s * 0.09 + s * 0.045 * k
        g.beam(a - t * 0.07, a + t * 0.07, 0.008, 1, h=0.03)
    g.beam(c - s * 0.19, c - s * 0.19 - Vector((0, 0, 0.14)), 0.015, 0)
    g.beam(c + s * 0.19, c + s * 0.19 - Vector((0, 0, 0.14)), 0.015, 0)
    g.beam(c - s * 0.19 - Vector((0, 0, 0.14)), c + s * 0.19 - Vector((0, 0, 0.14)), 0.015, 0)
    g.finish(name, col, [Y.M("yellow"), Y.M("black"), lit(name + "_lens", (1.0, 0.90, 0.72), 30.0, "work_on", False)], smooth=True, angle=30)
    o = e2f.area_light(name + "_lamp", tuple(c + n * 0.08), aim, (0.32, 0.24), 200.0, (1.0, 0.88, 0.70), col, spread=130)
    return o


def haze_low(col, radius, color, strength, alpha):
    """A wall of low haze round the field at `radius` (AF.haze_ring from the ground up)."""
    return AF.haze_ring(col, f"haze_{int(radius)}", radius, 0.0, color, strength, alpha, up=0.055, down=0.01)
