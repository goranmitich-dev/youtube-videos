"""GPS Down (video 17, photoreal remake), set OUTDOORS, the airfield: airliner, radio beacon and radar, a small airport.

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/airfield.py -- out/gpsdown/r3d/sets/airfield/SUN.blend --state SUN

  import airfield as AF
  S = AF.build_airfield(state, scene)      # builds into the current scene, sets sky and sun; no cameras
  seq.shot_cam(scene, shot, AF.view_pose(state, view), push=0.05, clip=AF.CLIP)     # a view of the table as a seq pose, or
  cam = AF.camera(name, target, az, dist, height, lens, fstop)                      # an e2f.Rig with this set's clip range
  Always pass clip=AF.CLIP (the horizon is tens of kilometers away). A chapter with two states builds two scenes.

States and views (VIEWS holds the numbers); shots they are meant for:
  CRUISE    side, front, high                a twin-engine airliner above a deck of cloud in sunlight (78, 181)
  BEACON    both, beacon, radar, over        the round white beacon hut and the radar tower, rings going up, the airliner behind (79, 173, 181)
  SUN       above, final, stand              the small airport on a clear day; a light plane lands (82, 83 beat, 86)
  CLOUD     tops, under                      tops: the light plane circling over the overcast; under: the same field under a low ceiling (86 beat, 181)
  APPROACH  path, side, jammed, mast         the final approach as light gates; jammed = the same camera as path (85); mast = beside the runway (174)

S: "col", "state", "scene", "val" {node name: [sockets]}; "airliner" {"root","fans","body"} (CRUISE, BEACON); "clouds"
  (CRUISE, CLOUD); "ceiling" (CLOUD); "dish" (empty, BEACON); "beacon_shell" (BEACON); "sock" (windsock empty: turn its z;
  SUN, CLOUD, APPROACH); "plane" {"root","prop"} the flying light plane (SUN, CLOUD, APPROACH); "gates" [(object, home)],
  "jam", "mast" (APPROACH).

Value nodes: AF.val(S, name, [(frame, value), ...], linear=False); AF.set_val(S, name, v) without a key;
  AF.run(S, name, f0, f1, per_s=0.8, start=0) lets a *_phase or path_beat run steadily (1 = one ring spacing outward).
  BEACON    beacon_on, radar_on 0..1 (built at 1); beacon_phase, radar_phase
  APPROACH  path_on 0..1 (built 1); path_bad 0..1 (0 = green-white, 1 = red and flickering; built 0); path_beat (flicker,
            about per_s=4); jam_on 0..1 (built 0), jam_phase; mast_on 0..1 (built 0), mast_phase

Moves (every function keys its own objects; all but the gates and the mast move linearly):
  cruise(S, f0, f1, speed=60, fan=3.3)       CRUISE: clouds slide back at speed m/s, fans turn, a slight sway. The airliner stays at the origin.
  spin(S, f0, f1, turns_per_s=0.25, start_deg=-60)      BEACON: the dish and its beam. -60 points right of the camera of "both".
  overfly(S, f0, f1, x0=-110, x1=60, y=340)  BEACON: the airliner crosses behind the site at z 175 (built at x -20). fans(S, f0, f1) turns its fans.
  land(S, f0, f1, s0=-120, s1=60)            SUN (also CLOUD, APPROACH): s = meters past the touchdown point (-330, 0); s < 0 in the air
      (4 degree final, 70 m flare), s > 0 rolling out. About 1 m a frame is true speed; the "final" view frames s -45..0. land_place(S, s, frame=None) poses it.
  circle(S, f0, f1, s0=-240, s1=160)         CLOUD: s = meters along its path: s -597..0 one full left-hand circle (radius 95 m, z 440) round
      (0, 0), s > 0 straight off along +X from (0, -95). The "tops" view frames s about -60..20 up close; pull back for the whole circle.
      circle_place(S, s, frame=None) poses it.
  break_path(S, f0, f1, stagger=0.45)        APPROACH: the gates tumble out of line, nearest the camera first. Key path_bad with it.
  mend_path(S, f0, f1)                       they return to the line. broken(S, on=True) poses them without keys.
  mast_in(S, f0, f1, high=60)                the mast comes down from above the frame and stands at f1. It is built out of sight (400 m
      under the ground): mast_away(S, False) stands it there from the start. Key mast_on after it lands.

Places (meters, z = 0 the ground; az 0 = camera on +X, 90 = on the -Y side):
  CRUISE    airliner nose +X, 38 m long, 36 m span, x -19..19, fin top z 7.7; cloud tops about 300 to 700 m below. Sun behind the -Y side.
  BEACON    hut at (0, 0): disk roof radius 9 at z 4.3, cone tip z 9.7 (rod 10.3); radar tower at (46, 30), deck z 15, dish 9 x 4.6 m
            round z 19.9, its beam along the dish empty's +X; rings start at z 9 and fade out by 150 m.
  SUN, CLOUD, APPROACH   runway along X, x -450..450, 23 m wide, numerals 08 (west end) and 26; taxiway x 112..124; apron x 40..236,
            y 70..122; hangars at (78, 146) and (138, 146), 36 x 30 m, top z 10; clubhouse (184, 134); five parked planes on y 84;
            windsock (-96, 40), 6 m. Light plane: 8 m long, 10.9 m span, origin on the ground between the main wheels.
  APPROACH  ten gates 30 x 17 m, x -1330..-520 every 90 m, 77 m down to 14 m high (gate centers); flying plane at x -1275; mast at
            (-300, 44), 12.7 m tall; jamming comes from (-150, 950).
  CLOUD     ceiling z 120, cloud tops about z 300..400 (never put a camera between them), plane's circle z 440.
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
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import airfield_parts as A  # noqa: E402
from airfield_parts import P, Y, e2f  # noqa: E402

CLIP = (0.3, 60000.0)
RW_L, RW_W = A.RW                       # the runway: x -450..450, y -11.5..11.5
TOUCH = (-330.0, 0.0)                   # where the light plane's wheels touch
GLIDE = math.radians(4.0)
SLOPE = math.tan(math.radians(4.4))     # the light gates' path
GATE_X = [-1330 + 90 * i for i in range(10)]    # x of the gates
MAST_AT = (-300.0, 44.0, 0.0)
AIRLINER_Z = 175.0                      # BEACON: how high the airliner passes
RADAR_AT = (46.0, 30.0)
TOPS_Z = 230.0                          # CLOUD: foot of the cloud tops
CEIL_Z = 120.0                          # CLOUD: the ceiling seen from the ground
CIRCLE_R, CIRCLE_Z = 95.0, 440.0        # CLOUD: the light plane's circle above the tops

# state: [(name, target, az, dist, height above target, lens, fstop)]; az 0 = camera on +X, 90 = on the -Y side
VIEWS = {
    "CRUISE": [("side", (0.0, 0.0, 3.0), 62, 62.0, 5.0, 38, None), ("front", (2.0, 0.0, 2.6), 28, 50.0, 3.0, 36, None), ("high", (-1.0, 0.0, 3.0), -42, 66.0, 19.0, 36, None)],
    "BEACON": [("both", (17.0, 10.0, 14.0), 84, 60.0, -11.5, 24, None), ("beacon", (0.0, 0.0, 6.6), 104, 27.0, -3.6, 26, None), ("radar", (43.0, 30.0, 14.5), 70, 34.0, -8.0, 26, None), ("over", (8.0, 6.0, 34.0), 112, 46.0, -31.5, 20, None)],
    "SUN": [("above", (30.0, 60.0, 14.0), 112, 430.0, 175.0, 32, None), ("final", (-352.0, 0.0, 7.0), 142, 40.0, -3.6, 30, None), ("stand", (106.0, 98.0, 5.0), 124, 62.0, -1.0, 28, None)],
    "CLOUD": [("tops", (-30.0, -50.0, 430.0), 122, 105.0, 30.0, 32, None), ("under", (92.0, 95.0, 15.0), 116, 118.0, -11.0, 26, None)],
    "APPROACH": [("path", (-800.0, 0.0, 34.0), 174, 690.0, 108.0, 32, None), ("side", (-620.0, 0.0, 26.0), 132, 400.0, 70.0, 28, None), ("jammed", (-800.0, 0.0, 34.0), 174, 690.0, 108.0, 32, None), ("mast", (-290.0, 30.0, 8.6), 150, 48.0, -4.6, 26, None)],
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


# ----------------------------------------------------------------------------- animation


def _curves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            if bag:
                out += list(bag.fcurves)
    return out


def _linear(idb, path=""):
    for fc in _curves(idb):
        if path in fc.data_path:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
            fc.update()


def val(S, name, pts, linear=False):
    """Key the Value node `name` through [(frame, value), ...]."""
    for sock in S["val"][name]:
        for f, v in pts:
            sock.default_value = v
            sock.keyframe_insert("default_value", frame=f)
        if linear:
            _linear(sock.id_data, f'nodes["{sock.node.name}"]')


def set_val(S, name, v):
    for sock in S["val"][name]:
        sock.default_value = v


def run(S, name, f0, f1, per_s=0.8, start=0.0):
    """Let a *_phase (or path_beat) node run steadily from f0 to f1, per_s ring spacings a second."""
    val(S, name, [(f0, start), (f1, start + per_s * (f1 - f0) / 30.0)], linear=True)


def _key(o, path, frame, value, index=-1):
    if index >= 0:
        getattr(o, path)[index] = value
    else:
        setattr(o, path, value)
    if frame is not None:
        o.keyframe_insert(path, frame=frame, index=index)


def cruise(S, f0, f1, speed=60.0, fan=3.3):
    """CRUISE: the clouds slide back past the airliner at `speed` m/s; the fans turn; the airliner breathes a little."""
    t = (f1 - f0) / 30.0
    x0 = S["clouds"].location.x
    _key(S["clouds"], "location", f0, x0, 0)
    _key(S["clouds"], "location", f1, x0 - speed * t, 0)
    _linear(S["clouds"])
    fans(S, f0, f1, fan)
    r = S["airliner"]["root"]
    for f in range(f0, f1 + 1, 6):
        s = f / 30.0
        r.rotation_euler = (math.radians(0.5) * math.sin(0.9 * s), -math.radians(1.6 + 0.15 * math.sin(0.7 * s)), 0)
        r.location.z = 0.10 * math.sin(1.1 * s)
        r.keyframe_insert("rotation_euler", frame=f)
        r.keyframe_insert("location", index=2, frame=f)


def fans(S, f0, f1, rps=3.3):
    for o in S["airliner"]["fans"]:
        _key(o, "rotation_euler", f0, 0.0, 0)
        _key(o, "rotation_euler", f1, 2 * math.pi * rps * (f1 - f0) / 30.0, 0)
        _linear(o)


def overfly(S, f0, f1, x0=-110.0, x1=60.0, y=340.0):
    """BEACON: the airliner crosses behind the site, from x0 to x1."""
    r = S["airliner"]["root"]
    for f, x in ((f0, x0), (f1, x1)):
        _key(r, "location", f, (x, y, AIRLINER_Z))
    _linear(r)


def spin(S, f0, f1, turns_per_s=0.25, start_deg=-60.0):
    """BEACON: the radar dish (and its beam) turns, clockwise seen from above."""
    d = S["dish"]
    a = math.radians(start_deg)
    _key(d, "rotation_euler", f0, a, 2)
    _key(d, "rotation_euler", f1, a - 2 * math.pi * turns_per_s * (f1 - f0) / 30.0, 2)
    _linear(d)


def land_place(S, s, frame=None):
    """The light plane s meters along its landing: s < 0 on the final, 0 = wheels touch at TOUCH, > 0 rolling out."""
    r = S["plane"]["root"]
    x = TOUCH[0] + s
    flare = 70.0
    if s >= 0:
        z, pitch = 0.0, math.radians(4.5) * math.exp(-s / 45.0)
    else:
        q = -s
        k = math.tan(GLIDE)
        z = k * q * q / (2 * flare) if q < flare else k * (q - flare / 2)
        pitch = math.radians(4.5) * max(0.0, 1 - q / flare) + math.radians(-1.5) * min(1.0, q / flare)
    _key(r, "location", frame, (x, TOUCH[1], z + 0.05 + 0.46 * math.sin(max(0.0, pitch))))
    _key(r, "rotation_euler", frame, (0.0, -pitch, 0.0))


def land(S, f0, f1, s0=-120.0, s1=60.0, step=2):
    """Fly the final and land: from s0 at f0 to s1 at f1 (steady; about 30 m/s is right: 1 m a frame)."""
    fr = sorted(set(list(range(f0, f1, step)) + [f1]))
    for f in fr:
        land_place(S, s0 + (s1 - s0) * (f - f0) / max(1, f1 - f0), f)
    _linear(S["plane"]["root"])


def circle_place(S, s, frame=None):
    """CLOUD: the light plane s meters along its path. s = -597..0 is one full left-hand circle (radius CIRCLE_R) round
    (0, 0); at s = 0 it is at (0, -CIRCLE_R) and leaves straight along +X, wings level after 60 m."""
    r = S["plane"]["root"]
    if s <= 0:
        a = s / CIRCLE_R
        p, yaw, bank = (CIRCLE_R * math.sin(a), -CIRCLE_R * math.cos(a), CIRCLE_Z), a, 1.0
    else:
        p, yaw, bank = (s, -CIRCLE_R, CIRCLE_Z + 0.05 * s), 0.0, 0.0
    t = min(1.0, max(0.0, (s + 45.0) / 90.0))
    bank = 1.0 - t * t * (3 - 2 * t)
    _key(r, "location", frame, p)
    _key(r, "rotation_euler", frame, (-math.radians(27) * bank, -math.radians(2.0), yaw))


def circle(S, f0, f1, s0=-240.0, s1=160.0, step=2):
    """CLOUD: the plane circles above the clouds and leaves (see circle_place)."""
    fr = sorted(set(list(range(f0, f1, step)) + [f1]))
    for f in fr:
        circle_place(S, s0 + (s1 - s0) * (f - f0) / max(1, f1 - f0), f)
    _linear(S["plane"]["root"])


def _gate_broken(i):
    rng = random.Random(40 + i)
    k = 0.55 + 0.45 * rng.random()
    return ((rng.uniform(-26, 26) * k, rng.choice((-1, 1)) * rng.uniform(16, 58) * k, rng.uniform(-10, 34) * k), (rng.uniform(-0.9, 0.9), rng.uniform(-0.5, 0.5), rng.uniform(-0.8, 0.8)))


def break_path(S, f0, f1, stagger=0.45, back=False):
    """APPROACH: the gates tumble out of line between f0 and f1, far ones last (back=True: they return). Key path_bad too."""
    n = len(S["gates"])
    dur = max(4, int(round((f1 - f0) * (1 - stagger))))
    for i, (o, home) in enumerate(S["gates"]):
        a = f0 + int(round((f1 - f0 - dur) * i / max(1, n - 1)))
        off, rot = _gate_broken(i)
        off = Vector(off)
        off.z = max(off.z, 13.0 - home.z)
        far, near = (home + off, rot), (home, (0.0, 0.0, 0.0))
        for f, (p, r) in ((a, far if back else near), (a + dur, near if back else far)):
            _key(o, "location", f, p)
            _key(o, "rotation_euler", f, r)


def mend_path(S, f0, f1, stagger=0.45):
    break_path(S, f0, f1, stagger, back=True)


def broken(S, on=True):
    """The gates' built position: in line, or already out of line (for a shot that starts that way)."""
    for i, (o, home) in enumerate(S["gates"]):
        off, rot = _gate_broken(i) if on else ((0, 0, 0), (0, 0, 0))
        off = Vector(off)
        if on:
            off.z = max(off.z, 13.0 - home.z)
        o.location, o.rotation_euler = home + off, rot


