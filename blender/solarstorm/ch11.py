"""Solar Superstorm (video 16, photoreal remake), chapter 11 "Four fixes": shots 114-123, video frames 16700-18478
(1779 frames).

Frames here are chapter-local (0 = video frame 16700; see seq.py). Eight scenes, one .blend each:
  desk_invite    DESK, the calendar invite; the binder and the study report; the two-bar card   shots 114, 117, 122
  space_weather  SPACE, the weather satellite's coronagraph, the Sun with a cloud leaving it     shot 115
  space_newlook  SPACE, the new lookout craft in the sunlight, the Earth a small disk far off    shot 116
  lab_block      LAB, the gold current climbs the ground lead and stops at the blocker box       shot 118 (showpiece)
  tab_usa        TABLE, the US map with one pin; the camera backs off over the empty rest        shot 119
  yard_spares    TOWN, three trucks bring the spare units in through the gate                    shot 120 (showpiece)
  yard_live      TOWN, the row at dusk: the units light one by one, the stopwatch stops          shot 121 (showpiece)
  tab_quebec     TABLE, boxes rise along the Quebec lines; the lights stay on under the aurora   shot 123

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch11.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch11 --stills --scene lab_block --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. DESK: on paper cards. TABLE: on the pin's
paper flag and on enamel plates by the maps (123's plate turns over at the beat). SPACE, LAB, TOWN: crisp labels.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(11)
S = CH.shot
W = CH.W
rad = math.radians
GOLD = (0.95, 0.72, 0.25)


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def gilded(texts):
    """The first line (REAL) in gold."""
    texts[0].data.materials[0] = seq.flat_mat("lab_gold", GOLD, 1.7)
    return texts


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


def desk_pose(target, width, elev=60.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters of the desk at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def paper(lines, **kw):
    """forecast.card without its marker bands (seq.only would show them)."""
    import forecast as fc
    p = fc.card(lines, **kw)
    for b in [o for g in p["bands"] for o in (g if isinstance(g, (list, tuple)) else [g])]:
        bpy.data.objects.remove(b)
    p["bands"] = []
    return p


def table_cam(scene, shot, pts, lens=36, fstop=5.6):
    cam = seq.Cam(scene, f"cam_{shot.n}", lens=lens, fstop=fstop, clip=(0.02, 60.0)).cut(shot.a)
    return cam.path(pts)


# ============================================================================= desk_invite: shots 114, 117, 122


def scene_desk_invite(scene):
    import desk
    import forecast as fc
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False)
    z = D["top"]
    # 114: the invite, then the line about it on a card laid under it
    s = S(114)
    inv = fc.invite().at(0.0, -0.071, z + 0.0004, -2.5)
    inv.root.scale = (1.15,) * 3
    for o in inv.root.children_recursive:                     # larger words on the same card: they have to read on a phone
        if o.type == "FONT":
            size, y = {"SOLAR STORM": (0.0330, 0.0185), "TOMORROW 4:00 a.m.": (0.0290, -0.0185)}.get(o.data.body, (0.0258, -0.0085))
            o.data.size, o.location.y = size, y
    seq.slide(inv.root, s.a - 26, s.a + 8, (0.03, 0.40, 0.0))
    line = paper(words(s.text, "A DISASTER WITH", "A CALENDAR INVITE"), w=0.34, h=0.098, size=0.0325, paper="label", name="inv_line")
    line.at(-0.004, -0.2165, z + 0.0016, 1.5)
    seq.slide(line.root, W("disasters") - 12, W("disasters") + 10, (-0.50, -0.02, 0.0))
    acc = inv["accept"]                                       # the green button is pressed on "invite"
    f = W("invite")
    z0 = acc.scale.z
    seq.keys(acc, "scale", [(f + 2, (1, 1, z0)), (f + 6, (0.93, 0.93, z0 * 0.4)), (f + 12, (1, 1, z0))])
    seq.only([inv.root, line.root], s.a, s.b)
    c = (0.0, -0.143, z)
    seq.shot_cam(scene, s, desk_pose(c, 0.60, 60, 95), desk_pose(c, 0.565, 64, 87), clip=(0.03, 60.0))
    b_words = ("STORM", "PROCEDURE")
    # 117: the binder; the report joins it on "study"; the requirement on a strip above both
    s = S(117)
    b = fc.binder(name="b117").at(-0.125, -0.138, z + 0.0004, 3.0)
    r = fc.report([], name="s117").at(0.115, -0.138, z + 0.0004, -3.0)
    for i, w in enumerate(("100-YEAR", "STORM", "vs", "OUR SYSTEM")):
        fc.T(r.root, w, 0.0430 if w != "vs" else 0.0360, 0.007, 0.0655 - 0.0430 * i, r["top"], max_w=0.172)
    # the binder's own label is too small to read from here: a larger one with the same words over it
    big = fc.slab("b117_biglabel", 0.216, 0.112, 0.0004, fc.mat("label"), b["lid"], 0.004, 0.055, 0.0037)
    for o in (bpy.data.objects.get("b117_label"), b["label"]):
        if o:
            bpy.data.objects.remove(o)
    for i, w in enumerate(b_words):
        fc.T(b["lid"], w, 0.0430, 0.004, 0.0665 - 0.0465 * i, 0.0041, max_w=0.206)
    for p in (b, r):
        p.root.scale = (0.80,) * 3
    seq.slide(r.root, W("study", s.a) - 14, W("study", s.a) + 10, (0.55, 0.02, 0.0))
    strip = paper(words(s.text, "REQUIRED: STORM PROCEDURES", "+ A ONCE-A-CENTURY STORM STUDY"), w=0.57, h=0.120, size=0.0412, paper="label", name="req")
    strip.at(0.0, 0.061, z + 0.0004, 0.5)
    seq.slide(strip.root, W("required", s.a) - 14, W("required", s.a) + 10, (-0.75, 0.02, 0.0))
    seq.only([b.root, r.root, strip.root], s.a, s.b)
    cam = seq.Cam(scene, "cam_117", lens=55, fstop=8.0, clip=(0.03, 60.0)).cut(s.a)
    cam.path([
        (s.a, desk_pose((-0.110, -0.165, z), 0.44, 56, 98)),
        (W("american", s.a), desk_pose((-0.095, -0.160, z), 0.45, 57, 95)),
        (W("required", s.a) + 4, desk_pose((0.0, -0.083, z), 0.615, 60, 91)),
        (s.last, desk_pose((0.0, -0.081, z), 0.600, 63, 87)),
    ])
    # 122: two bars grow
    s = S(122)
    c22 = fc.bar_card((5 / 730.0, 1.0), ("5 DAYS", "2 YEARS"), colors=("ink_red", "navy"), name="bars122").at(0.0, -0.120, z + 0.0004, -1.5)
    bpy.context.view_layer.update()
    for o in c22.root.children:                               # a wider sheet, for the larger words
        if o.type == "MESH" and o.dimensions.x > 0.20 and o.dimensions.y > 0.20:
            o.scale.x *= 1.22
    for o in c22["labels"]:
        o.scale = (1.60,) * 3
    fc.T(c22.root, s.text, 0.0275, 0.0, 0.083, fc.T_SHEET, max_w=0.256)
    fc.key_grow(c22["bars"][0], s.a + 2, s.a + 8)
    fc.key_grow(c22["bars"][1], s.a + 6, W("years", s.a) + 8)
    seq.only([c22.root], s.a, s.b)
    c = (0.0, -0.138, z)
    seq.shot_cam(scene, s, desk_pose(c, 0.435, 62, 94), desk_pose(c, 0.405, 65, 88), clip=(0.03, 60.0))


# ============================================================================= space_weather: shot 115


def scene_space_weather(scene):
    import craft
    import sun
    s = S(115)
    R = sun.build_sun("PROFILE", stars=0.6)
    for f in list(range(s.a, s.b, 5)) + [s.b]:
        t = (f - s.a) / (s.b - s.a)
        sun.cloud_grow(R, 0.35 + 1.30 * t, f)
    # The Sun (radius 10) is 125 units off; the satellite is a quarter-size model 4 units from the camera, so a small
    # orbit round it sweeps the Sun behind it.
    a = rad(68.6)
    out = Vector((math.cos(a), -math.sin(a), 0.03)).normalized()
    C = out * 125.0
    right = Vector((0, 0, 1)).cross(out).normalized()
    d = (right * 7.0 - Vector((0, 0, -6.0)) - C).normalized()
    T = C + d * 4.0
    cam = seq.Cam(scene, "cam_115", lens=40, clip=(0.05, sun.CLIP[1])).cut(s.a)
    p = seq.look(C, T, lens=40)
    cam.path([(s.a, nudge(p, orbit=-2.2, rise=-0.05)), (s.last, nudge(p, orbit=1.2, rise=0.05, push=0.10))])
    sat = craft.weather_sat()
    root = sat["root"]
    k = 0.175
    at, fh, m = cam.point(s.a + 75, x=0.43, y=-0.10, depth=4.0)
    head = (d - right * 1.15 + Vector((0, 0, 0.05))).normalized()        # toward the Sun as the picture reads: left and away
    root.scale = (k,) * 3
    root.location = at
    yaw = math.atan2(head.y, head.x)
    seq.keys(root, "rotation_euler", [(s.a, (0.05, 0.02, yaw - 0.03)), (s.last, (0.05, 0.02, yaw + 0.03))], linear=True)
    light = (head * 0.8 - d * 0.65 + Vector((0, 0, 0.45))).normalized()
    craft.light_rig(e2f.collection("craft_light"), at, 4.5 * k, light, power=5.0, fill=0.7, fill_dir=tuple(-d + Vector((0, 0, -0.6))))
    seq.labels(cam, s.a + 75, s.text, [W("one", s.a), W("watch", s.a), W("new", s.a)], x=-0.44, y=0.41, size=0.090, small=1.0, gap=1.2, depth=3.0, follow=True, edge=0.05, name="watch")


# ============================================================================= space_newlook: shot 116


def far_earth(at, radius, sun_dir, turn):
    """The Earth as a small lit disk far behind the craft (NASA's day map, lit from sun_dir), with a thin blue rim."""
    path = os.path.join(HERE, "data", "earth_day.jpg")
    img = bpy.data.images.load(path, check_existing=True)
    img.pack()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=radius, location=at, rotation=(0.0, 0.0, turn))
    o = bpy.context.object
    o.name = "far_earth"
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("far_earth")
    m.use_nodes = True
    nd = e2f.Nodes(m.node_tree)
    nd.n.clear()
    out, em = nd.new("ShaderNodeOutputMaterial"), nd.new("ShaderNodeEmission")
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    tx = nd.new("ShaderNodeTexImage")
    tx.image = img
    nd.l.new(nd.new("ShaderNodeTexCoord").outputs["UV"], tx.inputs["Vector"])
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.35})
    nd.set(em, "Color", nd.mix(nd.math("MULTIPLY", nd.math("POWER", lw.outputs["Facing"], 2.5), 0.9), tx.outputs["Color"], e2f.rgba(0.16, 0.36, 0.85)))
    dot = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nd.l.new(nd.new("ShaderNodeNewGeometry").outputs["Normal"], dot.inputs[0])
    dot.inputs[1].default_value = Vector(sun_dir).normalized()
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("ADD", dot.outputs["Value"], 0.05, clamp=True), 2.6))
    o.data.materials.clear()
    o.data.materials.append(m)
    return seq.camera_only(o)


