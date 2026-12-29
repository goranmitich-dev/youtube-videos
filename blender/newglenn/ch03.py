"""New Glenn (video 18), chapter 3 "Cleared to fly again": shots 26-30, video frames 3539-4258 (720 frames).

Frames here are chapter-local (0 = video frame 3539; see seq.py). Four scenes, one .blend each:
  desk_folder   DESK, the file slides under the lamp and opens      shot 26
  eng_bay       ENGINE, the engine-bay cutaway on the bench         shot 27 (showpiece: leak, frost, the engine stops)
  desk_check    DESK, the checklist, then the calendar and letter   shots 28, 29
  pad_rollout   PAD DAY, the rocket rolls out of the hangar         shot 30 (showpiece: one crane move down to the roadside)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/ch03.py -- --list
  bash blender/newglenn/previs.sh ch03 --stills        # half-size stills at every shot's key frames
  bash blender/newglenn/previs.sh ch03 --jobs 2        # build all, render all at previs quality, encode ch03.mp4
  bash blender/newglenn/previs.sh ch03 --shot 27       # rebuild that shot's scene and render the shot again

On-screen words are the storyboard's `text` fields, word for word; " · " in a text starts a new line. On the DESK they
are printed on the paper props; in the ENGINE room and on the PAD they are 3D letters that ride with the camera, and
the beat texts of shot 30 are on two paper props (a calendar leaf on a cord, a clipboard on a stake by the road).
"""
import math
import os
import random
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

CH = seq.chapter(3)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers (candidates for seq.py)


def look(cam_at, target, lens=None, fstop=None):
    """A pose from where the camera stands and what it looks at (seq.pose takes orbit numbers)."""
    dx, dy = cam_at[0] - target[0], cam_at[1] - target[1]
    return pose(target, math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam_at[2] - target[2], lens=lens, fstop=fstop)


def draw_on(obj, a, b):
    """A pen line (a curve with a bevel: dp.tube, dp.tick_mark, dp.ring_mark) draws itself from its first point to
    its last in frames a..b; it is hidden before a."""
    obj.hide_render = obj.hide_viewport = False
    e2f.visible(obj, a, None)
    seq.keys(obj.data, "bevel_factor_end", [(a, 0.0), (b, 1.0)])


def wipe_on(objs, a, b, suffix, soft=0.004):
    """Ink that appears from left to right in frames a..b (a stamp pressed on, a line printed): the objects get one
    shared copy of their material with a reveal wipe along their own X. They must share an origin."""
    bpy.context.view_layer.update()
    xs = [v[0] + o.location.x for o in objs for v in o.bound_box]
    mat = seq.add_reveal(seq.own_material(objs[0], suffix), "OBJECT", soft=soft)
    for o in objs[1:]:
        o.data.materials[0] = mat
    x0, x1 = min(xs) - 2 * soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)
    return mat


def mat_puff(name, color=(0.90, 0.93, 0.97), glow=0.35, power=2.2):
    """Soft white puffs of cold vapor (as engine_parts.mat_vapor, without its noise): opaque in the middle, gone at
    the edges. Each puff's own object color alpha fades it (key obj.color); the Value node "density" thins them all."""
    import engine_parts as ep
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
    a = nd.math("MULTIPLY", a, ep._value(nd, "density", 1.0), clamp=True)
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


