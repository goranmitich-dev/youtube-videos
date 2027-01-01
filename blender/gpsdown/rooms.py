"""GPS Down (video 17, photoreal remake): three small rooms of the BENCH set. Sizes in meters.

    MEETING     a meeting room in daylight: wall clock, a long oak table, empty chairs, coffee, a whiteboard (shot 36)
    NIGHTSTAND  a bedroom corner by moonlight: a lamp that is off and a small pager that buzzes (115, 177 beat)
    DISPATCH    an emergency dispatch position with nobody there: headset, monitors, the big wall map (97, 98, 99)

  import rooms
  R = rooms.build_rooms("DISPATCH", scene)         the room, its lights and the scene's ambient light (one room per scene)
  rooms.camera("DISPATCH", "map", 0, scene)        a view by name or number; VIEWS holds the numbers for seq.shot_cam

Axes as in desk.py: +Y toward the back wall, Z up, cameras on the -Y side (az 90 looks straight at the wall).
R always has col, lights {name: light datablock}, mats {name: material}.

Everything animated
  key_value(R, node, [(frame, value), ...], linear=False)  keys a named Value node in every material that has it:
      NIGHTSTAND  "glow" 0..1 the pager's screen (its light on the wood is R["lights"]["glow"], see set_glow),
                  "led" 0..1 the pager's red light, "alarm" 0..1 the clock's digits
      DISPATCH    "call" 0..1 CALL CONNECTED lights up green; "address" 0..1 ADDRESS? and its field light up;
                  "cursor" 0..1; "phase" the two sound waves (about 6 a second); "radius" the caller's circle in
                  meters on the map (.06 small, .42 wide); "caller" 0..1 the circle's opacity; "map" the map's brightness
  key_clock(R, a, b, tick=48, step=6.0)     MEETING: the second hand ticks once every `tick` frames, with a small recoil
  key_envelope(R, start, land)              MEETING: falls in from above the frame, touches the table at `land`, slides on
                                            for 9 frames; hidden before `start`. land - start of 16 to 20 looks right
  key_buzz(R, a, b, on=16, off=12, strength=1.0)   NIGHTSTAND: bursts of shaking; screen, LED and spill light with them
  set_glow(R, frame, v)                     NIGHTSTAND: screen and spill light together, no shaking
  key_dots(R, a, b, speed=1.0)              DISPATCH: the vehicle dots drive along the streets
  fade_dots(R, a, b=None, dur=10)           DISPATCH: they go out one by one from a to b (or a = a list of frames)
  key_cursor(R, a, b, period=30)            DISPATCH: the cursor in the address field blinks

Stills: blender -b --factory-startup -P blender/gpsdown/rooms.py -- <out.blend> --state MEETING   (frame i = view i)
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402  (puts the other videos' folders on the path)
import e2f  # noqa: E402
import desk  # noqa: E402
import desk_props as dp  # noqa: E402
from desk_props import Ink, emp, ink_text, mat, plate, rounded, slab, tube, vlathe  # noqa: E402

seq.fix_path()

STATES = ("MEETING", "NIGHTSTAND", "DISPATCH")
WORLD = {"MEETING": ((0.80, 0.86, 0.95), 0.22), "NIGHTSTAND": ((0.16, 0.26, 0.55), 0.045), "DISPATCH": ((0.55, 0.66, 0.90), 0.10)}


def room_world(scene, state):
    return e2f.world(scene, *WORLD[state])


# ----------------------------------------------------------------------------- shared pieces


def shell(col, back_y, half_w, front_y, left=True, right=True, height=3.2):
    """Floor and walls with the desk room's paint."""
    wall = dp.mat_mottled("wall", (0.46, 0.46, 0.445), rough=0.88, scale=160.0, contrast=0.035, bump=0.04)
    floor = dp.mat_mottled("floor", (0.40, 0.40, 0.385), rough=0.55, scale=14.0, contrast=0.10, bump=0.02)
    white = mat("white_coat")
    d = back_y - front_y
    e2f.box("floor", (2 * half_w, d, 0.1), (0, back_y - d / 2, -0.05), col, floor, bevel=0)
    e2f.box("wall_back", (2 * half_w + 0.2, 0.1, height), (0, back_y + 0.05, height / 2), col, wall, bevel=0)
    e2f.box("baseboard", (2 * half_w, 0.014, 0.09), (0, back_y - 0.007, 0.045), col, white, bevel=0.002)
    for on, s in ((left, -1), (right, 1)):
        if on:
            e2f.box(f"wall_{s}", (0.1, d, height), (s * (half_w + 0.05), back_y - d / 2, height / 2), col, wall, bevel=0)
            e2f.box(f"baseboard_{s}", (0.014, d, 0.09), (s * (half_w - 0.007), back_y - d / 2, 0.045), col, white, bevel=0.002)
    return wall


def oak():
    return dp.mat_wood("desk_oak", (0.56, 0.42, 0.27), (0.42, 0.30, 0.18), scale=1.0, coat=0.0, rough=0.55)


def cushion(name, size, material, parent, loc=(0, 0, 0), rot=(0, 0, 0), n=5.0, bend=0.0, cuts=12, wobble=0.0, seed=0):
    """A padded shape: a box with full, round edges. `bend` curls it around its Y axis (meters at the edges)."""
    from mathutils import noise
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        x, y, z = v.co
        k = (abs(x) ** n + abs(y) ** n + abs(z) ** n) ** (1 / n)
        x, y, z = x / k, y / k, z / k
        p = Vector((x * size[0] / 2, y * size[1] / 2, z * size[2] / 2 + bend * x * x))
        if wobble:
            q = Vector((p.x * 4.0 + seed, p.y * 4.0, p.z * 2.0))
            p.z += wobble * (noise.noise(q) + 0.5 * noise.noise(q * 2.3))
        v.co = p
    o = e2f._finish(name, bm, dp.COL, 80, 0.0, [material])
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def as_instance(name, build):
    """Build something once in a hidden collection; returns place(x, y, z, turn) that puts copies in the room."""
    room = dp.COL
    src = bpy.data.collections.new(name + "_source")
    dp.use_collection(src)
    build()
    dp.use_collection(room)

    def place(x, y, z=0.0, turn=0.0):
        e = emp(name, None, (x, y, z), (0, 0, math.radians(turn)))
        e.instance_type = "COLLECTION"
        e.instance_collection = src
        return e
    return place


def glow_mat(name, color, strength=1.0, node=None, off=0.04, value=1.0):
    """An even, self-lit color. With `node`, a Value node of that name (0..1) takes it from `off` to full strength."""
    m, sock = e2f.mat_emission(name, color, strength)
    if node:
        nd = e2f.Nodes(m.node_tree)
        v = nd.new("ShaderNodeValue", name=node, label=node)
        v.outputs[0].default_value = value
        nd.l.new(nd.math("MULTIPLY", nd.math("ADD", off, nd.math("MULTIPLY", v.outputs[0], 1.0 - off)), strength), sock)
    return m


def value_mats(R, node):
    out = [m for m in R["mats"].values() if m.node_tree.nodes.get(node)]
    if not out:
        raise KeyError(f"no material in this room has a Value node {node!r}")
    return out


def key_value(R, node, pts, linear=False):
    for m in value_mats(R, node):
        seq.val_keys(m, node, pts, linear)


# ----------------------------------------------------------------------------- MEETING

TABLE = (1.30, 3.40, 0.745)        # width (X), length (Y), top z; centered on (0, 0)
M_BACK, M_HALF = 2.95, 2.45        # back wall y, half width of the room
CLOCK_AT = (-0.52, 2.17)           # x, z on the back wall
BOARD_AT = (0.95, 1.62)
ENV_REST = (0.02, -0.34)           # where the envelope ends up on the table
ENV_TURN = -11.0


def conference_chair():
    """Facing +Y, standing on z = 0."""
    cloth = dp.mat_mottled("chair_cloth", (0.060, 0.075, 0.105), rough=0.92, scale=1700.0, contrast=0.35, bump=0.25)
    frame = mat("dark_metal")
    alu = mat("alu")
    r = emp("chair")
    for k in range(5):
        a = math.radians(72 * k + 18)
        c, s = math.cos(a), math.sin(a)
        tube("chair_spoke", [(0, 0, 0.115), (0.15 * c, 0.15 * s, 0.100), (0.29 * c, 0.29 * s, 0.070)], 0.015, alu, r)
        w = vlathe("chair_wheel", [(-0.022, 0.0), (-0.022, 0.026), (-0.017, 0.030), (0.017, 0.030), (0.022, 0.026), (0.022, 0.0)], 24, [mat("rubber")], parent=r)
        w.rotation_euler = (0, 0, a + 1.1)
        w.location = (0.29 * c, 0.29 * s, 0.030)
    vlathe("chair_post", [(0.08, 0.0), (0.08, 0.030), (0.26, 0.030), (0.26, 0.018), (0.42, 0.018), (0.42, 0.0)], 24, [alu], parent=r)
    slab("chair_plate", 0.20, 0.24, 0.030, frame, r, 0, 0, 0.405, bevel=0.008)
    cushion("chair_seat", (0.50, 0.49, 0.085), cloth, r, (0, 0.01, 0.470), (math.radians(2), 0, 0), bend=0.018)
    cushion("chair_back", (0.46, 0.56, 0.062), cloth, r, (0, -0.265, 0.815), (math.radians(98), 0, 0), bend=-0.045)
    tube("chair_spine", [(0, -0.05, 0.42), (0, -0.25, 0.43), (0, -0.315, 0.52), (0, -0.325, 0.72)], 0.019, frame, r)
    for sx in (-1, 1):
        tube("chair_arm", [(sx * 0.17, 0.02, 0.425), (sx * 0.285, 0.02, 0.440), (sx * 0.300, 0.02, 0.52), (sx * 0.300, 0.02, 0.645)], 0.012, frame, r)
        cushion("chair_armpad", (0.075, 0.26, 0.030), mat("matte_black"), r, (sx * 0.300, 0.02, 0.655), n=4.0, cuts=6)


