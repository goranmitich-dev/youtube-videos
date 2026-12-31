"""Titan (video 15, photoreal remake), chapter 12 "The experimental syndrome": shots 135-148, video frames 18964-20382.

All DESK. Frames here are chapter-local (0 = video frame 18964; see blender/newglenn/seq.py). One .blend per scene:
  desk_diag    the DIAGNOSIS clipboard fills in, four numbered blanks; symptom card 1        shots 135, 136
  desk_labels  two stickers pressed onto a hull outline; the model in water, arrows press    shots 137, 138
  desk_two     symptom card 2; the flow sheet, the arrow that jumps over TEST                shots 139, 140
  desk_three   symptom card 3; a live plot beside the empty frame card                       shots 141, 142
  desk_four    symptom card 4; three badges land and slide off the desk                      shots 143, 144
  desk_under   the four cards gather into one stack; the quote sheet; the rubber stamp       shots 145, 146, 147
  desk_plan    the test-plan card, the five empty seats last                                 shot 148

The four symptom cards build up as a set: each new card is dealt over the one before it and leaves the earlier
cards' number tabs showing (1 | 2 | 3 | 4), and each card's words are swiped with a highlighter as they are said.
The stamp of shot 147 meets the paper on the frame of the ink-stamp sound (src/titan/sfxCues.ts).

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch12.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch12 --stills --jobs 1

On-screen words are the timeline's strings; " · " starts a new line or the next prop.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import seq  # noqa: E402  (Titan's: it puts New Glenn's folder on the path)
import e2f  # noqa: E402

CH = seq.chapter(12)
S = CH.shot
W = CH.W
rad = math.radians
CLIP = (0.03, 60.0)

SPOT = (0.30, -0.12)                                        # the symptom cards' place on the desk
CARD_TURN = (1.6, -1.2, 0.9, -0.7)
STAMP_HIT = 1300                                            # sfxCues.ts: the ink-stamp's hit, 8 frames after "...test plan."


# ============================================================================= helpers


def setup(mug_at=(-0.44, 0.10)):
    import desk
    import desk_props as dp
    import papers as pp
    D = desk.build_desk(None, dressing="back", mug_at=mug_at)
    return D, D["top"], dp, pp


def notebook(x, y, turn):
    import desk
    desk.notebook(x, y, turn)


def pack():
    """The fonts travel with the .blend (the stills pod has no Arial)."""
    bpy.ops.file.pack_all()


def P(x, y, z, width, elev, az, fstop=4.0, lens=55):
    """A pose that shows `width` meters of the desk around (x, y, z), from `elev` degrees up, at azimuth az (90 = square on)."""
    d = width * lens / 36.0
    return seq.pose((x, y, z), az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def camera(scene, shot, pts, shift=-0.055):
    """One shot's camera: a cut at shot.a and an eased move through [(frame, pose), ...]."""
    cam = seq.Cam(scene, f"cam_{shot.n}", lens=pts[0][1]["lens"], fstop=pts[0][1]["fstop"], clip=CLIP, shift=shift).cut(shot.a)
    if len(pts) == 2:
        cam.drift(pts[0][0], pts[1][0], pts[0][1], pts[1][1])
    else:
        cam.path(pts)
    return cam


def shown_from(root, f):
    """Hidden before frame f: the root and every part that is not built hidden (those keep their own timing)."""
    for o in [root] + list(root.children_recursive):
        if o.hide_render:
            continue
        for path in ("hide_render", "hide_viewport"):
            e2f.key(o, path, f - 1, True)
            e2f.key(o, path, f, False)


def come(obj, a, b, dx=0.0, dy=0.0, dz=0.0, turn=0.0):
    """Arrive at the place it has now from (dx, dy, dz) away and `turn` degrees turned, frames a..b."""
    end, r = Vector(obj.location), obj.rotation_euler.copy()
    e2f.key(obj, "location", a, tuple(end + Vector((dx, dy, dz))))
    e2f.key(obj, "rotation_euler", a, (r.x, r.y, r.z + rad(turn)))
    e2f.key(obj, "location", b, tuple(end))
    e2f.key(obj, "rotation_euler", b, tuple(r))


