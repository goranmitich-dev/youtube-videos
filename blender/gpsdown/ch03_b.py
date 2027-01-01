"""GPS Down (video 17, photoreal remake), chapter 3 "Day 0: the upload nobody caught", part b: shots 37-47.

Frames are chapter-local (see seq.py). Eight scenes, one .blend each:
  b_tape       DESK, a steel tape measure drawn to scale (green 3 mm, red 325 times as long): one long pull-back   shot 37
  b_room       STATION, the control room's empty desks; one phone starts to blink                                 shot 38
  b_review     DESK, the review page, its sentence highlighted as it is read                                      shot 39
  b_pinclock   TABLE, the pin and the clock on their plinths; the lamps swap and the pin slides off its place      shot 40
  b_real14     DESK, the gold-edged REAL card                                                                     shot 41
  b_other      SPACE, the other constellation: ONE camera for 42-44 (showpiece), a second one for 45     shots 42, 43, 44, 45
  b_statement  DESK, the blank statement; a slip of paper with the words slides over it                           shot 46
  b_slide      DESK, the printed briefing slide                                                                   shot 47

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch03.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch03 --stills --scene b_other --jobs 1

Built here, not in a set module: the long tape and its card (long_tape, promise_card), the review page (review_page:
heading and sentence close enough together to be read in one picture) and the slip of shot 46.
On-screen words are the timeline's strings; straight quotation marks are printed as curly ones.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(3)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def curly(text):
    """The timeline's straight quotation marks as printed ones; the words stay as they are."""
    out, opening = "", True
    for c in text:
        if c == '"':
            c, opening = ("\u201c" if opening else "\u201d"), not opening
        out += c
    return out


def ease(u, p=2.0):
    u = max(0.0, min(1.0, u))
    return u ** p / (u ** p + (1 - u) ** p)


def between(p, q, u):
    """The pose a fraction u of the way from p to q: the distance changes by a constant factor per step, so a long
    pull-back keeps an even speed in the picture; elevation, azimuth and target follow."""
    mix = lambda a, b: a + (b - a) * u  # noqa: E731
    r0, r1 = math.hypot(p["dist"], p["height"]), math.hypot(q["dist"], q["height"])
    e = mix(math.atan2(p["height"], p["dist"]), math.atan2(q["height"], q["dist"]))
    r = r0 * (r1 / r0) ** u
    k = u if abs(r1 / r0 - 1) < 0.05 else (r - r0) / (r1 - r0)       # the target moves with the distance: the zoom holds its center
    tgt = tuple(a + (b - a) * k for a, b in zip(p["target"], q["target"]))
    f = (p["fstop"] * (q["fstop"] / p["fstop"]) ** u) if p.get("fstop") and q.get("fstop") else p.get("fstop")
    return pose(tgt, mix(p["az"], q["az"]), r * math.cos(e), r * math.sin(e), lens=mix(p["lens"], q["lens"]), fstop=f)


def glide(cam, pts, step=3):
    """An unbroken move: pts = [(frame, pose, power), ...]; power 1 = steady, 2 or more = eased, for the leg ending there."""
    for (f0, p, _), (f1, q, pw) in zip(pts, pts[1:]):
        for f in list(range(f0, f1, step)):
            cam.key(f, between(p, q, ease((f - f0) / (f1 - f0), pw)))
    cam.key(pts[-1][0], pts[-1][1])
    for idb in cam._ids():
        seq.set_linear(idb)
    return cam


