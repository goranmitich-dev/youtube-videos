"""Titan (video 15, photoreal remake), chapter 3 "Why carbon fiber?": shots 22-33, video frames 2582-4380 (1799 frames).

Frames here are chapter-local (0 = video frame 2582; see seq.py). Nine scenes, one .blend each:
  desk_company  DESK, the company card, then the list of three needs ticks in       shot 22
  lab_tube      LAB, the carbon tube on its turntable                                shot 23
  desk_quote24  DESK, the quote card                                                 shot 24
  lab_pull      LAB, a bundle of fibers pulled in a small bench test frame           shot 25 (the frame is built here)
  tab_race      TABLE, the race car and the fishing rod                              shot 26
  lab_slice     LAB, the five-layer wall squeezed, the inner layers bow              shot 27 (showpiece, the approved pilot)
  lab_build     LAB, cylinder, rings, domes, 18 bolts, window, tag: ONE camera       shots 28, 29, 30 (showpiece, pilot)
  tank_window   TABLE, the water column from 1,000 m down to the Titanic             shot 31
  desk_goal     DESK, the design-goal card, then the ringed safety factor            shots 32, 33

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch03.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch03 --stills --scene lab_build --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. In the LAB they are crisp mid-air labels
(shot 30's are on the inspection tag tied to the window ring, as in the pilot); on the DESK and the TABLE they are
printed on papers.py's props and on tags. Shots 27-30 keep the pilot's cameras, word cues and moves
(blender/titan_pilot/build.py), except that rings and tag come in from outside the frame instead of appearing in it.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(3)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def wipe_on(obj, a, b, suffix, soft=0.003):
    """Print a line of ink from left to right in frames a..b (a wipe along the object's own X)."""
    bpy.context.view_layer.update()
    xs = [v[0] for v in obj.bound_box]
    mat = seq.add_reveal(seq.own_material(obj, suffix), "OBJECT", soft=soft)
    x0, x1 = min(xs) - soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)


