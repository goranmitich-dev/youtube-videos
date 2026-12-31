"""Solar Superstorm, set SPACE part 2: the Earth from orbit and from farther out. Photoreal, built from NASA's day and night
pictures (see Pictures below) and data/earth_land.png (coastlines, baked by bake_earth.mjs). Radius 10 units by default, 1 unit = 637 km.

In a chapter (seq.start() has already made the scene):
    import earth
    E = earth.build_earth("NIGHT_NA")
    cam = seq.shot_cam(scene, shot, earth.view_pose("NIGHT_NA", "wide"), push=0.05, clip=earth.CLIP)

build_earth(state="DAY_EAST", center=(0,0,0), radius=10.0, col=None, world=True, sun=None, clouds=None, aurora=None, stars=None, pictures=True) -> E
    North pole +Z, longitude 0 faces +X, east toward +Y. Adds the globe in a collection "earth_set".
    state    a key of STATES: sets the sun, clouds, aurora and swell to start from. All states are the same globe.
    world    False = leave the scene's world, samples and lights alone (E["sun"] is None: the shaders still need sun=)
    sun      (lat, lon) under the Sun, or a vector from the Earth toward the Sun; default the state's
    aurora   True / False: build the aurora or not; default the state's (POLE and BAND only: it costs render time)
    E keys: "col", "root" (empty; key rotation_euler.z to spin the globe: +radians turns it eastward), "globe",
    "clouds", "air" (objects), "sun" (lamp), "values" {name: Value-node socket}, "aurora" (list of objects), "radius", "center"

latlon(lat, lon, alt=0.0, center=(0,0,0), radius=10.0) -> Vector     the point above a place (alt in the same units)
sun_vector(lat, lon) -> Vector toward a Sun that stands overhead at that place
over(lat, lon, dist, lens=35, aim=None, center=, radius=) -> a pose dict (target, az, dist, height, lens, fstop) for
    seq.shot_cam: the camera `dist` units from the center, above that place, looking at the center or at aim=(lat, lon[, alt])
view_pose(state, name=None), camera(name, pose...) as in the other sets. Keep cameras outside 1.07 radii (the air shell).

Values: E["values"][name] is a socket; put(E, name, value, frame=None) sets and, with a frame, keys it;
ramp_value(E, name, [(frame, value), ...]) keys a run of it.
    quebec, northeast, midwest               1 = lit, 0 = dark (the whole region at once; fades in between)
    quebec_sweep, northeast_sweep, midwest_sweep    0 = all lit, 1 = all dark: the dark comes down from north to south with
                                             a ragged edge. sweep_out(E, "quebec", f0, f1) keys it over those frames
    lights       brightness of all city lights (1)
    moon         how much the dark side shows of itself: land, sea and cloud in dim blue light (1)
    cover        cloud cover 0 (clear) .. 1 (heavy)          drift    cloud drift in radians eastward
    wash         0..1 the flare arriving: a soft white front runs over the day side from the point under the Sun outward,
                 leaving a veil behind it          wash_veil  strength of it all (1; key to 0 to let it fade away)
    swell        0..1 the top of the atmosphere puffs up (LIMB)
    aurora, aurora_size, aurora_red          (POLE, BAND) brightness 0..; the oval's angle from the magnetic pole in degrees
                                             at midnight (24 = quiet, 45 = a great storm: over the northern US); how much red
    aurora_time  seconds, already running in real time
aurora_keys(E, size=[(f, v)], bright=[(f, v)], red=[(f, v)])   the same three as runs. size sits in three places (curtains,
    glow, veil): always use put / ramp_value / aurora_keys for it, not the socket.
set_sun(E, (lat, lon) or vector, frame=None)      moves the lamp and the shaders' sun together

Pictures: every state uses NASA's data/earth_day.jpg (Blue Marble, December 2004, 5400 x 2700: land color) and
data/earth_night.jpg (Black Marble 2016, 13500 x 6750: only its city lights). Sea, clouds, air and aurora are procedural.
pictures=False (or a missing file) draws the land by formula and the lights from the city table instead.
Québec's lights are lifted to twice their real strength so that the blackout reads. One day-picture pixel is 7.4 km:
by day at full size keep the camera 16 or more from the center with a 35 mm lens (24 with 50 mm); the "close" view
(12.6) is soft. Views along the edge (LIMB) and the night side (2.9 km a pixel) hold at 12.6.

Views (frames of the set sheet): DAY_EAST wide, coast, terminator, close, then wide with wash 0.42 and 1.0. NIGHT_NA wide,
east, quebec, close, then quebec with its lights half out and out. POLE ring and south, quiet, then the same in the storm.
BAND band, high. LIMB edge, swollen (the same camera, swell 0 and 1). FAR far, mid.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "lib"), HERE):
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import spacekit as SK  # noqa: E402
from earth_cities import cities  # noqa: E402

DATA = os.path.join(HERE, "data")
R0 = 10.0
CLIP = (0.05, 5000.0)
MAG_POLE = (80.8, -72.7)                                  # the geomagnetic pole: the aurora oval's center
AIR_TOP = 1.065                                           # the air shell, in radii
NA_BOX = (14.0, 58.0, -128.0, -52.0)                      # the fine city-light map: lat, lat, lon, lon
WORLD_BOX = (-56.0, 72.0, -180.0, 180.0)
SWEEP = {"quebec": (51.5, 44.6), "northeast": (47.5, 36.2), "midwest": (49.0, 36.5)}
# the switched regions on the real night picture: outlines (lon, lat), rasterized with a soft edge
OUTLINES = {
    "quebec": [(-79.5, 55), (-79.5, 47.3), (-78.9, 46.35), (-77.5, 46.15), (-76.7, 45.75), (-76.0, 45.5), (-75.6, 45.43), (-74.9, 45.62), (-74.45, 45.5), (-74.5, 45.2), (-74.65, 45.0), (-71.5, 45.0), (-71.3, 45.3), (-70.85, 45.25),
               (-70.3, 45.9), (-70.0, 46.7), (-69.2, 47.45), (-68.4, 47.9), (-66.3, 48.03), (-64.0, 48.0), (-63.8, 49.3), (-60.0, 50.0), (-57.1, 51.4), (-64, 52), (-67, 53), (-67, 58), (-79.5, 58)],
    "northeast": [(-75.5, 36.5), (-81.6, 36.55), (-82.0, 37.5), (-82.6, 38.2), (-81.8, 39.0), (-80.6, 40.0), (-80.55, 42.3), (-79.0, 42.75), (-79.05, 43.4), (-76.8, 43.65), (-76.3, 44.2), (-75.0, 45.0), (-71.5, 45.0), (-71.3, 45.3), (-70.85, 45.25),
                  (-70.3, 45.9), (-70.0, 46.7), (-69.2, 47.45), (-68.3, 47.3), (-67.8, 47.05), (-67.8, 45.7), (-67.0, 44.8), (-66.0, 43.5), (-69.0, 40.0), (-73.0, 37.0)],
    "midwest": [(-80.55, 42.0), (-80.6, 40.0), (-81.8, 39.0), (-82.6, 38.2), (-82.0, 37.5), (-83.7, 36.6), (-89.4, 36.5), (-94.6, 36.5), (-94.6, 37.0), (-102, 37), (-102, 41), (-104, 41), (-104, 49), (-95.1, 49.0), (-92, 48.2), (-89.6, 48.0), (-88, 48.2),
                (-84.8, 46.7), (-84.35, 46.45), (-83.5, 46.0), (-82.5, 45.3), (-82.4, 43.0), (-83.05, 42.32), (-83.1, 41.9), (-82.6, 41.7)],
}
REGIONS = list(SWEEP)

#          sun over      cover moon  aurora (size, bright, red)  other Values
STATES = {
    "DAY_EAST": dict(sun=(-3, -43), cover=0.50),
    "NIGHT_NA": dict(sun=(-20, 84), cover=0.30),
    "POLE": dict(sun=(-23, 95), cover=0.30, aurora=(26.0, 1.0, 0.4)),
    "BAND": dict(sun=(-20, 80), cover=0.28, aurora=(44.0, 1.0, 0.72)),
    "LIMB": dict(sun=(12, -78), cover=0.58, clear=0.45),
    "FAR": dict(sun=(-5, -32), cover=0.45),
}


# ----------------------------------------------------------------------------- places and cameras


def latlon(lat, lon, alt=0.0, center=(0, 0, 0), radius=R0):
    a, o, r = math.radians(lat), math.radians(lon), radius + alt
    return Vector(center) + Vector((r * math.cos(a) * math.cos(o), r * math.cos(a) * math.sin(o), r * math.sin(a)))


def sun_vector(lat, lon):
    return latlon(lat, lon, 0.0, (0, 0, 0), 1.0)


def over(lat, lon, dist, lens=35, aim=None, center=(0, 0, 0), radius=R0, fstop=None):
    at = latlon(lat, lon, dist - radius, center, radius)
    tgt = Vector(center) if aim is None else latlon(aim[0], aim[1], aim[2] if len(aim) > 2 else 0.0, center, radius)
    d = at - tgt
    return dict(target=tuple(tgt), az=math.degrees(math.atan2(-d.y, d.x)), dist=math.hypot(d.x, d.y), height=d.z, lens=lens, fstop=fstop)


VIEWS = {
    "DAY_EAST": [("wide", over(30, -84, 33.0, 42, (24, -80))), ("coast", over(22, -66, 18.0, 30, (34, -79))), ("terminator", over(30, -112, 25.0, 42, (32, -122))), ("close", over(35, -69, 12.6, 35, (42, -74.5)))],
    "NIGHT_NA": [("wide", over(26, -86, 27.0, 40, (35, -87))), ("east", over(26, -73, 16.0, 32, (39, -80))), ("quebec", over(38, -69, 13.6, 35, (47.0, -72.5))), ("close", over(35, -69, 12.6, 35, (42, -74.5)))],
    "POLE": [("ring", over(74, -88, 35.0, 42, (66, -90))), ("south", over(56, -92, 27.0, 36, (52, -92)))],
    "BAND": [("band", over(14, -88, 13.6, 24, (36, -90, 0.4))), ("high", over(18, -88, 21.0, 35, (36, -91)))],
    "LIMB": [("edge", over(16, -78, 12.8, 50, (50, -84, 0.10))), ("swollen", over(16, -78, 12.8, 50, (50, -84, 0.10)))],
    "FAR": [("far", dict(over(12, -72, 190.0, 50), target=(0, 0, -7.0))), ("mid", dict(over(18, -80, 75.0, 50), target=(0, 0, -2.5)))],
}


def view_pose(state, name=None):
    return dict(next(p for n, p in VIEWS[state] if name in (None, n)))


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8.0)
    rig.pose(0, target, az, dist, height)
    rig.pivot.animation_data_clear()
    rig.cam.animation_data_clear()
    rig.cam.data.dof.use_dof = fstop is not None
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    return rig


# ----------------------------------------------------------------------------- city lights


def _land_mask():
    img = bpy.data.images.load(os.path.join(DATA, "earth_land.png"), check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    a = np.empty(w * h * img.channels, np.float32)
    img.pixels.foreach_get(a)
    return img, a.reshape(h, w, img.channels)[:, :, 0]       # row 0 = the south pole


def _specks(rng, table):
    """Every light as (lat, lon, brightness, region index): city cores, arms along the main roads, roads between
    neighboring cities, and villages in the country around them."""
    la, lo, w = (np.array([c[i] for c in table]) for i in range(3))
    reg = np.array([REGIONS.index(c[3]) if c[3] in REGIONS else 3 for c in table])
    na = (la > 14) & (la < 58) & (lo > -128) & (lo < -52)
    out = []

    def put(lat, lon, b, r):
        out.append(np.stack([lat, lon, b, np.broadcast_to(r, lat.shape).astype(float)], 1))

    for i in range(len(table)):
        fine = 1.0 if na[i] else 0.45
        c = math.cos(math.radians(la[i]))
        s = (0.035 + 0.085 * w[i] ** 0.42) * (1.0 if na[i] else 1.05)
        n = int(fine * (60 + 1150 * w[i] ** 0.85))
        # built-up area: dense in the middle, lumpy at the edge
        th = rng.uniform(0, 2 * math.pi, n)
        lump = 1 + 0.35 * np.sin(th * 3 + rng.uniform(0, 6)) + 0.25 * np.sin(th * 5 + rng.uniform(0, 6))
        r = s * rng.gamma(1.6, 0.42, n) * lump
        put(la[i] + r * np.sin(th), lo[i] + r * np.cos(th) / c, rng.lognormal(-0.3, 0.8, n) * (0.55 + 0.6 * np.exp(-r / s)), reg[i])
        # arms: roads leading out
        k = rng.integers(5, 9)
        m = int(n * 0.40)
        ang = rng.uniform(0, 2 * math.pi, k)[rng.integers(0, k, m)]
        r = s * rng.exponential(1.7, m)
        ang = ang + 0.25 * np.sin(r / s * 1.3 + ang * 7)
        put(la[i] + r * np.sin(ang) + rng.normal(0, 0.012, m), lo[i] + (r * np.cos(ang) + rng.normal(0, 0.012, m)) / c, rng.lognormal(-0.7, 0.8, m), reg[i])
        # roads to the nearest neighbors
        d = np.hypot(la - la[i], (lo - lo[i]) * c)
        for j in np.argsort(d)[1:5]:
            if d[j] < 0.12 or d[j] > 5.5:
                continue
            q = int(d[j] * (44 if na[i] else 12) * (0.5 + min(1.2, (w[i] * w[j]) ** 0.25)))
            t = rng.uniform(0, 1, q)
            bow = 0.06 * d[j] * np.sin(t * math.pi) * rng.normal() + 0.02 * d[j] * np.sin(t * 9 + i)
            dy, dx = la[j] - la[i], (lo[j] - lo[i]) * c
            ux, uy = -dy / d[j], dx / d[j]
            put(la[i] + dy * t + uy * bow + rng.normal(0, 0.012, q), lo[i] + (dx * t + ux * bow + rng.normal(0, 0.012, q)) / c, rng.lognormal(-1.1, 0.7, q), reg[i])
    # towns and villages: a small cluster each
    for mask, n, spread in ((na, 60000, 1.0), (~na, 9000, 1.1)):
        idx = np.flatnonzero(mask)
        p = w[idx] ** 0.42
        p = p * np.where(lo[idx] < -100, 0.45, 1.0) if mask is na else p
        i = idx[rng.choice(len(idx), n, p=p / p.sum())]
        r, th = spread * rng.gamma(1.5, 0.75, n), rng.uniform(0, 2 * math.pi, n)
        tla, tlo = la[i] + r * np.sin(th), lo[i] + r * np.cos(th) / np.cos(np.radians(la[i]))
        size = rng.pareto(1.6, n) + 0.4
        k = np.minimum(14, (size * 2).astype(int) + 1)
        a = np.repeat(np.arange(n), k)
        put(tla[a] + rng.normal(0, 0.016, a.size), tlo[a] + rng.normal(0, 0.020, a.size), rng.lognormal(-0.55, 0.75, a.size) * np.minimum(2.0, size[a] ** 0.4), 3)
        out[-1][:, 3] = reg[i][a]
    return np.concatenate(out)


def _blur(a, r):
    """Three box blurs of half width r (a soft halo), for a 2D array."""
    for axis in (0, 1) * 3:
        pad = [(0, 0), (0, 0)]
        pad[axis] = (r + 1, r)
        c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis, dtype=np.float64)
        n = 2 * r + 1
        a = ((c[n:] - c[:-n]) if axis == 0 else (c[:, n:] - c[:, :-n])).astype(np.float32) / n
    return a


def _region_map():
    """The three switched regions as a small packed picture over NA_BOX (red, green, blue)."""
    a0, a1, o0, o1 = NA_BOX
    w, h = 1520, 880
    X, Y = np.meshgrid(o0 + (np.arange(w) + 0.5) / w * (o1 - o0), a0 + (np.arange(h) + 0.5) / h * (a1 - a0))
    px = np.zeros((h, w, 4), np.float32)
    px[:, :, 3] = 1
    for c, name in enumerate(REGIONS):
        poly, inside = OUTLINES[name], np.zeros((h, w), bool)
        for (xa, ya), (xb, yb) in zip(poly, poly[1:] + poly[:1]):
            if ya != yb:
                inside ^= ((ya > Y) != (yb > Y)) & (X < (xb - xa) * (Y - ya) / (yb - ya) + xa)
        px[:, :, c] = _blur(inside.astype(np.float32), 1)
    img = bpy.data.images.new("light_regions", w, h, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def _light_map(name, specks, box, w, land, regions):
    """Lights as a packed 8-bit picture: red, green, blue = the three switched regions, alpha = everything else."""
    a0, a1, o0, o1 = box
    h = int(round(w * (a1 - a0) / (o1 - o0)))
    x, y = (specks[:, 1] - o0) / (o1 - o0) * w, (specks[:, 0] - a0) / (a1 - a0) * h
    lh, lw = land.shape
    li = land[np.clip(((specks[:, 0] + 90) / 180 * lh).astype(int), 0, lh - 1), ((specks[:, 1] + 180) / 360 * lw).astype(int) % lw]
    ok = (x > 1) & (x < w - 2) & (y > 1) & (y < h - 2) & (li > 0.485)
    x, y, b, r = x[ok] - 0.5, y[ok] - 0.5, specks[ok, 2], specks[ok, 3].astype(int)
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - ix, y - iy
    px = np.zeros((h, w, 4), np.float32)
    for c in range(4):
        if c < 3 and not regions:
            continue
        s = (r == c) if regions else np.ones(len(r), bool)
        acc = np.zeros(h * w, np.float32)
        for dx, dy, k in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            acc += np.bincount((iy[s] + dy) * w + ix[s] + dx, weights=(b * k)[s], minlength=h * w).astype(np.float32)
        acc = acc.reshape(h, w)
        acc = acc + (0.45 * _blur(acc, 2) + 0.25 * _blur(acc, 6) if regions else 0.30 * _blur(acc, 1))
        px[:, :, c] = 1 - np.exp(-acc * 0.15)
    img = bpy.data.images.new(name, w, h, alpha=True, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


# ----------------------------------------------------------------------------- shader helpers


def _sm(nd, x, a, b):
    n = nd.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    nd.set(n, "Value", x)
    nd.set(n, "From Min", a)
    nd.set(n, "From Max", b)
    return n.outputs["Result"]


def _v(nd, op, a, b=None, k=None):
    n = nd.new("ShaderNodeVectorMath", operation=op)
    nd.set(n, 0, a)
    if b is not None:
        nd.set(n, 1, b)
    if k is not None:
        nd.set(n, "Scale", k)
    return n.outputs["Value" if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else "Vector"]


def _mul(nd, *xs):
    a = xs[0]
    for b in xs[1:]:
        a = nd.math("MULTIPLY", a, b)
    return a


def _controls(E):
    """One node group holds every Value, so all materials of the globe follow the same key."""
    g = bpy.data.node_groups.new("earth_controls", "ShaderNodeTree")
    nd = e2f.Nodes(g)
    out = nd.new("NodeGroupOutput")
    st = STATES[E["state"]]
    vals = dict(lights=1.0, moon=1.0, cover=E["cover"], drift=0.0, wash=0.0, wash_veil=1.0, swell=0.0, aurora=0.0, aurora_size=27.0, aurora_red=0.5, aurora_time=0.0)
    for r in REGIONS:
        vals[r], vals[r + "_sweep"] = 1.0, 0.0
    if E["has_aurora"]:
        vals["aurora_size"], vals["aurora"], vals["aurora_red"] = st.get("aurora", (27.0, 1.0, 0.5))
    for k, v in vals.items():
        g.interface.new_socket(k, in_out="OUTPUT", socket_type="NodeSocketFloat")
        n = nd.new("ShaderNodeValue")
        n.name = n.label = k
        n.outputs[0].default_value = v
        g.links.new(n.outputs[0], out.inputs[k])
        E["values"][k] = n.outputs[0]
    g.interface.new_socket("sun", in_out="OUTPUT", socket_type="NodeSocketVector")
    c = nd.new("ShaderNodeCombineXYZ")
    c.name = "sun"
    g.links.new(c.outputs[0], out.inputs["sun"])
    E["controls"] = g


def _ctl(nd, E):
    n = nd.new("ShaderNodeGroup")
    n.node_tree = E["controls"]
    return n.outputs


def _geo_coords(nd):
    """Unit vector in the globe's own frame, latitude and longitude in degrees, and an equirectangular UV."""
    p = _v(nd, "NORMALIZE", nd.new("ShaderNodeTexCoord").outputs["Object"])
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(p, s.inputs[0])
    lat = nd.math("MULTIPLY", nd.math("ARCSINE", s.outputs["Z"]), 180 / math.pi)
    lon = nd.math("MULTIPLY", nd.math("ARCTAN2", s.outputs["Y"], s.outputs["X"]), 180 / math.pi)
    return p, lat, lon


