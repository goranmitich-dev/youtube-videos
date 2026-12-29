"""New Glenn (video 18), chapter 2 "Three flights, one of them clean": shots 11-25, video frames 1417-3538.

Frames here are chapter-local (0 = video frame 1417; see seq.py). Nine scenes, one .blend each:
  table_hero     TABLE, the large model on its turntable     shots 11 (hero, two plates), 12 (height gauge), 13 (stages part, the booster lands on a ship)
  desk_strip     DESK, the paper timeline strip              shot 14
  table_flights  TABLE, three numbered models and the ship   shots 15, 16, 17 (one model each, its tag arrives) and 19 (all three; flight 2 steps forward)
  desk_globe     DESK, the globe with its two rings          shot 18
  desk_slide     DESK, the printed bar-chart slide           shot 20
  table_crates   TABLE, the line of customer crates          shots 21 (the line), 22 (two crates open, the count)
  table_lander   TABLE, the Moon lander and the rocket       shot 23
  table_strings  TABLE, the coast model and the red strings  shot 24
  pad_day        PAD, the complex from the air in daylight   shot 25 (showpiece)

List the scenes and their frame ranges, build one scene, or run everything (desktop, Git Bash, repo root):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/ch02.py -- --list
  "$B" -b --factory-startup -P blender/newglenn/ch02.py -- out/newglenn/previs/ch02_blend --scene table_hero
  bash blender/newglenn/previs.sh ch02                 # build all, render all at previs quality, encode ch02.mp4
  bash blender/newglenn/previs.sh ch02 --shot 13       # rebuild that shot's scene and render the shot again
  bash blender/newglenn/previs.sh ch02 --stills        # half-size stills at every shot's key frames

On-screen words are the storyboard's `text` fields, word for word; " · " in a text starts a new line. Where the
set has a prop for the words (the plinth's brass plate, the gauge's plate, the flight tags, the crate label, the
lander's tag, the paper strip, the slide) they are on that prop; the rest are 3D letters standing in the scene
(seq.labels) on the table and the pad, and folded cards on the desk.

The TABLE set is the bright room (light walls, a window, light oak; daylight is the same in every build): no table
shot goes dark, the floating letters over the room are near-black ink (table_words), and the small accent lamps
are low so that nothing on a white model clips.
"""
import math
import os
import sys

import bpy
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(2)
S = CH.shot
W = CH.W
rad = math.radians


# ----------------------------------------------------------------------------- helpers (candidates for seq.py)


def lines_of(text):
    """The storyboard's words as a prop's lines: " · " starts a new line."""
    return text.replace(" · ", "\n")


def aimed_spot(name, loc, power, angle, col, color=(1.0, 0.80, 0.58), blend=0.6, radius=0.02):
    """A spot light that keeps pointing at an empty: key the empty's location to sweep the pool of light.
    Returns (light object, aim empty)."""
    li = bpy.data.lights.new(name, "SPOT")
    li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = power, color, rad(angle), blend, radius
    o = e2f.link(bpy.data.objects.new(name, li), col)
    o.location = loc
    aim = e2f.empty(name + "_aim", (0, 0, 0), col)
    con = o.constraints.new("TRACK_TO")
    con.target, con.track_axis, con.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    return o, aim


def fly(obj, pts, show=None, linear=False):
    """Move an object through [(frame, (x, y, z)), ...] (eased); with `show`, it is hidden before that frame."""
    if show is not None:
        e2f.visible(obj, show, None)
    seq.keys(obj, "location", pts, linear=linear)


def draw_curve(obj, a, b):
    """Draw a wire or string (a curve with a bevel) from its first point to its last, frames a..b."""
    seq.keys(obj.data, "bevel_factor_end", [(a, 0.0), (b, 1.0)])


def local_delta(obj, frame, world_delta):
    """A world-space offset in the coordinates of an object's parent space as it is at `frame` (for keying a child
    of a turned and scaled parent along a path given in the world)."""
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    m = obj.parent.matrix_world.to_3x3()
    return tuple(m.inverted() @ Vector(world_delta))


def bigger_text(name, k):
    """Enlarge a prop's lettering (a text object, by name) by the factor k; the prop stays as it is."""
    bpy.data.objects[name].data.size *= k


TABLE_INK = (0.006, 0.006, 0.008)      # the letters' color over the bright room (ch10's HALL_INK recipe)


def table_words(col):
    """Options for seq.labels on the table: near-black ink letters. The model table's room is light and bright
    (walls, shelves, sideboard), and warm-white letters do not read over it."""
    ink = bpy.data.materials.get("label_ink") or e2f.mat_plain("label_ink", TABLE_INK, rough=0.9)
    return dict(col=col, mat=ink)


# ============================================================================= table_hero: shots 11, 12, 13

BELL_W = 3.0               # shot 13: watts of the small warm lamp on the seven bells (an accent in a bright room)


def name_block(col, tm, text, loc, w=0.34, name="name_block"):
    """A wedge (the plinth's own material) with an engraved brass plate on its sloped front, the same section as the turntable's plinth,
    so it can stand flush against it. Returns the root (origin: the middle of its footprint's flat part)."""
    m = tm.mats()
    root = tm.root_at(name, loc, 0.0, col)
    D, H, slope = 0.10, 0.105, 0.050
    tm.P(e2f.prism(name + "_wood", [(-D / 2 - slope, 0.0), (D / 2, 0.0), (D / 2, H), (-D / 2, H)], -w / 2, w / 2, col, m["walnut"], bevel=0.0025), root)
    tilt = math.degrees(math.atan2(slope, H))
    face = math.hypot(slope, H)
    tm.brass_plate(col, lines_of(text), (0, -D / 2 - slope / 2 - 0.0004, H / 2), w - 0.03, face - 0.028, tilt, 0.0, root, name + "_plate")
    return root


