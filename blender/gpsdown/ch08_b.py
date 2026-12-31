"""GPS Down (video 17, photoreal remake), chapter 8 "Days 5 to 7: the fix, and the tail", part b: shots 140-147.

Frames here are chapter-local (0 = the chapter's first video frame; see seq.py). Seven scenes, one .blend each:
  b_counter  BENCH, the GPS WEEK drum counter rolls from 1023 to 0000, the gold REAL card beside it    shot 140 (showpiece)
  b_circled  DESK, the April 2019 page, the 6th gets its ring; the card beside it                       shot 141
  b_city     OUTDOORS, the skyline at night; the web of rooftop links goes dark from west to east       shot 142 (showpiece)
  b_ten      OUTDOORS, ten office buildings lose their links to the mast one by one                     shot 143 (showpiece)
  b_eleven   DESK, the same page: eleven days are marked                                                shot 144
  b_review   DESK, the city's review, the sentence is highlighted as it is told                         shot 145
  b_cabinet  OUTDOORS, dusk: the dark cabinet under the moving satellites, then the van, the laptop,
             and the green light                                                                        shots 146, 147 (showpiece)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch08.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch08 --stills --scene b_counter --jobs 1

On-screen words are the timeline's `text` fields. On the bench and the desk they are printed on cards and on the page
(shot 140's last line stands in the air over the counter); outdoors they are hud.words.
Built here, because the sets do not have them: the upright card with its brass foot, the two- and three-line cards, the
review page, the dusk sky and light of the cabinet scene, its moving satellites and the van's lit headlights.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(8)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def desk_set():
    """The bright office desk with its middle free: (desk dict, height of the top)."""
    import desk
    import gpspapers as gp
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False, shelf=False, **{"mug_at": gp.MUG, **gp.LIGHT})
    return D, D["top"]


def desk_pose(target, width, elev=62.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters of the desk at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def gold_card(lines, w, h, name, real=True):
    """A card in the style of gpspapers.real_card: ivory, gold foil edge and inner rule. lines: [(body, size, y), ...];
    with real=True the first line stands on the gold band. Returns the P with "lines" (text objects)."""
    import gpspapers as gp
    p = gp.sheet(name, w, h, "ivory", gp.T_CARD)
    r, z, g = p.root, gp.T_CARD, gp.gold()
    gp.slab(name + "_edge", w + 0.014, h + 0.014, gp.T_CARD * 0.8, g, r, 0, 0, -gp.T_CARD * 0.9)
    gp.box_frame(r, 0, 0, w - 0.016, h - 0.016, z, 0.0016, g)
    p["lines"] = []
    for i, (body, size, y) in enumerate(lines):
        if i == 0 and real:
            gp.Ink().rect(-w * 0.31, y - size * 0.32, w * 0.31, y + size * 0.84).build(name + "_band", g, r, z + gp.Z_PRINT)
        p["lines"].append(gp.T(r, body, size, 0.0, y, z + (0.0002 if i == 0 else 0.0), spacing=1.14 if (i == 0 and real) else 1.0, max_w=w - 0.034))
    p["size"] = (w + 0.014, h + 0.014)
    return p


def wipe_on(obj, a, b, suffix, soft=0.003):
    """Print a line of ink from left to right in frames a..b."""
    bpy.context.view_layer.update()
    xs = [v[0] for v in obj.bound_box]
    mat = seq.add_reveal(seq.own_material(obj, suffix), "OBJECT", soft=soft)
    x0, x1 = min(xs) - soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)


# ============================================================================= b_counter: shot 140


def scene_counter(scene):
    import clocks
    import clocks_parts as cp
    import hud
    s = S(140)
    tag, date, line = s.text.split(" · ")
    C = clocks.build_clocks("WEEK")
    top = C["top"]
    # the REAL card stands left of the counter, a little in front of it, leaning back in a brass foot
    card = gold_card([(tag, 0.036, 0.022), (date, 0.034, -0.042)], 0.180, 0.140, "real140")
    foot = e2f.empty("real_foot", (-0.232, -0.155, top), C["col"])
    foot.rotation_euler = (0, 0, rad(9))
    lean = 14.0
    card.root.parent = foot
    card.root.rotation_euler = (rad(90 - lean), 0, 0)
    card.root.location = (0, 0.0, 0.010 + 0.077 * math.cos(rad(lean)))
    card.root.location.y = 0.077 * math.sin(rad(lean))
    brass = C["M"]["brass"]
    for y in (-0.0075, 0.0095):
        o = e2f.box(f"foot_bar_{y}", (0.150, 0.013, 0.020), (0, y, 0.010), C["col"], brass, bevel=0.0015)
        o.parent = foot
    o = e2f.box("foot_base", (0.150, 0.030, 0.006), (0, 0.001, 0.003), C["col"], brass, bevel=0.0015)
    o.parent = foot
    f0, f1 = W("rolled", s.a) - 2, W("zero", s.a)
    cp.roll_over(C["week"], f0, f1)
    cam = seq.Cam(scene, "cam_140", lens=50, fstop=9.0, clip=(0.02, 60.0)).cut(s.a)
    cam.path([
        (s.a, pose((-0.150, -0.135, top + 0.098), 107, 0.60, 0.080, lens=50, fstop=7.0)),
        (f0 - 6, pose((-0.082, -0.125, top + 0.112), 93, 0.745, 0.070, lens=50, fstop=10.0)),
        (s.last, pose((-0.082, -0.125, top + 0.112), 84, 0.705, 0.058, lens=50, fstop=10.0)),
    ])
    hud.words(cam, s.last, [line], f0, hide=s.b, cut=True, y=0.41, edge=0.05)
    hud.check(scene)


# ============================================================================= b_circled, b_eleven: shots 141, 144


def scene_circled(scene):
    import gpscharts as gc
    D, z = desk_set()
    s = S(141)
    head, rest = s.text.split(" · ")
    first, last = rest.split(" ", 1)
    cal = gc.month_card("APRIL", 2019, circled=(6,), name="cal141").at(0.140, gc.AT, z + 0.0052, turn=-2.0)
    gc.key_ring(cal, s.a + 6, W("schedule", s.a) + 14)
    card = gold_card([(head, 0.034, 0.036), (first, 0.034, -0.014), (last, 0.034, -0.062)], 0.258, 0.175, "card141", real=False).at(-0.142, gc.AT + 0.004, z + 0.0012, turn=2.0)
    wipe_on(card["lines"][1], W("announced", s.a), W("announced", s.a) + 12, "l1")
    wipe_on(card["lines"][2], W("years", s.a), W("years", s.a) + 14, "l2")
    seq.shot_cam(scene, s, desk_pose((-0.004, -0.137, z), 0.60, 62, 94), desk_pose((-0.006, -0.134, z), 0.575, 64, 88), clip=(0.03, 60.0))


def scene_eleven(scene):
    import gpscharts as gc
    D, z = desk_set()
    s = S(144)
    tag, year, line = s.text.split(" · ")
    cal = gc.month_card("APRIL", 2019, circled=(6,), marked=tuple(range(7, 18)), name="cal144").at(0.140, gc.AT, z + 0.0052, turn=1.5)
    gc.show_card(cal)
    for m in cal["marks"].values():
        m.hide_render = m.hide_viewport = True
    gc.key_marks(cal, s.a + 6, step=3)
    gold_card([(tag, 0.034, 0.040), (year, 0.034, -0.014), (line, 0.034, -0.064)], 0.262, 0.182, "card144").at(-0.142, gc.AT + 0.004, z + 0.0012, turn=-2.0)
    seq.shot_cam(scene, s, desk_pose((-0.004, -0.137, z), 0.60, 64, 87), desk_pose((-0.007, -0.134, z), 0.590, 62, 92), clip=(0.03, 60.0))


# ============================================================================= b_review: shot 145


def review_page(quote, source, w=0.36, h=0.25):
    """The city's review as a landscape page: the source as its heading, gray filler lines, the sentence large."""
    import forecast as fc
    import gpspapers as gp
    p = gp.sheet("review", w, h, "paper")
    r, z = p.root, gp.T_SHEET
    x0, x1 = -w / 2 + 0.022, w / 2 - 0.022
    gp.T(r, source, 0.0240, x0, h / 2 - 0.034, z, align="LEFT")
    gp.rule(r, x0, x1, h / 2 - 0.043, z, 0.0014)
    size = 0.0215
    lines = gp.wrap(quote, size, x1 - x0 - 0.004)
    pitch, y = size * 1.50, h / 2 - 0.063
    gp.bars_text(r, x0, x1, h / 2 - 0.050, y - 0.004, z, seed=41)
    y -= 0.010
    p["lines"], p["bands"] = [], []
    for ln in lines:
        t = gp.T(r, ln, size, x0 + 0.002, y - size * 0.86, z, align="LEFT")
        p["lines"].append(t)
        p["bands"].append(fc.highlight(p, t, z))
        y -= pitch
    gp.bars_text(r, x0, x1, y - 0.006, -h / 2 + 0.020, z, seed=42)
    return p


