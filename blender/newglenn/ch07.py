"""New Glenn (video 18), chapter 7 "One pad: what was gone, what survived": shots 81-92, video frames 11437-13137.

Frames here are chapter-local (0 = video frame 11437; see seq.py). Six scenes, one .blend each:
  pad_gone     PAD, AFTER: the smoke thins; what was lost, as glowing outlines   shots 81 (showpiece), 82, 83 (showpiece:
               the outline of the transporter-erector carries an outline rocket in, lifts it and fades away)
  pad_left     PAD, AFTER: what still stands                                    shots 84 (sunrise over the tank farm), 85 (the
               tag on the tank railing), 86 (water tower to support tower) and 92 (straight down on the burnt pad)
  pad_hangar   PAD, AFTER: the hangar with its roof cut away                     shot 87
  table_stock  TABLE: the inventory (rockets, engines, a factory, customers)     shot 88
  table_coast  TABLE: the coast model with the burnt pad                         shots 89, 90
  eng_chain    ENGINE: the chain with one glowing link; a bolt in tweezers       shot 91

List the scenes and their frame ranges, build one scene, or run everything (desktop, Git Bash, repo root):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/ch07.py -- --list
  "$B" -b --factory-startup -P blender/newglenn/ch07.py -- out/newglenn/previs/ch07_blend --scene pad_gone
  bash blender/newglenn/previs.sh ch07                 # build all, render all at previs quality, encode ch07.mp4
  bash blender/newglenn/previs.sh ch07 --shot 83       # rebuild that shot's scene and render the shot again
  bash blender/newglenn/previs.sh ch07 --stills        # half-size stills at every shot's key frames

On-screen words are the storyboard's `text` fields, word for word; " · " in a text starts a new line or the next label.
The two quotes of shot 85 are printed on the paper tag itself; every other text is 3D letters (seq.labels). The check
marks of shot 88 and the cross of shot 89 are strokes that draw themselves on after the words (mark_after).

The sets are built as their own files build them (pad_states.build("AFTER"), table.state_coast("burnt"), the engine
room's PROPS state); nothing in the set files was changed. What this chapter adds is in this file: the moving outline
of the transporter-erector (outline_erector), keyable fade and rise handles on the outline materials (ghost_handles),
the smoke's thinning, and the small props (railing_tag, engine_model, factory_model, bolt_in_tweezers).
"""
import math
import os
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

CH = seq.chapter(7)
S = CH.shot
W = CH.W
rad = math.radians
PAD_CLIP = (0.3, 40000.0)
GHOST = (0.45, 0.85, 1.0)              # the outlines' color, as pad_fx.ghosts()
Z_PRINT, Z_INK = 0.0012, 0.0020        # printed rules and letters above the paper, at the pad's scale (as ch03)


# ----------------------------------------------------------------------------- helpers (candidates for seq.py)


def look(cam_at, target, lens=None, fstop=None):
    """A pose from where the camera stands and what it looks at (seq.pose takes orbit numbers). As ch03."""
    dx, dy = cam_at[0] - target[0], cam_at[1] - target[1]
    return pose(target, math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam_at[2] - target[2], lens=lens, fstop=fstop)


def draw_on(obj, a, b):
    """A line (a curve with a bevel) draws itself from its first point to its last in frames a..b; hidden before a. As ch03."""
    obj.hide_render = obj.hide_viewport = False
    e2f.visible(obj, a, None)
    seq.keys(obj.data, "bevel_factor_end", [(a, 0.0), (b, 1.0)])


def wipe_on(objs, a, b, suffix, soft=0.004):
    """Ink that appears from left to right in frames a..b: the objects get one shared copy of their material with a
    reveal wipe along their own X. They must share an origin. As ch03."""
    bpy.context.view_layer.update()
    xs = [v[0] + o.location.x for o in objs for v in o.bound_box]
    mat = seq.add_reveal(seq.own_material(objs[0], suffix), "OBJECT", soft=soft)
    for o in objs[1:]:
        o.data.materials[0] = mat
    x0, x1 = min(xs) - 2 * soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)
    return mat


