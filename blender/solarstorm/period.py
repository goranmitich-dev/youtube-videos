"""Solar Superstorm (video 16, photoreal remake), set TABLE part 3: the 1859 pieces on New Glenn's bright model table
(which is used unchanged): a brass telescope that throws the Sun's image on a card, a telegraph set, and a telegraph
wire with a sales tag.

Build one state and render its views (desktop, Git Bash):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/period.py -- out/solarstorm/r3d/sets/period/fire.blend --state FIRE
  bash blender/solarstorm/podrender.sh out/solarstorm/r3d/sets/period/fire.blend out/solarstorm/r3d/sets/period/fire 0,1 50 24

In a chapter file (sizes in meters, table top z = 0, front edge y = -0.6, cameras on the -Y side):
    import table, period
    t = table.build_table(**period.ROOM_SCOPE)            # ROOM_SCOPE, ROOM_WIRE (telegraph), ROOM_TAG
    S = period.telescope(t["col"]);  T = period.telegraph(t["col"]);  G = period.tag_line(t["col"])
    cam = table.camera("cam", *period.view("FLARE", "card"))    # target, az, dist, height, lens, fstop
Build only what the shot shows: the three pieces stand at the same place (the middle of the table) unless you pass loc.

set_val(D, name, value, frame=None)   any Value of a piece D (below); keys it when a frame is given. Lights that belong
    to a Value (the flame's, the spark's) follow it. D["vals"][name] lists the raw sockets for seq.socket_keys.

telescope(col, loc=(-0.12, -0.06, 0), yaw=0, name="scope") -> dict S
    Values: "flare" 0..1 the two white patches on the drawn sunspots; "sun" 0..1 the projected disk and the cone of light
    (built at 1). S["root"], S["card_at"] and S["group_at"] (world centers of the disk and of the drawn sunspots),
    S["card_normal"] (the way the card faces), S["eye_at"] (the eyepiece). About 0.62 m tall, 0.17 m tripod radius.

telegraph(col, loc=(0, 0, 0), yaw=0, name="tg") -> dict T, all on an oak bench board 0.84 x 0.40 m
    Values: "spark" 0..1 (all five places at once, their lights too), "scorch" 0..1 (the tape browns, chars, then a
    hole with a glowing edge opens; the burn stays put, so do not run the tape while it is above 0), "smoke" 0..1 and
    "smoke_time" (seconds), "flame" 0..1 and "flame_time" (seconds), "feed" (meters of tape run out).
    key_sparks(T, f0, f1, level=1.0, sites=None, seed=3)   the arcing: every 1 to 3 frames each place strikes with
        another of its 6 discharges, gutters or goes dark by itself; dark before f0 and from f1 on. It keys the Value
        "spark" per place, the lights and which discharge renders. sites: None = all five, or some of "key" (the
        gap), "post_key", "post_snd", "post_rly", "post_reg" (across the line terminals). Call it once per place and
        time span; a second span on the same T needs a later f0.
    show_sparks(T, n, frame=None, level=None, sites=None)   one still pose of the discharges (n = 0..5)
    spark(T, f0, f1, level=1.0, seed=3)    key_sparks with only the key's gap
    dim_room(t, level, frame=None)   t = table.build_table's dict: turns the room's lights down (1 = as built, 0.30 in
        ARCING, 0.55 in FIRE), so the sparks and the flame light the brass and the wood; key it to bring the room back
    burn(T, f0, f1, flame=1.0)       scorch 0 -> 1 over f0..f1, smoke and then the flame following (flame=0: smoke only);
        they move until f1 + 90
    run_flame(T, f0, f1)             only the motion of the flame and the smoke (linear)
    tape(T, f0, f1, speed=0.030)     runs the tape (m/s) with the register's wheels and reel
    unplug(T, f0, f1)                both battery leads lift off the jars and are laid on the board
    set_unplug(T, v, frame=None)     the same as a pose: 0 on, 0.5 in the air, 1 lying on the board
    tick(T, f0, f1, text=REPLY, unit=2, key=False)   the sounder's and the relay's arms beat Morse; key=True: the key too
    press(T, v, frame=None)          the key's lever: 0 open, 1 closed
    T["at"] (world points for the default loc and yaw):
    contact, tape, flame, sounder, relay, jars, register, coil. T["root"].
    The tape reads BETTER THAN WITH OUR BATTERIES ON in American Morse.

tag_line(col, loc=(0, 0, 0), yaw=0, name="wire") -> dict G: two poles 0.60 m apart, the wire at z about 0.30,
    the tag 0.20 x 0.078 m. drop(G, f0): the string parts at f0, the tag falls and lies face up from about f0 + 20.
    set_drop(G, k, frame=None): the pose k frames after the string parts. sway(G, f0, f1): it stirs on the wire before.
    G["tag"] (root empty, its origin is the eyelet), G["tag_at"], G["down_at"].

States and views are in STATES / VIEWS at the end.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402
import period_parts as pp  # noqa: E402
from period_parts import P, V, bar, bx, cloth_wire, coil, pipe, post, screw, star, turn, xz_plate  # noqa: E402

rad = math.radians
FPS = 30.0
REPLY = "BETTER THAN WITH OUR BATTERIES ON"
ROOM_SCOPE = dict(lamp=False, key=20.0, key_from=(-1.9, -1.5, 1.7), key_aim=(0.0, 0.0, 0.35), rim=2.4, rim_from=(1.3, 1.5, 1.3), rim_aim=(0, 0, 0.4), soft=0.8, front=False, back=("books",))
ROOM_WIRE = dict(lamp=False, key=16.0, key_from=(-1.5, -1.3, 1.3), key_aim=(0.0, 0.0, 0.05), rim=2.6, rim_from=(1.2, 1.3, 1.0), rim_aim=(0, 0, 0.1), soft=0.8, front=False, back=())
ROOM_TAG = dict(lamp=False, key=14.0, key_from=(-1.5, -1.6, 1.4), key_aim=(0.0, 0.0, 0.2), rim=2.4, rim_from=(1.2, 1.3, 1.1), rim_aim=(0, 0, 0.2), soft=0.8, front=False, back=("books",))


# ----------------------------------------------------------------------------- values and keys


def _curves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            out += list(bag.fcurves) if bag else []
    return out


def _linear(idb, a, b, path=""):
    for fc in _curves(idb):
        if path in fc.data_path:
            for k in fc.keyframe_points:
                if a <= k.co[0] <= b:
                    k.interpolation = "LINEAR"
            fc.update()


def _mat_val(D, name, *mats):
    D["vals"].setdefault(name, []).extend(m.node_tree.nodes[name].outputs[0] for m in mats)


def set_val(D, name, value, frame=None):
    for s in D["vals"][name]:
        s.default_value = value
        if frame is not None:
            s.keyframe_insert("default_value", frame=frame)
    for li, watts in D["lights"].get(name, ()):
        li.energy = watts * value
        if frame is not None:
            li.keyframe_insert("energy", frame=frame)


def _val_linear(D, name, a, b):
    for s in D["vals"][name]:
        _linear(s.id_data, a, b, f'"{name}"')
    for li, _ in D["lights"].get(name, ()):
        _linear(li, a, b)


def _lamp(D, name, loc, watts, color, radius, col, parent):
    li = bpy.data.lights.new(name, "POINT")
    li.color, li.shadow_soft_size, li.energy = color, radius, 0.0
    o = P(e2f.link(bpy.data.objects.new(name, li), col), parent)
    o.location = loc
    return li


def _bounces(n=10):
    c = bpy.context.scene.cycles
    c.max_bounces = max(c.max_bounces, n)
    c.transmission_bounces = max(c.transmission_bounces, n)
    c.transparent_max_bounces = max(c.transparent_max_bounces, 12)
    if hasattr(c, "volume_biased"):                             # the flame and the smoke only glow and absorb: march them
        c.volume_biased, c.volume_step_rate, c.volume_max_steps = True, 1.0, 48


def _world(o, p=(0, 0, 0)):
    bpy.context.view_layer.update()
    return tuple(o.matrix_world @ V(p))


# ----------------------------------------------------------------------------- the telescope

ALT, D_AZ, LAT = 34.0, 222.0, 51.0      # the Sun's height, the way the tube points (degrees from +X), the latitude
EYE_X = -0.322                          # the eyepiece's end and the card, along the tube from its pivot
CARD_X = EYE_X - 0.135


def telescope(col, loc=(-0.12, -0.06, 0.0), yaw=0.0, name="scope"):
    m = pp.mats()
    S = {"vals": {}, "lights": {}, "col": col}
    r = S["root"] = tm.root_at(name, loc, yaw, col)
    n = name
    dh = V((math.cos(rad(D_AZ)), math.sin(rad(D_AZ)), 0))
    d = dh * math.cos(rad(ALT)) + V((0, 0, math.sin(rad(ALT))))
    s = V((0, 0, 1)).cross(dh)                                  # sideways, toward the camera
    pol = -dh * math.cos(rad(LAT)) + V((0, 0, math.sin(rad(LAT))))
    # tripod: three legs, each two oak slats above and one below, with brass clamps, shoes and a spreader
    for i, a in enumerate((D_AZ - 4, D_AZ + 118, D_AZ + 238)):
        out = V((math.cos(rad(a)), math.sin(rad(a)), 0))
        side = V((-out.y, out.x, 0))
        top, foot = out * 0.026 + V((0, 0, 0.286)), out * 0.168 + V((0, 0, 0.014))
        ax = (foot - top).normalized()
        L = (foot - top).length
        nrm = side.cross(ax)
        for sg in (-1, 1):
            q = side * (sg * 0.0085)
            o = bar(f"{n}_slat{i}{sg}", top + q - ax * 0.006, top + q + ax * L * 0.62, 0.0055, 0.0130, col, m["oak"], r, 0.0010, "Z")
            o.rotation_euler = Matrix((ax, side, nrm)).transposed().to_euler()
        o = bar(f"{n}_leg{i}", top + ax * L * 0.36, foot - ax * 0.006, 0.0105, 0.0120, col, m["oak"], r, 0.0010)
        o.rotation_euler = Matrix((ax, side, nrm)).transposed().to_euler()
        for k, t in enumerate((0.375, 0.60)):                   # clamps
            c = bx(f"{n}_clamp{i}{k}", (0.012, 0.0262, 0.0160), top + ax * L * t, col, m["brass"], r, 0.0010)
            c.rotation_euler = Matrix((ax, side, nrm)).transposed().to_euler()
        kn = top + ax * L * 0.60 + nrm * 0.008 * (1 if nrm.dot(out) > 0 else -1)
        ndir = nrm * (1 if nrm.dot(out) > 0 else -1)
        turn(f"{n}_kst{i}", [(0, 0.0022), (0.006, 0.0022)], kn, ndir, col, m["brass"], r, 16)
        star(f"{n}_kn{i}", 0.0062, 0.0006, 24, 0.005, 0.0095, kn, ndir, col, m["brass"], r, 0.0003)
        turn(f"{n}_shoe{i}", [(0, 0.0088), (0.016, 0.0074), (0.0175, 0.0060), (0.024, 0.0010)], foot - ax * 0.012, ax, col, m["brass"], r, 24)
        turn(f"{n}_hinge{i}", [(-0.0145, 0.0026), (-0.0135, 0.0048), (-0.0125, 0.0048), (0.0125, 0.0048), (0.0135, 0.0048), (0.0145, 0.0026)], top, side, col, m["brass"], r, 24)
        lug = top - out * 0.004
        bx(f"{n}_lug{i}", (0.014, 0.0105, 0.014), lug, col, m["brass"], r, 0.001).rotation_euler = (0, 0, rad(a))
        mid = top + ax * L * 0.52
        bar(f"{n}_spr{i}", V((0, 0, mid.z - 0.012)) + out * 0.008, mid - out * 0.004, 0.0060, 0.0016, col, m["brass"], r, 0.0003)
    zs = 0.286 + (0.014 - 0.286) * 0.52 - 0.012
    turn(n + "_hub", [(-0.004, 0.010), (-0.002, 0.0125), (0.002, 0.0125), (0.004, 0.008), (0.006, 0.004)], (0, 0, zs), (0, 0, 1), col, m["brass"], r, 32)
    # the head and the pillar
    turn(n + "_head", [(0, 0.012), (0.002, 0.026), (0.006, 0.0285), (0.012, 0.0285), (0.014, 0.0300), (0.018, 0.0300), (0.020, 0.0280), (0.022, 0.018), (0.028, 0.0130), (0.036, 0.0115),
                       (0.044, 0.0120), (0.047, 0.0155), (0.049, 0.0175), (0.053, 0.0175), (0.055, 0.0150)], (0, 0, 0.283), (0, 0, 1), col, m["brass"], r, 64)
    c0 = V((0, 0, 0.376))
    f = tm.root_at(n + "_fork", (0, 0, 0.338), D_AZ, col, r)    # two cheeks that hold the polar axis at the latitude
    for sg in (-1, 1):
        xz_plate(f"{n}_cheek{sg}", [(-0.013, 0), (0.013, 0), (0.0125, 0.010), (0.0095, 0.030), (0.0115, 0.040), (0.007, 0.048), (-0.003, 0.050), (-0.0115, 0.044), (-0.0095, 0.028), (-0.0125, 0.010)],
                 sg * 0.0142 - 0.002, sg * 0.0142 + 0.002, col, m["brass"], f, 0.0006)
        turn(f"{n}_cheekpin{sg}", [(0, 0.0055), (0.003, 0.0052), (0.0045, 0.0035)], (0, sg * 0.0162, 0.038), (0, sg, 0), col, m["brass"], f, 24)
    turn(n + "_polar", [(-0.046, 0.0100), (-0.040, 0.0118), (-0.034, 0.0118), (-0.032, 0.0102), (0.026, 0.0102), (0.028, 0.0125), (0.036, 0.0125), (0.038, 0.0105), (0.050, 0.0105)], c0, pol, col, m["brass"], r, 48)
    # hour circle (silvered, engraved) with its worm wheel at the lower end
    e = e2f.empty(n + "_hour", c0 - pol * 0.040, col)
    e.rotation_euler = (-pol).to_track_quat("X", "Z").to_euler()
    P(e, r)
    star(n + "_worm", 0.0265, 0.0008, 96, 0.000, 0.005, (0, 0, 0), (1, 0, 0), col, m["brass_dull"], e)
    turn(n + "_circle", [(0.005, 0.0300), (0.0078, 0.0300), (0.0082, 0.0296), (0.0082, 0.0180), (0.0074, 0.0175), (0.0074, 0.010), (0.013, 0.0085), (0.015, 0.0060)], (0, 0, 0), (1, 0, 0), col, m["silvered"], e, 96)
    pp.ticks(n + "_grad", 96, 0.0272, 0.0290, col, m["ink"], e, 0.00826, 0.00011, 8, 0.0034)
    # a slow-motion rod with an ebonite handle
    ra, rb = c0 - pol * 0.037 + s * 0.026, c0 + dh * 0.055 + s * 0.050 - V((0, 0, 0.105))
    tm.rod(n + "_slow", ra, rb, 0.0016, col, m["brass"], r, 12)
    turn(n + "_slowk", [(0, 0.0026), (0.002, 0.0044), (0.012, 0.0056), (0.022, 0.0046), (0.026, 0.0024)], rb, rb - ra, col, m["ebonite"], r, 24)
    # declination axis: housing, counterweight, circle
    c1 = c0 + pol * 0.058
    turn(n + "_dec", [(-0.034, 0.0085), (-0.030, 0.0112), (-0.024, 0.0112), (-0.022, 0.0100), (0.024, 0.0100), (0.026, 0.0118), (0.030, 0.0118)], c1, s, col, m["brass"], r, 48)
    turn(n + "_cwrod", [(0.030, 0.0036), (0.128, 0.0036), (0.130, 0.0060), (0.135, 0.0060), (0.137, 0.0030)], c1, -s, col, m["steel"], r, 24)
    turn(n + "_cw", [(0.082, 0.010), (0.083, 0.0230), (0.086, 0.0255), (0.110, 0.0255), (0.113, 0.0230), (0.114, 0.010)], c1, -s, col, m["brass"], r, 64)
    star(n + "_cwk", 0.0050, 0.0005, 22, 0.0245, 0.034, c1 - s * 0.098, (0, 0, 1), col, m["brass"], r)
    e = e2f.empty(n + "_decc", c1 + s * 0.030, col)
    e.rotation_euler = s.to_track_quat("X", "Z").to_euler()
    P(e, r)
    turn(n + "_deccirc", [(0, 0.0255), (0.0026, 0.0255), (0.0030, 0.0250), (0.0030, 0.015)], (0, 0, 0), (1, 0, 0), col, m["silvered"], e, 96)
    pp.ticks(n + "_dgrad", 72, 0.0228, 0.0245, col, m["ink"], e, 0.00306, 0.00011, 6, 0.0030)
    # the tube: local X points at the Sun, local Y toward the camera, local Z up
    ota = e2f.empty(n + "_tube_axis", c1 + s * 0.070, col)
    ota.rotation_euler = Matrix((d, s, d.cross(s))).transposed().to_euler()
    P(ota, r)
    X = (1, 0, 0)
    turn(n + "_saddle", [(-0.041, 0.012), (-0.035, 0.012), (-0.033, 0.010), (-0.028, 0.010)], (0, 0, 0), (0, 1, 0), col, m["brass"], ota, 40)
    bx(n + "_cradle", (0.128, 0.0070, 0.020), (0, -0.0288, 0), col, m["brass"], ota, 0.0012)
    turn(n + "_tube", [(-0.200, 0.0240), (0.250, 0.0240)], (0, 0, 0), X, col, m["brass"], ota, 96)
    for i, x in enumerate((-0.050, 0.050)):                     # cradle bands with their screws
        pipe(f"{n}_band{i}", [(x - 0.006, 0.0238), (x - 0.006, 0.0262), (x - 0.005, 0.0268), (x + 0.005, 0.0268), (x + 0.006, 0.0262), (x + 0.006, 0.0238)], (0, 0, 0), X, col, m["brass_dull"], ota, 96)
        bx(f"{n}_ear{i}", (0.010, 0.010, 0.005), (x, 0, 0.0290), col, m["brass_dull"], ota, 0.0006)
        screw(f"{n}_bs{i}", (x, 0, 0.0315), (0, 0, 1), 0.0034, col, m["steel"], ota, 35 + 60 * i)
    for i, x in enumerate((-0.196, -0.110, 0.140, 0.246)):      # beads round the tube
        pipe(f"{n}_bead{i}", [(x - 0.0022, 0.0239), (x - 0.0018, 0.0250), (x, 0.0255), (x + 0.0018, 0.0250), (x + 0.0022, 0.0239)], (0, 0, 0), X, col, m["brass"], ota, 96)
    # objective cell and dew cap
    pipe(n + "_cell", [(0.244, 0.0238), (0.246, 0.0275), (0.249, 0.0290), (0.262, 0.0290), (0.264, 0.0302), (0.268, 0.0302), (0.270, 0.0290), (0.306, 0.0290), (0.308, 0.0304), (0.313, 0.0304),
                       (0.314, 0.0296), (0.314, 0.0268), (0.262, 0.0268), (0.260, 0.0238)], (0, 0, 0), X, col, m["brass"], ota, 96)
    turn(n + "_stop", [(0.2505, 0.0236), (0.2515, 0.0236)], (0, 0, 0), X, col, m["black"], ota, 48)
    turn(n + "_lens", [(0.262, 0.0266), (0.2650, 0.0266), (0.2672, 0.0215), (0.2688, 0.0145), (0.2696, 0.0072), (0.2699, 0)], (0, 0, 0), X, col, m["lens"], ota, 64)
    # tail piece, focuser, draw tube, eyepiece (profiles run toward the eye)
    B = (-1, 0, 0)
    turn(n + "_tail", [(0.196, 0.0240), (0.198, 0.0268), (0.205, 0.0268), (0.207, 0.0250), (0.211, 0.0215), (0.218, 0.0178), (0.224, 0.0168), (0.254, 0.0165), (0.256, 0.0185), (0.261, 0.0185), (0.263, 0.0165), (0.263, 0.0120)],
         (0, 0, 0), B, col, m["brass"], ota, 80)
    turn(n + "_draw", [(0.262, 0.0112), (0.292, 0.0112)], (0, 0, 0), B, col, m["brass"], ota, 64)
    pp.ticks(n + "_drawmarks", 1, 0, 0, col, m["ink"], ota)
    for i in range(12):
        pipe(f"{n}_mark{i}", [(0.2665 + i * 0.002 - 0.0001, 0.0111), (0.2665 + i * 0.002 - 0.0001, 0.01125), (0.2665 + i * 0.002 + 0.0001, 0.01125), (0.2665 + i * 0.002 + 0.0001, 0.0111)], (0, 0, 0), B, col, m["ink"], ota, 48)
    star(n + "_eyering", 0.0146, 0.0005, 60, 0.292, 0.299, (0, 0, 0), B, col, m["brass"], ota, 0.0002)
    pipe(n + "_eye", [(0.298, 0.0), (0.298, 0.0128), (0.306, 0.0122), (0.312, 0.0126), (0.318, 0.0150), (0.3205, 0.0156), (0.322, 0.0150), (0.3215, 0.0110), (0.3185, 0.0050), (0.3180, 0.0)], (0, 0, 0), B, col, m["ebonite"], ota, 64)
    glow, gs = e2f.mat_emission(n + "_eyeglow", (1.0, 0.88, 0.62), 6.0)
    turn(n + "_eyelens", [(0.3181, 0.0044), (0.3187, 0.0030), (0.3190, 0)], (0, 0, 0), B, col, glow, ota, 32)
    # rack and pinion
    bx(n + "_rack", (0.034, 0.0050, 0.0030), (-0.276, 0, -0.0122), col, m["brass_dull"], ota, 0.0003)
    for i in range(20):
        bx(f"{n}_rt{i}", (0.0007, 0.0050, 0.0010), (-0.2600 - i * 0.0016, 0, -0.0141), col, m["brass_dull"], ota, 0)
    bx(n + "_pbox", (0.018, 0.020, 0.011), (-0.240, 0, -0.0195), col, m["brass"], ota, 0.0012)
    tm.rod(n + "_paxle", (-0.240, -0.026, -0.0200), (-0.240, 0.026, -0.0200), 0.0020, col, m["steel"], ota, 16)
    for sg in (-1, 1):
        turn(f"{n}_pk{sg}", [(0.018, 0.003), (0.020, 0.0085), (0.0212, 0.0098), (0.0215, 0.0098)], (-0.240, 0, -0.0200), (0, sg, 0), col, m["brass"], ota, 48)
        star(f"{n}_pkn{sg}", 0.0104, 0.0006, 48, 0.0212, 0.0275, (-0.240, 0, -0.0200), (0, sg, 0), col, m["brass"], ota, 0.0002)
    # finder
    fz = 0.045
    turn(n + "_finder", [(-0.170, 0.0030), (-0.168, 0.0062), (-0.158, 0.0068), (-0.155, 0.0052), (-0.140, 0.0052), (-0.138, 0.0066), (-0.020, 0.0066), (-0.012, 0.0095), (-0.010, 0.0102), (0.008, 0.0102), (0.010, 0.0096)],
         (0, 0, fz), X, col, m["brass"], ota, 48)
    turn(n + "_flens", [(0.0095, 0.0084), (0.0104, 0.0084)], (0, 0, fz), X, col, m["black"], ota, 32)
    for i, x in enumerate((-0.125, -0.036)):
        pipe(f"{n}_fring{i}", [(x - 0.003, 0.0098), (x - 0.003, 0.0118), (x + 0.003, 0.0118), (x + 0.003, 0.0098)], (0, 0, fz), X, col, m["brass_dull"], ota, 48)
        bx(f"{n}_fleg{i}", (0.006, 0.006, 0.0115), (x, 0, 0.0290), col, m["brass_dull"], ota, 0.0005)
        for k in range(3):
            a = rad(90 + 120 * k)
            dr = V((0, math.cos(a), math.sin(a)))
            tm.rod(f"{n}_fs{i}{k}", V((x, 0, fz)) + dr * 0.0064, V((x, 0, fz)) + dr * 0.0165, 0.0010, col, m["steel"], ota, 10)
            star(f"{n}_fsk{i}{k}", 0.0026, 0.0003, 16, 0.0145, 0.0170, (x, 0, fz), dr, col, m["brass"], ota)
    # the card on its rod
    rz = -0.064
    tm.rod(n + "_crod", (0.030, 0, rz), (CARD_X + 0.004, 0, rz), 0.0032, col, m["brass"], ota, 24)
    turn(n + "_crodend", [(0, 0.0032), (0.001, 0.0050), (0.006, 0.0050), (0.008, 0.0025)], (0.030, 0, rz), X, col, m["brass"], ota, 24)
    for i, x in enumerate((0.000, -0.150)):
        pipe(f"{n}_cring{i}", [(x - 0.0045, 0.0238), (x - 0.0045, 0.0262), (x + 0.0045, 0.0262), (x + 0.0045, 0.0238)], (0, 0, 0), X, col, m["brass_dull"], ota, 80)
        turn(f"{n}_cpost{i}", [(0.0255, 0.0050), (0.028, 0.0034), (0.052, 0.0034), (0.055, 0.0060), (0.071, 0.0060), (0.073, 0.0045)], (x, 0, 0), (0, 0, -1), col, m["brass"], ota, 28)
        turn(f"{n}_cks{i}", [(0, 0.0018), (0.012, 0.0018)], (x, 0, rz), (0, 1, 0), col, m["steel"], ota, 12)
        star(f"{n}_ck{i}", 0.0056, 0.0005, 24, 0.0100, 0.0150, (x, 0, rz), (0, 1, 0), col, m["brass"], ota, 0.0002)
    bw = pp.SHEET + 0.012
    bx(n + "_board", (0.0070, bw, bw), (CARD_X - 0.0041, 0, 0), col, m["mahogany"], ota, 0.0014)
    cm = pp.mat_card()
    bx(n + "_card", (0.0009, pp.SHEET, pp.SHEET), (CARD_X, 0, 0), col, cm, ota, 0)
    bx(n + "_cshoe", (0.0110, 0.0200, 0.0120), (CARD_X + 0.0055, 0, rz), col, m["brass"], ota, 0.0010)
    for sy in (-1, 1):
        for sz in (-1, 1):
            c = bx(f"{n}_clip{sy}{sz}", (0.0012, 0.0200, 0.0062), (CARD_X + 0.0011, sy * 0.0665, sz * 0.0665), col, m["brass"], ota, 0.0003)
            c.rotation_euler = (rad(45 if sy == -sz else -45) + math.pi / 2 * 0, 0, 0)
            c.rotation_euler = (rad(-45 * sy * sz), 0, 0)
    # the faint cone of light
    L, seg = EYE_X - CARD_X - 0.0008, 96
    me = bpy.data.meshes.new(n + "_cone")
    vs = [(x, rr * math.cos(2 * math.pi * k / seg), rr * math.sin(2 * math.pi * k / seg)) for x, rr in ((0.0, 0.0042), (L, pp.DISK_R)) for k in range(seg)]
    me.from_pydata(vs, [], [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)])
    me.polygons.foreach_set("use_smooth", [True] * seg)
    gm = pp.mat_glow(n + "_conelight", (1.0, 0.84, 0.55), 0.30, "sun", 1.4, along=L)
    me.materials.append(gm)
    cone = P(e2f.link(bpy.data.objects.new(n + "_cone", me), col), ota)
    cone.location = (EYE_X + 0.001, 0, 0)
    cone.rotation_euler = (0, 0, math.pi)
    cone.visible_shadow = cone.visible_diffuse = cone.visible_glossy = False
    _mat_val(S, "flare", cm)
    _mat_val(S, "sun", cm, gm)
    set_val(S, "sun", 1.0)
    S["ota"] = ota
    S["card_at"] = _world(ota, (CARD_X, 0, 0))
    S["group_at"] = _world(ota, (CARD_X, pp.GROUP[0] / 1000, pp.GROUP[1] / 1000))
    S["eye_at"] = _world(ota, (EYE_X, 0, 0))
    S["pivot_at"] = _world(ota)
    S["card_normal"] = tuple(d)
    return S


# ----------------------------------------------------------------------------- the telegraph

BT = 0.024                    # the bench board's thickness: its top is z = BT
KEY_AT, SND_AT, RLY_AT, REG_AT = (-0.105, -0.120), (-0.130, 0.012), (-0.085, 0.130), (0.235, 0.020)
JARS = ((-0.335, -0.005), (-0.325, 0.125))
JAR_R, JAR_H = 0.043, 0.128
GAP, ARM = 0.0034, 0.030      # the key's open gap, and the contact's distance from the pivot


def _base(col, name, at, size, parent, posts=(), h=0.013):
    """A mahogany base with a molded edge on the board; returns its root (z = 0 is the top of the wood)."""
    m = pp.mats()
    r = tm.root_at(name, (at[0], at[1], h), 0.0, col, parent)
    bx(name + "_lo", (size[0], size[1], h * 0.45), (0, 0, -h + h * 0.225), col, m["mahogany"], r, 0.0012)
    bx(name + "_hi", (size[0] - 0.008, size[1] - 0.008, h * 0.62), (0, 0, -h * 0.31), col, m["mahogany"], r, 0.0022)
    for i, (x, y) in enumerate(posts):
        post(f"{name}_post{i}", (x, y, 0), col, r)
    return r


def _key(T, col, root):
    m, n = pp.mats(), "key"
    r = _base(col, n, KEY_AT, (0.158, 0.070), root, ((0.064, 0.022), (0.064, -0.022)))
    bx(n + "_plate", (0.104, 0.036, 0.0030), (-0.006, 0, 0.0015), col, m["brass"], r, 0.0007)
    for i, (x, y) in enumerate(((-0.052, 0.013), (-0.052, -0.013), (0.040, 0.013), (0.040, -0.013))):
        screw(f"{n}_sc{i}", (x, y, 0.0030), (0, 0, 1), 0.0030, col, m["steel"], r, 20 + 47 * i)
    px, pz = 0.012, 0.0265
    for sy in (-1, 1):                                          # trunnions with pointed screws and lock nuts
        xz_plate(f"{n}_tr{sy}", [(px - 0.0085, 0.003), (px + 0.0085, 0.003), (px + 0.0050, 0.012), (px + 0.0048, pz + 0.003), (px + 0.0028, pz + 0.0062), (px - 0.0028, pz + 0.0062), (px - 0.0048, pz + 0.003), (px - 0.0050, 0.012)],
                 sy * 0.0135 - 0.0024, sy * 0.0135 + 0.0024, col, m["brass"], r, 0.0006)
        turn(f"{n}_ts{sy}", [(-0.006, 0.0005), (-0.003, 0.0019), (0.0115, 0.0019)], (px, sy * 0.0135, pz), (0, sy, 0), col, m["steel"], r, 20)
        star(f"{n}_tn{sy}", 0.0046, 0.0004, 26, 0.0045, 0.0068, (px, sy * 0.0135, pz), (0, sy, 0), col, m["brass"], r)
        star(f"{n}_th{sy}", 0.0052, 0.0005, 28, 0.0095, 0.0135, (px, sy * 0.0135, pz), (0, sy, 0), col, m["brass"], r, 0.0002)
    lev = e2f.empty(n + "_lever", (px, 0, pz), col)
    P(lev, r)
    lev.empty_display_size = 0.01
    top, bot = [], []
    for i in range(33):                                         # a camelback lever
        x = -0.076 + 0.122 * i / 32
        z = 0.0075 * math.exp(-((x + 0.014) / 0.020) ** 2) - 0.0040 * (1 - tm.smoothstep(-0.066, -0.030, x))
        th = 0.0026 + 0.0012 * math.exp(-(x / 0.012) ** 2)
        top.append((x, z + th))
        bot.append((x, z - th))
    xz_plate(n + "_bar", bot + top[::-1], -0.0042, 0.0042, col, m["brass"], lev, 0.0007)
    turn(n + "_axle", [(-0.0098, 0.0012), (-0.0085, 0.0036), (0.0085, 0.0036), (0.0098, 0.0012)], (0, 0, 0), (0, 1, 0), col, m["steel"], lev, 24)
    kx = -0.0665                                                # the ebonite knob
    turn(n + "_stem", [(-0.0068, 0.0030), (-0.0060, 0.0036), (0.002, 0.0036)], (kx, 0, 0), (0, 0, 1), col, m["brass"], lev, 24)
    turn(n + "_knob", [(-0.0008, 0.0060), (0.0, 0.0165), (0.0014, 0.0172), (0.0028, 0.0165), (0.0036, 0.0125), (0.0054, 0.0088), (0.0086, 0.0086), (0.0108, 0.0112), (0.0128, 0.0126), (0.0146, 0.0122), (0.0156, 0.0100), (0.0152, 0.0045), (0.0150, 0)],
         (kx, 0, 0), (0, 0, 1), col, m["ebonite"], lev, 64)
    # contacts: hammer under the lever, anvil on an insulated post, both tipped with platinum
    cz = 0.0195                                                 # the hammer's face when the key is open
    lz = cz - pz
    turn(n + "_ham", [(0, 0.0014), (0.0003, 0.0019), (0.0020, 0.0019)], (-ARM, 0, lz), (0, 0, 1), col, m["platinum"], lev, 28)
    turn(n + "_hams", [(0.0020, 0.0028), (0.0026, 0.0031), (0.0050, 0.0031), (0.0056, 0.0026), (0.0130, 0.0026)], (-ARM, 0, lz), (0, 0, 1), col, m["brass"], lev, 32)
    star(n + "_hamn", 0.0045, 0.0004, 24, 0.0052, 0.0072, (-ARM, 0, lz), (0, 0, 1), col, m["brass"], lev)
    ax_, at = px - ARM, cz - GAP
    pipe(n + "_ins", [(0.0030, 0.0), (0.0030, 0.0086), (0.0050, 0.0086), (0.0058, 0.0076), (0.0058, 0.0)], (ax_, 0, 0), (0, 0, 1), col, m["ebonite"], r, 40)
    turn(n + "_anv", [(0.0058, 0.0056), (0.0080, 0.0056), (0.0088, 0.0046), (0.0096, 0.0034), (at - 0.0022, 0.0031), (at - 0.0018, 0.0025)], (ax_, 0, 0), (0, 0, 1), col, m["brass"], r, 40)
    turn(n + "_anvp", [(at - 0.0018, 0.0019), (at - 0.0004, 0.0019), (at, 0.0014)], (ax_, 0, 0), (0, 0, 1), col, m["platinum"], r, 28)
    # return spring, and the stop screw at the back
    pp.helix(n + "_spring", 0.0030, 0.00042, 0.0205, 7, (px - 0.0125, 0, 0.0030), col, m["steel"], r)
    turn(n + "_stop", [(-0.0145, 0.0012), (-0.0140, 0.0019), (0.0085, 0.0019)], (0.0365, 0, 0), (0, 0, 1), col, m["steel"], lev, 20)
    star(n + "_stopn", 0.0044, 0.0004, 24, 0.0028, 0.0048, (0.0365, 0, 0), (0, 0, 1), col, m["brass"], lev)
    star(n + "_stoph", 0.0062, 0.0006, 30, 0.0080, 0.0120, (0.0365, 0, 0), (0, 0, 1), col, m["brass"], lev, 0.0002)
    turn(n + "_rest", [(0.0030, 0.0046), (0.0100, 0.0040), (pz - 0.0145, 0.0034)], (px + 0.0365, 0, 0), (0, 0, 1), col, m["brass"], r, 28)
    T["key"], T["key_root"] = lev, r
    a, b = V((ax_, 0, at)), V((ax_, 0, cz))
    T["gap"] = (r, a, b)
    T["at"]["contact"] = _world(r, (a + b) / 2)


def _sounder(T, col, root):
    m, n = pp.mats(), "snd"
    r = _base(col, n, SND_AT, (0.128, 0.076), root, ((0.054, 0.027), (0.054, -0.027)))
    bx(n + "_plate", (0.096, 0.050, 0.0026), (-0.010, 0, 0.0013), col, m["brass"], r, 0.0006)
    for sy in (-1, 1):
        coil(f"{n}_coil{sy}", (0.004, sy * 0.0142, 0.0026), (0, 0, 1), 0.0125, 0.034, col, r)
    px, pz = 0.034, 0.0445
    for sy in (-1, 1):
        xz_plate(f"{n}_tr{sy}", [(px - 0.008, 0.0026), (px + 0.008, 0.0026), (px + 0.0042, 0.012), (px + 0.0040, pz + 0.004), (px, pz + 0.0062), (px - 0.0040, pz + 0.004), (px - 0.0042, 0.012)],
                 sy * 0.0115 - 0.002, sy * 0.0115 + 0.002, col, m["brass"], r, 0.0006)
        star(f"{n}_th{sy}", 0.0046, 0.0004, 26, 0.002, 0.0060, (px, sy * 0.0115, pz), (0, sy, 0), col, m["brass"], r, 0.0002)
    lev = e2f.empty(n + "_arm", (px, 0, pz), col)
    P(lev, r)
    bar(n + "_bar", (0.012, 0, 0.0), (-0.084, 0, 0.0), 0.0070, 0.0062, col, m["brass"], lev, 0.0008)
    turn(n + "_axle", [(-0.0092, 0.0014), (-0.008, 0.0040), (0.008, 0.0040), (0.0092, 0.0014)], (0, 0, 0), (0, 1, 0), col, m["steel"], lev, 24)
    bx(n + "_arma", (0.0125, 0.0440, 0.0036), (0.004 - px, 0, -0.0044), col, m["iron"], lev, 0.0006)
    screw(n + "_armas", (0.004 - px, 0, 0.0031), (0, 0, 1), 0.0030, col, m["steel"], lev, 70)
    sx = -0.046                                                 # the sounding frame with its two stop screws
    xz = [(sx - 0.0060, 0.0026), (sx + 0.0060, 0.0026), (sx + 0.0045, 0.010), (sx + 0.0045, 0.062), (sx - 0.0045, 0.062), (sx - 0.0045, 0.010)]
    xz_plate(n + "_anvil", xz, 0.0085, 0.0125, col, m["brass"], r, 0.0006)
    for i, z in enumerate((0.0335, 0.0590)):
        bx(f"{n}_an{i}", (0.0090, 0.0170, 0.0052), (sx, 0.0020, z), col, m["brass"], r, 0.0008)
        sg = 1 if i else -1
        tip = 0.0496 if i else 0.0378                           # the two faces the arm beats between
        turn(f"{n}_as{i}", [(0, 0.0012), (0.0008, 0.0018), (0.0175, 0.0018)], (sx, 0, tip), (0, 0, sg), col, m["steel"], r, 20)
        star(f"{n}_ah{i}", 0.0050, 0.0005, 26, 0.0145, 0.0185, (sx, 0, tip), (0, 0, sg), col, m["brass"], r, 0.0002)
    T["sounder"], T["at"]["sounder"] = lev, _world(r, (-0.02, 0, 0.045))


SND_UP, SND_DOWN = 1.35, -2.0             # degrees: the arm at the upper stop and at the lower stop
RLY_OPEN, RLY_SHUT = 2.2, -2.2


def _relay(T, col, root):
    m, n = pp.mats(), "rly"
    r = _base(col, n, RLY_AT, (0.140, 0.074), root, ((0.060, 0.026), (0.060, -0.026), (-0.060, 0.026), (-0.060, -0.026)))
    bx(n + "_plate", (0.092, 0.046, 0.0026), (-0.002, 0, 0.0013), col, m["brass"], r, 0.0006)
    for sy in (-1, 1):
        coil(f"{n}_coil{sy}", (-0.043, sy * 0.0140, 0.0195), (1, 0, 0), 0.0125, 0.044, col, r)
    bx(n + "_yoke", (0.0050, 0.046, 0.0300), (-0.0458, 0, 0.0170), col, m["iron"], r, 0.0008)
    lev = e2f.empty(n + "_arm", (0.0100, 0, 0.0070), col)
    P(lev, r)
    bx(n + "_armb", (0.0026, 0.0060, 0.0440), (0, 0, 0.0220), col, m["brass"], lev, 0.0005)
    bx(n + "_armi", (0.0030, 0.0420, 0.0110), (-0.0028, 0, 0.0125), col, m["iron"], lev, 0.0005)
    for sy in (-1, 1):
        bx(f"{n}_tr{sy}", (0.0100, 0.0040, 0.0110), (0.0100, sy * 0.0075, 0.0080), col, m["brass"], r, 0.0008)
    for i, x in enumerate((0.0290, -0.0060)):                   # contact pillars either side of the arm's top
        sg = 1 if x > 0.01 else -1
        if sg > 0:
            turn(f"{n}_pil{i}", [(0.0026, 0.0056), (0.005, 0.0040), (0.040, 0.0036), (0.042, 0.0052), (0.052, 0.0052), (0.0535, 0.0040)], (x, 0, 0), (0, 0, 1), col, m["brass"], r, 32)
            turn(f"{n}_ps{i}", [(0, 0.0010), (0.0008, 0.0016), (0.0290, 0.0016)], (0.0136, 0, 0.0470), (1, 0, 0), col, m["steel"], r, 18)
            star(f"{n}_ph{i}", 0.0050, 0.0005, 26, 0.0265, 0.0310, (0.0136, 0, 0.0470), (1, 0, 0), col, m["brass"], r, 0.0002)
    T["relay"], T["at"]["relay"] = lev, _world(r, (0, 0, 0.03))


def _register(T, col, root):
    """The clockwork register: gears in front of a brass frame, the reel above, the tape through the rollers."""
    m, n = pp.mats(), "reg"
    r = _base(col, n, REG_AT, (0.196, 0.108), root, ((0.086, -0.042), (0.086, 0.042)), 0.016)
    oz = 0.016                                                  # the base's top above the board
    out = [(-0.066, 0), (-0.046, 0), (-0.042, 0.012), (-0.030, 0.020), (0.030, 0.020), (0.042, 0.012), (0.046, 0), (0.066, 0), (0.062, 0.012), (0.058, 0.060), (0.046, 0.082), (0.020, 0.092), (-0.030, 0.094), (-0.050, 0.090),
           (-0.090, 0.088), (-0.094, 0.080), (-0.092, 0.050), (-0.084, 0.046), (-0.062, 0.044), (-0.060, 0.012)]
    for sy in (-1, 1):
        xz_plate(f"{n}_fr{sy}", out, sy * 0.0210 - 0.0016, sy * 0.0210 + 0.0016, col, m["brass"], r, 0.0006)
    for i, (x, z) in enumerate(((-0.056, 0.012), (0.056, 0.012), (0.044, 0.074), (-0.044, 0.084))):   # pillars
        tm.rod(f"{n}_pi{i}", (x, -0.021, z), (x, 0.021, z), 0.0030, col, m["brass"], r, 20)
        screw(f"{n}_pis{i}", (x, -0.0226, z), (0, -1, 0), 0.0036, col, m["steel"], r, 25 + 40 * i)
    T["wheels"] = []

    def wheel(nm, x, z, y, rr, teeth, ratio, spokes=5):
        e = e2f.empty(f"{n}_{nm}", (x, y, z), col)
        P(e, r)
        e.empty_display_size = 0.01
        d = min(0.0022, 2.2 * rr / teeth)
        pts = [((rr if (i % 4) in (0, 1) else rr - d) * math.cos(2 * math.pi * i / (teeth * 4)), (rr if (i % 4) in (0, 1) else rr - d) * math.sin(2 * math.pi * i / (teeth * 4))) for i in range(teeth * 4)]
        ri, k = rr * 0.76, teeth * 4
        import bmesh
        bm = bmesh.new()
        ro = [[bm.verts.new((a, yy, b)) for a, b in pts] for yy in (-0.0012, 0.0012)]
        rn = [[bm.verts.new((ri * math.cos(2 * math.pi * i / k), yy, ri * math.sin(2 * math.pi * i / k))) for i in range(k)] for yy in (-0.0012, 0.0012)]
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((ro[0][i], ro[0][j], rn[0][j], rn[0][i]))
            bm.faces.new((ro[1][j], ro[1][i], rn[1][i], rn[1][j]))
            bm.faces.new((ro[0][j], ro[0][i], ro[1][i], ro[1][j]))
            bm.faces.new((rn[0][i], rn[0][j], rn[1][j], rn[1][i]))
        P(e2f._finish(f"{n}_{nm}_rim", bm, col, 30, 0.0, [m["brass"]]), e)
        for i in range(spokes):
            a = 2 * math.pi * i / spokes
            bar(f"{n}_{nm}_sp{i}", (0, 0, 0), (ri * 1.03 * math.cos(a), 0, ri * 1.03 * math.sin(a)), 0.0020, rr * 0.13, col, m["brass"], e, 0.0002, "Y").rotation_euler = (0, -a, 0)
        turn(f"{n}_{nm}_hub", [(-0.0026, rr * 0.20), (0.0026, rr * 0.20)], (0, 0, 0), (0, -1, 0), col, m["brass"], e, 28)
        turn(f"{n}_{nm}_arb", [(-0.006, 0.0018), (0.0050, 0.0018), (0.0056, 0.0010)], (0, 0, 0), (0, -1, 0), col, m["steel"], e, 18)
        T["wheels"].append((e, ratio))
        return e

    big = wheel("w0", 0.026, 0.052, -0.0275, 0.0300, 72, -1.0, 6)
    wheel("w1", -0.0135, 0.0570, -0.0275, 0.0105, 24, 30 / 10.5, 4)
    wheel("w2", -0.0135, 0.0570, -0.0325, 0.0190, 54, 30 / 10.5, 5)
    wheel("w3", -0.0400, 0.0670, -0.0325, 0.0095, 26, -30 / 10.5 * 2, 4)
    # the winding key on the great wheel's arbor
    turn(n + "_wk", [(0, 0.0034), (0.014, 0.0034), (0.015, 0.0046), (0.019, 0.0046), (0.020, 0.0030)], (0, -0.003, 0), (0, -1, 0), col, m["brass"], big, 24)
    turn(n + "_wt", [(-0.0170, 0.0020), (-0.0160, 0.0036), (-0.0100, 0.0030), (0, 0.0024), (0.0100, 0.0030), (0.0160, 0.0036), (0.0170, 0.0020)], (0, -0.0200, 0), (1, 0, 0), col, m["brass"], big, 24)
    # the rollers that pull the tape, at the left end
    tz = 0.0690
    T["rollers"] = []
    for i, (z, rr) in enumerate(((tz + 0.0082, 0.0080), (tz - 0.0082, 0.0080))):
        e = e2f.empty(f"{n}_roll{i}", (-0.082, 0, z), col)
        P(e, r)
        star(f"{n}_ro{i}", rr, 0.00025, 60, -0.0185, 0.0185, (0, 0, 0), (0, 1, 0), col, m["steel"], e)
        star(f"{n}_rk{i}", 0.0072, 0.0006, 30, 0.0225, 0.0290, (0, 0, 0), (0, -1, 0), col, m["brass"], e, 0.0002)
        T["rollers"].append((e, 1 if i else -1))
    # the magnet and the lever with the marking point, between the plates under the tape
    coil(n + "_mag", (0.012, 0.0, 0.004), (0, 0, 1), 0.0115, 0.030, col, r)
    bar(n + "_lever", (0.030, 0, 0.0385), (-0.074, 0, 0.0480), 0.0060, 0.0040, col, m["brass"], r, 0.0006)
    turn(n + "_point", [(0, 0.0022), (0.008, 0.0022), (0.0165, 0.0006)], (-0.0700, 0, 0.0480), (0, 0, 1), col, m["steel"], r, 16)
    # the reel on its bracket
    rx, rzz = 0.020, 0.154
    bar(n + "_brk", (rx, 0.0245, 0.070), (rx, 0.0245, rzz + 0.006), 0.0120, 0.0040, col, m["brass"], r, 0.0008).rotation_euler = (0, -math.pi / 2, math.pi / 2)
    tm.rod(n + "_raxle", (rx, 0.0290, rzz), (rx, -0.0205, rzz), 0.0026, col, m["steel"], r, 18)
    reel = e2f.empty(n + "_reel", (rx, 0, rzz), col)
    P(reel, r)
    turn(n + "_roll", [(-0.0104, 0.0440), (0.0104, 0.0440)], (0, 0, 0), (0, 1, 0), col, m["spool"], reel, 96)
    pp.pipe(n + "_core", [(-0.0140, 0.0030), (-0.0140, 0.0120), (0.0140, 0.0120), (0.0140, 0.0030)], (0, 0, 0), (0, 1, 0), col, m["mahogany"], reel, 40)
    for sy in (-1, 1):
        pp.pipe(f"{n}_rim{sy}", [(sy * 0.0118 - 0.0011, 0.0465), (sy * 0.0118 - 0.0011, 0.0525), (sy * 0.0118 + 0.0011, 0.0525), (sy * 0.0118 + 0.0011, 0.0465)], (0, 0, 0), (0, 1, 0), col, m["brass"], reel, 96)
        for i in range(6):
            a = math.pi * i / 3
            o = bx(f"{n}_rs{sy}{i}", (0.0400, 0.0018, 0.0048), (0.0290 * math.cos(a), sy * 0.0118, 0.0290 * math.sin(a)), col, m["brass"], reel, 0.0004)
            o.rotation_euler = (0, -a, 0)
    star(n + "_rnut", 0.0058, 0.0006, 26, 0.0150, 0.0205, (0, 0, 0), (0, -1, 0), col, m["brass"], reel, 0.0002)
    T["reel"] = reel
    # tape: down from the reel, round a guide, between the rollers, over the board and into a loose coil
    X0, Y0 = REG_AT
    blank = pp.mat_tape("", blank=True, s_burn=9.0)
    tm.rod(n + "_guide", (0.068, -0.021, tz + oz - 0.0045 - oz), (0.068, 0.021, tz - 0.0045), 0.0040, col, m["steel"], r, 24)
    for sy in (-1, 1):
        bx(f"{n}_gl{sy}", (0.0200, 0.0032, 0.0110), (0.0620, sy * 0.0210, tz - 0.0045), col, m["brass"], r, 0.0008)
    pp.ribbon(n + "_feed", [(rx + 0.0441, rzz), (rx + 0.0470, rzz - 0.020), (0.0705, tz + 0.036), (0.0728, tz + 0.006), (0.0700, tz - 0.0004), (0.0640, tz), (0.0400, tz), (0.0, tz), (-0.082, tz)], 0, pp.TAPE_W, col, blank, r, 160)
    zt = tz + oz                                                # above the board
    e0 = X0 - 0.082
    path = [(e0, zt), (e0 - 0.014, zt), (e0 - 0.030, zt - 0.0050), (e0 - 0.046, zt - 0.0190), (e0 - 0.060, zt - 0.0380), (e0 - 0.075, zt - 0.0590), (e0 - 0.093, 0.0095), (e0 - 0.112, 0.0016), (e0 - 0.135, 0.0006)]
    cx, R0 = e0 - 0.158, 0.0270
    turns = 3.3
    for i in range(int(turns * 20) + 1):
        ph = 2 * math.pi * i / 20
        R = R0 - 0.0026 * ph / (2 * math.pi) * (1 + 0.25 * math.sin(ph * 0.7))
        path.append((cx - R * math.sin(ph), 0.0006 + R0 - R * math.cos(ph) - 0.10 * (R0 - R)))
    s_at = 0.0
    _, line, length = pp.ribbon("tape_probe", path, Y0, pp.TAPE_W, col, blank, root, 600)
    bpy.data.objects.remove(bpy.data.objects["tape_probe"])
    fi = min((i for i in range(len(line) // 3)), key=lambda i: abs(line[i].x - (e0 - 0.050)))
    s_at = length * fi / 600
    mt = pp.mat_tape(REPLY, s_burn=s_at)
    pp.ribbon("tape", path, Y0, pp.TAPE_W, col, mt, root, 600)
    _mat_val(T, "feed", mt, blank)
    _mat_val(T, "scorch", mt)
    # the flame
    fl = pp.mat_flame()
    fp = line[fi]
    b = bx("flame", (0.052, 0.044, 0.070), (0, 0, 0.0345), col, fl, None, 0)
    b.data.transform(Matrix.Translation((0, 0, 0.0345)))
    b.location = (fp.x + 0.001, fp.y - 0.003, fp.z - 0.0015)
    P(b, root)
    b.visible_shadow = b.visible_diffuse = False
    _mat_val(T, "flame", fl)
    _mat_val(T, "flame_time", fl)
    sm = pp.mat_smoke()
    b = bx("smoke", (0.090, 0.064, 0.150), (0, 0, 0), col, sm, None, 0)
    b.data.transform(Matrix.Translation((0, 0, 0.075)))
    b.location = (fp.x + 0.002, fp.y, fp.z + 0.003)
    P(b, root)
    b.visible_shadow = b.visible_diffuse = b.visible_glossy = False
    _mat_val(T, "smoke", sm)
    _mat_val(T, "smoke_time", sm)
    li = _lamp(T, "flame_light", (fp.x, fp.y - 0.004, fp.z + 0.026), 0.55, (1.0, 0.46, 0.14), 0.007, col, root)
    T["lights"]["flame"] = [(li, 0.55)]
    T["at"].update(register=_world(r, (0, 0, 0.08)), flame=_world(root, fp + V((0, 0, 0.012))), tape=_world(root, (e0 - 0.108, Y0, 0.004)), coil=_world(root, (cx, Y0, 0.027)))


def _jar(col, i, at, root):
    """A glass battery jar: a rolled copper sheet, a zinc rod hung from an oak bar, blue liquid."""
    m, n = pp.mats(), f"jar{i}"
    r = tm.root_at(n, (*at, 0.0), 14.0 - 31.0 * i, col, root)
    R, H = JAR_R, JAR_H
    pipe(n + "_glass", [(0, 0), (0, R - 0.003), (0.0012, R - 0.0008), (0.004, R), (H * 0.90, R), (H * 0.94, R + 0.0004), (H * 0.965, R + 0.0022), (H * 0.985, R + 0.0024), (H, R + 0.0006), (H, R - 0.0016), (H * 0.97, R - 0.0030), (0.0075, R - 0.0032), (0.0055, R - 0.007), (0.0050, 0)],
         (0, 0, 0), (0, 0, 1), col, m["glass"], r, 96)
    LH = H * 0.76
    lq = pp.cached("pd_liquid", lambda: pp._liquid("pd_liquid", LH))
    bm_o = tm.vlathe  # noqa: F841 (the liquid is built standing, so object Z is its height)
    o = _standing(n + "_liq", [(0.0052, 0), (0.0054, R - 0.0068), (0.0075, R - 0.0033), (LH, R - 0.0033), (LH, 0)], 64, col, lq, r)
    o.visible_shadow = False
    # copper: a sheet rolled into a cylinder, open toward the front
    import bmesh
    bm = bmesh.new()
    k, a0, a1 = 48, rad(-15), rad(195)
    rings = []
    for rr, z in ((0.0290, 0.009), (0.0290, H * 0.86), (0.0282, H * 0.86), (0.0282, 0.009)):
        rings.append([bm.verts.new((rr * math.cos(a0 + (a1 - a0) * j / k), rr * math.sin(a0 + (a1 - a0) * j / k), z)) for j in range(k + 1)])
    for q in range(4):
        for j in range(k):
            bm.faces.new((rings[q][j], rings[q][j + 1], rings[(q + 1) % 4][j + 1], rings[(q + 1) % 4][j]))
    for j in (0, k):
        bm.faces.new([rg[j] for rg in rings])
    P(e2f._finish(n + "_cu", bm, col, 30, 0.0, [m["copper"]]), r)
    bx(n + "_strap", (0.0014, 0.0090, H * 0.42), (0.0278, 0, H * 0.99), col, m["copper"], r, 0.0003)
    # zinc rod through an oak bar across the mouth
    bx(n + "_bar", (0.100, 0.0170, 0.0085), (0, 0, H + 0.0043), col, m["oak"], r, 0.0012)
    turn(n + "_zn", [(0.014, 0.0055), (0.0155, 0.0072), (H + 0.004, 0.0072)], (0, 0, 0), (0, 0, 1), col, m["zinc"], r, 32)
    turn(n + "_znn", [(H + 0.0084, 0.0082), (H + 0.0110, 0.0082), (H + 0.0118, 0.0066), (H + 0.0118, 0.0026), (H + 0.0260, 0.0026), (H + 0.0264, 0.0018)], (0, 0, 0), (0, 0, 1), col, m["brass"], r, 28)
    turn(n + "_cun", [(H + 0.0084, 0.0070), (H + 0.0102, 0.0070), (H + 0.0110, 0.0056), (H + 0.0110, 0.0026), (H + 0.0260, 0.0026), (H + 0.0264, 0.0018)], (0.0330, 0, 0), (0, 0, 1), col, m["brass"], r, 28)
    bpy.context.view_layer.update()
    top = H + 0.0125
    # terminals in the board's coordinates
    q = r.rotation_euler.to_matrix()
    return V((*at, 0)) + q @ V((0, 0, top)), V((*at, 0)) + q @ V((0.0330, 0, top))


def _standing(name, prof, seg, col, mat, parent):
    """A turned solid whose own Z axis is up (profile (z, r) from bottom to top, both ends on the axis)."""
    import bmesh
    bm = bmesh.new()
    rings = [[bm.verts.new((0, 0, z))] if rr < 1e-6 else [bm.verts.new((rr * math.cos(2 * math.pi * k / seg), rr * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)] for z, rr in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            if len(a) == 1:
                bm.faces.new((a[0], b[k], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[j], b[0]))
            else:
                bm.faces.new((a[k], a[j], b[j], b[k]))
    return P(e2f._finish(name, bm, col, 40, 0.0, [mat]), parent)


def _clip(col, name, parent):
    """The brass end of a battery lead: a split sleeve with a thumbscrew. Origin at its foot, the wire leaves on top."""
    m = pp.mats()
    e = e2f.empty(name, (0, 0, 0), col)
    e.rotation_mode = "QUATERNION"
    e.empty_display_size = 0.005
    P(e, parent)
    pipe(name + "_sl", [(0, 0.0029), (0, 0.0052), (0.0010, 0.0056), (0.0100, 0.0056), (0.0110, 0.0050), (0.0110, 0.0029)], (0, 0, 0), (0, 0, 1), col, m["brass"], e, 28)
    turn(name + "_cap", [(0.0108, 0.0044), (0.0145, 0.0038), (0.0185, 0.0027)], (0, 0, 0), (0, 0, 1), col, m["brass"], e, 24)
    turn(name + "_ts", [(0.004, 0.0015), (0.0105, 0.0015)], (0, 0, 0.0055), (0, -1, 0), col, m["steel"], e, 14)
    star(name + "_tk", 0.0044, 0.0004, 22, 0.0095, 0.0130, (0, 0, 0.0055), (0, -1, 0), col, m["brass"], e, 0.0002)
    return e


# ............................................................................. sparks

VARIANTS = 6


def _site(T, col, name, parent, center, mains, reach, forks, core, halo_r, watts, embers=0, seed=1, floor=0.0036):
    """One place that arcs: VARIANTS different discharges (one or two show at a time), a soft halo and its lights.
    mains = a function (rnd) -> [(points, thickness)] that draws one discharge's main paths."""
    rnd = random.Random(seed)
    hot = pp.mat_glow(f"pd_{name}_core", (0.80, 0.89, 1.0), 60.0, "spark", 0.0)
    sheath = pp.mat_glow(f"pd_{name}_sheath", (0.22, 0.42, 1.0), 1.5, "spark", 2.0)
    halo = pp.mat_glow(f"pd_{name}_halo", (0.26, 0.45, 1.0), 0.40, "spark", 9.0)
    ember = pp.mat_glow(f"pd_{name}_ember", (1.0, 0.42, 0.09), 26.0, "spark", 0.0)
    shows = []
    for k in range(VARIANTS):
        ms = mains(rnd)
        paths = list(ms)
        for pts, _ in ms:
            paths += pp.branches(rnd, pts, forks, reach, floor=floor)
        objs = [pp.lines(f"{name}{k}_core", paths, core, col, hot, parent, res=2), pp.lines(f"{name}{k}_glow", paths, core * 7.5, col, sheath, parent, res=3)]
        if embers:                                              # white-hot bits of brass thrown out, drawn as short streaks
            em = []
            for _ in range(embers):
                an, up = rnd.uniform(0, 2 * math.pi), rnd.uniform(-0.1, 1.0)
                v0 = V((math.cos(an), math.sin(an) * 0.8, up)) * rnd.uniform(0.25, 0.75)
                t0 = rnd.uniform(0.004, 0.050)
                q = [center + v0 * t + V((0, 0, -4.9 * t * t)) for t in (t0, t0 + 0.0022, t0 + 0.0044)]
                if q[-1].z > 0.003:
                    em.append((q, rnd.uniform(0.5, 1.0)))
            if em:
                objs.append(pp.lines(f"{name}{k}_ember", em, 0.00016, col, ember, parent, taper=False))
        shows.append(objs)
    h = tm.ball(f"{name}_halo", halo_r, center, col, halo, 40, parent)
    h.visible_shadow = h.visible_diffuse = h.visible_glossy = False
    blue = _lamp(T, f"{name}_blue", center + V((0, -0.0050, 0.002)), watts, (0.42, 0.60, 1.0), 0.0016, col, parent)
    warm = _lamp(T, f"{name}_warm", center + V((0.002, -0.012, 0.012)), watts, (1.0, 0.50, 0.17), 0.0060, col, parent)
    mats_ = [hot, sheath, halo] + ([ember] if embers else [])
    _mat_val(T, "spark", *mats_)
    lights = [(blue, watts), (warm, watts * 0.85)]
    T["lights"].setdefault("spark", []).extend(lights)
    T["sites"][name] = {"socks": [m.node_tree.nodes["spark"].outputs[0] for m in mats_], "lights": lights, "shows": shows, "halo": h}


