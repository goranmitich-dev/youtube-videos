"""Solar Superstorm (video 16, photoreal remake), chapter 9 "How bad would it get?": shots 92-108, video frames
13443-15776 (2334 frames).

Frames here are chapter-local (0 = video frame 13443; see seq.py). Four scenes, one .blend each:
  desk_ruler   DESK, the scale bar, its pins and flags, the two report covers                      shots 92-97, 104
  tab_usa      TABLE, the US relief map: blink, hazard paint, state pins and rock slices, blackout  shots 98, 99, 102,
                                                                                                    103, 105-107
  desk_bars    DESK, the two-bar card and the blank test form                                       shots 100, 101
  town_dark    TOWN, the town with every window dark under the aurora                               shot 108

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch09.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch09 --stills --scene tab_usa --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. At the desk they stand on card placards or
on the pins' paper flags; over the map they are paper strips that ride with the camera; in the town they are crisp
mid-air labels.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(9)
S = CH.shot
W = CH.W
rad = math.radians
TIMES = "\u00d7"


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def wipe_on(obj, a, b, suffix, soft=0.003):
    """Print a line of ink from left to right in frames a..b."""
    bpy.context.view_layer.update()
    xs = [v[0] for v in obj.bound_box]
    mat = seq.add_reveal(seq.own_material(obj, suffix), "OBJECT", soft=soft)
    x0, x1 = min(xs) - soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)


def show(root, a, b):
    """The object and its parts are in the picture on frames a..b-1 only."""
    e2f.visible(root, a if a > 0 else None, b if b < CH.frames else None)


# ============================================================================= desk_ruler: shots 92-97, 104

LEAN = 78.0     # a placard's tilt from flat


def placard(D, lines, x, y, size, name, lift=0.0):
    """A card standing on its bottom edge, leaning back a little. lines: str or (str, factor, ink)."""
    import forecast as fc
    widest = max(fc.measure(t if isinstance(t, str) else t[0], size * (1 if isinstance(t, str) else t[1])) for t in lines)
    p = fc.card(lines, w=widest + 0.050, size=size, name=name)
    for band in p["bands"]:                   # the unused highlighter bands (a later show() would turn them on)
        bpy.data.objects.remove(band)
    p["bands"] = []
    h = p["size"][1]
    p.root.location = (x, y, D["top"] + 0.5 * h * math.sin(rad(LEAN)) + 0.001 + lift)
    p.root.rotation_euler = (rad(LEAN), 0, 0)
    return p


def flag_pin(bar, t, rows, top, side, name, color="pin_red", lean=90.0):
    """A pin on the scale bar with a paper flag of several lines. rows: (text, size, ink name, band color or None).
    side: +1 the flag flies toward the bad decade, -1 toward the bad week."""
    import desk_props as dp
    import forecast as fc
    q = fc.pin(bar, t, None, color=color, name=name, height=top)
    fw = max(fc.measure(r[0], r[1]) for r in rows) + 0.024
    fh = sum(r[1] * 1.45 for r in rows) + 0.012
    e = dp.emp(name + "_flag", q.root, (side * (fw / 2 + 0.001), 0, top - fh / 2 - 0.006), (rad(lean), 0, 0))
    dp.plate(name + "_paper", [(-fw / 2, -fh / 2), (fw / 2, -fh / 2), (fw / 2, fh / 2), (-fw / 2, fh / 2)], 0.0006, dp.mat("card"), e)
    y = fh / 2 - 0.006
    for i, (text, size, ink, bandc) in enumerate(rows):
        if bandc:
            fc.Ink().rect(-fw / 2 + 0.003, y - size * 1.40, fw / 2 - 0.003, y - size * 0.02).build(f"{name}_band{i}", fc.col_mat(f"{name}_band{i}", bandc), e, 0.0008)
        fc.T(e, text, size, 0.0, y - size * 1.07, 0.0010, dp.mat(ink))
        y -= size * 1.45
    return q


def drop(q, f, height=0.07, dur=9):
    """Come down into place (visibility is set separately with show())."""
    home = tuple(q.root.location)
    up = (home[0], home[1], home[2] + height)
    seq.keys(q.root, "location", [(f, up), (f + dur, home), (f + dur + 3, (home[0], home[1], home[2] + 0.006)), (f + dur + 6, home)])


def desk_cam(scene, name, pts, fstop=8.0):
    """A camera on the desk: pts = [(frame, target, width in m, elevation, azimuth)]."""
    cam = seq.Cam(scene, name, lens=55, fstop=fstop, clip=(0.03, 60.0), shift=-0.045).cut(pts[0][0])
    out = []
    for f, target, width, elev, az in pts:
        d = width * 55 / 36.0
        out.append((f, pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=55, fstop=fstop)))
    if len(out) == 2:
        cam.drift(out[0][0], out[1][0], out[0][1], out[1][1])
    else:
        cam.path(out)
    return cam


def end_plates(D, bar):
    """The set prints A BAD WEEK and A BAD DECADE flat on the bar, far too small on a phone: take those off and
    stand the same words on two brass plates against the bar's front."""
    import desk_props as dp
    import forecast as fc
    for o in list(bar.root.children):
        if o.name.startswith("scalebar_plate") or (o.type == "FONT" and o.data.body.startswith("A BAD")):
            bpy.data.objects.remove(o)
    size, lean = 0.0365, 62.0
    out = []
    for sx, text in ((-1, "A BAD WEEK"), (1, "A BAD DECADE")):
        w, h = fc.measure(text, size) + 0.020, size * 1.45
        e = dp.emp(f"end_{sx}", None, (sx * 0.170, -0.186, D["top"] + 0.5 * h * math.sin(rad(lean)) + 0.0006), (rad(lean), 0, 0))
        dp.plate(f"end_{sx}_brass", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.0012, dp.mat("card"), e)
        fc.T(e, text, size, 0.0, -size * 0.36, 0.0012, dp.mat("ink"))
        out.append(e)
    return out


