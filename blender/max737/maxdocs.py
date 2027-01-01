"""737 MAX (photoreal remake), DESK set: the papers of chapters 7 to 11, on New Glenn's bright desk. Meters.

    import maxdocs as md
    P = md.build_docs(STATE, scene, **text)        # builds the desk and its daylight and lays STATE; returns a dict
    P = md.build_docs(STATE, scene, D=D, **text)   # or lays STATE on a desk already built (desk.build_desk)
    rig = md.camera(STATE, "form")                 # or an index; md.VIEWS[STATE] = [(name, target, az, dist, height, lens, fstop)]

Everything that appears on a word starts hidden; frames are scene frames. md.reveal(P) shows it all (finished look).

States (views): PROC(card) BULLETIN(sheet, close) REPORTS(two) FINDINGS(form) COURT(stack, tag, quote)
LINE(deal, dismissed, denied, all, cards) CHEAP(row) DIAG(form) ONE(plaque, sales, arrows: shots 134-136)
FLOW(chart) SIGNED(checklist, plates). Keys: key_step, key_highlight, key_line, key_scale, key_finding, key_card,
key_tag, key_quote, key_flag, key_cards, key_cheap, key_title, key_numbers, key_symptom, key_brochure, key_spec,
key_arrows, key_flow, key_sign, key_question (arguments beside each function; P is the dict build_docs returns).
Empties: P["plaque_spot"] (ONE), P["cap_spot"] (FLOW). No Value nodes.
"""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
for _p in ("gpsdown", "solarstorm", "titan", "newglenn", "lib"):
    _q = os.path.abspath(os.path.join(HERE, "..", _p))
    if _q not in [os.path.abspath(q) for q in sys.path]:
        sys.path.append(_q)
import e2f  # noqa: E402
import desk  # noqa: E402
import desk_props as dp  # noqa: E402
import papers as pp  # noqa: E402  (Titan's)
import words  # noqa: E402
from desk_props import Ink, P as Prop, emp, mat, slab, T_CARD, T_SHEET, Z_PRINT, Z_INK, Z_PEN  # noqa: E402
from papers import T, rule, box_frame, bars_text, sheet, col_mat, hidden, set_shown, key_show, measure, wrap  # noqa: E402

LIGHT = dict(daylight=165.0, lamp=1.2)
MUG = (-0.40, 0.12)


def _red():
    return words.paint(words.RED, name="md_red")


def _gold():
    return words.paint(words.GOLD, name="md_gold")


def _mark():  # highlighter
    return col_mat("md_hl", (0.86, 0.60, 0.05), rough=0.8)


def _lay(p, D, x, y, turn=0.0, lift=0.0):
    return p.at(x, y, D["top"] + 0.0005 + lift, turn)


def _para(parent, body, size, width, x, y, z, m=None, align="LEFT", font="bold", lead=1.32):
    """Wrapped lines; y is the middle of the whole block. Returns the text objects."""
    lines = wrap(body, size, width, font)
    top = y + (len(lines) - 1) * size * lead / 2
    return [T(parent, ln, size, x, top - i * size * lead - size * 0.36, z, m, align=align, font=font, max_w=width)
            for i, ln in enumerate(lines)]


def _disc(parent, x, y, r, z, m, n=28, name="disc"):
    return Ink().disc(x, y, r, n).build(name, m, parent, z + Z_PRINT)


def _poly(parent, pts, z, m, name="poly"):
    ink = Ink()
    ink.polys.append(list(pts))
    return ink.build(name, m, parent, z + Z_PRINT)


def _hide(P, obj):
    for o in (obj if isinstance(obj, (list, tuple)) else [obj]):
        hidden(o)
        P["hidden"].append(o)
    return obj


def _band(P, t, z):
    x0, x1, _, _ = dp.text_box(t)
    s = t.data.size
    b = pp.band(t.parent, t.location.x + x0 - s * 0.2, t.location.x + x1 + s * 0.2, t.location.y - s * 0.24,
                t.location.y + s * 0.92, z, _mark())
    return _hide(P, b)


def _tube(name, pts, r, m, parent):
    return dp.tube(name, pts, r, m, parent, smooth=False)


def _clip_board(name, w, h, D, x, y, turn=0.0):
    """A clipboard of any size with a blank sheet; returns (prop, form empty, z of the form's paper face)."""
    p = Prop(root=emp(name))
    r = p.root
    bt = 0.003
    bw, bh = w + 0.022, h + 0.052
    dp.plate(name + "_board", dp.rounded(bw, bh, 0.009), bt, mat("hardboard"), r)
    form = emp(name + "_form", r, (0, -0.012, bt + 0.0002))
    slab(name + "_sheet", w, h, T_SHEET, mat("paper"), form)
    zc = bt + T_SHEET + 0.0006
    cw = min(0.11, w * 0.4)
    slab(name + "_clip_plate", cw, 0.022, 0.0016, mat("steel"), r, 0, bh / 2 - 0.016, zc, bevel=0.0005)
    _tube(name + "_clip_bar", [(-cw / 2, bh / 2 - 0.011, zc + 0.006), (cw / 2, bh / 2 - 0.011, zc + 0.006)], 0.005, mat("steel"), r)
    slab(name + "_clip_lip", cw * 0.8, 0.012, 0.0014, mat("steel"), r, 0, bh / 2 - 0.030, zc, bevel=0.0004)
    _lay(p, D, x, y, turn)
    return p, form, T_SHEET


# ----------------------------------------------------------------------------- 89: procedure card


def l_proc(P, D, header="RUNAWAY TRIM", steps=("CUTOUT SWITCHES", "TRIM BY HAND")):
    p = Prop(root=emp("md_proc"))
    r = p.root
    w, h = 0.40, 0.17
    # the laminate: a glossy clear-looking rim a little larger than the card
    lam = e2f.mat_plain("md_laminate", (0.42, 0.45, 0.48), rough=0.12, **{"Coat Weight": 0.6})
    dp.plate("md_proc_lam", dp.rounded(w + 0.018, h + 0.018, 0.012), 0.0007, lam, r)
    face = e2f.mat_plain("md_proc_face", (0.70, 0.70, 0.67), rough=0.42, **{"Coat Weight": 0.25, "Coat Roughness": 0.18, "Specular IOR Level": 0.2})
    dp.plate("md_proc_card", dp.rounded(w, h, 0.008), 0.0006, face, r, z=0.0007)
    z = 0.0013
    Ink().rect(-w / 2 + 0.006, h / 2 - 0.040, w / 2 - 0.006, h / 2 - 0.006).build("md_proc_bar", mat("navy"), r, z + Z_PRINT)
    T(r, header, 0.0185, 0.0, h / 2 - 0.030, z + 0.0002, mat("ink_white"), spacing=1.12)
    parts = []
    for i, body in enumerate(steps):
        g = emp(f"md_step{i}", r)
        cx = -0.112 if i == 0 else 0.112
        box_frame(g, cx, -0.022, 0.150, 0.096, z, 0.0016)
        _disc(g, cx, 0.006, 0.0135, z, mat("ink"))
        T(g, str(i + 1), 0.019, cx, -0.0008, z + 0.0003, mat("ink_white"))
        _para(g, body, 0.0205, 0.136, cx, -0.040, z, align="CENTER")
        parts.append(g)
    arrow = emp("md_arrow", r)
    Ink().rect(-0.027, -0.0255, 0.010, -0.0185).build("shaft", mat("ink"), arrow, z + Z_PRINT)
    _poly(arrow, [(0.006, -0.035), (0.029, -0.022), (0.006, -0.009)], z, mat("ink"))
    _hide(P, [parts[1], arrow])
    P["card"], P["steps"], P["arrow"] = p, parts, arrow
    _lay(p, D, 0.0, -0.11, -1.5)


