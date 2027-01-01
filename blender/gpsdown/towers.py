"""GPS Down (video 17), set OUTDOORS: three cell towers in a row, a roadside equipment cabinet, a fork in a country road.
By day, low warm sun from the southwest (over the left shoulder of the usual cameras).

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/towers.py -- out/gpsdown/r3d/sets/towers/ROW.blend --state ROW
  bash blender/gpsdown/podrender.sh out/gpsdown/r3d/sets/towers/ROW.blend out/gpsdown/r3d/sets/towers/ROW 0,1,2,3,4,5,6 50 24

  import towers as TW
  S = TW.build_towers(state, scene=None)     states ROW, CABINET, FORK. Builds into the current scene, sets the sky; no cameras.
  seq.shot_cam(scene, shot, TW.view_pose(state, view), push=0.05, clip=TW.CLIP)     ALWAYS pass clip=TW.CLIP (hills are km away)
  cam = TW.camera(name, target, az, dist, height, lens, fstop)                       an e2f.Rig, same clip
  az 0 = camera on +X, 90 = on the -Y (road) side.  VIEWS = {state: [(name, target, az, dist, height, lens, fstop)]}

VIEWS
  ROW      row (101; the three towers and clocks)   slots (102)   waves (180)   tower (24; the east tower alone with its clock and
           cabinet)   clock (103, 104; middle tower's cabinet, puck, cable and clock)   puck (close on the puck and cable)
  CABINET  alone (146, 163 beat; key the van and laptop away)   visit (147)   light (close on the lamp, bars and laptop)
  FORK     fork (56)   signs (closer)   wide (from higher up, both roads)

VALUES  TW.set_value(S, name, v, frame=None)   keyed, linear, when a frame is given. S["values"][name] = [sockets].
        A switch on a word: set_value(old, f - 1), set_value(new, f). A fade: the two keys 8-12 frames apart.
  ROW      gps 0..1       puck lamp and cable glow blue; 0 = gray and dead                       built at 1
           better 0..1    a gold light ring round every clock (180)                              built at 0
           slots 0..1     the colored transmission blocks between the towers                     built at 0
           waves 0..1     the long waves from the distant mast                                   built at 0
           flow, wave_phase   meters: use run_cable, run_waves
  CABINET  status 0..1    the round status lamp (0 dark, 1 green)                                built at 0
           bar_1..bar_5   five signal bars in the window; TW.set_bars(S, n, frame=None) switches them   built at 0
           gps 0..1       the blue ring lamp under this cabinet's antenna                        built at 0
           laptop 0..1    the laptop's screen; progress 0..1 fills the green bar on it           built at 1, 0

MOTION, ROW (frames f0..f1, linear)
  TW.tick(S, f0, f1, start=(10, 10, 0.0), drift=(0, 0, 0), smooth=False)   all three clocks (west, middle, east). The second
           hands jump once a second (smooth=True: sweep). drift = seconds gained per second per clock: (0, .5, -.4) is seen
           to come apart in 3-4 s. Without tick the hands stand at 10:10:15.
  TW.run_slots(S, f0, f1, speed=6.0, start=0.0)      blocks move along +X (m/s); start + speed x seconds must stay <= 45 m
  TW.run_waves(S, f0, f1, speed=40.0, start=0.0)     rings spread from the mast (m/s; 26 m apart)
  TW.run_cable(S, f0, f1, speed=3.0, start=0.0)      light pulses run from the puck to the clock
MOTION, CABINET
  TW.show_van(S, on, frame=None), TW.show_laptop(S, on, frame=None)   present or not from that frame on; both present when built
  TW.drive_van(S, f0, f1, x0=22.0, x1=5.3)     rolls in along the lay-by toward -X, wheels turning, brakes to a stop at f1
  TW.van_place(S, x, frame=None)

S (all): col, state, scene, values.  ROW: towers[3], clocks[3] {root, second, minute, hour} (hands turn about Y, clockwise +),
  cabinets[3], pucks[3] (world points under each dome), slots (object), mast (x, y).
  CABINET: cabinet, laptop (roots), van {root, axles}.  FORK: signs {"arrow", "blank"} (roots).

PLACES (meters, z 0 = ground)
  ROW      towers at x -22, 0, 22 (y 0), 26 high (rod to 28.2). Clocks 4.8 across, middle z 8.0, faces to -Y at about y -2.0.
           Cabinets at tower x + 3.1, y -4.4, flat top z 1.39; puck at tower x + 2.68, y -4.3, z 1.94-2.15.
           Slots at z 14.3-15.7, seen only in the two gaps. Mast at (-230, 150), 112 high; rings on the ground, z 1.7,
           out to 312 m from it (just past the east tower). Road along X at y -38, 8 wide.
  CABINET  cabinet at (0, -32), 1.30 wide, front y -32.38, top z 1.44; status lamp at (0.33, -32.4, 1.11), bars window at x -0.31;
           antenna dome at (0.46, -31.8), z 1.9-2.0. Van at x 2.5..8.1, y -32.3, 2.7 high with rack, nose to -X.
           Road y -42..-34; poles at y -30.6 (x -18, 27).
  FORK     signs at (-2.95, 14) arrow (amber, points left) and (1.55, 14) blank (white); boards' middle 2.9 up, 2.1-2.5 wide,
           facing -Y. The stem comes up x = 0 and splits at y = 4; left road by (-19, 27), right road by (14, 32).
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq  # noqa: E402,F401  (puts the older videos' folders on the path)
import towers_parts as T  # noqa: E402
from towers_parts import M, P, Y, e2f  # noqa: E402
import yard as YD  # noqa: E402

seq.fix_path()

CLIP = (0.1, 30000.0)
H = 26.0                                   # tower height
TX = (-22.0, 0.0, 22.0)                    # the towers' x (y = 0)
CLOCK_Z, CLOCK_R = 8.0, 2.4
CAB_AT = (3.1, -4.4)                       # a tower's cabinet, from the tower's foot
SLOT_Z = 15.0                              # the middle of the transmission blocks
MAST = (-230.0, 150.0)
REACH = 312.0                              # how far the long waves go
ROAD_Y, ROAD_HALF = YD.ROAD_Y, YD.ROAD_HALF
BOX = (0.0, -32.0)                         # the roadside cabinet
VAN_X, VAN_Y = 5.3, -32.3                  # where the van parks (its middle); it points toward -X
TOP = T.CAB["base"] + T.CAB["h"] + 0.05    # the flat top of a cabinet
SIGNS = {"arrow": (-2.95, 14.0), "blank": (1.55, 14.0)}

# state: [(name, target, az, dist, height above target, lens, fstop)]; az 0 = camera on +X, 90 = on the road side (-Y)
VIEWS = {
    "ROW": [("row", (0.0, 0.0, 11.0), 82, 62.0, -6.0, 28, None), ("slots", (0.0, 0.0, 11.2), 66, 50.0, -7.0, 28, None),
            ("waves", (-26.0, 40.0, 15.5), 60, 142.0, 14.0, 28, None), ("tower", (23.6, -1.0, 11.2), 130, 35.0, -8.6, 25, None),
            ("clock", (1.2, -2.0, 4.8), 80, 15.6, -2.9, 25, None), ("puck", (2.7, -4.3, 1.75), 112, 3.1, 0.12, 45, 4.0)],
    "CABINET": [("alone", (0.2, -32.0, 1.15), 108, 4.9, 0.30, 32, 5.6), ("visit", (1.75, -31.9, 1.32), 128, 7.9, 0.40, 30, None),
                ("light", (0.05, -32.2, 1.36), 104, 2.75, 0.24, 35, 5.6)],
    "FORK": [("fork", (-0.6, 14.0, 2.1), 90, 12.0, -0.3, 30, None), ("signs", (-0.8, 14.0, 2.35), 97, 9.0, -0.7, 34, 8.0),
             ("wide", (-0.5, 14.0, 1.9), 84, 21.0, 2.6, 30, None)],
}
STATES = list(VIEWS)


def view_pose(state, name=None):
    """A view of the table as a seq.pose() dict."""
    v = next(x for x in VIEWS[state] if name in (None, x[0]))
    return {"target": v[1], "az": v[2], "dist": v[3], "height": v[4], "lens": v[5], "fstop": v[6]}


camera = YD.camera


# ----------------------------------------------------------------------------- values and motion


def set_value(S, name, v, frame=None):
    """Set the Value node `name` in every material of the set; keyed (linear) when a frame is given."""
    for s in S["values"][name]:
        s.default_value = v
        if frame is not None:
            s.keyframe_insert("default_value", frame=frame)
            seq.set_linear(s.id_data, None, f'nodes["{name}"]')


def set_bars(S, n, frame=None):
    """CABINET: light the first n of the window's five signal bars."""
    for i in range(1, 6):
        if frame is not None:                                # a clean switch, not a fade
            for s in S["values"][f"bar_{i}"]:
                s.keyframe_insert("default_value", frame=frame - 1)
        set_value(S, f"bar_{i}", 1.0 if i <= n else 0.0, frame)


