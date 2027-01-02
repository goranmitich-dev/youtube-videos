"""737 MAX (video 14, photoreal remake), chapter 2, part a: shots 12-22, chapter-local frames 0-1952 (see seq.py).

Scenes, one .blend each:
  a_race      TABLE, the old 737's desk model; the rival rolls in, its fuel gauge drops        shots 12, 13
  a_order     TABLE, the order book opens, a tray of small jets slides to the rival             shot 14
  a_doors     TABLE, doors A and B; A opens on a blueprint and a ten-year calendar              shot 15
  a_turn      HANGAR, the old 737 on the turntable, the placard B is stamped                    shot 16 (showpiece)
  a_caps      TABLE, hundreds of captain's caps                                                 shot 17
  a_course    TABLE, the laptop's short course, then the simulator crossed out                  shot 18 (showpiece from its beat)
  a_sim       TABLE, slow orbit round the simulator, its price tag and the crossed-off days     shot 19 (showpiece)
  a_promise   TABLE, the brass plaque, three lines struck one after another                     shot 20
  a_contract  DESK, the contract, its clause highlighted                                        shot 21
  a_require   DESK, the project form, the requirement filled in, arrows to the blank boxes      shot 22

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch02.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch02 --stills --scene a_turn --jobs 1

On-screen words are the timeline's `text` fields: words.say in ink on TABLE and DESK, with a dark edge in the hangar.
Printed on a prop instead: CHOSEN (the placard's stamp), the three lines of shot 20 (the plaque), both lines of shot 21 (the page).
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

CH = seq.chapter(2)
S = CH.shot
W = CH.W


def ink(cam, frame, text, show, **kw):
    """The words in the bright rooms: dark ink with a thin pale rim."""
    return words.say(cam, frame, text, show, **dict({"ink": True, "edge": 0.05, "cut": True}, **kw))


def models(state, scene, **options):
    """maxtable's room and models, and a function that gives its views as poses."""
    import maxtable as mt
    T = mt.build_models(state, scene, **options)
    return mt, T, lambda name: pose(*mt.view(state, name))


def at(p, **kw):
    """A pose with some of its numbers replaced."""
    return dict(p, **kw)


def travel(scene, s, pts, **kw):
    """One eased camera through [(frame, pose), ...], cut in at the shot's start."""
    p = pts[0][1]
    cam = seq.Cam(scene, f"cam_{s.n}", lens=p["lens"], fstop=p["fstop"], **kw)
    cam.cut(s.a)
    return cam.path(pts)


def bold_arrow(t):
    """The font's arrow is a hairline beside the bold capitals: hide that one character (and its rim) and lay a flat arrow of
    the letters' weight in its place, on the line's own text object, so that it appears and leaves with the words."""
    import bpy
    import e2f
    import hud
    body = t.data.body
    i = body.index("\u2192")
    clear = seq.flat_mat("ch02_no_ink", (0, 0, 0), 0.0, alpha=0.0)
    kids = [o for o in t.children if o.type == "FONT"]
    for o in [t] + kids:
        o.data.materials.append(clear)
        o.data.body_format[i].material_index = len(o.data.materials) - 1
    k = t.data.size
    cap = hud.measure("H")[1] * k
    mid = (hud.measure(body[:i].strip())[0] - hud.measure(body[i + 1:].strip())[0]) * k / 2

    def arrow(name, grow, z, mat):
        L, s, hd, hh, g = 0.62 * cap, 0.085 * cap + grow, 0.46 * cap, 0.31 * cap, grow
        pts = [(-L - g, -s), (L - hd, -s), (L - hd, -hh - 1.6 * g), (L + 1.8 * g, 0), (L - hd, hh + 1.6 * g), (L - hd, s), (-L - g, s)]
        if g:
            pts = [(x - g if 1 < n < 5 and n != 3 else x, y) for n, (x, y) in enumerate(pts)]
        me = bpy.data.meshes.new(name)
        me.from_pydata([(mid + x, cap * 0.47 + y, z) for x, y in pts], [], [tuple(range(7))])
        me.materials.append(mat)
        o = e2f.link(bpy.data.objects.new(name, me))
        o.parent = t
        o["hud"] = 1
        return seq.camera_only(o)

    arrow("arrow_ink", 0.0, cap * 0.004, t.data.materials[0])
    if kids:
        arrow("arrow_rim", cap * 0.07, -cap * 0.012, kids[0].data.materials[0])


# ============================================================================= a_race: shots 12, 13


