"""Solar Superstorm (video 16, photoreal remake), chapter 2 "Three things leave the Sun": shots 9-23, video frames
1317-3358 (2042 frames).

Frames here are chapter-local (0 = video frame 1317; see seq.py). Nine scenes, one .blend each:
  tab_track          TABLE, the Sun-to-Earth track, seven shots with a camera each     shots 9, 10, 11, 12, 16, 18, 23
  tab_icons          TABLE, helmet, satellite, airliner, lit in turn                   shot 13
  sun_profile        SPACE, the eruption in profile                                    shot 14 (showpiece)
  sun_loops          SPACE, inside the cloud, an arrow for its field                   shot 15 (showpiece)
  tab_telescope      TABLE, the 1859 telescope, two white patches on the spots         shot 17 (showpiece)
  desk_forecast      DESK, the forecast card with a blank field, the empty chair       shot 19
  earth_field        SPACE, the bubble, the cloud coming, its arrow undecided          shot 20 (the owner's showpiece)
  earth_field_south  SPACE, the arrow south: slam, the lines join, gold pours in       shot 21 (the owner's showpiece)
  earth_field_north  SPACE, the arrow north: the cloud slides past                     shot 22 (the owner's showpiece)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch02.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch02 --stills --scene tab_track --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. On the track they are engraved brass signs
that stand on the back panel (sign() below; a number before the words gets a small plate of its own); in SPACE they are
crisp mid-air labels. magneto.py makes one state to a scene; add_bubble() below puts BUBBLE's blue skin and bow shock
round the lines of SOUTH and NORTH as well, so that the three shots show the same bubble.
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

CH = seq.chapter(2)
S = CH.shot
W = CH.W
rad = math.radians
CAP = 0.516                       # height of a capital as a share of the letter size (Blender's size, Arial Bold; measured on stills)
SZ = 0.0895                       # mid-air letters: capitals 4.6 % of the frame height
GOLD = (0.95, 0.72, 0.25)


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def show(obj, spans, but=None):
    """Render an object (and its children, except `but` and its children) only on frames a..b-1 of each (a, b)."""
    skip = [but] + list(but.children_recursive) if but else []
    for o in [o for o in [obj] + list(obj.children_recursive) if o not in skip]:
        for p in ("hide_render", "hide_viewport"):
            e2f.key(o, p, -1, True)
            for a, b in spans:
                e2f.key(o, p, a - 1, True)
                e2f.key(o, p, a, False)
                e2f.key(o, p, b, True)


def ink(name, color):
    return bpy.data.materials.get(name) or e2f.mat_plain(name, color, rough=0.6)


def ride_focus(cam, texts, a, b, at):
    """Labels made with follow=True for frame `at` stay in focus while the camera travels: their distance follows the
    focus distance (every 3 frames, a..b)."""
    def dist(f):
        m, _ = cam.view(f)
        return (cam.rig.pivot.matrix_world.translation - m.translation).length
    d0 = dist(at)
    hold = e2f.empty(texts[0].name + "_hold", (0, 0, 0))
    hold.parent = cam.rig.cam
    for o in texts:
        o.parent = hold
    seq.keys(hold, "scale", [(f, (dist(f) / d0,) * 3) for f in list(range(a, b, 3)) + [b]], linear=True)


def text_w(body, size):
    """How wide a line of the bold letters is."""
    o = e2f.text("measure", body, size, (0, 0, 0), 0, None, None, extrude=0)
    o.data.bevel_depth = 0
    bpy.context.view_layer.update()
    w = o.dimensions.x
    cu = o.data
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    return w


def sign(T, lines, x, cap, f, end, yaw=0.0, number=None, name="sign"):
    """A brass sign on two posts on top of the track's back panel, x from the track's middle; capitals `cap` meters
    tall. number = a small square plate of its own before the words. It grows out of the panel at frame f and is gone
    on the cut `end`."""
    import table_models as tm
    import track
    from track_parts import brass, plate
    size = cap / CAP
    col = T["col"]
    h = size * (len(lines) + 0.55)
    w = max(text_w(ln, size) for ln in lines) + size * 0.65
    r = tm.root_at(name, (x, 0.104, track.BASE_H + 0.168), yaw, col, T["root"])
    parts = [("\n".join(lines), 0.0, w)]
    if number:
        nw = h * 0.80
        gap = size * 0.22
        full = nw + gap + w
        parts = [(number, -full / 2 + nw / 2, nw), ("\n".join(lines), full / 2 - w / 2, w)]
    for i, (body, px, pw) in enumerate(parts):
        for s in ((0,) if number and i == 0 else (-1, 1)):
            q = px + s * (pw / 2 - size * 0.8)
            tm.cyl(f"{name}_post{i}{s}", 0.0024, 0.0, 0.012 + min(h * 0.6, 0.026), col, brass(), loc=(q, 0.0045, 0), parent=r, seg=16)
            tm.cyl(f"{name}_pf{i}{s}", 0.0060, -0.0005, 0.004, col, brass(), loc=(q, 0.0, 0), parent=r, seg=28, r1=0.004)
        plate(col, body, pw, h, r, f"{name}_plate{i}", (px, 0, 0.011), 4.0, size)
    seq.appear(r, f, 9)
    seq.cut_off(r, end)
    return r


# ============================================================================= tab_track: shots 9, 10, 11, 12, 16, 18, 23


def scene_tab_track(scene):
    import table
    import track
    table.build_table(**track.ROOM)
    col = e2f.collection("track")
    T = track.track(col, countdown=False)
    X = track.x_of
    s9, s10, s11, s12, s16, s18, s23 = (S(n) for n in (9, 10, 11, 12, 16, 18, 23))
    f_ray = W("light", s10.a)                                       # the ray leaves
    f_env = W("warn", s11.a)                                        # the envelope and the ray leave together
    f_env1 = W("speed", s11.a) + 6                                  # ... and arrive together
    f_fast = W("the", s16.beats[0].f)
    f_x0, f_x1 = W("crossed", s18.a), W("hours", s18.a)             # Carrington's cloud crosses
    f_snap = W("ours", s18.a)
    for o, spans in ((T["ray"]["root"], [(f_ray, s11.a), (f_env, s12.a)]), (T["ray"]["tip"], [(f_ray, s11.a), (f_env, s12.a)]),
                     (T["envelope"]["root"], [(s11.a, s12.a)]), (T["beads"]["root"], [(s12.a, s16.a)]),
                     (T["cloud"]["root"], [(s16.a, s18.a - 1), (f_snap - 16, s18.b), (s23.a, s23.b)]),
                     (T["fast"]["root"], [(f_fast - 6, s18.a - 1), (f_x0 - 6, s18.b)])):
        show(o, spans, T["question"]["root"])
    show(T["question"]["root"], [(s23.a, s23.b)])

    def cam_path(s, lens, fstop, pts):
        cam = seq.Cam(scene, f"cam_{s.n}", lens=lens, fstop=fstop, clip=(0.02, 60.0)).cut(s.a)
        cam.path([(f, pose(t, az, d, h, lens=lens, fstop=fstop)) for f, t, az, d, h in pts])
        return cam

    # ---- shot 9: from the Sun's end back until the whole track is in the picture; the three signs go up one by one
    f = W("three", s9.a)
    for i, (t, x) in enumerate(zip(s9.text.split(" · "), (-0.565, -0.06, 0.515))):
        n, body = t.split(" ", 1)
        sign(T, [body], x, 0.045, (f - 2, W("deliveries", s9.a) + 6, W("three", f + 5) - 4)[i], s9.b, number=n, name=f"sign9_{n}")
    cam_path(s9, 42, 5.6, [(s9.a, (-0.36, -0.12, 0.13), 126, 1.15, 0.26), (s9.last, (0.0, -0.10, 0.13), 98, 1.90, 0.46)])

    # ---- shot 10: the ray crosses in five frames; the camera follows it to the Earth
    set_lin = []
    for f, h in ((f_ray, 0.0), (f_ray + 5, 1.0), (s11.a - 1, 1.0), (s11.a, 0.0), (f_env, 0.0), (f_env1, 1.0)):
        track.set_ray(T, h, 0.0, frame=f)
        set_lin.append(f)
    for o in (T["ray"]["root"], T["ray"]["tip"]):
        seq.set_linear(o)
    n, body = s10.text.split(" · ")
    sign(T, [body], X(0.20), 0.0162, W("flare", s10.a) - 3, s10.b, number=n, name="sign10")
    sign(T, [s10.beats[0].text], X(0.80), 0.0180, s10.beats[0].f, s10.b, name="sign10b")
    f = W("gets", s10.a)
    cam_path(s10, 50, 8.0, [(s10.a, (X(0.06), -0.06, 0.158), 104, 0.82, 0.13), (f - 6, (X(0.17), -0.06, 0.162), 98, 0.78, 0.12),
                            (s10.beats[0].f, (X(0.84), -0.06, 0.158), 84, 0.80, 0.12), (s10.last, (X(0.86), -0.06, 0.158), 80, 0.74, 0.12)])

    # ---- shot 11: from the Earth's end: the envelope comes along beside the head of the ray
    for f, t in ((s11.a, 0.0), (f_env, 0.0), (f_env1, 1.0)):
        track.set_envelope(T, t, frame=f)
    seq.set_linear(T["envelope"]["root"], None, "location")
    sign(T, [s11.text], 0.36, 0.0230, f_env - 4, s11.b, yaw=22, name="sign11")
    cam_path(s11, 42, 8.0, [(s11.a, (0.30, -0.06, 0.150), 52, 1.02, 0.17), (s11.last, (0.42, -0.06, 0.152), 62, 0.86, 0.15)])

    # ---- shot 12: low beside the curved rail, along with the first beads
    f0, f1 = W("second", s12.a) + 4, W("within", s12.a) + 10
    for f, v in ((s12.a, 0.0), (f0, 0.0), (f1, 1.0), (s12.b, 1.0 + (s12.b - f1) / (f1 - f0))):
        track.set_beads(T, v, frame=f)
    seq.set_linear(T["beads"]["root"], None, "flow")
    n, a, b = s12.text.split(" · ")
    sign(T, [a], X(0.37), 0.0165, W("radiation", s12.a) - 3, s12.b, number=n, name="sign12")
    sign(T, [b], X(0.83), 0.0156, W("within", s12.a) - 3, s12.b, name="sign12b")
    cam_path(s12, 50, 8.0, [(s12.a, (X(0.31), -0.06, 0.152), 116, 0.80, 0.085), (W("arriving", s12.a) - 12, (X(0.43), -0.06, 0.156), 108, 0.76, 0.085),
                            (f1, (X(0.80), -0.06, 0.156), 100, 0.74, 0.090), (s12.last, (X(0.84), -0.06, 0.156), 97, 0.72, 0.090)])

    # ---- shot 16: lane 3 from in front of it, looking back toward the Sun: the slow cloud, then the fast one passes it
    for f, t in ((s16.a, 0.14), (s16.last, 0.47)):
        track.set_cloud(T, t, frame=f)
    for f, t, z in ((f_fast - 6, 0.0, 0.05), (f_fast + 8, 0.08, 0.70), (s16.last, 0.655, 1.0)):
        track.set_cloud(T, t, which="fast", size=z, frame=f)
    for c in ("cloud", "fast"):
        seq.set_linear(T[c]["root"], None, "location")
    sign(T, [s16.text], X(0.17), 0.0215, W("two", s16.a) - 3, s16.b, yaw=8, name="sign16")
    a, b = s16.beats[0].text.split(": ")
    sign(T, [a + ":", b], X(0.53), 0.0190, W("fast", s16.a) - 2, s16.b, yaw=8, name="sign16b")
    cam_path(s16, 50, 8.0, [(s16.a, (X(0.22), -0.10, 0.150), 78, 0.86, 0.15), (f_fast + 4, (X(0.36), -0.10, 0.152), 74, 0.93, 0.15),
                            (s16.last, (X(0.46), -0.10, 0.152), 67, 0.96, 0.15)])

    # ---- shot 18: the distance rule on the front edge under Carrington's cloud; then ours drops onto the same lane
    for f, t in ((f_x0 - 6, 0.0), (f_x0, 0.0), (f_x1, 0.98)):
        track.set_cloud(T, t, which="fast", size=None if t else 0.05, frame=f)
    track.set_cloud(T, 0.10, which="fast", size=0.85, frame=f_x0 + 9)
    seq.set_linear(T["fast"]["root"], {f_x0, f_x0 + 9}, "location")
    c = T["cloud"]["root"]
    for f, z in ((f_snap - 16, 0.34), (f_snap - 2, 0.0), (f_snap + 2, 0.004), (f_snap + 5, 0.0)):      # it clicks onto the rods
        track.set_cloud(T, 0.52, size=1.0, frame=None)
        c.location.z = track.LANE_Z[3] + z
        e2f.key(c, "location", f)
        T["cloud"]["puff"].keyframe_insert("scale", frame=f)
    track.set_cloud(T, 0.60, size=1.0, frame=s18.last)
    a, b = words(s18.text, "93 MILLION MILES", "IN ABOUT 17 HOURS")
    sign(T, [a, b], -0.055, 0.0230, W("ninety-three", s18.a) - 3, s18.b, name="sign18")
    sign(T, [s18.beats[0].text], 0.360, 0.0208, f_snap + 2, s18.b, name="sign18b")
    cam_path(s18, 50, 9.0, [(s18.a, (-0.33, -0.12, 0.120), 112, 0.92, 0.24), (f_x1 - 14, (0.12, -0.12, 0.124), 94, 1.10, 0.27),
                            (s18.last, (0.14, -0.12, 0.128), 86, 1.02, 0.24)])

    # ---- shot 23: over the cloud's shoulder toward the Earth; the "?" is lifted off only at the lookout
    f_lift, f_top = W("almost", s23.a), W("top", s23.a)
    for f, t in ((s23.a, 0.34), (f_lift + 4, 0.885), (s23.last, 0.925)):
        track.set_cloud(T, t, size=1.0, frame=f)
    seq.set_linear(c, {s23.a}, "location")
    for f, v in ((s23.a, 0.0), (f_lift, 0.0), (f_top + 12, 1.6)):
        track.set_question(T, v, frame=f)
    for f, v in ((s23.a, 0.0), (f_lift - 6, 0.0), (f_lift + 2, 2.0), (f_lift + 12, 0.5), (f_lift + 22, 2.0), (s23.last, 0.8)):
        track.set_craft(T["lookout"], v, frame=f)
    a, b = words(s23.text, "UNKNOWN UNTIL", "IT'S ALMOST HERE")
    sign(T, [a, b], 0.345, 0.0230, W("measure", s23.a) - 3, s23.b, yaw=-20, name="sign23")
    cam_path(s23, 45, 8.0, [(s23.a, (X(0.55), -0.12, 0.140), 134, 1.00, 0.17), (f_lift, (X(0.82), -0.12, 0.148), 124, 0.86, 0.14), (s23.last, (X(0.85), -0.12, 0.152), 119, 0.82, 0.13)])


# ============================================================================= tab_icons: shot 13


def scene_tab_icons(scene):
    import table
    import table_models as tm
    import track
    from track_parts import plate
    s = S(13)
    table.build_table(**track.ROOM)
    col = e2f.collection("track")
    gap = 0.290
    track.icons(col, (0.0, -0.12, 0.0), spacing=gap)
    cues = [W("astronauts", s.a), W("satellites", s.a), W("flights", s.a)]
    size = 0.0158 / CAP
    for i, (body, f) in enumerate(zip(s.text.split(" · "), cues)):
        x = (i - 1) * gap
        # a small brass name plate behind each model, and a warm lamp from above that comes on with its name
        r = tm.root_at(f"name{i}", (x, -0.045, 0.0), 0.0, col)
        w = text_w(body, size) + size * 0.65
        for q in (-1, 1):
            tm.cyl(f"name{i}_post{q}", 0.0018, 0.0, 0.185, col, tm.mats()["brass"], loc=(q * (w / 2 - 0.012), 0.004, 0), parent=r, seg=16)
            tm.cyl(f"name{i}_foot{q}", 0.009, 0.0, 0.004, col, tm.mats()["brass"], loc=(q * (w / 2 - 0.012), 0.004, 0), parent=r, seg=28)
        plate(col, body, w, size * 1.6, r, f"name{i}_plate", (0, 0, 0.166), 0.0, size)
        seq.appear(r, f - 3, 9)
        lamp = e2f.area_light(f"lamp{i}", (x - 0.10, -0.42, 0.62), (x, -0.12, 0.08), (0.10, 0.10), 0.0, (1.0, 0.80, 0.52), col, spread=34)
        lamp.visible_camera = False
        seq.keys(lamp.data, "energy", [(s.a, 0.0), (f - 4, 0.0), (f + 5, 1.9), (f + 28, 1.1)])
    cam = seq.Cam(scene, "cam_13", lens=50, fstop=7.0, clip=(0.02, 60.0)).cut(s.a)
    cam.path([(s.a, pose((-gap - 0.03, -0.10, 0.100), 104, 0.70, 0.10, lens=50, fstop=7.0)), (cues[0] + 10, pose((-gap + 0.02, -0.10, 0.100), 98, 0.68, 0.10, lens=50, fstop=7.0)),
              (cues[1] + 8, pose((0.0, -0.10, 0.100), 92, 0.72, 0.11, lens=50, fstop=7.0)), (s.last, pose((gap * 0.60, -0.10, 0.098), 84, 0.81, 0.14, lens=50, fstop=7.0))])


# ============================================================================= sun_profile: shot 14


def scene_sun_profile(scene):
    import sun
    s, beat = S(14), S(14).beats[0]
    U = sun.build_sun("PROFILE")
    for f in list(range(s.a, s.b, 5)) + [s.b]:
        t = (f - s.a) / (s.b - s.a)
        sun.cloud_grow(U, 0.62 + 0.85 * t ** 0.9, f)
    seq.socket_keys(U["value"]["flare"], [(s.a, 0.8), (s.a + 40, 0.45), (s.last, 0.25)])
    sun.turn(U, s.a, s.b)
    p = sun.view_pose("PROFILE", "edge")
    t = Vector(p["target"])
    cam = seq.Cam(scene, "cam_14", lens=42, clip=sun.CLIP).cut(s.a)
    cam.drift(s.a, s.last, pose(t + Vector((0.6, 0.6, 1.0)), 44, 33.5, -0.6, lens=42), pose(t + Vector((0, 0, 2.4)), 52, 45.0, 1.6, lens=42))
    L = dict(follow=True, edge=0.05, near=0.5, small=1.0, gap=1.18, align="LEFT", x=-0.80)
    n, big = s.text.split(" · ")
    seq.labels(cam, s.last, [n + "", big], [W("third"), W("big", s.a)], y=0.405, size=0.0895, name="big", **L)
    seq.labels(cam, s.last, words(beat.text, "CORONAL", "MASS", "EJECTION"), [W("coronal", beat.f), W("mass", beat.f), W("ejection", beat.f)], y=0.14, size=SZ, name="cme", **L)


# ============================================================================= sun_loops: shot 15


def scene_sun_loops(scene):
    import magneto
    import sun
    s = S(15)
    U = sun.build_sun("LOOPS")
    sun.cloud_grow(U, 2.0)
    for k, v in (("flare", 0.2), ("cloud", 0.35), ("core", 0.32), ("lines", 1.7)):
        sun.set_value(U, k, v)
    a, b = W("a", s.a), W("own", s.a)
    cam = seq.Cam(scene, "cam_15", lens=38, clip=sun.CLIP).cut(s.a)
    cam.drift(s.a, s.last, pose((-15.0, -15.0, 4.6), 50, 14.0, 1.8, lens=38), pose((-16.6, -16.6, 5.2), 64, 12.0, 1.2, lens=38))
    # the arrow of the cloud's field (the same arrow as in shots 20-22), lying along the twisted core
    col = U["col"]
    hold = e2f.empty("field_hold", (-16.9, -16.9, 4.7), col)
    G = {}
    magneto.field_arrow(G, col, hold, (0, 0, 0), size=3.5)
    G["arrow"].parent.rotation_euler = (0, 0, rad(30))            # broadside to the camera
    seq.keys(G["arrow"], "rotation_euler", [(b - 2, (0, rad(20), 0)), (b + 18, (0, rad(66), 0)), (s.last, (0, rad(58), 0))])
    for nd in G["arrow_mat"].node_tree.nodes:                         # paler than in shots 20-22: gold would drown in the gold gas
        if nd.type == "EMISSION":
            nd.inputs["Color"].default_value = (1.0, 0.82, 0.50, 1.0)
    G["arrow_mat"].node_tree.nodes["level"].outputs[0].default_value = 1.35
    e2f.pop(G["arrow"], b - 2, 12)
    L = dict(follow=True, edge=0.055, near=0.55, small=1.0, size=SZ, gap=1.18)
    one, two = s.text.split(" · ")
    seq.labels(cam, s.last, words(one, "A PIECE OF THE", "SUN'S ATMOSPHERE"), [a + 2, W("sun's", s.a)], x=-0.80, y=0.405, align="LEFT", name="piece", **L)
    seq.labels(cam, s.last, words(two, "ITS OWN", "MAGNETIC FIELD"), [b, W("magnetic", s.a)], x=0.80, y=0.07, align="RIGHT", name="own", **L)


# ============================================================================= tab_telescope: shot 17


def scene_tab_telescope(scene):
    import period
    import table
    s = S(17)
    t = table.build_table(**period.ROOM_SCOPE)
    P = period.telescope(t["col"])
    f = W("flare", s.a)
    for fr, v in ((s.a, 0.0), (f - 1, 0.0), (f + 7, 1.0), (s.last, 0.9)):
        period.set_val(P, "flare", v, fr)
    cam = seq.Cam(scene, "cam_17", lens=50, fstop=4.0, clip=(0.02, 60.0)).cut(s.a)
    cam.path([(s.a, pose((0.20, 0.0, 0.31), 88, 1.95, 0.16, lens=50, fstop=3.2)), (W("richard", s.a), pose((0.27, 0.10, 0.235), 100, 1.02, 0.17, lens=50, fstop=4.5)),
              (s.last, pose((0.315, 0.155, 0.166), 114, 0.52, 0.15, lens=50, fstop=6.3))])
    real, day, who = s.text.split(" · ")
    first, last = who.split(" ")
    L = dict(x=0.50, small=1.0, size=SZ, gap=1.18, follow=True, near=0.0)
    f0 = W("1859", s.a)
    x = seq.labels(cam, s.last, real, f0 - 4, y=0.405, mat=ink("real_gold", GOLD), edge=0.06, name="real", **L)
    x += seq.labels(cam, s.last, [day], f0, y=0.300, mat=ink("lab_dark", (0.012, 0.011, 0.012)), edge=0.05, name="day", **L)
    x += seq.labels(cam, s.last, [first, last], [W("richard", s.a) - 2, W("carrington", s.a) - 2], y=0.190, mat=ink("lab_dark", None), edge=0.05, name="who", **L)
    ride_focus(cam, x, s.a, s.last, s.last)


# ============================================================================= desk_forecast: shot 19


def scene_desk_forecast(scene):
    import desk
    import desk_props as dp
    import forecast as fc
    s = S(19)
    D = desk.build_desk(None, dressing="none", mug_at=(-0.40, 0.14), calendar=False, planner=False)
    z = D["top"]
    card = fc.forecast_card().at(-0.115, -0.105, z + 0.0004, -2)
    fc.key_pulse(card, W("part", s.a), s.b + 12, 26)
    dp.pen("pen_f").at(-0.300, -0.150, z + 0.0004, 78)
    fc.desk_display().at(0.10, 0.17, z, -6)                          # the forecaster's desk: a quiet screen, a mug, nobody
    desk.mug(-0.36, 0.06, turn=-35)
    desk.plant(-0.46, 0.27)
    desk.pen_cup(0.44, 0.24)
    fc.chair().at(0.25, -0.62, 0.0, 24)
    lines = words(s.text, "THE PART", "FORECASTERS", "HATE")
    note = fc.card(lines, w=0.315, h=0.205, size=0.0430, name="note").at(0.198, -0.125, z + 0.0012, 2.5)
    for o in [o for b in note["bands"] for o in (b if isinstance(b, (list, tuple)) else [b])]:
        bpy.data.objects.remove(o)                                    # plain words: no marker over them
    f = W("part", s.a)
    seq.slide(note.root, f - 16, f + 4, (0.45, -0.05, 0.0))
    cam = seq.Cam(scene, "cam_19", lens=45, fstop=6.3, clip=(0.03, 60.0)).cut(s.a)
    cam.path([(s.a, pose((0.12, -0.10, z + 0.02), 104, 1.62, 0.66, lens=45, fstop=6.3)), (f + 22, pose((0.062, -0.170, z), 95, 0.52, 0.64, lens=45, fstop=6.3)),
              (s.last, pose((0.064, -0.172, z), 92, 0.48, 0.61, lens=45, fstop=6.3))])


# ============================================================================= the bubble: shots 20, 21, 22

A20 = 0.62 * math.pi              # where the undecided arrow points on the cut from shot 20 to shot 21


def turn_keys(M, pts):
    """The field arrow: angles in turns of pi (0 = north, 1 = south) at frames."""
    seq.keys(M["arrow"], "rotation_euler", [(f, (0, v * math.pi, 0)) for f, v in pts])


def add_bubble(M, scene, name="skin"):
    """BUBBLE's blue skin and bow shock (nothing else of that state) round another state's lines. Returns a dict that
    magneto.squeeze() takes."""
    import magneto
    col = e2f.collection(name)
    B = {"state": "BUBBLE", "col": col}
    magneto._bubble(B, scene, col, {})
    for o in [B["earth_lines"], *B["cloud_sheets"], B["cloud"]]:
        bpy.data.objects.remove(o)
    return B


def bubble_level(B, pts):
    """The skin's brightness as shares of what it was built with."""
    for m in B["bubble_mats"]:
        full = m.node_tree.nodes["level"].outputs[0].default_value
        seq.val_keys(m, "level", [(f, v * full) for f, v in pts])