def scene_space_newlook(scene):
    import craft
    import spacekit
    s, beat = S(116), S(116).beats[0]
    spacekit.space_world(scene, stars=0.8)
    scene.cycles.transparent_max_bounces = 24
    col = e2f.collection("newlook")
    N = craft.new_lookout(col)
    sun_dir = (1.0, -0.45, 0.35)
    craft.light_rig(col, (0, 0, 0), 2.6, sun_dir, fill=0.6, fill_dir=(-1, -0.4, -0.3), fill_color=(0.5, 0.68, 1.0))
    seq.keys(N["root"], "rotation_euler", [(s.a, (0.03, 0.0, -0.05)), (s.last, (-0.02, 0.02, 0.05))], linear=True)
    cam = seq.Cam(scene, "cam_116", lens=38, clip=(0.1, 4000.0)).cut(s.a)
    cam.path([
        (s.a, pose((0.0, 1.5, -0.85), 66, 9.0, 2.2, lens=38)),
        (s.last, pose((0.3, 2.0, -0.85), 25, 10.4, 1.2, lens=38)),
    ])
    at, fh, _ = cam.point(s.last, x=0.40, y=-0.06, depth=1500.0)
    far_earth(at, 0.045 * fh, sun_dir, rad(20))
    L = dict(x=0.46, follow=True, edge=0.05, depth=4.0)
    seq.labels(cam, s.last, words(s.text, "A NEW SPACECRAFT,", "A MILLION MILES OUT"), [W("new", s.a), W("million", s.a) - 5], hide=beat.f - 2, y=0.37, size=0.090, small=1.0, name="newcraft", **L)
    gilded(seq.labels(cam, s.last, beat.text, [beat.f + 4, W("service", s.a) - 6], y=0.37, size=0.090, small=1.0, name="service", **L))


