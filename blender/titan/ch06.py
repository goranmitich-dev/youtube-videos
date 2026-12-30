"""Titan (video 15, photoreal remake), chapter 6: "Passengers, renamed" (shots 65-78, all at the DESK).

Scenes (one .blend each):
  desk_law    65 the rule card (sub + one ticket = small passenger vessel), 66 the inspection clipboard and a rule book
  desk_reg    67 68 the registration checklist: three boxes stay empty, a pen steps down them, NO in red
  desk_web    69 the web page retyped, then the card file with no EXPERIMENTAL tab; 70 two rule books and the stamp
              that fades to a dashed outline
  desk_seats  71 five empty chairs, the label struck through and the new one; 72 the task list
  desk_tech   73 the badge and the technician's quote
  desk_ntsb   74 the report cover, 75 the quote from the report
  desk_1993   76 77 the dusty rule book and its date, 78 the paper timeline to 2023

Run (Git Bash, from the repository root):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch06.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch06 --stills --scene desk_law --jobs 1
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402

CH = seq.chapter(6)


def S(n):
    return CH.shot(n)


def W(word, after=0, nth=1):
    return CH.W(word, after, nth)


# ----------------------------------------------------------------------------- helpers


def V(x, y, z, width, elev=58.0, az=90.0, lens=55, fstop=4.0):
    """A camera pose that fills the frame with `width` meters of desk around (x, y, z)."""
    d = width * lens / 36.0
    return seq.pose((x, y, z), az, d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev)), lens=lens, fstop=fstop)


def room(mug_at=(-0.44, 0.10), dressing="back", **kw):
    """The desk and its room, nothing with words on the wall."""
    import desk
    return desk.build_desk(None, calendar=False, planner=False, dressing=dressing, mug_at=mug_at, **kw)


def drift(scene, shot, p0, p1, shift=-0.05):
    return seq.shot_cam(scene, shot, p0, p1, clip=(0.03, 60.0), shift=shift)


def path(scene, shot, pts, shift=-0.05):
    cam = seq.Cam(scene, f"cam_{shot.n}", lens=pts[0][1]["lens"], fstop=pts[0][1]["fstop"], clip=(0.03, 60.0), shift=shift).cut(shot.a)
    cam.path(pts)
    return cam


def texts(root):
    return [o for o in root.children_recursive if o.type == "FONT"]


def find_text(root, starts):
    return next(o for o in texts(root) if o.data.body.startswith(starts))


def blank_book(pp, color, name):
    """A closed rule book whose label carries only gray lines of type (no words that are not in the script)."""
    b = pp.rule_book("", color=color, name=name)
    for o in texts(b.root):
        o.hide_render = o.hide_viewport = True
    pp.bars_text(b.root, -0.048, 0.056, 0.056, -0.022, b["top"], seed=sum(map(ord, name)), pitch=0.012, h=0.0042)
    return b


def remove(obj):
    """Take a set prop's part out altogether (hiding it is undone by any later show/hide key on the whole prop)."""
    import bpy
    bpy.data.objects.remove(obj, do_unlink=True)


def start_hidden(pp, objs, f):
    """Hidden from frame f until its own key_show: after a slide() or only() of the prop it is part of, which keys
    every child visible."""
    for o in objs:
        for c in [o] + list(o.children_recursive):
            pp._hide_key(c, f, True)


def on_cut(pp, obj, f_slide, f_cut):
    """A prop that starts sliding at f_slide, before its shot, is not seen until the cut at f_cut."""
    start_hidden(pp, [obj], f_slide)
    for c in [obj] + list(obj.children_recursive):
        pp._hide_key(c, f_cut, False)


def lean_pen(dp, x, y, z, turn, name="pen"):
    p = dp.pen(name)
    p.at(x, y, z, turn)
    return p


# ============================================================================= desk_law: 65 66


