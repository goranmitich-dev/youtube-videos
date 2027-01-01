"""GPS Down (video 17), set PORT: a container terminal by day and at dusk, the waiting ships, the ship at sea and its bridge.
Meters. Everything is generic: no names, numbers, flags or people. Parts are in port_parts.py.

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/port.py -- out/gpsdown/r3d/sets/port/DAY.blend --state DAY [--marks | --motion]
  bash blender/gpsdown/podrender.sh out/gpsdown/r3d/sets/port/DAY.blend out/gpsdown/r3d/sets/port/DAY 0,1,2,3,4,5 50 24
  (--marks: position ticks and rings on, two cranes red and two amber)

  import port as PT
  S = PT.build_port(state="DAY", scene=None, focus=None, clip=False, quality=1.0)      # one state to a scene; no cameras
  cam = seq.shot_cam(scene, shot, PT.view_pose("DAY", "high"), push=0.05, clip=PT.CLIP)  # always clip=PT.CLIP: the horizon is far
  PT.camera(name, target, az, dist, height, lens, fstop) -> an e2f.Rig with this set's clip range
  focus   (x, y) where the water's mesh is finest: put it in the foreground of a camera low over the water
  clip    True: the clipboard is there from the start (otherwise it is hidden until show_clip())

Places. Sea level z = 0; quay and yard ground z = Q = 3. The quay's edge is y = 0, water is -Y, land +Y; ships' bows point +X.
  az in views: 0 = camera on +X, 90 = on the water side, -90 = on the land side. The sun stands at -X -Y, 38 degrees up:
  the good sides to look from are -X (az 100..180 over the water, -180..-120 over the land).
  Quay cranes at x = CRANE_X (-66, -22.2, 21.6, 65.4), y 4..28; boom z 47 from y -43 to 49, beacon z 75, lamp bars z 17.6, ring z 24, r 17.
  Ship alongside: x -114..116, y -34..-2, deck z 10, containers up to z 24.5, bridge x -89..-76, roof z 38.7, mast z 48.
  Yard: blocks of 6 x 6 stacks centered on BLOCK_X x BLOCK_Y (y 57..235), stack tops z 3..11 (DAY), 11..16 (DAY4, DUSK); masts z 34.
  Clipboard: at (-1.93, 128.4), z 10.8 (DAY), on the third tier of its stack, facing -X +Y.
  Waiting ships (DAY4, DUSK): S["queue"], seven, from (40, -420) out to (1330, -3300).
  SEA: ship at the origin, heading +X. Bridge deck z 35.3, x -87..-77.6, y -11..11: chart table (-84.1, -0.35), compass (-81.6, 1.25),
  radar (-80.2, -0.6, z 36.7). It does not roll; the water moves by itself.

States and views (VIEWS)
  DAY     water  high  crane  yard  four  clip        shots 88, 89, 91, 181
  DAY4    queue  offshore  water                      shot 130
  DUSK    queue  offshore  calm                       shot 154 (DAY4 at dusk, yard lamps lit)
  SEA     side  bow  bridge  helm                     shot 87

S: "col" "state" "scene" "sea" "waves" "water_mat" "air" "fade" (S["fade"](mat) gives a chapter's own material the set's haze);
  "cranes" 4 x {"root" "trolley" "spreader" "ropes" "box" "x" "phase"}; "gantries" 9 x the same; "trucks": 4 waiting under the cranes, then
  12 driving, {"tractor" "trailer" "loop"}; "ticks_mat"; "ring_mats" [4]; "clip" (root) "clip_z"; "queue" [roots]; "ship" (root);
  SEA: "radar_mat", "compass" (empty: turn rotation_euler[2]), "dividers".

Animation. Only the water runs by itself. Call each once for a scene's whole frame range; calls go on from where the last one ended:
  run_cranes(S, first, last, pace=1.0, cranes=None, cycle=20.0)      pace: 1 full, 0.5 half, 0 stopped, or [(frame, factor), ...]
      (each change eases over 12 frames); cranes None = all, or a list of 0..3, west to east.
      Shot 89: run_cranes(S, a, b, [(a, 1), (f, 0)], [1, 2]); run_cranes(S, a, b, [(a, 1), (g, 0.4)], [0, 3])
      A crane carries one box from ship to truck and back again, so nothing pops.
  run_trucks(S, first, last, pace=1.0, speed=7.0)      run_gantries(S, first, last, pace=1.0, cycle=26.0)
  set_lamp(S, crane, "off"|"green"|"amber"|"red", frame=None, dur=3)      crane 0..3 or None = all. All are green when built.
      Value nodes "lamp" (0..1) and "hue" (0 green, 1 amber, 2 red) in materials crane_lamp_<i> and crane_halo_<i>
  ticks(S, v, frame=None)       a marker over every stack, 0..1, one after another; Value node "ticks" in material port_ticks (built at 0)
  rings(S, v, frame=None, crane=None)       a ring round each crane, 0..1; Value node "ring" in materials port_ring_<i> (built at 0)
      Key two values for a change: ticks(S, 0, f); ticks(S, 1, f + 24)
  show_clip(S, frame, dur=10)       the clipboard comes down onto its stack
  sweep(S, first, last, seconds=2.6)        SEA: the radar turns; Value nodes "sweep" (turns) and "power" in material radar_screen
  Also: Value node "lamps" (yard lamps, 0..1) in material yard_lamps; "lit" (ships' windows, 0..1) in material ship_ports.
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
import port_parts as PP  # noqa: E402
from port_parts import M, P, SP, Y, e2f  # noqa: E402

Q = 3.0                                        # the quay's top and the yard's ground, over the sea
CRANE_X = (-66.0, -22.2, 21.6, 65.4)           # over bays 0, 3, 6, 9 of the ship
CRANE_Y = 16.0
SHIP_Y = -18.4
BLOCK_X = (-184.0, -92.0, 0.0, 92.0, 184.0)
BLOCK_Y = (66.0, 98.0, 130.0, 162.0, 194.0, 226.0)
BAYS, ROWS, BAY = 6, 6, 13.0
CLIP_SLOT = (2, 2, 2, 2)                       # block x index, block y index, bay, row of the clipboard's stack
CLIP_AT = (-1.93, 128.4)
CLIP = (0.05, 30000.0)
SUN = (38.0, 218.0)


def _look(cam, target, lens=30, fstop=None):
    dx, dy = cam[0] - target[0], cam[1] - target[1]
    return (tuple(target), round(math.degrees(math.atan2(-dy, dx)), 2), round(math.hypot(dx, dy), 3), round(cam[2] - target[2], 3), lens, fstop)


# state: [(name, target, az, dist, height, lens, fstop)]
VIEWS = {
    "DAY": [("water", *_look((-158, -182, 6.5), (4, -4, 29), 28)),
            ("high", *_look((-205, 285, 128), (20, 40, 18), 29)),
            ("crane", *_look((-43, 57.5, 5.5), (-19.5, 4, 29), 22)),
            ("yard", *_look((-88, 214, 27), (4, 60, 21), 30)),
            ("four", *_look((-168, 74, 40), (2, 8, 38), 30)),
            ("clip", *_look((-2.95, 129.56, 11.30), (-1.35, 127.80, 11.21), 27, 9.0))],
    "DAY4": [("queue", *_look((-235, 330, 140), (95, -250, 38), 30)),
             ("offshore", *_look((-260, -160, 30), (383, -926, 34), 35)),
             ("water", *_look((-158, -182, 6.5), (4, -4, 29), 28))],
    "DUSK": [("queue", *_look((-235, 330, 140), (95, -250, 38), 30)),
             ("offshore", *_look((-260, -160, 30), (383, -926, 34), 35)),
             ("calm", *_look((-150, -50, 11), (330, -900, 60), 32))],
    "SEA": [("side", *_look((62, -232, 17), (0, 0, 21), 30)),
            ("bow", *_look((232, -112, 9), (52, -4, 20), 32)),
            ("bridge", *_look((-89.7, 1.75, 37.35), (-81.4, -0.25, 36.72), 28)),
            ("helm", *_look((-86.35, 0.95, 37.62), (-81.0, -0.10, 36.24), 23))],
}
STATES = list(VIEWS)


def view_pose(state, name=None):
    """A view of the table as a seq.pose() dict."""
    v = next(x for x in VIEWS[state] if name in (None, x[0]))
    return dict(zip(("target", "az", "dist", "height", "lens", "fstop"), v[1:]))


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8.0)
    d = rig.cam.data
    d.clip_start, d.clip_end = CLIP
    d.dof.use_dof = fstop is not None
    rig.pose(0, target, az, dist, height)
    return rig


# ----------------------------------------------------------------------------- sky, sun, water

C = lambda r, g, b: (r, g, b, 1)
DAY_SKY = dict(stops=[(0.0, C(0.62, 0.74, 0.84)), (0.05, C(0.50, 0.65, 0.80)), (0.22, C(0.24, 0.42, 0.66)), (1.0, C(0.075, 0.17, 0.38))], sun=SUN, glow=(0.10, 0.09, 0.07), glow_pow=4.0,
               halo=(0.8, 0.75, 0.6), halo_pow=80.0, cloud=0.85, cover=0.43, lit=(0.92, 0.91, 0.89), dark=(0.42, 0.48, 0.56), soft=0.12, cloud_scale=1.1, stretch=(0.8, 1.3))
DUSK_SKY = dict(stops=[(0.0, C(0.40, 0.215, 0.135)), (0.05, C(0.34, 0.205, 0.160)), (0.14, C(0.175, 0.150, 0.185)), (0.35, C(0.075, 0.092, 0.155)), (1.0, C(0.026, 0.038, 0.085))], sun=(1.0, -66),
                glow=(0.42, 0.17, 0.045), glow_pow=9.0, cloud=0.65, cover=0.45, lit=(0.34, 0.165, 0.13), dark=(0.070, 0.070, 0.105), soft=0.16, cloud_scale=0.7, stretch=(0.5, 2.0))
HARBOR = [dict(size=150, height=0.22, wind=8.0, chop=0.7, min=2.0, dir=40, align=0.4, seed=5, res=15, fade=(350.0, 1500.0)),
          dict(size=37, height=0.10, wind=4.0, chop=0.9, min=0.10, dir=10, align=0.2, seed=11, res=16, fade=(60.0, 240.0))]
OPEN = [dict(size=230, height=0.85, wind=12.0, chop=1.0, min=2.5, dir=30, align=0.6, seed=3, res=17, fade=(400.0, 1600.0)),
        dict(size=47, height=0.45, wind=6.0, chop=1.0, min=0.12, dir=10, align=0.3, seed=8, res=16, fade=(70.0, 280.0))]


def _sun(col, el, az, e, color, angle):
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.color, li.angle = e, color, math.radians(angle)
    o = bpy.data.objects.new("sun", li)
    o.rotation_euler = Vector(SP.sun_vector(el, az)).to_track_quat("Z", "Y").to_euler()
    return e2f.link(o, col)


def _run_water(S, start=20.0):
    """Waves and ripples in real time, for ever."""
    def steady(idb, path):
        ad = idb.animation_data
        for layer in ad.action.layers:
            for strip in layer.strips:
                bag = strip.channelbag(ad.action_slot)
                for fc in (bag.fcurves if bag else []):
                    if path in fc.data_path:
                        fc.extrapolation = "LINEAR"
                        for k in fc.keyframe_points:
                            k.interpolation = "LINEAR"
                        fc.update()
    for md in S["waves"]:
        for f in (0, 3000):
            md.time = start + f / 30.0
            md.keyframe_insert("time", frame=f)
    steady(S["sea"], "time")
    for tree, sock in SP.CLOCKS:
        for f in (0, 3000):
            sock.default_value = start + f / 30.0
            sock.keyframe_insert("default_value", frame=f)
        steady(tree, '"clock"')


# ----------------------------------------------------------------------------- land


def _shore(x):
    """The coast's y: the straight quay for |x| < 440, a loose natural line beyond."""
    a = max(0.0, abs(x) - 440.0)
    k = min(1.0, a / 500.0)
    return 6.0 + 55.0 * min(1.0, a / 60.0) + k * (260.0 * mnoise.noise(Vector((x / 900.0, 3.3, 0))) + 60.0 * mnoise.noise(Vector((x / 210.0, 8.1, 0))) + 0.10 * a)


