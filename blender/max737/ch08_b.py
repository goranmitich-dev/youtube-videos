"""737 MAX (video 14, photoreal remake), chapter 8, part b: shots 102-109, chapter-local frames 926-1958 (see seq.py).

The end of Flight 302, told on the mock-up, the instrument bench and the map table. No airplane, no one on screen, nothing
marks the place.

Scenes, one .blend each:
  b_fast      DECK, the speed tape runs up into its red band; the camera moves on to the trim indicator, nose-down    shot 102
  b_wheel     DECK, the trim wheel gives a few degrees and does not turn; the steel plate sits on its rim             shot 103
  b_both      BENCH, two column-force gauges, both high, and the timer passing two minutes                            shot 104
  b_switch    DECK, the two cutout switches go back to NORMAL                                                         shot 105
  b_again     BENCH, the countdown from 5, the MCAS box and one more red push on the recorder                         shot 106
  b_addis     TABLE, the relief map of Ethiopia: the line stops, turns dashed, grows faint                            shots 107, 108 (one move;
              108 lies under a plain 2D card)
  b_reports   DESK, two report covers and a small balance; the same line highlighted on both                          shot 109

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch08.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch08 --stills --scene b_fast --jobs 1

Added to the sets here: strain() (the wheel rocks the way the crew tried to turn it, nose up), turn_arrow() (the gold arrow
beside it), sway() (the balance tips one way, then the other, and comes level).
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

CH = seq.chapter(8)
S = CH.shot
W = CH.W
TRIM_UNITS = 2.3                 # where the stabilizer trim stood after the second push (the accident report's figure)


def _pose(v):
    """A set's view tuple (name, target, az, dist, height, lens, fstop) as a pose."""
    return pose(v[1], v[2], v[3], v[4], lens=v[5], fstop=v[6])


# ============================================================================= b_fast: shot 102


def scene_b_fast(scene):
    import flightdeck as FD
    s = S(102)
    D = FD.build_deck("DECK", scene)
    FD.show_option(D, 0, 1)
    FD.key_trim_index(D, 0, TRIM_UNITS)
    very, nose = W("very", s.a), W("nose", s.a)
    FD.key_tape(D, s.a, 318, linear=True)
    FD.key_tape(D, s.last, 362, linear=True)

    tape, trim = FD.view("display"), FD.view("trim")
    a = nudge(tape, push=0.12, pan=(-0.035, 0, 0.012))
    b = nudge(tape, push=0.20, pan=(-0.035, 0, 0.012))
    c = nudge(trim, push=-0.25, orbit=-4)
    d = nudge(trim, push=-0.10)
    cam = seq.Cam(scene, "cam_102", lens=48, fstop=8.0).cut(s.a)
    cam.path([(s.a, a), (nose - 18, b), (nose + 34, c), (s.last, d)])
    words.say(cam, s.a, s.text, [very, nose + 8], hide=s.b, cut=True, follow=True)
    words.check(scene)


# ============================================================================= b_wheel: shot 103


def strain(D, f0, f1, n, deg=3.0):
    """Both wheels give a few degrees toward nose up (the top moves aft), come back, and stay where they were."""
    for sd in "LR":
        o = D["wheel"][sd]
        a0 = o.rotation_euler.x
        pts = [(f0, 0.0)]
        for k in range(n):
            at = f0 + (f1 - f0) * k / n
            w = (f1 - f0) / n
            pts += [(round(at + 0.35 * w), deg - 0.5 * k), (round(at + 0.65 * w), 0.8 * (deg - 0.5 * k)), (round(at + w), 0.0)]
        seq.keys(o, "rotation_euler", [(f, a0 + math.radians(v)) for f, v in pts], index=0)


