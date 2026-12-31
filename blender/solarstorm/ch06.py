"""Solar Superstorm (video 16, photoreal remake), chapter 6 "The sky lights up": shots 51-56, video frames 7323-8226.

Frames here are chapter-local (0 = video frame 7323; see seq.py). Five scenes, one .blend each, every shot a showpiece:
  town_glow     TOWN GLOW, the dark street; the first green glow climbs over the northern horizon       shot 51
  earth_pole    SPACE POLE, the aurora ring widens from quiet to a great storm, down over the US        shot 52
  camp_1859     TOWN CAMP, the miners' camp: fire, coffee pot, tents, a deep red sky                    shot 53
  earth_band    SPACE BAND, the red-green band and two gold pins, the Florida Keys and Mexico           shot 54
  town_yards    TOWN YARDS, one unbroken move: porches and phones, then a tilt up into the aurora       shots 55, 56

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch06.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch06 --stills --jobs 1              # stills at every shot's key frames
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch06 --stills --shot 53 --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. They are crisp letters that ride with the camera
(the two place names of shot 54 stand beside their pins instead). REAL is gold, SCENARIO pale blue.
The sky's clock runs faster than real time (a mild time lapse) so that the curtains visibly move within a shot.
Added here, not in the sets: the two pins of shot 54.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402

CH = seq.chapter(6)
S = CH.shot
W = CH.W
GOLD, BLUE = (0.95, 0.72, 0.25), (0.62, 0.80, 1.0)


# ============================================================================= helpers


def smooth(t, a=0.0, b=1.0):
    """Smoothstep from 0 at a to 1 at b."""
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, k):
    return a + (b - a) * k


def mix(p, q, k):
    return tuple(lerp(a, b, k) for a, b in zip(p, q))


def gaze(at, heading, pitch, lens, focus, fstop=None):
    """A pose from where the camera stands and where it looks: heading in degrees from north toward east, pitch up."""
    h, p = math.radians(heading), math.radians(pitch)
    d = (math.sin(h) * math.cos(p) * focus, math.cos(h) * math.cos(p) * focus, math.sin(p) * focus)
    return seq.look(at, tuple(a + b for a, b in zip(at, d)), lens=lens, fstop=fstop)


def fly(cam, a, b, fn, step=3):
    """A camera flown by a function: fn(frame) -> pose, keyed every few frames from a to b. Unlike Cam.path() it is
    already moving on its first frame and still moving on its last."""
    fs = sorted(set(range(a, b + 1, step)) | {b})
    az = None
    for f in fs:
        p = dict(fn(f))
        if az is not None:
            p["az"] += 360.0 * round((az - p["az"]) / 360.0)          # never the long way round
        az = p["az"]
        cam.key(f, p)
    for idb in cam._ids():
        for fc in seq.fcurves(idb):
            for k in fc.keyframe_points:
                k.handle_left_type = k.handle_right_type = "AUTO"
            fc.update()


def tag_mat(color):
    return e2f.mat_plain("tag_%02x%02x%02x" % tuple(int(255 * c) for c in color), color, rough=0.6)


def words(cam, frame, lines, shows, x, y, size, depth, tag=None, align="LEFT", edge=0.05, hide=None, gap=1.22):
    """The words, one line under the other, riding with the camera. tag: the color of the first line (REAL, SCENARIO),
    which is then a line of its own above the others. All lines are one size: 0.095 gives capitals
    about 51 px tall in a 1080p frame (the phone minimum is 49)."""
    out = []
    if tag:
        out += seq.labels(cam, frame, [lines[0]], shows[0], hide=hide, x=x, y=y, size=size, depth=depth, align=align, mat=tag_mat(tag), edge=edge,
                          follow=True, name=f"tag_{frame}")
        lines, shows, y = lines[1:], shows[1:], y - size * gap
    out += seq.labels(cam, frame, lines, shows, hide=hide, x=x, y=y, size=size, depth=depth, align=align, edge=edge, follow=True, small=1.0, gap=gap, name=f"words_{frame}")
    return out


# ============================================================================= town_glow: shot 51


def scene_town_glow(scene):
    import town
    T = town.build_town("GLOW", windows=0.16, light=10.0)
    s = S(51)
    T["key"]("aurora", [(s.a - 12, 0.15), (s.last, 2.5)], linear=True)
    T["key"]("reach", [(s.a - 12, 0.02), (s.last, 0.24)], linear=True)
    T["key"]("light", [(s.a, 20.0), (s.last, 6.5)])                     # the street reads before the glow does
    T["aurora"]["run"](s.a, s.last, speed=5.0, start=40.0)
    cam = seq.Cam(scene, "cam_51", lens=26, fstop=11, clip=town.CLIP).cut(s.a)

    def shot(f):
        t = (f - s.a) / (s.last - s.a)
        return gaze((lerp(-2.1, -1.3, t), lerp(-28.0, -22.0, t), lerp(1.15, 2.1, t)), lerp(1.5, 0.0, t), lerp(8.0, 9.5, t), 26, 20.0, 11)

    fly(cam, s.a, s.last, shot)
    tag, clock = s.text.split(" · ")
    words(cam, s.a, [tag, clock], [s.a + 4, s.a + 8], 0.0, 0.38, 0.098, 3.0, tag=BLUE, align="CENTER")


# ============================================================================= earth_pole: shot 52


def scene_earth_pole(scene):
    import earth
    E = earth.build_earth("POLE")
    s = S(52)
    n = s.last - s.a
    earth.aurora_keys(E, size=[(s.a, 25.0), (s.a + 14, 27.0), (s.last - 4, 44.0), (s.last, 44.4)], bright=[(s.a, 0.85), (s.last, 1.15)], red=[(s.a, 0.25), (s.last, 1.0)])
    cam = seq.Cam(scene, "cam_52", lens=38, clip=earth.CLIP).cut(s.a)

    def shot(f):
        t = (f - s.a) / n
        k = 0.35 * t + 0.65 * smooth(t)
        return earth.over(lerp(76, 50, k), lerp(-104, -88, k), lerp(32.0, 25.5, k), 38, (lerp(62, 37, k), lerp(-100, -90, k)))

    fly(cam, s.a, s.last, shot)
    first, last = s.text.split(" COME ")                                   # one long line, broken to fit inside the ring
    words(cam, s.a, [first, "COME " + last], [W("northern") - 2, W("come")], 0.0, 0.385, 0.095, 2.0, align="CENTER")


# ============================================================================= camp_1859: shot 53


def scene_camp(scene):
    import town
    T = town.build_town("CAMP", red=0.96, light=7.0, level=0.9)
    s = S(53)
    T["aurora"]["run"](s.a, s.last, speed=4.0, start=90.0)
    T["key"]("aurora", [(s.a, 0.75), (s.last, 1.1)], linear=True)
    cam = seq.Cam(scene, "cam_53", lens=26, fstop=8, clip=town.CLIP).cut(s.a)

    def shot(f):
        t = (f - s.a) / (s.last - s.a)
        k = 0.4 * t + 0.6 * smooth(t)
        at = (lerp(2.5, 0.25, k), lerp(-8.6, -5.0, k), lerp(1.75, 0.95, k))
        aim = (lerp(0.1, 0.0, k), 0.0, lerp(1.75, 1.45, k))
        return seq.look(at, aim, lens=26, fstop=8)

    fly(cam, s.a, s.last, shot)
    tag, year, rest = s.text.split(" · ")
    place, quote = rest.split(": ")
    words(cam, s.a, [tag, year, place + ":", quote], [s.a + 2, W("1859"), W("rocky"), W("thought", after=s.a)], 0.0, 0.42, 0.095, 2.0, tag=GOLD, align="CENTER", gap=1.07)


# ============================================================================= earth_band: shot 54


def pin(col, name, lat, lon, frame, alt=0.07):
    """A gold marker on the globe: a round dot in a ring, facing up from the ground."""
    import earth
    root = bpy.data.objects.new(name, None)
    e2f.link(root, col)
    root.location = earth.latlon(lat, lon, alt)
    root.rotation_euler = Vector(root.location).to_track_quat("Z", "Y").to_euler()
    gold = seq.flat_mat("pin_gold", (1.0, 0.60, 0.12), 2.4)
    for major, minor in ((0.0, 0.058), (0.150, 0.017)):
        if major:
            bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=64, minor_segments=16)
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=minor, segments=32, ring_count=16)
        o = bpy.context.object
        for c in list(o.users_collection):
            c.objects.unlink(o)
        e2f.link(o, col)
        o.data.materials.append(gold)
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        o.parent = root
        seq.camera_only(o)
    seq.appear(root, frame)
    return earth.latlon(lat, lon, alt)


def scene_earth_band(scene):
    import earth
    E = earth.build_earth("BAND")
    s = S(54)
    earth.aurora_keys(E, size=[(s.a, 38.0), (s.a + 90, 44.0), (s.last, 45.0)], bright=[(s.a, 0.9), (s.last, 1.1)], red=[(s.a, 0.6), (s.a + 90, 1.0)])
    cam = seq.Cam(scene, "cam_54", lens=35, clip=earth.CLIP).cut(s.a)

    def shot(f):
        t = (f - s.a) / (s.last - s.a)
        return earth.over(lerp(20, 27, t), lerp(-99, -88, t), lerp(22.0, 19.6, t), 35, (lerp(28, 26.5, t), -86.5))

    fly(cam, s.a, s.last, shot)
    tag, when, keys, mexico = s.text.split(" · ")
    words(cam, s.a, [tag, when], [s.a + 2, W("may", after=s.a)], 0.0, 0.415, 0.095, 2.0, tag=GOLD, align="CENTER")
    for name, text, lat, lon, f, side in (("pin_keys", keys, 24.6, -81.5, W("florida"), 1), ("pin_mexico", mexico, 23.5, -102.5, W("mexico"), -1)):
        head = pin(E["col"], name, lat, lon, f)
        m, lens = cam.view(s.last - 20)                                   # where the pin's head stands in the picture
        q = m.inverted() @ head
        fh = -q.z * seq.SENSOR_H / lens
        seq.labels(cam, s.last - 20, [text], f + 3, x=q.x / fh + side * 0.060, y=q.y / fh, size=0.098, depth=-q.z, align="LEFT" if side > 0 else "RIGHT", edge=0.05,
                   name="label_" + name)


# ============================================================================= town_yards: shots 55 and 56, one move


def scene_town_yards(scene):
    import town
    T = town.build_town("YARDS", light=2.6, windows=0.6)
    s, sky = S(55), S(56)
    beat = s.beats[0].f
    end = sky.last
    T["aurora"]["run"](s.a, end, speed=3.4, start=40.0)
    T["key"]("aurora", [(s.a, 0.9), (beat, 1.0), (sky.a + 60, 1.2), (end, 1.2)])
    cam = seq.Cam(scene, "cam_55", lens=24, fstop=11, clip=town.CLIP).cut(s.a)

    def shot(f):
        u = smooth(f, beat - 8, sky.a + 34)                               # the tilt
        late = max(0.0, f - sky.a) / (end - sky.a) * smooth(f, sky.a, sky.a + 60)
        go = smooth(f, s.a - 60, beat + 60)
        at = (lerp(-9.20, -8.98, go), lerp(-13.4, -12.3, go), lerp(1.02, 1.14, go) + 3.0 * u + 6.5 * late)
        return gaze(at, lerp(6.0, 4.0, go) + 26.0 * u - 12.0 * late, lerp(10.0, 9.0, go) + 33.0 * u - 6.0 * late, lerp(24, 21, u), 2.2, 11)

    fly(cam, s.a, end, shot)
    clock, up = s.text.split(" · ")
    words(cam, s.a, [clock, up], [W("four", after=s.a), W("looking", after=s.a)], 0.12, 0.40, 0.095, 1.2, align="CENTER", hide=s.b - 2)


SCENES = [
    seq.Scene("town_glow", (51,), scene_town_glow, "TOWN"),
    seq.Scene("earth_pole", (52,), scene_earth_pole, "SPACE"),
    seq.Scene("camp_1859", (53,), scene_camp, "TOWN"),
    seq.Scene("earth_band", (54,), scene_earth_band, "SPACE"),
    seq.Scene("town_yards", (55, 56), scene_town_yards, "TOWN"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
