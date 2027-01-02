"""737 MAX (video 14, photoreal remake), chapter 10 "The fix", part a: shots 125-132, all of it (see seq.py).

Scenes, one .blend each:
  a_taxi    AIRPORT, the fixed MAX taxiing out in daylight, engine covers off              shot 125 (showpiece)
  a_both    AIRCRAFT, the nose from above: both vanes wired through a comparator to MCAS    shot 126
  a_once    BENCH, the chart recorder: one red push, then flat                              shot 127
  a_cap     BENCH, two force bars: PILOT, and MCAS held under its steel stop                shot 128
  a_free    DECK, AOA DISAGREE lights amber; the price tag beside it is crossed out         shot 129
  a_simok   TABLE, the full-motion simulator moving on its legs, its light turns green      shot 130
  a_cheap   DESK, the four fixes as cards with price tags, then slid to the early side of 2017   shots 131, 132

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch10.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch10 --stills --scene a_taxi --jobs 1

On-screen words are the timeline's strings. The fix cards of 131 and 132 carry the same strings as shots 126-129.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402
import words  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(10)
S = CH.shot
W = CH.W


def fixes():
    """The four fixes as the timeline names them (shots 126-129, without their numbers)."""
    return tuple(S(n).text.split(" · ", 1)[1] for n in (126, 127, 128, 129))


# ============================================================================= a_taxi: shot 125


def scene_a_taxi(scene):
    import airport as AP
    s, beat = S(125), S(125).beats[0]
    A = AP.build_airport("TAXI", scene)
    AP.taxi(A, A["jet"], s.a, s.b, x0=-13.0)
    # low on the grass ahead of the right wing: the airliner comes up to the camera and past it, the camera turning with it
    cam = seq.Cam(scene, "cam_125", lens=30, clip=AP.CLIP).cut(s.a)
    cam.drift(s.a, s.last, seq.look((27.0, -30.0, 1.5), (-22.0, 0.0, 7.0), lens=38), seq.look((33.0, -35.0, 2.3), (9.0, 0.0, 7.9), lens=36))
    words.say(cam, s.a, s.text, [W("back"), W("end")], hide=s.b, cut=True, edge=0.05)
    words.say(cam, s.a, beat.text, W("what", beat.f), hide=s.b, cut=True, edge=0.05, y=0.245)
    words.check(scene)


# ============================================================================= a_both: shot 126


def scene_a_both(scene):
    import e2f
    import jet
    import sky
    import vane
    seq.fix_path()
    s, beat = S(126), S(126).beats[0]
    K = sky.build_sky("HIGH", scene)
    J = jet.build_jet("MAX")
    VL, VR = vane.fit(J, "L"), vane.fit(J, "R")
    sky.fly(K, J, s.a, s.b)
    P0 = pose((-4.05, 0.0, 4.0), 90, 1.6, 17.6, lens=50, fstop=11.0)
    P0["target"] = (-4.05, 0.35, 4.0)                          # the nose sits a little low: sky over it for the words
    cam = seq.shot_cam(scene, s, P0, nudge(P0, push=0.07, orbit=3.0, pan=(0.15, 0, 0)), clip=sky.CLIP)
    for V in (VL, VR):
        R = vane.ring(V, r=0.30, width=0.030, face=cam.rig.cam)
        vane.key_ring(R, s.a, 1.0)
    w = vane.wires(J, "top", compare=True)
    k = 1.55                                                   # the box larger (key_box keys its scale: so on a stand-in
    box = w["box"]["root"]                                     # parent), its front edge where the line ends
    big = e2f.empty("mcas_bigger", tuple(box.location), box.users_collection[0])
    big.parent, box.parent = box.parent, big
    big.location.x -= 0.49 * (k - 1)
    big.scale, box.location = (k, k, k), (0, 0, 0)
    vane.key_box(w, s.a, "ON", dur=1)
    reads = W("reads")
    for side in "LR":
        vane.key_wire(w, side, s.a + 8, grow=1.0, dur=reads - s.a - 8)
    vane.key_compare(w, reads, 1.0)
    off = W("disagree", beat.f)
    vane.key_wire(w, "L", off, state="RED", dur=8)
    vane.key_disagree(w, off + 6, 1.0)
    vane.key_box(w, W("does", beat.f), "OFF", dur=8)
    words.say(cam, s.a, s.text, [reads, reads], hide=s.b, cut=True, edge=0.05)
    words.say(cam, s.a, beat.text, off, hide=s.b, cut=True, edge=0.05, y=0.325)
    words.check(scene)


# ============================================================================= a_once: shot 127


def scene_a_once(scene):
    import maxbench as mb
    s = S(127)
    B = mb.build_bench("REC", scene)
    push = W("pushes")
    mb.trace(B["rec"], [(push, "down", 1.0, 20)], s.a, speed=0.0028, y0=0.030)
    for f, v in ((s.a, 0.0), (push, 0.0), (push + 20, -0.45)):
        mb.key_trim(B["trim"], f, v)
    for f, v in ((s.a, 0), (push - 3, 0), (push, 1), (push + 20, 1), (push + 26, 0)):
        mb.key_box(B["box"], f, v)
    P0 = dict(nudge(mb.view_pose("REC", "front"), pan=(0.10, 0, 0.095), push=-0.04), fstop=3.2)
    cam = seq.shot_cam(scene, s, P0, nudge(P0, push=0.07, orbit=-5))
    words.say(cam, s.a, s.text, [W("once"), W("once")], hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_cap: shot 128


def scene_a_cap(scene):
    import maxbench as mb
    s = S(128)
    B = mb.build_bench("CAP", scene)
    hit = W("harder")
    for f, v in ((s.a, 0), (s.a + 10, 1)):
        mb.key_cap(B["mcas"], f, v)
    for f, v in ((s.a, 8), (s.a + 4, 8), (hit, 59), (s.b, 59)):
        mb.key_force(B["mcas"], f, v)
    for f, v in ((s.a, 12), (hit, 62), (W("pull"), 112), (s.b, 112)):
        mb.key_force(B["force"], f, v)
    P0 = pose((0.0, -0.10, mb.TOP + 0.245), 86, 1.56, 0.20, lens=45, fstop=2.8)
    cam = seq.shot_cam(scene, s, P0, nudge(P0, push=0.05, orbit=6))
    words.say(cam, s.a, s.text, [W("never"), W("never")], hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_free: shot 129


def scene_a_free(scene):
    import flightdeck as FD
    s = S(129)
    D = FD.build_deck("DECK", scene)
    FD.key_message(D, W("disagree", s.a), "ON")
    FD.key_price(D, s.a + 2)
    FD.key_price_x(D, W("free"))
    P0 = nudge(FD.view("price"), push=-0.24, pan=(0, 0, 0.040))
    cam = seq.shot_cam(scene, s, P0, nudge(P0, push=0.07, orbit=-4))
    words.say(cam, s.a, s.text, [W("works"), W("works")], hide=s.b, cut=True, edge=0.05, x=0.035, y=0.34)     # under the glareshield's edge
    words.check(scene)


# ============================================================================= a_simok: shot 130


def scene_a_simok(scene):
    import maxtable as mt
    s = S(130)
    T = mt.build_models("SIM", scene, props=False)
    for f, p, r, h in ((s.a - 20, 0, 0, 0), (s.a + 18, 3.0, 2.0, 0.004), (s.a + 50, -1.5, -2.5, 0.0), (s.b + 6, 2.5, 1.5, 0.004)):
        mt.key_motion(T, f, pitch=p, roll=r, heave=h)
    lamp, k = T["sim"]["lamp"], 1.8                            # the signal light larger, so that its green reads; it grows up from its foot
    foot = min(v.co.x for v in lamp.data.vertices)                   # (a lathed part: its height is its own X)
    lamp.location.z += foot * (1 - k)
    lamp.scale = (k, k, k)
    now = W("now", s.a)
    mt.key_light(T, s.a, 0.0)
    mt.key_light(T, now, 1.0)
    P0 = nudge(pose(*mt.view("SIM", "ok")), push=-0.10, pan=(0, 0, 0.022))
    cam = seq.shot_cam(scene, s, P0, nudge(P0, push=0.13, orbit=9, pan=(0.02, 0, 0.008)))
    words.say(cam, s.a, s.text, now, hide=s.b, cut=True, ink=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_cheap: shots 131, 132


def desk_view(state, name):
    import maxdocs as md
    return pose(*next(v for v in md.VIEWS[state] if v[0] == name)[1:])


def scene_a_cheap(scene):
    import bpy
    import maxdocs as md
    s1, s2 = S(131), S(132)
    P = md.build_docs("CHEAP", scene, items=fixes())
    row = [o for o in bpy.data.objects if o.parent is None and o.name.startswith(("md_cheap", "md_price"))]
    Q = md.build_docs("LINE", scene, D=P["D"], cards=fixes())
    for o in row:
        seq.cut_off(o, s2.a)
    seq.only([Q["strip"].root], s2.a, s2.b + 1)
    # the four cards lie on the late side of the 2017 mark when the shot opens, and slide over to the early side
    md.key_show(Q["mark"], s2.a)
    f0, f1 = W("ideas", s2.a), W("table", s2.a) + 10
    for i, c in enumerate(Q["cards"]):
        md.key_show(c.root, s2.a)
        x = c.root.location.x
        seq.keys(c.root, "location", [(s2.a, x + 0.362), (f0 + 4 * i, x + 0.362), (f1 - 12 + 4 * i, x)], index=0)

    P0 = nudge(desk_view("CHEAP", "row"), pan=(0, 0.035, 0))
    cam = seq.shot_cam(scene, s1, P0, nudge(P0, push=0.035, orbit=1.5), clip=(0.03, 60.0))
    words.say(cam, s1.a, s1.text, W("fixes"), hide=s1.b, cut=True, ink=True, edge=0.05, follow=True)

    P0 = nudge(desk_view("LINE", "cards"), pan=(0.108, 0.030, 0), push=-0.25)
    cam = seq.shot_cam(scene, s2, P0, nudge(P0, push=0.17, orbit=4, pan=(-0.095, 0.0, 0)), clip=(0.03, 60.0))
    words.say(cam, s2.a, s2.text, W("on", s2.a), hide=s2.b, cut=True, ink=True, edge=0.05)
    words.check(scene)


SCENES = [
    seq.Scene("a_taxi", (125,), scene_a_taxi, "AIRPORT"),
    seq.Scene("a_both", (126,), scene_a_both, "AIRCRAFT"),
    seq.Scene("a_once", (127,), scene_a_once, "BENCH"),
    seq.Scene("a_cap", (128,), scene_a_cap, "BENCH"),
    seq.Scene("a_free", (129,), scene_a_free, "DECK"),
    seq.Scene("a_simok", (130,), scene_a_simok, "TABLE"),
    seq.Scene("a_cheap", (131, 132), scene_a_cheap, "DESK"),
]

if __name__ == "__main__":
    seq.parts_main(10)
