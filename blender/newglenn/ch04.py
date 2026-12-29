"""New Glenn (video 18), chapter 4 "The engine: elegant and slightly terrifying": shots 31-49, video frames 4259-7302.

Frames here are chapter-local (0 = video frame 4259; see seq.py). Seven scenes, one .blend each:
  eng_solid     ENGINE, the engine whole on its stand     shots 31 (hero), 32 (firing), 43 (the quote card)
  eng_cluster   ENGINE, seven bells from below            shot 33
  eng_glass     ENGINE, the glass engine                  shots 34-39 (ONE camera move, no cuts) and 40 (the duct, macro)
  eng_props     ENGINE, the bench and the old engines     shots 41 (bolt in the hot jet), 42 (row of old engines)
  desk_strip    DESK, the paper timeline strip            shot 44
  table_desert  TABLE, the desert diorama                 shots 45, 46 (flash, then scorched), 48-49 (one pull-back)
  desk_card     DESK, the statement card and the tray     shot 47

List the scenes and their frame ranges, build one scene, or run everything (desktop, Git Bash, repo root):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/ch04.py -- --list
  "$B" -b --factory-startup -P blender/newglenn/ch04.py -- out/newglenn/previs/ch04_blend --scene eng_glass
  bash blender/newglenn/previs.sh ch04                 # build all, render all at previs quality, encode ch04.mp4
  bash blender/newglenn/previs.sh ch04 --shot 36       # rebuild that shot's scene and render the shot again
  bash blender/newglenn/previs.sh ch04 --stills        # half-size stills at every shot's key frames

On-screen words are the storyboard's `text` fields, word for word; " · " in a text starts a new line.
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
Z = (0, 0, 1)


def room_lights(names=("key", "rim", "front_fill", "wall_wash", "wall_wash_left")):
    """The engine room's lamps that the FIRING and CUTAWAY states turn down: {name: (light, watts)}."""
    return {n: (bpy.data.objects[n].data, bpy.data.objects[n].data.energy) for n in names}


def dim_lights(lights, pts):
    """Key the room lamps to a fraction of their power: pts = [(frame, fraction), ...]."""
    for li, base in lights.values():
        seq.keys(li, "energy", [(f, base * k) for f, k in pts])


# ============================================================================= eng_solid: shots 31, 32, 43


def scene_eng_solid(scene):
    import engine as eng
    made = eng.build_set("HERO")
    col, M = made["col"], made["M"]
    lights = room_lights()

    # ---- shot 31: the engine on its stand; the camera glides in and around it. Beat: BE-4 beside the nozzle.
    s = S(31)
    cam = seq.shot_cam(scene, s, pose((0.15, 0.0, 3.45), 76, 12.8, -1.5, lens=35, fstop=5.6), pose((0.15, 0.0, 3.45), 54, 9.8, -1.2))
    seq.labels(cam, s.last - 8, s.beats[0].text, s.beats[0].f, hide=s.b, cut=True, x=-0.705, y=-0.06, size=0.115, near=0.12, col=col, name="be4", follow=True)

    # ---- shot 32: it fires; the plume lights the room and the thrust bar on the stand climbs.
    s = S(32)
    plume = eng.build_plume(col, M)
    seq.only([plume["root"]], s.a, s.b)
    cam = seq.shot_cam(scene, s, pose((0.3, 0.0, 3.7), 67, 14.4, -1.9, lens=32, fstop=5.6), pose((0.3, 0.0, 3.7), 60, 12.6, -1.8))
    ig0, ig1 = s.a + 4, s.a + 20
    for k in ("plume_sheath", "plume_mid", "plume_core", "nozzle_glow"):
        seq.val_keys(M[k], "power", [(ig0, 0.0), (ig1, 1.0)])
    for li in plume["lights"]:
        seq.keys(li.data, "energy", [(ig0, 0.0), (ig1, li.data.energy)])
    dim_lights(lights, [(ig0, 1.0), (ig1, 0.2), (s.last, 0.2), (s.b, 1.0)])
    needle = made["stand"]["needle"]
    seq.keys(needle, "scale", [(ig0 + 2, (1, 1, 0.06)), (ig0 + 46, (1, 1, 0.94)), (s.last, (1, 1, 0.94)), (s.b, (1, 1, 0.06))])
    assert s.text == "640,000 POUNDS OF THRUST"
    seq.labels(cam, s.a + 62, ["640,000 POUNDS", "OF THRUST"], CH.W("six", s.a), hide=s.b, cut=True, x=-0.60, y=0.25, size=0.062, small=1.0, near=0.04,
               col=col, name="thrust", edge=0.05, follow=True, thick=0.03)

    # ---- shot 43: the engine whole again; the camera comes down to a card that leans against the stand's leg.
    s = S(43)
    az = 62.0
    foot = Vector((3.2, -1.7, 0.0))                      # the front right leg of the stand
    out = Vector((math.cos(math.radians(az)), -math.sin(math.radians(az)), 0.0))
    card = quote_card_3d(col, s.text, tuple(foot + out * 0.62), yaw=90.0 - az, tilt=13.0)
    seq.only([card], s.a, s.b)
    mid = tuple(foot + out * 0.62 + Vector((0, 0, 0.20)))
    lamp = e2f.area_light("card_light", tuple(foot + out * 3.2 + Vector((0.4, 0.0, 2.4))), mid, (1.2, 1.2), 0.0, (1.0, 0.96, 0.90), col)
    seq.keys(lamp.data, "energy", [(s.a - 1, 0.0), (s.a, 70.0)])
    cam = seq.Cam(scene, "cam_43", lens=35, fstop=4.0).cut(s.a)
    cam.path([
        (s.a, pose((0.25, 0.0, 3.6), 60, 11.0, -1.6, lens=35, fstop=5.6)),
        (s.a + 62, pose(mid, az, 1.85, 0.20, lens=35, fstop=4.0)),
        (s.last, pose(mid, az - 4, 1.58, 0.19, lens=35, fstop=4.0)),
    ])


