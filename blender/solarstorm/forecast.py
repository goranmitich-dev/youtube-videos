"""Solar Superstorm (video 16, photoreal remake): the forecaster's desk papers and instruments. Sizes in meters.

The room is New Glenn's desk, unchanged (desk.build_desk). In a chapter file:

    import desk, desk_props as dp, forecast as fc
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False)   # FIRST (no New Glenn wall pages)
    c = fc.forecast_card().at(0.0, -0.12, D["top"] + 0.0004, turn=2)
    # or a ready-made layout:  parts = fc.build_forecast("MISSION", D)

Every prop returns a desk_props.P (dict): p.root (place with p.at(x, y, z, turn)), p["size"] = (w, h) and the parts.
Flat props: X right, Y up the page, Z out of the paper; put them at z = D["top"] + 0.0004, +0.0008 per layer.
Standing props (flip_calendar, desk_clock, scale bar pins, chair, desk_display) stand at z = D["top"], front to -Y.
Cameras: fc.view_of(target, width_m, elev=58, az=90, lens=55) -> (target, az, dist, height, lens) for desk.camera.
build_desk(dressing=...) makes its own lamp/laptop/etc. The world: desk.daylight_world(scene).

GENERIC MAKERS
  card(lines, w=.24, h=None, size=.018, paper="card", marked=False)  lines: str or (str, size_factor, ink) -> p["lines"], p["bands"] (hidden unless marked)
  form(title, fields, w=.24, h=None)   fields = [(label, value)], value None = blank box. p["values"] (text or None),
        p["boxes"], p["blank_at"] [(x, y) sheet coords of each blank], p["pulse"] [material Value sockets]
  report(lines, w=.216, h=.279)        a bound cover; p["lines"]
  tag(text, gold=False, w=None, h=.036)  p["text"] (gold: foil)
  quote_card(text, source, w=.30, h=.17)  p["lines"], p["bands"] (highlighter, hidden; key_wipe), p["source"]
  highlight(p, text_obj, z=None)       a hidden highlighter band behind a text of prop p (key_wipe reveals it)

PIECES (shot numbers from storyboard-v2.md)
  scenario_card() 5      p["tags"] six gold REAL tags, p["years"] six texts (hidden; key_stamp one by one), p["scenario"]
  forecast_card() 19 42  p["blank_at"][0], p["pulse"][0] (Value "pulse", 0..1; key_pulse(p, f0, f1))
  mission_card() 32      p["lines"]
  flip_calendar(labels) 32 91   p["pages"]; key_flips(p, f0, f1, count=None, dur=6); set_flipped(p, n)
  timesheet() 32 beat    p["stamp"] OVERTIME APPROVED (hidden), p["rows"]; the HOURS column runs off the page to -Y
  bulletin() 33          p["arrival"] "~4 a.m." (hidden; key_show), p["bands"]
  binder(open_deg=0) 35 117 126 134   p["hinge"]; key_open(p, f0, f1) / set_open(p, deg); p["tab"]
  study_report() 117     report(["100-YEAR STORM", "vs", "OUR SYSTEM"])
  ops_checklist() / dispatch_board() 41   p["ticks"] [curve] (hidden; key_draw)
  compass() 42 47 127    needle(p, deg, frame=None): 0 = N, 180 = S (clockwise). key_swing(p, f0, f1), key_lock(p, f0, f1),
                         key_press(p, f0, f1). The stop peg is just past S (p["stop"]). Radius .095.
  dial_timer() 48 49 127 timer(p, minutes, frame=None) (Value "minutes" + hand); key_timer(p, f0, f1, m0, m1)
  compare_strips() 50    p["bars"] [18 HOURS, 15 MINUTES] (key_wipe), p["ring"] around the short one (hidden; key_draw)
  storm_scale() 61       p["pointer"], p["step_y"] [5], p["pulse"] (Value "pulse" on the bottom step; key_pulse)
  fix_map() 66           circle(p, radius_m, frame=None) (0 hides it; max about .085), p["dot"]
  dealer_notice() 68     p["bands"] behind EXTREMELY / COMPROMISED (hidden; key_wipe)
  failure_card(1|2) 85 86   card 1: p["ticks"] FAST WIDE FIXABLE (hidden; key_draw)
  order_form() 91        p["bands"] behind DELIVERY (hidden)
  scale_bar() 92-96 104  0.70 m wood and brass; p["x_of"](t) t 0..1. p["pin"](t, text=None, hand=False, color="pin_red",
                         name=...) -> P (parented to the bar; drop it with key_drop(q.root, f)); token(p, t=.97) transformer
  lloyds_report() 93, nerc_report() 97
  bar_card(heights=(.45, 1.0), labels=(...), title="") 100 122   p["bars"] (key_grow(p["bars"], f0, f1)), p["labels"]
  test_form() 101        p["blank_at"]
  baker_quote() 112
  prob_dial() 113        shade(p, lo, hi, frame=None) percent on a 0..20 scale (Values "lo","hi"); p["flags"] [lo, hi] hidden
  invite() 114           p["accept"], p["decline"]
  desk_clock(h, m) 83 124   clock(p, hours, minutes, frame=None); hours are NOT wrapped, so keying (28, 0) then
                         (10, 4) runs the hands backward. key_clock(p, f0, f1, (h0, m0), (h1, m1))
  number_token(n) 124    p["tick"] (hidden; key_draw)
  stopwatch() 84 121     stopwatch(p, seconds, frame=None); key_stopwatch(p, f0, f1, s0, s1)
  desk_display(), chair(), dawn_light(scene, D) 134

ANIMATION  key_wipe(bands, f0, f1), key_draw(curves, f0, f1), key_show(objs, f0, step=0), key_hide, key_stamp(o, f),
  key_move(o, f0, f1, dx, dy, dz, turn), key_drop(o, f, height=.06, dur=8), set_shown(objs, on)

LAYOUTS / STATES  LAYOUTS[state](D) -> parts dict (also layout_<state>); VIEWS[state] -> list of
  (name, target, az, dist, height, lens, fstop). build_forecast(state, D) lays one state on a built desk.
  SCENARIO FORECAST MISSION TIMESHEET BULLETIN BINDER BINDER_OPEN STUDY READY COMPASS TIMER STRIPS SCALE MAP NOTICE
  FAILURE ORDER BAR BAR_PINS REPORTS BARS TEST QUOTE DIAL INVITE REPLAY STOPWATCH DAWN
Stills:  "$B" -b --factory-startup -P blender/solarstorm/forecast.py -- out.blend --state ALL|NAME,NAME
(frame = view index in printed order). Fonts are packed into the .blend.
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

LQ, RQ, AP, DOT = "\u201c", "\u201d", "\u2019", "\u00b7"


# ----------------------------------------------------------------------------- materials and animation


def col_mat(name, color, rough=0.8, **extra):
    key = "solar_" + name
    m = dp._MATS.get(key)
    if m is None:
        e = dict(dp.MATTE)
        e.update(extra)
        m = dp._MATS[key] = e2f.mat_plain(key, color, rough=rough, **e)
    return m


def hl():
    return col_mat("highlighter", (0.93, 0.72, 0.010))


def _value(nd, name, v):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def _pulse_mat(name, base, lit):
    """A paper color that turns to `lit` as its Value node "pulse" goes 0 -> 1. Returns (material, socket)."""
    m, nd, bsdf = e2f.material(name, Roughness=0.85, **dp.MATTE)
    v = _value(nd, "pulse", 0.0)
    nd.set(bsdf, "Base Color", nd.mix(v, e2f.rgba(*base), e2f.rgba(*lit)))
    nd.set(bsdf, "Emission Color", e2f.rgba(*lit))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", v, 0.18))
    return m, v


def _list(o):
    return o if isinstance(o, (list, tuple)) else [o]


def _family(o):
    return [o] + list(o.children_recursive)


def set_shown(objs, on=True):
    for o in _list(objs):
        for c in _family(o):
            c.hide_render = c.hide_viewport = not on


def hidden(o):
    set_shown(o, False)
    return o


def _hide_key(o, frame, hide):
    for path in ("hide_render", "hide_viewport"):
        setattr(o, path, hide)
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
        key_show(b, int(round(f)) + 1)
        for fr, v in ((int(round(f)), 0.001), (int(round(g)), 1.0)):
            b.scale.x = v
            b.keyframe_insert("scale", frame=fr)
        f = g


def key_grow(bars, f0, f1):
    """Upright bars of a bar_card rise together from their base."""
    for b in _list(bars):
        for fr, v in ((f0, 0.001), (f1, 1.0)):
            b.scale.y = v
            b.keyframe_insert("scale", frame=fr)


def key_draw(curves, f0, f1, together=False):
    curves = _list(curves)
    total = sum(c["len"] for c in curves) or 1.0
    f = float(f0)
    for c in curves:
        g = float(f1) if together else f + (f1 - f0) * c["len"] / total
        a = int(round(f0 if together else f))
        key_show(c, a + 1)
        for fr, v in ((a, 0.0), (int(round(g)), 1.0)):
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


def key_pulse(p, f0, f1, period=24, i=0):
    """Pulse a highlight (forecast blank field, storm scale bottom step) between f0 and f1."""
    s = p["pulse"][i]
    f, k = f0, 0
    while f <= f1:
        e2f.key_socket(s, f, float(k % 2))
        f += period // 2
        k += 1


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
    out, ln = [], ""
    for word in body.split():
        trial = (ln + " " + word).strip()
        if ln and measure(trial, size, font) > width:
            out.append(ln)
            ln = word
        else:
            ln = trial
    return out + [ln]


def band(parent, x0, x1, y0, y1, z, material=None, name="band"):
    """A flat bar whose origin is its left end, so scale.x wipes it on."""
    o = Ink().rect(0, y0, x1 - x0, y1).build(name, material or hl(), parent, z + Z_PRINT * 0.7)
    o.location.x = x0
    o["len"] = x1 - x0
    return o


def highlight(p, text, z=None, material=None):
    x0, x1, _, _ = dp.text_box(text)
    s = text.data.size
    x, y = text.location.x, text.location.y
    z = text.location.z - Z_INK if z is None else z
    return hidden(band(text.parent, x + x0 - s * 0.2, x + x1 + s * 0.2, y - s * 0.24, y + s * 0.92, z, material))


def line(parent, pts, radius, m, z, name="pen"):
    o = dp.tube(name, [(x, y, 0.0) for x, y in pts], radius, m, parent, smooth=False)
    o.location = (0, 0, z + Z_PEN + radius * 0.6)
    o.data.bevel_factor_mapping_end = "SPLINE"
    o["len"] = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    return o


def tick(parent, x, y, z, s, m=None):
    return line(parent, [(x - 0.42 * s, y + 0.05 * s), (x - 0.12 * s, y - 0.34 * s), (x + 0.55 * s, y + 0.55 * s)], s * 0.07, m or mat("ink_blue"), z, "tick")


def ring(parent, x, y, z, rx, ry, m=None, radius=0.0009, seed=3):
    rnd = random.Random(seed)
    pts = []
    for k in range(43):
        a = math.radians(100 + 360.0 * k / 38)
        s = 1.05 - 0.08 * k / 42 + rnd.uniform(-0.012, 0.012)
        pts.append((x + rx * s * math.cos(a), y + ry * s * math.sin(a)))
    return line(parent, pts, radius, m or mat("ink_red"), z, "ring")


def sheet(name, w, h, material="paper", t=T_SHEET):
    p = P(root=emp(name))
    p["sheet"] = slab(name, w, h, t, mat(material), p.root)
    p["size"] = (w, h)
    p["top"] = t
    return p


def rule(parent, x0, x1, y, z, w=0.0008, m=None):
    return Ink().rect(x0, y, x1, y + w).build("rule", m or mat("ink"), parent, z + Z_PRINT)


def box_frame(parent, cx, cy, w, h, z, lw=0.0009, m=None):
    ink = Ink().frame(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, lw)
    return ink.build("box", m or mat("ink"), parent, z + Z_PRINT)


def bars_text(parent, x0, x1, y_top, y_bottom, z, seed=1, pitch=0.0095, h=0.0034):
    ink = Ink()
    dp._body_lines(ink, x0, x1, y_top, y_bottom, pitch, h, random.Random(seed))
    return ink.build("body", mat("ink_gray"), parent, z + Z_PRINT)


def disc(parent, x, y, z, r, m, n=64, name="disc"):
    return Ink().disc(x, y, r, n).build(name, m, parent, z)


def cyl(name, r, h, parent, m, x=0.0, y=0.0, z=0.0, n=48, bevel=0.0012):
    b = min(bevel, h * 0.4, r * 0.4)
    prof = [(0.0, 0.0), (0.0, r - b), (b, r), (h - b, r), (h, r - b), (h, 0.0)]
    return dp.vlathe(name, prof, n, [m], parent=parent, loc=(x, y, z))


# ----------------------------------------------------------------------------- generic makers


def card(lines, w=0.24, h=None, size=0.018, paper="card", marked=False, name="card"):
    """A card with centered lines. An item may be a str or (str, size factor, ink material name)."""
    rows = []
    for it in lines:
        t_ = (it,) if isinstance(it, str) else tuple(it)
        body, k, ink = t_ + (1.0, None)[len(t_) - 1:]
        s = size * k
        rows += [(ln, s, ink) for ln in wrap(body, s, w - 0.03)]
    total = sum(s * 1.45 for _, s, _ in rows)
    h = h or total + 0.04
    p = sheet(name, w, h, paper, T_CARD)
    r, z = p.root, T_CARD
    y = total / 2
    p["lines"], p["bands"] = [], []
    for ln, s, ink in rows:
        t = T(r, ln, s, 0.0, y - s * 1.08, z, mat(ink) if ink else None, max_w=w - 0.03)
        p["lines"].append(t)
        b = highlight(p, t, z)
        if marked:
            set_shown(b, True)
        p["bands"].append(b)
        y -= s * 1.45
    return p


def form(title, fields, w=0.24, h=None, name="form", size=0.0105):
    """A plain form: title, then (label, value) rows, each value in a box; value None leaves the box blank."""
    row = 0.034
    h = h or 0.052 + row * len(fields) + 0.006
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.014, w / 2 - 0.014
    p["title"] = T(r, title, 0.0145, x0, h / 2 - 0.026, z, align="LEFT", max_w=x1 - x0)
    rule(r, x0, x1, h / 2 - 0.035, z, 0.0012)
    p["values"], p["boxes"], p["blank_at"], p["pulse"], p["labels"] = [], [], [], [], []
    for i, (label, value) in enumerate(fields):
        y = h / 2 - 0.056 - row * i
        p["labels"].append(T(r, label, size, x0, y - size * 0.36, z, align="LEFT", max_w=(x1 - x0) * 0.46))
        bx, bw = x0 + (x1 - x0) * 0.74, (x1 - x0) * 0.52
        if value is None:
            m, v = _pulse_mat(f"{name}_blank{i}", (0.66, 0.66, 0.64), (0.95, 0.55, 0.02))
            slab(f"{name}_fill", bw, 0.026, 0.00005, m, r, bx, y, z + Z_PRINT * 0.5)
            p["pulse"].append(v)
            p["blank_at"].append((bx, y))
            p["boxes"].append(box_frame(r, bx, y, bw, 0.026, z + 0.0001, 0.0016))
            p["values"].append(None)
        else:
            p["boxes"].append(box_frame(r, bx, y, bw, 0.026, z, 0.0006, mat("ink_gray")))
            p["values"].append(T(r, value, size * 1.1, bx, y - size * 0.4, z, mat("ink_blue"), max_w=bw - 0.01))
    return p


def report(lines, w=0.216, h=0.279, name="report", color="navy", size=0.0225):
    """A bound report cover: plain type, a colored binding strip, no marks."""
    t = 0.008
    p = P(root=emp(name))
    r = p.root
    slab(name + "_pages", w - 0.004, h - 0.004, t, mat("paper"), r, 0.001, 0)
    slab(name + "_cover", w, h, T_CARD, mat("ivory"), r, 0, 0, t)
    z = t + T_CARD
    slab(name + "_binding", 0.016, h, 0.0008, mat(color), r, -w / 2 + 0.008, 0, z - 0.0003)
    x0, width = -w / 2 + 0.030, w - 0.044
    rule(r, x0, x0 + width, h / 2 - 0.040, z, 0.006, mat(color))
    y = h / 2 - 0.058
    p["lines"] = []
    for i, body in enumerate(lines):
        s = size if i == 0 else size * 0.72
        for ln in wrap(body, s, width):
            p["lines"].append(T(r, ln, s, x0, y - s * 0.72, z, align="LEFT", max_w=width))
            y -= s * 1.35
        y -= 0.014
    rule(r, x0, x0 + width * 0.6, -h / 2 + 0.040, z, 0.003, mat("ink_gray"))
    rule(r, x0, x0 + width * 0.4, -h / 2 + 0.030, z, 0.003, mat("ink_gray"))
    p["size"], p["top"] = (w, h), z
    return p


def tag(text, gold=False, w=None, h=0.036, size=0.0145, name="tag"):
    w = w or measure(text, size) + 0.034
    p = P(root=emp(name))
    r = p.root
    outline = [(-w / 2 + 0.012, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2 + 0.012, h / 2), (-w / 2, 0)]
    m = col_mat("goldfoil", (0.80, 0.55, 0.14), rough=0.38, metallic=0.75, **{"Specular IOR Level": 0.5}) if gold else mat("card")
    dp.plate(name, outline, 0.0012, m, r, bevel=0.0003)
    z = 0.0012
    disc(r, -w / 2 + 0.010, 0, z + Z_PRINT, 0.0028, mat("black"), 16)
    p["text"] = T(r, text, size, 0.005, -size * 0.36, z, max_w=w - 0.028)
    p["size"], p["top"] = (w, h), z
    return p


def quote_card(text, source="", w=0.30, h=0.17, size=0.017, name="quote"):
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    s = size
    while True:
        lines = wrap(text, s, w - 0.040)
        if len(lines) * s * 1.5 <= h - 0.060 or s < 0.008:
            break
        s *= 0.95
    y = 0.012 + len(lines) * s * 1.5 / 2
    p["lines"], p["bands"] = [], []
    for ln in lines:
        t = T(r, ln, s, 0.0, y - s * 1.1, z)
        p["lines"].append(t)
        p["bands"].append(highlight(p, t, z))
        y -= s * 1.5
    if source:
        rule(r, -0.025, 0.025, -h / 2 + 0.032, z, 0.0006)
        p["source"] = T(r, source, 0.0095, 0.0, -h / 2 + 0.016, z, mat("ink_gray"), max_w=w - 0.03)
    return p


# ----------------------------------------------------------------------------- 5, 19-33


YEARS = ("1859", "1989", "2003", "2012", "2022", "2024")


def scenario_card(name="scen"):
    w, h = 0.34, 0.14
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    slab(name + "_tagbg", 0.27, 0.074, 0.0008, mat("amber"), r, 0, 0, z)
    box_frame(r, 0, 0, 0.256, 0.060, z + 0.0008, 0.0016)
    p["scenario"] = T(r, "SCENARIO", 0.040, 0.0, -0.0145, z + 0.0008, spacing=1.06, max_w=0.235)
    p["tags"], p["years"] = [], []
    for i, yr in enumerate(YEARS):
        t = tag("REAL", gold=True, w=0.064, h=0.060, size=0.0115, name=f"{name}_real{i}")
        t.root.parent = r
        t.root.location = (-0.180 + i * 0.072, -0.115, 0.0)
        t["text"].location.y = 0.010
        yt = T(t.root, yr, 0.019, 0.004, -0.0205, t["top"], max_w=0.048)
        p["tags"].append(t)
        p["years"].append(hidden(yt))
    p["size"] = (0.43, 0.22)
    return p


def forecast_card(name="fcard"):
    return form("FORECAST", [("THE CLOUD", "ON ITS WAY"), ("SPEED", "5 MILLION MPH"), ("ARRIVAL", "~18 HOURS"), ("FIELD DIRECTION", None)],
                w=0.26, name=name)


def mission_card(name="mission"):
    p = card([("MISSION PLAN", 0.7, "ink_gray"), ("LAUNCH 1995", 1.35), ("PLANNED LIFE 2 YEARS", 1.0)], w=0.25, h=0.14, size=0.0185, name=name)
    rule(p.root, -0.105, 0.105, 0.021, T_CARD, 0.001)
    return p


def flip_calendar(labels, name="flipcal", w=0.16, h=0.13):
    """A desk tent calendar; each page is hung on two rings at the top and flips over to the back."""
    p = P(root=emp(name))
    r = p.root
    lean = math.radians(18)
    top = h * math.cos(lean) + 0.012
    run = top * math.tan(lean)
    gray = col_mat("cal_stand", (0.06, 0.07, 0.09), rough=0.6)
    for sy in (-1, 1):
        e = emp(name + "_leg", r, (0, sy * run, 0), (math.radians(90) + sy * lean, 0, 0))
        slab(name + "_board", w + 0.012, top / math.cos(lean), 0.004, gray, e, 0, top / math.cos(lean) / 2, -0.002, bevel=0.001)
    for sx in (-1, 1):
        for k in (-0.006, 0.006):
            pts = [(sx * w * 0.27 + k, 0.009 * math.sin(a), top + 0.009 * math.cos(a)) for a in [i * math.pi / 8 for i in range(17)]]
            dp.tube(name + "_ring", pts, 0.0011, mat("steel"), r)
    p["pages"] = []
    n = len(labels)
    for i, label in enumerate(labels):
        base = emp(f"{name}_base{i}", r, (0, -0.0045 - (n - i) * 0.00012, top), (math.radians(90) - lean, 0, 0))
        hinge = emp(f"{name}_hinge{i}", base)
        ph = h - 0.012
        slab(name + "_page", w, ph, 0.0001, mat("paper"), hinge, 0, -ph / 2 - 0.004, 0)
        Ink().rect(-w / 2, -0.030, w / 2, -0.004).build("head", mat("navy"), hinge, 0.0001 + Z_PRINT * 0.5)
        T(hinge, label, 0.044, 0.0, -ph / 2 - 0.026, 0.0001, max_w=w - 0.02)
        p["pages"].append(hinge)
    p["size"] = (w, h)
    p["open_to"] = -(360.0 - 36.0)
    return p


def set_flipped(p, n):
    for i, o in enumerate(p["pages"]):
        o.rotation_euler = (math.radians(p["open_to"]) if i < n else 0.0, 0, 0)


def key_flips(p, f0, f1, count=None, dur=6):
    """Flip `count` pages (default all but the last) one after another between f0 and f1."""
    count = len(p["pages"]) - 1 if count is None else count
    for i, o in enumerate(p["pages"][:count]):
        a = f0 + (f1 - f0 - dur) * i / max(1, count - 1)
        for k in range(5):
            o.rotation_euler = (math.radians(p["open_to"]) * k / 4, 0, 0)
            o.keyframe_insert("rotation_euler", frame=int(round(a + dur * k / 4)))


def timesheet(name="timesheet"):
    """A timesheet whose HOURS column goes on past the bottom edge, onto a tail of paper."""
    w, h = 0.21, 0.19
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.014, w / 2 - 0.014
    T(r, "TIMESHEET", 0.0145, x0, h / 2 - 0.025, z, align="LEFT")
    rule(r, x0, x1, h / 2 - 0.033, z, 0.0012)
    cx = x1 - 0.030
    T(r, "HOURS", 0.0105, cx, h / 2 - 0.047, z)
    slab(name + "_tail", 0.062, 0.17, T_SHEET * 0.8, mat("paper"), r, cx, -h / 2 - 0.082, 0)
    ink = Ink()
    p["rows"] = []
    rnd = random.Random(32)
    y = h / 2 - 0.066
    while y > -h / 2 - 0.158:
        on = y > -h / 2 + 0.004
        ink.rect(cx - 0.029, y - 0.0062, cx + 0.029, y - 0.0056)
        p["rows"].append(T(r, "24", 0.0105, cx, y - 0.0028, z))
        if on:
            ink.words(x0, cx - 0.040, y, 0.0036, rnd)
        y -= 0.0145
    for sx in (-0.029, 0.029):
        ink.rect(cx + sx - 0.0004, -h / 2 - 0.165, cx + sx + 0.0004, h / 2 - 0.052)
    ink.build(name + "_rows", mat("ink_gray"), r, z + Z_PRINT)
    st = emp(name + "_stamp", r, (-0.028, -0.022, z + 0.0004), (0, 0, math.radians(10)))
    dp.stamp("OVERTIME", st, 0.0, 0.0145, Z_PEN, size=0.0195, turn=0)
    dp.stamp("APPROVED", st, 0.0, -0.0145, Z_PEN, size=0.0195, turn=0)
    p["stamp"] = hidden(st)
    return p


def bulletin(name="bulletin"):
    w, h = 0.25, 0.20
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.014, w / 2 - 0.014
    Ink().rect(-w / 2, h / 2 - 0.050, w / 2, h / 2).build("top", mat("amber"), r, z + Z_PRINT * 0.4)
    p["heading"] = T(r, "SEVERE STORM WATCH", 0.0185, 0.0, h / 2 - 0.032, z + 0.0001, max_w=w - 0.024)
    bars_text(r, x0, x1, h / 2 - 0.066, -0.006, z, seed=33)
    T(r, "EXPECTED ARRIVAL:", 0.0125, x0, -0.030, z, align="LEFT")
    box_frame(r, 0.0, -0.062, x1 - x0, 0.040, z, 0.0012)
    p["arrival"] = T(r, "~4 a.m.", 0.027, 0.0, -0.0715, z, mat("ink_blue"))
    p["bands"] = [highlight(p, p["arrival"], z)]
    hidden(p["arrival"])
    return p


# ----------------------------------------------------------------------------- binder, checklists


def binder(open_deg=0.0, name="binder"):
    """A ring binder lying flat, spine at the left. The tab STORM PROCEDURE sticks out on the right."""
    w, h = 0.24, 0.30
    p = P(root=emp(name))
    r = p.root
    cover = dp.mat_mottled(name + "_cover", (0.022, 0.055, 0.125), rough=0.55, scale=1600.0, contrast=0.12, bump=0.08)
    slab(name + "_back", w, h, 0.004, cover, r, bevel=0.0012)
    slab(name + "_pages", w - 0.030, h - 0.016, 0.016, mat("paper"), r, 0.006, 0, 0.004)
    z = 0.020
    top = emp(name + "_top", r, (0.006, 0, z))
    slab(name + "_divider", w - 0.032, h - 0.018, 0.0005, mat("card"), top)
    T(top, "STORM PROCEDURE", 0.017, 0.010, h / 2 - 0.048, 0.0005, max_w=w - 0.07)
    rule(top, -0.070, 0.090, h / 2 - 0.060, 0.0005, 0.0012)
    bars_text(top, -0.070, 0.090, h / 2 - 0.082, -h / 2 + 0.030, 0.0005, seed=35)
    tb = emp(name + "_tab", r, (w / 2 - 0.004, 0.035, z - 0.002))
    slab(name + "_tabcard", 0.034, 0.150, 0.0008, mat("amber"), tb, 0.010)
    T(tb, "STORM PROCEDURE", 0.0125, 0.020, 0.0, 0.0008, max_w=0.138, turn=0.0).rotation_euler = (0, 0, math.radians(-90))
    for c in tb.children:
        if c.type == "FONT":
            c.location = (0.0145, 0.0, c.location.z)
    p["tab"] = tb
    for y in (-0.085, 0.0, 0.085):
        pts = [(-w / 2 + 0.016 + 0.012 * math.cos(a), y, 0.018 + 0.009 * math.sin(a)) for a in [math.radians(-20 + i * 22) for i in range(11)]]
        dp.tube(name + "_ring", pts, 0.0022, mat("steel"), r)
    hinge = emp(name + "_hinge", r, (-w / 2, 0, 0.0168))
    lid = emp(name + "_lid", hinge, (w / 2, 0, 0.030 - 0.0168))
    slab(name + "_front", w, h, 0.0035, cover, lid, bevel=0.0012)
    slab(name + "_label", 0.17, 0.052, 0.0003, mat("label"), lid, 0.006, 0.055, 0.0035)
    p["label"] = T(lid, "STORM PROCEDURE", 0.0145, 0.006, 0.0498, 0.0038, max_w=0.152)
    spine = slab(name + "_spine", 0.005, h, 0.033, cover, r, -w / 2 - 0.001, 0, 0, bevel=0.0015)
    p["hinge"], p["lid"], p["spine"], p["size"] = hinge, lid, spine, (w, h)
    set_open(p, open_deg)
    return p


def set_open(p, deg):
    p["hinge"].rotation_euler = (0, -math.radians(deg), 0)
    k = 0.12 if deg > 20 else 1.0             # the spine folds flat as the cover opens
    p["spine"].scale.z = k
    p["spine"].location.z = 0.033 * k / 2


def key_open(p, f0, f1, deg=178.0):
    h = p["hinge"]
    h.keyframe_insert("rotation_euler", frame=f0)
    s = p["spine"]
    s.keyframe_insert("scale", frame=f0)
    s.keyframe_insert("location", frame=f0)
    set_open(p, deg)
    h.keyframe_insert("rotation_euler", frame=f1)
    s.keyframe_insert("scale", frame=f0 + (f1 - f0) // 3)
    s.keyframe_insert("location", frame=f0 + (f1 - f0) // 3)


def study_report(name="study"):
    p = report(["100-YEAR STORM", "vs", "OUR SYSTEM"], name=name, size=0.021)
    return p


def lloyds_report(name="lloyds"):
    return report([f"LLOYD{AP}S, 2013", "A CARRINGTON-SIZE STORM OVER NORTH AMERICA"], name=name, size=0.0235)


def nerc_report(name="nerc"):
    return report(["NERC", f"(THE GRID{AP}S RELIABILITY AGENCY)", "2012"], name=name, color="ink_green", size=0.027)


def clip_list(title, item, name="clip"):
    """A clipboard with a short checklist; the first line is the one that gets ticked."""
    w, h = 0.20, 0.25
    p = P(root=emp(name))
    r = p.root
    dp.plate(name + "_board", dp.rounded(w, h, 0.010), 0.004, mat("hardboard"), r, bevel=0.0008)
    z = 0.0042
    slab(name + "_sheet", w - 0.018, h - 0.030, 0.0003, mat("paper"), r, 0, -0.008, 0.004)
    z = 0.0043
    x0, x1 = -w / 2 + 0.020, w / 2 - 0.018
    T(r, title, 0.0135, x0, h / 2 - 0.052, z, align="LEFT", max_w=x1 - x0)
    rule(r, x0, x1, h / 2 - 0.062, z, 0.0012)
    y = 0.020
    box_frame(r, x0 + 0.010, y, 0.020, 0.020, z, 0.0012)
    T(r, item, 0.0125, x0 + 0.026, y - 0.0045, z, align="LEFT", max_w=x1 - x0 - 0.028)
    p["ticks"] = [hidden(tick(r, x0 + 0.0105, y + 0.001, z, 0.028))]
    ink = Ink()
    rnd = random.Random(len(title))
    for i in range(4):
        yy = -0.015 - i * 0.024
        ink.frame(x0 + 0.003, yy - 0.006, x0 + 0.017, yy + 0.008, 0.0007)
        ink.words(x0 + 0.026, x1, yy, 0.0036, rnd)
    ink.build(name + "_rows", mat("ink_gray"), r, z + Z_PRINT)
    slab(name + "_clipbase", 0.085, 0.024, 0.006, mat("steel"), r, 0, h / 2 - 0.016, 0.004, bevel=0.0015)
    slab(name + "_cliplever", 0.060, 0.010, 0.006, mat("alu"), r, 0, h / 2 - 0.012, 0.009, bevel=0.002)
    p["size"] = (w, h)
    return p


def ops_checklist(name="ops"):
    return clip_list("SATELLITE OPERATIONS", "SATELLITES READY", name)


def dispatch_board(name="dispatch"):
    return clip_list("AIRLINE DISPATCH", "AIRLINES READY", name)


# ----------------------------------------------------------------------------- instruments


def _case(p, name, R, hgt, body=None, rim=None):
    r = p.root
    body = body or mat("brass")
    prof = [(0.0, 0.0), (0.0, R + 0.006), (0.004, R + 0.010), (hgt - 0.004, R + 0.010), (hgt, R + 0.007), (hgt + 0.002, R + 0.003),
            (hgt - 0.002, R), (hgt - 0.005, R - 0.001), (hgt - 0.005, 0.0)]
    dp.vlathe(name + "_case", prof, 96, [body], parent=r, loc=(0, 0, 0))
    z = hgt - 0.0046
    disc(r, 0, 0, z, R - 0.001, mat("ivory"), 96, name + "_dial")
    return z


def _marks(parent, R, z, n, major, a0=0.0, span=360.0, lw=0.0012):
    ink = Ink()
    for k in range(n + (0 if span >= 360 else 1)):
        a = math.radians(a0 + span * k / n)
        L, ww = (0.011, lw * 1.7) if k % major == 0 else (0.005, lw * 0.7)
        ink.seg(((R - 0.003) * math.sin(a), (R - 0.003) * math.cos(a)), ((R - 0.003 - L) * math.sin(a), (R - 0.003 - L) * math.cos(a)), ww)
    ink.build("marks", mat("ink"), parent, z + Z_PRINT)


def _hand(parent, name, pts, m, z):
    e = emp(name, parent, (0, 0, z))
    ink = Ink()
    ink.polys.append(pts)
    ink.build(name + "_m", m, e, 0)
    return e


def compass(name="compass"):
    R = 0.095
    p = P(root=emp(name))
    r = p.root
    z = _case(p, name, R, 0.026)
    _marks(r, R, z, 72, 18, lw=0.0009)
    for txt, ang, m in (("N", 0, "ink_red"), ("S", 180, "ink")):
        a = math.radians(ang)
        T(r, txt, 0.029, 0.064 * math.sin(a), 0.064 * math.cos(a) - 0.0104, z, mat(m))
    for a in (45, 135, 225, 315):
        ink = Ink().seg((0.022 * math.sin(math.radians(a)), 0.022 * math.cos(math.radians(a))), (0.066 * math.sin(math.radians(a)), 0.066 * math.cos(math.radians(a))), 0.0008)
        ink.build("rose", mat("ink_light"), r, z + Z_PRINT)
    e = emp(name + "_needle", r, (0, 0, z + 0.006))
    for nm, pts, m in (("n", [(-0.009, 0.0), (0.009, 0.0), (0.0, 0.049)], mat("pin_red")), ("s", [(0.009, 0.0), (-0.009, 0.0), (0.0, -0.049)], mat("navy"))):
        dp.plate(name + "_" + nm, pts, 0.0018, m, e, bevel=0.0004)
    p["needle"] = e
    cyl(name + "_hub", 0.008, 0.006, r, mat("brass"), 0, 0, z + 0.006)
    a = math.radians(188.2)
    p["stop"] = cyl(name + "_stop", 0.0042, 0.011, r, mat("brass"), 0.041 * math.sin(a), 0.041 * math.cos(a), z)
    p["size"] = (2 * R, 2 * R)
    return p


def needle(p, deg, frame=None):
    p["needle"].rotation_euler = (0, 0, -math.radians(deg))
    if frame is not None:
        p["needle"].keyframe_insert("rotation_euler", frame=frame)


def key_swing(p, f0, f1, period=30):
    f, k = f0, 0
    while f <= f1:
        needle(p, 0.0 if k % 2 == 0 else 176.0, f)
        f += period // 2
        k += 1


def key_lock(p, f0, f1, start=40.0):
    for u, d in ((0.0, start), (0.45, 180.0), (0.60, 164.0), (0.75, 180.0), (0.85, 174.0), (1.0, 180.0)):
        needle(p, d, int(round(f0 + (f1 - f0) * u)))


def key_press(p, f0, f1):
    """The needle shivers hard against the stop."""
    for i, f in enumerate(range(f0, f1 + 1, 2)):
        needle(p, 180.0 + (0.5 if i % 2 else -1.6), f)


def dial_timer(name="timer", minutes=60.0):
    R = 0.095
    p = P(root=emp(name))
    r = p.root
    z = _case(p, name, R, 0.030, body=col_mat("timer_body", (0.66, 0.66, 0.64), rough=0.35, **{"Specular IOR Level": 0.4}))
    m, nd, bsdf = e2f.material(name + "_wedge", Roughness=0.6, **{"Base Color": e2f.rgba(0.55, 0.02, 0.012), **dp.MATTE})
    v = _value(nd, "minutes", minutes)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    ang = nd.math("FRACT", nd.math("ADD", nd.math("DIVIDE", nd.math("ARCTAN2", sep.outputs["X"], sep.outputs["Y"]), 2 * math.pi), 1.0))
    nd.set(bsdf, "Alpha", nd.math("LESS_THAN", ang, nd.math("DIVIDE", v, 60.0)))
    disc(r, 0, 0, z + 0.00008, 0.058, m, 96, name + "_wedge")
    _marks(r, R, z, 60, 5, lw=0.0009)
    for k in range(12):
        a = math.radians(30 * k)
        T(r, str(60 if k == 0 else 5 * k), 0.013, 0.071 * math.sin(a), 0.071 * math.cos(a) - 0.0047, z)
    p["hand"] = _hand(r, name + "_hand", [(-0.004, -0.014), (0.004, -0.014), (0.0012, 0.064), (-0.0012, 0.064)], mat("ink"), z + 0.004)
    cyl(name + "_knob", 0.016, 0.014, r, mat("alu"), 0, 0, z + 0.004)
    p["minutes"] = v
    p["size"] = (2 * R, 2 * R)
    timer(p, minutes)
    return p


def timer(p, minutes, frame=None):
    p["minutes"].default_value = minutes
    p["hand"].rotation_euler = (0, 0, -2 * math.pi * minutes / 60.0)
    if frame is not None:
        e2f.key_socket(p["minutes"], frame, minutes)
        p["hand"].keyframe_insert("rotation_euler", frame=frame)


def key_timer(p, f0, f1, m0, m1):
    n = 12
    for k in range(n + 1):
        timer(p, m0 + (m1 - m0) * k / n, int(round(f0 + (f1 - f0) * k / n)))


def compare_strips(name="strips"):
    """18 hours against 15 minutes, to scale (1 : 72)."""
    w, h = 0.36, 0.15
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    x0 = -w / 2 + 0.018
    full = w - 0.036
    T(r, "18 HOURS", 0.019, x0, h / 2 - 0.030, z, align="LEFT")
    a = band(r, x0, x0 + full, 0.008, 0.032, z, mat("navy"), "long")
    T(r, "15 MINUTES", 0.019, x0, -0.024, z, align="LEFT")
    b = band(r, x0, x0 + full * 0.25 / 18.0, -0.056, -0.032, z, mat("ink_red"), "short")
    p["bars"] = [a, b]
    p["ring"] = hidden(ring(r, x0 + full * 0.25 / 36.0, -0.044, z, 0.016, 0.019))
    return p


STEPS = ("MINOR", "MODERATE", "STRONG", "SEVERE", "EXTREME")


def storm_scale(name="scale5"):
    w, h = 0.24, 0.23
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    T(r, "STORM SCALE", 0.0145, 0.0, h / 2 - 0.025, z, spacing=1.08)
    colors = ((0.55, 0.62, 0.30), (0.80, 0.62, 0.08), (0.80, 0.34, 0.03), (0.60, 0.09, 0.02), (0.30, 0.012, 0.012))
    x0 = -w / 2 + 0.040
    p["step_y"], p["pulse"] = [], []
    for i, label in enumerate(STEPS):
        y = -h / 2 + 0.028 + i * 0.033
        bw = 0.100 + i * 0.017
        if i == 0:
            m, v = _pulse_mat(name + "_bottom", colors[0], (1.0, 0.95, 0.35))
            p["pulse"].append(v)
        else:
            m = col_mat(f"step{i}", colors[i])
        slab(f"{name}_step{i}", bw, 0.028, 0.0012, m, r, x0 + bw / 2, y, z)
        T(r, label, 0.0125, x0 + 0.008, y - 0.0045, z + 0.0012, mat("ink_white") if i > 1 else None, align="LEFT", max_w=bw - 0.014)
        p["step_y"].append(y)
    e = emp(name + "_pointer", r, (x0 - 0.004, p["step_y"][0], z))
    dp.plate(name + "_arrow", [(-0.034, -0.013), (-0.014, -0.013), (0.002, 0.0), (-0.014, 0.013), (-0.034, 0.013)], 0.005, mat("dark_metal"), e, bevel=0.0008)
    p["pointer"] = e
    return p


def fix_map(name="fixmap"):
    """A made-up map: land, water, roads. A position dot, and a translucent circle that grows round it."""
    w, h = 0.30, 0.21
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    rnd = random.Random(66)
    slab(name + "_land", w - 0.016, h - 0.016, 0.00004, col_mat("land", (0.52, 0.56, 0.40)), r, 0, 0, z)
    z += 0.00005
    river = [(-w / 2 + 0.008 + (w - 0.016) * i / 30, -0.050 + 0.020 * math.sin(i * 0.33) + rnd.uniform(-0.002, 0.002)) for i in range(31)]
    Ink().poly(river, 0.009).build("river", col_mat("river", (0.14, 0.30, 0.48)), r, z + 0.00005)
    roads = Ink()
    for x in (-0.095, -0.028, 0.064, 0.108):
        roads.poly([(x, -h / 2 + 0.008), (x + rnd.uniform(-0.012, 0.012), 0.0), (x + rnd.uniform(-0.02, 0.02), h / 2 - 0.008)], 0.0022)
    for y in (-0.018, 0.038, 0.072):
        roads.poly([(-w / 2 + 0.008, y), (-0.01, y + rnd.uniform(-0.012, 0.012)), (w / 2 - 0.008, y + rnd.uniform(-0.02, 0.02))], 0.0022)
    roads.build("roads", mat("ink_white"), r, z + 0.0001)
    z += 0.00015
    px, py = 0.012, 0.012
    m, nd, bsdf = e2f.material(name + "_fuzz", Roughness=0.8, **{"Base Color": e2f.rgba(0.02, 0.16, 0.65), "Alpha": 0.34, **dp.MATTE})
    c = emp(name + "_circle", r, (px, py, z + 0.0002))
    disc(c, 0, 0, 0.0, 1.0, m, 96, name + "_fill")
    Ink().circle(0, 0, 0.99, 0.022, n=96).build("edge", mat("ink_blue"), c, 0.00003)
    p["circle"] = c
    disc(r, px, py, z + 0.0004, 0.0068, mat("ink_white"), 32)
    p["dot"] = disc(r, px, py, z + 0.0005, 0.0048, mat("ink_red"), 32)
    circle(p, 0.012)
    return p


def circle(p, radius, frame=None):
    s = max(radius, 0.0001)
    p["circle"].scale = (s, s, 1.0)
    if frame is not None:
        p["circle"].keyframe_insert("scale", frame=frame)


def dealer_notice(name="dealer"):
    w, h = 0.23, 0.22
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    T(r, "DEALER NOTICE", 0.0165, x0, h / 2 - 0.030, z, align="LEFT")
    rule(r, x0, x1, h / 2 - 0.039, z, 0.0012)
    bars_text(r, x0, x1, h / 2 - 0.054, 0.020, z, seed=68)
    a = T(r, f"{LQ}EXTREMELY", 0.0225, 0.0, -0.012, z, max_w=x1 - x0)
    b = T(r, f"COMPROMISED{RQ}", 0.0225, 0.0, -0.044, z, max_w=x1 - x0)
    p["lines"] = [a, b]
    p["bands"] = [highlight(p, a, z), highlight(p, b, z)]
    bars_text(r, x0, x1, -0.064, -h / 2 + 0.014, z, seed=69)
    return p


def failure_card(n, name="failure"):
    w, h = 0.27, 0.16
    p = sheet(f"{name}{n}", w, h, "manila", T_CARD)
    r, z = p.root, T_CARD
    slab("ftab", 0.075, 0.020, T_CARD, mat("manila"), r, -w / 2 + 0.050, h / 2 + 0.009, 0)
    T(r, str(n), 0.014, -w / 2 + 0.050, h / 2 + 0.0035, z)
    T(r, f"FAILURE {n}", 0.0145, 0.0, h / 2 - 0.030, z, mat("ink_red"), spacing=1.06)
    rule(r, -w / 2 + 0.014, w / 2 - 0.014, h / 2 - 0.040, z, 0.001)
    title = "VOLTAGE COLLAPSE" if n == 1 else "COOKED TRANSFORMERS"
    p["ticks"] = []
    if n == 1:
        p["title"] = T(r, title, 0.020, 0.0, 0.006, z, max_w=w - 0.03)
        for i, (txt, x) in enumerate((("FAST", -0.106), ("WIDE", -0.031), ("FIXABLE", 0.044))):
            box_frame(r, x, -0.044, 0.018, 0.018, z, 0.0012)
            T(r, txt, 0.0115, x + 0.013, -0.0482, z, align="LEFT", max_w=0.058)
            p["ticks"].append(hidden(tick(r, x + 0.001, -0.043, z, 0.025)))
    else:
        p["title"] = T(r, "COOKED", 0.026, 0.0, -0.006, z)
        T(r, "TRANSFORMERS", 0.026, 0.0, -0.044, z, max_w=w - 0.03)
    return p


def order_form(name="order"):
    w, h = 0.25, 0.19
    p = sheet(name, w, h)
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    T(r, "ORDER FORM", 0.0165, x0, h / 2 - 0.030, z, align="LEFT")
    rule(r, x0, x1, h / 2 - 0.039, z, 0.0012)
    T(r, "ITEM: TRANSFORMER", 0.0115, x0, h / 2 - 0.062, z, align="LEFT")
    bars_text(r, x0, x1, h / 2 - 0.074, -0.006, z, seed=91)
    box_frame(r, 0.0, -0.043, x1 - x0, 0.052, z, 0.0016)
    t = T(r, "DELIVERY: 120+ WEEKS", 0.0175, 0.0, -0.0492, z, max_w=x1 - x0 - 0.016)
    p["delivery"], p["bands"] = t, [highlight(p, t, z)]
    bars_text(r, x0, x1, -0.078, -h / 2 + 0.008, z, seed=92)
    return p


# ----------------------------------------------------------------------------- the scale bar


BAR_L, BAR_W, BAR_T = 0.70, 0.072, 0.018


def scale_bar(name="scalebar"):
    p = P(root=emp(name))
    r = p.root
    wood = dp.mat_wood(name + "_wood", (0.20, 0.085, 0.030), (0.065, 0.024, 0.010), scale=1.4, coat=0.25, rough=0.42)
    slab(name + "_wood", BAR_L - 0.03, BAR_W, BAR_T, wood, r, bevel=0.002)
    for sx in (-1, 1):
        slab(name + "_cap", 0.020, BAR_W + 0.004, BAR_T + 0.002, mat("brass"), r, sx * (BAR_L - 0.02) / 2, 0, 0, bevel=0.0025)
    slab(name + "_inlay", BAR_L - 0.05, 0.004, 0.0004, mat("brass"), r, 0, 0.010, BAR_T)
    ink = Ink()
    for i in range(61):
        x = -0.30 + 0.60 * i / 60
        ink.rect(x - 0.0006, 0.012, x + 0.0006, 0.012 + (0.020 if i % 10 == 0 else 0.010))
    ink.build(name + "_ticks", col_mat("bar_cream", (0.75, 0.66, 0.45)), r, BAR_T + Z_PRINT)
    for sx, txt in ((-1, "A BAD WEEK"), (1, "A BAD DECADE")):
        x = sx * 0.232
        slab(name + "_plate", 0.190, 0.034, 0.0006, mat("brass"), r, x, -0.016, BAR_T, bevel=0.0002)
        T(r, txt, 0.0205, x, -0.0235, BAR_T + 0.0006, max_w=0.176)
    p["x_of"] = lambda t: -0.30 + 0.60 * t
    p["pin"] = lambda t, text=None, **kw: pin(p, t, text, **kw)
    p["size"] = (BAR_L, BAR_W)
    return p


def pin(bar, t, text=None, hand=False, color="pin_red", name="pin", height=0.085):
    """A pin with a small paper flag, standing on the scale bar at t (0 = bad week, 1 = bad decade)."""
    q = P(root=emp(name))
    r = q.root
    r.parent = bar.root
    r.location = (bar["x_of"](t), 0.020, BAR_T)
    dp.tube(name + "_shaft", [(0, 0, 0), (0, 0, height)], 0.0017, mat("steel"), r, smooth=False)
    dp.vlathe(name + "_head", dp.ball_profile(height, 0.0062), 24, [mat(color)], parent=r)
    cyl(name + "_foot", 0.006, 0.003, r, mat("brass"))
    if text:
        size = 0.021 if hand else 0.018
        font = "italic" if hand else "bold"
        fw = measure(text, size, font) + 0.018
        fh = 0.046 if hand else 0.036
        e = emp(name + "_flag", r, (fw / 2 + 0.001, 0, height - fh / 2 - 0.008), (math.radians(90), 0, 0))
        if hand:
            outline = [(-fw / 2, -fh / 2), (-fw * 0.2, -fh / 2 - 0.0025), (fw / 2, -fh / 2 + 0.001), (fw / 2 - 0.007, 0.0), (fw / 2 + 0.001, fh / 2), (0.0, fh / 2 - 0.002), (-fw / 2, fh / 2 + 0.001)]
        else:
            outline = [(-fw / 2, -fh / 2), (fw / 2, -fh / 2), (fw / 2, fh / 2), (-fw / 2, fh / 2)]
        dp.plate(name + "_paper", outline, 0.0004, mat("card"), e)
        q["text"] = T(e, text, size, 0.0, -size * 0.36, 0.0004, mat("ink_blue") if hand else None, font=font)
        q["flag"] = e
    q["size"] = (0.02, height)
    return q


def token(bar, t=0.97, name="token"):
    """A tiny transformer: tank, cooling fins, three insulators."""
    q = P(root=emp(name))
    r = q.root
    r.parent = bar.root
    r.location = (bar["x_of"](t), 0.020, BAR_T)
    gray = col_mat("tx_gray", (0.20, 0.25, 0.28), rough=0.45, **{"Specular IOR Level": 0.4})
    slab(name + "_base", 0.058, 0.034, 0.005, mat("matte_black"), r)
    slab(name + "_tank", 0.042, 0.026, 0.032, gray, r, 0, 0, 0.005, bevel=0.002)
    for sx in (-1, 1):
        for k in range(4):
            slab(name + "_fin", 0.008, 0.0022, 0.026, gray, r, sx * 0.025, -0.009 + 0.006 * k, 0.008)
    for x in (-0.012, 0.0, 0.012):
        dp.tube(name + "_stem", [(x, 0, 0.037), (x, 0, 0.056)], 0.0017, mat("white_coat"), r, smooth=False)
        for k in range(3):
            cyl(name + "_shed", 0.0042, 0.0022, r, mat("white_coat"), x, 0, 0.040 + k * 0.0048, n=20)
        cyl(name + "_cap", 0.0028, 0.003, r, mat("brass"), x, 0, 0.056, n=16)
    q["size"] = (0.058, 0.034)
    return q


# ----------------------------------------------------------------------------- 100-124


def bar_card(heights=(0.45, 1.0), labels=("MAY 2024", "1859"), title="", colors=("navy", "ink_red"), name="barcard"):
    """Two upright bars. heights are relative (1.0 = the full 0.13 m). Each bar's origin is its base (scale.y)."""
    w, h = 0.24, 0.22
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    if title:
        T(r, title, 0.0125, 0.0, h / 2 - 0.022, z, max_w=w - 0.02)
    base, full = -h / 2 + 0.040, 0.140
    rule(r, -w / 2 + 0.018, w / 2 - 0.018, base - 0.001, z, 0.0012)
    p["bars"], p["labels"] = [], []
    for i, (v, label) in enumerate(zip(heights, labels)):
        x = -0.052 + 0.104 * i
        b = Ink().rect(x - 0.028, 0.0, x + 0.028, max(full * v, 0.0016)).build(f"bar{i}", mat(colors[i]), r, z + Z_PRINT)
        b.location.y = base
        p["bars"].append(b)
        p["labels"].append(T(r, label, 0.0155, x, -h / 2 + 0.015, z, max_w=0.096))
    return p


