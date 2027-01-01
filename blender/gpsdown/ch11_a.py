"""GPS Down (video 17, photoreal remake), chapter 11 "The same week, with the fixes", part a: shots 175-184,
chapter-local frames 0-1216.

Ten scenes, one .blend each:
  a_ticked   DESK, the checklist THE FIXES with its five ticks, the day bar rewinds     shot 175
  a_dusk     STATION, the station at dusk, the dish dark                                shot 176
  a_check    TABLE, the CHECK gate holds the amber card; the pager buzzes               shot 177
  a_slip     SPACE, the constellation turns amber                                       shot 178
  a_pins     TABLE, the four position pins: three agree, GPS is crossed out             shot 179
  a_towers   OUTDOORS, three towers ticking in step, long waves from the ground mast    shot 180
  a_cruise   OUTDOORS, the airliner above the clouds                                    shot 181
  a_back     SPACE, the satellites turn white again, DAY 3                              shot 182
  a_coffee   TABLE, the phone with its steady blue dot, a cup of coffee                 shot 183
  a_calm     SPACE, the calm ring, one line of words                                    shot 184

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch11.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch11 --stills --scene a_check --jobs 1

On-screen words are the timeline's `text` fields, all through hud.words. Set modules are imported inside the scene
functions, so importing this file builds nothing. The pager of shot 177 is built here.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(11)
S = CH.shot
W = CH.W


def words(cam, s, show, **kw):
    """The shot's own words, from the frames `show` (one per part) to its last frame."""
    import hud
    kw.setdefault("hide", s.b)
    kw.setdefault("cut", True)
    return hud.words(cam, s.a, kw.pop("text", s.text), show, **kw)


def check(scene):
    import hud
    hud.check(scene)


# ============================================================================= a_ticked: shot 175


def scene_a_ticked(scene):
    import hud
    import desk
    import gpspapers as gp
    s = S(175)
    card = gp.build_gpspapers(None, "FIXES")["card"]
    gp.key_fixes(card, [s.a + 8 + 9 * i for i in range(5)], dur=8)
    # the card on the right half, the day bar and the words on the left
    d = 0.63 * 55 / 36.0
    p = pose((-0.135, -0.140, desk.DESK_Z), 90, d * math.cos(math.radians(66)), d * math.sin(math.radians(66)), lens=55, fstop=8.0)
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.06, orbit=-3), clip=(0.03, 60.0))
    hud.daybar(cam, scene, s.a, s.b, hud.rewind(s.a + 4, start=7, end=0, step=3), replay=True, pop=True, ink=True, edge=0.05)
    words(cam, s, [s.a, s.a + 30], bar="REPLAY", ink=True, edge=0.05, x=-0.82, y=0.22, align="LEFT", width=0.40, cap=0.052)
    check(scene)


# ============================================================================= a_dusk: shot 176


def scene_a_dusk(scene):
    import station as ST
    s = S(176)
    beat = s.beats[0]
    st = ST.build_station("DUSK", scene)
    ST.put(st, "feed", 0.0)
    p = ST.view_pose("DUSK", "wide")
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.16, orbit=7), clip=ST.CLIP)
    words(cam, s, [s.a, W("Monday", s.a)], hide=beat.f, cut=False, edge=0.05, x=-0.82, align="LEFT")
    words(cam, s, beat.f, text=beat.text, edge=0.05, x=-0.82, align="LEFT", cap=0.055)
    check(scene)


# ============================================================================= a_check: shot 177