def _fac_const(mat):
    """The number a pad_fx surface's opacity is multiplied by at the end (mat_smoke). As ch04."""
    out = next(n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    mix = out.inputs["Surface"].links[0].from_node
    return mix.inputs[0].links[0].from_node.inputs[1]


def ghost_handles(mat, soft=5.0):
    """Give a pad_fx outline material (mat_ghost, mat_ghost_wire) two Value nodes to key: "fade" (1 = as built,
    0 = gone) and "rise" (the outline shows only below this world height, over `soft` meters; it starts far above
    everything, so nothing changes until it is keyed). Copies of the material get their own nodes."""
    import engine_parts as ep
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    mix = out.inputs["Surface"].links[0].from_node
    fac = mix.inputs[0]
    base = fac.links[0].from_socket if fac.links else fac.default_value
    geo = nd.new("ShaderNodeNewGeometry")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(geo.outputs["Position"], sep.inputs[0])
    below = nd.math("DIVIDE", nd.math("SUBTRACT", ep._value(nd, "rise", 1.0e6), sep.outputs["Z"]), soft, clamp=True)
    a = nd.math("MULTIPLY", nd.math("MULTIPLY", base, ep._value(nd, "fade", 1.0)), below)
    nd.l.new(a, fac)
    return mat


def vkeys(mats, name, pts, linear=False):
    """Key the same Value node on several materials."""
    for m in mats:
        seq.val_keys(m, name, pts, linear=linear)


def emission_strength(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]


def solid(name, verts, faces, col, mat, parent=None, bevel=0.0):
    """A small mesh from points and faces (the faces may wind either way)."""
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    o = e2f._finish(name, bm, col, 30, bevel, [mat])
    if parent is not None:
        o.parent = parent
    return o


def ride_focus(cam, labs, a, b, near=0.03, name="label_dolly"):
    """Letters that ride with a camera (seq.labels(..., follow=True)) keep their distance from the lens; when the
    camera moves toward or away from its target with a wide aperture, they drift out of focus. This keeps them just
    in front of the focus through frames a..b: they hang on an empty at the lens that is scaled, frame by frame, with
    the camera's distance to its target (a scale about the lens changes their depth, not their place or size in the
    picture). Give all the labels of one seq.labels() call."""
    camo = cam.rig.cam
    dolly = e2f.empty(name, (0, 0, 0), labs[0].users_collection[0])
    dolly.parent = camo
    d0 = -labs[0].location.z
    for t in labs:
        t.parent = dolly
    for f in range(a, b + 1):
        m, _ = cam.view(f)
        k = (cam.rig.pivot.matrix_world.translation - m.translation).length * (1 - near) / d0
        e2f.key(dolly, "scale", f, (k, k, k))
    seq.set_linear(dolly, None, "scale")
    return dolly


def no_mirror(objs):
    """Letters standing over a glossy model (the coast model's sea, the varnished table) are not mirrored in it."""
    for o in objs:
        for c in [o] + list(o.children_recursive):
            c.visible_glossy = False


def mark_mat(kind):
    """The check mark's green and the cross's red. The model table's room is bright and its walls are light, so
    the marks are deep, barely glowing colors that stand on the light wall (a bright glow washed out to pastel)."""
    name = "mark_" + kind
    color = (0.010, 0.24, 0.045) if kind == "tick" else (0.62, 0.025, 0.015)
    return bpy.data.materials.get(name) or e2f.mat_plain(name, color, rough=0.5, emission=0.2 if kind == "tick" else 0.35)


TABLE_INK = (0.006, 0.006, 0.008)      # the letters' color over the model table's light room (ch10's HALL_INK recipe)


def ink_mat():
    """Near-black letters for labels that stand over the bright room of the model table (white letters do not
    read on its light wall and white sideboard)."""
    return bpy.data.materials.get("label_ink") or e2f.mat_plain("label_ink", TABLE_INK, rough=0.9)


def stroke(name, pts, r, mat, parent, col):
    """A round line through 3D points, in its parent's coordinates (a curve: draw_on() draws it)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2], 1.0)
    cu.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, cu), col)
    o.parent = parent
    return o


def mark_after(lab, kind, frame, col, hide=None, dur=7):
    """The storyboard's check mark ("tick") or cross ("cross") after a label's words (a text object from seq.labels):
    a stroke in the letters' own plane that draws itself on from `frame`. It rides with the label; `hide` = the frame
    it is cut off on (the label's own keys were made before the mark existed)."""
    bpy.context.view_layer.update()
    size = lab.data.size
    x1 = max(v[0] for v in lab.bound_box)
    c = 0.72 * size                                   # the capitals' height
    x0 = x1 + 0.42 * size
    z = lab.data.extrude
    r = 0.095 * size
    if kind == "tick":
        strokes = [[(x0, 0.45 * c, z), (x0 + 0.32 * c, 0.03 * c, z), (x0 + 0.98 * c, 1.04 * c, z)]]
    else:
        strokes = [[(x0, c, z), (x0 + 0.88 * c, 0.0, z)], [(x0 + 0.88 * c, c, z), (x0, 0.0, z)]]
    out = []
    for i, pts in enumerate(strokes):
        o = stroke(f"{lab.name}_{kind}{i}", pts, r, mark_mat(kind), lab, col)
        a = frame + i * (dur - 2)
        draw_on(o, a, a + dur - (2 if len(strokes) > 1 else 0))
        if hide is not None:
            seq.cut_off(o, hide)
        out.append(o)
    return out


# ----------------------------------------------------------------------------- the pad, the morning after


def after_pad(scene, hangar_roof=True):
    """The AFTER state as pad_states.build() makes it, without its outlines (this chapter brings its own, and only
    where the storyboard has them). Returns the pad dict."""
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24
    pad = P.build_pad("AFTER", te="upright", rocket=False, lightning=False, erector=False, hangar_roof=hangar_roof)
    FX.dressing(pad, night=False)
    P.light_state(scene, "AFTER", pad)
    FX.haze(pad["col"], 0.00011, (0.80, 0.84, 0.95))
    FX.after_smoke(pad)
    FX.bloom(scene)
    return pad


def smoke_parts():
    column = bpy.data.objects["smoke_column"]
    wisps = [bpy.data.objects["smoke_wisp_a"], bpy.data.objects["smoke_wisp_b"]]
    return column, wisps, column.data.materials[0], wisps[0].data.materials[0]


def smoke_climb(a, b):
    """The smoke's torn texture climbs steadily through frames a..b (the meshes stand still)."""
    column, wisps, smat, wmat = smoke_parts()
    for m, rate in ((smat, 0.40), (wmat, 0.28)):          # meters a frame
        mp = next(n for n in m.node_tree.nodes if n.type == "MAPPING")
        seq.socket_keys(mp.inputs["Location"], [(a, (0.0, 0.0, 0.0)), (b, (0.0, 0.0, -0.45 * rate * (b - a)))], linear=True)


def smoke_sway(pts, seed=5):
    """The column leans and billows a little: it blends toward a second column of the same build (as ch04's)."""
    import numpy as np
    import pad_fx as FX
    column, _, smat, _ = smoke_parts()
    column.shape_key_add(name="Basis")
    o = FX.smoke_plume("smoke_sway_src", (2, -4, 3), 560.0, 3.5, 44.0, column.users_collection[0], smat, drift=(120.0, -60.0), seed=seed)
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    kb = column.shape_key_add(name="sway")
    kb.data.foreach_set("co", co)
    me = o.data
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    for f, v in pts:
        kb.value = v
        kb.keyframe_insert("value", frame=f)


def padlab():
    """Label settings on the pad: letters riding with the camera, bright, with a dark rim (the sky is bright)."""
    return dict(follow=True, depth=3.0, edge=0.06, mat=seq.label_mat(1.0))


def skylab(bright=2.0, rim=0.12):
    """Label settings for words that stand over the pale morning sky (shots 81, 82, 83, 86): as padlab(), but the
    letters are thin plates (no fat sides when they sit far off the lens axis), they glow brighter than the sky,
    and the dark rim is twice as wide, so it reads as a dark outline at 480 x 270. Use with SKY_BIG for a shot's
    first line and SKY_SMALL for the lines after it."""
    return dict(follow=True, depth=3.0, edge=rim, thick=0.03, mat=seq.label_mat(bright))


def round_rim(labs, n=16):
    """seq.labels(edge=...) makes the dark rim by pushing the letter outlines outward, and with a rim as wide as
    skylab()'s that leaves a thin spike hanging under the middle of every M. Draw the rim instead as n flat copies
    of the letters standing on a small circle of the rim's width: the same outline with rounded corners and no
    spikes. Give it the objects seq.labels() returned; it returns them."""
    for t in labs:
        for r in [c for c in t.children if c.name.endswith("_edge")]:
            width = r.data.offset
            if width <= 0.0:
                continue
            r.data.offset = 0.0
            base = Vector(r.location)
            for k in range(n):
                c = r if k == 0 else r.copy()          # the copies share the letters and the show/hide keys
                if k:
                    for coll in r.users_collection:
                        coll.objects.link(c)
                a = 2.0 * math.pi * k / n
                c.location = base + Vector((width * math.cos(a), width * math.sin(a), 0.0))
    return labs


SKY_BIG, SKY_SMALL = 0.066, 0.058      # letter heights (fractions of the frame height) that go with skylab()
SKY_GAP = 1.42                         # line pitch for seq.labels(gap=...): 0.088 of the frame height


def telescope(name, col, mat, stages=4, r0=0.80, r1=0.42):
    """A telescoping cylinder one unit long along +Y, `stages` tubes each thinner than the last with a collar at its
    end. A Stretch To constraint pulls it out to its target: every stage grows with it."""
    import pad as P
    g = P.Geo()
    for i in range(stages):
        r = r0 + (r1 - r0) * i / (stages - 1)
        y0, y1 = i / stages, (i + 1) / stages
        g.tube((0, y0, 0), (0, y1, 0), r, 0, 16, caps=False)
        g.tube((0, y1 - 0.014, 0), (0, y1, 0), r + 0.11, 0, 16, caps=False)
    return g.finish(name, col, [mat], smooth=True, recalc=False, shadow=False)


def outline_erector(col, M, wire, body, ram):
    """The lost transporter-erector as a moving outline, in the style of pad_fx.ghosts() and to the set's own
    measures (pad.build_pad): a wheeled carriage, the strongback arm on its hinge with the cradles, an outline rocket
    lying in them, and the two cylinders, which stretch from their feet on the carriage to the arm as it turns.
    Returns dict(carriage, arm, rocket, rams): move `carriage` along X, turn `arm` about Y (90 deg = lying, 0 = upright)."""
    import pad as P
    import pad_fx as FX
    HINGE, DECK_Z, R = P.HINGE, P.DECK_Z, P.R
    car = e2f.empty("replay_carriage", (0, 0, 0), col)
    arm = e2f.empty("replay_arm", tuple(HINGE), col)
    arm.parent = car
    top = DECK_Z + 0.4
    g = P.Geo()
    for sy in (-1, 1):
        g.beam((10, sy * 5.0, top), (94, sy * 5.0, top), 0.5)
        g.beam((10, sy * 5.0, 2.3), (94, sy * 5.0, 2.3), 0.5)
        for x in range(12, 93, 10):
            g.beam((x, sy * 5.0, 2.3), (x, sy * 5.0, top), 0.4)
            if x < 92:
                g.beam((x, sy * 5.0, 2.6), (x + 10, sy * 5.0, top - 0.2), 0.26)
        for x in range(14, 93, 6):                       # the bogies' twin wheels, as rings
            for dx in (-0.95, 0.95):
                ring = [Vector((x + dx + 0.82 * math.cos(rad(a)), sy * 5.6, 0.85 + 0.82 * math.sin(rad(a)))) for a in range(0, 361, 45)]
                for p, q in zip(ring, ring[1:]):
                    g.beam(p, q, 0.16)
    for x in range(12, 93, 10):
        g.beam((x, -5.0, top), (x, 5.0, top), 0.4)
    g.tube((HINGE.x, -4.8, HINGE.z), (HINGE.x, 4.8, HINGE.z), 0.45, 0, 10)        # the hinge pin
    for sy in (-3.6, 3.6):                                                         # the cylinders' feet
        g.beam((HINGE.x + 25.8, sy, top + 0.5), (HINGE.x + 28.2, sy, top + 0.5), 1.6, 0, h=0.5)
    g.finish("replay_carriage_frame", col, [wire], recalc=False, shadow=False, parent=car)
    sb = P.lattice("replay_strongback", lambda z: [Vector((x, y, z)) for x, y in ((-5.0, -2.6), (-1.0, -2.6), (-1.0, 2.6), (-5.0, 2.6))], 1.0, 80.0, 5.0, 0.34, col, wire)
    sb.parent = arm
    sb.visible_shadow = False
    g = P.Geo()
    for z in (8.0, 30.0, 52.0, 68.0):                    # the cradle arms that hold the rocket
        for s in (-1, 1):
            pts = [Vector((-9.0 + (R + 0.45) * math.cos(rad(p)), s * (R + 0.45) * math.sin(rad(p)), z)) for p in range(8, 96, 11)]
            for a, b in zip(pts, pts[1:]):
                g.beam(a, b, 0.3)
            g.beam((-5.0, s * 2.6, z), pts[2], 0.3)
    g.finish("replay_cradles", col, [wire], recalc=False, shadow=False, parent=arm)
    rk = P.build_rocket(col, M)
    rk.name = "replay_rocket"
    FX.ghostify([rk], body)
    for c in list(rk.children):                          # keep the outline clean: no small fittings (as ghosts())
        if c.name.startswith(("stage1_fittings", "stage2_fittings", "engine_plumbing", "powerhead", "heat_shield")):
            bpy.data.objects.remove(c, do_unlink=True)
    rk.parent = arm
    rk.location = (-9.0, 0.0, 0.0)                       # arm upright: the rocket stands on the table's middle
    rams = []
    for sy in (-3.6, 3.6):
        tip = e2f.empty(f"replay_ram_tip{sy:+.0f}", (-1.0, sy, 24.0), col)       # 24 m up the arm, on its road-side face
        tip.parent = arm
        ram_o = telescope(f"replay_ram{sy:+.0f}", col, ram)
        ram_o.parent = car
        ram_o.location = (HINGE.x + 27.0, sy, top + 0.9)
        con = ram_o.constraints.new("STRETCH_TO")
        con.target = tip
        con.rest_length = 1.0
        con.volume = "NO_VOLUME"
        rams.append(ram_o)
    return {"carriage": car, "arm": arm, "rocket": rk, "rams": rams}


# ============================================================================= pad_gone: shots 81, 82, 83


def scene_pad_gone(scene):
    import pad as P
    import pad_fx as FX
    pad = after_pad(scene)
    col, M = pad["col"], pad["M"]
    s81, s82, s83 = S(81), S(82), S(83)
    END = s83.last

    # ---- the smoke: thick at first light, thinning all through the chapter's first shot and on; its texture climbs
    column, wisps, smat, wmat = smoke_parts()
    smoke_climb(0, END)
    smoke_sway([(0, 0.0), (END, 0.38)])
    seq.socket_keys(_fac_const(smat), [(s81.a, 0.92), (s81.last, 0.34), (s82.last, 0.24), (END, 0.18)])
    seq.socket_keys(_fac_const(wmat), [(s81.a, 0.66), (s81.last, 0.30), (END, 0.18)])

    # ---- the outlines' materials, as pad_fx.ghosts() makes them, each with fade and rise handles
    gcol = e2f.collection("ghosts")
    g = ghost_handles(FX.mat_ghost("ghost", GHOST, 8.0))
    gw = ghost_handles(FX.mat_ghost_wire("ghost_wire", GHOST, 4.2))
    g_top = g.copy()                                       # the standing rocket's upper stage (it brightens in shot 82)
    g_top.name = "ghost_upper"
    gw_lt = gw.copy()                                      # the lightning tower
    gw_lt.name = "ghost_wire_lightning"
    g_te, gw_te = g.copy(), gw.copy()                      # the replay: the carried rocket, the machine
    g_te.name, gw_te.name = "ghost_replay", "ghost_wire_replay"
    emission_strength(g_te).default_value = 10.5
    g_ram = ghost_handles(FX.mat_ghost("ghost_ram", GHOST, 13.0, rings=0, fill=0.06))

    # ---- shot 81 (showpiece): first light, the camera circles high over the blackened pad while the smoke thins
    s = s81
    cam = seq.shot_cam(scene, s, pose((0, 0, 40), -132, 480, 196, lens=35), pose((0, 0, 42), -116, 452, 182), clip=PAD_CLIP)
    round_rim(seq.labels(cam, s.a + 40, s.text, s.a + 3, hide=s.b, cut=True, x=0.845, y=0.400, size=SKY_BIG, align="RIGHT", col=col, name="cleared", **skylab()))

    # ---- shot 82: where the rocket stood, its outline draws itself up from the table; the top half brightens;
    #      the lightning tower's outline rises beside the pad
    s = s82
    b_up, b_lt = s.beats
    assert s.text == "GONE: A BRAND-NEW BOOSTER" and b_up.text == "AND THE UPPER STAGE" and b_lt.text == "THE LIGHTNING TOWER"
    rk = P.build_rocket(gcol, M)
    rk.name = "ghost_rocket"
    FX.ghostify([rk], g)
    for c in list(rk.children):
        if c.name.startswith(("stage1_fittings", "stage2_fittings", "engine_plumbing", "powerhead", "heat_shield")):
            bpy.data.objects.remove(c, do_unlink=True)
        elif c.name.startswith(("stage2", "fairing")) and c.type == "MESH":
            c.data.materials[0] = g_top
    seq.only([rk], s.a, s.b)
    vkeys([g, g_top], "rise", [(s.a, P.DECK_Z + 2.0), (s.a + 28, 114.0)], linear=True)
    seq.socket_keys(emission_strength(g_top), [(b_up.f - 6, 8.0), (b_up.f + 14, 30.0)])
    LX, LY, LH = P.LIGHTNING

    def tri(z):
        k = 5.5 * (1 - z / LH) + 1.0
        return [Vector((LX + k * math.cos(a), LY + k * math.sin(a), z)) for a in (rad(90), rad(210), rad(330))]

    lt = P.lattice("ghost_lightning", tri, 0.0, LH + 14.0, 7.5, 0.30, gcol, gw_lt)
    lt.visible_shadow = False
    seq.only([lt], b_lt.f - 6, CH.frames)
    seq.val_keys(gw_lt, "rise", [(b_lt.f - 6, -6.0), (b_lt.f + 30, LH + 22.0)], linear=True)
    # from due north, starting closer and pulling back: the outline rocket is larger while it rises, and no mast
    # stands in front of it or of the lightning tower's outline at any frame (from the north-west the mast at
    # (-25, 132) slid across the rocket's foot). Left to right: rocket, tower, a mast, lightning tower, water tower.
    p0 = pose((0, 4, 54), -92, 250, -44, lens=32)
    p1 = pose((-3, 10, 70), -90, 400, -60, lens=32)
    cam = seq.shot_cam(scene, s, p0, p1, clip=PAD_CLIP)
    round_rim(seq.labels(cam, s.a + 60, [s.text, b_up.text], [s.a + 4, b_up.f - 2], hide=s.b, cut=True, x=-0.845, y=0.400, size=SKY_BIG,
                         small=SKY_SMALL / SKY_BIG, gap=SKY_GAP, align="LEFT", col=col, name="gone", **skylab()))
    round_rim(seq.labels(cam, s.last, b_lt.text, b_lt.f - 2, hide=s.b, cut=True, x=0.845, y=0.300, size=SKY_SMALL, align="RIGHT", col=col, name="lightning",
                         **skylab()))

    # ---- shot 83 (showpiece): the replay. The outline of the transporter-erector comes down the road with an
    #      outline rocket lying on it, stops with its hinge at the table, its two cylinders push the arm up and the
    #      rocket stands on the table. Then every outline fades to nothing.
    s = s83
    b_carry, b_stand = s.beats
    assert s.text == "THE TRANSPORTER-ERECTOR" and b_carry.text == "CARRIES THE ROCKET OUT" and b_stand.text == "STANDS IT UPRIGHT"
    te = outline_erector(gcol, M, gw_te, g_te, g_ram)
    car, arm = te["carriage"], te["arm"]
    seq.only([car], s.a, CH.frames)
    f_roll = s.a + 64                                    # still rolling at speed
    f_stop = W("pad", b_carry.f) - 1                     # at the table as "out to the pad" is said
    f_lift = f_stop + 4                                  # then the cylinders start to push
    f_up = b_stand.f + 27                                # upright as "upright" is said
    f_fade, f_gone = f_up + 3, s.last - 1
    X0, X1 = 150.0, 50.0
    seq.keys(car, "location", [(s.a, (X0, 0, 0)), (f_roll, (X1, 0, 0)), (f_stop, (0, 0, 0))])
    seq.set_linear(car, {s.a}, "location")               # at speed from the cut, easing to a stop
    seq.keys(arm, "rotation_euler", [(s.a, (0, rad(90), 0)), (f_lift, (0, rad(90), 0)), (f_up, (0, 0, 0))])
    vkeys([g_te, gw_te, g_ram, gw_lt], "fade", [(f_fade, 1.0), (f_gone, 0.0)])
    # the camera: one move, and no floodlight mast or shed between it and the machine at any frame. It flies along
    # behind the rocket's nose INSIDE the row of masts (they stand 75 m off the road; the camera keeps 60-76 m off it),
    # the pad and its tower ahead, and high enough that the masts across the road stand clear above the rocket; as
    # the machine stops it slips out of the row just west of the mast at (95, -75), so that mast is never between the
    # lens and the outline, then backs away to the south and climbs while the rocket is stood up. Checked frame by
    # frame against the masts' and sheds' positions in pad.py and pad_fx.py; a wide lens (24 mm) because the row of
    # masts keeps the camera close. The key before the cut keeps it moving at the cut.
    L = 24
    cam = seq.Cam(scene, "cam_83", lens=L, clip=PAD_CLIP).cut(s.a)
    cam.path([
        (s.a - 30, look((334.0, -60.0, 36.0), (X0 + 112.0, 0.0, 15.6), lens=L)),
        (s.a, look((286.0, -60.0, 36.0), (X0 + 64.0, 0.0, 15.6), lens=L)),
        (f_roll, look((188.0, -61.0, 36.0), (X1 + 66.0, 0.0, 15.6), lens=L)),
        (f_roll + 26, look((144.0, -66.0, 37.0), (84.0, 0.0, 16.0), lens=L)),
        (f_stop - 4, look((86.0, -76.0, 40.0), (64.0, 0.0, 20.0), lens=L)),       # abeam: the whole machine, at rest
        (f_lift + 6, look((79.0, -100.0, 49.0), (60.0, 0.0, 29.0), lens=L)),
        (f_lift + 21, look((73.0, -148.0, 61.0), (63.0, 0.0, 47.0), lens=L)),     # the rocket half way up
        (f_up, look((70.0, -168.0, 74.0), (44.0, 0.0, 54.0), lens=L)),
        (s.last, look((68.0, -180.0, 79.0), (40.0, 0.0, 54.0), lens=L)),
    ])
    # the words stand top right, over the open sky above the machine; the rising rocket passes left of them
    kw = dict(align="RIGHT", col=col, **skylab())
    seq.labels(cam, s.a + 20, s.text, s.a + 3, hide=s.b, cut=True, x=0.845, y=0.400, size=SKY_BIG, name="erector", **kw)
    seq.labels(cam, b_carry.f + 10, b_carry.text, b_carry.f - 2, hide=b_stand.f - 3, x=0.845, y=0.312, size=SKY_SMALL, name="carries", **kw)
    seq.labels(cam, b_stand.f + 10, b_stand.text, b_stand.f - 1, hide=s.b, cut=True, x=0.845, y=0.312, size=SKY_SMALL, name="stands", **kw)


# ============================================================================= pad_left: shots 84, 85, 86, 92


def railing_tag(dp, lines, w=0.50, h=0.27, name="rail_tag"):
    """A large manila tag with an eyelet at the top and a cord. Paper frame: X right, Y up, Z out of the paper;
    the origin is the eyelet. `lines` = (first quote, second quote, who said it). Returns dict(root, texts)."""
    root = dp.emp(name)
    T, c = 0.002, 0.040
    y1 = 0.032                                           # the card's top edge above the eyelet
    y0 = y1 - h
    card = [(-w / 2, y0), (w / 2, y0), (w / 2, y1 - c), (w / 2 - c, y1), (-w / 2 + c, y1), (-w / 2, y1 - c)]
    dp.plate(name + "_card", card, T, dp.mat("manila"), root)
    k = 0.012
    inner = [(-w / 2 + k, y0 + k), (w / 2 - k, y0 + k), (w / 2 - k, y1 - c - k * 0.4), (w / 2 - c - k * 0.4, y1 - k), (-w / 2 + c + k * 0.4, y1 - k), (-w / 2 + k, y1 - c - k * 0.4)]
    ink = dp.Ink().poly(inner, 0.0022, closed=True)
    ink.rect(-w / 2 + 0.05, -0.157, w / 2 - 0.05, -0.1548)                       # a rule above the name line
    ink.build(name + "_print", dp.mat("ink"), root, T + Z_PRINT)
    dp.vlathe(name + "_eyelet", [(0.0, 0.0085), (0.0, 0.0170), (0.0016, 0.0170), (0.0016, 0.0085)], 24, [dp.mat("steel")], parent=root, loc=(0, 0, T))
    dp.Ink().disc(0, 0, 0.0085).build(name + "_hole", dp.mat("black"), root, T + Z_PRINT)
    texts = []
    for i, (body, size, base) in enumerate(zip(lines, (0.056, 0.042, 0.027), (-0.080, -0.134, -0.192))):
        t = dp.ink_text(f"{name}_line{i}", body, size, root, 0.0, base, T + Z_INK)
        t.data.extrude = 0.0005
        t.visible_shadow = False
        dp.fit_width(t, w - 0.07)
        texts.append(t)
    cord = e2f.mat_plain("tag_cord", (0.33, 0.25, 0.14), rough=0.9)
    pts = [(-0.005, -0.004, T + 0.004), (-0.022, 0.060, 0.0), (-0.006, 0.128, -0.030), (0.0, 0.150, -0.055), (0.006, 0.128, -0.080), (0.016, 0.060, -0.012), (0.005, -0.004, -0.002)]
    dp.tube(name + "_cord", pts, 0.0032, cord, root)
    return {"root": root, "texts": texts, "size": (w, h)}


def scene_pad_left(scene):
    import desk_props as dp
    import pad as P
    pad = after_pad(scene)
    col = pad["col"]
    dp.reset_materials()
    dp.use_collection(col)
    s84, s85, s86, s92 = S(84), S(85), S(86), S(92)

    # ---- the smoke has thinned to wisps; in the last shot (straight down from above it) the column is gone
    column, wisps, smat, wmat = smoke_parts()
    smoke_climb(s84.a, CH.frames - 1)
    _fac_const(smat).default_value = 0.17
    _fac_const(wmat).default_value = 0.17
    seq.only([column], 0, s92.a)

    # ---- shot 84: the sun comes up on the far side, seen from beyond the tank farm; at the beat it breaks through
    #      and the tanks catch it (the sky's own sun climbs from 2.6 to the state's 5 degrees; a warm beam from the
    #      sun's side adds the break in the cloud)
    s = s84
    beat = s.beats[0]
    assert s.text == "WHAT SURVIVED" and beat.text == "THE PROPELLANT TANKS"
    sky = next(n for n in scene.world.node_tree.nodes if n.type == "TEX_SKY")
    seq.keys(sky, "sun_elevation", [(s.a, rad(1.4)), (s.last, rad(3.6)), (s.b, rad(5.0))])     # the state's own 5 degrees from the next shot on
    sd = Vector((math.sin(rad(80)) * math.cos(rad(5)), math.cos(rad(80)) * math.cos(rad(5)), math.sin(rad(5))))     # toward the sun
    aim = Vector((-140.0, 84.0, 9.0))
    gap = P.spot("sun_gap", tuple(aim + sd * 700.0), tuple(aim), SUN_GAP_W, angle=7.5, blend=0.5, color=(1.0, 0.60, 0.32), col=col, radius=6.0)
    gap.visible_volume_scatter = False                   # it lights the tanks, not the haze in front of them
    seq.keys(gap.data, "energy", [(s.a, 0.0), (beat.f - 16, 0.0), (beat.f + 22, SUN_GAP_W)])
    seq.only([gap], s.a, s.b)
    cam = seq.shot_cam(scene, s, look((-294.0, 8.0, 50.0), (-125.0, 62.0, 6.0), lens=30), look((-276.0, 14.0, 45.0), (-125.0, 62.0, 6.0), lens=30), clip=PAD_CLIP)
    seq.labels(cam, s.a + 50, [s.text, beat.text], [s.a + 4, beat.f - 2], hide=s.b, cut=True, x=-0.845, y=0.265, size=0.060, small=0.84, align="LEFT", col=col,
               name="survived", **dict(padlab(), thick=0.03, mat=seq.label_mat(1.8)))     # thin and brighter: far off the axis, against the low sun

    # ---- shot 85: close on the tanks. A paper tag tied to the catwalk railing of the farthest tank; the camera
    #      pushes in as the words print themselves on it (who said it, then the two quotes as they are spoken)
    s = s85
    q1, q2, who = s.text.split(" · ")
    FX_, FY_ = -150.0, 70.0                              # the tank farm in pad.build_pad
    rail_y, rail_z = FY_ + 28.0 + 0.55, 10.9 + 1.1       # the top rail on the land side of the third tank's catwalk
    hang_at = Vector((-146.0, rail_y, rail_z))           # between two posts
    right, up, to_cam = Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))
    rot = Matrix((right, up, to_cam)).transposed()
    hang = dp.emp("rail_tag_hang", None, tuple(hang_at))
    tag = railing_tag(dp, (q1, q2, who))
    tag["root"].parent = hang
    tag["root"].location = (0.0, -0.150, 0.055)          # the eyelet hangs below the rail, the card clear of it
    prev = rot.to_euler()
    for f, deg in ((s.a - 20, 1.3), (s.a + 46, -1.0), (s.a + 104, 0.7), (s.a + 160, -0.5), (s.b + 10, 0.3)):      # it sways a little
        prev = (rot @ Matrix.Rotation(rad(deg), 3, "Z")).to_euler("XYZ", prev)
        e2f.key(hang, "rotation_euler", f, tuple(prev))
    seq.only([hang], s.a, s.b)
    t1, t2, t3 = tag["texts"]
    wipe_on([t3], W("company's", s.a) - 2, W("CEO", s.a) + 10, "who", soft=0.02)
    wipe_on([t1], W("good", s.a) - 4, W("luck", s.a) + 8, "q1", soft=0.02)
    wipe_on([t2], W("very", s.a) - 4, W("items", s.a) + 10, "q2", soft=0.02)
    mid = hang_at + Vector((0.0, 0.058, -0.25))          # the card's middle
    lamp = P.spot("rail_tag_lamp", tuple(mid + Vector((0.55, 1.35, 0.50))), tuple(mid), RAIL_TAG_W, angle=36, blend=0.8, color=(1.0, 0.96, 0.90), col=col, radius=0.08)
    seq.only([lamp], s.a, s.b)
    cam = seq.Cam(scene, "cam_85", lens=50, fstop=11.0, clip=PAD_CLIP).cut(s.a)
    cam.drift(s.a, s.last, pose(tuple(mid + Vector((0.0, 0.0, 0.10))), -99.0, 2.75, 0.42, lens=50, fstop=11.0),
              pose(tuple(mid + Vector((0.0, 0.0, -0.01))), -90.0, 1.40, 0.03, lens=50, fstop=11.0))

    # ---- shot 86: one pan, from the white water tower to the support tower and down to its scorched base
    s = s86
    beat = s.beats[0]
    assert s.text == "THE WATER TOWER" and beat.text == "THE SUPPORT TOWER: DAMAGED, REPAIRABLE"
    f_go, f_on = s.a + 30, beat.f + 46
    cam = seq.Cam(scene, "cam_86", lens=35, clip=PAD_CLIP).cut(s.a)
    cam.path([
        (s.a - 24, look((-44.0, -302.0, 26.0), (-121.0, -80.0, 60.0), lens=35)),
        (f_go, look((-40.0, -300.0, 26.0), (-116.0, -77.0, 57.0))),
        (f_on, look((-33.0, -297.0, 24.0), (-17.0, 0.0, 48.0))),
        (s.last + 20, look((-28.0, -280.0, 22.0), (-17.0, 0.0, 38.0))),
    ])
    round_rim(seq.labels(cam, s.a + 12, s.text, s.a + 2, hide=beat.f - 3, x=-0.845, y=0.400, size=SKY_BIG, align="LEFT", col=col, name="water", **skylab()))
    a_, b_ = beat.text.split(": ")
    round_rim(seq.labels(cam, s.last, [a_ + ":", b_], [beat.f - 1, W("damaged", s.a) - 3], hide=s.b, cut=True, x=0.845, y=0.400, size=SKY_BIG,
                         small=SKY_SMALL / SKY_BIG, gap=SKY_GAP, align="RIGHT", col=col, name="support", **skylab()))

    # ---- shot 92: straight down on the whole burnt pad from high above, turning slowly; hold
    s = s92
    cam = seq.shot_cam(scene, s, pose((0.0, 22.0, 0.0), 97.0, 14.0, 770.0, lens=35), pose((0.0, 22.0, 0.0), 89.0, 14.0, 712.0), clip=PAD_CLIP)
    seq.labels(cam, s.a + 60, s.text, s.a + 3, hide=None, x=0.0, y=0.405, size=0.064, col=col, name="place", **padlab())