def scene_desk_law(scene):
    import desk_props as dp
    import papers as pp
    D = room(mug_at=(0.23, 0.11))
    z = D["top"]

    # ---- 65: the card slides in; the sum is put together on the words; the law line last under the camera
    s = S(65)
    card = pp.rule_card().at(0.0, -0.11, z + 0.0004, turn=1.5)
    # the law line, in two larger lines
    law = find_text(card.root, "U.S. LAW")
    assert s.text.startswith("U.S. LAW: ONE PAYING PASSENGER = ")
    cut = s.text.index("= ")
    zc = law.location.z - dp.Z_INK
    remove(law)
    l1 = pp.T(card.root, s.text[:cut].strip(), 0.0130, 0.0, -0.060, zc, max_w=0.245)
    l2 = pp.T(card.root, s.text[cut:], 0.0130, 0.0, -0.077, zc, max_w=0.245)
    res = card["parts"][4]
    res.location.y = 0.006
    sub, plus, ticket, equals, result = card["parts"]
    seq.slide(card.root, s.a - 16, s.a + 9, (-0.34, 0.02, 0.0))
    pp.key_show([l1, l2], W("United") - 2, step=6)
    pp.key_stamp(sub, W("submersible") - 2)
    pp.key_show(plus, W("one") - 6)
    pp.key_stamp(ticket, W("one") - 2)
    pp.key_show(equals, W("is") - 2)
    pp.key_stamp(result, W("small") - 2)
    start_hidden(pp, [l1, l2, sub, plus, ticket, equals, result], s.a - 16)
    pen = lean_pen(dp, 0.215, -0.19, z, 74)
    path(scene, s, [
        (s.a, V(-0.030, -0.075, z, 0.48, 46, 74, fstop=3.2)),
        (W("submersible"), V(-0.008, -0.100, z, 0.36, 60, 87)),
        (s.last, V(0.0, -0.118, z, 0.325, 66, 93)),
    ], shift=-0.08)

    # ---- 66: on the cut the card is gone; the clipboard slides in and the rule book drops beside it
    s = S(66)
    pp.key_hide([card.root, pen.root], s.a)
    clip = pp.inspection_clipboard(answer="").at(-0.110, -0.105, z + 0.0004, turn=5)
    book = pp.rule_book(s.text, color="green").at(0.105, -0.110, z + 0.0004, turn=-6)
    seq.slide(clip.root, s.a - 14, s.a + 12, (-0.26, -0.04, 0.0))
    on_cut(pp, clip.root, s.a - 14, s.a)
    pp.key_drop(book.root, W("Coast", s.a) - 12, height=0.09, dur=9)
    drift(scene, s, V(0.000, -0.090, z + 0.012, 0.58, 45, 106, fstop=3.2), V(0.030, -0.105, z + 0.015, 0.43, 58, 97), shift=-0.045)


# ============================================================================= desk_reg: 67 68


def scene_desk_reg(scene):
    import desk_props as dp
    import papers as pp
    D = room(mug_at=(0.26, 0.05))
    z = D["top"]
    a, b = S(67), S(68)
    # a stack of forms under it
    for i, (dx, turn) in enumerate(((0.020, 7.0), (-0.012, -5.0))):
        dp.document_sheet(seed=30 + i, name=f"under{i}").at(dx, -0.10, z + 0.0002 + 0.0005 * i, turn=turn)
    reg = pp.registration_checklist().at(0.0, -0.11, z + 0.0016, turn=-1.0)
    assert a.text == "REGISTERED IN A STATE: NO" and b.text == "DOCUMENTED: NO · INSPECTED BY ANY COUNTRY: NO"
    f1 = W("registered", a.a) + 6
    f2 = W("documented", b.a) + 4
    f3 = W("inspected", b.a) + 4
    for v, f in zip(reg["values"], (f1, f2, f3)):
        pp.key_stamp(v, f)
    # the pen points at the box being read, then steps down
    row = [-0.11 + 0.17 / 2 - 0.042 - i * 0.043 for i in range(3)]
    pen = lean_pen(dp, -0.196, row[0] - 0.004, z + 0.003, 3)
    seq.slide(pen.root, a.a - 4, a.a + 14, (-0.10, -0.03, 0.02))
    for f_from, i in ((f2 - 16, 1), (f3 - 18, 2)):
        pp.key_move(pen.root, f_from, f_from + 11, dy=row[i] - row[i - 1])
    drift(scene, a, V(-0.030, -0.078, z, 0.40, 43, 71, fstop=2.8), V(-0.018, -0.078, z, 0.335, 49, 77, fstop=2.8), shift=-0.04)
    path(scene, b, [
        (b.a, V(0.020, -0.100, z, 0.36, 72, 97)),
        (f3, V(0.004, -0.113, z, 0.335, 68, 93)),
        (b.last, V(0.0, -0.116, z, 0.305, 64, 88)),
    ], shift=-0.055)


