"""Solar Superstorm (video 16, photoreal remake), chapter 3 "Hour zero: the flare": shots 24-33, video frames
3359-4866 (1508 frames).

Frames here are chapter-local (0 = video frame 3359; see seq.py). Nine scenes, one .blend each:
  earth_east         SPACE, the east coast in the morning; the flare's wash, the radio paths die    shots 24, 25
  tab_atlantic       TABLE, airliners over the North Atlantic change from radio to satellite         shot 26
  tab_track          TABLE, lane 2 at the Earth end: the protons arrive                             shot 27
  earth_route        SPACE, from above the pole: the polar route fades, a southern one is drawn      shot 28
  space_station      SPACE, a slow orbit round the station, the shelter module glows                 shot 29 (showpiece)
  space_corona       SPACE, the coronagraph's picture, the cloud a halo growing round the disk       shot 30 (showpiece)
  space_observatory  SPACE, pull back over the old observatory's shoulder, the Sun beyond it         shot 31 (showpiece)
  desk_mission       DESK, the mission card, the calendar flips on, the timesheet slides in          shot 32
  desk_bulletin      DESK, the forecast bulletin, its arrival field fills in                         shot 33

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch03.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch03 --stills --scene space_station --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. In space they are crisp mid-air labels that
ride with the camera; on the table and the desk they are printed on paper. REAL is gold, SCENARIO pale blue.
The space cameras use the lens shift (frame_at) to stand the subject beside the words without turning the camera.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(3)
S = CH.shot
W = CH.W
rad = math.radians
ASPECT = 16 / 9
CHIP = {"REAL": (0.95, 0.72, 0.25), "SCENARIO": (0.62, 0.80, 1.0)}          # in the air
STRIP = {"REAL": (0.90, 0.50, 0.06), "SCENARIO": (0.26, 0.53, 0.92)}         # as paint: the bright rooms wash the pale ones out


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def frame_at(cam, x=0.0, y=0.0):
    """Shift the lens so that the camera's target stands at (x, y) in the picture (fractions of the frame height)."""
    cam.rig.cam.data.shift_x, cam.rig.cam.data.shift_y = -x / ASPECT, -y / ASPECT
    cam.at = (x, y)
    return cam


def space_cam(scene, shot, p0, p1, clip, at=(0.0, 0.0)):
    cam = seq.shot_cam(scene, shot, p0, p1, lens=p0["lens"], clip=clip)
    return frame_at(cam, *at)


def say(cam, frame, lines, show, hide=None, x=0.0, y=0.36, size=0.091, pitch=1.28, name=None, near=0.45, edge=0.05, **kw):
    """Mid-air words that ride with the camera, one size for all lines; REAL and SCENARIO in their colors. x, y are
    places in the finished picture (the lens shift is taken out)."""
    sx, sy = getattr(cam, "at", (0.0, 0.0))
    shows = list(show) if isinstance(show, (list, tuple)) else [show] * len(lines)
    out = []
    for i, (body, f) in enumerate(zip(lines, shows)):
        m = e2f.mat_plain("tag_" + body, CHIP[body], rough=0.6) if body in CHIP else None
        out += seq.labels(cam, frame, [body], f, hide, x=x - sx, y=y - sy - i * pitch * size, size=size, mat=m, near=near, follow=True,
                          edge=edge, name=f"{name or 'say'}_{frame}_{i}", **kw)
    return out