def wipe_one(obj, a, b, suffix, soft=0.003):
    """Ink that appears along the object's own X in frames a..b."""
    bpy.context.view_layer.update()
    xs = [v[0] for v in obj.bound_box]
    mat = seq.add_reveal(seq.own_material(obj, suffix), "OBJECT", axis="X", soft=soft)
    x0, x1 = min(xs) - 2 * soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)


def pen_at(dp, x, y, z, turn, name="pen"):
    p = dp.pen(name)
    p.at(x, y, z, turn)
    return p


def card_x(n):
    return SPOT[0] - 0.084 + 0.056 * (n - 1)


def symptom(dp, pp, z, n, swipe=None):
    """Symptom card n in its place in the dealt row; its words are swiped with a highlighter between the frames of
    `swipe`. The card's words are checked against the timeline's."""
    shot_n = (136, 139, 141, 143)[n - 1]
    assert S(shot_n).text == f"{n} \u00b7 {pp.SYMPTOMS[n - 1]}", S(shot_n).text
    c = pp.symptom_card(n).at(card_x(n), SPOT[1], z + 0.0004 + 0.0012 * (n - 1), CARD_TURN[n - 1])
    if swipe:
        bands = []
        for t in c["lines"]:
            x0, x1, _, _ = dp.text_box(t)
            s = t.data.size
            x, y = t.location.x, t.location.y
            bands.append(pp.band(c.root, x + x0 - 0.2 * s, x + x1 + 0.2 * s, y - 0.22 * s, y + 0.90 * s, pp.T_CARD))
        pp.key_wipe(bands, *swipe)
    return c


def deal(card, a, b):
    """The card is slid onto the desk from the right."""
    shown_from(card.root, a)
    come(card.root, a, b, dx=0.34, dy=-0.03, dz=0.004, turn=-9)


def card_views(n, elev, az, push=0.10, orbit=4.0, fstop=4.0, z=0.76):
    """Start and end poses over the row of cards when card n is the newest."""
    x = card_x(1) + 0.028 * (n - 1)
    width = (0.355, 0.395, 0.440, 0.490)[n - 1]
    p0 = P(x, SPOT[1], z, width * (1 + push), elev, az, fstop)
    p1 = P(x + 0.004 * n, SPOT[1], z, width * 0.985, elev + 2.0, az + orbit, fstop)
    return p0, p1


# ============================================================================= desk_diag: shots 135, 136