def test_form(name="testform"):
    p = form("TEST", [("RESULT:", None)], w=0.29, h=0.15, name=name, size=0.013)
    r = p.root
    T(r, "MODERN GRID vs 1859-SIZE STORM", 0.0125, 0.0, 0.020, T_SHEET, max_w=0.262)
    dy = -0.040 - p["blank_at"][0][1]
    for o in list(r.children):
        if o.name.startswith(("box", f"{name}_fill")):
            o.location.y += dy
    p["labels"][0].location.y += dy
    p["blank_at"] = [(p["blank_at"][0][0], -0.040)]
    return p


def baker_quote(name="baker"):
    return quote_card(f"{LQ}ONE WEEK EARLIER, EARTH WOULD HAVE BEEN IN THE LINE OF FIRE{RQ}", f"D. Baker, via NASA (2014)", name=name, size=0.0175)


def prob_dial(name="odds", lo=0.0, hi=0.0):
    R = 0.110
    p = P(root=emp(name))
    r = p.root
    z = _case(p, name, R, 0.016, body=mat("dark_metal"))
    A0, SPAN, VMAX = -130.0, 260.0, 20.0
    ri, ro = 0.066, 0.092
    ink = Ink()
    n = 90
    for k in range(n):
        a, b = math.radians(A0 + SPAN * k / n), math.radians(A0 + SPAN * (k + 1) / n)
        ink.polys.append([(ri * math.sin(a), ri * math.cos(a)), (ro * math.sin(a), ro * math.cos(a)), (ro * math.sin(b), ro * math.cos(b)), (ri * math.sin(b), ri * math.cos(b))])
    m, nd, bsdf = e2f.material(name + "_band", Roughness=0.8, **dp.MATTE)
    vlo, vhi = _value(nd, "lo", lo), _value(nd, "hi", hi)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    deg = nd.math("MULTIPLY", nd.math("ARCTAN2", sep.outputs["X"], sep.outputs["Y"]), 180.0 / math.pi)
    val = nd.math("MULTIPLY", nd.math("SUBTRACT", deg, A0), VMAX / SPAN)
    inside = nd.math("MULTIPLY", nd.math("GREATER_THAN", val, vlo), nd.math("LESS_THAN", val, vhi))
    nd.set(bsdf, "Base Color", nd.mix(inside, e2f.rgba(0.50, 0.50, 0.48), e2f.rgba(0.85, 0.30, 0.01)))
    ink.build(name + "_arc", m, r, z + Z_PRINT)
    for v in (0, 5, 10, 15, 20):
        a = math.radians(A0 + SPAN * v / VMAX)
        T(r, f"{v}%", 0.0105, 0.053 * math.sin(a), 0.053 * math.cos(a) - 0.0038, z)
    T(r, "HOW OFTEN?", 0.0155, 0.0, 0.004, z, max_w=0.09)
    T(r, "PER DECADE", 0.0095, 0.0, -0.016, z, mat("ink_gray"))
    p["flags"] = []
    for v, txt in ((1.0, "1%"), (12.0, "12%")):
        a = math.radians(A0 + SPAN * v / VMAX)
        e = emp(name + "_flag", r, (ro * math.sin(a), ro * math.cos(a), z))
        dp.tube(name + "_pole", [(0, 0, 0), (0, 0, 0.060)], 0.0016, mat("steel"), e, smooth=False)
        f = emp(name + "_paper", e, ((-0.022 if v < 5 else 0.022), 0, 0.048), (math.radians(90), 0, 0))
        dp.plate(name + "_pl", [(-0.022, -0.013), (0.022, -0.013), (0.022, 0.013), (-0.022, 0.013)], 0.0004, mat("amber"), f)
        T(f, txt, 0.0155, 0.0, -0.0056, 0.0004)
        p["flags"].append(hidden(e))
    p["lo"], p["hi"] = vlo, vhi
    p["size"] = (2 * R, 2 * R)
    return p