def desk_pose(x, y, width, elev=62.0, az=90.0, lens=55, fstop=5.6):
    """`width` meters of the desk around (x, y), aimed a little toward the camera so that the subject rides high."""
    import desk
    d = width * lens / 36.0
    y -= 0.055 * width * 0.5625 / math.sin(rad(elev))
    return pose((x, y, desk.DESK_Z), az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def desk_room(scene, **kw):
    import desk
    import gpspapers as gp
    desk.daylight_world(scene)
    return desk.build_desk(None, dressing="back", calendar=False, planner=False, **{"mug_at": gp.MUG, **gp.LIGHT, **kw})


# ============================================================================= b_tape: shot 37

GREEN = 0.003                    # the promise, in meters of tape
TIMES = 325
TAPE_X, TAPE_Y = -0.42, -0.11    # where the green starts on the desk


def long_tape(top):
    """gpscharts' tape measure with a longer, finer-marked blade: 3 mm of green, then 325 times that in red."""
    import gpscharts as gc
    from desk_props import Ink, Z_PRINT, Z_INK, emp, mat, slab
    p = gc.tape_measure(name="tape")
    tw, x0 = 0.046, -0.285
    for o in list(p.root.children):
        if o.name.startswith(("tape_blade", "tape_green", "tape_red", "tape_ticks", "tape_gcard")):
            gc.fc.hidden(o)
    g0 = x0 + 0.014
    g1 = g0 + GREEN
    x1 = g0 + GREEN * TIMES
    for o in p.root.children:
        if o.name.startswith(("tape_hook", "tape_rivet")):
            o.location.x += x1 + 0.012 - 0.340
    yellow = next(m for m in __import__("bpy").data.materials if m.name.startswith("gpsc_tape_yellow"))
    slab("long_blade", x1 + 0.012 - x0 + 0.01, tw, 0.0006, yellow, p.root, (x0 - 0.01 + x1 + 0.012) / 2, 0, 0.0005)
    z = 0.0011
    gc._rect(p.root, g0, -tw / 2 + 0.0015, g1, tw / 2 - 0.0015, z + Z_PRINT, gc.green(), "long_green")
    p["red"] = [gc.fc.hidden(gc._bar(p.root, g1, x1, -tw / 2 + 0.0015, tw / 2 - 0.0015, z + Z_PRINT, gc.red(), "long_red"))]
    ink = Ink()
    n = int((x1 - g0) / GREEN)
    for k in range(n + 1):                       # one mark per promise; longer ones every 5 and 25
        x = g0 + k * GREEN
        ln, w = (0.015, 0.0005) if k % 25 == 0 else (0.009, 0.00035) if k % 5 == 0 else (0.005, 0.00025)
        for s in (-1, 1):
            y0, y1 = sorted((s * (tw / 2 - ln), s * (tw / 2 - 0.0005)))
            ink.rect(x - w, y0, x + w, y1)
    ink.build("long_ticks", mat("ink"), p.root, z + Z_INK * 1.8)
    p.at(TAPE_X - g0, TAPE_Y, top + 0.0002)
    p["mid"] = TAPE_X + GREEN / 2
    p["end"] = TAPE_X + GREEN * TIMES
    return p


def promise_card(text, x, y, top):
    """A small card with a gold band, its pointer on the green: the first text of shot 37."""
    import gpscharts as gc
    from desk_props import Ink, Z_PRINT, emp, mat, slab
    import gpspapers as gp
    tag, words = text.split(" · ")
    a, b = words.split(": ")
    r = emp("promise", None, (x, y, top + 0.0004))
    w, h, s = 0.072, 0.0305, 0.0074
    slab("promise_card", w, h, 0.0006, mat("card"), r, w / 2 - 0.012, 0, 0)
    z = 0.0006
    left = -0.012 + 0.0035
    Ink().rect(-0.012, h / 2 - 0.0110, w - 0.012, h / 2).build("promise_band", gp.gold(), r, z + Z_PRINT)
    gc.fc.T(r, tag, s, left, h / 2 - 0.0083, z + 0.0001, align="LEFT")
    for i, ln in enumerate((a + ":", b)):
        gc.fc.T(r, ln, s, left, h / 2 - 0.0190 - i * 0.0086, z, align="LEFT", max_w=w - 0.007)
    gc.fc.line(r, [(-0.008, -h / 2), (-0.008, TAPE_Y + 0.023 - y)], 0.0005, gc.green(), 0.0008)
    return r


def scene_b_tape(scene):
    import forecast as fc
    s, beat = S(37), S(37).beats[0]
    D = desk_room(scene, mug_at=(-0.30, 0.20), shelf=False)
    import gpscharts as gc
    p = long_tape(D["top"])
    promise_card(s.text, p["mid"] + 0.008, TAPE_Y + 0.0455, D["top"])
    strip = fc.sheet("past", 0.92, 0.108, "card", 0.0009)
    fc.T(strip.root, beat.text, 0.094, 0.0, -0.0335, 0.0009, max_w=0.86)
    strip.at((TAPE_X + p["end"]) / 2 + 0.01, TAPE_Y + 0.130, D["top"] + 0.0004, -0.6)
    f1 = W("times", beat.f)
    seq.slide(strip.root, W("three", beat.f) + 6, f1 + 14, (0.15, -0.95, 0.12))
    gc.fc.key_wipe(p["red"], beat.f - 2, f1 + 12)
    near0 = desk_pose(TAPE_X + 0.016, TAPE_Y + 0.027, 0.130, 60, 96, fstop=8.0)
    near1 = desk_pose(TAPE_X + 0.014, TAPE_Y + 0.027, 0.110, 62, 91, fstop=8.0)
    far0 = desk_pose((TAPE_X + p["end"]) / 2 - 0.045, TAPE_Y + 0.045, 1.24, 56, 90, fstop=8.0)
    far1 = desk_pose((TAPE_X + p["end"]) / 2 - 0.045, TAPE_Y + 0.045, 1.31, 55, 88, fstop=8.0)
    cam = seq.Cam(scene, "cam_37", lens=55, fstop=8.0, clip=(0.02, 60.0)).cut(s.a)
    glide(cam, [(s.a, near0, 1), (beat.f - 4, near1, 1), (f1 + 14, far0, 1.7), (s.last, far1, 1)])


# ============================================================================= b_room: shot 38


def scene_b_room(scene):
    import hud
    import opsroom as ops
    s = S(38)
    R = ops.build_opsroom("CONTROL")
    ops.settings(scene)
    seq.val_keys(R["ctl"], "phase", [(s.a, 0.0), (s.b, 0.1)], linear=True)
    ops.blink(R, R["hero_phone"], s.a + 12, s.b + 10, period=16)
    x, y, z = ops.view("CONTROL", "phone")["target"]
    cam = seq.shot_cam(scene, s, pose((x - 0.45, y + 0.30, z + 0.30), 74, 3.55, 1.70, lens=35, fstop=5.6),
                       pose((x - 0.35, y + 0.22, z + 0.27), 69, 3.10, 1.50, lens=35, fstop=5.6))
    hud.words(cam, s.last, s.text, [s.a + 2, s.a + 2, W("operators", s.a)], hide=s.b, cut=True, tagline=True, edge=0.05)
    hud.check(scene)


# ============================================================================= b_review: shot 39


def review_page(text):
    """A report page with its heading close over the quoted sentence. Parts: lines, bands (the highlighter)."""
    import forecast as fc
    from desk_props import T_SHEET
    sentence, source = curly(text).split(" · ")
    w, h, s = 0.216, 0.279, 0.0134
    p = fc.sheet("review", w, h, "paper")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    fc.T(r, source, 0.0142, x0, h / 2 - 0.030, z, align="LEFT", max_w=x1 - x0)
    fc.rule(r, x0, x1, h / 2 - 0.039, z, 0.0012)
    fc.bars_text(r, x0, x1, h / 2 - 0.050, h / 2 - 0.068, z, seed=41)
    y = h / 2 - 0.090
    p["lines"], p["bands"] = [], []
    for ln in fc.wrap(sentence, s, x1 - x0 - 0.002):
        t = fc.T(r, ln, s, x0 + 0.001, y, z, align="LEFT", max_w=x1 - x0 - 0.002)
        p["lines"].append(t)
        p["bands"].append(fc.highlight(p, t, z))
        y -= s * 1.6
    fc.bars_text(r, x0, x1, y - 0.002, -h / 2 + 0.026, z, seed=42)
    return p


def scene_b_review(scene):
    import forecast as fc
    import gpspapers as gp
    s = S(39)
    D = desk_room(scene)
    p = gp._at(review_page(s.text), D, 0.0, -0.11, -1.5)
    gp._clip(p, 0.070, 0.132)
    gp._pen(D, 0.150, -0.10, 68)
    fc.key_wipe(p["bands"], W("unaware", s.a), W("calling", s.a) + 6)
    seq.shot_cam(scene, s, desk_pose(0.004, -0.045, 0.325, 64, 95), desk_pose(0.0, -0.043, 0.250, 70, 89), clip=(0.03, 60.0))


# ============================================================================= b_pinclock: shot 40


def scene_b_pinclock(scene):
    import hud
    import tablebits as tb
    s, beat = S(40), S(40).beats[0]
    d = tb.build_tablebits("PINCLOCK")
    f_swap = W("other", beat.f) - 8
    tb.set_lamp(d["lamp_pin"], "green", s.a)
    tb.set_lamp(d["lamp_clock"], "amber", s.a)
    tb.set_lamp(d["lamp_pin"], "amber", f_swap, fade=6)
    tb.set_lamp(d["lamp_clock"], "green", f_swap, fade=6)
    tb.set_pin(d["pin"], amber=0.0, slide=(-0.022, 0.0), frame=s.a)
    tb.set_pin(d["pin"], amber=0.0, slide=(-0.022, 0.0), frame=f_swap)
    tb.set_pin(d["pin"], amber=1.0, frame=f_swap + 8)
    tb.set_pin(d["pin"], slide=(0.046, -0.022), frame=s.last)
    tb.set_clock(d["clock"], seconds=8.0, frame=s.a)
    tb.set_clock(d["clock"], seconds=8.0 + s.frames / 30.0, frame=s.b)
    seq.set_linear(d["clock"]["second"])
    c = (0.0, -0.10, 0.128)
    cam = seq.Cam(scene, "cam_40", lens=50, fstop=4.0, clip=(0.02, 60.0)).cut(s.a)
    cam.path([(s.a, pose(c, 97, 1.30, 0.20, lens=50, fstop=4.0)), (beat.f, pose(c, 90, 1.20, 0.18, lens=50, fstop=4.0)),
              (s.last, pose((-0.03, -0.10, 0.128), 85, 1.12, 0.20, lens=50, fstop=4.0))])
    left, right = s.text.split(" · ")
    year, pos = left.split(" ", 1)
    kw = dict(hide=beat.f - 1, ink=True, edge=0.05, follow=True)
    hud.words(cam, beat.f - 2, [year, pos], [W("2016", s.a), W("positions", s.a)], x=-0.42, y=0.42, name="pos", **kw)
    hud.words(cam, beat.f - 2, [right], W("time", s.a), x=0.42, y=0.42 - 1.65 * 0.045, name="time", **kw)
    hud.words(cam, s.last, beat.text, beat.f + 2, hide=s.b, cut=True, ink=True, edge=0.05, cap=0.055, follow=True)
    hud.check(scene)


# ============================================================================= b_real14: shot 41


def scene_b_real14(scene):
    import gpspapers as gp
    s = S(41)
    D = desk_room(scene)
    tag, date = s.text.split(" · ")
    card = gp._at(gp.real_card(date), D, 0.0, -0.11, -2, 0.0006)
    assert card["real"].data.body == tag
    gp.key_slide(card, s.a - 8, s.a + 16, dx=-0.36)
    seq.shot_cam(scene, s, desk_pose(0.0, -0.105, 0.46, 56, 97), desk_pose(0.0, -0.105, 0.37, 62, 88), clip=(0.03, 60.0))


# ============================================================================= b_other: shots 42, 43, 44 (one camera), 45


def aside(p, right):
    """The same view with the Earth `right` units to the right of the picture's middle (the words stand at the left)."""
    a = rad(p["az"])
    x, y, z = p["target"]
    return {**p, "target": (x - math.sin(a) * right, y - math.cos(a) * right, z)}


def scene_b_other(scene):
    import hud
    import orbit
    s42, s43, s44, s45 = (S(n) for n in (42, 43, 44, 45))
    C = orbit.build_orbit("GLONASS", t0=s42.a)
    f_bad = W("bad", s43.a)
    f_out = W("announced", s44.a)
    orbit.all_state(C, f_bad, orbit.AMBER, fade=3)
    orbit.ghosts(C, f_out, W("by", s44.a) + 14)
    cam = seq.Cam(scene, "cam_42", lens=35, clip=orbit.CLIP).cut(s42.a)
    close = orbit.sat_pose(C, orbit.EDGE["GLONASS"], s42.a, dist=15, x=0.62, earth_x=-0.55, y=0.0)
    whole = aside(orbit.orbit_pose("GLONASS", "whole", 0), 27)
    turn = aside(orbit.orbit_pose("GLONASS", "whole", 10), 27)
    f_in = W("much", s44.a) + 6
    ghost = [orbit.sat_pose(C, orbit.EDGE["GLONASS"], f, dist=d, x=0.05, earth_x=e, y=0.34, rise=6) for f, d, e in ((f_in, 33, 0.95), (s44.last, 29, 1.0))]
    glide(cam, [(s42.a, close, 1), (s43.a + 14, whole, 1.8), (s44.a, turn, 1.0), (f_in, ghost[0], 1.8), (s44.last, ghost[1], 1)])
    left = dict(cut=True, edge=0.05, follow=True, align="LEFT", x=-0.82, width=0.40)
    hud.words(cam, s42.a + 30, s42.text, [s42.a + 4, s42.a + 4, W("system", s42.a)], hide=s42.b, tagline=True, **left)
    hud.words(cam, s43.last, s43.text, [s43.a + 2, W("same", s43.a) - 4], hide=s43.b, **left)
    hud.words(cam, s44.last, s44.text, W("wrong", s44.a), hide=s44.b, y=0.27, **left)      # a satellite stands in the corner above
    # ---- 45: the copies fall back and the ring goes white again
    orbit.ghosts_off(C, s45.a + 2, s45.a + 26)
    orbit.spread(C, 12, W("lasted", s45.a), W("hours", s45.a) + 4, orbit.WHITE, 6)
    p = aside(orbit.orbit_pose("GLONASS", "whole", -34), 27)
    cam45 = seq.shot_cam(scene, s45, p, seq.nudge(p, push=0.07, orbit=-5), clip=orbit.CLIP)
    hud.words(cam45, s45.last, s45.text, [s45.a + 2, s45.a + 2, W("about", s45.a)], hide=s45.b, tagline=True, **left)
    hud.check(scene)


# ============================================================================= b_statement: shot 46


def scene_b_statement(scene):
    import forecast as fc
    import gpspapers as gp
    from desk_props import T_CARD
    s = S(46)
    D = desk_room(scene)
    gp._clip(gp._at(gp.statement(), D, 0.0, -0.11, 2), -0.080, 0.132)
    gp._pen(D, 0.150, -0.13, 56)
    slip = fc.sheet("slip", 0.196, 0.062, "manila", T_CARD)
    a, b = s.text.rsplit(" ", 1)
    for i, ln in enumerate((a, b)):
        fc.T(slip.root, ln, 0.0265, 0.0, 0.0060 - i * 0.0275, T_CARD, max_w=0.180)
    gp._at(slip, D, 0.004, -0.068, -2.5, 0.0012)
    seq.slide(slip.root, W("never", s.a) - 8, W("official", s.a) + 4, (0.40, 0.02, 0.0))
    seq.shot_cam(scene, s, desk_pose(0.0, -0.110, 0.50, 66, 86), desk_pose(0.0, -0.118, 0.44, 70, 91), clip=(0.03, 60.0))


# ============================================================================= b_slide: shot 47


def scene_b_slide(scene):
    import forecast as fc
    import gpspapers as gp
    s = S(47)
    D = desk_room(scene)
    line, header = curly(s.text).split(" · ")
    p = gp._at(gp.slide(line, header), D, 0.0, -0.11, 1.5)
    for o in p.root.children:
        if o.type == "FONT" and o.data.body == header:
            o.data.size *= 1.6
    fc.key_wipe(p["bands"], W("software", s.a) - 10, W("update", s.a) + 10)
    gp._pen(D, 0.185, -0.15, 66)
    seq.shot_cam(scene, s, desk_pose(0.0, -0.105, 0.42, 58, 84), desk_pose(0.0, -0.108, 0.325, 65, 91), clip=(0.03, 60.0))


SCENES = [
    seq.Scene("b_tape", (37,), scene_b_tape, "DESK"),
    seq.Scene("b_room", (38,), scene_b_room, "STATION"),
    seq.Scene("b_review", (39,), scene_b_review, "DESK"),
    seq.Scene("b_pinclock", (40,), scene_b_pinclock, "TABLE"),
    seq.Scene("b_real14", (41,), scene_b_real14, "DESK"),
    seq.Scene("b_other", (42, 43, 44, 45), scene_b_other, "SPACE"),
    seq.Scene("b_statement", (46,), scene_b_statement, "DESK"),
    seq.Scene("b_slide", (47,), scene_b_slide, "DESK"),
]

if __name__ == "__main__":
    seq.parts_main(3)