def scene_review(scene):
    import gpspapers as gp
    D, z = desk_set()
    s = S(145)
    quote, source = s.text.split(" · ")
    p = review_page(quote, source).at(0.0, -0.110, z + 0.0004, turn=-1.5)
    print("REVIEW LINES", [t.data.body for t in p["lines"]])
    gp.key_highlight(p, W("firmware", s.a) - 6, W("prevented", s.a) + 14)
    pn = gp._pen(D, 0.215, -0.150, 72)
    assert pn
    seq.shot_cam(scene, s, desk_pose((0.002, -0.095, z), 0.380, 67, 94), desk_pose((0.0, -0.088, z), 0.352, 71, 89), clip=(0.03, 60.0))


# ============================================================================= b_city, b_ten: shots 142, 143


def scene_city(scene):
    import city
    import hud
    s = S(142)
    C = city.build_city("SKYLINE")
    city.run_clock(C, s.a, s.b)
    city.web_off(C, W("network", s.a), W("down", s.a) + 6, "wave", dur=7)
    cam = seq.Cam(scene, "cam_142", lens=32, clip=city.CLIP).cut(s.a)
    cam.drift(s.a, s.last, pose((-30, 160, 204), 84, 930, -34, lens=32), pose((20, 200, 224), 97, 760, 32, lens=32))
    tag, year, line = s.text.split(" · ")
    k = line.index(" NETWORK")                             # broken in two, so that the capitals keep their full size
    f = W("New", s.a)
    hud.words(cam, s.last, [tag, year, line[:k], line[k + 1:]], [s.a + 2, s.a + 6, f, f], hide=s.b, cut=True, edge=0.05)
    hud.check(scene)


