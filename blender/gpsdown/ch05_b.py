"""GPS Down (video 17, photoreal remake), chapter 5, part b: shots 82-91 (small airports, ships, ports).

Frames here are chapter-local (see seq.py). Eight scenes, one .blend each:
  b_field     OUTDOORS SUN, a light plane on its final, followed close; the field ahead      shot 82 (showpiece)
  b_cards     DESK CHARTS, the two stacks; one card slides out and leans in front           shot 83
  b_baltic    TABLE BALTIC, the route turns dashed; a tent calendar stands beside the map   shot 84
  b_approach  OUTDOORS APPROACH, jamming ripples cross the path of gates; it breaks up      shot 85
  b_sun       OUTDOORS SUN with a cloud deck: a plane lands; the camera climbs through the
              cloud (a veil on the lens axis hides the change) and finds the plane circling  shot 86 (showpiece)
  b_sea       PORT SEA, from beside the ship in to the bridge windows                       shot 87 (showpiece)
  b_port      PORT DAY, the terminal: shots 88, 89, 91 (showpieces), one run of the cranes
  b_ports     TABLE PORTS, the big ports turn amber                                         shot 90

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch05.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch05 --stills --shot 86 --jobs 1

On-screen words are the timeline's strings through hud.words: bright letters outdoors, dark ink in the bright rooms.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402

CH = seq.chapter(5)
S = CH.shot
W = CH.W


# ============================================================================= helpers


def smooth(t, a=0.0, b=1.0):
    """Smoothstep from 0 at a to 1 at b."""
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mix(p, q, k):
    return tuple(a + (b - a) * k for a, b in zip(p, q))


def fly(cam, a, b, fn, step=2):
    """A camera flown by a function: fn(frame) -> (where it stands, what it looks at, lens)."""
    fs = list(range(a, b + 1, step))
    if fs[-1] != b:
        fs.append(b)
    last = None
    for f in fs:
        at, aim, lens = fn(f)
        p = seq.look(at, aim, lens=lens)
        while last is not None and p["az"] - last > 180:
            p["az"] -= 360
        while last is not None and p["az"] - last < -180:
            p["az"] += 360
        last = p["az"]
        cam.key(f, p)
    for idb in cam._ids():
        for fc in seq.fcurves(idb):
            for k in fc.keyframe_points:
                k.handle_left_type = k.handle_right_type = "AUTO"
            fc.update()


# ============================================================================= b_field: shot 82


def scene_field(scene):
    import airfield as AF
    import hud
    A = AF.build_airfield("SUN", scene)
    s = S(82)
    AF.P.sky(scene, 16.0, 212, 0.092, clouds=1.0, cover=0.27, cloud_lit=(30.0, 27.0, 23.0))     # a lower, warmer sun from the right
    s0, s1 = -232.0, -118.0                                     # on the final, still short of the runway's end
    AF.land(A, s.a, s.last, s0, s1)
    g = math.tan(AF.GLIDE)

    def follow(f):
        """Close beside the plane's tail, then falling back behind it and rising, so the field opens up ahead."""
        t = (f - s.a) / (s.last - s.a)
        k = 0.12 * t + 0.88 * smooth(t, 0.10, 1.12)
        d = s0 + (s1 - s0) * t
        x, z = AF.TOUCH[0] + d, g * (-d - 35.0)
        at = (x - 34 - 13 * k, -22 + 11 * k, z + 4.2 + 5.6 * k)
        yaw, pitch = math.radians(23 - 15 * k), math.radians(-6.3 - 1.4 * k)
        return at, (at[0] + 60 * math.cos(yaw), at[1] + 60 * math.sin(yaw), at[2] + 60 * math.tan(pitch)), 34

    cam = seq.Cam(scene, "cam_82", lens=34, clip=AF.CLIP).cut(s.a)
    fly(cam, s.a, s.last, follow)
    hud.words(cam, s.last, s.text, W("trouble", s.a), hide=s.b, cut=True, edge=0.05)
    hud.check(scene)


