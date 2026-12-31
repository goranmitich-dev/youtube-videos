"""GPS Down (video 17, photoreal remake), chapter 2 "How GPS really works", part a: shots 12-18, video frames 1706-2778
(chapter-local 0-1072).

Frames here are chapter-local (0 = video frame 1706; see seq.py). Five scenes, one .blend each:
  a_rings    SPACE  the six rings round the Earth, a height scale from the ground to a ring    shot 12 (showpiece)
  a_sat      SPACE  the satellite: in to the window with the atomic clock (13); the signal's
                    rings going down to the whole Earth, two lines riding on them (14)         shots 13, 14 (showpieces)
  a_fix      TABLE  the city model: four pulses, four stopwatches, four rings and one crossing
                    (15); one clock is nudged and the crossing slides off the street (17)      shots 15, 17 (showpieces)
  a_ruler    BENCH  a pulse of light crosses the one-foot ruler                                shot 16
  a_sat2     SPACE  the satellite turning over North America; the beam comes up from Colorado  shot 18

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch02.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch02 --stills --scene a_rings --jobs 1

Built here and not in a set module: the height scale (height_scale), the words that ride on a ring (ride_ring), the
second Earth and second light rig of a_sat (each shot has its own; they change on the cut), the beam and the point of
light over Colorado at the close-up satellite's scale (long_beam, a_sat2).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
import hud  # noqa: E402

CH = seq.chapter(2)
S = CH.shot
W = CH.W


# ============================================================================= helpers


def broken(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def shifted(p, x=0.0, y=0.0):
    """The same pose with its target standing at (x, y) in the picture (fractions of the frame height from the middle):
    camera and target move sideways together."""
    a = math.radians(p["az"])
    d = Vector((-math.cos(a) * p["dist"], math.sin(a) * p["dist"], -p["height"]))
    fh = d.length * seq.SENSOR_H / (p.get("lens") or 35)
    f = d.normalized()
    r = f.cross(Vector((0, 0, 1))).normalized()
    u = r.cross(f)
    return dict(p, target=tuple(Vector(p["target"]) - r * x * fh - u * y * fh))


def spans(objs, a, b):
    """Render these objects only on frames a..b-1 (hidden before a, also when a is 0 or earlier)."""
    for o in objs:
        for k in [o] + list(o.children_recursive):
            for p in ("hide_render", "hide_viewport"):
                if a > 0:
                    e2f.key(k, p, a - 1, True)
                e2f.key(k, p, max(a, 0), False)
                e2f.key(k, p, b, True)


# ============================================================================= shot 12: the rings


def height_scale(cam, r0, r1, f0, f1, col):
    """A thin measure from the ground (r0) out to a ring (r1), to the left of the Earth in the picture. It turns with the
    camera, so it always lies flat in the picture. It draws itself out over f0..f1."""
    hold = e2f.empty("scale_hold", (0, 0, 0), col)
    c = hold.constraints.new("COPY_ROTATION")
    c.target = cam.rig.cam
    mat = seq.flat_mat("scale_face", (1.0, 0.80, 0.42), 1.5)
    L = r1 - r0

    def bar(name, size, at, parent):
        o = e2f.box(name, size, at, col, mat, bevel=0)
        o.parent = parent
        return seq.camera_only(o)

    root = e2f.empty("scale_root", (-r0, 0, 0), col)
    root.parent = hold
    grow = e2f.empty("scale_grow", (0, 0, 0), col)
    grow.parent = root
    bar("scale_line", (L, 0.36, 0.02), (-L / 2, 0, 0), grow)
    seq.keys(grow, "scale", [(f0, (0.001, 1, 1)), (f1, (1, 1, 1))])
    e2f.visible(grow, f0, None)
    seq.appear(bar("scale_foot", (0.26, 3.2, 0.02), (0, 0, 0), root), f0, 6)
    for i in range(1, 5):
        seq.appear(bar(f"scale_tick{i}", (0.18, 1.3, 0.02), (-L * i / 5, 0, 0), root), int(f0 + (f1 - f0) * (0.12 + 0.76 * i / 5)), 5)
    seq.appear(bar("scale_head", (0.26, 3.2, 0.02), (-L, 0, 0), root), f1 - 3, 6)
    return root


def scene_a_rings(scene):
    import orbit
    s = S(12)
    C = orbit.build_orbit("GPS", t0=s.a)
    mid = 0.33                                             # the Earth's middle in the picture

    def at(lat, lon, dist, x, y):
        return shifted(orbit._screen(lat, lon, dist, 35), x, y)

    cam = seq.Cam(scene, "cam_12", lens=35, clip=orbit.CLIP)
    cam.cut(s.a)
    cam.path([(s.a - 6, at(30, -108, 92, 0.22, -0.02)), (s.a + 74, at(15, -88, 158, mid, 0.03)), (s.last + 24, at(9, -72, 163, mid, 0.03))])
    text = s.text.split(" · ")
    hud.words(cam, s.last, text[0], W("thirty"), hide=s.b, cut=True, x=-0.82, y=0.38, align="LEFT")
    height_scale(cam, orbit.RE * 1.01, orbit.KINDS["GPS"]["r"], W("twelve") - 4, W("miles"), C["col"])
    tip = mid - orbit.KINDS["GPS"]["r"] / (163 * seq.SENSOR_H / 35)
    hud.words(cam, s.last, text[1], W("twelve"), hide=s.b, cut=True, x=tip - 0.035, y=0.03, align="RIGHT")
    hud.check(scene)


# ============================================================================= shots 13, 14: the satellite, its clock, its signal


def ride_ring(cam, X, k, body, a, b, name, gap=0.045, cap=0.048):
    """A line of words that rides on the right end of signal ring k, always the same size in the picture."""
    import gpssat
    from bpy_extras.object_utils import world_to_camera_view
    scene = bpy.context.scene
    depth = 4.0
    hold = e2f.empty(name + "_hold", (0, 0, -depth))
    hold.parent = cam.rig.cam
    pts = []
    for f in list(range(a, b, 6)) + [b]:
        m, lens = cam.view(f)
        fh = depth * seq.SENSOR_H / lens
        c, r = gpssat.ring_at(X, k, gpssat.phase_at(X, f))
        best = None
        for i in range(720):                               # the ring's right end in the picture
            t = 2 * math.pi * i / 720
            v = world_to_camera_view(scene, cam.rig.cam, c + Vector((r * math.cos(t), r * math.sin(t), 0)))
            x, y = (v.x - 0.5) * 16 / 9, v.y - 0.5
            if best is None or x > best[0]:
                best = (x, y)
        print("RIDE", name, f, [round(q, 3) for q in best])
        pts.append((f, ((best[0] + gap) * fh, best[1] * fh, -depth)))
    seq.keys(hold, "location", pts, linear=True)
    m, lens = cam.view(a)
    fh = depth * seq.SENSOR_H / lens
    t = seq._crisp_line(name, body, cap / 0.516 * fh, None, None, "LEFT", 0.05)
    t.parent, t.rotation_euler = hold, (0, 0, 0)
    seq.appear(t, a)
    seq.cut_off(t, b)
    return t


def scene_a_sat(scene):
    import craft
    import gpssat
    a, b = S(13), S(14)
    R = gpssat.build_gpssat("SIGNAL", scene, earth=False, clock=True)
    sat, X, col = R["sat"], R["signal"], R["col"]
    # each shot has its own light and its own Earth
    sun = gpssat.SUN["CLOCK"]
    low = craft.light_rig(col, (0, 0, 0), 2.6, sun, power=3.6, fill=0.40, card=0.34, rim=0.35)
    keep = next(c for c in bpy.data.collections if c.name.endswith("_no_cards"))
    for nm, li in low.items():
        if "card" in nm:
            li.light_linking.receiver_collection = keep
    E13 = gpssat.place_earth(col, "near", sun, away_az=24.0, lat_lon=(14.0, -84.0), lean=26.0)
    E14 = gpssat.place_earth(col, "far", R["sun_dir"], away_az=24.0, lat_lon=(22.0, -88.0))
    spans(list(low.values()) + [E13["globe"], E13["clouds"], E13["air"]], a.a, a.b)
    spans(list(R["lights"].values()) + [E14["globe"], E14["clouds"], E14["air"], X["object"]], b.a, b.b + 1)

    # 13: from the whole craft in to the window
    p0 = dict(target=(0.0, 0.0, -0.35), az=44, dist=10.5, height=2.3, lens=35, fstop=16.0)
    p1 = dict(target=(0.75, 0.02, -0.10), az=17, dist=3.75, height=0.50, lens=40, fstop=8.0)
    cam = seq.Cam(scene, "cam_13", lens=35, fstop=16.0, clip=gpssat.CLIP)
    cam.cut(a.a)
    cam.path([(a.a - 8, shifted(p0, 0.14, 0.05)), (a.last + 14, shifted(p1, 0.46, 0.04))])
    f = W("atomic")
    gpssat.key_clock(sat, [(a.a, 0.35), (f - 6, 0.45), (f + 10, 1.15), (f + 34, 0.85), (f + 52, 1.12), (f + 76, 0.85), (f + 94, 1.12), (a.b - 1, 0.9), (a.b, 0.8)])
    hud.words(cam, a.last, broken(a.text, "ATOMIC CLOCKS", "ON BOARD"), [f, f + 5], hide=a.b, cut=True, x=-0.82, y=0.36, align="LEFT", edge=0.05)

    # 14: down along the rings to the Earth
    gpssat.key_signal(X, b.a, b.b, speed=1.0, start=5.0)
    q0 = gpssat.view_pose("SIGNAL", "along")
    q0.update(az=30)
    q1 = seq.nudge(q0, push=0.07, orbit=-13)
    cam = seq.Cam(scene, "cam_14", lens=24, clip=gpssat.CLIP)
    cam.cut(b.a)
    cam.drift(b.a, b.last, shifted(q0, -0.34, 0.03), shifted(q1, -0.34, 0.03))
    one, two = b.text.split(" · ")
    f1, f2 = W("this", b.a), W("this", W("and", b.a))
    ph = gpssat.phase_at(X, f1)
    k1 = math.floor(ph) - 1
    ride_ring(cam, X, k1, one, f1, b.b, "ride_one")
    ride_ring(cam, X, k1 + 2, two, f2, b.b, "ride_two")
    hud.check(scene)


# ============================================================================= shots 15, 17: the position fix on the city model


def scene_a_fix(scene):
    import phone
    C = phone.city(phone._room())
    a, b = S(15), S(17)

    def v(name, **kw):
        t, az, dist, h, lens, fstop = phone.view(name)
        return dict(dict(target=t, az=az, dist=dist, height=h, lens=lens, fstop=fstop), **kw)

    # ---- 15
    go = W("hears") - 4
    where = W("where", a.a)
    land = [W("compares") + d for d in (6, 24, 42, 15)]      # each at its own time
    phone.key_signals(C, go, land)
    for i, f in enumerate(land):
        phone.set_ring(C, i, 0.0, f + 2)
        phone.set_ring(C, i, 1.0, W("works") + 4 + 6 * i)
    phone.set_dim(C, 1.0, W("message"))
    phone.set_dim(C, 0.5, W("works"))
    phone.set_fix_dot(C, 0.0, where - 8)
    phone.set_fix_dot(C, 1.0, where + 4)
    cam = seq.Cam(scene, "cam_15", lens=50, fstop=5.6, clip=(0.02, 60.0))
    cam.cut(a.a)
    cam.path([(a.a - 4, shifted(v("signals", az=70, dist=1.62, height=0.50, fstop=5.6), 0.27, -0.09)),
              (W("compares") + 10, shifted(v("signals", az=88, dist=1.52, height=0.66, fstop=5.6), 0.27, -0.09)),
              (a.last + 16, shifted(v("rings", az=100, dist=1.14, height=1.05), 0.28, -0.11))])
    hud.words(cam, a.last, a.text, [W("four"), W("when"), where], hide=a.b, cut=True, ink=True, edge=0.05, x=-0.82, y=0.42, gap=1.5, align="LEFT")

    # ---- 17: the same model, everything arrived; satellite 3's stopwatch jumps, its ring grows, the crossing slides
    for i in range(4):
        phone.set_ring(C, i, 1.0, b.a)
    nud, sl = W("clock", b.a), W("you're", b.a)
    turn = 0.82 * (land[3] - go) / (max(land) - go)
    phone.set_watch(C, 3, turn, nud - 2)
    phone.set_watch(C, 3, turn + 0.10, nud + 5)
    for fn, pts in ((phone.set_warn, [(nud - 2, 0.0), (nud + 6, 1.0)]),
                    (phone.set_nudge, [(nud + 4, 0.0), (nud + 42, 1.0), (sl, 1.0), (sl + 30, 0.0)]),
                    (phone.set_fix, [(sl, 0.0), (sl + 30, 1.0)])):
        for f, x in pts:
            fn(C, x, f)
    cam = seq.Cam(scene, "cam_17", lens=50, fstop=5.6, clip=(0.02, 60.0))
    cam.cut(b.a)
    w = C["watches"][3]["root"] if "root" in C["watches"][3] else None
    bpy.context.view_layer.update()
    at = tuple(w.matrix_world.translation) if w else (0.36, -0.09, 0.205)
    cam.path([(b.a - 4, shifted(dict(target=at, az=74, dist=0.60, height=0.20, lens=50, fstop=8.0), 0.22, -0.02)),
              (nud + 8, shifted(dict(target=at, az=80, dist=0.66, height=0.30, lens=50, fstop=8.0), 0.22, -0.02)),
              (nud + 32, shifted(v("rings", az=92, dist=0.84, height=1.06), 0.0, -0.12)),
              (b.last + 20, shifted(v("rings", az=99, dist=0.74, height=0.96, target=(-0.02, -0.165, 0.02)), 0.0, -0.12))])
    hud.words(cam, b.last, broken(b.text, "1 MILLIONTH OF A SECOND", "= 1,000 FEET OFF"), [W("millionth"), W("thousand", b.a)], hide=b.b, cut=True, ink=True, edge=0.05, y=0.38)
    hud.check(scene)


# ============================================================================= shot 16: light crosses a foot


def scene_a_ruler(scene):
    import clocks
    import clocks_parts as cp
    s = S(16)
    C = clocks.build_clocks("RULER")
    a, b = W("covers"), W("billionth") + 6
    cp.pulse(C["ruler"], a, b)
    cp.text_steps(C["counter"]["display"], [(0, "0.000000000"), (b, "0.000000001")])
    _, tgt, az, dist, h, lens, fstop = clocks.VIEWS["RULER"][0]
    p = dict(target=tgt, az=az, dist=dist, height=h, lens=lens, fstop=fstop)
    cam = seq.Cam(scene, "cam_16", lens=lens, fstop=fstop)
    cam.cut(s.a)
    cam.drift(s.a, s.last, shifted(dict(p, az=97, dist=0.76, height=0.30), 0, -0.155), shifted(dict(p, az=84, dist=0.69, height=0.27), 0, -0.155))
    hud.words(cam, s.last, broken(s.text, "1 BILLIONTH OF A SECOND", "= ABOUT 1 FOOT"), [W("billionth"), b], hide=s.b, cut=True, edge=0.05, y=0.43, gap=1.5)
    hud.check(scene)


# ============================================================================= shot 18: told from the ground


def long_beam(name, p0, p1, eye, col, k=1.0):
    """orbit.py's beam, from p0 (the ground) to p1 (the satellite), for a camera at `eye` close to the satellite: it is as
    wide in the picture at the far end as at the near one, and its packets are evenly spaced there. Seen that nearly end-on a
    tube has no side that faces the camera, so these are flat ribbons turned to `eye`; the attribute "across" (-1..1) stands in
    for the roundness. Key color[0] 0..1 to run it up."""
    import numpy as np
    import magneto as MG
    import orbit_parts as OP
    p0, p1, eye = Vector(p0), Vector(p1), Vector(eye)
    side = (p1 - p0).cross(eye - p1).normalized()
    z0, z1 = (p0 - eye).length, (p1 - eye).length
    co, faces, along, layer, across = [], [], [], [], []
    rows, n = 129, 9
    for lay, r in ((1, 0.34), (0, 0.045), (2, 0.15)):
        base = len(co)
        for j in range(rows):
            q = j / (rows - 1)
            c = p0.lerp(p1, q * z0 / (q * z0 + (1 - q) * z1))       # even steps in the picture
            c = c + (eye - c) * (0.0008 * lay)                    # the layers do not touch
            w = r * (c - eye).length / 94.0 * k
            for i in range(n):
                x = 2 * i / (n - 1) - 1
                co.append(tuple(c + side * x * w))
                along.append(q), layer.append(lay), across.append(x)
        faces += [(base + j * n + i, base + j * n + i + 1, base + (j + 1) * n + i + 1, base + (j + 1) * n + i) for j in range(rows - 1) for i in range(n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(co, [], faces)
    for nm, v in (("along", along), ("layer", layer), ("across", across)):
        me.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", np.array(v, np.float32))

    def roundness(nd):
        x = MG._attr(nd, "across").outputs["Fac"]
        return nd.math("SQRT", nd.math("MAXIMUM", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", x, x)), 0.0))

    keep, MG._facing = MG._facing, roundness                      # the same beam material, on flat ribbons
    try:
        me.materials.append(OP.beam_material(name + "_mat"))
    finally:
        MG._facing = keep
    o = MG.ghost(e2f.link(bpy.data.objects.new(name, me), col))
    o.color = (0, 0, 1, 1)
    return o


def lamp_only(lamp, objs, state):
    """The lamp lights only these objects (INCLUDE), or all but these (EXCLUDE)."""
    c = bpy.data.collections.new(lamp.name + "_link")
    for o in objs:
        c.objects.link(o)
    for q in c.collection_objects:
        q.light_linking.link_state = state
    lamp.light_linking.receiver_collection = c


def scene_a_sat2(scene):
    import earth
    import spacekit
    import gpssat
    import orbit
    s = S(18)
    told = s.beats[0]
    R = gpssat.build_gpssat("HERO", scene, earth=False, flag=False, pop=False)
    sat, col = R["sat"], R["col"]
    dusk = (-0.55, 0.62, 0.30)                              # on the ground it is dusk; the satellite still stands in the sunlight
    E = gpssat.place_earth(col, "near", dusk, away_az=35.0, lat_lon=(24.0, -113.0), lean=27.0, cover=0.26)
    ground = [E["globe"], E["clouds"], E["air"]]
    lamp_only(R["lights"]["craft_sun" if "craft_sun" in R["lights"] else "sun"], ground, "EXCLUDE")
    lamp_only(spacekit.sunlight(col, dusk, 4.4, name="ground_sun"), ground, "INCLUDE")
    bpy.context.view_layer.update()
    site = E["root"].matrix_world @ earth.latlon(*orbit.COLORADO, 0.4, (0, 0, 0), gpssat.EARTH_R)
    for f, z in ((s.a, -16.0), (s.last, 20.0)):
        gpssat._keyrot(sat["root"], f, (0, 0, math.radians(z)))
    seq.set_linear(sat["root"], None, "rotation_euler")
    p0 = dict(target=(0.0, 0.0, -0.4), az=46, dist=13.6, height=5.6, lens=35, fstop=None)
    p1 = dict(p0, az=33, dist=12.6, height=5.9)
    cam = seq.Cam(scene, "cam_18", lens=35, clip=gpssat.CLIP)
    cam.cut(s.a)
    cam.drift(s.a, s.last, shifted(p0, -0.34, 0.09), shifted(p1, -0.34, 0.09))
    eye = cam.view(told.f + 20)[0].translation
    beam = long_beam("told_beam", site, (0, 0, -1.9), eye, col, k=1.6)
    beam.color[2] = 1.4                                   # over land, not black space: brighter
    up = told.f + 3
    for f, v in ((up, 0.0), (up + 14, 1.0)):
        orbit._chan(beam, 0, f, v)
    e2f.visible(beam, up, None)
    glow = orbit._site({"extras": {}, "col": col})
    glow.location = site
    glow.scale = (7.0,) * 3
    for f, v in ((told.f - 8, 0.0), (told.f, 1.8), (told.f + 12, 1.2), (s.b, 1.3)):
        orbit._chan(glow, 2, f, v)
    hud.words(cam, told.f - 10, broken(s.text, "THE PART", "NOBODY", "TELLS YOU"), [W("part"), W("part") + 5, W("part") + 10], hide=told.f - 2, x=0.82, y=0.40, align="RIGHT", follow=True, edge=0.05)
    hud.words(cam, s.last, told.text, told.f, hide=s.b, cut=True, x=0.82, y=0.40, align="RIGHT", follow=True, edge=0.05)
    hud.check(scene)


SCENES = [
    seq.Scene("a_rings", (12,), scene_a_rings, "SPACE"),
    seq.Scene("a_sat", (13, 14), scene_a_sat, "SPACE"),
    seq.Scene("a_fix", (15, 17), scene_a_fix, "TABLE"),
    seq.Scene("a_ruler", (16,), scene_a_ruler, "BENCH"),
    seq.Scene("a_sat2", (18,), scene_a_sat2, "SPACE"),
]

if __name__ == "__main__":
    seq.parts_main(2)