def _run(S, name, f0, f1, speed, start):
    set_value(S, name, start, f0)
    set_value(S, name, start + speed * (f1 - f0) / 30.0, f1)


def run_cable(S, f0, f1, speed=3.0, start=0.0):
    _run(S, "flow", f0, f1, speed, start)


def run_waves(S, f0, f1, speed=40.0, start=0.0):
    _run(S, "wave_phase", f0, f1, speed, start)


def run_slots(S, f0, f1, speed=6.0, start=0.0):
    """Move the transmission blocks along +X, `start` to start + speed * seconds (at most 60 m in all)."""
    seq.keys(S["slots"], "location", [(f0, start), (f1, start + speed * (f1 - f0) / 30.0)], linear=True, index=0)


def tick(S, f0, f1, start=(10, 10, 0.0), drift=(0.0, 0.0, 0.0), smooth=False, fps=30.0):
    """Run the three clocks from frame f0 to f1. start = (hour, minute, second) at f0; drift = seconds each clock gains
    per second (negative = loses). The second hands jump once a second, or sweep evenly with smooth=True."""
    h, m, s0 = start
    for k, c in enumerate(S["clocks"]):
        rate = (1.0 + drift[k]) / fps
        sec = lambda f: s0 + (f - f0) * rate
        ang = lambda s: math.radians(6.0 * s)
        if smooth:
            pts = [(f0, ang(sec(f0))), (f1, ang(sec(f1)))]
        else:
            n = math.floor(s0 + 1e-6)
            pts = [(f0, ang(n))]
            while True:
                n += 1
                f = f0 + (n - s0) / rate
                if f > f1:
                    break
                f = round(f)
                if f > pts[-1][0]:
                    pts.append((f, ang(n - 1)))
                pts.append((f + 2, ang(n)))
        seq.keys(c["second"], "rotation_euler", pts, linear=True, index=1)
        for key, a in (("minute", lambda s: math.radians(6.0 * (m + s / 60.0))), ("hour", lambda s: math.radians(30.0 * (h % 12 + m / 60.0 + s / 3600.0)))):
            seq.keys(c[key], "rotation_euler", [(f0, a(sec(f0))), (f1, a(sec(f1)))], linear=True, index=1)