# ============================================================================= b_cards: shot 83


def scene_cards(scene):
    import desk
    import gpspapers as gp
    import hud
    s = S(83)
    q = gp.build_gpspapers(None, "CHARTS")
    z = desk.DESK_Z
    card = gp.chart_card("GPS ONLY", "gps_only")                # a card of the tall stack: it slides out and leans on it
    r, x = card.root, -0.090
    lean, foot = math.radians(35), -0.297
    end = (x + 0.004, foot + 0.095 * math.cos(lean), z + 0.095 * math.sin(lean) + 0.001)
    b = s.beats[0].f
    inside, out = (x, -0.085, z + 0.046), (x, -0.262, z + 0.052)
    seq.only([r], b, s.b)
    seq.keys(r, "location", [(b, inside), (b + 18, out), (b + 30, end)])
    seq.keys(r, "rotation_euler", [(b, (0, 0, math.radians(4))), (b + 14, (0, 0, math.radians(3))), (b + 30, (lean, 0, 0))])
    cam = seq.Cam(scene, "cam_83", lens=50, fstop=6.3).cut(s.a)
    wide = seq.look((0.03, -0.88, z + 0.66), (0.0, -0.072, z + 0.035), lens=45)
    wide2 = seq.nudge(wide, push=0.07, orbit=3)
    close = seq.look((0.062, -0.85, z + 0.55), (0.046, -0.235, z + 0.035), lens=51)
    close2 = seq.nudge(close, push=0.06, orbit=2)
    cam.path([(s.a, wide), (b - 4, wide2), (b + 34, close), (s.last, close2)])
    hud.words(cam, s.a, s.text, [s.a + 4, W("approaches", s.a), W("old", s.a)], hide=b, ink=True, edge=0.05)
    hud.words(cam, s.last, s.beats[0].text, W("nothing", b), hide=s.b, cut=True, ink=True, edge=0.05, x=0.59, y=0.30, cap=0.0515)
    hud.check(scene)


# ============================================================================= b_baltic: shot 84


def tent_calendar(col, at, turn, scale, name="tent"):
    """The date pair of gpscharts on a small standing easel of card, facing -Y and leaning back. Returns the pair."""
    import e2f
    import gpscharts as gc
    p = gc.date_pair(name)
    root = e2f.empty(name + "_root", at, col)
    root.rotation_euler = (0, 0, math.radians(turn))
    tilt = math.radians(58)
    face = e2f.empty(name + "_face", (0, 0, 0), col)
    face.parent = root
    face.rotation_euler = (tilt, 0, 0)
    w, h = 0.40 * scale, 0.235 * scale
    board = e2f.box(name + "_board", (w, h, 0.003), (0, h / 2, -0.0016), col, e2f.mat_plain("easel_board", (0.42, 0.41, 0.38), 0.7), bevel=0.0008)
    board.parent = face
    top = Vector_((0, h * math.cos(tilt), h * math.sin(tilt)))
    leg_len = math.hypot(0.075, top[2])
    leg = e2f.box(name + "_leg", (w * 0.5, 0.003, leg_len), (0, top[1] + 0.0375, top[2] / 2), col, bpy_mat("easel_board"), bevel=0.0008)
    leg.rotation_euler = (math.atan2(0.075, top[2]), 0, 0)
    leg.parent = root
    p.root.parent = face
    p.root.location = (0, 0.130 * scale, 0.0004)
    p.root.scale = (scale,) * 3
    return p, root


def Vector_(v):
    from mathutils import Vector
    return Vector(v)


def bpy_mat(name):
    import bpy
    return bpy.data.materials[name]