def shade(p, lo, hi, frame=None):
    for k, v in (("lo", lo), ("hi", hi)):
        p[k].default_value = v
        if frame is not None:
            e2f.key_socket(p[k], frame, v)


def invite(name="invite"):
    w, h = 0.25, 0.16
    p = sheet(name, w, h, "card", T_CARD)
    r, z = p.root, T_CARD
    Ink().rect(-w / 2, h / 2 - 0.022, w / 2, h / 2).build("top", mat("navy"), r, z + Z_PRINT * 0.5)
    for x in (-0.085, 0.085):
        disc(r, x, h / 2 - 0.011, z + 0.0004, 0.005, mat("ink_white"), 24)
    T(r, "SOLAR STORM", 0.0245, 0.0, 0.018, z, max_w=w - 0.02)
    T(r, "TOMORROW 4:00 a.m.", 0.0165, 0.0, -0.012, z, max_w=w - 0.02)
    for key, txt, x, m in (("accept", "ACCEPT", -0.056, "ink_green"), ("decline", "DECLINE", 0.056, "ink_gray")):
        e = emp(name + "_" + key, r, (x, -0.051, z))
        dp.plate(name + "_btn", dp.rounded(0.092, 0.030, 0.008), 0.001, mat(m), e)
        T(e, txt, 0.0135, 0.0, -0.0049, 0.001, mat("ink_white"))
        p[key] = e
    return p