def mast_in(S, f0, f1, high=60.0):
    """APPROACH: the small beacon mast comes down from above the frame and stands at f1 (hidden high up before f0)."""
    m = S["mast"]
    _key(m, "location", f0, MAST_AT[2] + high, 2)
    _key(m, "location", f1, MAST_AT[2], 2)
    for fc in _curves(m):
        for k in fc.keyframe_points:
            k.interpolation, k.easing = "CUBIC", "EASE_OUT"
        fc.update()


def mast_away(S, away=True):
    """Leave the mast out of the picture (before it is installed)."""
    S["mast"].location.z = MAST_AT[2] - 400.0 if away else MAST_AT[2]


# ----------------------------------------------------------------------------- the country


def _nz(x, y, s, seed=0.0):
    return mnoise.noise(Vector((x / s, y / s, seed)))


def ground_z(x, y):
    """Flat round the airfield, long low hills beyond."""
    d = math.hypot(x * 0.72, y - 40)
    t = min(1.0, max(0.0, (d - 640.0) / 2600.0))
    t = t * t * (3 - 2 * t)
    return -0.02 + t * (70.0 + 95.0 * _nz(x, y, 1500.0, 3.3) + 30.0 * _nz(x, y, 480.0, 8.1)) + min(1.0, max(0.0, (d - 560) / 200)) * 1.2 * _nz(x, y, 90.0)