def desk_pose(target, width, elev=60.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters of the desk at the target (papers.view_of as a pose)."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def desk_set():
    import desk
    return desk.build_desk(None, dressing="back")["top"]


def quiet_screens(k):
    """Turn the room's monitors down to `k` of their brightness and its indicator lamps to a third of that, so that
    they do not glitter through the mid-air words in front of them."""
    for m in bpy.data.materials:
        if not m.name.startswith(("scr_", "led_")) or not m.node_tree:
            continue
        power = m.node_tree.nodes.get("power")
        if power:
            power.outputs[0].default_value *= k
            continue
        for n in m.node_tree.nodes:
            if n.type == "EMISSION":
                sock = n.inputs["Strength"]
                if sock.is_linked:
                    sock = sock.links[0].from_node.outputs[0]
                sock.default_value *= k * 0.33


def ride_focus(cam, texts, a, b, at):
    """Labels made with follow=True for frame `at` keep their place in the picture; this also keeps them in focus
    while the camera travels: their distance follows the focus distance (every 3 frames, a..b)."""
    def dist(f):
        m, _ = cam.view(f)
        return (cam.rig.pivot.matrix_world.translation - m.translation).length
    d0 = dist(at)
    hold = e2f.empty(texts[0].name + "_hold", (0, 0, 0))
    hold.parent = cam.rig.cam
    for o in texts:
        o.parent = hold
    seq.keys(hold, "scale", [(f, (dist(f) / d0,) * 3) for f in list(range(a, b, 3)) + [b]], linear=True)


def lab_base(light, screens=0.45):
    """The empty lab with one state's lights: (collection, materials, lights)."""
    import lab
    col = e2f.collection("lab_set")
    M = lab.materials()
    lab.build_room(col, M)
    quiet_screens(screens)
    return col, M, lab.light_lab(col, light)


# ============================================================================= desk_company: shot 22


def scene_desk_company(scene):
    import papers as pp
    z = desk_set()
    s, beat = S(22), S(22).beats[0]
    pp.company_card().at(-0.150, -0.105, z + 0.0004, turn=2.0)
    need = pp.requirements_list().at(0.090, -0.115, z + 0.0012, turn=-1.5)
    need.root.scale = (1.15,) * 3
    head = next(o for o in need.root.children if o.type == "FONT" and o.data.body == s.text)
    head.scale = tuple(v * 1.10 for v in head.scale)          # as wide as the rule under it
    seq.slide(need.root, s.a - 6, s.a + 22, (0.42, -0.02, 0.0))
    cues = [W("five", beat.f), W("light", beat.f), W("cheap", beat.f)]
    for i, (item, tk, f) in enumerate(zip(need["items"], need["ticks"], cues)):
        wipe_on(item, f - 6, f + 8, f"need{i}")
        pp.key_draw(tk, f + 9, f + 16)
    cam = seq.Cam(scene, "cam_22", lens=55, fstop=8.0, clip=(0.03, 60.0)).cut(s.a)
    cam.path([
        (s.a, desk_pose((-0.120, -0.112, z), 0.33, 62, 94)),
        (s.a + 32, desk_pose((0.074, -0.132, z), 0.385, 62, 91)),
        (s.last, desk_pose((0.086, -0.134, z), 0.355, 64, 88)),
    ])


# ============================================================================= lab_tube: shot 23


def scene_lab_tube(scene):
    import hull
    s = S(23)
    col, M, _ = lab_base("HULL")
    tube = hull.build_tube("tube", col, M)
    seq.spin(tube["rotor"], [(s.a - 2, 0.8), (s.b + 2, 0.8)])
    cam = seq.shot_cam(scene, s, pose((-0.42, 0.0, 1.27), 66, 3.75, 1.05, lens=50, fstop=2.0), pose((-0.40, 0.0, 1.29), 57, 3.25, 0.92))
    seq.labels(cam, s.last, words(s.text, "THE CHOICE:", "CARBON FIBER"), [W("chose"), W("carbon", s.a)], x=-0.40, y=0.085, size=0.066, small=1.25, near=0.0,
               col=col, name="choice", follow=True, edge=0.05)


# ============================================================================= desk_quote24: shot 24


def scene_desk_quote24(scene):
    import papers as pp
    z = desk_set()
    s = S(24)
    q = pp.quote24().at(0.0, -0.110, z + 0.0004, turn=1.5)
    seq.slide(q.root, s.a - 18, s.a + 12, (0.40, 0.03, 0.0))
    # a pen underlines the quote as it is read out
    bpy.context.view_layer.update()
    f0, f1 = W("better", s.a), W("tension", s.a) + 10
    n = len(q["lines"])
    for i, ln in enumerate(q["lines"]):
        xs = [v[0] + ln.location.x for v in ln.bound_box]
        y = ln.location.y - 0.0052
        x0, x1 = min(xs), max(xs)
        pen = pp.line(q.root, [(x0 + (x1 - x0) * k / 12, y + 0.0005 * math.sin(k * 1.9)) for k in range(13)], 0.0007, pp.mat("ink_red"), q["top"], f"underline_{i}")
        pp.key_draw(pen, f0 + (f1 - f0) * i / n, f0 + (f1 - f0) * (i + 1) / n)
    seq.shot_cam(scene, s, desk_pose((0.0, -0.122, z), 0.305, 60, 95), desk_pose((0.0, -0.122, z), 0.255, 64, 88), clip=(0.03, 60.0))


# ============================================================================= lab_pull: shot 25

FIB_L, FIB_Z = 0.19, 0.20          # half the free length of the bundle; its height over the bench
PULL = 0.016                       # how far each grip travels
BAR_W = 0.40


def fiber_bundle(col, n=300, pts=26, seed=25):
    """Loose carbon fibers between two grips: one curve object along X, straight and tight as built; the shape key
    "slack" lets them hang and spread. Returns (object, key)."""
    rnd = random.Random(seed)
    cu = bpy.data.curves.new("fibers", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = 0.00095, 1
    loose = []
    for _ in range(n):
        a, r = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.random())
        y, z = 0.033 * r * math.cos(a), 0.0165 * r * math.sin(a)
        sag, dy = abs(rnd.gauss(0.026, 0.016)), rnd.gauss(0, 0.014)
        wob, ph = rnd.uniform(0.0005, 0.0030), rnd.uniform(0, 6.28)
        sp = cu.splines.new("POLY")
        sp.points.add(pts - 1)
        for k, p in enumerate(sp.points):
            t = k / (pts - 1)
            x = (2 * t - 1) * (FIB_L + 0.012)
            h = math.sin(math.pi * t)
            neck = 1.0 - 0.15 * h
            p.co = (x, y * neck, z * neck, 1.0)
            loose.append((x, y * (1 + 0.35 * h) + dy * h * h + wob * h * math.sin(7 * t + ph), z - sag * h * h + wob * h * math.cos(9 * t + ph)))
    m = e2f.mat_plain("fiber", (0.020, 0.021, 0.024), rough=0.30, **{"Coat Weight": 0.6, "Coat Roughness": 0.15})
    cu.materials.append(m)
    o = e2f.link(bpy.data.objects.new("fibers", cu), col)
    o.shape_key_add(name="Basis")
    key = o.shape_key_add(name="slack")
    for kp, co in zip(key.data, loose):
        kp.co = co
    return o, key


def pull_frame(col, M, at):
    """A small horizontal tensile frame on the bench: two end posts, two guide rods, a grip on a carriage at each end
    (pulled outward by a ram), and a readout with a plain load bar behind. `at` = middle of its underside.
    Returns {"grips": [left, right] empties, "arrows": [...], "bar": fill object (scale.x 0..1)}."""
    import engine_parts as ep
    root = e2f.empty("pull", at, col)
    P = ep.Parts()
    P.box("h_white", (1.10, 0.24, 0.030), (0, 0, 0.015))
    for sx in (-1, 1):
        P.box("h_dark", (0.050, 0.21, 0.27), (sx * 0.51, 0, 0.165))
        P.cyl("h_steel", (sx * 0.535, 0, FIB_Z), (sx * 0.60, 0, FIB_Z), 0.040, 32)
        for sy in (-1, 1):
            P.cyl("h_steel", (sx * 0.535, sy * 0.075, 0.075), (sx * 0.546, sy * 0.075, 0.075), 0.020, 6)
            P.cyl("h_dark", (sx * 0.50, sy * 0.10, 0.03), (sx * 0.50, sy * 0.10, 0.034), 0.010, 6)
    for sy in (-1, 1):
        P.cyl("h_bright", (-0.51, sy * 0.075, 0.075), (0.51, sy * 0.075, 0.075), 0.011, 20)
    # the readout behind the bundle
    rz, ry = 0.375, 0.115
    P.box("h_dark", (BAR_W + 0.07, 0.030, 0.092), (0, ry, rz))
    for sx in (-1, 1):
        P.box("h_dark", (0.022, 0.022, 0.32), (sx * 0.17, ry + 0.012, 0.18))
    P.box("h_black", (BAR_W + 0.012, 0.002, 0.036), (0, ry - 0.0158, rz + 0.008))
    for k in range(11):
        P.box("pull_tick", (0.0022, 0.0012, 0.014 if k % 5 == 0 else 0.008), (-BAR_W / 2 + BAR_W * k / 10, ry - 0.0156, rz - 0.024))
    MM = dict(M)
    MM["pull_tick"] = e2f.mat_plain("pull_tick", (0.6, 0.62, 0.62), rough=0.6, emission=0.25)
    P.finish("pull_body", col, MM, root, bevel={"h_white": 0.004, "h_dark": 0.003})
    fill = e2f.box("pull_fill", (1.0, 0.0012, 0.028), (0.5, 0, 0), col, seq.flat_mat("pull_fill", (0.10, 0.80, 1.0), 1.5), bevel=0)
    bar = e2f.empty("pull_bar", (-BAR_W / 2, ry - 0.0178, rz + 0.008), col)
    bar.parent = root
    fill.parent = bar
    grips, arrows = [], []
    for sx in (-1, 1):
        g = e2f.empty(f"grip_{sx}", (sx * FIB_L, 0, 0), col)
        g.parent = root
        P = ep.Parts()
        x = sx * 0.045
        P.box("h_stand", (0.085, 0.20, 0.040), (x, 0, 0.075))
        P.box("h_stand", (0.045, 0.060, 0.10), (sx * 0.070, 0, 0.140))
        for s in (-1, 1):                                    # the two jaws, bolted together over the bundle
            P.box("h_steel", (0.075, 0.086, 0.030), (sx * 0.0375, 0, FIB_Z + s * 0.0390))
            P.box("h_steel", (0.070, 0.070, 0.008), (sx * 0.0355, 0, FIB_Z + s * 0.0205))
        for dx in (0.018, 0.057):
            for sy in (-1, 1):
                P.cyl("h_bright", (sx * dx, sy * 0.034, FIB_Z + 0.054), (sx * dx, sy * 0.034, FIB_Z + 0.064), 0.0085, 6)
        P.cyl("h_bright", (sx * 0.075, 0, FIB_Z), (sx * 0.32, 0, FIB_Z), 0.017, 28)       # the ram's rod
        P.finish(f"grip_parts_{sx}", col, M, g, bevel={"h_stand": 0.003, "h_steel": 0.003, "h_bright": 0.0008})
        grips.append(g)
    import hull
    for sx, g in zip((-1, 1), grips):                        # a pull arrow over each ram, its tail on the grip
        tail = e2f.empty(f"pull_arrow_{sx}", (sx * 0.060, -0.02, FIB_Z + 0.098), col)
        tail.parent = g
        a = hull.build_arrows(f"pullarrow{sx}", col, M, (0, 0, 0), [(-sx, 0, 0)], 0.0)[0]
        a.parent = tail
        a.location = (sx * 0.25, 0, 0)
        arrows.append(tail)
    return {"root": root, "grips": grips, "arrows": arrows, "bar": bar}


def scene_lab_pull(scene):
    import lab
    s, beat = S(25), S(25).beats[0]
    col, M, lights = lab_base("BENCH")
    glass = bpy.data.objects["lab_win_glass"]                # the far window mirrors a lamp right behind the words
    glass.hide_render = glass.hide_viewport = True
    bx, by, bz = lab.BENCH[0], lab.BENCH[1], lab.BENCH_TOP
    R = pull_frame(col, M, (bx, by, bz))
    fib, slack = fiber_bundle(col)
    fib.parent = R["root"]
    fib.location = (0, 0, FIB_Z)
    for name, loc, size, p, c in (("fib_glint", (bx + 0.2, by + 0.55, bz + 1.15), (1.0, 0.12), 34, (0.85, 0.93, 1.0)), ("fib_front", (bx - 0.9, by - 1.1, bz + 0.9), (0.8, 0.5), 16, (1.0, 0.95, 0.88))):
        li = e2f.area_light(name, loc, (bx, by, bz + FIB_Z), size, p, c, col)
        li.visible_camera = False
    # the load: the slack comes out as the problem is named, then the pull grows on the beat and the fibers hold
    f_a, f_b = W("engineering", s.a), W("famous", s.a)
    f_c, f_d = beat.f, W("strong", s.a) + 6
    load = [(s.a, 0.02), (f_a, 0.03), (f_b, 0.30), (f_c - 4, 0.38), (f_d, 0.96), (s.last, 0.97)]
    seq.keys(R["bar"], "scale", [(f, (v * BAR_W, 1, 1)) for f, v in load])
    out = [(s.a, 0.0), (f_a, 0.0), (f_b, 0.62), (f_c - 4, 0.68), (f_d, 1.0), (s.last, 1.0)]
    for sx, g in zip((-1, 1), R["grips"]):
        seq.keys(g, "location", [(f, (sx * (FIB_L + PULL * (v - 1.0)), 0, 0)) for f, v in out])
    seq.keys(fib, "scale", [(f, (1.0 + PULL * (v - 1.0) / FIB_L, 1, 1)) for f, v in out])
    seq.keys(slack, "value", [(s.a, 1.0), (f_a, 1.0), (f_b, 0.10), (f_c - 4, 0.06), (f_c + 14, 0.0)])
    for a in R["arrows"]:
        k0, k1 = 0.40, 0.72
        e2f.visible(a, f_b - 14, None)
        seq.keys(a, "scale", [(f_b - 14, (0.001,) * 3), (f_b - 2, (k0,) * 3), (f_c - 4, (k0,) * 3), (f_d, (k1, 0.66, 0.66))])
    cam = seq.Cam(scene, "cam_25", lens=50, fstop=5.6).cut(s.a)
    c = (bx, by, bz + 0.265)
    cam.path([
        (s.a, pose(c, 112, 1.22, 0.30, lens=50, fstop=2.8)),
        (f_c - 6, pose(c, 97, 1.30, 0.22, lens=50, fstop=2.8)),
        (s.last, pose(c, 84, 1.36, 0.20, lens=50, fstop=2.8)),
    ])
    L = dict(col=col, follow=True, edge=0.05, near=0.06)
    seq.labels(cam, f_c - 6, words(s.text, "CARBON FIBER:", "FAMOUS IN TENSION"), [W("carbon", s.a), f_b], hide=f_c - 1, y=0.415, size=0.062, small=1.0, name="famous", **L)
    seq.labels(cam, s.last, beat.text, f_c + 1, y=0.385, size=0.078, name="pull_strong", **L)


# ============================================================================= tab_race: shot 26


def scene_tab_race(scene):
    import table
    import tank
    s = S(26)
    t = table.build_table(lamp=False, key=16.0, key_from=(-1.2, -1.8, 1.3), key_aim=(0.0, 0.0, 0.05), rim=1.4, rim_aim=(0, 0, 0.05), front=False, back=("jars", "cup", "books", "rolls"))
    d = tank.sport_pair(t["col"], (0.0, -0.08, 0.0))
    assert [bpy.data.objects[o.name + "_text"].data.body for o in d["tags"]] == s.text.split(" · ")
    f0, f1 = W("cars", s.a) + 2, W("rods", s.a) + 2
    cam = seq.Cam(scene, "cam_26", lens=50, fstop=4.0).cut(s.a)
    cam.path([
        (s.a, pose((-0.19, -0.13, 0.022), 104, 0.56, 0.165, lens=50, fstop=4.0)),
        (f0, pose((-0.17, -0.13, 0.024), 99, 0.55, 0.160, lens=50, fstop=4.0)),
        (f1, pose((0.150, -0.12, 0.042), 91, 0.66, 0.150, lens=50, fstop=4.0)),
        (s.last, pose((0.168, -0.12, 0.044), 88, 0.65, 0.145, lens=50, fstop=4.0)),
    ])


# ============================================================================= lab_slice: shot 27


def scene_lab_slice(scene):
    import hull
    s = S(27)
    col, M, _ = lab_base("SLICE")
    sl = hull.build_slice("slice", col, M)
    Z = hull.AXIS_Z
    f_out, f_sep, f_buck = W("outside", s.a), W("separate", s.a), W("buckle", s.a)
    R = hull.R_OUT
    for a in sl["arrows"]:                                   # in from the dark, touch the wall, lean on it as it gives
        at = lambda r, a=a: tuple(hull.arrow_at(a, r))       # noqa: E731
        e2f.pop(a, f_out - 14, 10)
        seq.keys(a, "location", [(f_out - 14, at(R + 0.20)), (f_out - 2, at(R + 0.20)), (f_out + 22, at(R + 0.035)), (f_sep, at(R + 0.035)), (f_buck + 24, at(R + 0.012))])
    for k in sl["bow"]:
        seq.keys(k, "value", [(f_sep - 2, 0.0), (f_sep + 20, 0.30), (f_buck, 0.34), (f_buck + 24, 1.0)])
    seq.val_keys(M["h_gap"], "glow", [(f_sep - 6, 0.0), (f_sep + 16, 1.4), (s.last, 1.0)])
    H = hull.SLICE_HALF
    cam = seq.Cam(scene, "cam_27", lens=50, fstop=2.8).cut(s.a)
    cam.path([
        (s.a, pose((0.0, 0.0, 1.02), -11, 5.0, 0.42, lens=50, fstop=2.8)),
        (f_out + 30, pose((H, 0.30, 1.48), -9, 2.7, 0.26, lens=50, fstop=2.8)),
        (s.last, pose((H, 0.47, 1.59), -6, 1.45, 0.15, lens=50, fstop=2.8)),
    ])
    txt = seq.labels(cam, s.last, words(s.text, "SQUEEZE:", "LAYERS CAN", "SEPARATE", "AND BUCKLE"), [s.a + 4, W("layers", s.a), f_sep, f_buck], x=-0.44, y=0.315, size=0.060, small=1.0,
               near=0.0, col=col, name="squeeze", follow=True, edge=0.05)
    ride_focus(cam, txt, s.a, s.last, s.last)


# ============================================================================= lab_build: shots 28, 29, 30 (one camera)


def window_tag(col, M, lines, dome, at_world, ring_point):
    """The inspection tag tied to the window ring (the pilot's, a little larger), riding on the dome. lines = its three
    printed lines. Returns the last line's text object."""
    w, h = 0.30, 0.33
    manila = e2f.mat_plain("tag_manila", (0.55, 0.42, 0.22), rough=0.75)
    ink = e2f.mat_plain("tag_ink", (0.012, 0.010, 0.010), rough=0.6)
    red = e2f.mat_plain("tag_red", (0.30, 0.012, 0.010), rough=0.55)
    twine = e2f.mat_plain("tag_twine", (0.30, 0.24, 0.16), rough=0.9)
    root = e2f.empty("win_tag", at_world, col)
    root.rotation_euler = (rad(-3), 0, rad(-7))
    e2f.box("win_tag_card", (0.002, w, h), (0, 0, -h / 2), col, manila, bevel=0).parent = root
    eye = e2f.lathe("win_tag_eyelet", [(0.0, 0.006), (0.0, 0.012), (0.003, 0.012), (0.003, 0.006)], 24, col, [M["h_steel"]])
    eye.parent = root
    eye.location = (0.001, 0, -0.022)
    out = []
    for body, size, z, m in zip(lines, (0.043, 0.040, 0.074), (-0.083, -0.140, -0.255), (ink, ink, red)):
        t = e2f.text("win_tag_" + body, body, size, (0.0016, 0, z), 90, col, m, extrude=0.0004)
        t.parent = root
        out.append(t)
    bpy.context.view_layer.update()
    p0 = root.matrix_world @ Vector((0.003, 0, -0.022))
    p1 = Vector(ring_point)
    cu = bpy.data.curves.new("win_tag_string", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0016
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(1)
    for bp, pt, sag in zip(sp.bezier_points, (p0, p1), (Vector((0, -0.01, 0.05)), Vector((0, 0.03, -0.03)))):
        bp.co, bp.handle_left, bp.handle_right = pt, pt - sag, pt + sag
    cu.materials.append(twine)
    string = e2f.link(bpy.data.objects.new("win_tag_string", cu), col)
    for o in (root, string):
        seq.reparent(o, dome)
    return out[-1]


def scene_lab_build(scene):
    import hull
    s28, s29, s30 = S(28), S(29), S(30)
    beat = s29.beats[0]
    col, M, lights = lab_base("HULL")
    A = hull.build_hull("hull", col, M)
    Z = hull.AXIS_Z
    f_ring, f_glue = W("titanium", s28.a), W("glued", s28.a)
    f_dome, f_bolts = W("dome", s29.a), W("eighteen", s29.a)
    f_window, f_one = beat.f, W("one", s30.a)

    # ---- the tag hangs on the finished front dome, so it comes in with it
    front = A["front"]
    ret_x = hull.HALF + hull.RING_W + hull.XW + 0.05         # the front of the window's ring
    word, cert, depth = words(s30.text, "WINDOW", "CERTIFIED TO", "1,000 m")
    stamp = window_tag(col, M, (word, cert, depth), front["dome"], (ret_x - 0.03, 0.33 + 0.15, Z + 0.10), (ret_x - 0.01, 0.262, Z + 0.135))
    e2f.pop(stamp, f_one, 7)

    # ---- rings, glue lines, domes and bolts, on the pilot's cues; everything starts outside the picture
    for end in (front, A["rear"]):
        ring, dome, glue = end["ring"], end["dome"], end["glue"]
        e2f.visible(ring, f_ring - 30, None, children=False)
        seq.keys(ring, "location", [(f_ring - 30, (5.0, 0, 0)), (f_ring + 30, (0, 0, 0))])
        e2f.visible(glue, f_ring + 28, None, children=False)
        seq.keys(dome, "location", [(f_dome - 24, (hull.RING_W + 5.0, 0, 0)), (f_dome + 20, (hull.RING_W, 0, 0))])
        for o in [dome] + [c for c in dome.children_recursive if c not in end["bolts"] and c is not stamp]:
            e2f.visible(o, f_dome - 24, None, children=False)
        for k, b in enumerate(end["bolts"]):
            f = f_bolts + round(k * 30 / hull.N_BOLTS)
            home = tuple(b.location)
            e2f.visible(b, f, None, children=False)
            seq.keys(b, "location", [(f, (home[0] + 0.22, home[1], home[2])), (f + 7, home)])
    seq.val_keys(M["h_glue"], "glow", [(f_ring + 28, 0.0), (f_glue + 6, 1.2), (f_glue + 34, 0.35), (f_dome + 20, 0.0)])

    # ---- one camera: a slow orbit of the cylinder, then around to the window and in on the tag
    cam = seq.Cam(scene, "cam_28", lens=50, fstop=5.6).cut(s28.a)
    T0 = (0.0, 0.0, 1.52)
    cam.path([
        (s28.a, pose(T0, 60, 6.4, 0.95, lens=50, fstop=2.8)),
        (s29.a, pose(T0, 47, 6.1, 0.95, lens=50, fstop=2.8)),
        (f_bolts - 10, pose(T0, 43, 6.15, 0.95, lens=50, fstop=2.8)),
        (f_window + 38, pose((hull.POLE_X, 0.33, Z + 0.06), 12, 3.0, 0.25, lens=50, fstop=4.0)),
        (s30.last, pose((ret_x, 0.30, Z - 0.085), 6, 1.42, 0.09, lens=50, fstop=4.0)),
    ])
    L = dict(col=col, follow=True, edge=0.05)
    seq.labels(cam, s29.a - 1, s28.text, [W("carbon", s28.a), W("five", s28.a), W("ring", s28.a)], hide=s29.a + 10, y=0.425, size=0.066, small=0.90, gap=1.18, near=0.0, name="cyl", **L)
    dm = seq.labels(cam, f_bolts - 10, s29.text, [f_dome - 4, f_bolts], hide=f_window - 6, y=0.41, size=0.064, small=1.0, near=0.0, name="domes", **L)
    ow = seq.labels(cam, f_window + 38, beat.text, W("window", beat.f) - 8, hide=s30.a + 14, x=0.585, y=0.36, size=0.072, near=0.0, name="onewin", **L)
    ride_focus(cam, dm, f_dome - 6, f_window, f_bolts - 10)
    ride_focus(cam, ow, f_window, s30.a + 16, f_window + 38)


# ============================================================================= tank_window: shot 31


def scene_tank_window(scene):
    import table
    import table_models as tm
    import tank
    s = S(31)
    t = table.build_table(**tank.ROOM)
    col = t["col"]
    C = tank.column(col)
    tank.set_sub(C, 0)
    words(S(30).text, "WINDOW CERTIFIED", "TO 1,000 m")
    tank.marker(col, C, 1000, "WINDOW CERTIFIED\nTO 1,000 m", icon="cert", size=0.026)
    # the bracket opens downward from the 1,000 m line; a tag with the shot's words rides on its lower end
    br = tank.bracket(col, C, 1000, 3840, name="gapbr")
    z1, z2 = tank.z_of(1000), tank.z_of(3840)
    low = bpy.data.objects["gapbr_end1"]
    a, b = words(s.text, "TITANIC:", "NEARLY 4,000 m")
    size = 0.060
    w, h = 0.52, 0.155
    hold = e2f.empty("gap_tag", (0, 0, 0), col)
    hold.parent = br["root"]
    brass = tm.mats()["brass"]
    tm.rod("gap_tag_arm", (0, 0.002, 0.004), (0.024, 0.002, 0.004), 0.0022, col, brass, hold, 8)
    tm.tag(col, a + "\n" + b, (0.022 + w / 2, -0.001, 0.0), w, h, "paper", 0.0, 0.0, hold, "gap_tag_card", size, hole=False)
    f0, f1 = s.a - 4, W("nearly", s.a) + 6
    L = z1 - z2
    pts = [(f0, 0.04), (f1, 1.0)]
    seq.keys(br["bar"], "location", [(f, (0, 0, z1 - L * k / 2)) for f, k in pts])
    seq.keys(br["bar"], "scale", [(f, (1, 1, k)) for f, k in pts])
    x, y, _ = low.location
    seq.keys(low, "location", [(f, (x, y, z1 - L * k + 0.0025)) for f, k in pts])
    seq.keys(hold, "location", [(f, (0, 0, z1 - L * k)) for f, k in pts])
    cam = seq.Cam(scene, "cam_31", lens=50, fstop=2.8).cut(s.a)
    cam.path([
        (s.a, pose((0.06, -0.03, z1 - 0.03), 95, 1.84, 0.16, lens=50, fstop=2.8)),
        (f1 + 4, pose((0.08, -0.03, 0.475), 90, 2.36, 0.26, lens=50, fstop=2.8)),
        (s.last, pose((0.10, -0.03, 0.47), 88, 2.28, 0.24, lens=50, fstop=2.8)),
    ])


# ============================================================================= desk_goal: shots 32, 33


def scene_desk_goal(scene):
    import papers as pp
    z = desk_set()
    s, s2 = S(32), S(33)
    g = pp.goal_card().at(0.0, -0.120, z + 0.0004, turn=1.0)
    seq.slide(g.root, s.a - 18, s.a + 12, (-0.42, 0.02, 0.0))
    cues = [W("six", s.a), W("safety", s.a), W("ten", s.a)]
    for i, (ln, tk, f) in enumerate(zip(g["lines"], g["ticks"], cues)):
        wipe_on(ln, f - 6, f + 12, f"goal{i}")
        pp.key_draw(tk, f + 13, f + 20)
    seq.shot_cam(scene, s, desk_pose((0.0, -0.138, z), 0.345, 60, 95), desk_pose((-0.004, -0.136, z), 0.285, 63, 88), clip=(0.03, 60.0))

    # ---- shot 33: the pen rings the line; the amber tag with the same words is pinned over its corner
    f = W("safety", s2.a)
    pp.key_draw(g["ring"], f - 4, f + 16)
    tag = pp.factor_tag(s2.text).at(0.086, -0.050, z + 0.0014, turn=-4.0)
    tag.root.scale = (1.25,) * 3
    f_tag = W("we'll", s2.a)
    seq.slide(tag.root, f_tag - 14, f_tag + 6, (0.26, 0.07, 0.020))
    seq.shot_cam(scene, s2, desk_pose((0.010, -0.112, z), 0.325, 62, 86), desk_pose((0.016, -0.108, z), 0.300, 64, 92), clip=(0.03, 60.0))


# ============================================================================= the scenes

SCENES = [
    seq.Scene("desk_company", (22,), scene_desk_company, "DESK"),
    seq.Scene("lab_tube", (23,), scene_lab_tube, "LAB"),
    seq.Scene("desk_quote24", (24,), scene_desk_quote24, "DESK"),
    seq.Scene("lab_pull", (25,), scene_lab_pull, "LAB"),
    seq.Scene("tab_race", (26,), scene_tab_race, "TABLE"),
    seq.Scene("lab_slice", (27,), scene_lab_slice, "LAB"),
    seq.Scene("lab_build", (28, 29, 30), scene_lab_build, "LAB"),
    seq.Scene("tank_window", (31,), scene_tank_window, "TABLE"),
    seq.Scene("desk_goal", (32, 33), scene_desk_goal, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