def scene_a_race(scene):
    s12, s13 = S(12), S(13)
    mt, T, v = models("RACE", scene)
    roll = W("launched", s13.a)
    mt.key_roll(T, roll - 22, roll + 40)
    mt.key_gauge(T, W("burned", s13.a), W("less", s13.a) - W("burned", s13.a))

    p = v("old")
    cam = seq.shot_cam(scene, s12, nudge(p, orbit=-7), nudge(p, push=0.07, orbit=3))
    ink(cam, s12.a, s12.text, [s12.a, W("had")], hide=s12.b, y=0.42)

    both = v("both")
    near = at(both, target=(0.245, -0.02, 0.155), az=97, dist=1.16, height=0.16, fstop=3.2)
    cam = travel(scene, s13, [(s13.a, nudge(both, push=-0.04, orbit=-4)), (roll + 44, both), (s13.last, near)])
    ink(cam, s13.last, s13.text, [W("A320", s13.a), W("fifteen", s13.a)], hide=s13.b, y=0.42)
    words.check(scene)


# ============================================================================= a_order: shot 14


def scene_a_order(scene):
    s = S(14)
    mt, T, v = models("ORDER", scene)
    mt.key_open(T, s.a + 6, 24)
    buy = W("about", s.a)
    mt.key_slide(T, W("customers", s.a), W("hundreds", s.a) + 8)
    wide = v("wide")
    cam = travel(scene, s, [(s.a, v("book")), (buy, wide), (s.last, nudge(wide, push=0.04, orbit=3))])
    ink(cam, buy, s.text, buy, hide=s.b, align="LEFT", x=-0.82, y=0.40)
    words.check(scene)


# ============================================================================= a_doors: shot 15


def scene_a_doors(scene):
    s = S(15)
    b = s.beats[0]
    mt, T, v = models("DOORS", scene)
    mt.key_door(T, b.f - 4, 20)
    mt.key_calendar(T, b.f + 14, W("years", s.a))
    p = at(v("doors"), target=(0.0, 0.0, 0.245), dist=2.02)
    q = at(p, target=(-0.350, 0.0, 0.185), az=88, dist=1.40)        # door A to the right of the middle: the words get the wall on its left
    cam = travel(scene, s, [(s.a, nudge(p, orbit=4)), (b.f - 6, p), (s.last - 20, q), (s.last, nudge(q, push=0.02))])
    ink(cam, s.a, s.text, W("two", s.a), hide=b.f, cut=False, y=0.42)
    ink(cam, s.last, b.text, [W("brand-new", s.a), W("takes", s.a)], hide=s.b, y=0.36, align="LEFT", x=-0.82, follow=True)
    words.check(scene)


# ============================================================================= a_turn: shot 16, showpiece


def scene_a_turn(scene):
    import airport as AP
    s = S(16)
    chosen, second = s.beats
    A = AP.build_airport("HANGAR", scene, letter="B", stamp=chosen.text)
    AP.turn(A, s.a, s.last, 52, -40)
    AP.stamp(A, W("picked", s.a))
    wide, card = AP.view_pose("HANGAR", "turn"), AP.view_pose("HANGAR", "placard")
    # a crane move: from high up (so that the roof lamps are not behind the words) down to the placard
    p0 = at(nudge(wide, orbit=18), height=13.0)
    mid = at(nudge(wide, push=0.16, orbit=13, pan=(3.5, -2.0, -0.7)), height=10.2)            # the whole aircraft stays in view while it turns
    p1 = nudge(at(card, dist=6.4, fstop=None), pan=(0, 0, -0.24))
    cam = travel(scene, s, [(s.a, p0), (W("737", s.a) + 14, mid), (chosen.f - 2, p1), (s.last, nudge(p1, push=0.08, orbit=-5))], clip=AP.CLIP)
    ln = dict(edge=0.05, cut=True)
    words.say(cam, s.a, s.text, [W("new", s.a), W("first", s.a)], hide=second.f, edge=0.05, y=0.42)
    words.say(cam, second.f, second.text, second.f + 2, hide=s.b, y=0.42, **ln)
    words.check(scene)


# ============================================================================= a_caps: shot 17


def scene_a_caps(scene):
    s = S(17)
    mt, T, v = models("CAPS", scene)
    p = pose((-0.10, -0.25, 0.050), 101, 0.74, 0.19, 50, 2.8)
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.05, orbit=-9, pan=(0.12, 0, 0)))
    ink(cam, s.a, s.text, W("thousands", s.a), hide=s.b, y=0.42)
    words.check(scene)


# ============================================================================= a_course: shot 18


def scene_a_course(scene):
    s = S(18)
    b = s.beats[0]
    mt, T, v = models("COURSE", scene)
    mt.key_bar(T, W("switch", s.a), W("computer", s.a) + 12)
    mt.key_x(T, W("time", s.a), 16)
    lap, both = v("laptop"), v("both")
    lap = at(lap, target=(-0.255, -0.05, 0.105))
    cam = travel(scene, s, [(s.a, nudge(lap, orbit=-6)), (W("computer", s.a), nudge(lap, push=0.05)), (W("time", s.a) + 4, both), (s.last, nudge(both, push=0.06, orbit=5))])
    bold_arrow(ink(cam, s.a, s.text, W("same", s.a), hide=s.b, y=0.43)[0])
    ink(cam, s.last, b.text, b.f, hide=s.b, y=0.35)
    words.check(scene)