# ============================================================================= desk_web: 69 70


def scene_desk_web(scene):
    import desk_props as dp
    import papers as pp
    D = room(mug_at=(-0.40, 0.12))
    z = D["top"]

    # ---- 69: the printout; the product line is struck and typed again; then the card file
    s = S(69)
    web = pp.web_page(new_line=s.text).at(-0.04, -0.11, z + 0.0004, turn=1.5)
    f_strike = W("website", s.a) - 4
    pp.key_draw(web["strike"], f_strike, f_strike + 14)
    pp.key_type(web["typing"], W("became", s.a) - 4, W("submersible", s.a) + 6)
    bx, by = 0.37, -0.13
    box = pp.card_file().at(bx, by, z, turn=-4)
    beat = s.beats[0]
    slip = dp.paper_slip(beat.text, size=0.0165).at(bx - 0.195, by - 0.030, z + 0.0006, turn=-4)
    pp.key_drop(slip.root, W("such", s.a) - 6, height=0.07, dur=8)
    pp.key_move(web.root, beat.f + 6, beat.f + 24, dx=-0.30, turn=6)
    path(scene, s, [
        (s.a, V(-0.050, -0.090, z, 0.47, 49, 78, fstop=3.2)),
        (W("submersible", s.a), V(-0.040, -0.115, z, 0.345, 62, 92)),
        (beat.f - 14, V(-0.030, -0.115, z, 0.355, 60, 93)),
        (beat.f + 20, V(bx - 0.085, by + 0.010, z + 0.070, 0.48, 43, 85, fstop=5.6)),
        (s.last, V(bx - 0.075, by + 0.012, z + 0.070, 0.445, 41, 80, fstop=5.6)),
    ], shift=-0.04)

    # ---- 70: two rule books; the stamp comes down beside them, then fades to the outline of a stamp that isn't
    s = S(70)
    pp.key_hide([web.root, box.root, slip.root], s.a)
    books = [blank_book(pp, "green", "book_cg").at(-0.185, -0.085, z + 0.0004, turn=4),
             blank_book(pp, "navy", "book_cl").at(0.005, -0.090, z + 0.0004, turn=-4)]
    st = pp.stamp_tool().at(0.190, -0.075, z + 0.0004, turn=-5)
    st["pad"].location = (0.0, -0.095, 0.0)
    card = dp.quote_card(s.text, "", w=0.37, h=0.10, size=0.0240, name="nostamp").at(0.0, 0.108, z + 0.0004, turn=1)
    seq.only([o.root for o in books] + [st.root, card.root], s.a, s.b)
    start_hidden(pp, [st["ghost"], card.root], s.a)
    pp.key_show(card.root, W("Coast", s.a) - 6)
    pp.key_drop(card.root, W("Coast", s.a) - 6, height=0.05, dur=9)
    f_down = W("classification", s.a) - 8
    for f, h in ((s.a, 0.075), (f_down, 0.075), (f_down + 12, 0.0)):
        st["tool"].location.z = h
        st["tool"].keyframe_insert("location", frame=f)
    f_fade = W("experimental", s.a) + 6
    pp.key_show(st["ghost"], f_fade)
    pp.key_fade(st["fade"], f_fade, f_fade + 34, 1.0, 0.0)
    pp.key_hide(st["tool"], f_fade + 35)
    path(scene, s, [
        (s.a, V(-0.010, -0.035, z + 0.015, 0.70, 50, 101, fstop=3.5)),
        (f_fade - 10, V(-0.005, -0.030, z + 0.012, 0.62, 57, 93)),
        (s.last, V(-0.012, -0.036, z + 0.010, 0.59, 61, 87)),
    ], shift=-0.02)


