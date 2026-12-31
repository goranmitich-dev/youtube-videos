"""GPS Down (video 17, photoreal remake), chapter 2 "How GPS really works", part b: shots 19-25 (chapter-local frames
1073-2090; see seq.py). Seven scenes, one .blend each:
  b_wall     STATION, the control room's wall (track, predict, clock drift), then down to the upload table    shot 19 (one move)
  b_dial     BENCH, the 24-hour dial, one lamp per satellite                                                  shot 20
  b_sheets   SPACE, a sheet of paper drops out under every satellite; the camera drifts past the nearest      shot 21 (showpiece)
  b_threads  SPACE, threads run from every sheet down to one lit point in Colorado                            shot 22 (showpiece)
  b_time     SPACE, the satellite close up: a map pin peeks out, goes back, and a clock dial comes out        shot 23
  b_users    OUTDOORS, the cell tower with its clock, cabinet and GPS puck; three words on their beats        shot 24
  b_pin      TABLE, the map pin shrinks into the corner, the brass clock grows                                shot 25

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch02.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch02 --stills --scene b_wall --jobs 1

On-screen words are the timeline's `text` fields, set with hud.words. Shot 19's three words stand side by side in one row,
as in the approved 2D shot; shot 23's text is broken after its colon.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(2)
S = CH.shot
W = CH.W


# ============================================================================= helpers


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def mix_pose(p, q, t):
    """The pose a fraction t of the way from p to q."""
    out = {}
    for k in ("az", "dist", "height", "lens", "fstop"):
        out[k] = None if p.get(k) is None or q.get(k) is None else p[k] + (q[k] - p[k]) * t
    out["target"] = tuple(a + (b - a) * t for a, b in zip(p["target"], q["target"]))
    return out


def shot_path(scene, shot, pts, clip=(0.02, 200.0)):
    """One camera for one shot, eased through [(frame, pose), ...]."""
    p = pts[0][1]
    cam = seq.Cam(scene, f"cam_{shot.n}", lens=p.get("lens") or 35, fstop=p.get("fstop"), clip=clip)
    cam.cut(shot.a)
    cam.path(pts)
    return cam


# ============================================================================= b_wall: shot 19


def scene_wall(scene):
    import hud
    import opsroom as ops
    s = S(19)
    R = ops.build_opsroom("CONTROL")
    ctl = R["ctl"]
    f_track, f_orbit, f_clock, f_send, f_num = W("tracks", s.a), W("predicts", s.a), W("clock", s.a), W("sends", s.a), W("fresh", s.a)
    seq.val_keys(ctl, "page", [(s.a, 1.0)])
    seq.val_keys(ctl, "track", [(s.a, 0.10), (f_track - 14, 0.16), (f_orbit - 4, 1.0)])
    seq.val_keys(ctl, "predict", [(s.a, 0.0), (f_orbit - 2, 0.0), (f_orbit + 26, 1.0)])
    seq.val_keys(ctl, "drift", [(s.a, 0.0), (f_clock - 8, 0.0), (f_clock + 14, 1.0)])
    seq.val_keys(ctl, "rows", [(s.a, 0.0), (f_num - 10, 0.0), (f_num + 24, 1.0)], linear=True)
    seq.val_keys(ctl, "phase", [(s.a, 0.0), (s.b, 0.05 * s.frames / 30)], linear=True)
    hx, hy, hz = ops.HERO_AT
    p0 = pose((-0.25, 5.9, 3.02), 93, 9.3, -0.30, lens=32, fstop=8.0)
    p1 = pose((0.0, 5.9, 3.00), 90, 8.7, -0.30, lens=32, fstop=8.0)
    p2 = pose((hx, hy, hz + 0.035), 87, 1.06, 0.05, lens=40, fstop=8.0)
    p3 = pose((hx, hy, hz + 0.030), 89, 0.98, 0.04, lens=40, fstop=8.0)
    cam = shot_path(scene, s, [(s.a, p0), (f_clock + 2, p1), (f_num + 4, p2), (s.last, p3)])
    for body, show, x in zip(s.text.split(" · "), (f_track, f_orbit, f_send), (-0.50, 0.0, 0.50)):
        hud.words(cam, show, body, show, hide=s.b, cut=True, x=x, y=0.415, edge=0.05, follow=True, near=0.5)
    hud.check(scene)


# ============================================================================= b_dial: shot 20


def scene_dial(scene):
    import clocks
    import clocks_parts as cp
    import hud
    s = S(20)
    C = clocks.build_clocks("DIAL")
    cp.sweep_day(C["dial"], s.a + 4, s.last - 8)
    z = clocks.TOP
    cam = seq.shot_cam(scene, s, pose((0.0, -0.11, z + 0.180), 99, 1.10, 0.06, lens=45, fstop=5.6), pose((0.0, -0.11, z + 0.180), 86, 1.03, 0.07))
    hud.words(cam, s.a, s.text, s.a + 2, hide=s.b, cut=True, y=0.42, edge=0.05, follow=True)
    hud.check(scene)


# ============================================================================= b_sheets: shot 21 (showpiece)

def bring_forward(sheet, dx, dy):
    """Hang one sheet nearer to the camera (its own -Y) and a little to the side, so that the satellite's lower wing
    does not cover it."""
    for fc in seq.fcurves(sheet):
        if fc.data_path == "location" and fc.array_index < 2:
            for k in fc.keyframe_points:
                d = (dx, dy)[fc.array_index]
                k.co.y += d
                k.handle_left.y += d
                k.handle_right.y += d
            fc.update()


def in_frame(cam, frame, points, margin=0.05):
    """The keys of `points` {key: world point} that are inside the picture at `frame`."""
    m, lens = cam.view(frame)
    inv, k = m.inverted(), lens / seq.SENSOR_H
    out = []
    for i, p in points.items():
        q = inv @ p
        if q.z < 0 and abs(q.x / -q.z * k) < 0.889 - margin and abs(q.y / -q.z * k) < 0.5 - margin:
            out.append(i)
    return out


NEAR = 22                     # the satellite the camera starts beside


def scene_sheets(scene):
    import hud
    import orbit
    s = S(21)
    C = orbit.build_orbit("GPS", t0=s.a)
    f_it, f_read = W("It's", s.a), W("reading", s.a)
    p0 = orbit.sat_pose(C, NEAR, s.a, dist=15, x=-0.75, earth_x=0.62, y=0.26)
    p1 = orbit.sat_pose(C, NEAR, s.last, dist=24, x=-0.95, earth_x=0.30, y=0.20, rise=12)
    cam = seq.shot_cam(scene, s, p0, p1, clip=orbit.CLIP)
    orbit.papers(C, W("isn't", s.a), f_read, order=orbit.near_order(C, NEAR, s.a))
    orbit.face(C, cam)
    bring_forward(C["extras"]["papers"][NEAR], 0.45, -1.5)
    shown = in_frame(cam, s.last, {i: orbit.sat_at(C, i, s.last) for i in range(C["n"])})
    orbit.pings(C, [(f_read - 6, 0.0), (f_read + 8, 1.0), (s.last, 1.0)], which=shown)
    hud.words(cam, f_it, s.text, f_it, hide=s.b, cut=True, y=0.41, edge=0.05)
    hud.check(scene)


# ============================================================================= b_threads: shot 22 (showpiece)


def scene_threads(scene):
    import hud
    import orbit
    s = S(22)
    C = orbit.build_orbit("GPS", t0=s.a)
    orbit.papers(C, s.a - 60, s.a - 40)
    f1 = W("written", s.a) + 6
    orbit.threads(C, s.a + 1, f1, s.last)
    p0 = orbit.view_pose("GPS", "near")
    # it ends inside the ring of satellites (so none can pass in front of the lens), over the coast west of Colorado
    p1 = seq.look(tuple(orbit.EA.latlon(37, -124, 29)), tuple(C["site"] * 0.80), lens=35)
    cam = shot_path(scene, s, [(s.a, p0), (s.last, p1)], clip=orbit.CLIP)
    orbit.face(C, cam)
    hud.words(cam, s.a, s.text, W("script", s.a), hide=s.b, cut=True, y=0.41, edge=0.05, follow=True)
    hud.check(scene)


# ============================================================================= b_time: shot 23


def scene_time(scene):
    import gpssat
    import hud
    s = S(23)
    R = gpssat.build_gpssat("HERO", scene)
    sat = R["sat"]
    f_thing, f_carry, f_time = W("thing", s.a), W("carries", s.a), W("time", s.a)
    at = (1.55, -0.95, -2.35)
    gpssat.key_out(sat, "pin", s.a + 6, f_thing + 6, to=at)
    gpssat.key_out(sat, "pin", f_thing + 20, f_thing + 34, out=False, to=at)
    gpssat.key_out(sat, "dial", f_carry - 14, f_time + 2, to=at)
    gpssat.key_hands(sat, f_carry - 14, s.b, 608.0, 610.6)
    p0 = pose((0.35, 0.95, -1.60), 24, 9.8, 0.9, lens=35)
    p1 = pose((0.60, 0.95, -1.80), 38, 8.0, 0.4)
    cam = seq.shot_cam(scene, s, p0, p1, clip=gpssat.CLIP)
    head, tail = s.text.split(": ")
    hud.words(cam, s.a, [head + ":", tail], [s.a + 4, f_time], hide=s.b, cut=True, x=0.06, align="LEFT", y=0.045, cap=0.052, follow=True)
    hud.check(scene)


# ============================================================================= b_users: shot 24


def scene_users(scene):
    import hud
    import towers as TW
    s = S(24)
    T = TW.build_towers("ROW", scene)
    TW.tick(T, s.a, s.b, start=(10, 10, 12.0))
    TW.run_cable(T, s.a, s.b)
    p0 = pose((-1.5, -2.4, 4.9), 99, 12.6, -3.0, lens=25)
    p1 = pose((-2.4, -2.0, 5.2), 84, 15.6, -3.2, lens=25)
    cam = seq.shot_cam(scene, s, p0, p1, clip=TW.CLIP)
    parts = [s.text] + [b.text for b in s.beats]
    hud.words(cam, s.a, parts, [s.a + 2] + [b.f for b in s.beats], hide=s.b, cut=True, x=-0.82, align="LEFT", y=0.36, edge=0.05, gap=2.1, follow=True)
    hud.check(scene)


# ============================================================================= b_pin: shot 25


def scene_pin(scene):
    import hud
    import tablebits as tb
    s = S(25)
    d = tb.build_tablebits("PINCLOCK")
    tb.set_lamp(d["lamp_clock"], "green")
    a, b = W("what", s.a), W("nothing", s.a) + 6
    for f in range(a, b + 1, 2):
        tb.stage(d, -1 + 2 * smooth((f - a) / (b - a)), f)
    tb.set_lamp(d["lamp_pin"], "off", b - 20, fade=10)
    for f, k in ((s.a, 0.0), (s.b, 1.0)):
        tb.set_clock(d["clock"], hours=10.15 + k * s.frames / 30 / 3600, seconds=8 + k * s.frames / 30, frame=f)
    for o in (d["clock"]["second"], d["clock"]["minute"], d["clock"]["hour"]):
        seq.set_linear(o)
    cam = seq.shot_cam(scene, s, pose((0.0, -0.10, 0.150), 96, 1.16, 0.17, lens=50, fstop=2.8), pose((0.0, -0.10, 0.143), 88, 1.08, 0.12))
    hud.words(cam, s.a, s.text, W("GPS", s.a), hide=s.b, cut=True, y=0.40, ink=True, follow=True)
    hud.check(scene)


SCENES = [
    seq.Scene("b_wall", (19,), scene_wall, "STATION"),
    seq.Scene("b_dial", (20,), scene_dial, "BENCH"),
    seq.Scene("b_sheets", (21,), scene_sheets, "SPACE"),
    seq.Scene("b_threads", (22,), scene_threads, "SPACE"),
    seq.Scene("b_time", (23,), scene_time, "SPACE"),
    seq.Scene("b_users", (24,), scene_users, "OUTDOORS"),
    seq.Scene("b_pin", (25,), scene_pin, "TABLE"),
]

if __name__ == "__main__":
    seq.parts_main(2)
