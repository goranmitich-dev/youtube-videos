"""Titan (video 15, photoreal remake), chapter 5 "The second hull": shots 50-64, video frames 6817-9022 (2206 frames).

Frames here are chapter-local (0 = video frame 6817; see seq.py). Nine scenes, one .blend each:
  lab_prepreg   LAB, the roll of tape unspools on the bench                       shot 50
  tab_models    TABLE, two small model hulls                                      shot 51
  tank_models   TABLE, the water column: where the two models stopped             shots 52, 53
  desk_method   DESK, the method card flips                                       shot 54
  lab_layers    LAB, the second hull is built up, closed and given its ends       shots 55, 57, 58 (showpiece: ONE camera
                move; it goes on, unseen, under shot 56)
  desk_keyfact  DESK, a card                                                      shot 56
  tank_test     TABLE, the bottom of the column: the 4,200 m test, the question   shots 59, 60
  tab_life      TABLE, a dial without a scale                                     shot 61
  desk_factor   DESK, the goal tag comes back, the two bars; the cards' picture   shots 62, 63, 64

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch05.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch05 --stills --shot 55 --jobs 1

On-screen words are the timeline's strings; where a line is broken the words stay the same.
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
from seq import look, pose  # noqa: E402

CH = seq.chapter(5)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def broken(text, *lines):
    """The storyboard's words, broken into the given lines; stops the build if the words are not the same."""
    if " ".join(lines) != text.replace(" · ", " "):
        raise SystemExit(f"words changed: {lines} is not {text!r}")
    return list(lines)


def table_words(col):
    """seq.labels options for the bright table room: near-black ink letters."""
    ink = bpy.data.materials.get("label_ink") or e2f.mat_plain("label_ink", (0.006, 0.006, 0.008), rough=0.9)
    return dict(col=col, mat=ink)


def table_room(**over):
    """The model table as Titan's table models were approved on it."""
    from table import build_table
    import tank
    build_table(**{**tank.ROOM, "rim_aim": (0, 0, 0.1), "key_aim": (0, 0, 0.08), "back": ("jars", "cup", "books", "chest", "rolls"), **over})
    return e2f.collection("tank")


def column_room():
    from table import build_table
    import tank
    build_table(**tank.ROOM)
    col = e2f.collection("tank")
    C = tank.column(col)
    tank.set_sub(C, 0)
    return col, C


def big_marker(col, C, depth, lines, size, name, w, h, line=True):
    """tank.marker with a tag of any size (the set's own holds two small lines). The tag hangs centered on its arm."""
    import table_models as tm
    import tank
    mk = tank.marker(col, C, depth, "x", line=line, name=name, w=w)
    old = mk["tag"]
    x = old.location.x
    for o in list(old.children_recursive) + [old]:
        bpy.data.objects.remove(o, do_unlink=True)
    mk["tag"] = tm.tag(col, "\n".join(lines), (x, -0.001, -h / 2), w, h, "white_paper", 0.0, 0.0, mk["root"], name + "_bigtag", size, hole=False)
    mk["left"] = x - w / 2
    return mk


def slide_marker(C, mk, pts):
    import tank
    for f, d in pts:
        tank.set_marker(C, mk, d, f)


# ============================================================================= lab_prepreg: shot 50


