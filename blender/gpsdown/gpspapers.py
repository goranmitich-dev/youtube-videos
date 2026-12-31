"""GPS Down (photoreal remake), DESK set: the video's papers, cards and paper-like props on New Glenn's desk. Meters.

    import desk, gpspapers as gp
    parts = gp.build_gpspapers(None, STATE)        # builds desk + world (D=None), lays STATE; returns a dict
    parts = gp.build_gpspapers(None, STATE, D=D)   # or lays STATE on a desk already built
    rig = gp.camera(STATE, "close")                # or view=0; gp.VIEWS[STATE] = [(name, target, az, dist, height, lens, fstop)]

State -> views (keys of the returned dict besides "D", "views"):
  SCENARIO(scenario)     "card": the SCENARIO card, six gold REAL tags (years hidden)        shot 6
  REALCARD(card)         "card": gold-edged REAL date card; date= "JANUARY 2016"             31 41 59 66 111
  PREMORTEM(form,close)  "form" (+ "pen"): EVENT / CAUSE / LENGTH, unwritten                 8
  PAGE(page,close)       "page": report page, one sentence, highlighter hidden               39 110 145 157
  COVER(cover)           "cover": one plain report cover                                     106 127
  COVERS(two)            "covers": [two covers]                                              118
  QUOTE(quote)           "card": quote card                                                  119
  STATEMENT(statement)   "page": blank statement, empty signature line                       46
  SLIDE(slide)           "slide": printed briefing slide, one line                           47
  RULE(rule)             "page", "bell": rule page and brass bell                            128
  LETTER(letter)         "page": letter headed REQUIREMENT                                   129
  LAW(law,words)         "page": law page, six words, deadline bar 2018..2026                169 170 171
  BINDER(binder,counter) "binder" (CANCELED hidden), "counter" (mechanical, $X.XX BILLION)   160
  FIXES(fixes)           "card": THE FIXES, five boxes, ticks hidden                         155 175
  CHARTS(stacks)         "tall", "short" stacks of chart cards, "tags" [4,985 / 1,290]       83

Text arguments: pass them as keyword arguments to build_gpspapers (they go to the state's maker), e.g.
  build_gpspapers(None, "REALCARD", date="APRIL 2014"); ("PAGE", sentence="...", heading="...", source="...");
  ("COVER", lines=("REPORT", "2019", "...")); ("QUOTE", text="...", source="2020"); ("SLIDE", line=..., header=...)

ANIMATION (scene frames; everything starts unrevealed)
  key_years(card, frames)            six frames: each REAL tag hops and its year appears
  key_slide(p, f0, f1, dx=-0.3)      a prop slides in to where it is (REAL card)
  key_write(form, i, f0, f1)         field i (0 EVENT, 1 CAUSE, 2 LENGTH) is written left to right
  set_written(form, i, frac)         same, static
  key_highlight(page, f0, f1)        highlighter wipes over the sentence (PAGE, QUOTE card too)
  key_cross(page, f0, f1)            RULE: the printed value is struck out, then the looser one is penciled in
  key_words(page, frames)            LAW: six frames, one word highlighted on each
  key_deadline(page, f0, f1, y0, y1) LAW: the bar grows from year y0 to y1 (red past 2020); set_deadline(page, year)
  key_canceled(binder, f)            the CANCELED stamp lands
  key_count(counter, f0, f1, v0, v1) the drums roll from v0 to v1 (billions) and stop; set_count(counter, v)
  key_fixes(card, frames, dur=8)     ticks draw on, one per frame listed
  set_shown(objs, on)                 from forecast
Stills: blender -b --factory-startup -P blender/gpsdown/gpspapers.py -- out.blend --state ALL|NAME[,NAME]
(frame = view index in printed order; the stills show the finished, revealed look; add --raw for the start look).
"""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("lib", "newglenn", "titan", "solarstorm"):
    _q = os.path.abspath(os.path.join(HERE, "..", _p))
    if _q not in [os.path.abspath(q) for q in sys.path]:
        sys.path.append(_q)
import e2f  # noqa: E402
import desk  # noqa: E402
import desk_props as dp  # noqa: E402
import forecast as fc  # noqa: E402
from desk_props import Ink, P, emp, mat, slab, T_CARD, T_SHEET, Z_PRINT, Z_INK, Z_PEN  # noqa: E402
from forecast import T, rule, box_frame, bars_text, wrap, measure, sheet, col_mat, set_shown, hidden, key_show  # noqa: E402

for _n, _f in (("hand", "C:/Windows/Fonts/segoeprb.ttf"),):
    dp.FONTS[_n] = _f if os.path.exists(_f) else dp.FONTS["italic"]


def gold():
    return col_mat("gp_gold", (0.78, 0.52, 0.12), rough=0.34, metallic=0.8, **{"Specular IOR Level": 0.5})


def _cover(parent, x_left, x_right, y, h, z, material):
    """A patch of paper over some writing; it shrinks toward the right as the writing appears."""
    w = x_right - x_left
    o = Ink().rect(-w, -h / 2, 0.0, h / 2).build("veil", material, parent, z)
    o.location.x, o.location.y = x_right, y
    o.visible_shadow = False
    return o


def _set_veil(o, frac):
    o.scale.x = max(0.001, 1.0 - frac)
    set_shown(o, frac < 0.999)


