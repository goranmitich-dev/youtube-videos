"""Solar Superstorm (video 16, photoreal remake), set TOWN part 2 (key "land"): the pieces land.py puts together.
Meters; a machine's front points to +X, the ground is z = 0.

tractor(col, at=(0,0,0), yaw=0.0, scale=1.0, planter=True) -> dict
    A generic modern farm tractor (plain green paint, pale gray rims, dark glass, nobody in it, no lettering) with an
    8-row planter behind it (rows 0.76 m apart, 6.1 m wide). `yaw` in radians. The origin (at) is on the ground under
    the REAR axle; the tractor reaches from x = -1.3 to 4.2, 2.9 m high; the planter from -6.0 to -1.3.
    Keys: "root" (empty: move and turn this), "wheels" [(object, radius), ...] (spin about their local Y: rolling
    forward by d meters is rotation_euler[1] += d / radius; roll(T, meters, frame) does it), "planter" (empty at the
    hitch, x = -1.3: turn its local Z to let the planter trail in a curve; None without a planter), "lamps" (the
    emission-strength socket of the head and work lights: 0.6 in daylight, about 40 at night), "beam_from" (local points of
    the two headlights, for spot lights), "mats".
    Materials are shared: a second tractor in the scene uses the same ones (and the same lamps socket).
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import pad as P  # noqa: E402

ROW = 0.76               # between two planted rows
ROWS = 8                 # rows of one pass of the planter
PASS = ROW * ROWS        # 6.08 m: from one pass to the next
HITCH = -1.3             # x of the hitch pin
SEED_X = -3.75           # x where the planter closes the seed trench behind it (the planted rows start here)


# ----------------------------------------------------------------------------- shading helpers


def smooth(nd, x, a, b):
    """Smoothstep from 0 at a to 1 at b (a may be larger than b)."""
    n = nd.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    nd.set(n, "Value", x)
    flip = a > b
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = (b, a) if flip else (a, b)
    if flip:
        n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = 1.0, 0.0
    return n.outputs["Result"]


def attr(nd, name, out="Fac"):
    return nd.new("ShaderNodeAttribute", attribute_name=name).outputs[out]


def mul(nd, a, b):
    """Color times a color or a number."""
    n = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    n.inputs["Factor"].default_value = 1.0
    a, b = (e2f.gray(q) if isinstance(q, (int, float)) else q for q in (a, b))
    nd.set(n, "A", a)
    nd.set(n, "B", b)
    return n.outputs["Result"]


def value(nd, name, v=0.0):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


# ----------------------------------------------------------------------------- numpy noise and meshes


def fbm(x, y, scale, octaves=4, gain=0.5, seed=0.0):
    """Layered smooth noise on numpy arrays, about -1..1."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    out, amp, tot = 0.0, 1.0, 0.0
    for k in range(octaves):
        out = out + amp * (P._vnoise(x + 17.3 * k, y - 9.1 * k, scale * 2.03 ** k, seed + 3.7 * k) * 2 - 1)
        tot += amp
        amp *= gain
    return out / tot


