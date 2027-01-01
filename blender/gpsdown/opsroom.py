"""GPS Down (video 17, photoreal remake), set STATION indoors: the control room, its old version, and a network wall.

  import opsroom as ops
  R = ops.build_opsroom("CONTROL" | "OLD" | "NETWALL")   the whole room into the current scene -> dict (below)
  ops.settings(scene)                                     the stills' render settings (seq.start sets nearly the same)
  p = ops.view("CONTROL", "wide")                         a pose dict like seq.pose(); all of them are in VIEWS
  cam = ops.camera(name, target, az, dist, height, lens, fstop)     -> e2f.Rig

EVERY keyable screen value is a Value node of one node group, wrapped as R["ctl"], which the seq helpers take like a
material:  seq.val_keys(R["ctl"], "alarm", [(f, 0), (f + 20, 1)])   or   ops.key(R, "alarm", [(f, v), ...], linear=False)
and ops.set_value(R, "alarm", 1).
  alarm      0 green .. 1 amber: the wall first, then the desks from front to back; the room's light goes along      (0)
  track      0..1 wall, left panel (TRACK): stations, satellite tracks and contact bars appear from left to right    (1)
  predict    0..1 wall, middle top (PREDICT): the orbit is drawn around the Earth, its predicted part dashed          (1)
  drift      0..1 wall, middle bottom: the clock-drift line is drawn from left to right                               (1)
  page       wall, right panel: 0 CONSTELLATION STATUS (30 boxes; in the alarm BAD DATA · ALL SATELLITES), 1 NAV UPLOAD (0)
  rows       0..1 the NAV UPLOAD table's eight rows slide in one after another (wall and hero monitor)                (1)
  row_amber  0..1 its wrong row turns amber (wall and hero monitor)                                                   (0)
  wrong_row  which row, 0..7: SAT, ORBIT a, ORBIT e, ORBIT i, CLOCK af0, CLOCK af1, WEEK, VALID                        (1: the scenario is wrong positions; the old video lit CLOCK af0 = 4)
  hero_page  the hero monitor: 0 NAV UPLOAD, 1 the long listing                                                       (0)
  hl         0..1 the listing's one line lights up, the others dim                                                    (0)
  fix        0..1 that line's value changes from IN USE to RETIRED and the line turns green                           (0)
  phase      slides the small traces on the desk monitors; key it linearly, about 0.05 per second                     (0)
  wave       NETWALL: 0..1 the alarm lamps come on, map and lamp panel together (279 of 312 at 1)                     (0)

R: "M" materials, "col", "ctl", "lights" {name: light}, "state", and
  CONTROL  "phones" [{"mat", "at", "row", "seat"}], "hero_phone" (index: the phone in view "phone"), "hero" (screen object),
           "hero_at", "desk_screens" [objects]
           blink(R, i, first, last, period=16, on=9)  phone i's lamp blinks from frame `first`; dark before and from `last`
           blink_all(R, first, last, seed=3)          every phone, out of step, all started within about 12 frames
           A phone's lamp is Value "glow" (0..1) of its own material, R["phones"][i]["mat"].
  OLD      "reels" [objects], spin_reels(R, first, last, rpm=40) turns them steadily (each drive a little differently)
  NETWALL  "sites" (x, z on the wall), lit(R, wave) -> how many sites are in alarm

Where things are (meters; the floor is z = 0): the display wall is y = 6, the room x +-7, y -8..6, ceiling 4.6.
az 90 = standing on -Y, looking at the display wall.
  display    three panels side by side, 9.4 x 2.8, middle (0, 5.90, 2.95): TRACK x -4.7..0, PREDICT 0..2.35, right 2.35..4.7
  desks      three rows, y ROW_Y = 2.3, -0.3, -2.9 on floors ROW_Z = 0, .22, .44; four seats a row, x SEAT_X = +-1.65, +-3.68
  hero       the middle monitor of row 1, seat 1 (x -1.65): HERO_AT is the middle of its screen, 0.60 x 0.34
  OLD        tape drives along the display wall left and right of a 4.2 m green display; consoles with tube monitors
  NETWALL    map board middle NET_MAP, lamp panel middle NET_PANEL (24 x 13 lamps), one row of desks in front

Build a state and render its stills (desktop, Git Bash, from the repo root):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/opsroom.py -- out/gpsdown/r3d/sets/opsroom/control.blend --state CONTROL
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../lib", "../newglenn", "../titan", "../solarstorm", "."):
    _p = os.path.abspath(os.path.join(HERE, _p))
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import opsroom_parts as op  # noqa: E402
from engine_parts import Parts  # noqa: E402

STATES = ("CONTROL", "OLD", "NETWALL")
WALL_Y, DISPLAY_Z = 6.0, 2.95
ROW_Y, ROW_Z = (2.3, -0.3, -2.9), (0.0, 0.22, 0.44)
SEAT_X = (-3.68, -1.65, 1.65, 3.68)
HERO = (1, 1)
HERO_AT = (SEAT_X[HERO[1]] + op.MON[1][0], ROW_Y[HERO[0]] + op.MON[1][1], ROW_Z[HERO[0]] + op.MON_Z)
PHONE_SEAT = (1, 2)
NET_MAP, NET_PANEL = (-2.72, 5.84, 2.62), (1.46, 5.84, 2.50)


class Ctl:
    """The keyable values (a node group), in the shape the seq helpers expect of a material."""

    def __init__(self):
        self.node_tree = op.ctl_group()
        self.name = "OPS_CTL"


def _sock(R, name):
    return R["ctl"].node_tree.nodes[name].outputs[0]


def set_value(R, name, v):
    _sock(R, name).default_value = v


def _linear(idblock, path=None):
    ad = idblock.animation_data
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            for fc in (bag.fcurves if bag else ()):
                if path is None or fc.data_path.startswith(path):
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"


def key(R, name, pts, linear=False):
    s = _sock(R, name)
    for f, v in pts:
        e2f.key_socket(s, f, v)
    if linear:
        _linear(R["ctl"].node_tree, f'nodes["{name}"]')


def blink(R, i, first, last, period=16, on=9):
    mat = R["phones"][i]["mat"]
    s = mat.node_tree.nodes["glow"].outputs[0]
    e2f.key_socket(s, first - 2, 0.0)
    f = first
    while f < last:
        e2f.key_socket(s, f, 1.0)
        e2f.key_socket(s, min(f + on, last), 1.0)
        if f + on + 2 < last:
            e2f.key_socket(s, f + on + 2, 0.04)
            e2f.key_socket(s, min(f + period - 2, last), 0.04)
        f += period
    e2f.key_socket(s, last + 2, 0.0)
    _linear(mat.node_tree)


def blink_all(R, first, last, seed=3):
    rnd = random.Random(seed)
    for i in range(len(R["phones"])):
        blink(R, i, first + rnd.randint(0, 12), last, period=rnd.choice((14, 15, 16, 17)))


def spin_reels(R, first, last, rpm=40.0, fps=30):
    for i, o in enumerate(R["reels"]):
        turn = 2 * math.pi * rpm / 60 * (last - first) / fps * (1.0, 0.82, 0.93, 1.1)[i % 4]
        a = o.rotation_euler.y
        for f, v in ((first, a), (last, a + turn)):
            e2f.key(o, "rotation_euler", f, v, 1)
        _linear(o)


def lit(R, wave):
    return sum(1 for w in R["when"] if wave > w)


# ----------------------------------------------------------------------------- the room


def build_shell(col, M, old=False, tiers=True):
    P = Parts()
    P.box("carpet", (14.4, 14.4, 0.10), (0, -1.0, -0.05))
    P.box("wall", (14.4, 0.20, 4.8), (0, WALL_Y + 0.10, 2.4))
    P.box("wall", (14.4, 0.20, 4.8), (0, -8.10, 2.4))
    for s in (-1, 1):
        P.box("wall", (0.20, 14.4, 4.8), (s * 7.10, -1.0, 2.4))
        for k in range(11):                                             # upholstered panels with dark joints
            y = 5.25 - k * 1.26
            if s == 1 and k == 2:
                continue                                                # the door's bay
            for z, h in ((1.08, 1.90), (3.02, 1.90)):
                P.box("wallp" if not old else "beige2", (0.045, 1.225, h), (s * 6.975, y, z))
        P.box("black", (0.03, 14.0, 0.10), (s * 6.985, -1.0, 0.05))
    # the door: a plain leaf in a metal frame with a small dark window
    y = 5.25 - 2 * 1.26
    P.box("body", (0.05, 1.00, 2.10), (6.98, y, 1.05))
    for q in (-1, 1):
        P.box("trim", (0.09, 0.05, 2.16), (6.965, y + q * 0.53, 1.08))
    P.box("trim", (0.09, 1.11, 0.05), (6.965, y, 2.14))
    P.box("black", (0.012, 0.22, 0.60), (6.952, y + 0.20, 1.50))
    P.cyl("chrome", (6.93, y - 0.42, 1.02), (6.93, y - 0.30, 1.02), 0.010, 12)
    # ceiling: dark tiles in a grid, long thin lights
    P.box("ceil", (14.4, 14.4, 0.10), (0, -1.0, 4.65))
    for i in range(12):
        P.box("black", (0.022, 14.2, 0.012), (-6.6 + i * 1.2, -1.0, 4.597))
        P.box("black", (14.2, 0.022, 0.012), (0, -7.6 + i * 1.2, 4.596))
    for x in (-3.0, 3.0) if not old else (-4.2, 0.0, 4.2):
        for y in (-5.2, -2.8, -0.4, 2.0):
            P.box("strip", (0.10 if not old else 0.55, 1.15, 0.010), (x, y, 4.588))
            P.box("black", (0.16 if not old else 0.61, 1.21, 0.014), (x, y, 4.594))
    if tiers:
        for r in (1, 2):
            z = ROW_Z[r]
            y1 = ROW_Y[r] + 0.95
            P.box("carpet", (11.4, y1 + 7.9, 0.22), (0, (y1 - 7.9) / 2, z - 0.11))
            P.box("trim", (11.4, 0.035, 0.012), (0, y1 - 0.012, z + 0.003))
            P.box("step" if not old else "trim", (11.3, 0.006, 0.010), (0, y1 + 0.003, z - 0.030))
    return P.finish("shell", col, M, bevel={"wallp": 0.008, "beige2": 0.004})


def _frame(P, key, x0, x1, z0, z1, y, w=0.07, d=0.10):
    for x in (x0 - w / 2, x1 + w / 2):
        P.box(key, (w, d, z1 - z0 + 2 * w), (x, y, (z0 + z1) / 2))
    for z in (z0 - w / 2, z1 + w / 2):
        P.box(key, (x1 - x0, d, w), ((x0 + x1) / 2, y, z))


def _area(R, name, loc, aim, size, power, color=(1.0, 0.95, 0.88), alarm=None, spread=None):
    o = e2f.area_light(name, loc, aim, size, power, color, R["col"], spread)
    o.visible_camera = o.visible_glossy = False
    if alarm:
        op.ctl_light(o, R["ctl"].node_tree, color, alarm)
    R["lights"][name] = o
    return o


GLOW, GLOW_AMBER = (0.42, 0.86, 0.80), (1.0, 0.48, 0.12)


def _screens(R, mats, seats, proto_loc, order):
    """Screens of one console: linked meshes, the material on the object, "order" = when the alarm reaches it."""
    x0, y0, z0 = proto_loc
    out = []
    for (x, y, yaw), m, k in zip(op.MON, mats, order):
        o = bpy.data.objects.new("desk_screen", R["screen_mesh"])
        o.location = (x0 + x, y0 + y - 0.0005, z0 + op.MON_Z)
        o.rotation_euler = (0, 0, math.radians(yaw))
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = m
        o["order"] = k
        R["col"].objects.link(o)
        out.append(o)
    return out


def _desk_clutter(P, x, y, z, seed):
    rnd = random.Random(seed)
    if rnd.random() < 0.75:
        op.headset(P, (x - 0.42 + rnd.uniform(-0.05, 0.05), y - 0.24, z + op.DESK_Z), rnd.uniform(-60, 60))
    if rnd.random() < 0.7:
        op.mug(P, (x - 0.84, y - 0.20 + rnd.uniform(-0.06, 0.06), z + op.DESK_Z), rnd.choice(("mug", "mug2")), rnd.uniform(-160, -20))
    if rnd.random() < 0.6:
        op.papers(P, (x - 0.70, y - 0.02, z + op.DESK_Z), rnd.uniform(-20, 20), seed)
    if rnd.random() < 0.4:
        op.binder(P, (x + 0.42, y + 0.10, z + op.DESK_Z), rnd.uniform(-10, 25))


def build_control(R):
    col, M, G = R["col"], R["M"], R["ctl"].node_tree
    P = Parts()
    W, H = sum(op.WALL_W), op.WALL_H
    z0, z1 = DISPLAY_Z - H / 2, DISPLAY_Z + H / 2
    P.box("black", (W + 0.02, 0.05, H + 0.02), (0, WALL_Y - 0.065, DISPLAY_Z))
    _frame(P, "body", -W / 2, W / 2, z0, z1, WALL_Y - 0.09, 0.09, 0.17)
    P.box("wallp", (13.8, 0.05, 1.25), (0, WALL_Y - 0.03, 0.72))
    P.box("body", (9.6, 0.42, 0.62), (0, WALL_Y - 0.24, 0.31))                              # a low credenza under it
    P.box("desk", (9.64, 0.46, 0.030), (0, WALL_Y - 0.25, 0.635))
    for k in range(9):
        P.box("black", (0.006, 0.006, 0.56), (-4.0 + k, WALL_Y - 0.452, 0.31))
    x = -W / 2
    R["wall"] = []
    for key_, mat, w, nx in (("map", op.mat_wall_map(G, 1.15), op.WALL_W[0], 4), ("predict", op.mat_wall_predict(G, 1.15), op.WALL_W[1], 2), ("right", op.mat_wall_right(G, 1.15), op.WALL_W[2], 2)):
        o = op.tiled_screen(f"wall_{key_}", col, mat, (x + w / 2, WALL_Y - 0.10, DISPLAY_Z), w - 0.004, H, nx, 2)
        o["order"] = 0.0
        R["wall"].append(o)
        x += w
    con, cha, pho = op.console(col, M), op.chair(col, M), op.phone(col, M)
    R["screen_mesh"] = op.screen_mesh("desk_screen", op.MON_W, op.MON_H)
    lamp = op.phone_lamp_mesh()
    small = [op.mat_small(G, k, 1.25) for k in range(4)]
    hero = op.mat_hero(G, 1.25)
    R["phones"], R["desk_screens"] = [], []
    rnd = random.Random(8)
    for r in range(3):
        for s in range(4):
            loc = (SEAT_X[s], ROW_Y[r], ROW_Z[r])
            con.place(loc)
            pick = [small[(r + 2 * s + j * (1 + r % 2)) % 4] for j in range(3)]
            if (r, s) == HERO:
                pick[1] = hero
            sc = _screens(R, pick, s, loc, [min(1.0, 0.16 + 0.26 * r + 0.10 * abs(s - 1.5) + rnd.uniform(0, 0.12)) for _ in range(3)])
            R["desk_screens"] += sc
            if (r, s) == HERO:
                R["hero"], R["hero_at"] = sc[1], HERO_AT
                cha.place((loc[0] + 0.72, loc[1] - 1.10, loc[2]), 58)
            else:
                cha.place((loc[0] + rnd.uniform(-0.16, 0.16), loc[1] - 0.78 + rnd.uniform(-0.18, 0.06), loc[2]), rnd.uniform(-32, 32))
            at = Vector((loc[0] + op.PHONE_AT[0], loc[1] + op.PHONE_AT[1], loc[2] + op.DESK_Z))
            pho.place(at, op.PHONE_YAW)
            i = len(R["phones"])
            m = op.phone_lamp(i)
            o = bpy.data.objects.new(f"phone_lamp_{i}", lamp)
            o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(op.PHONE_YAW), 4, "Z")
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = m
            o.visible_shadow = False
            col.objects.link(o)
            R["phones"].append({"mat": m, "at": tuple(at), "row": r, "seat": s, "lamp": o})
            _desk_clutter(P, *loc, 100 + i)
    R["hero_phone"] = PHONE_SEAT[0] * 4 + PHONE_SEAT[1]
    P.finish("control", col, M, bevel={"body": 0.004, "wallp": 0.006, "binder": 0.004})
    _area(R, "wall_glow", (0, WALL_Y - 0.35, DISPLAY_Z), (0, -2.0, 0.8), (9.2, 2.6), 420, GLOW, GLOW_AMBER)
    _area(R, "desk_glow", (0, 0.2, 4.3), (0, -1.0, 0), (9.0, 6.5), 300, (0.50, 0.74, 1.0), (1.0, 0.62, 0.32))
    _area(R, "down_l", (-3.0, -0.8, 4.5), (-3.0, -0.6, 0), (0.5, 7.0), 460, (1.0, 0.90, 0.78), spread=100)
    _area(R, "down_r", (3.0, -0.8, 4.5), (3.0, -0.6, 0), (0.5, 7.0), 460, (1.0, 0.90, 0.78), spread=100)
    _area(R, "back_rim", (0, -7.4, 3.9), (0, -2.0, 0.8), (8.0, 0.6), 260, (0.62, 0.78, 1.0))
    _area(R, "wall_wash", (0, 4.2, 4.5), (0, WALL_Y, 2.6), (13.0, 0.3), 110, (0.60, 0.76, 1.0), (1.0, 0.70, 0.45))


def build_old(R):
    col, M, G = R["col"], R["M"], R["ctl"].node_tree
    P = Parts()
    w, h, z = 4.2, 2.2, 2.70
    P.box("black", (w + 0.02, 0.05, h + 0.02), (0, WALL_Y - 0.065, z))
    _frame(P, "beige", -w / 2, w / 2, z - h / 2, z + h / 2, WALL_Y - 0.09, 0.12, 0.20)
    for k in range(5):                                                  # low cabinets under the display
        x = -2.24 + k * 1.12
        P.box("beige", (1.10, 0.56, 0.98), (x, WALL_Y - 0.36, 0.57))
        P.box("black", (1.04, 0.50, 0.08), (x, WALL_Y - 0.34, 0.04))
        P.box("beige2", (1.02, 0.014, 0.50), (x, WALL_Y - 0.645, 0.38))
        P.box("trim", (1.02, 0.010, 0.24), (x, WALL_Y - 0.643, 0.85))
        P.box("trim", (0.12, 0.022, 0.014), (x, WALL_Y - 0.658, 0.58))
        for i in range(18):
            P.cyl(("lamp_a", "lamp_off", "lamp_g", "lamp_off", "lamp_off")[(i * 7 + k * 3) % 5], (x - 0.44 + i * 0.0518, WALL_Y - 0.646, 0.90), (x - 0.44 + i * 0.0518, WALL_Y - 0.656, 0.90), 0.010, 12)
            P.box("black", (0.022, 0.012, 0.034), (x - 0.44 + i * 0.0518, WALL_Y - 0.650, 0.81))
    o = op.tiled_screen("old_wall", col, op.mat_crt(G, 3, 1.1), (0, WALL_Y - 0.10, z), w, h, 1, 1, 0.0)
    tape, lamps, con, cha = op.tape_cabinet(col, M), op.lamp_cabinet(col, M), op.old_console(col, M), op.chair(col, M)
    reels = [op.reel_meshes("reel_full", col, M, 0.95), op.reel_meshes("reel_part", col, M, 0.35)]
    R["reels"], R["old_wall"] = [], o
    rnd = random.Random(4)
    y = WALL_Y - 0.62
    for k, x in enumerate((-5.72, -4.92, -4.12, -3.32, 3.32, 4.12, 4.92, 5.72)):
        if k in (0, 7):
            lamps.place((x, y, 0))
            continue
        tape.place((x, y, 0))
        for j, at in enumerate(op.REEL_AT):
            objs = reels[(j + (k % 2)) % 2].place((x + at[0], y + at[1], at[2]))
            root = e2f.empty(f"reel_{k}_{j}", (x + at[0], y + at[1], at[2]), col)
            for q in objs:
                q.parent = root
                q.matrix_world = Matrix.Identity(4)
                q.location = (0, 0, 0)
            root.rotation_euler = (0, rnd.uniform(0, 6), 0)
            R["reels"].append(root)
    tube = op.screen_mesh("tube_face", op.CRT_W, op.CRT_H, bulge=0.024, n=16)
    mats = [op.mat_crt(G, k, 1.5) for k in range(3)]
    R["tubes"] = []
    for r in range(2):
        for s in range(4):
            loc = (SEAT_X[s], ROW_Y[r], ROW_Z[r])
            con.place(loc)
            for j, (x, yy, yaw) in enumerate(op.CRT):
                o = bpy.data.objects.new("tube_face", tube)
                a = math.radians(yaw)
                o.location = Vector(loc) + Vector((x, yy, op.CRT_Z)) + Matrix.Rotation(a, 3, "Z") @ Vector((0, -0.002, 0))
                o.rotation_euler = (0, 0, a)
                o.material_slots[0].link = "OBJECT"
                o.material_slots[0].material = mats[(s + j + r) % 3]
                col.objects.link(o)
                R["tubes"].append(o)
            cha.place((loc[0] + rnd.uniform(-0.15, 0.15), loc[1] - 0.85, loc[2]), rnd.uniform(-35, 35))
            if rnd.random() < 0.8:
                op.papers(P, (loc[0] + rnd.uniform(-0.05, 0.05), loc[1] - 0.10, loc[2] + op.DESK_Z), rnd.uniform(-20, 20), r * 4 + s)
            if rnd.random() < 0.5:
                op.mug(P, (loc[0] + 0.12, loc[1] + 0.12, loc[2] + op.DESK_Z), "mug", -90)
    P.finish("old", col, M, bevel={"beige": 0.01})
    _area(R, "wall_glow", (0, WALL_Y - 0.4, z), (0, 0, 0.8), (4.0, 2.0), 110, (0.30, 1.0, 0.45))
    for i, x in enumerate((-4.2, 0.0, 4.2)):
        _area(R, f"tube_{i}", (x, -0.8, 4.5), (x, 0.4, 0), (0.7, 8.0), 270, (1.0, 0.88, 0.68))
    for s in (-1, 1):
        _area(R, f"cab_{s}", (s * 4.0, 3.2, 4.3), (s * 4.5, WALL_Y - 0.9, 1.3), (3.2, 0.5), 200, (1.0, 0.90, 0.72))


def build_netwall(R):
    col, M, G = R["col"], R["M"], R["ctl"].node_tree
    P = Parts()
    bw, bh = op.GB_BOARD
    mx, my, mz = NET_MAP
    P.box("wallp", (13.8, 0.05, 4.4), (0, WALL_Y - 0.03, 2.25))
    P.box("board", (bw, 0.06, bh), (mx, my + 0.03, mz))
    _frame(P, "body", mx - bw / 2, mx + bw / 2, mz - bh / 2, mz + bh / 2, my, 0.05, 0.11)
    M["land"] = op._shell("ops_land", (0.022, 0.055, 0.085), 0.42)
    M["land2"] = op._shell("ops_land2", (0.012, 0.020, 0.028), 0.50)
    M["coast"] = e2f.mat_plain("ops_coast", (0.10, 0.45, 0.75), rough=0.5, emission=0.9)
    M["coast2"] = e2f.mat_plain("ops_coast2", (0.05, 0.12, 0.18), rough=0.5, emission=0.25)
    rings = op.gb_land("gb", col, "gb", M["land"], M["coast"], (mx, my, mz), 0.022)
    op.gb_land("gb_other", col, "other", M["land2"], M["coast2"], (mx, my, mz), 0.010)
    S = op.network_sites(rings)
    rnd = random.Random(16)
    # when each site goes into alarm: a few at first, then in bursts
    when = []
    for i in range(len(S)):
        t = rnd.random() ** 0.75
        t = 0.02 + 0.95 * (0.35 * t + 0.65 * (math.floor(t * 9) + rnd.random() ** 2) / 9)
        when.append(t if rnd.random() < 0.91 else 1.5)
    R["sites"], R["when"] = [(mx + x, mz + z) for x, z in S], when
    red = [1.0 if rnd.random() < 0.10 else 0.0 for _ in S]
    yf = my - 0.022
    items = [(mx + x, mz + z, w, c, 1.0) for (x, z), w, c in zip(S, when, red)]
    op.lamp_field("site_lamps", col, G, items, op.disc_maker(0.0115, yf, yf - 0.008), 3.0, off=(0.03, 0.22, 0.34), glow_off=0.55)
    op.lamp_field("site_halos", col, G, items, op.disc_maker(0.062, yf - 0.010, yf - 0.010, 18), 0.75, halo=True)
    # the lamp panel
    nx, ny, px, pz = 24, 13, 0.212, 0.186
    cx, cy, cz = NET_PANEL
    P.box("black", (nx * px + 0.08, 0.05, ny * pz + 0.08), (cx, cy + 0.035, cz))
    _frame(P, "body", cx - nx * px / 2 - 0.04, cx + nx * px / 2 + 0.04, cz - ny * pz / 2 - 0.04, cz + ny * pz / 2 + 0.04, cy, 0.05, 0.13)
    cells = []
    order = list(range(len(S)))
    rnd.shuffle(order)
    for k in range(nx * ny):
        i = order[k] if k < len(order) else None
        cells.append((cx + (k % nx - (nx - 1) / 2) * px, cz + (k // nx - (ny - 1) / 2) * pz, when[i] if i is not None else 1.5, red[i] if i is not None else 0.0, rnd.uniform(0.62, 1.0)))
    op.lamp_field("alarm_tiles", col, G, cells, op.tile_maker(px - 0.022, pz - 0.022, cy + 0.01, cy - 0.022), 0.72, off=(0.050, 0.056, 0.060), glow_off=0.03)
    P.box("body", (nx * px + 0.18, 0.05, 0.34), (cx, cy + 0.02, cz + ny * pz / 2 + 0.30))
    title = e2f.mat_plain("ops_title", (0.75, 0.86, 0.95), rough=0.5, emission=0.75)
    e2f.text("net_title", "TIMING ALARMS", 0.235, (cx - nx * px / 2, cy - 0.012, cz + ny * pz / 2 + 0.215), 0.0, col, title, extrude=0.004, align="LEFT")
    # one row of desks in front
    con, cha = op.console(col, M), op.chair(col, M)
    R["screen_mesh"] = op.screen_mesh("desk_screen", op.MON_W, op.MON_H)
    small = [op.mat_small(G, k, 1.0) for k in range(3)]
    R["desk_screens"] = []
    for s in range(4):
        loc = (SEAT_X[s], 1.6, 0.0)
        con.place(loc)
        R["desk_screens"] += _screens(R, [small[(s + j) % 3] for j in range(3)], s, loc, (0.3, 0.4, 0.5))
        cha.place((loc[0] + rnd.uniform(-0.2, 0.2), loc[1] - 0.82, 0.0), rnd.uniform(-35, 35))
        _desk_clutter(P, *loc, 60 + s)
    P.finish("netwall", col, M, bevel={"body": 0.004, "board": 0.002})
    _area(R, "wall_wash", (0, 3.6, 4.45), (0, WALL_Y, 2.2), (9.5, 0.5), 260, (0.72, 0.85, 1.0))
    _area(R, "desk_glow", (0, 1.0, 4.3), (0, 1.0, 0), (9.0, 3.5), 220, (0.50, 0.72, 1.0))
    _area(R, "down", (0, -0.6, 4.5), (0, 0.6, 0), (7.0, 0.6), 380, (1.0, 0.90, 0.78))


def build_opsroom(state="CONTROL"):
    if state not in STATES:
        raise SystemExit(f"unknown state {state}: {STATES}")
    col = e2f.collection("opsroom")
    M = op.materials(old=state == "OLD")
    M["board"] = op._shell("ops_board", (0.006, 0.009, 0.013), 0.30)
    R = {"state": state, "col": col, "M": M, "ctl": Ctl(), "lights": {}}
    build_shell(col, M, old=state == "OLD", tiers=state != "NETWALL")
    {"CONTROL": build_control, "OLD": build_old, "NETWALL": build_netwall}[state](R)
    e2f.world(bpy.context.scene, (0.006, 0.008, 0.012))
    return R


# ----------------------------------------------------------------------------- cameras

_HX, _HY, _HZ = HERO_AT
_PH = (SEAT_X[PHONE_SEAT[1]] + op.PHONE_AT[0], ROW_Y[PHONE_SEAT[0]] + op.PHONE_AT[1], ROW_Z[PHONE_SEAT[0]] + op.DESK_Z)
_ROW = _HZ + op.MON_H * (0.5 - op.LIST_Y0 - (op.LIST_HL + 0.5) * op.LIST_RH)          # height of the highlighted line
VIEWS = {
    # state: [(camera name, target, az, dist, height, lens, f-stop)]
    "CONTROL": [
        ("wide", (0.0, 3.0, 1.75), 90, 9.3, 0.95, 33, 8.0),
        ("aisle", (0.6, 3.2, 1.75), 64, 9.0, 0.85, 32, 8.0),
        ("phones", (0.9, 1.0, 1.05), 72, 6.0, 2.55, 30, 8.0),
        ("wall", (0.0, 5.9, 2.62), 90, 8.6, -0.10, 32, 8.0),
        ("wall_upload", (3.0, 5.9, 2.78), 97, 4.6, -0.2, 32, 8.0),
        ("phone", (_PH[0] - 0.03, _PH[1] + 0.02, _PH[2] + 0.10), 62, 0.92, 0.27, 42, 4.0),
        ("monitor", (_HX, _HY, _HZ - 0.045), 90, 0.98, 0.03, 42, 5.6),
        ("listing", (_HX, _HY, _HZ - 0.045), 82, 0.98, 0.03, 42, 5.6),
        ("value", (_HX - 0.133, _HY, _ROW - 0.012), 94, 0.37, 0.01, 45, 11.0),
    ],
    "OLD": [
        ("room", (-2.2, 4.2, 1.62), 60, 6.5, 0.50, 28, 8.0),
        ("reels", (-4.0, 5.0, 1.30), 60, 2.7, 0.22, 35, 5.6),
        ("tube", (SEAT_X[1] - 0.45, ROW_Y[0] + 0.1, 0.98), 66, 1.55, 0.35, 38, 4.0),
    ],
    "NETWALL": [
        ("wall", (0.0, 5.8, 2.66), 90, 8.7, -0.15, 33, 8.0),
        ("map", (-2.55, 5.8, 2.42), 80, 4.2, -0.15, 36, 5.6),
        ("lamps", (0.6, 5.8, 2.35), 52, 4.6, -0.10, 35, 4.0),
    ],
}


def view(state, name):
    n, t, az, d, h, lens, f = next(v for v in VIEWS[state] if v[0] == name)
    return {"target": tuple(t), "az": az, "dist": d, "height": h, "lens": lens, "fstop": f}


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8)
    rig.cam.data.clip_start = 0.02
    rig.cam.data.dof.use_dof = fstop is not None
    rig.pose(0, target, az, dist, height)
    return rig


def settings(scene):
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    e2f.world(scene, (0.006, 0.008, 0.012))


# the stills: (view, {value: number}, phones: None, "one" or "all")
STILLS = {
    "CONTROL": [("wide", {}, None), ("aisle", {"alarm": 1}, "all"), ("wall", {"page": 1}, None), ("wall_upload", {"page": 1, "rows": 0.56, "predict": 1}, None),
                ("phone", {}, "one"), ("monitor", {"row_amber": 1}, None), ("listing", {"hero_page": 1, "hl": 1}, None), ("value", {"hero_page": 1, "hl": 1, "fix": 1}, None),
                ("wide", {"alarm": 1}, "all"), ("wall", {"page": 1, "track": 0.55, "predict": 0.5, "drift": 0.45, "rows": 0.0}, None), ("wide", {"alarm": 0.45}, None), ("phones", {"alarm": 1}, "all")],
    "OLD": [("room", {}, None), ("reels", {}, None), ("tube", {}, None)],
    "NETWALL": [("wall", {"wave": 0.12}, None), ("wall", {"wave": 1.0}, None), ("map", {"wave": 0.7}, None), ("lamps", {"wave": 1.0}, None)],
}


def _step(sock, f, v):
    e2f.key_socket(sock, f, v)
    e2f.key_socket(sock, f + 0.9, v)


if __name__ == "__main__":
    import time
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(os.getcwd(), "out/gpsdown/r3d/sets/opsroom/opsroom.blend")
    STATE = argv[argv.index("--state") + 1].upper() if "--state" in argv else "CONTROL"
    t0 = time.time()
    shots = STILLS[STATE]
    scene = e2f.reset(frames=len(shots))
    settings(scene)
    R = build_opsroom(STATE)
    for i, (name, vals, ring) in enumerate(shots):
        p = view(STATE, name)
        e2f.cut_to(scene, camera(f"cam_{i}_{name}", p["target"], p["az"], p["dist"], p["height"], p["lens"], p["fstop"]), i)
        for k, v in op.CTL_DEFAULTS.items():
            _step(_sock(R, k), i, vals.get(k, v))
        for j, ph in enumerate(R.get("phones", ())):
            on = ring == "all" and (j * 7) % 5 != 0 or ring == "one" and j == R["hero_phone"]
            _step(ph["mat"].node_tree.nodes["glow"].outputs[0], i, 1.0 if on else 0.0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    faces = sum(len(o.data.polygons) for o in scene.objects if o.type == "MESH")
    print("SAVED", OUT, STATE, [s[0] for s in shots], f"built in {time.time() - t0:.0f} s, {faces} faces, sites {len(R.get('sites', ()))}, lit {lit(R, 1.0) if 'when' in R else ''}")
