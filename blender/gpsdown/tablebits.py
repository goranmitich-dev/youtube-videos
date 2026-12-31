"""GPS Down (video 17, photoreal remake), set TABLE: the small models of the TABLE shots, on New Glenn's model table
(blender/newglenn/table.py, unchanged). Everything is procedural and generic: no people, logos or real designs.
Compact notes with sizes: out/gpsdown/r3d/briefs/api_tablebits.txt.

    import tablebits as tb
    d = tb.build_tablebits("PINCLOCK")             # the room and the state; room=False: only the models (the room exists)
    rig = tb.camera("cam", *tb.view("PINCLOCK", "pair"))      # or seq.shot_cam with the same numbers

The table top is z = 0, the camera stands on -Y (az 90 = straight in front). Every model function is
model(col, loc=(0, 0, 0), yaw=0.0, parent=None, name=...) -> dict with "root" (an empty: move, turn, scale it).
Every set_...() function takes frame=None: with a frame it also keys what it sets, so two calls make a move.

STATES (shots), what build_tablebits returns, and how it is animated
  GUESS (10)      plant, ticker, cloths [2], tags [2].   set_plant(plant, lit, frame)  set_ticker(ticker, draw, power, frame)
  SURPRISE (116)  plant, ticker, check_plant, check_ticker.   set_check(c, t, frame)  key_check(c, frame, dur=8)
  PINCLOCK (25, 40, 100)  pin, clock, lamp_pin, lamp_clock, st_pin, st_clock.   set_lamp(lamp, "green"|"amber"|"off", frame, fade=6)
                  set_pin(pin, amber, green, slide, size, frame)  set_clock(clock, hours, seconds, size, frame)  stage(d, t, frame)
  RECORD (64, 65) chart, short, frame, stack [3].   key_drop(stack[i], frame)  set_drop(stack[i], t, frame)
  THREE (68)      blocks [3].   key_drop(blocks[i], frame)
  BARS (114)      short, long.   set_bar(bar, t, frame): 0 in its slot, 1 full length
  MONTH (165)     bar, tower, plate_day, plate_month.   set_bar(bar, t, frame): 1/30 = 1 DAY, 1 = 1 MONTH
  TWINS (62)      original, copy.   set_crack(box, glow, frame)
  CORN (94)       corn.   set_corn(corn, level, frame)  key_fill(corn, a, b, 0.0, 0.58): the level, and a falling stream
  SHARES (152)    road, crane, lightbar.   set_lightbar(lightbar, left, right, frame)  key_flash(lightbar, a, b, period=10)
  EVERYDAY (186)  models {phone, tower, tractor, crane, airplane, lightbar}, satellite, threads [6].
                  set_thread(th, t, glow, frame)  key_threads(d, start, each=6, dur=18)  key_pulses(d, a, b, speed=0.6)
Things that a chapter must do itself: scene.cycles.transparent_max_bounces = 16 for BARS, MONTH, CORN and EVERYDAY
(build_tablebits sets it).

Build one state (one camera per frame), from the project folder:
  blender -b --factory-startup -P blender/gpsdown/tablebits.py -- out/gpsdown/r3d/sets/tablebits/GUESS.blend --state GUESS
The two dust cloths were simulated once and are read from blender/gpsdown/data/tablebits_cloth.npz (remake: -- --bake-cloth).
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in ("solarstorm", "newglenn", "lib"):
    _p = os.path.abspath(os.path.join(HERE, "..", _d))
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402
import track_parts as tp  # noqa: E402
from track_parts import P, bare, brass, bx, cached, multi, plate, plate_brass, set_val, turned, value, walnut  # noqa: E402

rad = math.radians
CLOTH = os.path.join(HERE, "data", "tablebits_cloth.npz")


# ----------------------------------------------------------------------------- helpers and materials


def pm(name, color, rough=0.45, metallic=0.0, emission=0.0, **kw):
    return cached("tb_" + name, lambda: e2f.mat_plain("tb_" + name, color, rough, metallic, emission, **kw))


def enamel(name, color, rough=0.34, coat=0.3):
    return cached("tb_" + name, lambda: tm.mat_enamel("tb_" + name, color, rough=rough, coat=coat))


def flock(name, a, b, c, scale=90.0, bump=0.3):
    return cached("tb_" + name, lambda: tm.mat_flock("tb_" + name, [(0.32, e2f.rgba(*a)), (0.5, e2f.rgba(*b)), (0.70, e2f.rgba(*c))], scale=scale, bump=bump))


def grass():
    return flock("grass", (0.030, 0.060, 0.016), (0.062, 0.105, 0.028), (0.125, 0.150, 0.055), 120.0, 0.5)


def asphalt():
    return flock("asphalt", (0.035, 0.036, 0.038), (0.050, 0.051, 0.054), (0.075, 0.076, 0.078), 200.0, 0.2)


def concrete():
    return flock("concrete", (0.34, 0.335, 0.32), (0.42, 0.415, 0.40), (0.50, 0.495, 0.48), 60.0, 0.08)


def beech():
    return cached("tb_beech", lambda: tm.mat_wood("tb_beech", (0.36, 0.235, 0.125), (0.56, 0.405, 0.245), rough=0.48, coat=0.12, grain=1.6))


def amber_wood():
    return cached("tb_amber_wood", lambda: tm.mat_wood("tb_amber_wood", (0.44, 0.155, 0.012), (0.66, 0.285, 0.028), rough=0.42, coat=0.2, grain=1.6))


def dark_glass():
    return pm("dark_glass", (0.010, 0.013, 0.018), 0.07, **{"Coat Weight": 1.0, "Coat Roughness": 0.02})


def _k(o, path, frame, index=-1):
    if frame is not None:
        o.keyframe_insert(path, frame=frame, index=index)


def _hide(objs, hidden, frame=None):
    for o in objs:
        o.hide_render = hidden
        o.hide_viewport = hidden
        if frame is not None:
            for path in ("hide_render", "hide_viewport"):
                o.keyframe_insert(path, frame=frame)


def _val(mat, name):
    return mat.node_tree.nodes[name].outputs[0].default_value


def _seq():
    """This video's seq.py (the chapter has it already; a test build loads it from this folder)."""
    if "seq" not in sys.modules:
        sys.path.insert(0, HERE)
    import seq
    return seq


def thin_glass(name="tb_thin_glass", tint=(0.93, 0.97, 0.965), k=1.0):
    """A pane without refraction: clear, with a Fresnel reflection. Cheap, and never goes black."""
    def make():
        mat, nd, out = bare(name)
        lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
        tr = nd.new("ShaderNodeBsdfTransparent", inputs={"Color": e2f.rgba(*tint)})
        gl = nd.new("ShaderNodeBsdfAnisotropic", inputs={"Roughness": 0.03})
        mix = nd.new("ShaderNodeMixShader")
        nd.l.new(nd.math("MULTIPLY", nd.math("ADD", 0.045, nd.math("MULTIPLY", nd.math("POWER", lw.outputs["Facing"], 4.5), 0.75)), k, clamp=True), mix.inputs[0])
        nd.l.new(tr.outputs[0], mix.inputs[1])
        nd.l.new(gl.outputs[0], mix.inputs[2])
        nd.l.new(mix.outputs[0], out.inputs["Surface"])
        return mat
    return cached(name, make)


def clip(mat, ref, axis="X", keep="GREATER_THAN", name=None, more=()):
    """A copy of `mat` that is there only where the empty `ref`'s own coordinate `axis` is > 0 (or < 0).
    more: further (ref, axis, keep) tests."""
    mat = mat.copy()
    if name:
        mat.name = name
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    fac = None
    for rf, ax, kp in ((ref, axis, keep),) + tuple(more):
        tc = nd.new("ShaderNodeTexCoord")
        tc.object = rf
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(tc.outputs["Object"], sep.inputs[0])
        t = nd.math(kp, sep.outputs[ax], 0.0)
        fac = t if fac is None else nd.math("MULTIPLY", fac, t)
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(fac, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(src, mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def bm_rod(bm, a, b, r, seg=8, r1=None):
    """A round bar from a to b, into a bmesh."""
    a, b = Vector(a), Vector(b)
    q = (b - a).to_track_quat("Z", "Y").to_matrix()
    ra, rb = [], []
    for k in range(seg):
        c = Vector((math.cos(2 * math.pi * k / seg), math.sin(2 * math.pi * k / seg), 0))
        ra.append(bm.verts.new(a + q @ (c * r)))
        rb.append(bm.verts.new(b + q @ (c * (r if r1 is None else r1))))
    bm.faces.new(list(reversed(ra)))
    bm.faces.new(rb)
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new((ra[k], ra[j], rb[j], rb[k]))


def rods(name, items, col, mat, parent, seg=8):
    """Many round bars [(a, b, r), ...] as one mesh."""
    def build(bm):
        for a, b, r in items:
            bm_rod(bm, a, b, r, seg)
    return multi(name, build, col, mat, parent, 40)


def boxes(name, items, col, mat, parent, bevel=0.0):
    """Many boxes [(size, center), ...] as one mesh."""
    bm = bmesh.new()
    for (sx, sy, sz), (x, y, z) in items:
        tp.bm_box(bm, x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z - sz / 2, z + sz / 2)
    return P(e2f._finish(name, bm, col, 40, bevel, [mat]), parent)


def xz_solid(name, pts, y0, y1, col, mat, parent=None, bevel=0.0006):
    """Extrude a closed (x, z) outline along Y."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    return P(e2f._finish(name, bm, col, 40, bevel, [mat]), parent)


def disc_y(name, prof, col, mats, parent, loc=(0, 0, 0), seg=64, edge_mats=None):
    """Revolve an (x, r) profile around the axis that points at the camera (+x of the profile = -Y)."""
    o = e2f.lathe(name, prof, seg, col, mats, edge_mats=edge_mats)
    o.rotation_euler = (0, 0, -math.pi / 2)
    o.location = loc
    return P(o, parent)


def board(col, parent, name, w, d, h=0.018, inlay=True, loc=(0, 0, 0)):
    """A walnut base board with a brass line around its edge; its top is at h."""
    x, y, z = loc
    bx(name + "_board", (w, d, h), (x, y, z + h / 2), col, walnut(), parent, 0.0025)
    if inlay:
        t = 0.0007
        boxes(name + "_line", [((w + t, d + t, 0.0022), (x, y, z + h * 0.62))], col, brass(), parent)
    return z + h


def plinth(col, parent, name, w=0.20, d=0.17, h=0.050, loc=(0, 0, 0)):
    """A low walnut plinth on a dark foot, with a brass line. Its top is at h."""
    x, y, z = loc
    bx(name + "_foot", (w - 0.012, d - 0.012, 0.006), (x, y, z + 0.003), col, tm.mats()["matte_black"], parent, 0)
    bx(name + "_block", (w, d, h - 0.005), (x, y, z + 0.005 + (h - 0.005) / 2), col, walnut(), parent, 0.003)
    boxes(name + "_line", [((w + 0.0008, d + 0.0008, 0.0016), (x, y, z + h - 0.008))], col, brass(), parent)
    return z + h


def tree(col, parent, name, loc, h=0.022, seed=0):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=h * 0.34)
    for v in bm.verts:
        k = 1 + 0.32 * noise.noise(v.co * (90 / (h / 0.022)) + Vector((seed * 7.1, 0, 0)))
        v.co = Vector((v.co.x * k, v.co.y * k, v.co.z * k * 1.2 + h * 0.66))
    o = P(e2f._finish(name, bm, col, 60, 0.0, [grass()]), parent)
    o.location, o.rotation_euler = loc, (0, 0, rnd.uniform(0, 6))
    t = tm.cyl(name + "_trunk", h * 0.045, 0, h * 0.45, col, pm("trunk", (0.06, 0.040, 0.025), 0.9), loc=loc, seg=8, parent=parent)
    return o, t


# ----------------------------------------------------------------------------- GUESS, SURPRISE


def power_plant(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="plant", steam=True):
    """Cooling tower, banded stack, turbine hall, a pylon with wires. 0.34 x 0.21, 0.19 tall. "lit" lights the windows."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    z = board(col, r, name, 0.34, 0.21)
    bx(name + "_ground", (0.326, 0.196, 0.003), (0, 0, z + 0.0015), col, grass(), r, 0.0008)
    z += 0.003
    bx(name + "_apron", (0.235, 0.150, 0.0012), (-0.030, -0.010, z + 0.0006), col, concrete(), r, 0.0003)
    z += 0.0012
    # the cooling tower: a hyperbolic shell on short raking columns
    H, y0 = 0.118, 0.018
    ctr = (-0.090, y0, 0)

    def rr(t):
        return 0.0315 * math.sqrt(1 + ((t - 0.74) / 0.55) ** 2)
    ts = [i / 26 for i in range(27)]
    prof = [(z + 0.010 + H * t, rr(t)) for t in ts] + [(z + 0.010 + H * t, rr(t) - 0.0018) for t in reversed(ts)]
    conc = cached("tb_shell", _mat_shell)
    tm.vlathe(name + "_tower", prof, 96, col, [conc], loc=ctr, parent=r)
    tm.tube(name + "_lip", rr(1) - 0.0022, rr(1) + 0.0012, z + 0.010 + H - 0.0016, z + 0.0115 + H, col, conc, loc=ctr, seg=96, parent=r)
    legs = []
    n = 26
    for i in range(n):
        for s in (-1, 1):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 0.5 * s) / n
            R = rr(0) - 0.001
            legs.append(((ctr[0] + (R + 0.003) * math.cos(a), y0 + (R + 0.003) * math.sin(a), z), (ctr[0] + R * math.cos(b), y0 + R * math.sin(b), z + 0.0115), 0.0008))
    rods(name + "_legs", legs, col, concrete(), r, 6)
    tm.cyl(name + "_basin", rr(0) + 0.007, z, z + 0.0022, col, concrete(), loc=ctr, seg=72, parent=r)
    # the turbine hall: two volumes, a roof monitor, window strips, doors
    wall, trim = enamel("hall_wall", (0.46, 0.475, 0.48), 0.5, 0.05), enamel("hall_trim", (0.10, 0.155, 0.20), 0.45, 0.1)
    lit = cached("tb_lit", lambda: _mat_lit("tb_lit", (1.0, 0.72, 0.36), 2.4))
    hx, hy = 0.022, -0.008
    bx(name + "_hall", (0.112, 0.060, 0.044), (hx, hy, z + 0.022), col, wall, r, 0.0008)
    bx(name + "_hallroof", (0.115, 0.063, 0.0028), (hx, hy, z + 0.0454), col, trim, r, 0.0005)
    bx(name + "_monitor", (0.090, 0.018, 0.0085), (hx, hy, z + 0.051), col, wall, r, 0.0006)
    bx(name + "_monroof", (0.093, 0.021, 0.0016), (hx, hy, z + 0.0560), col, trim, r, 0.0003)
    bx(name + "_boiler", (0.044, 0.050, 0.072), (hx + 0.036, hy + 0.053, z + 0.036), col, wall, r, 0.0008)
    bx(name + "_boilerroof", (0.047, 0.053, 0.0028), (hx + 0.036, hy + 0.053, z + 0.0734), col, trim, r, 0.0005)
    fy = hy - 0.030
    boxes(name + "_win", [((0.0068, 0.0010, 0.0125), (hx - 0.0475 + i * 0.0095, fy - 0.0002, z + 0.0315)) for i in range(11)], col, lit, r)
    boxes(name + "_mullion", [((0.0075, 0.0012, 0.0007), (hx - 0.0475 + i * 0.0095, fy - 0.0004, z + 0.0315)) for i in range(11)]
          + [((0.110, 0.0016, 0.0012), (hx, fy - 0.0004, z + q)) for q in (0.0243, 0.0387)], col, trim, r)
    boxes(name + "_door", [((0.0125, 0.0014, 0.0165), (hx - 0.034 + i * 0.034, fy - 0.0002, z + 0.0083)) for i in range(3)], col, trim, r)
    boxes(name + "_win2", [((0.0010, 0.0060, 0.0125), (hx - 0.0565, hy - 0.020 + i * 0.010, z + 0.0315)) for i in range(5)], col, lit, r)
    boxes(name + "_vents", [((0.006, 0.006, 0.0042), (hx - 0.036 + i * 0.024, hy + 0.0195, z + 0.0485)) for i in range(4)], col, m["alu"], r, 0.0005)
    # the stack, white with red bands, a ladder rail
    sx, sy, sh = hx - 0.012, hy + 0.058, 0.158
    rs = lambda t: 0.0074 - 0.0026 * t  # noqa: E731
    red, white = enamel("band_red", (0.36, 0.030, 0.020), 0.4, 0.15), enamel("band_white", (0.62, 0.61, 0.58), 0.4, 0.15)
    cuts = [0, 0.52, 0.64, 0.76, 0.88, 1.0]
    for i in range(5):
        a, b = cuts[i], cuts[i + 1]
        tm.vlathe(f"{name}_stack{i}", [(z + sh * a, 0), (z + sh * a, rs(a)), (z + sh * b, rs(b)), (z + sh * b, 0)], 40, col, [red if i % 2 else (white if i else concrete())], loc=(sx, sy, 0), parent=r)
    tm.tube(name + "_stackring", rs(1) - 0.0002, rs(1) + 0.0012, z + sh - 0.003, z + sh - 0.0015, col, m["alu"], loc=(sx, sy, 0), parent=r)
    tm.cyl(name + "_stacksoot", rs(1) * 0.75, z + sh, z + sh + 0.0002, col, m["ink"], loc=(sx, sy, 0), parent=r)
    # pipes from the hall to the tower
    rods(name + "_pipes", [((-0.060, y0 - 0.012 + q, z + 0.0035), (hx - 0.056, y0 - 0.012 + q, z + 0.0035), 0.0020) for q in (0, 0.0062)], col, m["alu"], r, 12)
    # a pylon and its wires
    for i, px in enumerate((0.105, 0.150)):
        pylon(col, r, f"{name}_pylon{i}", (px, 0.050 - i * 0.055, z), 0.095)
    a, b = Vector((0.105, 0.050, z)), Vector((0.150, -0.005, z))
    for j, (o, h) in enumerate(PYLON_TIPS):
        for s in (-1, 1):
            tm.string(f"{name}_line{j}{s}", a + Vector((s * o * 0.095, 0, h * 0.095)), b + Vector((s * o * 0.095, 0, h * 0.095)), col, m["dark_steel"], 0.004, 0.00022, r)
    for i, q in enumerate(((-0.150, -0.075), (-0.134, -0.082), (0.112, -0.072), (0.128, -0.080), (0.145, -0.066), (-0.152, 0.080), (0.070, 0.084))):
        tree(col, r, f"{name}_tree{i}", (*q, z - 0.0012), 0.018 + 0.004 * (i % 3), i)
    if steam:
        wool(col, r, name + "_wool", (ctr[0], ctr[1], z + 0.010 + H), rr(1))
    set_plant({"lit": lit}, 1.0)
    return {"root": r, "lit": lit, "top": z + sh}


def set_plant(d, lit, frame=None):
    set_val(d["lit"], "lit", lit, frame)


def _mat_shell():
    """Slip-formed concrete: faint rings and rain streaks."""
    mat, nd, bsdf = e2f.material("tb_shell", Roughness=0.85)
    co = e2f.object_coords(nd)      # lathe axis = X
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    comb = nd.new("ShaderNodeCombineXYZ")
    nd.set(comb, "X", nd.math("MULTIPLY", sep.outputs["X"], 9.0))
    nd.set(comb, "Y", nd.math("MULTIPLY", sep.outputs["Y"], 210.0))
    nd.set(comb, "Z", nd.math("MULTIPLY", sep.outputs["Z"], 210.0))
    st = nd.noise(1.0, 5.0, 0.6, comb.outputs[0])
    ring = nd.math("LESS_THAN", nd.math("FRACT", nd.math("MULTIPLY", sep.outputs["X"], 150.0)), 0.10)
    c = nd.ramp(st, [(0.32, e2f.gray(0.30)), (0.52, e2f.gray(0.44)), (0.70, e2f.rgba(0.53, 0.52, 0.50))])
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", ring, 0.35), c, e2f.gray(0.27)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", nd.noise(700.0, 3.0, 0.6, co), nd.math("MULTIPLY", ring, -0.6)), 0.12, 0.0006))
    return mat


