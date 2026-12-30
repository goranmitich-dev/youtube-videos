"""Titan (video 15, photoreal remake), chapter 2 "Two and a half miles of water": shots 11-21, video frames 1110-2581
(1472 frames).

Frames here are chapter-local (0 = video frame 1110; see seq.py). Six scenes, one .blend each:
  sea_descent   SEA DESCENT, the fall from the sunlit surface to the sea floor      shot 11 (showpiece)
  tab_press     TABLE, the gauge and the one-inch cube, then the weights            shots 12, 13
  tab_truck     TABLE, a pickup lowered onto a thumbnail-size pad                   shot 14
  lab_vessel    LAB, the hull; its wall turns clear, five empty seats, arrows       shots 15, 16 (showpiece, one move)
  lab_sphere    LAB, the titanium sphere, arrows, then a stress-strain screen       shots 17, 18 (showpiece, one move)
  tab_nine      TABLE, nine research subs, their stamps, their empty seats          shots 19, 20, 21

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch02.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch02 --stills --scene lab_vessel --jobs 1

On-screen words are the timeline's `text` fields, word for word. SEA and LAB: mid-air labels that ride with the
camera. TABLE: printed on paper signs (sign(), below). The depth marks of shot 11 are scale numbers only.
Added here to the sets: the depth scale, the paper signs, and the screen on a cart that draws the metal's curve.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import seq  # noqa: E402  (first: it puts New Glenn's folder on the path)
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(2)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def split_at(text, before):
    """Break a long line of the storyboard's words in two, just before `before` (the words stay the same)."""
    i = text.index(before)
    return [text[:i].strip(), text[i:].strip()]


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def sign(col, lines, loc, w, h, size, name, lift=0.0, tilt=6.0):
    """A white paper sign, its lower edge `lift` above loc, on two thin brass posts when it is lifted. Returns its root."""
    import tank
    import table_models as tm
    m = tm.mats()
    r = tank.root(name, loc, 0.0, col)
    if lift:
        for s in (-1, 1):
            x = s * (w / 2 - 0.025)
            tm.cyl(f"{name}_foot{s}", 0.013, 0.0, 0.004, col, m["brass"], loc=(x, 0.004, 0), parent=r, seg=32, r1=0.010)
            tm.rod(f"{name}_post{s}", (x, 0.004, 0.003), (x, 0.004, lift + 0.012), 0.0014, col, m["brass"], r, 10)
    tm.tag(col, "\n".join(lines), (0, 0, lift), w, h, "white_paper", 0.0, tilt, r, name + "_card", size, hole=False)
    return r