def _ground(x, y):
    d = y - _shore(x)
    if abs(x) < 470 and y < 420:
        return Q - 0.25 if d > 0 else -4.0
    h = min(Q - 0.2, -4.0 + d * 0.16)
    t = min(1.0, max(0.0, (d - 520.0) / 2200.0))
    return h + 85.0 * t * t * (3 - 2 * t) * (0.8 + 0.8 * mnoise.noise(Vector((x / 900.0, y / 900.0, 1.0))) + 0.25 * mnoise.noise(Vector((x / 260.0, y / 260.0, 5.0))))


def _mat_land():
    mat, nd, b = e2f.material("land", Roughness=0.95)
    co = e2f.object_coords(nd)
    a, n = nd.noise(0.004, 8.0, 0.62, co), nd.noise(0.045, 7.0, 0.7, co)
    c = nd.ramp(a, [(0.35, e2f.rgba(0.040, 0.058, 0.026)), (0.5, e2f.rgba(0.075, 0.088, 0.040)), (0.65, e2f.rgba(0.120, 0.112, 0.066))])
    c = nd.mix(nd.math("MULTIPLY", SP.smooth(nd, n, 0.45, 0.65), 0.65), c, e2f.rgba(0.022, 0.034, 0.017))
    z = P._sep(nd, nd.new("ShaderNodeNewGeometry").outputs["Position"])["Z"]
    c = nd.mix(SP.smooth(nd, z, 1.9, 0.9), c, e2f.rgba(0.19, 0.165, 0.125))
    nd.set(b, "Base Color", c)
    return mat