def _show(root, on, frame):
    for o in [root] + list(root.children_recursive):
        o.hide_render = o.hide_viewport = not on
        if frame is not None:
            o.keyframe_insert("hide_render", frame=frame)
            o.keyframe_insert("hide_viewport", frame=frame)


def show_van(S, on, frame=None):
    """CABINET: the service van present or not, from `frame` on (key it on a cut, or drive it in)."""
    _show(S["van"]["root"], on, frame)


def show_laptop(S, on, frame=None):
    """CABINET: the laptop with its cable present or not."""
    _show(S["laptop"], on, frame)


def van_place(S, x, frame=None):
    r = S["van"]["root"]
    r.location = (x, VAN_Y, 0.05)
    if frame is not None:
        r.keyframe_insert("location", frame=frame)
    for o, rad in S["van"]["axles"]:
        o.rotation_euler = (0, -x / rad, 0)
        if frame is not None:
            o.keyframe_insert("rotation_euler", index=1, frame=frame)


def drive_van(S, f0, f1, x0=22.0, x1=VAN_X):
    """Roll the van along the lay-by from x0 to x1, braking to a stop at f1, wheels turning."""
    for f in sorted(set(range(f0, f1, 2)) | {f1}):
        t = (f - f0) / max(1, f1 - f0)
        van_place(S, x0 + (x1 - x0) * (1 - (1 - t) ** 2), f)
    for o in [S["van"]["root"]] + [a for a, _ in S["van"]["axles"]]:
        seq.set_linear(o)


