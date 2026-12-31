"""GPS Down (video 17, photoreal remake), chapter 7 "Days 3 and 4: what doesn't break", part A: shots 116-123.

Frames here are chapter-local (0 = video frame 15468; see seq.py). Seven scenes, one .blend each:
  a_guess      TABLE, the power plant and the ticker board; a green check turns up at each       shot 116 (day bar: day 3)
  a_town       OUTDOORS, Solar Superstorm's town at night without its aurora: six more streets of copies, and behind
               the fields a ridge with a transmission line and the utility truck (both built here)    shots 117, 123 (showpieces)
  a_covers     DESK, two report covers slide in side by side, a gold REAL tag above them         shot 118
  a_quote      DESK, the quote card; the highlighter runs over the words as they are spoken      shot 119
  a_generator  BENCH, the cut-open generator turning, the smooth sine on the scope               shot 120
  a_panel      BENCH, the instrument panel: the three best instruments go dark one by one        shot 121
  a_line       OUTDOORS, the broken line; the pin flickers out, the camera turns with the truck  shot 122 (showpiece)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch07.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch07 --stills --scene a_town --jobs 1

On-screen words are the timeline's strings: printed on the covers, the tag and the quote card at the desk, mid-air
(hud.words) everywhere else.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(7)
S = CH.shot
W = CH.W
rad = math.radians


def small_file():
    """The two outdoor scenes are saved compressed: they travel to the GPU three times as fast."""
    bpy.context.preferences.filepaths.use_file_compression = True


def view(v):
    """A set module's view tuple (target, az, dist, height, lens, fstop) as a pose."""
    return pose(v[0], v[1], v[2], v[3], lens=v[4], fstop=v[5])


def desk_pose(target, width, elev=62.0, az=90.0, lens=55, fstop=5.6):
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


# ============================================================================= a_guess: shot 116


def scene_a_guess(scene):
    import hud
    import tablebits as tb
    seq.fix_path()
    s, beat = S(116), S(116).beats[0]
    d = tb.build_tablebits("SURPRISE")
    tb.set_plant(d["plant"], 1.0)
    tb.set_ticker(d["ticker"], 0.35, 1.0, s.a)
    tb.set_ticker(d["ticker"], 1.0, 1.0, s.last)
    for k, at in (("check_plant", (-0.085, -0.235, 0.0)), ("check_ticker", (0.300, -0.200, 0.0))):      # larger than the set made them
        big = e2f.empty(k + "_big", at, d["col"])
        big.scale = (1.45,) * 3
        d[k]["root"].parent, d[k]["root"].location = big, (0.0, 0.0, 0.0)
    tb.key_check(d["check_plant"], beat.f + 4, 9)
    tb.key_check(d["check_ticker"], beat.f + 13, 9)
    p0 = view(tb.view("SURPRISE", "surprise"))
    p0 = seq.nudge(p0, push=0.02, pan=(0.0, 0.0, 0.045))              # the models low, room for the words above them
    cam = seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.10, orbit=-5.0), clip=(0.02, 60.0))
    hud.daybar(cam, scene, s.a, s.b, 3, tag="SCENARIO", ink=True, pop=True)
    f = W("second", s.a)
    hud.words(cam, s.a, s.text, [s.a, s.a, f], hide=beat.f - 1, ink=True, bar="SCENARIO", name="t116")
    hud.words(cam, s.a, beat.text, beat.f + 5, hide=s.b, cut=True, ink=True, bar="SCENARIO", name="t116b")
    hud.check(scene)


# ============================================================================= a_town: shots 117, 123

LINE_Y = 338.0                                       # the transmission line runs east-west along the ridge
TOWERS_X = [-1150.0 + 230.0 * k for k in range(11)]
ARMS = [(19.5, 5.4), (25.0, 6.4), (30.5, 5.0)]


def ridge_z(x, y):
    import land_parts as LP
    x, y = np.asarray(x, float), np.asarray(y, float)
    t = np.clip((y - 250.0) / 85.0, 0, 1)
    up = t * t * (3 - 2 * t)
    return -1.0 + up * (27.0 + 9.0 * LP.fbm(x, y * 0.4, 1 / 420.0, 2, 0.45, 5.0)) + up * 1.2 * LP.fbm(x, y, 1 / 40.0, 3, 0.5, 2.0)


