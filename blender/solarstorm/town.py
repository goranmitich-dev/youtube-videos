"""Solar Superstorm, set TOWN (part 1): the small town under the aurora, the power line, the 1859 miners' camp, the barn.
Sizes in meters, ground at z = 0, north is +Y. No people, no names, no logos.

In a chapter (seq.start() has already made the scene):
    import town
    S = town.build_town("YARDS")
    cam = seq.Cam(scene, "cam_55", lens=24, fstop=11, clip=town.CLIP)          # or seq.shot_cam(scene, shot, town.view_pose("LIT"), clip=town.CLIP)
    cam.cut(shot.a); cam.drift(shot.a, shot.last, town.view_pose("YARDS", "phones"), town.view_pose("YARDS", "tilt"))
    S["key"]("porch", [(f0, 0.0), (f1, 1.0)])

build_town(state="LIT", bloom=True, **start) -> S      one state to a scene; it sets the world, the bounces and a light bloom
    start: windows, porch, street, tv, fire (0..1), level, reach, red, fringe, light, seed, t0 (the aurora's controls of the same
    name, `level` = "aurora", t0 = its clock at frame 0, which picks the shapes in the sky), gain (how bright lit windows are).
    What each state starts with is in START. The same t0 gives the same sky in every state.
S["key"](name, [(frame, value), ...], linear=False) keys a control:
    "windows"  house lights: 0 dark, 1 every window lit; in between the houses light (or go dark) window by window
    "porch"    porch lights (BARN: the lamp over the barn doors)      "street"  the streetlights     "tv" the television (MORNING)
    "fire"     the campfire and the lanterns in the tents (CAMP)       "clock"   seconds, runs the flames (already keyed)
    "aurora", "reach", "red", "fringe", "light", "stars", "time"       the sky: see aurora.py. "time" already runs in real time;
               S["aurora"]["run"](first, last, speed, start) changes that (speed 6-10 = a time lapse). MORNING has no aurora
S also has "col", "lights" (the node group), "aurora" (build_aurora()'s dict, None in MORNING), and by state "houses"
    ([{"at"(u, v, z) -> world, "door", "front", "yaw"}]), "room" {"screen", "window"} (points), "cars" ([{"root", ...}]), "wires" (per pole:
    the ends of the five wires), "phones" (their centers), "phone_mat" (Value "strength": the phones' screens), "fire" {"pot", ...},
    "peaks", "hills", "tractor" (land_parts.tractor()'s dict; its root is S["tractor"]["root"]).

States: GLOW shot 51, YARDS 55, SKY 56 and 137, DARK 108, LIT 129, MORNING 131-132, LINE 70, CAMP 53, BARN 130. VIEWS[state] lists
(name, target, az, dist, height, lens, fstop); view_pose(state, name=None) gives one as a seq pose; camera(...) -> e2f.Rig.
    For the end card use SKY "town" with a calmer sky: build_town("SKY", level=0.6, reach=0.5).
    The sky fills the top of every view (room for words); the YARDS views "phones" and "tilt" are the two ends of the tilt.
Where things are: the road runs north along x = 0 (7 wide), sidewalks at x = +-6.35, houses' fronts at x about +-13.5 (HOUSES: x, y, yaw, w, d,
    floors, color, porch, room, near), poles at x = 5.1 (POLES_Y, 10.4 tall; pole-top transformers at y = 18 and 94, streetlights reach over the
    road at 7.8 up), phones at PHONES (yards at x = -9 and 9), the TV house at (-18.5, 18), its window at S["room"]["window"], hills beyond y = 1300.
    CAMP: fire at the origin, tents round it, pines from y = 9, peaks 900-5100 north. BARN: barn at (-11, 27), tractor at (0.6, 14.5), fence y = 25.
    Keep cameras within about 300 m of the origin: the aurora has no parallax to show.
Stills:  "$B" -b --factory-startup -P blender/solarstorm/town.py -- out/.../LIT.blend --state LIT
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
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib"), HERE):
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import pad_fx as FX  # noqa: E402
import aurora as AU  # noqa: E402
import town_parts as TP  # noqa: E402
from aurora import smooth  # noqa: E402

CLIP = AU.CLIP


# ----------------------------------------------------------------------------- views

def _v(name, cam, heading, pitch, lens, fstop=None, dist=30.0):
    """A view from where the camera stands and which way it looks (heading: degrees from north toward east; pitch up)."""
    h, p = math.radians(heading), math.radians(pitch)
    t = (cam[0] + math.sin(h) * dist, cam[1] + math.cos(h) * dist, cam[2] + math.tan(p) * dist)
    return (name, t, math.degrees(math.atan2(-(cam[1] - t[1]), cam[0] - t[0])), dist, cam[2] - t[2], lens, fstop)


STREET = ((-1.3, -27.0, 1.65), 0.0, 9.5, 24)
VIEWS = {
    "GLOW": [_v("street", *STREET)],
    "YARDS": [_v("phones", (-8.75, -12.2, 1.18), 4, 10, 24, 11, 1.5), _v("tilt", (-8.75, -12.2, 1.18), 4, 38, 24, 11, 1.5)],
    "SKY": [_v("alone", (-150.0, 60.0, 1.7), 4, 38, 20), _v("town", (-1.0, -52.0, 9.0), 0, 18.5, 22)],
    "DARK": [_v("street", *STREET), _v("yard", (-8.7, -12.2, 1.6), 5, 11, 24)],
    "LIT": [_v("street", *STREET), _v("yard", (7.4, -16.0, 1.6), -20, 10, 24)],
    "MORNING": [_v("street", *STREET), _v("tv", (-7.5, 14.85, 1.75), -85, 3.0, 31, 8.0, 6.0), _v("sky", (-1.3, -27.0, 1.65), 0, 19, 24)],
    "LINE": [_v("pole", (2.3, 11.8, 1.9), 26, 43, 38, 4.0, 6.2), _v("wires", (3.7, 13.4, 1.7), 12, 50, 28, 4.0, 5.0)],
    "CAMP": [_v("fire", (0.6, -6.0, 1.10), -4, 2.5, 26, 5.6, 6.0), _v("wide", (2.6, -9.5, 1.8), -10, 5, 24)],
    "BARN": [_v("tractor", (4.5, -2.0, 1.5), -9, 9, 26), _v("low", (8.5, 3.0, 0.9), -32, 9, 24)],
}
STATES = list(VIEWS)
START = {                # windows, porch, street, tv, fire; then the aurora's level, reach, red, and its clock at frame 0
    "GLOW": dict(windows=0.10, porch=0.0, street=0.7, level=1.7, reach=0.14, fringe=0.18, light=7.0, t0=40.0),
    "YARDS": dict(windows=0.45, porch=1.0, street=0.35, level=1.0, reach=1.0, t0=40.0),
    "SKY": dict(windows=0.55, porch=0.6, street=0.6, level=1.0, reach=1.0, t0=40.0),
    "DARK": dict(windows=0.0, porch=0.0, street=0.0, level=1.0, reach=0.85, light=3.2, t0=140.0),
    "LIT": dict(windows=1.0, porch=1.0, street=1.0, level=1.1, reach=1.0, t0=40.0),
    "MORNING": dict(windows=1.0, porch=1.0, street=1.0, tv=1.0, gain=4.5, level=0.0, reach=0.0, t0=0.0),
    "LINE": dict(windows=0.3, porch=0.0, street=1.0, level=0.55, reach=0.6, t0=60.0),
    "CAMP": dict(fire=1.0, level=0.8, reach=1.0, red=0.93, light=4.0, t0=90.0),
    "BARN": dict(porch=1.0, level=1.0, reach=0.6, light=7.0, t0=140.0),
}


def view_pose(state, name=None):
    """A view of VIEWS as a seq pose (for seq.shot_cam() or Cam.key()); the state's first view by default."""
    v = next(v for v in VIEWS[state] if name in (None, v[0]))
    return dict(zip(("target", "az", "dist", "height", "lens", "fstop"), v[1:]))


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = P.camera(name, target, az, dist, height, lens, fstop)
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    return rig


