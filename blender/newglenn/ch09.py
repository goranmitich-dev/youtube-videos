"""New Glenn (video 18), chapter 9 "What we still don't know": shots 120-132, video frames 17236-18936 (1,701 frames).

Frames here are chapter-local (0 = video frame 17236; see seq.py). Eight scenes, one .blend each:
  desk_heading    DESK, a clean sheet; a pen writes the heading                     shot 120
  eng_valve       ENGINE, the valve on the bench, the amber tag, the green pin      shots 121, 122
  eng_cluster     ENGINE, the seven bells, the amber ring moving between them       shot 123
  table_dominoes  TABLE, the dominoes from the tiny valve to the rocket model       shot 124
  desk_case       DESK, the case folder, the empty tray, the quote cards            shots 125, 126, 127
  pad_hangar      PAD HANGAR, inside the hall, from the floor                       shot 128
  desk_end        DESK, the report's last page, the checklist, the stamped letter   shots 129, 130, 132
  table_rocket    TABLE, the big model: the checklist high up, the bells amber      shot 131

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/ch09.py -- --list
  bash blender/newglenn/previs.sh ch09 --stills        # half-size stills at every shot's key frames
  bash blender/newglenn/previs.sh ch09 --jobs 3        # build all, render all at previs quality, encode ch09.mp4
  bash blender/newglenn/previs.sh ch09 --shot 124      # rebuild that shot's scene and render the shot again

On-screen words are the storyboard's `text` fields, word for word (" · " starts a new line or label). On the DESK they
are printed or written on paper props; in the ENGINE room, on the TABLE (dark ink: the model room is bright) and on the PAD they are 3D letters, except
in shot 122, where the amber tag and the green pin's paper flag carry them. The corner line the visuals of shots
125 and 126 name rides small in the top right corner, as chapter 8 sets it. Nothing here says why the valve failed,
which engine it was or how the failure spread: the unknowns are an amber tag, a ring that never settles, blank
dominoes and an empty line. The valve is the engine set's own generic valve (engine_parts.build_valve), as in
chapter 8. Props that come back from earlier chapters keep their own lettering (the POST-MORTEM folder of shot 8,
the May 22 letter of shot 29, the photo print of shot 7).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(9)
S = CH.shot
W = CH.W
rad = math.radians

DECEMBER = dict(month="DECEMBER", year=2026, pins=(), rings=(31,))      # the wall calendar at the end of the year
CORNER = "AS OF DECEMBER 31, 2026"                                      # the corner line the visuals of shots 125 and 126 name


# ============================================================================= helpers (candidates for seq.py)


def look(cam_at, target, lens=None, fstop=None):
    """A pose from where the camera stands and what it looks at (seq.pose takes orbit numbers). As in ch03."""
    dx, dy = cam_at[0] - target[0], cam_at[1] - target[1]
    return pose(target, math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam_at[2] - target[2], lens=lens, fstop=fstop)


def draw_on(obj, a, b):
    """A pen line (a curve with a bevel: dp.tube, dp.tick_mark, dp.ring_mark) draws itself from its first point to
    its last in frames a..b; it is hidden before a. As in ch03."""
    obj.hide_render = obj.hide_viewport = False
    e2f.visible(obj, a, None)
    seq.keys(obj.data, "bevel_factor_end", [(a, 0.0), (b, 1.0)])


def wipe_on(objs, a, b, suffix, soft=0.004):
    """Ink that appears from left to right in frames a..b (a stamp pressed on, a line written): the objects get one
    shared copy of their material with a reveal wipe along their own X. They must share an origin. As in ch03, but
    measured in the objects' own coordinates (ch03's adds the object's location, which is only right at x = 0)."""
    bpy.context.view_layer.update()
    xs = [v[0] for o in objs for v in o.bound_box]
    mat = seq.add_reveal(seq.own_material(objs[0], suffix), "OBJECT", soft=soft)
    for o in objs[1:]:
        o.data.materials[0] = mat
    x0, x1 = min(xs) - 2 * soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)
    return mat


def curly(text):
    """Typographic quotation marks for words the storyboard types with straight ones (as the desk set's quote cards)."""
    out, opening = [], True
    for c in text:
        if c == '"':
            out.append("\u201c" if opening else "\u201d")
            opening = not opening
        else:
            out.append(c)
    return "".join(out)


LABEL_INK = (0.006, 0.006, 0.008)     # letters over the bright model-table room (white letters do not read on its light wall)
HOW_INK = (0.62, 0.20, 0.0)           # shot 124: the amber of the unknowns, deep enough to read on the light wall


def table_ink(col, color=LABEL_INK, name="label_ink"):
    """Options for seq.labels on the model table: the room is light and bright all over, so the letters are dark,
    matte ink with no rim (chapter 10's recipe for its bright hall)."""
    return dict(col=col, mat=bpy.data.materials.get(name) or e2f.mat_plain(name, color, rough=0.9))


def focus_rider(cam, a, b, name, step=2):
    """An empty on the camera whose scale is the camera's focus distance (to its target), keyed through frames
    a..b-1. Anything parented to it at depth 1 (local z = -1) keeps its place and size in the picture and stays
    exactly in focus while the camera pushes in or pulls back: seq.labels(..., depth=1.0, follow=True) letters, or a
    corner chip. (Letters that ride at a fixed depth go soft when the focus distance changes.) The lens must not
    change while they are up."""
    r = e2f.empty(name, (0, 0, 0), None)
    r.parent = cam.rig.cam
    pts = []
    for f in sorted(set(list(range(a, b, step)) + [b - 1])):
        m, _ = cam.view(f)
        d = (cam.rig.pivot.matrix_world.translation - m.translation).length
        pts.append((f, (d, d, d)))
    seq.keys(r, "scale", pts, linear=True)
    return r


def ride(objs, rider):
    """Hand seq.labels(..., depth=1.0, follow=True) letters over to a focus_rider."""
    for o in objs:
        o.parent = rider
    return objs