def scene_earth_field(scene):
    import magneto
    s = S(20)
    M = magneto.build_magneto("BUBBLE")
    magneto.field_arrow(M, M["col"], M["cloud"], (1.0, 14.0, 0.0), size=21.0)       # BUBBLE has no arrow of its own
    magneto.cloud_keys(M, x=[(s.a, 57.0), (s.b, 40.0)], wrap=[(s.a, 0.0), (s.b, 0.10)])
    for fc in seq.fcurves(M["cloud"]):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    magneto.shake(M, [(s.a, 0.05), (s.b, 0.22)])
    magneto.squeeze(M, [(s.a, 0.0), (s.b, 0.06)])
    # it swings, hesitates, swings back past north, never settling
    turn_keys(M, [(s.a, 0.30), (s.a + 20, 1.12), (s.a + 36, 0.92), (s.a + 60, -0.28), (s.a + 74, 0.02), (s.a + 98, 0.86), (s.b, A20 / math.pi)])
    cam = seq.Cam(scene, "cam_20", lens=35, clip=magneto.CLIP).cut(s.a)
    cam.drift(s.a, s.last, pose(magneto.mag(4, 0, -6), 70, 134, 32, lens=35), pose(magneto.mag(8, 0, -5), 58, 112, 17, lens=35))
    seq.labels(cam, s.last, words(s.text, "WHICH WAY DOES", "ITS FIELD POINT?"), [W("which", s.a) - 3, W("field", s.a) - 3], x=0.80, y=0.405, size=SZ, small=1.0, gap=1.18, align="RIGHT", follow=True, edge=0.05, near=0.55, name="which")