def key_step(P, i, f):
    """Step 1 (the second box) appears with its arrow on frame f; step 0 is there from the start."""
    if i == 0:
        key_show(P["steps"][0], f)
    else:
        key_show([P["arrow"]], f - 4)
        key_show(P["steps"][i], f)


# ----------------------------------------------------------------------------- 88, 100: bulletin


def l_bulletin(P, D, title="BULLETIN", date="NOVEMBER 2018 \u00b7 ALL MAX PILOTS", word="MCAS"):
    p, r, z = _clip_board("md_bull", 0.216, 0.250, D, 0.0, -0.11, -2)
    x0, x1 = -0.090, 0.090
    T(r, title, 0.028, x0, 0.078, z, align="LEFT", spacing=1.08, max_w=x1 - x0)
    T(r, date, 0.0095, x0, 0.062, z, mat("ink_gray"), align="LEFT", max_w=x1 - x0)
    rule(r, x0, x1, 0.052, z, 0.0022)
    bars_text(r, x0, x1, 0.040, 0.006, z, seed=11)
    t = T(r, word, 0.030, 0.0, -0.033, z)
    P["word_band"] = _band(P, t, z)
    bars_text(r, x0, x1, -0.046, -0.108, z, seed=12)
    P["root"], P["board"] = p.root, p


def key_highlight(P, f0, f1):
    pp.key_wipe(P["word_band"], f0, f1)


# ----------------------------------------------------------------------------- 109: two reports


def _report(D, name, x, y, turn, title, sub, color, line_text, P):
    p = Prop(root=emp(name))
    r = p.root
    w, h, t = 0.250, 0.238, 0.010
    slab(name + "_pages", w - 0.004, h - 0.004, t, mat("paper"), r, 0.002, 0)
    for k in range(1, 5):
        slab(name + "_leaf", w - 0.0036, h - 0.0036, 0.0003, mat("ink_light"), r, 0.002, 0, k * 0.0019)
    slab(name + "_cover", w, h, 0.0007, mat("ivory"), r, 0, 0, t)
    z = t + 0.0007
    slab(name + "_binding", 0.018, h, 0.0010, mat(color), r, -w / 2 + 0.009, 0, z - 0.0004)
    x0, x1 = -w / 2 + 0.030, w / 2 - 0.012
    cx, width = (x0 + x1) / 2, x1 - x0
    rule(r, x0, x1, h / 2 - 0.030, z, 0.007, mat(color))
    _para(r, title, 0.0235, width, x0, h / 2 - 0.058, z, lead=1.2)
    T(r, sub, 0.0125, x0, h / 2 - 0.102, z, mat("ink_gray"), align="LEFT", max_w=width)
    bars_text(r, x0, x1, -0.004, -0.032, z, seed=len(title))
    t1 = T(r, line_text, 0.0200, cx, -0.056, z, max_w=width - 0.006)
    p["band"] = _band(P, t1, z)
    bars_text(r, x0, x1, -0.074, -0.106, z, seed=len(title) + 3)
    _lay(p, D, x, y, turn)
    return p


def l_reports(P, D, titles=("FINAL REPORT", "COMMENTS ON THE REPORT"), subs=("THE LEAD INVESTIGATORS", "OTHER INVESTIGATORS"),
              line="ERRONEOUS AOA \u2192 MCAS"):
    a = _report(D, "md_rep_a", -0.140, -0.135, 2.5, titles[0], subs[0], "navy", line, P)
    b = _report(D, "md_rep_b", 0.140, -0.135, -2.5, titles[1], subs[1], "ink_gray", line, P)
    P["covers"] = [a, b]
    # a small brass balance behind them
    s = Prop(root=emp("md_scale"))
    r = s.root
    brass = mat("brass")
    dp.vlathe("md_scale_base", [(0.0, 0.0), (0.0, 0.050), (0.010, 0.048), (0.016, 0.016), (0.024, 0.006), (0.094, 0.005), (0.102, 0.008), (0.110, 0.0)], 48, [brass], parent=r)
    beam = emp("md_scale_beam", r, (0, 0, 0.094))
    _tube("md_beam", [(-0.105, 0, 0), (0.105, 0, 0)], 0.0035, brass, beam)
    pans = []
    for sx in (-1, 1):
        hang = emp(f"md_hang{sx}", beam, (sx * 0.105, 0, 0))
        for a2 in (90, 210, 330):
            c, sn = math.cos(math.radians(a2)), math.sin(math.radians(a2))
            _tube("md_chain", [(0, 0, 0), (0.032 * c, 0.032 * sn, -0.056)], 0.0007, brass, hang)
        dp.vlathe("md_pan", [(-0.064, 0.0), (-0.064, 0.018), (-0.058, 0.036), (-0.055, 0.036), (-0.060, 0.017), (-0.060, 0.0)], 48, [brass], parent=hang)
        pans.append(hang)
    s.at(0.0, 0.055, D["top"])
    P["scale"], P["beam"], P["pans"] = s, beam, pans


def key_line(P, f0, f1):
    """The shared line is highlighted on both covers at once."""
    for c in P["covers"]:
        pp.key_wipe(c["band"], f0, f1)


def _tip(P, deg):
    a = math.radians(deg)
    P["beam"].rotation_euler = (0, a, 0)
    for h in P["pans"]:
        h.rotation_euler = (0, -a, 0)


def key_scale(P, f0, f1, deg=6.0):
    for f, d in ((f0, 0.0), (f1, deg)):
        _tip(P, d)
        for o in [P["beam"]] + P["pans"]:
            o.keyframe_insert("rotation_euler", frame=f)


# ----------------------------------------------------------------------------- 113-115: findings

FINDINGS = ("A HAZARD RATED TOO LOW", "PAPERWORK DIDN\u2019T FOLLOW THE DESIGN", "CHECKING LEFT TO THE MAKER", "PILOTS KEPT IN THE DARK")


def _ladder(g, z):
    ink = Ink().seg((-0.014, -0.017), (-0.009, 0.018), 0.0022).seg((0.014, -0.017), (0.009, 0.018), 0.0022)
    for k in range(4):
        y = -0.012 + k * 0.0088
        ink.rect(-0.013 + k * 0.001, y, 0.013 - k * 0.001, y + 0.0022)
    ink.build("ladder", mat("ink"), g, z + Z_PRINT)
    _poly(g, [(-0.027, -0.007), (-0.017, -0.002), (-0.027, 0.003)], z, mat("ink"))  # where it was rated: low