def corner_line(dp, rider, text, lens, shift=0.0, right=True, x=0.845, y=0.436, size=0.040, name="corner"):
    """The small corner line a visual names (a date, a caveat): dark letters in a top corner of the picture, as
    chapter 8 sets them, but riding on a focus_rider, so they stay sharp while the camera pushes in. x, y: the end
    of the baseline, in frame heights from the middle; size: letter size in frame heights; shift: the camera's
    lens shift (it moves the whole picture, so the line is set against it)."""
    fh = seq.SENSOR_H / lens                                # the frame's height at depth 1
    ink = bpy.data.materials.get("corner_ink") or e2f.mat_plain("corner_ink", (0.012, 0.012, 0.014), rough=0.8)
    root = dp.emp(name, rider, ((x if right else -x) * fh, (y + shift * 16.0 / 9.0) * fh, -1.0))
    t = dp.ink_text(name + "_text", text, size * fh, root, 0.0, 0.0, 0.0, ink, align="RIGHT" if right else "LEFT", spacing=1.04)
    t.visible_shadow = False
    return root


def word_card(dp, lines, size, pad=0.011, paper="card", line=1.24, material=None, font="bold", name="card"):
    """A card as large as its words need: `lines` in bold type, centered. Returns the prop (p["text"], p["size"])."""
    p = dp.P(root=dp.emp(name))
    t = dp.ink_text(name + "_text", "\n".join(lines), size, p.root, 0.0, 0.0, dp.T_CARD + dp.Z_INK, material, font=font, line=line)
    x0, x1, y0, y1 = dp.text_box(t)
    t.location = (-(x0 + x1) / 2, -(y0 + y1) / 2, dp.T_CARD + dp.Z_INK)
    w, h = (x1 - x0) + 2 * pad, (y1 - y0) + 2 * pad
    p["card"] = dp.slab(name + "_card", w, h, dp.T_CARD, dp.mat(paper), p.root)
    p["text"], p["size"] = t, (w, h)
    return p


def twine(name, pts, r, col, mat):
    """A thin string through the points (a smooth curve)."""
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
    """Stand an e2f.lathe part (made along X) on end at a point."""
    obj.rotation_euler = (0, -math.pi / 2, 0)
    obj.location = at
    return obj


# ============================================================================= desk_heading: shot 120


def scene_desk_heading(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=DECEMBER, dressing="back", mug_at=(-0.06, 0.13))
    z = D["top"]
    s = S(120)
    b = s.beats[0]
    assert s.text == "" and b.text == "WHAT WE DON'T KNOW"

    # ---- a clean sheet under the lamp's light bar; the only writing is the heading the pen writes at the beat
    w, h = dp.LETTER
    PX, PY = -0.335, -0.105
    page = dp.P(root=dp.emp("clean_sheet"))
    dp.slab("clean_sheet_paper", w, h, dp.T_SHEET, dp.mat("paper"), page.root)
    page.at(PX, PY, z + 0.0004, turn=2.0)
    hx, hy = -w / 2 + 0.020, h / 2 - 0.066                 # the heading's left end and baseline, on the sheet
    head = dp.ink_text("heading", b.text, 0.0240, page.root, hx, hy, dp.T_SHEET + dp.Z_PEN, dp.mat("ink_blue"), align="LEFT", font="italic")
    wd = dp.fit_width(head, w - 0.040)
    cap = head.data.size * 0.72
    f0, f1 = b.f, W("know", b.f) + 5                       # the pen writes while the words are spoken
    wipe_on([head], f0, f1, "heading", soft=0.003)

    # ---- the pen: it lies beside the sheet, comes over by itself, writes, and lies down under the heading
    pen = dp.pen("pen_writer")
    hold = dp.emp("pen_hold", page.root)                   # the pen's tip is this empty's origin
    pen.root.parent = hold
    pen.root.location = (-0.072, 0.0, -0.0048)
    R = 0.0048                                             # the barrel's radius: a lying pen's axis is this far up
    lying, writing = (0.0, 0.0, rad(98.0)), (0.0, rad(46.0), rad(138.0))
    rest = (w / 2 + 0.040, hy + 0.030, R)
    paper = dp.T_SHEET + 0.0008
    f_go = f0 - 36
    after = (hx + wd + 0.020, hy - 0.022, R + dp.T_SHEET)
    seq.keys(hold, "location", [(s.a, rest), (f_go, rest), (f0 - 8, (hx - 0.004, hy + 0.5 * cap, 0.014)), (f0, (hx, hy + 0.35 * cap, paper))])
    n = f1 - f0
    strokes = []
    for k in range(0, n + 1, 2):
        u = k / n
        strokes.append((f0 + k, (hx + wd * u, hy + cap * (0.38 + 0.30 * math.sin(k * 2.3)), paper)))
    seq.keys(hold, "location", strokes, linear=True)
    seq.keys(hold, "location", [(f1 + 5, (hx + wd + 0.014, hy + 0.5 * cap, 0.016)), (s.last - 1, after)])
    seq.keys(hold, "rotation_euler", [(s.a, lying), (f_go, lying), (f0 - 8, writing), (f1 + 3, writing), (s.last - 1, (0.0, 0.0, rad(168.0)))])

    # ---- the camera: the whole sheet, then in to the heading as it is written
    cam = seq.Cam(scene, "cam_120", lens=50, fstop=8.0, clip=(0.03, 60.0), shift=-0.045).cut(s.a)
    wide = pose((PX + 0.020, PY + 0.010, z), 91, 0.40, 0.53, lens=50, fstop=8.0)
    near = pose((PX + 0.006, PY + 0.066, z), 93, 0.262, 0.345, lens=50, fstop=8.0)
    cam.path([
        (s.a, wide),
        (f_go, seq.nudge(wide, push=0.05)),
        (f0 + 14, near),
        (s.last, seq.nudge(near, push=0.04, orbit=-1.5)),
    ])


# ============================================================================= eng_valve: shots 121, 122

ROOM_DIM = 0.15        # the room lamps in the valve shots: the bench lamp is the one light


def tag_stand(col, ep, lines, at, height, w, h, size, name="tag_stand"):
    """A big amber paper tag clipped to a slim steel stand on the bench; it turns on the stand's rod. The tag's
    printed side faces the turning empty's +X; its back is blank. Returns (the empty to turn, the top of the rod)."""
    steel = e2f.mat_metal(name + "_steel", (0.30, 0.30, 0.31), rough=0.36, aniso=0.0)
    upright(e2f.lathe(name + "_foot", [(0.0, 0.0), (0.0, 0.060), (0.010, 0.060), (0.015, 0.048), (0.015, 0.0)], 48, col, [steel]), at)
    upright(e2f.lathe(name + "_rod", [(0.012, 0.0), (0.012, 0.0045), (height + 0.014, 0.0045), (height + 0.014, 0.0)], 16, col, [steel]), at)
    turn = e2f.empty(name + "_turn", at, col)
    pitch = size * 1.40
    first = 0.036 + size * 0.72
    ink = (0.05, 0.012, 0.0)
    ep.paper_tag(name + "_tag", [(ln, size, first + pitch * i, ink) for i, ln in enumerate(lines)], col, (0.0060, 0.0, height), yaw=0.0, tilt=(0, 0), w=w, h=h,
                 paper=(0.72, 0.36, 0.02), parent=turn)
    clip = e2f.box(name + "_clip", (0.016, 0.034, 0.016), (0.0025, 0.0, height - 0.006), col, steel, bevel=0.002)
    clip.parent = turn
    return turn, Vector(at) + Vector((0, 0, height + 0.014))