def _country(col, mat, n=200, reach=14000.0, z=ground_z, seed=0):
    ax = np.sinh(np.linspace(-1, 1, n) * 4.6) / math.sinh(4.6) * reach
    g = P.Geo()
    g.v = [(float(x), float(y), z(float(x), float(y))) for x in ax for y in ax]
    g.f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    g.m = [0] * len(g.f)
    return g.finish("country", col, [mat], smooth=True, recalc=False, angle=180)


def _trees(col, rows, woods=420, zf=ground_z, seed=9, keep=lambda x, y: True, wood_r=(900, 3400)):
    kinds = [Y.tree_mesh(f"tree_{i}", 20 + i, h, leaves=2600) for i, h in enumerate((9.5, 7.5, 11.5, 8.5))]
    rng = random.Random(seed)
    pts = []
    for x0, y0, x1, y1, step in rows:
        L = math.hypot(x1 - x0, y1 - y0)
        for i in range(int(L / step)):
            if _nz(i * 1.0, x0, 5.0, y0) < -0.24:
                continue
            t = (i + rng.uniform(-0.3, 0.3)) * step / L
            pts.append((x0 + (x1 - x0) * t + rng.gauss(0, 2.4), y0 + (y1 - y0) * t + rng.gauss(0, 2.4), 1.0))
    k = 0
    while k < woods:
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(*wood_r)
        cx, cy = d * math.cos(a), d * math.sin(a)
        if abs(cy) < 330 and abs(cx) < 2300:
            k += 1
            continue
        for _ in range(rng.randrange(5, 22)):
            pts.append((cx + rng.gauss(0, 26), cy + rng.gauss(0, 15), 1.15))
            k += 1
    for x, y, q in pts:
        if not keep(x, y):
            continue
        o = e2f.link(bpy.data.objects.new("tree", kinds[rng.randrange(4)]), col)
        s = q * rng.uniform(0.75, 1.3)
        o.location = (x, y, zf(x, y) - 0.2)
        o.scale = (s * rng.uniform(0.9, 1.25), s * rng.uniform(0.9, 1.25), s)
        o.rotation_euler = (0, 0, rng.uniform(0, 6.28))


