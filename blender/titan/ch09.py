"""Titan (video 15, photoreal remake), chapter 9 "A winter outside": shots 104-111, video frames 14422-15711.

Frames here are chapter-local (0 = video frame 14422; see seq.py). Seven scenes, one .blend each:
  lot_winter     SEA (LOT), the sub on its frame through the first snow   shot 104 (showpiece: one crane move)
  lab_ice        LAB, water in a gap of the wall sample freezes           shot 105 (showpiece: macro push)
  tab_transport  TABLE, on deck (2021-22) and towed (2023)                shot 106
  sea_tow        SEA (TOW), the raft and the sub behind the ship          shot 107 (showpiece: low, rising)
  tab_chart      TABLE, the chart of the North Atlantic                   shot 108
  desk_study     DESK, the empty study folder                             shot 109
  tank_2023      TABLE, the water column: four shallow dives, the fifth   shots 110, 111

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch09.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch09 --stills --jobs 1
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch09 --stills --shot 105 --jobs 1

On-screen words are the timeline's strings; " · " starts a new line. Long lines are broken, never reworded.
"""
import math
import os
import sys

import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402  (first: it sets up the import path)
from seq import look, pose  # noqa: E402
import e2f  # noqa: E402

CH = seq.chapter(9)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def cam_of(scene, n, p0, p1, clip=(0.02, 200.0), shift=0.0, ease=False):
    """The camera of shot n: cut at its start, steady (or eased) from p0 to p1."""
    s = S(n)
    c = seq.Cam(scene, f"cam_{n}", lens=p0.get("lens") or 35, fstop=p0.get("fstop"), clip=clip, shift=shift)
    c.cut(s.a)
    if ease:
        c.path([(s.a, p0), (s.last, p1)])
    else:
        c.drift(s.a, s.last, p0, p1)
    return c


def ride_scale(objs, cam, a, b, ratio, linear=True):
    """Words that ride with a camera which pushes in steadily: they come nearer with the subject, by the same factor,
    so they stay just in front of it, stay in focus and do not change in the picture."""
    e = e2f.empty("ride_" + objs[0].name, (0, 0, 0), None)
    e.parent = cam.rig.cam
    for o in objs:
        o.parent = e
    seq.keys(e, "scale", [(a, (1, 1, 1)), (b, (ratio, ratio, ratio))], linear=linear)
    return e


def printed(col, parent, name, lines, w, h, loc, shows, color="white_paper", tilt=0.0, gap=1.45):
    """A paper card (tm.tag's root) with lines [(text, size)] that come on one by one at frames `shows`."""
    import table_models as tm
    r = tm.tag(col, " ", loc, w, h, color, 0.0, tilt, parent, name, 0.01, hole=False)
    total = sum(s * gap for _, s in lines)
    z = h / 2 + total / 2
    out = []
    for i, ((body, size), f) in enumerate(zip(lines, shows)):
        z -= size * gap / 2
        t = tm.label(f"{name}_l{i}", body, size, (0, -0.0006, z), col, tm.mats()["ink"], r, extrude=0.00012)
        z -= size * gap / 2
        if f is not None:
            seq.appear(t, f, 8)
        out.append(t)
    return r, out


# ============================================================================= 104: the parking lot


def scene_lot_winter(scene):
    import sea
    s = S(104)
    L = sea.build_sea("LOT")
    for o in [L["cars"][2]] if not isinstance(L["cars"][2], dict) else [L["cars"][2]["root"]]:      # the red pickup would pull the eye
        for q in [o] + list(o.children_recursive):
            q.hide_render = q.hide_viewport = True
    beat = s.beats[0].f
    sea.snow_keys(L, settle=[(s.a, 0.0), (70, 0.02), (150, 0.17), (beat, 0.32), (s.last, 0.60)],
                  fall=[(s.a, 0.0), (45, 0.0), (120, 0.35), (beat, 0.9), (s.last, 1.0)])
    p0 = look((8.6, -11.8, 1.25), (1.9, 0.0, 2.85), lens=30, fstop=0.18)     # a very open lens, so that the town and the cars stay soft
    p1 = look((4.9, -10.4, 3.5), (1.8, 0.0, 2.95), lens=30, fstop=0.18)
    cam = cam_of(scene, 104, p0, p1, clip=sea.CLIP)
    one, two = s.text.split(" · ")
    seq.labels(cam, s.a, [one, two], [W("2022"), W("parking")], hide=beat, y=0.39, size=0.070, small=0.85, near=0.04, follow=True, edge=0.05, name="lot_a")
    seq.labels(cam, s.a, s.beats[0].text, beat + 1, y=0.38, size=0.072, near=0.04, follow=True, edge=0.05, name="lot_b")