def scene_table_hero(scene):
    import table_models as tm
    from table import MAT_T, build_table
    t = build_table(lamp_head=(-0.52, -0.14, 0.57), lamp_aim=(-0.02, -0.14, 0.04), lamp_power=42.0, key=52.0, key_from=(-1.9, -2.1, 1.9), key_aim=(0, 0.05, 0.55),
                    rim=3.2, rim_from=(1.7, 1.5, 1.6), rim_aim=(0, 0.05, 0.6), mat_at=(-0.62, -0.26))          # as table.state_hero(), the lamp's head higher
    col = t["col"]
    m = tm.mats()
    AX, AY = 0.0, 0.10                                   # the turntable's axis
    big = tm.big_rocket(col, (AX, AY, 0.0), 0.9, S(11).text)
    rk = big["rocket"]
    k = rk["scale"]                                      # meters per rocket unit
    base_z = big["top"]                                  # the rocket's base (the top of the brass ring)
    s11, s12, s13 = S(11), S(12), S(13)
    LW = table_words(col)

    # the turntable turns steadily through shots 11 and 12 and comes to rest in shot 13, before the first stage leaves it
    f_slow, f_stop = s13.a + 30, s13.a + 70
    seq.spin(big["spin"], [(0, 0.34), (f_slow, 0.34), (f_stop, 0.0), (f_stop + 4, 0.0)])

    # ---- shot 11: the whole model, turning; the camera comes in to the plinth. Beat: a second brass plate slides in.
    s = s11
    b1 = s.beats[0].f
    block = name_block(col, tm, s.beats[0].text, (AX - 0.25 - 0.17 - 0.002, AY - 0.16 + 0.10, MAT_T))
    seq.slide(block, b1 - 6, b1 + 20, (-0.95, 0.0, 0.0))
    cam = seq.Cam(scene, "cam_11", lens=50, fstop=1.4).cut(s.a)
    cam.path([
        (s.a, pose((0.0, 0.0, 0.40), 97, 3.7, 0.66, lens=50, fstop=1.4)),
        (b1 + 14, pose((-0.17, -0.06, 0.105), 101, 1.72, 0.30, lens=50, fstop=2.8)),
        (s.last, pose((-0.18, -0.06, 0.10), 103, 1.58, 0.28, lens=50, fstop=2.8)),
    ])

    # ---- shot 12: the height gauge beside the model; its slider runs up the rule, then the pointer comes over the nose
    s = s12
    GX = AX + 0.31
    g = tm.height_gauge(col, (GX, AY, 0.0), 0.9, base_z, 1.0, 0.31, text=s.text)
    bigger_text("gauge_plate_text", 1.45)
    seq.only([g["root"]], s.a, s.b)
    top = g["slider"].location.z
    seq.keys(g["slider"], "location", [(s.a + 2, (0, 0, 0.10)), (s.a + 42, (0, 0, top))])
    seq.keys(g["root"], "location", [(s.a + 38, (GX + 0.11, AY, 0.0)), (s.a + 56, (GX, AY, 0.0))])
    cam = seq.Cam(scene, "cam_12", lens=50, fstop=2.0).cut(s.a)
    cam.path([
        (s.a, pose((0.24, AY, 0.58), 89, 1.30, 0.08, lens=50, fstop=2.8)),
        (s.a + 48, pose((0.30, AY, base_z + 0.855), 88, 1.10, 0.05, lens=50, fstop=2.8)),
        (s.last, pose((0.30, AY, base_z + 0.86), 87, 1.02, 0.05, lens=50, fstop=2.8)),
    ])

    # ---- shot 13: the upper stage lifts off the first stage; down to the seven bells; a ship slides in and the
    #      first stage leaves the turntable and lands on its deck.
    s = s13
    b1 = s.beats[0].f
    zj = base_z + 57.6 * k                               # where the stages meet
    lift = 0.085
    # the upper stage rises and (out of the picture) is set down on a stand of its own at the left of the table
    stand_at = Vector((-0.95, -0.15, 0.0))
    stand_h = 0.055
    stand = tm.tube("stage2_stand", 3.25 * k, 3.95 * k, 0.0, stand_h, col, m["brass"], loc=tuple(stand_at), seg=48)
    seq.only([stand], s.a, CH.frames)
    to_stand = stand_at + Vector((0, 0, stand_h)) - Vector((AX, AY, zj))
    d_up = local_delta(rk["stage2"], f_stop + 2, (0, 0, 1.0))
    d_stand = Vector(local_delta(rk["stage2"], f_stop + 2, tuple(to_stand)))
    up = lambda h: tuple(Vector(d_up) * h)  # noqa: E731
    seq.keys(rk["stage2"], "location", [(s.a + 4, (0, 0, 0)), (s.a + 30, up(lift)), (f_stop + 1, up(lift + 0.24)),
                                        (f_stop + 12, tuple(d_stand + Vector(up(0.10)))), (f_stop + 21, tuple(d_stand))])
    # the bells catch the light: a small warm lamp low at the front comes up as the camera arrives
    glint = tm.spot("bell_glint", (AX + 0.30, AY - 0.75, 0.07), (AX, AY, base_z - 0.012), 0.0, angle=16, blend=0.6, color=(1.0, 0.86, 0.66), col=col, radius=0.02)
    seq.keys(glint.data, "energy", [(s.a + 34, 0.0), (s.a + 58, BELL_W), (b1 - 8, BELL_W), (b1 + 10, BELL_W * 0.25)])
    # the ship (a ring on its deck for the bells) slides in from the right
    ship = tm.ship_model(col, (0.66, -0.02, 0.0), 0.70, 10.0, name="hero_ship")
    bpy.context.view_layer.update()
    deck = ship["root"].matrix_world @ Vector(ship["deck"])
    ring, rh = tm.rocket_ring(col, k, ship["deck"], ship["root"], name="hero_ship_ring")
    seq.slide(ship["root"], b1 - 22, b1 + 8, (0.80, 0.0, 0.0))
    # the first stage: up off its ring, across, and down onto the ship
    hop = Vector((deck.x - AX, deck.y - AY, deck.z + rh - base_z))
    loc = lambda v: local_delta(rk["stage1"], f_stop + 2, tuple(v))  # noqa: E731
    f0 = b1 + 5
    seq.keys(rk["stage1"], "location", [
        (f0, (0, 0, 0)), (f0 + 11, loc((0, 0, 0.055))), (f0 + 24, loc((hop.x * 0.5, hop.y * 0.5, 0.075))),
        (f0 + 37, loc((hop.x, hop.y, hop.z + 0.05))), (f0 + 47, loc(hop))])
    cam = seq.Cam(scene, "cam_13", lens=50, fstop=2.8).cut(s.a)
    J = (AX + 0.10, AY, zj + 0.015)
    B = (AX + 0.07, AY, base_z + 0.035)
    WIDE = pose((0.36, 0.0, 0.19), 91, 2.60, 0.07, lens=50, fstop=4.0)
    cam.path([
        (s.a, pose(J, 100, 1.22, 0.05, lens=50, fstop=2.8)),
        (s.a + 24, pose(J, 99, 1.15, 0.05, lens=50, fstop=2.8)),
        (s.a + 54, pose(B, 97, 0.60, 0.03, lens=50, fstop=2.8)),
        (b1 - 16, pose(B, 95, 0.55, 0.025, lens=50, fstop=2.8)),
        (b1 + 10, WIDE),
        (s.last, seq.nudge(WIDE, push=0.04, orbit=-2)),
    ])
    a, b = s.text.split(" · ")
    seq.labels(cam, s.a + 20, a, s.a + 6, hide=b1 - 14, x=0.46, y=-0.03, size=0.062, near=0.0, name="first_stage", **LW)
    seq.labels(cam, s.a + 62, b, W("seven", s.a) - 2, hide=b1 - 10, x=0.42, y=0.27, size=0.062, near=0.0, name="seven_engines", **LW)
    a, b = s.beats[0].text.split(" · ")
    seq.labels(cam, b1 + 30, [a, b], [W("ship", b1) - 6, W("fly", b1) - 2], hide=s.b, cut=True, x=0.34, y=0.37, size=0.064, small=1.0, near=0.0, align="LEFT", name="lands", **LW)


