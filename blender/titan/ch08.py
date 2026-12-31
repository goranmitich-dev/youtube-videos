"""Titan (video 15, photoreal remake), chapter 8 "Dive 80: a loud bang": shots 93-103, video frames 12940-14421
(1482 frames).

Frames here are chapter-local (0 = video frame 12940; see seq.py). Eight scenes, one .blend each:
  tank_dives    TABLE, thirteen dive tracks; dive 80 at the wreck; it climbs, one ring of light    shots 93, 94, 95
  lab_cradle    LAB, the hull in its cradles, a small arrow, a slight shift                          shot 96
  desk_data80   DESK, the data printout; the quote card slides over it                               shot 97
  tank_more     TABLE, three more tracks; the small signal light stays green                         shot 98
  desk_replot   DESK, the NTSB report and the same data drawn against depth                          shot 99
  lab_line      LAB, the bench monitor: one straight line, then the bent traces in gold              shots 100, 101
  lab_into      LAB, one move from outside the hull into its wall, to the layers and one glue line   shot 102 (showpiece)
  desk_files    DESK, the 2022 folder opens on the plot; the time plot and the depth plot            shot 103

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch08.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch08 --stills --scene lab_into --jobs 1

On-screen words are the timeline's `text` fields. In the LAB they are mid-air labels; on the TABLE ink labels and one
tag; on the DESK they are printed on the props (the quote card is the set's own, in sentence case with its source).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import look, pose  # noqa: E402

CH = seq.chapter(8)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def split(text, *heads):
    """Break the storyboard's words into lines after each of `heads` (the words themselves stay as they are)."""
    out, rest = [], text
    for h in heads:
        i = rest.index(h) + len(h)
        out.append(rest[:i].strip())
        rest = rest[i:]
    return out + [rest.strip()]


def ink(col):
    """Options for seq.labels in the bright rooms: near-black letters with a thin pale rim."""
    m = bpy.data.materials.get("label_ink") or e2f.mat_plain("label_ink", (0.006, 0.006, 0.008), rough=0.9)
    return dict(col=col, mat=m, edge=0.04)


def ride(cam, a, b, frame, text, show, near=(0.94, 0.94), **kw):
    """seq.labels that ride with a travelling camera and stay sharp: the words sit on a rig on the camera that is
    kept near the focus distance (near = the fraction of it at frames a and b), so they keep their size and place in
    the picture while the camera comes closer."""
    ts = seq.labels(cam, frame, text, show, depth=1.0, follow=True, **kw)
    rig = e2f.empty(f"{ts[0].name}_rig", (0, 0, 0), kw.get("col"))
    rig.parent = cam.rig.cam
    for t in ts:
        t.parent = rig
    for f in sorted(set(range(a, b, 2)) | {b}):
        m, _ = cam.view(f)
        d = (cam.rig.pivot.matrix_world.translation - m.translation).length
        u = min(1.0, (f - a) / max(1.0, 0.5 * (b - a)))
        e2f.key(rig, "scale", f, (d * (near[0] + (near[1] - near[0]) * u),) * 3)
    seq.set_linear(rig, None, "scale")
    return ts


def desk_pose(target, width, elev=60.0, az=90.0, fstop=8.0):
    """A desk camera pose: `width` meters of the desk fill the frame."""
    import papers as pp
    t, az, dist, height, lens = pp.view_of(target, width, elev, az)
    return pose(t, az, dist, height, lens=lens, fstop=fstop)


def desk_cam(scene, s):
    return seq.Cam(scene, f"cam_{s.n}", lens=55, fstop=8.0, clip=(0.03, 60.0), shift=-0.045).cut(s.a)


def grow_track(tank, t, a, b):
    """A dive track draws itself from the surface to its end in frames a..b; hidden before a."""
    e2f.visible(t["root"], a, None)
    tank.set_track(t, grow=0.0, frame=a)
    tank.set_track(t, grow=1.0, frame=b)


# ============================================================================= tank_dives: shots 93, 94, 95


