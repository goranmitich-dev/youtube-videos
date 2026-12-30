"""Titan (video 15, photoreal remake), chapter 1 "A bang on the way up": shots 1-10, video frames 0-1109.

Frames here are chapter-local (the chapter starts at video frame 0; see seq.py). Seven scenes, one .blend each:
  sea_up        SEA DEEP_UP, the sub climbs past the camera toward the light        shot 1 (showpiece)
  tank_bang     TABLE, the water column: the bang, the last dive, the outline       shots 2, 6, 7 (7 is a still)
  lab_sensors   LAB SENSORS, the bare hull, its sensors light up along it           shot 3
  desk_plot     DESK, the printout draws itself; then the quote card slides over    shots 4, 5
  sea_blue      SEA BLUE, a slow close orbit of the whole sub                       shot 8 (showpiece)
  desk_years    DESK, five documents land on a timeline and turn over               shot 9
  sea_title     SEA DESCENT, empty dark water (the 2D title card goes over it)      shot 10

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch01.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch01 --stills --jobs 1              # stills at every shot's key frames
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch01 --stills --shot 8 --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. In the LAB and at SEA they are crisp letters
that ride with the camera; at the DESK they are paper slips, on the TABLE cards clipped to the depth rule. The quote of
shot 5 is the set's own card (papers.quote_dive), which prints it in sentence case with its source line.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(1)
S = CH.shot
W = CH.W


# ============================================================================= helpers


def smooth(t, a=0.0, b=1.0):
    """Smoothstep from 0 at a to 1 at b."""
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mix(p, q, k):
    return tuple(a + (b - a) * k for a, b in zip(p, q))


def fly(cam, a, b, fn, step=3):
    """A camera flown by a function: fn(t) -> (where it stands, what it looks at, lens), t = 0..1 over frames a..b.
    Unlike Cam.path() it is already moving on its first frame and still moving on its last."""
    fs = list(range(a, b + 1, step))
    if fs[-1] != b:
        fs.append(b)
    for f in fs:
        at, aim, lens = fn((f - a) / (b - a))
        cam.key(f, seq.look(at, aim, lens=lens))
    for idb in cam._ids():
        for fc in seq.fcurves(idb):
            for k in fc.keyframe_points:
                k.handle_left_type = k.handle_right_type = "AUTO"
            fc.update()


def turn_props(sub, a, b, speed):
    """The four propellers turn steadily (degrees a frame)."""
    for i, p in enumerate(sub["props"]):
        seq.keys(p, "rotation_euler", [(a, 0.0), (b, math.radians(speed * (b - a) * (1 if i % 2 else -1)))], linear=True, index=0)


# ============================================================================= sea_up: shot 1


WRECK_LIGHT = 26000.0        # watts on the old ship's bow far below


def scene_sea_up(scene):
    import sea
    st = sea.build_sea("DEEP_UP")
    sub = st["sub"]
    s = S(1)
    climb = Vector((0.85, 0.0, 0.53))
    p0, travel = Vector((-3.2, 0.0, -2.0)), 6.8                 # meters in 5.4 s

    def at(t):
        return p0 + climb * (travel * t)

    seq.keys(sub["root"], "location", [(s.a, tuple(at(0))), (s.last, tuple(at(1)))], linear=True)
    turn_props(sub, s.a, s.last, 19.0)
    # the old ship is turned a little more toward the camera than the set has it: the prow with its railing, the fallen
    # mast and the stepped house all show beside the sub
    st["bow"]["root"].rotation_euler = (0, 0, math.radians(-50))
    # the wreck is a presence here, not a shadow: a wide cool light over its deck and one raking its near side
    e2f.area_light("wreck_top", (14.0, 30.0, -6.0), (4.0, 46.0, -22.0), (16, 16), WRECK_LIGHT, (0.34, 0.74, 1.0), st["col"])
    e2f.area_light("wreck_side", (22.0, 16.0, -17.0), (4.0, 44.0, -21.0), (10, 6), WRECK_LIGHT * 0.45, (0.28, 0.66, 1.0), st["col"])

    # The camera begins beside the sub, a little above it, so the old bow shows far below; it is carried up with the
    # sub for a while, sinks back under it and tilts up, and the sub passes on toward the light.
    def view(t):
        # (the owner, 2026-12-30: keep the wreck in frame longer. The camera stays level with the sub for most of the
        # shot and only sinks and tilts up over the last part, and not as far.)
        k = smooth(t, 0.60, 1.0)
        off = Vector(mix((5.2, -7.0, 0.5), (3.6, -5.4, -3.6), k))
        aim = Vector(mix((1.6, 0.0, -1.3), (-0.5, 0.0, 0.1), smooth(t, 0.58, 0.98)))
        return at(t) + off, at(t) + aim, 23.0

    cam = seq.Cam(scene, "cam_1", lens=23, clip=sea.CLIP).cut(s.a)
    fly(cam, s.a, s.last, view)
    head, rest = s.text.split(" · ")
    up, frm = rest.split(" FROM ")                             # two short lines: one long line ran into the sub's lamps
    f_on = W("on", s.a + 30)
    seq.labels(cam, s.a, [head, up, "FROM " + frm], [W("July") - 3, f_on, f_on + 5], x=-0.80, y=0.385, size=0.085, small=0.62, depth=3.0, gap=1.35, col=st["col"],
               align="LEFT", follow=True, edge=0.05, name="climb")


# ============================================================================= tank_bang: shots 2, 6, 7


def rule_card(C, z, text, name, size=0.021, w=None):
    """A paper card clipped to the left edge of the depth rule at height z. It points at no depth: these are words,
    not measurements (tank.marker's pointer would say otherwise). Returns its root."""
    import table_models as tm
    import tank
    m = tm.mats()
    col = C["col"]
    body = text.replace(" · ", "\n")
    rows = body.count("\n") + 1
    w = w or 0.60 * size * max(len(q) for q in body.split("\n")) + 0.030
    h = 0.020 + rows * size * 1.12
    edge = tank.RULE_X - tank.RULE_W / 2
    r = tm.root_at(name, (edge, tank.RULE_Y, z), 0.0, col, C["root"])
    tm.rod(name + "_arm", (-0.024, 0.002, 0), (0, 0.002, 0), 0.0016, col, m["brass"], r, 8)
    tm.P(e2f.box(name + "_clamp", (0.009, 0.013, 0.015), (0, 0.0015, 0), col, m["brass"], bevel=0.0015), r)
    tm.P(e2f.box(name + "_clip", (0.008, 0.005, 0.014), (-0.024, 0.0008, 0), col, m["brass"], bevel=0.001), r)
    tm.tag(col, body, (-0.022 - w / 2, -0.001, -h / 2), w, h, "white_paper", 0.0, 0.0, r, name + "_tag", size, hole=False)
    return r


def scene_tank_bang(scene):
    import table
    import tank
    table.build_table(**tank.ROOM)
    col = e2f.collection("tank")
    C = tank.column(col)
    cx, cy = tank.COLUMN_AT[0], tank.COLUMN_AT[1]
    fy = cy - 0.06
    bpy.data.objects["tank_bowlight"].data.energy *= 3.0        # the small wreck on the floor should be seen well
    clip = (0.02, 60.0)

    # ---- shot 2: the sub climbs its line; on "bang" one thin ring opens round it and fades
    s = S(2)
    bang = W("bang", s.a)
    d0, d1 = 1500, 1080
    d_at = lambda f: d0 + (d1 - d0) * (f - s.a) / (s.last - s.a)  # noqa: E731
    tank.set_sub(C, d0, s.a)
    tank.set_sub(C, d1, s.last)
    for idb in (C["sub"]["root"], C["line"], C["ring"]):
        seq.set_linear(idb, {s.a})
    for f, a, k in ((s.a, 0.0, 0.25), (bang - 1, 0.0, 0.25), (bang + 3, 1.0, 0.45), (bang + 14, 0.8, 0.80), (s.last - 1, 0.0, 0.98)):
        tank.set_ring(C, a, k, f)
    z_mid = tank.z_of(d_at(bang))
    c2 = rule_card(C, z_mid + 0.052, s.text.replace(": ", ":\n"), "card_bang", 0.025)
    seq.only([c2], W("heard", s.a) - 6, s.b)
    end = Vector(c2.location)
    seq.keys(c2, "location", [(W("heard", s.a) - 6, tuple(end + Vector((-0.45, 0, 0)))), (W("heard", s.a) + 8, tuple(end))])
    seq.shot_cam(scene, s, pose((cx - 0.158, fy, z_mid - 0.045), 97, 0.99, 0.10, lens=50, fstop=2.8), pose((cx - 0.158, fy, z_mid - 0.022), 91, 0.90, 0.07), clip=clip)

    # ---- shot 6: the July track fades back; the sub starts down from the ship beside it, and the camera goes with it
    s = S(6)
    b = s.beats[0]
    july = tank.track(col, C, 3840, -0.040, dashed=True, color=(0.75, 0.85, 0.95), name="july")
    seq.only([july["root"]], s.a, s.b)
    tank.set_track(july, alpha=1.0, frame=s.a)
    tank.set_track(july, alpha=0.35, frame=W("later", s.a) + 6)
    tank.set_track(july, alpha=0.0, frame=s.last - 8)
    tank.set_sub(C, 60, s.a)
    tank.set_sub(C, 150, W("later", s.a) + 7)
    tank.set_sub(C, 3150, s.last)
    s7 = S(7)
    f_fail = W("failed", s7.a)
    tank.set_sub(C, 3190, s7.a)
    tank.set_sub(C, 3350, f_fail)
    ca = rule_card(C, tank.z_of(330), s.text, "card_months", 0.032)
    seq.only([ca], s.a, s.b)
    seq.slide(ca, s.a, s.a + 14, (-0.55, 0, 0))
    cb = rule_card(C, tank.z_of(2560), b.text, "card_june", 0.031)
    seq.only([cb], b.f - 6, s.b)
    seq.slide(cb, b.f - 6, b.f + 12, (-0.60, 0, 0))
    cam = seq.Cam(scene, "cam_6", lens=50, fstop=2.8, clip=clip).cut(s.a)
    cam.path([
        (s.a, pose((cx - 0.170, fy, 0.985), 95, 1.22, 0.14, lens=50, fstop=2.8)),
        (W("later", s.a) + 7, pose((cx - 0.170, fy, 0.965), 94, 1.17, 0.13, lens=50, fstop=2.8)),
        (s.last, pose((cx - 0.165, fy, 0.365), 90, 1.12, 0.12, lens=50, fstop=2.8)),
    ])

    # ---- shot 7: the solid sub gives way to its thin outline, and the picture holds (a still camera)
    s = s7
    tank.set_outline(C, 0.0, 0)
    tank.set_outline(C, 0.0, f_fail)
    tank.set_outline(C, 1.0, f_fail + 20)
    for i, (text, f) in enumerate(((s.text, W("hull", s.a)), (s.beats[0].text, s.beats[0].f))):
        c = rule_card(C, tank.z_of(3350) + 0.075 - 0.070 * i, text, f"card_hull_{i}", 0.024, w=0.248)
        seq.only([c], f, s.b)
        seq.appear(c, f, 9)
        seq.only([c], f, s.b)
    p = pose((cx - 0.165, fy, tank.z_of(3350) - 0.045), 92, 0.96, 0.08, lens=50, fstop=2.8)
    seq.shot_cam(scene, s, p, p, clip=clip)


# ============================================================================= lab_sensors: shot 3


def dim_screen(mat, k):
    """Turn a wall screen down to the share k of its light."""
    nt = mat.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    dark, m = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader")
    dark.inputs["Color"].default_value = (0.004, 0.006, 0.007, 1.0)
    m.inputs[0].default_value = k
    nt.links.new(dark.outputs[0], m.inputs[1])
    nt.links.new(src, m.inputs[2])
    nt.links.new(m.outputs[0], out.inputs["Surface"])


def scene_lab_sensors(scene):
    import hull
    import lab
    L = lab.build_lab("SENSORS")
    M = L["M"]
    s = S(3)
    # nothing written in the picture but the shot's own words: the rack's counter is off, and the wall plots behind the words are dimmed
    for o in L["rack"]["digits"], bpy.data.objects.get(L["rack"]["name"] + "_hits"):
        if o:
            o.hide_render = o.hide_viewport = True
    dim_screen(M["scr_plot_g"], 0.03)
    # the sensors light up one after another from the front of the hull to the back, each with a short flare
    f0, f1 = W("sensors", s.a) - 6, W("hull", s.a) - 4
    spots = [(x, f"h_ac_{i + 1}") for i, x in enumerate(x for _ in hull.AC_TH for x in hull.AC_X)]
    spots += [(x, f"h_sg_{i + 1}") for i, x in enumerate(x for _ in hull.SG_TH for x in hull.SG_X)]
    spots.sort(key=lambda q: (-q[0], q[1]))
    for i, (_, key) in enumerate(spots):
        f = round(f0 + (f1 - f0) * i / (len(spots) - 1))
        seq.val_keys(M[key], "glow", [(s.a, 0.0), (f, 0.0), (f + 3, 2.2), (f + 13, 1.0)])
    cam = seq.shot_cam(scene, s, pose((0.10, 0.0, 1.50), 82, 6.0, 0.70, lens=45, fstop=8.0), pose((0.22, 0.0, 1.52), 65, 5.15, 0.80))
    words = s.text.split(" TO ", 1)
    lines = [words[0], "TO " + words[1]]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.a, lines, [W("sensors", s.a), W("listen", s.a) - 6], x=0.0, y=0.405, size=0.066, small=0.92, depth=3.7, gap=1.3, col=L["col"],
               follow=True, edge=0.05, name="sensors")