# ============================================================================= desk_strip: shot 14


def scene_desk_strip(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back")
    z = D["top"]
    s = S(14)
    b1 = s.beats[0].f
    first = lines_of(s.text)                              # FIRST FLIGHT / JANUARY 2025
    spring, three = s.beats[0].text.split(" · ")          # SPRING 2026 at the third mark; THREE FLIGHTS under the bracket
    T1, T3 = 0.14, 0.80
    T2 = T1 + (T3 - T1) * 10.0 / 15.0                     # January 2025, November 2025, April 2026 on a true scale
    strip = dp.timeline_strip([(T1, first), (T2, " "), (T3, spring)], length=0.8, width=0.13, size=0.021, bracket=(T1, T3, three)).at(0.0, -0.12, z + 0.0004, turn=1.5)
    # the strip unrolls from the left: paper and its inked scale are wiped on, and the roll rides the edge
    x0, x1 = -0.33, strip["roll"].location.x
    u0, u1 = s.a + 4, s.a + 84
    rz = strip["roll"].location.z
    for o in (strip["strip"], strip["line"]):
        mt = seq.add_reveal(seq.own_material(o, "unroll"), "OBJECT", soft=0.004)
        seq.val_keys(mt, "reveal", [(s.a, x0), (u0, x0), (u1, x1)])
    seq.keys(strip["roll"], "location", [(s.a, (x0, 0, rz)), (u0, (x0, 0, rz)), (u1, (x1, 0, rz))])

    def ink(obj, xa, xb, f0, f1, tag, soft=0.003, linear=True):
        mt = seq.add_reveal(seq.own_material(obj, tag), "OBJECT", soft=soft)
        seq.val_keys(mt, "reveal", [(s.a, xa), (f0, xa), (f1, xb)], linear=linear)

    f_jan = W("January", s.a)
    f_three = W("three", b1)
    marks = strip["marks"]
    for i, (f_dot, f_lab) in enumerate(((f_jan - 6, f_jan), (b1 - 2, None), (b1 + 8, b1 + 12))):
        dot, lab = marks[i]
        cx = strip["x_of"]((T1, T2, T3)[i])
        ink(dot, cx - 0.02, cx + 0.02, f_dot, f_dot + 6, f"dot{i}", soft=0.002, linear=False)
        if f_lab is not None:
            xa, xb, _, _ = dp.text_box(lab)
            ink(lab, xa - 0.01, xb + 0.01, f_lab, f_lab + 20, f"label{i}", soft=0.004)
    br, bl = strip["bracket"], strip["bracket_label"]
    ink(br, strip["x_of"](T1) - 0.01, strip["x_of"](T3) + 0.01, f_three - 20, f_three + 4, "bracket", soft=0.004)
    xa, xb, _, _ = dp.text_box(bl)
    ink(bl, xa - 0.01, xb + 0.01, f_three - 6, f_three + 14, "bracket_label", soft=0.004)
    cam = seq.Cam(scene, "cam_14", lens=40, fstop=5.6, clip=(0.03, 60.0), shift=-0.04).cut(s.a)
    cam.path([
        (s.a, pose((-0.29, -0.10, z), 104, 0.42, 0.33, lens=40, fstop=5.6)),
        (f_jan - 8, pose((-0.21, -0.10, z), 100, 0.38, 0.31, lens=40, fstop=5.6)),
        (b1 - 12, pose((-0.19, -0.10, z), 98, 0.36, 0.30, lens=40, fstop=5.6)),
        (b1 + 30, pose((-0.02, -0.10, z), 93, 0.58, 0.46, lens=40, fstop=5.6)),
        (s.last, pose((-0.02, -0.10, z), 91, 0.53, 0.43, lens=40, fstop=5.6)),
    ])


# ============================================================================= table_flights: shots 15, 16, 17, 19


STEP_Y = 0.085             # shot 19: how far flight 2 comes forward out of the row (m)
PICK_W = 20.0              # shots 15-17 and 19: watts of the soft warm accent that goes from model to model
DECK_W = 2.5               # shots 16-17: watts of the small lamp on the ship's deck


def scene_table_flights(scene):
    import table_models as tm
    from table import MAT_T, build_table
    t = build_table(lamp_head=(-0.78, -0.06, 0.66), lamp_aim=(-0.25, -0.02, 0.10), lamp_power=34.0, key=24.0, key_from=(-1.1, -1.9, 1.3), key_aim=(0, 0, 0.2),
                    rim=1.6, rim_aim=(0, 0, 0.2), mat_at=(0.05, -0.12), back=("jars", "cup", "rolls", "offcuts"))            # as table.state_flights()
    col = t["col"]
    s15, s16, s17, s19 = S(15), S(16), S(17), S(19)
    LW = table_words(col)
    X = {1: -0.36, 2: -0.02, 3: 0.32}
    models = {}
    for n, sh in ((1, s15), (2, s16), (3, s17)):
        models[n] = tm.numbered_model(col, n, (X[n], -0.04, MAT_T), 0.3, lines_of(sh.text), "green" if n == 2 else "amber", 0.0)
    # each tag slides in on its own shot: 1 and 2 from the front left (starting beside the camera, outside its view,
    # on a line that clears the stands), 3 from the right
    seq.slide(models[1]["tag"]["root"], s15.a + 2, s15.a + 22, (-0.50, -0.90, 0.0))
    seq.slide(models[2]["tag"]["root"], s16.a + 3, s16.a + 24, (-0.45, -0.90, 0.0))
    seq.slide(models[3]["tag"]["root"], s17.a + 3, s17.a + 24, (0.85, 0.0, 0.0))

    # The room stays bright in every shot. Shots 15-17 are each on one model as its tag arrives (the camera goes from
    # model to model, and a soft warm accent with it: on 1, over to 2 as shot 16 starts, over to 3 as shot 17 starts);
    # in shot 19, on "one", flight 2 (the clean one) comes forward out of the row with its tag, and the accent comes
    # up on it.
    f_one = W("one", s19.a)
    r2 = models[2]["root"]
    x2, y2, z2 = r2.location
    seq.keys(r2, "location", [(f_one - 10, (x2, y2, z2)), (f_one + 14, (x2, y2 - STEP_Y, z2))])
    pick, aim = aimed_spot("pick", (-0.45, -0.80, 0.72), PICK_W, 20, col)
    at = lambda n, dy=0.0: (X[n] + 0.04, -0.04 - dy, 0.20)  # noqa: E731
    seq.keys(aim, "location", [(s15.a, at(1)), (s16.a + 2, at(1)), (s16.a + 22, at(2)), (s17.a + 2, at(2)), (s17.a + 24, at(3)), (s17.last, at(3)), (s19.a, at(2, STEP_Y))])
    seq.set_linear(aim, {s17.last}, "location")
    seq.keys(pick.data, "energy", [(s17.last, PICK_W), (s19.a, 0.0), (f_one - 10, 0.0), (f_one + 14, PICK_W)])
    seq.set_linear(pick.data, {s17.last}, "energy")

    # the ship behind them, and the booster: it lands in shot 16, leaves and lands again (sootier) in shot 17
    ship = tm.ship_model(col, (0.20, 0.36, 0.0), 0.42, 8.0)
    bpy.context.view_layer.update()
    deck = ship["root"].matrix_world @ Vector(ship["deck"])
    ring, rh = tm.rocket_ring(col, 0.3 / tm.ROCKET_H, tuple(deck), name="ship_ring")
    home = Vector((deck.x, deck.y, deck.z + rh))
    high = home + Vector((0, 0, 1.0))
    clean = tm.rocket_model(col, tuple(home), 0.3, "booster", soot=0.30, upper=False)
    sooty = tm.rocket_model(col, tuple(home), 0.3, "booster_again", soot=0.70, upper=False)
    deck_lamp = tm.spot("deck_lamp", (home.x - 0.25, home.y - 0.70, 0.62), (home.x, home.y, home.z + 0.09), DECK_W, angle=13, blend=0.7, color=(1.0, 0.82, 0.60), col=col, radius=0.02)
    seq.step(deck_lamp.data, "energy", s19.a, DECK_W, DECK_W * 0.4)
    f_land = W("landing", s16.a)
    f_reuse, f_again = W("reused", s17.a), W("landed", s17.a)
    e2f.visible(clean["root"], s16.a, f_reuse + 34)
    seq.keys(clean["root"], "location", [(f_land - 26, tuple(high)), (f_land + 4, tuple(home)), (f_reuse - 4, tuple(home)), (f_reuse + 30, tuple(high))])
    e2f.visible(sooty["root"], f_again - 26, None)
    seq.keys(sooty["root"], "location", [(f_again - 24, tuple(high)), (f_again + 10, tuple(home))])

    seq.shot_cam(scene, s15, pose((-0.10, -0.04, 0.10), 94, 1.50, 0.14, lens=50, fstop=2.8), pose((-0.26, -0.04, 0.14), 97, 1.22, 0.08))
    seq.shot_cam(scene, s16, pose((0.08, 0.05, 0.13), 81, 1.42, 0.08, lens=50, fstop=4.0), pose((0.09, 0.05, 0.13), 78, 1.30, 0.07))
    seq.shot_cam(scene, s17, pose((0.25, 0.05, 0.13), 82, 1.42, 0.08, lens=50, fstop=4.0), pose((0.27, 0.05, 0.13), 77, 1.29, 0.07))
    cam = seq.shot_cam(scene, s19, pose((0.07, -0.04, 0.115), 92, 1.56, 0.27, lens=50, fstop=2.8), pose((0.07, -0.04, 0.115), 90, 1.42, 0.25))
    a, b = s19.text.split(" · ")
    seq.labels(cam, s19.a + 60, a, s19.a + 4, hide=s19.b, cut=True, x=-0.45, y=0.37, size=0.062, near=0.0, name="three_flights", **LW)
    seq.labels(cam, s19.a + 60, b, f_one - 2, hide=s19.b, cut=True, x=0.14, y=0.37, size=0.062, near=0.0, name="one_clean", **LW)


# ============================================================================= desk_globe: shot 18


def tent_card(dp, lines, w, h, size, name="card", lean=24.0, pitch=1.5):
    """A folded card that stands on the desk like a tent, printed on the side that faces -Y (the camera side).
    lines: the words, one string per line. Returns a P: root is the middle of the front's bottom edge."""
    p = dp.P(root=dp.emp(name))
    th = rad(90.0 - lean)
    c, sn = math.cos(th), math.sin(th)
    front = dp.emp(name + "_front", p.root, (0, h / 2 * c, h / 2 * sn), (th, 0, 0))
    dp.slab(name + "_card", w, h, dp.T_CARD, dp.mat("card"), front)
    n = len(lines)
    for i, body in enumerate(lines):
        y = ((n - 1) / 2 - i) * size * pitch - 0.36 * size
        o = dp.ink_text(f"{name}_text_{i}", body, size, front, 0, y, dp.T_CARD + dp.Z_INK)
        dp.fit_width(o, w - 0.02)
    back = dp.emp(name + "_back", p.root, (0, 1.5 * h * c, h / 2 * sn), (rad(90.0 + lean), 0, 0))
    dp.slab(name + "_back_card", w, h, dp.T_CARD, dp.mat("card"), back)
    p["front"] = front
    return p


def scene_desk_globe(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.50, 0.14))
    z = D["top"]
    s = S(18)
    b1 = s.beats[0].f
    G = dp.desk_globe().at(0.10, 0.03, z, turn=25)
    root, sat = G.root, G["satellite"]
    bpy.context.view_layer.update()
    C = G["center"]
    r_low = G["radii"][1] + 0.004
    mw = root.matrix_world.copy()
    # where on the low ring the satellite rides: the stretch that faces the camera, above the globe's middle
    best = min(range(0, 360, 5), key=lambda g: (mw @ G["ring_pt"](r_low, g)).y - 0.6 * (mw @ G["ring_pt"](r_low, g)).z)
    sat.rotation_mode = "QUATERNION"

    def on_ring(deg):
        q = (G["ring_pt"](1.0, deg) - C).to_track_quat("Z", "Y")
        return tuple(G["ring_pt"](r_low, deg)), q

    a0, a1 = best - 22.0, best + 6.0                      # it creeps along the ring until the beat
    last_q = None
    steps = 8
    for i in range(steps + 1):
        f = s.a + (b1 - 2 - s.a) * i / steps
        p, q = on_ring(a0 + (a1 - a0) * i / steps)
        if last_q is not None:
            q.make_compatible(last_q)
        last_q = q.copy()
        e2f.key(sat, "location", round(f), p)
        e2f.key(sat, "rotation_quaternion", round(f), q)
    seq.set_linear(sat, None, "location")
    seq.set_linear(sat, None, "rotation_quaternion")
    # the beat: it is lifted off the ring and set down on the desk, in front of a card that says LOST
    land_w = Vector((0.255, -0.115, z + 0.0006))
    inv = mw.inverted()
    p1, q1 = on_ring(a1)
    out = (Vector(p1) - C).normalized()
    down = inv @ land_w
    qd = Quaternion((0, 0, 1), rad(-25.0 + 14.0))        # lying square to the desk edge, turned a little
    qd.make_compatible(last_q)
    f0 = b1 + 2
    for f, p, q in ((f0, Vector(p1), last_q), (f0 + 10, Vector(p1) + out * 0.045 + Vector((0, 0, 0.012)), last_q),
                    (f0 + 26, down + Vector((0, 0, 0.060)), qd), (f0 + 36, down, qd)):
        e2f.key(sat, "location", f, tuple(p))
        e2f.key(sat, "rotation_quaternion", f, q)
    # the words: two folded cards on the desk
    who, what = s.text.split(": ")
    card = tent_card(dp, [who + ":", what], 0.34, 0.10, 0.022, name="orbit_card").at(-0.17, -0.09, z, turn=-7)
    seq.slide(card.root, W("satellite", s.a) - 10, W("satellite", s.a) + 10, (-0.75, 0.0, 0.0))
    lost = tent_card(dp, [s.beats[0].text], 0.105, 0.062, 0.027, name="lost_card").at(0.305, -0.045, z, turn=5)
    seq.slide(lost.root, b1 - 4, b1 + 16, (0.70, 0.0, 0.0))
    cam = seq.Cam(scene, "cam_18", lens=45, fstop=5.6, clip=(0.03, 60.0)).cut(s.a)
    cam.path([
        (s.a, pose((-0.03, 0.0, z + 0.08), 93, 0.98, 0.08, lens=45, fstop=5.6)),
        (b1 - 6, pose((-0.02, 0.0, z + 0.075), 90, 0.89, 0.07, lens=45, fstop=5.6)),
        (b1 + 42, pose((0.26, -0.09, z + 0.022), 88, 0.52, 0.13, lens=45, fstop=5.6)),
        (s.last, pose((0.265, -0.09, z + 0.022), 87, 0.49, 0.125, lens=45, fstop=5.6)),
    ])