def _wedges(g, z):
    _poly(g, [(-0.027, -0.012), (-0.002, -0.012), (-0.002, -0.006)], z, mat("ink_gray"))
    _poly(g, [(0.002, -0.012), (0.029, -0.012), (0.029, 0.015)], z, mat("ink"))


def _stamp_icon(g, z):
    for x in (-0.026, 0.026):
        box_frame(g, x, -0.008, 0.018, 0.012, z, 0.0016)
    ink = Ink().rect(-0.012, -0.015, 0.012, -0.008).rect(-0.004, -0.008, 0.004, 0.008).disc(0, 0.012, 0.0085)
    ink.build("stampicon", mat("ink"), g, z + Z_PRINT)


def _cap_icon(g, z):
    """A peaked cap from the front: a wide flat crown, the band with its badge button, the curved visor."""
    crown = [(-0.019, -0.002), (-0.030, 0.008), (-0.028, 0.013), (-0.016, 0.017), (0.0, 0.0185), (0.016, 0.017), (0.028, 0.013),
             (0.030, 0.008), (0.019, -0.002)]
    _poly(g, crown, z, mat("ink_gray"))
    Ink().rect(-0.019, -0.010, 0.019, -0.002).build("capband", mat("ink"), g, z + Z_PRINT * 1.2)
    Ink().poly([(-0.018, -0.006), (0.018, -0.006)], 0.0012).build("braid", mat("ink_light"), g, z + Z_PRINT * 1.6)
    low = [(0.021 * math.cos(math.radians(a)), -0.010 + 0.0085 * math.sin(math.radians(a))) for a in range(180, 361, 15)]
    up = [(0.021 * math.cos(math.radians(a)), -0.010 + 0.0030 * math.sin(math.radians(a))) for a in range(345, 194, -15)]
    _poly(g, low + up, z + 0.00008, mat("ink"))
    _disc(g, 0, 0.0045, 0.0042, z + 0.00012, mat("ink_light"))
    ink = Ink()                                                   # the shadow it sits in
    for k in range(9):
        ink.seg((-0.032 + k * 0.0075, -0.0245), (-0.025 + k * 0.0075, -0.0200), 0.0011)
    ink.build("shade", mat("ink_gray"), g, z + Z_PRINT)


def l_findings(P, D, heading="FINDINGS", items=FINDINGS):
    p = Prop(root=emp("md_find"))
    r = p.root
    w, h = 0.47, 0.215
    slab("md_find_sheet", w, h, T_SHEET, mat("paper"), r)
    z = T_SHEET
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.014
    T(r, heading, 0.022, x0, h / 2 - 0.037, z, align="LEFT", spacing=1.14, max_w=x1 - x0)
    rule(r, x0, x1, h / 2 - 0.048, z, 0.0022)
    P["rows"] = []
    icons = (_ladder, _wedges, _stamp_icon, _cap_icon)
    for i, body in enumerate(items):
        y = h / 2 - 0.070 - i * 0.039
        T(r, f"{i + 1}.", 0.017, x0, y - 0.0062, z, align="LEFT")
        rule(r, x0 + 0.090, x1, y - 0.019, z, 0.0006, mat("ink_light"))
        g = emp(f"md_find_row{i}", r)
        ic = emp(f"md_find_icon{i}", g, (x0 + 0.051, y, 0))
        icons[i](ic, z)
        T(g, body, 0.0192, x0 + 0.094, y - 0.0062, z, mat("ink_blue"), align="LEFT", max_w=x1 - x0 - 0.096)
        P["rows"].append(_hide(P, g))
    P["form"] = p
    _lay(p, D, 0.0, -0.11, -1.0)
    _lay(dp.pen("md_pen_f"), D, 0.255, -0.165, 76)


def key_finding(P, i, f):
    """Line i (0..3) and its pictogram appear on frame f."""
    key_show(P["rows"][i], f)


# ----------------------------------------------------------------------------- 117, 120, 123: court


def l_court(P, D, caption="CRIMINAL CASE \u00b7 FRAUD CHARGE", date="JANUARY 2021", head="SETTLEMENT",
            figure="$2.5 BILLION", under="TWO EMPLOYEES MISLED THE REGULATOR", tag="BREACHED?",
            quote="NOT IN THE PUBLIC INTEREST, BUT NO POWER TO STOP IT", source="THE JUDGE, NOVEMBER 2025 \u00b7 PARAPHRASED"):
    rnd = random.Random(5)
    st = Prop(root=emp("md_court"))
    r = st.root
    w, h = 0.216, 0.270
    for k in range(9):
        slab(f"md_court_s{k}", w, h, 0.0011, mat("paper" if k % 3 else "ivory"), r, rnd.uniform(-0.004, 0.004),
             rnd.uniform(-0.004, 0.004), k * 0.0012, turn=rnd.uniform(-2.2, 2.2))
    top = emp("md_court_top", r, (0, 0, 9 * 0.0012))
    slab("md_court_page", w, h, T_SHEET, mat("paper"), top)
    z = T_SHEET
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.018
    # a courthouse in line drawing
    ink = Ink().poly([(-0.042, 0.096), (0.0, 0.118), (0.042, 0.096)], 0.0016, closed=True)
    for k in range(5):
        ink.rect(-0.034 + k * 0.016, 0.064, -0.030 + k * 0.016, 0.092)
    ink.rect(-0.044, 0.058, 0.044, 0.061).rect(-0.048, 0.052, 0.048, 0.055)
    ink.build("courthouse", mat("ink"), top, z + Z_PRINT)
    T(top, caption, 0.0115, 0.0, 0.034, z, max_w=x1 - x0)
    rule(top, x0, x1, 0.026, z, 0.0012)
    T(top, head, 0.018, 0.0, 0.001, z, spacing=1.12, max_w=x1 - x0)
    T(top, date, 0.012, 0.0, -0.018, z, mat("ink_gray"))
    bars_text(top, x0, x1, -0.034, -0.120, z, seed=23)
    _lay(st, D, -0.125, -0.115, 3)
    P["stack"] = st

    c = sheet("md_money", 0.232, 0.135, "card", T_CARD)
    rc = c.root
    box_frame(rc, 0, 0, 0.219, 0.122, T_CARD, 0.0012)
    T(rc, figure, 0.032, 0.0, 0.013, T_CARD, max_w=0.205)
    _para(rc, under, 0.0150, 0.205, 0.0, -0.028, T_CARD, align="CENTER")
    _lay(c, D, 0.125, -0.095, -3, 0.001)
    _hide(P, rc)
    P["money"] = c

    # the red tag on its string
    tg = Prop(root=emp("md_tag"))
    rt = tg.root
    red = e2f.mat_plain("md_tagred", (0.50, 0.020, 0.014), rough=0.6)
    tw, th = 0.135, 0.052
    dp.plate("md_tag_body", [(-tw / 2 + 0.016, -th / 2), (tw / 2, -th / 2), (tw / 2, th / 2), (-tw / 2 + 0.016, th / 2), (-tw / 2, 0)], 0.0012, red, rt)
    _disc(rt, -tw / 2 + 0.014, 0, 0.0042, 0.0012, mat("matte_black"))
    T(rt, tag, 0.018, 0.010, -0.0065, 0.0012, mat("ink_white"), max_w=tw - 0.036)
    _tube("md_string", [(-tw / 2 + 0.014, 0, 0.0018), (-tw / 2 - 0.018, 0.012, 0.0012), (-tw / 2 - 0.036, 0.040, 0.0008),
                        (-tw / 2 - 0.020, 0.062, 0.0008), (-tw / 2 + 0.002, 0.054, 0.0008)], 0.0007, mat("twine"), rt)
    tg.at(-0.085, -0.170, D["top"] + 0.0140, turn=8)
    _hide(P, rt)
    P["tag"] = tg

    q = sheet("md_quote", 0.30, 0.165, "ivory", T_CARD)
    rq = q.root
    T(rq, "\u201c", 0.05, -0.127, 0.030, T_CARD, mat("ink_gray"))
    _para(rq, quote, 0.0185, 0.235, 0.008, 0.012, T_CARD, align="CENTER")
    rule(rq, -0.05, 0.05, -0.044, T_CARD, 0.0012)
    T(rq, source, 0.0100, 0.0, -0.064, T_CARD, mat("ink_gray"), max_w=0.28)
    _lay(q, D, 0.52, -0.11, -2)
    P["quote"] = q