def scene_lab_prepreg(scene):
    import hull
    import lab
    s = S(50)
    col = e2f.collection("lab_set")
    M = lab.materials()
    lab.build_room(col, M)
    lab.light_lab(col, "BENCH")
    p = hull.build_prepreg("prepreg", col, M, lab.PREPREG_AT)
    bx, by, bz = lab.BENCH[0], lab.BENCH[1], lab.BENCH_TOP
    for name, loc, size, w, c in (("roll_key", (-7.2, -4.3, 2.9), (1.4, 1.4), 90, (1.0, 0.95, 0.88)), ("roll_rim", (-11.2, 0.8, 3.0), (2.4, 0.8), 150, (0.78, 0.88, 1.0))):
        e2f.area_light(name, loc, (bx, by, 1.2), size, w, c, col).visible_camera = False
    # the tape is drawn off the bottom of the roll toward -X; the roll turns as much as the tape that leaves it
    f0, f1, t0, t1 = s.a - 12, s.last + 12, 0.42, 1.0
    seq.keys(p["tape"], "scale", [(f0, (t0, 1, 1)), (f1, (t1, 1, 1))], linear=True)
    seq.keys(p["roll"], "rotation_euler", [(f0, 0.0), (f1, (t1 - t0) * 1.45 / 0.25)], linear=True, index=1)
    cam = seq.shot_cam(scene, s, pose((bx + 0.22, by - 0.06, bz + 0.41), 116, 2.40, 0.66, lens=45, fstop=5.6), pose((bx + 0.10, by - 0.06, bz + 0.36), 104, 2.12, 0.66))
    seq.labels(cam, s.a + 92, s.text, [W("2020", s.a), W("new", s.a) - 2], hide=s.b, cut=True, x=0.0, y=0.425, size=0.080, small=0.72, near=0.15,
               col=col, follow=True, edge=0.05, name="material")


# ============================================================================= tab_models: shot 51


def scene_tab_models(scene):
    import tank
    s = S(51)
    col = table_room()
    d = tank.scale_hulls(col, (0.115, -0.08, 0))
    tank.set_wrinkles(d, 0.0)
    third = d["dashes"].parent
    for o in [third, d["never"]] + list(third.children_recursive) + list(d["never"].children_recursive):
        o.hide_render = o.hide_viewport = True              # the model that was never built is not part of this shot
    m2 = d["hulls"][1]
    seq.slide(m2, s.a - 10, W("two", s.a) + 8, (0.62, 0.0, 0.0))
    cam = seq.shot_cam(scene, s, pose((0.0, -0.09, 0.066), 98, 0.86, 0.19, lens=50, fstop=4.0), pose((0.0, -0.09, 0.066), 91, 0.76, 0.17))
    seq.labels(cam, s.a + 40, s.text, W("two", s.a) - 6, hide=s.b, cut=True, x=0.0, y=0.36, size=0.085, near=0.0, name="two", follow=True, **table_words(col))


# ============================================================================= tank_models: shots 52, 53


def wrinkle_card(col, parent, x, w=0.125, h=0.072, name="wrinkle_card"):
    """A small drawing beside a marker's tag: a hull in outline with wavy lines on it."""
    import table_models as tm
    import tank_models as tkm
    m = tm.mats()
    r = tm.tag(col, " ", (x, -0.001, -h / 2), w, h, "white_paper", 0.0, 0.0, parent, name, 0.01, hole=False)
    y, zc, L, R = -0.0009, h / 2, 0.026, 0.0235
    pts = [(L + R * 0.95 * math.cos(a), y, zc + R * math.sin(a)) for a in [rad(-90 + 15 * k) for k in range(13)]]
    pts += [(-L + R * 0.95 * math.cos(a), y, zc + R * math.sin(a)) for a in [rad(90 + 15 * k) for k in range(13)]]
    tm.wire(name + "_outline", pts + [pts[0]], 0.0010, col, m["ink"], r, smooth=False)
    for sx in (-1, 1):
        tm.wire(f"{name}_end{sx}", [(sx * L, y, zc - R), (sx * L, y, zc + R)], 0.0007, col, m["ink"], r, smooth=False)
    red = tkm.pm("wrinkle_red", (0.45, 0.02, 0.012), 0.5)
    out = []
    for i, dz in enumerate((-0.012, 0.0, 0.012)):
        wave = [(-L * 0.86 + 2 * L * 0.86 * k / 40, y, zc + dz + 0.0030 * math.sin(k * 0.80 + 1.7 * i) * math.sin(math.pi * k / 40)) for k in range(41)]
        out.append(tm.wire(f"{name}_wave{i}", wave, 0.0011, col, red, r, smooth=False))
    return r, out