def scene_tank_dives(scene):
    import table
    import tank
    table.build_table(**tank.ROOM)
    col = e2f.collection("tank")
    C = tank.column(col)
    s93, s94, s95 = S(93), S(94), S(95)
    LW = ink(col)
    sub = [C["sub"]["root"], C["line"]]
    seq.only(sub, s94.a, s95.b)

    # ---- 93: thirteen tracks run down to the bow, one after another; the camera goes down with them
    s = s93
    for i, t in enumerate(tank.tracks_13(col, C)):
        a = s.a - 26 + i * 6
        tank.set_track(t, grow=0.0, frame=a)
        tank.set_track(t, grow=1.0, frame=a + 62)
        e2f.visible(t["root"], None, s.b)
    cam = seq.Cam(scene, "cam_93", lens=50, fstop=2.0).cut(s.a)
    cam.path([
        (s.a, pose((0.17, 0.01, 0.84), 84, 1.75, 0.26, lens=50, fstop=2.0)),
        (s.a + 100, pose((0.15, 0.01, 0.34), 89, 1.42, 0.24, lens=50, fstop=2.0)),
        (s.last, pose((0.14, 0.01, 0.31), 91, 1.32, 0.22, lens=50, fstop=2.0)),
    ])
    a, b = s.text.split(" · ")
    f = W("thirteen", s.a) - 4
    ride(cam, s.a, s.last, s.last, split(a, "13 DIVES") + [b], [f, f + 6, W("2021", s.a) - 4], hide=s.b, cut=True, x=0.43, y=0.31, size=0.084, small=0.86, name="dives13", **LW)

    # ---- 94: dive 80 at the wreck, then it starts back up; its date tag rides on the rule beside it
    s = s94
    f_up = W("coming", s.a)
    path = [(s.a, 3500), (f_up - 10, 3500), (s.last, 2920)]
    mk = tank.marker(col, C, 3500, s.text.replace(" · ", "\n"), line=False, size=0.030, name="mk80")
    seq.only([mk["root"]], s.a, s.b)
    for f, d in path:
        tank.set_sub(C, d, f)
        tank.set_marker(C, mk, d, f)
    cam = seq.Cam(scene, "cam_94", lens=50, fstop=2.2).cut(s.a)
    cam.path([
        (s.a, pose((-0.150, 0.0, 0.275), 95, 1.20, 0.16, lens=50, fstop=2.2)),
        (s.last, pose((-0.155, 0.0, 0.360), 92, 1.08, 0.12, lens=50, fstop=2.2)),
    ])

    # ---- 95: up to near the surface; on "heard" one thin plain ring opens round it and fades
    s = s95
    f_h = W("heard", s.a)
    for f, d in ((s.a, 2800), (f_h, 420), (s.last, 210)):
        tank.set_sub(C, d, f)
    seq.set_linear(C["sub"]["root"], {s.a}, "location")
    seq.set_linear(C["line"], {s.a}, "scale")
    seq.set_linear(C["ring"], {s.a}, "location")
    for f, al, size in ((f_h - 1, 0.0, 0.40), (f_h + 4, 1.0, 0.55), (f_h + 26, 0.75, 0.86), (f_h + 48, 0.0, 0.92)):
        tank.set_ring(C, al, size, f)
    zt = tank.z_of(420)
    cam = seq.Cam(scene, "cam_95", lens=50, fstop=2.0).cut(s.a)
    cam.path([
        (s.a, pose((0.12, 0.01, tank.z_of(2500)), 80, 1.35, 0.10, lens=50, fstop=2.0)),
        (f_h - 14, pose((0.145, 0.01, zt - 0.02), 86, 0.92, 0.12, lens=50, fstop=2.2)),
        (s.last, pose((0.140, 0.01, zt + 0.015), 90, 0.80, 0.11, lens=50, fstop=2.4)),
    ])
    a, b = split(s.text, "UP:")
    ride(cam, s.a, s.last, s.last, [a, b], [W("up", s.a) - 4, W("loud", s.a) - 4], hide=s.b, cut=True, x=0.42, y=0.23, size=0.084, small=1.0, name="bang", **LW)


# ============================================================================= lab_cradle: shot 96


