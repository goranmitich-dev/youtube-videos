"""737 MAX (video 14, photoreal remake), chapter 11, part a: shots 133-140, chapter-local frames 0-1083 (see seq.py).

Scenes, one .blend each:
  a_diag    DESK, the post-mortem form on its clipboard: the title is written in, five blank lines      shot 133
  a_one     DESK, symptom 1: the promise plaque on the blueprint, the sales line, the two cards         shots 134-136
  a_grew    HANGAR, symptom 2: the tail rig, its wedge grows, the analysis page beside it does not      shots 137, 138
  a_frame   DESK, the safety analysis, still v1, slides into a picture frame and gets a price tag       shots 139, 140

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch11.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch11 --stills --scene a_one --jobs 1

On-screen words are the timeline's strings. DIAGNOSIS and THE SINGLE-SENSOR SYNDROME are printed on the form by
maxdocs, 5 SYMPTOMS is added to the form here; everything else is words.say.
Added to the sets here: 5 SYMPTOMS on the form (133); the brass plaque taken off its easel and laid on the blueprint,
whose drawing wipes in from it (134); the stamp tool that brings the spec stamp (135); the analysis page on the
rig's document stand, which is moved next to the protractor for 137.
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

CH = seq.chapter(11)
S = CH.shot
W = CH.W
GAP = 0.32            # degrees of daylight between two stacked wedges (138)
INK = dict(ink=True, edge=0.05)


def over_desk(x, y, width, elev, up=0.0, az=90.0, fstop=5.6, lens=60):
    """A pose that sees `width` meters of the desk around (x, y) from `elev` degrees; `up` lifts that point in the
    picture by this fraction of the frame height."""
    import desk
    e = math.radians(elev)
    d = width * lens / 36.0
    return pose((x, y - up * width * 0.5625 / math.sin(e), desk.DESK_Z), az, d * math.cos(e), d * math.sin(e), lens=lens, fstop=fstop)


def no_hat():
    """Take the desk's white hard hat out of the picture: it stands behind the words and at the frame's edge."""
    import bpy
    for o in bpy.data.objects:
        if o.name.startswith("hard_hat"):
            for q in [o, *o.children_recursive]:
                q.hide_render = True


# ============================================================================= a_diag: shot 133


def scene_a_diag(scene):
    import maxdocs as md
    s = S(133)
    title, five = s.beats
    P = md.build_docs("DIAG", scene, heading=s.text, title=title.text)
    md.key_title(P, W("single-sensor") - 8, W("syndrome") + 8)
    # "5 SYMPTOMS": printed at the right end of the form's heading line, in the heading's own size and height
    head = next(o for o in P["clipboard"].root.children_recursive if o.type == "FONT" and o.data.body == s.text)
    head.data.size *= 1.52                                   # the set's heading reads at 30 px from here
    head.location.y -= 0.0055
    rule_right = max(v.co.x for o in head.parent.children if o.name.startswith("rule") for v in o.data.vertices)
    t = md.T(head.parent, five.text, head.data.size, rule_right, head.location.y, 0.0, align="RIGHT", spacing=1.08)
    t.location.z = head.location.z
    seq.appear(t, W("five"))
    for i, n in enumerate(P["nums"]):
        seq.appear(n, W("symptoms", five.f) - 4 + 4 * i, 8)
    cam = seq.Cam(scene, "cam_133", lens=60, fstop=5.6)
    cam.cut(s.a)
    near = over_desk(-0.055, -0.060, 0.46, 60, up=0.06, az=96)
    full = over_desk(0.0, -0.105, 0.54, 68, up=0.075, az=90)
    cam.path([(s.a, near), (W("five") - 30, nudge(near, push=-0.05, pan=(0.012, 0, 0), orbit=-1.5)), (W("symptoms") + 8, full), (s.last, nudge(full, push=0.012))])
    words.check(scene)



# ============================================================================= a_one: shots 134-136


def lay_plaque(P, scale):
    """maxtable's brass promise plaque without its easel, lying face up on the blueprint."""
    import bpy
    import e2f
    import maxtable_parts as mtp
    col = e2f.collection("a_one_plaque")
    q = mtp.plaque_easel(col, (0, 0, 0), 0, None, "promise")
    plate = q["plaque"]
    keep = {plate, *plate.children_recursive}
    for o in [q["root"], *q["root"].children_recursive]:
        if o not in keep:
            bpy.data.objects.remove(o)
    root = e2f.empty("promise_flat", col=col)
    plate.parent = root
    plate.location = (0, 0, 0)
    plate.rotation_euler = (math.radians(-90), 0, 0)          # its face, -Y, turns up to +Z
    bpy.context.view_layer.update()
    lo = min((root.matrix_world.inverted() @ o.matrix_world @ v.co).z for o in keep if o.type == "MESH" for v in o.data.vertices)
    plate.location = (0, -max(o.dimensions.z for o in keep if o.type == "MESH") / 2, -lo)
    root.scale = (scale,) * 3
    return root