def scene_earth_field_south(scene):
    import magneto
    s = S(21)
    M = magneto.build_magneto("SOUTH")
    B = add_bubble(M, scene)
    f_set, f_hit = W("south", s.a) + 12, W("locks", s.a)
    f_pour = W("pours", s.a)
    turn_keys(M, [(s.a, A20 / math.pi), (f_set - 3, 1.10), (f_set + 4, 0.97), (f_set + 10, 1.0)])
    magneto.cloud_keys(M, x=[(s.a, 40.0), (f_hit, 33.0), (f_hit + 9, 23.0), (s.b, 21.0)], wrap=[(s.a, 0.10), (f_hit, 0.15), (f_hit + 26, 0.75)], level=[(s.a, 1.0), (f_hit + 9, 1.2), (f_hit + 40, 0.7)])
    h = M["arrow"].parent                                             # the arrow comes in with the front
    seq.keys(h, "location", [(s.a, (41.0, 14.0, 2.5)), (f_hit, (37.0, 14.0, 2.5)), (f_hit + 12, (33.0, 14.0, 2.5)), (s.b, (32.0, 14.0, 2.5))])
    M["arrow"].scale = (1.35,) * 3
    magneto.squeeze(B, [(s.a, 0.06), (f_hit - 1, 0.08), (f_hit + 9, 0.85), (f_hit + 26, 0.60), (s.b, 0.62)], [(f_hit, 0.0), (f_hit + 60, 1.0)])
    bubble_level(B, [(s.a, 1.0), (f_hit + 12, 1.0), (f_hit + 44, 0.22), (s.b, 0.16)])
    magneto.shake(M, [(s.a, 0.22), (f_hit, 0.22), (f_hit + 8, 1.0), (s.b, 0.4)])
    f_c = f_hit + 6
    for f, v in ((s.a, 0.0), (f_c, 0.0), (f_c + 30, 1.0)):
        magneto.connect(M, v, f)
    for f, v in ((s.a, 0.0), (f_c + 15, 0.0), (f_pour + 8, 1.0), (s.b, 1.0)):
        magneto.pour(M, v, f)
    cam = seq.Cam(scene, "cam_21", lens=35, clip=magneto.CLIP).cut(s.a)
    cam.path([(s.a, pose(magneto.mag(17, 0, -3), 44, 86, 6, lens=35)), (f_hit + 4, pose(magneto.mag(14, 0, -3), 48, 82, 8, lens=35)), (s.last, pose(magneto.mag(6, 0, -4), 64, 86, 22, lens=35))])
    a, b = words(s.text, "SOUTH:", "IT CONNECTS")
    seq.labels(cam, s.last, [a, b], [s.a + 2, f_hit], x=0.80, y=0.400, size=0.096, small=1.0, gap=1.18, align="RIGHT", follow=True, edge=0.05, near=0.55, name="south")