def _key_veil(o, f0, f1):
    for fr, v in ((f0, 1.0), (f1, 0.001)):
        o.scale.x = v
        o.keyframe_insert("scale", frame=fr)
    fc._hide_key(o, f0 - 1, False)
    fc._hide_key(o, f1, True)


# ----------------------------------------------------------------------------- 6: scenario card


YEARS = ("2014", "2016", "2018", "2019", "2022", "2024")


def scenario_card(years=YEARS):
    p = fc.scenario_card(name="gp_scen")
    for t, y in zip(p["years"], years):
        t.data.body = y
    for tg in p["tags"]:
        tg["text"].data.size = 0.0165
        tg["text"].location.y = 0.0085
    return p


def key_years(p, frames):
    for tg, yt, f in zip(p["tags"], p["years"], frames):
        r = tg.root
        z = r.location.z
        for fr, v in ((f - 4, z), (f, z + 0.014), (f + 5, z)):
            r.location.z = v
            r.keyframe_insert("location", frame=fr)
        key_show(yt, f)


# ----------------------------------------------------------------------------- REAL date card


def real_card(date="JANUARY 2016", name="gp_real"):
    w, h = 0.26, 0.15
    p = sheet(name, w, h, "ivory", T_CARD)
    r, z = p.root, T_CARD
    g = gold()
    # the gold edge: a slightly larger foil card underneath, and a fine inner rule
    edge = slab(name + "_edge", w + 0.014, h + 0.014, T_CARD * 0.8, g, r, 0, 0, -T_CARD * 0.9)
    p["edge"] = edge
    r.location.z = 0.0005
    box_frame(r, 0, 0, w - 0.016, h - 0.016, z, 0.0016, g)
    Ink().rect(-0.075, 0.012, 0.075, 0.056).build(name + "_band", g, r, z + Z_PRINT)
    p["real"] = T(r, "REAL", 0.036, 0.0, 0.021, z + 0.0002, spacing=1.14)
    p["date"] = T(r, date, 0.030, 0.0, -0.040, z, max_w=w - 0.04)
    p["size"] = (w + 0.014, h + 0.014)
    return p


