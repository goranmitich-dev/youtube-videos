"""737 MAX (video 14, photoreal remake), chapter 11, part b: shots 141-149, chapter-local frames 1084-3369 (see seq.py).

Scenes, one .blend each:
  b_timer    BENCH, the stopwatch runs to three seconds beside the captain's cap                      shot 141
  b_blank    DESK, the cap beside a manual open on blank pages                                         shot 142
  b_chart    DESK, the troubleshooting chart with one box missing; the cap and the wrench arrive       shots 143, 144
  b_signed   DESK, the checklist signed twice; two blank nameplates and the question card              shots 145, 146
  b_two      AIRPORT, two white MAXes on a dawn apron; one move in to the vane and the hand outline    shot 147 (showpiece)
  b_sea      AIRCRAFT, the empty dawn sea under the two cards, the light growing for 42 seconds        shots 148, 149 (one move)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch11.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch11 --stills --scene b_two --jobs 1

On-screen words are the timeline's strings through words.say (ink on the desk); the question of shot 146 is printed
on its card. The symptom numbers (3, 4, 5) lead the line of their shot's beat.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import words  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(11)
S = CH.shot
W = CH.W


def view(mod, state, name):
    """A set module's VIEWS entry as a seq pose."""
    v = next(x for x in mod.VIEWS[state] if x[0] == name)
    return pose(v[1], v[2], v[3], v[4], lens=v[5], fstop=v[6])


def numbered(s):
    """A symptom shot's words: its number (the shot's text) leads the beat's line."""
    return [s.text] + s.beats[0].text.split(" · ")


INK = dict(ink=True, edge=0.05)


# ============================================================================= b_timer: shot 141


def scene_b_timer(scene):
    import maxbench as mb
    s = S(141)
    B = mb.build_bench("WATCH", scene)
    mb.key_slide(B["robot"], s.a - 2, s.a - 1, "out")          # the cap has the place to itself
    go = s.beats[0].f
    mb.key_watch(B["watch"], go)
    v = view(mb, "WATCH", "cap")
    p0 = nudge(v, push=-0.26, orbit=-7, pan=(-0.025, 0, 0.040))
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.09, orbit=11))
    words.say(cam, s.a, numbered(s), [go, go, W("three-second", s.a)], hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= b_blank: shot 142


def scene_b_blank(scene):
    import maxpapers as mp
    s = S(142)
    mp.build_papers("BLANK", scene)
    v = view(mp, "BLANK", "main")
    p0 = nudge(v, push=-0.20, orbit=6, pan=(0, 0.055, 0))
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.09, orbit=-10))
    words.say(cam, s.a, s.text, W("failure", s.a), hide=s.b, cut=True, **INK)
    words.check(scene)


# ============================================================================= b_chart: shots 143, 144


def scene_b_chart(scene):
    import bpy
    import maxdocs as md
    import maxpapers as mp
    import papers as pp
    s, t = S(143), S(144)
    P = md.build_docs("FLOW", scene)
    v = view(md, "FLOW", "chart")
    p0 = nudge(v, push=-0.14, orbit=-4, pan=(-0.085, 0.045, 0))
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.09, orbit=5, pan=(0.03, 0, 0)))
    at = s.beats[0].f
    words.say(cam, s.a, numbered(s), at, hide=s.b, cut=True, **INK)

    # 144: the cap, then the wrench, are set down beside the missing box
    bpy.context.view_layer.update()                             # the spots have just been placed
    spot = P["cap_spot"].matrix_world.translation
    c = mp.cap("b_cap")
    c.at(spot.x + 0.070, spot.y + 0.070, P["D"]["top"] + 0.0004, -20)
    P["wrench"].at(spot.x + 0.045, spot.y - 0.155, P["D"]["top"] + 0.0005, turn=24)      # clear of the cap and of the page
    pilots, mechanics = W("pilots", t.a), W("mechanics", t.a)
    pp.key_drop(c.root, pilots - 2, height=0.08, dur=12)
    md.key_flow(P, mechanics + 4)
    q0 = pose((0.040, -0.035, v["target"][2]), 79, 1.12, 1.17, v["lens"], v["fstop"])        # lower and wider than 143
    cam = seq.shot_cam(scene, t, q0, nudge(q0, push=0.07, orbit=9, pan=(-0.01, 0, 0)))
    words.say(cam, t.a, t.text, [pilots - 4, mechanics - 4], hide=t.b, cut=True, **INK)
    words.check(scene)


