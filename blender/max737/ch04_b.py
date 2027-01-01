"""737 MAX (video 14, photoreal remake), chapter 4, part b: shots 47-55, chapter-local frames 1841-3267 (see seq.py).

Scenes, one .blend each:
  b_manual    DESK, the thick pilot manual: the MCAS page slides out, a slip gets its APPROVED stamp     shot 47
              the same manual open at the glossary, one line highlighted                                 shot 48
  b_display   DECK, the left flight display: the empty message area, AOA DISAGREE lights, a lit line to
              the LEFT VANE tag, the message goes out and is crossed off                                 shots 49-51 (showpiece, ONE camera)
  b_option    DECK, along the wire from the message to the optional box; the unticked option card        shot 52 (showpiece)
  b_ticket    DESK, the work ticket, stamped; the camera goes on closing in                              shots 53 54 (ONE camera)
  b_brochure  DESK, the options brochure, one line highlighted                                           shot 55

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch04.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch04 --stills --scene b_display --jobs 1

Frames that hang on the approved sound (src/max737/sfxCues.ts): the page slides at "leave" (47), the stamps land on
beat 47 + 4 and on "decided" + 6 (53), the message lights on the beat of 49.
Added to the sets here: stamp_tool() (maxpapers' stamp on its handle, in blue, any width) for shots 47 and 53;
'IT CAN WAIT' as the ticket's stamp; option_card(), the option checklist on a floor stand beside the option box.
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

CH = seq.chapter(4)
S = CH.shot
W = CH.W


# ----------------------------------------------------------------------------- desk helpers


def over(x, y, width, elev, turn=0.0, dz=0.0, lens=60, fstop=7.1):
    """A pose over the desk: (x, y) in the middle of the picture, `width` meters of desk across it, looking down at
    `elev` degrees; `turn` swings the camera round the point (+ = to the right)."""
    import desk
    d = width * lens / 36.0
    e = math.radians(elev)
    return seq.pose((x, y, desk.DESK_Z + dz), 90 - turn, d * math.cos(e), d * math.sin(e), lens=lens, fstop=fstop)


def desk_cam(scene, shot, pts):
    cam = seq.Cam(scene, f"cam_{shot.n}", lens=pts[0][1]["lens"], fstop=pts[0][1]["fstop"], clip=(0.03, 60.0)).cut(shot.a)
    if len(pts) == 2:
        cam.drift(pts[0][0], pts[1][0], pts[0][1], pts[1][1])
    else:
        cam.path(pts)
    return cam


def stamp_tool(name, width):
    """maxpapers' rubber stamp on its handle, for an impression `width` wide, with a blue rubber."""
    import desk_props as dp
    import maxpapers as mp
    tool = mp._stamp_tool(name)
    blue = dp.mat("ink_blue")
    for o in tool.root.children_recursive:
        if o.type == "MESH" and o.name.startswith(name + "_rubber"):
            o.data.materials[0] = blue
    k = width / 0.132
    tool.root.scale = (k, 1.0 + (k - 1.0) * 0.4, 1.0)
    return tool


def land(tool, at, turn, f):
    """Down on `at` (desk coordinates of the impression) on frame f, and away again."""
    import maxpapers as mp
    tool.root.rotation_euler = (0, 0, math.radians(turn))
    mp._hide(tool.root)
    mp._land(tool, at, f)


# ============================================================================= b_manual: shots 47 48