def desk_clock(hours=10, minutes=4, name="clock"):
    R = 0.080
    p = P(root=emp(name))
    r = p.root
    face = emp(name + "_face", r, (0, 0, R + 0.016), (math.radians(78), 0, 0))
    prof = [(-0.030, 0.0), (-0.030, R + 0.006), (-0.004, R + 0.011), (0.008, R + 0.008), (0.008, R), (0.000, R), (0.000, 0.0)]
    body = e2f.lathe(name + "_case", prof, 96, dp.COL, [mat("brass")])
    body.parent = face
    body.rotation_euler = (0, -math.pi / 2, 0)
    z = 0.0004
    disc(face, 0, 0, z, R, mat("ivory"), 96)
    _marks(face, R, z, 60, 5, lw=0.0010)
    for k in range(1, 13):
        a = math.radians(30 * k)
        T(face, str(k), 0.0155, (R - 0.026) * math.sin(a), (R - 0.026) * math.cos(a) - 0.0056, z)
    p["hour"] = _hand(face, name + "_hour", [(-0.0034, -0.010), (0.0034, -0.010), (0.0022, 0.040), (0.0, 0.045), (-0.0022, 0.040)], mat("ink"), z + 0.0010)
    p["minute"] = _hand(face, name + "_min", [(-0.0024, -0.012), (0.0024, -0.012), (0.0013, 0.066), (-0.0013, 0.066)], mat("ink"), z + 0.0018)
    disc(face, 0, 0, z + 0.0026, 0.0048, mat("ink_red"), 24)
    slab(name + "_foot", 0.10, 0.048, 0.012, mat("matte_black"), r, 0, 0.014, 0, bevel=0.003)
    clock(p, hours, minutes)
    p["size"] = (2 * R, 2 * R)
    return p


