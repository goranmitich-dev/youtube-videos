"""737 MAX (video 14, photoreal remake), HANGAR set: the pitch trim system as a cutaway exhibit (CUT) and the tail on
its rig with a brass protractor (RIG). Two demonstration machines standing in the lab room; never an aircraft.

    import trimsys as TS
    T = TS.build_trimsys(state, scene)              # "CUT" or "RIG": room, lights, machine; no cameras
    seq.shot_cam(scene, shot, TS.view_pose(state, view), push=0.05)
    build_trimsys(state, scene, plates=("HIGH SPEED ONLY", "HIGH SPEED", "LOW SPEED"), versions=("v1", "v2"),
                  speed_label="SPEED", page=False)   # the words on the props; page=True builds RIG's document stand

The airplane's nose would be toward -X (left of the picture), so a positive angle = leading edge UP = airplane nose DOWN.
The camera stands on the -Y side (az 90). Key a thing's start before its moves; all moves are eased between keys.

CUT: x -3.5 (trim wheel) .. 3.6 (elevator). One line: wheel, chain, front drum, cable loop, aft drum, gears, jackscrew, nut, tail.
  key_trim(T, frame, units, linear=False)   units = degrees of tail, -6..6 (built at 0). 6 wheel turns and 2 screw turns a degree.
  key_load(T, frame, t)      0..1: red air-load arrows (up under the tail's front, down on the elevator), force arrows at the nut,
                             the elevator's trailing edge goes up. run_load(T, f0, f1) staggers the arrows.
  key_speed(T, f0, f1, v0, v1)   the speed plate's digits roll;  T["speed"].put(v) sets them
  key_strain(T, frame, t)    0..1: wheel 7 degrees on, cable from slack to taut. run_strain(T, f0, f1): rocks, then stops dead
  key_lock(T, frame, dur=9)  the lock plate falls from 0.9 m up and sits on the wheel rim at frame + dur
  key_dim(T, frame, k)       all light (lamps, lit strips, world): 1 = full, 0.12 = the dim bay of shot 91
RIG: pivot at PIVOT, leading edge 1.75 m in front of it, the protractor just beyond it.
  key_step(T, frame, deg, frames=12, limit=7.5) -> the new angle;   key_tail(T, frame, deg) sets the angle outright
  key_wedge(T, frame, deg)   the red wedge 0..3 degrees (built at 0);   key_compare(T, frame, frames=12, a=0.6, b=2.5)
  key_blade(T, frame, deg)   the same angle as a long thin red wedge from the pivot to the protractor, in front of the tail (built at 0)
  key_plate(T, which, frame, face, frames=8)    which "high" | "low"; face "down" (edge-on) | "front" | "back"
  key_version(T, frame, n, frames=8)            n = 1 | 2
  key_count(T, frame, n, frames=6)              the counter rolls to n, landing at frame + frames
T: "state", "col", "M", "scene", "lights"; CUT "wheel", "tail", "elevator", "nut", "screw", "cable", "speed" (Tally), "lock",
   "arrows", "forces"; RIG "tail", "elevator", "wedge", "wedge2", "plates" {"high", "low", "version"}, "counter" (Tally),
   "page_stand" (page=True: an empty at the middle of the page's lower edge; the page's own axes: x right, z up, -y to the reader).

Stills:  bash blender/max737/podset.sh trimsys.py CUT out/max737/r3d/sets/trimsys/cut 0,1,2,3,4,5 50 16      (RIG: 0..5)
States CUT_MOVE (frames 0..220) and RIG_MOVE (0..150) play every move in turn: _demo_moves() is the example to copy.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
import engine  # noqa: E402
import engine_parts as ep  # noqa: E402
import lab  # noqa: E402  (Titan's: the room without its engine gear)
seq.fix_path()
import trimsys_parts as tp  # noqa: E402
from engine_parts import PI, Parts  # noqa: E402

STATES = ("CUT", "RIG")
PLATES = ("HIGH SPEED ONLY", "HIGH SPEED", "LOW SPEED")
VERSIONS = ("v1", "v2")

# CUT
WHEEL = (-2.95, -0.290, 1.80)        # middle of the near trim wheel
WHEEL_R = 0.135
DRUM_R = 0.070
FRONT, AFT = (-2.95, 0.95), (1.05, 0.95)
CABLE_Y, CHAIN_Y = -0.170, -0.225
SCREW_X = 1.30
HINGE = (2.75, 0.0, 1.55)            # the tail's pivot
ARM = HINGE[0] - SCREW_X
LEAD = 0.01265                       # the screw rises this much a turn
TURNS = 6.0                          # wheel turns per degree of tail
CHORD, WIDTH = 1.95, 0.84
# RIG
PIVOT = (0.55, 0.0, 1.62)
R_CHORD, R_WIDTH, R_HINGE = 2.60, 1.00, 0.673
R_LE = R_CHORD * R_HINGE             # pivot to leading edge: 1.75
JACK_X = PIVOT[0] - 1.25
PROT = (1.80, 2.36)                  # the protractor's inner and outer radius
PROT_Y = -0.20


# ----------------------------------------------------------------------------- lights and room


def _lights(col, state):
    A = {}

    def area(name, loc, aim, size, power, color=(1.0, 0.95, 0.88)):
        o = e2f.area_light("ts_" + name, loc, aim, size, power, color, col)
        o.visible_camera = False
        A[name] = o

    cool, warm = (0.78, 0.88, 1.0), (1.0, 0.93, 0.84)
    area("wall_wash", (0.0, 6.0, 8.2), (0.0, 8.0, 3.0), (20.0, 0.8), 260, cool)
    area("wall_wash_left", (-13.0, 6.0, 8.2), (-13.0, 8.0, 3.0), (10.0, 0.8), 160, cool)
    area("room_soft", (-4.0, -2.0, 8.6), (-4.0, 0.0, 0.0), (14.0, 6.0), 200, (0.95, 0.97, 1.0))
    if state == "CUT":
        area("key", (-1.2, -4.6, 4.9), (0.1, 0.0, 1.3), (7.0, 1.6), 560, warm)
        area("rim", (0.0, 3.6, 4.4), (0.0, 0.0, 1.4), (8.0, 0.8), 620, cool)
        area("top", (0.2, -0.5, 5.6), (0.2, 0.0, 1.2), (7.4, 0.6), 230, (0.96, 0.98, 1.0))
        area("low", (1.9, -3.4, 1.0), (1.9, 0.0, 1.4), (2.4, 0.7), 34, (0.95, 0.97, 1.0))
        area("wheel", (-4.3, -1.9, 2.7), WHEEL, (0.9, 0.9), 42, (1.0, 0.96, 0.9))
    else:
        area("key", (-2.6, -4.4, 4.4), (-0.2, 0.0, 1.4), (4.0, 1.8), 430, warm)
        area("rim", (0.4, 4.2, 4.2), (0.0, 0.0, 1.5), (5.0, 0.9), 560, cool)
        area("top", (-0.2, -0.3, 5.6), (-0.2, 0.0, 1.5), (4.6, 0.6), 200, (0.96, 0.98, 1.0))
        area("low", (1.3, -4.2, 1.5), (0.0, 0.0, 1.4), (2.0, 1.4), 60, (0.95, 0.97, 1.0))
    return A


# ----------------------------------------------------------------------------- CUT: the exhibit


def _trolley(P, x0, x1, y0=-0.42, y1=0.52, z=0.74, legs=(-3.2, -1.1, 1.0, 3.3)):
    """The exhibit's steel base: two rails, cross members, a deck, legs on leveling feet."""
    for y in (y0, y1):
        P.box("ts_frame", (x1 - x0, 0.06, 0.08), ((x0 + x1) / 2, y, z - 0.04))
        P.box("ts_frame", (legs[-1] - legs[0], 0.04, 0.04), ((legs[0] + legs[-1]) / 2, y, 0.22))
    for x in legs:
        for y in (y0, y1):
            P.box("ts_frame", (0.07, 0.06, z - 0.16), (x, y, (z + 0.0) / 2 + 0.0))
            P.box("ts_steel", (0.13, 0.12, 0.010), (x, y, 0.075))
            P.cyl("ts_bright", (x, y, 0.02), (x, y, 0.10), 0.013, 14)
            P.cyl("ts_rubber", (x, y, 0.0), (x, y, 0.024), 0.045, 28)
        P.box("ts_frame", (0.05, y1 - y0, 0.05), (x, (y0 + y1) / 2, 0.22))
        P.box("ts_frame", (0.05, y1 - y0, 0.07), (x, (y0 + y1) / 2, z - 0.045))
    P.box("ts_deck", (x1 - x0 - 0.06, y1 - y0 - 0.02, 0.012), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.006))
    P.box("ts_rubber", (x1 - x0 - 0.16, y1 - y0 - 0.14, 0.003), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.0128))


SEC = (-0.55, 1.95, 1.22)            # the lower lobe of the fuselage: middle (y, z) and radius
FRAMES = (-3.35, -2.90, -2.40, -1.90, -1.40, -0.90, -0.40, 0.10, 0.60)


def _lobe(P, key, a0, a1, r0, r1, x0, x1, n=40):
    """A curved strip of the fuselage's lower side between two angles (0 = straight down, 90 = level, far side)."""
    bm = P.bm(key)
    rows = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        s, c = math.sin(a), math.cos(a)
        rows.append([bm.verts.new((x, SEC[0] + r * s, SEC[1] - r * c)) for x, r in ((x0, r0), (x1, r0), (x1, r1), (x0, r1))])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])