def scene_lab_cradle(scene):
    import hull
    import lab
    L = lab.build_lab("HULL")
    col, M, s = L["col"], L["M"], S(96)
    root = L["hull"]["root"]
    x0 = root.location.x
    f = W("shifted", s.a)
    seq.keys(root, "location", [(f - 2, (x0, 0, hull.AXIS_Z)), (f + 16, (x0 + 0.055, 0, hull.AXIS_Z))])
    # a small flat arrow in the air beside the cradle, along the hull's axis
    white = seq.flat_mat("shift_arrow", seq.LABEL_WARM, 2.2)
    ar = e2f.lathe("shift_arrow", [(-0.30, 0), (-0.30, 0.013), (-0.09, 0.013), (-0.09, 0.042), (0.0, 0.0)], 28, col, [white])
    seq.camera_only(ar)
    ar.location = (0.10, -0.98, 0.72)
    seq.appear(ar, f - 10, 8)
    seq.keys(ar, "location", [(f - 2, (0.10, -0.98, 0.72)), (f + 16, (0.24, -0.98, 0.72))])
    cam = seq.shot_cam(scene, s, look((1.75, -4.35, 1.15), (0.08, -0.80, 0.86), 40, 4.0), look((0.95, -4.40, 1.02), (0.06, -0.80, 0.86), 40, 4.0))
    lines = split(s.text, "GIVEN:", "HULL SHIFTED")
    ride(cam, s.a, s.last, s.last, lines, [W("told", s.a) - 6, W("hull", s.a) - 2, W("in", f) - 2], x=0.0, y=0.33, size=0.066, small=1.0, near=(0.90, 0.90), edge=0.05, col=col, name="cradle")


# ============================================================================= desk_data80: shot 97


def scene_desk_data80(scene):
    import desk
    import papers as pp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.36, 0.14))
    z, s = D["top"], S(97)
    p = pp.printout("time", name="pl").at(-0.02, -0.11, z + 0.0004, -3)
    pp.set_shown(p["burst"], True)
    q = pp.quote_dive().at(0.035, -0.150, z + 0.0034, 3)
    f = W("quote", s.a)
    seq.slide(q.root, f - 22, f + 8, (0.42, -0.10, 0.0))
    cam = desk_cam(scene, s)
    cam.path([
        (s.a, desk_pose((0.020, -0.085, z), 0.30, 56, 97)),
        (f - 24, desk_pose((0.024, -0.083, z), 0.285, 57, 94)),
        (f + 12, desk_pose((0.030, -0.140, z), 0.335, 60, 91)),
        (s.last, desk_pose((0.034, -0.148, z), 0.285, 62, 89)),
    ])


# ============================================================================= tank_more: shot 98


def scene_tank_more(scene):
    import table
    import tank
    table.build_table(**tank.ROOM)
    col = e2f.collection("tank")
    C = tank.column(col)
    s = S(98)
    b = s.beats[0]
    LW = ink(col)
    for o in (C["sub"]["root"], C["line"]):
        for c in [o] + list(o.children_recursive):
            c.hide_render = c.hide_viewport = True
    f0 = W("three", s.a) - 8
    for i, x in enumerate((-0.045, -0.005, 0.035)):
        grow_track(tank, tank.track(col, C, 3800 - 25 * i, x, name=f"t98_{i}"), f0 + i * 9, f0 + i * 9 + 34)
    # the signal light stands on a small block beside the column (the block is this chapter's own)
    bx, by, bh = 0.215, -0.02, 0.190
    tank.bx("signal_block", (0.10, 0.10, bh), (bx, by, bh / 2), col, tank.pm("signal_block", (0.42, 0.43, 0.44), 0.45, 0.6), None, 0.006)
    sig = tank.signal_light(col, (bx, by, bh))
    sig["root"].scale = (1.35,) * 3
    cam = seq.Cam(scene, "cam_98", lens=50, fstop=2.2).cut(s.a)
    cam.path([
        (s.a, pose((0.17, 0.0, 0.66), 84, 1.55, 0.20, lens=50, fstop=2.0)),
        (b.f - 10, pose((0.21, 0.0, 0.36), 88, 1.18, 0.16, lens=50, fstop=2.2)),
        (s.last, pose((0.235, 0.0, 0.31), 90, 0.94, 0.12, lens=50, fstop=2.4)),
    ])
    ride(cam, s.a, s.last, s.a, split(s.text, "3 MORE DIVES"), [f0, W("that", s.a) - 4], hide=b.f - 2, x=0.40, y=0.33, size=0.082, small=1.0, name="more", **LW)
    ride(cam, s.a, s.last, s.a, b.text, b.f, x=0.50, y=0.14, size=0.090, name="noalarm", **LW)