# ============================================================================= 105: ice between the layers


def mat_frost():
    """White needles of frost that spread from the gap: Value "frost" 0..1 (how far they have come). The meshes' UV y
    is the distance from the gap (0..1)."""
    mat, nd, bsdf = e2f.material("c9_frost", Roughness=0.55, **{"Base Color": e2f.rgba(0.80, 0.88, 0.94)})
    v = nd.new("ShaderNodeValue")
    v.name = v.label = "frost"
    v.outputs[0].default_value = 0.0
    uv = nd.new("ShaderNodeUVMap")
    sp = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(uv.outputs[0], sp.inputs[0])
    co = e2f.object_coords(nd)
    edge = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(210.0, 6.0, 0.75, co), 0.5), 1.1)
    d = nd.math("SUBTRACT", nd.math("SUBTRACT", nd.math("MULTIPLY", v.outputs[0], 1.05), sp.outputs["Y"]), edge)
    front = nd.math("MULTIPLY", d, 1.5, clamp=True)
    grain = nd.ramp(nd.noise(700.0, 8.0, 0.75, co), [(0.30, e2f.gray(0.45)), (0.68, e2f.gray(1.0))])
    fade = nd.math("SUBTRACT", 1.0, sp.outputs["Y"], clamp=True)
    grown = nd.math("MULTIPLY", v.outputs[0], 6.0, clamp=True)
    nd.set(bsdf, "Alpha", nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", front, grain), nd.math("MULTIPLY", fade, 0.85)), grown))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(1500.0, 4.0, 0.7, co), strength=0.6, distance=0.0004))
    return mat


def frost_sheet(name, col, parent, mat, z0, z1, gap):
    """A thin skin on the sample's sawn face from the gap's lip z0 out to z1; the upper one moves with its layer."""
    import hull
    y = -hull.SAMPLE_D / 2 - 0.00015
    n, x0, x1 = 60, 0.12, hull.SAMPLE_X1
    v = [(x0 + (x1 - x0) * i / n, y, z) for i in range(n + 1) for z in (z0, z1)]
    f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        uv.data[lp.index].uv = (lp.vertex_index // 2 / n, lp.vertex_index % 2)
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.parent = parent
    o.visible_shadow = False
    return o, (hull._open_key(o, up=gap) if gap else None)


def scene_lab_ice(scene):
    import hull
    import lab
    import lab_parts as lp
    s = S(105)
    col = e2f.collection("lab_set")
    M = lab.materials()
    lab.build_room(col, M)
    lab.light_lab(col, "SAMPLE")
    at = lab.SAMPLE_AT
    sm = hull.build_sample("sample", col, M, at, defects=())
    aim = (at[0], at[1] - 0.03, at[2] + hull.SAMPLE_H)
    lp.build_ring_light("ringlight", col, M, (aim[0] + 0.24, aim[1] - 0.14, aim[2] + 0.42), aim, r=0.16, power=7.0, foot=(at[0] + 0.02, at[1] + 0.30, lab.BENCH_TOP))
    GAP = 0.0065
    pitch = hull.S_LAY + hull.S_FILM
    zg, face = 3 * pitch, -hull.SAMPLE_D / 2
    # frost on the sawn face, above and below the gap
    fm = mat_frost()
    _, k_up = frost_sheet("frost_up", col, sm["root"], fm, zg + 0.0001, zg + 0.013, GAP)
    frost_sheet("frost_down", col, sm["root"], fm, zg, zg - 0.013, 0.0)
    # only the wet joint opens (the lowest layer stays shut)
    fz, ex = W("freezes"), W("expands")
    OPEN = [(s.a, 0.42), (fz + 6, 0.42), (ex + 22, 0.80), (s.last, 0.84)]
    for k in sm["open"][1:] + [k_up]:
        seq.keys(k, "value", OPEN)
    ice = sm["ice"]
    ice.hide_render = ice.hide_viewport = False
    seq.val_keys(M["h_ice"], "freeze", [(s.a, 0.0), (fz - 6, 0.0), (ex + 12, 1.0)])
    seq.val_keys(fm, "frost", [(s.a, 0.0), (fz, 0.0), (ex + 25, 0.72), (s.last, 0.9)])
    # drops of water standing in the mouth of the gap; they cloud over with the rest and swell a little
    dm = M["h_ice"].copy()
    dm.name = "c9_drop"
    bs = next(q for q in dm.node_tree.nodes if q.type == "BSDF_PRINCIPLED")     # clearer than the ice in the gap, with a wet shine
    for link in list(bs.inputs["Base Color"].links):
        dm.node_tree.links.remove(link)
    bs.inputs["Base Color"].default_value = (0.93, 0.97, 1.0, 1.0)
    bs.inputs["Coat Weight"].default_value = 1.0
    bs.inputs["Coat Roughness"].default_value = 0.04
    seq.val_keys(dm, "freeze", [(s.a, 0.0), (fz - 6, 0.0), (ex + 12, 0.28)])
    for i, (x, r) in enumerate(((0.2255, 0.0017), (0.2470, 0.0042), (0.2690, 0.0024))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=28, radius=1.0)
        b = bpy.context.object
        b.name = f"drop_{i}"
        b.data.materials.append(dm)
        for v in b.data.vertices:                         # not a ball: it hangs a little and its outline is uneven
            c = v.co
            n = noise.noise(Vector((c.x * 1.3 + 7 * i, c.y * 1.3, c.z * 1.3)))
            k = 1.0 + 0.16 * n
            v.co = (c.x * k * (1.0 - 0.22 * c.z), c.y * k, c.z * k - 0.10 * (1 - c.x * c.x))
        for p in b.data.polygons:
            p.use_smooth = True
        b.parent = sm["root"]
        g = hull._bend(x) * GAP
        seq.keys(b, "location", [(f, (x, face, zg + g * v / 2 - 0.15 * r)) for f, v in OPEN])
        seq.keys(b, "scale", [(f, (r * (1.15 + 0.12 * v), r * 0.60, r * (0.70 + 0.2 * v))) for f, v in OPEN])
    # a low side light that rakes along the face and into the gap
    e2f.area_light("ice_rake", (at[0] + 0.55, at[1] - 0.42, at[2] + 0.12), (at[0] + 0.25, at[1] + face, at[2] + zg), (0.10, 0.10), 2.6, (0.80, 0.90, 1.0), col).visible_camera = False
    e2f.area_light("ice_glint", (at[0] + 0.14, at[1] - 0.36, at[2] + 0.30), (at[0] + 0.25, at[1] + face, at[2] + zg), (0.07, 0.05), 0.9, (1.0, 0.98, 0.95), col).visible_camera = False
    t = Vector(at) + Vector((0.243, face, zg + 0.0125))
    p0 = pose(t, 92.5, 0.270, 0.016, lens=60, fstop=8)
    p1 = seq.nudge(p0, push=0.30, orbit=-5.0)
    cam = cam_of(scene, 105, p0, p1, clip=(0.004, 60.0))
    beat = s.beats[0].f
    cutat = s.text.index(",") + 1
    lines = [s.text[:cutat], s.text[cutat:].strip()]
    kw = dict(near=0.035, follow=True, edge=0.05)
    a = seq.labels(cam, s.a, lines, [s.a + 2, ex], hide=beat, y=0.405, size=0.058, small=1.0, name="ice_a", **kw)
    b = seq.labels(cam, s.a, s.beats[0].text, beat + 1, y=0.38, size=0.085, name="ice_b", **kw)
    ride_scale(a + b, cam, s.a, s.last, 0.70)


# ============================================================================= 106: two ways to the dive site


def table_room(**over):
    import table
    import tank
    args = dict(tank.ROOM, rim_aim=(0, 0, 0.1), key_aim=(0, 0, 0.08), **over)
    table.build_table(**args)
    return e2f.collection("tank")


def ink():
    import table_models as tm
    return tm.mats()["ink"]


def scene_tab_transport(scene):
    import tank
    s = S(106)
    col = table_room(back=("jars", "cup"))
    d = tank.transport(col, (0.0, -0.08, 0))
    # the towed raft and both ships work a little on their resin sea
    def bob(o, amp, deg, period, ph):
        z, ry = o.location.z, o.rotation_euler.y
        for f in range(s.a, s.b + 6, 6):
            u = 2 * math.pi * (f - s.a) / period + ph
            e2f.key(o, "location", f, z + amp * math.sin(u), 2)
            e2f.key(o, "rotation_euler", f, ry + rad(deg) * math.cos(u), 1)
    bob(d["tow"]["platform"], 0.0006, 1.6, 58, 0.0)
    p0 = pose((-0.055, -0.08, 0.070), 95, 1.10, 0.30, lens=50, fstop=2.8)
    p1 = pose((0.150, -0.08, 0.066), 84, 0.78, 0.2127, lens=50, fstop=2.8)
    cam = cam_of(scene, 106, p0, p1, ease=True)
    a, b = s.text.split(" · ")
    t = seq.labels(cam, s.a, [a, b], [W("2023", s.a), W("changed")], y=0.37, size=0.095, small=0.86, near=0.06, follow=True, mat=ink(), edge=0.04, name="way")
    ride_scale(t, cam, s.a, s.last, 0.78 / 1.10, linear=False)


# ============================================================================= 107: the tow


def scene_sea_tow(scene):
    import sea
    s = S(107)
    T = sea.build_sea("TOW")
    line = T["tow_line"].data                             # thicker and orange, so the long line reads from the raft to the ship
    line.bevel_depth = 0.085
    p, q = line.splines[0].bezier_points                 # and drawn tighter, so that fewer swells swallow it
    p.handle_right.z += 2.0
    q.handle_left.z += 2.0
    line.materials[0] = e2f.mat_plain("c9_tow_line", (0.60, 0.17, 0.02), rough=0.7)
    sea.animate(T, first=s.a, start=20.0)                  # a stretch of sea whose swells stay under the tow line
    sea.tow_speed(T, s.a, s.last, 2.4)
    sea.float_on_sea(T, T["platform"]["root"], s.a, s.last)
    sea.float_on_sea(T, T["ship"]["root"], s.a, s.last, 70, 12, 8, 0.3, 0.3)
    p0 = look((-11.5, -9.5, 2.3), (4.0, 0.0, 3.1), lens=28)
    p1 = look((-19.0, -13.5, 7.6), (20.0, 0.0, 1.6), lens=28)
    cam = cam_of(scene, 107, p0, p1, clip=sea.CLIP)
    print("CLEARANCE", round(sea.clearance(T, cam.rig.cam, s.a, s.last), 2))
    seq.labels(cam, s.a, s.text, W("towed"), x=-0.40, y=0.37, size=0.068, near=0.3, follow=True, edge=0.05, name="tow")


# ============================================================================= 108: the chart


def scene_tab_chart(scene):
    import tank
    s = S(108)
    col = table_room(back=("jars", "cup"))
    d = tank.chart(col, (0.0, -0.10, 0))
    for t in d["tokens"]:                                 # the search's ships and aircraft belong to chapter 10
        for o in [t["root"]] + list(t["root"].children_recursive):
            o.hide_render = o.hide_viewport = True
    n = 24
    for i in range(n + 1):
        tank.set_tracks(d, i / n, frame=round(s.a + 6 + (W("all") - s.a) * i / n))
    for c in d["tracks"]:
        seq.set_linear(c.data)
    beat = s.beats[0].f
    # the words stand behind the chart on paper cards
    y = 0.185
    k = s.text.index(" OF ")
    r, _ = printed(col, None, "miles", [(s.text[:k], 0.044), (s.text[k + 1:], 0.034)], 0.42, 0.112, (0.02, y, 0.002), [None, None], tilt=8)
    seq.appear(r, W("twenty-nine") - 4)
    seq.vanish(r, beat)
    for i, (w, x) in enumerate(zip(s.beats[0].text.split(" · "), (-0.215, 0.015, 0.225))):
        r, _ = printed(col, None, f"why_{i}", [(w, 0.033)], (0.225, 0.175, 0.195)[i], 0.070, (x, y, 0.002), [None], tilt=8)
        seq.appear(r, W(w, beat))
    p0 = pose((0.02, 0.015, 0.0), 95, 0.86, 0.66, lens=50, fstop=8)
    p1 = pose((0.02, 0.030, 0.01), 87, 0.82, 0.55, lens=50, fstop=8)
    cam_of(scene, 108, p0, p1)


# ============================================================================= 109: the study that was never made


def scene_desk_study(scene):
    import desk
    import desk_props as dp
    import papers as pp
    s = S(109)
    D = desk.build_desk(None, dressing="back")
    label, stamp = s.text.split(": ")
    f = pp.study_folder(label, stamp).at(0.0, -0.12, D["top"] + 0.0004, turn=-2)
    # a larger label, on two lines, in place of the cover's own; and again (with the colon) on the empty board inside,
    # so the open folder reads as the whole line
    w, h = f["size"]
    f["label"].hide_render = f["label"].hide_viewport = True
    k = label.index(" CARBON")
    y = h / 2 - 0.058
    for parent, x, z, tail in ((f["hinge"], w / 2, 0.0009, ""), (f.root, 0.0, f["back_top"], ":")):
        dp.slab("big_label", 0.31, 0.090, 0.0002, dp.mat("label"), parent, x, y, z)
        pp.T(parent, label[:k], 0.027, x, y + 0.010, z + 0.0003)
        pp.T(parent, label[k + 1:] + tail, 0.027, x, y - 0.030, z + 0.0003)
    for o in f["inside"] if isinstance(f["inside"], (list, tuple)) else [f["inside"]]:
        o.location.y -= 0.045
    pp.key_open(f, W("does") - 2, W("carbon") + 14)
    z = D["top"]
    p0 = pose(*pp.view_of((0.0, -0.135, z), 0.52, 56, 93)[:4], lens=55, fstop=5.6)
    p1 = pose(*pp.view_of((-0.035, -0.150, z), 0.50, 60, 88)[:4], lens=55, fstop=5.6)
    cam_of(scene, 109, p0, p1)


# ============================================================================= 110, 111: the 2023 dives


def scene_tank_2023(scene):
    import table
    import table_models as tm
    import tank
    a, b = S(110), S(111)
    table.build_table(**tank.ROOM)
    col = e2f.collection("tank")
    C = tank.column(col)
    for o in [C["sub"]["root"]] + list(C["sub"]["root"].children_recursive) + [C["line"]]:
        o.hide_render = True
    # four dives: threads that end just under the surface (about 30 ft is 2 mm here; drawn a little longer to be seen)
    f4 = W("four")
    for i, (x, dep) in enumerate(((-0.050, 42), (-0.018, 58), (0.014, 48), (0.062, 62))):
        t = tank.track(col, C, dep, x, name=f"d23_{i}")
        g = f4 + i * 7
        tank.set_track(t, grow=0.0, alpha=0.0, frame=g)
        tank.set_track(t, alpha=1.0, frame=g + 3)
        tank.set_track(t, grow=1.0, frame=g + 12)
    # the words of 110 on a card that hangs on the rule's slider at that depth
    mk = tank.marker(col, C, 30, "", line=False, name="mk23")
    for o in list(mk["tag"].children_recursive) + [mk["tag"]]:
        bpy.data.objects.remove(o, do_unlink=True)
    l1, l2, l3 = a.text.split(" · ")
    k = l3.index(" THAN")
    w, h = 0.285, 0.170
    printed(col, mk["root"], "words23", [(l1, 0.036), (l2, 0.036), (l3[:k], 0.026), (l3[k + 1:], 0.026)], w, h, (-tank.RULE_W / 2 - 0.022 - w / 2, -0.001, -h / 2 - 0.012),
            [None, f4, W("none"), W("none")], gap=1.25)
    seq.cut_off(mk["root"], b.a)
    # 111: twelve months on a tall board beside the column, July 2022 at the top, June 2023 at the sea floor
    names = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
    m = tm.mats()
    bx, by, bw = 0.215, -0.045, 0.150
    z1, z0, n = 1.100, 0.200, 12
    board = tm.root_at("months", (bx, by, 0.0), 0.0, col, None)
    tank.bx("months_back", (bw + 0.012, 0.006, z1 - z0 + 0.012), (0, 0.004, (z0 + z1) / 2), col, m["steel"], board, 0.001)
    tank.bx("months_post", (0.020, 0.010, z0), (0, 0.006, z0 / 2), col, m["dark_steel"], board, 0.001)
    tank.bx("months_foot", (0.130, 0.080, 0.010), (0, 0.006, 0.005), col, m["dark_steel"], board, 0.002)
    ch = (z1 - z0) / n
    for i in range(n):
        mo = (6 + i) % 12
        yr = 2022 if i < 6 else 2023
        zc = z1 - (i + 0.5) * ch
        ends = i in (0, n - 1)
        tank.bx(f"month_{i}", (bw, 0.001, ch - 0.004), (0, 0.0, zc), col, m["amber" if ends else "white_paper"], board, 0.0)
        tm.label(f"month_t{i}", f"{names[mo]} {yr}", 0.028, (0, -0.0009, zc), col, m["ink"], board)
    seq.only([board], b.a, None)
    # the fifth dive: only a plan, so a dashed pale line, dash after dash, down to the bow
    t5 = tank.track(col, C, 3500, 0.036, dashed=True, color=(0.80, 0.90, 1.0), name="d5")
    f0, f1 = b.a + 6, b.a + 88
    dashes = sorted((o for o in t5["stem"].children), key=lambda o: int(o.name.split("_d")[-1]))
    for i, o in enumerate(dashes):
        e2f.visible(o, round(f0 + (f1 - f0) * i / len(dashes)), None)
    bead = t5["bead"]
    e2f.visible(bead, f0, None)
    seq.keys(bead, "location", [(f0, (0, 0, 0)), (f1, (0, 0, -t5["length"]))], linear=True)
    p0 = pose((-0.215, 0.0, 1.030), 95, 1.06, 0.13, lens=50, fstop=4)
    cam_of(scene, 110, p0, seq.nudge(p0, push=0.10, orbit=-6))
    q0 = pose((-0.125, 0.0, 0.850), 93, 1.72, 0.16, lens=50, fstop=4)
    q1 = pose((-0.125, 0.0, 0.375), 88, 1.66, 0.22, lens=50, fstop=4)
    c = seq.Cam(scene, "cam_111", lens=50, fstop=4).cut(b.a)
    c.path([(b.a, q0), (f1 + 8, q1), (b.last, seq.nudge(q1, push=0.04, orbit=-1.5))])
    i1, i2 = b.text.index(" DEEP"), b.text.index(" IN ")
    seq.labels(c, b.a, [b.text[:i1], b.text[i1 + 1:i2], b.text[i2 + 1:]], [W("first", b.a), W("deep", b.a), W("in", b.a)], x=-0.50, y=0.38, size=0.088, small=1.0, gap=1.35, near=0.12,
               follow=True, mat=ink(), edge=0.04, name="fifth")


SCENES = [
    seq.Scene("lot_winter", (104,), scene_lot_winter, "SEA"),
    seq.Scene("lab_ice", (105,), scene_lab_ice, "LAB"),
    seq.Scene("tab_transport", (106,), scene_tab_transport, "TABLE"),
    seq.Scene("sea_tow", (107,), scene_sea_tow, "SEA"),
    seq.Scene("tab_chart", (108,), scene_tab_chart, "TABLE"),
    seq.Scene("desk_study", (109,), scene_desk_study, "DESK"),
    seq.Scene("tank_2023", (110, 111), scene_tank_2023, "TABLE"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
