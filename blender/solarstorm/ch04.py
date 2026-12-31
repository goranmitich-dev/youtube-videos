"""Solar Superstorm (video 16, photoreal remake), chapter 4 "The longest afternoon": shots 34-43 (1533 frames).

Frames here are chapter-local (see seq.py). Four scenes, one .blend each:
  tab_track    TABLE, the Sun-to-Earth track: the cloud creeps to a third of the way, the countdown runs    shot 34
  desk_binder  DESK: the binder opens; the two checklists; forecast card and compass; the calm end          35, 41, 42, 43
  tab_grid     TABLE, the model grid: cones lift, extra plants start, the load gauges drop                  36, 37, 38
  tab_nz       TABLE, the New Zealand relief map: lines drawn in, three switched out, shields up            39, 40

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch04.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch04 --stills --scene tab_nz --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. Shot 34's are on an enamel plaque on the
track, 35's and 42's on desk cards, 41's on the clipboards themselves; over the grid and the map they are crisp
labels that ride with the camera. Shot 43 is a 2D card: the desk simply drifts on under it.
"""
import math
import os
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

CH = seq.chapter(4)
S = CH.shot
W = CH.W
rad = math.radians

GOLD = (0.95, 0.72, 0.25)
PALE_BLUE = (0.62, 0.80, 1.0)
INK = (0.008, 0.012, 0.025)


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def color(name, c):
    return bpy.data.materials.get(name) or e2f.mat_plain(name, c, rough=0.6)


def ride_focus(cam, texts, a, b, at):
    """Labels made with follow=True for frame `at` keep their place in the picture; this also keeps them in focus
    while the camera travels: their distance follows the focus distance (every 3 frames, a..b)."""
    def dist(f):
        m, _ = cam.view(f)
        return (cam.rig.pivot.matrix_world.translation - m.translation).length
    d0 = dist(at)
    hold = e2f.empty(texts[0].name + "_hold", (0, 0, 0))
    hold.parent = cam.rig.cam
    for o in texts:
        o.parent = hold
    seq.keys(hold, "scale", [(f, (dist(f) / d0,) * 3) for f in list(range(a, b, 3)) + [b]], linear=True)


