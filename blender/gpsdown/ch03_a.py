"""GPS Down (video 17, photoreal remake), chapter 3 "Day 0: the upload nobody caught", part a: shots 26-36.

Frames are chapter-local (0 = video frame 3796; see seq.py). Nine scenes, one .blend each:
  a_dusk      STATION, the site at dusk, the day bar big across the picture                              shot 26
  a_old       SPACE, the weathered satellite: the RETIRED tag swings on, its rings stop; later close up    shots 27, 32
  a_line      TABLE, the upload line: the strike, the jolt, amber cards; again from the dish's side          shots 28, 33 (showpieces)
  a_chart     BENCH, the strip-chart recorder: the line passes the dashed limit on "grows"                  shot 29
  a_uploads   SPACE, the beam from Colorado to one satellite after another, each turns amber                 shot 30
  a_real16    DESK, the gold REAL card                                                                        shot 31
  a_fifteen   SPACE, 15 of 31 turn amber                                                                      shot 34
  a_counter   BENCH, the time-interval counter: 13 MICROSECONDS, then 0.000013 SECONDS                       shot 35
  a_meeting   BENCH, the meeting room: ONE camera from the wall clock down to the envelope                     shot 36 (showpiece)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch03.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch03 --stills --scene a_line --jobs 1

Built here, not in a set: the quote's paper tag in front of the upload line (shot 33).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(3)
S = CH.shot
W = CH.W
rad = math.radians


def quiet_screens(k):
    """Turn the lab's monitors behind the bench down to `k` of their brightness, so that they do not glitter through the
    mid-air words in front of them."""
    import bpy
    for m in bpy.data.materials:
        if not m.name.startswith(("scr_", "led_", "digit")) or not m.node_tree:
            continue
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type not in ("EMISSION", "BSDF_PRINCIPLED"):
                continue
            sock = n.inputs["Strength" if n.type == "EMISSION" else "Emission Strength"]
            if sock.is_linked:
                mul = nt.nodes.new("ShaderNodeMath")
                mul.operation = "MULTIPLY"
                mul.inputs[1].default_value = k
                nt.links.new(sock.links[0].from_socket, mul.inputs[0])
                nt.links.new(mul.outputs[0], sock)
            else:
                sock.default_value *= k


# ============================================================================= a_dusk: shot 26


def scene_a_dusk(scene):
    import hud
    import station as ST
    ST.build_station("DUSK", scene)
    s = S(26)
    cam = seq.shot_cam(scene, s, ST.view_pose("DUSK", "wide"), push=0.07, orbit=1.5, clip=ST.CLIP)
    bar = hud.daybar(cam, scene, s.a, s.b, 0, tag="SCENARIO", big=(s.b + 30, s.b + 48), pop=False, edge=0.05)
    for fc in seq.fcurves(bar["group"]):                      # clear of the dish
        if fc.data_path == "location" and fc.array_index == 1:
            for k in fc.keyframe_points:
                k.co[1] += 0.12
            fc.update()
    hud.check(scene)


# ============================================================================= a_old: shots 27, 32


def scene_a_old(scene):
    import gpssat
    import hud
    R = gpssat.build_gpssat("OLD", scene)
    sat, sig = R["sat"], R["signal"]
    s, t = S(27), S(32)
    # 27: the tag swings on at "retire", then the rings die away
    tag = W("retire", s.a) - 6
    gpssat.key_tag(sat, tag)
    seq.only(sat["tag"]["parts"], tag, s.b, children=False)
    gpssat.key_signal(sig, s.a - 2, t.b + 2, speed=0.9)
    f0, f1 = W("oldest", t.a), W("twenty-five", t.a) + 12
    gpssat.key_value(sig, "strength", [(s.a, 0.9), (tag + 8, 0.9), (tag + 30, 0.0), (t.a - 1, 0.0), (t.a, 0.8), (f0, 0.8), (f1, 0.0)])
    c1 = seq.shot_cam(scene, s, pose((0.2, 0.0, -0.25), 30, 8.6, 1.5, lens=35), pose((0.35, 0.0, 0.02), 21, 6.7, 1.0), clip=gpssat.CLIP)
    c2 = seq.shot_cam(scene, t, pose((-1.30, 1.80, -0.05), 53, 11.6, 2.2, lens=35), pose((-1.10, 1.70, 0.02), 40, 10.3, 1.6), clip=gpssat.CLIP)
    hud.words(c1, s.a, s.text, W("retire", s.a), hide=s.b, cut=True)
    hud.words(c2, t.a, t.text, [t.a + 4, t.a + 4, W("retired", t.a), W("twenty-five", t.a)], hide=t.b, cut=True, tagline=True,
              align="LEFT", x=0.02, y=0.435, gap=1.45, width=0.43, edge=0.05)
    hud.check(scene)


# ============================================================================= a_line: shots 28, 33

RIDE = 95                 # frames a card takes from inside the box to inside the reader


def quote_tag(text):
    """The Air Force's words on a paper tag that leans in front of the machine: the quote on two lines, its source under it."""
    import gpspapers as gp
    quote, source = text.split('" (')
    quote, source = quote + '"', "(" + source
    k = quote.index("GROUND")
    w, h = 0.56, 0.196
    p = gp.sheet("quote_tag", w, h, "ivory", gp.T_CARD)
    z = gp.T_CARD
    gp.box_frame(p.root, 0, 0, w - 0.018, h - 0.018, z, 0.0016, gp.gold())
    for i, (body, size) in enumerate(((quote[:k].strip(), 0.054), (quote[k:], 0.054), (source, 0.054))):
        gp.T(p.root, body, size, 0.0, 0.040 - 0.058 * i, z + 0.0002, max_w=w - 0.05)
    return p


