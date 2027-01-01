"""GPS Down, chapter 4 "Day 1: GPS is switched off", part a: shots 48-56, chapter frames 0-1244 (chapter-local).

Eight scenes, one .blend each:
  a_chart   BENCH     the chart recorder; the lamps come up under the big day bar, the pen crosses the limit      shot 48
  a_phone   TABLE     the phone: the blue dot slides off the road, across the river                               shot 49
  a_three   BENCH     three receivers: one ignores GPS, one goes on counting a wrong position, one locks up       shot 50
  a_wall    BENCH     the wall of 60 receivers: 24 freeze, then get their hand-reset mark                         shot 51
  a_alert   STATION   the control room in amber, a phone blinking on every desk                                   shot 52
  a_flag    SPACE     the satellite close up; the red flag clicks up, its signal dies away (showpiece)            shot 53
  a_flags   SPACE     one camera: from beside one satellite out to the whole constellation while flags go up
                      around the rings and every satellite goes dark (showpiece)                                  shots 54, 55
  a_fork    OUTDOORS  the fork in the road; the blank sign gets a green check                                     shot 56

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch04.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch04 --stills --scene a_flags --jobs 1

On-screen words are the timeline's strings (hud.words); the day bar is on shot 48 only, as the storyboard says. Shot
48's "SCENARIO", "DAY 1" and "TUESDAY MORNING" are the day bar itself. Added here, not in the sets: the receivers'
counting positions (ticking), the green check (check_mark).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(4)
S, W = CH.shot, CH.W


# ============================================================================= a_chart: shot 48


def scene_a_chart(scene):
    import hud
    import racks
    import racks_parts as rp
    s = S(48)
    R = racks.build_racks("CHART")
    past = W("past", s.a)
    # the pen is on its way when the shot opens, crosses the dashed limit on "past" and keeps going
    rp.chart_key(R["chart"], [(s.a, 0.40), (past, rp.CROSS), (s.last, 0.93)])
    racks.key_dim(R, [(s.a, 0.16), (s.a + 26, 0.16), (s.a + 52, 1.0)])         # dark under the big day bar, then morning
    cam = seq.Cam(scene, "cam_48", lens=42, fstop=4.0)
    cam.cut(s.a)
    p = pose((0.02, -0.02, 1.31), 98, 2.78, 0.28, lens=42, fstop=4.0)
    cam.drift(s.a, s.last, p, nudge(p, push=0.12, orbit=-10))
    tag, day, date, line = s.text.split(" · ")
    hud.daybar(cam, scene, s.a, s.b, 1, line=f"{day} · {date}", tag=tag, big=True, edge=0.05)
    hud.words(cam, past, [line], past, hide=s.b, cut=True, y=0.325, edge=0.05)
    hud.check(scene)


# ============================================================================= a_phone: shot 49


def scene_a_phone(scene):
    import e2f
    import hud
    import phone
    import table
    s = S(49)
    table.build_table(**phone.ROOM)
    seq.fix_path()
    col = e2f.collection("phone")
    Q = phone.phone(col, pose="flat", yaw=-6.0)
    phone.coffee(col)
    phone.set_screen(Q, 1.0)
    phone.set_drift(Q, 0.0, s.a + 3)
    phone.set_drift(Q, 1.0, s.a + 31)
    phone.set_ghost(Q, 0.0, s.a + 5)                  # the dashed ring stays where the phone really is
    phone.set_ghost(Q, 1.0, s.a + 12)
    p = pose((-0.030, -0.228, 0.006), 100, 0.17, 0.36, lens=50, fstop=8.0)
    cam = seq.shot_cam(scene, s, p, push=0.09, orbit=-3)
    for t in hud.words(cam, s.a, s.text, s.a + 2, hide=s.b, cut=True, ink=True, cap=0.062, x=-0.80, y=0.20, align="LEFT"):
        t.data.materials[0] = seq.flat_mat("a_phone_ink", hud.INK, 1.0)      # hud.words leaves a first line without a tag white
    hud.check(scene)


# ============================================================================= a_three: shot 50


def ticking(recv, f0, f1, step, d_lat, d_lon, end=None):
    """The receiver's position goes on changing: its two lines of digits are swapped every `step` frames from f0 to f1.
    The last pair is the page's own (so the frozen page can take over from it) and stays until `end`."""
    import e2f
    status, lat, lon, bars = recv["pages"]["position"]
    recv["pages"]["position"] = [status, bars]
    n = (f1 - f0) // step
    for o, d in ((lat, d_lat), (lon, d_lon)):
        num, side = o.data.body.split()
        for k in range(n + 1):
            c = o.copy()
            c.data = o.data.copy()
            c.data.body = f"{float(num) - d * (n - k):.4f} {side}"
            for cc in o.users_collection:
                cc.objects.link(c)
            e2f.visible(c, None if k == 0 else f1 - step * (n - k), f1 - step * (n - k - 1) if k < n else end)
        o.hide_render = o.hide_viewport = True


