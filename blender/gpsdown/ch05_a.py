"""GPS Down (video 17, photoreal remake), chapter 5, part a: shots 74-81, chapter-local frames 0-1044 (see seq.py).

Scenes, one .blend each:
  a_phone    TABLE, the phone in its oak stand; five arcs of satellites swing up behind it       shots 74-77 (showpiece, ONE camera)
  a_cruise   OUTDOORS, the airliner over the clouds                                             shot 78 (showpiece)
  a_beacon   OUTDOORS, the radio beacon and the radar, signals going up, the airliner overhead   shot 79 (showpiece)
  a_denver   TABLE, the relief map of Colorado, the jammed circle round Denver's airport         shot 80
  a_board    BENCH, the split-flap arrivals board flips to ON TIME                               shot 81

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch05.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch05 --stills --scene a_phone --jobs 1

On-screen words are the timeline's `text` fields, all as hud.words (dark ink in the bright rooms).
Added to the sets here: hinge() lets each arc of phone.py's model lie folded back on the table and swing up.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(5)
S = CH.shot
W = CH.W


def ink_words(*a, **k):
    """hud.words in dark ink with a thin pale rim. (hud.words(ink=True) painted the first line white when the text has
    no REAL / SCENARIO tag on screen; this gives such a line the ink as well, and changes nothing once hud does it.)"""
    import hud
    paint = hud._paint
    hud._paint = lambda c: paint(c or hud.INK)
    try:
        return hud.words(*a, ink=True, **dict({"edge": 0.05}, **k))
    finally:
        hud._paint = paint


# ============================================================================= a_phone: shots 74-77, one move


def hinge(A, col):
    """Hang every arc (its wire and its beads) on an axis along the top of the plinth: angle 0 = upright,
    90 = folded back, lying behind the plinth. Returns the five hinge empties."""
    import bpy
    import e2f
    out = []
    for i, roll in enumerate(A["rolls"]):
        z0 = roll.location.z
        h = e2f.empty(f"{A['name']}_hinge{i}", col=col)
        h.parent = A["root"]
        h.location = (0, 0, z0)
        wire = bpy.data.objects[f"{A['name']}_wire{i}"]
        for o in (wire, roll):
            at = o.location.copy()
            o.parent = h
            o.location = (at.x, at.y, at.z - z0)
        out.append(h)
    return out


def swing(h, f0, f1, over=4.0):
    """Swing an arc up from its folded place: a little past upright, then still."""
    seq.keys(h, "rotation_euler", [(f0, math.radians(-88)), (f1, math.radians(over)), (f1 + 9, 0.0)], index=0)


def scene_a_phone(scene):
    import bpy
    import e2f
    import hud
    import phone
    import table
    s74, s75, s76, s77 = S(74), S(75), S(76), S(77)
    table.build_table(**dict(phone.ROOM, back=("jars", "books", "rolls")))      # no pen cup: it stood behind the words
    for o in bpy.data.objects:                       # the plant on the sideboard would stand right behind the words
        if o.name.startswith("room_plant"):
            o.hide_render = True
    col = e2f.collection("phone")
    Q = phone.phone(col, pose="stand")
    A = phone.arcs(col)
    K = phone.coffee(col, loc=(-0.315, -0.215, 0.0))
    hinges = hinge(A, col)

    # the screen lights on the beat; only the GPS bar is on until the other systems come up
    lit = s74.beats[0].f
    phone.set_screen(Q, 0.0, lit - 1)
    phone.set_screen(Q, 1.0, lit + 6)
    seq.val_keys(K["steam"], "phase", [(0, 0.0), (s77.b, s77.b / 30.0)], linear=True)

    # 75: the first arc at "one", the other four at "listens to five"
    one = W("one", s75.a)
    five = W("listens", s75.a)
    ups = [one - 14] + [five - 2 + 7 * k for k in range(4)]
    for i, f in enumerate(ups):
        swing(hinges[i], f, f + 20)
        phone.set_arc(A, i, 0.0, f + 4)
        phone.set_arc(A, i, 1.0, f + 18)
        if i:
            phone.set_bar(Q, i, 0.0, f + 8)
            phone.set_bar(Q, i, 1.0, f + 18)
        d = 8.0 if i % 2 else -8.0
        seq.keys(A["rolls"][i], "rotation_euler", [(f, math.radians(-d)), (s77.b, math.radians(d))], linear=True, index=1)

    # 76: GPS goes gray; the halo widens a little and settles
    gone = W("away", s76.a)
    phone.set_arc(A, 0, 1.0, gone - 2)
    phone.set_arc(A, 0, 0.0, gone + 10)
    phone.set_bar(Q, 0, 1.0, gone - 2)
    phone.set_bar(Q, 0, 0.0, gone + 10)
    dot = W("dot", s76.a)
    for f, r in ((dot - 4, 8.0), (dot + 14, 17.0), (dot + 36, 13.0)):
        phone.set_halo(Q, r, f)

    cam = seq.Cam(scene, "cam_74", lens=50, fstop=5.6)
    cam.cut(s74.a)
    cam.path([
        (s74.a, pose((-0.060, -0.17, 0.074), 112, 0.55, 0.20, 50, 5.6)),
        (lit + 10, pose((-0.064, -0.17, 0.070), 106, 0.50, 0.15, 50, 5.6)),
        (five + 4, pose((-0.115, -0.13, 0.108), 97, 0.99, 0.26, 50, 5.6)),
        (gone, pose((-0.100, -0.14, 0.114), 92, 0.93, 0.17, 50, 5.6)),
        (s77.a, pose((-0.095, -0.14, 0.116), 89, 0.90, 0.15, 50, 5.6)),
        (s77.last, pose((-0.088, -0.14, 0.117), 84, 0.87, 0.13, 50, 5.6)),
    ])
    bar = hud.daybar(cam, scene, s74.a, s74.b, 1, tag="SCENARIO", ink=True)
    seq.keys(bar["group"], "scale", [(s74.b - 9, (1, 1, 1)), (s74.b - 1, (0.001,) * 3)])
    L = dict(align="LEFT", x=-0.82, width=0.34, follow=True)
    ink_words(cam, s74.a, s74.text, [0, 0, W("thing")], hide=s74.b + 8, bar="SCENARIO", **L)
    ink_words(cam, lit, s74.beats[0].text, lit + 4, hide=s74.b + 8, y=0.225, **dict(L, width=0.42))
    ink_words(cam, s75.a, s75.text, [max(W("modern", s75.a), s75.a + 9), five - 6], hide=s76.a + 8, y=0.34, **L)
    ink_words(cam, s76.a, s76.text, [gone, W("blue", s76.a)], hide=s77.a + 8, y=0.34, **L)
    ink_words(cam, s77.a, s77.text, W("first", s77.a), hide=s77.b, cut=True, y=0.34, **L)
    hud.check(scene)


# ============================================================================= a_cruise: shot 78


def scene_a_cruise(scene):
    import airfield as AF
    import hud
    s = S(78)
    st = AF.build_airfield("CRUISE", scene)
    AF.cruise(st, s.a, s.b)
    cam = seq.shot_cam(scene, s, pose((1.0, 0.0, 1.9), 24, 51.0, 5.0, 36), pose((0.0, 0.0, 1.5), 42, 47.0, 6.5, 36), clip=AF.CLIP)
    hud.words(cam, s.a, s.text, W("Airliners", s.a - 5), hide=s.b, cut=True, edge=0.05, y=0.42)
    hud.check(scene)


# ============================================================================= a_beacon: shot 79


def scene_a_beacon(scene):
    import airfield as AF
    import hud
    s = S(79)
    st = AF.build_airfield("BEACON", scene)
    AF.spin(st, s.a, s.b, 0.16, start_deg=31.0)      # the beam sweeps past the airliner side-on after "radar"
    AF.overfly(st, s.a, s.b, x0=-125.0, x1=70.0, y=400.0)      # a little farther off than built: it stays under the words
    beacons, radar = W("beacons", s.a), W("radar", s.a)
    AF.val(st, "beacon_on", [(s.a, 0.0), (beacons - 12, 0.0), (beacons + 6, 1.0)])
    AF.val(st, "radar_on", [(s.a, 0.0), (radar - 6, 0.0), (radar + 8, 1.0)])
    AF.run(st, "beacon_phase", s.a, s.b)
    AF.run(st, "radar_phase", s.a, s.b)
    v = AF.view_pose("BEACON", "both")
    cam = seq.shot_cam(scene, s, seq.nudge(v, orbit=9), seq.nudge(v, push=0.12, orbit=-5), clip=AF.CLIP)
    hud.words(cam, s.a, s.text, W("kept", s.a), hide=s.b, cut=True, edge=0.05, width=0.6, y=0.43)
    hud.check(scene)


# ============================================================================= a_denver: shot 80


def scene_a_denver(scene):
    import gpsmaps
    import hud
    s = S(80)
    d = gpsmaps.build_gpsmaps("COLORADO")
    mp = d["map"]
    stray, jammed = W("stray", s.a), W("jammed", s.a)
    mp.transmitter_on(0.0, stray - 1)
    mp.transmitter_on(1.0, stray + 5)
    mp.jam(0.004, 0.0, jammed - 6)
    mp.jam(gpsmaps.JAM_R, 1.0, jammed + 22)
    for f, x in ((s.a, 0.0), (s.b, (s.b - s.a) / 30.0 * 0.8)):
        mp.set_value("jam_phase", x, f)
    at = d["at"]["transmitter"]
    p0 = pose((at[0] - 0.10, at[1] + 0.02, 0.02), 98, 0.62, 0.42, 40, 5.6)
    p1 = pose((at[0] - 0.045, at[1] + 0.072, 0.02), 112, 0.44, 0.27, 40, 5.6)
    cam = seq.shot_cam(scene, s, p0, p1)
    ink_words(cam, s.a, s.text, [s.a, W("January", s.a), W("Denver's", s.a), W("thirty-three", s.a)], hide=s.b, cut=True, tagline=True, y=0.42)
    hud.check(scene)


# ============================================================================= a_board: shot 81


def scene_a_board(scene):
    import boards
    import hud
    s = S(81)
    boards.room_world(scene, "ARRIVALS")
    A = boards.build_boards("ARRIVALS")
    boards.key_wave(A, s.a + 6)
    cam = seq.shot_cam(scene, s, pose((0.1, 0.0, 3.20), 99, 6.5, -1.00, 38, 4.0), pose((0.1, 0.0, 3.17), 90, 5.75, -0.92, 38, 4.0), clip=(0.05, 80.0))
    hud.words(cam, s.a, s.text, [s.a, s.a, W("couldn't", s.a)], hide=s.b, cut=True, tagline=True, edge=0.05)
    hud.check(scene)


SCENES = [
    seq.Scene("a_phone", (74, 75, 76, 77), scene_a_phone, "TABLE"),
    seq.Scene("a_cruise", (78,), scene_a_cruise, "OUTDOORS"),
    seq.Scene("a_beacon", (79,), scene_a_beacon, "OUTDOORS"),
    seq.Scene("a_denver", (80,), scene_a_denver, "TABLE"),
    seq.Scene("a_board", (81,), scene_a_board, "BENCH"),
]

if __name__ == "__main__":
    seq.parts_main(5)