SUN_GAP_W = 3.0e7                      # the beam through the cloud gap in shot 84 (it stands 700 m off)
RAIL_TAG_W = 14.0                      # the small lamp on the paper tag in shot 85 (the tag faces away from the sun)


# ============================================================================= pad_hangar: shot 87


def scene_pad_hangar(scene):
    import pad as P
    import pad_fx as FX
    pad = after_pad(scene, hangar_roof=False)
    col = pad["col"]
    FX.hangar_inside(pad, lid_frames=None)
    HX = P.HANGAR_X
    s = S(87)
    beat = s.beats[0]
    assert s.text == "IN THE HANGAR: THE BOOSTER THAT HAD FLOWN TWICE" and beat.text == "AND THREE UPPER STAGES"
    # a slow orbit with a little push; the land beyond the far wall stays in the top of the picture, dark under the labels
    cam = seq.shot_cam(scene, s, pose((HX + 57, -2, 8), 150.0, 134, 64, lens=30), pose((HX + 60, 2, 7), 139.0, 124, 61), clip=PAD_CLIP)
    a_, b_ = s.text.split(": ")
    seq.labels(cam, s.a + 40, [a_ + ":", b_], [s.a + 3, W("booster", s.a) - 4], hide=beat.f - 11, x=-0.845, y=0.41, size=0.052, small=1.0, align="LEFT", col=col,
               name="hangar", **padlab())
    seq.labels(cam, s.last, beat.text, beat.f - 1, hide=s.b, cut=True, x=-0.845, y=0.41, size=0.052, align="LEFT", col=col, name="uppers", **padlab())