def _land(col):
    u = np.linspace(-1, 1, 200)
    xs = np.sinh(u * 4.0) / math.sinh(4.0) * 9000.0
    v = np.linspace(0, 1, 90)
    g = P.Geo()
    for x in xs:
        s = _shore(float(x)) - 30.0
        for t in v:
            y = s + 9000.0 * (math.sinh(t * 6.0) / math.sinh(6.0))
            g.v.append((float(x), float(y), _ground(float(x), float(y))))
    m = len(v)
    g.f = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(xs) - 1) for j in range(m - 1)]
    g.m = [0] * len(g.f)
    g.finish("land", col, [_mat_land()], smooth=True, recalc=False, angle=180)
    rng = random.Random(12)
    kinds = [Y.tree_mesh(f"port_tree_{i}", 40 + i, h) for i, h in enumerate((9.0, 12.0, 7.5))]
    for i in range(420):
        x = rng.uniform(-1500, 1500)
        y = rng.uniform(395, 560) if abs(x) < 500 else _shore(x) + rng.uniform(45, 420)
        if mnoise.noise(Vector((x / 120.0, y / 120.0, 2.0))) < -0.12:
            continue
        o = e2f.link(bpy.data.objects.new("port_tree", kinds[i % 3]), col)
        o.location = (x, y, _ground(x, y) - 0.1)
        s = rng.uniform(0.8, 1.4)
        o.scale = (s * 1.15, s * 1.15, s)
        o.rotation_euler = (0, 0, rng.uniform(0, 6.28))