def _mat_lit(name, color, gain, key="lit"):
    """Dark window glass that lights up with the Value node `key`."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.10, **{"Base Color": e2f.rgba(0.02, 0.026, 0.034), "Emission Color": e2f.rgba(*color)})
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", value(nd, key, 1.0), gain))
    return mat


PYLON_TIPS = ((0.24, 0.66), (0.30, 0.80), (0.20, 0.93))      # (half width, height) of the arms, in pylon heights


def pylon(col, parent, name, loc, h):
    x, y, z = loc
    g = []

    def w(t):
        return h * (0.135 * (1 - t) ** 1.4 + 0.022)

    def pt(t, sx, sy):
        return (x + sx * w(t), y + sy * w(t), z + h * t)
    lv = [0, 0.2, 0.36, 0.5, 0.62, 0.73, 0.83, 0.92, 1.0]
    for a, b in zip(lv, lv[1:]):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            g.append((pt(a, sx, sy), pt(b, sx, sy), h * 0.0062))
        for s in (-1, 1):
            g += [(pt(a, -1, s), pt(b, 1, s), h * 0.0036), (pt(a, 1, s), pt(b, -1, s), h * 0.0036), (pt(a, s, -1), pt(b, s, 1), h * 0.0036), (pt(a, s, 1), pt(b, s, -1), h * 0.0036)]
    for o, t in PYLON_TIPS:
        for s in (-1, 1):
            tip = (x + s * o * h, y, z + h * (t + 0.012))
            g += [(pt(t + 0.03, 0, -1), tip, h * 0.0045), (pt(t + 0.03, 0, 1), tip, h * 0.0045), (tip, (tip[0], y, z + h * t), h * 0.007)]
    rods(name, g, col, tm.mats()["alu"], parent, 5)


def wool(col, parent, name, at, r):
    """The model maker's steam: a wisp of cotton wool standing out of the tower."""
    def make():
        mat, nd, out = bare("tb_wool")
        co = e2f.object_coords(nd)
        n = nd.noise(70.0, 8.0, 0.75, co)
        lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.35})
        df = nd.new("ShaderNodeBsdfDiffuse", inputs={"Color": e2f.gray(0.80)})
        tl = nd.new("ShaderNodeBsdfTranslucent", inputs={"Color": e2f.gray(0.80)})
        mx = nd.new("ShaderNodeMixShader", inputs={0: 0.5})
        nd.l.new(df.outputs[0], mx.inputs[1])
        nd.l.new(tl.outputs[0], mx.inputs[2])
        tr = nd.new("ShaderNodeBsdfTransparent")
        fac = nd.math("ADD", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 2.2))
        fac = nd.ramp(fac, [(0.18, e2f.gray(0)), (0.75, e2f.gray(0.92))])
        mix = nd.new("ShaderNodeMixShader")
        nd.l.new(fac, mix.inputs[0])
        nd.l.new(tr.outputs[0], mix.inputs[1])
        nd.l.new(mx.outputs[0], mix.inputs[2])
        nd.l.new(mix.outputs[0], out.inputs["Surface"])
        return mat
    mat = cached("tb_wool", make)
    for i, (dx, dz, k) in enumerate(((0, -0.006, 0.78), (0.006, 0.014, 0.72), (0.018, 0.031, 0.80), (0.036, 0.045, 0.66), (0.054, 0.054, 0.46))):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
        for v in bm.verts:
            q = v.co * 1.5 + Vector((i * 3.7, 1.1, 0))
            v.co *= r * k * (1 + 0.42 * noise.noise(q) + 0.18 * noise.noise(q * 3.1) + 0.07 * noise.noise(q * 8))
            v.co.z *= 0.82
        o = P(e2f._finish(f"{name}{i}", bm, col, 0, 0.0, [mat]), parent)
        for p in o.data.polygons:
            p.use_smooth = True
        o.location = (at[0] + dx, at[1], at[2] + dz)


def _dots(nx, ny, seed=5):
    """The picture on the ticker board: {(column, row from the bottom): color}. A rising line over three rows of marks."""
    rnd = random.Random(seed)
    G, R, A, W = (0.03, 1.0, 0.20), (1.0, 0.05, 0.03), (1.0, 0.42, 0.03), (0.55, 0.75, 1.0)
    px = {}
    rows = 13                                       # the lower rows: three stock lines, then a rule
    pts = [0.22, 0.30, 0.26, 0.42, 0.36, 0.30, 0.47, 0.55, 0.49, 0.66, 0.60, 0.74, 0.70, 0.88, 0.95]
    prev = None
    for x in range(nx):
        t = x / (nx - 1) * (len(pts) - 1)
        i = min(int(t), len(pts) - 2)
        y = int(rows + 3 + (ny - rows - 6) * (pts[i] * (1 - t + i) + pts[i + 1] * (t - i)))
        for q in range(rows + 2, y):
            if (q + x) % 2 == 0:
                px[(x, q)] = tuple(c * 0.10 for c in G)
        lo, hi = (y, y) if prev is None else (min(prev, y), max(prev, y))
        for q in range(lo, hi + 1):
            px[(x, q)] = G
        px[(x, y + 1)] = G
        prev = y
    for x in range(nx):
        px[(x, rows)] = tuple(c * 0.35 for c in W)
    for j in range(2):                              # two rows of marks: a triangle, bars like figures, again and again
        yb, x = 1 + j * 6, 1 + j * 3
        while x < nx - 14:
            up = rnd.random() < 0.6
            c = G if up else R
            for h in range(3):
                for w in range(-h, h + 1):
                    px[(x + 2 + w, yb + 1 + (2 - h if up else h))] = c
            x += 7
            for k in range(rnd.choice((3, 4))):     # figures: small 2-wide blocks of different heights
                for a in range(2):
                    for b in range(rnd.choice((3, 4, 4))):
                        px[(x + a, yb + b)] = A
                x += 3
            x += 3
    return px


