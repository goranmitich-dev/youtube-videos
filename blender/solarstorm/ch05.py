"""Solar Superstorm (video 16, photoreal remake), chapter 5 "Fifteen minutes of warning": shots 44-50, video frames 6400-7322
(923 frames). Frames here are chapter-local (0 = video frame 6400; see seq.py). Three scenes, one .blend each:
  earth_night    SPACE, North America's city lights: one slow swing from wide toward the east coast   shot 44 (SHOWPIECE)
  space_lookout  SPACE, three lookout craft before the Sun; the cloud's front washes over them         shots 45, 46 (SHOWPIECE, one move)
  desk_compass   DESK, the compass locks on S; the 60-minute dial; the two strips                      shots 47, 48, 49, 50

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch05.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch05 --stills --scene space_lookout --jobs 1

On-screen words are the timeline's `text` fields. In SPACE they are crisp mid-air labels that ride with the camera; on
the DESK they are printed on tags and cards. Built here, not in the sets: the front's glow on the craft and the thin
streaks that fly with it (streaks), the word tags and cards, and the card with the two raised strips (strip_card).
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

CH = seq.chapter(5)
S = CH.shot
W = CH.W
rad = math.radians
SCENARIO_BLUE = (0.62, 0.80, 1.0)


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def color_mat(name, color):
    return bpy.data.materials.get(name) or e2f.mat_plain(name, color, rough=0.6)


def desk_pose(target, width, elev=60.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters of the desk at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


# ============================================================================= earth_night: shot 44


def scene_earth_night(scene):
    import earth
    s = S(44)
    E = earth.build_earth("NIGHT_NA")
    earth.ramp_value(E, "drift", [(s.a, 0.0), (s.last, 0.010)])
    cam = seq.Cam(scene, "cam_44", lens=36, clip=earth.CLIP).cut(s.a)
    cam.path([(s.a - 30, earth.over(20, -100, 25.5, 36, (30.5, -83))),
              (s.last + 30, earth.over(27, -71, 16.6, 36, (33.5, -78)))])
    for idb in cam._ids():
        seq.set_linear(idb)
    lines = s.text.split(" · ")
    f = [s.a + 2, s.a + 4, s.a + 12]
    seq.labels(cam, s.a, lines[:1], f[0], x=0.52, y=0.375, size=0.088, depth=2.0, mat=color_mat("scenario_blue", SCENARIO_BLUE), name="scen44", follow=True, edge=0.05)
    seq.labels(cam, s.a, lines[1:], f[1:], x=0.52, y=0.245, size=0.110, small=0.80, depth=2.0, name="time44", follow=True, edge=0.05)


# ============================================================================= space_lookout: shots 45, 46

FLOW = Vector((-0.94, 0.34, -0.05)).normalized()          # the way the cloud travels: from the Sun's disk toward the camera


def streaks(col, n=1500, length=150.0, half=(24.0, 15.0), seed=9, clear=()):
    """Fast particles that fly with the front: thin glowing needles along FLOW in a long box behind the point 0.
    One object: key its location. Only the camera sees them.
    clear: points (the camera's places) that none of them may pass within 2.4 of."""
    rnd = random.Random(seed)
    y = Vector((0, 0, 1)).cross(FLOW).normalized()
    z = FLOW.cross(y)
    vs, fs = [], []
    for _ in range(n):
        p = -FLOW * (length * rnd.random() ** 1.3) + y * rnd.uniform(-half[0], half[0]) + z * rnd.uniform(-half[1], half[1])
        if any(math.hypot((p - Vector(c)).dot(y), (p - Vector(c)).dot(z)) < 2.4 for c in clear):
            continue
        L, r = rnd.uniform(0.5, 2.2), rnd.uniform(0.005, 0.013)
        a = rnd.uniform(0, 6.28)
        for k in range(2):
            u = (y * math.cos(a + k * 1.57) + z * math.sin(a + k * 1.57)) * r
            i = len(vs)
            vs += [p, p - FLOW * L * 0.35 + u, p - FLOW * L, p - FLOW * L * 0.35 - u]
            fs.append((i, i + 1, i + 2, i + 3))
    me = bpy.data.meshes.new("streaks")
    me.from_pydata(vs, [], fs)
    me.materials.append(seq.flat_mat("streak_gold", (1.0, 0.68, 0.30), 3.0))
    return seq.camera_only(e2f.link(bpy.data.objects.new("streaks", me), col))


def lamp_green(mat, strength=2.6):
    """The indicator's lamps a little dimmer than built (9), so they stay green instead of burning out to white."""
    n = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    mul = n.inputs["Emission Strength"].links[0].from_node
    next(i for i in mul.inputs if not i.is_linked and abs(i.default_value - 9.0) < 1e-3).default_value = strength


def scene_space_lookout(scene):
    import craft
    import spacekit
    import sun
    a, b = S(45), S(46)
    beat = a.beats[0]
    hit = W("reaches", b.a) + 6                           # the front is on the craft
    col = e2f.collection("lookout_set")
    spacekit.space_world(scene, stars=0.6)
    scene.cycles.transparent_max_bounces = 24

    hero, drum, small = craft.lookout(1, col), craft.lookout(0, col), craft.lookout(2, col)
    places = {"hero": (hero, (0.0, 0.0, 0.0), 0.0), "drum": (drum, (12.5, 3.3, 0.5), 0.0), "small": (small, (5.5, 5.2, -1.75), -0.25)}
    for c, at, turn in places.values():
        c["root"].location = at
        c["root"].rotation_euler = (0.04, 0.0, turn)
    seq.keys(drum["spin"], "rotation_euler", [(a.a, 0.3), (b.last, 0.3 + rad(150))], linear=True, index=2)
    # they float: a slow sway, and a shudder when the front arrives
    rnd = random.Random(4)
    for c, at, turn in places.values():
        r0 = Vector(c["root"].rotation_euler)
        d = rnd.uniform(-0.03, 0.03)
        pts = [(a.a, r0 - Vector((0.02, 0.02, 0.05))), (hit - 2, r0)]
        for k in range(1, 9):
            j = 0.020 * math.exp(-k / 3.5) * (-1) ** k
            pts.append((hit - 2 + 4 * k, r0 + Vector((j, -0.8 * j, 0.6 * j))))
        pts.append((b.last, r0 + Vector((0.03, d, 0.05))))
        seq.keys(c["root"], "rotation_euler", pts)

    seq.keys(small["root"], "location", [(hit + 14, (5.5, 5.2, -1.75)), (b.last, (4.9, 7.4, -2.3))])   # it drifts out of the last close view

    # light: the Sun's disk stands behind them; its lamp comes from the picture's left so the near sides read
    sun_dir = -FLOW
    craft.light_rig(col, (0, 1.5, 0), 4.0, (0.45, 0.85, 0.42), power=5.0, fill=1.0, fill_dir=(-1, -0.2, 0.25), card=1.2, rim=0.7, fill_color=(0.60, 0.74, 1.0))
    disk = craft.sun_standin(col, sun_dir, at=(0, 0, 0))
    seq.val_keys(disk.data.materials[0], "sun", [(a.a, 1.0), (hit - 28, 1.0), (hit - 2, 0.35)])
    seq.keys(disk, "scale", [(hit - 28, (1, 1, 1)), (hit - 2, (0.001,) * 3)])        # swallowed by the gas (dimming alone leaves a gray disk)
    e2f.visible(disk, None, hit - 2)

    # the cloud: far off behind the craft at the beat, on them at `hit`, streaming past to the end
    F = sun.cloud_front(col, at=(0, 0, 0), size=(240.0, 150.0), direction=FLOW, depth=120.0, steps=80)
    run = [(a.a, 330.0), (beat.f - 20, 215.0), (hit, 2.0), (hit + 26, -8.0), (b.last, -22.0)]
    seq.keys(F["root"], "location", [(f, tuple(sun_dir * d)) for f, d in run])
    seq.socket_keys(F["glow"], [(a.a, 0.0), (beat.f - 18, 0.0), (beat.f + 24, 0.9), (hit - 8, 0.9), (hit + 6, 0.62), (b.last, 0.72)])
    glow = [e2f.area_light("front_back", sun_dir * 14 + Vector((0, 0, 4)), (0, 1, 0), (16, 12), 0.0, (1.0, 0.50, 0.14), col),
            e2f.area_light("front_side", Vector((-5, 8, 5)), (0, 1, 0), (7, 7), 0.0, (1.0, 0.56, 0.20), col)]
    for lamp, p in zip(glow, (9000.0, 900.0)):
        lamp.visible_camera = False
        seq.keys(lamp.data, "energy", [(a.a, 0.0), (hit - 26, 0.0), (hit + 4, p), (hit + 30, p * 0.7), (b.last, p * 0.8)])
    c0, c1 = Vector((-10.5, 7.2, 1.75)), Vector((-4.2, 1.8, 0.57))     # the camera on the cut to 46 and at the end
    st = streaks(col, clear=[c0.lerp(c1, k / 6) for k in range(7)])
    seq.keys(st, "location", [(hit - 60, tuple(sun_dir * 62)), (b.last + 2, tuple(sun_dir * (62 - 1.05 * (b.last + 62 - hit))))], linear=True)
    e2f.visible(st, hit - 60, None)

    # the indicators wake one after another as it passes: far craft first
    for c, f in ((drum, hit - 6), (small, hit), (hero, hit + 6)):
        end = W("measurement", b.a) if c is hero else f + 34
        lamp_green(c["readout"].data.materials[0])
        craft.key_value(c, "wake", [(a.a, 0.0), (f, 0.0), (end, 1.0)])

    cam = seq.Cam(scene, "cam_45", lens=35, clip=(0.05, 5000.0)).cut(a.a)
    cam.path([
        (a.a - 10, pose((0.2, 0.10, 0.40), 214, 6.4, 0.0, lens=35)),
        (beat.f - 26, pose((0.2, 0.55, 0.50), 211, 7.0, 0.2, lens=35)),
        (b.a + 2, pose((0.8, 2.6, 0.55), 202, 12.2, 1.2, lens=35)),
        (b.last + 10, pose((-0.1, 0.62, 0.62), 196, 4.3, -0.05, lens=35)),
    ])
    kw = dict(depth=1.6, follow=True, edge=0.05, align="LEFT", x=-0.80, size=0.088, small=1.0)
    seq.labels(cam, a.a, a.text, [W("spot", a.a - 5), W("spacecraft", a.a)], hide=beat.f, y=0.38, name="spot45", **kw)
    seq.labels(cam, a.a, beat.text, beat.f + 2, hide=b.a, cut=True, y=0.38, name="few45", **kw)
    seq.labels(cam, a.a, words(b.text, "FIRST REAL", "MEASUREMENT"), [W("first", b.a), W("real", b.a)], y=0.38, name="first46", **kw)


# ============================================================================= desk_compass: shots 47-50


def word_card(fc, lines, w, h, size, name, ink=None):
    """A small card with a shot's words, one or two lines."""
    p = fc.sheet(name, w, h, "card", t=0.0012)
    n = len(lines)
    for i, ln in enumerate(lines):
        y = h * (0.5 - (i + 0.5) / n) - size * 0.36
        p[f"line{i}"] = fc.T(p.root, ln, size, 0.0, y, 0.0012, fc.mat(ink) if ink else None, max_w=w - 0.02)
    return p


def strip_card(fc, long_text, short_text, name="strips50"):
    """The two warnings to scale (18 h : 15 min = 72 : 1), as raised strips in printed tracks, each under its own words."""
    w, h = 0.47, 0.22
    p = fc.sheet(name, w, h, "ivory")
    r, z = p.root, fc.T_SHEET
    x0, full = -w / 2 + 0.020, w - 0.040
    p["bars"], p["heads"] = [], []
    for txt, y, frac, ink in ((long_text, 0.064, 1.0, "navy"), (short_text, -0.038, 0.25 / 18.0, "ink_red")):
        p["heads"].append(fc.T(r, txt, 0.0325, x0, y, z, fc.mat(ink), align="LEFT"))
        fc.box_frame(r, 0.0, y - 0.032, full + 0.003, 0.029, z, lw=0.0008, m=fc.mat("ink_light"))
        L = full * frac
        o = e2f.box("strip", (L, 0.026, 0.0030), (0, 0, 0), None, fc.mat(ink), bevel=0.0004)
        for v in o.data.vertices:
            v.co.x += L / 2                               # its origin is its left end: scale.x runs it out
        o.parent = r
        o.location = (x0, y - 0.032, z + 0.0016)
        p["bars"].append(o)
    p["ring_at"] = (x0 + full * 0.25 / 36.0, -0.070)
    return p


def own_only(root, a, b):
    """Render a prop only on frames a..b-1 without undoing the show/hide keys its parts already have: outside its
    shots it waits far under the floor."""
    hold = e2f.empty(root.name + "_hold", (0, 0, 0))
    root.parent = hold
    for f, v in ((a - 1, -50.0), (a, 0.0), (b - 1, 0.0), (b, -50.0)):
        e2f.key(hold, "location", f, v, 2)
    for c in seq.fcurves(hold):
        for k in c.keyframe_points:
            k.interpolation = "CONSTANT"


def scene_desk_compass(scene):
    import desk
    import forecast as fc
    D = desk.build_desk(None, dressing="back", mug_at=(-0.40, 0.14), calendar=False, planner=False)
    top, z = D["top"] + 0.0004, D["top"]
    s47, s48, s49, s50 = S(47), S(48), S(49), S(50)

    # ---- 47: the compass
    beat = s47.beats[0]
    lock = W("south", s47.a)
    c = fc.compass().at(-0.075, -0.085, top, 0)
    for f, d in ((s47.a - 6, 20), (s47.a + 5, 118), (s47.a + 14, 62), (lock - 1, 178.5), (lock + 5, 163), (lock + 10, 178), (lock + 15, 171), (lock + 20, 176), (beat.f - 2, 175.0), (beat.f + 2, 180.0)):
        fc.needle(c, d, f)
    for i, f in enumerate(range(beat.f + 4, s47.last + 1, 2)):
        fc.needle(c, 180.0 - (1.5 * math.exp(-i / 9.0) + 0.25 if i % 2 == 0 else 0.0), f)
    t1 = fc.tag(s47.text, size=0.026, h=0.052, w=0.150, name="tag_south").at(0.112, -0.070, top, -3)
    t2 = fc.tag(beat.text, size=0.026, h=0.052, w=0.200, name="tag_hard").at(0.135, -0.140, top, 2)
    seq.slide(t1.root, lock - 10, lock + 3, (0.32, 0.02, 0.0))
    seq.slide(t2.root, beat.f - 7, beat.f + 5, (0.36, -0.02, 0.0))
    cam = seq.Cam(scene, "cam_47", lens=55, fstop=8.0, clip=(0.03, 60.0)).cut(s47.a)
    cam.path([(s47.a - 8, desk_pose((0.030, -0.120, z), 0.53, 58, 97)),
              (beat.f - 4, desk_pose((0.030, -0.116, z), 0.50, 60, 92)),
              (s47.last + 8, desk_pose((0.030, -0.112, z), 0.455, 63, 88))])

    # ---- 48, 49: the dial
    timer = fc.dial_timer(minutes=0.0).at(-0.085, -0.085, top, 0)
    fc.timer(timer, 0.001, s48.a)
    f0, f1 = W("normal", s48.a) - 4, W("hour", s48.a)
    for k in range(25):                                   # wound up to the full hour, easing in and out
        u = k / 24
        fc.timer(timer, 60.0 * u * u * (3 - 2 * u) + 0.001 * (1 - u), round(f0 + (f1 - f0) * u))
    fc.timer(timer, 60.0, s49.a)
    g0, g1 = W("too", s49.a) - 2, W("fifteen", s49.a) + 4
    for k in range(1, 25):
        u = k / 24
        fc.timer(timer, 60.0 - 45.0 * u * u * (3 - 2 * u), round(g0 + (g1 - g0) * u))
    k48 = word_card(fc, words(s48.text, "NORMAL STORM:", "UP TO AN HOUR"), 0.250, 0.110, 0.0275, "card48").at(0.158, -0.085, top, -2)
    seq.slide(k48.root, f0 - 6, f0 + 8, (0.36, 0.02, 0.0))
    k49 = word_card(fc, words(s49.text, "THIS ONE:", "ABOUT 15 MINUTES"), 0.280, 0.110, 0.0275, "card49", ink="ink_red").at(0.172, -0.085, top, 2)
    seq.slide(k49.root, s49.a + 2, s49.a + 15, (0.36, -0.02, 0.0))
    seq.shot_cam(scene, s48, desk_pose((0.045, -0.122, z), 0.58, 60, 86), desk_pose((0.045, -0.122, z), 0.52, 61, 92), clip=(0.03, 60.0))
    seq.shot_cam(scene, s49, desk_pose((0.056, -0.120, z), 0.60, 57, 97), desk_pose((0.056, -0.122, z), 0.54, 62, 91), clip=(0.03, 60.0))

    # ---- 50: the two strips
    beat = s50.beats[0]
    p = strip_card(fc, s50.text, beat.text).at(0.0, -0.090, top, -1)
    long, short = p["bars"]
    seq.keys(long, "scale", [(s50.a + 8, (0.001, 1, 1)), (W("coming", s50.a) + 6, (1, 1, 1))], linear=True)
    e2f.visible(long, s50.a + 9, None)
    q = W("fifteen", s50.a)
    fc.key_drop(short, q, height=0.05, dur=7)
    fc.key_show(p["heads"][1], q - 2)
    rx, ry = p["ring_at"]
    ring = fc.hidden(fc.ring(p.root, rx, ry, fc.T_SHEET + 0.003, 0.015, 0.0195, radius=0.0012))
    fc.key_draw(ring, W("know", q), W("bad", q))
    # the desk lamp's spot picks the short strip out: the room dims a little, a warm pool stays on it
    others = [o for o in bpy.data.objects if o.type == "LIGHT"]
    li = bpy.data.lights.new("pick", "SPOT")
    li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = (1.0, 0.86, 0.62), rad(15), 0.7, 0.02
    lamp = e2f.link(bpy.data.objects.new("pick", li), None)
    lamp.location = (-0.42, -0.05, z + 0.62)
    lamp.rotation_euler = (Vector((-0.170, -0.155, z)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    seq.keys(li, "energy", [(s50.a, 0.0), (q - 6, 0.0), (q + 12, 22.0)])
    for data in {o.data for o in others}:
        e = data.energy
        seq.keys(data, "energy", [(s50.a, e), (q - 6, e), (q + 12, e * 0.42)])
    seq.shot_cam(scene, s50, desk_pose((0.0, -0.122, z), 0.60, 60, 95), desk_pose((-0.006, -0.124, z), 0.53, 64, 89), clip=(0.03, 60.0))

    for first, last, props in ((s47, s47, (c, t1, t2)), (s48, s49, (timer,)), (s48, s48, (k48,)), (s49, s49, (k49,)), (s50, s50, (p,))):
        for prop in props:
            own_only(prop.root, first.a, last.b)


SCENES = [
    seq.Scene("earth_night", (44,), scene_earth_night, "SPACE"),
    seq.Scene("space_lookout", (45, 46), scene_space_lookout, "SPACE"),
    seq.Scene("desk_compass", (47, 48, 49, 50), scene_desk_compass, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
