"""Titan (video 15, photoreal remake), chapter 4 "The first hull, and the first warnings": shots 34-49, video frames
4381-6816 (2,436 frames).

Frames here are chapter-local (0 = video frame 4381; see seq.py). Eleven scenes, one .blend each:
  lab_chamber    LAB CHAMBER, the one-third scale model in the test chamber   shot 34 (showpiece: one crane move; the dial
                 climbs to 4,200 and stops, the model turns into a still red outline)
  lab_gap        LAB SLICE, a gap between two layers of the wall              shot 35
  desk_inspect   DESK, the badge and the inspection clipboard, the report     shots 36, 37
  desk_fired     DESK, the January 2018 page; the badge slides off            shot 38
  lab_swiss      LAB SWISS, a macro glide along the sawn-off ring             shot 39 (showpiece)
  desk_letter    DESK, the letter and its signatures, then its key line       shots 40, 41
  desk_class     DESK, the rule book, the price tag, two quote tags           shot 42
  sea_tropic     SEA TROPIC, the platform goes down into calm water           shot 43
  lab_crack      LAB HULL, ticks of sound on the cylinder, then the hairline  shots 44, 45
  desk_done      DESK, the badge and "DONE", then the unsigned form           shots 46, 47
  desk_cancel    DESK, two stamped papers, then the check card                shots 48, 49

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch04.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch04 --stills --jobs 1              # half-size stills of every shot
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch04 --stills --shot 34 --jobs 1

On-screen words are the timeline's `text` strings; " · " starts a new line and long lines are broken between words. In
the LAB and at SEA they are crisp mid-air labels that ride with the camera; on the DESK they are printed on the papers.

Built here, not in the sets: the ticks of sound (44), the hairline and the magnifier on its floor stand (45), the raking
light on the ring (39), the sign-off form with the whole sentence (47) and the small card under the badge (47).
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

CH = seq.chapter(4)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def curly(text):
    """The timeline's straight quotes as printed ones."""
    out, opening = "", True
    for c in text:
        if c == '"':
            out += "\u201c" if opening else "\u201d"
            opening = not opening
        else:
            out += c
    return out


def split(text, *lines):
    """A long on-screen text broken into lines between words; stops the build if the words differ from the timeline's."""
    assert " ".join(lines) == text.replace(" \u00b7 ", " "), (text, lines)
    return list(lines)


def wipe(objs, a, b, suffix, soft=0.004):
    """Ink that comes on from left to right in frames a..b. The objects must share an origin."""
    objs = objs if isinstance(objs, (list, tuple)) else [objs]
    bpy.context.view_layer.update()
    xs = [v[0] for o in objs for v in o.bound_box]
    mat = seq.add_reveal(seq.own_material(objs[0], suffix), "OBJECT", soft=soft)
    for o in objs[1:]:
        o.data.materials[0] = mat
    x0, x1 = min(xs) - 2 * soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a, x0), (b, x1)], linear=True)


def press(pp, stamp, a, b, suffix):
    """A stamp (papers' hidden "stamp" part) comes on in frames a..b."""
    pp.set_shown(stamp, True)
    wipe(list(stamp.children), a, b, suffix)