def _uv(nd, lat, lon, box=(-90, 90, -180, 180)):
    c = nd.new("ShaderNodeCombineXYZ")
    for k, x, a, b in (("X", lon, box[2], box[3]), ("Y", lat, box[0], box[1])):
        nd.set(c, k, nd.math("DIVIDE", nd.math("SUBTRACT", x, a), b - a))
    return c.outputs[0]


def _tex(nd, img, uv, interp="Linear", ext="CLIP"):
    n = nd.new("ShaderNodeTexImage", interpolation=interp, extension=ext)
    n.image = img
    nd.l.new(uv, n.inputs["Vector"])
    return n


def _image(name, color=False):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        return None
    img = bpy.data.images.load(p, check_existing=True)
    if not color:
        img.colorspace_settings.name = "Non-Color"
    if not img.packed_file:
        img.pack()
    return img


def _warp(nd, p, scale, amount, detail=4.0):
    n = nd.noise(scale, detail, 0.55, p, out="Color")
    return _v(nd, "ADD", p, _v(nd, "SCALE", _v(nd, "SUBTRACT", n, (0.5, 0.5, 0.5)), k=amount))


# ----------------------------------------------------------------------------- the globe


def _mat_globe(E, land_img):
    mat, nd, bsdf = e2f.material("earth_surface")
    ctl = _ctl(nd, E)
    p, lat, lon = _geo_coords(nd)
    full = _uv(nd, lat, lon)
    fine = nd.noise(60.0, 6.0, 0.62, p)
    mid = nd.noise(9.0, 7.0, 0.62, p)
    big = nd.noise(3.0, 5.0, 0.55, p)
    d = _tex(nd, land_img, full, "Cubic", "REPEAT").outputs["Color"]
    d = nd.math("ADD", d, nd.math("MULTIPLY", nd.math("SUBTRACT", fine, 0.5), 0.02))
    land = _sm(nd, d, 0.485, 0.515)
    bio = _tex(nd, _image("earth_biome.png"), full, "Linear", "REPEAT").outputs["Color"]
    # nudge the soft biome shapes with noise so that their edges are ragged
    sb = nd.new("ShaderNodeSeparateColor")
    nd.l.new(bio, sb.inputs[0])
    jit = nd.math("ADD", nd.math("MULTIPLY", nd.math("SUBTRACT", mid, 0.5), 0.75), nd.math("MULTIPLY", nd.math("SUBTRACT", fine, 0.5), 0.30))
    dry = nd.math("ADD", nd.math("MULTIPLY", sb.outputs[0], 0.90), nd.math("MULTIPLY", jit, 0.95))
    ridge = nd.new("ShaderNodeTexNoise", noise_type="RIDGED_MULTIFRACTAL", inputs={"Scale": 26.0, "Detail": 6.0, "Roughness": 0.55})
    nd.l.new(_warp(nd, p, 12.0, 0.03), ridge.inputs["Vector"])
    rg = nd.math("MULTIPLY", ridge.outputs[0], 0.55, clamp=True)
    mount = _mul(nd, sb.outputs[1], nd.math("ADD", 0.35, rg))
    alat = nd.math("ABSOLUTE", lat)
    day = _image("earth_day.jpg", color=True) if E["pictures"] else None
    if day:
        pic = _tex(nd, day, full, "Cubic", "REPEAT").outputs["Color"]
        ps = nd.new("ShaderNodeSeparateColor")
        nd.l.new(pic, ps.inputs[0])
        # the picture's own coast: water is much bluer than red. Its sea shows the sea floor, which no camera sees: mostly replaced
        dry_px = _sm(nd, nd.math("DIVIDE", nd.math("ADD", ps.outputs[0], 0.002), nd.math("ADD", ps.outputs[2], 0.002)), 0.30, 0.62)
        # thin capes and islands (Cape Cod, the Keys) come from the coastline data where the picture has lost them
        shore = nd.math("MULTIPLY", land, _sm(nd, d, 0.58, 0.54))
        pic = nd.mix(_mul(nd, shore, nd.math("SUBTRACT", 1.0, dry_px)), pic, e2f.rgba(0.026, 0.028, 0.017))
        land = nd.math("MAXIMUM", nd.math("MULTIPLY", dry_px, _sm(nd, d, 0.30, 0.40)), shore)
        sea = nd.mix(0.11, nd.mix(big, e2f.rgba(0.0035, 0.0125, 0.040), e2f.rgba(0.0055, 0.0190, 0.056)), pic)
        # finer grain than the picture has (one of its pixels is 7.4 km), for close views
        grain = nd.math("ADD", 0.55, nd.math("ADD", nd.math("MULTIPLY", nd.noise(420.0, 5.0, 0.70, p), 0.60), nd.math("MULTIPLY", fine, 0.30)))
        base = nd.mix(land, sea, _v(nd, "SCALE", pic, k=nd.math("MULTIPLY", grain, 1.45)))
    else:
        veg = nd.ramp(dry, [(0.0, (0.026, 0.044, 0.018)), (0.16, (0.050, 0.070, 0.028)), (0.32, (0.118, 0.116, 0.056)), (0.55, (0.205, 0.165, 0.098)), (0.85, (0.34, 0.255, 0.160)), (1.0, (0.46, 0.355, 0.23))])
        grain = nd.noise(330.0, 5.0, 0.68, p)
        # rain forest is a deeper green, the far north a brown-gray taiga and tundra
        veg = nd.mix(_mul(nd, _sm(nd, alat, 16, 6), _sm(nd, dry, 0.30, 0.10)), veg, e2f.rgba(0.017, 0.044, 0.014))
        veg = nd.mix(_sm(nd, nd.math("ADD", alat, nd.math("MULTIPLY", jit, 12.0)), 50, 60), veg, nd.mix(big, e2f.rgba(0.036, 0.052, 0.024), e2f.rgba(0.082, 0.082, 0.048)))
        veg = nd.mix(_sm(nd, nd.math("ADD", alat, nd.math("MULTIPLY", jit, 14.0)), 61, 70), veg, e2f.rgba(0.135, 0.115, 0.082))
        veg = nd.mix(nd.math("MULTIPLY", mount, 1.15, clamp=True), veg, nd.mix(_sm(nd, ridge.outputs[0], 0.5, 1.5), e2f.rgba(0.034, 0.040, 0.024), e2f.rgba(0.17, 0.140, 0.100)))
        tone = nd.math("MAXIMUM", nd.math("ADD", -0.05, nd.math("MULTIPLY", nd.math("ADD", nd.math("MULTIPLY", nd.math("ADD", mid, fine), 0.62), nd.math("MULTIPLY", grain, 0.92)), 1.08)), 0.30)
        veg = _v(nd, "SCALE", veg, k=tone)
        snow_line = nd.math("ADD", nd.math("ADD", alat, nd.math("MULTIPLY", jit, 11.0)), nd.math("MULTIPLY", mount, 31.0))
        snow = nd.math("MAXIMUM", _sm(nd, snow_line, 66, 73), _sm(nd, nd.math("ADD", sb.outputs[2], nd.math("MULTIPLY", jit, 0.25)), 0.35, 0.55))
        peaks = nd.math("ADD", mount, nd.math("MULTIPLY", nd.math("SUBTRACT", alat, 40.0), 0.012))
        snow = nd.math("MAXIMUM", snow, _sm(nd, nd.math("ADD", peaks, nd.math("MULTIPLY", nd.math("SUBTRACT", fine, 0.5), 0.8)), 0.52, 0.74))
        veg = nd.mix(snow, veg, nd.mix(mid, e2f.rgba(0.62, 0.67, 0.72), e2f.rgba(0.82, 0.85, 0.87)))
        tropic = _sm(nd, alat, 34, 20)
        shallow = nd.math("MULTIPLY", _sm(nd, d, 0.36, 0.52), _sm(nd, nd.math("ADD", mid, nd.math("MULTIPLY", tropic, 0.06)), 0.46, 0.66))
        sea = nd.mix(big, e2f.rgba(0.0035, 0.0125, 0.040), e2f.rgba(0.0055, 0.0190, 0.056))
        sea = nd.mix(nd.math("MULTIPLY", shallow, 0.60), sea, nd.mix(tropic, e2f.rgba(0.010, 0.035, 0.060), e2f.rgba(0.018, 0.115, 0.135)))
        pack = _sm(nd, nd.math("ADD", alat, nd.math("MULTIPLY", jit, 16.0)), 74, 79)      # sea ice
        sea = nd.mix(nd.math("MULTIPLY", pack, 0.9), sea, e2f.rgba(0.60, 0.68, 0.74))
        base = nd.mix(land, sea, veg)
        land = nd.math("MAXIMUM", land, pack)
    nd.set(bsdf, "Base Color", base)
    nd.set(bsdf, "Roughness", nd.mixf(land, nd.math("ADD", 0.36, nd.math("MULTIPLY", mid, 0.16)), 0.95))
    nd.set(bsdf, "Specular IOR Level", nd.mixf(land, 0.30, 0.08))
    nd.set(bsdf, "Normal", nd.bump(_mul(nd, nd.math("ADD", nd.math("MULTIPLY", mount, 1.0), nd.math("MULTIPLY", fine, 0.12)), land), strength=0.55, distance=0.07 * E["radius"] / R0))

    # --- the dark side: a dim blue moonlight on everything, and the cities
    nrm = nd.new("ShaderNodeNewGeometry").outputs["Normal"]
    up = _v(nd, "DOT_PRODUCT", nrm, ctl["sun"])
    night = _sm(nd, up, 0.02, -0.14)
    dim = _v(nd, "MULTIPLY", nd.mix(0.72 if day else 0.45, base, nd.mix(land, e2f.rgba(0.003, 0.008, 0.018), e2f.rgba(0.110, 0.108, 0.108))), (0.075, 0.110, 0.170))
    moon = _v(nd, "SCALE", dim, k=_mul(nd, night, ctl["moon"]))

    ragged = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(22.0, 3.0, 0.6, p), 0.5), 2.6)
    lat2 = nd.math("ADD", lat, ragged)
    level = {}
    for r in REGIONS:
        n_, s_ = SWEEP[r]
        cut = nd.math("ADD", n_ + 1.8, nd.math("MULTIPLY", ctl[r + "_sweep"], (s_ - 1.8) - (n_ + 1.8)))
        level[r] = nd.math("MULTIPLY", ctl[r], _sm(nd, nd.math("SUBTRACT", lat2, cut), 0.22, -0.22))
    gain = 1.0
    night_img = _image("earth_night.jpg", color=True) if E["pictures"] else None
    if night_img:
        lum = nd.new("ShaderNodeRGBToBW")
        npic = _tex(nd, night_img, full, "Cubic", "REPEAT").outputs["Color"]
        nd.l.new(npic, lum.inputs[0])
        # the picture's moonlit land and sea lie below 0.012 (linear): only what is brighter is a light
        total = nd.math("POWER", nd.math("MULTIPLY", nd.math("MAXIMUM", nd.math("SUBTRACT", lum.outputs[0], 0.014), 0.0), 1.02), 0.72)
        total = nd.math("MULTIPLY", total, _sm(nd, lum.outputs[0], 0.012, 0.03))
        # moonlit ice near the poles is as bright as a village, but blue: only warm pixels count as lights there
        ns = nd.new("ShaderNodeSeparateColor")
        nd.l.new(npic, ns.inputs[0])
        warmth = _sm(nd, nd.math("DIVIDE", ns.outputs[0], nd.math("ADD", ns.outputs[2], 0.001)), 0.95, 1.25)
        total = nd.math("MULTIPLY", total, nd.mixf(_sm(nd, nd.math("ABSOLUTE", lat), 55, 59), 1.0, warmth))
        sc = nd.new("ShaderNodeSeparateColor")
        nd.l.new(_tex(nd, _region_map(), _uv(nd, lat, lon, NA_BOX)).outputs["Color"], sc.inputs[0])
        for i, r in enumerate(REGIONS):
            total = nd.math("MULTIPLY", total, nd.mixf(sc.outputs[i], 1.0, level[r]))
        # Quebec's real lights are small and lie on snow: lifted so that the blackout reads
        gain = nd.mixf(sc.outputs[0], 1.15, 2.3)
    else:
        rng = np.random.default_rng(16)
        sp = _specks(rng, cities())
        na = _tex(nd, _light_map("lights_na", sp, NA_BOX, 4096, E.pop("_land"), True), _uv(nd, lat, lon, NA_BOX), "Cubic")
        a0, a1, o0, o1 = NA_BOX
        out_na = (sp[:, 0] < a0) | (sp[:, 0] > a1) | (sp[:, 1] < o0) | (sp[:, 1] > o1)
        wo = _tex(nd, _light_map("lights_world", sp[out_na], WORLD_BOX, 5760, E.pop("_land2"), False), _uv(nd, lat, lon, WORLD_BOX), "Cubic")
        sc = nd.new("ShaderNodeSeparateColor")
        nd.l.new(na.outputs["Color"], sc.inputs[0])
        total = nd.math("ADD", na.outputs["Alpha"], wo.outputs["Alpha"])
        for i, r in enumerate(REGIONS):
            total = nd.math("ADD", total, nd.math("MULTIPLY", sc.outputs[i], level[r]))
    total = nd.math("MAXIMUM", total, 0.0)
    warm = nd.ramp(total, [(0.0, (1.0, 0.38, 0.10)), (0.30, (1.0, 0.48, 0.15)), (0.75, (1.0, 0.58, 0.23)), (1.0, (1.0, 0.70, 0.36))])
    power = nd.math("ADD", nd.math("MULTIPLY", total, 1.15), nd.math("MULTIPLY", nd.math("POWER", total, 3.0), 1.3))
    lights = _v(nd, "SCALE", warm, k=_mul(nd, power, night, ctl["lights"], gain))
    glow = _v(nd, "ADD", moon, lights)
    nd.set(bsdf, "Emission Color", glow)
    nd.set(bsdf, "Emission Strength", 1.0)
    mat.cycles.emission_sampling = "NONE"
    return mat


