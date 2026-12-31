"""Titan (video 15, photoreal remake), chapter 11 "What the hull showed": shots 125-134, video frames 17564-18963
(1400 frames).

Frames here are chapter-local (0 = video frame 17564; see seq.py). Four scenes, one .blend each:
  desk_trays   DESK, the report opens beside two labeled trays                     shot 125
  lab_sample   LAB, one unbroken macro move along the wall sample (SHOWPIECE)      shots 126-131
  desk_cause   DESK, the probable cause, then its two empty fields                 shots 132, 133
  lab_buckle   LAB, the wall slice: the separated inner layers bow inward          shot 134

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch11.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch11 --stills --jobs 1      # half-size stills of every shot

lab_sample: positions are written in the sample's own coordinates, X = along the block, Y = depth (its sawn face is
y = FACE), Z = up from its underside; at() makes world points. What this file adds to the set there:
  - layer 5 is rebuilt with a finer grid: real ripples on its skin (shape key, flattened under the grinder) and a
    machined seat at its left end, filled by a strip that the cutter removes (shot 128)
  - a height gauge with two jaws (127), a titanium channel on a slide and a milling cutter (128), a grinder (129),
    thin glowing sheets inside the two open joints (130), a card tag on a string (131), a taller-legged stand
  - the words ride in "huds": empties on the camera, scaled every frame so the letters stand just in front of the
    focus point (sharp at any aperture) and in front of whatever is nearest behind them.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import seq  # noqa: E402  (first: it puts New Glenn's folder on the path)
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(11)
S = CH.shot
W = CH.W
rad = math.radians


def desk_pose(target, width, elev, az=90.0, lens=55, fstop=None):
    """A pose from which `width` meters of the desk fill the frame at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


# ============================================================================= desk_trays: shot 125


def scene_desk_trays(scene):
    import desk
    import papers as pp
    D = desk.build_desk(None, dressing="back")
    z = D["top"]
    s = S(125)
    assert s.text == "HULL PIECES · MANUFACTURING OFFCUTS"          # printed on the trays' cards
    rp = pp.ntsb_report(open_deg=0.0)
    rp.at(-0.235, -0.11, z + 0.0004, 3)
    pp.specimen_tray("hull").at(0.0, -0.09, z, 0)
    pp.specimen_tray("offcuts").at(0.245, -0.09, z, 0)
    pp.key_open(rp, W("Then") + 14, W("NTSB") + 6)
    cam = seq.Cam(scene, "cam_125", lens=55, fstop=8, clip=(0.03, 60.0), shift=-0.07)
    cam.cut(s.a)
    cam.path([(s.a, desk_pose((-0.215, -0.10, z), 0.60, 60, 92)),
              (W("NTSB"), desk_pose((-0.185, -0.105, z), 0.60, 59, 91)),
              (W("looked") + 14, desk_pose((0.092, -0.115, z), 0.60, 54, 90)),
              (s.last, desk_pose((0.122, -0.120, z), 0.535, 52, 88))])


# ============================================================================= lab_sample: shots 126-131

LENS = 60
TRIM = 0.008                       # how much too thick the wall is, and what the cutter takes off
CUT_R = 0.024                      # the cutter's radius
SEAT_X, CUT_END = -0.203, -0.222   # the seat's shoulder; where the cutter stops
FACE = -0.07


def bar(name, col, mats, xs, z0, z1, ny=8, top=None):
    """A long bar like hull._grid_bar's, but with stations xs and ny strips across its top. top(x, y) -> its height.
    Material slots: 0 sawn faces, 1 top, 2 bottom."""
    bm = bmesh.new()
    d = -FACE
    top = top or (lambda x, y: z1)
    ys = [-d + 2 * d * k / ny for k in range(ny + 1)]
    rows = [[bm.verts.new((x, -d, z0))] + [bm.verts.new((x, y, top(x, y))) for y in ys] + [bm.verts.new((x, d, z0))] for x in xs]
    m = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(m):
            j = (i + 1) % m
            f = bm.faces.new((a[i], a[j], b[j], b[i]))
            f.material_index = 0 if i in (0, m - 2) else 2 if i == m - 1 else 1
    bm.faces.new(rows[0]).material_index = 0
    bm.faces.new(list(reversed(rows[-1]))).material_index = 0
    return e2f._finish(name, bm, col, 40, 0.0, mats)