def key_card(P, f):
    """The money card slides in from the right and lands on frame f."""
    r = P["money"].root
    key_show(r, f - 8)
    x = r.location.x
    for fr, v in ((f - 8, x + 0.34), (f - 3, x + 0.04), (f, x)):
        r.location.x = v
        r.keyframe_insert("location", frame=fr)


def key_tag(P, f):
    """The red tag drops onto the page, landing on frame f."""
    r = P["tag"].root
    key_show(r, f - 7)
    x, y, z = r.location
    for fr, v in ((f - 7, (x - 0.22, y - 0.14, z + 0.11)), (f - 2, (x - 0.02, y - 0.012, z + 0.025)), (f, (x, y, z))):
        r.location = v
        r.keyframe_insert("location", frame=fr)


def key_quote(P, f):
    """Optional: the quote card drops in, landing on frame f (it is there by default)."""
    pp.key_drop(P["quote"].root, f - 8, height=0.05, dur=8)


# ----------------------------------------------------------------------------- 121, 122, 124, 132: timeline

FLAGS = (("2024", "GUILTY PLEA"), ("2024", "REJECTED"), ("2025", "NEW DEAL"), ("NOV 2025", "CASE DISMISSED"), ("2026", "APPEAL DENIED"))
FIXES = ("READS BOTH VANES", "ACTS ONCE PER EVENT", "NEVER STRONGER THAN THE PILOT", "DISAGREE ALERT FOR ALL")
FLAG_X = (-0.40, -0.20, 0.0, 0.24, 0.48)
LINE_Y = -0.12


def l_line(P, D, flags=FLAGS, cards=FIXES, year="2017"):
    st = Prop(root=emp("md_strip"))
    r = st.root
    slab("md_strip_paper", 1.28, 0.085, 0.0006, mat("ivory"), r, 0.04, 0, 0)
    z = 0.0006
    ink = Ink().rect(-0.57, -0.0018, 0.65, 0.0018)
    for i in range(82):
        x = -0.57 + i * 0.015
        ink.rect(x - 0.0006, -0.012 if i % 5 == 0 else -0.007, x + 0.0006, 0.0)
    ink.build("ticks", mat("ink"), r, z + Z_PRINT)
    st.at(0.0, LINE_Y, D["top"] + 0.0005)
    P["strip"] = st
    P["flags"] = []
    steel = mat("steel")
    for i, (date, body) in enumerate(flags):
        root = emp(f"md_flag{i}", None, (FLAG_X[i], LINE_Y, D["top"] + 0.0016))
        _disc(root, 0, 0, 0.0085, 0.0, mat("ink"))
        stand = emp(f"md_flag{i}_stand", root)
        _tube("md_pole", [(0, 0, 0), (0, 0, 0.058)], 0.0022, steel, stand)
        # the flag's face: paper frame (x right, y up the page) stood upright, leaning back a little
        face = emp(f"md_flag{i}_face", stand, (0, -0.003, 0.094), (math.radians(72), 0, 0))
        dp.plate("md_flag_card", dp.rounded(0.182, 0.096, 0.005), 0.0012, mat("card"), face)
        fz = 0.0012
        Ink().rect(-0.091 + 0.004, 0.005, 0.091 - 0.004, 0.044).build("band", mat("navy"), face, fz + Z_PRINT)
        T(face, date, 0.0285, 0.0, 0.0145, fz + 0.0002, mat("ink_white"), max_w=0.170)
        T(face, body, 0.0290, 0.0, -0.032, fz, max_w=0.172)
        _hide(P, root)
        P["flags"].append((root, stand))
    # 132: the year mark and the four small cards
    mk = emp("md_mark", None, (0.06, LINE_Y, D["top"] + 0.0016))
    _tube("md_mpole", [(0, 0.028, 0), (0, 0.028, 0.085)], 0.003, steel, mk)
    face = emp("md_mark_face", mk, (0, 0.025, 0.092), (math.radians(68), 0, 0))
    dp.plate("md_mark_card", dp.rounded(0.125, 0.052, 0.004), 0.0012, mat("navy"), face)
    T(face, year, 0.032, 0.0, -0.0115, 0.0012, mat("ink_white"))
    Ink().rect(-0.0022, -0.125, 0.0022, 0.035).build("mline", mat("ink"), mk, 0.0003)
    P["mark"] = _hide(P, mk)
    P["cards"] = []
    for i, body in enumerate(cards):
        c = sheet(f"md_fixc{i}", 0.315, 0.040, "card", T_CARD)
        box_frame(c.root, 0, 0, 0.305, 0.032, T_CARD, 0.0012)
        T(c.root, body, 0.0176, 0.0, -0.0063, T_CARD, max_w=0.29)
        _lay(c, D, -0.140, LINE_Y + 0.052 - i * 0.047, 0.0, 0.004)
        _hide(P, c.root)
        P["cards"].append(c)


def key_flag(P, i, f):
    """Flag i (0..4: plea, rejected, new deal, dismissed, denied) stands up; upright on frame f + 2."""
    root, stand = P["flags"][i]
    key_show(root, f - 6)
    for fr, a in ((f - 6, -88.0), (f, -8.0), (f + 2, 5.0), (f + 5, 0.0)):
        stand.rotation_euler = (math.radians(a), 0, 0)
        stand.keyframe_insert("rotation_euler", frame=fr)


