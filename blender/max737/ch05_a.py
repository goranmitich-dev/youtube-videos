"""737 MAX (video 14, photoreal remake), chapter 5, part a: shots 56-63, chapter-local frames 0-1264 (see seq.py).

Scenes, one .blend each:
  a_gate    AIRPORT, the red-and-white MAX parked at a gate at dusk              shots 56 (under the 2D cards), 57
  a_indo    TABLE, the relief map of Indonesia, a small jet on a pin, a tag      shot 58
  a_flags   DECK, the captain's display, the SPD and ALT flags come up           shot 59
  a_swap    HANGAR, the nose section, the spare's box, the calibration fixture   shots 60-62 (showpiece, a camera each)
  a_check   DESK, the installation checklist, its values field blank             shot 63

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch05.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch05 --stills --scene a_swap --jobs 1

Added to the sets here: the map's small jet wears the red-and-white livery of shot 57 and its tag swings out on a word
(a_indo); the two flags come up one after the other (a_flags); the nose section and the bench pieces share one room,
each with its own lamps (a_swap).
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

CH = seq.chapter(5)
S = CH.shot
W = CH.W


def glide(cam, a, b, p0, p1, end=None, p2=None, step=3):
    """One eased move from p0 to p1 in which the distance shrinks by an even ratio (a long approach that does not rush
    at its end); then a slow steady drift from p1 to p2 until `end`. Keyed every `step` frames."""
    def mix(t):
        u = t * t * t * (t * (6 * t - 15) + 10)
        lin = lambda x, y: x + (y - x) * u  # noqa: E731
        k = (p1["dist"] / p0["dist"]) ** u
        near = (k - 1) / (p1["dist"] / p0["dist"] - 1)           # aim and height follow the distance, so the aim stays in the picture
        q = {"target": tuple(x + (y - x) * near for x, y in zip(p0["target"], p1["target"])), "az": lin(p0["az"], p1["az"]),
             "dist": p0["dist"] * k, "height": p0["height"] + (p1["height"] - p0["height"]) * near,
             "lens": lin(p0["lens"], p1["lens"]), "fstop": lin(p0["fstop"], p1["fstop"])}
        return q
    frames = list(range(a, b, step)) + [b]
    for f in frames:
        q = mix((f - a) / (b - a))
        cam.key(f, q)
    if p2 is not None:
        cam.key(end, p2)
    for idb in cam._ids():
        seq.set_linear(idb, set(frames))
    return cam


# ============================================================================= a_gate: shots 56 (cards), 57


def scene_a_gate(scene):
    import airport as AP
    s56, s57 = S(56), S(57)
    AP.build_airport("GATE", scene)
    seq.hold(scene, s56, s56)
    v = AP.view_pose("GATE", "calm")
    seq.shot_cam(scene, s56, nudge(v, orbit=5), nudge(v, push=0.10, orbit=-5), clip=AP.CLIP)
    v = AP.view_pose("GATE", "front")
    cam = seq.shot_cam(scene, s57, nudge(v, orbit=5), nudge(v, push=0.07, orbit=-2), clip=AP.CLIP)
    words.say(cam, s57.a, s57.text, W("entered", s57.a), hide=s57.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_indo: shot 58


def scene_a_indo(scene):
    import bpy
    import e2f
    import jet
    import maxmaps
    s = S(58)
    airline, age = s.text.split(" · ")
    seq.fix_path()
    real = jet.build_jet                                     # the map's own small jet is white: give it shot 57's livery
    jet.build_jet = lambda variant, livery, **k: real(variant, "RED", **k)
    try:
        M = maxmaps.build_map("JAVA", jet=True, tag=age, line=False)
    finally:
        jet.build_jet = real

    # the tag swings out from the needle on "two"
    two = W("two", s.a)
    flag, card = bpy.data.objects["jet_tag_text"], bpy.data.objects["jet_tag"]
    h = e2f.empty("jet_tag_hinge", col=M["t"]["col"])
    h.parent = M["jet"]
    for o in (flag, card):
        o.parent = h
    seq.keys(h, "rotation_euler", [(two - 4, math.radians(100)), (two + 12, math.radians(-7)), (two + 20, 0.0)], index=2)
    seq.appear(h, two - 4, 8)

    v = pose(*next(x for x in maxmaps.VIEWS["JAVA"] if x[0] == "jet")[1:])
    p0 = pose((0.0, -0.10, 0.02), 98, 0.72, 0.52, 40, 5.6)
    p1 = dict(nudge(v, orbit=6, pan=(0.014, 0, 0.006), push=0.27), fstop=11.0)
    cam = seq.Cam(scene, f"cam_{s.n}", lens=40, fstop=5.6).cut(s.a)
    cam.path([(s.a, p0), (two, p1), (s.last, nudge(p1, push=0.07, orbit=-3))])
    words.say(cam, two, airline, W("Lion", s.a), hide=s.b, cut=True, ink=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_flags: shot 59


def scene_a_flags(scene):
    import e2f
    import flightdeck as FD
    s = S(59)
    D = FD.build_deck(scene=scene)
    spd, alt = W("speed", s.a), W("altitude", s.a)
    for e, f in zip(D["disp"]["L"]["flags"], (spd, alt)):    # FD.key_flags brings both at once; here each on its word
        e2f.key(e, "scale", f - 1, (0.0001,) * 3)
        e2f.key(e, "scale", f + 3, (1.0,) * 3)
    v = FD.view("display")
    FD.key_tape(D, s.a, 252, side="L", linear=True)           # the tapes live a little
    FD.key_tape(D, s.b, 244, side="L")
    FD.key_alt(D, s.a, 8010, side="L", linear=True)
    FD.key_alt(D, s.b, 7960, side="L")
    p = dict(nudge(v, pan=(0.006, 0, 0.052), push=-0.26), fstop=22.0)
    cam = seq.shot_cam(scene, s, nudge(p, push=-0.38, orbit=-9, rise=0.06), nudge(p, orbit=2))
    words.say(cam, s.last, s.text, [W("October", s.a), spd], hide=s.b, cut=True, edge=0.05, follow=True, near=0.42)      # in front of the glareshield
    words.check(scene)


# ============================================================================= a_swap: shots 60-62


def scene_a_swap(scene):
    import e2f
    import lab
    import vane
    seq.fix_path()
    s60, s61, s62 = S(60), S(61), S(62)
    col = e2f.collection("lab_set")
    M = lab.materials()
    lab.build_room(col, M)
    hull = lab.light_lab(col, "HULL")
    bench = lab.light_lab(col, "BENCH")
    for k in list(bench):
        if k in hull:                                        # the room's washes come with both: once is enough
            import bpy
            bpy.data.objects.remove(bench.pop(k))
    seq.only([o for k, o in hull.items() if k in ("key", "rim", "front", "top")], s60.a, s61.a)
    seq.only(list(bench.values()), s61.a, s62.b)

    # 60: the empty mount, the replacement goes in
    N = vane.swap()
    vane.key_swap(N, W("bali", s60.a) - 6, s60.last - 6)
    wide, close = vane.view_pose("SWAP", "wide"), vane.view_pose("SWAP", "empty")
    p0 = nudge(wide, push=0.22, orbit=-8)
    p1 = dict(nudge(close, push=-0.08, orbit=4, pan=(-0.034, 0, 0.006)), fstop=22.0)
    cam = seq.Cam(scene, "cam_60", lens=33, fstop=8.0, clip=vane.CLIP).cut(s60.a)
    there = W("replaced", s60.a) + 8
    glide(cam, s60.a, there, p0, p1, s60.last, nudge(p1, push=0.09, orbit=-3))
    near = W("bali", s60.a) - 10                              # the lamps go down as the white skin fills the frame: the words stand out
    for k in ("key", "front", "top"):
        d = hull[k].data
        seq.keys(d, "energy", [(near - 50, d.energy), (near, d.energy * 0.32)])
    words.say(cam, s60.last, s60.text, [W("bali", s60.a), W("replaced", s60.a)], hide=s60.b, cut=True, edge=0.05, follow=True, near=0.35, align="LEFT", x=-0.82)

    # 61: the spare's box; the camera goes on along the bench to the calibration fixture
    bx, by = lab.BENCH
    top = lab.BENCH_TOP
    B = vane.parts_box()
    B["root"].location = (bx - 0.34, by - 0.06, top)
    X = vane.fixture()
    X["root"].location = (bx + 0.34, by + 0.04, top)
    cal, wrong = W("calibrated", s61.a), W("wrong", s61.a)
    vane.key_needle(X, 0, 0.0)
    vane.key_needle(X, cal - 4, 21.0, dur=wrong - cal + 4)
    vane.key_needle_red(X, wrong - 2, 1.0)
    vb, vf = vane.view_pose("BOX", "box"), vane.view_pose("FIXTURE", "wide")
    at = lambda v, dx, dy: dict(v, target=(v["target"][0] + dx, v["target"][1] + dy, v["target"][2]))  # noqa: E731
    vb, vf = at(vb, -0.34, -0.06), at(vf, 0.34, 0.04)
    q0 = nudge(vb, push=-0.10, orbit=8, pan=(0.02, 0, 0.040))
    q1 = nudge(vf, push=0.0, orbit=12, pan=(0, 0, 0.075))
    cam = seq.Cam(scene, "cam_61", lens=50, fstop=9.0, clip=vane.CLIP).cut(s61.a)
    cam.path([(s61.a, q0), (W("from", s61.a), nudge(q0, push=0.04, orbit=-3)), (cal + 12, q1), (s61.last, nudge(q1, push=0.05, orbit=2))])
    words.say(cam, s61.last, s61.text, W("repair", s61.a), hide=s61.b, cut=True, follow=True)
    words.say(cam, s61.last, s61.beats[0].text, cal, hide=s61.b, cut=True, follow=True, y=0.32)

    # 62: close on the dial; the red arc measures the gap from the TRUE mark
    grow = vane._sock(X["arc"], "grow")
    full = grow.default_value
    for fc in seq.fcurves(X["arc"].node_tree):
        if "default_value" in fc.data_path:
            for k in reversed(list(fc.keyframe_points)):
                fc.keyframe_points.remove(k)
    read = W("read", s62.a)
    seq.socket_keys(grow, [(0, 0.0), (read, 0.0), (read + 22, full)])
    v = at(vane.view_pose("FIXTURE", "high21"), 0.34, 0.04)
    p = nudge(v, push=0.12, pan=(0.085, 0, 0.040))
    cam = seq.shot_cam(scene, s62, nudge(p, orbit=6), nudge(p, push=0.10, orbit=-2), clip=vane.CLIP)
    words.say(cam, s62.last, s62.text, W("twenty-one", s62.a), hide=s62.b, cut=True, follow=True, x=0.80, align="RIGHT", cap=0.055)
    words.check(scene)


# ============================================================================= a_check: shot 63


def scene_a_check(scene):
    import maxpapers as mp
    s = S(63)
    P = mp.build_papers("CHECK", scene)
    mp.key_tick(P, W("test", s.a))
    mp.key_ring(P, W("didn't", s.a) - 6, W("it", W("didn't", s.a)) + 2)
    v = pose(*mp.VIEWS["CHECK"][0][1:])
    p = nudge(v, push=-0.12, pan=(0, 0.030, 0))
    cam = seq.shot_cam(scene, s, nudge(p, orbit=4), nudge(p, push=0.07, orbit=-2))
    words.say(cam, s.last, s.text, W("didn't", s.a), hide=s.b, cut=True, ink=True, edge=0.05, follow=True)
    words.check(scene)


SCENES = [
    seq.Scene("a_gate", (56, 57), scene_a_gate, "AIRPORT"),
    seq.Scene("a_indo", (58,), scene_a_indo, "TABLE"),
    seq.Scene("a_flags", (59,), scene_a_flags, "DECK"),
    seq.Scene("a_swap", (60, 61, 62), scene_a_swap, "HANGAR"),
    seq.Scene("a_check", (63,), scene_a_check, "DESK"),
]

if __name__ == "__main__":
    seq.parts_main(5)