# ============================================================================= table_stock: shot 88


def engine_model(col, tm, loc, parent, name, h=0.105):
    """A small model of a rocket engine standing on its nozzle: bell, chamber, powerhead, two pumps and their lines."""
    m = tm.mats()
    k = h / 0.105
    r = tm.root_at(name, loc, 0.0, col, parent)
    sc = lambda prof: [(z * k, rr * k) for z, rr in prof]  # noqa: E731
    tm.vlathe(name + "_bell", sc([(0.0, 0.0), (0.0, 0.0300), (0.0030, 0.0300), (0.0180, 0.0245), (0.0380, 0.0165), (0.0520, 0.0100), (0.0570, 0.0085), (0.0570, 0.0)]),
              40, col, [m["dark_steel"]], parent=r)
    tm.tube(name + "_rim", 0.0290 * k, 0.0320 * k, 0.0, 0.0035 * k, col, m["steel"], parent=r, seg=40)
    for z, rr in ((0.0180, 0.0245), (0.0380, 0.0165)):
        tm.tube(f"{name}_hoop{int(z * 1000)}", rr * k, (rr + 0.0016) * k, (z - 0.0012) * k, (z + 0.0012) * k, col, m["steel"], parent=r, seg=40)
    tm.vlathe(name + "_chamber", sc([(0.0570, 0.0), (0.0570, 0.0085), (0.0610, 0.0125), (0.0760, 0.0125), (0.0800, 0.0090), (0.0800, 0.0)]), 32, col, [m["copper"]], parent=r)
    tm.vlathe(name + "_head", sc([(0.0800, 0.0), (0.0800, 0.0100), (0.0880, 0.0100), (0.0930, 0.0060), (0.1050, 0.0045), (0.1050, 0.0)]), 24, col, [m["steel"]], parent=r)
    for sx in (-1, 1):
        tm.cyl(f"{name}_pump{sx}", 0.0075 * k, 0.058 * k, 0.090 * k, col, m["steel"], loc=(sx * 0.0215 * k, 0, 0), seg=20, parent=r)
        tm.rod(f"{name}_line{sx}", (sx * 0.0215 * k, 0, 0.087 * k), (0, 0, 0.098 * k), 0.0028 * k, col, m["brass"], r)
        tm.rod(f"{name}_feed{sx}", (sx * 0.0215 * k, 0, 0.060 * k), (sx * 0.0115 * k, 0, 0.048 * k), 0.0028 * k, col, m["brass"], r)
    return r