# ----------------------------------------------------------------------------- country


def _trees(col, belts, ok=lambda x, y: True, seed=9, z=YD.ground_z, woods=420):
    kinds = [Y.tree_mesh(f"tree_{i}", 20 + i, h) for i, h in enumerate((9.5, 7.5, 11.5, 8.5))]
    rng = random.Random(seed)
    pts = []
    for x0, y0, x1, y1, step in belts:
        L = math.hypot(x1 - x0, y1 - y0)
        for i in range(max(1, int(L / step))):
            if YD._nz(i * 1.0, x0, 5.0, y0) < -0.18:
                continue
            t = (i + rng.uniform(-0.3, 0.3)) * step / L
            pts.append((x0 + (x1 - x0) * t + rng.gauss(0, 2.4), y0 + (y1 - y0) * t + rng.gauss(0, 2.4)))
    for _ in range(woods):                                   # woods on the hills
        a, d = rng.uniform(0.15, math.pi - 0.15), rng.uniform(620, 1700)
        x, y = d * math.cos(a), d * math.sin(a)
        if YD._nz(x, y, 210.0, 5.0) > 0.02:
            pts.append((x, y))
    near = []
    for x, y in pts:
        if not ok(x, y):
            continue
        if -260 < x < 260 and -60 < y < 235:                 # close to the cameras: trees with real branches and small leaves
            if not near:
                import town_parts as TP
                bark = Y.add_air(TP.mat_wood("tree_bark", (0.075, 0.060, 0.046), rough=0.95))
                leaf = Y.add_air(TP.mat_leaf("tree_leaf", (0.030, 0.052, 0.012), (0.085, 0.105, 0.028)))
                for k in range(3):
                    t = TP.leaf_tree(col, f"near_tree_{k}", 11 + k, bark, leaf, 8.0 + k, 17000, 0.17)
                    near.append((t.data, t.children[0].data))
                    for o in [t.children[0], t]:
                        bpy.data.objects.remove(o)
            s = rng.uniform(0.8, 1.25)
            t = e2f.link(bpy.data.objects.new("tree", near[rng.randrange(3)][0]), col)
            lv = e2f.link(bpy.data.objects.new("tree_leaves", next(b for a, b in near if a == t.data)), col)
            lv.parent = t
            t.location, t.scale, t.rotation_euler = (x, y, z(x, y) - 0.1), (s, s, s * rng.uniform(0.9, 1.1)), (0, 0, rng.uniform(0, 6.28))
            continue
        far = math.hypot(x, y) > 600
        o = e2f.link(bpy.data.objects.new("tree", kinds[rng.randrange(4)]), col)
        o.location = (x, y, z(x, y) - 0.1)
        s = rng.uniform(0.75, 1.25) * (1.25 if far else 1.0)
        o.scale = (s * rng.uniform(0.9, 1.2), s * rng.uniform(0.9, 1.2), s)
        o.rotation_euler = (0, 0, rng.uniform(0, 6.28))


def _grass(col, area, n, keep, z=lambda x, y: np.full(len(x), -0.05), seed=5, height=(0.12, 0.36), blades=9, name="verge_grass"):
    rng = np.random.default_rng(seed)
    x, y = rng.uniform(area[0], area[1], n), rng.uniform(area[2], area[3], n)
    v = np.array([YD._nz(a, b, 3.5, 2.0) for a, b in zip(x, y)])
    k = keep(x, y) & (v > -0.28)
    Y.tufts(col, x[k], y[k], z(x[k], y[k]), name, seed, height, blades)


def _light(scene):
    P.sky(scene, 12.0, 228, 0.085, clouds=1.0, cover=0.40, cloud_lit=(9.5, 7.6, 5.8), cloud_dark=(3.0, 3.1, 3.6))


# ----------------------------------------------------------------------------- ROW