def top_layer(col, M, root):
    """Layer 5 with ripples (shape key "ripple"), the joint's opening (key "open") and the seat at its left end."""
    import hull
    pitch = hull.S_LAY + hull.S_FILM
    z0, z1 = 4 * pitch + 0.0001, 4 * pitch + hull.S_LAY - 0.0001
    n = 400
    xs = sorted({round(hull.SAMPLE_X0 + 0.6 * k / n, 6) for k in range(n + 1)} | {SEAT_X - 0.0002, SEAT_X})
    o = bar("sample_layer_5", col, [M["h_block"], M["h_blocktop"], M["h_adhesive"]], xs, z0, z1,
            top=lambda x, y: z1 - TRIM if x < SEAT_X - 1e-6 else z1)
    for p in o.data.polygons:                                          # the seat's floor is bare machined wall
        if p.material_index == 1 and p.center.x < SEAT_X:
            p.material_index = 0
    hull._store_rest(o)
    k_open = hull._open_key(o, up=0.0065)
    k = o.shape_key_add(name="ripple")
    for v, kd in zip(o.data.vertices, k.data):
        x, y, z = v.co
        if z > z1 - 1e-6:
            env = math.exp(-((x - hull.X_WRINKLE) / 0.034) ** 2) * min(1.0, max(0.0, (0.045 - y) / 0.05))
            kd.co = (x, y, z + env * (0.0010 + 0.0013 * math.sin(2 * math.pi * (x - hull.X_WRINKLE) / 0.021 + 6.0 * y)))
    o.parent = root
    return o, k_open, k


def excess_strip(col, M, root, f0, f1):
    """The part of the wall that is too thick, on top of the seat; the cutter eats it from the left in frames f0..f1.
    Returns the cutter's x at f0 and f1."""
    import hull
    z1 = hull.SAMPLE_H - 0.0001
    zb = z1 - TRIM + 0.00002
    n = 10
    run = math.sqrt(CUT_R ** 2 - (CUT_R - TRIM) ** 2)
    x0 = hull.SAMPLE_X0
    zs = [zb + (z1 - zb) * i / n for i in range(n + 1)]

    def edge(xc, z):
        return max(x0, xc + math.sqrt(max(0.0, CUT_R ** 2 - (CUT_R - (z - zb)) ** 2)))

    d = -FACE
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for x, y in ((x0, -d), (SEAT_X - 0.00005, -d), (SEAT_X - 0.00005, d), (x0, d))] for z in zs]
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1]).material_index = 1
    o = e2f._finish("sample_excess", bm, col, 40, 0.0, [M["h_block"], M["h_blocktop"]])
    hull._store_rest(o)
    o.parent = root
    o.shape_key_add(name="Basis")
    a, b = x0 - run, CUT_END
    stops = [a, a + run * 0.33, a + run * 0.66, x0, b]
    fr = [f0 + (f1 - f0) * (x - a) / (b - a) for x in stops]
    ks = []
    for x in stops[1:]:
        k = o.shape_key_add(name=f"cut_{x:.3f}")
        for v, kd in zip(o.data.vertices, k.data):
            if v.co.x < x0 + 1e-5:
                kd.co = (edge(x, v.co.z), v.co.y, v.co.z)
        ks.append(k)
    for i, k in enumerate(ks):
        pts = [(fr[i], 0.0), (fr[i + 1], 1.0)] + ([(fr[i + 2], 0.0)] if i + 2 < len(fr) else [])
        for f, v in pts:
            k.value = v
            k.keyframe_insert("value", frame=f)
    seq.set_linear(o.data.shape_keys)
    return a, b