def scene_ten(scene):
    import city
    import hud
    s = S(143)
    C = city.build_city("TEN")
    city.run_clock(C, s.a, s.b)
    f0, f1 = W("ten", s.a), W("on", s.a)
    for i in range(10):
        city.link_off(C, i, round(f0 + (f1 - f0) * i / 9), dur=6)
    cam = seq.Cam(scene, "cam_143", lens=30, clip=city.CLIP).cut(s.a)
    cam.drift(s.a, s.last, pose((2, 60, 33), 101, 256, 18, lens=30), pose((0, 60, 33), 88, 232, 34, lens=30))
    hud.words(cam, s.last, s.text, W("ten", s.a) - 6, hide=s.b, cut=True, edge=0.05)
    hud.check(scene)


# ============================================================================= b_cabinet: shots 146, 147

GLOW_TO = (0.42, 0.91)          # the compass direction of the afterglow (x, y): behind the hills the cameras look at


def dusk(scene):
    """A dusk sky in place of the set's low sun: an orange band over the hills, deep blue overhead, a few stars."""
    w = e2f.world(scene, (0.02, 0.03, 0.06), 1.0)
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["Generated"], sep.inputs[0])
    up = nd.math("MAXIMUM", sep.outputs["Z"], 0.0)
    away = nd.ramp(up, [(0.0, e2f.rgba(0.155, 0.120, 0.150)), (0.10, e2f.rgba(0.085, 0.095, 0.165)), (0.32, e2f.rgba(0.030, 0.050, 0.125)), (0.75, e2f.rgba(0.010, 0.019, 0.062))])
    near = nd.ramp(up, [(0.0, e2f.rgba(1.00, 0.40, 0.13)), (0.045, e2f.rgba(0.82, 0.36, 0.17)), (0.12, e2f.rgba(0.36, 0.235, 0.24)), (0.19, e2f.rgba(0.200, 0.170, 0.230)), (0.27, e2f.rgba(0.110, 0.122, 0.210)), (0.38, e2f.rgba(0.050, 0.075, 0.165)), (0.75, e2f.rgba(0.010, 0.019, 0.062))])
    facing = nd.math("ADD", nd.math("MULTIPLY", sep.outputs["X"], GLOW_TO[0]), nd.math("MULTIPLY", sep.outputs["Y"], GLOW_TO[1]))
    k = nd.ramp(facing, [(0.0, e2f.gray(0)), (1.0, e2f.gray(1))])
    c = nd.mix(k, away, near)
    # thin bars of cloud low in the afterglow
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.2, 2.2, 22.0)
    nd.l.new(tc.outputs["Generated"], mp.inputs["Vector"])
    bars = nd.ramp(nd.noise(1.6, 6.0, 0.55, mp.outputs[0]), [(0.52, e2f.gray(0)), (0.68, e2f.gray(1))])
    low = nd.ramp(up, [(0.02, e2f.gray(0)), (0.07, e2f.gray(1)), (0.17, e2f.gray(1)), (0.30, e2f.gray(0))])
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", bars, low), 0.55), c, e2f.rgba(0.10, 0.075, 0.105))
    stars = nd.ramp(nd.noise(520.0, 2.0, 0.5, tc.outputs["Generated"]), [(0.755, e2f.gray(0)), (0.79, e2f.gray(1))])
    high = nd.ramp(up, [(0.18, e2f.gray(0)), (0.45, e2f.gray(1))])
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", stars, high), 0.35), c, e2f.rgba(0.7, 0.8, 1.0))
    nd.set(bg, "Color", c)
    scene.view_settings.exposure = 0.0
    # the painted distance haze was made for daylight: turn it down to the dusk's own color
    import yard_parts as Y
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == "EMISSION" and not n.inputs["Strength"].is_linked and abs(n.inputs["Strength"].default_value - Y.AIR_K) < 1e-4 \
                    and abs(n.inputs["Color"].default_value[2] - Y.AIR[2]) < 1e-3:
                n.inputs["Color"].default_value = (0.30, 0.20, 0.22, 1.0)
                n.inputs["Strength"].default_value = 0.32
    return w