# ============================================================================= b_signed: shots 145, 146


def scene_b_signed(scene):
    import maxdocs as md
    s, t = S(145), S(146)
    P = md.build_docs("SIGNED", scene, question=t.text)
    v = view(md, "SIGNED", "checklist")
    p0 = nudge(v, push=-0.18, orbit=5, pan=(0, 0.020, 0))
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.07, orbit=-7))
    md.key_sign(P, 0, s.a + 2, s.a + 20)
    second = W("trusted", s.a)
    md.key_sign(P, 1, second, second + 20)
    words.say(cam, s.a, numbered(s), s.beats[0].f, hide=s.b, cut=True, **INK)

    # each shot has the desk to itself: the nameplates stand just outside 145's picture, the pen in the corner of 146's
    import bpy
    seq.only([n.root for n in P["nameplates"]], t.a, t.b)
    seq.only([o for o in bpy.data.objects if o.name == "md_pen_s"], s.a, s.b)
    card = P["question"].root                                   # a larger card than the set's: its words carry the shot
    card.scale = (1.3, 1.3, 1.0)
    card.location.y -= 0.010

    # 146, one eased move: along the first nameplate, back until its twin stands beside it, then down to the card
    ask = W("what", t.a)
    md.key_question(P, ask)
    bpy.context.view_layer.update()
    a = next(n.root.matrix_world.translation for n in P["nameplates"])
    w = view(md, "SIGNED", "plates")
    cam = seq.Cam(scene, "cam_146", lens=w["lens"], fstop=w["fstop"]).cut(t.a)
    cam.path([
        (t.a, nudge(w, push=0.42, orbit=14, pan=(a.x - w["target"][0], 0.03, 0))),
        (W("review", t.a) + 10, nudge(w, push=0.02, orbit=4, pan=(0, 0.02, 0))),
        (ask, nudge(w, push=0.08, orbit=-1)),
        (t.last, nudge(w, push=0.23, orbit=-4, pan=(0, -0.040, 0))),
    ])
    words.check(scene)


# ============================================================================= b_two: shot 147, the showpiece