def _sparks(T, col, board):
    """The five places that arc: the key's gap, and across the line terminals of the key, sounder, relay and register."""
    c = bpy.context.scene.cycles
    c.transparent_max_bounces = max(c.transparent_max_bounces, 32)
    T["sites"] = {}
    r, a, b = T["gap"]
    mid = (a + b) / 2

    def gap(rnd):
        out = []
        for _ in range(3):                                      # tight ones between the platinum tips
            an = rnd.uniform(math.pi * 0.95, math.pi * 2.05)
            o = V((math.cos(an), math.sin(an), 0))
            out.append((pp.bolt(rnd, a + o * 0.0013 - V((0, 0, 0.0003)), b + o * 0.0014 + V((0, 0, 0.0002)), 0.10, 5, o * rnd.uniform(0.0006, 0.0020)), 1.0))
        for sg in rnd.choice(((1,), (-1,), (-1, 1))):           # long ones that miss the anvil and strike the plate
            top = b + V((sg * 0.0040, -0.0022, 0.0062))
            foot = V((a.x + sg * rnd.uniform(0.011, 0.019), rnd.uniform(-0.016, -0.009), 0.0031))
            out.append((pp.bolt(rnd, top, foot, 0.085, 6, V((sg * 0.0045, -0.0030, 0.0015))), 0.95))
        return out

    _site(T, col, "key", r, mid, gap, 0.0090, 4, 0.000085, 0.037, 0.12, 16, 11)

    def across(p, q, plate):
        def f(rnd):
            j = lambda k=0.0012: V((rnd.uniform(-k, k), rnd.uniform(-k, k), rnd.uniform(-k, k)))  # noqa: E731
            out = [(pp.bolt(rnd, p + j(), q + j(), 0.095, 6, V((0.004, -0.001, rnd.uniform(0.004, 0.011)))), 1.0)]
            out.append((pp.bolt(rnd, (p if rnd.random() < 0.5 else q) + j(), plate + j(0.003), 0.12, 6, V((0, -0.002, 0.004))), 0.9))
            return out
        return f

    top = 0.013 + 0.0150
    for i, (nm, at_, x, dy, px, pz, h) in enumerate((("post_key", KEY_AT, 0.064, 0.022, 0.044, 0.016, top), ("post_snd", SND_AT, 0.054, 0.027, 0.036, 0.0156, top),
                                                     ("post_rly", RLY_AT, 0.060, 0.026, 0.042, 0.0156, top), ("post_reg", REG_AT, 0.086, 0.042, 0.064, 0.020, top + 0.003))):
        p, q = V((at_[0] + x, at_[1] - dy, h)), V((at_[0] + x, at_[1] + dy, h))
        _site(T, col, nm, board, (p + q) / 2 + V((0, -dy * 0.6, 0.004)), across(p, q, V((at_[0] + px, at_[1] - 0.014, pz))), 0.0130, 4, 0.000115, 0.042, 0.085, 7, 20 + i, 0.0170)
    show_sparks(T, 0)