# ============================================================================= desk_plot: shots 4, 5


def slip_in(slip, a, b, f, off, dur=12):
    """A paper slip slides into its place from `off` away at frame f; it belongs to frames a..b-1."""
    seq.only([slip.root], a, b)
    seq.slide(slip.root, f, f + dur, off)
    if b < CH.frames:
        seq.cut_off(slip.root, b)


def scene_desk_plot(scene):
    import desk
    import desk_props as dp
    import papers as pp
    D = desk.build_desk(None, dressing="back", mug_at=(0.26, 0.12))
    z = D["top"]
    clip = (0.03, 60.0)
    p = pp.printout("time", name="pl").at(0.0, -0.12, z + 0.0004, -2)

    # ---- shot 4: both pens run together; on "jumped" the strain steps up and the sound bursts
    s = S(4)
    jump = W("jumped", s.a)
    f0 = s.a - 14                                              # the pens are already moving at the cut
    before, after = p["strain_parts"]
    pp.key_draw(before, f0, jump)
    pp.key_show(after, jump)
    seq.keys(after.data, "bevel_factor_end", [(jump - 1, 0.0), (jump + 3, 0.20), (s.last - 3, 1.0)], linear=True)     # up at once, then on
    snd = p["sound"]
    pp.key_show(snd, f0)
    seq.keys(snd.data, "bevel_factor_end", [(f0, 0.0), (jump, 0.62), (s.last - 3, 1.0)], linear=True)
    seq.set_linear(before.data)
    pp.key_show(p["burst"], jump, 1)
    a = dp.paper_slip(s.text, size=0.0185, name="slip_jump").at(0.012, 0.022, z + 0.0016, 1.5)
    slip_in(a, s.a, s.b, W("readings", s.a) - 6, (0.50, 0.03, 0.0))
    seq.shot_cam(scene, s, pose(*pp.view_of((-0.005, -0.108, z), 0.49, 62, 94)[:4], lens=55, fstop=5.6),
                 pose(*pp.view_of((0.006, -0.104, z), 0.43, 60, 88)[:4]), clip=clip)

    # ---- shot 5: the same printout, wider; the quote card slides over it
    s = S(5)
    b = s.beats[0]
    a = dp.paper_slip(s.text, size=0.0205, name="slip_ceo").at(-0.005, 0.024, z + 0.0016, -1.0)
    slip_in(a, s.a, s.b, W("CEO", s.a) - 4, (-0.60, 0.03, 0.0), 14)
    q = pp.quote_dive().at(0.028, -0.104, z + 0.0032, 3)
    seq.only([q.root], b.f - 8, CH.frames)
    seq.slide(q.root, b.f - 8, b.f + 12, (0.52, -0.05, 0.0))
    seq.shot_cam(scene, s, pose(*pp.view_of((-0.005, -0.108, z), 0.55, 56, 86)[:4], lens=55, fstop=5.6),
                 pose(*pp.view_of((0.006, -0.106, z), 0.42, 61, 92)[:4]), clip=clip)