def paper_cup():
    """A lidded paper coffee cup."""
    r = emp("paper_cup")
    white = dp.mat_paper("cup_paper", (0.66, 0.65, 0.62), rough=0.7)
    sleeve = dp.mat_paper("cup_sleeve", (0.36, 0.25, 0.15), rough=0.9, fiber=0.3)
    lid = e2f.mat_plain("cup_lid", (0.016, 0.016, 0.017), rough=0.35)
    vlathe("paper_cup_body", [(0.0, 0.0), (0.0, 0.028), (0.105, 0.040), (0.105, 0.0)], 48, [white], parent=r)
    vlathe("paper_cup_sleeve", [(0.030, 0.0), (0.030, 0.0325), (0.080, 0.0382), (0.080, 0.0)], 48, [sleeve], parent=r)
    vlathe("paper_cup_lid", [(0.101, 0.0), (0.101, 0.042), (0.106, 0.0425), (0.109, 0.041), (0.118, 0.037), (0.121, 0.035), (0.121, 0.033), (0.115, 0.031), (0.115, 0.0)], 48, [lid], parent=r)


def coffee_mug():
    m = desk.mug(0, 0)
    m.location = (0, 0, 0)


def notepad():
    """A writing pad with a pen across it."""
    r = emp("notepad")
    slab("notepad_card", 0.150, 0.210, 0.0012, mat("matte_black"), r)
    slab("notepad_pages", 0.149, 0.209, 0.0070, mat("paper"), r, 0, 0, 0.0012, bevel=0.0004)
    slab("notepad_tape", 0.150, 0.016, 0.0078, mat("folder"), r, 0, 0.0975, 0.0007, bevel=0.0004)
    ink, rnd = Ink(), random.Random(4)
    for i in range(6):
        ink.words(-0.062, 0.060, 0.070 - 0.014 * i, 0.0030, rnd, short=i == 5)
    ink.build("notepad_ink", mat("ink_gray"), r, 0.0084)
    p = dp.pen("notepad_pen")
    p.root.parent = r
    p.root.location = (0.030, -0.045, 0.0084)
    p.root.rotation_euler = (0, 0, math.radians(58))


def wall_clock(y):
    root = emp("clock", None, (CLOCK_AT[0], y, CLOCK_AT[1]), (math.radians(90), 0, 0))    # face in the local XY plane
    rad = 0.255
    k = rad / 0.215
    vlathe("clock_case", [(0.0, 0.0), (0.0, rad), (0.040, rad), (0.046, rad - 0.004), (0.046, rad - 0.013), (0.030, rad - 0.017), (0.030, 0.0)], 96,
           [e2f.mat_plain("clock_rim", (0.020, 0.021, 0.023), rough=0.32), e2f.mat_plain("clock_face", (0.70, 0.70, 0.68), rough=0.7)],
           edge_mats=[0, 0, 0, 0, 0, 1, 1], parent=root)
    ink = Ink()
    for i in range(60):
        a = math.radians(6 * i)
        big = i % 5 == 0
        r0, r1 = (0.155, 0.187) if big else (0.178, 0.187)
        r0, r1 = r0 * k, r1 * k
        ink.seg((r0 * math.sin(a), r0 * math.cos(a)), (r1 * math.sin(a), r1 * math.cos(a)), 0.0100 if big else 0.0024)
    ink.build("clock_marks", mat("ink"), root, 0.0308)

    def hand(name, length, tail, w, m, z, deg):
        length, tail, w = length * k, tail * k, w * k
        e = emp("clock_" + name, root, (0, 0, z), (0, 0, -math.radians(deg)))
        plate("clock_hand_" + name, [(-w * 0.6, -tail), (w * 0.6, -tail), (w * 0.5, length * 0.9), (w * 0.22, length), (-w * 0.22, length), (-w * 0.5, length * 0.9)], 0.0012, m, e)
        return e
    black = mat("matte_black")
    hour = hand("hour", 0.108, 0.026, 0.0135, black, 0.0325, 30 * (2 + 48 / 60))
    minute = hand("minute", 0.160, 0.032, 0.0100, black, 0.0355, 6 * 48)
    red = e2f.mat_plain("clock_red", (0.62, 0.030, 0.018), rough=0.45)
    second = hand("second", 0.176, 0.050, 0.0046, red, 0.0385, 0)
    vlathe("clock_hub", [(0.0, 0.0), (0.0, 0.0095), (0.0045, 0.0085), (0.0045, 0.0)], 32, [red], parent=root, loc=(0, 0, 0.0375))
    second.rotation_euler = (0, 0, -math.radians(6 * 37))
    return root, hour, minute, second


def whiteboard(y):
    root = emp("whiteboard", None, (BOARD_AT[0], y, BOARD_AT[1]), (math.radians(90), 0, 0))
    w, h = 1.60, 0.98
    gloss = e2f.mat_plain("whiteboard", (0.72, 0.73, 0.73), rough=0.16)
    slab("whiteboard_panel", w, h, 0.014, gloss, root, z=0.004)
    alu = mat("alu")
    for sx in (-1, 1):
        slab("whiteboard_side", 0.022, h + 0.044, 0.024, alu, root, sx * (w / 2 + 0.011), 0, 0.0, bevel=0.003)
        slab("whiteboard_rail", w, 0.022, 0.024, alu, root, 0, sx * (h / 2 + 0.011), 0.0, bevel=0.003)
    slab("whiteboard_tray", w * 0.6, 0.014, 0.075, alu, root, 0, -h / 2 - 0.026, 0.0, bevel=0.003)
    rnd = random.Random(8)
    blue, red, black = Ink(), Ink(), Ink()

    def scrawl(ink, x0, x1, yy, amp=0.013, t=0.0055):
        x = x0
        while x < x1:
            n = rnd.randint(5, 12)
            pts = []
            for k in range(n * 3):
                pts.append((x + 0.0065 * k, yy + amp * math.sin(k * 1.9 + rnd.random()) * rnd.uniform(0.5, 1.2)))
            ink.poly([p for p in pts if p[0] < x1], t)
            x = pts[-1][0] + 0.030
    for i in range(5):
        yy = 0.30 - 0.135 * i
        blue.frame(-0.70, yy - 0.026, -0.648, yy + 0.026, 0.0055)
        scrawl(black, -0.60, -0.60 + rnd.uniform(0.38, 0.66), yy)
    red.poly([(-0.695, 0.305), (-0.675, 0.280), (-0.632, 0.345)], 0.0085)
    # a hand-drawn chart on the right
    blue.poly([(0.26, 0.33), (0.26, -0.12), (0.70, -0.12)], 0.0065)
    red.poly([(0.28 + 0.04 * k, -0.08 + 0.34 * (k / 10) ** 1.7 + 0.012 * math.sin(k * 2.2)) for k in range(11)], 0.0085)
    for i, x in enumerate((0.32, 0.46, 0.60)):
        blue.frame(x - 0.045, -0.34, x + 0.045, -0.25, 0.0055)
    blue.seg((0.37, -0.295), (0.41, -0.295), 0.0055).seg((0.51, -0.295), (0.55, -0.295), 0.0055)
    for ink, c, n in ((blue, (0.012, 0.06, 0.34), "blue"), (red, (0.55, 0.025, 0.018), "red"), (black, (0.02, 0.02, 0.025), "black")):
        ink.build("whiteboard_" + n, e2f.mat_plain("marker_" + n, c, rough=0.7), root, 0.0184)
    for i, m in enumerate(("pin_blue", "pin_red", "matte_black")):
        t = tube("whiteboard_marker", [(0.12 + 0.16 * i, -h / 2 - 0.012, 0.05), (0.24 + 0.16 * i, -h / 2 - 0.012, 0.05)], 0.0075, mat(m), root, smooth=False)
        t.name = f"whiteboard_marker_{i}"
    return root


def envelope():
    """A sealed white envelope, flap side up; the root is the middle of its underside."""
    root = emp("envelope")
    w, h, t = 0.300, 0.200, 0.0042
    paper = dp.mat_paper("envelope_paper", (0.63, 0.635, 0.64), rough=0.8, fiber=0.06)
    flap = dp.mat_paper("envelope_flap", (0.77, 0.77, 0.76), rough=0.8, fiber=0.06)
    cushion("envelope_body", (w, h, t), paper, root, (0, 0, t / 2 + 0.0003), n=14.0, cuts=16)
    seam = e2f.mat_plain("envelope_seam", (0.20, 0.20, 0.21), rough=0.9)
    ink = Ink()
    for sx in (-1, 1):
        ink.seg((sx * w * 0.485, -h * 0.475), (sx * 0.012, 0.004), 0.0016)
    ink.build("envelope_seams", seam, root, t + 0.0005)
    k = 0.022                               # the flap: a deep triangle with a round tip
    tip = -0.030
    a = math.atan2(h / 2 - tip, w / 2)
    pts = [(-w * 0.488, h * 0.488), (-k * math.sin(a), tip + k * (1 - math.cos(a)) + 0.004)]
    pts += [(k * math.sin(b), tip + k * (1 - math.cos(b)) + 0.004) for b in [a * (j / 6 - 1) for j in range(1, 12)]]
    pts += [(k * math.sin(a), tip + k * (1 - math.cos(a)) + 0.004), (w * 0.488, h * 0.488)]
    f = plate("envelope_flap", [(x, yy - h * 0.488) for x, yy in reversed(pts)], 0.0012, flap, root, bevel=0.0003)
    f.location, f.rotation_euler = (0, h * 0.488, t + 0.0006), (math.radians(-4.5), 0, 0)      # it stands up a little at the tip
    return root


