"""New Glenn (video 18), chapter 5 "The hotfire: a dress rehearsal with real fire": shots 50-63, video frames 7303-9444 (2,142 frames).

Frames here are chapter-local (0 = video frame 7303; see seq.py). Nine scenes, one .blend each:
  pad_raise     PAD DUSK, ONE camera move: the transporter-erector raises the rocket,       shots 50, 51, 52
                the clamps close, the arm leans back; frost and vapor; the countdown clock
  pad_fire      PAD NIGHT, the seven engines light with the rocket held down; the wide view  shots 53, 54
  desk_prints   DESK, three photo prints pinned in a row on the wall board                   shot 55
  table_glass   TABLE, the rocket model with a magnifying glass over its engines             shot 56
  table_stands  TABLE, the desert test stand and the coast model side by side                shot 57
  pad_nose      PAD DUSK, the nose cone turns clear; the processing building cut open;       shots 58, 59, 62
                the nose again with the building far behind it, and the gold tag
  desk_old      DESK, an older photo print is pulled from a folder                           shot 60
  table_2016    TABLE, the other pad on the coast model: the flash                           shot 61
  black         nothing: the like-and-subscribe card is 2D (Remotion)                        shot 63 renders plain black

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/ch05.py -- --list
  bash blender/newglenn/previs.sh ch05 --stills        # half-size stills at every shot's key frames
  bash blender/newglenn/previs.sh ch05 --jobs 3        # build all, render all at previs quality, encode ch05.mp4
  bash blender/newglenn/previs.sh ch05 --shot 53       # rebuild that shot's scene and render the shot again

On-screen words are the storyboard's `text` fields, word for word; " · " in a text starts a new line, a new label
or a new slip of paper. On the PAD they are 3D letters that ride with the camera (seq.labels); on the DESK they
are printed on paper (a heading card, the prints' own borders, slips); on the TABLE they are paper tags on stands.
The only other marks are the running digits of the countdown clock (shot 52).

The sets are used as approved. What the shots add is built here, in the sets' style: telescoping hydraulic
cylinders in place of the two the pad has baked into its carriage (erector_rig), hold-down jaws that can open
(clamp_jaws), frost on the tank (add_frost), vent vapor, the countdown clock, the clear nose with nothing under it
(clear_nose), the processing building cut open with 48 satellites in it (processing_hall), a wall board with three
prints, and the "older print" of shot 60, whose picture this file renders itself (a generic pad of our own with a
smoke column; `-- --photo <png>`, run once by the desk_old build and kept under out/newglenn/previs/ch05_photo/).
"""
import math
import os
import random
import subprocess
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(5)
S = CH.shot
W = CH.W
rad = math.radians
PAD_CLIP = (0.5, 40000.0)       # the pad is hundreds of meters across (pad.camera uses the same)
PHOTO_DIR = os.path.join(seq.ROOT, "out", "newglenn", "previs", "ch05_photo")
PHOTO_VER = "v3"                # change it to render the older print's picture again


# ============================================================================= helpers (candidates for seq.py)


def look(cam_at, target, lens=None, fstop=None):
    """A pose from where the camera stands and what it looks at (seq.pose takes orbit numbers). As ch03.look."""
    dx, dy = cam_at[0] - target[0], cam_at[1] - target[1]
    return pose(target, math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam_at[2] - target[2], lens=lens, fstop=fstop)


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3.0 - 2.0 * x)


def value_node(nd, name, value):
    """A named Value node (key it with seq.val_keys). As ch06.value_node."""
    v = nd.new("ShaderNodeValue")
    v.name = v.label = name
    v.outputs[0].default_value = value
    return v.outputs[0]


def power_node(mat, name="power"):
    """Give a material a Value node `name` (1.0) that multiplies the strength of every Emission node in it, so a
    glow the set built with a fixed strength can be keyed with seq.val_keys(mat, "power", ...). As ch01.power_node."""
    if name in mat.node_tree.nodes:
        return mat
    nd = e2f.Nodes(mat.node_tree)
    val = value_node(nd, name, 1.0)
    for n in [n for n in nd.n if n.type == "EMISSION"]:
        s = n.inputs["Strength"]
        src = s.links[0].from_socket if s.is_linked else s.default_value
        nd.l.new(nd.math("MULTIPLY", src, val), s)
    return mat


def grow_from(objs, at, col, name):
    """An empty at `at` holding the objects (they keep their places): scale it to grow them out of that point."""
    e = e2f.empty(name, tuple(at), col)
    bpy.context.view_layer.update()
    for o in objs:
        seq.reparent(o, e)
    return e


def drift_noise(mat, a, b, offset):
    """Let a noise-driven volume or surface drift: slide its (first) Mapping node by `offset` (in the noise's own
    units) steadily from frame a to b. The pattern moves the opposite way. As ch06.drift_noise."""
    mp = next(n for n in mat.node_tree.nodes if n.type == "MAPPING")
    sock = mp.inputs["Location"]
    base = tuple(sock.default_value)
    for f, k in ((a, 0.0), (b, 1.0)):
        sock.default_value = tuple(v + k * o for v, o in zip(base, offset))
        sock.keyframe_insert("default_value", frame=f)
    seq.set_linear(mat.node_tree, {a})


def steady_lights(scene, mats):
    """Glows whose strength is keyed: sample them always the same way, and without the light tree (ch01 measured
    jumps in the haze they light otherwise). As ch06.steady_lights."""
    for m in mats:
        m.cycles.emission_sampling = "FRONT_BACK"
    scene.cycles.use_light_tree = False


def flicker(rnd, a, b, lo, hi, every=3):
    """[(frame, value)] wandering between lo and hi from a to b (firelight)."""
    return [(f, rnd.uniform(lo, hi)) for f in range(a, b + 1, every)]


def lamp_keys(light, pts):
    """Key a lamp's watts through [(frame, watts)], linear."""
    seq.keys(light.data, "energy", pts, linear=True)


def draw_on(obj, a, b):
    """A pen line (a curve with a bevel: dp.tube, dp.tick_mark) draws itself from its first point to its last in
    frames a..b; it is hidden before a. As ch03.draw_on."""
    obj.hide_render = obj.hide_viewport = False
    e2f.visible(obj, a, None)
    seq.keys(obj.data, "bevel_factor_end", [(a, 0.0), (b, 1.0)])


def lens_at(cam, f):
    """The camera's focal length at a frame (its keyed curve, or the fixed value)."""
    for fc in seq.fcurves(cam.rig.cam.data):
        if fc.data_path == "lens":
            return fc.evaluate(f)
    return cam.rig.cam.data.lens


def ride_zoom(cam, objs, frame, a, b, name):
    """Labels made with seq.labels(follow=True) keep their place and size in the picture only while the lens stays
    as it was at `frame`. Hang them on an empty that scales against the zoom from frame a to b, so they hold still
    through a move that also changes the focal length."""
    hold = e2f.empty(name, (0, 0, 0))
    hold.parent = cam.rig.cam
    for o in objs:
        o.parent = hold
    l0 = lens_at(cam, frame)
    pts = []
    for f in range(a, b + 1):
        k = l0 / lens_at(cam, f)
        pts.append((f, (k, k, 1.0)))
    seq.keys(hold, "scale", pts, linear=True)
    return hold


def tag_lamp(tm, col, root, at, w=0.9, angle=18):
    """A small warm lamp on a paper tag (the table's own light leaves paper dull). As ch04's `lit`."""
    li = tm.spot(root.name + "_lamp", (at[0] + 0.03, at[1] - 0.75, at[2] + 0.22), at, w, angle=angle, blend=0.7, color=(1.0, 0.93, 0.82), col=col, radius=0.02)
    bpy.context.view_layer.update()
    li.parent = root
    li.matrix_parent_inverse = root.matrix_world.inverted()
    return li


def stand_tag(tm, col, text, at, height, w, h, f, off, lamp=1.2, angle=22, yaw=0.0, color="paper", name="tag"):
    """A paper tag on a wire stand (the table set's own) that slides in from `off` meters to the side at frame f,
    with its small lamp. Returns the tag_on_stand dict."""
    tg = tm.tag_on_stand(col, text, at, height, w, h, color, yaw, 5.0, name=name)
    tag_lamp(tm, col, tg["root"], (at[0], at[1], at[2] + height + h / 2), lamp, angle)
    seq.slide(tg["root"], f, f + 20, (off, 0.0, 0.0))
    return tg


# ----------------------------------------------------------------------------- vapor


def mat_puff(name, color=(0.90, 0.93, 0.97), glow=0.35, power=2.2):
    """Soft white puffs of cold vapor: opaque in the middle, gone at the edges. Each puff's own object color alpha
    fades it (key obj.color); the Value node "density" thins them all. As ch03.mat_puff."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    a = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), power)
    info = nd.new("ShaderNodeObjectInfo")
    a = nd.math("MULTIPLY", a, info.outputs["Alpha"])
    a = nd.math("MULTIPLY", a, nd.ramp(nd.noise(1.7, 3.0, 0.6, e2f.object_coords(nd)), [(0.28, e2f.gray(0.2)), (0.66, e2f.gray(1))]))
    a = nd.math("MULTIPLY", a, value_node(nd, "density", 1.0), clamp=True)
    tr = nd.new("ShaderNodeBsdfTransparent")
    di = nd.new("ShaderNodeBsdfDiffuse", inputs={"Color": (*color, 1)})
    em = nd.new("ShaderNodeEmission", inputs={"Color": (0.80, 0.88, 1.0, 1), "Strength": glow})
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(di.outputs[0], add.inputs[0])
    nd.l.new(em.outputs[0], add.inputs[1])
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(a, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(add.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def puff_mesh(name="puff"):
    """One smooth unit sphere that every puff shares."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def vent_puffs(col, mat, at, out, a, b, rnd, every=1.6, reach=11.0, wind=(2.5, -1.0), sink=0.12, size=1.0, name="vent"):
    """Cold vapor blowing out of a vent at the world point `at` from frame a to b: puffs that shoot out along the
    unit vector `out`, slow down, sink (it is heavier than air), drift with the wind, swell and fade. ch03's
    leak_puffs at the size of the real rocket. `sink` is how much of its fall a puff has behind it when it has
    slowed down (more = it drops away at once); `size` scales the puffs. Returns the puffs."""
    me = puff_mesh(name + "_puff")
    me.materials.append(mat)
    out = Vector(out).normalized()
    side = Vector((-out.y, out.x, 0.0))
    puffs = []
    f, i = float(a), 0
    while f < b:
        f0 = int(round(f))
        life = rnd.randint(34, 56)
        p = e2f.link(bpy.data.objects.new(f"{name}_{i}", me), col)
        p.visible_shadow = False
        p.rotation_euler = (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28))
        e2f.visible(p, f0, min(b, f0 + life), children=False)
        p0 = Vector(at) + side * rnd.uniform(-0.25, 0.25) + Vector((0, 0, rnd.uniform(-0.2, 0.2)))
        d = out * rnd.uniform(0.6, 1.0) * reach + side * rnd.uniform(-0.25, 0.25) * reach + Vector((wind[0], wind[1], -rnd.uniform(0.35, 0.9) * reach))
        seq.keys(p, "location", [(f0, tuple(p0)), (f0 + life * 0.28, tuple(p0 + Vector((d.x * 0.55, d.y * 0.55, d.z * sink)))), (f0 + life, tuple(p0 + d))])
        r0, r1 = rnd.uniform(0.35, 0.5) * size, rnd.uniform(2.2, 3.6) * size
        seq.keys(p, "scale", [(f0, (r0, r0, r0)), (f0 + life * 0.28, (r1 * 0.5,) * 3), (f0 + life, (r1 * 1.1, r1 * 1.1, r1 * 0.85))])
        top = rnd.uniform(0.55, 0.95)
        seq.keys(p, "color", [(f0, (1, 1, 1, 0.0)), (f0 + 4, (1, 1, 1, top)), (f0 + life * 0.45, (1, 1, 1, top * 0.55)), (f0 + life, (1, 1, 1, 0.0))])
        puffs.append(p)
        f += every * rnd.uniform(0.7, 1.3)
        i += 1
    return puffs