def show_sparks(T, n, frame=None, level=None, sites=None, rnd=None):
    """Pose the discharges: number n picks each place's variant; level (0..1) also sets their light."""
    for i, (nm, S) in enumerate(T["sites"].items()):
        on = sites is None or nm in sites
        pick = {(n * (i + 1) + 2 * i) % VARIANTS}
        if rnd:
            pick = {rnd.randrange(VARIANTS)} | ({rnd.randrange(VARIANTS)} if rnd.random() < 0.3 else set())
        for k, objs in enumerate(S["shows"]):
            for o in objs:
                o.hide_render = not (on and k in pick)
                if frame is not None:
                    o.keyframe_insert("hide_render", frame=frame)
        if level is None:
            continue
        lv = level if on else 0.0
        if rnd and on:                                          # each place burns, gutters and strikes again by itself
            u = rnd.random()
            lv *= 0.0 if u < (0.10 if nm == "key" else 0.42) else rnd.uniform(0.45, 1.0) if u < 0.85 else 1.35
        S["halo"].hide_render = not on
        for s in S["socks"]:
            s.default_value = lv
            if frame is not None:
                s.keyframe_insert("default_value", frame=frame)
        for li, w in S["lights"]:
            li.energy = w * lv
            if frame is not None:
                li.keyframe_insert("energy", frame=frame)