def _pavement(col):
    g = P.Geo()                       # 0 concrete, 1 asphalt, 2 wall, 3 rubber, 4 yellow line, 5 white line, 6 rail, 7 dark
    g.quad((-440, 0, 0), (440, 0, 0), (440, 54, 0), (-440, 54, 0), 0)
    g.quad((-440, 54, 0), (440, 54, 0), (440, 400, 0), (-440, 400, 0), 1)
    g.quad((-440, 0, -8), (440, 0, -8), (440, 0, 0), (-440, 0, 0), 2)
    for sx in (-1, 1):
        g.quad((sx * 440, 0, -8), (sx * 440, 400, -8), (sx * 440, 400, 0), (sx * 440, 0, 0), 2)
    g.box((0, 0.35, 0.10), (880, 0.7, 0.20), 4)
    for i in range(-36, 37):
        x = i * 12.0 + 3
        g.tube((x, -0.55, -0.4), (x, -0.55, -2.9), 0.55, 3, 14)
        g.box((x, -0.10, -1.6), (1.6, 0.25, 3.0), 7)
    for i in range(-21, 22):
        x = i * 20.0 + 9
        g.tube((x, 1.4, 0), (x, 1.4, 0.42), 0.20, 7, 14, r2=0.16)
        g.box((x, 1.4, 0.48), (0.62, 0.30, 0.16), 7)
    for y in (CRANE_Y - 12, CRANE_Y + 12):
        g.box((0, y, 0.006), (860, 0.9, 0.016), 7)
        g.box((0, y, 0.03), (860, 0.11, 0.06), 6)
        for s in (-1, 1):
            for i in range(-107, 107):
                g.box((i * 4.0, y + s * 1.7, 0.012), (2.4, 0.22, 0.012), 4)
    for y in (12.6, 19.4, 33.2, 38.9, 45.2, 51.0):                     # truck lanes on the apron
        for i in range(-85, 86):
            g.box((i * 5.0, y, 0.012), (3.0, 0.14, 0.012), 5)
    for by in BLOCK_Y:
        for bx in BLOCK_X:
            for k in range(BAYS + 1):
                x = bx + (k - BAYS / 2) * BAY
                g.box((x, by, 0.012), (0.12, ROWS * PP.ROW, 0.012), 5)
            for j in range(ROWS + 1):
                g.box((bx, by + (j - ROWS / 2) * PP.ROW, 0.013), (BAYS * BAY, 0.10, 0.012), 5)
            for y in (-10.6, 13.4):                                     # the gantries' wheel tracks
                for s in (-1, 1):
                    g.box((bx, by + y + s * 0.75, 0.012), (BAYS * BAY + 6, 0.13, 0.012), 4)
    for sx in (-1, 1):                                                  # the cross roads
        for i in range(8, 40):
            g.box((sx * 138.0, i * 6.5, 0.012), (0.14, 3.4, 0.012), 5)
    wall = P.mat_pad_concrete("quay_wall", joint=12.0, tone=0.17)
    o = g.finish("pavement", col, [M("conc"), M("asph"), wall, M("rubber"), M("lyellow"), M("lwhite"), M("steel"), M("dark")], smooth=True, angle=30)
    o.location.z = Q


def _sheds(col):
    rng = random.Random(3)
    cs = [(0.42, 0.43, 0.42), (0.20, 0.25, 0.29), (0.35, 0.31, 0.24), (0.27, 0.29, 0.28)]
    ms = [P.mat_siding(f"shed_{i}", c) for i, c in enumerate(cs)] + [M("galv"), M("dark")]
    g = P.Geo()
    x = -420.0
    while x < 400:
        w, d, h = rng.uniform(50, 95), rng.uniform(38, 60), rng.uniform(9, 15)
        y = 300 + d / 2 + rng.uniform(0, 14)
        g.box((x + w / 2, y, h / 2), (w, d, h), rng.randrange(4))
        g.add([(x - 0.6, y - d / 2 - 0.6, h), (x + w + 0.6, y - d / 2 - 0.6, h), (x + w + 0.6, y + d / 2 + 0.6, h), (x - 0.6, y + d / 2 + 0.6, h), (x - 0.6, y, h + 4), (x + w + 0.6, y, h + 4)],
              [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)], 4)
        for i in range(int(w / 9)):
            g.box((x + 5 + i * 9, y - d / 2 - 0.05, 2.4), (4.4, 0.15, 4.6), 5)
        x += w + rng.uniform(14, 30)
    o = g.finish("sheds", col, ms)
    o.location.z = Q


# ----------------------------------------------------------------------------- the yard


def _heights(tall):
    rng = random.Random(1707)
    out = []
    for iy, by in enumerate(BLOCK_Y):
        for ix, bx in enumerate(BLOCK_X):
            lean = rng.random()
            for k in range(BAYS):
                for j in range(ROWS):
                    r = rng.random()
                    if tall:
                        h = 5 if r < 0.52 else 4 if r < 0.90 else 3
                    else:
                        r = r * 0.8 + lean * 0.2
                        h = 0 if r < 0.17 else 1 if r < 0.36 else 2 if r < 0.68 else 3
                    slot = (ix, iy, k, j)
                    if slot == CLIP_SLOT:
                        h = 3 if not tall else 5
                    elif not tall and (ix, iy) == CLIP_SLOT[:2] and k >= CLIP_SLOT[2] - 1:
                        h = min(h, 2)
                    out.append((bx + (k - (BAYS - 1) / 2) * BAY, by + (j - (ROWS - 1) / 2) * PP.ROW, h, slot))
    return out


def _yard(S, col, src40, src20, tall):
    rng = random.Random(77)
    a40, a20 = [], []
    g = P.Geo()
    for x, y, h, _ in _heights(tall):
        if not h:
            continue
        PP.stack_items(rng, x, y, Q + 0.02, h, a40, a20)
        z = Q + h * PP.TIER + 0.9                                 # a slim marker, point down, over the stack
        r = 0.62
        vs = [(x, y, z)] + [(x + r * c, y + r * s, z + 1.4) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))] + [(x, y, z + 2.0)]
        g.add(vs, [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)], 0)
    PP.boxes("yard_boxes40", col, src40, a40)
    PP.boxes("yard_boxes20", col, src20, a20)
    S["ticks_mat"] = PP.signal_mat("port_ticks", "ticks", stagger=True)
    t = g.finish("port_ticks", col, [S["ticks_mat"]], recalc=False, shadow=False)
    t.visible_diffuse = t.visible_glossy = False


MASTS = [(x, y) for y in (53.0, 84.6, 148.6, 212.6) for x in (-138.0 + 8, -46.0, 46.0, 138.0 - 8)] + [(x, 53.0) for x in (-230.0, 230.0)]