def mesh_np(name, verts, faces, col, mats, attrs=None, smooth_shade=True, shadow=True):
    """A mesh from numpy arrays (faces: (n, 3) or (n, 4)); attrs {name: float per vertex}."""
    verts, faces = np.asarray(verts, np.float32), np.asarray(faces, np.int32)
    k = faces.shape[1]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), k, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(faces), smooth_shade))
    me.update(calc_edges=True)
    for n, v in (attrs or {}).items():
        a = me.attributes.new(n, "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(v, np.float32).ravel())
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.visible_shadow = shadow
    return e2f.link(o, col)


def grid_faces(nu, nv, flip=False):
    """Quads of a (nu x nv) grid of vertices stored row by row (u outer, v inner)."""
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij")
    a = (i * nv + j).ravel()
    q = np.stack([a, a + nv, a + nv + 1, a + 1], 1)
    return q[:, ::-1] if flip else q


def tube_np(pts, r, n=8):
    """Vertices, quads and the arc length at each vertex of a round tube along pts; r is a number or one per point."""
    p = np.asarray(pts, float)
    r = np.broadcast_to(np.asarray(r, float), (len(p),))
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    ref = np.where(np.abs(t[:, 2:3]) < 0.9, np.array([[0, 0, 1.0]]), np.array([[0, 1.0, 0]]))
    a = np.cross(t, ref)
    a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
    b = np.cross(t, a)
    # keep the frame from flipping
    for i in range(1, len(p)):
        a[i] = a[i - 1] - t[i] * np.dot(a[i - 1], t[i])
        a[i] /= np.linalg.norm(a[i]) + 1e-9
        b[i] = np.cross(t[i], a[i])
    th = 2 * np.pi * np.arange(n) / n
    v = p[:, None] + r[:, None, None] * (a[:, None] * np.cos(th)[None, :, None] + b[:, None] * np.sin(th)[None, :, None])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    i, k = np.meshgrid(np.arange(len(p) - 1), np.arange(n), indexing="ij")
    k2 = (k + 1) % n
    f = np.stack([i * n + k, (i + 1) * n + k, (i + 1) * n + k2, i * n + k2], -1).reshape(-1, 4)
    return v.reshape(-1, 3), f, np.repeat(s, n)


def scatter(name, col, protos, pts, scale, rot=None, pick=None, seed=1):
    """Instances of the prototype objects on points (geometry nodes, so thousands cost little memory).
    protos are taken off the view layer; scale is a number per point or an (n, 3) array; rot is an (n, 3) array of angles."""
    pts = np.asarray(pts, np.float32)
    n = len(pts)
    rng = np.random.default_rng(seed)
    pc = bpy.data.collections.new(name + "_protos")
    for i, o in enumerate(protos):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        o.name = f"{name}_{i:02d}"
        pc.objects.link(o)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n)
    me.vertices.foreach_set("co", pts.ravel())
    sc = np.asarray(scale, np.float32)
    if sc.ndim < 2:
        sc = np.repeat(np.broadcast_to(sc, (n,))[:, None], 3, 1)
    if rot is None:
        rot = np.stack([np.zeros(n), np.zeros(n), rng.uniform(0, 2 * np.pi, n)], 1)
    if pick is None:
        pick = rng.integers(0, len(protos), n)
    for nm, arr in (("i_scale", sc), ("i_rot", np.asarray(rot, np.float32))):
        me.attributes.new(nm, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", arr.astype(np.float32).ravel())
    me.attributes.new("i_pick", "INT", "POINT").data.foreach_set("value", np.asarray(pick, np.int32))
    o = e2f.link(bpy.data.objects.new(name, me), col)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(g)
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")

    def named(nm, kind):
        a = nd.new("GeometryNodeInputNamedAttribute", data_type=kind)
        a.inputs["Name"].default_value = nm
        return next(s for s in a.outputs if s.enabled and s.name == "Attribute")

    ci = nd.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = pc
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    ip = nd.new("GeometryNodeInstanceOnPoints")
    nd.l.new(gi.outputs[0], ip.inputs["Points"])
    nd.l.new(ci.outputs[0], ip.inputs["Instance"])
    ip.inputs["Pick Instance"].default_value = True
    nd.l.new(named("i_pick", "INT"), ip.inputs["Instance Index"])
    er = nd.new("FunctionNodeEulerToRotation")
    nd.l.new(named("i_rot", "FLOAT_VECTOR"), er.inputs[0])
    nd.l.new(er.outputs[0], ip.inputs["Rotation"])
    nd.l.new(named("i_scale", "FLOAT_VECTOR"), ip.inputs["Scale"])
    nd.l.new(ip.outputs[0], go.inputs[0])
    o.modifiers.new("scatter", "NODES").node_group = g
    return o


_ICO = None


def _ico(sub):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    v = np.array([tuple(x.co) for x in bm.verts])
    f = np.array([[x.index for x in fc.verts] for fc in bm.faces])
    bm.free()
    return v, f


def lump(name, col, mat, seed, rough=0.35, sub=2, flat=0.75, facets=0):
    """An irregular stone or clod about 1 m across (radius 0.5); facets > 0 chops flat faces into it."""
    rng = np.random.default_rng(seed)
    v, f = _ico(sub)
    d = v * (1 + rough * (fbm(v[:, 0] + seed, v[:, 1] + 2.0 * v[:, 2], 1.1, 3, 0.55, seed)[:, None]))
    for _ in range(facets):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        h = rng.uniform(0.55, 0.85)
        over = d @ n - h
        d = d - np.where(over > 0, over, 0)[:, None] * n * 0.92
    d *= 0.5 * np.array([rng.uniform(0.85, 1.25), rng.uniform(0.75, 1.05), flat * rng.uniform(0.8, 1.1)])
    return mesh_np(name, d, f, col, [mat], smooth_shade=facets == 0 or sub > 2)


def grass_tuft(name, col, mat, seed, blades=16, height=0.30, spread=0.13, width=0.010, lean=0.7):
    """One tuft: bent blades of three segments; the vertex attribute "tip" runs 0 at the root to 1 at the tip."""
    rng = np.random.default_rng(seed)
    V, F, T = [], [], []
    for _ in range(blades):
        a, r = rng.uniform(0, 2 * np.pi), spread * math.sqrt(rng.random())
        base = np.array([r * math.cos(a), r * math.sin(a), -0.02])
        a2 = a + rng.normal(0, 0.9)
        d = np.array([math.cos(a2), math.sin(a2), 0])
        side = np.array([-d[1], d[0], 0]) * width * rng.uniform(0.7, 1.4)
        h, ln = height * rng.uniform(0.55, 1.2), lean * rng.uniform(0.2, 1.1)
        n0 = len(V)
        for k, t in enumerate((0, 0.4, 0.75)):
            c = base + np.array([0, 0, h * (t - 0.22 * ln * t * t)]) + d * h * ln * t * t
            V += [c - side * (1 - 0.6 * t), c + side * (1 - 0.6 * t)]
            T += [t, t]
        V.append(base + np.array([0, 0, h * (1 - 0.22 * ln)]) + d * h * ln)
        T.append(1.0)
        F += [(n0, n0 + 1, n0 + 3), (n0, n0 + 3, n0 + 2), (n0 + 2, n0 + 3, n0 + 5), (n0 + 2, n0 + 5, n0 + 4), (n0 + 4, n0 + 5, n0 + 6)]
    return mesh_np(name, V, F, col, [mat], {"tip": T})


def mat_grass(name="land_grass", green=(0.085, 0.130, 0.030), dry=(0.30, 0.245, 0.105), dryness=0.35):
    """Blades: darker at the root, each tuft its own mix of green and straw."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.62)
    rnd = nd.new("ShaderNodeObjectInfo").outputs["Random"]
    geo = nd.new("ShaderNodeNewGeometry").outputs["Position"]
    patch = nd.noise(0.22, 3.0, 0.55, geo)
    k = nd.math("ADD", nd.math("MULTIPLY", rnd, 0.55), nd.math("SUBTRACT", nd.math("MULTIPLY", patch, 1.3), 0.95 - dryness), clamp=True)
    c = nd.mix(k, e2f.rgba(*green), e2f.rgba(*dry))
    tip = attr(nd, "tip")
    c = mul(nd, c, nd.math("ADD", 0.45, nd.math("MULTIPLY", tip, 0.95)))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Specular IOR Level", 0.25)
    # light coming through the blade: a cheap translucent share
    tr = nd.new("ShaderNodeBsdfTranslucent")
    nd.l.new(c, tr.inputs["Color"])
    mx = nd.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.35
    nd.l.new(bsdf.outputs[0], mx.inputs[1])
    nd.l.new(tr.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], next(n for n in nd.n if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    return mat


# ----------------------------------------------------------------------------- the tractor


def _mats():
    """The machines' materials (made once per scene)."""
    if "trac_green" in bpy.data.materials:
        M = {k: bpy.data.materials["trac_" + k] for k in ("green", "gray", "rim", "tire", "glass", "dark", "steel", "lid", "lamp", "red", "trim")}
        return M, next(n for n in M["lamp"].node_tree.nodes if n.type == "EMISSION").inputs["Strength"]

    def paint(name, c, rough=0.36, dust=0.55):
        m, nd, b = e2f.material(name, Roughness=rough, **{"Coat Weight": 0.5, "Coat Roughness": 0.12})
        co = e2f.object_coords(nd)
        z = P._sep(nd, co)["Z"]
        n = nd.noise(2.6, 6.0, 0.65, co)
        low = smooth(nd, nd.math("ADD", z, nd.math("MULTIPLY", n, 0.9)), 2.0, 0.6)
        up = nd.math("MAXIMUM", P._sep(nd, nd.new("ShaderNodeNewGeometry").outputs["Normal"])["Z"], 0.0)
        k = nd.math("MULTIPLY", nd.math("ADD", nd.math("MULTIPLY", low, 0.8), nd.math("MULTIPLY", nd.math("MULTIPLY", up, n), 0.40)), dust, clamp=True)
        nd.set(b, "Base Color", nd.mix(k, e2f.rgba(*c), e2f.rgba(0.20, 0.145, 0.095)))
        nd.set(b, "Roughness", nd.mixf(k, rough, 0.85))
        nd.set(b, "Coat Weight", nd.mixf(k, 0.5, 0.0))
        return m

    tire, nd, b = e2f.material("trac_tire", Roughness=0.85)
    n = nd.noise(7.0, 5.0, 0.7, e2f.object_coords(nd))
    nd.set(b, "Base Color", nd.mix(smooth(nd, n, 0.40, 0.72), e2f.gray(0.017), e2f.rgba(0.120, 0.086, 0.056)))
    glass, nd, b = e2f.material("trac_glass", Roughness=0.04, **{"Base Color": e2f.rgba(0.012, 0.016, 0.018), "Specular IOR Level": 0.7})
    lamp, sock = e2f.mat_emission("trac_lamp", (1.0, 0.90, 0.72), 0.6)
    lamp.cycles.emission_sampling = "NONE"
    M = {"green": paint("trac_green", (0.030, 0.150, 0.045)), "gray": paint("trac_gray", (0.075, 0.078, 0.080), 0.5, 0.75), "rim": paint("trac_rim", (0.46, 0.45, 0.42), 0.45, 0.7), "tire": tire, "glass": glass,
         "dark": e2f.mat_plain("trac_dark", (0.022, 0.022, 0.023), rough=0.6), "steel": e2f.mat_plain("trac_steel", (0.32, 0.31, 0.30), rough=0.42, metallic=0.85),
         "lid": paint("trac_lid", (0.36, 0.36, 0.33), 0.5, 0.6), "lamp": lamp, "red": e2f.mat_plain("trac_red", (0.55, 0.035, 0.012), rough=0.4), "trim": paint("trac_trim", (0.016, 0.075, 0.024), 0.4)}
    return M, sock


def _hexa(g, lo, hi, z0, z1, mat, y=0.0):
    """A box with different rectangles below and above: lo, hi = (x0, x1, half width); y shifts it sideways."""
    b = [(lo[0], y - lo[2], z0), (lo[1], y - lo[2], z0), (lo[1], y + lo[2], z0), (lo[0], y + lo[2], z0)]
    t = [(hi[0], y - hi[2], z1), (hi[1], y - hi[2], z1), (hi[1], y + hi[2], z1), (hi[0], y + hi[2], z1)]
    g.add(b + t, P._BOXF, mat)
    return b, t


def _rev_y(g, prof, mat_of, n=48):
    """Revolve an open (y, r) profile round the Y axis."""
    m = len(prof)
    vs = [(r * math.sin(2 * math.pi * k / n), y, r * math.cos(2 * math.pi * k / n)) for k in range(n) for y, r in prof]
    for i in range(m - 1):
        idx = [(k * m + i, ((k + 1) % n) * m + i, ((k + 1) % n) * m + i + 1, k * m + i + 1) for k in range(n)]
        base = len(g.v)
        if i == 0:
            g.v.extend(vs)
            g._b = base
        g.f.extend(tuple(g._b + q for q in f) for f in idx)
        g.m.extend([mat_of(i)] * n)


def _wheel(name, col, M, R, W, lugs, side):
    """One wheel, axle along Y, outer face toward `side`; mats 0 tire, 1 rim, 2 dark."""
    g = P.Geo()
    h, rr = W / 2, R * 0.60
    prof = [(-h * 0.80, rr), (-h * 0.98, rr + 0.05), (-h * 1.02, R * 0.80), (-h * 0.94, R * 0.925), (-h * 0.70, R * 0.955), (0, R * 0.965), (h * 0.70, R * 0.955), (h * 0.94, R * 0.925), (h * 1.02, R * 0.80),
            (h * 0.98, rr + 0.05), (h * 0.80, rr)]
    _rev_y(g, prof, lambda i: 0, 64)
    dish = [(side * h * 0.80, rr), (side * h * 0.66, rr - 0.03), (side * h * 0.60, rr * 0.86), (side * h * 0.12, rr * 0.74), (side * h * 0.10, rr * 0.42), (side * h * 0.34, rr * 0.36), (side * h * 0.34, 0.0001)]
    _rev_y(g, dish, lambda i: 1, 48)
    _rev_y(g, [(-side * h * 0.80, rr), (-side * h * 0.4, rr * 0.8), (-side * h * 0.4, 0.0001)], lambda i: 2, 32)
    for k in range(8):                                  # wheel nuts
        a = 2 * math.pi * k / 8
        p = (rr * 0.27 * math.sin(a), side * h * 0.34, rr * 0.27 * math.cos(a))
        g.tube(p, (p[0], side * (h * 0.34 + 0.03), p[2]), 0.018, 2, 6)
    for k in range(lugs):                               # chevron lugs, left and right half staggered
        for s in (-1, 1):
            a0 = 2 * math.pi * (k + (0.5 if s > 0 else 0.0)) / lugs
            q = []
            for t, da in ((0.02, 0.0), (0.55, -0.16), (1.0, -0.26)):
                a, y = a0 + da * 0.9 / max(R, 0.7), s * h * t
                r1 = R if t < 0.9 else R * 0.965
                q.append(((r1 - 0.012) * math.sin(a), y, (r1 - 0.012) * math.cos(a)))
            for u, v in zip(q, q[1:]):
                g.beam(u, v, 0.050 if R > 0.8 else 0.040, 0, h=0.055)
    o = g.finish(name, col, [M["tire"], M["rim"], M["dark"]], smooth=True, angle=35)
    return o


def tractor(col, at=(0, 0, 0), yaw=0.0, scale=1.0, planter=True):
    """A generic farm tractor, planter behind it (see the module docstring for the keys of the dict it returns)."""
    M, lamps = _mats()
    root = e2f.empty("tractor", at, col)
    root.rotation_euler = (0, 0, yaw)
    root.scale = (scale,) * 3
    mats = [M[k] for k in ("green", "gray", "dark", "glass", "steel", "lamp", "red", "trim", "rim")]
    GR, GY, DK, GL, ST, LA, RD, TR, RI = range(9)
    WB = 2.85
    # hood: a loft of rounded sections, a touch lower and narrower toward the nose
    sec = [(0.95, 0.44, 1.02, 1.93), (1.6, 0.44, 1.02, 1.91), (2.6, 0.42, 1.00, 1.82), (3.45, 0.39, 0.96, 1.70), (3.80, 0.36, 0.95, 1.60), (3.93, 0.31, 0.98, 1.50)]
    ring = [(-1.0, 0.0), (-1.02, 0.45), (-0.98, 0.78), (-0.80, 0.95), (-0.42, 1.0), (0.42, 1.0), (0.80, 0.95), (0.98, 0.78), (1.02, 0.45), (1.0, 0.0)]
    h = P.Geo()
    vs = [(x, w * a, zl + (zh - zl) * b) for x, w, zl, zh in sec for a, b in ring]
    m = len(ring)
    fs = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(sec) - 1) for j in range(m - 1)]
    h.add(vs, fs + [tuple(range(m)), tuple(range((len(sec) - 1) * m, len(sec) * m))], 0)
    hood = h.finish("trac_hood", col, [M["green"]], smooth=True, parent=root, angle=50)
    g = P.Geo()
    # grille, side vents, headlights
    g.box((3.925, 0, 1.22), (0.03, 0.50, 0.44), DK)
    for k in range(7):
        g.box((3.945, 0, 1.04 + k * 0.06), (0.015, 0.48, 0.014), GY)
    for s in (-1, 1):
        g.box((3.925, s * 0.20, 1.475), (0.05, 0.17, 0.075), LA)
        g.box((2.75, s * 0.425, 1.36), (1.15, 0.02, 0.36), DK)
        for k in range(9):
            g.box((2.25 + k * 0.125, s * 0.437, 1.36), (0.022, 0.012, 0.34), GY)
        g.beam((1.0, s * 0.445, 1.62), (3.40, s * 0.392, 1.52), 0.018, TR, h=0.035)
    # engine block, gearbox, belly; front axle and weights
    g.box((2.35, 0, 0.88), (2.7, 0.52, 0.42), GY)
    g.box((0.55, 0, 0.86), (1.7, 0.62, 0.62), GY)
    g.box((WB, 0, 0.66), (0.34, 1.35, 0.24), GY)
    g.tube((WB, -0.80, 0.66), (WB, 0.80, 0.66), 0.10, DK, 12)
    g.box((3.95, 0, 0.78), (0.42, 0.62, 0.30), GY)
    for k in range(9):
        g.box((4.16, -0.30 + k * 0.075, 0.72), (0.24, 0.058, 0.42), DK)
    g.tube((0, -1.02, 0.96), (0, 1.02, 0.96), 0.13, GY, 16)
    # exhaust and intake at the right front post of the cab
    g.tube((1.28, -0.60, 1.30), (1.28, -0.60, 2.62), 0.062, DK, 14)
    g.tube((1.28, -0.60, 1.72), (1.28, -0.60, 2.35), 0.088, ST, 14)
    g.tube((1.28, -0.60, 2.60), (1.22, -0.60, 2.86), 0.055, DK, 12)
    # tank and steps on the left, tool box on the right
    g.box((0.98, 0.62, 0.82), (0.95, 0.44, 0.52), DK)
    g.box((0.98, -0.62, 0.82), (0.80, 0.40, 0.46), DK)
    for k in range(3):
        g.box((1.02, 0.93 - 0.02 * k, 0.48 + 0.28 * k), (0.42, 0.22, 0.03), ST)
    for x in (0.80, 1.24):
        g.beam((x, 0.98, 0.46), (x, 0.84, 1.30), 0.03, DK)
    # cab: floor, dark glass, pillars, roof with work lights
    _hexa(g, (-0.62, 1.12, 0.74), (-0.62, 1.12, 0.78), 1.12, 1.42, GR)
    b, t = _hexa(g, (-0.58, 1.08, 0.755), (-0.42, 0.90, 0.70), 1.42, 2.62, GL)
    for i in range(4):
        g.beam(b[i], t[i], 0.075, DK)
        g.beam(t[i], t[(i + 1) % 4], 0.07, DK)
        g.beam(b[i], b[(i + 1) % 4], 0.07, DK)
    for s in (-1, 1):
        g.beam((0.20, s * 0.765, 1.42), (0.20, s * 0.71, 2.62), 0.055, DK)
        g.beam((0.30, s * 0.80, 1.62), (0.30, s * 0.785, 1.92), 0.022, ST)         # door handle bar
    _hexa(g, (-0.60, 1.10, 0.82), (-0.50, 0.96, 0.74), 2.64, 2.80, GR)
    _hexa(g, (-0.50, 0.96, 0.74), (-0.30, 0.76, 0.56), 2.80, 2.87, GR)
    for s in (-1, 1):
        g.box((1.105, s * 0.56, 2.71), (0.05, 0.22, 0.085), LA)
        g.box((-0.605, s * 0.56, 2.71), (0.05, 0.22, 0.085), LA)
        g.beam((0.98, s * 0.78, 2.35), (1.16, s * 1.12, 2.30), 0.025, DK)           # mirrors
        g.box((1.17, s * 1.16, 2.16), (0.05, 0.17, 0.32), DK)
    g.tube((-0.30, 0.52, 2.84), (-0.30, 0.52, 2.98), 0.05, RD, 12)                  # beacon (off)
    g.tube((0.1, -0.35, 2.86), (0.1, -0.35, 3.25), 0.008, DK, 5)
    # rear fenders: arcs over the wheels
    for s in (-1, 1):
        pts = [(1.06 * math.cos(a), 0.92 + 1.06 * math.sin(a)) for a in [math.radians(x) for x in range(12, 157, 6)]]
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            y0, y1 = s * 0.72, s * 1.10
            g.add([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za), (xa, y0, za + 0.035), (xb, y0, zb + 0.035), (xb, y1, zb + 0.035), (xa, y1, za + 0.035)], P._BOXF, GR)
        for a in (30, 140):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            g.beam((1.0 * c, s * 0.70, 0.92 + 1.0 * d), (0.3 * c, s * 0.40, 0.92 + 0.2 * d), 0.05, DK)
        g.box((-1.0, s * 0.98, 1.36), (0.03, 0.16, 0.08), RD)
        # front mudguards
        fp = [(WB + 0.78 * math.cos(a), 0.68 + 0.78 * math.sin(a)) for a in [math.radians(x) for x in range(48, 157, 9)]]
        for (xa, za), (xb, zb) in zip(fp, fp[1:]):
            g.beam((xa, s * 0.80, za), (xb, s * 0.80, zb), 0.42, DK, h=0.025)
    # the slow-vehicle triangle, plain
    g.add([(-0.66, -0.17, 1.10), (-0.66, 0.17, 1.10), (-0.66, 0.0, 1.40), (-0.63, -0.17, 1.10), (-0.63, 0.17, 1.10), (-0.63, 0.0, 1.40)], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], RD)
    # hitch: two lower arms, a top link, the drawbar
    for s in (-1, 1):
        g.beam((-0.25, s * 0.30, 0.66), (HITCH, s * 0.42, 0.52), 0.07, ST)
        g.beam((-0.45, s * 0.30, 1.20), (-0.85, s * 0.37, 0.60), 0.045, ST)
    g.beam((-0.40, 0, 1.12), (HITCH, 0, 0.98), 0.06, ST)
    body = g.finish("trac_body", col, mats, smooth=True, parent=root, angle=35)
    body.modifiers.new("bev", "BEVEL").width = 0.008
    body.modifiers["bev"].limit_method = "ANGLE"
    wheels = []
    for nm, x, y, R, W, lugs, s in (("rl", 0, 0.76, 0.96, 0.52, 22, 1), ("rr", 0, -0.76, 0.96, 0.52, 22, -1), ("fl", WB, 0.76, 0.68, 0.42, 18, 1), ("fr", WB, -0.76, 0.68, 0.42, 18, -1)):
        w = _wheel("trac_wheel_" + nm, col, M, R, W, lugs, s)
        w.parent, w.location = root, (x, y + s * 0.10, R)
        wheels.append((w, R))
    T = {"root": root, "wheels": wheels, "planter": None, "lamps": lamps, "beam_from": [(3.97, -0.20, 1.475), (3.97, 0.20, 1.475)], "mats": M, "body": body, "hood": hood}
    if planter:
        T["planter"], pw = _planter(col, M, root)
        T["wheels"] += pw
    return T