def big_pin(col, at, color, lean=(5.0, -7.0), length=0.17, head=0.027, name="pin"):
    """A map pin for the bench: a ball head on a steel needle pushed into the mat. Returns the root."""
    root = e2f.empty(name, at, col)
    root.rotation_euler = (rad(lean[0]), rad(lean[1]), 0.0)
    steel = e2f.mat_metal(name + "_steel", (0.50, 0.50, 0.52), rough=0.25, aniso=0.0)
    needle = e2f.lathe(name + "_needle", [(-0.012, 0.0), (-0.012, 0.0032), (length, 0.0032), (length, 0.0)], 12, col, [steel])
    n = 14
    prof = [(length + head - head * math.cos(math.pi * k / n), head * math.sin(math.pi * k / n)) for k in range(n + 1)]
    prof[0], prof[-1] = (prof[0][0], 0.0), (prof[-1][0], 0.0)
    ball = e2f.lathe(name + "_head", prof, 32, col, [e2f.mat_plain(name + "_paint", color, rough=0.22, **{"Coat Weight": 0.6})])
    for o in (needle, ball):
        o.rotation_euler = (0, -math.pi / 2, 0)
        o.parent = root
    return root


def pin_flag(col, ep, at, color, lines, az, height=0.50, w=0.25, size=0.036, last_ink=None, name="pin"):
    """A tall pin with a ball head standing in the bench mat, and under its head a paper flag with `lines`, turned to
    face a camera at orbit azimuth `az`. last_ink: another ink for the last line. Returns the pin's root."""
    root = big_pin(col, at, color, lean=(0.0, 0.0), length=height, name=name)
    pitch = size * 1.38
    first = 0.034 + size * 0.72
    h = first + pitch * (len(lines) - 1) + 0.030
    ink = (0.030, 0.030, 0.035)
    rows = [(ln, size, first + pitch * i, last_ink if (last_ink and i == len(lines) - 1) else ink) for i, ln in enumerate(lines)]
    a = rad(-az)
    ep.paper_tag(name + "_flag", rows, col, (0.0065 * math.cos(a), 0.0065 * math.sin(a), height - 0.012), yaw=-az, tilt=(0, 0), w=w, h=h, paper=(0.74, 0.70, 0.60), parent=root)
    return root


def scene_eng_valve(scene):
    import engine as eng
    import engine_parts as ep
    col = e2f.collection("engine_set")
    M = eng.materials()
    eng.build_room(col, M, old_engines=False, chain_glow=None)          # as engine.build_set("VALVE"): the room, the stand and
    eng.light_room(col, "VALVE")                                        # engine behind, the bench, the valve on it
    ep.build_bench(col, M, eng.BENCH)
    eng.build_stand(col, M)
    eng.build_engine(col, M)
    bt = Vector((eng.BENCH[0], eng.BENCH[1], eng.BENCH_TOP))
    V = bt + Vector((0, 0, 0.19))                                       # the valve's middle, where the set stands it
    ep.build_valve("valve_whole", col, M, V)
    e2f.area_light("bench_key", (bt.x + 1.9, bt.y - 2.6, 2.7), (bt.x, bt.y, bt.z + 0.4), (1.6, 1.6), 130, (1.0, 0.95, 0.88), col)
    for name in ("key", "rim", "front_fill", "wall_wash", "wall_wash_left", "old_row"):      # "under one lamp": the room goes dim
        bpy.data.objects[name].data.energy *= ROOM_DIM
    s1, s2 = S(121), S(122)
    beat = s2.beats[0]

    # ---- the amber tag: on a slim stand beside the valve's left end, wired to the valve; its blank back is to the
    #      camera until the beat of shot 122, when it turns to face it. Its words are the beat's.
    lines = ["WHAT THE VALVE", "DID, AND WHY:", "NOT SAID"]
    assert " ".join(lines) == beat.text
    at = (V.x - 0.56, V.y - 0.26, bt.z)
    turn, top = tag_stand(col, ep, lines, at, 0.54, 0.40, 0.245, 0.050)
    tie = Vector(at) + Vector((0.0, 0.0, 0.20))                         # the wire is tied to the rod under the tag, so the tag turns clear of it
    bolt = V + Vector((-0.312, -0.115, 0.115))                          # a bolt on the rim of the left flange
    mid = (tie + bolt) / 2 + Vector((0, 0, -0.03))
    twine("tag_wire", [tuple(tie), tuple(mid), tuple(bolt)], 0.0014, col, e2f.mat_plain("tag_twine", (0.30, 0.24, 0.16), rough=0.9))
    AZ2 = 97.0                                                          # shot 122's camera, when the tag faces it
    face = -AZ2
    back = face + 152.0
    f = beat.f
    seq.keys(turn, "rotation_euler", [(0, (0, 0, rad(back))), (f - 2, (0, 0, rad(back))), (f + 17, (0, 0, rad(face - 7.0))), (f + 29, (0, 0, rad(face + 2.5))),
                                      (f + 40, (0, 0, rad(face)))])

    # ---- shot 121: the valve whole, under the bench lamp; the words stand over the dark room at the top left
    s = s1
    T = (V.x - 0.13, V.y, V.z + 0.15)
    cam = seq.shot_cam(scene, s, pose(T, 104, 2.75, 0.48, lens=50, fstop=2.8), pose(T, 101, 2.52, 0.44))
    words = ["WHY THE VALVE", "FAILED"]
    assert " ".join(words) == s.text
    seq.labels(cam, s.a + 34, words, [s.a + 4, W("failed", s.a) - 12], hide=s.b, cut=True, x=-0.345, y=0.360, size=0.066, small=1.0, gap=1.15, near=0.0, col=col,
               name="why_failed", edge=0.05, mat=seq.label_mat(0.9))

    # ---- shot 122: the same valve, closer; on the other side from the amber tag a green pin stands in the bench,
    #      and the paper flag under its head carries the shot's words
    s = s2
    said = ["WHERE IT", "STARTED:", "SAID"]
    assert " ".join(said) == s.text
    pin = pin_flag(col, ep, (V.x + 0.41, V.y - 0.26, bt.z), (0.02, 0.36, 0.07), said, AZ2, w=0.28, size=0.044, last_ink=(0.010, 0.20, 0.045), name="green_pin")
    seq.only([pin], s.a, s.b)
    cam = seq.Cam(scene, "cam_122", lens=50, fstop=4.0).cut(s.a)
    a_ = pose((V.x - 0.12, V.y - 0.08, V.z + 0.15), 101, 2.30, 0.34, lens=50, fstop=4.0)
    b_ = pose((V.x - 0.12, V.y - 0.10, V.z + 0.15), AZ2, 2.10, 0.30, lens=50, fstop=4.0)
    cam.path([
        (s.a, a_),
        (f - 6, seq.nudge(a_, push=0.04, orbit=-1.5)),
        (f + 34, b_),
        (s.last, seq.nudge(b_, push=0.03, orbit=-1.0)),
    ])