# ----------------------------------------------------------------------------- land

def _ground(col, name="ground", mat=None, size=9000.0):
    return e2f.box(name, (size, size, 1.0), (0, size * 0.3, -0.5), col, mat or TP.mat_lawn(), bevel=0)


def _hills(col, y0=1300.0, y1=5200.0, high=270.0, name="hills", seed=2.0, half=6500.0, color=(0.030, 0.042, 0.020), rough=1.0, n=(220, 60)):
    """Distant hills across the north, as one soft grid."""
    nx, ny = n
    g = P.Geo()
    for j in range(ny):
        for i in range(nx):
            f = j / (ny - 1)
            x, y = -half + 2 * half * i / (nx - 1), y0 + (y1 - y0) * f
            q = Vector((x / 1500.0, y / 1500.0, seed))
            h = 0.55 + 0.75 * mnoise.noise(q) + 0.28 * rough * mnoise.noise(q * 3.1) + 0.09 * rough * mnoise.noise(q * 9.0)
            g.v.append((x, y, -6 + high * max(0.0, h) * min(1.0, f * 2.2) * (0.5 + 0.5 * f)))
    g.f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    g.m = [0] * len(g.f)
    mat, nd, bsdf = e2f.material(name + "_mat", Roughness=1.0)
    co = e2f.object_coords(nd)
    nn = nd.noise(0.012, 7.0, 0.7, co)
    nd.set(bsdf, "Base Color", nd.mix(nn, e2f.rgba(color[0] * 0.4, color[1] * 0.4, color[2] * 0.4), e2f.rgba(color[0] * 1.7, color[1] * 1.6, color[2] * 1.5)))
    return g.finish(name, col, [mat], smooth=True, recalc=False, angle=180)


def _trees(col):
    bark = TP.mat_wood("bark", (0.060, 0.046, 0.034), rough=0.95)
    leaf = TP.mat_leaf("leaf", (0.018, 0.042, 0.009), (0.060, 0.092, 0.022))
    needle = TP.mat_leaf("needle", (0.008, 0.022, 0.009), (0.026, 0.046, 0.018))
    src = {"leaf": [TP.leaf_tree(col, f"maple_{k}", 11 + k, bark, leaf, 8.0 + k) for k in range(3)],
           "pine": [TP.pine(col, f"spruce_{k}", 21 + k, bark, needle, 11.0 + 2 * k) for k in range(2)]}
    for k, o in enumerate(src["leaf"] + src["pine"]):                                # the originals stand out of sight, far behind
        o.location = (-400 + 20 * k, -900, 0)
    return src


def _plant(col, src, spots, seed=5):
    rng = random.Random(seed)
    for kind, x, y, s in spots:
        TP.copy_tree(col, rng.choice(src[kind]), (x, y, (-1.9 if kind == "leaf" else -0.6) * s if abs(y) > 150 else 0), s, rng.uniform(0, 6.28))


# ----------------------------------------------------------------------------- the town

# (x, y, yaw, w, d, floors, color, porch, room, near)
HOUSES = [(-18.0, -4.0, 90, 8.6, 9.0, 2, (0.44, 0.44, 0.41), "full", False, True),
          (-18.5, 18.0, 90, 9.4, 9.5, 2, (0.20, 0.255, 0.285), "half", True, True),
          (-17.8, 40.0, 90, 8.2, 9.0, 1, (0.42, 0.34, 0.19), "full", False, True),
          (-18.8, 63.0, 90, 8.8, 9.0, 2, (0.36, 0.38, 0.33), "full", False, False),
          (-18.0, 92.0, 90, 8.4, 9.0, 1, (0.40, 0.40, 0.38), "half", False, False),
          (18.4, 3.0, -90, 9.0, 9.0, 1, (0.26, 0.32, 0.23), "full", False, True),
          (18.0, 28.0, -90, 8.6, 9.4, 2, (0.40, 0.385, 0.34), "half", False, True),
          (18.8, 52.0, -90, 8.4, 9.0, 2, (0.24, 0.085, 0.060), "full", False, True),
          (18.2, 79.0, -90, 8.8, 9.0, 1, (0.38, 0.40, 0.42), "full", False, False),
          (19.0, 108.0, -90, 8.6, 9.0, 2, (0.42, 0.41, 0.36), "half", False, False)]