FIELD_ROWS = [(-560, 214, 20, 222, 9), (150, 224, 560, 212, 9), (-600, -108, -90, -116, 10), (120, -118, 640, -110, 10), (-900, 420, 900, 450, 11), (-200, 240, -230, 420, 11), (330, 235, 350, 700, 12),
              (-1300, -330, 1300, -350, 12), (-700, -120, -760, -330, 11), (620, -120, 640, -330, 11), (-1500, 720, 1500, 760, 14), (560, 212, 900, 160, 10), (240, 160, 244, 215, 8)]


def _farms(col):
    rng = random.Random(3)
    spots = []
    for cx, cy, n in ((-420, 300, 3), (470, 330, 4), (-250, -230, 3), (820, -260, 4), (-1050, 520, 5), (1250, 520, 6), (1100, -480, 5)):
        for k in range(n):
            x, y = cx + rng.uniform(-45, 45), cy + rng.uniform(-22, 22)
            spots.append((x, y, ground_z(x, y), rng.uniform(-0.5, 0.5), rng.randrange(6)))
    import importlib.util
    spec = importlib.util.spec_from_file_location("titan_sea_parts", os.path.join(HERE, "..", "titan", "sea_parts.py"))
    SP = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(SP)
    _, mats = SP.houses(col, spots, "farm_houses")
    quiet = [(0.40, 0.39, 0.36), (0.36, 0.32, 0.24), (0.20, 0.23, 0.25), (0.46, 0.46, 0.44), (0.21, 0.235, 0.19), (0.24, 0.13, 0.095)]
    for m, c in zip(mats, quiet):
        for n in [n for n in m.node_tree.nodes if n.type == "MIX"]:
            a, b = [s for s in n.inputs if s.type == "RGBA"]
            if not a.is_linked:
                a.default_value, b.default_value = (*c, 1), (*[k * 0.6 for k in c], 1)
    for m in mats:
        Y.add_air(m)