# ============================================================================= eng_cluster: shot 123


def scene_eng_cluster(scene):
    import engine as eng
    made = eng.build_set("CLUSTER_DARK")                   # chapter 8's cluster: the seven bells dark, one amber ring
    cl = made["cluster"]
    s = S(123)
    ring, lamp = cl["ring"], cl["lights"][-1]
    bells = cl["bells"]
    HOME = 2                                               # the bell the set builds the ring at
    order = [2, 5, 0, 3, 6, 1, 4, 0, 2, 6, 3, 1, 5, 4]     # round and round, never twice on one bell, and it is on the move at both cuts
    step = 11
    r0, l0 = Vector(ring.location), Vector(lamp.location)
    pts_r, pts_l = [], []
    f, i = s.a - 16, 0
    while f <= s.last + 2 * step:
        d = bells[order[i % len(order)]] - bells[HOME]
        pts_r.append((f, tuple(r0 + d)))
        pts_l.append((f, tuple(l0 + d)))
        f += step
        i += 1
    seq.keys(ring, "location", pts_r)
    seq.keys(lamp, "location", pts_l)
    cam = seq.shot_cam(scene, s, pose((1.75, 0.0, 8.5), 72, 2.9, -10.8, lens=24), pose((1.75, 0.0, 8.5), 76, 2.75, -9.9), clip=(0.05, 300.0))
    words = s.text.split(" ")
    assert words == ["WHICH", "ENGINE"]
    seq.labels(cam, s.a + 30, words, [W("which", s.a) - 6, W("engine", s.a) - 6], hide=s.b, cut=True, x=0.53, y=0.17, size=0.105, small=1.0, gap=1.15, near=0.0,
               col=made["col"], name="which", thick=0.04)


# ============================================================================= table_dominoes: shot 124


def scene_table_dominoes(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp_base=(-1.08, 0.42), lamp_head=(-1.0, 0.05, 0.50), lamp_aim=(-0.72, -0.10, 0.03), lamp_power=14.0, key=40.0, key_from=(-1.9, -1.9, 1.9), key_aim=(0.3, 0, 0.4),
                    rim=1.5, rim_from=(1.8, 1.4, 1.6), rim_aim=(0.5, 0, 0.5), back=("jars", "cup", "books", "chest"), front=False)       # as table.state_dominoes()
    col = t["col"]
    tm.valve(col, (-1.0, -0.10, 0.0), 1.7, 18.0)
    row = tm.domino_row(col, (-0.92, -0.10, 0.0), 11, 0.036, 0.40, 0.60)             # the middle dominoes are blank
    tm.big_rocket(col, (-0.92 + row["end"] + 0.22, -0.10, 0.0), 0.9, None, plinth=False)
    # (the set's small ONE VALVE tag is left out: the same words stand over the row as letters that read at previs size)
    s = S(124)
    cam = seq.shot_cam(scene, s, pose((-0.20, -0.10, 0.28), 129, 2.14, 0.08, lens=35, fstop=1.2), pose((-0.20, -0.10, 0.28), 125, 2.02, 0.07), clip=(0.02, 60.0))
    a, rest = s.text.split(" \u2192 ")
    b, c = rest.split(": ")
    assert (a, b, c) == ("ONE VALVE", "THE ENTIRE ROCKET", "HOW?")
    LW = table_ink(col)
    f = s.a + 60
    seq.labels(cam, f, [a + " \u2192", b + ":"], [W("one", s.a) - 4, W("entire", s.a) - 8], hide=s.b, cut=True, x=-0.15, y=0.380, size=0.078, small=1.0, gap=1.25, near=0.0,
               name="one_valve", **LW)
    seq.labels(cam, f, c, W("rocket", s.a) - 10, hide=s.b, cut=True, x=-0.27, y=0.060, size=0.125, near=0.0, name="how", **table_ink(col, HOW_INK, "label_ink_amber"))


# ============================================================================= desk_case: shots 125, 126, 127


def status_card(dp, lines, size, w, name="status"):
    """The case's status card: the question in bold type and under it one ruled line, empty. Returns the prop;
    p["line_at"] = (x0, x1, y) of the line, p["size"]."""
    p = dp.P(root=dp.emp(name))
    m = 0.014
    h = m + 0.72 * size + 1.24 * size * (len(lines) - 1) + 0.034 + 0.046
    p["card"] = dp.slab(name + "_card", w, h, dp.T_CARD, dp.mat("card"), p.root)
    x0, x1 = -w / 2 + m, w / 2 - m
    y = h / 2 - m - 0.72 * size
    for i, ln in enumerate(lines):
        t = dp.ink_text(f"{name}_line_{i}", ln, size, p.root, x0, y - 1.24 * size * i, dp.T_CARD + dp.Z_INK, align="LEFT")
        dp.fit_width(t, x1 - x0)
    yl = y - 1.24 * size * (len(lines) - 1) - 0.034
    dp.Ink().rect(x0, yl, x1, yl + 0.0011).build(name + "_rule", dp.mat("ink"), p.root, dp.T_CARD + dp.Z_PRINT)
    p["line_at"], p["size"] = (x0, x1, yl), (w, h)
    return p