def quote_card_3d(col, text, at, yaw=0.0, tilt=12.0, w=0.92, h=0.56):
    """A printed card standing on its bottom edge at `at`, leaning back: 'WHO: "quote"' set as a small first line
    and the quote in three lines under it. Its printed side faces -Y at yaw 0."""
    who, quote = text.split(": ", 1)
    words = quote.split(" ")
    lines, per = [], math.ceil(len(quote) / 3)
    for wd in words:                                    # break the quote into three lines of about the same length
        if lines and len(lines[-1]) + 1 + len(wd) <= per + 2:
            lines[-1] += " " + wd
        else:
            lines.append(wd)
    root = e2f.empty("quote_card", at, col)
    root.rotation_euler = (-math.radians(tilt), 0.0, math.radians(yaw))
    paper = e2f.mat_plain("card_paper", (0.60, 0.59, 0.55), rough=0.8)
    ink = e2f.mat_plain("card_ink", (0.012, 0.010, 0.010), rough=0.6)
    e2f.box("quote_card_board", (w, 0.006, h), (0, 0.003, h / 2), col, paper, bevel=0.001).parent = root
    t = e2f.text("quote_card_who", who + ":", 0.044, (0, -0.0008, h - 0.115), 0.0, col, ink, extrude=0.0006)
    t.parent = root
    size = min(0.066, (w - 0.08) / (0.56 * max(len(ln) for ln in lines)))
    q = e2f.text("quote_card_quote", "\n".join(lines), size, (0, -0.0008, h - 0.245), 0.0, col, ink, extrude=0.0006, line=1.30)
    q.parent = root
    return root


# ============================================================================= eng_cluster: shot 33


def scene_eng_cluster(scene):
    import engine as eng
    made = eng.build_set("CLUSTER")
    s = S(33)
    cam = seq.shot_cam(scene, s, pose((1.75, 0.0, 8.5), 71, 2.9, -11.2, lens=24), pose((1.75, 0.0, 8.5), 77, 2.7, -9.0), clip=(0.05, 300.0))
    a, b = s.text.split(" ≈ ")                          # "× 7" on the word "Seven", "≈ 4.5 MILLION POUNDS" on "about"
    seq.labels(cam, s.a + 70, [a, "≈ " + b], [s.a + 5, CH.W("about", s.a)], hide=s.b, cut=True, x=0.50, y=0.12, size=0.12, near=0.0, col=made["col"], name="seven", small=0.50, thick=0.04)


# ============================================================================= eng_glass: shots 34-39 and 40


def power_dial(col, M, r, name="dial"):
    """A plain round dial (ticks, an amber top of the scale, a glowing needle; no lettering). It lies in its own XY
    plane facing +Z, like the label letters. Returns (root, needle); the needle rests at 210 degrees."""
    import engine_parts as ep
    root = e2f.empty(name, (0, 0, 0), col)
    P = ep.Parts()
    P.lathe("lab_dark", [(-0.25 * r, 0.0), (-0.25 * r, r), (0.0, r), (0.0, 0.0)], seg=64)
    P.torus("bright", (0, 0, 0), Z, r, 0.06 * r, 64, 10)
    for k in range(11):
        a = math.radians(210.0 - k * 24.0)
        P.box("led_amber" if k >= 8 else "bar_tick", (0.17 * r, 0.04 * r, 0.02 * r), (0.78 * r * math.cos(a), 0.78 * r * math.sin(a), 0.01 * r), rot=(0, 0, a))
    P.lathe("bright", [(0.0, 0.0), (0.0, 0.09 * r), (0.06 * r, 0.09 * r), (0.06 * r, 0.0)], seg=24)
    for o in P.finish(name, col, M, parent=root).values():
        o.parent = root
    needle = e2f.empty(name + "_needle", (0, 0, 0.03 * r), col)
    needle.parent = root
    bar = e2f.box(name + "_needle_bar", (0.74 * r, 0.05 * r, 0.02 * r), (0.30 * r, 0, 0), col, M["bar_on"], bevel=0)
    bar.parent = needle
    needle.rotation_euler = (0, 0, math.radians(210))
    return root, needle


