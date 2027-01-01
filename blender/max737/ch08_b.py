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
beside it), sway() (the balance tips one way, then the other, and comes level),
red_pointer() (the trim pointer in the nose-down red), taller() (the shared line on the report covers in taller letters).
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
TRIM_UNITS = 2.3                 # well below the green band; the figure is from memory of the accident report, not checked here


def _pose(v):
    """A set's view tuple (name, target, az, dist, height, lens, fstop) as a pose."""
    return pose(v[1], v[2], v[3], v[4], lens=v[5], fstop=v[6])


# ============================================================================= b_fast: shot 102


def red_pointer(D):
    """The trim indicator's pointer in the nose-down red."""
    for o in [D["trim_ptr"]] + list(D["trim_ptr"].children_recursive):
        if o.type == "MESH":
            for i in range(len(o.data.materials)):
                o.data.materials[i] = words.glow(words.RED)


def scene_b_fast(scene):
    import flightdeck as FD
    import flightdeck_parts as fp
    s = S(102)
    D = FD.build_deck("DECK", scene)
    FD.show_option(D, 0, 1)
    FD.key_trim_index(D, 0, TRIM_UNITS)
    very, nose = W("very", s.a), W("nose", s.a)
    for f, v in ((s.a, 334), (s.a + 28, 352), (s.last, 358)):
        FD.key_tape(D, f, v, linear=True)
    red_pointer(D)

    tape, trim = FD.view("display"), FD.view("trim")
    at = fp.arc(D["trim_th"](TRIM_UNITS + 1.2), -0.120)[0]             # just aft of the pointer
    a = nudge(tape, push=-0.06, pan=(-0.03, 0, 0.040))
    c = pose(at, trim["az"] - 8, trim["dist"] * 0.95, trim["height"] * 1.32, trim["lens"], trim["fstop"])
    mid = [(p + q) / 2 for p, q in zip(a["target"], at)]                # halfway the camera stands back: the move stays calm
    mid[2] += 0.06                                                      # and looks a little high: the tape stays below the words
    b = pose(mid, 97, 0.86, 0.50, 44, 8.0)
    cam = seq.Cam(scene, "cam_102", lens=48, fstop=8.0).cut(s.a)
    cam.path([(s.a, a), (nose + 10, b), (s.last, c)])
    words.say(cam, s.a, s.text, [very - 4, W("already", s.a) + 9], hide=s.b, cut=True, follow=True, edge=0.05, align="LEFT", x=-0.82)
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
    FD.key_cutout(D, 0, cutout=True)                  # the crew cut the electric trim in shot 101: the covers stand open
    FD.key_handle(D, 0, True)
    tried = W("tried", s.a)
    strain(D, tried - 8, lock - 4, 2)
    FD.key_lock(D, lock, True, dur=18)
    arrow = turn_arrow(D)
    seq.appear(arrow, tried - 8)
    seq.vanish(arrow, lock + 2)
    lamp = e2f.area_light("wheel_soft", (-1.10, 0.02, 1.35), (-0.19, 0.34, 0.80), (0.7, 0.5), 9, (1.0, 0.93, 0.84), D["col"])
    lamp.visible_camera = False

    p = FD.view("wheel")
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.62, orbit=5, pan=(0, 0, 0.035)), nudge(p, push=-0.48, orbit=-6, pan=(0, 0, 0.035)))
    L = dict(hide=s.b, cut=True, edge=0.05, follow=True)
    words.say(cam, s.a, s.text, W("trim", s.a), y=0.415, **L)
    words.say(cam, s.a, s.beats[0].text, W("wouldn't", s.a), y=0.340, **L)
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
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.40, orbit=8, pan=(0.01, 0, 0.045)), nudge(p, push=-0.30, orbit=-4, pan=(0.01, 0, 0.045)))
    words.say(cam, s.a, s.text, [W("both", s.a), more], hide=s.b, cut=True, edge=0.05, y=0.42, follow=True)
    words.check(scene)


# ============================================================================= b_switch: shot 105