def source_card(dp, source, w=0.19, h=0.125, size=0.0140, seed=0, name="quote"):
    """A quote card whose quote is not to be read again (gray bars for its lines, after a large opening mark):
    only the source line under the short rule is real type. Returns the prop."""
    rnd = random.Random(seed)
    p = dp.P(root=dp.emp(name))
    p["card"] = dp.slab(name, w, h, dp.T_CARD, dp.mat("card"), p.root)
    m = 0.014
    x0, x1 = -w / 2 + m, w / 2 - m
    mark = dp.ink_text(name + "_mark", "\u201c", 0.058, p.root, x0 - 0.002, h / 2 - 0.050, dp.T_CARD + dp.Z_INK, dp.mat("ink_gray"), align="LEFT", font="serif")
    ink = dp.Ink()
    bh = 0.0072
    y = h / 2 - 0.030
    for i in range(3):
        ink.words(x0 + (0.030 if i == 0 else 0.0), x1, y - bh, bh, rnd, short=(i == 2))
        y -= 0.0158
    ink.build(name + "_bars", dp.mat("ink_gray"), p.root, dp.T_CARD + dp.Z_PRINT)
    dp.Ink().rect(-0.02, -h / 2 + 0.0315, 0.02, -h / 2 + 0.0323).build(name + "_rule", dp.mat("ink"), p.root, dp.T_CARD + dp.Z_PRINT)
    p["source"] = dp.ink_text(name + "_source", source, size, p.root, 0.0, -h / 2 + 0.0135, dp.T_CARD + dp.Z_INK, spacing=1.05)
    dp.fit_width(p["source"], w - 2 * m)
    p["mark"], p["size"] = mark, (w, h)
    return p


def scene_desk_case(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=DECEMBER, dressing="back", mug_at=(0.33, 0.13))
    z = D["top"]
    s125, s126, s127 = S(125), S(126), S(127)

    # ---- shot 125: the case folder; clipped to its cover, the status card with its empty line. Beat: a slip slides
    #      onto the card under the line. The corner line rides in the top left corner.
    s = s125
    b = s.beats[0]
    assert s.text == "IS THE INVESTIGATION FINISHED?" and b.text == "EXPECTED TO CLOSE: NOVEMBER"
    FX, FY = 0.02, -0.115
    folder = dp.folder("POST-MORTEM", tabs=5, fan=0.0).at(FX, FY, z + 0.0004, turn=-3)      # the folder of shot 8, with its own label
    top = folder["top"]
    card = status_card(dp, ["IS THE INVESTIGATION", "FINISHED?"], 0.0168, 0.240)
    cw, chh = card["size"]
    CY = -0.1175 + 0.008 + chh / 2                          # the card on the lower part of the cover, under the label
    card.root.parent = folder.root
    card.root.location = (0.004, CY, top + 0.0002)
    card.root.rotation_euler = (0, 0, rad(1.2))
    dp.paper_clip("status_clip", card.root, cw / 2 - 0.034, chh / 2 - 0.004, dp.T_CARD + 0.0002, turn=90)
    seq.only([folder.root], s.a, s.b)
    x0, x1, yl = card["line_at"]
    slip = dp.paper_slip(b.text, size=0.0128, name="slip_expected")
    slip.root.parent = card.root
    slip.root.location = (0.010, yl - 0.024, dp.T_CARD + 0.0008)
    slip.root.rotation_euler = (0, 0, rad(-2.0))
    seq.slide(slip.root, b.f - 10, b.f + 12, (0.62, 0.03, 0.0))
    seq.cut_off(slip.root, s.b)
    cam = seq.Cam(scene, "cam_125", lens=50, fstop=6.3, clip=(0.03, 60.0), shift=-0.04).cut(s.a)
    whole = pose((FX, FY + 0.005, z), 92, 0.46, 0.52, lens=50, fstop=6.3)
    line = pose((FX + 0.004, FY + CY + 0.012, z), 90, 0.30, 0.37, lens=50, fstop=6.3)
    cam.path([
        (s.a, whole),
        (W("finished", s.a) + 4, line),
        (b.f - 6, seq.nudge(line, push=0.03, orbit=-1.0)),
        (s.last, seq.nudge(line, push=0.07, orbit=-2.5)),
    ])
    chip = corner_line(dp, focus_rider(cam, s.a, s.b, "rider_125"), CORNER, 50, shift=-0.04, name="corner_125")
    seq.only([chip], s.a, s.b)

    # ---- shot 126: the empty tray under the lamp's light bar; the amber tag clipped to its front carries the words.
    #      The camera looks into the empty tray, then comes down to the tag.
    s = s126
    lines = ["BY THE END OF 2026:", "NO FINAL WORD", "PUBLISHED"]
    assert " ".join(lines) == s.text
    TX, TY = -0.335, -0.035
    tray = dp.paper_tray().at(TX, TY, z, turn=-3)
    tw, th = 0.200, 0.074
    tag = dp.amber_tag("\n".join(lines), attach="clip", w=tw, h=th)
    t = tag["text"]
    t.data.space_line = 1.22
    t.data.size = 0.0138
    dp.fit_width(t, tw - 0.046)
    _, _, y0, y1 = dp.text_box(t)
    t.location.y = -(y0 + y1) / 2                          # the three lines centered on the tag
    tag.root.parent = tray.root
    tag.root.location = (0.030, -0.335 / 2 - 0.028, 0.0190)
    tag.root.rotation_euler = (rad(33), 0, rad(3))
    seq.only([tray.root], s.a, s.b)
    cam = seq.Cam(scene, "cam_126", lens=50, fstop=6.3, clip=(0.03, 60.0), shift=-0.05).cut(s.a)
    into = pose((TX + 0.010, TY - 0.085, z + 0.010), 95, 0.41, 0.68, lens=50, fstop=6.3)
    on_tag = pose((TX + 0.030, TY - 0.170, z + 0.022), 97, 0.425, 0.335, lens=50, fstop=6.3)
    cam.path([
        (s.a, into),
        (s.a + 14, seq.nudge(into, push=0.03)),
        (W("it", s.a) + 2, on_tag),
        (s.last, seq.nudge(on_tag, push=0.06, orbit=-2.0)),
    ])
    chip = corner_line(dp, focus_rider(cam, s.a, s.b, "rider_126"), CORNER, 50, shift=-0.05, name="corner_126")
    seq.only([chip], s.a, s.b)

    # ---- shot 127: the quote cards in a row; the camera glides along them. A card with the first half of the words
    #      leads the row, and every quote card carries the second half as its source line.
    s = s127
    head, source = s.text.split(": ")
    assert (head, source) == ("EVERYTHING WE KNOW", "FROM THE COMPANY")
    RY = -0.120
    lead = word_card(dp, ["EVERYTHING", "WE KNOW:"], 0.0270, pad=0.014, name="lead_card").at(-0.445, RY + 0.004, z + 0.0004, turn=2.5)
    row = [lead.root]
    rnd = random.Random(127)
    for i, x in enumerate((-0.215, -0.010, 0.195, 0.400)):
        c = source_card(dp, source, seed=127 + i, name=f"quote_{i}")
        c.at(x, RY + rnd.uniform(-0.012, 0.012), z + 0.0004 + 0.0007 * (i + 1), turn=rnd.uniform(-4.5, 4.5))
        row.append(c.root)
    seq.only(row, s.a, s.b)
    seq.shot_cam(scene, s, pose((-0.335, RY + 0.004, z), 90, 0.335, 0.385, lens=50, fstop=5.6), pose((0.285, RY + 0.004, z), 90, 0.335, 0.385), clip=(0.03, 60.0), shift=-0.04)


