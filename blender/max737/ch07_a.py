"""737 MAX (video 14, photoreal remake), chapter 7: shots 88-94, chapter-local frames 0-1068 (see seq.py).

Scenes, one .blend each:
  a_world   TABLE, the world map: the bulletin on its easel and the operator pins; later the progress display   shots 88, 90
            and the small jets that keep moving
  a_proc    DESK, the procedure card, its two steps                                                             shot 89
  a_tail    HANGAR, the trim system cut open: wheel, cable, long screw, tail                                    shots 91-94
            (the chapter's SHOWPIECE: ONE camera, no cut, from the dim bay to the locked wheel)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch07.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch07 --stills --scene a_tail --jobs 1

On-screen words are the timeline's `text` fields. Shot 90's first line is printed on the progress display (the prop takes
the whole string); everything else is mid-air (ink in the bright rooms).
Added to the sets here: a wider progress display (maxmaps.add_progress with its own width), and grow(): the card's steps
scale in instead of appearing in one frame; stroke(): the highlighter mark; the load arrows turn with the camera.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402
import words  # noqa: E402
from seq import look, pose  # noqa: E402

CH = seq.chapter(7)
S = CH.shot
W = CH.W


# ============================================================================= a_world: shots 88, 90


def stroke(M, f0, f1):
    """The highlighter passes over the word. maxmaps.key_highlight wipes a see-through box, which shows as a gray patch on
    the paper until it is swept; here the finished mark itself grows from its left end instead."""
    import bpy
    import e2f
    import maxmaps
    maxmaps.key_highlight(M, f0 - 1, f0)                       # fully swept from the start
    o = bpy.data.objects["bulletin_mark"]
    left, at = min(c[0] for c in o.bound_box), o.location.x
    e2f.visible(o, f0, None)
    seq.keys(o, "scale", [(f0, 0.01), (f1, 1.0)], index=0)
    seq.keys(o, "location", [(f0, at + left * 0.99), (f1, at)], index=0)


def scene_a_world(scene):
    import maxmaps
    s, t = S(88), S(90)
    M = maxmaps.build_map("WORLD", bulletin=True)
    M["progress"] = maxmaps.add_progress(M["t"]["col"], t.text, w=0.30)
    mp = M["map"]

    # 88: a pin for every operator, west to east, on "every MAX pilot in the world"; the marker on "MCAS"
    beat = s.beats[0]
    maxmaps.key_pins(M, W("every") - 6, W("world") + 12)
    mark = W("mcas", beat.f)
    stroke(M, mark - 8, mark + 8)
    seq.only([M["bulletin"]["root"]] + mp.ops, s.a, s.b)

    # 90: the bar runs to where it sticks; the jets never stop
    fix = W("software", t.a)
    maxmaps.key_progress(M, t.a, fix + 8)
    maxmaps.key_fly(M, t.a, t.b, 0.02, 0.24)
    seq.only([M["progress"]["root"]] + [j["root"] for j in mp.jets], t.a, t.b)

    cam = seq.Cam(scene, "cam_88", lens=36, fstop=5.6)
    cam.cut(s.a)
    cam.path([
        (s.a, pose((-0.245, -0.40, 0.118), 97, 0.46, 0.13, 36, 5.6)),
        (W("world"), pose((-0.110, -0.33, 0.118), 86, 0.66, 0.25, 36, 5.6)),
        (s.last, pose((-0.170, -0.36, 0.126), 88, 0.53, 0.18, 36, 5.6)),
    ])
    ink = dict(ink=True, edge=0.05)
    words.say(cam, s.a, s.text, [W("sent"), W("bulletin")], hide=s.b, cut=True, **ink)
    words.say(cam, beat.f, beat.text, W("named", beat.f), hide=s.b, cut=True, x=0.30, y=0.325, **ink)        # right of the easel

    cam = seq.Cam(scene, "cam_90", lens=36, fstop=5.6)
    cam.cut(t.a)
    b = t.beats[0]
    cam.path([
        (t.a, pose((0.0, -0.40, 0.066), 92, 0.50, 0.17, 36, 5.6)),
        (fix, pose((0.0, -0.395, 0.064), 91, 0.49, 0.17, 36, 5.6)),
        (t.last, pose((0.01, -0.335, 0.062), 86, 0.62, 0.26, 36, 5.6)),
    ])
    words.say(cam, b.f, b.text, W("planes", b.f), hide=t.b, cut=True, x=0.17, **ink)        # clear of the pen cup
    words.check(scene)


# ============================================================================= a_proc: shot 89


def grow(group, f, dur=10):
    """Scale a part of the card in from its own middle (its empty stands at the card's middle)."""
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    inv = group.matrix_world.inverted()
    pts = [inv @ (o.matrix_world @ Vector(c)) for o in group.children_recursive for c in o.bound_box]
    mid = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
    at = group.location.copy()
    seq.keys(group, "scale", [(f, (0.001,) * 3), (f + dur, (1, 1, 1))])
    seq.keys(group, "location", [(f, tuple(at + mid * 0.999)), (f + dur, tuple(at))])


def scene_a_proc(scene):
    import maxdocs as md
    s = S(89)
    P = md.build_docs("PROC", scene)
    hand = W("trim", W("switches", s.a))           # step 1 is on the card from the start
    md.key_step(P, 1, hand)
    grow(P["arrow"], hand - 4)
    grow(P["steps"][1], hand)
    _, target, az, dist, height, lens, fstop = P["views"][0]
    p = pose((target[0], target[1] + 0.012, target[2]), az + 4, dist * 1.03, height * 1.03, lens, fstop)
    cam = seq.shot_cam(scene, s, p, push=0.09, orbit=-7)
    words.say(cam, s.a, s.text, W("if", s.a), hide=s.b, cut=True, ink=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_tail: shots 91-94, one move


def scene_a_tail(scene):
    import trimsys as TS
    s91, s92, s93, s94 = S(91), S(92), S(93), S(94)
    T = TS.build_trimsys("CUT", scene)

    # light: the dim bay, then the exhibit comes up as the sentence begins
    TS.key_dim(T, s91.a, 0.12)
    TS.key_dim(T, W("procedure", s91.a), 0.12)
    TS.key_dim(T, W("trim", s92.a) + 4, 1.0)

    # the wheel turns the tail; then far nose-down
    TS.key_trim(T, s92.a - 6, 0.0)
    TS.key_trim(T, W("speed", s93.a), 1.0)
    TS.key_trim(T, W("nose-down", s93.a) + 24, 47 / 12)           # 23 1/2 wheel turns: the handle ends at the bottom, clear of the lock plate
    TS.key_strain(T, s92.a - 6, 0)
    T["speed"].put(200)
    TS.key_speed(T, s93.a, W("hard", s93.a), 200, 340)
    TS.run_load(T, W("with", s93.a), W("on", s93.a))

    # the load arrows are flat and face the side view: they turn with the camera, so that they still read from the wheel
    for o in T["arrows"] + T["forces"]:
        seq.keys(o, "rotation_euler", [(W("air", s93.a), 0.0), (W("become", s94.a), math.radians(-62))], index=2)

    # the wheel strains, gives, and stops dead; the plate drops on it
    stop = W("impossible", s94.a) + 20
    TS.run_strain(T, W("wheel", s94.a) + 4, stop)
    TS.key_lock(T, stop + 4)

    cam = seq.Cam(scene, "cam_91", lens=32, fstop=5.6)
    cam.cut(s91.a)
    cam.path([
        (s91.a, look((-4.95, -2.55, 2.25), (-1.60, -0.10, 1.62), 30, 5.6)),
        (W("trim", s92.a), look((-4.05, -1.55, 2.02), (-2.45, -0.25, 1.68), 32, 5.6)),
        (W("speed", s93.a) + 10, look((0.95, -3.05, 1.92), (1.75, 0.0, 1.58), 34, 5.6)),
        (W("air", s93.a), look((1.75, -3.35, 1.85), (2.05, 0.0, 1.62), 34, 5.6)),
        (W("become", s94.a), look((-4.02, -1.42, 2.04), (-2.60, -0.40, 1.74), 32, 6.3)),
        (s94.last, look((-3.70, -1.02, 1.99), (-2.80, -0.52, 1.77), 32, 8.0)),
    ])
    e = dict(edge=0.05, y=0.36)           # on the clear wall, below the pipes
    words.say(cam, s91.a, s91.text, W("hard", s91.a), hide=s92.a, cap=0.07, y=0.30)
    words.say(cam, s92.a, s92.text, W("trim", s92.a), hide=s93.a, **e)
    words.say(cam, s93.a, s93.text, W("high", s93.a), hide=s94.a, edge=0.05, y=0.425)     # on the dark ceiling, above the pipes
    words.say(cam, s94.a, s94.text, W("almost", s94.a), hide=s94.b, cut=True, x=-0.15, **e)
    words.check(scene)


SCENES = [
    seq.Scene("a_world", (88, 90), scene_a_world, "TABLE"),
    seq.Scene("a_proc", (89,), scene_a_proc, "DESK"),
    seq.Scene("a_tail", (91, 92, 93, 94), scene_a_tail, "HANGAR"),
]

if __name__ == "__main__":
    seq.parts_main(7)