def scene_desk_diag(scene):
    D, z, dp, pp = setup(mug_at=(0.31, 0.035))
    notebook(0.13, 0.085, 24)
    s = S(135)
    beat_fill, beat_four = s.beats

    # ---- the clipboard: the timeline's heading, the answer written in, four numbered blanks
    cb = dp.clipboard(s.text, name="diag")
    form = cb["sheet"].parent
    for k in ("print", "rules"):
        bpy.data.objects.remove(cb[k])
    zt = pp.T_SHEET
    x0, x1 = -0.083, 0.083
    pp.rule(form, x0, x1, 0.074, zt, 0.0012)
    words = beat_fill.text.split()
    assert words == ["THE", "EXPERIMENTAL", "SYNDROME"]
    a1 = pp.T(form, " ".join(words[:2]), 0.0150, 0.0, 0.044, zt, dp.mat("ink_blue"), font="italic", max_w=0.170)
    a2 = pp.T(form, words[2], 0.0180, 0.0, 0.017, zt, dp.mat("ink_blue"), font="italic")
    pp.rule(form, x0, x1, 0.037, zt, 0.0007)
    pp.rule(form, x0, x1, 0.010, zt, 0.0007)
    wipe_one(a1, beat_fill.f + 4, W("experimental") + 17, "a1")
    wipe_one(a2, W("syndrome") - 2, W("syndrome") + 14, "a2")
    count = pp.T(form, beat_four.text, 0.0145, 0.0, -0.016, zt)
    pp.key_show(count, beat_four.f)
    for i in range(4):
        y = -0.040 - i * 0.022
        num = pp.T(form, str(i + 1), 0.0145, x0 + 0.006, y, zt)
        blank = pp.rule(form, x0 + 0.020, x1 - 0.006, y - 0.002, zt, 0.0011)
        pp.key_show([num, blank], beat_four.f + 5 + 6 * i)
    cb.at(-0.10, -0.09, z + 0.0004, turn=-2.5)
    come(cb.root, s.a - 12, s.a + 16, dx=-0.09, dy=-0.05, turn=-7)
    pen_at(dp, 0.075, -0.17, z, 68)

    camera(scene, s, [
        (s.a, P(-0.094, -0.050, z, 0.45, 66, 96, 4.5)),
        (beat_fill.f + 40, P(-0.098, -0.058, z, 0.385, 68, 91, 4.5)),
        (beat_four.f - 8, P(-0.098, -0.060, z, 0.385, 68, 90, 4.5)),
        (beat_four.f + 24, P(-0.098, -0.112, z, 0.505, 66, 88, 4.5)),
        (s.last, P(-0.097, -0.114, z, 0.495, 66, 86, 4.5)),
    ], shift=-0.075)

    # ---- shot 136: symptom card 1 is dealt
    s = S(136)
    c1 = symptom(dp, pp, z, 1, swipe=(W("rename", s.a), W("it", s.a + 40) + 6))
    deal(c1, s.a - 11, s.a + 7)
    p0, p1 = card_views(1, 45, 80, push=0.12, orbit=6, z=z)
    camera(scene, s, [(s.a, p0), (s.last, p1)])
    pack()


# ============================================================================= desk_labels: shots 137, 138