def _grass(col, boxes, seed=5):
    """Rough grass near the ground cameras: boxes = [(x0, x1, y0, y1, count)], kept off everything paved."""
    rng = np.random.default_rng(seed)
    X = np.concatenate([rng.uniform(b[0], b[1], b[4]) for b in boxes])
    Y_ = np.concatenate([rng.uniform(b[2], b[3], b[4]) for b in boxes])
    rw = (np.abs(Y_) < RW_W + 0.25 + 0.3 * np.sin(X * 0.8)) & (np.abs(X) < RW_L + 13)
    ap = (X > 39.5) & (X < 236.5) & (Y_ > 69.5) & (Y_ < 132)
    tx = (X > 111 - 0) & (X < 125) & (Y_ > 0) & (Y_ < 72)
    fl = (X > 99) & (X < 137) & ((Y_ < 24) & (Y_ > 0) | (Y_ > 57) & (Y_ < 72))
    keep = ~(rw | ap | tx | fl)
    X, Y_ = X[keep], Y_[keep]
    Y.tufts(col, X, Y_, np.full(len(X), -0.03), "field_grass", seed, (0.07, 0.24), 8)


def _field(S, col, near=()):
    _country(col, A.mat_airfield())
    A.runway(col)
    _trees(col, FIELD_ROWS)
    _farms(col)
    A.hangar(col, "hangar_a", 78, 146)
    A.hangar(col, "hangar_b", 138, 146, color=(0.33, 0.38, 0.36), open_=0.22)
    A.clubhouse(col, 184, 134)
    A.tarmac_bits(col)
    S["sock"] = A.windsock(col, -96, 40)
    paints = [(0.42, 0.030, 0.022), (0.030, 0.085, 0.24), (0.060, 0.16, 0.075), (0.42, 0.030, 0.022), (0.030, 0.085, 0.24)]
    for i, c in enumerate(paints):
        A.light_plane(col, f"parked_{i}", c, (66 + 15.5 * i + (26 if i > 2 else 0), 84.0, 0.03), math.radians(-90 + (i % 3 - 1) * 4))
    if near:
        _grass(col, near)


