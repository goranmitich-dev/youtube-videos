"""GPS Down (video 17, photoreal remake), chapter 5 "Day 1: where am I?", part c: shots 92-99.

Frames here are chapter-local (0 = the chapter's first video frame; see seq.py). Five scenes, one .blend each:
  c_gauge     BENCH, the big round gauge: the needle falls from 100% to 50% on "half"            shot 92
  c_farm      OUTDOORS, Solar Superstorm's field from above in spring, bare soil                  shots 93, 95 (showpieces)
              93: one tractor on a guidance line draws straight rows; 95: a second tractor, steered by hand,
              strays on "The rest" and its rows run over the rows beside them
  c_corn      TABLE, the glass cylinder fills with corn to the 58% mark; the REAL card beside it   shot 94
  c_planting  DESK, the planting calendar: the slow line eats the green window                     shot 96
  c_dispatch  BENCH, the empty dispatch desk: wall map, call card, headset                         shots 97, 98, 99

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch05.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch05 --stills --scene c_farm --jobs 1

On-screen words are the timeline's `text` fields. Shot 94's are printed on a standing card and shot 96's on a paper
strip; the others are hud.words. Added here to the sets: the second tractor, its hand-steered path and the dashed
guidance line of the first (c_farm), the REAL card (c_corn), the paper strip (c_planting).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import pose, nudge  # noqa: E402

CH = seq.chapter(5)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def view_pose(v, **over):
    """A set module's VIEWS row (name, target, az, dist, height, lens, fstop, ...) as a seq pose."""
    p = dict(zip(("target", "az", "dist", "height", "lens", "fstop"), v[1:7]))
    p.update(over)
    return p


def break_text(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


# ============================================================================= 92: the gauge


def scene_c_gauge(scene):
    import hud
    import racks
    import racks_parts as rp
    s = S(92)
    R = racks.build_racks("GAUGE")
    half = W("half", s.a)
    rp.gauge_drop(R["gauge"], half - 6, half + 20, 100, 50)
    p0 = pose((0.0, -0.12, 1.292), 79, 1.62, 0.08, lens=45, fstop=2.8)
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.10, orbit=8))
    hud.words(cam, s.a, s.text, W("expert's", s.a), hide=s.b, cut=True, y=0.415, edge=0.05)
    hud.check(scene)


# ============================================================================= 93, 95: the field

AUTO, HAND = 3, 5                     # the passes of the two tractors; pass 4 between them is still bare
HAND_Y, AUTO_Y = 0.0, 12.16           # their middle lines
STRAY_X = -3.0                        # where the hand-steered one leaves its line


def hand_path(S_, i, x):
    """land.path_y for this scene: a stronger, quicker stray than the set's own. It runs over the rows beside it first
    (toward -Y), then swings back and leaves a gap."""
    import numpy as np
    w, x0 = S_["wander"][i]
    x = np.asarray(x, float)
    t = np.clip((x - x0) / 7.0, 0, 1)
    q = np.maximum(x - x0, 0.0)
    return S_["rows_y"][i] - w * t * t * (3 - 2 * t) * (np.sin(q * 0.20) + 0.16 * np.sin(q * 0.47 + 0.4))