def clock(p, hours, minutes, frame=None):
    t = hours + minutes / 60.0
    for o, a in ((p["hour"], t / 12.0), (p["minute"], t)):
        o.rotation_euler = (0, 0, -2 * math.pi * a)
        if frame is not None:
            o.keyframe_insert("rotation_euler", frame=frame)


def key_clock(p, f0, f1, t0, t1):
    a, b = t0[0] * 60 + t0[1], t1[0] * 60 + t1[1]
    n = max(2, int(abs(b - a) / 20))
    for k in range(n + 1):
        clock(p, 0, a + (b - a) * k / n, int(round(f0 + (f1 - f0) * k / n)))


def number_token(n, name="numtok"):
    p = P(root=emp(f"{name}{n}"))
    r = p.root
    cyl(name + "_rim", 0.026, 0.008, r, mat("brass"), bevel=0.002)
    disc(r, 0, 0, 0.0082, 0.022, mat("ivory"), 48)
    T(r, str(n), 0.028, 0.0, -0.010, 0.0082)
    p["tick"] = hidden(tick(r, 0.010, -0.004, 0.0088, 0.030, mat("ink_green")))
    p["size"] = (0.052, 0.052)
    return p


def stopwatch(a, seconds=None, frame=None, name="stopwatch"):
    """stopwatch() builds one; stopwatch(p, seconds, frame=None) sets the hands of one."""
    if isinstance(a, P):
        p = a
        for o, turns in ((p["second"], seconds / 60.0), (p["minute"], seconds / 1800.0)):
            o.rotation_euler = (0, 0, -2 * math.pi * turns)
            if frame is not None:
                o.keyframe_insert("rotation_euler", frame=frame)
        return p
    R = 0.078
    p = P(root=emp(name))
    r = p.root
    z = _case(p, name, R, 0.028, body=mat("steel"))
    cyl(name + "_stem", 0.010, 0.022, r, mat("steel"), 0, 0, 0).rotation_euler = (math.radians(-90), 0, 0)
    for o in list(r.children):
        if o.name.startswith(name + "_stem"):
            bpy.data.objects.remove(o)
    dp.tube(name + "_stem", [(0, R + 0.008, 0.014), (0, R + 0.028, 0.014)], 0.008, mat("steel"), r, smooth=False)
    dp.tube(name + "_button", [(0, R + 0.026, 0.014), (0, R + 0.040, 0.014)], 0.012, mat("steel"), r, smooth=False)
    a_ = math.radians(38)
    dp.tube(name + "_side", [((R + 0.006) * math.sin(a_), (R + 0.006) * math.cos(a_), 0.014), ((R + 0.028) * math.sin(a_), (R + 0.028) * math.cos(a_), 0.014)], 0.0062, mat("steel"), r, smooth=False)
    _marks(r, R, z, 60, 5, lw=0.0009)
    for k in range(12):
        an = math.radians(30 * k)
        T(r, str(60 if k == 0 else 5 * k), 0.0115, 0.055 * math.sin(an), 0.055 * math.cos(an) - 0.0042, z)
    for k in range(6):
        an = math.radians(60 * k)
        disc(r, 0.015 * math.sin(an), -0.028 + 0.015 * math.cos(an), z + Z_PRINT, 0.0011, mat("ink"), 8)
    Ink().circle(0, -0.028, 0.018, 0.0006).build("sub", mat("ink_gray"), r, z + Z_PRINT)
    p["minute"] = _hand(r, name + "_minh", [(-0.0014, -0.004), (0.0014, -0.004), (0.0006, 0.015), (-0.0006, 0.015)], mat("ink"), z + 0.0015)
    p["minute"].location.y = -0.028
    p["second"] = _hand(r, name + "_sech", [(-0.0018, -0.018), (0.0018, -0.018), (0.0006, 0.068), (-0.0006, 0.068)], mat("ink_red"), z + 0.0030)
    cyl(name + "_hub", 0.0048, 0.004, r, mat("steel"), 0, 0, z + 0.0028)
    p["size"] = (2 * R, 2 * R)
    return p