# ============================================================================= pad_hangar: shot 128


def scene_pad_hangar(scene):
    import pad as P
    import pad_fx as FX
    s = S(128)
    b = s.beats[0]
    scene.cycles.volume_bounces = 0                        # as pad_states.build("HANGAR"), written out: the pad at dusk with the
    scene.cycles.transparent_max_bounces = 24              # hall's roof cut away, the hall fitted out, and the cut-away
    pad = P.build_pad("DUSK", te="back", hangar_roof=False, vegetation=False)   # roof and walls put back for this shot's frames
    # (vegetation=False: with the hall closed nothing outside is in the picture, and the scene loads lighter)
    col = pad["col"]
    FX.dressing(pad, night=False)
    P.sky(scene, 1.0, 255, 0.22, clouds=1.0, cover=0.5, cloud_lit=(0.9, 0.42, 0.24), cloud_dark=(0.16, 0.14, 0.20))
    P.practicals(pad, 0.6)
    FX.haze(col, 0.00007, (0.75, 0.84, 1.0))
    FX.hangar_inside(pad, lid_frames=range(s.a, s.b))
    FX.bloom(scene)
    HX = P.HANGAR_X

    # ---- one slow move from the door end up the hall's center aisle, turning a little toward the booster that
    #      lies on its cradles at the right, its engine bells toward us; the upper stages at the left
    cam = seq.Cam(scene, "cam_128", lens=30, clip=(0.3, 40000.0)).cut(s.a)
    cam.drift(s.a, s.last, look((HX + 5.0, 1.9, 2.4), (HX + 70.0, -4.0, 6.0), lens=30), look((HX + 8.2, 2.7, 2.65), (HX + 70.0, -8.5, 6.2), lens=30))

    # ---- the words ride with the camera, over the far wall
    assert s.text == "THAT DOESN'T MAKE IT WRONG" and b.text == "ITS NEXT ROCKET DEPENDS ON THE ANSWER"
    LW = dict(depth=3.0, col=col, follow=True, edge=0.08, mat=seq.label_mat(1.6))
    seq.labels(cam, s.a + 40, [s.text], W("That", s.a) + 2, hide=b.f - 4, x=-0.02, y=0.232, size=0.078, name="not_wrong", **LW)
    two = ["ITS NEXT ROCKET", "DEPENDS ON THE ANSWER"]
    assert " ".join(two) == b.text
    seq.labels(cam, b.f + 40, two, [W("its", b.f) - 4, W("depends", b.f) - 4], hide=s.b, cut=True, x=-0.02, y=0.262, size=0.078, small=1.0, gap=1.2, name="depends", **LW)


# ============================================================================= desk_end: shots 129, 130, 132


def letter(dp, date, heading, stamp_text, name="letter"):
    """A letter: the date in large type at the top left, the heading (a list of lines), typed lines, a signature and
    (p["stamp"]) a stamp across the lower half. As in ch03 (shot 29), so the May 22 letter looks the same."""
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


def last_page(dp, quote_lines, size=0.0172, name="last_page"):
    """The last page of a report, on top of the pages before it: the end of the text (gray bars), the quote typed
    in bold as its last line, a signed line and under it a second line, empty. No letterhead, no name.
    Returns the prop; p["quote_y"], p["signed_y"], p["empty_y"] are heights on the page, p["line_x"] the lines' ends."""
    w, h = dp.LETTER
    p = dp.P(root=dp.emp(name))
    T = 0.0042                                             # the report under the page
    dp.slab(name + "_pages", w - 0.0015, h - 0.0015, T, dp.mat("paper"), p.root, x=0.0012, y=-0.0010)
    p["sheet"] = dp.slab(name, w, h, dp.T_SHEET, dp.mat("paper"), p.root, z=T)
    zt = T + dp.T_SHEET
    m = 0.024
    x0, x1 = -w / 2 + m, w / 2 - m
    rnd = random.Random(129)
    ink = dp.Ink()
    yq = 0.040                                             # the quote's first baseline
    dp._body_lines(ink, x0, x1, h / 2 - 0.026, yq + 0.030, 0.0106, 0.0040, rnd)
    p["quote"] = []
    for i, ln in enumerate(quote_lines):
        t = dp.ink_text(f"{name}_quote_{i}", ln, size, p.root, x0, yq - 1.26 * size * i, zt + dp.Z_INK, align="LEFT")
        dp.fit_width(t, x1 - x0)
        p["quote"].append(t)
    y_end = yq - 1.26 * size * (len(quote_lines) - 1)
    ys = y_end - 0.058                                     # the signed line
    L = 0.118
    ink.rect(x0, ys, x0 + L, ys + 0.0009)
    pts = [(x0 + 0.008 + 0.0090 * k, ys + 0.005 + (0.0085 if k % 2 else 0.0) + rnd.uniform(-0.002, 0.002), 0.0) for k in range(11)]
    sig = dp.tube(name + "_signature", pts, 0.00055, dp.mat("ink_blue"), p.root)
    sig.location = (0, 0, zt + dp.Z_PEN)
    ye = ys - 0.040                                        # the second line: empty
    ink.rect(x0, ye, x0 + L, ye + 0.0009)
    ink.rect(-0.004, -h / 2 + 0.015, 0.004, -h / 2 + 0.018)                # a page number
    ink.build(name + "_print", dp.mat("ink_gray"), p.root, zt + dp.Z_PRINT)
    p.update(top=zt, quote_y=(yq + y_end) / 2, signed_y=ys, empty_y=ye, line_x=(x0, x0 + L), size=(w, h))
    return p