def scene_baltic(scene):
    import gpscharts as gc
    import gpsmaps
    import hud
    s = S(84)
    d = gpsmaps.build_gpsmaps("BALTIC")
    mp = d["map"]
    f = W("suspended", s.a)
    mp.solid(1.0, f - 1)                                         # the white line goes, the dashes stay
    mp.solid(0.0, f + 14)
    mp.fly_keys(0, 0.18, 0.44, s.a, f + 4)
    mp.plane_up(1.0, f + 2)
    mp.plane_up(0.0, f + 10)
    mp.stop_up(0.0, f + 4)
    mp.stop_up(1.0, f + 13)
    pair, _ = tent_calendar(d["t"]["col"], (0.585, -0.17, 0.0), 12, 0.62)
    gc.key_pair(pair, W("route", s.a))
    cam = seq.Cam(scene, "cam_84", lens=38, fstop=6.3).cut(s.a)
    p0 = seq.look((0.25, -1.03, 0.70), (0.245, -0.035, 0.0), lens=35)
    cam.drift(s.a, s.last, p0, seq.nudge(p0, push=0.06, orbit=4, pan=(0.012, 0, 0)))
    hud.words(cam, s.a, s.text, [s.a + 3, W("2024", s.a), W("2024", s.a) + 5, W("suspended", s.a)], hide=s.b, cut=True, tagline=True, ink=True, edge=0.05, y=0.415)
    hud.check(scene)


# ============================================================================= b_approach: shot 85


def scene_approach(scene):
    import airfield as AF
    import hud
    s = S(85)
    A = AF.build_airfield("APPROACH", scene)
    AF.mast_away(A)
    jam = W("jammed", s.a)
    AF.val(A, "path_on", [(s.a, 1.0)])
    AF.val(A, "jam_on", [(s.a + 8, 0.0), (s.a + 24, 1.0)])
    AF.run(A, "jam_phase", s.a, s.last, 0.9)
    AF.val(A, "path_bad", [(jam - 6, 0.0), (jam + 12, 1.0)])
    AF.break_path(A, jam, jam + 60)
    r = A["plane"]["root"]
    x0, x1 = -1322.0, -1185.0
    rise = lambda x: 9.0 + (-AF.RW_L + 25 - x) * AF.SLOPE - 1.2  # noqa: E731
    seq.keys(r, "location", [(s.a, (x0, 0, rise(x0))), (jam + 8, (x0 + 50, 0, rise(x0 + 50))), (s.last, (x1, 26, rise(x0 + 50) + 16))])
    seq.keys(r, "rotation_euler", [(jam, (0, math.radians(3), 0)), (jam + 34, (math.radians(-22), math.radians(-5), math.radians(14)))])
    cam = seq.Cam(scene, "cam_85", lens=34, clip=AF.CLIP).cut(s.a)
    p0 = seq.look((-1466, -36, 113), (-990, 16, 44), lens=36)
    p1 = seq.look((-1412, -60, 114), (-956, 24, 44), lens=36)
    cam.drift(s.a, s.last, p0, p1)
    hud.words(cam, s.a, s.text, [s.a + 3, s.a + 3, jam, W("approach", s.a)], hide=s.b, cut=True, tagline=True, edge=0.05)
    hud.check(scene)


# ============================================================================= b_sun: shot 86