def scene_a_one(scene):
    import bpy
    import maxdocs as md
    import maxpapers as mp
    s4, s5, s6 = S(134), S(135), S(136)
    P = md.build_docs("ONE", scene)

    no_hat()

    # 134: the plaque slides onto the sheet; the design draws itself upward from it
    plq = lay_plaque(P, 0.60)
    plq.location = (P["plaque_spot"].location.x - 0.085, P["plaque_spot"].location.y - 0.039, P["plaque_spot"].location.z)
    plq.rotation_euler = (0, 0, math.radians(4))
    seq.slide(plq, s4.a, W("requirement") + 3, (-0.42, -0.02, 0.0))
    draw = next(o for o in P["blueprint"].root.children_recursive if o.name.startswith("draw"))
    ink = seq.add_reveal(seq.own_material(draw, "wipe"), coord="OBJECT", axis="Y", soft=0.012)
    ys = [v.co.y for v in draw.data.vertices]
    seq.val_keys(ink, "reveal", [(W("requirement") + 3, min(ys) - 0.001), (W("design") + 14, max(ys) + 0.02)])
    p4 = over_desk(-0.02, -0.115, 0.71, 58, up=-0.02, az=96)
    c4 = seq.shot_cam(scene, s4, p4, push=0.05, orbit=-4)
    words.say(c4, s4.a, [s4.text, s4.beats[0].text], [s4.a, W("requirement")], hide=s4.b, cut=True, **INK)

    # 135: the sales line slides in; the stamp comes down on it
    md.key_brochure(P, s5.a + 14)
    land = W("became") + 4
    md.key_spec(P, land)
    bpy.context.view_layer.update()
    spec = P["spec"]
    tool = mp._stamp_tool("spec_tool")
    for o in tool.root.children_recursive:
        if o.name.startswith("spec_tool_rubber"):
            o.data.materials[0] = next(c for c in spec.children if c.type == "FONT").data.materials[0]
    tool.root.scale = (1.55, 1.0, 1.2)
    m = P["brochure"].root.matrix_world
    x_end = 0.52                                             # where l_one lays the brochure (key_brochure left it there)
    at = spec.matrix_world.translation
    tool.root.rotation_euler = (0, 0, m.to_euler().z + spec.rotation_euler.z)
    mp._hide(tool.root)
    mp._land(tool, (at.x - m.translation.x + x_end, at.y, at.z + 0.0006), land)
    p5 = over_desk(0.52, -0.085, 0.58, 56, up=-0.02, az=84)
    c5 = seq.shot_cam(scene, s5, p5, push=0.07, orbit=5)
    words.say(c5, s5.a, [s5.text, s5.beats[0].text], [s5.a + 4, land + 21], hide=s5.b, cut=True, **INK)

    # 136: an arrow to each card as it is named
    for g, c, a in ((P["arrows"][0], P["two"][0], W("hiding")), (P["arrows"][1], P["two"][1], W("skipping"))):
        _grow_arrow(g, a, a + 12)
        c.root.scale = (1.16, 1.16, 1.16)                     # their words at about 38 px
        bpy.context.view_layer.update()
        seq.slide(c.root, a + 4, a + 18, (0.0, -0.30, 0.0))
    p6 = over_desk(0.52, -0.150, 0.67, 62, up=0.015, az=95)
    c6 = seq.shot_cam(scene, s6, p6, push=0.06, orbit=-6)
    words.say(c6, s6.a, s6.text, W("every", s6.a) + 2, hide=s6.b, cut=True, **INK)
    words.check(scene)