# ============================================================================= the PAD at dusk and at night


def pad_dusk(scene, te="back"):
    """The DUSK state of the PAD set, as pad_states.build("DUSK") dresses it (which builds it with te="raise").
    Returns the pad dict."""
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24          # as pad_states.build (seq.start set 16)
    pad = P.build_pad("DUSK", te=te)
    FX.dressing(pad, night=False)
    P.light_state(scene, "DUSK", pad)
    FX.haze(pad["col"], 0.00007, (0.75, 0.84, 1.0))
    FX.bloom(scene)
    return pad


def pad_night(scene):
    """The NIGHT state of the PAD set, as pad_states.build("NIGHT") dresses it. As ch06.pad_night."""
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24
    pad = P.build_pad("NIGHT", te="back")
    FX.dressing(pad, night=True)
    P.light_state(scene, "NIGHT", pad)
    FX.haze(pad["col"], 0.00055, (0.85, 0.9, 1.0))
    FX.night_vapor(pad)
    FX.bloom(scene)
    return pad


# ----------------------------------------------------------------------------- the transporter-erector that moves

RAISE = [(4, 0.0), (22, 0.28), (66, 0.50), (106, 1.0), (134, 1.0), (148, 0.0)]   # the lift: (frame, relative speed); it starts lying down and is upright at the last frame
BACK = (162, 192, 14.0)          # the arm lets go: from frame, to frame, degrees it leans back
CYL = dict(foot=(27.0, 1.3), on_arm=(-1.0, 24.0), side=3.6, tail=3.1, barrel=2.2, stages=7, stage_len=5.2)


def raise_angles(end):
    """Degrees from upright for every frame 0..end: (the rocket's, the arm's). The rocket goes from 90 to 0 by the
    speed profile RAISE and stays; the arm goes with it and then leans back (BACK)."""
    def v(f):
        for (f0, v0), (f1, v1) in zip(RAISE, RAISE[1:]):
            if f0 <= f <= f1:
                return v0 + (v1 - v0) * (f - f0) / (f1 - f0)
        return 0.0
    f_end = RAISE[-1][0]
    total = sum((v(f) + v(f + 1)) / 2 for f in range(f_end))
    rocket, th = [], 90.0
    for f in range(end + 1):
        rocket.append(max(0.0, th) if f < f_end else 0.0)
        th -= 90.0 * (v(f) + v(f + 1)) / 2 / total
    b0, b1, lean = BACK
    arm = [r + lean * smooth((f - b0) / (b1 - b0)) for f, r in enumerate(rocket)]
    return rocket, arm


def erector_rig(pad, end):
    """Make the pad's transporter-erector work for frames 0..end (build the pad with te="back"):
      * the rocket hangs on a carrier at the hinge that tips with the arm until it stands on the table, then stays;
      * the arm (strongback) tips with it and then leans back on its own;
      * the two hydraulic cylinders the set has baked into the carriage (at the built angle) are taken out and
        replaced by telescoping ones that follow the arm: a barrel on a trunnion at the carriage, seven chrome
        stages that come out one after another, an eye on the arm.
    Everything is keyed frame by frame from the same angle table, so nothing drifts apart. Returns the angle
    tables (rocket, arm)."""
    import pad as P
    col, M = pad["col"], pad["M"]
    arm, car, rk = pad["te_arm"], pad["te_carriage"], pad["rocket"]
    H, DZ = P.HINGE, P.DECK_Z
    built = math.degrees(arm.rotation_euler.y)
    foot2 = Vector((H.x + CYL["foot"][0], DZ + CYL["foot"][1]))            # (x, z) of the trunnion
    ax, az = CYL["on_arm"]

    def tip2(deg):                                        # (x, z) of the eye on the arm
        t = rad(deg)
        return Vector((H.x + ax * math.cos(t) + az * math.sin(t), H.z - ax * math.sin(t) + az * math.cos(t)))

    # ---- the baked cylinders out of the carriage mesh (the ball and the box at each foot stay)
    frame = bpy.data.objects["te_carriage_frame"]
    segs = []
    for sy in (-CYL["side"], CYL["side"]):
        t = tip2(built)
        segs.append((Vector((foot2.x, sy, foot2.y)), Vector((t.x, sy, t.y))))

    def baked(c):
        for a, b in segs:
            d = b - a
            ln = d.length
            d /= ln
            s = (c - a).dot(d)
            if 1.2 < s < ln + 0.2 and ((c - a) - d * s).length < 0.95:
                return True
            if (c - b).length < 0.75:
                return True
        return False

    old = seq.split_mesh(frame, baked, "te_cylinders_baked")
    bpy.data.objects.remove(old, do_unlink=True)

    # ---- the rocket on its carrier
    carrier = e2f.empty("rocket_carrier", tuple(H), col)
    carrier.parent = car
    rk.parent = carrier
    rk.location = (-9.0, 0.0, 0.0)
    rocket, arm_deg = raise_angles(end)
    seq.keys(carrier, "rotation_euler", [(f, rad(a)) for f, a in enumerate(rocket)], linear=True, index=1)
    seq.keys(arm, "rotation_euler", [(f, rad(a)) for f, a in enumerate(arm_deg)], linear=True, index=1)

    # ---- the new cylinders: built along the local +Z of a pivot at the trunnions
    n, sl = CYL["stages"], CYL["stage_len"]
    d_min = (tip2(90.0) - foot2).length
    d_max = (tip2(0.0) - foot2).length
    lip = (d_min - CYL["barrel"]) / n
    e_max = (d_max - d_min) / n + 0.03
    pivot = e2f.empty("te_cyl", (foot2.x, 0.0, foot2.y), col)
    pivot.parent = car
    g = P.Geo()      # 0 paint, 1 steel
    for sy in (-CYL["side"], CYL["side"]):
        g.tube((0, sy, -CYL["tail"]), (0, sy, CYL["barrel"]), 0.78, 0, 24)
        g.tube((0, sy, CYL["barrel"] - 0.35), (0, sy, CYL["barrel"] + 0.12), 0.88, 1, 24)
        g.tube((0, sy, -CYL["tail"] - 0.1), (0, sy, -CYL["tail"] + 0.3), 0.84, 1, 24)
        g.tube((0, sy - 0.95 * (1 if sy > 0 else -1), 0), (0, sy + 0.95 * (1 if sy > 0 else -1), 0), 0.34, 1, 12)      # trunnion pins
    g.finish("te_cyl_barrels", col, [M["erector"], M["steel"]], smooth=True, parent=pivot)
    stages = []
    for k in range(n):
        r = 0.70 - 0.055 * k
        g = P.Geo()  # 0 chrome, 1 steel
        for sy in (-CYL["side"], CYL["side"]):
            g.tube((0, sy, -sl), (0, sy, 0.0), r, 0, 20)
            g.tube((0, sy, -0.30), (0, sy, 0.0), r + 0.06, 1, 20)
            if k == n - 1:
                g.ball((0, sy, 0.0), 0.60, 1, 12)
        st = g.finish(f"te_cyl_stage_{k}", col, [M["chrome"], M["steel"]], smooth=True, parent=pivot)
        stages.append(st)
    g = P.Geo()      # the eyes on the arm, bridged to the strongback's chords
    for sy in (-CYL["side"], CYL["side"]):
        g.box((ax, sy * 0.86, az), (1.0, 1.5, 1.1), 0)
        g.tube((ax, sy - 0.8 * (1 if sy > 0 else -1), az), (ax, sy + 0.8 * (1 if sy > 0 else -1), az), 0.26, 1, 12)
    g.finish("te_cyl_eyes", col, [M["erector"], M["steel"]], smooth=True, parent=arm)
    rot, tops = [], [[] for _ in range(n)]
    for f, a in enumerate(arm_deg):
        d = tip2(a) - foot2
        rot.append((f, math.atan2(d.x, d.y)))
        out = d.length - d_min                              # how far the stages are out in all
        top = CYL["barrel"]
        for k in range(n):
            e = min(e_max, max(0.0, out - k * e_max))
            top += lip + e
            tops[k].append((f, top))
    seq.keys(pivot, "rotation_euler", rot, linear=True, index=1)
    for st, pts in zip(stages, tops):
        seq.keys(st, "location", pts, linear=True, index=2)
    return rocket, arm_deg


def clamp_jaws(col, M, hooks=True):
    """Cut the eight hold-down jaws (and their pivot pins) out of the pad's deck fittings and hang each on a pivot
    at its pin, so it can open: turn the pivot's rotation_euler.y (0 = shut on the base ring, positive lifts the
    jaw's nose up and back). hooks=True gives each jaw a longer hook on top that reaches the hull (the set's jaw is
    a short block: its swing is hard to see). Returns the pivots, in order round the ring from 22.5 degrees."""
    import pad as P
    deck = bpy.data.objects["deck_fittings"]
    R, DZ = P.R, P.DECK_Z

    def which(c):
        a = math.degrees(math.atan2(c.y, c.x))
        k = round((a - 22.5) / 45.0)
        ak = rad(22.5 + 45.0 * k)
        rr = c.x * math.cos(ak) + c.y * math.sin(ak)
        t = -c.x * math.sin(ak) + c.y * math.cos(ak)
        if abs(t) < 0.33 and R + 0.15 < rr < R + 1.0 and DZ + 1.15 < c.z < DZ + 1.82:
            return k % 8
        return None

    jaws = seq.split_mesh(deck, lambda c: which(c) is not None, "clamp_jaws")
    pivots = []
    for k in range(8):
        j = seq.split_mesh(jaws, lambda c, k=k: which(c) == k, f"clamp_jaw_{k}")
        a = rad(22.5 + 45.0 * k)
        p = e2f.empty(f"clamp_pivot_{k}", ((R + 0.75) * math.cos(a), (R + 0.75) * math.sin(a), DZ + 1.6), col)
        p.rotation_euler = (0.0, 0.0, a)
        bpy.context.view_layer.update()
        seq.reparent(j, p)
        if hooks:                                          # in the pivot's own frame: +X points away from the rocket
            g = P.Geo()      # 0 yellow, 1 steel
            g.beam((0.42, 0, 0.30), (-0.70, 0, 0.30), 0.46, 0, h=0.24)
            g.box((-0.62, 0, 0.02), (0.20, 0.46, 0.50), 1)
            g.beam((0.42, 0, 0.30), (0.80, 0, 0.62), 0.30, 0, h=0.20)
            g.finish(f"clamp_hook_{k}", col, [M["yellow"], M["steel"]], parent=p)
        pivots.append(p)
    bpy.data.objects.remove(jaws, do_unlink=True)
    return pivots