def key_slide(p, f0, f1, dx=-0.30):
    r = p.root
    x = r.location.x
    for fr, v in ((f0, x + dx), ((f0 + f1) // 2, x + dx * 0.18), (f1, x)):
        r.location.x = v
        r.keyframe_insert("location", frame=fr)


# ----------------------------------------------------------------------------- 8: PRE-MORTEM form


def premortem(values=("GPS OUTAGE", "BAD UPLOAD", "ONE WEEK"), labels=("EVENT", "CAUSE", "LENGTH"), title="PRE-MORTEM", name="gp_pm"):
    w, h = 0.27, 0.21
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    p["title"] = T(r, title, 0.022, x0, h / 2 - 0.036, z, align="LEFT", spacing=1.08)
    rule(r, x0, x1, h / 2 - 0.047, z, 0.0022)
    p["values"], p["veils"] = [], []
    bx0 = x0 + 0.072
    for i, (lab, val) in enumerate(zip(labels, values)):
        y = h / 2 - 0.074 - 0.044 * i
        T(r, lab, 0.013, x0, y - 0.0047, z, align="LEFT", max_w=0.066)
        box_frame(r, (bx0 + x1) / 2, y, x1 - bx0, 0.032, z, 0.0009, mat("ink_gray"))
        t = T(r, val, 0.0155, bx0 + 0.009, y - 0.0058, z, mat("ink_blue"), align="LEFT", font="hand", max_w=x1 - bx0 - 0.014)
        p["values"].append(t)
        p["veils"].append(_cover(r, bx0 + 0.003, x1 - 0.003, y, 0.028, z + Z_INK + 0.00025, mat("ivory")))
    bars_text(r, x0, x1, -h / 2 + 0.026, -h / 2 + 0.010, z, seed=8, pitch=0.008, h=0.0028)
    return p


def set_written(p, i, frac):
    _set_veil(p["veils"][i], frac)


def key_write(p, i, f0, f1):
    _key_veil(p["veils"][i], f0, f1)


# ----------------------------------------------------------------------------- report page with a highlighted sentence


def report_page(sentence="UNAWARE OF THE PROBLEM UNTIL EXTERNAL USER REPORTS ARRIVED", heading="TECHNICAL REVIEW",
                source="2016", name="gp_page"):
    w, h = 0.216, 0.279
    p = sheet(name, w, h, "paper")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.020, w / 2 - 0.020
    T(r, heading, 0.012, x0, h / 2 - 0.028, z, align="LEFT", max_w=x1 - x0 - 0.04)
    T(r, source, 0.011, x1, h / 2 - 0.028, z, mat("ink_gray"), align="RIGHT")
    rule(r, x0, x1, h / 2 - 0.037, z, 0.0012)
    s = 0.0118
    lines = wrap(sentence, s, x1 - x0 - 0.004)
    pitch = s * 1.62
    top = 0.020 + len(lines) * pitch / 2
    bars_text(r, x0, x1, h / 2 - 0.052, top + 0.012, z, seed=41)
    p["lines"], p["bands"] = [], []
    y = top
    for ln in lines:
        t = T(r, ln, s, x0 + 0.002, y - s * 1.1, z, align="LEFT", max_w=x1 - x0 - 0.004)
        p["lines"].append(t)
        p["bands"].append(fc.highlight(p, t, z))
        y -= pitch
    bars_text(r, x0, x1, y - 0.012, -h / 2 + 0.026, z, seed=42)
    p["sentence_y"] = top - len(lines) * pitch / 2
    return p


def key_highlight(p, f0, f1):
    fc.key_wipe(p["bands"], f0, f1)


# ----------------------------------------------------------------------------- covers, quote, statement, slide


def cover(lines=("REPORT", "2019"), color="navy", name="gp_cover"):
    return fc.report(list(lines), name=name, color=color, size=0.030)


def quote(text="\u201cTHE ELECTRIC GRID WILL CONTINUE TO OPERATE\u201d", source="2020", name="gp_quote"):
    p = fc.quote_card(text, source, w=0.30, h=0.17, size=0.021, name=name)
    if source:
        p["source"].data.size = 0.015
        p["source"].data.materials[0] = mat("ink")
    return p


def statement(heading="STATEMENT", name="gp_stmt"):
    w, h = 0.216, 0.279
    p = sheet(name, w, h, "paper")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.022, w / 2 - 0.022
    p["heading"] = T(r, heading, 0.019, 0.0, h / 2 - 0.040, z, spacing=1.12, max_w=x1 - x0)
    rule(r, x0, x1, h / 2 - 0.052, z, 0.0016)
    for i in range(8):
        rule(r, x0, x1, h / 2 - 0.080 - i * 0.019, z, 0.0004, mat("ink_light"))
    rule(r, x0 + 0.014, x1 - 0.030, -h / 2 + 0.048, z, 0.0009)
    T(r, "\u00d7", 0.020, x0 + 0.004, -h / 2 + 0.048, z, mat("ink"))
    return p


def slide(line="PROBABLY CAUSED BY A SOFTWARE UPDATE", header="BRIEFING \u00b7 JUNE 2014", name="gp_slide"):
    w, h = 0.30, 0.1688
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    Ink().rect(-w / 2 + 0.006, h / 2 - 0.040, w / 2 - 0.006, h / 2 - 0.006).build(name + "_bar", mat("navy"), r, z + Z_PRINT)
    T(r, header, 0.0125, -w / 2 + 0.018, h / 2 - 0.028, z + 0.0002, mat("ink_white"), align="LEFT")
    s = 0.019
    lines = wrap(line, s, w - 0.085)
    y = -0.012 + len(lines) * s * 1.45 / 2
    p["lines"], p["bands"] = [], []
    for ln in lines:
        t = T(r, ln, s, 0.0, y - s * 1.05, z, max_w=w - 0.04)
        p["lines"].append(t)
        p["bands"].append(fc.highlight(p, t, z))
        y -= s * 1.45
    rule(r, -0.03, 0.03, -h / 2 + 0.020, z, 0.0014, mat("amber"))
    return p


# ----------------------------------------------------------------------------- 128: rule page and bell


def rule_page(old="STRICT", new="LOOSER", name="gp_rule"):
    w, h = 0.216, 0.279
    p = sheet(name, w, h, "paper")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.022, w / 2 - 0.022
    T(r, "RULE", 0.022, x0, h / 2 - 0.042, z, align="LEFT", spacing=1.12)
    rule(r, x0, x1, h / 2 - 0.053, z, 0.0018)
    bars_text(r, x0, x1, h / 2 - 0.068, 0.040, z, seed=51)
    T(r, "TIMESTAMP LIMIT:", 0.0155, x0, 0.018, z, align="LEFT", max_w=x1 - x0)
    box_frame(r, 0.0, -0.022, x1 - x0, 0.050, z, 0.0012)
    p["old"] = T(r, old, 0.022, x0 + 0.012, -0.029, z, align="LEFT", max_w=0.074)
    a, b, _, _ = dp.text_box(p["old"])
    ox0, ox1 = x0 + 0.012 + a, x0 + 0.012 + b
    p["strike"] = [hidden(fc.line(r, [(ox0 - 0.006, -0.025), (ox1 + 0.007, -0.019)], 0.0011, mat("ink_red"), z, "strike"))]
    p["new"] = T(r, new, 0.023, ox1 + 0.016, -0.026, z, mat("ink_red"), align="LEFT", font="hand", turn=4.0, max_w=x1 - ox1 - 0.022)
    p["veil"] = _cover(r, ox1 + 0.012, x1 - 0.002, -0.020, 0.040, z + Z_INK + 0.0003, mat("paper"))
    bars_text(r, x0, x1, -0.062, -h / 2 + 0.026, z, seed=52)
    return p


def set_crossed(p, on=True):
    set_shown(p["strike"], on)
    _set_veil(p["veil"], 1.0 if on else 0.0)


def key_cross(p, f0, f1):
    mid = f0 + (f1 - f0) // 3
    fc.key_draw(p["strike"], f0, mid)
    _key_veil(p["veil"], mid + 2, f1)


def bell(name="gp_bell"):
    """A brass hand bell with a turned wooden handle, standing on its mouth."""
    p = P(root=emp(name))
    r = p.root
    brass = mat("brass")
    prof = [(0.0, 0.040), (0.0, 0.047), (0.004, 0.0475), (0.010, 0.043), (0.022, 0.035), (0.042, 0.030), (0.058, 0.0265),
            (0.068, 0.020), (0.073, 0.010), (0.076, 0.0)]
    dp.vlathe(name + "_body", prof, 72, [brass], parent=r)
    for zz, rr in ((0.011, 0.0432), (0.056, 0.0278)):
        dp.vlathe(name + "_bead", [(zz - 0.0015, rr - 0.001), (zz, rr + 0.0012), (zz + 0.0015, rr - 0.001)], 72, [brass], parent=r)
    dp.vlathe(name + "_collar", [(0.074, 0.0), (0.074, 0.012), (0.083, 0.010), (0.083, 0.0)], 40, [brass], parent=r)
    wood = mat("wood_mid")
    dp.vlathe(name + "_handle", [(0.082, 0.0), (0.082, 0.0075), (0.092, 0.0068), (0.108, 0.0105), (0.124, 0.0120), (0.134, 0.0095),
                                 (0.140, 0.0)], 40, [wood], parent=r)
    return p


# ----------------------------------------------------------------------------- 129: letter


def letter(heading="REQUIREMENT", name="gp_letter"):
    w, h = 0.216, 0.279
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.022, w / 2 - 0.022
    bars_text(r, x0, x0 + 0.060, h / 2 - 0.022, h / 2 - 0.052, z, seed=61)
    p["heading"] = T(r, heading, 0.023, 0.0, h / 2 - 0.083, z, spacing=1.08, max_w=x1 - x0)
    rule(r, x0, x1, h / 2 - 0.096, z, 0.0016)
    bars_text(r, x0, x1, h / 2 - 0.112, -h / 2 + 0.080, z, seed=62)
    pts = []
    for i in range(90):
        u = i / 89.0
        a = u * 2 * math.pi * 7.5
        amp = 0.010 if u < 0.09 or 0.46 < u < 0.54 else 0.0032 + 0.0016 * math.sin(u * 23)
        pts.append((x0 + 0.004 + 0.060 * u + 0.0026 * math.sin(a), -h / 2 + 0.050 - amp * math.cos(a) + 0.004 * u))
    pts += [(x0 + 0.074, -h / 2 + 0.050), (x0 + 0.030, -h / 2 + 0.043), (x0 + 0.008, -h / 2 + 0.044)]
    o = dp.tube("sign", [(a, b, 0.0) for a, b in pts], 0.0004, mat("ink_blue"), r)
    o.location = (0, 0, z + Z_PEN + 0.0004)
    rule(r, x0, x0 + 0.075, -h / 2 + 0.040, z, 0.0008)
    return p


# ----------------------------------------------------------------------------- 169-171: law page


LAW_WORDS = ("SUBJECT", "TO", "THE", "AVAILABILITY", "OF", "APPROPRIATIONS")
BAR_Y0, BAR_Y1 = 2018.0, 2026.0


def law_page(words=LAW_WORDS, name="gp_law"):
    w, h = 0.24, 0.27
    p = sheet(name, w, h, "paper")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.020, w / 2 - 0.020
    T(r, "LAW \u00b7 2018", 0.014, 0.0, h / 2 - 0.028, z, spacing=1.1)
    rule(r, x0, x1, h / 2 - 0.037, z, 0.0016)
    s = 0.0142
    gap = measure("A A", s) - 2 * measure("A", s)
    rows, row, used = [], [], 0.0
    for wd in words:
        ww = measure(wd, s)
        if row and used + gap + ww > x1 - x0:
            rows.append((row, used))
            row, used = [], 0.0
        used += (gap if row else 0.0) + ww
        row.append((wd, ww))
    rows.append((row, used))
    p["words"], p["bands"] = [], []
    y = h / 2 - 0.062
    for row, used in rows:
        x = -used / 2
        for wd, ww in row:
            t = T(r, wd, s, x, y, z, align="LEFT")
            p["words"].append(t)
            p["bands"].append(fc.highlight(p, t, z + 0.000016 * (len(p["bands"]) % 2)))
            x += ww + gap
        y -= s * 1.8
    bars_text(r, x0, x1, y - 0.001, -0.022, z, seed=71)
    # the deadline bar
    bx0, bx1, by = x0 + 0.004, x1 - 0.004, -0.066
    T(r, "DEADLINE: 2 YEARS", 0.0125, x0, -0.042, z, align="LEFT")
    box_frame(r, (bx0 + bx1) / 2, by, bx1 - bx0 + 0.004, 0.022, z, 0.0009)

    def X(year):
        return bx0 + (bx1 - bx0) * (year - BAR_Y0) / (BAR_Y1 - BAR_Y0)

    p["fill"] = fc.band(r, bx0, X(2020), by - 0.008, by + 0.008, z, mat("navy"), "fill")
    p["over"] = fc.band(r, X(2020), bx1, by - 0.008, by + 0.008, z, mat("ink_red"), "over")
    Ink().rect(X(2020) - 0.0009, by - 0.018, X(2020) + 0.0009, by + 0.018).build("due", mat("ink"), r, z + Z_PEN)
    for yr in (2018, 2020, 2022, 2024, 2026):
        al = "LEFT" if yr == 2018 else "RIGHT" if yr == 2026 else "CENTER"
        T(r, str(yr), 0.0115, X(yr), by - 0.031, z, align=al)
    bars_text(r, x0, x1, -0.108, -h / 2 + 0.016, z, seed=72)
    set_deadline(p, BAR_Y0)
    return p


def set_deadline(p, year):
    a = (min(year, 2020.0) - BAR_Y0) / (2020.0 - BAR_Y0)
    b = max(0.0, year - 2020.0) / (BAR_Y1 - 2020.0)
    for o, v in ((p["fill"], a), (p["over"], b)):
        o.scale.x = max(0.001, min(1.0, v))
        set_shown(o, v > 0.001)


def key_deadline(p, f0, f1, y0=2018.0, y1=2020.0):
    for f in range(f0, f1 + 1):
        year = y0 + (y1 - y0) * (f - f0) / max(1, f1 - f0)
        set_deadline(p, year)
        for o in (p["fill"], p["over"]):
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("hide_render", frame=f)
            o.keyframe_insert("hide_viewport", frame=f)


def key_words(p, frames):
    for b, f in zip(p["bands"], frames):
        fc.key_wipe(b, f, f + 6)


# ----------------------------------------------------------------------------- 160: binder and counter


def project_binder(lines=("REPLACEMENT", "GROUND SYSTEM"), stamp="CANCELED", name="gp_binder"):
    w, h = 0.25, 0.30
    p = P(root=emp(name))
    r = p.root
    cov = dp.mat_mottled(name + "_cover", (0.020, 0.050, 0.110), rough=0.5, scale=1600.0, contrast=0.12, bump=0.08)
    slab(name + "_back", w, h, 0.004, cov, r, bevel=0.0012)
    slab(name + "_pages", w - 0.024, h - 0.014, 0.030, mat("paper"), r, 0.004, 0, 0.004)
    for k in range(1, 6):
        slab(name + "_pageline", w - 0.0235, h - 0.0135, 0.0005, mat("ink_light"), r, 0.004, 0, 0.004 + k * 0.005)
    slab(name + "_spine", 0.008, h, 0.040, cov, r, -w / 2 + 0.002, 0, 0, bevel=0.0025)
    slab(name + "_front", w, h, 0.0045, cov, r, 0, 0, 0.034, bevel=0.0012)
    z = 0.0385
    slab(name + "_label", 0.208, 0.092, 0.0004, mat("label"), r, 0.006, 0.070, z)
    zl = z + 0.0004
    p["label"] = [T(r, ln, 0.0205, 0.006, 0.079 - i * 0.033, zl, max_w=0.192) for i, ln in enumerate(lines)]
    bars_text(r, -0.075, 0.085, -0.095, -0.120, z, seed=81, pitch=0.012, h=0.004)
    slab(name + "_plate", 0.20, 0.070, 0.0003, mat("label"), r, 0.006, -0.038, z)
    st = emp(name + "_stamp", r, (0.006, -0.038, zl + 0.0002))
    dp.stamp(stamp, st, 0.0, 0.0, Z_PEN, size=0.030, turn=8)
    p["stamp"] = hidden(st)
    p["size"] = (w, h)
    return p


def key_canceled(p, f):
    fc.key_stamp(p["stamp"], f)


def counter(name="gp_counter"):
    """A mechanical cost counter: $ X . X X BILLION on three rolling drums in a metal case. Front to -Y."""
    p = P(root=emp(name))
    r = p.root
    case = mat("dark_metal")
    zc, R, ww = 0.046, 0.034, 0.027
    xs = (-0.050, -0.006, 0.024)          # the drums
    x_l, x_r = -0.100, 0.120
    slab(name + "_base", x_r - x_l + 0.012, 0.070, 0.008, mat("wood_mid"), r, (x_l + x_r) / 2, 0.002, 0, bevel=0.0015)
    slab(name + "_back", x_r - x_l, 0.008, 0.078, case, r, (x_l + x_r) / 2, 0.028, 0.008, bevel=0.0015)
    fy, ft = -0.020, 0.006                # the front frame
    slab(name + "_bot", x_r - x_l, ft, zc - 0.0115 - 0.008, case, r, (x_l + x_r) / 2, fy, 0.008, bevel=0.001)
    slab(name + "_top", x_r - x_l, ft, 0.086 - (zc + 0.0115), case, r, (x_l + x_r) / 2, fy, zc + 0.0115, bevel=0.001)
    slab(name + "_lid", x_r - x_l, 0.056, 0.006, case, r, (x_l + x_r) / 2, 0.005, 0.082, bevel=0.0015)
    gaps = [(x_l, xs[0] - ww / 2 - 0.001), (xs[0] + ww / 2 + 0.001, xs[1] - ww / 2 - 0.001),
            (xs[1] + ww / 2 + 0.001, xs[2] - ww / 2 - 0.001), (xs[2] + ww / 2 + 0.001, x_r)]
    for a, b in gaps:
        slab(name + "_bar", b - a, ft, 0.023, case, r, (a + b) / 2, fy, zc - 0.0115, bevel=0.0004)
    for sx in (x_l + 0.003, x_r - 0.003):
        slab(name + "_side", 0.006, 0.052, 0.074, case, r, sx, 0.004, 0.008, bevel=0.0015)

    def face(body, size, x, m, z=zc):
        t = dp.ink_text(name + "_t", body, size, r, x, fy - ft / 2 - 0.0003, z - size * 0.36, m)
        t.rotation_euler = (math.pi / 2, 0, 0)
        return t

    white = mat("ink_white")
    face("$", 0.028, (x_l + xs[0] - ww / 2) / 2, white)
    face(".", 0.030, (xs[0] + xs[1]) / 2, white)
    face("BILLION", 0.0145, (xs[2] + ww / 2 + x_r) / 2, white)
    face("SPENT", 0.008, (x_l + x_r) / 2, white, z=0.0205)
    p["drums"] = []
    for k, x in enumerate(xs):
        d = emp(f"{name}_drum{k}", r, (x, 0.008, zc))
        e2f_r = R
        o = e2f.lathe(name + "_cyl", [(-ww / 2, 0.0), (-ww / 2, e2f_r), (ww / 2, e2f_r), (ww / 2, 0.0)], 80, dp.COL, [mat("label")])
        o.parent = d
        for n in range(10):
            th = math.radians(36 * n)
            # digit n sits where turning the drum by +36n degrees brings it to the front
            y0 = -(R + 0.00025)
            t = dp.ink_text(name + "_d", str(n), 0.021, d, 0, 0, 0, mat("ink"))
            zz = -0.021 * 0.36
            t.location = (0, y0 * math.cos(th) + zz * math.sin(th), -y0 * math.sin(th) + zz * math.cos(th))
            t.rotation_euler = (math.pi / 2 - th, 0, 0)
        p["drums"].append(d)
    # drum centers sit at y=0.008, so their fronts just clear the frame's opening
    for d in p["drums"]:
        d.location.y = fy + R - 0.0021
    p["size"] = (x_r - x_l, 0.07)
    set_count(p, 0.0)
    return p


def set_count(p, billions):
    v = max(0.0, billions) * 100.0          # hundredths of a billion
    hund = v % 10.0
    tens = (int(v // 10) + max(0.0, hund - 9.0)) % 10
    ones = (int(v // 100) + (max(0.0, v % 100.0 - 99.0))) % 10
    for d, x in zip(p["drums"], (ones, tens, hund)):
        d.rotation_euler = (math.radians(36.0 * x), 0, 0)


def key_count(p, f0, f1, v0=3.0, v1=6.27):
    """Rolls and slows to a stop at v1 on f1."""
    prev = [None] * 3
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        k = 1.0 - (1.0 - u) ** 3
        set_count(p, v0 + (v1 - v0) * k)
        for i, d in enumerate(p["drums"]):
            a = d.rotation_euler.x
            if prev[i] is not None:          # keep turning forward across 9 -> 0
                while a < prev[i] - 0.01:
                    a += 2 * math.pi
            prev[i] = a
            d.rotation_euler.x = a
            d.keyframe_insert("rotation_euler", frame=f)


# ----------------------------------------------------------------------------- 155, 175: THE FIXES


FIXES = ("CHECK THE UPLOAD", "DON\u2019T TRUST ONE VOICE", "BUY THE CLOCK", "A BACKUP THAT ISN\u2019T A SATELLITE", "KEEP THE OLD STUFF")


def fixes_card(items=FIXES, title="THE FIXES", name="gp_fixes"):
    w, h = 0.30, 0.235
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.016
    T(r, title, 0.024, x0, h / 2 - 0.037, z, align="LEFT", spacing=1.08)
    rule(r, x0, x1, h / 2 - 0.049, z, 0.0022)
    p["ticks"], p["items"] = [], []
    for i, it in enumerate(items):
        y = h / 2 - 0.072 - i * 0.032
        box_frame(r, x0 + 0.010, y, 0.019, 0.019, z, 0.0014)
        p["items"].append(T(r, it, 0.0136, x0 + 0.030, y - 0.0043, z, align="LEFT", max_w=x1 - x0 - 0.030))
        p["ticks"].append(hidden(fc.tick(r, x0 + 0.011, y + 0.002, z, 0.022, mat("ink_green"))))
    return p


def key_fixes(p, frames, dur=8):
    for t, f in zip(p["ticks"], frames):
        fc.key_draw(t, f, f + dur)


# ----------------------------------------------------------------------------- 83: approach chart stacks


def chart_card(title="GPS", name="gp_chart"):
    """A generic approach chart: a title bar, a plan view of a runway with a dashed approach, a profile below."""
    w, h = 0.13, 0.19
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    x0, x1 = -w / 2 + 0.008, w / 2 - 0.008
    Ink().rect(x0, h / 2 - 0.040, x1, h / 2 - 0.008).build("bar", mat("navy"), r, z + Z_PRINT)
    p["title"] = T(r, title, 0.020, 0.0, h / 2 - 0.0315, z + 0.0002, mat("ink_white"), max_w=x1 - x0 - 0.006)
    box_frame(r, 0, -0.004, x1 - x0, 0.092, z, 0.0008)
    ink = Ink()
    for k in range(3):                                  # terrain contours
        ink.poly([(x0 + 0.004 + i * 0.0105, 0.020 - k * 0.022 + 0.008 * math.sin(i * 0.8 + k * 2.1)) for i in range(11)], 0.0004)
    ink.build("contours", mat("ink_light"), r, z + Z_PRINT)
    c = Ink()
    c.seg((0.018, 0.010), (0.038, 0.030), 0.006)        # runway
    for i in range(6):                                  # approach
        a = -0.040 + i * 0.0095
        c.seg((a, a - 0.008), (a + 0.006, a - 0.002), 0.0016)
    c.disc(-0.042, -0.040, 0.0032)
    c.circle(0.028, 0.020, 0.018, 0.0006)
    c.build("plan", mat("ink"), r, z + Z_PRINT * 1.2)
    pr = Ink()
    pr.seg((x0 + 0.004, -0.060), (0.020, -0.078), 0.0016).seg((0.020, -0.078), (x1 - 0.004, -0.078), 0.0016)
    pr.rect(x0, -0.0835, x1, -0.0825)
    pr.build("profile", mat("ink"), r, z + Z_PRINT)
    bars_text(r, x0, x1, -0.055, -0.059, z, seed=83, pitch=0.006, h=0.002)
    return p


def chart_stack(n, label, name="gp_stack", seed=4):
    """A stack of n cards; the top one is a drawn chart titled `label`. Root at the desk."""
    p = P(root=emp(name))
    r = p.root
    rnd = random.Random(seed)
    t = 0.0012
    a, b = mat("card"), mat("ivory")
    for i in range(n - 1):
        slab(f"{name}_c{i}", 0.13, 0.19, t * 0.82, a if i % 2 else b, r, rnd.uniform(-0.0016, 0.0016), rnd.uniform(-0.0016, 0.0016),
             i * t, turn=rnd.uniform(-1.3, 1.3))
    top = chart_card(label, name + "_top")
    top.root.parent = r
    top.root.location = (0, 0, (n - 1) * t)
    p["top_card"], p["height"] = top, n * t
    return p


# ----------------------------------------------------------------------------- layouts and views


LAYOUTS, VIEWS, DEMO, OPTS = {}, {}, {}, {}


def view_of(target, width, elev=62.0, az=90.0, lens=55):
    d = width * lens / 36.0
    return target, az, d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev)), lens


def state(name, views, **opts):
    """views: (view name, (x, y, height above the desk), width in frame, elevation[, azimuth, f-stop])."""
    def reg(fn):
        LAYOUTS[name] = fn
        out = []
        for v in views:
            vn, (x, y, dz), width, elev = v[:4]
            az, fstop = (list(v[4:]) + [90.0, 8.0][len(v) - 4:])
            # aim a little toward the camera: the subject rides high and the captions' fifth stays free
            ty = y - 0.055 * width * 0.5625 / math.sin(math.radians(elev))
            t, az, dist, height, lens = view_of((x, ty, desk.DESK_Z + dz), width, elev, az)
            fstop = fstop if fstop != 8.0 else 5.0
            out.append((vn, t, az, dist, height, lens, fstop))
        VIEWS[name] = out
        OPTS[name] = dict(opts)
        return fn
    return reg


def _at(p, D, x, y, turn=0.0, lift=0.0):
    return p.at(x, y, D["top"] + 0.0004 + lift, turn)


MUG = (-0.232, 0.035)
LIGHT = dict(daylight=170.0, lamp=1.5)


def _clip(p, dx, dy, turn=78):
    dp.paper_clip("gp_clip", p.root, dx, dy, p["sheet"].dimensions.z + 0.0004, turn=turn)
    return p


def _pen(D, x, y, turn):
    return _at(dp.pen("gp_pen"), D, x, y, turn)


@state("SCENARIO", [("scenario", (0.0, -0.15, 0), 0.54, 64)])
def l_scenario(D, **kw):
    return {"card": _at(scenario_card(**kw), D, 0.0, -0.09)}


@state("REALCARD", [("card", (0.0, -0.11, 0), 0.46, 60)])
def l_real(D, **kw):
    return {"card": _at(real_card(**kw), D, 0.0, -0.11, -2, 0.0006)}


@state("PREMORTEM", [("form", (0.0, -0.11, 0), 0.50, 66), ("close", (0.0, -0.115, 0), 0.34, 72)])
def l_premortem(D, **kw):
    return {"form": _at(premortem(**kw), D, 0.0, -0.11, -1.5), "pen": _pen(D, 0.175, -0.14, 72)}


@state("PAGE", [("page", (0.0, -0.11, 0), 0.56, 68), ("close", (0.0, -0.09, 0), 0.29, 72)])
def l_page(D, **kw):
    return {"page": _clip(_at(report_page(**kw), D, 0.0, -0.11, -1.5), 0.042, 0.132), "pen": _pen(D, 0.145, -0.17, 68)}


@state("COVER", [("cover", (0.0, -0.11, 0), 0.54, 62)])
def l_cover(D, **kw):
    return {"cover": _at(cover(**kw), D, 0.0, -0.11, -4)}


@state("COVERS", [("two", (0.0, -0.11, 0), 0.62, 66)], mug_at=(-0.40, 0.14))
def l_covers(D, lines=("REPORT", "2020")):
    a = _at(cover(lines, "navy", "gp_cov_a"), D, -0.125, -0.11, 3)
    b = _at(cover(lines, "ink_green", "gp_cov_b"), D, 0.125, -0.11, -3)
    return {"covers": [a, b]}


@state("QUOTE", [("quote", (0.0, -0.11, 0), 0.47, 62)])
def l_quote(D, **kw):
    return {"card": _at(quote(**kw), D, 0.0, -0.11, -2), "pen": _pen(D, 0.19, -0.17, 60)}


@state("STATEMENT", [("statement", (0.0, -0.11, 0), 0.54, 68)])
def l_statement(D, **kw):
    return {"page": _clip(_at(statement(**kw), D, 0.0, -0.11, 2), -0.080, 0.132), "pen": _pen(D, 0.145, -0.18, 56)}


@state("SLIDE", [("slide", (0.0, -0.11, 0), 0.45, 62)])
def l_slide(D, **kw):
    return {"slide": _at(slide(**kw), D, 0.0, -0.11, 1.5)}


@state("RULE", [("rule", (0.030, -0.11, 0.015), 0.50, 58)])
def l_rule(D, **kw):
    pg = _at(rule_page(**kw), D, -0.035, -0.11, 1.5)
    b = _at(bell(), D, 0.140, -0.075)
    return {"page": pg, "bell": b, "pen": _pen(D, 0.142, -0.185, 40)}


@state("LETTER", [("letter", (0.0, -0.11, 0), 0.54, 66)])
def l_letter(D, **kw):
    return {"page": _clip(_at(letter(**kw), D, 0.0, -0.11, -2), 0.078, 0.132), "pen": _pen(D, 0.150, -0.17, 63)}


@state("LAW", [("law", (0.0, -0.11, 0), 0.54, 68), ("words", (0.0, -0.04, 0), 0.30, 70), ("bar", (0.0, -0.175, 0), 0.30, 70)])
def l_law(D, **kw):
    return {"page": _at(law_page(**kw), D, 0.0, -0.11, 0)}


@state("BINDER", [("binder", (0.02, -0.10, 0.03), 0.66, 50), ("counter", (0.160, -0.170, 0.050), 0.34, 22, 94)], mug_at=(-0.36, 0.11))
def l_binder(D, **kw):
    b = _at(project_binder(**kw), D, -0.125, -0.085, 3)
    c = _at(counter(), D, 0.150, -0.160, -3)
    return {"binder": b, "counter": c}


@state("FIXES", [("fixes", (0.0, -0.11, 0), 0.50, 66)])
def l_fixes(D, **kw):
    return {"card": _at(fixes_card(**kw), D, 0.0, -0.11, -1.5), "pen": _pen(D, 0.19, -0.14, 74)}


@state("CHARTS", [("stacks", (0.0, -0.11, 0.035), 0.55, 42)])
def l_charts(D, tall=("GPS", "4,985", 70), short=("RADIO", "1,290", 18)):
    out, tags = {}, []
    for key, x, (label, count, n), turn in (("tall", -0.095, tall, 4), ("short", 0.095, short, -4)):
        out[key] = _at(chart_stack(n, label, "gp_" + key, seed=n), D, x, -0.085, turn)
        tg = fc.tag(count, gold=False, w=0.092, h=0.040, size=0.020, name="gp_count_" + key)
        tags.append(_at(tg, D, x, -0.215, turn * 0.5))
    out["tags"] = tags
    return out


def _demo_premortem(q):
    for i in range(3):
        set_written(q["form"], i, 1.0)


DEMO.update({
    "SCENARIO": lambda q: set_shown(q["card"]["years"], True),
    "PREMORTEM": _demo_premortem,
    "PAGE": lambda q: set_shown(q["page"]["bands"], True),
    "RULE": lambda q: set_crossed(q["page"], True),
    "LAW": lambda q: (set_shown(q["page"]["bands"], True), set_deadline(q["page"], 2026.0)),
    "BINDER": lambda q: (set_shown(q["binder"]["stamp"], True), set_count(q["counter"], 6.27)),
    "FIXES": lambda q: set_shown(q["card"]["ticks"], True),
})


def build_gpspapers(state_dict, name, D=None, **text):
    """Lay STATE on New Glenn's desk. state_dict is unused (kept for the seq convention; pass None)."""
    if D is None:
        desk.daylight_world(bpy.context.scene)
        D = desk.build_desk(None, dressing="back", calendar=False, planner=False, **{"mug_at": MUG, **LIGHT, **OPTS[name]})
    parts = LAYOUTS[name](D, **text)
    parts["D"], parts["views"] = D, VIEWS[name]
    return parts


def camera(name, view=0, cam=None):
    v = VIEWS[name]
    if isinstance(view, str):
        view = [x[0] for x in v].index(view)
    vn, target, az, dist, height, lens, fstop = v[view]
    return desk.camera(cam or f"cam_{name}_{vn}", target, az, dist, height, lens, fstop)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "gpspapers.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "ALL"
    names = list(LAYOUTS) if STATE == "ALL" else STATE.split(",")
    frames = [(n, i) for n in names for i in range(len(VIEWS[n]))]
    scene = e2f.reset(frames=len(frames))
    e2f.cycles(scene, samples=48, threshold=0.03)
    desk.daylight_world(scene)
    D = desk.build_desk(None, dressing="back", mug_at=MUG, calendar=False, planner=False, **LIGHT)
    groups = {}
    for n in names:
        before = set(bpy.data.objects)
        parts = build_gpspapers(None, n, D=D)
        if "--raw" not in argv and n in DEMO:
            DEMO[n](parts)
        groups[n] = [o for o in bpy.data.objects if o not in before]
    for f, (n, i) in enumerate(frames):
        e2f.cut_to(scene, camera(n, i, f"cam_{f:02d}_{n}"), f)
        print("VIEW", f, n, VIEWS[n][i][0])
    if len(names) > 1:
        for n, objs in groups.items():
            for o in objs:
                if o.hide_render or o.type == "CAMERA":
                    continue
                for f, (m, _) in enumerate(frames):
                    fc._hide_key(o, f, m != n)
    mug = bpy.data.objects.get("mug")          # one desk for all states here: the mug moves to each state's place
    if mug:
        for f, (n, _) in enumerate(frames):
            x, y = OPTS[n].get("mug_at", MUG)
            mug.location = (x, y, desk.DESK_Z)
            mug.keyframe_insert("location", frame=f)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, "views", len(frames))