# weather systems: (lat, lon, size in degrees, turn in radians); turns are counterclockwise in the north
LOWS = [(50, -40, 12, 2.6), (52, -152, 14, 4.4), (57, -20, 11, 3.8), (16, -44, 6, 5.0), (42, -138, 10, 2.0), (-48, -30, 13, -4.2), (-46, 70, 14, -4.2), (-50, 140, 13, -4.0), (44, 160, 12, 4.2), (-44, -100, 13, -4.0)]


def _mat_clouds(E):
    mat, nd, bsdf = e2f.material("earth_clouds", Roughness=1.0, **{"Specular IOR Level": 0.0})
    ctl = _ctl(nd, E)
    p, lat, lon = _geo_coords(nd)
    rot = nd.new("ShaderNodeVectorRotate", rotation_type="Z_AXIS")
    nd.l.new(p, rot.inputs["Vector"])
    nd.l.new(nd.math("MULTIPLY", ctl["drift"], -1.0), rot.inputs["Angle"])
    q = rot.outputs[0]
    boost = 0.0
    for la, lo, size, turn in LOWS:
        c = sun_vector(la, lo)
        dist = _v(nd, "DISTANCE", q, tuple(c))
        rel = nd.math("DIVIDE", dist, math.radians(size))
        fall = nd.math("SUBTRACT", 1.0, rel, clamp=True)
        r = nd.new("ShaderNodeVectorRotate", rotation_type="AXIS_ANGLE")
        nd.set(r, "Axis", tuple(c))
        nd.l.new(q, r.inputs["Vector"])
        nd.l.new(nd.math("MULTIPLY", nd.math("MULTIPLY", fall, fall), -turn), r.inputs["Angle"])
        q = r.outputs[0]
        boost = nd.math("ADD", boost, nd.math("MULTIPLY", _sm(nd, fall, 0.0, 0.8), 0.17))
    # wind stretches clouds along the parallels
    st = _v(nd, "MULTIPLY", q, (1.0, 1.0, 1.7))
    big = nd.noise(2.6, 4.0, 0.55, _warp(nd, st, 2.0, 0.45))
    med = nd.noise(8.5, 9.0, 0.62, _warp(nd, st, 5.0, 0.16, 5.0))
    puffs = nd.noise(75.0, 5.0, 0.62, _warp(nd, st, 14.0, 0.05))
    a = nd.math("ABSOLUTE", lat)
    belt = nd.math("ADD", nd.math("MULTIPLY", _sm(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", lat, 6.0)), 9.0, 0.0), 0.08), nd.math("MULTIPLY", _sm(nd, a, 36, 56), 0.07))
    dryb = nd.math("MULTIPLY", _sm(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", a, 25.0)), 11.0, 0.0), -0.05)
    # keep the United States mostly clear, so that the continent reads
    clear = nd.math("MULTIPLY", _sm(nd, _v(nd, "DISTANCE", p, tuple(sun_vector(37, -89))), 0.50, 0.15), -0.062 * STATES[E["state"]].get("clear", 1.0))
    x = nd.math("ADD", nd.math("MULTIPLY", big, 0.50), nd.math("MULTIPLY", med, 0.50))
    for t in (belt, dryb, clear, boost, nd.math("MULTIPLY", nd.math("SUBTRACT", puffs, 0.5), 0.13), nd.math("MULTIPLY", nd.math("SUBTRACT", ctl["cover"], 0.5), 0.26)):
        x = nd.math("ADD", x, t)
    dens = _sm(nd, x, 0.505, 0.700)
    haze = nd.math("MULTIPLY", _sm(nd, x, 0.44, 0.62), 0.12)
    alpha = nd.math("ADD", nd.math("MULTIPLY", dens, 0.93), haze, clamp=True)
    nd.set(bsdf, "Base Color", e2f.gray(0.80))
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", x, nd.math("MULTIPLY", puffs, 0.05)), strength=0.55, distance=0.40 * E["radius"] / R0))
    up = _v(nd, "DOT_PRODUCT", nd.new("ShaderNodeNewGeometry").outputs["Normal"], ctl["sun"])
    night = _sm(nd, up, 0.02, -0.14)
    nd.set(bsdf, "Alpha", nd.math("MULTIPLY", alpha, nd.mixf(night, 1.0, 0.75)))
    nd.set(bsdf, "Emission Color", e2f.rgba(0.42, 0.60, 1.0))
    nd.set(bsdf, "Emission Strength", _mul(nd, night, ctl["moon"], 0.0105))
    mat.cycles.emission_sampling = "NONE"
    return mat


def _view_ray(nd, E):
    """Where the camera's ray passes the globe, from the front of a shell: (direction of the point the light comes from,
    closest distance to the center in radii, cosine of the view at the ground)."""
    geo = nd.new("ShaderNodeNewGeometry")
    rel = _v(nd, "SCALE", _v(nd, "SUBTRACT", geo.outputs["Position"], tuple(E["center"])), k=1.0 / E["radius"])
    inc = geo.outputs["Incoming"]                         # toward the camera
    t = _v(nd, "DOT_PRODUCT", rel, inc)                   # how far behind the front the closest point lies
    q = _v(nd, "SUBTRACT", rel, _v(nd, "SCALE", inc, k=t))
    b = _v(nd, "LENGTH", q)
    cosg = nd.math("SQRT", nd.math("MAXIMUM", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", b, b)), 0.0))
    g = _v(nd, "NORMALIZE", _v(nd, "ADD", q, _v(nd, "SCALE", inc, k=cosg)))
    return geo, g, b, cosg


def _shell_out(nd, mat, geo, color, alpha):
    """Front side: alpha dims what is behind, color is added. Back side: nothing."""
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    tr = nd.new("ShaderNodeBsdfTransparent")
    front = nd.math("SUBTRACT", 1.0, geo.outputs["Backfacing"])
    nd.set(tr, "Color", nd.mix(nd.math("MULTIPLY", alpha, front), e2f.gray(1), e2f.gray(0)))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", color)
    nd.set(em, "Strength", front)
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(tr.outputs[0], ad.inputs[0]), nd.l.new(em.outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"


def _mat_air(E):
    mat, nd, bsdf = e2f.material("earth_air")
    nd.n.remove(bsdf)
    ctl = _ctl(nd, E)
    geo, g, b, cosg = _view_ray(nd, E)
    up = _v(nd, "DOT_PRODUCT", g, ctl["sun"])
    lit = _sm(nd, up, -0.16, 0.30)
    h = nd.math("MAXIMUM", nd.math("SUBTRACT", b, 1.0), 0.0)
    swell = ctl["swell"]
    outside = nd.math("GREATER_THAN", b, 1.0)
    # over the disk: blue veil growing toward the edge
    veil = nd.math("DIVIDE", 0.034, nd.math("ADD", cosg, 0.058))
    # beyond the edge: layers falling off with height, all of them lifted by the swell
    ripple = nd.math("ADD", 1.0, _mul(nd, swell, nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(9.0, 3.0, 0.5, g), 0.5), 0.9)))
    hs = lambda base, puff: nd.math("DIVIDE", h, _mul(nd, nd.math("ADD", base, nd.math("MULTIPLY", swell, puff)), ripple))
    falloff = lambda z: nd.math("EXPONENT", nd.math("MULTIPLY", z, -1.0))
    low, blue, high = falloff(hs(0.0016, 0.0004)), falloff(hs(0.0042, 0.0060)), falloff(hs(0.0085, 0.0170))
    cut = _sm(nd, h, AIR_TOP - 1.0, (AIR_TOP - 1.0) * 0.55)
    edge = lambda x: nd.mixf(outside, veil, x)
    day = _v(nd, "SCALE", (0.18, 0.42, 1.0), k=nd.math("MULTIPLY", edge(blue), 0.80))
    day = _v(nd, "ADD", day, _v(nd, "SCALE", (0.72, 0.88, 1.0), k=nd.mixf(outside, nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, cosg), 14.0), 0.42), nd.math("MULTIPLY", low, 0.42))))
    thin = nd.math("ADD", 0.05, nd.math("MULTIPLY", swell, 0.30))
    day = _v(nd, "ADD", day, _v(nd, "SCALE", (0.10, 0.26, 1.0), k=_mul(nd, high, outside, thin)))
    # sunset band along the terminator, strongest at the edge
    dusk = _mul(nd, _sm(nd, up, -0.15, -0.02), _sm(nd, up, 0.17, 0.02))
    day = nd.mix(nd.math("MULTIPLY", dusk, nd.mixf(outside, 0.28, nd.math("MULTIPLY", low, 0.9))), day, _v(nd, "SCALE", (1.0, 0.42, 0.14), k=nd.math("MULTIPLY", edge(low), 0.55)))
    col = _v(nd, "SCALE", day, k=lit)
    # night: a thin blue line and the faint green airglow above it
    night = nd.math("SUBTRACT", 1.0, lit)
    nl = _v(nd, "SCALE", (0.10, 0.30, 1.0), k=nd.mixf(outside, nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, cosg), 9.0), 0.13), nd.math("MULTIPLY", blue, 0.16)))
    ag = nd.math("DIVIDE", nd.math("SUBTRACT", h, 0.0145), 0.0030)
    ag = nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MULTIPLY", ag, ag), -1.0))
    nl = _v(nd, "ADD", nl, _v(nd, "SCALE", (0.22, 0.60, 0.30), k=_mul(nd, ag, outside, 0.030)))
    col = _v(nd, "ADD", col, _v(nd, "SCALE", nl, k=nd.math("MULTIPLY", night, ctl["moon"])))
    # the flare: a white front running out from the point under the Sun, a veil behind it
    ang = nd.math("ARCCOSINE", nd.math("MINIMUM", nd.math("MAXIMUM", up, -1.0), 1.0))
    front = nd.math("SUBTRACT", nd.math("MULTIPLY", ctl["wash"], 2.05), 0.22)
    behind = _sm(nd, nd.math("SUBTRACT", front, ang), -0.20, 0.10)
    crest = nd.math("DIVIDE", nd.math("SUBTRACT", nd.math("SUBTRACT", front, ang), 0.03), 0.13)
    crest = nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MULTIPLY", crest, crest), -1.0))
    amt = _mul(nd, nd.math("ADD", nd.math("MULTIPLY", behind, 0.13), nd.math("MULTIPLY", crest, 0.42)), _sm(nd, up, -0.05, 0.40), ctl["wash_veil"], _sm(nd, ctl["wash"], 0.0, 0.06), nd.mixf(outside, 1.0, blue))
    col = _v(nd, "ADD", col, _v(nd, "SCALE", (1.0, 0.97, 0.92), k=amt))
    col = _v(nd, "SCALE", col, k=nd.mixf(outside, 1.0, cut))
    alpha = _mul(nd, nd.mixf(outside, nd.math("MULTIPLY", veil, 0.9, clamp=True), nd.math("MULTIPLY", low, 0.8)), nd.math("ADD", nd.math("MULTIPLY", lit, 0.7), 0.25))
    _shell_out(nd, mat, geo, col, alpha)
    return mat


