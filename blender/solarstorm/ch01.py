"""Solar Superstorm (video 16, photoreal remake), chapter 1 "Tomorrow, a little after ten": shots 1-8, video frames 0-1316.

Frames here are chapter-local (the chapter starts at video frame 0; see seq.py). Eight scenes, one .blend each:
  sun_flash      SPACE, sun.py FLASH: close on the spots, the patch flashes white         shot 1 (showpiece)
  earth_day      SPACE, magneto.py RADIO: the wash crosses the day side, the radio dies   shot 2
  sun_lift       SPACE, sun.py LIFT: the same Sun, the cloud lifts off and swells         shot 3 (showpiece)
  sun_cloud      SPACE, sun.py CLOUD: far back, the cloud leaves; the camera eases back   shot 4 (showpiece)
  desk_scenario  DESK, forecast.py: the SCENARIO card, six REAL tags turn over            shot 5
  earth_night    SPACE, earth.py NIGHT_NA with craft.py: Quebec goes dark, then the camera
                 tilts up to satellites falling and burning above the edge                shot 6 (showpiece)
  field_dawn     TOWN, land.py FIELD_DAWN: the tractor draws a row that wanders           shot 7 (showpiece)
  sun_limb       SPACE, sun.py LIMB: loops on the Sun's edge, under the 2D title          shot 8 (title card)

(The storyboard has shots 1 and 3 in one scene. They are two here because only shot 3 needs the cloud's volume, which
would slow down every frame of shot 1. It is the same Sun.)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch01.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch01 --stills --jobs 1              # every shot's key frames
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch01 --stills --shot 6 --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line, and a long part is broken at a space. In SPACE
and TOWN they are crisp letters that ride with the camera; at the DESK they are paper slips. Shot 8 has no words here.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(1)
S = CH.shot
W = CH.W

GOLD = (0.95, 0.72, 0.25)                                  # REAL
PALE = (0.62, 0.80, 1.0)                                   # SCENARIO
SMALLEST = 0.092                                           # no line is set smaller: its capitals are then 49 px high at 1080p


# ============================================================================= helpers


def smooth(t, a=0.0, b=1.0):
    """Smoothstep from 0 at a to 1 at b."""
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mix(p, q, k):
    return tuple(a + (b - a) * k for a, b in zip(p, q))


def mixp(p, q, k):
    """Between two poses."""
    out = {"target": mix(p["target"], q["target"], k), "fstop": p.get("fstop")}
    for n in ("az", "dist", "height", "lens"):
        out[n] = p[n] + (q[n] - p[n]) * k
    return out


def run(cam, a, b, fn, step=4):
    """A camera led by a function: fn(t) -> a pose, t = 0..1 over frames a..b. Unlike Cam.path() it already moves on its
    first frame and still moves on its last."""
    fs = list(range(a, b + 1, step))
    if fs[-1] != b:
        fs.append(b)
    for f in fs:
        cam.key(f, fn((f - a) / (b - a)))
    for idb in cam._ids():
        for fc in seq.fcurves(idb):
            for k in fc.keyframe_points:
                k.handle_left_type = k.handle_right_type = "AUTO"
            fc.update()
    return cam


def words(cam, frame, lines, x, y, size, depth, col, name, hide=None, small=0.78, gap=1.26, align="LEFT", edge=0.05):
    """Mid-air words riding with the camera. lines: [(text, frame it appears, color or None)], one under another, the
    first at full size, the rest `small` times it. The colored first line (SCENARIO, REAL) is a small tag line."""
    yy, prev = y, None
    for i, (body, f, color) in enumerate(lines):
        s = size * (small if color else 1.0) if any(c for _, _, c in lines) else size * (1.0 if i == 0 else small)
        s = max(s, SMALLEST)
        if prev is not None:
            yy -= gap * (prev + s) * 0.5
        prev = s
        mat = e2f.mat_plain(f"word_{color[0]:.2f}", color) if color else None
        seq.labels(cam, frame, [body], [f], hide=hide, x=x, y=yy, size=s, depth=depth, col=col, name=f"{name}_{i}", align=align, mat=mat, follow=True, edge=edge)


def calm_surface(rate=0.9):
    """Slow the seething of the Sun's face. sun.py feeds the clock into 4D textures, and Blender multiplies that fourth
    coordinate by the texture's Scale: the finest grain (Scale 210) ran through 105 noise cells a second, so it was a new
    pattern on every frame and boiled. Here no texture of the surface runs faster than `rate` cells a second."""
    done = 0
    for mat in bpy.data.materials:
        if not mat.name.startswith("sun_surface"):
            continue
        for n in mat.node_tree.nodes:
            if n.type not in ("TEX_NOISE", "TEX_VORONOI") or not n.inputs["W"].is_linked:
                continue
            m = n.inputs["W"].links[0].from_node
            if m.type != "MATH" or m.operation != "MULTIPLY" or not m.inputs[0].is_linked or m.inputs[1].is_linked:
                continue
            top = rate / n.inputs["Scale"].default_value
            if m.inputs[1].default_value > top:
                m.inputs[1].default_value = top
                done += 1
    print("calm_surface: slowed", done, "textures")
    # sun.build_sun() now does the same itself (sun.calm_surface), so finding nothing left to slow here is normal


# ============================================================================= sun_flash: shot 1


def scene_sun_flash(scene):
    import sun
    st = sun.build_sun("FLASH")
    calm_surface()
    s = S(1)
    f0, f1 = W("flashes"), W("white")
    # a restless flicker beside the spots first, then the flash, at its height on "white"
    seq.socket_keys(st["value"]["flare"], [(0, 0.0), (22, 0.10), (40, 0.03), (62, 0.14), (82, 0.05), (f0 - 2, 0.10), (f0 + 6, 0.62), (f1, 1.0), (s.last, 0.88)])
    seq.socket_keys(st["value"]["loops"], [(0, 0.55), (f0 - 2, 0.60), (f1, 1.0), (s.last, 1.0)])
    sun.turn(st, s.a, s.last, 0.8)
    p0 = pose((-6.9, -2.0, 1.3), 86, 19.5, 0.2, lens=50)
    p1 = pose((-7.7, -3.6, 1.7), 94, 14.2, 1.3, lens=50)
    cam = seq.Cam(scene, "cam_1", lens=50, clip=sun.CLIP).cut(s.a)
    run(cam, s.a, s.last, lambda t: mixp(p0, p1, 0.7 * t + 0.3 * t * t))
    head, rest = s.text.split(" · ")
    day, hour = rest.split(", ")
    words(cam, s.a, [(head, 4, PALE), (day + ",", 10, None), (hour, W("little"), None)], -0.82, 0.38, 0.096, 1.0, st["col"], "clock", small=0.68)


# ============================================================================= earth_day: shot 2


def scene_earth_day(scene):
    import magneto
    st = magneto.build_magneto("RADIO")
    s = S(2)
    magneto.radio_out(st, W("radios"), W("daylight"), wash=1.0)
    seq.socket_keys(st["earth"]["values"]["wash_veil"], [(s.a, 1.0), (W("daylight") - 4, 1.0), (s.last, 0.45)])
    p0 = pose((-7.5, -4.0, 0.6), 62, 33.0, 9.0, lens=38)
    p1 = pose((-6.6, -3.6, 0.8), 56, 28.5, 7.0, lens=38)
    cam = seq.Cam(scene, "cam_2", lens=38, clip=magneto.CLIP).cut(s.a)
    run(cam, s.a, s.last, lambda t: mixp(p0, p1, t))
    first, second = s.text.split(" · ")
    a, b = second.split(", ")
    a1, a2 = a.split(" ")
    words(cam, s.a, [(first, W("minutes") - 2, None), (a1 + " " + a2 + ",", W("radios"), None), (b, W("daylight"), None)], -0.82, 0.37, 0.086, 1.0, st["earth"]["col"], "blackout", small=0.86)


# ============================================================================= sun_lift: shot 3


def scene_sun_lift(scene):
    import sun
    st = sun.build_sun("LIFT")
    calm_surface()
    s = S(3)
    seq.socket_keys(st["value"]["flare"], [(s.a, 0.90), (s.a + 50, 0.60), (s.last, 0.35)])
    for f in list(range(s.a, s.last, 4)) + [s.last]:
        t = (f - s.a) / (s.last - s.a)
        sun.cloud_grow(st, 0.42 + 0.58 * t, f)
    sun.turn(st, s.a, s.last, 0.8)
    p0 = pose((-8.2, -1.0, 1.8), 92, 24.0, 0.8, lens=45)
    p1 = pose((-10.0, -1.0, 2.7), 84, 31.5, 1.6, lens=45)
    cam = seq.Cam(scene, "cam_3", lens=45, clip=sun.CLIP).cut(s.a)
    run(cam, s.a, s.last, lambda t: mixp(p0, p1, t))
    words(cam, s.a, [(s.text, W("warning"), None)], -0.82, 0.38, 0.090, 1.0, st["col"], "warning")


# ============================================================================= sun_cloud: shot 4


def scene_sun_cloud(scene):
    import sun
    st = sun.build_sun("CLOUD")
    calm_surface()
    s = S(4)
    b = s.beats[0]
    seq.socket_keys(st["value"]["flare"], [(s.a, 0.20), (s.last, 0.04)])
    for f in list(range(s.a, s.last, 4)) + [s.last]:
        t = (f - s.a) / (s.last - s.a)
        sun.cloud_grow(st, 2.1 + 1.6 * t, f, away=1.0 + 9.0 * t)
    sun.turn(st, s.a, s.last, 0.6)
    p0 = pose((-9.5, -8.0, 5.5), 66, 74.0, 2.0, lens=45)
    p1 = pose((-13.5, -10.5, 8.0), 73, 100.0, 4.0, lens=45)
    p2 = pose((-16.5, -12.5, 9.5), 77, 132.0, 8.0, lens=45)
    kb = (b.f - s.a) / (s.last - s.a)

    def view(t):
        return mixp(mixp(p0, p1, t / kb), p2, smooth(t, kb - 0.06, 1.12))

    cam = seq.Cam(scene, "cam_4", lens=45, clip=sun.CLIP).cut(s.a)
    run(cam, s.a, s.last, view)
    tons, mph = s.text.split(" · ")
    words(cam, s.a, [(tons, W("billions"), None), (mph, W("five"), None)], 0.06, 0.385, 0.080, 1.0, st["col"], "tons", hide=b.f - 1, small=1.0)
    arr, hours = b.text.split(" IN ")
    words(cam, s.a, [(arr + " IN", b.f + 4, None), (hours, W("eighteen"), None)], 0.06, 0.385, 0.080, 1.0, st["col"], "hours", small=1.25)


# ============================================================================= desk_scenario: shot 5


def scene_desk_scenario(scene):
    import desk
    import desk_props as dp
    import forecast as fc
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False)
    z = D["top"] + 0.0004
    s = S(5)
    b = s.beats[0]
    c = fc.scenario_card().at(0.0, 0.0, z, 0)
    fc.set_shown(c["years"])
    # the six gold tags wait face down, and turn over one by one
    f0, f1 = W("every"), W("already")
    for i, t in enumerate(c["tags"]):
        r = t.root
        r.location.x, r.location.y = (i - 2.5) * 0.086, -0.142
        r.scale = (1.2, 1.2, 1.0)
        t["text"].scale = tuple(v * 1.45 for v in t["text"].scale)            # REAL large enough for a phone
        t["text"].location.y = 0.0085
        c["years"][i].scale = tuple(v * 1.16 for v in c["years"][i].scale)
        home = Vector(r.location)
        a = round(f0 + (f1 - f0) * i / 5)
        for k in range(7):
            q = k / 6
            e2f.key(r, "location", a + 2 * k, tuple(home + Vector((0, 0, 0.0012 * (1 - q) + 0.040 * math.sin(math.pi * q)))))
            e2f.key(r, "rotation_euler", a + 2 * k, (math.pi * (1 - smooth(q)), 0, 0))
    one = dp.paper_slip(s.text, size=0.0300, name="slip_one").at(0.0, -0.083, z + 0.0016, 0.6)
    seq.slide(one.root, W("hasn't") - 10, W("hasn't") + 4, (0.60, 0.02, 0.0))
    two = dp.paper_slip(b.text, size=0.0300, name="slip_two").at(0.0, -0.2035, z + 0.0002, -0.5)
    seq.slide(two.root, b.f - 2, b.f + 13, (-0.60, 0.02, 0.0))
    p0 = pose(*fc.view_of((0.0, -0.062, z), 0.41, 60, 95)[:4], lens=55, fstop=5.6)
    p1 = pose(*fc.view_of((0.0, -0.127, z), 0.545, 64, 88)[:4], lens=55, fstop=5.6)
    cam = seq.Cam(scene, "cam_5", lens=55, fstop=5.6, clip=(0.03, 60.0)).cut(s.a)
    kb = (b.f - s.a) / (s.last - s.a)
    run(cam, s.a, s.last, lambda t: mixp(p0, p1, 0.12 * t + 0.88 * smooth(t, kb - 0.16, kb + 0.24)))


# ============================================================================= earth_night: shot 6


FALLERS_KEY, FALLERS_FILL, FALLERS_GROW = 3.0, 1.5, 1.6    # the last: each satellite drawn larger, its place and streak unchanged
#                      # times the first version of the satellites' own light
SAT_SCALE = 0.032                                          # scene units for a meter of craft.py: far larger than life


def scene_earth_night(scene):
    import craft
    import earth
    E = earth.build_earth("NIGHT_NA")
    s = S(6)
    b = s.beats[0]
    earth.sweep_out(E, "quebec", W("blackout") + 6, W("minutes", s.a) + 5)
    seq.keys(E["root"], "rotation_euler", [(s.a, 0.0), (s.last, math.radians(-0.8))], linear=True, index=2)
    # over New England, looking north at Quebec; then the camera tilts up past the dark province to the Earth's edge
    at0, at1 = earth.latlon(38.0, -70.5, 4.0), earth.latlon(40.5, -71.0, 3.6)
    aim0, aim1 = earth.latlon(46.8, -73.5), earth.latlon(48.0, -73.5)
    up = earth.latlon(82.0, -76.0, 1.45)

    def view(t):
        k = smooth(t, 0.42, 0.76)
        at = Vector(mix(at0, at1, 0.75 * t + 0.25 * smooth(t)))
        aim = Vector(mix(aim0, aim1, t)).lerp(up, k)
        return seq.look(at, aim, lens=34)

    cam = seq.Cam(scene, "cam_6", lens=34, clip=earth.CLIP).cut(s.a)
    run(cam, s.a, s.last, view, 3)
    # the falling satellites: craft.py's flat satellites and their burn-up streaks, standing over the edge where the camera ends
    scene.cycles.transparent_max_bounces = 24
    col = e2f.collection("fallers")
    F = craft.stack(22, col, "fall", gap=3.0)
    craft.key_outcome(F, b.f - 16, s.last + 30, gap=3.0, lost=18, fall=(36.0, 21.0), climb=(12.0, 5.0), trail=17.0, width=9.0, seed=5)
    p, fh, m = cam.point(s.last, 0.25, 0.25, 3.2)
    root = F["root"]
    root.rotation_mode = "QUATERNION"
    r = m.to_3x3()
    x, z = r.col[0].normalized(), r.col[1].normalized()     # they fly to the right of the picture, the Earth below
    root.rotation_quaternion = Matrix((x, z.cross(x), z)).transposed().to_quaternion()
    root.location, root.scale = p, (SAT_SCALE,) * 3
    # light for them alone
    lit = bpy.data.collections.new("fallers_lit")
    for o in F["sats"]:
        lit.objects.link(o)
        o.visible_shadow = False
        o.scale = (FALLERS_GROW,) * 3
    # the owner asked for them brighter (2026-12-31: "too dark to make out any details"): a stronger key and a fill from the camera side
    lamp = e2f.area_light("fallers_sun", p + m.to_3x3() @ Vector((-2.0, 2.2, 2.4)), p, (0.8, 0.8), 260.0 * FALLERS_KEY, (1.0, 0.94, 0.86), col)
    fill = e2f.area_light("fallers_fill", p + m.to_3x3() @ Vector((1.2, -0.6, 3.4)), p, (1.6, 1.6), 260.0 * FALLERS_FILL, (0.82, 0.90, 1.0), col)
    for lt in (lamp, fill):
        lt.visible_camera = False
        lt.light_linking.receiver_collection = lit
    real, year, what = s.text.split(" · ")
    w1, w2 = what.split(" UNDER ")
    words(cam, s.a, [(real, s.a, GOLD), (year, s.a + 2, None), (w1, W("blackout"), None), ("UNDER " + w2, W("under"), None)], -0.82, 0.39, 0.082, 1.0, E["col"], "quebec", hide=b.f - 1)
    real, year, what = b.text.split(" · ")
    words(cam, s.a, [(real, b.f, GOLD), (year, b.f + 2, None), (what, b.f + 5, None)], -0.82, 0.39, 0.082, 1.0, E["col"], "sats")


# ============================================================================= field_dawn: shot 7


def scene_field_dawn(scene):
    import land
    st = land.build_land("FIELD_DAWN", wander=2.0)
    s = S(7)
    land.plant(st, s.a, 6.0, s.last, 20.0)
    st["tractor"]["lamps"].default_value = 40.0
    p0 = pose((15.0, 0.0, 0.9), 181, 25.0, 2.6, lens=33)
    p1 = pose((23.0, 0.3, 1.2), 173, 29.5, 5.4, lens=33)
    cam = seq.Cam(scene, "cam_7", lens=33, clip=land.CLIP).cut(s.a)
    run(cam, s.a, s.last, lambda t: mixp(p0, p1, t))
    real, year, what = s.text.split(" · ")
    words(cam, s.a, [(real, s.a, GOLD), (year, s.a + 2, None), (what, W("forgot"), None)], -0.28, 0.405, 0.092, 1.2, st["col"], "field", edge=0.06)
    # a soft warm fill from behind the camera's right, for the tractor alone: its back is in its own shadow
    T = st["tractor"]
    fill = e2f.area_light("tractor_fill", (-9.0, -5.0, 6.0), (0.0, 0.0, 1.5), (5, 4), 1100.0, (1.0, 0.86, 0.72), st["col"])
    fill.parent = T["root"]
    fill.visible_camera = False
    lit = bpy.data.collections.new("tractor_lit")
    for o in T["root"].children_recursive:
        if o.type == "MESH":
            lit.objects.link(o)
    fill.light_linking.receiver_collection = lit


# ============================================================================= sun_limb: shot 8


def scene_sun_limb(scene):
    import sun
    st = sun.build_sun("LIMB")
    calm_surface()
    s = S(8)
    seq.socket_keys(st["value"]["flare"], [(s.a, 0.10), (s.a + 70, 0.28), (s.a + 130, 0.12), (s.last, 0.24)])
    sun.turn(st, s.a, s.last, 0.8)
    p0 = pose((-1.6, 0.0, 13.0), 97, 22.0, 0.5, lens=40)
    p1 = pose((0.9, 0.0, 12.8), 84, 19.5, 0.9, lens=40)
    cam = seq.Cam(scene, "cam_8", lens=40, clip=sun.CLIP).cut(s.a)
    run(cam, s.a, s.last, lambda t: mixp(p0, p1, t))


SCENES = [
    seq.Scene("sun_flash", (1,), scene_sun_flash, "SPACE"),
    seq.Scene("earth_day", (2,), scene_earth_day, "SPACE"),
    seq.Scene("sun_lift", (3,), scene_sun_lift, "SPACE"),
    seq.Scene("sun_cloud", (4,), scene_sun_cloud, "SPACE"),
    seq.Scene("desk_scenario", (5,), scene_desk_scenario, "DESK"),
    seq.Scene("earth_night", (6,), scene_earth_night, "SPACE"),
    seq.Scene("field_dawn", (7,), scene_field_dawn, "TOWN"),
    seq.Scene("sun_limb", (8,), scene_sun_limb, "SPACE"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