def scene_a_line(scene):
    import e2f
    import flow
    import hud
    import table
    table.build_table(**flow.ROOM)
    M = flow.machine(e2f.collection("flow"))
    s, t = S(28), S(33)
    trip = W("trips", s.a)
    # 28: a good card is on its way, the row is struck out, the change runs along the tape, the box trips over it
    flow.run(M, s.a - 60, s.b + 40, 0.25)
    flow.set_strike(M, 0.0, s.a)
    flow.strike_row(M, s.a + 7)
    for f, v in ((s.a + 14, 0.0), (trip, 1.0)):
        flow.set_mark(M, v, f)
    flow.jolt(M, trip, 1.3)
    flow.set_bad(M, 2, 0.0, s.a - 50)
    flow.feed(M, 2, [(trip - RIDE, 0.0), (trip, 1.0)])
    out = trip + 10
    for i, f in ((0, out), (1, out + 34)):
        flow.set_bad(M, i, 1.0, f, "CONSTANT")
        flow.feed(M, i, [(f, 0.0), (f + RIDE, 1.0)], belt=i == 0)
    flow.flash(M, out + RIDE - 8)
    x, y, _ = flow.FLOW_AT
    c1 = seq.Cam(scene, "cam_28", lens=50, fstop=5.6).cut(s.a)
    c1.path([
        (s.a, pose((x - 0.37, y, 0.175), 103, 0.92, 0.20)),
        (s.a + 16, pose((x - 0.36, y, 0.175), 102, 0.90, 0.20)),
        (trip - 2, pose((x - 0.19, y, 0.170), 92, 0.88, 0.22)),
        (trip + 16, pose((x - 0.16, y, 0.170), 90, 0.88, 0.22)),
        (s.last, pose((x + 0.20, y, 0.205), 78, 1.12, 0.26)),
    ])
    hud.words(c1, s.a, s.text, trip - 14, hide=s.b, cut=True, ink=True)

    # 33: from the dish's side; the lamp flags, amber cards ride toward us, the quote stands in front
    flow.run(M, t.a - 10, t.b + 10, 0.12)
    for k, f in enumerate(range(t.a, t.b, 14)):
        flow.set_box_lamp(M, "amber" if k % 2 == 0 else "off", f)
        flow.set_box_lamp(M, "amber" if k % 2 == 0 else "off", f + 10)
    for i, f in ((0, t.a - 42), (1, t.a + 24), (2, t.a + 90)):
        flow.set_bad(M, i, 1.0, f, "CONSTANT")
        flow.feed(M, i, [(f, 0.0), (f + 130, 1.0)], belt=False)
    q = quote_tag(t.text.split(" · ")[2])
    q.root.scale = (0.91,) * 3
    q.root.location = (x + 0.185, y - 0.296, 0.077)
    q.root.rotation_euler = (rad(56), 0, rad(-6))
    seq.only([q.root], t.a, t.b)
    seq.slide(q.root, W("software", t.a) - 14, W("software", t.a) + 6, (0.0, -0.75, 0.0))
    c2 = seq.shot_cam(scene, t, pose((x + 0.01, y - 0.10, 0.052), 74, 1.38, 0.60, lens=50, fstop=9.0), pose((x + 0.02, y - 0.10, 0.052), 86, 1.28, 0.58))
    hud.words(c2, t.a, t.text.split(" · ")[:2], [t.a + 4] * 2, hide=t.b, cut=True, ink=True, edge=0.05, tagline=True)
    hud.check(scene)