def _grow_arrow(g, f0, f1):
    """Wipe a printed arrow in from its tail (top) to its head."""
    import maxdocs as md
    parts = [o for o in g.children_recursive if o.type == "MESH"]
    ys = [v.co.y for o in parts for v in o.data.vertices]
    md.key_show(g, f0)
    for o in parts:
        # the wipe shows what lies BELOW the front, so the arrow is turned round in the material's eyes: use -Y
        m = seq.own_material(o, g.name)
        _reveal_down(m)
        seq.val_keys(m, "reveal", [(f0, max(ys)), (f1, min(ys) - 0.01)])


def _reveal_down(mat, soft=0.004):
    """seq.add_reveal the other way round: it shows where the object's Y is ABOVE the Value node."""
    seq.add_reveal(mat, coord="OBJECT", axis="Y", soft=soft)
    nt = mat.node_tree
    sub = next(n for n in nt.nodes if n.type == "MATH" and n.operation == "SUBTRACT"
               and n.inputs[0].links and n.inputs[0].links[0].from_node.name == "reveal")
    a, b = sub.inputs[0].links[0].from_socket, sub.inputs[1].links[0].from_socket
    nt.links.new(b, sub.inputs[0])
    nt.links.new(a, sub.inputs[1])


# ============================================================================= a_grew: shots 137, 138


def page_on_stand(T, at):
    """The safety-analysis page (maxpapers' own) on the rig's document stand, and the stand moved to `at`."""
    import bpy
    import desk_props as dp
    import maxpapers as mp
    import trimsys as TS
    dp.use_collection(T["col"])
    pg = mp._doc("a_page", "SAFETY ANALYSIS", 6.5, "v1")
    h = max(o.dimensions.y for o in pg.root.children_recursive if o.type == "MESH")
    k = 1.75
    pg.root.parent = T["page_stand"]
    pg.root.rotation_euler = (math.radians(90), 0, 0)
    pg.root.scale = (k, k, k)
    pg.root.location = (0, 0, h * k / 2 + 0.002)
    d = [a - b for a, b in zip(at, TS.PAGE_AT)]
    tray = T["page_stand"].parent
    for o in [tray] + [o for o in bpy.data.objects if o.name.startswith("ts_standpost")]:
        o.location = (o.location.x + d[0], o.location.y + d[1], o.location.z + d[2])
        if o is not tray:
            o.location.y += 0.03                                # its clamp came through the tray and the page
    tray.rotation_euler.z = -tray.rotation_euler.z / 2          # it stands left of the rig now: turned to the camera
    return pg


def scene_a_grew(scene):
    import trimsys as TS
    s7, s8 = S(137), S(138)
    T = TS.build_trimsys("RIG", scene, page=True)
    page_on_stand(T, (-2.13, -0.42, 1.53))
    small, big = 0.6, 2.5

    # 137: the wedge in place grows from the first patch to the second; the page beside it stays as it is
    grew = W("grew")
    for w, face in (("high", "front"), ("low", "down"), ("version", "front")):
        TS.key_plate(T, w, 0, face, 1)
    TS.key_tail(T, 0, small)
    TS.key_wedge(T, 0, small)
    TS.key_wedge(T, grew - 6, small)
    TS.key_wedge(T, grew + 14, big)
    TS.key_tail(T, grew - 6, small)
    TS.key_step(T, grew - 6, big - small, 20)
    TS.key_wedge(T, s8.a - 1, big)
    TS.key_tail(T, s8.a - 1, big)

    # 138: from the start again, whole rig: small and high-speed, then powerful, then again and again
    TS.key_wedge(T, s8.a, small)
    TS.key_tail(T, s8.a, small)
    TS.key_blade(T, s8.a - 1, 0.0)
    TS.key_blade(T, s8.a, small)
    turned = W("turned")
    TS.key_version(T, turned, 2)
    TS.key_plate(T, "high", turned + 3, "back")
    TS.key_plate(T, "low", turned + 7, "front")
    TS.key_wedge(T, turned + 6, small)
    TS.key_blade(T, turned + 6, small)
    TS.key_wedge(T, turned + 20, big)
    TS.key_blade(T, turned + 20, big)
    TS.key_step(T, turned + 6, big - small, 14)
    TS.key_count(T, turned + 14, 1)
    for i, f in enumerate((W("could"), W("itself") - 2)):
        again = T["blade"].copy()                            # each push lays its own wedge on top of the last one
        again.data = T["blade"].data.copy()
        again.name = f"ts_blade_again{i}"
        T["col"].objects.link(again)
        again.data.shape_keys.animation_data_clear()
        again.rotation_euler[1] = math.radians(big * (i + 1) + GAP)
        seq.keys(again.data.shape_keys.key_blocks["deg"], "value", [(f, 0.0), (f + 12, big - GAP)])
        seq.only([again], f, s8.b)
        TS.key_step(T, f, big, 12)
        TS.key_count(T, f + 6, i + 2)

    c7 = seq.Cam(scene, "cam_137", lens=45, fstop=8.0)
    c7.cut(s7.a)
    q = TS.view_pose("RIG", "protractor")
    a = dict(q, target=(-1.48, -0.20, 1.86), dist=1.95, lens=45, fstop=8.0)
    b = dict(q, target=(-1.72, -0.25, 1.86), az=92, dist=2.35, lens=45, fstop=8.0)
    c7.path([(s7.a, a), (grew - 4, nudge(a, push=0.02)), (W("paperwork") + 8, b), (s7.last, nudge(b, push=0.02))])
    words.say(c7, s7.a, [s7.text, s7.beats[0].text], [s7.a, W("fix")], hide=s7.b, cut=True, y=0.43, edge=0.05)

    v = TS.view_pose("RIG", "three")
    c8 = seq.shot_cam(scene, s8, dict(v, az=66, target=(-0.33, 0.0, 1.62)), push=0.05, orbit=10, rise=-0.15)
    words.say(c8, s8.a, s8.text, W("small", s8.a), hide=s8.b, cut=True, edge=0.05)
    words.check(scene)


