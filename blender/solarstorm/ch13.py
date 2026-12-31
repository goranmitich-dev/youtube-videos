"""Solar Superstorm (video 16), chapter 13 "Thanks for watching": shots 133-137, video frames 19567-20831.

Frames here are chapter-local (0 = video frame 19567; see seq.py). Three scenes, one .blend each:
  sun_calm   SPACE, the quiet Sun with a small new spot group, slowly turning; slow push          shot 133
  desk_dawn  DESK at dawn: the empty chair, the closed binder, the mug; the words on a standing
             card, then the camera drifts back under the like and comment cards: ONE camera       shots 134, 135, 136
  town_end   TOWN, the aurora over the town, a very slow drift under the end card                 shot 137

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch13.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch13 --stills --scene desk_dawn --jobs 1

No card is built here (like and subscribe, the comment box and the end card are 2D, drawn over the picture), so
shots 135-137 carry no 3D words. The end card's lettering stands in the upper right: the town scene keeps the
bright curtains on the left (calm_right()).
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
from seq import pose  # noqa: E402

CH = seq.chapter(13)
S = CH.shot
W = CH.W
rad = math.radians


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


# ============================================================================= sun_calm: shot 133


def scene_sun_calm(scene):
    import sun
    s = S(133)
    Sn = sun.build_sun("CALM")
    p0 = sun.view_pose("CALM", "turn")
    p0 = seq.nudge(p0, pan=(-2.2, 0.0, 0.0))            # the Sun a little to the right: dark sky for the words
    cam = seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.08, orbit=2.0), clip=sun.CLIP)
    sun.turn(Sn, s.a, s.last, deg_per_s=2.0)
    f = W("Sun", s.a)
    seq.labels(cam, s.a + s.frames // 2, words(s.text, "THE SUN WILL", "DO THIS AGAIN"), [f, f + 8], x=-0.55, y=0.25,
               size=0.080, small=1.0, follow=True, edge=0.05, name="t133")


# ============================================================================= desk_dawn: shots 134-136


def desk_pose(target, width, elev, az=90.0, lens=50, fstop=5.6):
    """A view that shows `width` meters at the target."""
    d = width * lens / 36.0
    return pose(target, az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def scene_desk_dawn(scene):
    import forecast as fc
    s134, s135, s136 = S(134), S(135), S(136)
    D = fc.build_forecast("DAWN")
    fc.dawn_light(scene, D)
    z = D["top"]
    b = D["binder"].root
    b.location = (-0.39, -0.07, b.location.z)
    D["mug"].location = (0.36, -0.10, z)
    ch = D["chair"].root
    ch.location = (0.66, -0.50, 0.0)

    # the words on a card that stands at the front of the desk, leaning back a little
    w, h, lean = 0.45, 0.20, rad(76)
    card = fc.card([(line, 1.0) for line in words(s134.text, "THE PEOPLE WHOSE JOB", "IS THAT YOU NEVER", "HEAR ABOUT IT")],
                   w=w, h=h, size=0.034, name="card134")
    for band in card["bands"]:                                # no marker stripes on this card
        bpy.data.objects.remove(band, do_unlink=True)
    card.root.location = (-0.005, -0.14, z + 0.5 * h * math.sin(lean) + 0.001)
    card.root.rotation_euler = (lean, 0.0, 0.0)
    # it is gone under the scrim of the like card (the picture there is only the quiet desk)
    seq.cut_off(card.root, s135.a)
    # a soft warm fill on the card and the desk front, so both read on a phone
    e2f.area_light("card_fill", (-0.55, -0.95, z + 0.55), (0.0, -0.10, z + 0.08), (0.6, 0.4), 4.0, (1.0, 0.80, 0.62), D["col"])

    cam = seq.Cam(scene, "cam_134", lens=50, fstop=5.6, clip=(0.03, 60.0)).cut(s134.a)
    wide = desk_pose((0.06, -0.10, z - 0.10), 2.30, 21, az=95, lens=32)
    cam.path([
        (s134.a, wide),                                                              # the empty chair, the whole desk
        (s134.a + 80, desk_pose((-0.010, -0.13, z + 0.050), 0.75, 18, az=91)),       # in to the card
        (s134.last, desk_pose((0.000, -0.13, z + 0.055), 0.66, 17, az=86)),
        (s136.a, desk_pose((-0.03, -0.09, z + 0.050), 1.15, 20, az=89, lens=40)),
        (s136.last, desk_pose((0.04, -0.08, z - 0.08), 2.20, 22, az=99, lens=32)),
    ])


# ============================================================================= town_end: shot 137


def calm_right(aur, az0=rad(-6.0), az1=rad(9.0), keep=0.10):
    """Turn the curtains and their glow in the sky down toward the east (the end card's side): full west of az0,
    `keep` of it east of az1 (azimuth from north toward east)."""
    for tree in [aur["mat"].node_tree]:
        nt = tree
        ems = [n for n in nt.nodes if n.type == "EMISSION"]
        for em in ems:
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geo.outputs["Position"], sep.inputs[0])
            atan = nt.nodes.new("ShaderNodeMath")
            atan.operation = "ARCTAN2"
            nt.links.new(sep.outputs["X"], atan.inputs[0])
            nt.links.new(sep.outputs["Y"], atan.inputs[1])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.interpolation_type = "SMOOTHSTEP"
            nt.links.new(atan.outputs[0], mr.inputs["Value"])
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = az0, az1
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, keep
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            sock = em.inputs["Strength"]
            if sock.is_linked:
                nt.links.new(sock.links[0].from_socket, mul.inputs[0])
            else:
                mul.inputs[0].default_value = sock.default_value
            nt.links.new(mr.outputs[0], mul.inputs[1])
            nt.links.new(mul.outputs[0], sock)


def scene_town_end(scene):
    import town
    s = S(137)
    St = town.build_town("SKY", level=0.85, reach=0.55, windows=0.9, porch=1.0, street=0.9, gain=2.4, light=9.0)
    calm_right(St["aurora"])
    # lower and nearer than the set's "town" view, looking less far up: the houses stand a fifth of the frame up
    at, pitch, d = Vector((-1.0, -46.0, 8.0)), rad(13.0), 30.0
    p0 = pose((at.x, at.y + d, at.z + math.tan(pitch) * d), 90.0, d, -math.tan(pitch) * d, lens=24)
    cam = seq.Cam(scene, "cam_137", lens=p0["lens"], clip=town.CLIP).cut(s.a)
    cam.drift(s.a, s.last, p0, seq.nudge(p0, push=0.08, orbit=-2.0, pan=(0.0, 0.0, 0.3)))


SCENES = [
    seq.Scene("sun_calm", (133,), scene_sun_calm, "SPACE"),
    seq.Scene("desk_dawn", (134, 135, 136), scene_desk_dawn, "DESK"),
    seq.Scene("town_end", (137,), scene_town_end, "TOWN"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