def pen(name, pts, r, mat, col, parent, closed=False):
    """A round line through points (a curve); draw_on() makes it draw itself."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = r, 2, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1.0)
    sp.use_cyclic_u = closed
    cu.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, cu), col)
    o.parent = parent
    return o


def draw_on(obj, a, b):
    e2f.visible(obj, a, None)
    seq.keys(obj.data, "bevel_factor_end", [(a, 0.0), (b, 1.0)], linear=True)


def calm_screens(M):
    """The big plots on the back wall stand right behind the words: turn them low."""
    for k in ("scr_plot", "scr_plot_g", "scr_strain_time"):
        seq.node(M[k], "power").default_value = 0.22


# ============================================================================= sea_descent: shot 11


WRECK_SIDE, WRECK_TOP = 42000, 30000      # watts


def scene_sea_descent(scene):
    import sea
    s = S(11)
    D = sea.build_sea("DESCENT")
    col = D["col"]
    beat = s.beats[0]
    # the fall: straight down from just under the surface, looking up a little at the light, then level, then down and in on
    # the wreck; it is already sinking at the cut, it is at the bottom before the beat, and goes on slowly toward the bow
    X, Y, END, AIM = 17.0, -30.0, Vector((14.6, -14.6, -48.9)), Vector((-2.6, -0.4, -52.0))
    f_go, f_down = s.a - 14, W("feet", s.a) + 20
    z0, z1 = -1.4, END.z + 0.6
    cam = seq.Cam(scene, "cam_11", lens=24, clip=sea.CLIP).cut(s.a)
    frames = list(range(s.a, s.last, 3)) + [s.last]
    away = Vector((-28.0, 30.0, 0)).normalized()
    f_dark = None
    for f in frames:
        t = max(0.0, min(1.0, (f - f_go) / (f_down - f_go)))
        z = z0 + (z1 - z0) * (smooth(t) * 0.75 + t * 0.25)
        d = z / sea.FLOOR_Z
        q = smooth((f - 88) / (s.last + 30 - 88))
        at = Vector((X + (END.x - X) * q, Y + (END.y - Y) * q, z - 0.6 * q))
        aim = at + away * 30 + Vector((0, 0, 30 * math.tan(rad(20.0 * max(0.0, 1 - d / 0.30) ** 1.5))))
        aim = aim.lerp(AIM, smooth((d - 0.36) / 0.46))
        cam.key(f, seq.look(tuple(at), tuple(aim)))
        if f_dark is None and z < -31.0:
            f_dark = f
    # the light on the sea floor (the set's lamps come up only over the last meters), and two soft cool lamps that bring
    # the wreck out of the dark: one on the side toward the camera, one along the deck and the rail from behind
    D["descent_lights"]["floor"] = [(li, full * 3.0) for li, full in D["descent_lights"]["floor"]]
    sea.key_depth(D, cam.rig.cam, s.a, s.last)
    for name, loc, aim, size, power in (("wreck_side", (16, -20, -36), (-8, -2, -54), (12, 12), WRECK_SIDE), ("wreck_top", (-16, 16, -34), (-10, 0, -50), (18, 8), WRECK_TOP)):
        o = e2f.area_light(name, loc, aim, size, power, (0.52, 0.82, 1.0), col)
        o.visible_camera = False
        seq.keys(o.data, "energy", [(f_dark, 1.0), (f_down + 6, power)])

    # the depth scale: a tick every 250 m, a longer one and a number every 1,000 m; it stands still, the camera falls past
    m, lens = cam.view(s.a)
    fwd = m.to_quaternion() @ Vector((0, 0, -1))
    fwd = Vector((fwd.x, fwd.y, 0)).normalized()
    right = Vector((fwd.y, -fwd.x, 0))
    base = Vector((X, Y, 0)) + fwd * 13.0 + right * 6.0
    face = seq.flat_mat("depth_scale", seq.LABEL_WARM, 1.1)
    turn = math.atan2(right.y, right.x)
    scale = []
    for d in range(250, 3501, 250):
        big = d % 1000 == 0
        w = 0.95 if big else 0.42
        c = base + right * (1.9 - w / 2)
        o = e2f.box(f"depth_tick_{d}", (w, 0.01, 0.055 if big else 0.032), (c.x, c.y, sea.z_at(d)), col, face, bevel=0)
        o.rotation_euler = (0, 0, turn)
        seq.camera_only(o)
        scale.append(o)
        if big:
            c = base + right * 0.70
            t = e2f.text(f"depth_num_{d}", f"{d:,} m", 0.78, (c.x, c.y, sea.z_at(d) - 0.27), 0.0, col, face, extrude=0.004, align="RIGHT")
            t.data.bevel_depth = 0.0
            t.rotation_euler = (math.pi / 2, 0, turn)
            seq.camera_only(t)
            scale.append(t)
    for o in scale:                                                  # it is gone once the wreck is reached
        seq.vanish(o, f_down + 16, 10)

    head, deep = s.text.split(" · ")
    L = dict(col=col, follow=True, depth=6.0, edge=0.04)
    seq.labels(cam, s.last, [head, deep], [W("thousand", s.a) - 4, W("feet", s.a) - 4], x=0.0, y=0.41, size=0.080, small=0.76, name="titanic", **L)
    seq.labels(cam, s.last, beat.text, beat.f, x=0.0, y=0.225, size=0.061, name="miles", **L)


# ============================================================================= tab_press: shots 12, 13


def scene_tab_press(scene):
    import tank
    col = tank._models()
    s12, s13 = S(12), S(13)
    d = tank.pressure(col, (-0.01, -0.05, 0), tags=False)
    ob = bpy.data.objects
    knob = [ob["pressure_knob"], ob["pressure_knob_neck"]]

    # ---- shot 12: the needle climbs, the arrows close on the bare cube
    s = s12
    f0, f1 = W("water", s.a) - 6, W("fifty-five", s.a) + 10
    tank.set_gauge(d, 0, s.a)
    tank.set_gauge(d, 0, f0)
    tank.set_gauge(d, 5500, f1)
    tank.set_arrows(d, 0.0, s.a)
    tank.set_arrows(d, 0.0, f0)
    tank.set_arrows(d, 1.0, W("everything", s.a) + 12)
    seq.only(d["arrows"], s12.a, s13.a)
    t12 = sign(col, [s.text], (-0.200, -0.010, 0), 0.175, 0.052, 0.0265, "sign_psi", lift=0.095)
    seq.only([t12], s12.a, s13.a)
    seq.slide(t12, W("about", s.a) - 12, W("about", s.a) + 10, (-0.45, 0.0, 0.0))
    seq.shot_cam(scene, s, pose((-0.015, -0.04, 0.085), 97, 0.86, 0.16, lens=50, fstop=5.6), pose((-0.022, -0.04, 0.085), 90, 0.76, 0.13))

    # ---- shot 13: the weights come down the posts one by one
    s = s13
    hits = [s.a + 9, W("almost", s.a) + 10, W("tons", s.a), W("every", s.a) - 6]
    for w, f in zip(d["weights"], hits):
        end = tuple(w.location)
        e2f.visible(w, s.a, None)
        seq.keys(w, "location", [(f - 12, (end[0], end[1], end[2] + 0.26)), (f, end)])
    for o in knob:
        end = tuple(o.location)
        e2f.visible(o, s.a, None)
        seq.keys(o, "location", [(hits[-1] - 12, (end[0], end[1], end[2] + 0.26)), (hits[-1], end)])
    t13 = sign(col, split_at(s.text, "ON EVERY"), (0.180, -0.075, 0), 0.205, 0.068, 0.0180, "sign_tons", lift=0.080)
    seq.only([t13], s13.a, CH.frames)
    seq.only([d["gauge"], ob["pressure_gfoot"], ob["pressure_gstem"]], 0, s13.a)
    seq.shot_cam(scene, s, pose((0.080, -0.05, 0.080), 84, 0.68, 0.10, lens=50, fstop=5.6), pose((0.080, -0.05, 0.085), 92, 0.60, 0.08))


# ============================================================================= tab_truck: shot 14


def scene_tab_truck(scene):
    import tank
    col = tank._models()
    s = S(14)
    d = tank.thumb_truck(col, (-0.07, -0.08, 0), tags=False)
    f0, f1 = s.a - 6, W("up", s.a) + 2
    tank.set_truck(d, 0.0, f0)
    tank.set_truck(d, 1.0, f1)
    sign(col, split_at(s.text, "= ONE"), (0.085, -0.075, 0), 0.190, 0.062, 0.0160, "sign_thumb", lift=0.055)
    seq.shot_cam(scene, s, pose((0.020, -0.08, 0.078), 104, 0.56, 0.055, lens=50, fstop=5.6), pose((0.018, -0.08, 0.074), 95, 0.50, 0.035))


# ============================================================================= lab_vessel: shots 15, 16


def scene_lab_vessel(scene):
    import hull
    import lab
    col = e2f.collection("lab_set")
    M = lab.materials(0.0)
    lab.build_room(col, M)
    A = lab.light_lab(col, "GLASS")
    hull.build_hull("hull", col, M, seats=True)
    s15, s16 = S(15), S(16)
    calm_screens(M)
    # (never exactly 0 or 1, and the lamp never at 0 W: Cycles would drop them and change the scene's make-up in mid-run)
    # the wall turns clear as the narrator says "a shell that keeps the people"
    g0, g1 = W("shell", s16.a) - 2, W("people", s16.a) + 10
    for k in hull.GLASS_KEYS:
        seq.val_keys(M[k], "glass", [(s15.a, 0.002), (g0, 0.002), (g1, 0.998)])
    e = A["inside"].data.energy
    seq.keys(A["inside"].data, "energy", [(g0, 0.02), (g1, e)])

    # pressure arrows: three rings around the cylinder, closing on "the ocean tries to crush it"
    f0, f1 = W("while", s16.a), W("crush", s16.a) + 2
    top, side = hull.R_OUT + 0.02, rad(38)              # only where they stand in profile: end-on they would be dots over the seats
    places = [((x, 0, hull.AXIS_Z), (0, 0, 1), top) for x in (-0.95, -0.475, 0.0, 0.475, 0.95)]
    places += [((x, 0, hull.AXIS_Z), (0, sy * math.sin(side), math.cos(side)), top) for x in (-0.71, 0.71) for sy in (-1, 1)]
    places += [((x, 0, hull.AXIS_Z), (0, 0, -1), top) for x in (-0.28, 0.28)]
    places += [((0, 0, hull.AXIS_Z), (-1, 0, 0), hull.POLE_X + 0.03), ((0, 0, hull.AXIS_Z), (1, 0, 0), hull.POLE_X + 0.13)]
    for n, (c, d, r) in enumerate(places):
        arr = hull.build_arrows(f"press_{n}", col, M, c, [d], r, scale=0.85)[0]
        arr.visible_shadow = False
        f = f0 + (n * 5) % 12
        away = 0.16 if d[2] < 0 else 0.34
        seq.keys(arr, "location", [(f, tuple(hull.arrow_at(arr, r + away))), (f1 + (n * 5) % 7, tuple(hull.arrow_at(arr, r)))])
        seq.appear(arr, f, 9)

    cam = seq.Cam(scene, "cam_15", lens=45, fstop=5.6).cut(s15.a)
    cam.path([
        (s15.a, pose((0.30, 0.0, 1.34), 30, 7.6, 0.75, lens=45, fstop=5.6)),
        (s16.a, pose((0.20, 0.0, 1.36), 58, 7.0, 0.95, lens=45, fstop=5.6)),
        (s16.last, pose((0.05, 0.0, 1.50), 82, 6.6, 0.95, lens=45, fstop=5.6)),
    ])
    L = dict(col=col, follow=True, near=0.30, edge=0.05, x=0.0, y=0.42, size=0.060, small=1.0, gap=1.22)
    seq.labels(cam, s15.last, split_at(s15.text, "= A"), [W("deep", s15.a), W("pressure", s15.a) - 3], hide=s16.a + 4, name="vessel", **L)
    seq.labels(cam, s16.last, s16.text, [W("normal", s16.a) - 3, W("ocean", s16.a) - 3], name="inside", **L)


# ============================================================================= lab_sphere: shots 17, 18


def curve_screen(col, M, at, top, yaw):
    """The screen on its cart: an empty grid, and in front of it the metal's stress-strain line, the dot where it ends
    and the ring around its bend. Returns (line, end dot, ring)."""
    import engine_parts as ep
    import lab_parts as lp
    mat, nd, u, v = lp._screen_mat("scr_metal")
    lp._screen_out(nd, lp._plot_base(nd, u, v), 1.5)
    M["scr_metal"] = mat
    w, h, stand = 1.00, 0.58, 0.13
    lp.build_plot_monitor("mon_metal", col, M, (at[0], at[1], top), "scr_metal", w=w, h=h, yaw=yaw, stand=stand)
    cart = e2f.empty("cart", (at[0], at[1], 0), col)
    cart.rotation_euler = (0, 0, rad(yaw))
    P = ep.Parts()
    P.box("lab_mid", (1.10, 0.60, 0.04), (0, 0, top - 0.02))
    P.box("lab_mid", (1.04, 0.54, 0.03), (0, 0, 0.30))
    for x in (-0.50, 0.50):
        for y in (-0.25, 0.25):
            P.box("lab_dark", (0.045, 0.045, top - 0.12), (x, y, 0.08 + (top - 0.12) / 2))
            P.cyl("lab_dark", (x - 0.018, y, 0.05), (x + 0.018, y, 0.05), 0.05, 20)
    P.finish("cart_parts", col, M, cart, bevel={"lab_mid": 0.004})
    face = e2f.empty("mon_face", (0, -0.0075, top + stand + h / 2), col)
    face.parent = cart

    def xy(a, b):
        return ((a - 0.5) * w, 0.0, (b - 0.5) * h)

    # straight up, a rounded bend, then a long way on, nearly flat, before it ends
    ux, vy, slope = 0.30, 0.66, (0.66 - 0.13) / (0.30 - 0.09)
    pts = []
    for i in range(121):
        a = 0.09 + 0.80 * i / 120
        lin, flat = 0.13 + slope * (a - 0.09), vy + 0.17 * (1 - math.exp(-(a - ux) / 0.30)) if a > ux else vy + 0.55 * (a - ux)
        k = 0.05
        q = max(0.0, k - abs(lin - flat)) / k
        pts.append(xy(a, min(lin, flat) - q * q * k * 0.25))
    line = pen("metal_line", pts, 0.0050, seq.flat_mat("metal_cyan", (0.22, 0.80, 1.0), 1.5), col, face)
    dot = pen("metal_end", [(pts[-1][0] + 0.013 * math.cos(2 * math.pi * k / 24), -0.002, pts[-1][2] + 0.013 * math.sin(2 * math.pi * k / 24)) for k in range(24)],
              0.0045, seq.flat_mat("metal_cyan", (0.22, 0.80, 1.0), 1.5), col, face, closed=True)
    c = xy(ux + 0.004, vy - 0.012)
    ring = pen("metal_ring", [(c[0] + 0.062 * math.cos(rad(100 + 3.7 * k)), -0.004, c[2] + 0.062 * math.sin(rad(100 + 3.7 * k))) for k in range(99)],
               0.0050, seq.flat_mat("metal_amber", (1.0, 0.42, 0.05), 1.5), col, face)
    return line, dot, ring


def scene_lab_sphere(scene):
    import hull
    import lab
    s17, s18 = S(17), S(18)
    beat = s18.beats[0]
    col = e2f.collection("lab_set")
    M = lab.materials(0.0)
    lab.build_room(col, M)
    lab.light_lab(col, "SPHERE")
    calm_screens(M)
    sp = hull.build_sphere("sphere", col, M, (0, 0, lab.SPHERE_Z), az=70)
    # it turns slowly on its stand, the window coming round toward the camera
    seq.keys(sp["root"], "rotation_euler", [(s17.a, -rad(80)), (s18.last, -rad(8))], linear=True, index=2)
    # the arrows land all together and evenly
    f0, f1 = W("sphere", s18.a) - 2, W("load", s18.a) + 6
    dirs = [d for d in hull.sphere_dirs(34) if d[2] > -0.60]
    eye = Vector((math.cos(rad(57)), -math.sin(rad(57)), 0.05))
    dirs = [d for d in dirs if Vector(d).dot(eye) < 0.86]           # none end-on in front of the window
    for k, a in enumerate(hull.build_arrows("press", col, M, (0, 0, lab.SPHERE_Z), dirs, hull.SPHERE_R + 0.03, scale=0.80)):
        a.visible_shadow = False
        f = f0 + (k * 7) % 9
        seq.keys(a, "location", [(f, tuple(hull.arrow_at(a, hull.SPHERE_R + 0.40))), (f1, tuple(hull.arrow_at(a, hull.SPHERE_R + 0.03)))])
        seq.appear(a, f, 8)

    # the screen stands to the right of the sphere, turned to where the camera ends
    AZ = 52
    right = Vector((math.sin(rad(AZ)), math.cos(rad(AZ)), 0))
    at = right * 3.95 + Vector((0.10, -0.15, 0))
    top = 0.92
    line, dot, ring = curve_screen(col, M, at, top, 90 - AZ)
    d0, d1 = W("warning", s18.a) + 1, W("fails", s18.a) + 17
    draw_on(line, d0, d1)
    seq.appear(dot, d1 - 2, 6)
    draw_on(ring, beat.f + 3, beat.f + 18)

    mid = (at.x, at.y, top + 0.13 + 0.29)
    cam = seq.Cam(scene, "cam_17", lens=50, fstop=5.6).cut(s17.a)
    cam.path([
        (s17.a, pose((0.0, 0.0, 1.60), 72, 7.4, 0.55, lens=50, fstop=5.6)),
        (s18.a, pose((0.0, 0.0, 1.66), 61, 6.9, 0.95, lens=50, fstop=5.6)),
        (W("and", s18.a) - 2, pose((0.06, 0.03, 1.64), 56, 6.6, 0.95, lens=50, fstop=5.6)),
        (W("fails", s18.a) + 8, pose((mid[0] - 0.12, mid[1] - 0.08, mid[2] + 0.10), AZ + 1, 3.05, 0.12, lens=50, fstop=5.6)),
        (s18.last, pose((mid[0] - 0.04, mid[1] - 0.03, mid[2] + 0.10), AZ - 3, 2.70, 0.08, lens=50, fstop=5.6)),
    ])
    L = dict(col=col, follow=True, near=0.24, edge=0.05, x=0.0)
    seq.labels(cam, s17.last, s17.text, [W("usual", s17.a), W("titanium", s17.a) - 2], hide=s18.a + 9, y=0.42, size=0.062, small=0.85, name="usual", **L)
    seq.labels(cam, W("evenly", s18.a), s18.text, W("spreads", s18.a) - 2, hide=W("metal", s18.a) + 4, y=0.42, size=0.062, name="spreads", **L)
    seq.labels(cam, s18.last, beat.text, beat.f, y=0.40, size=0.062, name="bends", **L)


# ============================================================================= tab_nine: shots 19, 20, 21


def scene_tab_nine(scene):
    import tank
    col = tank._models()
    s19, s20, s21 = S(19), S(20), S(21)
    d = tank.sub_row(col, (0.0, -0.02, 0))

    # one sign behind the row for each shot
    at = (0.0, 0.13, 0)
    g19 = sign(col, split_at(s19.text, "COULD"), at, 0.66, 0.135, 0.0480, "sign_nine", lift=0.150)
    g20 = sign(col, [s20.text], at, 0.74, 0.080, 0.0480, "sign_rules", lift=0.165)
    g21 = sign(col, [s21.text], at, 0.74, 0.080, 0.0480, "sign_none", lift=0.165)
    seq.only([g19], s19.a, s20.a)
    seq.only([g20], s20.a, s21.a)
    seq.only([g21], s21.a, CH.frames)

    # ---- shot 19: the nine arrive one after another, the camera drawing back along the row
    s = s19
    f0, f1 = s.a - 30, W("submersibles", s.a) + 2
    for i, r in enumerate(d["subs"]):
        seq.appear(r, round(f0 + (f1 - f0) * i / 8), 9)
    WIDE = pose((0.0, -0.04, 0.080), 90, 1.40, 0.43, lens=50, fstop=5.6)
    cam = seq.Cam(scene, "cam_19", lens=50, fstop=5.6).cut(s.a)
    cam.path([
        (s.a, pose((-0.25, -0.03, 0.035), 102, 0.66, 0.44, lens=50, fstop=5.6)),
        (W("submersibles", s.a), WIDE),
        (s.last, seq.nudge(WIDE, push=0.05, orbit=-3)),
    ])

    # ---- shot 20: the stamped cards drop in front of them; the two military ones on "military"
    s = s20
    order = [i for i in range(9) if i not in (2, 6)]
    fa, fb = s.a + 6, W("rules", s.a)
    for i, r in enumerate(d["stamps"]):
        f = round(fa + (fb - fa) * order.index(i) / 6) if i in order else W("military", s.a) + (0 if i == 2 else 6)
        end = tuple(r.location)
        e2f.visible(r, f, None)
        seq.keys(r, "location", [(f, (end[0], end[1] - 0.05, end[2] + 0.07)), (f + 8, end)])
        seq.keys(r, "scale", [(f, (0.001,) * 3), (f + 6, (1, 1, 1))])
    cam = seq.Cam(scene, "cam_20", lens=50, fstop=5.6).cut(s.a)
    cam.path([
        (s.a, pose((-0.24, -0.05, 0.030), 98, 0.62, 0.44, lens=50, fstop=5.6)),
        (W("society's", s.a), pose((0.0, -0.05, 0.075), 91, 1.40, 0.48, lens=50, fstop=5.6)),
        (s.last, pose((0.0, -0.05, 0.075), 87, 1.34, 0.46, lens=50, fstop=5.6)),
    ])

    # ---- shot 21: an empty seat and a zero for each
    s = s21
    fa, fb = s.a + 2, W("carried", s.a) + 6
    for i, r in enumerate(d["seats"]):
        seq.appear(r, round(fa + (fb - fa) * i / 8), 8)
    seq.shot_cam(scene, s, pose((0.0, -0.075, 0.055), 93, 1.44, 0.60, lens=50, fstop=5.6), pose((0.0, -0.075, 0.055), 88, 1.32, 0.56))


SCENES = [
    seq.Scene("sea_descent", (11,), scene_sea_descent, "SEA"),
    seq.Scene("tab_press", (12, 13), scene_tab_press, "TABLE"),
    seq.Scene("tab_truck", (14,), scene_tab_truck, "TABLE"),
    seq.Scene("lab_vessel", (15, 16), scene_lab_vessel, "LAB"),
    seq.Scene("lab_sphere", (17, 18), scene_lab_sphere, "LAB"),
    seq.Scene("tab_nine", (19, 20, 21), scene_tab_nine, "TABLE"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
