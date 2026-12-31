"""Solar Superstorm, set TOWN: the parts town.py puts together (houses, trees, grass, poles, cars, tents, fire).

Every lamp takes its strength from one node group, "town_lights", with the Value nodes windows, porch, street, tv, fire and
clock (seconds, for the flames): lights(...) makes it, lit(nd, "porch") uses it in a material or a lamp.
Geo (New Glenn's pad.Geo) collects plain parts; Cards collects flat cards with a UV map and one random number each.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils import noise as mnoise

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib"), HERE):
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import aurora as AU  # noqa: E402
from aurora import noise3, smooth, value, vec, vop  # noqa: E402

LIGHTS = "town_lights"
CONTROLS = ("windows", "porch", "street", "tv", "fire", "clock")


# ------------------------------------------------------------------ controls shared by every lamp

def lights(**start):
    g = bpy.data.node_groups.get(LIGHTS)
    if g:
        bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new(LIGHTS, "ShaderNodeTree")
    for name in CONTROLS:
        g.interface.new_socket(name, in_out="OUTPUT", socket_type="NodeSocketFloat")
    nd = e2f.Nodes(g)
    out = nd.new("NodeGroupOutput")
    for name in CONTROLS:
        nd.l.new(value(nd, name, start.get(name, 0.0)), out.inputs[name])
    return g


def lit(nd, name):
    n = nd.new("ShaderNodeGroup")
    n.node_tree = bpy.data.node_groups[LIGHTS]
    return n.outputs[name]


def lamp(col, name, kind, loc, power, color, control, aim=None, radius=0.1, angle=100, size=(1, 1), flicker=False):
    """A light whose strength follows one of the controls."""
    li = bpy.data.lights.new(name, kind)
    li.energy, li.color = power, color
    if kind == "AREA":
        li.shape, li.size, li.size_y = "RECTANGLE", size[0], size[1]
    else:
        li.shadow_soft_size = radius
    if kind == "SPOT":
        li.spot_size, li.spot_blend = math.radians(angle), 0.8
    li.use_nodes = True
    nd = e2f.Nodes(li.node_tree)
    em = next((n for n in nd.n if n.type == "EMISSION"), None) or nd.new("ShaderNodeEmission")
    out = next((n for n in nd.n if n.type == "OUTPUT_LIGHT"), None) or nd.new("ShaderNodeOutputLight")
    nd.l.new(em.outputs[0], out.inputs[0])
    s = lit(nd, control)
    if flicker:
        t = lit(nd, "clock")
        n = noise3(nd, vec(nd, nd.math("MULTIPLY", t, 3.1), 4.0, 1.0), 1.0, 2.0)
        s = nd.math("MULTIPLY", s, nd.math("ADD", 0.45, nd.math("MULTIPLY", n, 1.1)))
    nd.l.new(s, em.inputs["Strength"])
    o = bpy.data.objects.new(name, li)
    o.location = loc
    if aim is not None:
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return e2f.link(o, col)


def mat_lamp(name, color, strength, control):
    """A glowing lens (globe, street lamp glass) that follows a control and is pale glass when off."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.3, **{"Base Color": e2f.rgba(0.35, 0.34, 0.31), "Emission Color": e2f.rgba(*color)})
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", lit(nd, control), strength))
    mat.cycles.emission_sampling = "NONE"
    return mat


class Cards:
    """Flat four-cornered cards with a UV map and a random number each (attribute "rnd")."""

    def __init__(self):
        self.v, self.r, self.m = [], [], []

    def quad(self, a, b, c, d, rnd=0.5, mat=0):
        self.v += [tuple(a), tuple(b), tuple(c), tuple(d)]
        self.r.append(rnd)
        self.m.append(mat)

    def finish(self, name, col, mats, shadow=True):
        n = len(self.r)
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
        uv = me.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1] * n)
        at = me.attributes.new("rnd", "FLOAT", "FACE")
        at.data.foreach_set("value", self.r)
        me.polygons.foreach_set("material_index", self.m)
        for m in mats:
            me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        o.visible_shadow = shadow
        return e2f.link(o, col)


def bare(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd, out = AU._bare(mat.node_tree, "OUTPUT_MATERIAL")
    return mat, nd, out


def add_haze(mats, color, density, skip=()):
    """Morning air: fade finished materials toward one color with distance (camera rays only)."""
    for mat in mats:
        if mat.name in skip or mat.get("faded") or not mat.node_tree:
            continue
        mat["faded"] = True
        nd = e2f.Nodes(mat.node_tree)
        out = next((n for n in nd.n if n.type == "OUTPUT_MATERIAL"), None)
        if out is None or not out.inputs["Surface"].links:
            continue
        old = out.inputs["Surface"].links[0].from_socket
        dist = nd.new("ShaderNodeCameraData").outputs["View Distance"]
        f = nd.math("SUBTRACT", 1.0, nd.math("EXPONENT", nd.math("MULTIPLY", dist, -density)))
        f = nd.math("MULTIPLY", f, nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"])
        em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color)})
        mx = nd.new("ShaderNodeMixShader")
        nd.l.new(f, mx.inputs[0])
        nd.l.new(old, mx.inputs[1])
        nd.l.new(em.outputs[0], mx.inputs[2])
        nd.l.new(mx.outputs[0], out.inputs["Surface"])
        mat.cycles.emission_sampling = "NONE"


# ------------------------------------------------------------------ materials

def mat_clapboard(name, c):
    mat, nd, bsdf = e2f.material(name, Roughness=0.62)
    co = e2f.object_coords(nd)
    z = P._sep(nd, co)["Z"]
    fr = nd.math("FRACT", nd.math("DIVIDE", z, 0.125))
    ln = smooth(nd, fr, 0.10, 0.0)
    dirt = nd.noise(0.7, 6.0, 0.62, co)
    streak = smooth(nd, nd.noise(1.0, 4.0, 0.6, P._map(nd, co, (3.0, 3.0, 0.25))), 0.45, 0.75)
    base = nd.mix(nd.math("MULTIPLY", dirt, 0.45), e2f.rgba(*c), e2f.rgba(c[0] * 0.55, c[1] * 0.53, c[2] * 0.48))
    base = nd.mix(nd.math("MULTIPLY", streak, 0.22), base, e2f.rgba(c[0] * 0.4, c[1] * 0.4, c[2] * 0.38))
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", ln, 0.75), base, e2f.rgba(c[0] * 0.18, c[1] * 0.18, c[2] * 0.18)))
    nd.set(bsdf, "Normal", nd.bump(fr, strength=0.5, distance=0.02))
    return mat


def mat_shingles(name="shingles", c=(0.050, 0.048, 0.050)):
    mat, nd, bsdf = e2f.material(name, Roughness=0.9)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    row = nd.math("DIVIDE", s["Z"], 0.095)
    fr = nd.math("FRACT", row)
    n = noise3(nd, vec(nd, nd.math("MULTIPLY", nd.math("ADD", s["X"], s["Y"]), 3.2), nd.math("MULTIPLY", nd.math("FLOOR", row), 7.31), 0.0), 1.0, 0.0)
    big = nd.noise(0.5, 5.0, 0.6, co)
    base = nd.mix(n, e2f.rgba(c[0] * 0.5, c[1] * 0.5, c[2] * 0.5), e2f.rgba(c[0] * 1.7, c[1] * 1.6, c[2] * 1.5))
    base = nd.mix(nd.math("MULTIPLY", big, 0.4), base, e2f.rgba(c[0] * 0.6, c[1] * 0.7, c[2] * 0.5))
    nd.set(bsdf, "Base Color", nd.mix(smooth(nd, fr, 0.16, 0.0), base, e2f.gray(0.008)))
    nd.set(bsdf, "Normal", nd.bump(fr, strength=0.5, distance=0.012))
    return mat