def key_stopwatch(p, f0, f1, s0, s1):
    n = max(2, int(abs(s1 - s0) / 10))
    for k in range(n + 1):
        stopwatch(p, s0 + (s1 - s0) * k / n, int(round(f0 + (f1 - f0) * k / n)))


# ----------------------------------------------------------------------------- 134: dawn


def desk_display(name="display"):
    """A small monitor showing a quiet trace; no words."""
    p = P(root=emp(name))
    r = p.root
    black = mat("matte_black")
    slab(name + "_foot", 0.13, 0.085, 0.008, black, r, bevel=0.002)
    slab(name + "_neck", 0.030, 0.012, 0.070, black, r, 0, 0.012, 0.006)
    e = emp(name + "_screen", r, (0, 0, 0.155), (math.radians(86), 0, 0))
    w, h = 0.30, 0.18
    dp.plate(name + "_bezel", dp.rounded(w, h, 0.006), 0.012, black, e, z=-0.012)
    scr, sock = e2f.mat_emission(name + "_glow", (0.010, 0.030, 0.055), 1.0)
    slab(name + "_panel", w - 0.014, h - 0.014, 0.0004, scr, e)
    tr, _ = e2f.mat_emission(name + "_trace", (0.10, 0.60, 0.75), 1.1)
    pts = [(-0.125 + 0.25 * i / 50, -0.022 + 0.008 * math.sin(i * 0.31) + 0.004 * math.sin(i * 1.1), 0.0012) for i in range(51)]
    dp.tube(name + "_line", pts, 0.0009, tr, e, smooth=False)
    for i in range(3):
        Ink().rect(-0.125, 0.012 + i * 0.022, 0.125, 0.0126 + i * 0.022).build("grid", col_mat("scrgrid", (0.03, 0.09, 0.13)), e, 0.0008)
    p["size"] = (w, 0.25)
    return p