def scene_manual(scene):
    import bpy
    import maxpapers as mp
    import papers as pp
    s, g = S(47), S(48)

    # 47: the page slides out of the manual, the slip is stamped
    P = mp.build_papers("MANUAL", scene)
    f0 = W("leave", s.a)
    mp.key_page(P, f0, f0 + 40)
    slip, hit = P["slip"].root, s.beats[0].f + 4
    home = (0.150, -0.165, slip.location.z)
    slip.rotation_euler.z = math.radians(-3.0)
    pp.key_show(slip, hit - 30)
    for o in [P["stamp"]] + list(P["stamp"].children_recursive):        # the slip comes in blank
        pp._hide_key(o, hit - 30, True)
    for f, v in ((hit - 30, (home[0] + 0.34, home[1] - 0.03, home[2])), (hit - 15, home)):
        slip.location = v
        slip.keyframe_insert("location", frame=f)
    pp.key_stamp(P["stamp"], hit)
    tool = stamp_tool("b47_tool", 0.128)
    bpy.context.view_layer.update()
    land(tool, (home[0], home[1], home[2] + 0.0022), -3.0 - 5.0, hit)
    first = [o for o in P["objects"]] + [tool.root] + list(tool.root.children_recursive)

    p0 = over(0.024, -0.050, 0.69, 56, turn=-5, dz=0.02)
    cam = desk_cam(scene, s, [(s.a, p0), (s.last, seq.nudge(p0, push=0.08, orbit=-8))])
    words.say(cam, s.a, s.text, W("MCAS", s.a), hide=s.b, cut=True, ink=True, edge=0.05)
    words.say(cam, s.a, s.beats[0].text, W("regulator", s.beats[0].f), hide=s.b, cut=True, ink=True, edge=0.05, align="RIGHT", x=0.82, y=0.25)   # over the page

    # 48: the glossary
    G = mp.build_papers("GLOSSARY", scene, D=P["D"])
    mp.key_highlight(G, W("mentioned", g.a), W("once", g.a) + 8)
    p0 = over(0.055, -0.028, 0.52, 66, turn=5, dz=0.02)
    cam = desk_cam(scene, g, [(g.a, p0), (g.last, seq.nudge(p0, push=0.14, orbit=5, pan=(0.025, -0.006, 0)))])
    words.say(cam, g.a, g.text, [W("once", g.a), W("in", g.a)], hide=g.b, cut=True, ink=True, edge=0.05)

    roots = lambda objs: [o for o in objs if o.parent is None]  # noqa: E731
    for o in first:
        seq.cut_off(o, g.a) if o.parent is None else None
    seq.only(roots(G["objects"]), g.a, g.b)
    words.check(scene)


# ============================================================================= b_display: shots 49-51, one move


def deck(scene):
    import flightdeck as FD
    return FD, FD.build_deck(scene=scene)


