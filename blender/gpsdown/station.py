"""GPS Down (video 17, photoreal remake), set STATION: the ground station in Colorado at dusk.

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/station.py -- out/gpsdown/r3d/sets/station/DUSK.blend --state DUSK
  bash blender/gpsdown/podrender.sh out/gpsdown/r3d/sets/station/DUSK.blend out/gpsdown/r3d/sets/station/DUSK 0,1,2,3,4,5 50 24

  import station as ST
  S = ST.build_station(state="DUSK", scene=None, **controls)     # builds into the current scene, sets the sky; no cameras
  seq.shot_cam(scene, shot, ST.view_pose("DUSK", "wide"), push=0.04, clip=ST.CLIP)      # always clip=ST.CLIP: mountains 14 km off
  cam = ST.camera(name, target, az, dist, height, lens, fstop)   # an e2f.Rig with that clip range

States are the SAME set; they only preset the controls: DUSK (nothing sent), BEAM (beam full), HELD (amber stub at the
feed), THREADS (all down). For anything that moves build DUSK and key it.
Views (every state): "wide" shot 1/26/176, words top left | "beam" low beside the dish, looking up the beam | "high" over
the site to the hills | "windows" close on the lit offices | "threads" shot 22, building and open sky | "dish" shot 177.

Whole moves (frames; they set every key they need, once each per scene):
  send(S, f0, f1=None, rise=20, speed=26, amber=0)   feed lights f0-8..f0, beam shoots up f0..f0+rise, packets ride up it at
                                                     speed m/s; from f1 it goes out (10 frames)
  hold_back(S, f0, f1, stub=3.2)                     the upload that is not sent: feed comes up amber, `stub` meters of beam
                                                     start, stop, sink back; all dark at f1. Allow 50 frames or more
  threads_down(S, f0, dur=40, f1=None, flow=0.35)    threads come down out of the sky, on the roof at f0 + dur
  aim(S, az, el, frame=None)                         turn the dish; the beam follows. Built at AIM = (-52, 47)
Controls: Value nodes of the shader node group "station_ctl", keyed with put(S, name, value, frame) or
ctl_keys(S, name, [(frame, value), ...], linear=False):
  feed 0..1 | beam 0..1 | front meters of beam out of the feed (1500 = all) | amber 0 cool white .. 1 amber (feed, beam,
  packets) | threads 0..1 | thread_front 0..1 | thread_flow phase (1 = one bead) | windows 0..1 | lamps 0..1 (lot, walls,
  dish floods, the far town) | stars 0..1
  "phase" (same calls): meters the packets have ridden; lives in the geometry nodes "station_packets".
S: "col", "scene", "state", "ctl" (the node group), "phase" (socket), "dish" {"root", "az", "el", "feed" (empty where the beam
  starts), "reflector", "bloom"}, "beam" [core, sheath], "packets", "threads", "roof" (x, y, z), "cars" [TP.car dicts],
  "afterglow" (the sun lamp for warm edges).

Places (meters, z = 0 the ground; the mountains and the sunset are toward +Y, the usual camera at -Y): dish at (17, 2),
  elevation axis z 8.7, 13 m across, top about z 17; office wing x -31..-12, y 6..20, roof 4.3, six windows; taller block
  x -12..-1.5, roof 6.7, entrance at x -8; threads end at ROOF (-20.5, 11, 7.4); lot x -37..1, y -20.5..-5; fence x -46..40,
  y -31..36, 2.4 high; drive x -34.5..-27.5 out to -Y; a white radome at (54, 58).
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
import station_parts as T  # noqa: E402
from station_parts import LP, P, TP, Y, e2f  # noqa: E402,F401

CLIP = (0.1, 40000.0)
DISH = (17.0, 2.0, 0.0)
AIM = (-52.0, 47.0)                               # azimuth (0 = +X, 90 = +Y), elevation of the dish as built
WING = (-31.0, -12.0, 6.0, 20.0, 4.3)             # the office wing: x0, x1, y front, y back, roof height
BLOCK = (-12.0, -1.5, 4.4, 21.0, 6.7)             # the taller equipment block with the entrance
WINDOWS = [-29.45 + 3.1 * i for i in range(6)]    # window centers in the wing's front wall
WIN_W, WIN_Z0, WIN_Z1 = 2.3, 1.0, 2.55
LIT = (1, 0, 1, 1, 2, 1)                          # 0 dark, 1 lit, 2 lit behind a lowered blind
ROOF = (-20.5, 11.0, 7.4)                         # where the threads end: the box on the wing's roof mast
LOT = (-37.0, 1.0, -20.5, -5.0)
FENCE = (-46.0, 40.0, -31.0, 36.0)
POLES = ((-38.3, -10.0, 1), (2.3, -7.0, -1))        # the lot's two light poles: x, y, which way the arm points
DRIVE = (-34.5, -27.5)

STATES = {
    "DUSK": {},
    "BEAM": {"feed": 1.0, "beam": 1.0, "front": 1500.0},
    "HELD": {"feed": 1.0, "beam": 1.0, "front": 3.2, "amber": 1.0},
    "THREADS": {"threads": 1.0},
}


def _look(name, cam, target, lens, fstop=None):
    """(name, target, az, dist, height, lens, fstop) from where the camera stands and what it looks at."""
    dx, dy = cam[0] - target[0], cam[1] - target[1]
    return (name, tuple(target), math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam[2] - target[2], lens, fstop)


_ALL = [
    _look("wide", (4.0, -51.0, 4.0), (-2.0, 4.0, 9.8), 25),
    _look("beam", (6.0, -13.0, 1.5), (17.2, 0.0, 11.0), 20),
    _look("high", (32.0, -84.0, 34.0), (-1.0, 40.0, 18.0), 27),
    _look("windows", (-22.6, -4.4, 1.75), (-20.2, 7.0, 2.65), 30),
    _look("threads", (-12.0, -47.0, 3.0), (-12.0, 8.0, 15.5), 22),
    _look("dish", (15.0, -21.0, 7.2), (18.6, 0.0, 11.6), 29),
]
VIEWS = {s: _ALL for s in STATES}


def view_pose(state="DUSK", name=None):
    """A view of the table as a seq.pose() dict."""
    v = next(x for x in VIEWS[state] if name in (None, x[0]))
    return {"target": v[1], "az": v[2], "dist": v[3], "height": v[4], "lens": v[5], "fstop": v[6]}


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = P.camera(name, target, az, dist, height, lens, fstop)
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    return rig


# ----------------------------------------------------------------------------- the controls


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    return [fc for la in ad.action.layers for st in la.strips for fc in (st.channelbag(ad.action_slot).fcurves if st.channelbag(ad.action_slot) else [])]


def _key(sock, pts, linear=False, step=False):
    for f, v in pts:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
    if linear or step:
        path, at = sock.path_from_id("default_value"), {round(f) for f, _ in pts}
        for fc in _fcurves(sock.id_data):
            if fc.data_path == path:
                for k in fc.keyframe_points:
                    if round(k.co[0]) in at:
                        k.interpolation = "CONSTANT" if step else "LINEAR"
                fc.update()


def _sock(S, name):
    return S["phase"] if name == "phase" else S["ctl"].nodes[name].outputs[0]


def put(S, name, value, frame=None):
    s = _sock(S, name)
    s.default_value = value
    if frame is not None:
        s.keyframe_insert("default_value", frame=frame)


def ctl_keys(S, name, pts, linear=False):
    _key(_sock(S, name), pts, linear, step=name == "amber" and len(pts) == 1)      # a lone amber key is a switch, not a drift


def aim(S, az, el, frame=None):
    """Turn the dish: az 0 = +X, 90 = +Y (the mountains), -90 = toward the usual camera; el above the horizon, 35 to 50
    (steeper, the counterweights cut into the turntable; flatter, the ribs near the gallery)."""
    a, e = S["dish"]["az"], S["dish"]["el"]
    a.rotation_euler = (0, 0, math.radians(az))
    e.rotation_euler = (0, -math.radians(el), 0)
    if frame is not None:
        a.keyframe_insert("rotation_euler", frame=frame)
        e.keyframe_insert("rotation_euler", frame=frame)


def send(S, f0, f1=None, rise=20, speed=26.0, amber=0.0):
    """The feed lights over 8 frames up to f0, the beam shoots up over `rise` frames, packets ride it at `speed` m/s.
    f1: the beam goes out over 10 frames from there."""
    end = (f1 if f1 is not None else f0 + 900) + 12
    ctl_keys(S, "amber", [(f0 - 9, amber)])
    ctl_keys(S, "feed", [(f0 - 8, 0.0), (f0, 1.0)] + ([(f1, 1.0), (f1 + 12, 0.0)] if f1 is not None else []))
    ctl_keys(S, "front", [(f0, 0.0), (f0 + rise * 0.5, 30.0), (f0 + rise, 1500.0)], linear=True)
    ctl_keys(S, "beam", [(f0 - 1, 0.0), (f0, 1.0)] + ([(f1, 1.0), (f1 + 10, 0.0)] if f1 is not None else []))
    ctl_keys(S, "phase", [(f0, 0.0), (end, speed * (end - f0) / 30.0)], linear=True)


def hold_back(S, f0, f1, stub=3.2):
    """The upload that is not sent: from f0 the feed comes up amber and `stub` meters of beam start out of it, stop,
    tremble and sink back; by f1 the beam is gone and the feed is dark. f1 - f0 of 50 or more reads best."""
    n = f1 - f0
    a, b = f0 + round(0.22 * n), f0 + round(0.62 * n)
    ctl_keys(S, "amber", [(f0 - 1, 1.0)])
    ctl_keys(S, "feed", [(f0 - 1, 0.0), (f0 + 8, 1.0), (b, 1.0), (f1, 0.0)])
    ctl_keys(S, "beam", [(f0, 0.0), (f0 + 3, 1.0), (b, 1.0), (f1 - round(0.1 * n), 0.0)])
    ctl_keys(S, "front", [(f0, 0.0), (a, stub), ((a + b) // 2, stub * 0.86), (b, stub), (f1 - round(0.1 * n), 0.0)])
    ctl_keys(S, "phase", [(f0, 0.0), (a, stub * 0.8), (f1, stub * 0.8 + 0.4)])


def threads_down(S, f0, dur=40, f1=None, flow=0.35):
    """The threads come down out of the sky from f0 and reach the roof by f0 + dur; small lights run down them at `flow`
    (beads per second passing a point). f1: they fade over 12 frames from there."""
    end = (f1 if f1 is not None else f0 + dur + 600) + 12
    ctl_keys(S, "threads", [(f0 - 1, 0.0), (f0 + 6, 1.0)] + ([(f1, 1.0), (f1 + 12, 0.0)] if f1 is not None else []))
    ctl_keys(S, "thread_front", [(f0 - 1, 0.0), (f0 + dur, 1.0)], linear=True)
    ctl_keys(S, "thread_flow", [(f0 - 1, 0.0), (end, flow * (end - f0) / 30.0)], linear=True)


# ----------------------------------------------------------------------------- the building


def _building(S, col):
    wall, metal = T.mat_wall(), T.add_air(P.mat_siding("block_cladding", (0.105, 0.125, 0.140), rib=9.0))
    trim = e2f.mat_plain("frame_dark", (0.030, 0.031, 0.034), rough=0.42, metallic=0.5)
    cap = P.mat_steel("coping", (0.30, 0.31, 0.32), rough=0.5, metallic=0.2, rust=0.10)
    roofm = e2f.mat_plain("roof_membrane", (0.21, 0.205, 0.195), rough=0.9)
    conc = Y.M("conc")
    mats = [wall, metal, trim, cap, roofm, conc]
    x0, x1, y0, y1, h = WING
    g = P.Geo()
    # the front wall, built round its six openings (0.30 thick), and the plain walls
    g.box(((x0 + x1) / 2, y0 + 0.15, WIN_Z0 / 2 - 0.1), (x1 - x0, 0.30, WIN_Z0 + 0.2), 0)
    g.box(((x0 + x1) / 2, y0 + 0.15, (WIN_Z1 + h) / 2), (x1 - x0, 0.30, h - WIN_Z1), 0)
    xs = [x0] + [q for c in WINDOWS for q in (c - WIN_W / 2, c + WIN_W / 2)] + [x1]
    for a, b in zip(xs[::2], xs[1::2]):
        g.box(((a + b) / 2, y0 + 0.15, (WIN_Z0 + WIN_Z1) / 2), (b - a, 0.30, WIN_Z1 - WIN_Z0), 0)
    g.box((x0 + 0.15, (y0 + y1) / 2 + 0.15, h / 2), (0.30, y1 - y0 - 0.30, h), 0)
    g.box(((x0 + x1) / 2, y1 - 0.15, h / 2), (x1 - x0 - 0.6, 0.30, h), 0)
    g.box(((x0 + x1) / 2, (y0 + y1) / 2, h - 0.42), (x1 - x0 - 0.6, y1 - y0 - 0.6, 0.10), 4)
    for (ax, ay, bx, by) in ((x0 - 0.05, y0 + 0.15, x1, y0 + 0.15), (x0 - 0.05, y1 - 0.15, x1, y1 - 0.15), (x0 + 0.15, y0, x0 + 0.15, y1)):
        g.beam((ax, ay, h + 0.03), (bx, by, h + 0.03), 0.42, 3, h=0.09)
    # sills, frames, mullions
    for c in WINDOWS:
        g.box((c, y0 - 0.03, WIN_Z0 - 0.035), (WIN_W + 0.16, 0.24, 0.07), 3)
        for sg in (-1, 1):
            g.box((c + sg * (WIN_W / 2 - 0.025), y0 + 0.17, (WIN_Z0 + WIN_Z1) / 2), (0.05, 0.10, WIN_Z1 - WIN_Z0), 2)
        for z in (WIN_Z0 + 0.025, WIN_Z1 - 0.025):
            g.box((c, y0 + 0.17, z), (WIN_W, 0.10, 0.05), 2)
        g.box((c + 0.38, y0 + 0.17, (WIN_Z0 + WIN_Z1) / 2), (0.045, 0.09, WIN_Z1 - WIN_Z0), 2)
    # the block: cladding on a concrete base, entrance recess on its front
    bx0, bx1, by0, by1, bh = BLOCK
    ex0, ex1, ez = -9.6, -6.6, 2.75
    for a, b in ((bx0, ex0), (ex1, bx1)):
        g.box(((a + b) / 2, by0 + 0.15, (0.45 + bh) / 2), (b - a, 0.30, bh - 0.45), 1)
        g.box(((a + b) / 2, by0 + 0.13, 0.2), (b - a, 0.34, 0.55), 5)
    g.box(((ex0 + ex1) / 2, by0 + 0.15, (ez + bh) / 2), (ex1 - ex0, 0.30, bh - ez), 1)
    for x in (bx0 + 0.15, bx1 - 0.15):
        g.box((x, (by0 + by1) / 2 + 0.15, bh / 2 + 0.22), (0.30, by1 - by0 - 0.3, bh - 0.45), 1)
        g.box((x, (by0 + by1) / 2 + 0.15, 0.2), (0.34, by1 - by0 - 0.3, 0.55), 5)
    g.box(((bx0 + bx1) / 2, by1 - 0.15, bh / 2), (bx1 - bx0 - 0.6, 0.3, bh), 1)
    g.box(((bx0 + bx1) / 2, (by0 + by1) / 2, bh - 0.42), (bx1 - bx0 - 0.6, by1 - by0 - 0.6, 0.10), 4)
    for (ax, ay, cx, cy) in ((bx0 - 0.06, by0 + 0.15, bx1 + 0.06, by0 + 0.15), (bx0 - 0.06, by1 - 0.15, bx1 + 0.06, by1 - 0.15), (bx0 + 0.15, by0, bx0 + 0.15, by1), (bx1 - 0.15, by0, bx1 - 0.15, by1)):
        g.beam((ax, ay, bh + 0.03), (cx, cy, bh + 0.03), 0.42, 3, h=0.10)
    # canopy, door frames, step
    g.box(((ex0 + ex1) / 2, by0 - 0.85, ez + 0.16), (4.2, 1.9, 0.22), 3)
    for x in (ex0 - 0.35, ex1 + 0.35):
        g.tube((x, by0 - 1.65, 0.0), (x, by0 - 1.65, ez + 0.06), 0.055, 2, 14)
    for x in (ex0 + 0.03, ex0 + 0.72, (ex0 + ex1) / 2, ex1 - 0.72, ex1 - 0.03):
        g.box((x, by0 + 0.16, ez / 2), (0.06, 0.10, ez), 2)
    for z in (0.05, 2.18, ez - 0.03):
        g.box(((ex0 + ex1) / 2, by0 + 0.16, z), (ex1 - ex0, 0.10, 0.07), 2)
    for x in (-0.13, 0.13):
        g.box(((ex0 + ex1) / 2 + x, by0 + 0.06, 1.08), (0.03, 0.04, 0.46), 3)
    # louvers and a service door on the block's front, right of the entrance; a downpipe between the two volumes
    for k in range(9):
        g.box((-3.7, by0 - 0.01, 3.9 + 0.17 * k), (2.6, 0.06, 0.10), 2)
    g.box((-3.7, by0 - 0.005, 4.58), (2.8, 0.03, 1.75), 2)
    g.box((-3.7, by0 - 0.02, 1.08), (1.02, 0.05, 2.1), 3)
    g.box((-3.34, by0 - 0.06, 1.05), (0.05, 0.06, 0.18), 2)
    g.pipe([(x1 - 0.35, y0 - 0.09, h - 0.15), (x1 - 0.35, y0 - 0.09, 0.12)], 0.055, 3, 10)
    o = g.finish("building", col, mats)
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments, m.limit_method = 0.008, 1, "ANGLE"
    # roof plant: two air handlers, fans, a pipe run, a mast with the box where the threads end
    galv, dark = Y.M("galv"), trim
    r = P.Geo()
    rz = h - 0.37
    for x, y, w, d, t in ((-27.0, 13.5, 3.2, 2.0, 1.7), (-15.6, 15.0, 2.4, 1.8, 1.5)):
        r.box((x, y, rz + 0.12), (w * 0.9, d * 0.9, 0.24), 1)
        r.box((x, y, rz + 0.24 + t / 2), (w, d, t), 0)
        for k in range(8):
            r.box((x - w * 0.24, y - d / 2 - 0.012, rz + 0.5 + k * (t - 0.5) / 8), (w * 0.42, 0.03, 0.055), 1)
        r.box((x + w * 0.27, y - d / 2 - 0.012, rz + 0.24 + t / 2), (w * 0.38, 0.025, t * 0.84), 2)
        r.tube((x, y, rz + 0.24 + t), (x, y, rz + 0.42 + t), 0.55, 1, 28)
    for x, y in ((-8.4, 9.0), (-4.8, 9.0), (-8.4, 14.5), (-4.8, 14.5)):
        r.box((x, y, BLOCK[4] + 0.45), (2.3, 2.3, 1.7), 0)
        r.tube((x, y, BLOCK[4] + 1.30), (x, y, BLOCK[4] + 1.50), 0.92, 1, 32)
        for k in range(7):
            r.box((x, y - 1.16, BLOCK[4] - 0.10 + 0.2 * k), (2.0, 0.03, 0.06), 1)
    r.pipe([(-25.3, 13.0, rz + 0.5), (-22.0, 13.0, rz + 0.5), (-22.0, 16.0, rz + 0.5), (-12.6, 16.0, rz + 0.5)], 0.11, 0, 12)
    rx, ry, rzz = ROOF
    r.tube((rx, ry, rz), (rx, ry, rzz - 0.2), 0.055, 0, 12)
    for a in (0.5, 2.6, 4.7):
        r.beam((rx, ry, rzz - 1.0), (rx + 1.3 * math.cos(a), ry + 1.3 * math.sin(a), rz), 0.035, 0)
    r.box((rx, ry, rzz - 0.12), (0.46, 0.36, 0.44), 2)
    r.tube((rx, ry, rzz + 0.10), (rx, ry, rzz + 0.24), 0.13, 1, 16)
    for x, y, t in ((-30.0, 18.0, 4.2), (-12.8, 18.4, 3.4)):
        r.tube((x, y, rz), (x, y, rz + t), 0.030, 0, 8, r2=0.012)
    ro = r.finish("roof_plant", col, [Y.M("gray_paint"), dark, cap, galv], smooth=True)
    ro.modifiers.new("Bevel", "BEVEL").width = 0.012
    # glass
    pane = T.mat_pane()
    g = P.Geo()
    for c in WINDOWS:
        g.quad((c - WIN_W / 2, y0 + 0.17, WIN_Z0), (c + WIN_W / 2, y0 + 0.17, WIN_Z0), (c + WIN_W / 2, y0 + 0.17, WIN_Z1), (c - WIN_W / 2, y0 + 0.17, WIN_Z1))
    g.quad((ex0, by0 + 0.16, 0.05), (ex1, by0 + 0.16, 0.05), (ex1, by0 + 0.16, ez), (ex0, by0 + 0.16, ez))
    g.finish("glass", col, [pane], recalc=False)
    _rooms(col, (ex0, ex1, by0, ez))


def _rooms(col, entry):
    """What is seen through the windows: small offices with desks, monitors and empty chairs, ceiling lights, blinds."""
    x0, x1, y0, _, _ = WING
    paint = e2f.mat_plain("room_paint", (0.46, 0.43, 0.38), rough=0.9)
    floor = e2f.mat_plain("room_carpet", (0.075, 0.085, 0.10), rough=0.95)
    ceil = e2f.mat_plain("room_ceiling", (0.55, 0.54, 0.51), rough=0.9)
    desk = e2f.mat_plain("room_desk", (0.26, 0.17, 0.095), rough=0.45)
    dark = e2f.mat_plain("room_black", (0.020, 0.021, 0.023), rough=0.5)
    cloth = e2f.mat_plain("room_chair", (0.050, 0.070, 0.095), rough=0.9)
    shelf = e2f.mat_plain("room_shelf", (0.30, 0.30, 0.29), rough=0.5)
    paper = e2f.mat_plain("room_paper", (0.55, 0.53, 0.47), rough=0.8)
    blind = e2f.mat_plain("blind", (0.47, 0.44, 0.38), rough=0.7)
    panel = T.mat_lit("ceiling_panel", (1.0, 0.76, 0.47), 17.0, "windows", light=True)
    scr = T.mat_lit("room_screen", (0.22, 0.46, 0.62), 0.55, "windows")
    bar = T.mat_lit("room_screen_bar", (0.45, 1.0, 0.62), 1.5, "windows")
    back = T.mat_lit("blind_lit", (1.0, 0.66, 0.34), 0.42, "windows", base=0.45)
    M = [paint, floor, ceil, desk, dark, cloth, shelf, paper, blind, panel, scr, bar, back]
    PA, FL, CE, DE, DK, CL, SH, PP, BL, LI, SC, BA, LB = range(13)
    g = P.Geo()
    yb, z1 = y0 + 5.3, 2.92
    rng = random.Random(8)
    g.quad((x0 + 0.3, y0 + 0.3, 0.02), (x1, y0 + 0.3, 0.02), (x1, yb, 0.02), (x0 + 0.3, yb, 0.02), FL)
    g.quad((x0 + 0.3, y0 + 0.3, z1), (x1, y0 + 0.3, z1), (x1, yb, z1), (x0 + 0.3, yb, z1), CE)
    g.quad((x0 + 0.3, yb, 0), (x1, yb, 0), (x1, yb, z1), (x0 + 0.3, yb, z1), PA)
    # a wall wherever a dark room meets a lit one
    for i in range(7):
        x = x0 + 0.32 if i == 0 else x1 - 0.02 if i == 6 else WINDOWS[i] - 1.55
        if i in (0, 6) or bool(LIT[i]) != bool(LIT[i - 1]):
            g.box((x, (y0 + 0.3 + yb) / 2, z1 / 2), (0.10, yb - y0 - 0.3, z1), PA)
    for i, c in enumerate(WINDOWS):
        k = LIT[i]
        if k:
            for y in (y0 + 1.5, y0 + 3.7):
                g.box((c, y, z1 - 0.012), (1.2, 0.60, 0.02), LI)
        # a desk along the back wall with two screens; a chair, empty, turned a little
        g.box((c, yb - 0.45, 0.735), (2.3, 0.80, 0.045), DE)
        for sg in (-1, 1):
            g.box((c + sg * 1.08, yb - 0.45, 0.36), (0.05, 0.72, 0.71), SH)
        for j, dx in enumerate((-0.52, 0.22)):
            g.box((c + dx, yb - 0.34, 1.13), (0.68, 0.035, 0.42), DK)
            g.box((c + dx, yb - 0.30, 0.86), (0.06, 0.05, 0.24), DK)
            g.box((c + dx, yb - 0.33, 0.765), (0.24, 0.18, 0.015), DK)
            if k:
                g.box((c + dx, yb - 0.361, 1.13), (0.64, 0.006, 0.38), SC)
                for q in range(5):
                    w = rng.uniform(0.12, 0.46)
                    g.box((c + dx - 0.28 + w / 2, yb - 0.366, 1.27 - 0.07 * q), (w, 0.004, 0.020), BA)
        g.box((c - 0.15, yb - 0.68, 0.775), (0.44, 0.15, 0.02), DK)
        g.box((c + 0.86, yb - 0.55, 0.775), (0.22, 0.30, rng.uniform(0.02, 0.09)), PP)
        cx, cy, t = c + rng.uniform(-0.4, 0.4), yb - 1.25, rng.uniform(-0.5, 0.5)
        g.box((cx, cy, 0.48), (0.50, 0.48, 0.09), CL, t)
        g.box((cx - 0.25 * math.sin(-t), cy - 0.25 * math.cos(t), 0.86), (0.46, 0.07, 0.62), CL, t)
        g.tube((cx, cy, 0.10), (cx, cy, 0.44), 0.03, DK, 8)
        for q in range(5):
            a = t + 2 * math.pi * q / 5
            g.beam((cx, cy, 0.10), (cx + 0.29 * math.cos(a), cy + 0.29 * math.sin(a), 0.06), 0.04, DK)
        # wall: a shelf of binders, a plain chart sheet
        g.box((c - 0.75, yb - 0.14, 1.80), (1.0, 0.26, 0.03), SH)
        x = c - 1.2
        while x < c - 0.32:
            w = rng.uniform(0.035, 0.075)
            g.box((x + w / 2, yb - 0.14, 1.96), (w * 0.92, 0.20, 0.29), rng.choice((PP, CL, DK, SH, DE)))
            x += w
        g.box((c + 0.68, yb - 0.012, 1.93), (0.85, 0.02, 0.60), PP)
        for q in range(4):
            g.box((c + 0.68 - 0.1 * (q % 2), yb - 0.024, 2.10 - 0.11 * q), (0.55, 0.004, 0.018), DK)
        # on the sill
        if i in (0, 3):
            g.tube((c - 0.72, y0 + 0.42, WIN_Z0 - 0.02), (c - 0.72, y0 + 0.42, WIN_Z0 + 0.15), 0.06, DE, 14, r2=0.08)
            for q in range(16):
                a, e = rng.uniform(0, 6.28), rng.uniform(0.5, 1.4)
                g.beam((c - 0.72, y0 + 0.42, WIN_Z0 + 0.14), (c - 0.72 + 0.24 * math.cos(a) * math.cos(e), y0 + 0.42 + 0.12 * math.sin(a), WIN_Z0 + 0.14 + 0.32 * math.sin(e)), 0.018, FL, h=0.004)
        # blinds: slats, pulled up part of the way, or shut and glowing
        down = {0: 0.34, 1: (0.20, 0.46, 0.30, 0.16, 0, 0.38)[i], 2: 1.0}[k]
        n = int(down * (WIN_Z1 - WIN_Z0) / 0.05)
        for q in range(n):
            g.box((c, y0 + 0.36, WIN_Z1 - 0.03 - 0.05 * q), (WIN_W - 0.08, 0.022 if k != 2 else 0.012, 0.030 if k != 2 else 0.043), LB if k == 2 else BL)
        g.box((c, y0 + 0.36, WIN_Z1 - 0.03 - 0.05 * n), (WIN_W - 0.06, 0.035, 0.03), BL)
    # the lobby behind the glass doors
    ex0, ex1, by0, ez = entry
    a, b, d = ex0 - 0.6, ex1 + 0.6, by0 + 4.2
    g.quad((a, by0 + 0.3, 0.02), (b, by0 + 0.3, 0.02), (b, d, 0.02), (a, d, 0.02), FL)
    g.quad((a, by0 + 0.3, 2.9), (b, by0 + 0.3, 2.9), (b, d, 2.9), (a, d, 2.9), CE)
    g.quad((a, d, 0), (b, d, 0), (b, d, 2.9), (a, d, 2.9), PA)
    for x in (a, b):
        g.quad((x, by0 + 0.3, 0), (x, d, 0), (x, d, 2.9), (x, by0 + 0.3, 2.9), PA)
    g.box(((a + b) / 2, by0 + 2.0, 2.885), (1.8, 0.6, 0.02), LI)
    g.box((a + 1.5, d - 0.9, 0.55), (1.7, 0.6, 1.1), DE)
    g.box((b - 0.85, d - 0.04, 1.05), (0.95, 0.06, 2.1), SH)
    g.finish("rooms", col, M, recalc=False)


# ----------------------------------------------------------------------------- the site


def _site(S, col):
    lx0, lx1, ly0, ly1 = LOT
    asp, conc = T.mat_asphalt(), Y.M("conc")
    paint = e2f.mat_plain("stall_paint", (0.46, 0.45, 0.42), rough=0.8)
    g = P.Geo()
    g.quad((lx0, ly0, 0.02), (lx1, ly0, 0.02), (lx1, ly1, 0.02), (lx0, ly1, 0.02), 0)
    g.quad((DRIVE[0], -420, 0.02), (DRIVE[1], -420, 0.02), (DRIVE[1], ly0, 0.02), (DRIVE[0], ly0, 0.02), 0)
    g.finish("lot", col, [asp], recalc=False)
    g = P.Geo()
    for i in range(13):
        x = lx0 + 1.6 + 2.85 * i
        g.quad((x - 0.05, ly1 - 5.3, 0.030), (x + 0.05, ly1 - 5.3, 0.030), (x + 0.05, ly1 - 0.35, 0.030), (x - 0.05, ly1 - 0.35, 0.030))
    g.finish("stall_lines", col, [paint], recalc=False)
    g = P.Geo()                                                          # curbs, the walk, wheel stops, light bases
    g.box(((lx0 + lx1) / 2, ly1 + 0.08, 0.05), (lx1 - lx0 + 0.3, 0.16, 0.26), 0)
    g.box((lx1 + 0.08, (ly0 + ly1) / 2, 0.05), (0.16, ly1 - ly0, 0.26), 0)
    g.box((lx0 - 0.08, (ly0 + ly1) / 2, 0.05), (0.16, ly1 - ly0, 0.26), 0)
    g.box(((DRIVE[1] + lx1) / 2, ly0 - 0.08, 0.05), (lx1 - DRIVE[1], 0.16, 0.26), 0)
    n = 21
    for i in range(n):
        g.box((lx0 + 1.0 + 1.78 * i, ly1 + 0.98, 0.03), (1.75, 1.6, 0.20), 0)
    for i in range(6):
        g.box((-8.1, ly1 + 1.80 + 0.85 + 1.22 * i, 0.03), (2.6, 1.19, 0.20), 0)
    g.box((-8.1, 3.55, 0.05), (4.4, 1.7, 0.20), 0)
    for i in range(12):
        g.box((lx0 + 1.6 + 2.85 * (i + 0.5), ly1 - 0.62, 0.09), (1.8, 0.16, 0.13), 0)
    for x, y, _ in POLES:
        g.tube((x, y, -0.1), (x, y, 0.65), 0.28, 0, 24)
    o = g.finish("curbs", col, [conc])
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments = 0.02, 2
    # gravel round the dish, with its duct bank to the building
    gm = Y.mat_gravel("site_gravel")
    g = P.Geo()
    c = [(DISH[0] + 9.4 * math.cos(2 * math.pi * k / 72), DISH[1] + 9.4 * math.sin(2 * math.pi * k / 72), 0.040) for k in range(72)]
    g.add(c, [tuple(range(72))], 0)
    g.quad((-1.4, -1.2, 0.018), (8.4, -1.2, 0.018), (8.4, 2.4, 0.018), (-1.4, 2.4, 0.018))
    g.finish("gravel", col, [gm], recalc=False)
    # light poles
    warm = T.mat_lit("lamp_face", (1.0, 0.74, 0.44), 14.0, "lamps")
    galv = Y.M("galv")
    g = P.Geo()
    for x, y, d in POLES:
        g.tube((x, y, 0.6), (x, y, 7.4), 0.085, 0, 14, r2=0.06)
        g.beam((x, y, 7.3), (x + 1.9 * d, y, 7.45), 0.06, 0)
        g.box((x + 2.1 * d, y, 7.47), (0.72, 0.34, 0.09), 1)
        g.box((x + 2.1 * d, y, 7.42), (0.62, 0.28, 0.02), 2)
        T.lamp(col, "lot_lamp", "SPOT", (x + 2.1 * d, y, 7.35), 900.0, (1.0, 0.74, 0.46), "lamps", aim=(x + 7.0 * d, y - 1.5, 0), radius=0.25, angle=135)
    # wall packs, the canopy's soffit light, one lamp at the pedestal door, floods on the dish
    for x, y, z in ((-31.0 + 0.9, WING[2], 3.45), (-12.9, WING[2], 3.45), (-3.7, BLOCK[2], 2.75)):
        g.box((x, y - 0.10, z), (0.34, 0.20, 0.20), 1)
        g.box((x, y - 0.12, z - 0.11), (0.28, 0.14, 0.02), 2)
        T.lamp(col, "wall_pack", "SPOT", (x, y - 0.24, z - 0.14), 42.0, (1.0, 0.72, 0.42), "lamps", aim=(x, y - 0.75, 0), radius=0.10, angle=150)
    g.box((-8.1, BLOCK[2] - 0.85, 2.795), (1.6, 0.30, 0.02), 2)
    T.lamp(col, "canopy_light", "SPOT", (-8.1, BLOCK[2] - 0.85, 2.75), 60.0, (1.0, 0.76, 0.48), "lamps", aim=(-8.1, BLOCK[2] - 1.0, 0), radius=0.3, angle=150)
    dx, dy, _ = DISH
    g.box((dx, dy - 2.12, 3.18), (0.30, 0.22, 0.16), 1)
    g.box((dx, dy - 2.16, 3.09), (0.24, 0.16, 0.02), 2)
    T.lamp(col, "door_light", "SPOT", (dx, dy - 2.26, 3.05), 46.0, (1.0, 0.74, 0.44), "lamps", aim=(dx, dy - 2.7, 0), radius=0.08, angle=150)
    for x, y in ((dx - 7.6, dy - 7.0), (dx + 8.0, dy - 5.6)):
        d = (Vector((dx, dy, 8.0)) - Vector((x, y, 0.5))).normalized()
        g.box((x, y, 0.12), (0.5, 0.5, 0.24), 1)
        p = Vector((x, y, 0.52))
        g.beam(p - d * 0.12, p + d * 0.12, 0.42, 1, h=0.34)
        g.beam(p + d * 0.12, p + d * 0.13, 0.36, 2, h=0.28)
        T.lamp(col, "dish_flood", "SPOT", tuple(p + d * 0.3), 2600.0, (1.0, 0.84, 0.66), "lamps", aim=(dx, dy, 9.0), radius=0.2, angle=75)
    g.finish("lamps", col, [galv, Y.M("gray_paint"), warm])
    # cars, all empty, nose to the building
    S["cars"] = [TP.car(col, f"car_{i}", c, (lx0 + 1.6 + 2.85 * (k + 0.5) + e, ly1 - 3.15, 0.02), math.radians(90 + t), kind) for i, (k, c, kind, e, t) in enumerate(
        ((1, (0.105, 0.115, 0.125), 2, 0.05, 1.0), (2, (0.33, 0.34, 0.345), 0, -0.1, -1.5), (5, (0.10, 0.018, 0.016), 1, 0.08, 1.2), (6, (0.030, 0.048, 0.085), 0, 0.0, -0.6), (9, (0.42, 0.41, 0.38), 1, 0.1, 0.8)))]


def _fence(col):
    """Chain link with three strands on arms, and a rolling gate standing open at the drive."""
    x0, x1, y0, y1 = FENCE
    H = 2.4
    g, fe = P.Geo(), P.Geo()
    up = lambda z: Vector((0, 0, z))

    def run(a, b, out):
        a, b, o = Vector((*a, 0)), Vector((*b, 0)), Vector((*out, 0))
        n = max(1, int(round((b - a).length / 3.0)))
        for i in range(n + 1):
            p = a.lerp(b, i / n)
            g.tube(p, p + up(H + 0.03), 0.05 if i in (0, n) else 0.032, 0, 10)
            g.beam(p + up(H), p + up(H + 0.36) + o * 0.30, 0.03, 0)
        g.tube(a + up(H), b + up(H), 0.022, 0, 8)
        g.tube(a + up(0.13), b + up(0.13), 0.008, 0, 5)
        for t in (0.35, 0.68, 1.0):
            g.tube(a + up(H + 0.36 * t) + o * 0.30 * t, b + up(H + 0.36 * t) + o * 0.30 * t, 0.007, 0, 5)
        fe.quad(a + up(0.06), b + up(0.06), b + up(H), a + up(H))

    d0, d1 = DRIVE[0] - 0.6, DRIVE[1] + 0.6
    run((x0, y0), (d0, y0), (0, -1))
    run((d1, y0), (x1, y0), (0, -1))
    run((x1, y0), (x1, y1), (1, 0))
    run((x1, y1), (x0, y1), (0, 1))
    run((x0, y1), (x0, y0), (-1, 0))
    a, b = Vector((d1 + 0.2, y0 + 0.22, 0)), Vector((d1 + 8.4, y0 + 0.22, 0))      # the gate, rolled back
    for q in range(5):
        p = a.lerp(b, q / 4)
        g.tube(p + up(0.12), p + up(2.25), 0.030, 0, 10)
    for z in (0.12, 1.2, 2.25):
        g.tube(a + up(z), b + up(z), 0.030, 0, 10)
    fe.quad(a + up(0.12), b + up(0.12), b + up(2.25), a + up(2.25))
    g.finish("fence", col, [Y.M("galv")], smooth=True)
    f = fe.finish("fence_mesh", col, [Y.mat_mesh()], recalc=False)
    f.visible_shadow = False


def _radome(col):
    """A second, smaller antenna under a white ball, off behind the site."""
    import bmesh
    mat, nd, bsdf = e2f.material("radome", Roughness=0.5, **{"Base Color": e2f.rgba(0.60, 0.61, 0.61)})
    T.add_air(mat)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=5.2)
    for v in bm.verts:
        v.co.z += 4.2
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 1.6), plane_no=(0, 0, -1), clear_outer=True)
    me = bpy.data.meshes.new("radome")
    bm.to_mesh(me)
    ed = P.Geo()
    for e in bm.edges:
        ed.beam(e.verts[0].co, e.verts[1].co, 0.05, 0)
    ed.tube((0, 0, -0.2), (0, 0, 1.65), 4.55, 1, 48)
    bm.free()
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new("radome", me), col)
    o.location = (54, 58, 0)
    s = ed.finish("radome_seams", col, [e2f.mat_plain("radome_seam", (0.33, 0.34, 0.35), rough=0.6), Y.M("conc")])
    s.parent = o


# ----------------------------------------------------------------------------- the build


def build_station(state="DUSK", scene=None, **start):
    """Builds the set into the current scene, with its sky; no cameras. start: any control's value (windows=0 ...)."""
    scene = scene or bpy.context.scene
    col = e2f.collection("station")
    S = {"col": col, "scene": scene, "state": state}
    S["ctl"] = T.controls(**{**STATES[state], **start})
    scene.cycles.transparent_max_bounces = 20
    T.dusk(scene)
    T.land(col)

    def keep_out(x, y):
        import numpy as np
        box = lambda a, b, c, d, m=0.0: (x > a - m) & (x < b + m) & (y > c - m) & (y < d + m)
        w = 0.25 * np.sin(x * 1.7) + 0.2 * np.sin(y * 2.3)
        return (box(*LOT, 0.35) | box(DRIVE[0], DRIVE[1], -500, LOT[2] + 1, 0.3) | box(LOT[0], LOT[1], LOT[3] - 1, LOT[3] + 2.0, 0.1) | box(-9.6, -6.6, -5, 5) | box(-10.6, -5.6, 2.4, 5)
                | box(WING[0], WING[1], WING[2], WING[3], 0.2) | box(BLOCK[0], BLOCK[1], BLOCK[2], BLOCK[3], 0.2) | (np.hypot(x - DISH[0], y - DISH[1]) < 9.3 + w) | box(-1.5, 8.5, -1.1, 2.3))

    T.plants(col, keep_out)
    _site(S, col)
    _fence(col)
    _building(S, col)
    _radome(col)
    S["dish"] = T.dish(col, DISH)
    core, sheath, packets, S["phase"] = T.beam(col, S["dish"]["feed"])
    S["beam"], S["packets"] = [core, sheath], packets
    S["threads"] = T.threads(col, ROOF)
    S["roof"] = ROOF
    aim(S, *AIM)
    # the last light from where the sun went down, for edges
    from spacekit import sunlight
    S["afterglow"] = sunlight(col, (T.SUNSET.x, T.SUNSET.y, 0.14), strength=0.55, color=(1.0, 0.50, 0.24), angle=28, name="afterglow")
    return S


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "station.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "DUSK"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_station(STATE, scene)
    for i, (name, *v) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", *v), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, [v[0] for v in views], "build %.0f s" % (time.time() - t0), "faces", sum(len(m.polygons) for m in bpy.data.meshes))