def add_frost(mat):
    """Frost for the tank wall (a copy of the hull paint on a pad.vlathe, whose own X runs up the rocket): a matte,
    faintly blue-white coat with a ragged upper edge, below the height given by the Value node "frost" (meters
    above the rocket's base; start it well below zero)."""
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    front = value_node(nd, "frost", -20.0)
    ragged = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(0.30, 5.0, 0.62, co), 0.5), 14.0)
    m = nd.math("DIVIDE", nd.math("SUBTRACT", nd.math("ADD", front, ragged), sep.outputs["X"]), 3.0, clamp=True)
    grain = nd.noise(2.6, 4.0, 0.7, co)
    fac = nd.math("MULTIPLY", m, nd.math("ADD", 0.78, nd.math("MULTIPLY", grain, 0.22)), clamp=True)
    frost = nd.new("ShaderNodeBsdfPrincipled", inputs={"Base Color": e2f.rgba(*FROST), "Roughness": 0.88, "Emission Color": e2f.rgba(0.55, 0.78, 1.0), "Emission Strength": FROST_GLOW})
    nd.set(frost, "Normal", nd.bump(grain, strength=0.5, distance=0.03))
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(fac, mix.inputs[0])
    nd.l.new(src, mix.inputs[1])
    nd.l.new(frost.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


# ----------------------------------------------------------------------------- the countdown clock

SEG_AT = {"a": (0.0, 1.0, "h"), "g": (0.0, 0.0, "h"), "d": (0.0, -1.0, "h"), "f": (-1.0, 0.5, "v"), "b": (1.0, 0.5, "v"), "e": (-1.0, -0.5, "v"), "c": (1.0, -0.5, "v")}
SEG_OF = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}