def scene_b_switch(scene):
    import flightdeck as FD
    s = S(105)
    D = FD.build_deck("DECK", scene)
    FD.show_option(D, 0, 1)
    FD.key_trim_index(D, 0, TRIM_UNITS)
    FD.key_cutout(D, W("switched", s.a), cutout=False)
    p = dict(FD.view("switches"), fstop=22.0)          # stopped down: the words stand well in front of the panel
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.30, orbit=10, pan=(0, 0.022, 0.016)), nudge(p, push=-0.14, orbit=-3, pan=(0, 0.022, 0.016)))
    words.say(cam, s.a, s.text, W("electric", s.a), hide=s.b, cut=True, edge=0.05, follow=True, near=0.3)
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
    mb.trace(R, ev, s.a, x0=-0.06, speed=0.0012, y0=0.072, w=0.0056)
    for f, v in ((s.a, 0.0), (fired - 1, 0.0), (fired + 5, 1.0)):
        mb.key_box(B["box"], f, v)
    p = mb.view_pose("TAPE", "five")
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.30, orbit=6, pan=(-0.13, 0, 0.058)), nudge(p, push=-0.18, orbit=-2, pan=(-0.13, 0, 0.058)))
    words.say(cam, s.a, s.text, W("seconds", s.a), hide=s.b, cut=True, edge=0.05, follow=True, y=0.415)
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
    cam.drift(s.a, card.last, nudge(p, push=0.16, orbit=4, pan=(0.022, 0.006, 0)), nudge(p, push=-0.24, orbit=-6, pan=(0.022, 0.006, 0)))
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


def taller(P, k=1.3):
    """The shared line on both covers in taller letters (40 px at 1080p at the end of the move), its highlighter with it."""
    for c in P["covers"]:
        b = c["band"]
        ys = [v.co.y for v in b.data.vertices]
        mid = (min(ys) + max(ys)) / 2
        text = next(o for o in c.root.children if o.type == "FONT" and "MCAS" in o.data.body)
        for o, y in ((b, 0.0), (text, text.location.y)):
            o.location.y = mid + (y - mid) * k
            o.scale.y *= k


def scene_b_reports(scene):
    import desk
    import maxdocs as md
    s = S(109)
    beat = s.beats[0]
    # the set's desk without the laptop, the file stack and the hard hat: the words and the balance need it quiet there
    D = desk.build_desk(None, dressing="none", calendar=False, planner=False, **md.LIGHT)
    desk.plant(-0.50, 0.31)
    desk.mug(-0.46, 0.14, turn=200)
    desk.pen_cup(0.50, 0.33)
    P = md.build_docs("REPORTS", scene, D=D)
    for o in scene.objects:                       # the task lamp's arm would reach in front of the words
        if o.type != "LIGHT" and o.name.startswith("lamp"):
            o.hide_render = o.hide_viewport = True
    dis = W("disagree", s.a)
    started = W("started", beat.f)
    sway(P, [(dis - 6, 0), (dis + 30, 4.5), (W("speed", s.a), -3.5), (W("mattered", s.a), 3.0), (W("about", beat.f), 0.0)])
    taller(P)
    md.key_line(P, W("what", beat.f), started + 8)
    # the balance stands a little farther back than the set puts it, so that the words have plain desk behind them at the end
    bal = P["scale"].root
    bal.location.y += 0.095
    bal.scale = (0.9,) * 3
    lens = md.VIEWS["REPORTS"][0][5]

    def view(height, elev, y, az):
        """A view `height` meters high of the desk point (0, y), from `elev` degrees above the desk."""
        d, e = height * lens / seq.SENSOR_H, math.radians(elev)
        return pose((0, y, P["D"]["top"] + 0.01), az, d * math.cos(e), d * math.sin(e), lens, 8.0)

    cam = seq.Cam(scene, "cam_109", lens=lens, fstop=8.0).cut(s.a)
    cam.path([(s.a, view(0.63, 42, 0.02, 94)), (W("speed", s.a), view(0.59, 44, 0.022, 91)), (W("disagree", beat.f), view(0.385, 72, -0.108, 89)),
              (s.last, view(0.342, 75, -0.108, 88))])
    L = dict(hide=s.b, cut=True, ink=True, edge=0.05, follow=True)
    words.say(cam, s.a, s.text, s.a + 3, y=0.415, **L)
    words.say(cam, s.a, beat.text, beat.f + 2, y=0.340, **L)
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