def chair(name="chair"):
    """An empty office chair standing on the floor (root at z = 0), facing +Y."""
    p = P(root=emp(name))
    r = p.root
    cloth = dp.mat_mottled(name + "_cloth", (0.055, 0.065, 0.085), rough=0.9, scale=1500.0, contrast=0.25, bump=0.2)
    metal = mat("dark_metal")
    for k in range(5):
        a = math.radians(72 * k + 18)
        dp.tube(name + "_spoke", [(0, 0, 0.10), (0.28 * math.cos(a), 0.28 * math.sin(a), 0.060)], 0.018, metal, r, smooth=False)
        cyl(name + "_wheel", 0.028, 0.050, r, mat("rubber"), 0.28 * math.cos(a), 0.28 * math.sin(a), 0.0)
    cyl(name + "_post", 0.028, 0.36, r, metal, 0, 0, 0.08)
    slab(name + "_seat", 0.47, 0.45, 0.07, cloth, r, 0, 0, 0.43, bevel=0.025)
    dp.tube(name + "_backarm", [(0, -0.19, 0.45), (0, -0.27, 0.49), (0, -0.27, 0.70)], 0.022, metal, r, smooth=False)
    b = emp(name + "_back", r, (0, -0.255, 0.80), (math.radians(96), 0, 0))
    dp.plate(name + "_backpad", dp.rounded(0.43, 0.46, 0.09), 0.05, cloth, b, z=-0.025, bevel=0.018)
    p["size"] = (0.6, 1.05)
    return p


def dawn_light(scene, D):
    """Low warm light from the window, the rest of the room dim. Call after desk.daylight_world(scene)."""
    e2f.world(scene, (0.38, 0.44, 0.60), 0.16)
    D["lights"]["window"].energy = 26.0
    D["lights"]["lamp"].energy = 0.3
    m = bpy.data.materials.get("window_sky")
    if m and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == "EMISSION":
                n.inputs["Color"].default_value = e2f.rgba(1.0, 0.46, 0.20)
                n.inputs["Strength"].default_value = 2.4
    e2f.area_light("dawn_sun", (-1.75, 0.20, 1.35), (0.25, -0.20, desk.DESK_Z), (0.35, 0.35), 34.0, (1.0, 0.52, 0.22), D["col"])


# ----------------------------------------------------------------------------- layouts (the states)


def view_of(target, width, elev=58.0, az=90.0, lens=55):
    d = width * lens / 36.0
    return target, az, d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev)), lens


LAYOUTS, VIEWS, OPTS = {}, {}, {}


def state(name, views, **opts):
    """views: (view name, (x, y, height above the desk), width, elev) with optional az, lens, fstop."""
    def reg(fn):
        LAYOUTS[name] = fn
        out = []
        for v in views:
            vn, (x, y, dz), width, elev = v[:4]
            az, lens, fstop = (list(v[4:]) + [90.0, 55, 8.0][len(v) - 4:])
            t, az, dist, height, lens = view_of((x, y, desk.DESK_Z + dz), width, elev, az, lens)
            out.append((vn, t, az, dist, height, lens, fstop))
        VIEWS[name] = out
        OPTS[name] = dict(opts)
        return fn
    return reg


def _at(p, D, x, y, turn=0.0, lift=0.0):
    return p.at(x, y, D["top"] + 0.0004 + lift, turn)


@state("SCENARIO", [("scenario", (0.0, -0.15, 0), 0.50, 62)])
def layout_scenario(D):
    p = _at(scenario_card(), D, 0.0, -0.09, 0)
    set_shown(p["years"])
    return {"card": p}


@state("FORECAST", [("forecast", (0.0, -0.11, 0), 0.40, 60), ("forecast_blank", (0.0, -0.155, 0), 0.31, 56)])
def layout_forecast(D):
    p = _at(forecast_card(), D, 0.0, -0.12, -2)
    p["pulse"][0].default_value = 0.8
    _at(dp.pen("pen_f"), D, 0.17, -0.16, 70)
    return {"card": p}


@state("MISSION", [("mission", (0.0, -0.11, 0.035), 0.52, 42)])
def layout_mission(D):
    c = _at(mission_card(), D, -0.105, -0.16, 3)
    f = flip_calendar([str(y) for y in range(1995, 2027)])
    f.at(0.13, -0.10, D["top"], -8)
    set_flipped(f, 31)
    return {"card": c, "calendar": f}


@state("TIMESHEET", [("timesheet", (0.0, -0.11, 0), 0.50, 62)])
def layout_timesheet(D):
    p = _at(timesheet(), D, 0.0, -0.075, -2)
    set_shown(p["stamp"])
    return {"sheet": p}


@state("BULLETIN", [("bulletin", (0.0, -0.12, 0), 0.40, 60)])
def layout_bulletin(D):
    p = _at(bulletin(), D, 0.0, -0.12, 2)
    set_shown(p["arrival"])
    return {"bulletin": p}


