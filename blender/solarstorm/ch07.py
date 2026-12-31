"""Solar Superstorm (video 16, photoreal remake), chapter 7 "Satellites and GPS": shots 57-69, video frames
8227-10315 (2089 frames).

Frames here are chapter-local (0 = video frame 8227; see seq.py). Eight scenes, one .blend each:
  earth_limb    SPACE, the edge of the air puffs upward beside an altitude scale        shot 57 (the scale is built here)
  space_drag    SPACE, a satellite in the thin air, its orbit line sags                 shot 58 (showpiece)
  space_stack   SPACE, 49 flat satellites drift apart, 38 burn up, 11 climb: ONE camera shots 59, 60 (showpiece)
  desk_scale    DESK, the five-step storm scale                                         shot 61
  earth_swarm   SPACE, the satellites round the Earth; orbit lines smear; tonight       shots 62, 63, 64, 65 (showpiece)
  desk_gps      DESK, the paper map; the dealer notice                                  shots 66, 68
  earth_gps     SPACE, GPS rays through the disturbed layer                             shot 67
  field_top     TOWN, the tractor's wandering row, then the field and the low Sun       shot 69 (showpiece, one move)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch07.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch07 --stills --scene space_stack --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. In space and over the field they are crisp
mid-air labels (REAL in gold, SCENARIO in pale blue); at the desk they are printed on slips, tags and the notice.
Shot 60's label counts up to its final words as the satellites burn (the count follows craft.key_outcome's burn frames).
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(7)
S = CH.shot
W = CH.W
rad = math.radians
GOLD, SKY = (0.95, 0.72, 0.25), (0.62, 0.80, 1.0)


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def tagged(cam, frame, text, shows, hide=None, x=0.0, y=0.36, size=0.094, tag=0.090, gap=1.0, **kw):
    """Capitals are about half of `size`: 0.090 and more keeps them over 4.5 % of the frame's height.
    Words that begin with REAL or SCENARIO: that word first, in its color, the other lines under it."""
    first, *rest = text.split(" · ")
    c = {"REAL": GOLD, "SCENARIO": SKY}[first]
    m = bpy.data.materials.get("tag_" + first) or e2f.mat_plain("tag_" + first, c, rough=0.6)
    a = seq.labels(cam, frame, [first], shows[0], hide, x=x, y=y, size=tag, gap=gap, mat=m, name=f"tag_{frame}", **kw)
    b = seq.labels(cam, frame, rest, shows[1:], hide, x=x, y=y - gap * (tag + size) / 2, size=size, gap=gap, name=f"real_{frame}", **kw)
    return a + b


def steady(cam, objs, at, a, b):
    """Labels that ride with a camera whose lens changes: keep the size they had at frame `at` (frames a..b)."""
    fc = next(c for c in seq.fcurves(cam.rig.cam.data) if c.data_path == "lens")
    hold = e2f.empty(f"steady_{cam.name}_{at}_{a}", (0, 0, 0))
    hold.parent = cam.rig.cam
    for o in objs:
        o.parent = hold
    seq.keys(hold, "scale", [(f, (fc.evaluate(at) / fc.evaluate(f),) * 2 + (1.0,)) for f in list(range(a, b, 3)) + [b]], linear=True)
    return objs


def aside(p, k):
    """The same view with its subject moved k units to the right in the picture (words on the left)."""
    a = rad(p["az"])
    q = dict(p)
    q["target"] = tuple(Vector(p["target"]) - Vector((math.sin(a), math.cos(a), 0)) * k)
    return q


def between(p, q, t):
    """The pose a fraction t of the way from p to q."""
    mix = lambda a, b: a + (b - a) * t  # noqa: E731
    out = {k: mix(p[k], q[k]) for k in ("az", "dist", "height", "lens")}
    out["target"] = tuple(mix(a, b) for a, b in zip(p["target"], q["target"]))
    out["fstop"] = p["fstop"]
    return out


def globe_under(col, sun, altitude, place, heading=0.0, radius=4000.0, cover=None):
    """The real globe (earth.py) where craft.py has its stand-in: `place` (lat, lon) lies straight under the origin."""
    import earth
    c = Vector((0, 0, -(radius + altitude)))
    E = earth.build_earth("LIMB", center=tuple(c), radius=radius, col=col, world=False, sun=sun, clouds=cover)
    up = earth.sun_vector(*place)
    turn = Matrix.Rotation(rad(heading), 3, "Z") @ up.rotation_difference(Vector((0, 0, 1))).to_matrix()
    E["root"].rotation_euler = turn.to_euler()
    for o in (E["globe"], E["clouds"], E["air"]):
        o.visible_shadow = False
    # the camera flies inside the set's air shell, which shows nothing from inside: a lower shell, just under the craft
    #  (its glow has faded out by then, so the shell's edge does not show)
    E["air"].scale = ((1.0 + 0.80 * altitude / radius) / earth.AIR_TOP,) * 3
    return E


# ============================================================================= earth_limb: shot 57


def altitude_scale(cam, frame, x, foot, top, col):
    """A plain upright scale standing on the edge of the Earth at picture x: a thin post, ticks, and a pointer.
    Returns the pointer (its local Y is the height). foot, top: heights over the ground in units."""
    m, lens = cam.view(frame)
    eye = m.translation
    right = (m.to_3x3() @ Vector((1, 0, 0))).normalized()
    # the point of the horizon that lies at picture x: search along the view ray's height
    best = None
    for i in range(2001):
        y = -0.5 + i / 2000
        d = (m.to_3x3() @ Vector((x * seq.SENSOR_H / lens, y * seq.SENSOR_H / lens, -1))).normalized()
        t = -eye.dot(d)
        b = (eye + d * t).length
        if best is None or abs(b - 10.0) < best[0]:
            best = (abs(b - 10.0), eye + d * t)
    p = best[1]
    up = p.normalized()
    z = (eye - p).normalized()
    z = (z - up * z.dot(up)).normalized()
    xa = up.cross(z)
    if xa.dot(right) < 0:
        xa, z = -xa, -z
    root = e2f.empty("scale_root", tuple(up * 10.0), col)
    root.rotation_euler = Matrix((xa, up, z)).transposed().to_euler()
    ink = seq.flat_mat("scale_ink", (0.93, 0.90, 0.82), 1.1)
    hot = seq.flat_mat("scale_hot", (1.0, 0.62, 0.16), 1.6)

    def bar(nm, w, h, xx, yy, mat, parent=root):
        o = e2f.box(nm, (w, h, 0.002), (xx, yy, 0), col, mat, bevel=0)
        o.parent = parent
        return seq.camera_only(o)
    bar("scale_post", 0.010, top - foot, 0, (top + foot) / 2, ink)
    n = 10
    for i in range(n + 1):
        big = i % 5 == 0
        ln = 0.13 if big else 0.07
        bar(f"scale_tick{i}", ln, 0.010 if big else 0.007, ln / 2, foot + (top - foot) * i / n, ink)
    ptr = e2f.empty("scale_pointer", (0, foot, 0.01), col)
    ptr.parent = root
    me = bpy.data.meshes.new("scale_arrow")
    me.from_pydata([(-0.025, 0, 0), (-0.125, 0.045, 0), (-0.125, -0.045, 0)], [], [(0, 1, 2)])
    me.materials.append(hot)
    a = e2f.link(bpy.data.objects.new("scale_arrow", me), col)
    a.parent = ptr
    seq.camera_only(a)
    return ptr


def scene_earth_limb(scene):
    import earth
    s = S(57)
    E = earth.build_earth("LIMB")
    f0, f1 = W("heating") - 8, W("swells") + 14
    fm = (f0 + f1) // 2
    earth.ramp_value(E, "swell", [(f0, 0.0), (fm, 0.55), (f1, 1.0)])
    p0 = earth.view_pose("LIMB", "edge")
    p0["target"] = tuple(Vector(p0["target"]) * 1.012)
    cam = seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.05, orbit=3.0, pan=(0, 0, 0.10)), clip=earth.CLIP)
    ptr = altitude_scale(cam, (s.a + s.last) // 2, 0.60, 0.05, 0.62, E["col"])
    seq.keys(ptr, "location", [(f0, (0, 0.07, 0.01)), (fm, (0, 0.27, 0.01)), (f1, (0, 0.46, 0.01))])
    seq.labels(cam, s.a, s.text, W("top"), x=0.0, y=0.36, size=0.092, depth=2.0, follow=True, col=E["col"])


# ============================================================================= space_drag: shot 58

DRAG_ALT = 160.0


def scene_space_drag(scene):
    import craft
    s = S(58)
    R = craft.build_craft("DRAG", scene, earth=False)
    globe_under(R["col"], R["sun_dir"], DRAG_ALT, (24.0, -88.0), heading=-60)
    scene.cycles.transparent_max_bounces = 24
    air, orb = R["air"], R["orbit"]
    a = W("suddenly") - 12
    craft.key_value(air, "drag", [(s.a, 0.0), (a, 0.05), (W("through", a), 0.75), (s.b, 0.85)])
    craft.key_value(air, "phase", [(s.a, 0.0), (s.b, 14.0 * s.frames / 30)])
    seq.set_linear(air["value_mats"]["phase"][0].node_tree, None, 'nodes["phase"]')
    craft.key_sag(orb, [(a, 0.0), (s.b + 6, 1.0)])
    # the drag tips the craft a little: it shivers as the air thickens
    r = R["craft"]["root"]
    for f in range(a, s.b + 1, 3):
        k = min(1.0, (f - a) / 40)
        e2f.key(r, "rotation_euler", f, (0.010 * k * math.sin(f * 0.9), 0.012 * k * math.sin(f * 0.61 + 1), 0.008 * k * math.sin(f * 0.47 + 2)))
    cam = seq.Cam(scene, "cam_58", lens=32, clip=(0.1, 12000.0)).cut(s.a)
    cam.path([(s.a, pose((1.4, 0.0, -1.4), 62, 12.5, 2.6, lens=32)), (s.last, pose((7.2, 0.0, -3.4), 104, 19.0, 4.6, lens=28))])
    ws = seq.labels(cam, s.last, s.text, W("suddenly"), x=0.0, y=0.37, size=0.093, depth=4.0, follow=True, edge=0.05, col=R["col"])
    steady(cam, ws, s.last, W("suddenly") - 2, s.last)


# ============================================================================= space_stack: shots 59, 60 (one move)

STACK_ALT = 132.0


def counter(cam, col, frame, text, burns, y, size, depth):
    """The label "38 OF 49 LOST", its number counting 1, 2, ... to its final value at the frames in `burns`."""
    num, rest = text.split(" ", 1)
    n = int(num)
    assert n == len(burns)
    fh = depth * seq.SENSOR_H / cam.view(frame)[1]
    hold = e2f.empty("counter", (0, y * fh, -depth), col)
    hold.parent = cam.rig.cam
    mat = seq.label_mat()
    tail = seq._crisp_line("count_rest", rest, size * fh, col, mat, "LEFT", 0.05)
    full = seq._crisp_line("count_n38", num, size * fh, col, mat, "RIGHT", 0.05)
    bpy.context.view_layer.update()
    gap = 0.27 * size * fh
    wide = full.dimensions.x + gap + tail.dimensions.x
    x0 = -wide / 2 + full.dimensions.x
    tail.location, tail.rotation_euler, tail.parent = (x0 + gap, 0, 0), (0, 0, 0), hold
    starts = [max(frame, round(b)) for b in burns] + [None]
    for i in range(1, n + 1):
        a, b = (frame if i == 1 else starts[i - 1]), starts[i]
        if b is not None and b <= a:
            continue
        o = full if i == n else seq._crisp_line(f"count_n{i}", str(i), size * fh, col, mat, "RIGHT", 0.05)
        o.location, o.rotation_euler, o.parent = (x0, 0, 0), (0, 0, 0), hold
        e2f.visible(o, a, b)
    e2f.visible(tail, frame, None)
    e2f.key(hold, "scale", frame, (0.001,) * 3)
    e2f.key(hold, "scale", frame + 8, (1, 1, 1))
    return hold


def scene_space_stack(scene):
    import craft
    s, t = S(59), S(60)
    R = craft.build_craft("STACK", scene, earth=False)
    globe_under(R["col"], R["sun_dir"], STACK_ALT, (30.0, -70.0), heading=-40)
    scene.cycles.transparent_max_bounces = 24
    st = R["craft"]
    a, b = t.a - 20, t.b + 12               # the last streaks are still falling at the cut
    craft.key_gap(st, [(s.a, 0.27), (W("forty-nine") - 6, 0.34), (W("satellites", s.a), 1.10), (a, 3.0)])
    lost, kept, burns = craft.key_outcome(st, a, b, gap=3.0)
    print("OUTCOME lost", len(lost), "climb", len(kept), "burn frames", round(burns[0]), round(burns[-1]))
    cam = seq.Cam(scene, "cam_59", lens=35, clip=(0.1, 12000.0)).cut(s.a)
    cam.path([
        (s.a, pose((1.5, 0.0, -1.2), 24, 13.0, 3.0, lens=35)),
        (W("forty-nine"), pose((0.6, 0.0, -1.3), 36, 16.5, 3.9, lens=35)),
        (W("met"), pose((6.0, 0.0, -4.0), 46, 48.0, 7.0, lens=34)),
        (t.a, pose((18.0, 0.0, -13.0), 66, 118.0, 12.0, lens=32)),
        (t.last, pose((22.0, 0.0, -16.0), 76, 138.0, 13.0, lens=32)),
    ])
    ws = tagged(cam, s.a, s.text, [s.a + 3, W("February"), W("forty-nine")], hide=t.a - 2, y=0.42, size=0.095, small=0.97, depth=4.0, follow=True, edge=0.05, col=R["col"])
    steady(cam, ws, s.a, s.a, t.a)
    steady(cam, [counter(cam, R["col"], t.a, t.text, burns, 0.375, 0.102, 4.0)], t.a, t.a, t.last)


# ============================================================================= DESK


def desk_pose(target, width, elev=60.0, az=90.0, lens=55, fstop=8.0):
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def desk_set():
    import desk
    return desk.build_desk(None, dressing="back", mug_at=(-0.40, 0.14), calendar=False, planner=False)["top"]


def slip(lines, x, y, z, turn, size=0.020, w=None, name="slip"):
    """The on-screen words printed on a strip of card, one line or more."""
    import forecast as fc
    lines = [lines] if isinstance(lines, str) else lines
    w = w or max(fc.measure(ln, size) for ln in lines) + 0.030
    n = len(lines)
    p = fc.sheet(name, w, size * (0.95 + 1.3 * n), "card", fc.T_CARD)
    for i, ln in enumerate(lines):
        fc.T(p.root, ln, size, 0.0, ((n - 1) / 2 - i) * size * 1.3 - size * 0.36, fc.T_CARD)
    return p.at(x, y, z, turn)


def scene_desk_scale(scene):
    import forecast as fc
    z = desk_set()
    s = S(61)
    bt = s.beats[0]
    p = fc.storm_scale().at(-0.098, -0.10, z + 0.0004, -1.5)
    names = {o.data.body: o for o in p.root.children if o.type == "FONT"}
    names["STRONG"].data.materials[0] = names["MODERATE"].data.materials[0]   # dark on the pale orange
    for o in p.root.children:                                 # the printed names, larger
        if o.type == "FONT":
            k = 2.0 if o.data.body == "STORM SCALE" else 2.08
            o.scale = tuple(v * k for v in o.scale)
            o.location.y -= 0.0022
    fc.key_pulse(p, bt.f, s.last, period=30)
    a = slip(words(s.text, "STORM RATING:", "MINOR"), 0.136, -0.052, z + 0.0004, 1.0, size=0.031, name="rating")
    b = slip(words(bt.text, "THE LOWEST", "STEP"), 0.134, -0.171, z + 0.0004, -0.8, size=0.031, name="lowest")
    seq.slide(a.root, s.a - 4, s.a + 16, (0.36, 0.02, 0.0))
    seq.slide(b.root, bt.f - 6, bt.f + 10, (0.36, -0.02, 0.0))
    seq.shot_cam(scene, s, desk_pose((0.010, -0.122, z), 0.515, 63, 93), desk_pose((0.010, -0.138, z), 0.485, 65, 87), clip=(0.03, 60.0))


def clean_river(p):
    """The map's river is drawn as overlapping pieces whose joints show; draw the same course as one ribbon."""
    old = next(o for o in p.root.children if o.name.startswith("river"))
    vs = [v.co for v in old.data.vertices]
    x0, x1 = min(v.x for v in vs) + 0.002, max(v.x for v in vs) - 0.002
    top = max(v.z for v in vs)
    n, hw = 90, 0.0048
    course = lambda x: -0.050 + 0.020 * math.sin((x + 0.142) / 0.284 * 30 * 0.33)  # noqa: E731
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        d = Vector((1.0, (course(x + 1e-4) - course(x - 1e-4)) / 2e-4)).normalized()
        w = hw * (1 + 0.16 * math.sin(i * 0.31) + 0.08 * math.sin(i * 0.83))
        pts += [(x - d.y * w, course(x) + d.x * w, top), (x + d.y * w, course(x) - d.x * w, top)]
    me = bpy.data.meshes.new("river_ribbon")
    me.from_pydata(pts, [], [(2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(n)])
    me.materials.append(old.data.materials[0])
    o = e2f.link(bpy.data.objects.new("river_ribbon", me), old.users_collection[0])
    o.parent, o.location = old.parent, old.location
    bpy.data.objects.remove(old)


def scene_desk_gps(scene):
    import forecast as fc
    z = desk_set()
    # shot 66: the map
    s = S(66)
    p = fc.fix_map().at(0.0, -0.135, z + 0.0004, 1.5)
    clean_river(p)
    q = slip(s.text, 0.0, 0.021, z + 0.0004, -0.8, size=0.035, name="fuzzy")
    f = W("get", s.a) - 4
    for fr, r in ((s.a, 0.010), (f, 0.012), (f + 20, 0.046), (f + 27, 0.041), (f + 46, 0.080), (s.last, 0.084)):
        fc.circle(p, r, fr)
    seq.only([p.root, q.root], s.a, s.b)
    seq.shot_cam(scene, s, desk_pose((0.004, -0.092, z), 0.51, 63, 94), desk_pose((0.004, -0.088, z), 0.475, 65, 89), clip=(0.03, 60.0))
    # shot 68: the dealer notice
    s = S(68)
    n = fc.dealer_notice().at(0.066, -0.125, z + 0.0004, -1.5)
    head = next(o for o in n.root.children if o.type == "FONT" and o.data.body == "DEALER NOTICE")
    head.scale = tuple(v * 1.70 for v in head.scale)          # on-screen words: as large as the others
    fc.key_wipe(n["bands"], W("extremely", s.a), W("compromised", s.a) + 14)
    _, date, _ = s.text.split(" · ")
    r = fc.tag("REAL", gold=True, h=0.050, size=0.026, name="tag_real").at(-0.140, -0.055, z + 0.0004, 3.0)
    d = fc.tag(date, h=0.050, size=0.026, name="tag_date").at(-0.142, -0.120, z + 0.0004, -2.0)
    seq.only([n.root, r.root, d.root], s.a, s.b, children=False)
    for o in [c for g in (n, r, d) for c in g.root.children_recursive if c not in n["bands"]]:
        e2f.visible(o, s.a, s.b, children=False)
    cam = seq.Cam(scene, "cam_68", lens=55, fstop=8.0, clip=(0.03, 60.0)).cut(s.a)
    cam.path([(s.a, desk_pose((-0.012, -0.128, z), 0.442, 64, 95)), (W("quote", s.a), desk_pose((-0.010, -0.132, z), 0.434, 65, 92)),
              (s.last, desk_pose((-0.008, -0.136, z), 0.412, 66, 86))])


# ============================================================================= earth_swarm: shots 62-65


def scene_earth_swarm(scene):
    import earth
    import magneto as mg
    a, b, c, d = S(62), S(63), S(64), S(65)
    night = (-20.0, 84.0)
    E = earth.build_earth("FAR", sun=night, aurora=True, stars=0.6)
    M = mg.build_magneto("SWARM", globe=False)
    col = M["col"]
    M["earth"] = E
    earth.aurora_keys(E, size=[(0, 42.0)], bright=[(d.a - 1, 0.0), (d.a, 1.0)], red=[(0, 1.0)])
    seq.set_linear(E["values"]["aurora"].id_data, {d.a - 1}, 'nodes["aurora"]')
    only_night = E["aurora"]
    seq.only(only_night, d.a, d.b)
    for f, sun in ((a.a, mg.SWARM_SUN), (c.b - 1, mg.SWARM_SUN), (d.a, night)):
        earth.set_sun(E, sun, f)
    # the satellites: shots 62, 63, 65; the orbit lines of the tracking picture: shot 64
    mg._tracks(M, scene, col, {})
    pts = [M["swarm"], M["orbits"]]
    for o in pts + [M["tails"]]:
        for p in ("hide_render", "hide_viewport"):
            for f, hid in ((c.a - 1, False), (c.a, True), (d.a - 1, True), (d.a, False)):
                e2f.key(o, p, f, hid)
    seq.only([M["tracks"]], c.a, c.b)
    fire = W("fired")
    mg.swarm_burn(M, fire - 4, b.b + 20)
    burn = M["swarm_group"].nodes["burn"].outputs[0]
    mg._pts(burn, [(d.a - 1, 1.0), (d.a, 0.0)])
    mg.swarm_safe(M, W("some", d.a) + 6, d.beats[0].f + 20, share=0.45)
    mg.swarm_lost(M, d.beats[0].f - 14, d.b + 24)
    mg.tracks_smear(M, [(c.a + 14, 0.0), (W("moving"), 0.85), (c.b, 1.0)])

    # 62: the whole crowd
    g = mg.view_pose("SWARM", "globe")
    p0 = aside(dict(g, az=92, dist=46, height=14), 8.0)
    p1 = aside(dict(g, az=78, dist=40, height=11), 7.0)
    cam = seq.shot_cam(scene, a, p0, p1, clip=mg.CLIP)
    tagged(cam, a.a, a.text, [a.a + 3, W("May", a.a)], x=-0.80, y=0.28, size=0.105, tag=0.090, depth=3.0, follow=True, align="LEFT", col=col, edge=0.05)

    # 63: down to the limb for the burn
    lim = mg.view_pose("SWARM", "limb")
    cam = seq.Cam(scene, "cam_63", lens=32, clip=mg.CLIP).cut(b.a)
    cam.path([(b.a, aside(dict(g, az=82, dist=33, height=11, lens=32), 5.0)), (fire + 6, aside(dict(lim, dist=17.0, height=4.6, lens=30), 2.6)), (b.last, aside(dict(lim, az=56, dist=15.0, height=4.4, lens=30), 2.2))])
    k = [W("nearly"), W("all", b.a), W("satellites", b.a), W("satellites", b.a) + 5]
    ws = seq.labels(cam, b.a, words(b.text, "NEARLY HALF OF ALL", "ACTIVE LOW-ORBIT", "SATELLITES", "MANEUVERED"), k, hide=b.beats[0].f - 2, x=-0.82, y=0.42, size=0.091, small=1.0, gap=1.0, depth=2.0,
               follow=True, align="LEFT", col=col, edge=0.05, name="half")
    ws += seq.labels(cam, b.a, b.beats[0].text, b.beats[0].f, x=-0.82, y=0.40, size=0.092, depth=2.0, follow=True, align="LEFT", col=col, edge=0.05, name="thousands")
    steady(cam, ws, b.a, b.a, b.last)

    # 64: the tracking picture
    t = mg.view_pose("TRACKS", "globe")
    cam = seq.shot_cam(scene, c, aside(dict(t, az=96, dist=42, height=15), 7.0), aside(dict(t, az=82, dist=35, height=12), 6.0), clip=mg.CLIP)
    seq.labels(cam, c.a, words(c.text, "TRACKING", "A MOVING", "CROWD"), [W("track"), W("track") + 5, W("track") + 10], x=-0.82, y=0.26, size=0.096, small=1.0, gap=1.1, depth=3.0, follow=True, align="LEFT",
               col=col, edge=0.05, name="tracking")

    # 65: tonight
    cam = seq.shot_cam(scene, d, aside(dict(lim, az=88, dist=19.0, height=6.0, lens=30), 5.0), aside(dict(lim, az=78, dist=15.5, height=5.0, lens=30), 4.0), clip=mg.CLIP)
    tagged(cam, d.a, d.text, [d.a + 3, d.a + 3, W("worse")], hide=d.beats[0].f - 2, small=1.0, x=-0.82, y=0.42, depth=2.0, follow=True, align="LEFT", col=col, edge=0.05)
    seq.labels(cam, d.a, d.beats[0].text, d.beats[0].f, x=-0.82, y=0.40, size=0.094, depth=2.0, follow=True, align="LEFT", col=col, edge=0.05, name="lost")


# ============================================================================= earth_gps: shot 67


def scene_earth_gps(scene):
    import magneto as mg
    s = S(67)
    M = mg.build_magneto("GPS")
    mg.gps_disturb(M, 0.0, s.a)
    mg.gps_disturb(M, 0.0, W("cross") - 10)
    mg.gps_disturb(M, 1.0, W("disturbed"))
    p = mg.view_pose("GPS", "rays")
    cam = seq.shot_cam(scene, s, p, seq.nudge(p, push=0.12, orbit=5.0), clip=mg.CLIP)
    seq.labels(cam, s.a, words(s.text, "GPS CROSSES THE", "SAME DISTURBED AIR"), [W("signals"), W("signals") + 5], x=0.42, y=0.32, size=0.092, small=1.0, gap=1.1, depth=1.5, follow=True, edge=0.05, col=M["col"])


# ============================================================================= field_top: shot 69


def scene_field_top(scene):
    import land
    s = S(69)
    bt = s.beats[0]
    # a lower Sun, in the picture at the end; the light itself comes from the same side, a little higher
    land.TOP_AIR = dict(stops=[(0.0, (0.62, 0.47, 0.36)), (0.07, (0.52, 0.45, 0.42)), (0.25, (0.34, 0.41, 0.52)), (1.0, (0.24, 0.34, 0.52))], sun=(2.1, 52.0),
                        glow=(0.62, 0.34, 0.13), glow_pow=8.0, halo=(6.0, 4.2, 2.4), halo_pow=6000.0, lamp=(17.0, 56.0))
    L = land.build_land("FIELD_TOP", wander=2.5, wander_from=-26.0, planted_to=-22.0)
    far_ground(L, land)
    land.plant(L, s.a, -20.0, s.b, 40.0)
    top = land.view_pose("FIELD_TOP", "start")
    cam = seq.Cam(scene, "cam_69", lens=35, clip=land.CLIP).cut(s.a)
    cam.path([
        (s.a, dict(top, target=(-14.0, 1.0, 0.0), az=90, dist=9.0, height=38.0)),
        (bt.f, dict(top, target=(-2.0, 1.0, 0.0), az=96, dist=12.0, height=40.0)),
        (s.last, pose((12.0, 2.5, 0.0), 151, 45.0, 14.8, lens=24)),
    ])
    ws = seq.labels(cam, s.a, s.text, W("rows", s.a), x=0.0, y=0.24, size=0.093, depth=5.0, follow=True, edge=0.05, col=L["col"])
    steady(cam, ws, s.a, s.a, s.last)


def far_ground(L, land):
    """The country beyond the field, for the view that takes in the horizon: a wide plain in soft field colors, and
    the set's own haze over everything."""
    m, nd, bsdf = e2f.material("far_country", Roughness=0.95)
    pos = e2f.object_coords(nd)
    vo = nd.new("ShaderNodeTexVoronoi", voronoi_dimensions="2D", distance="CHEBYCHEV", inputs={"Scale": 0.0085, "Randomness": 0.6})
    nd.l.new(pos, vo.inputs["Vector"])
    sep = nd.new("ShaderNodeSeparateColor")
    nd.l.new(vo.outputs["Color"], sep.inputs[0])
    nd.set(bsdf, "Base Color", nd.ramp(sep.outputs[0], [(0.0, (0.10, 0.075, 0.045)), (0.4, (0.09, 0.12, 0.035)), (0.7, (0.19, 0.15, 0.07)), (1.0, (0.06, 0.09, 0.03))]))
    me = bpy.data.meshes.new("far_country")
    r = 5000.0
    me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = e2f.link(bpy.data.objects.new("far_country", me), L["col"])
    o.location.z = -0.6
    # hedges and trees along the field edges out there
    rng = np.random.default_rng(69)
    bark, leaf = land.tree_mats((0.030, 0.045, 0.014))
    protos = [land.tree(f"hedge_tree{k}", L["col"], bark, leaf, 60 + k, 10.0, 2400) for k in range(4)]
    k = 420
    row = rng.integers(0, 4, k)
    dist, slant = np.array([210.0, 340.0, 520.0, 800.0])[row], np.array([0.12, -0.10, 0.06, -0.05])[row]
    side = rng.uniform(-0.85, 0.85, k) * dist * 1.2
    fwd = dist + slant * side + rng.normal(0, 5, k)
    a = rad(29.0)                                             # square to the last view's direction
    x, y = fwd * math.cos(a) - side * math.sin(a), fwd * math.sin(a) + side * math.cos(a)
    keep = np.sin(side * 0.021 + row * 2.0) > -0.55
    s = rng.uniform(0.8, 1.5, k)
    land.LP.scatter("hedges", L["col"], protos, np.stack([x, y, np.full(k, -0.8)], 1)[keep], np.stack([s, s, s * rng.uniform(0.7, 1.0, k)], 1)[keep])
    for m in list(bpy.data.materials):
        if m.users and m.node_tree and not m.name.startswith("lab"):
            land._fade(m, land.TOP_AIR, 0.0013, 60.0)


SCENES = [
    seq.Scene("earth_limb", (57,), scene_earth_limb, "SPACE"),
    seq.Scene("space_drag", (58,), scene_space_drag, "SPACE"),
    seq.Scene("space_stack", (59, 60), scene_space_stack, "SPACE"),
    seq.Scene("desk_scale", (61,), scene_desk_scale, "DESK"),
    seq.Scene("earth_swarm", (62, 63, 64, 65), scene_earth_swarm, "SPACE"),
    seq.Scene("desk_gps", (66, 68), scene_desk_gps, "DESK"),
    seq.Scene("earth_gps", (67,), scene_earth_gps, "SPACE"),
    seq.Scene("field_top", (69,), scene_field_top, "TOWN"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
