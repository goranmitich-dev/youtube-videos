"""Solar Superstorm (video 16), set TOWN part 3: the substation yard at the edge of a small town, by day.

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/yard.py -- out/solarstorm/r3d/sets/yard/PAD.blend --state PAD
  bash blender/solarstorm/podrender.sh out/solarstorm/r3d/sets/yard/PAD.blend out/solarstorm/r3d/sets/yard/PAD 0,1,2 50 24

  import yard as YD
  S = YD.build_yard(state, scene)          # builds into the current scene, sets the sky; no cameras
  cam = YD.camera(name, target, az, dist, height, lens, fstop)      # an e2f.Rig with this set's clip range, or
  seq.shot_cam(scene, shot, YD.view_pose(state, view), push=0.05, clip=YD.CLIP)      # a view of the table as a seq pose
  (Always pass clip=YD.CLIP: the hills are kilometers away.) A chapter with two states builds two scenes.

States (VIEWS has three views of each):
  PAD        the big transformer on its plinth in the containment curb, wired to the gantry; a pickup beside it. Gate shut.
  HAUL       the same transformer on a girder trailer (2 x 10 axle lines, tractor in front, pusher behind; 64 m long) on
             the road beside the yard, heading +X. Its pad in the yard is empty. Gate shut.
  SPARES     three trucks with the small units on low-beds, driving in off the road through the open gate.
  ENERGIZED  the small units on their three pads, wired to the rigid bus and lit; low evening sun. Gate shut.

S: "col", "state", "scene"; "big" = xfmr.py's dict ("root", "fans", ...; the gray stand-in has "stand_in"); "tips"
  [3 world points of the high-voltage terminals] (PAD, SPARES, ENERGIZED); "pickup" {"root", "axles"} (PAD); "haul"
  {"root", "vehicles", "trailer"} (HAUL); "convoy" [(truck, trailer)] x 3, first truck first (SPARES); "units"
  [{"root", "on", "bushings", "glow"}] x 3 (SPARES: on the trailers, no bushings; ENERGIZED: west to east).

Moving things (all keys are linear and turn the wheels):
  convoy(S, f0, f1, s0=-6, s1=16, ease=0, step=2)   drive the convoy from s0 to s1. s is how far (m) the FIRST truck's
      drive axle is along the path: 0 = straightened up 4 m inside the gate, the 28 m before that is the turn, more
      negative is the road (heading +X, lane y = -40). The next trucks run GAP = 28 m behind each other. Trailers
      follow their truck through the turn. s = 14 is the built position; keep s <= 28 (the lane ends at y = 24).
  convoy_place(S, s, frame=None)                    put it there (keyed when a frame is given)
  haul(S, f0, f1, x0=-8, x1=4)                      drive the heavy haul along the road; x = the middle of the trailer
  haul_place(S, x, frame=None)
  set_on(S, v, unit=None, frame=None)               ENERGIZED: the Value nodes "on" (0..1) of unit 0-2 or of all, in the
      materials unit_<i>_lamp, unit_<i>_lampw (cabinet lamps) and unit_<i>_hum (faint glow at the bushing tips). Built
      at 1.0: key 0 then 1 for the moment they energize.
  S["big"]["fans"] turn about their own Y (rotation_euler[1]); nothing turns them here.

Places (meters, z = 0 the ground): the big transformer stands at BIG = (-10, 0, 0.42), 9 m along X, radiators toward the
  road (-Y), tank top z 4.9, bushing tips z 7.85. On the trailer: middle at (x, -38), tank top z 5.4, tips z 8.3, so a
  readout has room from z = 9.5. Small units at SPOTS (22 / 30 / 38, -1) on pads 0.30 high, 4.7 x 2.2 m, tank top z 2.85,
  tips z 4.65. Fence YARD x -34..46, y -26..30; gate x 1..16 in the south fence; drive up the yard at x = 10; road along X
  at y = -38, 8 m wide. The line leaves north. az in the views: 0 = camera on +X, 90 = on the road side.
"""
import importlib.util
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils import noise as mnoise

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import yard_parts as Y  # noqa: E402
from yard_parts import M, P, e2f  # noqa: E402

BIG = (-10.0, 0.0, 0.42)          # the big transformer's place on its pad (top of the plinth)
YARD = (-34.0, 46.0, -26.0, 30.0)  # x0, x1, y0, y1 of the fence
GATE = (1.0, 16.0)                # the opening in the south fence (y = -26), x from .. to
LANE_X = 10.0                     # the drive up through the yard
ROAD_Y, ROAD_HALF = -38.0, 4.0
SPOTS = [(22.0, -1.0), (30.0, -1.0), (38.0, -1.0)]    # the three small units' pads
PAD_TOP = 0.30
TURN_R = 18.0
GAP = 28.0                        # from one truck of the convoy to the next
CLIP = (0.1, 30000.0)

# state: [(name, target, az, dist, height above target, lens, fstop)]; az 0 = camera on +X, 90 = on the road side (-Y)
VIEWS = {
    "PAD": [("hero", (-7.3, 0.0, 4.5), 50, 16.5, -2.9, 21, None), ("wide", (-3.0, 5.0, 5.4), 62, 33.5, 5.5, 24, None), ("side", (-6.6, 0.0, 4.3), 80, 19.5, -2.7, 24, None)],
    "HAUL": [("front", (8.0, -38.0, 4.6), 30, 58.0, -1.2, 47, None), ("side", (1.0, -38.0, 4.4), 74, 30.0, -2.2, 24, None), ("wheels", (9.0, -39.4, 2.4), 52, 13.5, -1.3, 28, None)],
    "SPARES": [("arrive", (-1.0, -30.0, 3.8), 50, 41.0, 3.4, 32, None), ("gate", (7.0, -27.0, 3.0), -104, 33.0, 1.0, 32, None), ("low", (-2.0, -36.0, 3.2), 28, 27.0, -1.4, 28, None)],
    "ENERGIZED": [("row", (30.5, -0.5, 3.1), 122, 19.0, 0.4, 26, None), ("close", (23.4, -1.6, 2.65), 66, 6.6, 0.1, 35, 4.0), ("wide", (28.0, 4.0, 4.6), 74, 26.0, 3.4, 23, None)],
}
STATES = list(VIEWS)


