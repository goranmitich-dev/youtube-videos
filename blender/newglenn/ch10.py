"""New Glenn (video 18), chapter 10: "The diagnosis" and the end card. Previs sequences, shots 133-156.

    blender -b --factory-startup -P blender/newglenn/ch10.py -- --list
    bash blender/newglenn/previs.sh ch10 [--stills] [--scene NAME] [--shot N]

The chapter goes back to places the other chapters built; their builders are copied here (never imported: importing
a chapter file runs its build). Scenes:

    desk_diag     133, 134            the DIAGNOSIS clipboard; the pen fills in the line (pen: ch09 shot 120)
    table_coast   135, 153            the coast model: marker 1; at the end one point of light on a dark shore (ch01)
    pad_day       136                 SHOWPIECE: from under the seven bells out and up to the whole coast (ch02, ch05)
    table_two     137                 marker 2 between the coast model and the desert diorama
    table_desert  138, 139            the test stand whole under a clear light; scorched, with its price tag (ch04)
    table_burn    140                 the burnt pad on the coast model with the same kind of price tag (ch07)
    pad_after     141, 151            the burnt pad from above (ch07); SHOWPIECE: the time-lapse from one fixed camera
    desk_trays    142, 143            the CLOSED tray with the stamped letter (ch09) and the empty tray
    desk_sheets   144, 148            the two-column sheet; the green sheet laid on the pile
    desk_planner  145, 146            the year planner: June 1, August 5 and the bracket between (ch08)
    desk_dec      147                 the December page with a paper star on the 31st (ch08)
    pad_night     149, 150, 156       the closed gate again (ch06); SHOWPIECE: inside the processing hall (ch05);
                                      the end card
    pad_hangar    152                 the hall with the next rocket (ch09) and the valve on a stand
    black         154, 155            2D shots: plain black frames
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(10)
S = CH.shot
W = CH.W
rad = math.radians

DECEMBER = dict(month="DECEMBER", year=2026, pins=(), rings=(31,))      # the wall calendar at the end of the year (as ch09)
DESK_CLIP = (0.03, 60.0)
PAD_CLIP = (0.3, 40000.0)


def said(lines, text):
    """The lines a long label is broken into must be the storyboard's words."""
    assert " ".join(lines) == text, (lines, text)
    return lines


# ============================================================================= helpers copied from other chapters


def look(cam_at, target, lens=None, fstop=None):
    """A pose from where the camera stands and what it looks at (seq.pose takes orbit numbers). As in ch03, ch09."""
    dx, dy = cam_at[0] - target[0], cam_at[1] - target[1]
    return pose(target, math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam_at[2] - target[2], lens=lens, fstop=fstop)


def unwound(pts):
    """[(frame, pose), ...] with each azimuth brought within half a turn of the one before. As in ch08."""
    out, prev = [], None
    for f, p in pts:
        p = dict(p)
        if prev is not None:
            while p["az"] - prev > 180.0:
                p["az"] -= 360.0
            while p["az"] - prev < -180.0:
                p["az"] += 360.0
        prev = p["az"]
        out.append((f, p))
    return out


def draw_on(obj, a, b):
    """A pen line or a string (a curve with a bevel) draws itself from its first point to its last in frames a..b;
    it is hidden before a. As in ch03, ch09."""
    obj.hide_render = obj.hide_viewport = False
    e2f.visible(obj, a, None)
    seq.keys(obj.data, "bevel_factor_end", [(a, 0.0), (b, 1.0)])


def wipe_on(objs, a, b, suffix, soft=0.004):
    """Ink that appears from left to right in frames a..b (a line written, a heading printed): the objects get one
    shared copy of their material with a reveal wipe along their own X. They must share an origin in X. As in ch09."""
    bpy.context.view_layer.update()
    xs = [v[0] for o in objs for v in o.bound_box]
    mat = seq.add_reveal(seq.own_material(objs[0], suffix), "OBJECT", soft=soft)
    for o in objs[1:]:
        o.data.materials[0] = mat
    x0, x1 = min(xs) - 2 * soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)
    return mat


def glide(obj, a, b, offset):
    """Slide an object into its place from `offset` away, frames a..b. Location keys only (seq.slide also keys
    visibility, which fights seq.only when a scene holds several shots): show it with seq.only. As in ch08."""
    end = Vector(obj.location)
    e2f.key(obj, "location", a, tuple(end + Vector(offset)))
    e2f.key(obj, "location", b, tuple(end))


def no_mirror(objs):
    """Letters standing over a glossy model (the coast model's sea) are not mirrored in it. As in ch07."""
    for o in objs:
        for c in [o] + list(o.children_recursive):
            c.visible_glossy = False
    return objs


def no_shadow(objs):
    for o in objs:
        for c in [o] + list(o.children_recursive):
            c.visible_shadow = False
    return objs


def table_words(col):
    """Options for seq.labels on the table: a little brighter than the sets' label, with a dark rim. As in ch02."""
    return dict(col=col, edge=0.05, mat=seq.label_mat(0.9))


def ink_words(col):
    """Options for seq.labels over the bright table room's light wall and light oak: near-black letters, no rim
    (white letters do not read there). The same ink as shot 150's hall."""
    return dict(col=col, mat=bpy.data.materials.get("label_ink") or e2f.mat_plain("label_ink", HALL_INK, rough=0.9))