# ============================================================================= lab_block: shot 118


def scene_lab_block(scene):
    import xfmr_parts as xp
    import xlab
    s = S(118)
    L = xlab.build_xlab("BLOCK")
    T = L["xfmr"]
    f_dev, f_stop, f_cold = W("device", s.a), W("stops", s.a), W("cold", s.a)
    xp.run_fx(T, "ac_phase", s.a, s.last, 0.8)
    xp.run_fx(T, "dc_phase", s.a, s.last, 0.9)
    xp.key_fx(T, "dc", [(s.a, 0.0), (W("ground", s.a) - 6, 0.0), (f_stop, 0.115), (f_stop + 8, 0.16)], linear=True)   # .10 is under the box
    cam = seq.Cam(scene, "cam_118", lens=42, fstop=5.6, clip=(0.05, 200.0)).cut(s.a)
    cam.path([
        (s.a, pose((0.10, 0.0, 1.45), 60, 9.6, 0.75, lens=42, fstop=5.6)),
        (f_dev, pose((0.70, 0.05, 1.35), 48, 7.6, 0.65, lens=42, fstop=5.6)),
        (f_stop - 14, pose((1.62, 0.10, 0.60), 34, 4.6, 0.62, lens=42, fstop=4.0)),
        (f_stop + 8, pose((1.62, 0.10, 0.60), 32, 4.4, 0.60, lens=42, fstop=4.0)),
        (s.last, pose((1.10, 0.0, 1.42), 46, 8.6, 0.65, lens=42, fstop=5.6)),
    ])
    t = seq.labels(cam, s.last, words(s.text, "A BLOCKER ON THE", "GROUND CONNECTION"), f_dev, x=0.47, y=0.40, size=0.090, small=1.0, near=0.60,
                   name="blocker", follow=True, edge=0.05)
    ride_focus(cam, t, s.a, s.last, s.last)