# ============================================================================= desk_slide: shot 20


def scene_desk_slide(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(0.19, 0.11))
    z = D["top"]
    s = S(20)
    sl = dp.bar_chart_sheet(heading=s.text, bars=((0.55, "ink_red"), (0.90, "ink_green"), (0.35, "ink_red"))).at(-0.02, -0.12, z + 0.0004, turn=3)
    sl["heading"].data.size *= 1.45                       # the words are the picture here: as large as the sheet takes
    dp.fit_width(sl["heading"], sl["size"][0] - 0.06)
    seq.slide(sl.root, s.a - 6, s.a + 16, (0.34, 0.03, 0.0))
    seq.shot_cam(scene, s, pose((-0.02, -0.15, z), 87, 0.46, 0.50, lens=55, fstop=5.6), pose((-0.025, -0.145, z), 91, 0.40, 0.45), clip=(0.03, 60.0))


# ============================================================================= table_crates: shots 21, 22


def scene_table_crates(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp_head=(-0.95, -0.25, 0.50), lamp_aim=(-0.52, -0.08, 0.05), lamp_power=18.0, key=9.0, key_from=(-1.4, -1.6, 1.3), key_aim=(-0.3, 0, 0.1),
                    lamp_base=(-1.08, 0.30), rim_aim=(-0.3, 0, 0.1), back=("jars", "cup", "books", "rolls"))                  # as table.state_crates()
    col = t["col"]
    s21, s22 = S(21), S(22)
    LW = table_words(col)
    line = tm.crate_line(col, (0.10, -0.02, 0.0), 6, (0, 1), 0.245, tag_text=lines_of(s22.text))
    tm.big_rocket(col, (0.55, 0.34, 0.0), 0.9, None, plinth=False)
    # the label on the first crate belongs to shot 22
    seq.only([bpy.data.objects["crates_0_tag"]], s22.a, CH.frames)

    # ---- shot 21: the line of crates, all closed, the rocket behind them
    bigger_text("crates_0_tag_text", 1.35)
    cam = seq.shot_cam(scene, s21, pose((0.02, 0.0, 0.03), 117, 1.98, 0.43, lens=50, fstop=2.8), pose((0.0, 0.0, 0.03), 114, 1.80, 0.40))
    seq.labels(cam, s21.a + 34, s21.text, W("next", s21.a) - 3, hide=s21.b, cut=True, x=-0.36, y=0.36, size=0.066, near=0.0, name="next_customers", **LW)

    # ---- shot 22: the lids of the first two crates lift off and are laid behind them; then the count
    s = s22
    b1 = s.beats[0].f
    Lc, Dc, Hc = line["crates"][0]["size"]
    for i, f0 in ((0, s.a + 5), (1, W("two", s.a) - 2)):
        lid = line["crates"][i]["lid"]
        flat, turn = tuple(lid.location), lid.rotation_euler.z
        seq.keys(lid, "location", [(f0, (0, 0, Hc + 0.0002)), (f0 + 11, (0, 0, Hc + 0.065)), (f0 + 25, (flat[0], flat[1], 0.065)), (f0 + 36, flat)])
        seq.keys(lid, "rotation_euler", [(f0 + 8, 0.0), (f0 + 27, turn)], index=2)
    # the count: the plates stand up a little, one after another, along the rows: 48 of them, and they stay up
    order = [(0, 0, i) for i in range(20)] + [(0, 1, i) for i in range(20)] + [(1, 0, i) for i in range(8)]
    f_first = W("first", b1 - 10) + 2
    for n, (c, row, i) in enumerate(order):
        o = bpy.data.objects[f"crates_{c}_sat{row}_{i}"]
        f = f_first + round(n * 50 / 48)
        x, y, zz = o.location
        seq.keys(o, "location", [(f, (x, y, zz)), (f + 3, (x, y, zz + 0.024)), (f + 9, (x, y, zz + 0.007))])
    cam = seq.Cam(scene, "cam_22", lens=50, fstop=4.0).cut(s.a)
    cam.path([
        (s.a, pose((-0.50, -0.08, 0.065), 99, 0.64, 0.19, lens=50, fstop=4.0)),
        (s.a + 22, pose((-0.49, -0.08, 0.065), 100, 0.61, 0.19, lens=50, fstop=4.0)),
        (b1 - 12, pose((-0.39, -0.06, 0.045), 104, 1.00, 0.34, lens=50, fstop=4.0)),
        (s.last, pose((-0.37, -0.06, 0.045), 101, 0.93, 0.33, lens=50, fstop=4.0)),
    ])
    a, b = s.beats[0].text.split(" · ")
    seq.labels(cam, b1 + 40, [a, b], [f_first - 6, W("Florida", b1) - 6], hide=s.b, cut=True, x=0.47, y=0.40, size=0.060, small=1.0, near=0.0, name="first_48", follow=True, **LW)