def ring_channel(col, M, root):
    """A straight piece of the titanium ring's channel on a slide. Origin: the channel's inner end wall, at the height
    of the sample's underside; the lips point along +X."""
    import hull
    from engine_parts import Parts
    e = e2f.empty("channel", (0, 0, 0), col)
    e.parent = root
    slot0, slot1 = -0.0006, hull.SAMPLE_H - TRIM + 0.0006
    lip, th, web = 0.073, 0.020, 0.040
    # the C-shaped section, extruded along Y
    sec = [(-web, slot0 - th), (lip, slot0 - th), (lip, slot0), (0, slot0), (0, slot1), (lip, slot1), (lip, slot1 + th), (-web, slot1 + th)]
    bm = bmesh.new()
    y0, y1 = FACE - 0.006, -FACE + 0.006
    a = [bm.verts.new((x, y0, z)) for x, z in sec]
    b = [bm.verts.new((x, y1, z)) for x, z in sec]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(sec)):
        j = (i + 1) % len(sec)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    o = e2f._finish("channel_ti", bm, col, 40, 0.0012, [M["h_ti_plain"]])
    o.parent = e
    P = Parts()
    P.box("h_dark", (0.10, 0.10, 0.055), (-0.045, 0, slot0 - th - 0.0275))
    P.box("h_steel", (0.12, 0.12, 0.010), (-0.045, 0, -0.082))
    P.finish("channel_foot", col, M, e, bevel={"h_dark": 0.002, "h_steel": 0.0015})
    R = Parts()
    R.box("h_stand", (0.50, 0.050, 0.012), (-0.58, 0, -0.0935))
    R.finish("channel_rail", col, M, root, bevel={"h_stand": 0.0012})
    return e


