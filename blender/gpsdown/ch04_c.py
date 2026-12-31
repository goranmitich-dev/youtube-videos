"""GPS Down, chapter 4, part c: shots 66-73.

Scenes (shots):
  c_europe   (66)      TABLE  the relief map of Europe, the desk model of Galileo's three rings, a gold REAL card
  c_third    (67)      SPACE  the Galileo constellation goes gray while an UPGRADE bar fills and stalls
  c_three    (68)      TABLE  blocks 1, 2, 3 drop into a row
  c_switch   (69)      BENCH  the BACKUP EQUIPMENT switch is thrown and springs back
  c_progress (70)      BENCH  the rack display: the rebuild bar drops to zero and crawls again
  c_six      (71, 72)  DESK   one camera: six days fill gold; the strip slides away, the eight-pip day bar takes its place
  c_hold     (73)      SPACE  the dark constellation, a very slow drift (the 2D cards are drawn over it)

Run:  blender -b --factory-startup -P blender/gpsdown/ch04.py -- --list
      bash blender/gpsdown/previs.sh ch04 --stills --scene c_europe
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402

CH = seq.chapter(4)


def S(n):
    return CH.shot(n)


def W(word, after=0):
    return CH.W(word, after=after)


def _inked(objs):
    """hud.words(ink=True) leaves a first line without a tag warm white: give the white lines dark ink and a pale rim."""
    import hud
    face = seq.flat_mat("lab_ink_c", hud.INK, 1.0)
    rim = seq.flat_mat("lab_rim_pale", (0.86, 0.86, 0.84), 1.0)
    for t in objs:
        if t.data.materials[0].name.startswith("lab_face"):
            t.data.materials[0] = face
            for o in t.children:
                o.data.materials[0] = rim


# ============================================================================= 66: Europe on the table


def _real_card(col, at, eye, lines, name="c_real"):
    """A gold REAL card standing on the map on a small brass foot, turned to the camera at `eye`."""
    import bpy
    import e2f
    import gpspapers as gp
    from mathutils import Vector
    w, h = 0.188, 0.150
    p = gp.sheet(name, w, h, "ivory", 0.0016)
    r, z, g = p.root, 0.0016, gp.gold()
    for o in [r] + list(r.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    gp.slab(name + "_edge", w + 0.010, h + 0.010, 0.0012, g, r, 0, 0, -0.0014)
    gp.box_frame(r, 0, 0, w - 0.012, h - 0.012, z, 0.0016, g)
    gp.Ink().rect(-0.070, 0.022, 0.070, 0.064).build(name + "_band", g, r, z + 0.00008)
    gp.T(r, lines[0], 0.042, 0.0, 0.0322, z + 0.0004, spacing=1.14)
    gp.T(r, lines[1], 0.0375, 0.0, -0.014, z + 0.0002, max_w=w - 0.02)
    gp.T(r, lines[2], 0.0375, 0.0, -0.058, z + 0.0002, max_w=w - 0.02)
    # everything gp made may have landed in another collection: link strays into this one
    for o in r.children_recursive:
        if o.name not in col.objects:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
    e = Vector(eye) - Vector(at)
    r.rotation_euler = e.to_track_quat("Z", "Y").to_euler()
    bpy.context.view_layer.update()
    up = r.rotation_euler.to_matrix() @ Vector((0, 1, 0))
    r.location = Vector(at) + up * (h / 2 + 0.008) + Vector((0, 0, 0.010))
    brass = e2f.mat_plain("c_card_brass", (0.55, 0.36, 0.09), rough=0.3, metallic=1.0)
    foot = gp.slab(name + "_foot", 0.110, 0.030, 0.014, brass, None, 0, 0, 0, bevel=0.003)
    for c in list(foot.users_collection):
        c.objects.unlink(foot)
    col.objects.link(foot)
    side = r.rotation_euler.to_matrix() @ Vector((1, 0, 0))
    foot.location = (at[0], at[1], at[2])
    foot.rotation_euler = (0, 0, math.atan2(side.y, side.x))
    return r


def scene_c_europe(scene):
    import gpsmaps
    s = S(66)
    d = gpsmaps.build_gpsmaps("EUROPE")
    mp = d["map"]
    P0 = seq.pose((-0.055, -0.07, 0.092), 86, 0.83, 0.42, lens=40, fstop=5.6)
    P1 = seq.pose((-0.050, -0.06, 0.098), 76, 0.75, 0.35, lens=40, fstop=5.6)
    cam = seq.shot_cam(scene, s, P0, P1)
    # the three hoops turn; Germany's and Italy's control centers rise as the narrator gets to Europe
    mp.rings_turn(0.0, s.a)
    mp.rings_turn(38.0, s.last)
    mp.rings_on(1.0, s.a)
    for n, f in (("GERMANY", s.a + 8), ("ITALY", s.a + 20)):
        mp.pin_up(n, 0.0, f)
        mp.pin_up(n, 1.0, f + 12)
    for o in (mp.rings_root,):
        seq.set_linear(o) if o.animation_data else None
    m, _ = cam.view(s.a + s.frames // 2)
    at = mp.place(44.0, -13.0, 0.0)
    _real_card(d["t"]["col"], (at[0], at[1], 0.016), m.translation, s.text.split(" · "))


# ============================================================================= 67: the upgrade


def _bar(cam, scene, s, label, fill_pts, y=-0.215, w=0.66, h=0.034):
    """A crisp progress bar riding with the camera (frame-height units). fill_pts = [(frame, 0..1)]."""
    import bpy
    import e2f
    root = e2f.empty("c_bar_root")
    seq.attach(root, cam, s.a, 0.0, 0.0, depth=20.0)
    fh = 20.0 * seq.SENSOR_H / cam.view(s.a)[1]
    root.scale = (fh, fh, fh)
    white = seq.flat_mat("c_bar_white", (0.80, 0.78, 0.70), 1.0)
    dark = seq.flat_mat("c_bar_dark", (0.006, 0.008, 0.014), 1.0)
    gold = seq.flat_mat("c_bar_gold", (0.95, 0.62, 0.10), 1.0)

    def plate(name, x0, x1, y0, y1, mat, z):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, y0, 0), (x1 - x0, y0, 0), (x1 - x0, y1, 0), (0, y1, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(mat)
        o = e2f.link(bpy.data.objects.new(name, me))
        o.parent, o.location = root, (x0, 0, z)
        return seq.camera_only(o)

    b = 0.004
    plate("c_bar_rim", -w / 2 - b * 2, w / 2 + b * 2, y - h / 2 - b * 2, y + h / 2 + b * 2, white, -0.0004)
    plate("c_bar_track", -w / 2 - b, w / 2 + b, y - h / 2 - b, y + h / 2 + b, dark, -0.0002)
    fill = plate("c_bar_fill", -w / 2, w / 2, y - h / 2, y + h / 2, gold, 0.0)
    for f, v in fill_pts:
        e2f.key(fill, "scale", f, (max(0.001, v), 1, 1))
    t = seq._crisp_line("c_bar_label", label, 0.092, None, white, "CENTER", 0.06)
    t.parent, t.location, t.rotation_euler = root, (0, y + h / 2 + 0.024, 0), (0, 0, 0)


def scene_c_third(scene):
    import hud
    import orbit
    s = S(67)
    C = orbit.build_orbit("GALILEO", t0=s.a, size=1.7)
    P0 = seq.nudge(orbit.view_pose("GALILEO", "whole"), push=-0.14)
    P1 = seq.nudge(orbit.orbit_pose("GALILEO", "whole", 9), push=-0.05)
    cam = seq.shot_cam(scene, s, P0, P1, clip=orbit.CLIP)
    down = W("down", s.a)
    up = W("upgrade", s.a)
    order = orbit.near_order(C, 0, s.a)
    orbit.one_by_one(C, order, down - 4, up + 8, orbit.GRAY, 7)
    orbit.rings_level(C, [(s.a, 1.0), (down, 1.0), (up + 14, 0.45)])
    # the bar climbs, then hangs at under half as the satellites go out
    _bar(cam, scene, s, s.text.split(" ")[-1], [(s.a, 0.06), (W("went", s.a), 0.40), (down + 6, 0.47), (s.last, 0.48)])
    hud.words(cam, s.a, s.text, [s.a + 3, s.a + 8, W("went", s.a) - 4], hide=s.b, cut=True, tagline=True, edge=0.05)
    hud.check(scene)


# ============================================================================= 68: three blocks


def scene_c_three(scene):
    import hud
    import tablebits as tb
    s = S(68)
    d = tb.build_tablebits("THREE")
    drops = [W("three", s.a) - 8, W("separate", s.a) - 3, W("all", s.a) - 6]
    for b, f in zip(d["blocks"], drops):
        tb.key_drop(b, f, dur=9, height=0.30)
    cam = seq.shot_cam(scene, s, seq.pose((0.0, -0.10, 0.098), 103, 1.04, 0.27, lens=50, fstop=4.0),
                       seq.pose((0.0, -0.10, 0.092), 86, 0.92, 0.20, lens=50, fstop=4.0))
    _inked(hud.words(cam, s.a, s.text, W("three", s.a) - 4, hide=s.b, cut=True, ink=True, edge=0.05, y=0.33, cap=0.052))
    hud.check(scene)


# ============================================================================= 69, 70: the panel


def _panel(scene):
    import racks
    racks.settings(scene)
    return racks.build_racks("PANEL")


def scene_c_switch(scene):
    import hud
    import racks_parts as rp
    s = S(69)
    R = _panel(scene)
    f0 = W("Switching", s.a) + 8
    hold = max(10, W("didn't", s.a) - f0 - 4)
    rp.flip_back(R["panel"], f0, hold=hold)
    cam = seq.shot_cam(scene, s, seq.pose((-0.02, -0.35, 0.925), 74, 1.50, 0.16, lens=45, fstop=4.0),
                       seq.pose((-0.03, -0.35, 0.900), 88, 1.30, 0.09, lens=45, fstop=4.0))
    hud.words(cam, s.a, s.text, W("Switching", s.a), hide=s.b, cut=True, edge=0.05, y=0.39, near=0.25)
    hud.check(scene)


def scene_c_progress(scene):
    import hud
    import racks_parts as rp
    s = S(70)
    R = _panel(scene)
    zero = W("brought", s.a)
    rp.bar_key(R["panel"], [(s.a, 0.58), (W("cause", s.a), 0.66), (zero - 1, 0.69), (zero, 0.0), (zero + 10, 0.0), (s.last, 0.13)])
    cam = seq.shot_cam(scene, s, seq.pose((0.0, -0.35, 1.585), 103, 2.12, 0.08, lens=45, fstop=4.0),
                       seq.pose((0.0, -0.35, 1.590), 86, 1.80, 0.01, lens=45, fstop=4.0))
    hud.words(cam, s.a, s.text, zero - 4, hide=s.b, cut=True, edge=0.05, y=0.39)
    hud.check(scene)


# ============================================================================= 71, 72: six days, call it a week


def scene_c_six(scene):
    import desk
    import gpscharts as gc
    import hud
    s, t = S(71), S(72)
    desk.daylight_world(scene)
    D = desk.build_desk(None, dressing="back", mug_at=(-0.42, 0.14), calendar=False, planner=False, shelf=False)
    at = (0.0, gc.AT, D["top"] + 0.0004)
    p = gc.week_strip(7, labels=[str(i) for i in range(1, 8)]).at(*at, turn=0.8)
    # this strip carries only its numbers and the gold fills: the REAL tags and the question card go (their parts
    # would show even though the empties are hidden)
    import bpy
    for o in p["tags"] + [p["qmark"], p["fills"][6]]:        # six days: the seventh box stays empty
        for c in list(o.children_recursive) + [o]:
            bpy.data.objects.remove(c)
    gc.key_fill(p, s.a + 3, s.a + 30, 6)
    # the strip slides up the desk and out of the picture (lifted a little, to clear what lies behind)
    seq.keys(p.root, "location", [(t.a, at), (t.a + 5, (0.0, gc.AT + 0.02, D["top"] + 0.030)),
                                  (t.a + 19, (0.0, gc.AT + 0.56, D["top"] + 0.085))])
    seq.only([p.root], 0, t.a + 20)
    # one camera for both shots
    P0 = seq.pose((0.0, gc.AT + 0.012, D["desk_z"]), 97, 0.445, 0.86, lens=55, fstop=8.0)
    P1 = seq.pose((0.0, gc.AT + 0.012, D["desk_z"]), 84, 0.385, 0.75, lens=55, fstop=8.0)
    cam = seq.Cam(scene, "cam_71", lens=55, fstop=8.0, clip=(0.03, 60.0), shift=-0.045)
    cam.cut(s.a)
    P2 = seq.pose((0.0, gc.AT + 0.10, D["desk_z"]), 77, 0.86, 0.66, lens=55, fstop=8.0)
    cam.drift(s.a, t.last, P0, P2)
    cam.path([(t.a, P1)])
    _inked(hud.words(cam, s.a, s.text, [s.a + 1, s.a + 3, s.a + 8], hide=t.a, cut=True, ink=True, edge=0.05, tagline=True, y=0.34, cap=0.050))
    tag, line = t.text.split(" · ")
    hud.daybar(cam, scene, t.a, t.b, 0, line=line, tag=tag, big=(t.b - 1, t.b + 17), pop=True, all_lit=t.a + 9, ink=True, edge=0.05)
    hud.check(scene)


# ============================================================================= 73: the hold under the cards


def scene_c_hold(scene):
    import orbit
    s = S(73)
    C = orbit.build_orbit("GPS", light="DUSK", t0=s.a, size=1.35, speed=0.3, start=orbit.GRAY)
    orbit.rings_level(C, [(s.a, 0.8)])
    cam = seq.shot_cam(scene, s, orbit.view_pose("GPS", "whole"), seq.nudge(orbit.orbit_pose("GPS", "whole", 11), push=0.03), clip=orbit.CLIP)
    seq.hold(scene, s, s)
    return cam


SCENES = [
    seq.Scene("c_europe", (66,), scene_c_europe, "TABLE"),
    seq.Scene("c_third", (67,), scene_c_third, "SPACE"),
    seq.Scene("c_three", (68,), scene_c_three, "TABLE"),
    seq.Scene("c_switch", (69,), scene_c_switch, "BENCH"),
    seq.Scene("c_progress", (70,), scene_c_progress, "BENCH"),
    seq.Scene("c_six", (71, 72), scene_c_six, "DESK"),
    seq.Scene("c_hold", (73,), scene_c_hold, "SPACE"),
]


if __name__ == "__main__":
    seq.parts_main(4)
