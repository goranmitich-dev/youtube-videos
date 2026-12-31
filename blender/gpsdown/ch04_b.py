"""GPS Down (video 17, photoreal remake), chapter 4, part b: shots 57-65 (chapter-local frames 1245-2272).

Scenes, one .blend each:
  b_usa      TABLE, the relief map of the United States: MAIN hands over to BACKUP                     shot 57
  b_twin     TABLE, two identical upload lines; B jolts and sends the same amber card (showpiece)      shot 58
  b_europe   TABLE, the map of Europe with the gold REAL card standing on it                           shot 59
  b_rack     BENCH, the main rack restarts on 1994, the switch, the spare on 1994: ONE camera          shots 60, 61 (showpiece)
  b_twins    TABLE, the two cast boxes with the same crack                                             shot 62
  b_week     DESK, the empty week strip and the question mark                                          shot 63
  b_blocks   TABLE, the short block, then the wire outline of a week and three blocks: ONE camera      shots 64, 65

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch04.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch04 --stills --scene b_rack --jobs 1

On-screen words are the timeline's `text` fields (hud.words); the REAL card of shot 59 carries its own two lines.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402

CH = seq.chapter(4)


def parts_of(s):
    return s.text.split(" · ")


# ----------------------------------------------------------------------------- 57: the backup station


def scene_b_usa(scene):
    import gpsmaps
    import hud
    s = CH.shot(57)
    mp = gpsmaps.build_gpsmaps("USA")["map"]
    P = seq.pose((-0.06, -0.035, 0.02), 95, 0.80, 0.66, lens=38, fstop=5.6)
    Q = seq.pose((-0.14, -0.045, 0.02), 84, 0.60, 0.50, lens=38, fstop=5.6)
    cam = seq.shot_cam(scene, s, P, Q)
    second, cal = CH.W("second", s.a), CH.W("California", s.a)
    mp.station("MAIN", 1.0, s.a)
    mp.station("MAIN", 1.0, second)
    mp.station("MAIN", 0.15, second + 16)
    mp.arrow(0.0, s.a)
    mp.arrow_keys(second, second + 26)
    mp.station("BACKUP", 0.0, second + 20)
    mp.station("BACKUP", 1.0, min(cal, second + 34))
    hud.words(cam, s.a, s.text, CH.W("backup", s.a), hide=s.b, cut=True, ink=True, edge=0.05)
    hud.check(scene)


# ----------------------------------------------------------------------------- 58: the same software, the same mistake


def scene_b_twin(scene):
    import e2f
    import flow
    import hud
    import table
    s = CH.shot(58)
    table.build_table(**flow.ROOM)
    T = flow.twin(e2f.collection("flow"))
    A, B = T["A"], T["B"]
    # A has already made its mistake: row struck, lamp amber, its amber card under way
    flow.set_strike(A, 1.0)
    flow.set_box_lamp(A, "amber")
    flow.set_bad(A, 0, 1.0)
    flow.set_card(A, 0, 0.62)
    # B: runs, the row is struck, the jolt, the amber card, the dish
    runs, so, makes = CH.W("runs", s.a), CH.W("So", s.a), CH.W("makes", s.a)
    flow.run(B, s.a, s.b)
    flow.strike_row(B, runs, 10)
    flow.set_mark(B, 0.0, runs + 8)
    flow.set_mark(B, 1.0, so - 2)
    flow.jolt(B, so)
    flow.emit(B, 0, makes - 4, s.b + 6, t1=0.80, bad=1.0, flash=False)
    P0 = seq.pose((-0.27, -0.10, 0.225), 104, 1.42, 0.40, lens=50, fstop=4.0)
    P1 = seq.pose((-0.14, -0.08, 0.235), 95, 1.62, 0.47, lens=50, fstop=4.0)
    P2 = seq.pose((0.03, -0.05, 0.236), 82, 2.05, 0.60, lens=50, fstop=4.0)
    cam = seq.Cam(scene, "cam_58", lens=50, fstop=4.0).cut(s.a)
    cam.path([(s.a, P0), (so, P1), (s.last, P2)])
    hud.words(cam, s.a, s.text, [CH.W("our", s.a), CH.W("same", s.a), CH.W("same", so)], hide=s.b, cut=True, ink=True, edge=0.05, tagline=True)
    hud.check(scene)


# ----------------------------------------------------------------------------- 59: Europe, November 2018


def scene_b_europe(scene):
    import gpsmaps
    import gpspapers as gp
    import hud
    s = CH.shot(59)
    real, date, whose = parts_of(s)
    d = gpsmaps.build_gpsmaps("EUROPE")
    mp = d["map"]
    exact = CH.W("exact", s.a)
    mp.rings_turn(0, s.a)
    mp.rings_turn(10 * s.frames / 30.0, s.b)
    mp.rings_on(1.0, s.a)
    mp.rings_on(1.0, exact)
    mp.rings_on(1.0, exact + 12, color=gpsmaps.AMBER)
    # the gold card, standing on the map in front of the stand
    card = gp.real_card(date=date)
    card["date"].scale = (1.28,) * 3                # large enough for a phone
    card["real"].scale = (1.12,) * 3
    r = card.root
    k = 1.15
    r.scale = (k, k, k)
    r.rotation_euler = (math.radians(76), 0, math.radians(3))
    r.location = (-0.17, -0.20, 0.020 + 0.082 * k * math.sin(math.radians(76)))
    seq.slide(r, s.a, CH.W("system", s.a) + 10, (-0.62, -0.10, 0.0))
    P = seq.pose((0.0, -0.10, 0.098), 94, 0.98, 0.33, lens=42, fstop=6.3)
    cam = seq.shot_cam(scene, s, P, push=0.09, orbit=-7)
    hud.words(cam, s.a, [whose], CH.W("system", s.a), hide=s.b, cut=True, ink=True, edge=0.05, x=-0.80, y=0.37, align="LEFT")
    hud.check(scene)


# ----------------------------------------------------------------------------- 60, 61: the clock set to 1994, twice


def scene_b_rack(scene):
    import hud
    import racks
    import racks_parts as rp
    s, t = CH.shot(60), CH.shot(61)
    racks.settings(scene)
    R = racks.build_racks("PAIR")
    main, spare = R["racks"]
    off, on = CH.W("restarted", s.a), CH.W("with", s.a)
    y94 = CH.W("1994", s.a)
    # MAIN goes dark, comes back, its date spins and settles on 1994
    rp.rack_power(main, [(s.a, 1.0), (off - 2, 1.0), (off + 1, 0.0), (on - 3, 0.0), (on + 6, 1.0)])
    rp.rack_blink(main, on, s.b, 3.0)
    rp.year_power(main["year"], [(s.a, 1.0), (off - 2, 1.0), (off, 0.0), (on - 1, 0.0), (on, 1.0)])
    rp.year_spin(main["year"], on, y94, start=2018)
    # the switch, then the spare does the same
    sw = CH.W("switched", t.a)
    rp.switch_throw(R["switch"], sw, sw + 9)
    boot = CH.W("spare", t.a) - 2
    rp.rack_power(spare, [(s.a, 0.12), (sw + 9, 0.12), (sw + 16, 1.0)])
    rp.year_spin(spare["year"], boot, CH.W("malfunction", t.a) + 4, seed=9)
    # one camera: MAIN's display, along to the switch, back until both displays are in the picture
    A = seq.pose((-0.62, -0.40, 1.50), 76, 2.50, 0.02, lens=45, fstop=4.0)
    B = seq.pose((-0.66, -0.40, 1.54), 84, 2.05, 0.02, lens=45, fstop=4.0)
    C = seq.pose((0.10, -0.35, 1.42), 96, 2.70, 0.06, lens=42, fstop=4.0)
    D = seq.pose((0.02, -0.40, 1.52), 97, 3.80, 0.06, lens=42, fstop=5.6)
    E = seq.pose((0.05, -0.40, 1.52), 99, 3.62, 0.06, lens=42, fstop=5.6)
    cam = seq.Cam(scene, "cam_60", lens=45, fstop=4.0).cut(s.a)
    cam.path([(s.a, A), (y94 + 26, B), (sw + 8, C), (boot + 24, D), (t.last, E)])
    hud.words(cam, s.a, s.text, [s.a + 3, s.a + 10, CH.W("clock", s.a)], hide=s.b, cut=True, x=0.10, align="LEFT", y=0.40, follow=True, edge=0.05)
    hud.words(cam, t.last, t.text, boot + 4, hide=t.b, cut=True, follow=True, edge=0.05, y=0.42)
    hud.check(scene)


# ----------------------------------------------------------------------------- 62: an exact copy


def scene_b_twins(scene):
    import hud
    import tablebits as tb
    s = CH.shot(62)
    d = tb.build_tablebits("TWINS")
    a, c = CH.W("trouble", s.a), CH.W("copy", s.a)
    for box, f in ((d["original"], a), (d["copy"], c)):
        tb.set_crack(box, 0.0, s.a)
        tb.set_crack(box, 0.0, f)
        tb.set_crack(box, 1.0, f + 12)
    P0 = seq.pose((-0.12, -0.09, 0.130), 104, 0.78, 0.12, lens=50, fstop=4.5)
    P1 = seq.pose((0.0, -0.08, 0.128), 88, 1.10, 0.16, lens=50, fstop=4.0)
    cam = seq.Cam(scene, "cam_62", lens=50, fstop=4.0).cut(s.a)
    cam.path([(s.a, P0), (c + 4, P1), (s.last, seq.nudge(P1, push=0.03, orbit=-3))])
    hud.words(cam, s.last, s.text, CH.W("exact", s.a), hide=s.b, cut=True, ink=True, edge=0.05, follow=True)
    hud.check(scene)


# ----------------------------------------------------------------------------- 63: how long


def scene_b_week(scene):
    import gpscharts as gc
    import hud
    s = CH.shot(63)
    p = gc.build_gpscharts("QMARK")
    gc.key_qmark(p["week"], CH.W("long", s.a))
    v = gc.VIEWS["QMARK"][0]
    P = seq.pose(v[1], 93, v[3] * 1.10, v[4] * 1.10, lens=v[5], fstop=v[6])
    cam = seq.shot_cam(scene, s, P, seq.nudge(P, push=0.06, orbit=-6), shift=-0.045)
    hud.words(cam, s.a, s.text, CH.W("how", s.a), hide=s.b, cut=True, ink=True, y=0.37)
    hud.check(scene)


# ----------------------------------------------------------------------------- 64, 65: the record and the week


def scene_b_blocks(scene):
    import e2f
    import hud
    import tablebits as tb
    s, t = CH.shot(64), CH.shot(65)
    d = tb.build_tablebits("RECORD")
    ch = d
    # the outline of a week grows out of the board as it is named
    fr = ch["frame"]
    week = CH.W("get", t.a)
    outline = [fr] + [o for o in ch["root"].children_recursive if o.name.startswith("record_beads")]
    for o in outline:
        e2f.visible(o, week, None)
        for f, v in ((week, 0.02), (week + 16, 1.0)):
            o.scale.z = v
            o.keyframe_insert("scale", frame=f)
    drops = [CH.W("stack", t.a) - 9, CH.W("bad", t.a) - 9, CH.W("luck", t.a) - 5]
    for b, f in zip(ch["stack"], drops):
        tb.key_drop(b, f, dur=8, height=0.26, tilt=0.8)      # nearly level: a tilted block cuts the wires
    P0 = seq.pose((-0.035, -0.08, 0.062), 104, 0.78, 0.16, lens=50, fstop=4.0)
    P1 = seq.pose((-0.030, -0.08, 0.066), 99, 0.72, 0.15, lens=50, fstop=4.0)
    P2 = seq.pose((0.0, -0.08, 0.200), 90, 1.62, 0.12, lens=50, fstop=4.0)
    cam = seq.Cam(scene, "cam_64", lens=50, fstop=4.0).cut(s.a)
    cam.path([(s.a, P0), (t.a - 2, P1), (drops[0], P2), (t.last, seq.nudge(P2, push=0.02, orbit=-4))])
    hud.words(cam, s.a, s.text, CH.W("GPS", s.a), hide=t.a, cut=True, ink=True, edge=0.05, follow=True, x=0.16, width=0.62)
    hud.words(cam, t.last, t.text, CH.W("I", t.a), hide=t.b, cut=True, ink=True, edge=0.05, follow=True, y=0.43)
    hud.check(scene)


SCENES = [
    seq.Scene("b_usa", (57,), scene_b_usa, "TABLE"),
    seq.Scene("b_twin", (58,), scene_b_twin, "TABLE"),
    seq.Scene("b_europe", (59,), scene_b_europe, "TABLE"),
    seq.Scene("b_rack", (60, 61), scene_b_rack, "BENCH"),
    seq.Scene("b_twins", (62,), scene_b_twins, "TABLE"),
    seq.Scene("b_week", (63,), scene_b_week, "DESK"),
    seq.Scene("b_blocks", (64, 65), scene_b_blocks, "TABLE"),
]

if __name__ == "__main__":
    seq.parts_main(4)