def _planter(col, M, root):
    """The 8-row planter: a toolbar on carrying wheels, a row unit with a hopper for each row, marker arms folded up."""
    pr = e2f.empty("planter", (HITCH, 0, 0), col)
    pr.parent = root
    mats = [M[k] for k in ("gray", "dark", "steel", "lid", "green", "red")]
    GY, DK, ST, LD, GR, RD = range(6)
    g = P.Geo()
    bx = -1.35                                        # the toolbar, from the hitch pin
    half = PASS / 2
    g.beam((bx, -half, 0.62), (bx, half, 0.62), 0.18, GR, h=0.18)
    g.beam((bx + 0.45, -half * 0.55, 0.62), (bx + 0.45, half * 0.55, 0.62), 0.12, GR, h=0.12)
    for s in (-1, 1):
        g.beam((0.0, s * 0.42, 0.52), (bx, s * 0.55, 0.62), 0.10, GR, h=0.12)
        g.beam((0.0, 0, 0.98), (bx, s * 0.30, 0.74), 0.06, GR)
        g.beam((bx, s * half * 0.98, 0.70), (bx, s * (half * 0.98 - 1.9), 1.72), 0.07, GR)     # row markers, folded
        g.beam((bx, s * (half * 0.98 - 1.9), 1.72), (bx, s * (half * 0.98 - 0.3), 2.02), 0.05, GR)
        g.tube((bx - 0.03, s * (half * 0.98 - 0.3), 2.02), (bx + 0.03, s * (half * 0.98 - 0.3), 2.02), 0.20, ST, 20)
        for y in (s * (half - 0.55), s * 1.15):
            g.beam((bx + 0.06, y, 0.62), (bx + 0.52, y, 0.34), 0.07, GR)
    for i in range(ROWS):
        y = (i - (ROWS - 1) / 2) * ROW
        g.box((bx - 0.14, y, 0.62), (0.10, 0.20, 0.26), GY)                         # clamp
        for z in (0.52, 0.68):
            g.beam((bx - 0.16, y - 0.07, z + 0.02), (bx - 0.52, y - 0.07, z - 0.05), 0.03, ST)
            g.beam((bx - 0.16, y + 0.07, z + 0.02), (bx - 0.52, y + 0.07, z - 0.05), 0.03, ST)
        g.box((bx - 0.72, y, 0.50), (0.50, 0.12, 0.20), GY)
        _hexa(g, (bx - 0.86, bx - 0.52, 0.12), (bx - 1.02, bx - 0.42, 0.23), 0.60, 1.02, GY, y)  # hopper
        _hexa(g, (bx - 1.04, bx - 0.40, 0.245), (bx - 0.98, bx - 0.46, 0.20), 1.02, 1.10, LD, y)  # its lid
        for s in (-1, 1):
            g.tube((bx - 0.66, y + s * 0.015, 0.19), (bx - 0.66, y + s * 0.035, 0.19), 0.19, ST, 20)    # opening disks
            g.tube((bx - 0.80, y + s * 0.10, 0.20), (bx - 0.80, y + s * 0.18, 0.20), 0.20, DK, 20)     # gauge wheels
            g.tube((bx - 1.22, y + s * 0.045, 0.13), (bx - 1.22, y + s * 0.080, 0.145), 0.14, DK, 16)    # closing wheels
        g.beam((bx - 0.90, y, 0.46), (bx - 1.24, y, 0.20), 0.06, GY)
        g.hose((bx - 0.40, y, 0.98), (bx + 0.02, y + 0.10, 0.74), 0.10, 0.018, DK, 6, 6)
    for k in range(3):                                # hoses gathered to the tractor
        g.hose((0.35, 0.10 * (k - 1), 1.05), (bx, 0.35 * (k - 1), 0.78), 0.12, 0.016, DK, 10, 6)
    g.box((bx + 0.02, half - 0.10, 0.80), (0.04, 0.10, 0.20), RD)
    g.box((bx + 0.02, -half + 0.10, 0.80), (0.04, 0.10, 0.20), RD)
    g.finish("planter_frame", col, mats, smooth=True, parent=pr, angle=35)
    wheels = []
    for i, y in enumerate((half - 0.55, 1.15, -1.15, -(half - 0.55))):
        w = P.Geo()
        _rev_y(w, [(-0.09, 0.20), (-0.11, 0.28), (-0.08, 0.35), (0.08, 0.35), (0.11, 0.28), (0.09, 0.20)], lambda i: 0, 32)
        _rev_y(w, [(0.08, 0.20), (0.02, 0.17), (0.02, 0.0001)], lambda i: 1, 24)
        _rev_y(w, [(-0.08, 0.20), (-0.02, 0.17), (-0.02, 0.0001)], lambda i: 1, 24)
        o = w.finish(f"planter_wheel_{i}", col, [M["tire"], M["rim"]], smooth=True, parent=pr, angle=35)
        o.location = (bx + 0.52, y, 0.35)
        wheels.append((o, 0.35))
    return pr, wheels