def tiny_hull(col, parent, x, name):
    """A model hull in the water beside its marker (parent: the marker's root on the rule)."""
    import tank
    import tank_models as tkm
    cf = tkm.carbon()
    ti = tkm.cached("hull_ti", lambda: e2f.mat_metal("tk_hull_ti", (0.46, 0.45, 0.43), rough=0.3))
    r = tkm.root(name, (-tank.RULE_X + x, -tank.RULE_Y - 0.035, 0.0), 0.0, col, parent)
    R, H = 0.0115, 0.017
    tkm.P(e2f.lathe(name + "_cyl", [(-H, 0), (-H, R), (H, R), (H, 0)], 40, col, [cf]), r)
    for sx in (-1, 1):
        prof = [(sx * H, R * 1.08)] + [(sx * (H + 0.0015 + R * 0.95 * math.sin(rad(a))), R * 1.04 * math.cos(rad(a))) for a in range(0, 91, 10)]
        tkm.P(e2f.lathe(f"{name}_dome{sx}", prof if sx > 0 else prof[::-1], 40, col, [ti]), r)
    return r


def scene_tank_models(scene):
    import tank
    import tank_models as tkm
    import table_models as tm
    col, C = column_room()
    s1, s2 = S(52), S(53)
    for o in [C["sub"]["root"]] + list(C["sub"]["root"].children_recursive) + [C["line"]]:
        o.hide_render = o.hide_viewport = True              # these are tests of models: Titan is not in the water
    b = s2.beats[0]
    H = 0.068
    m1 = big_marker(col, C, 2800, broken(s1.text, "MODEL 1: WRINKLED,", "FAILED AT 2,800 m"), 0.0325, "mk_one", 0.274, H)
    m2 = big_marker(col, C, 2500, broken(s2.text, "MODEL 2: TEST", "STOPPED AT 2,500 m"), 0.0325, "mk_two", 0.274, H)
    pic, waves = wrinkle_card(col, m1["root"], m1["left"] - 0.070, h=H)
    tiny_hull(col, m1["root"], -0.040, "tiny_one")
    tiny_hull(col, m2["root"], 0.036, "tiny_two")

    # ---- shot 52: model 1 goes down with its marker; the wrinkles draw themselves on the card; it stops at 2,800 m
    f_stop = W("twenty-eight", s1.a) + 6
    slide_marker(C, m1, [(s1.a - 14, 250), (f_stop, 2800)])
    for i, o in enumerate(waves):
        a = W("wrinkled", s1.a) - 6 + 4 * i
        e2f.visible(o, a, None)
        seq.keys(o.data, "bevel_factor_end", [(a, 0.0), (a + 14, 1.0)])
    z1, z2 = tank.z_of(2800), tank.z_of(2500)
    cam = seq.Cam(scene, "cam_52", lens=50, fstop=2.8, shift=-0.03).cut(s1.a)
    cam.path([(s1.a, pose((-0.235, -0.03, tank.z_of(650)), 95, 1.30, 0.16, lens=50, fstop=2.8)),
              (f_stop + 4, pose((-0.266, -0.03, z1 - 0.025), 92, 1.14, 0.12, lens=50, fstop=2.8)),
              (s1.last, pose((-0.268, -0.03, z1 - 0.022), 91, 1.09, 0.11, lens=50, fstop=2.8))])

    # ---- shot 53: model 2's marker comes down and is stopped; the STOP sign; then down to the bow far below
    seq.only([m2["root"]], s2.a, CH.frames)
    f_two = W("twenty-five", s2.a) + 12
    slide_marker(C, m2, [(s2.a - 8, 900), (f_two, 2500)])
    m = tm.mats()
    stop = tkm.root("stop_sign", (m2["left"] - 0.043, -0.001, 0.0), 0.0, col, m2["root"])
    R = 0.0335
    pts = [(R * math.cos(math.pi / 8 + math.pi * k / 4), R * math.sin(math.pi / 8 + math.pi * k / 4)) for k in range(8)]
    tkm.xz_prism("stop_white", pts, -0.0006, 0.0014, col, m["white_paper"], stop, 0.0)
    tkm.xz_prism("stop_oct", [(x * 0.88, z * 0.88) for x, z in pts], -0.0014, -0.0006, col, tkm.pm("stop_red", (0.45, 0.012, 0.008), 0.45), stop, 0.0)
    tm.label("stop_text", "STOP", 0.0195, (0, -0.0018, 0), col, m["white_paper"], stop)
    seq.appear(stop, W("stopped", s2.a) - 3, 8)
    br = tank.bracket(col, C, 2800, 3840, "\n".join(broken(b.text, "BOTH WELL SHORT", "OF THE TITANIC")), w=0.280, size=0.0345, name="short")
    seq.slide(br["root"], b.f - 6, b.f + 16, (0.75, 0.0, 0.0))
    cam = seq.Cam(scene, "cam_53", lens=50, fstop=2.8, shift=-0.03).cut(s2.a)
    cam.path([(s2.a, pose((-0.255, -0.03, z2 + 0.050), 90, 1.26, 0.14, lens=50, fstop=2.8)),
              (b.f - 14, pose((-0.268, -0.03, z2 - 0.045), 93, 1.12, 0.12, lens=50, fstop=2.8)),
              (b.f + 26, pose((-0.102, -0.03, 0.335), 92, 1.66, 0.16, lens=50, fstop=2.8)),
              (s2.last, pose((-0.102, -0.03, 0.332), 90, 1.59, 0.15, lens=50, fstop=2.8))])