def windows_left(col, x, ys, z0, z1, w):
    """Tall windows in the left wall with the desk room's bright sky, slatted blinds half drawn."""
    frame = e2f.mat_plain("window_frame", (0.66, 0.66, 0.65), rough=0.45)
    sky, _ = e2f.mat_emission("window_sky", (0.80, 0.88, 1.0), 3.2)
    slat = e2f.mat_plain("blind_slat", (0.62, 0.62, 0.60), rough=0.55)
    h, cz = z1 - z0, (z0 + z1) / 2
    for i, y in enumerate(ys):
        e2f.box(f"win_sky_{i}", (0.002, w, h), (x - 0.05, y, cz), col, sky, bevel=0).visible_shadow = False       # the sun shines through it
        for s in (-1, 1):
            e2f.box(f"win_side_{i}_{s}", (0.06, 0.05, h + 0.1), (x + 0.02, y + s * (w / 2 + 0.025), cz), col, frame, bevel=0.002)
            e2f.box(f"win_rail_{i}_{s}", (0.06, w, 0.05), (x + 0.02, y, cz + s * (h / 2 + 0.025)), col, frame, bevel=0.002)
        e2f.box(f"win_mid_{i}", (0.03, 0.028, h), (x + 0.02, y, cz), col, frame, bevel=0.002)
        n = 15
        base = e2f.box(f"win_slat_{i}", (0.026, w - 0.02, 0.0016), (0, 0, 0), col, slat, bevel=0)
        for k in range(n):
            o = base if k == 0 else e2f.link(base.copy(), col)
            o.location = (x + 0.066, y, z1 - 0.03 - 0.034 * k)
            o.rotation_euler = (0, math.radians(-28), 0)
        e2f.box(f"win_blindbar_{i}", (0.03, w - 0.02, 0.018), (x + 0.066, y, z1 - 0.03 - 0.034 * n), col, slat, bevel=0.002)


def build_meeting(R):
    col = R["col"]
    y = M_BACK
    wall = shell(col, y, M_HALF, -3.6, left=False)
    wins, w0, w1, ww = (1.75, 0.15, -1.45), 0.85, 2.45, 1.25
    e2f.box("wall_l_low", (0.1, 6.55, w0), (-M_HALF - 0.05, y - 3.275, w0 / 2), col, wall, bevel=0)
    e2f.box("wall_l_high", (0.1, 6.55, 3.2 - w1), (-M_HALF - 0.05, y - 3.275, (3.2 + w1) / 2), col, wall, bevel=0)
    edges = [y] + [v for c in wins for v in (c + ww / 2, c - ww / 2)] + [-3.6]
    for k in range(0, len(edges), 2):
        e2f.box(f"wall_l_pier_{k}", (0.1, edges[k] - edges[k + 1], w1 - w0), (-M_HALF - 0.05, (edges[k] + edges[k + 1]) / 2, (w0 + w1) / 2), col, wall, bevel=0)
    e2f.box("baseboard_l", (0.014, 6.55, 0.09), (-M_HALF + 0.007, y - 3.275, 0.045), col, mat("white_coat"), bevel=0.002)
    windows_left(col, -M_HALF, wins, w0, w1, ww)
    W, L, Z = TABLE
    wood = oak()
    t = plate("table_top", rounded(L, W, 0.10, 8), 0.034, wood, None, bevel=0.004)
    t.location, t.rotation_euler = (0, 0, Z - 0.034), (0, 0, math.pi / 2)
    steel = e2f.mat_plain("desk_steel", (0.016, 0.016, 0.018), rough=0.5)
    for s in (-1, 1):
        e2f.box(f"table_leg_{s}", (0.70, 0.06, Z - 0.034 - 0.03), (0, s * 1.15, (Z - 0.034 + 0.03) / 2), col, steel, bevel=0.004)
        e2f.box(f"table_foot_{s}", (0.95, 0.10, 0.03), (0, s * 1.15, 0.015), col, steel, bevel=0.004)
    e2f.box("table_beam", (0.05, 2.3, 0.08), (0, 0, Z - 0.09), col, steel, bevel=0.003)
    puck = e2f.mat_plain("table_port", (0.05, 0.05, 0.055), rough=0.4)
    slab("table_port", 0.12, 0.26, 0.004, puck, None, 0, 0.55, Z, bevel=0.0015)

    chair = as_instance("chair", conference_chair)
    R["chairs"] = []
    rnd = random.Random(12)
    for i, yy in enumerate((1.22, 0.42, -0.38, -1.18)):
        for s in (-1, 1):
            out, turn = rnd.uniform(0.0, 0.16), rnd.uniform(-16, 16)
            R["chairs"].append(chair(s * (W / 2 + 0.24 + out), yy + rnd.uniform(-0.05, 0.05), 0, turn + (90 if s > 0 else -90)))
    R["chairs"].append(chair(0.05, L / 2 + 0.34, 0, 172))

    mug, cup, pad = as_instance("mug", coffee_mug), as_instance("paper_cup", paper_cup), as_instance("notepad", notepad)
    for f, x, yy, tn in ((mug, -0.43, -0.60, 160), (cup, 0.46, -0.93, 0), (mug, 0.40, 0.10, 20), (cup, -0.40, 0.22, 0), (mug, -0.36, 1.02, 200),
                         (cup, 0.38, 0.93, 0), (pad, -0.44, -0.88, -84), (pad, 0.47, -0.30, 82), (pad, -0.46, 0.55, -95), (pad, 0.45, 1.22, 97)):
        f(x, yy, Z + 0.0002, tn)
    paper = mat("paper")
    for i, (x, yy, tn) in enumerate(((0.22, 0.42, 24), (-0.20, 0.72, -14), (-0.17, 0.68, 8))):
        slab(f"table_sheet_{i}", 0.216, 0.279, 0.0003, paper, None, x, yy, Z + 0.0002 + 0.0005 * i, turn=tn)
        e = emp(f"table_print_{i}", None, (x, yy, Z + 0.0009 + 0.0005 * i), (0, 0, math.radians(tn)))
        ink = Ink()
        for k in range(14):
            ink.words(-0.085, 0.085, 0.105 - 0.0155 * k, 0.0036, rnd, short=k % 5 == 4)
        ink.build(f"table_words_{i}", mat("ink_gray"), e, 0.0)

    R["clock"], R["hour"], R["minute"], R["second"] = wall_clock(y - 0.001)
    R["whiteboard"] = whiteboard(y - 0.001)
    # a low oak cabinet under the clock, with a plant
    e2f.box("cabinet", (1.30, 0.42, 0.66), (-1.35, y - 0.225, 0.41), col, wood, bevel=0.003)
    e2f.box("cabinet_foot", (1.20, 0.34, 0.08), (-1.35, y - 0.225, 0.04), col, steel, bevel=0.002)
    for k in range(1, 3):
        e2f.box("cabinet_gap", (0.004, 0.003, 0.62), (-2.0 + 1.30 * k / 3, y - 0.4355, 0.41), col, mat("matte_black"), bevel=0)
    pl = desk.plant(0, 0)
    pl.location, pl.scale = (-1.70, y - 0.23, 0.74), (1.5, 1.5, 1.5)
    st = desk.file_stack(0, 0, 0)
    st.location = (-1.10, y - 0.23, 0.74)

    R["table_top"] = Z
    R["envelope"] = envelope()
    R["envelope_rest"] = (ENV_REST[0], ENV_REST[1], Z + 0.0002)
    R["envelope"].location = R["envelope_rest"]
    R["envelope"].rotation_euler = (0, 0, math.radians(ENV_TURN))

    for i, yy in enumerate((1.75, 0.15, -1.45)):
        li = e2f.area_light(f"day_{i}", (-M_HALF + 0.16, yy, 1.65), (0.2, yy - 0.2, 0.75), (1.15, 1.5), 40.0, (0.94, 0.97, 1.0), col)
        li.visible_camera = li.visible_glossy = False
        R["lights"][f"day_{i}"] = li.data
    li = e2f.area_light("fill", (1.6, -3.0, 2.7), (0.0, 0.8, 1.0), (2.0, 1.4), 16.0, (1.0, 0.98, 0.95), col)
    li.visible_glossy = False
    R["lights"]["fill"] = li.data
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.color, sun.angle = 3.2, (1.0, 0.86, 0.68), math.radians(1.2)
    so = e2f.link(bpy.data.objects.new("sun", sun), col)
    so.rotation_euler = Vector((0.80, 0.34, -0.47)).to_track_quat("-Z", "Y").to_euler()
    R["lights"]["sun"] = sun


def key_clock(R, a, b, tick=48, step=6.0, start=37 * 6.0):
    """The second hand stands still, ticks, and stands still again. `start` in degrees from 12."""
    e, deg, pts = R["second"], start, [(a, start)]
    f = a + tick // 2
    while f < b:
        pts += [(f, deg), (f + 1, deg + step * 1.22), (f + 2, deg + step * 0.88), (f + 3, deg + step)]
        deg += step
        f += tick
    pts.append((max(b, pts[-1][0] + 1), deg))
    seq.keys(e, "rotation_euler", [(f, (0, 0, -math.radians(d))) for f, d in pts], linear=True)