def _build_row(S, col):
    YD._country(col)
    pad = lambda x, y: np.min([np.maximum(np.abs(x - tx - 1.0) - 5.4, np.abs(y + 1.5) - 4.9) for tx in TX], axis=0) < -0.10 + 0.28 * np.sin(x * 2.1) * np.sin(y * 1.7)
    road = lambda x, y: np.abs(y - ROAD_Y) < ROAD_HALF + 0.55 + 0.35 * np.sin(x * 0.9) + 0.25 * np.sin(x * 2.3 + 1.0)
    _grass(col, (-48, 52, -60, 18), 125000, lambda x, y: ~(pad(x, y) | road(x, y)))
    clear = lambda x, y: math.hypot(x - MAST[0], y - MAST[1]) > 40
    _trees(col, ((-520, 330, 420, 300, 9), (120, 90, 190, 330, 9), (-420, 240, -330, 300, 9), (95, 40, 300, 60, 14), (-600, 560, 700, 620, 13), (-120, 215, 40, 205, 11)), clear)
    g, k = P.Geo(), P.Geo()
    S["towers"], S["clocks"], S["cabinets"], S["pucks"] = [], [], [], []
    cable = T.mat_cable()
    for i, tx in enumerate(TX):
        g.quad((tx - 4.4, -6.4, -0.025), (tx + 6.4, -6.4, -0.025), (tx + 6.4, 3.4, -0.025), (tx - 4.4, 3.4, -0.025))
        S["towers"].append(T.tower(col, f"tower_{i}", tx, 0.0, H, i))
        cy = -T.half_width(CLOCK_Z - CLOCK_R, H) - 0.35
        S["clocks"].append(T.clock(col, f"clock_{i}", (tx, cy, CLOCK_Z), CLOCK_R, back=0.75))
        cx, cby = tx + CAB_AT[0], CAB_AT[1]
        S["cabinets"].append(T.cabinet(col, f"tower_cabinet_{i}", (cx, cby, -0.02)))
        px, py = cx - 0.42, cby + 0.10
        under = T.puck(col, f"puck_{i}", (px, py, TOP - 0.02))
        S["pucks"].append(under)
        # the cable: out of the puck's foot, over the cable bridge to the tower, up its front to the clock
        zb = TOP + 0.38
        foot = Vector((tx, -T.half_width(zb, H) - 0.22, zb))
        end = Vector((tx, cy - 0.20, CLOCK_Z - CLOCK_R * 0.99))
        pts = T.round_path([under + Vector((-0.05, 0.03, -0.01)), Vector((px - 0.09, py + 0.06, zb)), foot, end], 0.16)
        T.tube_path(f"gps_cable_{i}", col, pts, 0.042, cable, 12)
        a, b = Vector((px - 0.25, py + 0.18, zb - 0.08)), foot + Vector((0, 0.15, -0.08))
        d = (b - a).normalized()
        s = Vector((-d.y, d.x, 0)) * 0.15
        for q in (s, -s):
            k.beam(a + q, b + q, 0.035, 0, h=0.05)
        n = int((b - a).length / 0.3)
        for j in range(n + 1):
            q = a.lerp(b, j / n)
            k.beam(q - s, q + s, 0.03, 0, h=0.012)
        for t in (0.12, 0.62):
            q = a.lerp(b, t)
            k.tube((q.x, q.y, -0.1), (q.x, q.y, q.z), 0.035, 0, 12)
            k.box((q.x, q.y, 0.0), (0.22, 0.22, 0.08), 1)
        for dx, dy in ((-3.9, -5.9), (5.9, -5.9), (-3.9, 2.9), (5.9, 2.9)):       # marker posts at the pad's corners
            k.tube((tx + dx, dy, -0.2), (tx + dx, dy, 0.95), 0.055, 2, 14)
    g.finish("tower_pads", col, [T.soft_gravel("tower_gravel")], recalc=False)
    k.finish("cable_bridges", col, [M("galv"), M("conc"), M("yellow")], smooth=True)
    # the transmission blocks
    spans = [(a + 0.95, b - 0.95) for a, b in zip(TX, TX[1:])]
    mats = T.mat_slots(spans)
    b = P.Geo()
    pitch, L, n = 2.75, 2.25, 36
    for i in range(n):
        x = TX[-1] + 2.0 - i * pitch
        b.box((x, 0.0, SLOT_Z), (L, 0.55, 1.35), i % 4)
    o = b.finish("slots", col, mats)
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments = 0.09, 3
    o.visible_shadow = False
    S["slots"] = o
    # the distant mast and its waves
    z = YD.ground_z(*MAST)
    T.mast(col, MAST[0], MAST[1], z)
    w = P.Geo()
    w.quad((MAST[0] - REACH, MAST[1] - REACH, 1.7), (MAST[0] + REACH, MAST[1] - REACH, 1.7), (MAST[0] + REACH, MAST[1] + REACH, 1.7), (MAST[0] - REACH, MAST[1] + REACH, 1.7))
    o = w.finish("waves", col, [T.mat_waves(MAST, REACH)], recalc=False, shadow=False)
    o.visible_diffuse = o.visible_glossy = False
    S["mast"] = MAST