def scene_desk_end(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=DECEMBER, dressing="back", mug_at=(0.30, 0.14))
    z = D["top"]
    s129, s130, s132 = S(129), S(130), S(132)

    # ---- shot 129: the report's last page. The quote is its last typed line; under it one signed line and one empty
    #      line, and a pen lying ready beside the empty one. The camera comes in on the quote, then down to the lines.
    s = s129
    q = curly(s.text)
    assert q == "\u201cWE INVESTIGATED OURSELVES\u201d"
    PX, PY = -0.03, -0.105
    page = last_page(dp, ["\u201cWE INVESTIGATED", "OURSELVES\u201d"]).at(PX, PY, z + 0.0004, turn=1.5)
    pen = dp.pen("pen_second")
    pen.root.parent = page.root
    pen.root.location = (page["line_x"][1] + 0.014 + 0.072, page["empty_y"] + 0.004, page["top"])
    pen.root.rotation_euler = (0, 0, rad(175))             # its tip toward the empty line
    seq.only([page.root], s.a, s.b)
    cam = seq.Cam(scene, "cam_129", lens=50, fstop=6.3, clip=(0.03, 60.0), shift=-0.045).cut(s.a)
    whole = pose((PX + 0.010, PY + 0.010, z), 91, 0.40, 0.52, lens=50, fstop=6.3)
    quote = pose((PX - 0.010, PY + page["quote_y"] - 0.022, z), 90, 0.285, 0.375, lens=50, fstop=6.3)
    lines = pose((PX - 0.012, PY + (page["quote_y"] + page["empty_y"]) / 2 - 0.004, z), 88, 0.285, 0.375, lens=50, fstop=6.3)
    cam.path([
        (s.a, whole),
        (W("ourselves", s.a) + 2, quote),
        (W("always", s.a) - 6, seq.nudge(quote, push=0.03, orbit=-1.0)),
        (W("second", s.a) - 2, lines),
        (s.last, seq.nudge(lines, push=0.03, orbit=-1.5)),
    ])

    # ---- shot 130: a slip, and at the beat the nine-box checklist of shot 28 is laid on the desk again, all nine
    #      boxes ticked; the camera pulls back down the page
    s = s130
    b = s.beats[0]
    assert s.text == "ONE MORE THING" and b.text == "THE 9 CORRECTIVE ACTIONS"
    CX, CY = -0.120, -0.115                                # where shot 28 laid it
    slip = dp.paper_slip(s.text, size=0.0200, name="slip_more").at(CX + 0.012, CY + 0.176, z + 0.0004, turn=1.2)
    seq.slide(slip.root, s.a - 22, s.a + 3, (0.60, 0.02, 0.0))           # it is nearly in place at the cut
    seq.cut_off(slip.root, s.b)
    cl = dp.checklist(b.text, n=9, ticked=tuple(range(9))).at(CX, CY, z + 0.0004, turn=1.5)
    hd = cl["heading"]
    x0, x1, _, _ = dp.text_box(hd)
    k = min(1.3, 0.176 / (x1 - x0))                        # the heading in letters that read at 480 x 270, inside the page
    hd.scale = (k, k, k)
    seq.slide(cl.root, b.f - 20, b.f + 4, (-0.50, -0.03, 0.0))
    seq.cut_off(cl.root, s.b)
    cam = seq.Cam(scene, "cam_130", lens=50, fstop=8.0, clip=(0.03, 60.0), shift=-0.045).cut(s.a)
    near = pose((CX + 0.010, CY + 0.146, z), 90, 0.222, 0.292, lens=50, fstop=8.0)
    cam.path([
        (s.a, near),
        (b.f + 10, seq.nudge(near, push=0.03)),
        (s.last, pose((CX, CY + 0.050, z), 89, 0.405, 0.530, lens=50, fstop=8.0)),
    ])

    # ---- shot 132: the stamped letter of May 22 again; a card slides in above it. Beat: the camera tilts up to the
    #      photo print of the bright sky (the print of shot 7), and the words write themselves on its border. Then it
    #      holds there, still drifting, through the music-only pause to the end of the chapter.
    s = s132
    b = s.beats[0]
    assert s.text == "THE PAPERWORK WAS CORRECT" and b.text == "IT JUST WASN'T ABOUT THIS"
    LX, LY = 0.0, -0.272
    lt = letter(dp, "MAY 22", ["THE FAA ACCEPTED", "THE REPORT"], "ACCEPTED").at(LX, LY, z + 0.0004, turn=-2.5)
    seq.only([lt.root], s.a, s.b)
    card = word_card(dp, ["THE PAPERWORK", "WAS CORRECT"], 0.0225, pad=0.012, name="card_correct").at(LX + 0.012, LY + 0.186, z + 0.0004, turn=1.5)
    f = W("was", s.a) - 20
    seq.slide(card.root, f, f + 22, (0.62, 0.02, 0.0))
    ph = dp.photo_print(desk.stand_in("pad2_fireball", 0), w=0.17, caption=b.text, name="photo_sky")
    bpy.data.objects.remove(ph["tick"])                    # hidden in the prop
    K = 1.34
    ph.root.scale = (K, K, K)
    HX, HY = LX + 0.022, LY + 0.338
    ph.at(HX, HY, z + 0.0004, turn=-4)
    seq.only([ph.root], s.a, s.b)
    wipe_on([ph["caption"]], b.f + 2, W("this", b.f) + 4, "caption", soft=0.003)
    cam = seq.Cam(scene, "cam_132", lens=50, fstop=5.6, clip=(0.03, 60.0), shift=-0.04).cut(s.a)
    on_letter = pose((LX + 0.004, LY + 0.030, z), 88, 0.440, 0.615, lens=50, fstop=5.6)
    both = pose((LX + 0.006, LY + 0.062, z), 90, 0.415, 0.580, lens=50, fstop=5.6)
    on_photo = pose((HX, HY - 0.012, z), 91, 0.268, 0.352, lens=50, fstop=5.6)
    cam.path([
        (s.a, on_letter),
        (f + 18, both),
        (b.f - 12, seq.nudge(both, push=0.03, orbit=-1.0)),
        (b.f + 16, on_photo),
        (s.last, seq.nudge(on_photo, push=0.07, orbit=-2.5)),
    ])