def ticker_board(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="ticker"):
    """An LED board on two posts: a rising line over rows of marks. 0.30 wide, 0.215 tall. "draw" 0..1, "power" 0..1."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    z = board(col, r, name, 0.30, 0.105)
    W, H, zc = 0.284, 0.158, z + 0.118
    tilt = tm.root_at(name + "_head", (0, 0.004, zc), 0, col, r)
    tilt.rotation_euler = (rad(-5), 0, 0)
    for s in (-1, 1):
        tm.rod(f"{name}_post{s}", (s * 0.085, 0.016, z), (s * 0.085, 0.016, zc + 0.02), 0.0042, col, brass(), r, 24)
        tm.vlathe(f"{name}_collar{s}", [(z, 0), (z, 0.0105), (z + 0.003, 0.0105), (z + 0.007, 0.0055), (z + 0.007, 0)], 32, col, [brass()], loc=(s * 0.085, 0.016, 0), parent=r)
    case = pm("board_case", (0.022, 0.023, 0.026), 0.38, 0.2)
    bx(name + "_back", (W, 0.018, H), (0, 0.004, 0), col, case, tilt, 0.003)
    f = 0.007
    boxes(name + "_frame", [((W, 0.010, f), (0, -0.0085, s * (H - f) / 2)) for s in (-1, 1)] + [((f, 0.010, H - 2 * f), (s * (W - f) / 2, -0.0085, 0)) for s in (-1, 1)], col, pm("board_frame", (0.30, 0.31, 0.32), 0.32, 0.9), tilt, 0.001)
    bx(name + "_mask", (W - 2 * f, 0.001, H - 2 * f), (0, -0.0054, 0), col, pm("board_mask", (0.007, 0.007, 0.008), 0.6), tilt, 0)
    pitch = 0.0032
    nx, ny = int((W - 2 * f - 0.004) / pitch), int((H - 2 * f - 0.004) / pitch)
    px = _dots(nx, ny)
    verts, faces, colr, us = [], [], [], []
    seg, rr = 8, pitch * 0.40
    for j in range(ny):
        for i in range(nx):
            c = px.get((i, j), (0.0, 0.0, 0.0))
            x, zz = (i - (nx - 1) / 2) * pitch, (j - (ny - 1) / 2) * pitch
            b = len(verts)
            verts.append((x, -0.0078, zz))
            verts += [(x + rr * math.cos(2 * math.pi * k / seg), -0.0060, zz + rr * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
            faces += [(b, b + 1 + k, b + 1 + (k + 1) % seg) for k in range(seg)]
            u = i / nx if j > 13 else 0.0             # the marks are on from the start; the line draws on
            colr += [(*c, 1.0)] * (seg + 1)
            us += [u] * (seg + 1)
    me = bpy.data.meshes.new(name + "_dots")
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.color_attributes.new("led", "FLOAT_COLOR", "POINT").data.foreach_set("color", [q for c in colr for q in c])
    me.attributes.new("u", "FLOAT", "POINT").data.foreach_set("value", us)

    mat, nd, bsdf = e2f.material(name + "_led", Roughness=0.25, **{"Base Color": e2f.gray(0.030), "Coat Weight": 0.4})
    at = nd.new("ShaderNodeAttribute", attribute_name="led")
    uu = nd.new("ShaderNodeAttribute", attribute_name="u")
    on = nd.math("LESS_THAN", uu.outputs["Fac"], value(nd, "draw", 1.0))
    nd.set(bsdf, "Emission Color", at.outputs["Color"])
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", on, value(nd, "power", 1.0)), 1.7))
    me.materials.append(mat)
    P(e2f.link(bpy.data.objects.new(name + "_dots", me), col), tilt)
    tm.wire(name + "_cable", [(0.06, 0.02, zc - 0.06), (0.062, 0.034, zc - 0.10), (0.058, 0.030, z + 0.012), (0.070, 0.045, z + 0.003), (0.10, 0.0525, z + 0.0022)], 0.0014, col, m["matte_black"], r)
    return {"root": r, "mat": mat}


def set_ticker(d, draw=None, power=None, frame=None):
    if draw is not None:
        set_val(d["mat"], "draw", draw * 1.01, frame)
    if power is not None:
        set_val(d["mat"], "power", power, frame)


def check_disc(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="check", height=0.075):
    """A green enamel disc with a white check mark on a brass stem; the disc turns up into view (set_check, key_check)."""
    r = tm.root_at(name, loc, yaw, col, parent)
    tm.vlathe(name + "_foot", [(0, 0), (0, 0.020), (0.004, 0.020), (0.008, 0.012), (0.011, 0.005), (0.011, 0)], 48, col, [brass()], parent=r)
    tm.rod(name + "_stem", (0, 0, 0.010), (0, 0, height - 0.024), 0.0024, col, brass(), r, 16)
    head = tm.root_at(name + "_head", (0, 0, height), 0, col, r)
    R = 0.0265
    green = pm("check_green", (0.012, 0.235, 0.060), 0.22, **{"Coat Weight": 0.8, "Coat Roughness": 0.05})
    disc_y(name + "_disc", [(-0.0035, 0), (-0.0035, R - 0.001), (-0.0025, R), (0.0025, R), (0.0035, R - 0.001), (0.0035, R - 0.0026), (0.0022, R - 0.0032), (0.0022, 0)], col, [brass(), green], head, seg=72,
           edge_mats=[0, 0, 0, 0, 0, 0, 1, 1])
    k = 0.0125 / 10
    pts = [(-9.5, 0.2), (-6.6, 3.1), (-2.6, -0.9), (6.4, 8.1), (9.3, 5.2), (-2.6, -6.7)]
    xz_solid(name + "_mark", [(x * k, z * k) for x, z in pts], -0.0036, -0.0018, col, pm("mark_white", (0.72, 0.72, 0.70), 0.35), head, 0.0004)
    d = {"root": r, "head": head, "objs": [o for o in r.children_recursive if o.type != "EMPTY"]}
    set_check(d, 1.0)
    return d


def set_check(d, t, frame=None):
    """0: away (hidden); 1: up. Between: it grows and turns to face the camera."""
    h = d["head"]
    s = max(0.001, t)
    h.scale = (s, s, s)
    h.rotation_euler = (0, 0, rad(120) * (1 - t))
    _k(h, "scale", frame)
    _k(h, "rotation_euler", frame)
    d["root"].scale = (max(0.001, min(1.0, t * 2.5)),) * 3
    _k(d["root"], "scale", frame)
    _hide(d["objs"], t <= 0.0, frame)


def key_check(d, frame, dur=8):
    set_check(d, 0.0, frame - 1)
    set_check(d, 0.02, frame)
    set_check(d, 1.12, frame + int(dur * 0.7))
    set_check(d, 1.0, frame + dur)


CLOTHS = (dict(w=0.40, d=0.40, n=72), dict(w=0.40, d=0.32, n=72))


def _cloth_shape(kind, col):
    """What stands under each cloth (never seen)."""
    if kind == 0:       # one closed solid, tall and stepped: overlapping solids let the cloth through
        o = tm.vlathe("s0", [(0.001, 0), (0.001, 0.060), (0.066, 0.057), (0.084, 0.038), (0.160, 0.034), (0.178, 0.027), (0.183, 0)], 28, col, [])
        o.scale = (1.0, 0.85, 1.0)
        return [o]
    return [e2f.box(f"s{i}", s, p, col, None, bevel=0.005) for i, (s, p) in enumerate((((0.150, 0.085, 0.060), (0, 0, 0.030)), ((0.060, 0.060, 0.060), (-0.036, 0, 0.088)), ((0.036, 0.040, 0.024), (0.048, 0, 0.070))))]


def bake_cloth():
    out = {}
    for k, c in enumerate(CLOTHS):
        scene = e2f.reset(frames=110)
        col = e2f.collection("c")
        floor = e2f.box("floor", (2, 2, 0.1), (0, 0, -0.05), col, None, bevel=0)
        solids = [floor] + _cloth_shape(k, col)
        for o in solids:
            o.modifiers.new("col", "COLLISION")
            o.collision.thickness_outer = 0.002
            o.collision.cloth_friction = 12
        n = c["n"]
        o = tm.grid("cloth", -c["w"] / 2, c["w"] / 2, -c["d"] / 2, c["d"] / 2, n, n, lambda x, y: 0.215 if k == 0 else 0.135, col, e2f.mat_plain("x", (1, 1, 1)))
        o.rotation_euler = (0, 0, rad(38 if k == 0 else 9))
        md = o.modifiers.new("cloth", "CLOTH")
        s = md.settings
        s.quality, s.mass, s.air_damping = 14, 0.18, 1.5
        s.effector_weights.gravity = 0.3        # slow enough that the cloth never jumps through a small top
        s.tension_stiffness = s.compression_stiffness = 12
        s.shear_stiffness, s.bending_stiffness = 4, 0.012
        md.collision_settings.collision_quality = 2
        md.collision_settings.distance_min = 0.0022
        md.collision_settings.use_self_collision = True
        md.collision_settings.self_distance_min = 0.0018
        md.point_cache.frame_end = 109
        for f in range(110):
            scene.frame_set(f)
            print("sim", k, f, flush=True)
        dg = bpy.context.evaluated_depsgraph_get()
        me = o.evaluated_get(dg).to_mesh()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        M = np.array(o.matrix_world.to_3x3())
        out[f"c{k}"] = (co @ M.T).astype(np.float16)
        print("CLOTH", k, co.min(0), co.max(0), flush=True)
    os.makedirs(os.path.dirname(CLOTH), exist_ok=True)
    np.savez_compressed(CLOTH, **out)


def _mat_linen():
    mat, nd, bsdf = e2f.material("tb_linen", Roughness=0.92, **{"Sheen Weight": 0.25})
    uv = nd.new("ShaderNodeAttribute", attribute_name="uvw")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(uv.outputs["Vector"], sep.inputs[0])
    wx = nd.math("SINE", nd.math("MULTIPLY", sep.outputs["X"], 6000.0))
    wy = nd.math("SINE", nd.math("MULTIPLY", sep.outputs["Y"], 6000.0))
    n = nd.noise(14.0, 6.0, 0.6, uv.outputs["Vector"])
    nd.set(bsdf, "Base Color", nd.mix(n, e2f.rgba(0.40, 0.385, 0.35), e2f.rgba(0.56, 0.545, 0.505)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", nd.math("MULTIPLY", wx, wy), nd.math("MULTIPLY", nd.noise(60.0, 4.0, 0.6, uv.outputs["Vector"]), 2.0)), 0.18, 0.0004))
    return mat


def cloth_shape(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="cloth", kind=0, scale=1.0):
    """A shape under a linen dust cloth. kind 0: tall (0.21), kind 1: low and wide (0.13)."""
    r = tm.root_at(name, loc, yaw, col, parent)
    c = CLOTHS[kind]
    n = c["n"]
    co = np.load(CLOTH)[f"c{kind}"].astype(np.float32)
    ii = np.arange(n * (n + 1)).reshape(n, n + 1)[:, :n].ravel()
    f = np.stack([ii, ii + 1, ii + n + 2, ii + n + 1], 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(co.tolist(), [], f.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    j, i = np.divmod(np.arange((n + 1) ** 2), n + 1)
    uvw = np.stack([i / n * c["w"], j / n * c["d"], np.full(len(i), kind * 1.0)], 1).astype(np.float32)
    me.attributes.new("uvw", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", uvw.ravel())
    me.materials.append(cached("tb_linen", _mat_linen))
    o = P(e2f.link(bpy.data.objects.new(name + "_linen", me), col), r)
    s = o.modifiers.new("smooth", "SMOOTH")
    s.factor, s.iterations = 0.5, 4
    t = o.modifiers.new("thick", "SOLIDIFY")
    t.thickness, t.offset = 0.0011, 1.0
    o.modifiers.new("sub", "SUBSURF").render_levels = 1
    r.scale = (scale,) * 3
    return {"root": r, "cloth": o}


def question_tag(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="qtag", height=0.045):
    return tm.tag_on_stand(col, "?", loc, height, 0.050, 0.050, "amber", yaw, 8.0, parent, name, size=0.050)


# ----------------------------------------------------------------------------- PINCLOCK


def status_lamp(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="lamp", r=0.0085):
    """A round indicator lamp set in a front face (faces -Y). Value nodes "green" and "amber", 0..1."""
    q = tm.root_at(name, loc, yaw, col, parent)
    disc_y(name + "_bezel", [(-0.002, 0), (-0.002, r * 1.55), (0.0015, r * 1.55), (0.0035, r * 1.25), (0.0035, r), (0.0005, r), (0.0005, 0)], col, [brass()], q, seg=48)
    mat, nd, bsdf = e2f.material(name + "_lens", Roughness=0.12, **{"Coat Weight": 1.0, "Coat Roughness": 0.03})
    g, a = value(nd, "green", 1.0), value(nd, "amber", 0.0)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.4})
    core = nd.math("ADD", 0.55, nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 1.0))
    c = nd.mix(nd.math("DIVIDE", a, nd.math("ADD", nd.math("ADD", a, g), 0.001)), e2f.rgba(0.02, 1.0, 0.16), e2f.rgba(1.0, 0.33, 0.01))
    nd.set(bsdf, "Base Color", nd.mix(0.93, c, e2f.gray(0.10)))
    nd.set(bsdf, "Emission Color", c)
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("ADD", a, g, clamp=True), core), 1.05))
    disc_y(name + "_dome", [(0.0004, 0)] + [(0.0004 + 0.0045 * math.sin(rad(b)), r * 0.98 * math.cos(rad(b))) for b in range(0, 90, 9)] + [(0.0049, 0)], col, [mat], q, seg=40)
    return {"root": q, "mat": mat}


def set_lamp(d, color, frame=None, fade=0):
    """color "green", "amber" or "off". With fade, the change runs from `frame` to `frame` + fade."""
    if frame is not None and fade:
        for k in ("green", "amber"):
            set_val(d["mat"], k, _val(d["mat"], k), frame)
        frame += fade
    for k in ("green", "amber"):
        set_val(d["mat"], k, 1.0 if k == color else 0.0, frame)


def map_tile(col, parent, name, s, z):
    """A square of printed city map on a thin board: blocks, streets, a river, a park. Its top is z + 0.0036."""
    bx(name + "_card", (s, s, 0.003), (0, 0, z + 0.0015), col, pm("map_paper", (0.60, 0.57, 0.49), 0.8), parent, 0.0004)
    t = z + 0.003
    h = s / 2 - 0.004
    road, river, park, blk = pm("map_road", (0.72, 0.71, 0.68), 0.7), pm("map_river", (0.16, 0.36, 0.50), 0.55), pm("map_park", (0.27, 0.40, 0.20), 0.8), pm("map_block", (0.47, 0.44, 0.375), 0.8)
    xs, ys = (-0.94, -0.52, -0.08, 0.42, 0.94), (-0.94, -0.60, -0.12, 0.36, 0.94)
    g = 0.045
    b, p = [], []
    for i in range(4):
        for j in range(4):
            q = ((((xs[i + 1] - xs[i]) / 2 - g) * 2 * h, ((ys[j + 1] - ys[j]) / 2 - g) * 2 * h, 0.0003), ((xs[i] + xs[i + 1]) / 2 * h, (ys[j] + ys[j + 1]) / 2 * h, t + 0.00025))
            (p if (i, j) in ((0, 3), (3, 1)) else b).append(q)
    boxes(name + "_road", [((2 * h, 2 * h, 0.0001), (0, 0, t + 0.00005))], col, road, parent)
    boxes(name + "_blocks", b, col, blk, parent)
    boxes(name + "_parks", p, col, park, parent)

    def riv(bm):
        prev = None
        for i in range(41):
            u = -1 + 2 * i / 40
            y = -0.36 + 0.13 * math.sin(u * 3.2) + 0.05 * math.sin(u * 7)
            w = 0.085 + 0.015 * math.sin(u * 5)
            cur = [bm.verts.new((u * h, (y + s_ * w) * h, t + 0.00055)) for s_ in (-1, 1)]
            if prev:
                bm.faces.new((prev[0], cur[0], cur[1], prev[1]))
            prev = cur
    multi(name + "_river", riv, col, river, parent)
    boxes(name + "_bridges", [((0.075 * h, 0.30 * h, 0.0006), (x * h, -0.36 * h + (0.13 * math.sin(x * 3.2) + 0.05 * math.sin(x * 7)) * h, t + 0.0007)) for x in (-0.52, -0.08, 0.42)], col, road, parent)
    return t + 0.0006


def map_pin_big(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="pin", H=0.165, tile=0.150):
    """A large glossy map pin, 0.165 tall, on a square of city map. root > mover (slides) > the pin. "amber", "green" 0..1."""
    r = tm.root_at(name, loc, yaw, col, parent)
    z = map_tile(col, r, name + "_map", tile, 0.0)
    mv = tm.root_at(name + "_mover", (0, 0, z), 0, col, r)
    mat, nd, bsdf = e2f.material(name + "_paint", Roughness=0.20, **{"Coat Weight": 1.0, "Coat Roughness": 0.03})
    c = nd.mix(value(nd, "amber", 0.0), e2f.rgba(0.50, 0.013, 0.012), e2f.rgba(0.72, 0.235, 0.006))
    c = nd.mix(value(nd, "green", 0.0), c, e2f.rgba(0.015, 0.27, 0.07))
    nd.set(bsdf, "Base Color", c)
    R = H * 0.285
    zc = H - R
    a0 = math.asin(R * 0.965 / zc)              # where the cone meets the ball
    prof = [(0.0, 0.0), (0.0006, 0.0012)]
    x1, r1 = zc - R * math.sin(a0), R * math.cos(a0)
    for i in range(1, 13):                      # slightly hollow flanks, as on the map symbol
        t = i / 12
        prof.append((0.0006 + (x1 - 0.0006) * t, 0.0012 + (r1 - 0.0012) * t - 0.0035 * math.sin(math.pi * t)))
    for i in range(1, 25):
        b = -a0 + (math.pi / 2 + a0) * i / 24
        prof.append((zc + R * math.sin(b), R * math.cos(b)))
    prof[-1] = (H, 0.0)
    tm.vlathe(name + "_body", prof, 96, col, [mat], parent=mv).data.set_sharp_from_angle(angle=rad(70))
    e = R * 0.46
    y = -R                                      # its face stands just clear of the ball
    disc_y(name + "_eye", [(-0.010, 0), (-0.010, e), (0.0005, e), (0.0016, e * 0.95), (0.0016, e * 0.86), (0.0002, e * 0.82), (0.0002, 0)], col, [brass(), pm("pin_eye", (0.70, 0.69, 0.66), 0.25, **{"Coat Weight": 0.8})], mv, (0, y, zc), 64,
           edge_mats=[0, 0, 0, 0, 0, 1, 1])
    return {"root": r, "mover": mv, "mat": mat, "height": H}


def set_pin(d, amber=None, green=None, slide=None, size=None, frame=None):
    """amber / green 0..1: its color (0, 0 = red). slide (dx, dy): over its map, meters (the map is 0.15 square).
    size: of the pin with its map."""
    for k, v in (("amber", amber), ("green", green)):
        if v is not None:
            set_val(d["mat"], k, v, frame)
    if slide is not None:
        d["mover"].location.x, d["mover"].location.y = slide
        _k(d["mover"], "location", frame)
    if size is not None:
        d["root"].scale = (size,) * 3
        _k(d["root"], "scale", frame)


def desk_clock(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="clock", R=0.074, hours=10.15, base=True):
    """A brass desk clock, 0.17 tall, dial 0.13 across. Hands: set_clock."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    if base:
        z = 0.012
        bx(name + "_base", (0.112, 0.052, z), (0, 0.004, z / 2), col, brass(), r, 0.003)
        tm.vlathe(name + "_neck", [(z - 0.001, 0), (z - 0.001, 0.020), (z + 0.004, 0.012), (z + 0.010, 0.014), (z + 0.010, 0)], 40, col, [brass()], loc=(0, 0.004, 0), parent=r)
    else:
        z = -0.008
    h = tm.root_at(name + "_head", (0, 0.004, z + 0.006 + R), 0, col, r)
    h.rotation_euler = (rad(-5), 0, 0)
    dial = cached("tb_dial", lambda: tm.mat_enamel("tb_dial", (0.68, 0.665, 0.62), rough=0.25, coat=0.4))
    q = R
    disc_y(name + "_case", [(-0.020, 0), (-0.020, q * 0.80), (-0.016, q * 0.93), (0.006, q * 0.96), (0.009, q), (0.014, q), (0.018, q * 0.965), (0.0185, q * 0.93), (0.016, q * 0.895), (0.0105, q * 0.875), (0.0100, q * 0.87), (0.0100, 0)],
           col, [brass(), dial], h, seg=128, edge_mats=[0] * 10 + [1, 1])
    ink, blue = m["ink"], pm("hand_blue", (0.010, 0.018, 0.045), 0.25, 0.6)
    f = -0.0102
    D = q * 0.87
    marks = []
    for i in range(60):
        a = 2 * math.pi * i / 60
        l_, w = (0.0060, 0.0016) if i % 5 == 0 else (0.0030, 0.0006)
        marks.append((a, l_, w))

    def tk(bm):
        for a, l_, w in marks:
            c = Matrix.Rotation(a, 4, "Y")
            tp.bm_box(bm, -w / 2, w / 2, f - 0.0003, f + 0.0003, D * 0.955 - l_, D * 0.955, c)
    multi(name + "_ticks", tk, col, ink, h)
    for n in range(1, 13):
        a = 2 * math.pi * n / 12
        tm.label(f"{name}_n{n}", str(n), 0.0125, (math.sin(a) * D * 0.75, f - 0.0001, math.cos(a) * D * 0.75), col, ink, h, extrude=0.0002)

    def hand(key, pts, y, mat):
        p = tm.root_at(f"{name}_{key}", (0, y, 0), 0, col, h)
        xz_solid(f"{name}_{key}_blade", pts, -0.0004, 0.0004, col, mat, p, 0.0002)
        return p
    hh = hand("hour", [(-0.0022, -0.010), (-0.0032, D * 0.36), (0, D * 0.50), (0.0032, D * 0.36), (0.0022, -0.010)], f - 0.0013, blue)
    mh = hand("minute", [(-0.0015, -0.012), (-0.0022, D * 0.64), (0, D * 0.80), (0.0022, D * 0.64), (0.0015, -0.012)], f - 0.0026, blue)
    sh = hand("second", [(-0.0010, -0.018), (-0.0003, D * 0.88), (0.0003, D * 0.88), (0.0010, -0.018)], f - 0.0038, pm("hand_red", (0.45, 0.020, 0.012), 0.35))
    disc_y(name + "_hub", [(0, 0), (0, 0.0040), (0.0046, 0.0036), (0.0052, 0)], col, [brass()], h, (0, f, 0), 32)
    disc_y(name + "_glass", [(0.0165, q * 0.90)] + [(0.0165 + 0.0050 * math.cos(rad(b)), q * 0.90 * math.sin(rad(b))) for b in (80, 65, 50, 35, 20, 8)] + [(0.0215, 0), (0.0205, 0)], col, [thin_glass("tb_clock_glass", (1, 1, 1), 0.55)], h, seg=96)
    for s in (-1, 1):       # winding key and bow
        tm.rod(f"{name}_lug{s}", (s * q * 0.30, 0, q * 0.93), (s * q * 0.30, 0, q * 1.10), 0.0024, col, brass(), h, 12)
    tm.wire(name + "_bow", [(s * q * 0.30, 0, q * (1.08 + 0.10 * k)) for s, k in ((-1, 0), (-1, 1))] + [(0, 0, q * 1.24)] + [(q * 0.30, 0, q * (1.08 + 0.10 * k)) for k in (1, 0)], 0.0022, col, brass(), h)
    d = {"root": r, "head": h, "hour": hh, "minute": mh, "second": sh}
    set_clock(d, hours, 35.0)
    return d