# ============================================================================= the maps: shots 119, 123


def enamel(col, name, at, w, h, lines, size, gap=1.42, back=None):
    """An enamel plate with a brass edge on a brass stem and foot, facing -Y. lines (and `back`, printed on the other
    side): [(text, size factor, gold?)]. The plate hangs on the empty "turn" (its middle): turn it 180 degrees about Z
    to show the back. Returns {"root", "turn"}."""
    import table_models as tm
    import track
    r = tm.root_at(name, at, 0.0, col, None)
    stem = 0.030
    track.bx(name + "_foot", (min(0.16, w * 0.5), 0.055, 0.008), (0, 0, 0.004), col, track.brass(), r, 0.0012)
    track.bx(name + "_stem", (0.010, 0.006, stem + 0.012), (0, 0, 0.008 + stem / 2), col, track.brass(), r, 0.0008)
    turn = e2f.empty(name + "_turn", (0, 0, 0.008 + stem + h / 2), col)
    turn.parent = r
    track.bx(name + "_edge", (w, 0.0060, h), (0, 0, 0), col, track.brass(), turn, 0.0012)
    track.bx(name + "_face", (w - 0.010, 0.0072, h - 0.010), (0, 0, 0), col, track.midnight(), turn, 0.0003)
    gold = e2f.mat_plain("plate_gold", GOLD, rough=0.6, emission=0.25)
    white = e2f.mat_plain("plate_white", (0.88, 0.84, 0.72), rough=0.6, emission=0.25)
    for side, rows in enumerate((lines, back or [])):
        tot = sum(k for _, k, _ in rows) * size * gap
        z = tot / 2
        for i, (body, k, g) in enumerate(rows):
            z -= k * size * gap / 2
            y = -0.0040 if side == 0 else 0.0040
            tm.label(f"{name}_t{side}{i}", body, size * k, (0, y, z), col, gold if g else white, turn, yaw=180.0 * side)
            z -= k * size * gap / 2
    return {"root": r, "turn": turn}