def build_ridge(col):
    """The ridge, its transmission line and the utility truck: (truck, place(frame, x))."""
    import yard as YD
    import yard_parts as Y
    import pad as P
    import nightline_parts as N
    seq.fix_path()
    xs, ys = np.arange(-1500.0, 1501.0, 12.0), np.concatenate([np.arange(245.0, 470.0, 5.0), np.arange(470.0, 1200.0, 40.0)])
    N.terrain(col, "ridge", xs, ys, ridge_z, e2f.mat_plain("ridge_grass", (0.040, 0.050, 0.022), rough=0.95))
    galv, wire = Y.mat_galv("tower_galv", 0.72), e2f.mat_plain("line_wire", (0.52, 0.53, 0.55), rough=0.42, metallic=0.55)
    glass, conc = Y.mat_porcelain("line_glass", (0.36, 0.40, 0.42)), Y.mat_conc("tower_concrete")
    g = P.Geo()
    YD._tower(g, 0.0, 0.0, 0.0)
    for h, r in ARMS:
        for sd in (-1, 1):
            Y.string(g, (sd * r, 0, h), (sd * r, 0, h - 2.7), 2, 0, r=0.17, pitch=0.19)
    src = g.finish("tower_0", col, [galv, conc, glass])
    hang = []
    for i, x in enumerate(TOWERS_X):
        o = src if i == 0 else e2f.link(bpy.data.objects.new(f"tower_{i}", src.data), col)
        z = float(ridge_z(x, LINE_Y)) - 0.5
        o.location, o.rotation_euler = (x, LINE_Y, z), (0, 0, rad(90))
        hang.append([Vector((x, LINE_Y + sd * r, z + h - 2.7)) for sd in (1, -1) for h, r in ARMS] + [Vector((x, LINE_Y, z + 37))])
    w = P.Geo()
    for a, b in zip(hang, hang[1:]):
        for p, q in zip(a, b):
            w.pipe([p.lerp(q, t / 24) - Vector((0, 0, 28.0 * (t / 24) * (1 - t / 24))) for t in range(25)], 0.085, 0, 5)
    w.finish("ridge_wires", col, [wire], smooth=True, recalc=False)
    N.controls(search=1.0, head=1.0, beacon=1.0, stars=1.0)
    T = N.truck(col)

    def place(f, x):
        y = LINE_Y - 16.0
        za, zb = float(ridge_z(x - 1.8, y)), float(ridge_z(x + 1.8, y))
        r = T["root"]
        r.location, r.rotation_euler = (x, y, (za + zb) / 2), (0, -math.atan2(zb - za, 3.6), 0)
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_euler", frame=f)
    return T, place


def more_streets(col):
    """Six more streets beside the town's own (the two nearest with their lamps): linked copies of its houses, trees, cars, poles and lamps."""
    skip = ("ground", "hills", "grass", "aurora", "night_fill", "shrubs", "fences")
    src = [o for o in col.all_objects if o.parent is None and o.type in ("MESH", "LIGHT", "EMPTY", "CURVE") and not o.name.startswith(skip) and o.location.y < 190 and abs(o.location.x) < 45]
    print("STREET", len(src), sorted({o.name.split(".")[0].rstrip("_0123456789") for o in src}))
    side = e2f.collection("side_streets")
    turn = Matrix.Rotation(math.pi, 4, "Z")
    for m, lamps in ((Matrix.Translation((-74, 96, 0)) @ turn, True), (Matrix.Translation((76, 112, 0)) @ turn, True), (Matrix.Translation((-148, 22, 0)), False),
                     (Matrix.Translation((151, 30, 0)), False), (Matrix.Translation((-222, 104, 0)) @ turn, False), (Matrix.Translation((226, 96, 0)) @ turn, False)):
        for o in src:
            if o.type == "LIGHT" and not lamps:               # the far streets only glow
                continue
            family = [o] + list(o.children_recursive)
            made = {}
            for q in family:
                c = q.copy()                                   # the data is shared
                made[q] = c
                side.objects.link(c)
            for q, c in made.items():
                if q.parent in made:
                    c.parent = made[q.parent]
            made[o].matrix_world = m @ o.matrix_world