def key_envelope(R, start, land, height=1.75, slide=0.085, dur=9):
    e, (x, y, z) = R["envelope"], R["envelope_rest"]
    n = max(4, land - start)
    loc, rot = [], []
    for f in range(start, land + dur + 1):
        if f <= land:
            u = (f - start) / n
            k = 1 - u
            loc.append((f, (x - slide * 0.6 - 0.34 * k + 0.05 * math.sin(6.0 * k), y - slide - 0.10 * k, z + 0.0006 + height * (1 - u * u))))
            rot.append((f, (math.radians(26 * math.sin(4.4 * k) * k ** 0.6), math.radians(-20 * math.sin(3.4 * k + 0.5) * k ** 0.7), math.radians(ENV_TURN - 9 - 42 * k))))
        else:
            k = (1 - (f - land) / dur) ** 2
            loc.append((f, (x - slide * 0.6 * k, y - slide * k, z)))
            rot.append((f, (0, 0, math.radians(ENV_TURN - 9 * k))))
    seq.keys(e, "location", loc, linear=True)
    seq.keys(e, "rotation_euler", rot, linear=True)
    e2f.visible(e, start, None)


# ----------------------------------------------------------------------------- NIGHTSTAND

N_TOP = 0.56
N_BACK = 0.24
PAGER_AT = (0.0, -0.085)
GLOW_W = 0.055