def leak_puffs(col, parent, mat, at, a, b, rnd, every=1.0, name="leak"):
    """Vapor blowing out of a point `at` (in the parent's coordinates) from frame a to b: small puffs that shoot out
    toward -Y, slow down, sink, swell and fade. Returns the puffs."""
    me = puff_mesh(name + "_puff")
    me.materials.append(mat)
    out = []
    f = float(a)
    i = 0
    while f < b:
        f0 = int(round(f))
        life = rnd.randint(28, 46)
        p = e2f.link(bpy.data.objects.new(f"{name}_{i}", me), col)
        p.parent = parent
        p.visible_shadow = False
        p.rotation_euler = (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28))
        e2f.visible(p, f0, min(b, f0 + life), children=False)
        p0 = Vector(at) + Vector((rnd.uniform(-0.012, 0.012), 0.0, rnd.uniform(-0.010, 0.012)))
        d = Vector((rnd.uniform(-0.13, 0.14), -rnd.uniform(0.10, 0.20), -rnd.uniform(0.02, 0.11)))
        seq.keys(p, "location", [(f0, tuple(p0)), (f0 + life * 0.28, tuple(p0 + Vector((d.x * 0.45, d.y * 0.62, d.z * 0.15)))), (f0 + life, tuple(p0 + d))])
        r0, r1 = rnd.uniform(0.006, 0.009), rnd.uniform(0.034, 0.058)
        seq.keys(p, "scale", [(f0, (r0, r0, r0)), (f0 + life * 0.28, (r1 * 0.5, r1 * 0.5, r1 * 0.5)), (f0 + life, (r1 * 1.15, r1, r1 * 0.85))])
        top = rnd.uniform(0.50, 0.90)
        seq.keys(p, "color", [(f0, (1, 1, 1, 0.0)), (f0 + 4, (1, 1, 1, top)), (f0 + life * 0.45, (1, 1, 1, top * 0.55)), (f0 + life, (1, 1, 1, 0.0))])
        out.append(p)
        f += every * rnd.uniform(0.7, 1.3)
        i += 1
    return out


def swivel(obj, a, stop, b, rnd, pitch=3.4, yaw=2.2, period=46.0, brake=9):
    """A gimbaled nozzle steering: it noses up and down (about Y) and side to side (about Z) from frame a, slows over
    `brake` frames and is stuck from frame `stop` on, wherever it was. Keyed every 2 frames."""
    w = 2 * math.pi / period
    ph, f = rnd.uniform(0, 6.28), a
    while f <= b + 1:
        rate = 1.0 if f < stop - brake else max(0.0, (stop - f) / brake)
        e2f.key(obj, "rotation_euler", f, rad(pitch) * math.sin(ph), 1)
        e2f.key(obj, "rotation_euler", f, rad(yaw) * math.sin(0.63 * ph + 1.1), 2)
        ph += 2 * w * rate
        f += 2


# ============================================================================= desk_folder: shot 26

LAMP_26 = 4.0          # the desk lamp's watts (the set's default is 0.8): a warm pool where the file lands


def scene_desk_folder(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.34, 0.13), lamp=LAMP_26)
    z = D["top"]
    s = S(26)
    head, word = s.text.split(" · ")
    assert (head, word) == ("THE APRIL FAILURE", "INVESTIGATED")
    tabs = 3
    fo = dp.folder(head, tabs=tabs, tab_labels=("",) * tabs, name="file").at(-0.105, -0.115, z + 0.0004, turn=-2)
    # the top page inside: the heading, typed lines, and room for the stamp
    pw, ph = 0.272, 0.212
    page = dp.emp("file_page", fo.root, (0.0, -0.003, dp.T_CARD + 0.0004 + 0.0007 * (tabs - 1) + 0.00045), (0, 0, rad(0.7)))
    dp.slab("file_page_sheet", pw, ph, dp.T_SHEET, dp.mat("paper"), page)
    zt = dp.T_SHEET
    x0, x1 = -pw / 2 + 0.018, pw / 2 - 0.018
    y = ph / 2 - 0.020
    hs = 0.033                                             # letters that read at 480 x 270
    t = dp.ink_text("file_page_heading", head, hs, page, x0, y - hs * 0.72, zt + dp.Z_INK, align="LEFT")
    dp.fit_width(t, x1 - x0)
    y -= hs * 0.72 + 0.010
    ink = dp.Ink().rect(x0, y, x1, y + 0.0010)
    sy = -0.034                                            # the stamp's middle
    dp._body_lines(ink, x0, x1, y - 0.012, -ph / 2 + 0.014, 0.0106, 0.0040, random.Random(26), skip=[(sy + 0.040, sy - 0.040)])
    ink.build("file_page_print", dp.mat("ink_gray"), page, zt + dp.Z_PRINT)
    st = dp.stamp(word, page, 0.002, sy, zt + dp.Z_PEN, size=0.0315, turn=-5.0)
    # it slides in from the right, the cover swings open to the left (under the lamp), the stamp comes down
    f_in, f_open, f_flat = s.a + 12, s.a + 14, s.a + 40          # it is already coming in at the cut
    seq.slide(fo.root, s.a - 12, f_in, (0.62, 0.02, 0.0))
    seq.keys(fo["hinge"], "rotation_euler", [(f_open, (0, 0, 0)), (f_flat, (0, -rad(178.6), 0))])
    wipe_on(list(st.children), W("April", s.a) + 1, W("failure", s.a) + 2, "file")
    seq.shot_cam(scene, s, pose((-0.100, -0.100, z), 96, 0.49, 0.66, lens=50, fstop=5.6), pose((-0.104, -0.106, z), 91, 0.40, 0.565), clip=(0.03, 60.0), shift=-0.05)


