"""New Glenn (video 18), set PAD: effects, extra dressing and the full list of states for the set sheet.

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/pad_states.py -- out/newglenn/pad2_night.blend --state NIGHT
  "$B" -b out/newglenn/pad2_night.blend -P blender/render.py -- --out out/newglenn/sets/pad2_night --frames 0,1 --scale 50 --samples 32

States: DAY, DUSK, NIGHT, HOTFIRE, FIREBALL (the explosion seen from far across the water), AFTER (with the lost
machines as glowing outlines), REBUILD (the crane method), HANGAR (roof cut away). pad.py holds the complex itself.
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
import pad as P  # noqa: E402

DECK_Z, R = P.DECK_Z, P.R


# ----------------------------------------------------------------------------- volumes and glows


def mat_volume(name, density, color=(1, 1, 1), aniso=0.0, emission=0.0, emission_color=(1, 0.5, 0.15), noise=0.0, detail=5.0,
               ball=False, cut=0.45, stretch=(1, 1, 1)):
    """A smoke/steam/haze material. noise > 0 breaks it up (scale in 1/m); ball=True fades it out toward the box's edge."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    vol = nd.new("ShaderNodeVolumePrincipled", inputs={"Color": e2f.rgba(*color), "Anisotropy": aniso, "Emission Color": e2f.rgba(*emission_color)})
    d = None
    if noise:
        tc = nd.new("ShaderNodeTexCoord")
        mp = nd.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        nd.l.new(tc.outputs["Object"], mp.inputs["Vector"])
        n = nd.noise(noise, detail, 0.6, mp.outputs["Vector"])
        d = nd.math("MULTIPLY", nd.math("SUBTRACT", n, cut, clamp=True), 1.0 / max(1e-3, 1 - cut))
    if ball:
        tc = nd.new("ShaderNodeTexCoord")
        g = nd.new("ShaderNodeVectorMath", operation="SCALE")
        sub = nd.new("ShaderNodeVectorMath", operation="SUBTRACT")
        nd.l.new(tc.outputs["Generated"], sub.inputs[0])
        sub.inputs[1].default_value = (0.5, 0.5, 0.5)
        nd.l.new(sub.outputs[0], g.inputs[0])
        g.inputs["Scale"].default_value = 2.0
        ln = nd.new("ShaderNodeVectorMath", operation="LENGTH")
        nd.l.new(g.outputs[0], ln.inputs[0])
        fall = nd.math("SUBTRACT", 1.0, ln.outputs["Value"], clamp=True)
        fall = nd.math("POWER", fall, 1.3)
        d = fall if d is None else nd.math("MULTIPLY", d, fall)
    if d is None:
        nd.set(vol, "Density", density)
    else:
        nd.set(vol, "Density", nd.math("MULTIPLY", d, density))
        if emission:
            nd.set(vol, "Emission Strength", nd.math("MULTIPLY", d, emission))
    if emission and d is None:
        nd.set(vol, "Emission Strength", emission)
    nd.l.new(vol.outputs[0], out.inputs["Volume"])
    return mat


def volume_box(name, size, loc, mat, col, rot=(0, 0, 0)):
    o = e2f.box(name, size, loc, col, mat, bevel=0)
    o.rotation_euler = rot
    o.visible_shadow = True
    return o


def haze(col, density=0.00035, color=(0.8, 0.86, 1.0)):
    """Thin air haze over the whole complex: gives distance, and at night shows the floodlight beams."""
    return volume_box("haze", (9000, 9000, 420), (0, -400, 208), mat_volume("haze", density, color, aniso=0.55), col)


