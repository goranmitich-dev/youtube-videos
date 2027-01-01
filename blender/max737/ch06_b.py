"""737 MAX (video 14, photoreal remake), chapter 6, part b: shots 80-87, chapter-local frames 972-2132 (see seq.py).

The end of the first accident flight, told on the instrument bench, the flight-deck mock-up and the map table only: no
airplane, no view outside, nothing falls. On the map the line stops, turns dashed and grows faint; nothing marks the end.

Scenes, one .blend each:
  b_level     BENCH, the recorder's line comes back to level after every push; the checklist binder's pages turn   shot 80
  b_word      BENCH, the word MCAS on its plate, the empty speech bubble above it crossed out                      shot 81
  b_handover  DECK, the gold marker moves from the left column to the right; the columns come back, the force grows shot 82
  b_steps     BENCH, the gold answers get shorter (83), the line steps down (84)                                   shots 83-84
  b_force     BENCH, the column-force gauge passes 100 lb, the 75 LB mark arrives                                  shot 85
  b_java      TABLE, the Java Sea map, the line stops; the clock reads 06:31. Shot 87's 2D card lies over it       shots 86-87

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch06.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch06 --stills --scene b_steps --jobs 1

On-screen words are the timeline's `text` fields (words.say); 86's time is printed on the clock on the map.
Added to the sets here: a small column-force gauge beside the right column of the mock-up (shot 82), and the two
columns' pull (they are linked, so both move).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import words  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(6)
S = CH.shot
W = CH.W


# ============================================================================= b_level: shot 80


def scene_b_level(scene):
    import maxbench as mb
    s = S(80)
    B = mb.build_bench("LEVEL", scene)
    # every red push is answered in full: the line always comes back to the same height
    every = 34
    n = 26
    first = s.a + 12 - every * (n - 4)
    mb.trace(B["rec"], mb.pushes(n, first, every=every, gap=15, down=0.5, up=0.5), s.a)
    mb.key_pages(B["binder"], W("while", s.a), s.last - 6, 3)

    top = mb.TOP
    p0 = pose((0.13, -0.17, top + 0.125), 91, 1.18, 0.62, lens=45, fstop=5.6)
    p1 = pose((0.26, -0.17, top + 0.125), 88, 1.04, 0.56, lens=45, fstop=5.6)
    cam = seq.shot_cam(scene, s, p0, p1)
    words.say(cam, s.a, s.text, W("kept", s.a), hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= b_word: shot 81


def scene_b_word(scene):
    import maxbench as mb
    s = S(81)
    B = mb.build_bench("WORD", scene)
    f = W("heard", s.a)
    mb.key_cross(B["word"], f - 4, f + 18)
    p0 = pose((0.0, -0.10, mb.TOP + 0.150), 72, 1.22, 0.14, lens=45, fstop=4.0)
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.07, orbit=12))
    words.say(cam, s.a, s.text, W("Nobody", s.a) + 4, hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= b_handover: shot 82


def scene_b_handover(scene):
    import flightdeck as FD
    import flightdeck_parts as fp
    import maxbench as mb
    s = S(82)
    D = FD.build_deck(scene=scene)
    FD.key_mark(D, s.a - 30, "L")
    FD.key_mark(D, W("controls", s.a) - 8, "R", dur=44)

    # the pull: the two columns are linked, so both come back
    pulled = W("pulled", s.a)
    hard = W("hard", s.a)
    for side in ("L", "R"):
        seq.keys(D["col_root"][side], "rotation_euler", [(pulled - 4, 0.0), (hard + 6, math.radians(7.0)), (s.last, math.radians(7.6))], index=0)

    G = mb.build_force("small", D["col"], mb.materials(), on_console(0.36), -20, scale=0.78, limit=None)
    for f, lb in ((s.a, 8), (pulled - 4, 8), (hard + 6, 78), (s.last, 86)):
        mb.key_force(G, f, lb)

    for o in D["mark"].children:                            # the marker built flat reads as a fan from up here: make it a slim pointer
        o.scale = (1.0, 1.0, 2.7)
    p0 = nudge(FD.view("columns"), pan=(0.0, 0.0, 0.02))
    p1 = nudge(p0, push=0.08, orbit=9, pan=(0.38, 0.0, 0.0))
    cam = seq.Cam(scene, "cam_82", lens=p0["lens"], fstop=p0["fstop"])
    cam.cut(s.a).path([(s.a, p0), (W("officer", s.a) + 40, nudge(p0, push=0.03, orbit=5, pan=(0.20, 0, 0))), (s.last, p1)])
    words.say(cam, s.a, [s.text, s.beats[0].text], [W("controls", s.a), pulled], hide=s.b, cut=True, edge=0.05, y=0.43)
    words.check(scene)


def on_console(y):
    """A place on the right side console at y (read from its mesh): where the small gauge stands, by the column."""
    import bpy
    import flightdeck_parts as fp
    bpy.context.view_layer.update()
    vs = [o.matrix_world @ v.co for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("platform") for v in o.data.vertices]
    side = [c for c in vs if c.x > fp.SEAT_X * 1.5 and abs(c.y - y) < 0.12 and c.z > fp.F + 0.1]
    return (sum(c.x for c in side) / len(side), y, max(c.z for c in side) - 0.004)


# ============================================================================= b_steps: shots 83 and 84


def scene_b_steps(scene):
    import maxbench as mb
    s83, s84 = S(83), S(84)
    B = mb.build_bench("REC", scene)
    full, bit = 0.75, 0.42
    events = mb.pushes(9, s83.a - 15 - 9 * 36, every=36, gap=16, down=full, up=full)        # answered in full
    reds = [s83.a - 14, W("trimmed", s83.a) + 7, s84.a + 2, W("took", s84.a) - 4, W("he", s84.a) - 2]
    for f in reds:
        events += [(f, "down", full, 12), (f + 16, "up", bit, 8)]
    mb.trace(B["rec"], events, s83.a)

    # the trim gauge and the MCAS box follow the line
    v, step = 0.0, 0.40
    mb.key_trim(B["trim"], s83.a - 15, 0.0)
    for f in reds:
        for g, to in ((f, v), (f + 12, v - step), (f + 16, v - step), (f + 24, v - step * (1 - bit / full))):
            mb.key_trim(B["trim"], g, max(-1.0, to))
        v -= step * (1 - bit / full)
        for g, on in ((f - 2, 0.0), (f, 1.0), (f + 12, 1.0), (f + 16, 0.0)):
            mb.key_box(B["box"], g, on)

    top = mb.TOP
    p83 = pose((0.25, -0.10, top + 0.180), 89, 0.98, 0.56, lens=45, fstop=8.0)
    cam = seq.shot_cam(scene, s83, p83, nudge(p83, push=0.06, orbit=-3))
    words.say(cam, s83.a, s83.text, W("trimmed", s83.a), hide=s83.b, cut=True, edge=0.05, align="RIGHT", x=0.82)
    p84 = pose((0.04, -0.10, top + 0.200), 92, 1.36, 0.70, lens=45, fstop=8.0)
    cam = seq.shot_cam(scene, s84, p84, nudge(p84, push=0.08, orbit=-5, pan=(0.05, 0, 0.005)))
    words.say(cam, s84.a, s84.text, W("MCAS", s84.a), hide=s84.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= b_force: shot 85


def scene_b_force(scene):
    import maxbench as mb
    s = S(85)
    B = mb.build_bench("FORCE", scene)
    F = B["force"]
    for f, lb in ((s.a, 86), (W("went", s.a), 92), (W("hundred", s.a) + 6, 106), (s.last, 109)):
        mb.key_force(F, f, lb)
    rule = W("rules", s.a)
    for f, v in ((rule, 0.0), (rule + 14, 1.0)):
        mb.key_limit(F, f, v)
    p0 = pose((-0.20, -0.10, mb.TOP + 0.205), 78, 1.34, 0.14, lens=45, fstop=4.0)
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.10, orbit=10, pan=(0.02, 0, 0.005)))
    words.say(cam, s.a, [s.text, s.beats[0].text], [W("past", s.a), rule], hide=s.b, cut=True, align="LEFT", x=-0.82, y=0.22, edge=0.05)
    words.check(scene)


# ============================================================================= b_java: shots 86 and 87 (the 2D card lies over 87)


def scene_b_java(scene):
    import maxmaps
    s, card = S(86), S(87)
    time, line = s.text.split(" · ")
    M = maxmaps.build_map("JAVA", scene, pins=("JAKARTA",), clock=time)
    stop = W("went", s.a)
    maxmaps.key_line(M, s.a - 20, stop)
    maxmaps.key_stop(M, stop, dur=26)
    # one slow, steady move that goes on under the card
    at = M["at"]["JAKARTA"]
    p0 = pose((at[0] + 0.070, at[1] + 0.034, 0.022), 96, 0.315, 0.155, lens=36, fstop=5.6)
    p1 = nudge(p0, push=-0.14, orbit=-7)
    cam = seq.Cam(scene, f"cam_{s.n}", lens=36, fstop=5.6)
    cam.cut(s.a).drift(s.a, card.last, p0, p1)
    words.say(cam, s.a, line, W("eleven", s.a), hide=s.b, cut=True, ink=True, edge=0.05)
    seq.hold(scene, s, card)
    words.check(scene)


SCENES = [
    seq.Scene("b_level", (80,), scene_b_level, "BENCH"),
    seq.Scene("b_word", (81,), scene_b_word, "BENCH"),
    seq.Scene("b_handover", (82,), scene_b_handover, "DECK"),
    seq.Scene("b_steps", (83, 84), scene_b_steps, "BENCH"),
    seq.Scene("b_force", (85,), scene_b_force, "BENCH"),
    seq.Scene("b_java", (86, 87), scene_b_java, "TABLE"),
]

if __name__ == "__main__":
    seq.parts_main(6)
