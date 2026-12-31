"""Parts of the SPACE set's Sun (used by sun.py): the baked surface maps, field lines, materials, cloud geometry.

The surface: a potential magnetic field is made from a few hundred point charges just under the surface (the sunspots
are the strong ones). Two maps are drawn from it with numpy the first time and kept in data/ (sun_<kind>_globe.jpg and
sun_<kind>_patch.jpg): R = fine threads that follow the field, G = heat (bright active regions), B = darkness (spots,
filaments). Delete the files to bake them again (about a minute). The loops are traced in the same field, so they stand
on the spots they belong to.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import e2f

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PATCH = 0.46                       # half width of the fine map, in solar radii (projected on the tangent plane)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


HERO = unit((-0.70, -0.70, 0.17))   # where the big active region sits (the Sun not turned)


def frame_of(n):
    """East (along the Sun's turning) and north on the surface at direction n."""
    e = unit(np.cross((0, 0, 1.0), n))
    return e, np.cross(n, e)


# ----------------------------------------------------------------------------- the field

# hero group: (east, north, charge) in solar radii; the leading spot is the compact one
SPOTS = {
    "active": [(0.080, -0.012, 1.00), (0.050, 0.036, 0.30), (0.104, 0.038, 0.16), (0.030, -0.030, 0.14), (-0.052, 0.020, -0.55), (-0.088, -0.006, -0.42),
               (-0.070, 0.056, -0.22), (-0.022, -0.036, -0.16), (-0.120, 0.030, -0.17), (-0.104, -0.036, -0.10)],
    "calm": [(0.050, -0.006, 0.34), (0.030, 0.022, 0.10), (-0.036, 0.010, -0.18), (-0.054, -0.010, -0.14), (-0.020, -0.018, -0.07)],
}
# other active regions: (longitude from the hero region, latitude, strength)
REGIONS = {
    "active": [(38, -17, 0.55), (62, 19, 0.42), (-34, -20, 0.40), (96, -12, 0.5), (150, 16, 0.6), (-95, 14, 0.5), (-150, -18, 0.5), (24, 27, 0.16)],
    "calm": [(75, 22, 0.10), (150, -18, 0.3), (-120, 14, 0.3)],
}


def charges(kind):
    """(positions N x 3 in solar radii, charges N, regions [(direction, strength)])."""
    rng = np.random.default_rng(11 if kind == "active" else 12)
    pos, q, regs = [], [], []

    def put(n, e, no, c, x, y, depth):
        d = unit(n + e * x + no * y)
        pos.append(d * (1 - depth))
        q.append(c)

    e, no = frame_of(HERO)
    for x, y, c in SPOTS[kind]:
        put(HERO, e, no, c, x, y, 0.030)
    regs.append((HERO, 1.0 if kind == "active" else 0.35))
    lon0 = math.atan2(HERO[1], HERO[0])
    for dlon, lat, s in REGIONS[kind]:
        lo, la = lon0 + math.radians(dlon), math.radians(lat)
        n = np.array((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
        e, no = frame_of(n)
        sg = -1.0 if lat < 0 else 1.0
        put(n, e, no, sg * s * 0.8, 0.06, -0.01 * sg, 0.032)
        for _ in range(3):
            put(n, e, no, sg * s * 0.10, 0.05 + rng.normal(0, 0.03), rng.normal(0, 0.03), 0.028)
        for _ in range(5):
            put(n, e, no, -sg * s * 0.22, -0.05 + rng.normal(0, 0.03), rng.normal(0, 0.028), 0.028)
        regs.append((n, s))
    m = 420                                             # the quiet Sun's salt and pepper
    d = rng.normal(size=(m, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    c = rng.normal(0, 0.022, m)
    c -= c.mean()
    pos = np.vstack([np.array(pos), d * 0.955])
    q = np.concatenate([np.array(q), c])
    q[-m:] -= q.sum() / m
    return pos, q, regs


def field(p, pos, q):
    """B at points p (M x 3)."""
    p = np.asarray(p, np.float32)
    out = np.zeros_like(p)
    for a, c in zip(pos.astype(np.float32), q):
        r = p - a
        k = np.float32(c) / np.power((r * r).sum(1), 1.5)
        out += r * k[:, None]
    return out


# ----------------------------------------------------------------------------- the maps


def _up(a, h, w):
    """Bilinear enlargement."""
    H, W = a.shape
    y, x = np.linspace(0, H - 1, h, dtype=np.float32), np.linspace(0, W - 1, w, dtype=np.float32)
    y0, x0 = np.minimum(y.astype(int), H - 2), np.minimum(x.astype(int), W - 2)
    fy, fx = (y - y0)[:, None].astype(np.float32), (x - x0)[None, :].astype(np.float32)
    t = a[y0][:, x0] * (1 - fx) + a[y0][:, x0 + 1] * fx
    b = a[y0 + 1][:, x0] * (1 - fx) + a[y0 + 1][:, x0 + 1] * fx
    return (t * (1 - fy) + b * fy).astype(np.float32)


def _blur(a, k):
    f = np.fft.rfft2(a)
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None, :]
    return np.fft.irfft2(f * np.exp(-2 * (np.pi * k) ** 2 * (fy * fy + fx * fx)), a.shape).astype(np.float32)


def _sm(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _norm(a):
    return (a - a.mean()) / (a.std() + 1e-9)


def _lic(noise, vx, vy, steps, wrap):
    """Smear the noise along the vector field (in pixels)."""
    h, w = noise.shape
    Y, X = np.meshgrid(np.arange(h, dtype=np.float32), np.arange(w, dtype=np.float32), indexing="ij")
    acc, tot = noise.copy(), 1.0
    for sgn in (1.0, -1.0):
        x, y = X.copy(), Y.copy()
        for i in range(steps):
            xi, yi = x.astype(np.int32), np.clip(y.astype(np.int32), 0, h - 1)
            xi = xi % w if wrap else np.clip(xi, 0, w - 1)
            k = yi * w + xi
            x += sgn * vx.ravel()[k]
            y += sgn * vy.ravel()[k]
            xi, yi = x.astype(np.int32), np.clip(y.astype(np.int32), 0, h - 1)
            xi = xi % w if wrap else np.clip(xi, 0, w - 1)
            wt = 0.5 + 0.5 * math.cos(math.pi * (i + 1) / (steps + 1))
            acc += wt * noise.ravel()[yi * w + xi]
            tot += wt
    return acc / tot


def _grid(which, h, w):
    """Unit directions of a map's pixels and its two axes. Row 0 is the bottom, as in Blender's images."""
    if which == "globe":
        la = ((np.arange(h) + 0.5) / h - 0.5) * math.pi
        lo = ((np.arange(w) + 0.5) / w - 0.5) * 2 * math.pi + math.atan2(HERO[1], HERO[0])      # the map's seam is behind the Sun
        la, lo = np.meshgrid(la, lo, indexing="ij")
        p = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
        e = np.stack([-np.sin(lo), np.cos(lo), np.zeros_like(lo)], -1)
        n = np.stack([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)], -1)
        return p, e, n, np.cos(la)
    e0, n0 = frame_of(HERO)
    c = np.linspace(-PATCH, PATCH, w)
    y, x = np.meshgrid(np.linspace(-PATCH, PATCH, h), c, indexing="ij")
    z = np.sqrt(np.maximum(1e-4, 1 - x * x - y * y))
    p = x[..., None] * e0 + y[..., None] * n0 + z[..., None] * HERO
    return p, np.broadcast_to(e0, p.shape), np.broadcast_to(n0, p.shape), None


def bake(kind, which):
    pos, q, regs = charges(kind)
    rng = np.random.default_rng(5)
    h, w = (2048, 4096) if which == "globe" else (2048, 2048)
    p, e, n, cl = _grid(which, h // 4, w // 4)
    P3 = p.reshape(-1, 3)
    B = field(P3, pos, q)
    br = (B * P3).sum(1)
    mag = np.linalg.norm(B, axis=1) + 1e-9
    t = B - br[:, None] * P3
    ex = (t * e.reshape(-1, 3)).sum(1).reshape(h // 4, w // 4)
    ny = (t * n.reshape(-1, 3)).sum(1).reshape(h // 4, w // 4)
    ln = np.sqrt(ex ** 2 + ny ** 2) + 1e-9
    ex, ny = ex / ln, ny / ln
    if cl is not None:                                  # same length on the sphere, not on the map
        ex = ex / np.maximum(cl, 0.12)
    vx, vy = _up(ex, h, w), _up(ny, h, w)
    fine = _blur(rng.normal(size=(h, w)).astype(np.float32), 0.8)
    mid = _blur(rng.normal(size=(h, w)).astype(np.float32), 2.6)
    st = 15 if which == "globe" else 26
    thr = _norm(_lic(_norm(fine) + 0.9 * _norm(mid), vx, vy, st, which == "globe"))
    # heat and darkness are worked out at half size
    p2, _, _, _ = _grid(which, h // 2, w // 2)
    Q = p2.reshape(-1, 3).astype(np.float32)
    shp = (h // 2, w // 2)
    mott = _norm(_up(_blur(rng.normal(size=(h // 4, w // 4)).astype(np.float32), 3.0 if which == "patch" else 1.4), *shp))
    big = _norm(_up(_blur(rng.normal(size=(h // 4, w // 4)).astype(np.float32), 14.0 if which == "patch" else 6.0), *shp))
    absbr = _up(np.abs(br).reshape(h // 4, w // 4), *shp)
    heat = np.zeros(shp, np.float32)
    for d, s in regs:
        r2 = ((Q - d) ** 2).sum(1).reshape(shp)
        heat += (0.35 + 0.65 * s) * np.exp(-r2 / (2 * (0.050 + 0.055 * s) ** 2))
    heat = heat * (0.62 + 0.30 * mott + 0.24 * big) + 0.55 * _sm(absbr, 14.0, 90.0) * np.clip(0.75 + 0.35 * mott, 0, 1.4)
    dark = np.zeros(shp, np.float32)
    nspot = len(q) - 420
    for a, c in zip(pos[:nspot], q[:nspot]):
        s = math.sqrt(abs(c))
        if s < 0.24:
            continue
        r = np.sqrt(((Q - unit(a)) ** 2).sum(1)).reshape(shp)
        r = r * (1 + 0.10 * big + 0.05 * mott)
        ru, rp = 0.0185 * s, 0.0440 * s
        lvl = np.maximum(1.0 * (1 - _sm(r, ru * 0.80, ru * 1.15)), 0.62 * (1 - _sm(r, rp * 0.82, rp * 1.10)))
        dark = np.maximum(dark, lvl)
        heat *= 0.12 + 0.88 * _sm(r, rp * 0.8, rp * 1.25)
    # filaments: dark ribbons along the lines where the field turns over
    ratio = _up(_blur((br / mag).reshape(h // 4, w // 4), 7.0 if which == "globe" else 14.0), *shp)
    where = _norm(_up(_blur(rng.normal(size=(h // 16, w // 16)).astype(np.float32), 4.0 if which == "globe" else 7.0), *shp))
    fil = (1 - _sm(np.abs(ratio + 0.07 * mott), 0.0, 0.12)) * _sm(where, 0.55, 1.5) * (1 - _sm(heat, 0.10, 0.35))
    fil = np.clip(_blur(fil.astype(np.float32), 2.2 if which == "globe" else 4.0), 0, 1) * (1 - _sm(dark, 0.0, 0.3))
    img = np.ones((h, w, 4), np.float32)
    img[..., 0] = np.clip(0.5 + 0.17 * thr, 0, 1)
    img[..., 1] = np.clip(_up((0.25 + heat * 0.5 - 0.25 * fil).astype(np.float32), h, w), 0, 1)          # 0.25 = nothing, above it heat, below it filaments
    img[..., 2] = np.clip(_up(dark, h, w), 0, 1)
    return img


def maps(kind):
    out = []
    os.makedirs(DATA, exist_ok=True)
    for which in ("globe", "patch"):
        path = os.path.join(DATA, f"sun_{kind}_{which}.jpg")
        if not os.path.exists(path):
            a = bake(kind, which)
            im = bpy.data.images.new("bake", a.shape[1], a.shape[0], alpha=False, float_buffer=False)
            im.colorspace_settings.name = "Non-Color"
            im.pixels.foreach_set(a.ravel())
            im.filepath_raw, im.file_format = path, "JPEG"
            im.save(quality=88)
            bpy.data.images.remove(im)
            print("BAKED", path, os.path.getsize(path) // 1024, "KB", flush=True)
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = "Non-Color"
        im.pack()
        out.append(im)
    return out


# ----------------------------------------------------------------------------- controls and shader helpers

CONTROLS = {"flare": 0.0, "surface": 1.0, "loops": 1.0, "corona": 1.0, "cloud": 1.0, "legs": 1.0, "core": 1.0, "lines": 1.0, "halo": 0.0, "size": 10.0}


def controls():
    """One node group with every animated value: Value nodes by name, read by all of the Sun's materials."""
    g = bpy.data.node_groups.new("sun_ctl", "ShaderNodeTree")
    out = g.nodes.new("NodeGroupOutput")
    for k, v in list(CONTROLS.items()) + [("clock", 0.0)]:
        g.interface.new_socket(k, in_out="OUTPUT", socket_type="NodeSocketFloat")
        n = g.nodes.new("ShaderNodeValue")
        n.name = n.label = k
        n.outputs[0].default_value = v
        g.links.new(n.outputs[0], out.inputs[k])
    clock_driver(g.nodes["clock"].outputs[0])
    return g


def clock_driver(sock, fps=30.0):
    """The socket runs with the scene's time, in seconds."""
    d = sock.driver_add("default_value").driver
    d.type = "SCRIPTED"
    d.expression = f"frame/{fps:g}"


class Sh(e2f.Nodes):
    """An empty material with the helpers the Sun's shaders share."""

    def __init__(self, name, ctl=None):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        super().__init__(self.mat.node_tree)
        for n in list(self.n):
            self.n.remove(n)
        self.out = self.new("ShaderNodeOutputMaterial")
        self.mat.cycles.emission_sampling = "NONE"
        self.ctl = None
        if ctl:
            self.ctl = self.new("ShaderNodeGroup", node_tree=ctl).outputs

    def v(self, op, a, b=None, scale=None, out="Vector"):
        n = self.new("ShaderNodeVectorMath", operation=op)
        self.set(n, 0, a)
        if b is not None:
            self.set(n, 1, b)
        if scale is not None:
            self.set(n, "Scale", scale)
        return n.outputs[out]

    def dot(self, a, b):
        return self.v("DOT_PRODUCT", a, b, out="Value")

    def mul(self, *xs):
        r = xs[0]
        for x in xs[1:]:
            r = self.math("MULTIPLY", r, x)
        return r

    def add(self, *xs):
        r = xs[0]
        for x in xs[1:]:
            r = self.math("ADD", r, x)
        return r

    def sub(self, a, b):
        return self.math("SUBTRACT", a, b)

    def expo(self, x):
        return self.math("EXPONENT", x)

    def smooth(self, x, a, b, to=(0.0, 1.0)):
        n = self.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for k, val in (("Value", x), ("From Min", a), ("From Max", b), ("To Min", to[0]), ("To Max", to[1])):
            self.set(n, k, val)
        return n.outputs["Result"]

    def noise4(self, vec, w, scale, detail=4.0, rough=0.55, distortion=0.0, out="Fac"):
        n = self.new("ShaderNodeTexNoise", noise_dimensions="4D", inputs={"Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": distortion})
        self.set(n, "Vector", vec)
        self.set(n, "W", w)
        return n.outputs[out] if out in n.outputs else n.outputs[0]

    def attr(self, name, out="Fac"):
        return self.new("ShaderNodeAttribute", attribute_name=name).outputs[out]

    def obj(self):
        return self.new("ShaderNodeTexCoord").outputs["Object"]

    def ray(self):
        """The direction toward the camera, in the object's own axes."""
        geo = self.new("ShaderNodeNewGeometry")
        t = self.new("ShaderNodeVectorTransform", vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT")
        self.set(t, 0, geo.outputs["Incoming"])
        return self.v("NORMALIZE", t.outputs[0]), geo

    def facing(self):
        """|cos| of the angle between the surface and the line of sight."""
        geo = self.new("ShaderNodeNewGeometry")
        return self.math("ABSOLUTE", self.dot(geo.outputs["Normal"], geo.outputs["Incoming"])), geo

    def fire(self, x):
        """0..1.. to the Sun's colors: black, deep red-brown, orange, gold, pale gold (scene-linear)."""
        return self.ramp(x, FIRE)

    def surface(self, sh):
        self.l.new(sh, self.out.inputs["Surface"])
        return self.mat

    def glow(self, color, strength, block=0.0):
        """Light added to what is behind; `block` (0..1) of what is behind is taken away."""
        em = self.new("ShaderNodeEmission")
        self.set(em, "Color", color)
        self.set(em, "Strength", strength)
        tr = self.new("ShaderNodeBsdfTransparent")
        if block:
            inv = self.sub(1.0, block)
            c = self.new("ShaderNodeCombineColor")
            for k in ("Red", "Green", "Blue"):
                self.l.new(inv, c.inputs[k])
            self.l.new(c.outputs[0], tr.inputs["Color"])
        a = self.new("ShaderNodeAddShader")
        self.l.new(em.outputs[0], a.inputs[0])
        self.l.new(tr.outputs[0], a.inputs[1])
        return self.surface(a.outputs[0])


FIRE = [(0.0, (0.006, 0.0008, 0.0002)), (0.18, (0.075, 0.0085, 0.0008)), (0.40, (0.50, 0.082, 0.0040)), (0.62, (1.0, 0.30, 0.016)),
        (0.82, (1.0, 0.52, 0.065)), (1.0, (1.0, 0.76, 0.28))]
GOLD = (1.0, 0.50, 0.085)
EMBER = (1.0, 0.20, 0.022)
PALE = (1.0, 0.74, 0.30)


# ----------------------------------------------------------------------------- materials


def mat_surface(ctl, kind, radius, flare_at):
    globe, patch = maps(kind)
    s = Sh("sun_surface", ctl)
    p = s.v("NORMALIZE", s.obj())
    t = s.ctl["clock"]
    # the whole face simmers: the maps are looked up a little beside themselves, and that offset keeps changing
    w1 = s.v("SUBTRACT", s.noise4(p, s.mul(t, 0.16), 26.0, 3.0, 0.6, out="Color"), (0.5, 0.5, 0.5))
    w2 = s.v("SUBTRACT", s.noise4(p, s.mul(t, 0.35), 95.0, 2.0, 0.6, out="Color"), (0.5, 0.5, 0.5))
    pw = s.v("NORMALIZE", s.v("ADD", s.v("ADD", p, s.v("SCALE", w1, scale=0.012)), s.v("SCALE", w2, scale=0.0045)))
    env = s.new("ShaderNodeSeparateXYZ")
    hx, hy = float(HERO[0]), float(HERO[1])
    hl = math.hypot(hx, hy)
    c = s.new("ShaderNodeCombineXYZ")
    s.set(c, 0, s.dot(pw, (hx / hl, hy / hl, 0.0)))
    s.set(c, 1, s.dot(pw, (-hy / hl, hx / hl, 0.0)))
    s.set(c, 2, s.dot(pw, (0.0, 0.0, 1.0)))
    s.set(env, 0, c.outputs[0])
    lon = s.add(s.math("DIVIDE", s.math("ARCTAN2", env.outputs["Y"], env.outputs["X"]), 2 * math.pi), 0.5)
    lat = s.add(s.math("DIVIDE", s.math("ARCSINE", env.outputs["Z"]), math.pi), 0.5)
    uv = s.new("ShaderNodeCombineXYZ")
    s.set(uv, 0, lon)
    s.set(uv, 1, lat)

    def tex(im, vec, ext):
        n = s.new("ShaderNodeTexImage", image=im, extension=ext, interpolation="Linear")
        s.set(n, 0, vec)
        c = s.new("ShaderNodeSeparateColor")
        s.set(c, 0, n.outputs["Color"])
        return c.outputs["Red"], c.outputs["Green"], c.outputs["Blue"]

    g = tex(globe, uv.outputs[0], "REPEAT")
    e0, n0 = frame_of(HERO)
    px, py, pz = s.dot(pw, tuple(e0)), s.dot(pw, tuple(n0)), s.dot(p, tuple(HERO))
    uv2 = s.new("ShaderNodeCombineXYZ")
    s.set(uv2, 0, s.add(s.math("DIVIDE", px, 2 * PATCH), 0.5))
    s.set(uv2, 1, s.add(s.math("DIVIDE", py, 2 * PATCH), 0.5))
    h = tex(patch, uv2.outputs[0], "EXTEND")
    rr = s.math("SQRT", s.add(s.mul(px, px), s.mul(py, py)))
    inside = s.mul(s.smooth(rr, PATCH * 0.70, PATCH * 0.96, (1.0, 0.0)), s.math("GREATER_THAN", pz, 0.0))
    thr, heat, dark = (s.mixf(inside, a, b) for a, b in zip(g, h))
    fil = s.math("MAXIMUM", s.mul(s.sub(0.245, heat), 4.0), 0.0)
    heat = s.math("MAXIMUM", s.mul(s.sub(heat, 0.25), 2.0), 0.0)
    # network, granules, broad light and dark areas (coronal holes)
    net = s.noise4(pw, s.mul(t, 0.05), 11.0, 7.0, 0.62, 0.6)
    gran = s.new("ShaderNodeTexVoronoi", voronoi_dimensions="4D", feature="SMOOTH_F1", inputs={"Scale": 105.0, "Smoothness": 0.35})
    s.set(gran, "Vector", pw)
    s.set(gran, "W", s.mul(t, 0.45))
    gr = s.smooth(gran.outputs["Distance"], 0.15, 0.75, (1.0, 0.0))
    fine = s.noise4(pw, s.mul(t, 0.5), 210.0, 3.0, 0.65)
    broad = s.noise4(p, 3.7, 1.9, 3.0, 0.5)
    v = s.add(0.17, s.mul(s.smooth(net, 0.30, 0.72), 0.24), s.mul(s.sub(thr, 0.5), s.add(0.34, s.mul(heat, 0.25))), s.mul(gr, 0.13), s.mul(s.sub(fine, 0.5), 0.30),
              s.mul(s.smooth(broad, 0.32, 0.66), 0.20))
    v = s.add(v, s.mul(heat, s.add(0.30, s.mul(thr, 0.52))))
    v = s.mixf(s.smooth(fil, 0.05, 0.95), v, s.add(0.19, s.mul(s.sub(thr, 0.5), 0.22)))
    # spots: the umbra nearly black, the penumbra threaded
    pen = s.smooth(dark, 0.20, 0.60)
    umb = s.smooth(dark, 0.66, 0.98)
    v = s.mixf(pen, v, s.add(0.12, s.mul(s.sub(thr, 0.42), 0.95)))
    v = s.mixf(umb, v, s.add(0.045, s.mul(s.sub(thr, 0.5), 0.10)))
    # toward the edge the line of sight runs through more glowing gas
    fc, _ = s.facing()
    limb = s.math("POWER", s.sub(1.0, fc), 3.2)
    v = s.add(s.mul(v, s.add(0.92, s.mul(limb, 0.45))), s.mul(limb, 0.26))
    v = s.math("MAXIMUM", v, 0.0)
    st = s.add(0.60, s.mul(s.math("POWER", v, 2.0), 2.3))
    # the flash: two ragged ribbons beside the spots, then the ground around them
    fe, fn = frame_of(unit(flare_at))
    fx, fy = s.dot(pw, tuple(fe)), s.dot(pw, tuple(fn))
    fz = s.math("GREATER_THAN", s.dot(p, tuple(unit(flare_at))), 0.0)
    bend = s.add(fy, s.mul(s.math("SINE", s.mul(fx, 48.0)), 0.010), s.mul(s.sub(s.noise4(p, s.mul(t, 0.3), 45.0, 4.0, 0.6), 0.5), 0.030))
    fl = s.ctl["flare"]
    gap = s.add(0.007, s.mul(fl, 0.008))
    rib = s.expo(s.mul(s.math("POWER", s.math("DIVIDE", s.sub(s.math("ABSOLUTE", bend), gap), 0.0055), 2.0), -1.0))
    rib = s.mul(rib, s.smooth(s.math("ABSOLUTE", fx), 0.030, 0.062, (1.0, 0.0)), fz)
    halo = s.mul(s.expo(s.mul(s.add(s.mul(fx, fx), s.mul(fy, fy)), -1.0 / 0.0016)), fz)
    flash = s.mul(fl, s.add(s.mul(rib, 30.0), s.mul(halo, s.add(1.2, s.mul(thr, 5.0)))))
    col = s.mix(s.math("MINIMUM", s.mul(flash, 0.12), 1.0), s.fire(v), e2f.rgba(1.0, 0.86, 0.62))
    em = s.new("ShaderNodeEmission")
    s.set(em, "Color", col)
    s.set(em, "Strength", s.mul(s.add(st, flash), s.ctl["surface"]))
    m = s.surface(em.outputs[0])
    return m


def mat_corona(ctl, radius, reach=2.6, wide=1.0):
    """The thin gas outside the edge: worked out from how far each line of sight passes from the Sun's center."""
    s = Sh("sun_corona", ctl)
    I, geo = s.ray()
    P = s.v("SCALE", s.obj(), scale=1.0 / radius)
    near = s.v("SUBTRACT", P, s.v("SCALE", I, scale=s.dot(P, I)))        # the point of the ray nearest the center
    b = s.v("LENGTH", near, out="Value")
    d = s.v("NORMALIZE", near)
    h = s.sub(b, 1.0)
    t = s.ctl["clock"]
    fan = s.noise4(d, s.add(s.mul(h, 0.5), s.mul(t, 0.01)), 3.2, 4.0, 0.55, 0.3)
    rays = s.noise4(d, s.add(s.mul(h, 0.8), s.mul(t, 0.02)), 24.0, 4.0, 0.65, 0.2)
    spic = s.noise4(d, s.add(s.mul(h, 9.0), s.mul(t, 0.25)), 130.0, 3.0, 0.6)
    fan = s.smooth(fan, 0.34, 0.70)
    # spicules: a ragged red fringe right at the edge
    top = s.add(0.003, s.mul(s.smooth(spic, 0.35, 0.8), 0.020))
    e1 = s.mul(s.expo(s.math("DIVIDE", s.mul(h, -1.0), top)), 0.75)
    e2 = s.mul(s.expo(s.mul(h, -15.0)), s.add(0.16, s.mul(fan, 0.34)), s.add(0.45, s.mul(rays, 1.1)))
    e3 = s.mul(s.expo(s.mul(h, -3.6 / wide)), s.add(0.010, s.mul(fan, 0.090)), s.add(0.25, s.mul(rays, 1.5)))
    fade = s.smooth(b, reach * 0.55, reach * 0.97, (1.0, 0.0))
    st = s.mul(s.add(e1, e2, e3), fade, s.ctl["corona"], s.smooth(h, -0.003, 0.0005), geo.outputs["Backfacing"])
    col = s.mix(s.smooth(h, 0.0, 0.05), e2f.rgba(*EMBER), e2f.rgba(1.0, 0.31, 0.040))
    return s.glow(col, st)


def mat_haze_ball(name, ctl, rb, color, strength, drive="loops", flash=0.0):
    """A soft ball of light (over an active region): brightest through its middle, nothing at its edge."""
    s = Sh(name, ctl)
    I, geo = s.ray()
    P = s.v("SCALE", s.obj(), scale=1.0 / rb)
    near = s.v("SUBTRACT", P, s.v("SCALE", I, scale=s.dot(P, I)))
    b2 = s.dot(near, near)
    k = s.math("POWER", s.math("MAXIMUM", s.sub(1.0, b2), 0.0), 3.0)
    n = s.noise4(near, s.mul(s.ctl["clock"], 0.05), 2.2, 4.0, 0.6)
    st = s.mul(k, s.add(0.3, s.mul(n, 1.4)), strength, s.ctl[drive])
    if flash:
        st = s.add(st, s.mul(s.ctl["flare"], flash, s.math("POWER", k, 2.5)))
    return s.glow(e2f.rgba(*color), s.mul(st, s.sub(1.0, geo.outputs["Backfacing"])))


def mat_thread(name, ctl, drive, strength, dim=EMBER, hot=PALE, flow=0.5, flash=0.0, legs=False):
    """Thin glowing curves: attributes glow (per point), t (0..1 along), id (per curve)."""
    s = Sh(name, ctl)
    g, t, i = s.attr("glow"), s.attr("t"), s.attr("id")
    fc, _ = s.facing()
    w = s.add(s.mul(i, 37.0), s.mul(s.ctl["clock"], 0.10))
    c = s.new("ShaderNodeCombineXYZ")
    s.set(c, 0, s.sub(s.mul(t, 5.0), s.mul(s.ctl["clock"], 0.35)))
    knots = s.noise4(c.outputs[0], w, 1.0, 3.0, 0.6)
    ends = s.mul(s.smooth(t, 0.0, 0.07), s.smooth(t, 0.93, 1.0, (1.0, 0.0)))
    k = s.mul(g, ends, s.add(1.0 - flow, s.mul(s.smooth(knots, 0.3, 0.75), 2 * flow)))
    if legs:
        k = s.mul(k, s.mixf(s.smooth(s.attr("z"), 0.12, 0.50), s.ctl["legs"], 1.0))
    st = s.mul(k, strength, s.ctl[drive], s.math("POWER", fc, 0.8))
    if flash:
        st = s.mul(st, s.add(1.0, s.mul(s.ctl["flare"], flash, s.attr("near"))))
    col = s.mix(s.smooth(k, 0.1, 1.5), e2f.rgba(*dim), e2f.rgba(*hot))
    return s.glow(col, st)


# ----------------------------------------------------------------------------- curves


def strands(name, pts, radius, col, mat, **attrs):
    """Hair curves from pts (N, K, 3); radius (N, K) or a number; attrs (N, K) floats."""
    n, k, _ = pts.shape
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([k] * n)
    cu.attributes["position"].data.foreach_set("vector", pts.astype(np.float32).ravel())
    full = lambda a: np.broadcast_to(np.asarray(a, np.float32), (n, k)).ravel()
    ra = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    ra.data.foreach_set("value", full(radius))
    attrs.setdefault("t", np.linspace(0, 1, k)[None, :])
    attrs.setdefault("id", np.random.default_rng(1).random((n, 1)))
    for key, a in attrs.items():
        cu.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", full(a))
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    e2f.link(ob, col)
    unlit(ob)
    return ob


def unlit(ob):
    """Seen by the camera only: it adds nothing to other surfaces, so it costs nothing there."""
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(ob, a, False)
    return ob


def resample(path, k):
    """(M, 3) to k evenly spaced points."""
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    x = np.linspace(0, d[-1], k)
    return np.stack([np.interp(x, d, path[:, i]) for i in range(3)], 1), d[-1]


def trace(kind, seeds, step=0.004, count=700):
    """Follow the field from the seeds (solar radii); returns the closed loops as a list of (M, 3)."""
    pos, q, _ = charges(kind)
    pos, q = pos[:-420], q[:-420]                       # the quiet Sun's weak charges hardly bend a loop: leave them out (fast)
    p = np.asarray(seeds, np.float32)
    B = field(p, pos, q)
    sg = np.sign((B * p).sum(1))[:, None]
    track = [p.copy()]
    alive = np.ones(len(p), bool)
    for i in range(count):
        B = field(p, pos, q)
        B /= np.linalg.norm(B, axis=1)[:, None] + 1e-9
        r = np.linalg.norm(p, axis=1)
        p = p + (B * sg * (step * (1 + 5 * np.maximum(r - 1, 0)))[:, None]) * alive[:, None]
        r = np.linalg.norm(p, axis=1)
        if i > 3:
            alive &= r > 0.9995
        track.append(p.copy())
        if not alive.any():
            break
    T = np.stack(track, 1)
    out = []
    for j in range(len(p)):
        if alive[j]:
            continue
        r = np.linalg.norm(T[j], axis=1)
        end = np.argmax(r[4:] <= 0.9996) + 5
        out.append(T[j, :end + 1])
    return out


def loops(kind, radius, col, mat, center_dir, spots, seed, bundles=46, per=11, spread=0.0022, hmin=0.012, hmax=0.42, thick=0.00062, name="loops", bright=1.0):
    """Bundles of loops over one active region: seeds sit round its spots, thin threads close together."""
    rng = np.random.default_rng(seed)
    e, n = frame_of(center_dir)
    seeds = []
    w = np.array([abs(c) for *_, c in spots]) ** 0.7
    w /= w.sum()
    for _ in range(bundles):
        x, y, c = spots[rng.choice(len(spots), p=w)]
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0.012, 0.050) * math.sqrt(abs(c)) + 0.004
        bx, by = x + r * math.cos(a), y + r * math.sin(a)
        for _ in range(per):
            seeds.append(unit(center_dir + e * (bx + rng.normal(0, spread)) + n * (by + rng.normal(0, spread))) * 1.0005)
    lines = trace(kind, np.array(seeds))
    K, P, G, Z = 56, [], [], []
    for L in lines:
        h = np.linalg.norm(L, axis=1).max() - 1
        if not hmin < h < hmax:
            continue
        pts, length = resample(L, K)
        P.append(pts)
        z = np.linalg.norm(pts, axis=1) - 1
        g = math.exp(rng.normal(-0.35, 0.75)) * (0.55 + 0.75 * np.exp(-z / 0.035)) * min(1.0, 0.45 + 0.05 / h)
        G.append(g * bright)
        Z.append(z)
    if not P:
        return None
    P, G, Z = np.array(P), np.array(G), np.array(Z)
    near = np.exp(-((P[:, K // 2] - center_dir) ** 2).sum(1) / 0.02)[:, None]
    return strands(name, P * radius, radius * thick * (1 + 6 * np.clip(Z, 0, 0.25)), col, mat, glow=G, near=near)


# ----------------------------------------------------------------------------- the cloud (its own units: foot at the origin, top at z = 1)


class Swirl:
    """A smooth random vector field: neighbours move together, so threads bend in bundles."""

    def __init__(self, seed, scales=(2.5, 5.5, 12.0), amps=(1.0, 0.45, 0.18), waves=7):
        r = np.random.default_rng(seed)
        self.t = [(r.normal(size=(waves, 3)) * s, r.uniform(0, 6.283, (waves, 3)), a / math.sqrt(waves)) for s, a in zip(scales, amps)]

    def __call__(self, p):
        sh = p.shape
        q = p.reshape(-1, 3)
        out = np.zeros_like(q)
        for k, ph, a in self.t:
            d = q @ k.T
            for j in range(3):
                out[:, j] += a * np.sin(d + ph[:, j]).sum(1)
        return out.reshape(sh)


def rope_axis(s):
    si, co = np.sin(np.pi * s), np.cos(np.pi * s)
    return np.stack([-co * (0.045 + 0.30 * si), np.zeros_like(s), 0.79 * np.power(si, 0.80)], -1)


def rope(rho, phi, turns, K=110, fat=0.20, s0=0.004):
    """Points of threads wound round the arch: rho 0..1 (how far out), phi the start angle. Returns (N, K, 3)."""
    s = np.linspace(s0, 1 - s0, K)
    A = rope_axis(s)
    T = np.gradient(A, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.stack([-T[:, 2], np.zeros(K), T[:, 0]], -1)           # in the arch's plane
    a = 0.012 + fat * np.power(np.sin(np.pi * s), 1.1)
    ang = phi[:, None] + 2 * np.pi * turns[:, None] * s[None, :]
    r = rho[:, None] * a[None, :]
    return A[None] + (r * np.cos(ang))[..., None] * N[None] + (r * np.sin(ang))[..., None] * np.array((0, 1.0, 0)), s


def bulb(th, ph, w=0.60):
    """The outer bubble: th 0 (top) .. pi (foot)."""
    z = 0.5 + 0.5 * np.cos(th)
    r = w * np.sin(th) * np.power(z, 0.42)
    return np.stack([r * np.cos(ph), r * np.sin(ph) * 0.94, z], -1)


def shell_swirl(seed):
    return Swirl(seed, (3.0, 6.5, 13.0), (1.0, 0.50, 0.16))


def billow(P, sw, scale, lump):
    """Push points of the bubble out into rounded swellings with creases between."""
    c = np.array((0, 0, 0.60))
    D = P - c
    D = D / np.linalg.norm(D, axis=-1)[..., None]
    bump = sw(P)
    k = np.clip(P[..., 2] * 2.2, 0, 1)[..., None]
    bil = 0.8 - 1.5 * np.sqrt(bump[..., :1] ** 2 + 0.03)
    P = c + (P - c) * scale + D * (bil * lump * k) + bump * lump * 0.35 * k
    P[..., 2] = np.maximum(P[..., 2], 0.0)
    return P, bump


def veil(n, rng, seed, scale, lump, wander=0.16, K=90):
    """Threads lying in the bubble's skin, from the foot over the top or part of the way. Returns (N, K, 3), th."""
    sw, w2 = shell_swirl(seed), Swirl(seed + 50, (4.0, 10.0, 24.0), (1.0, 0.6, 0.3))
    k = max(6, n // 22)
    base = rng.uniform(0, 2 * math.pi, k)
    j = rng.integers(0, k, n)
    ph = base[j] + rng.normal(0, 0.055, n)
    mid = rng.uniform(0.30, 0.66, k)[j] + rng.normal(0, 0.04, n)             # where along the way it is, and how long
    half = np.minimum(rng.uniform(0.10, 0.26, k)[j] * rng.uniform(0.6, 1.2, n), mid - 0.05)
    s = np.linspace(-1, 1, K)[None, :]
    th = math.pi * (mid[:, None] + half[:, None] * s)
    lean = rng.normal(0, 0.55, k)[j]
    F = ph[:, None] + lean[:, None] * half[:, None] * s * 3.0
    F = np.where(th < 0, F + math.pi, F)
    th = np.clip(np.abs(th), 0.002, math.pi - 0.02)
    P = bulb(th, F)
    depth = 1.0 - 0.16 * rng.random(n) ** 2.0
    P, _ = billow(P, sw, scale, lump)
    c = np.array((0, 0, 0.60))
    P = c + (P - c) * depth[:, None, None] + w2(P) * wander * 0.12
    P[..., 2] = np.maximum(P[..., 2], 0.0)
    return P, th


def shell(name, col, mat, scale=1.0, lump=0.05, seed=1, n=(300, 420)):
    sw = shell_swirl(seed)
    nt, npn = n
    th = np.linspace(0.0005, math.pi - 0.02, nt)
    ph = np.linspace(0, 2 * math.pi, npn, endpoint=False)
    T, F = np.meshgrid(th, ph, indexing="ij")
    P = bulb(T, F)
    P, bump = billow(P, sw, scale, lump)
    me = bpy.data.meshes.new(name)
    i, j = np.meshgrid(np.arange(nt - 1), np.arange(npn), indexing="ij")
    j2 = (j + 1) % npn
    f = np.stack([i * npn + j, (i + 1) * npn + j, (i + 1) * npn + j2, i * npn + j2], -1).reshape(-1, 4)
    me.from_pydata(P.reshape(-1, 3).tolist(), [], f.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    for key, a in (("th", T / math.pi), ("crease", bump[..., 0])):
        me.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", a.astype(np.float32).ravel())
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    e2f.link(ob, col)
    return unlit(ob)


def mat_shell(name, ctl, strength, color=GOLD, edge=PALE, block=0.0, top=1.0, seed=0.0, fil=1.0):
    """A thin sheet of glowing gas: faint face-on, bright where the line of sight runs along it, and streaked."""
    s = Sh(name, ctl)
    p = s.obj()
    t = s.ctl["clock"]
    fc, _ = s.facing()
    th = s.attr("th")
    # long streaks from foot to top, torn by finer noise
    sp = s.new("ShaderNodeMapping", inputs={"Scale": (1.0, 1.0, 0.34)})
    s.set(sp, "Vector", p)
    warp = s.v("SCALE", s.v("SUBTRACT", s.noise4(p, s.add(seed, s.mul(t, 0.03)), 3.0, 3.0, 0.5, out="Color"), (0.5, 0.5, 0.5)), scale=0.38)
    q = s.v("ADD", sp.outputs[0], warp)
    a = s.noise4(q, s.add(seed, s.mul(t, 0.035)), 6.0, 7.0, 0.62, 0.5)
    ridge = s.sub(1.0, s.math("ABSOLUTE", s.mul(s.sub(s.noise4(q, s.add(seed + 4.0, s.mul(t, 0.03)), 8.5, 5.0, 0.58, 0.4), 0.5), 5.0)))
    ridge = s.math("POWER", s.math("MAXIMUM", ridge, 0.0), 5.0)
    tear = s.noise4(q, s.add(seed + 9.0, s.mul(t, 0.06)), 30.0, 6.0, 0.68, 0.8)
    gas = s.add(s.math("POWER", s.smooth(a, 0.32, 0.78), 1.8), s.mul(ridge, s.smooth(a, 0.35, 0.65), 0.35 * fil))
    gas = s.mul(gas, s.add(0.25, s.mul(s.smooth(tear, 0.28, 0.75), 1.4)))
    path = s.mul(s.math("DIVIDE", 0.34, s.add(fc, 0.26)), s.smooth(fc, 0.0, 0.42))
    lead = s.add(1.0 - 0.7 * top, s.mul(s.smooth(th, 0.10, 0.72, (1.0, 0.0)), 1.1 * top))
    legs = s.mixf(s.smooth(th, 0.50, 0.93), 1.0, s.ctl["legs"])
    st = s.mul(gas, path, lead, legs, s.smooth(th, 0.975, 0.90), strength, s.ctl["cloud"])
    c = s.mix(s.smooth(s.mul(gas, path), 0.10, 0.75), e2f.rgba(*color), e2f.rgba(*edge))
    bl = 0.0
    if block:
        bl = s.mul(s.math("MINIMUM", s.mul(s.add(gas, 0.35), block), 0.85), s.math("MINIMUM", s.ctl["cloud"], 1.0), legs)
    return s.glow(c, st, bl)


# ----------------------------------------------------------------------------- the cloud's gas (a real volume)


def mat_gas(ctl, front=1.0, core=1.0, detail=6.0):
    """The cloud as glowing gas in its own units (see bulb() for the outline): a bright ragged leading edge, a darker
    cavity, the arch of the core. Light and shade per meter are divided by the cloud's height (control "size"), so it
    looks the same at any scale."""
    s = Sh("cloud_gas", ctl)
    p, t = s.obj(), s.ctl["clock"]
    big = s.v("SUBTRACT", s.noise4(p, s.mul(t, 0.03), 2.6, 2.0, 0.5, out="Color"), (0.5, 0.5, 0.5))
    mid = s.v("SUBTRACT", s.noise4(p, s.add(7.0, s.mul(t, 0.05)), 8.0, 4.0, 0.62, out="Color"), (0.5, 0.5, 0.5))
    foot = s.new("ShaderNodeSeparateXYZ")
    s.set(foot, 0, p)
    grow = s.smooth(foot.outputs["Z"], 0.02, 0.40, (0.10, 1.0))
    q = s.v("ADD", p, s.v("SCALE", s.v("ADD", s.v("SCALE", big, scale=0.34), s.v("SCALE", mid, scale=0.13)), scale=grow))
    xyz = s.new("ShaderNodeSeparateXYZ")
    s.set(xyz, 0, q)
    z = s.math("MAXIMUM", xyz.outputs["Z"], 0.004)
    open_ = s.math("DIVIDE", 1.0 / 1.2, s.math("POWER", z, 0.42))              # undo bulb()'s narrowing: the outline becomes a ball
    x1, y1 = s.mul(xyz.outputs["X"], open_), s.mul(xyz.outputs["Y"], open_)
    dz = s.sub(z, 0.5)
    rho = s.mul(s.math("SQRT", s.add(s.mul(x1, x1), s.mul(y1, y1), s.mul(dz, dz))), 2.0)
    # threads: noise drawn out along the way from foot to top
    st = s.new("ShaderNodeCombineXYZ")
    s.set(st, 0, s.mul(x1, 1.0))
    s.set(st, 1, s.mul(y1, 1.0))
    s.set(st, 2, s.mul(z, 0.30))
    fib = s.noise4(st.outputs[0], s.add(3.0, s.mul(t, 0.03)), 13.0, detail, 0.66, 0.35)
    lump = s.noise4(q, s.add(11.0, s.mul(t, 0.03)), 4.2, 3.0, 0.55)
    top = s.smooth(z, 0.05, 0.62, (0.25, 1.0))
    wisps = s.math("POWER", s.smooth(fib, 0.38, 0.73), 2.6)
    lead = s.mul(s.smooth(rho, 0.84, 0.95), s.smooth(rho, 0.955, 1.02, (1.0, 0.0)), 2.6)
    skin = s.mul(lead, s.add(0.05, s.mul(wisps, 5.2)), s.smooth(lump, 0.32, 0.66, (0.06, 1.70)), top)
    inner = s.mul(s.smooth(rho, 0.95, 0.70), 0.016, s.add(0.2, s.mul(wisps, 3.5)))
    # the core: an arch from foot to foot
    dq = s.sub(z, 0.40)
    ring = s.sub(s.math("SQRT", s.add(s.mul(x1, x1), s.mul(dq, dq))), 0.40)
    a2 = s.add(s.mul(ring, ring), s.mul(y1, y1, 1.3))
    tw = s.new("ShaderNodeCombineXYZ")                                          # threads wound round the arch
    ang = s.math("ARCTAN2", y1, ring)
    way = s.math("ARCTAN2", dq, x1)
    s.set(tw, 0, s.math("COSINE", s.add(ang, s.mul(way, 2.0))))
    s.set(tw, 1, s.math("SINE", s.add(ang, s.mul(way, 2.0))))
    s.set(tw, 2, s.mul(s.math("SQRT", a2), 7.0))
    cf = s.noise4(s.v("ADD", tw.outputs[0], s.v("SCALE", mid, scale=1.2)), s.add(s.mul(s.math("COSINE", way), 0.5), s.mul(t, 0.04)), 2.6, detail, 0.66, 0.2)
    cw = s.math("POWER", s.smooth(cf, 0.38, 0.70), 2.4)
    body = s.mul(s.expo(s.mul(a2, -1.0 / 0.0060)), s.add(0.10, s.mul(cw, 15.0)))
    legs = s.mixf(s.smooth(z, 0.12, 0.50), s.ctl["legs"], 1.0)
    fr = s.mul(s.add(skin, inner), front, s.ctl["cloud"], legs)
    co = s.mul(body, core, s.ctl["core"], legs)
    tot = s.add(fr, co)
    share = s.math("DIVIDE", co, s.math("MAXIMUM", tot, 1e-4))
    warm = s.mix(s.smooth(fr, 0.3, 3.0), e2f.rgba(1.0, 0.20, 0.008), e2f.rgba(1.0, 0.47, 0.055))
    hot = s.mix(s.smooth(co, 0.3, 3.0), e2f.rgba(1.0, 0.27, 0.010), e2f.rgba(1.0, 0.58, 0.09))
    col = s.mix(share, warm, hot)
    per = s.math("DIVIDE", 1.0, s.ctl["size"])
    em = s.new("ShaderNodeEmission")
    s.set(em, "Color", col)
    s.set(em, "Strength", s.mul(tot, 2.4, per))
    ab = s.new("ShaderNodeVolumeAbsorption", inputs={"Color": (0.25, 0.10, 0.03, 1)})
    s.set(ab, "Density", s.mul(tot, 1.3, per))
    add = s.new("ShaderNodeAddShader")
    s.l.new(em.outputs[0], add.inputs[0])
    s.l.new(ab.outputs[0], add.inputs[1])
    s.l.new(add.outputs[0], s.out.inputs["Volume"])
    try:
        s.mat.cycles.volume_step_rate = 1.0
    except AttributeError:
        pass
    return s.mat


def gas_box(col, mat):
    """The gas's own room: a coarse, slightly larger bubble round the cloud."""
    nt, npn = 24, 32
    T, F = np.meshgrid(np.linspace(0.001, math.pi - 0.001, nt), np.linspace(0, 2 * math.pi, npn, endpoint=False), indexing="ij")
    P = bulb(T, F)
    P = np.stack([P[..., 0] * 1.30, P[..., 1] * 1.36, 0.52 + (P[..., 2] - 0.5) * 1.22], -1)
    k = np.clip((0.35 - P[..., 2]) / 0.35, 0, 1)[..., None]                      # a wider foot
    P[..., :2] *= 1 + 0.8 * k * np.sin(T)[..., None]
    P[..., 2] = np.maximum(P[..., 2], -0.02)
    f = [(i * npn + j, (i + 1) * npn + j, (i + 1) * npn + (j + 1) % npn, i * npn + (j + 1) % npn) for i in range(nt - 1) for j in range(npn)]
    f += [tuple(range(npn))[::-1], tuple((nt - 1) * npn + j for j in range(npn))]
    me = bpy.data.meshes.new("cloud_gas")
    me.from_pydata(P.reshape(-1, 3).tolist(), [], f)
    me.materials.append(mat)
    ob = bpy.data.objects.new("cloud_gas", me)
    e2f.link(ob, col)
    return unlit(ob)


def mat_front(ctl, W, H, D, seed):
    """The arriving front: a rolling bright face at x = 0 (bulging toward +X), torn gas trailing behind it to x = -D,
    nothing at the box's sides. The box's own center is at x = -0.375 D."""
    s = Sh("front_gas", ctl)
    t = s.ctl["clock"]
    p0 = s.v("ADD", s.obj(), (-0.375 * D, 0.0, 0.0))
    p = s.v("SCALE", p0, scale=2.0 / H)                                        # 1 = half the height
    d = 2.0 * D / H
    big = s.v("SUBTRACT", s.noise4(p, s.add(seed, s.mul(t, 0.04)), 0.85, 2.0, 0.5, out="Color"), (0.5, 0.5, 0.5))
    mid = s.v("SUBTRACT", s.noise4(p, s.add(seed + 7.0, s.mul(t, 0.07)), 2.7, 4.0, 0.62, out="Color"), (0.5, 0.5, 0.5))
    q = s.v("ADD", p, s.v("ADD", s.v("SCALE", big, scale=1.10), s.v("SCALE", mid, scale=0.38)))
    a, b = s.new("ShaderNodeSeparateXYZ"), s.new("ShaderNodeSeparateXYZ")
    s.set(a, 0, q)
    s.set(b, 0, p0)
    ey, ez = s.math("DIVIDE", b.outputs["Y"], W / 2), s.math("DIVIDE", b.outputs["Z"], H / 2)
    r2 = s.add(s.mul(ey, ey), s.mul(ez, ez))
    back = s.mul(s.add(a.outputs["X"], s.mul(r2, 0.24 * d)), -1.0 / d)            # 0 on the face, 1 at the far end
    st = s.new("ShaderNodeCombineXYZ")
    s.set(st, 0, s.mul(a.outputs["X"], 0.9))
    s.set(st, 1, s.mul(a.outputs["Y"], 0.42))
    s.set(st, 2, a.outputs["Z"])
    fib = s.noise4(st.outputs[0], s.add(seed + 3.0, s.mul(t, 0.05)), 4.6, 7.0, 0.68, 0.5)
    lump = s.noise4(q, s.add(seed + 11.0, s.mul(t, 0.04)), 1.3, 3.0, 0.55)
    wisps = s.math("POWER", s.smooth(fib, 0.38, 0.73), 2.6)
    face = s.mul(s.smooth(back, -0.03, 0.05), s.expo(s.mul(s.math("MAXIMUM", back, 0.0), -9.0)))
    trail = s.mul(s.smooth(back, 0.0, 0.12), s.smooth(back, 0.35, 0.80, (1.0, 0.0)), 0.16)
    e4 = s.math("MAXIMUM", s.math("ABSOLUTE", ey), s.math("ABSOLUTE", ez))
    fade = s.mul(s.smooth(r2, 0.12, 0.92, (1.0, 0.0)), s.smooth(e4, 0.80, 0.98, (1.0, 0.0)))
    box = s.mul(s.smooth(b.outputs["X"], -0.98 * D, -0.75 * D), s.smooth(b.outputs["X"], 0.13 * D, 0.24 * D, (1.0, 0.0)))
    tot = s.mul(s.add(face, trail), s.add(0.06, s.mul(wisps, 4.5)), s.smooth(lump, 0.30, 0.66, (0.15, 1.35)), fade, box, s.ctl["glow"])
    col = s.mix(s.smooth(tot, 0.2, 2.4), e2f.rgba(1.0, 0.20, 0.008), e2f.rgba(1.0, 0.47, 0.055))
    em = s.new("ShaderNodeEmission")
    s.set(em, "Color", col)
    s.set(em, "Strength", s.mul(tot, 7.0 / H))
    ab = s.new("ShaderNodeVolumeAbsorption", inputs={"Color": (0.25, 0.10, 0.03, 1)})
    s.set(ab, "Density", s.mul(tot, 2.6 / H))
    add = s.new("ShaderNodeAddShader")
    s.l.new(em.outputs[0], add.inputs[0])
    s.l.new(ab.outputs[0], add.inputs[1])
    s.l.new(add.outputs[0], s.out.inputs["Volume"])
    return s.mat