POLES_Y = [-58, -20, 18, 56, 94, 132, 170, 210, 250, 290, 330]
POLE_X = 5.1
PHONES = [(-8.55, -10.75, 86, 1.30, 34), (-9.55, -9.9, 97, 1.12, 42), (-8.05, -8.7, 84, 1.22, 36), (-9.0, -6.6, 92, 1.30, 32), (-8.1, -3.9, 88, 1.18, 40), (-9.2, 8.0, 90, 1.15, 40), (-8.3, 13.2, 95, 1.30, 36),
          (8.6, -3.5, 100, 1.20, 40), (9.7, 4.6, 92, 1.35, 33), (8.4, 15.6, 86, 1.10, 45), (-9.0, 32.0, 90, 1.25, 38), (9.3, 34.0, 95, 1.25, 38)]


def _town(S, scene, col, o):
    M = {}
    lawn = TP.mat_lawn()
    _ground(col, mat=lawn)
    S["hills"] = _hills(col)
    road = TP.mat_road()
    e2f.box("road", (7.0, 700.0, 0.04), (0, 230.0, 0.0), col, road, bevel=0)
    walk = P.mat_pad_concrete("walk", joint=1.5, tone=0.17)
    gravel, nd, bsdf = e2f.material("gravel", Roughness=0.95)
    co = e2f.object_coords(nd)
    n = nd.noise(28.0, 4.0, 0.7, co)
    nd.set(bsdf, "Base Color", nd.mix(n, e2f.rgba(0.055, 0.050, 0.044), e2f.rgba(0.22, 0.205, 0.185)))
    nd.set(bsdf, "Normal", nd.bump(n, strength=0.8, distance=0.02))
    g = P.Geo()
    for sg in (-1, 1):
        g.box((sg * 6.35, 45.0, 0.03), (1.3, 190.0, 0.09), 0)
    town = TP.Town(col)
    hs = []
    for k, (x, y, yaw, w, d, fl, c, porch, room, near) in enumerate(HOUSES):
        h = town.house(x, y, yaw, w, d, fl, c, porch=porch, room=room, near=near, pitch=0.72 if fl == 2 else 0.60)
        hs.append(h)
        sg = 1 if x > 0 else -1
        a, b = h["at"](h["door"], h["front"] - 0.7, 0), sg * 7.0
        g.box(((a[0] + b) / 2, a[1], 0.03), (abs(a[0] - b), 1.25, 0.07), 0)
        yd = y + (w / 2 + 2.3)                                                       # the driveway on the north side of each house
        g.box((sg * 13.2, yd, 0.012), (18.0, 3.1, 0.05), 1)
    g.finish("walks", col, [walk, gravel], recalc=False)
    town.finish()
    S["houses"], S["room"] = hs, hs[1]["room"]
    src = _trees(col)
    rng = random.Random(9)
    spots = [("leaf", -9.6, 28.5, 0.95), ("leaf", 9.4, 16.2, 0.85), ("leaf", -27.5, 7.0, 1.15), ("leaf", -28.0, 30.0, 1.2), ("leaf", 27.0, 15.0, 1.15), ("pine", -26.0, -14.0, 1.0), ("pine", 27.5, 40.0, 1.05),
             ("leaf", 9.8, 42.0, 0.9), ("leaf", -9.8, 51.5, 0.9), ("pine", -25.5, 52.0, 0.9), ("leaf", 26.0, 64.0, 1.1), ("leaf", -26.0, 77.0, 1.1), ("leaf", 28.0, -8.0, 1.1), ("leaf", 9.6, 92.0, 0.9),
             ("pine", 12.5, 120.0, 0.9), ("leaf", -11.0, 108.0, 1.0)]
    for k in range(190):                                                              # a belt of trees where the fields begin
        x = rng.uniform(14, 520) * rng.choice((-1, 1))
        spots.append((rng.choice(("leaf", "leaf", "pine")), x, rng.gauss(235, 14) + 26 * math.sin(x / 90.0), rng.uniform(0.75, 1.3)))
    if S["state"] == "LINE":                                                         # nothing between the camera and the pole
        spots = [q for q in spots if q[2] != 16.2]
    _plant(col, src, spots)
    # fences: white pickets along two yards, a board fence between two
    white = e2f.mat_plain("picket", (0.50, 0.50, 0.47), rough=0.65)
    boards = TP.mat_wood("fence_boards", (0.13, 0.105, 0.080))
    g = P.Geo()
    for x, y0, y1 in ((-7.35, -15.5, -4.9), (-7.35, -2.6, 1.0), (7.35, 23.0, 33.0), (7.35, 35.5, 44.0)):
        TP.pickets(g, (x, y0, 0.0), (x, y1, 0.0))
    for y in (6.3, 29.0):
        for k in range(48):
            g.box((-14.6 - k * 0.20, y - 1.9, 0.88 + 0.02 * (k % 3 == 0)), (0.185, 0.022, 1.74), 1)
        for z in (0.35, 1.4):
            g.box((-19.3, y - 1.86, z), (9.6, 0.05, 0.09), 1)
    dark = e2f.mat_plain("mailbox", (0.045, 0.050, 0.055), rough=0.4, metallic=0.4)
    for x, y in ((-5.0, 5.2), (4.2, 11.2), (-5.0, 27.0), (4.2, 37.0), (-5.0, 48.5)):
        g.box((x, y, 0.55), (0.09, 0.09, 1.1), 1)
        g.box((x, y, 1.16), (0.46, 0.17, 0.15), 2)
        g.tube((x - 0.23, y, 1.235), (x + 0.23, y, 1.235), 0.085, 2, 16)
    g.finish("fences", col, [white, boards, dark], recalc=False)
    # shrubs under the front windows
    leaf = bpy.data.materials["leaf"]
    cd = TP.Cards()
    for x, y in [(-10.9, -0.3), (-10.9, -7.6), (-12.8, 14.2), (-12.8, 16.4), (-12.8, 18.0), (10.9, -0.9), (10.9, 7.0), (12.9, 25.5), (12.9, 30.8), (-10.9, 37.0), (-10.9, 43.4)]:
        r = rng.uniform(0.40, 0.55)
        for _ in range(1500):
            v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * r * rng.uniform(0.72, 1.06)
            p = Vector((x, y, r * 0.75)) + Vector((v.x, v.y * 1.25, v.z * 0.95))
            if p.z < 0.02:
                continue
            u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            w = u.cross(v).normalized()
            s = rng.uniform(0.025, 0.05)
            cd.quad(p - u * s, p - w * s * 0.6, p + u * s, p + w * s * 0.6, rng.random())
    cd.finish("shrubs", col, [leaf])
    # the power line up the east side of the road
    drops = [(2, (13.9, 4.6, 3.9)), (3, (13.4, 26.0, 6.0)), (3, (14.0, 54.0, 6.2)), (1, (13.9, -1.0, 3.9))]
    S["wires"] = TP.pole_line(col, [POLE_X] * len(POLES_Y), POLES_Y, drops=drops, transformer=(2, 4), lamps=(1, 3, 4, 5) if S["state"] == "LINE" else (1, 2, 3, 4, 5))
    cars = [("car_a", (0.045, 0.075, 0.115), (-14.0, 2.8, 0.03), 180, 0), ("car_b", (0.36, 0.37, 0.38), (13.4, 9.7, 0.03), 0, 1), ("car_c", (0.20, 0.030, 0.022), (-13.6, 25.1, 0.03), 0, 2),
            ("car_d", (0.42, 0.42, 0.40), (13.2, 34.7, 0.03), 180, 0), ("car_e", (0.050, 0.055, 0.050), (-13.4, 46.4, 0.03), 0, 1)]
    S["cars"] = [TP.car(col, nm, c, p, math.radians(a), k) for nm, c, p, a, k in cars]
    # real grass near the cameras
    gs = []
    for sg in (-1, 1):
        for x in np.arange(7.9, 13.0, 1.55):
            for y in np.arange(-24, 34 if sg < 0 else 26, 1.55):
                gs.append((sg * x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), 0.0, rng.uniform(0.7, 1.25)))
        for y in np.arange(-26, 44, 1.6):
            gs.append((sg * 4.55, y, 0.0, rng.uniform(0.8, 1.6)))
    paved = [(h["at"](h["door"], 0, 0)[1], 1.35, h["obj"].name) for h in hs]
    keep = []
    for x, y, z, s in gs:
        side = [h for h, H in zip(hs, HOUSES) if (H[0] > 0) == (x > 0)]
        if abs(x) > 7 and any(abs(y - h["at"](h["door"], 0, 0)[1]) < 1.55 for h in side):
            continue
        if any((H[0] > 0) == (x > 0) and abs(y - (H[1] + H[3] / 2 + 2.3)) < 2.4 for H in HOUSES):
            continue
        keep.append((x, y, z, s))
    TP.grass(col, keep)