def key_sparks(T, f0, f1, level=1.0, sites=None, seed=3):
    rnd = random.Random(seed)
    show_sparks(T, 0, f0 - 1, 0.0, sites)
    f = f0
    while f < f1:
        fade = 1.0 if f - f0 > 1 else 1.3                       # the first strike is the hardest
        show_sparks(T, 0, f, level * fade, sites, rnd)
        f += rnd.choice((1, 1, 2, 2, 3))
    show_sparks(T, 0, f1, 0.0, sites)
    for S in T["sites"].values():                               # steps, not fades: a spark is there or it is not
        for idb in [s.id_data for s in S["socks"]] + [li for li, _ in S["lights"]]:
            for fc in _curves(idb):
                for k in fc.keyframe_points:
                    if f0 - 1 <= k.co[0] <= f1:
                        k.interpolation = "CONSTANT"
                fc.update()


def dim_room(t, level, frame=None):
    """Turn the table room's lights down (level 1 = as built) so sparks and flame carry the picture. t = build_table's dict."""
    w = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs["Strength"]
    base = t.setdefault("_base", {"world": w.default_value})
    w.default_value = base["world"] * level
    if frame is not None:
        w.keyframe_insert("default_value", frame=frame)
    for o in [t["daylight"], t["key"], t["fill"], t["rim"], t["soft"]] + list(t["washes"]):
        if o is None:
            continue
        o.data.energy = base.setdefault(o.name, o.data.energy) * level
        if frame is not None:
            o.data.keyframe_insert("energy", frame=frame)