def scene_desk_labels(scene):
    D, z, dp, pp = setup(mug_at=(0.36, 0.14))
    s = S(137)
    first, second = s.text.split(" \u00b7 ")

    # ---- shot 137: a drawing of the hull; the two stickers are pressed onto it
    sh = pp.sheet("outline", 0.32, 0.20, "paper")
    zt = pp.T_SHEET
    ink = dp.Ink()
    L, R, yc = 0.150, 0.050, -0.004
    ink.poly([(-L / 2, yc - R), (L / 2, yc - R)], 0.0016).poly([(-L / 2, yc + R), (L / 2, yc + R)], 0.0016)
    ink.circle(L / 2, yc, R, 0.0016, a0=-90, a1=90).circle(-L / 2, yc, R, 0.0016, a0=90, a1=270)
    for x in (-L / 2, -L / 2 + 0.009, L / 2 - 0.009, L / 2):
        ink.rect(x - 0.0007, yc - R, x + 0.0007, yc + R)
    ink.circle(L / 2 + R * 0.62, yc, 0.011, 0.0014)
    ink.build("hull_outline", dp.mat("navy"), sh.root, zt + pp.Z_PRINT)
    sh.at(-0.19, -0.11, z + 0.0004, turn=1.5)
    st1 = pp.sticker(first, name="st_a").at(-0.214, -0.084, z + 0.0012, turn=7)
    st2 = pp.sticker(second, name="st_b").at(-0.172, -0.134, z + 0.0018, turn=-5)
    f1 = W("Experimental", s.a) + 3
    f2 = W("Mission", s.a) + 2
    for st, f in ((st1, f1), (st2, f2)):
        shown_from(st.root, f)
        come(st.root, f, f + 5, dz=0.045, dy=-0.012, turn=9)
        seq.keys(st.root, "scale", [(f, (1.16, 1.16, 1.16)), (f + 5, (0.97, 0.97, 1.0)), (f + 9, (1.0, 1.0, 1.0))])
    pen_at(dp, 0.02, -0.19, z, 74)
    camera(scene, s, [(s.a, P(-0.19, -0.113, z, 0.43, 64, 82, 4.0)), (s.last, P(-0.192, -0.112, z, 0.365, 66, 88, 4.0))], shift=-0.045)

    # ---- shot 138: the model in water with the same two labels; the arrows press on it regardless
    s = S(138)
    tx, ty = 0.20, -0.08
    tank = pp.water_tank().at(tx, ty, z, 0)
    for e, words in zip(tank["stickers"], (first, second)):
        t = next(c for c in e.children if c.type == "FONT")
        t.data.body = words
        pp.set_shown(e, True)
    for i, (e, d) in enumerate(zip(tank["arrows"], tank["arrow_dirs"])):
        base = Vector(e.location)
        for f, k in ((s.a, 0.026), (s.a + 16, 0.0), (s.a + 30, 0.010), (W("doesn't", s.a) + 2, -0.004), (s.a + 46, 0.008), (W("labels", s.a) + 4, -0.004), (s.last, 0.002)):
            e2f.key(e, "location", f + (i % 3), tuple(base - d * k))
    # the line, printed on a placard standing behind the tank
    card = dp.emp("placard", None, (tx, ty + 0.075, z + 0.205), (rad(84), 0, 0))
    t = dp.ink_text("placard_text", s.text, 0.0185, card, 0.0, -0.0067, pp.T_CARD + pp.Z_INK)
    bx0, bx1, _, _ = dp.text_box(t)
    wc = bx1 - bx0 + 0.030
    dp.slab("placard_card", wc, 0.040, pp.T_CARD, dp.mat("card"), card, 0.0, 0.0)
    for sx in (-1, 1):
        dp.slab("placard_post", 0.0045, 0.0045, 0.195, dp.mat("alu"), None, tx + sx * (wc / 2 - 0.012), ty + 0.080, z)
    camera(scene, s, [(s.a, P(tx - 0.004, ty, z + 0.128, 0.545, 12, 80, 6.3)), (s.last, P(tx + 0.002, ty, z + 0.124, 0.475, 14, 93, 6.3))], shift=-0.05)
    pack()


# ============================================================================= desk_two: shots 139, 140


def scene_desk_two(scene):
    D, z, dp, pp = setup(mug_at=(0.19, 0.035))
    notebook(0.42, 0.06, -20)
    s = S(139)
    symptom(dp, pp, z, 1)
    c2 = symptom(dp, pp, z, 2, swipe=(W("test", s.a), W("built", s.a) + 8))
    deal(c2, s.a - 11, s.a + 7)
    p0, p1 = card_views(2, 49, 102, push=0.11, orbit=-6, z=z)
    camera(scene, s, [(s.a, p0), (s.last, p1)])
    pen_at(dp, 0.36, -0.245, z, 14)

    # ---- shot 140: the flow sheet: failed models, new method, and the arrow that jumps over TEST to full size
    s = S(140)
    parts = s.text.split(" \u2192 ")
    assert parts == ["FAILED MODELS", "NEW METHOD", "STRAIGHT TO FULL SIZE"], parts
    fl = pp.flow_sheet()
    assert fl["caption"].data.body == parts[2]
    fl["caption"].data.size = 0.0150
    fx, fy = -0.17, -0.10
    fl.at(fx, fy, z + 0.0004, turn=-1.2)
    a1, a2 = fl["arrows"]
    head1 = [c for c in fl.root.children if c.name.startswith("head") and c is not fl["head"]]
    f_method = W("method", s.a) - 4
    f_go = W("went", s.a)
    for b in fl["boxes"]:
        for t in b.children:
            if t.type == "FONT":
                t.data.size *= 1.13
    pp.key_draw(a1, f_method - 12, f_method)
    pp.key_show(head1, f_method)
    pp.key_show(fl["boxes"][1], f_method)
    pp.key_show(fl["boxes"][2], f_method + 22)
    pp.key_draw(a2, f_go, W("full", s.a) + 2)
    pp.key_show(fl["head"], W("full", s.a) + 2)
    pp.key_show(fl["boxes"][3], W("full", s.a) + 2)
    pp.key_show(fl["caption"], W("full", s.a) + 4)
    wipe_one(fl["caption"], W("full", s.a) + 4, W("size", s.a) + 8, "cap")
    pen_at(dp, fx + 0.09, fy - 0.125, z, 8, "pen2")
    camera(scene, s, [
        (s.a, P(fx - 0.050, fy, z, 0.33, 66, 82, 5.0)),
        (f_method + 8, P(fx - 0.030, fy - 0.002, z, 0.345, 64, 86, 5.0)),
        (W("full", s.a) + 6, P(fx, fy - 0.006, z, 0.395, 60, 92, 5.0)),
        (s.last, P(fx + 0.002, fy - 0.008, z, 0.378, 59, 95, 5.0)),
    ], shift=-0.05)
    pack()