def _phones(S, col):
    black = e2f.mat_plain("phone_black", (0.012, 0.012, 0.013), rough=0.35)
    metal = e2f.mat_plain("tripod_metal", (0.35, 0.35, 0.36), rough=0.3, metallic=0.9)
    g, scr = P.Geo(), TP.Cards()
    at = [TP.phone_tripod(g, scr, x, y, yaw, h, tilt, seed=k) for k, (x, y, yaw, h, tilt) in enumerate(PHONES)]
    g.finish("phones", col, [black, metal], smooth=True)
    pic = AU.picture_mat("phone_picture", 0.85)
    scr.finish("phone_screens", col, [pic], shadow=False)
    S["phones"], S["phone_mat"] = at, pic


def _fill(col, energy, color):
    """A soft night fill from behind the camera, for the sides the sky in the north cannot reach."""
    for x in (0.75, -0.75):
        sun = bpy.data.lights.new("night_fill", "SUN")
        sun.energy, sun.angle, sun.color = energy, 1.2, color
        ob = e2f.link(bpy.data.objects.new("night_fill", sun), col)
        ob.rotation_euler = Vector((x, 0.8, -0.7)).to_track_quat("-Z", "Y").to_euler()


def _glow(S, scene, col, o):
    _town(S, scene, col, o)
    _fill(col, 0.24, (0.42, 0.72, 0.66))


def _yards(S, scene, col, o):
    _town(S, scene, col, o)
    _phones(S, col)


def _line(S, scene, col, o):
    _town(S, scene, col, o)
    # the street's light thrown back up from the road and the lawns: it shapes the pole and the tank from below
    TP.lamp(col, "road_bounce", "AREA", (1.5, 12.5, 0.6), 1300.0, (1.0, 0.76, 0.50), "street", aim=(5.0, 17.6, 8.0), size=(5.0, 5.0))
    TP.lamp(col, "road_rim", "AREA", (10.5, 25.0, 3.0), 900.0, (0.62, 0.95, 0.80), "street", aim=(5.0, 17.6, 8.0), size=(3.0, 3.0))


def _morning(S, scene, col, o):
    _town(S, scene, col, o)
    w = P.sky(scene, 5.0, 118, 0.160, clouds=0.8, cover=0.40, cloud_lit=(5.2, 4.2, 3.4), cloud_dark=(2.9, 2.9, 3.2), cloud_scale=0.8)
    nd = e2f.Nodes(w.node_tree)                                                       # thin high haze: paler and calmer than a clear sky
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    old = bg.inputs["Color"].links[0].from_socket
    up = nd.math("MAXIMUM", P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["Generated"])["Z"], 0.0)
    nd.set(bg, "Color", nd.mix(0.50, old, nd.mix(smooth(nd, up, 0.0, 0.6), e2f.rgba(5.0, 4.1, 3.4), e2f.rgba(2.5, 2.9, 3.5))))
    bpy.data.materials["window"].node_tree.nodes["gain"].outputs[0].default_value = o.get("gain", 1.35)
    TP.add_haze(list(bpy.data.materials), (0.62, 0.58, 0.53), 0.00055, skip=("tv_picture",))


