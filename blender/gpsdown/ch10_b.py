"""GPS Down (video 17, photoreal remake), chapter 10 "Five fixes", part b: shots 165-174, chapter-local frames 1077-2352.

Eight scenes, one .blend each:
  b_bar      TABLE, the bar slides out from 1 DAY to 1 MONTH                        shot 165
  b_mast     OUTDOORS, the guyed radio mast at dawn, waves over the land            shot 166 (showpiece)
  b_chain    TABLE, the chain of masts on the U.S. map; they go dark one by one     shots 167, 168
  b_law      DESK, the law page and its deadline bar; the six words                 shots 169, 170
  b_stakes   OUTDOORS, the empty field with survey stakes                           shot 171 (showpiece)
  b_britain  TABLE, the map of Britain with its mast and the figure                 shot 172
  b_hut      OUTDOORS, the radio beacon                                             shot 173
  b_tartu    OUTDOORS, the runway with the small beacon mast, a plane comes in      shot 174

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch10.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch10 --stills --scene b_mast --jobs 1

On-screen words are the timeline's `text` fields, all through hud.words, except shot 170: its six words are printed
on the law page itself. The map of shots 167-168 also keeps the 2D video's small note (approximate_note). Set modules are imported inside the scene functions, so importing this file builds nothing.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(10)
S = CH.shot
W = CH.W


def view(table, name):
    """A row of a set's VIEWS table as a pose."""
    v = next(v for v in table if v[0] == name)
    return pose(v[1], *v[2:5], lens=v[5], fstop=v[6])


def words(cam, s, show, **kw):
    """The shot's own words, from the frames `show` (one per part) to its last frame."""
    import hud
    kw.setdefault("hide", s.b)
    kw.setdefault("cut", True)
    return hud.words(cam, s.a, kw.pop("text", s.text), show, **kw)


def check(scene):
    import hud
    hud.check(scene)


# ============================================================================= b_bar: shot 165


def scene_b_bar(scene):
    import tablebits as tb
    s = S(165)
    d = tb.build_tablebits("MONTH")
    f0, f1 = W("turns", s.a), W("one-month", s.a) + 8
    tb.set_bar(d["bar"], 1 / 30, s.a)
    tb.set_bar(d["bar"], 1 / 30, f0)
    tb.set_bar(d["bar"], 1.0, f1)
    p = pose((-0.005, -0.10, 0.108), 98, 1.40, 0.38, lens=50, fstop=4.0)
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.07, orbit=-9))
    words(cam, s, W("turns", s.a), ink=True, x=0.10, width=0.62)
    check(scene)


# ============================================================================= b_mast: shot 166 (showpiece)


def scene_b_mast(scene):
    import nightline as NL
    s = S(166)
    st = NL.build_nightline("MAST")
    NL.run_waves(st, s.a, s.b, speed=0.8, start=0.3)
    cam = seq.Cam(scene, "cam_166", lens=24, clip=NL.CLIP).cut(s.a)
    cam.path([(s.a - 12, seq.look((-150, -330, 22), (87, -34, 92), lens=24)),
              (s.b + 14, seq.look((-250, -420, 175), (106, -55, 84), lens=24))])
    words(cam, s, [s.a, W("build", s.a)], edge=0.05, x=-0.08, y=0.36, align="LEFT", width=0.48, cap=0.055)
    check(scene)


# ============================================================================= b_chain: shots 167, 168


def approximate_note(cam, s):
    """The small print at the map's lower left. The one text here that is not in the timeline: the approved 2D video
    printed it on this map (coordinator's instruction, 2026-12-31)."""
    import e2f
    ink = e2f.mat_plain(f"note_ink_{s.n}", (0.46, 0.49, 0.50))
    depth = 9.0                                            # as deep as it can stand and still clear the map's relief
    for f in (s.a, s.last):
        p, _, m = cam.point(f, -0.82, -0.295, 1.0)
        eye = m.translation
        depth = min(depth, (eye.z - 0.032) / (eye.z - p.z))
    seq.labels(cam, s.a, ["STATION POSITIONS APPROXIMATE"], s.a, hide=s.b, cut=True, x=-0.82, y=-0.288, size=0.046,
               depth=depth, align="LEFT", mat=ink, follow=True, edge=0.04, name=f"note_{s.n}")


def scene_b_chain(scene):
    import gpsmaps
    mp = gpsmaps.build_gpsmaps("LORAN")["map"]
    a, b = S(167), S(168)
    mp.set_value("wave", 0.0, a.a)
    mp.set_value("wave", (b.b - a.a) / 30.0, b.b)
    f0, f1 = W("switched", b.a), W("2010", b.a)
    n = len(mp.masts)
    mp.masts_off(f0, (f1 - f0) / n, dur=4)
    p = pose((0.0, -0.052, 0.02), 84, 0.74, 0.44, lens=38, fstop=11.0)
    cam = seq.shot_cam(scene, a, p, nudge(p, push=0.07, orbit=10))
    words(cam, a, [a.a, W("had", a.a)], ink=True, edge=0.05, y=0.425)
    approximate_note(cam, a)
    p = pose((0.025, -0.030, 0.02), 104, 0.73, 0.42, lens=38, fstop=11.0)
    cam = seq.shot_cam(scene, b, p, nudge(p, push=0.07, orbit=-8))
    words(cam, b, [b.a, f0], ink=True, edge=0.05, y=0.425)
    approximate_note(cam, b)
    check(scene)


# ============================================================================= b_law: shots 169, 170