def key_cards(P, f0, f1):
    """132: the year mark shows at f0; the four cards slide in from the right end to its left side by f1."""
    key_show(P["mark"], f0)
    for i, c in enumerate(P["cards"]):
        r = c.root
        a = f0 + i * 3
        b = f1 - (len(P["cards"]) - 1 - i) * 3
        x = r.location.x
        key_show(r, a)
        for fr, v in ((a, x + 0.40), (int(a + (b - a) * 0.75), x + 0.035), (b, x)):
            r.location.x = v
            r.keyframe_insert("location", frame=fr)


# ----------------------------------------------------------------------------- 131: cheap fixes


def l_cheap(P, D, items=FIXES, price="$"):
    n = len(items)
    cw, gap = 0.160, 0.012
    P["items"] = []
    for i, body in enumerate(items):
        x = (i - (n - 1) / 2) * (cw + gap)
        c = sheet(f"md_cheap{i}", cw, 0.165, "card", T_CARD)
        r, z = c.root, T_CARD
        _disc(r, 0.0, 0.056, 0.0155, z, mat("ink"))
        T(r, str(i + 1), 0.021, 0.0, 0.0485, z + 0.0003, mat("ink_white"))
        lines = body.split(" ")
        # short lines: two words share one when they fit
        joined = []
        for wd in lines:
            if joined and measure(joined[-1] + " " + wd, 0.0215) <= cw - 0.018:
                joined[-1] += " " + wd
            else:
                joined.append(wd)
        top = -0.016 + (len(joined) - 1) * 0.014
        for k, ln in enumerate(joined):
            T(r, ln, 0.0215, 0.0, top - k * 0.028 - 0.007, z, max_w=cw - 0.016)
        _lay(c, D, x, -0.075, (-1.5, 1.0, -0.8, 1.6, -1.2)[i % 5])
        tg = pp.price_tag(price, name=f"md_price{i}")
        bpy.data.objects.remove(tg.pop("string"))
        turn = (-96, -85, -93, -84, -90)[i % 5]
        for o in tg.root.children_recursive:
            if o.type == "FONT":
                o.data.size = 0.027
                o.rotation_euler = (0, 0, math.radians(-turn))          # the "$" stays upright on the hanging tag
                o.location.x, o.location.y = 0.0070, 0.0
                o.data.align_y = "CENTER"
        tg.at(x - 0.006 + (i % 2) * 0.012, -0.212, D["top"] + 0.0008, turn=turn)
        tg.root.scale = (1.25, 1.25, 1.25)
        t = math.radians(turn)
        hole = (tg.root.location.x - 0.035 * math.cos(t), -0.212 - 0.035 * math.sin(t))   # the top of the tag
        _tube(f"md_cheap_string{i}", [(x, -0.143, D["top"] + 0.0022), (x - 0.012, -0.160, D["top"] + 0.0012),
                                      (hole[0] + 0.004, hole[1] + 0.006, D["top"] + 0.0028)], 0.0008, mat("twine"), None)
        _disc(r, 0.0, -0.068, 0.0042, z, mat("matte_black"))
        P["items"].append((c, tg))


def key_cheap(P, i, f):
    """Optional: card i (with its tag) drops in on frame f (they are all there by default)."""
    c, tg = P["items"][i]
    pp.key_drop(c.root, f - 8, height=0.08, dur=8)
    pp.key_drop(tg.root, f - 6, height=0.08, dur=8)


# ----------------------------------------------------------------------------- 133, 141, 143, 145: diagnosis

SYMPTOMS = ("THE REQUIREMENT WROTE THE DESIGN", "THE FIX GREW, THE PAPERWORK DIDN\u2019T", "THE HUMAN AS BACKUP \u00b7 3-SECOND TIMER",
            "YOU CAN\u2019T TROUBLESHOOT WHAT YOU DON\u2019T KNOW EXISTS", "THE CHECKER TRUSTED THE CHECKED")


def l_diag(P, D, heading="DIAGNOSIS", title="THE SINGLE-SENSOR SYNDROME", symptoms=SYMPTOMS):
    w, h = 0.470, 0.214
    p, r, z = _clip_board("md_diag", w, h, D, 0.0, -0.115, -0.8)
    x0, x1 = -w / 2 + 0.020, w / 2 - 0.016
    T(r, heading, 0.0175, x0, h / 2 - 0.022, z, align="LEFT", spacing=1.2)
    rule(r, x0, x1, h / 2 - 0.060, z, 0.0018)
    t = T(r, title, 0.0245, x0 + 0.004, h / 2 - 0.052, z, mat("ink_blue"), align="LEFT", font="italic", max_w=x1 - x0 - 0.008)
    a, b, _, _ = dp.text_box(t)
    left, right = t.location.x + a - 0.003, t.location.x + b + 0.006
    veil = Ink().rect(-(right - left), -0.006, 0.0, 0.022).build("md_veil", mat("paper"), r, z + Z_INK + 0.0004)
    veil.location.x, veil.location.y = right, h / 2 - 0.052
    veil.visible_shadow = False
    P["title"], P["veil"] = _hide(P, t), _hide(P, veil)
    P["nums"], P["symptoms"] = [], []
    for i, body in enumerate(symptoms):
        y = h / 2 - 0.079 - i * 0.0295
        n = T(r, f"{i + 1}.", 0.0175, x0, y - 0.006, z, align="LEFT")
        P["nums"].append(n)
        rule(r, x0 + 0.026, x1, y - 0.0140, z, 0.0008, mat("ink_light"))
        g = emp(f"md_sym{i}", r)
        T(g, body, 0.0192, x0 + 0.024, y - 0.0068, z, mat("ink_blue"), align="LEFT", font="italic", max_w=x1 - x0 - 0.022)
        P["symptoms"].append(_hide(P, g))
    P["clipboard"] = p


def key_title(P, f0, f1=None):
    """The title is written in from the left between f0 and f1."""
    f1 = f1 or f0 + 24
    key_show(P["title"], f0)
    v = P["veil"]
    key_show(v, f0)
    for fr, s in ((f0, 1.0), (f1, 0.001)):
        v.scale.x = s
        v.keyframe_insert("scale", frame=fr)
    pp.key_hide(v, f1 + 1)


def key_numbers(P, f0, step=4):
    """Optional: the five line numbers appear one after another from f0 (they are there by default)."""
    key_show(P["nums"], f0, step)


def key_symptom(P, i, f):
    key_show(P["symptoms"][i], f)


# ----------------------------------------------------------------------------- 134-136: the sales line