def _camp(S, scene, col, o):
    _fill(col, 0.22, (1.0, 0.42, 0.26))
    rng = random.Random(4)
    # trampled ground: a gently rolling clearing
    dirt, nd, bsdf = e2f.material("camp_dirt", Roughness=0.96)
    co = e2f.object_coords(nd)
    big, mid, fine = nd.noise(0.35, 6.0, 0.65, co), nd.noise(5.0, 6.0, 0.7, co), nd.noise(45.0, 4.0, 0.7, co)
    c = nd.mix(big, e2f.rgba(0.060, 0.046, 0.032), e2f.rgba(0.125, 0.098, 0.066))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, mid, 0.50, 0.66), 0.65), c, e2f.rgba(0.030, 0.034, 0.015))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.58, 0.72), 0.5), c, e2f.rgba(0.20, 0.17, 0.13))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", nd.math("MULTIPLY", mid, 1.4), nd.math("MULTIPLY", fine, 0.5)), strength=0.8, distance=0.05))
    hz = lambda x, y: 0.16 * mnoise.noise(Vector((x / 5.0, y / 5.0, 4.4))) * min(1.0, max(0.0, math.hypot(x, y) - 1.2) / 3.0) + max(0.0, y - 16.0) * 0.035
    n = 130
    g = P.Geo()
    ax = lambda i: ((i / (n - 1)) * 2 - 1)
    pts = [(math.copysign(abs(ax(i)) ** 2.2, ax(i)) * 240.0, math.copysign(abs(ax(j)) ** 2.2, ax(j)) * 240.0) for j in range(n) for i in range(n)]
    g.v = [(x, y, hz(x, y)) for x, y in pts]
    g.f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    g.m = [0] * len(g.f)
    g.finish("camp_ground", col, [dirt], smooth=True, recalc=False, angle=180)
    # the peaks
    S["peaks"] = _peaks(col)
    M = [TP.mat_canvas(), TP.mat_wood("tent_pole", (0.12, 0.085, 0.055)), e2f.mat_plain("rope", (0.17, 0.14, 0.095), rough=0.95)]
    tents = [(-3.1, 2.2, 40, 9.0), (3.0, 2.9, -38, 0.0), (-0.9, 7.6, 6, 6.0), (6.8, 8.4, -28, 0.0), (-7.6, 7.0, 34, 0.0), (3.2, 13.5, -8, 5.0)]
    for k, (x, y, yaw, glow) in enumerate(tents):
        TP.tent(col, f"tent_{k}", (x, y, hz(x, y) - 0.03), yaw, w=rng.uniform(2.3, 2.7), d=rng.uniform(2.8, 3.4), h=rng.uniform(1.8, 2.05), glow=glow, mats=M, open_=rng.uniform(0.25, 0.5))
    cam = VIEWS["CAMP"][0]
    face = (cam[1][0] + cam[3] * math.cos(math.radians(cam[2])), cam[1][1] - cam[3] * math.sin(math.radians(cam[2])))
    S["fire"] = TP.campfire(col, (0.0, 0.0, 0.0), face)
    # logs to sit on, a crate, pans, tools
    wood, iron = TP.mat_wood("camp_log", (0.085, 0.060, 0.042), axis="X"), e2f.mat_plain("camp_iron", (0.055, 0.052, 0.050), rough=0.45, metallic=0.8)
    tin = e2f.mat_plain("camp_tin", (0.36, 0.35, 0.33), rough=0.38, metallic=0.9)
    g = P.Geo()
    for (x0, y0), (x1, y1), r in (((-1.95, -0.5), (-1.35, 1.35), 0.17), ((1.55, 1.30), (2.05, -0.55), 0.16), ((-0.95, 1.95), (0.95, 2.05), 0.18)):
        g.tube((x0, y0, r * 0.85), (x1, y1, r * 0.9), r, 0, 18, r2=r * 0.86)
    for x, y, z in ((1.95, -0.95, 0.0), (-2.05, -0.95, 0.0), (0.45, 2.0, 0.36)):    # tin cups
        g.tube((x, y, z), (x, y, z + 0.085), 0.042, 2, 20, r2=0.046, caps=False)
        g.tube((x, y, z + 0.001), (x, y, z + 0.006), 0.041, 2, 20)
        g.pipe([(x + 0.044, y, z + 0.07), (x + 0.075, y, z + 0.06), (x + 0.044, y, z + 0.02)], 0.004, 2, 6)
    for k in range(6):                                                              # firewood
        g.tube((-1.05 + 0.10 * (k % 3), -1.05, 0.05 + 0.09 * (k // 3)), (-1.10 + 0.10 * (k % 3), -0.45, 0.05 + 0.09 * (k // 3)), 0.045, 0, 8)
    for k in range(5):                                                              # a crate
        g.box((4.35, 1.35, 0.06 + k * 0.095), (0.72, 0.44, 0.082), 0, 0.4)
    g.box((4.35, 1.35, 0.47), (0.74, 0.46, 0.02), 0, 0.4)
    g.tube((4.30, 1.35, 0.485), (4.30, 1.35, 0.53), 0.15, 1, 28, r2=0.20)           # a gold pan
    g.tube((3.72, 1.62, 0.0), (3.98, 1.78, 1.18), 0.017, 0, 10)                     # pick and shovel against the crate and the tent
    g.beam((3.80, 1.98, 1.14), (4.16, 1.62, 1.14), 0.035, 1, h=0.05)
    g.tube((-2.35, 0.75, 0.32), (-2.70, 1.35, 1.30), 0.016, 0, 10)
    g.box((-2.28, 0.63, 0.16), (0.20, 0.03, 0.30), 1, 0.5)
    g.finish("camp_things", col, [wood, iron, tin], smooth=True)
    stone = bpy.data.materials["fire_stone"]
    g = P.Geo()
    for k in range(150):
        r = rng.uniform(0.03, 0.12) if k > 26 else rng.uniform(0.25, 0.8)
        t, d = rng.uniform(0, 6.28), rng.uniform(2.6, 9.0) if k > 26 else rng.uniform(9, 26)
        x, y = d * math.cos(t), d * math.sin(t) + 3
        if k <= 26 and y < 6:
            continue
        s0 = len(g.v)
        c0 = Vector((x, y, hz(x, y) + r * 0.2))
        g.ball(c0, r, 0, 10)
        for q in range(s0, len(g.v)):
            p = Vector(g.v[q])
            e = (p - c0) * (1 + 0.7 * mnoise.noise(p * (1.6 / r) * 0.5))
            g.v[q] = tuple(c0 + Vector((e.x, e.y, e.z * 0.7)))
    g.finish("camp_rocks", col, [stone], smooth=True, angle=50)
    bark, needle = TP.mat_wood("bark", (0.060, 0.042, 0.030), rough=0.95), TP.mat_leaf("needle", (0.006, 0.018, 0.008), (0.022, 0.040, 0.016))
    src = [TP.pine(col, f"spruce_{k}", 31 + k, bark, needle, 13.0 + 3.0 * k, whorls=40, width=0.15) for k in range(3)]
    for k, q in enumerate(src):
        q.location = (-300 + 30 * k, -900, 0)
    spots = [(-8.5, 12.0, 0.95), (-11.5, 9.0, 1.1), (-13.5, 14.0, 1.2), (9.8, 13.0, 1.0), (12.0, 10.0, 1.15), (14.5, 16.0, 1.25), (-6.4, 17.0, 0.8), (7.6, 19.0, 0.9), (-10.8, 4.5, 0.9), (11.8, 4.5, 1.0)]
    for k in range(230):
        x, y = rng.uniform(-120, 120), rng.uniform(22, 170)
        if abs(x + 2) < 5 + y * 0.24 and rng.random() < 0.93:
            continue
        spots.append((x, y, rng.uniform(0.55, 1.15)))
    for x, y, s in spots:
        TP.copy_tree(col, rng.choice(src), (x, y, hz(x, y)), s, rng.uniform(0, 6.28))


def _peaks(col):
    nx, ny = 420, 130
    g = P.Geo()
    for j in range(ny):
        for i in range(nx):
            f = j / (ny - 1)
            x, y = -5200 + 10400 * i / (nx - 1), 900 + 4200 * f
            q = Vector((x / 1700.0, y / 1700.0, 7.7))
            h, a, k = 0.0, 1.0, 1.0
            for _ in range(6):                                                      # ridged noise: sharp crests
                r = 1.0 - abs(mnoise.noise(q * k))
                h += a * r * r * (1.0 if k == 1.0 else min(1.0, h))
                a, k = a * 0.43, k * 2.07
            g.v.append((x, y, -40 + 1080 * max(0.0, h - 0.62) * min(1.0, f * 1.9) * (0.75 + 0.35 * mnoise.noise(Vector((x / 2600.0, 1.0, 3.0))))))
    g.f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    g.m = [0] * len(g.f)
    mat, nd, bsdf = e2f.material("peak_rock", Roughness=0.95)
    geo = nd.new("ShaderNodeNewGeometry")
    co = e2f.object_coords(nd)
    z, nz = P._sep(nd, co)["Z"], P._sep(nd, geo.outputs["Normal"])["Z"]
    nn = nd.noise(0.010, 8.0, 0.65, co)
    snow = nd.math("MULTIPLY", smooth(nd, nd.math("ADD", z, nd.math("MULTIPLY", nn, 420.0)), 560.0, 700.0), smooth(nd, nd.math("ADD", nz, nd.math("MULTIPLY", nn, 0.3)), 0.80, 0.95))
    c = nd.mix(nn, e2f.rgba(0.030, 0.028, 0.030), e2f.rgba(0.085, 0.080, 0.080))
    c = nd.mix(smooth(nd, z, 330.0, 200.0), c, e2f.rgba(0.010, 0.016, 0.010))
    nd.set(bsdf, "Base Color", nd.mix(snow, c, e2f.rgba(0.62, 0.64, 0.68)))
    nd.set(bsdf, "Normal", nd.bump(nn, strength=0.6, distance=40.0))
    return g.finish("peaks", col, [mat], smooth=True, recalc=False, angle=55)


def _barn(S, scene, col, o):
    _ground(col, mat=TP.mat_lawn("field", near=(0.034, 0.050, 0.016), dry=(0.090, 0.078, 0.036)))
    S["hills"] = _hills(col, seed=5.0, high=230.0)
    rng = random.Random(6)
    # the barn: board walls, gambrel roof, big sliding doors
    red, nd, bsdf = e2f.material("barn_red", Roughness=0.85)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    bd = nd.math("DIVIDE", nd.math("ADD", s["X"], s["Y"]), 0.24)
    fr = nd.math("FRACT", bd)
    per = TP.noise3(nd, AU.vec(nd, nd.math("MULTIPLY", nd.math("FLOOR", bd), 5.71), 0.0, 0.0), 1.0, 0.0)
    wear = nd.noise(1.4, 6.0, 0.7, P._map(nd, co, (3, 3, 0.35)))
    c = nd.mix(per, e2f.rgba(0.135, 0.026, 0.018), e2f.rgba(0.215, 0.044, 0.030))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, wear, 0.50, 0.75), 0.6), c, e2f.rgba(0.17, 0.13, 0.11))
    nd.set(bsdf, "Base Color", nd.mix(smooth(nd, fr, 0.09, 0.0), c, e2f.gray(0.006)))
    nd.set(bsdf, "Normal", nd.bump(smooth(nd, fr, 0.0, 0.10), strength=0.5, distance=0.015))
    tin, nd, bsdf = e2f.material("barn_roof", Metallic=0.5, Roughness=0.45)
    co = e2f.object_coords(nd)
    rs = nd.noise(0.8, 6.0, 0.65, co)
    nd.set(bsdf, "Base Color", nd.mix(smooth(nd, rs, 0.50, 0.70), e2f.gray(0.17), e2f.rgba(0.12, 0.060, 0.032)))
    nd.set(bsdf, "Normal", nd.bump(smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("DIVIDE", P._sep(nd, co)["Y"], 0.6)), 0.5)), 0.06, 0.0), strength=0.6, distance=0.03))
    white = e2f.mat_plain("barn_white", (0.42, 0.41, 0.38), rough=0.75)
    stone = e2f.mat_plain("barn_stone", (0.12, 0.115, 0.105), rough=0.95)
    globe = TP.mat_lamp("barn_lamp", (1.0, 0.72, 0.40), 14.0, "porch")
    bx, by, w, d, h = -11.0, 27.0, 11.0, 17.0, 4.4
    g = P.Geo()
    prof = [(-w / 2, 0.4), (-w / 2, h), (-w * 0.34, h + 3.0), (0, h + 4.6), (w * 0.34, h + 3.0), (w / 2, h), (w / 2, 0.4)]
    for y in (by - d / 2, by + d / 2):
        g.add([(bx + u, y, z) for u, z in prof], [tuple(range(7))], 0)
    for sg in (-1, 1):
        g.quad((bx + sg * w / 2, by - d / 2, 0.4), (bx + sg * w / 2, by + d / 2, 0.4), (bx + sg * w / 2, by + d / 2, h), (bx + sg * w / 2, by - d / 2, h), 0)
    g.box((bx, by, 0.15), (w + 0.1, d + 0.1, 0.55), 3)
    rp = [(-w / 2 - 0.45, h - 0.55), (-w * 0.34, h + 3.08), (0, h + 4.72), (w * 0.34, h + 3.08), (w / 2 + 0.45, h - 0.55)]
    for (u0, z0), (u1, z1) in zip(rp, rp[1:]):
        lo = [(bx + u0, by - d / 2 - 0.5, z0), (bx + u1, by - d / 2 - 0.5, z1), (bx + u1, by + d / 2 + 0.5, z1), (bx + u0, by + d / 2 + 0.5, z0)]
        g.add(lo + [(a, b, z + 0.10) for a, b, z in lo], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (0, 3, 7, 4), (1, 2, 6, 5)], 1)
        g.beam((bx + u0, by - d / 2 - 0.51, z0 + 0.02), (bx + u1, by - d / 2 - 0.51, z1 + 0.02), 0.04, 2, h=0.24)
    yf = by - d / 2
    for sg in (-1, 1):
        g.box((bx + sg * w / 2, yf, h / 2 + 0.2), (0.2, 0.2, h - 0.4), 2)
        cx = bx + sg * 1.28                                                         # the two door leaves with white cross-braces
        g.box((cx, yf - 0.06, 1.95), (2.46, 0.07, 3.3), 0)
        for z in (0.36, 1.95, 3.54):
            g.box((cx, yf - 0.11, z), (2.46, 0.05, 0.17), 2)
        for q in (-1.15, 1.15):
            g.box((cx + q, yf - 0.11, 1.95), (0.17, 0.05, 3.3), 2)
        g.beam((cx - 1.1, yf - 0.105, 0.42), (cx + 1.1, yf - 0.105, 1.9), 0.04, 2, h=0.15)
        g.beam((cx - 1.1, yf - 0.105, 3.5), (cx + 1.1, yf - 0.105, 2.0), 0.04, 2, h=0.15)
    g.box((bx, yf - 0.10, 3.75), (5.6, 0.10, 0.12), 2)
    g.box((bx, yf - 0.05, h + 1.75), (1.7, 0.08, 1.8), 0)
    for q in (-0.9, 0.9):
        g.box((bx + q, yf - 0.08, h + 1.75), (0.15, 0.07, 1.95), 2)
    for z in (h + 0.80, h + 2.70):
        g.box((bx, yf - 0.08, z), (1.95, 0.07, 0.15), 2)
    g.pipe([(bx + 0.0, yf, h - 0.02), (bx, yf - 0.40, h + 0.20), (bx, yf - 0.62, h + 0.02)], 0.022, 3, 8)
    g.tube((bx, yf - 0.62, h - 0.10), (bx, yf - 0.62, h + 0.02), 0.20, 3, 24, r2=0.05)
    g.ball((bx, yf - 0.62, h - 0.12), 0.075, 4, 14)
    g.finish("barn", col, [red, tin, white, stone, globe], recalc=False)
    TP.lamp(col, "barn_light", "SPOT", (bx, yf - 0.62, h - 0.16), 2600.0, (1.0, 0.72, 0.40), "porch", aim=(bx + 0.5, yf - 2.4, 0), radius=0.08, angle=140)
    # a silo
    conc = P.mat_steel("silo", (0.26, 0.26, 0.25), rough=0.8, metallic=0.0, rust=0.35)
    g = P.Geo()
    sx, sy = bx - 9.0, by + 5.0
    g.tube((sx, sy, 0), (sx, sy, 12.5), 2.3, 0, 48)
    for k in range(15):
        g.tube((sx, sy, 0.6 + k * 0.82), (sx, sy, 0.66 + k * 0.82), 2.325, 1, 48)
    for k in range(6):
        a0, a1 = math.pi / 2 * k / 6, math.pi / 2 * (k + 1) / 6
        g.tube((sx, sy, 12.5 + 2.2 * math.sin(a0)), (sx, sy, 12.5 + 2.2 * math.sin(a1)), 2.36 * math.cos(a0), 1, 48, r2=max(0.02, 2.36 * math.cos(a1)), caps=False)
    g.finish("silo", col, [conc, tin], smooth=True, recalc=False)
    # the tractor (blender/solarstorm/land_parts.py), else a plain one of our own
    loc, yaw = (0.6, 14.5, 0.0), math.radians(-128)
    try:
        import land_parts
        S["tractor"] = land_parts.tractor(col, at=loc, yaw=yaw, planter=False)
    except Exception as err:
        print("land_parts.tractor() did not build, using the plain one:", err)
        S["tractor"] = _plain_tractor(col, loc, yaw)
    # a post-and-rail fence, trees, grass
    wood = TP.mat_wood("rail_fence", (0.13, 0.105, 0.085))
    g = P.Geo()
    for k in range(26):
        x = -3.5 + k * 2.6
        g.box((x, 25.0, 0.6), (0.13, 0.13, 1.35), 0)
        for z in (0.45, 1.02):
            g.beam((x, 24.91, z + rng.uniform(-0.03, 0.03)), (x + 2.6, 24.91, z + rng.uniform(-0.03, 0.03)), 0.045, 0, h=0.13)
    g.finish("rail_fence", col, [wood], recalc=False)
    src = _trees(col)
    spots = [("leaf", -24.0, 22.0, 1.1), ("leaf", 1.5, 41.0, 1.2), ("pine", -28.0, 33.0, 1.1)]
    for k in range(150):
        spots.append((rng.choice(("leaf", "leaf", "pine")), rng.uniform(-420, 420), rng.gauss(250, 14), rng.uniform(0.7, 1.15)))
    _plant(col, src, spots)
    gs = [(x + rng.uniform(-0.4, 0.4), y + rng.uniform(-0.4, 0.4), 0.0, rng.uniform(1.0, 2.6)) for x in np.arange(-12, 20, 1.5) for y in np.arange(-0.5, 25, 1.5)]
    TP.grass(col, gs, height=0.11)


