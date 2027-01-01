"""737 MAX (photoreal remake), DESK set: the papers of chapters 1 to 6 and shots 139-144, on New Glenn's desk. Meters.

    import maxpapers as mp
    P = mp.build_papers(state, scene)                 # builds desk + daylight world, lays STATE; returns a dict
    P = mp.build_papers(state, scene, D=D, **text)    # or on a desk already built; text args go to the state's maker
    rig = mp.camera(state, "main")                    # mp.VIEWS[state] = [(name, target, az, dist, height, lens, fstop)]
    mp.finish(P)                                      # the fully revealed look (stills)

Everything that appears on a word starts unrevealed; all frames are scene frames. One state per scene (P["D"] holds
the desk; several states may share it if the chapter hides the others: P["objects"] lists the state's objects).

STATE      views        keys                                                                            shots
FORM       main close   key_stamp(P, f): the stamp tool comes in, lands at f, leaves APPROVED (green)    10
CONTRACT   main close   key_highlight(P, f0, f1)                                                        21
REQUIRE    main         key_fill(P, f0, f1) the three lines; key_arrows(P, f0, f1) arrows and boxes     22
TEST       main         key_write(P, f0, f1) the handwritten line                                       38
DOCS       main close   key_stamp(P, f) the v1 stamp lands; key_link(P, f0, f1) the red pencil line     41 42
FRAME      main         key_frame(P, f0, f1) the page slides into the frame; key_tag(P, f)              139 140
SIMLIST    main         key_tick(P, f)                                                                  44
MANUAL     main         key_page(P, f0, f1) the MCAS page slides out; key_stamp(P, f) APPROVED slip     47
GLOSSARY   main close   key_highlight(P, f0, f1)                                                        48
BLANK      main         - (blank manual, captain's cap)                                                 142
TICKET     main close   -                                                                               53 54
BROCHURE   main close   key_highlight(P, f0, f1)                                                        55
CHECK      main         key_tick(P, f), key_ring(P, f0, f1)                                             63
LOG        main close   key_write(P, f0, f1), key_missing(P, i, f) for i = 0, 1                         68 69 144

cap(name) -> prop: a captain's cap (no badge emblem); root at desk level, peak toward -Y, about 0.24 m wide.
Stills: blender -b --factory-startup -P blender/max737/maxpapers.py -- out.blend --state STATE|ALL
(frame = view index in printed order, finished look; --raw for the start look).
"""
import math
import os
import random
import sys

import bpy
import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("gpsdown", "solarstorm", "titan", "newglenn", "lib"):
    _q = os.path.abspath(os.path.join(HERE, "..", _p))
    if _q not in [os.path.abspath(q) for q in sys.path]:
        sys.path.append(_q)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import e2f  # noqa: E402
import desk  # noqa: E402
import desk_props as dp  # noqa: E402
import papers as pp  # noqa: E402  (Titan's)
import gpspapers as gp  # noqa: E402  (the writing veil)
import words  # noqa: E402
from desk_props import Ink, P, emp, mat, slab, T_CARD, T_SHEET, Z_PRINT, Z_INK, Z_PEN  # noqa: E402
from papers import T, rule, box_frame, bars_text, band, line, sheet, wrap, col_mat, set_shown, key_show  # noqa: E402

MUG = (-0.36, 0.14)
LIGHT = dict(daylight=170.0, lamp=1.5)
VIEWS, OPTS, LAYOUTS, _CUR = {}, {}, {}, {}


def red_pencil():
    return col_mat("mx_redpencil", words.PAINT_RED, rough=0.55)


def state(name, views, **opts):
    """views: (view name, (x, y, height above the desk), width of desk in frame, elevation, f-stop)."""
    def reg(fn):
        LAYOUTS[name] = fn
        out = []
        for vn, (x, y, dz), width, elev, fstop in views:
            ty = y - (0.03 if vn == "main" else 0.07) * width * 0.5625 / math.sin(math.radians(elev))   # subject rides high: captions stay free
            t, az, dist, height, lens = pp.view_of((x, ty, desk.DESK_Z + dz), width, elev, 90.0, 60)
            out.append((vn, t, az, dist, height, lens, fstop))
        VIEWS[name] = out
        OPTS[name] = opts
        return fn
    return reg


def build_papers(state_name, scene, D=None, **text):
    if D is None:
        scene = scene or bpy.context.scene
        desk.daylight_world(scene)
        D = desk.build_desk(None, dressing="back", calendar=False, planner=False, **{"mug_at": MUG, **LIGHT, **OPTS[state_name]})
    else:
        dp.use_collection(D["col"])
    before = set(bpy.data.objects)
    parts = LAYOUTS[state_name](D, **text)
    parts["D"], parts["views"], parts["state"] = D, VIEWS[state_name], state_name
    parts["objects"] = [o for o in bpy.data.objects if o not in before]
    return parts


def camera(state_name, view=0, cam=None):
    v = VIEWS[state_name]
    if isinstance(view, str):
        view = [x[0] for x in v].index(view)
    vn, target, az, dist, height, lens, fstop = v[view]
    return desk.camera(cam or f"cam_{state_name}_{vn}", target, az, dist, height, lens, fstop)


def finish(parts):
    for fn in parts.get("done", []):
        fn()


def _at(p, D, x, y, turn=0.0, lift=0.0):
    return p.at(x, y, D["top"] + 0.0004 + lift, turn)


def _hide(o):
    set_shown(o, False)
    return o


def _pen(D, x, y, turn):
    return _at(dp.pen("mx_pen"), D, x, y, turn)


def _written(parent, text, size, x, y, z, max_w, ink="ink_blue", paper="paper", align="LEFT"):
    """Handwriting (the same font, slanted) under a veil that gp._key_veil wipes away left to right."""
    t = T(parent, text, size, x, y, z, mat(ink), align=align, font="italic", max_w=max_w)
    a, b, _, _ = dp.text_box(t)
    v = gp._cover(parent, x + a - size * 0.15, x + b + size * 0.25, y + size * 0.30, size * 0.74, z + Z_INK + 0.00025, mat(paper))
    return t, v


def _clipboard(name, w, h, paper="paper"):
    """A charcoal clipboard with a sheet w by h and a steel spring clip at the top. Returns (prop, sheet empty, z)."""
    p = P(root=emp(name))
    bw, bh, bt = w + 0.024, h + 0.040, 0.004
    dp.plate(name + "_board", dp.rounded(bw, bh, 0.010), bt, mat("hardboard"), p.root)
    form = emp(name + "_form", p.root, (0, -0.012, bt + 0.0001))
    slab(name + "_sheet", w, h, T_SHEET, mat(paper), form)
    zc = bt + T_SHEET + 0.0006
    yc = bh / 2 - 0.022
    slab(name + "_clipplate", 0.110, 0.026, 0.002, mat("steel"), p.root, 0, yc + 0.004, zc, bevel=0.0006)
    dp.tube(name + "_clipbar", [(-0.052, yc + 0.012, zc + 0.006), (0.052, yc + 0.012, zc + 0.006)], 0.0058, mat("steel"), p.root, smooth=False)
    slab(name + "_cliplip", 0.092, 0.014, 0.0016, mat("steel"), p.root, 0, yc - 0.014, zc, bevel=0.0005)
    p["size"] = (bw, bh)
    return p, form, T_SHEET


