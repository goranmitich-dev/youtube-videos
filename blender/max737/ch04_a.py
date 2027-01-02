"""737 MAX (video 14, photoreal remake), chapter 4 "The fix that grew", part a: shots 37-46.

Frames are chapter-local (0 = the chapter's first video frame; see seq.py). Six scenes, one .blend each:
  a_rig      HANGAR, the tail on its rig with the brass protractor     shots 37 (showpiece), 39, 40
  a_test     DESK, the flight-test clipboard                           shot 38
  a_docs     DESK, DESIGN v2 beside SAFETY ANALYSIS v1                 shots 41, 42
  a_ladder   TABLE, the severity ladder on its FAULT TREE block        shot 43
  a_simlist  DESK, the simulator test list                             shot 44
  a_watch    BENCH, the stopwatch, the captain's cap, the toy robot    shots 45, 46

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch04.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch04 --stills --scene a_rig --jobs 1

On-screen words are the timeline's strings. Printed on a prop, and so not in mid-air as well: shot 37's "HIGH SPEED
ONLY" (the plate on the rig's sign rail) and all of shot 38 (the clipboard). Everything else is words.say().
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
from seq import look, nudge, pose  # noqa: E402

CH = seq.chapter(4)
S = CH.shot
W = CH.W


# ============================================================================= helpers


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def desk_pose(x, y, width, elev=66.0, az=90.0, lens=60, fstop=8.0):
    """A pose that shows `width` meters of the desk around (x, y)."""
    import desk
    d = width * lens / 36.0
    e = math.radians(elev)
    return pose((x, y, desk.DESK_Z), az, d * math.cos(e), d * math.sin(e), lens=lens, fstop=fstop)


def ink_words(cam, s, text, show, **kw):
    """Words in a bright room: dark ink with a pale rim, until the cut."""
    return words.say(cam, s.a, text, show, hide=s.b, cut=True, ink=True, edge=0.05, **kw)


# ============================================================================= a_rig: shots 37, 39, 40


def push_tail(TS, T, f, deg, frames=12, wedge=None, blade=False):
    """The tail steps by `deg` from frame f; a red mark opens with it: wedge=(from, to) on the protractor, or the
    long blade, which follows the tail's whole angle."""
    a0 = T["angle"]
    a1 = TS.key_step(T, f, deg, frames)
    for k in range(frames + 1):
        u = smooth(k / frames)
        if wedge:
            TS.key_wedge(T, f + k, wedge[0] + (wedge[1] - wedge[0]) * u)
        if blade:
            TS.key_blade(T, f + k, a0 + (a1 - a0) * u)
    return a1


