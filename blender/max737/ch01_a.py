"""737 MAX (video 14, photoreal remake), chapter 1 (all of it): shots 1-11, chapter-local frames (see seq.py).

Scenes, one .blend each:
  a_vane     AIRCRAFT  the left vane close up, the hand outline; the camera pulls back to the nose; the air lines   shots 1-2 (showpiece, ONE camera)
  a_climb    AIRCRAFT  the white MAX climbing over the dawn sea, side-on, flying left                               shot 3 (showpiece)
  a_needles  BENCH     two needles from one pivot: SENSOR SAYS, then ACTUAL and the gap                             shot 4
  a_signal   AIRCRAFT  the false reading runs from the vane to the software and on to the tail                      shot 5
  a_trace    BENCH     the chart recorder: red push, gold correction, red again                                     shot 6
  a_map      TABLE     Java Sea, then the slide to Ethiopia: each line stops and turns dashed                       shots 7-8 (ONE camera)
  a_front    AIRCRAFT  the nose from ahead: two ringed vanes, two wires, then only one                              shot 9 (showpiece)
  a_form     DESK      the certification form is stamped                                                            shot 10
  a_title    AIRCRAFT  the airliner small and low, flying away (the title card is drawn over it later)              shot 11

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch01.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch01 --stills --scene a_vane --jobs 1

On-screen words are the timeline's `text` fields through words.say, except APPROVED, which is the stamp's own print.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import words  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(1)
S = CH.shot
W = CH.W
SKY = dict(edge=0.05)                    # bright letters with a dark rim: sky, sea, white paint


def view(mod, state, name):
    """A set module's own view as a pose (for the modules that have no view_pose)."""
    v = next(x for x in mod.VIEWS[state] if x[0] == name)
    return pose(v[1], v[2], v[3], v[4], lens=v[5], fstop=v[6])


def moved(p, **kw):
    """A pose with some of its numbers replaced."""
    return dict(p, **kw)


def bigger_box(B, box, word, shift=(0, 0, 0)):
    """The MCAS box on the aircraft, enlarged so that its capitals reach 40 px: an empty between the box and its parent
    (the box's own scale is keyed by key_box / key_signal_box), and a larger word on its face."""
    import bpy
    o = B["root"]
    e = bpy.data.objects.new(o.name + "_size", None)
    o.users_collection[0].objects.link(e)
    e.parent = o.parent
    e.location = tuple(a + b for a, b in zip(o.location, shift))
    e.scale = (box,) * 3
    o.parent, o.location = e, (0, 0, 0)
    for c in o.children:
        if "_word" in c.name:
            c.scale = (word,) * 3


# ============================================================================= a_vane: shots 1-2, one move


def metal_light(V, col):
    """A soft panel low behind the vane, out of the picture: the mount's steel mirrors the dark sea from shot 1's
    camera, and with the panel it reads as metal. It lights nothing else worth seeing and is off when the nose comes in."""
    import bpy
    import e2f
    bpy.context.view_layer.update()
    at = V["root"].matrix_world.translation
    o = e2f.area_light("vane_glint", (at.x - 0.75, at.y + 0.95, at.z - 1.35), at, (1.8, 1.3), 14.0, (1.0, 0.86, 0.72), col)
    o.visible_camera = False
    return o