def guide_line(col, tractor_root):
    """The satellite guidance line: thin pale blue dashes on the soil ahead of the tractor, fixed to the ground."""
    import bpy
    import e2f
    m = bpy.data.materials.new("guide_line")
    m.use_nodes = True
    nd = e2f.Nodes(m.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(nd.new("ShaderNodeNewGeometry").outputs["Position"], sep.inputs[0])
    dash = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", sep.outputs["X"], 400.0), 2.0)), 0.6)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(0.42, 0.74, 1.0), "Strength": 1.5})
    tr = nd.new("ShaderNodeBsdfTransparent")
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(dash, mx.inputs[0])
    nd.l.new(tr.outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    me = bpy.data.meshes.new("guide_line")
    me.from_pydata([(5.0, -0.09, 0.16), (90.0, -0.09, 0.16), (90.0, 0.09, 0.16), (5.0, 0.09, 0.16)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = e2f.link(bpy.data.objects.new("guide_line", me), col)
    o.parent = tractor_root
    return seq.camera_only(o)


def scene_c_farm(scene):
    import hud
    import land
    seq.fix_path()
    s, t = S(93), S(95)
    land.path_y = hand_path
    land.TOP_AIR = dict(land.TOP_AIR, lamp=(27.0, 122.0))
    L = land.build_land("FIELD_TOP", active=HAND, wander=2.1, wander_from=STRAY_X, others="none", planted_to=-20.0)
    hand = L["tractor"]
    A = dict(L, active=AUTO, tractor=land.tractor(L["col"]))
    guide_line(L["col"], A["tractor"]["root"])
    # what is planted already: above the first tractor always; below the second one from shot 95 on
    for i, sock in enumerate(L["planted"]):
        if i < AUTO:
            sock.default_value = 200.0
        elif i > HAND:
            seq.socket_keys(sock, [(0, -200.0), (t.a - 1, -200.0), (t.a, 200.0)], linear=True)
    land.plant(A, s.a, -13.0, s.last, 4.5)
    land.plant(A, t.a, -9.0, t.last, 19.0)
    land.plant(L, t.a, -17.0, t.last, 11.0)
    seq.socket_keys(L["planted"][HAND], [(0, -200.0), (t.a - 1, -200.0)], linear=True)
    seq.only([hand["root"]], t.a, t.b)

    # 93: from straight above, down and round behind the tractor as it draws its rows
    cam = seq.Cam(scene, "cam_93", lens=35, clip=land.CLIP).cut(s.a)
    cam.path([(s.a, pose((-8.0, AUTO_Y - 0.5, 0), 90, 8.0, 46.0, lens=35)),
              (s.last, pose((6.5, AUTO_Y - 0.5, 0), 118, 21.0, 24.0, lens=35))])
    hud.words(cam, s.a, s.text, [W("Then", s.a) + 4, W("It's", s.a) - 5], hide=s.b, cut=True, edge=0.05)
    # 95: both tractors
    cam = seq.Cam(scene, "cam_95", lens=35, clip=land.CLIP).cut(t.a)
    cam.path([(t.a, pose((-4.0, 3.2, 0), 84, 27.0, 54.0, lens=35)),
              (t.last, pose((9.0, 3.2, 0), 100, 30.0, 45.0, lens=35))])
    hud.words(cam, t.a, t.text, [W("Some", t.a) + 4, W("rest", t.a)], hide=t.b, cut=True, x=-0.82, align="LEFT", edge=0.05)
    hud.check(scene)


# ============================================================================= 94: the corn


def real_card(col, text, w=0.40, h=0.315):
    """A card on a small wooden foot. REAL in gold on a dark band, the words under it. Returns its root (foot at z 0)."""
    import desk_props as dp
    import hud
    import e2f
    dp.use_collection(col)
    tag, body = text.split(" · ")
    lines = break_text(body, "58% OF U.S.", "CORN ACRES:", "AUTO-STEER", "OR GUIDANCE", "(USDA)")
    root = dp.emp("corn_card")
    dp.slab("corn_card_foot", w * 0.62, 0.044, 0.014, dp.mat_wood("card_foot", (0.40, 0.25, 0.13), (0.24, 0.13, 0.06), rough=0.5), root, bevel=0.003)
    face = dp.emp("corn_card_face", root, (0, -0.002, 0.012 + h / 2), (rad(84), 0, 0))
    dp.slab("corn_card_sheet", w, h, 0.0022, dp.mat("paper"), face, z=-0.0022, bevel=0.0006)
    band = 0.066
    dp.slab("corn_card_band", w, band, 0.0003, e2f.mat_plain("card_band", (0.012, 0.016, 0.028), rough=0.6), face, 0, h / 2 - band / 2, 0.0)
    gold, _ = e2f.mat_emission("card_gold", hud.GOLD, 0.85)
    size = 0.054
    dp.ink_text("corn_card_tag", tag, size, face, 0, h / 2 - band / 2 - size * 0.26, 0.0006, gold)
    y = h / 2 - band - 0.046
    for i, ln in enumerate(lines):
        o = dp.ink_text(f"corn_card_{i}", ln, size, face, 0, y - 0.0475 * i, 0.0003, dp.mat("ink"))
        dp.fit_width(o, w - 0.018)
    return root


def scene_c_corn(scene):
    import tablebits as tb
    seq.fix_path()
    s = S(94)
    d = tb.build_tablebits("CORN")
    tb.key_fill(d["corn"], W("More", s.a) + 4, W("steer", s.a), 0.0, 0.58)
    card = real_card(d["col"], s.text)
    card.location = (0.365, -0.10, 0.0)
    card.rotation_euler = (0, 0, rad(-7))
    seq.slide(card, s.a + 1, W("half", s.a) + 6, (0.75, 0.0, 0.0))
    p0 = pose((0.225, -0.09, 0.166), 98, 1.56, 0.15, lens=50, fstop=4.0)
    seq.shot_cam(scene, s, p0, nudge(p0, push=0.11, orbit=-11))


# ============================================================================= 96: the planting calendar


def scene_c_planting(scene):
    import desk
    import desk_props as dp
    import gpscharts as gc
    s = S(96)
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False, shelf=False)
    p = gc.build_gpscharts("PLANT", D)["plant"]
    p.at(0.0, -0.135, D["top"] + 0.0004, turn=1.0)
    gc.key_planting(p, s.a, s.last, 0.20, 0.55)
    # the words, on a strip of card laid above the calendar
    lines = break_text(s.text, "PLANTING SLOWS", "IN THE WEEKS THAT MATTER")
    strip = dp.emp("words_strip", None, (0.0, 0.072, D["top"] + 0.0004), (0, 0, rad(-0.8)))
    dp.slab("words_strip_card", 0.46, 0.112, 0.0012, dp.mat("card"), strip, bevel=0.0003)
    for i, ln in enumerate(lines):
        o = dp.ink_text(f"words_strip_{i}", ln, 0.0375, strip, 0, 0.0110 - 0.0480 * i, 0.0013, dp.mat("ink"))
        o.scale.y = 1.25                               # the camera looks down at a slant: taller letters read at full height
    seq.slide(strip, W("planting", s.a) - 12, W("planting", s.a) + 4, (0.0, 0.42, 0.0))
    t0, az, dist, height, lens = gc.view_of((0.01, -0.048, desk.DESK_Z), 0.69, 64, 92, 55)
    p0 = pose(t0, az, dist, height, lens=lens, fstop=8.0)
    seq.shot_cam(scene, s, p0, nudge(p0, push=0.05, orbit=-4), shift=-0.03)


# ============================================================================= 97, 98, 99: the dispatch desk


def scene_c_dispatch(scene):
    import hud
    import rooms
    s, m, h = S(97), S(98), S(99)
    R = rooms.build_rooms("DISPATCH", scene)
    bt = s.beats[0]
    rooms.key_value(R, "phase", [(s.a, 0.0), (h.last, 6.0 * (h.last - s.a) / 30.0)], linear=True)
    rooms.key_value(R, "call", [(s.a, 0.0), (bt.f, 0.0), (bt.f + 5, 1.0)])
    rooms.key_value(R, "address", [(s.a, 0.0), (W("oldest", h.a), 0.0), (W("oldest", h.a) + 10, 1.0)])
    rooms.key_cursor(R, W("oldest", h.a), h.last)
    rooms.key_dots(R, s.a, W("dots", m.a))
    rooms.fade_dots(R, W("map", m.a), W("dots", m.a) + 8)
    rooms.key_value(R, "radius", [(s.a, 0.06), (W("get", m.a) - 14, 0.06), (W("rougher", m.a) + 16, 0.42)])

    # 97: the whole desk; on the beat a push to the middle screen
    cam = seq.Cam(scene, "cam_97", lens=27, fstop=5.6).cut(s.a)
    wide = pose((0.0, 0.55, 1.60), 95, 3.25, 0.04, lens=27, fstop=5.6)
    cam.path([(s.a, wide), (bt.f - 8, nudge(wide, push=0.04, orbit=-2)),
              (bt.f + 16, pose((0.0, 0.14, 1.115), 91, 1.32, 0.37, lens=36, fstop=5.6)),
              (s.last, pose((0.0, 0.14, 1.110), 88, 1.22, 0.35, lens=36, fstop=5.6))])
    hud.words(cam, s.a, s.text, W("nine-one-one", s.a), hide=bt.f + 4, y=0.425, edge=0.05, follow=True)
    hud.words(cam, s.last, bt.text, bt.f + 12, hide=s.b, cut=True, y=0.415, edge=0.05, follow=True)
    # 98: the wall map
    p0 = pose((0.10, rooms.MAP_Y, 2.20), 97, 3.05, -0.22, lens=31, fstop=4.0)
    cam = seq.shot_cam(scene, m, p0, nudge(p0, push=0.05, orbit=-9))
    hud.words(cam, m.a, m.text, [W("get", m.a), W("loses", m.a)], hide=m.b, cut=True, y=0.43, gap=1.5, edge=0.05)
    # 99: the headset, and the empty address field behind it
    p0 = pose((-0.16, 0.06, 0.985), 112, 1.36, 0.30, lens=31, fstop=4.0)
    cam = seq.shot_cam(scene, h, p0, pose((-0.10, 0.08, 1.000), 100, 1.12, 0.24, lens=31, fstop=4.0))
    hud.words(cam, h.last, h.text, W("Where", h.a), hide=h.b, cut=True, y=0.41, edge=0.05)
    hud.check(scene)


SCENES = [
    seq.Scene("c_gauge", (92,), scene_c_gauge, "BENCH"),
    seq.Scene("c_farm", (93, 95), scene_c_farm, "OUTDOORS"),
    seq.Scene("c_corn", (94,), scene_c_corn, "TABLE"),
    seq.Scene("c_planting", (96,), scene_c_planting, "DESK"),
    seq.Scene("c_dispatch", (97, 98, 99), scene_c_dispatch, "BENCH"),
]

if __name__ == "__main__":
    seq.parts_main(5)