# ============================================================================= eng_bay: shot 27


def scene_eng_bay(scene):
    import engine as eng
    import engine_parts as ep
    col = e2f.collection("engine_set")
    M = eng.materials()
    eng.build_room(col, M, old_engines=True, chain_glow=None)          # the room as in the set's PROPS state
    eng.light_room(col, "PROPS")
    ep.build_bench(col, M, eng.BENCH)
    eng.build_stand(col, M)
    eng.build_engine(col, M)
    bt = Vector((eng.BENCH[0], eng.BENCH[1], eng.BENCH_TOP))
    e2f.area_light("bench_key", (bt.x + 1.9, bt.y - 2.6, 2.7), (bt.x, bt.y, bt.z + 0.4), (1.6, 1.6), 130, (1.0, 0.95, 0.88), col)
    bay = ep.build_bay(col, M, tuple(bt), frost=0.0, leak=False, flame=True)
    root, BM = bay["root"], bay["mats"]
    bz = root.location.z                                   # the bay's axis
    s = S(27)
    beat = s.beats[0]
    rnd = random.Random(27)

    # ---- the small engine steers (nozzle, its stiffening ring and the flame turn together about the chamber)
    nozzle, flame = bay["engine"], bay["flame"]
    plume = ep.mat_flame("bay_plume", (0.26, 0.46, 1.0), 1.5, length=1.5, face_pow=2.0)       # a thin blue vacuum plume ...
    hot = ep.mat_flame("bay_plume_core", (0.70, 0.82, 1.0), 4.5, length=1.10, face_pow=1.5)   # ... with a brighter core
    flame.data.materials[0] = plume
    core = e2f.lathe("bay_flame_core", [(0, 0), (0, 0.015), (0.50, 0.080), (0.80, 0.066), (1.10, 0)], 32, col, [hot])
    core.parent = flame
    for o in (flame, core):
        o.visible_shadow = False
    ring = seq.split_mesh(bpy.data.objects["bay_steel"], lambda c: abs(c.x - 0.30) < 0.03 and 0.12 < math.hypot(c.y, c.z) < 0.19, "bay_nozzle_ring")
    bpy.context.view_layer.update()
    for o in (flame, ring):
        seq.reparent(o, nozzle)
    # the gimbal actuator stays on the nozzle's ring: it turns about its foot to follow the point it holds
    foot, eye = Vector((0.10, -0.24, -0.25)), Vector((0.27, -0.10, -0.095))        # its two ends (see build_bay)

    def on_actuator(c):
        t = (c - foot).dot(eye - foot) / (eye - foot).length_squared
        return -0.2 < t < 1.2 and (c - (foot + (eye - foot) * t)).length < 0.04

    act = e2f.empty("bay_actuator", tuple(foot), col)
    act.parent = root
    act.rotation_euler = (eye - foot).to_track_quat("Y", "Z").to_euler()
    hold = e2f.empty("bay_actuator_eye", tuple(eye), col)
    hold.parent = nozzle
    bpy.context.view_layer.update()
    for n in ("bay_bright", "bay_boxgray"):
        seq.reparent(seq.split_mesh(bpy.data.objects[n], on_actuator, n + "_actuator"), act)
    track = act.constraints.new("DAMPED_TRACK")
    track.target, track.track_axis = hold, "TRACK_Y"
    f_stop = beat.f + 4                                    # "an engine | lost thrust"
    swivel(nozzle, s.a, f_stop, s.last, rnd)
    f_out0, f_out1 = W("lost", beat.f) - 4, W("thrust", beat.f) + 10
    low = 0.60
    pts = [(f, rnd.uniform(0.90, 1.10)) for f in range(s.a, f_out0, 3)] + [(f_out0, 1.0), (f_out1, low)] + [(f, low * rnd.uniform(0.75, 1.2)) for f in range(f_out1 + 3, s.b, 3)]
    for m in (plume, hot):
        seq.val_keys(m, "power", pts)
    seq.keys(flame, "scale", [(f_out0, (1, 1, 1)), (f_out1, (0.72, 0.78, 0.78))])       # the nozzle's lip is 0.62 along it: a short, dim flame is left
    seq.val_keys(M["scr_plot"], "power", [(s.a, 0.25)])    # the monitor behind the bench outshines the words

    # ---- the leak: vapor blows out of the cold pipe's joint, across the thin line beside it and over the sill
    f_leak = W("leak", s.a) - 4
    joint = (-0.18, -0.05 - 0.052, -0.305)                 # the camera-side face of the flanged joint (see build_bay)
    vapor = mat_puff("leak_vapor")
    leak_puffs(col, root, vapor, joint, f_leak, s.b, rnd)
    seq.val_keys(vapor, "density", [(f_leak, 1.0), (f_out0, 1.0), (s.last, 0.8)])
    # ---- frost: patches spread on the cold pipe; on the hydraulic line it creeps both ways from the leak until the
    #      whole line is white
    f_frost0, f_frost1 = W("super-cold", s.a) - 2, W("line", s.a) + 10
    seq.val_keys(BM["cold"], "frost", [(s.a, 0.10), (f_leak, 0.10), (f_frost1, 0.44)])
    seq.val_keys(BM["hyd"], "frost", [(s.a, 0.0), (f_frost0, 0.0), (f_frost1, 0.88)], linear=True)

    # ---- the camera: ONE move. In on the joint and the line, a slow drift while the frost creeps, then back and
    #      along to the nozzle for the beat.
    cam = seq.Cam(scene, "cam_27", lens=50, fstop=8.0, clip=(0.02, 200.0)).cut(s.a)
    cam.path([
        (s.a, pose((bt.x + 0.06, bt.y, bz - 0.04), 104, 3.05, 0.85, lens=50, fstop=8.0)),
        (f_leak - 2, pose((bt.x - 0.13, bt.y - 0.10, bz - 0.235), 101, 1.27, 0.40, lens=50, fstop=8.0)),
        (f_frost1 + 2, pose((bt.x - 0.17, bt.y - 0.10, bz - 0.245), 94, 1.15, 0.35, lens=50, fstop=8.0)),
        (f_stop + 2, pose((bt.x + 0.50, bt.y, bz - 0.02), 84, 2.60, 0.40, lens=50, fstop=5.6)),
        (s.last, pose((bt.x + 0.54, bt.y, bz - 0.02), 80, 2.40, 0.36, lens=50, fstop=5.6)),
    ])
    L = dict(col=col, follow=True, edge=0.06, mat=seq.label_mat(1.1))
    lines = ["AS THE FAA DESCRIBED IT:", "A SUPER-COLD LEAK", "FROZE A HYDRAULIC LINE"]
    assert " ".join(lines) == s.text
    seq.labels(cam, f_leak + 30, lines, [W("described", s.a) - 6, f_leak, W("froze", s.a) - 2], hide=W("stage", s.a) + 9, x=0.0, y=0.40, size=0.058, small=1.30,
               near=0.24, name="cause", **L)
    seq.labels(cam, s.last - 4, beat.text, beat.f + 2, hide=s.b, cut=True, x=0.10, y=0.37, size=0.085, near=0.22, name="lost", **L)