# ============================================================================= a_chart: shot 29


def scene_a_chart(scene):
    import hud
    import racks
    import racks_parts as rp
    R = racks.build_racks("CHART")
    quiet_screens(0.45)
    s = S(29)
    f_small, f_grow = W("starts", s.a), W("grows", s.a)
    rp.chart_key(R["chart"], [(s.a, 0.0), (s.a + 8, 0.0), (f_small, 0.40), (f_grow, rp.CROSS), (s.last, 0.86)])
    cam = seq.shot_cam(scene, s, pose((0.0, -0.02, 1.33), 97, 2.15, 0.24, lens=42, fstop=5.6), pose((0.02, -0.02, 1.32), 86, 1.90, 0.20))
    hud.words(cam, s.a, s.text, [f_small, f_grow], hide=s.b, cut=True, y=0.41)
    hud.check(scene)


# ============================================================================= a_uploads: shot 30


def scene_a_uploads(scene):
    import hud
    import orbit
    s = S(30)
    C = orbit.build_orbit("GPS", t0=s.a)
    order = [C["up"]] + [i for i in orbit.above(C, s.a) if i != C["up"]]
    arrive = [W("out", s.a) + 2, W("one", s.a), W("then", s.a), W("next", s.a) + 6]
    for i, f in zip(order, arrive):
        orbit.beam(C, i, f - 10, f + 9)
        orbit.pulse(C, i, f)
        orbit.key_state(C, i, f, orbit.AMBER, 6)
    print("UPLOAD ORDER", order[:4], arrive)
    cam = seq.shot_cam(scene, s, orbit.view_pose("GPS", "beam"), orbit=6, push=0.14, clip=orbit.CLIP)
    cam.rig.cam.data.shift_x = -0.10                          # the dark sky on the left is for the words
    hud.words(cam, s.a, s.text, W("uploads", s.a), hide=s.b, cut=True, edge=0.05, align="LEFT", x=-0.82, width=0.32)
    hud.check(scene)


# ============================================================================= a_real16: shot 31


def scene_a_real16(scene):
    import gpspapers as gp
    s = S(31)
    p = gp.build_gpspapers(None, "REALCARD", date=s.text.split(" · ")[1])
    gp.key_slide(p["card"], s.a - 6, s.a + 18, dx=-0.34)
    _, target, az, dist, height, lens, fstop = p["views"][0]
    target = (target[0], target[1] - 0.012, target[2])
    seq.shot_cam(scene, s, pose(target, az + 5, dist, height, lens=lens, fstop=fstop), push=0.13, orbit=-9, clip=(0.03, 60.0))


# ============================================================================= a_fifteen: shot 34