def placard(col, lines, loc, size, name, lift=0.0, tilt=8.0, yaw=0.0, check=False):
    """A white paper sign on two thin brass posts, dark letters, one line under the other; a REAL or SCENARIO line is
    printed on a strip of its color. check=True leaves room for a check mark at the left. Returns (root, card empty)."""
    import table_models as tm
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, None)
    texts = []
    for body in lines:
        t = tm.label(f"{name}_t{len(texts)}", body, size, (0, 0, 0), col, m["ink"], None, extrude=0.0001)
        texts.append(t)
    bpy.context.view_layer.update()
    wide = max(t.dimensions.x for t in texts)
    extra = size * 1.3 if check else 0.0
    w, pitch = wide + size * 1.2 + extra, size * 1.36
    h = pitch * len(lines) + size * 0.55
    card = tm.root_at(name + "_lean", (0, 0, lift), 0.0, col, r)
    card.rotation_euler = (-rad(tilt), 0, 0)
    tm.P(e2f.box(name + "_card", (w, 0.0012, h), (0, 0, h / 2), col, m["white_paper"], bevel=0), card)
    for i, (t, body) in enumerate(zip(texts, lines)):
        z = h - size * 0.275 - pitch * (i + 0.5)
        t.location = (extra / 2, -0.0010, z)
        t.parent = card
        if body in CHIP:
            chip = e2f.mat_plain("chip_" + body, STRIP[body], rough=0.6)
            tm.P(e2f.box(f"{name}_chip{i}", (w - size * 0.5, 0.0004, pitch * 0.94), (0, -0.0007, z), col, chip, bevel=0), card)
    if lift:
        for s in (-1, 1):
            x = s * (w / 2 - 0.03)
            tm.cyl(f"{name}_foot{s}", 0.013, 0.0, 0.004, col, m["brass"], loc=(x, 0.006, 0), parent=r, seg=32, r1=0.010)
            tm.rod(f"{name}_post{s}", (x, 0.006, 0.003), (x, 0.006, lift + 0.015), 0.0016, col, m["brass"], r, 10)
    return r, card, (w, h)