def dview(at, width, z, elev=60.0, az=90.0, lens=55, fstop=8.0):
    """A desk pose: `width` meters of the desk fill the picture around the desk point `at` (x, y)."""
    d = width * lens / 36.0
    return pose((at[0], at[1], z), az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def desk_cam(scene, s, p0, p1):
    return seq.shot_cam(scene, s, p0, p1, clip=(0.03, 60.0))


def resize(o, size, max_w, dp, body=None):
    """New letter size (and words) for a printed line, never wider than max_w."""
    if body is not None:
        o.data.body = body
    o.data.size = size
    dp.fit_width(o, max_w)
    return o


def line_card(pp, lines, size, pad=0.013, name="lines_card", w=None):
    """A card with lines of words in one size."""
    w = w or max(pp.measure(t, size) for t in lines) + 2 * pad
    pitch = size * 1.32
    h = size * 0.72 + pitch * (len(lines) - 1) + 2 * pad
    p = pp.sheet(name, w, h, "card", pp.T_CARD)
    y = h / 2 - pad - size * 0.72
    p["lines"] = []
    for t in lines:
        p["lines"].append(pp.T(p.root, t, size, 0.0, y, pp.T_CARD))
        y -= pitch
    return p


def desk_room(**kw):
    import desk
    import desk_props as dp
    import papers as pp
    D = desk.build_desk(None, dressing="back", **kw)
    return D, D["top"] + 0.0004, dp, pp


def glow_mat(name, color, strength):
    """Even light whose strength on each object is that object's own color alpha (key obj.color)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = nt.nodes[0]
    em, tr = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeBsdfTransparent")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    info, mix = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(info.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


LAB_L = dict(follow=True, edge=0.05)


# ============================================================================= lab_chamber: shot 34


def scene_lab_chamber(scene):
    import hull
    import lab
    import lab_parts as lp
    L = lab.build_lab("CHAMBER")
    M, col, g = L["M"], L["col"], L["chamber"]["gauge"]
    s = S(34)
    year, rest = s.text.split(" \u00b7 ")
    seq.val_keys(M["scr_plot_g"], "power", [(0, 0.3)])       # the wall monitor stands right behind the words
    # the dial is larger and sits lower on its riser than in the set, so that it reads and shares a picture with the model
    g["root"].scale = (1.3,) * 3
    g["root"].location.z -= 0.28
    g["root"].location.y -= 0.03

    # ---- the needle climbs from the first frames, a little unevenly like a pump, and stops at 4,200 on "imploded"
    f_fail = W("imploded", s.a)
    n0, n1 = s.a + 14, f_fail + 2
    rnd = random.Random(34)
    pts, steps = [(s.a, 0.0)], 18
    for i in range(steps + 1):
        u = i / steps
        v = 4200 * (u + (rnd.uniform(-0.012, 0.012) if 0 < i < steps else 0))
        pts.append((int(round(n0 + (n1 - n0) * u)), v))
    for f, v in pts:
        e2f.key(g["needle"], "rotation_euler", f, lp.gauge_angle(v), 1)

    # ---- the model turns into a still red outline (nothing breaks); the lamps in and over the chamber sink with it
    r0, r1 = f_fail, f_fail + 20
    for key in hull.MODEL_KEYS:
        seq.val_keys(M[key], "glass", [(s.a, 0.0), (r0, 0.0), (r1, 1.0)])
    for name, k in (("in_vessel", 0.10), ("key", 0.34), ("top", 0.30)):
        li = L["lights"][name].data
        seq.keys(li, "energy", [(r0 - 4, li.energy), (r1 + 14, li.energy * k)])

    # ---- one move: from beyond the left flange, low, in and around to the open side
    cam = seq.Cam(scene, "cam_34", lens=42, fstop=4.0, clip=(0.05, 200.0)).cut(s.a)
    cam.path([
        (s.a, pose((-0.20, 0.0, 1.62), 130, 5.9, 0.15, lens=42, fstop=4.0)),
        (f_fail - 10, pose((0.10, 0.0, 1.56), 86, 4.7, 0.62, lens=42, fstop=4.0)),
        (s.last, pose((0.20, 0.0, 1.52), 68, 4.05, 0.66, lens=42, fstop=4.0)),
    ])
    lines = split(rest, "\u2153-SCALE MODEL", "FAILS AT ~4,200 m")
    seq.labels(cam, s.last - 10, [year] + lines, [W("2016", s.a), W("one-third", s.a), f_fail + 8], x=0.44, y=0.41, size=0.095, small=0.84, gap=1.18, near=0.10,
               col=col, name="fails", **LAB_L)


# ============================================================================= lab_gap: shot 35


def scene_lab_gap(scene):
    import hull
    import lab
    L = lab.build_lab("SLICE")
    M, sl = L["M"], L["slice"]
    s = S(35)
    for a in sl["arrows"]:
        a.hide_render = a.hide_viewport = True
    f0, f1 = W("delamination", s.a) - 6, W("between", s.a) + 6
    for k in sl["bow"]:
        for f, v in ((s.a, 0.0), (f0, 0.0), (f1, 0.62), (s.last, 0.66)):
            k.value = v
            k.keyframe_insert("value", frame=f)
    seq.val_keys(M["h_gap"], "glow", [(s.a, 0.0), (f0, 0.0), (f1, 0.85)])
    cam = seq.shot_cam(scene, s, pose((0.175, 0.33, 1.58), 14, 1.75, 0.08, lens=50, fstop=4.0), pose((0.175, 0.35, 1.59), -8, 1.36, 0.16))
    seq.labels(cam, s.last, split(s.text, "DELAMINATION =", "LAYERS SEPARATING"), [W("delamination", s.a), W("separation", s.a)], x=-0.46, y=0.15, size=0.086, small=1.0,
               near=0.02, col=L["col"], name="delam", **LAB_L)


# ============================================================================= desk_inspect: shots 36, 37


def scene_desk_inspect(scene):
    D, z, dp, pp = desk_room(mug_at=(-0.44, 0.16))
    # ---- 36: the badge comes in, then the clipboard is filled in
    s = S(36)
    when, what = s.text.split(" \u00b7 ")
    l1, l2 = split(what, "INSPECTION OF", "HULL No. 1")
    cb = dp.clipboard(when, fields=(("", l1), ("", l2)), name="inspect_clip").at(0.035, -0.150, z, turn=-2)
    resize(cb["heading"], 0.0215, 0.166, dp)
    for i, (t, w) in enumerate(zip(cb["values"], ("inspected", "hull"))):
        resize(t, 0.0200, 0.158, dp)
        wipe(t, W(w, s.a) - 4, W(w, s.a) + 14, f"insp{i}")
    bd = pp.badge("DIRECTOR OF MARINE OPERATIONS").at(-0.185, -0.118, z, turn=4)
    bd.root.scale = (1.12,) * 3
    seq.slide(cb.root, s.a - 20, s.a + 14, (0.50, 0.03, 0.0))
    f = W("company's", s.a)
    seq.slide(bd.root, f - 6, f + 18, (-0.42, 0.02, 0.0))
    desk_cam(scene, s, dview((-0.062, -0.145), 0.50, z, 58, 92), dview((-0.066, -0.132), 0.455, z, 61, 88))
    # ---- 37: the report
    s = S(37)
    rp = pp.quote_sheet(curly(s.text), "", S(36).text, marked=False, size=0.0185, name="report37").at(0.45, -0.14, z, turn=2)
    pp.key_wipe(rp["bands"], W("very", s.a), W("porosity", s.a) + 14)
    desk_cam(scene, s, dview((0.45, -0.158), 0.335, z, 56, 95), dview((0.45, -0.152), 0.285, z, 62, 88))


# ============================================================================= desk_fired: shot 38


def scene_desk_fired(scene):
    D, z, dp, pp = desk_room(mug_at=(-0.44, 0.16))
    s = S(38)
    m = pp.month_page("JANUARY", 2018, (19, 23), s.text).at(-0.085, -0.105, z, turn=1.5)
    resize(m["note"], 0.0175, 0.210, dp)
    pp.set_shown(m["note"], True)
    f = W("fired", s.a)
    wipe(m["note"], W("he", s.a) - 2, f + 4, "fired")
    pp.key_draw(m["rings"][19], W("recorded", s.a), W("meeting", s.a) + 4)
    pp.key_draw(m["rings"][23], W("CEO", s.a) + 4, W("he", s.a))
    bd = pp.badge("DIRECTOR OF MARINE OPERATIONS").at(0.140, -0.120, z, turn=-7)
    pp.key_move(bd.root, f - 6, f + 20, dx=0.36, dy=-0.03, turn=-16)
    desk_cam(scene, s, dview((0.015, -0.130), 0.455, z, 60, 92), dview((0.010, -0.142), 0.440, z, 62, 88))


# ============================================================================= lab_swiss: shot 39


def scene_lab_swiss(scene):
    import hull
    import lab
    L = lab.build_lab("SWISS")
    M, col = L["M"], L["col"]
    s = S(39)
    C = Vector(lab.SWISS_AT)
    yf = C.y - 0.055                                        # the sawn face

    def on(a, r=0.775):
        """A point on the face, a degrees from the top toward +X."""
        return (C.x + r * math.sin(rad(a)), yf, C.z + r * math.cos(rad(a)))

    # the walls of the holes are black in the set; here a raking light has to find them
    for n in M["h_hole"].node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = (0.085, 0.060, 0.036, 1)
            n.inputs["Roughness"].default_value = 0.55
            n.inputs["Specular IOR Level"].default_value = 0.4
    for name, k in (("bench_key", 0.40), ("bench_top", 0.6)):
        L["lights"][name].data.energy *= k
    # a small lamp skims the face and travels ahead of the camera: each hole's far wall lights up as it passes
    rake = e2f.area_light("rake", on(-60, 1.1), on(0), (0.08, 0.08), 45.0, (1.0, 0.88, 0.72), col)
    rake.visible_camera = rake.visible_glossy = False      # (no hot spots on the sawn face)
    for f, a in ((s.a, 20.0), (s.a + 60, -4.0), (s.a + 115, -34.0), (s.last, -58.0)):
        p = Vector(on(a, 1.18)) + Vector((0, -0.17, 0))
        q = Vector(on(a + 26))
        rake.location = p
        rake.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler()
        rake.keyframe_insert("location", frame=f)
        rake.keyframe_insert("rotation_euler", frame=f)

    f_q = W("like", s.a)
    cam = seq.Cam(scene, "cam_39", lens=60, fstop=8.0, clip=(0.02, 200.0)).cut(s.a)
    cam.path([
        (s.a, pose(on(62), 40, 0.40, -0.06, lens=60, fstop=4.0)),
        (s.a + 62, pose(on(36), 52, 0.44, 0.04, lens=60, fstop=4.0)),
        (f_q - 6, pose(on(4, 0.72), 68, 0.80, 0.08, lens=60, fstop=5.0)),
        (s.last, pose(on(-8, 0.62), 77, 1.10, 0.06, lens=60, fstop=5.6)),
    ])
    quote, src = s.text.split(" \u00b7 ")
    seq.labels(cam, s.last - 6, [curly(quote), src], [f_q, f_q + 14], x=0.04, y=-0.02, size=0.095, small=0.70, near=0.02, col=col, name="swiss", **LAB_L)


# ============================================================================= desk_letter: shots 40, 41


def scene_desk_letter(scene):
    D, z, dp, pp = desk_room(mug_at=(-0.36, 0.13))
    s, t = S(40), S(41)
    when, quote = s.text.split(" \u00b7 ")
    x, y = 0.02, -0.150
    lt = pp.signed_letter().at(x, y, z, turn=0)
    r, zt = lt.root, pp.T_SHEET
    full = 0.216 - 0.036
    resize(lt["date"], 0.0175, full, dp, when)
    resize(lt["concern"], 0.0190, full, dp, curly(quote))
    key = lt["lines"][0]
    resize(key, 0.0190, full, dp, curly(t.text))
    cy, ky = lt["concern"].location.y, key.location.y
    for b in list(lt["bands"]):
        bpy.data.objects.remove(b, do_unlink=True)

    def band(o, y0):
        a, b, _, _ = dp.text_box(o)
        a, b = a + o.location.x, b + o.location.x
        h = o.data.size
        return pp.hidden(pp.band(r, a - 0.003, b + 0.003, y0 - h * 0.22, y0 + h * 0.90, zt))

    pp.key_wipe(band(lt["concern"], cy), W("unanimous", s.a) - 2, W("concern", s.a) + 10)
    pp.key_wipe(band(key, ky), W("from", t.a) - 2, W("catastrophic", t.a) + 14)
    pp.key_draw(lt["signatures"], W("dozens", s.a) - 6, W("letter", s.a) + 10)
    desk_cam(scene, s, dview((x, y - 0.008), 0.440, z, 64, 93), dview((x, y + 0.022), 0.330, z, 64, 88))
    desk_cam(scene, t, dview((x, y + ky - 0.010), 0.285, z, 56, 86), dview((x, y + ky - 0.008), 0.235, z, 60, 93))


# ============================================================================= desk_class: shot 42


def scene_desk_class(scene):
    D, z, dp, pp = desk_room(mug_at=(-0.44, 0.17))
    s = S(42)
    a, b = s.text.split(" \u00b7 ")
    head, q1 = a.split(": ")
    head += ":"
    bk = pp.rule_book("RULE BOOK").at(-0.165, -0.105, z, turn=5)
    pt = pp.price_tag().at(-0.120, -0.158, z + 0.0312, turn=-9)
    pt.root.scale = (1.25,) * 3
    x = 0.085
    cc = pp.cross_card(head).at(x, -0.040, z, turn=-1.5)
    cc.root.scale = (1.45,) * 3
    t1 = pp.quote_tag(curly(q1), "tag1").at(x + 0.004, -0.124, z, turn=1.5)
    t2 = pp.quote_tag(curly(b), "tag2").at(x - 0.006, -0.188, z, turn=-1.5)
    for t in (t1, t2):
        t.root.scale = (1.40,) * 3
    f1, f2 = W("too", s.a), W("not", s.a)
    seq.slide(pt.root, W("checked", s.a) - 4, W("rule", s.a) + 6, (-0.36, -0.10, 0.0))
    seq.slide(t1.root, f1 - 12, f1 + 6, (0.42, 0.0, 0.0))
    seq.slide(t2.root, f2 - 12, f2 + 6, (0.42, 0.0, 0.0))
    pp.key_draw(cc["cross"], W("doable", s.a) + 2, W("doable", s.a) + 16)
    desk_cam(scene, s, dview((-0.035, -0.135), 0.520, z, 56, 95), dview((-0.032, -0.138), 0.470, z, 60, 88))


# ============================================================================= sea_tropic: shot 43


def scene_sea_tropic(scene):
    import sea
    st = sea.build_sea("TROPIC")
    s = S(43)
    beat = s.beats[0]
    root = st["platform"]["root"]
    # the platform rides the swell; its parent lowers it until the deck is just awash
    down = e2f.empty("lowering", (0, 0, 0), st["col"])
    root.parent = down
    sea.float_on_sea(st, root, s.a, s.last)
    seq.keys(down, "location", [(s.a, (0, 0, 0.42)), (s.last, (0, 0, -0.26))], linear=True)
    cam = seq.shot_cam(scene, s, pose((0.3, 0.0, 1.75), 62, 14.0, 1.5, lens=35), pose((0.3, 0.0, 1.65), 46, 11.6, 1.2), clip=sea.CLIP)
    print("CLEARANCE", round(sea.clearance(st, cam.rig.cam, s.a, s.last), 2))
    lines = split(s.text, "HULL No. 1", "WENT DIVING ANYWAY")
    kw = dict(col=st["col"], follow=True, edge=0.06, near=0.5)
    seq.labels(cam, s.last, lines, [W("first", s.a), W("went", s.a)], hide=beat.f + 2, x=0.0, y=0.39, size=0.080, small=1.0, name="anyway", **kw)
    seq.labels(cam, s.last, beat.text, beat.f + 3, x=0.0, y=0.34, size=0.125, name="dives", **kw)


# ============================================================================= lab_crack: shots 44, 45

CRACK_X, CRACK_TH = 0.10, -58.0        # where the hairline is: x along the hull, degrees around it from the top (- = camera side)


def scene_lab_crack(scene):
    import hull
    import lab
    L = lab.build_lab("HULL")
    M, col = L["M"], L["col"]
    R = hull.R_OUT
    seq.val_keys(M["scr_plot_g"], "power", [(0, 0.25)])      # the wall monitor stands right behind the words

    def skin(x, arc, lift=0.002, th=0.0):
        """The point x along the hull and `arc` meters around it from the angle th (degrees)."""
        t = rad(th) + arc / R
        return Vector((x, (R + lift) * math.sin(t), lab.AXIS_Z + (R + lift) * math.cos(t)))

    def ribbon(name, x, th, r, a0, a1, w, mat):
        """An arc (radius r, angles a0..a1) drawn on the cylinder's skin around (x, th)."""
        n = max(6, int(abs(a1 - a0) / 6))
        vs, fs = [], []
        for i in range(n + 1):
            a = rad(a0 + (a1 - a0) * i / n)
            for q in (r - w / 2, r + w / 2):
                vs.append(tuple(skin(x + q * math.cos(a), q * math.sin(a), 0.003, th)))
            if i:
                k = 2 * i
                fs.append((k - 2, k - 1, k + 1, k))
        me = bpy.data.meshes.new(name)
        me.from_pydata(vs, [], fs)
        me.materials.append(mat)
        return seq.camera_only(e2f.link(bpy.data.objects.new(name, me), col))

    # ---- 44: ticks of sound: a point of light and two pairs of short arcs, "((.))", here and there along the cylinder
    s = S(44)
    tick = glow_mat("sound_tick", (1.0, 0.62, 0.22), 2.6)
    f0, f1 = W("people", s.a), s.last - 6
    spots = [(-0.55, -42), (0.42, -62), (-0.12, -30), (0.80, -36), (-0.82, -66), (0.12, -72), (-0.38, -74), (0.62, -24), (-0.90, -34), (0.30, -44), (-0.20, -56), (0.86, -68)]
    for i, (x, th) in enumerate(spots):
        t = int(round(f0 + (f1 - 14 - f0) * (i / (len(spots) - 1)) ** 0.8))
        for k, r in enumerate((0.0, 0.066, 0.118)):
            arcs = [(0, 360)] if k == 0 else [(-42, 42), (138, 222)]
            for j, (a0, a1) in enumerate(arcs):
                o = ribbon(f"tick_{i}_{k}_{j}", x, th, r or 0.010, a0, a1, 0.020 if k == 0 else 0.0105, tick)
                f = t + 4 * k
                top = (1.0, 0.95, 0.7)[k]
                seq.keys(o, "color", [(f, (1, 1, 1, 0)), (f + 3, (1, 1, 1, top)), (f + 14, (1, 1, 1, top)), (f + 34, (1, 1, 1, 0))])
                e2f.visible(o, f, min(s.b, f + 35))
    cam = seq.shot_cam(scene, s, pose((0.10, 0, 1.52), 82, 5.2, 0.95, lens=45, fstop=5.6), pose((0.10, 0, 1.54), 70, 4.5, 1.05))
    a, b = s.text.split(" \u00b7 ")
    seq.labels(cam, s.last, [a, b], [W("2019", s.a), W("cracking", s.a) - 2], x=0.0, y=0.40, size=0.080, small=1.0, near=0.45, col=col, name="sounds", **LAB_L)

    # ---- 45: the big lamps, mirrored in the hull and in the magnifier, step down on the cut; a lamp without a mirror
    #      image takes over
    for name, k in (("key", 0.10), ("top", 0.12), ("rim", 0.6)):
        li = L["lights"][name].data
        seq.step(li, "energy", S(45).a, li.energy, li.energy * k)
    fill = e2f.area_light("crack_fill", (-1.3, -2.6, 3.2), (CRACK_X, -0.7, 1.6), (0.8, 0.8), 0.0, (1.0, 0.95, 0.88), col)
    fill.visible_camera = fill.visible_glossy = fill.visible_transmission = False
    seq.step(fill.data, "energy", S(45).a, 0.0, 170.0)

    # ---- the hairline draws along the cylinder; a magnifier on a floor stand swings over it
    s = S(45)
    rnd = random.Random(45)
    pts, n = [], 90
    y = 0.0
    for i in range(n + 1):
        y += rnd.uniform(-0.0042, 0.0042) - y * 0.06
        pts.append(skin(CRACK_X - 0.27 + 0.50 * i / n, y, 0.0012, CRACK_TH))
    cu = bpy.data.curves.new("hairline", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(n)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
        p.radius = 1.0
    cu.bevel_depth, cu.bevel_resolution = 0.0011, 1
    cu.bevel_factor_mapping_end = "SPLINE"
    cu.materials.append(seq.flat_mat("hairline_gold", (1.0, 0.62, 0.16), 2.4))
    crack = e2f.link(bpy.data.objects.new("hairline", cu), col)
    crack.visible_shadow = False
    seq.only([crack], s.a, s.b)
    seq.keys(cu, "bevel_factor_end", [(s.a + 10, 0.0), (W("hairline", s.a), 1.0)])

    mid = skin(CRACK_X, 0, 0.0, CRACK_TH)
    nrm = Vector((0, math.sin(rad(CRACK_TH)), math.cos(rad(CRACK_TH))))
    lens_at = mid + nrm * 0.17
    post = Vector((CRACK_X + 0.62, lens_at.y - 0.36, 0.0))
    arm = e2f.empty("mag_arm", (post.x, post.y, lens_at.z), col)
    bright, dark = M["h_bright"], M["h_dark"]

    def rod(name, p, q, r, mat, parent=None):
        """A round bar between two world points."""
        o = e2f.lathe(name, [(0, 0), (0, r), ((q - p).length, r), ((q - p).length, 0)], 20, col, [mat])
        o.rotation_euler = (q - p).to_track_quat("X", "Z").to_euler()
        o.location = p
        if parent:
            seq.reparent(o, parent)
        return o

    base = e2f.lathe("mag_base", [(0, 0), (0, 0.17), (0.02, 0.17), (0.03, 0.15), (0.03, 0)], 48, col, [dark])
    base.rotation_euler = (0, -math.pi / 2, 0)
    base.location = post
    rod("mag_post", post, Vector((post.x, post.y, lens_at.z + 0.06)), 0.012, bright)
    hub = Vector((post.x, post.y, lens_at.z))
    rod("mag_hub", hub - Vector((0, 0, 0.03)), hub + Vector((0, 0, 0.03)), 0.022, dark, arm)
    rl = 0.135
    edge = lens_at + (hub - lens_at - nrm * (hub - lens_at).dot(nrm)).normalized() * (rl + 0.008)
    rod("mag_bar", hub, edge, 0.0075, bright, arm)
    face = nrm.to_track_quat("X", "Z").to_euler()
    ring = e2f.lathe("mag_ring", [(-0.012, rl - 0.002), (-0.012, rl + 0.012), (0.012, rl + 0.012), (0.012, rl - 0.002)], 96, col, [bright], bevel=0.002)
    # a real lens: two shallow caps; it enlarges what lies under it about 1.5 times
    Rc, prof = 0.50, []
    h = Rc - math.sqrt(Rc * Rc - rl * rl)
    for i in range(13):
        r = rl * i / 12
        prof.append((-(0.002 + h - (Rc - math.sqrt(Rc * Rc - r * r))), r))
    prof += [(-x, r) for x, r in reversed(prof)]
    clear = e2f.mat_glass("mag_lens", tint=(0.97, 0.99, 1.0), ior=1.5)
    glass = e2f.lathe("mag_glass", prof, 96, col, [clear], smooth_angle=60)
    glass.visible_shadow = False
    for o in (ring, glass):
        o.rotation_euler, o.location = face, lens_at
        seq.reparent(o, arm)
    f_on = W("found", s.a) + 8
    seq.keys(arm, "rotation_euler", [(s.a - 6, (0, 0, rad(62))), (f_on, (0, 0, 0))])
    seq.only([arm] + [bpy.data.objects[k] for k in ("mag_base", "mag_post")], s.a, s.b)
    cam = seq.shot_cam(scene, s, pose((CRACK_X + 0.02, mid.y, mid.z + 0.03), 102, 1.75, 0.78, lens=50, fstop=5.6), pose((CRACK_X + 0.01, mid.y, mid.z + 0.05), 93, 1.40, 0.66))
    seq.labels(cam, s.last, s.text, W("hairline", s.a) - 2, x=0.0, y=0.37, size=0.095, near=0.02, col=col, name="hairline_label", **LAB_L)


# ============================================================================= desk_done: shots 46, 47


def signoff(dp, pp, lines, name="signoff"):
    """The sign-off form with the shot's whole sentence: `lines[0]` is a stamp (p["stamp"]), the rest the form's heading;
    under them typed lines and an empty signature line."""
    w, h = 0.235, 0.190
    p = pp.sheet(name, w, h)
    r, z = p.root, pp.T_SHEET
    x0, x1 = -w / 2 + 0.016, w / 2 - 0.016
    p["stamp"] = pp.stamp_on(r, lines[0], -0.026, h / 2 - 0.029, z, 0.0215, 0.0)
    y = h / 2 - 0.071
    for t in lines[1:]:
        o = pp.T(r, t, 0.0205, x0, y, z, align="LEFT", max_w=x1 - x0)
        y -= 0.0205 * 1.25
    y += 0.0145
    pp.rule(r, x0, x1, y, z, 0.0012)
    pp.bars_text(r, x0, x1, y - 0.010, y - 0.034, z, seed=47)
    y = -h / 2 + 0.026
    pp.rule(r, x0, x1, y, z, 0.0010)
    pp.T(r, "X", 0.013, x0 + 0.004, y + 0.004, z, align="LEFT")
    return p


def scene_desk_done(scene):
    D, z, dp, pp = desk_room(mug_at=(-0.46, 0.17))
    s, t = S(46), S(47)
    bx, by = -0.170, -0.120
    k = 1.15
    beat = t.beats[0]
    under = line_card(pp, split(beat.text, "LET GO", "SHORTLY AFTER"), 0.0175, pad=0.012, name="let_go").at(bx, by, z, turn=3)
    seq.only([under.root], t.a, t.b)
    bd = pp.badge("DIRECTOR OF ENGINEERING").at(bx, by, z + 0.0008, turn=3)
    bd.root.scale = (k,) * 3
    # ---- 46
    tag = pp.quote_tag(curly(s.text), "done_tag").at(bx + 0.140, by - 0.002, z + 0.0004, turn=-5)
    tag.root.scale = (1.75,) * 3
    f = W("hull", s.a)
    seq.slide(tag.root, f - 4, f + 14, (0.34, 0.03, 0.0))
    seq.only([tag.root], f - 4, s.b)
    desk_cam(scene, s, dview((bx + 0.045, by - 0.008), 0.385, z, 56, 94), dview((bx + 0.055, by - 0.010), 0.340, z, 60, 88))
    # ---- 47: the form comes in; it is stamped; the badge slides off the desk and leaves the card that lay under it
    lines = split(t.text, "NO SIGN-OFF", "FOR THE 2019", "TITANIC TRIP")
    form = signoff(dp, pp, lines).at(0.070, -0.125, z, turn=-1.5)
    seq.slide(form.root, t.a - 14, t.a + 10, (0.50, 0.0, 0.0))
    seq.only([form.root], t.a, t.b)
    wipe(list(form["stamp"].children), W("not", t.a) - 2, W("off", t.a) + 4, "nosign")
    f = W("let", t.a)
    pp.key_move(bd.root, f - 6, f + 22, dx=-0.36, dy=-0.05, turn=20)
    desk_cam(scene, t, dview((-0.030, -0.142), 0.510, z, 58, 92), dview((-0.026, -0.140), 0.475, z, 61, 88))


# ============================================================================= desk_cancel: shots 48, 49


def scene_desk_cancel(scene):
    D, z, dp, pp = desk_room(mug_at=(-0.46, 0.17))
    s = S(48)
    tp = pp.trip_page("2019").at(-0.135, -0.105, z, turn=3)
    hr = pp.hull_record().at(0.085, -0.115, z, turn=-3)
    f = W("canceled", s.a)
    press(pp, tp["stamp"], f - 2, f + 7, "cancel")
    f = W("scrapped", s.a)
    press(pp, hr["stamp"], f - 4, f + 5, "scrap")
    desk_cam(scene, s, dview((-0.028, -0.128), 0.480, z, 58, 93), dview((-0.025, -0.128), 0.455, z, 61, 88))
    s = S(49)
    ck = pp.check_card().at(0.50, -0.130, z, turn=1)
    f = W("worked", s.a)
    pp.key_draw(ck["tick"], f - 2, f + 12)
    f = W("Once", s.a)
    pp.set_shown(ck["once"], True)
    wipe(ck["once"], f - 1, f + 6, "once")
    desk_cam(scene, s, dview((0.50, -0.144), 0.320, z, 58, 93), dview((0.50, -0.142), 0.275, z, 62, 89))


# ============================================================================= the scenes

SCENES = [
    seq.Scene("lab_chamber", (34,), scene_lab_chamber, "LAB"),
    seq.Scene("lab_gap", (35,), scene_lab_gap, "LAB"),
    seq.Scene("desk_inspect", (36, 37), scene_desk_inspect, "DESK"),
    seq.Scene("desk_fired", (38,), scene_desk_fired, "DESK"),
    seq.Scene("lab_swiss", (39,), scene_lab_swiss, "LAB"),
    seq.Scene("desk_letter", (40, 41), scene_desk_letter, "DESK"),
    seq.Scene("desk_class", (42,), scene_desk_class, "DESK"),
    seq.Scene("sea_tropic", (43,), scene_sea_tropic, "SEA"),
    seq.Scene("lab_crack", (44, 45), scene_lab_crack, "LAB"),
    seq.Scene("desk_done", (46, 47), scene_desk_done, "DESK"),
    seq.Scene("desk_cancel", (48, 49), scene_desk_cancel, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