def telegraph(col, loc=(0, 0, 0), yaw=0.0, name="tg"):
    m = pp.mats()
    _bounces(10)
    T = {"vals": {}, "lights": {}, "at": {}, "col": col}
    R = T["root"] = tm.root_at(name, loc, yaw, col)
    bx(name + "_board", (0.84, 0.40, BT * 0.72), (0, 0, BT * 0.36), col, m["oak"], R, 0.0020)
    bx(name + "_board2", (0.826, 0.386, BT * 0.60), (0, 0, BT * 0.70), col, m["oak"], R, 0.0040)
    r = tm.root_at(name + "_top", (0, 0, BT), 0.0, col, R)
    _key(T, col, r)
    _sounder(T, col, r)
    _relay(T, col, r)
    _sparks(T, col, r)
    _register(T, col, r)
    zn0, cu0 = _jar(col, 0, JARS[0], r)
    zn1, cu1 = _jar(col, 1, JARS[1], r)
    T["at"]["jars"] = _world(r, ((JARS[0][0] + JARS[1][0]) / 2, 0.05, 0.08))
    wr, z = 0.0019, 0.0021
    up = V((0, 0, 1))
    top = 0.0165
    # the lead that joins the jars
    cloth_wire("w_join", [cu0 + up * top, cu0 + V((0.004, 0.012, 0.040)), (cu0 + zn1) / 2 + V((0.012, 0, 0.046)), zn1 + V((0.004, -0.014, 0.038)), zn1 + up * top], wr, col, m["cloth_tan"], r)
    for i, p in enumerate((cu0, zn1)):
        e = _clip(col, f"joinclip{i}", r)
        e.location = p
    # the two battery leads, each with three poses: on, lifted, lying on the board
    kx, ky = KEY_AT
    T["leads"] = []
    pk = V((kx + 0.064, ky - 0.022, 0.013 + 0.0085))
    pr = V((RLY_AT[0] - 0.060, RLY_AT[1] - 0.026, 0.013 + 0.0085))
    specs = [
        ("leadA", zn0, "cloth_green", V((-0.262, -0.095, 0.0058)), V((0.55, -0.83, 0)),
         [(-0.250, -0.120, 0.030), (-0.232, -0.166, z), (-0.150, -0.178, z), (-0.060, -0.172, z), (-0.022, -0.158, z + 0.004)], pk, V((0.012, -0.008, 0.004))),
        ("leadB", cu1, "cloth_red", V((-0.236, 0.070, 0.0058)), V((0.30, 0.95, 0)),
         [(-0.262, 0.100, 0.060), (-0.226, 0.090, 0.012), (-0.200, 0.086, z), (-0.176, 0.092, z + 0.003)], pr, V((-0.012, -0.004, 0.003))),
    ]
    for nm, term, cloth, lie, ldir, via, end, lead_in in specs:
        q0, q1 = Quaternion((1, 0, 0, 0)), Quaternion((0, 1, 0), rad(14))
        q2 = V((0, 0, 1)).rotation_difference(ldir.normalized())
        p1 = term + V((0.022, -0.012, 0.062))
        via = [V(p) for p in via]
        on = [term + up * top, term + V((0.006, -0.004, 0.038)), term.lerp(via[0], 0.40) + V((0.010, -0.004, 0.030))] + via + [end + lead_in, end]
        w1 = p1 + q1 @ (up * top)
        lifted = [w1, w1 + V((0.010, -0.004, 0.020)), w1.lerp(via[0], 0.45) + V((0.016, -0.006, 0.012))] + via + [end + lead_in, end]
        w2 = lie + q2 @ (up * top)
        ld = ldir.normalized()
        lay = [w2, w2 + ld * 0.014 - V((0, 0, 0.002)), w2 + ld * 0.034 + V((0.010, 0, -0.003))] + [V((v.x + 0.004, v.y, z)) for v in via[1:]] + [end + lead_in, end]
        lay.insert(3, lay[2].lerp(lay[3], 0.5) + V((0, 0, 0.0)))
        w = cloth_wire(nm, [on, lifted, lay], wr, col, m[cloth], r, 110, 12, ("lift", "down"))
        c = _clip(col, nm + "_clip", r)
        T["leads"].append({"wire": w, "clip": c, "poses": [(term, q0), (p1, q1), (lie, q2)]})
    # the set's own wiring, dressed along the board
    kr, kb = V((kx + 0.064, ky + 0.022, 0.0215)), V((SND_AT[0] + 0.054, SND_AT[1] - 0.027, 0.0215))
    cloth_wire("w1", [kr, kr + V((0.014, 0.006, 0.002)), kr + V((0.022, 0.030, z - 0.0215)), kr + V((0.018, 0.060, z - 0.0215)), kb + V((0.026, -0.010, z - 0.0215)), kb + V((0.013, 0, 0.0)), kb], wr, col, m["cloth_green"], r)
    sb, rb = V((SND_AT[0] + 0.054, SND_AT[1] + 0.027, 0.0215)), V((RLY_AT[0] + 0.060, RLY_AT[1] - 0.026, 0.0215))
    cloth_wire("w2", [sb, sb + V((0.014, 0.002, 0.001)), sb + V((0.026, 0.022, z - 0.0215)), sb + V((0.046, 0.044, z - 0.0215)), rb + V((0.020, -0.020, z - 0.0215)), rb + V((0.013, -0.004, 0.0)), rb], wr, col, m["cloth_red"], r)
    rc, ga = V((RLY_AT[0] + 0.060, RLY_AT[1] + 0.026, 0.0215)), V((REG_AT[0] + 0.086, REG_AT[1] + 0.042, 0.0245))
    cloth_wire("w3", [rc, rc + V((0.014, 0.004, 0.001)), rc + V((0.034, 0.012, z - 0.0215)), (0.10, 0.176, z), (0.22, 0.166, z), (0.32, 0.128, z), ga + V((0.022, 0.010, -0.010)), ga + V((0.010, 0.002, 0.002)), ga], wr, col, m["cloth_tan"], r, 140)
    gb = V((REG_AT[0] + 0.086, REG_AT[1] - 0.042, 0.0245))
    cloth_wire("w4", [gb, gb + V((0.012, -0.004, 0.001)), gb + V((0.026, -0.020, z - 0.0245)), (0.325, -0.090, z), (0.250, -0.122, z), (0.120, -0.112, z), (0.052, -0.094, z), kr + V((0.040, 0.012, z - 0.0215)), kr + V((0.014, -0.004, 0.0)), kr], wr, col, m["cloth_green"], r, 160)
    set_unplug(T, 0.0)
    T["sounder"].rotation_euler = (0, rad(SND_UP), 0)
    T["relay"].rotation_euler = (0, rad(RLY_OPEN), 0)
    set_val(T, "flame_time", 0.0)
    return T