def scene_eng_glass(scene):
    import engine as eng
    import engine_parts as ep
    col = e2f.collection("engine_set")
    M = eng.materials(glass=False)                       # the "glass" nodes start at 0 and are keyed
    eng.build_room(col, M, old_engines=False)
    eng.light_room(col, "HERO")
    ep.build_bench(col, M, eng.BENCH)
    stand = eng.build_stand(col, M)
    engine = eng.build_engine(col, M, glass=True)        # the flow paths are inside from the start, hidden by the shell
    tail = eng.build_plume(col, M, length=3.0, lights=False, name="tail")
    for o in (tail["inside"], tail["core"]):
        o.hide_render = True
    tail_light = ep.point_light("tail_light", (0, 0, 1.2), 900.0, (0.6, 0.72, 1.0), 0.5, col)
    lights = room_lights()
    F = engine["flows"]
    EZ, TPX = eng.EXIT_Z, eng.TPX
    s34, s35, s36, s37, s38, s39, s40 = (S(n) for n in range(34, 41))
    A, END = s34.a, s40.b
    b_pumps, b_power, b_nothing = s34.beats[0].f, s34.beats[1].f, s39.beats[0].f

    # ---- every stream gets its own material: a wipe (the front that advances), its own beads and brightness
    FM = {}
    for k, o in F.items():
        if k.startswith(("lox_", "fuel_", "pb_", "hot_")) and not k.startswith("fuel_wall_"):
            FM[k] = seq.add_reveal(seq.own_material(o, k), "UV", soft=0.05)
    FM["fuel_wall"] = seq.add_reveal(seq.own_material(F["fuel_wall_0"], "wall"), "UV", soft=0.05)
    for k, o in F.items():
        if k.startswith("fuel_wall_"):
            o.data.materials[0] = FM["fuel_wall"]
    for k, m in FM.items():
        seq.run_phase(m, A, END, 0.42 if k.startswith("hot") else 0.30)
    # the two glows hold a preburner part and a main-chamber part in one mesh each: split them
    pb_ball = seq.split_mesh(F["glow_white"], lambda c: c.x > 0.6, "glow_pb_ball")
    pb_glow = seq.split_mesh(F["glow_hot"], lambda c: c.x > 0.6, "glow_pb_body")
    G = {"pb_ball": seq.own_material(pb_ball, "pb"), "pb_glow": seq.own_material(pb_glow, "pb"),
         "chamber": F["glow_white"].data.materials[0], "dome": F["glow_hot"].data.materials[0], "flame": M["glow_flame"]}

    def wipe(key, a, b, length, start=-0.06):
        seq.val_keys(FM[key], "reveal", [(A, start), (a, start), (b, length)], linear=True)

    def hold_then(key, a, b, mid, a2, b2, length):
        seq.val_keys(FM[key], "reveal", [(A, -0.06), (a, -0.06), (b, mid), (a2, mid), (b2, length)], linear=True)

    # ---- shot 34: the shell turns to glass; fuel (green) and oxygen (blue) run in; the pressure bar climbs
    g0, g1 = A + 13, A + 62
    for k in eng.SHELL_KEYS:
        seq.val_keys(M[k], "glass", [(g0, 0.0), (g1, 1.0)])
    dim_lights(lights, [(g0, 1.0), (g1, 0.5)])
    f0 = A + 46
    wipe("fuel_feed", f0, f0 + 58, 3.0)
    wipe("lox_feed", f0, f0 + 42, 1.7)
    wipe("lox_pump", f0 + 38, f0 + 64, 1.9)
    wipe("fuel_pump", f0 + 54, f0 + 78, 1.7)
    hold_then("lox_out", f0 + 58, f0 + 96, 1.22, CH.W("great", s36.a) - 2, CH.W("oxygen", s36.a) + 6, 1.7)     # stops at the preburner's wall until shot 36
    wipe("fuel_out", f0 + 74, f0 + 116, 2.3)
    hold_then("pb_fuel", f0 + 74, f0 + 128, 1.98, CH.W("little", s36.a), CH.W("fuel", s36.a) + 14, 2.5)
    wipe("fuel_manifold", f0 + 112, f0 + 150, 5.2)
    wipe("fuel_wall", f0 + 140, f0 + 215, 1.8)
    needle = stand["needle"]
    f_press = CH.W("enormous", A)
    seq.keys(needle, "scale", [(f_press - 6, (1, 1, 0.06)), (f_press + 40, (1, 1, 0.93))])

    # the rotor: one shaft with both impellers and the turbine wheel; it starts to turn at "PUMPS"
    rotor = seq.split_mesh(engine["parts"]["rotor"], lambda c: math.hypot(c.x - TPX, c.y) < 0.26 and c.z < 3.392, "engine_rotor_spin")
    shaft = e2f.empty("shaft_spin", (TPX, 0, 0), col)
    shaft.parent = engine["root"]
    bpy.context.view_layer.update()
    for o in (rotor, engine["parts"]["rotor_hot"]):
        seq.reparent(o, shaft)
    f_turb = CH.W("spins", s38.a)
    seq.spin(shaft, [(A, 0.0), (b_pumps + 4, 0.0), (b_pumps + 44, 2.4), (f_turb - 6, 2.4), (f_turb + 22, 3.1), (END, 3.1)])

    # ---- shots 35-36: the preburner starts to glow; the thin green stream meets the thick blue one and lights
    f_ign = CH.W("oxygen", s36.a) + 8
    pb_light = ep.point_light("pb_light", (TPX, -0.05, EZ + 3.70), 0.0, (1.0, 0.55, 0.22), 0.06, col)
    seq.val_keys(G["pb_glow"], "power", [(A, 0.0), (s35.a + 50, 0.0), (s35.last, 0.30), (f_ign, 0.36), (f_ign + 10, 1.25), (f_ign + 40, 1.0)])
    seq.val_keys(G["pb_ball"], "power", [(A, 0.0), (f_ign - 2, 0.0), (f_ign + 6, 2.4), (f_ign + 36, 1.0)])
    seq.keys(pb_light.data, "energy", [(A, 0.0), (s35.a + 50, 0.0), (s35.last, 4.0), (f_ign, 5.0), (f_ign + 8, 70.0), (f_ign + 40, 28.0)])
    # ---- shot 37: the hot gas comes out and runs down toward the turbine
    f_gas = CH.W("comes", s37.a)
    wipe("hot_pb", f_gas, f_gas + 50, 0.40)
    # ---- shot 38: it hits the turbine wheel (the shaft speeds up) and gathers in the collector under it
    wipe("hot_collector", s38.a + 4, s38.a + 44, 1.9)
    # ---- shot 39: on through the duct into the main chamber, where it burns with the rest of the fuel; flame out the nozzle
    f_flow, f_burn = CH.W("flows", s39.a), CH.W("burns", s39.a)
    wipe("hot_duct", f_flow - 8, f_burn - 14, 1.15)
    wipe("hot_chamber", f_burn - 6, f_burn + 22, 1.1)
    seq.val_keys(G["dome"], "power", [(A, 0.0), (f_burn - 22, 0.0), (f_burn, 1.0)])
    seq.val_keys(G["chamber"], "power", [(A, 0.0), (f_burn - 6, 0.0), (f_burn + 6, 1.7), (f_burn + 30, 1.0)])
    seq.val_keys(G["flame"], "power", [(A, 0.0), (f_burn + 2, 0.0), (f_burn + 30, 1.0)])
    for k in ("plume_sheath", "plume_mid"):
        seq.val_keys(M[k], "power", [(A, 0.0), (f_burn + 12, 0.0), (f_burn + 44, 0.35)])
    seq.keys(tail_light.data, "energy", [(A, 0.0), (f_burn + 12, 0.0), (f_burn + 44, 900.0)])
    # "Nothing is thrown away": the whole path brightens as one loop
    for m in FM.values():
        seq.val_keys(m, "power", [(A, 1.0), (b_nothing - 4, 1.0), (b_nothing + 18, 1.45), (s39.last, 1.3), (END, 1.3)])

    # ---- the camera: ONE move from shot 34 to the end of shot 39 (no cuts). The subject sits to one side of the
    #      picture and the words stand on the other, over the dark wall.
    def beside(p, side, az):                              # a target `side` meters to the right of point p, seen from az
        r = math.radians(az)
        return (p[0] + side * math.sin(r), p[1] + side * math.cos(r), p[2])

    ENG = (0.25, 0.0, EZ + 2.2)
    PUMPS = (TPX, 0.0, EZ + 2.72)
    f_pp = b_pumps + 26                                   # on the pumps
    f_turb0 = s37.a + 104                                 # on the turbine
    f_pp2 = f_turb + 40                                   # back out on the shaft and both pumps
    f_ch = f_burn - 10                                    # on the main chamber
    cam = seq.Cam(scene, "cam_glass", lens=40, fstop=5.6, clip=(0.01, 200.0)).cut(A)
    cam.path([
        (A, pose(beside((0.25, 0.0, 4.35), -1.15, 84), 84, 11.5, -1.3, lens=40, fstop=5.6)),      # the whole engine, right of center
        (b_pumps - 8, pose(beside((0.25, 0.0, 4.45), -0.80, 82), 82, 7.6, -0.9, lens=40, fstop=5.6)),
        (f_pp, pose(beside(PUMPS, 0.55, 78), 78, 3.5, 0.30, lens=42, fstop=5.6)),               # swings to the two pumps
        (s35.a, pose(beside(PUMPS, 0.52, 75), 75, 3.25, 0.34, lens=42, fstop=5.6)),
        (s36.a, pose((TPX, 0.0, EZ + 3.79), 40, 1.38, 0.30, lens=35, fstop=5.6)),               # up and in to the preburner
        (s37.a + 20, pose((TPX, 0.0, EZ + 3.78), 42, 1.30, 0.30, lens=35, fstop=5.6)),
        (f_turb0, pose((TPX, 0.0, EZ + 3.59), 44, 1.42, 0.26, lens=35, fstop=5.6)),             # rides the gas down toward the turbine
        (s38.a - 6, pose((TPX, 0.0, EZ + 3.58), 45, 1.40, 0.26, lens=35, fstop=5.6)),
        (f_turb + 2, pose((TPX, 0.0, EZ + 3.44), 47, 1.27, 0.22, lens=35, fstop=5.6)),          # the turbine wheel
        (f_pp2, pose(beside((TPX, 0.0, EZ + 2.84), 0.55, 76), 76, 3.6, 0.35, lens=42, fstop=5.6)),  # down the shaft, out to both pumps
        (f_flow - 8, pose(beside((TPX, 0.0, EZ + 2.86), 0.52, 78), 78, 3.5, 0.35, lens=42, fstop=5.6)),
        (f_ch, pose(beside((0.0, 0.0, EZ + 2.86), -0.45, 80), 80, 3.1, 0.25, lens=40, fstop=5.6)),  # along the duct to the main chamber
        (f_burn + 26, pose(beside((0.0, 0.0, EZ + 2.80), -0.45, 81), 81, 3.2, 0.22, lens=40, fstop=5.6)),
        (b_nothing - 4, pose(beside((0.0, 0.0, EZ + 1.75), -0.55, 82), 82, 4.6, -0.1, lens=40, fstop=5.6)),  # the flame runs down the nozzle
        (b_nothing + 32, pose(beside((0.25, 0.0, 4.3), -0.95, 83), 83, 8.0, -1.0, lens=40, fstop=5.6)),     # pulled back: the whole loop
        (s39.last, pose(beside((0.25, 0.0, 4.3), -0.95, 82), 82, 8.5, -1.05, lens=40, fstop=5.6)),
    ])

    # ---- the words ride with the camera on this move (follow=True), each on the dark side of its framing
    L = dict(col=col, follow=True, near=0.25, edge=0.05, mat=seq.label_mat(0.9))
    deg = math.radians
    seq.labels(cam, f_press + 14, ["ENORMOUS", "PRESSURE"], [f_press - 4, f_press + 10], hide=b_pumps - 2, x=-0.27, y=0.27, size=0.068, small=1.0, name="pressure", **L)
    assert s34.text == "ENORMOUS PRESSURE"
    gauge, gneedle = power_dial(col, M, 1.0, name="gauge")
    fh = seq.attach(gauge, cam, f_press + 14, x=-0.27, y=0.00, depth=5.6)
    gauge.scale = (0.085 * fh,) * 3
    seq.appear(gauge, f_press - 12)
    seq.vanish(gauge, b_pumps - 2)
    seq.keys(gneedle, "rotation_euler", [(f_press - 4, (0, 0, deg(210))), (f_press + 30, (0, 0, deg(-12))), (f_press + 38, (0, 0, deg(-4))), (b_pumps - 2, (0, 0, deg(-8)))])
    seq.labels(cam, f_pp + 6, s34.beats[0].text, b_pumps + 8, hide=b_power + 1, x=0.27, y=0.27, size=0.085, name="pumps", **L)
    assert s34.beats[1].text == "THE PUMPS NEED POWER · A LOT"
    seq.labels(cam, b_power + 50, ["THE PUMPS", "NEED POWER", "A LOT"], [b_power + 6, CH.W("need", b_power) - 2, CH.W("A", b_power + 30)], hide=s35.a - 3,
               x=0.27, y=0.33, size=0.056, small=1.0, name="power", **L)
    dial, dneedle = power_dial(col, M, 1.0)
    fh = seq.attach(dial, cam, b_power + 50, x=0.29, y=-0.06, depth=2.6)
    dial.scale = (0.085 * fh,) * 3
    seq.appear(dial, b_power + 2)
    seq.vanish(dial, s35.a - 3)
    seq.keys(dneedle, "rotation_euler", [(b_power + 10, (0, 0, deg(210))), (b_power + 44, (0, 0, deg(-27))), (b_power + 54, (0, 0, deg(-19))), (s35.a, (0, 0, deg(-23)))])
    assert s36.text == "PREBURNER · A LITTLE FUEL, A GREAT DEAL OF OXYGEN"
    seq.labels(cam, s36.a + 60, ["PREBURNER", "A LITTLE FUEL,", "A GREAT DEAL OF OXYGEN"], [s36.a + 6, CH.W("little", s36.a) - 2, CH.W("great", s36.a) - 2], hide=s37.a + 2,
               y=0.40, size=0.060, small=0.80, name="preburner", **L)
    seq.labels(cam, f_turb0, s37.text, [CH.W("hot", s37.a) - 2, CH.W("mostly", s37.a) - 2], hide=s38.a - 4, x=-0.04, y=0.41, size=0.055, small=1.0, name="gas", **L)
    assert s38.text == "THE TURBINE DRIVES THE PUMPS"
    seq.labels(cam, f_pp2 + 4, ["THE TURBINE", "DRIVES THE PUMPS"], [f_pp2 - 8, f_pp2 + 6], hide=f_flow + 4, x=0.29, y=0.14, size=0.056, small=1.0, name="turbine", **L)
    assert s39.text == "THEN IT BURNS IN THE MAIN CHAMBER"
    seq.labels(cam, f_burn + 8, ["THEN IT BURNS", "IN THE MAIN CHAMBER"], [f_ch - 4, f_burn], hide=b_nothing - 8, x=-0.42, y=0.31, size=0.058, small=1.0, name="burns", **L)
    seq.labels(cam, s39.last - 3, s39.beats[0].text, b_nothing + 4, hide=s39.b, cut=True, x=-0.31, y=0.30, size=0.058, name="nothing", **L)

    # ---- shot 40: macro on the hot-gas duct, the orange stream behind its glass wall; three words, one at a time
    s = s40
    DUCT = (0.50, 0.0, EZ + 3.15)
    c2 = seq.shot_cam(scene, s, pose(DUCT, 114, 1.50, 0.16, lens=60, fstop=4.0), pose(DUCT, 108, 1.36, 0.18), clip=(0.01, 200.0))
    for bt, y in zip(s.beats, (0.41, 0.325, 0.24)):
        seq.labels(c2, s.a + 100, bt.text, bt.f - 2, hide=s.b, cut=True, x=-0.57, y=y, size=0.075, near=0.12, name="word_" + bt.text.lower(), col=col, edge=0.05,
                   mat=seq.label_mat(0.9), align="LEFT")