def _masts(S, col, lit):
    g = P.Geo()
    for x, y in MASTS:
        g.tube((x, y, 0), (x, y, 31), 0.36, 0, 12, r2=0.17)
        g.box((x, y, 0.45), (1.3, 1.3, 0.9), 1)
        g.ring((x, y), 1.5, 1.62, 30.6, 30.75, 0, 20)
        for k in range(6):
            a = math.pi / 3 * k
            c, s = math.cos(a), math.sin(a)
            g.beam((x, y, 30.7), (x + 1.55 * c, y + 1.55 * s, 30.7), 0.08, 0)
            g.box((x + 1.8 * c, y + 1.8 * s, 30.5), (0.75, 0.55, 0.24), 2, a)
            g.box((x + 1.8 * c, y + 1.8 * s, 30.36), (0.62, 0.42, 0.05), 3, a)
    o = g.finish("masts", col, [M("galv"), M("conc"), M("dark"), M("lamps")], smooth=True, angle=35)
    o.location.z = Q
    if lit:
        e2f.Nodes  # the glow itself is emission; a few wide lamps carry the light to the ground
        M("lamps").node_tree.nodes["lamps"].outputs[0].default_value = 1.0
        for x, y in ((-92, 60), (0, 60), (92, 60), (-92, 125), (0, 125), (92, 125), (-46, 190), (60, 190), (-44, 14), (44, 14)):
            P.spot(f"yard_light_{x}_{y}", (x, y, 40), (x, y, 0), 60000, 118, 0.9, (1.0, 0.66, 0.36), col, radius=1.0)


# ----------------------------------------------------------------------------- things that move


def _smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _cycle(u, ship, quay, carry):
    """One out-and-back of a hoist: lift at `ship`, set down at `quay`, then the same way back, so its box never pops.
    ship, quay = (y, z of the box's underside); returns (trolley y, spreader z, box (y, z))."""
    w = u % 1.0
    first, h = w < 0.5, (w % 0.5) * 2
    a, b = (ship, quay) if first else (quay, ship)
    ga, gb = a[1] + PP.CH, b[1] + PP.CH
    z = carry - (carry - ga) * (_smooth(0, 0.16, h) * 0 + 1 - _smooth(0.07, 0.36, h)) - (carry - gb) * _smooth(0.64, 0.93, h)
    y = a[0] + (b[0] - a[0]) * _smooth(0.24, 0.76, h)
    return y, z, (y, z - PP.CH)


def _pose_crane(c, frame=None):
    y, z, b = _cycle(c["phase"], c["ship"], c["quay"], 33.5)
    PP.hoist(c, y, z, frame)
    c["box"].location = (0, b[0], b[1])
    if frame is not None:
        c["box"].keyframe_insert("location", frame=frame)


def _pace_at(pace, f):
    if not isinstance(pace, (list, tuple)):
        return float(pace)
    v = pace[0][1]
    for g, k in pace[1:]:
        v += (k - v) * _smooth(g, g + 12, f)
    return v


def _run(items, pose, first, last, pace, rate, step=2):
    for it in items:
        for f in range(first, last + 1):
            if (f - first) % step == 0 or f == last:
                pose(it, f)
            it["phase"] += _pace_at(pace, f) * rate / 30.0


def run_cranes(S, first, last, pace=1.0, cranes=None, cycle=20.0):
    """Work the quay cranes on frames first..last. pace: 1 full, 0.5 half, 0 stopped, or [(frame, factor), ...] (each
    change eases over 12 frames). cycle = seconds from ship to truck and back at full pace."""
    _run([c for i, c in enumerate(S["cranes"]) if cranes is None or i in cranes], _pose_crane, first, last, pace, 1.0 / cycle)


def _path(loop, s):
    """Point on a rounded rectangle (x0, x1, y0, y1, corner radius), clockwise seen from above."""
    x0, x1, y0, y1, r = loop
    w, h, q = x1 - x0 - 2 * r, y1 - y0 - 2 * r, math.pi * r / 2
    s %= 2 * (w + h) + 4 * q
    for (px, py), (dx, dy), L, (cx, cy) in (((x0 + r, y1), (1, 0), w, (x1 - r, y1 - r)), ((x1, y1 - r), (0, -1), h, (x1 - r, y0 + r)),
                                            ((x1 - r, y0), (-1, 0), w, (x0 + r, y0 + r)), ((x0, y0 + r), (0, 1), h, (x0 + r, y1 - r))):
        if s < L:
            return Vector((px + dx * s, py + dy * s, Q))
        s -= L
        if s < q:
            a = math.atan2(dx, -dy) - s / r               # from the outward normal, turning right
            return Vector((cx + r * math.cos(a), cy + r * math.sin(a), Q))
        s -= q
    return Vector((x0 + r, y1, Q))


def _yaw(v, prev):
    a = math.atan2(v.y, v.x)
    while prev is not None and a - prev > math.pi:
        a -= 2 * math.pi
    while prev is not None and a - prev < -math.pi:
        a += 2 * math.pi
    return a


def _pose_truck(t, frame=None):
    s = t["phase"]
    p, nose, tail = _path(t["loop"], s), _path(t["loop"], s + 2.75), _path(t["loop"], s - 9.5)
    t["yaw"] = _yaw(nose - p, t.get("yaw"))
    t["yaw2"] = _yaw(p - tail, t.get("yaw2"))
    t["tractor"].location = t["trailer"].location = p
    t["tractor"].rotation_euler.z, t["trailer"].rotation_euler.z = t["yaw"], t["yaw2"]
    if frame is not None:
        for o in (t["tractor"], t["trailer"]):
            o.keyframe_insert("location", frame=frame)
            o.keyframe_insert("rotation_euler", index=2, frame=frame)