def pager(R):
    """A small generic pager standing on its long edge, leaning back a little. Face in the local XY plane of `lean`."""
    root = emp("pager", None, (PAGER_AT[0], PAGER_AT[1], N_TOP), (0, 0, math.radians(-7)))
    shake = emp("pager_shake", root)
    lean = emp("pager_lean", shake, (0, 0, 0), (math.radians(66), 0, 0))       # local +Y up along the face, +Z out of it
    w, h, d = 0.088, 0.056, 0.019
    body = dp.mat_mottled("pager_body", (0.045, 0.048, 0.055), rough=0.46, scale=2600.0, contrast=0.25, bump=0.10)
    dark = e2f.mat_plain("pager_bezel", (0.006, 0.006, 0.007), rough=0.16)
    plate_o = plate("pager_body", rounded(w, h, 0.0085, 8), d, body, lean, z=-d, bevel=0.0022)
    plate_o.location = (0, h / 2, -d)
    e = emp("pager_face", lean, (0, h / 2, 0))
    plate("pager_bezel", rounded(0.071, 0.030, 0.004), 0.0008, dark, e, z=0.0).location = (-0.003, 0.0085, 0.0)
    scr = emp("pager_screen", e, (-0.003, 0.0085, 0.0009))
    lcd = glow_mat("pager_lcd", (0.34, 0.90, 0.24), 1.15, "glow", off=0.035)
    R["mats"]["screen"] = lcd
    slab("pager_lcd", 0.064, 0.0225, 0.0002, lcd, scr)
    ink = Ink()                              # a bell and two lines of a message, as dark LCD segments
    bx = -0.0225
    ink.polys.append([(bx - 0.0052, -0.0035), (bx + 0.0052, -0.0035), (bx + 0.0036, -0.0012), (bx + 0.0032, 0.0030), (bx + 0.0016, 0.0056), (bx - 0.0016, 0.0056), (bx - 0.0032, 0.0030), (bx - 0.0036, -0.0012)])
    ink.disc(bx, -0.0053, 0.0013, 12)
    for s in (-1, 1):
        ink.circle(bx, 0.0012, 0.0076, 0.0008, 8, 90 - s * 62, 90 - s * 18)
    rnd = random.Random(3)
    ink.words(-0.0125, 0.0285, 0.0022, 0.0040, rnd).words(-0.0125, 0.0200, -0.0062, 0.0040, rnd)
    ink.build("pager_ink", e2f.mat_plain("lcd_ink", (0.004, 0.012, 0.005), rough=0.6), scr, 0.0004)
    btn = e2f.mat_plain("pager_button", (0.16, 0.165, 0.18), rough=0.5)
    for i, (x, bw) in enumerate(((-0.026, 0.014), (-0.008, 0.014), (0.0125, 0.020))):
        o = plate(f"pager_button_{i}", rounded(bw, 0.0065, 0.0030), 0.0016, btn, e, z=0.0, bevel=0.0004)
        o.location = (x, -0.0175, 0.0)
    led = glow_mat("pager_led", (1.0, 0.03, 0.01), 2.2, "led", off=0.02)
    R["mats"]["led"] = led
    Ink().disc(0, 0, 0.0021, 20).build("pager_led", led, e, 0.0006).location = (0.0375, 0.0085, 0.0006)
    # the belt clip it leans on
    clip = tube("pager_clip", [(0, h * 0.80, -d - 0.001), (0, h * 0.70, -d - 0.010), (0, 0.004, -d - 0.0125)], 0.0045, body, lean)
    clip.scale = (3.0, 1, 1)
    li = bpy.data.lights.new("pager_glow", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", 0.064, 0.022, GLOW_W, (0.45, 1.0, 0.38)
    lo = e2f.link(bpy.data.objects.new("pager_glow", li), dp.COL)
    lo.parent, lo.location, lo.rotation_euler = scr, (0, 0, 0.003), (math.pi, 0, 0)
    lo.visible_camera = False
    R["lights"]["glow"] = li
    R["glow"], R["pager"], R["shake"] = li, root, shake


def bed_lamp(x, y):
    """A table lamp, off: a ribbed ceramic base and a linen drum shade."""
    root = emp("bed_lamp", None, (x, y, N_TOP))
    cer = dp.mat_mottled("lamp_ceramic", (0.30, 0.34, 0.38), rough=0.30, scale=90.0, contrast=0.18, bump=0.05)
    prof = [(0.0, 0.0), (0.0, 0.052), (0.006, 0.055)] + [(0.010 + 0.17 * k / 20, 0.026 + 0.045 * math.sin(math.pi * (0.22 + 0.72 * k / 20)) ** 1.3) for k in range(21)] + [(0.190, 0.016), (0.200, 0.016), (0.200, 0.0)]
    vlathe("lamp_body", prof, 64, [cer], parent=root)
    vlathe("lamp_neck", [(0.198, 0.0), (0.198, 0.008), (0.300, 0.008), (0.300, 0.0)], 24, [mat("brass")], parent=root)
    linen, nd, bsdf = e2f.material("lamp_shade", Roughness=0.92, **{"Base Color": e2f.rgba(0.56, 0.52, 0.45)})
    co = e2f.object_coords(nd)
    n = nd.noise(900.0, 3.0, 0.6, co)
    nd.set(bsdf, "Normal", nd.bump(n, strength=0.25, distance=0.0008))
    vlathe("lamp_shade", [(0.215, 0.128), (0.415, 0.103), (0.415, 0.1005), (0.215, 0.1255)], 72, [linen], parent=root)
    for z, r in ((0.215, 0.1285), (0.411, 0.1040)):
        vlathe("lamp_trim", [(z, r - 0.002), (z, r + 0.001), (z + 0.005, r + 0.0005), (z + 0.005, r - 0.002)], 72, [linen], parent=root)
    return root


def alarm_clock(R, x, y, turn):
    """A small digital clock: 3:12, the time on the old picture."""
    root = emp("alarm", None, (x, y, N_TOP), (0, 0, math.radians(turn)))
    lean = emp("alarm_lean", root, (0, 0, 0.0), (math.radians(80), 0, 0))
    o = plate("alarm_body", rounded(0.105, 0.048, 0.007), 0.040, e2f.mat_plain("alarm_body", (0.012, 0.012, 0.013), rough=0.35), lean, z=-0.040, bevel=0.0015)
    o.location = (0, 0.0245, -0.040)
    red = glow_mat("alarm_digits", (1.0, 0.055, 0.020), 1.4, "alarm", off=0.03)
    R["mats"]["alarm"] = red
    ink_text("alarm_time", "3:12", 0.034, lean, 0, 0.0125, 0.0005, red, font="mono")
    return root


def build_nightstand(R):
    col = R["col"]
    shell(col, N_BACK, 2.4, -2.6, left=False, right=False)
    wood = oak()
    w, d = 0.56, 0.42
    top = plate("stand_top", rounded(w, d, 0.02), 0.022, wood, None, bevel=0.003)
    top.location = (0.03, N_BACK - 0.02 - d / 2, N_TOP - 0.022)
    cy = N_BACK - 0.02 - d / 2
    e2f.box("stand_body", (w - 0.03, d - 0.03, 0.24), (0.03, cy + 0.005, N_TOP - 0.022 - 0.12), col, wood, bevel=0.002)
    e2f.box("stand_drawer", (w - 0.05, 0.016, 0.20), (0.03, cy - d / 2 + 0.014, N_TOP - 0.022 - 0.118), col, wood, bevel=0.003)
    k = vlathe("stand_knob", [(0.0, 0.0), (0.0, 0.006), (0.012, 0.006), (0.016, 0.013), (0.024, 0.013), (0.027, 0.010), (0.027, 0.0)], 32, [mat("brass")])
    k.rotation_euler = (0, 0, -math.pi / 2)
    k.location = (0.03, cy - d / 2 + 0.006, N_TOP - 0.13)
    for sx in (-1, 1):
        for sy in (-1, 1):
            e2f.box("stand_leg", (0.034, 0.034, N_TOP - 0.262), (0.03 + sx * (w / 2 - 0.04), cy + sy * (d / 2 - 0.045), (N_TOP - 0.262) / 2), col, wood, bevel=0.003)
    bed_lamp(0.185, 0.095)
    alarm_clock(R, -0.150, 0.045, 14)
    g = dp.water_glass(0.055)
    g.root.location = (0.225, -0.105, N_TOP + 0.0002)
    bk = desk.notebook(0, 0, 0)
    bk.location, bk.rotation_euler = (-0.140, -0.095, N_TOP + 0.0002), (0, 0, math.radians(97))
    bk.scale = (0.8, 0.8, 1.0)
    pager(R)

    # the bed at the left: headboard, mattress, a pillow, the duvet's edge
    linen = dp.mat_mottled("bed_linen", (0.52, 0.54, 0.58), rough=0.95, scale=900.0, contrast=0.08, bump=0.12)
    duvet = dp.mat_mottled("bed_duvet", (0.22, 0.27, 0.36), rough=0.95, scale=1100.0, contrast=0.10, bump=0.15)
    board = dp.mat_mottled("bed_headboard", (0.20, 0.21, 0.23), rough=0.95, scale=1400.0, contrast=0.2, bump=0.25)
    cushion("headboard", (1.60, 1.06, 0.08), board, None, (-1.17, N_BACK - 0.05, 0.50), (math.pi / 2, 0, 0), n=12)
    cushion("mattress", (1.54, 2.2, 0.26), linen, None, (-1.17, -0.98, 0.42), n=9)
    cushion("pillow", (0.66, 0.42, 0.17), linen, None, (-0.80, -0.08, 0.63), (math.radians(16), 0, math.radians(4)), n=2.9, wobble=0.018, cuts=28)
    cushion("duvet", (1.62, 1.75, 0.20), duvet, None, (-1.17, -1.22, 0.53), n=5, wobble=0.045, cuts=40, seed=5)

    # moonlight through a window that stands off camera at the left: its bars fall across the wall
    sun = bpy.data.lights.new("moon", "SUN")
    sun.energy, sun.color, sun.angle = 2.2, (0.55, 0.70, 1.0), math.radians(0.9)
    so = e2f.link(bpy.data.objects.new("moon", sun), col)
    dv = Vector((0.74, 0.55, -0.40)).normalized()
    so.rotation_euler = dv.to_track_quat("-Z", "Y").to_euler()
    R["lights"]["moon"] = sun
    gx, black = -2.4, mat("matte_black")
    aim = Vector((-0.02, N_BACK, 0.98))
    c = aim - dv * ((aim.x - gx) / dv.x)
    ww, wh = 0.80, 0.80
    big = 6.0
    parts = [((0.02, big, big), (0, 0, wh / 2 + big / 2)), ((0.02, big, big), (0, 0, -wh / 2 - big / 2)),
             ((0.02, big, wh), (0, ww / 2 + big / 2, 0)), ((0.02, big, wh), (0, -ww / 2 - big / 2, 0)),
             ((0.03, 0.045, wh), (0, 0, 0)), ((0.03, ww, 0.045), (0, 0, 0))]
    for i, (s, o) in enumerate(parts):
        g = e2f.box(f"moon_window_{i}", s, (c.x + o[0], c.y + o[1], c.z + o[2]), col, black, bevel=0)
        g.visible_camera = g.visible_glossy = g.visible_diffuse = False
    fill = e2f.area_light("night_fill", (-1.5, -1.9, 2.1), (0.0, 0.0, 0.6), (1.6, 1.2), 7.0, (0.42, 0.58, 1.0), col)
    fill.visible_glossy = False
    R["lights"]["fill"] = fill.data


def set_glow(R, frame, v):
    for m in value_mats(R, "glow"):
        seq.val_keys(m, "glow", [(frame, v)])
    e2f.key(R["glow"], "energy", frame, GLOW_W * v)


def key_buzz(R, a, b, on=16, off=12, strength=1.0, before=0.0, rest=0.5, seed=2):
    """`before` is the screen's glow until a, `rest` its glow between bursts."""
    rnd = random.Random(seed)
    sh = R["shake"]
    f = a
    set_glow(R, a - 1, before)
    key_value(R, "led", [(a - 1, 0.0)])
    loc, rot = [(a - 1, (0, 0, 0))], [(a - 1, (0, 0, 0))]
    drift = 0.0
    while f < b:
        e = min(f + on, b)
        for k in range(f, e):
            env = min(1.0, (k - f + 1) / 2.0, (e - k) / 2.0) * strength
            s = 1 if (k - f) % 2 else -1
            drift += 0.00004 * strength
            loc.append((k, (s * 0.0011 * env * rnd.uniform(0.6, 1), drift + 0.0004 * env * rnd.uniform(-1, 1), 0.0005 * env * rnd.random())))
            rot.append((k, (0, math.radians(0.9 * env * rnd.uniform(-1, 1)), math.radians(s * 1.5 * env * rnd.uniform(0.6, 1)))))
        loc.append((e, (0, drift, 0)))
        rot.append((e, (0, 0, 0)))
        set_glow(R, f, 1.0)
        set_glow(R, e, 1.0)
        key_value(R, "led", [(f, 1.0), (e, 1.0)])
        if e + 3 < b:
            set_glow(R, e + 3, rest)
            set_glow(R, e + off - 1, rest)
            key_value(R, "led", [(e + 2, 0.0), (e + off - 1, 0.0)])
        f = e + off
    seq.keys(sh, "location", loc, linear=True)
    seq.keys(sh, "rotation_euler", rot, linear=True)


# ----------------------------------------------------------------------------- DISPATCH

D_BACK = 1.75
D_DESK = (2.50, 0.86)
MAP_W, MAP_H = 3.10, 1.50
MAP_Z = 2.02
MAP_Y = D_BACK - 0.055
SCREEN_AT = (0.0, 0.16, desk.DESK_Z + 0.325)
CALLER = (0.42, 0.03)                                        # on the map
XS = (-1.40, -1.14, -0.86, -0.55, -0.30, 0.02, 0.36, 0.62, 0.93, 1.20, 1.42)
YS = (-0.62, -0.40, -0.17, 0.10, 0.31, 0.56)
MAJOR_X, MAJOR_Y = (2, 5, 8), (1, 3)
ROUTES = [  # corner to corner on (column, row) numbers of the grid
    [(0, 3), (2, 3), (2, 5), (5, 5)], [(5, 0), (5, 3), (7, 3)], [(8, 5), (8, 1), (10, 1)], [(4, 1), (1, 1), (1, 4)], [(10, 3), (6, 3), (6, 5)],
    [(3, 5), (3, 2), (0, 2)], [(7, 1), (7, 4), (9, 4)], [(2, 0), (2, 1), (5, 1)], [(9, 0), (9, 2), (6, 2)], [(6, 0), (6, 1), (3, 1)]]
GREEN, BLUE = (0.035, 0.72, 0.13), (0.045, 0.36, 0.95)


def map_mat(name, color, strength):
    """A lit display surface that still catches the room's light; Value "map" (1) is its brightness."""
    m, nd, bsdf = e2f.material(name, Roughness=0.34, **{"Base Color": e2f.gray(0.01), "Emission Color": e2f.rgba(*color)})
    v = nd.new("ShaderNodeValue", name="map", label="map")
    v.outputs[0].default_value = 1.0
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", v.outputs[0], strength))
    return m


def wall_map(R):
    root = emp("map", None, (0, MAP_Y, MAP_Z), (math.radians(90), 0, 0))
    w, h = MAP_W, MAP_H
    slab("map_case", w + 0.07, h + 0.07, 0.045, e2f.mat_plain("map_case", (0.016, 0.017, 0.019), rough=0.38), root, z=-0.040, bevel=0.006)
    M = {"map_base": map_mat("map_base", (0.005, 0.013, 0.031), 1.0), "map_block": map_mat("map_block", (0.009, 0.024, 0.054), 1.0),
         "map_park": map_mat("map_park", (0.007, 0.040, 0.030), 1.0), "map_water": map_mat("map_water", (0.006, 0.042, 0.105), 1.0),
         "map_street": map_mat("map_street", (0.045, 0.090, 0.175), 1.0), "map_major": map_mat("map_major", (0.095, 0.170, 0.310), 1.0)}
    R["mats"].update(M)
    slab("map_panel", w, h, 0.004, M["map_base"], root, z=0.005)
    x_edges, y_edges = (-w / 2,) + XS + (w / 2,), (-h / 2,) + YS + (h / 2,)

    def shore(x):
        return -0.50 + 0.10 * math.sin(1.5 * x + 0.9) + 0.045 * math.sin(3.7 * x)
    blocks, parks, minor, major = Ink(), Ink(), Ink(), Ink()
    rnd = random.Random(21)
    for i in range(len(x_edges) - 1):
        for j in range(len(y_edges) - 1):
            x0, x1, y0, y1 = x_edges[i] + 0.016, x_edges[i + 1] - 0.016, y_edges[j] + 0.016, y_edges[j + 1] - 0.016
            if x1 - x0 < 0.03 or y1 - y0 < 0.03:
                continue
            if (i, j) in ((3, 4), (4, 4), (9, 2)):
                parks.rect(x0, y0, x1, y1)
                continue
            n, m2 = max(1, round((x1 - x0) / 0.10)), max(1, round((y1 - y0) / 0.10))
            for a in range(n):
                for b in range(m2):
                    if rnd.random() < 0.10:
                        continue
                    g = 0.005
                    blocks.rect(x0 + (x1 - x0) * a / n + g, y0 + (y1 - y0) * b / m2 + g, x0 + (x1 - x0) * (a + 1) / n - g, y0 + (y1 - y0) * (b + 1) / m2 - g)
    for i, x in enumerate(XS):
        (major if i in MAJOR_X else minor).rect(x - (0.011 if i in MAJOR_X else 0.0055), -h / 2, x + (0.011 if i in MAJOR_X else 0.0055), h / 2)
    for j, y in enumerate(YS):
        (major if j in MAJOR_Y else minor).rect(-w / 2, y - (0.011 if j in MAJOR_Y else 0.0055), w / 2, y + (0.011 if j in MAJOR_Y else 0.0055))
    dg = [(-w / 2 + 0.01 + 1.38 * k / 24, -0.30 + 1.04 * (0.62 * k / 24 + 0.38 * (k / 24) ** 2.2)) for k in range(25)]
    diag = Ink().poly(dg, 0.022)
    seams = Ink()                            # the display is a wall of 4 x 2 panels
    for k in (1, 2, 3):
        seams.rect(-w / 2 + w * k / 4 - 0.0022, -h / 2, -w / 2 + w * k / 4 + 0.0022, h / 2)
    seams.rect(-w / 2, -0.0022, w / 2, 0.0022)
    seams.build("map_seams", mat("black"), root, 0.0122)
    water = Ink()
    n = 60
    for k in range(n):
        x0, x1 = -w / 2 + w * k / n, -w / 2 + w * (k + 1) / n
        water.polys.append([(x0, -h / 2), (x1, -h / 2), (x1, shore(x1) - 0.10), (x0, shore(x0) - 0.10)])
    blocks.build("map_blocks", M["map_block"], root, 0.0094)
    parks.build("map_parks", M["map_park"], root, 0.0096)
    water.build("map_water", M["map_water"], root, 0.0100)
    minor.build("map_streets", M["map_street"], root, 0.0104)
    major.build("map_roads", M["map_major"], root, 0.0108)
    diag.build("map_diagonal", M["map_major"], root, 0.0112)

    # the caller: one flat pane whose shader draws the circle, so its line keeps its width as it widens
    m = bpy.data.materials.new("map_caller")
    m.use_nodes = True
    nd = e2f.Nodes(m.node_tree)
    for nn in list(nd.n):
        if nn.type == "BSDF_PRINCIPLED":
            nd.n.remove(nn)
    out = next(nn for nn in nd.n if nn.type == "OUTPUT_MATERIAL")
    rad = nd.new("ShaderNodeValue", name="radius", label="radius").outputs[0]
    op = nd.new("ShaderNodeValue", name="caller", label="caller").outputs[0]
    rad.default_value, op.default_value = 0.06, 1.0
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep.outputs["X"], 2.0), nd.math("POWER", sep.outputs["Y"], 2.0)))
    inside = nd.math("LESS_THAN", r, rad)
    ring = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", r, rad)), 0.0065)
    ang = nd.math("DIVIDE", nd.math("ARCTAN2", sep.outputs["Y"], sep.outputs["X"]), 2 * math.pi)
    dash = nd.math("LESS_THAN", nd.math("FRACT", nd.math("MULTIPLY", nd.math("ADD", ang, 0.5), 36.0)), 0.62)
    dash = nd.math("MAXIMUM", dash, nd.math("LESS_THAN", rad, 0.12))
    dot = nd.math("LESS_THAN", r, 0.013)
    alpha = nd.math("MAXIMUM", nd.math("MAXIMUM", nd.math("MULTIPLY", ring, dash), dot), nd.math("MULTIPLY", inside, 0.17))
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(1.0, 0.36, 0.025), "Strength": 1.0})
    tr = nd.new("ShaderNodeBsdfTransparent")
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("MULTIPLY", alpha, op), mx.inputs[0])
    nd.l.new(tr.outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    pane = Ink().rect(-0.70, -0.70, 0.70, 0.70).build("map_caller", m, root, 0.0130)
    pane.location = (CALLER[0], CALLER[1], 0.0130)
    pane.visible_shadow = False
    R["mats"]["caller"] = m
    R["caller"] = (CALLER[0], MAP_Y - 0.013, MAP_Z + CALLER[1])

    # vehicle dots: one material; each dot's color and opacity are the object's own color
    m = bpy.data.materials.new("map_dot")
    m.use_nodes = True
    nd = e2f.Nodes(m.node_tree)
    for nn in list(nd.n):
        if nn.type == "BSDF_PRINCIPLED":
            nd.n.remove(nn)
    out = next(nn for nn in nd.n if nn.type == "OUTPUT_MATERIAL")
    info = nd.new("ShaderNodeObjectInfo")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep.outputs["X"], 2.0), nd.math("POWER", sep.outputs["Y"], 2.0)))
    core = nd.math("LESS_THAN", r, 0.028)
    rim = nd.math("MULTIPLY", nd.math("GREATER_THAN", r, 0.0225), core)
    halo = nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", r, 0.085), clamp=True), 2.0), 0.40)
    em = nd.new("ShaderNodeEmission", inputs={"Strength": 0.95})
    nd.l.new(nd.mix(rim, info.outputs["Color"], e2f.gray(0.80)), em.inputs["Color"])
    tr = nd.new("ShaderNodeBsdfTransparent")
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("MULTIPLY", nd.math("MAXIMUM", core, halo), info.outputs["Alpha"]), mx.inputs[0])
    nd.l.new(tr.outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    R["mats"]["dot"] = m
    R["dots"] = []
    for i in range(len(ROUTES)):
        o = Ink().disc(0, 0, 0.085, 32).build(f"map_dot_{i}", m, root, 0.0150 + 0.0004 * i)
        o.color = (*(GREEN if i % 3 == 1 else BLUE), 1.0)
        o.visible_shadow = False
        x, y = _route(i, 0.25)
        o.location.x, o.location.y = x, y
        R["dots"].append(o)
    R["map"], R["map_at"], R["map_size"] = root, (0, MAP_Y, MAP_Z), (w, h)


def _route(i, u):
    """Where dot i is after the fraction u of its route."""
    pts = [(XS[a], YS[b]) for a, b in ROUTES[i]]
    seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
    d = max(0.0, min(1.0, u)) * sum(seg)
    for p, q, s in zip(pts, pts[1:], seg):
        if d <= s:
            return p[0] + (q[0] - p[0]) * d / s, p[1] + (q[1] - p[1]) * d / s
        d -= s
    return pts[-1]


def key_dots(R, a, b, speed=1.0):
    """All dots drive their routes at .11 to .17 m/s on the map (times speed), corners included; they stop at the end."""
    for i, o in enumerate(R["dots"]):
        pts = [(XS[p], YS[q]) for p, q in ROUTES[i]]
        total = sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))
        v = (0.11 + 0.06 * ((i * 7) % 5) / 4) * speed / 30.0 / total
        u0 = 0.04 + 0.30 * ((i * 3) % 7) / 6
        loc = []
        for f in list(range(a, b, 4)) + [b]:
            x, y = _route(i, u0 + v * (f - a))
            loc.append((f, (x, y, o.location.z)))
        seq.keys(o, "location", loc, linear=True)