def desk_pose(target, width, elev=60.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


# ============================================================================= tab_track: shot 34


def plaque(T, col, x, lines):
    """A midnight-blue enamel plaque on two brass posts above the track's back panel: (text, size, color) lines."""
    import table_models as tm
    r = tm.root_at("plaque34", (x, 0.100, 0.0), 0.0, col, T["root"])
    w, h, z0 = 0.80, 0.318, 0.215
    for s in (-1, 1):
        tm.cyl(f"plaque_post{s}", 0.003, 0.03, z0 + 0.01, col, tm.mats()["brass"], loc=(s * (w / 2 - 0.03), 0.008, 0), parent=r, seg=16)
    for name, dw, dy, mat in (("plaque_rim", 0.010, 0.003, tm.mats()["brass"]), ("plaque_face", 0.0, 0.0, color("plaque_blue", (0.010, 0.018, 0.050)))):
        o = e2f.box(name, (w + dw, 0.006, h + dw), (0, dy, z0 + h / 2), col, mat, bevel=0.002)
        o.parent = r
    out, z = [], z0 + h - 0.012
    for i, (body, size, c) in enumerate(lines):
        z -= size * 0.55
        m = seq.flat_mat(f"plaque_ink{i}", c, 1.0)
        t = e2f.text(f"plaque_t{i}", body, size, (0, 0, 0), 0.0, col, m, extrude=0.0002, align="CENTER")
        t.data.bevel_depth = 0.0
        t.parent = r
        t.location = (0, -0.0042, z)
        t.rotation_euler = (rad(90), 0, 0)
        out.append(t)
        z -= size * 0.55 + 0.009
    return out


def scene_tab_track(scene):
    import table
    import track
    s = S(34)
    table.build_table(**track.ROOM)
    col = e2f.collection("track")
    T = track.track(col, beads=False, envelope=False)
    for part in (T["ray"]["root"], T["ray"]["tip"], T["fast"]["root"]):
        seq.only([part], s.b + 1, s.b + 2)
    # the cloud creeps to a third of the way; the slide on the long bar creeps with the afternoon
    for f, u in ((s.a, 0.0), (s.last, 1.0)):
        track.set_cloud(T, 0.255 + 0.085 * u, size=1.35, glow=1.0, frame=f)
        track.set_countdown(T, 0.20 + 0.17 * u, frame=f)
    for o in (T["cloud"]["root"], T["bar"]["slide"], T["bar"]["lit"]):
        seq.set_linear(o)
    lines = words(s.text, "SCENARIO", "AFTERNOON", "NOW WE WAIT")
    plaque(T, col, track.x_of(0.30), [(lines[0], 0.088, PALE_BLUE), (lines[1], 0.083, (0.93, 0.88, 0.74)), (lines[2], 0.083, (0.93, 0.88, 0.74))])
    cam = seq.Cam(scene, "cam_34", lens=50, fstop=5.6).cut(s.a)
    cam.drift(s.a, s.last, pose((-0.025, -0.10, 0.180), 103, 2.20, 0.94, lens=50, fstop=5.6), pose((-0.035, -0.10, 0.185), 95, 2.02, 0.83))


# ============================================================================= desk_binder: shots 35, 41, 42, 43

BINDER_AT = (-0.385, -0.170)
OPS_AT, AIR_AT = (-0.010, -0.105), (0.205, -0.105)
FCARD_AT = (0.440, -0.115)
COMPASS_AT = (0.705, -0.138)


def two_line_item(board, item):
    """The clipboard's ticked line, set in two lines of bigger letters so that it reads on a phone."""
    o = next(c for c in board.root.children if c.type == "FONT" and c.data.body == item)
    o.data.body = item.replace(" ", "\n")
    o.data.size = 0.026
    o.data.space_line = 1.0
    o.scale = (1, 1, 1)
    o.location.y = 0.030
    o.location.x += 0.008
    return o


def scene_desk_binder(scene):
    import desk
    import forecast as fc
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False, mug_at=(-0.70, 0.10))
    z = D["top"] + 0.0004

    # ---- shot 35: the binder opens
    s35 = S(35)
    b = fc.binder().at(BINDER_AT[0], BINDER_AT[1], z, -3)
    fc.key_open(b, W("have", s35.a) - 2, W("plan", s35.a) + 8, deg=178.0)
    c35 = fc.card(words(s35.text, "THE GRID HAS", "A WRITTEN PLAN"), w=0.36, h=0.116, size=0.040, name="card35").at(BINDER_AT[0] + 0.01, 0.042, z + 0.001, -1.5)
    seq.slide(c35.root, s35.a - 8, s35.a + 14, (0.0, 0.22, 0.0))

    # ---- shot 41: two checklists, each ticked as it is named
    s41 = S(41)
    ops = fc.ops_checklist().at(OPS_AT[0], OPS_AT[1], z, 2.5)
    air = fc.dispatch_board().at(AIR_AT[0], AIR_AT[1], z, -2.5)
    two_line_item(ops, "SATELLITES READY")
    two_line_item(air, "AIRLINES READY")
    fc.key_draw(ops["ticks"], W("ready", s41.a) - 4, W("ready", s41.a) + 8)
    fc.key_draw(air["ticks"], W("airlines", s41.a), W("airlines", s41.a) + 12)

    # ---- shot 42: the forecast card, then the compass
    s42 = S(42)
    beat = s42.beats[0]
    fcard = fc.forecast_card().at(FCARD_AT[0], FCARD_AT[1], z, -2)
    fc.key_pulse(fcard, s42.a, s42.last, period=26)
    comp = fc.compass().at(COMPASS_AT[0], COMPASS_AT[1], z, 0)
    comp.root.scale = (0.85,) * 3
    f, k = beat.f - 30, 0
    while f <= S(43).last:
        swing = 1.0 if f < S(43).a else max(0.25, 1.0 - (f - S(43).a) / 300.0)
        fc.needle(comp, 90.0 + (-88.0 if k % 2 == 0 else 86.0) * swing, f)
        f += 17
        k += 1
    n1 = fc.card(words(s42.text, "ONE NUMBER", "DOESN'T EXIST YET"), w=0.30, size=0.029, name="card42").at(FCARD_AT[0] - 0.02, 0.040, z + 0.001, 1.0)
    n2 = fc.card([beat.text], w=0.27, size=0.029, name="card42b").at(COMPASS_AT[0], -0.004, z + 0.001, -1.0)
    seq.slide(n1.root, s42.a - 10, s42.a + 12, (0.0, 0.24, 0.0))
    seq.slide(n2.root, beat.f - 2, beat.f + 16, (0.36, 0.02, 0.0))

    # ---- cameras
    clip = (0.03, 60.0)
    cam = seq.Cam(scene, "cam_35", lens=55, fstop=8.0, clip=clip).cut(s35.a)
    cam.path([
        (s35.a, desk_pose((BINDER_AT[0] - 0.035, -0.100, z), 0.61, 58, 96)),
        (s35.last, desk_pose((BINDER_AT[0] - 0.095, -0.100, z), 0.65, 61, 90)),
    ])
    mid = ((OPS_AT[0] + AIR_AT[0]) / 2, -0.128, z)
    seq.shot_cam(scene, s41, desk_pose(mid, 0.465, 66, 94), desk_pose(mid, 0.44, 68, 88), clip=clip)
    cam = seq.Cam(scene, "cam_42", lens=55, fstop=8.0, clip=clip).cut(s42.a)
    cam.path([
        (s42.a, desk_pose((FCARD_AT[0], -0.064, z), 0.53, 60, 93)),
        (beat.f - 12, desk_pose((FCARD_AT[0] + 0.01, -0.062, z), 0.49, 60, 90)),
        (beat.f + 16, desk_pose((COMPASS_AT[0] - 0.045, -0.108, z), 0.52, 55, 90)),
        (s42.last, desk_pose((COMPASS_AT[0] - 0.035, -0.108, z), 0.48, 53, 86)),
    ])
    s43 = S(43)
    cam = seq.Cam(scene, "cam_43", lens=45, fstop=5.6, clip=clip).cut(s43.a)
    cam.drift(s43.a, s43.last, desk_pose((0.30, -0.06, z + 0.03), 1.16, 40, 76, 45, 5.6), desk_pose((0.02, -0.05, z + 0.03), 1.04, 37, 100, 45, 5.6))