def scene_desk_ruler(scene):
    import desk
    import forecast as fc
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False)
    z = D["top"]
    bar = fc.scale_bar()
    bar.at(0.0, -0.130, z + 0.0004, 0)
    week, decade = end_plates(D, bar)
    s92, s93, s94, s95, s96, s97, s104 = (S(n) for n in (92, 93, 94, 95, 96, 97, 104))
    beat92, beat97 = s92.beats[0], s97.beats[0]
    T_NEAR, T_FAR = 0.05, 0.86
    ink = "ink"

    # a plate that would be cut by the frame's edge is left off for that shot
    for o, spans in ((week, ((s93.a, s97.a),)), (decade, ((s93.a, s94.a),))):
        for a_, b_ in spans:
            for obj in [o] + list(o.children_recursive):
                for p in ("hide_render", "hide_viewport"):
                    e2f.key(obj, p, a_ - 1, False)
                    e2f.key(obj, p, a_, True)
                    e2f.key(obj, p, b_, False)

    # ---- the two plain pins of shot 92 (the near one until NERC's lands, the far one until its flag does)
    near = fc.pin(bar, T_NEAR, None, name="pin_near", height=0.085)
    far = fc.pin(bar, T_FAR, None, name="pin_far", height=0.085)
    drop(near, beat92.f - 2)
    drop(far, beat92.f + 6)
    show(near.root, beat92.f - 2, s97.a)
    e2f.visible(far.root, beat92.f + 6, None)
    for p in ("hide_render", "hide_viewport"):                  # off while the flagged pins stand in its place
        for o in [far.root] + list(far.root.children_recursive):
            e2f.key(o, p, s94.a - 1, False)
            e2f.key(o, p, s94.a, True)
            e2f.key(o, p, s97.a - 1, True)
            e2f.key(o, p, s97.a, False)
            e2f.key(o, p, s104.a - 1, False)
            e2f.key(o, p, s104.a, True)

    q92a = placard(D, [(s92.text, 1.0, ink)], 0.0, -0.030, 0.0405, "card92a")
    show(q92a.root, 0, beat92.f)
    q92 = placard(D, [(s92.text, 1.0, ink), (beat92.text, 1.0, "ink_red")], 0.0, -0.030, 0.0405, "card92")
    show(q92.root, beat92.f, s92.b)
    seq.keys(q92.root, "scale", [(beat92.f, (0.94,) * 3), (beat92.f + 7, (1.0,) * 3)])

    # ---- the two report covers, behind the bar
    lq = "\u2019"
    lloyd = fc.report([f"LLOYD{lq}S, 2013", "A CARRINGTON-SIZE STORM OVER NORTH AMERICA"], w=0.32, h=0.29, size=0.037, name="lloyds").at(0.060, 0.045, z + 0.0004, -3.0)
    seq.slide(lloyd.root, s93.a, s93.a + 18, (0.22, 0.02, 0.0))
    show(lloyd.root, s93.a, s94.a)
    nerc = fc.report(["NERC", f"(THE GRID{lq}S RELIABILITY AGENCY),", "2012"], w=0.46, h=0.31, size=0.048, color="ink_green", name="nerc").at(0.215, 0.064, z + 0.0004, 3.0)
    for o in list(nerc.root.children):          # the two decorative gray rules would run through "2012" at this type size
        if o.type == "MESH" and o.name.startswith("rule") and o.data.materials and o.data.materials[0].name.startswith("ink_gray"):
            bpy.data.objects.remove(o)
    seq.slide(nerc.root, s97.a, s97.a + 18, (0.22, 0.02, 0.0))
    show(nerc.root, s97.a, s104.a)

    # ---- the numbers on the far end (94), the cost under them (95)
    a94, b94 = s94.text.split(" · ")
    num = flag_pin(bar, T_FAR, [(a94, 0.0255, ink, None), (b94, 0.0255, ink, None)], 0.170, -1, "flag_num")
    drop(num, W("twenty", s94.a) - 6, 0.09)
    show(num.root, W("twenty", s94.a) - 6, s96.a)
    cost = flag_pin(bar, T_FAR + 0.0001, [(s95.text, 0.0275, "ink_red", None)], 0.082, -1, "flag_cost")
    cost.root.location.y -= 0.0006
    drop(cost, W("cost", s95.a) - 2, 0.05)
    show(cost.root, W("cost", s95.a) - 2, s96.a)

    # ---- the transformer on the long end (96)
    lo_a, lo_b = words(s96.text, "THE LONG END =", "TRANSFORMERS")
    tok = fc.token(bar, 0.985)
    tok.root.scale = (1.35,) * 3
    f_tok = W("long", s96.a)
    drop(tok, f_tok, 0.09, 10)
    show(tok.root, f_tok, s97.a)
    longf = flag_pin(bar, T_FAR + 0.0002, [(lo_a, 0.0265, ink, None), (lo_b, 0.0265, ink, None)], 0.160, -1, "flag_long")
    show(longf.root, s96.a, s97.a)

    # ---- NERC's flag near the short end (97)
    ml_a, ml_b = words(beat97.text, "MOST LIKELY:", "VOLTAGE COLLAPSE")
    nf = flag_pin(bar, 0.10, [(ml_a, 0.028, ink, None), (ml_b, 0.028, "ink_red", None)], 0.108, 1, "flag_nerc", lean=62.0)
    drop(nf, beat97.f - 3, 0.09)
    show(nf.root, beat97.f - 3, s104.a)

    # ---- the hand-made flag in the middle (104)
    sc, a, b = words(s104.text, "SCENARIO", "OUR PICK:", "THE MIDDLE")
    mid = flag_pin(bar, 0.50, [(sc, 0.0295, ink, (0.36, 0.58, 0.92)), (a, 0.0295, "ink_blue", None), (b, 0.0295, "ink_blue", None)], 0.190, 1, "flag_mid", "pin_blue")
    mid.root.rotation_euler = (0, rad(2.5), 0)                  # pushed in by hand, a little crooked
    f_mid = W("pick", s104.a) - 8
    drop(mid, f_mid, 0.11, 14)
    show(mid.root, f_mid, CH.frames)

    desk_cam(scene, "cam_92", [(s92.a, (0.0, -0.090, z + 0.055), 0.78, 31, 95), (s92.last, (0.0, -0.095, z + 0.055), 0.73, 27, 88)])
    desk_cam(scene, "cam_93", [(s93.a, (0.065, 0.065, z + 0.01), 0.56, 58, 94), (s93.last, (0.060, 0.070, z + 0.01), 0.49, 61, 88)])
    desk_cam(scene, "cam_94", [(s94.a, (0.085, -0.115, z + 0.070), 0.54, 27, 80), (s94.a + 70, (0.075, -0.115, z + 0.085), 0.50, 22, 88),
                              (s94.last, (0.065, -0.115, z + 0.085), 0.47, 20, 96)])
    desk_cam(scene, "cam_95", [(s95.a, (0.100, -0.115, z + 0.075), 0.52, 17, 74), (s95.last, (0.080, -0.115, z + 0.068), 0.43, 19, 83)])
    desk_cam(scene, "cam_96", [(s96.a, (0.150, -0.120, z + 0.072), 0.55, 30, 112), (s96.last, (0.165, -0.120, z + 0.068), 0.47, 24, 100)])
    desk_cam(scene, "cam_97", [(s97.a, (0.210, 0.062, z + 0.01), 0.56, 58, 93), (beat97.f - 36, (0.190, 0.050, z + 0.01), 0.55, 57, 90),
                              (beat97.f - 1, (0.012, -0.052, z + 0.035), 0.63, 50, 90), (s97.last, (0.010, -0.056, z + 0.040), 0.59, 48, 94)])
    desk_cam(scene, "cam_104", [(s104.a, (0.004, -0.120, z + 0.080), 0.70, 26, 98), (s104.last, (0.004, -0.125, z + 0.090), 0.625, 20, 88)])