def fade_dots(R, a, b=None, dur=10):
    n = len(R["dots"])
    order = random.Random(6).sample(range(n), n)
    frames = list(a) if isinstance(a, (list, tuple)) else [round(a + (b - dur - a) * k / (n - 1)) for k in range(n)]
    for k, i in enumerate(order):
        o = R["dots"][i]
        c = tuple(o.color)[:3]
        f = frames[min(k, len(frames) - 1)]
        seq.keys(o, "color", [(f, (*c, 1.0)), (f + 2, (*c, 0.35)), (f + 4, (*c, 0.9)), (f + dur, (*c, 0.0))], linear=True)


def monitor(name, x, y, yaw, w=0.62, h=0.355):
    """A thin monitor on a stand; returns the empty of its picture plane (local XY, x right, y up)."""
    root = emp(name, None, (x, y, desk.DESK_Z), (0, 0, math.radians(yaw)))
    black = e2f.mat_plain("monitor_black", (0.013, 0.013, 0.014), rough=0.42)
    base = plate(name + "_base", rounded(0.22, 0.17, 0.02), 0.008, black, root, bevel=0.002)
    base.location = (0, 0.06, 0)
    e2f.box(name + "_neck", (0.045, 0.018, 0.30), (0, 0.075, 0.155), dp.COL, black, bevel=0.003).parent = root
    face = emp(name + "_face", root, (0, 0, 0.325), (math.radians(90), 0, 0))
    b = plate(name + "_case", rounded(w, h, 0.007), 0.020, black, face, z=-0.022, bevel=0.002)
    b.name = name + "_case"
    e2f.box(name + "_hub", (0.16, 0.12, 0.04), (0, -0.03, -0.040), dp.COL, black, bevel=0.006).parent = face
    glass, nd, bsdf = e2f.material(name + "_glass", Roughness=0.22, **{"Base Color": e2f.gray(0.006), "Emission Color": e2f.rgba(0.010, 0.022, 0.046), "Emission Strength": 1.0})
    slab(name + "_panel", w - 0.014, h - 0.014, 0.0012, glass, face, z=-0.0018)
    return face