# ============================================================================= a_sim: shot 19, showpiece


def scene_a_sim(scene):
    s = S(19)
    mt, T, v = models("SIM", scene)
    a = s.a
    for f, kw in ((a, dict(pitch=-2.0, roll=1.0)), (a + 48, dict(pitch=4.5, roll=-2.5, heave=0.005)), (a + 98, dict(pitch=-3.5, roll=3.0, yaw=2.5, surge=0.004)),
                  (a + 148, dict(pitch=3.0, roll=-2.0, yaw=-2.0, heave=0.004)), (s.b + 6, dict())):
        mt.key_motion(T, f, **kw)
    off = W("pilots", a)
    for i in range(10):
        mt.key_cross(T, i, off + 7 * i)
    p0 = pose((0.075, -0.02, 0.150), 124, 1.08, 0.20, 50, 4.0)
    p1 = pose((0.112, -0.02, 0.135), 84, 1.15, 0.23, 50, 4.0)
    cam = seq.shot_cam(scene, s, p0, p1)
    ink(cam, s.last, s.text, [W("days", a), W("cost", a)], hide=s.b, align="RIGHT", x=0.82, y=0.42)
    words.check(scene)


# ============================================================================= a_promise: shot 20


def scene_a_promise(scene):
    s = S(20)
    mt, T, v = models("PROMISE", scene, lines=tuple(s.text.split(" · ")))
    for i, w in enumerate(("plane", "pilots", "simulator")):
        mt.key_line(T, i, W(w, s.a))
    p = v("plaque")
    seq.shot_cam(scene, s, nudge(p, orbit=7, push=-0.06), nudge(p, orbit=-5, push=0.06))
    words.check(scene)


# ============================================================================= a_contract: shot 21


def scene_a_contract(scene):
    import maxpapers as mp
    s = S(21)
    clause, source = s.text.split(" · ")
    P = mp.build_papers("CONTRACT", scene, clause=clause, source=source)
    mp.key_highlight(P, W("million", s.a), W("plane", s.a) + 6)
    main, close = (pose(*x[1:]) for x in P["views"])
    end = nudge(at(close, dist=close["dist"] * 1.25, height=close["height"] * 1.25), pan=(0, -0.024, 0))     # the source line above the captions
    travel(scene, s, [(s.a, nudge(main, orbit=5)), (W("give", s.a), nudge(end, orbit=1)), (s.last, nudge(end, push=0.04, orbit=-3))])
    words.check(scene)


# ============================================================================= a_require: shot 22


def scene_a_require(scene):
    import maxpapers as mp
    s = S(22)
    b = s.beats[0]
    P = mp.build_papers("REQUIRE", scene, lines=tuple(S(20).text.split(" · ")))
    mp.key_fill(P, s.a + 4, W("requirement", s.a) + 6)
    mp.key_arrows(P, b.f, W("shaped", s.a) + 8)
    main = pose(*P["views"][0][1:])
    p = nudge(main, push=-0.04, pan=(-0.090, -0.024, 0))         # the page to the right, its last row above the captions
    cam = seq.shot_cam(scene, s, nudge(p, orbit=3), nudge(p, push=0.05, orbit=-3))
    left = dict(align="LEFT", x=-0.82)
    ink(cam, s.a, s.text, W("project", s.a), hide=s.b, y=0.36, width=0.30, **left)
    ink(cam, s.a, b.text, W("shaped", s.a), hide=s.b, y=0.14, width=0.28, **left)
    words.check(scene)


SCENES = [
    seq.Scene("a_race", (12, 13), scene_a_race, "TABLE"),
    seq.Scene("a_order", (14,), scene_a_order, "TABLE"),
    seq.Scene("a_doors", (15,), scene_a_doors, "TABLE"),
    seq.Scene("a_turn", (16,), scene_a_turn, "HANGAR"),
    seq.Scene("a_caps", (17,), scene_a_caps, "TABLE"),
    seq.Scene("a_course", (18,), scene_a_course, "TABLE"),
    seq.Scene("a_sim", (19,), scene_a_sim, "TABLE"),
    seq.Scene("a_promise", (20,), scene_a_promise, "TABLE"),
    seq.Scene("a_contract", (21,), scene_a_contract, "DESK"),
    seq.Scene("a_require", (22,), scene_a_require, "DESK"),
]

if __name__ == "__main__":
    seq.parts_main(2)