# ============================================================================= table_rocket: shot 131

BELL_GLOW = (3.0, 5.0)     # the bells' amber emission: it breathes between these
BELL_LAMP = 5.0            # watts of the small amber light under the bells


def scene_table_rocket(scene):
    import desk_props as dp
    import pad as P
    import table_models as tm
    from table import build_table
    t = build_table(lamp_head=(-0.50, -0.14, 0.50), lamp_aim=(-0.02, -0.14, 0.04), lamp_power=42.0, key=52.0, key_from=(-1.9, -2.1, 1.9), key_aim=(0, 0.05, 0.55),
                    rim=3.2, rim_from=(1.7, 1.5, 1.6), rim_aim=(0, 0.05, 0.6), mat_at=(-0.62, -0.26))          # as table.state_hero()
    col = t["col"]
    m = tm.mats()
    AX, AY = 0.0, 0.10                                     # the turntable's axis
    big = tm.big_rocket(col, (AX, AY, 0.0), 0.9, None)     # the plinth without its plate: no other words in this shot
    base_z = big["top"]                                    # the rocket's base
    s = S(131)
    b = s.beats[0]
    assert s.text == "FOR THE UPPER STAGE" and b.text == "A DIFFERENT PART OF THE ROCKET"

    # ---- the height gauge of shot 12 beside the model, its pointer on the upper stage; the checklist (nine ticked
    #      boxes, no words) is clipped to its slider, high up
    GX = AX + 0.215
    g = tm.height_gauge(col, (GX, AY, 0.0), 0.9, base_z, 0.80, GX - AX - 0.033, text=None)
    dp.reset_materials()
    dp.use_collection(col)
    K = 0.66
    cl = dp.checklist("", n=9, ticked=tuple(range(9)), name="mini_check")
    pw, ph = dp.LETTER[0] * K, dp.LETTER[1] * K
    cl.root.parent = g["slider"]
    cl.root.scale = (K, K, K)
    cl.root.rotation_euler = (rad(90.0), 0.0, 0.0)         # upright, its face to the front of the table
    cl.root.location = (0.030 + pw / 2, -0.0135, 0.040 - ph / 2)
    tm.P(e2f.box("mini_check_clip", (0.034, 0.006, 0.016), (0.040, -0.0165, 0.030), col, m["brass"], bevel=0.0012), g["slider"])
    tm.P(e2f.box("mini_check_back", (0.012, 0.010, 0.012), (0.028, -0.0100, 0.030), col, m["brass"], bevel=0.0012), g["slider"])

    # ---- far below, the seven bells glow amber, all alike, and breathe a little
    glow, nd, bsdf = e2f.material("bell_amber", Metallic=1.0, Roughness=0.30, **{"Base Color": e2f.rgba(0.60, 0.33, 0.20), "Emission Color": e2f.rgba(1.0, 0.40, 0.05)})
    bells = [o for o in big["rocket"]["stage1"].children if o.name.startswith("bell_")]
    assert len(bells) == 7, [o.name for o in big["rocket"]["stage1"].children]
    for o in bells:
        o.data.materials[0] = glow
    lamp = P.point("bell_lamp", (AX, AY, base_z - 0.012), BELL_LAMP, (1.0, 0.42, 0.08), 0.02, col, shadow=False)
    pts, f, hi = [], s.a - 20, False
    while f <= s.last + 30:
        pts.append((f, BELL_GLOW[1] if hi else BELL_GLOW[0]))
        hi = not hi
        f += 24
    seq.socket_keys(bsdf.inputs["Emission Strength"], pts)
    seq.keys(lamp.data, "energy", [(fr, BELL_LAMP * v / BELL_GLOW[0]) for fr, v in pts])

    # ---- the camera: close on the upper stage and the checklist; at the beat it pulls back and comes down until
    #      the whole model stands in the picture, the checklist high up and the bells far below
    cam = seq.Cam(scene, "cam_131", lens=50, fstop=2.8, clip=(0.02, 60.0), shift=-0.05).cut(s.a)
    high = pose((AX + 0.135, AY, base_z + 0.650), 93, 1.22, 0.06, lens=50, fstop=2.8)
    wide = pose((AX + 0.090, AY, base_z + 0.385), 96, 3.42, 0.34, lens=50, fstop=2.8)
    cam.path([
        (s.a, high),
        (b.f - 14, seq.nudge(high, push=0.05)),
        (b.f + 36, wide),
        (s.last, seq.nudge(wide, push=0.03, orbit=-2.0)),
    ])
    rider = focus_rider(cam, s.a, s.b, "rider_131")
    LW = table_ink(col)
    one = ["FOR THE", "UPPER STAGE"]
    two = ["A DIFFERENT PART", "OF THE ROCKET"]
    assert " ".join(one) == s.text and " ".join(two) == b.text
    ride(seq.labels(cam, s.a + 20, one, [W("for", s.a) - 3, W("upper", s.a) - 4], hide=s.b, cut=True, x=-0.585, y=0.300, size=0.064, small=1.0, gap=1.25, depth=1.0,
                    follow=True, name="upper_stage", **LW), rider)
    ride(seq.labels(cam, b.f + 40, two, [W("different", b.f) - 3, W("of", b.f) - 2], hide=s.b, cut=True, x=0.52, y=0.070, size=0.064, small=1.0, gap=1.25, depth=1.0,
                    follow=True, name="different_part", **LW), rider)


# ============================================================================= the scenes

SCENES = [
    seq.Scene("desk_heading", (120,), scene_desk_heading, "DESK"),
    seq.Scene("eng_valve", (121, 122), scene_eng_valve, "ENGINE"),
    seq.Scene("eng_cluster", (123,), scene_eng_cluster, "ENGINE"),
    seq.Scene("table_dominoes", (124,), scene_table_dominoes, "TABLE"),
    seq.Scene("desk_case", (125, 126, 127), scene_desk_case, "DESK"),
    seq.Scene("pad_hangar", (128,), scene_pad_hangar, "PAD"),
    seq.Scene("desk_end", (129, 130, 132), scene_desk_end, "DESK"),
    seq.Scene("table_rocket", (131,), scene_table_rocket, "TABLE"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