# ============================================================================= desk_bars: shots 100, 101


def test_sheet():
    """The set's plain test form, set in type large enough for a phone, the result still blank."""
    import forecast as fc
    p = fc.form("TEST", [], w=0.30, h=0.215, name="testform")
    r, z = p.root, fc.T_SHEET
    p["title"].data.size = 0.033
    p["title"].location.y -= 0.004
    fc.T(r, "MODERN GRID vs", 0.028, 0.0, 0.030, z)
    fc.T(r, "1859-SIZE STORM", 0.028, 0.0, -0.008, z)
    fc.T(r, "RESULT:", 0.028, -0.072, -0.069, z)
    m, v = fc._pulse_mat("test_blank", (0.66, 0.66, 0.64), (0.95, 0.55, 0.02))
    fc.slab("test_fill", 0.120, 0.040, 0.00005, m, r, 0.064, -0.060, z + fc.Z_PRINT * 0.5)
    fc.box_frame(r, 0.064, -0.060, 0.120, 0.040, z + 0.0001, 0.0018)
    p["pulse"] = [v]
    return p


def scene_desk_bars(scene):
    import desk
    import forecast as fc
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False)
    z = D["top"]
    s100, s101 = S(100), S(101)
    bars = fc.bar_card((0.45, 1.0), ("MAY 2024", "1859")).at(-0.180, -0.115, z + 0.0004, 2.0)
    import desk_props as dp
    for o, x, text in zip(bars["labels"], (-0.056, 0.062), ("MAY 2024", "1859")):
        o.data.size = 0.0298
        o.scale = (1.0, 1.0, 1.0)
        o.location.x, o.location.y = x, -0.094
    fc.key_grow(bars["bars"][0], s100.a - 14, s100.a + 12)      # the card is never seen empty
    fc.key_grow(bars["bars"][1], s100.a - 8, W("half", s100.a) + 4)
    form = test_sheet().at(0.230, -0.110, z + 0.0004, -2.0)
    fc.key_pulse(form, W("test", s101.a), s101.last, period=26)

    a, b = words(s100.text, "MAY 2024:", "LESS THAN HALF OF 1859")
    c100 = placard(D, [(a, 1.0, "ink"), (b, 1.0, "ink")], -0.180, 0.012, 0.0297, "card100")
    show(c100.root, 0, s101.a)
    a, b = words(s101.text, "THE REAL TEST", "HASN'T BEEN RUN")
    c101 = placard(D, [(a, 1.0, "ink"), (b, 1.0, "ink_red")], 0.230, 0.012, 0.0297, "card101")
    show(c101.root, s101.a, CH.frames)

    desk_cam(scene, "cam_100", [(s100.a, (-0.180, -0.068, z + 0.03), 0.60, 50, 95), (s100.last, (-0.180, -0.068, z + 0.03), 0.56, 46, 86)])
    desk_cam(scene, "cam_101", [(s101.a, (0.230, -0.065, z + 0.03), 0.61, 46, 78), (s101.last, (0.230, -0.065, z + 0.03), 0.57, 49, 85)])