def _fuselage(P, M):
    """The opened floor section: skin, frames, stringers, floor beams with holes, half the floor panel."""
    x0, x1 = -3.48, 0.74
    R = SEC[2]
    TOP = 69
    _lobe(P, "ts_skin", 18, TOP, R, R + 0.003, x0, x1)
    _lobe(P, "ts_primer", 18, TOP, R - 0.003, R - 0.0002, x0, x1)
    for a in range(23, TOP, 7):                                                     # stringers
        _lobe(P, "ts_primer2", a - 0.1, a + 0.1, R - 0.030, R - 0.003, x0, x1, 1)
        _lobe(P, "ts_primer2", a - 0.1, a + 0.9, R - 0.032, R - 0.029, x0, x1, 1)
    for x in FRAMES:
        _lobe(P, "ts_primer", 25, TOP, R - 0.095, R - 0.003, x, x + 0.004)
        _lobe(P, "ts_primer", 25, TOP, R - 0.098, R - 0.094, x, x + 0.030)
        if x > -2.8 or x < -3.2:
            y0, y1, z0, z1 = -0.255, 0.33, 1.105, 1.205                             # a floor beam, its web seen end-on
            for z in (z0, z1):
                P.box("ts_primer2", (0.045, y1 - y0, 0.005), (x + 0.02, (y0 + y1) / 2, z))
            P.box("ts_primer2", (0.005, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, (z0 + z1) / 2))
            P.beam("ts_primer2", (x + 0.01, 0.28, 1.11), (x + 0.01, 0.10, 0.80), 0.022, 0.022)
        for a in range(27, TOP, 3):                                                # rivets down each frame's foot
            q = math.radians(a + 0.6)
            n = Vector((0, math.sin(q), -math.cos(q)))
            c = Vector((x + 0.014, SEC[0], SEC[1])) + n * (R - 0.0975)
            P.cyl("ts_bright", c, c - n * 0.0022, 0.0042, 8)
    _lobe(P, "ts_alu", TOP - 0.1, TOP + 0.12, R - 0.10, R + 0.004, x0, x1, 1)       # a bright capping where it is sawn off

    def along(a, r):                                                               # a line running aft, inside the frames
        q = math.radians(a)
        return SEC[0] + r * math.sin(q), SEC[1] - r * math.cos(q)

    for k in range(7):                                                             # the wire harness, tied every half meter
        y, z = along(61.5 + 0.75 * (k % 4), R - 0.112 - 0.012 * (k // 4))
        P.cyl("ts_white" if k in (1, 5) else "ts_black", (x0 + 0.02, y, z), (x1 - 0.02, y, z), 0.0062, 10)
    y, z = along(62.6, R - 0.117)
    for i in range(7):
        P.cyl("ts_cream", (-2.32 + 0.5 * i, y, z), (-2.305 + 0.5 * i, y, z), 0.026, 20)
    y, z = along(38.0, R - 0.150)
    P.cyl("ts_alu", (x0 + 0.02, y, z), (x1 - 0.02, y, z), 0.036, 32)               # an air duct under the floor
    for i in range(5):
        P.cyl("ts_steel", (-2.66 + 0.75 * i, y, z), (-2.63 + 0.75 * i, y, z), 0.0385, 32)
    for y in (-0.10, 0.20):                                                        # seat-track rails along the floor
        P.box("ts_alu", (x1 - x0, 0.030, 0.012), ((x0 + x1) / 2, y, 1.214))
    P.box("ts_floor", (x1 - x0, 0.46, 0.018), ((x0 + x1) / 2, 0.145, 1.229))       # the panel, sawn off at y = -0.085
    P.box("ts_bronze", (x1 - x0, 0.0012, 0.013), ((x0 + x1) / 2, -0.0862, 1.229))  # its honeycomb core shows at the cut


def _rivets(P, pts, axis, r=0.0042, h=0.002):
    a = Vector(axis)
    for p in pts:
        P.cyl("ts_bright", Vector(p), Vector(p) + a * h, r, 8)


def _wheel(T, side, col, M, root):
    """A trim wheel: black, a thick rim with white bands, a dished web, and the crank handle folded out."""
    y = WHEEL[1] if side < 0 else 0.43
    rock = e2f.empty(f"ts_wheel_rock_{side}", (WHEEL[0], y, WHEEL[2]), col)
    rock.parent = root
    P = Parts()
    r, w = WHEEL_R, 0.017
    s = side
    ax = (0, s, 0)                                                                  # outward
    P.lathe("ts_black", [(-w, r - 0.030), (-w, r - 0.006), (-w + 0.006, r), (w - 0.006, r), (w, r - 0.006), (w, r - 0.030), (w - 0.008, r - 0.036), (0.004, r - 0.050), (0.004, 0.036), (0.012, 0.030), (0.012, 0.0), (-0.012, 0.0), (-0.012, 0.030), (-0.004, 0.036), (-0.004, r - 0.050), (-w + 0.008, r - 0.036)], (0, 0, 0), ax, 96)
    for k in range(4):                                                              # the white bands on the rim
        for a0, a1 in ((-9, 9),):
            e = 0.0005
            P.lathe("ts_white", [(-w - e, r - 0.029), (-w - e, r - 0.006), (-w + 0.006 - e, r + e), (w - 0.006 + e, r + e), (w + e, r - 0.006), (w + e, r - 0.029), (w - 0.004, r - 0.030), (-w + 0.004, r - 0.030)], (0, 0, 0), ax, 8, ref=(math.cos(PI / 2 * k + 0.5), 0, math.sin(PI / 2 * k + 0.5)), a0=a0, a1=a1)
    P.lathe("ts_bright", [(0.0, 0), (0.0, 0.019), (0.017, 0.019), (0.020, 0.014), (0.020, 0)], (0, 0, 0), ax, 40)
    P.bolts("ts_bright", (0, s * 0.011, 0), ax, 0.025, 6, size=0.0028, h=0.0025)
    for k in range(6):                                                              # finger grips pressed into the web
        t = PI / 3 * k
        c = Vector((math.cos(t) * 0.062, s * 0.0045, math.sin(t) * 0.062))
        P.lathe("ts_panel", [(0, 0), (0, 0.013), (0.0012, 0.013), (0.0012, 0)], c, ax, 24)
    # the handle, folded out of the rim
    a = math.radians(118)
    d = Vector((math.cos(a), 0, math.sin(a)))
    p = d * (r - 0.018)
    P.box("ts_bright", (0.026, 0.010, 0.030), p + Vector((0, s * (w + 0.003), 0)), rot=Matrix.Rotation(-a, 3, "Y"))
    P.cyl("ts_bright", p + Vector((0, s * w, 0)), p + Vector((0, s * (w + 0.030), 0)), 0.0055, 16)
    P.lathe("ts_rubber", [(0.022, 0), (0.022, 0.0095), (0.030, 0.0125), (0.066, 0.0125), (0.076, 0.0095), (0.079, 0)], p, ax, 28)
    spin = tp.spin_obj(f"ts_wheel_{side}", P, col, M, (0, 0, 0), rock)
    return rock, spin


def _console(P, col, M, root):
    """A slice of a flight-deck center console: sloped top, throttle slots and levers, switch panels, the near side off."""
    x0, x1, zb, y0, y1 = -3.34, -2.60, 1.24, -0.155, 0.395
    out = [(x0, zb), (x0, 1.60), (x0 + 0.05, 1.68)]
    for k in range(13):                                                             # the curved quadrant top
        a = math.radians(140 - 100 * k / 12)
        out.append((WHEEL[0] + 0.02 + 0.30 * math.cos(a), 1.62 + 0.235 * math.sin(a)))
    out += [(x1, 1.70), (x1, zb)]
    win = [(x0 + 0.06, zb + 0.06), (x1 - 0.06, zb + 0.06), (x1 - 0.06, 1.60), (x0 + 0.08, 1.60)]
    tp.extrude(P, "ts_console", out, y0, y0 + 0.006, [win])
    tp.extrude(P, "ts_console", out, y1 - 0.006, y1)
    bm = P.bm("ts_console")
    for a, b in zip(out[1:-1], out[2:]):                                            # the top's sheet
        for dz in (0, -0.005):
            bm.faces.new([bm.verts.new((x, y, z + dz)) for (x, z), y in ((a, y0), (b, y0), (b, y1), (a, y1))])
    for x in (x0, x1):
        P.box("ts_console", (0.006, y1 - y0, 0.36), (x, (y0 + y1) / 2, zb + 0.18))
    for x in (-3.20, -2.95, -2.72):                                                 # ribs seen through the open side
        P.box("ts_primer", (0.005, y1 - y0 - 0.03, 0.34), (x + 0.012, (y0 + y1) / 2 + 0.012, zb + 0.18))
    P.box("ts_bright", (x1 - x0 + 0.03, y1 - y0 + 0.03, 0.010), ((x0 + x1) / 2, (y0 + y1) / 2, zb + 0.004))
    _rivets(P, [(x, y0, z) for x, z in [(x0 + 0.03 + i * (x1 - x0 - 0.06) / 8, zb + 0.03) for i in range(9)] + [(x0 + 0.03, zb + 0.03 + i * 0.075) for i in range(1, 5)] + [(x1 - 0.03, zb + 0.03 + i * 0.075) for i in range(1, 6)]], (0, -1, 0), 0.0055, 0.0025)
    # wiring and a duct inside
    for k, y in enumerate((0.02, 0.05, 0.08, 0.20)):
        P.pipe("ts_black" if k % 2 else "ts_white", [(x0 + 0.02, y, 1.30 + 0.02 * k), (-3.08, y, 1.32 + 0.03 * k), (-2.84, y, 1.44 + 0.02 * k), (x1 - 0.02, y, 1.50 + 0.015 * k)], 0.007, rb=0.07, seg=10)
    # levers: two thrust levers, a flap lever and a speed-brake lever, standing in dark slots
    cx, cz = WHEEL[0] + 0.02, 1.62

    def lever(y, a, L, key, knob, w=0.014):
        a = math.radians(a)
        d = Vector((math.cos(a), 0, math.sin(a)))
        c = Vector((cx, y, cz))
        t = Vector((-d.z, 0, d.x))
        for da in range(-34, 35, 4):
            q = a + math.radians(da)
            n = Vector((math.cos(q), 0, math.sin(q)))
            e = Vector((0.300 * math.cos(q), 0, 0.235 * math.sin(q)))
            if 42 < math.degrees(q) < 138:
                P.box("ts_ink", (0.022, 0.012, 0.0024), c + e + Vector((0, 0, 0.0006)), rot=Matrix.Rotation(-(q - PI / 2), 3, "Y"))
        e = Vector((0.300 * math.cos(a), 0, 0.235 * math.sin(a)))
        P.beam(key, c + e * 0.9, c + e + d * L, w, 0.022)
        top = c + e + d * L
        if knob == "bar":
            P.cyl("ts_cream", top - Vector((0, 0.030, 0)), top + Vector((0, 0.030, 0)), 0.016, 24)
            P.box("ts_black", (0.030, 0.016, 0.040), top - d * 0.02 + t * 0.006, rot=Matrix.Rotation(-(a - PI / 2), 3, "Y"))
        else:
            P.lathe("ts_cream", [(0, 0), (0, 0.010), (0.006, 0.014), (0.030, 0.014), (0.036, 0.008), (0.036, 0)], top, d, 24)

    lever(0.085, 104, 0.105, "ts_alu", "bar")
    lever(0.160, 104, 0.105, "ts_alu", "bar")
    lever(0.285, 72, 0.070, "ts_alu", "knob", 0.010)
    lever(-0.060, 122, 0.065, "ts_alu", "knob", 0.010)
    # the index beside the wheel: a light strip with ticks and a pointer
    for k in range(17):
        q = math.radians(62 + 3.2 * k)
        e = Vector((0.301 * math.cos(q), 0, 0.236 * math.sin(q)))
        P.box("ts_white", (0.0028 if k % 4 else 0.0045, 0.020 if k % 4 else 0.032, 0.002), Vector((cx, -0.122, cz)) + e + Vector((0, 0.0, 0.001)), rot=Matrix.Rotation(-(q - PI / 2), 3, "Y"))
    # a sloped switch panel at the aft end
    for i in range(4):
        for j in range(3):
            c = Vector((x1 - 0.075 - 0.0 * i, -0.06 + i * 0.115, 1.0))
            x = x1 - 0.045 - j * 0.045
            z = 1.70 + (x1 - x) / (x1 - (cx + 0.30 * math.cos(math.radians(40)))) * (1.62 + 0.235 * math.sin(math.radians(40)) - 1.70)
            P.cyl("ts_bright", (x, c.y, z - 0.004), (x, c.y, z + 0.005), 0.0075, 16)
            P.cyl("ts_bright", (x, c.y, z), (x - 0.006, c.y, z + 0.026), 0.0032, 12)
            if j == 1:
                lo, hi = (x1, 1.70), (cx + 0.30 * math.cos(math.radians(40)), 1.62 + 0.235 * math.sin(math.radians(40)))
                tilt = math.atan2(hi[1] - lo[1], lo[0] - hi[0])
                P.box("ts_panel", (0.135, 0.104, 0.003), (x, c.y, z + 0.0016), rot=Matrix.Rotation(tilt, 3, "Y"))
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        P.cyl("ts_white", (x + sx * 0.060, c.y + sy * 0.044, z - sx * 0.060 * math.tan(tilt)), (x + sx * 0.060, c.y + sy * 0.044, z - sx * 0.060 * math.tan(tilt) + 0.0042), 0.0026, 8)
            for w in (-1, 1):
                P.box("ts_white", (0.0016, 0.014, 0.0008), (x + 0.014 * w, c.y, z - w * 0.014 * math.tan(0.42) + 0.0036), rot=Matrix.Rotation(0.42, 3, "Y"))
    # the wheel shaft right through
    P.cyl("ts_bright", (WHEEL[0], -0.300, WHEEL[2]), (WHEEL[0], 0.445, WHEEL[2]), 0.011, 24)
    for y in (y0 - 0.008, y1 + 0.008):
        P.lathe("ts_steel", [(-0.008, 0.011), (-0.008, 0.030), (0.008, 0.030), (0.008, 0.011)], (WHEEL[0], y, WHEEL[2]), (0, 1, 0), 32)


def _drum(name, col, M, at, root, sprocket=False, pinion=False):
    """A grooved cable drum with a few turns of cable on it; it turns about y."""
    P = Parts()
    w = 0.040
    prof = [(-w, 0.0), (-w, DRUM_R + 0.014), (-w + 0.005, DRUM_R + 0.014), (-w + 0.006, DRUM_R - 0.006), (w - 0.006, DRUM_R - 0.006), (w - 0.005, DRUM_R + 0.014), (w, DRUM_R + 0.014), (w, 0.0)]
    P.lathe("ts_alu", prof, (0, 0, 0), (0, 1, 0), 64)
    for k in range(5):
        P.torus("ts_steel", (0, -0.026 + 0.013 * k, 0), (0, 1, 0), DRUM_R - 0.001, 0.0058, 64, 10)
    for k in range(5):                                                              # dark holes in the web make the turning visible
        t = 2 * PI * k / 5
        P.cyl("ts_ink", (0.043 * math.cos(t), -w - 0.0006, 0.043 * math.sin(t)), (0.043 * math.cos(t), w + 0.0006, 0.043 * math.sin(t)), 0.0125, 24)
    P.box("ts_white", (0.006, 0.0012, 0.020), (0, -w - 0.0006, DRUM_R - 0.002))
    if sprocket:
        y = CHAIN_Y - at[1]
        tp.extrude(P, "ts_steel", tp.gear_outline(0.046, 22, 0.007), y - 0.003, y + 0.003, [tp.circ(0, 0, 0.012)])
        P.cyl("ts_bright", (0, y - 0.020, 0), (0, 0.10, 0), 0.0115, 24)
    if pinion:
        y = -0.066
        tp.extrude(P, "ts_steel", tp.gear_outline(0.035, 14, 0.0155), y - 0.011, y + 0.011)
        P.cyl("ts_bright", (0, y - 0.030, 0), (0, 0.10, 0), 0.0115, 24)
    rock = e2f.empty(name + "_rock", at, col)
    rock.parent = root
    return rock, tp.spin_obj(name, P, col, M, (0, 0, 0), rock)


def _aft_frame(P):
    """The structure that holds the screw: a bulkhead plate behind it, an upper arm with a bearing, a gearbox below."""
    X = SCREW_X
    y = 0.30
    out = [(X - 0.25, 0.752), (X + 0.27, 0.752), (X + 0.27, 1.00), (X + 0.17, 1.14), (X + 0.17, 2.02), (X + 0.11, 2.16), (X - 0.13, 2.16), (X - 0.19, 2.02), (X - 0.19, 1.14), (X - 0.25, 1.00)]
    holes = [tp.circ(X - 0.01, z, r, 36) for z, r in ((1.26, 0.085), (1.52, 0.095), (1.78, 0.085))]
    tp.extrude(P, "ts_primer", out, y, y + 0.010, holes)
    for (hx, z, r) in ((X - 0.01, 1.26, 0.085), (X - 0.01, 1.52, 0.095), (X - 0.01, 1.78, 0.085)):
        P.lathe("ts_primer", [(0, r), (0, r + 0.012), (-0.010, r + 0.004), (-0.010, r)], (hx, y, z), (0, 1, 0), 36)
    for sx, xx in ((-1, X - 0.185), (1, X + 0.165)):                                # stiffening angles down the edges
        P.box("ts_primer2", (0.006, 0.060, 0.90), (xx, y - 0.03, 1.58))
        _rivets(P, [(xx - sx * 0.018, y, 1.18 + k * 0.05) for k in range(17)], (0, -1, 0))
    for zz in (2.10, 1.99):                                                         # the upper arm
        P.box("ts_alu", (0.11, 0.36, 0.016), (X, 0.13, zz))
    for sx in (-1, 1):
        P.box("ts_alu", (0.010, 0.34, 0.100), (X + sx * 0.050, 0.14, 2.045))
    P.cyl("ts_steel", (X, 0, 1.970), (X, 0, 2.125), 0.050, 48)
    P.lathe("ts_bright", [(0, 0), (0, 0.040), (0.012, 0.040), (0.018, 0.018), (0.030, 0.018), (0.030, 0)], (X, 0, 2.125), (0, 0, 1), 40)
    P.bolts("ts_bright", (X, 0, 2.116), (0, 0, 1), 0.043, 6, size=0.005, h=0.012)
    for sx in (-1, 1):
        for zz in (2.02, 2.07):
            P.cyl("ts_bright", (X + sx * 0.085, y - 0.008, zz), (X + sx * 0.085, y, zz), 0.008, 6)
    P.box("ts_alu", (0.20, 0.030, 0.13), (X, 0.285, 2.045))
    # gearbox under the screw, its motor to the back
    P.box("ts_alu", (0.20, 0.20, 0.17), (X, 0.02, 0.945))
    P.box("ts_alu", (0.24, 0.24, 0.016), (X, 0.02, 0.862))
    P.box("ts_frame", (0.16, 0.16, 0.10), (X, 0.02, 0.803))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.cyl("ts_bright", (X + sx * 0.108, 0.02 + sy * 0.108, 0.866), (X + sx * 0.108, 0.02 + sy * 0.108, 0.882), 0.009, 6)
    P.lathe("ts_alu", [(0, 0.085), (0.020, 0.085), (0.032, 0.062), (0.050, 0.058), (0.050, 0.030), (0, 0.030)], (X, 0, 1.030), (0, 0, 1), 56)
    P.bolts("ts_bright", (X, 0, 1.050), (0, 0, 1), 0.074, 8, size=0.005, h=0.006)
    P.cyl("ts_black", (X + 0.10, 0.03, 0.945), (X + 0.36, 0.03, 0.945), 0.062, 40)
    for k in range(7):
        P.torus("ts_black", (X + 0.14 + 0.030 * k, 0.03, 0.945), (1, 0, 0), 0.063, 0.005, 40, 8)
    P.cyl("ts_bright", (X + 0.36, 0.03, 0.945), (X + 0.372, 0.03, 0.945), 0.050, 40)
    P.box("ts_frame", (0.05, 0.10, 0.14), (X + 0.30, 0.03, 0.820))
    # the drum's bearing block between drum and box
    P.box("ts_alu", (0.030, 0.014, 0.13), (AFT[0], -0.100, 0.90))
    P.box("ts_alu", (0.16, 0.10, 0.012), (AFT[0] + 0.02, -0.075, 0.842))
    P.box("ts_frame", (0.10, 0.08, 0.09), (AFT[0] + 0.02, -0.075, 0.795))
    P.cyl("ts_bright", (AFT[0], -0.13, AFT[1]), (AFT[0], -0.085, AFT[1]), 0.018, 24)


def _hinge_stand(P, x, z, half, zb, foot=0.24, key="ts_frame"):
    """Two A-frames carrying the pivot pin, one on each side of the tail."""
    for s in (-1, 1):
        y = s * half
        tp.extrude(P, key, [(x - foot, zb), (x - foot + 0.10, zb), (x, z - 0.14), (x + foot - 0.10, zb), (x + foot, zb), (x + 0.050, z + 0.01), (x + 0.032, z + 0.045), (x - 0.032, z + 0.045), (x - 0.050, z + 0.01)], y - 0.010, y + 0.010)
        P.box(key, (foot * 1.05, 0.022, 0.045), (x, y, zb + (z - zb) * 0.36))
        P.box(key, (2 * foot + 0.06, 0.09, 0.012), (x, y, zb + 0.006))
        for sx in (-1, 1):
            P.cyl("ts_bright", (x + sx * (foot - 0.02), y - 0.03, zb + 0.010), (x + sx * (foot - 0.02), y - 0.03, zb + 0.024), 0.010, 6)
        P.lathe("ts_bronze", [(-0.020, 0.0), (-0.020, 0.036), (0.020, 0.036), (0.020, 0.0)], (x, y, z), (0, 1, 0), 40)
        P.lathe("ts_bright", [(0, 0.0), (0, 0.024), (0.010, 0.024), (0.016, 0.018), (0.016, 0.0)], (x, y + s * 0.020, z), (0, s, 0), 6)
    P.cyl("ts_bright", (x, -half, z), (x, half, z), 0.016, 28)


def _build_cut(T, speed_label):
    col, M = T["col"], T["M"]
    root = T["root"] = e2f.empty("ts_cut", (0, 0, 0), col)
    P = Parts()
    _trolley(P, -3.56, 3.56)
    _fuselage(P, M)
    _console(P, col, M, root)
    _aft_frame(P)
    _hinge_stand(P, HINGE[0], HINGE[2], WIDTH / 2 + 0.040, 0.752)
    # the pulleys' brackets hang from the floor beams
    wheels = []
    for x in (-1.90, -0.40, 0.60):
        for dy in (-0.022, 0.022):
            P.box("ts_alu", (0.040, 0.004, 0.27), (x, CABLE_Y + dy, 0.975))
        P.box("ts_alu", (0.060, 0.048, 0.006), (x, CABLE_Y, 1.100))
        for zc in (1.05 - 0.046, 0.85 + 0.046):
            P.cyl("ts_bright", (x, CABLE_Y - 0.030, zc), (x, CABLE_Y + 0.030, zc), 0.0065, 6)
            wheels.append((x, zc))
    # front drum bearings on the deck
    for y in (-0.110, 0.0):
        P.box("ts_alu", (0.045, 0.012, 0.22), (FRONT[0], y, 0.862))
    P.box("ts_alu", (0.16, 0.16, 0.012), (FRONT[0], -0.055, 0.758))
    P.cyl("ts_bright", (FRONT[0], -0.12, FRONT[1]), (FRONT[0], 0.01, FRONT[1]), 0.018, 24)
    # the gear shaft into the gearbox
    gx = AFT[0] + 0.142
    P.cyl("ts_bright", (gx, -0.26, AFT[1]), (gx, -0.05, AFT[1]), 0.012, 24)
    P.lathe("ts_alu", [(0, 0), (0, 0.032), (0.028, 0.032), (0.028, 0)], (gx, -0.080, AFT[1]), (0, -1, 0), 32)
    P.box("ts_alu", (0.06, 0.05, 0.11), (gx + 0.012, -0.075, AFT[1]))
    P.finish("ts_exhibit", col, M, root, bevel={"ts_frame": 0.004, "ts_alu": 0.0025, "ts_deck": 0.002})

    # what turns
    T["rocks"], T["spins"] = [], []                  # spins: (object, axis, turns of it per turn of the wheel)
    for s in (-1, 1):
        rock, spin = _wheel(T, s, col, M, root)
        T["rocks"].append(rock)
        T["spins"].append((spin, 1, -1.0))
        if s < 0:
            T["wheel"] = spin
    Q = Parts()
    tp.extrude(Q, "ts_steel", tp.gear_outline(0.046, 22, 0.007), -0.003, 0.003, [tp.circ(0, 0, 0.012)])
    Q.cyl("ts_bright", (0, -0.012, 0), (0, 0.012, 0), 0.020, 24)
    r0 = e2f.empty("ts_sprocket_rock", (WHEEL[0], CHAIN_Y, WHEEL[2]), col)
    r0.parent = root
    T["rocks"].append(r0)
    T["spins"].append((tp.spin_obj("ts_sprocket", Q, col, M, (0, 0, 0), r0), 1, -1.0))
    rock, spin = _drum("ts_drum_front", col, M, (FRONT[0], CABLE_Y, FRONT[1]), root, sprocket=True)
    T["rocks"].append(rock)
    T["spins"].append((spin, 1, -1.0))
    _, spin = _drum("ts_drum_aft", col, M, (AFT[0], CABLE_Y, AFT[1]), root, pinion=True)
    T["spins"].append((spin, 1, -1.0))
    G = Parts()
    g_out = tp.gear_outline(0.107, 42, 0.0155)
    tp.extrude(G, "ts_bronze", g_out, -0.009, 0.009, [tp.circ(0.064 * math.cos(2 * PI * k / 5), 0.064 * math.sin(2 * PI * k / 5), 0.021, 24) for k in range(5)])
    G.lathe("ts_bronze", [(-0.018, 0), (-0.018, 0.027), (0.018, 0.027), (0.018, 0)], (0, 0, 0), (0, 1, 0), 32)
    T["spins"].append((tp.spin_obj("ts_gear", G, col, M, (gx, CABLE_Y - 0.066, AFT[1]), root), 1, 1 / 3))
    for i, (x, zc) in enumerate(wheels):
        W = Parts()
        W.lathe("ts_bronze", [(-0.010, 0.010), (-0.010, 0.047), (-0.004, 0.0415), (0.004, 0.0415), (0.010, 0.047), (0.010, 0.010)], (0, 0, 0), (0, 1, 0), 40)
        for k in range(4):
            a = PI / 2 * k
            W.cyl("ts_ink", (0.026 * math.cos(a), -0.0106, 0.026 * math.sin(a)), (0.026 * math.cos(a), 0.0106, 0.026 * math.sin(a)), 0.007, 16)
        T["spins"].append((tp.spin_obj(f"ts_pulley{i}", W, col, M, (x, CABLE_Y, zc), root), 1, -DRUM_R / 0.0415))
    # the cable loop and the chain
    top = [(x, 1.05 - 0.046, 0.0475) for x in (-1.90, -0.40, 0.60)]
    bot = [(x, 0.85 + 0.046, 0.0475) for x in (0.60, -0.40, -1.90)]
    path = tp.loop_path([(*FRONT, DRUM_R + 0.004)] + top + [(*AFT, DRUM_R + 0.004)] + bot)
    cable = T["cable"] = tp.belt("ts_cable", path, CABLE_Y, 0.0058, col, M["ts_cable"], sag=0.030, supports=(FRONT[0], -1.90, -0.40, 0.60, AFT[0]))
    cable.data.shape_keys.key_blocks["sag"].value = 1.0
    cable.parent = root
    chain = tp.belt("ts_chain", tp.loop_path([(WHEEL[0], WHEEL[2], 0.046), (FRONT[0], FRONT[1], 0.046)]), CHAIN_Y, 0, col, M["ts_chain"], half=(0.0045, 0.0045))
    chain.parent = root
    for x, zz in ((-1.15, 1.05), (-1.25, 0.85), (0.12, 1.05)):                      # (turnbuckles would travel: painted bands do)
        pass
    # screw, nut, tail
    S = Parts()
    tp.thread(S, "ts_screw", 0.0240, 0.0300, LEAD, 1.110, 1.945)
    S.cyl("ts_bright", (0, 0, 1.060), (0, 0, 1.112), 0.0270, 40)
    S.cyl("ts_bright", (0, 0, 1.940), (0, 0, 2.000), 0.0220, 40)
    S.lathe("ts_steel", [(0, 0.0), (0, 0.040), (0.012, 0.040), (0.012, 0.0)], (0, 0, 1.112), (0, 0, 1), 40)
    S.lathe("ts_steel", [(0, 0.0), (0, 0.040), (0.012, 0.040), (0.012, 0.0)], (0, 0, 1.930), (0, 0, 1), 40)
    T["screw"] = tp.spin_obj("ts_screw", S, col, M, (SCREW_X, 0, 0), root)
    N = Parts()
    N.lathe("ts_bronze", [(-0.062, 0.0315), (-0.062, 0.046), (-0.052, 0.050), (0.052, 0.050), (0.062, 0.046), (0.062, 0.0315)], (0, 0, 0), (0, 0, 1), 56)
    N.lathe("ts_steel", [(-0.024, 0.050), (-0.024, 0.060), (0.024, 0.060), (0.024, 0.050)], (0, 0, 0), (0, 0, 1), 56)
    for s in (-1, 1):
        N.cyl("ts_bright", (0, s * 0.055, 0), (0, s * 0.104, 0), 0.0150, 28)
        N.lathe("ts_bright", [(0, 0), (0, 0.022), (0.008, 0.022), (0.011, 0.018), (0.011, 0)], (0, s * 0.100, 0), (0, s, 0), 6)
    T["nut"] = tp.spin_obj("ts_nut", N, col, M, (SCREW_X, 0, HINGE[2]), root)
    tail, elev = tp.build_tail("ts_tail", col, M, CHORD, WIDTH, 0.58, root, slot=0.105)
    tail.location = HINGE
    T["tail"], T["elevator"] = tail, elev
    A = Parts()
    fx = (0.16 - 0.58) * CHORD                                                      # the front spar, in the tail's frame
    for s in (-1, 1):
        y = s * 0.080
        tp.extrude(A, "ts_alu", [(-ARM - 0.030, -0.018), (-ARM - 0.018, -0.032), (-ARM + 0.03, -0.034), (fx, -0.075), (fx, 0.075), (-ARM + 0.03, 0.034), (-ARM - 0.018, 0.032), (-ARM - 0.030, 0.018)], y - 0.008, y + 0.008, [tp.circ(-ARM, 0, 0.0155, 24), tp.circ(-ARM + 0.155, 0, 0.024, 24), tp.circ(-ARM + 0.245, 0, 0.029, 24)])
        A.box("ts_alu", (0.010, 0.10, 0.155), (fx - 0.006, y + s * 0.042, 0))
        for zz in (-0.055, 0.055):
            A.cyl("ts_bright", (fx - 0.018, y + s * 0.055, zz), (fx - 0.006, y + s * 0.055, zz), 0.009, 6)
    for z in (-0.045, 0.045):
        A.box("ts_alu", (0.10, 0.150, 0.008), (fx - 0.075, 0, z))
    for s in (-1, 1):                                                               # doublers where the pivot pin passes the ribs
        A.lathe("ts_alu", [(0, 0.016), (0, 0.060), (0.007, 0.060), (0.007, 0.016)], (0, s * (WIDTH / 2 - 0.006), 0), (0, s, 0), 40)
    A.finish("ts_arms", col, M, tail, bevel={"ts_alu": 0.002})
    # air-load arrows ride with the tail; force arrows with the nut
    red = M["ts_red"]
    T["arrows"], T["forces"] = [], []
    for row, yy in enumerate((-WIDTH / 2 - 0.012, 0.0)):
        for k in range(6):
            f = 0.075 + 0.072 * k
            L = (0.36, 0.34, 0.30, 0.26, 0.22, 0.18)[k] * (1 - 0.1 * row)
            T["arrows"].append(tp.arrow(f"ts_up_{row}_{k}", L, 0.052, col, red, tail, ((f - 0.58) * CHORD + 0.07 * row, yy, -tp.foil(f) * CHORD - 0.014)))
        for k in range(4):
            f = 0.045 + 0.060 * k
            L = (0.27, 0.24, 0.20, 0.16)[k]
            T["arrows"].append(tp.arrow(f"ts_dn_{row}_{k}", L, 0.046, col, red, elev, (f * CHORD + 0.058 * row, yy, tp.foil(0.72 + f) * CHORD + 0.014), down=True))
    for s in (-1, 1):
        T["forces"].append(tp.arrow(f"ts_force_up_{s}", 0.25, 0.055, col, red, T["nut"], (s * 0.100, -0.115, 0.075), tip=False))
        T["forces"].append(tp.arrow(f"ts_force_dn_{s}", 0.25, 0.055, col, red, T["nut"], (s * 0.100, -0.115, -0.075), down=True, tip=False))
    for o in T["arrows"] + T["forces"]:
        o.scale = (0.0001,) * 3
    # the speed plate, standing on the near rail under the elevator
    T["speed"] = tp.Tally("ts_speed", col, M, (3.26, -0.46, 1.17), 3, 0.100, speed_label, root, lever=False)
    F = Parts()
    F.cyl("ts_steel", (3.26, -0.46, 0.74), (3.26, -0.46, 1.03), 0.014, 20)
    F.cyl("ts_steel", (3.26, -0.46, 0.740), (3.26, -0.46, 0.752), 0.040, 28)
    F.finish("ts_speed_post", col, M, root)
    # the lock plate: a steel saddle that sits astride the wheel's rim, a padlock engraved on it
    L = Parts()
    for y in (-0.0235, 0.0235):
        L.box("ts_bright", (0.090, 0.005, 0.100), (0, y, -0.020))
    L.box("ts_bright", (0.090, 0.052, 0.008), (0, 0, 0.0315))
    yy = -0.0264
    L.box("ts_ink", (0.036, 0.0008, 0.027), (0, yy, -0.026))
    shackle = [(0.0125 * math.cos(a), -0.012 + 0.014 * math.sin(a)) for a in [PI * k / 16 for k in range(17)]]
    inner = [(0.0080 * math.cos(a), -0.012 + 0.0095 * math.sin(a)) for a in [PI * k / 16 for k in range(17)]]
    tp.band(L, "ts_ink", shackle, inner, yy - 0.0004, yy + 0.0004)
    L.cyl("ts_bright", (0, yy - 0.0008, -0.025), (0, yy, -0.025), 0.0040, 16)
    for sx in (-1, 1):
        for zz in (0.018, -0.058):
            L.cyl("ts_steel", (sx * 0.035, yy - 0.002, zz), (sx * 0.035, yy, zz), 0.0045, 6)
    T["lock"] = tp.spin_obj("ts_lock", L, col, M, _lock_at(), root, bevel={"ts_bright": 0.0012})
    for o in [T["lock"]] + list(T["lock"].children_recursive):
        o.hide_render = o.hide_viewport = True
    T["units"], T["strain"] = 0.0, 0.0


def _lock_at(dz=0.0):
    return (WHEEL[0], WHEEL[1], WHEEL[2] + WHEEL_R - 0.026 + dz)


# ----------------------------------------------------------------------------- RIG: the tail on its stand


def _ang(r, deg, at=(0, 0)):
    """A point on the protractor: deg above the level line, forward of the pivot."""
    a = math.radians(deg)
    return (at[0] - r * math.cos(a), at[1] + r * math.sin(a))


def _wedge(name, col, mat, r0, r1, y, parent):
    """A sector from the level line up; shape key "deg" (value 1 = 1 degree) opens it."""
    import bmesh
    bm = bmesh.new()
    n = 8
    rows = [[bm.verts.new((x, y, z)) for x, z in (_ang(r0, 0.0005 * k / n), _ang(r1, 0.0005 * k / n))] for k in range(n + 1)]
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    o = e2f._finish(name, bm, col, 0, 0.0, [mat])
    o.parent = parent
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="deg")
    k.slider_max = 10.0
    for i in range(n + 1):
        for j, r in enumerate((r0, r1)):
            x, z = _ang(r, 2.5 * i / n)
            b = o.data.vertices[2 * i + j].co
            k.data[2 * i + j].co = (b.x + (x - b.x) / 2.5, y, b.z + (z - b.z) / 2.5)
    k.value = 0.0
    o.scale = (1, 1, 1)
    o.hide_render = False
    return o


def _protractor(col, M, root):
    P = Parts()
    r0, r1 = PROT
    lo, hi = -3.0, 11.0
    n = 40
    arc = [lo + (hi - lo) * k / n for k in range(n + 1)]
    out = [_ang(r1, a) for a in arc] + [_ang(r0, a) for a in reversed(arc)]
    holes = [tp.circ(*_ang(r, a), 0.007, 16) for r, a in ((r0 + 0.030, lo + 0.9), (r1 - 0.030, lo + 0.75), (r0 + 0.030, hi - 0.9), (r1 - 0.030, hi - 0.75))]
    y = 0.0
    tp.extrude(P, "ts_brass", out, y, y + 0.008, holes)
    f = y - 0.0003

    def tick(a, ra, rb, w):
        p, q = _ang(ra, a), _ang(rb, a)
        P.beam("ts_ink", (p[0], f, p[1]), (q[0], f, q[1]), w, 0.0006)

    k = int(lo * 2) + 1
    while k / 2 < hi:
        a = k / 2
        if k % 2 == 0:
            tick(a, r0 + 0.006, r0 + 0.062, 0.0028)
            tick(a, r0 + 0.205, r1 - 0.008, 0.0011)                                  # fine lines on across the wedges' band
            tp.letters(f"ts_deg_{k}", str(abs(k // 2)), 0.0195, col, M["ts_ink"], root, (*(_ang(r0 + 0.095, a)[0:1]), f, _ang(r0 + 0.095, a)[1]), (0, math.radians(a), 0))
        else:
            tick(a, r0 + 0.006, r0 + 0.040, 0.0018)
        k += 1
    for r in (r0 + 0.006, r0 + 0.205):                                               # two engraved arcs
        o = [_ang(r, a) for a in arc[2:-2]]
        i = [_ang(r + 0.0018, a) for a in arc[2:-2]]
        tp.band(P, "ts_ink", o, i, f - 0.0003, f + 0.0003)
    a0 = [_ang(r0 + 0.135, 0)]
    tick(0, r0 + 0.006, r1 - 0.008, 0.0040)
    del a0
    for r, a in ((r0 + 0.030, lo + 0.9), (r1 - 0.030, lo + 0.75), (r0 + 0.030, hi - 0.9), (r1 - 0.030, hi - 0.75)):
        c = _ang(r, a)
        P.cyl("ts_bright", (c[0], y - 0.006, c[1]), (c[0], y + 0.040, c[1]), 0.0095, 6)
    # its stand: two posts from the base behind the plate
    for r in (r0 + 0.10, r1 - 0.10):
        top = _ang(r, hi - 1.0)
        x = top[0]
        P.box("ts_frame", (0.045, 0.035, PIVOT[2] + top[1] - 0.16), (x, 0.030, (top[1] - PIVOT[2] + 0.16) / 2))
    for a in (lo + 1.5, hi - 2.2):
        p, q = _ang(r0 + 0.05, a), _ang(r1 - 0.05, a)
        P.beam("ts_frame", (p[0], 0.016, p[1]), (q[0], 0.016, q[1]), 0.012, 0.030)
    P.finish("ts_protractor", col, M, root, bevel={"ts_brass": 0.0015, "ts_frame": 0.003})


def _build_rig(T, plates, versions, page):
    col, M = T["col"], T["M"]
    root = T["root"] = e2f.empty("ts_rig", (0, 0, 0), col)
    px, _, pz = PIVOT
    half = R_WIDTH / 2
    P = Parts()
    for y in (-half - 0.06, half + 0.06):                                            # the base on the floor
        P.box("ts_frame", (3.30, 0.10, 0.10), (-0.15, y, 0.10))
    for x in (-1.72, JACK_X, px, 1.40):
        P.box("ts_frame", (0.10, R_WIDTH + 0.12, 0.08), (x, 0, 0.10))
        for y in (-half - 0.06, half + 0.06):
            P.cyl("ts_rubber", (x, y, 0), (x, y, 0.05), 0.05, 28)
    _hinge_stand(P, px, pz, half + 0.045, 0.15, foot=0.42)
    # the actuator: a gearbox on a pedestal, the screw comes up out of it
    X = JACK_X
    P.box("ts_frame", (0.20, 0.20, 0.52), (X, 0, 0.40))
    P.box("ts_frame", (0.32, 0.32, 0.016), (X, 0, 0.148))
    P.box("ts_alu", (0.24, 0.24, 0.016), (X, 0, 0.668))
    P.box("ts_alu", (0.19, 0.19, 0.18), (X, 0, 0.766))
    P.lathe("ts_alu", [(0, 0.030), (0, 0.085), (0.022, 0.085), (0.034, 0.060), (0.110, 0.055), (0.110, 0.030)], (X, 0, 0.856), (0, 0, 1), 56)
    P.bolts("ts_bright", (X, 0, 0.878), (0, 0, 1), 0.073, 8, size=0.005, h=0.006)
    P.lathe("ts_rubber", [(0, 0.030), (0, 0.050), (0.018, 0.046), (0.018, 0.030)], (X, 0, 0.966), (0, 0, 1), 48)
    P.cyl("ts_black", (X + 0.095, 0, 0.766), (X + 0.33, 0, 0.766), 0.062, 40)
    for k in range(6):
        P.torus("ts_black", (X + 0.13 + 0.030 * k, 0, 0.766), (1, 0, 0), 0.063, 0.005, 40, 8)
    P.cyl("ts_bright", (X + 0.33, 0, 0.766), (X + 0.342, 0, 0.766), 0.050, 40)
    P.pipe("ts_rubber", [(X + 0.20, 0.05, 0.71), (X + 0.20, 0.14, 0.60), (X + 0.20, 0.25, 0.30), (X + 0.20, 0.56, 0.16)], 0.010, rb=0.10, seg=12)
    # the sign rail in front, on two posts
    ry, rz = -half - 0.20, 1.255
    for x in (-0.80, 1.30):
        P.box("ts_frame", (0.040, 0.030, rz + 0.06 - 0.10), (x, ry + 0.03, (rz + 0.06 + 0.10) / 2))
        P.box("ts_frame", (0.10, 0.20, 0.03), (x, ry + 0.08, 0.10))
    for z in (rz - 0.115, rz + 0.115):
        P.box("ts_frame", (2.14, 0.022, 0.022), (0.25, ry + 0.03, z))
    sizes = {"version": (-0.625, 0.21, 0.17), "high": (-0.115, 0.68, 0.15), "low": (0.525, 0.47, 0.15)}
    for x, w, h in sizes.values():
        for s in (-1, 1):
            xx = x + s * (w / 2 + 0.018)
            P.box("ts_bright", (0.010, 0.014, 0.225), (xx, ry + 0.012, rz))
    P.box("ts_frame", (0.35, 0.020, 0.03), (1.02, ry + 0.06, rz - 0.10))
    P.finish("ts_rigbase", col, M, root, bevel={"ts_frame": 0.005, "ts_alu": 0.003})
    T["plates"] = {
        "version": tp.swivel_plate("ts_pl_version", col, M, (sizes["version"][0], ry, rz), sizes["version"][1], sizes["version"][2], versions[0], versions[1], 0.095, root),
        "high": tp.swivel_plate("ts_pl_high", col, M, (sizes["high"][0], ry, rz), sizes["high"][1], sizes["high"][2], plates[0], plates[1], 0.066, root),
        "low": tp.swivel_plate("ts_pl_low", col, M, (sizes["low"][0], ry, rz), sizes["low"][1], sizes["low"][2], plates[2], None, 0.066, root),
    }
    for k in ("high", "low"):
        T["plates"][k].rotation_euler[0] = PI / 2
    T["counter"] = tp.Tally("ts_counter", col, M, (1.02, ry + 0.085, rz), 3, 0.090, None, root)
    # the tail and its pointer
    tail, elev = tp.build_tail("ts_rtail", col, M, R_CHORD, R_WIDTH, R_HINGE, root)
    tail.location = PIVOT
    T["tail"], T["elevator"] = tail, elev
    A = Parts()
    lug = (JACK_X - px, -tp.foil(0.19) * R_CHORD - 0.034)                            # the clevis under the nose
    T["lug"] = lug
    for s in (-1, 1):
        tp.extrude(A, "ts_alu", [(lug[0] - 0.075, lug[1] + 0.040), (lug[0] + 0.075, lug[1] + 0.036), (lug[0] + 0.024, lug[1] - 0.022), (lug[0] - 0.024, lug[1] - 0.022)], s * 0.040 - 0.006, s * 0.040 + 0.006)
        A.lathe("ts_alu", [(0, 0.016), (0, 0.070), (0.008, 0.070), (0.008, 0.016)], (0, s * (half - 0.006), 0), (0, s, 0), 40)
    A.box("ts_alu", (0.20, 0.16, 0.008), (lug[0], 0, lug[1] + 0.038))
    A.cyl("ts_bright", (lug[0], -0.056, lug[1]), (lug[0], 0.056, lug[1]), 0.013, 24)
    yp = PROT_Y - 0.006
    A.box("ts_bright", (0.10, 0.05, 0.006), (-R_LE + 0.060, PROT_Y, 0.036), rot=(0, math.radians(-38), 0))
    tp.extrude(A, "ts_bright", [(-R_LE + 0.012, -0.016), (-R_LE + 0.012, 0.016), (-PROT[0] - 0.030, 0.004), (-PROT[0] - 0.066, 0.0), (-PROT[0] - 0.030, -0.004)], yp - 0.004, yp)
    A.finish("ts_pointer", col, M, tail, bevel={"ts_alu": 0.002})
    # the screw: turns and rises, leaning a hair with the clevis
    S = Parts()
    tp.thread(S, "ts_screw", 0.0225, 0.0285, 0.0127, -0.66, -0.075)
    S.cyl("ts_bright", (0, 0, -0.078), (0, 0, -0.030), 0.0235, 36)
    lean = T["lean"] = e2f.empty("ts_rlean", (JACK_X, 0, pz + lug[1]), col)
    lean.parent = root
    T["screw"] = tp.spin_obj("ts_rscrew", S, col, M, (0, 0, 0), lean)
    E = Parts()
    E.cyl("ts_steel", (0, -0.030, 0), (0, 0.030, 0), 0.030, 32)
    E.box("ts_steel", (0.046, 0.046, 0.034), (0, 0, -0.030))
    E.finish("ts_reye", col, M, lean)
    # the protractor and its wedges
    pr = e2f.empty("ts_prot", (px, PROT_Y, pz), col)
    pr.parent = root
    _protractor(col, M, pr)
    a, b = PROT[0] + 0.205, PROT[1] - 0.008
    mid = (a + b) / 2
    T["wedge_full"] = _wedge("ts_wedge", col, M["ts_red"], a, b, -0.0022, pr)
    T["wedge"] = T["wedge_full"]
    T["wedge_a"] = _wedge("ts_wedge_a", col, M["ts_red"], mid + 0.008, b, -0.0024, pr)
    T["wedge2"] = _wedge("ts_wedge_b", col, M["ts_red"], a, mid - 0.008, -0.0024, pr)
    T["blade"] = _wedge("ts_blade", col, M["ts_red"], 0.075, R_LE - 0.13, -half - 0.075 - PROT_Y, pr)
    if page:
        _page_stand(T, col, M, root)
    T["angle"] = 0.0
    _pose_tail(T, 0.0)


PAGE_AT = (2.02, -0.55, 1.28)


def _page_stand(T, col, M, root):
    """A document stand beside the rig: a sloped tray on a post. The page's lower edge rests on the lip."""
    x, y, z = PAGE_AT
    e = e2f.empty("ts_stand", (x, y, z), col)
    e.parent = root
    e.rotation_euler = (math.radians(-14), 0, math.radians(10))
    P = Parts()
    P.box("ts_panel", (0.36, 0.008, 0.47), (0, 0.006, 0.225))
    P.box("ts_bright", (0.36, 0.034, 0.005), (0, -0.011, -0.0035))
    P.box("ts_bright", (0.36, 0.004, 0.014), (0, -0.028, 0.002))
    P.cyl("ts_steel", (0, 0.030, 0.10), (0, 0.030, 0.30), 0.016, 24)
    P.finish("ts_tray", col, M, e, bevel={"ts_panel": 0.003, "ts_bright": 0.001})
    Q = Parts()
    Q.cyl("ts_frame", (x - 0.01, y + 0.09, 0.02), (x - 0.01, y + 0.09, z + 0.16), 0.017, 28)
    Q.cyl("ts_steel", (x - 0.01, y + 0.02, z + 0.15), (x - 0.01, y + 0.11, z + 0.15), 0.013, 20)
    Q.lathe("ts_frame", [(0, 0), (0, 0.17), (0.012, 0.17), (0.022, 0.06), (0.06, 0.024), (0.06, 0)], (x - 0.01, y + 0.09, 0), (0, 0, 1), 56)
    Q.finish("ts_standpost", col, M, root)
    T["page_stand"] = e2f.empty("page_stand", (0, 0.0, 0.0), col)
    T["page_stand"].parent = e


def _rig_pose(T, deg):
    """Where the clevis is at an angle: (rise, lean of the screw, turns)."""
    a = math.radians(deg)
    x, z = T["lug"]
    X, Z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    return X - x, Z - z


def _pose_tail(T, deg, frame=None):
    dx, dz = _rig_pose(T, deg)
    lug = T["lug"]
    foot = 0.70                                                                     # the screw leans about its gearbox
    loc = (JACK_X + dx, 0, PIVOT[2] + lug[1] + dz)
    lean = math.atan2(dx, foot + dz)
    T["tail"].rotation_euler[1] = math.radians(deg)
    T["lean"].location = loc
    T["lean"].rotation_euler[1] = lean
    T["screw"].rotation_euler[2] = 2 * PI * dz / 0.0127
    if frame is not None:
        for o, p, i in ((T["tail"], "rotation_euler", 1), (T["lean"], "location", -1), (T["lean"], "rotation_euler", 1), (T["screw"], "rotation_euler", 2)):
            o.keyframe_insert(p, index=i, frame=frame)


# ----------------------------------------------------------------------------- moving things: CUT


def _linear(ids, frame):
    for o in ids:
        seq.set_linear(o, {frame})


def key_trim(T, frame, units, linear=False):
    """Everything from the wheel to the tail stands at `units` degrees at this frame (+ = leading edge up, nose down)."""
    turns = TURNS * units
    a = math.radians(units)
    rise = ARM * math.sin(a)
    for o, ax, k in T["spins"]:
        e2f.key(o, "rotation_euler", frame, 2 * PI * turns * k, ax)
    e2f.key(T["screw"], "rotation_euler", frame, -2 * PI * rise / LEAD, 2)
    e2f.key(T["nut"], "location", frame, HINGE[2] + rise, 2)
    e2f.key(T["tail"], "rotation_euler", frame, a, 1)
    for m, r in (("ts_cable", DRUM_R + 0.004), ("ts_chain", 0.046)):
        e2f.key_socket(seq.node(T["M"][m], "phase"), frame, -2 * PI * r * turns)
    T["units"] = units
    if linear:
        _linear([o for o, _, _ in T["spins"]] + [T["screw"], T["nut"], T["tail"], T["M"]["ts_cable"].node_tree, T["M"]["ts_chain"].node_tree], frame)


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def key_load(T, frame, t):
    n = len(T["arrows"])
    for i, o in enumerate(T["arrows"]):
        s = max(0.0001, _smooth(t * 1.6 - 0.6 * (i % 10) / 9))
        e2f.key(o, "scale", frame, (s, s, s))
    for o in T["forces"]:
        s = max(0.0001, _smooth(t * 1.25 - 0.25))
        e2f.key(o, "scale", frame, (s, s, s))
    e2f.key(T["elevator"], "rotation_euler", frame, math.radians(-13) * _smooth(t), 1)
    return n


def run_load(T, f0, f1):
    """The load comes on from f0 to f1, arrow after arrow."""
    for f in list(range(int(f0), int(f1), 3)) + [int(f1)]:
        key_load(T, f, (f - f0) / max(1, f1 - f0))


def key_speed(T, f0, f1, v0, v1):
    T["speed"].run(f0, f1, v0, v1)


def key_strain(T, frame, t, taut=None):
    for o in T["rocks"]:
        e2f.key(o, "rotation_euler", frame, math.radians(-7) * t, 1)
    k = T["cable"].data.shape_keys.key_blocks["sag"]
    k.value = 1.0 - max(0.0, min(1.0, t if taut is None else taut))
    k.keyframe_insert("value", frame=frame)
    T["strain"] = t


def run_strain(T, f0, f1):
    """Push, give, push again, and stop dead at f1."""
    for s, t, k in ((0, 0, 0), (0.16, 0.75, 0.8), (0.27, 0.35, 0.55), (0.45, 1.0, 1.0), (0.56, 0.62, 0.8), (0.74, 1.05, 1.0), (0.84, 0.9, 1.0), (1.0, 1.0, 1.0)):
        key_strain(T, round(f0 + (f1 - f0) * s), t, k)


def key_lock(T, frame, dur=9):
    o = T["lock"]
    for q in [o] + list(o.children_recursive):
        q.hide_render = q.hide_viewport = False
        for p in ("hide_render", "hide_viewport"):
            e2f.key(q, p, min(0, frame - 1), True)
            e2f.key(q, p, frame, False)
    n = max(3, dur)
    for k in range(n + 1):                                                          # a fall, keyed frame by frame
        e2f.key(o, "location", frame + k, _lock_at(0.9 * (1 - (k / n) ** 2)))
    for k, dz in ((2, 0.010), (4, 0.0), (5, 0.003), (6, 0.0)):
        e2f.key(o, "location", frame + n + k, _lock_at(dz))


def key_dim(T, frame, k):
    """All the room's light, 1 = as built."""
    for o in T["lights"].values():
        full = o.data.get("full") or o.data.energy
        o.data["full"] = full
        o.data.energy = full * k
        o.data.keyframe_insert("energy", frame=frame)
    for s in T["lit"]:
        sock, full = s
        e2f.key_socket(sock, frame, full * k)


def _lit_sockets(col, scene, skip=()):
    """Every glowing material the room uses, and the world: (socket, strength as built)."""
    out, seen = [], set()
    for o in col.all_objects:
        for sl in getattr(o, "material_slots", []):
            m = sl.material
            if m is None or m.name in seen or m in skip or not m.use_nodes:
                continue
            seen.add(m.name)
            for n in list(m.node_tree.nodes):
                if n.type == "EMISSION" and n.inputs["Strength"].is_linked:          # drawn screens: a dimmer in between
                    t = m.node_tree
                    src = n.inputs["Strength"].links[0].from_socket
                    k = t.nodes.new("ShaderNodeMath")
                    k.operation = "MULTIPLY"
                    k.inputs[1].default_value = 1.0
                    t.links.new(src, k.inputs[0])
                    t.links.new(k.outputs[0], n.inputs["Strength"])
                    out.append((k.inputs[1], 1.0))
                elif n.type == "EMISSION" and not n.inputs["Strength"].is_linked and n.inputs["Strength"].default_value > 0:
                    out.append((n.inputs["Strength"], n.inputs["Strength"].default_value))
                elif n.type == "BSDF_PRINCIPLED" and not n.inputs["Emission Strength"].is_linked and n.inputs["Emission Strength"].default_value > 0:
                    out.append((n.inputs["Emission Strength"], n.inputs["Emission Strength"].default_value))
    if scene.world and scene.world.use_nodes:
        for n in scene.world.node_tree.nodes:
            if n.type == "BACKGROUND":
                out.append((n.inputs["Strength"], n.inputs["Strength"].default_value))
    return out


# ----------------------------------------------------------------------------- moving things: RIG


def key_tail(T, frame, deg):
    _pose_tail(T, deg, frame)
    T["angle"] = deg


def key_step(T, frame, deg, frames=12, limit=7.5):
    a0, a1 = T["angle"], min(limit, T["angle"] + deg)
    n = max(2, int(frames))
    for k in range(n + 1):                                                          # frame by frame: clevis, screw and tail stay together
        _pose_tail(T, a0 + (a1 - a0) * _smooth(k / n), frame + k)
    T["angle"] = a1
    return a1


def _key_wedge(o, frame, deg):
    k = o.data.shape_keys.key_blocks["deg"]
    k.value = deg
    k.keyframe_insert("value", frame=frame)


def key_wedge(T, frame, deg):
    _key_wedge(T["wedge_full"], frame, deg)


def key_blade(T, frame, deg):
    _key_wedge(T["blade"], frame, deg)


def key_compare(T, frame, frames=12, a=0.6, b=2.5):
    """The wedge in place closes while the two stand up side by side: a beyond (left), b next to the scale (right)."""
    k = T["wedge_full"].data.shape_keys.key_blocks["deg"]
    _key_wedge(T["wedge_full"], frame, k.value)
    _key_wedge(T["wedge_full"], frame + max(2, frames // 2), 0.0)
    for o, v in ((T["wedge_a"], a), (T["wedge2"], b)):
        _key_wedge(o, frame, 0.0)
        _key_wedge(o, frame + frames, v)


_FACE = {"front": 0.0, "down": PI / 2, "back": PI}


def key_plate(T, which, frame, face, frames=8):
    o = T["plates"][which]
    e2f.key(o, "rotation_euler", frame, o.rotation_euler[0], 0)
    e2f.key(o, "rotation_euler", frame + frames, _FACE[face], 0)


def key_version(T, frame, n, frames=8):
    key_plate(T, "version", frame, "front" if n == 1 else "back", frames)


def key_count(T, frame, n, frames=6):
    T["counter"].key(frame, n, frames)


# ----------------------------------------------------------------------------- the set


def build_trimsys(state, scene=None, plates=PLATES, versions=VERSIONS, speed_label="SPEED", page=False):
    if state not in STATES:
        raise SystemExit(f"unknown state {state}: {STATES}")
    scene = scene or bpy.context.scene
    col = e2f.collection("trimsys_set")
    M = engine.materials()
    M.update(tp.materials())
    T = {"state": state, "scene": scene, "col": col, "M": M}
    T["room"] = lab.build_room(col, M)
    for o in col.all_objects:                        # the big wall screen hangs where the words go: switched off
        if o.type == "MESH" and "_screen_" in o.name and max(o.dimensions) > 1.5 and o.data.materials[0].name == "scr_plot_g":
            o.data = o.data.copy()
            o.data.materials[0] = e2f.mat_plain("ts_screen_off", (0.006, 0.007, 0.008), rough=0.45, **{"Specular IOR Level": 0.12})
    T["lit"] = _lit_sockets(col, scene)
    T["lights"] = _lights(col, state)
    if state == "CUT":
        _build_cut(T, speed_label)
    else:
        _build_rig(T, plates, versions, page)
    return T


camera = engine.camera                # camera(name, target, az, dist, height, lens, fstop) -> e2f.Rig posed at frame 0

VIEWS = {
    # state: [(view, target, az, dist, height, lens, f-stop)]
    "CUT": [
        ("wide", (0.16, 0.0, 1.50), 80, 7.9, 0.75, 35, 8.0),
        ("dim", (0.3, 0.0, 1.70), 74, 7.6, 0.55, 35, 8.0),
        ("wheel", (-2.90, -0.20, 1.72), 66, 1.55, 0.30, 42, 4.0),
        ("cable", (-0.55, -0.10, 1.18), 62, 2.30, 0.42, 38, 4.0),
        ("screw", (1.48, 0.0, 1.55), 72, 2.35, 0.20, 42, 5.6),
        ("tail", (2.35, 0.0, 1.60), 78, 3.7, 0.30, 42, 5.6),
    ],
    "RIG": [
        ("side", (-0.20, 0.0, 1.66), 88, 4.55, 0.18, 40, 5.6),
        ("protractor", (-1.40, -0.20, 1.72), 86, 1.75, 0.06, 45, 5.6),
        ("compare", (-1.42, -0.20, 1.70), 88, 1.30, 0.03, 45, 8.0),
        ("counter", (0.60, -0.55, 1.40), 80, 2.2, 0.25, 42, 4.0),
        ("three", (-0.25, 0.0, 1.50), 60, 4.6, 0.75, 38, 5.6),
        ("page", (0.30, 0.0, 1.62), 92, 5.3, 0.20, 40, 5.6),
    ],
}


def view_pose(state, view):
    """A view as a seq pose (for seq.shot_cam, Cam.path ...)."""
    v = next(v for v in VIEWS[state] if v[0] == view)
    return seq.pose(v[1], v[2], v[3], v[4], lens=v[5], fstop=v[6])


def settings(scene):
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 32
    scene.cycles.max_bounces = 8
    e2f.world(scene, (0.006, 0.008, 0.012))


def _demo(T):
    """What the stills show: each view is one frame."""
    if T["state"] == "CUT":
        key_trim(T, 0, 1.0)
        key_trim(T, 3, 1.0)
        key_trim(T, 4, 4.0)
        key_load(T, 3, 0)
        key_load(T, 4, 1)
        T["speed"].put(340)
        for f, k in ((0, 1.0), (1, 0.12), (2, 1.0)):
            key_dim(T, f, k)
        key_lock(T, -12)
        key_strain(T, 0, 0)
        key_strain(T, 2, 1)
    else:
        for f, a in enumerate((2.5, 2.5, 2.5, 5.0, 2.5, 2.5)):
            key_tail(T, f, a)
        key_wedge(T, 0, 2.5)
        key_wedge(T, 1, 2.5)
        key_wedge(T, 2, 0.0)
        key_wedge(T, 3, 2.5)
        for o, v in ((T["wedge_a"], 0.6), (T["wedge2"], 2.5)):
            _key_wedge(o, 1, 0.0)
            _key_wedge(o, 2, v)
            _key_wedge(o, 3, 0.0)
        key_blade(T, 0, 2.5)
        key_blade(T, 1, 0.0)
        key_blade(T, 3, 0.0)
        key_blade(T, 4, 2.5)
        for w, f in (("high", "back"), ("low", "front"), ("version", "back")):
            T["plates"][w].rotation_euler[0] = _FACE[f]
        T["counter"].put(2)


def _demo_moves(T, scene):
    """States CUT_MOVE and RIG_MOVE: every move in turn, for checking (and as an example for the chapters)."""
    def pose(state, view):
        return view_pose(state, view)
    c = seq.Cam(scene, "cam_move", lens=42, fstop=5.6)
    c.cut(0)
    if T["state"] == "CUT":
        key_trim(T, 0, 0.0)
        key_trim(T, 90, 1.0)
        key_trim(T, 150, 4.0)
        key_load(T, 90, 0)
        run_load(T, 91, 150)
        key_speed(T, 91, 150, 200, 340)
        run_strain(T, 160, 200)
        key_lock(T, 200)
        for f, v in ((0, "wheel"), (30, "wheel"), (60, "screw"), (90, "screw"), (100, "tail"), (150, "tail"), (160, "wheel"), (220, "wheel")):
            q = pose("CUT", v)
            c.rig.pose(f, q["target"], q["az"], q["dist"], q["height"], lens=q["lens"])
        scene.frame_end = 220
    else:
        for w, f in (("high", "front"), ("low", "down")):
            key_plate(T, w, 0, f, 1)
        key_tail(T, 0, 0.0)
        key_wedge(T, 0, 0.0)
        key_step(T, 10, 0.6)
        key_wedge(T, 10, 0.0)
        key_wedge(T, 22, 0.6)
        key_version(T, 30, 2)
        key_plate(T, "high", 34, "back")
        key_plate(T, "low", 38, "front")
        key_wedge(T, 45, 0.6)
        key_wedge(T, 57, 2.5)
        key_step(T, 45, 1.9)
        key_compare(T, 65)
        for i in range(3):
            key_step(T, 85 + 20 * i, 2.5)
            key_count(T, 85 + 20 * i, i + 1)
        q = pose("RIG", "side")
        c.rig.pose(0, q["target"], q["az"], q["dist"], q["height"], lens=q["lens"])
        scene.frame_end = 150


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1].upper() if "--state" in argv else "CUT"
    MOVE, STATE = STATE.endswith("_MOVE"), STATE.replace("_MOVE", "")
    views = [] if MOVE else VIEWS[STATE]
    scene = e2f.reset(frames=max(1, len(views)))
    settings(scene)
    T = build_trimsys(STATE, scene, page=True)
    _demo_moves(T, scene) if MOVE else _demo(T)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