# ============================================================================= tab_grid: shots 36, 37, 38


def lift_cones(G, part, a, b):
    """Take some of the cones away, one after another, from frame a to b: a small hop off the ground, then each
    shrinks to nothing. (gm.cones lifts them high and toward the camera, across the words.)"""
    step = (b - a - 18) / max(1, len(part) - 1)
    for k, (root, home, i) in enumerate(part):
        f = int(round(a + step * k))
        for fr, up, size in ((f, 0.0, 1.0), (f + 9, 0.034, 1.0), (f + 18, 0.050, 0.001)):
            seq.keys(root, "location", [(fr, (home.x, home.y, home.z + up))])
            seq.keys(root, "scale", [(fr, (size,) * 3)])
        for o in [root] + list(root.children_recursive):
            for path in ("hide_render", "hide_viewport"):
                e2f.key(o, path, f + 17, False)
                e2f.key(o, path, f + 18, True)


def grid_words(cam, shot, lines, width, y=0.355):
    """The shot's number and words on a white plate that rides with the camera, above the model."""
    show, near = shot.a + 4, 0.06
    hide = shot.b
    kw = dict(hide=hide, cut=True, near=near, follow=True, mat=color("ink_lab", INK), name=f"grid_{shot.n}")
    ts = seq.labels(cam, shot.a, lines[:1], show, y=y + 0.040, size=0.098, **kw)
    ts += seq.labels(cam, shot.a, lines[1:], show, y=y - 0.064, size=0.080, **dict(kw, name=f"grid_{shot.n}w"))
    m, lens = cam.view(shot.a)
    depth = -ts[0].location.z
    fh = depth * seq.SENSOR_H / lens
    w, h = width * fh, 0.270 * fh
    plate = e2f.box(f"plate_{shot.n}", (w, h, 0.0002), (0, 0, 0), None, seq.flat_mat("plate_white", (0.93, 0.91, 0.85), 1.0), bevel=0)
    seq.camera_only(plate)
    plate.parent = cam.rig.cam
    plate.location = (0, (y - 0.004) * fh, -depth * 1.002)
    seq.appear(plate, show, 10)
    seq.cut_off(plate, hide)
    ride_focus(cam, ts + [plate], shot.a, shot.last, shot.a)