def run_trucks(S, first, last, pace=1.0, speed=7.0):
    """Drive the yard trucks round their loops (speed in m/s at full pace)."""
    _run([t for t in S["trucks"] if t.get("loop")], _pose_truck, first, last, pace, speed)


def _pose_gantry(g, frame=None):
    y, z, b = _cycle(g["phase"], (-4.35, 5.2), (11.1, 1.44), 16.6)
    PP.hoist(g, y, z, frame)
    g["box"].location = (0, b[0], b[1])
    if frame is not None:
        g["box"].keyframe_insert("location", frame=frame)


def run_gantries(S, first, last, pace=1.0, cycle=26.0):
    """Work the yard gantries: from a stack to the truck lane beside it and back."""
    _run(S["gantries"], _pose_gantry, first, last, pace, 1.0 / cycle)


# ----------------------------------------------------------------------------- lamps, marks, clipboard, radar


def _set(sock, v, frame=None):
    sock.default_value = v
    if frame is not None:
        sock.keyframe_insert("default_value", frame=frame)


HUES = {"green": 0.0, "amber": 1.0, "red": 2.0}


def set_lamp(S, crane, color, frame=None, dur=3):
    """A crane's status lamp (the beacon on top and the light bars on both faces of the portal): "off", "green", "amber"
    or "red". With a frame it changes there, over `dur` frames, from whatever was set before. crane None = all four."""
    for i, c in enumerate(S["cranes"]):
        if crane not in (None, i):
            continue
        old = c.get("lamp_state", (0.0, 0.0))
        new = (0.0, old[1]) if color == "off" else (1.0, HUES[color])
        if color != "off" and old[0] == 0.0:
            old = (0.0, new[1])
        for m in c["lamp"]:
            for name, a, b in (("lamp", old[0], new[0]), ("hue", old[1], new[1])):
                s = m.node_tree.nodes[name].outputs[0]
                if frame is not None:
                    _set(s, a, frame)
                    _set(s, b, frame + dur)
                else:
                    _set(s, b)
        c["lamp_state"] = new


def ticks(S, v, frame=None):
    """The position ticks over the stacks: 0 off .. 1 all on (they come on one after another)."""
    _set(S["ticks_mat"].node_tree.nodes["ticks"].outputs[0], v, frame)


def rings(S, v, frame=None, crane=None):
    """The position ring round each crane, 0..1."""
    for i, m in enumerate(S["ring_mats"]):
        if crane in (None, i):
            _set(m.node_tree.nodes["ring"].outputs[0], v, frame)


def show_clip(S, frame, dur=10):
    """The clipboard comes down onto its stack at `frame` (hidden before)."""
    r = S["clip"]
    e2f.visible(r, frame, None)
    z = S["clip_z"]
    e2f.key(r, "location", frame, z + 1.35, 2)
    e2f.key(r, "location", frame + dur, z, 2)


def sweep(S, first, last, seconds=2.6, start=0.12):
    """SEA: turn the radar's sweep steadily, one turn in `seconds`."""
    s = S["radar_mat"].node_tree.nodes["sweep"].outputs[0]
    _set(s, start, first)
    _set(s, start + (last - first) / 30.0 / seconds, last)
    ad = S["radar_mat"].node_tree.animation_data
    for layer in ad.action.layers:
        for strip in layer.strips:
            for fc in strip.channelbag(ad.action_slot).fcurves:
                if '"sweep"' in fc.data_path:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
                    fc.update()


# ----------------------------------------------------------------------------- the builds


def _sources(col):
    a, b = PP.box_mesh("box40", col), PP.box_mesh("box20", col, 6.06)
    for o in (a, b):
        o.hide_render = o.hide_viewport = True
    return a, b


def _ship_heights(k, j, n):
    """At the quay: three tiers where the cranes work (the fourth box of that slot is the crane's own)."""
    if k in (0, 3, 6, 9):
        m = n // 2 + (0, 1, -2, 0)[k // 3]
        if abs(j - m) <= 1:
            return 3
    return None