# ----------------------------------------------------------------------------- the captain's cap

def _mesh(name, verts, faces, material, parent, bevel=0.0):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = e2f._finish(name, bm, dp.COL, 0, bevel, [material])
    o.parent = parent
    return o


def cap(name="mx_cap", s=1.0):
    """An airline captain's cap: dark crown, black band, gold cord, glossy peak toward -Y, a blank gold badge."""
    p = P(root=emp(name))
    body = emp(name + "_body", p.root)
    body.scale = (s, s, s)
    cloth = dp.mat_mottled(name + "_cloth", (0.030, 0.042, 0.082), rough=0.85, scale=2400.0, contrast=0.18, bump=0.25)
    bandm = e2f.mat_plain(name + "_band", (0.006, 0.006, 0.008), rough=0.6)
    gloss = e2f.mat_plain(name + "_peak", (0.004, 0.004, 0.005), rough=0.12)
    goldm = e2f.mat_metal(name + "_gold", (0.80, 0.56, 0.18), rough=0.32, aniso=0.0)
    n = 72
    # rings from the band's foot to the middle of the top: (z, radius x, radius y, y offset, extra front lift)
    rings = [(0.000, 0.084, 0.090, 0.000), (0.042, 0.083, 0.089, 0.000),
             (0.054, 0.090, 0.095, 0.012), (0.066, 0.102, 0.105, 0.030),
             (0.073, 0.106, 0.109, 0.035), (0.079, 0.100, 0.103, 0.036),
             (0.083, 0.072, 0.075, 0.031), (0.085, 0.036, 0.038, 0.022)]
    verts, faces = [], []
    for z, rx, ry, lift in rings:                                # lift: how much higher the front stands
        for k in range(n):
            a = 2 * math.pi * k / n
            side = 0.5 - 0.5 * math.sin(a)                       # 1 at the front, 0 at the back
            verts.append((rx * math.cos(a), ry * math.sin(a), z + lift * side ** 1.6 - lift * 0.15))
    for i in range(len(rings) - 1):
        for k in range(n):
            j = (k + 1) % n
            faces.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    crown = _mesh(name + "_crown", verts, faces, cloth, body)
    for f in crown.data.polygons:
        f.use_smooth = True
    ring = [(0.0848 * math.cos(2 * math.pi * k / n), 0.0908 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    bv = [(x, y, z) for z in (0.002, 0.036) for x, y in ring]
    _mesh(name + "_bandm", bv, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], bandm, body)
    for z, r in ((0.038, 0.0014), (0.0785 + 0.0, 0.0)):
        if r:
            dp.tube(name + "_pipe", [(1.005 * x, 1.005 * y, z) for x, y in ring], r, cloth, body, cyclic=True)
    # the peak: a crescent that slopes down toward the front
    m = 28
    verts, faces = [], []
    for row, (grow, drop) in enumerate(((0.0, 0.0), (0.030, 0.010), (0.056, 0.024))):
        for k in range(m + 1):
            u = k / m
            a = math.radians(205 + 130 * u)
            w = math.sin(math.pi * u) ** 0.55
            verts.append(((0.085 + grow * w * 0.65) * math.cos(a), (0.091 + grow * w) * math.sin(a), 0.014 - drop * w))
    base = len(verts)
    verts += [(x, y, z - 0.0035) for x, y, z in verts]
    for row in range(2):
        for k in range(m):
            i = row * (m + 1) + k
            faces.append((i, i + 1, i + m + 2, i + m + 1))
            faces.append((base + i + m + 1, base + i + m + 2, base + i + 1, base + i))
    for k in range(m):
        i = 2 * (m + 1) + k
        faces.append((i, i + 1, base + i + 1, base + i))
    peak = _mesh(name + "_peakm", verts, faces, gloss, body)
    for f in peak.data.polygons:
        f.use_smooth = True
    # gold chin cord across the front of the band, with a button at each end
    for dz, rr in ((0.020, 0.0026), (0.0255, 0.0022)):
        pts = [(0.0875 * math.cos(math.radians(a)), 0.0938 * math.sin(math.radians(a)), dz) for a in range(208, 333, 8)]
        dp.tube(name + "_cord", pts, rr, goldm, body)
    for a in (208, 328):
        x, y = 0.088 * math.cos(math.radians(a)), 0.094 * math.sin(math.radians(a))
        dp.vlathe(name + "_button", [(0.0, 0.0), (0.0, 0.006), (0.004, 0.005), (0.006, 0.0)], 20, [goldm], parent=body, loc=(x, y, 0.019))
    # the badge: a blank gold disc between two plain wings, on the front of the crown's rise
    badge = emp(name + "_badge", body, (0, -0.1035, 0.069), (math.radians(74), 0, 0))
    for sx in (-1, 1):
        for i in range(3):
            w0, y0 = 0.040 - 0.008 * i, 0.004 - 0.0055 * i
            pts = [(sx * 0.010, y0), (sx * w0, y0 + 0.003), (sx * (w0 - 0.006), y0 - 0.0028), (sx * 0.010, y0 - 0.0038)]
            dp.plate(name + "_wing", pts if sx > 0 else pts[::-1], 0.0024, goldm, badge)
    dp.plate(name + "_disc", [(0.013 * math.cos(2 * math.pi * k / 24), 0.015 * math.sin(2 * math.pi * k / 24)) for k in range(24)],
             0.0045, goldm, badge, bevel=0.001)
    p["size"] = (0.25 * s, 0.27 * s)
    return p


# ----------------------------------------------------------------------------- shot 10: certification form

def _stamp_tool(name):
    """An upright rubber stamp: rubber face, wooden block, turned knob. Root at the rubber's underside."""
    p = P(root=emp(name))
    r = p.root
    wood = dp.mat_wood(name + "_wood", (0.30, 0.15, 0.06), (0.12, 0.055, 0.022), scale=3.0)
    slab(name + "_rubber", 0.132, 0.046, 0.008, col_mat("mx_rubber", (0.012, 0.10, 0.03), rough=0.65), r)
    slab(name + "_block", 0.142, 0.054, 0.024, wood, r, 0, 0, 0.008, bevel=0.004)
    slab(name + "_brassline", 0.100, 0.014, 0.0006, mat("brass"), r, 0, 0, 0.032)
    dp.vlathe(name + "_knob", [(0.032, 0.0), (0.032, 0.016), (0.040, 0.009), (0.060, 0.009), (0.070, 0.019), (0.086, 0.019), (0.095, 0.010), (0.097, 0.0)],
              40, [wood], parent=r)
    return p


@state("FORM", [("main", (0.0, -0.09, 0), 0.50, 64, 5.6), ("close", (0.040, -0.13, 0.01), 0.30, 58, 4.0)])
def l_form(D, stamp="APPROVED", title="CERTIFICATION FORM"):
    w, h = 0.29, 0.215
    p = sheet("mx_form", w, h, "ivory")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.018
    T(r, title, 0.019, x0, h / 2 - 0.032, z, align="LEFT", max_w=x1 - x0)
    rule(r, x0, x1, h / 2 - 0.043, z, 0.0022)
    rnd = random.Random(10)
    ink, lines = Ink(), Ink()
    y = h / 2 - 0.062
    for i in range(3):
        for a, b in ((x0, -0.006), (0.006, x1)):
            ink.words(a, a + 0.060, y, 0.0036, rnd)
            lines.rect(a, y - 0.017, b, y - 0.0163)
            ink.words(a + 0.004, b - 0.03, y - 0.012, 0.0045, rnd)
        y -= 0.027
    for i in range(3):
        lines.frame(x0, y - 0.006 - i * 0.014, x0 + 0.008, y + 0.002 - i * 0.014, 0.0008)
        ink.words(x0 + 0.014, -0.035, y - 0.004 - i * 0.014, 0.0036, rnd, short=(i == 2))
    ink.build("mx_form_bars", mat("ink_gray"), r, z + Z_PRINT)
    lines.build("mx_form_rules", mat("ink"), r, z + Z_PRINT)
    sx, sy = 0.052, -0.066
    box_frame(r, sx, sy, 0.158, 0.056, z, 0.001)
    imp = dp.stamp(stamp, r, sx, sy, z + Z_PEN, size=0.025, turn=-5, material="ink_green")
    p["stamp"] = _hide(imp)
    _at(p, D, 0.0, -0.09, -1.5)
    tool = _stamp_tool("mx_tool")
    root = tool.root
    # where the impression is, on the desk
    a = math.radians(-1.5)
    px = 0.0 + sx * math.cos(a) - sy * math.sin(a)
    py = -0.09 + sx * math.sin(a) + sy * math.cos(a)
    root.location = (px, py, D["top"] + T_SHEET + 0.0007)
    root.rotation_euler = (0, 0, math.radians(-7.5))
    _hide(root)
    return {"page": p, "tool": tool, "contact": tuple(root.location), "done": [lambda: set_shown(p["stamp"], True)]}


def _land(tool, contact, f):
    """The stamp tool comes in from the upper right, lands at f, and leaves the same way."""
    root = tool.root
    cx, cy, cz = contact
    key_show(root, f - 14)
    for fr, v in ((f - 14, (cx + 0.34, cy + 0.02, cz + 0.14)), (f - 5, (cx, cy, cz + 0.06)), (f - 1, (cx, cy, cz)), (f + 3, (cx, cy, cz)),
                  (f + 9, (cx + 0.01, cy, cz + 0.07)), (f + 20, (cx + 0.36, cy + 0.03, cz + 0.14))):
        root.location = v
        root.keyframe_insert("location", frame=fr)
    pp.key_hide(root, f + 21)


# ----------------------------------------------------------------------------- shot 21: contract

@state("CONTRACT", [("main", (0.0, -0.10, 0), 0.47, 66, 5.6), ("close", (0.0, -0.122, 0), 0.31, 70, 5.6)])
def l_contract(D, clause="$1 MILLION PER PLANE IF SIMULATOR TRAINING IS REQUIRED", source="PER HOUSE COMMITTEE REPORT (2020)", title="CONTRACT"):
    w, h = 0.23, 0.245
    p = sheet("mx_contract", w, h, "paper")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.018
    T(r, title, 0.019, 0.0, h / 2 - 0.030, z, spacing=1.15)
    rule(r, x0, x1, h / 2 - 0.041, z, 0.0016)
    bars_text(r, x0, x1, h / 2 - 0.052, 0.038, z, seed=21)
    s = 0.020
    y = 0.022
    p["bands"] = []
    T(r, "\u00a7", 0.017, x0 - 0.009, y - 0.002, z)
    for ln in wrap(clause, s, x1 - x0 - 0.006):
        t = T(r, ln, s, x0 + 0.003, y, z, align="LEFT", max_w=x1 - x0 - 0.006)
        a, b, _, _ = dp.text_box(t)
        p["bands"].append(_hide(band(r, x0 + 0.003 + a - 0.003, x0 + 0.003 + b + 0.003, y - s * 0.25, y + s * 0.93, z)))
        y -= s * 1.40
    bars_text(r, x0, x1, y + 0.002, -h / 2 + 0.063, z, seed=22)
    rule(r, x0, x0 + 0.07, -h / 2 + 0.055, z, 0.0008)
    for i, ln in enumerate(wrap(source, 0.0168, 0.175)):
        T(r, ln, 0.0168, x0, -h / 2 + 0.036 - i * 0.021, z, align="LEFT", max_w=x1 - x0)
    _at(p, D, 0.0, -0.10, -1.5)
    dp.paper_clip("mx_clip", p.root, 0.060, h / 2 - 0.006, T_SHEET + 0.0004, turn=80)
    return {"page": p, "pen": _pen(D, 0.160, -0.15, 70), "done": [lambda: set_shown(p["bands"], True)]}


# ----------------------------------------------------------------------------- shot 22: the requirement

@state("REQUIRE", [("main", (0.0, -0.105, 0), 0.52, 70, 6.3)])
def l_require(D, lines=("SAME PLANE", "SAME PILOTS", "NO SIMULATOR"), title="PROJECT FORM", label="REQUIREMENT"):
    w, h = 0.30, 0.255
    p = sheet("mx_require", w, h, "paper")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.018
    T(r, title, 0.0165, x0, h / 2 - 0.028, z, align="LEFT")
    rule(r, x0, x1, h / 2 - 0.037, z, 0.0018)
    T(r, label, 0.017, x0, h / 2 - 0.057, z, align="LEFT")
    top, bot = h / 2 - 0.064, -0.022
    box_frame(r, 0.0, (top + bot) / 2, x1 - x0, top - bot, z, 0.0016)
    p["texts"], p["veils"] = [], []
    for i, ln in enumerate(lines):
        y = top - 0.025 - i * 0.026
        t, v = _written(r, ln, 0.023, 0.0, y, z, x1 - x0 - 0.02, ink="ink", align="CENTER")
        t.data.font = bpy.data.fonts.load(dp.FONTS["bold"], check_existing=True)
        v.location.z += 0.0001
        p["texts"].append(t)
        p["veils"].append(v)
    p["arrows"], p["heads"], p["boxes"] = [], [], []
    by = -h / 2 + 0.030
    for bx in (-0.092, 0.0, 0.092):
        a, b = (bx * 0.22, bot - 0.004), (bx, by + 0.026)
        c = _hide(line(r, [a, b], 0.0011, mat("ink"), z, "arrow"))
        hd = _hide(pp.arrow_head(r, b[0], b[1], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 0.011, mat("ink"), z))
        box = emp("mx_blank", r, (bx, by, 0))
        box_frame(box, 0, 0, 0.076, 0.044, z, 0.0012)
        _hide(box)
        p["arrows"].append(c)
        p["heads"].append(hd)
        p["boxes"].append(box)
    _at(p, D, 0.0, -0.11, -1.0)

    def done():
        for v in p["veils"]:
            gp._set_veil(v, 1.0)
        set_shown(p["arrows"] + p["heads"] + p["boxes"], True)

    return {"page": p, "pen": _pen(D, 0.185, -0.13, 74), "done": [done]}


# ----------------------------------------------------------------------------- shot 38: flight-test clipboard

@state("TEST", [("main", (0.0, -0.10, 0), 0.47, 62, 5.6)])
def l_test(D, date="MARCH 2016", note="LOW SPEED: PROBLEM", title="FLIGHT TEST"):
    w, h = 0.26, 0.20
    p, f, z = _clipboard("mx_test", w, h)
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.018
    T(f, title, 0.019, x0, h / 2 - 0.036, z, align="LEFT")
    rule(f, x0, x1, h / 2 - 0.047, z, 0.0018)
    y = h / 2 - 0.080
    T(f, "DATE", 0.0095, x0, y, z, mat("ink_gray"), align="LEFT")
    rule(f, x0 + 0.032, x1, y - 0.003, z, 0.0008)
    T(f, date, 0.021, x0 + 0.040, y, z, align="LEFT")
    y -= 0.044
    for i in range(2):
        rule(f, x0, x1, y - 0.004 - i * 0.030, z, 0.0008)
    text, veil = _written(f, note, 0.021, x0 + 0.003, y, z, x1 - x0 - 0.008)
    bars_text(f, x0, x1, y - 0.048, -h / 2 + 0.014, z, seed=38)
    _at(p, D, 0.0, -0.105, -2.0)
    p["veil"] = veil
    return {"page": p, "veil": veil, "pen": _pen(D, 0.178, -0.14, 66), "done": [lambda: gp._set_veil(veil, 1.0)]}


# ----------------------------------------------------------------------------- shots 41 42 139 140: design and analysis

def _wedge(parent, x, y, z, R, deg):
    """A drawn angle: a flat red sector with ink edges and a baseline; returns the middle of its outer arc."""
    pts = [(x, y)] + [(x + R * math.cos(math.radians(deg * k / 16)), y + R * math.sin(math.radians(deg * k / 16))) for k in range(17)]
    ink = Ink()
    ink.polys.append(pts)
    ink.build("wedge", red_pencil(), parent, z + Z_PRINT)
    ed = Ink().poly(pts, 0.0012, closed=True)
    ed.seg((x - 0.008, y), (x + R + 0.012, y), 0.0009)
    ed.build("wedge_edge", mat("ink"), parent, z + Z_INK)
    a = math.radians(deg * 0.5)
    return (x + R * math.cos(a), y + R * math.sin(a))


def _doc(name, title, deg, version, w=0.20, h=0.225):
    p = sheet(name, w, h, "paper")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.015, w / 2 - 0.015
    T(r, title, 0.023, 0.0, h / 2 - 0.031, z, max_w=x1 - x0)
    rule(r, x0, x1, h / 2 - 0.042, z, 0.0018)
    bars_text(r, x0, x1, h / 2 - 0.052, h / 2 - 0.078, z, seed=len(title))
    p["tip"] = _wedge(r, x0 + 0.014, -0.030, z, 0.135, deg)
    bars_text(r, x0, x0 + 0.085, -0.050, -h / 2 + 0.016, z, seed=len(title) + 3)
    v = emp(name + "_v", r, (x1 - 0.028, -h / 2 + 0.036, 0))
    if version == "v1":
        box = Ink().frame(-0.028, -0.018, 0.028, 0.018, 0.0028).frame(-0.0235, -0.0135, 0.0235, 0.0135, 0.0008)
        box.build("v_frame", mat("ink_blue"), v, z + Z_PEN)
        T(v, version, 0.027, 0.0, -0.0085, z + Z_PEN - Z_INK, mat("ink_blue"))
        v.rotation_euler = (0, 0, math.radians(-8))
    else:
        box_frame(v, 0, 0, 0.056, 0.036, z, 0.0016)
        T(v, version, 0.027, 0.0, -0.0085, z, mat("ink"))
    p["version"] = v
    return p


@state("DOCS", [("main", (0.0, -0.095, 0), 0.56, 68, 7.1), ("close", (0.0, -0.105, 0), 0.43, 72, 7.1)])
def l_docs(D, left="DESIGN", right="SAFETY ANALYSIS"):
    a = _at(_doc("mx_design", left, 27.0, "v2"), D, -0.112, -0.095, 1.5)
    b = _at(_doc("mx_analysis", right, 6.5, "v1"), D, 0.112, -0.095, -1.5)
    _hide(b["version"])
    bpy.context.view_layer.update()
    z = D["top"] + T_SHEET + 0.0004
    from mathutils import Vector
    pa = a.root.matrix_world @ Vector((*a["tip"], 0))
    pb = b.root.matrix_world @ Vector((*b["tip"], 0))
    pts = []
    for k in range(33):
        u = k / 32
        bulge = math.sin(math.pi * u)
        pts.append((pa.x + (pb.x - pa.x) * u + 0.0004 * math.sin(k * 2.3), pa.y + (pb.y - pa.y) * u + 0.042 * bulge))
    root = emp("mx_link", None)
    curve = _hide(line(root, pts, 0.0013, red_pencil(), z, "link"))
    ends = []
    for q in (pts[0], pts[-1]):
        o = dp.tube("linkend", [(q[0] + 0.006 * math.cos(t * math.pi / 8), q[1] + 0.006 * math.sin(t * math.pi / 8), z + 0.001) for t in range(17)],
                    0.0009, red_pencil(), root)
        ends.append(_hide(o))
    # the red pencil itself, lying in front
    pencil = _pen(D, 0.02, -0.245, 8)
    pencil["body"].data.materials[0] = red_pencil()
    return {"design": a, "analysis": b, "link": curve, "ends": ends, "pen": pencil,
            "done": [lambda: set_shown([b["version"], curve] + ends, True)]}


def _frame(name, iw, ih):
    """A wooden picture frame lying flat, with a gilt lip and a card back."""
    p = P(root=emp(name))
    r = p.root
    wood = dp.mat_wood(name + "_wood", (0.16, 0.07, 0.025), (0.05, 0.02, 0.008), scale=2.0, coat=0.35)
    slab(name + "_back", iw + 0.004, ih + 0.004, 0.002, mat("card"), r)
    for inner, outer, t, m in ((0.005, 0.028, 0.016, wood), (0.0, 0.0052, 0.011, mat("gold_foil"))):
        a, b = (iw / 2 + inner, ih / 2 + inner), (iw / 2 + outer, ih / 2 + outer)
        ci = [(-a[0], -a[1]), (a[0], -a[1]), (a[0], a[1]), (-a[0], a[1])]
        co = [(-b[0], -b[1]), (b[0], -b[1]), (b[0], b[1]), (-b[0], b[1])]
        for k in range(4):
            j = (k + 1) % 4
            dp.plate(f"{name}_bar{k}", [co[k], co[j], ci[j], ci[k]], t, m, r, bevel=0.0018 if outer > 0.01 else 0.0004)
    p["size"] = (iw + 0.056, ih + 0.056)
    return p


@state("FRAME", [("main", (0.035, -0.085, 0), 0.66, 66, 6.3)])
def l_frame(D, tag="$$$", title="SAFETY ANALYSIS"):
    pg = _doc("mx_alone", title, 6.5, "v1")
    fr = _at(_frame("mx_frame", 0.214, 0.239), D, 0.105, -0.095, -2.0)
    start = (-0.165, -0.115, D["top"] + 0.0006, 7.0)
    end = (0.105, -0.095, D["top"] + 0.0026, -2.0)
    pg.at(*start)
    t = pp.price_tag(tag, name="mx_tag")
    t.root.scale = (1.35, 1.35, 1.35)
    _at(t, D, 0.280, -0.200, -8, 0.019)
    _hide(t.root)

    def put():
        pg.at(*end)
        set_shown(t.root, True)

    return {"page": pg, "frame": fr, "tag": t, "start": start, "end": end, "done": [put]}


# ----------------------------------------------------------------------------- shot 44: simulator test list

@state("SIMLIST", [("main", (0.0, -0.10, 0), 0.48, 66, 5.6)])
def l_simlist(D, rows=("0.6\u00b0 PUSH", "2.5\u00b0 PUSH", "REPEATED"), title="SIMULATOR TESTS"):
    w, h = 0.27, 0.215
    p, f, z = _clipboard("mx_sim", w, h, "ivory")
    x0, x1 = -w / 2 + 0.020, w / 2 - 0.020
    T(f, title, 0.019, 0.0, h / 2 - 0.040, z, max_w=x1 - x0)
    rule(f, x0, x1, h / 2 - 0.052, z, 0.0018)
    p["boxes"] = []
    for i, row in enumerate(rows):
        y = h / 2 - 0.090 - i * 0.043
        box_frame(f, x0 + 0.016, y + 0.0075, 0.028, 0.028, z, 0.0018)
        T(f, row, 0.022, x0 + 0.044, y, z, align="LEFT")
        rule(f, x0, x1, y - 0.017, z, 0.0005, mat("ink_light"))
        p["boxes"].append((x0 + 0.016, y + 0.0075))
    tk = _hide(line(f, [(x0 + 0.005, h / 2 - 0.083), (x0 + 0.013, h / 2 - 0.094), (x0 + 0.038, h / 2 - 0.066)], 0.0021, mat("ink_blue"), z, "tick"))
    _at(p, D, 0.0, -0.105, -1.5)
    return {"page": p, "tick": tk, "pen": _pen(D, 0.182, -0.14, 72), "done": [lambda: set_shown(tk, True)]}


# ----------------------------------------------------------------------------- shots 47 48 142: the manual

def _blue(name):
    return dp.mat_mottled(name, (0.016, 0.040, 0.10), rough=0.5, scale=1600.0, contrast=0.12, bump=0.10)


def _binder_closed(name, spine):
    """A thick ring binder lying shut, spine at the left, page block visible at the front and right."""
    w, h = 0.235, 0.285
    p = P(root=emp(name))
    r = p.root
    cover = _blue(name + "_cover")
    slab(name + "_back", w, h, 0.005, cover, r, bevel=0.0018)
    for i in range(14):                                            # the thick stack of pages, leaf by leaf
        off = 0.0006 * ((i * 7) % 3)
        slab(f"{name}_leaf{i}", w - 0.030, h - 0.018, 0.0028, mat("paper" if i % 2 else "ivory"), r, 0.004 + off, 0, 0.005 + i * 0.003)
    slab(name + "_front", w, h, 0.005, cover, r, 0, 0, 0.047, bevel=0.0018)
    slab(name + "_spine", 0.014, h, 0.052, cover, r, -w / 2 + 0.002, 0, 0, bevel=0.005)
    z = 0.052
    slab(name + "_label", 0.180, 0.052, 0.0004, mat("label"), r, 0.008, 0.066, z)
    T(r, spine, 0.021, 0.008, 0.0585, z + 0.0004, max_w=0.165)
    # the spine's own lettering, on a strip along the top of the spine
    t = T(r, spine, 0.012, -w / 2 + 0.017, -0.004, z + 0.0004, mat("ink_white"), max_w=0.12)
    t.rotation_euler = (0, 0, math.radians(90))
    for y in (-0.09, 0.09):
        dp.tube(name + "_grip", [(-w / 2 + 0.028, y - 0.018, z + 0.0006), (-w / 2 + 0.028, y + 0.018, z + 0.0006)], 0.0022, mat("steel"), r, smooth=False)
    p["size"] = (w, h)
    return p


def _manual_page(name, heading):
    w, h = 0.19, 0.25
    p = sheet(name, w, h, "ivory")
    r, z = p.root, T_SHEET
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.014
    T(r, heading, 0.034, x0, h / 2 - 0.048, z, align="LEFT")
    rule(r, x0, x1, h / 2 - 0.062, z, 0.002)
    bars_text(r, x0, x1, h / 2 - 0.075, -0.010, z, seed=47)
    box_frame(r, 0.002, -0.048, x1 - x0, 0.050, z, 0.0008)
    for i in range(3):
        rule(r, x0 + 0.012, x1 - 0.022 - i * 0.02, -0.034 - i * 0.013, z, 0.003, mat("ink_gray"))
    bars_text(r, x0, x1, -0.082, -h / 2 + 0.014, z, seed=48)
    return p


@state("MANUAL", [("main", (0.008, -0.095, 0.025), 0.60, 56, 6.3)], mug_at=(-0.42, 0.16))
def l_manual(D, spine="PILOT MANUAL", heading="MCAS", stamp="APPROVED"):
    b = _at(_binder_closed("mx_manual", spine), D, -0.105, -0.085, 1.0)
    pg = _manual_page("mx_mpage", heading)
    inside = (-0.110, -0.092, D["top"] + 0.026, 1.0)
    out = (0.150, -0.085, D["top"] + 0.0008, -3.5)
    pg.at(*inside)
    slip = sheet("mx_slip", 0.165, 0.062, "card", T_CARD)
    box_frame(slip.root, 0, 0, 0.155, 0.052, T_CARD, 0.0007)
    imp = dp.stamp(stamp, slip.root, 0.0, 0.0, T_CARD + Z_PEN, size=0.021, turn=-5, material="ink_blue")
    _at(slip, D, 0.118, -0.212, 3.0, 0.0012)
    _hide(slip.root)

    def done():
        pg.at(*out)
        set_shown(slip.root, True)

    return {"binder": b, "page": pg, "slip": slip, "stamp": imp, "inside": inside, "out": out, "done": [done]}


def _binder_open(name, h=0.275, w=0.205):
    """The manual lying open: two page blocks, three rings. p["left"], p["right"] are empties on the page tops."""
    p = P(root=emp(name))
    r = p.root
    cover = _blue(name + "_cover")
    slab(name + "_cover", 2 * w + 0.040, h + 0.018, 0.005, cover, r, bevel=0.002)
    for key, s in (("left", -1), ("right", 1)):
        cx = s * (w / 2 + 0.008)
        for i in range(5):
            slab(f"{name}_{key}{i}", w, h, 0.0024, mat("paper" if i % 2 else "ivory"), r, cx + s * 0.0007 * (4 - i), 0, 0.005 + i * 0.0025)
        p[key] = emp(f"{name}_{key}", r, (cx, 0, 0.005 + 4 * 0.0025 + 0.0024))
        for y in (-0.09, 0.0, 0.09):
            Ink().disc(-s * (w / 2 - 0.008), y, 0.0032).build("hole", mat("ink_gray"), p[key], Z_PRINT)
    for y in (-0.09, 0.0, 0.09):
        pts = [(0.017 * math.cos(math.radians(a)), y, 0.012 + 0.019 * math.sin(math.radians(a))) for a in range(-5, 186, 19)]
        dp.tube(name + "_ring", pts, 0.0026, mat("steel"), r)
    slab(name + "_bar", 0.014, h - 0.02, 0.004, mat("steel"), r, 0, 0, 0.005, bevel=0.0012)
    p["size"] = (2 * w + 0.040, h + 0.018)
    p["pw"], p["ph"] = w, h
    return p


@state("GLOSSARY", [("main", (0.015, -0.10, 0.02), 0.53, 68, 6.3), ("close", (0.118, -0.105, 0.017), 0.27, 70, 5.6)], mug_at=(-0.40, 0.16))
def l_glossary(D, term="MCAS", title="GLOSSARY"):
    b = _at(_binder_open("mx_gloss"), D, 0.0, -0.10, 0.0)
    w, h = b["pw"], b["ph"]
    x0, x1 = -w / 2 + 0.022, w / 2 - 0.014
    bars_text(b["left"], -w / 2 + 0.014, w / 2 - 0.022, h / 2 - 0.022, -h / 2 + 0.020, 0.0, seed=481)
    r = b["right"]
    T(r, title, 0.019, x0, h / 2 - 0.033, 0.0, align="LEFT")
    rule(r, x0, x1, h / 2 - 0.044, 0.0, 0.0018)
    rnd = random.Random(482)
    ink = Ink()
    hit = -0.006
    y = h / 2 - 0.062
    while y > -h / 2 + 0.018:
        if abs(y - hit) > 0.020:
            ink.rect(x0, y, x0 + rnd.uniform(0.022, 0.040), y + 0.0048)
            ink.words(x0 + 0.050, x1, y + 0.0006, 0.0036, rnd)
            ink.words(x0 + 0.050, x1, y - 0.0080, 0.0036, rnd, short=True)
        y -= 0.022
    ink.build("mx_gloss_bars", mat("ink_gray"), r, Z_PRINT)
    T(r, term, 0.022, x0, hit - 0.008, 0.0, align="LEFT")
    d = Ink()
    d.words(x0 + 0.080, x1, hit - 0.0015, 0.0045, random.Random(483))
    d.words(x0 + 0.080, x1 - 0.02, hit - 0.011, 0.0045, random.Random(484))
    d.build("mx_gloss_def", mat("ink_gray"), r, Z_PRINT)
    hl = _hide(band(r, x0 - 0.004, x1 + 0.002, hit - 0.014, hit + 0.014, 0.0))
    return {"binder": b, "bands": [hl], "done": [lambda: set_shown(hl, True)]}


@state("BLANK", [("main", (0.030, -0.085, 0.025), 0.70, 46, 5.6)], mug_at=(-0.46, 0.18))
def l_blank(D):
    b = _at(_binder_open("mx_blankm"), D, -0.085, -0.095, 3.0)
    for key in ("left", "right"):
        rule(b[key], -0.075, 0.075, b["ph"] / 2 - 0.030, 0.0, 0.0006, mat("ink_light"))
    c = _at(cap("mx_cap", 1.0), D, 0.255, -0.075, -22)
    return {"binder": b, "cap": c}


# ----------------------------------------------------------------------------- shots 53 54: work ticket

@state("TICKET", [("main", (0.0, -0.10, 0), 0.43, 62, 5.6), ("close", (0.015, -0.10, 0), 0.31, 64, 4.5)])
def l_ticket(D, date="2017", text="FIX IN A LATER SOFTWARE UPDATE", title="WORK TICKET"):
    w, h = 0.255, 0.150
    p = sheet("mx_ticket", w, h, "manila", 0.0012)
    r, z = p.root, 0.0012
    xs = -w / 2 + 0.046
    dashed = Ink()
    y = -h / 2 + 0.003
    while y < h / 2 - 0.006:
        dashed.rect(xs, y, xs + 0.001, y + 0.005)
        y += 0.009
    dashed.build("perf", mat("ink"), r, z + Z_PRINT)
    Ink().disc(-w / 2 + 0.023, h / 2 - 0.028, 0.006).build("hole", mat("black"), r, z + Z_PRINT)
    dp.tube("string", [(-w / 2 + 0.023, h / 2 - 0.028, z + 0.001), (-w / 2 - 0.004, h / 2 - 0.010, z + 0.001), (-w / 2 - 0.035, h / 2 - 0.028, 0.002),
                       (-w / 2 - 0.022, h / 2 - 0.060, 0.002), (-w / 2 + 0.006, h / 2 - 0.046, z + 0.001), (-w / 2 + 0.023, h / 2 - 0.028, z + 0.001)],
            0.0009, mat("twine"), r)
    bars_text(r, -w / 2 + 0.010, xs - 0.008, 0.010, -h / 2 + 0.014, z, seed=531)
    x0, x1 = xs + 0.014, w / 2 - 0.014
    T(r, title, 0.0135, x0, h / 2 - 0.026, z, align="LEFT")
    T(r, date, 0.024, x1, h / 2 - 0.029, z, align="RIGHT")
    rule(r, x0, x1, h / 2 - 0.038, z, 0.002)
    s = 0.019
    yy = 0.005
    for ln in wrap(text, s, x1 - x0):
        T(r, ln, s, x0, yy, z, align="LEFT", max_w=x1 - x0)
        yy -= s * 1.45
    rule(r, x0, x1, -h / 2 + 0.034, z, 0.0008)
    bars_text(r, x0, x1, -h / 2 + 0.028, -h / 2 + 0.010, z, seed=532)
    _at(p, D, 0.0, -0.10, -3.0)
    return {"page": p, "pen": _pen(D, 0.062, -0.205, 14)}


# ----------------------------------------------------------------------------- shot 55: options brochure

def _plane_plan(s):
    """An airliner seen from above, nose toward +X (a plain generic outline), length s."""
    half = [(0.50, 0.0), (0.47, 0.030), (0.40, 0.046), (0.13, 0.048), (-0.16, 0.44), (-0.23, 0.44), (-0.10, 0.048), (-0.33, 0.040),
            (-0.46, 0.18), (-0.51, 0.18), (-0.45, 0.028), (-0.50, 0.0)]
    pts = half + [(x, -y) for x, y in reversed(half[1:-1])]
    return [(x * s, y * s) for x, y in pts]


@state("BROCHURE", [("main", (0.0, -0.10, 0), 0.47, 68, 5.6), ("close", (0.0, -0.12, 0), 0.33, 72, 5.6)])
def l_brochure(D, item="ALARM FOR THE SENSOR", price="$$$", title="OPTIONS"):
    w, h = 0.26, 0.255
    p = sheet("mx_broch", w, h, "paper", 0.0006)
    r, z = p.root, 0.0006
    gloss = e2f.mat_plain("mx_gloss_stock", (0.70, 0.71, 0.72), rough=0.16, **{"Specular IOR Level": 0.18})
    slab("mx_broch_face", w, h, 0.0001, gloss, r, 0, 0, z)
    z += 0.0001
    sky = e2f.mat_plain("mx_broch_sky", (0.012, 0.045, 0.13), rough=0.18, **{"Specular IOR Level": 0.18})
    ph = 0.086
    Ink().rect(-w / 2 + 0.008, h / 2 - ph, w / 2 - 0.008, h / 2 - 0.008).build("hero", sky, r, z + Z_PRINT)
    streak = Ink()
    for dy, a in ((0.014, -0.085), (-0.016, -0.075)):
        streak.seg((a, h / 2 - ph / 2 + dy - 0.006), (a + 0.09, h / 2 - ph / 2 + dy), 0.0016)
    streak.build("streak", e2f.mat_plain("mx_streak", (0.07, 0.17, 0.35), rough=0.3), r, z + Z_PRINT * 1.6)
    plane = Ink()
    plane.polys.append([(x + 0.022, y + h / 2 - ph / 2 - 0.004) for x, y in _plane_plan(0.082)])
    plane.build("plane", mat("ink_white"), r, z + Z_PRINT * 2.2)
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    y = h / 2 - ph - 0.027
    T(r, title, 0.020, x0, y, z, align="LEFT")
    rule(r, x0, x1, y - 0.010, z, 0.0018)
    rnd = random.Random(55)
    p["bands"] = []
    y -= 0.032
    for i in range(5):
        if i == 2:
            t = T(r, item, 0.020, x0, y, z, align="LEFT", max_w=x1 - x0 - 0.040)
            T(r, price, 0.020, x1, y, z, align="RIGHT")
            p["bands"].append(_hide(band(r, x0 - 0.004, x1 + 0.004, y - 0.007, y + 0.018, z)))
        else:
            bars = Ink()
            bars.words(x0, x0 + rnd.uniform(0.09, 0.135), y + 0.001, 0.0055, rnd)
            bars.rect(x1 - 0.022, y + 0.001, x1, y + 0.0065)
            bars.build("item", mat("ink_gray"), r, z + Z_PRINT)
        rule(r, x0, x1, y - 0.010, z, 0.0004, mat("ink_light"))
        y -= 0.026
    _at(p, D, 0.0, -0.105, -1.5)
    return {"page": p, "bands": p["bands"], "done": [lambda: set_shown(p["bands"], True)]}


# ----------------------------------------------------------------------------- shot 63: installation checklist

@state("CHECK", [("main", (0.0, -0.10, 0), 0.47, 64, 5.6)])
def l_check(D, title="INSTALLATION TEST", field="VALUES"):
    w, h = 0.26, 0.205
    p, f, z = _clipboard("mx_check", w, h)
    x0, x1 = -w / 2 + 0.018, w / 2 - 0.018
    T(f, title, 0.019, x0, h / 2 - 0.038, z, align="LEFT", max_w=x1 - x0)
    rule(f, x0, x1, h / 2 - 0.049, z, 0.0018)
    y = h / 2 - 0.078
    box_frame(f, x0 + 0.012, y, 0.023, 0.023, z, 0.0016)
    rnd = random.Random(63)
    ink = Ink()
    ink.words(x0 + 0.034, x1 - 0.03, y + 0.0015, 0.0065, rnd)
    ink.words(x0 + 0.034, x1 - 0.08, y - 0.0095, 0.0045, rnd)
    ink.build("check_bars", mat("ink_gray"), f, z + Z_PRINT)
    tk = _hide(line(f, [(x0 + 0.003, y + 0.002), (x0 + 0.010, y - 0.007), (x0 + 0.031, y + 0.017)], 0.0019, mat("ink_blue"), z, "tick"))
    y = -0.022
    T(f, field, 0.022, x0 + 0.010, y - 0.007, z, align="LEFT")
    cx, fw = 0.049, 0.116
    box_frame(f, cx, y, fw, 0.030, z, 0.0012)
    rg = _hide(pp.ring(f, cx, y, z, fw / 2 + 0.016, 0.027, red_pencil(), radius=0.0012, seed=63))
    bars_text(f, x0, x1, -0.058, -h / 2 + 0.014, z, seed=64)
    _at(p, D, 0.0, -0.105, -1.5)
    return {"page": p, "tick": tk, "ring": rg, "pen": _pen(D, 0.178, -0.14, 70), "done": [lambda: set_shown([tk, rg], True)]}


# ----------------------------------------------------------------------------- shots 68 69 144: the technical logbook

@state("LOG", [("main", (0.0, -0.095, 0.01), 0.49, 66, 5.6), ("close", (0.0, -0.092, 0.01), 0.37, 70, 5.6)], mug_at=(-0.38, 0.14))
def l_log(D, entry="IAS / ALT DISAGREE", missing=("STICK SHAKER ALL FLIGHT", "TRIM CUT OUT"), title="TECHNICAL LOGBOOK"):
    w, h = 0.285, 0.220
    p = P(root=emp("mx_log"))
    cover = dp.mat_mottled("mx_logcover", (0.020, 0.055, 0.040), rough=0.75, scale=1800.0, contrast=0.2, bump=0.2)
    slab("mx_logcov", w + 0.018, h + 0.016, 0.004, cover, p.root, -0.002, 0, 0, bevel=0.0015)
    for i in range(4):
        slab(f"mx_logleaf{i}", w + 0.002 - 0.0006 * i, h + 0.001, 0.0016, mat("paper"), p.root, 0.0018 - 0.0006 * i, -0.0008 * (3 - i), 0.004 + i * 0.0017)
    f = emp("mx_logpage", p.root, (0, 0, 0.004 + 4 * 0.0017))
    slab("mx_logsheet", w, h, T_SHEET, mat("ivory"), f)
    z = T_SHEET
    Ink().rect(-w / 2, -h / 2, -w / 2 + 0.009, h / 2).build("binding", cover, f, z + Z_PRINT)
    x0, x1 = -w / 2 + 0.022, w / 2 - 0.012
    T(f, title, 0.016, x0, h / 2 - 0.026, z, align="LEFT")
    rule(f, x0, x1, h / 2 - 0.035, z, 0.0018)
    lines = Ink()
    y = h / 2 - 0.052
    while y > -h / 2 + 0.010:
        lines.rect(x0, y, x1, y + 0.0004)
        y -= 0.0205
    for x in (x0, x0 + 0.018, x1):
        lines.rect(x, -h / 2 + 0.010, x + 0.0006, h / 2 - 0.035)
    lines.build("logrules", e2f.mat_plain("mx_ruleblue", (0.16, 0.24, 0.36), rough=0.9, **dp.MATTE), f, z + Z_PRINT * 0.6)
    T(f, "1", 0.012, x0 + 0.009, h / 2 - 0.068, z, mat("ink_blue"), font="italic")
    text, veil = _written(f, entry, 0.022, x0 + 0.026, h / 2 - 0.070, z, x1 - x0 - 0.032, paper="ivory")
    veil.scale.z = 1.0
    p["veil"] = veil
    p["missing"] = []
    faint = col_mat("mx_faint", (0.23, 0.23, 0.24), rough=0.9)
    cx = (x0 + 0.018 + x1) / 2
    bw = x1 - x0 - 0.030
    for i, txt in enumerate(missing):
        g = emp(f"mx_miss{i}", f, (cx, -0.011 - i * 0.042, 0))
        box_frame(g, 0, 0, bw, 0.032, z + 0.00008, 0.0012, mat("ink_gray"), dashed=True)
        t = T(g, txt, 0.0198, 0.0, -0.0060, z, faint, max_w=bw - 0.014)
        p["missing"].append(_hide(g))
    p["size"] = (w + 0.018, h + 0.016)
    _at(p, D, 0.0, -0.10, -1.2)

    def done():
        gp._set_veil(veil, 1.0)
        set_shown(p["missing"], True)

    return {"page": p, "veil": veil, "missing": p["missing"], "pen": _pen(D, 0.190, -0.15, 74), "done": [done]}


# ----------------------------------------------------------------------------- animation

def key_stamp(P_, f):
    s = P_["state"]
    if s == "FORM":
        _land(P_["tool"], P_["contact"], f)
        key_show(P_["page"]["stamp"], f)
    elif s == "DOCS":
        pp.key_stamp(P_["analysis"]["version"], f)
    elif s == "MANUAL":
        key_show(P_["slip"].root, f - 10)
        r = P_["slip"].root
        a = r.location.copy()
        r.location = (a.x + 0.30, a.y - 0.02, a.z)
        r.keyframe_insert("location", frame=f - 10)
        r.location = a
        r.keyframe_insert("location", frame=f - 2)
        pp.key_stamp(P_["stamp"], f)


def key_highlight(P_, f0, f1):
    pp.key_wipe(P_.get("bands") or P_["page"]["bands"], f0, f1)


def key_fill(P_, f0, f1):
    v = P_["page"]["veils"]
    d = (f1 - f0) / len(v)
    for i, o in enumerate(v):
        gp._key_veil(o, int(f0 + i * d), int(f0 + i * d + d * 0.8))


def key_arrows(P_, f0, f1):
    p = P_["page"]
    mid = f0 + (f1 - f0) * 2 // 3
    pp.key_draw(p["arrows"], f0, mid, together=True)
    key_show(p["heads"], mid)
    key_show(p["boxes"], mid + 2, step=max(1, (f1 - mid) // 4))


def key_write(P_, f0, f1):
    gp._key_veil(P_["veil"], f0, f1)


def key_link(P_, f0, f1):
    a, b = P_["ends"]
    key_show(a, f0)
    pp.key_draw(P_["link"], f0 + 3, f1 - 3)
    key_show(b, f1)


def key_frame(P_, f0, f1):
    """The page slides over the frame's edge and settles in it."""
    pg, (x0, y0, z0, t0), (x1, y1, z1, t1) = P_["page"], P_["start"], P_["end"]
    r = pg.root
    for k in range(9):
        u = k / 8
        s = u * u * (3 - 2 * u)
        lift = 0.024 * min(1.0, 4 * u, 4 * (1 - u))
        r.location = (x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, z0 + (z1 - z0) * s + lift)
        r.rotation_euler = (0, 0, math.radians(t0 + (t1 - t0) * s))
        fr = int(round(f0 + (f1 - f0) * u))
        r.keyframe_insert("location", frame=fr)
        r.keyframe_insert("rotation_euler", frame=fr)


def key_tag(P_, f):
    r = P_["tag"].root
    key_show(r, f)
    a = r.location.copy()
    for fr, v in ((f, (a.x + 0.03, a.y - 0.01, a.z + 0.09)), (f + 7, (a.x, a.y, a.z)), (f + 10, (a.x, a.y, a.z + 0.006)), (f + 12, (a.x, a.y, a.z))):
        r.location = v
        r.keyframe_insert("location", frame=fr)


def key_tick(P_, f):
    pp.key_draw(P_["tick"], f, f + 7)


def key_ring(P_, f0, f1):
    pp.key_draw(P_["ring"], f0, f1)


def key_page(P_, f0, f1):
    """The page slides out from between the leaves to the right, then settles on the desk."""
    r = P_["page"].root
    (x0, y0, z0, t0), (x1, y1, z1, t1) = P_["inside"], P_["out"]
    for k, u, zu in ((0, 0.0, 0.0), (1, 0.45, 0.0), (2, 0.92, 0.0), (3, 1.0, 1.0)):
        fr = int(round(f0 + (f1 - f0) * (0.0, 0.35, 0.8, 1.0)[k]))
        r.location = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * zu)
        r.rotation_euler = (0, 0, math.radians(t0 + (t1 - t0) * u))
        r.keyframe_insert("location", frame=fr)
        r.keyframe_insert("rotation_euler", frame=fr)


def key_missing(P_, i, f):
    key_show(P_["missing"][i], f)
    o = P_["missing"][i]
    for fr, v in ((f, 0.05), (f + 7, 1.0)):
        o.scale.x = v
        o.keyframe_insert("scale", frame=fr)


# ----------------------------------------------------------------------------- stills

def _demo_keys(parts):
    """Every key function of the state over frames 0..60 (the --state KEY_<STATE> check)."""
    s = parts["state"]
    calls = {"FORM": lambda: key_stamp(parts, 30), "CONTRACT": lambda: key_highlight(parts, 10, 50),
             "REQUIRE": lambda: (key_fill(parts, 5, 30), key_arrows(parts, 32, 56)), "TEST": lambda: key_write(parts, 10, 50),
             "DOCS": lambda: (key_stamp(parts, 15), key_link(parts, 25, 55)), "FRAME": lambda: (key_frame(parts, 8, 38), key_tag(parts, 44)),
             "SIMLIST": lambda: key_tick(parts, 30), "MANUAL": lambda: (key_page(parts, 5, 35), key_stamp(parts, 50)),
             "GLOSSARY": lambda: key_highlight(parts, 15, 45), "BROCHURE": lambda: key_highlight(parts, 15, 45),
             "CHECK": lambda: (key_tick(parts, 10), key_ring(parts, 28, 52)),
             "LOG": lambda: (key_write(parts, 2, 25), key_missing(parts, 0, 32), key_missing(parts, 1, 46))}
    calls.get(s, lambda: None)()


if __name__ == "__main__" and "--state" in sys.argv and sys.argv[sys.argv.index("--state") + 1].startswith("KEY_"):
    argv = sys.argv[sys.argv.index("--") + 1:]
    OUT, name = os.path.abspath(argv[0]), argv[argv.index("--state") + 1][4:]
    scene = e2f.reset(frames=61)
    e2f.cycles(scene, samples=48, threshold=0.03)
    parts = build_papers(name, scene)
    _demo_keys(parts)
    e2f.cut_to(scene, camera(name, 0), 0)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, name, "frames 0..60")

elif __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "maxpapers.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "ALL"
    names = list(LAYOUTS) if STATE == "ALL" else STATE.split(",")
    frames = [(n, i) for n in names for i in range(len(VIEWS[n]))]
    scene = e2f.reset(frames=len(frames))
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    desk.daylight_world(scene)
    D = desk.build_desk(None, dressing="back", mug_at=MUG, calendar=False, planner=False, **LIGHT)
    groups = {}
    for n in names:
        parts = build_papers(n, scene, D=D)
        if "--raw" not in argv:
            finish(parts)
        groups[n] = parts["objects"]
    for f, (n, i) in enumerate(frames):
        e2f.cut_to(scene, camera(n, i, f"cam_{f:02d}_{n}"), f)
        print("VIEW", f, n, VIEWS[n][i][0])
    if len(names) > 1:
        for n, objs in groups.items():
            for o in objs:
                if o.hide_render or o.type == "CAMERA":
                    continue
                for f, (m, _) in enumerate(frames):
                    pp._hide_key(o, f, m != n)
    mug = bpy.data.objects.get("mug")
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