def _plain_tractor(col, loc, yaw):
    paint = P.mat_steel("tractor_paint", (0.07, 0.15, 0.05), rough=0.4, metallic=0.1, rust=0.3)
    dark, glass = e2f.mat_plain("tractor_dark", (0.014, 0.014, 0.015), rough=0.7), e2f.mat_plain("tractor_glass", (0.012, 0.015, 0.018), rough=0.08)
    rim = e2f.mat_plain("tractor_rim", (0.42, 0.34, 0.10), rough=0.5)
    root = e2f.empty("tractor", loc, col)
    root.rotation_euler = (0, 0, yaw)
    g = P.Geo()
    g.box((1.5, 0, 1.35), (2.3, 0.85, 0.85), 0)
    g.box((2.68, 0, 1.3), (0.08, 0.75, 0.7), 1)
    g.box((-0.45, 0, 1.0), (1.8, 0.9, 0.6), 1)
    g.box((-0.45, 0, 2.05), (1.35, 1.25, 1.35), 2)
    g.box((-0.45, 0, 2.80), (1.6, 1.5, 0.12), 0)
    for x, r, w, yy in ((-0.85, 0.88, 0.48, 0.95), (2.0, 0.55, 0.32, 0.80)):
        for sg in (-1, 1):
            g.tube((x, sg * yy - w / 2, r), (x, sg * yy + w / 2, r), r, 1, 40)
            g.tube((x, sg * yy - w / 2 - 0.02, r), (x, sg * yy + w / 2 + 0.02, r), r * 0.55, 3, 32)
    g.finish("tractor_body", col, [paint, dark, glass, rim], parent=root)
    return {"root": root}