def mat_ghost(name="ghost", color=(0.45, 0.85, 1.0), strength=5.0):
    """A glowing outline of something that is gone: bright on the edges, clear in the middle."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.35})
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color), "Strength": strength})
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("ADD", nd.math("POWER", lw.outputs["Facing"], 1.6), 0.05), mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def ghostify(objs, mat):
    for o in objs:
        for c in [o] + list(o.children_recursive):
            if c.type == "MESH":
                c.data.materials.clear()
                c.data.materials.append(mat)
                for poly in c.data.polygons:
                    poly.material_index = 0
                c.visible_shadow = False


# ----------------------------------------------------------------------------- dressing shared by every state


def dressing(pad, burnt=False):
    col, M = pad["col"], pad["M"]
    yellow = e2f.mat_plain("line_yellow", (0.45, 0.33, 0.03), rough=0.6)
    shed = P.mat_siding("shed_siding", (0.50, 0.50, 0.47))
    # painted lines round the apron and along the road
    for (sx, sy, x, y) in ((236, 0.5, -10, 108), (236, 0.5, -10, -108), (0.5, 216, 108, 0), (0.5, 216, -128, 0)):
        e2f.box(f"line_{x}_{y}", (sx, sy, 0.02), (x, y, 0.04), col, yellow, bevel=0)
    for sy in (-11.5, 11.5):
        e2f.box(f"road_line_{sy}", (420, 0.4, 0.02), (300, sy, 0.06), col, yellow, bevel=0)
    # equipment buildings, a pond, dirt tracks
    for i, (x, y, sx, sy, h) in enumerate(((85, -92, 22, 12, 6), (-112, 92, 18, 10, 5), (62, 96, 14, 9, 4.5), (-100, -20, 10, 8, 4))):
        e2f.box(f"shed_{i}", (sx, sy, h), (x, y, h / 2), col, shed, bevel=0.05)
        e2f.box(f"shed_roof_{i}", (sx + 0.8, sy + 0.8, 0.3), (x, y, h + 0.15), col, M["roof"], bevel=0)
    e2f.box("pond", (150, 70, 0.3), (210, -230, -0.02), col, M["sea"], bevel=0)
    e2f.box("track_a", (9, 520, 0.3), (160, 250, 0.0), col, e2f.mat_plain("dirt", (0.13, 0.11, 0.08), rough=0.95), bevel=0)
    e2f.box("track_b", (900, 9, 0.3), (540, 330, 0.0), col, bpy.data.materials["dirt"], bevel=0)
    # fence round the apron
    posts = []
    for x in range(-150, 131, 12):
        for y in (-128, 128):
            posts.append(((x, y, 0), (x, y, 2.6), 0.14))
    for y in range(-128, 129, 12):
        for x in (-150, 130):
            if abs(y) > 16 or x < 0:
                posts.append(((x, y, 0), (x, y, 2.6), 0.14))
    for z in (1.2, 2.5):
        posts += [((-150, -128, z), (130, -128, z), 0.06), ((-150, 128, z), (130, 128, z), 0.06), ((-150, -128, z), (-150, 128, z), 0.06)]
    P.bars("fence", posts, col, M["mast"])
    # tower floors and a clad side, water nozzles on the deck, pipes along the trench
    tm = M["tower"]
    for z in range(12, 108, 12):
        e2f.box(f"tower_floor_{z}", (10.2, 10.2, 0.25), (-17.0, 0, z), col, tm, bevel=0)
    e2f.box("tower_clad", (0.2, 9.6, 96), (-22.3, 0, 54), col, tm, bevel=0)
    noz = []
    for k in range(6):
        a = math.radians(30 + 60 * k)
        b = Vector((8.6 * math.cos(a), 8.6 * math.sin(a), DECK_Z))
        noz.append((b, b + Vector((0, 0, 3.2)), 0.45))
        noz.append((b + Vector((0, 0, 3.2)), b + Vector((-1.4 * math.cos(a), -1.4 * math.sin(a), 4.0)), 0.35))
    P.bars("water_nozzles", noz, col, M["steel"])
    P.bars("trench_pipes", [((9.8, -12, 3.2), (9.8, -80, 3.2), 0.5), ((-9.8, -12, 2.6), (-9.8, -80, 2.6), 0.4)], col, M["mast"])
    # scrub: thousands of low bushes, so the ground is not a flat card at eye level
    rnd = random.Random(7)
    tb = bmesh.new()
    bmesh.ops.create_icosphere(tb, subdivisions=1, radius=1.0)
    tv = [v.co.copy() for v in tb.verts]
    tf = [tuple(v.index for v in f.verts) for f in tb.faces]
    tb.free()
    verts, faces = [], []
    for _ in range(30000):
        x, y = rnd.uniform(-900, 1100), rnd.uniform(-370, 900)
        if -160 < x < 140 and -135 < y < 135 or (120 < x < 620 and abs(y) < 60) or (-166 < x < -134 and -360 < y < -50):
            continue
        r = rnd.uniform(0.25, 0.8) * (1.6 if rnd.random() < 0.06 else 1.0)
        sy, sz = r * rnd.uniform(0.7, 1.3), r * rnd.uniform(0.45, 0.8)
        n = len(verts)
        verts.extend((x + v.x * r, y + v.y * sy, r * 0.18 + v.z * sz) for v in tv)
        faces.extend((n + i, n + j, n + k) for i, j, k in tf)
    bush_mat, nd, bsdf = e2f.material("bush", Roughness=0.9)
    nd.set(bsdf, "Base Color", nd.ramp(nd.noise(0.02, 4.0, 0.6, e2f.object_coords(nd)), [(0.35, e2f.rgba(0.010, 0.020, 0.006)), (0.65, e2f.rgba(0.030, 0.045, 0.014))]))
    me = bpy.data.meshes.new("scrub")
    me.from_pydata(verts, [], faces)
    me.materials.append(bush_mat)
    for poly in me.polygons:
        poly.use_smooth = True
    e2f.link(bpy.data.objects.new("scrub", me), col)


# ----------------------------------------------------------------------------- state extras


def night_vapor(pad):
    """Cold vapor drifting off the tanks and along the ground."""
    col = pad["col"]
    m = mat_volume("vapor", 0.045, (0.95, 0.97, 1.0), noise=0.11, detail=6.0, ball=True, cut=0.42)
    volume_box("vapor_low", (70, 46, 14), (14, 4, 7.5), m, col)
    m2 = mat_volume("vapor_vent", 0.05, (0.95, 0.97, 1.0), noise=0.16, detail=6.0, ball=True, cut=0.40, stretch=(1, 1, 0.5))
    volume_box("vapor_vent_a", (34, 14, 12), (17, 2, 60), m2, col, rot=(0, math.radians(-12), 0))
    volume_box("vapor_vent_b", (26, 12, 9), (13, -2, 84), m2, col, rot=(0, math.radians(-10), 0))


def hotfire(pad):
    """Seven engines burning against the deflector, steam pouring out of the trench toward the sea."""
    col = pad["col"]
    flame, _ = e2f.mat_emission("flame", (0.62, 0.78, 1.0), 40.0)
    core, _ = e2f.mat_emission("flame_core", (1.0, 0.93, 0.80), 160.0)
    spots = [(0.0, 0.0)] + [(2.42 * math.cos(math.radians(a)), 2.42 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    for i, (x, y) in enumerate(spots):
        P.vlathe(f"flame_{i}", [(-2.4, 0.0), (-2.4, 0.86), (-3.6, 1.02), (-5.6, 0.85), (-7.6, 1.0), (-9.8, 0.7), (-9.8, 0.0)], 32, col, [flame], loc=(x, y, DECK_Z - 0.25))
        P.vlathe(f"flame_core_{i}", [(-2.2, 0.0), (-2.2, 0.45), (-5.0, 0.30), (-8.0, 0.12), (-8.0, 0.0)], 24, col, [core], loc=(x, y, DECK_Z - 0.25))
    for name, loc, power, color, rad in (("fire_key", (0, -3, 1.6), 1.2e6, (1.0, 0.72, 0.42), 4.0), ("fire_trench", (0, -24, 2.5), 2.5e6, (1.0, 0.62, 0.30), 5.0),
                                         ("fire_far", (0, -120, 16.0), 3.0e6, (1.0, 0.66, 0.36), 12.0)):
        li = bpy.data.lights.new(name, "POINT")
        li.energy, li.color, li.shadow_soft_size = power, color, rad
        o = bpy.data.objects.new(name, li)
        o.location = loc
        e2f.link(o, col)
    steam = mat_volume("steam", 0.14, (1.0, 0.98, 0.95), noise=0.030, detail=7.0, ball=True, cut=0.30, emission=0.0)
    volume_box("steam_trench", (300, 330, 170), (0, -235, 78), steam, col)
    steam2 = mat_volume("steam_mount", 0.02, (1.0, 0.98, 0.95), noise=0.05, detail=7.0, ball=True, cut=0.40)
    volume_box("steam_mount", (60, 50, 30), (0, -22, 13), steam2, col)


def mat_glow(name, color, strength, power=2.0):
    """A soft ball of light: bright where you look through its middle, fading to nothing at its edge."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    core = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), power)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color), "Strength": strength})
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(core, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def glow_ball(name, loc, radius, mat, col, squash=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    o = e2f._finish(name, bm, col, 180, 0.0, [mat])
    o.location = loc
    o.scale = (radius, radius, radius * squash)
    o.visible_shadow = False
    return o


def fireball(pad):
    """The explosion as people saw it from across the water: no detail, only light."""
    col = pad["col"]
    rnd = random.Random(3)
    outer = mat_glow("fire_outer", (1.0, 0.26, 0.04), 1.6, 3.0)
    mid = mat_glow("fire_mid", (1.0, 0.50, 0.12), 5.0, 2.6)
    hot = mat_glow("fire_hot", (1.0, 0.84, 0.50), 40.0, 2.0)
    glow_ball("fire_0", (0, 0, 105), 150, outer, col, 1.2)
    for i in range(7):
        a = rnd.uniform(0, 6.28)
        glow_ball(f"fire_lobe_{i}", (70 * math.cos(a), 70 * math.sin(a), rnd.uniform(40, 230)), rnd.uniform(45, 85), outer, col)
    glow_ball("fire_1", (0, 0, 85), 85, mid, col, 1.25)
    glow_ball("fire_2", (6, 0, 55), 55, hot, col, 1.25)
    li = bpy.data.lights.new("blast", "POINT")
    li.energy, li.color, li.shadow_soft_size = 5.0e7, (1.0, 0.58, 0.26), 60.0
    o = bpy.data.objects.new("blast", li)
    o.location = (0, 0, 120)
    e2f.link(o, col)


def after_smoke(pad):
    col = pad["col"]
    m = mat_volume("smoke", 0.022, (0.035, 0.033, 0.032), noise=0.022, detail=7.0, ball=True, cut=0.34, stretch=(1, 1, 0.45))
    volume_box("smoke", (150, 150, 620), (40, -30, 300), m, col, rot=(math.radians(8), math.radians(10), 0))
    m2 = mat_volume("smoke_low", 0.012, (0.05, 0.05, 0.05), noise=0.03, detail=6.0, ball=True, cut=0.38)
    volume_box("smoke_low", (260, 220, 40), (10, -10, 20), m2, col)


def ghosts(pad):
    """What was lost, as glowing outlines where it stood: the rocket, the lightning tower, the transporter-erector."""
    col = e2f.collection("ghosts")
    M = pad["M"]
    g = mat_ghost()
    rk = P.build_rocket(col, M)
    LX, LY, LH = -58.0, 46.0, 150.0

    def tri(z):
        s = 5.5 * (1 - z / LH) + 1.0
        return [Vector((LX + s * math.cos(a), LY + s * math.sin(a), z)) for a in (math.radians(90), math.radians(210), math.radians(330))]

    lt = P.lattice("ghost_lightning", tri, 0.0, LH, 7.5, 0.42, col, g)
    th = math.radians(14)
    arm = e2f.empty("ghost_arm", tuple(P.HINGE), col)
    arm.rotation_euler = (0, th, 0)
    sb = P.lattice("ghost_strongback", lambda z: [Vector((x, y, z)) for x, y in ((-5.0, -2.6), (-1.0, -2.6), (-1.0, 2.6), (-5.0, 2.6))], 1.0, 80.0, 5.0, 0.5, col, g)
    sb.parent = arm
    segs = []
    for x in range(12, 92, 10):
        for sy in (-1, 1):
            segs.append(((x, sy * 5.0, 0.6), (x, sy * 5.0, DECK_Z + 0.4), 0.9))
        segs.append(((x, -5.0, DECK_Z + 0.4), (x, 5.0, DECK_Z + 0.4), 0.7))
    for sy in (-1, 1):
        segs.append(((10, sy * 5.0, DECK_Z + 0.4), (94, sy * 5.0, DECK_Z + 0.4), 1.0))
    car = P.bars("ghost_carriage", segs, col, g)
    ghostify([rk, lt, sb, car], g)
    return col


def boom(name, a, b, w, col, mat, bays=14):
    """A lattice crane boom from a to b."""
    a, b = Vector(a), Vector(b)
    z = (b - a).normalized()
    x = z.cross(Vector((0, 0, 1))).normalized() * (w / 2)
    y = z.cross(x).normalized() * (w / 2)
    segs = []
    corners = [x + y, x - y, -x - y, -x + y]
    for c in corners:
        segs.append((a + c, b + c * 0.45, 0.42))
    for k in range(bays):
        t0, t1 = k / bays, (k + 1) / bays
        for i in range(4):
            c0, c1 = corners[i], corners[(i + 1) % 4]
            s0, s1 = 1 - 0.55 * t0, 1 - 0.55 * t1
            segs.append((a + (b - a) * t0 + c0 * s0, a + (b - a) * t1 + c1 * s1, 0.22))
    return P.bars(name, segs, col, mat)


def rebuild(pad):
    """The new way to work: no transporter-erector. A crane stands the rocket up; new tower steel goes in."""
    col, M = pad["col"], pad["M"]
    crane_paint = e2f.mat_paint("crane_paint", (0.55, 0.30, 0.03), rough=0.5, wear=0.5)
    new_steel = e2f.mat_plain("new_steel", (0.42, 0.20, 0.10), rough=0.6, metallic=0.3)
    tilt = math.radians(42)
    piv = Vector((16.0, 0.0, 5.2))
    rk = P.build_rocket(col, M, fairing=False)
    rk.location = piv
    rk.rotation_euler = (0, tilt, 0)
    hook = piv + Vector((math.sin(tilt), 0, math.cos(tilt))) * 70.0 + Vector((-math.cos(tilt), 0, math.sin(tilt))) * 3.6
    # tail cradle and a low wheeled transporter under where the rocket lay
    segs = [((12, -4.2, 0.4), (20, -4.2, 0.4), 1.0), ((12, 4.2, 0.4), (20, 4.2, 0.4), 1.0), ((14, -4.2, 0.4), (16, -3.4, 4.2), 0.8), ((14, 4.2, 0.4), (16, 3.4, 4.2), 0.8),
            ((18, -4.2, 0.4), (16, -3.4, 4.2), 0.8), ((18, 4.2, 0.4), (16, 3.4, 4.2), 0.8), ((16, -3.6, 4.2), (16, 3.6, 4.2), 1.0)]
    P.bars("tail_cradle", segs, col, crane_paint)
    e2f.box("transporter_bed", (62, 8.5, 1.3), (62, 0, 1.75), col, M["erector"], bevel=0.05)
    wheels = [((x, sy * 3.3, 0.55), (x, sy * 4.5, 0.55), 1.1) for x in range(34, 92, 4) for sy in (-1, 1)]
    P.bars("transporter_wheels", wheels, col, M["soot"])
    for x in (44, 62, 80):
        e2f.box(f"cradle_{x}", (2.4, 7.4, 2.6), (x, 0, 3.7), col, crane_paint, bevel=0.05)
    # the crane
    base = Vector((64.0, 46.0, 0.0))
    tip = Vector((hook.x, hook.y + 1.5, hook.z + 46.0))
    e2f.box("crane_tracks_a", (16, 2.6, 2.2), (base.x, base.y - 5.5, 1.1), col, M["soot"], bevel=0.1)
    e2f.box("crane_tracks_b", (16, 2.6, 2.2), (base.x, base.y + 5.5, 1.1), col, M["soot"], bevel=0.1)
    e2f.box("crane_body", (13, 9, 4.2), (base.x, base.y + 1.0, 4.4), col, crane_paint, bevel=0.1)
    e2f.box("crane_weight", (4.5, 9.5, 5.0), (base.x, base.y + 8.5, 5.2), col, M["soot"], bevel=0.1)
    boom("crane_boom", base + Vector((0, -3, 5.5)), tip, 4.6, col, crane_paint)
    mast_top = base + Vector((0, 16, 44))
    boom("crane_mast", base + Vector((0, 4, 6.0)), mast_top, 3.2, col, crane_paint, bays=8)
    P.bars("crane_lines", [(mast_top, tip, 0.16), (mast_top, base + Vector((0, 9.5, 7.5)), 0.16), (tip, hook + Vector((0, 0, 5.0)), 0.14), (tip + Vector((0.6, 0, 0)), hook + Vector((0.6, 0, 5.0)), 0.14)], col, M["soot"])
    e2f.box("crane_block", (1.6, 1.6, 2.4), tuple(hook + Vector((0.3, 0, 4.0))), col, crane_paint, bevel=0.1)
    P.bars("lift_sling", [(hook + Vector((0.3, 0, 2.8)), hook + Vector((0, -3.3, -1.5)), 0.2), (hook + Vector((0.3, 0, 2.8)), hook + Vector((0, 3.3, -1.5)), 0.2)], col, M["steel"])
    # new steel: a fresh lightning tower half built, sections waiting on the ground
    LX, LY = -58.0, 46.0

    def tri(z):
        s = 5.5 * (1 - z / 150.0) + 1.0
        return [Vector((LX + s * math.cos(a), LY + s * math.sin(a), z)) for a in (math.radians(90), math.radians(210), math.radians(330))]

    P.lattice("new_lightning", tri, 0.0, 67.5, 7.5, 0.42, col, new_steel)
    for i in range(3):
        sec = P.lattice(f"tower_section_{i}", lambda z: [Vector((sx * 2.6, sy * 2.6, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.0, 12.0, 4.0, 0.45, col, new_steel)
        sec.rotation_euler = (0, math.pi / 2, 0)
        sec.location = (-70 + i * 2.0, -48 - i * 9.0, 3.0)
    return rk


def hangar_inside(pad):
    """Inside the integration building, roof cut away: the booster that had flown twice and three upper stages."""
    col, M = pad["col"], pad["M"]
    HX = 470.0
    sooty = P.mat_hull("hull_flown", (0.62, 0.61, 0.58), soot=0.45)
    cradle = e2f.mat_paint("cradle_paint", (0.45, 0.33, 0.04), rough=0.5, wear=0.6)
    # the booster, lying on its side
    b = e2f.empty("flown_booster", (HX + 30, -16, 6.2), col)
    b.rotation_euler = (0, math.pi / 2, 0)
    P.vlathe("flown_stage1", [(0.0, 0.0), (0.0, R + 0.25), (1.2, R + 0.25), (2.2, R), (7.0, R), (52.0, R), (57.6, R), (57.6, 0.0)],
             96, col, [sooty, M["dark"]], [1, 1, 1, 1, 0, 1, 1, 1], parent=b)
    bell = [(0.55, 0.0), (0.55, 0.42), (0.20, 0.36), (-0.30, 0.50), (-1.00, 0.76), (-1.70, 0.92), (-2.30, 0.98), (-2.30, 0.93), (-1.70, 0.87), (-1.00, 0.71), (-0.30, 0.45), (0.20, 0.30), (0.45, 0.0)]
    for i, (x, y) in enumerate([(0.0, 0.0)] + [(2.42 * math.cos(math.radians(a)), 2.42 * math.sin(math.radians(a))) for a in range(0, 360, 60)]):
        P.vlathe(f"flown_bell_{i}", bell, 48, col, [M["bell"]], loc=(x, y, -0.25), parent=b)
    for x in (HX + 38, HX + 60, HX + 80):
        e2f.box(f"booster_cradle_{x}", (2.2, 8.0, 3.0), (x, -16, 1.6), col, cradle, bevel=0.05)
    # three upper stages
    for i in range(3):
        u = e2f.empty(f"upper_{i}", (HX + 34 + i * 30, 17, 5.4), col)
        u.rotation_euler = (0, math.pi / 2, 0)
        P.vlathe(f"upper_body_{i}", [(0.0, 0.0), (0.0, R), (16.0, R), (16.4, R - 0.4), (16.4, 0.0)], 96, col, [M["white"]], parent=u)
        P.vlathe(f"upper_bell_{i}", [(0.3, 0.0), (0.3, 0.5), (-0.6, 0.7), (-2.2, 1.5), (-3.4, 1.8), (-3.4, 1.72), (-2.2, 1.42), (-0.6, 0.62), (0.1, 0.0)], 48, col, [M["bell"]], parent=u)
        for dx in (4, 12):
            e2f.box(f"upper_cradle_{i}_{dx}", (1.6, 7.4, 2.2), (HX + 34 + i * 30 + dx, 17, 1.2), col, cradle, bevel=0.05)
    # work platforms, floor lines, lights
    P.bars("hangar_rails", [((HX + 4, -24, 0.35), (HX + 126, -24, 0.35), 0.3), ((HX + 4, -8, 0.35), (HX + 126, -8, 0.35), 0.3)], col, M["steel"])
    for i, x in enumerate((HX + 25, HX + 65, HX + 105)):
        e2f.area_light(f"hangar_light_{i}", (x, 0, 33), (x, 0, 0), (26, 10), 5.0e4, (1.0, 0.96, 0.90), col)
    for i, x in enumerate((HX + 20, HX + 110)):
        e2f.box(f"stairs_{i}", (6, 3, 7), (x, -31, 3.5), col, M["mast"], bevel=0.05)


# ----------------------------------------------------------------------------- views

VIEWS = {
    "DAY": (dict(te="back"), [("aerial", (20, 0, 36), -124, 560, 215, 35, None), ("ground", (0, 0, 50), -82, 250, -46, 28, None)]),
    "DUSK": (dict(te="raise"), [("raise", (26, 0, 34), -74, 175, -31, 30, None), ("hinge", (22, 0, 9), -58, 52, 2.5, 35, None)]),
    "NIGHT": (dict(te="back"), [("hero", (4, 0, 47), -77, 265, -45.5, 28, None), ("engines", (0.0, 0.6, DECK_Z + 1.0), 90, 6.5, -4.6, 17, None),
                                ("holddown", (0, 0, DECK_Z + 1.2), -62, 21, 2.2, 32, 5.6)]),
    "HOTFIRE": (dict(te="back"), [("wide", (0, -20, 44), -70, 300, -41, 28, None)]),
    "FIREBALL": (dict(te="back", rocket=False), [("water", (0, 0, 150), 104, 2700, -146, 60, None)]),
    "AFTER": (dict(te="upright", rocket=False, lightning=False, erector=False), [("aerial", (0, 0, 40), -124, 470, 190, 35, None), ("low", (0, 0, 40), -80, 235, -37, 28, None)]),
    "REBUILD": (dict(te="upright", rocket=False, lightning=False, erector=False), [("crane", (38, 14, 46), -66, 250, -42, 28, None)]),
    "HANGAR": (dict(te="back", hangar_roof=False), [("inside", (535, 0, 6), -62, 110, 62, 30, None)]),
}


def build(state):
    opts, views = VIEWS[state]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.volume_bounces = 0
    base = {"HOTFIRE": "NIGHT", "FIREBALL": "NIGHT", "REBUILD": "DAY", "HANGAR": "DAY"}.get(state, state)
    pad = P.build_pad(base, **opts)
    dressing(pad)
    if state == "REBUILD":
        P.sky(scene, 7.0, 285, 0.42)
    elif state == "FIREBALL":
        e2f.world(scene, (0.004, 0.006, 0.014), 1.0)
    else:
        P.light_state(scene, base, pad)
    if state in ("DAY", "DUSK", "AFTER", "REBUILD", "HANGAR"):
        haze(pad["col"], 0.00007 if state != "AFTER" else 0.00022, (0.75, 0.84, 1.0))
    if state in ("NIGHT", "HOTFIRE"):
        haze(pad["col"], 0.00055, (0.85, 0.9, 1.0))
        night_vapor(pad)
    if state == "HOTFIRE":
        hotfire(pad)
    if state == "FIREBALL":
        fireball(pad)
    if state == "AFTER":
        after_smoke(pad)
        ghosts(pad)
    if state == "REBUILD":
        rebuild(pad)
    if state == "HANGAR":
        hangar_inside(pad)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, P.camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    return scene, pad


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "pad_states.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "NIGHT"
    build(STATE)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in VIEWS[STATE][1]])