# ============================================================================= eng_props: shots 41, 42


def scene_eng_props(scene):
    import engine as eng
    import engine_parts as ep
    col = e2f.collection("engine_set")
    M = eng.materials()
    eng.build_room(col, M, old_engines=True, chain_glow=None)
    eng.light_room(col, "PROPS")
    ep.build_bench(col, M, eng.BENCH)
    eng.build_stand(col, M)
    eng.build_engine(col, M)
    bt = Vector((eng.BENCH[0], eng.BENCH[1], eng.BENCH_TOP))
    jet = ep.build_bolt_jet(col, M, bt + Vector((0.1, -0.1, 0)))
    e2f.area_light("bench_key", (bt.x + 1.9, bt.y - 2.6, 2.7), (bt.x, bt.y, bt.z + 0.4), (1.6, 1.6), 130, (1.0, 0.95, 0.88), col)
    seq.val_keys(M["scr_plot"], "power", [(S(41).last, 0.07), (S(42).a, 1.0)])      # the monitor right behind the bolt would outshine it and the words

    # ---- shot 41: the bolt in its clamp slides into the jet, heats, and starts to spark and burn
    s = S(41)
    ob = lambda key: bpy.data.objects["boltjet_" + key]  # noqa: E731
    holder = e2f.empty("bolt_holder", (0, 0, 0), col)
    holder.parent = jet["root"]
    bpy.context.view_layer.update()
    stand_part = seq.split_mesh(ob("steel"), lambda c: c.x > -0.2, "boltjet_steel_holder")
    for o in (stand_part, ob("bright"), ob("bolt_steel"), ob("bolt_warm"), ob("bolt_hot")):
        o.parent = holder
    ob("spark").hide_render = True                               # the set's frozen sparks; moving ones below
    f_in0, f_in1 = s.a + 6, CH.W("ordinary", s.a) - 6
    seq.keys(holder, "location", [(f_in0, (1.25, 0.25, 0.0)), (f_in1, (0.0, 0.0, 0.0))])
    f_hot = f_in1 - 4
    f_spark = CH.W("stop", s.a) - 4
    for key, color, top in (("bolt_hot", (1.0, 0.30, 0.04), 3.0), ("bolt_warm", (0.45, 0.05, 0.015), 1.2)):
        mat, nd, bsdf = e2f.material(key + "_heating", Metallic=1.0, Roughness=0.30, **{"Base Color": e2f.rgba(0.42, 0.42, 0.43), "Emission Color": e2f.rgba(*color)})
        ob(key).data.materials[0] = mat
        seq.socket_keys(bsdf.inputs["Emission Strength"], [(f_hot, 0.0), (f_hot + 26, top * 0.35), (f_spark + 30, top)])
    seq.keys(jet["light"].data, "energy", [(f_hot, 0.0), (f_spark, 0.5), (f_spark + 40, 1.3)])
    spark_frames(col, M["spark"], jet["root"], Vector((0.0, 0.0, 0.17)), f_spark, s.b, full=f_spark + 44)
    cam = seq.shot_cam(scene, s, pose((bt.x + 0.18, bt.y - 0.1, bt.z + 0.185), 105, 1.06, 0.15, lens=50, fstop=2.8), pose((bt.x + 0.17, bt.y - 0.1, bt.z + 0.18), 102, 0.97, 0.14))
    a, b = s.text.split(": ")
    seq.labels(cam, s.a + 110, [a + ":", b], [CH.W("ordinary", s.a), CH.W("parts", s.a)], hide=s.b, cut=True, x=0.30, y=0.39, size=0.052, near=0.02, col=col, name="metals", small=1.0, edge=0.05)

    # ---- shot 42: the row of older engines, receding into the dark end of the room
    s = S(42)
    cam = seq.shot_cam(scene, s, pose((-18.5, 4.3, 2.0), 22, 12.6, 0.25, lens=40, fstop=4.0), pose((-18.5, 4.3, 2.0), 18, 11.2, 0.2))
    seq.labels(cam, s.a + 70, s.text, [s.a + 6, CH.W("decades", s.a)], hide=s.b, cut=True, x=-0.36, y=0.34, size=0.066, near=0.10, col=col, name="soviet")