# ----------------------------------------------------------------------------- CABINET


def _build_cabinet(S, col):
    YD._country(col)
    YD._poles(col)
    lay = (-3.2, 26.0, ROAD_Y + ROAD_HALF, -29.6)
    wob = lambda x: 0.30 * np.sin(x * 1.1) + 0.18 * np.sin(x * 2.9 + 1.0)
    keep = lambda x, y: ~((np.abs(y - ROAD_Y) < ROAD_HALF + 0.35 + 0.4 * wob(x)) | ((x > lay[0] - 0.2 + wob(y)) & (x < lay[1] + 0.2) & (y > lay[2] - 0.5) & (y < lay[3] + 0.15 + wob(x))))
    _grass(col, (-22, 40, -48, -8), 110000, keep, height=(0.14, 0.42))
    _trees(col, ((-420, 168, 260, 205, 9), (-150, 60, -160, 330, 8), (60, 40, 150, 360, 9), (-300, 360, 420, 400, 10), (-90, 8, -30, 30, 12), (-600, 560, 700, 620, 13)))
    g = P.Geo()
    g.quad((lay[0], lay[2] - 0.35, 0.056), (lay[1], lay[2] - 0.35, 0.056), (lay[1], lay[3], 0.03), (lay[0], lay[3], 0.03))
    g.finish("lay_by", col, [T.soft_gravel("lay_by_gravel", stains=((7.4, -32.5, 0.35),))], recalc=False)
    S["cabinet"] = T.cabinet(col, "road_cabinet", (*BOX, 0.03), panel=True)
    T.puck(col, "road_puck", (0.46, 0.20, TOP), r=0.13, stem=0.42)
    bpy.data.objects["road_puck"].parent = S["cabinet"]
    zc = T.CAB["base"] + T.CAB["h"] - 0.30
    S["laptop"] = T.laptop(col, "laptop", S["cabinet"], (-0.22, -0.06, TOP), -0.22, port=(0.33, -T.CAB["d"] / 2 - 0.031, zc - 0.13))
    # the cable hangs from the cabinet, not from the laptop's own empty: gather them under one root
    top = e2f.empty("laptop_group", (0, 0, 0), col)
    top.parent = S["cabinet"]
    for n in ("laptop", "laptop_cable", "laptop_plug"):
        bpy.data.objects[n].parent = top
    S["laptop"] = top
    S["van"] = T.van(col, "van", yaw=math.pi)
    van_place(S, VAN_X)


# ----------------------------------------------------------------------------- FORK


def _curve(pts, step=1.0):
    """A smooth (Catmull-Rom) line through 2D points."""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        n = max(2, int(np.linalg.norm(c - b) / step))
        for i in range(n):
            t = i / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]])


ROADS = [[(2.0, -90), (1.2, -50), (0.2, -20), (0, -4), (-1.2, 4), (-6.5, 13), (-19, 27), (-44, 42), (-82, 50), (-130, 52)],
         [(2.0, -90), (1.2, -50), (0.2, -20), (0, -4), (1.0, 4), (5.2, 14), (14, 32), (33, 56), (66, 80), (118, 98)]]


def _road_dist(x, y, lines):
    d = np.full(len(x), 1e9)
    for L in lines:
        for a, b in zip(L[::2], np.concatenate([L[2::2], L[-1:]])):
            e = b - a
            q = float(e @ e)
            if q < 1e-9:
                continue
            t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / q, 0, 1)
            d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1]))
    return d


PATCH = (-105.0, 105.0, -60.0, 125.0)