def roll(T, meters, frame=None):
    """Turn every wheel as if the tractor had rolled forward by `meters` since rotation 0; keyed when a frame is given."""
    for o, r in T["wheels"]:
        o.rotation_euler[1] = meters / r
        if frame is not None:
            o.keyframe_insert("rotation_euler", index=1, frame=frame)


# ----------------------------------------------------------------------------- trees


def tree(name, col, bark, leaf, seed, h=9.0, leaves=5200):
    """A broadleaf tree: trunk, limbs, and clumps of small leaf cards round the limb ends."""
    rng = np.random.default_rng(seed)
    V, F, MI, n0 = [], [], [], 0

    def add(v, f, m):
        nonlocal n0
        V.append(v)
        F.append(f + n0)
        MI.append(np.full(len(f), m))
        n0 += len(v)

    tips = []
    top = h * 0.55
    trunk = np.array([[0.02 * h * math.sin(k * 0.9 + seed), 0.02 * h * math.cos(k * 0.7 + seed), top * k / 6] for k in range(7)])
    v, f, _ = tube_np(trunk, np.linspace(h * 0.028, h * 0.014, 7), 7)
    add(v, f, 0)
    for k in range(20):
        a, z0 = k * 2.4 + rng.uniform(-0.4, 0.4), top * rng.uniform(0.42, 1.0)
        ln = h * rng.uniform(0.22, 0.40)
        up = rng.uniform(0.25, 1.1)
        st = np.array([0, 0, z0])
        pts = np.array([st + t * ln * np.array([math.cos(a), math.sin(a), up * (0.6 + 0.4 * t)]) for t in np.linspace(0, 1, 5)])
        v, f, _ = tube_np(pts, np.linspace(h * 0.010, h * 0.003, 5), 5)
        add(v, f, 0)
        tips += [pts[4], pts[3], pts[2] * 0.5 + pts[4] * 0.5]
    tips = np.array(tips)
    c = tips[rng.integers(0, len(tips), leaves)]
    d = rng.normal(size=(leaves, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    p = c + d * (h * 0.135 * rng.random((leaves, 1)) ** 0.4)
    p[:, 2] = np.maximum(p[:, 2], h * 0.16)
    a, b = rng.normal(size=(leaves, 3)), rng.normal(size=(leaves, 3))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(a, b)
    b /= np.linalg.norm(b, axis=1, keepdims=True)
    s = h * 0.0145 * rng.uniform(0.6, 1.4, (leaves, 1))
    lv = np.stack([p - a * s, p + b * s * 0.6, p + a * s, p - b * s * 0.6], 1).reshape(-1, 3)
    add(lv, np.arange(leaves * 4).reshape(-1, 4), 1)
    o = mesh_np(name, np.concatenate(V), np.concatenate(F), col, [bark, leaf], smooth_shade=False)
    o.data.polygons.foreach_set("material_index", np.concatenate(MI).astype(np.int32))
    return o


def tree_mats(green=(0.050, 0.085, 0.022)):
    bark = e2f.mat_plain("land_bark", (0.060, 0.045, 0.034), rough=0.95)
    leaf, nd, b = e2f.material("land_leaf", Roughness=0.6)
    n = nd.noise(0.9, 3.0, 0.6, e2f.object_coords(nd))
    r = nd.new("ShaderNodeObjectInfo").outputs["Random"]
    c = nd.mix(nd.math("MULTIPLY", nd.math("ADD", n, r), 0.5), e2f.rgba(green[0] * 0.55, green[1] * 0.6, green[2] * 0.6), e2f.rgba(green[0] * 1.7, green[1] * 1.45, green[2] * 1.3))
    nd.set(b, "Base Color", c)
    return bark, leaf