def scene_a_fifteen(scene):
    import hud
    import orbit
    s = S(34)
    C = orbit.build_orbit("GPS", t0=s.a)
    order = orbit.ring_order(C, C["up"])[::2][:15]
    orbit.one_by_one(C, order, s.a + 3, W("hours", s.a) - 2, orbit.AMBER, fade=5)
    cam = seq.shot_cam(scene, s, orbit.view_pose("GPS", "whole"), orbit=8, push=-0.08, clip=orbit.CLIP)
    cam.rig.cam.data.shift_x = -0.17
    hud.words(cam, s.a, s.text, [s.a + 3, s.a + 3, W("satellites", s.a), W("eight", s.a)], hide=s.b, cut=True, align="LEFT", x=-0.82, y=0.22, tagline=True, cap=0.056)
    hud.check(scene)


# ============================================================================= a_counter: shot 35


def scene_a_counter(scene):
    import clocks
    import clocks_parts as cp
    import hud
    s = S(35)
    beat = s.beats[0]
    C = clocks.build_clocks("COUNTER")
    quiet_screens(0.22)
    N = C["counter"]
    f13 = W("thirteen", s.a)
    run = [(s.a + 4 + round((f13 - s.a - 4) * k / 13), str(k)) for k in range(1, 14)]
    cp.text_steps(N["display"], [(s.a, "0")] + run + [(beat.f, "0.000013")])
    cp.unit_steps(N, [(s.a, "MICROSECONDS"), (beat.f, "SECONDS")])
    cam = seq.shot_cam(scene, s, pose((0.0, -0.15, clocks.TOP + 0.115), 103, 1.02, 0.10, lens=45, fstop=8.0), pose((0.0, -0.15, clocks.TOP + 0.110), 80, 0.90, 0.10))
    hud.words(cam, f13, s.text, f13 - 8, hide=beat.f - 1, edge=0.05, cap=0.048, follow=True)
    hud.words(cam, beat.f, beat.text, beat.f, hide=s.b, cut=True, edge=0.05)
    hud.check(scene)


# ============================================================================= a_meeting: shot 36


def scene_a_meeting(scene):
    import rooms
    R = rooms.build_rooms("MEETING", scene)
    s = S(36)
    land = W("email", s.a) + 2
    rooms.key_clock(R, s.a, s.b, tick=48)
    rooms.key_envelope(R, land - 22, land, height=0.95)
    cx, cz = rooms.CLOCK_AT
    ex, ey = rooms.ENV_REST
    cam = seq.Cam(scene, "cam_36", lens=40, fstop=2.8, clip=(0.05, 60.0)).cut(s.a)
    cam.path([
        (s.a, pose((cx + 0.02, rooms.M_BACK, cz - 0.10), 98, 2.10, -0.30, lens=40, fstop=2.8)),
        (s.a + 30, pose((cx + 0.04, rooms.M_BACK, cz - 0.13), 97, 2.30, -0.28, lens=39, fstop=2.8)),
        (s.a + 92, pose((0.0, 0.45, 1.10), 93, 2.75, 0.62, lens=29, fstop=4.0)),
        (s.last, pose((ex, ey + 0.10, 0.86), 91, 1.42, 0.66, lens=32, fstop=4.0)),
    ])


SCENES = [
    seq.Scene("a_dusk", (26,), scene_a_dusk, "STATION"),
    seq.Scene("a_old", (27, 32), scene_a_old, "SPACE"),
    seq.Scene("a_line", (28, 33), scene_a_line, "TABLE"),
    seq.Scene("a_chart", (29,), scene_a_chart, "BENCH"),
    seq.Scene("a_uploads", (30,), scene_a_uploads, "SPACE"),
    seq.Scene("a_real16", (31,), scene_a_real16, "DESK"),
    seq.Scene("a_fifteen", (34,), scene_a_fifteen, "SPACE"),
    seq.Scene("a_counter", (35,), scene_a_counter, "BENCH"),
    seq.Scene("a_meeting", (36,), scene_a_meeting, "BENCH"),
]

if __name__ == "__main__":
    seq.parts_main(3)