def scene_tab_usa(scene):
    import maps
    import track
    import table_models as tm
    s, beat = S(119), S(119).beats[0]
    d = maps.usa(dim=0.70)
    mp, col = d["map"], d["t"]["col"]
    # the one pin, with a larger flag that carries the shot's three lines
    size, h = 0.0300, 0.190
    pin = mp.pin(*maps.PIN_AT["WISCONSIN"], "", h=h, size=size, name="only")
    for o in list(pin.children_recursive):
        if o.name.startswith(("pin_only_paper", "pin_only_text")):
            bpy.data.objects.remove(o)
    w, fh = 0.176, 0.118
    flag = e2f.empty("flag", (0, 0, h), col)                  # it grows from the top of the needle as the camera backs off
    flag.parent = pin
    e2f.box("flag_paper", (w, 0.0009, fh), (w / 2 + 0.0006, 0, -fh / 2), col, track.midnight(), bevel=0).parent = flag
    gold = e2f.mat_plain("plate_gold", GOLD, rough=0.6, emission=0.25)
    white = e2f.mat_plain("plate_white", (0.88, 0.84, 0.72), rough=0.6, emission=0.25)
    rows = s.text.split(" · ")
    for i, (body, zz, k) in enumerate(zip(rows, (0.0370, 0.0010, -0.0355), (1.0, 1.12, 1.17))):
        tm.label(f"flag_{i}", body, size * k, (w / 2 + 0.002, -0.0007, -fh / 2 + zz), col, gold if i == 0 else white, flag, extrude=0.0001)
    f = W("wisconsin", s.a)
    seq.keys(flag, "scale", [(beat.f - 22, (1.0,) * 3), (beat.f + 26, (1.60,) * 3)])
    at = Vector(pin.location)
    e2f.visible(pin, s.a + 4, None)
    seq.keys(pin, "location", [(s.a + 4, tuple(at + Vector((0, 0, 0.30)))), (f + 3, tuple(at))])
    pl = enamel(col, "only_plate", (-0.225, 0.265, 0), 0.45, 0.176, [(t, 1.0, False) for t in words(beat.text, "FOR YEARS,", "THE ONLY ONE")], 0.0610, gap=1.2)
    seq.slide(pl["root"], beat.f - 6, beat.f + 16, (-0.95, 0.05, 0.0))
    p = mp.place(*maps.PIN_AT["WISCONSIN"])
    table_cam(scene, s, [
        (s.a, pose((p[0] + 0.05, p[1] - 0.01, 0.090), 101, 0.44, 0.215)),
        (beat.f - 22, pose((p[0] + 0.05, p[1] - 0.01, 0.090), 96, 0.41, 0.200)),
        (beat.f + 26, pose((0.0, 0.03, 0.078), 91, 0.68, 0.42)),
        (s.last, pose((0.0, 0.03, 0.078), 88, 0.70, 0.44)),
    ])


def scene_tab_quebec(scene):
    import maps
    s, beat = S(123), S(123).beats[0]
    d = maps.quebec(dim=0.70, flags=False, boxes=True, aurora=True)
    mp, col = d["map"], d["t"]["col"]
    a, b = W("after", s.a), W("protection", s.a)
    order = [0, 2, 4, 6, 1, 3, 5, 7]
    for k, i in enumerate(order):
        mp.boxes[i]["size"] = 1.7
        f = round(a + 12 + (b - a - 6) * k / 7)
        mp.box_up(i, 0.0, s.a)
        mp.box_up(i, 0.0, f)
        mp.box_up(i, 1.0, f + 9)
    for f, v in ((s.a, 0.0), (beat.f - 4, 0.0), (W("2024", s.a) + 14, 1.0), (s.last, 0.85)):
        mp.set_value("aurora", v, f)
    maps.dim_room(d["t"], 0.70, beat.f - 6)
    maps.dim_room(d["t"], 0.55, W("2024", s.a) + 14)
    r0, r1 = s.text.split(" · "), beat.text.split(" · ")
    pl = enamel(col, "fix_plate", (0.228, 0.010, 0.012), 0.375, 0.210,
                [(r0[0], 1.0, True), (r0[1], 1.0, False)] + [(t, 1.0, False) for t in words(r0[2], "QUÉBEC REBUILT", "ITS PROTECTION")], 0.0455, gap=1.07,
                back=[(r1[0], 1.05, True), (r1[1], 1.12, False), (r1[2], 1.12, False)])
    seq.slide(pl["root"], a - 18, a + 6, (0.70, 0.0, 0.0))
    seq.keys(pl["turn"], "rotation_euler", [(beat.f - 6, (0, 0, 0)), (beat.f + 14, (0, 0, math.pi))])
    table_cam(scene, s, [
        (s.a, pose((-0.09, 0.02, 0.040), 112, 0.52, 0.32)),
        (a, pose((0.030, 0.0, 0.050), 102, 0.60, 0.37)),
        (W("2024", s.a), pose((0.050, 0.0, 0.050), 92, 0.645, 0.405)),
        (s.last, pose((0.050, 0.0, 0.050), 87, 0.66, 0.415)),
    ])