def l_one(P, D, line="NO SIMULATOR TRAINING", stamp="ENGINEERING SPEC", cards=("MCAS HIDDEN", "ALERT SKIPPED"), kicker="NEW \u00b7 MORE EFFICIENT"):
    # the blueprint, with the spot for the brass plaque
    blue = dp.mat_paper("md_blueprint", (0.022, 0.070, 0.190), rough=0.85)
    bp = Prop(root=emp("md_bp"))
    r = bp.root
    w, h = 0.44, 0.30
    slab("md_bp_sheet", w, h, T_SHEET, blue, r)
    z = T_SHEET
    pale = col_mat("md_bpline", (0.34, 0.46, 0.62), rough=0.85)
    ink = Ink()
    for i in range(23):
        x = -w / 2 + 0.011 + i * 0.019
        ink.rect(x, -h / 2 + 0.008, x + 0.0004, h / 2 - 0.008)
    for j in range(15):
        y = -h / 2 + 0.017 + j * 0.019
        ink.rect(-w / 2 + 0.008, y, w / 2 - 0.008, y + 0.0004)
    ink.build("grid", col_mat("md_bpgrid", (0.07, 0.15, 0.32), rough=0.9), r, z + Z_PRINT * 0.5)
    d = Ink().frame(-w / 2 + 0.008, -h / 2 + 0.008, w / 2 - 0.008, h / 2 - 0.008, 0.0016)
    # a side view of an engine nacelle (rounded intake lip, cowl, core nozzle, plug) on its pylon under a wing section
    def curve(pts):
        d.poly(pts, 0.0013)
    top = [(-0.168, 0.078), (-0.162, 0.087), (-0.145, 0.091), (-0.115, 0.092), (-0.085, 0.089), (-0.055, 0.080)]
    bot = [(-0.168, 0.044), (-0.160, 0.033), (-0.142, 0.027), (-0.112, 0.026), (-0.080, 0.031), (-0.055, 0.042)]
    curve(top), curve(bot)
    curve([(-0.168, 0.078), (-0.172, 0.061), (-0.168, 0.044)])                       # the lip
    curve([(-0.160, 0.082), (-0.156, 0.061), (-0.160, 0.040)])                       # the fan face
    curve([(-0.055, 0.080), (-0.055, 0.042)])
    curve([(-0.055, 0.073), (-0.028, 0.067), (-0.028, 0.053), (-0.055, 0.048)])      # core nozzle
    curve([(-0.028, 0.065), (-0.008, 0.060), (-0.028, 0.055)])                       # plug
    curve([(-0.118, 0.092), (-0.070, 0.106), (-0.030, 0.106), (-0.060, 0.082)])      # pylon
    wing = [(-0.075, 0.108), (-0.062, 0.117), (-0.035, 0.122), (0.015, 0.121), (0.070, 0.115), (0.135, 0.105), (0.070, 0.105), (0.015, 0.103),
            (-0.040, 0.103), (-0.066, 0.104), (-0.075, 0.108)]
    curve(wing)
    for k in range(12):                                                              # the engine's center line
        d.seg((-0.185 + k * 0.016, 0.061), (-0.175 + k * 0.016, 0.061), 0.0006)
    d.seg((-0.17, 0.012), (-0.015, 0.012), 0.0008).seg((-0.17, 0.002), (-0.17, 0.022), 0.0008).seg((-0.015, 0.002), (-0.015, 0.022), 0.0008)
    d.frame(0.075, -h / 2 + 0.018, w / 2 - 0.018, -h / 2 + 0.060, 0.0012)
    d.build("draw", pale, r, z + Z_PRINT)
    _lay(bp, D, -0.02, -0.11, 1.5)
    spot = emp("plaque_spot", None, (-0.02, -0.145, D["top"] + 0.0012))
    P["blueprint"], P["plaque_spot"] = bp, spot

    # the brochure strip (a glossy sales page), to the right
    br = Prop(root=emp("md_broch"))
    rb = br.root
    bw, bh = 0.40, 0.105
    gloss = e2f.mat_plain("md_gloss", (0.70, 0.70, 0.69), rough=0.22, **{"Coat Weight": 0.25, "Specular IOR Level": 0.2})
    slab("md_broch_sheet", bw, bh, 0.0005, gloss, rb)
    zb = 0.0005
    sky = col_mat("md_sky", (0.05, 0.22, 0.50), rough=0.4)
    Ink().rect(-bw / 2 + 0.006, 0.012, bw / 2 - 0.006, bh / 2 - 0.006).build("skyband", sky, rb, zb + Z_PRINT)
    T(rb, kicker, 0.0115, -bw / 2 + 0.018, 0.024, zb + 0.0002, mat("ink_white"), align="LEFT", spacing=1.1)
    T(rb, line, 0.027, 0.0, -0.032, zb, mat("navy"), max_w=bw - 0.03)
    br.at(0.52, -0.085, D["top"] + 0.0008, turn=-1.5)
    P["brochure"] = br

    # the spec stamp: a rectangle of dark blue ink that lands over the line
    s = emp("md_spec", rb, (0.085, -0.014, 0.0011))
    blue_ink = dp.mat_stamp("md_specink", (0.015, 0.045, 0.22))
    t = dp.ink_text("md_spec_t", stamp, 0.0175, s, 0, -0.0063, 0.0001, blue_ink, spacing=1.06)
    tx0, tx1, _, _ = dp.text_box(t)
    hw = (tx1 - tx0) / 2 + 0.009
    Ink().frame(-hw, -0.019, hw, 0.019, 0.0026).frame(-hw + 0.0048, -0.0142, hw - 0.0048, 0.0142, 0.0009).build("md_spec_f", blue_ink, s, 0.0001)
    # the stamped box covers the paper behind it so its words stay readable
    Ink().rect(-hw, -0.019, hw, 0.019).build("md_spec_bg", mat("card"), s, 0.0)
    s.rotation_euler = (0, 0, math.radians(7))
    s.location.y = 0.013
    P["spec"] = _hide(P, s)

    # the two cards under it and the printed arrows
    P["two"], P["arrows"] = [], []
    for i, body in enumerate(cards):
        x = 0.52 + (-0.125 if i == 0 else 0.125)
        c = sheet(f"md_two{i}", 0.20, 0.062, "card", T_CARD)
        box_frame(c.root, 0, 0, 0.188, 0.050, T_CARD, 0.0012)
        T(c.root, body, 0.022, 0.0, -0.0079, T_CARD, max_w=0.180)
        _lay(c, D, x, -0.235, (1.5, -1.5)[i])
        _hide(P, c.root)
        P["two"].append(c)
        sx = 0.52 + (-0.045 if i == 0 else 0.045)
        z0 = D["top"] + 0.0012
        g = emp(f"md_arr{i}")
        a, b = (sx, -0.145), (x, -0.197)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        Ink().seg(a, (b[0] - 0.012 * math.cos(ang), b[1] - 0.012 * math.sin(ang)), 0.0042).build("shaft", mat("ink"), g, z0)
        pts = [b] + [(b[0] - 0.022 * math.cos(ang + k), b[1] - 0.022 * math.sin(ang + k)) for k in (-0.45, 0.45)]
        o = Ink()
        o.polys.append(pts)
        o.build("head", mat("ink"), g, z0)
        P["arrows"].append(_hide(P, g))


