"""GPS Down (video 17), set SPACE: the navigation satellite, close up. Shots 4, 7 (panel 2), 13, 14, 18, 23, 27, 32, 53.

Generic: no logos, names or real design. Meters; it flies toward +X with the Earth below (-Z) and its wings along +-Y.
The body is 1.9 m across, centered on the root (x, y, z -0.95..0.95); the antenna deck is at z -1.0 and its twelve helix
antennas reach down to z -1.85; the wings reach y +-7.1. The front that views show is the +X face.

    import gpssat, seq
    R = gpssat.build_gpssat("HERO", scene)                    # satellite, light, Earth, stars; no cameras
    S = R["sat"]
    gpssat.key_flag(S, W("unhealthy"))
    cam = seq.shot_cam(scene, shot, gpssat.view_pose("HERO", "flag"), push=0.05, clip=gpssat.CLIP)

BUILD
build_gpssat(state, scene=None, earth=True, stars=0.6, col=None, **sat_options) -> dict
    keys: sat, signal, ghost, earth, lights, sun_dir, col, state (a part the state lacks is None). States:
    HERO    the Earth's curved edge below, the front face closed; flag, pin and dial fitted, all hidden until keyed;
            a signal at strength 0 (key it up). Shots 4, 18, 23, 53
    CLOCK   the front face cut open on the atomic clock, the Sun grazing past. Shot 13 (18 can stay on it)
    SIGNAL  the whole Earth at its true size in the sky (28 degrees across), rings going down to it. Shot 14
    OLD     weathered 1.0, the tag fitted, the Earth's edge below, the signal on. Shots 27, 32
    GHOST   the pale copy 18 m to the side (+Y), a dashed line between. Shot 7, panel 2
gps_sat(col=None, name="gps", weathered=0.0, clock=False, flag=False, tag=False, pop=False) -> S    one satellite alone
    S: root (empty: move, turn, scale it), objects, mats, value_mats, wings [2 pivots], light parts below. clock=True cuts
    the window into the +X face. set_wings(S, degrees) turns both wings' cells from up (0) toward +X (90).
signal(S, name="signal", half_angle=13.9, reach=1800.0) -> G      the rings, parented to the satellite, along its -Z
ghost(S, offset=(0, 18, 0), name="ghost") -> H                     parented too; H["root"] is the copy
place_earth(col, "near"|"far", sun, away_az=35, lat_lon=(4, -80)) -> E     Solar Superstorm's globe (earth.py), 400 m
    in radius: "near" = its edge crosses the view of a camera at azimuth away_az; "far" = straight below, 1668 m off.
    A scene that has its own Earth: build_gpssat(..., earth=False).

KEYS (pts = [(frame, value), ...])
key_value(X, name, pts) / set_value(X, name, v)   on every material of S, G or H that has the Value node `name`:
    S  "weathered" 0..1    "amber" 0..1 (tint and lamps)    "dark" 0..1 (gray, lamps out)    "clock" (use key_clock)
    G  "strength" 0..1     "amber" 0..1 (color)    "phase" (rings sent so far)    "reach" 0..1 (1 = all the way down)
    H  "ghost" 0..1        "line" 0..1 (the dashes run out from the satellite to the copy)     "amber" (1 = amber, 0 = pale)
key_state(S, [(frame, "WHITE"|"AMBER"|"GRAY"), ...], dur=8)     each change eases over dur frames from its frame
key_clock(S, pts)                 the glow, 0..1.5, its bloom and its light together
pulse(S, a, b, period=30, lo=0.40, hi=1.05)     a steady beat: a quick rise, a slower fall, once every `period` frames
key_signal(G, a, b, speed=1.0, start=24.0)       constant run; speed = rings a second (at 30 fps), start = rings already out
                                  (24 = the whole way down is filled, 0 = the first ring leaves at frame a). ring_at(G, k, phase) -> (center, radius) of ring k
                                  in satellite space (k = 0 is the first ring sent), for a label that rides on it;
                                  phase_at(G, frame) gives the phase key_signal set there
key_flag(S, frame, up=True)       up: 7 frames with a small overshoot (it reads as up at frame + 4); up=False: it drops
key_tag(S, frame, dur=16)         the tag flies in from the side and swings to rest by frame + dur + 40
key_out(S, "pin"|"dial", a, b, out=True, to=None, yaw=None)     comes out of the antennas, growing, and stops at `to` in
                                  satellite space (default OUT_AT), turned `yaw` degrees like a camera azimuth (default 32:
                                  it faces the "antenna" view); out=False goes back in
key_hands(S, a, b, minutes0, minutes1)      the dial's three hands, times in minutes after 12:00 (default 10:08)

VIEWS[state] = [(name, target, azimuth, distance, height, lens, f-stop)]; view_pose(state, name) -> a pose dict for
seq.shot_cam; camera(scene, state, name or index, frame, at); CLIP = (0.05, 4000) is needed for the Earth.

    blender -b --factory-startup -P blender/gpsdown/gpssat.py -- out.blend --state HERO
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import gpssat_parts as G  # noqa: E402  (puts blender/solarstorm, newglenn and lib on the path)
from gpssat_parts import BACK, BLACK, BRASS, COPPER, DARK, AMBERF, GOLD, HOLE, LAMP, LENS, METAL, MIRROR, SILVER, WHITE  # noqa: E402
import craft  # noqa: E402
import craft_parts as K  # noqa: E402
import e2f  # noqa: E402
import pad as P  # noqa: E402
import spacekit  # noqa: E402

CLIP = (0.05, 4000.0)
OUT_AT = {"pin": (1.9, -1.18, -3.30), "dial": (1.9, -1.18, -2.85)}
EARTH_R = 400.0
B = 0.95                                        # half the body


# ----------------------------------------------------------------------------- keys


def _key(sock, pts):
    for f, v in pts:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)


def set_value(X, name, v):
    for m in X["value_mats"][name]:
        m.node_tree.nodes[name].outputs[0].default_value = v


def key_value(X, name, pts):
    for m in X["value_mats"][name]:
        _key(m.node_tree.nodes[name].outputs[0], pts)


def key_state(S, pts, dur=8):
    look = {"WHITE": (0.0, 0.0), "AMBER": (1.0, 0.0), "GRAY": (0.0, 1.0)}
    for i, nm in enumerate(("amber", "dark")):
        out, prev = [], None
        for f, st in pts:
            v = look[st][i]
            if prev is not None:
                out.append((f, prev))
                f += dur
            out.append((f, v))
            prev = v
        key_value(S, nm, out)


def _fcurves(idblock):
    import seq
    return seq.fcurves(idblock)


def key_clock(S, pts):
    key_value(S, "clock", pts)
    li = S["clock"]["light"].data
    for f, v in pts:
        li.energy = G.CLOCK_WATTS * v
        li.keyframe_insert("energy", frame=f)


def pulse(S, a, b, period=30, lo=0.40, hi=1.05):
    pts, f = [], a
    while f < b:
        pts += [(f, lo), (f + round(period * 0.16), hi), (f + round(period * 0.40), lo + (hi - lo) * 0.45)]
        f += period
    key_clock(S, pts + [(f, lo)])


def key_signal(X, a, b, speed=1.0, start=24.0):
    X["run"] = (a, speed / 30.0, start)
    key_value(X, "phase", [(a, start), (b, start + (b - a) * speed / 30.0)])
    for m in X["value_mats"]["phase"]:
        for fc in _fcurves(m.node_tree):
            if '"phase"' in fc.data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                fc.extrapolation = "LINEAR"


def phase_at(X, frame):
    a, step, start = X["run"]
    return start + (frame - a) * step


def ring_at(X, k, phase):
    u = max(0.0, (phase - k) * X["pitch"])
    d = X["u0"] * (math.exp(u / X["u0"]) - 1.0)
    return Vector((0, 0, X["z0"] - d)), X["r0"] + d * X["tan"]


def _keyrot(o, frame, rot):
    o.rotation_euler = rot
    o.keyframe_insert("rotation_euler", frame=frame)


def _show(parts, frame, on=True):
    for o in parts:
        for path in ("hide_render", "hide_viewport"):
            if frame > 0 and on:
                e2f.key(o, path, frame - 1, True)
            e2f.key(o, path, frame, not on)


def key_flag(S, frame, up=True):
    f, H = S["flag"], math.pi / 2
    if up:
        _show(f["parts"], frame)
        for df, a in ((0, -H), (4, 0.17), (6, -0.07), (8, 0.02), (10, 0.0)):
            _keyrot(f["pivot"], frame + df, (0, a, 0))
    else:
        for df, a in ((0, 0.0), (2, 0.06), (8, -H)):
            _keyrot(f["pivot"], frame + df, (0, a, 0))
        for o in f["parts"]:
            for path in ("hide_render", "hide_viewport"):
                e2f.key(o, path, frame + 8, True)


def key_tag(S, frame, dur=16):
    t = S["tag"]
    _show(t["parts"], frame)
    for df, p in ((0, (1.8, -9.5, 0.6)), (dur, (0, 0, 0))):
        t["holder"].location = p
        t["holder"].keyframe_insert("location", frame=frame + df)
    e = dur
    for df, rx, rz in ((0, -0.7, 0.5), (e, 0.42, -0.20), (e + 9, -0.24, 0.02), (e + 18, 0.11, -0.12), (e + 28, -0.02, -0.05), (e + 40, 0.03, -0.07)):
        _keyrot(t["pivot"], frame + df, (rx, 0, rz))


def key_out(S, what, a, b, out=True, to=None, yaw=None):
    o = S[what]
    p0, p1 = Vector((0.15, -0.1, -1.35)), Vector(to or OUT_AT[what])
    mid = Vector((p0.x * 0.7 + p1.x * 0.3, p0.y * 0.7 + p1.y * 0.3, p1.z - 0.15))
    steps = [(0.0, p0, 0.03), (0.5, mid, 0.45), (1.0, p1, 1.0)]
    _keyrot(o["pivot"], a, (0, 0, math.radians(-(32 if yaw is None else yaw))))
    for f, p, s in steps:
        fr = a + (b - a) * (f if out else 1 - f)
        e2f.key(o["pivot"], "location", fr, tuple(p))
        e2f.key(o["pivot"], "scale", fr, (s, s, s))
    if out:
        _show(o["parts"], a)
    else:
        _show(o["parts"], b, on=False)


def key_hands(S, a, b, minutes0, minutes1):
    for nm, per in (("hour", 720.0), ("minute", 60.0), ("second", 1.0)):
        for f, m in ((a, minutes0), (b, minutes1)):
            _keyrot(S["dial"]["hands"][nm], f, (-2 * math.pi * m / per, 0, 0))


def set_wings(S, degrees):
    a = math.radians(degrees)
    S["wings"][0].rotation_euler = (0, a, 0)
    S["wings"][1].rotation_euler = (0, -a, math.pi)


# ----------------------------------------------------------------------------- the satellite


def _front(g, f, r, clock):
    """The +X face: foil round the window, or a closed face with its equipment."""
    x = B
    if clock:
        cy, cz, w, h = G.WIN
        a, b, c, d = cy - (w + 0.03) / 2, cy + (w + 0.03) / 2, cz - (h + 0.03) / 2, cz + (h + 0.03) / 2
        for y0, y1, z0, z1 in ((-B, B, -B, c), (-B, B, d, B), (-B, a, c, d), (b, B, c, d)):
            K.foil_patch(f, (x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), GOLD, r, cell=0.055, amp=0.008, puff=0.014)
        G.window_frame(g, x)
        G.bolts(g, [(x + 0.014, y, z) for y, z in G.rrect(cy, cz, w + 0.075, h + 0.075, 0.12, 2)] +
                [(x + 0.014, cy + s * (w / 2 + 0.037), cz + z) for s in (-1, 1) for z in (-0.3, -0.1, 0.1, 0.3)] +
                [(x + 0.014, cy + y, cz + s * (h / 2 + 0.037)) for s in (-1, 1) for y in (-0.45, -0.27, -0.09, 0.09, 0.27, 0.45)], r=0.011, h=0.007)
        return
    K.foil_patch(f, (x, -B, -B), (x, B, -B), (x, B, B), (x, -B, B), GOLD, r, cell=0.062, amp=0.011, puff=0.026)
    # a radiator of small mirrors, a white electronics box, sensors, a vent, handles
    g.box((x + 0.035, 0.38, 0.18), (0.035, 0.84, 1.06), WHITE)
    g.box((x + 0.058, 0.38, 0.18), (0.012, 0.76, 0.98), MIRROR)
    for z in (-0.29, 0.18, 0.65):
        g.box((x + 0.066, 0.38, z), (0.010, 0.80, 0.022), METAL)
    g.box((x + 0.066, 0.38, 0.18), (0.010, 0.022, 1.02), METAL)
    g.box((x + 0.07, -0.50, -0.36), (0.16, 0.48, 0.34), WHITE)
    g.box((x + 0.155, -0.50, -0.36), (0.012, 0.36, 0.22), DARK)
    for i in range(3):
        g.tube((x + 0.16, -0.62 + i * 0.12, -0.36), (x + 0.20, -0.62 + i * 0.12, -0.36), 0.034, METAL, 20)
        g.tube((x + 0.20, -0.62 + i * 0.12, -0.36), (x + 0.225, -0.62 + i * 0.12, -0.36), 0.026, BRASS, 16)
        G.sweep(g, G.arc((x + 0.225, -0.62 + i * 0.12, -0.36), (x + 0.03, -0.70 + i * 0.09, -0.84), (0.10, 0.0, -0.02)), 0.013, (DARK, AMBERF, DARK)[i], 8)
    g.box((x + 0.05, 0.36, -0.66), (0.09, 0.56, 0.24), DARK)
    for i in range(7):
        g.box((x + 0.10, 0.36, -0.75 + i * 0.03), (0.014, 0.50, 0.008), METAL)


def gps_sat(col=None, name="gps", weathered=0.0, clock=False, flag=False, tag=False, pop=False):
    col = col or e2f.collection(name)
    M = G.mats(name, weathered)
    k = K.Kit(col, name, M)
    r = k.rnd
    # the skins
    f = P.Geo()
    K.foil_box(f, (0, 0, 0), (2 * B, 2 * B, 2 * B), GOLD, r, cell=0.062, amp=0.011, puff=0.026, skip="XyYzZ")
    K.foil_box(f, (0, 0, 0), (2 * B, 2 * B, 2 * B), SILVER, r, cell=0.062, amp=0.009, puff=0.018, skip="XxzZ")
    K.foil_box(f, (0, 0, 0), (2 * B, 2 * B, 2 * B), BLACK, r, cell=0.075, amp=0.010, puff=0.016, skip="XxyYz")
    g = P.Geo()
    _front(g, f, r, clock)
    k.geo(f, "foil", smooth=False, recalc=False)
    # corner members and rails, a hair proud of the foil
    e = B + 0.006
    for a in (-1, 1):
        for b in (-1, 1):
            g.box((a * e, b * e, 0), (0.050, 0.050, 2 * B + 0.05), METAL)
            g.box((a * e, 0, b * e), (0.050, 2 * B + 0.05, 0.050), METAL)
            g.box((0, a * e, b * e), (2 * B + 0.05, 0.050, 0.050), METAL)
    G.bolts(g, [(e + 0.025, s * e, -0.80 + i * 0.20) for s in (-1, 1) for i in range(9)] + [(e + 0.025, -0.75 + i * 0.25, s * e) for s in (-1, 1) for i in range(7)], r=0.012, h=0.008)
    # status lamps along the front's lower rail
    for s in (-1, 1):
        g.box((e + 0.034, s * 0.62, -e), (0.020, 0.30, 0.030), DARK)
        for i in range(4):
            g.box((e + 0.046, s * 0.62 + (i - 1.5) * 0.065, -e), (0.010, 0.036, 0.014), LAMP)
    # the sides that carry the wings: mirror radiators round the drive
    for s in (-1, 1):
        y = s * (B + 0.030)
        g.box((0.0, y, 0.52), (1.60, 0.030, 0.62), WHITE)
        g.box((0.0, y + s * 0.018, 0.52), (1.52, 0.010, 0.54), MIRROR)
        g.box((0.0, y, -0.54), (1.60, 0.030, 0.56), WHITE)
        g.box((0.0, y + s * 0.018, -0.54), (1.52, 0.010, 0.48), MIRROR)
        for x in (-0.38, 0.0, 0.38):
            g.box((x, y + s * 0.024, 0.52), (0.018, 0.010, 0.60), METAL)
            g.box((x, y + s * 0.024, -0.54), (0.018, 0.010, 0.54), METAL)
        g.tube((0, s * B, 0), (0, s * (B + 0.10), 0), 0.170, METAL, 40)
        g.tube((0, s * (B + 0.10), 0), (0, s * (B + 0.22), 0), 0.115, DARK, 36)
        g.tube((0, s * (B + 0.22), 0), (0, s * (B + 0.25), 0), 0.135, METAL, 36)
        g.box((0.58, s * (B + 0.06), 0.0), (0.26, 0.10, 0.20), WHITE)
        G.sweep(g, G.arc((0.45, s * (B + 0.06), 0.0), (0.10, s * (B + 0.16), 0.0), (0, s * 0.05, -0.08)), 0.014, DARK, 8)
        for z in (-0.84, 0.84):                  # small thrusters at the corners
            for x in (-1, 1):
                K.thruster(g, (x * 0.80, s * (B + 0.08), z), (x * 0.5, s, 0.15 if z > 0 else -0.15), 0.032, 0.09)
    # the roof: the kick engine, star trackers, a tank's dome, plumbing, a whip antenna
    z = B
    g.ring((-0.32, 0.0), 0.30, 0.36, z, z + 0.05, METAL, 56)
    g.tube((-0.32, 0, z), (-0.32, 0, z + 0.14), 0.13, METAL, 36)
    g.tube((-0.32, 0, z + 0.14), (-0.32, 0, z + 0.20), 0.055, DARK, 30)
    g.tube((-0.32, 0, z + 0.20), (-0.32, 0, z + 0.50), 0.060, DARK, 48, r2=0.215, caps=False)
    for y, t in ((-0.62, -0.35), (0.62, 0.35)):
        g.box((0.46, y, z + 0.07), (0.30, 0.26, 0.13), WHITE)
        a, d = Vector((0.46, y, z + 0.12)), Vector((0.45, t, 1.0)).normalized()
        g.tube(a, a + d * 0.24, 0.085, WHITE, 30, r2=0.105)
        g.tube(a + d * 0.238, a + d * 0.243, 0.094, HOLE, 30)
        g.tube(a + d * 0.243, a + d * 0.245, 0.055, LENS, 30)
    g.box((-0.70, 0.55, z + 0.08), (0.36, 0.40, 0.15), DARK)
    g.box((-0.70, -0.58, z + 0.06), (0.30, 0.34, 0.11), WHITE)
    g.pipe([(-0.20, 0.10, z + 0.06), (0.05, 0.30, z + 0.06), (0.05, 0.60, z + 0.06), (0.28, 0.66, z + 0.06)], 0.014, METAL, 10)
    g.pipe([(-0.45, -0.10, z + 0.06), (-0.62, -0.30, z + 0.06), (-0.62, -0.42, z + 0.06)], 0.014, METAL, 10)
    g.tube((-0.80, 0.80, z), (-0.80, 0.80, z + 1.05), 0.012, METAL, 10, r2=0.006)
    g.tube((-0.80, 0.80, z), (-0.80, 0.80, z + 0.10), 0.030, WHITE, 16)
    # the back
    g.box((-B - 0.03, 0.30, 0.10), (0.05, 0.90, 0.90), WHITE)
    g.box((-B - 0.07, -0.50, -0.30), (0.12, 0.40, 0.50), DARK)
    k.geo(g, "frame", bevel=0.0035)
    # the Earth-facing deck and its antennas
    g = P.Geo()
    zd = -1.040
    outer = [(x, y, zd + 0.030) for x, y in G.rrect(0, 0, 2.12, 2.12, 0.16)]
    G.loft(g, [outer, [(x, y, zd - 0.012) for x, y, _ in outer], [(x * 0.985, y * 0.985, zd - 0.020) for x, y, _ in outer]], [WHITE, METAL])
    g.add(outer, [tuple(range(len(outer)))], WHITE)
    g.add([(x * 0.985, y * 0.985, zd - 0.020) for x, y, _ in outer], [tuple(range(len(outer)))], WHITE)
    spots = [(0.300 * math.cos(math.radians(45 + 90 * i)), 0.300 * math.sin(math.radians(45 + 90 * i))) for i in range(4)]
    spots += [(0.790 * math.cos(math.radians(22.5 + 45 * i)), 0.790 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    for x, y in spots:
        G.helix_antenna(g, x, y, zd - 0.020)
    for s in (-1, 1):                             # a small sensor pair and two side antennas at the deck's corners
        g.tube((s * 0.90, s * 0.90, zd - 0.02), (s * 0.90, s * 0.90, zd - 0.16), 0.060, DARK, 24)
        g.tube((s * 0.90, s * 0.90, zd - 0.16), (s * 0.90, s * 0.90, zd - 0.164), 0.046, LENS, 24)
        g.tube((s * 0.90, -s * 0.90, zd - 0.02), (s * 0.90, -s * 0.90, zd - 0.42), 0.022, WHITE, 16)
        for i in range(3):
            g.tube((s * 0.90, -s * 0.90, zd - 0.16 - i * 0.10), (s * 0.90, -s * 0.90, zd - 0.166 - i * 0.10), 0.075, METAL, 24)
    k.geo(g, "deck", bevel=0.0)
    wl = K.wing(k, "wing_left", None, (0, B + 0.22, 0), (0, 0, 0), 3, 1.84, 1.64, gap=0.05, yoke=0.85)
    wr = K.wing(k, "wing_right", None, (0, -B - 0.22, 0), (0, 0, math.pi), 3, 1.84, 1.64, gap=0.05, yoke=0.85)
    S = {"root": k.root, "objects": k.objects, "mats": M, "wings": [wl, wr], "clock": None, "flag": None, "tag": None, "pin": None, "dial": None, "col": col, "name": name}
    S["value_mats"] = {"weathered": M["aging"], "amber": M["list"], "dark": M["list"]}
    if clock:
        G.bay(k)
        S["clock"] = G.atomic_clock(k)
        work = e2f.area_light(f"{name}_bay_light", (0.56, -0.20, 0.735), (0.35, 0.05, -0.2), (0.40, 0.40), 5.0, (0.72, 0.85, 1.0), col)
        work.parent, work.visible_camera = k.root, False                # a strip light in the bay ceiling: the shadows keep their shapes
        S["value_mats"]["clock"] = S["clock"]["mats"]
    if flag:
        S["flag"] = G.flag(k)
    if tag:
        S["tag"] = G.tag(k)
        for o in S["tag"]["parts"]:
            o.hide_render = o.hide_viewport = True
    if pop:
        S["pin"], S["dial"] = G.pin(k), G.dial(k)
        for o in S["pin"]["parts"] + S["dial"]["parts"]:
            o.hide_render = o.hide_viewport = True
        for nm, per in (("hour", 720.0), ("minute", 60.0), ("second", 1.0)):
            S["dial"]["hands"][nm].rotation_euler = (-2 * math.pi * 608.45 / per, 0, 0)
    set_wings(S, 62)
    return S


# ----------------------------------------------------------------------------- the signal


def signal(S, name="signal", half_angle=13.9, reach=1800.0):
    """Rings on a cone that opens toward the Earth: a crisp front with a soft trail. Their spacing grows with distance."""
    tan, r0, z0, u0, pitch = math.tan(math.radians(half_angle)), 0.92, -2.0, 7.0, 1.7
    umax = u0 * math.log(1 + reach / u0)
    mat, nd, em = K.emit_over(f"{S['name']}_{name}")
    st, am, ph, rc = K.value(nd, "strength", 1.0), K.value(nd, "amber"), K.value(nd, "phase", 24.0), K.value(nd, "reach", 1.0)
    s = K.sep(nd, e2f.object_coords(nd))
    d = nd.math("MAXIMUM", nd.math("SUBTRACT", z0, s["Z"]), 0.0)
    u = nd.math("MULTIPLY", nd.math("LOGARITHM", nd.math("ADD", 1.0, nd.math("DIVIDE", d, u0)), math.e), u0)
    q = nd.math("SUBTRACT", ph, nd.math("DIVIDE", u, pitch))          # rings that have passed this place
    x = nd.math("FRACT", q)
    sent = nd.math("GREATER_THAN", q, 0.0)
    front = nd.math("DIVIDE", x, 0.012, clamp=True)
    core = nd.math("MULTIPLY", front, nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", x, 0.055), clamp=True))
    trail = nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, x), 7.0), 0.13)
    b = nd.math("ADD", nd.math("MULTIPLY", core, 1.5), trail)
    fade = nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", u, umax), clamp=True)
    born = nd.math("DIVIDE", d, 0.5, clamp=True)
    gate = nd.math("LESS_THAN", u, nd.math("MULTIPLY", rc, umax))
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", b, sent), nd.math("MULTIPLY", fade, born)), nd.math("MULTIPLY", gate, st))
    nd.set(em, "Color", nd.mix(am, e2f.rgba(0.50, 0.78, 1.0), e2f.rgba(1.0, 0.46, 0.08)))
    nd.set(em, "Strength", k)
    g, n, rows = P.Geo(), 128, 90
    loops = []
    for i in range(rows + 1):
        dd = u0 * (math.exp(umax * i / rows / u0) - 1)
        loops.append([((r0 + dd * tan) * math.cos(2 * math.pi * j / n), (r0 + dd * tan) * math.sin(2 * math.pi * j / n), z0 - dd) for j in range(n)])
    G.loft(g, loops, 0)
    o = g.finish(f"{S['name']}_{name}", S["col"], [mat], smooth=True, recalc=False)
    o.parent = S["root"]
    K.glow_only(o)
    return {"object": o, "value_mats": {n_: [mat] for n_ in ("strength", "amber", "phase", "reach")}, "tan": tan, "r0": r0, "z0": z0, "u0": u0, "pitch": pitch, "run": (0, 1 / 30, 24.0)}


# ----------------------------------------------------------------------------- the ghost


def ghost(S, offset=(0, 18, 0), name="ghost"):
    """A see-through copy where the messages say the satellite is, and the dashed line to it."""
    col = S["col"]
    root = e2f.empty(f"{S['name']}_{name}", offset, col)
    root.parent = S["root"]
    mat, nd, em = K.emit_over(f"{S['name']}_{name}_glass")
    v, am = K.value(nd, "ghost", 1.0), K.value(nd, "amber", 1.0)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.35})
    ge = nd.new("ShaderNodeNewGeometry")
    front = nd.math("SUBTRACT", 1.0, ge.outputs["Backfacing"])
    at = nd.new("ShaderNodeAttribute", attribute_name="edge")
    glow = nd.math("ADD", 0.055, nd.math("ADD", nd.math("MULTIPLY", nd.math("POWER", lw.outputs["Facing"], 2.0), 0.16), nd.math("MULTIPLY", at.outputs["Fac"], 0.75)))
    color = nd.mix(am, e2f.rgba(0.60, 0.82, 1.0), e2f.rgba(1.0, 0.50, 0.13))
    nd.set(em, "Color", color)
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", glow, front), v))
    faces, lines = P.Geo(), P.Geo()
    w = 0.013

    def slab(c, size, tilt=0.0, about=None):
        g1, g2 = P.Geo(), P.Geo()
        g1.box(c, size)
        cs = [(c[0] + a * size[0] / 2, c[1] + b * size[1] / 2, c[2] + d * size[2] / 2) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
        for i in range(8):
            for j in range(i + 1, 8):
                if sum(abs(p - q_) > 1e-6 for p, q_ in zip(cs[i], cs[j])) == 1:
                    g2.beam(cs[i], cs[j], w)
        co, si = math.cos(tilt), math.sin(tilt)
        for src, dst in ((g1, faces), (g2, lines)):
            dst.add([(x * co + z * si, y, -x * si + z * co) for x, y, z in src.v], src.f)

    slab((0, 0, 0), (1.92, 1.92, 1.92))
    slab((0, 0, -1.04), (2.10, 2.10, 0.05))
    tilt = math.radians(62)
    for s in (-1, 1):
        for i in range(3):
            slab((0, s * (B + 0.22 + 0.85 + 0.82 + i * 1.69), 0), (1.84, 1.64, 0.03), tilt)
        lines.beam((0, s * B, 0), (0, s * (B + 0.5), 0), 0.05)
        for x in (-0.64, 0.64):
            lines.beam((0, s * (B + 0.47), 0), (x * math.cos(tilt), s * (B + 1.07), -x * math.sin(tilt)), 0.03)
    for i in range(12):
        a, q = (45 + 90 * i, 0.30) if i < 4 else (22.5 + 45 * i, 0.79)
        x, y = q * math.cos(math.radians(a)), q * math.sin(math.radians(a))
        lines.tube((x, y, -1.07), (x, y, -1.87), 0.055, 0, 14, r2=0.03)
    n_f = len(faces.f)
    faces.add(lines.v, lines.f)
    o = faces.finish(f"{S['name']}_{name}_body", col, [mat], recalc=False)
    at_ = o.data.attributes.new("edge", "FLOAT", "FACE")
    at_.data.foreach_set("value", [0.0] * n_f + [1.0] * (len(o.data.polygons) - n_f))
    o.parent = root
    K.glow_only(o)
    # the dashes, body to body (behind the wings' line, a little above it)
    lm, nl, el = K.emit_over(f"{S['name']}_{name}_dashes")
    ln, al = K.value(nl, "line", 1.0), K.value(nl, "amber", 1.0)
    L = Vector(offset).length
    run = nl.math("DIVIDE", K.sep(nl, e2f.object_coords(nl))["X"], L)
    nl.set(el, "Color", nl.mix(al, e2f.rgba(0.60, 0.82, 1.0), e2f.rgba(1.0, 0.50, 0.13)))
    nl.set(el, "Strength", nl.math("MULTIPLY", nl.math("LESS_THAN", run, ln), 1.3))
    g = P.Geo()
    x, dash, gap = 0.0, 0.42, 0.30
    while x + dash <= L:
        g.tube((x, 0, 0), (x + dash, 0, 0), 0.035, 0, 10)
        x += dash + gap
    for x in (0.0, L - 0.02):                     # each end stands on a roof
        g.tube((x, 0, -0.62), (x, 0, 0), 0.035, 0, 10)
        g.ball((x, 0, 0), 0.13, 0, 16)
    lo = g.finish(f"{S['name']}_{name}_line", col, [lm], smooth=True)
    lo.parent = S["root"]
    lo.location = (0, 0, 1.60)
    lo.rotation_euler = Vector(offset).to_track_quat("X", "Z").to_euler()
    K.glow_only(lo)
    return {"root": root, "body": o, "line": lo, "value_mats": {"ghost": [mat], "line": [lm], "amber": [mat, lm]}}


# ----------------------------------------------------------------------------- the Earth, the states


def place_earth(col, kind, sun, away_az=35.0, lat_lon=(4.0, -80.0), lean=24.0, cover=0.46):
    import earth
    a = math.radians(away_az)
    away = Vector((-math.cos(a), math.sin(a), 0))
    if kind == "near":
        t = math.radians(lean)
        d, dist = away * math.sin(t) + Vector((0, 0, -math.cos(t))), EARTH_R * 1.28
    else:
        d, dist = Vector((0, 0, -1)), EARTH_R * 4.17
    E = earth.build_earth("DAY_EAST", center=tuple(d * dist), radius=EARTH_R, col=col, world=False, sun=Vector(sun).normalized(), clouds=cover)
    # turn the globe so that lat_lon looks up at the satellite, north away from the camera
    up, north = -d, (away - away.project(d)).normalized()
    p = earth.latlon(*lat_lon, 0, (0, 0, 0), 1.0)
    n0 = (Vector((0, 0, 1)) - p * p.z).normalized()
    from mathutils import Matrix
    src = Matrix((n0.cross(p), n0, p)).transposed()
    dst = Matrix((north.cross(up), north, up)).transposed()
    E["root"].rotation_euler = (dst @ src.transposed()).to_euler()
    for nm in ("globe", "clouds", "air"):
        E[nm].visible_shadow = False
    return E


STATES = ("HERO", "CLOCK", "SIGNAL", "OLD", "GHOST")
SUN = {"HERO": (1.0, 0.42, 0.50), "CLOCK": (0.16, -1.0, 0.42), "SIGNAL": (0.75, 0.55, 0.62), "OLD": (0.85, 0.75, 0.42), "GHOST": (1.0, 0.30, 0.55)}
EARTH = {"HERO": "near", "CLOCK": None, "SIGNAL": "far", "OLD": "near", "GHOST": None}
VIEWS = {
    "HERO": [
        ("three_quarter", (0.0, -0.35, -0.62), 35, 14.6, 2.1, 35, None),
        ("flag", (0.25, 0.0, 0.35), 24, 7.6, 1.15, 35, None),
        ("turn", (0.0, 0.0, -0.45), 58, 9.0, 1.4, 32, None),
        ("antenna", (0.35, -0.2, -1.95), 32, 7.4, -2.3, 35, None),
    ],
    "CLOCK": [("window", (0.72, 0.02, -0.20), 20, 4.3, 0.60, 42, 8.0), ("cell", (0.70, 0.02, 0.0), 26, 2.05, 0.42, 42, 5.6), ("wide", (0.0, 0.0, -0.45), 30, 8.4, 1.2, 35, None)],
    "SIGNAL": [("along", (3.2, 0.0, -0.1), 24, 3.6, 13.5, 24, None), ("side", (0.0, 0.0, -3.6), 40, 17.5, 4.6, 30, None)],
    "OLD": [("three_quarter", (0.0, 0.0, -0.45), 28, 10.5, 1.6, 35, None), ("tag", (0.75, 0.0, 0.42), 20, 5.6, 0.75, 40, 8.0), ("fading", (0.0, 0.0, -2.1), 46, 15.0, 2.4, 33, None)],
    "GHOST": [("pair", (0.0, 9.0, -1.0), 8, 36.5, 5.0, 35, None)],
}


def view_pose(state, name=None):
    nm, tgt, az, dist, h, lens, fstop = next(v for v in VIEWS[state] if name in (None, v[0]))
    return dict(target=tgt, az=az, dist=dist, height=h, lens=lens, fstop=fstop)


def camera(scene, state, view, frame, at=(0, 0, 0)):
    v = VIEWS[state][view] if isinstance(view, int) else next(x for x in VIEWS[state] if x[0] == view)
    nm, tgt, az, dist, h, lens, fstop = v
    rig = e2f.Rig(f"cam_{state.lower()}_{nm}_{frame}", lens=lens, fstop=fstop or 8.0)
    d = rig.cam.data
    d.clip_start, d.clip_end = CLIP
    d.dof.use_dof = fstop is not None
    rig.pose(frame, Vector(tgt) + Vector(at), az, dist, h)
    e2f.cut_to(scene, rig, frame)
    return rig


def build_gpssat(state, scene=None, earth=True, stars=0.6, col=None, **options):
    scene = scene or bpy.context.scene
    col = col or e2f.collection(f"gpssat_{state.lower()}")
    spacekit.space_world(scene, stars=stars)
    scene.cycles.transparent_max_bounces = max(24, scene.cycles.transparent_max_bounces)
    sun = SUN[state]
    opt = {"HERO": dict(flag=True, pop=True), "CLOCK": dict(clock=True), "SIGNAL": {}, "OLD": dict(weathered=1.0, tag=True), "GHOST": {}}[state]
    S = gps_sat(col, **{**opt, **options})
    R = {"state": state, "col": col, "sat": S, "signal": None, "ghost": None, "earth": None, "sun_dir": sun}
    R["lights"] = craft.light_rig(col, (0, 0, 0), 2.6, sun, power={"CLOCK": 3.4, "OLD": 3.7}.get(state, 4.4), fill=0.55 if state != "CLOCK" else 0.22, card=0.8 if state != "CLOCK" else 0.22, rim=0.35)
    no_cards = bpy.data.collections.new(f"{col.name}_no_cards")     # the cards would lie on the solar cells as gray sheets
    for o in S["objects"]:
        if o.name.endswith("_cells"):
            no_cards.objects.link(o)
    for o in (S["flag"]["parts"] if S["flag"] else []):              # and would wash the red flag out to pink
        no_cards.objects.link(o)
    for c in no_cards.collection_objects:
        c.light_linking.link_state = "EXCLUDE"
    for nm, li in R["lights"].items():
        if "card" in nm:
            li.light_linking.receiver_collection = no_cards
    if state in ("HERO", "SIGNAL", "OLD"):
        R["signal"] = signal(S)
        if state == "HERO":
            set_value(R["signal"], "strength", 0.0)
    if state == "GHOST":
        R["ghost"] = ghost(S)
    if earth and EARTH[state]:
        R["earth"] = place_earth(col, EARTH[state], sun, away_az=VIEWS[state][0][2])
    return R


def _demo(scene, R, state):
    """One frame per picture of the sheet: (view, frame), each with the state at a different moment."""
    S, X = R["sat"], R["signal"]
    if state == "HERO":
        key_state(S, [(0, "WHITE"), (1, "AMBER"), (2, "GRAY"), (3, "WHITE")], dur=0)
        key_value(X, "strength", [(0, 0.0), (1, 1.0), (2, 0.0), (6, 0.0)])
        set_value(X, "amber", 1.0)
        key_flag(S, 3 - 10)                       # up at frame 3
        for o in S["flag"]["parts"]:
            for f, h in ((0, True), (3, False), (4, True)):
                e2f.key(o, "hide_render", f, h)
        for what, f in (("pin", 6), ("dial", 7)):
            key_out(S, what, f - 30, f)
            for o in S[what]["parts"]:
                for fr, h in ((0, True), (f, False), (f + 1, True)):
                    e2f.key(o, "hide_render", fr, h)
        return [("three_quarter", 0), ("three_quarter", 1), ("three_quarter", 2), ("flag", 3), ("turn", 4), ("antenna", 5), ("antenna", 6), ("antenna", 7)]
    if state == "CLOCK":
        key_clock(S, [(0, 1.0), (1, 0.4), (2, 1.05), (3, 1.0)])
        return [("window", 0), ("window", 1), ("cell", 2), ("wide", 3)]
    if state == "SIGNAL":
        return [("along", 0), ("side", 1)]
    if state == "OLD":
        key_tag(S, -80)
        for o in S["tag"]["parts"]:
            for f, h in ((0, True), (1, False), (2, True)):
                e2f.key(o, "hide_render", f, h)
        key_value(X, "strength", [(0, 0.0), (1, 0.0), (2, 0.45)])
        return [("three_quarter", 0), ("tag", 1), ("fading", 2)]
    return [("pair", 0)]


if __name__ == "__main__":
    import time
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ST = argv[argv.index("--state") + 1].upper() if "--state" in argv else "HERO"
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(HERE, "gpssat.blend")
    T0 = time.time()
    scene = e2f.reset(frames=10)
    e2f.cycles(scene, samples=48, threshold=0.03)
    R = build_gpssat(ST, scene)
    for v, f in _demo(scene, R, ST):
        camera(scene, ST, v, f)
    scene.frame_set(0)
    faces = sum(len(o.data.polygons) for o in scene.objects if o.type == "MESH")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print(f"SAVED {OUT} faces={faces} objects={len(scene.objects)} build={time.time() - T0:.1f}s")