def factory_model(col, tm, loc, parent=None, name="factory"):
    """A small card model of a factory: a long hall with a saw-tooth roof, a tall bay with a big door, a low office.
    No lettering. Its long side faces -Y; it stands on a card base 0.30 x 0.17 m."""
    m = tm.mats()
    r = tm.root_at(name, loc, 0.0, col, parent)
    add = lambda o: tm.P(o, r)  # noqa: E731
    z0 = 0.006
    add(e2f.box(name + "_base", (0.30, 0.17, z0), (0, 0, z0 / 2), col, m["card"], bevel=0.0008))
    L, D, H, xa = 0.175, 0.105, 0.042, -0.135
    add(e2f.box(name + "_hall", (L, D, H), (xa + L / 2, 0.012, z0 + H / 2), col, m["white"], bevel=0.0006))
    n, hh = 5, 0.015
    w = L / n
    for i in range(n):
        x0, x1 = xa + i * w, xa + (i + 1) * w
        ya, yb, zt = 0.012 - D / 2, 0.012 + D / 2, z0 + H
        solid(f"{name}_saw{i}", [(x0, ya, zt), (x1, ya, zt), (x0, ya, zt + hh), (x0, yb, zt), (x1, yb, zt), (x0, yb, zt + hh)],
              [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], col, m["gray"], parent=r)
        add(e2f.box(f"{name}_light{i}", (0.0008, D * 0.86, hh * 0.62), (x0 - 0.0002, 0.012, zt + hh * 0.50), col, m["navy"], bevel=0))
    bx, bw, bh = xa + L, 0.085, 0.082                       # the tall bay at the right end
    add(e2f.box(name + "_bay", (bw, D + 0.016, bh), (bx + bw / 2, 0.012, z0 + bh / 2), col, m["white"], bevel=0.0006))
    add(e2f.box(name + "_bay_roof", (bw + 0.004, D + 0.020, 0.003), (bx + bw / 2, 0.012, z0 + bh + 0.0015), col, m["gray"], bevel=0.0004))
    add(e2f.box(name + "_door", (0.040, 0.0012, 0.064), (bx + bw / 2, 0.012 - (D + 0.016) / 2 - 0.0004, z0 + 0.032), col, m["dark"], bevel=0))
    add(e2f.box(name + "_office", (0.085, 0.030, 0.020), (xa + 0.060, 0.012 - D / 2 - 0.015, z0 + 0.010), col, m["gray"], bevel=0.0006))
    for i in range(6):
        add(e2f.box(f"{name}_win{i}", (0.008, 0.0008, 0.007), (xa + 0.025 + i * 0.014, 0.012 - D / 2 - 0.0302, z0 + 0.012), col, m["navy"], bevel=0))
    for i in range(2):
        tm.cyl(f"{name}_silo{i}", 0.011, z0, z0 + 0.052, col, m["gray"], loc=(xa + 0.020 + i * 0.027, 0.012 + D / 2 + 0.014, 0), seg=24, parent=r)
    return r