# ............................................................................. what a chapter keys


def spark(T, f0, f1, level=1.0, seed=3):
    """Only the key's gap arcs."""
    key_sparks(T, f0, f1, level, ("key",), seed)


def run_flame(T, f0, f1):
    for nm in ("flame_time", "smoke_time"):
        set_val(T, nm, 0.0, f0)
        set_val(T, nm, (f1 - f0) / FPS, f1)
        _val_linear(T, nm, f0, f1)


def burn(T, f0, f1, flame=1.0):
    n = f1 - f0
    set_val(T, "scorch", 0.0, f0)
    set_val(T, "scorch", 1.0, f1)
    set_val(T, "smoke", 0.0, f0 + int(n * 0.05))
    set_val(T, "smoke", 1.0, f0 + int(n * 0.45))
    set_val(T, "flame", 0.0, f0 + int(n * 0.10))
    set_val(T, "flame", flame * 0.7, f0 + int(n * 0.40))
    set_val(T, "flame", flame, f1)
    run_flame(T, f0, f1 + 90)


def tape(T, f0, f1, speed=0.030):
    dist = speed * (f1 - f0) / FPS
    a0 = T["vals"]["feed"][0].default_value
    for f, x in ((f0, a0), (f1, a0 + dist)):
        set_val(T, "feed", x, f)
        for e, sg in T["rollers"]:
            e2f.key(e, "rotation_euler", f, sg * x / 0.0080, 1)
        e2f.key(T["reel"], "rotation_euler", f, x / 0.044, 1)
        for e, ratio in T["wheels"]:
            e2f.key(e, "rotation_euler", f, ratio * x / 0.030, 1)
    _val_linear(T, "feed", f0, f1)
    for o in [e for e, _ in T["rollers"]] + [T["reel"]] + [e for e, _ in T["wheels"]]:
        _linear(o, f0, f1)