def scene_tab_grid(scene):
    import gridmodel as gm
    import table
    G = gm.build_gridmodel("GRID")
    s36, s37, s38 = S(36), S(37), S(38)

    # 36: maintenance ends: cones off the front line, which closes again; then cones off the transformer
    gm.show(G, "cones", True)
    line_cones, xf_cones = G["cones"][:4], G["cones"][4:]
    f0 = W("maintenance", s36.a) - 6
    lift_cones(G, line_cones, f0, f0 + 40)
    gm.open_line(G, 0, 1.0, f0 + 14)
    gm.open_line(G, 0, 0.0, f0 + 44)
    f1 = W("transformer", s36.a) - 4
    lift_cones(G, xf_cones, f1, f1 + 36)

    # 37: two more plants start
    gm.value(G, "extra", 0.0, s37.a)
    gm.value(G, "extra", 0.0, W("extra", s37.a) - 8)
    gm.value(G, "extra", 1.0, W("online", s37.a) + 6)

    # 38: the gauges stand high, then drop to a comfortable level
    gm.show(G, "gauges", False, s37.a)
    gm.show(G, "gauges", True, s38.a)
    g0 = W("run", s38.a)
    for i, (hi, lo) in enumerate(((0.82, 0.34), (0.88, 0.30), (0.76, 0.38))):
        gm.load(G, i, hi, s38.a)
        gm.load(G, i, hi, g0 + 8 * i)
        gm.load(G, i, lo, g0 + 40 + 8 * i)

    cam = seq.Cam(scene, "cam_36", lens=50, fstop=4.5).cut(s36.a)
    cam.path([
        (s36.a, pose((-0.055, -0.085, 0.055), 80, 0.55, 0.27, lens=50, fstop=4.5)),
        (f0 + 44, pose((-0.040, -0.085, 0.055), 85, 0.50, 0.245)),
        (f1 + 2, pose((0.285, -0.050, 0.060), 78, 0.53, 0.27)),
        (s36.last, pose((0.300, -0.048, 0.060), 72, 0.47, 0.245)),
    ])
    grid_words(cam, s36, s36.text.split(" · "), 1.02)

    cam = seq.shot_cam(scene, s37, pose((-0.440, -0.075, 0.075), 106, 0.74, 0.34, lens=50, fstop=4.5), pose((-0.445, -0.085, 0.075), 96, 0.66, 0.30))
    grid_words(cam, s37, s37.text.split(" · "), 1.00)

    cam = seq.shot_cam(scene, s38, pose((-0.015, -0.040, 0.085), 99, 0.78, 0.29, lens=50, fstop=4.5), pose((-0.005, -0.040, 0.080), 87, 0.66, 0.245))
    grid_words(cam, s38, s38.text.split(" · "), 1.44)


# ============================================================================= tab_nz: shots 39, 40

NZ_OUT = ("south_west", "lakes", "north")


def reveal_line(mp, name, a, b):
    """Draw one long line in from its south-west end in frames a..b (a wipe along the map's X); the switch arms,
    which have their own coordinates, grow in at the two ends."""
    ln = mp.lines[name]
    xs = [p.x for p in ln["ground"]]
    x0, x1 = min(xs) - 0.012, max(xs) + 0.016
    wire = seq.own_material(ln["wires"], f"rv_{name}")
    for o, mats in ((ln["pylons"], range(2)), (ln["wires"], range(1))):
        for i in mats:
            m = seq.own_material(o, f"rvp_{name}{i}", i) if o is ln["pylons"] else wire
            seq.add_reveal(m, "OBJECT", soft=0.006)
            seq.val_keys(m, "reveal", [(a, x0), (b, x1)], linear=True)
    for hinge, f in zip(ln["arms"], (a, b)):
        e2f.pop(hinge, f, 6, 1.0)
    return wire


def paint_dead(mat, color):
    """The color a switched-out wire turns (the set's near-black gray is lost on the land at this size)."""
    mixes = [n for n in mat.node_tree.nodes if n.type in ("MIX", "MIX_RGB")]
    for n in mixes:
        socks = [s for s in n.inputs if s.type == "RGBA"]
        if socks and not socks[0].is_linked and abs(socks[0].default_value[0] - 0.20) < 0.02:
            socks[0].default_value = color
            return
    raise SystemExit("the wire material's gray was not found")