# ============================================================================= desk_seats: 71 72


def scene_desk_seats(scene):
    import desk_props as dp
    import papers as pp
    D = room(mug_at=(0.27, 0.10))
    z = D["top"]

    # ---- 71
    s = S(71)
    new_text = s.beats[0].text
    seats = pp.seat_row().at(0.0, -0.075, z + 0.0004)
    # the old label: the timeline's words, with the strike through the quoted word only
    old = seats["old"]
    t = find_text(old, "\u201c")
    t.data.body = s.text
    t.data.size = 0.019
    dp.fit_width(t, 0.188)
    x0, x1, _, _ = dp.text_box(t)
    whole = pp.measure(s.text, t.data.size)
    pre = pp.measure("NOT ", t.data.size)
    xa = x0 + (x1 - x0) * pre / whole
    remove(seats["strike"])
    strike = pp.line(old, [(xa - 0.002, -0.003), (x1 + 0.004, 0.002)], 0.0017, dp.mat("ink_red"), dp.T_CARD)
    pp.hidden(strike)
    nt = find_text(seats["new"], "\u201c")
    nt.data.body = new_text
    dp.fit_width(nt, 0.228)
    f_strike = W("called", s.a) + 2
    pp.key_draw(strike, f_strike, f_strike + 14)
    # the chairs drop in one after another
    for i, c in enumerate(seats["seats"]):
        pp.key_drop(c, s.a + 2 + 6 * i, height=0.05, dur=8)
    # the new label drops over the old one
    nw = seats["new"]
    f_new = s.beats[0].f - 6
    nw.location = (0.004, -0.064, 0.0052)
    pp.key_drop(nw, f_new, height=0.075, dur=10)
    path(scene, s, [
        (s.a, V(-0.022, -0.085, z + 0.030, 0.48, 35, 76, fstop=3.2)),
        (f_new, V(-0.004, -0.100, z + 0.022, 0.405, 41, 88, fstop=3.5)),
        (s.last, V(0.004, -0.103, z + 0.020, 0.375, 44, 95, fstop=3.5)),
    ], shift=-0.055)

    # ---- 72
    s = S(72)
    pp.key_hide(seats.root, s.a)
    tl = pp.task_list().at(0.015, -0.105, z + 0.0004, turn=-3)
    pen = lean_pen(dp, 0.165, -0.155, z + 0.001, 118, "pen72")
    seq.only([tl.root, pen.root], s.a, s.b)
    for tk, word in zip(tl["ticks"], ("cleaning", "charging")):
        f = W(word, s.a) - 2
        pp.key_draw(tk, f, f + 8)
    drift(scene, s, V(0.035, -0.085, z, 0.44, 52, 113, fstop=2.8), V(0.010, -0.105, z, 0.33, 58, 102, fstop=3.2), shift=-0.055)


# ============================================================================= desk_tech: 73