# ============================================================================= desk_check: shots 28, 29


def letter(dp, date, heading, stamp_text, name="letter"):
    """A letter: the date in large type at the top left, the heading (a list of lines), typed lines, a signature and
    (p["stamp"]) a stamp across the lower half."""
    w, h = dp.LETTER
    p = dp.P(root=dp.emp(name))
    p["sheet"] = dp.slab(name, w, h, dp.T_SHEET, dp.mat("paper"), p.root)
    m = 0.024
    x0, x1 = -w / 2 + m, w / 2 - m
    zt = dp.T_SHEET
    rnd = random.Random(29)
    y = h / 2 - 0.024
    ds = 0.0275                                            # the date, large: it is on-screen text
    p["date"] = dp.ink_text(name + "_date", date, ds, p.root, x0, y - ds * 0.72, zt + dp.Z_INK, align="LEFT")
    ink = dp.Ink().rect(x1 - 0.050, y - 0.006, x1, y).rect(x1 - 0.034, y - 0.0145, x1, y - 0.0105)       # a plain letterhead
    y -= ds * 0.72 + 0.013
    size = 0.0205
    for i, ln in enumerate(heading):
        t = dp.ink_text(f"{name}_heading_{i}", ln, size, p.root, x0, y - size * 0.72, zt + dp.Z_INK, align="LEFT")
        dp.fit_width(t, x1 - x0)
        y -= size * 1.28
    y -= 0.002
    ink.rect(x0, y, x1, y + 0.0008)
    sy = -0.050                                            # the stamp's middle
    dp._body_lines(ink, x0, x1, y - 0.012, -h / 2 + 0.050, 0.0106, 0.0040, rnd, skip=[(sy + 0.034, sy - 0.034)])
    ys = -h / 2 + 0.034
    ink.rect(x0, ys, x0 + 0.095, ys + 0.0007)
    pts = [(x0 + 0.006 + 0.0075 * k, ys + 0.004 + (0.007 if k % 2 else 0.0) + rnd.uniform(-0.002, 0.002), 0.0) for k in range(11)]
    sig = dp.tube(name + "_signature", pts, 0.00045, dp.mat("ink_blue"), p.root)
    sig.location = (0, 0, zt + dp.Z_PEN)
    ink.build(name + "_print", dp.mat("ink_gray"), p.root, zt + dp.Z_PRINT)
    p["stamp"] = dp.stamp(stamp_text, p.root, 0.016, sy, zt + dp.Z_PEN, size=0.0300)
    return p


