"""GPS Down (video 17, photoreal remake), chapter 6 "Day 2: what time is it?", part a: shots 100-107 (local frames 0-1011).

Scenes (shots):
  a_pinclock (100)       TABLE     the map pin goes away, the clock takes the middle; the day bar starts big in the center
  a_towers   (101-104)   OUTDOORS  SHOWPIECE: a sweep along three towers whose second hands tick together; the colored
                                   time slots between them; along the lit cable from the GPS puck; the cable goes dead
                                   and the clock ticks on
  a_two      (105)       BENCH     SHOWPIECE, one move: the lab atomic clock, then down to the tiny crystal can
  a_cover    (106)       DESK      the report cover, a gold REAL tag on it
  a_days     (107)       DESK      the strip of days 1 to 30: day 1 turns green, its card beside it

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch06.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch06 --stills --scene a_towers --jobs 1

On-screen words are the timeline's strings: mid-air (hud.words) on the TABLE, OUTDOORS and on the BENCH, printed on the
cover, the tag and a card on the DESK.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(6)
S = CH.shot
W = CH.W


def desk_pose(target, width, elev=62.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters of the desk at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev)), lens=lens, fstop=fstop)


# ============================================================================= a_pinclock: shot 100


def scene_a_pinclock(scene):
    import hud
    import tablebits as tb
    s = S(100)
    d = tb.build_tablebits("PINCLOCK")
    # it looks a little high while the big day bar is up (the bar stands clear of the models), then settles on them
    cam = seq.Cam(scene, "cam_100", lens=50, fstop=2.8).cut(s.a)
    cam.path([(s.a, pose((0.0, -0.10, 0.250), 95, 1.64, 0.10)), (s.a + 28, pose((0.0, -0.10, 0.242), 93.5, 1.61, 0.10)),
              (s.a + 72, pose((0.0, -0.105, 0.172), 91, 1.56, 0.165)), (s.last, pose((0.0, -0.11, 0.176), 87, 1.47, 0.14))])
    # side by side; on "the real problem" the clock comes to the middle and the pin draws back; on "maps" the pin is gone
    f0, f1 = W("now") + 4, W("problem") + 14
    tb.stage(d, 0, s.a)
    tb.stage(d, 0, f0)
    tb.stage(d, 1, f1)
    root = d["st_pin"]
    small = tuple(root.scale)
    g = W("maps") - 12
    seq.keys(root, "scale", [(g, small), (g + 16, (0.001,) * 3)])
    for o in [root] + list(root.children_recursive):
        for p in ("hide_render", "hide_viewport"):
            seq.step(o, p, g + 16, False, True)
    # the clock runs: one tick a second
    sec = 12
    tb.set_clock(d["clock"], hours=10.15, seconds=sec, frame=s.a)
    for f in range(s.a + 15, s.b, 30):
        tb.set_clock(d["clock"], seconds=sec, frame=f)
        sec += 1
        tb.set_clock(d["clock"], seconds=sec, frame=f + 3)
    hud.daybar(cam, scene, s.a, s.b, 2, tag="SCENARIO", big=True, ink=True, edge=0.05)
    hud.words(cam, s.a, s.text, W("real"), hide=s.b, cut=True, bar="SCENARIO", ink=True, y=0.27)
    hud.check(scene)


# ============================================================================= a_towers: shots 101-104


def scene_a_towers(scene):
    import hud
    import towers as TW
    R = TW.build_towers("ROW", scene)
    a, b, c, d = (S(n) for n in (101, 102, 103, 104))
    TW.tick(R, a.a, d.b, start=(10, 10, 0.0))
    TW.run_cable(R, a.a, d.b, speed=3.0)

    # 101: from beside the first clock, the other two behind it in line, round to the front of all three
    cam = seq.Cam(scene, "cam_101", lens=28, clip=TW.CLIP).cut(a.a)
    cam.path([(a.a, pose((-13.0, -1.0, 10.5), 140, 27.0, -7.0, lens=28)),
              (a.a + 82, pose((0.0, 0.0, 15.6), 99, 61.0, -10.4, lens=28)),
              (a.last, pose((0.0, 0.0, 15.4), 90, 56.0, -10.4, lens=28))])
    lines = a.text.partition(" 1 ")                          # on one line it would shrink to 39 px
    hud.words(cam, a.last, [lines[0], "1 " + lines[2]], W("time", a.a), hide=a.b, cut=True, edge=0.05, y=0.42)

    # 102: the slots light up and run between the towers; the camera travels along under them
    TW.set_value(R, "slots", 0.0, b.a + 2)
    TW.set_value(R, "slots", 1.0, b.a + 14)
    TW.run_slots(R, b.a, b.b, speed=5.0)
    cam = seq.shot_cam(scene, b, pose((-6.0, 0.0, 16.8), 60, 46.0, -11.5, lens=28), pose((3.0, 0.0, 17.4), 74, 42.0, -12.4), clip=TW.CLIP)
    hud.words(cam, b.a, b.text, W("share", b.a), hide=b.b, cut=True, edge=0.05, y=0.42)

    TW.set_value(R, "slots", 1.0, b.last)
    TW.set_value(R, "slots", 0.0, b.b)                       # gone on the cut: they would hang into shot 104

    # 103: close on the puck, then back and up along the cable until the clock's foot comes in
    px, py, pz = R["pucks"][1]
    cam = seq.Cam(scene, "cam_103", lens=40, fstop=4.0, clip=TW.CLIP).cut(c.a)
    cam.path([(c.a, pose((px - 0.1, py, pz + 0.10), 118, 2.7, 0.05, lens=40, fstop=4.0)),
              (c.a + 26, pose((px - 0.2, py, pz + 0.16), 114, 3.0, -0.02, lens=40, fstop=4.0)),
              (c.last, pose((1.9, -3.4, 2.65), 99, 7.0, -0.95, lens=32, fstop=8.0))])
    hud.words(cam, c.a, c.text, W("time", c.a), hide=c.b, cut=True, edge=0.05, y=0.40)

    # 104: on "quiet" the light in the cable dies; the clock goes on ticking
    q = W("quiet", d.a)
    TW.set_value(R, "gps", 1.0, c.a)
    TW.set_value(R, "gps", 1.0, q)
    TW.set_value(R, "gps", 0.0, q + 14)
    cam = seq.shot_cam(scene, d, pose((-3.4, -2.0, 5.6), 84, 15.6, -3.6, lens=26), pose((-3.1, -2.0, 5.4), 92, 13.8, -3.2), clip=TW.CLIP)
    hud.words(cam, d.a, d.text, [q, W("coasts", d.a)], hide=d.b, cut=True, edge=0.05, x=-0.80, align="LEFT", y=0.36)
    hud.check(scene)


# ============================================================================= a_two: shot 105


def scene_a_two(scene):
    import clocks
    import clocks_parts as cp
    import hud
    s = S(105)
    beat = s.beats[0]
    C = clocks.build_clocks("CLOCKS")
    cp.text_steps(C["atomic"]["display"], [(0, "10:24:36")] + [(s.a + 12 + 30 * i, f"10:24:{37 + i}") for i in range(6)])
    t = clocks.TOP
    cam = seq.Cam(scene, "cam_105", lens=50, fstop=5.6, clip=(0.01, 60.0)).cut(s.a)
    arrive = beat.f + 26
    cam.path([(s.a, pose((-0.10, -0.12, t + 0.165), 112, 1.22, 0.10, lens=50, fstop=5.6)),
              (beat.f - 6, pose((-0.09, -0.12, t + 0.160), 102, 1.08, 0.09, lens=50, fstop=5.6)),
              (arrive, pose((0.264, -0.216, t + 0.0155), 74, 0.150, 0.040, lens=50, fstop=14.0)),
              (s.last, pose((0.266, -0.217, t + 0.0160), 58, 0.118, 0.028, lens=50, fstop=16.0))])
    hud.words(cam, s.a, s.text, W("good", s.a), hide=beat.f - 4, edge=0.05, y=0.40, name="good_clock")
    hud.words(cam, arrive, beat.text, arrive - 4, hide=s.b, cut=True, edge=0.05, y=0.40, name="cheap_clock")
    hud.check(scene)


# ============================================================================= a_cover: shot 106


def scene_a_cover(scene):
    import desk
    import forecast as fc
    s = S(106)
    z = desk.build_desk(None, dressing="back", mug_at=(-0.36, 0.10), calendar=False, planner=False, shelf=False)["top"]
    real, year, title = s.text.split(" · ")
    p = fc.report([year, title], w=0.246, name="a_cover", color="navy", size=0.0345).at(0.045, -0.115, z + 0.0004, turn=-3)
    tag = fc.tag(real, gold=True, size=0.0285, h=0.052, name="a_real").at(-0.130, -0.036, z + p["top"] + 0.001, turn=5)
    seq.slide(tag.root, s.a - 2, s.a + 12, (-0.30, 0.03, 0.0))
    seq.shot_cam(scene, s, desk_pose((0.0, -0.118, z), 0.46, 62, 94), desk_pose((0.004, -0.122, z), 0.415, 66, 88), clip=(0.03, 60.0))


# ============================================================================= a_days: shot 107


def scene_a_days(scene):
    import desk
    import forecast as fc
    import gpscharts as gc
    s = S(107)
    z = desk.build_desk(None, dressing="back", mug_at=(-0.42, 0.14), calendar=False, planner=False, shelf=False)["top"]
    # the same strip as in part b (108, 109), so the cut to it matches: its two branches lie there blank already
    p = gc.month_timeline().at(0.0, gc.AT, z + 0.0004, turn=0.8)
    fc.key_show(p["green"], W("day", s.a) - 2)
    card = fc.tag(s.text, size=0.0300, h=0.056, name="a_day1").at(-0.168, gc.AT + 0.113, z + 0.0004, turn=1.5)
    seq.slide(card.root, s.a + 2, s.a + 16, (-0.36, 0.02, 0.0))
    seq.shot_cam(scene, s, desk_pose((-0.165, gc.AT + 0.030, z), 0.48, 60, 84), desk_pose((-0.190, gc.AT + 0.040, z), 0.405, 64, 90), clip=(0.03, 60.0))


SCENES = [
    seq.Scene("a_pinclock", (100,), scene_a_pinclock, "TABLE"),
    seq.Scene("a_towers", (101, 102, 103, 104), scene_a_towers, "OUTDOORS"),
    seq.Scene("a_two", (105,), scene_a_two, "BENCH"),
    seq.Scene("a_cover", (106,), scene_a_cover, "DESK"),
    seq.Scene("a_days", (107,), scene_a_days, "DESK"),
]

if __name__ == "__main__":
    seq.parts_main(6)
