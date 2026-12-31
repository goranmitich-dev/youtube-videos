"""Solar Superstorm (video 16, photoreal remake), chapter 12 "The same night, replayed": shots 124-132, video frames
18449-19566 (1118 frames).

Frames here are chapter-local (0 = video frame 18449; see seq.py). Six scenes, one .blend each:
  desk_replay   DESK, the clock runs back to 10:04; the open binder and the bulletin; compass and timer   shots 124, 126, 127
  sun_replay    SPACE, the flash again from the other side of the spot group, the cloud leaving           shot 125
  tab_grid      TABLE, the model grid: long lines gray and open, the ground current stops at the blockers  shot 128
  town_lit      TOWN, the aurora over the street of shot 108, every window and streetlight on              shot 129 (showpiece)
  town_barn     TOWN, points of light climbing in the sky, then the tilt down to the parked tractor        shot 130
  town_morning  TOWN, the street, the television in the window, up to the calm sky: ONE camera             shots 131, 132 (showpiece)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch12.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch12 --stills --scene town_lit --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. At the desk they are printed on tags and
cards, over the model grid on white strips that ride with the camera, elsewhere they are crisp mid-air labels.
The satellites of shot 130 (climbing points with a small plume, three of which burn up) are built here.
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

CH = seq.chapter(12)
S = CH.shot
W = CH.W
rad = math.radians
BLUE = (0.62, 0.80, 1.0)
INK = (0.020, 0.024, 0.032)


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def smooth(t, a=0.0, b=1.0):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, k):
    return a + (b - a) * k


def mix(p, q, k):
    return tuple(lerp(a, b, k) for a, b in zip(p, q))


def toward(heading, pitch, d=1.0):
    """The vector d long: heading in degrees from north toward east, pitch up."""
    h, p = rad(heading), rad(pitch)
    return Vector((math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), math.sin(p))) * d


def gaze(at, heading, pitch, lens, focus, fstop=None):
    """A pose from where the camera stands and where it looks."""
    return seq.look(at, tuple(Vector(at) + toward(heading, pitch, focus)), lens=lens, fstop=fstop)


def fly(cam, a, b, fn, step=3):
    """A camera flown by a function: fn(frame) -> pose, keyed every few frames; moving on its first and last frame."""
    az = None
    for f in sorted(set(range(a, b + 1, step)) | {b}):
        p = dict(fn(f))
        if az is not None:
            p["az"] += 360.0 * round((az - p["az"]) / 360.0)
        az = p["az"]
        cam.key(f, p)
    for idb in cam._ids():
        for fc in seq.fcurves(idb):
            for k in fc.keyframe_points:
                k.handle_left_type = k.handle_right_type = "AUTO"
            fc.update()


def desk_pose(target, width, elev=60.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters of the desk at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def own_only(root, a, b):
    """Render a prop only on frames a..b-1 without undoing the show/hide keys its parts already have: outside its
    shot it waits far under the floor."""
    hold = e2f.empty(root.name + "_hold", (0, 0, 0))
    root.parent = hold
    for f, v in ((a - 1, -50.0), (a, 0.0), (b - 1, 0.0), (b, -50.0)):
        e2f.key(hold, "location", f, v, 2)
    for c in seq.fcurves(hold):
        for k in c.keyframe_points:
            k.interpolation = "CONSTANT"


# ============================================================================= desk_replay: shots 124, 126, 127


def scene_desk_replay(scene):
    import desk
    import forecast as fc
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False, mug_at=(-0.62, 0.12))
    z, top = D["top"], D["top"] + 0.0004
    s124, s126, s127 = S(124), S(126), S(127)
    clip = (0.03, 60.0)

    def label_tag(text, size, name, blue=False):
        t = fc.tag(text, size=size, h=size * 1.75, name=name)
        if blue:                                                     # SCENARIO keeps its pale blue
            plate = next(o for o in t.root.children if o.type == "MESH" and len(o.data.vertices) > 40 or o.name.startswith(name) and o.type == "MESH")
            plate.data.materials[0] = fc.col_mat("scenario_blue", BLUE)
        return t

    # ---- 124: the clock runs back from the collapse to the morning; the tags; the four fixes ticked off
    clock = fc.desk_clock(28, 31).at(-0.185, -0.055, z, 7)
    a, b = s124.a, W("place", s124.a) + 4
    for f in range(a, b + 1, 2):
        m = lerp(28 * 60 + 31, 10 * 60 + 4, smooth(f, a - 22, b))
        fc.clock(clock, 0, m, f)
    fc.clock(clock, 10, 4, b)
    props = [clock]
    lines = s124.text.split(" · ")
    for k, (ln, f, y) in enumerate(zip(lines, (a - 12, W("again", a) - 8, W("with", a) - 4), (0.052, -0.036, -0.124))):
        t = label_tag(ln, 0.049, f"tag124_{k}", blue=k == 0)
        t.at(-0.075 + t["size"][0] / 2, y, top + 0.0008 * k, (-2, 1.5, -1)[k])
        seq.slide(t.root, f, f + 12, (0.55, 0.02, 0.0))
        props.append(t)
    for n in range(4):
        t = fc.number_token(n + 1).at(-0.020 + 0.076 * n, -0.207, top, (-5, 4, -3, 6)[n])
        t["tick"].location.x += 0.012                                # beside the digit, not over it
        t["tick"].location.y += 0.006
        f = W("all", a) + 5 * n
        fc.key_draw(t["tick"], f, f + 8)
        props.append(t)
    for p in props:
        own_only(p.root, s124.a, s124.b)
    mid = (0.000, -0.098, z + 0.02)
    seq.shot_cam(scene, s124, desk_pose(mid, 0.66, 47, 96), desk_pose((0.0, -0.088, z + 0.02), 0.62, 50, 89), clip=clip)

    # ---- 126: the open binder, the bulletin beside it, the day's orders
    a = s126.a
    binder = fc.binder(open_deg=178.0).at(-0.020, -0.150, top, -1.5)
    bul = fc.bulletin().at(0.260, -0.175, top, 2.5)
    fc.set_shown(bul["arrival"])
    clock_t, fore, maint, slack = s126.text.split(" · ")
    t1 = label_tag(clock_t, 0.052, "tag126").at(0.222, 0.082, top, 1.5)
    t2 = label_tag(fore, 0.052, "tag126f").at(0.240, -0.026, top + 0.001, -1.5)
    seq.slide(t1.root, a - 4, a + 9, (0.60, 0.0, 0.0))
    f = W("forecast", a)
    seq.slide(t2.root, f - 8, f + 5, (0.60, 0.0, 0.0))
    c1 = fc.card(words(maint, *maint.split(" ")), w=0.34, h=0.150, size=0.052, name="card126m").at(-0.215, -0.072, top + 0.033, 2)
    c2 = fc.card([slack], w=0.33, h=0.082, size=0.052, name="card126s").at(-0.205, -0.200, top + 0.034, -1.5)
    f = W("cancel", a)
    seq.slide(c1.root, f - 4, f + 10, (-0.70, 0.02, 0.0))
    f = W("add", a)
    seq.slide(c2.root, f - 4, f + 10, (-0.70, -0.02, 0.0))
    for p in (binder, bul, t1, t2, c1, c2):
        own_only(p.root, s126.a, s126.b)
    seq.shot_cam(scene, s126, desk_pose((-0.005, -0.135, z), 0.86, 59, 94), desk_pose((0.000, -0.128, z), 0.84, 63, 88), clip=clip)

    # ---- 127: the compass locks on S, the timer stands at 15
    a = s127.a
    comp = fc.compass().at(-0.222, -0.090, top, 0)
    timer = fc.dial_timer(minutes=60.0).at(-0.040, -0.090, top, 0)
    for p in (comp, timer):
        p.root.scale = (0.85,) * 3
    south = W("south", a)
    for f, d in ((a - 4, 25), (a + 6, 112), (a + 14, 70), (south - 1, 179), (south + 5, 164), (south + 10, 180), (south + 15, 174), (south + 20, 180), (s127.last, 179.2)):
        fc.needle(comp, d, f)
    g0, g1 = W("fifteen", a) - 14, W("minutes", a)
    fc.timer(timer, 60.0, a)
    for k in range(13):
        fc.timer(timer, 60.0 - 45.0 * smooth(k / 12), round(lerp(g0, g1, k / 12)))
    tags = []
    for k, (ln, f, y) in enumerate(zip(s127.text.split(" · "), (a - 8, south - 8, W("fifteen", a) - 6), (0.004, -0.085, -0.174))):
        t = label_tag(ln, 0.046, f"tag127_{k}")
        t.at(0.062 + t["size"][0] / 2, y, top + 0.0008 * k, (-1.5, 1.5, -1)[k])
        seq.slide(t.root, f, f + 12, (0.50, 0.02, 0.0))
        tags.append(t)
    for p in [comp, timer] + tags:
        own_only(p.root, s127.a, s127.b)
    seq.shot_cam(scene, s127, desk_pose((0.022, -0.125, z), 0.72, 58, 87), desk_pose((0.018, -0.125, z), 0.68, 61, 93), clip=clip)


# ============================================================================= sun_replay: shot 125


def scene_sun_replay(scene):
    import sun
    s, beat = S(125), S(125).beats[0]
    R = sun.build_sun("LIFT")
    flash = W("flare", s.a)
    for f, v in ((s.a, 0.0), (flash - 7, 0.02), (flash + 1, 1.0), (flash + 16, 0.75), (s.last, 0.35)):
        sun.set_value(R, "flare", v, f)
    for f, v in ((s.a, 0.55), (flash - 7, 0.58), (flash + 1, 1.0), (s.last, 0.85)):          # so that the flash is a clear change
        sun.set_value(R, "loops", v, f)
    for f in sorted(set(range(s.a, s.b, 4)) | {s.last}):
        sun.cloud_grow(R, 0.80 * max(0.0, (f - flash - 4) / (s.last - flash - 4)) ** 1.25, f)
    p0 = pose((-0.9, -9.4, 0.8), 180, 35.0, 1.0, lens=50)             # chapter 1 sees the group from the other side
    p1 = pose((-1.4, -10.6, 1.0), 174, 31.0, 1.6, lens=50)
    cam = seq.shot_cam(scene, s, p0, p1, clip=sun.CLIP)
    kw = dict(small=1.0, depth=4.0, follow=True, edge=0.05, align="LEFT", x=0.03)
    clock, flare = s.text.split(" · ")
    seq.labels(cam, s.a, [clock, flare], [s.a + 3, flash], hide=beat.f - 1, y=0.38, size=0.090, name="flare125", **kw)
    seq.labels(cam, s.a, beat.text, [beat.f, W("flights", beat.f)], y=0.38, size=0.090, name="radio125", **kw)


# ============================================================================= tab_grid: shot 128


def ride_focus(cam, objs, a, b, at):
    """Things that ride with the camera keep their place in the picture and stay in focus while it travels: their
    distance follows the focus distance."""
    def dist(f):
        m, _ = cam.view(f)
        return (cam.rig.pivot.matrix_world.translation - m.translation).length
    d0 = dist(at)
    hold = e2f.empty(objs[0].name + "_hold", (0, 0, 0))
    hold.parent = cam.rig.cam
    for o in objs:
        o.parent = hold
    seq.keys(hold, "scale", [(f, (dist(f) / d0,) * 3) for f in list(range(a, b, 3)) + [b]], linear=True)


def strip(cam, frame, text, show, y, size, name):
    """A line of ink on its own white strip, riding with the camera: [text, plate]."""
    t = seq.labels(cam, frame, [text], show, y=y, size=size, near=0.06, follow=True, mat=e2f.mat_plain("ink_strip", INK, rough=0.6), name=name)[0]
    m, lens = cam.view(frame)
    depth = -t.location.z
    fh = depth * seq.SENSOR_H / lens
    t.data.offset = 0.010 * size * fh                                # a little heavier: dark ink on white looks thin
    bpy.context.view_layer.update()
    w = max(v[0] for v in t.bound_box) - min(v[0] for v in t.bound_box)
    plate = e2f.box(name + "_plate", (w + 0.07 * fh, size * 1.45 * fh, 0.0002), (0, 0, 0), None, seq.flat_mat("strip_white", (0.93, 0.91, 0.85), 1.0), bevel=0)
    seq.camera_only(plate)
    plate.parent = cam.rig.cam
    plate.location = (0, (y + size * 0.35) * fh, -depth * 1.002)
    seq.appear(plate, show, 10)
    return [t, plate]


def scene_tab_grid(scene):
    import gridmodel as gm
    s = S(128)
    G = gm.build_gridmodel("OPEN")
    gm.value(G, "ground_current", 0.0, s.a)
    gm.value(G, "ground_current", 0.10, W("already", s.a) - 12)
    gm.value(G, "ground_current", 1.0, W("blockers", s.a) + 6)
    f0, f1 = W("off", s.a) - 6, W("blockers", s.a) + 12
    cam = seq.Cam(scene, "cam_128", lens=50, fstop=5.0).cut(s.a)
    cam.path([
        (s.a - 14, pose((0.090, 0.010, 0.060), 70, 1.10, 0.60, lens=50, fstop=5.0)),
        (f0, pose((0.120, 0.005, 0.060), 80, 0.96, 0.50)),
        (f1, pose((0.250, 0.005, 0.075), 98, 0.62, 0.32)),
        (s.last + 10, pose((0.262, 0.004, 0.075), 103, 0.53, 0.275)),
    ])
    a, b = s.text.split(" · ")
    on = strip(cam, s.a, a, W("long", s.a), 0.385, 0.092, "off128") + strip(cam, s.a, b, W("blockers", s.a), 0.246, 0.092, "block128")
    ride_focus(cam, on, s.a, s.last, s.a)


# ============================================================================= town_lit: shot 129


def scene_town_lit(scene):
    import town
    s = S(129)
    T = town.build_town("LIT", light=2.6)
    T["key"]("red", [(s.a, 0.0), (W("turns", s.a) - 6, 0.05), (s.last, 0.42)])
    T["key"]("light", [(s.a, 2.6), (s.last, 4.6)])                   # red light is weaker on the ground: keep the houses readable
    T["key"]("aurora", [(s.a, 0.95), (s.last, 1.25)])
    T["aurora"]["run"](s.a, s.last, speed=3.0, start=40.0)
    cam = seq.Cam(scene, "cam_129", lens=24, fstop=11, clip=town.CLIP).cut(s.a)

    def shot(f):                                                     # from shot 108's eye level up over the street
        t = (f - s.a) / (s.last - s.a)
        u = 0.35 * t + 0.65 * smooth(t)
        return gaze((lerp(-1.3, 0.4, u), lerp(-27.0, -15.0, u), lerp(1.65, 7.4, u)), lerp(-3.0, 2.0, u), lerp(9.5, 7.0, u), 24, 30.0, 11)

    fly(cam, s.a, s.last, shot)
    clock, rest = s.text.split(" · ")
    seq.labels(cam, s.a, [clock] + words(rest, "RED AND GREEN", "FROM MAINE TO MEXICO"), [s.a + 4, W("red", s.a) - 4, W("Maine", s.a) - 8], y=0.40, size=0.089, small=1.0, depth=3.0,
               follow=True, edge=0.05, name="sky129")


# ============================================================================= town_barn: shot 130


def satellites(col, eye, a, b, lost_at, n=26, dist=230.0):
    """Points of light climbing the sky, each with a short plume under it. Three of them stall at `lost_at`, sink and
    burn out in an orange streak. Placed by direction from the camera's standpoint `eye`."""
    rnd = random.Random(130)
    head = seq.flat_mat("sat_head", (0.80, 0.90, 1.0), 5.0)
    plume = seq.flat_mat("sat_plume", (0.35, 0.60, 1.0), 1.1, alpha=0.45)
    hot = seq.flat_mat("sat_hot", (1.0, 0.50, 0.14), 4.5)
    trail = seq.flat_mat("sat_trail", (1.0, 0.34, 0.06), 2.2, alpha=0.70)

    def dot(name, r, tail, mats):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r)
        o = bpy.context.object
        o.name = name
        bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.02, radius2=r * 0.60, depth=tail, location=(0, 0, 0))
        c = bpy.context.object
        c.name = name + "_tail"
        for ob, m in ((o, mats[0]), (c, mats[1])):
            ob.data.materials.append(m)
            for old in list(ob.users_collection):
                old.objects.unlink(ob)
            col.objects.link(ob)
            seq.camera_only(ob)
        c.parent = o
        c.location = (0, 0, -tail / 2 - r * 0.3)
        o.rotation_mode = "QUATERNION"
        return o

    lost = {4: 0, 11: 9, 18: 17}
    for k in range(n):
        h0 = -58.0 + 76.0 * (k + 0.5) / n + rnd.uniform(-1.2, 1.2)
        p0 = 4.0 + 27.0 * ((k * 0.618) % 1.0)
        rate, lean = rnd.uniform(0.085, 0.120), rnd.uniform(0.020, 0.050)
        r = rnd.uniform(0.30, 0.46)
        gone = k in lost
        if gone:
            h0, p0, rate, r = (-34.0, -21.0, -9.0)[list(lost).index(k)], (24.0, 27.0, 22.0)[list(lost).index(k)], 0.09, 0.46

        def at(f, k=k, h0=h0, p0=p0, rate=rate, lean=lean, gone=gone):
            t = f - a
            if gone and f > lost_at + lost[k]:
                t1, q = lost_at + lost[k] - a, f - lost_at - lost[k]
                return Vector(eye) + toward(h0 + lean * t1 + 0.12 * q, p0 + rate * t1 + rate * q - 0.0068 * q * q, dist)
            return Vector(eye) + toward(h0 + lean * t, p0 + rate * t, dist)

        kinds = [(dot(f"sat_{k}", r, r * 11, (head, plume)), a, (lost_at + lost[k] + 8) if gone else b)]
        if gone:
            kinds.append((dot(f"sat_{k}_hot", r * 1.15, r * 32, (hot, trail)), lost_at + lost[k] + 8, lost_at + lost[k] + 44))
        for o, f0, f1 in kinds:
            for f in sorted(set(range(f0, f1 + 1, 3)) | {f1}):
                o.location = at(f)
                o.rotation_quaternion = (at(f + 1) - at(f - 1)).to_track_quat("Z", "Y")
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_quaternion", frame=f)
            if o.name.endswith("_hot"):
                seq.keys(o, "scale", [(f0, (0.6,) * 3), (f0 + 8, (1.0,) * 3), (f1 - 12, (0.9,) * 3), (f1, (0.01,) * 3)])
            e2f.visible(o, f0 if f0 > a else None, f1 if gone else None, children=True)