def _pager(col, loc, yaw):
    """A small pocket pager lying on the table: a dark case, a green display, a red lamp, two buzz arcs a side."""
    import bpy
    import e2f
    root = e2f.empty("pager_root", col=col)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(yaw))
    body = e2f.mat_plain("pager_case", (0.012, 0.013, 0.016), rough=0.34)
    lcd = e2f.mat_plain("pager_lcd", (0.20, 0.34, 0.16), rough=0.2, emission=0.10)
    ink = e2f.mat_plain("pager_ink", (0.008, 0.016, 0.006), rough=0.7)
    key_m = e2f.mat_plain("pager_key", (0.20, 0.21, 0.23), rough=0.3)
    led = e2f.mat_plain("pager_led", (0.45, 0.012, 0.008), rough=0.25, emission=0.05)
    arc = seq.flat_mat("pager_arc", (0.60, 0.20, 0.004), 1.0)

    def box(name, sx, sy, sz, x, y, z, mat, bevel):
        me = bpy.data.meshes.new(name)
        v = [(dx * sx / 2, dy * sy / 2, dz * sz / 2) for dx in (-1, 1) for dy in (-1, 1) for dz in (-1, 1)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me.from_pydata(v, [], f)
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        col.objects.link(o)
        o.parent = root
        o.location = (x, y, z)
        m = o.modifiers.new("bevel", "BEVEL")
        m.width, m.segments = bevel, 3
        return o

    box("pager_case", 0.120, 0.076, 0.028, 0, 0, 0.0145, body, 0.011)
    box("pager_bezel", 0.098, 0.042, 0.003, 0, 0.008, 0.0290, key_m, 0.001)
    box("pager_screen", 0.090, 0.034, 0.002, 0, 0.008, 0.0306, lcd, 0.0006)
    for i, (w, y) in enumerate(((0.062, 0.017), (0.074, 0.008), (0.048, -0.001))):
        box(f"pager_text{i}", w, 0.0042, 0.0004, -0.040 + w / 2, y, 0.0318, ink, 0.0001)
    for i in range(3):
        box(f"pager_btn{i}", 0.020, 0.010, 0.005, -0.028 + 0.028 * i, -0.024, 0.0295, key_m, 0.0024)
    box("pager_lamp", 0.010, 0.010, 0.005, 0.046, -0.024, 0.0295, led, 0.0024)
    arcs = []
    for side in (-1, 1):
        for k, r in enumerate((0.080, 0.100)):
            cu = bpy.data.curves.new("pager_arc", "CURVE")
            cu.dimensions = "3D"
            cu.bevel_depth = 0.0024
            cu.use_fill_caps = True
            sp = cu.splines.new("POLY")
            sp.points.add(12)
            for j in range(13):
                a = math.radians(-32 + 64 * j / 12)
                sp.points[j].co = (side * r * math.cos(a), r * math.sin(a), 0.0, 1)
            cu.materials.append(arc)
            o = bpy.data.objects.new("pager_arc", cu)
            col.objects.link(o)
            o.parent = root
            o.location = (0, 0, 0.018)
            seq.camera_only(o)
            arcs.append((k, o))
    return {"root": root, "arcs": arcs, "led": led, "lcd": lcd}


def _buzz(pg, f, dur=26):
    """One buzz from frame f: the pager rattles, its lamp and display light, the arcs flick out."""
    import e2f
    root = pg["root"]
    yaw = root.rotation_euler.z
    x, y, z = root.location
    for i in range(0, dur + 1, 2):
        k = 0.0 if i in (0, dur) else (1 if (i // 2) % 2 else -1)
        e2f.key(root, "rotation_euler", f + i, (0, 0, yaw + math.radians(7.0) * k))
        e2f.key(root, "location", f + i, (x + 0.004 * k, y, z + 0.002 * abs(k)))
    for k, o in pg["arcs"]:
        seq.only([o], f + 3 * k, f + dur + 8 + 3 * k, children=False)
    for mat, lo, hi in ((pg["led"], 0.05, 7.0), (pg["lcd"], 0.10, 1.1)):
        b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        seq.socket_keys(b.inputs["Emission Strength"], [(f - 1, lo), (f + 1, hi), (f + dur, hi), (f + dur + 30, hi * 0.5)])


def scene_a_check(scene):
    import e2f
    import table
    import flow
    seq.fix_path()
    s = S(177)
    beat = s.beats[0]
    table.build_table(**flow.ROOM)
    col = e2f.collection("flow")
    M = flow.machine(col, check=True)
    flow.set_strike(M, 1.0)
    flow.set_box_lamp(M, "amber")
    for i in range(1, len(M["cards"])):
        flow.set_card(M, i, 0.0)
    flow.run(M, s.a, W("fit", s.a), rate=0.25)
    ride = W("compares", s.a) - s.a
    look = W("fit", s.a) - (s.a + ride)
    h = flow.check_hold(M, 0, s.a, ride=ride, look=look)
    v = h["verdict"] + 4
    for i in range(5):                                        # the lamp flashes
        flow.set_gate_lamp(M, "off", v + 14 * i + 7)
        flow.set_gate_lamp(M, "off", v + 14 * i + 12)
        flow.set_gate_lamp(M, "amber", v + 14 * i + 14)
    fx, fy, _ = flow.FLOW_AT
    pg = _pager(col, (fx + 0.385, fy - 0.215, 0.0), -9.0)
    _buzz(pg, beat.f + 4)

    cam = seq.Cam(scene, "cam_177", lens=50, fstop=4.5, clip=(0.02, 40.0)).cut(s.a)
    p0 = pose((fx + 0.02, fy - 0.02, 0.135), 108, 1.52, 0.48, lens=50, fstop=4.5)
    p1 = pose((fx + 0.14, fy - 0.03, 0.140), 97, 1.30, 0.40, lens=50, fstop=4.5)
    p2 = pose((fx + 0.14, fy - 0.03, 0.138), 94, 1.27, 0.42, lens=50, fstop=4.5)
    p3 = pose((fx + 0.19, fy - 0.08, 0.100), 86, 1.20, 0.52, lens=50, fstop=4.5)
    p4 = pose((fx + 0.195, fy - 0.085, 0.098), 84, 1.17, 0.52, lens=50, fstop=4.5)
    cam.path([(s.a, p0), (h["verdict"], p1), (beat.f - 24, p2), (beat.f + 8, p3), (s.last, p4)])
    words(cam, s, [W("fit", s.a) - 6, W("refuses", s.a)], hide=beat.f, cut=False, ink=True, edge=0.05, x=-0.82, y=0.43, align="LEFT")
    words(cam, s, beat.f, text=beat.text, ink=True, edge=0.05, x=-0.82, y=0.43, align="LEFT", width=0.30)
    check(scene)


def _sky(scene, s, x, y, dist, lon=(-98.0, -86.0), lat=12.0):
    """A slow walk round the Earth that keeps the whole constellation at one place in the picture: the Earth at (x, y)
    in frame heights from the middle. The ring fills about 0.72 of the height at dist 200, 0.65 at 220.
    dist = (first, last) distance from the Earth's center."""
    import orbit
    cam = seq.Cam(scene, f"cam_{s.n}", lens=35, clip=orbit.CLIP).cut(s.a)
    frames = list(range(s.a, s.last, 6)) + [s.last]
    for f in frames:
        t = (f - s.a) / (s.last - s.a)
        d = dist[0] + (dist[1] - dist[0]) * t
        h = d * seq.SENSOR_H / 35.0                       # the frame's height at the Earth
        cam.key(f, _earth_pose(lat, lon[0] + (lon[1] - lon[0]) * t, d, -x * h, -y * h))
    for idb in cam._ids():
        seq.set_linear(idb, set(frames))
    return cam


def _earth_pose(lat, lon, dist, right, up):
    """Above (lat, lon) at `dist` from the Earth's center, looking `right`, `up` units beside it (as orbit.py does)."""
    from mathutils import Vector
    a, b = math.radians(lat), math.radians(lon)
    at = Vector((math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a))) * dist
    r = (-at.normalized()).cross(Vector((0, 0, 1))).normalized()
    tgt = r * right + r.cross(-at.normalized()) * up
    return seq.look(tuple(at + tgt * 0.35), tuple(tgt), 35)


# ============================================================================= a_slip: shot 178


def scene_a_slip(scene):
    import orbit
    seq.fix_path()
    s = S(178)
    C = orbit.build_orbit("GPS", t0=s.a, size=1.2, speed=1.2)
    orbit.spread(C, C["up"], s.a + 4, W("through", s.a) + 12, orbit.AMBER, fade=8)
    cam = _sky(scene, s, 0.40, -0.05, (206.0, 194.0))
    words(cam, s, [s.a, W("say", s.a)], edge=0.05, x=-0.82, y=0.16, align="LEFT", width=0.40)
    check(scene)


# ============================================================================= a_pins: shot 179


def scene_a_pins(scene):
    import table
    import phone
    import e2f
    seq.fix_path()
    s = S(179)
    table.build_table(**phone.ROOM)
    C = phone.city(e2f.collection("phone"), sats=False)
    phone.pins(C)
    phone.set_dim(C, 0.6)
    f_three, f_stop = W("disagrees", s.a), W("stop", s.a)
    for i in range(4):
        phone.set_pin_on(C, i, 1.0, s.a)
    phone.set_agree(C, 0.0, f_three)
    phone.set_agree(C, 1.0, W("others", s.a))
    phone.set_cross(C, 0.0, f_stop)
    phone.set_cross(C, 1.0, f_stop + 18)
    phone.set_pin_on(C, 0, 1.0, f_stop + 18)
    phone.set_pin_on(C, 0, 0.0, W("to", f_stop) + 16)
    t, az, dist, height, lens, fstop = phone.view("pins")
    p = pose(t, az, dist, height, lens=lens, fstop=fstop)
    cam = seq.shot_cam(scene, s, nudge(p, orbit=8, push=-0.04), nudge(p, orbit=-7, push=0.07))
    words(cam, s, s.a, ink=True, edge=0.05)
    check(scene)


# ============================================================================= a_towers: shot 180


def scene_a_towers(scene):
    import towers as TW
    seq.fix_path()
    s = S(180)
    st = TW.build_towers("ROW", scene)
    TW.set_value(st, "gps", 0.0)
    f_better, f_signal = W("better", s.a), W("signal", s.a)
    TW.set_value(st, "better", 0.0, f_better - 8)
    TW.set_value(st, "better", 1.0, f_better + 6)
    TW.set_value(st, "waves", 0.0, f_signal - 20)
    TW.set_value(st, "waves", 1.0, f_signal)
    TW.tick(st, s.a, s.b)
    TW.run_waves(st, s.a, s.b, speed=30.0)
    p = TW.view_pose("ROW", "waves")
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.07, orbit=6, pan=(0.0, 0.0, -5.0)), clip=TW.CLIP)
    words(cam, s, s.a + 6, edge=0.05)
    check(scene)


