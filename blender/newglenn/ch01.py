"""New Glenn (video 18), chapter 1 "May 28, 2026: a rocket that wasn't going anywhere": shots 1-10, video frames 0-1416.

Frames here are chapter-local (the chapter starts at video frame 0, so they are the video's own). Seven scenes:
  pad_night     PAD NIGHT, the rocket on the pad            shots 1 (hero push-in), 2 (hold-down ring, the tag), 3 (under the bells; they light)
  pad_fireball  PAD FIREBALL, far across the water          shot 4 (flash, the column of light, the fade)
  desk_cal      DESK, the wall calendar                     shot 5
  table_coast   TABLE, the coast model                      shot 6
  desk_story    DESK, the whole desk, then the folder       shots 7 (the photo print slides in), 8 (the sections fan out; focus pulls to the label)
  desk_report   DESK, the report cover                      shot 9 (the amber tag slides on; close-up)
  pad_title     PAD at night, far and still                 shot 10 (the picture under the 2D title, which Remotion draws: src/newglenn/shots/Title.tsx)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/ch01.py -- --list
  bash blender/newglenn/previs.sh ch01 --stills        # half-size stills at every shot's key frames
  bash blender/newglenn/previs.sh ch01 --jobs 3        # build all, render all at previs quality, encode ch01.mp4
  bash blender/newglenn/previs.sh ch01 --shot 4        # rebuild that shot's scene and render the shot again

On-screen words are the storyboard's `text` fields, word for word; " · " in a text starts a new line (or a new
slip of paper on the desk). On the PAD they are 3D letters that ride with the camera; on the DESK and the TABLE
they are paper: slips, a caption on a photo's border, tags.

The sets are used as approved. What the shots add is built here: the measuring line and the paper tag (shot 1, 2),
the flames and steam under the bells (shot 3), the flash and the column of light (shot 4), slips of card. Shot 4
turns the light tree off and fixes how its glows are sampled (see scene_pad_fireball): with the defaults the
fading light jumped in steps.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(1)
S = CH.shot
PAD_LAMP = 2.0                  # shot 6: the coast model's own lamp, times its set value (bright room)
PAD_CLIP = (0.5, 40000.0)       # the pad is hundreds of meters across (pad.camera uses the same)
rad = math.radians


# ============================================================================= helpers (candidates for seq.py)


def pad_scene(scene, state, cam_xy=None, **opts):
    """Dress the current scene as one state of the PAD set: what pad_states.build(state) does, without its own
    scene, frame count and sample cameras (a sequence has its own). NIGHT and FIREBALL are written out here.
    cam_xy: where the far camera stands (FIREBALL builds the near shore round it). Returns the pad dict."""
    import pad as P
    import pad_fx as FX
    import pad_states as PS
    o = dict(PS.VIEWS[state][0])
    o.update(opts)
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24          # as pad_states.build (seq.start set 16)
    base = PS.BASE.get(state, state)
    pad = P.build_pad(base, **o)
    col = pad["col"]
    FX.dressing(pad, night=base == "NIGHT")
    if state == "NIGHT":
        P.light_state(scene, base, pad)
        FX.haze(col, 0.00055, (0.85, 0.9, 1.0))
        FX.night_vapor(pad)
    elif state == "FIREBALL":
        P.night_sky(scene, (0.004, 0.006, 0.014), stars=0.6, clouds=0.0)
        P.practicals(pad, 1.0)
        FX.haze(col, 0.00003, (0.9, 0.9, 1.0))
        FX.fireball(pad)
        FX.cloud_deck(col, color=(0.05, 0.05, 0.055), glow_at=(0.0, 0.0), glow=1.0, reach=400.0, glow_color=(1.0, 0.32, 0.07))
        FX.far_shore(col, cam_xy, (0.0, 0.0), pad["M"])
    else:
        raise SystemExit(f"pad_scene: state {state} is not written out here yet")
    FX.bloom(scene)
    return pad


def power_node(mat, name="power"):
    """Give a material a Value node `name` (1.0) that multiplies the strength of every Emission node in it, so a
    glow the set built with a fixed strength can be keyed with seq.val_keys(mat, "power", ...). (A pad_fx.mat_glow
    ball still covers what is behind its middle when it is dimmed, as it does in the set; for a light that must
    fade to nothing use mat_light.)"""
    import engine_parts as ep
    if name in mat.node_tree.nodes:
        return mat
    nd = e2f.Nodes(mat.node_tree)
    val = ep._value(nd, name, 1.0)
    for n in [n for n in nd.n if n.type == "EMISSION"]:
        s = n.inputs["Strength"]
        src = s.links[0].from_socket if s.is_linked else s.default_value
        nd.l.new(nd.math("MULTIPLY", src, val), s)
    return mat


def mat_light(name, color, strength, power=2.0, taper=0.0):
    """A soft ball of light that only ever adds light (pad_fx.mat_glow turns black when its strength is keyed to
    zero, and hides what is behind it): bright through its middle, nothing at its edge. Value node "power" (1.0)
    scales it. taper > 0 fades it from its foot to its top (for a column: a ball stretched along Z)."""
    import engine_parts as ep
    import pad_fx as FX
    mat, nd, out = FX._bare(name)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    core = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), power)
    val = ep._value(nd, "power", 1.0)
    if taper:
        tc = nd.new("ShaderNodeTexCoord")
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(tc.outputs["Object"], sep.inputs[0])
        up = nd.math("MULTIPLY", nd.math("ADD", sep.outputs["Z"], 1.0), 0.5, clamp=True)       # 0 at the foot, 1 at the top
        core = nd.math("MULTIPLY", core, nd.math("POWER", nd.math("SUBTRACT", 1.0, up, clamp=True), taper))
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color)})
    nd.l.new(nd.math("MULTIPLY", nd.math("MULTIPLY", core, strength), val), em.inputs["Strength"])
    tr = nd.new("ShaderNodeBsdfTransparent")
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(tr.outputs[0], add.inputs[0])
    nd.l.new(em.outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], out.inputs["Surface"])
    return mat


def drift_noise(mat, a, b, offset):
    """Let a noise-driven volume or surface drift: slide its Mapping node by `offset` (in the noise's own units,
    meters for the pad's vapor) steadily from frame a to b. The pattern moves the opposite way."""
    mp = next(n for n in mat.node_tree.nodes if n.type == "MAPPING")
    sock = mp.inputs["Location"]
    for f, v in ((a, (0.0, 0.0, 0.0)), (b, tuple(offset))):
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
    seq.set_linear(mat.node_tree, {a})


def light_only(light, a, b, watts=None):
    """A lamp that burns only in frames a..b-1 (both ends on cuts)."""
    watts = light.data.energy if watts is None else watts
    pts = ([(a - 1, 0.0)] if a > 0 else []) + [(a, watts), (b - 1, watts), (b, 0.0)]
    seq.keys(light.data, "energy", pts)
    seq.set_linear(light.data, None, "energy")


def fly_in(obj, cam, a, b, x, y, depth):
    """Bring an object to its place from a point of the picture: at frame a it is at (x, y) of the camera's
    frame (fractions of the frame height from the middle; beyond +-0.5 / +-0.89 is outside), `depth` meters from
    the lens; at frame b it is where it was built. Hidden before a."""
    start, _, _ = cam.point(a, x, y, depth)
    end = Vector(obj.location)
    bpy.context.view_layer.update()
    if obj.parent is not None:
        start = obj.parent.matrix_world.inverted() @ start
    e2f.visible(obj, a, None)
    e2f.key(obj, "location", a, tuple(start))
    e2f.key(obj, "location", b, tuple(end))


def grow_from(objs, at, col, name):
    """An empty at `at` holding the objects (they keep their places): scale it to grow them out of that point."""
    e = e2f.empty(name, tuple(at), col)
    bpy.context.view_layer.update()
    for o in objs:
        seq.reparent(o, e)
    return e


def wall_slip(dp, text, x_left, z, wall_y, size=0.021, roll=0.0, name="slip"):
    """A slip of card pinned to the wall, its left end at x_left. Returns the prop (slip.root slides)."""
    slip = dp.paper_slip(text, size=size, pad=0.012, name=name)
    w, h = slip["size"]
    dp.pushpin(name + "_pin", slip.root, 0.0, h / 2 - 0.0040, dp.T_CARD, scale=1.1)
    slip.on_wall(x_left + w / 2, z, wall_y, roll=roll)
    return slip


# ============================================================================= pad_night: shots 1, 2, 3


def measure_line(col, at, height, stories=30, w=0.55, name="measure"):
    """A thin glowing measuring line standing at `at`, `height` tall, with a tick for every story toward -X (the
    rocket) and a longer one at the foot, at every tenth and at the top. Its material has a "reveal" node: it
    shows below that height (meters above its foot)."""
    import pad as P
    mat = e2f.mat_plain(name + "_glow", (0.80, 0.74, 0.58), rough=0.55, emission=1.5)
    g = P.Geo()
    g.box((0, 0, height / 2), (w, w * 0.4, height), 0)
    step = height / stories
    for k in range(stories + 1):
        ln = 6.5 if k in (0, stories) else (3.4 if k % 10 == 0 else 1.7)
        g.box((-ln / 2, 0, k * step), (ln, w * 0.4, w * 0.75), 0)
    o = g.finish(name, col, [mat], shadow=False)
    o.location = at
    seq.add_reveal(mat, "OBJECT", axis="Z", soft=2.0, start=-10.0)
    return o, mat


def hang_tag(col, lines, w, h, string=0.24, size=None, name="test_tag"):
    """A buff paper tag on a short cord. Returns (pivot, twist): the pivot is the knot (swing it about its Y), the
    twist turns the tag about the cord (Z). The printed side looks at the pivot's -Y."""
    import pad as P
    paper = e2f.mat_plain(name + "_paper", (0.60, 0.52, 0.36), rough=0.8)
    ink = e2f.mat_plain(name + "_ink", (0.012, 0.010, 0.010), rough=0.7)
    cord = e2f.mat_plain(name + "_cord", (0.03, 0.03, 0.03), rough=0.8)
    pivot = e2f.empty(name, (0, 0, 0), col)
    twist = e2f.empty(name + "_twist", (0, 0, 0), col)
    twist.parent = pivot
    t = 0.012
    card = e2f.box(name + "_card", (w, t, h), (0, 0, -string - h / 2), col, paper, bevel=0.002)
    card.parent = twist
    g = P.Geo()
    g.tube((0, 0, 0), (0, 0, -string - 0.07), 0.009, 0, 6)
    g.tube((0, -t / 2 - 0.002, -string - 0.07), (0, t / 2 + 0.002, -string - 0.07), 0.035, 0, 12)
    g.finish(name + "_cord", col, [cord], smooth=True, parent=twist)
    size = size or min(0.80 * w / (0.66 * max(len(s) for s in lines)), 0.62 * h / len(lines))
    pitch = size * 1.32
    top = -string - h / 2 + pitch * (len(lines) - 1) / 2 - 0.02
    for i, body in enumerate(lines):                      # printed on the front (-Y) only
        tx = e2f.text(f"{name}_text{i}", body, size, (0, -(t / 2 + 0.001), top - i * pitch - 0.36 * size), 0.0, col, ink, extrude=0.002)
        tx.parent = twist
    return pivot, twist


def bell_flames(pad):
    """The seven flames under the bells, in the shapes pad_fx.hotfire() gives them, each pair under an empty at
    its bell's exit so it can grow out of the bell. Their materials are this shot's own: hotfire's are set for a
    view from far off and burn out to plain white from right underneath. Returns the empties."""
    import pad as P
    import pad_fx as FX
    col = pad["col"]
    DZ = P.DECK_Z
    flame = FX.mat_flame("ch1_flame", -11.0, -2.4, hot=(0.40, 0.62, 1.0), cool=(1.0, 0.50, 0.20), strength=1.6, power=1.3, diamonds=1.7)
    core = FX.mat_flame("ch1_flame_core", -9.0, -2.2, hot=(0.80, 0.90, 1.0), cool=(0.55, 0.76, 1.0), strength=5.0, power=1.0)
    out = []
    for i, (x, y) in enumerate(P.ENGINES):
        ze = -(DZ - 0.25 - 2.3) - (2.2 + 4.2 * (y + 4.0) / 8.0)
        a = P.vlathe(f"flame_{i}", [(-2.4, 0.0), (-2.4, 0.90), (-3.4, 1.05), (-5.0, 0.95), (-7.0, 1.10), (ze - 2.3, 1.5), (ze - 2.3, 0.0)], 32, col, [flame], loc=(x, y, DZ - 0.25))
        b = P.vlathe(f"flame_core_{i}", [(-2.2, 0.0), (-2.2, 0.50), (-5.0, 0.34), (-8.5, 0.16), (-8.5, 0.0)], 24, col, [core], loc=(x, y, DZ - 0.25))
        a.visible_shadow = b.visible_shadow = False
        out.append(grow_from([a, b], (x, y, DZ - 0.25 - 2.25), col, f"flame_grow_{i}"))
    return out


def scene_pad_night(scene):
    import numpy as np
    import pad as P
    import pad_fx as FX
    pad = pad_scene(scene, "NIGHT")
    col, M = pad["col"], pad["M"]
    DZ, R = P.DECK_Z, P.R
    s1, s2, s3 = S(1), S(2), S(3)
    A, END = s1.a, s3.b

    # the cold vapor drifts downwind (+X) and climbs a little, all through the three shots
    drift_noise(bpy.data.materials["vapor"], A, END, (-13.0, 2.0, -2.5))
    drift_noise(bpy.data.materials["vapor_vent"], A, END, (-17.0, 3.0, -3.0))

    # ---- shot 1 (SHOWPIECE): wide and low across the wet apron; a slow push toward the rocket in its floodlights.
    #      Beat: a thin measuring line rises beside the rocket to its nose.
    s = s1
    T = (2.0, 0.0, 50.0)
    cam = seq.shot_cam(scene, s, pose(T, -72.5, 178.0, -48.5, lens=22), pose(T, -77.0, 138.0, -48.4), clip=PAD_CLIP)
    assert s.text == "MAY 28, 2026 · CAPE CANAVERAL"
    seq.labels(cam, s.a + 120, s.text, [CH.W("May", s.a) - 2, CH.W("2026", s.a) + 6], hide=s.b, cut=True, x=-0.50, y=0.37, size=0.064, small=0.80,
               near=0.93, col=col, name="date", follow=True, mat=seq.label_mat(0.9))
    bt = s.beats[0]
    line, lmat = measure_line(col, (7.6, 9.0, DZ), P.ROCKET_H)
    f_rise = CH.W("tall", s.a) - 4
    seq.val_keys(lmat, "reveal", [(s.a, -6.0), (f_rise, -6.0), (bt.f + 22, P.ROCKET_H + 6.0)])
    seq.cut_off(line, s.b)
    assert bt.text == "AS TALL AS A 30-STORY BUILDING"
    seq.labels(cam, s.last - 12, ["AS TALL AS A", "30-STORY BUILDING"], [bt.f, bt.f + 8], hide=s.b, cut=True, x=-0.50, y=0.13, size=0.052, small=1.0,
               near=0.93, col=col, name="tall", follow=True, mat=seq.label_mat(0.9))

    # ---- shot 2: close and low on the launch table: the hold-down clamps grip the base. A paper tag hangs from the
    #      ring edge-on; at the beat the breeze turns it to the camera and it swings.
    s = s2
    bt = s.beats[0]
    PHI = rad(86.0)                                       # a small hook on the ring, on the land side between two clamps
    out = Vector((math.cos(PHI), math.sin(PHI), 0.0))
    tag_at = out * (R + 1.62) + Vector((0.0, 0.0, DZ + 1.18))
    g = P.Geo()
    g.tube(tuple(out * (R + 0.80) + Vector((0.0, 0.0, DZ + 0.92))), tuple(tag_at), 0.035, 0, 8)
    g.ball(tuple(tag_at), 0.06, 0, 8)
    hook = g.finish("tag_hook", col, [M["steel"]], smooth=True)
    assert bt.text == "THIS WAS A TEST"
    pivot, twist = hang_tag(col, ["THIS WAS", "A TEST"], 1.50, 0.80)
    pivot.location = tag_at
    pivot.rotation_euler = (0, 0, PHI + math.pi / 2)      # its printed side faces outward, where the camera is
    seq.only([hook, pivot], s.a, s.b)
    f = bt.f
    seq.keys(twist, "rotation_euler", [(s.a, rad(86)), (f - 12, rad(81)), (f + 3, rad(-13)), (f + 13, rad(8)), (f + 23, rad(-5)), (f + 33, rad(3)), (s.last, rad(-1))], index=2)
    seq.keys(pivot, "rotation_euler", [(s.a, rad(2)), (f - 14, rad(-2)), (f - 2, rad(-8)), (f + 9, rad(7)), (f + 20, rad(-5)), (f + 31, rad(3)), (s.last, rad(-2))], index=1)
    lamp = P.spot("tag_light", (2.6, R + 8.5, DZ + 3.6), tuple(tag_at - Vector((0, 0, 0.6))), 520.0, angle=26, blend=0.7, color=(1.0, 0.94, 0.84), col=col, radius=0.3)
    light_only(lamp, s.a, s.b)
    cam = seq.shot_cam(scene, s, pose((0.0, 1.5, DZ + 1.40), -70.0, 9.6, 0.25, lens=26, fstop=5.6),
                       pose((0.3, R + 1.0, DZ + 0.86), -80.0, 4.7, 0.30, lens=26, fstop=5.6), clip=PAD_CLIP)
    seq.labels(cam, s.a + 43, s.text, CH.W("It", s.a) + 3, hide=s.b, cut=True, x=0.0, y=0.38, size=0.060, near=0.60, col=col, name="anywhere",
               follow=True, edge=0.05, mat=seq.label_mat(0.9))

    # ---- shot 3: from under the rocket, looking up at the seven bells. Beat: they light, blue-white, and steam
    #      rolls up out of the trench round the flames.
    s = s3
    ig = s.beats[0].f
    TB = (0.0, 0.3, 4.6)
    cam = seq.shot_cam(scene, s, pose(TB, 97.0, 6.5, -7.6, lens=16), pose(TB, 79.0, 6.1, -7.3), clip=(0.1, 40000.0))
    a_, b_ = s.text.split(" · ")
    assert (a_, b_) == ("SEVEN ENGINES", "HELD DOWN")
    seq.labels(cam, s.a + 80, s.text, [CH.W("seven", s.a) - 2, CH.W("held", s.a) - 2], hide=ig - 4, x=-0.47, y=0.37, size=0.070, small=1.0, near=0.55, col=col,
               name="seven", follow=True, edge=0.05, mat=seq.label_mat(0.9))
    flames = bell_flames(pad)
    seq.only(flames, ig, s.b)
    for i, e in enumerate(flames):
        f0 = ig + (0 if i == 0 else 1 + (i * 3) % 4)      # the middle one first, the ring a moment later
        # a spark in the throat that swells and shoots down (grown in length only, each flame starts as a flat white disc)
        seq.keys(e, "scale", [(ig, (0.10, 0.10, 0.02)), (f0, (0.10, 0.10, 0.02)), (f0 + 3, (0.55, 0.55, 0.30)), (f0 + 8, (1, 1, 1.07)), (f0 + 14, (1, 1, 0.97)),
                              (f0 + 22, (1, 1, 1.03)), (s.last, (1, 1, 1.0))])
    glow = P.point("ignite", (0.0, 0.0, DZ - 4.2), 0.0, (0.66, 0.80, 1.0), 2.0, col)
    low = P.point("ignite_low", (0.0, -1.5, -3.6), 0.0, (1.0, 0.80, 0.60), 2.5, col)
    seq.keys(glow.data, "energy", [(ig, 0.0), (ig + 8, 330.0), (ig + 15, 250.0), (ig + 24, 290.0), (s.last, 270.0), (s.b, 0.0)])
    seq.keys(low.data, "energy", [(ig + 2, 0.0), (ig + 14, 110.0), (s.last, 150.0), (s.b, 0.0)])
    # steam: billows of the set's own kind, boiling up at the closed end and the sides of the trench, rolling toward the camera
    stops = [(0.0, (0.0, 0.0, 0.0)), (0.25, (0.25, 0.07, 0.015)), (0.55, (1.0, 0.42, 0.12)), (1.0, (1.0, 0.85, 0.6))]
    steam = FX.mat_billow("steam", (0.50, 0.51, 0.53), glow=0.05, glow_stops=stops, src=(0.0, -1.0, -3.0), reach=5.0, soft=0.22, through=0.55, valley_w=0.55,
                          heat_w=0.75, grain=0.12)
    rng = np.random.default_rng(21)
    groups = (   # name, where it boils up from, how far it rolls, centers box (lo, hi), radii, count, start
        ("back", (0.0, 7.0, -2.0), (0.0, -1.2, 0.4), ((-6.5, 4.2, -3.5), (6.5, 7.0, 1.6)), (1.5, 2.5), 12, 3),
        ("left", (-7.2, 0.5, -5.5), (0.6, -0.4, 0.6), ((-7.2, -2.5, -6.5), (-5.6, 4.0, -1.5)), (1.3, 2.1), 9, 6),
        ("right", (7.2, 0.5, -5.5), (-0.6, -0.4, 0.6), ((5.6, -2.5, -6.5), (7.2, 4.0, -1.5)), (1.3, 2.1), 9, 8),
        ("floor", (0.0, -1.0, -6.4), (0.0, -0.6, 0.5), ((-4.6, -3.6, -6.8), (4.6, -1.6, -5.6)), (1.0, 1.6), 8, 10),
    )
    for name, src, roll, (lo, hi), (r0, r1), n, t0 in groups:
        cc = rng.uniform(lo, hi, (n, 3))
        o = FX.billows("steam_" + name, cc, rng.uniform(r0, r1, n), col, steam, seed=7 + n, heat=rng.uniform(0.35, 1.0, n), subdiv=3)
        e = grow_from([o], src, col, "steam_grow_" + name)
        f0 = ig + t0
        e2f.visible(e, f0, s.b)
        seq.keys(e, "scale", [(f0, (0.03, 0.03, 0.03)), (f0 + 16, (0.55, 0.55, 0.55)), (s.last, (1.0, 1.0, 1.0))])
        seq.keys(e, "location", [(f0, src), (s.last, tuple(Vector(src) + Vector(roll)))])
        seq.keys(e, "rotation_euler", [(f0, (0, 0, 0)), (s.last, (rad(14) * (1 if src[0] <= 0 else -1), 0, rad(8) * (1 if src[0] <= 0 else -1)))])


# ============================================================================= pad_fireball: shot 4


def scene_pad_fireball(scene):
    import pad as P
    import pad_fx as FX
    s = S(4)
    bt = s.beats[0]
    T = (0.0, 0.0, 190.0)
    p0 = pose(T, 104.0, 2700.0, -186.0, lens=45)
    p1 = pose(T, 104.13, 2697.0, -185.6, lens=49)          # the camera stays on the bank: a slow zoom and a few meters of drift
    cam_xy = (T[0] + p0["dist"] * math.cos(rad(p0["az"])), T[1] - p0["dist"] * math.sin(rad(p0["az"])))
    pad = pad_scene(scene, "FIREBALL", cam_xy=cam_xy)
    col = pad["col"]
    cam = seq.shot_cam(scene, s, p0, p1, clip=PAD_CLIP)

    ob = bpy.data.objects
    mt = bpy.data.materials
    for name in ("fire", "fire_hot", "fire_halo_a", "fire_halo_b", "spark", "cloud_deck"):
        power_node(mt[name])
    # things this shot adds: a veil of light over the whole horizon (the flash) and the column that climbs
    veil_m = mat_light("flash_veil", (1.0, 0.86, 0.66), 1.0, 2.2)
    veil = FX.glow_ball("flash_veil", (0.0, 0.0, 90.0), 1500.0, veil_m, col, 0.62)
    col_m = mat_light("fire_column", (1.0, 0.70, 0.40), 1.0, 4.5, taper=1.3)
    column = FX.glow_ball("fire_column", (0.0, 0.0, 345.0), 105.0, col_m, col, 3.4)
    rise = grow_from([column], (0.0, 0.0, 0.0), col, "column_rise")
    grow = grow_from([ob["fireball"], ob["fire_heart"], ob["fire_halo_a"], ob["fire_halo_b"], ob["fire_scraps"]], (0.0, 0.0, 0.0), col, "blast_grow")

    t0 = CH.W("the", s.a) - 5                             # the flash starts
    fade, end = bt.f, s.last
    for o in (grow, rise, veil):
        e2f.visible(o, t0, None)
    seq.keys(grow, "scale", [(t0, (0.05,) * 3), (t0 + 9, (0.52,) * 3), (t0 + 30, (0.86,) * 3), (fade, (1.0,) * 3), (end, (1.04,) * 3)])
    seq.keys(rise, "scale", [(t0, (0.3, 0.3, 0.02)), (t0 + 10, (0.8, 0.8, 0.30)), (t0 + 46, (1.0, 1.0, 1.0)), (end, (1.15, 1.15, 1.10))])
    K = {   # brightness against the set's still: flash, the burn, the fade to a glow
        "fire": [(t0, 0.0), (t0 + 4, 3.0), (t0 + 14, 1.8), (t0 + 44, 1.0), (fade, 0.34), (end, 0.22)],
        "fire_hot": [(t0, 0.0), (t0 + 4, 4.0), (t0 + 14, 2.0), (t0 + 44, 1.0), (fade, 0.12), (end, 0.05)],
        "fire_halo_a": [(t0, 0.0), (t0 + 5, 30.0), (t0 + 16, 6.0), (t0 + 44, 1.4), (fade, 0.5), (end, 0.35)],
        "fire_halo_b": [(t0, 0.0), (t0 + 5, 40.0), (t0 + 16, 7.0), (t0 + 44, 1.4), (fade, 0.5), (end, 0.35)],
        "spark": [(t0, 0.0), (t0 + 10, 1.5), (t0 + 44, 1.0), (fade, 0.2), (end, 0.0)],
        "cloud_deck": [(t0, 0.0), (t0 + 5, 9.0), (t0 + 16, 2.6), (t0 + 44, 1.1), (fade, 0.5), (end, 0.38)],
        "flash_veil": [(t0, 0.0), (t0 + 5, 0.55), (t0 + 12, 0.24), (t0 + 30, 0.06), (t0 + 50, 0.0)],
        "fire_column": [(t0, 0.0), (t0 + 6, 6.0), (t0 + 30, 4.2), (t0 + 52, 2.4), (fade, 0.35), (end, 0.08)],
    }
    for name, pts in K.items():
        seq.val_keys(mt[name], "power", [(s.a, 0.0)] + pts)
        # Cycles decides by a glow's strength whether to sample it as a light ("AUTO"); as these fade, that
        # decision flips and the haze they light jumps in brightness from one frame to the next. Always the same:
        mt[name].cycles.emission_sampling = "FRONT_BACK"
    # ... and the light tree regroups the glowing meshes as their strengths change, with the same kind of jump
    # (measured: steps of 8-12 gray levels at frames 562, 564, 589 with the tree, none without)
    scene.cycles.use_light_tree = False
    for name in ("blast", "blast_low"):
        li = ob[name].data
        base = li.energy
        seq.keys(li, "energy", [(s.a, 0.0), (t0, 0.0), (t0 + 5, base * 9.0), (t0 + 16, base * 2.6), (t0 + 44, base), (fade, base * 0.30), (end, base * 0.18)])
    # the sky itself lifts for a moment
    bg = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    seq.socket_keys(bg.inputs["Strength"], [(s.a, 1.0), (t0, 1.0), (t0 + 5, 9.0), (t0 + 14, 4.0), (t0 + 40, 1.0)])
    assert bt.text == "NOBODY WAS HURT"
    seq.labels(cam, bt.f + 20, bt.text, bt.f, hide=s.b, cut=True, x=0.0, y=0.33, size=0.064, near=0.93, col=col, name="nobody", follow=True, mat=seq.label_mat(0.9))


# ============================================================================= desk_cal: shot 5


def scene_desk_cal(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, shelf=False)                # the wall to the right of the calendar is free for the two slips
    cal = D["calendar"]
    wy = D["wall_y"]
    cx, cz = desk.CAL_AT
    s = S(5)
    a_, b_ = s.text.split(" · ")
    assert (a_, b_) == ("MAY 22: CLEARED TO FLY AGAIN", "SIX DAYS EARLIER")
    x22, y22 = cal["cell"](22)
    x28, y28 = cal["cell"](28)
    # the camera: the whole page (MAY 2026), then a slow push to the two dates, the slips beside them
    cam = seq.Cam(scene, "cam_5", lens=50, fstop=4.0, clip=(0.03, 60.0)).cut(s.a)
    cam.path([
        (s.a, pose((cx + 0.02, wy, cz - 0.01), 88.0, 1.50, 0.0, lens=50, fstop=4.0)),
        (s.a + 70, pose((cx + 0.165, wy, cz + y22 - 0.022), 86.0, 0.95, 0.0, lens=50, fstop=4.0)),
        (s.last, pose((cx + 0.170, wy, cz + y22 - 0.024), 85.0, 0.91, 0.0, lens=50, fstop=4.0)),
    ])
    # six days counted back from the 28th, one pen stroke each
    f_count = CH.W("six", s.a) - 3
    for k, d in enumerate((28, 27, 26, 25, 24, 23)):
        st = cal["strokes"][d]
        m = seq.add_reveal(seq.own_material(st, f"count{d}"), "OBJECT", axis="X", soft=0.002)
        f = f_count + 5 * k
        seq.val_keys(m, "reveal", [(s.a, -0.012), (f, -0.012), (f + 5, 0.012)], linear=True)
    # the pin comes in from the top right and lands on the 22nd
    f_pin = CH.W("earlier", s.a) + 8
    fly_in(cal["pins"][22], cam, f_pin, f_pin + 16, 0.80, 0.62, 0.45)
    # the two slips slide in along the wall from the right, each level with its date
    x_left = cx + 0.215
    slip_b = wall_slip(dp, b_, x_left, cz + y28 - 0.004, wy, roll=0.6, name="slip_six")
    f = CH.W("six", s.a)
    seq.slide(slip_b.root, f, f + 20, (0.75, 0.0, 0.0))
    slip_a = wall_slip(dp, a_, x_left, cz + y22 + 0.004, wy, roll=-0.5, name="slip_cleared")
    f = CH.W("cleared", s.a) - 10
    seq.slide(slip_a.root, f, f + 20, (0.75, 0.0, 0.0))


# ============================================================================= table_coast: shot 6


def scene_table_coast(scene):
    import table
    import table_models as tm
    coast = table.state_coast("lit")                      # the room, the coast model, one lit pad, one pin
    col = bpy.data.collections["table"]
    # the room is bright now: the little lamp over the pad was set for a dark room and its pool hardly shows in
    # daylight. A stronger, still warm pool keeps "lit by a single lamp" (checked: the white rocket stays below white)
    lamp = coast["lamp"]["light"].data
    print("PAD LAMP", lamp.energy, flush=True)
    lamp.energy *= PAD_LAMP
    s = S(6)
    px, py, pz = coast["pad_xyz"]
    assert s.text == "THE ONLY PAD THE COMPANY HAD"
    at = (px - 0.150, py - 0.022, pz - 0.0025)
    th, tw, tt = 0.080, 0.172, 0.066                      # a little larger than in the dark room: reads at 480 x 270
    tg = tm.tag_on_stand(col, "THE ONLY PAD\nTHE COMPANY HAD", at, th, tw, tt, "paper", 5.0, 6.0, name="tag_only")
    bpy.context.view_layer.update()
    mid = (at[0], at[1], at[2] + th + tt / 2)
    li = tm.spot("tag_only_lamp", (mid[0] - 0.05, mid[1] - 0.70, mid[2] + 0.24), mid, 1.5, angle=20, blend=0.7, color=(1.0, 0.93, 0.82), col=col, radius=0.02)
    li.parent = tg["root"]
    li.matrix_parent_inverse = tg["root"].matrix_world.inverted()
    f = CH.W("only", s.a) - 12
    seq.slide(tg["root"], f, f + 20, (-0.60, 0.0, 0.0))
    cam = seq.Cam(scene, "cam_6", lens=45, fstop=2.8).cut(s.a)
    cam.path([
        (s.a, pose((px - 0.03, py + 0.01, 0.035), 84.0, 0.98, 0.40, lens=45, fstop=2.8)),
        (s.last, pose((px - 0.045, py, 0.050), 79.0, 0.62, 0.20, lens=50, fstop=4.0)),
    ])
    for idb in cam._ids():
        seq.set_linear(idb, {s.a})


# ============================================================================= desk_story: shots 7, 8


def scene_desk_story(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back")            # the front of the desk is laid out here
    z = D["top"]
    s7, s8 = S(7), S(8)
    desk.notebook(-0.50, -0.19, turn=11)
    FX_, FY_ = 0.0, -0.19
    folder = dp.folder("POST-MORTEM", tabs=5, fan=0.0).at(FX_, FY_, z + 0.0004, turn=-3)

    # ---- shot 7: the whole desk; at the beat a photo print of the bright horizon slides in along the front edge;
    #      the camera comes down to it. Its words are written on the print's border.
    s = s7
    bt = s.beats[0]
    assert bt.text == "THE END OF THE STORY"
    ph = dp.photo_print(desk.stand_in("pad2_fireball", 0), w=0.17, caption=bt.text, name="photo_horizon")
    bpy.data.objects.remove(ph["tick"])                   # hidden in the prop; a slide would show it
    ph.root.scale = (1.6, 1.6, 1.6)
    PH = (0.42, -0.235)
    ph.at(PH[0], PH[1], z + 0.0004, turn=-7)
    seq.slide(ph.root, bt.f - 8, bt.f + 16, (0.86, 0.05, 0.0))
    cam = seq.Cam(scene, "cam_7", lens=32, fstop=5.6, clip=(0.03, 60.0)).cut(s.a)
    wide = pose((0.0, 0.03, 0.98), 94.0, 1.86, 0.66, lens=32, fstop=5.6)
    near = pose((PH[0] - 0.030, PH[1] - 0.078, z), 86.0, 0.42, 0.52, lens=45, fstop=4.0)
    cam.path([
        (s.a, wide),
        (bt.f + 4, seq.nudge(wide, push=0.035)),
        (bt.f + 62, near),
        (s.last, seq.nudge(near, push=0.04, orbit=-2.0)),
    ])

    # ---- shot 8: the folder opens: the cover lifts a little and five tabbed sections fan out of it; a slip slides
    #      in above them. Beat: the focus pulls from the tabs to the label on the cover.
    s = s8
    bt = s.beats[0]
    n = len(folder["tabs"])
    for i, sec in enumerate(folder["tabs"]):
        f0 = s.a + 8 + 4 * i
        zz = sec.location.z
        pts_l, pts_r = [], []
        for f, fan in ((s.a, 0.0), (f0, 0.0), (f0 + 30, 1.0)):
            (x, y), turn = dp.fan_pose(i, n, fan)
            pts_l.append((f, (x, y, zz)))
            pts_r.append((f, (0.0, 0.0, rad(turn))))
        seq.keys(sec, "location", pts_l)
        seq.keys(sec, "rotation_euler", pts_r)
    seq.keys(folder["hinge"], "rotation_euler", [(s.a + 2, (0, 0, 0)), (s.a + 16, (0, -rad(8.0), 0)), (s.a + 56, (0, -rad(2.0), 0))])
    assert s.text == "THE PROJECT AROUND IT"
    slip = dp.paper_slip(s.text, size=0.0190, name="slip_project").at(FX_ + 0.012, FY_ + 0.310, z + 0.0004, turn=1.5)
    f = CH.W("project", s.a) - 10
    seq.slide(slip.root, f, f + 20, (-0.62, 0.02, 0.0))
    seq.only([slip.root], s.a, s.b)
    cam = seq.Cam(scene, "cam_8", lens=50, fstop=2.0, clip=(0.03, 60.0), shift=-0.03).cut(s.a)
    tabs = pose((FX_ + 0.01, FY_ + 0.200, z + 0.002), 93.0, 0.58, 0.50, lens=50, fstop=2.8)
    label = pose((FX_ + 0.004, FY_ + 0.058, z + 0.004), 90.0, 0.40, 0.36, lens=50, fstop=4.0)
    cam.path([
        (s.a, tabs),
        (bt.f - 6, seq.nudge(tabs, push=0.05, orbit=-2.0)),
        (bt.f + 22, label),
        (s.last, seq.nudge(label, push=0.04, orbit=-1.5)),
    ])


# ============================================================================= desk_report: shot 9


def scene_desk_report(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, mug_at=(0.27, 0.13))
    z = D["top"]
    s = S(9)
    b1, b2 = s.beats[0], s.beats[1]
    rep = dp.report_cover().at(-0.03, -0.12, z + 0.0004, turn=3)          # as desk.layout_report()
    dp.document_sheet(seed=8).at(-0.30, -0.02, z + 0.0002, turn=11)

    # the two halves of the warning are two slips, one above the other over the report, each slid in on its words
    a_, b_ = s.text.split(": ")
    assert (a_, b_) == ("ONE WARNING", "THIS ONE ISN'T CLOSED")
    sa = dp.paper_slip(a_ + ":", size=0.020, name="slip_warning")
    sb = dp.paper_slip(b_, size=0.020, name="slip_closed")
    wa, wb = sa["size"][0], sb["size"][0]
    x0 = -0.128
    sa.at(x0 + wa / 2, 0.118, z + 0.0014, turn=1.0)
    sb.at(x0 + 0.004 + wb / 2, 0.072, z + 0.0014, turn=-0.6)
    f = CH.W("one", s.a) - 6
    seq.slide(sa.root, f, f + 18, (-0.55, 0.03, 0.0))
    f = CH.W("This", s.a) - 6
    seq.slide(sb.root, f, f + 18, (0.60, 0.03, 0.0))

    # beat 1: the amber tag, with its paper clip, slides onto the top of the cover
    assert b1.text == "NO OFFICIAL REPORT · SOME ANSWERS: NOT PUBLIC"
    tag = dp.amber_tag(b1.text.replace(" · ", "\n"), attach="clip", w=0.158, h=0.058)
    t = tag["text"]
    t.data.space_line = 1.22
    dp.fit_width(t, 0.158 - 0.044)
    _, _, y0, y1 = dp.text_box(t)
    t.location.y = -(y0 + y1) / 2                          # both lines centered on the tag
    tag.root.parent = rep.root
    tag.root.location = (0.050, 0.094, rep["top"] + 0.0006)
    tag.root.rotation_euler = (0, 0, rad(-12))
    seq.slide(tag.root, b1.f - 4, b1.f + 20, (0.52, 0.05, 0.0))

    # the camera: the cover and its empty box; then up to the tag; then the tag close
    cam = seq.Cam(scene, "cam_9", lens=55, fstop=5.6, clip=(0.03, 60.0), shift=-0.03).cut(s.a)
    cover = pose((-0.030, -0.040, z), 89.0, 0.56, 0.50, lens=55, fstop=5.6)
    upper = pose((0.012, -0.012, z + 0.008), 86.0, 0.47, 0.42, lens=55, fstop=5.6)
    close = pose((0.018, -0.058, z + 0.008), 82.0, 0.285, 0.27, lens=60, fstop=5.6)
    cam.path([
        (s.a, cover),
        (b1.f - 8, seq.nudge(cover, push=0.06)),
        (b1.f + 34, upper),
        (b2.f - 8, seq.nudge(upper, push=0.05, orbit=-1.5)),
        (b2.f + 12, close),
        (s.last, seq.nudge(close, push=0.03, orbit=-1.0)),
    ])


# ============================================================================= pad at night again: shot 10 (under the 2D title)


def scene_pad_title(scene):
    """Shot 10, music only: the night pad from farther back, the rocket in its floodlights in the right third of the
    picture, and a slow push. Remotion lays the 2D title over the dark sky on the left (src/newglenn/shots/Title.tsx),
    so nothing bright may stand there and the scene has no letters of its own."""
    pad_scene(scene, "NIGHT")
    s = S(10)
    drift_noise(bpy.data.materials["vapor"], s.a, s.b, (-2.7, 0.4, -0.5))
    drift_noise(bpy.data.materials["vapor_vent"], s.a, s.b, (-3.6, 0.6, -0.6))
    T = TITLE_TARGET
    seq.shot_cam(scene, s, pose(T, -66.0, 262.0, -44.0, lens=24), pose(T, -68.0, 244.0, -44.2), clip=PAD_CLIP)


TITLE_TARGET = (84.0, -37.0, 50.0)   # left of the rocket as the camera sees it, so the rocket stands right of center


# ============================================================================= the scenes

SCENES = [
    seq.Scene("pad_night", (1, 2, 3), scene_pad_night, "PAD"),
    seq.Scene("pad_fireball", (4,), scene_pad_fireball, "PAD"),
    seq.Scene("desk_cal", (5,), scene_desk_cal, "DESK"),
    seq.Scene("table_coast", (6,), scene_table_coast, "TABLE"),
    seq.Scene("desk_story", (7, 8), scene_desk_story, "DESK"),
    seq.Scene("desk_report", (9,), scene_desk_report, "DESK"),
    seq.Scene("pad_title", (10,), scene_pad_title, "PAD"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