def scene_town_barn(scene):
    import town
    s, beat = S(130), S(130).beats[0]
    T = town.build_town("BARN", light=11.0)
    T["aurora"]["run"](s.a, s.last, speed=2.0, start=140.0)
    eye0, eye1 = (10.6, -1.0, 1.5), (8.3, 3.2, 1.05)
    satellites(T["col"], mix(eye0, eye1, 0.4), s.a, s.last, W("few", s.a) - 2)
    cam = seq.Cam(scene, "cam_130", lens=24, fstop=11, clip=town.CLIP).cut(s.a)

    def shot(f):
        t = (f - s.a) / (s.last - s.a)
        u = smooth(f, beat.f - 32, beat.f + 16)                      # the tilt down to the yard
        return gaze(mix(eye0, eye1, t), lerp(-21.0, -31.0, u), lerp(24.5 + 2.5 * smooth(f, s.a, beat.f - 32), 6.5, u), 24, 16.0, 11)

    fly(cam, s.a, s.last, shot)
    kw = dict(small=1.0, depth=3.0, follow=True, edge=0.05)
    seq.labels(cam, s.a, s.text, [W("satellites", s.a) + 4, W("few", s.a)], hide=beat.f - 2, y=0.39, size=0.089, name="sats130", **kw)
    seq.labels(cam, s.a, beat.text, beat.f, y=0.39, size=0.089, name="tractor130", **kw)