def mill_cutter(col, M, root):
    """A plain milling cutter: a toothed drum lying along Y, its arm going up behind the sample. Origin: the drum's axis."""
    from engine_parts import Parts
    e = e2f.empty("cutter", (0, 0, 0), col)
    e.parent = root
    drum = e2f.empty("cutter_drum", (0, 0, 0), col)
    drum.parent = e
    n = 14
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        pts += [(CUT_R, t), (CUT_R * 0.985, t + 0.12), (CUT_R * 0.80, t + 0.16), (CUT_R * 0.86, t + 0.34)]
    bm = bmesh.new()
    a = [bm.verts.new((r * math.cos(t), FACE - 0.004, r * math.sin(t))) for r, t in pts]
    b = [bm.verts.new((r * math.cos(t), -FACE + 0.004, r * math.sin(t))) for r, t in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    o = e2f._finish("cutter_teeth", bm, col, 25, 0.0, [M["h_bright"]])
    o.parent = drum
    P = Parts()
    P.cyl("h_dark", (0, FACE - 0.009, 0), (0, FACE - 0.003, 0), 0.010, 28)
    P.cyl("h_steel", (0, FACE - 0.013, 0), (0, FACE - 0.009, 0), 0.006, 6)
    P.finish("cutter_hub", col, M, drum)
    A = Parts()
    A.cyl("h_steel", (0, 0.07, 0), (0, 0.13, 0), 0.009, 24)
    A.box("h_dark", (0.050, 0.040, 0.60), (0, 0.145, 0.27))
    A.finish("cutter_arm", col, M, e, bevel={"h_dark": 0.003})
    return e, drum


def height_gauge(col, M, root):
    """Two flat jaws on an upright rule that stands on the bench. Origin: the rule's foot line on the sample's face.
    Returns (stand, lower jaw, upper jaw): a jaw's z is the height of its measuring edge."""
    import hull
    from engine_parts import Parts
    e = e2f.empty("gauge", (0, 0, 0), col)
    e.parent = root
    y = FACE - 0.0042
    P = Parts()
    P.box("h_dark", (0.046, 0.060, 0.020), (0.012, y - 0.004, -0.090))
    P.box("h_bright", (0.011, 0.0035, 0.215), (0.008, y - 0.0016, 0.025))
    for k in range(64):                                               # the rule's marks, 2 mm apart
        P.box("h_black", (0.0060 if k % 5 == 0 else 0.0032, 0.0002, 0.00028), (0.0133 - (0.0030 if k % 5 == 0 else 0.0016), y - 0.0034, 0.004 + 0.002 * k))
    P.finish("gauge_body", col, M, e, bevel={"h_dark": 0.0015})
    jaws = []
    for name, s in (("gauge_low", -1), ("gauge_high", 1)):
        j = e2f.empty(name, (0, 0, 0), col)
        j.parent = e
        J = Parts()
        J.box("h_bright", (0.034, 0.0026, 0.0030), (-0.0145, FACE - 0.0023, s * 0.0015))
        J.box("h_steel", (0.017, 0.0050, 0.0085), (0.008, y - 0.0018, s * 0.0043))
        J.cyl("h_steel", (0.0165, y - 0.0018, s * 0.0043), (0.0215, y - 0.0018, s * 0.0043), 0.0026, 16)
        J.finish(name + "_m", col, M, j, bevel={"h_bright": 0.0003, "h_steel": 0.0006})
        jaws.append(j)
    return e, jaws[0], jaws[1]


def grinder(col, M, root):
    """A flat grinding disc on a plain hand tool without a maker's name. Origin: the middle of the disc's underside."""
    from engine_parts import Parts
    e = e2f.empty("grinder", (0, 0, 0), col)
    e.parent = root
    disc = e2f.empty("grinder_disc", (0, 0, 0), col)
    disc.parent = e
    M["grind_disc"] = e2f.mat_plain("grind_disc", (0.040, 0.030, 0.026), rough=0.75)
    P = Parts()
    P.lathe("grind_disc", [(0.0, 0.0), (0.0, 0.066), (0.0035, 0.066), (0.0060, 0.030), (0.0060, 0.0)], (0, 0, 0), (0, 0, 1), 72)
    for k in range(12):
        t = 2 * math.pi * k / 12
        P.box("h_stand", (0.006, 0.0025, 0.0006), (0.050 * math.cos(t), 0.050 * math.sin(t), 0.0049))
    P.cyl("h_steel", (0, 0, 0.006), (0, 0, 0.012), 0.013, 6)
    P.finish("grinder_disc_m", col, M, disc)
    B = Parts()
    B.cyl("h_steel", (0, 0, 0.008), (0, 0, 0.020), 0.010, 24)
    B.lathe("h_dark", [(0, 0), (0, 0.022), (0.022, 0.026), (0.040, 0.022), (0.043, 0.0)], (0, 0, 0.018), (0, 0, 1), 40)
    B.lathe("h_pad", [(0.018, 0), (0.018, 0.018), (0.060, 0.025), (0.250, 0.025), (0.262, 0.016), (0.262, 0)], (0, 0, 0.040), (0, 1, 0.20), 40)
    B.finish("grinder_body", col, M, e)
    return e, disc


def hud_on(cam, name, frames, boxes, near=0.985, lens=LENS):
    """An empty on the camera whose children keep their place in the picture (put them at depth 1): its scale per frame
    sets them just in front of the focus point, or nearer if something stands in front of it behind the words.
    boxes: [(x0, x1, y0, y1)] in frame heights, where the words are."""
    scene = cam.scene
    e = e2f.empty(name, (0, 0, 0))
    e.parent = cam.rig.cam
    fh = seq.SENSOR_H / lens
    lo = 9.0
    for f in frames:
        m, _ = cam.view(f)
        dg = bpy.context.evaluated_depsgraph_get()
        o = m.translation
        d = (cam.rig.pivot.matrix_world.translation - o).length
        k = near
        for x0, x1, y0, y1 in boxes:
            for i in range(9):
                for j in range(4):
                    v = Vector(((x0 + (x1 - x0) * i / 8) * fh, (y0 + (y1 - y0) * j / 3) * fh, -1.0))
                    w = (m.to_3x3() @ v).normalized()
                    hit, p, *_r = scene.ray_cast(dg, o, w)
                    if hit:
                        k = min(k, 0.985 * ((p - o).length / v.length) / d)
        lo = min(lo, k)
        e.scale = (k * d,) * 3
        e.keyframe_insert("scale", frame=f)
    seq.set_linear(e)
    print(f"HUD {name}: nearest at {lo:.3f} of the focus distance")
    return e


def hud_labels(cam, hud, shot, text, show, x, y, size=0.062, align="CENTER", hide=None):
    out = seq.labels(cam, shot.a, text, show, x=x, y=y, size=size, depth=1.0, follow=True, edge=0.05, small=0.86, align=align, name=f"label_{shot.n}_{show if isinstance(show, int) else show[0]}")
    for t in out:
        t.parent = hud
        seq.cut_off(t, hide or shot.b)
    return out


def hang_tag(col, hud, text, x, y, f0, f1):
    """A manila card tag on a string, let down from above the picture in frames f0..f1."""
    import desk_props as dp
    fh = seq.SENSOR_H / LENS
    card = e2f.mat_plain("tag_card", (0.66, 0.50, 0.27), rough=0.8, emission=0.16)
    ink = seq.flat_mat("tag_ink", (0.012, 0.012, 0.014), 1.0)
    cord = e2f.mat_plain("tag_cord", (0.55, 0.50, 0.42), rough=0.9, emission=0.08)
    e = e2f.empty("tag", (0, 0, 0), col)
    e.parent = hud
    w, h, t = 0.56 * fh, 0.215 * fh, 0.004 * fh
    c = 0.045 * fh
    bm = bmesh.new()
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c)]
    a = [bm.verts.new((px, py, -t)) for px, py in pts]
    b = [bm.verts.new((px, py, 0)) for px, py in pts]
    bm.faces.new(a)
    bm.faces.new(b)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    e2f._finish("tag_card", bm, col, 40, 0.0, [card]).parent = e
    words = text.split()
    s = 0.066 * fh
    for i, ln in enumerate((" ".join(words[:2]), " ".join(words[2:]))):
        o = e2f.text(f"tag_words_{i}", ln, s, (0, (0.006 - 0.082 * i) * fh, 0.0012 * fh), 0.0, col, ink, extrude=0.0)
        o.data.bevel_depth = 0.0
        o.rotation_euler = (0, 0, 0)
        o.parent = e
    top = h / 2
    dp.tube("tag_string", [(0, top - 0.014 * fh, 0.003 * fh), (0, top + 0.02 * fh, 0.004 * fh), (0, top + 1.2 * fh, 0.0)], 0.0035 * fh, cord, e, smooth=False)
    dp.tube("tag_eye", [(0.013 * fh * math.cos(k * math.pi / 8), top - 0.024 * fh + 0.013 * fh * math.sin(k * math.pi / 8), 0.001 * fh) for k in range(16)], 0.003 * fh, cord, e, cyclic=True)
    e.location = (x * fh, y * fh, -1.0)
    seq.slide(e, f0, f1, (0, 0.42 * fh, 0))
    return e