def ground_ring(col, name, at, radius, width, height, mat, seg=96):
    """A flat ring lying on a model's ground around `at` (x, y): height(x, y) gives each point's z. Its origin is at
    the middle, so a scale from 0 grows it outward from there."""
    import bmesh
    cx, cy = at
    z0 = height(cx, cy)
    bm = bmesh.new()
    inner, outer = [], []
    for i in range(seg):
        a = 2.0 * math.pi * i / seg
        for r, ring in ((radius - width / 2, inner), (radius + width / 2, outer)):
            x, y = r * math.cos(a), r * math.sin(a)
            ring.append(bm.verts.new((x, y, height(cx + x, cy + y) - z0)))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((inner[i], outer[i], outer[j], inner[j]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = (cx, cy, z0)
    col.objects.link(ob)
    return ob


def padlab():
    """Label settings on the pad: letters riding with the camera, bright, with a dark rim. As in ch08."""
    return dict(follow=True, depth=3.0, edge=0.08, mat=seq.label_mat(1.0))


def ride_focus(cam, labs, a, b, near=0.03, name="label_dolly"):
    """Letters that ride with a camera (seq.labels(..., follow=True)) keep their distance from the lens; when the
    camera moves toward or away from its target with a wide aperture they drift out of focus. This keeps them just
    in front of the focus through frames a..b: they hang on an empty at the lens that is scaled, frame by frame, with
    the camera's distance to its target (a scale about the lens changes their depth, not their place or size in the
    picture). Give all the labels of one seq.labels() call. As in ch07."""
    camo = cam.rig.cam
    dolly = e2f.empty(name, (0, 0, 0), labs[0].users_collection[0])
    dolly.parent = camo
    d0 = -labs[0].location.z
    for t in labs:
        t.parent = dolly
    for f in range(a, b + 1):
        m, _ = cam.view(f)
        k = (cam.rig.pivot.matrix_world.translation - m.translation).length * (1 - near) / d0
        e2f.key(dolly, "scale", f, (k, k, k))
    seq.set_linear(dolly, None, "scale")
    return dolly


def word_card(dp, lines, size, pad=0.011, paper="card", line=1.24, material=None, font="bold", name="card"):
    """A card as large as its words need: `lines` in bold type, centered. Returns the prop (p["text"], p["size"]). As in ch09."""
    p = dp.P(root=dp.emp(name))
    t = dp.ink_text(name + "_text", "\n".join(lines), size, p.root, 0.0, 0.0, dp.T_CARD + dp.Z_INK, material, font=font, line=line)
    x0, x1, y0, y1 = dp.text_box(t)
    t.location = (-(x0 + x1) / 2, -(y0 + y1) / 2, dp.T_CARD + dp.Z_INK)
    w, h = (x1 - x0) + 2 * pad, (y1 - y0) + 2 * pad
    p["card"] = dp.slab(name + "_card", w, h, dp.T_CARD, dp.mat(paper), p.root)
    p["text"], p["size"] = t, (w, h)
    return p


def hang(root, x, z, wall_y, roll=0.0):
    """Hang a flat prop's root on the wall (as desk_props.P.on_wall). As in ch08."""
    root.location = (x, wall_y, z)
    root.rotation_euler = (Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(rad(roll), 4, "Z")).to_euler()
    return root


def wall_slip(dp, text, x, z, wall_y, size=0.024, roll=0.0, name="slip", anchor="LEFT"):
    """A slip of card with one line, pinned to the wall; x is its left end, right end or middle (anchor). As in ch08."""
    slip = dp.paper_slip(text, size=size, pad=0.012, name=name)
    w, h = slip["size"]
    dp.pushpin(name + "_pin", slip.root, 0.0, h / 2 - 0.0040, dp.T_CARD, scale=1.1)
    cx = {"LEFT": x + w / 2, "RIGHT": x - w / 2}.get(anchor, x)
    slip.on_wall(cx, z, wall_y, roll=roll)
    return slip


def note_card(dp, lines, size, name="note", pad=0.014, pin=True):
    """A card as wide as its lines need, the lines centered. Flat: use .at or .on_wall. As in ch08."""
    p = dp.P(root=dp.emp(name))
    pitch = size * 1.30
    y = (len(lines) - 1) * pitch / 2 - 0.36 * size
    wmax = 0.0
    for i, ln in enumerate(lines):
        t = dp.ink_text(f"{name}_line_{i}", ln, size, p.root, 0.0, y - i * pitch, dp.T_CARD + dp.Z_INK, spacing=1.03)
        x0, x1, _, _ = dp.text_box(t)
        wmax = max(wmax, x1 - x0)
    w, h = wmax + 2 * pad, (len(lines) - 1) * pitch + 0.72 * size + 2 * pad
    dp.slab(name + "_card", w, h, dp.T_CARD, dp.mat("card"), p.root)
    if pin:
        dp.pushpin(name + "_pin", p.root, 0.0, h / 2 - 0.0045, dp.T_CARD, scale=1.2)
    p["size"] = (w, h)
    return p


def twine(name, pts, r, col, mat):
    """A thin string through the points (a smooth curve). As in ch09."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 2
    cu.resolution_u = 12
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    sp.order_u = min(3, len(pts))
    sp.use_endpoint_u = True
    cu.materials.append(mat)
    return e2f.link(bpy.data.objects.new(name, cu), col)


def upright(obj, at):
    """Stand an e2f.lathe part (made along X) on end at a point. As in ch09."""
    obj.rotation_euler = (0, -math.pi / 2, 0)
    obj.location = at
    return obj


def lit(tm, col, root, at, w=0.9, angle=18):
    """A small warm lamp on a tag or a marker on the table (the table's light alone leaves paper dark). As in ch04."""
    li = tm.spot(root.name + "_lamp", (at[0] + 0.03, at[1] - 0.75, at[2] + 0.22), at, w, angle=angle, blend=0.7, color=(1.0, 0.93, 0.82), col=col, radius=0.02)
    li.parent = root
    li.matrix_parent_inverse = root.matrix_world.inverted()
    return li


def _fac_const(mat):
    """The number a pad_fx surface's opacity is multiplied by at the end (mat_smoke). As in ch04, ch07."""
    out = next(n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    mix = out.inputs["Surface"].links[0].from_node
    return mix.inputs[0].links[0].from_node.inputs[1]


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


# ============================================================================= desk_diag: shots 133, 134


def scene_desk_diag(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=DECEMBER, dressing="back", mug_at=(0.34, 0.12))
    z = D["top"]
    s1, s2 = S(133), S(134)
    b = s2.beats[0]
    assert s1.text == "THE DIAGNOSIS?" and s2.text == "THE ONE PAD SYNDROME" and b.text == "FOUR SYMPTOMS"

    # ---- the set's clipboard, where its DIAGNOSIS layout lays it; the form's heading is the shot's words, the line blank
    CX, CY = -0.03, -0.13
    cb = dp.clipboard(s1.text).at(CX, CY, z + 0.0004, turn=-3)
    form = bpy.data.objects["clipboard_form"]
    hd = cb["heading"]
    x0, x1, _, _ = dp.text_box(hd)
    k = min(1.22, 0.166 / (x1 - x0))                       # the heading in letters that read at 480 x 270, inside the form
    hd.scale = (k, k, k)
    xs, xe, ly = cb["lines_at"][0]

    # ---- shot 134: the pen fills in the line (the pen that writes by itself, as ch09 shot 120)
    hx, hy = xs + 0.003, ly + 0.0034                       # the answer's left end and baseline, on the form
    ans = dp.ink_text("answer", s2.text, 0.0160, form, hx, hy, dp.T_SHEET + dp.Z_PEN, dp.mat("ink_blue"), align="LEFT", font="italic")
    wd = dp.fit_width(ans, xe - xs - 0.006)
    cap = ans.data.size * 0.72
    f0, f1 = W("the", s2.a) - 4, W("syndrome", s2.a) + 12   # the pen writes while the words are spoken
    wipe_on([ans], f0, f1, "answer", soft=0.003)
    pen = dp.pen("pen_writer")
    hold = dp.emp("pen_hold", form)                        # the pen's tip is this empty's origin
    pen.root.parent = hold
    pen.root.location = (-0.072, 0.0, -0.0048)
    R = 0.0048                                             # the barrel's radius: a lying pen's axis is this far up
    lying, writing = (0.0, 0.0, rad(98.0)), (0.0, rad(46.0), rad(138.0))
    desk_z = -0.0036                                       # the desk top, seen from the form (it lies on the 3 mm board)
    rest = (0.152, hy + 0.020, desk_z + R)
    paper = dp.T_SHEET + 0.0008
    f_go = s1.a + 34                                       # it sets off as the question ends
    after = (0.150, hy - 0.004, desk_z + R)
    seq.keys(hold, "location", [(0, rest), (f_go, rest), (f0 - 8, (hx - 0.004, hy + 0.5 * cap, 0.014)), (f0, (hx, hy + 0.35 * cap, paper))])
    n = f1 - f0
    strokes = []
    for i in range(0, n + 1, 2):
        u = i / n
        strokes.append((f0 + i, (hx + wd * u, hy + cap * (0.38 + 0.30 * math.sin(i * 2.3)), paper)))
    seq.keys(hold, "location", strokes, linear=True)
    seq.keys(hold, "location", [(f1 + 5, (hx + wd + 0.010, hy + 0.5 * cap, 0.016)), (f1 + 30, after)])
    seq.keys(hold, "rotation_euler", [(0, lying), (f_go, lying), (f0 - 8, writing), (f1 + 3, writing), (f1 + 30, (0.0, 0.0, rad(104.0)))])

    # ---- the beat: a slip is laid on the form's head, and the four numbered markers come in behind the board, one by one
    slip = dp.paper_slip(b.text, size=0.0185, name="slip_four").at(CX + 0.008, CY + 0.0965, z + 0.0046, turn=-2.0)
    seq.slide(slip.root, b.f - 12, b.f + 8, (-0.55, 0.012, 0.0))
    for i in range(4):
        mk = dp.brass_marker(i + 1).at(CX - 0.093 + 0.062 * i, CY + 0.165 + 0.050, z, turn=(-6, 4, -3, 7)[i])
        f = b.f - 2 + 6 * i
        seq.slide(mk.root, f, f + 14, (0.62, 0.0, 0.0))

    # ---- the cameras: the form's head and the blank line; then close on the line as it is written, and back
    cam = seq.Cam(scene, "cam_133", lens=50, fstop=8.0, clip=DESK_CLIP, shift=-0.045).cut(s1.a)
    a0 = pose((CX + 0.006, CY + 0.046, z), 92, 0.300, 0.400, lens=50, fstop=8.0)
    cam.drift(s1.a, s1.last, a0, seq.nudge(a0, push=0.07, orbit=-1.5))
    cam = seq.Cam(scene, "cam_134", lens=50, fstop=8.0, clip=DESK_CLIP, shift=-0.045).cut(s2.a)
    near = pose((CX + 0.004, CY + 0.030, z), 89, 0.232, 0.310, lens=50, fstop=8.0)
    wide = pose((CX + 0.004, CY + 0.112, z), 90, 0.372, 0.490, lens=50, fstop=8.0)
    cam.path([(s2.a, near), (b.f - 12, seq.nudge(near, push=0.05, orbit=1.0)), (b.f + 20, wide), (s2.last, seq.nudge(wide, push=0.02, orbit=-0.5))])


# ============================================================================= desk_trays: shots 142, 143


def letter(dp, date, heading, stamp_text, name="letter"):
    """A letter: the date in large type at the top left, the heading (a list of lines), typed lines, a signature and
    (p["stamp"]) a stamp across the lower half. As in ch03 (shot 29) and ch09, so the May 22 letter looks the same."""
    w, h = dp.LETTER
    p = dp.P(root=dp.emp(name))
    p["sheet"] = dp.slab(name, w, h, dp.T_SHEET, dp.mat("paper"), p.root)
    m = 0.024
    x0, x1 = -w / 2 + m, w / 2 - m
    zt = dp.T_SHEET
    rnd = random.Random(29)
    y = h / 2 - 0.024
    ds = 0.0275                                            # the date, large: it is on-screen text
    p["date"] = dp.ink_text(name + "_date", date, ds, p.root, x0, y - ds * 0.72, zt + dp.Z_INK, align="LEFT")
    ink = dp.Ink().rect(x1 - 0.050, y - 0.006, x1, y).rect(x1 - 0.034, y - 0.0145, x1, y - 0.0105)       # a plain letterhead
    y -= ds * 0.72 + 0.013
    size = 0.0205
    for i, ln in enumerate(heading):
        t = dp.ink_text(f"{name}_heading_{i}", ln, size, p.root, x0, y - size * 0.72, zt + dp.Z_INK, align="LEFT")
        dp.fit_width(t, x1 - x0)
        y -= size * 1.28
    y -= 0.002
    ink.rect(x0, y, x1, y + 0.0008)
    sy = -0.050                                            # the stamp's middle
    dp._body_lines(ink, x0, x1, y - 0.012, -h / 2 + 0.050, 0.0106, 0.0040, rnd, skip=[(sy + 0.034, sy - 0.034)])
    ys = -h / 2 + 0.034
    ink.rect(x0, ys, x0 + 0.095, ys + 0.0007)
    pts = [(x0 + 0.006 + 0.0075 * k, ys + 0.004 + (0.007 if k % 2 else 0.0) + rnd.uniform(-0.002, 0.002), 0.0) for k in range(11)]
    sig = dp.tube(name + "_signature", pts, 0.00045, dp.mat("ink_blue"), p.root)
    sig.location = (0, 0, zt + dp.Z_PEN)
    ink.build(name + "_print", dp.mat("ink_gray"), p.root, zt + dp.Z_PRINT)
    p["stamp"] = dp.stamp(stamp_text, p.root, 0.016, sy, zt + dp.Z_PEN, size=0.0300)
    return p


def scene_desk_trays(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=DECEMBER, dressing="back", mug_at=(0.47, 0.16))
    z = D["top"]
    s142, s143 = S(142), S(143)

    # ---- the set's TRAYS layout, 7 cm nearer the desk's front edge (the cards of these shots lie behind the trays):
    #      the tray labeled CLOSED with the stamped May 22 letter in it (ch09's letter), and the empty tray
    TY = -0.15
    closed = dp.paper_tray("CLOSED", sheets=6, name="tray_closed").at(-0.15, TY, z, turn=3)
    lt = letter(dp, "MAY 22", ["THE FAA ACCEPTED", "THE REPORT"], "ACCEPTED")
    lt.root.parent = closed.root
    lt.root.location = (0.0, 0.004, closed["floor"] + 0.0004)
    lt.root.rotation_euler = (0, 0, rad(-2))
    dp.paper_tray(name="tray_open").at(0.14, TY - 0.005, z, turn=-2)
    RY = TY + 0.2440                                       # the row of cards behind the trays

    # ---- shot 142: marker 3 comes in beside the CLOSED tray, a card behind it; at the beat a second card
    s = s142
    b = s.beats[0]
    n, words = s.text.split(" · ")
    assert (n, words) == ("3", "THE CLOSED TICKET") and b.text == "THE SIGN-OFF WAS REAL"
    mk = dp.brass_marker(3, size=0.058).at(-0.322, RY - 0.004, z, turn=-5)
    seq.slide(mk.root, s.a - 6, s.a + 14, (-0.55, 0.0, 0.0))
    seq.cut_off(mk.root, s143.b)
    c1 = word_card(dp, said(["THE CLOSED", "TICKET"], words), 0.0265, name="card_closed").at(-0.150, RY, z + 0.0004, turn=1.5)
    f = W("the", s.a) - 8
    glide(c1.root, f, f + 20, (-0.62, 0.0, 0.0))
    c2 = word_card(dp, said(["THE SIGN-OFF", "WAS REAL"], b.text), 0.0265, name="card_real").at(0.125, RY - 0.002, z + 0.0004, turn=-1.5)
    glide(c2.root, b.f - 8, b.f + 12, (0.62, 0.0, 0.0))
    seq.only([c1.root, c2.root], s.a, s.b)
    cam = seq.Cam(scene, "cam_142", lens=50, fstop=8.0, clip=DESK_CLIP, shift=-0.045).cut(s.a)
    p0 = pose((-0.140, TY + 0.085, z), 92, 0.540, 0.830, lens=50, fstop=8.0)
    p1 = pose((-0.075, TY + 0.088, z), 90, 0.545, 0.840, lens=50, fstop=8.0)
    cam.path([(s.a, p0), (b.f - 10, seq.nudge(p0, push=0.05, orbit=1.0)), (b.f + 24, p1), (s.last, seq.nudge(p1, push=0.03, orbit=-1.0))])

    # ---- shot 143: the two trays side by side; a card behind each
    s = s143
    b = s.beats[0]
    assert s.text == "CLOSED: THE LAST FAILURE" and b.text == "THE NEXT ONE: NOTHING"
    c3 = word_card(dp, said(["CLOSED:", "THE LAST FAILURE"], s.text), 0.0240, name="card_last").at(-0.150, RY, z + 0.0004, turn=-1.2)
    glide(c3.root, s.a - 6, s.a + 14, (-0.62, 0.0, 0.0))
    c4 = word_card(dp, said(["THE NEXT ONE:", "NOTHING"], b.text), 0.0240, name="card_next").at(0.142, RY - 0.002, z + 0.0004, turn=1.4)
    glide(c4.root, b.f - 8, b.f + 12, (0.62, 0.0, 0.0))
    seq.only([c3.root, c4.root], s.a, s.b)
    cam = seq.Cam(scene, "cam_143", lens=50, fstop=8.0, clip=DESK_CLIP, shift=-0.045).cut(s.a)
    q0 = pose((-0.030, TY + 0.085, z), 91, 0.550, 0.850, lens=50, fstop=8.0)
    q1 = pose((0.010, TY + 0.088, z), 88, 0.530, 0.820, lens=50, fstop=8.0)
    cam.path([(s.a, q0), (b.f - 8, seq.nudge(q0, push=0.04, orbit=1.0)), (b.f + 26, q1), (s.last, seq.nudge(q1, push=0.03, orbit=-1.5))])


# ============================================================================= desk_sheets: shots 144, 148


def green_sheet(dp, lines, size=0.0300, name="green"):
    """A sheet of green paper with a large heading (a list of lines) over typed lines; p["tick"] is a pen tick after
    the heading's last line."""
    w, h = dp.LETTER
    p = dp.P(root=dp.emp(name))
    p["sheet"] = dp.slab(name, w, h, dp.T_SHEET, dp.mat("green_paper"), p.root)
    m = 0.022
    x0, x1 = -w / 2 + m, w / 2 - m
    zt = dp.T_SHEET
    y = h / 2 - 0.028
    t = None
    for i, ln in enumerate(lines):
        t = dp.ink_text(f"{name}_head_{i}", ln, size, p.root, x0, y - size * 0.72, zt + dp.Z_INK, align="LEFT")
        dp.fit_width(t, x1 - x0)
        y -= size * 1.26
    _, xr, _, _ = dp.text_box(t)
    p["tick"] = dp.tick_mark(name + "_tick", p.root, x0 + xr + 0.030, y + size * 1.26 - size * 0.40, zt + dp.Z_PEN, s=0.034, material=dp.mat("ink_blue"))
    y -= 0.002
    ink = dp.Ink().rect(x0, y, x1, y + 0.0010)
    dp._body_lines(ink, x0, x1, y - 0.014, -h / 2 + 0.030, 0.0106, 0.0040, random.Random(48))
    ink.build(name + "_print", dp.mat("ink_gray"), p.root, zt + dp.Z_PRINT)
    return p


def scene_desk_sheets(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=DECEMBER, dressing="back", mug_at=(0.33, 0.13))
    z = D["top"]
    s144, s148 = S(144), S(148)

    # ---- the pile: the May 22 letter and the nine-box checklist (the papers of the chapters before), and on top the
    #      two-column sheet of shot 144. The set's sheet, with its two headings set larger, in two lines each.
    # (the checklist lies lowest and to the left, its pen ticks clear of the sheets above: they stand 2 mm proud)
    cl = dp.checklist("THE 9 CORRECTIVE ACTIONS", n=9, ticked=tuple(range(9))).at(-0.170, -0.098, z + 0.0004, turn=-7.0)
    lt = letter(dp, "MAY 22", ["THE FAA ACCEPTED", "THE REPORT"], "ACCEPTED").at(0.118, -0.090, z + 0.0008, turn=6.0)
    SX, SY = -0.015, -0.115
    cs = dp.two_column_sheet(left="", right="", rows=8, name="columns").at(SX, SY, z + 0.0012, turn=2.0)
    s = s144
    b = s.beats[0]
    assert s.text == "WHAT WAS CHECKED" and b.text == "WHAT'S SAFE"
    w, h = dp.LETTER
    y = h / 2 - 0.034
    heads = {}
    for key, lines, text, (xa, xb) in (("left", ["WHAT WAS", "CHECKED"], s.text, (-w / 2 + 0.02, -0.006)), ("right", ["WHAT'S", "SAFE"], b.text, (0.006, w / 2 - 0.02))):
        said(lines, text)
        heads[key] = [dp.ink_text(f"columns_{key}_{i}", ln, 0.0128, cs.root, (xa + xb) / 2, y + 0.0005 + 0.0168 * (1 - i), dp.T_SHEET + dp.Z_INK) for i, ln in enumerate(lines)]
    for i, t in enumerate(cs["ticks"]):                    # the ticks draw themselves down the left column
        f = s.a + 12 + 6 * i
        draw_on(t, f, f + 5)
    wipe_on(heads["right"], b.f + 6, W("safe", b.f) + 2, "safe", soft=0.003)
    cam = seq.Cam(scene, "cam_144", lens=50, fstop=8.0, clip=DESK_CLIP, shift=-0.045).cut(s.a)
    near = pose((SX - 0.012, SY + 0.085, z), 90, 0.215, 0.285, lens=50, fstop=8.0)
    mid = pose((SX - 0.006, SY + 0.050, z), 91, 0.290, 0.385, lens=50, fstop=8.0)
    right = pose((SX + 0.022, SY + 0.066, z), 88, 0.255, 0.340, lens=50, fstop=8.0)
    cam.path([(s.a, near), (b.f - 6, mid), (W("safe", b.f) + 6, right), (s.last, seq.nudge(right, push=0.03, orbit=-1.0))])

    # ---- shot 148: a green sheet is laid on top of the others
    s = s148
    lines = said(["ONE THING", "THAT WENT", "RIGHT"], s.text)
    gs = green_sheet(dp, lines).at(SX + 0.012, SY + 0.004, z + 0.0034, turn=-2.5)     # clear of the pen ticks under it
    f_in, f_down = s.a + 4, s.a + 32
    glide(gs.root, f_in, f_down, (0.60, 0.16, 0.0))
    seq.keys(gs.root, "rotation_euler", [(f_in, rad(11.0)), (f_down, rad(-2.5))], index=2)
    seq.only([gs.root], s.a, s.b)
    f = W("right", s.a) - 2
    draw_on(gs["tick"], f, f + 9)
    seq.cut_off(gs["tick"], s.b)
    cam = seq.Cam(scene, "cam_148", lens=50, fstop=8.0, clip=DESK_CLIP, shift=-0.045).cut(s.a)
    far = pose((SX + 0.010, SY + 0.030, z), 91, 0.400, 0.520, lens=50, fstop=8.0)
    on = pose((SX - 0.004, SY + 0.070, z), 92, 0.262, 0.345, lens=50, fstop=8.0)
    cam.path([(s.a, far), (f_down + 4, seq.nudge(far, push=0.05)), (f + 10, on), (s.last, seq.nudge(on, push=0.04, orbit=-1.5))])
    del lt, cl


# ============================================================================= desk_planner: shots 145, 146


def scene_desk_planner(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=False, shelf=False, dressing="back",
                        planner=dict(pins=((6, 1), (8, 5)), string=None, bracket=((6, 1), (8, 5))))      # the set's PLANNER layout (as ch08's wall)
    pl, wy = D["planner"], D["wall_y"]
    px, pz = desk.PLAN_AT
    zt = pl["top"]
    cw = (1.0 - 0.04) / 12

    def at(m, d):                                          # a date's pin point, in the planner's own coordinates
        x, y = dp.planner_cell(m, d)
        return Vector((x + cw * 0.12, y, zt))

    bpy.context.view_layer.update()
    Mw = pl.root.matrix_world.copy()
    A, B = at(6, 1), at(8, 5)
    Aw, Bw = Mw @ A, Mw @ B
    on_page = wy - zt - 0.0006                             # a slip pinned to the planner's page
    br = pl["bracket"]
    s145, s146 = S(145), S(146)

    # ---- shot 145: the whole planner; marker 4 stands on its frame, and the words are pinned beside the marker
    s = s145
    n, words = s.text.split(" · ")
    assert (n, words) == ("4", "THE DATE BEFORE THE DIAGNOSIS")
    top = pz + 0.328
    sl = wall_slip(dp, words, px + 0.075, top + 0.012 + 0.0264, wy, size=0.040, anchor="CENTER", roll=-0.3, name="slip_date")
    glide(sl.root, s.a + 8, s.a + 30, (1.30, 0.0, 0.0))
    mk = dp.brass_marker(4, size=0.074)                    # the block marker, its back to the wall
    hang(mk.root, px + 0.075 - sl["size"][0] / 2 - 0.062, top + 0.004 + 0.035, wy, roll=0.0)
    glide(mk.root, s.a - 8, s.a + 12, (-0.90, 0.0, 0.0))
    seq.only([sl.root, mk.root], s.a, s.b)
    cam = seq.Cam(scene, "cam_145", lens=50, fstop=4.0, clip=DESK_CLIP).cut(s.a)
    p0 = pose((px + 0.035, wy, pz + 0.118), 92.0, 1.74, 0.0, lens=50, fstop=4.0)
    cam.drift(s.a, s.last, p0, seq.nudge(p0, push=0.06, orbit=-2.0))

    # ---- shot 146: closer. The two pins; a slip at each; at the beat the bracket between them draws itself
    s = s146
    b = s.beats[0]
    ta, tb = s.text.split(" · ")
    assert (ta, tb) == ("PROMISED JUNE 1", "VALVE NAMED AUGUST 5") and b.text == "NINE WEEKS APART"
    # (two lines each, so the letters can be large enough to read in the small previs frame)
    sa = note_card(dp, said(["PROMISED", "JUNE 1"], ta), 0.034, name="slip_june")
    sa.on_wall(Aw.x - 0.026 - sa["size"][0] / 2, Aw.z - 0.020, on_page, roll=0.5)
    glide(sa.root, s.a - 4, s.a + 16, (-0.85, 0.0, 0.0))
    sb = note_card(dp, said(["VALVE NAMED", "AUGUST 5"], tb), 0.034, name="slip_august")
    sb.on_wall(Bw.x + 0.026 + sb["size"][0] / 2, Bw.z - 0.012, on_page, roll=-0.5)
    f = W("promised", s.a) - 18
    glide(sb.root, f, f + 20, (0.95, 0.0, 0.0))
    draw_on(br, b.f - 2, b.f + 22)
    bx, btop = pl["bracket_at"]
    Cw = Mw @ Vector((bx, btop, zt))
    sc = wall_slip(dp, b.text, Cw.x + 0.012, Cw.z + 0.012 + 0.024, on_page, size=0.0310, anchor="CENTER", roll=0.3, name="slip_weeks")
    f = W("weeks", b.f) - 8
    glide(sc.root, f, f + 20, (0.0, 0.0, 0.42))
    seq.only([sa.root, sb.root, sc.root], s.a, s.b)
    cam = seq.Cam(scene, "cam_146", lens=50, fstop=4.0, clip=DESK_CLIP).cut(s.a)
    mx = (Aw.x + Bw.x) / 2
    c0 = pose((mx + 0.028, wy, Aw.z - 0.045), 89.0, 1.08, 0.0, lens=50, fstop=4.0)
    c1 = pose((mx + 0.032, wy, Aw.z - 0.032), 91.0, 1.02, 0.0, lens=50, fstop=4.0)
    cam.path([(s.a, c0), (b.f - 8, seq.nudge(c0, push=0.03, orbit=1.5)), (b.f + 30, c1), (s.last, seq.nudge(c1, push=0.04, orbit=-1.5))])


# ============================================================================= desk_dec: shot 147


def scene_desk_dec(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=False, planner=False, shelf=False)
    wy = D["wall_y"]
    cx, cz = desk.CAL_AT
    s = S(147)
    # the December 2026 page (as ch08 shot 114 hangs it); a paper star is pinned to the 31st
    dec = dp.wall_calendar("DECEMBER", 2026, stars=(31,), name="cal_dec").on_wall(cx, cz, wy, roll=-0.8)
    star = dec["stars"][31]
    star.scale = (1.45, 1.45, 1.45)
    star.location.x += 0.024                               # beside the numeral, so the date still reads
    star.location.y += 0.010
    seq.slide(star, s.a + 4, s.a + 28, (0.62, -0.05, 0.07))
    seq.keys(star, "rotation_euler", [(s.a + 4, rad(-70.0)), (s.a + 28, rad(8.0))], index=2)
    lines = said(["A HOPE WITH", "A CALENDAR", "ATTACHED"], s.text)
    nx = cx + 0.20 + 0.04
    n1 = note_card(dp, lines, 0.042, name="note_hope")
    n1.on_wall(nx + n1["size"][0] / 2, cz + 0.020, wy, roll=-0.5)
    f = W("hope", s.a) - 14
    glide(n1.root, f, f + 22, (0.95, 0.0, 0.0))
    cam = seq.Cam(scene, "cam_147", lens=50, fstop=4.0, clip=DESK_CLIP).cut(s.a)
    p0 = pose((cx + 0.050, wy, cz - 0.100), 92.0, 0.98, 0.0, lens=50, fstop=4.0)
    p1 = pose((cx + 0.175, wy, cz - 0.045), 89.0, 1.30, 0.0, lens=50, fstop=4.0)
    cam.path([(s.a, p0), (f - 10, seq.nudge(p0, push=0.04, orbit=-1.0)), (f + 30, p1), (s.last, seq.nudge(p1, push=0.03, orbit=-1.0))])


# ============================================================================= table_coast: shots 135, 153


def scene_table_coast(scene):
    import table
    import table_models as tm
    coast = table.state_coast("lit")                      # the room, the coast model, one lit pad, one pin (as ch01 shot 6)
    col = bpy.data.collections["table"]
    px, py, pz = coast["pad_xyz"]
    s135, s153 = S(135), S(153)
    coast["lamp"]["light"].visible_glossy = False         # the little lamp's own light mirrored in the model's sea as a white blob (shot 153's first frames)

    # ---- shot 135: the brass marker numbered 1 is set down on the island beside the pad
    s = s135
    n, words = s.text.split(" · ")
    assert (n, words) == ("1", "ONE OF EVERYTHING")
    at = (px - 0.108, py - 0.034, pz - 0.0025)
    mk = tm.brass_marker(col, 1, at, yaw=7.0, name="marker_one", size=1.3)
    bpy.context.view_layer.update()
    lit(tm, col, mk, (at[0], at[1], at[2] + 0.075), 1.1, 16)
    seq.slide(mk, s.a - 8, s.a + 14, (0.0, -0.02, 0.36))
    seq.cut_off(mk, s.b)
    cam = seq.shot_cam(scene, s, pose((px - 0.050, py - 0.006, 0.048), 83.0, 0.68, 0.25, lens=50, fstop=4.0), pose((px - 0.052, py - 0.008, 0.052), 79.0, 0.58, 0.21, lens=50, fstop=4.0))
    lab = seq.labels(cam, s.a + 30, words, W("one", s.a + 10) - 4, hide=s.b, cut=True, x=0.0, y=0.375, size=0.058, near=0.03, name="everything", follow=True, **ink_words(col))     # over the light wall: ink letters
    no_mirror(lab)
    ride_focus(cam, lab, s.a, s.last, name="everything_dolly")

    # ---- shot 153: the same model, one pad, one pin, in the bright room; the camera rises until the whole long shore
    #      is in view with the pad in the middle of it. Nothing is dimmed: the pad is the one marked point because a
    #      thin red ring (the pin's red) grows on the ground around it and its own little lamp warms up, the only
    #      warm light on the shore.
    s = s153
    two = said(["THE ONE PAD", "IS STILL ONE PAD"], s.text)
    cam = seq.Cam(scene, "cam_153", lens=35, fstop=5.6).cut(s.a)
    low = pose((px - 0.010, py - 0.010, 0.020), 86.0, 0.56, 0.40, lens=35, fstop=5.6)
    high = pose((px - 0.02, py - 0.05, 0.0), 89.0, 0.26, 1.62, lens=35, fstop=5.6)
    cam.path([(s.a - 14, seq.nudge(low, push=0.06)), (s.a, low), (s.last, high)])
    ground = lambda x, y: max(tm._coast_height(x, y), tm.SEA_Z + 0.0046) + 0.0030      # over the land, the road and the water's edge
    ring = ground_ring(col, "one_pad_ring", (px, py), RING_R, RING_W, ground, tm.mats()["pin_red"])
    e2f.visible(ring, s.a + 10, None)
    seq.keys(ring, "scale", [(s.a + 10, (0.0, 0.0, 1.0)), (s.a + 30, (1.0, 1.0, 1.0))])
    li = coast["lamp"]["light"].data
    seq.keys(li, "energy", [(s.a - 1, li.energy), (s.a + 8, li.energy), (s.last - 8, li.energy * LAMP_UP)])
    lab = seq.labels(cam, s.last, two, [W("the", s.a) + 4, W("still", s.a) - 4], hide=None, x=-0.34, y=0.385, size=0.058, small=1.0, gap=1.25, near=0.03, name="stillone", follow=True,
                     **ink_words(col))
    no_mirror(lab)
    ride_focus(cam, lab, s.a, s.last, name="stillone_dolly")


RING_R, RING_W = 0.085, 0.0090     # shot 153: the red ring around the pad, meters on the model
LAMP_UP = 1.5              # shot 153: how much the pad's own lamp warms up over the shot


# ============================================================================= table_two: shot 137


def scene_table_two(scene):
    import table_models as tm
    from table import build_table
    # the two models on one table: the coast with its burnt pad at the left, the desert with its scorched stand at
    # the right, and the bench lamp over the gap between them
    t = build_table(lamp_base=(0.15, 0.50), lamp_head=(0.15, 0.10, 0.58), lamp_aim=(0.145, -0.13, 0.0), lamp_power=12.0, fill=0.9, rim=0.8, soft=0.5, back=())
    col = t["col"]
    tm.coast_model(col, (-0.52, 0.0, 0.0), pad="burnt", lamp=False)
    d = tm.desert_diorama(col, (0.66, 0.0, 0.0), scorched=True, name="desert")
    sx, sy, sz = d["stand_xyz"]
    tm.spot("dusk_sun", (sx - 1.25, sy - 0.30, 0.34), (sx, sy, 0.08), 60.0, angle=40, blend=0.6, color=(1.0, 0.48, 0.20), col=col, radius=0.03)      # as table.state_desert()
    e2f.area_light("dusk_sky", (sx + 0.2, sy - 0.5, 1.0), (sx, sy, 0.05), (1.2, 0.8), 2.4, (0.45, 0.55, 1.0), col)
    s = S(137)
    n, words = s.text.split(" · ")
    assert (n, words) == ("2", "TESTING IN PRODUCTION")
    at = (0.145, -0.13, 0.0)
    mk = tm.brass_marker(col, 2, at, yaw=0.0, name="marker_two", size=1.7)
    bpy.context.view_layer.update()
    seq.slide(mk, s.a - 8, s.a + 14, (0.0, -0.02, 0.50))
    cam = seq.Cam(scene, "cam_137", lens=35, fstop=4.0).cut(s.a)
    near = pose((0.145, -0.13, 0.080), 90.0, 0.66, 0.27, lens=35, fstop=4.0)
    far = pose((0.140, -0.08, 0.040), 90.0, 1.20, 0.60, lens=35, fstop=4.0)
    cam.path([(s.a, near), (s.a + 16, seq.nudge(near, push=-0.03)), (s.last, far)])
    lab = seq.labels(cam, s.a + 40, words, W("testing", s.a) - 4, hide=None, x=0.0, y=0.375, size=0.058, near=0.03, name="production", follow=True, **table_words(col))
    no_mirror(lab)
    ride_focus(cam, lab, s.a, s.last, name="production_dolly")


# ============================================================================= table_desert: shots 138, 139


def price_tag(tm, col, text, at, tie, yaw=-8.0, name="price_tag"):
    """The set's price tag (table.state_desert), larger, so its words read at 480 x 270: a paper tag standing on its
    lower edge, leaning back, and a string from its eyelet to `tie`. Returns (tag root, string)."""
    w, h = 0.235, 0.142
    tg = tm.tag(col, text, at, w, h, "paper", yaw, 10.0, name=name)
    bpy.context.view_layer.update()
    eye = tg.matrix_world @ Vector((-w / 2 + 0.007, 0.0, h / 2))
    st = tm.string(name + "_string", tuple(eye), tuple(tie), col, tm.mats()["string"], 0.014, 0.0007)
    return tg, st


def scene_table_desert(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp=False, fill=0.50, rim=0.0, soft=0.0, back=(), practicals=0.6)       # as table.state_desert(), as ch04
    col = t["col"]
    before = tm.desert_diorama(col, (0.0, 0.0, 0.0), scorched=False, name="desert")
    after = tm.desert_diorama(col, (0.0, 0.0, 0.0), scorched=True, name="desert_b")
    sx, sy, sz = before["stand_xyz"]
    sun = tm.spot("dusk_sun", (sx - 1.25, sy - 0.30, 0.34), (sx, sy, 0.08), 60.0, angle=40, blend=0.6, color=(1.0, 0.48, 0.20), col=col, radius=0.03)
    e2f.area_light("dusk_sky", (sx + 0.2, sy - 0.5, 1.0), (sx, sy, 0.05), (1.2, 0.8), 2.4, (0.45, 0.55, 1.0), col)
    s138, s139 = S(138), S(139)
    seq.only([before["root"]], 0, s139.a)
    seq.only([after["root"], sun], s139.a, CH.frames)

    # ---- shot 138: the stand whole again, under a clear white light from the front left (no dusk sun)
    s = s138
    b = s.beats[0]
    assert s.text == "A TEST IS ALLOWED TO FAIL" and b.text == "THAT'S THE POINT"
    clear = tm.spot("clear_key", (sx - 0.50, sy - 1.00, 0.95), (sx, sy, 0.09), CLEAR_W, angle=36, blend=0.7, color=(1.0, 0.97, 0.93), col=col, radius=0.05)
    seq.only([clear], 0, s139.a)
    tag1 = tm.tag_on_stand(col, "A TEST IS\nALLOWED TO FAIL", (sx - 0.262, sy, 0.021), 0.150, 0.235, 0.086, "paper", 4.0, 5.0, name="tag_allowed")
    bpy.context.view_layer.update()
    lit(tm, col, tag1["root"], (sx - 0.262, sy, 0.021 + 0.150 + 0.043), 1.4, 26)
    seq.slide(tag1["root"], s.a + 2, s.a + 24, (-0.62, 0.0, 0.0))
    seq.cut_off(tag1["root"], s.b)
    tag2 = tm.tag_on_stand(col, "THAT'S\nTHE POINT", (sx + 0.262, sy, 0.021), 0.135, 0.200, 0.086, "paper", -4.0, 5.0, name="tag_point")
    bpy.context.view_layer.update()
    lit(tm, col, tag2["root"], (sx + 0.262, sy, 0.021 + 0.135 + 0.043), 1.4, 26)
    seq.slide(tag2["root"], b.f - 8, b.f + 14, (0.62, 0.0, 0.0))
    seq.cut_off(tag2["root"], s.b)
    seq.shot_cam(scene, s, pose((0.03, -0.085, 0.125), 101, 0.93, 0.045, lens=40, fstop=2.8), pose((0.03, -0.085, 0.122), 97, 0.84, 0.04, lens=40, fstop=2.8))

    # ---- shot 139: the scorched stand at dusk (the set's SCORCHED state); its price tag slides in, and the string
    #      from the tag to the stand draws itself
    s = s139
    text = "TEXAS:\nIT COST\nA TEST STAND"
    assert text.replace("\n", " ") == s.text
    at = (sx + 0.262, sy - 0.050, 0.021)
    tg, st = price_tag(tm, col, text, at, (sx + 0.052, sy - 0.017, 0.10), name="price_tag")
    lit(tm, col, tg, (at[0], at[1], at[2] + 0.071), 2.4, 30)
    seq.slide(tg, s.a + 2, s.a + 24, (0.66, 0.0, 0.0))
    draw_on(st, s.a + 24, s.a + 42)
    cam = seq.Cam(scene, "cam_139", lens=40, fstop=5.6).cut(s.a)
    cam.drift(s.a, s.last, pose((sx + 0.100, sy - 0.030, 0.085), 99, 0.92, 0.075, lens=40, fstop=5.6), pose((sx + 0.110, sy - 0.030, 0.085), 96, 0.80, 0.065, lens=40, fstop=5.6))


CLEAR_W = 30.0             # shot 138's clear key light on the test stand, watts


# ============================================================================= table_burn: shot 140


def scene_table_burn(scene):
    import table
    import table_models as tm
    coast = table.state_coast("burnt", wide_light=True)        # the BURN state: the coast model, its one pad a burn mark (as ch07)
    col = bpy.data.collections["table"]
    px, py, pz = coast["pad_xyz"]
    s = S(140)
    text = "FLORIDA:\nIT COST\nTHE LAUNCH SITE"
    assert text.replace("\n", " ") == s.text
    at = (px + 0.178, py - 0.028, pz - 0.0025)
    tg, st = price_tag(tm, col, text, at, coast["pin_head"], name="price_tag_fl")      # tied to the pin that marks the pad
    lit(tm, col, tg, (at[0], at[1], at[2] + 0.071), 2.0, 30)
    seq.slide(tg, s.a + 2, s.a + 24, (0.66, 0.0, 0.0))
    draw_on(st, s.a + 24, s.a + 42)
    no_mirror([tg])
    cam = seq.Cam(scene, "cam_140", lens=50, fstop=5.6).cut(s.a)
    cam.drift(s.a, s.last, pose((px + 0.078, py - 0.012, 0.050), 85.0, 0.76, 0.31, lens=50, fstop=5.6), pose((px + 0.088, py - 0.012, 0.055), 81.0, 0.64, 0.26, lens=50, fstop=5.6))


# ============================================================================= black: shots 154, 155 (2D)


def scene_black(scene):
    e2f.world(scene, (0.0, 0.0, 0.0), 0.0)
    scene.cycles.samples = 1
    for n in (154, 155):
        seq.shot_cam(scene, S(n), pose((0, 0, 0), 90.0, 5.0, 0.0, lens=35))


# ============================================================================= pad_day: shot 136 (showpiece)

BELL_W = 3000.0            # shot 136: a soft light up into the engine bells (the NIGHT state has one of 2600 W; DAY has none)


def big_pin(col, at, length=112.0, head=13.0, lean=(-8.0, 20.0), name="map_pin"):
    """The coast model's red map pin at the size of the real complex. Returns the root (its tip is the origin). As in ch02."""
    import table_models as tm
    red = e2f.mat_plain("big_pin_red", (0.50, 0.010, 0.012), rough=0.14, **{"Coat Weight": 1.0})
    steel = e2f.mat_metal("big_pin_steel", (0.40, 0.40, 0.41), rough=0.30, aniso=0.0)
    root = e2f.empty(name, tuple(at), col)
    root.rotation_euler = (rad(lean[0]), rad(lean[1]), 0)
    tm.vlathe(name + "_needle", [(0.0, 0.0), (9.0, 1.1), (length, 1.1), (length, 0.0)], 16, col, [steel], parent=root)
    tm.ball(name + "_head", head, (0, 0, length + head * 0.6), col, red, 32, root)
    return root


def scene_pad_day(scene):
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0                      # as pad_states.build(), as ch02 shot 25
    scene.cycles.transparent_max_bounces = 24
    pad = P.build_pad("DAY", te="back")
    col = pad["col"]
    FX.dressing(pad, night=False)
    P.light_state(scene, "DAY", pad)
    FX.haze(col, 0.00007, (0.75, 0.84, 1.0))
    FX.bloom(scene)
    s = S(136)
    b1, b2, b3 = s.beats
    assert s.text == "THE ROCKET: SEVEN ENGINES" and b1.text == "THE BUSINESS: ONE PAD" and b2.text == "ONE TRANSPORTER" and b3.text == "ONE ROAD TO ORBIT"
    fill = P.point("bell_fill_day", (0.0, 0.0, -0.5), BELL_W, (1.0, 0.90, 0.78), 1.5, col, shadow=False)
    seq.keys(fill.data, "energy", [(s.a, BELL_W), (b1.f - 16, BELL_W), (b1.f + 2, 0.0)])

    # ---- one unbroken pull-back, one lens: from the flame trench, looking up at the seven bells, back out under the
    #      deck's edge and over the deluge pipes, then up and out over the sea side: the one pad, the one machine
    #      beside it, the one road, and at last the whole coast, where one pin drops in
    cam = seq.Cam(scene, "cam_136", lens=18, clip=PAD_CLIP).cut(s.a)
    cam.path(unwound([
        (s.a, look((0.90, -6.30, -3.20), (0.0, 0.30, 4.6), lens=18)),
        (s.a + 30, look((0.95, -7.40, -2.90), (0.0, 0.30, 4.9), lens=18)),
        (b1.f - 12, look((1.20, -13.5, 1.60), (0.0, 0.20, 7.0), lens=18)),
        (b1.f + 6, look((2.0, -31.0, 5.0), (0.0, 0.0, 18.0), lens=18)),
        (b1.f + 40, look((8.0, -150.0, 50.0), (4.0, 0.0, 32.0), lens=18)),
        (b2.f + 16, look((60.0, -300.0, 135.0), (40.0, 0.0, 20.0), lens=18)),
        (b3.f + 14, look((120.0, -470.0, 270.0), (130.0, 0.0, 0.0), lens=18)),
        (s.last, look((135.0, -540.0, 330.0), (150.0, -10.0, 0.0), lens=18)),
    ]))
    pin_at = Vector(PIN_AT)
    pin = big_pin(col, pin_at, length=150.0, head=17.0, lean=(-8.0, 14.0))
    f_hit = s.last - 12
    e2f.visible(pin, f_hit - 14, None)
    seq.keys(pin, "location", [(f_hit - 14, tuple(pin_at + Vector((0, 0, 620.0)))), (f_hit, tuple(pin_at))], linear=True)
    rx, ry = pin.rotation_euler.x, pin.rotation_euler.y
    seq.keys(pin, "rotation_euler", [(f_hit, (rx, ry, 0)), (f_hit + 3, (rx + rad(2.5), ry - rad(1.5), 0)), (f_hit + 7, (rx - rad(1.2), ry + rad(0.8), 0)),
                                     (f_hit + 10, (rx + rad(0.4), ry - rad(0.3), 0)), (f_hit + 12, (rx, ry, 0))])
    LW = dict(col=col, small=1.0, gap=1.2, follow=True, depth=3.0, edge=0.06, thick=0.03, mat=seq.label_mat(1.8))     # over daylight sky and haze: whiter letters; thin, with a light rim (far off a wide lens's axis thick letters show their sides and fill in)
    seq.labels(cam, s.a + 20, said(["THE ROCKET:", "SEVEN ENGINES"], s.text), [s.a + 4, W("seven", s.a) - 6], hide=b1.f - 14, x=0.0, y=0.385, size=0.070, name="rocket", **LW)
    seq.labels(cam, b1.f + 30, said(["THE BUSINESS:", "ONE PAD"], b1.text), [b1.f - 2, W("one", b1.f) - 4], hide=b2.f - 6, x=-0.80, y=0.375, size=0.084, align="LEFT", name="one_pad", **LW)
    seq.labels(cam, b2.f + 20, [b2.text], b2.f - 4, hide=b3.f - 6, x=-0.80, y=0.375, size=0.084, align="LEFT", name="one_te", **LW)
    seq.labels(cam, b3.f + 20, [b3.text], b3.f - 4, hide=None, x=-0.80, y=0.375, size=0.084, align="LEFT", name="one_road", **LW)


PIN_AT = (-34.0, 46.0, 0.0)            # shot 136: where the pin lands, just behind the pad as the last view has it


# ============================================================================= pad_after: shots 141, 151 (showpiece)

DAYLEN = 27                # shot 151: frames a day lasts once the days race past (the shot's last frame falls in an afternoon)
LAPSE_SWEEP = 110.0        # ... degrees the sun travels in a day; it never comes round in front of the lens (that burns the picture white)
SKY_K = 0.0894             # ... the sky's strength falls by this factor (e^-k) for each degree the sun stands above 5:
#                            the set's own two points, AFTER (5 degrees, 0.30) and DAY (27 degrees, 0.042)


def after_pad(scene, hangar_roof=True):
    """The AFTER state as pad_states.build() makes it, without its outlines. Returns the pad dict. As in ch07."""
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24
    pad = P.build_pad("AFTER", te="upright", rocket=False, lightning=False, erector=False, hangar_roof=hangar_roof)
    FX.dressing(pad, night=False)
    P.light_state(scene, "AFTER", pad)
    FX.haze(pad["col"], 0.00011, (0.80, 0.84, 0.95))
    FX.after_smoke(pad)
    FX.bloom(scene)
    return pad


def smoke_parts():
    column = bpy.data.objects["smoke_column"]
    wisps = [bpy.data.objects["smoke_wisp_a"], bpy.data.objects["smoke_wisp_b"]]
    return column, wisps, column.data.materials[0], wisps[0].data.materials[0]


def smoke_climb(a, b):
    """The smoke's torn texture climbs steadily through frames a..b (the meshes stand still). As in ch07."""
    column, wisps, smat, wmat = smoke_parts()
    for m, rate in ((smat, 0.40), (wmat, 0.28)):          # meters a frame
        mp = next(n for n in m.node_tree.nodes if n.type == "MAPPING")
        seq.socket_keys(mp.inputs["Location"], [(a, (0.0, 0.0, 0.0)), (b, (0.0, 0.0, -0.45 * rate * (b - a)))], linear=True)


def driven(col, name, base, parts):
    """An empty at `base` holding a machine's parts (they keep their places): move it to drive the machine."""
    root = e2f.empty(name, tuple(base), col)
    bpy.context.view_layer.update()
    for o in parts:
        seq.reparent(o, root)
    return root


def scene_pad_after(scene):
    import pad as P
    import pad_fx as FX
    pad = after_pad(scene)
    col, M = pad["col"], pad["M"]
    s141, s151 = S(141), S(151)
    b = s151.beats[0]

    # ---- the smoke: thin wisps only, as ch07 left the pad (its shot 92); in the time-lapse they die away
    column, wisps, smat, wmat = smoke_parts()
    column.hide_render = column.hide_viewport = True
    smoke_climb(s141.a, s151.b)
    t0 = W("hardware", s151.a) + 8                         # shot 151: the days start to race when the first sentence is said
    seq.socket_keys(_fac_const(wmat), [(0, 0.17), (s151.a + 12, 0.17), (t0 + 4, 0.0)])
    seq.only(wisps, 0, t0 + 5)

    # ---- shot 141: straight down on the whole burnt pad from high above, turning slowly (as ch07 shot 92)
    s = s141
    #      (the pad sits a little below the middle, the four lines of words above it)
    cam = seq.shot_cam(scene, s, pose((0.0, 70.0, 0.0), 99.0, 14.0, 770.0, lens=35), pose((0.0, 66.0, 0.0), 86.0, 14.0, 705.0, lens=35), clip=PAD_CLIP)
    lines = said(["IF A TEST CAN DESTROY", "THE ONE THING", "YOU CAN'T REPLACE,", "IT ISN'T ONLY A TEST"], s.text)
    seq.labels(cam, s.a + 70, lines, [s.a + 3, W("the", s.a) - 6, W("you", s.a) - 4, W("it", s.a) - 6], hide=s.b, cut=True, x=0.0, y=0.405, size=0.070, small=1.0, gap=1.2, col=col,
               name="replace", **padlab())

    # ---- shot 151: the time-lapse. ONE FIXED CAMERA (it has a single key). First light: the sun climbs from 1.2 to
    #      the state's 5 degrees. From frame t0 (the end of the first sentence) the days race past, DAYLEN frames each:
    #      for two thirds of them the sun climbs and crosses the sky behind the camera, for one third it is dusk;
    #      the cloud layer streams across, and on the ground the wreckage goes, two cranes drive in and the new
    #      lightning tower climbs in fresh primer.
    s = s151
    cam = seq.Cam(scene, "cam_151", lens=35, clip=PAD_CLIP).cut(s.a)
    cam.key(s.a, look(LAPSE_CAM[0], LAPSE_CAM[1], lens=35))
    nt = scene.world.node_tree
    sky = next(n for n in nt.nodes if n.type == "TEX_SKY")
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    s0 = bg.inputs["Strength"].default_value
    e_state, r_state = math.degrees(sky.sun_elevation), math.degrees(sky.sun_rotation)

    def sun(f):                                            # (elevation, rotation) in degrees
        if f <= t0:
            return 1.2 + (e_state - 1.2) * (f - s.a) / float(t0 - s.a), r_state
        t = (f - t0) / float(DAYLEN)
        v = t - int(t)
        if v < 2.0 / 3.0:                                  # the day: the sun crosses behind the camera, from the state's side to the other
            u = v * 1.5
            return e_state + 11.0 * math.sin(math.pi * u) - 4.0 * u, r_state - LAPSE_SWEEP * u
        w = (v - 2.0 / 3.0) * 3.0                          # the night, nine frames: it sinks to the horizon (a deep dusk, not black) and comes back the way it went
        return e_state - 4.0 * (1.0 - w) - 2.5 * math.sin(math.pi * w), r_state - LAPSE_SWEEP * (1.0 - w)

    maps = [(n.inputs["Location"], tuple(n.inputs["Location"].default_value)) for n in nt.nodes if n.type == "MAPPING"]
    e_pts, r_pts, s_pts, drift = [(s.a - 1, rad(e_state))], [(s.a - 1, rad(r_state))], [(s.a - 1, s0)], 0.0
    for f in range(s.a, s.b):
        el, ro = sun(f)
        k = math.exp(-SKY_K * max(0.0, el - e_state))
        e_pts.append((f, rad(el)))
        r_pts.append((f, rad(ro)))
        s_pts.append((f, s0 * k))
        drift += CLOUD_DRIFT[0] if f <= t0 else CLOUD_DRIFT[1]
        for sock, base in maps:
            sock.default_value = (base[0] + drift, base[1] + 0.35 * drift, base[2])
            sock.keyframe_insert("default_value", frame=f)
    seq.keys(sky, "sun_elevation", e_pts, linear=True)
    seq.keys(sky, "sun_rotation", r_pts, linear=True)
    seq.socket_keys(bg.inputs["Strength"], s_pts, linear=True)
    seq.set_linear(nt, None)

    # the wreckage goes (it sinks out of sight over ten frames: nothing pops)
    f = t0 + 2
    for o in [bpy.data.objects["debris"]] + [o for o in bpy.data.objects if o.name.startswith("wreck_bell_")]:
        x, y, z = o.location
        seq.keys(o, "location", [(f, (x, y, z)), (f + 10, (x, y, z - 16.0))])
        seq.only([o], 0, f + 10)
    # two crawler cranes drive in (the set's cranes, pad_fx.rebuild's places for them)
    LX, LY, LH = P.LIGHTNING
    yellow = M["yellow"]
    hook_a = Vector((22.0, 6.0, 34.0))
    FX.crawler_crane(col, M, (64.0, 48.0, 0.0), math.atan2(hook_a.y - 48.0, hook_a.x - 64.0), (hook_a.x, hook_a.y + 1.2, hook_a.z + 50.0), hook_a, "crane_a")
    hook_b = Vector((LX, LY, 86.0))
    FX.crawler_crane(col, M, (LX - 38.0, LY + 44.0, 0.0), math.atan2(-44.0, 38.0), (hook_b.x - 0.8, hook_b.y + 0.8, 137.5), hook_b, "crane_b", mast_h=46.0)
    for name, base, off, f in (("crane_a", (64.0, 48.0, 0.0), LAPSE_FROM[0], t0 + 11), ("crane_b", (LX - 38.0, LY + 44.0, 0.0), LAPSE_FROM[1], t0 + 16)):
        root = driven(col, name + "_drive", base, [bpy.data.objects[name + part] for part in ("_body", "_boom", "_mast", "_lines")])
        seq.slide(root, f, f + 13, off)
    # new steel: the lightning tower goes up again, in primer (pad_fx.rebuild's lattice), from the ground to 75 m
    new_steel = P.mat_steel("new_steel", (0.36, 0.13, 0.07), rough=0.6, metallic=0.2, rust=0.0)

    def tri(z):
        k = 5.5 * (1 - z / LH) + 1.0
        return [Vector((LX + k * math.cos(a), LY + k * math.sin(a), z)) for a in (rad(90), rad(210), rad(330))]

    tower = P.lattice("new_lightning", tri, 0.0, 75.0, 7.5, 0.42, col, new_steel)
    seq.add_reveal(new_steel, "OBJECT", axis="Z", soft=0.5)
    f0, f1 = t0 + 26, s.last - 3                           # it climbs steadily, 75 m in a little over a second
    seq.val_keys(new_steel, "reveal", [(0, -2.0), (f0, -2.0), (f1, 76.0)], linear=True)
    del tower, yellow
    seq.labels(cam, s.a + 20, [s.text], s.a + 4, hide=b.f - 6, x=0.0, y=0.385, size=0.062, col=col, name="took", **padlab())
    seq.labels(cam, b.f + 20, [b.text], b.f - 2, hide=None, x=0.0, y=0.385, size=0.062, col=col, name="rebuilt", **padlab())
    assert s.text == "THE EXPLOSION TOOK HARDWARE" and b.text == "HARDWARE CAN BE REBUILT"


LAPSE_CAM = ((205.0, 300.0, 38.0), (-70.0, 45.0, 56.0))       # shot 151's fixed camera: where it stands, what it looks at
LAPSE_FROM = ((330.0, 120.0, 0.0), (-300.0, 260.0, 0.0))        # ... where the two cranes drive in from (offsets from their places)
CLOUD_DRIFT = (0.0008, 0.004)                                  # ... how far the cloud layer slides each frame: at first light, in the racing days


# ============================================================================= pad_night: shots 149, 150 (showpiece), 156


def pad_night(scene):
    """The NIGHT state of the PAD set, as pad_states.build("NIGHT") dresses it. Returns the pad dict. As in ch06."""
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24          # as pad_states.build (seq.start set 16)
    pad = P.build_pad("NIGHT", te="back")
    FX.dressing(pad, night=True)
    P.light_state(scene, "NIGHT", pad)
    FX.haze(pad["col"], 0.00055, (0.85, 0.9, 1.0))
    FX.night_vapor(pad)
    FX.bloom(scene)
    return pad


def drift_noise(mat, a, b, offset):
    """Let a noise-driven volume drift: slide its (first) Mapping node by `offset` steadily from frame a to b. As in ch06."""
    mp = next(n for n in mat.node_tree.nodes if n.type == "MAPPING")
    sock = mp.inputs["Location"]
    base = tuple(sock.default_value)
    for f, k in ((a, 0.0), (b, 1.0)):
        sock.default_value = tuple(v + k * o for v, o in zip(base, offset))
        sock.keyframe_insert("default_value", frame=f)
    seq.set_linear(mat.node_tree, {a})


def vapor_drift(a, b):
    """The cold vapor drifts downwind (+X) and climbs a little. As in ch06."""
    k = (b - a) / 330.0
    drift_noise(bpy.data.materials["vapor"], a, b, (-13.0 * k, 2.0 * k, -2.5 * k))
    drift_noise(bpy.data.materials["vapor_vent"], a, b, (-17.0 * k, 3.0 * k, -3.0 * k))


BAYS = (137.0, 162.2, 5.6, 11.1, 9)     # the empty parking bays on the road's north edge: x0, x1, y0, y1, how many (ch06 shot 65)
BEACON = (133.5, 17.5, 4.42)            # the amber beacon on the gate post (pad_fx.dressing)
BEAM_W = 9000.0                         # watts of the beam the turning beacon throws (ch06)


def parking_bays(col):
    """White lines and concrete wheel stops for a row of empty parking bays just outside the gate. As in ch06."""
    import pad as P
    x0, x1, y0, y1, n = BAYS
    line = bpy.data.materials.get("line_white") or e2f.mat_plain("line_white", (0.55, 0.55, 0.52), rough=0.6)
    stop = e2f.mat_plain("wheel_stop", (0.34, 0.34, 0.33), rough=0.85)
    g = P.Geo()
    w = (x1 - x0) / n
    for k in range(n + 1):
        g.box((x0 + w * k, (y0 + y1) / 2, 0.062), (0.14, y1 - y0, 0.02), 0)
    for k in range(n):
        g.box((x0 + w * (k + 0.5), y1 - 0.55, 0.13), (1.9, 0.30, 0.17), 1)
    return g.finish("parking_bays", col, [line, stop], smooth=False)


HALL = (980.0, 520.0, 90.0, 60.0, 26.0)  # the processing building, where the set has it: middle (x, y), length, width, height (ch05)
HALL_CUT = 4.5                           # ... the two walls toward the pad are cut down to this
HALL_LIGHT = (6800.0, 9.0)               # ... watts of each of its four ceiling lights, and the glow of its lamp boxes
#                                          (ch05 has 1.7e4 and 22 and sees the hall from outside, from 126 m; from the
#                                          floor inside, where shot 150 is, that burns the walls and the floor white)


def sink_scrub(x0, x1, y0, y1, depth=60.0):
    """Nothing grows inside a building: the set scatters its scrub (one mesh, "scrub") over the whole site, the
    processing building's floor included, which shows only from inside. Push it underground within a rectangle."""
    import numpy as np
    o = bpy.data.objects.get("scrub")
    if o is None:
        return
    me = o.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    inside = (co[:, 0] > x0) & (co[:, 0] < x1) & (co[:, 1] > y0) & (co[:, 1] < y1)
    co[inside, 2] -= depth
    me.vertices.foreach_set("co", co.ravel())
    me.update()


def processing_hall(pad):
    """The processing building with its roof cut away, in place of the set's closed box: the two walls toward the
    pad cut low, the roof kept only as a strip along the two far walls, bare trusses with lamps, and 48 satellites
    on stands in six rows of eight under warm light (generic: a foil box, two folded blue panels, a dish). As in ch05."""
    import pad as P
    import pad_fx as FX
    col = pad["col"]
    skin = roof = None
    for n in ("processing", "processing_roof"):
        o = bpy.data.objects.get(n)
        if o is not None:
            o.hide_render = o.hide_viewport = True
            if o.data.materials:
                skin, roof = (o.data.materials[0], roof) if n == "processing" else (skin, o.data.materials[0])
    cx, cy, L, Wd, H = HALL
    skin = skin or P.mat_siding("hall5_skin", (0.52, 0.53, 0.52))
    roof = roof or skin
    liner = P.mat_siding("hall5_liner", (0.56, 0.57, 0.56), rib=5.0)
    floor = e2f.mat_plain("hall5_floor", (0.36, 0.38, 0.39), rough=0.32)
    steel = P.mat_steel("hall5_steel", (0.36, 0.39, 0.43), rough=0.5, metallic=0.3, rust=0.0)
    cut = e2f.mat_plain("hall5_cut", (0.62, 0.60, 0.56), rough=0.8)
    lamp, _ = e2f.mat_emission("hall5_lamp", (1.0, 0.80, 0.52), HALL_LIGHT[1])
    g = P.Geo()      # 0 skin, 1 liner, 2 floor, 3 steel, 4 cut face, 5 lamp, 6 roof
    x0, x1, y0, y1 = cx - L / 2, cx + L / 2, cy - Wd / 2, cy + Wd / 2
    g.box((cx, cy, 0.15), (L, Wd, 0.3), 2)
    for (c, size, h) in (((cx, y1, 0), (L, 0.5, 0), H), ((x1, cy, 0), (0.5, Wd, 0), H), ((cx, y0, 0), (L, 0.5, 0), HALL_CUT), ((x0, cy, 0), (0.5, Wd, 0), HALL_CUT)):
        along_x = size[0] > size[1]
        inward = (0.0, -0.45 if c[1] > cy else 0.45) if along_x else (-0.45 if c[0] > cx else 0.45, 0.0)
        g.box((c[0], c[1], h / 2), (size[0] + (0.5 if along_x else 0.0), size[1] + (0.0 if along_x else 0.5), h), 0)
        g.box((c[0] + inward[0], c[1] + inward[1], h / 2), (size[0] - (0.9 if along_x else 0.1), size[1] - (0.1 if along_x else 0.9), h - 0.02), 1)
        if h < H:                                          # the cut face on top of a low wall
            g.box((c[0] + inward[0] / 2, c[1] + inward[1] / 2, h + 0.06), (size[0] + (0.5 if along_x else 0.5), size[1] + (0.5 if along_x else 0.5), 0.12), 4)
    for (c, size) in (((cx, y1 - 5.0, H + 0.6), (L + 1.0, 10.0, 1.2)), ((x1 - 5.0, cy - 5.0, H + 0.6), (10.0, Wd - 10.0, 1.2))):       # what is left of the roof
        g.box(c, size, 6)
    for (c, size) in (((cx, y1 - 10.0, H + 0.6), (L + 1.0, 0.16, 1.24)), ((x1 - 10.0, cy - 5.0, H + 0.6), (0.16, Wd - 10.0, 1.24))):   # its cut edge
        g.box(c, size, 4)
    stations = [x0 + 7.5 + 15.0 * i for i in range(6)]
    for x in stations:
        FX.truss(g, x, y0 + 0.6, y1 - 0.6, H - 1.0, 2.8, 3, 10)
        for y in (y0 + 0.9, y1 - 0.9):
            g.beam((x, y, 0.0), (x, y, H - 1.0), 0.7, 3)
        for y in (cy - 21.0, cy - 7.0, cy + 7.0, cy + 21.0):
            g.box((x, y, H - 4.35), (1.7, 1.7, 0.34), 5)
            g.beam((x, y, H - 4.2), (x, y, H - 3.8), 0.12, 3)
    g.finish("hall5", col, [skin, liner, floor, steel, cut, lamp, roof])
    # the satellites
    white = e2f.mat_plain("sat5_white", (0.72, 0.73, 0.74), rough=0.45)
    foil = e2f.mat_plain("sat5_foil", (0.80, 0.56, 0.16), rough=0.34, metallic=0.9)
    panel = e2f.mat_plain("sat5_panel", (0.012, 0.022, 0.085), rough=0.25, metallic=0.3)
    s = P.Geo()      # 0 white, 1 foil, 2 panel, 3 steel
    n = 0
    for j in range(6):
        for i in range(8):
            x, y = cx - 33.25 + 9.5 * i, cy - 21.0 + 8.4 * j
            s.box((x, y, 0.62), (3.4, 3.4, 0.24), 0)
            for dx in (-1.4, 1.4):
                for dy in (-1.4, 1.4):
                    s.beam((x + dx, y + dy, 0.3), (x + dx, y + dy, 0.62), 0.22, 3)
            s.box((x, y, 2.3), (2.2, 2.0, 3.1), 1)
            for dy in (-1.12, 1.12):
                s.box((x, y + dy, 2.35), (2.3, 0.10, 2.9), 2)
            s.tube((x, y, 3.85), (x, y, 4.45), 0.22, 0, 16, r2=0.95)
            s.tube((x, y, 4.2), (x, y, 4.8), 0.05, 3, 6)
            n += 1
    assert n == 48
    s.finish("satellites", col, [white, foil, panel, steel], smooth=True)
    for k, (dx, dy) in enumerate(((-22.0, -14.0), (22.0, -14.0), (-22.0, 14.0), (22.0, 14.0))):
        e2f.area_light(f"hall5_light_{k}", (cx + dx, cy + dy, H - 4.8), (cx + dx, cy + dy, 0.0), (38.0, 24.0), HALL_LIGHT[0], (1.0, 0.80, 0.56), col)


END_FLOOD = 4              # shot 156: which of the set's floodlights stays on (the one on the camera's side of the pad)
END_REST = 150             # ... frames after the shot's start at which the camera has come to rest (2953 local; the brief allows 2960)


def scene_pad_night(scene):
    import pad as P
    pad = pad_night(scene)
    col = pad["col"]
    s149, s150, s156 = S(149), S(150), S(156)
    vapor_drift(s149.a, s150.b)

    # ---- shot 149: outside the closed gate again, from the side ch06's shot 65 saw it: the empty parking bays, the
    #      amber beacon on the gate post turning, the pad behind. The camera comes in low on the gate.
    s = s149
    bays = parking_bays(col)
    seq.only([bays], s.a, s.b)
    bx, by, bz = BEACON
    piv = e2f.empty("beacon_turn", BEACON, col)
    beam = P.spot("beacon_beam", BEACON, (bx + 10.0, by, bz - 1.6), BEAM_W, angle=46, blend=0.7, color=(1.0, 0.45, 0.05), col=col, radius=0.15)
    seq.reparent(beam, piv)
    RATE = 8.0                                             # degrees a frame: one turn in a second and a half
    seq.spin(piv, [(s.a, RATE), (s.b, RATE)])
    seq.keys(beam.data, "energy", [(s.a - 1, 0.0), (s.a, BEAM_W), (s.b - 1, BEAM_W), (s.b, 0.0)], linear=True)
    c0, c1 = (157.0, -7.0, 3.0), (147.5, -3.9, 2.1)
    cam = seq.shot_cam(scene, s, look(c0, (132.0, 6.0, 2.0), lens=24), look(c1, (130.5, 6.8, 3.1), lens=24), clip=PAD_CLIP)
    em = next(n for n in bpy.data.materials["beacon_amber"].node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
    base = em.default_value
    to_cam = math.degrees(math.atan2(c0[1] - by, c0[0] - bx))
    pts = [(s.a - 1, base)]
    for f in range(s.a, s.b):                              # the beacon's lens flares each time the beam comes round to the camera
        d = rad(RATE * (f - s.a) - to_cam)
        pts.append((f, base * (0.5 + 7.0 * max(0.0, math.cos(d)) ** 8)))
    seq.socket_keys(em, pts + [(s.b, base)], linear=True)
    lines = said(["NOBODY WAS", "NEAR THE PAD"], s.text)
    seq.labels(cam, s.a + 40, lines, [W("nobody", s.a) - 8, W("near", s.a) - 6], hide=s.b, cut=True, x=0.40, y=0.38, size=0.064, small=1.0, near=0.90, col=col, name="nobody",
               thick=0.06, follow=True, mat=seq.label_mat(0.9))

    # ---- shot 150: inside the processing building (ch05's hall, a kilometer from the pad): from the end of the
    #      middle aisle, between the rows, then rising and drawing back to the hall's corner until all 48 are in view
    s = s150
    b = s.beats[0]
    processing_hall(pad)
    cx, cy = HALL[0], HALL[1]
    sink_scrub(cx - HALL[2] / 2 - 0.6, cx + HALL[2] / 2 + 0.6, cy - HALL[3] / 2 - 0.6, cy + HALL[3] / 2 + 0.6)
    cam = seq.Cam(scene, "cam_150", lens=20, clip=PAD_CLIP).cut(s.a)
    cam.path(unwound([
        (s.a, look((cx - 43.0, cy + 0.2, 2.3), (cx + 10.0, cy + 0.4, 2.5), lens=20)),
        (s.a + 84, look((cx - 38.8, cy + 0.3, 2.8), (cx + 12.0, cy + 0.6, 2.4), lens=20)),
        (b.f + 12, look((cx - 41.5, cy - 12.0, 9.0), (cx + 2.0, cy + 1.0, 2.0), lens=20)),
        (s.last, look((cx - 43.0, cy - 27.0, 16.5), (cx - 2.0, cy + 1.5, 1.5), lens=20)),
    ]))
    ta, tb = s.text.split(" · ")
    assert (ta, tb) == ("48 SATELLITES", "SAFE IN ANOTHER BUILDING") and b.text == "THE CARGO DOESN'T RIDE ALONG FOR THE TEST"
    ink = bpy.data.materials.get("label_ink") or e2f.mat_plain("label_ink", HALL_INK, rough=0.9)
    LW = dict(depth=4.0, col=col, follow=True, mat=ink)     # the hall is pale and bright all over: the letters are dark here
    seq.labels(cam, s.a + 40, [ta, tb], [W("forty-eight", s.a) - 4, W("safe", s.a) - 6], hide=b.f - 10, x=0.0, y=0.270, size=0.076, small=0.80, name="safe", **LW)     # on the pale far wall, under the dark roof
    two = said(["THE CARGO DOESN'T RIDE ALONG", "FOR THE TEST"], b.text)
    seq.labels(cam, b.f + 40, two, [b.f - 4, W("for", b.f) - 4], hide=s.b, cut=True, x=0.0, y=0.300, size=0.066, small=1.0, gap=1.2, name="cargo", **LW)     # on the plain far wall, under the lamps

    # ---- shot 156, the end card: the pad at night, empty (no rocket, no vapor), one floodlight left on. The camera
    #      settles and stands still from frame s.a + END_REST; the words sit at the top left, and the middle and the
    #      right of the picture stay dark for the end screen.
    s = s156
    seq.only([pad["rocket"]] + [bpy.data.objects[n] for n in ("vapor_low", "vapor_vent_a", "vapor_vent_b", "vapor_vent_c")], 0, s.a)
    off = [f"flood_{i}" for i in range(len(pad["floods"])) if i != END_FLOOD] + ["tower_light", "deck_fill", "bell_fill"]
    off += [o.name for o in bpy.data.objects if o.type == "LIGHT" and (o.name.startswith("lamp_") or o.name.startswith("beacon_")) and o.name != "beacon_beam"]
    for name in off:
        li = bpy.data.objects[name].data
        seq.step(li, "energy", s.a, li.energy, li.energy * (END_DIM if name.startswith(("lamp_", "beacon_")) else 0.0))
    fx, fy, _ = pad["floods"][END_FLOOD]                   # the lamp heads of the five that are off go dark with them
    heads_off = seq.split_mesh(bpy.data.objects["flood_heads"], lambda c: math.hypot(c.x - fx, c.y - fy) > 8.0, "flood_heads_off")
    seq.only([heads_off], 0, s.a)
    cam = seq.Cam(scene, "cam_156", lens=28, clip=PAD_CLIP).cut(s.a)
    cam.path([(s.a, look(END_CAM[0], END_CAM[1], lens=28)), (s.a + END_REST, look(END_CAM[2], END_CAM[3], lens=28))])
    lines = s.text.split(" · ")
    assert lines == ["NEW GLENN", "2026", "THANKS FOR WATCHING"]
    seq.labels(cam, s.a + END_REST, lines, [s.a + 4, W("2026", s.a) - 4, W("thanks", s.a) - 6], hide=None, x=-0.80, y=0.385, size=0.074, small=0.66, gap=1.35, align="LEFT", col=col,
               name="thanks", thick=0.06, follow=True, mat=seq.label_mat(0.9))


HALL_INK = (0.006, 0.006, 0.008)       # shot 150: the letters' color in the bright hall (dark: white letters do not read there)
END_DIM = 0.2              # shot 156: what is left of the small work lamps and aviation lights
END_CAM = ((-52.0, 560.0, 12.0), (-184.0, 0.0, 104.0), (-62.0, 525.0, 8.0), (-192.0, 0.0, 100.0))      # shot 156: from (camera, target) to (camera, target)


# ============================================================================= pad_hangar: shot 152

VALVE_W = (600.0, 2600.0)  # shot 152: watts of the small lamp on the valve, before and after the last beat


def valve_stand(col, ep, M, at, height=1.30, name="valve_stand"):
    """The generic valve of the engine set (ep.build_valve, whole, as ch09's shots 121-122 have it on the bench) on a
    slim steel stand on the hall floor, seen side-on by a camera that looks along +X, with a small plain green paper
    tag hanging from it. Returns the valve's middle."""
    steel = e2f.mat_metal(name + "_steel", (0.30, 0.30, 0.31), rough=0.36, aniso=0.0)
    prof = [(0.0, 0.0), (0.0, 0.36), (0.035, 0.36), (0.07, 0.075), (height - 0.07, 0.075), (height - 0.035, 0.27), (height, 0.27), (height, 0.0)]
    upright(e2f.lathe(name + "_post", prof, 48, col, [steel]), at)
    V = Vector(at) + Vector((0.0, 0.0, height + 0.19))
    v = ep.build_valve("valve_fix", col, M, tuple(V))
    v["root"].rotation_euler = (0.0, 0.0, rad(-90.0))      # the side the bench camera of ch09 saw now faces -X
    ep.paper_tag("fix_tag", [], col, (V.x - 0.20, V.y - 0.33, V.z - 0.07), yaw=180.0, tilt=(0, 4.0), w=0.17, h=0.10, paper=(0.05, 0.36, 0.10), string_to=(0.0, 0.03, 0.10))
    return V


def scene_pad_hangar(scene):
    import engine as eng
    import engine_parts as ep
    import pad as P
    import pad_fx as FX
    s = S(152)
    b1, b2 = s.beats
    scene.cycles.volume_bounces = 0                        # as ch09's shot 128: the pad at dusk with the hall's roof cut away,
    scene.cycles.transparent_max_bounces = 24              # the hall fitted out, the roof and walls put back for this shot's frames
    pad = P.build_pad("DUSK", te="back", hangar_roof=False, vegetation=False)
    col = pad["col"]
    FX.dressing(pad, night=False)
    P.sky(scene, 1.0, 255, 0.22, clouds=1.0, cover=0.5, cloud_lit=(0.9, 0.42, 0.24), cloud_dark=(0.16, 0.14, 0.20))
    P.practicals(pad, 0.6)
    FX.haze(col, 0.00007, (0.75, 0.84, 1.0))
    FX.hangar_inside(pad, lid_frames=range(s.a, s.b))
    FX.bloom(scene)
    HX = P.HANGAR_X

    # ---- the valve on its stand, on the floor in front of the camera's path, a small lamp on it
    V = valve_stand(col, ep, eng.materials(), (HX + 12.8, 2.92, 0.41), height=1.15)     # left of the words, its top below them
    lamp = P.spot("valve_lamp", (V.x - 2.6, V.y + 1.5, V.z + 2.4), tuple(V), VALVE_W[0], angle=16, blend=0.7, color=(1.0, 0.93, 0.84), col=col, radius=0.10)
    seq.keys(lamp.data, "energy", [(s.a, VALVE_W[0]), (b2.f - 10, VALVE_W[0]), (b2.f + 14, VALVE_W[1])])

    # ---- one slow move up the hall's aisle (it starts where ch09's shot 128 started), coming down to the valve
    cam = seq.Cam(scene, "cam_152", lens=30, clip=PAD_CLIP).cut(s.a)
    cam.path([
        (s.a, look((HX + 5.0, 1.9, 2.4), (HX + 70.0, -4.0, 6.0), lens=30)),
        (b1.f, look((HX + 7.4, 2.5, 2.3), (HX + 70.0, -7.0, 5.6), lens=30)),
        (b2.f + 24, look((HX + 10.4, 2.55, 2.0), (HX + 70.0, -9.0, 4.6), lens=30)),
        (s.last, look((HX + 10.75, 2.6, 1.98), (HX + 70.0, -9.4, 4.5), lens=30)),
    ])
    assert s.text == "VERY LIKELY TO FLY AGAIN" and b1.text == "BY THE TIME YOU WATCH THIS: MAYBE IT ALREADY HAS" and b2.text == "THE VALVE HAS A FIX"
    LW = dict(depth=3.0, col=col, follow=True, edge=0.08, mat=seq.label_mat(1.6))
    seq.labels(cam, s.a + 40, [s.text], W("very", s.a) - 6, hide=b1.f - 6, x=-0.02, y=0.232, size=0.078, name="again", **LW)
    two = said(["BY THE TIME YOU WATCH THIS:", "MAYBE IT ALREADY HAS"], b1.text)
    seq.labels(cam, b1.f + 40, two, [b1.f - 2, W("it", b1.f) - 4], hide=b2.f - 6, x=-0.02, y=0.262, size=0.070, small=1.0, gap=1.2, name="already", **LW)
    seq.labels(cam, b2.f + 40, [b2.text], b2.f - 2, hide=None, x=-0.02, y=0.232, size=0.078, name="fix", **LW)


# ============================================================================= the scenes

SCENES = [
    seq.Scene("desk_diag", (133, 134), scene_desk_diag, "DESK"),
    seq.Scene("table_coast", (135, 153), scene_table_coast, "TABLE"),
    seq.Scene("pad_day", (136,), scene_pad_day, "PAD"),
    seq.Scene("table_two", (137,), scene_table_two, "TABLE"),
    seq.Scene("table_desert", (138, 139), scene_table_desert, "TABLE"),
    seq.Scene("table_burn", (140,), scene_table_burn, "TABLE"),
    seq.Scene("pad_after", (141, 151), scene_pad_after, "PAD"),
    seq.Scene("desk_trays", (142, 143), scene_desk_trays, "DESK"),
    seq.Scene("desk_sheets", (144, 148), scene_desk_sheets, "DESK"),
    seq.Scene("desk_planner", (145, 146), scene_desk_planner, "DESK"),
    seq.Scene("desk_dec", (147,), scene_desk_dec, "DESK"),
    seq.Scene("pad_night", (149, 150, 156), scene_pad_night, "PAD"),
    seq.Scene("pad_hangar", (152,), scene_pad_hangar, "PAD"),
    seq.Scene("black", (154, 155), scene_black, "BLACK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