# ----------------------------------------------------------------------------- the aurora


OVAL_EQ = (0.90, 0.10)                                    # the oval's angle: size * (a + b cos(angle from midnight))


def _aurora_curtains(E, col, midnight):
    """Hanging curtains: ribbons around the magnetic pole, shaped by geometry nodes so that the oval can grow."""
    rows, n, m = [], 1800, 7
    rng = np.random.default_rng(5)
    offs = [-3.6, -2.0, -0.9, 0.0, 0.8, 1.7, 3.0]
    for i, o in enumerate(offs):
        rows.append((o, 11.7 * i + 3.0, 1.0 - 0.10 * abs(o), rng.uniform(0.75, 1.2)))
    k = len(rows)
    ii, uu, vv = np.meshgrid(np.arange(k), np.arange(n), np.arange(m), indexing="ij")
    ii, uu, vv = ii.ravel(), uu.ravel(), vv.ravel()
    me = bpy.data.meshes.new("aurora_curtains")
    r, u, v = np.meshgrid(np.arange(k), np.arange(n), np.arange(m - 1), indexing="ij")
    f = lambda a, b, c: a * n * m + (b % n) * m + c
    faces = np.stack([f(r, u, v), f(r, u + 1, v), f(r, u + 1, v + 1), f(r, u, v + 1)], -1).reshape(-1, 4)
    ang = uu / n * 2 * math.pi
    co = np.stack([np.cos(ang), np.sin(ang), vv / (m - 1)], 1).astype(np.float32)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    t = np.array(rows)
    for name, a in (("a_ang", ang), ("a_v", vv / (m - 1)), ("a_off", t[ii, 0]), ("a_seed", t[ii, 1]), ("a_gain", t[ii, 2]), ("a_tall", t[ii, 3])):
        me.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", a.astype(np.float32))
    ob = bpy.data.objects.new("aurora_curtains", me)
    col.objects.link(ob)

    g = bpy.data.node_groups.new("aurora_shape", "GeometryNodeTree")
    g.is_modifier = True
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(g)
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")

    def val(name, x):
        q = nd.new("ShaderNodeValue")
        q.name = q.label = name
        q.outputs[0].default_value = x
        return q.outputs[0]

    def attr(name):
        q = nd.new("GeometryNodeInputNamedAttribute", data_type="FLOAT")
        q.inputs["Name"].default_value = name
        return q.outputs["Attribute"]

    size, clock = val("aurora_size", E["values"]["aurora_size"].default_value), val("aurora_time", 0.0)
    E["geo_values"] = {"aurora_size": size, "aurora_time": clock}
    A, V, off, seed, tall = attr("a_ang"), attr("a_v"), attr("a_off"), attr("a_seed"), attr("a_tall")

    def ring_noise(freq, speed, salt, detail=2.0):
        c = nd.new("ShaderNodeCombineXYZ")
        nd.set(c, "X", nd.math("MULTIPLY", nd.math("COSINE", A), freq))
        nd.set(c, "Y", nd.math("MULTIPLY", nd.math("SINE", A), freq))
        nd.set(c, "Z", nd.math("ADD", nd.math("ADD", seed, salt), nd.math("MULTIPLY", clock, speed)))
        return nd.math("SUBTRACT", nd.noise(1.0, detail, 0.5, c.outputs[0]), 0.5)

    grow = nd.math("ADD", 0.45, nd.math("MULTIPLY", size, 0.020))            # a big oval is also a broad one
    wob = nd.math("ADD", nd.math("MULTIPLY", ring_noise(1.9, 0.012, 0.0), 13.0), nd.math("MULTIPLY", ring_noise(7.0, 0.04, 40.0), 5.5))
    wob = nd.math("ADD", wob, nd.math("MULTIPLY", ring_noise(20.0, 0.10, 80.0, 1.0), 1.7))
    oval = nd.math("MULTIPLY", size, nd.math("ADD", OVAL_EQ[0], nd.math("MULTIPLY", nd.math("COSINE", nd.math("SUBTRACT", A, midnight)), OVAL_EQ[1])))
    colat = nd.math("RADIANS", nd.math("ADD", oval, nd.math("MULTIPLY", nd.math("ADD", off, wob), grow)))
    # sideways folds: the curtain doubles back on itself here and there
    ang2 = nd.math("ADD", A, nd.math("ADD", nd.math("MULTIPLY", ring_noise(9.0, 0.05, 120.0, 1.0), 0.13), nd.math("MULTIPLY", ring_noise(24.0, 0.12, 160.0, 0.0), 0.030)))
    hgt = _mul(nd, V, tall, nd.math("ADD", 0.032, nd.math("MULTIPLY", ring_noise(12.0, 0.08, 200.0), 0.030)), nd.math("ADD", 0.6, nd.math("MULTIPLY", size, 0.018)))
    rad = nd.math("MULTIPLY", nd.math("ADD", 1.0155, hgt), E["radius"])
    s = nd.math("MULTIPLY", rad, nd.math("SINE", colat))
    c = nd.new("ShaderNodeCombineXYZ")
    nd.set(c, "X", nd.math("MULTIPLY", s, nd.math("COSINE", ang2)))
    nd.set(c, "Y", nd.math("MULTIPLY", s, nd.math("SINE", ang2)))
    nd.set(c, "Z", nd.math("MULTIPLY", rad, nd.math("COSINE", colat)))
    sp = nd.new("GeometryNodeSetPosition")
    g.links.new(gi.outputs[0], sp.inputs["Geometry"])
    g.links.new(c.outputs[0], sp.inputs["Position"])
    g.links.new(sp.outputs[0], go.inputs[0])
    ob.modifiers.new("shape", "NODES").node_group = g

    mat, nd, bsdf = e2f.material("aurora_curtain")
    nd.n.remove(bsdf)
    ctl = _ctl(nd, E)
    at = lambda name: nd.new("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]
    A, V, seed, gain = at("a_ang"), at("a_v"), at("a_seed"), at("a_gain")

    def ring(freq, speed, salt, detail=2.0):
        c = nd.new("ShaderNodeCombineXYZ")
        nd.set(c, "X", nd.math("MULTIPLY", nd.math("COSINE", A), freq))
        nd.set(c, "Y", nd.math("MULTIPLY", nd.math("SINE", A), freq))
        nd.set(c, "Z", nd.math("ADD", nd.math("ADD", seed, salt), nd.math("MULTIPLY", ctl["aurora_time"], speed)))
        return nd.noise(1.0, detail, 0.55, c.outputs[0])

    patch = _sm(nd, ring(3.4, 0.03, 7.0, 4.0), 0.42, 0.70)
    rays = nd.math("ADD", 0.50, nd.math("MULTIPLY", _sm(nd, ring(120.0, 0.25, 31.0, 3.0), 0.25, 0.80), 0.60))
    foot = _sm(nd, V, 0.0, 0.07)
    green = _mul(nd, foot, nd.math("EXPONENT", nd.math("MULTIPLY", V, -5.2)))
    red = _mul(nd, _sm(nd, V, 0.10, 0.55), _sm(nd, V, 1.0, 0.35), ctl["aurora_red"])
    geo = nd.new("ShaderNodeNewGeometry")
    face = nd.math("ABSOLUTE", _v(nd, "DOT_PRODUCT", geo.outputs["Normal"], geo.outputs["Incoming"]))
    thick = nd.math("DIVIDE", 0.45, nd.math("MAXIMUM", face, 0.42))
    c = _v(nd, "ADD", _v(nd, "SCALE", (0.10, 1.0, 0.36), k=nd.math("MULTIPLY", green, 1.75)), _v(nd, "SCALE", (1.0, 0.085, 0.13), k=nd.math("MULTIPLY", red, 0.20)))
    rel = _v(nd, "NORMALIZE", _v(nd, "SUBTRACT", geo.outputs["Position"], tuple(E["center"])))
    dark = _sm(nd, _v(nd, "DOT_PRODUCT", rel, ctl["sun"]), 0.14, -0.10)
    # calmer where the curtains stand up against the sky at the edge of the globe
    side = _sm(nd, nd.math("ABSOLUTE", _v(nd, "DOT_PRODUCT", rel, geo.outputs["Incoming"])), 0.0, 0.45)
    dark = nd.math("MULTIPLY", dark, nd.mixf(side, 0.30, 1.0))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", c)
    nd.set(em, "Strength", _mul(nd, patch, rays, thick, gain, ctl["aurora"], dark))
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], ad.inputs[0]), nd.l.new(em.outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], next(x for x in nd.n if x.type == "OUTPUT_MATERIAL").inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    me.materials.append(mat)
    return ob