def turn_arrow(D, a0=12.0, a1=72.0, out=0.024, w=0.008):
    """A flat gold arrow round the left wheel's rim, in the plane of its outer face: the way they tried to turn it.
    Angles in degrees from the top of the wheel toward the tail."""
    import bpy
    import e2f
    import flightdeck_parts as fp
    r = fp.WHEEL_R + out
    head = 15.0
    at = lambda t, q: (0.0, -q * math.sin(math.radians(t)), q * math.cos(math.radians(t)))  # noqa: E731
    n = 30
    vs, fs = [], []
    for k in range(n + 1):
        t = a0 + (a1 - head - a0) * k / n
        vs += [at(t, r - w / 2), at(t, r + w / 2)]
        if k:
            i = 2 * k
            fs.append((i - 2, i - 1, i + 1, i))
    i = len(vs)
    vs += [at(a1 - head, r - 1.5 * w), at(a1 - head, r + 1.5 * w), at(a1, r)]
    fs.append((i, i + 1, i + 2))
    me = bpy.data.meshes.new("turn_arrow")
    me.from_pydata(vs, [], fs)
    me.materials.append(words.glow(words.GOLD))
    o = e2f.link(bpy.data.objects.new("turn_arrow", me), D["col"])
    o.location = (-fp.WHEEL_X - 0.030, *fp.WHEEL_C)
    return seq.camera_only(o)


def scene_b_wheel(scene):
    import e2f
    import flightdeck as FD
    s = S(103)
    lock = s.beats[0].f
    D = FD.build_deck("DECK", scene)
    FD.show_option(D, 0, 1)
    FD.key_trim_index(D, 0, TRIM_UNITS)
    FD.key_handle(D, 0, True)
    tried = W("tried", s.a)
    strain(D, tried - 8, lock - 4, 2)
    FD.key_lock(D, lock, True, dur=12)
    arrow = turn_arrow(D)
    seq.appear(arrow, tried - 8)
    seq.vanish(arrow, lock + 2)
    lamp = e2f.area_light("wheel_soft", (-1.10, 0.02, 1.35), (-0.19, 0.34, 0.80), (0.7, 0.5), 9, (1.0, 0.93, 0.84), D["col"])
    lamp.visible_camera = False

    p = FD.view("wheel")
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.10, orbit=5), nudge(p, push=0.05, orbit=-6))
    words.say(cam, s.a, s.text, W("trim", s.a), hide=s.b, cut=True)
    words.say(cam, s.a, s.beats[0].text, W("wouldn't", s.a), hide=s.b, cut=True, y=0.325)
    words.check(scene)


# ============================================================================= b_both: shot 104


def scene_b_both(scene):
    import maxbench as mb
    s = S(104)
    B = mb.build_bench("BARS", scene)
    more = W("more", s.a)
    for F, pts in ((B["force"], ((s.a, 52), (W("pulled", s.a) + 14, 76), (1215, 80), (s.last, 78))),
                   (B["force2"], ((s.a, 46), (W("columns", s.a) + 8, 83), (1228, 81), (s.last, 84)))):
        for f, v in pts:
            mb.key_force(F, f, v)
    two = W("two", s.a)
    mb.key_timer(B["timer"], [(s.a, 82), (two, 120), (s.last, 131)])
    p = mb.view_pose("BARS", "front")
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.10, orbit=7, pan=(0.02, 0, 0.03)), nudge(p, push=0.0, orbit=-3, pan=(0.02, 0, 0.03)))
    words.say(cam, s.a, s.text, [W("both", s.a), more], hide=s.b, cut=True)
    words.check(scene)


# ============================================================================= b_switch: shot 105


def scene_b_switch(scene):
    import flightdeck as FD
    s = S(105)
    D = FD.build_deck("DECK", scene)
    FD.show_option(D, 0, 1)
    FD.key_trim_index(D, 0, TRIM_UNITS)
    FD.key_cutout(D, W("switched", s.a), cutout=False)
    p = FD.view("switches")
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.30, orbit=10), nudge(p, push=-0.10, orbit=-3))
    words.say(cam, s.a, s.text, W("electric", s.a), hide=s.b, cut=True)
    words.check(scene)


# ============================================================================= b_again: shot 106