def scene_lab_sample(scene):
    import hull
    import lab
    import lab_parts as lp
    L = lab.build_lab("SAMPLE")
    M, col, A, SM = L["M"], L["col"], L["lights"], L["sample"]
    scene.cycles.sample_clamp_indirect = 2.0                          # no fireflies from the instruments' lamps in the polished face
    root = SM["root"]
    O = Vector(lab.SAMPLE_AT)
    pitch = hull.S_LAY + hull.S_FILM
    H = hull.SAMPLE_H
    s6, s7, s8, s9, s0, s1 = (S(n) for n in range(126, 132))

    def at(x, y, z):
        return tuple(O + Vector((x, y, z)))

    # ---- the set's own stand would be in the channel's way: the same stand, moved right
    for o in [o for o in bpy.data.objects if o.name.startswith("sample_stand")]:
        bpy.data.objects.remove(o)
    P = hull.Parts()
    P.box("h_stand", (0.36, 0.20, 0.014), (-0.01, 0, -0.093))
    for x in (-0.13, 0.10):
        P.box("h_stand", (0.030, 0.13, 0.080), (x, 0, -0.048))
        P.box("h_pad", (0.034, 0.134, 0.008), (x, 0, -0.0042))
    P.finish("sample_legs", col, M, root, bevel={"h_stand": 0.0015})

    # ---- the ring light stands behind the sample, so its ring is what the glossy skin mirrors toward the camera
    for o in [o for o in bpy.data.objects if o.name.startswith("ringlight")]:
        bpy.data.objects.remove(o)
    aim = at(0.02, -0.02, H)
    ring = lp.build_ring_light("ringlight", col, M, at(0.02, 0.40, H + 0.27), aim, r=0.13, power=5.0, foot=at(-0.22, 0.52, -0.10))
    ring["light"].visible_glossy = False                              # the LED ring itself is the reflection, not a disc
    A["bench_rim"].visible_glossy = False
    A["bench_key"].data.energy *= 1.4
    for n in M["h_blocktop"].node_tree.nodes:                         # a quieter weave: close up it read as a checkerboard
        if n.type == "TEX_CHECKER":
            mix = n.outputs["Fac"].links[0].to_node
            mix.inputs["A"].default_value = e2f.gray(0.0135)
            mix.inputs["B"].default_value = e2f.gray(0.0155)

    # ---- the top layer
    bpy.data.objects.remove(SM["layers"][4])
    l5, k_open, k_rip = top_layer(col, M, root)
    SM["layers"][4] = l5
    SM["open"][3] = k_open
    hull.open_joints(SM, 0.0)

    # ---- 127: the gauge closes on the layer at the thickness it was drawn, then has to open to the real one
    g, low, high = height_gauge(col, M, root)
    z0, z1 = 2 * pitch, 2 * pitch + hull.S_LAY
    gx = -0.010
    f_thick = W("thicker")
    seq.keys(g, "location", [(W("which") - 14, (0.20, 0, 0)), (W("each") + 2, (gx, 0, 0)), (s8.a + 6, (gx, 0, 0)), (s8.a + 50, (1.0, -0.06, 0))])
    e2f.visible(g, W("which") - 14, s8.a + 50)
    low.location.z = z0
    seq.keys(high, "location", [(f_thick - 6, (0, 0, z0 + 0.0165)), (f_thick + 16, (0, 0, z1))])

    # ---- 128: the ring's channel meets the wall, backs off, the cutter trims the wall, the channel goes on
    f_hit = W("didn't") + 4
    f_cut0, f_cut1 = W("outside") - 2, W("trimmed", s8.a) - 2
    ch = ring_channel(col, M, root)
    x_stop, x_home, x_away = -0.3005 - 0.073, -0.3003, -0.52
    e2f.visible(ch, s8.a, None)
    seq.keys(ch, "location", [(s8.a + 4, (-0.74, 0, 0)), (f_hit, (x_stop, 0, 0)), (W("titanium"), (x_stop, 0, 0)),
                              (W("and", W("rings")), (x_away + 0.02, 0, 0)), (f_cut1 + 2, (x_away + 0.02, 0, 0)), (f_cut1 + 21, (x_home, 0, 0))])
    cu, drum = mill_cutter(col, M, root)
    xa, xb = excess_strip(col, M, root, f_cut0, f_cut1)
    zc = H - 0.0001 - TRIM + CUT_R
    speed = (xb - xa) / (f_cut1 - f_cut0)
    seq.keys(cu, "location", [(W("titanium"), (xa - 0.02, 0, zc + 0.24)), (f_cut0 - 5, (xa - 5 * speed, 0, zc)), (f_cut0, (xa, 0, zc)), (f_cut1, (xb, 0, zc)), (f_cut1 + 20, (xb, 0, zc + 0.26))])
    seq.set_linear(cu, {f_cut0 - 5, f_cut0}, "location")
    e2f.visible(cu, W("titanium"), f_cut1 + 20)
    seq.keys(drum, "rotation_euler", [(W("titanium"), 0.0), (f_cut1 + 20, rad(13 * (f_cut1 + 20 - W("titanium"))))], linear=True, index=1)

    # ---- 129: ripples in the top layer, ground flat under the disc
    gr, disc = grinder(col, M, root)
    f_on, f_off = W("ground"), W("grinding") + 8
    gx0, gy0 = hull.X_WRINKLE, -0.030
    up = H + 0.0028
    seq.keys(gr, "location", [(f_on - 24, (gx0 + 0.30, 0.16, up + 0.05)), (f_on - 3, (gx0 + 0.006, gy0, up)), (f_on + 8, (gx0 - 0.010, gy0 + 0.006, H + 0.0002)),
                              (f_on + 20, (gx0 + 0.010, gy0 - 0.004, H + 0.0002)), (f_off, (gx0, gy0 + 0.004, H + 0.0002)), (f_off + 26, (gx0 + 0.36, 0.20, up + 0.07))])
    e2f.visible(gr, f_on - 24, f_off + 26)
    seq.keys(disc, "rotation_euler", [(f_on - 24, 0.0), (f_off + 26, rad(29 * (f_off - f_on + 50)))], linear=True, index=2)
    for f, v in ((f_on, 1.0), (f_on + 16, 0.0)):
        k_rip.value = v
        k_rip.keyframe_insert("value", frame=f)
    seq.val_keys(M["h_blocktop"], "ground", [(f_on, 0.0), (f_on + 12, 1.0)])

    # ---- 130: the two joints come apart; a faint glow deep in each
    f_o0, f_o1 = W("two") - 6, W("apart") + 6
    nd = e2f.Nodes(M["h_gap"].node_tree)                              # bare glue at the mouth, the glow only toward the closed end
    bs = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = e2f.rgba(0.40, 0.27, 0.10)
    power = bs.inputs["Emission Strength"].links[0].from_socket
    x = hull._xyz(nd, e2f.object_coords(nd))[0]
    deep = nd.math("DIVIDE", nd.math("SUBTRACT", 0.285, x), 0.13, clamp=True)
    nd.set(bs, "Emission Strength", nd.math("MULTIPLY", power, nd.math("MULTIPLY", deep, deep)))
    for k in SM["open"]:
        for f, v in ((f_o0, 0.0), (f_o1, 1.0)):
            k.value = v
            k.keyframe_insert("value", frame=f)
    for name, z in (("glow_12", hull.S_LAY - 0.00005), ("glow_34", 3 * pitch + 0.00005)):
        o = hull._grid_bar(name, 0.125, hull.SAMPLE_X1 - 0.003, z - 0.00003, z + 0.00003, col, [M["h_gap"]] * 3, 1)
        for v in o.data.vertices:
            v.co.y *= 0.955
        o.parent = root
        e2f.visible(o, f_o0 + 1, None)
    seq.val_keys(M["h_gap"], "glow", [(f_o0, 0.0), (f_o1, 0.45), (s1.a, 0.45), (s1.a + 40, 0.25)])

    # ---- the sawn face is polished like a real specimen: a soft strip of light slides over it as the camera travels
    bs = next(n for n in M["h_block"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Coat Weight"].default_value = 0.6
    bs.inputs["Coat Roughness"].default_value = 0.16
    st = e2f.area_light("sheen", at(0.10, -0.90, 0.10), at(0.0, FACE, 0.06), (0.10, 0.80), 1.3, (1.0, 0.97, 0.92), col)
    st.rotation_euler.rotate_axis("Z", rad(14))
    st.visible_camera = False

    # ---- one camera
    cam = seq.Cam(scene, "cam_sample", lens=LENS, fstop=13, clip=(0.01, 60.0))
    cam.cut(s6.a)
    cam.path([
        (s6.a, pose(at(-0.262, FACE, 0.066), 72, 0.330, 0.085)),
        (W("glue"), pose(at(-0.219, FACE, 0.0500), 85, 0.225, 0.018)),
        (s7.a - 14, pose(at(-0.204, FACE, 0.0500), 89, 0.215, 0.012)),
        (W("in", s7.a), pose(at(-0.078, FACE, 0.0610), 88, 0.215, 0.012)),
        (W("each"), pose(at(-0.060, FACE, 0.0600), 92, 0.205, 0.014)),
        (s8.a - 8, pose(at(-0.050, FACE, 0.0610), 95, 0.205, 0.020)),
        (W("didn't"), pose(at(-0.275, -0.05, 0.088), 97, 0.540, 0.215)),
        (W("down") + 10, pose(at(-0.258, -0.05, 0.096), 90, 0.450, 0.200)),
        (W("wrinkles") + 8, pose(at(0.030, -0.06, 0.1260), 88, 0.250, 0.088)),
        (W("Some"), pose(at(0.045, -0.06, 0.1260), 84, 0.240, 0.092)),
        (W("flat"), pose(at(0.048, -0.040, H + 0.018), 80, 0.330, 0.180)),
        (s0.a - 14, pose(at(0.052, -0.045, H + 0.014), 73, 0.285, 0.165)),
        (W("two") + 6, pose(at(0.215, FACE, 0.056), 70, 0.420, 0.050)),
        (s1.a - 10, pose(at(0.232, FACE, 0.054), 64, 0.390, 0.045)),
        (W("rubbing") + 6, pose(at(0.322, -0.040, 0.020), 54, 0.300, 0.135)),
        (s1.last, pose(at(0.330, -0.034, 0.019), 42, 0.265, 0.120)),
    ])

    # ---- the words
    wide = 0.80
    h6 = hud_on(cam, "hud_126", range(s6.a, s6.b), [(-0.45, 0.45, 0.29, 0.39)])
    h7 = hud_on(cam, "hud_127", range(s7.a, s7.b), [(-0.62, 0.62, 0.22, 0.40)])
    h8 = hud_on(cam, "hud_128", range(s8.a, s8.b), [(-0.56, 0.56, 0.22, 0.42)])
    h9 = hud_on(cam, "hud_129", range(s9.a, s9.b), [(-wide, wide, 0.22, 0.42)])
    h0 = hud_on(cam, "hud_130", range(s0.a, s0.b), [(-0.66, 0.66, 0.30, 0.42)])
    h1 = hud_on(cam, "hud_131", range(s1.a, s1.b), [(-0.82, 0.0, 0.28, 0.40), (0.12, 0.80, 0.10, 0.42)])
    hud_labels(cam, h6, s6, s6.text, s6.a + 4, 0.0, 0.34)
    hud_labels(cam, h7, s7, s7.text, [s7.a + 2, W("thicker") - 4], 0.0, 0.36)
    hud_labels(cam, h8, s8, s8.text, [W("thick"), W("outside")], 0.0, 0.37)
    bt = s9.beats[0]
    hud_labels(cam, h9, s9, s9.text, s9.a + 4, 0.0, 0.37)
    hud_labels(cam, h9, s9, bt.text, bt.f, 0.0, 0.37 - 0.078, size=0.054)
    hud_labels(cam, h0, s0, s0.text, s0.a + 4, 0.0, 0.37)
    hud_labels(cam, h1, s1, s1.text, s1.a + 4, -0.42, 0.34)
    hang_tag(col, h1, s1.beats[0].text, 0.47, 0.25, s1.beats[0].f, s1.beats[0].f + 16)


# ============================================================================= desk_cause: shots 132, 133


def scene_desk_cause(scene):
    import desk
    import papers as pp
    D = desk.build_desk(None, dressing="back")
    z = D["top"]
    a, b = S(132), S(133)
    assert a.text.startswith("PROBABLE CAUSE") and b.text.count("NOT ESTABLISHED") == 2      # printed on the sheet
    p = pp.cause_sheet()
    p.at(0.0, -0.12, z + 0.0004, -1)
    pp.key_wipe(p["bands"], W("OceanGate's"), W("process") + 8)
    pp.key_stamp(p["values"][0], W("strong"))
    pp.key_stamp(p["values"][1], W("long"))
    seq.shot_cam(scene, a, desk_pose((0.0, -0.090, z), 0.310, 62, 93), desk_pose((0.0, -0.072, z), 0.245, 66, 90), lens=55, fstop=8, shift=-0.05, clip=(0.03, 60.0))
    seq.shot_cam(scene, b, desk_pose((0.0, -0.138, z), 0.285, 62, 88), desk_pose((0.0, -0.140, z), 0.255, 66, 91), lens=55, fstop=8, shift=-0.09, clip=(0.03, 60.0))


# ============================================================================= lab_buckle: shot 134


def scene_lab_buckle(scene):
    import hull
    import lab
    s = S(134)
    L = lab.build_lab("SLICE")
    M, sl = L["M"], L["slice"]
    for k in sl["bow"]:                                                # slow, and it stops there
        for f, v in ((s.a + 2, 0.06), (W("buckled") + 14, 0.72)):
            k.value = v
            k.keyframe_insert("value", frame=f)
    seq.val_keys(M["h_gap"], "glow", [(s.a, 0.10), (W("buckled") + 14, 0.55)])
    for a in sl["arrows"]:
        seq.keys(a, "location", [(s.a, tuple(hull.arrow_at(a, hull.R_OUT + 0.060))), (s.last, tuple(hull.arrow_at(a, hull.R_OUT + 0.022)))])
    T = (hull.SLICE_HALF, 0.50, hull.AXIS_Z + 0.50)
    cam = seq.shot_cam(scene, s, pose(T, 4, 1.62, 0.10), pose((T[0], T[1] + 0.01, T[2] - 0.01), -5, 1.40, 0.14), lens=50, fstop=5.6)
    hud = hud_on(cam, "hud_134", range(s.a, s.b), [(-0.60, 0.60, 0.31, 0.42)], lens=50)
    hud_labels(cam, hud, s, s.text, s.a + 4, 0.0, 0.37)


SCENES = [
    seq.Scene("desk_trays", (125,), scene_desk_trays, "DESK"),
    seq.Scene("lab_sample", (126, 127, 128, 129, 130, 131), scene_lab_sample, "LAB"),
    seq.Scene("desk_cause", (132, 133), scene_desk_cause, "DESK"),
    seq.Scene("lab_buckle", (134,), scene_lab_buckle, "LAB"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