def _aurora_glow(E, col, midnight):
    """The soft light between the curtains: green on the oval, a broad red veil on its equator side."""
    ob = _sphere("aurora_glow", 1.021 * E["radius"], col, 128, 256)
    mat, nd, bsdf = e2f.material("aurora_glow")
    nd.n.remove(bsdf)
    ctl = _ctl(nd, E)
    p = _v(nd, "NORMALIZE", nd.new("ShaderNodeTexCoord").outputs["Object"])
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(p, s.inputs[0])
    colat = nd.math("MULTIPLY", nd.math("ARCCOSINE", s.outputs["Z"]), 180 / math.pi)
    ang = nd.math("ARCTAN2", s.outputs["Y"], s.outputs["X"])
    t = nd.new("ShaderNodeCombineXYZ", inputs={"Z": nd.math("MULTIPLY", ctl["aurora_time"], 0.02)})
    n1 = nd.noise(3.5, 4.0, 0.55, _v(nd, "ADD", p, t.outputs[0]))
    n2 = nd.noise(16.0, 4.0, 0.6, _v(nd, "ADD", _warp(nd, p, 6.0, 0.12), t.outputs[0]))
    size = ctl["aurora_size"]
    oval = nd.math("MULTIPLY", size, nd.math("ADD", OVAL_EQ[0], nd.math("MULTIPLY", nd.math("COSINE", nd.math("SUBTRACT", ang, midnight)), OVAL_EQ[1])))
    d = nd.math("ADD", nd.math("SUBTRACT", colat, oval), nd.math("MULTIPLY", nd.math("SUBTRACT", n1, 0.5), 9.0))
    bell = lambda x, w: nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("POWER", nd.math("ABSOLUTE", nd.math("DIVIDE", x, w)), 2.0), -1.0))
    wide = nd.math("ADD", 0.5, nd.math("MULTIPLY", size, 0.018))
    g = _mul(nd, bell(d, nd.math("MULTIPLY", wide, 4.2)), nd.math("ADD", 0.25, _sm(nd, n2, 0.35, 0.72)), 0.15)
    r = _mul(nd, bell(nd.math("SUBTRACT", d, nd.math("MULTIPLY", wide, 5.8)), nd.math("MULTIPLY", wide, 4.4)), nd.math("ADD", 0.45, _sm(nd, n2, 0.3, 0.75)), 0.072, ctl["aurora_red"])
    geo = nd.new("ShaderNodeNewGeometry")
    face = nd.math("ABSOLUTE", _v(nd, "DOT_PRODUCT", geo.outputs["Normal"], geo.outputs["Incoming"]))
    thick = nd.math("DIVIDE", 1.0, nd.math("MAXIMUM", face, 0.35))
    dark = _sm(nd, _v(nd, "DOT_PRODUCT", geo.outputs["Normal"], ctl["sun"]), 0.14, -0.10)
    c = _v(nd, "ADD", _v(nd, "SCALE", (0.10, 1.0, 0.38), k=g), _v(nd, "SCALE", (1.0, 0.07, 0.12), k=r))
    _shell_out(nd, mat, geo, _v(nd, "SCALE", c, k=_mul(nd, thick, ctl["aurora"], dark)), 0.0)
    ob.data.materials.append(mat)
    return ob


