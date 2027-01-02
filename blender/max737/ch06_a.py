"""737 MAX (video 14, photoreal remake), chapter 6, part a: shots 72-79, chapter-local frames 0-971 (see seq.py).

Scenes, one .blend each:
  a_dawn      AIRPORT, the runway at dawn: the airliner rolls along it and stays on the ground      shot 72 (showpiece)
  a_shaker    DECK, the two columns of the mock-up: the captain's vibrates, the other is still       shot 73
  a_disagree  DECK, the left and right displays with big speed and altitude numbers that part         shot 74
  a_flaps     AIRCRAFT, level flight over cloud, behind the wing: the flaps slide in, MCAS lights    shot 75 (showpiece)
  a_tape      BENCH, the long chart recorder                                                         shots 76-79 (showpiece, ONE camera)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch06.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch06 --stills --scene a_tape --jobs 1

This is an accident flight: the airplane is seen only on the runway. Shot 75 is a plain white airliner in calm level
flight that shows what flaps are; everything after it happens on the instrument bench.
Added to the sets here: part_drums() (the displays' big numbers without gray patches), hud_box() (the bench's MCAS box riding with the camera, with a red frame that lights) and
calm_carriage() (the pen carriage does not chatter while the recorder runs fast).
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


# ============================================================================= a_dawn: shot 72


def scene_a_dawn(scene):
    import airport as AP
    s = S(72)
    A = AP.build_airport("DAWN", scene)
    J = A["jet"]
    AP.roll(A, J, s.a, s.last, -118.0, 14.0)                 # the takeoff roll only: it does not lift off
    cam = seq.Cam(scene, "cam_72", lens=60, clip=AP.CLIP).cut(s.a)
    AP.pan(A, cam, J, s.a, s.last, at=(38.0, -56.0, 1.9), aim=(0.0, 0.0, 5.6), lens0=86, lens1=40)      # by the runway's edge
    words.say(cam, s.a, s.text, [W("Lion") - 4, W("Lion") + 2], hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_shaker: shot 73


def scene_a_shaker(scene):
    import flightdeck as FD
    s = S(73)
    D = FD.build_deck("DECK", scene)
    FD.show_option(D, s.b, None)                             # the option box belongs to other shots
    FD.key_tape(D, s.a, 150)                                 # just leaving the runway, not the built 250 knots at 8,000 feet
    FD.key_alt(D, s.a, 0)
    FD.key_shaker(D, W("captain's"), s.b + 2, "L", amp=0.35)
    # lower than the "columns" view, so that the wheels stand in the upper part of the picture
    cam = seq.shot_cam(scene, s, pose((-0.06, 0.42, 0.88), 95, 1.05, 0.42, 24, 8.0), pose((-0.20, 0.42, 0.88), 100, 0.88, 0.38, 24, 8.0))
    words.say(cam, s.a, s.text, W("stick"), hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_disagree: shot 74


def part_drums(D):
    """The big numbers are long strips of digits that roll behind a window; the speed's and the altitude's strips lie in
    one plane, and the hidden digits of one showed as gray patches in the other. Give each strip its own depth."""
    for side in "LR":
        for o in D["disp"][side]["readout"]:
            if "_dr" not in o.name:
                continue
            i = int(o.name.split("_dr")[1][0])
            o.location.y -= 0.00015 * i + (0.0007 if "_ralt_" in o.name else 0.0)


def scene_a_disagree(scene):
    import flightdeck as FD
    s = S(74)
    D = FD.build_deck("DECK", scene)
    FD.show_option(D, s.b, None)
    part_drums(D)
    beat = s.beats[0].f
    # the old video's numbers: both 200 / 900, then 183 / 780 and 206 / 980. Here they already differ a little at the cut.
    FD.key_readouts(D, s.a, 195, 202, 860, 920)
    FD.key_readouts(D, beat, 195, 202, 860, 920)
    FD.key_readouts(D, W("numbers"), 183, 206, 780, 980)
    p = FD.view("displays")
    cam = seq.shot_cam(scene, s, nudge(p, push=0.06, orbit=-3, pan=(0, 0, 0.07)), nudge(p, push=0.20, orbit=3, pan=(0, 0, 0.07)))
    words.say(cam, s.a, s.text, [W("Speed"), W("altitude")], hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_flaps: shot 75


def hud_box(cam, frame, x, y, size, depth=1.0):
    """maxbench's MCAS box facing the camera at (x, y) in the picture, `size` frame heights wide, riding with it; a red
    frame behind it lights with the lamp. Returns (the empty it hangs on, the box, the frame's material)."""
    import e2f
    import maxbench as mb
    import bpy
    col = e2f.collection("hud_box")
    B = mb.build_box("hudbox", col, mb.materials(), (0, 0, 0), 0, "MCAS", 1.0)
    e = e2f.empty("hudbox_at", col=col)
    fh = seq.attach(e, cam, frame, x, y, depth)
    e.rotation_euler.y = math.atan(x * fh / depth) * -1.0    # off to the side it turns its face to the camera
    k = size * fh / 0.125                                    # the box is 0.125 m wide at scale 1
    turn = e2f.empty("hudbox_turn", col=col)
    turn.parent = e
    turn.scale = (k, k, k)
    turn.rotation_euler = (math.radians(-90), 0, 0)
    B["root"].parent = turn
    B["root"].location = (0, 0, -0.045)
    mat = words.glow(words.RED).copy()
    mat.name = "hudbox_rim"
    w, h, t = 0.158, 0.124, 0.0055
    for i, (cx, cz, sx, sz) in enumerate(((0, h / 2, w + t, t), (0, -h / 2, w + t, t), (w / 2, 0, t, h), (-w / 2, 0, t, h))):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.name = f"hudbox_rim{i}"
        o.scale = (sx, 0.002, sz)
        o.parent = turn
        o.location = (cx, -0.046, cz)
        o.data.materials.append(mat)
    for o in turn.children_recursive:
        seq.camera_only(o)
    return e, B, mat


def scene_a_flaps(scene):
    import jet
    import maxbench as mb
    import sky
    s = S(75)
    K = sky.build_sky("CLOUD", scene)
    J = jet.build_jet("MAX", "WHITE")
    sky.fly(K, J, s.a, s.b)
    beat = s.beats[0].f
    jet.key_flaps(J, s.a, 1.0)
    jet.key_flaps(J, W("flaps") - 2, 1.0)
    jet.key_flaps(J, W("MCAS") + 6, 0.0)
    p = sky.view_pose("CLOUD", "flaps")
    cam = seq.shot_cam(scene, s, nudge(p, orbit=-7, pan=(0, 0, 0.5)), nudge(p, push=0.10, orbit=5, rise=0.25, pan=(0, 0, 0.5)), clip=sky.CLIP)
    e, B, rim = hud_box(cam, s.a, -0.65, 0.13, 0.20)
    seq.appear(e, beat - 6, 8)
    lit = W("MCAS")
    for f, v in ((lit, 0.0), (lit + 8, 1.0)):
        mb.key_box(B, f, v)
    em = next(n for n in rim.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
    full = em.default_value
    seq.socket_keys(em, [(lit, 0.0), (lit + 8, full)])
    left = dict(align="LEFT", x=-0.82, follow=True)          # over the cloud, clear of the white fuselage
    words.say(cam, s.a, s.text, W("flaps"), hide=s.b, cut=True, edge=0.05, **left)
    words.say(cam, s.a, s.beats[0].text, beat, hide=s.b, cut=True, edge=0.05, y=0.32, **left)
    words.check(scene)


# ============================================================================= a_tape: shots 76-79, one move


def calm_carriage(R, T, a, b):
    """From frame a to b the carriage stays near the middle of the line (a small sway) instead of jumping 60 mm every
    other frame; the ink still comes out under the rail exactly where trace() drew it."""
    o = R["car"]
    for fc in seq.fcurves(o):
        if "location" not in fc.data_path or fc.array_index != 1:
            continue
        ys = [k.co[1] for k in fc.keyframe_points if a <= k.co[0] <= b]
        mid, amp = (min(ys) + max(ys)) / 2, 0.12 * (max(ys) - min(ys))
        for i in reversed([i for i, k in enumerate(fc.keyframe_points) if a < k.co[0]]):
            fc.keyframe_points.remove(fc.keyframe_points[i])
        for i, f in enumerate(range(a + 4, b + 5, 4)):
            fc.keyframe_points.insert(f, mid + (amp if i % 2 else -amp))
        fc.update()


def scene_a_tape(scene):
    import maxbench as mb
    s76, s77, s78, s79 = S(76), S(77), S(78), S(79)
    B = mb.build_bench("TAPE", scene)
    worked, reset = s77.beats[0].f, s77.beats[1].f

    down1 = W("nose", s76.a)                                 # the first red push
    up1, up1_d = W("used", s77.a), worked - W("used", s77.a) - 6      # the captain's answer, done when "Which worked" is said
    again = W("pushed", s78.a)                               # five seconds later
    up2 = again + 16
    # 79: pushes 3 to 21 follow in fast motion; the counter reads 20 on "times", and goes on
    f20 = W("times", s79.a) + 2
    f3 = s79.a - 4
    fr = [f3 + (f20 - f3) * (i / 17.0) for i in range(18)]
    gap = fr[-1] - fr[-2]
    while fr[-1] + gap < s79.last - 8 and len(fr) < 22:
        fr.append(fr[-1] + gap)
    ev = [(down1, "down", 1.0, 16), (up1, "up", 1.0, up1_d), (again, "down", 1.0, 12), (up2, "up", 1.0, 12)]
    for i, f in enumerate(fr):
        d = (fr[i + 1] - f) if i + 1 < len(fr) else gap
        ev += [(f, "down", 1.0, d * 0.40), (f + d * 0.5, "up", 1.0, d * 0.40)]
    x = -1.02
    # it stands left of the MCAS box until the flag is up, goes past it, and stands right of it for the next push
    flag = W("reset", s77.a) - 2
    run = [(s76.a, 0.0), (s77.a, 0.13), (worked, 0.35), (flag + 14, 0.38), (s78.a, 0.63), (f3, 0.82), (s79.last - 4, 1.96), (s79.b + 30, 2.00)]
    T = mb.trace(B["rec"], ev, s76.a, x0=x, drive="pen", run=run)
    calm_carriage(B["rec"], T, f3, s79.b)

    # the gauge: down with each red push, back up with each gold answer
    t = B["trim"]
    for f, v in ((s76.a, 0.0), (down1, 0.0), (down1 + 16, -1.0), (up1, -1.0), (up1 + up1_d, 0.0), (again, 0.0), (again + 12, -1.0), (up2, -1.0), (up2 + 12, 0.0)):
        mb.key_trim(t, f, v)
    # the lamp burns while the software pushes
    for f, v in ((s76.a, 0.0), (down1 - 2, 0.0), (down1 + 2, 1.0), (up1 - 8, 1.0), (up1 + 2, 0.0), (again - 2, 0.0), (again + 2, 1.0), (up2 + 4, 1.0), (up2 + 10, 0.0)):
        mb.key_box(B["box"], f, v)
    mb.key_reset(B["box"], flag)
    mb.key_reset(B["box"], again - 2, up=False)
    step = 8
    mb.key_countdown(B["countdown"], again - 5 * step, step)
    n = [(s76.a, 0), (down1 + 3, 1), (again + 3, 2)] + [(round(f) + 1, 3 + i) for i, f in enumerate(fr)]
    mb.key_count(B["count"], n)

    z = mb.TOP
    cam = seq.Cam(scene, "cam_76", lens=42, fstop=8.0).cut(s76.a)
    cam.path([
        (s76.a, pose((-0.76, -0.10, z + 0.200), 78, 1.16, 0.42, 42, 8.0)),
        (s77.a, pose((-0.75, -0.10, z + 0.205), 82, 1.12, 0.42, 42, 8.0)),
        (worked, pose((-0.68, -0.10, z + 0.210), 87, 1.10, 0.42, 42, 8.0)),
        (flag, pose((-0.54, -0.10, z + 0.225), 91, 1.00, 0.38, 42, 8.0)),
        (s78.a + 6, pose((-0.30, -0.10, z + 0.205), 94, 0.92, 0.38, 42, 8.0)),
        (s78.last, pose((-0.14, -0.10, z + 0.190), 97, 0.94, 0.40, 42, 8.0)),
        (s79.a + 48, pose((0.38, -0.10, z + 0.160), 111, 1.18, 0.48, 42, 8.0)),
        (s79.last, pose((0.50, -0.10, z + 0.150), 117, 1.26, 0.50, 42, 8.0)),
    ])
    ride = dict(follow=True, edge=0.05)
    words.say(cam, s76.a, s76.text, down1, hide=s77.a, **ride)
    words.say(cam, s77.a, s77.text, W("captain", s77.a), hide=s78.a, y=0.44, **ride)
    words.say(cam, worked, s77.beats[0].text, worked, hide=s78.a, y=0.366, **ride)
    words.say(cam, reset, s77.beats[1].text, W("also", s77.a), hide=s78.a, y=0.292, **ride)
    words.say(cam, s78.a, s78.text, s78.a + 8, hide=s79.a, **ride)
    words.say(cam, s79.a, s79.text, W("more", s79.a), hide=s79.b, cut=True, **ride)
    words.check(scene)


SCENES = [
    seq.Scene("a_dawn", (72,), scene_a_dawn, "AIRPORT"),
    seq.Scene("a_shaker", (73,), scene_a_shaker, "DECK"),
    seq.Scene("a_disagree", (74,), scene_a_disagree, "DECK"),
    seq.Scene("a_flaps", (75,), scene_a_flaps, "AIRCRAFT"),
    seq.Scene("a_tape", (76, 77, 78, 79), scene_a_tape, "BENCH"),
]

if __name__ == "__main__":
    seq.parts_main(6)