def spark_frames(col, mat, parent, at, a, b, full, rate=17.0, seed=7):
    """Moving sparks: one small mesh per frame from a to b, each shown on its own frame. Sparks are born at `at`
    (in the parent's coordinates) faster and faster until frame `full`, fly off downstream (+X) and fall."""
    import engine_parts as ep
    rnd = random.Random(seed)
    g = Vector((0, 0, -3.0))
    born = []
    for f in range(a, b):
        k = min(1.0, (f - a) / max(1, full - a))
        n = rate * k * k
        for _ in range(int(n) + (1 if rnd.random() < n - int(n) else 0)):
            v = Vector((rnd.uniform(0.35, 1.7), rnd.gauss(0, 0.30), rnd.gauss(0.15, 0.40)))
            p0 = at + Vector((0.016, rnd.uniform(-0.012, 0.012), rnd.uniform(-0.04, 0.015)))
            born.append((f + rnd.random(), rnd.uniform(4.0, 11.0), v, p0, rnd.uniform(0.004, 0.014), rnd.uniform(0.00018, 0.00045)))
    for f in range(a, b):
        P = ep.Parts()
        n = 0
        for t0, life, v, p0, dt, r in born:
            age = f - t0
            if 0.0 <= age < life:
                t = age / 30.0
                p = p0 + v * t + g * (t * t / 2)
                q = p0 + v * (t + dt) + g * ((t + dt) ** 2 / 2)
                if p.z > 0.003 and q.z > 0.003:
                    P.cyl("spark", p, q, r, 4)
                    n += 1
        if not n:
            continue
        o = P.finish(f"sparks_{f}", col, {"spark": mat}, parent=parent)["spark"]
        for path in ("hide_render", "hide_viewport"):
            e2f.key(o, path, f - 1, True)
            e2f.key(o, path, f, False)
            e2f.key(o, path, f + 1, True)