def scene_b_law(scene):
    import gpspapers as gp
    a, b = S(169), S(170)
    page = gp.build_gpspapers(None, "LAW", words=tuple(b.text.split(" ")))["page"]
    gp.key_deadline(page, W("within", a.a), W("years", a.a) + 6, 2018.0, 2020.0)
    gp.key_words(page, [W(w, b.a + 40) for w in ("subject", "to", "the", "availability", "of", "appropriations")])
    p = seq.look((0.135, -0.46, 1.30), (0.135, -0.130, 0.75), lens=40, fstop=8.0)
    cam = seq.shot_cam(scene, a, p, nudge(p, push=0.06, orbit=-3))
    lines = a.text.split(" · ")[:2] + ["A GROUND-BASED", "BACKUP WITHIN", "2 YEARS"]
    assert " ".join(lines) == a.text.replace(" · ", " ")
    g = W("ground-based", a.a)
    words(cam, a, [a.a, W("2018", a.a), g, W("backup", a.a), W("within", a.a)], text=lines, ink=True, edge=0.05, x=0.07, y=0.29,
          align="LEFT", width=0.42, cap=0.050)
    p = seq.look((0.0, -0.175, 1.02), (0.0, -0.050, 0.75), lens=48, fstop=8.0)
    seq.shot_cam(scene, b, p, nudge(p, push=0.045, orbit=2.5))
    check(scene)


# ============================================================================= b_stakes: shot 171 (showpiece)


def scene_b_stakes(scene):
    import nightline as NL
    s = S(171)
    NL.build_nightline("STAKES")
    p = NL.view_pose("STAKES", "row")
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.0, orbit=0.4, pan=(-0.75, 0.0, 0.0)), clip=NL.CLIP)
    words(cam, s, W("hasn't", s.a), edge=0.05, x=0.10, y=0.30, cap=0.085)
    check(scene)


# ============================================================================= b_britain: shot 172


def scene_b_britain(scene):
    import gpsmaps
    s = S(172)
    mp = gpsmaps.build_gpsmaps("BRITAIN")["map"]
    mp.set_value("wave", 0.0, s.a)
    mp.set_value("wave", s.frames / 30.0, s.b)
    f = W("put", s.a)
    mp.mast_on(0, 0.0, f)
    mp.mast_on(0, 1.0, f + 14)
    p = pose((-0.02, -0.075, 0.04), 98, 0.68, 0.42, lens=38, fstop=5.6)
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.10, orbit=-10))
    parts = s.text.split(" · ")                              # the figure is the point: larger, on two lines of its own
    words(cam, s, [s.a, s.a + 4], text=parts[:2], edge=0.05, x=-0.80, y=0.17, align="LEFT", width=0.42, cap=0.050)
    words(cam, s, W("seventy-one", s.a), text=parts[2:], edge=0.05, x=-0.80, y=-0.02, align="LEFT", width=0.30, cap=0.070, name="figure")
    check(scene)


# ============================================================================= b_hut: shot 173


def scene_b_hut(scene):
    import airfield as AF
    s = S(173)
    st = AF.build_airfield("BEACON", scene)
    AF.run(st, "beacon_phase", s.a, s.b)
    AF.val(st, "radar_on", [(s.a, 0.0)])                      # the shot is the beacon's: the radar turns, without its beam
    AF.spin(st, s.a, s.b)
    p = AF.view_pose("BEACON", "beacon")
    p["target"] = (5.2, 0.0, 6.9)
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.05, orbit=6), clip=AF.CLIP)
    words(cam, s, [s.a, W("keep", s.a)], edge=0.05, x=0.05, y=0.37, align="LEFT", width=0.44, cap=0.050)
    check(scene)


# ============================================================================= b_tartu: shot 174


def scene_b_tartu(scene):
    import airfield as AF
    s, beat = S(174), S(174).beats[0]
    st = AF.build_airfield("APPROACH", scene)
    AF.run(st, "mast_phase", s.a, s.b)
    f = W("old-fashioned", s.a)
    AF.val(st, "mast_on", [(s.a, 0.0), (f, 0.0), (f + 12, 1.0)])
    AF.mast_away(st, False)                                   # it stands there now; it comes on with the words
    AF.land(st, s.a, s.b, -200.0, 15.0)                       # through the last gate and down onto the runway
    cam = seq.shot_cam(scene, s, seq.look((-242, 31, 2.4), (-420, 17, 14), lens=31), seq.look((-253, 25, 3.2), (-420, 15, 14), lens=31), clip=AF.CLIP)
    words(cam, s, [s.a, W("Estonia", s.a), W("got", s.a), beat.f], text=s.text.split(" · ") + [beat.text], tagline=True, edge=0.05, width=0.50, cap=0.048)
    check(scene)


SCENES = [
    seq.Scene("b_bar", (165,), scene_b_bar, "TABLE"),
    seq.Scene("b_mast", (166,), scene_b_mast, "OUTDOORS"),
    seq.Scene("b_chain", (167, 168), scene_b_chain, "TABLE"),
    seq.Scene("b_law", (169, 170), scene_b_law, "DESK"),
    seq.Scene("b_stakes", (171,), scene_b_stakes, "OUTDOORS"),
    seq.Scene("b_britain", (172,), scene_b_britain, "TABLE"),
    seq.Scene("b_hut", (173,), scene_b_hut, "OUTDOORS"),
    seq.Scene("b_tartu", (174,), scene_b_tartu, "OUTDOORS"),
]

if __name__ == "__main__":
    seq.parts_main(10)