# ============================================================================= desk_three: shots 141, 142


def scene_desk_three(scene):
    D, z, dp, pp = setup(mug_at=(0.43, 0.02))
    notebook(0.20, 0.09, 14)
    s = S(141)
    symptom(dp, pp, z, 1)
    symptom(dp, pp, z, 2)
    c3 = symptom(dp, pp, z, 3, swipe=(W("sensors", s.a), W("baseline", s.a) + 12))
    deal(c3, s.a - 11, s.a + 7)
    p0, p1 = card_views(3, 39, 74, push=0.10, orbit=7, fstop=3.5, z=z)
    camera(scene, s, [(s.a, p0), (s.last, p1)])

    # ---- shot 142: the live plot and the empty frame
    s = S(142)
    left, right = s.text.split(" = ")
    plot = pp.printout("time", name="live")
    plot.at(-0.285, -0.160, z + 0.0004, turn=2.0)
    for o in plot["burst"]:
        pp.set_shown(o, False)
    for t in plot["strain_parts"]:
        t["len"] = max(t["len"], 0.01)
    pp.key_draw(plot["strain_parts"], s.a - 20, s.last + 20)
    pp.key_draw(plot["sound"], s.a - 20, s.last + 20)
    frame = pp.frame_card().at(-0.050, -0.172, z + 0.0030, turn=-3.0)
    f_frame = W("you", W("fails", s.a)) - 6
    shown_from(frame.root, f_frame)
    come(frame.root, f_frame, f_frame + 16, dx=0.22, dy=-0.05, dz=0.01, turn=-14)
    # the line, on two strips of card above the plot
    w1 = dp.paper_slip(left + " =", size=0.0185, pad=0.010, name="line1").at(-0.180, -0.004, z + 0.0040, turn=1.0)
    w2 = dp.paper_slip(right, size=0.0185, pad=0.010, name="line2").at(-0.170, -0.042, z + 0.0046, turn=-0.8)
    for w, f, dx in ((w1, W("never", s.a) - 4, -0.30), (w2, W("you", W("fails", s.a)) + 4, 0.34)):
        shown_from(w.root, f)
        come(w.root, f, f + 12, dx=dx, turn=6 if dx < 0 else -6)
    camera(scene, s, [
        (s.a, P(-0.215, -0.092, z, 0.50, 60, 98, 5.6)),
        (W("fails", s.a), P(-0.200, -0.093, z, 0.51, 61, 94, 5.6)),
        (f_frame + 30, P(-0.172, -0.108, z, 0.550, 63, 88, 5.6)),
        (s.last, P(-0.170, -0.110, z, 0.535, 63, 85, 5.6)),
    ], shift=-0.05)
    pack()


# ============================================================================= desk_four: shots 143, 144