def countdown_clock(col, at, toward, mid_z, value, a, b, glow=None, name="clock"):
    """A countdown clock on two legs standing at `at` (x, y), its face turned toward the point `toward`, the middle
    of its board `mid_z` above the ground: six seven-segment digits in three pairs (hours, minutes, seconds: HH:MM:SS)
    with two colons, digits only. value(f) gives the whole seconds left at frame f; the lit segments are keyed for
    frames a..b. Minutes and seconds never pass 59, so every frame shows a valid time. Returns its root."""
    import pad as P
    glow = CLOCK[0] if glow is None else glow
    root = e2f.empty(name, (at[0], at[1], 0.0), col)
    root.rotation_euler = (0, 0, math.atan2(toward[0] - at[0], -(toward[1] - at[1])))      # its face (-Y) at the camera
    BW, BH, BT = 9.4, 2.9, 0.40
    dh, dw, st = 1.75, 0.95, 0.20
    dark = e2f.mat_plain(name + "_case", (0.012, 0.012, 0.014), rough=0.6)
    off = e2f.mat_plain(name + "_off", (0.05, 0.022, 0.012), rough=0.5)
    lit, _ = e2f.mat_emission(name + "_lit", (1.0, 0.30, 0.05), glow)
    g = P.Geo()      # 0 case, 1 unlit segments, 2 steel
    g.box((0, 0, mid_z), (BW, BT, BH), 0)
    g.box((0, -BT / 2 - 0.02, mid_z + BH / 2 + 0.10), (BW + 0.3, BT + 0.5, 0.2), 0)          # a hood over the face
    for sx in (-3.3, 3.3):
        g.beam((sx, 0.05, 0.0), (sx, 0.05, mid_z - BH / 2), 0.36, 2)
        g.box((sx, 0.05, 0.12), (1.6, 1.6, 0.24), 2)
    g.beam((-3.3, 0.05, (mid_z - BH / 2) * 0.55), (3.3, 0.05, (mid_z - BH / 2) * 0.55), 0.2, 2)
    xs = (-3.55, -2.45, -0.55, 0.55, 2.45, 3.55)
    yf = -BT / 2

    def seg_box(x0, key):
        sx, sz, way = SEG_AT[key]
        if way == "h":
            return (x0, mid_z + sz * (dh / 2 - st / 2)), (dw - 1.5 * st, st)
        return (x0 + sx * (dw / 2 - st / 2), mid_z + sz * dh / 2), (st, dh / 2 - 1.4 * st)

    for x0 in xs:
        for key in "abcdefg":
            (cx, cz), (w, h) = seg_box(x0, key)
            g.box((cx, yf - 0.015, cz), (w, 0.03, h), 1)
    case = g.finish(name + "_case", col, [dark, off, bpy.data.materials.get("mast_paint") or dark], parent=root)
    dots = P.Geo()
    for cx in (-1.5, 1.5):
        for dz in (-0.42, 0.42):
            dots.box((cx, yf - 0.05, mid_z + dz), (st * 1.1, 0.04, st * 1.1), 0)
    dots.finish(name + "_dots", col, [lit], parent=root, shadow=False)
    segs = {}
    for i, x0 in enumerate(xs):
        for key in "abcdefg":
            (cx, cz), (w, h) = seg_box(x0, key)
            o = e2f.box(f"{name}_d{i}{key}", (w, 0.04, h), (cx, yf - 0.05, cz), col, lit, bevel=0)
            o.parent = root
            o.visible_shadow = False
            segs[(i, key)] = o
    state = {}
    for f in range(a, b + 1):
        t = max(0, int(value(f)))
        hh, mm, ss = (t // 3600) % 100, (t // 60) % 60, t % 60
        assert mm < 60 and ss < 60
        digits = (hh // 10, hh % 10, mm // 10, mm % 10, ss // 10, ss % 10)
        for i, dgt in enumerate(digits):
            for key in "abcdefg":
                on = key in SEG_OF[dgt]
                if state.get((i, key)) != on:
                    state[(i, key)] = on
                    for path in ("hide_render", "hide_viewport"):
                        e2f.key(segs[(i, key)], path, f, not on)
    return root


# ============================================================================= pad_raise: shots 50, 51, 52

def sky_label():
    """Label settings for words over a bright sky or a floodlit tower (chapter 7's skylab(), shot 83): the letters
    are thin plates (no fat sides when they sit far off the lens axis), they glow brighter than the sky, and the
    dark rim is twice as wide as usual, so it reads as a dark outline at 480 x 270."""
    return dict(edge=0.12, thick=0.03, mat=seq.label_mat(2.0))


FROST = (0.66, 0.82, 1.0)        # shot 52: the frost's color ...
FROST_GLOW = 0.16                # ... a little light of its own, so it reads in the dusk
FROST_RUN = (190, 252)           # ... and the frames in which it climbs the tank
VENT = (0.30, 0.9)               # shot 52: the vent vapor's own glow, and its density
CLOCK = (7.0, 600, 3)            # shot 52: the digits' glow; the seconds the clock stands at before it runs (00:10:00, ten minutes
                                 # to go, as HH:MM:SS); frames per second counted off (the scene is a time-lapse: ten a second)
WORK_W = 5000.0                  # shot 51: watts of the work light on the hold-down ring
JAW_OPEN = 62.0                  # shot 51: degrees the hold-down jaws stand open while the rocket comes down
JAWS_SHUT = 174                  # ... and the frame the first one starts to close


def scene_pad_raise(scene):
    import pad as P
    pad = pad_dusk(scene, te="back")                       # the tower's arms and hoses as they are with the rocket standing
    col, M = pad["col"], pad["M"]
    DZ, R = P.DECK_Z, P.R
    s50, s51, s52 = S(50), S(51), S(52)
    END = s52.last
    rnd = random.Random(52)

    # ---- the lift (shots 50-51): the cylinders push the arm up, the rocket comes to stand on the table, the
    #      hold-down jaws close on its base ring one after another, the arm lets go and leans back
    rocket_deg, arm_deg = erector_rig(pad, END)
    up = RAISE[-1][0]                                      # the frame the rocket is upright
    jaws = clamp_jaws(col, M)
    P.spot("clamp_work", (13.0, 15.0, 17.0), (1.0, 2.6, 7.4), WORK_W, angle=34, blend=0.6, color=(1.0, 0.90, 0.74), col=col, radius=0.6)      # a work light on the base ring
    for k, p in enumerate(jaws):
        f0 = JAWS_SHUT + int(round(1.7 * ((k + 1) % 8)))  # round the ring, starting next to the arm
        seq.keys(p, "rotation_euler", [(0, rad(JAW_OPEN)), (f0, rad(JAW_OPEN)), (f0 + 7, rad(-2.5)), (f0 + 10, 0.0)], index=1)

    # ---- the camera: ONE move through the three shots (a single cut marker, at frame 0). Close on the hinge and
    #      the cylinders; back and out to the whole rocket swinging up against the sky; in to the base as it sits
    #      down and the jaws close; up the tank as the frost climbs; back and down to the countdown clock.
    bt = s52.beats[0]
    assert bt.text == "THE REAL COUNTDOWN"
    cam = seq.Cam(scene, "cam_50", lens=35, clip=PAD_CLIP).cut(s50.a)
    f_wide = W("whole", s51.a) + 8
    f_base = JAWS_SHUT + 4
    f_tank = W("propellant", s52.a) + 12
    K = [
        (0, look((39.0, 30.0, 13.0), (26.0, 0.0, 8.0), lens=32)),
        (44, look((42.0, 35.0, 12.0), (24.5, 0.0, 10.4), lens=32)),
        (94, look((64.0, 124.0, 5.0), (38.0, 0.0, 34.0), lens=30)),
        (f_wide, look((58.0, 176.0, 3.5), (12.0, 0.0, 46.0), lens=28)),
        (up + 2, look((42.0, 118.0, 6.0), (4.0, 0.0, 36.0), lens=30)),
        (f_base, look((9.8, 17.0, 11.4), (1.4, 2.2, 7.7), lens=40)),
        (s52.a, look((9.2, 16.2, 11.6), (1.3, 2.2, 7.9), lens=40)),
        (f_tank, look((10.0, 38.0, 11.0), (0.0, 0.0, 33.0), lens=32)),
        (bt.f + 28, look((39.2, 83.0, 2.3), (4.4, 0.0, 16.6), lens=30)),
        (END, look((40.0, 84.0, 2.2), (4.0, 0.0, 17.0), lens=30)),
    ]
    cam.path(K)

    # ---- shot 52: frost climbs the tank wall (the tank's own copy of the hull paint), vapor blows from a vent
    #      in the side and sinks
    tank = bpy.data.objects["stage1"]
    frost = add_frost(seq.own_material(tank, "frost", 0))
    seq.val_keys(frost, "frost", [(0, -20.0), (FROST_RUN[0], -6.0), (FROST_RUN[1], 62.0)], linear=True)
    puff = mat_puff("vent_vapor", glow=VENT[0])
    seq.val_keys(puff, "density", [(0, VENT[1])])
    va = rad(35.0)                                         # the vent fitting on the side the camera sees (pad.build_rocket)
    out = Vector((math.cos(va), math.sin(va), 0.0))
    vent_puffs(col, puff, tuple(out * (R + 0.3) + Vector((0, 0, DZ + 30.7))), (1.0, 0.12, 0.0), s52.a + 6, END + 1, rnd, reach=9.0, wind=(2.5, -1.5), sink=0.5, size=0.8)   # it blows along +X, across the picture, and sinks

    # ---- the countdown clock (HH:MM:SS): it stands at 00:10:00 through the lift and starts to run at the beat
    at, fh, m = cam.point(END, -0.42, -0.15, 24.0)
    eye = m.translation
    countdown_clock(col, (at.x, at.y), (eye.x, eye.y), at.z, lambda f: CLOCK[1] - max(0, f - bt.f) // CLOCK[2], 0, END)
    print("CLOCK at", tuple(round(v, 1) for v in at))

    # ---- the words: letters that ride with the camera (ride_zoom holds them still while the lens changes)
    sky = dict(follow=True, depth=4.0, col=col, **sky_label())
    assert s50.text == "THE LAST STEP: A HOTFIRE"
    t = seq.labels(cam, 20, s50.text, W("last", s50.a), hide=s50.b + 8, x=0.36, y=0.400, size=0.068, name="last_step", **sky)
    ride_zoom(cam, t, 20, 0, s50.b + 9, "ride_last_step")
    assert s51.text == "THE WHOLE ROCKET · BOTH STAGES"
    t = seq.labels(cam, f_wide, s51.text, [W("whole", s51.a) - 4, W("both", s51.a) - 2], hide=s52.a + 6, x=-0.50, y=0.15, size=0.068, small=1.0,
                   name="whole_rocket", **sky)
    ride_zoom(cam, t, f_wide, s51.a, s52.a + 7, "ride_whole_rocket")
    assert s52.text == "PROPELLANT LOADED"
    f_p = W("propellant", s52.a) - 2
    t = seq.labels(cam, f_p + 20, s52.text, f_p, hide=bt.f + 10, x=-0.50, y=0.385, size=0.068, name="propellant", **sky)
    ride_zoom(cam, t, f_p + 20, f_p - 1, bt.f + 11, "ride_propellant")
    f_c = W("real", bt.f) - 8
    t = seq.labels(cam, END, bt.text, f_c, x=-0.50, y=0.385, size=0.066, name="countdown", **sky)
    ride_zoom(cam, t, END, f_c - 1, END, "ride_countdown")


# ============================================================================= pad_fire: shots 53, 54

CLOUD = [(0.03, 0.02, 0.03), (0.50, 0.60, 0.56), (0.74, 0.82, 0.80), (1.0, 1.0, 1.0)]    # the steam cloud's size: at its start, at the end of shot 53, at the start and the end of shot 54
PREVIS_VOLUMES = True            # march through the night vapor and the spray in fixed steps (Cycles' "biased" volumes), as chapter 6 does: about
                                 # half the time here and the same picture at previs size; look at it again before the full-size render
DECK_GLOW = 2600.0               # shot 53: watts of the firelight that comes up through the table round the rocket's base


def vapor_drift(a, b):
    """The cold vapor drifts downwind (+X) and climbs a little (as in chapters 1 and 6)."""
    k = (b - a) / 330.0
    drift_noise(bpy.data.materials["vapor"], a, b, (-13.0 * k, 2.0 * k, -2.5 * k))
    drift_noise(bpy.data.materials["vapor_vent"], a, b, (-17.0 * k, 3.0 * k, -3.0 * k))


def scene_pad_fire(scene):
    import pad as P
    import pad_fx as FX
    pad = pad_night(scene)
    scene.cycles.volume_biased = PREVIS_VOLUMES
    col = pad["col"]
    DZ, R = P.DECK_Z, P.R
    clamp_jaws(col, pad["M"])                              # the jaws as shot 51 left them: shut
    s53, s54 = S(53), S(54)
    A, END = s53.a, s54.last
    vapor_drift(A, s54.b)
    rnd = random.Random(53)
    ob, mt = bpy.data.objects, bpy.data.materials

    # ---- the hotfire, as the set's HOTFIRE state builds it, brought on in time (chapter 6 lights it the same way):
    #      the deluge's spray, then the seven flames (the middle one first), the jet down the trench, the steam
    #      bursting out of the trench mouth toward the sea and rolling up round the table
    ig = W("light", s53.a)
    FX.hotfire(pad)
    for name in ("flame", "flame_core", "flame_jet", "steam", "steam_collar"):
        power_node(mt[name])
    steady_lights(scene, [mt[n] for n in ("flame", "flame_core", "flame_jet", "steam", "steam_collar")])
    spray = grow_from([ob["spray"]], (0.0, 0.0, DZ - 2.0), col, "spray_grow")
    seq.keys(spray, "scale", [(A, (0.30, 0.30, 0.15)), (ig - 2, (1.0, 1.0, 1.0))])
    for i, (x, y) in enumerate(P.ENGINES):
        e = grow_from([ob[f"flame_{i}"], ob[f"flame_core_{i}"]], (x, y, DZ - 0.25 - 2.25), col, f"flame_grow_{i}")
        f0 = ig + (0 if i == 0 else 1 + (i * 3) % 4)
        e2f.visible(e, ig, None)
        seq.keys(e, "scale", [(ig, (0.10, 0.10, 0.02)), (f0, (0.10, 0.10, 0.02)), (f0 + 3, (0.55, 0.55, 0.30)), (f0 + 8, (1, 1, 1.07)), (f0 + 14, (1, 1, 0.97)),
                              (f0 + 22, (1, 1, 1.03)), (END, (1, 1, 1.0))])
    jet = ob["flame_jet"]
    e2f.visible(jet, ig + 3, None)
    seq.keys(jet, "scale", [(ig + 3, (0.04, 0.5, 0.5)), (ig + 12, (0.45, 0.9, 0.9)), (ig + 30, (1.0, 1.0, 1.0)), (END, (1.03, 1.0, 1.0))])
    for name, lag in (("fire_key", 0), ("fire_trench", 4), ("fire_far", 12)):
        li = ob[name]
        w = li.data.energy
        lamp_keys(li, [(A - 1, 0.0), (ig + lag, 0.0), (ig + lag + 6, w * 1.15)] + [(f, w * v) for f, v in flicker(rnd, ig + lag + 9, END, 0.88, 1.10)])
    for name in ("flame", "flame_core", "flame_jet"):
        seq.val_keys(mt[name], "power", [(ig, 0.5), (ig + 5, 1.2)] + flicker(rnd, ig + 8, END, 0.90, 1.10))
    cloud = grow_from([ob["steam_cloud"], ob["steam_buds"]], (0.0, -84.0, 1.0), col, "steam_grow")
    e2f.visible(cloud, ig + 8, None)
    seq.keys(cloud, "scale", [(ig + 8, CLOUD[0]), (s53.last, CLOUD[1]), (s54.a, CLOUD[2]), (END, CLOUD[3])], linear=True)
    collar = grow_from([ob["steam_collar"]], (0.0, -2.0, 0.0), col, "collar_grow")
    e2f.visible(collar, ig + 3, None)
    seq.keys(collar, "scale", [(ig + 3, (0.10, 0.10, 0.05)), (ig + 30, (0.75, 0.75, 0.6)), (s53.last, (0.95, 0.95, 0.9)), (END, (1.0, 1.0, 1.0))])
    for name in ("steam", "steam_collar"):
        seq.val_keys(mt[name], "power", [(ig, 0.0), (ig + 14, 1.0)] + flicker(rnd, ig + 18, END, 0.90, 1.10, 4))
    # firelight coming up through the table's opening onto the base ring and the shut jaws
    glow = P.point("deck_glow", (2.6, -3.6, DZ + 0.5), 0.0, (1.0, 0.52, 0.18), 0.6, col, shadow=True)
    lamp_keys(glow, [(A - 1, 0.0), (ig + 2, 0.0), (ig + 8, DECK_GLOW)] + [(f, DECK_GLOW * v) for f, v in flicker(rnd, ig + 11, s53.last, 0.75, 1.20)] + [(s54.a, 0.0)])

    # ---- shot 53: from beside the trench, looking under the table as the engines light; the camera climbs and
    #      comes in on the hold-down ring, which stays shut, the fire under it
    s = s53
    cam = seq.Cam(scene, "cam_53", lens=28, clip=(0.1, 40000.0)).cut(s.a)
    cam.path([
        (s.a, look((9.5, -24.5, 2.0), (0.0, -2.0, 3.7), lens=28)),
        (W("under", s.a), look((11.5, -26.0, 7.4), (0.0, -1.2, 5.4), lens=28)),
        (s.last, look((7.6, -14.8, 9.7), (0.3, -1.4, 7.2), lens=28)),
    ])
    lines = s.text.split(" · ")
    assert lines == ["ALL SEVEN ENGINES", "WELL UNDER A MINUTE", "HELD DOWN"]
    seq.labels(cam, s.a + 60, lines, [W("all", s.a) - 4, W("well", s.a) - 4, W("holds", s.a) - 4], hide=s.b, cut=True, x=-0.50, y=0.40, size=0.068, small=1.0, depth=3.0,
               col=col, name="seven", follow=True, **sky_label())     # over the floodlit tower

    # ---- shot 54: wide from the land side (the set's own HOTFIRE view): the rocket fires and does not move, the
    #      steam cloud rolls out over the sea, lit from inside; a slow push
    s = s54
    T = (0.0, -40.0, 48.0)
    cam = seq.shot_cam(scene, s, pose(T, -62.0, 336.0, -44.0, lens=28), pose(T, -61.0, 312.0, -44.0), clip=PAD_CLIP)
    lines = ["A DRESS REHEARSAL", "WITH REAL FIRE"]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.a + 30, lines, [W("dress", s.a) - 3, W("with", s.a) - 3], hide=s.b, cut=True, x=0.50, y=0.385, size=0.068, small=1.0, near=0.90,
               col=col, name="rehearsal", follow=True, **sky_label())


# ============================================================================= desk_prints: shot 55

BOARD = (-0.02, 1.455, 1.34, 0.50)       # the pin board on the wall: its middle (x, z), width, height
PRINT_W = 0.275                          # a print's width; its caption is PRINT_CAP tall letters on the bottom border
PRINT_CAP = 0.037
HEAD_SIZE = 0.046                        # the heading card's letters
SLIP_SIZE = 0.027                        # the three slips beside the third print


def pin_board(dp, w, h, name="board"):
    """A light felt pin board in an aluminum frame, empty (dp.evidence_board comes with its own prints). Built in
    the paper frame: hang it with on_wall(). p["top"] is the felt's surface."""
    p = dp.P(root=dp.emp(name))
    dp.slab(name + "_felt", w, h, 0.008, dp.mat("cork"), p.root)
    fr = 0.028
    for sy in (-1, 1):
        dp.slab(f"{name}_frame_h{sy}", w + 2 * fr, fr, 0.018, dp.mat("alu"), p.root, 0, sy * (h + fr) / 2, 0, bevel=0.002)
        dp.slab(f"{name}_frame_v{sy}", h, fr, 0.018, dp.mat("alu"), p.root, sy * (w + fr) / 2, 0, 0, bevel=0.002, turn=90)
    p["top"] = 0.008
    p["size"] = (w + 2 * fr, h + 2 * fr)
    return p


def pinned_print(dp, image, caption, w=0.27, foot=0.056, size=0.036, crop=(0.0, 0.0, 1.0, 1.0), pin="pin_red", name="print"):
    """A white-bordered photo print hanging from one pin (the root is at the pin, so turning the root swings it),
    its caption in large letters on a deep bottom border and a pen tick beside the caption (p["tick"], a curve:
    draw_on draws it). crop = (u0, v0, u1, v1) of the picture. (dp.photo_print's caption is too small to read in
    a wide shot.)"""
    border = 0.008
    p = dp.P(root=dp.emp(name))
    m = dp.mat_photo(image)
    iw = w - 2 * border
    ih = iw * 9.0 / 16.0
    h = ih + border + foot
    cy = 0.017 - h / 2                                      # the sheet's middle, below the pin
    p["print"] = dp.slab(name + "_sheet", w, h, 0.0003, dp.mat("photo_white"), p.root, 0.0, cy)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    f = bm.faces.new([bm.verts.new(v) for v in ((-iw / 2, -ih / 2, 0), (iw / 2, -ih / 2, 0), (iw / 2, ih / 2, 0), (-iw / 2, ih / 2, 0))])
    u0, v0, u1, v1 = crop
    for loop in f.loops:
        loop[uv].uv = (u0 + (u1 - u0) * (loop.vert.co.x / iw + 0.5), v0 + (v1 - v0) * (loop.vert.co.y / ih + 0.5))
    img = e2f._finish(name + "_image", bm, dp.COL, 0, 0.0, [m])
    dp.put(img, p.root, (0.0, cy + (foot - border) / 2, 0.0003 + dp.Z_PRINT))
    y_cap = cy - h / 2 + foot / 2
    t = dp.ink_text(name + "_caption", caption, size, p.root, -0.026, y_cap - 0.36 * size, 0.0003 + dp.Z_INK, dp.mat("ink"), font="bold")
    dp.fit_width(t, w - 0.090)
    p["caption"] = t
    p["tick"] = dp.tick_mark(name + "_tick", p.root, w / 2 - 0.036, y_cap + 0.002, 0.0003 + dp.Z_PEN, s=0.046, material=dp.mat("ink_green"))
    dp.pushpin(name + "_pin", p.root, 0.0, 0.0, 0.0003, color=pin, scale=1.7)
    p["size"] = (w, h)
    p["mid"] = cy
    return p


def scene_desk_prints(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, planner=False, calendar=False)          # the wall where the planner and the calendar hang is free for the board
    wy = D["wall_y"]
    s = S(55)
    bt = s.beats[0]
    head, *dates = s.text.split(" · ")
    assert (head, dates) == ("BEFORE EVERY FLIGHT", ["DEC 2024", "OCT 2025", "APR 2026"])
    notes = bt.text.split(" · ")
    assert notes == ["SIX WEEKS EARLIER", "SAME PAD", "WENT FINE"]
    bx, bz, bw, bh = BOARD
    board = pin_board(dp, bw, bh).on_wall(bx, bz, wy)
    zt = board["top"] + 0.0004

    # ---- three prints of earlier hotfires in a row, each hanging from its pin (stand-ins: the set's own HOTFIRE
    #      stills, cropped three ways, until the real renders exist)
    pics = [(desk.stand_in("pad2_hotfire", 0), (0.06, 0.22, 0.80, 0.96)), (desk.stand_in("pad2_hotfire", 1), (0.04, 0.10, 0.94, 1.0)), (desk.stand_in("pad2_hotfire", 0), (0.0, 0.0, 1.0, 1.0))]
    xs = (-0.47, -0.165, 0.14)
    y_pin = 0.105
    prints = []
    for i, ((path, crop), x, cap) in enumerate(zip(pics, xs, dates)):
        pr = pinned_print(dp, path, cap, w=PRINT_W, size=PRINT_CAP, crop=crop, pin=("pin_red", "pin_blue", "pin_red")[i], name=f"hotfire_{i}")
        pr.root.parent = board.root
        pr.root.location = (x, y_pin, zt)
        pr.root.rotation_euler = (0, 0, rad((-1.2, 0.8, -0.6)[i]))
        prints.append(pr)
        f = W("done", s.a) - 6 + 11 * i                    # the ticks draw themselves on, left to right
        draw_on(pr["tick"], f, f + 8)
    # the heading card comes down the board from above
    hc = dp.paper_slip(head, size=HEAD_SIZE, pad=0.017, name="heading")
    hw, hh = hc["size"]
    for sx in (-1, 1):
        dp.pushpin(f"heading_pin_{sx}", hc.root, sx * (hw / 2 - 0.014), hh / 2 - 0.013, dp.T_CARD, color="pin_blue", scale=1.3)
    hc.root.parent = board.root
    hc.root.location = (xs[1], bh / 2 - 0.062, zt)
    hc.root.rotation_euler = (0, 0, rad(0.5))
    f = W("before", s.a) - 14
    seq.slide(hc.root, f, f + 18, (0.0, 0.55, 0.0))

    # ---- the beat: the third print is tapped (it swings on its pin and settles); three slips slide in beside it
    third = prints[2].root
    r0 = third.rotation_euler.z
    seq.keys(third, "rotation_euler", [(bt.f, r0), (bt.f + 4, r0 - rad(5.0)), (bt.f + 11, r0 + rad(3.2)), (bt.f + 19, r0 - rad(1.8)), (bt.f + 28, r0 + rad(0.8)), (bt.f + 38, r0)], index=2)
    x_left = xs[2] + PRINT_W / 2 + 0.030
    ph = prints[2]["size"][1]
    for i, (body, word) in enumerate(zip(notes, ("six", "same", "went"))):
        sl = dp.paper_slip(body, size=SLIP_SIZE, pad=0.013, name=f"note_{i}")
        w, h = sl["size"]
        dp.pushpin(f"note_pin_{i}", sl.root, -w / 2 + 0.012, h / 2 - 0.010, dp.T_CARD, scale=1.2)
        sl.root.parent = board.root
        sl.root.location = (x_left + w / 2, y_pin - 0.030 - 0.068 * i, zt)
        sl.root.rotation_euler = (0, 0, rad((0.7, -0.6, 0.5)[i]))
        f = W(word, bt.f) - 8
        seq.slide(sl.root, f, f + 18, (0.80, 0.0, 0.0))

    # ---- the camera: the whole row, a slow push; at the beat it moves over to the third print and its slips
    cz = bz - 0.035
    cam = seq.Cam(scene, "cam_55", lens=50, fstop=4.0, clip=(0.03, 60.0)).cut(s.a)
    cam.path([
        (s.a, pose((bx - 0.14, wy, cz + 0.035), 88.0, 1.36, 0.0, lens=50, fstop=4.0)),
        (bt.f, pose((bx - 0.11, wy, cz + 0.035), 89.0, 1.25, 0.0, lens=50, fstop=4.0)),
        (bt.f + 46, pose((bx + 0.31, wy, cz - 0.012), 87.0, 0.98, 0.0, lens=50, fstop=4.0)),
        (s.last, pose((bx + 0.32, wy, cz - 0.015), 86.0, 0.93, 0.0, lens=50, fstop=4.0)),
    ])


# ============================================================================= table_glass: shot 56

GLASS_W = 0.35                           # watts of the small light on the engines
GLASS = dict(look=(0.0, 0.0, 0.044), dist=0.078, up=22.0, r=0.045)       # the magnifying glass: what it looks at, how far off, from how many degrees above, its radius


def scene_table_glass(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp_head=(-0.52, -0.30, 0.42), lamp_aim=(0.0, -0.22, 0.02), lamp_power=20.0, key=26.0, key_from=(-1.6, -2.0, 1.7), key_aim=(0, 0, 0.4),
                    rim=2.0, rim_aim=(0, 0.05, 0.5), back=("jars", "cup", "chest", "books", "rolls"))       # as table.state_bolted(), without its bolts and tag;
                                                           # the back row without the set's own magnifier: this shot has its own, over the engines
    col = t["col"]
    s = S(56)
    tm.big_rocket(col, (0.0, 0.0, 0.0), 0.9, None, plinth=False)
    # the magnifying glass on its arm, held over the engines: the camera ends up looking through it
    lk = Vector(GLASS["look"])
    d = Vector((0.0, -math.cos(rad(GLASS["up"])), math.sin(rad(GLASS["up"]))))
    head = lk + d * GLASS["dist"]
    tm.magnifier(col, (0.235, -0.215, 0.0), tuple(head), tuple(lk), r=GLASS["r"])
    tm.spot("glass_light", (0.13, -0.17, 0.030), tuple(lk), GLASS_W, angle=34, blend=0.7, color=(1.0, 0.92, 0.80), col=col, radius=0.01)     # so the engines read through the glass
    lines = ["FIND THE", "PROBLEM ON", "THE GROUND"]        # three short lines: the letters come out a third larger on the same tag
    assert " ".join(lines) == s.text
    f = W("Find", s.a) - 8
    at = (-0.124, -0.075, 0.0)
    stand_tag(tm, col, "\n".join(lines), at, 0.072, 0.120, 0.072, f, -0.60, lamp=1.3, angle=22, yaw=5.0, name="tag_find")
    # the camera: the whole model first, then down and in, onto the glass's own axis
    mid = lk + d * (GLASS["dist"] * 0.5)
    eye = lk + d * 0.56
    cam = seq.Cam(scene, "cam_56", lens=40, fstop=2.8, clip=(0.03, 60.0)).cut(s.a)
    cam.path([
        (s.a, pose((0.0, 0.0, 0.40), 97.0, 2.05, 0.10, lens=40, fstop=2.8)),
        (W("Find", s.a) - 4, pose((-0.026, mid.y, mid.z + 0.004), 92.5, 0.60, 0.235, lens=50, fstop=4.0)),
        (s.last, pose((-0.030, mid.y, mid.z), 90.0, mid.y - eye.y, eye.z - mid.z, lens=50, fstop=4.0)),
    ])


# ============================================================================= table_stands: shot 57

DESERT_AT, COAST_AT = (-0.66, 0.0, 0.0), (0.58, 0.0, 0.0)       # the two models on the table
HOP = (W("stand", S(57).a) + 2, 46, 0.115)                      # the TEST STAND label: the frame it lifts off, frames in the air, how high it flies


def scene_table_stands(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp_base=(-0.05, 0.50), lamp_head=(0.36, 0.14, 0.58), lamp_aim=(0.66, 0.0, 0.0), lamp_power=14.0, fill=0.9, rim=0.8, rim_aim=(0.70, 0, 0.02), soft=0.5,
                    back=("jars", "cup", "rolls", "offcuts"))          # as table.state_coast(wide_light=True), the lamp moved along with the model
    col = t["col"]
    s = S(57)
    b1, b2 = s.beats
    assert (s.text, b1.text, b2.text) == ("WHAT IS THE TEST STAND THIS TIME?", "THE LAUNCH PAD", "THE ONLY ONE")
    # the desert stand as chapter 4 left it (scorched), without its painted sky: the card is wider than the room
    # the two models leave; its low sun still rakes it from the left
    desert = tm.desert_diorama(col, DESERT_AT, scorched=True, backdrop=False, name="desert")
    sx, sy, sz = desert["stand_xyz"]
    tm.spot("dusk_sun", (sx - 1.05, sy - 0.30, 0.34), (sx, sy, 0.08), 42.0, angle=30, blend=0.6, color=(1.0, 0.52, 0.24), col=col, radius=0.03)
    e2f.area_light("dusk_sky", (sx + 0.1, sy - 0.5, 0.9), (sx, sy, 0.05), (1.0, 0.7), 1.6, (0.55, 0.62, 1.0), col)
    coast = tm.coast_model(col, COAST_AT, pad="lit", lamp=True)
    px, py, pz = coast["pad_xyz"]

    # ---- the paper label TEST STAND (the storyboard's prop) stands in front of the desert stand; it lifts off,
    #      crosses the table and comes down in front of the launch pad
    p0 = Vector((sx + 0.005, sy - 0.135, sz + 0.001))
    lx, ly = px - 0.118, py - 0.030
    p1 = Vector((lx, ly, tm._coast_height(lx - COAST_AT[0], ly - COAST_AT[1]) + 0.0005))
    tent = tm.tent_label(col, "TEST STAND", tuple(p0), w=0.125, h=0.044, yaw=3.0, name="tent")
    root = tent["root"]
    bpy.context.view_layer.update()
    tag_lamp(tm, col, root, tuple(p0 + Vector((0, 0, 0.022))), 0.3, 20)      # the room is bright now: a touch of warmth, no more (white card)
    f0, air, up = HOP
    f1 = f0 + air
    lift = Vector((0, 0, up))
    seq.keys(root, "location", [(f0, tuple(p0)), (f0 + 9, tuple(p0 + lift + Vector((0.03, -0.02, 0)))), (f1 - 9, tuple(p1 + lift + Vector((-0.03, -0.02, 0)))), (f1, tuple(p1))])
    seq.keys(root, "rotation_euler", [(f0, (0, 0, rad(3.0))), (f0 + 9, (0, rad(7.0), rad(1.0))), (f1 - 9, (0, rad(-6.0), rad(-3.0))), (f1, (0, 0, rad(-4.0)))])

    # ---- the tags: the question beside the desert stand; the two answers beside the launch pad
    q = stand_tag(tm, col, "WHAT IS THE\nTEST STAND\nTHIS TIME?", (sx - 0.225, sy + 0.01, sz), 0.122, 0.170, 0.098, W("notice", s.a) - 4, -0.60, lamp=1.5, angle=24, yaw=4.0, name="tag_what")
    stand_tag(tm, col, b1.text, (px + 0.128, py - 0.005, pz - 0.002), 0.100, 0.170, 0.046, b1.f - 2, 0.60, lamp=1.3, angle=22, yaw=-4.0, name="tag_pad")
    stand_tag(tm, col, b2.text, (px + 0.118, py - 0.045, pz - 0.004), 0.034, 0.150, 0.046, b2.f - 2, 0.60, lamp=1.3, angle=22, yaw=-4.0, name="tag_only")

    # ---- the camera goes with the label: from the desert stand across to the launch pad, then a slow push
    cam = seq.Cam(scene, "cam_57", lens=40, fstop=2.8, clip=(0.03, 60.0)).cut(s.a)
    cam.path([
        (s.a, pose((sx - 0.105, sy - 0.03, 0.098), 97.0, 0.63, 0.10, lens=40, fstop=2.8)),      # close enough for the question to read at 480 x 270
        (f0, pose((sx - 0.09, sy - 0.03, 0.096), 95.0, 0.59, 0.10, lens=40, fstop=2.8)),
        (f1 + 4, pose((px - 0.005, py - 0.01, 0.058), 91.0, 0.68, 0.20, lens=45, fstop=4.0)),
        (s.last, pose((px - 0.002, py - 0.01, 0.056), 88.5, 0.61, 0.185, lens=45, fstop=4.0)),
    ])


# ============================================================================= pad_nose: shots 58, 59, 62

HALL = (980.0, 520.0, 90.0, 60.0, 26.0)  # the processing building, where the set has it: middle (x, y), length, width, height
HALL_CUT = 4.5                           # ... the two walls toward the pad are cut down to this
HALL_LIGHT = (1.7e4, 22.0)               # ... watts of each of its four ceiling lights, and the glow of its lamp boxes
GLASS_AT = -10                           # shot 58: the nose starts to turn clear this many frames from the beat (it takes 26)
TAG_W = 0.52                             # shot 62: the gold tag's width, as a fraction of the frame height


def mat_shell(mat, tint=(0.88, 0.95, 1.0)):
    """Let a hull material turn into a thin clear shell: the Value node "glass" (0 = the paint, 1 = clear) mixes
    in a see-through skin that mirrors the sky at grazing angles."""
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.30})
    rim = nd.math("ADD", 0.06, nd.math("MULTIPLY", nd.math("POWER", lw.outputs["Facing"], 1.6), 0.80), clamp=True)
    tr = nd.new("ShaderNodeBsdfTransparent", inputs={"Color": (*tint, 1)})
    gl = nd.new("ShaderNodeBsdfPrincipled", inputs={"Base Color": (1, 1, 1, 1), "Metallic": 1.0, "Roughness": 0.07})
    shell = nd.new("ShaderNodeMixShader")
    nd.l.new(rim, shell.inputs[0])
    nd.l.new(tr.outputs[0], shell.inputs[1])
    nd.l.new(gl.outputs[0], shell.inputs[2])
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(value_node(nd, "glass", 0.0), mix.inputs[0])
    nd.l.new(src, mix.inputs[1])
    nd.l.new(shell.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def clear_nose(pad):
    """The nose cone as its own object with a material that can turn clear (key its Value "glass"), and what is
    under it: the top of the second stage closed by a deck, the payload adapter standing on it, and nothing else.
    Returns (the nose cone, its material)."""
    import pad as P
    col, M = pad["col"], pad["M"]
    fairing = seq.split_mesh(bpy.data.objects["stage2"], lambda c: c.x > 74.0, "fairing")
    for i in range(len(fairing.material_slots)):
        shell = mat_shell(seq.own_material(fairing, "shell", i)) if i == 0 else shell
    rk = pad["rocket"]
    P.vlathe("nose_deck", [(73.85, 0.0), (73.85, P.R - 0.06), (74.05, P.R - 0.06), (74.05, 0.0)], 64, col, [M["dark"]], parent=rk)
    P.vlathe("nose_adapter", [(74.05, 0.0), (74.05, 2.55), (74.30, 2.55), (76.35, 1.25), (76.55, 1.25), (76.55, 0.0)], 48, col, [M["steel"]], parent=rk)
    return fairing, shell


def processing_hall(pad):
    """The processing building with its roof cut away, in place of the set's closed box: the two walls toward the
    pad cut low, the roof kept only as a strip along the two far walls, bare trusses with lamps, and 48 satellites
    on stands in six rows of eight under warm light (generic: a foil box, two folded blue panels, a dish)."""
    import pad as P
    import pad_fx as FX
    col = pad["col"]
    skin = roof = None
    for n in ("processing", "processing_roof"):
        o = bpy.data.objects.get(n)
        if o is not None:
            o.hide_render = o.hide_viewport = True
            if o.data.materials:
                skin, roof = (o.data.materials[0], roof) if n == "processing" else (skin, o.data.materials[0])
    cx, cy, L, Wd, H = HALL
    skin = skin or P.mat_siding("hall5_skin", (0.52, 0.53, 0.52))
    roof = roof or skin
    liner = P.mat_siding("hall5_liner", (0.56, 0.57, 0.56), rib=5.0)
    floor = e2f.mat_plain("hall5_floor", (0.36, 0.38, 0.39), rough=0.32)
    steel = P.mat_steel("hall5_steel", (0.36, 0.39, 0.43), rough=0.5, metallic=0.3, rust=0.0)
    cut = e2f.mat_plain("hall5_cut", (0.62, 0.60, 0.56), rough=0.8)
    lamp, _ = e2f.mat_emission("hall5_lamp", (1.0, 0.80, 0.52), HALL_LIGHT[1])
    g = P.Geo()      # 0 skin, 1 liner, 2 floor, 3 steel, 4 cut face, 5 lamp, 6 roof
    x0, x1, y0, y1 = cx - L / 2, cx + L / 2, cy - Wd / 2, cy + Wd / 2
    g.box((cx, cy, 0.15), (L, Wd, 0.3), 2)
    for (c, size, h) in (((cx, y1, 0), (L, 0.5, 0), H), ((x1, cy, 0), (0.5, Wd, 0), H), ((cx, y0, 0), (L, 0.5, 0), HALL_CUT), ((x0, cy, 0), (0.5, Wd, 0), HALL_CUT)):
        along_x = size[0] > size[1]
        inward = (0.0, -0.45 if c[1] > cy else 0.45) if along_x else (-0.45 if c[0] > cx else 0.45, 0.0)
        g.box((c[0], c[1], h / 2), (size[0] + (0.5 if along_x else 0.0), size[1] + (0.0 if along_x else 0.5), h), 0)
        g.box((c[0] + inward[0], c[1] + inward[1], h / 2), (size[0] - (0.9 if along_x else 0.1), size[1] - (0.1 if along_x else 0.9), h - 0.02), 1)
        if h < H:                                          # the cut face on top of a low wall
            g.box((c[0] + inward[0] / 2, c[1] + inward[1] / 2, h + 0.06), (size[0] + (0.5 if along_x else 0.5), size[1] + (0.5 if along_x else 0.5), 0.12), 4)
    for (c, size) in (((cx, y1 - 5.0, H + 0.6), (L + 1.0, 10.0, 1.2)), ((x1 - 5.0, cy - 5.0, H + 0.6), (10.0, Wd - 10.0, 1.2))):       # what is left of the roof
        g.box(c, size, 6)
    for (c, size) in (((cx, y1 - 10.0, H + 0.6), (L + 1.0, 0.16, 1.24)), ((x1 - 10.0, cy - 5.0, H + 0.6), (0.16, Wd - 10.0, 1.24))):   # its cut edge
        g.box(c, size, 4)
    stations = [x0 + 7.5 + 15.0 * i for i in range(6)]
    for x in stations:
        FX.truss(g, x, y0 + 0.6, y1 - 0.6, H - 1.0, 2.8, 3, 10)
        for y in (y0 + 0.9, y1 - 0.9):
            g.beam((x, y, 0.0), (x, y, H - 1.0), 0.7, 3)
        for y in (cy - 21.0, cy - 7.0, cy + 7.0, cy + 21.0):
            g.box((x, y, H - 4.35), (1.7, 1.7, 0.34), 5)
            g.beam((x, y, H - 4.2), (x, y, H - 3.8), 0.12, 3)
    g.finish("hall5", col, [skin, liner, floor, steel, cut, lamp, roof])
    # the satellites
    white = e2f.mat_plain("sat5_white", (0.72, 0.73, 0.74), rough=0.45)
    foil = e2f.mat_plain("sat5_foil", (0.80, 0.56, 0.16), rough=0.34, metallic=0.9)
    panel = e2f.mat_plain("sat5_panel", (0.012, 0.022, 0.085), rough=0.25, metallic=0.3)
    s = P.Geo()      # 0 white, 1 foil, 2 panel, 3 steel
    n = 0
    for j in range(6):
        for i in range(8):
            x, y = cx - 33.25 + 9.5 * i, cy - 21.0 + 8.4 * j
            s.box((x, y, 0.62), (3.4, 3.4, 0.24), 0)
            for dx in (-1.4, 1.4):
                for dy in (-1.4, 1.4):
                    s.beam((x + dx, y + dy, 0.3), (x + dx, y + dy, 0.62), 0.22, 3)
            s.box((x, y, 2.3), (2.2, 2.0, 3.1), 1)
            for dy in (-1.12, 1.12):
                s.box((x, y + dy, 2.35), (2.3, 0.10, 2.9), 2)
            s.tube((x, y, 3.85), (x, y, 4.45), 0.22, 0, 16, r2=0.95)
            s.tube((x, y, 4.2), (x, y, 4.8), 0.05, 3, 6)
            n += 1
    assert n == 48
    s.finish("satellites", col, [white, foil, panel, steel], smooth=True)
    for k, (dx, dy) in enumerate(((-22.0, -14.0), (22.0, -14.0), (-22.0, 14.0), (22.0, 14.0))):
        e2f.area_light(f"hall5_light_{k}", (cx + dx, cy + dy, H - 4.8), (cx + dx, cy + dy, 0.0), (38.0, 24.0), HALL_LIGHT[0], (1.0, 0.80, 0.56), col)


def gold_tag(col, lines, w=0.30, cord=0.50, name="gold_tag"):
    """A gold paper tag on a cord, for hanging in front of the camera: the root is the knot at the top of the cord
    and the tag hangs below it in the root's XY plane, its words facing +Z. Returns (root, (width, height, cord))."""
    paper = e2f.mat_plain(name + "_paper", (0.86, 0.60, 0.13), rough=0.40, metallic=0.45)
    ink = e2f.mat_plain(name + "_ink", (0.020, 0.013, 0.006), rough=0.7)
    twine = e2f.mat_plain(name + "_cord", (0.16, 0.11, 0.06), rough=0.9)
    root = e2f.empty(name, (0, 0, 0), col)
    size = (w - 0.044) / (0.63 * max(len(ln) for ln in lines))
    pitch = size * 1.34
    top, foot = 0.062, 0.030
    h = top + pitch * (len(lines) - 1) + 0.72 * size + foot
    parts = [e2f.box(name + "_card", (w, h, 0.003), (0, -cord - h / 2, 0), col, paper, bevel=0.0008),
             e2f.box(name + "_string", (0.006, cord + 0.60 - 0.026, 0.004), (0, (0.60 - cord + 0.026) / 2, 0), col, twine, bevel=0),
             e2f.lathe(name + "_eyelet", [(0.0, 0.007), (0.0, 0.014), (0.0022, 0.014), (0.0022, 0.007)], 24, col, [twine])]
    parts[2].location = (0, -cord - 0.026, 0.0015)
    parts[2].rotation_euler = (0, -math.pi / 2, 0)                 # the lathe's axis (X) out of the card
    for i, body in enumerate(lines):
        t = e2f.text(f"{name}_line_{i}", body, size, (0, -cord - top - 0.72 * size - i * pitch, 0.0017), 0.0, col, ink, extrude=0.0005)
        t.rotation_euler = (0, 0, 0)
        parts.append(t)
    for o in parts:
        o.parent = root
    return root, (w, h, cord)


def scene_pad_nose(scene):
    import pad as P
    pad = pad_dusk(scene, te="back")
    col = pad["col"]
    s58, s59, s62 = S(58), S(59), S(62)
    lm = seq.label_mat(1.0)                               # shots 58 and 62: the words stand low on the right, over the dark ground
    lm59 = seq.label_mat(1.6)                             # (over the dusk sky they wash out at 480 x 270)
    fairing, shell = clear_nose(pad)
    b58 = s58.beats[0]
    seq.val_keys(shell, "glass", [(0, 0.0), (b58.f + GLASS_AT, 0.0), (b58.f + GLASS_AT + 26, 1.0)])
    processing_hall(pad)
    cx, cy = HALL[0], HALL[1]

    def from_side(deg, dist, z, off, pitch, d_look=100.0):
        """A pose from `dist` meters out on the bearing `deg` (seen from the rocket) at height z, looking past the
        rocket so that it stands `off` degrees left of the middle of the picture, `pitch` up or down."""
        c = Vector((dist * math.cos(rad(deg)), dist * math.sin(rad(deg)), z))
        b = rad(deg - 180.0 - off)
        return look(tuple(c), tuple(c + Vector((d_look * math.cos(b), d_look * math.sin(b), d_look * pitch))), lens=50)

    # ---- shot 58: the camera climbs the rocket from the south-west, the low sun behind it, and stops level with
    #      the nose cone, which turns clear: a bare adapter on the second stage, nothing on it
    s = s58
    cam = seq.Cam(scene, "cam_58", lens=50, clip=PAD_CLIP).cut(s.a)
    cam.path([
        (s.a, from_side(221.0, 104.0, 40.0, 5.0, -0.040)),     # looking a little down from the start: the horizon stays above the words
        (b58.f - 14, from_side(221.0, 100.0, 93.0, 5.0, -0.035)),
        (s.last, from_side(220.0, 90.0, 94.0, 5.0, -0.040)),
    ])
    lines = ["ONE DECISION", "DESERVES CREDIT"]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.a + 30, lines, [W("One", s.a) + 3, W("deserves", s.a) - 4], hide=b58.f - 4, x=0.61, y=-0.055, size=0.060, small=1.0, depth=4.0, col=col,
               name="credit", follow=True, edge=0.06, mat=lm)
    lines = ["THE 48 SATELLITES:", "NOT ON THE ROCKET"]
    assert " ".join(lines) == b58.text
    seq.labels(cam, s.last, lines, [b58.f + 4, W("not", b58.f) - 4], hide=s.b, cut=True, x=0.61, y=-0.055, size=0.058, small=1.0, depth=4.0, col=col,
               name="not_on", follow=True, edge=0.06, mat=lm)

    # ---- shot 59: the processing building, far from the pad, its roof cut away: six rows of eight satellites
    s = s59
    cam = seq.shot_cam(scene, s, pose((cx, cy, 6.0), 141.5, 126.0, 64.0, lens=32), pose((cx + 1.0, cy + 1.0, 6.0), 139.0, 108.0, 55.0), clip=PAD_CLIP)
    lines = ["STILL IN THEIR", "PROCESSING BUILDING"]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.a + 30, lines, [W("still", s.a) - 5, W("processing", s.a) - 6], hide=s.b, cut=True, x=-0.44, y=0.385, size=0.062, small=1.0, depth=4.0, col=col,
               name="building", follow=True, edge=0.06, mat=lm59)

    # ---- shot 62: the clear, empty nose again, the building small and lit in the distance behind it; a slow orbit
    #      and push. At the beat a gold paper tag drops in on its cord at the right and swings to rest.
    s = s62
    bt = s.beats[0]
    cam = seq.Cam(scene, "cam_62", lens=50, clip=PAD_CLIP).cut(s.a)
    cam.path([(s.a, from_side(217.6, 110.0, 95.0, 8.0, -0.040)), (s.last, from_side(219.1, 102.0, 95.6, 8.2, -0.040))])
    for idb in cam._ids():
        seq.set_linear(idb, {s.a})
    lines = ["THE CARGO", "STAYED OFF"]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.a + 30, lines, [W("kept", s.a) - 2, W("cargo", s.a) + 4], hide=s.b, cut=True, x=0.43, y=-0.065, size=0.062, small=1.0, depth=4.0, col=col,
               name="cargo", follow=True, edge=0.06, mat=lm)
    lines = ["THE BEST", "ENGINEERING", "DECISION", "IN THIS STORY"]
    assert " ".join(lines) == bt.text
    tag, (tw, th, cord) = gold_tag(col, lines)
    depth, x_tag = 1.25, 0.585
    fh = seq.attach(tag, cam, s.last, x=x_tag, y=0.0, depth=depth)
    k = TAG_W * fh / tw
    tag.scale = (k, k, k)
    y_rest = 0.41 * fh + cord * k
    f0 = bt.f - 4
    e2f.visible(tag, f0, None)
    seq.keys(tag, "location", [(f0, (x_tag * fh, y_rest + 0.95 * fh, -depth)), (f0 + 17, (x_tag * fh, y_rest, -depth))])
    seq.keys(tag, "rotation_euler", [(f0, rad(7.0)), (f0 + 15, rad(-4.0)), (f0 + 31, rad(2.4)), (f0 + 47, rad(-1.3)), (f0 + 63, rad(0.6)), (f0 + 80, 0.0)], index=2)
    li = P.point("tag_light", (0, 0, 0), 9.0, (1.0, 0.95, 0.86), 0.10, col, shadow=False)
    li.parent = cam.rig.cam
    li.location = (x_tag * fh - 0.10 * fh, 0.16 * fh, -depth + 0.62)