def _collect(S):
    S["val"] = {}
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "VALUE" and n.name.split(".")[0] in NAMES:
                    S["val"].setdefault(n.name.split(".")[0], []).append(n.outputs[0])


NAMES = ("beacon_on", "beacon_phase", "radar_on", "radar_phase", "path_on", "path_bad", "path_beat", "jam_on", "jam_phase", "mast_on", "mast_phase")

GREEN, BLUE, RED = (0.20, 1.0, 0.62), (0.22, 0.70, 1.0), (1.0, 0.10, 0.02)


# ----------------------------------------------------------------------------- states


def build_airfield(state="SUN", scene=None):
    scene = scene or bpy.context.scene
    col = e2f.collection("airfield")
    S = {"col": col, "state": state, "scene": scene}
    scene.cycles.transparent_max_bounces = 24
    if state == "CRUISE":
        P.sky(scene, 21.0, 236, 0.056)
        S["airliner"] = A.airliner(col)
        S["airliner"]["root"].rotation_euler = (0, -math.radians(1.6), 0)
        scene.cycles.volume_bounces = 2
        S["clouds"] = A.cloud_deck(col, A.mat_cloud_volume(density=0.020, glow=0.06), base=-960.0, L=1250.0, H=640.0, seed=2.0, n=1000, reach=60000.0, grow=6.2, depth=300.0, rise=900.0, gain=1.7)
        A.haze_ring(col, "haze_near", 9000.0, 0.0, (0.60, 0.70, 0.84), 0.80, 0.14, up=0.02, down=0.06)
        A.haze_ring(col, "haze_far", 22000.0, 0.0, (0.66, 0.74, 0.85), 0.85, 0.65, up=0.03, down=0.05)
    elif state == "BEACON":
        P.sky(scene, 27.0, 222, 0.042, clouds=1.0, cover=0.40)
        zf = lambda x, y: ground_z(x * 2.6, y * 2.6) * 0.8
        _country(col, Y.mat_fields("beacon_ground", near=120.0), z=zf)
        _trees(col, [(-260, 150, 300, 175, 9), (-200, -170, 260, -190, 10), (170, 60, 190, 170, 9), (-190, 20, -215, 150, 9), (-500, 330, 600, 370, 11), (-800, 640, 900, 700, 13)], 260, zf, wood_r=(700, 2400))
        rng = np.random.default_rng(4)
        n = 90000
        x, y = np.concatenate([rng.uniform(-45, 80, n), rng.uniform(-20, 45, 40000)]), np.concatenate([rng.uniform(-75, 60, n), rng.uniform(-62, -8, 40000)])
        ok = (np.hypot(x, y) > 9.6) & ~((np.abs(x - RADAR_AT[0]) < 4) & (np.abs(y - RADAR_AT[1]) < 4)) & ~((np.abs(x - RADAR_AT[0] + 6.8) < 3.2) & (np.abs(y - RADAR_AT[1] - 1) < 2.6))
        Y.tufts(col, x[ok], y[ok], np.full(int(ok.sum()), -0.03), "site_grass", 5, (0.10, 0.34), 8)
        g = P.Geo()
        Y.rev(g, (0, 0, -0.10), (0, 0, 1), [(0, 9.8), (0.13, 9.7), (0.14, 0.0)], 72, 0)
        g.box((RADAR_AT[0] - 2.4, RADAR_AT[1] + 0.3, -0.02), (15.5, 9.5, 0.14), 0)
        g.finish("site_gravel", col, [Y.mat_gravel("site_gravel")])
        A.beacon(col)
        S["dish"] = A.radar(col, RADAR_AT)
        S["dish"].rotation_euler[2] = math.radians(-60)
        ring = A.mat_rings("beacon_rings", "beacon", GREEN, 150.0, 13.0, alpha=0.34, width=0.17, start=3.0)
        S["beacon_shell"] = A.cone_shell("beacon_signal", col, ring, 0.0, 120.0, 0.2, 92.0, 1.0)
        S["beacon_shell"].location = (0, 0, 9.0)
        beam = A.mat_rings("radar_beam", "radar", BLUE, 95.0, 9.0, alpha=0.38, start=3.0, width=0.22)
        A.fan_shell("radar_beam", col, beam, 95.0, 5.0, 38.0, S["dish"]).location = (0, 0, 2.7)
        S["airliner"] = A.airliner(col, at=(-20, 340, AIRLINER_Z))
    elif state in ("SUN", "APPROACH"):
        P.sky(scene, 33.0, 232, 0.050, clouds=1.0, cover=0.36)
        near = [(-420, -270, -50, 60, 120000), (20, 240, 30, 72, 70000)] if state == "SUN" else [(-360, -230, -30, 70, 110000)]
        _field(S, col, near)
        S["plane"] = A.light_plane(col, "flying_plane", (0.42, 0.030, 0.022), flying=True)
        land_place(S, -34.0)
        if state == "APPROACH":
            mat = A.mat_gate()
            me = A.gate_mesh("gate", mat, slope=SLOPE)
            S["gates"] = []
            for i, x in enumerate(GATE_X):
                home = Vector((x, 0.0, 9.0 + (-RW_L + 25 - x) * SLOPE))
                o = e2f.link(bpy.data.objects.new(f"gate_{i:02d}", me), col)
                o.location = home
                o.visible_shadow = False
                S["gates"].append((o, home))
            _key(S["plane"]["root"], "location", None, (-1275.0, 0.0, 9.0 + (-RW_L + 25 + 1275) * SLOPE - 1.2))
            jam = A.mat_rings("jam_rings", "jam", RED, 3000.0, 210.0, axis="H", alpha=0.48, start=60.0, width=0.10, strength=0.95)
            S["jam"] = A.cone_shell("jam_signal", col, jam, 0.0, 90.0, 5.0, 3000.0, 1.0, n=160, m=40)
            S["jam"].location = (-150.0, 950.0, 32.0)
            S["mast"] = A.small_mast(col)
            S["mast"].location = MAST_AT
            ring = A.mat_rings("mast_rings", "mast", GREEN, 85.0, 9.0, alpha=0.34, width=0.17, start=1.2)
            o = A.cone_shell("mast_signal", col, ring, 0.0, 60.0, 0.1, 62.0, 1.0, parent=S["mast"])
            o.location = (0, 0, 12.4)
    elif state == "CLOUD":
        P.sky(scene, 19.0, 240, 0.046)
        _field(S, col, [(-140, 20, -140, 30, 90000)])
        scene.cycles.volume_bounces = 2
        S["clouds"] = A.cloud_deck(col, A.mat_cloud_volume("overcast_volume", density=0.085, glow=0.07), base=TOPS_Z, L=330.0, H=120.0, seed=4.0, n=1000, reach=30000.0, grow=6.6, depth=70.0, rise=200.0, gain=1.5)
        A.haze_ring(col, "haze_near", 2600.0, 440.0, (0.62, 0.69, 0.79), 0.78, 0.22, up=0.02, down=0.09)
        A.haze_ring(col, "haze_far", 9000.0, 440.0, (0.66, 0.72, 0.80), 0.82, 0.60, up=0.13, down=0.05)
        S["ceiling"] = _ceiling(col)
        S["plane"] = A.light_plane(col, "flying_plane", (0.42, 0.030, 0.022), flying=True)
        circle_place(S, -60.0)
    else:
        raise ValueError(state)
    _collect(S)
    for k in S["val"]:
        if k in ("path_bad", "jam_on", "mast_on"):
            set_val(S, k, 0.0)
    if "mast" in S:
        mast_away(S)
    bpy.context.view_layer.update()
    return S