def badge(dp, pp, title, name):
    """The set's job-title badge (blank photo square, no name), a little larger, with its title in two big lines
    across the card."""
    b = pp.badge(title, name=name)
    for o in list(b.root.children):
        if o.type == "FONT" and o.data.body != "STAFF" or o.name.startswith(("bars", "photo")) and o.type == "MESH":
            bpy.data.objects.remove(o)
    z = 0.0012
    dp.Ink().rect(-0.015, -0.006, 0.015, 0.024).build(name + "_photo_blank", pp.col_mat("photo_gray", (0.30, 0.31, 0.32)), b.root, z + pp.Z_PRINT)
    head, rest = title.split(" ", 1)
    pp.T(b.root, head, 0.0140, 0.0, -0.022, z, max_w=0.142)
    pp.T(b.root, rest, 0.0160, 0.0, -0.043, z, max_w=0.142)
    b.root.scale = (1.12, 1.12, 1.0)
    return b



def scene_desk_four(scene):
    D, z, dp, pp = setup(mug_at=(0.47, 0.04))
    notebook(0.20, 0.07, -16)
    s = S(143)
    for n in (1, 2, 3):
        symptom(dp, pp, z, n)
    c4 = symptom(dp, pp, z, 4, swipe=(W("people", s.a), W("left", s.a) + 6))
    deal(c4, s.a - 11, s.a + 7)
    p0, p1 = card_views(4, 58, 104, push=0.09, orbit=-8, z=z)
    camera(scene, s, [(s.a, p0), (s.last, p1)])

    # ---- shot 144: three job-title badges, one per word; then they slide away off the desk
    s = S(144)
    titles = s.text.split(" \u00b7 ")
    assert len(titles) == 3
    bx = -0.20
    falls = (W("inspector", s.a), W("engineer", s.a), W("letter-signers", s.a))
    for i, (title, f) in enumerate(zip(titles, falls)):
        b = badge(dp, pp, title, f"badge{i}")
        b.at(bx + (i - 1) * 0.182, (-0.150, -0.128, -0.152)[i], z + 0.0004, (6, -2, -7)[i])
        f0 = f - 5
        shown_from(b.root, f0)
        here = Vector(b.root.location)
        turn = rad((6, -2, -7)[i])
        go = s.b - 15 + 5 * i                  # 1076, 1081, 1086: they leave one after another
        # fall onto the desk, rest, then slide toward the front edge and over it
        keys = [(f0, here + Vector((0, 0.01, 0.07)), turn + rad(10)), (f0 + 7, here, turn), (go, here, turn),
                (go + 10, here + Vector(((i - 1) * 0.05, -0.20, 0.0)), turn + rad((16, -10, -18)[i])),
                (go + 18, here + Vector(((i - 1) * 0.11, -0.55, -0.12)), turn + rad((36, -22, -40)[i]))]
        for fr, loc, rz in keys:
            e2f.key(b.root, "location", fr, tuple(loc))
            e2f.key(b.root, "rotation_euler", fr, (0.0, 0.0, rz))
    camera(scene, s, [(s.a, P(bx - 0.004, -0.108, z, 0.625, 58, 86, 5.0)), (s.last, P(bx + 0.002, -0.112, z, 0.575, 60, 95, 5.0))], shift=-0.06)
    pack()


# ============================================================================= desk_under: shots 145, 146, 147