# ============================================================================= desk_method: shot 54; desk_keyfact: shot 56


def scene_desk_method(scene):
    import desk
    import papers as pp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.27, 0.10))
    z = D["top"]
    s = S(54)
    c = pp.method_card()
    if s.text != "A NEW METHOD, TO STOP THE WRINKLES":
        raise SystemExit("shot 54's words changed")
    c.at(0.0, -0.115, z + 0.0004, turn=-2)
    pp.key_flip(c, W("picked", s.a) - 2, W("way", s.a) + 6)
    seq.shot_cam(scene, s, pose((0.0, -0.112, z), 95, 0.285, 0.395, lens=50, fstop=5.6), pose((0.0, -0.114, z), 90, 0.195, 0.285), clip=(0.03, 60.0), shift=-0.05)


def scene_desk_keyfact(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(0.26, 0.10), lamp=3.0)
    z = D["top"]
    s = S(56)
    c = dp.quote_card(s.text, size=0.0245, h=0.105).at(0.0, -0.115, z + 0.0004, turn=2)
    seq.slide(c.root, s.a - 14, s.a + 10, (0.42, -0.02, 0.0))
    seq.shot_cam(scene, s, pose((0.0, -0.112, z), 87, 0.235, 0.300, lens=50, fstop=5.6), pose((0.0, -0.114, z), 91, 0.205, 0.268), clip=(0.03, 60.0), shift=-0.05)


# ============================================================================= lab_layers: shots 55, 57, 58 (one camera)

STAND_AT = (-0.10, -2.75)          # the empty stand, beside the full-size shells
MODEL_K, MODEL_Z = 1 / 3, 1.20     # the scale model that was never built, and its axis
APART = 0.095                      # how far each finished layer stands back from the one inside it

CURE = 0.42                        # the curing glow at its brightest (the weave stays visible)


def dashed_model(name, col, mat, loc):
    """The outline of a one-third hull in dashes (one mesh, axis along X, origin in its middle)."""
    import engine_parts as ep
    import hull
    k = MODEL_K
    P = ep.Parts()
    r, d = 0.0062, "d"

    def dash(fn, n):
        for i in range(0, n, 2):
            q = [Vector(fn((i + t) / n)) for t in (0.0, 0.5, 1.0)]
            for a, b in zip(q, q[1:]):
                P.cyl(d, a, b, r, 8)

    H = (hull.HALF + hull.RING_W) * k
    R, Rr, Rd = hull.R_OUT * k, 0.88 * k, hull.DOME_R * k
    for t in (0, 90, 180, 270):
        y, z = math.sin(rad(t)), math.cos(rad(t))
        dash(lambda u, y=y, z=z: (-H + 2 * H * u, R * y, R * z), 21)
    for sx in (-1, 1):
        for x in (sx * H,):
            dash(lambda u, x=x: (x, Rr * math.sin(2 * math.pi * u), Rr * math.cos(2 * math.pi * u)), 32)
        for y, z in ((0, 1), (1, 0)):
            dash(lambda u, y=y, z=z, sx=sx: (sx * (H + Rd * math.sin(math.pi * u)), Rd * y * math.cos(math.pi * u), Rd * z * math.cos(math.pi * u)), 17)
    o = P.finish(name, col, {d: mat})[d]
    o.location = loc
    o.visible_shadow = False
    return o


