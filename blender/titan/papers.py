"""Titan (video 15, photoreal remake): the paper props and desk objects for the DESK set. Sizes are in meters.

The room is New Glenn's desk, unchanged (desk.build_desk). This file adds Titan's papers. In a chapter file:

    import desk, desk_props as dp, papers as pp
    D = desk.build_desk(None, dressing="back")          # FIRST: it sets the collection and resets the materials
    c = pp.goal_card().at(0.0, -0.12, D["top"] + 0.0004, turn=2)

Every prop function returns a desk_props.P (a dict): p.root is the empty to place (p.at / p.on_wall), p["size"] is
(width, height) and the other keys are the parts that can be animated. Flat props use the paper frame: X right,
Y up the page, Z out of the paper, origin at the middle of the underside. Lay them on the desk at z = D["top"] +
0.0004; stack one paper on another with +0.0008 per layer. Standing props (stamp_tool, desk_clock, specimen_tray,
standby_tray, seat_row, water_tank, card_file, rule_book) stand on z = D["top"] with their front toward -Y.

Cameras: view_of(target, width, elev=55, az=90, lens=55) gives (target, az, dist, height, lens) for desk.camera so
that `width` meters of the desk fill the frame. Text is readable at 1080p with width <= about 1.8 x the prop's width.

ANIMATION HELPERS (frames are the scene's own)
  key_wipe(bands, f0, f1)        highlighter bands / bars grow from the left, one after another
  key_draw(curves, f0, f1, together=False)   pen lines draw on (bevel_factor_end); in turn, or all at once
  key_show(obj_or_list, f0, step=0)          hidden before f0 (each next one `step` frames later)
  key_hide(obj_or_list, f)                   hidden from f on
  key_stamp(obj, f)                          a stamp or sticker lands: appears large and settles in 4 frames
  key_move(obj, f0, f1, dx=0, dy=0, dz=0, turn=0)   slide from where it is now BY that much (slide off the desk)
  key_drop(obj, f, height=0.06, dur=8)       falls onto the place it already has
  key_flip(p, f0, f1, lift=None)             flip_card turns over (lifted so it clears the desk)
  key_type(steps, f0, f1)                    web_page's new line types itself
  key_open(p, f0, f1, deg=None)              hinged covers (ntsb_report, study_folder, rule_book has none)
  key_clock(p, f, hour, minute=0)            desk_clock hands (key at several frames to run it)
  key_fade(sockets, f0, f1, a0, a1)          stamp_tool alpha
Parts documented as "hidden" are built hidden: show them with key_show / key_stamp, or set_shown(obj, True).

PROPS (shot numbers from narration/titan/storyboard-3d.md)
  printout(version="time"|"depth", heading="", source="", labels=("STRAIN","SOUND"), legend=None)   4 5 97 99 103 142
        time: p["strain"], p["sound"] curves, p["burst"] list of strokes (hidden), p["step_at"] (x, y) on the sheet,
        p["strain_parts"] = [before the step, the step and after] so it can draw up to the step, then jump.
        depth: p["straight"], p["bent"] curves, p["ring"] pen ring at the bend (hidden).
  strip_chart(title="STRAIN vs TIME")                      p["trace"] curve (humps of different lengths)
  quote_sheet(quote, source="", heading="", sub="", w=.25, h=.17, size=.0125, marks=True, stamp_text=None)
        24 37 73 75 97 121 146 147. p["bands"] (highlighter, one per quote line; key_wipe), p["lines"], p["stamp"] (hidden)
  inspection_report()  technician_quote()  ntsb_quote()  guidance_sheet()  quote24()  quote_dive()     ready-made quote_sheets
  cause_sheet()                    132 133   p["bands"], p["fields"] = [box+label], p["values"] "NOT ESTABLISHED" (hidden)
  badge(title, header="STAFF")               36 38 46 47 73 144   flat ID card + lanyard; slide with key_move
  ntsb_report(open_deg=0, inner_heading="")  74 125   p["hinge"], p["inner"] (empty on the inside page)
  signed_letter(rows=4, cols=3)    40 41     p["signatures"] curves (key_draw), p["bands"] on the key line, p["concern"]
  signoff_form()                   47        p["stamp"] "NO SIGN-OFF" (hidden), p["line_at"]
  registration_checklist()         67 68     p["values"] the three "NO" (hidden), p["boxes"]
  goal_card()                      32 33     p["lines"] (3), p["ticks"] (hidden), p["ring"] curve (hidden until key_draw)
  factor_tag(text="SAFETY FACTOR 2.25")      33 62     a pinned card tag
  factor_bars()                    63 64     p["bars"] [goal, demonstrated] (key_wipe), p["labels"]
  company_card()                   22        requirements_list()  22 beat: p["ticks"] (hidden), p["items"]
  inspection_clipboard(answer="HULL No. 1")   36, and 66 with answer=""   (desk_props.clipboard)
  rule_book(title, sub="", date="", color="navy", dusty=False)   42 66 70 76 77    p["date"]
  price_tag(text="$$$")            42        p["string"]; quote_tag(text) 42 46; cross_card("CLASSING")  42: p["cross"]
  trip_page(year="2019")           48        p["stamp"] CANCELED (hidden)
  hull_record()                    48        p["stamp"] SCRAPPED (hidden)
  month_page(month, year, marks=(19,23), note="")   38   p["rings"] {day: curve}, p["note"] (both hidden)
  month_strip(start=(7,2022), n=12)          a July 2022 - June 2023 strip; p["cells"]
  check_card()                     49        p["tick"] curve, p["once"] "x1" (hidden)
  flip_card(front, back)           54 9      p["flip"]
  mini_doc(year, kind)             9         a small flip_card: year on the front, kind on the back
        (the strip under them is desk_props.timeline_strip; 56 and 85 are desk_props.quote_card / paper_slip)
  rule_card()                      65        p["parts"] [sub, plus, ticket, equals, result]
  web_page()                       69        p["strike"] curve, p["typing"] steps (key_type), p["new"]
  card_file()                      69 beat   p["tabs"] four categories, p["gap"] the dashed outline of the missing card
  stamp_tool(label="EXPERIMENTAL") 70 147    p["tool"], p["pad"], p["fade"] sockets; p["ghost"] dashed outline (hidden)
  seat_row(label)                  71 148    p["seats"], p["old"], p["strike"] curve, p["new"] (hidden)
  task_list()                      72        p["ticks"] curves (hidden)
  comms_log()                      116 118   p["q"] curve (the pen "?"), p["q_dot"], p["heading2"], p["dropouts"] (all hidden)
  plan_card()                      117       p["parts"] [no contact, arrow, come up]
  desk_clock()                     118 119   p["hour"], p["minute"]
  call_slip(n)                     119
  standby_tray()                   120       p["none"] card (hidden)
  specimen_tray(kind="hull"|"offcuts")       125
  study_folder(label, inside="", open_deg=0)        103 ("2022", p["back_top"] to lay the printout on) 109
  diagnosis_clipboard()            135       p["answer"] two lines (hidden), p["blanks"], p["count"] (hidden)
  symptom_card(n)                  136 139 141 143 145
  sticker(text)                    137
  water_tank()                     138       p["stickers"] (hidden), p["arrows"] (move inward with key_move), p["arrow_dirs"]
  flow_sheet()                     140       p["arrows"] curves; the last one jumps over the TEST box
  frame_card()                     142
  test_plan_card()                 148       p["steps"], p["arrows"] curves, p["seats"] (hidden)

Used from desk_props as it is: clipboard (36, 66), quote_card / paper_slip (56, 85, the line under 145),
timeline_strip (9, 78: marks JULY 1993 / DECEMBER 1993 / 2023, bracket GUIDANCE NEVER UPDATED), pen.

WORDS: props carry only storyboard-v2's wording (plus axis names, flow-box words and card-file categories). The
company's name appears only where that shot's on-screen text has it (22, 75, 132), never on the badges.
Fonts are packed into the saved .blend, so it renders on the stills pod:
  bash blender/titan/podrender.sh out/titan/r3d/sets/desk_all.blend out/titan/r3d/sets/desk_all 0,1 100 48

Stills (desktop, Git Bash). State ALL holds every view in one file, one frame each; a single view's name builds only it:
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/papers.py -- out/titan/r3d/sets/desk_all.blend --state ALL
  bash blender/titan/slot.sh "$B" -b -t 5 out/titan/r3d/sets/desk_all.blend -P blender/render.py -- --out out/titan/r3d/sets/desk_all --frames 0,1 --scale 50 --samples 32 --overwrite
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "lib"), os.path.join(HERE, "..", "newglenn")):
    if os.path.abspath(_p) not in [os.path.abspath(q) for q in sys.path]:
        sys.path.append(os.path.abspath(_p))
import e2f  # noqa: E402
import desk  # noqa: E402
import desk_props as dp  # noqa: E402
from desk_props import Ink, P, emp, mat, slab, T_CARD, T_SHEET, Z_PRINT, Z_INK, Z_PEN  # noqa: E402

LQ, RQ, AP = "\u201c", "\u201d", "\u2019"


# ----------------------------------------------------------------------------- materials


def col_mat(name, color, rough=0.8, **extra):
    """A matte flat color (cached with desk_props' materials, so reset_materials() clears it too)."""
    key = "titan_" + name
    m = dp._MATS.get(key)
    if m is None:
        e = dict(dp.MATTE)
        e.update(extra)
        m = dp._MATS[key] = e2f.mat_plain(key, color, rough=rough, **e)
    return m


def hl():
    return col_mat("highlighter", (0.93, 0.72, 0.010))


def amber():
    return mat("amber")


# ----------------------------------------------------------------------------- animation helpers


def _list(o):
    return o if isinstance(o, (list, tuple)) else [o]


def _family(o):
    return [o] + list(o.children_recursive)


def set_shown(obj, on):
    for o in _list(obj):
        for c in _family(o):
            c.hide_render = c.hide_viewport = not on


def _hide_key(o, frame, hidden):
    for path in ("hide_render", "hide_viewport"):
        setattr(o, path, hidden)
        o.keyframe_insert(path, frame=frame)


def key_show(objs, f0, step=0):
    for i, o in enumerate(_list(objs)):
        f = f0 + i * step
        for c in _family(o):
            _hide_key(c, f - 1, True)
            _hide_key(c, f, False)


def key_hide(objs, f):
    for o in _list(objs):
        for c in _family(o):
            _hide_key(c, f - 1, False)
            _hide_key(c, f, True)


def key_wipe(bands, f0, f1):
    bands = _list(bands)
    total = sum(b["len"] for b in bands) or 1.0
    f = float(f0)
    for b in bands:
        g = f + (f1 - f0) * b["len"] / total
        set_shown(b, True)
        key_show(b, int(round(f)) + 1) if round(f) > f0 else None
        for fr, v in ((int(round(f)), 0.001), (int(round(g)), 1.0)):
            b.scale.x = v
            b.keyframe_insert("scale", frame=fr)
        f = g


def key_draw(curves, f0, f1, together=False):
    curves = _list(curves)
    total = sum(c["len"] for c in curves) or 1.0
    f = float(f0)
    for c in curves:
        g = float(f1) if together else f + (f1 - f0) * c["len"] / total
        key_show(c, int(round(f0 if together else f)) + 1)
        for fr, v in ((int(round(f0 if together else f)), 0.0), (int(round(g)), 1.0)):
            c.data.bevel_factor_end = v
            c.data.keyframe_insert("bevel_factor_end", frame=fr)
        f = g


def key_stamp(obj, f):
    key_show(obj, f)
    base = tuple(obj.scale)
    for fr, k in ((f, 1.35), (f + 4, 1.0)):
        obj.scale = tuple(v * k for v in base)
        obj.keyframe_insert("scale", frame=fr)


def key_move(obj, f0, f1, dx=0.0, dy=0.0, dz=0.0, turn=0.0):
    a, r = Vector(obj.location), obj.rotation_euler.copy()
    obj.keyframe_insert("location", frame=f0)
    obj.keyframe_insert("rotation_euler", frame=f0)
    obj.location = a + Vector((dx, dy, dz))
    obj.rotation_euler = (r.x, r.y, r.z + math.radians(turn))
    obj.keyframe_insert("location", frame=f1)
    obj.keyframe_insert("rotation_euler", frame=f1)


def key_drop(obj, f, height=0.06, dur=8):
    a = Vector(obj.location)
    key_show(obj, f)
    obj.location = a + Vector((0, 0, height))
    obj.keyframe_insert("location", frame=f)
    obj.location = a
    obj.keyframe_insert("location", frame=f + dur)


def key_flip(p, f0, f1, lift=None):
    o = p["flip"]
    lift = p["size"][0] * 0.55 if lift is None else lift
    z = o.location.z
    for k in range(9):
        fr = int(round(f0 + (f1 - f0) * k / 8))
        o.rotation_euler = (0, math.pi * k / 8, 0)
        o.location.z = z + lift * math.sin(math.pi * k / 8)
        o.keyframe_insert("rotation_euler", frame=fr)
        o.keyframe_insert("location", frame=fr)


def key_type(steps, f0, f1):
    n = len(steps)
    for i, o in enumerate(steps):
        a = int(round(f0 + (f1 - f0) * i / n))
        _hide_key(o, a - 1, True)
        _hide_key(o, a, False)
        if i < n - 1:
            _hide_key(o, int(round(f0 + (f1 - f0) * (i + 1) / n)), True)


def key_open(p, f0, f1, deg=None):
    h = p["hinge"]
    deg = p.get("open_to", 178.0) if deg is None else deg
    h.keyframe_insert("rotation_euler", frame=f0)
    h.rotation_euler = (0, -math.radians(deg), 0)
    h.keyframe_insert("rotation_euler", frame=f1)


def key_clock(p, f, hour, minute=0):
    t = (hour % 12) + minute / 60.0
    for o, a in ((p["hour"], t / 12.0), (p["minute"], t)):
        o.rotation_euler = (0, 0, -2 * math.pi * a)
        o.keyframe_insert("rotation_euler", frame=f)


def key_fade(sockets, f0, f1, a0=1.0, a1=0.0):
    for s in sockets:
        e2f.key_socket(s, f0, a0)
        e2f.key_socket(s, f1, a1)


# ----------------------------------------------------------------------------- small builders


def T(parent, body, size, x, y, z, m=None, align="CENTER", font="bold", max_w=None, **kw):
    o = dp.ink_text("tx", body, size, parent, x, y, z + Z_INK, m, align=align, font=font, **kw)
    if max_w:
        dp.fit_width(o, max_w)
    return o


def measure(body, size, font="bold"):
    o = dp.ink_text("m", body, size, None, 0, 0, 0, font=font, align="LEFT")
    x0, x1, _, _ = dp.text_box(o)
    cu = o.data
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    return x1 - x0


def wrap(body, size, width, font="bold"):
    """Words into as few lines as fit `width`, then evened out (no lone last word)."""
    out = _greedy(body, size, width, font)
    w = width
    while len(out) > 1 and w > width * 0.45:
        w *= 0.95
        trial = _greedy(body, size, w, font)
        if len(trial) != len(out) or max(measure(t, size, font) for t in trial) > width:
            break
        out = trial
    return out


def _greedy(body, size, width, font):
    out, line = [], ""
    for word in body.split():
        trial = (line + " " + word).strip()
        if line and measure(trial, size, font) > width:
            out.append(line)
            line = word
        else:
            line = trial
    return out + [line]


def band(parent, x0, x1, y0, y1, z, material=None, name="band"):
    """A flat bar whose origin is its left end, so scale.x wipes it on. o["len"] is its length."""
    o = Ink().rect(0, y0, x1 - x0, y1).build(name, material or hl(), parent, z + Z_PRINT * 0.7)
    o.location.x = x0
    o["len"] = x1 - x0
    return o


def block(parent, body, size, width, x, y_top, z, font="bold", align="CENTER", leading=1.35, mark=False, m=None, lines=None):
    """Wrapped lines as separate objects (y_top is the top of the first line's capitals), optionally each with its
    own highlighter band. Returns (texts, bands, y of the bottom)."""
    lines = lines or wrap(body, size, width, font)
    texts, bands = [], []
    y = y_top - 0.72 * size
    for ln in lines:
        t = T(parent, ln, size, x, y, z, m, align=align, font=font, max_w=width)
        texts.append(t)
        if mark:
            x0, x1, _, _ = dp.text_box(t)
            bands.append(band(parent, x + x0 - size * 0.18, x + x1 + size * 0.18, y - size * 0.24, y + size * 0.92, z))
        y -= size * leading
    return texts, bands, y + size * leading - size * 0.24


def line(parent, pts, radius, m, z, name="pen"):
    """A pen or printed line through (x, y) points that can draw on (o["len"] is its length)."""
    o = dp.tube(name, [(x, y, 0.0) for x, y in pts], radius, m, parent, smooth=False)
    o.location = (0, 0, z + Z_PEN + radius * 0.6)
    o.data.bevel_factor_mapping_end = "SPLINE"
    o["len"] = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    return o


def arrow_head(parent, x, y, ang, s, m, z):
    a = math.radians(ang)
    pts = [(x, y), (x - s * math.cos(a - 0.45), y - s * math.sin(a - 0.45)), (x - s * math.cos(a + 0.45), y - s * math.sin(a + 0.45))]
    ink = Ink()
    ink.polys.append(pts)
    return ink.build("head", m, parent, z + Z_PEN)


def sheet(name, w, h, material="paper", t=T_SHEET):
    p = P(root=emp(name))
    p["sheet"] = slab(name, w, h, t, mat(material), p.root)
    p["size"] = (w, h)
    p["top"] = t
    return p


def rule(parent, x0, x1, y, z, w=0.0008, m=None):
    return Ink().rect(x0, y, x1, y + w).build("rule", m or mat("ink"), parent, z + Z_PRINT)


def bars_text(parent, x0, x1, y_top, y_bottom, z, seed=1, pitch=0.0095, h=0.0034):
    ink = Ink()
    dp._body_lines(ink, x0, x1, y_top, y_bottom, pitch, h, random.Random(seed))
    return ink.build("body", mat("ink_gray"), parent, z + Z_PRINT)


def hidden(o):
    set_shown(o, False)
    return o


def tick(parent, x, y, z, s, m=None):
    """A tick that can draw on."""
    return line(parent, [(x - 0.42 * s, y + 0.05 * s), (x - 0.12 * s, y - 0.34 * s), (x + 0.55 * s, y + 0.55 * s)], s * 0.065, m or mat("ink_blue"), z, "tick")


def ring(parent, x, y, z, rx, ry, m=None, radius=0.0009, seed=3):
    rnd = random.Random(seed)
    pts = []
    for k in range(43):
        a = math.radians(100 + 360.0 * k / 38)
        s = 1.05 - 0.08 * k / 42 + rnd.uniform(-0.012, 0.012)
        pts.append((x + rx * s * math.cos(a), y + ry * s * math.sin(a)))
    return line(parent, pts, radius, m or mat("ink_red"), z, "ring")


def stamp_on(parent, text, x, y, z, size, turn=-8.0):
    return dp.stamp(text, parent, x, y, z + Z_PEN, size=size, turn=turn)


def box_frame(parent, cx, cy, w, h, z, lw=0.0009, m=None, dashed=False):
    ink = Ink()
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    if not dashed:
        ink.frame(x0, y0, x1, y1, lw)
    else:
        for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            n = max(2, int(math.dist(a, b) / 0.007))
            for i in range(n):
                p0 = tuple(a[j] + (b[j] - a[j]) * i / n for j in range(2))
                p1 = tuple(a[j] + (b[j] - a[j]) * (i + 0.55) / n for j in range(2))
                ink.seg(p0, p1, lw)
    return ink.build("box", m or mat("ink"), parent, z + Z_PRINT)


def grid(parent, x0, x1, y0, y1, z, step=0.012):
    ink = Ink()
    n = int(round((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        ink.rect(x - 0.00015, y0, x + 0.00015, y1)
    n = max(1, int(round((y1 - y0) / step)))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        ink.rect(x0, y - 0.00015, x1, y + 0.00015)
    return ink.build("grid", col_mat("grid", (0.50, 0.56, 0.58)), parent, z + Z_PRINT * 0.4)


# ----------------------------------------------------------------------------- plots


def printout(version="time", heading="", source="", labels=("STRAIN", "SOUND"), legend=None, name="plot"):
    """A sheet of plotter paper, 0.34 x 0.23, with feed holes. Shapes only, no numbers."""
    w, h = 0.34, 0.23
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    holes = Ink()
    for sx in (-1, 1):
        for i in range(15):
            holes.disc(sx * (w / 2 - 0.0075), -h / 2 + 0.01 + i * 0.015, 0.0022, 12)
    holes.build(name + "_holes", col_mat("hole", (0.14, 0.11, 0.08)), r, z + Z_PRINT)
    x0, x1 = -w / 2 + 0.030, w / 2 - 0.022
    top = h / 2 - 0.012
    if heading:
        p["heading"] = T(r, heading, 0.0105, x0, top - 0.008, z, align="LEFT", max_w=x1 - x0)
        top -= 0.018
    bottom = -h / 2 + 0.028
    if source:
        p["source"] = T(r, source, 0.007, x1, -h / 2 + 0.007, z, mat("ink_gray"), align="RIGHT")
    dark, red = mat("navy"), mat("ink_red")
    rnd = random.Random(80)
    if version == "time":
        mid = (top + bottom) / 2
        panels = [(mid + 0.004, top - 0.002), (bottom, mid - 0.004)]
        for (a, b), label in zip(panels, labels):
            grid(r, x0, x1, a, b, z)
            box_frame(r, (x0 + x1) / 2, (a + b) / 2, x1 - x0, b - a, z, 0.0007)
            if label:
                slab(name + "_tag", measure(label, 0.0095) + 0.008, 0.014, 0.00003, mat("ivory"), r, x0 + measure(label, 0.0095) / 2 + 0.006, b - 0.010, z + Z_PRINT)
                T(r, label, 0.0095, x0 + 0.006, b - 0.0135, z + 0.00006, align="LEFT")
        xs = x0 + (x1 - x0) * 0.62
        a, b = panels[0]
        ya, H = a + 0.006, (b - a) - 0.016

        def strain_y(u):
            x = x0 + (x1 - x0) * u
            base = 0.10 + 0.42 * min(1.0, u / 0.22)
            if x >= xs:
                base += 0.34
            return ya + H * base + rnd.uniform(-0.0006, 0.0006)

        us = [i / 120 for i in range(121)]
        pts = [(x0 + (x1 - x0) * u, strain_y(u)) for u in us]
        k = next(i for i, q in enumerate(pts) if q[0] >= xs)
        first, second = pts[:k], [pts[k - 1], (xs, pts[k - 1][1]), (xs + 0.001, pts[k][1])] + pts[k + 1:]
        p["strain_parts"] = [line(r, first, 0.0008, dark, z, name + "_s0"), line(r, second, 0.0008, dark, z, name + "_s1")]
        p["strain"] = p["strain_parts"]
        p["step_at"] = (xs, pts[k][1])
        a, b = panels[1]
        yc = a + (b - a) * 0.42
        snd = [(x0 + (x1 - x0) * i / 260, yc + rnd.uniform(-1, 1) * 0.0025) for i in range(261)]
        p["sound"] = line(r, snd, 0.00045, dark, z, name + "_sound")
        p["burst"] = []
        for i in range(15):
            x = xs + i * 0.0026
            a_ = (b - a) * 0.34 * math.exp(-i / 8.0) * rnd.uniform(0.6, 1.0) + 0.004
            p["burst"].append(line(r, [(x, yc - a_), (x, yc + a_)], 0.0006, red, z, name + "_burst"))
        T(r, "TIME \u2192", 0.0085, (x0 + x1) / 2, -h / 2 + 0.014, z)
    else:
        grid(r, x0, x1, bottom, top, z)
        box_frame(r, (x0 + x1) / 2, (top + bottom) / 2, x1 - x0, top - bottom, z, 0.0007)
        W, H = x1 - x0, top - bottom
        straight = [(x0 + W * u, bottom + H * (0.05 + 0.66 * u)) for u in [i / 80 for i in range(81)]]

        def bend(u):
            k = 0.16
            extra = 0.24 * (u / k) if u < k else 0.24
            return bottom + H * (0.05 + 0.66 * u + extra * min(1.0, u * 60))

        bent = [(x0 + W * u, bend(u) + rnd.uniform(-0.0004, 0.0004)) for u in [i / 80 for i in range(81)]]
        p["straight"] = line(r, straight, 0.0009, dark, z, name + "_straight")
        p["bent"] = line(r, bent, 0.0009, red, z, name + "_bent")
        p["ring"] = hidden(ring(r, x0 + W * 0.15, bend(0.16) - H * 0.02, z + 0.0006, 0.028, 0.026))
        T(r, "DEPTH \u2192", 0.0095, (x0 + x1) / 2, -h / 2 + 0.014, z)
        if labels and labels[0]:
            slab(name + "_tag", measure(labels[0], 0.0095) + 0.008, 0.014, 0.00003, mat("ivory"), r, x0 + measure(labels[0], 0.0095) / 2 + 0.006, top - 0.010, z + Z_PRINT)
            T(r, labels[0], 0.0095, x0 + 0.006, top - 0.0135, z + 0.00006, align="LEFT")
        if legend:
            for i, (txt, m) in enumerate(zip(legend, (dark, red))):
                y = bottom + 0.030 - i * 0.016
                Ink().rect(x1 - 0.095, y + 0.002, x1 - 0.080, y + 0.004).build("key", m, r, z + Z_PEN)
                T(r, txt, 0.0075, x1 - 0.076, y, z, align="LEFT", max_w=0.070)
    return p


def strip_chart(title="STRAIN vs TIME", name="stripchart"):
    """A long recorder strip with humps of different lengths (each hump a dive)."""
    w, h = 0.46, 0.13
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    x0, x1, y0, y1 = -w / 2 + 0.02, w / 2 - 0.02, -h / 2 + 0.014, h / 2 - 0.030
    p["title"] = T(r, title, 0.0125, x0, h / 2 - 0.020, z, align="LEFT")
    grid(r, x0, x1, y0, y1, z)
    rule(r, x0, x1, y0, z)
    pts, x = [(x0, y0 + 0.008)], x0 + 0.012
    for length, height in ((0.075, 0.82), (0.045, 0.80), (0.105, 0.86), (0.060, 0.78), (0.080, 0.84)):
        H = (y1 - y0 - 0.012) * height
        for i in range(25):
            u = i / 24
            s = min(1.0, u / 0.28, (1 - u) / 0.28)
            pts.append((x + length * u, y0 + 0.008 + H * math.sin(s * math.pi / 2)))
        x += length + 0.011
    pts.append((x1, y0 + 0.008))
    p["trace"] = line(r, pts, 0.0008, mat("navy"), z, name + "_trace")
    return p


# ----------------------------------------------------------------------------- quote sheets


def quote_sheet(quote, source="", heading="", sub="", w=0.25, h=0.17, size=0.0125, marks=True, stamp_text=None, marked=True, paper="ivory", name="quote"):
    """A printed page: heading, the quote in large type with a highlighter band behind each line, the source line.
    marked=False builds the bands hidden (key_wipe shows them)."""
    p = sheet(name, w, h, paper)
    r, z = p.root, T_SHEET
    m = 0.016
    x0, x1 = -w / 2 + m, w / 2 - m
    top = h / 2 - 0.014
    if heading:
        p["heading"] = T(r, heading, 0.0095, x0, top - 0.007, z, align="LEFT", max_w=x1 - x0)
        top -= 0.0125
        if sub:
            T(r, sub, 0.0075, x0, top - 0.0065, z, mat("ink_gray"), align="LEFT", max_w=x1 - x0)
            top -= 0.0115
        rule(r, x0, x1, top - 0.003, z)
        top -= 0.006
    foot = -h / 2 + 0.012
    if source:
        src = wrap(source, 0.0075, x1 - x0)
        foot += len(src) * 0.0105
        block(r, "", 0.0075, x1 - x0, 0.0, foot - 0.002, z, lines=src, m=mat("ink_gray"))
        rule(r, -0.022, 0.022, foot + 0.003, z, 0.0006)
        foot += 0.010
    s = size
    while True:
        lines = wrap(quote, s, x1 - x0 - 0.006)
        height = (len(lines) - 1) * s * 1.42 + s
        if height <= (top - foot) - 0.008 or s < 0.007:
            break
        s *= 0.95
    y = (top + foot) / 2 + height / 2
    p["lines"], p["bands"], _ = block(r, "", s, x1 - x0, 0.0, y, z, lines=lines, mark=marks, leading=1.42)
    if not marked:
        hidden(p["bands"])
    if stamp_text:
        p["stamp"] = hidden(stamp_on(r, stamp_text, 0.0, foot + 0.012, z + 0.0002, 0.019, -7.0))
    return p


def quote24(**kw):
    return quote_sheet(f"{LQ}Better in compression than tension{RQ}", f"THE CEO{AP}S VIEW, PER A FORMER DIRECTOR (NTSB)", w=0.23, h=0.13, size=0.0145, marks=False, paper="card", **kw)


def quote_dive(stamp_text=None, w=0.24, h=0.14, **kw):
    """Shots 5 beat, 97, 146, 147."""
    return quote_sheet(f"{LQ}Let{AP}s dive again and see what happens{RQ}", "NTSB MIR-25-36", w=w, h=h, size=0.0165,
                       marks=False, stamp_text=stamp_text, paper="card", **kw)


def inspection_report(**kw):
    return quote_sheet(f"{LQ}very visible signs of delamination and porosity{RQ}", "", "JANUARY 2018 \u00b7 INSPECTION OF HULL No. 1", marked=False, **kw)


def technician_quote(**kw):
    return quote_sheet(f"{LQ}You can{AP}t just change the title of a person when you{AP}re receiving compensation{RQ}", marked=False, **kw)


def ntsb_quote(**kw):
    return quote_sheet(f"{LQ}OceanGate{AP}s intent to avoid safety oversight by assigning tasks to those paying to ride{RQ}", "", "NTSB \u00b7 MIR-25-36", marked=False, **kw)


def guidance_sheet(**kw):
    return quote_sheet("Operators must have rescue resources ready", "(paraphrased)", "GUIDANCE", marked=False, size=0.0145, **kw)


def cause_sheet(name="cause"):
    """132: the probable cause; 133: two fields under it."""
    w, h = 0.25, 0.21
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    T(r, "PROBABLE CAUSE", 0.0125, x0, h / 2 - 0.022, z, align="LEFT")
    rule(r, x0, x1, h / 2 - 0.028, z)
    p["lines"], p["bands"], y = block(r, "", 0.0112, x1 - x0, 0.0, h / 2 - 0.040, z, lines=[f"{LQ}OceanGate{AP}s inadequate", f"engineering process{RQ}"], mark=True, leading=1.45)
    hidden(p["bands"])
    T(r, "NTSB MIR-25-36", 0.0075, x1, y - 0.014, z, mat("ink_gray"), align="RIGHT")
    y -= 0.032
    p["fields"], p["values"] = [], []
    for label in ("ACTUAL STRENGTH:", "DURABILITY:"):
        T(r, label, 0.0085, x0, y, z, align="LEFT")
        p["fields"].append(box_frame(r, 0.0, y - 0.015, x1 - x0, 0.020, z))
        p["values"].append(hidden(T(r, "NOT ESTABLISHED", 0.012, 0.0, y - 0.0193, z + 0.0001, mat("ink_red"))))
        y -= 0.040
    return p


# ----------------------------------------------------------------------------- badge, report, letter, forms


def badge(title, header="STAFF", name="badge"):
    """A landscape ID card with a lanyard. The photo place is a blank gray rectangle: no face, no figure, no name."""
    w, h = 0.156, 0.100
    p = P(root=emp(name))
    r = p.root
    p["card"] = dp.plate(name + "_card", dp.rounded(w, h, 0.006), 0.0012, mat("card"), r)
    z = 0.0012
    Ink().rect(-w / 2 + 0.005, h / 2 - 0.022, w / 2 - 0.005, h / 2 - 0.006).build("head", mat("navy"), r, z + Z_PRINT * 0.5)
    T(r, header, 0.0095, 0.0, h / 2 - 0.0175, z, mat("ink_white"), spacing=1.1)
    Ink().rect(-w / 2 + 0.008, -0.034, -w / 2 + 0.042, 0.014).build("photo", col_mat("photo_gray", (0.30, 0.31, 0.32)), r, z + Z_PRINT)
    words = title.split()
    s = 0.0122
    lines = wrap(title, s, 0.098)
    if len(lines) == 1:
        s = 0.0134
        lines = wrap(title, s, 0.098)
    y = -0.008 + (len(lines) - 1) * s * 0.72
    for ln in lines:
        T(r, ln, s, -w / 2 + 0.050, y - s * 0.36, z, align="LEFT", max_w=0.098)
        y -= s * 1.3
    bars = Ink().rect(-w / 2 + 0.050, -0.040, -w / 2 + 0.110, -0.037)
    bars.build("bars", mat("ink_light"), r, z + Z_PRINT)
    Ink().rect(-0.008, h / 2 - 0.0045, 0.008, h / 2 - 0.0015).build("slot", mat("black"), r, z + Z_PRINT)
    slab(name + "_clip", 0.012, 0.022, 0.0016, mat("steel"), r, 0, h / 2 + 0.007, 0.0012, bevel=0.0005)
    strap = col_mat("strap", (0.020, 0.045, 0.12))
    for sx in (-1, 1):
        pts = [(0, h / 2 + 0.018, 0.0022), (sx * 0.012, h / 2 + 0.040, 0.0028), (sx * 0.034, h / 2 + 0.058, 0.0028), (sx * 0.020, h / 2 + 0.082, 0.0028), (0, h / 2 + 0.088, 0.0028)]
        dp.tube(name + "_strap", pts, 0.0024, strap, r)
    p["size"] = (w, h)
    p["title"] = title
    return p


def ntsb_report(open_deg=0.0, inner_heading="", name="ntsb"):
    """A bound report: plain type only. The cover hinges on its left edge."""
    w, h, t = 0.216, 0.279, 0.007
    p = P(root=emp(name))
    r = p.root
    p["pages"] = slab(name + "_pages", w - 0.004, h - 0.004, t, mat("paper"), r)
    p["inner"] = emp(name + "_inner", r, (0, 0, t))
    ink = Ink()
    top = h / 2 - 0.03
    if inner_heading:
        T(p["inner"], inner_heading, 0.011, -w / 2 + 0.02, top - 0.006, 0.0, align="LEFT", max_w=w - 0.04)
        top -= 0.018
    bars_text(p["inner"], -w / 2 + 0.02, w / 2 - 0.02, top, -h / 2 + 0.02, 0.0, seed=25)
    hinge = emp(name + "_hinge", r, (-w / 2, 0, t + 0.0012), (0, -math.radians(open_deg), 0))
    p["hinge"] = hinge
    slab(name + "_cover", w, h, T_CARD, mat("ivory"), hinge, w / 2)
    z = T_CARD
    slab(name + "_binding", 0.014, h, 0.0008, mat("navy"), hinge, 0.007, 0, z - 0.0003)
    Ink().rect(0.030, h / 2 - 0.040, w - 0.022, h / 2 - 0.032).build("band", mat("navy"), hinge, z + Z_PRINT)
    T(hinge, "NTSB", 0.052, 0.030, h / 2 - 0.100, z, align="LEFT", spacing=1.04)
    T(hinge, "MIR-25-36", 0.027, 0.031, h / 2 - 0.138, z, align="LEFT")
    ink.rect(0.031, -h / 2 + 0.040, 0.110, -h / 2 + 0.044).rect(0.031, -h / 2 + 0.030, 0.085, -h / 2 + 0.034)
    ink.build(name + "_print", mat("ink_gray"), hinge, z + Z_PRINT)
    p["open_to"] = 179.0
    p["top"] = t + 0.0012 + T_CARD
    p["size"] = (w, h)
    return p


def signed_letter(rows=4, cols=3, name="letter"):
    """A page with no letterhead: date, body, the key line, and rows of signature lines with scribbles (no names)."""
    w, h = 0.216, 0.279
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.018
    y = h / 2 - 0.024
    p["date"] = T(r, "FEBRUARY 2018", 0.0105, x0, y, z, align="LEFT")
    bars_text(r, x0, x1, y - 0.010, y - 0.030, z, seed=40)
    p["concern"] = T(r, f"{LQ}unanimous concern{RQ}", 0.0135, x0, y - 0.047, z, align="LEFT")
    bars_text(r, x0, x1, y - 0.055, y - 0.078, z, seed=41)
    p["lines"], p["bands"], yb = block(r, "", 0.0118, x1 - x0, 0.0, y - 0.085, z, lines=[f"{LQ}\u2026from minor to catastrophic{RQ}"], mark=True)
    hidden(p["bands"])
    bars_text(r, x0, x1, yb - 0.008, yb - 0.030, z, seed=42)
    rnd = random.Random(2018)
    top, bot = yb - 0.044, -h / 2 + 0.016
    cw, rh = (x1 - x0) / cols, (top - bot) / max(1, rows - 1) if rows > 1 else 0
    p["signatures"] = []
    lines_ink = Ink()
    for i in range(rows):
        yy = top - rh * i
        for j in range(cols):
            a = x0 + cw * j
            lines_ink.rect(a + 0.003, yy, a + cw - 0.006, yy + 0.0006)
            n, L = 80, (cw - 0.016) * rnd.uniform(0.7, 1.0)
            f1, f2, ph = rnd.uniform(2.5, 4.5), rnd.uniform(5.0, 8.0), rnd.uniform(0, 6)
            pts = []
            for k in range(n + 1):
                u = k / n
                pts.append((a + 0.006 + L * u + 0.004 * math.sin(u * f2 * 6.28 + ph),
                            yy + 0.0055 + 0.0042 * math.sin(u * f1 * 6.28 + ph) * (1 - 0.6 * u) + 0.0022 * math.sin(u * f2 * 6.28)))
            p["signatures"].append(line(r, pts, 0.0004, mat("ink_blue"), z, name + "_sig"))
    lines_ink.build(name + "_sig_lines", mat("ink"), r, z + Z_PRINT)
    return p


def signoff_form(name="signoff"):
    w, h = 0.23, 0.17
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    T(r, "2019 TITANIC TRIP", 0.0165, x0, h / 2 - 0.028, z, align="LEFT")
    rule(r, x0, x1, h / 2 - 0.035, z, 0.0012)
    bars_text(r, x0, x1, h / 2 - 0.050, -0.004, z, seed=47)
    y = -h / 2 + 0.038
    rule(r, x0, x1, y, z, 0.0010)
    T(r, "X", 0.012, x0 + 0.004, y + 0.004, z, align="LEFT")
    T(r, "SIGN-OFF", 0.0095, x0, y - 0.014, z, align="LEFT")
    p["line_at"] = (0.0, y)
    p["stamp"] = hidden(stamp_on(r, "NO SIGN-OFF", 0.012, y + 0.016, z, 0.018, -7.0))
    return p


def registration_checklist(name="reg"):
    w, h = 0.26, 0.17
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    p["boxes"], p["values"], p["labels"] = [], [], []
    for i, label in enumerate(("REGISTERED IN A STATE", "DOCUMENTED", "INSPECTED BY ANY COUNTRY")):
        y = h / 2 - 0.042 - i * 0.043
        p["boxes"].append(box_frame(r, x0 + 0.009, y, 0.018, 0.018, z, 0.0012))
        p["labels"].append(T(r, label, 0.0105, x0 + 0.026, y - 0.0038, z, align="LEFT", max_w=0.170))
        p["values"].append(hidden(T(r, "NO", 0.0165, x1, y - 0.0058, z, mat("ink_red"), align="RIGHT")))
    return p


def goal_card(name="goal"):
    w, h = 0.23, 0.15
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.016
    T(r, "DESIGN GOAL", 0.0115, x0, h / 2 - 0.023, z, mat("ink_gray"), align="LEFT", spacing=1.1)
    rule(r, x0, x1, h / 2 - 0.031, z, 0.0012)
    p["lines"], p["ticks"] = [], []
    for i, txt in enumerate(("GOAL: 6,000 m", "SAFETY FACTOR 2.25", "10,000 DIVES")):
        y = h / 2 - 0.056 - i * 0.031
        p["lines"].append(T(r, txt, 0.0142, x0 + 0.020, y - 0.0051, z, align="LEFT", max_w=x1 - x0 - 0.022))
        box_frame(r, x0 + 0.006, y, 0.012, 0.012, z)
        p["ticks"].append(hidden(tick(r, x0 + 0.0065, y + 0.001, z, 0.016)))
    bx0, bx1, _, _ = dp.text_box(p["lines"][1])
    cx = x0 + 0.020 + (bx0 + bx1) / 2
    p["ring"] = hidden(ring(r, cx, h / 2 - 0.0872, z, (bx1 - bx0) / 2 + 0.008, 0.0145))
    return p


def factor_tag(text="SAFETY FACTOR 2.25", name="factor_tag"):
    w, h = 0.112, 0.036
    p = sheet(name, w, h, "amber", T_CARD)
    r, z = p.root, T_CARD
    T(r, text, 0.0085, 0.006, -0.0032, z, max_w=w - 0.024)
    p["pin"] = dp.pushpin(name + "_pin", r, -w / 2 + 0.008, 0.0, z, scale=1.0)
    return p


def factor_bars(name="bars"):
    """63: two bars to scale, 2.25 and about 1.1."""
    w, h = 0.30, 0.17
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    x0 = -w / 2 + 0.018
    full = 0.262
    T(r, "DESIGN GOAL: 2.25", 0.0115, x0, h / 2 - 0.024, z, align="LEFT")
    a = band(r, x0, x0 + full, h / 2 - 0.058, h / 2 - 0.032, z, mat("navy"), "goal_bar")
    T(r, "DEMONSTRATED: ABOUT 1.1", 0.0115, x0, h / 2 - 0.085, z, align="LEFT")
    b = band(r, x0, x0 + full * 1.1 / 2.25, h / 2 - 0.119, h / 2 - 0.093, z, mat("ink_red"), "tested_bar")
    T(r, "tested 4,200 m \u00b7 needed 3,840 m", 0.0095, x0, h / 2 - 0.138, z, mat("ink_gray"), align="LEFT")
    p["bars"] = [a, b]
    return p


def company_card(name="company"):
    w, h = 0.17, 0.10
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    T(r, "OCEANGATE", 0.021, 0.0, 0.004, z, spacing=1.08, max_w=w - 0.02)
    rule(r, -0.03, 0.03, -0.010, z)
    T(r, "Everett, Washington", 0.0105, 0.0, -0.028, z, mat("ink_gray"), font="regular")
    return p


def requirements_list(name="needs"):
    w, h = 0.21, 0.17
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    T(r, "OCEANGATE WANTED SOMETHING DIFFERENT", 0.0095, x0, h / 2 - 0.022, z, align="LEFT", max_w=x1 - x0)
    rule(r, x0, x1, h / 2 - 0.029, z, 0.0010)
    p["items"], p["ticks"] = [], []
    for i, big in enumerate(("5 PEOPLE", "LIGHT", "AFFORDABLE")):
        y = h / 2 - 0.057 - i * 0.038
        box_frame(r, x0 + 0.007, y, 0.014, 0.014, z)
        p["items"].append(T(r, big, 0.0155, x0 + 0.024, y - 0.0055, z, align="LEFT"))
        p["ticks"].append(hidden(tick(r, x0 + 0.0075, y + 0.001, z, 0.018)))
    return p


def inspection_clipboard(answer="HULL No. 1", name="inspect_clip"):
    """36 (hull No. 1) and 66 (answer=""): desk_props.clipboard."""
    return dp.clipboard("INSPECTION", answer, name=name)


# ----------------------------------------------------------------------------- books, tags, calendars


def rule_book(title, sub="", date="", color="navy", dusty=False, name="book"):
    """A closed hardback, 0.17 x 0.23 x 0.03, lying flat. The dusty one is older: faded, specked."""
    w, h, t = 0.17, 0.23, 0.030
    p = P(root=emp(name))
    r = p.root
    colors = {"navy": (0.020, 0.040, 0.105), "green": (0.022, 0.085, 0.060), "red": (0.14, 0.022, 0.018), "tan": (0.36, 0.27, 0.16)}
    base = colors.get(color, color if isinstance(color, tuple) else colors["navy"])
    cover = dp.mat_mottled(name + "_cloth", base, rough=0.75, scale=1400.0 if not dusty else 60.0, contrast=0.12 if not dusty else 0.30, bump=0.08)
    slab(name + "_back", w, h, 0.004, cover, r, bevel=0.0008)
    slab(name + "_block", w - 0.008, h - 0.008, t - 0.008, mat("paper"), r, 0.002, 0, 0.004)
    slab(name + "_front", w, h, 0.004, cover, r, 0, 0, t - 0.004, bevel=0.0008)
    slab(name + "_spine", 0.007, h, t, cover, r, -w / 2 + 0.0035, 0, 0, bevel=0.0015)
    z = t
    lw, lh = w - 0.036, 0.135 if date else 0.11
    ly = 0.018
    slab(name + "_label", lw, lh, 0.0002, mat("ivory"), r, 0.004, ly, z)
    zz = z + 0.0002
    box_frame(r, 0.004, ly, lw - 0.008, lh - 0.008, zz, 0.0006)
    lines = wrap(title, 0.0125, lw - 0.018)
    y = ly + lh / 2 - 0.014
    _, _, yb = block(r, "", 0.0125, lw - 0.016, 0.004, y, zz, lines=lines)
    if sub:
        block(r, sub, 0.0085, lw - 0.018, 0.004, yb - 0.010, zz, m=mat("ink_gray"))
    if date:
        p["date"] = T(r, date, 0.022, 0.004, ly - lh / 2 + 0.010, zz)
    if dusty:
        rnd = random.Random(93)
        specks = Ink()
        for _ in range(600):
            x, y = rnd.uniform(-w / 2 + 0.008, w / 2 - 0.004), rnd.uniform(-h / 2 + 0.004, h / 2 - 0.004)
            if abs(x - 0.004) > lw / 2 or abs(y - ly) > lh / 2:
                specks.disc(x, y, rnd.uniform(0.00025, 0.0008), 6)
        specks.build(name + "_dust", col_mat("dust", (0.42, 0.39, 0.33)), r, zz + Z_PEN)
    p["top"] = zz
    p["size"] = (w, h)
    return p


def price_tag(text="$$$", name="price"):
    w, h = 0.076, 0.040
    p = P(root=emp(name))
    r = p.root
    outline = [(-w / 2 + 0.012, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2 + 0.012, h / 2), (-w / 2, 0)]
    dp.plate(name, outline, T_CARD, mat("manila"), r)
    z = T_CARD
    Ink().disc(-w / 2 + 0.010, 0, 0.003).build("hole", mat("black"), r, z + Z_PRINT)
    T(r, text, 0.017, 0.006, -0.0062, z, max_w=w - 0.026)
    ex = -w / 2 + 0.010
    pts = [(ex, 0, 0.0012), (ex - 0.016, 0.010, 0.0014), (ex - 0.040, 0.018, 0.0012), (ex - 0.055, 0.004, 0.0012), (ex - 0.038, -0.008, 0.0012), (ex - 0.012, -0.004, 0.0014), (ex, 0, 0.0012)]
    p["string"] = dp.tube(name + "_string", pts, 0.0007, mat("twine"), r)
    p["size"] = (w, h)
    return p


def quote_tag(text, name="qtag"):
    s = 0.0125
    w = measure(text, s) + 0.026
    h = 0.036
    p = sheet(name, w, h, "card", T_CARD)
    box_frame(p.root, 0, 0, w - 0.006, h - 0.006, T_CARD, 0.0007)
    p["text"] = T(p.root, text, s, 0.0, -0.0045, T_CARD)
    return p


def cross_card(label="CLASSING", name="cross"):
    """A card with one checkbox; p["cross"] is the two pen strokes (hidden)."""
    w, h = 0.13, 0.062
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    x = -w / 2 + 0.026
    box_frame(r, x, 0, 0.026, 0.026, z, 0.0012)
    T(r, label, 0.013, x + 0.022, -0.0047, z, align="LEFT", max_w=w - 0.058)
    p["cross"] = [hidden(line(r, [(x - 0.011, -0.011), (x + 0.012, 0.012)], 0.0013, mat("ink_red"), z, "x1")),
                  hidden(line(r, [(x - 0.011, 0.012), (x + 0.012, -0.011)], 0.0013, mat("ink_red"), z + 0.0001, "x2"))]
    return p


def month_page(month="JANUARY", year=2018, marks=(19, 23), note="4 DAYS LATER: FIRED", name="month"):
    """A desk calendar page. p["rings"][day] draw on; p["note"] is hidden."""
    w, h = 0.23, 0.23
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.010, w / 2 - 0.010
    Ink().rect(-w / 2, h / 2 - 0.030, w / 2, h / 2).build("top", mat("navy"), r, z + Z_PRINT)
    T(r, f"{month} {year}", 0.016, 0.0, h / 2 - 0.021, z + 0.0001, mat("ink_white"))
    mi, fw, nd = dp.month_facts(month, year)
    cw = (x1 - x0) / 7
    gy1, gy0 = h / 2 - 0.042, -h / 2 + (0.036 if note else 0.010)
    rows = (fw + nd + 6) // 7
    rh = (gy1 - gy0) / rows
    for k, d in enumerate("SMTWTFS"):
        T(r, d, 0.0075, x0 + cw * (k + 0.5), gy1 + 0.003, z, mat("ink_gray"))
    ink = Ink()
    for k in range(rows + 1):
        ink.rect(x0, gy0 + rh * k - 0.0002, x1, gy0 + rh * k + 0.0002)
    ink.build("grid", mat("ink_light"), r, z + Z_PRINT)
    p["rings"] = {}
    for d in range(1, nd + 1):
        k = fw + d - 1
        x, y = x0 + cw * (k % 7 + 0.5), gy1 - rh * (k // 7 + 0.5)
        T(r, str(d), 0.0115, x, y, z)
        if d in marks:
            p["rings"][d] = hidden(ring(r, x, y + 0.0042, z, cw * 0.44, rh * 0.36, seed=d))
    if note:
        p["note"] = hidden(T(r, note, 0.012, 0.0, -h / 2 + 0.014, z, mat("ink_red"), max_w=x1 - x0))
    return p


def month_strip(start=(7, 2022), n=12, name="months"):
    cw, h = 0.042, 0.066
    w = cw * n + 0.02
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    p["cells"] = []
    m, y = start
    for i in range(n):
        x = -w / 2 + 0.01 + cw * (i + 0.5)
        box_frame(r, x, 0, cw - 0.004, h - 0.012, z, 0.0006)
        t = T(r, dp.MONTHS[m - 1][:3], 0.0125, x, 0.004, z)
        T(r, str(y), 0.009, x, -0.016, z, mat("ink_gray"))
        p["cells"].append((x, t))
        m, y = (1, y + 1) if m == 12 else (m + 1, y)
    return p


def trip_page(year="2019", name="trip"):
    w, h = 0.19, 0.17
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    Ink().rect(-w / 2, h / 2 - 0.042, w / 2, h / 2).build("top", mat("navy"), r, z + Z_PRINT)
    T(r, year, 0.028, 0.0, h / 2 - 0.031, z + 0.0001, mat("ink_white"))
    T(r, "TITANIC TRIP", 0.0165, 0.0, h / 2 - 0.066, z)
    for i in range(4):
        for j in range(7):
            box_frame(r, -0.069 + j * 0.023, -0.006 - i * 0.019, 0.019, 0.015, z, 0.0005, mat("ink_gray"))
    p["stamp"] = hidden(stamp_on(r, "CANCELED", 0.0, -0.032, z, 0.027, -11.0))
    return p


def hull_record(name="hull_record"):
    w, h = 0.19, 0.13
    p = sheet(name, w, h, "manila", T_CARD)
    r, z = p.root, T_CARD
    T(r, "HULL No. 1", 0.019, 0.0, h / 2 - 0.028, z)
    rule(r, -w / 2 + 0.012, w / 2 - 0.012, h / 2 - 0.037, z)
    ink = Ink()
    # an outline of the whole hull: a cylinder with a dome at each end
    L, R, y = 0.070, 0.022, -0.008
    ink.poly([(-L / 2, y - R), (L / 2, y - R)], 0.0012).poly([(-L / 2, y + R), (L / 2, y + R)], 0.0012)
    ink.circle(L / 2, y, R, 0.0012, a0=-90, a1=90).circle(-L / 2, y, R, 0.0012, a0=90, a1=270)
    ink.rect(-L / 2 - 0.001, y - R, -L / 2 + 0.001, y + R).rect(L / 2 - 0.001, y - R, L / 2 + 0.001, y + R)
    ink.build("hull", mat("navy"), r, z + Z_PRINT)
    bars_text(r, -w / 2 + 0.014, w / 2 - 0.014, -0.038, -h / 2 + 0.006, z, seed=48)
    p["stamp"] = hidden(stamp_on(r, "SCRAPPED", 0.004, -0.008, z, 0.026, -9.0))
    return p


def check_card(name="check"):
    w, h = 0.23, 0.13
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    T(r, "THAT PART WORKED. ONCE.", 0.0125, 0.0, h / 2 - 0.023, z, max_w=w - 0.02)
    box_frame(r, -0.020, -0.012, 0.130, 0.052, z, 0.0012)
    T(r, "SYSTEM", 0.017, -0.038, -0.018, z)
    p["tick"] = hidden(tick(r, 0.022, -0.013, z, 0.030, mat("ink_green")))
    p["once"] = hidden(T(r, "\u00d71", 0.026, 0.074, -0.022, z, mat("ink_blue")))
    return p


# ----------------------------------------------------------------------------- flip cards


def flip_card(front, back, w=0.19, h=0.12, size=0.017, name="flip"):
    """A card with words on both faces. p["flip"] turns it over (key_flip)."""
    p = P(root=emp(name))
    t = 0.0008
    f = emp(name + "_flip", p.root, (0, 0, t / 2))
    slab(name, w, h, t, mat("card"), f, z=-t / 2)
    b = emp(name + "_backside", f, (0, 0, 0), (0, math.pi, 0))
    for parent, txt, key in ((f, front, "front"), (b, back, "back")):
        z = t / 2
        box_frame(parent, 0, 0, w - 0.012, h - 0.012, z, 0.0007)
        lines = wrap(txt, size, w - 0.028)
        height = (len(lines) - 1) * size * 1.35 + size * 0.72
        p[key], _, _ = block(parent, "", size, w - 0.028, 0.0, height / 2, z, lines=lines)
    p["flip"] = f
    p["size"] = (w, h)
    return p


def method_card():
    return flip_card("NEW METHOD", "A NEW METHOD, TO STOP THE WRINKLES", w=0.21, h=0.12, size=0.016, name="method")


def mini_doc(year, kind, name="doc"):
    """9: a small document: the year on the front, REPORT / LETTER / DATA FILE on the back."""
    w, h = 0.084, 0.108
    p = P(root=emp(f"{name}_{year}"))
    t = 0.0006
    f = emp(name + "_flip", p.root, (0, 0, t / 2))
    slab(name, w, h, t, mat("paper"), f, z=-t / 2)
    b = emp(name + "_backside", f, (0, 0, 0), (0, math.pi, 0))
    z = t / 2
    p["front"] = T(f, str(year), 0.022, 0.0, h / 2 - 0.028, z)
    bars_text(f, -w / 2 + 0.010, w / 2 - 0.010, h / 2 - 0.040, -h / 2 + 0.008, z, seed=int(year))
    T(b, str(year), 0.0135, 0.0, h / 2 - 0.020, z, mat("ink_gray"))
    lines = str(kind).split()
    y = h / 2 - 0.040
    for ln in lines:
        p["back"] = T(b, ln, 0.0165, 0.0, y, z, max_w=w - 0.012)
        y -= 0.020
    ink = Ink()
    if kind == "DATA FILE":
        ink.poly([(-0.028, -0.038), (-0.012, -0.034), (-0.004, -0.036), (0.004, -0.018), (0.028, -0.014)], 0.0012)
        ink.rect(-0.030, -0.042, 0.030, -0.0412).rect(-0.030, -0.042, -0.0292, -0.010)
    elif kind == "LETTER":
        ink.frame(-0.024, -0.042, 0.024, -0.012, 0.0012).poly([(-0.024, -0.012), (0.0, -0.028), (0.024, -0.012)], 0.0012)
    else:
        for i in range(5):
            ink.rect(-0.028, -0.014 - i * 0.007, 0.028 - 0.012 * (i == 4), -0.0118 - i * 0.007)
    ink.build(name + "_icon", mat("navy"), b, z + Z_PRINT)
    p["flip"] = f
    p["size"] = (w, h)
    return p


# ----------------------------------------------------------------------------- shots 65-72


def rule_card(name="rulecard"):
    w, h = 0.27, 0.17
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    T(r, "THE PAPERWORK", 0.0135, 0.0, h / 2 - 0.023, z, spacing=1.08)
    rule(r, -w / 2 + 0.014, w / 2 - 0.014, h / 2 - 0.031, z, 0.0010)
    y = 0.012
    sub = emp("sub_token", r, (-0.078, y, 0))
    ink = Ink()
    ink.polys.append([(x, yy) for x, yy in dp.rounded(0.062, 0.028, 0.0135, 8)])
    ink.rect(-0.010, 0.013, 0.008, 0.023).rect(-0.040, -0.008, -0.029, 0.008)
    ink.rect(-0.026, -0.022, 0.026, -0.019).rect(-0.018, -0.019, -0.015, -0.013).rect(0.015, -0.019, 0.018, -0.013)
    ink.build("sub", mat("navy"), sub, z + Z_PRINT)
    Ink().disc(0.016, 0.000, 0.0065).build("port", mat("ink_white"), sub, z + Z_PRINT * 2)
    plus = T(r, "+", 0.022, -0.029, y - 0.008, z)
    tk = emp("ticket", r, (0.022, y, 0))
    slab("ticket_card", 0.058, 0.032, 0.0003, mat("amber"), tk, z=z)
    box_frame(tk, 0, 0, 0.050, 0.024, z + 0.0003, 0.0006)
    T(tk, "1", 0.020, 0.0, -0.0072, z + 0.0003)
    eq = T(r, "=", 0.026, 0.074, y - 0.009, z)
    res = emp("result", r)
    T(res, "SMALL PASSENGER VESSEL", 0.0160, 0.0, -0.036, z, max_w=w - 0.03)
    T(r, "U.S. LAW: ONE PAYING PASSENGER = A PASSENGER VESSEL", 0.0098, 0.0, -h / 2 + 0.016, z, max_w=w - 0.024)
    p["parts"] = [sub, plus, tk, eq, res]
    return p


def web_page(old_line="", new_line="EXPERIMENTAL SUBMERSIBLE", name="web"):
    """A printout of a plain web page. The old product line is gray bars unless given; p["strike"] crosses it out
    and p["typing"] retypes the new one (key_type)."""
    w, h = 0.27, 0.19
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.014, w / 2 - 0.014
    Ink().rect(-w / 2, h / 2 - 0.024, w / 2, h / 2).build("chrome", col_mat("chrome", (0.34, 0.36, 0.39)), r, z + Z_PRINT * 0.5)
    ink = Ink()
    for i in range(3):
        ink.disc(x0 + i * 0.009, h / 2 - 0.012, 0.0029)
    ink.build("dots", mat("ink_white"), r, z + Z_PRINT * 1.5)
    slab("addr", 0.19, 0.013, 0.00004, mat("paper"), r, 0.030, h / 2 - 0.012, z + Z_PRINT * 0.6)
    Ink().rect(x0, h / 2 - 0.050, x0 + 0.090, h / 2 - 0.040).build("sitename", mat("navy"), r, z + Z_PRINT)
    rule(r, x0, x1, h / 2 - 0.056, z, 0.0006)
    y = 0.014
    if old_line:
        T(r, old_line, 0.014, x0, y, z, mat("ink_gray"), align="LEFT", max_w=x1 - x0)
    else:
        Ink().rect(x0, y, x0 + 0.075, y + 0.008).rect(x0 + 0.082, y, x0 + 0.160, y + 0.008).build("old", mat("ink_gray"), r, z + Z_PRINT)
    p["strike"] = hidden(line(r, [(x0 - 0.004, y + 0.003), (x0 + 0.166, y + 0.006)], 0.0012, mat("ink_red"), z))
    s = 0.0150
    full = measure(new_line, s)
    s = min(s, s * (x1 - x0 - 0.004) / full)
    p["typing"] = []
    for i in range(1, len(new_line) + 1):
        o = T(r, new_line[:i], s, x0, -0.020, z, align="LEFT")
        if i < len(new_line):
            hidden(o)
        p["typing"].append(o)
    p["new"] = p["typing"][-1]
    bars_text(r, x0, x1, -0.034, -h / 2 + 0.008, z, seed=69)
    return p


def card_file(categories=("PASSENGER VESSEL", "CARGO VESSEL", "RESEARCH VESSEL", "FISHING VESSEL"), name="cardfile"):
    """An open index box, standing on the desk: tabbed category cards, and an empty slot at the back where an
    EXPERIMENTAL tab would be."""
    w, d, hh = 0.19, 0.15, 0.060
    p = P(root=emp(name))
    r = p.root
    wood = col_mat("box_gray", (0.16, 0.18, 0.21))
    slab(name + "_floor", w, d, 0.004, wood, r)
    for sx in (-1, 1):
        slab(name + "_side", 0.005, d, hh, wood, r, sx * (w / 2 - 0.0025), 0, 0, bevel=0.001)
    slab(name + "_front", w, 0.005, hh * 0.55, wood, r, 0, -d / 2 + 0.0025, 0, bevel=0.001)
    slab(name + "_backw", w, 0.005, hh, wood, r, 0, d / 2 - 0.0025, 0, bevel=0.001)
    p["tabs"] = []
    n = len(categories)
    for i, label in enumerate(categories):
        e = emp(f"{name}_card_{i}", r, (0, -d / 2 + 0.022 + i * 0.026, 0.005), (math.radians(78), 0, 0))
        ch = 0.066 + i * 0.015
        slab("cardbody", w - 0.018, ch, T_CARD, mat("manila"), e, 0, ch / 2, 0)
        tx = -0.022 if i % 2 == 0 else 0.022
        slab("tabb", 0.126, 0.018, T_CARD, mat("card"), e, tx, ch + 0.008, 0)
        T(e, label, 0.0098, tx, ch + 0.0045, T_CARD, max_w=0.116)
        p["tabs"].append(e)
    e = emp(name + "_gap", r, (0, -d / 2 + 0.022 + n * 0.026, 0.005), (math.radians(78), 0, 0))
    ch = 0.066 + n * 0.015
    box_frame(e, 0, ch / 2, w - 0.018, ch, 0.0, 0.0009, mat("ink_red"), dashed=True)        # the card that is not there
    box_frame(e, -0.022 if n % 2 == 0 else 0.022, ch + 0.009, 0.126, 0.018, 0.0, 0.0009, mat("ink_red"), dashed=True)
    p["gap"] = e
    p["size"] = (w, d)
    return p


def stamp_tool(label="EXPERIMENTAL", name="stamptool"):
    """A rubber stamp with a wooden knob, and its ink pad beside it. p["ghost"] is the dashed outline it leaves
    behind when it fades (key_fade(p["fade"], ...), key_show(p["ghost"], ...))."""
    p = P(root=emp(name))
    r = p.root
    tool = emp(name + "_tool", r, (0, 0, 0))
    wood = dp.mat_wood(name + "_wood", (0.30, 0.15, 0.06), (0.12, 0.055, 0.022), scale=3.0)
    bw = 0.135
    slab(name + "_rubber", bw, 0.054, 0.008, col_mat("rubber_red", (0.22, 0.015, 0.012), rough=0.6), tool)
    slab(name + "_block", bw + 0.006, 0.064, 0.024, wood, tool, 0, 0, 0.008, bevel=0.003)
    slab(name + "_labelc", bw - 0.008, 0.028, 0.0003, mat("ivory"), tool, 0, -0.015, 0.032)
    T(tool, label, 0.0145, 0.0, -0.0202, 0.0323, mat("ink_red"), max_w=bw - 0.014)
    knob = dp.vlathe(name + "_knob", [(0.032, 0.0), (0.032, 0.013), (0.042, 0.008), (0.056, 0.009), (0.066, 0.017), (0.080, 0.016), (0.086, 0.008), (0.087, 0.0)], 32, [wood], parent=tool, loc=(0, 0, 0))
    knob.location = (0, 0.016, 0)
    pad = emp(name + "_pad", r, (0.175, 0.0, 0))
    slab(name + "_padbox", 0.12, 0.074, 0.014, mat("matte_black"), pad, bevel=0.002)
    slab(name + "_felt", 0.104, 0.058, 0.002, col_mat("inkfelt", (0.20, 0.010, 0.008), rough=0.55), pad, 0, 0, 0.014)
    ghost = emp(name + "_ghost", r, (0, 0, 0))
    box_frame(ghost, 0, 0, bw + 0.012, 0.050, 0.0004, 0.0016, mat("ink_red"), dashed=True)
    T(ghost, label, 0.0145, 0.0, -0.0052, 0.0004, col_mat("ghost_red", (0.60, 0.30, 0.28)), max_w=bw - 0.014)
    hidden(ghost)
    # its own copies of the materials, so fading this stamp fades nothing else
    socks, copies = [], {}
    for o in [tool] + list(tool.children_recursive):
        if o.type not in ("MESH", "FONT"):
            continue
        for slot in o.material_slots:
            src = slot.material
            if src not in copies.values():
                if src.name not in copies:
                    copies[src.name] = src.copy()
                    b = next(n for n in copies[src.name].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    socks.append(b.inputs["Alpha"])
                slot.material = copies[src.name]
    p["tool"], p["pad"], p["ghost"], p["fade"] = tool, pad, ghost, socks
    p["size"] = (bw, 0.05)
    return p


def _chair(parent, x, y, z, s=1.0):
    e = emp("chair", parent, (x, y, z))
    body = col_mat("chair", (0.045, 0.075, 0.13), rough=0.55)
    seat, leg = 0.034 * s, 0.004 * s
    for sx in (-1, 1):
        for sy in (-1, 1):
            slab("leg", leg, leg, 0.022 * s, mat("alu"), e, sx * (seat / 2 - leg), sy * (seat / 2 - leg), 0)
    slab("seatp", seat, seat, 0.007 * s, body, e, 0, 0, 0.022 * s, bevel=0.0015)
    slab("backp", seat, 0.007 * s, 0.038 * s, body, e, 0, seat / 2 - 0.0035 * s, 0.028 * s, bevel=0.002)
    return e


def seat_row(label="PASSENGER", new="MISSION SPECIALISTS", name="seats"):
    """71: five empty chairs on a card strip; the label in front is struck through and a new one drops on."""
    p = P(root=emp(name))
    r = p.root
    w = 0.30
    slab(name + "_base", w, 0.062, T_CARD, mat("card"), r)
    p["seats"] = [_chair(r, -0.112 + i * 0.056, 0.0, T_CARD) for i in range(5)]
    old = emp(name + "_old", r, (0, -0.062, 0))
    slab("oldc", 0.20, 0.038, T_CARD, mat("card"), old)
    T(old, f"{LQ}{label}{RQ}", 0.019, 0.0, -0.0068, T_CARD, max_w=0.185)
    p["old"] = old
    p["strike"] = hidden(line(old, [(-0.090, -0.003), (0.090, 0.004)], 0.0016, mat("ink_red"), T_CARD))
    nw = emp(name + "_new", r, (0.006, -0.064, 0.0048), (0, 0, math.radians(-3)))
    slab("newc", 0.245, 0.040, T_CARD, mat("amber"), nw)
    T(nw, f"{LQ}{new}{RQ}", 0.0175, 0.0, -0.0063, T_CARD, max_w=0.230)
    p["new"] = hidden(nw)
    p["size"] = (w, 0.14)
    return p


def task_list(name="tasks"):
    w, h = 0.23, 0.14
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    T(r, "TASKS", 0.0135, x0, h / 2 - 0.022, z, align="LEFT", max_w=x1 - x0)
    rule(r, x0, x1, h / 2 - 0.030, z, 0.0010)
    p["ticks"], p["items"] = [], []
    for i, txt in enumerate(("CLEANING", "CHARGING BATTERIES")):
        y = h / 2 - 0.060 - i * 0.040
        box_frame(r, x0 + 0.008, y, 0.016, 0.016, z, 0.0010)
        p["items"].append(T(r, txt, 0.0135, x0 + 0.026, y - 0.0048, z, align="LEFT", max_w=x1 - x0 - 0.028))
        p["ticks"].append(hidden(tick(r, x0 + 0.0085, y + 0.001, z, 0.021)))
    return p


# ----------------------------------------------------------------------------- the last dive


def comms_log(name="log"):
    w, h = 0.24, 0.23
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    T(r, "FIRST ASSUMED:", 0.0125, x0, h / 2 - 0.026, z, align="LEFT")
    T(r, "A COMMUNICATIONS PROBLEM", 0.0125, x0, h / 2 - 0.043, z, align="LEFT", max_w=x1 - x0 - 0.028)
    rule(r, x0, x1, h / 2 - 0.052, z, 0.0012)
    pts = [(x1 - 0.018, h / 2 - 0.022), (x1 - 0.013, h / 2 - 0.015), (x1 - 0.004, h / 2 - 0.016), (x1 - 0.002, h / 2 - 0.025), (x1 - 0.010, h / 2 - 0.032), (x1 - 0.011, h / 2 - 0.040)]
    p["q"] = hidden(line(r, pts, 0.0012, mat("ink_blue"), z, "q"))
    p["q_dot"] = hidden(Ink().disc(x1 - 0.011, h / 2 - 0.047, 0.0018).build("qdot", mat("ink_blue"), r, z + Z_PEN))
    ink = Ink()
    ys = h / 2 - 0.072
    p["heading2"] = hidden(T(r, "IT HAD HAPPENED BEFORE", 0.0105, x0, ys, z, mat("ink_blue"), align="LEFT"))
    p["dropouts"] = []
    rnd = random.Random(116)
    for i in range(3):
        y = ys - 0.020 - i * 0.019
        ink.rect(x0, y - 0.005, x1, y - 0.0045)
        e = emp(name + "_drop", r)
        d = Ink().words(x0, x0 + 0.070, y - 0.001, 0.0045, rnd)
        d.words(x0 + 0.104, x0 + 0.180, y - 0.001, 0.0045, rnd)
        for k in range(4):
            d.disc(x0 + 0.076 + k * 0.007, y + 0.0012, 0.0011, 8)
        d.build("drop", mat("ink_blue"), e, z + Z_PEN)
        p["dropouts"].append(hidden(e))
    y = -h / 2 + 0.050
    T(r, "EXPECTED AT THE SURFACE: ~3 p.m.", 0.0105, x0, y, z, align="LEFT", max_w=x1 - x0)
    ink.rect(x0, y - 0.028, x1, y - 0.027)
    ink.build("lines", mat("ink_gray"), r, z + Z_PRINT)
    return p


def plan_card(name="plan_card"):
    w, h = 0.28, 0.12
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    T(r, "THE PLAN", 0.012, -w / 2 + 0.016, h / 2 - 0.022, z, mat("ink_gray"), align="LEFT", spacing=1.1)
    a = emp("p0", r)
    box_frame(a, -0.064, -0.014, 0.122, 0.054, z, 0.0012)
    T(a, "NO CONTACT", 0.0138, -0.064, -0.009, z, max_w=0.112)
    T(a, "FOR 1 HOUR", 0.0138, -0.064, -0.030, z, max_w=0.112)
    ar = emp("p1", r)
    T(ar, "\u2192", 0.030, 0.014, -0.024, z)
    b = emp("p2", r)
    box_frame(b, 0.084, -0.014, 0.092, 0.054, z, 0.0012)
    T(b, "COME UP", 0.015, 0.084, -0.0195, z, max_w=0.082)
    p["parts"] = [a, ar, b]
    return p


def desk_clock(hour=3, minute=0, name="clock"):
    """A small analog clock leaning on its foot, face toward -Y. p["hour"] and p["minute"] turn (key_clock)."""
    R = 0.062
    p = P(root=emp(name))
    r = p.root
    face = emp(name + "_face", r, (0, 0, R + 0.012), (math.radians(78), 0, 0))
    body = e2f.lathe(name + "_case", [(-0.022, 0.0), (-0.022, R + 0.004), (-0.002, R + 0.008), (0.006, R + 0.006), (0.006, R), (0.000, R), (0.000, 0.0)], 72, dp.COL, [mat("matte_black")])
    body.parent = face
    body.rotation_euler = (0, -math.pi / 2, 0)
    Ink().disc(0, 0, R, 72).build("dial", mat("ivory"), face, 0.0004)
    z = 0.0004
    ink = Ink()
    for k in range(60):
        a = math.radians(6 * k)
        L, lw = (0.008, 0.0016) if k % 5 == 0 else (0.0035, 0.0007)
        ink.seg(((R - 0.004) * math.sin(a), (R - 0.004) * math.cos(a)), ((R - 0.004 - L) * math.sin(a), (R - 0.004 - L) * math.cos(a)), lw)
    ink.build("marks", mat("ink"), face, z + Z_PRINT)
    for k in range(1, 13):
        a = math.radians(30 * k)
        T(face, str(k), 0.012, (R - 0.021) * math.sin(a), (R - 0.021) * math.cos(a) - 0.0043, z)
    for key, L, lw, lift in (("hour", 0.032, 0.0048, 0.0008), ("minute", 0.050, 0.0030, 0.0016)):
        e = emp(name + "_" + key, face, (0, 0, z + lift))
        Ink().seg((0, -0.008), (0, L), lw).build(key + "_hand", mat("ink"), e, 0)
        p[key] = e
    Ink().disc(0, 0, 0.004).build("hub", mat("ink_red"), face, z + 0.0024)
    slab(name + "_foot", 0.08, 0.040, 0.010, mat("matte_black"), r, 0, 0.012, 0, bevel=0.002)
    t = (hour % 12) + minute / 60.0
    p["hour"].rotation_euler = (0, 0, -2 * math.pi * t / 12)
    p["minute"].rotation_euler = (0, 0, -2 * math.pi * t)
    p["size"] = (2 * R, 2 * R)
    return p


def call_slip(n=1, time="6:55 p.m.", name="slip"):
    w, h = 0.135, 0.082
    p = sheet(f"{name}{n}", w, h, "green_paper" if n == 1 else "blue_paper", T_CARD)
    r, z = p.root, T_CARD
    T(r, time, 0.0165, 0.0, 0.008, z, mat("ink_blue"))
    rule(r, -w / 2 + 0.010, w / 2 - 0.010, -0.001, z, 0.0006)
    T(r, "RESCUE CENTERS CALLED", 0.0105, 0.0, -0.022, z, max_w=w - 0.014)
    return p


def standby_tray(name="standby"):
    """120: an empty letter tray (desk_props.paper_tray) with a large card standing in front of it."""
    p = P(root=emp(name))
    tr = dp.paper_tray(name=name + "_tray")
    tr.root.parent = p.root
    tr["holder"].location.z = -0.2
    set_shown(tr["holder"], False)
    card = emp(name + "_card", p.root, (0, -0.205, 0.002), (math.radians(55), 0, 0))
    slab("cardc", 0.25, 0.046, 0.0012, mat("card"), card, 0, 0.023, 0)
    T(card, "RESCUE VEHICLE STANDING BY", 0.0135, 0.0, 0.0185, 0.0012, max_w=0.236)
    none = emp(name + "_none", p.root, (0, -0.02, tr["floor"] + 0.0004), (0, 0, math.radians(-3)))
    slab("nonec", 0.13, 0.064, T_CARD, mat("card"), none)
    T(none, "NONE", 0.030, 0.0, -0.011, T_CARD, mat("ink_red"))
    p["none"] = hidden(none)
    p["tray"] = tr
    p["size"] = (0.26, 0.42)
    return p


# ----------------------------------------------------------------------------- the investigation


def specimen_tray(kind="hull", name="spec"):
    """A shallow lab tray with a large label. "hull": one clean rectangular block of layered wall material.
    "offcuts": flat ring-shaped offcuts. Nothing is torn, bent or broken."""
    w, d = 0.23, 0.17
    p = P(root=emp(f"{name}_{kind}"))
    r = p.root
    tm = mat("tray")
    slab(name + "_bottom", w, d, 0.006, tm, r, bevel=0.001)
    slab(name + "_liner", w - 0.012, d - 0.012, 0.0008, mat("felt"), r, 0, 0, 0.006)
    for sx in (-1, 1):
        slab(name + "_side", 0.006, d, 0.022, tm, r, sx * (w - 0.006) / 2, 0, 0, bevel=0.001)
    for sy in (-1, 1):
        slab(name + "_end", w, 0.006, 0.022, tm, r, 0, sy * (d - 0.006) / 2, 0, bevel=0.001)
    z = 0.0068
    carbon = [col_mat("cfa", (0.018, 0.019, 0.022), rough=0.4, **{"Specular IOR Level": 0.4}), col_mat("cfb", (0.038, 0.040, 0.046), rough=0.42, **{"Specular IOR Level": 0.4})]
    glue = col_mat("glue", (0.42, 0.34, 0.19), rough=0.35)
    if kind == "hull":
        block_e = emp(name + "_block", r, (0, 0.004, z), (0, 0, math.radians(8)))
        h = 0.0
        for i in range(5):
            slab("layer", 0.13, 0.075, 0.0095, carbon[i % 2], block_e, 0, 0, h, bevel=0.0004)
            h += 0.0095
            if i < 4:
                slab("glue", 0.1302, 0.0752, 0.0014, glue, block_e, 0, 0, h)
                h += 0.0014
        p["piece"] = block_e
    else:
        rings = []
        for i, (x, y, ro, lift) in enumerate(((-0.045, 0.018, 0.052, 0.0), (0.042, -0.012, 0.052, 0.0), (0.004, 0.012, 0.050, 0.0095))):
            ri = ro - 0.013
            prof = [(0.0, ri), (0.0, ro), (0.009, ro), (0.009, ri), (0.0, ri)]
            o = dp.vlathe(f"{name}_ring{i}", prof, 72, [carbon[i % 2]], parent=r, loc=(x, y, z + lift + 0.0001 * i))
            for k in (1, 2):
                rr = ri + (ro - ri) * k / 3
                dp.vlathe(f"{name}_ringline{i}{k}", [(0.0091, rr - 0.0004), (0.0091, rr + 0.0004), (0.0094, rr + 0.0004), (0.0094, rr - 0.0004), (0.0091, rr - 0.0004)], 72, [glue], parent=r, loc=(x, y, z + lift + 0.0001 * i))
            rings.append(o)
        p["piece"] = rings
    label = "HULL PIECES" if kind == "hull" else "MANUFACTURING OFFCUTS"
    card = emp(name + "_card", r, (0, -d / 2 - 0.028, 0.001), (math.radians(50), 0, 0))
    slab("cardc", 0.22, 0.036, 0.0012, mat("card"), card, 0, 0.018, 0)
    p["label"] = T(card, label, 0.019, 0.0, 0.013, 0.0012, max_w=0.205)
    p["size"] = (w, d + 0.06)
    return p


def study_folder(label="EFFECT ON A CARBON FIBER HULL", inside="NOT STUDIED", open_deg=0.0, name="study"):
    """A gray card folder, 0.36 x 0.27, its cover hinged on the left. Nothing in it but `inside` stamped on the
    empty back board (p["inside"], hidden when open_deg is 0; it is under the cover anyway)."""
    w, h = 0.36, 0.265
    tab = 0.034 if len(label) < 8 else 0.012
    p = P(root=emp(name))
    r = p.root
    back = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 + tab), (w / 2 - 0.09, h / 2 + tab), (w / 2 - 0.10, h / 2), (-w / 2, h / 2)]
    dp.plate(name + "_back", back, 0.0008, mat("folder_back"), r)
    if len(label) < 8:
        T(r, label, 0.026, w / 2 - 0.047, h / 2 + 0.006, 0.0008)
    if inside:
        p["inside"] = stamp_on(r, inside, 0.0, 0.0, 0.0008, 0.030, -6.0)
    p["back_top"] = 0.0008
    hinge = emp(name + "_hinge", r, (-w / 2, 0, 0.0028), (0, -math.radians(open_deg), 0))
    p["hinge"] = hinge
    slab(name + "_cover", w, h, 0.0006, mat("folder"), hinge, w / 2)
    zc = 0.0006
    lw, lh = 0.27, 0.052
    slab(name + "_label", lw, lh, 0.0002, mat("label"), hinge, w / 2, h / 2 - 0.066, zc)
    s = 0.030 if len(label) < 8 else 0.015
    t = T(hinge, label, s, w / 2, h / 2 - 0.066 - s * 0.36, zc + 0.0002, max_w=lw - 0.018)
    p["label"] = t
    p["open_to"] = 178.0
    p["size"] = (w, h)
    return p


# ----------------------------------------------------------------------------- the diagnosis


def diagnosis_clipboard(name="diag"):
    """135: desk_props.clipboard with its filler removed: the answer fills in, then four numbered blanks."""
    p = dp.clipboard("DIAGNOSIS", name=name)
    form = p["sheet"].parent
    for k in ("print", "rules"):
        bpy.data.objects.remove(p[k])
    z = T_SHEET
    x0, x1 = -0.083, 0.083
    rule(form, x0, x1, 0.066, z, 0.0012)
    p["answer"] = [hidden(T(form, "THE EXPERIMENTAL", 0.0145, 0.0, 0.040, z, mat("ink_blue"), font="italic", max_w=0.170)),
                   hidden(T(form, "SYNDROME", 0.0165, 0.0, 0.017, z, mat("ink_blue"), font="italic"))]
    rule(form, x0, x1, 0.033, z, 0.0007)
    rule(form, x0, x1, 0.010, z, 0.0007)
    p["count"] = hidden(T(form, "4 SYMPTOMS", 0.012, x0, -0.015, z, align="LEFT"))
    p["blanks"] = []
    for i in range(4):
        y = -0.046 - i * 0.025
        T(form, str(i + 1), 0.0125, x0 + 0.004, y, z, align="LEFT")
        p["blanks"].append(rule(form, x0 + 0.018, x1, y - 0.002, z, 0.0009))
    return p


SYMPTOMS = ("RENAME THE RISK INSTEAD OF REDUCING IT", "TEST THE IDEA, NOT THE THING YOU BUILT", "SENSORS WITH NO BASELINE", "THE PEOPLE WHO SAID STOP ARE THE ONES WHO LEFT")


def symptom_card(n, name="symptom"):
    w, h = 0.23, 0.12
    p = sheet(f"{name}{n}", w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    Ink().rect(-w / 2, -h / 2, -w / 2 + 0.052, h / 2).build("tab", mat("navy"), r, z + Z_PRINT)
    T(r, str(n), 0.048, -w / 2 + 0.026, -0.0172, z + 0.0001, mat("ink_white"))
    cx, width = 0.026, w - 0.072
    s = 0.0145
    lines = wrap(SYMPTOMS[n - 1], s, width)
    height = (len(lines) - 1) * s * 1.4 + s * 0.72
    p["lines"], _, _ = block(r, "", s, width, cx, height / 2, z, lines=lines, leading=1.4)
    return p


def sticker(text, w=None, name="sticker"):
    s = 0.0135
    w = w or measure(text, s) + 0.022
    h = 0.038
    p = P(root=emp(name))
    r = p.root
    dp.plate(name, dp.rounded(w, h, 0.008), 0.0004, amber(), r)
    box_frame(r, 0, 0, w - 0.009, h - 0.009, 0.0004, 0.0010)
    p["text"] = T(r, text, s, 0.0, -0.0048, 0.0004)
    p["size"] = (w, h)
    return p


def water_tank(name="tank"):
    """138: a small flat-sided clear tank of water with a model hull in it. p["stickers"] land on the model (hidden);
    p["arrows"] press in on it from all round: key_move each along p["arrow_dirs"]."""
    W, D, H = 0.24, 0.11, 0.15
    p = P(root=emp(name))
    r = p.root
    slab(name + "_base", W + 0.016, D + 0.016, 0.012, mat("matte_black"), r, bevel=0.002)
    water = dp.mat_clear(name + "_water", (0.90, 0.97, 1.0), 1.04)
    w = slab(name + "_water", W - 0.006, D - 0.006, H - 0.022, water, r, 0, 0, 0.0125)
    w.visible_shadow = False
    frame = mat("alu")
    for sx in (-1, 1):
        for sy in (-1, 1):
            slab("post", 0.004, 0.004, H, frame, r, sx * W / 2, sy * D / 2, 0.012)
    for sy in (-1, 1):
        slab("railx", W + 0.004, 0.004, 0.004, frame, r, 0, sy * D / 2, 0.012 + H)
    for sx in (-1, 1):
        slab("raily", 0.004, D, 0.004, frame, r, sx * W / 2, 0, 0.012 + H)
    zc = 0.077
    hull = col_mat("model_hull", (0.66, 0.66, 0.64), rough=0.35, **{"Specular IOR Level": 0.4})
    ti = mat("alu")
    R, L = 0.026, 0.080
    cyl = e2f.lathe(name + "_cyl", [(-L / 2, 0.0), (-L / 2, R), (L / 2, R), (L / 2, 0.0)], 48, dp.COL, [hull])
    cyl.parent = r
    cyl.location = (0, 0, zc)
    for sx in (-1, 1):
        dome = [(sx * L / 2 + sx * R * 0.9 * math.sin(math.radians(a)), R * math.cos(math.radians(a))) for a in range(0, 91, 10)]
        o = e2f.lathe(name + "_dome", [(sx * L / 2, 0.0)] + dome, 48, dp.COL, [ti])
        o.parent = r
        o.location = (0, 0, zc)
        band_ = e2f.lathe(name + "_band", [(sx * (L / 2 - 0.006), R - 0.001), (sx * (L / 2 - 0.006), R + 0.0016), (sx * (L / 2 + 0.002), R + 0.0016), (sx * (L / 2 + 0.002), R - 0.001)], 48, dp.COL, [ti])
        band_.parent = r
        band_.location = (0, 0, zc)
    slab(name + "_stem", 0.006, 0.006, zc - R - 0.012, frame, r, 0, 0, 0.012)
    p["stickers"] = []
    for txt, z, x in ((f"{LQ}EXPERIMENTAL{RQ}", zc + 0.010, -0.004), (f"{LQ}MISSION SPECIALIST{RQ}", zc - 0.011, 0.005)):
        e = emp(name + "_sticker", r, (x, -R - 0.006, z), (math.pi / 2, 0, math.radians(0)))
        s = 0.0088
        dp.plate("st", dp.rounded(measure(txt, s) + 0.010, 0.0165, 0.004), 0.0004, amber(), e)
        T(e, txt, s, 0.0, -0.0031, 0.0004)
        p["stickers"].append(hidden(e))
    p["arrows"], p["arrow_dirs"] = [], []
    blue = col_mat("arrow_blue", (0.015, 0.11, 0.35), rough=0.6)
    for x, z, ang in ((-0.094, zc, 0), (0.094, zc, 180), (-0.050, zc + 0.052, -55), (0.050, zc + 0.052, -125), (0.0, zc + 0.058, -90), (-0.050, zc - 0.045, 45), (0.050, zc - 0.045, 135)):
        e = emp(name + "_arrow", r, (x, -0.012, z), (math.pi / 2, 0, 0))
        g = emp("turn", e, (0, 0, 0), (0, 0, math.radians(ang)))
        ink = Ink().rect(-0.014, -0.0022, 0.003, 0.0022)
        ink.polys.append([(0.003, -0.0075), (0.016, 0.0), (0.003, 0.0075)])
        ink.build("arrow", blue, g, 0)
        p["arrows"].append(e)
        p["arrow_dirs"].append(Vector((math.cos(math.radians(ang)), 0, math.sin(math.radians(ang)))))
    p["size"] = (W, D)
    return p


def flow_sheet(name="flow"):
    w, h = 0.32, 0.17
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    xs = (-0.117, -0.039, 0.039, 0.117)
    y = 0.006
    p["boxes"] = []
    for x, label in zip(xs, ("FAILED\nMODELS", "NEW\nMETHOD", "TEST", "FULL\nSIZE")):
        e = emp(name + "_box", r)
        dashed = label == "TEST"
        box_frame(e, x, y, 0.060, 0.044, z, 0.0012, mat("ink_gray" if dashed else "ink"), dashed=dashed)
        lines = label.split("\n")
        yy = y - 0.0038 + (len(lines) - 1) * 0.0072
        for ln in lines:
            T(e, ln, 0.0108, x, yy, z, mat("ink_gray") if dashed else None, max_w=0.052)
            yy -= 0.0144
        p["boxes"].append(e)
    navy = mat("navy")
    a1 = line(r, [(xs[0] + 0.031, y), (xs[1] - 0.033, y)], 0.0010, navy, z)
    arrow_head(r, xs[1] - 0.031, y, 0, 0.007, navy, z)
    pts = []
    for i in range(33):
        u = i / 32
        pts.append((xs[1] + (xs[3] - xs[1]) * u, y + 0.024 + 0.034 * math.sin(math.pi * u)))
    red = mat("ink_red")
    a2 = line(r, pts, 0.0014, red, z)
    hd = arrow_head(r, xs[3] + 0.001, y + 0.022, -55, 0.010, red, z)
    p["arrows"] = [a1, a2]
    p["head"] = hd
    p["caption"] = T(r, "STRAIGHT TO FULL SIZE", 0.0128, 0.0, -0.052, z, mat("ink_red"))
    return p


def frame_card(name="frame"):
    w, h = 0.23, 0.17
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    T(r, "WHAT FAILING LOOKS LIKE", 0.012, 0.0, h / 2 - 0.022, z, max_w=w - 0.02)
    box_frame(r, 0.0, -0.014, w - 0.030, h - 0.052, z, 0.0016)
    box_frame(r, 0.0, -0.014, w - 0.042, h - 0.064, z, 0.0005, mat("ink_gray"))
    return p


def test_plan_card(name="testplan"):
    """148: model -> test to failure -> limits -> then five empty seats, last."""
    w, h = 0.33, 0.18
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    T(r, "A TEST PLAN: FIND OUT BEFORE PEOPLE ARE ON BOARD", 0.0105, 0.0, h / 2 - 0.021, z, max_w=w - 0.02)
    rule(r, -w / 2 + 0.012, w / 2 - 0.012, h / 2 - 0.029, z, 0.0009)
    y = 0.022
    p["steps"], p["arrows"] = [], []
    for i, (x, label) in enumerate(zip((-0.108, 0.0, 0.108), ("MODEL", "TEST TO\nFAILURE", "LIMITS"))):
        e = emp(name + "_step", r)
        box_frame(e, x, y, 0.078, 0.044, z, 0.0012)
        lines = label.split("\n")
        yy = y - 0.0042 + (len(lines) - 1) * 0.0075
        for ln in lines:
            T(e, ln, 0.0118, x, yy, z, max_w=0.070)
            yy -= 0.015
        p["steps"].append(e)
        if i < 2:
            p["arrows"].append(line(r, [(x + 0.041, y), (x + 0.065, y)], 0.0010, mat("navy"), z))
            arrow_head(r, x + 0.068, y, 0, 0.007, mat("navy"), z)
    p["arrows"].append(line(r, [(0.108, y - 0.023), (0.108, -0.014), (-0.108, -0.014), (-0.108, -0.030)], 0.0010, mat("navy"), z))
    arrow_head(r, -0.108, -0.033, -90, 0.007, mat("navy"), z)
    p["seats"] = []
    for i in range(5):
        e = emp(name + "_seat", r, (-0.108 + i * 0.040, -0.058, 0))
        ink = Ink().rect(-0.011, -0.004, 0.011, 0.003).rect(-0.011, 0.003, -0.006, 0.022)
        ink.rect(-0.009, -0.018, -0.006, -0.004).rect(0.007, -0.018, 0.010, -0.004)
        ink.build("seat_icon", mat("navy"), e, z + Z_PRINT)
        p["seats"].append(hidden(e))
    return p


# ----------------------------------------------------------------------------- stills


def view_of(target, width, elev=55.0, az=90.0, lens=55):
    """(target, az, dist, height, lens) for desk.camera so that `width` meters fill the frame at the target."""
    d = width * lens / 36.0
    return target, az, d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev)), lens


def _show(*objs):
    for o in objs:
        set_shown(o, True)


def _views():
    """name -> function(z) that lays its props and returns (width, target (x, y, dz), elev)."""
    V = {}

    def view(fn):
        V[fn.__name__.upper()] = fn
        return fn

    def at(p, x, y, z, turn=0.0):
        return p.at(x, y, z + 0.0004, turn)

    @view
    def plot(z):
        p = at(printout("time", name="pl"), 0.0, -0.12, z, -2)
        _show(*p["burst"])
        return 0.42, (0.0, -0.125, 0), 62

    @view
    def plot_quote(z):
        p = at(printout("time", name="pl"), -0.02, -0.11, z, -3)
        _show(*p["burst"])
        at(quote_dive(), 0.045, -0.165, z + 0.0030, 4)
        return 0.45, (0.0, -0.125, 0), 60

    @view
    def replot(z):
        p = at(printout("depth", "YEARS LATER: THE SAME DATA, vs DEPTH", "NTSB MIR-25-36", labels=("STRAIN",)), 0.0, -0.12, z, 1.5)
        _show(p["ring"])
        return 0.42, (0.0, -0.125, 0), 62

    @view
    def stripchart(z):
        at(strip_chart(), 0.0, -0.12, z, -2)
        return 0.54, (0.0, -0.12, 0), 58

    @view
    def years(z):
        s = dp.timeline_strip([(0.10, "2016"), (0.30, "2018"), (0.50, "2019"), (0.70, "2020"), (0.90, "2022")], length=0.70, roll=False, size=0.017)
        s.at(0.0, -0.205, z + 0.0004)
        for i, (yr, kind) in enumerate(((2016, "REPORT"), (2018, "LETTER"), (2019, "REPORT"), (2020, "REPORT"), (2022, "DATA FILE"))):
            d = mini_doc(yr, kind).at(s["x_of"](0.10 + 0.20 * i), -0.085, z + 0.0006, (-4, 3, -2, 4, -3)[i])
            if i >= 2:
                d["flip"].rotation_euler = (0, math.pi, 0)
        return 0.70, (0.0, -0.125, 0), 62

    @view
    def company(z):
        at(company_card(), -0.105, -0.10, z, 3)
        p = at(requirements_list(), 0.105, -0.125, z, -2)
        _show(*p["ticks"])
        return 0.46, (0.0, -0.12, 0), 58

    @view
    def quote_24(z):
        at(quote24(), 0.0, -0.11, z, -2)
        return 0.32, (0.0, -0.11, 0), 55

    @view
    def goal(z):
        p = at(goal_card(), -0.02, -0.11, z, -2)
        _show(*p["ticks"], p["ring"])
        at(factor_tag(), 0.145, -0.02, z + 0.0006, -8)
        return 0.41, (0.015, -0.09, 0), 58

    @view
    def inspect_badge(z):
        at(badge("DIRECTOR OF MARINE OPERATIONS"), -0.095, -0.14, z, 4)
        at(inspection_clipboard(), 0.13, -0.11, z, -5)
        return 0.55, (0.01, -0.095, 0), 60

    @view
    def inspection(z):
        p = at(inspection_report(), 0.0, -0.12, z, 2)
        _show(*p["bands"])
        return 0.34, (0.0, -0.12, 0), 62

    @view
    def fired(z):
        p = at(month_page(), -0.07, -0.12, z, 2)
        _show(*p["rings"].values(), p["note"])
        at(badge("DIRECTOR OF MARINE OPERATIONS"), 0.15, -0.16, z, -12)
        return 0.48, (0.025, -0.12, 0), 62

    @view
    def letter(z):
        p = at(signed_letter(), 0.0, -0.12, z, -1.5)
        _show(*p["signatures"], *p["bands"])
        return 0.54, (0.0, -0.135, 0), 68

    @view
    def letter_close(z):
        p = at(signed_letter(), 0.0, -0.12, z, -1.5)
        _show(*p["signatures"], *p["bands"])
        return 0.27, (0.0, -0.095, 0), 62

    @view
    def classing(z):
        at(rule_book("RULE BOOK"), -0.115, -0.10, z, 5)
        at(price_tag(), -0.075, -0.175, z + 0.0312, -10)
        p = at(cross_card(), 0.08, -0.045, z, -3)
        _show(*p["cross"])
        at(quote_tag(f"{LQ}TOO EXPENSIVE{RQ}"), 0.09, -0.125, z, 3)
        at(quote_tag(f"{LQ}NOT DOABLE{RQ}"), 0.10, -0.18, z, -3)
        return 0.44, (-0.015, -0.11, 0.01), 55

    @view
    def done(z):
        at(badge("DIRECTOR OF ENGINEERING"), -0.115, -0.13, z, 6)
        at(quote_tag(f"{LQ}DONE{RQ}"), -0.19, -0.02, z, -4)
        p = at(signoff_form(), 0.10, -0.11, z, -2)
        _show(p["stamp"])
        return 0.48, (0.0, -0.10, 0), 60

    @view
    def cancel(z):
        a = at(trip_page(), -0.105, -0.12, z, 3)
        b = at(hull_record(), 0.11, -0.12, z, -4)
        _show(a["stamp"], b["stamp"])
        return 0.46, (0.0, -0.12, 0), 60

    @view
    def once(z):
        p = at(check_card(), 0.0, -0.11, z, -2)
        _show(p["tick"], p["once"])
        return 0.33, (0.0, -0.11, 0), 55

    @view
    def method(z):
        at(method_card(), -0.11, -0.11, z, 3)
        p = at(method_card(), 0.115, -0.11, z, -3)
        p["flip"].rotation_euler = (0, math.pi, 0)
        return 0.48, (0.0, -0.11, 0), 58

    @view
    def keyfact(z):
        dp.quote_card("THE KEY FACT", w=0.20, h=0.10, size=0.024, name="kf").at(-0.105, -0.11, z + 0.0004, -3)
        dp.quote_card("A SUBTLER PROBLEM", w=0.20, h=0.10, size=0.020, name="sp").at(0.11, -0.12, z + 0.0004, 3)
        return 0.46, (0.0, -0.115, 0), 55

    @view
    def factor(z):
        at(factor_bars(), 0.0, -0.12, z, -1.5)
        at(factor_tag(), 0.19, -0.02, z, -6)
        return 0.45, (0.02, -0.10, 0), 60

    @view
    def law(z):
        at(rule_card(), 0.0, -0.11, z, 1.5)
        return 0.36, (0.0, -0.11, 0), 58

    @view
    def law_rules(z):
        at(inspection_clipboard(""), -0.10, -0.12, z, 4)
        rule_book("COAST GUARD INSPECTION AND RULES", color="green").at(0.11, -0.12, z, -6)
        return 0.52, (0.0, -0.12, 0.01), 60

    @view
    def reg(z):
        p = at(registration_checklist(), 0.0, -0.11, z, -1.5)
        _show(*p["values"])
        return 0.36, (0.0, -0.11, 0), 58

    @view
    def web(z):
        p = at(web_page(), 0.0, -0.12, z, 1.5)
        _show(p["strike"])
        return 0.36, (0.0, -0.12, 0), 62

    @view
    def cardfile(z):
        card_file().at(0.0, -0.13, z, 0)
        return 0.40, (0.0, -0.10, 0.085), 36

    @view
    def stampbooks(z):
        rule_book("COAST GUARD RULES", color="green").at(-0.12, -0.06, z, 4)
        rule_book("CLASSIFICATION RULES").at(0.075, -0.06, z, -4)
        s = stamp_tool().at(-0.17, -0.245, z, -3)
        g = stamp_tool(name="ghost_demo").at(0.17, -0.240, z, 4)
        set_shown([g["tool"], g["pad"]], False)
        _show(g["ghost"])
        return 0.56, (0.0, -0.115, 0.03), 58

    @view
    def seats(z):
        p = seat_row().at(0.0, -0.10, z, 0)
        _show(p["strike"])
        return 0.36, (0.0, -0.13, 0.02), 45

    @view
    def seats_new(z):
        p = seat_row().at(0.0, -0.10, z, 0)
        _show(p["strike"], p["new"])
        return 0.36, (0.0, -0.13, 0.02), 45

    @view
    def tasks(z):
        p = at(task_list(), 0.0, -0.11, z, -2)
        _show(*p["ticks"])
        return 0.34, (0.0, -0.11, 0), 58

    @view
    def tech(z):
        at(badge("OPERATIONS TECHNICIAN"), -0.135, -0.12, z, 6)
        p = at(technician_quote(), 0.09, -0.12, z, -2)
        _show(*p["bands"])
        return 0.47, (0.005, -0.115, 0), 62

    @view
    def ntsb_cover(z):
        at(ntsb_report(), 0.0, -0.12, z, 2)
        return 0.54, (0.0, -0.13, 0), 66

    @view
    def ntsb_page(z):
        p = at(ntsb_quote(), 0.0, -0.12, z, -1.5)
        _show(*p["bands"])
        return 0.34, (0.0, -0.12, 0), 62

    @view
    def book1993(z):
        rule_book("PASSENGER SUBMERSIBLE GUIDANCE", "", "1993", color="tan", dusty=True).at(0.0, -0.11, z, -5)
        return 0.42, (0.0, -0.095, 0.02), 62

    @view
    def law1993(z):
        dp.timeline_strip([(0.07, "JULY 1993\nGUIDANCE"), (0.30, "DECEMBER 1993\nLAW CHANGES"), (0.93, "2023")], length=0.72, roll=False, size=0.0165,
                          bracket=(0.30, 0.93, "LAW CHANGED THAT YEAR \u00b7 GUIDANCE NEVER UPDATED")).at(0.0, -0.11, z + 0.0004)
        return 0.66, (0.0, -0.11, 0), 62

    @view
    def files(z):
        f = study_folder("2022", "", 178.0, name="f2022")
        f.at(0.10, -0.12, z, 0)
        p = printout("time", name="pl")
        p.at(0.10, -0.125, z + 0.0012, -2)
        _show(*p["burst"])
        return 0.66, (-0.06, -0.12, 0), 62

    @view
    def wrong_graph(z):
        p = at(printout("time", "THE WRONG GRAPH", name="pl"), -0.178, -0.12, z, 1.5)
        _show(*p["burst"])
        at(printout("depth", labels=("STRAIN",), name="pl2"), 0.178, -0.12, z, -1.5)
        return 0.73, (0.0, -0.12, 0), 62

    @view
    def study_closed(z):
        study_folder().at(0.0, -0.12, z, -3)
        return 0.52, (0.0, -0.12, 0), 60

    @view
    def study_open(z):
        study_folder(open_deg=178.0).at(0.14, -0.12, z, 0)
        return 0.62, (0.05, -0.12, 0), 60

    @view
    def comms(z):
        p = at(comms_log(), 0.0, -0.12, z, -1.5)
        _show(p["q"], p["q_dot"], p["heading2"], *p["dropouts"])
        return 0.44, (0.0, -0.13, 0), 66

    @view
    def plan(z):
        at(plan_card(), 0.0, -0.11, z, -1.5)
        return 0.38, (0.0, -0.11, 0), 55

    @view
    def clock(z):
        desk_clock(3, 0).at(-0.12, -0.05, z, 6)
        at(comms_log(name="log2"), 0.075, -0.13, z, -3)
        return 0.52, (-0.015, -0.10, 0.06), 46

    @view
    def calls(z):
        desk_clock(6, 55).at(-0.11, -0.05, z, 6)
        at(call_slip(1), 0.055, -0.085, z, -5)
        at(call_slip(2), 0.085, -0.175, z + 0.0008, 4)
        return 0.46, (-0.015, -0.10, 0.06), 44

    @view
    def standby(z):
        p = standby_tray().at(0.0, -0.01, z, 0)
        _show(p["none"])
        return 0.52, (0.0, -0.075, 0.02), 55

    @view
    def guidance(z):
        p = at(guidance_sheet(), 0.0, -0.12, z, 2)
        _show(*p["bands"])
        return 0.34, (0.0, -0.12, 0), 62

    @view
    def trays(z):
        rp = ntsb_report(open_deg=0.0)
        rp.at(-0.232, -0.11, z + 0.0004, 4)
        specimen_tray("hull").at(0.0, -0.09, z, 0)
        specimen_tray("offcuts").at(0.245, -0.09, z, 0)
        return 0.80, (0.0, -0.11, 0), 50

    @view
    def cause(z):
        p = at(cause_sheet(), 0.0, -0.12, z, -1)
        _show(*p["bands"], *p["values"])
        return 0.40, (0.0, -0.13, 0), 66

    @view
    def diag(z):
        p = at(diagnosis_clipboard(), 0.0, -0.13, z, -2)
        _show(*p["answer"], p["count"])
        return 0.46, (0.0, -0.135, 0), 68

    @view
    def symptoms(z):
        for i, (x, y, a) in enumerate(((-0.12, -0.065, 2), (0.12, -0.062, -2), (-0.118, -0.198, -1.5), (0.122, -0.195, 2))):
            at(symptom_card(i + 1), x, y, z, a)
        return 0.52, (0.0, -0.13, 0), 66

    @view
    def stack_four(z):
        for i in range(4):
            symptom_card(i + 1).at(0.0, -0.085 - 0.0 * i, z + 0.0004 + 0.0012 * i, (7, -5, 3, -1)[i])
        dp.paper_slip("UNDERNEATH ALL FOUR", size=0.016).at(0.0, -0.185, z + 0.0004, -1)
        return 0.34, (0.0, -0.125, 0), 58

    @view
    def labels(z):
        at(sticker(f"{LQ}EXPERIMENTAL{RQ}"), -0.055, -0.085, z, 7)
        at(sticker(f"{LQ}MISSION SPECIALIST{RQ}"), 0.04, -0.145, z, -5)
        return 0.30, (0.0, -0.115, 0), 55

    @view
    def water(z):
        p = water_tank().at(0.0, -0.11, z, 0)
        _show(*p["stickers"])
        return 0.31, (0.0, -0.11, 0.075), 14

    @view
    def flow(z):
        at(flow_sheet(), 0.0, -0.11, z, -1.5)
        return 0.39, (0.0, -0.11, 0), 60

    @view
    def failing(z):
        p = at(printout("time", name="pl"), -0.15, -0.12, z, 2)
        at(frame_card(), 0.155, -0.12, z, -2.5)
        return 0.62, (0.0, -0.12, 0), 60

    @view
    def badges(z):
        at(badge("THE INSPECTOR"), -0.175, -0.13, z, 6)
        at(badge("THE ENGINEER"), 0.0, -0.11, z, -2)
        at(badge("THE LETTER-SIGNERS"), 0.175, -0.13, z, -7)
        return 0.54, (0.0, -0.10, 0), 60

    @view
    def bigquote(z):
        at(quote_dive(), 0.0, -0.11, z, -1.5)
        return 0.30, (0.0, -0.11, 0), 60

    @view
    def notplan(z):
        p = at(quote_dive(stamp_text="NOT A TEST PLAN", h=0.16), -0.02, -0.10, z, -1.5)
        _show(p["stamp"])
        stamp_tool("NOT A TEST PLAN", name="stampnot").at(0.11, -0.235, z, 8)
        return 0.52, (0.07, -0.135, 0), 58

    @view
    def testplan(z):
        p = at(test_plan_card(), 0.0, -0.12, z, -1)
        _show(*p["seats"])
        return 0.40, (0.0, -0.12, 0), 64

    return V


VIEW_NAMES = None

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "papers.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "ALL"
    V = _views()
    names = list(V) if STATE == "ALL" else STATE.split(",")
    scene = e2f.reset(frames=len(names))
    e2f.cycles(scene, samples=48, threshold=0.03)
    desk.daylight_world(scene)
    D = desk.build_desk(None, dressing="back", mug_at=(-0.36, 0.14))
    z = D["top"]
    groups = []
    for i, name in enumerate(names):
        before = set(bpy.data.objects)
        width, target, elev = V[name](z)
        groups.append([o for o in bpy.data.objects if o not in before])
        t = (target[0], target[1], z + target[2])
        t, az, dist, height, lens = view_of(t, width, elev)
        rig = desk.camera(f"cam_{i:02d}_{name}", t, az, dist, height, lens, 8.0, -0.045)
        e2f.cut_to(scene, rig, i)
        print("VIEW", i, name)
    if len(names) > 1:      # each view's props exist only on its own frame; parts built hidden stay hidden
        for i, objs in enumerate(groups):
            for o in objs:
                if o.hide_render or o.type == "CAMERA" or o.name.startswith("cam_"):
                    continue
                for f in range(len(names)):
                    o.hide_render = o.hide_viewport = f != i
                    o.keyframe_insert("hide_render", frame=f)
                    o.keyframe_insert("hide_viewport", frame=f)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.file.pack_all()       # fonts travel with the file (the stills pod has no Arial)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, "views", len(names))