# ============================================================================= table_lander: shot 23


NOSE_W = 4.0               # shot 23: watts of the warm accent on the clear nose cone


def scene_table_lander(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp_base=(-0.95, 0.10), lamp_head=(-0.50, -0.10, 0.26), lamp_aim=(0.0, 0.0, 0.11), lamp_power=9.0, lamp_angle=80.0, fill=0.6, rim=1.3, rim_aim=(0, 0, 0.12),
                    soft=0.7, back=("jars", "cup", "rolls"))                                                                 # as table.state_lander()
    col = t["col"]
    s = S(23)
    b1 = s.beats[0].f
    LW = table_words(col)
    L = tm.moon_lander(col, (0.0, 0.0, 0.0), plate_text=lines_of(s.text))
    seq.slide(L["tag"]["root"], s.a + 3, s.a + 24, (0.75, 0.0, 0.0))
    for o in bpy.data.objects:                           # the tag's lettering, larger (it has to read at 480 x 270)
        if o.type == "FONT" and o.name.startswith(L["tag"]["root"].name):
            o.data.size *= 1.22
    # the rocket stands behind the lander, its nose cone clear and empty
    RX, RY = -0.34, 0.24
    big = tm.big_rocket(col, (RX, RY, 0.0), 0.9, None, plinth=False, clear_nose=True, name="carrier")
    for suffix in ("_payload", "_panel-1", "_panel1", "_dish", "_adapter"):
        bpy.data.objects.remove(bpy.data.objects["carrier_rocket" + suffix], do_unlink=True)
    k = big["rocket"]["scale"]
    nose = bpy.data.objects["carrier_rocket_clear_nose"]
    seat = Vector((RX, RY, big["top"] + 74.0 * k))        # the top of the upper stage, where the payload stands
    # the nose cone lifts, a small lander model comes in under it and is set on the stage, and the cone comes down over it
    f_up = W("those", s.a) + 11
    f_in, f_down = f_up + 12, f_up + 32
    gap = 0.075
    seq.keys(nose, "location", [(f_up, (0, 0, 0)), (f_up + 16, (0, 0, gap / k)), (f_down, (0, 0, gap / k)), (f_down + 18, (0, 0, 0))])
    small = tm.moon_lander(col, tuple(seat), 0.16, base=False, name="lander_small")
    fly(small["root"], [(f_in, tuple(seat + Vector((0.36, -0.02, 0.030)))), (f_in + 16, tuple(seat + Vector((0.0, 0.0, 0.012)))), (f_in + 22, tuple(seat))], show=f_in)
    nose_key = tm.spot("nose_key", (RX - 0.55, RY - 1.1, 1.25), (RX, RY, seat.z + 0.05), 0.0, angle=14, blend=0.7, color=(1.0, 0.86, 0.66), col=col, radius=0.03)
    seq.keys(nose_key.data, "energy", [(f_up - 34, 0.0), (f_up - 6, NOSE_W)])
    cam = seq.Cam(scene, "cam_23", lens=60, fstop=2.8).cut(s.a)
    TOP = (RX - 0.035, RY, seat.z + 0.012)
    cam.path([
        (s.a, pose((0.03, 0.0, 0.085), 101, 1.24, 0.08, lens=60, fstop=2.8)),
        (f_up - 42, pose((0.03, 0.0, 0.085), 98, 1.12, 0.075, lens=60, fstop=2.8)),
        (f_up + 2, pose(TOP, 96, 0.46, 0.015, lens=60, fstop=4.0)),
        (s.last, pose(TOP, 93, 0.42, 0.015, lens=60, fstop=4.0)),
    ])
    seq.labels(cam, s.last - 6, ["IT RIDES ON", "NEW GLENN"], [b1 - 2, W("New", b1) - 2], hide=s.b, cut=True, x=-0.74, y=0.20, size=0.074, small=1.0, near=0.0,
               align="LEFT", name="rides", **LW)
    assert s.beats[0].text == "IT RIDES ON NEW GLENN"