def scene_desk_under(scene):
    D, z, dp, pp = setup(mug_at=(0.50, 0.12))

    # ---- shot 145: the four cards gather into one stack; one line under them
    s = S(145)
    cards = [symptom(dp, pp, z, n) for n in (1, 2, 3, 4)]
    g0, g1 = s.a + 4, W("four", s.a) + 2
    for i, c in enumerate(cards):
        here = Vector(c.root.location)
        there = Vector((SPOT[0] + (-0.006, 0.005, -0.002, 0.0)[i], SPOT[1] + 0.022 + (0.004, -0.003, 0.003, 0.0)[i], here.z))
        e2f.key(c.root, "location", g0 + 2 * i, tuple(here))
        e2f.key(c.root, "location", g1, tuple(there))
        e2f.key(c.root, "rotation_euler", g0 + 2 * i, (0, 0, rad(CARD_TURN[i])))
        e2f.key(c.root, "rotation_euler", g1, (0, 0, rad((8.0, -6.0, 4.0, -0.8)[i])))
    under = dp.paper_slip(s.text, size=0.0190, pad=0.011, name="under").at(SPOT[0] + 0.002, SPOT[1] - 0.082, z + 0.0004, turn=-1.0)
    f_u = W("underneath", s.a) - 4
    shown_from(under.root, f_u)
    come(under.root, f_u, f_u + 16, dy=-0.20, dx=0.05, turn=8)
    pen_at(dp, SPOT[0] + 0.14, SPOT[1] - 0.135, z, 12)
    camera(scene, s, [
        (s.a, P(SPOT[0] - 0.002, SPOT[1] + 0.004, z, 0.50, 58, 90, 4.5)),
        (g1 + 10, P(SPOT[0], SPOT[1] + 0.002, z, 0.41, 55, 84, 4.5)),
        (s.last, P(SPOT[0], SPOT[1], z, 0.385, 54, 80, 4.5)),
    ])

    # ---- shot 146: the quote, large; shot 147: the stamp
    s, s7 = S(146), S(147)
    qx, qy = -0.075, -0.115
    q = pp.quote_sheet(s.text, "NTSB MIR-25-36", w=0.25, h=0.17, size=0.0172, marks=True, marked=False, stamp_text=s7.text, paper="card", name="quote")
    q.at(qx, qy, z + 0.0006, turn=-1.5)
    src = next(c for c in q.root.children if c.type == "FONT" and c.data.body == "NTSB MIR-25-36")
    src.data.size = 0.0110
    src.location.y -= 0.0012
    q["stamp"].location.y += 0.006
    shown_from(q.root, s.a - 11)
    come(q.root, s.a - 11, s.a + 7, dx=-0.20, dy=-0.02, turn=8)
    pp.key_wipe(q["bands"], W("Let's", s.a) + 4, W("happens", s.a) + 10)
    camera(scene, s, [(s.a, P(qx, qy, z, 0.355, 63, 96, 4.0)), (s.last, P(qx, qy, z, 0.305, 65, 91, 4.0))], shift=-0.05)

    hit = STAMP_HIT
    pp.key_show(q["stamp"], hit)
    bpy.context.view_layer.update()
    at = q["stamp"].matrix_world.translation.copy()
    tool = pp.stamp_tool(s7.text, name="stampnot")
    body = tool["tool"]
    for o in [tool["pad"]] + list(tool["pad"].children_recursive):
        pp.set_shown(o, False)
    for o in body.children_recursive:
        if o.type == "FONT" or "labelc" in o.name:
            pp.set_shown(o, False)                        # a plain wooden back: the words are only the print
    tool.at(0.0, 0.0, 0.0)
    body.scale = (1.45, 1.10, 1.0)
    shown_from(tool.root, s7.a)
    zc = at.z + 0.0004
    turn = rad(-8.5)
    path = [(s7.a, (at.x + 0.265, at.y + 0.030, zc + 0.050), turn + rad(20)),
            (hit - 24, (at.x + 0.232, at.y + 0.012, zc + 0.052), turn + rad(14)),
            (hit - 11, (at.x + 0.190, at.y + 0.004, zc + 0.056), turn + rad(10)),
            (hit - 4, (at.x + 0.008, at.y - 0.002, zc + 0.048), turn),
            (hit, (at.x, at.y, zc), turn),
            (hit + 4, (at.x, at.y, zc), turn),
            (hit + 8, (at.x + 0.030, at.y - 0.004, zc + 0.058), turn),
            (hit + 17, (at.x + 0.320, at.y + 0.030, zc + 0.060), turn + rad(14))]
    for f, loc, rz in path:
        e2f.key(body, "location", f, loc)
        e2f.key(body, "rotation_euler", f, (0.0, 0.0, rz))
    seq.set_linear(body, {hit - 4}, "location")
    camera(scene, s7, [
        (s7.a, P(qx + 0.020, qy - 0.008, z + 0.012, 0.44, 48, 74, 4.5)),
        (hit, P(qx + 0.008, qy - 0.014, z + 0.004, 0.375, 52, 80, 4.5)),
        (s7.last, P(qx, qy - 0.008, z, 0.320, 58, 85, 4.5)),
    ])
    pack()