def _terminal(S, col, tall, dusk, clip):
    src40, src20 = _sources(col)
    _land(col)
    _pavement(col)
    _sheds(col)
    _yard(S, col, src40, src20, tall)
    _masts(S, col, dusk)
    sh = PP.ship(col, src40, src20, heights=_ship_heights)
    sh["root"].location = (0, SHIP_Y, 0)
    S["ship"] = sh["root"]
    # quay cranes, each over its bay, a truck waiting under it
    parts, tm = PP.crane_meshes(col), PP.truck_meshes(col)
    solid = [PP.box_mesh(f"solid_box_{i}", col, material=PP.mat_box(f"container_{i}", PP.TINTS[i])) for i in (1, 0, 5, 2)]
    S["cranes"], S["trucks"], S["gantries"] = [], [], []
    for i, x in enumerate(CRANE_X):
        c = PP.crane(i, col, parts, (x, CRANE_Y, Q))
        rows = PP.ship_rows(PP.SHIP["bays"][3 * i])
        y = rows[len(rows) // 2 + (0, 1, -2, 0)[i]] + SHIP_Y - CRANE_Y
        c["ship"], c["quay"] = (y, PP.SHIP["stow"] + 3 * PP.TIER - Q), (0.0, PP.BED_Z)
        c["box"] = PP._dup(solid[i], f"crane_{i}_box", col, c["root"])
        c["phase"] = (0.17, 0.36, 0.68, 0.29)[i]
        _pose_crane(c)
        S["cranes"].append(c)
        t = PP.truck(f"wait_{i}", col, tm)
        t["tractor"].location = t["trailer"].location = (x - PP.BED_X, CRANE_Y, Q)
        S["trucks"].append(t)
    S["ring_mats"] = [c["ring"] for c in S["cranes"]]
    gm = PP.gantry_meshes(col)
    for i, (ix, iy, k) in enumerate(((1, 0, 1), (3, 0, 4), (2, 1, 0), (1, 2, 4), (3, 2, 1), (1, 4, 2), (2, 4, 4), (4, 1, 2), (0, 1, 3))):
        g = PP.gantry(i, col, gm, parts, (BLOCK_X[ix] + (k - 2.5) * BAY, BLOCK_Y[iy], Q))
        g["box"] = PP._dup(solid[i % 4], f"gantry_{i}_box", col, g["root"])
        g["phase"] = (0.22, 0.62, 0.30, 0.71, 0.18, 0.40, 0.8, 0.27, 0.66)[i]
        _pose_gantry(g)
        S["gantries"].append(g)
    n = 0
    for loop, ss in (((-138, 138, 36, 48, 5.5), (40, 190, 330, 500)), ((-138, 138, 77.1, 109.1, 7), (60, 260, 420)), ((-138, 138, 141.1, 173.1, 7), (100, 235, 470)), ((-138, 138, 205.1, 237.1, 7), (150, 400))):
        for s in ss:
            t = PP.truck(n, col, tm, solid[n % 4] if n % 4 != 2 else None)
            t["loop"], t["phase"] = loop, float(s)
            _pose_truck(t)
            S["trucks"].append(t)
            n += 1
    for o in solid:                                                  # the master copies stay out of the picture
        o.hide_render = o.hide_viewport = True
    for d in (parts, tm, gm):
        for o in d.values():
            o.hide_render = o.hide_viewport = True
    # the clipboard on its stack
    S["clip_z"] = Q + (4 if tall else 2) * PP.TIER + PP.CH
    r = S["clip"] = PP.clipboard(col)
    r.location = (*CLIP_AT, S["clip_z"])
    r.rotation_euler = (0, 0, math.radians(-138))
    if not clip:
        for o in [r] + list(r.children_recursive):
            o.hide_render = o.hide_viewport = True
    return src40, src20


HULLS = [(0.125, 0.030, 0.024), (0.022, 0.040, 0.075), (0.020, 0.055, 0.048), (0.035, 0.037, 0.042), (0.090, 0.050, 0.030), (0.030, 0.050, 0.090), (0.110, 0.030, 0.026)]
QUEUE = [(40, -420, -9), (250, -700, -4), (330, -1080, -12), (590, -1430, -7), (720, -1980, -2), (1130, -2500, -10), (1330, -3300, -5)]


def _queue(S, col, src40, src20, lit):
    """The ships at anchor: two loadings of the same ship, each hull its own color."""
    kinds = [PP.ship(col, src40, src20, seed=s, hull=HULLS[s % 7], name=f"waiting_{s}") for s in (21, 34)]
    S["queue"] = []
    for i, (x, y, a) in enumerate(QUEUE):
        k = kinds[i % 2]
        if i < 2:
            r = k["root"]
        else:
            r = e2f.empty(f"waiting_{i}", (0, 0, 0), col)
            for o in list(k["root"].children):
                d = PP._dup(o, f"{o.name}_{i}", col, r)
                if "ship_hull" in o.name:
                    d.material_slots[0].link = "OBJECT"
                    d.material_slots[0].material = PP.mat_hullside(f"waiting_side_{i}", HULLS[(i + 2) % 7])
        r.location = (x, y, 0.4)
        r.rotation_euler = (0, 0, math.radians(a))
        S["queue"].append(r)
    if lit:
        M("ports").node_tree.nodes["lit"].outputs[0].default_value = 1.0


def _foam(col):
    """White water along the hull and the bow wave: a sheet just over the sea with a ragged, see-through edge."""
    mat, nd, out = SP._bare("hull_foam")
    s = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    co = nd.new("ShaderNodeNewGeometry").outputs["Position"]
    t = SP.clock(nd)
    mv = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("MULTIPLY", t, 8.0), mv.inputs["X"])                # the sea streams aft
    p = SP.vadd(nd, co, mv.outputs[0])
    n = nd.noise(1.0, 8.0, 0.70, P._map(nd, p, (0.20, 0.42, 0.0)))
    f = nd.noise(1.0, 5.0, 0.75, P._map(nd, p, (1.3, 1.9, 0.0)))
    k = nd.math("SUBTRACT", 1.0, s["Y"])
    a = nd.math("ADD", nd.math("MULTIPLY", nd.math("MULTIPLY", k, s["X"]), 0.95), nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("ADD", nd.math("MULTIPLY", n, 0.7), nd.math("MULTIPLY", f, 0.4)), 0.55), 1.9))
    a = nd.math("MULTIPLY", SP.smooth(nd, a, 0.22, 0.62), SP.smooth(nd, k, 0.0, 0.18))
    d = nd.new("ShaderNodeBsdfDiffuse")
    d.inputs["Color"].default_value = e2f.rgba(0.66, 0.71, 0.73)
    tr = nd.new("ShaderNodeBsdfTransparent")
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(a, mx.inputs[0])
    nd.l.new(tr.outputs[0], mx.inputs[1])
    nd.l.new(d.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    vs, fs, uv = [], [], []
    n, m = 120, 8
    for sd in (-1, 1):
        b = len(vs)
        for i in range(n + 1):
            x = 108.6 - 222.0 * i / n
            q = i / n
            w = 2.0 + 13.0 * min(1.0, q * 2.2) ** 0.8
            h0 = PP.hull_half(min(x, 107.0), 0.6) - 0.3
            crest = 2.6 * math.exp(-((q - 0.030) / 0.035) ** 2) + 0.9 * math.exp(-((q - 0.17) / 0.06) ** 2) + 0.75
            crest *= 1.5
            for j in range(m + 1):
                v = j / m
                vs.append((x, sd * (h0 + w * v), crest * (1 - v) ** 1.6 + 0.62))
                uv.append((max(0.25, 1.15 - 1.1 * q), v))
        for i in range(n):
            for j in range(m):
                a0 = b + i * (m + 1) + j
                f4 = (a0, a0 + 1, a0 + m + 2, a0 + m + 1)
                fs.append(f4 if sd > 0 else f4[::-1])
    me = bpy.data.meshes.new("hull_foam")
    me.from_pydata(vs, [], fs)
    lay = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        lay.data[lp.index].uv = uv[lp.vertex_index]
    me.materials.append(mat)
    for p_ in me.polygons:
        p_.use_smooth = True
    o = e2f.link(bpy.data.objects.new("hull_foam", me), col)
    o.visible_shadow = False
    return o


def build_port(state="DAY", scene=None, focus=None, clip=False, quality=1.0):
    """Build one state into the scene (see the module docstring)."""
    if state not in VIEWS:
        raise SystemExit(f"no such PORT state: {state}")
    scene = scene or bpy.context.scene
    PP.reset()
    col = e2f.collection("port")
    S = {"col": col, "state": state, "scene": scene, "cranes": [], "trucks": [], "gantries": [], "queue": []}
    c = scene.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 4, 2, 3, max(16, c.transparent_max_bounces)
    c.sample_clamp_indirect = 4.0
    dusk = state == "DUSK"
    air = SP.air_group(**(DUSK_SKY if dusk else DAY_SKY))
    SP.world_from(scene, air)
    S["air"] = air
    if not dusk:
        _sun(col, *SUN, 5.2, (1.0, 0.92, 0.80), 0.7)
    if state == "SEA":
        water = SP.mat_water(deep=(0.006, 0.026, 0.038), crest=(0.022, 0.085, 0.095), crest_at=(0.1, 1.5), ripple=0.60, rough=0.08, caps=(0.40, 0.85), foam_gain=1.2, far=(90.0, 1400.0), wake=(-112.0, 13.0, 420.0))
        layers, at, n, near = OPEN, focus or (70.0, -120.0), 640, 0.30
    else:
        water = SP.mat_water(deep=(0.006, 0.010, 0.013) if dusk else (0.012, 0.034, 0.036), crest=(0.010, 0.016, 0.018) if dusk else (0.022, 0.058, 0.056), crest_at=(0.0, 0.6), ripple=0.30, rough=0.05, far=(90.0, 1400.0), far_rough=0.17)
        layers, at, n, near = HARBOR, focus or (-120.0, -170.0), 600, 0.25
    S["sea"], S["waves"] = SP.ocean(col, water, at, 0.0, layers, n=int(n * quality), near=near / quality, reach=14000.0)
    S["water_mat"] = water
    if state == "SEA":
        a, b = _sources(col)
        sh = PP.ship(col, a, b, seed=4)
        S["ship"] = sh["root"]
        S.update(PP.bridge_inside(col, sh["root"]))
        _foam(col).parent = sh["root"]
        li = e2f.area_light("bridge_fill", (-82.4, 0, 38.2), (-82.6, 0, 35), (6, 14), 420, (1.0, 0.95, 0.88), col)
        li.parent = sh["root"]
    else:
        a, b = _terminal(S, col, state != "DAY", dusk, clip)
        if state != "DAY":
            _queue(S, col, a, b, dusk)
        set_lamp(S, None, "green")
    k = {"DAY": 0.00021, "DAY4": 0.00019, "DUSK": 0.00021, "SEA": 0.00021}[state]
    S["fade"] = lambda mat: SP.add_fade(mat, air, k)
    for mat in list(bpy.data.materials):
        if mat.users and mat.node_tree and any(x.type == "OUTPUT_MATERIAL" for x in mat.node_tree.nodes):
            S["fade"](mat)
    _run_water(S)
    return S


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "port.blend")
    opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    STATE = opt("--state", "DAY")
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_port(STATE, scene, clip=True)
    if "--marks" in argv:                                 # what shots 88 and 89 show
        ticks(S, 1.0)
        rings(S, 1.0)
        for i, c in enumerate(("amber", "red", "red", "amber")):
            set_lamp(S, i, c)
    if "--motion" in argv:                                # a check of everything that moves (DAY): 300 frames, two cameras
        scene.frame_end = 299
        ticks(S, 0, 20), ticks(S, 1, 60), rings(S, 0, 20), rings(S, 1, 40)
        set_lamp(S, 1, "red", 120), set_lamp(S, 2, "red", 120), set_lamp(S, 0, "amber", 150), set_lamp(S, 3, "amber", 150)
        run_cranes(S, 0, 299, [(0, 1.0), (120, 0.0)], [1, 2])
        run_cranes(S, 0, 299, [(0, 1.0), (150, 0.4)], [0, 3])
        run_trucks(S, 0, 299)
        run_gantries(S, 0, 299)
        show_clip(S, 250)
        ticks(S, 1, 240), ticks(S, 0, 250)
        for f, nm in ((0, "yard"), (240, "clip")):
            e2f.cut_to(scene, camera(f"cam_{nm}_{f}", *next(v[1:] for v in views if v[0] == nm)), f)
        views = []
    for i, (name, *v) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", *v), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, [v[0] for v in views], "build %.0f s" % (time.time() - t0), "faces", sum(len(m.polygons) for m in bpy.data.meshes))