# ============================================================================= desk_replot: shot 99


def scene_desk_replot(scene):
    import desk
    import papers as pp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.36, 0.14))
    z, s = D["top"], S(99)
    pp.ntsb_report().at(-0.275, -0.115, z, 4)
    p = pp.printout("depth", s.text, "NTSB MIR-25-36", labels=("STRAIN",)).at(0.030, -0.125, z + 0.0004, 1.0)
    h = p["heading"]
    h.scale = tuple(v * 1.22 for v in h.scale)
    f0, f1 = W("same", s.a), W("depth", s.a) + 6
    pp.key_draw([p["straight"], p["bent"]], f0, f1, together=True)
    cam = desk_cam(scene, s)
    cam.path([
        (s.a, desk_pose((-0.085, -0.115, z), 0.56, 58, 96)),
        (W("took", s.a), desk_pose((0.020, -0.118, z), 0.40, 61, 92)),
        (s.last, desk_pose((0.028, -0.113, z), 0.372, 63, 89)),
    ])


# ============================================================================= lab_line: shots 100, 101


def mat_depth_plot():
    """lab_parts.mat_strain_depth with the gold trace on its own wipe ("gold" 0..1), so it can be drawn in later."""
    import engine_parts as ep
    import lab_parts as lp
    mat, nd, u, v = lp._screen_mat("scr_ch08_depth")
    m_ = nd.math
    col = lp._plot_base(nd, u, v)
    d = m_("SUBTRACT", u, 0.09)
    inside = lp._box(nd, u, 0.092, 0.94)

    def front(name):
        return m_("LESS_THAN", u, m_("ADD", 0.09, m_("MULTIPLY", ep._value(nd, name, 0.0), 0.87)))

    a = m_("MULTIPLY", front("reveal"), inside)
    for off, c in ((0.0, lp.CYAN), (0.010, (0.10, 0.55, 0.85)), (-0.010, (0.20, 0.95, 0.85))):
        y = m_("ADD", 0.15, m_("MULTIPLY", d, 0.80 + off))
        col = nd.mix(m_("MULTIPLY", lp._line(nd, v, y, 0.013), a), col, e2f.rgba(*c))
    b = m_("MULTIPLY", front("gold"), inside)
    up = m_("SUBTRACT", 1.0, m_("EXPONENT", m_("DIVIDE", d, -0.055)))
    for off in (0.0, 0.030, -0.030):                      # dives 81, 82 and 83
        y = m_("ADD", m_("ADD", 0.15, m_("MULTIPLY", d, 0.62)), m_("MULTIPLY", up, 0.20 + off))
        col = nd.mix(m_("MULTIPLY", lp._line(nd, v, y, 0.0085), b), col, e2f.rgba(*lp.GOLD))
    lp._screen_out(nd, col, 1.5)
    return mat


def scene_lab_line(scene):
    import lab
    L = lab.build_lab("BENCH")
    col = L["col"]
    mat = mat_depth_plot()
    L["plots"][1].data.materials[0] = mat
    s0, s1 = S(100), S(101)
    seq.val_keys(mat, "reveal", [(W("traced", s0.a) - 14, 0.0), (W("line", s0.a), 1.0)])
    seq.val_keys(mat, "gold", [(W("after", s1.a), 0.0), (W("surface", s1.a), 0.30), (s1.last - 14, 1.0)])
    bx, by, bz = lab.BENCH[0] + 0.56, lab.BENCH[1] + 0.12, lab.BENCH_TOP + 0.42
    cam = seq.shot_cam(scene, s0, pose((bx - 0.03, by, bz - 0.03), 72, 1.66, 0.10, lens=42, fstop=4.0), pose((bx, by, bz - 0.05), 80, 1.48, 0.06, lens=42, fstop=4.0))
    f = W("before", s0.a) - 6
    kw = dict(align="LEFT", x=-0.475, size=0.066, small=1.0, near=0.035, col=col)       # they stand still in front of the screen
    seq.labels(cam, s0.last, split(s0.text, "80:"), [f, W("straight", s0.a) - 6], hide=s0.b, cut=True, y=0.32, name="straight", **kw)
    cam = seq.shot_cam(scene, s1, pose((bx - 0.01, by, bz - 0.05), 86, 1.48, 0.05, lens=42, fstop=4.0), pose((bx - 0.09, by, bz - 0.055), 92, 1.25, 0.04, lens=42, fstop=4.0))
    kw["x"] = -0.46
    seq.labels(cam, s1.last, split(s1.text, "80:"), [W("dives", s1.a) - 2, W("bent", s1.a) - 4], y=0.32, name="bent", **kw)