# ============================================================================= desk_plan: shot 148


def scene_desk_plan(scene):
    D, z, dp, pp = setup(mug_at=(0.24, 0.11))
    s = S(148)
    tp = pp.test_plan_card()
    zt = pp.T_CARD
    # the timeline's line, in two larger lines in place of the card's small one
    title = next(c for c in tp.root.children if c.type == "FONT" and c.data.body == s.text)
    rule = next(c for c in tp.root.children if c.name.startswith("rule"))
    bpy.data.objects.remove(title)
    bpy.data.objects.remove(rule)
    head, tail = "A TEST PLAN: FIND OUT", "BEFORE PEOPLE ARE ON BOARD"
    assert f"{head} {tail}" == s.text
    pp.T(tp.root, head, 0.0158, 0.0, 0.0700, zt, max_w=0.31)
    pp.T(tp.root, tail, 0.0158, 0.0, 0.0512, zt, max_w=0.31)
    pp.rule(tp.root, -0.153, 0.153, 0.0455, zt, 0.0009)
    tp.at(0.0, -0.11, z + 0.0004, turn=-1.0)
    come(tp.root, s.a - 4, s.a + 9, dx=0.07, dy=-0.05, turn=-7)
    heads = sorted((c for c in tp.root.children if c.name.startswith("head")), key=lambda c: c.name)
    assert len(heads) == 3
    bpy.context.view_layer.update()
    heads = sorted(heads, key=lambda h: (-round(sum(v.co.y for v in h.data.vertices) / len(h.data.vertices), 3), sum(v.co.x for v in h.data.vertices)))
    f_model, f_test, f_lim, f_seat = s.a, W("find", s.a) - 3, W("before", s.a) - 2, W("people", s.a) - 4
    a1, a2, a3 = tp["arrows"]
    pp.key_show(tp["steps"][0], f_model)
    pp.key_draw(a1, f_test - 8, f_test)
    pp.key_show([heads[0], tp["steps"][1]], f_test)
    pp.key_draw(a2, f_lim - 8, f_lim)
    pp.key_show([heads[1], tp["steps"][2]], f_lim)
    pp.key_draw(a3, f_lim + 4, f_seat)
    pp.key_show(heads[2], f_seat)
    for i, seat in enumerate(tp["seats"]):
        f = f_seat + 2 + 4 * i
        pp.key_show(seat, f)
        seq.keys(seat, "scale", [(f, (1.5, 1.5, 1.0)), (f + 5, (1.0, 1.0, 1.0))])
    pen_at(dp, 0.20, -0.16, z, 80)
    camera(scene, s, [(s.a, P(-0.006, -0.095, z, 0.450, 66, 100, 5.0)), (s.last, P(0.002, -0.113, z, 0.382, 68, 89, 5.0))], shift=-0.05)
    pack()


SCENES = [
    seq.Scene("desk_diag", (135, 136), scene_desk_diag, "DESK"),
    seq.Scene("desk_labels", (137, 138), scene_desk_labels, "DESK"),
    seq.Scene("desk_two", (139, 140), scene_desk_two, "DESK"),
    seq.Scene("desk_three", (141, 142), scene_desk_three, "DESK"),
    seq.Scene("desk_four", (143, 144), scene_desk_four, "DESK"),
    seq.Scene("desk_under", (145, 146, 147), scene_desk_under, "DESK"),
    seq.Scene("desk_plan", (148,), scene_desk_plan, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