@state("BINDER", [("binder", (0.02, -0.11, 0.01), 0.56, 54)])
def layout_binder(D):
    return {"binder": _at(binder(), D, 0.0, -0.11, -5)}


@state("BINDER_OPEN", [("binder_open", (-0.10, -0.11, 0.01), 0.72, 58)])
def layout_binder_open(D):
    return {"binder": _at(binder(178), D, 0.03, -0.11, 0)}


@state("STUDY", [("study", (0.0, -0.11, 0.01), 0.76, 60)])
def layout_study(D):
    b = _at(binder(), D, -0.15, -0.11, 4)
    s = _at(study_report(), D, 0.14, -0.12, -4)
    return {"binder": b, "report": s}


@state("READY", [("ready", (0.0, -0.12, 0), 0.54, 62)])
def layout_ready(D):
    a = _at(ops_checklist(), D, -0.115, -0.12, 3)
    b = _at(dispatch_board(), D, 0.115, -0.12, -3)
    set_shown(a["ticks"])
    set_shown(b["ticks"])
    return {"ops": a, "dispatch": b}


@state("COMPASS", [("compass", (0.0, -0.11, 0.02), 0.34, 58), ("compass_stop", (0.0, -0.16, 0.025), 0.19, 55)])
def layout_compass(D):
    c = _at(compass(), D, 0.0, -0.11, 0)
    needle(c, 180.0)
    return {"compass": c}


@state("TIMER", [("timer", (0.0, -0.11, 0.02), 0.34, 60)])
def layout_timer(D):
    t = _at(dial_timer(), D, 0.0, -0.11, 0)
    timer(t, 15.0)
    return {"timer": t}


@state("STRIPS", [("strips", (0.0, -0.12, 0), 0.46, 60)])
def layout_strips(D):
    p = _at(compare_strips(), D, 0.0, -0.12, -1)
    set_shown(p["ring"])
    return {"strips": p}


@state("SCALE", [("scale", (-0.02, -0.11, 0), 0.40, 62)])
def layout_scale(D):
    return {"scale": _at(storm_scale(), D, 0.0, -0.12, -2)}


@state("MAP", [("map", (0.0, -0.12, 0), 0.42, 62)])
def layout_map(D):
    p = _at(fix_map(), D, 0.0, -0.12, 2)
    circle(p, 0.062)
    return {"map": p}


@state("NOTICE", [("notice", (0.0, -0.12, 0), 0.40, 64)])
def layout_notice(D):
    p = _at(dealer_notice(), D, 0.0, -0.12, -2)
    set_shown(p["bands"])
    return {"notice": p}


@state("FAILURE", [("failure", (0.0, -0.11, 0), 0.62, 60), ("failure_1", (-0.145, -0.11, 0), 0.34, 58)])
def layout_failure(D):
    a = _at(failure_card(1), D, -0.145, -0.11, 3)
    b = _at(failure_card(2), D, 0.145, -0.12, -3)
    set_shown(a["ticks"])
    return {"one": a, "two": b}


@state("ORDER", [("order", (0.04, -0.11, 0.035), 0.55, 44)])
def layout_order(D):
    p = _at(order_form(), D, -0.075, -0.14, 3)
    f = flip_calendar(["2026", "2027", "2028"], name="ordercal")
    f.at(0.17, -0.08, D["top"], -10)
    set_flipped(f, 2)
    set_shown(p["bands"])
    return {"form": p, "calendar": f}


@state("BAR", [("bar", (0.0, -0.12, 0.02), 0.76, 55)])
def layout_bar(D):
    return {"bar": _at(scale_bar(), D, 0.0, -0.13, 0)}


@state("BAR_PINS", [("bar_pins", (0.0, -0.12, 0.04), 0.78, 32), ("bar_middle", (0.02, -0.12, 0.05), 0.34, 26), ("bar_long", (0.23, -0.12, 0.04), 0.34, 30)])
def layout_bar_pins(D):
    b = _at(scale_bar(), D, 0.0, -0.13, 0)
    a = b["pin"](0.08, "NERC", name="pin_a")
    m = b["pin"](0.50, "OUR PICK", hand=True, color="pin_blue", name="pin_m", height=0.095)
    c = b["pin"](0.80, f"LLOYD{AP}S", name="pin_c")
    k = token(b, 0.98)
    return {"bar": b, "pins": [a, m, c], "token": k}


@state("REPORTS", [("reports", (0.0, -0.13, 0), 0.56, 64)])
def layout_reports(D):
    a = _at(lloyds_report(), D, -0.125, -0.13, 3)
    b = _at(nerc_report(), D, 0.125, -0.13, -3)
    return {"lloyds": a, "nerc": b}


@state("BARS", [("bars", (0.0, -0.12, 0), 0.54, 62)])
def layout_bars(D):
    a = _at(bar_card((0.45, 1.0), ("MAY 2024", "1859")), D, -0.13, -0.12, 2)
    b = _at(bar_card((5 / 730.0, 1.0), ("5 DAYS", "2 YEARS"), colors=("ink_red", "navy"), name="barcard2"), D, 0.13, -0.12, -2)
    return {"storms": a, "spares": b}


@state("TEST", [("test", (0.0, -0.11, 0), 0.40, 58)])
def layout_test(D):
    return {"form": _at(test_form(), D, 0.0, -0.11, -2)}


@state("QUOTE", [("quote", (0.0, -0.12, 0), 0.40, 60)])
def layout_quote(D):
    p = _at(baker_quote(), D, 0.0, -0.12, -1.5)
    set_shown(p["bands"])
    return {"quote": p}


@state("DIAL", [("dial", (0.0, -0.11, 0.03), 0.36, 52)])
def layout_dial(D):
    p = _at(prob_dial(), D, 0.0, -0.12, 0)
    shade(p, 1.0, 12.0)
    set_shown(p["flags"])
    return {"dial": p}


@state("INVITE", [("invite", (0.0, -0.11, 0), 0.36, 58)])
def layout_invite(D):
    return {"invite": _at(invite(), D, 0.0, -0.11, -3)}


@state("REPLAY", [("replay", (0.0, -0.12, 0.075), 0.60, 36), ("clock", (-0.10, -0.06, 0.095), 0.27, 16)])
def layout_replay(D):
    c = desk_clock(10, 4)
    c.at(-0.11, -0.05, D["top"], 6)
    a = _at(tag("SCENARIO", size=0.028, h=0.060, name="tag_s"), D, 0.095, -0.06, -5)
    b = _at(tag("REPLAY", size=0.028, h=0.060, name="tag_r"), D, 0.11, -0.145, 4)
    toks = []
    for n in range(4):
        t = _at(number_token(n + 1), D, -0.105 + 0.07 * n, -0.235, (-5, 4, -3, 6)[n])
        set_shown(t["tick"])
        toks.append(t)
    return {"clock": c, "scenario": a, "replay": b, "tokens": toks}


@state("STOPWATCH", [("stopwatch", (0.0, -0.095, 0.02), 0.37, 60)])
def layout_stopwatch(D):
    s = _at(stopwatch(None), D, 0.0, -0.12, -8)
    stopwatch(s, 90.0)
    return {"stopwatch": s}


@state("DAWN", [("dawn", (-0.14, -0.05, 0.10), 2.55, 20, 94.0, 32, 5.6), ("dawn_close", (0.0, -0.02, 0.06), 0.80, 26, 84.0, 50, 4.0)], dressing="none", dawn=True)
def layout_dawn(D):
    z = D["top"]
    mug = desk.mug(0.24, -0.14, turn=-35)
    b = _at(binder(), D, -0.10, -0.12, 8)
    d = desk_display()
    d.at(0.08, 0.17, z, -8)
    desk.plant(-0.42, 0.28)
    desk.pen_cup(0.47, 0.25)
    ch = chair()
    ch.at(0.52, -0.58, 0.0, 26)
    return {"mug": mug, "binder": b, "display": d, "chair": ch}


layout_DAWN = layout_dawn


def build_forecast(state_name, D=None):
    """Lay one state's props on a built desk (builds the desk itself when D is None). Returns a dict: D's keys plus
    the state's parts."""
    if D is None:
        o = OPTS[state_name]
        D = desk.build_desk(None, dressing=o.get("dressing", "back"), mug_at=(-0.40, 0.14), calendar=False, planner=False)
    out = dict(D)
    out.update(LAYOUTS[state_name](D))
    return out


def camera(name, target, az, dist, height, lens=55, fstop=8.0, shift=-0.045):
    return desk.camera(name, target, az, dist, height, lens, fstop, shift)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "forecast.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "ALL"
    names = [n for n in LAYOUTS if n != "DAWN"] if STATE == "ALL" else STATE.split(",")
    dawn = names == ["DAWN"]            # DAWN changes the room's light, so it is built on its own
    frames = [(n, v) for n in names for v in VIEWS[n]]
    scene = e2f.reset(frames=len(frames))
    e2f.cycles(scene, samples=48, threshold=0.03)
    desk.daylight_world(scene)
    D = desk.build_desk(None, dressing="none" if dawn else "back", mug_at=(-0.40, 0.14), calendar=False, planner=False)
    if dawn:
        dawn_light(scene, D)
    groups = {}
    for n in names:
        before = set(bpy.data.objects)
        LAYOUTS[n](D)
        groups[n] = [o for o in bpy.data.objects if o not in before]
    for i, (n, (vn, target, az, dist, height, lens, fstop)) in enumerate(frames):
        rig = camera(f"cam_{i:02d}_{vn}", target, az, dist, height, lens, fstop)
        e2f.cut_to(scene, rig, i)
        print("VIEW", i, n, vn)
    if len(names) > 1:
        for n, objs in groups.items():
            for o in objs:
                if o.hide_render or o.type == "CAMERA":
                    continue
                for f, (m, _) in enumerate(frames):
                    o.hide_render = o.hide_viewport = m != n
                    o.keyframe_insert("hide_render", frame=f)
                    o.keyframe_insert("hide_viewport", frame=f)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, "views", len(frames))