def set_clock(d, hours=None, seconds=None, size=None, frame=None):
    """hours: a float (4.5 = half past four; may run past 12 or backward). seconds: the red hand (may run past 60)."""
    if hours is not None:
        d["hour"].rotation_euler.y = 2 * math.pi * hours / 12
        d["minute"].rotation_euler.y = 2 * math.pi * hours
        for k in ("hour", "minute"):
            _k(d[k], "rotation_euler", frame, 1)
    if seconds is not None:
        d["second"].rotation_euler.y = 2 * math.pi * seconds / 60
        _k(d["second"], "rotation_euler", frame, 1)
    if size is not None:
        d["root"].scale = (size,) * 3
        _k(d["root"], "scale", frame)


def pin_clock(col):
    d = {}
    for key, x in (("pin", -0.165), ("clock", 0.165)):
        r = tm.root_at("st_" + key, (x, -0.10, 0), 0, col)
        z = plinth(col, r, "st_" + key, 0.200, 0.180, 0.056)
        d["st_" + key] = r
        d["lamp_" + key] = status_lamp(col, (0, -0.0905, 0.026), 0, r, "lamp_" + key)
        d[key] = map_pin_big(col, (0, 0, z), 0, r) if key == "pin" else desk_clock(col, (0, -0.004, z), 0, r)
    set_lamp(d["lamp_pin"], "green")
    set_lamp(d["lamp_clock"], "amber")
    return d


STAGE = {   # t: (pin x, y, scale), (clock x, y, scale)
    -1: ((0.0, -0.14, 1.25), (0.42, 0.22, 0.45)),
    0: ((-0.165, -0.10, 1.0), (0.165, -0.10, 1.0)),
    1: ((-0.34, 0.16, 0.45), (0.0, -0.14, 1.25)),
}


def stage(d, t, frame=None):
    """PINCLOCK: t = -1 the pin big in the center, 0 side by side, 1 the clock big in the center (in between: a mix)."""
    a = max(-1, min(0, math.floor(t)))
    u = t - a
    for i, k in enumerate(("st_pin", "st_clock")):
        x, y, s = (p * (1 - u) + q * u for p, q in zip(STAGE[a][i], STAGE[a + 1][i]))
        d[k].location, d[k].scale = (x, y, 0), (s, s, s)
        _k(d[k], "location", frame)
        _k(d[k], "scale", frame)


# ----------------------------------------------------------------------------- BLOCKS


def wood_block(col, parent, name, size, loc, mat, text=None, tsize=0.03, sub=None):
    """A sanded wooden block; `loc` = the middle of its bottom. Text printed on the front."""
    r = tm.root_at(name, loc, 0, col, parent)
    w, dd, h = size
    b = bx(name + "_wood", size, (0, 0, h / 2), col, mat, r, 0.0022)
    ink = tm.mats()["ink"]
    if text:
        tm.label(name + "_text", text, tsize, (0, -dd / 2 - 0.0001, h * (0.5 if not sub else 0.40)), col, ink, r, extrude=0.0002)
    if sub:
        tm.label(name + "_sub", sub, tsize * 0.30, (0, -dd / 2 - 0.0001, h * 0.80), col, ink, r, extrude=0.0002)
    return {"root": r, "wood": b, "at": tuple(loc), "objs": [o for o in r.children_recursive]}


def set_drop(b, t, frame=None, height=0.30, tilt=5.0):
    """t = 0: held `height` above its place and hidden; just above 0: falling; 1: in its place."""
    r = b["root"]
    x, y, z = b["at"]
    r.location = (x, y, z + height * (1 - t * t))
    r.rotation_euler = (rad(tilt) * 0.4 * (1 - t), rad(tilt) * (1 - t), 0)
    _k(r, "location", frame)
    _k(r, "rotation_euler", frame)
    _hide(b["objs"], t <= 0.0, frame)


def key_drop(b, frame, dur=9, height=0.30, tilt=5.0):
    """The block is hidden, falls from `height` above its place starting at `frame`, lands at frame + dur, bounces once."""
    seq = _seq()
    set_drop(b, 0.0, frame - 1, height, tilt)
    for f in range(0, dur + 1):
        set_drop(b, max(0.001, f / dur), frame + f, height, tilt)
    x, y, z = b["at"]
    r = b["root"]
    for f, dz in ((2, 0.0055), (4, 0.0), (5, 0.0014), (6, 0.0)):
        r.location = (x, y, z + dz)
        r.keyframe_insert("location", frame=frame + dur + f)
    seq.set_linear(r, set(range(frame - 1, frame + dur + 7)))


WEEK_H = 0.385