def scene_table_stock(scene):
    import table_models as tm
    from table import build_table
    # the room and its light as table.state_flights() (a row of models), the soft key moved along the row; the back
    # row is without the pen cup: it stood right behind the rockets, its red pencil between their white bodies
    t = build_table(lamp_head=(-0.80, -0.06, 0.66), lamp_aim=(-0.22, -0.02, 0.12), lamp_power=34.0, key=30.0, key_from=(-0.6, -1.9, 1.4), key_aim=(0.25, 0, 0.14),
                    rim=1.6, rim_aim=(0.2, 0, 0.2), back=("jars", "rolls", "offcuts"))
    col = t["col"]
    m = tm.mats()
    s = S(88)
    words = [s.text] + [b.text for b in s.beats]
    assert words == ["ROCKETS ✓", "ENGINES ✓", "A FACTORY ✓", "PAYING CUSTOMERS ✓"]
    words = [w[:-2] for w in words]                      # the check marks are drawn (mark_after)
    Y = 0.0

    # rockets: three models on brass rings on a gray enamel base (the set's "walnut" key), there from the cut
    rockets = tm.root_at("stock_rockets", (-0.27, Y + 0.01, 0.0), 0.0, col)
    tm.P(e2f.box("stock_rockets_base", (0.27, 0.085, 0.012), (0, 0, 0.006), col, m["walnut"], bevel=0.002), rockets)
    k = 0.30 / tm.ROCKET_H
    for i, (x, soot) in enumerate(((-0.088, 0.0), (0.0, 0.7), (0.088, 0.0))):
        ring, rh = tm.rocket_ring(col, k, (x, 0, 0.012), rockets, f"stock_ring{i}")
        tm.rocket_model(col, (x, 0, 0.012 + rh), 0.30, f"stock_rocket{i}", yaw=20.0 * i, soot=soot, parent=rockets)
    # engines: three on a beech base
    engines = tm.root_at("stock_engines", (0.035, Y - 0.005, 0.0), 0.0, col)
    tm.P(e2f.box("stock_engines_base", (0.215, 0.115, 0.012), (0, 0, 0.006), col, m["beech"], bevel=0.002), engines)
    for i, (x, y) in enumerate(((-0.066, 0.012), (0.0, -0.020), (0.066, 0.012))):
        engine_model(col, tm, (x, y, 0.012), engines, f"stock_engine{i}")
    # a factory
    factory = factory_model(col, tm, (0.345, Y + 0.01, 0.0), name="stock_factory")
    # paying customers: their crates (as in chapter 2), one open with its satellites showing
    crates = tm.root_at("stock_crates", (0.665, Y, 0.0), 0.0, col)
    tm.crate(col, (-0.068, -0.025, 0.0), (0.125, 0.095, 0.070), True, 6.0, "flat", None, crates, "stock_crate0", seed=1)
    tm.crate(col, (0.082, 0.020, 0.0), (0.125, 0.095, 0.070), False, -5.0, "on", None, crates, "stock_crate1", seed=2)
    tm.crate(col, (0.080, 0.018, 0.0705), (0.105, 0.080, 0.058), False, 9.0, "on", None, crates, "stock_crate2", seed=3)
    e2f.area_light("stock_fill", (0.75, -1.5, 1.2), (0.55, 0.0, 0.05), (0.9, 0.9), STOCK_FILL_W, (1.0, 0.86, 0.70), col)

    # the camera: close on the rockets first, then it pulls back along the table as the rest of the inventory arrives
    f_out, f_wide = s.beats[0].f - 26, s.beats[2].f + 6
    cam = seq.Cam(scene, "cam_88", lens=50, fstop=4.0).cut(s.a)
    cam.path([
        (s.a - 30, pose((-0.095, 0.0, 0.172), 101.0, 1.10, 0.345, lens=50, fstop=4.0)),
        (f_out, pose((-0.10, 0.0, 0.170), 97.0, 1.01, 0.315)),
        (f_wide, pose((0.195, 0.0, 0.130), 91.5, 1.76, 0.495)),
        (s.last + 24, pose((0.20, 0.0, 0.128), 89.5, 1.68, 0.47)),
    ])
    shows = [s.a + 8] + [b.f - 2 for b in s.beats]
    ticks = [W("rockets", s.a) + 1] + [b.f + 9 for b in s.beats]
    for grp, b in zip((engines, factory, crates), s.beats):          # each slides in from beyond the right edge as it is named
        seq.slide(grp, b.f - 19, b.f - 1, (1.35, 0.0, 0.0))
    labs = seq.labels(cam, s.last, words, shows, hide=None, x=0.02, y=0.392, size=0.052, small=1.0, gap=1.5, near=0.03, col=col, name="stock", align="LEFT", follow=True,
                      mat=ink_mat())               # ink letters: they stand over the white sideboard and the light wall
    for lab, f in zip(labs, ticks):
        mark_after(lab, "tick", f, col)
    no_mirror(labs)
    ride_focus(cam, labs, s.a, s.last, name="stock_dolly")