def wave_mat(name, color, k1, k2):
    """A sound wave drawn by the shader; Value "phase" runs it."""
    m, sock = e2f.mat_emission(name, color, 1.0)
    nd = e2f.Nodes(m.node_tree)
    ph = nd.new("ShaderNodeValue", name="phase", label="phase").outputs[0]
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    x = sep.outputs["X"]
    env = nd.math("ADD", 0.45, nd.math("MULTIPLY", nd.math("SINE", nd.math("SUBTRACT", nd.math("MULTIPLY", x, 17.0), nd.math("MULTIPLY", ph, 0.35))), 0.45))
    s = nd.math("ADD", nd.math("MULTIPLY", nd.math("SINE", nd.math("SUBTRACT", nd.math("MULTIPLY", x, k1), ph)), 0.026),
                nd.math("MULTIPLY", nd.math("SINE", nd.math("SUBTRACT", nd.math("MULTIPLY", x, k2), nd.math("MULTIPLY", ph, 1.7))), 0.014))
    d = nd.math("ABSOLUTE", nd.math("SUBTRACT", sep.outputs["Y"], nd.math("MULTIPLY", s, env)))
    on = nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", d, 0.0042), clamp=True)
    nd.l.new(nd.math("ADD", 0.012, nd.math("MULTIPLY", on, 1.0)), sock)
    return m


def screens(R):
    f = monitor("screen", SCREEN_AT[0], SCREEN_AT[1], 0)
    R["screen"], R["screen_at"] = f, SCREEN_AT
    M = R["mats"]
    M["call"] = glow_mat("scr_call", (0.055, 0.95, 0.20), 1.15, "call", off=0.0)
    M["call_bg"] = glow_mat("scr_call_bg", (0.003, 0.034, 0.011), 1.0, "call", off=0.10)
    M["address"] = glow_mat("scr_address", (1.0, 0.93, 0.80), 1.0, "address", off=0.16)
    M["field"] = glow_mat("scr_field", (0.020, 0.042, 0.080), 1.0, "address", off=0.45)
    M["cursor"] = glow_mat("scr_cursor", (1.0, 0.80, 0.42), 1.3, "cursor", off=0.03)
    dim = glow_mat("scr_dim", (0.10, 0.17, 0.27), 1.0)
    z = 0.0008
    Ink().rect(-0.288, 0.152, 0.288, 0.166).build("scr_bar", dim, f, z)
    Ink().rect(-0.280, 0.016, 0.280, 0.142).build("scr_card", M["call_bg"], f, z)
    Ink().frame(-0.278, 0.018, 0.278, 0.140, 0.0036).disc(-0.254, 0.1175, 0.0080, 28).build("scr_card_line", M["call"], f, z + 0.0004)
    ink_text("scr_911", "9-1-1", 0.032, f, -0.238, 0.106, z + 0.0004, M["call"], align="LEFT")
    t = ink_text("scr_connected", "CALL CONNECTED", 0.062, f, 0, 0.038, z + 0.0004, M["call"])
    dp.fit_width(t, 0.525)
    ink_text("scr_address", "ADDRESS?", 0.037, f, -0.278, -0.035, z + 0.0004, M["address"], align="LEFT")
    Ink().rect(-0.278, -0.128, 0.278, -0.050).build("scr_field", M["field"], f, z)
    Ink().frame(-0.278, -0.128, 0.278, -0.050, 0.0030).build("scr_field_line", M["address"], f, z + 0.0004)
    Ink().rect(-0.260, -0.114, -0.2545, -0.064).build("scr_cursor", M["cursor"], f, z + 0.0004)

    # left: the two sides of the call as sound waves; right: the units, as rows of plain bars
    f = monitor("screen_left", -0.655, 0.060, 20)
    for i, (y, c, k1, k2) in enumerate(((0.070, (0.14, 0.60, 0.95), 62.0, 131.0), (-0.075, (0.10, 0.80, 0.42), 48.0, 117.0))):
        M[f"wave_{i}"] = wave_mat(f"scr_wave_{i}", c, k1, k2)
        Ink().rect(-0.275, -0.055, 0.275, 0.055).build(f"scr_wave_{i}", M[f"wave_{i}"], f, z).location = (0, y, z)
        Ink().frame(-0.279, y - 0.059, 0.279, y + 0.059, 0.0018).build("scr_wave_line", dim, f, z + 0.0004)
    Ink().rect(-0.279, 0.140, -0.150, 0.150).rect(-0.279, -0.005, -0.170, 0.005).build("scr_wave_head", dim, f, z + 0.0004)
    f = monitor("screen_right", 0.655, 0.060, -20)
    rnd = random.Random(5)
    bars, green, blue, rows = Ink(), Ink(), Ink(), Ink()
    for i in range(8):
        y = 0.125 - 0.037 * i
        rows.rect(-0.279, y - 0.0145, 0.279, y + 0.0145)
        bars.words(-0.235, -0.235 + rnd.uniform(0.10, 0.22), y - 0.0045, 0.009, rnd).words(0.05, 0.05 + rnd.uniform(0.06, 0.13), y - 0.0045, 0.009, rnd)
        (green if i in (1, 4, 6) else blue).disc(-0.260, y, 0.0072, 24)
        (green if i in (1, 4, 6) else blue).rect(0.205, y - 0.0065, 0.268, y + 0.0065)
    rows.build("scr_rows", glow_mat("scr_row", (0.014, 0.032, 0.062), 1.0), f, z)
    bars.build("scr_bars", glow_mat("scr_bar_text", (0.22, 0.32, 0.44), 1.0), f, z + 0.0004)
    green.build("scr_green", glow_mat("scr_unit_green", (0.05, 0.55, 0.16), 1.0), f, z + 0.0004)
    blue.build("scr_blue", glow_mat("scr_unit_blue", (0.08, 0.32, 0.62), 1.0), f, z + 0.0004)


def headset(x, y, turn=0.0):
    """A wired headset lying on its side: the band is parallel to the desk, the open end toward the camera."""
    root = emp("headset", None, (x, y, desk.DESK_Z), (0, 0, math.radians(turn)))
    shellm = dp.mat_mottled("headset_shell", (0.030, 0.031, 0.034), rough=0.42, scale=2400.0, contrast=0.2, bump=0.08)
    foam = dp.mat_mottled("headset_foam", (0.016, 0.016, 0.017), rough=0.98, scale=1500.0, contrast=0.6, bump=0.7)
    steel = mat("alu")
    zc = 0.0375
    R0, hw = 0.092, 0.078                      # crown height above the cups, half width at the cups
    arc = [(hw * 1.06 * math.sin(math.radians(a)), 0.022 + R0 * 1.12 * math.cos(math.radians(a)), zc) for a in range(-84, 85, 12)]
    band = tube("headset_band", arc, 0.0032, steel, root)
    pad = tube("headset_pad", arc[3:-3], 0.0062, foam, root)
    for o in (band, pad):                      # a flat strap, not a wire
        o.scale = (1, 1, 2.6)
        o.location.z = zc * (1 - 2.6)
    for s in (-1, 1):
        cup = emp("headset_cup", root, (s * hw, 0.0, zc), (0, 0, math.radians(s * 7)))
        o = e2f.lathe("headset_shell", [(s * u, r) for u, r in ((0.004, 0.0), (0.004, 0.031), (0.010, 0.033), (0.018, 0.030), (0.022, 0.022), (0.022, 0.0))], 64, dp.COL, [shellm])
        o.parent = cup
        o = e2f.lathe("headset_ring", [(s * u, r) for u, r in ((0.0215, 0.0), (0.0215, 0.013), (0.0232, 0.012), (0.0232, 0.0))], 48, dp.COL, [steel])
        o.parent = cup
        prof = [(-0.004 + 0.0105 * math.cos(math.radians(a)), 0.0255 + 0.0105 * math.sin(math.radians(a))) for a in range(0, 360, 30)]
        o = e2f.lathe("headset_foam", [(s * u, r) for u, r in prof], 64, dp.COL, [foam])
        o.parent = cup
        o = e2f.lathe("headset_mesh", [(s * u, r) for u, r in ((-0.002, 0.0), (-0.002, 0.026), (0.004, 0.026), (0.004, 0.0))], 48, dp.COL, [mat("rubber")])
        o.parent = cup
        tube("headset_yoke", [(s * 0.013, 0.0, 0.0), (s * 0.016, 0.026, 0.0), (s * 0.006, 0.048, 0.0)], 0.0055, shellm, cup)
    hx = -hw - 0.016
    tube("headset_boom", [(hx, 0.0, zc), (hx - 0.010, -0.045, zc - 0.004), (hx + 0.020, -0.095, zc - 0.018), (hx + 0.060, -0.118, 0.0115)], 0.0026, steel, root)
    m = cushion("headset_mic", (0.034, 0.019, 0.019), foam, root, (hx + 0.074, -0.123, 0.0105), (0, 0, math.radians(-18)), n=2.3, cuts=8)
    m.name = "headset_mic"
    tube("headset_cable", [(hx, 0.004, 0.012), (hx - 0.05, 0.03, 0.0032), (hx - 0.12, 0.02, 0.0030), (hx - 0.16, 0.09, 0.0030), (hx - 0.09, 0.17, 0.0030), (hx - 0.13, 0.27, 0.0030), (hx - 0.10, 0.40, 0.0030)], 0.0024, mat("rubber"), root)
    return root