def scene_desk_check(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=dict(month="MAY", year=2026, pins=(22,), rings=(22,)), dressing="back", mug_at=(0.035, 0.085))
    z = D["top"]

    # ---- shot 28: the checklist slides in; its nine boxes are ticked one after another
    s = S(28)
    cl = dp.checklist(s.text, n=9, ticked=()).at(-0.120, -0.115, z + 0.0004, turn=1.5)
    k = 1.3                                                # the heading in letters that read at 480 x 270 (it grows from its left end)
    cl["heading"].scale = tuple(v * k for v in cl["heading"].scale)
    seq.slide(cl.root, s.a - 14, s.a + 10, (-0.50, -0.03, 0.0))         # it is already coming in at the cut
    f0 = W("nine", s.a) - 6
    step = (s.last - 9 - f0) / 8.0
    for i, tick in enumerate(cl["ticks"]):
        f = int(round(f0 + i * step))
        draw_on(tick, f, f + 4)
    # the camera starts close on the heading and the first boxes and pulls back down the page with the ticks
    seq.shot_cam(scene, s, pose((-0.122, -0.056, z), 94, 0.225, 0.300, lens=50, fstop=8.0), pose((-0.120, -0.114, z), 89, 0.385, 0.505), clip=(0.03, 60.0), shift=-0.045)

    # ---- shot 29: the calendar (May, the 22nd ringed as it is said), then down to the letter; the stamp comes on
    s = S(29)
    day, rest = s.text.split(" · ")
    assert (day, rest) == ("MAY 22", "THE FAA ACCEPTED THE REPORT")
    cal = D["calendar"]
    draw_on(cal["rings"][22], W("22", s.a) - 3, W("22", s.a) + 8)
    lt = letter(dp, day, ["THE FAA ACCEPTED", "THE REPORT"], "ACCEPTED").at(0.445, -0.105, z + 0.0004, turn=-2.5)
    seq.only([lt.root], s.a, s.b)
    f_stamp = W("accepted", s.a)
    wipe_on(list(lt["stamp"].children), f_stamp - 3, f_stamp + 6, "letter")
    cx, cz = desk.CAL_AT
    f_go, f_on = W("it", s.a) - 8, W("FAA", s.a) + 4
    cam = seq.Cam(scene, "cam_29", lens=50, fstop=5.6, clip=(0.03, 60.0), shift=-0.04).cut(s.a)
    cam.path([
        (s.a, pose((cx - 0.030, desk.WALL_Y, cz - 0.020), 80, 1.38, 0.03, lens=50, fstop=5.6)),
        (f_go, pose((cx - 0.032, desk.WALL_Y, cz - 0.026), 82, 1.32, 0.03, lens=50, fstop=5.6)),
        (f_on, pose((0.445, -0.104, z), 88, 0.440, 0.615, lens=50, fstop=5.6)),
        (s.last, pose((0.445, -0.106, z), 91, 0.385, 0.545, lens=50, fstop=5.6)),
    ])