# ----------------------------------------------------------------------------- build

BUILD = {"GLOW": _glow, "YARDS": _yards, "SKY": _glow, "DARK": _glow, "LIT": _glow, "MORNING": _morning, "LINE": _line, "CAMP": _camp, "BARN": _barn}


def build_town(state="LIT", bloom=True, **start):
    """See the module docstring. Any of START's values can be given as a keyword (windows=, porch=, street=, tv=, fire=, level=, reach=, red=, t0=)."""
    scene = bpy.context.scene
    o = dict(START[state])
    unknown = set(start) - set(TP.CONTROLS) - {"level", "reach", "red", "fringe", "light", "gain", "t0", "seed"}
    if unknown:
        raise SystemExit(f"build_town: unknown option {sorted(unknown)}")
    o.update(start)
    col = e2f.collection("town_set")
    g = TP.lights(**{k: o.get(k, 0.0) for k in TP.CONTROLS})
    S = {"state": state, "col": col, "lights": g}
    BUILD[state](S, scene, col, o)
    if state != "MORNING":
        S["aurora"] = AU.build_aurora(col, scene, level=o["level"], reach=o["reach"], red=o.get("red", 0.0), start=o["t0"], seed=o.get("seed", 0),
                                       fringe=o.get("fringe", 1.0), light=o.get("light", 1.0))
    else:
        S["aurora"] = None
    end = max(1, scene.frame_end)

    def key(name, pts, linear=False):
        import seq
        if name in TP.CONTROLS:
            s = g.nodes[name].outputs[0]
            for f, v in pts:
                s.default_value = v
                s.keyframe_insert("default_value", frame=f)
            if linear or name == "clock":
                seq.set_linear(g, {f for f, _ in pts}, f'nodes["{name}"]')
        elif S["aurora"]:
            S["aurora"]["key"](name, pts, linear)
        else:
            raise KeyError(f"{state} has no control {name!r}")

    S["key"] = key
    if state == "CAMP":
        key("clock", [(0, 10.0), (end, 10.0 + end / scene.render.fps)])
    if bloom:
        FX.bloom(scene, 1.4, 0.22, 0.5)
    scene.cycles.max_bounces, scene.cycles.diffuse_bounces, scene.cycles.glossy_bounces = 4, 2, 2
    scene.cycles.sample_clamp_indirect = 2.0
    return S


def add_views(S, scene):
    """One camera per view of the state, one frame each (frames 0, 1, ...)."""
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(VIEWS[S["state"]]):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)


if __name__ == "__main__":
    import time
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "town.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "LIT"
    t = time.time()
    scene = e2f.reset(frames=max(2, len(VIEWS[STATE])))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_town(STATE)
    add_views(S, scene)
    scene.frame_set(0)
    print(f"BUILT {time.time() - t:.0f}s", sum(len(o.data.polygons) for o in S["col"].objects if o.type == "MESH"), "faces (with copies)")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in VIEWS[STATE]])