def _ramp(x, a, b):
    u = max(0.0, min(1.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def fly_in(cam, s, p0, p1, ramps, idle=0.0014):
    """An unbroken move from p0 to p1 whose picture grows at an even, eased rate (a plain eased move would rush at its
    end, where the distance is small). ramps = (starts, full speed, slows, arrives), frames after s.a; before and
    after them the picture grows by `idle` a frame. Both poses need the same lens."""
    u0, u1, d0, d1 = ramps
    n = s.last - s.a
    bump = [_ramp(i, u0, u1) * (1 - _ramp(i, d0, d1)) for i in range(n)]
    total = math.log(p0["dist"] / p1["dist"])
    peak = (total - idle * n) / sum(bump)
    grown = [0.0]
    for x in bump:
        grown.append(grown[-1] + idle + peak * x)
    print(f"fly_in: the picture grows at most {100 * (idle + peak):.1f} % a frame")
    off = [x - y for x, y in zip(p0["target"], p1["target"])]
    for i in range(0, n + 1):
        if i % 3 and i != n:
            continue
        k = grown[i]
        q = _ramp(k, 0.0, total)
        dist = p0["dist"] * math.exp(-k)
        place = (1 - q) * dist / p0["dist"]                     # the goal drifts to the middle of the picture as it grows
        up = q ** 4                                             # it stays low over the apron and rises only at the end
        slope = p0["height"] / p0["dist"] * (1 - up) + p1["height"] / p1["dist"] * up
        cam.key(s.a + i, pose([y + o * place for y, o in zip(p1["target"], off)], p0["az"] + (p1["az"] - p0["az"]) * q, dist, dist * slope,
                              p0["lens"], p0["fstop"]))


def scene_b_two(scene):
    import airport as AP
    import bpy
    import vane
    from mathutils import Vector
    s = S(147)
    st = AP.build_airport("APRON", scene, dawn=True)
    seq.fix_path()
    V = vane.fit(st["jets"][0], "L")
    H = vane.hand(V)
    hand = W("hand", s.a)
    vane.key_hand(H, hand + 2, hand + 36)
    for v in H["root"].data.vertices:                         # a heavier line than in shot 1: it is read from farther off
        v.co += v.normal * 0.0006

    p0 = view(AP, "APRON_DAWN", "two")
    bpy.context.view_layer.update()
    at = V["root"].matrix_world.translation
    lens = p0["lens"]
    dist = 0.80 * lens / seq.SENSOR_H                            # the frame is 0.8 m high at the vane
    p1 = pose((at.x - 0.03, at.y, at.z - 0.055), -44, dist, 0.38 * dist, lens)
    cam = seq.Cam(scene, "cam_147", lens=lens, clip=AP.CLIP).cut(s.a)
    fly_in(cam, s, p0, p1, (52, 96, 160, 202))

    # the morning light draws back from the white skin as the camera arrives, and a small warm light stays on the vane
    near0, near1 = s.a + 112, s.a + 192
    sun = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
    full = sun.data.energy
    seq.keys(sun.data, "energy", [(near0, full), (near1, full * 0.12)])
    li = bpy.data.lights.new("vane_light", "SPOT")
    li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = (1.0, 0.80, 0.55), math.radians(34), 1.0, 0.05
    lamp = bpy.data.objects.new("vane_light", li)
    scene.collection.objects.link(lamp)
    lamp.location = at + Vector((0.55, 1.5, 1.0))
    lamp.rotation_euler = (at + Vector((-0.03, 0, -0.05)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    seq.keys(li, "energy", [(near0, 0.0), (near1, 45.0)])

    people, sensor = s.beats[0], s.beats[1]
    words.say(cam, s.a, s.text, s.a, hide=people.f, edge=0.05)
    words.say(cam, people.f, people.text, people.f, hide=sensor.f + 4, edge=0.05)
    words.say(cam, s.last, sensor.text, W("one", sensor.f), hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= b_sea: shots 148, 149 (cards)


def scene_b_sea(scene):
    import sky
    s, t = S(148), S(149)
    st = sky.build_sky("DAWN_LOW", scene)
    sky.dawn(st, [(s.a, 0.15), (t.last, 0.85)], linear=True)
    p0 = sky.view_pose("DAWN_LOW", "empty")
    cam = seq.Cam(scene, "cam_148", lens=p0["lens"], fstop=p0["fstop"], clip=sky.CLIP).cut(s.a)
    cam.drift(s.a, t.last, p0, nudge(p0, push=0.06))
    seq.hold(scene, s, t)
    words.check(scene)


SCENES = [
    seq.Scene("b_timer", (141,), scene_b_timer, "BENCH"),
    seq.Scene("b_blank", (142,), scene_b_blank, "DESK"),
    seq.Scene("b_chart", (143, 144), scene_b_chart, "DESK"),
    seq.Scene("b_signed", (145, 146), scene_b_signed, "DESK"),
    seq.Scene("b_two", (147,), scene_b_two, "AIRPORT"),
    seq.Scene("b_sea", (148, 149), scene_b_sea, "AIRCRAFT"),
]

if __name__ == "__main__":
    seq.parts_main(11)