def satellites(cam, col, a, b, rows):
    """Points of light crossing the sky. rows: [(x0, y0, dx, dy, first frame), ...]: where a point is in the picture at
    frame a, how far it moves by frame b (frame heights) and when it lights up."""
    far = 3000.0
    glow = seq.flat_mat("sat_point", (0.86, 0.93, 1.0), 9.0)
    halo = seq.flat_mat("sat_halo", (0.45, 0.65, 1.0), 1.0, alpha=0.22)
    out = []
    for i, (x, y, dx, dy, f) in enumerate(rows):
        p0, fh, m = cam.point(a, x, y, far)
        p1 = m @ Vector(((x + dx) * fh, (y + dy) * fh, -far))
        root = e2f.empty(f"sat_{i}", tuple(p0), col)
        for r, mat in ((0.0032, glow), (0.0085, halo)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r * fh)
            o = bpy.context.object
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            o.name = f"sat_{i}_{mat.name}"
            o.data.materials.append(mat)
            o.parent = root
            seq.camera_only(o)
        seq.keys(root, "location", [(a, tuple(p0)), (b, tuple(p1))], linear=True)
        if f > a:
            seq.appear(root, f, 8)
            for o in root.children:
                e2f.visible(o, f, None)
        out.append(root)
    return out


def headlights(T, col, van, a):
    """The van's headlights: lit lenses (its own, seen from the front) and two soft beams along the lay-by."""
    root = van["root"]
    lens = seq.flat_mat("headlight_on", (1.0, 0.93, 0.80), 7.0)
    for sd in (-1, 1):
        g = T.P.Geo()
        T.Y.rev(g, (2.862, sd * 0.62, 0.852), (1, sd * 0.25, 0.05), [(0, 0.066), (0.012, 0.064), (0.024, 0.040), (0.027, 0.0)], 28, 0, caps=False)
        o = g.finish(f"headlight_{sd}", col, [lens], smooth=True, parent=root, angle=40)
        o.visible_shadow = False
        li = bpy.data.lights.new(f"beam_{sd}", "SPOT")
        li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = 420.0, (1.0, 0.90, 0.74), rad(70), 0.9, 0.05
        lo = e2f.link(bpy.data.objects.new(f"beam_{sd}", li), col)
        lo.parent = root
        lo.location = (2.97, sd * 0.62, 0.86)
        lo.rotation_euler = Vector((1.0, 0.0, -0.05)).to_track_quat("-Z", "Y").to_euler()