# ============================================================================= table_strings: shot 24


def scene_table_strings(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp_head=(-0.55, 0.25, 0.75), lamp_aim=(0.0, 0.0, 0.0), lamp_power=34.0, key=30.0, key_from=(-0.6, -1.2, 2.2), key_aim=(0, -0.1, 0), back=(), front=False)
    col = t["col"]                                                                                                            # as table.state_crates(True)
    s = S(24)
    LW = table_words(col)
    coast = tm.coast_model(col, (0.0, 0.18, 0.0), lamp=False)
    line = tm.crate_line(col, (0.0, -0.38, 0.0), 6, (0, 1), 0.33, tag_text=None)
    strs = tm.strings(col, line["tops"], coast["pin_head"], sag=0.004, r=0.0016)
    # the strings are drawn one after another, from the outer crates inward, each from its crate to the pin
    f_end = W("same", s.a) - 4
    for n, i in enumerate((0, 5, 1, 4, 2, 3)):
        f0 = s.a + 5 + n * 9
        e2f.visible(strs[i], f0, None)
        draw_curve(strs[i], f0, f0 + 22 if n < 5 else f_end)
    px, py, pz = coast["pin_head"]
    cam = seq.shot_cam(scene, s, pose((0.0, -0.09, 0.0), 90, 1.78, 1.74, lens=35, fstop=5.6), pose((0.03, -0.06, 0.0), 88, 1.60, 1.60))
    assert s.text == "ALL FROM THE SAME PLACE"
    seq.labels(cam, s.a + 70, ["ALL FROM", "THE SAME PLACE"], [W("leave", s.a) - 4, W("same", s.a) - 4], hide=s.b, cut=True, x=0.58, y=0.40, size=0.058, small=1.0, near=0.0,
               name="same_place", follow=True, **LW)