def scene_a_town(scene):
    import town
    seq.fix_path()
    import hud
    a, b = S(117), S(123)
    St = town.build_town("SKY", level=0.0, reach=0.0, windows=1.0, porch=1.0, street=1.0, gain=3.6, light=1.0)
    St["aurora"]["obj"].hide_render = St["aurora"]["obj"].hide_viewport = True             # a plain starry night
    scene.cycles.transparent_max_bounces = 24
    St["hills"].scale.z = 0.45
    col = St["col"]
    bpy.context.view_layer.update()
    more_streets(col)
    T, place = build_ridge(col)
    import nightline as NL
    seq.fix_path()
    NL._night_sky(scene)                                  # the same starry night as the power line's shot (122)
    for elev, az, energy, color in ((38, 215, 1.5, (0.60, 0.75, 1.0)), (20, 110, 0.6, (0.50, 0.68, 1.0))):
        li = bpy.data.lights.new("moon", "SUN")
        li.energy, li.color, li.angle = energy, color, 0.03
        o = e2f.link(bpy.data.objects.new("moon", li), col)
        v = Vector((math.sin(rad(az)) * math.cos(rad(elev)), math.cos(rad(az)) * math.cos(rad(elev)), math.sin(rad(elev))))
        o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    # 117: the truck has not come yet; 123: it drives slowly east along the line, its searchlight on the wires
    e2f.visible(T["root"], b.a, None)
    fr = list(range(b.a, b.b, 3)) + [b.last]
    x_at = lambda f: -95.0 + 12.0 * (f - b.a) / 30.0  # noqa: E731
    pts = []
    for f in fr:
        x = x_at(f)
        place(f, x)
        t = 2 * math.pi * (f - b.a) / 80.0
        pts.append((f, (x + 40 + 16 * math.sin(t), LINE_Y, float(ridge_z(x + 40, LINE_Y)) + 21 + 6 * math.cos(t * 0.7))))
    seq.set_linear(T["root"], set(fr))
    seq.keys(T["aim"], "location", pts, True)

    p0 = seq.look((-1.0, -58.0, 9.0), (-1.0, 42.0, 9.5), lens=26)
    p1 = seq.look((-1.0, -49.0, 10.5), (-1.0, 51.0, 11.0), lens=26)
    cam = seq.shot_cam(scene, a, p0, p1, clip=town.CLIP)
    hud.words(cam, a.a, a.text, W("power", a.a), hide=a.b, cut=True, edge=0.05, name="t117")
    q0 = seq.look((46.0, -112.0, 40.0), (6.0, 88.0, 14.5), lens=30)
    q1 = seq.look((26.0, -108.0, 42.0), (2.0, 92.0, 17.0), lens=31)
    cam = seq.shot_cam(scene, b, q0, q1, clip=town.CLIP)
    hud.words(cam, b.a, b.text, [W("lights", b.a), W("repairs", b.a)], hide=b.b, cut=True, edge=0.05, name="t123")
    hud.check(scene)
    small_file()


# ============================================================================= a_covers, a_quote: shots 118, 119


def desk_top(gp, **over):
    import desk
    opts = {"mug_at": gp.MUG, **gp.LIGHT, **over}
    return desk.build_desk(None, dressing="back", calendar=False, planner=False, **opts)["top"]


def scene_a_covers(scene):
    import gpspapers as gp
    import forecast as fc
    seq.fix_path()
    s = S(118)
    real, year, energy, homeland = s.text.split(" · ")
    z = desk_top(gp, mug_at=(-0.36, 0.13)) + 0.0004
    a = fc.report([energy], w=0.232, h=0.215, name="cov_energy", color="navy", size=0.031).at(-0.124, -0.135, z, 2.0)
    b = fc.report([homeland], w=0.232, h=0.215, name="cov_homeland", color="ink_green", size=0.031).at(0.124, -0.135, z, -2.0)
    tag = fc.tag(f"{real}  {year}", gold=True, h=0.052, size=0.034, name="cov_real").at(0.0, 0.020, z, 1.0)
    f = W("Department", s.a)
    seq.slide(a.root, s.a - 14, f + 6, (-0.45, 0.02, 0.0))
    f = W("Homeland", s.a)
    seq.slide(b.root, f - 14, f + 6, (0.45, 0.02, 0.0))
    f = W("both", s.a)
    seq.slide(tag.root, f - 4, f + 14, (0.02, 0.30, 0.0))
    p0 = desk_pose((0.0, -0.116, z), 0.570, 68, 92)
    seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.05, orbit=-4.0), clip=(0.03, 60.0))


