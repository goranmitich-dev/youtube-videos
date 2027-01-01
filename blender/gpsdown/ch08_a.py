"""GPS Down (video 17, photoreal remake), chapter 8 "Days 5 to 7: the fix, and the tail", part a: shots 132-139,
chapter-local frames 0-866. Six scenes, one .blend each:

  a_listing  STATION (opsroom), the long listing; one value changes; ONE camera       shots 132, 133
  a_fix      SPACE, beam after beam, dark satellites turn white                       shots 134, 136
  a_fix15    SPACE, one ring of fifteen satellites turning white one after another    shot 135
  a_back     SPACE, the red flags drop, the signals resume, the day bar (showpiece)   shot 137
  a_wall     BENCH (racks WALL), sixty receivers: most green, the frozen stay dark    shot 138
  a_frozen   BENCH (racks BENCH3), one frozen receiver: padlock, blinking error       shot 139

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch08.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch08 --stills --scene a_back --jobs 1
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
import hud  # noqa: E402
from seq import pose  # noqa: E402

seq.fix_path()

CH = seq.chapter(8)
S = CH.shot
W = CH.W


# ============================================================================= a_listing: shots 132, 133


def top_shade(cam, a, low=0.18, high=0.34, strength=0.82, root=None):
    """A soft dark band over the top of the picture, just behind the words, so that they read over a bright screen:
    clear below y = low, `strength` dark above y = high (frame heights from the middle). Rides with the camera. Call it
    after the words and the day bar: it goes just behind the farthest of them. root: a day bar's "root" (its units are
    frame heights and its depth is keyed along the move): the band then follows it through a push-in."""
    m, lens = cam.view(a)
    far = [-(m.inverted() @ o.matrix_world.translation).z for o in bpy.context.scene.objects if "hud_cap" in o]
    depth = max(far) * 1.04
    fh = 1.0 if root else depth * seq.SENSOR_H / lens
    mat = bpy.data.materials.new("top_shade")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    nd = e2f.Nodes(nt)
    geo = nd.new("ShaderNodeSeparateXYZ")
    nt.links.new(nd.new("ShaderNodeTexCoord").outputs["Object"], geo.inputs[0])
    ramp = nd.new("ShaderNodeMapRange")
    ramp.interpolation_type = "SMOOTHSTEP"
    nt.links.new(geo.outputs["Y"], ramp.inputs["Value"])
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = low * fh, high * fh
    ramp.inputs["To Max"].default_value = strength
    mix = nd.new("ShaderNodeMixShader")
    black = nd.new("ShaderNodeEmission")
    black.inputs["Color"].default_value = (0.002, 0.003, 0.005, 1)
    nt.links.new(ramp.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    nt.links.new(black.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nd.new("ShaderNodeOutputMaterial").inputs["Surface"])
    me = bpy.data.meshes.new("top_shade")
    w, y0, y1 = 1.0 * fh, low * fh, 0.56 * fh
    me.from_pydata([(-w, y0, 0), (w, y0, 0), (w, y1, 0), (-w, y1, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new("top_shade", me), bpy.context.scene.collection)
    if root:
        o.parent, o.location = root, (0, 0, -0.03)
    else:
        o.parent, o.location = cam.rig.cam, (0, 0, -depth)
    for p in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"):
        setattr(o, p, False)
    o["hud"] = 1
    return o


def scene_a_listing(scene):
    import opsroom as ops
    seq.fix_path()
    s1, s2 = S(132), S(133)
    R = ops.build_opsroom("CONTROL")
    ops.set_value(R, "hero_page", 1.0)
    ops.set_value(R, "alarm", 1.0)                         # still day 6: the room is in its amber state
    found, small = W("found"), W("small", s2.a)
    ops.key(R, "hl", [(found - 8, 0.0), (found + 8, 1.0)])
    ops.key(R, "fix", [(small - 6, 0.0), (small + 6, 1.0)])
    ops.key(R, "phase", [(s1.a, 0.0), (s2.last, 0.05 * (s2.last - s1.a) / 30)], linear=True)

    listing, value = ops.view("CONTROL", "listing"), ops.view("CONTROL", "value")
    tx, ty, tz = listing["target"]
    start = dict(listing, az=62, dist=2.15, height=0.44, fstop=4.0, target=(tx + 0.05, ty, tz + 0.04))
    near = dict(listing, az=84, dist=1.14, target=(tx, ty, tz + 0.085))        # the screen sits under the words
    vx, vy, vz = value["target"]
    end = dict(value, az=93, dist=0.52, target=(vx + 0.015, vy, vz + 0.028))
    cam = seq.Cam(scene, "cam_132", lens=listing["lens"], fstop=5.6, clip=(0.02, 80.0)).cut(s1.a)
    cam.path([
        (s1.a, start),
        (found + 4, near),
        (s2.a - 4, dict(near, az=86, dist=1.07)),
        (small - 10, end),
        (s2.last, dict(end, az=95, dist=end["dist"] * 0.93)),
    ])
    bar = hud.daybar(cam, scene, s1.a, s2.b, 6, tag="SCENARIO", edge=0.05)
    hud.words(cam, s1.a + 20, s1.text, W("they've"), hide=s1.b, cut=True, bar="SCENARIO", edge=0.05, follow=True, y=0.31)
    hud.words(cam, s2.last, s2.text, W("fix", s2.a), hide=s2.b, cut=True, edge=0.06, follow=True, x=0.34, y=0.35)
    top_shade(cam, s1.a + 40, root=bar["root"])
    hud.check(scene)


# ============================================================================= a_fix: shots 134, 136


def project(cam, frame, p):
    """(x, y) of a world point in the picture, in frame heights from the middle, and its depth."""
    m, lens = cam.view(frame)
    q = m.inverted() @ p
    fh = -q.z * seq.SENSOR_H / lens
    return q.x / fh, q.y / fh, -q.z


def hidden_by_earth(cam, frame, p):
    m, _ = cam.view(frame)
    o = m.translation
    d = p - o
    t = max(0.0, min(1.0, -o.dot(d) / d.dot(d)))
    return (o + d * t).length < 10.0


def scene_a_fix(scene):
    import orbit
    seq.fix_path()
    s1, s2 = S(134), S(136)
    C = orbit.build_orbit("GPS", t0=s1.a)
    orbit.all_state(C, 0, orbit.GRAY, 0)

    whole = orbit.view_pose("GPS", "whole")
    cam1 = seq.Cam(scene, "cam_134", lens=whole["lens"], clip=orbit.CLIP).cut(s1.a)
    cam1.drift(s1.a, s1.last, dict(whole, dist=whole["dist"] * 0.97), seq.nudge(dict(whole, dist=whole["dist"] * 0.85), orbit=6))
    o0 = orbit.orbit_pose("GPS", "whole", 34)
    cam2 = seq.Cam(scene, "cam_136", lens=o0["lens"], clip=orbit.CLIP).cut(s2.a)
    cam2.drift(s2.a, s2.last, dict(o0, dist=o0["dist"] * 0.80), seq.nudge(dict(o0, dist=o0["dist"] * 0.73), orbit=7))

    # 134: beam after beam from Colorado, one every few frames
    first = orbit.above(C, s1.a)[:9]
    orbit.beams(C, first, s1.a + 2, s1.last, hold=9, rise=7, state=orbit.WHITE, fade=4)
    orbit.pings(C, [(s1.a, 0.0), (s1.last, 0.0)], which=first[:1])

    # 136: the ones still dark when the shot begins are picked among those the camera sees well
    seen = []
    for i in range(C["n"]):
        if i in first:
            continue
        p = orbit.sat_at(C, i, s2.a + 40)
        x, y, depth = project(cam2, s2.a + 40, p)
        if abs(x) < 0.72 and -0.24 < y < 0.27 and not hidden_by_earth(cam2, s2.a + 40, p):
            seen.append((depth, i))
    last = [i for _, i in sorted(seen)][:9]
    between = s1.b + 60                                    # while shot 135 is on the screen
    for i in range(C["n"]):
        if i not in last and i not in first:
            orbit.key_state(C, i, between, orbit.WHITE, 0)
    above = set(orbit.above(C, s2.a))
    for k, i in enumerate(last):
        f = s2.a + 8 + round(k * 46 / max(1, len(last) - 1))
        if i in above:
            orbit.beam(C, i, f - 7, f + 8, rise=7, fall=7)
        orbit.pulse(C, i, f, 20)
        orbit.key_state(C, i, f, orbit.WHITE, 6)
    print("a_fix: beamed", len(first), "last dark", len(last))

    hud.words(cam1, s1.a + 30, s1.text, W("sending", s1.a), hide=s1.b, cut=True, edge=0.05, follow=True)
    hud.words(cam2, s2.a + 60, s2.text, W("afternoon's", s2.a) - 6, hide=s2.b, cut=True, edge=0.05, follow=True)
    hud.check(scene)


# ============================================================================= a_fix15: shot 135

RING_R, RING_TILT = 24.0, 64.0


def scene_a_fix15(scene):
    import orbit
    import orbit_parts as OP
    import magneto as MG
    seq.fix_path()
    s = S(135)
    C = orbit.build_orbit("GPS", t0=s.a)
    for o in list(C["sats"]) + [C["rings"]]:               # the full constellation gives way to one ring of fifteen
        bpy.data.objects.remove(o)

    base = orbit.view_pose("GPS", "whole")
    a = math.radians(-base["az"])
    out = Vector((base["dist"] * math.cos(a), base["dist"] * math.sin(a), base["height"]))
    f = (Vector(base["target"]) + out).normalized()        # from the Earth toward the camera
    right = Vector((0, 0, 1)).cross(f).normalized()
    up = f.cross(right)
    t = math.radians(RING_TILT)
    vert = up * math.cos(t) - f * math.sin(t)              # the ring's second axis: its lower half comes to the front
    front = -vert

    ring = e2f.empty("ring15", col=C["col"])
    basis = Matrix((right, vert, right.cross(vert))).transposed()
    ring.rotation_euler = basis.to_euler()
    spin = e2f.empty("ring15_spin", col=C["col"])
    spin.parent = ring
    for fr in (s.a, s.last):
        e2f.key(spin, "rotation_euler", fr, math.radians(0.7 * (fr - s.a) / 30), 2)

    sun = Vector(C["earth"]["sun_dir"]).normalized()
    sats, logs = [], []
    for i in range(15):
        u = math.radians(90.0 - 24.0 * i - 8.0)             # from the top, clockwise
        local = Vector((math.cos(u), math.sin(u), 0)) * RING_R
        z = (basis @ local).normalized()
        y = z.cross(sun).normalized()
        if y.dot(right.cross(vert)) < 0:
            y = -y
        x = y.cross(z)
        me = OP.sat_mesh(f"sat15_{i}", "GPS", math.atan2(sun.dot(x), sun.dot(z)))
        ob = e2f.link(bpy.data.objects.new(f"sat15_{i}", me), C["col"])
        ob.parent = spin
        ob.matrix_local = Matrix.LocRotScale(local, basis.transposed() @ Matrix((x, y, z)).transposed(), Vector((1.0,) * 3))
        a0, o0 = orbit.LEVELS[orbit.AMBER]
        ob.color = (a0, o0, 0.0, 0.0)
        sats.append(ob)
        logs.append({0: [(-1e9, a0)], 1: [(-1e9, o0)]})
    C["sats"], C["log"], C["n"] = sats, logs, 15

    m = OP.ring_material("ring15_line", (0.42, 0.68, 1.0), 0.55, (40.0, 190.0, 0.45))
    a_ = np.radians(np.linspace(0, 360, 361))
    loop = np.stack([np.cos(a_), np.sin(a_), 0 * a_], 1) * RING_R
    line = MG.lines("ring15_line", loop[None], OP.RING_R, m, C["col"], parent=spin, sides=8)
    line.visible_shadow = False

    # one after another, from "re-uploaded" to the end of "a half"
    a0, a1 = W("re-uploaded", s.a) - 22, W("half", s.a) + 4
    for i in range(15):
        fr = round(a0 + (a1 - a0) * i / 14)
        orbit.key_state(C, i, fr, orbit.WHITE, 6)
        orbit.pulse(C, i, fr, 18)

    lens = 35
    d = RING_R / 0.43 * lens / seq.SENSOR_H
    target = up * -1.6
    p0 = seq.look(target + (f * 1.04 + right * 0.16 + up * 0.02).normalized() * d * 1.04, target, lens=lens)
    p1 = seq.look(target + (f * 1.0 - right * 0.12 + up * 0.08).normalized() * d * 0.93, target, lens=lens)
    cam = seq.Cam(scene, "cam_135", lens=lens, clip=orbit.CLIP).cut(s.a)
    cam.drift(s.a, s.last, p0, p1)
    hud.words(cam, s.a + 140, s.text, [W("2016", s.a), W("2016", s.a), W("fifteen", s.a)], hide=s.b, cut=True, tagline=True, edge=0.05, follow=True, y=0.42)
    hud.check(scene)


# ============================================================================= a_back: shot 137


def scene_a_back(scene):
    import orbit
    seq.fix_path()
    s = S(137)
    week = s.beats[0]
    C = orbit.build_orbit("GPS", t0=s.a)
    up = C["up"]
    order = orbit.near_order(C, up, s.a)
    for i in order:
        orbit.flag(C, i, None)                              # every satellite starts with its flag standing

    whole = orbit.view_pose("GPS", "whole")
    close = orbit.sat_pose(C, up, s.a, dist=17.0, x=-0.55, earth_x=0.58, y=-0.10, rise=8)
    drop = W("flags", s.a)
    close1 = orbit.sat_pose(C, up, drop + 14, dist=20.0, x=-0.50, earth_x=0.52, y=-0.08, rise=8)
    far = dict(whole, dist=whole["dist"] * 0.80)
    end = seq.nudge(dict(whole, dist=whole["dist"] * 0.74), orbit=9)
    if abs(far["az"] - close["az"]) > 180:
        turn = 360 if close["az"] > far["az"] else -360
        far["az"] += turn
        end["az"] += turn
    cam = seq.Cam(scene, "cam_137", lens=35, clip=orbit.CLIP).cut(s.a)
    cam.path([(s.a, close), (drop + 14, close1), (W("back", s.a) + 8, far), (s.last, end)])
    orbit.face(C, [(s.a, cam)])

    # the near flag drops on "flags", the others follow outward round the rings
    orbit.flags_down(C, drop, drop + 9, order=order[:1])
    orbit.flags_down(C, drop + 14, W("back", s.a) + 14, order=order[1:])
    for k, i in enumerate(order):
        orbit.pulse(C, i, drop + 12 + round(k * 2.2), 16, 0.8)
    orbit.pings(C, [(s.a, 0.0), (W("off", s.a) + 8, 0.0), (W("gps", s.a) + 4, 0.65), (s.last, 0.65)])

    bar = hud.daybar(cam, scene, s.a, s.b, 7, tag="SCENARIO", all_lit=week.f, edge=0.05, cap=0.046)
    hud.words(cam, W("gps", s.a) + 10, s.text, W("gps", s.a), hide=week.f - 2, cut=True, bar="SCENARIO", edge=0.05, follow=True, y=0.29)
    # on the beat the bar comes to the middle of the upper frame, large, all eight pips lit
    cap, x0, y0 = 0.046, -0.82, 0.435                    # the same cap as the bar above
    wide = hud.line_width("SCENARIO", cap) + 0.75 * cap + hud.line_width("DAY 7 · MONDAY", cap)
    size = min(2.1, 0.80 * 16 / 9 / wide)
    group = bar["group"]
    for fr, loc, k in ((week.f - 6, (x0, y0, 0), 1.0), (week.f + 9, (-wide * size / 2, 0.24, 0), size), (s.last, (-wide * size * 1.03 / 2, 0.24, 0), size * 1.03)):
        e2f.key(group, "location", fr, loc)
        e2f.key(group, "scale", fr, (k,) * 3)
    hud.words(cam, s.last, week.text, week.f + 8, hide=s.b, cut=True, edge=0.06, follow=True, y=0.055, cap=0.062)
    hud.check(scene)


# ============================================================================= a_wall: shot 138


def scene_a_wall(scene):
    import racks
    import racks_parts as rp
    seq.fix_path()
    s = S(138)
    R = racks.build_racks("WALL")
    wall = R["wall"]
    for o in wall["units"]:
        o.color = rp.STATE["dark"]
    working = [i for i in range(60) if i not in rp.FROZEN]
    rp.all_state(wall, s.a + 6, "green", only=working, fade=5, spread=W("over", s.a) - s.a - 4, seed=8)
    # the others stay dark; their padlocks come up as the narrator gets to them
    f0, f1 = W("some", s.a), W("lose", s.a) + 8
    rp.freeze_wave(wall, f0, f1)
    rp.wall_run(wall, s.a, s.last, speed=0.7)

    angle = pose((0.06, -0.1, 1.40), 66, 3.72, 0.10, lens=40, fstop=5.6)
    front = pose((0.0, -0.1, 1.40), 88, 3.90, 0.05, lens=40, fstop=5.6)
    cam = seq.Cam(scene, "cam_138", lens=40, fstop=5.6, clip=(0.05, 60.0)).cut(s.a)
    cam.drift(s.a, s.last, angle, front)
    hud.words(cam, s.last, s.text, W("except", s.a), hide=s.b, cut=True, edge=0.06, follow=True, y=0.42)
    top_shade(cam, s.a + 40, low=0.28, high=0.38, strength=0.9)
    hud.check(scene)


# ============================================================================= a_frozen: shot 139


def scene_a_frozen(scene):
    import racks
    import racks_parts as rp
    seq.fix_path()
    s = S(139)
    R = racks.build_racks("BENCH3")
    recv = R["recv"][2]
    hit = W("choked", s.a)
    rp.show_page(recv, [(0, "frozen"), (hit, "error")])
    rp.blink(recv, hit, s.last, period=12)

    p0 = pose((0.385, -0.22, 1.035), 103, 1.28, 0.16, lens=50, fstop=2.8)
    p1 = pose((0.395, -0.22, 1.025), 94, 1.08, 0.12, lens=50, fstop=2.8)
    cam = seq.Cam(scene, "cam_139", lens=50, fstop=2.8, clip=(0.03, 60.0)).cut(s.a)
    cam.drift(s.a, s.last, p0, p1)
    hud.words(cam, s.last, s.text, hit - 4, hide=s.b, cut=True, edge=0.06, follow=True, y=0.42)
    hud.check(scene)


SCENES = [
    seq.Scene("a_listing", (132, 133), scene_a_listing, "STATION"),
    seq.Scene("a_fix", (134, 136), scene_a_fix, "SPACE"),
    seq.Scene("a_fix15", (135,), scene_a_fix15, "SPACE"),
    seq.Scene("a_back", (137,), scene_a_back, "SPACE"),
    seq.Scene("a_wall", (138,), scene_a_wall, "BENCH"),
    seq.Scene("a_frozen", (139,), scene_a_frozen, "BENCH"),
]

if __name__ == "__main__":
    seq.parts_main(8)