def cloud_veil(cam, col, pts, drift):
    """Cloud on the lens: a sheet just before the camera whose noise fills in and clears again (Value node "veil"
    0 clear .. 1 white). It hides the moment the cloud deck comes in while the camera climbs through it."""
    import bpy
    import e2f
    mat = bpy.data.materials.new("cloud_veil")
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    import engine_parts as ep
    v = ep._value(nd, "veil", 0.0)
    dr = ep._value(nd, "drift", 0.0)
    co = e2f.object_coords(nd)
    add = nd.new("ShaderNodeVectorMath")
    comb = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(dr, comb.inputs[1])
    nd.l.new(dr, comb.inputs[2])
    nd.l.new(co, add.inputs[0])
    nd.l.new(comb.outputs[0], add.inputs[1])
    n = nd.noise(1.7, 5.0, 0.55, add.outputs[0])
    # 0 at veil 0 and 1 at veil 1 whatever the noise (0.2 .. 0.8) is there
    a = nd.math("ADD", nd.math("MULTIPLY", v, 1.9), nd.math("SUBTRACT", nd.math("MULTIPLY", n, 1.3), 1.05), clamp=True)
    a = nd.math("MULTIPLY", a, nd.math("MULTIPLY", v, 6.0, clamp=True), clamp=True)
    tr, em, mx = nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeEmission"), nd.new("ShaderNodeMixShader")
    nd.l.new(nd.mix(n, e2f.rgba(0.60, 0.65, 0.71), e2f.rgba(0.80, 0.82, 0.85)), em.inputs["Color"])
    nd.l.new(a, mx.inputs[0])
    nd.l.new(tr.outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    me = bpy.data.meshes.new("cloud_veil")
    me.from_pydata([(-1.5, -0.9, 0), (1.5, -0.9, 0), (1.5, 0.9, 0), (-1.5, 0.9, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(mat)
    o = seq.camera_only(e2f.link(bpy.data.objects.new("cloud_veil", me), col))
    o.parent = cam.rig.cam
    o.location = (0, 0, -1.6)
    seq.val_keys(mat, "veil", pts)
    seq.val_keys(mat, "drift", drift, linear=True)
    seq.only([o], pts[0][0], pts[-1][0] + 1)
    return o


OFF = (-250.0, 35.0, 0.0)              # where the circle above the clouds is centered


def scene_sun(scene):
    import airfield as AF
    import airfield_parts as P5
    import e2f
    import hud
    s = S(86)
    b = s.beats[0].f
    A = AF.build_airfield("SUN", scene)
    col = A["col"]
    AF.land(A, s.a, b, -62.0, 34.0)
    seq.cut_off(A["plane"]["root"], b)
    # the overcast of the set's CLOUD state, over this field, from the frame the veil is closed
    scene.cycles.volume_bounces = 2
    deck = P5.cloud_deck(col, P5.mat_cloud_volume("overcast_volume", density=0.085, glow=0.07), base=AF.TOPS_Z, L=330.0, H=120.0, seed=4.0,
                         n=720, reach=30000.0, grow=7.0, center=(OFF[0], OFF[1]), depth=70.0, rise=200.0, gain=1.5)
    haze = [P5.haze_ring(col, "haze_near", 2600.0, 440.0, (0.62, 0.69, 0.79), 0.78, 0.22, up=0.02, down=0.09),
            P5.haze_ring(col, "haze_far", 9000.0, 440.0, (0.66, 0.72, 0.80), 0.82, 0.60, up=0.13, down=0.05)]
    for o in [deck] + haze:
        e2f.visible(o, b, None)
    home = e2f.empty("circle_home", OFF, col)
    second = P5.light_plane(col, "circling_plane", (0.42, 0.030, 0.022), flying=True)
    second["root"].parent = home
    AF.circle({"plane": second}, b, s.last, -78.0, 24.0)
    e2f.visible(second["root"], b, None)

    cam = seq.Cam(scene, "cam_86", lens=34, clip=AF.CLIP).cut(s.a)

    def plane_x(f):
        return AF.TOUCH[0] - 62.0 + 96.0 * (f - s.a) / (b - s.a)

    def view(f):
        t = (f - s.a) / (b - s.a)
        up = smooth(f, b - 26, b + 14)                          # the climb: 0 beside the runway, 1 above the cloud
        x = plane_x(min(f, b))
        low = (-428 + 44 * t, -34 - 5 * t, 7.5 + 2 * t)
        aim_low = (x + 9, 4, 5.5)
        k = (f - b) / (s.last - b)
        high = (-300 + 8 * k, -110 + 5 * k, AF.CIRCLE_Z + 25 - 3 * k)
        aim_high = mix((-302, -44, AF.CIRCLE_Z - 1), (-238, -58, AF.CIRCLE_Z - 4), k)
        return mix(low, high, up), mix(aim_low, aim_high, smooth(f, b - 8, b + 4)), 34.0

    fly(cam, s.a, s.last, view, step=1)
    cloud_veil(cam, col, [(b - 17, 0.0), (b - 4, 1.0), (b + 5, 1.0), (b + 18, 0.0)], [(b - 17, 0.0), (b + 18, 2.4)])
    hud.words(cam, s.a, s.text, [s.a + 3, W("clear", s.a)], hide=b - 13, edge=0.05)
    hud.words(cam, s.last, s.beats[0].text, W("cloudy", b), hide=s.b, cut=True, edge=0.06, follow=True, near=0.985)      # before the veil
    hud.check(scene)


# ============================================================================= b_sea: shot 87


def scene_sea(scene):
    import hud
    import port as PT
    s = S(87)
    P = PT.build_port("SEA", scene)
    PT.sweep(P, s.a, s.last)
    cam = seq.Cam(scene, "cam_87", lens=30, clip=PT.CLIP).cut(s.a)

    def view(f):
        t = (f - s.a) / (s.last - s.a)
        k = 0.05 * t + 0.95 * smooth(t, -0.15, 0.86) if t < 1 else 1.0
        k = min(1.0, max(0.0, k))
        at = mix((-116.0, -78.0, 49.0), (-89.9, 1.35, 37.42), k)
        aim = mix((-70.0, -4.0, 27.0), (-81.6, -0.05, 36.62), smooth(k, 0.0, 0.9))
        return at, aim, 30 + 2 * k

    fly(cam, s.a, s.last, view)
    hud.words(cam, s.a, s.text, W("sea", s.a), hide=s.b, cut=True, edge=0.05)
    hud.check(scene)


# ============================================================================= b_port: shots 88, 89, 91


def scene_port(scene):
    import hud
    import port as PT
    P = PT.build_port("DAY", scene)
    a, c, m = S(88), S(89), S(91)
    b = a.beats[0].f
    stop, slow = W("stopped", c.a), W("hobbled", c.a)
    # the machines: one run through all three shots
    for i in range(4):
        if i in (1, 2):
            pace = [(a.a, 1.0), (stop, 0.0), (m.a - 13, 0.0), (m.a - 12, 0.5)]
        else:
            pace = [(a.a, 1.0), (slow, 0.35), (m.a - 12, 0.5)]
        PT.run_cranes(P, a.a, m.last, pace, [i], cycle=14.0)
    PT.run_trucks(P, a.a, m.last, [(a.a, 1.0), (m.a - 12, 0.5)])
    PT.run_gantries(P, a.a, m.last, [(a.a, 1.0), (m.a - 12, 0.5)], cycle=18.0)
    for i in (1, 2):
        PT.set_lamp(P, i, "red", stop)
    for i in (0, 3):
        PT.set_lamp(P, i, "amber", slow)
    for i in (1, 2):
        PT.set_lamp(P, i, "amber", m.a - 1, 1)
    # the marks
    PT.ticks(P, 0.0, W("GPS", b))
    PT.ticks(P, 1.0, W("box", b) + 8)
    PT.ticks(P, 1.0, m.a + 5)
    PT.ticks(P, 0.0, m.a + 24)
    PT.rings(P, 0.0, W("cranes", b))
    PT.rings(P, 1.0, W("cranes", b) + 14)
    for i in range(4):
        f = stop if i in (1, 2) else slow
        PT.rings(P, 1.0, f, i)
        PT.rings(P, 0.0 if i in (1, 2) else 0.35, f + 8, i)
    PT.rings(P, 0.0, m.a)
    PT.show_clip(P, W("go", m.a) - 6, 9)

    # 88: low over the stacks, then up to look down on the yard
    cam = seq.Cam(scene, "cam_88", lens=30, clip=PT.CLIP).cut(a.a)
    low = seq.look((-83, 217, 20), (4, 60, 25), lens=30)                  # east of the gantry at x -98
    low2 = seq.look((-78, 214, 22), (4, 62, 24), lens=30)
    high = seq.look((-168, 262, 126), (56, 20, 28), lens=30)
    high2 = seq.look((-142, 266, 128), (64, 22, 24), lens=30)
    cam.path([(a.a, low), (b - 2, low2), (W("know", b) + 8, high), (a.last, high2)])
    hud.daybar(cam, scene, a.a, a.b, 1, edge=0.05)
    hud.words(cam, a.a, a.text, W("ports", a.a), hide=b + 4, bar=True, edge=0.05, x=-0.82, align="LEFT")
    hud.words(cam, a.last, a.beats[0].text, W("GPS", b), hide=a.b, cut=True, bar=True, edge=0.05, x=-0.82, align="LEFT")

    # 89: all four cranes; the words stand in the open sky at the left
    v = PT.view_pose("DAY", "four")
    p0 = seq.nudge(v, pan=(-10, 14, 20))
    cam = seq.shot_cam(scene, c, p0, push=0.10, orbit=-5, clip=PT.CLIP)
    hud.words(cam, c.a, c.text, [c.a + 3, W("reported", c.a), W("East", c.a), stop, W("seven", c.a)], hide=c.b, cut=True, tagline=True, edge=0.05, x=-0.82, align="LEFT", y=0.41)

    # 91: the clipboard on a stack
    cx, cy = PT.CLIP_AT
    top = P["clip_z"]
    aim = (cx + 0.13, cy + 0.11, top + 0.225)                    # the board stands right of the middle
    cam = seq.shot_cam(scene, m, seq.look((cx - 1.10, cy + 1.22, top + 0.55), aim, lens=27, fstop=9.0),
                       seq.look((cx - 0.70, cy + 0.84, top + 0.42), aim, lens=27, fstop=9.0), clip=PT.CLIP)
    hud.words(cam, m.a, m.text, W("go", m.a), hide=m.b, cut=True, edge=0.05, x=-0.40)
    hud.check(scene)


# ============================================================================= b_ports: shot 90


def scene_ports(scene):
    import gpsmaps
    import hud
    s = S(90)
    d = gpsmaps.build_gpsmaps("PORTS")
    mp = d["map"]
    f0 = W("every", s.a)
    for i in range(len(gpsmaps.PORTS)):
        mp.port(i, 0.0, f0 + 3 * i)
        mp.port(i, 1.0, f0 + 3 * i + 5)
    cam = seq.Cam(scene, "cam_90", lens=36, fstop=5.6).cut(s.a)
    p0 = seq.look((-0.05, -1.02, 0.80), (0.0, -0.075, 0.0), lens=35)
    cam.drift(s.a, s.last, p0, seq.nudge(p0, push=0.07, orbit=-5))
    hud.words(cam, s.a, s.text, [s.a + 3, f0], hide=s.b, cut=True, ink=True, edge=0.05, y=0.42)
    hud.check(scene)


SCENES = [
    seq.Scene("b_field", (82,), scene_field, "OUTDOORS"),
    seq.Scene("b_cards", (83,), scene_cards, "DESK"),
    seq.Scene("b_baltic", (84,), scene_baltic, "TABLE"),
    seq.Scene("b_approach", (85,), scene_approach, "OUTDOORS"),
    seq.Scene("b_sun", (86,), scene_sun, "OUTDOORS"),
    seq.Scene("b_sea", (87,), scene_sea, "PORT"),
    seq.Scene("b_port", (88, 89, 91), scene_port, "PORT"),
    seq.Scene("b_ports", (90,), scene_ports, "TABLE"),
]

if __name__ == "__main__":
    seq.parts_main(5)