def set_unplug(T, v, frame=None):
    def ez(t):
        return t * t * (3 - 2 * t)
    w1, w2 = (ez(min(1.0, v * 2)), 0.0) if v <= 0.5 else (1 - ez(v * 2 - 1), ez(v * 2 - 1))
    for L in T["leads"]:
        (p0, q0), (p1, q1), (p2, q2) = L["poses"]
        c = L["clip"]
        c.location = p0 * (1 - w1 - w2) + p1 * w1 + p2 * w2
        c.rotation_quaternion = (q1.slerp(q2, w2) if v > 0.5 else q0.slerp(q1, w1))
        kb = L["wire"].data.shape_keys.key_blocks
        kb["lift"].value, kb["down"].value = w1, w2
        if frame is not None:
            c.keyframe_insert("location", frame=frame)
            c.keyframe_insert("rotation_quaternion", frame=frame)
            for k in ("lift", "down"):
                kb[k].keyframe_insert("value", frame=frame)


def unplug(T, f0, f1):
    for f in range(f0, f1 + 1):
        set_unplug(T, (f - f0) / (f1 - f0), f)
    for L in T["leads"]:
        _linear(L["clip"], f0, f1)
        _linear(L["wire"].data.shape_keys, f0, f1)


def press(T, v, frame=None):
    T["key"].rotation_euler = (0, -v * math.asin(GAP / ARM), 0)
    if frame is not None:
        T["key"].keyframe_insert("rotation_euler", frame=frame)


def tick(T, f0, f1, text=REPLY, unit=2, key=False):
    marks, total = pp.morse_marks(text)

    def pose(f, down):
        e2f.key(T["sounder"], "rotation_euler", f, rad(SND_DOWN if down else SND_UP), 1)
        e2f.key(T["relay"], "rotation_euler", f, rad(RLY_SHUT if down else RLY_OPEN), 1)
        if key:
            press(T, 1.0 if down else 0.0, f)
    pose(f0, False)
    base = f0 + 1
    while base < f1:
        for a, n in marks:
            a_, b_ = int(round(base + a * unit)), int(round(base + (a + n) * unit))
            if b_ + 1 > f1:
                break
            pose(a_, False)
            pose(a_ + 1, True)
            pose(b_, True)
            pose(b_ + 1, False)
        base += int(total * unit)
    for o in (T["sounder"], T["relay"], T["key"]):
        _linear(o, f0, f1)


# ----------------------------------------------------------------------------- the wire and its tag

SPAN, WIRE_Z, SAG = 0.30, 0.312, 0.012
TAG_W, TAG_H, STRING = 0.200, 0.078, 0.034
TAG_TEXT = "FREE ELECTRICITY\nFROM SPACE"


def _pole(col, name, x, parent):
    m = pp.mats()
    r = tm.root_at(name, (x, 0, 0), 0.0, col, parent)
    turn(name + "_foot", [(0, 0.052), (0.004, 0.054), (0.009, 0.054), (0.012, 0.051), (0.015, 0.044), (0.018, 0.042), (0.022, 0.034), (0.024, 0.016)], (0, 0, 0), (0, 0, 1), col, m["mahogany"], r, 72)
    turn(name + "_pole", [(0.020, 0.0100), (0.342, 0.0076), (0.350, 0.0062), (0.356, 0.0020)], (0, 0, 0), (0, 0, 1), col, m["oak"], r, 32)
    pipe(name + "_col", [(0.0235, 0.0095), (0.0235, 0.0145), (0.0290, 0.0135), (0.0310, 0.0110), (0.0310, 0.0095)], (0, 0, 0), (0, 0, 1), col, m["brass"], r, 40)
    # the crossarm runs front to back, one insulator at each end and the wire on the front one
    arm = bx(name + "_arm", (0.0110, 0.1040, 0.0120), (0.0102, 0, 0.286), col, m["oak"], r, 0.0010)
    del arm
    for sg in (-1, 1):
        turn(f"{name}_bolt{sg}", [(0, 0.0036), (0.0022, 0.0034), (0.0030, 0.0018)], (0.0157, sg * 0.0045, 0.286), (1, 0, 0), col, m["iron"], r, 6)
        y = sg * 0.043
        turn(f"{name}_pin{sg}", [(0, 0.0026), (0.020, 0.0026)], (0.0102, y, 0.290), (0, 0, 1), col, m["iron"], r, 16)
        pipe(f"{name}_ins{sg}", [(0.300, 0.0045), (0.2985, 0.0115), (0.3000, 0.0128), (0.3040, 0.0120), (0.3075, 0.0092), (0.3095, 0.0074), (0.3120, 0.0070), (0.3145, 0.0076), (0.3180, 0.0092), (0.3240, 0.0090), (0.3290, 0.0062), (0.3305, 0.0), (0.318, 0.0), (0.316, 0.0040)],
             (0.0102, y, 0), (0, 0, 1), col, m["aqua"], r, 64)
    return r