STOCK_FILL_W = 14.0                    # a soft warm light on the right half of the row in shot 88


# ============================================================================= table_coast: shots 89, 90


def scene_table_coast(scene):
    import table
    coast = table.state_coast("burnt", wide_light=True)        # the BURN state: the coast model, its one pad a burn mark
    col = bpy.data.collections["table"]
    px, py, pz = coast["pad_xyz"]
    PADX, PADY = table.PADX, table.PADY

    # ---- shot 89: close on the burn mark
    s = S(89)
    assert s.text == "ANYWHERE TO LAUNCH FROM ✗"
    cam = seq.shot_cam(scene, s, pose((PADX - 0.012, PADY, 0.035), 81.0, 0.64, 0.28, lens=50, fstop=4.0), pose((PADX - 0.012, PADY, 0.035), 76.0, 0.53, 0.235, lens=50, fstop=4.0))
    lab = seq.labels(cam, s.a + 50, s.text[:-2], W("anywhere", s.a) - 3, hide=s.b, cut=True, x=-0.035, y=0.375, size=0.058, near=0.03, col=col, name="anywhere", follow=True,
                     mat=ink_mat())[0]             # ink letters over the light table top and wall behind the model
    mark_after(lab, "cross", W("launch", s.a) + 1, col, hide=s.b)
    no_mirror([lab])
    ride_focus(cam, [lab], s.a, s.last, name="anywhere_dolly")

    # ---- shot 90: the same model, wider and pulling back: a long empty shore on both sides of the mark
    s = S(90)
    assert s.text == "NO SECOND PAD TO MOVE TO"
    cam = seq.shot_cam(scene, s, pose((0.04, -0.04, 0.0), 86.0, 1.04, 0.50, lens=35, fstop=2.8), pose((0.04, -0.04, 0.0), 82.0, 1.19, 0.57, lens=35, fstop=2.8))
    # ink letters on the white sideboard, a little right of the middle: clear of the pen cup's pencils, over the mark
    no_mirror(seq.labels(cam, s.a + 40, s.text, W("no", s.a) - 2, hide=None, x=0.09, y=0.385, size=0.060, near=0.03, col=col, name="nosecond", follow=True, mat=ink_mat()))