# ============================================================================= desk_strip: shot 44


def scene_desk_strip(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk("TIMELINE", dressing="back")
    strip, z = D["strip"], D["top"]
    s = S(44)
    b1, b2 = s.beats[0].f, s.beats[1].f
    # a new stretch unrolls: the paper and its inked scale are wiped on from the left, and the roll rides the edge
    x0, x1 = -0.27, strip["roll"].location.x
    u0, u1 = s.a + 8, CH.W("late", s.a) + 22
    for o in (strip["strip"], strip["line"]):
        m = seq.add_reveal(seq.own_material(o, "unroll"), "OBJECT", soft=0.004)
        seq.val_keys(m, "reveal", [(s.a, x0), (u0, x0), (u1, x1)])
    seq.keys(strip["roll"], "location", [(s.a, (x0, 0, strip["roll"].location.z)), (u0, (x0, 0, strip["roll"].location.z)), (u1, tuple(strip["roll"].location))])
    # the two marks are inked at their beats: the red dot, then its words, written left to right
    for (dot, lab), f in zip(strip["marks"], (b1, b2)):
        xa, xb, _, _ = dp.text_box(lab)
        cx = strip["x_of"]((0.40, 0.68)[0 if f == b1 else 1])
        m = seq.add_reveal(seq.own_material(dot, f"mark{f}"), "OBJECT", soft=0.002)
        seq.val_keys(m, "reveal", [(s.a, cx - 0.02), (f - 2, cx - 0.02), (f + 5, cx + 0.02)])
        m = seq.add_reveal(seq.own_material(lab, f"label{f}"), "OBJECT", soft=0.004)
        seq.val_keys(m, "reveal", [(s.a, xa - 0.01), (f + 2, xa - 0.01), (f + 20, xb + 0.01)], linear=True)
    # "IT WAS ALSO LATE": a slip of card slides in above the strip
    slip = dp.paper_slip(s.text, size=0.021, name="late_slip").at(-0.105, -0.012, z + 0.0004, turn=-2.5)
    seq.slide(slip.root, s.a + 3, s.a + 21, (-0.55, 0.05, 0.0))
    cam = seq.shot_cam(scene, s, pose((-0.10, -0.085, z), 103, 0.56, 0.44, lens=40, fstop=5.6), pose((0.07, -0.085, z), 109, 0.53, 0.42), clip=(0.03, 60.0), shift=-0.04)
    return cam


# ============================================================================= desk_card: shot 47


def scene_desk_card(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, mug_at=(-0.17, 0.09))
    z = D["top"]
    s = S(47)
    beat = s.beats[0]
    who, said = s.text.split(": ", 1)
    w, h = 0.235, 0.135
    card = dp.P(root=dp.emp("statement"))
    dp.slab("statement_card", w, h, dp.T_CARD, dp.mat("card"), card.root)
    dp.ink_text("statement_who", who + ":", 0.0105, card.root, 0.0, h / 2 - 0.028, dp.T_CARD + dp.Z_INK, spacing=1.06)
    dp.Ink().rect(-0.02, h / 2 - 0.0375, 0.02, h / 2 - 0.0367).build("statement_rule", dp.mat("ink"), card.root, dp.T_CARD + dp.Z_PRINT)
    dp.wrapped_text("statement_said", said, 0.0195, card.root, 0.0, h / 2 - 0.046, -h / 2 + 0.014, dp.T_CARD + dp.Z_INK, w - 0.030)
    card.at(-0.055, -0.10, z + 0.0004, turn=2)
    # at the beat the empty tray slides in beside the card, the amber tag clipped to its front; the camera widens to hold both
    tray = dp.paper_tray().at(0.215, -0.10, z, turn=-6)
    tag = dp.amber_tag(beat.text, attach="clip")
    tag.root.parent = tray.root
    tag.root.location = (0.068, -0.335 / 2 - 0.020, 0.0145)
    tag.root.rotation_euler = (math.radians(31), 0, math.radians(4))
    seq.slide(tray.root, beat.f - 30, beat.f - 2, (0.62, 0.04, 0.0))
    cam = seq.Cam(scene, "cam_47", lens=60, fstop=5.6, clip=(0.03, 60.0), shift=-0.03).cut(s.a)
    cam.path([
        (s.a, pose((-0.070, -0.10, z), 83, 0.52, 0.435, lens=60)),
        (beat.f - 34, pose((-0.060, -0.10, z), 85, 0.505, 0.425, lens=60)),
        (beat.f + 6, pose((0.105, -0.225, z), 90, 0.60, 0.46, lens=46)),
        (s.last, pose((0.120, -0.235, z), 92, 0.57, 0.44, lens=46)),
    ])


# ============================================================================= table_desert: shots 45, 46, 48, 49


def mat_smoke(name="smoke"):
    """Soft gray puffs: thickest in the middle, gone at the edges. Each puff's own object color alpha fades it
    (key obj.color); the Value node "density" thins them all."""
    import engine_parts as ep
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    a = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 2.2)
    info = nd.new("ShaderNodeObjectInfo")
    a = nd.math("MULTIPLY", a, info.outputs["Alpha"])
    a = nd.math("MULTIPLY", a, ep._value(nd, "density", 1.0), clamp=True)
    tr = nd.new("ShaderNodeBsdfTransparent")
    di = nd.new("ShaderNodeBsdfDiffuse", inputs={"Color": (0.075, 0.068, 0.066, 1)})
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(a, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(di.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def timer_stand(col, tm, text, loc, height, yaw=0.0, name="timer"):
    """A stopwatch dial (ticks and one red hand, no numerals) on a brass wire, with a paper tag under it.
    Returns (root, hand): turn hand.rotation_euler.y; one full turn is the whole dial."""
    m = tm.mats()
    st = tm.tag_on_stand(col, text, loc, height, 0.185, 0.064, "paper", yaw, 6.0, name=name)
    root = st["root"]
    r = 0.034
    dz = height + 0.064 + 0.012 + r
    tm.rod(name + "_wire2", (0, 0.012, height + 0.02), (0, 0.006, dz - r), 0.0010, col, m["brass"], root, seg=8)
    face = e2f.lathe(name + "_face", [(0.0, 0.0), (0.0, r), (0.004, r), (0.004, 0.0)], 48, col, [m["white_paper"]])
    rim = e2f.lathe(name + "_rim", [(-0.001, r), (-0.001, r + 0.004), (0.007, r + 0.004), (0.007, r)], 48, col, [m["brass"]])
    for o in (face, rim):                                 # lathe axis is X: turn it to point at -Y (the camera side)
        o.rotation_euler = (0, 0, -math.pi / 2)
        o.location = (0, 0.004, dz)
        o.parent = root
    for k in range(12):
        a = 2 * math.pi * k / 12
        t = e2f.box(f"{name}_tick{k}", (0.0016, 0.0008, 0.0065 if k % 3 == 0 else 0.004), (0.84 * r * math.sin(a), -0.0006, dz + 0.84 * r * math.cos(a)), col, m["ink"], bevel=0)
        t.rotation_euler = (0, a, 0)
        t.parent = root
    hand = e2f.empty(name + "_hand", (0, -0.0012, dz), col)
    hand.parent = root
    hb = e2f.box(name + "_hand_bar", (0.0017, 0.0008, 0.80 * r), (0, 0, 0.33 * r), col, m["red_ink"], bevel=0)
    hb.parent = hand
    tm.ball(name + "_hub", 0.003, (0, -0.0012, dz), col, m["brass"], 12, root)
    return root, hand


def scene_table_desert(scene):
    import engine_parts as ep
    import table_models as tm
    from table import build_table
    t = build_table(lamp=False, fill=0.50, rim=0.0, soft=0.0, back=(), practicals=0.6)       # as table.state_desert()
    col = t["col"]
    m = tm.mats()
    before = tm.desert_diorama(col, (0.0, 0.0, 0.0), scorched=False, name="desert")
    after = tm.desert_diorama(col, (0.0, 0.0, 0.0), scorched=True, name="desert_b")
    sx, sy, sz = before["stand_xyz"]
    tm.spot("dusk_sun", (sx - 1.25, sy - 0.30, 0.34), (sx, sy, 0.08), 60.0, angle=40, blend=0.6, color=(1.0, 0.48, 0.20), col=col, radius=0.03)
    e2f.area_light("dusk_sky", (sx + 0.2, sy - 0.5, 1.0), (sx, sy, 0.05), (1.2, 0.8), 2.4, (0.45, 0.55, 1.0), col)
    s45, s46, s48, s49 = S(45), S(46), S(48), S(49)
    FLASH = CH.W("press", s46.a) - 2                     # the flash peaks here, and the stand is swapped under it
    seq.only([before["root"]], 0, FLASH)
    seq.only([after["root"]], FLASH, CH.frames)

    def lit(root, at, w=0.9, angle=18):
        """A small warm lamp on a tag (the dusk light alone leaves paper dark)."""
        li = tm.spot(root.name + "_lamp", (at[0] + 0.03, at[1] - 0.75, at[2] + 0.22), at, w, angle=angle, blend=0.7, color=(1.0, 0.93, 0.82), col=col, radius=0.02)
        li.parent = root
        li.matrix_parent_inverse = root.matrix_world.inverted()
        return li

    # ---- shot 45: the stand at dusk; a tag slides in; at the beat a stopwatch slides in, runs 10 seconds and stops,
    #      and the engine in the stand lights. The tags stand level with the stand, so they are as sharp as it is.
    tag1 = tm.tag_on_stand(col, s45.text.replace(" · ", "\n"), (sx - 0.255, sy, 0.021), 0.175, 0.150, 0.066, "paper", 4.0, 5.0, name="tag_where")
    bpy.context.view_layer.update()
    lit(tag1["root"], (sx - 0.255, sy, 0.021 + 0.175 + 0.033))
    seq.slide(tag1["root"], s45.a + 4, s45.a + 26, (-0.55, 0.0, 0.0))
    seq.cut_off(tag1["root"], s45.b)
    beat = s45.beats[0]
    assert beat.text == "ABOUT 10 SECONDS INTO A TEST"
    timer, hand = timer_stand(col, tm, "ABOUT 10 SECONDS\nINTO A TEST", (sx + 0.275, sy, 0.021), 0.100, yaw=-4.0)
    bpy.context.view_layer.update()
    lit(timer, (sx + 0.275, sy, 0.021 + 0.17), 1.6, 22)
    seq.slide(timer, beat.f - 26, beat.f - 3, (0.55, 0.0, 0.0))
    seq.cut_off(timer, s45.b)
    seq.keys(hand, "rotation_euler", [(beat.f, (0, 0, 0)), (beat.f + 42, (0, math.radians(60), 0))], linear=True)       # 10 s on a 60 s dial
    # the test: a small blue-white flame under the bell, and its light on the stand
    bell = (sx, sy, 0.0195 + 0.150 - 0.014 - 0.056)
    fmat = ep.mat_flame("test_flame", (0.55, 0.72, 1.0), 9.0, length=0.05, face_pow=1.4, fade=(0.0, 1.0))
    flame = e2f.lathe("test_flame", [(0.0, 0.0), (0.0, 0.007), (0.016, 0.009), (0.034, 0.006), (0.048, 0.0)], 24, col, [fmat])
    flame.location, flame.rotation_euler = bell, (0, math.pi / 2, 0)
    fl = ep.point_light("test_light", (sx, sy - 0.035, bell[2] - 0.015), 0.0, (0.70, 0.80, 1.0), 0.01, col)
    rnd = random.Random(3)
    pts = [(s45.a, 0.0), (beat.f - 1, 0.0), (beat.f + 6, 1.0)] + [(f, 1.0 + rnd.uniform(-0.12, 0.12)) for f in range(beat.f + 10, FLASH - 3, 4)] + [(FLASH, 0.0)]
    seq.val_keys(fmat, "power", pts)
    seq.keys(fl.data, "energy", [(f, 0.03 * v) for f, v in pts])
    seq.shot_cam(scene, s45, pose((0.03, -0.085, 0.125), 101, 0.93, 0.045, lens=40, fstop=2.8), pose((0.03, -0.085, 0.122), 97, 0.84, 0.04))

    # ---- shot 46: a hard flash; when it fades the stand is black and the mount is empty. Smoke rises from here on.
    gmat = ep.mat_flame("flash_glow", (1.0, 0.80, 0.52), 9.0, length=100.0, fade=(0.9, 1.0), face_pow=3.0)
    glow = tm.ball("flash_glow", 0.1, (sx, sy, 0.10), col, gmat, 32)
    seq.only([glow], FLASH - 3, FLASH + 24)
    seq.keys(glow, "scale", [(FLASH - 3, (0.2, 0.2, 0.2)), (FLASH, (1.5, 1.5, 1.5)), (FLASH + 22, (2.0, 2.0, 2.0))])
    seq.val_keys(gmat, "power", [(FLASH - 3, 0.0), (FLASH - 1, 1.0), (FLASH + 1, 1.0), (FLASH + 7, 0.3), (FLASH + 22, 0.0)])
    boom = ep.point_light("flash_light", (sx, sy - 0.02, 0.13), 0.0, (1.0, 0.78, 0.50), 0.02, col)
    seq.keys(boom.data, "energy", [(FLASH - 3, 0.0), (FLASH, 120.0), (FLASH + 3, 70.0), (FLASH + 14, 8.0), (FLASH + 36, 1.0), (s46.last, 0.25), (s48.a, 0.12), (CH.frames - 1, 0.05)])
    # smoke: many small soft puffs that rise, drift downwind, swell and fade (each fades by its own object color)
    smoke = mat_smoke()
    rnd = random.Random(11)
    f = FLASH + 2
    i = 0
    while f < CH.frames - 40:
        thin = 1.0 if f < s49.a - 60 else max(0.25, 1.0 - (f - (s49.a - 60)) / 150.0)       # the fire dies down: fewer, fainter puffs
        life = int(rnd.uniform(150, 230))
        p = tm.ball(f"smoke_{i}", 1.0, (sx, sy, 0.15), col, smoke, 16)
        e2f.visible(p, f, min(CH.frames, f + life))
        x0, y0 = sx + rnd.uniform(-0.012, 0.012), sy + rnd.uniform(-0.008, 0.008)
        rise, drift = rnd.uniform(0.16, 0.24), rnd.uniform(0.05, 0.11)
        seq.keys(p, "location", [(f, (x0, y0, 0.145)), (f + life, (x0 + drift, y0, 0.145 + rise))], linear=True)
        r0, r1 = rnd.uniform(0.008, 0.012), rnd.uniform(0.030, 0.045)
        seq.keys(p, "scale", [(f, (r0, r0, r0)), (f + life, (r1, r1, r1 * 1.15))])
        top = rnd.uniform(0.55, 0.85) * thin * (1.25 if f < FLASH + 60 else 1.0)
        seq.keys(p, "color", [(f, (1, 1, 1, 0.0)), (f + 14, (1, 1, 1, top)), (f + life * 0.5, (1, 1, 1, top * 0.6)), (f + life, (1, 1, 1, 0.0))])
        f += int(rnd.uniform(7, 12) / max(0.4, thin))
        i += 1
    lines = s46.text.replace(": ", ":\n").replace(" · ", "\n")
    tag2 = tm.tag_on_stand(col, lines, (sx - 0.300, sy, 0.021), 0.150, 0.270, 0.100, "paper", 4.0, 5.0, name="tag_press")
    bpy.context.view_layer.update()
    lit(tag2["root"], (sx - 0.300, sy, 0.021 + 0.150 + 0.05), 1.6, 26)
    f_tag = CH.W("destroyed", s46.a)
    seq.slide(tag2["root"], f_tag - 8, f_tag + 12, (-0.60, 0.0, 0.0))
    seq.cut_off(tag2["root"], s46.b)
    tag3 = tm.tag_on_stand(col, s46.beats[0].text, (sx + 0.285, sy, 0.021), 0.165, 0.225, 0.062, "green", -4.0, 5.0, name="tag_nobody")
    bpy.context.view_layer.update()
    lit(tag3["root"], (sx + 0.285, sy, 0.021 + 0.165 + 0.03), 1.5, 22)
    seq.slide(tag3["root"], s46.beats[0].f - 6, s46.beats[0].f + 12, (0.60, 0.0, 0.0))
    seq.cut_off(tag3["root"], s46.b)
    seq.shot_cam(scene, s46, pose((0.03, -0.085, 0.105), 95, 1.06, 0.09, lens=40, fstop=2.8), pose((0.03, -0.085, 0.10), 99, 1.01, 0.08))

    # ---- shots 48-49: one slow pull-back from the scorched stand to the whole diorama; smoke thins; hold
    fx, fy, fz = after["front"]
    a, b = s48.beats[0].text.split(" · ")
    for i, (body, x, off, f) in enumerate(((a.replace(": ", ":\n"), -0.19, -0.75, s48.beats[0].f), (b, 0.25, 0.85, CH.W("and", s48.beats[0].f)))):
        tg = tm.tag(col, body, (x, fy - 0.004, fz), 0.170, 0.080, "paper", (4.0, -5.0)[i], 12.0, name=f"tag_lost{i}", hole=False)
        bpy.context.view_layer.update()
        lit(tg, (x, fy - 0.004, fz + 0.04), 1.7)
        seq.slide(tg, f - 4, f + 18, (off, 0.0, 0.0))
    assert s49.text == "THAT'S WHAT TEST STANDS ARE FOR"
    last = tm.tag_on_stand(col, "THAT'S WHAT\nTEST STANDS ARE FOR", (sx - 0.275, sy, 0.021), 0.205, 0.280, 0.092, "paper", 4.0, 5.0, name="tag_for")
    bpy.context.view_layer.update()
    lit(last["root"], (sx - 0.275, sy, 0.021 + 0.205 + 0.046), 1.8, 28)
    seq.slide(last["root"], s49.a + 2, s49.a + 26, (-0.85, 0.0, 0.0))
    cam = seq.Cam(scene, "cam_48", lens=40, fstop=2.8).cut(s48.a)
    cam.path([
        (s48.a, pose((0.06, -0.092, 0.080), 99, 0.80, 0.06, lens=40, fstop=2.8)),
        (s49.a + 46, pose((0.02, -0.10, 0.112), 96, 1.14, 0.15, lens=40, fstop=4.0)),
        (s49.last, pose((0.02, -0.10, 0.114), 95, 1.19, 0.16, lens=40, fstop=4.0)),
    ])


# ============================================================================= the scenes

SCENES = [
    seq.Scene("eng_solid", (31, 32, 43), scene_eng_solid, "ENGINE"),
    seq.Scene("eng_cluster", (33,), scene_eng_cluster, "ENGINE"),
    seq.Scene("eng_glass", (34, 35, 36, 37, 38, 39, 40), scene_eng_glass, "ENGINE"),
    seq.Scene("eng_props", (41, 42), scene_eng_props, "ENGINE"),
    seq.Scene("desk_strip", (44,), scene_desk_strip, "DESK"),
    seq.Scene("table_desert", (45, 46, 48, 49), scene_table_desert, "TABLE"),
    seq.Scene("desk_card", (47,), scene_desk_card, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