def scene_a_quote(scene):
    import gpspapers as gp
    seq.fix_path()
    s = S(119)
    said, source = s.text.split(" · ")
    z = desk_top(gp) + 0.0004
    card = gp.quote("\u201c" + said.strip('"') + "\u201d", source).at(0.0, -0.105, z, -2)
    card["source"].data.size = 0.0215
    card["source"].location.y -= 0.002
    f0, f1 = W("grid", s.a) - 4, W("operate", s.a) + 6
    gp.key_highlight(card, f0, f1)
    p0 = desk_pose((0.0, -0.126, z), 0.382, 64, 92)
    seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.07, orbit=-4.0), clip=(0.03, 60.0))


# ============================================================================= a_generator, a_panel: shots 120, 121


def scene_a_generator(scene):
    import hud
    import racks
    import racks_parts as rp
    seq.fix_path()
    s = S(120)
    R = racks.build_racks("GEN")
    rp.gen_run(R["gen"], s.a - 2, s.b + 2, 0.8)
    p0 = pose((0.07, -0.05, 1.20), 82, 2.10, 0.37, lens=42, fstop=5.6)
    cam = seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.045, orbit=9.0))
    hud.words(cam, s.a, s.text, W("generator", s.a), hide=s.b, cut=True, edge=0.05, name="t120")
    hud.check(scene)


def scene_a_panel(scene):
    import hud
    import racks
    import racks_parts as rp
    seq.fix_path()
    s = S(121)
    R = racks.build_racks("INSTR")
    rp.instr_out(R["panel6"], [3, 4, 5], W("loses", s.a) + 2, step=11, fade=6)
    p0 = pose((0.0, -0.15, 1.52), 84, 3.15, 0.05, lens=40, fstop=5.6)
    cam = seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.05, orbit=7.0))
    hud.words(cam, s.a, s.text, W("loses", s.a), hide=s.b, cut=True, edge=0.05, name="t121")
    hud.check(scene)


# ============================================================================= a_line: shot 122


def scene_a_line(scene):
    import hud
    import nightline as NL
    seq.fix_path()
    s = S(122)
    L = NL.build_nightline("LINE")
    gz = L["ground"]
    out = W("working", s.a)
    NL.flicker_out(L, W("break", s.a), out + 6)
    # the utility truck stands dark by the road until the pin is dead; then its lamps come on and it drives off along
    # the line, the searchlight climbing the hanging wires to the tower
    f0 = W("and", out) - 2
    NL.drive(L, f0 + 6, f0 + 156, 136.0, 196.0, ease=True)
    NL.sweep(L, f0, s.last, ahead=(26.0, 78.0), up=(7.0, 25.0), period=118)
    for k, d in (("beacon", 0), ("head", 2), ("search", 7)):
        L["key"](k, [(s.a, 0.0), (f0 + d, 0.0), (f0 + d + 4, 1.0)])
    cam = seq.Cam(scene, "cam_122", lens=26, clip=NL.CLIP).cut(s.a)
    at = lambda x, y, up: (x, y, gz(x, y) + up)  # noqa: E731
    L["pin"].rotation_euler.z = 0.50              # it faces this shot's camera
    cam.path([
        (s.a, seq.look(at(164, -76, 5.4), at(131, 0, 10.5), lens=26)),
        (out + 4, seq.look(at(161, -66, 4.2), at(132, 0, 10.5), lens=26)),
        (s.last, seq.look(at(155, -57, 3.4), at(174, -10, 9.0), lens=24)),
    ])
    hud.words(cam, s.a, s.text, [out, W("crew", s.a)], hide=s.b, cut=True, edge=0.05, follow=True, name="t122")
    hud.check(scene)
    small_file()


SCENES = [
    seq.Scene("a_guess", (116,), scene_a_guess, "TABLE"),
    seq.Scene("a_town", (117, 123), scene_a_town, "OUTDOORS"),
    seq.Scene("a_covers", (118,), scene_a_covers, "DESK"),
    seq.Scene("a_quote", (119,), scene_a_quote, "DESK"),
    seq.Scene("a_generator", (120,), scene_a_generator, "BENCH"),
    seq.Scene("a_panel", (121,), scene_a_panel, "BENCH"),
    seq.Scene("a_line", (122,), scene_a_line, "OUTDOORS"),
]

if __name__ == "__main__":
    seq.parts_main(7)