def scene_earth_field_north(scene):
    import magneto
    s = S(22)
    M = magneto.build_magneto("NORTH")
    B = add_bubble(M, scene)
    magneto.slide(M, s.a - 26, s.b + 26)
    f_set = W("north", s.a) + 12
    turn_keys(M, [(s.a, A20 / math.pi), (f_set - 2, -0.10), (f_set + 5, 0.03), (f_set + 11, 0.0)])
    M["arrow"].scale = (1.35,) * 3
    magneto.cloud_keys(M, x=[(s.a, 38.0), (s.b, 22.0)], wrap=[(s.a, 0.10), (f_set, 0.25), (s.b - 10, 1.0)], level=[(s.a, 1.0), (s.b, 0.8)])
    seq.keys(M["arrow"].parent, "location", [(s.a, (40.0, 14.0, 0.0)), (s.b, (34.0, 14.0, 0.0))])
    magneto.squeeze(B, [(s.a, 0.06), (s.b, 0.18)])
    seq.val_keys(M["cloud_line_mat"], "level", [(s.a, 0.32)])
    bubble_level(B, [(s.a, 1.0), (s.b, 0.8)])
    cam = seq.Cam(scene, "cam_22", lens=35, clip=magneto.CLIP).cut(s.a)
    cam.drift(s.a, s.last, pose(magneto.mag(6, 0, -5), 74, 104, 52, lens=35), pose(magneto.mag(3, 0, -5), 64, 100, 36, lens=35))
    a, b, c = words(s.text, "NORTH:", "MOST OF IT", "SLIDES PAST")
    seq.labels(cam, s.last, [a, b, c], [s.a + 2, W("most", s.a), W("slides", s.a)], x=0.80, y=0.405, size=0.0895, small=1.0, gap=1.18, align="RIGHT", follow=True, edge=0.05, near=0.55, name="north")


# ============================================================================= the scenes

SCENES = [
    seq.Scene("tab_track", (9, 10, 11, 12, 16, 18, 23), scene_tab_track, "TABLE"),
    seq.Scene("tab_icons", (13,), scene_tab_icons, "TABLE"),
    seq.Scene("sun_profile", (14,), scene_sun_profile, "SPACE"),
    seq.Scene("sun_loops", (15,), scene_sun_loops, "SPACE"),
    seq.Scene("tab_telescope", (17,), scene_tab_telescope, "TABLE"),
    seq.Scene("desk_forecast", (19,), scene_desk_forecast, "DESK"),
    seq.Scene("earth_field", (20,), scene_earth_field, "SPACE"),
    seq.Scene("earth_field_south", (21,), scene_earth_field_south, "SPACE"),
    seq.Scene("earth_field_north", (22,), scene_earth_field_north, "SPACE"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