# ============================================================================= pad_day: shot 25 (showpiece)


def big_pin(col, at, length=112.0, head=13.0, lean=(-8.0, 20.0), name="map_pin"):
    """The coast model's red map pin at the size of the real complex. Returns the root (its tip is the origin)."""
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
    scene.cycles.volume_bounces = 0                      # as pad_states.build()
    scene.cycles.transparent_max_bounces = 24
    pad = P.build_pad("DAY", te="back")
    col = pad["col"]
    FX.dressing(pad, night=False)
    P.light_state(scene, "DAY", pad)
    FX.haze(col, 0.00007, (0.75, 0.84, 1.0))
    FX.bloom(scene)
    s = S(25)
    b1 = s.beats[0].f
    # one slow circle through the air: from over the land, round toward the hangar side, the sea behind the pad
    cam = seq.Cam(scene, "cam_25", lens=30, fstop=None, clip=(0.5, 40000.0)).cut(s.a)
    p0 = pose((60, 0, 30), -141, 640, 250, lens=30)
    p1 = pose((60, 0, 30), -108, 600, 225, lens=30)
    cam.drift(s.a, s.last, p0, p1)
    # the pin drops onto the pad, beside the launch table, and quivers once
    pin_at = Vector((20.0, 42.0, 0.0))
    pin = big_pin(col, pin_at)
    f_hit = b1 + 10
    fly(pin, [(b1 - 6, tuple(pin_at + Vector((0, 0, 480.0)))), (f_hit, tuple(pin_at))], show=b1 - 6, linear=True)
    rx, ry = pin.rotation_euler.x, pin.rotation_euler.y
    seq.keys(pin, "rotation_euler", [(f_hit, (rx, ry, 0)), (f_hit + 3, (rx + rad(2.5), ry - rad(1.5), 0)), (f_hit + 7, (rx - rad(1.2), ry + rad(0.8), 0)),
                                     (f_hit + 11, (rx + rad(0.5), ry - rad(0.3), 0)), (f_hit + 15, (rx, ry, 0))])
    LW = dict(col=col, edge=0.06, mat=seq.label_mat(1.0), follow=True, near=0.5)
    seq.labels(cam, s.a + 30, s.text, s.a + 4, hide=b1 - 4, x=0.0, y=0.36, size=0.075, name="lc36", **LW)
    assert s.beats[0].text == "BLUE ORIGIN'S ONLY ORBITAL LAUNCH PAD"
    seq.labels(cam, b1 + 40, ["BLUE ORIGIN'S ONLY", "ORBITAL LAUNCH PAD"], [b1 + 2, W("only", b1) - 2], hide=s.b, cut=True, x=0.0, y=0.37, size=0.064, small=1.0, name="only_pad", **LW)


# ============================================================================= the scenes

SCENES = [
    seq.Scene("table_hero", (11, 12, 13), scene_table_hero, "TABLE"),
    seq.Scene("desk_strip", (14,), scene_desk_strip, "DESK"),
    seq.Scene("table_flights", (15, 16, 17, 19), scene_table_flights, "TABLE"),
    seq.Scene("desk_globe", (18,), scene_desk_globe, "DESK"),
    seq.Scene("desk_slide", (20,), scene_desk_slide, "DESK"),
    seq.Scene("table_crates", (21, 22), scene_table_crates, "TABLE"),
    seq.Scene("table_lander", (23,), scene_table_lander, "TABLE"),
    seq.Scene("table_strings", (24,), scene_table_strings, "TABLE"),
    seq.Scene("pad_day", (25,), scene_pad_day, "PAD"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