def scene_a_rig(scene):
    import trimsys as TS
    s37, s39, s40 = S(37), S(39), S(40)
    only_high, per_v1 = s37.beats[0].text.split(" · ")
    T = TS.build_trimsys("RIG", scene, plates=(only_high, "HIGH SPEED", "LOW SPEED"))

    # 37: version 1. A small wedge; then the plate turns up, and the tail makes one small step
    TS.key_tail(T, s37.a, 0.0)
    f = W("small", s37.a)
    TS.key_wedge(T, s37.a, 0.0)
    TS.key_wedge(T, f - 4, 0.0)
    TS.key_wedge(T, f + 10, 0.6)
    TS.key_plate(T, "high", W("high", s37.a) - 6, "front", 12)
    push_tail(TS, T, W("tail", s37.a), 0.6, 12)
    cam = seq.Cam(scene, "cam_37", lens=42, fstop=5.6).cut(s37.a)
    wide = pose((-0.35, 0.0, 1.60), 62, 4.3, 0.62, lens=42, fstop=5.6)
    mid = pose((-0.62, -0.40, 1.56), 82, 3.28, 0.20, lens=42, fstop=5.6)
    near = pose((-1.30, -0.20, 1.84), 88, 2.10, 0.05, lens=42, fstop=5.6)
    cam.path([(s37.a, wide), (86, mid), (136, nudge(mid, push=0.02, orbit=1.5)), (182, near), (s37.last, nudge(near, push=0.06, orbit=2))])
    words.say(cam, s37.a, [s37.text, per_v1], [W("MCAS", s37.a), W("about", s37.a)], hide=s37.b, cut=True, edge=0.05)

    # 39: version 2. The plates turn, the step and its wedge grow to 2.5 degrees, then the two wedges side by side
    low, four = s39.beats
    TS.key_version(T, W("was", s39.a), 2, 12)
    TS.key_plate(T, "high", W("it", low.f), "back", 12)
    TS.key_plate(T, "low", W("low", low.f) - 6, "front", 12)
    TS.key_wedge(T, s39.a, 0.6)
    push_tail(TS, T, W("tail", low.f), 1.9, 16, wedge=(0.6, 2.5))
    TS.key_count(T, W("tail", low.f), 1)
    TS.key_compare(T, four.f, 14)
    cam = seq.Cam(scene, "cam_39", lens=42, fstop=5.6).cut(s39.a)
    signs = pose((-0.02, -0.70, 1.50), 76, 2.55, 0.10, lens=42, fstop=5.6)
    scale = pose((-1.36, -0.20, 1.82), 86, 1.95, 0.05, lens=42, fstop=5.6)
    cam.path([(s39.a, nudge(signs, orbit=-5)), (496, signs), (546, scale), (604, nudge(scale, push=0.05)), (s39.last, nudge(scale, push=0.16, orbit=3))])
    words.say(cam, s39.a, s39.text, W("MCAS", s39.a), hide=low.f, edge=0.05)
    words.say(cam, low.f, low.text, [W("low", low.f), W("two", low.f)], hide=four.f - 2, edge=0.05)
    words.say(cam, four.f, four.text, W("times", four.f), hide=s39.b, cut=True, edge=0.05)

    # 40: again, and again. The blade shows the whole angle climbing; the counter ticks
    for o in (T["wedge_a"], T["wedge2"], T["wedge_full"]):
        seq.cut_off(o, s40.a)
    TS.key_blade(T, s40.a - 1, 0.0)
    TS.key_blade(T, s40.a, T["angle"])
    for i, f in enumerate((W("do", s40.a), W("again", s40.beats[0].f) - 3)):
        push_tail(TS, T, f, 2.5, 14, blade=True)
        TS.key_count(T, f + 4, i + 2)
    a = look((1.95, -2.70, 1.74), (-0.10, -0.35, 1.37), lens=35, fstop=8.0)
    cam = seq.shot_cam(scene, s40, a, nudge(a, push=0.06, orbit=5))
    words.say(cam, s40.a, s40.text, W("do", s40.a), hide=s40.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_test: shot 38


def scene_a_test(scene):
    import maxpapers as mp
    s = S(38)
    date, note = s.text.split(" · ")
    P = mp.build_papers("TEST", scene, date=date, note=note)
    mp.key_write(P, W("problem", s.a) - 6, W("speed", s.a) + 6)
    a = desk_pose(0.005, -0.135, 0.52, 62, 96)
    seq.shot_cam(scene, s, a, nudge(a, push=0.17, orbit=-8))
    words.check(scene)


# ============================================================================= a_docs: shots 41, 42


def scene_a_docs(scene):
    import maxpapers as mp
    s41, s42 = S(41), S(42)
    P = mp.build_papers("DOCS", scene)
    redone = s41.beats[0]
    mp.key_stamp(P, W("analysis", redone.f))
    mp.key_link(P, W("described", s42.a), W("small", s42.a))
    a = desk_pose(0.0, -0.080, 0.70, 66, 95)
    cam = seq.shot_cam(scene, s41, a, nudge(a, push=0.07, orbit=-7))
    ink_words(cam, s41, [s41.text, redone.text], [W("part", s41.a), W("never", redone.f)])
    b = desk_pose(0.0, -0.088, 0.59, 70, 88)
    cam = seq.shot_cam(scene, s42, b, nudge(b, push=0.05, orbit=4))
    ink_words(cam, s42, s42.text, W("still", s42.a))
    words.check(scene)


# ============================================================================= a_ladder: shot 43


def scene_a_ladder(scene):
    import maxbits
    s = S(43)
    B = maxbits.build_bits("LADDER", scene)
    f = W("rated", s.a)
    for fr, v in ((s.a, 0.0), (f - 4, 0.0), (f + 14, 1.0)):
        maxbits.key_marker(B, fr, v)
    f = W("nobody", s.a)
    for fr, v in ((s.a, 0.0), (f, 0.0), (f + 24, 1.0)):
        maxbits.key_gray(B, fr, v)
    a = pose((0.0, -0.10, 0.245), 106, 1.06, 0.08, lens=50, fstop=4.0)           # the rungs; then back and down to the block
    b = pose((0.0, -0.10, 0.178), 92, 1.42, 0.14, lens=50, fstop=4.0)
    cam = seq.Cam(scene, "cam_43", lens=50, fstop=4.0).cut(s.a)
    cam.path([(s.a, a), (W("hazardous", s.a), nudge(a, orbit=-5)), (W("nobody", s.a), b), (s.last, nudge(b, push=0.03, orbit=-5))])
    ink_words(cam, s, s.text, W("major", s.a))
    words.check(scene)


# ============================================================================= a_simlist: shot 44


def scene_a_simlist(scene):
    import maxpapers as mp
    s = S(44)
    P = mp.build_papers("SIMLIST", scene)
    mp.key_tick(P, W("simulator", s.a))
    a = desk_pose(0.005, -0.082, 0.59, 65, 85)
    cam = seq.shot_cam(scene, s, a, nudge(a, push=0.08, orbit=7))
    ink_words(cam, s, s.text, [W("tested", s.a), W("repeating", s.a) - 10], y=0.425)
    words.check(scene)


# ============================================================================= a_watch: shots 45, 46


def scene_a_watch(scene):
    import maxbench as mb
    s45, s46 = S(45), S(46)
    robots = s46.beats[0]
    B = mb.build_bench("WATCH", scene)
    mb.key_watch(B["watch"], W("seconds", s45.a) - 90)                      # real time: the hand stops on "seconds"
    mb.key_slide(B["cap"], robots.f - 8, robots.f + 26, "out", dist=0.55)
    mb.key_slide(B["robot"], robots.f + 6, W("robots", robots.f) + 14, "in", dist=0.55)
    z = mb.TOP
    a = pose((0.0, -0.12, z + 0.125), 97, 0.96, 0.17, lens=45, fstop=8.0)
    b = pose((-0.020, -0.13, z + 0.127), 84, 0.87, 0.12, lens=45, fstop=8.0)
    cam = seq.Cam(scene, "cam_45", lens=45, fstop=8.0).cut(s45.a)
    cam.path([(s45.a, a), (s45.last, b)])
    words.say(cam, s45.a, s45.text, W("assumed", s45.a), hide=s45.b, cut=True, edge=0.05)
    c = pose((0.025, -0.12, z + 0.121), 82, 0.96, 0.115, lens=45, fstop=8.0)
    cam = seq.shot_cam(scene, s46, c, nudge(c, push=0.05, orbit=9))
    words.say(cam, s46.a, [s46.text, robots.text], [W("not", s46.a), W("assumption", robots.f)], hide=s46.b, cut=True, edge=0.05, follow=True)
    words.check(scene)


SCENES = [
    seq.Scene("a_rig", (37, 39, 40), scene_a_rig, "HANGAR"),
    seq.Scene("a_test", (38,), scene_a_test, "DESK"),
    seq.Scene("a_docs", (41, 42), scene_a_docs, "DESK"),
    seq.Scene("a_ladder", (43,), scene_a_ladder, "TABLE"),
    seq.Scene("a_simlist", (44,), scene_a_simlist, "DESK"),
    seq.Scene("a_watch", (45, 46), scene_a_watch, "BENCH"),
]

if __name__ == "__main__":
    seq.parts_main(4)