def scene_a_three(scene):
    import hud
    import racks
    import racks_parts as rp
    s = S(50)
    b1, b2 = s.beats
    notice, lock = W("notice", s.a), W("lock", b2.f)
    R = racks.build_racks("BENCH3")
    r0, r1, r2 = R["recv"]
    ticking(r0, s.a, notice, 7, 0.0011, 0.0014, end=notice)
    ticking(r1, s.a, s.b + 3, 7, 0.0011, 0.0014)
    ticking(r2, s.a, lock, 7, 0.0011, 0.0014, end=lock)
    rp.show_page(r0, [(s.a, "position"), (notice, "ignored")])
    rp.show_page(r1, [(s.a, "position")])
    rp.show_page(r2, [(s.a, "position"), (lock, "frozen")])
    cam = seq.Cam(scene, "cam_50", lens=42, fstop=4.0)
    cam.cut(s.a)
    p0 = pose((-0.02, -0.20, 1.075), 85, 1.56, 0.19, lens=42, fstop=4.0)
    p1 = pose((-0.015, -0.20, 1.075), 94, 1.44, 0.15, lens=42, fstop=4.0)
    cam.drift(s.a, s.last, p0, p1)
    for x, body, f in ((-0.41, s.text, notice), (0.0, b1.text, b1.f + 4), (0.415, b2.text, lock)):
        above(cam, s, body, f, (x, -0.10, 1.225))
    hud.check(scene)


