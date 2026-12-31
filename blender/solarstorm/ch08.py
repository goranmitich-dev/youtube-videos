"""Solar Superstorm (video 16, photoreal remake), chapter 8 "The current in the ground": shots 70-91 (3127 frames).

Frames here are chapter-local (0 = video frame 10316; see seq.py). Thirteen scenes, one .blend each:
  town_line      TOWN, the town's power line under the aurora                                  shot 70
  earth_shake    SPACE, the Earth's field lines trembling under the storm (showpiece)          shot 71
  ground_cut     TOWN, the ground cut open: ONE camera, along the rock, then up to the wire    shots 72, 73 (showpiece)
  tab_telegraph  TABLE, the 1859 telegraph: sparks at the key, the burning tape; batteries off shots 74, 76 (showpiece)
  tab_boston     TABLE, the relief map Boston - Portland                                       shot 75
  tab_tag        TABLE, the sales tag that lets go of the wire                                 shot 77
  tab_grid       TABLE, the model grid; the sine ribbon and the flat gold one                  shots 78, 79
  lab_xfmr       LAB, the cut-open transformer: gold current, red heat, burnt windings         shots 80, 81 (showpiece), 87
  tab_quebec     TABLE, the relief map of Quebec: lines, clock and flags, lights out           shots 82, 83, 84 (showpiece)
  desk_failures  DESK, the two file cards; the order form and the flip calendar                shots 85, 86, 91
  tab_safrica    TABLE, the relief map of South Africa: transformer tokens fail                shot 88
  yard_pad       TOWN, the big transformer on its pad                                          shot 89 (showpiece)
  yard_haul      TOWN, the transformer on its heavy-haul trailer                               shot 90 (showpiece)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch08.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch08 --stills --scene tab_telegraph --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. Outdoors, in space and in the lab they are
mid-air labels, and so they are over the table models (dark ink where the wall behind them is bright), except the
sales tag's own; on the desk they are printed on cards. Built here, not in the sets: the scale bar under the wire (73), the clock beside the map (83, forecast.py's desk clock on the model table) and the card with the average wait (91).

The bright-room version of the telegraph sparks: set DIM_SPARKS = False at the top of scene_tab_telegraph.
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
from seq import pose  # noqa: E402

CH = seq.chapter(8)
S = CH.shot
W = CH.W
rad = math.radians

GOLD = (0.95, 0.72, 0.25)
WARM = (0.93, 0.88, 0.74)
INK = (0.008, 0.012, 0.025)


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def color(name, c):
    return bpy.data.materials.get(name) or e2f.mat_plain(name, c, rough=0.6)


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


def say(cam, shot, lines, show, hide=None, x=0.0, y=0.36, size=0.066, small=1.0, gap=1.13, near=0.0, edge=0.05, align="CENTER", name=None, a=None, ink=False, gone=None, bar=False):
    """Mid-air words that ride with the camera (always sharp). A first line REAL is gold. They shrink away by `hide`
    (default: hidden on the cut that ends the shot). ink: dark letters with a pale rim, for a bright room.
    gone: the words shrink away by this frame instead (for a camera that goes on without them).
    bar: a smoky see-through bar behind each line, for a busy background."""
    lines = lines.split(" · ") if isinstance(lines, str) else lines
    size = max(size, 0.090)                                  # capitals are 0.52 of the size: 50 px or more at 1080p
    shows = show if isinstance(show, (list, tuple)) else [show] * len(lines)
    a = shot.a if a is None else a
    end = hide or shot.b
    out, yy, prev = [], y, None
    for i, (body, f) in enumerate(zip(lines, shows)):
        s = size * (1.0 if i == 0 else small)
        if prev:
            yy -= gap * (prev + s) / 2
        prev = s
        out += seq.labels(cam, a, [body], f, hide=gone or (end if end < CH.frames else None), cut=not (gone or hide), x=x, y=yy, size=s, near=near, follow=True,
                          align=align, edge=edge, mat=color("say_gold", GOLD) if body == "REAL" else color("say_ink", INK) if ink else None, name=f"{name or 'say'}_{shot.n}_{i}")
    if bar:
        bpy.context.view_layer.update()
        for o in out:
            (x0, y0), (x1, y1) = [(f(c[0] for c in o.bound_box), f(c[1] for c in o.bound_box)) for f in (min, max)]
            h = o.data.size
            q = e2f.box(o.name + "_bar", (x1 - x0 + 0.7 * h, 0.98 * h, h * 0.002), ((x0 + x1) / 2, 0.36 * h, -h * 0.05), None, seq.flat_mat("say_bar", (0.006, 0.008, 0.012), 1.0, alpha=0.62), bevel=0)
            q.parent = o
            seq.camera_only(q)
            q.hide_render = q.hide_viewport = False
            e2f.visible(q, None, end if end < CH.frames else None)
    ride_focus(cam, out, shot.a, shot.last, a)
    return out


def desk_pose(target, width, elev=60.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


# ============================================================================= town_line: shot 70


def scene_town_line(scene):
    import town
    s = S(70)
    town.build_town("LINE", level=1.0, light=6.0)
    p = town.view_pose("LINE", "pole")
    cam = seq.shot_cam(scene, s, p, seq.nudge(p, push=0.10, orbit=-4), clip=town.CLIP)
    say(cam, s, words(s.text, "THE PART THAT", "MATTERS MOST"), [3, W("matters") - 4], x=0.47, y=0.19, size=0.085, near=0.45)


# ============================================================================= earth_shake: shot 71


def scene_earth_shake(scene):
    import magneto
    s = S(71)
    M = magneto.build_magneto("FIELD")
    f = W("shakes")
    magneto.shake(M, [(s.a - 1, 0.15), (f - 22, 0.25), (f, 0.75), (s.last, 0.65)])
    magneto.cloud_keys(M, x=[(s.a, 38.0), (s.last, 33.0)], wrap=[(s.a, 0.7), (s.last, 1.0)], level=[(s.a, 0.8), (s.last, 0.8)])
    M["arrow"].hide_render = True                             # the field has long turned: only the storm itself here
    for o in M["arrow"].children_recursive:
        o.hide_render = True
    p0 = seq.nudge(magneto.view_pose("FIELD", "side"), pan=(0, 0, 4.0))
    cam = seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.24, orbit=9, rise=-2.0), clip=magneto.CLIP)
    say(cam, s, words(s.text, "A SHAKING FIELD DRIVES CURRENT", "THROUGH THE GROUND"), [f - 8, W("through", s.a) - 4], y=0.40, size=0.066, near=0.35)


# ============================================================================= ground_cut: shots 72, 73 (one move)


def scale_bar(col, x0, x1, y, z, f0, f1):
    """A plain measuring bar with end stops that draws itself from the left under the wire."""
    m = seq.flat_mat("bar_face", WARM, 1.6)
    root = e2f.empty("wirebar", (x0, y, z), col)
    n = 10
    parts = [((x1 - x0, 0.10, 0.20), ((x1 - x0) / 2, 0, 0))]
    parts += [((0.20, 0.10, 1.5 if k in (0, n) else 0.75), ((x1 - x0) * k / n, 0, 0)) for k in range(n + 1)]
    for i, (size, loc) in enumerate(parts):
        o = e2f.box(f"wirebar_{i}", size, loc, col, m, bevel=0)
        o.parent = root
        seq.camera_only(o)
    e2f.visible(root, f0, None)
    seq.keys(root, "scale", [(f0, (0.001, 1, 1)), (f1, (1, 1, 1))])


def scene_ground_cut(scene):
    import land
    a, b = S(72), S(73)
    beat = b.beats[0]
    G = land.build_land("GROUND")
    land.run_current(G, a.a - 5, b.last + 5, speed=6.0)
    built = W("built", b.a)
    land.ground_keys(G, "reach", [(a.a - 1, 0.10), (a.a + 58, 0.50), (built + 8, 1.0)], linear=True)
    land.ground_keys(G, "wire", [(a.a - 1, 0.0), (built - 6, 0.0), (beat.f + 26, 1.0)], linear=True)
    land.ground_keys(G, "current", [(a.a - 1, 1.0), (built, 1.0), (built + 10, 1.35), (b.last, 1.15)])
    scale_bar(G["col"], -25.0, 25.0, 0.4, 3.3, beat.f, beat.f + 34)
    cam = seq.Cam(scene, "cam_72", lens=50, fstop=0.12, clip=land.CLIP).cut(a.a)
    cam.path([
        (a.a, pose((-17.0, 0.0, -5.6), 108, 25.0, 1.5, lens=50, fstop=0.12)),
        (a.last - 8, pose((-5.0, 0.0, -4.6), 98, 29.0, 2.2, lens=50, fstop=0.12)),
        (beat.f - 6, pose((1.5, 0.5, -2.4), 80, 89.0, 9.5, lens=50, fstop=0.08)),
        (b.last, pose((3.4, 0.5, -2.2), 71, 84.0, 11.0, lens=50, fstop=0.08)),
    ])
    L = say(cam, a, words(a.text, "LOOKING FOR", "AN EASY PATH"), [W("looking") - 4, W("easy") - 6], y=0.38, size=0.070, near=0.06)
    say(cam, b, [b.text], built - 4, hide=beat.f, y=0.37, size=0.085, a=built, near=0.06)
    h1, h2 = beat.text.split(" · ")
    say(cam, b, [h1, h2], [beat.f + 2, W("connected") - 4], y=0.405, size=0.066, a=b.last, name="wire", near=0.06)
    return L


# ============================================================================= tab_telegraph: shots 74, 76


def scene_tab_telegraph(scene):
    DIM_SPARKS = True             # True: the room dims to 0.30 while the key arcs; False: the sparks in the bright room
    import period
    import table
    t = table.build_table(**period.ROOM_WIRE)
    T = period.telegraph(t["col"])
    s, r = S(74), S(76)
    zap, fire = s.beats
    low, flame_room, reply_room = (0.30, 0.50, 0.55) if DIM_SPARKS else (1.0, 1.0, 1.0)

    # 74: the key taps and the tape runs; the sparks; the tape catches fire
    period.tick(T, s.a, zap.f - 14, key=True)
    period.tape(T, s.a, fire.f - 22)
    period.key_sparks(T, zap.f, fire.f + 6, level=1.0, sites=("key", "post_key"))      # those behind glare into the words
    b0, b1, char = fire.f - 20, W("fire", s.a) + 2, 0.80      # period.burn(), but the tape chars without burning through
    for nm, pts in (("scorch", ((b0, 0.0), (b1, char))), ("smoke", ((b0 + 1, 0.0), (b1 - 10, 1.0))), ("flame", ((b0 + 4, 0.0), (b1 - 14, 0.7), (b1, 1.0)))):
        for f, v in pts:
            period.set_val(T, nm, v, f)
    period.run_flame(T, b0, s.b + 30)
    for f, k in ((s.a, 1.0), (zap.f - 22, 1.0), (zap.f - 3, low), (fire.f - 4, low), (fire.f + 16, flame_room), (s.last, flame_room)):
        period.dim_room(t, k, f)
    key_at = (-0.112, -0.122, 0.046)
    cam = seq.Cam(scene, "cam_74", lens=45, fstop=4.5).cut(s.a)
    cam.path([
        (s.a, pose((-0.01, 0.0, 0.095), 100, 1.06, 0.36, lens=45, fstop=4.5)),
        (W("telegraph") + 4, pose((-0.03, -0.02, 0.090), 97, 0.92, 0.29, lens=47, fstop=4.5)),
        (zap.f - 5, pose(key_at, 107, 0.31, 0.090, lens=60, fstop=6.3)),
        (fire.f - 4, pose(key_at, 101, 0.255, 0.070, lens=60, fstop=6.3)),
        (W("fire", s.a) - 1, pose((0.098, 0.02, 0.078), 97, 0.38, 0.095, lens=57, fstop=5.6)),
        (s.last, pose((0.100, 0.02, 0.080), 95, 0.355, 0.090, lens=57, fstop=5.6)),
    ])
    say(cam, s, s.text, [s.a + 2, s.a + 4, W("telegraph") - 6], gone=zap.f - 32, y=0.41, size=0.070, ink=True)
    say(cam, s, [zap.text], zap.f + 3, hide=fire.f - 2, y=0.40, size=0.078, a=zap.f + 20, name="zap")
    say(cam, s, words(fire.text, "PAPER", "SET ALIGHT"), [fire.f + 2, fire.f + 6], x=-0.46, y=0.36, size=0.078, a=s.last, name="fire")

    # 76: the batteries are off; the sounder still beats; the tape brings the reply
    for nm, v in (("scorch", char), ("smoke", 1.0), ("flame", 1.0)):
        period.set_val(T, nm, v, r.a - 2)
        period.set_val(T, nm, 0.0, r.a - 1)
    period.set_unplug(T, 0.0, r.a - 2)
    period.set_unplug(T, 1.0, r.a - 1)
    period.tick(T, r.a, r.last)
    period.tape(T, r.a - 1, r.last + 1, speed=0.045)
    period.key_sparks(T, r.a + 6, W("worked", r.a) + 8, level=0.55, sites=("post_snd",), seed=8)
    for f, k in ((r.a - 1, reply_room), (r.a + 26, reply_room), (r.a + 58, 1.0)):
        period.dim_room(t, k, f)
    cam = seq.Cam(scene, "cam_76", lens=55, fstop=5.6).cut(r.a)
    cam.path([
        (r.a, pose((-0.150, 0.010, 0.060), 106, 0.42, 0.155, lens=55, fstop=5.6)),
        (r.a + 34, pose((-0.125, 0.012, 0.060), 102, 0.41, 0.150, lens=55, fstop=5.6)),
        (r.last, pose((0.020, 0.015, 0.052), 97, 0.44, 0.170, lens=55, fstop=5.6)),
    ])
    say(cam, r, words(r.text, '"BETTER THAN WITH', 'OUR BATTERIES ON"'), [W("reported") - 4, W("better", r.a) - 6], y=0.39, size=0.074, a=r.last, ink=True, edge=0.07)


# ============================================================================= tab_boston: shot 75


def scene_tab_boston(scene):
    import maps
    s = S(75)
    beat = s.beats[0]
    d = maps.build_maps("BOSTON", dim=0.80)
    mp, col = d["map"], d["t"]["col"]
    mp.signal(strength=1.0, phase=0.0, frame=s.a)
    mp.signal(strength=1.0, phase=0.13 * s.frames / 30.0, frame=s.last)
    seq.set_linear(mp.wire["phase"].id_data)
    u = W("unplugged")
    for nm, f in (("boston", u - 6), ("portland", u + 6)):
        mp.unplug(nm, 0.0, f)
        mp.unplug(nm, 0.5, f + 9)
        mp.unplug(nm, 1.0, f + 18)
    c1 = Vector((-0.05, -0.115, 0.02))
    cam = seq.Cam(scene, "cam_75", lens=36, fstop=5.0).cut(s.a)
    cam.path([
        (s.a, pose((0.0, -0.07, 0.0), 92, 0.70, 0.66, lens=36, fstop=5.0)),
        (W("portland"), pose((0.03, -0.075, 0.01), 97, 0.56, 0.50, lens=36, fstop=5.0)),
        (u + 14, pose(tuple(c1), 104, 0.42, 0.29, lens=38, fstop=5.6)),
        (s.last, pose((-0.02, -0.075, 0.02), 112, 0.45, 0.27, lens=38, fstop=5.6)),
    ])
    # the words stand over the dark sea on the right
    sea = dict(x=0.46, near=0.08)
    say(cam, s, s.text, [s.a + 2, s.a + 8, W("boston") - 4, W("batteries") - 4], hide=beat.f - 1, y=0.24, size=0.066, a=u, **sea)
    say(cam, s, words(beat.text, "ABOUT 2 HOURS ON", "'AURORAL CURRENT'"), [beat.f, W("current", beat.f) - 6], y=0.20, size=0.066, a=s.last, name="aur", **sea)


# ============================================================================= tab_tag: shot 77


def scene_tab_tag(scene):
    import period
    import table
    s = S(77)
    t = table.build_table(**period.ROOM_TAG)
    G = period.tag_line(t["col"])
    assert period.TAG_TEXT.replace("\n", " ") == s.text
    f = W("been") - 4
    period.sway(G, s.a, f - 2, amount=2.4)
    period.drop(G, f)
    cam = seq.Cam(scene, "cam_77", lens=50, fstop=4.5).cut(s.a)
    cam.path([
        (s.a, pose((0.010, -0.04, 0.225), 104, 0.56, 0.06, lens=50, fstop=4.5)),
        (W("it", s.a) + 4, pose((0.010, -0.05, 0.236), 97, 0.47, 0.05, lens=50, fstop=4.5)),
        (f + 3, pose((0.010, -0.05, 0.225), 96, 0.47, 0.07, lens=50, fstop=4.5)),
        (f + 24, pose((0.010, -0.055, 0.010), 93, 0.28, 0.40, lens=50, fstop=4.5)),
        (s.last, pose((0.010, -0.055, 0.008), 91, 0.24, 0.385, lens=50, fstop=4.5)),
    ])


# ============================================================================= tab_grid: shots 78, 79


def scene_tab_grid(scene):
    import gridmodel as gm
    G = gm.build_gridmodel("GRID")
    s, r = S(78), S(79)
    beat = r.beats[0]
    gm.show(G, "ribbons", False, s.a)
    gm.show(G, "ribbons", True, r.a)
    gm.value(G, "ac", 0.0, r.a)
    gm.value(G, "ac", 0.0, r.a + 6)
    gm.value(G, "ac", 1.0, W("current", r.a) - 2)
    gm.value(G, "ac_phase", 0.0, r.a)
    gm.value(G, "ac_phase", 1.6 * r.frames / 30.0, r.last)
    gm.value(G, "dc", 0.0, r.a)
    gm.value(G, "dc", 0.0, beat.f - 4)
    gm.value(G, "dc", 1.0, W("current", beat.f) + 6)
    for idb in list(bpy.data.node_groups) + [m.node_tree for m in bpy.data.materials if m.node_tree]:
        for fc in seq.fcurves(idb):
            if "ac_phase" in fc.data_path:
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"

    cam = seq.Cam(scene, "cam_78", lens=40, fstop=4.0).cut(s.a)
    cam.path([
        (s.a, pose((-0.130, -0.245, 0.070), 24, 0.40, 0.060, lens=40, fstop=4.0)),
        (s.a + 24, pose((-0.080, -0.200, 0.066), 34, 0.48, 0.110, lens=40, fstop=4.0)),
        (s.last, pose((0.020, -0.030, 0.050), 62, 1.02, 0.46, lens=42, fstop=4.0)),
    ])
    say(cam, s, words(s.text, "TODAY THE WIRE", "IS THE POWER GRID"), [s.a + 4, W("power") - 8], y=0.385, size=0.074, a=s.last, ink=True, edge=0.07)

    p = pose((-0.020, -0.115, 0.092), 90, 0.60, 0.14, lens=50, fstop=4.5)
    cam = seq.shot_cam(scene, r, p, seq.nudge(p, push=0.10, orbit=-9))
    say(cam, r, words(r.text, "BUILT FOR", "ALTERNATING CURRENT"), [r.a + 6, W("alternating") - 6], hide=beat.f - 1, y=0.40, size=0.076, name="ac", ink=True, edge=0.07)
    say(cam, r, words(beat.text, "THE STORM'S CURRENT", "IS STEADY"), [beat.f + 1, W("steady") - 8], y=0.40, size=0.076, name="dc", a=r.last, ink=True, edge=0.07)


# ============================================================================= lab_xfmr: shots 80, 81, 87


def scene_lab_xfmr(scene):
    import xfmr_parts as xp
    import xlab
    L = xlab.build_xlab("HOT")
    T = L["xfmr"]
    a, h, m = S(80), S(81), S(87)
    e = h.a - 1                                      # the state changes on the cuts

    # 80: the gold current comes up the ground lead, along the bus and down the windings
    xp.key_fx(T, "dc", [(a.a, 0.04), (W("through", a.a), 0.24), (W("transformers", a.a) + 10, 0.55), (a.last - 6, 0.97), (e, 1.0), (h.a, 1.0), (W("overheat") + 26, 1.0), (h.a + 90, 0.0), (m.a, 0.0)])
    xp.run_fx(T, "dc_phase", a.a, h.last, 0.9)

    # 81: heat, the lopsided ribbon, the sagging gauge
    hot = W("overheat")
    xp.key_fx(T, "heat", [(a.a, 0.0), (h.a - 1, 0.0), (h.a, 0.06), (hot + 14, 0.45), (W("distort") + 24, 0.78), (W("voltage") + 20, 1.0), (h.last, 1.0), (h.b, 0.0)])
    xp.run_fx(T, "smoke_phase", h.a, h.last, 0.25)
    xp.key_fx(T, "ac", [(a.a, 0.0), (h.a - 1, 0.0), (h.a, 1.0), (h.last, 1.0), (h.b, 0.0)])
    xp.run_fx(T, "ac_phase", h.a, h.last, 0.8)
    d = W("distort")
    xp.key_fx(T, "distort", [(h.a, 0.0), (d - 6, 0.0), (d + 26, 1.0)])
    v = W("pulling")
    xp.gauge_key(L["gauge"], [(h.a, 0.74), (v - 6, 0.73), (v + 22, 0.60), (W("voltage") + 8, 0.46), (W("tire") + 8, 0.27)])
    L["gauge"]["root"].location = (-0.50, -3.0, 0.0)
    seq.only([L["gauge"]["root"]], h.a, h.b)

    # 87: burnt
    xp.key_fx(T, "burn", [(a.a, 0.0), (m.a - 1, 0.0), (m.a, 1.0)])
    xlab.key_dim(L, [(a.a, 0.85), (e, 0.85), (h.a, 0.80), (d, 0.45), (h.last, 0.42), (m.a, 0.90)])

    # cameras
    cam = seq.Cam(scene, "cam_80", lens=42, fstop=4.0).cut(a.a)
    cam.path([
        (a.a, pose((1.85, 0.0, 1.50), 30, 4.9, 0.55, lens=42, fstop=4.0)),
        (W("transformers", a.a), pose((1.25, -0.1, 1.62), 44, 5.4, 0.65, lens=42, fstop=4.0)),
        (a.last, pose((0.62, -0.2, 1.52), 62, 5.0, 0.70, lens=42, fstop=4.0)),
    ])
    say(cam, a, words(a.text, "IT ENTERS THROUGH", "THE BIG TRANSFORMERS"), [a.a + 8, W("big", a.a) - 4], y=0.40, size=0.066, a=a.last, near=0.35, bar=True)

    cam = seq.Cam(scene, "cam_81", lens=42, fstop=5.0).cut(h.a)
    cam.path([
        (h.a, pose((-0.45, 0.0, 1.85), 66, 9.0, 0.70, lens=42, fstop=5.0)),
        (h.last, pose((-0.30, -0.1, 1.84), 60, 7.0, 0.50, lens=42, fstop=5.0)),
    ])
    say(cam, h, h.text.split(" · "), [hot - 4, d - 4, W("voltage") - 6], x=0.83, y=0.415, size=0.066, align="RIGHT", a=h.last, near=0.35, bar=True)

    p = pose((0.12, -0.40, 1.70), 71, 3.1, 0.25, lens=42, fstop=4.0)
    cam = seq.Cam(scene, "cam_87", lens=42, fstop=4.0).cut(m.a)
    cam.path([
        (m.a, pose((0.35, -0.1, 1.60), 64, 5.6, 0.70, lens=42, fstop=4.0)),
        (W("cooked"), p),
        (m.last, seq.nudge(p, push=0.12, orbit=-3)),
    ])
    say(cam, m, words(m.text, "REAL", "1989", "NUCLEAR PLANT, NEW JERSEY"), [m.a + 4, m.a + 8, W("nuclear") - 6], y=0.41, size=0.066, a=m.last, near=0.35, bar=True)


# ============================================================================= tab_quebec: shots 82, 83, 84


def scene_tab_quebec(scene):
    import desk_props as dp
    import forecast as fc
    import maps
    d = maps.build_maps("QUEBEC", dim=0.62)
    mp, col = d["map"], d["t"]["col"]
    a, c, k = S(82), S(83), S(84)
    beat = c.beats[0]
    dp.reset_materials()
    dp.use_collection(col)
    ck = fc.desk_clock(2, 44).at(-0.505, 0.055, 0.0, 14)
    seq.only([ck.root], c.a, c.b)

    # the flags go up one after another
    n = 12
    f0, f1 = W("tripped") - 24, c.last - 14
    for i in range(n):
        f = round(f0 + (f1 - f0) * i / (n - 1))
        mp.trip(i, 0.0, f - 6)
        mp.trip(i, 1.12, f + 1)
        mp.trip(i, 1.0, f + 4)

    # the lights go out from north to south
    groups = [g for g in mp.groups if g != "others"]
    d0, d1 = k.a + 12, W("dark") + 4
    mp.sweep(d0, round((d1 - d0) / len(groups)), dur=9)

    cam = seq.Cam(scene, "cam_82", lens=36, fstop=4.5).cut(a.a)
    cam.drift(a.a, a.last, pose((0.0, 0.0, 0.02), 95, 0.80, 0.80, lens=36, fstop=4.5), pose((-0.03, 0.035, 0.02), 90, 0.66, 0.66))
    say(cam, a, a.text, [a.a + 2, a.a + 6, W("québec", a.a) - 5], x=0.82, y=0.395, size=0.078, align="RIGHT", near=0.10, a=a.last, bar=True)

    cam = seq.Cam(scene, "cam_83", lens=40, fstop=5.0).cut(c.a)
    cam.path([
        (c.a, pose((-0.415, 0.03, 0.095), 100, 0.60, 0.17, lens=40, fstop=5.0)),
        (W("happened"), pose((-0.390, 0.03, 0.090), 95, 0.54, 0.17, lens=40, fstop=5.0)),
        (beat.f + 16, pose((-0.185, 0.085, 0.030), 98, 0.36, 0.21, lens=40, fstop=5.6)),
        (c.last, pose((-0.160, 0.045, 0.028), 90, 0.38, 0.24, lens=40, fstop=5.6)),
    ])
    say(cam, c, [c.text], W("two", c.a) - 2, hide=beat.f - 2, x=0.38, y=0.30, size=0.105, name="time")
    say(cam, c, words(beat.text, "SAFETY SYSTEMS TRIP,", "ONE AFTER ANOTHER"), [beat.f + 2, W("one", beat.f) - 6], y=0.395, size=0.070, a=c.last, name="trip", bar=True, near=0.10)

    cam = seq.Cam(scene, "cam_84", lens=36, fstop=4.5).cut(k.a)
    cam.drift(k.a, k.last, pose((-0.04, 0.010, 0.0), 97, 0.66, 0.62, lens=36, fstop=4.5), pose((-0.055, -0.005, 0.0), 88, 0.56, 0.53))
    b2 = k.beats[0]
    say(cam, k, [k.text], W("minute", k.a) - 6, hide=b2.f - 1, y=0.39, size=0.078, name="sec", bar=True, near=0.10)
    l1, l2 = b2.text.split(" · ")
    say(cam, k, [l1, l2], [b2.f + 1, W("nine", b2.f) - 4], y=0.395, size=0.074, a=k.last, name="data", bar=True, near=0.10)


# ============================================================================= desk_failures: shots 85, 86, 91


def scene_desk_failures(scene):
    import desk
    import forecast as fc
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False)
    z = D["top"] + 0.0004
    s1, s2, o = S(85), S(86), S(91)
    clip = (0.03, 60.0)

    one = fc.failure_card(1).at(-0.20, -0.105, z, 2.5)
    fast = s1.beats[0]
    for tk, w in zip(one["ticks"], ("fast", "wide", "fixable")):
        fc.key_draw([tk], W(w, fast.f - 4), W(w, fast.f - 4) + 9)
    for c in one.root.children_recursive:                    # the three words, larger
        if c.type == "FONT" and c.data.body in fast.text and len(c.data.body) > 1:
            c.scale = tuple(v * 1.62 for v in c.scale)
    fc.key_hide(one["ticks"], s2.a + 20)                      # covered by then (the ink stands proud of the paper)
    two = fc.failure_card(2).at(-0.192, -0.108, z + 0.0036, -2.0)
    for c in list(one.root.children_recursive) + list(two.root.children_recursive):
        k = {"FAILUR": 1.55, "VOLTAG": 1.10}.get(c.data.body[:6]) if c.type == "FONT" else None
        if k:
            c.scale = tuple(v * k for v in c.scale)
    seq.slide(two.root, s2.a - 1, s2.a + 17, (0.42, -0.03, 0.0))
    at = (-0.198, -0.128, z)
    seq.shot_cam(scene, s1, desk_pose(at, 0.350, 62, 95), desk_pose(at, 0.315, 65, 89), clip=clip)
    seq.shot_cam(scene, s2, desk_pose(at, 0.340, 64, 92), desk_pose(at, 0.315, 65, 90), clip=clip)

    # 91: the order form, then the average wait and two years flipping by
    x = 0.42
    form = fc.order_form().at(x - 0.150, -0.105, z, 2)
    for c in form.root.children_recursive:
        k = {"ITEM: ": 1.90, "ORDER ": 1.34, "DELIVE": 1.06}.get(c.data.body[:6]) if c.type == "FONT" else None
        if k:
            c.scale = tuple(v * k for v in c.scale)
    fc.key_wipe(form["bands"], o.a + 3, o.a + 17)
    cal = fc.flip_calendar(["2026", "2027", "2028"], name="ordercal").at(x + 0.375, -0.118, D["top"], -8)
    for i, pg in enumerate(cal["pages"]):                     # the print of a page stood through the page before it
        pg.parent.location.y = -0.0045 - (3 - i) * 0.0012
    fc.key_flips(cal, W("more", o.a) - 6, W("years", o.a) + 6, dur=12)
    ls = words(o.text, "AVERAGE WAIT:", "OVER 2 YEARS", "(Wood Mackenzie,", "2024)")
    wait = fc.card([ls[0], ls[1], ls[2], ls[3]], w=0.305, size=0.042, name="waitcard").at(x + 0.108, -0.105, z + 0.0010, 1.5)
    for b in wait["bands"]:                                   # slide() would show the hidden highlighter
        bpy.data.objects.remove(b)
    seq.slide(wait.root, W("average") - 18, W("average") + 6, (0.45, -0.02, 0.0))
    cam = seq.Cam(scene, "cam_91", lens=55, fstop=8.0, clip=clip).cut(o.a)
    cam.path([
        (o.a, desk_pose((x - 0.145, -0.125, z), 0.330, 60, 94)),
        (W("average") - 12, desk_pose((x - 0.140, -0.125, z), 0.318, 60, 92)),
        (W("average") + 18, desk_pose((x + 0.215, -0.180, z + 0.02), 0.545, 48, 92)),
        (o.last, desk_pose((x + 0.215, -0.180, z + 0.02), 0.515, 49, 88)),
    ])


# ============================================================================= tab_safrica: shot 88


def scene_tab_safrica(scene):
    import maps
    s = S(88)
    d = maps.build_maps("SAFRICA", dim=0.75)
    mp, col = d["map"], d["t"]["col"]
    order = (0, 2, 1, 7, 3)
    f0, f1 = W("several"), W("followed") + 2
    for j, i in enumerate(order):
        f = round(f0 + (f1 - f0) * j / (len(order) - 1))
        mp.damage(i, 0.0, f - 4)
        mp.damage(i, 1.15, f + 5)
        mp.damage(i, 1.0, f + 9)
    cam = seq.Cam(scene, "cam_88", lens=36, fstop=5.0).cut(s.a)
    cam.path([
        (s.a, pose((-0.01, -0.02, 0.0), 95, 0.74, 0.70, lens=36, fstop=5.0)),
        (s.last, pose((0.035, 0.045, 0.02), 88, 0.52, 0.47, lens=36, fstop=5.0)),
    ])
    ls = s.text.split(" · ")
    say(cam, s, ls[:3] + words(ls[3], "OVER THE", "FOLLOWING WEEKS"), [s.a + 2, W("2003") - 4, W("south", s.a) - 6, W("over", s.a) - 4, W("weeks", s.a) - 8],
        x=-0.83, y=0.41, size=0.068, align="LEFT", near=0.12, a=s.last, bar=True)


# ============================================================================= yard_pad, yard_haul: shots 89, 90


def scene_yard_pad(scene):
    import yard as YD
    s = S(89)
    Y = YD.build_yard("PAD", scene)
    for i, f in enumerate(Y["big"]["fans"]):
        seq.spin(f, [(s.a - 2, 9.0 + i % 3), (s.b + 2, 9.0 + i % 3)], axis=1)
    cam = seq.Cam(scene, "cam_89", lens=22, clip=YD.CLIP).cut(s.a)
    cam.drift(s.a, s.last, pose((-7.0, 0.0, 4.9), 56, 17.5, -3.5, lens=22), pose((-7.2, 0.0, 4.4), 47, 16.6, 1.6, lens=22))
    say(cam, s, words(s.text, "NOT A PART", "YOU KEEP", "ON A SHELF"), [W("isn't") - 4, W("keep") - 4, W("on", s.a) - 2], x=-0.82, y=0.40, size=0.078, align="LEFT", a=s.last, near=0.35)


def scene_yard_haul(scene):
    import yard as YD
    s = S(90)
    Y = YD.build_yard("HAUL", scene)
    YD.haul(Y, s.a - 1, s.last + 1, -10.0, 3.0)
    p = YD.view_pose("HAUL", "wheels")
    p0 = seq.nudge(p, push=-0.30, orbit=6, pan=(-6.0, 0, 1.2))
    cam = seq.Cam(scene, "cam_90", lens=p["lens"], clip=YD.CLIP).cut(s.a)
    cam.drift(s.a, s.last, p0, seq.nudge(p0, push=0.06, orbit=-10, pan=(6.0, 0, 0.3)))
    say(cam, s, s.text.split(" · "), [W("custom") - 4, W("four", s.a) - 4], x=0.0, y=0.40, size=0.078, a=s.last, near=0.35)


# ============================================================================= the plan

SCENES = [
    seq.Scene("town_line", (70,), scene_town_line, "TOWN"),
    seq.Scene("earth_shake", (71,), scene_earth_shake, "SPACE"),
    seq.Scene("ground_cut", (72, 73), scene_ground_cut, "TOWN"),
    seq.Scene("tab_telegraph", (74, 76), scene_tab_telegraph, "TABLE"),
    seq.Scene("tab_boston", (75,), scene_tab_boston, "TABLE"),
    seq.Scene("tab_tag", (77,), scene_tab_tag, "TABLE"),
    seq.Scene("tab_grid", (78, 79), scene_tab_grid, "TABLE"),
    seq.Scene("lab_xfmr", (80, 81, 87), scene_lab_xfmr, "LAB"),
    seq.Scene("tab_quebec", (82, 83, 84), scene_tab_quebec, "TABLE"),
    seq.Scene("desk_failures", (85, 86, 91), scene_desk_failures, "DESK"),
    seq.Scene("tab_safrica", (88,), scene_tab_safrica, "TABLE"),
    seq.Scene("yard_pad", (89,), scene_yard_pad, "TOWN"),
    seq.Scene("yard_haul", (90,), scene_yard_haul, "TOWN"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