def scene_lab_layers(scene):
    import hull
    import lab
    s55, s57, s58 = S(55), S(57), S(58)
    col = e2f.collection("lab_set")
    M = lab.materials()
    lab.build_room(col, M)
    lab.light_lab(col, "LAYERS")
    sh = hull.build_shells("shell", col, M, apart=APART)
    hull.build_cradles("shell_cradle", col, M)
    root, shells, films = sh["root"], sh["shells"], sh["films"]
    home = [o.location.x for o in shells]
    a = s55.a

    # ---- shot 55. Two layers are on the cradles when the shot opens, the second still glowing. Then three times: a
    #      glue film rolls over the last layer from the far end, the next layer slides on over it, and cures.
    films[0].scale.x = 1.0
    film_at = {1: (a - 6, a + 13), 2: (a + 37, a + 53), 3: (a + 75, a + 91)}
    slide_at = {2: (a + 6, a + 30), 3: (a + 46, a + 68), 4: (a + 84, a + 106)}
    cure_at = {1: a - 16, 2: a + 27, 3: a + 65, 4: a + 103}            # each glow rises for 9 frames and fades over 22
    for k, (f0, f1) in film_at.items():
        e2f.visible(films[k], f0, None)
        seq.keys(films[k], "scale", [(f0, (0.001, 1, 1)), (f1, (1, 1, 1))])
        seq.val_keys(M[f"h_film_{k + 1}"], "glow", [(f0, 0.10), (f1, 0.10), (f1 + 14, 0.0)])
    for k, (f0, f1) in slide_at.items():
        e2f.visible(shells[k], f0, None, children=False)
        seq.keys(shells[k], "location", [(f0, (home[k] - 8.6, 0, 0)), (f1, (home[k], 0, 0))])
    for k, f0 in cure_at.items():
        seq.val_keys(M[f"h_shell_{k + 1}"], "cure", [(f0, 0.0), (f0 + 9, CURE), (f0 + 14, CURE), (f0 + 34, 0.0)])
    # the bare layers rest in the saddles, which fit the finished hull: the stack is raised by one layer before each slide
    drop = lambda k: hull.AXIS_Z - (4 - k) * hull.LAYER  # noqa: E731
    pts = [(a - 1, drop(1))]
    for k, (f0, f1) in slide_at.items():
        pts += [(f0 - 2, drop(k - 1)), (f0 + 8, drop(k))]
    seq.keys(root, "location", [(f, (0, 0, z)) for f, z in pts])

    # ---- shot 57: beside it, a stand with nothing on it but the dashes of a scale model; they draw on, then dim
    sx, sy = STAND_AT
    e2f.box("stand_top", (1.15, 0.66, 0.045), (sx, sy, 0.7975), col, M["h_white"], bevel=0.006)
    e2f.box("stand_body", (0.95, 0.50, 0.735), (sx, sy, 0.4075), col, M["h_dark"], bevel=0.006)
    e2f.box("stand_foot", (1.05, 0.60, 0.04), (sx, sy, 0.02), col, M["h_white"], bevel=0.006)
    for i, x in enumerate((-0.24, 0.24)):
        hull.saddle(f"stand_saddle{i}", col, M, (sx + x, sy, MODEL_Z), R=hull.R_OUT * MODEL_K, thickness=0.06, w=0.21, floor=0.82, pad=0.008)
    dash = seq.flat_mat("dash_light", (0.80, 0.90, 1.0), 1.5)
    model = dashed_model("never_built", col, dash, (sx, sy, MODEL_Z))
    em = next(n for n in dash.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
    seq.add_reveal(dash, "OBJECT", soft=0.05)
    f_draw = s57.a + 3
    seq.val_keys(dash, "reveal", [(f_draw, -0.80), (f_draw + 32, 0.80), (s58.a, 0.80), (s58.a + 26, -0.80)])
    seq.socket_keys(em, [(W("never", s57.a) + 4, 1.5), (W("tried", s57.a) + 16, 0.60)])
    seq.only([model], f_draw, CH.frames)

    # ---- shot 58: the five layers close up flush, the titanium rings slide on, the domes close, the bolts land
    a = s58.a
    for k, o in enumerate(shells):
        seq.keys(o, "location", [(a - 2, (home[k], 0, 0)), (a + 24, (0, 0, 0))])
    ends = {1: hull.build_end("end_front", col, M, 1, root), -1: hull.build_end("end_rear", col, M, -1, root)}
    for sg, e in ends.items():
        lag = 0 if sg > 0 else 5
        r0, r1 = a + 18 + lag, a + 46 + lag
        d0, d1 = a + 46 + lag, a + 76 + lag
        away = 4.6
        for o in [e["root"]] + list(e["root"].children_recursive):
            if o not in e["bolts"] and o is not e["glue"]:
                e2f.visible(o, d0 if (o is e["dome"] or o in e["holes"] or o in e["trim"]) else r0, None, children=False)
        seq.keys(e["ring"], "location", [(r0, (away, 0, 0)), (r1, (0, 0, 0))])
        e2f.visible(e["glue"], r1 - 3, None)
        seq.keys(e["dome"], "location", [(d0, (away, 0, 0)), (d1, (hull.RING_W, 0, 0))])
        for k, b in enumerate(e["bolts"]):                 # each comes in from in front of its hole, around the ring
            f = d1 + 1 + k
            y, z = b.location.y, b.location.z
            e2f.visible(b, f, None)
            seq.keys(b, "location", [(f, (hull.FLANGE + 0.55, y, z)), (f + 9, (hull.FLANGE, y, z))])
            seq.keys(b, "scale", [(f, (0.001,) * 3), (f + 4, (1, 1, 1))])
    seq.val_keys(M["h_glue"], "glow", [(a + 42, 0.0), (a + 52, 0.8), (a + 84, 0.0)])

    # ---- the camera: ONE move over the open end while the layers go on, back to the stand (its first half runs under
    #      shot 56), then around to the whole hull
    cam = seq.Cam(scene, "cam_55", lens=50, fstop=5.6).cut(s55.a)
    cam.path([
        (s55.a, pose((0.80, -0.35, 1.38), 37, 3.35, 0.75, lens=50, fstop=9.0)),
        (s55.last, pose((0.92, -0.32, 1.40), 46, 2.80, 0.62, lens=50, fstop=9.0)),
        (s57.a, pose((0.50, -1.72, 1.40), 43, 4.90, 0.42, lens=45, fstop=8.0)),
        (s57.last, pose((0.46, -1.80, 1.40), 50, 4.35, 0.32, lens=45, fstop=8.0)),
        (s58.a + 50, pose((0.15, 0.0, 1.42), 58, 6.90, 0.80, lens=50, fstop=8.0)),
        (s58.last, pose((0.25, 0.0, 1.40), 48, 6.30, 0.62, lens=50, fstop=8.0)),
    ])
    L = dict(col=col, follow=True, edge=0.05)
    seq.labels(cam, s55.a + 80, s55.text, [W("layers", s55.a) - 4, W("cured", s55.a) - 4, W("glued", s55.a) - 3], hide=s55.b, cut=True, x=0.45, y=0.13, size=0.088, small=0.72,
               near=0.30, name="layers", **L)
    seq.labels(cam, s57.a + 60, broken(s57.text, "NEW METHOD ON A SCALE MODEL:", "NEVER TRIED"), [W("method", s57.a) - 4, W("never", s57.a) - 3], hide=s57.b, cut=True,
               x=0.0, y=0.415, size=0.066, small=1.25, near=0.20, name="never", **L)
    seq.labels(cam, s58.a + 120, broken(s58.text, "THE FIRST AND ONLY ONE:", "THE HULL THAT CARRIED PEOPLE"), [W("first", s58.a) + 2, W("one", s58.a) - 2], hide=s58.b, cut=True,
               x=0.0, y=0.415, size=0.070, small=0.90, near=0.25, name="first", **L)


# ============================================================================= tank_test: shots 59, 60


def scene_tank_test(scene):
    import table_models as tm
    import tank
    import tank_models as tkm
    col, C = column_room()
    s1, s2 = S(59), S(60)
    b = s1.beats[0]
    m = tm.mats()
    mk = big_marker(col, C, 4200, broken(s1.text, "2021", "PRESSURE-TESTED ONCE", "TO 4,200 m"), 0.0335, "mk_test", 0.342, 0.120)
    f_down = W("meters", s1.a) - 4
    slide_marker(C, mk, [(s1.a - 10, 2500), (f_down, 4200)])
    br = tank.bracket(col, C, 3840, 4200, "\n".join(broken(b.text, "ABOUT 10% DEEPER", "THAN THE WRECK")), w=0.262, size=0.0335, name="deeper")
    seq.slide(br["root"], b.f - 4, b.f + 18, (0.75, 0.0, 0.0))
    cam = seq.Cam(scene, "cam_59", lens=50, fstop=2.8, shift=-0.04).cut(s1.a)
    cam.path([(s1.a, pose((-0.23, -0.03, 0.400), 97, 1.55, 0.20, lens=50, fstop=2.8)),
              (f_down, pose((-0.225, -0.03, 0.070), 95, 1.18, 0.20, lens=50, fstop=2.8)),
              (b.f - 4, pose((-0.220, -0.03, 0.070), 94, 1.14, 0.20, lens=50, fstop=2.8)),
              (b.f + 24, pose((-0.082, -0.03, 0.085), 91, 1.52, 0.22, lens=50, fstop=2.8)),
              (s1.last, pose((-0.082, -0.03, 0.085), 89, 1.45, 0.21, lens=50, fstop=2.8))])

    # ---- shot 60: under the marker the rule is blank: a question mark on it, and a card on the table
    seq.cut_off(br["root"], s2.a)
    seq.cut_off(mk["tag"], s2.a)
    zq = 0.055
    q = tm.tag(col, "?", (tank.COLUMN_AT[0] + tank.RULE_X, tank.COLUMN_AT[1] + tank.RULE_Y - 0.012, zq - 0.046), 0.082, 0.092, "amber" if "amber" in m else "white_paper", 0.0, 0.0, None,
               "q_tag", 0.085, hole=False)
    f_q = W("find", s2.a) - 6
    seq.slide(q, f_q, f_q + 16, (0.0, -0.75, 0.0))
    lines = broken(s2.text, "WHERE WOULD IT FAIL?", "NEVER TESTED")
    c = tkm.card(col, "\n".join(lines), (0.200, -0.145, 0.0), 0.330, 0.105, None, "fail_card", tilt=8.0, size=0.0335)
    seq.slide(c, s2.a - 12, s2.a + 12, (0.80, 0.0, 0.0))
    seq.shot_cam(scene, s2, pose((0.045, -0.06, 0.080), 97, 1.16, 0.20, lens=50, fstop=4.0), pose((0.055, -0.07, 0.058), 91, 0.98, 0.17), shift=-0.04)


# ============================================================================= tab_life: shot 61


def scene_tab_life(scene):
    import tank
    s = S(61)
    col = table_room()
    d = tank.dive_life(col, (0.0, -0.08, 0), tags=False)
    rnd = random.Random(61)
    pts, turn = [], -60.0
    for i, f in enumerate(range(s.a - 6, s.b + 14, 14)):       # the needle wanders: there is nothing for it to point at
        pts.append((f, (-60, 48, -20, 85, 10, 62, -8, 40)[i % 8] + rnd.uniform(-6, 6)))
    for f, t in pts:
        tank.set_needle(d, t, f)
    cam = seq.shot_cam(scene, s, pose((0.0, -0.08, 0.098), 97, 0.70, 0.12, lens=50, fstop=3.2), pose((0.0, -0.08, 0.098), 90, 0.63, 0.10))
    seq.labels(cam, s.a + 42, broken(s.text, "HOW MANY DIVES?", "NEVER WORKED OUT"), [W("how", s.a) - 14, W("how", s.a) + 6], hide=s.b, cut=True, x=0.0, y=0.41, size=0.076, small=1.0,
               near=0.0, name="dives", follow=True, **table_words(col))


# ============================================================================= desk_factor: shots 62, 63, 64


def scene_desk_factor(scene):
    import desk
    import desk_props as dp
    import papers as pp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.30, 0.10))
    z = D["top"]
    s62, s63, s64 = S(62), S(63), S(64)
    p = pp.factor_bars().at(0.0, -0.115, z + 0.0004, turn=-1.5)
    words = {o.data.body: o for o in p.root.children_recursive if o.type == "FONT"}
    goal = words[s62.text]                                   # the sheet's first line is shot 62's text
    head, why = s63.text.split(" (")
    shown, small = words[head], words[why.rstrip(")")]
    small.data.body = "(" + why
    for o, k in ((goal, 1.5), (shown, 1.5), (small, 1.35)):
        o.data.size *= k                                     # large enough for a phone
    small.data.materials[0] = dp.mat("ink")
    goal_bar, shown_bar = p["bars"]

    # ---- shot 62: the pinned tag comes back from the corner of the desk onto the sheet; the goal's bar is drawn
    k = 1.55
    tag = pp.factor_tag()
    tag.at(0.030, -0.158, z + 0.0016, turn=3)
    tag.root.scale = (k, k, k)
    seq.slide(tag.root, s62.a - 4, W("goal", s62.a) + 6, (0.42, 0.30, 0.0))
    pp.key_wipe(goal_bar, W("two", s62.a) - 4, W("quarter", s62.a) + 8)
    e2f.visible(goal_bar, W("two", s62.a) - 3, None)
    seq.cut_off(tag.root, s63.a)
    for o in (shown, small):
        seq.only([o], s63.a, CH.frames)
    seq.shot_cam(scene, s62, pose((0.012, -0.100, z), 95, 0.285, 0.385, lens=50, fstop=5.6), pose((0.002, -0.108, z), 90, 0.255, 0.350), clip=(0.03, 60.0), shift=-0.05)

    # ---- shot 63: what was shown: the short bar. Shot 64 goes on with the same picture and a slow calm camera
    pp.key_wipe(shown_bar, W("about", s63.a) - 8, W("one", s63.a, 2) + 2)
    e2f.visible(shown_bar, W("about", s63.a) - 7, None)
    corner = pp.factor_tag().at(0.082, -0.152, z + 0.0016, turn=3)
    seq.only([corner.root], s63.a, CH.frames)
    cam = seq.Cam(scene, "cam_63", lens=50, fstop=5.6, clip=(0.03, 60.0), shift=-0.05).cut(s63.a)
    cam.path([(s63.a, pose((-0.002, -0.104, z), 88, 0.285, 0.385, lens=50, fstop=5.6)),
              (s64.a + 20, pose((-0.002, -0.106, z), 90, 0.265, 0.362, lens=50, fstop=5.6)),
              (s64.last, pose((0.004, -0.102, z), 97, 0.310, 0.415, lens=50, fstop=5.6))])


# ============================================================================= the scenes

SCENES = [
    seq.Scene("lab_prepreg", (50,), scene_lab_prepreg, "LAB"),
    seq.Scene("tab_models", (51,), scene_tab_models, "TABLE"),
    seq.Scene("tank_models", (52, 53), scene_tank_models, "TABLE"),
    seq.Scene("desk_method", (54,), scene_desk_method, "DESK"),
    seq.Scene("lab_layers", (55, 57, 58), scene_lab_layers, "LAB"),
    seq.Scene("desk_keyfact", (56,), scene_desk_keyfact, "DESK"),
    seq.Scene("tank_test", (59, 60), scene_tank_test, "TABLE"),
    seq.Scene("tab_life", (61,), scene_tab_life, "TABLE"),
    seq.Scene("desk_factor", (62, 63, 64), scene_desk_factor, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