# ============================================================================= sea_blue: shot 8


def scene_sea_blue(scene):
    import sea
    st = sea.build_sea("BLUE")
    sub = st["sub"]
    s = S(8)
    b = s.beats[0]
    # it hangs there: a few centimeters of drift, the propellers barely turning
    seq.keys(sub["root"], "location", [(s.a - 10, (0, 0, -0.05)), (s.a + 70, (0.05, 0, 0.05)), (s.b + 10, (0.08, 0, -0.03))])
    seq.keys(sub["root"], "rotation_euler", [(s.a - 10, (0, math.radians(-0.6), 0)), (s.b + 10, (math.radians(0.8), math.radians(0.8), 0))])
    turn_props(sub, s.a, s.last, 2.5)

    def view(t):
        k = 0.75 * t + 0.25 * smooth(t)
        az, dist = math.radians(100 + (52 - 100) * k), 11.4 + (8.7 - 11.4) * k
        aim = mix((-1.2, 0.0, 0.18), (-0.45, 0.0, 0.12), k)
        return (aim[0] + dist * math.cos(az), aim[1] - dist * math.sin(az), 0.5 - 2.0 * k), aim, 35.0

    cam = seq.Cam(scene, "cam_8", lens=35, clip=sea.CLIP).cut(s.a)
    fly(cam, s.a, s.last, view)
    lab = dict(depth=3.0, col=st["col"], follow=True, edge=0.05)
    seq.labels(cam, s.a, s.text, W("called", s.a), x=0.0, y=0.405, size=0.080, name="titan", **lab)
    seq.labels(cam, s.a, b.text, W("wasn't", s.a) - 2, x=0.0, y=0.315, size=0.060, name="warning", **lab)