# ============================================================================= town_morning: shots 131, 132, one move


def scene_town_morning(scene):
    import town
    a, b = S(131), S(132)
    T = town.build_town("MORNING")
    tv = Vector(T["room"]["screen"])
    cam = seq.Cam(scene, "cam_131", lens=27, fstop=9, clip=town.CLIP).cut(a.a)
    near = W("news", a.a) + 6                                        # at the window as the news is named

    def shot(f):
        u = smooth(f, a.a - 26, near + 14)                           # down the street to the window
        v = smooth(f, b.a - 7, b.a + 56)                             # and up to the sky, over the street
        h = smooth(f, b.a - 24, b.a + 50)                            # turning north a little ahead of the climb
        w = max(0.0, f - b.a) / (b.last - b.a)
        at = Vector(mix((-3.0, 4.5, 2.5), (-9.70, 14.5, 1.95), u))
        d = tv - at
        h_tv, p_tv = math.degrees(math.atan2(d.x, d.y)), math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
        k = smooth(u, 0.15, 0.85)
        head, pitch = lerp(-22.0, h_tv, k), lerp(5.0, p_tv + 2.6, k)
        at = at + Vector((7.0 * v, -3.0 * v + 1.5 * w, 6.0 * v + 2.4 * w))
        return gaze(at, lerp(head, -15.0, h) + 3.0 * w * v, lerp(pitch, 17.0, v) + 2.0 * w * v, lerp(lerp(25, 34, u), 25, v), lerp(d.length, 40.0, v), 9)

    fly(cam, a.a, b.last, shot)
    kw = dict(small=1.0, depth=1.2, follow=True, edge=0.05)
    m, news = a.text.split(" · ")
    ts = seq.labels(cam, a.a, [m, news], [W("morning", a.a) - 6, W("story", a.a)], hide=b.a, cut=True, y=0.40, size=0.089, name="morning131", **kw)
    ts2 = seq.labels(cam, a.a, b.text, W("boring", b.a) + 2, y=0.24, size=0.110, name="boring132", **kw)
    # the lens changes on the way: the words keep their size in the picture
    lens = next(c for c in seq.fcurves(cam.rig.cam.data) if c.data_path == "lens")
    hold = e2f.empty("steady_131", (0, 0, 0))
    hold.parent = cam.rig.cam
    for o in ts + ts2:
        o.parent = hold
    seq.keys(hold, "scale", [(f, (lens.evaluate(a.a) / lens.evaluate(f),) * 2 + (1.0,)) for f in list(range(a.a, b.last, 3)) + [b.last]], linear=True)


SCENES = [
    seq.Scene("desk_replay", (124, 126, 127), scene_desk_replay, "DESK"),
    seq.Scene("sun_replay", (125,), scene_sun_replay, "SPACE"),
    seq.Scene("tab_grid", (128,), scene_tab_grid, "TABLE"),
    seq.Scene("town_lit", (129,), scene_town_lit, "TOWN"),
    seq.Scene("town_barn", (130,), scene_town_barn, "TOWN"),
    seq.Scene("town_morning", (131, 132), scene_town_morning, "TOWN"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