# ============================================================================= desk_old: shot 60

OLD = (0.290, 0.060, 0.0212)             # the older print: its width, the depth of its bottom border, the size of the words on it


def render_old_photo(path):
    """The picture on shot 60's older print, rendered here (run by `-- --photo <png>`): a generic launch pad of
    our own on a flat shore by day, no rocket, no markings, a column of dark smoke leaning downwind."""
    import pad as P
    import pad_fx as FX
    scene = e2f.reset(fps=30, frames=1, width=800, height=450)
    e2f.cycles(scene, samples=40, threshold=0.05)
    scene.cycles.transparent_max_bounces = 48
    col = e2f.collection("old_pad")
    P.sky(scene, 24, 120, 0.042, clouds=1.0, cover=0.30)
    ground = e2f.box("old_ground", (9000.0, 9000.0, 1.0), (0, 0, -0.5), col, e2f.mat_plain("old_sand", (0.30, 0.27, 0.20), rough=0.95), bevel=0)
    sea = e2f.box("old_sea", (9000.0, 4000.0, 1.0), (0, 2400.0, -0.35), col, e2f.mat_plain("old_sea", (0.02, 0.05, 0.08), rough=0.15), bevel=0)
    conc = e2f.mat_plain("old_concrete", (0.34, 0.33, 0.31), rough=0.8)
    steel = P.mat_steel("old_steel", (0.33, 0.34, 0.36), rough=0.55, metallic=0.3, rust=0.3)
    white = e2f.mat_plain("old_white", (0.62, 0.62, 0.60), rough=0.5)
    soot = e2f.mat_plain("old_soot", (0.015, 0.014, 0.013), rough=0.9)
    g = P.Geo()      # 0 concrete, 1 steel, 2 white, 3 soot
    g.box((0, 0, 0.3), (150.0, 130.0, 0.6), 0)
    g.box((0, 0, 3.0), (26.0, 26.0, 6.0), 0)               # the launch mount
    g.box((0, 0, 6.1), (20.0, 20.0, 0.3), 3)
    g.box((210.0, 0, 0.35), (300.0, 16.0, 0.1), 0)         # the road
    for k, (x, y) in enumerate(((-70.0, -55.0), (70.0, -55.0), (70.0, 55.0), (-70.0, 55.0))):       # four plain masts
        g.tube((x, y, 0.0), (x, y, 96.0), 1.5, 1, 8, r2=0.5)
        g.tube((x, y, 96.0), (x, y, 112.0), 0.15, 1, 6)
    for k in range(3):                                     # tanks and a low building
        g.ball((-120.0 - 26.0 * k, -40.0, 9.0), 9.0, 2, 16)
        g.tube((-120.0 - 26.0 * k, -40.0, 0.0), (-120.0 - 26.0 * k, -40.0, 4.0), 3.0, 1, 10)
    g.box((150.0, -70.0, 6.0), (46.0, 22.0, 12.0), 2)
    g.finish("old_pad", col, [conc, steel, white, soot], smooth=True)
    # the strongback, blackened, leaning away
    P.lattice("old_strongback", lambda z: [(13.0 + 0.16 * z + sx * 2.4, sy * 2.4, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 6.0, 62.0, 5.0, 0.5, col, soot)
    smoke = FX.mat_smoke("old_smoke", (0.030, 0.028, 0.027), alpha=0.95, soft=0.5, tear=0.04, thin=0.30)
    FX.smoke_plume("old_smoke", (0.0, 0.0, 4.0), 520.0, 11.0, 95.0, col, smoke, drift=(230.0, 60.0), seed=6, rings=110, segs=30)
    fire, _ = e2f.mat_emission("old_fire", (1.0, 0.42, 0.10), 9.0)
    FX.glow_ball("old_fire", (0.0, 0.0, 10.0), 9.0, FX.mat_glow("old_glow", (1.0, 0.45, 0.12), 6.0), col, squash=0.8)
    cam = seq.Cam(scene, "old_cam", lens=38, clip=(1.0, 40000.0)).cut(0)
    cam.key(0, look((520.0, -400.0, 14.0), (45.0, 0.0, 78.0), lens=50))
    scene.frame_set(0)
    scene.render.filepath = path
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)


def old_photo():
    """The older print's picture: rendered once by a second Blender and kept (PHOTO_VER names the file)."""
    path = os.path.join(PHOTO_DIR, f"old_pad_{PHOTO_VER}.png")
    if not os.path.exists(path):
        os.makedirs(PHOTO_DIR, exist_ok=True)
        subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--", "--photo", path], check=True, stdout=subprocess.DEVNULL)
    return path


def scene_desk_old(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(0.36, 0.16))
    z = D["top"]
    s = S(60)
    lines = ["A LESSON THE INDUSTRY", "PAID FOR"]
    assert " ".join(lines) == s.text
    tabs = 3
    FXY = (-0.020, 0.075)
    fo = dp.folder("", tabs=tabs, tab_labels=("",) * tabs, name="old_folder").at(FXY[0], FXY[1], z + 0.0004, turn=-4.0)
    # the older print (the picture is this file's own render: old_photo)
    w, foot, size = OLD
    pr = pinned_print(dp, old_photo(), "", w=w, foot=foot, size=size, name="old_print")
    for key in ("tick", "caption"):
        bpy.data.objects.remove(pr[key], do_unlink=True)
    for o in [c for c in pr.root.children_recursive if "_pin" in c.name]:
        bpy.data.objects.remove(o, do_unlink=True)
    h = pr["size"][1]
    y_cap = pr["mid"] - h / 2 + foot / 2
    for i, ln in enumerate(lines):
        t = dp.ink_text(f"old_line_{i}", ln, size, pr.root, 0.0, y_cap + (0.30 - i * 1.28) * size, 0.0003 + dp.Z_INK, dp.mat("ink"), font="bold", spacing=1.03)
        dp.fit_width(t, w - 0.026)
    # it comes out from under the folder's cover toward the reader and turns a little as it stops; the cover lifts
    zp = z + 0.0004 + fo["top"] - dp.T_CARD - 0.0006        # between the top section and the cover; it stays at this height (3 mm over the desk)
    end = (FXY[0] + 0.045, FXY[1] - 0.2275 - pr["mid"], zp)
    start = (FXY[0] + 0.004, FXY[1] + 0.012 - pr["mid"], zp)
    pr.root.rotation_euler = (0, 0, rad(-4.0))
    f0 = s.a - 8
    seq.keys(pr.root, "location", [(f0, start), (f0 + 20, (end[0] - 0.012, end[1] + 0.07, zp)), (f0 + 34, end)])
    seq.keys(pr.root, "rotation_euler", [(f0, rad(-4.0)), (f0 + 20, rad(-3.0)), (f0 + 36, rad(2.5))], index=2)
    seq.keys(fo["hinge"], "rotation_euler", [(f0 - 6, (0, 0, 0)), (f0 + 6, (0, -rad(8.0), 0)), (f0 + 30, (0, -rad(8.0), 0)), (f0 + 44, (0, 0, 0))])
    cy = end[1] + pr["mid"]
    p0 = pose((end[0] - 0.01, cy + 0.020, z), 90.5, 0.44, 0.59, lens=50, fstop=5.6)
    p1 = pose((end[0], cy - 0.047, z), 91.5, 0.36, 0.50, lens=50, fstop=5.6)         # the words on the print end above the caption band
    seq.shot_cam(scene, s, p0, p1, clip=(0.03, 60.0), shift=-0.045)


# ============================================================================= table_2016: shot 61

BOOM = (0.00020, 0.30, 1.6, 0.5)         # the flash on the model: the fireball's size (meters per millimeter of ch04's), its glow, watts of its light at the peak, the flash


def scene_table_2016(scene):
    import ch04                                            # its model_fireball (the test stand's explosion in chapter 4), here at a quarter of the size
    import engine_parts as ep
    import pad_fx as fx
    import table
    import table_models as tm
    coast = table.state_coast("lit", second="plain", wide_light=True)       # the coast with the second, plain pad along the shore
    col = bpy.data.collections["table"]
    scene.cycles.transparent_max_bounces = 96             # the fireball thins out as many see-through skins
    s = S(61)
    bt = s.beats[0]
    a_, b_, c_ = s.text.split(" · ")
    assert (a_, b_, c_, bt.text) == ("2016", "A PAD NEARBY", "BEFORE THE SAME KIND OF TEST", "THE CUSTOMER'S SATELLITE WAS ON TOP")
    qx, qy, qz = coast["second_xyz"]
    px, py, pz = coast["pad_xyz"]
    FLASH = W("exploded", s.a) + 3

    # ---- the flash: the fireball swallows the plain rocket and its satellite; when it thins out both are gone
    #      and the middle of the tile is black
    gone = [o for o in bpy.data.objects if ("_rocket" in o.name) and (o.matrix_world.translation - Vector((qx, qy, qz))).length < 0.04 and o.type == "MESH"]
    assert gone, "the second pad's rocket was not found"
    for o in gone:
        seq.cut_off(o, FLASH)
    soot = e2f.lathe("pad2_soot", [(0.0, 0.0), (0.0, 0.016), (0.0004, 0.015), (0.0004, 0.0)], 32, col, [e2f.mat_plain("pad2_soot", (0.008, 0.008, 0.008), rough=0.95)])
    soot.location = (qx, qy, qz + 0.0001)
    soot.rotation_euler = (0, -math.pi / 2, 0)
    e2f.visible(soot, FLASH - 2, None)
    ch04.model_fireball(col, fx, (qx, qy, qz + 0.002), BOOM[0], FLASH, glow=BOOM[1], flash=BOOM[3])
    boom = ep.point_light("boom_light", (qx, qy - 0.012, qz + 0.035), 0.0, (1.0, 0.60, 0.28), 0.008, col)
    F0, W_ = FLASH - 5, BOOM[2]
    seq.keys(boom.data, "energy", [(F0, 0.0), (F0 + 1, 0.08 * W_), (F0 + 2, 0.22 * W_), (F0 + 3, 0.42 * W_), (F0 + 4, 0.68 * W_), (FLASH, W_), (FLASH + 2, 0.90 * W_), (FLASH + 6, 0.50 * W_),
                                   (FLASH + 14, 0.16 * W_), (FLASH + 30, 0.03 * W_), (FLASH + 50, 0.0)])

    # ---- the tags: the year and the customer's satellite on the left of the pad, the other two on its right
    g = qz - 0.004
    stand_tag(tm, col, a_, (qx - 0.098, qy + 0.004, g), 0.068, 0.078, 0.040, W("2016", s.a) - 2, -0.60, lamp=1.2, angle=20, yaw=4.0, name="tag_2016")
    stand_tag(tm, col, b_, (qx + 0.104, qy + 0.004, g), 0.068, 0.130, 0.036, W("pad", s.a) - 6, 0.60, lamp=1.2, angle=22, yaw=-4.0, name="tag_nearby")
    stand_tag(tm, col, "BEFORE THE SAME\nKIND OF TEST", (qx + 0.106, qy - 0.036, g - 0.002), 0.017, 0.136, 0.046, W("before", s.a) - 4, 0.60, lamp=1.2, angle=22, yaw=-4.0, name="tag_before")
    stand_tag(tm, col, "THE CUSTOMER'S\nSATELLITE\nWAS ON TOP", (qx - 0.099, qy - 0.036, g - 0.002), 0.010, 0.118, 0.064, bt.f - 4, -0.60, lamp=1.3, angle=24, yaw=4.0, name="tag_customer")

    # ---- the camera: both pads on the shore, then along it and close in on the plain one for the flash; it eases
    #      back to make room for the tags, and drifts to the end
    tm.spot("pad2_lamp", (qx + 0.05, qy - 0.55, qz + 0.24), (qx, qy, qz + 0.012), 0.2, angle=7, blend=0.8, color=(1.0, 0.95, 0.86), col=col, radius=0.01)     # the plain rocket is 24 mm tall: its own small light (low: the room is bright, the model is white)
    cam = seq.Cam(scene, "cam_61", lens=50, fstop=4.0, clip=(0.03, 60.0)).cut(s.a)
    T0 = (qx - 0.012, qy - 0.008, qz + 0.036)             # high enough to keep the 2016 tag whole
    T = (qx, qy - 0.012, qz + 0.030)
    cam.path([
        (s.a, pose(((qx + px) / 2 - 0.05, qy, 0.03), 95.0, 0.78, 0.32, lens=50, fstop=4.0)),
        (W("rocket", s.a) - 8, pose(T0, 93.0, 0.40, 0.122, lens=50, fstop=5.6)),
        (FLASH + 12, pose(T0, 92.4, 0.385, 0.118, lens=50, fstop=5.6)),
        (W("before", s.a) - 12, pose(T, 91.2, 0.485, 0.145, lens=50, fstop=5.6)),
        (s.last, pose(T, 90.0, 0.455, 0.135, lens=50, fstop=5.6)),
    ])


# ============================================================================= black: shot 63 (2D in Remotion)


def scene_black(scene):
    """The like-and-subscribe card is drawn in Remotion: these frames are plain black, so the folder has every frame."""
    e2f.world(scene, (0, 0, 0), 0.0)
    scene.cycles.samples = 1
    seq.shot_cam(scene, S(63), pose((0, 0, 0), 90.0, 5.0, 0.0, lens=35))


SCENES = [
    seq.Scene("pad_raise", (50, 51, 52), scene_pad_raise, "PAD"),
    seq.Scene("pad_fire", (53, 54), scene_pad_fire, "PAD"),
    seq.Scene("desk_prints", (55,), scene_desk_prints, "DESK"),
    seq.Scene("table_glass", (56,), scene_table_glass, "TABLE"),
    seq.Scene("table_stands", (57,), scene_table_stands, "TABLE"),
    seq.Scene("pad_nose", (58, 59, 62), scene_pad_nose, "PAD"),
    seq.Scene("desk_old", (60,), scene_desk_old, "DESK"),
    seq.Scene("table_2016", (61,), scene_table_2016, "TABLE"),
    seq.Scene("black", (63,), scene_black, "BLACK"),
]

if __name__ == "__main__":
    _argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--photo" in _argv:
        render_old_photo(os.path.abspath(_argv[_argv.index("--photo") + 1]))
    else:
        seq.main(CH, SCENES)