def scene_a_vane(scene):
    import jet
    import sky
    import vane
    seq.fix_path()
    s1, s2 = S(1), S(2)
    beat = s2.beats[0]
    K = sky.build_sky("DAWN_SEA", scene)
    J = jet.build_jet("MAX")
    V = vane.fit(J, "L")
    sky.fly(K, J, s1.a, s2.b, sway=0.25)

    H = vane.hand(V)
    vane.key_hand(H, W("size") - 4, W("hand") + 2)
    vane.key_hand_off(H, s2.a + 18, s2.a + 30)
    R = vane.ring(V, r=0.30, width=0.016)
    vane.key_ring(R, s2.a + 30, 1.0, dur=12)
    vane.pulse_ring(R, s2.a + 42, s2.b, period=40)

    F = vane.airflow(J, vanes=[V])
    tilt = W("angle", beat.f)
    vane.run_flow(F, s1.a, s2.b)
    vane.key_flow(F, s1.a, 0)
    vane.key_flow(F, tilt - 6, 0)
    vane.key_flow(F, tilt + 18, 14)
    vane.key_flow_on(F, beat.f - 6, 1.0, dur=12)

    near, left = vane.view_pose("NOSE", "shot1"), vane.view_pose("NOSE", "left")
    near = moved(near, target=(near["target"][0], near["target"][1], near["target"][2] + 0.022))
    t, u = near["target"], left["target"]
    far = moved(left, target=(u[0] + 0.45, u[1], u[2] + 0.22), dist=12.2)
    glint = metal_light(V, K["col"])
    seq.keys(glint.data, "energy", [(s2.a, glint.data.energy), (s2.a + 24, 0.0)])
    cam = seq.Cam(scene, "cam_1", lens=near["lens"], fstop=near["fstop"], clip=sky.CLIP)
    cam.cut(s1.a)
    cam.path([
        (s1.a, near),
        (W("size") - 6, moved(nudge(near, push=-0.16, orbit=-5), target=(t[0] - 0.022, t[1], t[2] + 0.006), fstop=20)),
        (s2.a - 4, moved(near, target=(t[0] - 0.045, t[1] - 0.03, t[2] - 0.022), az=-54, dist=0.60, height=0.28, fstop=22)),
        (beat.f - 4, far),
        (s2.last, moved(far, target=(V["root"].matrix_world.translation.x + 0.15, u[1], u[2] + 0.20), az=far["az"] - 2, dist=8.4)),
    ])
    words.say(cam, s1.a, s1.text, W("size"), hide=s2.a + 10, follow=True, align="RIGHT", x=0.82, near=0.32, **SKY)
    words.say(cam, beat.f, s2.text, W("side", s2.a), hide=beat.f, **SKY)
    words.say(cam, beat.f, beat.text, beat.f + 3, hide=s2.b, cut=True, **SKY)
    words.check(scene)


# ============================================================================= a_climb: shot 3


def scene_a_climb(scene):
    import jet
    import sky
    seq.fix_path()
    s = S(3)
    K = sky.build_sky("DAWN_SEA", scene)
    J = jet.build_jet("MAX")
    sky.fly(K, J, s.a, s.b, climb_deg=6)
    side = sky.view_pose("DAWN_SEA", "side")
    cam = seq.Cam(scene, "cam_3", lens=side["lens"], clip=sky.CLIP)
    cam.cut(s.a)
    cam.drift(s.a, s.last, nudge(side, push=0.20, orbit=27, rise=-1.5), nudge(side, push=-0.03, orbit=3))
    words.say(cam, s.a, s.text, W("October", s.a), hide=s.b, cut=True, **SKY)
    words.check(scene)


# ============================================================================= a_needles: shot 4


def scene_a_needles(scene):
    import maxbench as mb
    seq.fix_path()
    s = S(4)
    beat = s.beats[0]
    B = mb.build_bench("NEEDLES", scene)
    N = B["needles"]
    for k in ("sensor", "actual"):
        N[k].scale = (1.0, 1.0, 1.2)      # taller tags: their capitals reach 40 px
    true, says = 4.0, 25.0                # build_needles' own pair: the gap plate (21 degrees) is built between them
    up = W("nose", s.a)
    for f, d in ((s.a, true), (up - 4, true), (up + 20, says + 1.5), (up + 28, says)):
        mb.key_sensor(N, f, d)
    show = W("wasn't", beat.f)
    for f, g in ((s.a, 0), (beat.f, 0), (beat.f + 12, 1)):
        mb.key_actual(N, f, true, g)
    for f, g in ((s.a, 0), (show + 2, 0), (show + 14, 1)):
        mb.key_gap(N, f, g)
    p = mb.view_pose("NEEDLES", "front")
    t = p["target"]
    p = moved(p, target=(t[0], t[1], t[2] + 0.045), dist=p["dist"] * 1.13, fstop=4.0)
    cam = seq.shot_cam(scene, s, nudge(p, orbit=-9), nudge(p, push=0.06, orbit=4))
    words.say(cam, s.a, s.text, W("too", s.a), hide=beat.f, y=0.415, edge=0.05)
    words.say(cam, s.last, beat.text, beat.f + 2, hide=s.b, cut=True, y=0.415, edge=0.05)
    words.check(scene)


# ============================================================================= a_signal: shot 5


