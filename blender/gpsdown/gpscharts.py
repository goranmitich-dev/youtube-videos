"""GPS Down (video 17, photoreal remake), set DESK: charts, calendars, the invoice and small paper things. Meters.

The room is New Glenn's desk, unchanged. In a chapter file:

    import desk, gpscharts as gc
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False, shelf=False)   # FIRST
    p = gc.invoice().at(0.0, -0.12, D["top"] + 0.0004, turn=1)
    # or a ready-made state:  parts = gc.build_gpscharts("INVOICE", D)

Every maker returns a desk_props.P (dict): p.root (place with p.at(x, y, z, turn)), p["size"] = (w, h), parts.
Flat props: X right, Y up the page, Z out of the paper. The world: desk.daylight_world(scene).
Cameras: gc.view_of(target, width_m, elev=62, az=90, lens=55) -> (target, az, dist, height, lens) for gc.camera(name,
*view, fstop). VIEWS[state] lists (name, target, az, dist, height, lens, fstop).

MAKERS, parts and keys (every key_ takes video frames of the scene)
  week_strip(n=8, labels=None, years=None)   day boxes (default MON..MON). p["boxes_at"], p["tags"] gold REAL tags
      (hidden), p["fills"] gold day fills (hidden), p["qmark"] (hidden).
      key_tags(p, f0, step=6)   fill_days(p, count)   key_fill(p, f0, f1, count=6)   key_qmark(p, f)
  tape_measure(green_text="PROMISED: 40 BILLIONTHS OF A SECOND", red_text=None)   p["red"] bands, p["green"].
      The red run is hidden until key_tape(p, f0, f1); show_tape(p) shows it all.
  planting_calendar()   p["window"], p["line"]. planting(p, t, frame=None), t 0..1: the line crawls, the green
      PLANTING window shrinks. key_planting(p, f0, f1)
  month_timeline()      days 1..30 forking after day 6. day 1 green; p["amber"] (2..6, hidden), p["upper"] (7..14) and
      p["lower"] (7..30) box groups (hidden). key_amber(p, f0, f1), key_fork(p, f0, f1); show_timeline(p, stage 0|1|2)
  month_card(month, year, circled=(), marked=())   p["rings"], p["marks"] dicts (hidden). key_ring(p, f0, f1),
      key_marks(p, f0, step=3); show_card(p)
  date_pair()           APRIL 29 and JUNE 1 leaves with a pen bracket. p["leaves"], p["bracket"]. key_pair(p, f0)
  invoice()             ONE WEEK WITHOUT GPS. p["lines"][0..2] (dict: tag objects, texts), p["small"] (3 texts),
      p["pencil"] (hidden). key_line(p, i, f0, f1) writes line i (0, 1; 2 = tag + OURS), key_pencil(p, f0, f1)
      writes "Billions" with the pencil moving; set_lines(p, n) shows the first n lines complete (3 = incl. pencil).
  magnifier()           a real glass lens (magnifies about 1.8x) with rim and handle; root at PAPER height under the
      lens center: m.at(x, y, D["top"] + 0.0004 + T of the sheet). move_glass(m, x, y, frame=None),
      key_glass(m, [(frame, x, y), ...]). Film it with fstop=None or >= 16 (the enlarged print lies deeper).
  trade_slip(stamp="10:15:03.482917")    key_timestamp(p, f0, f1); show_stamp(p)
  puck_free()           GPS antenna puck with its cable and a FREE price tag. p["tag"]
Written texts have their own material with a Value node "reveal" (0..1): p[...]["reveal"] sockets.

STATES  WEEK WEEK7 SIX QMARK TAPE PLANT TIMELINE YEARS APRIL MONTH INVOICE FINE TRADE PUCK
Stills: "$B" -b --factory-startup -P blender/gpsdown/gpscharts.py -- out.blend --state NAME  (frame = view index)
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("lib", "newglenn", "solarstorm"):
    _q = os.path.abspath(os.path.join(HERE, "..", _p))
    if _q not in [os.path.abspath(q) for q in sys.path]:
        sys.path.append(_q)
import e2f  # noqa: E402
import desk  # noqa: E402
import desk_props as dp  # noqa: E402
import forecast as fc  # noqa: E402
from desk_props import Ink, P, emp, mat, slab, T_CARD, T_SHEET, Z_PRINT, Z_INK, Z_PEN  # noqa: E402

T = fc.T
MONTHS = dp.MONTHS
YEARS9 = ["2016", "2014", "2019", "2020", "2019", "2016", "2019", "2019"]
DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN", "MON"]


def _m(name, color, rough=0.8):
    return fc.col_mat("gpsc_" + name, color, rough)


def green():
    return _m("green", (0.030, 0.33, 0.085))


def green_pale():
    return _m("green_pale", (0.075, 0.42, 0.12))


def amber():
    return _m("amber", (0.82, 0.38, 0.015))


def red():
    return _m("red", (0.55, 0.020, 0.012))


def gold():
    return _m("gold", (0.66, 0.39, 0.030), 0.55)


def blue():
    return _m("blue", (0.070, 0.22, 0.55))


def gray():
    return _m("gray", (0.33, 0.33, 0.34))


def pale():
    return _m("pale", (0.55, 0.55, 0.54))


def white_ink():
    return _m("white", (0.82, 0.82, 0.80))


def _rect(parent, x0, y0, x1, y1, z, m, name="r"):
    return Ink().rect(x0, y0, x1, y1).build(name, m, parent, z)


def _bar(parent, x0, x1, y0, y1, z, m, name="bar"):
    """A bar whose origin is its left end: scale.x wipes it on."""
    o = fc.band(parent, x0, x1, y0, y1, z - Z_PRINT * 0.7, m, name)
    return o


def _key_scale_x(o, frame, v):
    o.scale.x = v
    o.keyframe_insert("scale", frame=frame)


# ----------------------------------------------------------------------------- words that are written on


_WRITE = [0]


def write_text(parent, body, size, x, y, z, color, rough=0.85, align="CENTER", font="bold", max_w=None, reveal=1.0):
    """A text whose letters appear from left to right. Returns (object, "reveal" socket)."""
    _WRITE[0] += 1
    m, nd, bsdf = e2f.material(f"gpsc_write_{_WRITE[0]}", Roughness=rough, **{"Base Color": e2f.rgba(*color), **dp.MATTE})
    o = T(parent, body, size, x, y, z, m, align=align, font=font, max_w=max_w)
    x0, x1, _, _ = dp.text_box(o)
    v = nd.new("ShaderNodeValue")
    v.name = v.label = "reveal"
    v.outputs[0].default_value = reveal
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    edge = nd.math("ADD", x0 - size * 0.05, nd.math("MULTIPLY", v.outputs[0], (x1 - x0) * 1.08 + size * 0.2))
    edge = nd.math("ADD", edge, nd.math("GREATER_THAN", v.outputs[0], 0.999))
    nd.set(bsdf, "Alpha", nd.math("LESS_THAN", sep.outputs["X"], edge))
    o["x0"], o["x1"] = x0, x1
    return o, v.outputs[0]


def _key_reveal(sock, f0, f1):
    e2f.key_socket(sock, f0, 0.0)
    e2f.key_socket(sock, max(f0 + 1, f1), 1.0)


# ----------------------------------------------------------------------------- the week strip


def week_strip(n=8, labels=None, years=None, name="week"):
    labels = labels or DAYS[:n]
    years = years or YEARS9[:n]
    bw, bh, gap = 0.064, 0.074, 0.007
    w = n * bw + (n - 1) * gap + 0.036
    h = 0.128
    p = fc.sheet(name, w, h, "ivory", 0.0004)
    z = p["top"]
    p["boxes_at"], p["tags"], p["fills"] = [], [], []
    y = -0.011
    for i in range(n):
        x = -w / 2 + 0.018 + bw / 2 + i * (bw + gap)
        p["boxes_at"].append((x, y))
        fill = _bar(p.root, x - bw / 2, x + bw / 2, y - bh / 2, y + bh / 2, z + Z_PRINT, gold(), f"{name}_fill{i}")
        p["fills"].append(fc.hidden(fill))
        fc.box_frame(p.root, x, y, bw, bh, z + 0.00006, 0.0018)
        T(p.root, labels[i], 0.0175, x, y + bh / 2 + 0.008, z, mat("ink"))
        tag = emp(f"{name}_tag{i}", p.root, (x, y - 0.003, z + 0.0012), (0, 0, math.radians((-5, 4, -3, 6, -4, 3, -6, 4)[i % 8])))
        slab(f"{name}_tagp{i}", 0.056, 0.047, 0.0006, gold(), tag, bevel=0.0002)
        T(tag, "REAL", 0.0125, 0, 0.0075, 0.0006, mat("ink"))
        T(tag, years[i], 0.0185, 0, -0.0155, 0.0006, mat("ink"))
        Ink().disc(0, 0.0198, 0.0017).build(f"{name}_hole{i}", mat("ink_gray"), tag, 0.0006 + Z_PRINT)
        p["tags"].append(fc.hidden(tag))
    q = emp(name + "_q", p.root, (0, -0.012, z + 0.002))
    slab(name + "_qcard", 0.082, 0.108, 0.0008, mat("card"), q, bevel=0.0003)
    T(q, "?", 0.096, 0, -0.034, 0.0008, red(), font="bold")
    p["qmark"] = fc.hidden(q)
    return p


def key_tags(p, f0, step=6):
    for i, t in enumerate(p["tags"]):
        fc.key_drop(t, f0 + i * step, height=0.07, dur=7)


def fill_days(p, count):
    for i in range(count):
        fc.set_shown(p["fills"][i], True)


def key_fill(p, f0, f1, count=6):
    step = (f1 - f0) / count
    for i, o in enumerate(p["fills"][:count]):
        a, b = int(round(f0 + i * step)), int(round(f0 + (i + 1) * step))
        fc.key_show(o, a)
        _key_scale_x(o, a, 0.001)
        _key_scale_x(o, max(a + 1, b), 1.0)


def key_qmark(p, f):
    fc.key_drop(p["qmark"], f, height=0.05)


# ----------------------------------------------------------------------------- the steel tape


def tape_measure(green_text="PROMISED: 40 BILLIONTHS OF A SECOND", red_text=None, name="tape"):
    """Pulled out along +X from its case at the left; root at desk height under the middle of the tape."""
    p = P(root=emp(name))
    x0, x1 = -0.285, 0.340
    tw = 0.046
    yellow = e2f.mat_plain("gpsc_tape_yellow", (0.80, 0.56, 0.035), rough=0.42, **{"Specular IOR Level": 0.25})
    slab(name + "_blade", x1 - x0 + 0.02, tw, 0.0006, yellow, p.root, (x0 + x1) / 2 - 0.01, 0, 0.0005)
    z = 0.0011
    g1 = x0 + 0.050
    p["green"] = _rect(p.root, x0 + 0.020, -tw / 2 + 0.0015, g1, tw / 2 - 0.0015, z + Z_PRINT, green(), name + "_green")
    rb = _bar(p.root, g1, x1 - 0.004, -tw / 2 + 0.0015, tw / 2 - 0.0015, z + Z_PRINT, red(), name + "_red")
    p["red"] = [fc.hidden(rb)]
    ink = Ink()
    k = 0
    x = g1
    while x < x1 - 0.004:
        L = 0.011 if k % 5 == 0 else 0.006
        ink.rect(x - 0.0004, tw / 2 - L, x + 0.0004, tw / 2 - 0.0005)
        ink.rect(x - 0.0004, -tw / 2 + 0.0005, x + 0.0004, -tw / 2 + L)
        x += 0.0085
        k += 1
    ink.build(name + "_ticks", mat("ink"), p.root, z + Z_INK * 1.8)
    # the end hook
    slab(name + "_hook", 0.004, tw + 0.004, 0.007, mat("steel"), p.root, x1 + 0.002, 0, 0.0, bevel=0.0006)
    slab(name + "_hookplate", 0.022, tw * 0.7, 0.0006, mat("steel"), p.root, x1 - 0.008, 0, 0.0016)
    for dy in (-0.008, 0.008):
        fc.disc(p.root, x1 - 0.008, dy, 0.0023, 0.0028, mat("dark_metal"), name=name + "_rivet")
    # the case
    body = _m("case", (0.028, 0.030, 0.034), 0.38)
    cx = x0 - 0.052
    outline = dp.rounded(0.108, 0.100, 0.030, 8)
    o = dp.plate(name + "_case", outline, 0.032, body, p.root, bevel=0.005)
    o.location = (cx, -0.008, 0.0)
    o = dp.plate(name + "_casecap", dp.rounded(0.076, 0.068, 0.024, 8), 0.004, yellow, p.root, bevel=0.0015)
    o.location = (cx, -0.008, 0.032)
    fc.disc(p.root, cx, -0.008, 0.0362, 0.016, body, name=name + "_hub")
    slab(name + "_lip", 0.014, tw + 0.010, 0.010, mat("dark_metal"), p.root, x0 + 0.002, 0, 0.0016, bevel=0.0015)
    slab(name + "_button", 0.034, 0.012, 0.014, yellow, p.root, cx + 0.008, 0.044, 0.010, bevel=0.003)
    # the words, on cards beside the blade
    def card(text, x, y, color, key):
        e = emp(f"{name}_{key}card", p.root, (x, y, 0.0))
        probe = fc.measure(text, 0.0215)
        cw = probe + 0.028
        slab(f"{name}_{key}slip", cw, 0.036, 0.0006, mat("card"), e, cw / 2, 0, 0)
        _rect(e, 0.0, -0.018, 0.007, 0.018, 0.0006 + Z_PRINT, color)
        T(e, text, 0.0215, 0.017, -0.006, 0.0006, mat("ink"), align="LEFT")
        fc.line(e, [(0.0035, -0.018), (0.0035, -0.052)] if y > 0 else [(0.0035, 0.018), (0.0035, 0.052)], 0.0009, color, 0.0006)
        return e

    p["green_card"] = card(green_text, x0 + 0.030, 0.076, green(), "g")
    if red_text:
        p["red_card"] = fc.hidden(card(red_text, x0 + 0.20, -0.076, red(), "r"))
    p["size"] = (x1 - x0 + 0.11, 0.15)
    return p


def show_tape(p):
    fc.set_shown(p["red"], True)
    if "red_card" in p:
        fc.set_shown(p["red_card"], True)


def key_tape(p, f0, f1):
    fc.key_wipe(p["red"], f0, f1)
    if "red_card" in p:
        fc.key_show(p["red_card"], f1)


# ----------------------------------------------------------------------------- planting calendar


def planting_calendar(name="plant"):
    w, h = 0.46, 0.27
    p = fc.sheet(name, w, h, "ivory", 0.0005)
    z = p["top"]
    slab(name + "_binding", w, 0.022, 0.003, mat("dark_metal"), p.root, 0, h / 2 - 0.004, 0, bevel=0.0008)
    x0, x1 = -0.208, 0.208
    T(p.root, "APRIL", 0.028, x0 + (x1 - x0) * 0.25, 0.078, z, mat("ink"))
    T(p.root, "MAY", 0.028, x0 + (x1 - x0) * 0.75, 0.078, z, mat("ink"))
    cw = (x1 - x0) / 8
    ink = Ink()
    for k in range(9):
        x = x0 + cw * k
        ink.rect(x - 0.0006, -0.095, x + 0.0006, 0.064 if k == 4 else 0.052)
    ink.rect(x0, 0.052, x1, 0.0532).rect(x0, -0.095, x1, -0.0938)
    for r in (0.018, -0.052):
        ink.rect(x0, r, x1, r + 0.0005)
    ink.build(name + "_grid", mat("ink_gray"), p.root, z + Z_PRINT)
    # where the window was
    wx0, wx1 = x0 + cw * 1.7, x0 + cw * 6.6
    fc.box_frame(p.root, (wx0 + wx1) / 2, -0.017, wx1 - wx0, 0.050, z + 0.00008, 0.0009, gray())
    holder = emp(name + "_win", p.root, (wx1, -0.017, z + 0.0004))       # anchored at its right end
    bar = _rect(holder, -(wx1 - wx0), -0.025, 0.0, 0.025, 0.0, green_pale(), name + "_bar")
    label = T(holder, "PLANTING", 0.027, -0.075, -0.0095, 0.0001, mat("ink"))
    p["window"], p["bar"], p["label"] = holder, bar, label
    line = emp(name + "_line", p.root, (x0 + 0.01, 0.0, z + 0.0014))
    _rect(line, -0.0016, -0.095, 0.0016, 0.056, 0.0, red())
    Ink().disc(0, 0.059, 0.0062, 24).build(name + "_knob", red(), line, 0.0)
    p["line"] = line
    p["span"] = (x0 + 0.01, x1 - 0.06, wx0, wx1)
    planting(p, 0.0)
    return p


def planting(p, t, frame=None):
    a, b, wx0, wx1 = p["span"]
    x = a + (b - a) * t
    full = wx1 - wx0
    left = max(wx0, x)
    s = max(0.001, min(1.0, (wx1 - left) / full))
    p["line"].location.x = x
    p["bar"].scale.x = s
    if frame is not None:
        p["line"].keyframe_insert("location", frame=frame)
        p["bar"].keyframe_insert("scale", frame=frame)


def key_planting(p, f0, f1, t0=0.05, t1=0.80, steps=10):
    for k in range(steps + 1):
        planting(p, t0 + (t1 - t0) * k / steps, int(round(f0 + (f1 - f0) * k / steps)))


# ----------------------------------------------------------------------------- days 1 to 30


def month_timeline(name="month"):
    bw, pitch = 0.0200, 0.0226
    gap = 0.024
    xs = -(pitch * 30 + gap) / 2
    w = pitch * 30 + gap + 0.026
    X = lambda d: xs + pitch * (d - 0.5) + (gap if d > 6 else 0.0)
    p = P(root=emp(name))
    split = xs + pitch * 6
    yu, yl = 0.052, -0.052
    trunk = lambda a, b, y, key: slab(f"{name}_{key}", b - a, 0.050, 0.0004, mat("ivory"), p.root, (a + b) / 2, y, 0)
    trunk(xs - 0.013, split + 0.004, 0.0, "trunk")
    trunk(split + 0.019, xs + gap + pitch * 14 + 0.010, yu, "upper")
    trunk(split + 0.019, xs + gap + pitch * 30 + 0.013, yl, "lower")
    z = 0.0004
    for y in (yu, yl):      # the fork: a paper neck to each branch
        a, b = (split + 0.002, 0.0), (split + 0.022, y)
        Ink().seg(a, b, 0.016).build(f"{name}_neck", mat("ivory"), p.root, z + (0.00003 if y > 0 else 0.00006))
        fc.line(p.root, [(split - 0.002, 0.0), (split + 0.021, y)], 0.0011, mat("ink"), z + 0.00012)

    def day(d, y, color, key):
        e = emp(f"{name}_{key}{d}", p.root, (X(d), y, z + 0.00018))
        _rect(e, -bw / 2, -0.021, bw / 2, 0.021, 0.0, color)
        T(e, str(d), 0.0145, 0, -0.0053, 0.00002, white_ink() if color in (red(), green()) else mat("ink"))
        return e

    def blank(d, y):
        fc.box_frame(p.root, X(d), y, bw, 0.042, z + 0.00008, 0.0008, gray())
        T(p.root, str(d), 0.0145, X(d), y - 0.0053, z, gray())

    for d in range(1, 7):
        blank(d, 0.0)
    for d in range(7, 15):
        blank(d, yu)
    for d in range(7, 31):
        blank(d, yl)
    p["green"] = day(1, 0.0, green(), "g")
    p["amber"] = [fc.hidden(day(d, 0.0, amber(), "a")) for d in range(2, 7)]
    p["upper"] = [fc.hidden(day(d, yu, red() if d == 14 else amber(), "u")) for d in range(7, 15)]
    p["lower"] = [fc.hidden(day(d, yl, amber(), "l")) for d in range(7, 31)]
    p["x_of"], p["y_of"] = X, (0.0, yu, yl)
    p["size"] = (w, 0.16)
    return p


def key_amber(p, f0, f1):
    fc.key_show(p["amber"], f0, step=max(1, (f1 - f0) // 5))


def key_fork(p, f0, f1):
    fc.key_show(p["upper"], f0, step=max(1, (f1 - f0) // 24))
    fc.key_show(p["lower"], f0, step=max(1, (f1 - f0) // 24))


def show_timeline(p, stage=2):
    if stage >= 1:
        fc.set_shown(p["amber"], True)
    if stage >= 2:
        fc.set_shown(p["upper"] + p["lower"], True)


# ----------------------------------------------------------------------------- calendars


def _ring(parent, x, y, z, r, seed):
    return fc.ring(parent, x, y, z, r, r * 0.86, red(), radius=0.0012, seed=seed)


def month_card(month="APRIL", year=2019, circled=(), marked=(), name="monthcard"):
    mi, fw, nd = dp.month_facts(month, year)
    w, h = 0.245, 0.225
    p = fc.sheet(name, w, h, "ivory", 0.0006)
    slab(name + "_pad", w - 0.004, h - 0.004, 0.004, mat("paper"), p.root, 0, -0.003, -0.0045)
    z = p["top"]
    _rect(p.root, -w / 2, h / 2 - 0.052, w / 2, h / 2, z + Z_PRINT, _m("calred", (0.20, 0.014, 0.012)))
    T(p.root, f"{MONTHS[mi]} {year}", 0.024, 0, h / 2 - 0.035, z + Z_PRINT, white_ink())
    for x in (-0.07, 0.07):
        dp.tube(name + "_ringbind", [(x, h / 2 - 0.012, z), (x, h / 2 + 0.002, z + 0.008), (x, h / 2 + 0.012, z - 0.002)], 0.0016, mat("steel"), p.root)
    gx0, cw = -w / 2 + 0.010, (w - 0.020) / 7
    gy, rh = h / 2 - 0.074, 0.0262
    for k, d in enumerate("SMTWTFS"):
        T(p.root, d, 0.0120, gx0 + cw * (k + 0.5), gy, z, mat("ink_red" if k == 0 else "ink_gray"))

    def cell(day):
        k = fw + day - 1
        return gx0 + cw * (k % 7 + 0.5), gy - 0.022 - rh * (k // 7)

    p["rings"], p["marks"] = {}, {}
    for d in range(1, nd + 1):
        x, y = cell(d)
        T(p.root, str(d), 0.0150, x, y - 0.0054, z + 0.0002, mat("ink"))
        if d in marked:
            o = _rect(p.root, x - cw * 0.46, y - rh * 0.44, x + cw * 0.46, y + rh * 0.44, z + Z_PRINT, _m("mark", (0.86, 0.54, 0.05)), f"{name}_mark{d}")
            p["marks"][d] = fc.hidden(o)
        if d in circled:
            p["rings"][d] = fc.hidden(_ring(p.root, x, y, z + 0.0002, 0.0150, d))
    p["cell"] = cell
    return p


def key_ring(p, f0, f1):
    fc.key_draw(list(p["rings"].values()), f0, f1)


def key_marks(p, f0, step=3):
    fc.key_show([p["marks"][d] for d in sorted(p["marks"])], f0, step=step)


def show_card(p):
    fc.set_shown(list(p["rings"].values()) + list(p["marks"].values()), True)


def date_pair(name="pair"):
    p = P(root=emp(name))
    p["leaves"] = []
    for i, (mon, day, x) in enumerate((("APRIL", "29", -0.110), ("JUNE", "1", 0.110))):
        e = emp(f"{name}_leaf{i}", p.root, (x, 0, 0), (0, 0, math.radians((2.5, -2.0)[i])))
        for k in range(4):
            slab(f"{name}_under{i}_{k}", 0.142, 0.150, 0.0012, mat("paper"), e, 0.0006 * (k % 2), -0.0012 * (3 - k), 0.0013 * k)
        z = 0.0052
        slab(f"{name}_top{i}", 0.142, 0.150, 0.0006, mat("ivory"), e, 0, 0, z)
        z += 0.0006
        _rect(e, -0.071, 0.031, 0.071, 0.075, z + Z_PRINT, _m("calred", (0.20, 0.014, 0.012)) if i == 0 else green())
        T(e, mon, 0.026, 0, 0.043, z + Z_PRINT, white_ink())
        T(e, day, 0.082, 0, -0.048, z, mat("ink"), font="serif")
        p["leaves"].append(e)
    b = fc.line(p.root, [(-0.110, -0.090), (-0.110, -0.108), (0.110, -0.108), (0.110, -0.090)], 0.0018, mat("ink_blue"), 0.0006)
    p["bracket"] = b
    p["size"] = (0.38, 0.22)
    return p


def key_pair(p, f0):
    fc.key_drop(p["leaves"][0], f0)
    fc.key_drop(p["leaves"][1], f0 + 10)
    fc.key_draw([p["bracket"]], f0 + 20, f0 + 34)


# ----------------------------------------------------------------------------- the invoice


SMALL = ["ASSUMED EVERY SATELLITE SYSTEM FAILED", "AN AVERAGE OVER 30 DAYS", "\u201cA ROUGH ORDER OF MAGNITUDE\u201d"]


def _tag(parent, text, color, x, y, z, ink_color, name):
    e = emp(name, parent, (x, y, z + 0.0002))
    tw = fc.measure(text, 0.0094) + 0.010
    _rect(e, 0, -0.0042, tw, 0.0105, 0.0, color)
    T(e, text, 0.0094, 0.005, -0.0002, 0.00002, ink_color, align="LEFT")
    return e


def _pencil(name="pencil"):
    """A wooden pencil whose point is at the origin, the shaft rising toward +X."""
    p = P(root=emp(name))
    ax = emp(name + "_axis", p.root, (0, 0, 0), (0, math.radians(-33), math.radians(-24)))
    y = _m("pencil_yellow", (0.80, 0.50, 0.02), 0.35)
    wood = _m("pencil_wood", (0.55, 0.33, 0.15), 0.7)
    for nm, prof, m in (("lead", [(0.0, 0.0), (0.004, 0.0012), (0.004, 0.0)], mat("ink_gray")),
                        ("cone", [(0.004, 0.0), (0.004, 0.0012), (0.018, 0.0042), (0.018, 0.0)], wood),
                        ("shaft", [(0.018, 0.0), (0.018, 0.0042), (0.130, 0.0042), (0.130, 0.0)], y),
                        ("band", [(0.130, 0.0), (0.130, 0.0045), (0.142, 0.0045), (0.142, 0.0)], mat("steel")),
                        ("eraser", [(0.142, 0.0), (0.142, 0.0042), (0.153, 0.0040), (0.154, 0.0)], _m("eraser", (0.62, 0.22, 0.22)))):
        o = e2f.lathe(f"{name}_{nm}", prof, 6 if nm == "shaft" else 18, dp.COL, [m])
        o.parent = ax
    return p


def invoice(name="invoice"):
    w, h = 0.300, 0.310
    p = fc.sheet(name, w, h, "paper", 0.0004)
    z = p["top"]
    L, R = -w / 2 + 0.018, w / 2 - 0.018
    T(p.root, "INVOICE", 0.0100, L, 0.134, z, mat("ink_gray"), align="LEFT")
    T(p.root, "ONE WEEK WITHOUT GPS", 0.0220, L, 0.107, z, mat("ink"), align="LEFT", font="serif", max_w=R - L)
    fc.rule(p.root, L, R, 0.097, z, 0.0015)
    T(p.root, "ESTIMATE", 0.0078, L, 0.086, z, mat("ink_gray"), align="LEFT")
    T(p.root, "AMOUNT", 0.0078, R, 0.086, z, mat("ink_gray"), align="RIGHT")
    for y in (0.081, 0.032, -0.012):
        fc.rule(p.root, L, R, y, z, 0.0005, mat("ink_gray"))
    fc.rule(p.root, L, R, -0.064, z, 0.0015)
    lines = []

    def rev(body, size, x, y, color, align="LEFT", font="bold", max_w=None, rough=0.85):
        return write_text(p.root, body, size, x, y, z, color, rough, align, font, max_w)

    ink = (0.010, 0.009, 0.010)
    # line 1
    t = _tag(p.root, "REAL \u00b7 2019", gold(), L, 0.063, z, mat("ink"), name + "_tag1")
    a = rev("U.S. ESTIMATE", 0.0108, L, 0.043, ink)
    b = rev("About $1 billion a day", 0.0150, R, 0.059, ink, "RIGHT", "serif", 0.152)
    c = rev("UP TO 50% MORE IN PLANTING SEASON", 0.0074, R, 0.040, (0.015, 0.12, 0.030), "RIGHT", "bold", 0.165)
    lines.append(dict(tag=t, texts=[a, b, c], reveal=[a[1], b[1], c[1]]))
    # line 2
    t = _tag(p.root, "REAL \u00b7 2023", gold(), L, 0.015, z, mat("ink"), name + "_tag2")
    a = rev("U.K. ESTIMATE \u00b7 SEVEN DAYS", 0.0105, L, -0.005, ink, max_w=0.150)
    b = rev("\u00a37.6 billion", 0.0210, R, 0.002, ink, "RIGHT", "serif")
    lines.append(dict(tag=t, texts=[a, b], reveal=[a[1], b[1]]))
    # line 3
    t = _tag(p.root, "SCENARIO", blue(), L, -0.029, z, white_ink(), name + "_tag3")
    a = rev("OURS: MILDER", 0.0115, L, -0.050, ink)
    arcs = emp(name + "_arcs", p.root, (-0.032, -0.042, z + 0.0002))
    for i in range(5):
        m = gray() if i == 0 else gold()
        x = i * 0.0185
        Ink().circle(x, -0.004, 0.0078, 0.0015, 16, 25, 155).build(f"{name}_arc{i}", m, arcs, 0.0)
        _rect(arcs, x - 0.0022, 0.0052, x + 0.0022, 0.0096, 0.00002, m)
    lines.append(dict(tag=t, texts=[a], reveal=[a[1]], arcs=arcs))
    p["lines"] = lines
    b = rev("Billions", 0.0240, R, -0.047, (0.070, 0.070, 0.080), "RIGHT", "italic", rough=0.35)
    p["pencil_text"] = b
    p["pencil"] = _pencil(name + "_pencil")
    p["pencil"].root.parent = p.root
    ox = b[0]["x0"] + b[0].location.x
    p["pencil_span"] = (ox, b[0]["x1"] + b[0].location.x, -0.043)
    p["pencil"].root.location = (p["pencil_span"][1] + 0.003, -0.046, z + 0.001)
    fc.set_shown(p["pencil"].root, False)
    # the small print
    p["small"] = []
    for i, s in enumerate(SMALL):
        y = -0.084 - 0.0170 * i
        T(p.root, "*", 0.0085, L, y - 0.0012, z, red(), align="LEFT")
        p["small"].append(T(p.root, s, 0.0070, L + 0.0085, y, z, mat("ink"), align="LEFT"))
    T(p.root, "*", 0.0150, R - 0.0005 + 0.006, 0.061, z, red())
    p["small_at"] = [(L + 0.066, -0.081 - 0.017 * i) for i in range(3)]
    set_lines(p, 0)
    return p


def set_lines(p, n):
    for i, ln in enumerate(p["lines"]):
        on = i < n
        fc.set_shown([ln["tag"]] + ([ln["arcs"]] if "arcs" in ln else []), on)
        for s in ln["reveal"]:
            s.default_value = 1.0 if on else 0.0
    p["pencil_text"][1].default_value = 1.0 if n >= 3 else 0.0
    fc.set_shown(p["pencil"].root, n >= 3)


def key_line(p, i, f0, f1):
    ln = p["lines"][i]
    fc.key_show([ln["tag"]] + ([ln["arcs"]] if "arcs" in ln else []), f0)
    n = len(ln["reveal"])
    step = (f1 - f0) / n
    for k, s in enumerate(ln["reveal"]):
        _key_reveal(s, int(round(f0 + step * k)), int(round(f0 + step * (k + 1))))


def key_pencil(p, f0, f1):
    a, b, y = p["pencil_span"]
    root = p["pencil"].root
    fc.key_show(root, f0 - 8)
    _key_reveal(p["pencil_text"][1], f0, f1)
    z = root.location.z
    root.location = (a, y, z + 0.03)
    root.keyframe_insert("location", frame=f0 - 8)
    n = max(4, (f1 - f0) // 3)
    for k in range(n + 1):
        root.location = (a + (b - a) * k / n, y + (0.004 if k % 2 else -0.004), z)
        root.keyframe_insert("location", frame=int(round(f0 + (f1 - f0) * k / n)))


# ----------------------------------------------------------------------------- the magnifying glass


def magnifier(radius=0.064, height=0.048, name="glass"):
    """A biconvex lens of real glass `height` above the paper, in a brass rim with a dark wooden handle."""
    p = P(root=emp(name))
    R = 0.150                       # radius of curvature of both faces: focal length about 0.15 m
    lens = emp(name + "_lens", p.root, (0, 0, height))
    sag = R - math.sqrt(R * R - radius * radius)
    half = sag + 0.0006
    n = 18
    prof = [(-half + (R - math.sqrt(R * R - (radius * k / n) ** 2)), radius * k / n) for k in range(n + 1)]
    prof += [(half - (R - math.sqrt(R * R - (radius * k / n) ** 2)), radius * k / n) for k in range(n, -1, -1)]
    glass = dp.mat_clear("gpsc_lens", (1.0, 1.0, 1.0), 1.5)
    o = dp.vlathe(name + "_glass", prof, 96, [glass], parent=lens)
    o.name = name + "_glass"
    brass = mat("brass")
    dp.tube(name + "_rim", [((radius + 0.003) * math.cos(2 * math.pi * k / 32), (radius + 0.003) * math.sin(2 * math.pi * k / 32), 0.0) for k in range(32)], 0.0042, brass, lens, cyclic=True)
    ang = math.radians(-38)
    d = Vector((math.cos(ang), math.sin(ang), 0))
    a = d * (radius + 0.005)
    b = d * (radius + 0.030)
    c = d * (radius + 0.135)
    c.z = -height + 0.011
    b.z = -0.006
    dp.tube(name + "_neck", [a, b], 0.0055, brass, lens, smooth=False)
    dp.tube(name + "_handle", [b, c], 0.0095, mat("wood_mid"), lens, smooth=False)
    dp.tube(name + "_ferrule", [b - (b - a) * 0.12, b + (c - b) * 0.08], 0.0100, brass, lens, smooth=False)
    p["lens"] = lens
    p["size"] = (radius * 2, radius * 2)
    return p


def move_glass(p, x, y, frame=None):
    p.root.location.x, p.root.location.y = x, y
    if frame is not None:
        p.root.keyframe_insert("location", frame=frame)


def key_glass(p, path):
    for f, x, y in path:
        move_glass(p, x, y, f)


# ----------------------------------------------------------------------------- the trade slip, the puck


def trade_slip(stamp="10:15:03.482917", name="trade"):
    w, h = 0.235, 0.165
    p = fc.sheet(name, w, h, "ivory", 0.0005)
    for k in range(3):
        slab(f"{name}_under{k}", w, h, 0.0005, mat("paper"), p.root, 0.004 * (3 - k), -0.003 * (3 - k), -0.0022 + 0.0007 * k, turn=1.6 * (3 - k))
    z = p["top"]
    L, R = -w / 2 + 0.016, w / 2 - 0.016
    T(p.root, "TRADE RECORD", 0.0140, L, 0.054, z, mat("ink"), align="LEFT")
    fc.rule(p.root, L, R, 0.045, z, 0.0012)
    for i, (lab, val) in enumerate((("SHARES", "100"), ("PRICE", "41.27"))):
        y = 0.027 - 0.022 * i
        T(p.root, lab, 0.0100, L, y, z, mat("ink_gray"), align="LEFT")
        T(p.root, val, 0.0125, R, y, z, mat("ink"), align="RIGHT", font="mono")
        fc.rule(p.root, L, R, y - 0.006, z, 0.0004, mat("ink_gray"))
    T(p.root, "TIME", 0.0100, L, -0.024, z, mat("ink_gray"), align="LEFT")
    p["stamp"] = write_text(p.root, stamp, 0.0225, 0.0, -0.058, z + 0.0002, (0.42, 0.012, 0.010), font="mono", max_w=w - 0.040, reveal=0.0)
    fr = Ink().frame(-w / 2 + 0.010, -0.068, w / 2 - 0.010, -0.032, 0.0017).build(name + "_stampframe", red(), p.root, z + Z_PEN)
    p["frame"] = fc.hidden(fr)
    return p


def show_stamp(p):
    p["stamp"][1].default_value = 1.0
    fc.set_shown(p["frame"], True)


def key_timestamp(p, f0, f1):
    fc.key_show(p["frame"], f0)
    _key_reveal(p["stamp"][1], f0, f1)


def puck_free(name="puck"):
    p = P(root=emp(name))
    white = e2f.mat_plain("gpsc_radome", (0.62, 0.63, 0.62), rough=0.32)
    black = mat("matte_black")
    dp.vlathe(name + "_base", [(0.0, 0.0), (0.0, 0.056), (0.004, 0.060), (0.018, 0.060), (0.020, 0.056), (0.020, 0.0)], 64, [mat("alu")], parent=p.root)
    dp.vlathe(name + "_gasket", [(0.020, 0.0), (0.020, 0.0545), (0.023, 0.0545), (0.023, 0.0)], 64, [black], parent=p.root)
    prof = [(0.023, 0.0), (0.023, 0.053)] + [(0.030 + 0.030 * math.sin(math.radians(a)), 0.053 * math.cos(math.radians(a))) for a in range(0, 91, 6)]
    dp.vlathe(name + "_dome", prof, 64, [white], parent=p.root)
    dp.tube(name + "_plug", [(-0.052, 0.012, 0.010), (-0.078, 0.018, 0.010)], 0.0080, mat("steel"), p.root, smooth=False)
    dp.tube(name + "_cable", [(-0.076, 0.018, 0.010), (-0.115, 0.030, 0.006), (-0.150, 0.075, 0.0045), (-0.115, 0.135, 0.0045),
                              (-0.020, 0.150, 0.0045), (0.085, 0.175, 0.0045), (0.25, 0.165, 0.0045), (0.55, 0.20, 0.0045)], 0.0042, black, p.root)
    tag = emp(name + "_tag", p.root, (0.115, -0.055, 0.0005), (0, 0, math.radians(-9)))
    outline = [(-0.066, -0.010), (-0.046, -0.034), (0.066, -0.034), (0.066, 0.034), (-0.046, 0.034), (-0.066, 0.010)]
    dp.plate(name + "_tagpaper", outline, 0.0012, mat("manila"), tag)
    fc.disc(tag, -0.052, 0.0, 0.00135, 0.0052, mat("dark_metal"), name=name + "_hole")
    Ink().circle(-0.052, 0.0, 0.0065, 0.0016, 24).build(name + "_eyelet", mat("steel"), tag, 0.0015)
    T(tag, "FREE", 0.036, 0.010, -0.0128, 0.0012, mat("ink"))
    a = -9 * math.pi / 180
    hole = (0.115 - 0.052 * math.cos(a), -0.055 - 0.052 * math.sin(a))
    dp.tube(name + "_string", [(hole[0], hole[1], 0.0022), (0.052, -0.052, 0.004), (0.040, -0.048, 0.012), (0.042, -0.040, 0.019)], 0.0009, mat("string_red"), p.root)
    p["tag"] = tag
    p["size"] = (0.34, 0.24)
    return p


# ----------------------------------------------------------------------------- states, views


def view_of(target, width_m, elev=62, az=90, lens=55):
    d = width_m * lens / 36.0
    e = math.radians(elev)
    return (target, az, d * math.cos(e), d * math.sin(e), lens)


def camera(name, target, az, dist, height, lens=55, fstop=8.0, shift=-0.045):
    return desk.camera(name, target, az, dist, height, lens, fstop, shift)


def _v(name, x, y, width, elev=62, az=90, lens=55, fstop=8.0):
    t, az, dist, height, lens = view_of((x, y, desk.DESK_Z), width, elev, az, lens)
    return (name, t, az, dist, height, lens, fstop)


AT = -0.11      # the props' middle line on the desk (y)


def layout_week(D):
    p = week_strip().at(0.0, AT, D["top"] + 0.0004, turn=1.2)
    for t in p["tags"]:
        fc.set_shown(t, True)
    return {"week": p}


def layout_week7(D):
    return {"week": week_strip(7).at(0.0, AT, D["top"] + 0.0004, turn=-1.5)}


def layout_six(D):
    p = week_strip(7, labels=["1", "2", "3", "4", "5", "6", "7"]).at(0.0, AT, D["top"] + 0.0004, turn=0.8)
    fill_days(p, 6)
    return {"week": p}


def layout_qmark(D):
    p = week_strip().at(0.0, AT, D["top"] + 0.0004, turn=-1.0)
    fc.set_shown(p["qmark"], True)
    return {"week": p}


def layout_tape(D):
    p = tape_measure().at(0.02, AT, D["top"] + 0.0002, turn=2.0)
    show_tape(p)
    return {"tape": p}


def layout_plant(D):
    p = planting_calendar().at(0.0, AT, D["top"] + 0.0004, turn=1.0)
    planting(p, 0.42)
    pn = dp.pen()
    pn.at(0.29, -0.17, D["top"], turn=80)
    return {"plant": p}


def layout_timeline(D):
    p = month_timeline().at(0.0, AT, D["top"] + 0.0004, turn=0.8)
    show_timeline(p, 2)
    return {"timeline": p}


def layout_years(D):
    p = month_card("APRIL", 2019, circled=(6,), name="cal_years").at(0.0, AT, D["top"] + 0.0052, turn=-2.5)
    show_card(p)
    pn = dp.pen()
    pn.at(0.17, -0.15, D["top"], turn=68)
    return {"card": p}


def layout_april(D):
    p = month_card("APRIL", 2019, circled=(6,), marked=tuple(range(7, 18)), name="cal_april").at(0.0, AT, D["top"] + 0.0052, turn=2.0)
    show_card(p)
    return {"card": p}


def layout_month(D):
    return {"pair": date_pair().at(0.0, AT + 0.01, D["top"] + 0.0002, turn=-1.0)}


def layout_invoice(D):
    p = invoice().at(0.0, AT + 0.005, D["top"] + 0.0004, turn=1.0)
    set_lines(p, 3)
    return {"invoice": p}


def layout_fine(D):
    p = invoice().at(0.0, AT + 0.005, D["top"] + 0.0004, turn=1.0)
    set_lines(p, 1)
    g = magnifier().at(0.0, 0.0, D["top"] + 0.0008)
    a = math.radians(1.0)
    x, y = p["small_at"][1]
    move_glass(g, x * math.cos(a) - y * math.sin(a), AT + 0.005 + x * math.sin(a) + y * math.cos(a))
    return {"invoice": p, "glass": g}


def layout_trade(D):
    p = trade_slip().at(0.0, AT, D["top"] + 0.0024, turn=-3.0)
    show_stamp(p)
    return {"slip": p}


def layout_puck(D):
    return {"puck": puck_free().at(-0.03, AT + 0.0, D["top"], turn=0.0)}


LAYOUTS = {"WEEK": layout_week, "WEEK7": layout_week7, "SIX": layout_six, "QMARK": layout_qmark, "TAPE": layout_tape,
           "PLANT": layout_plant, "TIMELINE": layout_timeline, "YEARS": layout_years, "APRIL": layout_april,
           "MONTH": layout_month, "INVOICE": layout_invoice, "FINE": layout_fine, "TRADE": layout_trade, "PUCK": layout_puck}

VIEWS = {
    "WEEK": [_v("strip", 0.0, AT, 0.62, 62), _v("close", -0.16, AT, 0.36, 56, 82, fstop=5.6)],
    "WEEK7": [_v("blank", 0.0, AT, 0.60, 62)],
    "SIX": [_v("six", 0.0, AT, 0.59, 64, 93)],
    "QMARK": [_v("q", 0.0, AT, 0.66, 56, 87)],
    "TAPE": [_v("tape", -0.01, AT, 0.79, 58, 90), _v("green", -0.21, AT + 0.02, 0.44, 56, 80, fstop=5.6)],
    "PLANT": [_v("plant", 0.01, AT, 0.58, 64)],
    "TIMELINE": [_v("fork", 0.0, AT, 0.75, 68), _v("start", -0.24, AT, 0.36, 60, 84, fstop=5.6)],
    "YEARS": [_v("cal", 0.01, AT + 0.012, 0.48, 60, 86)],
    "APRIL": [_v("cal", 0.0, AT + 0.012, 0.47, 62, 94)],
    "MONTH": [_v("pair", 0.0, AT, 0.54, 60)],
    "INVOICE": [_v("full", 0.0, AT + 0.012, 0.64, 66, 90), _v("line1", 0.0, AT + 0.055, 0.37, 64, 87)],
    "FINE": [_v("glass", -0.035, AT - 0.092, 0.33, 74, 90, fstop=22), _v("close", -0.075, AT - 0.095, 0.23, 76, 90, fstop=22)],
    "TRADE": [_v("slip", 0.0, AT, 0.40, 60, 94)],
    "PUCK": [_v("puck", 0.0, AT, 0.46, 34, 92, fstop=5.6)],
}


def build_gpscharts(state_name, D=None):
    """Lay one state's props on a built desk (builds the desk when D is None). Returns D's keys plus the parts."""
    if D is None:
        D = desk.build_desk(None, dressing="back", mug_at=(-0.42, 0.14), calendar=False, planner=False, shelf=False)
    out = dict(D)
    out.update(LAYOUTS[state_name](D))
    return out


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "gpscharts.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "INVOICE"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    desk.daylight_world(scene)
    build_gpscharts(STATE)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views])