def _ceiling(col):
    """CLOUD: the underside of the overcast: a lit sheet with soft gray bellies, sagging a little; it lights the field."""
    mat = bpy.data.materials.new("overcast_ceiling")
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    co = e2f.object_coords(nd)
    a = nd.noise(0.0045, 7.0, 0.62, P._map(nd, co, (1.0, 1.5, 1.0)))
    b = nd.noise(0.02, 6.0, 0.6, co)
    t = nd.math("ADD", nd.math("MULTIPLY", a, 0.75), nd.math("MULTIPLY", b, 0.25))
    c = nd.mix(A.smooth(nd, t, 0.36, 0.64), e2f.rgba(0.30, 0.335, 0.385), e2f.rgba(0.72, 0.755, 0.80))
    k = nd.math("SUBTRACT", 1.0, nd.math("EXPONENT", nd.math("DIVIDE", Y.cam_dist(nd), -2600.0)))
    c = nd.mix(k, c, e2f.rgba(0.60, 0.65, 0.71))
    em = nd.new("ShaderNodeEmission")
    nd.l.new(c, em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.35
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    g = P.Geo()
    n = 60
    ax = np.sinh(np.linspace(-1, 1, n) * 4.0) / math.sinh(4.0) * 24000.0
    g.v = [(float(x), float(y), 10.0 * _nz(x, y, 240.0, 2.0) - 0.0006 * 0) for x in ax for y in ax]
    g.f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    g.m = [0] * len(g.f)
    o = g.finish("ceiling", col, [mat], smooth=True, recalc=False, angle=180)
    o.location.z = CEIL_Z
    return o


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "airfield.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "SUN"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_airfield(STATE, scene)
    for i, (name, *v) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", *v), i)
    if STATE == "APPROACH":                          # the stills: intact, intact, jammed and broken, repaired with the mast
        for i, (o, home) in enumerate(S["gates"]):
            for f, on in ((1, False), (2, True), (3, False)):
                broken(S, on)
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)
            _linear(o)
        val(S, "path_bad", [(1, 0.0), (2, 1.0), (3, 0.0)], linear=True)
        val(S, "path_beat", [(1, 0.0), (2, 3.3)], linear=True)
        val(S, "jam_on", [(1, 0.0), (2, 1.0), (3, 0.0)], linear=True)
        val(S, "mast_on", [(2, 0.0), (3, 1.0)], linear=True)
        _key(S["mast"], "location", 2, -400.0, 2)
        _key(S["mast"], "location", 3, 0.0, 2)
        _linear(S["mast"])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, [v[0] for v in views], "build %.0f s" % (time.time() - t0), "faces", sum(len(m.polygons) for m in bpy.data.meshes), "values", sorted(S["val"]))