def tag_line(col, loc=(0, 0, 0), yaw=0.0, name="wire"):
    m = pp.mats()
    _bounces(8)
    G = {"vals": {}, "lights": {}, "col": col}
    R = G["root"] = tm.root_at(name, loc, yaw, col)
    for i, x in enumerate((-SPAN, SPAN)):
        _pole(col, f"{name}_p{i}", x, R)
    y = -0.043 - 0.0082                                         # tied to the front of the front insulators
    x0, x1 = -SPAN + 0.0102, SPAN + 0.0102
    G["y"] = y

    def cat(sag, kink):
        out = []
        for i in range(17):
            t = i / 16
            out.append((x0 + (x1 - x0) * t, y, WIRE_Z - sag * 4 * t * (1 - t) - kink * max(0.0, 1 - abs(t - 0.5) * 2) ** 1.2))
        return [(x0 - 0.13, y + 0.012, WIRE_Z - 0.010), (x0 - 0.03, y + 0.001, WIRE_Z - 0.001)] + out + [(x1 + 0.03, y + 0.001, WIRE_Z - 0.001), (x1 + 0.13, y + 0.012, WIRE_Z - 0.010)]

    G["line"] = cloth_wire(name + "_line", [cat(SAG, 0.006), cat(SAG * 0.8, 0.0)], 0.0011, col, m["copper"], R, 200, 10, ("up",))
    for i, x in enumerate((x0, x1)):                            # the tie wire round each insulator
        for k in range(3):
            pipe(f"{name}_tie{i}{k}", [(-0.0006, 0.0071), (0, 0.0079), (0.0006, 0.0071), (0, 0.0066)], (x, -0.043, WIRE_Z - 0.0014 + k * 0.0012), (0.02 * k, 0, 1), col, m["copper"], R, 40)
    mid = V(((x0 + x1) / 2, y, WIRE_Z - SAG - 0.006))
    # the tag: manila card with clipped corners, a reinforced hole in the middle of its top edge
    tg = e2f.empty(name + "_tag", mid - V((0, 0, STRING)), col)
    tg.empty_display_size = 0.01
    P(tg, R)
    w, h, c, up = TAG_W / 2, TAG_H, 0.013, 0.0085
    xz_plate(name + "_card", [(-w, up - h), (w, up - h), (w, up - c), (w - c, up), (-w + c, up), (-w, up - c)], -0.00045, 0.00045, col, m["manila"], tg, 0.00012)
    pipe(name + "_eyelet", [(-0.0007, 0.0021), (-0.0009, 0.0042), (0.0009, 0.0042), (0.0007, 0.0021)], (0, 0, 0), (0, 1, 0), col, m["brass"], tg, 32)
    turn(name + "_hole", [(-0.0008, 0.0022), (0.0008, 0.0022)], (0, 0, 0), (0, 1, 0), col, m["black"], tg, 24)
    tm.label(name + "_text", TAG_TEXT, 0.0186, (0, -0.00047, up - h / 2 - 0.0060), col, m["ink"], tg, extrude=0.00006, line=1.08)
    for z in (up - h + 0.0055, up - 0.0150):                    # printed rules
        bx(f"{name}_rule{z:.3f}", (TAG_W - 0.030, 0.00012, 0.0007), (0, -0.00048, z), col, m["ink"], tg, 0)
    # twine: over the wire and through the hole, in two halves that part at the top
    S = STRING
    halves = {"f": (-1, [(0.0, -0.0030, 0.0005), (0.0010, -0.0036, 0.010), (0.0012, -0.0032, S - 0.008), (0.0006, -0.0026, S), (0, 0.0, S + 0.0026)]),
              "b": (1, [(0.0, 0.0030, 0.0005), (-0.0010, 0.0036, 0.010), (-0.0012, 0.0032, S - 0.008), (-0.0006, 0.0026, S), (0, 0.0, S + 0.0026)])}
    G["twine"] = []
    for k, (sg, pts) in halves.items():
        free = [pts[0], pts[1], (-0.006 * sg, sg * 0.010, S * 0.55), (-0.013 * sg, sg * 0.016, S * 0.62), (-0.022 * sg, sg * 0.018, S * 0.50)]
        flat = [pts[0], (-0.003 * sg, sg * 0.0022, 0.012), (-0.012 * sg, sg * 0.0024, 0.026), (-0.026 * sg, sg * 0.0022, 0.030), (-0.040 * sg, sg * 0.0020, 0.022)]
        G["twine"].append(cloth_wire(f"{name}_tw{k}", [pts, free, flat], 0.0010, col, m["twine"], tg, 40, 10, ("open", "flat")))
    knot = tm.ball(name + "_knot", 0.0021, (0.0006, -0.0036, 0.0105), col, m["twine"], 16, tg)
    knot.scale = (1.0, 0.9, 1.25)
    G["tag"], G["rest"] = tg, tg.location.copy()
    G["tag_at"] = _world(tg, (0, 0, -0.03))
    G["down_at"] = _world(R, (mid.x, y + 0.04, 0.002))
    set_drop(G, 0)
    return G


def set_drop(G, k, frame=None):
    """The tag's pose k frames after the string parts: it drops upright, touches down on its lower edge and falls
    back flat, face up, with one small bounce; the wire springs up and settles."""
    t = max(0.0, k) / FPS
    x0, y0, z0 = G["rest"]
    low = TAG_H - 0.0085                                        # the eyelet's height above the lower edge
    zh = low + 0.0004
    tf = math.sqrt(2 * (z0 - zh) / 9.81) * 1.45                 # paper: slower than a stone
    if t < tf:
        u = t / tf
        loc, tilt, roll = V((x0 + 0.004 * u, y0 - 0.004 * u, z0 + (zh - z0) * u ** 1.8)), 5.0 * u * u, 2.5 * math.sin(u * 3.0)
    else:
        u = (t - tf) / 0.30
        a = 5.0 + 84.6 * min(1.0, u) ** 2.1
        if u > 1.0:
            q = (u - 1.0) / 0.42
            a = 89.6 - (5.5 * 4 * q * (1 - q) if q < 1 else 0.0)
        ed = V((x0 + 0.004, y0 - 0.004 + 0.004 * min(1.0, u), 0.0007))
        loc, tilt = ed + V((0, math.sin(rad(a)) * low, math.cos(rad(a)) * low)), a
        roll = 2.5 * math.sin(3.0) * max(0.0, 1 - u)
    yaw = 0.0 if t < tf else -4.0 * min(1.0, (t - tf) / 0.3)
    tg = G["tag"]
    tg.location = loc
    tg.rotation_euler = (-rad(tilt), rad(roll), rad(yaw))
    op = min(1.0, k / 2.0) if k > 0 else 0.0
    fl = 0.0 if t < tf else min(1.0, (t - tf) / 0.30)
    up = 0.0 if k <= 0 else 1.0 - math.exp(-t * 5.0) * math.cos(t * 42.0)
    for o in G["twine"]:
        kb = o.data.shape_keys.key_blocks
        kb["open"].value, kb["flat"].value = op * (1 - fl), fl
    kb = G["line"].data.shape_keys.key_blocks["up"]
    kb.slider_max, kb.slider_min = 2.0, -1.0
    kb.value = up
    if frame is not None:
        tg.keyframe_insert("location", frame=frame)
        tg.keyframe_insert("rotation_euler", frame=frame)
        for o in G["twine"]:
            for kn in ("open", "flat"):
                o.data.shape_keys.key_blocks[kn].keyframe_insert("value", frame=frame)
        kb.keyframe_insert("value", frame=frame)


def drop(G, f0, frames=40):
    for k in range(frames + 1):
        set_drop(G, k, f0 + k)
    for idb in [G["tag"], G["line"].data.shape_keys] + [o.data.shape_keys for o in G["twine"]]:
        _linear(idb, f0, f0 + frames)


def sway(G, f0, f1, amount=1.6):
    """The tag stirs on the wire (it hangs from the string, so it turns and tips a little), at rest again at f1."""
    for f in range(f0, f1 + 1, 4):
        k = math.sin(math.pi * (f - f0) / max(1, f1 - f0)) ** 0.5
        t = (f - f0) / FPS
        G["tag"].rotation_euler = (rad(amount * 0.5 * k * math.sin(t * 2.9)), 0, rad(amount * 2.0 * k * math.sin(t * 1.7)))
        G["tag"].keyframe_insert("rotation_euler", frame=f)
    G["tag"].rotation_euler = (0, 0, 0)
    G["tag"].keyframe_insert("rotation_euler", frame=f1)


# ----------------------------------------------------------------------------- states and views


def _scope(flare):
    import table
    t = table.build_table(**ROOM_SCOPE)
    S = telescope(t["col"])
    set_val(S, "flare", flare)
    return S


def _tele(**kw):
    import table
    t = table.build_table(**ROOM_WIRE)
    T = telegraph(t["col"])
    dim_room(t, kw.get("room", 1.0))
    show_sparks(T, kw.get("n", 0), None, kw.get("spark", 0.0), kw.get("sites"))
    set_val(T, "smoke", kw.get("smoke", 0.0))
    set_val(T, "smoke_time", kw.get("time", 0.7))
    set_val(T, "scorch", kw.get("scorch", 0.0))
    set_val(T, "flame", kw.get("flame", 0.0))
    set_val(T, "flame_time", kw.get("time", 0.7))
    set_unplug(T, kw.get("unplug", 0.0))
    if kw.get("down"):
        T["sounder"].rotation_euler = (0, rad(SND_DOWN), 0)
    return T


def _tag():
    import table
    t = table.build_table(**ROOM_TAG)
    G = tag_line(t["col"])
    drop(G, 1, 40)              # for the sheet: frame 0 hanging, the views below pick their frames
    return G


STATES = {
    "TELESCOPE": lambda: _scope(0.0),
    "FLARE": lambda: _scope(1.0),
    "TELEGRAPH": lambda: _tele(),
    "SPARK": lambda: _tele(spark=1.0, sites=("key",)),
    "ARCING": lambda: _tele(spark=1.0, room=0.30, scorch=0.60, smoke=1.0, n=1),
    "FIRE": lambda: _tele(scorch=0.85, flame=1.0, smoke=0.8, room=0.55),
    "UNPLUGGED": lambda: _tele(unplug=1.0, down=True),
    "TAG": _tag,
}

# world points used by the views (printed by a build, see "at" in the docstring)
_G = (0.2328, 0.1756, 0.1722)    # the drawn sunspots
_K = (-0.123, -0.120, 0.0548)    # the key's contacts
VIEWS = {
    # state: [(name, target, az, dist, height above target, lens, fstop, frame of the state or None)]
    "TELESCOPE": [("whole", (0.035, 0.0, 0.29), 96, 2.05, 0.18, 50, 2.0), ("head", (-0.03, -0.05, 0.40), 104, 0.90, 0.10, 55, 3.2), ("card", (0.225, 0.160, 0.180), 104, 0.62, 0.17, 55, 4.0)],
    "FLARE": [("card", (0.225, 0.160, 0.180), 116, 0.50, 0.16, 55, 5.6), ("spots", _G, 100, 0.235, 0.112, 60, 8.0)],
    "TELEGRAPH": [("whole", (-0.01, 0.0, 0.085), 97, 1.08, 0.42, 45, 4.0), ("tape", (0.055, 0.02, 0.040), 100, 0.40, 0.15, 60, 5.6), ("key", (-0.120, -0.120, 0.055), 112, 0.36, 0.11, 60, 5.6), ("jars", (-0.32, 0.05, 0.10), 96, 0.60, 0.12, 55, 4.0)],
    "SPARK": [("contacts", _K, 97, 0.150, 0.030, 65, 11.0), ("key", (-0.125, -0.120, 0.052), 108, 0.30, 0.08, 60, 5.6)],
    "ARCING": [("whole", (-0.01, 0.0, 0.085), 97, 1.08, 0.42, 45, 4.0), ("key", (-0.112, -0.122, 0.054), 106, 0.27, 0.080, 60, 6.3), ("contacts", _K, 97, 0.150, 0.030, 65, 11.0),
               ("terminals", (-0.075, -0.055, 0.056), 96, 0.42, 0.16, 60, 5.6), ("smoke", (0.090, 0.02, 0.105), 98, 0.44, 0.09, 55, 5.6)],
    "FIRE": [("flame", (0.105, 0.02, 0.085), 97, 0.36, 0.08, 60, 5.6), ("tape", (0.108, 0.02, 0.072), 104, 0.22, 0.10, 60, 8.0)],
    "UNPLUGGED": [("jars", (-0.25, 0.01, 0.075), 100, 0.66, 0.24, 50, 4.0), ("sounder", (-0.145, 0.010, 0.066), 104, 0.34, 0.13, 60, 5.6)],
    "TAG": [("hanging", (0.010, -0.03, 0.205), 97, 1.10, 0.10, 50, 2.8), ("close", (0.010, -0.05, 0.250), 100, 0.42, 0.05, 55, 5.6), ("falling", (0.010, -0.02, 0.160), 97, 0.80, 0.14, 50, 3.2), ("fallen", (0.010, -0.02, 0.040), 97, 0.46, 0.36, 50, 4.0)],
}
TAG_FRAMES = {"falling": 6, "fallen": 40}      # frames after the string parts


def view(state, name):
    """(target, az, dist, height, lens, fstop) of a view, for table.camera(name, *view(...))."""
    return next(v[1:7] for v in VIEWS[state] if v[0] == name)


if __name__ == "__main__":
    import time
    import table
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "period.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "TELEGRAPH"
    views, t0 = VIEWS[STATE], time.time()
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    D = STATES[STATE]()
    if STATE == "TAG":                      # one pose per view
        for idb in [D["tag"], D["line"].data.shape_keys] + [o.data.shape_keys for o in D["twine"]]:
            idb.animation_data_clear()
        for i, v in enumerate(views):
            set_drop(D, TAG_FRAMES.get(v[0], 0), i)
    for i, v in enumerate(views):
        e2f.cut_to(scene, table.camera(f"cam_{v[0]}", *v[1:7]), i)
    for k in ("card_at", "group_at", "eye_at", "pivot_at", "at", "tag_at", "down_at"):
        if k in D:
            print("AT", k, D[k])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], f"{time.time() - t0:.1f}s")