# ============================================================================= pad_rollout: shot 30

Z_PRINT, Z_INK = 0.0012, 0.0020       # the pad's coordinates run to hundreds of meters: paper layers need more room than on the desk


def calendar_leaf(dp, lines, w=0.30, cord=0.70, name="cal_tag"):
    """A leaf off a day calendar on a cord: a red band with two punched holes, then the lines (the last one large).
    The root is the knot at the top of the cord; the leaf hangs below it in the root's XY plane, facing +Z."""
    root = dp.emp(name)
    sizes = [0.046] * (len(lines) - 1) + [0.070]
    band, gap = 0.036, 0.019
    h = band + 0.024 + sum(0.72 * sz for sz in sizes) + gap * (len(lines) - 1) + 0.024
    leaf = dp.emp(name + "_leaf", root, (0, -cord - h / 2, 0))
    t_card = 0.002
    dp.slab(name + "_card", w, h, t_card, dp.mat("card"), leaf, z=-t_card)
    dp.Ink().rect(-w / 2, h / 2 - band, w / 2, h / 2).build(name + "_band", dp.mat("ink_red"), leaf, Z_PRINT)
    dp.Ink().disc(-w * 0.27, h / 2 - band / 2, 0.0085).disc(w * 0.27, h / 2 - band / 2, 0.0085).build(name + "_holes", dp.mat("black"), leaf, Z_INK)
    y = h / 2 - band - 0.024
    for i, (ln, sz) in enumerate(zip(lines, sizes)):
        t = dp.ink_text(f"{name}_line_{i}", ln, sz, leaf, 0, y - 0.72 * sz, Z_INK, spacing=1.03)
        t.data.extrude = 0.0005
        dp.fit_width(t, w - 0.030)
        y -= 0.72 * sz + gap
    dp.tube(name + "_cord", [(0, 0.5, -0.001), (0, -cord - 0.004, -0.001)], 0.0032, dp.mat("twine"), root, smooth=False)
    dp.Ink().circle(0, -cord + 0.004, 0.011, 0.0035, n=20).build(name + "_loop", dp.mat("twine"), root, Z_PRINT)
    return root, (w, h, cord)