def mat_window(name="window"):
    """A lit window seen from the street: a warm room behind glass, curtains at the sides. Dark, reflecting glass when off."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.06, **{"Base Color": e2f.rgba(0.012, 0.014, 0.018), "Coat Weight": 0.6})
    uv = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    r = nd.new("ShaderNodeAttribute", attribute_name="rnd").outputs["Fac"]
    r2 = nd.math("FRACT", nd.math("MULTIPLY", r, 17.31))
    x = nd.math("ABSOLUTE", nd.math("SUBTRACT", uv["X"], 0.5))
    fold = nd.math("ADD", 0.72, nd.math("MULTIPLY", nd.math("SINE", nd.math("ADD", nd.math("MULTIPLY", uv["X"], 74.0), nd.math("MULTIPLY", uv["Y"], 2.0))), 0.18))
    edge = nd.math("ADD", nd.mixf(r2, 0.10, 0.34), nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, uv["Y"]), 0.07))
    cur = smooth(nd, nd.math("SUBTRACT", x, edge), 0.0, 0.012)
    room = nd.math("ADD", 0.30, nd.math("MULTIPLY", smooth(nd, uv["Y"], 0.15, 0.95), 0.75))
    blob = noise3(nd, vec(nd, nd.math("MULTIPLY", uv["X"], 2.6), nd.math("MULTIPLY", uv["Y"], 3.0), nd.math("MULTIPLY", r, 91.0)), 1.0, 1.0)
    furn = smooth(nd, nd.math("ADD", uv["Y"], nd.math("MULTIPLY", nd.math("SUBTRACT", blob, 0.5), 1.3)), 0.20, 0.27)
    room = nd.math("MULTIPLY", room, nd.math("ADD", 0.25, nd.math("MULTIPLY", furn, 0.75)))
    k = nd.mixf(cur, room, nd.math("MULTIPLY", fold, 0.62))
    blind = nd.math("GREATER_THAN", r2, 0.80)                                      # a few with the shade pulled down
    r3 = nd.math("FRACT", nd.math("MULTIPLY", r, 53.7))                             # windows light one after another as the control rises
    on = smooth(nd, nd.math("SUBTRACT", nd.math("MULTIPLY", lit(nd, "windows"), 1.15), r3), 0.0, 0.12)
    k = nd.mixf(blind, k, nd.math("MULTIPLY", nd.math("ADD", 0.45, nd.math("MULTIPLY", uv["Y"], 0.2)), 1.0))
    c = nd.mix(r, e2f.rgba(1.0, 0.42, 0.11), e2f.rgba(1.0, 0.62, 0.26))
    nd.set(bsdf, "Emission Color", c)
    k = nd.math("MULTIPLY", k, nd.math("ADD", 0.55, nd.math("MULTIPLY", r, 0.75)))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", k, value(nd, "gain", 1.35)), on))
    mat.cycles.emission_sampling = "NONE"
    return mat


def mat_lawn(name="lawn", near=(0.030, 0.052, 0.014), dry=(0.075, 0.072, 0.028)):
    mat, nd, bsdf = e2f.material(name, Roughness=0.95)
    co = e2f.object_coords(nd)
    big, mid, fine = nd.noise(0.05, 5.0, 0.6, co), nd.noise(0.7, 6.0, 0.7, co), nd.noise(26.0, 4.0, 0.75, co)
    c = nd.mix(smooth(nd, nd.math("ADD", nd.math("MULTIPLY", big, 0.6), nd.math("MULTIPLY", mid, 0.4)), 0.38, 0.66), e2f.rgba(*near), e2f.rgba(*dry))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.60, 0.35), 0.8), c, e2f.rgba(0.006, 0.010, 0.004))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", fine, nd.math("MULTIPLY", mid, 0.6)), strength=0.7, distance=0.05))
    return mat


def mat_road(name="road"):
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    big, fine = nd.noise(0.25, 6.0, 0.6, co), nd.noise(60.0, 4.0, 0.75, co)
    c = nd.mix(big, e2f.gray(0.028), e2f.gray(0.062))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.55, 0.75), 0.5), c, e2f.gray(0.13))
    track = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("ABSOLUTE", s["X"]), 1.75))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", track, 0.75)), 0.35, 0.05), 0.35), c, e2f.gray(0.022))
    patch = smooth(nd, nd.noise(0.17, 1.0, 0.3, co), 0.600, 0.604)
    c = nd.mix(nd.math("MULTIPLY", patch, 0.6), c, e2f.gray(0.017))
    vo = nd.new("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", inputs={"Scale": 0.30})
    nd.l.new(vop(nd, "ADD", co, vop(nd, "SCALE", nd.noise(0.9, 5.0, 0.6, co, out="Color"), scale=1.8)), vo.inputs["Vector"])
    crack = nd.math("MULTIPLY", nd.math("LESS_THAN", vo.outputs["Distance"], 0.0045), smooth(nd, nd.noise(0.2, 2.0, 0.5, co), 0.46, 0.56))
    c = nd.mix(crack, c, e2f.gray(0.006))
    wear = smooth(nd, nd.noise(5.0, 6.0, 0.7, co), 0.34, 0.50)
    yel = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("ABSOLUTE", s["X"]), 0.13)), 0.05)
    wht = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("ABSOLUTE", s["X"]), 3.25)), 0.05)
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", yel, wear), 0.85), c, e2f.rgba(0.42, 0.26, 0.030))
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", wht, wear), 0.75), c, e2f.gray(0.40))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.50, nd.math("MULTIPLY", big, 0.35)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("SUBTRACT", fine, nd.math("MULTIPLY", crack, 2.0)), strength=0.35, distance=0.008))
    return mat


def mat_leaf(name, a, b):
    mat, nd, bsdf = e2f.material(name, Roughness=0.7)
    r = nd.new("ShaderNodeAttribute", attribute_name="rnd").outputs["Fac"]
    c = nd.mix(r, e2f.rgba(*a), e2f.rgba(*b))
    nd.set(bsdf, "Base Color", c)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    tl = nd.new("ShaderNodeBsdfTranslucent")
    nd.l.new(c, tl.inputs["Color"])
    mx = nd.new("ShaderNodeMixShader", inputs={0: 0.35})
    nd.l.new(bsdf.outputs[0], mx.inputs[1])
    nd.l.new(tl.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


def mat_wood(name, c, rough=0.88, axis="Z"):
    mat, nd, bsdf = e2f.material(name, Roughness=rough)
    co = e2f.object_coords(nd)
    st = {"Z": (9.0, 9.0, 0.5), "X": (0.5, 9.0, 9.0), "Y": (9.0, 0.5, 9.0)}[axis]
    g = nd.noise(2.2, 6.0, 0.65, P._map(nd, co, st))
    nd.set(bsdf, "Base Color", nd.mix(g, e2f.rgba(c[0] * 0.45, c[1] * 0.42, c[2] * 0.40), e2f.rgba(c[0] * 1.5, c[1] * 1.5, c[2] * 1.45)))
    nd.set(bsdf, "Normal", nd.bump(g, strength=0.5, distance=0.012))
    return mat


# ------------------------------------------------------------------ houses

class Town:
    """Collects the houses of one street: the plain parts, the window cards and the lamps."""

    def __init__(self, col):
        self.col = col
        self.M = {}
        self.win = Cards()
        self.n = 0

    def shared(self):
        if not self.M:
            self.M = {"trim": e2f.mat_plain("trim", (0.46, 0.46, 0.44), rough=0.6), "roof": mat_shingles(), "brick": e2f.mat_plain("brick", (0.16, 0.065, 0.045), rough=0.9),
                      "found": e2f.mat_plain("foundation", (0.17, 0.165, 0.155), rough=0.95), "deck": mat_wood("porch_deck", (0.16, 0.14, 0.12), axis="X"),
                      "door": e2f.mat_plain("door", (0.10, 0.030, 0.024), rough=0.45), "globe": mat_lamp("porch_globe", (1.0, 0.70, 0.36), 9.0, "porch"),
                      "metal": e2f.mat_plain("house_metal", (0.03, 0.03, 0.032), rough=0.4, metallic=0.7)}
            self.glass = mat_window()
        return self.M

    def house(self, x, y, yaw, w=8.6, d=9.0, floors=2, color=(0.42, 0.42, 0.39), pitch=0.72, porch="full", room=False, near=True, garage=False):
        """The front faces -v in the house's own frame; yaw turns it (0 = front to -Y, 90 = front to +X). room=True leaves the
        ground-floor front window open onto a furnished room with a television."""
        S = self.shared()
        rng = random.Random(int(x * 13 + y * 7) + 5)
        i, self.n = self.n, self.n + 1
        mats = [mat_clapboard(f"clap_{i}", color)] + [S[k] for k in ("trim", "roof", "brick", "found", "deck", "door", "globe", "metal")]
        CL, TR, RF, BR, FO, DK, DR, GL, ME = range(9)
        a = math.radians(yaw)
        c, s = math.cos(a), math.sin(a)
        at = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)
        z0 = 0.55
        h = z0 + 2.75 * floors + 0.15
        pk = pitch * w / 2
        g = P.Geo()
        bx = lambda u, v, z, su, sv, sz, m: g.box(at(u, v, z), (su, sv, sz), m, a)
        W, D = w / 2, d / 2
        bx(0, 0, z0 / 2 - 0.2, w - 0.06, d - 0.06, z0 + 0.4, FO)
        # walls: gable ends face front and back
        ru0, ru1, rz0, rz1 = -W + 0.95, -W + 3.55, z0 + 0.62, z0 + 2.25                 # the open front window of the TV house
        front = [at(-W, -D, z0), at(W, -D, z0), at(W, -D, h), at(0, -D, h + pk), at(-W, -D, h)]
        if room:
            p = [at(-W, -D, z0), at(W, -D, z0), at(W, -D, h), at(0, -D, h + pk), at(-W, -D, h), at(ru0, -D, rz0), at(ru1, -D, rz0), at(ru1, -D, rz1), at(ru0, -D, rz1),
                 at(-W, -D, rz1), at(W, -D, rz1), at(-W, -D, rz0), at(W, -D, rz0)]
            g.add(p, [(0, 1, 12, 6, 5, 11), (11, 5, 8, 9), (6, 12, 10, 7), (9, 8, 7, 10, 2, 3, 4)], CL)
        else:
            g.add(front, [(0, 1, 2, 3, 4)], CL)
        g.add([at(W, D, z0), at(-W, D, z0), at(-W, D, h), at(0, D, h + pk), at(W, D, h)], [(0, 1, 2, 3, 4)], CL)
        for sd in (-1, 1):
            g.add([at(sd * W, -D, z0), at(sd * W, D, z0), at(sd * W, D, h), at(sd * W, -D, h)], [(0, 1, 2, 3)], CL)
        e, k = 0.42, pitch
        for sd in (-1, 1):                                                              # roof slabs
            lo = [at(0, -D - e, h + pk + 0.04), at(sd * (W + e), -D - e, h - e * k + 0.04), at(sd * (W + e), D + e, h - e * k + 0.04), at(0, D + e, h + pk + 0.04)]
            hi = [(q[0], q[1], q[2] + 0.17) for q in lo]
            g.add(lo + hi, [(0, 1, 2, 3), (4, 5, 6, 7), (1, 2, 6, 5)], RF)
            for v in (-D - e - 0.012, D + e + 0.012):                                   # bargeboards
                g.beam(at(0, v, h + pk + 0.09), at(sd * (W + e), v, h - e * k + 0.09), 0.045, TR, h=0.24)
            g.beam(at(sd * (W + e), -D - e, h - e * k + 0.07), at(sd * (W + e), D + e, h - e * k + 0.07), 0.11, TR)      # gutter
        for su in (-1, 1):
            for sv in (-1, 1):
                bx(su * W, sv * D, (h + z0) / 2, 0.17, 0.17, h - z0, TR)
        bx(0, -D - 0.015, z0 + 0.05, w, 0.05, 0.16, TR)
        ch = rng.choice((-1, 1)) * w * 0.22
        bx(ch, d * 0.16, h + pk * 0.75, 0.75, 0.75, pk * 0.9 + 1.1, BR)
        bx(ch, d * 0.16, h + pk * 1.2 + 0.62, 0.86, 0.86, 0.10, FO)

        def window(u, v, z, ww, hh, side):
            """side: 'f', 'b' (front, back) or +1, -1 (the long walls)"""
            if side in ("f", "b"):
                q = -1 if side == "f" else 1
                pt = lambda du, out, dz: at(u - q * du, v + q * out, z + dz)
                fr = lambda du, dz, su, sz, out, m: bx(u + du, v + q * out, z + dz, su, 0.07, sz, m)
            else:
                q = side
                pt = lambda du, out, dz: at(v + q * out, u + q * du, z + dz)
                fr = lambda du, dz, su, sz, out, m: bx(v + q * out, u + du, z + dz, 0.07, su, sz, m)
            hw, hz = ww / 2, hh / 2
            self.win.quad(pt(-hw, 0.012, -hz), pt(hw, 0.012, -hz), pt(hw, 0.012, hz), pt(-hw, 0.012, hz), rng.random())
            for sg in (-1, 1):
                fr(sg * (hw + 0.05), 0, 0.12, hh + 0.24, 0.03, TR)
            fr(0, hz + 0.06, ww + 0.30, 0.15, 0.04, TR)
            fr(0, -hz - 0.05, ww + 0.34, 0.09, 0.06, TR)
            fr(0, 0.0, ww, 0.055, 0.02, TR)
            fr(0, 0.0, 0.035, hh, 0.012, TR)

        # the front: a door, windows, a porch
        du = W * 0.28 if not room else W * 0.42
        for fl in range(floors):
            zz = z0 + 1.45 + 2.75 * fl
            us = (-W * 0.52, W * 0.52) if w < 9.5 else (-W * 0.6, 0.0, W * 0.6)
            for u in us:
                if fl == 0:
                    if room or u > 0.2:
                        continue
                window(u, -D, zz, 1.05, 1.5, "f")
            for v in (-D * 0.55, D * 0.05, D * 0.6):
                if fl == 0 and garage and v > 0:
                    continue
                if room and fl == 0 and v < -D * 0.5:
                    continue
                window(v, W, zz, 0.95, 1.45, 1)
                window(v, -W, zz, 0.95, 1.45, -1)
            window(-W * 0.5, D, zz, 1.0, 1.4, "b")
            window(W * 0.5, D, zz, 1.0, 1.4, "b")
        window(0, -D, h + pk * 0.36, 0.75, 0.95, "f")
        bx(du, -D - 0.02, z0 + 1.08, 0.98, 0.07, 2.12, DR)
        for sg in (-1, 1):
            bx(du + sg * 0.55, -D - 0.03, z0 + 1.12, 0.12, 0.08, 2.24, TR)
        bx(du, -D - 0.03, z0 + 2.27, 1.36, 0.09, 0.16, TR)
        self.win.quad(at(du - 0.28, -D - 0.062, z0 + 1.35), at(du + 0.28, -D - 0.062, z0 + 1.35), at(du + 0.28, -D - 0.062, z0 + 1.95), at(du - 0.28, -D - 0.062, z0 + 1.95), rng.random())
        g.ball(at(du + 0.38, -D - 0.09, z0 + 1.0), 0.035, ME, 8)
        pd = 2.1
        u0, u1 = (-W, W) if porch == "full" else (0.0, W)
        if porch:
            um, pw = (u0 + u1) / 2, u1 - u0
            bx(um, -D - pd / 2, z0 - 0.09, pw, pd, 0.10, DK)
            bx(um, -D - pd + 0.02, z0 - 0.17, pw, 0.05, 0.22, TR)
            for t in range(9):
                q = u0 + 0.1 + (pw - 0.2) * t / 8
                bx(q, -D - pd + 0.10, 0.18, 0.09, 0.09, 0.45, FO)
            posts = 4 if porch == "full" else 3
            pz = z0 + 2.45
            for t in range(posts):
                q = u0 + 0.12 + (pw - 0.24) * t / (posts - 1)
                bx(q, -D - pd + 0.12, z0 + 1.2, 0.13, 0.13, 2.45, TR)
                bx(q, -D - pd + 0.12, pz - 0.05, 0.22, 0.22, 0.09, TR)
            bx(um, -D - pd + 0.12, pz + 0.07, pw, 0.16, 0.18, TR)
            q0 = [at(u0 - 0.25, -D - pd - 0.30, pz + 0.12), at(u1 + 0.25, -D - pd - 0.30, pz + 0.12), at(u1 + 0.25, -D, pz + 0.80), at(u0 - 0.25, -D, pz + 0.80)]
            q1 = [(p_[0], p_[1], p_[2] + 0.12) for p_ in q0]
            g.add(q0 + q1, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], RF)
            g.beam(at(u0 - 0.25, -D - pd - 0.31, pz + 0.16), at(u1 + 0.25, -D - pd - 0.31, pz + 0.16), 0.05, TR, h=0.18)
            for z in (z0 + 0.86, z0 + 0.14):                                          # railing, open at the steps
                for p0, p1 in ((u0 + 0.12, du - 0.75), (du + 0.75, u1 - 0.12)):
                    if p1 - p0 > 0.3:
                        g.beam(at(p0, -D - pd + 0.12, z), at(p1, -D - pd + 0.12, z), 0.07, TR)
            q = u0 + 0.12
            while q < u1 - 0.1:
                if abs(q - du) > 0.75:
                    bx(q, -D - pd + 0.12, z0 + 0.5, 0.032, 0.032, 0.72, TR)
                q += 0.13
        else:
            pd = 1.0
            bx(du, -D - pd / 2, z0 - 0.09, 1.6, pd, 0.10, DK)
        for t in range(3):                                                           # steps and the path to the walk
            bx(du, -D - pd - 0.14 - 0.28 * t, z0 - 0.20 - 0.17 * t, 1.35, 0.30, 0.06, DK)
            bx(du, -D - pd - 0.02 - 0.28 * t, z0 - 0.30 - 0.17 * t, 1.25, 0.03, 0.17, TR)
        lu, lv, lz = du - 0.85, -D - 0.16, z0 + 1.95
        bx(lu, -D - 0.05, lz, 0.10, 0.08, 0.16, ME)
        g.ball(at(lu, lv, lz + 0.02), 0.085, GL, 14)
        if near:
            lamp(self.col, f"porch_{i}", "POINT", at(lu, lv - 0.18, lz), 75.0, (1.0, 0.70, 0.38), "porch", radius=0.09)
            lamp(self.col, f"spill_{i}", "AREA", at(-W * 0.3, -D - 0.25, z0 + 1.5), 40.0, (1.0, 0.60, 0.34), "windows", aim=at(-W * 0.3, -D - 6, 0.0), size=(3.0, 1.4))
            lamp(self.col, f"spill_s{i}", "AREA", at(W + 0.25, 0, z0 + 1.8), 28.0, (1.0, 0.60, 0.34), "windows", aim=at(W + 6, 0, 0.0), size=(5.0, 1.4))
            lamp(self.col, f"spill_t{i}", "AREA", at(-W - 0.25, 0, z0 + 1.8), 28.0, (1.0, 0.60, 0.34), "windows", aim=at(-W - 6, 0, 0.0), size=(5.0, 1.4))
        ob = g.finish(f"house_{i}", self.col, mats, recalc=False)
        info = {"obj": ob, "at": at, "door": du, "front": -D - pd, "yaw": yaw}
        if room:
            info["room"] = self._room(at, a, (ru0, ru1, rz0, rz1), D, z0, S)
        return info

    def _room(self, at, a, hole, D, z0, S):
        """The furnished room behind the open window, with a television on the back wall."""
        u0, u1, wz0, wz1 = hole
        wall = e2f.mat_plain("room_wall", (0.42, 0.36, 0.27), rough=0.9)
        wood = mat_wood("room_wood", (0.13, 0.065, 0.030), rough=0.5, axis="X")
        sofa = e2f.mat_plain("room_sofa", (0.075, 0.095, 0.115), rough=0.95)
        dark = e2f.mat_plain("tv_case", (0.008, 0.008, 0.009), rough=0.35)
        shade = mat_lamp("lamp_shade", (1.0, 0.70, 0.40), 2.6, "windows")
        g = P.Geo()
        bx = lambda u, v, z, su, sv, sz, m: g.box(at(u, v, z), (su, sv, sz), m, a)
        r0, r1, v0, v1, z1 = u0 - 0.75, u1 + 1.2, -D + 0.06, -D + 4.0, z0 + 2.6
        q = lambda *p: g.quad(*[at(*k) for k in p], 0)
        q((r0, v0, z0), (r0, v1, z0), (r0, v1, z1), (r0, v0, z1))
        q((r1, v0, z0), (r1, v1, z0), (r1, v1, z1), (r1, v0, z1))
        q((r0, v1, z0), (r1, v1, z0), (r1, v1, z1), (r0, v1, z1))
        q((r0, v0, z1), (r1, v0, z1), (r1, v1, z1), (r0, v1, z1))
        g.quad(at(r0, v0, z0 + 0.01), at(r1, v0, z0 + 0.01), at(r1, v1, z0 + 0.01), at(r0, v1, z0 + 0.01), 1)
        um = (u0 + u1) / 2
        # window frame
        for u in (u0 - 0.06, u1 + 0.06):
            bx(u, -D - 0.03, (wz0 + wz1) / 2, 0.13, 0.09, wz1 - wz0 + 0.26, 5)
        for z in (wz0 - 0.06, wz1 + 0.07):
            bx(um, -D - 0.04, z, u1 - u0 + 0.36, 0.11, 0.14, 5)
        for u in (u0 + (u1 - u0) * 0.27, u0 + (u1 - u0) * 0.73):
            bx(u, -D, (wz0 + wz1) / 2, 0.05, 0.05, wz1 - wz0, 5)
        # a low cabinet, the television, a lamp, a sofa's back, a picture frame
        bx(um + 0.34, v1 - 0.28, z0 + 0.32, 2.3, 0.45, 0.62, 1)
        bx(um + 0.34, v1 - 0.22, z0 + 1.28, 1.62, 0.06, 0.95, 3)
        bx(um + 0.34, v1 - 0.25, z0 + 0.72, 0.5, 0.2, 0.18, 3)
        bx(um - 0.35, v0 + 1.15, z0 + 0.42, 1.7, 0.55, 0.62, 2)
        g.tube(at(um + 1.55, v1 - 0.5, z0), at(um + 1.55, v1 - 0.5, z0 + 1.35), 0.018, 3, 8)
        g.tube(at(um + 1.55, v1 - 0.5, z0 + 1.30), at(um + 1.55, v1 - 0.5, z0 + 1.62), 0.20, 4, 24, r2=0.13)
        g.finish("tv_room", self.col, [wall, wood, sofa, dark, shade, S["trim"]], recalc=False)
        scr = AU.picture_mat("tv_picture", 1.0)
        nd = e2f.Nodes(scr.node_tree)
        em = next(n for n in nd.n if n.type == "EMISSION")
        nd.l.new(nd.math("MULTIPLY", nd.n["strength"].outputs[0], lit(nd, "tv")), em.inputs["Strength"])
        nd.n["strength"].outputs[0].default_value = 1.9
        cd = Cards()
        cu, cz, hw, hh, v = um + 0.34, z0 + 1.28, 0.77, 0.434, v1 - 0.254
        cd.quad(at(cu - hw, v, cz - hh), at(cu + hw, v, cz - hh), at(cu + hw, v, cz + hh), at(cu - hw, v, cz + hh))
        cd.finish("tv_screen", self.col, [scr], shadow=False)
        # curtains
        fab, nd, bsdf = e2f.material("curtain", Roughness=0.95, **{"Base Color": e2f.rgba(0.42, 0.36, 0.28)})
        cg = P.Geo()
        for sg, base in ((1, u0 - 0.05), (-1, u1 + 0.05)):
            n = 26
            vs = []
            for t in range(n + 1):
                uu = base + sg * 0.46 * t / n
                vv = v0 + 0.10 + 0.035 * math.sin(t * 1.5)
                vs += [at(uu, vv, wz0 - 0.15), at(uu, vv, wz1 + 0.10)]
            cg.add(vs, [(2 * t, 2 * t + 2, 2 * t + 3, 2 * t + 1) for t in range(n)], 0)
        cg.finish("tv_curtains", self.col, [fab], smooth=True, recalc=False)
        lamp(self.col, "room_lamp", "POINT", at(um + 1.35, v1 - 0.75, z0 + 1.75), 34.0, (1.0, 0.72, 0.44), "windows", radius=0.16)
        lamp(self.col, "tv_light", "AREA", at(cu, v - 0.05, cz), 7.0, (0.25, 1.0, 0.50), "tv", aim=at(cu, v - 3, cz), size=(1.5, 0.85))
        return {"screen": at(cu, v, cz), "window": at(um, -D, (wz0 + wz1) / 2)}

    def finish(self):
        return self.win.finish("windows", self.col, [self.glass])


# ------------------------------------------------------------------ trees and grass

def _branch(g, rng, a, d, ln, r, depth, tips):
    b = a + d * ln
    g.tube(a, b, r, 0, 7 if depth > 1 else 5, r2=r * 0.66, caps=False)
    if depth == 0:
        tips.append((a, b))
        return
    if depth <= 1:
        tips.append((a, b))
    for _ in range(rng.choice((2, 3)) if depth < 4 else 3):
        ax = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.25, 0.5)))
        n = (d + ax * rng.uniform(0.32, 0.55)).normalized()
        n.z = max(n.z, -0.05)
        _branch(g, rng, b, n.normalized(), ln * rng.uniform(0.66, 0.84), r * 0.62, depth - 1, tips)


def leaf_tree(col, name, seed, bark, leaf, height=8.5, leaves=22000, size=0.10):
    rng = random.Random(seed)
    g, tips = P.Geo(), []
    _branch(g, rng, Vector((0, 0, -0.2)), Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 1)).normalized(), height * 0.20, height * 0.024, 5, tips)
    tr = g.finish(name, col, [bark], smooth=True, recalc=False)
    cd = Cards()
    for _ in range(leaves if tips else 0):
        a, b = rng.choice(tips)
        p = a.lerp(b, rng.uniform(0.1, 1.15)) + Vector((rng.gauss(0, 0.36), rng.gauss(0, 0.36), rng.gauss(-0.05, 0.34)))
        u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.6))).normalized()
        v = u.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
        s = size * rng.uniform(0.6, 1.3)
        cd.quad(p - u * s, p - v * s * 0.55, p + u * s, p + v * s * 0.55, rng.random())
    lv = cd.finish(name + "_leaves", col, [leaf])
    lv.parent = tr
    return tr


def pine(col, name, seed, bark, needle, height=11.0, whorls=64, width=0.19):
    """A conifer: drooping boughs made of narrow cards."""
    rng = random.Random(seed)
    g = P.Geo()
    g.tube((0, 0, -0.3), (0, 0, height), height * 0.016, 0, 9, r2=0.015)
    tr = g.finish(name, col, [bark], smooth=True, recalc=False)
    cd = Cards()
    for k in range(whorls):
        f = k / (whorls - 1)
        z = height * (0.10 + 0.89 * f)
        R = height * width * (1 - f) ** 0.8 * rng.uniform(0.70, 1.15) + 0.06
        for _ in range(int(6 + 5 * (1 - f))):
            t = rng.uniform(0, 2 * math.pi)
            out = Vector((math.cos(t), math.sin(t), 0))
            sid = Vector((-math.sin(t), math.cos(t), 0))
            L = R * rng.uniform(0.7, 1.15)
            n = max(2, int(L / 0.16))
            dz, droop = rng.uniform(-0.12, 0.12), rng.uniform(0.18, 0.46)
            for j in range(n):
                q = (j + 0.6) / n
                p = Vector((0, 0, z + dz)) + out * L * q + Vector((0, 0, -droop * L * q * q + 0.10 * L * q))
                s = (0.10 + 0.17 * L * (1 - q)) * rng.uniform(0.7, 1.2)
                for sg in (-1, 1):
                    e = p + (sid * sg + out * 0.55).normalized() * s * 1.5 + Vector((0, 0, rng.uniform(-0.75, 0.05) * s))
                    w = out * 0.075 + Vector((0, 0, 0.02))
                    cd.quad(p - w, e - w * 0.3, e + w * 0.3, p + w, rng.random())
    lv = cd.finish(name + "_needles", col, [needle])
    lv.parent = tr
    return tr


def copy_tree(col, src, loc, scale=1.0, yaw=0.0):
    o = bpy.data.objects.new(src.name, src.data)
    o.location, o.rotation_euler, o.scale = loc, (0, 0, yaw), (scale,) * 3
    e2f.link(o, col)
    for ch in src.children:
        k = bpy.data.objects.new(ch.name, ch.data)
        k.parent = o
        e2f.link(k, col)
    return o


def grass(col, spots, seed=3, height=0.10, blades=1500, size=2.0, mat=None, variants=3):
    """Tufts of real blades on [(x, y, z, scale)]: a few 2 m patches, copied."""
    mat = mat or mat_leaf("grass_blade", (0.022, 0.045, 0.010), (0.085, 0.095, 0.030))
    rng = random.Random(seed)
    src = []
    for k in range(variants):
        cd = Cards()
        for _ in range(blades):
            r, t = size * 0.62 * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi)
            p = Vector((r * math.cos(t), r * math.sin(t), -0.01))
            h = height * rng.uniform(0.45, 1.5)
            an = rng.uniform(0, 2 * math.pi)
            w = Vector((math.cos(an), math.sin(an), 0)) * 0.0045
            ln = Vector((rng.gauss(0, 0.35), rng.gauss(0, 0.35), 1)) * h
            m = p + ln * 0.55
            tip = p + ln + Vector((ln.x, ln.y, 0)) * 0.7
            cd.quad(p - w, p + w, m + w * 0.8, m - w * 0.8, rng.random())
            cd.quad(m - w * 0.8, m + w * 0.8, tip + w * 0.1, tip - w * 0.1, rng.random())
        o = cd.finish(f"grass_{k}", col, [mat])
        o.hide_render = o.hide_viewport = True
        src.append(o.data)
    for x, y, z, sc in spots:
        o = bpy.data.objects.new("grass", rng.choice(src))
        o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, rng.uniform(0, 6.28)), (1, 1, sc)
        o.visible_shadow = False
        e2f.link(o, col)


# ------------------------------------------------------------------ the power line and street things

def pole_line(col, xs, ys, height=10.4, drops=(), transformer=(), lamps=(), arm=-1, name="line"):
    """Wooden poles at (xs[i], ys[i]) with a crossarm, three wires, a neutral and a telephone cable. `transformer`, `lamps`: pole numbers;
    drops: [(pole, (x, y, z) at the house)]. arm: which side the lamps reach to (-1 = toward -X)."""
    wood = mat_wood("pole_wood", (0.105, 0.078, 0.055))
    steel = P.mat_steel("pole_steel", (0.20, 0.205, 0.21), rough=0.5, metallic=0.6, rust=0.25)
    can = P.mat_steel("transformer_gray", (0.27, 0.285, 0.29), rough=0.42, metallic=0.1, rust=0.25)
    por = e2f.mat_plain("porcelain", (0.16, 0.055, 0.030), rough=0.18, **{"Coat Weight": 0.6})
    wire = e2f.mat_plain("wire", (0.030, 0.030, 0.032), rough=0.45, metallic=0.5)
    glass = mat_lamp("street_glass", (1.0, 0.80, 0.52), 26.0, "street")
    M = [wood, steel, can, por, wire, glass]
    g = P.Geo()
    H = height
    tops = []
    for i, (x, y) in enumerate(zip(xs, ys)):
        g.tube((x, y, -0.5), (x, y, H), 0.155, 0, 20, r2=0.105)
        g.tube((x, y, H), (x, y, H + 0.03), 0.112, 1, 20, r2=0.06)
        za = H - 0.55
        g.beam((x - 1.22, y - 0.14, za), (x + 1.22, y - 0.14, za), 0.10, 0, h=0.12)
        for sg in (-1, 1):
            g.beam((x + sg * 0.75, y - 0.20, za - 0.03), (x, y - 0.16, za - 0.72), 0.035, 1, h=0.008)
        ins = []
        for dx, zz in ((-1.1, za + 0.06), (1.1, za + 0.06), (0.0, H + 0.02)):
            yy = y - 0.14 if dx else y
            g.tube((x + dx, yy, zz), (x + dx, yy, zz + 0.12), 0.012, 1, 8)
            for r, a, b in ((0.050, 0.10, 0.13), (0.072, 0.13, 0.155), (0.045, 0.155, 0.19), (0.058, 0.19, 0.205), (0.034, 0.205, 0.235)):
                g.tube((x + dx, yy, zz + a), (x + dx, yy, zz + b), r, 3, 18, r2=r * 0.8)
            ins.append((x + dx, yy, zz + 0.225))
        ins.append((x + 0.16, y, H - 1.75))                                       # neutral
        ins.append((x + 0.16, y, H - 3.6))                                        # telephone
        g.tube((x, y, H - 1.75), (x + 0.16, y, H - 1.75), 0.03, 3, 10)
        g.box((x + 0.13, y, H - 3.6), (0.09, 0.06, 0.06), 1)
        for k in range(5):                                                        # climbing hardware, a ground wire
            g.box((x, y - 0.13, 2.4 + k * 1.2), (0.03, 0.05, 0.02), 1)
        g.tube((x - 0.14, y + 0.03, 0.0), (x - 0.105, y + 0.02, H - 1.8), 0.006, 4, 5)
        if i in transformer:
            cy, zb = y - 0.52, H - 3.05
            for z in (zb + 0.25, zb + 0.80):
                g.box((x, y - 0.20, z), (0.16, 0.22, 0.06), 1)
                g.tube((x, y, z - 0.03), (x, y, z + 0.03), 0.150, 1, 20)
            g.tube((x, cy, zb), (x, cy, zb + 0.98), 0.265, 2, 40)
            g.tube((x, cy, zb - 0.03), (x, cy, zb), 0.23, 2, 40, r2=0.265)
            g.tube((x, cy, zb + 0.98), (x, cy, zb + 1.02), 0.285, 2, 40)
            g.tube((x, cy, zb + 1.02), (x, cy, zb + 1.10), 0.27, 2, 40, r2=0.10)
            for z in (zb + 0.12, zb + 0.90):
                g.tube((x, cy, z), (x, cy, z + 0.018), 0.271, 2, 40)
            for sg in (-1, 1):                                                    # lifting lugs, low-voltage bushings
                g.box((x + sg * 0.285, cy, zb + 0.84), (0.05, 0.03, 0.09), 2)
            for k in (-1, 0, 1):
                g.tube((x + k * 0.12, cy - 0.255, zb + 0.72), (x + k * 0.12, cy - 0.33, zb + 0.72), 0.026, 3, 12)
                g.hose((x + k * 0.12, cy - 0.33, zb + 0.72), (x + 0.16, y + 0.04 * k, H - 1.80 - 0.04 * k), 0.16, 0.010, 4, 12, 6)
            bz = zb + 1.06                                                        # the high-voltage bushing on the lid
            for k in range(5):
                g.tube((x + 0.06, cy, bz + 0.05 * k), (x + 0.06, cy, bz + 0.05 * k + 0.028), 0.060 - 0.004 * k, 3, 20, r2=0.036)
            g.tube((x + 0.06, cy, bz), (x + 0.06, cy, bz + 0.30), 0.018, 3, 10)
            # fused cutout on the arm, with its leads
            fx, fz = x + 0.62, za - 0.10
            g.box((fx, y - 0.24, fz), (0.04, 0.12, 0.04), 1)
            g.tube((fx, y - 0.30, fz - 0.17), (fx, y - 0.30, fz + 0.15), 0.033, 3, 14)
            g.tube((fx + 0.02, y - 0.38, fz - 0.19), (fx + 0.02, y - 0.38, fz + 0.15), 0.013, 1, 10)
            for z in (fz - 0.18, fz + 0.15):
                g.box((fx + 0.01, y - 0.34, z), (0.03, 0.11, 0.022), 1)
            g.hose((fx, y - 0.34, fz + 0.16), (x + 1.1, y - 0.14, za + 0.28), 0.05, 0.006, 4, 10, 6)
            g.hose((fx, y - 0.38, fz - 0.19), (x + 0.06, cy, bz + 0.30), 0.07, 0.006, 4, 12, 6)
        if i in lamps:
            z = H - 2.6 if i not in transformer else H - 4.1
            L = 2.5
            pts = [(x, y, z), (x + arm * 0.5, y, z + 0.32), (x + arm * L * 0.7, y, z + 0.62), (x + arm * L, y, z + 0.66)]
            g.pipe(pts, 0.028, 1, 10)
            hx = x + arm * (L + 0.25)
            g.box((hx, y, z + 0.67), (0.62, 0.24, 0.09), 1)
            g.box((hx + arm * 0.06, y, z + 0.615), (0.36, 0.17, 0.03), 5)
            g.tube((x + arm * (L - 0.1), y, z + 0.72), (x + arm * (L - 0.1), y, z + 0.80), 0.04, 1, 12)
            lamp(col, f"street_{i}", "SPOT", (hx + arm * 0.06, y, z + 0.57), 4200.0, (1.0, 0.76, 0.47), "street", aim=(hx + arm * 0.4, y, 0), radius=0.12, angle=135)
        tops.append(ins)
    for a, b in zip(tops, tops[1:]):
        for k, (p, q) in enumerate(zip(a, b)):
            ln = (Vector(p) - Vector(q)).length
            g.hose(p, q, (0.55 if k < 4 else 0.75) * (ln / 38.0) ** 2, 0.0075 if k < 3 else (0.010 if k == 3 else 0.017), 4, 18, 5)
    for i, p in drops:
        g.hose((xs[i], ys[i], H - 1.8), p, 0.5, 0.011, 4, 14, 5)
    g.finish(name, col, M, smooth=True, recalc=False)
    return tops


def pickets(g, a, b, mat=0, gap=0.115, h=0.95):
    a, b = Vector(a), Vector(b)
    n = max(1, int((b - a).length / gap))
    d = (b - a).normalized()
    yaw = math.atan2(d.y, d.x)
    for k in range(n + 1):
        p = a.lerp(b, k / n)
        g.box((p.x, p.y, p.z + h / 2), (0.068, 0.020, h - 0.06), mat, yaw)
        s = Vector((-d.y, d.x, 0)) * 0.010
        t, u = p + Vector((0, 0, h - 0.03)), d * 0.034
        g.add([tuple(t - u - s), tuple(t + u - s), tuple(t + Vector((0, 0, 0.05)) - s), tuple(t - u + s), tuple(t + u + s), tuple(t + Vector((0, 0, 0.05)) + s)],
              [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2)], mat)
    off = Vector((-d.y, d.x, 0)) * 0.035
    for z in (0.25, 0.70):
        g.beam(a + off + Vector((0, 0, z)), b + off + Vector((0, 0, z)), 0.045, mat, h=0.08)
    m = max(1, round((b - a).length / 2.3))
    for k in range(m + 1):
        p = a.lerp(b, k / m) + off * 2.0
        g.box((p.x, p.y, 0.5), (0.095, 0.095, 1.08), mat, yaw)


def phone_tripod(g, scr, x, y, yaw, h=1.25, tilt=38.0, z=0.0, seed=0):
    """A phone on a small tripod, its back camera aimed up toward `yaw` (degrees, 90 = +Y); the lit screen faces back and down.
    Materials of g: 0 black plastic, 1 metal; scr collects the screens."""
    rng = random.Random(seed)
    a = math.radians(yaw)
    f, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    top = Vector((x, y, z + h))
    hub = Vector((x, y, z + h * 0.62))
    t0 = rng.uniform(0, 2)
    for k in range(3):
        t = t0 + k * 2.0944
        ft = Vector((x + math.cos(t) * h * 0.30, y + math.sin(t) * h * 0.30, z))
        mid = hub.lerp(ft, 0.55)
        g.tube(hub, mid, 0.012, 0, 8)
        g.tube(mid, ft, 0.0085, 1, 8)
        g.ball(ft, 0.014, 0, 8)
        g.tube(hub - Vector((0, 0, h * 0.18)), hub.lerp(ft, 0.38), 0.005, 0, 6)
    g.tube(hub - Vector((0, 0, h * 0.20)), top, 0.010, 1, 10)
    g.ball(hub, 0.024, 0, 10)
    g.ball(top, 0.021, 0, 12)
    e = math.radians(tilt)
    n = f * math.cos(e) + Vector((0, 0, math.sin(e)))                               # where the camera looks
    up = -f * math.sin(e) + Vector((0, 0, math.cos(e)))
    c = top + up * 0.075 + n * 0.012
    hw, hh, th = 0.076, 0.037, 0.0045                                               # held sideways
    bx = []
    for q in (-1, 1):
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            bx.append(tuple(c + s * hw * su + up * hh * sv + n * th * q))
    g.add(bx, P._BOXF, 0)
    for sg in (-1, 1):
        q = c + up * sg * (hh + 0.004)
        g.beam(q - n * 0.012, q + n * 0.010, 0.05, 0, h=0.007)
    g.beam(c - up * (hh + 0.004) + n * 0.010, c + up * (hh + 0.004) + n * 0.010, 0.03, 0, h=0.006)
    k = c - n * (th + 0.0012)
    hw, hh = hw - 0.004, hh - 0.004
    scr.quad(k + s * hw - up * hh, k - s * hw - up * hh, k - s * hw + up * hh, k + s * hw + up * hh, rng.random())
    return tuple(c)


# ------------------------------------------------------------------ the 1859 camp

def tent(col, name, loc, yaw, w=2.5, d=3.1, h=1.95, glow=0.0, mats=None, open_=0.35):
    """A canvas ridge tent on poles with guy ropes; its open flap faces -v (yaw 0: -Y)."""
    M = mats
    a = math.radians(yaw)
    c, s = math.cos(a), math.sin(a)
    at = lambda u, v, z: (loc[0] + u * c - v * s, loc[1] + u * s + v * c, loc[2] + z)
    g = P.Geo()
    W, D, wall = w / 2, d / 2, 0.42
    nz = lambda p, q: mnoise.noise(Vector((p * 2.1 + loc[0], q * 1.9 + loc[1], 3.3)))
    N, K = 18, 14
    for sg in (-1, 1):                                                              # each side: roof and low wall as one sagging sheet
        vs, fs = [], []
        for i in range(N + 1):
            v = -D + d * i / N
            for j in range(K + 1):
                q = j / K
                if q < 0.75:
                    t = q / 0.75
                    u, z = sg * W * t, h + (wall - h) * t
                    sag = -0.10 * math.sin(math.pi * t) * (0.55 + 0.45 * math.sin(math.pi * i / N))
                    z += sag - 0.05 * math.sin(math.pi * i / N) * (1 - t)
                else:
                    t = (q - 0.75) / 0.25
                    u, z = sg * (W + 0.10 * t), wall * (1 - t)
                u += 0.05 * nz(v, q * 3 + sg) * min(1, q * 4)
                z += 0.035 * nz(v * 1.4, q * 4 + 7 * sg) * min(1, q * 4) * (q < 0.98)
                vs.append(at(u, v, z))
        for i in range(N):
            for j in range(K):
                o = i * (K + 1) + j
                fs.append((o, o + K + 1, o + K + 2, o + 1))
        g.add(vs, fs, 0)
    g.add([at(-W - 0.1, D, 0), at(W + 0.1, D, 0), at(W, D, wall), at(0, D, h - 0.02), at(-W, D, wall)], [(0, 1, 2, 3, 4)], 0)
    for sg in (-1, 1):                                                              # front flaps, tied back
        e = W * open_
        g.add([at(sg * (W + 0.1), -D, 0), at(sg * e, -D - 0.10, 0), at(sg * e * 0.55, -D - 0.05, h * 0.45), at(sg * 0.02, -D, h - 0.03), at(sg * W, -D, wall)],
              [(0, 1, 2, 3, 4)], 0)
    for v in (-D - 0.06, D + 0.06):
        g.tube(at(0, v, -0.1), at(0, v, h + 0.16), 0.032, 1, 10)
    g.tube(at(0, -D - 0.25, h + 0.02), at(0, D + 0.25, h + 0.02), 0.028, 1, 10)
    for sg in (-1, 1):
        for i in range(4):
            v = -D + d * i / 3
            g.tube(at(sg * W, v, wall + 0.02), at(sg * (W + 0.95), v * 1.08, 0.02), 0.006, 2, 5)
            g.tube(at(sg * (W + 0.98), v * 1.08, -0.05), at(sg * (W + 0.93), v * 1.08, 0.16), 0.016, 1, 6)
    for v, q in ((-D - 0.06, -1), (D + 0.06, 1)):
        g.tube(at(0, v, h + 0.12), at(0, v + q * 1.7, 0.02), 0.006, 2, 5)
    o = g.finish(name, col, M, smooth=True, recalc=False, angle=50)
    if glow:
        lamp(col, name + "_lantern", "POINT", at(0.2, 0.2, 0.75), glow, (1.0, 0.52, 0.18), "fire", radius=0.12)
    return o


def mat_canvas(name="canvas"):
    mat, nd, bsdf = e2f.material(name, Roughness=0.92)
    co = e2f.object_coords(nd)
    n, st = nd.noise(1.3, 6.0, 0.6, co), nd.noise(5.0, 5.0, 0.7, P._map(nd, co, (1, 1, 0.3)))
    c = nd.mix(n, e2f.rgba(0.40, 0.35, 0.26), e2f.rgba(0.25, 0.21, 0.145))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, st, 0.52, 0.72), 0.5), c, e2f.rgba(0.13, 0.10, 0.065))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", nd.noise(260.0, 2.0, 0.6, co), nd.math("MULTIPLY", n, 3.0)), strength=0.25, distance=0.01))
    out = next(q for q in nd.n if q.type == "OUTPUT_MATERIAL")
    tl = nd.new("ShaderNodeBsdfTranslucent")
    nd.l.new(c, tl.inputs["Color"])
    mx = nd.new("ShaderNodeMixShader", inputs={0: 0.45})
    nd.l.new(bsdf.outputs[0], mx.inputs[1])
    nd.l.new(tl.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


def mat_fire(name="flames", strength=9.0):
    """Tongues of flame on an upright card (UV): the shape is torn by noise that runs upward with the clock."""
    mat, nd, out = bare(name)
    uv = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    r = nd.new("ShaderNodeAttribute", attribute_name="rnd").outputs["Fac"]
    t = lit(nd, "clock")
    y = uv["Y"]
    q = vec(nd, nd.math("ADD", nd.math("MULTIPLY", uv["X"], 3.0), nd.math("MULTIPLY", r, 31.0)), nd.math("SUBTRACT", nd.math("MULTIPLY", y, 2.2), nd.math("MULTIPLY", t, 2.6)), nd.math("MULTIPLY", t, 0.5))
    n = noise3(nd, q, 1.0, 3.0, 0.55, "Color")
    s = P._sep(nd, n)
    x = nd.math("ADD", nd.math("SUBTRACT", uv["X"], 0.5), nd.math("MULTIPLY", nd.math("SUBTRACT", s["X"], 0.5), nd.math("MULTIPLY", y, 0.75)))
    half = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.02, y, clamp=True), 0.8), 0.33), nd.math("ADD", 0.35, nd.math("MULTIPLY", s["Y"], 1.3)))
    body = nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", nd.math("ABSOLUTE", x), half), clamp=True)
    tear = smooth(nd, nd.math("SUBTRACT", s["Y"], nd.math("MULTIPLY", y, 0.42)), 0.14, 0.40)
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, body, 0.0, 0.55), tear), smooth(nd, y, 0.0, 0.10))
    c = nd.ramp(nd.math("SUBTRACT", nd.math("ADD", k, 0.12), nd.math("MULTIPLY", y, 0.30)), [(0.0, e2f.rgba(0.55, 0.035, 0.004)), (0.45, e2f.rgba(1.0, 0.17, 0.018)), (1.0, e2f.rgba(1.0, 0.50, 0.13))])
    em = nd.new("ShaderNodeEmission")
    nd.l.new(c, em.inputs["Color"])
    nd.l.new(nd.math("MULTIPLY", nd.math("MULTIPLY", k, strength), lit(nd, "fire")), em.inputs["Strength"])
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], ad.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    mat["faded"] = True
    return mat


def campfire(col, loc, face):
    """A ring of stones, burning logs, flames (cards turned to `face`, the camera's position), a coffee pot on a flat stone in the fire,
    an iron tripod's hook left out: the pot simply stands at the fire's edge."""
    x, y, z = loc
    rng = random.Random(8)
    stone = e2f.mat_plain("fire_stone", (0.075, 0.068, 0.062), rough=0.95)
    char, nd, bsdf = e2f.material("fire_log", Roughness=0.95)
    co = e2f.object_coords(nd)
    n = nd.noise(14.0, 5.0, 0.65, co)
    nd.set(bsdf, "Base Color", nd.mix(n, e2f.gray(0.008), e2f.rgba(0.07, 0.045, 0.030)))
    nd.set(bsdf, "Emission Color", e2f.rgba(1.0, 0.13, 0.015))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, n, 0.55, 0.72), smooth(nd, P._sep(nd, co)["Z"], z + 0.30, z + 0.04)), nd.math("MULTIPLY", lit(nd, "fire"), 5.0)))
    char.cycles.emission_sampling = "NONE"
    bm_stones = P.Geo()
    for k in range(13):
        t = 2 * math.pi * k / 13 + rng.uniform(-0.1, 0.1)
        r = rng.uniform(0.10, 0.17)
        c0 = Vector((x + 0.62 * math.cos(t), y + 0.62 * math.sin(t), z + r * 0.45))
        st = len(bm_stones.v)
        bm_stones.ball(c0, r, 0, 14)
        for q in range(st, len(bm_stones.v)):
            p = Vector(bm_stones.v[q])
            d = p - c0
            d *= 1 + 0.55 * mnoise.noise(p * 5.0)
            d.z *= 0.78
            bm_stones.v[q] = tuple(c0 + d)
    bm_stones.finish("fire_stones", col, [stone], smooth=True, angle=60)
    g = P.Geo()
    for k in range(7):
        t = k * 0.93 + rng.uniform(-0.2, 0.2)
        a = Vector((x + 0.50 * math.cos(t), y + 0.50 * math.sin(t), z + 0.05))
        b = Vector((x - 0.10 * math.cos(t), y - 0.10 * math.sin(t), z + rng.uniform(0.16, 0.30)))
        g.tube(a, b, rng.uniform(0.035, 0.055), 0, 10, r2=0.03)
    g.finish("fire_logs", col, [char], smooth=True)
    f = Vector((face[0] - x, face[1] - y, 0)).normalized()
    s = Vector((-f.y, f.x, 0))
    cd = Cards()
    for off, sx, w, h, r in ((-0.12, 0.05, 0.95, 1.05, 0.13), (0.0, -0.14, 0.70, 0.80, 0.47), (0.10, 0.12, 0.78, 0.92, 0.81), (0.16, -0.02, 0.60, 0.62, 0.33)):
        c0 = Vector((x, y, z + 0.06)) + f * off + s * sx
        cd.quad(c0 - s * w / 2, c0 + s * w / 2, c0 + s * w / 2 + Vector((0, 0, h)), c0 - s * w / 2 + Vector((0, 0, h)), r)
    cd.finish("fire_flames", col, [mat_fire()], shadow=False)
    lamp(col, "fire_light", "POINT", (x, y, z + 0.50), 120.0, (1.0, 0.42, 0.13), "fire", radius=0.22, flicker=True)
    # the coffee pot: dark blue speckled enamel, soot at the foot
    pot, nd, bsdf = e2f.material("enamel", Roughness=0.22, **{"Coat Weight": 0.7})
    co = e2f.object_coords(nd)
    sp = smooth(nd, nd.noise(150.0, 1.0, 0.5, co), 0.66, 0.70)
    c = nd.mix(sp, e2f.rgba(0.020, 0.040, 0.085), e2f.rgba(0.45, 0.47, 0.50))
    c = nd.mix(smooth(nd, nd.math("ADD", P._sep(nd, co)["Z"], nd.math("MULTIPLY", nd.noise(9.0, 4.0, 0.6, co), 0.09)), 0.13, 0.05), c, e2f.gray(0.006))
    nd.set(bsdf, "Base Color", c)
    p0 = Vector((x, y, z)) + f * 0.52 + s * 0.20
    slab = e2f.box("pot_stone", (0.34, 0.30, 0.16), tuple(p0 + Vector((0, 0, 0.08))), col, stone, bevel=0.03)
    slab.rotation_euler = (0, 0, 0.5)
    g = P.Geo()
    prof = [(0.0, 0.118), (0.02, 0.122), (0.10, 0.112), (0.18, 0.090), (0.215, 0.080), (0.225, 0.085), (0.235, 0.082), (0.26, 0.050), (0.275, 0.015)]
    n = 40
    vs = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), h) for h, r in prof for k in range(n)]
    g.add(vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)], 0)
    g.ball((0, 0, 0.285), 0.018, 0, 12)
    g.pipe([(0.095, 0, 0.09), (0.150, 0, 0.13), (0.175, 0, 0.19), (0.200, 0, 0.215)], 0.019, 0, 12)
    g.pipe([(-0.085, 0, 0.19), (-0.150, 0, 0.185), (-0.165, 0, 0.13), (-0.150, 0, 0.075), (-0.108, 0, 0.06)], 0.009, 0, 10)
    o = g.finish("coffee_pot", col, [pot], smooth=True, recalc=False)
    o.location = p0 + Vector((0, 0, 0.16))
    o.rotation_euler = (0, 0, math.atan2(s.y, s.x) + 0.35)
    return {"pot": o, "f": f, "s": s}


# ------------------------------------------------------------------ cars (the parked cars of blender/titan/sea_parts.py, copied)

def car(col, name, color, loc, yaw, kind=0):
    """A plain parked car (0 sedan, 1 hatchback, 2 pickup): no badge, blank plates."""
    paint, nd, bsdf = e2f.material(f"{name}_paint", Roughness=0.35, **{"Coat Weight": 0.7, "Coat Roughness": 0.08, "Base Color": e2f.rgba(*color)})
    dirt = nd.math("MULTIPLY", smooth(nd, P._sep(nd, e2f.object_coords(nd))["Z"], 0.75, 0.15), nd.noise(3.0, 5.0, 0.6))
    nd.set(bsdf, "Base Color", nd.mix(dirt, e2f.rgba(*color), e2f.rgba(0.17, 0.16, 0.145)))
    M = [paint] + car_materials()
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, yaw)
    # body sections along X: (x, half width low, half width high, z low, z belt); then a glasshouse on top
    tail = {0: 0.98, 1: 1.02, 2: 1.00}[kind]
    L = {0: 4.6, 1: 4.1, 2: 5.4}[kind]
    a, b = -L / 2, L / 2
    hood = {0: 0.86, 1: 0.90, 2: 1.05}[kind]
    prof = [(a, 0.36, tail - 0.10), (a + 0.05, 0.31, tail - 0.03), (a + 0.25, 0.25, tail), (a + 0.9, 0.22, tail), (a + 1.6, 0.22, tail), (0.25, 0.22, hood + 0.08), (b - 1.30, 0.22, hood + 0.03),
            (b - 0.45, 0.23, hood - 0.03), (b - 0.14, 0.25, hood - 0.09), (b - 0.03, 0.29, hood - 0.14), (b, 0.33, hood - 0.18)]
    if kind == 2:
        prof = [(x, zl + 0.12, zh + 0.0) for x, zl, zh in prof]
    hw = 0.90 if kind != 2 else 0.98
    ring_n = 10
    g = P.Geo()
    rings = []
    for i, (x, zl, zh) in enumerate(prof):
        taper = 1.0 - 0.13 * max(0.0, abs(x) / (L / 2) - 0.72) / 0.28
        w = hw * taper
        zm = zl + (zh - zl) * 0.55
        rings.append([(x, -w * 0.90, zl), (x, -w * 0.985, zl + 0.10), (x, -w, zm), (x, -w * 0.965, zh - 0.05), (x, -w * 0.86, zh),
                      (x, w * 0.86, zh), (x, w * 0.965, zh - 0.05), (x, w, zm), (x, w * 0.985, zl + 0.10), (x, w * 0.90, zl)])
    vs = [p for r in rings for p in r]
    fs = [(i * ring_n + j, (i + 1) * ring_n + j, (i + 1) * ring_n + (j + 1) % ring_n, i * ring_n + (j + 1) % ring_n) for i in range(len(rings) - 1) for j in range(ring_n)]
    fs += [tuple(range(ring_n)), tuple(range((len(rings) - 1) * ring_n, len(rings) * ring_n))]
    g.add(vs, fs, 0)
    body = g.finish(f"{name}_body", col, M, smooth=True, parent=root, angle=32)
    body.modifiers.new("round", "SUBSURF").render_levels = 2
    body.data.polygons.foreach_set("use_smooth", [True] * len(body.data.polygons))
    if "sharp_edge" in body.data.attributes:
        body.data.attributes.remove(body.data.attributes["sharp_edge"])
    # glasshouse: dark glass with a painted roof and pillars
    top = {0: 1.44, 1: 1.50, 2: 1.68}[kind]
    xr = {0: (-1.65, -0.95, 0.35, 1.12), 1: (-1.92, -1.55, 0.35, 1.10), 2: (-0.62, -0.48, 0.72, 1.35)}[kind]
    zb = tail - 0.02
    h = P.Geo()
    wl, wt = hw * 0.90, hw * 0.70
    base = [(xr[0], -wl, zb), (xr[3], -wl, zb), (xr[3], wl, zb), (xr[0], wl, zb)]
    roof = [(xr[1], -wt, top - 0.03), (xr[2], -wt, top - 0.03), (xr[2], wt, top - 0.03), (xr[1], wt, top - 0.03)]
    h.add(base + roof, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], 1)
    for p, q in zip(base, roof):
        h.beam(p, q, 0.075, 0)
    mid = (xr[1] + xr[2]) / 2
    for sd in (-1, 1):
        if kind != 2:
            h.beam((mid - 0.05, sd * wl, zb), (mid - 0.02, sd * wt, top - 0.03), 0.07, 0)
        h.beam((xr[1], sd * wt, top - 0.03), (xr[2], sd * wt, top - 0.03), 0.07, 0)
        h.box((xr[3] - 0.25, sd * (hw + 0.09), zb + 0.12), (0.12, 0.20, 0.14), 0)
    h.box(((xr[1] + xr[2]) / 2, 0, top), (xr[2] - xr[1] + 0.10, 2 * wt + 0.06, 0.06), 0)
    wr = 0.33 if kind != 2 else 0.40
    for x in (a + 0.86, b - 0.86):
        for sd in (-1, 1):
            h.tube((x, sd * (hw - 0.21), wr), (x, sd * (hw + 0.006), wr), wr + 0.055, 2, 28)       # the dark arch
            h.tube((x, sd * (hw - 0.16), wr), (x, sd * (hw + 0.022), wr), wr, 2, 28)
            h.tube((x, sd * hw, wr), (x, sd * (hw + 0.032), wr), wr * 0.66, 3, 24)
            h.tube((x, sd * hw, wr), (x, sd * (hw + 0.040), wr), wr * 0.16, 2, 12)
    lz = hood - 0.30 if kind != 2 else hood - 0.16
    for sd in (-1, 1):
        h.box((b - 0.07, sd * hw * 0.63, lz + 0.03), (0.16, 0.36, 0.12), 3)
        h.box((a + 0.03, sd * hw * 0.66, tail - 0.20 + (0.12 if kind == 2 else 0)), (0.10, 0.30, 0.16), 4)
    h.box((b - 0.005, 0, lz - 0.08), (0.05, 0.9, 0.12), 2)
    h.box((b + 0.015, 0, lz - 0.20), (0.03, 0.32, 0.12), 3)
    h.box((a - 0.012, 0, 0.62), (0.03, 0.32, 0.12), 3)
    if kind == 2:                                       # the pickup's open bed
        h.box((a + 0.98, 0, tail - 0.005), (1.55, 1.45, 0.02), 2)
        for sd in (-1, 1):
            h.box((a + 0.98, sd * 0.78, tail + 0.015), (1.65, 0.09, 0.07), 0)
        h.box((a + 0.17, 0, tail + 0.015), (0.08, 1.6, 0.07), 0)
    ho = h.finish(f"{name}_top", col, M, smooth=True, parent=root, angle=30)
    return {"root": root, "objects": [body, ho], "paint": paint}


_CAR = []


def car_materials():
    try:
        if _CAR and all(m.name for m in _CAR):
            return _CAR
    except ReferenceError:
        pass
    _CAR[:] = [
        e2f.mat_plain("car_glass", (0.010, 0.013, 0.016), rough=0.08, **{"Coat Weight": 1.0}),
        e2f.mat_plain("car_rubber", (0.014, 0.014, 0.015), rough=0.8),
        e2f.mat_plain("car_trim", (0.42, 0.43, 0.44), rough=0.30, metallic=0.7),
        e2f.mat_plain("car_red", (0.25, 0.010, 0.008), rough=0.25),
    ]
    return _CAR