# ----------------------------------------------------------------------------- building


def _sphere(name, r, col, rings=180, segs=360):
    """A smooth sphere (poles on Z) from numpy arrays."""
    th = np.linspace(0, math.pi, rings + 1)[1:-1]
    ph = np.arange(segs) / segs * 2 * math.pi
    T, F = np.meshgrid(th, ph, indexing="ij")
    co = np.stack([np.sin(T) * np.cos(F), np.sin(T) * np.sin(F), np.cos(T)], -1).reshape(-1, 3)
    co = np.concatenate([co, [[0, 0, 1], [0, 0, -1]]]) * r
    i, j = np.meshgrid(np.arange(rings - 2), np.arange(segs), indexing="ij")
    j2 = (j + 1) % segs
    q = np.stack([i * segs + j, (i + 1) * segs + j, (i + 1) * segs + j2, i * segs + j2], -1).reshape(-1, 4)
    top, bot, last, j = len(co) - 2, len(co) - 1, (rings - 2) * segs, np.arange(segs)
    tris = np.concatenate([np.stack([np.full(segs, top), j, (j + 1) % segs], 1), np.stack([np.full(segs, bot), last + (j + 1) % segs, last + j], 1)])
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.loops.add(q.size + tris.size)
    me.loops.foreach_set("vertex_index", np.concatenate([q.ravel(), tris.ravel()]).astype(np.int32))
    me.polygons.add(len(q) + len(tris))
    me.polygons.foreach_set("loop_start", np.concatenate([np.arange(len(q)) * 4, q.size + np.arange(len(tris)) * 3]).astype(np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def _camera_only(ob):
    for k in ("diffuse", "glossy", "transmission", "volume_scatter", "shadow"):
        setattr(ob, "visible_" + k, False)


def put(E, name, value, frame=None):
    """Set a Value (and key it at a frame) wherever it is used."""
    socks = [E["values"][name]]
    if name in E.get("geo_values", {}):
        socks.append(E["geo_values"][name])
    for s in socks:
        s.default_value = value
        if frame is not None:
            s.keyframe_insert("default_value", frame=frame)


def ramp_value(E, name, pts):
    for f, v in pts:
        put(E, name, v, f)


def sweep_out(E, region, f0, f1, back=False):
    """The region's lights go out from north to south between two frames (back=True: they come back, south to north)."""
    ramp_value(E, region + "_sweep", [(f0, 1.0 if back else 0.0), (f1, 0.0 if back else 1.0)])


def aurora_keys(E, size=None, bright=None, red=None):
    for name, pts in (("aurora_size", size), ("aurora", bright), ("aurora_red", red)):
        if pts:
            ramp_value(E, name, pts)


def set_sun(E, sun, frame=None):
    d = (sun_vector(*sun) if len(sun) == 2 else Vector(sun)).normalized()
    n = E["controls"].nodes["sun"]
    for i in range(3):
        n.inputs[i].default_value = d[i]
        if frame is not None:
            n.inputs[i].keyframe_insert("default_value", frame=frame)
    if E["sun"]:
        SK.aim_sun(E["sun"], d)
        if frame is not None:
            E["sun"].keyframe_insert("rotation_euler", frame=frame)
    E["sun_dir"] = d


def _linear(idblock):
    ad = idblock.animation_data
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            for fc in bag.fcurves if bag else ():
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"


def build_earth(state="DAY_EAST", center=(0, 0, 0), radius=R0, col=None, world=True, sun=None, clouds=None, aurora=None, stars=None, pictures=True):
    scene = bpy.context.scene
    st = STATES[state]
    col = col or e2f.collection("earth_set")
    E = {"state": state, "col": col, "radius": radius, "center": tuple(center), "values": {}, "sun": None, "aurora": [],
         "pictures": pictures, "cover": st["cover"] if clouds is None else clouds, "has_aurora": ("aurora" in st) if aurora is None else aurora}
    _controls(E)
    land_img, land = _land_mask()
    if not land_img.packed_file:
        land_img.pack()
    E["_land"] = E["_land2"] = land
    root = E["root"] = e2f.empty("earth_root", center, col)
    E["globe"] = _sphere("earth_globe", radius, col, 256, 512)
    E["globe"].data.materials.append(_mat_globe(E, land_img))
    E.pop("_land", None), E.pop("_land2", None)
    E["clouds"] = _sphere("earth_clouds", radius * 1.0022, col, 256, 512)
    E["clouds"].data.materials.append(_mat_clouds(E))
    E["air"] = _sphere("earth_air", radius * AIR_TOP, col, 180, 360)
    E["air"].data.materials.append(_mat_air(E))
    _camera_only(E["air"])
    for o in (E["globe"], E["clouds"], E["air"]):
        o.parent = root
    direction = sun or st["sun"]
    if world:
        SK.space_world(scene, stars=0.55 if stars is None else stars)
        E["sun"] = SK.sunlight(col, (1, 0, 0), 6.2, angle=1.5, name="earth_sun")
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 1
    scene.cycles.transparent_max_bounces = max(scene.cycles.transparent_max_bounces, 40 if E["has_aurora"] else 10)
    set_sun(E, direction)
    if E["has_aurora"]:
        pole = sun_vector(*MAG_POLE)
        mag = e2f.empty("aurora_root", center, col)       # does not spin with the globe: the oval stays with the night
        mag.rotation_euler = pole.to_track_quat("Z", "Y").to_euler()
        anti = mag.rotation_euler.to_matrix().transposed() @ (-E["sun_dir"])
        midnight = math.atan2(anti.y, anti.x)
        for o in (_aurora_curtains(E, col, midnight), _aurora_glow(E, col, midnight)):
            o.parent = mag
            _camera_only(o)
            E["aurora"].append(o)
        fps = scene.render.fps
        ramp_value(E, "aurora_time", [(0, 0.0), (30000, 30000 / fps)])
        _linear(E["controls"])
        _linear(E["geo_values"]["aurora_time"].id_data)
    return E


# ----------------------------------------------------------------------------- stills for the set sheet


def add_views(E, scene):
    f = 0
    rigs = []
    for name, pose in VIEWS[E["state"]]:
        rig = camera(f"cam_{name}", **pose)
        e2f.cut_to(scene, rig, f)
        rigs.append(rig)
        f += 1
    s = E["state"]
    if s == "DAY_EAST":                                   # frames 4, 5: the wash on its way and arrived (wide view)
        e2f.cut_to(scene, rigs[0], 4)
        ramp_value(E, "wash", [(0, 0.0), (3, 0.0), (4, 0.42), (5, 1.0)])
    elif s == "NIGHT_NA":                                 # frames 4, 5: Québec half dark, dark
        ramp_value(E, "quebec_sweep", [(0, 0.0), (3, 0.0), (4, 0.55), (5, 1.0)])
        e2f.cut_to(scene, rigs[2], 4)
    elif s == "POLE":                                     # frame 2: the storm oval
        aurora_keys(E, size=[(0, 25.0), (1, 25.0), (2, 42.0), (3, 42.0)], bright=[(0, 0.7), (1, 0.7), (2, 1.2), (3, 1.2)], red=[(0, 0.35), (1, 0.35), (2, 1.0), (3, 1.0)])
        e2f.cut_to(scene, rigs[0], 2)
        e2f.cut_to(scene, rigs[1], 3)
    elif s == "LIMB":
        ramp_value(E, "swell", [(0, 0.0), (1, 1.0)])
    return rigs


if __name__ == "__main__":
    import time
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "earth.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "DAY_EAST"
    t0 = time.time()
    scene = e2f.reset(frames=6)
    e2f.cycles(scene, samples=48, threshold=0.03)
    E = build_earth(STATE)
    add_views(E, scene)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, "views", [v[0] for v in VIEWS[STATE]], f"{time.time() - t0:.0f}s")