# ============================================================================= the yard: shots 120, 121


def scene_yard_spares(scene):
    import yard as YD
    s = S(120)
    Y = YD.build_yard("SPARES", scene)
    YD.convoy(Y, s.a, s.last, s0=-19.0, s1=11.0)
    cam = seq.Cam(scene, "cam_120", lens=30, clip=YD.CLIP).cut(s.a)
    cam.path([
        (s.a, pose((-3.0, -35.0, 3.4), 34, 27.0, -1.2, lens=30)),
        (s.a + 100, pose((1.0, -32.0, 4.6), 44, 30.0, 0.6, lens=30)),
        (s.last, pose((3.0, -30.0, 5.6), 56, 33.0, 3.2, lens=30)),
    ])
    gilded(seq.labels(cam, s.a + 100, words(s.text, "REAL", "2012", "EMERGENCY TRANSFORMERS", "BY ROAD"),
                      [W("in", s.a), W("2012", s.a), W("emergency", s.a) - 4, W("by", s.a)], x=0.0, y=0.43, size=0.090, small=1.0, gap=1.13, depth=12.0, follow=True, edge=0.05, name="spares"))


def scene_yard_live(scene):
    import forecast as fc
    import yard as YD
    s = S(121)
    Y = YD.build_yard("ENERGIZED", scene)
    scene.view_settings.exposure -= 0.45                      # later in the evening, so that the lamps read
    on = [W("days", s.a), W("hours", s.a), W("minutes", s.a)]
    for i, f in enumerate(on):
        for fr, v in ((s.a, 0.0), (f, 0.0), (f + 5, 1.0)):
            YD.set_on(Y, v, i, fr)
    cam = seq.Cam(scene, "cam_121", lens=26, clip=YD.CLIP).cut(s.a)
    p = pose((30.0, -0.5, 4.2), 118, 19.5, -0.6, lens=26)
    cam.drift(s.a, s.last, p, nudge(p, push=0.07, orbit=-7, rise=0.3))
    seq.labels(cam, s.a, s.text, [W("five", s.a) + 1, W("ten", s.a), W("ten", s.a, 2)], x=0.22, y=0.38, size=0.090, small=1.0, depth=8.0, follow=True, edge=0.05, name="record")
    for m in bpy.data.materials:                              # the words keep their brightness in the darker exposure
        if m.name.startswith("lab_face"):
            next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs["Strength"].default_value *= 1.4
    # the stopwatch beside the words: it runs, then stops on "minutes"
    sw = fc.stopwatch(None, name="sw121")
    k = 8.0 * seq.SENSOR_H / 26.0
    seq.attach(sw.root, cam, s.a, x=-0.33, y=0.262, depth=8.0)
    sw.root.scale = (0.120 * k / 0.078,) * 3
    fc.key_stopwatch(sw, s.a, on[2], 565.0, 600.0)
    for o in sw.root.children_recursive:
        o.visible_shadow = False


SCENES = [
    seq.Scene("desk_invite", (114, 117, 122), scene_desk_invite, "DESK"),
    seq.Scene("space_weather", (115,), scene_space_weather, "SPACE"),
    seq.Scene("space_newlook", (116,), scene_space_newlook, "SPACE"),
    seq.Scene("lab_block", (118,), scene_lab_block, "LAB"),
    seq.Scene("tab_usa", (119,), scene_tab_usa, "TABLE"),
    seq.Scene("yard_spares", (120,), scene_yard_spares, "TOWN"),
    seq.Scene("yard_live", (121,), scene_yard_live, "TOWN"),
    seq.Scene("tab_quebec", (123,), scene_tab_quebec, "TABLE"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