# ============================================================================= tab_usa: shots 98, 99, 102, 103, 105-107

CHIP = {"REAL": (0.95, 0.72, 0.25), "SCENARIO": (0.62, 0.80, 1.0)}
PAPER = (0.82, 0.79, 0.70)


def strips(cam, shot_a, shot_b, show_at, lines, y, size=0.058, hide_at=None, near=0.38, name="strip"):
    """Paper strips with dark ink that ride with the camera: one per line, stacked down from y (fractions of the frame
    height from the middle). A line that reads REAL or SCENARIO is printed on a gold or pale blue strip.
    Visible from show_at to hide_at (or the shot's end)."""
    m, lens = cam.view(show_at)
    dist = (cam.rig.pivot.matrix_world.translation - m.translation).length
    depth = dist * (1 - near)
    fh = depth * seq.SENSOR_H / lens
    root = e2f.empty(f"{name}_{show_at}", (0, 0, 0), None)
    root.parent = cam.rig.cam
    ink = seq.flat_mat("strip_ink", (0.006, 0.006, 0.008), 1.0)
    yy = y
    for i, text in enumerate(lines):
        s = size
        h = s * fh
        t = e2f.text(f"{name}_{show_at}_{i}", text, h, (0, yy * fh - h * 0.36, -depth), 0.0, None, ink, extrude=0.0)
        t.data.bevel_depth = 0.0
        t.rotation_euler = (0, 0, 0)
        t.parent = root
        bpy.context.view_layer.update()
        w = t.dimensions.x + h * 1.1
        col = CHIP.get(text, PAPER)
        mat = seq.flat_mat("strip_%02x%02x%02x" % tuple(int(255 * v) for v in col), col, 1.12)
        box = e2f.box(f"{name}_{show_at}_bg{i}", (w, h * 1.45, h * 0.02), (0, yy * fh, -depth - h * 0.05), None, mat, bevel=0)
        box.parent = root
        for o in (t, box):
            seq.camera_only(o)
        yy -= s * 1.62
    end = shot_b if hide_at is None else hide_at
    e2f.visible(root, show_at if show_at > 0 else None, end)
    pop = [(show_at, (0.86, 0.86, 1.0)), (show_at + 6, (1.0, 1.0, 1.0))]
    # the strips sit off the camera's axis: scaling the holder about the lens would move them, so each part scales itself
    for o in root.children:
        base = tuple(o.scale)
        seq.keys(o, "scale", [(f, (base[0] * k[0], base[1] * k[1], base[2])) for f, k in pop])
    return root