def key_brochure(P, f):
    """The brochure strip slides in from the right and stops on frame f (it is there by default)."""
    r = P["brochure"].root
    x = r.location.x
    for fr, v in ((f - 12, x + 0.45), (f - 4, x + 0.03), (f, x)):
        r.location.x = v
        r.keyframe_insert("location", frame=fr)


def key_spec(P, f):
    pp.key_stamp(P["spec"], f)


def key_arrows(P, f0, f1):
    mid = (f0 + f1) // 2
    for i, (g, c) in enumerate(zip(P["arrows"], P["two"])):
        a = f0 if i == 0 else mid
        key_show(g, a)
        key_show(c.root, a + 5)


# ----------------------------------------------------------------------------- 143, 144: flowchart and wrench


def _wrench(name):
    """A combination wrench lying flat along X: an open jaw at +X, a ring at -X."""
    p = Prop(root=emp(name))
    r = p.root
    m = e2f.mat_metal("md_chrome", (0.50, 0.51, 0.53), rough=0.30, aniso=0.0)
    t = 0.006
    dp.plate(name + "_bar", [(-0.075, -0.0085), (0.0, -0.007), (0.076, -0.009), (0.076, 0.009), (0.0, 0.007), (-0.075, 0.0085)], t, m, r, bevel=0.0018)
    # open jaw: a thick C, opened 60 degrees, tilted off the shaft
    cx, ro, ri = 0.092, 0.026, 0.0125
    outer = [(cx + ro * math.cos(math.radians(a)), ro * math.sin(math.radians(a))) for a in range(45, 346, 15)]
    inner = [(cx + ri * math.cos(math.radians(a)), ri * math.sin(math.radians(a))) for a in range(345, 44, -15)]
    dp.plate(name + "_jaw", outer + inner, t + 0.0008, m, r, bevel=0.0018)
    cx, ro, ri = -0.090, 0.021, 0.011
    prof = [(0.0, ri), (0.0, ro - 0.002), (0.002, ro), (t - 0.002, ro), (t, ro - 0.002), (t, ri + 0.002), (t - 0.002, ri), (0.0, ri)]
    dp.vlathe(name + "_ring", prof, 48, [m], parent=r, loc=(cx, 0, 0))
    return p


def l_flow(P, D, heading="TROUBLESHOOTING", boxes=("IAS DISAGREE?", "ALT DISAGREE?"), missing="?"):
    p = Prop(root=emp("md_flow"))
    r = p.root
    w, h = 0.36, 0.25
    slab("md_flow_sheet", w, h, T_SHEET, mat("paper"), r)
    z = T_SHEET
    T(r, heading, 0.019, -w / 2 + 0.018, h / 2 - 0.033, z, align="LEFT", spacing=1.1)
    rule(r, -w / 2 + 0.018, w / 2 - 0.018, h / 2 - 0.044, z, 0.0018)
    for body, y in zip(boxes, (0.046, -0.060)):
        box_frame(r, -0.085, y, 0.150, 0.044, z, 0.0018)
        T(r, body, 0.0170, -0.085, y - 0.0061, z, max_w=0.140)
    ink = Ink().seg((-0.085, 0.024), (-0.085, -0.028), 0.0022).seg((-0.010, 0.046), (0.088, 0.046), 0.0022).seg((0.088, 0.046), (0.088, 0.019), 0.0022)
    ink.polys.append([(-0.093, -0.025), (-0.077, -0.025), (-0.085, -0.038)])
    ink.polys.append([(0.080, 0.022), (0.096, 0.022), (0.088, 0.009)])
    ink.build("links", mat("ink"), r, z + Z_PRINT)
    box_frame(r, 0.088, -0.021, 0.140, 0.056, z, 0.0022, dashed=True)
    P["q"] = T(r, missing, 0.032, 0.088, -0.0325, z, mat("ink_gray"))
    _lay(p, D, -0.045, -0.11, -1.5)
    P["page"] = p
    wr = _wrench("md_wrench")
    wr.at(0.175, -0.155, D["top"] + 0.0005, turn=68)
    P["wrench"] = wr
    P["cap_spot"] = emp("cap_spot", None, (0.225, -0.040, D["top"]))
    # the mechanics' logbook page, at the left
    lg = sheet("md_log", 0.135, 0.200, "ivory")
    r2, z2 = lg.root, T_SHEET
    T(r2, "LOGBOOK", 0.017, 0.0, 0.070, z2, spacing=1.12)
    rule(r2, -0.058, 0.058, 0.060, z2, 0.0015)
    rnd = random.Random(8)
    pen_ink = Ink()
    for k in range(9):
        y = 0.040 - k * 0.0155
        rule(r2, -0.058, 0.058, y - 0.004, z2, 0.0005, mat("ink_light"))
        if k < 5:
            pen_ink.words(-0.054, 0.052, y - 0.0015, 0.0036, rnd, short=k % 2 == 1)
    pen_ink.build("md_log_ink", mat("ink_blue"), r2, z2 + Z_PRINT)
    _lay(lg, D, -0.305, -0.105, 5)
    P["logbook"] = lg


def key_flow(P, f):
    """Optional: the wrench slides in beside the missing box, there on frame f (it is there by default)."""
    pp.key_drop(P["wrench"].root, f - 8, height=0.07, dur=8)


# ----------------------------------------------------------------------------- 145, 146: signed twice, two nameplates


def _scrawl(parent, x, y, z, m):
    """The same made-up flourish every time: no letters, no name."""
    pts = []
    for i in range(110):
        u = i / 109.0
        a = u * 2 * math.pi * 6.4
        amp = 0.0105 if u < 0.10 or 0.47 < u < 0.55 else 0.0042 + 0.0022 * math.sin(u * 19)
        pts.append((x + 0.105 * u + 0.0048 * math.sin(a), y + 0.006 - amp * math.cos(a) + 0.006 * u))
    pts += [(x + 0.118, y + 0.001), (x + 0.060, y - 0.005), (x + 0.012, y - 0.004)]
    return pp.line(parent, pts, 0.00065, m, z, "scrawl")


def _plate(name):
    """A blank desk nameplate: a walnut wedge with an empty brass face toward -Y."""
    p = Prop(root=emp(name))
    r = p.root
    slab(name + "_base", 0.175, 0.055, 0.012, mat("wood_mid"), r, bevel=0.002)
    face = emp(name + "_face", r, (0, -0.004, 0.036), (math.radians(68), 0, 0))
    dp.plate(name + "_wood", dp.rounded(0.165, 0.056, 0.004), 0.008, mat("wood_mid"), face, z=-0.008)
    brass = e2f.mat_metal("md_brass", (0.66, 0.47, 0.18), rough=0.34, aniso=0.0)
    dp.plate(name + "_brass", dp.rounded(0.146, 0.038, 0.002), 0.0012, brass, face)
    for sx in (-0.067, 0.067):
        _disc(face, sx, 0, 0.0024, 0.0012, mat("dark_metal"))
    return p


