"""737 MAX (video 14, photoreal remake), chapter 5, part b: shots 64-71, chapter-local frames 1265-2398 (see seq.py).

Scenes, one .blend each:
  b_indo      TABLE, the relief map of Java at evening: a flight line draws from Bali to Jakarta      shot 64
  b_trace     BENCH, the chart recorder: three red nose-down pushes                                   shot 65
  b_console   DECK, over the empty jump seat to the two STAB TRIM switches (showpiece); the wheel     shots 66, 67
  b_log       DESK, the technical logbook: one line written in, two lines missing                     shots 68, 69
  b_blank     DECK, the captain's display: its message area stays blank, then a gray X                shot 70
  b_night     HANGAR, the bay at night: two tagged units on a cart under one work light               shot 71

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch05.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch05 --stills --scene b_console --jobs 1
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import words  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(5)
S = CH.shot
W = CH.W


def gone(obj):
    """Take a prop of the set (with everything on it) out of the picture for the whole scene."""
    for o in [obj] + list(obj.children_recursive):
        o.hide_render = o.hide_viewport = True


# ============================================================================= b_indo: shot 64


def scene_b_indo(scene):
    import maxmaps
    s = S(64)
    M = maxmaps.build_map("JAVA", line=False, route=True)
    maxmaps.evening(M, 0.45, s.a)
    maxmaps.evening(M, 1.0, W("plane", s.a) + 10)
    maxmaps.key_route(M, W("flew", s.a) - 8, W("Jakarta", s.a) + 12)
    p = pose((0.012, -0.115, 0.0), 93, 0.83, 0.70, 36, 4.0)
    cam = seq.shot_cam(scene, s, p, seq.nudge(p, push=0.07, orbit=-6, pan=(0.014, 0, 0)))
    words.say(cam, s.a, s.text, W("flew", s.a) - 8, hide=s.b, cut=True, edge=0.05, y=0.42)
    words.check(scene)


# ============================================================================= b_trace: shot 65


def scene_b_trace(scene):
    import maxbench as mb
    s = S(65)
    B = mb.build_bench("REC", scene)
    hits = [W("kicked", s.a), W("again", s.a), W("again", s.a, 2) - 2]
    mb.trace(B["rec"], [(f, "down", 0.5, 11) for f in hits], s.a, speed=0.0022, y0=0.05)
    mb.key_box(B["box"], s.a, 0.0)
    mb.key_trim(B["trim"], s.a, 0.0)
    for i, f in enumerate(hits):
        for df, v in ((-2, 0.0), (1, 1.0), (13, 1.0), (18, 0.0)):
            mb.key_box(B["box"], f + df, v)
        mb.key_trim(B["trim"], f, -0.28 * i)
        mb.key_trim(B["trim"], f + 11, -0.28 * (i + 1))
    p = pose((0.16, -0.10, mb.TOP + 0.175), 108, 1.00, 0.38, 42, 5.6)
    cam = seq.shot_cam(scene, s, p, seq.nudge(p, push=0.08, orbit=-10))
    words.say(cam, s.a, s.text, hits[0], hide=s.b, cut=True, edge=0.05, y=0.43)
    words.check(scene)


# ============================================================================= b_console: shots 66, 67


def scene_b_console(scene):
    import flightdeck as FD
    a, b = S(66), S(67)
    D = FD.build_deck(scene=scene)
    gone(D["option"])
    gone(D["wire"])
    # 66: the trim runs away (the wheels turn by themselves, nose down) until the two switches cut it out
    run, flip = W("tail", a.a), W("two", a.a)
    FD.key_trim_index(D, run, 5, linear=True)
    FD.key_trim_index(D, flip + 12, 1.6)
    FD.key_wheel(D, run, flip + 12, 3.0)
    FD.key_cutout(D, flip)
    cam = seq.Cam(scene, "cam_66", lens=30, fstop=8.0).cut(a.a)
    cam.path([
        (a.a, pose((0.02, -0.10, 0.74), 62, 2.25, 1.10, 30, 8.0)),
        (W("worked", a.a), pose((0.02, 0.16, 0.70), 78, 1.25, 1.00, 30, 8.0)),
        (flip - 4, pose((0.058, 0.185, 0.675), 87, 0.50, 0.56, 34, 8.0)),
        (a.last, pose((0.068, 0.172, 0.670), 91, 0.37, 0.44, 34, 8.0)),
    ])
    words.say(cam, flip, a.text, W("switches", a.a), hide=a.b, cut=True, edge=0.05, y=0.42)
    # 67: the left wheel's handle folds out and cranks it back, nose up
    FD.key_handle(D, b.a + 2, True, dur=12)
    FD.key_wheel(D, b.a + 15, b.b + 6, -2.5, handle=True)
    FD.key_trim_index(D, b.a + 15, 1.6, linear=True)
    FD.key_trim_index(D, b.b + 6, 4.2)
    p = pose((-0.19, 0.31, 0.775), 172, 0.80, 0.22, 36, 8.0)
    cam = seq.shot_cam(scene, b, p, seq.nudge(p, push=0.10, orbit=-12))
    words.say(cam, b.a, b.text, [W("trimming", b.a), W("landed", b.a)], hide=b.b, cut=True, edge=0.05, y=0.42)
    words.check(scene)


# ============================================================================= b_log: shots 68, 69


def scene_b_log(scene):
    import maxpapers as mp
    a, b = S(68), S(69)
    P = mp.build_papers("LOG", scene)
    mp.key_write(P, W("wrote", a.a), W("problems", a.a) + 4)
    mp.key_missing(P, 0, W("stall", b.a))
    mp.key_missing(P, 1, W("cut", b.a))
    kw = dict(hide=None, cut=True, ink=True, edge=0.05, y=0.42)
    p = pose((0.0, -0.045, 0.01), 78, 0.33, 0.49, 50, 5.6)
    cam = seq.shot_cam(scene, a, p, seq.nudge(p, push=0.07, orbit=6))
    words.say(cam, a.a, a.text, W("logbook", a.a), **dict(kw, hide=a.b))
    p = pose((0.0, -0.065, 0.01), 96, 0.30, 0.45, 50, 5.6)
    cam = seq.shot_cam(scene, b, p, seq.nudge(p, push=0.09, orbit=-7))
    words.say(cam, b.a, b.text, W("write", b.a), **dict(kw, hide=b.b))
    words.check(scene)


# ============================================================================= b_blank: shot 70


def scene_b_blank(scene):
    import flightdeck as FD
    s = S(70)
    D = FD.build_deck(scene=scene)
    gone(D["option"])
    gone(D["wire"])
    FD.key_flags(D, s.a - 5, True)
    FD.key_tape(D, s.a, 250, linear=True)
    FD.key_tape(D, s.b, 254)
    FD.key_message(D, W("DISAGREE", s.a), "GHOST", dur=12)
    FD.key_message(D, s.beats[0].f + 3, "X")
    v = FD.view("display")
    t = v["target"]
    p = pose((t[0], t[1], t[2] + 0.005), 97, 0.98, 0.20, 46, 8.0)
    cam = seq.shot_cam(scene, s, p, seq.nudge(p, push=0.14, orbit=-8, pan=(0, 0, -0.012)))
    words.say(cam, s.a, s.text, W("AOA", s.a), hide=s.b, cut=True, edge=0.05, y=0.42)
    words.check(scene)


# ============================================================================= b_night: shot 71


def scene_b_night(scene):
    import airport as AP
    s = S(71)
    AP.build_airport("HANGAR", scene, night=True, tags=("IAS", "ALT"))
    v = AP.view_pose("HANGAR_NIGHT", "cart")
    p = dict(v, target=(v["target"][0], v["target"][1], v["target"][2] - 0.10), dist=v["dist"] * 0.92, height=0.72)
    cam = seq.shot_cam(scene, s, seq.nudge(p, orbit=5), seq.nudge(p, push=0.10, orbit=-5), clip=AP.CLIP)
    words.say(cam, s.a, s.text, W("fixed", s.a), hide=s.b, cut=True, y=0.42)
    words.check(scene)


SCENES = [
    seq.Scene("b_indo", (64,), scene_b_indo, "TABLE"),
    seq.Scene("b_trace", (65,), scene_b_trace, "BENCH"),
    seq.Scene("b_console", (66, 67), scene_b_console, "DECK"),
    seq.Scene("b_log", (68, 69), scene_b_log, "DESK"),
    seq.Scene("b_blank", (70,), scene_b_blank, "DECK"),
    seq.Scene("b_night", (71,), scene_b_night, "HANGAR"),
]

if __name__ == "__main__":
    seq.parts_main(5)