def scene_desk_tech(scene):
    import desk_props as dp
    import papers as pp
    D = room(mug_at=(0.02, 0.12))
    z = D["top"]
    s = S(73)
    badge = pp.badge("OPERATIONS TECHNICIAN").at(-0.150, -0.110, z + 0.0004, turn=8)
    q = pp.quote_sheet(s.text, w=0.28, h=0.18, size=0.0190, marked=False).at(0.085, -0.105, z + 0.0004, turn=-2)
    seq.slide(badge.root, s.a - 14, s.a + 10, (-0.15, -0.02, 0.0))
    f_q = W("one", s.a) - 6
    seq.slide(q.root, f_q, f_q + 18, (0.42, 0.04, 0.0))
    pp.key_wipe(q["bands"], W("you", s.a) - 2, W("compensation", s.a) + 10)
    pp.key_show(q["bands"][0], W("you", s.a) - 1)
    pen = lean_pen(dp, 0.10, -0.245, z + 0.001, 9)
    path(scene, s, [
        (s.a, V(-0.125, -0.075, z, 0.40, 42, 72, fstop=2.8)),
        (f_q - 4, V(-0.100, -0.090, z, 0.38, 48, 77, fstop=3.2)),
        (W("you", s.a) - 6, V(0.000, -0.108, z, 0.50, 64, 90, fstop=4.5)),
        (s.last, V(0.045, -0.110, z, 0.41, 68, 96, fstop=4.5)),
    ], shift=-0.045)


# ============================================================================= desk_ntsb: 74 75


def scene_desk_ntsb(scene):
    import desk_props as dp
    import papers as pp
    D = room(mug_at=(-0.27, 0.07))
    z = D["top"]

    # ---- 74: the report lands, a strip of paper beside it
    s = S(74)
    rep = pp.ntsb_report().at(-0.02, -0.075, z + 0.0004, turn=4)
    slip = dp.paper_slip(s.text, size=0.0185, name="polite").at(0.005, -0.160, z + rep["top"] + 0.0012, turn=-3)
    pp.key_drop(rep.root, s.a - 3, height=0.11, dur=9)
    pp.key_drop(slip.root, W("less", s.a) - 6, height=0.06, dur=8)
    drift(scene, s, V(0.000, -0.060, z + 0.012, 0.64, 44, 66, fstop=2.8), V(0.000, -0.095, z + 0.010, 0.47, 55, 78, fstop=3.2), shift=-0.035)

    # ---- 75: the page with the quote slides over; the highlighter runs with the reading
    s = S(75)
    pp.key_hide([slip.root, rep.root], s.a)
    q = pp.quote_sheet(s.text, "", "NTSB \u00b7 MIR-25-36", w=0.27, h=0.19, size=0.0162, marked=False, name="ntsbq")
    q.at(0.075, -0.125, z + rep["top"] + 0.0016, turn=-3)
    seq.slide(q.root, s.a - 12, s.a + 10, (0.22, -0.02, 0.0))
    on_cut(pp, q.root, s.a - 12, s.a)
    pen = lean_pen(dp, 0.10, -0.262, z + 0.001, 12, "pen75")
    seq.only([pen.root], s.a, s.b)
    f0, f1 = W("OceanGate's", s.a) - 2, W("ride", s.a) + 8
    pp.key_wipe(q["bands"], f0, f1)
    pp.key_show(q["bands"][0], f0 + 1)          # key_wipe leaves the first band to whoever built it
    path(scene, s, [
        (s.a, V(0.060, -0.100, z + 0.012, 0.47, 52, 103, fstop=3.2)),
        (f0, V(0.074, -0.100, z + 0.010, 0.39, 64, 94, fstop=4.0)),
        (s.last, V(0.076, -0.098, z + 0.010, 0.355, 69, 86, fstop=4.0)),
    ], shift=-0.05)


# ============================================================================= desk_1993: 76 77 78