# ============================================================================= eng_chain: shot 91


def bolt_in_tweezers(col, M, name="held"):
    """A hex bolt gripped by the tips of long tweezers. Local frame: the grip is the origin, the tweezers run
    along +X to their joined end (0.235 m), they pinch along Y; the bolt's head points along -X and +Z."""
    import engine_parts as ep
    root = e2f.empty(name, (0, 0, 0), col)
    P = ep.Parts()
    d = Vector((-0.50, 0.0, 0.866))
    R, L = 0.0062, 0.054
    a, b = -d * (L * 0.45), d * (L * 0.55)
    n, Lt = 20, L * 0.60
    thread = [(0.0, 0.0), (0.0, R * 0.80)]
    for i in range(n):
        thread += [(Lt * (i + 0.5) / n, R), (Lt * (i + 1.0) / n, R * 0.80)]
    thread += [(Lt, 0.0)]
    P.lathe("bolt_steel", thread, a, d, 24)                                   # the threaded end
    P.cyl("bolt_steel", a + d * Lt, b, R * 0.93, 24)                          # the plain shank
    P.lathe("bright", [(0.0, 0.0), (0.0, 0.0112), (0.0080, 0.0112), (0.0080, 0.0)], b, d, 6)        # the hex head
    bm = P.bm("bright")
    X0, X1, th = -0.004, 0.235, 0.0018
    for sy in (-1, 1):                                                        # two tapered blades, closed on the bolt
        vs = []
        for x, gap, wd in ((X0, R, 0.0046), (X1, 0.0009, 0.0135)):
            for yy in (sy * gap, sy * (gap + th)):
                for zz in (-wd / 2, wd / 2):
                    vs.append(bm.verts.new((x, yy, zz)))
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            bm.faces.new([vs[i] for i in f])
    P.box("bright", (0.030, 0.0056, 0.0140), (X1 + 0.012, 0, 0))              # where the blades are joined
    P.finish(name, col, M, parent=root, smooth=30)
    return root


def scene_eng_chain(scene):
    import engine as eng
    import engine_parts as ep
    col = e2f.collection("engine_set")                    # the PROPS state's room, as engine.build_set() makes it
    M = eng.materials()
    room = eng.build_room(col, M, old_engines=True, chain_glow=20)
    eng.light_room(col, "PROPS")
    ep.build_bench(col, M, eng.BENCH)
    eng.build_stand(col, M)
    eng.build_engine(col, M)
    e2f.area_light("bench_key", (eng.BENCH[0] + 1.9, eng.BENCH[1] - 2.6, 2.7), (eng.BENCH[0], eng.BENCH[1], eng.BENCH_TOP + 0.4), (1.6, 1.6), 130, (1.0, 0.95, 0.88), col)
    chain = room["chain"]
    link = Vector(chain["glow_at"])
    s = S(91)
    beat = s.beats[0]
    assert s.text == "A SINGLE POINT OF FAILURE" and beat.text == "USUALLY IT'S A PART"

    # ---- the one link: dull red at the cut, it comes up to full glow as its name is said
    f_name = W("single", s.a)
    seq.socket_keys(emission_strength(M["chain_hot"]), [(s.a, 0.35), (f_name - 12, 0.35), (f_name + 26, 3.0)])
    seq.keys(chain["light"].data, "energy", [(s.a, 1.2), (f_name - 12, 1.2), (f_name + 26, 10.0)])

    # ---- the camera: a slow push on the chain; at the beat the focus comes forward to the bolt
    cam = seq.Cam(scene, "cam_91", lens=50, fstop=2.0).cut(s.a)
    cam.drift(s.a, s.last, pose((link.x, link.y, link.z + 0.05), 99.5, 4.90, -0.50, lens=50), pose((link.x, link.y, link.z + 0.04), 92.5, 4.36, -0.43, lens=50))
    seq.labels(cam, f_name + 20, s.text, f_name - 3, hide=beat.f - 16, x=0.445, y=0.34, size=0.056, near=0.05, col=col, name="single")

    # ---- beat: a bolt held in tweezers slides in from the right, beside the glowing link. It rides with the camera
    #      (the camera circles the chain: a prop standing still this close to the lens would cross the whole picture)
    #      and keeps creeping a little after it has arrived.
    import pad as P
    camo = cam.rig.cam
    D = 0.55
    fh = D * seq.SENSOR_H / 50.0
    ang, tilt = rad(21.0), rad(42.0)
    X = Vector((math.cos(ang), math.sin(ang), 0.0))        # in the camera's own axes: x right, y up, z toward the lens
    N = Vector((-math.sin(ang), math.cos(ang), 0.0))
    Yv = N * math.cos(tilt) + Vector((0, 0, 1)) * math.sin(tilt)
    held = bolt_in_tweezers(col, M)
    held.parent = camo
    held.rotation_euler = Matrix((X, Yv, X.cross(Yv))).transposed().to_euler()
    rest = Vector((0.235 * fh, 0.015 * fh, -D))
    f_in, f_set = beat.f - 17, beat.f + 2
    seq.keys(held, "location", [(f_in, tuple(rest + Vector((0.44, 0.12, 0.0)))), (f_set, tuple(rest)), (s.last + 30, tuple(rest + Vector((-0.012, 0.004, 0.022))))])
    e2f.visible(held, f_in, None)
    lamp = P.spot("held_lamp", (0, 0, 0), (0, 0, -1), HELD_W, angle=30, blend=0.7, color=(1.0, 0.95, 0.88), col=col, radius=0.03)
    lamp.parent = camo
    lamp.location = rest + Vector((-0.24, 0.30, 0.32))
    lamp.rotation_euler = (rest - lamp.location).to_track_quat("-Z", "Y").to_euler()
    dof = camo.data.dof
    dof.focus_object = None

    def depth_of(point, f):
        mw, _ = cam.view(f)
        return -(mw.inverted() @ point).z

    f_rack0, f_rack1 = beat.f - 13, beat.f + 5
    seq.keys(dof, "focus_distance", [(s.a, depth_of(link, s.a)), (f_rack0, depth_of(link, f_rack0)), (f_rack1, D), (s.last, D - 0.012)])
    seq.set_linear(dof.id_data, {s.a, f_rack1}, "focus_distance")
    seq.keys(dof, "aperture_fstop", [(f_rack0, 2.0), (f_rack1, 8.0)])
    no_mirror(seq.labels(cam, s.last - 10, beat.text, beat.f - 1, hide=None, x=-0.30, y=0.345, size=0.056, depth=0.50, col=col, name="part", follow=True))


HELD_W = 3.0                           # the small spot on the bolt in shot 91


# ============================================================================= the scenes

SCENES = [
    seq.Scene("pad_gone", (81, 82, 83), scene_pad_gone, "PAD"),
    seq.Scene("pad_left", (84, 85, 86, 92), scene_pad_left, "PAD"),
    seq.Scene("pad_hangar", (87,), scene_pad_hangar, "PAD"),
    seq.Scene("table_stock", (88,), scene_table_stock, "TABLE"),
    seq.Scene("table_coast", (89, 90), scene_table_coast, "TABLE"),
    seq.Scene("eng_chain", (91,), scene_eng_chain, "ENGINE"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