def scene_a_signal(scene):
    import jet
    import sky
    import vane
    seq.fix_path()
    s = S(5)
    K = sky.build_sky("DAWN_SEA", scene)
    J = jet.build_jet("MAX")
    V = vane.fit(J, "L")
    sky.fly(K, J, s.a, s.b, sway=0.5)
    R = vane.ring(V, r=0.75, width=0.13)
    vane.key_ring(R, s.a + 2, 1.0)

    P = vane.signal(J, box_d=8.0)            # ahead of the engine, which would cover the larger box
    bigger_box(P["box"], 1.65, 1.5)
    soft, pushed, down = W("software", s.a), W("pushed", s.a), W("nose", s.a)
    vane.key_signal_on(P, s.a + 6, 1.0)
    for f, t in ((s.a, 0.0), (s.a + 10, 0.0), (soft + 4, P["t_box"]), (pushed - 14, P["t_box"]), (pushed + 2, 1.0)):
        vane.key_signal(P, f, t)
    vane.key_signal_box(P, soft - 6, 1.0)
    for f, d in ((s.a, 0), (pushed, 0), (pushed + 20, 10)):
        jet.key_stab(J, f, d)
    A = jet.pitch_arrow(J, up=False)
    A["arc"].data.bevel_depth *= 2.2          # seen from 75 m: a bigger mark, not a brighter one
    A["tip"].scale = (1.7, 1.7, 1.7)
    for f, v in ((s.a, 0), (down - 4, 0), (down + 12, 1)):
        jet.key_mark(A, f, v)

    p = moved(sky.view_pose("DAWN_SEA", "side"), target=(-17.2, 0.0, 4.4), height=-1.0)
    near = moved(p, target=(-9.6, 0.0, 3.6), dist=p["dist"] * 0.55, height=0.0)
    cam = seq.Cam(scene, "cam_5", lens=p["lens"], clip=sky.CLIP)
    cam.cut(s.a)
    cam.path([(s.a, nudge(near, push=-0.08, orbit=14)), (soft + 6, nudge(near, orbit=8)), (pushed + 10, nudge(p, push=0.02, orbit=3)), (s.last, nudge(p, push=0.05, orbit=-1))])
    words.say(cam, s.a, s.text, soft, hide=s.b, cut=True, **SKY)
    words.check(scene)


# ============================================================================= a_trace: shot 6


def scene_a_trace(scene):
    import maxbench as mb
    seq.fix_path()
    s = S(6)
    beat = s.beats[0]
    B = mb.build_bench("REC", scene)
    B["trim"]["root"].location.x = 0.27       # both instruments stand right of the words
    B["box"]["root"].location.x = 0.465
    pull, again = W("pulled", s.a), W("pushed", beat.f)
    ups, downs = (pull, 24), (again - 2, 16)
    mb.trace(B["rec"], [(s.a - 50, "down", 1.0), (ups[0], "up", 1.0, ups[1]), (downs[0], "down", 1.0, downs[1])], s.a, speed=mb.SPEED * 1.6, w=0.0060)
    for f, v in ((s.a, -0.8), (ups[0], -0.8), (sum(ups), 0.0), (downs[0], 0.0), (sum(downs), -0.8)):
        mb.key_trim(B["trim"], f, v)
    for f, v in ((s.a, 0), (downs[0] - 4, 0), (downs[0], 1)):
        mb.key_box(B["box"], f, v)
    p = mb.view_pose("REC", "front")
    t = p["target"]
    p = moved(p, target=(t[0] + 0.065, t[1], t[2] + 0.015))
    cam = seq.shot_cam(scene, s, nudge(p, orbit=8), nudge(p, push=0.07, orbit=-3))
    words.say(cam, s.a, [s.text, beat.text], [W("pilots", s.a), W("software", beat.f)], hide=s.b, cut=True, align="LEFT", x=-0.82, edge=0.05)
    words.check(scene)


# ============================================================================= a_map: shots 7-8, one move