def record_chart(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="record"):
    """The record against a week, true to scale (0.055 m a day): the short block (14 hours), the wire outline of a week and
    the three blocks that fill it. 0.46 wide, 0.41 tall."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    z = board(col, r, name, 0.46, 0.170, 0.037)
    day = WEEK_H / 7
    # the brass scale at the left
    x0 = -0.195
    bx(name + "_rule", (0.022, 0.0035, WEEK_H + 0.012), (x0, 0.030, z + (WEEK_H + 0.012) / 2), col, plate_brass(), r, 0.0006)
    boxes(name + "_ticks", [((0.010 if i % 4 == 0 else 0.005, 0.0004, 0.0011 if i % 4 == 0 else 0.0006), (x0 + 0.011 - (0.005 if i % 4 == 0 else 0.0025), 0.0281, z + i * day / 4)) for i in range(1, 29)], col, m["ink"], r)
    for i in range(1, 8):
        tm.label(f"{name}_n{i}", str(i), 0.0125, (x0 - 0.0055, 0.0280, z + i * day - 0.0005), col, m["ink"], r)
    plate(col, "DAYS", 0.060, 0.025, r, name + "_days", (x0 + 0.004, -0.0862, 0.006), 0, 0.0150)
    short = wood_block(col, r, name + "_short", (0.085, 0.070, day * 14 / 24), (-0.065, 0, z), beech())
    plate(col, "UNDER 14 HOURS", 0.158, 0.025, r, name + "_p0", (-0.060, -0.0862, 0.006), 0, 0.0150)
    # the outline: a wire frame the height of a week
    wx, w, dd = 0.120, 0.094, 0.080
    a, b, c = w / 2, dd / 2, WEEK_H
    e = [((wx + sx * a, sy * b, z), (wx + sx * a, sy * b, z + c), 0.0018) for sx in (-1, 1) for sy in (-1, 1)]
    for zz in (z + 0.0013, z + c):
        q = [(wx - a, -b, zz), (wx + a, -b, zz), (wx + a, b, zz), (wx - a, b, zz)]
        e += [(q[i], q[(i + 1) % 4], 0.0018) for i in range(4)]
    fr = rods(name + "_outline", e, col, brass(), r, 10)
    boxes(name + "_beads", [((0.0052,) * 3, (wx + sx * a, sy * b, z + c)) for sx in (-1, 1) for sy in (-1, 1)], col, brass(), r, 0.0010)
    plate(col, "A WEEK", 0.086, 0.025, r, name + "_p1", (wx, -0.0862, 0.006), 0, 0.0150)
    h = WEEK_H / 3
    stack = [wood_block(col, r, f"{name}_bad{i}", (0.084, 0.070, h - 0.0004), (wx, 0, z + i * h), amber_wood(), str(i + 1), 0.062, "BAD LUCK") for i in range(3)]
    return {"root": r, "short": short, "frame": fr, "stack": stack, "top": z + c}


def three_blocks(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="three"):
    """Blocks 1, 2, 3 (0.105 cubes) in a row on a walnut tray, 0.46 wide."""
    r = tm.root_at(name, loc, yaw, col, parent)
    z = board(col, r, name, 0.46, 0.165, 0.020)
    s = 0.105
    bl = [wood_block(col, r, f"{name}_{i + 1}", (s, s, s), ((i - 1) * 0.142, 0, z), amber_wood(), str(i + 1), 0.085) for i in range(3)]
    return {"root": r, "blocks": bl}


def slot_bar(col, loc=(0, 0, 0), parent=None, name="bar", length=0.56, w=0.050, h=0.036, mat=None):
    """A wooden bar that slides out of a slot in a small brass-edged box: origin = the box's front face, at the table.
    set_bar(d, t): t x length shows. Nothing of the hidden part can be seen."""
    r = tm.root_at(name, loc, 0, col, parent)
    m = tm.mats()
    hx, hw, hh = 0.046, w + 0.026, h + 0.020
    bx(name + "_box", (hx, hw, hh), (-hx / 2, 0, hh / 2), col, enamel("slot_box", (0.045, 0.050, 0.058), 0.4, 0.2), r, 0.0025)
    f = 0.0045
    zc = h / 2 + 0.0015
    boxes(name + "_lip", [((0.003, w + 2 * f, f), (0.0012, 0, zc + s * (h / 2 + 0.0008 + f / 2))) for s in ((1,) if zc - h / 2 < 0.004 else (-1, 1))]
          + [((0.003, f, h + 0.0016), (0.0012, s * (w / 2 + 0.0008 + f / 2), zc)) for s in (-1, 1)], col, brass(), r, 0.0006)
    bx(name + "_dark", (0.0012, w + 0.0016, h + 0.0016), (0.0002, 0, zc), col, m["matte_black"], r, 0)
    ref = tm.root_at(name + "_clip", (0.0012, 0, 0), 0, col, r)
    mv = tm.root_at(name + "_mover", (0, 0, 0), 0, col, r)
    wood = clip(mat or beech(), ref, "X", "GREATER_THAN", name + "_wood")
    bar = bx(name + "_wood", (length, w, h), (-length / 2, 0, zc), col, wood, mv, 0.0022)
    d = {"root": r, "mover": mv, "bar": bar, "mat": wood, "length": length}
    set_bar(d, 1.0)
    return d


def set_bar(d, t, frame=None):
    d["mover"].location.x = max(0.0, t) * d["length"]
    _k(d["mover"], "location", frame, 0)


def _rail(col, r, name, x0, L, n, y, z, mark=0.010, minor=1):
    """A brass scale lying in front of a bar: n divisions over the length L from x0."""
    bx(name + "_rail", (L + 0.016, 0.017, 0.0022), (x0 + L / 2, y, z + 0.0011), col, plate_brass(), r, 0.0005)
    boxes(name + "_marks", [((0.0011 if i % minor == 0 else 0.0006, mark if i % minor == 0 else mark * 0.55, 0.0003), (x0 + L * i / n, y + 0.0070 - (mark if i % minor == 0 else mark * 0.55) / 2, z + 0.0023)) for i in range(n + 1)], col, tm.mats()["ink"], r)


def two_bars(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="bars"):
    """The short bar (14 hours) behind and above, the long bar (4 days) in front, on one scale of 0.14 m a day."""
    r = tm.root_at(name, loc, yaw, col, parent)
    L = 0.56
    board(col, r, name, 0.70, 0.245, 0.037)
    bx(name + "_step", (0.70 - 0.012, 0.100, 0.100), (0, 0.066, 0.037 + 0.050), col, walnut(), r, 0.0025)
    boxes(name + "_stepline", [((0.70 - 0.0112, 0.1008, 0.0016), (0, 0.066, 0.037 + 0.094))], col, brass(), r)
    x0 = -0.27
    short = slot_bar(col, (x0, 0.060, 0.137), r, name + "_short", L * 14 / 96, mat=amber_wood())
    long_ = slot_bar(col, (x0, -0.036, 0.037), r, name + "_long", L, mat=beech())
    _rail(col, r, name, x0, L, 16, -0.092, 0.037, minor=4)
    plate(col, "BAD DATA: UNDER 14 HOURS", 0.285, 0.027, r, name + "_p0", (x0 + 0.120, 0.0148, 0.1000), 0, 0.0160)
    plate(col, "CLEARING THE ALARMS: 4 DAYS", 0.325, 0.026, r, name + "_p1", (x0 + 0.140, -0.1238, 0.0055), 0, 0.0160)
    return {"root": r, "short": short, "long": long_}


def month_bar(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="month"):
    """One bar on a scale of 30 days (0.60 m), plates 1 DAY and 1 MONTH, a cell tower at the slot."""
    r = tm.root_at(name, loc, yaw, col, parent)
    L = 0.60
    board(col, r, name, 0.84, 0.170, 0.020)
    x0 = -0.215
    bar = slot_bar(col, (x0, 0.016, 0.020), r, name + "_bar", L, 0.060, 0.056, amber_wood())
    _rail(col, r, name, x0, L, 30, -0.036, 0.020, minor=5)
    p0 = plate(col, "1 DAY", 0.080, 0.030, r, name + "_p0", (x0 + L / 30, -0.068, 0.020), 16, 0.0200)
    p1 = plate(col, "1 MONTH", 0.118, 0.030, r, name + "_p1", (x0 + L - 0.040, -0.068, 0.020), 16, 0.0200)
    tw = cell_tower(col, (-0.350, 0.010, 0.020), 0, r, name + "_tower", 0.300, base=False)
    return {"root": r, "bar": bar, "tower": tw, "plate_day": p0, "plate_month": p1}


# ----------------------------------------------------------------------------- TWINS


CRACK = [(0.026, 1.0), (0.012, 0.88), (0.030, 0.77), (0.006, 0.63), (0.022, 0.54), (-0.008, 0.40), (0.010, 0.29), (-0.004, 0.17), (0.004, 0.09)]


def _mat_cast():
    mat, nd, bsdf = e2f.material("tb_cast", Metallic=0.25)
    co = e2f.object_coords(nd)
    big, fine = nd.noise(24.0, 6.0, 0.6, co), nd.noise(420.0, 4.0, 0.65, co)
    nd.set(bsdf, "Base Color", nd.ramp(big, [(0.3, e2f.rgba(0.070, 0.088, 0.102)), (0.7, e2f.rgba(0.118, 0.140, 0.156))]))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.40, nd.math("MULTIPLY", big, 0.22)))
    nd.set(bsdf, "Normal", nd.bump(fine, 0.32, 0.0009))
    return mat


def twin_box(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="box", text="ORIGINAL"):
    """A cast metal equipment box, cracked from the top almost to the bottom, on a plinth with a brass plate. 0.24 wide, 0.25 tall."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    z = plinth(col, r, name, 0.255, 0.165, 0.052)
    plate(col, text, 0.105, 0.025, r, name + "_plate", (0, -0.0836, 0.0135), 0, 0.0175)
    g = tm.root_at(name + "_cast", (0, 0, z + 0.006), 0, col, r)
    W, D, H, q = 0.205, 0.110, 0.165, 0.010
    cast = cached("tb_cast", _mat_cast)

    def side(s, W, z0, z1, q, grow=0.0):
        """The left (s = -1) or right half: a rounded rectangle split along the crack, which opens toward the top."""
        ln = []
        for x, t in CRACK:
            if z0 - 1e-6 <= t * H <= z1 + 1e-6:
                ln.append((x + s * (0.0004 + 0.0030 * t ** 1.5), t * H))
        ln = [(ln[0][0], z1)] + ln[(1 if abs(ln[0][1] - z1) < 1e-6 else 0):] + [(s * 0.00005 + CRACK[-1][0], z0)]
        c = [(s * (W / 2 - q), z0), (s * (W / 2 - q * 0.3), z0 + q * 0.3), (s * W / 2, z0 + q), (s * W / 2, z1 - q), (s * (W / 2 - q * 0.3), z1 - q * 0.3), (s * (W / 2 - q), z1)]
        return ln + c
    for s in (-1, 1):
        xz_solid(f"{name}_half{s}", side(s, W, 0.0, H, q), -D / 2, D / 2, col, cast, g, 0.0016)
    # a dark core with a dull red light in it (Value "glow"), just inside the crack
    core, nd, bsdf = e2f.material(name + "_core", Roughness=0.9, **{"Base Color": e2f.gray(0.004), "Emission Color": e2f.rgba(1.0, 0.09, 0.015)})
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", value(nd, "glow", 0.0), 3.0))
    bx(name + "_corebox", (0.070, D - 0.014, H - 0.010), (0.010, 0.0, H / 2), col, core, g, 0)
    # raised panel on the front-left, louvers, a lamp, bolts, feet, lifting ears
    dark, steel = m["matte_black"], m["steel"]
    fy = -D / 2
    boxes(name + "_louver", [((0.052, 0.0040, 0.0050), (-0.056, fy - 0.0015, 0.132 - i * 0.0125)) for i in range(5)], col, cast, g, 0.0010)
    boxes(name + "_louverdark", [((0.050, 0.0012, 0.0030), (-0.056, fy - 0.0003, 0.1268 - i * 0.0125)) for i in range(5)], col, dark, g)
    bx(name + "_label", (0.050, 0.0014, 0.028), (0.062, fy - 0.0005, 0.036), col, m["alu"], g, 0.0005)
    boxes(name + "_labelruns", [((0.040 - 0.010 * (i % 2), 0.0004, 0.0016), (0.060 - 0.005 * (i % 2), fy - 0.0013, 0.043 - i * 0.0048)) for i in range(4)], col, m["ink"], g)
    status = status_lamp(col, (-0.076, fy - 0.0005, 0.034), 0, g, name + "_lamp", 0.0052)
    for i, (x, zz) in enumerate(((-0.092, 0.011), (0.092, 0.011), (-0.092, 0.154), (0.092, 0.154))):
        disc_y(f"{name}_bolt{i}", [(-0.001, 0), (-0.001, 0.0046), (0.0028, 0.0046), (0.0036, 0.0036), (0.0036, 0)], col, [steel], g, (x, fy, zz), 6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tm.cyl(f"{name}_foot{sx}{sy}", 0.0085, -0.006, 0.001, col, dark, loc=(sx * 0.082, sy * 0.038, 0), parent=g, seg=24)
        tm.wire(f"{name}_ear{sx}", [(sx * 0.066 + k * 0.013, 0, H - 0.002 + zz) for k, zz in ((-1, 0), (-1, 0.012), (0, 0.020), (1, 0.012), (1, 0))], 0.0028, col, steel, g)
        rods(f"{name}_gland{sx}", [((sx * W / 2, 0, 0.040), (sx * (W / 2 + 0.010), 0, 0.040), 0.0075), ((sx * (W / 2 + 0.010), 0, 0.040), (sx * (W / 2 + 0.017), 0, 0.040), 0.0050)], col, steel, g, 12)
    return {"root": r, "core": core, "lamp": status, "cast": g}


def set_crack(d, glow, frame=None):
    set_val(d["core"], "glow", glow, frame)


# ----------------------------------------------------------------------------- CORN


def _kernels(name, places, col, mat, parent, seed=0):
    """places = [(position, outward direction), ...]: one mesh of corn kernels lying every which way."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    base, along = [], []
    for v in bm.verts:
        x, y, z = v.co                      # a flat wedge: z along, broad at +z with a dent, narrow at -z
        w = 0.60 + 0.40 * min(1, max(0, (z + 1) / 1.2))
        zz = z - (0.22 * max(0, 1 - (x * x + y * y) * 2.4) if z > 0.4 else 0)
        base.append((x * 0.0043 * w, y * 0.0024 * (0.75 + 0.25 * w), zz * 0.0054))
        along.append((z + 1) / 2)
    f0 = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    base, along = np.array(base), np.array(along)
    rnd = np.random.default_rng(seed)
    n, nv = len(places), len(base)
    q = rnd.normal(size=(n, 4))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    w, x, y, z = q.T
    R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(n, 3, 3)
    sc = rnd.uniform(0.88, 1.12, (n, 1, 1))
    co = np.einsum("nij,vj->nvi", R, base) * sc + np.asarray(places, float)[:, None, :]
    faces = (f0[None] + (np.arange(n) * nv)[:, None, None]).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    me.from_pydata(co.reshape(-1, 3).tolist(), [], faces.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    mask = np.zeros((n, nv, 4), np.float32)
    mask[..., 0] = along
    mask[..., 1] = rnd.random((n, 1))
    mask[..., 3] = 1
    me.color_attributes.new("mask", "FLOAT_COLOR", "POINT").data.foreach_set("color", mask.ravel())
    me.attributes.new("kz", "FLOAT", "POINT").data.foreach_set("value", np.repeat(np.asarray(places, np.float32)[:, 2], nv))
    me.materials.append(mat)
    return P(e2f.link(bpy.data.objects.new(name, me), col), parent)


def cut_kernels(o, above=None, below=None):
    """Leave out every kernel of `o` that is higher than the empty `above` or lower than the empty `below`: a geometry
    node modifier that follows the empties, so keying them is all it takes (no see-through surfaces to pay for)."""
    ng = bpy.data.node_groups.new(o.name + "_cut", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    at = N.new("GeometryNodeInputNamedAttribute")
    at.data_type = "FLOAT"
    at.inputs["Name"].default_value = "kz"
    geo = gi.outputs[0]
    for ref, op in ((above, "GREATER_THAN"), (below, "LESS_THAN")):
        if ref is None:
            continue
        inf = N.new("GeometryNodeObjectInfo")
        inf.transform_space = "RELATIVE"
        inf.inputs["Object"].default_value = ref
        sep = N.new("ShaderNodeSeparateXYZ")
        L.new(inf.outputs["Location"], sep.inputs[0])
        cmp_ = N.new("ShaderNodeMath")
        cmp_.operation = op
        L.new(at.outputs["Attribute"], cmp_.inputs[0])
        L.new(sep.outputs["Z"], cmp_.inputs[1])
        dl = N.new("GeometryNodeDeleteGeometry")
        dl.domain = "POINT"
        L.new(geo, dl.inputs["Geometry"])
        L.new(cmp_.outputs[0], dl.inputs["Selection"])
        geo = dl.outputs[0]
    L.new(geo, go.inputs[0])
    o.modifiers.new("cut", "NODES").node_group = ng


def _mat_corn():
    mat, nd, bsdf = e2f.material("tb_corn", Roughness=0.30, **{"Coat Weight": 0.35, "Coat Roughness": 0.12, "Subsurface Weight": 0.0})
    a, b, _ = tm.mat_mask_nodes(nd)
    body = nd.ramp(b, [(0.0, e2f.rgba(0.62, 0.255, 0.018)), (0.5, e2f.rgba(0.74, 0.36, 0.030)), (1.0, e2f.rgba(0.80, 0.47, 0.070))])
    c = nd.mix(nd.ramp(a, [(0.02, e2f.gray(1)), (0.34, e2f.gray(0))]), body, e2f.rgba(0.70, 0.56, 0.33))
    c = nd.mix(nd.ramp(a, [(0.86, e2f.gray(0)), (1.0, e2f.gray(0.55))]), c, e2f.rgba(0.80, 0.60, 0.24))
    nd.set(bsdf, "Base Color", c)
    return mat


CORN_R, CORN_H = 0.066, 0.400


def corn_cylinder(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="corn", loose=26):
    """A tall glass cylinder (0.14 across, 0.40 tall) on a turned base, brass ring and plate at 58%, a funnel above it.
    set_corn(d, level); key_fill(d, a, b, level0, level1)."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    z = tp.round_base(col, r, name, 0.094, 0.024)
    tm.tube(name + "_seat", CORN_R + 0.004, CORN_R + 0.009, z - 0.002, z + 0.007, col, brass(), parent=r, seg=96)
    R = CORN_R
    glass = thin_glass("tb_corn_glass", (0.965, 0.985, 0.98), 0.9)
    tm.vlathe(name + "_glass", [(z, R), (z, R + 0.003), (z + CORN_H, R + 0.003), (z + CORN_H, R)], 128, col, [glass], parent=r)
    tm.tube(name + "_rim", R - 0.0004, R + 0.0036, z + CORN_H, z + CORN_H + 0.0034, col, pm("glass_rim", (0.62, 0.74, 0.72), 0.08, **{"Coat Weight": 1.0}), parent=r, seg=128)
    # the scale: a brass strip at the right with a tick every tenth, a ring and a plate at 58%
    mark = z + CORN_H * 0.58
    tm.tube(name + "_mark", R + 0.0034, R + 0.0062, mark - 0.0016, mark + 0.0016, col, brass(), parent=r, seg=128)
    sx = R + 0.0105
    tm.rod(name + "_post", (sx, 0, z - 0.004), (sx, 0, z + CORN_H), 0.0028, col, brass(), r, 16)
    rods(name + "_ticks", [((sx, 0, z + CORN_H * i / 10), (sx + (0.013 if i in (0, 5, 10) else 0.008), 0, z + CORN_H * i / 10), 0.0010) for i in range(11)], col, brass(), r)
    tm.ball(name + "_finial", 0.0052, (sx, 0, z + CORN_H + 0.002), col, brass(), 24, r)
    tm.rod(name + "_arm", (sx, 0, mark), (sx + 0.022, 0, mark), 0.0020, col, brass(), r, 12)
    plate(col, "58%", 0.070, 0.036, r, name + "_plate", (sx + 0.052, -0.001, mark - 0.018), 0, 0.027)
    # the funnel, on an arm from the back
    ft = z + CORN_H + 0.030
    tin = m["alu"]
    tm.vlathe(name + "_funnel", [(ft, 0.0105), (ft + 0.018, 0.0115), (ft + 0.060, 0.050), (ft + 0.066, 0.050), (ft + 0.066, 0.0485), (ft + 0.060, 0.0485), (ft + 0.019, 0.0100), (ft, 0.0092)], 72, col, [tin], parent=r)
    tm.tube(name + "_fring", 0.030, 0.0345, ft + 0.036, ft + 0.041, col, brass(), parent=r, seg=64)
    tm.rod(name + "_fpost", (0, 0.082, 0.010), (0, 0.082, ft + 0.0385), 0.0036, col, brass(), r, 20)
    tm.rod(name + "_farm", (0, 0.082, ft + 0.0385), (0, 0.033, ft + 0.0385), 0.0028, col, brass(), r, 16)
    # the corn: a shell of kernels against the glass, cut off at the level, and a top layer that rides on it
    corn = cached("tb_corn", _mat_corn)
    lv = tm.root_at(name + "_level", (0, 0, z), 0, col, r)
    rnd = random.Random(4)
    pts = []
    for ring_r, step in ((R - 0.0046, 0.0060), (R - 0.0100, 0.0068)):
        nz, na = int((CORN_H * 0.92) / step), int(2 * math.pi * ring_r / (step * 1.12))
        for j in range(nz):
            for i in range(na):
                a = 2 * math.pi * (i + 0.5 * (j % 2) + rnd.uniform(-0.28, 0.28)) / na
                q = ring_r + rnd.uniform(-0.0014, 0.0003)
                pts.append((q * math.cos(a), q * math.sin(a), z + 0.005 + (j + rnd.uniform(-0.3, 0.3)) * step))
    shell = _kernels(name + "_shell", pts, col, corn, r, 1)
    cut_kernels(shell, above=lv)
    fill = tm.cyl(name + "_fill", R - 0.0088, -CORN_H, -0.004, col, pm("corn_dark", (0.20, 0.085, 0.010), 0.8), parent=r, seg=64)
    top = []
    for lay in range(2):
        for i in range(330):
            q = (R - 0.0055) * math.sqrt((i + 0.5) / 330)
            a = i * 2.39996 + lay
            hz = 0.0145 * (1 - q / R) ** 1.0        # the heap under the funnel
            top.append((q * math.cos(a), q * math.sin(a), hz - 0.0015 - lay * 0.0045 + rnd.uniform(-0.0012, 0.0012)))
    tk = _kernels(name + "_top", top, col, corn, lv, 2)
    under = tm.vlathe(name + "_heap", [(-0.006, 0), (-0.006, R - 0.005), (-0.004, R - 0.005), (0.0095, 0)], 64, col, [pm("corn_dark", (0.20, 0.085, 0.010), 0.8)], parent=lv)
    # loose kernels on the table
    ls = []
    for i in range(loose):
        a, q = rnd.uniform(3.6, 6.1), 0.105 + 0.085 * rnd.random() ** 1.6
        ls.append((q * math.cos(a), q * math.sin(a), 0.0027))
    if ls:
        _kernels(name + "_loose", ls, col, corn, r, 9)
    d = {"root": r, "level": lv, "z": z, "spout": ft, "corn": corn, "fill": fill, "body": [shell, fill, tk, under], "name": name, "col": col}
    set_corn(d, 0.58)
    return d


def set_corn(d, level, frame=None):
    d["level"].location.z = d["z"] + CORN_H * max(0.0, level)
    _k(d["level"], "location", frame, 2)
    f = d["fill"]                               # its lathe axis is X: x = -CORN_H is the bottom when it is full size
    f.scale.x = max(0.01, level)
    f.location.z = d["z"] + CORN_H * max(0.01, level)
    _k(f, "scale", frame, 0)
    _k(f, "location", frame, 2)
    _hide(d["body"], level <= 0.004, frame)


def key_fill(d, a, b, level0=0.0, level1=0.58, speed=1.1, lead=8):
    """Fill from level0 at frame a to level1 at frame b (steadily), with kernels falling from the funnel from a - lead to b."""
    seq = _seq()
    lv = d["level"]
    set_corn(d, level0, a)
    if level0 <= 0.004:
        set_corn(d, 0.005, a + 1)
    set_corn(d, level1, b)
    for o in (lv, d["fill"]):
        seq.set_linear(o, {a, a + 1, b})
    run = speed * (b - a + lead) / 30.0
    rnd = random.Random(7)
    zz, pts = d["spout"] + 0.012, []
    while zz < d["spout"] + run:
        s = 0.0052
        pts.append((rnd.gauss(0, s), rnd.gauss(0, s), zz))
        zz += rnd.uniform(0.0012, 0.0036)
    tip = tm.root_at(d["name"] + "_spoutclip", (0, 0, d["spout"] + 0.002), 0, d["col"], d["root"])
    st = _kernels(d["name"] + "_stream", pts, d["col"], d["corn"], d["root"], 5)
    cut_kernels(st, above=tip, below=lv)
    e2f.key(st, "location", a - lead, (0, 0, 0))
    e2f.key(st, "location", b + 6, (0, 0, -speed * (b + 6 - a + lead) / 30.0))
    seq.set_linear(st)
    e2f.visible(st, a - lead, b + 12)
    d["stream"] = st
    return st


# ----------------------------------------------------------------------------- SHARES and the everyday models


def car(col, parent, name, loc, yaw, paint, van=False):
    """A generic car 0.030 long, dark glass, nobody in it."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    if van:
        body = [(-0.016, 0.0024), (-0.016, 0.0148), (0.007, 0.0148), (0.0115, 0.0092), (0.0158, 0.0080), (0.0163, 0.0024)]
        glass = [(0.0070, 0.0092), (0.0070, 0.0136), (0.0082, 0.0136), (0.0116, 0.0092)]
    else:
        body = [(-0.0155, 0.0022), (-0.0158, 0.0070), (-0.0135, 0.0077), (-0.0100, 0.0110), (0.0010, 0.0110), (0.0058, 0.0074), (0.0140, 0.0062), (0.0155, 0.0022)]
        glass = [(-0.0118, 0.0078), (-0.0095, 0.0102), (0.0004, 0.0102), (0.0040, 0.0076)]
    xz_solid(name + "_body", body, -0.0062, 0.0062, col, paint, r, 0.0009)
    xz_solid(name + "_glass", glass, -0.0064, 0.0064, col, dark_glass(), r, 0.0002)
    rods(name + "_wheels", [((x, -0.0066, 0.0025), (x, 0.0066, 0.0025), 0.0025) for x in (-0.0098, 0.0098)], col, m["matte_black"], r, 16)
    return r


def road_model(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="road", text=None):
    """A stretch of divided road with three small cars, 0.25 x 0.17."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    W, D = 0.25, 0.17
    z = board(col, r, name, W, D, 0.030 if text else 0.018)
    bx(name + "_grass", (W - 0.008, D - 0.008, 0.004), (0, 0, z + 0.002), col, grass(), r, 0.0008)
    z += 0.004
    bx(name + "_tar", (W - 0.008, 0.104, 0.0014), (0, 0, z + 0.0007), col, asphalt(), r, 0.0002)
    z += 0.0014
    line = pm("road_line", (0.62, 0.61, 0.57), 0.7)
    boxes(name + "_edge", [((W - 0.008, 0.0013, 0.0002), (0, s * q, z + 0.0001)) for s in (-1, 1) for q in (0.0475, 0.0065)], col, line, r)
    boxes(name + "_dash", [((0.014, 0.0013, 0.0002), (-0.105 + i * 0.0263, s * 0.027, z + 0.0001)) for i in range(9) for s in (-1, 1)], col, line, r)
    bx(name + "_median", (W - 0.008, 0.0050, 0.0052), (0, 0, z + 0.0026), col, concrete(), r, 0.0012)
    for s in (-1, 1):
        boxes(f"{name}_rail{s}", [((W - 0.012, 0.0010, 0.0030), (0, s * 0.0560, z + 0.0062))], col, m["alu"], r, 0.0003)
        boxes(f"{name}_railpost{s}", [((0.0014, 0.0016, 0.0070), (-0.110 + i * 0.0220, s * 0.0572, z + 0.0035)) for i in range(11)], col, m["alu"], r)
    for i, (x, y, yw, c, v) in enumerate(((-0.060, -0.017, 0, (0.40, 0.035, 0.025), False), (0.035, -0.037, 0, (0.60, 0.60, 0.58), True), (0.066, 0.018, 180, (0.030, 0.090, 0.21), False), (-0.030, 0.037, 180, (0.18, 0.19, 0.20), False))):
        car(col, r, f"{name}_car{i}", (x, y, z), yw, pm(f"car{i}", c, 0.22, **{"Coat Weight": 1.0, "Coat Roughness": 0.04}), v)
    for i, x in enumerate((-0.080, 0.055)):       # road lamps on the far side
        h = 0.074
        rods(f"{name}_mast{i}", [((x, 0.066, z - 0.001), (x, 0.066, z + h), 0.0010), ((x, 0.066, z + h), (x, 0.044, z + h + 0.003), 0.0008)], col, m["alu"], r)
        bx(f"{name}_head{i}", (0.0040, 0.010, 0.0014), (x, 0.040, z + h + 0.0028), col, m["alu"], r, 0.0004)
    for i, q in enumerate(((-0.112, 0.074), (-0.040, 0.075), (-0.020, 0.072), (0.015, 0.075), (0.092, 0.073), (0.112, 0.076), (-0.112, -0.073), (0.108, -0.073))):
        tree(col, r, f"{name}_tree{i}", (*q, z - 0.0016), 0.024 + 0.005 * (i % 3), 20 + i)
    if text:
        plate(col, text, 0.024 * 0.62 * len(text) * 0.62 + 0.030, 0.020, r, name + "_plate", (0, -D / 2 - 0.0014, 0.005), 0, 0.0145)
    return {"root": r, "top": z}


BOXCOLORS = ((0.36, 0.055, 0.030), (0.035, 0.115, 0.24), (0.10, 0.23, 0.13), (0.48, 0.22, 0.040), (0.40, 0.41, 0.41), (0.055, 0.21, 0.24))


def containers(col, parent, name, spots, size=(0.0300, 0.0110, 0.0115)):
    """Shipping containers with ribbed sides: spots = [(x, y, z of the bottom, color index), ...]."""
    L, W, H = size
    out = []
    for i, (x, y, z, c) in enumerate(spots):
        mat = enamel(f"cont{c % 6}", BOXCOLORS[c % 6], 0.5, 0.1)
        it = [((L, W * 0.93, H), (x, y, z + H / 2))]
        n = 11
        it += [((L / n * 0.5, W, H * 0.80), (x + L * ((k + 0.5) / n - 0.5) * 0.94, y, z + H / 2)) for k in range(n)]
        it += [((L * 1.002, W * 1.01, H * 0.09), (x, y, z + H * q)) for q in (0.045, 0.955)] + [((L * 0.03, W * 1.01, H), (x + s * L * 0.486, y, z + H / 2)) for s in (-1, 1)]
        out.append(boxes(f"{name}{i}", it, col, mat, parent))
    return out


def crane_model(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="crane", text=None, small=False):
    """A quayside container crane working a barge. 0.25 x 0.17 with the quay (small=True: 0.17 x 0.12), 0.24 tall.
    The hanging container: parts "trolley" (move along x) with cables and box."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    W, D = (0.185, 0.115) if small else (0.25, 0.17)
    z = board(col, r, name, W, D, 0.030 if text else 0.018)
    quay_x = 0.022
    x0, x1 = -W / 2 + 0.004, W / 2 - 0.004
    q = 0.010
    bx(name + "_quay", (quay_x - x0, D - 0.008, q), ((x0 + quay_x) / 2, 0, z + q / 2), col, concrete(), r, 0.0008)
    sea = cached("tb_sea", lambda: _mat_sea())
    bx(name + "_sea", (x1 - quay_x, D - 0.008, 0.0045), ((x1 + quay_x) / 2, 0, z + 0.00225), col, sea, r, 0.0002)
    boxes(name + "_fender", [((0.0022, 0.0050, 0.0062), (quay_x + 0.0008, -D / 2 + 0.018 + i * 0.024, z + 0.0056)) for i in range(int((D - 0.03) / 0.024) + 1)], col, m["matte_black"], r, 0.0006)
    zq = z + q
    boxes(name + "_rails", [((0.0012, D - 0.010, 0.0010), (x, 0, zq + 0.0005)) for x in (-0.058, 0.006)], col, m["dark_steel"], r)
    # the crane: portal legs, sills, a girder with the boom over the water, A-frame and stays
    paint = enamel("crane_paint", (0.075, 0.200, 0.330), 0.4, 0.2)
    lx, ly, hp, zg = (-0.058, 0.006), 0.027, 0.118, 0.134
    t = 0.0052
    B = [((t, t, zg), (x, s * ly, zq + 0.004 + zg / 2)) for x in lx for s in (-1, 1)]
    B += [((t * 1.05, 2 * ly + t, t * 1.1), (x, 0, zq + 0.0075)) for x in lx] + [((t * 0.9, 2 * ly, t), (x, 0, zq + zg)) for x in lx] + [((lx[1] - lx[0], t * 0.8, t), (sum(lx) / 2, s * ly, zq + 0.052)) for s in (-1, 1)]
    zb = zq + zg + 0.0045
    bx0, bx1 = -0.092, (0.082 if small else 0.112)
    B += [((bx1 - bx0, 0.0040, 0.0072), ((bx0 + bx1) / 2, s * 0.0085, zb)) for s in (-1, 1)] + [((0.0030, 0.017, 0.0040), (bx0 + 0.002 + (bx1 - bx0 - 0.004) * i / 12, 0, zb)) for i in range(13)]
    boxes(name + "_frame", B, col, paint, r, 0.0005)
    boxes(name + "_bogies", [((0.0065, 0.0085, 0.0046), (x, s * ly + o, zq + 0.0032)) for x in lx for s in (-1, 1) for o in (-0.006, 0.006)], col, m["dark_steel"], r, 0.0006)
    apex = (0.004, zq + zg + 0.050)
    G = [((lx[0], s * ly * 0.96, zq + 0.053), (lx[1], s * ly * 0.96, zq + zg - 0.002), 0.0014) for s in (-1, 1)]
    G += [((lx[1], s * 0.0105, zb), (apex[0], s * 0.004, apex[1]), 0.0021) for s in (-1, 1)] + [((lx[0], s * 0.0105, zb), (apex[0], s * 0.004, apex[1]), 0.0013) for s in (-1, 1)]
    G += [((apex[0], -0.004, apex[1]), (apex[0], 0.004, apex[1]), 0.0019)]
    rods(name + "_aframe", G, col, paint, r, 10)
    rods(name + "_stays", [((apex[0], s * 0.004, apex[1]), (x, s * 0.0085, zb + 0.003), 0.0007) for s in (-1, 1) for x in (bx1 - 0.006, bx1 * 0.55, bx0 + 0.006)], col, m["steel"], r, 6)
    bx(name + "_house", (0.026, 0.0190, 0.0125), (-0.066, 0, zb + 0.0098), col, enamel("band_white", (0.62, 0.61, 0.58), 0.4, 0.15), r, 0.0008)
    # rails and stairs, thin
    S = []
    for i in range(6):
        za, zc = zq + 0.012 + i * 0.020, zq + 0.032 + i * 0.020
        ya, yb = (-0.012, 0.012) if i % 2 else (0.012, -0.012)
        S.append(((lx[0] - 0.0042, ya, za), (lx[0] - 0.0042, yb, zc), 0.0008))
    rods(name + "_stairs", S, col, m["alu"], r, 6)
    # trolley, cables, spreader and its container
    tr = tm.root_at(name + "_trolley", (0.056 if small else 0.068, 0, 0), 0, col, r)
    bx(name + "_troll", (0.017, 0.0150, 0.0050), (0, 0, zb - 0.0056), col, m["dark"], tr, 0.0005)
    bx(name + "_cab", (0.0085, 0.0075, 0.0085), (-0.0125, 0, zb - 0.0125), col, dark_glass(), tr, 0.0008)
    zc = zq + 0.062
    rods(name + "_cables", [((sx * 0.0065, sy * 0.0040, zb - 0.007), (sx * 0.0095, sy * 0.0040, zc + 0.0150), 0.00032) for sx in (-1, 1) for sy in (-1, 1)], col, m["dark_steel"], tr, 5)
    boxes(name + "_spreader", [((0.0290, 0.0060, 0.0022), (0, 0, zc + 0.0138))] + [((0.0018, 0.0110, 0.0030), (s * 0.0140, 0, zc + 0.0128)) for s in (-1, 1)], col, enamel("spreader", (0.55, 0.30, 0.02), 0.45, 0.1), tr)
    containers(col, tr, name + "_held", [(0, 0, zc, 0)])
    # containers on the quay and a barge
    st = [(-0.026, -0.0125, 0, 1), (-0.026, 0.0000, 0, 3), (-0.026, 0.0125, 0, 2), (-0.026, 0.0000, 1, 4), (-0.026, 0.0125, 1, 0)]
    if not small:
        st += [(-0.096, y, k, (i * 2 + k * 3) % 6) for i, y in enumerate((-0.058, -0.045, -0.032, 0.040, 0.053)) for k in range(2 if i % 2 else 3)]
    containers(col, r, name + "_stack", [(x, y, zq + 0.0002 + k * 0.0117, c) for x, y, k, c in st])
    by = D - 0.030
    hx0, hx1 = quay_x + 0.010, min(x1 - 0.006, quay_x + (0.054 if small else 0.074))
    hc, hw = (hx0 + hx1) / 2, (hx1 - hx0) / 2
    out = [(hc - hw, -by / 2), (hc + hw, -by / 2), (hc + hw, by / 2 - 0.022), (hc + hw * 0.45, by / 2 - 0.002), (hc - hw * 0.45, by / 2 - 0.002), (hc - hw, by / 2 - 0.022)]
    tm.slab(name + "_hull", out, z + 0.003, z + 0.0125, col, enamel("hull", (0.16, 0.035, 0.028), 0.5, 0.1), 0.0008, r)
    tm.slab(name + "_deck", [(hc + (x - hc) * 0.94, y * 0.97) for x, y in out], z + 0.0125, z + 0.0132, col, m["gray"], 0, r)
    sp = []
    for i in range(int((by - 0.036) / 0.0122)):
        y = -by / 2 + 0.010 + i * 0.0122
        for k in range(2 if (i % 3) else 1):
            for j in range(2 if hw > 0.034 else 1):
                sp.append((hc + ((j - 0.5) * 0.0315 if hw > 0.034 else 0), y, z + 0.0134 + k * 0.0117, (i * 5 + k * 2 + j * 3) % 6))
    containers(col, r, name + "_cargo", sp)
    if text:
        plate(col, text, 0.024 * 0.62 * len(text) * 0.62 + 0.030, 0.020, r, name + "_plate", (0, -D / 2 - 0.0014, 0.005), 0, 0.0145)
    return {"root": r, "trolley": tr, "top": (apex[0], 0, apex[1])}


def _mat_sea():
    mat, nd, bsdf = e2f.material("tb_sea", Roughness=0.08, **{"Coat Weight": 0.5, "Coat Roughness": 0.04})
    co = e2f.object_coords(nd)
    n = nd.noise(60.0, 5.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.ramp(n, [(0.3, e2f.rgba(0.012, 0.055, 0.085)), (0.7, e2f.rgba(0.040, 0.130, 0.165))]))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(190.0, 4.0, 0.6, co), 0.45, 0.0014))
    return mat


def _mat_beacon(name, color, key):
    """Ribbed colored plastic over a row of lamps; the Value node `key` is their light, 0..1."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.14, **{"Base Color": e2f.rgba(*(0.42 * c + 0.004 for c in color)), "Coat Weight": 1.0, "Coat Roughness": 0.04, "Emission Color": e2f.rgba(*color)})
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    rib = nd.math("SINE", nd.math("MULTIPLY", sep.outputs["X"], 2400.0))
    cell = nd.math("ABSOLUTE", nd.math("SINE", nd.math("MULTIPLY", sep.outputs["X"], 150.0)))
    v = nd.math("POWER", nd.math("MAXIMUM", 0.0, nd.math("SUBTRACT", 1.0, nd.math("ABSOLUTE", nd.math("MULTIPLY", sep.outputs["Z"], 85.0)))), 0.7)
    lamp = nd.math("MULTIPLY", nd.math("ADD", 0.30, nd.math("MULTIPLY", nd.math("MULTIPLY", cell, v), 1.6)), nd.math("ADD", 0.85, nd.math("MULTIPLY", rib, 0.15)))
    nd.set(bsdf, "Emission Strength", nd.math("ADD", nd.math("MULTIPLY", nd.math("MULTIPLY", value(nd, key, 0.3), lamp), 2.3), 0.04))
    nd.set(bsdf, "Normal", nd.bump(rib, 0.25, 0.0006))
    return mat


def light_bar(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="lightbar", text=None, scale=1.0):
    """The light bar of an emergency vehicle on a piece of its white roof, 0.25 x 0.17 with the base. "left" (red), "right" (blue)."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    W, D = 0.25, 0.17
    z = board(col, r, name, W, D, 0.030 if text else 0.018)
    r2 = tm.root_at(name + "_up", (0, 0, z), 0, col, r)
    for s in (-1, 1):
        tm.vlathe(f"{name}_post{s}", [(0, 0), (0, 0.011), (0.003, 0.011), (0.006, 0.0045), (0.030, 0.0045), (0.030, 0)], 32, col, [brass()], loc=(s * 0.070, 0, 0), parent=r2)
    # the roof panel: a gently crowned sheet with two pressed ribs
    white = pm("roof_white", (0.66, 0.66, 0.65), 0.18, **{"Coat Weight": 1.0, "Coat Roughness": 0.03})

    def crown(x, y):
        rib = 0.0016 * sum(math.exp(-((y - q) / 0.0045) ** 2) for q in (-0.050, 0.050))
        return 0.043 - 0.60 * x * x - 1.15 * y * y + rib
    o = tm.grid(name + "_roof", -0.112, 0.112, -0.070, 0.070, 60, 60, crown, col, white, parent=r2)
    sm = o.modifiers.new("t", "SOLIDIFY")
    sm.thickness, sm.offset = 0.0016, -1
    zb = 0.0455
    bx(name + "_feet", (0.150, 0.020, 0.010), (0, 0, zb - 0.003), col, m["matte_black"], r2, 0.002)
    bx(name + "_tray", (0.190, 0.044, 0.0070), (0, 0, zb + 0.0050), col, pm("bar_black", (0.018, 0.018, 0.020), 0.35), r2, 0.0024)
    zl = zb + 0.0195
    red, blue = _mat_beacon(name + "_red", (1.0, 0.018, 0.010), "left"), _mat_beacon(name + "_blue", (0.010, 0.085, 1.0), "right")
    for s, mt in ((-1, red), (1, blue)):
        bx(f"{name}_lens{s}", (0.074, 0.040, 0.0220), (s * 0.0565, 0, zl), col, mt, r2, 0.0065)
        boxes(f"{name}_seam{s}", [((0.0012, 0.0404, 0.0224), (s * 0.0565, 0, zl))], col, m["matte_black"], r2, 0.0004)
    bx(name + "_mid", (0.0385, 0.038, 0.0200), (0, 0, zl - 0.0005), col, pm("bar_alu", (0.42, 0.43, 0.44), 0.30, 0.9), r2, 0.0022)
    boxes(name + "_midgrille", [((0.028, 0.0010, 0.0012), (0, -0.0192, zl - 0.0055 + i * 0.0032)) for i in range(5)], col, m["matte_black"], r2)
    bx(name + "_cap", (0.186, 0.030, 0.0014), (0, 0, zl + 0.0112), col, pm("bar_black", (0.018, 0.018, 0.020), 0.35), r2, 0.0005)
    if text:
        plate(col, text, 0.024 * 0.62 * len(text) * 0.62 + 0.020, 0.020, r, name + "_plate", (0, -D / 2 - 0.0014, 0.005), 0, 0.0128)
    r.scale = (scale,) * 3
    d = {"root": r, "left": red, "right": blue, "top": (0, 0, (z + zl + 0.012) * scale)}
    set_lightbar(d, 1.0, 0.25)
    return d


def set_lightbar(d, left=None, right=None, frame=None):
    for k, v in (("left", left), ("right", right)):
        if v is not None:
            set_val(d[k], k, v, frame)


def key_flash(d, a, b, period=10, low=0.06):
    """Red and blue in turn from frame a to b: `period` frames for one full turn."""
    f, i = a, 0
    h = max(3, period // 2)
    while f <= b:
        on = i % 2 == 0
        set_lightbar(d, 1.0 if on else low, low if on else 1.0, f)
        set_lightbar(d, 1.0 if on else low, low if on else 1.0, f + h - 2)
        f, i = f + h, i + 1


def phone_model(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="phone"):
    """A plain phone (0.13 tall) leaning on a turned stand, a small street map on its screen. Value "screen" 0..1."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    h = tp.round_base(col, r, name, 0.050)
    b = tm.root_at(name + "_body", (0, -0.004, h + 0.004), 0, col, r)
    b.rotation_euler = (rad(-14), 0, 0)
    W, H = 0.066, 0.134
    import desk_props as dp

    def rr(w, hh, q):
        return [(x, y + H / 2) for x, y in dp.rounded(w, hh, q, 8)]
    xz_solid(name + "_case", rr(W, H, 0.0095), -0.0036, 0.0036, col, pm("phone_case", (0.07, 0.075, 0.085), 0.3, 0.8), b, 0.0010)
    xz_solid(name + "_face", rr(W - 0.0024, H - 0.0024, 0.0085), -0.0040, -0.0030, col, dark_glass(), b, 0.0002)
    # the screen: streets, a river, a blue dot, drawn as flat glowing pieces
    val = cached("tb_screen_driver", lambda: None) if False else None  # noqa: F841
    mats = {}
    for k, c, g in (("land", (0.62, 0.66, 0.62), 0.55), ("street", (0.95, 0.95, 0.92), 0.95), ("water", (0.16, 0.42, 0.72), 0.8), ("park", (0.26, 0.52, 0.27), 0.6), ("dot", (0.010, 0.17, 1.0), 2.2)):
        mt, nd, bsdf = e2f.material(f"{name}_{k}", Roughness=0.12, **{"Base Color": e2f.gray(0.01), "Emission Color": e2f.rgba(*c)})
        nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", value(nd, "screen", 1.0), g))
        mats[k] = mt
    y = -0.0041
    w2, z0, z1 = W / 2 - 0.0045, 0.0050, H - 0.0050
    xz_solid(name + "_land", rr(2 * w2, z1 - z0, 0.0062), y - 0.0001, y, col, mats["land"], b, 0)
    boxes(name + "_park", [((0.018, 0.0001, 0.026), (-0.015, y - 0.00015, 0.098)), ((0.012, 0.0001, 0.020), (0.018, y - 0.00015, 0.026))], col, mats["park"], b)
    boxes(name + "_street", [((2 * w2, 0.0001, 0.0024), (0, y - 0.0003, q)) for q in (0.030, 0.058, 0.082, 0.112)] + [((0.0024, 0.0001, z1 - z0 - 0.002), (q, y - 0.00035, H / 2)) for q in (-0.0185, 0.0045)], col, mats["street"], b)

    def riv(bm):
        prev = None
        for i in range(31):
            u = -w2 + 2 * w2 * i / 30
            zc = 0.043 + 0.006 * math.sin(u * 110)
            cur = [bm.verts.new((u, y - 0.0002, zc + s * 0.0042)) for s in (-1, 1)]
            if prev:
                bm.faces.new((prev[0], cur[0], cur[1], prev[1]))
            prev = cur
    multi(name + "_water", riv, col, mats["water"], b)
    disc_y(name + "_halo", [(0, 0), (0, 0.0052), (0.0002, 0.0052), (0.0002, 0)], col, [mats["street"]], b, (0.0045, y - 0.0004, 0.082), 32)
    disc_y(name + "_dot", [(0, 0), (0, 0.0040), (0.0002, 0.0040), (0.0002, 0)], col, [mats["dot"]], b, (0.0045, y - 0.0007, 0.082), 32)
    tm.wire(name + "_rest", [(0, 0.018, h), (0, 0.030, h + 0.030), (0, 0.0225, h + 0.070)], 0.0020, col, brass(), r)
    boxes(name + "_lip", [((0.050, 0.016, 0.0040), (0, -0.0055, h + 0.0020))], col, brass(), r, 0.0010)
    return {"root": r, "mats": list(mats.values()), "top": (0, 0.028, h + 0.133)}


def set_screen(d, v, frame=None):
    for mt in d["mats"]:
        set_val(mt, "screen", v, frame)


def cell_tower(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="tower", h=0.25, base=True):
    """A lattice cell tower with three panel sectors, a cabinet and a small GPS dome at its foot."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    z = tp.round_base(col, r, name, 0.050) if base else 0.0
    bx(name + "_pad", (0.062, 0.050, 0.003), (0.003, 0, z + 0.0015), col, concrete(), r, 0.0005)
    z += 0.003
    H = h - z
    g = []
    n = 13

    def pt(t, k):
        q = 0.0175 * (1 - t) + 0.0048 * t
        a = rad(90 + 120 * k)
        return (-0.006 + q * math.cos(a), q * math.sin(a), z + H * t)
    ts = [1 - (1 - i / n) ** 1.12 for i in range(n + 1)]
    for a, b in zip(ts, ts[1:]):
        for k in range(3):
            g += [(pt(a, k), pt(b, k), 0.0010), (pt(b, k), pt(b, k + 1), 0.0006), (pt(a, k), pt(b, k + 1), 0.0005), (pt(a, k + 1), pt(b, k), 0.0005)]
    g.append(((-0.006, 0, z + H), (-0.006, 0, z + H + 0.020), 0.0007))
    steel = pm("tower_steel", (0.36, 0.37, 0.38), 0.42, 0.75)
    rods(name + "_mast", g, col, steel, r, 7)
    pan, arm = [], []
    for t, L in ((0.94, 0.030), (0.76, 0.024)):
        for k in range(3):
            a0 = rad(-90 + 120 * k)
            for s in (-1, 0, 1):
                a = a0 + s * 0.42
                q = 0.0215
                c = Vector((-0.006 + q * math.cos(a), q * math.sin(a), z + H * t))
                pan.append((c, a, L))
                arm.append(((-0.006, 0, z + H * t + s * 0.002), tuple(c), 0.0007))
    rods(name + "_arms", arm, col, steel, r, 6)

    def pn(bm):
        for c, a, L in pan:
            tp.bm_box(bm, -0.0012, 0.0012, -0.0030, 0.0030, -L / 2, L / 2, Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z"))
    multi(name + "_panels", pn, col, pm("panel_white", (0.62, 0.62, 0.60), 0.35), r)
    disc_y(name + "_dish", [(0, 0), (0, 0.0078), (0.0036, 0.0088), (0.0046, 0.0074), (0.0052, 0)], col, [pm("panel_white", (0.62, 0.62, 0.60), 0.35)], r, (-0.006, -0.0085, z + H * 0.60), 36)
    cab = enamel("cabinet", (0.42, 0.43, 0.42), 0.45, 0.1)
    bx(name + "_cab", (0.017, 0.013, 0.027), (0.0225, -0.008, z + 0.0135), col, cab, r, 0.0008)
    boxes(name + "_cabdoor", [((0.0145, 0.0004, 0.0235), (0.0225, -0.0147, z + 0.0135))], col, m["gray"], r)
    boxes(name + "_cabdoor2", [((0.0138, 0.0006, 0.0228), (0.0225, -0.0148, z + 0.0135))], col, cab, r)
    tm.ball(name + "_puck", 0.0036, (0.0225, -0.008, z + 0.0282), col, pm("panel_white", (0.62, 0.62, 0.60), 0.35), 24, r)
    lamp, _ = cached_emit("tower_lamp", (1.0, 0.05, 0.02), 6.0)
    tm.ball(name + "_beacon", 0.0016, (-0.006, 0, z + H + 0.021), col, lamp, 16, r)
    return {"root": r, "top": (-0.006, 0, z + H + 0.020)}


def cached_emit(name, color, s):
    mat = cached("tb_" + name, lambda: e2f.mat_emission("tb_" + name, color, s)[0])
    return mat, None


def tractor(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="tractor"):
    """A generic tractor, 0.135 long and 0.09 tall, a small receiver dome on its roof, on a strip of field. Faces -X."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    z = board(col, r, name, 0.175, 0.105, 0.016)
    soil = flock("soil", (0.045, 0.026, 0.014), (0.085, 0.052, 0.030), (0.13, 0.085, 0.052), 160.0, 0.6)
    o = tm.grid(name + "_soil", -0.083, 0.083, -0.048, 0.048, 90, 70, lambda x, y: z + 0.0032 + 0.0014 * math.cos(y * 2 * math.pi / 0.0137) + 0.0010 * noise.noise(Vector((x * 160, y * 160, 3))), col, soil, parent=r)
    o.modifiers.new("s", "SOLIDIFY").thickness = -0.003
    z += 0.0040
    b = tm.root_at(name + "_body", (0, 0, z), 0, col, r)
    paint, dark = enamel("tractor_paint", (0.40, 0.042, 0.022), 0.28, 0.6), pm("tractor_dark", (0.025, 0.026, 0.028), 0.5)
    rub, rim = pm("rubber", (0.016, 0.016, 0.017), 0.75), enamel("tractor_rim", (0.56, 0.555, 0.53), 0.35, 0.3)

    def wheel(nm, x, y, R, w, lugs):
        c = tm.root_at(nm, (x, y, R), 0, col, b)
        s = -1 if y < 0 else 1
        hw = w / 2
        prof = [(-hw, R * 0.56), (-hw * 1.02, R * 0.80), (-hw * 0.86, R * 0.92), (hw * 0.86, R * 0.92), (hw * 1.02, R * 0.80), (hw, R * 0.56)]
        disc_y(nm + "_tire", prof, col, [rub], c, seg=56)
        disc_y(nm + "_rim", [(-hw * 0.9, R * 0.57), (-hw * 0.9, R * 0.50), (-hw * 0.35, R * 0.46), (-hw * 0.2, R * 0.18), (-hw * 0.5, R * 0.16), (-hw * 0.5, 0), (hw * 0.5, 0), (hw * 0.5, R * 0.16), (hw * 0.2, R * 0.18), (hw * 0.35, R * 0.46), (hw * 0.9, R * 0.50), (hw * 0.9, R * 0.57)], col, [rim], c, seg=48)

        def lg(bm):
            for i in range(lugs):
                for q in (-1, 1):
                    a = 2 * math.pi * (i + (0.25 if q > 0 else 0)) / lugs
                    M_ = Matrix.Rotation(a, 4, "Y") @ Matrix.Translation((0, q * hw * 0.48, R * 0.945)) @ Matrix.Rotation(q * 0.55, 4, "Z")
                    tp.bm_box(bm, -R * 0.045, R * 0.045, -hw * 0.56, hw * 0.56, -R * 0.055, R * 0.055, M_)
        multi(nm + "_lugs", lg, col, rub, c)
        return s
    RR, RF = 0.0300, 0.0185
    for s in (-1, 1):
        wheel(f"{name}_wr{s}", 0.030, s * 0.0255, RR, 0.0165, 20)
        wheel(f"{name}_wf{s}", -0.040, s * 0.0215, RF, 0.0105, 18)
    # frame, hood with a grille, cab
    bx(name + "_chassis", (0.090, 0.017, 0.014), (-0.006, 0, 0.0265), col, dark, b, 0.0015)
    rods(name + "_axles", [((0.030, -0.022, RR), (0.030, 0.022, RR), 0.0046), ((-0.040, -0.019, RF), (-0.040, 0.019, RF), 0.0034)], col, dark, b, 14)
    xz_solid(name + "_hood", [(-0.0600, 0.0300), (-0.0610, 0.0440), (-0.0560, 0.0500), (-0.0060, 0.0550), (-0.0060, 0.0300)], -0.0115, 0.0115, col, paint, b, 0.0022)
    boxes(name + "_grille", [((0.0008, 0.0170, 0.0010), (-0.0611, 0, 0.0325 + i * 0.0021)) for i in range(5)], col, dark, b)
    boxes(name + "_sidevent", [((0.0150, 0.0004, 0.0009), (-0.0400 + 0.0, s * 0.0116, 0.0365 + i * 0.0022)) for i in range(5) for s in (-1, 1)], col, dark, b)
    lamp = pm("tractor_lamp", (0.75, 0.74, 0.68), 0.1, 0.2)
    boxes(name + "_lamps", [((0.0010, 0.0044, 0.0032), (-0.0608, s * 0.0066, 0.0455)) for s in (-1, 1)], col, lamp, b, 0.0004)
    cx0, cx1, zc0, zc1 = -0.0060, 0.0400, 0.0400, 0.0820
    xz_solid(name + "_cabglass", [(cx0 + 0.001, zc0), (cx0 + 0.004, zc1), (cx1 - 0.004, zc1), (cx1 - 0.001, zc0)], -0.0170, 0.0170, col, dark_glass(), b, 0.0010)
    P_ = []
    for s in (-1, 1):
        y = s * 0.0172
        P_ += [((cx0, y, zc0), (cx0 + 0.0035, y, zc1), 0.0011), ((cx1, y, zc0), (cx1 - 0.0035, y, zc1), 0.0011), ((0.0190, y, zc0), (0.0190, y, zc1), 0.0009), ((cx0, y, zc0), (cx1, y, zc0), 0.0012)]
    rods(name + "_pillars", P_, col, paint, b, 8)
    bx(name + "_roof", (0.0540, 0.0400, 0.0052), (0.0165, 0, zc1 + 0.0024), col, enamel("tractor_rim", (0.56, 0.555, 0.53), 0.35, 0.3), b, 0.0020)
    xz_solid(name + "_skirt", [(cx0, 0.028), (cx0, zc0 + 0.001), (cx1, zc0 + 0.001), (cx1, 0.028)], -0.0168, 0.0168, col, paint, b, 0.0010)
    for s in (-1, 1):       # fenders over the rear wheels
        arc = [(0.030 + (RR + 0.0035) * math.cos(rad(a)), RR + (RR + 0.0035) * math.sin(rad(a))) for a in range(20, 161, 10)]
        ins = [(0.030 + (RR + 0.0020) * math.cos(rad(a)), RR + (RR + 0.0020) * math.sin(rad(a))) for a in range(160, 19, -10)]
        xz_solid(f"{name}_fender{s}", arc + ins, s * 0.0255 - 0.0088, s * 0.0255 + 0.0088, col, paint, b, 0)
    rods(name + "_exhaust", [((-0.0135, -0.0085, 0.052), (-0.0135, -0.0085, 0.074), 0.0016), ((-0.0135, -0.0085, 0.057), (-0.0135, -0.0085, 0.067), 0.0025)], col, m["steel"], b, 14)
    boxes(name + "_steps", [((0.0090, 0.0040, 0.0010), (0.0000, -0.0195, 0.014 + i * 0.007)) for i in range(3)], col, dark, b)
    tm.vlathe(name + "_dome", [(0, 0), (0, 0.0062), (0.0020, 0.0062), (0.0040, 0.0048), (0.0050, 0.0022), (0.0052, 0)], 32, col, [pm("panel_white", (0.62, 0.62, 0.60), 0.35)], loc=(0.0020, 0, zc1 + 0.0048), parent=b)
    return {"root": r, "body": b, "top": (0.0020, 0, z + zc1 + 0.010)}


def airplane(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="airplane", scale=1.45):
    """Solar Superstorm's small airliner, on a plain turned stand."""
    d = tp.airliner(col, loc, yaw, parent, name)
    r, a = d["root"], d["plane"]
    for o in list(r.children):
        if o is not a:
            bpy.data.objects.remove(o, do_unlink=True)
    h = tp.round_base(col, r, name, 0.036, 0.012)
    tm.wire(name + "_wire", [(0, 0, h), (0, 0, 0.040), (0, 0, 0.0785)], 0.0012, col, brass(), r, smooth=False)
    a.location = (0, 0, 0.082)
    a.rotation_euler = (rad(-8), rad(-7), rad(24))
    r.scale = (scale,) * 3
    return {"root": r, "plane": a, "top": (0, 0, 0.0885 * scale)}


# ----------------------------------------------------------------------------- EVERYDAY


SAT_AT = (0.0, -0.02, 0.485)
ROW = (("phone", -0.520, 0.0), ("tower", -0.325, 0.0), ("tractor", -0.125, 0.0), ("crane", 0.110, 0.0), ("airplane", 0.335, 0.0), ("lightbar", 0.545, 0.0))


def _mat_thread(name):
    """A silk thread that lights up: "draw" 0..1 how far it has grown, "glow" its light, "phase" moves its beads (up)."""
    mat, nd, out = bare(name)
    at = nd.new("ShaderNodeAttribute", attribute_name="t")
    ln = nd.new("ShaderNodeAttribute", attribute_name="len")
    t = at.outputs["Fac"]
    draw, glow, phase = value(nd, "draw", 1.0), value(nd, "glow", 1.0), value(nd, "phase", 0.0)
    fr = nd.math("FRACT", nd.math("SUBTRACT", nd.math("DIVIDE", ln.outputs["Fac"], 0.16), phase))
    d = nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", fr, 0.5)), 0.16 / 0.012)
    bead = nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MULTIPLY", d, d), -1.0))
    c = nd.mix(bead, e2f.rgba(0.010, 0.100, 0.52), e2f.rgba(0.55, 0.85, 1.0))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", c)
    nd.set(em, "Strength", nd.math("MULTIPLY", glow, nd.math("ADD", 0.85, nd.math("MULTIPLY", bead, 2.4))))
    df = nd.new("ShaderNodeBsdfDiffuse", inputs={"Color": e2f.rgba(0.05, 0.10, 0.22)})
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], ad.inputs[0])
    nd.l.new(df.outputs[0], ad.inputs[1])
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("LESS_THAN", t, draw), mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(ad.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def thread(col, a, b, name, sag=0.030, r=0.0009, parent=None):
    """A thin thread from a up to b, hanging a little. dict(obj, mat)."""
    a, b = Vector(a), Vector(b)
    n, seg = 60, 6
    L = (b - a).length
    pts = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    verts, faces, ts = [], [], []
    for i, p in enumerate(pts):
        d = (pts[min(n, i + 1)] - pts[max(0, i - 1)]).normalized()
        u = d.cross(Vector((0, 1, 0)))
        u = u.normalized() if u.length > 1e-4 else Vector((1, 0, 0))
        v = d.cross(u)
        for k in range(seg):
            w = 2 * math.pi * k / seg
            verts.append(p + (u * math.cos(w) + v * math.sin(w)) * r)
            ts.append(i / n)
    for i in range(n):
        for k in range(seg):
            j = (k + 1) % seg
            faces.append((i * seg + k, i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.attributes.new("t", "FLOAT", "POINT").data.foreach_set("value", ts)
    me.attributes.new("len", "FLOAT", "POINT").data.foreach_set("value", [q * L for q in ts])
    mat = _mat_thread(name)
    me.materials.append(mat)
    o = P(e2f.link(bpy.data.objects.new(name, me), col), parent)
    return {"obj": o, "mat": mat, "a": a, "b": b}


def set_thread(d, t=None, glow=None, frame=None):
    if t is not None:
        set_val(d["mat"], "draw", t * 1.01, frame)
    if glow is not None:
        set_val(d["mat"], "glow", glow, frame)


def key_threads(d, start, each=6, dur=18):
    """The six threads grow up to the satellite one after another; returns the frame at which each arrives."""
    out = []
    for i, th in enumerate(d["threads"]):
        set_thread(th, 0.0, frame=start + i * each)
        set_thread(th, 1.0, frame=start + i * each + dur)
        out.append(start + i * each + dur)
    return out


def key_pulses(d, a, b, speed=0.6):
    """Beads of light run up the threads from frame a to b, `speed` meters a second (they stand still otherwise)."""
    seq = _seq()
    for i, th in enumerate(d["threads"]):
        seq.val_keys(th["mat"], "phase", [(a, i * 0.37), (b, i * 0.37 + speed / 0.16 * (b - a) / 30.0)], linear=True)


def everyday(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="every"):
    r = tm.root_at(name, loc, yaw, col, parent)
    y = -0.06
    mk = {
        "phone": lambda x: phone_model(col, (x, y, 0), 8, r),
        "tower": lambda x: cell_tower(col, (x, y, 0), 0, r, "etower", 0.215),
        "tractor": lambda x: tractor(col, (x, y, 0), 14, r),
        "crane": lambda x: crane_model(col, (x, y, 0), 10, r, "ecrane", small=True),
        "airplane": lambda x: airplane(col, (x, y, 0), 0, r),
        "lightbar": lambda x: light_bar(col, (x, y, 0), -10, r, "elightbar", scale=0.72),
    }
    models = {k: mk[k](x) for k, x, _ in ROW}
    s = tp.satellite(col, (0, 0, 0), 0, r, name + "_sat")
    sat = tm.root_at(name + "_satroot", SAT_AT, 0, col, r)
    b = s["body"]
    b.parent = sat
    b.location, b.rotation_euler, b.scale = (0, 0, 0), (rad(16), rad(-9), rad(-12)), (1.45,) * 3
    for o in [q for q in s["root"].children_recursive] + [s["root"]]:
        bpy.data.objects.remove(o, do_unlink=True)
    for q in (-0.05, 0.05):     # it hangs on two fine steel wires
        rods(f"{name}_hang{q}", [((q * 0.35, 0.0, 0.028), (q, 0.03, 1.2), 0.00030)], col, tm.mats()["steel"], sat, 5)
    bpy.context.view_layer.update()
    threads = []
    for i, (k, x, _) in enumerate(ROW):
        d = models[k]
        t = Vector(d["top"])
        a = d["root"].matrix_basis.to_3x3().normalized() @ t + d["root"].location
        end = Vector(SAT_AT) + Vector(((i - 2.5) * 0.0085, -0.006, -0.030))
        threads.append(thread(col, a, end, f"{name}_thread{i}", 0.006 if i < 2 else 0.018, parent=r))
    return {"root": r, "models": models, "satellite": sat, "threads": threads}


# ----------------------------------------------------------------------------- states


ROOM = dict(lamp=False, key=16.0, key_from=(-1.7, -2.0, 1.9), key_aim=(0.0, -0.05, 0.12), rim=1.6, rim_aim=(0, 0, 0.12), front=False, back=("jars", "cup", "books", "rolls"))


def _guess(col):
    d = {"plant": power_plant(col, (-0.390, -0.05, 0), 8), "ticker": ticker_board(col, (-0.050, -0.055, 0), 3), "cloths": [], "tags": []}
    for k, (x, y, tx) in enumerate(((0.262, -0.04, 0.262), (0.480, -0.05, 0.484))):
        d["cloths"].append(cloth_shape(col, (x, y, 0), 0, None, f"cloth{k}", k, 0.88))
        d["tags"].append(question_tag(col, (tx, -0.215, 0), 0, None, f"qtag{k}"))
    return d


def _surprise(col):
    d = {"plant": power_plant(col, (-0.200, -0.05, 0), 8), "ticker": ticker_board(col, (0.200, -0.055, 0), -4)}
    d["check_plant"] = check_disc(col, (-0.050, -0.205, 0), 0, None, "check0")
    d["check_ticker"] = check_disc(col, (0.290, -0.175, 0), 0, None, "check1")
    return d


def _bars(col):
    d = two_bars(col, (0, -0.08, 0))
    return d


def _shares(col):
    return {"road": road_model(col, (-0.300, -0.08, 0), 6, None, "road", "ROADS"), "crane": crane_model(col, (0, -0.08, 0), 6, None, "crane", "PORTS"),
            "lightbar": light_bar(col, (0.300, -0.08, 0), -4, None, "lightbar", "EMERGENCY SERVICES")}


STATES = {
    "GUESS": _guess, "SURPRISE": _surprise, "PINCLOCK": pin_clock,
    "RECORD": lambda c: record_chart(c, (0, -0.08, 0)), "THREE": lambda c: three_blocks(c, (0, -0.10, 0)),
    "BARS": _bars, "MONTH": lambda c: month_bar(c, (0, -0.10, 0)),
    "TWINS": lambda c: {"original": twin_box(c, (-0.170, -0.08, 0), 4, None, "original", "ORIGINAL"), "copy": twin_box(c, (0.170, -0.08, 0), 4, None, "copy", "COPY")},
    "CORN": lambda c: {"corn": corn_cylinder(c, (0, -0.08, 0))}, "SHARES": _shares, "EVERYDAY": everyday,
}
ROOM_OVER = {"EVERYDAY": dict(back=("jars", "books", "rolls")), "RECORD": dict(back=("jars", "rolls")), "CORN": dict(back=("jars", "books", "rolls"))}


def build_tablebits(state, room=True):
    """The table room (room=True) and one state's models. Returns the state's dict plus "col" and "room"."""
    rm = None
    if room:
        from table import build_table
        rm = build_table(**{**ROOM, **ROOM_OVER.get(state, {})})
    col = e2f.collection("tablebits_" + state.lower())
    d = dict(STATES[state](col))
    d["col"], d["room"] = col, rm
    c = bpy.context.scene.cycles
    c.transparent_max_bounces = max(16, c.transparent_max_bounces)
    return d


VIEWS = {   # state: [(view, target, az, dist, height above target, lens, fstop)]
    "GUESS": [("guess", (0.020, -0.06, 0.080), 91, 1.68, 0.36, 50, 2.8), ("plant", (-0.390, -0.05, 0.085), 100, 0.74, 0.16, 50, 4.0), ("ticker", (-0.050, -0.06, 0.110), 97, 0.66, 0.08, 50, 4.0),
              ("cloths", (0.375, -0.07, 0.085), 86, 0.98, 0.18, 50, 3.2)],
    "SURPRISE": [("surprise", (0.0, -0.08, 0.085), 92, 1.30, 0.26, 50, 2.8)],
    "PINCLOCK": [("pair", (0.0, -0.10, 0.100), 91, 1.08, 0.18, 50, 2.8), ("clock", (0.165, -0.10, 0.110), 96, 0.74, 0.05, 50, 4.0), ("pin", (-0.165, -0.10, 0.115), 84, 0.66, 0.16, 50, 4.0),
                 ("stage1", (0.0, -0.10, 0.125), 91, 1.08, 0.14, 50, 2.8), ("stage-1", (0.0, -0.10, 0.125), 91, 1.08, 0.18, 50, 2.8)],
    "RECORD": [("record", (0.0, -0.08, 0.190), 94, 1.50, 0.12, 50, 2.8), ("stack", (0.040, -0.08, 0.195), 98, 1.38, 0.09, 50, 3.2)],
    "THREE": [("three", (0.0, -0.10, 0.065), 94, 0.98, 0.20, 50, 3.2)],
    "BARS": [("bars", (0.0, -0.08, 0.090), 93, 1.24, 0.30, 50, 3.2)],
    "MONTH": [("month", (0.0, -0.10, 0.125), 92, 1.36, 0.28, 50, 3.2), ("day", (-0.225, -0.10, 0.145), 100, 0.92, 0.20, 50, 4.0)],
    "TWINS": [("twins", (0.0, -0.08, 0.105), 91, 1.08, 0.16, 50, 3.2), ("crack", (-0.165, -0.12, 0.155), 104, 0.46, 0.06, 50, 5.6)],
    "CORN": [("corn", (0.03, -0.08, 0.225), 94, 1.62, 0.12, 50, 2.8), ("level", (0.030, -0.08, 0.265), 98, 0.62, 0.09, 50, 4.0)],
    "SHARES": [("shares", (0.0, -0.08, 0.085), 91, 1.26, 0.30, 50, 3.2), ("road", (-0.300, -0.08, 0.045), 116, 0.58, 0.20, 50, 5.6), ("crane", (0.0, -0.08, 0.110), 104, 0.68, 0.13, 50, 5.6),
               ("lightbar", (0.300, -0.08, 0.075), 106, 0.52, 0.14, 50, 5.6)],
    "EVERYDAY": [("everyday", (0.0, -0.05, 0.222), 91, 1.94, 0.22, 50, 2.8), ("low", (-0.10, -0.05, 0.240), 122, 1.45, 0.03, 40, 2.8), ("satellite", (0.0, -0.03, 0.430), 100, 0.80, -0.10, 50, 3.2),
                 ("left", (-0.325, -0.06, 0.110), 98, 1.00, 0.12, 50, 3.2), ("right", (0.335, -0.06, 0.100), 86, 1.00, 0.14, 50, 3.2)],
}


def view(state, name):
    return next(v[1:] for v in VIEWS[state] if v[0] == name)


def camera(name, target, az, dist, height, lens=50, fstop=2.8):
    from table import camera as cam
    return cam(name, target, az, dist, height, lens, fstop)


def demo(state, d):
    """What each view (frame) of the test .blend shows besides the camera."""
    if state == "PINCLOCK":
        for f, t in ((0, 0), (2, 0), (3, 1), (4, -1)):
            stage(d, t, f)
        set_pin(d["pin"], amber=0.0, slide=(0, 0), frame=1)
        set_pin(d["pin"], amber=1.0, slide=(0.028, 0.020), frame=2)
        set_pin(d["pin"], amber=1.0, slide=(0.028, 0.020), frame=3)
        set_pin(d["pin"], amber=0.0, slide=(0, 0), frame=4)
    elif state == "RECORD":
        for i, b in enumerate(d["stack"]):
            set_drop(b, 0.0, 0)
            set_drop(b, 1.0 if i < 2 else 0.62, 1)
    elif state == "THREE":
        set_drop(d["blocks"][2], 0.80)
    elif state == "MONTH":
        set_bar(d["bar"], 1.0, 0)
        set_bar(d["bar"], 1 / 30, 1)
    elif state == "TWINS":
        set_crack(d["original"], 0.0)
    elif state == "CORN":
        key_fill(d["corn"], -60, 1, 0.0, 0.585)


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sys.path.insert(0, HERE)
    if "--bake-cloth" in argv:
        bake_cloth()
        sys.exit(0)
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "GUESS"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    D = build_tablebits(STATE)
    demo(STATE, D)
    for i, v in enumerate(views):
        e2f.cut_to(scene, camera("cam_" + v[0], *v[1:]), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], f"build {time.time() - t0:.1f}s", "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), flush=True)