# ============================================================================= desk_years: shot 9

DOCS = ((2016, "REPORT"), (2018, "LETTER"), (2019, "REPORT"), (2020, "REPORT"), (2022, "DATA FILE"))


def scene_desk_years(scene):
    import desk
    import desk_props as dp
    import papers as pp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.36, 0.16))
    z = D["top"]
    s = S(9)
    b = s.beats[0]
    st = dp.timeline_strip([(0.10 + 0.20 * i, str(y)) for i, (y, _) in enumerate(DOCS)], length=0.70, roll=False, size=0.021)
    st.at(0.0, -0.205, z + 0.0004)
    f0, gap = s.a - 6, 9
    for k, i in enumerate(reversed(range(len(DOCS)))):         # the newest first
        yr, kind = DOCS[i]
        turn = (-4, 3, -2, 4, -3)[i]
        d = pp.mini_doc(yr, kind).at(st["x_of"](0.10 + 0.20 * i), -0.088, z + 0.0006, turn)
        d.root.scale = (1.13, 1.13, 1.13)
        f = f0 + k * gap
        home = Vector(d.root.location)
        e2f.visible(d.root, f, None)
        seq.keys(d.root, "location", [(f, tuple(home + Vector((0.05, 0.46, 0.16)))), (f + 11, tuple(home))])
        seq.keys(d.root, "rotation_euler", [(f, math.radians(turn - 22)), (f + 11, math.radians(turn))], index=2)
        g = b.f + 2 + k * 9
        pp.key_flip(d, g, g + 14)
    g = W("almost", s.a) - 8                                   # the first slip leaves as the second comes in
    a = dp.paper_slip(s.text, size=0.0275, name="slip_years").at(0.0, 0.040, z + 0.0008, 0.8)
    slip_in(a, s.a, CH.frames, W("warnings", s.a) - 6, (-0.85, 0.0, 0.0), 13)
    seq.keys(a.root, "location", [(g, tuple(a.root.location)), (g + 13, (-0.90, 0.040, z + 0.0008))])
    a = dp.paper_slip(b.text, size=0.0275, name="slip_writing").at(0.004, 0.040, z + 0.0024, -0.8)
    slip_in(a, s.a, CH.frames, W("almost", s.a) - 6, (0.85, 0.0, 0.0), 13)
    seq.shot_cam(scene, s, pose(*pp.view_of((0.015, -0.128, z), 0.74, 62, 87)[:4], lens=55, fstop=5.6),
                 pose(*pp.view_of((0.0, -0.124, z), 0.67, 60, 93)[:4]), clip=(0.03, 60.0))


# ============================================================================= sea_title: shot 10


def scene_sea_title(scene):
    import sea
    st = sea.build_sea("DESCENT")
    st["sea"].hide_render = True                               # the surface is far above and out of the picture
    s = S(10)
    at = lambda zz: seq.look((17.0, -30.0, zz), (-11.0, 0.0, zz + 2.0), lens=24)  # noqa: E731
    cam = seq.Cam(scene, "cam_10", lens=24, clip=sea.CLIP).cut(s.a)
    cam.drift(s.a, s.last, at(-20.0), at(-23.5))
    sea.key_depth(st, cam.rig.cam, s.a, s.last)


SCENES = [
    seq.Scene("sea_up", (1,), scene_sea_up, "SEA"),
    seq.Scene("tank_bang", (2, 6, 7), scene_tank_bang, "TABLE"),
    seq.Scene("lab_sensors", (3,), scene_lab_sensors, "LAB"),
    seq.Scene("desk_plot", (4, 5), scene_desk_plot, "DESK"),
    seq.Scene("sea_blue", (8,), scene_sea_blue, "SEA"),
    seq.Scene("desk_years", (9,), scene_desk_years, "DESK"),
    seq.Scene("sea_title", (10,), scene_sea_title, "SEA"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