# ============================================================================= a_cruise: shot 181


def scene_a_cruise(scene):
    import airfield as AF
    seq.fix_path()
    s = S(181)
    beat = s.beats[0]
    st = AF.build_airfield("CRUISE", scene)
    AF.cruise(st, s.a, s.b, speed=70)
    p0 = AF.view_pose("CRUISE", "side")
    p1 = nudge(p0, orbit=-22, push=0.10)
    cam = seq.shot_cam(scene, s, p0, p1, clip=AF.CLIP)
    words(cam, s, s.a, hide=beat.f, cut=False, edge=0.05)
    words(cam, s, beat.f, text=beat.text, edge=0.05)
    check(scene)


# ============================================================================= a_back: shot 182


def scene_a_back(scene):
    import hud
    import orbit
    seq.fix_path()
    s = S(182)
    C = orbit.build_orbit("GPS", t0=s.a, size=1.2, speed=1.2, start=orbit.AMBER)
    orbit.spread(C, C["up"], s.a + 6, s.a + 38, orbit.WHITE, fade=8)       # white by the middle of the shot
    cam = _sky(scene, s, 0.40, -0.05, (210.0, 198.0), lon=(-102.0, -92.0))
    hud.daybar(cam, scene, s.a, s.b, 3, pop=True, edge=0.05)
    words(cam, s, s.a, bar=True, edge=0.05, x=-0.82, y=0.16, align="LEFT", width=0.40)
    check(scene)