def l_signed(P, D, heading="CHECKLIST", labels=("DESIGNED BY", "CHECKED BY"), question="WHAT IF ONE VANE LIES?"):
    p = Prop(root=emp("md_signed"))
    r = p.root
    w, h = 0.30, 0.23
    slab("md_signed_sheet", w, h, T_SHEET, mat("paper"), r)
    z = T_SHEET
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.018
    T(r, heading, 0.019, x0, h / 2 - 0.032, z, align="LEFT", spacing=1.1)
    rule(r, x0, x1, h / 2 - 0.043, z, 0.0018)
    for i in range(3):
        y = h / 2 - 0.063 - i * 0.017
        box_frame(r, x0 + 0.005, y, 0.009, 0.009, z, 0.0009)
        pp.tick(r, x0 + 0.006, y + 0.001, z, 0.012, mat("ink_blue"))
        bars_text(r, x0 + 0.018, x1 - 0.02 * i, y + 0.002, y - 0.002, z, seed=30 + i)
    P["signs"] = []
    for i, lab in enumerate(labels):
        y = -0.032 - i * 0.052
        T(r, lab, 0.0145, x0, y, z, align="LEFT", max_w=0.115)
        rule(r, x0 + 0.124, x1, y - 0.003, z, 0.0011)
        s = _scrawl(r, x0 + 0.134, y + 0.004, z, mat("ink_blue"))
        P["signs"].append(_hide(P, s))
    _lay(p, D, 0.0, -0.11, -1.2)
    P["page"] = p
    _lay(dp.pen("md_pen_s"), D, 0.180, -0.150, 66)
    a, b = _plate("md_np_a"), _plate("md_np_b")
    a.at(0.52 - 0.165, -0.085, D["top"], turn=0)
    b.at(0.52 + 0.165, -0.085, D["top"], turn=0)
    P["nameplates"] = [a, b]
    q = sheet("md_qcard", 0.265, 0.105, "card", T_CARD)
    box_frame(q.root, 0, 0, 0.252, 0.092, T_CARD, 0.0012)
    _para(q.root, question, 0.024, 0.235, 0.0, 0.0, T_CARD, align="CENTER")
    _lay(q, D, 0.52, -0.19, 1.0)
    _hide(P, q.root)
    P["question"] = q


def key_sign(P, i, f0, f1):
    """Signature i (0 designed, 1 checked) is written between f0 and f1."""
    pp.key_draw(P["signs"][i], f0, f1)


def key_question(P, f):
    """The question card drops between the nameplates, landing on frame f."""
    pp.key_drop(P["question"].root, f - 8, height=0.09, dur=8)


# ----------------------------------------------------------------------------- views and build


def _v(name, x, y, width, elev=62.0, dz=0.0, fstop=5.6, az=90.0, lens=60, up=0.035):
    """A view `width` meters wide of the desk point (x, y); `up` lifts the subject (fraction of the frame height)."""
    e = math.radians(elev)
    ty = y - up * width * 0.5625 / math.sin(e)
    d = width * lens / 36.0
    return (name, (x, ty, desk.DESK_Z + dz), az, d * math.cos(e), d * math.sin(e), lens, fstop)


VIEWS = {
    "PROC": [_v("card", 0.0, -0.11, 0.58, 62)],
    "BULLETIN": [_v("sheet", 0.0, -0.115, 0.62, 68), _v("close", 0.0, -0.125, 0.46, 72)],
    "REPORTS": [_v("two", 0.0, -0.085, 0.72, 58, dz=0.01, up=-0.005)],
    "FINDINGS": [_v("form", 0.0, -0.11, 0.54, 66)],
    "COURT": [_v("stack", 0.0, -0.11, 0.60, 63), _v("tag", -0.19, -0.125, 0.46, 62, up=0.0), _v("quote", 0.52, -0.11, 0.46, 60)],
    "LINE": [_v("deal", -0.20, -0.12, 0.66, 36, dz=0.07), _v("dismissed", 0.12, -0.12, 0.54, 34, dz=0.07),
             _v("denied", 0.36, -0.12, 0.54, 34, dz=0.07), _v("all", 0.04, -0.12, 1.16, 36, dz=0.06, up=-0.07),
             _v("cards", -0.075, -0.105, 0.59, 56, dz=0.01)],
    "CHEAP": [_v("row", 0.0, -0.120, 0.74, 62)],
    "DIAG": [_v("form", 0.0, -0.112, 0.55, 70, up=0.032)],
    "ONE": [_v("plaque", -0.02, -0.11, 0.60, 62), _v("sales", 0.52, -0.105, 0.56, 62, up=0.06), _v("arrows", 0.52, -0.160, 0.64, 64, up=0.02)],
    "FLOW": [_v("chart", -0.025, -0.11, 0.72, 66)],
    "SIGNED": [_v("checklist", 0.0, -0.11, 0.52, 66), _v("plates", 0.52, -0.125, 0.66, 44, dz=0.02)],
}

LAYOUTS = {"PROC": l_proc, "BULLETIN": l_bulletin, "REPORTS": l_reports, "FINDINGS": l_findings, "COURT": l_court,
           "LINE": l_line, "CHEAP": l_cheap, "DIAG": l_diag, "ONE": l_one, "FLOW": l_flow, "SIGNED": l_signed}


def build_docs(state, scene=None, D=None, **text):
    scene = scene or bpy.context.scene
    if D is None:
        desk.daylight_world(scene)
        D = desk.build_desk(None, dressing="back", calendar=False, planner=False, mug_at=MUG, **LIGHT)
    else:
        dp.use_collection(D["col"])
    P = {"D": D, "views": VIEWS[state], "state": state, "hidden": []}
    LAYOUTS[state](P, D, **text)
    return P


def reveal(P):
    """Show everything that starts hidden (the finished look)."""
    for o in P["hidden"]:
        if o.name != "md_veil":
            set_shown(o, True)
    if P["state"] == "REPORTS":
        _tip(P, 6.0)


def camera(state, view=0, cam=None):
    v = VIEWS[state]
    if isinstance(view, str):
        view = [x[0] for x in v].index(view)
    vn, target, az, dist, height, lens, fstop = v[view]
    return desk.camera(cam or f"cam_{state}_{vn}", target, az, dist, height, lens, fstop)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "maxdocs.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "FINDINGS"
    n = len(VIEWS[STATE])
    scene = e2f.reset(frames=n)
    e2f.cycles(scene, samples=48, threshold=0.03)
    P = build_docs(STATE, scene)
    if "--raw" not in argv:
        reveal(P)
    if STATE == "LINE":
        # the flags are seen in the first views, the year mark and cards only in the last
        for f in range(n):
            last = f == n - 1
            for o, on in [(root, not last) for root, _ in P["flags"]] + [(P["mark"], last)] + [(c.root, last) for c in P["cards"]]:
                for c in [o] + list(o.children_recursive):
                    pp._hide_key(c, f, not on)
    for i in range(n):
        e2f.cut_to(scene, camera(STATE, i, f"cam_{i:02d}_{STATE}"), i)
        print("VIEW", i, STATE, VIEWS[STATE][i][0])
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, "views", n)