def scene_b_again(scene):
    import maxbench as mb
    s = S(106)
    B = mb.build_bench("TAPE", scene)
    fired = s.a + 50                                  # 5 steps of 10 frames: 0 as the narrator reaches "fired"
    mb.key_countdown(B["countdown"], s.a, 10)
    # older paper: two pushes, the crew's answers, the mark where they cut the trim, the long flat line, a short gold step
    R = B["rec"]
    ev = [(s.a - 360, "down", 1.0), (s.a - 318, "up", 0.8), (s.a - 262, "down", 1.0), (s.a - 226, "up", 0.15), (s.a - 196, "mark", 0.8),
          (s.a - 16, "up", 0.12), (fired, "down", 1.0, 18)]
    mb.trace(R, ev, s.a, x0=-0.06, speed=0.0012, y0=0.055)
    for f, v in ((s.a, 0.0), (fired - 1, 0.0), (fired + 5, 1.0)):
        mb.key_box(B["box"], f, v)
    p = mb.view_pose("TAPE", "five")
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.16, orbit=6, pan=(-0.13, 0, -0.01)), nudge(p, push=-0.02, orbit=-2, pan=(-0.13, 0, -0.01)))
    words.say(cam, s.a, s.text, W("seconds", s.a), hide=s.b, cut=True)
    words.check(scene)


# ============================================================================= b_addis: shots 107, 108 (a card), one move


def scene_b_addis(scene):
    import maxmaps
    s, card = S(107), S(108)
    M = maxmaps.build_map("ETHIOPIA", scene)
    stop = W("about", s.a)
    maxmaps.key_line(M, s.a + 4, stop)
    maxmaps.key_stop(M, stop, dur=20)
    p = _pose(maxmaps.VIEWS["ETHIOPIA"][0])
    cam = seq.Cam(scene, "cam_107", lens=p["lens"], fstop=p["fstop"]).cut(s.a)
    cam.drift(s.a, card.last, nudge(p, push=0.02, orbit=4), nudge(p, push=-0.34, orbit=-6))
    words.say(cam, s.a, s.text, W("five", s.a), hide=s.b, cut=True, ink=True, edge=0.05, follow=True)
    seq.hold(scene, 107, 108)                         # the plain navy card covers the picture; the camera goes on
    words.check(scene)


# ============================================================================= b_reports: shot 109


def sway(P, pts):
    """Tip the balance through [(frame, degrees), ...]; its pans stay level."""
    for f, d in pts:
        a = math.radians(d)
        seq.keys(P["beam"], "rotation_euler", [(f, (0, a, 0))])
        for h in P["pans"]:
            seq.keys(h, "rotation_euler", [(f, (0, -a, 0))])


def scene_b_reports(scene):
    import maxdocs as md
    s = S(109)
    beat = s.beats[0]
    P = md.build_docs("REPORTS", scene)
    dis = W("disagree", s.a)
    started = W("started", beat.f)
    sway(P, [(dis - 6, 0), (dis + 30, 4.5), (W("speed", s.a), -3.5), (W("mattered", s.a), 3.0), (W("about", beat.f), 0.0)])
    md.key_line(P, W("what", beat.f), started + 8)
    v = _pose(md.VIEWS["REPORTS"][0])
    cam = seq.Cam(scene, "cam_109", lens=v["lens"], fstop=v["fstop"]).cut(s.a)
    cam.path([(s.a, nudge(v, push=-0.22, orbit=5, pan=(0, 0.03, 0))), (beat.f - 10, nudge(v, push=-0.15, orbit=1, pan=(0, 0.03, 0))),
              (s.last, nudge(v, push=0.10, orbit=-3, pan=(0, -0.02, 0)))])
    words.say(cam, s.a, s.text, W("investigators", s.a) + 3, hide=s.b, ink=True, edge=0.05, follow=True)
    words.say(cam, s.a, beat.text, beat.f + 2, hide=s.b, ink=True, edge=0.05, follow=True, y=0.335)
    words.check(scene)


SCENES = [
    seq.Scene("b_fast", (102,), scene_b_fast, "DECK"),
    seq.Scene("b_wheel", (103,), scene_b_wheel, "DECK"),
    seq.Scene("b_both", (104,), scene_b_both, "BENCH"),
    seq.Scene("b_switch", (105,), scene_b_switch, "DECK"),
    seq.Scene("b_again", (106,), scene_b_again, "BENCH"),
    seq.Scene("b_addis", (107, 108), scene_b_addis, "TABLE"),
    seq.Scene("b_reports", (109,), scene_b_reports, "DESK"),
]

if __name__ == "__main__":
    seq.parts_main(8)