def scene_tab_nz(scene):
    import maps
    d = maps.build_maps("NZ", dim=0.72)
    mp = d["map"]
    s39, s40 = S(39), S(40)
    beat = s40.beats[0]

    f = W("grid", s39.a) - 10
    wires = {}
    for i, name in enumerate(("south_west", "lakes", "coast", "north")):
        wires[name] = reveal_line(mp, name, f + 13 * i, f + 13 * i + 34)

    off = W("off", s40.a)
    for i, name in enumerate(NZ_OUT):
        a = off - 14 + 12 * i
        mp.open_line(name, 0.0, a)
        mp.open_line(name, 1.0, a + 18)
        # the drawn-in wires have their own material: gray them together with the switch arms
        for sock in (mp.lines[name]["live"], wires[name].node_tree.nodes["live"].outputs[0]):
            for fr, v in ((a + 8, 1.0), (a + 24, 0.0)):
                sock.default_value = v
                sock.keyframe_insert("default_value", frame=fr)
    for name in NZ_OUT:
        for m in (mp.lines[name]["mat"], wires[name]):
            paint_dead(m, (0.62, 0.66, 0.72, 1.0))
    up = W("protect", s40.a) - 4
    for i in range(6):
        mp.shield_up(i, 0.0, up + 6 * i - 1)
        mp.shield_up(i, 1.55, up + 6 * i + 7)
        mp.shield_up(i, 1.30, up + 6 * i + 13)
    for g in ("south", "north"):
        mp.lights(1.0, g, beat.f - 6)
        mp.lights(1.9, g, beat.f + 10)
        mp.lights(1.35, g, beat.f + 30)

    def P(lat, lon):
        v = mp.place(lat, lon)
        return (v[0], v[1], v[2])

    gold, pale = color("lab_gold", GOLD), seq.label_mat()
    a = P(-41.6, 173.0)
    c = P(-44.2, 170.6)
    cam = seq.Cam(scene, "cam_39", lens=40, fstop=5.6).cut(s39.a)
    cam.path([
        (s39.a, pose((a[0] - 0.055, a[1] - 0.025, 0.015), 84, 0.66, 0.66, lens=40, fstop=5.6)),
        (s39.last, pose((c[0] + 0.030, c[1] + 0.040, 0.015), 94, 0.36, 0.32)),
    ])
    lines = s39.text.split(" · ")
    assert len(lines) == 3 and lines[0] == "REAL"
    kw = dict(near=0.0, follow=True, edge=0.05, hide=s39.b, cut=True)
    ts = seq.labels(cam, s39.a, lines[:1], W("That's", s39.a) + 6, x=-0.50, y=0.385, size=0.092, mat=gold, name="nz_real", **kw)
    ts += seq.labels(cam, s39.a, lines[1:], [W("May", s39.a), W("New", s39.a)], x=-0.50, y=0.270, size=0.086, mat=pale, name="nz_when", small=1.0, **kw)
    ride_focus(cam, ts, s39.a, s39.last, s39.a)

    n = P(-43.3, 171.6)
    cam = seq.Cam(scene, "cam_40", lens=40, fstop=6.3).cut(s40.a)
    cam.path([
        (s40.a, pose((c[0] + 0.000, c[1] - 0.008, 0.015), 116, 0.33, 0.29, lens=40, fstop=6.3)),
        (off + 30, pose((n[0] - 0.025, n[1] - 0.030, 0.015), 122, 0.29, 0.26)),
        (beat.f - 14, pose((n[0] - 0.018, n[1] - 0.033, 0.015), 112, 0.31, 0.275)),
        (s40.last, pose((n[0], n[1] - 0.010, 0.015), 100, 0.52, 0.48)),
    ])
    kw = dict(near=0.0, follow=True, edge=0.05, mat=pale, small=1.0, x=-0.54, y=0.375, size=0.084)
    ts = seq.labels(cam, s40.a, words(s40.text, "LINES", "SWITCHED OUT", "ON PURPOSE"), [W("switched", s40.a), W("switched", s40.a) + 3, W("switched", s40.a) + 6], hide=beat.f, name="nz_off", **kw)
    ride_focus(cam, ts, s40.a, beat.f, s40.a)
    ts = seq.labels(cam, beat.f, words(beat.text, "NOBODY", "LOST POWER"), beat.f + 2, name="nz_power", **dict(kw, size=0.090))
    ride_focus(cam, ts, beat.f, s40.last, beat.f)


SCENES = [
    seq.Scene("tab_track", (34,), scene_tab_track, "TABLE"),
    seq.Scene("desk_binder", (35, 41, 42, 43), scene_desk_binder, "DESK"),
    seq.Scene("tab_grid", (36, 37, 38), scene_tab_grid, "TABLE"),
    seq.Scene("tab_nz", (39, 40), scene_tab_nz, "TABLE"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
