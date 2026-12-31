"""GPS Down (video 17, photoreal remake), chapter 6 "Day 2: what time is it?", part b: shots 108-115.

Frames here are chapter-local (see seq.py). Seven scenes, one .blend each:
  b_days    DESK, the 30-day strip turns amber, the handoff breaks between two towers; the fork   shots 108, 109
  b_line    DESK, the report page, its one sentence highlighted                                   shot 110
  b_real16  DESK, the gold REAL card                                                              shot 111
  b_netwall STATION, the phone company's network wall, the alarm lamps come on                    shot 112
  b_backup  BENCH, the backup clock module in the rack, steady green                              shot 113
  b_bars    TABLE, the short bar (14 hours), then the long one (4 days)                           shot 114
  b_pager   BENCH, the pager on the nightstand buzzing (showpiece, one push with parallax)        shot 115

  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch06 --stills --scene b_days --jobs 1

On-screen words are the timeline's strings; " · " starts a new line.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(6)
S = CH.shot


def _parts(text):
    return text.split(" · ")


# ============================================================================= 108, 109: the strip and the fork


def scene_b_days(scene):
    import math
    import bpy
    import e2f
    import desk
    import desk_props as dp
    import forecast as fc
    import gpscharts as gc
    import tablebits as tb
    import hud
    seq.fix_path()
    s8, s9 = S(108), S(109)

    D = desk.build_desk(None, dressing="none", calendar=False, planner=False, mug_at=(-0.62, 0.20))
    top = D["top"]
    AT = -0.135
    p = gc.month_timeline().at(0.0, AT, top + 0.0004)

    # ---- 108: days 2..6 turn amber one after another
    a0 = CH.W("second", after=s8.a)
    fc.set_shown(p["amber"], True)
    for i, o in enumerate(p["amber"]):
        seq.appear(o, a0 + 5 * i, 7)

    # ---- 108: the inset beside the strip: a phone between two towers, the handoff line breaks, the data bar slows
    col = e2f.collection("b_inset")
    towers = [tb.cell_tower(col, (x, 0.040, top), 0, None, f"b_tower{i}", 0.205) for i, x in enumerate((-0.215, 0.215))]
    ph = tb.phone_model(col, (0.0, 0.040, top), 0, None, "b_phone")
    tip = [(-0.221, 0.040, top + 0.190), (0.209, 0.040, top + 0.190)]
    head = (0.0, 0.030, top + 0.128)
    left = tb.thread(col, tip[0], head, "b_thread_l", sag=0.012, r=0.0028)
    right = tb.thread(col, tip[1], head, "b_thread_r", sag=0.012, r=0.0028)
    drop = CH.W("drop", after=s8.a)
    nxt = CH.W("next", after=s8.a)
    tb.set_thread(left, 1.0, 1.0, frame=s8.a)
    tb.set_thread(left, 1.0, 1.0, frame=drop - 1)
    tb.set_thread(left, 0.0, 0.3, frame=drop + 12)                      # the call drops
    for f, t, g in ((s8.a, 0.0, 0.0), (drop + 4, 0.0, 1.0), (drop + 22, 0.72, 1.0), (drop + 30, 0.20, 0.3), (nxt - 6, 0.20, 1.0),
                    (nxt + 8, 0.66, 1.0), (nxt + 20, 0.05, 0.2), (s8.b - 1, 0.45, 0.9)):
        tb.set_thread(right, t, g, frame=f)

    # the download bar: fast at first, then crawls
    ink = tb.pm("b_bar_track", (0.09, 0.10, 0.12), 0.6)
    blue = tb.pm("b_bar_fill", (0.03, 0.30, 0.85), 0.4, emission=0.6)
    card = dp.emp("b_load", loc=(0.0, -0.027, top + 0.0006))
    dp.slab("b_load_card", 0.150, 0.030, 0.0008, dp.mat("ivory"), card)
    dp.slab("b_load_track", 0.128, 0.011, 0.0006, ink, card, 0, 0, 0.0009)
    fill_root = dp.emp("b_load_fill_root", card, (-0.063, 0.0, 0.0016))
    dp.slab("b_load_fill", 0.126, 0.009, 0.0008, blue, fill_root, 0.063, 0.0, 0.0)
    slows = CH.W("slows", after=s8.a)
    seq.keys(fill_root, "scale", [(s8.a, 0.02), (slows - 22, 0.20)], linear=True, index=0)
    seq.keys(fill_root, "scale", [(slows - 4, 0.56), (slows + 12, 0.62), (s8.b - 1, 0.66)], linear=True, index=0)

    inset = [t["root"] for t in towers] + [ph["root"], card, left["obj"], right["obj"]]
    for o in inset:
        e2f.visible(o, None, s9.a)

    # ---- 109: the two branches fill; the upper one ends red at two weeks, the lower runs amber to day 30
    one, others = s9.beats[0], s9.beats[1]
    fc.set_shown(p["upper"] + p["lower"], True)
    for i, o in enumerate(p["upper"]):
        seq.appear(o, one.f + 4 + 9 * i, 8)
    for i, o in enumerate(p["lower"]):
        seq.appear(o, others.f + 2 + int(2.6 * i), 7)

    def tag(name, text, ink_mat, y, f):
        r = dp.emp(name, loc=(0.02, y, top + 0.0008))
        dp.slab(name + "_card", 0.790, 0.070, 0.0012, dp.mat("ivory"), r)
        fc.T(r, text, 0.048, 0.0, -0.0160, 0.0012, ink_mat, max_w=0.760)
        seq.slide(r, f, f + 12, (1.0, 0.0, 0.0))
        return r

    tag("b_tag_one", one.text, gc.red(), AT + 0.118, one.f - 2)
    tag("b_tag_others", others.text, dp.mat("ink"), AT - 0.120, others.f - 2)

    # ---- cameras
    c8 = seq.Cam(scene, "cam_108", lens=50, fstop=8.0, shift=-0.035)
    c8.cut(s8.a)
    t8 = (0.0, -0.050, top + 0.095)
    c8.drift(s8.a, s8.b - 1, pose(t8, 96, 1.06, 0.74, lens=50, fstop=8.0), pose(t8, 86, 0.99, 0.68, lens=50, fstop=8.0))
    c9 = seq.Cam(scene, "cam_109", lens=55, fstop=9.0, shift=-0.02)
    c9.cut(s9.a)
    t9 = (0.012, AT + 0.005, top)

    def over(width, elev, az, t=t9):
        d = width * 55 / 36.0
        return pose(t, az, d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev)), lens=55, fstop=9.0)

    c9.drift(s9.a, s9.b - 1, over(0.95, 60, 93), over(0.89, 65, 89))

    hud.words(c8, s8.a + 8, s8.text, [s8.a + 4, slows - 4], hide=s8.b, cut=True, ink=True, edge=0.05, y=0.40, follow=True)
    hud.words(c9, CH.W("split", after=s9.a), s9.text, CH.W("experts", after=s9.a) - 8, hide=s9.b, cut=True, ink=True, edge=0.05, y=0.39, follow=True)
    hud.check(scene)


# ============================================================================= 110: the line in the report


def scene_b_line(scene):
    import e2f
    import gpspapers as gp
    seq.fix_path()
    s = S(110)
    parts = gp.build_gpspapers(None, "PAGE", sentence=s.text, heading="", source="")
    never = CH.W("never", after=s.a)
    gp.key_highlight(parts["page"], never - 24, never + 66)
    v = dict((x[0], x[1:]) for x in parts["views"])
    t, az, dist, height, lens, fstop = v["close"]
    cam = seq.Cam(scene, "cam_110", lens=lens, fstop=8.0)
    cam.cut(s.a)
    cam.drift(s.a, s.b - 1, pose((t[0] - 0.006, t[1] + 0.004, t[2]), az + 5, dist * 1.13, height * 1.13, lens=lens, fstop=8.0),
              pose((t[0] + 0.002, t[1], t[2]), az - 2, dist * 0.98, height * 0.98, lens=lens, fstop=8.0))


# ============================================================================= 111: January 2016, again


def scene_b_real16(scene):
    import gpspapers as gp
    seq.fix_path()
    s = S(111)
    date = _parts(s.text)[1]
    parts = gp.build_gpspapers(None, "REALCARD", date=date)
    gp.key_slide(parts["card"], s.a, s.a + 16)
    t, az, dist, height, lens, fstop = parts["views"][0][1:]
    cam = seq.Cam(scene, "cam_111", lens=lens, fstop=8.0)
    cam.cut(s.a)
    cam.drift(s.a, s.b - 1, pose(t, az + 6, dist * 0.90, height * 0.90, lens=lens, fstop=8.0),
              pose(t, az - 2, dist * 0.74, height * 0.74, lens=lens, fstop=8.0))


# ============================================================================= 112: hundreds of alarms


def scene_b_netwall(scene):
    import opsroom as ops
    import hud
    seq.fix_path()
    s = S(112)
    R = ops.build_opsroom("NETWALL")
    ops.settings(scene)
    off = CH.W("set", after=s.a)
    ops.key(R, "wave", [(s.a, 0.0), (off - 6, 0.02), (off + 24, 0.45), (s.b - 14, 0.96), (s.b - 1, 1.0)])
    p0 = ops.view("NETWALL", "wall")
    cam = seq.Cam(scene, "cam_112", lens=p0["lens"], fstop=p0["fstop"])
    cam.cut(s.a)
    # aimed a little high and pulled back, so the board hangs under the three lines of words
    tg, d0 = (p0["target"][0], p0["target"][1], p0["target"][2] + 0.28), p0["dist"]
    cam.drift(s.a, s.b - 1, dict(p0, target=tg, az=96, dist=d0 * 1.17), dict(p0, target=tg, az=85, dist=d0 * 1.06))
    lines = _parts(s.text)
    hundreds = CH.W("hundreds", after=s.a)
    hud.words(cam, s.a + 10, s.text, [s.a + 4, s.a + 4] + [hundreds] + [CH.W("British", after=s.a) - 4] * (len(lines) - 3),
              hide=s.b, cut=True, tagline=True, edge=0.06, y=0.43, follow=True)
    hud.check(scene)


# ============================================================================= 113: the backup clock


def scene_b_backup(scene):
    import clocks
    import clocks_parts as cp
    import e2f
    import hud
    seq.fix_path()
    s = S(113)
    C = clocks.build_clocks("BACKUP")
    cp.key_glow(C["racks"]["module"], [(s.a, 1.0), (s.b - 1, 1.0)])
    cp.blink(C["racks"], s.a, s.b)
    # a blank black front panel over the rack units above the clock: calm dark space for the two lines
    zc = C["racks"]["module_at"][2]
    e2f.box("b_blank", (0.56, 0.006, 0.90), (0.0, -0.034, zc + 0.082 + 0.45), C["col"],
            e2f.mat_plain("b_blank_black", (0.006, 0.007, 0.008), rough=0.75), bevel=0.002)
    t = (0.0, 0.0, zc + 0.045)
    cam = seq.Cam(scene, "cam_113", lens=45, fstop=8.0)
    cam.cut(s.a)
    cam.drift(s.a, s.b - 1, pose(t, 101, 1.10, 0.05, lens=45, fstop=8.0), pose(t, 91, 0.95, 0.035, lens=45, fstop=8.0))
    first, rest = s.text.split(" CARRIED ")
    hud.words(cam, s.a + 20, [first, "CARRIED " + rest], [s.a + 4, s.a + 4], hide=s.b, cut=True, edge=0.06, y=0.31, follow=True, near=0.3)
    hud.check(scene)


# ============================================================================= 114: two bars


def scene_b_bars(scene):
    import math
    import e2f
    import desk_props as dp
    import forecast as fc
    import table
    import tablebits as tb
    seq.fix_path()
    s = S(114)
    # the set's BARS state (small dark blocks on dark wood) did not read: two bright bars on a light board instead,
    # in the same room with nothing standing behind it
    table.build_table(**dict(tb.ROOM, back=()))
    dp.reset_materials()
    col = e2f.collection("b_bars")
    dp.use_collection(col)
    root = dp.emp("b_board", loc=(0.0, 0.0, 0.0005))
    dp.slab("b_board_card", 0.700, 0.345, 0.012, tb.pm("b_board_white", (0.78, 0.76, 0.71), 0.7), root)
    top = 0.0122
    x0, L = -0.300, 0.600
    days = 4.0
    grid = tb.pm("b_grid", (0.20, 0.21, 0.23), 0.6)
    ink = tb.pm("b_ink", (0.012, 0.013, 0.016), 0.7)
    y_axis = -0.108
    dp.slab("b_axis", L + 0.004, 0.0035, 0.0006, ink, root, x0 + L / 2, y_axis, top)
    for i in range(int(days) + 1):
        x = x0 + L * i / days
        dp.slab(f"b_grid{i}", 0.0016, 0.200, 0.0004, grid, root, x, y_axis + 0.100, top)
        dp.slab(f"b_tick{i}", 0.0040, 0.016, 0.0006, ink, root, x, y_axis - 0.006, top)
        fc.T(root, str(i), 0.030, x, y_axis - 0.046, top, ink)

    def bar(name, length, y, color):
        r = dp.emp(name + "_root", root, (x0, y, top + 0.0006))
        dp.slab(name, length, 0.046, 0.024, tb.pm(name + "_m", color, 0.42, emission=0.03), r, length / 2, 0.0, 0.0, bevel=0.002)
        return r

    short = bar("b_short", L * 14 / 24 / days, 0.066, (0.75, 0.16, 0.0))
    long_ = bar("b_long", L, -0.052, (0.005, 0.11, 0.55))

    def label(name, text, y):
        r = dp.emp(name, root, (0.0, y, top))
        fc.T(r, text, 0.043, x0, 0.0, 0.0002, ink, align="LEFT", max_w=0.640)
        return r

    label("b_lab_short", s.text, 0.108)
    four = s.beats[0]
    seq.appear(label("b_lab_long", four.text, -0.011), four.f, 8)

    g0 = CH.W("bad", after=s.a)
    end = CH.W("days", after=four.f) + 4
    seq.keys(short, "scale", [(s.a, 0.001), (g0, 0.001), (g0 + 26, 1.0)], index=0)
    seq.keys(long_, "scale", [(s.a, 0.001), (four.f, 0.001), (end, 1.0)], index=0)
    e2f.visible(short, g0, None)
    e2f.visible(long_, four.f, None)

    t = (0.0, -0.040, 0.0)

    def over(width, elev, az):
        d = width * 55 / 36.0
        return pose(t, az, d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev)), lens=55, fstop=11.0)

    cam = seq.Cam(scene, "cam_114", lens=55, fstop=11.0)
    cam.cut(s.a)
    cam.drift(s.a, s.b - 1, over(0.82, 60, 94), over(0.755, 65, 89))


# ============================================================================= 115: the pager (showpiece)


def scene_b_pager(scene):
    import rooms
    seq.fix_path()
    s = S(115)
    R = rooms.build_rooms("NIGHTSTAND", scene)
    anyone = CH.W("Anyone", after=s.a)
    rooms.key_buzz(R, anyone + 8, s.b, on=17, off=12, before=0.0, rest=0.45)

    def view(name):
        n, t, az, dist, height, lens, f, shift = next(v for v in rooms.VIEWS["NIGHTSTAND"] if v[0] == name)
        return t, az, dist, height, lens

    ts, azs, ds, hs, ls = view("stand")
    tp_, azp, dp_, hp, lp = view("pager")
    cam = seq.Cam(scene, "cam_115", lens=lp, fstop=3.2, shift=-0.04, clip=(0.02, 60.0))
    cam.cut(s.a)
    mid = tuple((a + b) / 2 for a, b in zip(ts, tp_))
    cam.path([
        (s.a, pose(ts, 112, 0.98, 0.30, lens=46, fstop=3.2)),
        (s.a + 48, pose(mid, 94, 0.62, 0.17, lens=49, fstop=3.2)),
        (s.b - 1, pose(tp_, 76, dp_ * 0.98, hp * 1.05, lens=lp, fstop=3.2)),
    ])


SCENES = [
    seq.Scene("b_days", (108, 109), scene_b_days, "DESK"),
    seq.Scene("b_line", (110,), scene_b_line, "DESK"),
    seq.Scene("b_real16", (111,), scene_b_real16, "DESK"),
    seq.Scene("b_netwall", (112,), scene_b_netwall, "STATION"),
    seq.Scene("b_backup", (113,), scene_b_backup, "BENCH"),
    seq.Scene("b_bars", (114,), scene_b_bars, "TABLE"),
    seq.Scene("b_pager", (115,), scene_b_pager, "BENCH"),
]


if __name__ == "__main__":
    seq.parts_main(6)