# ============================================================================= a_frame: shots 139, 140


def scene_a_frame(scene):
    import desk_props as dp
    import maxpapers as mp
    s9, s0 = S(139), S(140)
    P = mp.build_papers("FRAME", scene, tag="$")
    no_hat()
    x0, y0 = P["start"][:2]
    seq.only([P["frame"].root], s0.a, s0.b)                  # the empty frame belongs to shot 140
    p9 = over_desk(x0 + 0.005, y0, 0.58, 58, up=-0.03, az=98, fstop=4.5)
    c9 = seq.shot_cam(scene, s9, p9, push=0.07, orbit=-5)
    words.say(c9, s9.a, s9.text, s9.a + 4, hide=s9.b, cut=True, **INK)

    mp.key_frame(P, W("risk", s0.a) - 2, W("doesn't", s0.a) + 12)
    tag = P["tag"].root
    f = W("souvenir")
    tag.location = (tag.location.x + 0.045, tag.location.y + 0.085, P["D"]["top"] + 0.0085)
    tag.scale = (1.7, 1.7, 1.7)
    tag.rotation_euler.y = math.radians(6)                     # from the frame's edge down to the desk
    for o in tag.children_recursive:
        if o.type == "FONT":
            o.data.size *= 1.6
            o.location.y *= 1.6
        elif o.name.startswith("mx_tag") and "string" not in o.name:
            o.data.materials[0] = dp.mat("ivory")              # manila is the desk's own color
    seq.slide(tag, f - 16, f + 2, (0.34, -0.05, 0.05))
    x1, y1 = P["end"][:2]
    wide = over_desk(0.5 * (x0 + x1) + 0.02, y1 - 0.005, 0.78, 62, up=-0.065, az=90)
    near = over_desk(x1 + 0.045, y1 - 0.005, 0.79, 60, up=-0.065, az=85)
    c0 = seq.Cam(scene, "cam_140", lens=60, fstop=5.6)
    c0.cut(s0.a)
    c0.path([(s0.a, wide), (W("risk", s0.a), nudge(wide, push=0.02)), (W("longer", s0.a) + 20, near), (s0.last, nudge(near, push=0.04, orbit=-2))])
    words.say(c0, s0.a, [s0.text, s0.beats[0].text], [W("design", s0.a), f], hide=s0.b, cut=True, **INK)
    words.check(scene)


SCENES = [
    seq.Scene("a_diag", (133,), scene_a_diag, "DESK"),
    seq.Scene("a_one", (134, 135, 136), scene_a_one, "DESK"),
    seq.Scene("a_grew", (137, 138), scene_a_grew, "HANGAR"),
    seq.Scene("a_frame", (139, 140), scene_a_frame, "DESK"),
]

if __name__ == "__main__":
    seq.parts_main(11)