def keyboard(x, y):
    root = emp("keyboard", None, (x, y, desk.DESK_Z))
    plate("keyboard_base", rounded(0.440, 0.135, 0.008), 0.012, e2f.mat_plain("keyboard_base", (0.030, 0.031, 0.033), rough=0.5), root, bevel=0.002)
    keym = e2f.mat_plain("keyboard_key", (0.055, 0.057, 0.060), rough=0.62)
    bm = bmesh.new()
    p = 0.0190
    rows = [[1] * 22, [1] * 22, [1.5] + [1] * 19 + [1.5], [1.75] + [1] * 18 + [2.25], [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25] + [1] * 8 + [0.25]]
    for j, row in enumerate(rows):
        cx = -0.209
        for u in row:
            w = u * p
            if u >= 1 and cx + w <= 0.2125:
                r = bmesh.ops.create_cube(bm, size=1.0)
                for v in r["verts"]:
                    top = v.co.z > 0
                    v.co = Vector((cx + w / 2 + v.co.x * (w - (0.0055 if top else 0.0026)), 0.046 - 0.0225 * j + v.co.y * (0.0150 if top else 0.0180), 0.0120 + (0.0065 if top else 0.0)))
            cx += w
    o = e2f._finish("keyboard_keys", bm, dp.COL, 0, 0.0008, [keym])
    o.parent = root
    root.rotation_euler = (math.radians(3), 0, 0)
    root.location.z += 0.0036
    return root


def build_dispatch(R):
    col = R["col"]
    shell(col, D_BACK, 3.4, -3.0)
    w, d = D_DESK
    tt, Z = 0.028, desk.DESK_Z
    steel = e2f.mat_plain("desk_steel", (0.016, 0.016, 0.018), rough=0.5)
    e2f.box("desk_top", (w, d, tt), (0, 0, Z - tt / 2), col, oak(), bevel=0.003)
    for sx in (-1, 1):
        e2f.box(f"desk_side_{sx}", (0.036, d - 0.14, Z - tt), (sx * (w / 2 - 0.12), 0, (Z - tt) / 2), col, steel, bevel=0.002)
    e2f.box("desk_stretcher", (w - 0.26, 0.018, 0.30), (0, d / 2 - 0.10, Z - tt - 0.15), col, steel, bevel=0.002)
    # oak slats on both sides of the map, on a dark backing
    x0, sw, sp, top = MAP_W / 2 + 0.16, 0.040, 0.068, 2.95
    for sx in (-1, 1):
        e2f.box(f"slat_back_{sx}", (3.4 - x0, 0.012, top - 0.12), (sx * (x0 + 3.4) / 2, D_BACK - 0.006, (top + 0.12) / 2), col, mat("matte_black"), bevel=0)
    bm = bmesh.new()
    n = int((3.4 - x0) / sp)
    for sx in (-1, 1):
        for k in range(n):
            for v in bmesh.ops.create_cube(bm, size=1.0)["verts"]:      # built lying along X, for the grain, then turned upright
                v.co = Vector((v.co.x * (top - 0.12), sx * (x0 + 0.03 + sp * k) + v.co.y * sw, v.co.z * 0.030))
    sl = e2f._finish("slats", bm, col, 0, 0.0015, [oak()])
    sl.matrix_world = Matrix(((0, 1, 0, 0), (0, 0, -1, D_BACK - 0.027), (1, 0, 0, (top + 0.12) / 2), (0, 0, 0, 1)))
    wall_map(R)
    screens(R)
    R["headset"] = headset(-0.385, -0.110, turn=14)
    keyboard(0.02, -0.165)
    ms = cushion("mouse", (0.060, 0.104, 0.036), e2f.mat_plain("mouse", (0.022, 0.022, 0.024), rough=0.42), None, (0.335, -0.165, Z + 0.013), (0, 0, math.radians(-8)), n=2.6)
    ms.name = "mouse"
    mg = desk.mug(0.60, -0.09, turn=-40)
    pn = as_instance("notepad", notepad)
    pn(0.63, -0.285, Z + 0.0002, -9)
    lamp, li = desk.desk_lamp(col, 1.6)
    lamp.location.x = -1.12
    lamp.location.y = 0.22
    R["lights"]["lamp"], R["lamp"], R["mug"] = li, lamp, mg
    ch = as_instance("chair", conference_chair)
    R["chairs"] = [ch(0.30, -0.98, 0, 24)]

    def lum(name, loc, aim, size, power, color, spread=None):
        o = e2f.area_light(name, loc, aim, size, power, color, col, spread=spread)
        o.visible_camera = o.visible_glossy = False
        R["lights"][name] = o.data
    lum("ceiling", (-0.8, -1.3, 3.0), (0.0, 0.1, 0.8), (2.2, 1.2), 46.0, (1.0, 0.95, 0.88))
    lum("cove", (0.0, 1.15, 3.15), (0.0, D_BACK, 2.6), (4.4, 0.15), 9.0, (0.62, 0.78, 1.0))
    lum("map_light", (0.0, MAP_Y - 0.10, MAP_Z), (0.0, -0.6, 0.76), (MAP_W, MAP_H), 9.0, (0.35, 0.58, 1.0))
    lum("screen_light", (0.0, 0.12, Z + 0.33), (0.0, -0.6, Z - 0.1), (1.6, 0.30), 1.6, (0.45, 0.72, 1.0))


def key_cursor(R, a, b, period=30):
    pts, f, v = [], a, 1.0
    while f < b:
        pts += [(f, v), (min(b, f + period // 2) - 1, v)]
        f, v = f + period // 2, 1.0 - v
    key_value(R, "cursor", pts, linear=True)


# ----------------------------------------------------------------------------- build, views


def build_rooms(state, scene=None):
    if state not in STATES:
        raise ValueError(f"rooms: no state {state!r}; there are {STATES}")
    dp.reset_materials()
    col = e2f.collection("room_" + state.lower())
    dp.use_collection(col)
    R = {"col": col, "state": state, "lights": {}, "mats": {}}
    {"MEETING": build_meeting, "NIGHTSTAND": build_nightstand, "DISPATCH": build_dispatch}[state](R)
    if scene is not None:
        room_world(scene, state)
        scene.cycles.transparent_max_bounces = max(16, scene.cycles.transparent_max_bounces)
    return R


VIEWS = {   # name, target, az, dist, height, lens, fstop, shift
    "MEETING": [
        ("wide", (-0.02, 0.20, 1.17), 93, 2.85, 0.48, 27, 1.2, 0.0),
        ("clock", (CLOCK_AT[0] - 0.05, M_BACK, CLOCK_AT[1] - 0.08), 101, 2.0, -0.38, 52, 2.8, 0.0),
        ("envelope", (ENV_REST[0], ENV_REST[1], 0.86), 95, 1.30, 0.62, 34, 2.0, 0.0),
    ],
    "NIGHTSTAND": [
        ("stand", (0.02, -0.02, N_TOP + 0.090), 97, 0.88, 0.20, 45, 4.0, 0.0),
        ("pager", (0.0, -0.085, N_TOP + 0.035), 82, 0.40, 0.085, 50, 4.0, -0.04),
        ("wide", (-0.12, 0.0, 0.74), 92, 1.95, 0.42, 38, 4.0, 0.0),
    ],
    "DISPATCH": [
        ("wide", (0.0, 0.55, 1.42), 92, 3.15, 0.20, 27, 5.6, 0.0),
        ("map", (0.12, MAP_Y, MAP_Z - 0.10), 97, 2.75, -0.18, 34, 4.0, 0.0),
        ("screen", (-0.10, 0.12, 1.03), 98, 1.05, 0.16, 36, 5.6, -0.02),
        ("headset", (-0.13, 0.10, 0.905), 109, 1.38, 0.30, 31, 4.0, 0.0),
    ],
}


def view(state, v):
    vs = VIEWS[state]
    return vs[v] if isinstance(v, int) else next(x for x in vs if x[0] == v)


def camera(state, v, frame=0, scene=None):
    name, target, az, dist, height, lens, fstop, shift = view(state, v)
    rig = desk.camera(f"cam_{state.lower()}_{name}", target, az, dist, height, lens, fstop, shift)
    if scene is not None:
        e2f.cut_to(scene, rig, frame)
    return rig


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "MEETING"
    scene = e2f.reset(frames=len(VIEWS[STATE]))
    e2f.cycles(scene, samples=48, threshold=0.03)
    R = build_rooms(STATE, scene)
    if "--motion" in argv:              # frames 100.. : the animation, first view
        camera(STATE, 0 if STATE != "NIGHTSTAND" else 1, 100, scene)
        scene.frame_end = 260
        if STATE == "MEETING":
            key_clock(R, 100, 240)
            key_envelope(R, 150, 168)
        elif STATE == "NIGHTSTAND":
            key_buzz(R, 105, 200)
        else:
            key_dots(R, 100, 250)
            fade_dots(R, 160, 240)
            key_value(R, "radius", [(130, 0.06), (190, 0.42)])
            key_value(R, "call", [(110, 0.0), (113, 1.0)])
            key_value(R, "phase", [(100, 0.0), (250, 30.0)], linear=True)
            key_cursor(R, 100, 250)
    else:
        for i in range(len(VIEWS[STATE])):
            camera(STATE, i, i, scene)
        if STATE == "NIGHTSTAND":
            set_glow(R, 0, 1.0)
        elif STATE == "DISPATCH":
            for i, o in enumerate(R["dots"]):             # frame 0 shows them all, frame 1 half of them
                c = tuple(o.color)[:3]
                seq.keys(o, "color", [(0, (*c, 1.0)), (1, (*c, float(i % 2)))], linear=True)
            key_value(R, "radius", [(0, 0.07), (1, 0.40)], linear=True)
            key_value(R, "address", [(0, 0.0), (1, 0.0), (2, 1.0)], linear=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in VIEWS[STATE]])