# ============================================================================= lab_into: shot 102 (showpiece)

TH = rad(-38)                       # where the camera goes in: up and toward the camera side
X_CUT, X_END = 0.50, 1.07           # the window in the wall: from the sawn face to just before the titanium ring
HALF_TH = rad(24)
GLUE = 1                            # the glue line that lights: between the second and the third layer


def wall_at(x, r, th=TH):
    """A point in or near the hull's wall, in the scene."""
    import hull
    return Vector((x, r * math.sin(th), hull.AXIS_Z + r * math.cos(th)))


def windowed_cylinder(col, M, parent):
    """The hull's cylinder with a window through its wall near the front end, and the thin outer skin that closes it.
    Behind the window the wall ends in a clean sawn face: five layers and the four glue lines between them."""
    import hull
    film = 0.0022
    glue = M["h_film_2"]
    # the sawn face: the set's cut material with the ply pitch of this wall, without its painted joints (real glue here)
    cut = e2f.mat_cutface("ch08_cut", r_in=hull.R_IN, layer=hull.LAYER)
    bsdf = next(n for n in cut.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    joint = bsdf.inputs["Base Color"].links[0].from_node
    for i in [i for i in joint.inputs if i.name == "B" and i.type == "RGBA"]:
        i.default_value = (0.020, 0.019, 0.018, 1.0)

    def block(name, r0, r1, mats, pick):
        parts = [(-hull.HALF, X_CUT, 0.0, 2 * math.pi, 360), (X_CUT, X_END, TH + HALF_TH, TH - HALF_TH + 2 * math.pi, 312), (X_END, hull.HALF, 0.0, 2 * math.pi, 360)]
        for i, (x0, x1, t0, t1, seg) in enumerate(parts):
            o = hull.sector(f"{name}_{i}", r0, r1, x0, x1, t0, t1, col, mats[0], seg, parent)
            for m in mats[1:]:
                o.data.materials.append(m)
            for f in o.data.polygons:
                f.material_index = pick(f)

    for k in range(5):
        r0 = hull.R_IN + k * hull.LAYER + (film / 2 if k else 0.0)
        r1 = hull.R_IN + (k + 1) * hull.LAYER - (film / 2 if k < 4 else 0.0)

        def pick(f, k=k):
            c = f.center
            n = f.normal
            radial = abs(n.y * c.y + n.z * c.z) / max(1e-6, math.hypot(c.y, c.z))
            return 1 if radial > 0.7 and k == 4 and math.hypot(c.y, c.z) > hull.R_OUT - 0.004 else 0

        block(f"wall_{k + 1}", r0, r1, [cut, M["h_carbon"]], pick)
        if k < 4:
            rf = hull.R_IN + (k + 1) * hull.LAYER
            block(f"glue_{k + 1}", rf - film / 2, rf + film / 2, [glue if k == GLUE else M["h_blockfilm"]], lambda f: 0)
    skin_mat = M["h_carbon"].copy()
    skin_mat.name = "h_carbon_skin"
    seq.add_reveal(skin_mat, "OBJECT", "X", soft=0.35)
    skin = hull.sector("wall_skin", hull.R_OUT - 0.0006, hull.R_OUT, X_CUT, X_END, TH - HALF_TH, TH + HALF_TH, col, skin_mat, 48, parent)
    return skin, skin_mat, glue


def scene_lab_into(scene):
    import hull
    import lab
    L = lab.build_lab("HULL")
    col, M, s = L["col"], L["M"], S(102)
    h = L["hull"]
    bpy.data.objects.remove(h["cyl"], do_unlink=True)
    skin, skin_mat, glue = windowed_cylinder(col, M, h["root"])
    f_layers, f_apart = W("layers", s.a), W("apart", s.a)

    # the skin over the window clears from the ring back to the sawn face while the camera is still outside
    seq.val_keys(skin_mat, "reveal", [(s.a, 2.0), (s.a + 14, X_END + 0.36), (f_layers + 14, X_CUT - 0.02)])
    seq.cut_off(skin, f_layers + 15)
    # one glue line slowly lights along the sawn face; nothing opens
    seq.val_keys(glue, "glow", [(s.a, 0.0), (f_layers + 4, 0.0), (f_apart + 6, 0.55), (s.last, 0.70)])
    # a small lamp for the sawn face comes up as the window clears
    lamp = e2f.area_light("wall_lamp", wall_at(1.02, 1.02, TH - rad(14)), wall_at(X_CUT, 0.78), (0.16, 0.16), 0.0, (1.0, 0.95, 0.88), col)
    lamp.visible_camera = False
    seq.keys(lamp.data, "energy", [(s.a + 10, 0.0), (f_layers + 10, 3.0)])

    g = hull.R_IN + (GLUE + 1) * hull.LAYER
    cam = seq.Cam(scene, "cam_102", lens=40, fstop=5.6, clip=(0.01, 200.0)).cut(s.a)
    cam.path([
        (s.a, look((3.45, -4.30, 2.45), (0.55, -0.10, 1.35), 40, 5.6)),
        (s.a + 42, look(wall_at(1.95, 1.62, TH - rad(8)), wall_at(0.62, 0.80), 40, 5.6)),
        (f_apart, look(wall_at(0.93, 0.895, TH - rad(2)), wall_at(X_CUT, 0.790), 40, 8.0)),
        (s.last + 16, look(wall_at(0.700, 0.826, TH + rad(3)), wall_at(X_CUT, g + 0.022, TH + rad(1)), 40, 9.0)),      # still moving at the cut
    ])
    ride(cam, s.a, s.last, s.a, split(s.text, "SIGNATURE", "LAYERS"), [W("signature", s.a) - 2, W("of", s.a) + 2, W("starting", s.a)], near=(0.80, 0.92),
         x=-0.81, y=0.37, size=0.062, small=1.0, align="LEFT", edge=0.05, col=col, name="signature")


# ============================================================================= desk_files: shot 103


def scene_desk_files(scene):
    import desk
    import desk_props as dp
    import papers as pp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.36, 0.17))
    z, s = D["top"], S(103)
    b = s.beats[0]
    fx, fy = 0.180, -0.150
    fo = pp.study_folder("2022", "", 0.0, name="f2022").at(fx, fy, z + 0.0004, 0)
    p = pp.printout("time", name="pl").at(fx + 0.002, fy, z + 0.0016, -0.8)
    pp.set_shown(p["burst"], True)
    pp.key_open(fo, s.a + 6, s.a + 36, deg=180.15)
    slip = dp.paper_slip(s.text, size=0.0245, pad=0.010, name="files_slip").at(-0.165, fy + 0.180, z + 0.0006, 0.6)
    # the depth plot is laid on the open cover, beside it
    q = pp.printout("depth", labels=("STRAIN",), name="pl2").at(fx - 0.360, fy, z + 0.0050, 0.8)
    seq.slide(q.root, b.f - 16, b.f + 8, (-0.62, -0.03, 0.0))
    st = pp.sticker(b.text)
    st.at(fx - 0.078, fy + 0.127, z + 0.0034, -2)
    st.root.scale = (1.72,) * 3
    pp.key_stamp(st.root, W("wrong", s.a) - 6)
    cam = desk_cam(scene, s)
    cam.path([
        (s.a, desk_pose((0.028, -0.095, z), 0.70, 60, 93)),
        (b.f, desk_pose((0.000, -0.108, z), 0.77, 62, 91)),
        (s.last, desk_pose((0.000, -0.108, z), 0.745, 63, 89)),
    ])
    return slip


SCENES = [
    seq.Scene("tank_dives", (93, 94, 95), scene_tank_dives, "TABLE"),
    seq.Scene("lab_cradle", (96,), scene_lab_cradle, "LAB"),
    seq.Scene("desk_data80", (97,), scene_desk_data80, "DESK"),
    seq.Scene("tank_more", (98,), scene_tank_more, "TABLE"),
    seq.Scene("desk_replot", (99,), scene_desk_replot, "DESK"),
    seq.Scene("lab_line", (100, 101), scene_lab_line, "LAB"),
    seq.Scene("lab_into", (102,), scene_lab_into, "LAB"),
    seq.Scene("desk_files", (103,), scene_desk_files, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