def scene_display(scene):
    FD, D = deck(scene)
    a, b, c = S(49), S(50), S(51)
    FD.show_option(D, 0, 1)                                          # the box belongs to shot 52

    on = a.beats[0].f
    FD.key_message(D, on, "ON")
    v0, v1 = W("tell", b.a), W("vane", b.a)
    for f, t in ((v0, 0.0), (v1 - 8, 0.8), (v1 + 2, 1.0)):
        FD.key_vane_tag(D, f, t)
    off = W("message", c.a)                                           # it sinks, comes back once, and is gone
    for f, st in ((off - 6, "EMPTY"), (off, "ON"), (off + 6, "EMPTY")):
        FD.key_message(D, f, st, dur=5)
    for f, t in ((off + 4, 1.0), (off + 10, 0.8), (off + 22, 0.0)):    # and its line with it
        FD.key_vane_tag(D, f, t)
    FD.key_message(D, W("didn't", c.a) + 2, "X")

    L = FD.view("display")["target"]
    at = lambda dx, dz: (L[0] + dx, L[1], L[2] + dz)  # noqa: E731
    # all in focus: the words must stand close to the lens, in front of the glareshield
    P0 = seq.pose(at(0.22, -0.02), 76, 1.95, 0.78, lens=32, fstop=40.0)
    P1 = seq.pose(at(0.015, 0.030), 84, 0.86, 0.27, lens=34, fstop=40.0)
    P2 = seq.pose(at(-0.110, 0.030), 88, 0.79, 0.23, lens=34, fstop=40.0)
    P3 = seq.pose(at(0.010, 0.014), 94, 0.74, 0.22, lens=34, fstop=40.0)
    cam = seq.Cam(scene, "cam_49", lens=32, fstop=40.0, clip=(0.02, 60.0)).cut(a.a)
    cam.path([(a.a, P0), (W("supposed", a.a) + 20, P1), (b.a, seq.nudge(P1, push=0.05, orbit=2)), (v1 - 20, P2), (c.a, seq.nudge(P2, push=0.04, orbit=2)), (c.last, P3)])

    words.say(cam, a.a, a.text, W("one", a.a), hide=b.a, edge=0.05)
    words.say(cam, b.a, b.text, W("tell", b.a), hide=c.a, edge=0.05)
    words.say(cam, c.a, c.text, W("On", c.a), hide=c.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= b_option: shot 52


def option_card(FD, D, at, yaw, title, item):
    """The option checklist: a card on a clip at the top of a floor stand. Two lines ticked, the named one not."""
    import racks_parts as rp
    M = D["M"]
    A = rp.Piece("optioncard", D["col"], M, at, yaw)
    w, h = 0.300, 0.235
    A.box("d_black", (w + 0.018, 0.006, h + 0.018), (0, 0.005, 0), r=0.002)
    A.box("d_tag", (w, 0.002, h), (0, 0.001, 0))
    A.box("r_alu", (0.090, 0.008, 0.020), (0, -0.001, h / 2 - 0.002), r=0.002)
    y = -0.0006
    A.text(title, 0.0165, (-w / 2 + 0.020, y, h / 2 - 0.036), "r_ink", align="LEFT")
    A.strokes([[(-w / 2 + 0.020, h / 2 - 0.053), (w / 2 - 0.020, h / 2 - 0.053)]], 0.0018, (0, y, 0), "r_ink")
    bx, s = -w / 2 + 0.034, 0.0135
    for z, body in ((0.030, None), (-0.022, item), (-0.074, None)):
        k = 1.0 if body else 0.8
        q = s * k
        A.strokes([[(bx - q, z - q), (bx + q, z - q), (bx + q, z + q), (bx - q, z + q), (bx - q, z - q)]], 0.0022, (0, y, 0), "r_ink")
        if body:
            A.text(body, 0.0205, (bx + 0.026, y, z), "r_ink", align="LEFT")
        else:
            A.strokes([[(bx - 0.006, z), (bx - 0.001, z - 0.007), (bx + 0.010, z + 0.012)]], 0.0034, (0, y * 1.5, 0), "r_ink")
            A.strokes([[(bx + 0.026, z), (bx + 0.100, z)], [(bx + 0.108, z), (bx + 0.150 + 0.3 * abs(z), z)]], 0.0070, (0, y, 0), "d_mod")
    z0 = -at[2]
    A.cyl("r_alu", (0, 0.016, z0 + 0.02), (0, 0.016, -h / 2 + 0.03), 0.012)
    A.lathe("d_black", [(0, 0), (0, 0.15), (0.012, 0.15), (0.020, 0.13), (0.026, 0.03), (0.026, 0)], (0, 0.016, z0), (0, 0, 1), 56)
    A.finish()
    return A.root


def scene_option(scene):
    FD, D = deck(scene)
    s = S(52)
    FD.key_message(D, s.a, "GHOST")
    grow, tied = W("mistake", s.a), W("display", s.a)
    FD.key_option(D, grow, 0.0)
    FD.key_option(D, tied + 14, 1.0)

    box = tuple(FD.fp.BOX_C)
    beat = s.beats[0]
    item = " ".join("OPTIONAL AOA INDICATOR".split()[1:])
    card = option_card(FD, D, (box[0] - 0.385, box[1] - 0.06, box[2] - 0.005), -4, "OPTIONS", item)
    seq.slide(card, beat.f - 8, beat.f + 12, (-0.75, -0.10, 0))

    L = FD.view("display")["target"]
    P0 = seq.pose((L[0] - 0.02, L[1], L[2] - 0.01), 86, 0.82, 0.24, lens=34, fstop=8.0)
    P1 = seq.pose((-0.98, 0.57, 0.955), 93, 1.12, 0.21, lens=34, fstop=8.0)
    P2 = seq.pose((box[0] + 0.02, box[1], box[2] - 0.055), 92, 1.00, 0.15, lens=36, fstop=8.0)
    P3 = seq.pose((box[0] - 0.185, box[1], box[2] - 0.030), 88, 1.05, 0.13, lens=36, fstop=8.0)
    cam = seq.Cam(scene, "cam_52", lens=34, fstop=8.0, clip=(0.02, 60.0)).cut(s.a)
    cam.path([(s.a, P0), (tied - 13, P1), (W("pay", s.a) + 8, P2), (beat.f + 8, P3), (s.last, seq.nudge(P3, push=0.03, orbit=-2))])
    words.say(cam, s.a, [s.text, beat.text], [W("tied", s.a), W("most", beat.f)], hide=s.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= b_ticket: shots 53 54, one move


def scene_ticket(scene):
    import desk_props as dp
    import maxpapers as mp
    import papers as pp
    s, t = S(53), S(54)
    found, wait = s.text.split(" · ")
    P = mp.build_papers("TICKET", scene)
    page = P["page"]
    root = page.root
    w, h = page["size"]
    # the gray lines at the foot make room for the stamp
    for o in P["objects"]:
        if o.name.startswith("body") and o.type == "MESH" and sum(v.co.x for v in o.data.vertices) > 0:
            o.hide_render = o.hide_viewport = True
    sx, sy, turn = 0.030, -h / 2 + 0.026, 4.0
    imp = dp.stamp(wait, root, sx, sy, page["top"] + mp.Z_PEN, size=0.021, turn=turn, material="ink_blue")
    hit = W("decided", s.a) + 6
    pp.key_stamp(imp, hit)
    a = root.rotation_euler.z
    at = (root.location.x + sx * math.cos(a) - sy * math.sin(a), root.location.y + sx * math.sin(a) + sy * math.cos(a), root.location.z + page["top"] + 0.0006)
    land(stamp_tool("b53_tool", 0.175), at, math.degrees(a) + turn, hit)
    # the ticket is laid down as the sentence starts
    end = tuple(root.location)
    for f, v, r in ((s.a, (end[0] + 0.10, end[1] + 0.035, end[2]), a - 0.10), (W("found", s.a) + 10, end, a)):
        root.location = v
        root.rotation_euler.z = r
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)

    p0 = over(0.0, -0.102, 0.48, 60, turn=-4)
    p1 = seq.nudge(p0, push=0.12, orbit=-3, pan=(0.006, -0.004, 0))
    p2 = seq.nudge(p1, push=0.16, orbit=-2, pan=(0.006, -0.008, 0))
    cam = desk_cam(scene, s, [(s.a, p0), (t.a, p1), (t.last, p2)])
    words.say(cam, s.a, [found], W("found", s.a), hide=t.a, ink=True, edge=0.05)
    words.check(scene)


# ============================================================================= b_brochure: shot 55


def scene_brochure(scene):
    import maxpapers as mp
    s = S(55)
    P = mp.build_papers("BROCHURE", scene)
    mp.key_highlight(P, W("alarm", s.a), W("sensor", s.a) + 10)
    p0 = over(-0.092, -0.128, 0.50, 68, turn=3)
    cam = desk_cam(scene, s, [(s.a, p0), (s.last, seq.nudge(p0, push=0.08, orbit=5, pan=(0.012, -0.008, 0)))])
    w = s.text.split()                                               # one sentence, broken into three lines beside the brochure
    sold = W("sold", s.a)
    words.say(cam, s.a, [" ".join(w[:3]), " ".join(w[3:5]), " ".join(w[5:])], [W("one", s.a), sold, sold], hide=s.b, cut=True, ink=True, edge=0.05,
              align="LEFT", x=-0.82, y=0.27)
    words.check(scene)


SCENES = [
    seq.Scene("b_manual", (47, 48), scene_manual, "DESK"),
    seq.Scene("b_display", (49, 50, 51), scene_display, "DECK"),
    seq.Scene("b_option", (52,), scene_option, "DECK"),
    seq.Scene("b_ticket", (53, 54), scene_ticket, "DESK"),
    seq.Scene("b_brochure", (55,), scene_brochure, "DESK"),
]

if __name__ == "__main__":
    seq.parts_main(4)