def scene_a_map(scene):
    import maxmaps
    seq.fix_path()
    s7, s8 = S(7), S(8)
    M = maxmaps.build_map("TWO", scene)
    for m in M["maps"].values():
        for k, o in m.pins.items():
            o.scale = (0.0001,) * 3 if k == "BALI" else (1.22,) * 3       # Bali belongs to chapter 3; letters over 40 px
    stop = W("people", s7.a)
    maxmaps.key_line(M, s7.a + 2, stop - 4, "JAVA")
    maxmaps.key_stop(M, stop - 4, which="JAVA")
    away, there = W("died", s7.a) + 12, W("Ethiopia", s8.a) + 4       # the slide starts under "died" so that it can be slow
    happened = W("happened", s8.a)
    maxmaps.key_line(M, there - 4, happened - 6, "ETHIOPIA")
    maxmaps.key_stop(M, happened - 6, which="ETHIOPIA")

    java, mid, eth = (view(maxmaps, "TWO", n) for n in ("java", "between", "ethiopia"))
    eth = moved(eth, target=(eth["target"][0], eth["target"][1] + 0.022, eth["target"][2]))        # the pin's head stays under the words
    cam = seq.Cam(scene, "cam_7", lens=java["lens"], fstop=java["fstop"])
    cam.cut(s7.a)
    cam.path([
        (s7.a, nudge(java, push=-0.08)),
        (away, nudge(java, push=0.03)),
        ((away + there) // 2, mid),
        (there, eth),
        (s8.last, nudge(eth, push=0.07, orbit=-2)),
    ])
    words.say(cam, s7.a, s7.text, W("hundred", s7.a), hide=s8.a, **SKY)
    words.say(cam, s8.last, s8.text, [W("half", s8.a), W("Ethiopia", s8.a)], hide=s8.b, cut=True, **SKY)
    words.check(scene)


# ============================================================================= a_front: shot 9


def scene_a_front(scene):
    import jet
    import sky
    import vane
    seq.fix_path()
    s = S(9)
    beat = s.beats[0]
    K = sky.build_sky("HIGH", scene)
    J = jet.build_jet("MAX")
    VL, VR = vane.fit(J, "L"), vane.fit(J, "R")
    sky.fly(K, J, s.a, s.b, sway=0.4)

    p = sky.view_pose("HIGH", "nose_front")
    p = moved(p, target=(p["target"][0], 0.0, p["target"][2] - 0.25), dist=p["dist"] * 1.07)
    cam = seq.Cam(scene, "cam_9", lens=p["lens"], clip=sky.CLIP)
    cam.cut(s.a)
    cam.path([(s.a, nudge(p, push=-0.28, orbit=-20, rise=0.9)), (beat.f, p), (s.last, nudge(p, push=0.04, orbit=1.5))])

    two, one = W("two", s.a), W("one", beat.f)
    X = vane.wires(J, "front")
    bigger_box(X["box"], 1.32, 1.35, (0, 0, -0.07))
    for V, side in ((VL, "L"), (VR, "R")):
        R = vane.ring(V, r=0.30, width=0.042, face=cam.rig.cam)
        vane.key_ring(R, two - 10, 1.0)
        vane.key_wire(X, side, two + 4, grow=1.0, dur=24)
        if side == "R":
            vane.key_ring(R, one - 12, 1.0, gray=1.0, dur=10)
            vane.key_wire(X, side, one - 12, state="GRAY")
        else:
            vane.pulse_ring(R, one - 12, s.b, period=30)
    vane.key_box(X, s.a - 3, "DARK", dur=1)
    vane.key_box(X, two + 20, "ON")

    words.say(cam, beat.f, s.text, two, hide=beat.f + 4, **SKY)
    words.say(cam, s.last, beat.text, W("software", beat.f), hide=s.b, cut=True, **SKY)
    words.check(scene)


# ============================================================================= a_form: shot 10


def scene_a_form(scene):
    import maxpapers as mp
    seq.fix_path()
    s = S(10)
    P = mp.build_papers("FORM", scene, stamp=s.text)
    mp.key_stamp(P, W("approved", s.a) - 3)
    a, b = view(mp, "FORM", "main"), view(mp, "FORM", "close")
    b = moved(b, target=(b["target"][0], b["target"][1] - 0.012, b["target"][2]))
    cam = seq.Cam(scene, "cam_10", lens=a["lens"], fstop=a["fstop"], clip=(0.03, 60))
    cam.cut(s.a)
    cam.path([(s.a, a), (s.last, b)])
    words.check(scene)


# ============================================================================= a_title: shot 11


def scene_a_title(scene):
    import jet
    import sky
    seq.fix_path()
    s = S(11)
    K = sky.build_sky("DAWN_SEA", scene)
    J = jet.build_jet("MAX")
    sky.fly(K, J, s.a, s.b, climb_deg=2)
    p = sky.view_pose("DAWN_SEA", "title")
    seq.shot_cam(scene, s, p, nudge(p, push=-0.07), clip=sky.CLIP)
    seq.hold(scene, 11, 11)               # the title card is drawn over this picture in Remotion
    words.check(scene)


SCENES = [
    seq.Scene("a_vane", (1, 2), scene_a_vane, "AIRCRAFT"),
    seq.Scene("a_climb", (3,), scene_a_climb, "AIRCRAFT"),
    seq.Scene("a_needles", (4,), scene_a_needles, "BENCH"),
    seq.Scene("a_signal", (5,), scene_a_signal, "AIRCRAFT"),
    seq.Scene("a_trace", (6,), scene_a_trace, "BENCH"),
    seq.Scene("a_map", (7, 8), scene_a_map, "TABLE"),
    seq.Scene("a_front", (9,), scene_a_front, "AIRCRAFT"),
    seq.Scene("a_form", (10,), scene_a_form, "DESK"),
    seq.Scene("a_title", (11,), scene_a_title, "AIRCRAFT"),
]

if __name__ == "__main__":
    seq.parts_main(1)