def scene_desk_1993(scene):
    import desk_props as dp
    import papers as pp
    D = room(mug_at=(0.30, 0.10))
    z = D["top"]
    a, b, c = S(76), S(77), S(78)
    title, date = b.text.split(" · ")
    book = pp.rule_book(title, date=date, color="tan", dusty=True, name="old").at(-0.03, -0.095, z + 0.0004, turn=5)
    slip = dp.quote_card(a.text, "", w=0.235, h=0.080, size=0.0230, name="helped").at(0.075, 0.075, z + 0.0006, turn=-4)
    seq.slide(book.root, a.a - 14, a.a + 12, (-0.24, 0.04, 0.0))
    pp.key_drop(slip.root, W("rule", a.a) - 8, height=0.06, dur=8)
    drift(scene, a, V(0.005, -0.035, z + 0.025, 0.56, 40, 69, fstop=2.8), V(0.000, -0.045, z + 0.022, 0.46, 50, 78, fstop=3.2), shift=-0.02)

    # ---- 77: close on the cover; a red pen ring goes round the year
    pp.key_hide(slip.root, b.a)
    d = book["date"]
    ring = pp.ring(book.root, d.location.x, d.location.y + 0.0078, book["top"], 0.038, 0.015, radius=0.0011)
    pp.hidden(ring)
    f_ring = W("1993", b.a) - 2
    pp.key_draw(ring, f_ring, f_ring + 16)
    path(scene, b, [
        (b.a, V(-0.030, -0.060, z + 0.03, 0.42, 58, 103, fstop=3.5)),
        (f_ring, V(-0.028, -0.078, z + 0.03, 0.36, 68, 96, fstop=4.0)),
        (b.last, V(-0.027, -0.082, z + 0.03, 0.325, 70, 91, fstop=4.0)),
    ], shift=-0.045)

    # ---- 78: the timeline: two marks close together in 1993, then nothing all the way to 2023
    pp.key_hide(book.root, c.a)
    law, never = c.text.split(" · ")
    strip = dp.timeline_strip([(0.04, "JULY 1993"), (0.42, f"DECEMBER 1993\n{law}"), (0.95, "2023")],
                              length=0.66, width=0.135, roll=False, size=0.0220, bracket=(0.42, 0.95, never))
    strip.at(0.0, -0.11, z + 0.0004)
    lab = strip["bracket_label"]
    lab.data.size = 0.0235
    lab.location.y -= 0.011                                  # clear of the pen bracket
    seq.only([strip.root], c.a, c.b)
    f_law = W("changed", c.a) - 4
    f_br = W("guidance", c.a) - 4
    start_hidden(pp, [o for m in strip["marks"][1:] for o in m] + [strip["bracket"], lab], c.a)
    for dot, lbl in strip["marks"][1:2]:
        pp.key_show([dot, lbl], f_law)
    pp.key_show(strip["marks"][2][0], f_br + 30)
    pp.key_show(strip["marks"][2][1], f_br + 30)
    strip["bracket"]["len"] = 1.0
    pp.key_draw(strip["bracket"], f_br, f_br + 34)
    pp.key_show(lab, W("never", c.a) - 2)
    x = strip["x_of"]
    path(scene, c, [
        (c.a, V(x(0.22), -0.095, z, 0.50, 52, 76, fstop=3.2)),
        (f_law + 16, V(x(0.40), -0.105, z, 0.52, 58, 83, fstop=3.5)),
        (W("never", c.a) + 14, V(0.0, -0.098, z, 0.71, 58, 91, fstop=5.0)),
        (c.last, V(0.003, -0.100, z, 0.685, 58, 93, fstop=5.0)),
    ], shift=-0.045)


SCENES = [
    seq.Scene("desk_law", (65, 66), scene_desk_law, "DESK"),
    seq.Scene("desk_reg", (67, 68), scene_desk_reg, "DESK"),
    seq.Scene("desk_web", (69, 70), scene_desk_web, "DESK"),
    seq.Scene("desk_seats", (71, 72), scene_desk_seats, "DESK"),
    seq.Scene("desk_tech", (73,), scene_desk_tech, "DESK"),
    seq.Scene("desk_ntsb", (74, 75), scene_desk_ntsb, "DESK"),
    seq.Scene("desk_1993", (76, 77, 78), scene_desk_1993, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