def split_patched_towns():
    """Move the towns inside the map's three hatched areas into a light group of their own, "patched", so that they can
    stay dark when the rest of their region comes back."""
    import maps_data as md

    def inside(lon, lat, poly):
        n, hit = len(poly), False
        for i in range(n):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
            if (y0 > lat) != (y1 > lat) and lon < x0 + (x1 - x0) * (lat - y0) / (y1 - y0):
                hit = not hit
        return hit

    towns = md.TOWNS["USA"]
    moved = []
    for g in ("northeast", "upper_midwest"):
        keep = []
        for t in towns[g]:
            (moved if any(inside(t[1], t[0], p) for p in md.PATCH) else keep).append(t)
        towns[g] = keep
    towns["patched"] = moved


NE_DARK = [(-80.5, 42.3), (-79.0, 43.3), (-76.5, 43.8), (-74.7, 45.0), (-71.5, 45.2), (-69.2, 47.4), (-67.6, 47.1), (-66.6, 44.8),
           (-69.8, 41.4), (-73.6, 40.3), (-74.8, 38.8), (-77.2, 38.7), (-80.6, 39.7)]
UM_DARK = [(-97.0, 49.0), (-89.5, 48.3), (-84.3, 46.6), (-84.6, 44.3), (-87.4, 42.4), (-91.0, 42.4), (-96.6, 43.2), (-97.4, 46.0)]


def blackout_shade(mp):
    """Darken the land itself where the power is out, so a dark region reads at a glance and not only by its missing
    town lights. Returns a setter (region 0..1, patched 0..1, frame): the two regions, and the three hatched patches."""
    import maps_data as md
    land = bpy.data.objects["usa_land"]
    for name, polys in (("dk_reg", [NE_DARK, UM_DARK]), ("dk_pat", md.PATCH)):
        m = mp._region(polys, R=0.012, wobble=0.003)
        land.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", m.ravel().astype("float32"))
    mat = land.data.materials[0]
    nd = e2f.Nodes(mat.node_tree)
    bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    src = bsdf.inputs["Base Color"].links[0].from_socket
    facs, socks = [], []
    for name in ("dk_reg", "dk_pat"):
        v = nd.new("ShaderNodeValue")
        v.name = v.label = name + "_on"
        v.outputs[0].default_value = 0.0
        socks.append(v.outputs[0])
        a = nd.new("ShaderNodeAttribute", attribute_name=name)
        facs.append(nd.math("MULTIPLY", a.outputs["Fac"], v.outputs[0]))
    fac = nd.math("MULTIPLY", nd.math("MAXIMUM", facs[0], facs[1]), 0.80)
    nd.set(bsdf, "Base Color", nd.mix(fac, src, e2f.rgba(0.004, 0.005, 0.012)))

    def setter(region, patched, frame):
        for s, v in zip(socks, (region, patched)):
            s.default_value = v
            s.keyframe_insert("default_value", frame=frame)
    return setter