def scene_cabinet(scene):
    import hud
    import towers as TW
    s, v = S(146), S(147)
    T = TW.build_towers("CABINET", scene)
    dusk(scene)
    col = T["col"]
    headlights(TW.T, col, T["van"], v.a)
    # a soft cool light from the open sky behind the camera, so that the cabinet's front reads
    e2f.area_light("dusk_fill", (-3.5, -39.0, 4.5), (0.6, -32.0, 1.0), (5.0, 3.0), 150, (0.66, 0.78, 1.0), col).visible_camera = False
    e2f.area_light("dusk_rim", (3.0, -25.0, 3.2), (0.0, -32.0, 1.2), (3.0, 1.0), 70, (1.0, 0.62, 0.36), col).visible_camera = False

    # ---- shot 146: the cabinet dark and alone, low; the points of the satellites cross the sky above it
    TW.show_van(T, False, s.a)
    TW.show_laptop(T, False, s.a)
    TW.set_value(T, "status", 0.0, s.a)
    TW.set_value(T, "gps", 0.0, s.a)
    cam = seq.Cam(scene, "cam_146", lens=26, clip=TW.CLIP).cut(s.a)
    cam.drift(s.a, s.last, pose((1.05, -32.0, 1.95), 104, 4.9, -1.15, lens=26), pose((0.95, -32.0, 2.12), 97, 4.5, -1.32, lens=26))
    sats = satellites(cam, col, s.a, s.last, [
        (-0.10, 0.10, 0.10, 0.035, s.a), (0.16, 0.185, 0.10, 0.030, s.a), (0.44, 0.255, 0.10, 0.018, s.a + 8),
        (0.74, 0.10, -0.08, 0.050, s.a), (0.52, 0.02, -0.08, 0.050, s.a + 14), (0.28, 0.02, 0.07, 0.045, s.a + 22),
        (-0.46, 0.06, 0.09, 0.040, s.a + 4), (-0.74, 0.16, 0.09, 0.030, s.a + 18),
    ])
    hud.words(cam, s.a, s.text, [s.a + 4, W("signal", s.a) - 4], hide=s.b, cut=True, edge=0.05)

    # ---- shot 147: the van has come; the laptop's bar fills, then the lamp turns green
    for o in sats:
        seq.cut_off(o, v.a)
    TW.show_van(T, True, v.a)
    TW.show_laptop(T, True, v.a)
    done = W("laptop", v.a)
    TW.set_value(T, "progress", 0.0, v.a)
    TW.set_value(T, "progress", 1.0, done - 4)
    TW.set_value(T, "status", 0.0, done - 1)
    TW.set_value(T, "status", 1.0, done + 2)
    TW.set_value(T, "gps", 0.0, done - 1)
    TW.set_value(T, "gps", 1.0, done + 2)
    TW.set_bars(T, 0, v.a)
    for i in range(1, 6):
        TW.set_bars(T, i, done + 3 * i)
    lamp = bpy.data.lights.new("status_glow", "POINT")
    lamp.color, lamp.shadow_soft_size = (0.10, 1.0, 0.30), 0.06
    lo = e2f.link(bpy.data.objects.new("status_glow", lamp), col)
    lo.location = (0.33, -32.56, 1.13)
    for f, e in ((s.a, 0.0), (done - 1, 0.0), (done + 2, 5.0)):
        e2f.key(lamp, "energy", f, e)
    c2 = seq.Cam(scene, "cam_147", lens=30, clip=TW.CLIP).cut(v.a)
    c2.path([
        (v.a, pose((1.95, -31.9, 1.55), 131, 8.2, 0.25, lens=30)),
        (done, pose((0.52, -32.1, 1.52), 117, 4.0, 0.22, lens=32)),
        (v.last, pose((0.44, -32.1, 1.51), 114, 3.7, 0.22, lens=32)),
    ])
    k = v.text.index(" WHEN")                              # broken in two, so that the capitals keep their full size
    hud.words(c2, v.a, [v.text[:k], v.text[k + 1:]], [W("last", v.a), W("somebody", v.a)], hide=v.b, cut=True, edge=0.05, follow=True)
    hud.check(scene)


SCENES = [
    seq.Scene("b_counter", (140,), scene_counter, "BENCH"),
    seq.Scene("b_circled", (141,), scene_circled, "DESK"),
    seq.Scene("b_city", (142,), scene_city, "OUTDOORS"),
    seq.Scene("b_ten", (143,), scene_ten, "OUTDOORS"),
    seq.Scene("b_eleven", (144,), scene_eleven, "DESK"),
    seq.Scene("b_review", (145,), scene_review, "DESK"),
    seq.Scene("b_cabinet", (146, 147), scene_cabinet, "OUTDOORS"),
]

if __name__ == "__main__":
    seq.parts_main(8)