# ============================================================================= a_coffee: shot 183


def scene_a_coffee(scene):
    import table
    import phone
    import e2f
    seq.fix_path()
    s = S(183)
    table.build_table(**phone.ROOM)
    col = e2f.collection("phone")
    Q = phone.phone(col, pose="flat", yaw=-6.0)
    K = phone.coffee(col)
    phone.set_screen(Q, 1.0)
    phone.set_drift(Q, 0.0)
    phone.set_ghost(Q, 0.0)
    phone.set_halo(Q, 8.0, s.a)
    phone.set_halo(Q, 7.0, s.b)
    _steam(K, s.a, s.b)
    t, az, dist, height, lens, fstop = phone.view("coffee")
    p = pose((t[0], t[1] - 0.026, t[2]), az, dist, height, lens=lens, fstop=fstop)
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.02, orbit=5), nudge(p, push=0.08, orbit=-4))
    words(cam, s, s.a, ink=True, edge=0.05)
    check(scene)


def _steam(K, a, b):
    """The wisps over the cup rise through the shot."""
    for o in K["root"].children_recursive:
        for slot in o.material_slots:
            m = slot.material
            if m and "steam" in m.name:
                seq.val_keys(m, "phase", [(a, 0.0), (b, (b - a) / 30.0)], linear=True)
                return


# ============================================================================= a_calm: shot 184


def scene_a_calm(scene):
    import orbit
    seq.fix_path()
    s = S(184)
    C = orbit.build_orbit("GPS", t0=s.a, speed=1.0, size=1.2)
    cam = _sky(scene, s, 0.0, -0.09, (222.0, 212.0), lon=(-96.0, -88.0), lat=14.0)
    words(cam, s, W("Boring", s.a), hide=None, cut=False, edge=0.05, y=0.37, cap=0.075, width=0.92)
    check(scene)


SCENES = [
    seq.Scene("a_ticked", (175,), scene_a_ticked, "DESK"),
    seq.Scene("a_dusk", (176,), scene_a_dusk, "STATION"),
    seq.Scene("a_check", (177,), scene_a_check, "TABLE"),
    seq.Scene("a_slip", (178,), scene_a_slip, "SPACE"),
    seq.Scene("a_pins", (179,), scene_a_pins, "TABLE"),
    seq.Scene("a_towers", (180,), scene_a_towers, "OUTDOORS"),
    seq.Scene("a_cruise", (181,), scene_a_cruise, "OUTDOORS"),
    seq.Scene("a_back", (182,), scene_a_back, "SPACE"),
    seq.Scene("a_coffee", (183,), scene_a_coffee, "TABLE"),
    seq.Scene("a_calm", (184,), scene_a_calm, "SPACE"),
]


if __name__ == "__main__":
    seq.parts_main(11)