def roadside_clipboard(dp, heading, boxes=5, name="roadclip"):
    """A clipboard with a checklist: the heading in large type and `boxes` boxes, every one ticked but the last.
    Built in the paper frame (X right, Y up the page, Z out of it), origin in the middle of the board's back."""
    p = dp.P(root=dp.emp(name))
    bw, bh, bt = 0.236, 0.335, 0.004
    dp.plate(name + "_board", dp.rounded(bw, bh, 0.008), bt, dp.mat("hardboard"), p.root)
    w, h, ts = 0.212, 0.278, 0.001
    sheet = dp.emp(name + "_page", p.root, (0, -0.016, bt + 0.001))
    dp.slab(name + "_sheet", w, h, ts, dp.mat("paper"), sheet)
    zt = ts
    x0, x1 = -w / 2 + 0.020, w / 2 - 0.018
    y = h / 2 - 0.030
    size = 0.042
    for i, ln in enumerate(heading):
        t = dp.ink_text(f"{name}_heading_{i}", ln, size, sheet, x0, y - 0.72 * size, zt + Z_INK, align="LEFT")
        t.data.extrude = 0.0005
        dp.fit_width(t, x1 - x0)
        y -= size * 1.16
    y -= 0.004
    rnd = random.Random(30)
    ink, frames = dp.Ink().rect(x0, y, x1, y + 0.0012), dp.Ink()
    pitch = (y - (-h / 2 + 0.014)) / boxes
    b = min(0.017, pitch * 0.62)
    p["ticks"] = []
    for i in range(boxes):
        cy = y - pitch * (i + 0.56)
        frames.frame(x0, cy - b / 2, x0 + b, cy + b / 2, 0.0013)
        ink.words(x0 + b + 0.010, x1, cy - 0.0028, 0.0056, rnd, short=rnd.random() < 0.35)
        if i < boxes - 1:
            p["ticks"].append(dp.tick_mark(f"{name}_tick_{i}", sheet, x0 + b * 0.55, cy + b * 0.1, zt + Z_INK, s=b * 1.45))
    ink.build(name + "_print", dp.mat("ink_gray"), sheet, zt + Z_PRINT)
    frames.build(name + "_boxes", dp.mat("ink"), sheet, zt + Z_PRINT)
    zc = bt + 0.001 + ts + 0.001                           # the spring clip
    dp.slab(name + "_clip_plate", 0.105, 0.030, 0.002, dp.mat("steel"), p.root, 0, bh / 2 - 0.022, zc, bevel=0.0005)
    bar = e2f.lathe(name + "_clip_bar", [(-0.05, 0.0), (-0.05, 0.006), (0.05, 0.006), (0.05, 0.0)], 20, dp.COL, [dp.mat("steel")])
    dp.put(bar, p.root, (0, bh / 2 - 0.011, zc + 0.0075))
    p["size"] = (bw, bh)
    return p