def scene_tab_usa(scene):
    import gridmodel as gm
    import maps
    import table_models as tm
    s98, s99, s102, s103, s105, s106, s107 = (S(n) for n in (98, 99, 102, 103, 105, 106, 107))
    beat99, beat102, beat103 = s99.beats[0], s102.beats[0], s103.beats[0]
    split_patched_towns()
    d = maps.usa(dim=0.60, tokens=True)
    mp, col = d["map"], d["t"]["col"]

    shade = blackout_shade(mp)

    # ---- pins and bars for Maine and Idaho (shot 103); pins larger than the set's, for a phone
    pins = []
    for name, side in (("MAINE", -1), ("IDAHO", -1)):
        la, lo = maps.PIN_AT[name]
        mp.pin(la, lo, name, h=(0.122 if name == "IDAHO" else 0.110), size=0.070, name=name, side=side)
        pins.append(name)
    mp.bar(*maps.PIN_AT["MAINE"], 0.135, "MAINE", color="pin_red", r=0.009, dx=0.022)
    mp.bar(*maps.PIN_AT["IDAHO"], 0.007, "IDAHO", color="pin_red", r=0.009, dx=0.022)

    for p_ in pins:                                              # they stand on the map in shot 103 only
        e2f.visible(mp.pins[p_], s103.a, s103.b)
        e2f.visible(mp.pins["bar_" + p_], s103.a, s103.b)

    # ---- the two rock slices, on the sea in front of their pins: hard old rock (Maine), layered soft ground (Idaho)
    G = {"parts": {"rocks": []}}
    gm._rocks(col, tm.mats(), G)
    hard, soft = G["parts"]["rocks"]
    for o in list(bpy.data.objects):
        if o.name.startswith(("rock0_tag", "rock1_tag", "rock0_string", "rock1_string")):
            bpy.data.objects.remove(o)
    xm = mp.place(*maps.PIN_AT["MAINE"])[0]
    xi = mp.place(*maps.PIN_AT["IDAHO"])[0]
    rocks = []
    for root, x, yaw in ((hard, xm - 0.045, -10.0), (soft, xi - 0.015, 10.0)):
        root.location = (x, -0.265, 0.014)
        root.rotation_euler = (0, 0, rad(yaw))
        rocks.append(root)
    f_rock = beat103.f - 14
    for i, r in enumerate(rocks):
        f = f_rock + 5 * i
        e2f.visible(r, f, s105.a)
        seq.keys(r, "scale", [(f, (0.05,) * 3), (f + 14, (1.07,) * 3), (f + 19, (1.0,) * 3)])

    for i in range(len(mp.tokens)):
        mp.tokens[i]["root"]["size"] = 1.75

    # ---- the map's state at the start of every shot
    def state(f, hazard=0.0, patch=0.0, pins_up=0.0, tokens=0.0):
        mp.set_value("hazard", hazard, f)
        mp.set_value("patch", patch, f)
        for p in pins:
            mp.pin_up(p, pins_up, f)
            mp.bar_up(p, pins_up, f)
        for i in range(len(mp.tokens)):
            mp.token_up(i, tokens, f)
            mp.damage(i, 0.0, f)

    for s, kw in ((s98, {}), (s99, {}), (s102, {}), (s103, dict(hazard=1.0)), (s105, {}), (s106, {}), (s107, {})):
        state(s.a, **kw)
        state(s.last, **{**kw, **({"hazard": 1.0} if s is s102 else {}), **({"pins_up": 1.0} if s is s103 else {})})

    def lights(f, value, groups=None):
        mp.lights(value, groups, f)

    for s in (s98, s99, s102, s103, s105):
        lights(s.a, 1.0)
    for s in (s99, s102, s103):
        lights(s.last, 1.0)

    # ---- 98: every light blinks out, region after region, and comes back
    groups = list(mp.groups)
    order = ["northeast", "patched", "midwest", "upper_midwest", "southeast", "canada", "south", "plains", "mexico", "southwest", "northwest"]
    order = [g for g in order if g in groups] + [g for g in groups if g not in order]
    f_out, f_back = W("blackout", s98.a) - 6, W("back", s98.a)
    for i, g in enumerate(order):
        lights(f_out + 2 * i, 1.0, g)
        lights(f_out + 2 * i + 4, 0.0, g)
        lights(f_back + 6 * i, 0.0, g)
        lights(f_back + 6 * i + 10, 1.0, g)
    lights(s98.last, 1.0)

    # ---- 102: the hazard paint comes on
    f_hz = W("depends", s102.a)
    for f, v in ((f_hz - 4, 0.0), (f_hz + 26, 1.0)):
        mp.set_value("hazard", v, f)

    # ---- 103: pins, then the bars
    for i, p in enumerate(pins):
        f = W("Maine" if p == "MAINE" else "Idaho", s103.a)
        f_pin = s103.a + 14 + 8 * i
        for fr, v in ((f_pin, 0.0), (f_pin + 8, 1.12), (f_pin + 12, 1.0)):
            mp.pin_up(p, v, fr)
        for fr, v in ((f - 30, 0.0), (f + 2, 1.0)):
            mp.bar_up(p, v, fr)
        mp.bar_up(p, 0.0, s103.a + 1)

    # ---- 105: the Northeast and the Upper Midwest go dark
    dark = ["northeast", "patched", "upper_midwest"]
    f_col = W("collapses", s105.a)
    for i, g in enumerate(dark):
        lights(f_col + 14 * i, 1.0, g)
        lights(f_col + 14 * i + 6, 0.0, g)
    lights(s105.last, 0.06, dark)

    # ---- 106: most of it comes back; the patched areas stay dark
    f_re = W("back", s106.a) - 6
    lights(s106.a, 0.06, dark)
    lights(f_re, 0.06, "northeast")
    lights(f_re + 9, 1.0, "northeast")
    lights(f_re + 8, 0.06, "upper_midwest")
    lights(f_re + 17, 1.0, "upper_midwest")
    lights(s106.last, 0.06, "patched")
    lights(s106.last, 1.0, ["northeast", "upper_midwest"])

    for s in (s98, s99, s102, s103):
        shade(0.0, 0.0, s.a)
        shade(0.0, 0.0, s.last)
    shade(0.0, 0.0, s105.a)
    shade(0.0, 0.0, f_col)
    shade(1.0, 0.0, f_col + 34)
    shade(1.0, 0.0, s105.last)
    shade(1.0, 0.0, s106.a)
    shade(1.0, 0.0, f_re)
    shade(0.0, 1.0, f_re + 18)
    shade(0.0, 1.0, s106.last)
    shade(0.0, 1.0, s107.a)
    shade(0.0, 0.65, s107.last)

    # ---- 107: the damaged transformers, and the three hatched patches
    lights(s107.a, 1.0, [g for g in groups if g != "patched"])
    lights(s107.a, 0.06, "patched")
    lights(s107.last, 0.20, "patched")
    f_tok, f_dmg, f_patch = s107.a + 2, W("damaged", s107.a), W("regions", s107.a)
    for i in range(len(mp.tokens)):
        a = f_tok + (i % 10) * 3 + (i // 10) * 2
        for fr, v in ((a, 0.0), (a + 7, 1.15), (a + 10, 1.0)):
            mp.token_up(i, v, fr)
        mp.token_up(i, 1.0, s107.last)
        if i < 21 and i % 5:
            b = f_dmg - 14 + (i * 7) % 34
            mp.damage(i, 0.0, b)
            mp.damage(i, 1.0, b + 8)
            mp.damage(i, 1.0, s107.last)
    for fr, v in ((f_patch - 10, 0.0), (f_patch + 8, 1.0), (s107.last, 1.0)):
        mp.set_value("patch", v, fr)

    # ---------------------------------------------------------------- cameras and words
    C = (0.0, -0.105, 0.0)

    def cam(shot, pts, fstop=11.0, name=None):
        c = seq.Cam(scene, name or f"cam_{shot.n}", lens=pts[0][1]["lens"], fstop=fstop, clip=(0.02, 60.0)).cut(shot.a)
        if len(pts) == 2:
            c.drift(pts[0][0], pts[1][0], pts[0][1], pts[1][1])
        else:
            c.path(pts)
        return c

    # 98: the whole map from the front, a slow push
    c = cam(s98, [(s98.a, pose(C, 90, 0.90, 0.90, lens=40, fstop=11)), (s98.last, pose(C, 95, 0.80, 0.78, lens=40, fstop=11))])
    a, b = words(s98.text, "A WIDE BLACKOUT", "BACK IN HOURS OR DAYS")
    strips(c, s98.a, s98.b, W("wide", s98.a), [a], 0.415, 0.097, name="s98a")
    strips(c, s98.a, s98.b, f_back, [b], 0.255, 0.096, name="s98b")

    # 99: low, from the west side, traveling east
    c = cam(s99, [(s99.a, pose((-0.06, -0.075, 0.02), 112, 0.98, 0.50, lens=40, fstop=11)),
                  (s99.last, pose((0.07, -0.080, 0.02), 76, 0.90, 0.47, lens=40, fstop=11))])
    real, month, st = words(s99.text, "REAL", "MAY 2024", "STRONGEST STORM IN 20 YEARS")
    strips(c, s99.a, s99.b, s99.a + 8, [real], 0.420, 0.096, name="s99a")
    strips(c, s99.a, s99.b, W("May", s99.a), [month], 0.270, 0.096, name="s99b")
    strips(c, s99.a, s99.b, W("strongest", s99.a), [st], 0.120, 0.096, name="s99c")
    g_a, g_b = words(beat99.text, "GRID STABLE", "NO BLACKOUT")
    strips(c, s99.a, s99.b, beat99.f - 34, [g_a, g_b], -0.070, 0.096, name="s99d")

    # 102: almost from above
    c = cam(s102, [(s102.a, pose((0.0, -0.075, 0.0), 90, 0.42, 1.24, lens=40, fstop=11)),
                   (s102.last, pose((0.015, -0.070, 0.0), 86, 0.34, 1.08, lens=40, fstop=11))])
    strips(c, s102.a, s102.b, W("depends", s102.a) - 8, [s102.text], 0.390, 0.096, name="s102a")
    strips(c, s102.a, s102.b, beat102.f, [beat102.text], -0.115, 0.095, name="s102b")

    # 103: the two pins; then down and back to take in the ground under them
    c = cam(s103, [(s103.a, pose((0.0, -0.085, 0.128), 90, 1.04, 0.64, lens=40, fstop=11)),
                   (beat103.f - 40, pose((0.0, -0.090, 0.128), 92, 0.99, 0.60, lens=40, fstop=11)),
                   (beat103.f + 8, pose((0.0, -0.140, 0.108), 90, 1.04, 0.62, lens=40, fstop=11)),
                   (s103.last, pose((0.0, -0.145, 0.106), 88, 1.01, 0.60, lens=40, fstop=11))])
    a, b = words(s103.text, "MAINE vs IDAHO:", f"OVER 1,000{TIMES} DIFFERENCE")
    strips(c, s103.a, s103.b, W("same", s103.a), [a, b], 0.415, 0.096, hide_at=beat103.f - 6, name="s103a")
    strips(c, s103.a, s103.b, beat103.f, [beat103.text], 0.395, 0.096, name="s103b")

    # 105: in on the Northeast and the Upper Midwest, from the east side
    hot = (0.180, 0.045, 0.0)
    c = cam(s105, [(s105.a, pose((0.07, 0.020, 0.0), 82, 0.82, 0.86, lens=40, fstop=11)),
                   (s105.last, pose((0.160, 0.050, 0.0), 76, 0.66, 0.74, lens=40, fstop=11))])
    sc, clock, vc = words(s105.text, "SCENARIO", "4:31 a.m.", "VOLTAGE COLLAPSE")
    strips(c, s105.a, s105.b, s105.a + 6, [sc], 0.420, 0.096, name="s105a")
    strips(c, s105.a, s105.b, W("Tonight", s105.a) + 12, [clock], 0.270, 0.096, name="s105b")
    strips(c, s105.a, s105.b, f_col, [vc], 0.120, 0.096, name="s105c")

    # 106: the same ground from the west of it
    c = cam(s106, [(s106.a, pose(hot, 104, 0.64, 0.72, lens=40, fstop=11)), (s106.last, pose(hot, 98, 0.58, 0.66, lens=40, fstop=11))])
    strips(c, s106.a, s106.b, s106.a + 4, [s106.text], 0.395, 0.096, name="s106")

    # 107: low over the damaged transformers
    c = cam(s107, [(s107.a, pose((0.20, 0.050, 0.0), 108, 0.56, 0.52, lens=40, fstop=11)),
                   (s107.last, pose((0.21, 0.055, 0.0), 92, 0.46, 0.42, lens=40, fstop=11))])
    a, b = words(s107.text, "DOZENS OF TRANSFORMERS", "MONTHS ON A PATCHED GRID")
    strips(c, s107.a, s107.b, W("dozen", s107.a), [a], 0.405, 0.096, name="s107a")
    strips(c, s107.a, s107.b, W("months", s107.a), [b], 0.255, 0.096, name="s107b")


# ============================================================================= town_dark: shot 108


def scene_town_dark(scene):
    import town
    s = S(108)
    town.build_town("DARK")
    p0 = town.view_pose("DARK", "street")
    p1 = seq.nudge(p0, push=0.14, rise=0.55)
    cam = seq.shot_cam(scene, s, p0, p1, clip=town.CLIP)
    a, b = words(s.text, "NOT THE END OF THE WORLD", "A VERY BAD YEAR")
    seq.labels(cam, s.a + s.frames // 2, [a, b], [W("Not", s.a) + 2, W("very", s.a) - 6], y=0.375, size=0.089, small=1.0,
               near=0.0, depth=8.0, name="end", follow=True, edge=0.05)


# ============================================================================= the scenes

SCENES = [
    seq.Scene("desk_ruler", (92, 93, 94, 95, 96, 97, 104), scene_desk_ruler, "DESK"),
    seq.Scene("tab_usa", (98, 99, 102, 103, 105, 106, 107), scene_tab_usa, "TABLE"),
    seq.Scene("desk_bars", (100, 101), scene_desk_bars, "DESK"),
    seq.Scene("town_dark", (108,), scene_town_dark, "TOWN"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