def view_pose(state, name=None):
    """A view of the table as a seq.pose() dict."""
    v = next(x for x in VIEWS[state] if name in (None, x[0]))
    return {"target": v[1], "az": v[2], "dist": v[3], "height": v[4], "lens": v[5], "fstop": v[6]}


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8.0)
    d = rig.cam.data
    d.clip_start, d.clip_end = CLIP
    d.dof.use_dof = fstop is not None
    rig.pose(0, target, az, dist, height)
    return rig


# ----------------------------------------------------------------------------- the country round the yard


def _nz(x, y, s, seed=0.0):
    return mnoise.noise(Vector((x / s, y / s, seed)))


def ground_z(x, y):
    """Height of the country: flat for 200 m round the yard, low hills beyond, higher to the north."""
    d = math.hypot(x, y)
    t = min(1.0, max(0.0, (d - 260.0) / 1500.0))
    t = t * t * (3 - 2 * t)
    north = 0.5 + 0.5 * max(-0.4, y / max(d, 1.0))
    h = 96.0 * t * north * (0.75 + 0.9 * _nz(x, y, 760.0, 3.1) + 0.35 * _nz(x, y, 260.0, 7.7))
    return -0.05 + h + (0.35 * _nz(x, y, 45.0) + 0.3) * min(1.0, max(0.0, (d - 95.0) / 80.0))


def _country(col):
    n = 190
    u = np.linspace(-1, 1, n)
    ax = np.sinh(u * 5.0) / np.sinh(5.0) * 7000.0
    g = P.Geo()
    g.v = [(float(x), float(y), ground_z(float(x), float(y))) for x in ax for y in ax]
    g.f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    g.m = [0] * len(g.f)
    g.finish("country", col, [Y.mat_fields()], smooth=True, recalc=False, angle=180)
    # the road, with its gravel shoulders, and the drive to the gate
    r = P.Geo()
    xs = [-900 + 60 * i for i in range(31)]
    for a, b in zip(xs, xs[1:]):
        r.quad((a, ROAD_Y - ROAD_HALF, 0.05), (b, ROAD_Y - ROAD_HALF, 0.05), (b, ROAD_Y + ROAD_HALF, 0.05), (a, ROAD_Y + ROAD_HALF, 0.05))
    r.finish("road", col, [Y.mat_road(ROAD_Y, ROAD_HALF)], recalc=False)