def scene_pad_rollout(scene):
    import desk_props as dp
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0                        # as pad_states.build()
    scene.cycles.transparent_max_bounces = 24
    pad = P.build_pad("DAY", te="rollout")                 # the ROLLOUT state: the rocket lying on the transporter-erector
    col = pad["col"]
    FX.dressing(pad, night=False)
    P.light_state(scene, "DAY", pad)
    FX.haze(col, 0.00007, (0.75, 0.84, 1.0))
    FX.bloom(scene)
    dp.reset_materials()
    dp.use_collection(col)
    s = S(30)
    b_tag, b_clip = s.beats[0], s.beats[1]

    # ---- the transporter-erector rolls toward the pad (-X) at walking pace: at the cut the rocket's nose is still
    #      inside the hangar door (x = 470), at the end it is well clear
    car = pad["te_carriage"]
    X0, X1 = 372.0, 352.0
    seq.keys(car, "location", [(s.a, (X0, 0, 0)), (s.last, (X1, 0, 0))], linear=True)

    # ---- the camera: ONE crane move over the road's shoulder (clear of the scrub and the road lamps), from 9 m up
    #      down to the roadside as the rocket comes on; as it settles, still backing away, the clipboard on its stake
    #      comes into the picture from the right
    cam = seq.Cam(scene, "cam_30", lens=35, clip=(0.3, 40000.0)).cut(s.a)
    f_low, f_down = s.a + 96, b_clip.f - 3            # the clipboard starts to show as the beat is spoken
    A = look((341.0, 15.4, 9.0), (X0 + 20.0, 0.0, 14.0), lens=35)
    M_ = look((336.0, 15.5, 2.5), (X1 + 26.0, 0.0, 11.0), lens=35)
    B = look((331.92, 15.5, 1.48), (X1 + 19.0, 0.0, 10.8), lens=35)
    C = look((331.75, 15.5, 1.42), (X1 + 18.0, 0.0, 11.2), lens=35)
    cam.path([(s.a, A), (f_low, M_), (f_down, B), (s.last, C)])

    # ---- "GOING BACK TO WORK": letters riding with the camera, over the hangar's wall and dark doorway (the sky is
    #      all bright cloud), under the corner where the calendar leaf will hang
    lines = ["GOING BACK", "TO WORK"]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.a + 60, lines, W("going", s.a) - 4, hide=b_tag.f + 44, x=-0.655, y=-0.005, size=0.086, small=1.0, gap=1.1, depth=3.0, col=col, name="back_to_work",
               follow=True, edge=0.06, mat=seq.label_mat(1.0))

    # ---- beat 1: a calendar leaf drops in on its cord and hangs in the top left corner, swinging to rest
    assert b_tag.text == "LAUNCH: AS EARLY AS JUNE 4"
    tag, (tw, th, cord) = calendar_leaf(dp, ["LAUNCH:", "AS EARLY AS", "JUNE 4"])
    depth = 1.25
    fh = seq.attach(tag, cam, s.last, x=-0.610, y=0.0, depth=depth)
    k = 0.40 * fh / tw                                      # the leaf is 0.40 of the frame height wide
    tag.scale = (k, k, k)
    y_rest = (0.415 * fh + cord * k)                        # the leaf's top edge at y = +0.415
    x_tag = tag.location.x
    f0 = b_tag.f - 5
    seq.keys(tag, "location", [(f0, (x_tag, y_rest + 0.62 * fh, -depth)), (f0 + 17, (x_tag, y_rest, -depth))])
    e2f.visible(tag, f0, None)
    seq.keys(tag, "rotation_euler", [(f0, (0, 0, rad(6))), (f0 + 15, (0, 0, rad(-3.4))), (f0 + 31, (0, 0, rad(2.0))), (f0 + 47, (0, 0, rad(-1.1))),
                                     (f0 + 63, (0, 0, rad(0.5))), (f0 + 80, (0, 0, 0))])
    lamp = P.point("tag_light", (0, 0, 0), TAG_W, (1.0, 0.97, 0.92), 0.10, col, shadow=False)    # the leaf faces away from the sun
    lamp.parent = cam.rig.cam
    lamp.location = (x_tag + 0.25 * fh, 0.10 * fh, -depth + 0.60)

    # ---- beat 2: the clipboard on a stake at the roadside, where the camera comes down
    assert b_clip.text == "ONE STEP LEFT"
    clip = roadside_clipboard(dp, ["ONE STEP", "LEFT"])
    at, fh, m = cam.point(s.last, 0.585, 0.045, 1.02)
    eye = m.translation
    to_cam = Vector((eye.x - at.x, eye.y - at.y, 0.0)).normalized()
    up = Vector((0, 0, 1))
    right = up.cross(to_cam)
    rot = Matrix((right, up, to_cam)).transposed() @ Matrix.Rotation(rad(-5.0), 3, "X")
    clip.root.location = at
    clip.root.rotation_euler = rot.to_euler()
    wood = e2f.mat_plain("stake_wood", (0.36, 0.26, 0.15), rough=0.85)
    stake = e2f.box("roadclip_stake", (0.045, 0.028, at.z), tuple(at - to_cam * 0.024 + Vector((0, 0, -at.z / 2))), col, wood, bevel=0.002)    # behind the board, up to its middle
    stake.rotation_euler = (0, 0, math.atan2(right.y, right.x))
    P.spot("clip_light", tuple(at + to_cam * 0.95 + right * 0.40 + up * 0.35), tuple(at), CLIP_W, angle=42, blend=0.8, color=(1.0, 0.97, 0.92), col=col, radius=0.06)


TAG_W, CLIP_W = 10.0, 12.0             # watts of the two small lamps that light the paper props' shaded faces

# ============================================================================= the scenes

SCENES = [
    seq.Scene("desk_folder", (26,), scene_desk_folder, "DESK"),
    seq.Scene("eng_bay", (27,), scene_eng_bay, "ENGINE"),
    seq.Scene("desk_check", (28, 29), scene_desk_check, "DESK"),
    seq.Scene("pad_rollout", (30,), scene_pad_rollout, "PAD"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