def above(cam, s, body, f, at, cap=0.045):
    """Words that stand over a thing in the set: they keep over it while the camera drifts, facing the camera."""
    import e2f
    import hud
    from mathutils import Vector
    t = hud.words(cam, f, [body], f, hide=s.b, cut=True, edge=0.05, cap=cap, follow=False, name=f"over_{f}")[0]
    root = t.parent
    m, lens = cam.view((f + s.last) // 2)
    depth = -(m.inverted() @ Vector(at)).z
    root.location, root.rotation_euler = at, m.to_euler()
    root.scale = (depth * seq.SENSOR_H / lens,) * 3
    t.location = (0, -cap / 2, 0)
    return t


# ============================================================================= a_wall: shot 51


def scene_a_wall(scene):
    import hud
    import racks
    import racks_parts as rp
    s = S(51)
    R = racks.build_racks("WALL")
    w = R["wall"]
    f40, reset = W("forty", s.a), W("reset", s.a)
    rp.wall_run(w, s.a, s.b, 0.6)
    rp.freeze_wave(w, f40, f40 + 36)
    order = sorted(rp.FROZEN, key=lambda i: (i % 10, i // 10))
    for k, i in enumerate(order):                      # the hand-reset marks go along the shelves from left to right
        rp.unit_state(w, i, reset + k, "reset", 3)
    cam = seq.Cam(scene, "cam_51", lens=40, fstop=5.6)
    cam.cut(s.a)
    cam.drift(s.a, s.last, pose((0.05, -0.1, 1.50), 72, 4.75, 0.14, lens=40, fstop=5.6), pose((0.0, -0.1, 1.51), 91, 4.12, 0.05, lens=40, fstop=5.6))
    y14 = W("2014", s.a)
    real, year, line = s.text.split(" · ")                 # the long line in two, so it keeps its full size
    cut_at = line.index("RECEIVERS")
    hud.words(cam, s.a, [real, year, line[:cut_at].strip(), line[cut_at:]], [y14, y14, f40, f40], hide=s.b, cut=True, tagline=True,
              y=0.452, edge=0.05, cap=0.043)
    hud.check(scene)


# ============================================================================= a_alert: shot 52


def scene_a_alert(scene):
    import hud
    import opsroom as ops
    s = S(52)
    R = ops.build_opsroom("CONTROL")
    ops.settings(scene)
    ops.set_value(R, "alarm", 1.0)
    ops.key(R, "phase", [(s.a, 0.0), (s.b, 0.05 * s.frames / 30)], linear=True)
    ops.blink_all(R, s.a - 14, s.b + 20)
    p = pose((0.45, 3.2, 2.14), 70, 9.2, 1.10, lens=30, fstop=8.0)
    cam = seq.shot_cam(scene, s, p, push=0.09, orbit=7)
    hud.words(cam, s.a, s.text, W("operators", s.a), hide=s.b, cut=True, y=0.405, cap=0.055, edge=0.05)
    hud.check(scene)


# ============================================================================= a_flag: shot 53 (showpiece)


def scene_a_flag(scene):
    import gpssat
    import hud
    s = S(53)
    R = gpssat.build_gpssat("HERO", scene)
    sat, sig = R["sat"], R["signal"]
    unhealthy, ignore = W("unhealthy", s.a), W("ignore", s.a)
    gpssat.key_state(sat, [(s.a - 10, "AMBER")], dur=8)
    gpssat.key_value(sig, "amber", [(s.a, 1.0)])
    gpssat.key_signal(sig, s.a, s.b, speed=1.0, start=6.0)
    gpssat.key_value(sig, "strength", [(s.a, 0.9), (ignore + 6, 0.9), (ignore + 40, 0.0)])     # nobody listens any more
    gpssat.key_flag(sat, unhealthy - 4)
    cam = seq.Cam(scene, "cam_53", lens=35, clip=gpssat.CLIP)
    cam.cut(s.a)
    cam.path([(s.a, pose((0.0, 2.2, -1.5), 50, 15.5, 1.2, lens=35)),
              (unhealthy + 6, pose((0.2, 1.75, 0.35), 27, 8.6, 1.0, lens=35)),
              (s.last, pose((0.0, 2.1, -0.15), 8, 11.2, 1.1, lens=35))])
    hud.words(cam, s.a, s.text, [unhealthy, ignore], hide=s.b, cut=True, x=0.80, y=0.30, align="RIGHT", edge=0.05)
    hud.check(scene)


# ============================================================================= a_flags: shots 54, 55 (showpiece, one move)


def pull_out(cam, orbit, C, first, a, b):
    """One move over shots 54 and 55: beside satellite `first`, then straight out to the whole constellation, then a slow
    drift round it. The camera's place is eased from one to the other and it is aimed so that the Earth's middle glides
    from the right of the picture to a little below its middle (never into the captions). Keyed on every second frame."""
    import math
    from mathutils import Vector
    k = seq.SENSOR_H / 35.0                             # the frame's height at distance 1

    def stand(p):
        az = math.radians(-p["az"])
        return Vector(p["target"]) + Vector((math.cos(az) * p["dist"], math.sin(az) * p["dist"], p["height"]))

    def ease(x):
        x = min(1.0, max(0.0, x))
        return x * x * x * (x * (6 * x - 15) + 10)

    near = stand(orbit.sat_pose(C, first, a.a, dist=17, x=-0.62, earth_x=0.60, y=0.02))
    pts = []
    for f in sorted(set(range(a.a, b.last + 1, 2)) | {b.last}):
        t = (f - a.a) / (b.last - a.a)
        e = ease((f - a.a + 6) / (b.a - a.a + 20))
        far = stand(orbit._screen(13 - 4 * t, -92 + 11 * t, 152 - 10 * t, 35))
        swing = ease((f - a.a - 6) / (b.a - a.a + 24))      # first straight out (the first flags stay in view), then down
        at = near.normalized().slerp(far.normalized(), swing) * (near.length + (far.length - near.length) * e)
        ex, ey = 0.30 * (1 - e), -0.15 - 0.02 * e           # where the Earth's middle stands (frame heights)
        fwd = -at.normalized()
        for _ in range(12):                              # turn until it does
            right = fwd.cross(Vector((0, 0, 1))).normalized()
            up = right.cross(fwd)
            c = -at
            d = c.dot(fwd)
            fwd = (fwd + right * (c.dot(right) / d - ex * k) + up * (c.dot(up) / d - ey * k)).normalized()
        tgt = at + fwd * 40.0
        pts.append((f, seq.look(at, tgt, lens=35)))
    last = None
    for _, p in pts:                                     # no jump of the azimuth through 180
        if last is not None:
            p["az"] += 360 * round((last - p["az"]) / 360)
        last = p["az"]
    cam.path(pts)
    for idb in cam._ids():
        seq.set_linear(idb)


def scene_a_flags(scene):
    import hud
    import orbit
    a, b = S(54), S(55)
    C = orbit.build_orbit("GPS", start=orbit.AMBER, t0=a.a)
    first = C["up"]
    cam = seq.Cam(scene, "cam_54", lens=35, clip=orbit.CLIP)
    cam.cut(a.a)
    pull_out(cam, orbit, C, first, a, b)
    orbit.face(C, cam)
    orbit.flags_up(C, a.a + 4, b.a - 4, order=orbit.near_order(C, first, a.a), state=orbit.GRAY)
    orbit.rings_level(C, [(b.a - 20, 1.0), (b.a + 30, 0.45)])
    hud.words(cam, a.a, a.text, W("flag", a.a), hide=a.b, cut=True, y=0.415, cap=0.055, edge=0.05)
    hud.words(cam, b.a, b.text, [W("broken", b.a), W("switched", b.a)], hide=b.b, cut=True, y=0.41, cap=0.066, edge=0.05)
    hud.check(scene)


# ============================================================================= a_fork: shot 56


def check_mark(sign, frame, size=0.50, dur=9):
    """A crisp flat green check on a sign's board, drawn from left to right."""
    import bpy
    import e2f
    from mathutils import Vector
    pts = [Vector((-0.62, 0.04)), Vector((-0.18, -0.42)), Vector((0.66, 0.52))]
    w = 0.115
    d1, d2 = (pts[1] - pts[0]).normalized(), (pts[2] - pts[1]).normalized()
    n1, n2 = Vector((-d1.y, d1.x)) * w, Vector((-d2.y, d2.x)) * w
    mid = (n1 + n2) / (1 + n1.dot(n2) / (w * w))
    out = [pts[0] + n1, pts[1] + mid, pts[2] + n2, pts[2] - n2, pts[1] - mid, pts[0] - n1]
    me = bpy.data.meshes.new("check")
    me.from_pydata([(p.x * size, 0.0, p.y * size) for p in out], [], [(0, 5, 4, 1), (1, 4, 3, 2)])
    o = e2f.link(bpy.data.objects.new("check", me), sign.users_collection[0])
    o.parent = sign
    o.location = (0.0, -0.020, 2.35)
    me.materials.append(seq.flat_mat("check_green", (0.012, 0.30, 0.045), 1.0))
    mat = seq.add_reveal(me.materials[0], "OBJECT", soft=0.01)
    x0, x1 = -0.75 * size, 0.80 * size
    seq.val_keys(mat, "reveal", [(frame, x0), (frame + dur, x1)], linear=True)
    e2f.visible(o, frame, None)
    o.visible_shadow = False
    return o


def scene_a_fork(scene):
    import hud
    import towers as TW
    s = S(56)
    T = TW.build_towers("FORK", scene)
    check_mark(T["signs"]["blank"], W("no", s.a))
    cam = seq.Cam(scene, "cam_56", lens=30, clip=TW.CLIP)
    cam.cut(s.a)
    cam.drift(s.a, s.last, pose((-0.75, 14.0, 2.75), 99, 11.6, -0.75, lens=30), pose((-0.55, 14.0, 2.85), 88, 8.6, -0.85, lens=30))
    hud.words(cam, s.a, s.text, W("worse", s.a), hide=s.b, cut=True, y=0.385, cap=0.055, edge=0.05)
    hud.check(scene)


SCENES = [
    seq.Scene("a_chart", (48,), scene_a_chart, "BENCH"),
    seq.Scene("a_phone", (49,), scene_a_phone, "TABLE"),
    seq.Scene("a_three", (50,), scene_a_three, "BENCH"),
    seq.Scene("a_wall", (51,), scene_a_wall, "BENCH"),
    seq.Scene("a_alert", (52,), scene_a_alert, "STATION"),
    seq.Scene("a_flag", (53,), scene_a_flag, "SPACE"),
    seq.Scene("a_flags", (54, 55), scene_a_flags, "SPACE"),
    seq.Scene("a_fork", (56,), scene_a_fork, "OUTDOORS"),
]


if __name__ == "__main__":
    seq.parts_main(4)
