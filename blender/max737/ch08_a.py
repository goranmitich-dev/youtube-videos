"""737 MAX (video 14, photoreal remake), chapter 8, part a: shots 95-101, chapter-local frames 0-925 (see seq.py).

Scenes, one .blend each:
  a_plateau   AIRPORT, the plateau airport: lining up, then a normal takeoff seen from far off     shots 95 (showpiece), 96
  a_needle    HANGAR, the vane's calibration fixture: the needle spins up to 74.5, red             shot 97
  a_fridge    TABLE, the tiny flatbed truck; its fridge tips off the back                          shot 98
  a_shaker    DECK, one move: the shaking column, the flap lever to UP, a small recorder           shot 99
  a_bulletin  DESK, the November bulletin on its clipboard                                         shot 100
  a_two       BENCH, one move: two red pushes and a mark, then the cutout switches flip            shot 101

The aircraft is seen only in 95 and 96, on the ground and just airborne in a normal takeoff. Nothing else of it is shown.

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch08.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch08 --stills --scene a_shaker --jobs 1

Added to the sets here: deck_recorder() stands a small copy of the bench's recorder on the mock-up's shield (shot 99);
switch_box() puts the mock-up's own two cutout switches in a sloping box on the bench (shot 101).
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

CH = seq.chapter(8)
S = CH.shot
W = CH.W
LEFT = dict(align="LEFT", x=-0.82)


# ============================================================================= a_plateau: shots 95, 96


def scene_a_plateau(scene):
    import airport as AP
    s95, s96 = S(95), S(96)
    A = AP.build_airport("PLATEAU", scene)
    J = A["jet"]
    AP.lineup(A, J, s95.a, s95.last)
    AP.takeoff(A, J, s96.a, s96.last, x0=-490.0)          # ends before open country, not before the buildings

    v = AP.view_pose("PLATEAU", "lineup")
    x, y, z = v["target"]
    p0 = pose((x - 13, y - 5, z + 1.0), v["az"] + 14, v["dist"] * 1.38, v["height"], lens=v["lens"])
    p1 = pose((x - 1, y, z + 1.0), v["az"] - 2, v["dist"] * 1.12, v["height"], lens=v["lens"])
    cam = seq.shot_cam(scene, s95, p0, p1, clip=AP.CLIP)
    words.say(cam, s95.a, [s95.text, s95.beats[0].text], [s95.a, s95.beats[0].f], hide=s95.b, cut=True, edge=0.05, tagline=False, **LEFT)

    far = seq.Cam(scene, "cam_96", lens=150, clip=AP.CLIP)
    far.cut(s96.a)
    AP.pan(A, far, J, s96.a, s96.last, (10.0, -600.0, 9.0), aim=(-8.0, 0.0, 15.0), lead=-22.0)
    words.say(far, s96.a, s96.text, [W("Ethiopian", s96.a), W("four", s96.a), W("hundred", s96.a)], hide=s96.b, cut=True, edge=0.05, **LEFT)
    words.check(scene)


# ============================================================================= a_needle: shot 97


def scene_a_needle(scene):
    import vane
    s = S(97)
    lab, _, _ = vane._room("FIXTURE")
    X = vane.fixture()
    X["root"].location = (*lab.BENCH, lab.BENCH_TOP)
    jump, end = W("jumps", s.a), W("seventy-four", s.a) + 10
    for k, f in enumerate(range(s.a, jump - 8, 12)):                  # alive in the airflow, close to the true angle
        vane.key_needle(X, f, (1.2, -0.6, 0.9, -0.9, 0.5)[k % 5])
    vane.spin_needle(X, jump, end, 0.0, 74.5)
    seq.val_keys(X["needle_mat"], "red", [(s.a, 0.0), (jump, 0.0), (jump + 10, 1.0)])
    p1 = nudge(vane.view_pose("FIXTURE", "red"), pan=(-0.125, 0, 0))             # the dial right of the words
    cam = seq.shot_cam(scene, s, nudge(p1, push=-0.16, orbit=-13, rise=0.03), p1, clip=(0.02, 200.0))
    words.say(cam, s.a, s.text, jump + 4, hide=s.b, cut=True, edge=0.05, **LEFT)
    words.check(scene)


# ============================================================================= a_fridge: shot 98


def scene_a_fridge(scene):
    import maxbits as mb
    s = S(98)
    B = mb.build_bits("FRIDGE", scene)
    mb.set_fall(B, 0, s.a)
    land = mb.key_fall(B, s.beats[0].f)
    print("THUD at chapter frame", land)
    p = mb.view_pose("FRIDGE", "truck", B)
    x, y, z = p["target"]
    p = dict(p, target=(x - 0.03, y, z + 0.008))
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.10, orbit=7))
    words.say(cam, s.a, s.text, s.a, hide=s.b, cut=True, ink=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_shaker: shot 99, one move


def deck_recorder(D, at, scale=0.60, lean=34.0):
    """A small copy of the bench's recorder, stood up on the mock-up's shield so that its paper faces the seats."""
    import maxbench as mb
    R = mb.build_recorder("shield_rec", D["col"], mb.materials(), at, 0, length=0.90)
    R["root"].scale = (scale,) * 3
    R["root"].rotation_euler.x = math.radians(lean)
    return R


def scene_a_shaker(scene):
    import flightdeck as FD
    import maxbench as mb
    s = S(99)
    flap, push = W("flaps", s.a), W("pushes", s.a) + 7
    D = FD.build_deck("DECK", scene)
    FD.key_shaker(D, s.a, s.b + 4)
    FD.key_flap(D, flap, "UP", dur=20)
    R = deck_recorder(D, (0.27, 0.88, FD.F + 1.142))
    mb.trace(R, [(push, "down", 1.3, 20)], s.a, x0=0.11, speed=0.0024, w=0.0085)

    cam = seq.Cam(scene, "cam_99", lens=36, fstop=16.0)
    cam.cut(s.a)
    cam.path([
        (s.a, pose((-0.50, 0.42, 0.86), 70, 0.80, 0.32, 36, 16.0)),
        (flap - 4, pose((-0.06, 0.45, 0.83), 82, 0.74, 0.38, 36, 16.0)),
        (flap + 12, pose((0.0, 0.46, 0.84), 84, 0.68, 0.35, 36, 16.0)),
        (push + 10, pose((-0.005, 0.80, 1.25), 89, 0.86, 0.34, 36, 16.0)),
        (s.last, pose((-0.01, 0.80, 1.26), 91, 0.80, 0.32, 36, 16.0)),
    ])
    words.say(cam, s.a, [s.text, s.beats[0].text, s.beats[1].text], [W("stick", s.a), flap, W("MCAS", s.a)], hide=s.b, cut=True, edge=0.05, **LEFT)
    words.check(scene)


# ============================================================================= a_bulletin: shot 100


def scene_a_bulletin(scene):
    import maxdocs as md
    s = S(100)
    P = md.build_docs("BULLETIN", scene)
    knew = W("knew", s.a)
    md.key_highlight(P, knew, knew + 14)
    _, (x, y, z), az, dist, h, lens, fstop = next(v for v in md.VIEWS["BULLETIN"] if v[0] == "sheet")
    p = pose((x - 0.105, y, z), az, dist, h, lens=lens, fstop=fstop)
    cam = seq.shot_cam(scene, s, p, nudge(p, push=0.06, orbit=-2))
    words.say(cam, s.a, s.text, W("crew", s.a), hide=s.b, cut=True, ink=True, edge=0.05, width=0.40, cap=0.06, y=0.30, **LEFT)
    words.check(scene)


# ============================================================================= a_two: shot 101, one move


def switch_box(col, at, scale=1.3, tilt=60.0):
    """The mock-up's STAB TRIM switches (flightdeck_parts' own pieces) in a sloping box that stands on the bench.
    Returns a dict that flightdeck.key_cutout takes."""
    import e2f
    import engine
    import flightdeck_parts as fp
    from mathutils import Vector
    M = fp.materials(engine.materials())
    fp.load_glyphs()
    fp.measure()
    D = {"col": col, "M": M}
    mid = (fp.SLOPE1 - fp.SLOPE0).length / 2 + 0.002
    o, T, N = fp.slope(0.088, mid)
    home = fp.rotm(T, N).to_4x4()
    home.translation = o
    root = e2f.empty("switchbox", (0, 0, 0), col)
    fp.build_switches(D)
    back = home.inverted()
    for i in (0, 1):
        b = D["switch"][i][0].parent
        m = back @ b.matrix_basis
        b.parent = root
        b.matrix_basis = m
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    w, h = 0.170, 2 * mid + 0.012
    for nm, size, loc, key, r in (("face", (w - 0.012, h - 0.012, 0.0030), (0, 0, 0.0038), "d_black", 0.0012), ("plate", (w, h, 0.0045), (0, 0, 0.0005), "d_mod", 0.002)):
        e2f.box("switchbox_" + nm, size, loc, col, M[key], r).parent = root
    fp.lay_text("sb_stab", "STAB TRIM", 0.0105, (0, mid - 0.0300, 0.0057), Y, Z, M["d_mark"], col, root)
    for body, s_ in (("NORMAL", 0.088), ("CUTOUT", 0.050)):
        fp.lay_text("sb_" + body, body, 0.0064, (0, s_ - mid, 0.0057), Y, Z, M["d_mark"], col, root)
    t = math.radians(tilt)
    half = h / 2 + 0.004
    cy, cz = half * math.cos(t), half * math.sin(t)
    lift = cz + 0.022
    side = [(-cy, 0.0), (-cy, lift - cz), (cy, lift + cz), (cy + 0.040, lift + cz - 0.012), (cy + 0.060, 0.0)]
    stand = e2f.empty("switchbox_stand", at, col)
    stand.scale = (scale,) * 3
    e2f.prism("switchbox_case", side, -w / 2 - 0.006, w / 2 + 0.006, col, M["d_body"], 0.002).parent = stand
    root.parent = stand
    root.location = (0, -0.0022 * math.sin(t), lift + 0.0022 * math.cos(t))
    root.rotation_euler = (t, 0, 0)
    D["root"] = stand
    return D


def scene_a_two(scene):
    import flightdeck as FD
    import maxbench as mb
    s = S(101)
    B = mb.build_bench("REC", scene)
    two, did, cut = W("two", s.a), W("did", s.a), W("cut", s.a)
    first = s.a - 46
    mb.trace(B["rec"], [(first, "down", 0.9), (first + 24, "up", 0.5), (two, "down", 0.9), (did, "mark", 1.0, 12)], s.a, x0=0.44, speed=0.0019)
    for o in scene.objects:                       # only the recorder and the switches: the words need a dark, quiet back
        if o.name.startswith(("riser", "trim", "mcasbox", "shelves")):
            o.hide_render = o.hide_viewport = True
    D = switch_box(B["col"], (0.81, -0.22, mb.TOP))
    FD.key_cutout(D, cut)
    v = mb.view_pose("REC", "front")
    x, y, z = v["target"]
    cam = seq.Cam(scene, "cam_101", lens=v["lens"], fstop=v["fstop"])
    cam.cut(s.a)
    cam.path([
        (s.a, pose((0.20, y, z + 0.05), 98, 0.98, 0.56, v["lens"], v["fstop"])),
        (did + 6, pose((0.31, y, z + 0.05), 93, 0.90, 0.52, v["lens"], v["fstop"])),
        (cut + 6, pose((0.57, y - 0.03, z + 0.05), 88, 0.90, 0.46, v["lens"], v["fstop"])),
        (s.last, pose((0.60, y - 0.03, z + 0.05), 86, 0.85, 0.43, v["lens"], v["fstop"])),
    ])
    words.say(cam, s.a, [s.text, s.beats[0].text], [s.a + 2, cut], hide=s.b, cut=True, edge=0.05, **LEFT)
    words.check(scene)


SCENES = [
    seq.Scene("a_plateau", (95, 96), scene_a_plateau, "AIRPORT"),
    seq.Scene("a_needle", (97,), scene_a_needle, "HANGAR"),
    seq.Scene("a_fridge", (98,), scene_a_fridge, "TABLE"),
    seq.Scene("a_shaker", (99,), scene_a_shaker, "DECK"),
    seq.Scene("a_bulletin", (100,), scene_a_bulletin, "DESK"),
    seq.Scene("a_two", (101,), scene_a_two, "BENCH"),
]

if __name__ == "__main__":
    seq.parts_main(8)