def _fork_z(x, y, d):
    """The fork's ground: soft bumps, the road worn a little below the grass; level with the country at the edges."""
    b = 0.10 * np.sin(x * 0.13 + 1.0) * np.cos(y * 0.11) + 0.05 * np.sin(x * 0.45 + y * 0.31)
    k = np.clip((d - 1.8) / 1.6, 0, 1)
    edge = np.min([x - PATCH[0], PATCH[1] - x, y - PATCH[2], PATCH[3] - y], axis=0)
    return 0.42 * np.clip(edge / 14.0, 0, 1) ** 0.5 * (1.0) + b * np.clip(edge / 14.0, 0, 1) - 0.10 * (1 - k * k * (3 - 2 * k)) - 0.02


def _build_fork(S, col):
    lines = [_curve(r) for r in ROADS]
    # the country, sunk under the patch
    n = 190
    u = np.linspace(-1, 1, n)
    ax = np.sinh(u * 5.0) / np.sinh(5.0) * 7000.0

    def out_z(x, y):
        e = min(x - PATCH[0], PATCH[1] - x, y - PATCH[2], PATCH[3] - y)
        return YD.ground_z(x, y) - 1.2 * min(1.0, max(0.0, (e - 3.0) / 6.0))

    g = P.Geo()
    g.v = [(float(x), float(y), out_z(float(x), float(y))) for x in ax for y in ax]
    g.f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    g.m = [0] * len(g.f)
    g.finish("country", col, [Y.mat_fields(near=150.0)], smooth=True, recalc=False, angle=180)
    # the patch with the roads
    xs, ys = np.arange(PATCH[0], PATCH[1] + 0.01, 0.6), np.arange(PATCH[2], PATCH[3] + 0.01, 0.6)
    X, Y_ = np.meshgrid(xs, ys, indexing="ij")
    x, y = X.ravel(), Y_.ravel()
    d = _road_dist(x, y, lines)
    z = _fork_z(x, y, d)
    nx, ny = len(xs), len(ys)
    i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij")
    a = (i * ny + j).ravel()
    me = bpy.data.meshes.new("fork_ground")
    me.from_pydata(np.stack([x, y, z], 1).tolist(), [], np.stack([a, a + ny, a + ny + 1, a + 1], 1).tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(T.mat_lane())
    T.set_attr(me, "road", d)
    e2f.link(bpy.data.objects.new("fork_ground", me), col)

    def gz(x, y):
        return _fork_z(np.asarray(x, float), np.asarray(y, float), _road_dist(np.asarray(x, float), np.asarray(y, float), lines))

    keep = lambda x, y: _road_dist(x, y, lines) > 2.35 + 0.35 * np.sin(x * 1.3) * np.cos(y * 1.1)
    _grass(col, (-34, 34, -12, 52), 120000, keep, gz, height=(0.16, 0.46))
    # taller weeds round the signs' feet
    rng = np.random.default_rng(4)
    wx = np.concatenate([rng.normal(p[0] + s, 0.35, 45) for p in SIGNS.values() for s in (-0.42, 0.42)])
    wy = np.concatenate([rng.normal(p[1], 0.30, 45) for p in SIGNS.values() for _ in range(2)])
    Y.tufts(col, wx, wy, gz(wx, wy), "sign_weeds", 8, (0.25, 0.65), 11)
    far = lambda a, b: float(_road_dist(np.array([a]), np.array([b]), lines)[0]) > 6.5

    def tz(a, b):
        inside = PATCH[0] < a < PATCH[1] and PATCH[2] < b < PATCH[3]
        return float(gz([a], [b])[0]) if inside else YD.ground_z(a, b)

    _trees(col, ((-100, 78, -28, 92, 8), (-8, 96, 34, 104, 9), (-95, 14, -60, 26, 9), (48, 34, 100, 48, 8), (-420, 190, 260, 215, 9), (-300, 360, 420, 400, 10), (130, 60, 240, 260, 10), (-150, 60, -200, 330, 9), (-600, 560, 700, 620, 13)), far, z=tz)
    # post-and-wire fences along the outer sides
    f = P.Geo()
    for L, sd in zip(lines, (1, -1)):
        posts, acc = [], 0.0
        for a, b in zip(L, L[1:]):
            acc += float(np.linalg.norm(b - a))
            if acc < 3.6 or not (-24 < a[1] < 90):
                continue
            acc = 0.0
            t = (b - a) / np.linalg.norm(b - a)
            q = a + np.array([-t[1], t[0]]) * sd * 5.2
            zz = float(gz([q[0]], [q[1]])[0])
            posts.append(Vector((q[0], q[1], zz)))
        for q in posts:
            f.tube(q - Vector((0, 0, 0.4)), q + Vector((0.02, 0.03, 1.22)), 0.062, 0, 8, r2=0.052)
        for a, b in zip(posts, posts[1:]):
            for h in (0.45, 0.80, 1.12):
                f.hose(a + Vector((0, 0, h)), b + Vector((0, 0, h)), 0.025, 0.0045, 1, 4, 4)
    f.finish("fences", col, [Y.add_air(e2f.mat_plain("fence_post", (0.135, 0.108, 0.082), rough=0.95)), M("wire")], smooth=True)
    S["signs"] = {}
    for k, (x, y) in SIGNS.items():
        S["signs"][k] = T.signpost(col, f"sign_{k}", (x, y, float(gz([x], [y])[0])), math.radians(-5 if k == "arrow" else 4), k)
        S["signs"][k].scale = (1.22, 1.22, 1.22)


# ----------------------------------------------------------------------------- the build


def build_towers(state="ROW", scene=None):
    scene = scene or bpy.context.scene
    col = e2f.collection("towers")
    S = {"col": col, "state": state, "scene": scene}
    scene.cycles.transparent_max_bounces = 16
    _light(scene)
    {"ROW": _build_row, "CABINET": _build_cabinet, "FORK": _build_fork}[state](S, col)
    S["values"] = {}
    for m in {s.material for o in col.all_objects for s in o.material_slots if s.material}:
        for n in m.node_tree.nodes:
            if n.type == "VALUE" and n.label:
                S["values"].setdefault(n.name, []).append(n.outputs[0])
    if state == "ROW":
        for c in S["clocks"]:
            c["second"].rotation_euler[1] = math.radians(90)
            c["minute"].rotation_euler[1] = math.radians(61.5)
            c["hour"].rotation_euler[1] = math.radians(305)
    if state == "CABINET":
        set_value(S, "gps", 0.0)
    return S


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "towers.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "ROW"
    views = VIEWS[STATE]
    # demo frames beyond one per view: the same views with the keyable things moved
    demo = {"ROW": ["clock", "row"], "CABINET": ["alone", "visit", "light"], "FORK": []}[STATE]
    scene = e2f.reset(frames=len(views) + len(demo))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_towers(STATE, scene)
    names = [v[0] for v in views] + demo
    for i, nm in enumerate(names):
        v = next(v for v in views if v[0] == nm)
        e2f.cut_to(scene, camera(f"cam_{i}_{nm}", *v[1:]), i)
    if STATE == "ROW":
        for f, nm in enumerate(names):
            second = f >= len(views)
            set_value(S, "slots", 1.0 if nm == "slots" else 0.0, f)
            set_value(S, "waves", 1.0 if nm == "waves" else 0.0, f)
            set_value(S, "better", 1.0 if nm == "waves" else 0.0, f)
            set_value(S, "gps", 0.0 if second and nm == "clock" else 1.0, f)
            for k, c in enumerate(S["clocks"]):
                a = 90 + (0, 48, -36)[k] * (second and nm == "row")
                seq.keys(c["second"], "rotation_euler", [(f, math.radians(a))], linear=True, index=1)
    if STATE == "CABINET":
        for f, nm in enumerate(names):
            visit = nm != "alone"
            on = f >= len(views)
            show_van(S, visit, f)
            show_laptop(S, visit, f)
            for n in ("status", "gps"):
                set_value(S, n, 1.0 if visit and on else 0.0, f)
            set_value(S, "progress", 1.0 if on else 0.45, f)
            for i in range(1, 6):
                set_value(S, f"bar_{i}", 1.0 if on and i <= (1 if nm == "alone" else 5) else 0.0, f)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, names, "build %.0f s" % (time.time() - t0), "faces", sum(len(m.polygons) for m in bpy.data.meshes))