def check_mark(col, parent, x, z, s, a, b):
    """A blue check mark on a placard's face that draws itself in frames a..b."""
    cu = bpy.data.curves.new("check", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = s * 0.075, 2, True
    pts = [(x - 0.42 * s, z + 0.05 * s), (x - 0.12 * s, z - 0.36 * s), (x + 0.55 * s, z + 0.50 * s)]
    sp = cu.splines.new("POLY")
    sp.points.add(2)
    for p, (px, pz) in zip(sp.points, pts):
        p.co = (px, -0.0022, pz, 1.0)
    cu.materials.append(e2f.mat_plain("check_blue", (0.02, 0.09, 0.42), rough=0.5))
    o = e2f.link(bpy.data.objects.new("check", cu), col)
    o.parent = parent
    e2f.visible(o, a, None)
    seq.keys(cu, "bevel_factor_end", [(a, 0.02), (b, 1.0)], linear=True)
    return o


def desk_card(lines, name, size, w=None, paper="card"):
    """A paper card for the desk with centered lines of one size; REAL or SCENARIO is printed on a strip of its color."""
    import forecast as fc
    w = w or max(fc.measure(t, size) for t in lines) + size * 1.6
    pitch = size * 1.42
    h = pitch * len(lines) + size * 0.7
    p = fc.sheet(name, w, h, paper, fc.T_CARD)
    p["lines"] = []
    for i, body in enumerate(lines):
        y = h / 2 - size * 0.35 - pitch * (i + 0.5)
        if body in CHIP:
            m = fc.col_mat("chip_" + body, STRIP[body], rough=0.6)
            fc.Ink().rect(-w / 2 + size * 0.3, y - pitch * 0.45, w / 2 - size * 0.3, y + pitch * 0.45).build("chip", m, p.root, fc.T_CARD + fc.Z_PRINT * 0.5)
        p["lines"].append(fc.T(p.root, body, size, 0.0, y - size * 0.36, fc.T_CARD + 0.0001))
    return p


def desk_pose(target, width, elev=60.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters of the desk at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def hide_from(objs, f):
    """Printed parts that must wait although their sheet has slid in (slide() shows the whole sheet from its first
    frame): hidden from frame f until a later key_show(), key_wipe() or key_stamp()."""
    import forecast as fc
    for o in objs:
        for c in [o] + list(o.children_recursive):
            fc._hide_key(c, f, True)


def desk_set(scene):
    import desk
    return desk.build_desk(None, dressing="back", calendar=False, planner=False)


# ============================================================================= earth_east: shots 24, 25


def scene_earth_east(scene):
    import earth
    import magneto
    s, s2 = S(24), S(25)
    R = magneto.build_magneto("RADIO")
    E = R["earth"]
    seq.val_keys(R["radio_mat"], "level", [(s.a, 0.09), (s.last, 0.09), (s2.a, 0.42)], linear=True)
    seq.val_keys(R["radio_mat"], "fade", [(s.a, 0.28), (s.last, 0.28), (s2.a, 1.0)], linear=True)     # (radio_out adds the fade-out)
    seq.val_keys(R["radio_mat"], "beads", [(s.a, 0.5), (s.last, 0.5), (s2.a, 2.4)], linear=True)      # shot 24 is about the coast

    cam = space_cam(scene, s, earth.over(26, -62, 27.0, 38, (24, -66)), earth.over(28, -65, 24.0, 38, (27, -69)), magneto.CLIP, at=(0.36, -0.02))
    say(cam, s.a, words(s.text, "SCENARIO", "10:04 a.m.", "EASTERN", "T+0"), [s.a + 2, W("ten"), W("eastern"), W("time")], x=-0.65, y=0.38, hide=s2.a, cut=True)

    # the flare hits: the wash runs over the day side, then the radio dies on "dies across the sunlit half"
    magneto.radio_out(R, W("hits") - 6, W("half") - 6)
    earth.ramp_value(E, "wash_veil", [(s2.a, 1.0), (W("sunlit"), 1.0), (s2.last, 0.72)])
    cam = space_cam(scene, s2, earth.over(16, -46, 36.0, 42, (8, -50)), earth.over(19, -52, 32.5, 42, (11, -56)), magneto.CLIP, at=(0.36, 0.0))
    say(cam, s2.a, words(s2.text, "SHORTWAVE", "RADIO: OUT", "ON THE", "SUNLIT SIDE"), [W("shortwave"), W("radio"), W("across"), W("sunlit")], x=-0.61, y=0.37)


# ============================================================================= tab_atlantic: shot 26


def scene_tab_atlantic(scene):
    import maps
    s = S(26)
    routine, real = s.beats
    d = maps.build_maps("ATLANTIC", dim=0.8)
    mp, col = d["map"], d["t"]["col"]
    for i, t0 in enumerate((0.27, 0.62, 0.33, 0.35, 0.56)):
        mp.fly_keys(i, t0, t0 + 0.085, s.a, s.last)
        a = W("lose", s.a) + i * 5
        mp.radio(i, 1.0, a), mp.radio(i, 0.0, a + 22)
        b = W("switch", s.a) + i * 5
        mp.satlink(i, 0.0, b), mp.satlink(i, 1.0, b + 20)

    y = 0.265
    main, _, _ = placard(col, words(s.text, "PLANES SWITCH TO", "SATELLITE LINKS"), (-0.326, y, 0), 0.0665, "pl_main", lift=0.012)
    seq.slide(main, W("planes", s.a) + 4, W("planes", s.a) + 26, (-0.75, 0, 0))
    seq.keys(main, "location", [(real.f - 14, (-0.326, y, 0)), (real.f - 1, (-1.15, y, 0))])
    rt, lean, (w, h) = placard(col, [routine.text], (0.375, y, 0), 0.0750, "pl_routine", lift=0.012, check=True)
    seq.slide(rt, routine.f - 12, routine.f + 4, (0.75, 0, 0))
    check_mark(col, lean, -w / 2 + 0.0750 * 0.95, h / 2, 0.066, W("routine", s.a) + 2, W("routine", s.a) + 12)
    rl, _, _ = placard(col, real.text.split(" · "), (-0.326, y, 0), 0.0665, "pl_real", lift=0.012)
    seq.slide(rl, real.f - 4, real.f + 12, (-0.75, 0, 0))

    cam = seq.shot_cam(scene, s, pose((0.0, 0.03, 0.065), 94, 1.10, 0.56, lens=36, fstop=5.6), pose((0.0, 0.06, 0.080), 88, 0.98, 0.42), clip=(0.02, 60.0))
    frame_at(cam, 0.0, -0.03)


# ============================================================================= tab_track: shot 27


def scene_tab_track(scene):
    import track
    s = S(27)
    col = track._room()
    T = track.track(col, countdown=False, clouds=False, question=False)
    track.set_envelope(T, 1.0)
    f1 = W("protons", s.a)                                       # the first bead is at the Earth, the rest stream in behind it
    track.set_beads(T, 1.0 - 0.005 * (f1 - s.a), s.a)
    track.set_beads(T, 1.0 + 0.005 * (s.b - f1), s.b)
    seq.set_linear(T["beads"]["root"])
    x0 = track.TRACK_AT[0] + 0.60
    cam = seq.shot_cam(scene, s, pose((x0 - 0.075, -0.10, 0.120), 98, 0.54, 0.105, lens=50, fstop=5.6), pose((x0 - 0.050, -0.10, 0.118), 90, 0.46, 0.09), clip=(0.02, 60.0))
    frame_at(cam, 0.10, -0.09)
    say(cam, s.last, words(s.text, "SCENARIO", "~10:45 a.m.", "PROTONS ARRIVE"), [s.a + 3, W("hour", s.a), W("protons", s.a)], x=-0.47, y=0.275, pitch=1.18, near=0.0)


# ============================================================================= earth_route: shot 28


def scene_earth_route(scene):
    import magneto
    s = S(28)
    R = magneto.build_magneto("ROUTE")
    off, send = W("pull", s.a), W("send", s.a)
    magneto.reroute(R, fade=(W("off", s.a) - 6, W("routes", s.a) + 4), south=(send, W("lower", s.a) + 8))
    # the airliner over the pole goes; a second one flies the new route
    magneto.fly(R, "polar", s.a, off + 26, 0.30, 0.40)
    seq.vanish(R["plane"], off + 26, 14)
    R["last_q"] = None
    R["plane"] = magneto.airliner("airliner_south", R["col"], 1.5)
    R["plane"].rotation_mode = "QUATERNION"
    for c in R["plane"].children_recursive:
        c.visible_shadow = False
    magneto.fly(R, "south", send + 8, s.last, 0.04, 0.46)
    seq.appear(R["plane"], send + 8, 10)
    p = magneto.view_pose("ROUTE", "top")
    cam = space_cam(scene, s, nudge(p, orbit=-5), nudge(p, push=0.13, orbit=7), magneto.CLIP, at=(0.34, 0.05))
    say(cam, s.a, words(s.text, "POLAR", "FLIGHTS", "REROUTED"), [W("polar", s.a), W("polar", s.a) + 4, send], x=-0.61, y=0.34)


# ============================================================================= space_station: shot 29


def scene_space_station(scene):
    import craft
    s, beat = S(29), S(29).beats[0]
    R = craft.build_craft("STATION")
    St = R["craft"]
    f = W("best-shielded", s.a)
    craft.key_value(St, "shelter", [(s.a, 0.0), (f - 10, 0.0), (f + 16, 1.0), (s.last, 0.85)])
    p0 = pose((-3.0, 0.0, -2.0), 157, 56.0, 10.5, lens=29)         # (inside the near arrays, which stand at y = -33 and -46)
    p1 = pose((0.6, 0.0, -1.4), 130, 36.0, 6.0, lens=29)
    cam = space_cam(scene, s, p0, p1, craft.CLIP["STATION"], at=(0.0, -0.14))
    say(cam, s.a, words(s.text, "CREW MOVES TO THE", "SHIELDED MODULE"), [W("move", s.a), W("best-shielded", s.a)], x=-0.47, y=0.41, near=0.90)
    say(cam, s.a, beat.text.split(" · "), [W("both", beat.f), W("those", beat.f), W("2003", beat.f)], x=0.57, y=0.41, near=0.90, name="real29")


# ============================================================================= space_corona: shot 30


def scene_space_corona(scene):
    import sun
    s = S(30)
    D = sun.build_sun("DISK")
    seq.socket_keys(D["value"]["halo"], [(s.a - 1, 0.0), (s.b, 0.80)], linear=True)
    p = sun.view_pose("DISK", "early")
    cam = space_cam(scene, s, p, nudge(p, push=0.10), sun.CLIP, at=(0.30, 0.05))
    say(cam, s.a, words(s.text, "A CAMERA", "WATCHES", "THE CLOUD", "LEAVE"), [W("camera"), W("watching"), W("cloud", s.a), W("leave", s.a)], x=-0.62, y=0.36)


# ============================================================================= space_observatory: shot 31


def scene_space_observatory(scene):
    import craft
    s = S(31)
    R = craft.build_craft("OBSERVATORY")
    craft.set_value(R["craft"], "weathered", 0.95)
    R["lights"]["craft_fill"].data.energy *= 2.2                   # we look at its shaded back
    cam = seq.Cam(scene, "cam_31", lens=34, clip=(0.05, 2000.0)).cut(s.a)
    cam.path([(s.a, pose((0.4, 0.0, 0.9), 222, 5.2, 0.5, lens=34)), (s.b, pose((0.3, 0.0, 0.2), 207, 13.5, -0.5, lens=34))])
    frame_at(cam, 0.26, -0.02)
    say(cam, s.a, words(s.text, "ONE", "SPACECRAFT", "30 YEARS"), [W("thirty"), W("thirty") + 4, W("years", s.a)], x=-0.60, y=0.37, near=0.5)


# ============================================================================= desk_mission: shot 32


def scene_desk_mission(scene):
    import forecast as fc
    s, beat = S(32), S(32).beats[0]
    D = desk_set(scene)
    z = D["top"]
    # the mission card carries the shot's own words, so that nothing on it repeats them in another form
    c = desk_card(s.text.split(" · "), "mission", 0.0325)
    c.at(-0.110, -0.105, z + 0.0004, 3)
    cal = fc.flip_calendar([str(y) for y in range(1995, 2027)], w=0.155, h=0.118)
    for i, page in enumerate(cal["pages"]):                       # the set's pages lie closer than their letters are thick
        page.parent.location.y = -0.0045 - (len(cal["pages"]) - i) * 0.00032
    cal.at(0.135, -0.045, z, -8)
    fc.set_flipped(cal, 0)
    fc.key_flips(cal, W("mission", s.a) - 2, W("there", s.a) + 10, dur=6)
    tag = fc.tag(beat.text, h=0.052, size=0.0280, name="tag_working").at(0.130, -0.152, z + 0.0006, -4)
    seq.slide(tag.root, W("still", s.a) - 6, W("still", s.a) + 10, (0.36, 0.0, 0.0))
    f, at = W("that", s.a), tuple(c.root.location)                # the card leaves as the timesheet comes in over it
    seq.keys(c.root, "location", [(f - 8, at), (f + 12, (at[0] - 0.50, at[1], at[2]))])
    sheet = fc.timesheet()
    sheet.at(-0.105, -0.075, z + 0.0030, -4)
    seq.slide(sheet.root, W("that", s.a) - 4, W("that", s.a) + 18, (-0.50, 0.02, 0.0))
    sheet["stamp"].scale = (1.58,) * 3
    hide_from([sheet["stamp"]], W("that", s.a) - 4)
    fc.key_stamp(sheet["stamp"], W("overtime", s.a))
    cam = seq.shot_cam(scene, s, desk_pose((0.0, -0.105, z + 0.02), 0.56, 48, 95), desk_pose((0.0, -0.105, z + 0.02), 0.50, 54, 87), clip=(0.03, 60.0))
    frame_at(cam, 0.0, 0.05)


# ============================================================================= desk_bulletin: shot 33


def scene_desk_bulletin(scene):
    import forecast as fc
    s, beat = S(33), S(33).beats[0]
    D = desk_set(scene)
    z = D["top"]
    b = fc.bulletin()
    b.at(0.056, -0.114, z + 0.0004, 1.5)
    b.root.scale = (1.12,) * 3
    for o in b.root.children:
        if o.type == "FONT" and o.data.body == "EXPECTED ARRIVAL:":
            o.data.size *= 1.90
    b["heading"].data.size *= 1.36
    seq.slide(b.root, s.a - 20, s.a + 14, (0.50, 0.02, 0.0))
    tag = desk_card(["SCENARIO", "12:30 p.m."], "tag_time", 0.0235)
    tag.at(-0.152, -0.065, z + 0.0004, -3)
    seq.slide(tag.root, s.a - 14, W("lunch"), (-0.36, 0.0, 0.0))
    f = W("four", s.a)
    hide_from([b["arrival"]] + b["bands"], s.a - 20)
    fc.key_show(b["arrival"], f)
    fc.key_wipe(b["bands"], f + 2, f + 18)
    cam = seq.shot_cam(scene, s, desk_pose((0.0, -0.120, z), 0.455, 63, 93), desk_pose((0.0, -0.122, z), 0.435, 67, 89), clip=(0.03, 60.0))
    frame_at(cam, 0.0, 0.07)


# ============================================================================= the scenes

SCENES = [
    seq.Scene("earth_east", (24, 25), scene_earth_east, "SPACE"),
    seq.Scene("tab_atlantic", (26,), scene_tab_atlantic, "TABLE"),
    seq.Scene("tab_track", (27,), scene_tab_track, "TABLE"),
    seq.Scene("earth_route", (28,), scene_earth_route, "SPACE"),
    seq.Scene("space_station", (29,), scene_space_station, "SPACE"),
    seq.Scene("space_corona", (30,), scene_space_corona, "SPACE"),
    seq.Scene("space_observatory", (31,), scene_space_observatory, "SPACE"),
    seq.Scene("desk_mission", (32,), scene_desk_mission, "DESK"),
    seq.Scene("desk_bulletin", (33,), scene_desk_bulletin, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