def _grass(col):
    rng = np.random.default_rng(5)
    n = 105000
    x = np.concatenate([rng.uniform(-75, 85, n), rng.uniform(-70, 75, 55000)])
    y = np.concatenate([rng.uniform(-78, 62, n), rng.uniform(-47, -26, 55000)])
    wob = 0.35 * np.sin(x * 0.9) + 0.25 * np.sin(x * 2.3 + 1.0)
    yard = (x > YARD[0] - 0.6) & (x < YARD[1] + 0.6) & (y > YARD[2] - 0.5) & (y < YARD[3] + 0.6)
    road = np.abs(y - ROAD_Y) < ROAD_HALF + 0.55 + wob
    k = np.clip((YARD[2] - y) / 8.0, 0, 1)
    drive = (y > ROAD_Y) & (y < YARD[2] + 0.5) & (x > GATE[0] - 1 - 9 * k ** 2) & (x < GATE[1] + 1 + 8 * k ** 2)
    v = np.array([_nz(a, b, 3.5, 2.0) for a, b in zip(x, y)])
    keep = ~(yard | road | drive) & (v > -0.28)
    x, y, v = x[keep], y[keep], v[keep]
    Y.tufts(col, x, y, np.full(len(x), -0.05), "verge_grass")
    # weeds along the fence and in corners of the yard
    m = 900
    x2 = np.concatenate([rng.uniform(YARD[0], YARD[1], m), YARD[0] + rng.exponential(0.7, m // 2), YARD[1] - rng.exponential(0.7, m // 2)])
    y2 = np.concatenate([np.where(rng.random(m) < 0.5, YARD[2] + rng.exponential(0.5, m), YARD[3] - rng.exponential(0.6, m)), rng.uniform(YARD[2], YARD[3], 2 * (m // 2))])
    ok = ~((y2 < YARD[2] + 5) & (x2 > GATE[0] - 1) & (x2 < GATE[1] + 1))
    Y.tufts(col, x2[ok], y2[ok], np.full(int(ok.sum()), 0.03), "yard_weeds", 8, (0.10, 0.32), 10)


def _trees(col):
    kinds = [Y.tree_mesh(f"tree_{i}", 20 + i, h) for i, h in enumerate((9.5, 7.5, 11.5, 8.5))]
    rng = random.Random(9)
    pts = []
    for x0, y0, x1, y1, step in ((-420, 168, 260, 205, 9), (-150, 60, -160, 330, 8), (120, 70, 150, 360, 9), (-300, 360, 420, 400, 10), (90, -8, 300, 14, 13), (-260, -120, 260, -150, 11), (-600, 560, 700, 620, 13),
                                 (-160, 18, -62, 34, 12), (60, 44, 118, 60, 11)):
        L = math.hypot(x1 - x0, y1 - y0)
        for i in range(int(L / step)):
            if _nz(i * 1.0, x0, 5.0, y0) < -0.22:
                continue
            t = (i + rng.uniform(-0.3, 0.3)) * step / L
            pts.append((x0 + (x1 - x0) * t + rng.gauss(0, 2.2), y0 + (y1 - y0) * t + rng.gauss(0, 2.2)))
    for _ in range(520):                                        # woods on the hills
        a, d = rng.uniform(0.15, math.pi - 0.15), rng.uniform(700, 1700)
        x, y = d * math.cos(a), d * math.sin(a)
        if _nz(x, y, 210.0, 5.0) > 0.02:
            pts.append((x, y))
    for x, y in pts:
        far = math.hypot(x, y) > 600
        o = e2f.link(bpy.data.objects.new("tree", kinds[rng.randrange(4)]), col)
        o.location = (x, y, ground_z(x, y) - 0.1)
        s = rng.uniform(0.75, 1.25) * (1.25 if far else 1.0)
        o.scale = (s * rng.uniform(0.9, 1.2), s * rng.uniform(0.9, 1.2), s)
        o.rotation_euler = (0, 0, rng.uniform(0, 6.28))


def _town(col):
    """The edge of the small town: Titan's plain clapboard houses, west of the yard and across the road."""
    spec = importlib.util.spec_from_file_location("titan_sea_parts", os.path.join(HERE, "..", "titan", "sea_parts.py"))
    SP = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(SP)
    rng = random.Random(21)
    spots = []
    for y0, x0, x1 in ((46, -190, -58), (84, -210, -62), (122, -220, -70)):
        x = x0
        while x < x1:
            spots.append((x, y0 + rng.uniform(-3, 3), ground_z(x, y0), rng.uniform(-0.1, 0.1), rng.randrange(6)))
            x += rng.uniform(15, 24)
    for y0, x0, x1 in ((-100, -170, 150), (-130, -170, 160)):
        x = x0
        while x < x1:
            spots.append((x, y0 + rng.uniform(-3, 3), ground_z(x, y0), math.pi + rng.uniform(-0.1, 0.1), rng.randrange(6)))
            x += rng.uniform(17, 27)
    _, mats = SP.houses(col, spots, "town_houses")
    # quieter paint than a Nordic harbor: off-white, gray, cream, sage, brick, tan
    quiet = [(0.40, 0.39, 0.36), (0.36, 0.32, 0.24), (0.20, 0.23, 0.25), (0.46, 0.46, 0.44), (0.21, 0.235, 0.19), (0.24, 0.13, 0.095)]
    for m, c in zip(mats, quiet):
        for n in [n for n in m.node_tree.nodes if n.type == "MIX"]:
            a, b = [s for s in n.inputs if s.type == "RGBA"]
            if not a.is_linked:
                a.default_value, b.default_value = (*c, 1), (*[k * 0.6 for k in c], 1)
    for m in mats:
        Y.add_air(m)


def _poles(col):
    g = P.Geo()
    xs = [27 + 45 * i for i in range(-9, 9)]
    for x in xs:
        y = -30.6
        g.tube((x, y, -0.5), (x, y, 10.6), 0.17, 0, 10, r2=0.11)
        g.beam((x, y - 1.2, 9.9), (x, y + 1.2, 9.9), 0.11, 0)
        for dy in (-1.1, 0.35, 1.1):
            Y.post(g, (x, y + dy, 9.95), 0.24, 0.06, 1, 2, n=8, pitch=0.06)
    for a, b in zip(xs, xs[1:]):
        for dy in (-1.1, 0.35, 1.1):
            g.hose((a, -30.6 + dy, 10.2), (b, -30.6 + dy, 10.2), 0.8, 0.013, 3, 12, 4)
        g.hose((a, -30.75, 7.4), (b, -30.75, 7.4), 0.7, 0.022, 3, 12, 4)
    x = -18.0
    g.tube((x + 0.42, -30.6, 7.9), (x + 0.42, -30.6, 8.9), 0.27, 4, 18)      # a pole-top can
    g.finish("road_poles", col, [Y.add_air(e2f.mat_plain("pole_wood", (0.105, 0.078, 0.055), rough=0.92)), M("glaze"), M("galv"), M("wire"), M("gray_paint")], smooth=True)


# ----------------------------------------------------------------------------- the line


TOWERS = [(10.0, 82.0), (-26.0, 300.0), (-62.0, 520.0), (-98.0, 745.0), (-134.0, 970.0), (-170.0, 1200.0), (-206.0, 1430.0)]
ARMS = [(19.5, 5.4), (25.0, 6.4), (30.5, 5.0)]       # crossarm height and reach


def _tower(g, x, y, z):
    zs = [(0.0, 6.4), (6.0, 5.0), (12.0, 3.6), (17.5, 2.5), (21.0, 2.0), (25.0, 1.9), (30.5, 1.7), (33.0, 1.4)]
    for (a, w0), (b, w1) in zip(zs, zs[1:]):
        Y.lat_mast(g, x, y, z + a, z + b, w0, w1, 3.0 if a < 12 else 1.8, 0.17 if a < 17 else 0.13)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.beam((x + sx * 0.7, y + sy * 0.7, z + 33), (x, y, z + 37), 0.10)
            g.box((x + sx * 3.2, y + sy * 3.2, z), (0.8, 0.8, 0.7), 1)
    for h, r in ARMS:
        for sd in (-1, 1):
            tip = Vector((x + sd * r, y, z + h))
            for sy in (-1, 1):
                lo, hi = Vector((x + sd * 1.0, y + sy * 0.95, z + h)), Vector((x + sd * 1.0, y + sy * 0.95, z + h + 1.5))
                g.beam(lo, tip, 0.11)
                g.beam(hi, tip, 0.10)
                for k in range(1, 4):
                    g.beam(lo.lerp(tip, k / 4), hi.lerp(tip, (k - 1) / 4), 0.06)
                    g.beam(lo.lerp(tip, k / 4), hi.lerp(tip, k / 4), 0.06)
            for k in range(1, 4):
                g.beam(Vector((x + sd * 1.0, y - 0.95, z + h)).lerp(tip, k / 4), Vector((x + sd * 1.0, y + 0.95, z + h)).lerp(tip, k / 4), 0.06)


def _line(col, bays):
    g, w = P.Geo(), P.Geo()
    atts = []
    for i, (x, y) in enumerate(TOWERS):
        z = ground_z(x, y)
        _tower(g, x, y, z)
        a = []
        for sd in (-1, 1):
            for h, r in ARMS:
                p = Vector((x + sd * r, y, z + h))
                q = p - Vector((0, 0, 2.7))
                if i < 3:
                    Y.string(w, p, q, 1, 2, r=0.15, pitch=0.18)
                else:
                    w.tube(p, q, 0.09, 1, 6)
                a.append(q)
        atts.append((a, Vector((x, y, z + 37))))
    for i, ((a, ta), (b, tb)) in enumerate(zip(atts, atts[1:])):
        r = 0.032 + 0.012 * i
        for p, q in zip(a, b):
            w.hose(p, q, 7.0, r, 0, 18, 4)
        w.hose(ta, tb, 5.0, r * 0.7, 0, 16, 4)
    # from the yard's take-off gantries up to the first tower
    for side, cx in enumerate(bays):
        for k, dx in enumerate((-4.0, 0.0, 4.0)):
            p = Vector((cx + dx, 27.3, 13.6))
            q = atts[0][0][side * 3 + k]
            d = (q - p).normalized()
            Y.string(w, p, p + d * 2.3, 1, 2)
            w.hose(p + d * 2.3, q, 1.8, 0.03, 0, 16, 5)
        for sx in (-1, 1):
            w.hose((cx + sx * 9, 27, 16.4), atts[0][1], 1.5, 0.016, 0, 14, 4)
    g.finish("line_towers", col, [M("galv_far"), M("conc")])
    w.finish("line_wires", col, [M("wire"), M("glaze"), M("galv")], smooth=True)


# ----------------------------------------------------------------------------- the yard


S_, C_, B_, A_, W_, N_, G_, L_, K_ = range(9)      # galvanized, concrete, brown porcelain, aluminum, wire, gray insulators, gray paint, lens, black


def _mats():
    return [M("galv"), M("conc"), M("brown"), M("alu"), M("wire"), M("glaze"), M("gray_paint"), M("lens"), M("black")]


def _gantry(g, cx, y, z, half=9.0, w=1.0):
    for sx in (-1, 1):
        x = cx + sx * half
        Y.lat_mast(g, x, y, 0.35, z - 0.5, 1.5, 0.95, 1.25, 0.105, S_)
        Y.lat_mast(g, x, y, z - 0.5, z + 0.5, 0.95, 0.95, 1.0, 0.10, S_)
        Y.lat_mast(g, x, y, z + 0.5, z + 2.9, 0.95, 0.12, 0.8, 0.07, S_)
        for a in (-1, 1):
            for b in (-1, 1):
                g.box((x + a * 0.75, y + b * 0.75, 0.15), (0.65, 0.65, 0.45), C_)
                g.box((x + a * 0.75, y + b * 0.75, 0.39), (0.34, 0.34, 0.04), S_)
    Y.lat_beam(g, (cx - half, y, z), (cx + half, y, z), w * 0.95, 0.95, 1.0, 0.10, S_)


def _bay(g, cx, breakers=True):
    """One line bay: a gantry on each side, strain conductors between them, switches and breakers under it."""
    ya, yb, za, zb = 10.5, 27.0, 12.0, 13.6
    _gantry(g, cx, ya, za)
    _gantry(g, cx, yb, zb)
    for dx in (-4.0, 0.0, 4.0):
        x = cx + dx
        a, b = Vector((x, ya + 0.5, za)), Vector((x, yb - 0.5, zb))
        a1, b1 = a + Vector((0, 2.2, -0.15)), b + Vector((0, -2.2, -0.25))
        Y.string(g, a, a1, N_, S_)
        Y.string(g, b, b1, N_, S_)
        g.hose(a1, b1, 0.55, 0.026, W_, 10, 6)
        over = lambda y: Vector((x, y, a1.z + (b1.z - a1.z) * (y - a1.y) / (b1.y - a1.y) - 0.45))
        # disconnect switch: two porcelain posts on a steel stand and the blade between them
        ys = 13.9
        for yy in (ys - 1.1, ys + 1.1):
            tip = Y.post(g, (x, yy, 3.2), 1.7, 0.135, B_, S_)
            g.tube(tip, tip + Vector((0, 0, 0.16)), 0.05, A_, 10)
            g.box(tuple(tip + Vector((0, 0, 0.18))), (0.16, 0.34, 0.10), A_)
        g.tube((x, ys - 1.35, 5.08), (x, ys + 1.35, 5.08), 0.038, A_, 12)
        for s in (-1, 1):
            Y.rev(g, (x, ys + s * 1.38, 5.08), (0, s, 0), [(0, 0.03), (0.0, 0.10), (0.05, 0.10), (0.05, 0.03)], 14, A_)
        g.beam((x, ys - 1.5, 3.12), (x, ys + 1.5, 3.12), 0.18, S_, h=0.16)
        g.tube((x + 0.28, ys - 1.1, 0.9), (x + 0.28, ys - 1.1, 3.1), 0.022, S_, 8)
        g.hose((x, ys + 1.3, 5.12), over(ys + 2.0), -0.10, 0.018, W_, 6, 6)
        # dead-tank breaker: a tank lying along the line, two leaning bushings
        yk = 19.8
        g.tube((x, yk - 1.15, 2.05), (x, yk + 1.15, 2.05), 0.36, G_, 26)
        for s in (-1, 1):
            Y.rev(g, (x, yk + s * 1.15, 2.05), (0, s, 0), [(0, 0.42), (0.06, 0.42), (0.10, 0.30), (0.22, 0.12), (0.24, 0.0)], 26, G_)
            ax = Vector((0, s * 0.42, 1.0)).normalized()
            p = Vector((x, yk + s * 0.72, 2.30))
            Y.rev(g, p, ax, [(0, 0.24), (0.42, 0.22), (0.44, 0.27), (0.50, 0.27)], 20, G_)
            tip = Y.post(g, p + ax * 0.5, 2.15, 0.185, B_, S_, axis=ax, n=18, taper=0.75)
            g.tube(tip, tip + ax * 0.16, 0.035, A_, 10)
            g.hose(tip + ax * 0.12, over(tip.y + s * 0.5), -0.12, 0.018, W_, 6, 6)
            for sx in (-1, 1):
                g.beam((x + sx * 0.62, yk + s * 0.85, 0.30), (x + sx * 0.30, yk + s * 0.85, 1.80), 0.09, S_)
            g.beam((x - 0.62, yk + s * 0.85, 0.36), (x + 0.62, yk + s * 0.85, 0.36), 0.08, S_)
        g.box((x, yk, 0.15), (1.7, 2.4, 0.32), C_)
    # the switch stand
    for sx in (-1, 1):
        for yy in (12.8, 15.0):
            Y.lat_mast(g, cx + sx * 4.9, yy, 0.25, 3.05, 0.42, 0.42, 0.55, 0.06, S_)
            g.box((cx + sx * 4.9, yy, 0.12), (0.8, 0.8, 0.30), C_)
    for yy in (12.8, 15.0):
        Y.lat_beam(g, (cx - 5.0, yy, 2.86), (cx + 5.0, yy, 2.86), 0.36, 0.36, 0.55, 0.055, S_)
    # breaker cabinet and conduits
    g.box((cx + 6.6, 19.8, 1.15), (0.85, 1.3, 1.75), G_)
    g.box((cx + 6.6, 19.8, 2.05), (0.98, 1.42, 0.05), G_)
    g.box((cx + 6.6, 19.8, 0.14), (1.1, 1.6, 0.30), C_)
    g.box((cx + 6.165, 19.62, 1.2), (0.03, 0.04, 0.18), K_)
    for dx in (-4.0, 0.0, 4.0):
        g.pipe([(cx + dx + 0.5, 20.2, 0.32), (cx + dx + 0.5, 20.2, 1.72)], 0.035, S_, 8)


def _bus(g):
    """The rigid bus over the small units' pads: three aluminum tubes along X on porcelain posts."""
    z, ys = 5.9, (3.4, 5.1, 6.8)
    for x in (18.0, 26.0, 34.0, 42.0):
        for yy in (3.9, 6.3):
            g.box((x, yy, 0.15), (0.7, 0.7, 0.36), C_)
            g.tube((x, yy, 0.3), (x, yy, 4.6), 0.11, S_, 14)
            g.box((x, yy, 0.35), (0.42, 0.42, 0.04), S_)
        g.beam((x, 2.9, 4.68), (x, 7.3, 4.68), 0.18, S_, h=0.18)
        for yy in ys:
            Y.post(g, (x, yy, 4.77), 1.03, 0.12, N_, S_)
            g.box((x, yy, z - 0.04), (0.14, 0.18, 0.18), A_)
    for yy in ys:
        g.tube((16.6, yy, z), (43.4, yy, z), 0.052, A_, 14)
        for x in (16.6, 43.4):
            g.ball((x, yy, z), 0.085, A_, 14)
    for k, yy in enumerate(ys):                                       # up to the bay's gantry
        x = 26.0 + 4.0 * k
        a = Vector((x, 9.9, 11.5))
        b = a - Vector((0, 0, 2.2))
        Y.string(g, a, b, N_, S_)
        g.hose(b, (x + 0.7, yy, z + 0.05), 0.35, 0.02, W_, 10, 6)


def _fence(col):
    g, fe = P.Geo(), P.Geo()
    x0, x1, y0, y1 = YARD
    H = 2.4

    def run(a, b, out, posts=True):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        n = max(1, int(round((b - a).length / 3.0)))
        o = Vector((*out, 0))
        for i in range(n + 1):
            p = a.lerp(b, i / n)
            r = 0.05 if i in (0, n) else 0.032
            g.tube(p, p + Vector((0, 0, H + 0.03)), r, 0, 10)
            g.beam(p + Vector((0, 0, H)), p + Vector((0, 0, H + 0.36)) + o * 0.30, 0.03, 0)
            g.box((p.x, p.y, 0.03), (0.28, 0.28, 0.10), 1)
        up = lambda z: Vector((0, 0, z))
        g.tube(a + up(H), b + up(H), 0.022, 0, 8)
        g.tube(a + up(0.13), b + up(0.13), 0.008, 0, 5)
        for t in (0.35, 0.68, 1.0):
            g.tube(a + up(H + 0.36 * t) + o * 0.30 * t, b + up(H + 0.36 * t) + o * 0.30 * t, 0.006, 0, 5)
        fe.quad(a + up(0.10), b + up(0.10), b + up(H), a + up(H))

    run((x0, y0), (GATE[0], y0), (0, -1))
    run((GATE[1], y0), (x1, y0), (0, -1))
    run((x1, y0), (x1, y1), (1, 0))
    run((x1, y1), (x0, y1), (0, 1))
    run((x0, y1), (x0, y0), (-1, 0))
    return g, fe


def _gate(col, opened):
    """Two gate leaves on their posts: shut across the opening, or swung back into the yard."""
    g, fe = P.Geo(), P.Geo()
    w = (GATE[1] - GATE[0]) / 2 - 0.06
    for x, sx in ((GATE[0], 1), (GATE[1], -1)):
        g.tube((x, YARD[2], 0), (x, YARD[2], 2.75), 0.09, 0, 16)
        d = Vector((0, 1, 0)) if opened else Vector((sx, 0, 0))
        a = Vector((x, YARD[2], 0)) + d * 0.12
        b = a + d * (w - 0.12)
        up = lambda z: Vector((0, 0, z))
        for p in (a, a.lerp(b, 0.5), b):
            g.tube(p + up(0.14), p + up(2.3), 0.030, 0, 10)
        for z in (0.14, 1.2, 2.3):
            g.tube(a + up(z), b + up(z), 0.030, 0, 10)
        g.tube(a + up(0.14), a.lerp(b, 0.5) + up(2.3), 0.018, 0, 8)
        g.tube(b + up(0.14), a.lerp(b, 0.5) + up(2.3), 0.018, 0, 8)
        fe.quad(a + up(0.14), b + up(0.14), b + up(2.3), a + up(2.3))
    g.finish("gate_frame", col, [M("galv")], smooth=True)
    fe.finish("gate_mesh", col, [bpy.data.materials["yard_chain_link"]], recalc=False)


def _building(col):
    """The control building: precast panels, a flat roof, a steel door, an air conditioner. Unlettered."""
    g = P.Geo()
    cx, cy, w, d, h = -27.0, 9.0, 8.0, 14.0, 3.9
    tan, conc, trim, blk, lens, gal = range(6)
    g.box((cx, cy, 0.15), (w + 0.5, d + 0.5, 0.42), conc)
    g.box((cx, cy, h / 2 + 0.3), (w, d, h), tan)
    g.box((cx, cy, h + 0.42), (w + 0.5, d + 0.5, 0.34), trim)
    fx = cx + w / 2
    g.box((fx + 0.02, cy - 3.0, 1.45), (0.10, 1.15, 2.25), trim)
    g.box((fx + 0.05, cy - 3.0, 1.42), (0.08, 0.98, 2.10), gal)
    g.box((fx + 0.11, cy - 2.62, 1.35), (0.05, 0.05, 0.16), blk)
    g.box((fx + 0.75, cy - 3.0, 0.20), (1.5, 1.8, 0.30), conc)
    g.box((fx + 0.14, cy - 3.0, 2.85), (0.26, 0.30, 0.14), blk)
    g.box((fx + 0.14, cy - 3.0, 2.775), (0.20, 0.24, 0.02), lens)
    g.box((fx + 0.45, cy + 2.5, 1.55), (0.85, 1.1, 2.1), gal)
    for k in range(9):
        g.box((fx + 0.885, cy + 2.5, 0.95 + k * 0.13), (0.02, 0.86, 0.045), blk)
    for y in (cy - 6.0, cy + 5.6):
        g.box((fx + 0.06, y, h / 2 + 0.35), (0.10, 0.12, h), trim)
    for y in (cy - 0.6, cy - 0.35):
        g.pipe([(fx + 0.06, y, 0.1), (fx + 0.06, y, 2.6), (fx - 0.2, y, 2.6)], 0.04, gal, 8)
    y = cy - d / 2
    for k in range(3):
        g.box((cx - 2.4 + 2.4 * k, y - 0.02, 2.95), (1.1, 0.06, 0.55), blk)
    g.finish("control_building", col, [M("tan"), M("conc"), e2f.mat_plain("bldg_trim", (0.10, 0.095, 0.085), rough=0.6), M("black"), M("lens"), M("gray_paint")])


def _pads(col):
    """The big transformer's plinth inside its oil-containment curb, and the three small pads."""
    g = P.Geo()
    x, y, z = BIG
    cw, cd = 12.4, 8.6
    g.box((x, y, z / 2 - 0.05), (10.6, 5.6, z + 0.10), 0)
    for sd in (-1, 1):
        g.box((x, y + sd * cd / 2, 0.22), (cw + 0.30, 0.30, 0.62), 0)
        g.box((x + sd * cw / 2, y, 0.22), (0.30, cd - 0.30, 0.62), 0)
    o = g.finish("big_pad", col, [Y.mat_conc("pad_concrete", 0.31, stains=((x - 2.4, y - 2.2, 0.9), (x + 3.9, y - 1.9, 0.6), (x + 5.0, y + 1.2, 0.8)))])
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments = 0.025, 2
    g = P.Geo()
    g.quad((x - cw / 2, y - cd / 2, 0.12), (x + cw / 2, y - cd / 2, 0.12), (x + cw / 2, y + cd / 2, 0.12), (x - cw / 2, y + cd / 2, 0.12))
    g.finish("basin_stone", col, [Y.mat_gravel("basin_gravel", stains=((x + 5.6, y - 3.3, 0.9), (x - 4.5, y - 3.5, 0.8)))], recalc=False)
    g = P.Geo()
    for a, b in SPOTS:
        g.box((a, b, PAD_TOP / 2 - 0.05), (6.4, 3.4, PAD_TOP + 0.10), 0)
    o = g.finish("small_pads", col, [M("conc")])
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments = 0.02, 2


def _yard(S, col, gate_open):
    x0, x1, y0, y1 = YARD
    stains = ((1.6, 1.6, 0.7), (3.6, 3.0, 0.8), (13.8, -11.0, 1.0), (-16.5, 7.5, 0.9), (24.0, 13.0, 0.8))
    gm = Y.mat_gravel("gravel", stains=stains, tracks=((LANE_X, -40, LANE_X, 24), (LANE_X, -8.5, 44, -8.5)))
    g = P.Geo()
    g.quad((x0 - 0.8, y0 - 0.6, 0.045), (x1 + 0.8, y0 - 0.6, 0.045), (x1 + 0.8, y1 + 0.8, 0.045), (x0 - 0.8, y1 + 0.8, 0.045))
    # the drive flares out to the road
    n = 12
    for i in range(n):
        ka, kb = i / n, (i + 1) / n
        ya, yb = y0 - 0.6 - ka * 7.35, y0 - 0.6 - kb * 7.35
        la, lb, ra, rb = GATE[0] - 0.8 - 10 * ka ** 2.4, GATE[0] - 0.8 - 10 * kb ** 2.4, GATE[1] + 0.8 + 8 * ka ** 2.4, GATE[1] + 0.8 + 8 * kb ** 2.4
        g.quad((lb, yb, 0.045), (rb, yb, 0.045), (ra, ya, 0.045), (la, ya, 0.045))
    g.finish("gravel", col, [gm], recalc=False)
    _pads(col)
    link = Y.mat_mesh()
    f, fe = _fence(col)
    # small unlettered warning plates
    for x in (-24.0, -9.0, 25.0, 38.0):
        f.box((x, y0 - 0.05, 1.55), (0.46, 0.012, 0.34), 2)
        f.add([(x - 0.03, y0 - 0.06, 1.67), (x + 0.05, y0 - 0.06, 1.67), (x + 0.015, y0 - 0.06, 1.57), (x + 0.06, y0 - 0.06, 1.57), (x - 0.035, y0 - 0.06, 1.42), (x - 0.005, y0 - 0.06, 1.53), (x - 0.055, y0 - 0.06, 1.53)],
              [(0, 1, 2, 5, 6), (2, 3, 4, 5)], 3)
    f.finish("fence", col, [M("galv"), M("conc"), M("yellow"), M("black")], smooth=True)
    fe.finish("fence_mesh", col, [link], recalc=False)
    _gate(col, gate_open)
    _building(col)
    k = P.Geo()
    _bay(k, BIG[0])
    _bay(k, 30.0)
    _bus(k)
    # light poles, cable trench covers, a few cabinets
    for x, y in ((-20.5, -8.0), (14.8, 8.5), (44.0, -6.0), (4.0, 28.0)):
        k.box((x, y, 0.2), (0.6, 0.6, 0.5), C_)
        k.tube((x, y, 0.4), (x, y, 9.0), 0.10, S_, 14, r2=0.06)
        k.beam((x - 0.7, y, 9.0), (x + 0.7, y, 9.0), 0.07, S_)
        for sx in (-1, 1):
            k.box((x + sx * 0.6, y - 0.14, 9.12), (0.42, 0.30, 0.13), K_)
            k.box((x + sx * 0.6, y - 0.16, 9.05), (0.34, 0.24, 0.02), L_)
    for i in range(38):
        k.box((-20.6 + i * 1.02, 8.6, 0.07), (0.98, 0.75, 0.10), C_)
    for i in range(16):
        k.box((14.9, -6.0 + i * 1.02, 0.07), (0.75, 0.98, 0.10), C_)
    for x, y in ((-1.2, 7.3), (17.6, 1.6)):
        k.box((x, y, 0.95), (0.9, 0.6, 1.5), G_)
        k.box((x, y, 1.73), (1.02, 0.72, 0.05), G_)
        k.box((x, y, 0.12), (1.2, 0.9, 0.28), C_)
        k.box((x + 0.02, y - 0.306, 1.0), (0.012, 0.02, 1.36), K_)
        k.box((x + 0.12, y - 0.32, 1.0), (0.03, 0.03, 0.16), K_)
    k.finish("switchyard", col, _mats(), smooth=True, angle=36)


# ----------------------------------------------------------------------------- the big transformer


def _stand_in(name, col, at):
    root = e2f.empty(name, at, col)
    m = e2f.mat_plain("stand_in", (0.30, 0.32, 0.33), rough=0.5)
    b = e2f.box(name + "_box", (9.0, 3.5, 4.5), (0, 0, 2.25), col, m, 0.05)
    b.parent = root
    for x in (-3.0, 0.0, 3.0):
        c = e2f.box(name + "_b", (0.4, 0.4, 3.5), (x, 0, 6.2), col, m, 0.05)
        c.parent = root
    return {"root": root, "stand_in": True}


def big_transformer(name, col, at, yaw=0.0):
    """xfmr.build_transformer if the file is there and builds; else a gray box of its size (dict has "stand_in")."""
    try:
        import xfmr
        d = xfmr.build_transformer(name, col, at=at, yaw=180.0 + yaw, scale=1.0, cutaway=False)
        d = d if isinstance(d, dict) else {"root": d}
        print("BIG TRANSFORMER: xfmr.py")
        return d
    except Exception as err:
        print("BIG TRANSFORMER: stand-in box:", type(err).__name__, err)
        return _stand_in(name, col, at)


def tips(root, zmin=6.0):
    """The tops of everything on the object that stands above zmin (its bushings): [Vector], west to east."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in [root] + list(root.children_recursive):
        if o.type == "MESH" and not o.hide_render:
            me = o.evaluated_get(dg).data
            n = len(me.vertices)
            if n:
                a = np.empty(n * 3, np.float32)
                me.vertices.foreach_get("co", a)
                a = a.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
                pts.append(a[a[:, 2] > zmin])
    if not pts:
        return []
    a = np.concatenate(pts)
    out = []
    for p in a[np.argsort(-a[:, 2])]:
        if all(math.hypot(p[0] - q.x, p[1] - q.y) > 1.1 for q in out):
            out.append(Vector(map(float, p)))
        if len(out) > 12:
            break
    return sorted(out, key=lambda q: q.x)


def _connect_big(S, col):
    """Droppers from the gantry down to the three tallest bushings."""
    t = sorted(tips(S["big"]["root"], 5.5), key=lambda q: -q.z)[:3]
    t.sort(key=lambda q: q.x)
    print("BUSHING TIPS", [tuple(round(c, 2) for c in q) for q in t])
    g = P.Geo()
    for q, dx in zip(t, (-4.0, 0.0, 4.0)):
        a = Vector((BIG[0] + dx, 10.0, 11.6))
        d = (q + Vector((0, 0, 1.0)) - a).normalized()
        b = a + d * 2.2
        Y.string(g, a, b, 1, 2)
        g.hose(b, q, 0.45, 0.024, 0, 14, 6)
        g.tube(q - Vector((0, 0, 0.10)), q + Vector((0, 0, 0.05)), 0.05, 3, 10)
    g.finish("big_leads", col, [M("wire"), M("glaze"), M("galv"), M("alu")], smooth=True)
    S["tips"] = t


# ----------------------------------------------------------------------------- the convoy


def _path(s):
    """The drive's path by distance: s = 0 where the truck straightens up inside the gate; negative is before that
    (the turn is the last 28 m, the road before it); returns (x, y, heading)."""
    arc = TURN_R * math.pi / 2
    if s >= 0:
        return LANE_X, YARD[2] + 4.0 + s, math.pi / 2
    y_road = YARD[2] + 4.0 - TURN_R                        # the right-hand lane (y = -40)
    if s > -arc:
        a = -s / TURN_R
        return LANE_X - TURN_R * (1 - math.cos(a)), y_road + TURN_R * (1 - math.sin(a)), math.pi / 2 - a
    return LANE_X - TURN_R + (s + arc), y_road, 0.0


_TRAIL = {}


def _trailer(s):
    """(yaw, distance rolled) of a trailer whose kingpin is at path distance s: its wheels follow the kingpin."""
    if not _TRAIL:
        L = -Y.LOWBED["axle_x"]
        ds, s0 = 0.1, -260.0
        x, y, h = _path(s0)
        ax, ay, roll = x - L, y, 0.0
        tab = []
        for i in range(int((80.0 - s0) / ds) + 1):
            x, y, _ = _path(s0 + i * ds)
            d = math.hypot(x - ax, y - ay)
            ux, uy = (x - ax) / d, (y - ay) / d
            ax, ay, roll = ax + ux * (d - L), ay + uy * (d - L), roll + d - L
            tab.append((math.atan2(uy, ux), roll))
        _TRAIL.update(s0=s0, ds=ds, tab=tab)
    f = min(max((s - _TRAIL["s0"]) / _TRAIL["ds"], 0.0), len(_TRAIL["tab"]) - 1.001)
    i = int(f)
    a, b = _TRAIL["tab"][i], _TRAIL["tab"][i + 1]
    return a[0] + (b[0] - a[0]) * (f - i), a[1] + (b[1] - a[1]) * (f - i)


def _roll(veh, dist, frame):
    for o, r in veh["axles"]:
        o.rotation_euler = (0, dist / r, 0)
        if frame is not None:
            o.keyframe_insert("rotation_euler", index=1, frame=frame)


def convoy_place(S, s, frame=None):
    """Put the convoy with its first truck's drive axle at path distance s (see convoy()); keyed if a frame is given."""
    for i, (tr, tl) in enumerate(S["convoy"]):
        si = s - i * GAP
        x, y, h = _path(si)
        yaw, rolled = _trailer(si)
        for veh, a, d in ((tr, h, si), (tl, yaw, rolled)):
            veh["root"].location = (x, y, 0.05)
            veh["root"].rotation_euler = (0, 0, a)
            _roll(veh, d, frame)
            if frame is not None:
                veh["root"].keyframe_insert("location", frame=frame)
                veh["root"].keyframe_insert("rotation_euler", index=2, frame=frame)


def _linear(objs):
    import seq
    for o in objs:
        seq.set_linear(o)


def convoy(S, f0, f1, s0=-6.0, s1=16.0, ease=0.0, step=2):
    """Drive the convoy from path distance s0 at frame f0 to s1 at f1 (keys every `step` frames, wheels turning,
    trailers following). ease 0 = steady speed, 1 = braking to a stop at the end."""
    fr = sorted(set(list(range(f0, f1, step)) + [f1]))
    for f in fr:
        t = (f - f0) / max(1, f1 - f0)
        t = t * (1 - ease) + (1 - (1 - t) ** 2) * ease
        convoy_place(S, s0 + (s1 - s0) * t, f)
    _linear([o for tr, tl in S["convoy"] for v in (tr, tl) for o in [v["root"]] + [a for a, _ in v["axles"]]])


def _build_convoy(S, col):
    S["convoy"], S["units"] = [], []
    paints = [(0.23, 0.020, 0.016), (0.45, 0.46, 0.46), (0.030, 0.075, 0.16)]
    for i, c in enumerate(paints):
        tr = Y.tractor(col, f"truck_{i}", c)
        tl = Y.lowbed(col, f"lowbed_{i}", ((0.10, 0.10, 0.105), (0.30, 0.035, 0.025), (0.09, 0.095, 0.10))[i])
        u = Y.small_unit(col, f"unit_{i}", bushings=False)
        lx, dz = Y.LOWBED["load_x"], Y.LOWBED["deck_z"] + 0.012
        u["root"].parent = tl["root"]
        u["root"].location = (lx, 0, dz)
        pr = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                pr.append(((lx + sx * 1.62, sy * 0.70, dz + 1.45), (lx + sx * 3.05, sy * 1.24, dz + 0.02)))
        Y.tie_downs(col, tl["root"], pr, f"chains_{i}")
        S["convoy"].append((tr, tl))
        S["units"].append(u)
    convoy_place(S, 14.0)


# ----------------------------------------------------------------------------- the heavy haul


def haul_place(S, x, frame=None):
    """Put the middle of the heavy-haul trailer at x on the road (everything rides on S["haul"]["root"])."""
    r = S["haul"]["root"]
    r.location = (x, ROAD_Y, 0.05)
    if frame is not None:
        r.keyframe_insert("location", frame=frame)
    for v in S["haul"]["vehicles"]:
        _roll(v, x, frame)


def haul(S, f0, f1, x0=-8.0, x1=4.0):
    """Drive the heavy haul along the road at a steady speed, wheels turning (12 m in 4.6 s is a slow walking pace)."""
    haul_place(S, x0, f0)
    haul_place(S, x1, f1)
    _linear([S["haul"]["root"]] + [a for v in S["haul"]["vehicles"] for a, _ in v["axles"]])


def _build_haul(S, col):
    root = e2f.empty("haul", (0, ROAD_Y, 0.05), col)
    gt = Y.girder_trailer(col)
    front = Y.tractor(col, "puller", (0.40, 0.41, 0.41), rear=3)
    back = Y.tractor(col, "pusher", (0.40, 0.41, 0.41), rear=3)
    front["root"].location = (gt["reach"] + 2.95, 0, 0)
    back["root"].location = (-gt["reach"] - 6.45, 0, 0)
    for v in (gt, front, back):
        v["root"].parent = root
    S["big"] = big_transformer("big_transformer", col, (0, 0, 0))
    S["big"]["root"].parent = root
    S["big"]["root"].location = (0, 0, Y.HAUL["bed_z"])
    S["haul"] = {"root": root, "vehicles": [gt, front, back], "trailer": gt}
    haul_place(S, 0.0)


# ----------------------------------------------------------------------------- the small units at work


def set_on(S, v, unit=None, frame=None):
    """Light the small units: the Value nodes "on" (0..1) of one unit (0-2) or all; keyed if a frame is given."""
    for i, u in enumerate(S["units"]):
        if unit in (None, i):
            for s in u["on"]:
                s.default_value = v
                if frame is not None:
                    s.keyframe_insert("default_value", frame=frame)


def _build_units(S, col):
    S["units"] = []
    g = P.Geo()
    for i, (x, y) in enumerate(SPOTS):
        u = Y.small_unit(col, f"unit_{i}", loc=(x, y, PAD_TOP))
        S["units"].append(u)
        for (bx, by), yb in zip(Y.UNIT["hv"], (3.4, 5.1, 6.8)):
            q = Vector((x + bx, y + by, PAD_TOP + Y.UNIT["hv_tip"] + 0.08))
            g.tube((q.x, yb, 5.80), (q.x, yb, 6.0), 0.075, 1, 10)
            g.hose((q.x, yb, 5.82), q, 0.30, 0.018, 0, 12, 6)
        # low-voltage cables: down the back into a riser box
        g.box((x, y + 2.35, 0.75), (2.6, 0.55, 0.9), 2)
        for bx, by in Y.UNIT["lv"]:
            q = Vector((x + bx, y + by, PAD_TOP + Y.UNIT["lv_tip"]))
            g.pipe([q, q + Vector((0, 0.35, 0.10)), q + Vector((0, 1.0, -0.35)), (x + bx, y + 2.35, 1.9), (x + bx, y + 2.35, 1.2)], 0.034, 3, 8)
        g.pipe([(x + 2.1, y + 1.1, 0.9), (x + 2.1, y + 1.1, 0.10), (x + 2.1, y + 2.35, 0.10)], 0.04, 2, 8)
    g.finish("unit_leads", col, [M("wire"), M("alu"), M("gray_paint"), M("black")], smooth=True)
    set_on(S, 1.0)


# ----------------------------------------------------------------------------- the build


def light(scene, col, low=False):
    """A real sky with broken cloud and the sun in the southwest (behind the usual cameras' left shoulder)."""
    if low:
        P.sky(scene, 9.0, 236, 0.105, clouds=1.0, cover=0.42, cloud_lit=(7.5, 5.4, 3.8), cloud_dark=(2.4, 2.3, 2.7))
    else:
        P.sky(scene, 25.0, 222, 0.042, clouds=1.0, cover=0.45)


def build_yard(state="PAD", scene=None):
    scene = scene or bpy.context.scene
    col = e2f.collection("yard")
    S = {"col": col, "state": state, "scene": scene}
    scene.cycles.transparent_max_bounces = 16
    light(scene, col, low=state == "ENERGIZED")
    _country(col)
    _grass(col)
    _trees(col)
    _town(col)
    _poles(col)
    _yard(S, col, gate_open=state in ("SPARES",))
    _line(col, (BIG[0], 30.0))
    if state in ("PAD", "SPARES", "ENERGIZED"):
        S["big"] = big_transformer("big_transformer", col, BIG)
        _connect_big(S, col)
    if state == "PAD":
        S["pickup"] = Y.pickup(col, "pickup", (0.44, 0.45, 0.45), (0.5, 0.4, 0.05), math.radians(-112))
    if state == "HAUL":
        _build_haul(S, col)
    if state == "SPARES":
        _build_convoy(S, col)
    if state == "ENERGIZED":
        _build_units(S, col)
    return S


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "yard.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "PAD"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_yard(STATE, scene)
    for i, (name, *v) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", *v), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    dg = bpy.context.evaluated_depsgraph_get()
    print("SAVED", OUT, STATE, [v[0] for v in views], "build %.0f s" % (time.time() - t0), "faces", sum(len(m.polygons) for m in bpy.data.meshes))
