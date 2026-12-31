"""GPS Down (video 17), set PORT: the pieces port.py puts together. Meters. Everything is generic: no names, numbers,
flags or people; cab windows are dark glass.

Containers are instances: one corrugated box mesh (box40, box20) placed on points by geometry nodes, colored by the
point attribute "tint" (boxes()). Cranes, gantries, trucks and ships are {"root": empty, ...} dicts of a few merged meshes.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("solarstorm", "titan", "newglenn", "lib"):
    _d = os.path.abspath(os.path.join(HERE, "..", _p))
    if _d not in sys.path:
        sys.path.append(_d)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import sea_parts as SP  # noqa: E402
import yard_parts as Y  # noqa: E402

gray, rgba, smooth = e2f.gray, e2f.rgba, SP.smooth
CL, CW, CH = 12.19, 2.44, 2.59          # a 40-foot container
TIER, ROW = 2.60, 2.90                  # stacking pitch up and across (yard)
TINTS = [(0.230, 0.055, 0.032), (0.040, 0.105, 0.200), (0.060, 0.125, 0.085), (0.250, 0.255, 0.255), (0.420, 0.225, 0.050), (0.470, 0.455, 0.405)]
_M = {}


def reset():
    _M.clear()
    SP.CLOCKS.clear()


# ----------------------------------------------------------------------------- materials


def painted(name, color, streak=0.45, rough=0.42, rust=0.35, scale=1.0):
    """Outdoor paint on steel: faded in patches, dirt running down, rust freckles."""
    mat, nd, b = e2f.material(name)
    co = e2f.object_coords(nd)
    big = nd.noise(0.12 * scale, 5.0, 0.6, co)
    run = nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (1.7 * scale, 1.7 * scale, 0.10 * scale)))
    fr = nd.noise(1.6 * scale, 8.0, 0.74, co)
    c = nd.mix(nd.math("MULTIPLY", big, 0.55), rgba(*color), rgba(*[min(1, k * 0.75 + 0.07) for k in color]))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, run, 0.45, 0.80), streak), c, rgba(*[k * 0.30 + 0.012 for k in color]))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fr, 0.66, 0.76), rust), c, rgba(0.115, 0.045, 0.020))
    nd.set(b, "Base Color", c)
    nd.set(b, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", run, 0.25)))
    return mat


def mat_box(name, color=None):
    """Container paint; color None = the instance's own "tint"."""
    mat, nd, b = e2f.material(name)
    co = e2f.object_coords(nd)
    if color is None:
        at = nd.new("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="tint")
        base = at.outputs["Color"]
    else:
        base = nd.mix(0.0, rgba(*color), rgba(*color))
    rnd = nd.new("ShaderNodeObjectInfo").outputs["Random"]
    sh = nd.new("ShaderNodeCombineXYZ")
    for i in range(3):
        nd.l.new(nd.math("MULTIPLY", rnd, 53.0 + 31 * i), sh.inputs[i])
    p = SP.vadd(nd, co, sh.outputs[0])
    big = nd.noise(0.35, 5.0, 0.6, p)
    run = nd.noise(1.0, 5.0, 0.62, P._map(nd, p, (2.6, 2.6, 0.22)))
    fr = nd.noise(2.2, 8.0, 0.76, p)
    lum = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    lum.inputs["Factor"].default_value = 1.0
    nd.l.new(base, [s for s in lum.inputs if s.type == "RGBA"][0])
    k = nd.math("ADD", 0.78, nd.math("MULTIPLY", rnd, 0.42))
    kk = nd.new("ShaderNodeCombineColor")
    for i in range(3):
        nd.l.new(k, kk.inputs[i])
    nd.l.new(kk.outputs[0], [s for s in lum.inputs if s.type == "RGBA"][1])
    c = [s for s in lum.outputs if s.type == "RGBA"][0]
    c = nd.mix(nd.math("MULTIPLY", big, 0.30), c, gray(0.24))                          # chalked by the sun
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, run, 0.50, 0.82), 0.45), c, rgba(0.045, 0.036, 0.030))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fr, 0.655, 0.73), nd.math("MULTIPLY", rnd, 0.95)), c, rgba(0.120, 0.047, 0.022))
    nz = P._sep(nd, nd.new("ShaderNodeNewGeometry").outputs["Normal"])["Z"]
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, nz, 0.7, 0.95), nd.math("ADD", 0.20, nd.math("MULTIPLY", big, 0.45))), c, rgba(0.20, 0.185, 0.165))   # dust on the roofs
    nd.set(b, "Base Color", c)
    nd.set(b, "Roughness", nd.math("ADD", 0.45, nd.math("MULTIPLY", run, 0.25)))
    return mat


def mat_yard():
    """The yard's asphalt: gray with age, patched, oil in the wheel paths, rubber where the trucks turn."""
    mat, nd, b = e2f.material("yard_asphalt")
    co = e2f.object_coords(nd)
    big, mid, fine = nd.noise(0.018, 6.0, 0.6, co), nd.noise(0.16, 6.0, 0.65, co), nd.noise(5.0, 5.0, 0.75, co)
    c = nd.ramp(big, [(0.3, gray(0.085)), (0.7, rgba(0.150, 0.146, 0.138))])
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, mid, 0.42, 0.75), 0.55), c, gray(0.060))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.5, 0.8), 0.40), c, gray(0.20))
    path = nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (0.012, 0.55, 1.0)))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, path, 0.52, 0.72), 0.60), c, gray(0.042))
    patch = smooth(nd, nd.noise(0.045, 1.5, 0.3, co), 0.615, 0.620)
    c = nd.mix(nd.math("MULTIPLY", patch, 0.45), c, gray(0.045))
    nd.set(b, "Base Color", c)
    nd.set(b, "Roughness", nd.math("SUBTRACT", 0.92, nd.math("MULTIPLY", mid, 0.25)))
    nd.set(b, "Normal", nd.bump(fine, strength=0.25, distance=0.02))
    return mat


def mat_line(name, color):
    mat, nd, b = e2f.material(name, Roughness=0.75)
    w = smooth(nd, nd.noise(1.1, 7.0, 0.75, e2f.object_coords(nd)), 0.42, 0.60)
    nd.set(b, "Base Color", nd.mix(nd.math("MULTIPLY", w, 0.65), rgba(*color), gray(0.12)))
    return mat


def mat_hullside(name, color):
    """The ship's side: red below the waterline, a white line, dull paint with scrapes and rust runs."""
    mat, nd, b = e2f.material(name)
    co = e2f.object_coords(nd)
    z = P._sep(nd, co)["Z"]
    run = nd.noise(1.0, 6.0, 0.65, P._map(nd, co, (0.9, 0.9, 0.05)))
    big, fr = nd.noise(0.05, 6.0, 0.62, co), nd.noise(0.7, 8.0, 0.74, co)
    scr = nd.noise(1.0, 5.0, 0.7, P._map(nd, co, (0.05, 0.05, 1.4)))
    top = nd.mix(nd.math("MULTIPLY", big, 0.6), rgba(*color), rgba(*[k * 0.7 + 0.045 for k in color]))
    top = nd.mix(nd.math("MULTIPLY", smooth(nd, scr, 0.60, 0.74), 0.30), top, gray(0.20))
    red = nd.mix(nd.math("MULTIPLY", big, 0.7), rgba(0.235, 0.042, 0.028), rgba(0.13, 0.045, 0.034))
    slime = smooth(nd, nd.math("ADD", z, nd.math("MULTIPLY", big, 1.2)), 1.3, 0.2)
    red = nd.mix(nd.math("MULTIPLY", slime, 0.65), red, rgba(0.030, 0.042, 0.022))
    c = nd.mix(nd.math("GREATER_THAN", z, 2.1), red, rgba(0.50, 0.49, 0.46))
    c = nd.mix(nd.math("GREATER_THAN", z, 2.35), c, top)
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, run, 0.60, 0.80), 0.50), c, rgba(0.110, 0.052, 0.028))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fr, 0.68, 0.76), 0.55), c, rgba(0.10, 0.04, 0.02))
    nd.set(b, "Base Color", c)
    nd.set(b, "Roughness", nd.math("ADD", 0.36, nd.math("MULTIPLY", run, 0.25)))
    # plate seams
    s = P._sep(nd, co)
    seam = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", s["X"], 9.6)), 0.006)
    seam = nd.math("MAXIMUM", seam, nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", z, 2.7)), 0.018))
    dent = nd.noise(0.55, 2.0, 0.5, co)
    nd.set(b, "Normal", nd.bump(nd.math("SUBTRACT", nd.math("MULTIPLY", dent, 0.8), nd.math("MULTIPLY", seam, 0.25)), strength=0.22, distance=0.12))
    return mat


def mat_thin_glass(name="pane"):
    mat, nd, out = SP._bare(name)
    tr = nd.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = rgba(0.84, 0.90, 0.90)
    gl = nd.new("ShaderNodeBsdfGlossy", inputs={"Roughness": 0.02})
    fr = nd.new("ShaderNodeFresnel", inputs={"IOR": 1.5})
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("MULTIPLY", fr.outputs[0], 0.45), mx.inputs[0])
    nd.l.new(tr.outputs[0], mx.inputs[1])
    nd.l.new(gl.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


LAMP_COLORS = [(0.01, 0.70, 0.06), (1.0, 0.24, 0.0), (1.0, 0.008, 0.004)]        # green, amber, red


def _lamp_color(nd):
    hue = SP.value(nd, "hue", 0.0)
    c = nd.mix(nd.math("MINIMUM", hue, 1.0), rgba(*LAMP_COLORS[0]), rgba(*LAMP_COLORS[1]))
    return nd.mix(nd.math("SUBTRACT", hue, 1.0, clamp=True), c, rgba(*LAMP_COLORS[2]))


def lamp_mats(i):
    """(lens, halo) of crane i's status lamp: Value nodes "lamp" (0..1) and "hue" (0 green, 1 amber, 2 red)."""
    lens, nd, b = e2f.material(f"crane_lamp_{i}", Roughness=0.25, **{"Base Color": gray(0.05)})
    nd.set(b, "Emission Color", _lamp_color(nd))
    nd.set(b, "Emission Strength", nd.math("MULTIPLY", SP.value(nd, "lamp", 0.0), 2.6))
    lens.cycles.emission_sampling = "NONE"
    halo, nd, out = SP._bare(f"crane_halo_{i}")
    em, tr, mx = nd.new("ShaderNodeEmission"), nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader")
    halo.cycles.emission_sampling = "NONE"
    halo["faded"] = True
    nd.set(em, "Color", _lamp_color(nd))
    f = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"]
    k = nd.math("POWER", nd.math("SUBTRACT", 1.0, f, clamp=True), 3.6)
    em.inputs["Strength"].default_value = 1.5
    nd.l.new(nd.math("MULTIPLY", nd.math("MULTIPLY", SP.value(nd, "lamp", 0.0), 0.62), k), mx.inputs[0])
    nd.l.new(tr.outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return lens, halo


def signal_mat(name, node, stagger=False, color=(0.0, 0.26, 1.0), strength=1.7):
    """A glowing position mark. Value node `node` 0..1 brings it on (stagger: one mark after another)."""
    mat, nd, out = SP._bare(name)
    v = SP.value(nd, node, 0.0)
    a = v
    if stagger:
        r = nd.new("ShaderNodeNewGeometry").outputs["Random Per Island"]
        a = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("MULTIPLY", v, 1.12), r), 9.0, clamp=True)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.4}).outputs["Facing"]
    em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*color)})
    nd.set(em, "Color", nd.mix(lw, rgba(*[min(1.0, c + 0.05) for c in color]), rgba(*color)))
    nd.set(em, "Strength", strength)
    tr = nd.new("ShaderNodeBsdfTransparent")
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(a, mx.inputs[0])
    nd.l.new(tr.outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    mat["faded"] = True
    return mat


def _yard_lamp():
    mat, nd, b = e2f.material("yard_lamps", Roughness=0.3, **{"Base Color": gray(0.5), "Emission Color": rgba(1.0, 0.72, 0.42)})
    nd.set(b, "Emission Strength", nd.math("MULTIPLY", SP.value(nd, "lamps", 0.0), 14.0))
    mat.cycles.emission_sampling = "NONE"
    return mat


def _ship_light():
    mat, nd, b = e2f.material("ship_ports", Roughness=0.08, **{"Base Color": rgba(0.012, 0.016, 0.020), "Emission Color": rgba(1.0, 0.70, 0.38)})
    r = nd.new("ShaderNodeNewGeometry").outputs["Random Per Island"]
    nd.set(b, "Emission Strength", nd.math("MULTIPLY", SP.value(nd, "lit", 0.0), nd.math("MULTIPLY", nd.math("GREATER_THAN", r, 0.45), 2.2)))
    mat.cycles.emission_sampling = "NONE"
    return mat


def M(name):
    if name not in _M:
        _M[name] = {
            "crane": lambda: painted("crane_paint", (0.480, 0.098, 0.028)),
            "gantry": lambda: painted("gantry_paint", (0.500, 0.310, 0.045)),
            "white": lambda: painted("white_paint", (0.56, 0.56, 0.53), 0.30, 0.40, 0.22),
            "dark": lambda: painted("dark_steel", (0.045, 0.048, 0.053), 0.3, 0.5, 0.4),
            "lino": lambda: painted("bridge_floor", (0.115, 0.135, 0.125), 0.1, 0.35, 0.0),
            "deck": lambda: painted("deck_paint", (0.120, 0.050, 0.036), 0.3, 0.6, 0.6),
            "lash": lambda: painted("lash_paint", (0.170, 0.165, 0.150), 0.4, 0.5, 0.7),
            "galv": lambda: Y.mat_galv("galv_port", 0.36),
            "rope": lambda: e2f.mat_plain("rope", (0.035, 0.035, 0.037), 0.6),
            "rubber": lambda: e2f.mat_plain("rubber_port", (0.016, 0.016, 0.017), 0.85),
            "glass": lambda: e2f.mat_plain("dark_glass", (0.010, 0.014, 0.018), 0.06),
            "pane": lambda: mat_thin_glass(),
            "ports": _ship_light,
            "orange": lambda: painted("boat_orange", (0.60, 0.14, 0.02), 0.2),
            "lamps": _yard_lamp,
            "conc": lambda: P.mat_pad_concrete("apron", joint=7.5, tone=0.27),
            "asph": mat_yard,
            "lwhite": lambda: mat_line("line_white", (0.52, 0.52, 0.49)),
            "lyellow": lambda: mat_line("line_yellow", (0.52, 0.33, 0.03)),
            "steel": lambda: e2f.mat_plain("rail_steel", (0.30, 0.28, 0.26), 0.35, 0.9),
            "box": lambda: mat_box("container"),
            "boxlock": lambda: painted("container_locks", (0.22, 0.22, 0.21), 0.3),
        }[name]()
    return _M[name]


# ----------------------------------------------------------------------------- containers


def box_mesh(name, col, length=CL, material=None):
    """One container, origin at the middle of its underside, doors on +X: real corrugations, corner posts, locks."""
    g = P.Geo()
    hx, hy = length / 2, CW / 2
    # corrugated long sides: an outline of trapezoids pushed up in Z
    def wall(p0, p1, normal, n):
        p0, p1, nn = Vector(p0), Vector(p1), Vector(normal) * -0.040
        pts = []
        for i in range(n):
            for u, d in ((0.0, 0), (0.30, 0), (0.50, 1), (0.80, 1)):
                pts.append(p0.lerp(p1, (i + u) / n) + nn * d)
        pts.append(p1)
        k = len(pts)
        vs = [tuple(p + Vector((0, 0, 0.16))) for p in pts] + [tuple(p + Vector((0, 0, CH - 0.11))) for p in pts]
        g.add(vs, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], 0)
    n = int(round(length / 0.30))
    wall((-hx + 0.1, -hy + 0.012, 0), (hx - 0.1, -hy + 0.012, 0), (0, -1, 0), n)
    wall((hx - 0.1, hy - 0.012, 0), (-hx + 0.1, hy - 0.012, 0), (0, 1, 0), n)
    wall((-hx + 0.012, hy - 0.1, 0), (-hx + 0.012, -hy + 0.1, 0), (-1, 0, 0), 8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((sx * (hx - 0.08), sy * (hy - 0.08), CH / 2), (0.16, 0.16, CH), 0)
            for z in (0.06, CH - 0.06):
                g.box((sx * (hx - 0.085), sy * (hy - 0.080), z), (0.178, 0.166, 0.124), 1)
    for sy in (-1, 1):
        g.box((0, sy * (hy - 0.05), 0.08), (length - 0.3, 0.10, 0.16), 0)
        g.box((0, sy * (hy - 0.04), CH - 0.055), (length - 0.3, 0.08, 0.11), 0)
    for sx in (-1, 1):
        g.box((sx * (hx - 0.05), 0, 0.08), (0.10, CW - 0.3, 0.16), 0)
        g.box((sx * (hx - 0.05), 0, CH - 0.055), (0.10, CW - 0.3, 0.11), 0)
    # roof with shallow ribs
    m = int(round(length / 0.9))
    for i in range(m):
        x0 = -hx + 0.1 + (length - 0.2) * i / m
        g.box((x0 + (length - 0.2) / m / 2, 0, CH - 0.045), ((length - 0.2) / m - 0.12, CW - 0.24, 0.05), 0)
    g.box((0, 0, CH - 0.065), (length - 0.15, CW - 0.15, 0.03), 0)
    # doors
    for sy in (-1, 1):
        g.box((hx - 0.045, sy * 0.555, CH / 2 + 0.02), (0.05, 1.07, CH - 0.32), 0)
        for z in (0.55, 1.05, 1.55, 2.05):
            g.box((hx - 0.018, sy * 0.555, z), (0.02, 0.98, 0.26), 0)
        for y in (0.28, 0.82):
            g.tube((hx + 0.004, sy * y, 0.14), (hx + 0.004, sy * y, CH - 0.10), 0.019, 1, 6)
            g.box((hx + 0.012, sy * (y - 0.12), 1.12), (0.02, 0.34, 0.035), 1)
    return g.finish(name, col, [material or M("box"), M("boxlock")])


def _gn_boxes(src):
    """The instancer for one source container (the object sits in the group itself)."""
    key = "port_boxes_" + src.name
    g = bpy.data.node_groups.get(key)
    if g:
        return g
    g = bpy.data.node_groups.new(key, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(g)
    i, o = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    oi = nd.new("GeometryNodeObjectInfo")
    oi.inputs["As Instance"].default_value = True
    oi.inputs["Object"].default_value = src
    ya = nd.new("GeometryNodeInputNamedAttribute", data_type="FLOAT")
    ya.inputs["Name"].default_value = "yaw"
    rot = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(ya.outputs["Attribute"], rot.inputs["Z"])
    ip = nd.new("GeometryNodeInstanceOnPoints")
    nd.l.new(i.outputs["Geometry"], ip.inputs["Points"])
    nd.l.new(oi.outputs["Geometry"], ip.inputs["Instance"])
    nd.l.new(rot.outputs[0], ip.inputs["Rotation"])
    nd.l.new(ip.outputs[0], o.inputs[0])
    return g


def boxes(name, col, src, items, parent=None):
    """Many containers in one object: items = [(x, y, z of the underside, yaw, tint)]."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([it[:3] for it in items], [], [])
    a = me.attributes.new("yaw", "FLOAT", "POINT")
    a.data.foreach_set("value", [it[3] for it in items])
    a = me.attributes.new("tint", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", [v for it in items for v in (*it[4], 1.0)])
    o = e2f.link(bpy.data.objects.new(name, me), col)
    md = o.modifiers.new("boxes", "NODES")
    md.node_group = _gn_boxes(src)
    if parent is not None:
        o.parent = parent
    return o


def stack_items(rng, x, y, z, h, items40, items20, ship=False):
    """Fill one slot h tiers high: mostly 40-foot boxes, now and then a pair of 20-foot ones at the bottom."""
    pair = rng.random() < 0.16
    for t in range(h):
        jx, jy = (0.0, 0.0) if ship else (rng.uniform(-0.05, 0.05), rng.uniform(-0.035, 0.035))
        yaw = math.pi if rng.random() < 0.5 else 0.0
        if pair and t < 2:
            for s in (-1, 1):
                items20.append((x + s * 3.07 + jx, y + jy, z + t * TIER, yaw, rng.choice(TINTS)))
        else:
            items40.append((x + jx, y + jy, z + t * TIER, yaw, rng.choice(TINTS)))


# ----------------------------------------------------------------------------- the quay crane

CRANE = {"half": 9.0, "sea": -12.0, "land": 12.0, "boom": -59.0, "back": 33.0, "girder": 44.0, "apex": (0.0, -9.5, 68.0), "rail_z": 42.3}


def zigzag(g, x, y, z0, z1, mat, w=0.85, run=3.6, rise=3.6, side=1):
    """Flights of stairs up beside a leg, with landings."""
    z, s = z0, 1
    while z < z1 - 0.5:
        zz = min(z1, z + rise)
        g.stair((x, y - s * run / 2, z), (x, y + s * run / 2, zz), (1, 0, 0), w, mat, rise=0.45)
        g.box((x, y + s * (run / 2 + 0.5), zz), (w + 0.2, 1.1, 0.06), mat)
        g.rail([(x + side * (w / 2), y + s * (run / 2 + 0.0), zz), (x + side * (w / 2), y + s * (run / 2 + 1.0), zz), (x - side * (w / 2), y + s * (run / 2 + 1.0), zz)], mat, post=1.1, w=0.05)
        z, s = zz, -s


def crane_meshes(col):
    """The shared meshes of a ship-to-shore crane: frame, trolley, spreader (origins as in crane())."""
    c = CRANE
    H, ys, yl, G = c["half"], c["sea"], c["land"], c["girder"]
    ax, ay, az = c["apex"]
    g = P.Geo()                                    # 0 paint, 1 dark, 2 galvanized, 3 white, 4 glass, 5 rope, 6 lamps
    for sx in (-1, 1):
        x = sx * H
        for y in (ys, yl):
            g.beam((x, y, 2.6), (x, y, G - 1.0), 1.55, 0)
            g.box((x, y, 14.6), (1.9, 1.9, 2.5), 0)
            g.box((x, y, G - 1.2), (1.95, 1.95, 2.3), 0)
            # equalizer and bogies
            g.box((x * 0.98, y, 2.2), (5.4, 1.1, 0.75), 0)
            for d in (-1.75, 1.75):
                g.box((x * 0.98 + d, y, 1.35), (2.7, 1.25, 0.65), 1)
                for e in (-0.75, 0.75):
                    g.tube((x * 0.98 + d + e, y - 0.32, 0.55), (x * 0.98 + d + e, y + 0.32, 0.55), 0.42, 1, 14)
            g.box((x * 0.98 + sx * 3.5, y, 1.3), (0.9, 0.5, 0.5), 1)
        g.beam((x, ys, 14.6), (x, yl, 14.6), 1.25, 0, h=1.9)
        g.beam((x, ys, G - 1.2), (x, yl, G - 1.2), 1.25, 0, h=1.9)
        g.tube((x, yl, 15.8), (x, 0.0, G - 2.4), 0.46, 0, 12)
        g.tube((x, ys, 15.8), (x, 0.0, G - 2.4), 0.46, 0, 12)
        # A-frame
        g.beam((x, ys, G), (sx * 2.6, ay, az), 1.05, 0)
        g.tube((sx * 5.0, yl + 1.0, G + 1.0), (sx * 2.6, ay, az), 0.42, 0, 12)
        # the twin box girders, with walkways and rails
        gx = sx * 3.55
        g.beam((gx, c["boom"], G + 0.2), (gx, c["back"], G + 0.2), 1.15, 0, h=2.3)
        g.beam((gx - sx * 0.75, c["boom"] + 0.5, G - 1.0), (gx - sx * 0.75, c["back"] - 0.5, G - 1.0), 0.35, 1, h=0.18)
        wx = gx + sx * 1.15
        g.box((wx, (c["boom"] + c["back"]) / 2, G - 0.55), (1.0, c["back"] - c["boom"], 0.07), 2)
        g.rail([(wx + sx * 0.48, c["boom"], G - 0.5), (wx + sx * 0.48, c["back"], G - 0.5)], 2, post=2.6, w=0.06)
        n = 15
        for i in range(n + 1):
            y = c["boom"] + (c["back"] - c["boom"]) * i / n
            g.beam((gx + sx * 0.5, y, G - 0.9), (wx + sx * 0.45, y, G - 0.6), 0.10, 0)
            g.box((gx, y, G + 0.2), (1.21, 0.10, 2.36), 0)
        # forestays and backstays: flat bars with pins
        for y1, r in ((-31.0, 0.20), (-54.0, 0.20), (29.0, 0.22)):
            a, b = Vector((sx * 2.6, ay, az)), Vector((gx, y1, G + 1.5))
            g.beam(a, b, r * 1.1, 0, h=r * 2.2)
            m = a.lerp(b, 0.5)
            g.box(tuple(m), (0.4, 0.8, 0.8), 1)
            g.box((gx, y1, G + 1.7), (0.5, 1.2, 0.9), 0)
    for y in (ys, yl):
        g.beam((-H, y, 3.6), (H, y, 3.6), 1.3, 0, h=1.7)
        g.beam((-H, y, 14.6), (H, y, 14.6), 1.35, 0, h=2.2)
        g.beam((-H, y, G - 1.2), (H, y, G - 1.2), 1.5, 0, h=2.3)
    for y in (c["boom"] + 0.6, -36.0, -24.0, -13.8, 14.5, c["back"] - 0.6):
        g.beam((-3.5, y, G + 0.9), (3.5, y, G + 0.9), 0.75, 0, h=0.9)
    g.beam((-2.9, ay, az), (2.9, ay, az), 1.2, 0, h=1.5)
    g.beam((-5.4, ay * 0.6 + ys * 0.4, 56.0), (5.4, ay * 0.6 + ys * 0.4, 56.0), 0.7, 0)
    g.box((0, ay, az + 0.9), (7.0, 2.6, 0.08), 2)
    g.rail([(-3.4, ay - 1.25, az + 0.9), (3.4, ay - 1.25, az + 0.9), (3.4, ay + 1.25, az + 0.9), (-3.4, ay + 1.25, az + 0.9), (-3.4, ay - 1.25, az + 0.9)], 2, post=1.5, w=0.06)
    # machinery house
    g.box((0, 21.5, G + 4.2), (8.6, 13.0, 5.2), 3)
    g.box((0, 21.5, G + 6.95), (9.1, 13.5, 0.3), 1)
    g.box((0, 21.5, G + 1.45), (9.4, 14.2, 0.25), 1)
    for y in (17.5, 21.5, 25.5):
        for sx in (-1, 1):
            g.box((sx * 4.32, y, G + 4.4), (0.06, 1.7, 1.2), 1)
    g.box((-2.2, 21.5, G + 7.6), (2.2, 2.6, 1.1), 3)
    g.box((2.2, 24.0, G + 7.5), (1.6, 1.6, 0.9), 2)
    for sx in (-1, 1):
        g.rail([(sx * 4.65, 14.5, G + 1.6), (sx * 4.65, 28.5, G + 1.6)], 2, post=2.0, w=0.06)
    # stairs, lift shaft, cable reel, flood lamps
    zigzag(g, H + 1.7, yl - 1.0, 4.4, G - 1.0, 2)
    for z in range(8, 42, 6):
        g.beam((H, yl, z), (H + 1.7, yl, z), 0.14, 2)
    g.box((-H - 1.5, yl, 22.5), (1.5, 1.5, 37.0), 2)
    g.tube((-H + 3.0, yl + 1.1, 7.2), (-H + 3.0, yl + 1.7, 7.2), 2.3, 1, 28)
    g.tube((-H + 3.0, yl + 1.0, 7.2), (-H + 3.0, yl + 1.8, 7.2), 0.5, 0, 14)
    g.box((4.2, yl + 1.2, 6.0), (2.4, 1.3, 2.6), 3)
    for sx in (-1, 1):
        for y in (-50.0, -38.0, -20.0, -4.0, 6.0):
            g.box((sx * 4.9, y, G - 1.2), (0.7, 0.5, 0.35), 1)
            g.box((sx * 4.9, y, G - 1.40), (0.55, 0.38, 0.04), 6)
    frame = g.finish("sts_frame", col, [M("crane"), M("dark"), M("galv"), M("white"), M("glass"), M("rope"), M("lamps")], angle=30, smooth=True)
    # trolley with the operator's cab (origin on the girder's line, z = rail)
    t = P.Geo()
    t.box((0, 0, 0.0), (6.0, 5.0, 0.55), 1)
    t.box((0, 0.3, 0.7), (4.2, 3.0, 0.9), 0)
    for sx in (-1, 1):
        t.tube((sx * 1.5, -1.6, 0.75), (sx * 1.5, 1.6, 0.75), 0.42, 1, 14)
        for sy in (-1, 1):
            t.box((sx * 2.8, sy * 2.1, 0.2), (0.35, 0.8, 0.8), 1)
    t.box((1.6, 4.2, -1.8), (2.1, 2.5, 2.3), 3)
    t.box((1.6, 2.92, -1.75), (1.85, 0.06, 1.75), 4)
    t.box((1.6, 4.1, -2.97), (1.75, 1.9, 0.05), 4)
    for sx in (-1, 1):
        t.box((1.6 + sx * 1.06, 3.8, -1.55), (0.05, 1.5, 1.2), 4)
        t.beam((1.6 + sx * 0.9, 5.2, -0.7), (1.6 + sx * 0.9, 2.3, 0.0), 0.16, 1)
        t.beam((1.6 + sx * 0.9, 3.2, -0.7), (1.6 + sx * 0.9, 2.3, 0.0), 0.16, 1)
    trolley = t.finish("sts_trolley", col, [M("crane"), M("dark"), M("galv"), M("white"), M("glass")])
    spreader = spreader_mesh("sts_spreader", col)
    ropes = rope_mesh(col)
    return {"frame": frame, "trolley": trolley, "spreader": spreader, "ropes": ropes}


def spreader_mesh(name, col):
    """Origin at the underside of the spreader (the top of the container it holds)."""
    s = P.Geo()
    s.box((0, 0, 0.42), (6.4, 0.9, 0.5), 0)
    for sy in (-1, 1):
        s.beam((-5.9, sy * 0.38, 0.34), (5.9, sy * 0.38, 0.34), 0.28, 0, h=0.36)
    for sx in (-1, 1):
        s.box((sx * 5.95, 0, 0.26), (0.38, 2.44, 0.42), 0)
        for sy in (-1, 1):
            s.box((sx * 6.02, sy * 1.12, 0.12), (0.28, 0.28, 0.24), 1)
            s.beam((sx * 6.05, sy * 1.16, 0.25), (sx * 6.22, sy * 1.36, -0.32), 0.12, 1)
    s.box((0, 0, 1.05), (3.6, 1.5, 0.55), 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            s.tube((sx * 1.45, sy * 0.75, 1.55), (sx * 1.45, sy * 0.45, 1.55), 0.42, 1, 14)
    return s.finish(name, col, [M("gantry"), M("dark")])


def rope_mesh(col):
    """Four rope falls one meter long, hanging down from z = 0: scaled to the hoist's length."""
    r = P.Geo()
    for sx in (-1, 1):
        for sy in (-1, 1):
            for d in (-0.14, 0.14):
                r.tube((sx * 1.45 + d, sy * 0.62, 0), (sx * 1.45 + d, sy * 0.62, -1.0), 0.035, 0, 5, caps=False)
    return r.finish("hoist_ropes", col, [M("rope")], recalc=False)


def _dup(o, name, col, parent=None, loc=(0, 0, 0)):
    d = bpy.data.objects.new(name, o.data)
    for md in o.modifiers:
        m2 = d.modifiers.new(md.name, md.type)
        m2.node_group = md.node_group
    d.parent = parent
    d.location = loc
    return e2f.link(d, col)


def crane(i, col, parts, loc):
    """One crane. "trolley" (moves along y) and "spreader" (moves along z, a child of the trolley) are empties."""
    root = e2f.empty(f"crane_{i}", loc, col)
    _dup(parts["frame"], f"crane_{i}_frame", col, root)
    tr = e2f.empty(f"crane_{i}_trolley", (0, 0, CRANE["rail_z"]), col)
    tr.parent = root
    _dup(parts["trolley"], f"crane_{i}_car", col, tr)
    sp = e2f.empty(f"crane_{i}_spreader", (0, 0, -8), col)
    sp.parent = tr
    _dup(parts["spreader"], f"crane_{i}_spread", col, sp)
    ro = _dup(parts["ropes"], f"crane_{i}_ropes", col, tr, (0, 0, 0.7))
    lens, halo = lamp_mats(i)
    ax, ay, az = CRANE["apex"]
    g = P.Geo()
    g.tube((0, ay, az + 0.9), (0, ay, az + 2.4), 0.35, 1, 10)
    g.tube((0, ay, az + 2.4), (0, ay, az + 4.3), 0.95, 0, 20)
    g.ball((0, ay, az + 4.3), 0.95, 0, 20)
    for y, s in ((CRANE["sea"], -1), (CRANE["land"], 1)):           # a light bar on both faces of the portal beam
        g.box((0, y + s * 0.74, 14.6), (9.0, 0.14, 0.62), 1)
        g.box((0, y + s * 0.83, 14.6), (8.6, 0.10, 0.40), 0)
    g.finish(f"crane_{i}_lamp", col, [lens, M("dark")], smooth=True, parent=root)
    h = P.Geo()
    h.ball((0, ay, az + 3.9), 4.6, 0, 32)
    o = h.finish(f"crane_{i}_halo", col, [halo], smooth=True, parent=root, shadow=False, angle=180)
    o.visible_diffuse = o.visible_glossy = False
    r = P.Geo()
    r.ring((0, 0), 17.2, 17.75, 20.9, 21.25, 0, 96)
    r.ring((0, 0), 16.3, 16.45, 21.0, 21.15, 0, 96)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        r.ring((0, 0), 17.75, 19.3, 20.9, 21.25, 0, 4, a - 0.04, a + 0.04)
    rm = signal_mat(f"port_ring_{i}", "ring")
    ro2 = r.finish(f"crane_{i}_ring", col, [rm], parent=root, shadow=False)
    ro2.visible_diffuse = ro2.visible_glossy = False
    return {"root": root, "trolley": tr, "spreader": sp, "ropes": ro, "lamp": (lens, halo), "ring": rm, "x": loc[0]}


def hoist(cr, y, z, frame=None):
    """Put a crane's (or gantry's) trolley at y and the underside of its spreader at height z above the crane's root."""
    zt = cr["trolley"].location.z
    cr["trolley"].location.y = y
    cr["spreader"].location.z = z - zt
    cr["ropes"].scale.z = max(0.05, zt + 0.7 - (z + 1.55))
    if frame is not None:
        cr["trolley"].keyframe_insert("location", index=1, frame=frame)
        cr["spreader"].keyframe_insert("location", index=2, frame=frame)
        cr["ropes"].keyframe_insert("scale", index=2, frame=frame)


# ----------------------------------------------------------------------------- the yard gantry

RTG = {"y0": -10.6, "y1": 13.4, "top": 19.4, "half": 4.2}


def gantry_meshes(col):
    g = P.Geo()
    y0, y1, T, H = RTG["y0"], RTG["y1"], RTG["top"], RTG["half"]
    for y in (y0, y1):
        for sx in (-1, 1):
            g.beam((sx * H * 0.75, y, 1.8), (sx * H * 0.55, y, T), 0.75, 0)
            for d in (-0.85, 0.85):
                g.tube((sx * (H - 0.2) + d, y - 0.3, 0.75), (sx * (H - 0.2) + d, y + 0.3, 0.75), 0.75, 2, 18)
            g.box((sx * (H - 0.2), y, 1.35), (2.2, 0.9, 0.5), 1)
        g.beam((-H - 0.6, y, 1.9), (H + 0.6, y, 1.9), 0.7, 0, h=0.9)
        g.beam((-H * 0.65, y, 11.5), (H * 0.65, y, 11.5), 0.45, 0)
    for sx in (-1, 1):
        g.beam((sx * H * 0.55, y0 - 1.6, T + 0.6), (sx * H * 0.55, y1 + 1.6, T + 0.6), 0.75, 0, h=1.5)
        g.rail([(sx * H * 0.75, y0 - 1.4, T + 1.3), (sx * H * 0.75, y1 + 1.4, T + 1.3)], 3, post=2.4, w=0.05)
    for y in (y0 - 1.4, y1 + 1.4):
        g.beam((-H * 0.55, y, T + 0.6), (H * 0.55, y, T + 0.6), 0.5, 0, h=0.9)
    g.box((0, y1 + 0.7, 3.4), (4.4, 1.5, 2.2), 4)
    g.box((0, y0 - 0.6, 3.0), (2.4, 1.0, 1.5), 4)
    for k in range(9):
        g.beam((-H * 0.75 - 0.6, y0 - 0.5, 2.4 + k * 1.9), (-H * 0.75 - 0.6, y0 + 0.4, 2.4 + k * 1.9), 0.05, 3)
    frame = g.finish("rtg_frame", col, [M("gantry"), M("dark"), M("rubber"), M("galv"), M("white")], smooth=True, angle=30)
    t = P.Geo()
    t.box((0, 0, 0.3), (5.2, 3.4, 0.5), 1)
    t.box((0, 0, 1.0), (2.6, 2.4, 1.1), 4)
    t.box((1.5, 2.6, -1.4), (1.7, 1.8, 2.0), 4)
    t.box((1.5, 1.68, -1.4), (1.5, 0.05, 1.5), 2)
    t.beam((1.5, 2.2, -0.4), (1.5, 1.4, 0.2), 0.5, 1)
    return {"frame": frame, "trolley": t.finish("rtg_trolley", col, [M("gantry"), M("dark"), M("glass"), M("galv"), M("white")])}


def gantry(i, col, parts, sts, loc):
    root = e2f.empty(f"gantry_{i}", loc, col)
    _dup(parts["frame"], f"gantry_{i}_frame", col, root)
    tr = e2f.empty(f"gantry_{i}_trolley", (0, 0, RTG["top"] + 1.3), col)
    tr.parent = root
    _dup(parts["trolley"], f"gantry_{i}_car", col, tr)
    sp = e2f.empty(f"gantry_{i}_spreader", (0, 0, -3), col)
    sp.parent = tr
    _dup(sts["spreader"], f"gantry_{i}_spread", col, sp)
    return {"root": root, "trolley": tr, "spreader": sp, "ropes": _dup(sts["ropes"], f"gantry_{i}_ropes", col, tr, (0, 0, 0.7))}


# ----------------------------------------------------------------------------- yard trucks


def truck_meshes(col):
    """A terminal tractor (origin on the ground under its fifth wheel, nose +X) and a skeletal trailer (origin at its kingpin)."""
    g = P.Geo()                                  # 0 paint, 1 dark, 2 rubber, 3 glass, 4 white
    g.box((0.9, 0, 0.75), (5.4, 0.95, 0.35), 1)
    g.box((2.75, 0, 1.0), (1.7, 2.3, 0.7), 0)
    Y.loft(g, [(1.35, 1.3, 3.15, 0.62, 0.55, 0.08), (2.7, 1.3, 3.2, 0.64, 0.56, 0.10), (3.05, 1.3, 2.3, 0.62, 0.58, 0.08)], 0)
    for sy in (-1, 1):
        g.box((2.0, sy * 0.615, 2.45), (1.05, 0.03, 0.85), 3)
        g.box((3.35, sy * 0.85, 0.95), (0.28, 0.30, 0.18), 4)
    g.quad((2.80, -0.50, 2.28), (2.80, 0.50, 2.28), (2.735, 0.46, 3.05), (2.735, -0.46, 3.05), 3)
    g.box((1.33, 0, 2.5), (0.04, 0.85, 0.85), 3)
    g.box((2.4, -0.95, 1.65), (1.4, 0.55, 0.65), 0)
    g.tube((1.6, 0.9, 1.0), (1.6, 0.9, 3.0), 0.07, 1, 8)
    g.box((0.1, 0, 1.08), (1.3, 1.1, 0.12), 1)
    g.box((1.8, 0, 3.32), (0.35, 0.35, 0.22), 5)
    for x, w in ((2.75, 0.32), (0.0, 0.62)):
        for sy in (-1, 1):
            Y.rev(g, (x, sy * (1.22 - w), 0.52), (0, sy, 0), [(0, 0.30), (0.0, 0.52), (w, 0.52), (w, 0.30), (w - 0.06, 0.28), (w - 0.06, 0.05)], 18, 2)
            Y.rev(g, (x, sy * 1.12, 0.52), (0, sy, 0), [(0, 0.27), (0.05, 0.2)], 12, 4)
    tractor = g.finish("yard_tractor", col, [M("white"), M("dark"), M("rubber"), M("glass"), M("white"), M("orange")], smooth=True, angle=35)
    t = P.Geo()
    for sy in (-1, 1):
        t.beam((0.8, sy * 0.45, 1.28), (-11.6, sy * 0.45, 1.28), 0.16, 0, h=0.34)
    for x in (0.7, -2.2, -5.4, -8.6, -11.4):
        t.box((x, 0, 1.32), (0.28, 2.42, 0.22), 0)
        for sy in (-1, 1):
            t.box((x, sy * 1.24, 1.46), (0.30, 0.05, 0.22), 1)
    for x in (-8.9, -10.2):
        for sy in (-1, 1):
            Y.rev(t, (x, sy * 0.62, 0.52), (0, sy, 0), [(0, 0.30), (0, 0.52), (0.60, 0.52), (0.60, 0.30), (0.54, 0.28), (0.54, 0.05)], 18, 2)
        t.tube((x, -1.0, 0.52), (x, 1.0, 0.52), 0.10, 0, 8)
    for sy in (-1, 1):
        t.box((-2.6, sy * 0.8, 0.75), (0.16, 0.16, 0.95), 0)
        t.box((-11.75, sy * 0.95, 1.1), (0.06, 0.35, 0.14), 3)
    trailer = t.finish("yard_trailer", col, [M("dark"), M("gantry"), M("rubber"), M("orange")], smooth=True, angle=35)
    return {"tractor": tractor, "trailer": trailer}


BED_Z, BED_X = 1.44, -5.35            # where a container sits on the trailer


def truck(i, col, parts, box=None):
    a = e2f.empty(f"yardtruck_{i}", (0, 0, 0), col)
    b = e2f.empty(f"yardtrailer_{i}", (0, 0, 0), col)
    _dup(parts["tractor"], f"yardtruck_{i}_m", col, a)
    _dup(parts["trailer"], f"yardtrailer_{i}_m", col, b)
    if box is not None:
        _dup(box, f"yardtrailer_{i}_box", col, b, (BED_X, 0, BED_Z))
    return {"tractor": a, "trailer": b}


# ----------------------------------------------------------------------------- the container ship

SHIP = {"deck": 10.0, "bays": [-66.0 + 14.6 * k for k in range(11)], "aft": -106.0, "stow": 11.5, "pitch": 2.50, "house": (-89.0, -76.0), "bridge_z": 35.3}


def _cl(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def _ss(x, a, b):
    t = _cl((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def hull_half(x, z):
    """Half breadth of the hull at x (bow +X) and height z over the waterline."""
    t = _cl(z / 12.0)
    x0, x1 = 34.0 + 30.0 * t, 107.0 + 9.0 * _cl(z / 14.0)
    w = 16.0
    if x > x0:
        q = _cl((x - x0) / (x1 - x0))
        w *= max(0.0, 1 - q ** (1.75 + 0.9 * t))
    if x < -62:
        q = _cl((-62 - x) / 52.0)
        k = _cl((z + 9.0) / 13.0)
        w *= 1 - (1 - k) * 0.95 * q ** 1.6 - 0.07 * q ** 4
    if z < -6:
        w *= 1 - 0.25 * _cl((-6 - z) / 3.0) ** 2
    return max(w, 0.05)


def _ztop(x):
    return SHIP["deck"] + 4.6 * _ss(x, 86.0, 95.0)


def ship_hull(col, mats):
    n, m = 110, 26
    vs, fs, ms = [], [], []
    us = [1 - (1 - i / n) ** 1.25 for i in range(n + 1)]
    for side in (-1, 1):
        base = len(vs)
        for u in us:
            for j in range(m + 1):
                v = j / m
                z0 = -9.0 + 19.0 * v
                zt = -9.0 + (_ztop(200.0) + 9.0) * v             # this line's height at the stem
                xs, xe = -114.0 + 9.0 * _cl(-z0 / 7.0), 107.0 + 9.0 * _cl(zt / 14.0)
                x = xs + (xe - xs) * u
                z = -9.0 + (_ztop(x) + 9.0) * v
                vs.append((x, side * hull_half(x, z), z))
        for i in range(n):
            for j in range(m):
                a = base + i * (m + 1) + j
                q = (a, a + m + 1, a + m + 2, a + 1)
                fs.append(q if side < 0 else q[::-1])
                ms.append(0)
    k = (n + 1) * (m + 1)
    for j in range(m):                                          # the transom
        fs.append((j, j + 1, k + j + 1, k + j))
        ms.append(0)
    g = P.Geo()
    g.v, g.f, g.m = vs, fs, ms
    # decks: the main deck and the raised forecastle inside its bulwark
    def deck(x0, x1, z, steps, inset=0.02):
        for i in range(steps):
            a, b = x0 + (x1 - x0) * i / steps, x0 + (x1 - x0) * (i + 1) / steps
            wa, wb = max(0.05, hull_half(a, z) - inset), max(0.05, hull_half(b, z) - inset)
            g.quad((a, -wa, z), (b, -wb, z), (b, wb, z), (a, wa, z), 1)
    deck(-113.9, 92.0, 9.95, 60)
    deck(90.5, 114.3, 13.2, 20, 0.12)
    w = hull_half(90.5, 11)
    g.quad((90.5, -w, 9.95), (90.5, w, 9.95), (90.5, w, 13.25), (90.5, -w, 13.25), 2)
    return g.finish("ship_hull", col, mats, smooth=True, angle=35, recalc=False)


def ship_rows(x):
    """The y of the container rows a bay at x can hold."""
    w = min(hull_half(x + 6.0, 9.9), hull_half(x - 6.0, 9.9)) - 0.35
    n = int(2 * w / SHIP["pitch"])
    return [(j - (n - 1) / 2) * SHIP["pitch"] for j in range(n)]


def ship(col, src40, src20, seed=4, hull=(0.022, 0.040, 0.075), heights=None, interior=False, name="ship"):
    """The container ship: 230 m long (x -114..116), 32 wide, bow +X, waterline z = 0, main deck z 10, containers from z 11.5,
    bridge deck z 35.3. heights(bay index, row index, rows) -> tiers or None."""
    root = e2f.empty(name, (0, 0, 0), col)
    hm = mat_hullside(f"{name}_side", hull)
    ship_hull(col, [hm, M("deck"), M("lash")]).parent = root
    rng = random.Random(seed)
    g = P.Geo()                              # 0 white, 1 dark, 2 galvanized, 3 lash gray, 4 dark windows, 5 pane, 6 orange, 7 deck red, 8 funnel
    a40, a20 = [], []
    bays = SHIP["bays"] + [SHIP["aft"]]
    for k, bx in enumerate(bays):
        rows = ship_rows(bx)
        if not rows:
            continue
        w = rows[-1] + 1.3
        g.box((bx, 0, 10.65), (12.6, 2 * min(w, 14.8), 1.35), 7)             # hatch covers
        base = rng.choice((3, 4, 4, 5, 5))
        for j, y in enumerate(rows):
            h = heights(k, j, len(rows)) if heights else None
            if h is None:
                h = max(2, min(5, base + rng.choice((0, 0, 0, 0, -1, -1, 1))))
            stack_items(rng, bx, y, SHIP["stow"], h, a40, a20, ship=True)
            g.box((bx, y, 11.40), (12.3, 0.25, 0.2), 1)
    for k in range(len(SHIP["bays"]) + 1):                                      # lashing bridges between the bays
        x = SHIP["bays"][0] - 7.3 + 14.6 * k
        if x > 90:
            continue
        w = hull_half(min(x + 1, 84), 9.9) - 0.4
        cnt = max(2, int(2 * w / 5.0))
        for j in range(cnt + 1):
            y = -w + 2 * w * j / cnt
            g.beam((x, y, 9.9), (x, y, 19.4), 0.32, 3)
            if j < cnt:
                y2 = -w + 2 * w * (j + 1) / cnt
                if j % 2 == 0:
                    g.beam((x, y, 9.9), (x, y2, 14.0), 0.16, 3)
                    g.beam((x, y2, 14.2), (x, y, 19.2), 0.16, 3)
        for z in (14.1, 16.7, 19.4):
            g.box((x, 0, z), (0.9, 2 * w, 0.12), 3)
            for s in (-1, 1):
                g.beam((x + s * 0.42, -w, z + 1.0), (x + s * 0.42, w, z + 1.0), 0.05, 2)
    # rails along the deck, bow gear
    for s in (-1, 1):
        g.rail([(x, s * (hull_half(x, 9.9) - 0.25), 9.95) for x in range(-112, 88, 8)], 2, post=2.0, w=0.05)
        for x in (97.0, 102.0):
            g.tube((x, s * 2.4 - 0.9, 14.1), (x, s * 2.4 + 0.9, 14.1), 0.7, 1, 16)
            g.box((x, s * 2.4, 13.6), (1.6, 2.4, 0.7), 1)
    g.tube((106.0, 0, 13.2), (106.0, 0, 25.0), 0.28, 0, 10, r2=0.16)
    g.beam((106.0, -1.4, 22.0), (106.0, 1.4, 22.0), 0.14, 0)
    g.box((89.2, 0, 13.4), (0.35, 24.0, 6.8), 3)                                 # breakwater
    # the accommodation block
    hx0, hx1 = SHIP["house"]
    bz = SHIP["bridge_z"]
    hw = 13.0
    g.box(((hx0 + hx1) / 2, 0, (9.9 + bz) / 2), (hx1 - hx0, 2 * hw, bz - 9.9 - 0.02), 0)
    decks = 8
    dh = (bz - 9.9) / decks
    for d in range(1, decks + 1):
        z = 9.9 + d * dh
        g.box(((hx0 + hx1) / 2 - 0.9, 0, z - 0.06), (hx1 - hx0 + 2.6, 2 * hw + 1.6, 0.14), 0)
        if d < decks:
            g.rail([(hx1, hw + 0.75, z), (hx0 - 2.1, hw + 0.75, z), (hx0 - 2.1, -hw - 0.75, z), (hx1, -hw - 0.75, z)], 2, post=1.9, w=0.05)
    for d in range(decks):
        z = 9.9 + (d + 0.56) * dh
        for i in range(11):
            y = (i - 5) * 2.25
            if d > 0:
                g.box((hx1 + 0.02, y, z), (0.08, 0.85, 1.0), 4)
            g.box((hx0 - 0.02, y, z), (0.08, 0.75, 0.9), 4)
        for sy in (-1, 1):
            for x in (hx0 + 2, hx0 + 4.6, hx0 + 8.2, hx0 + 10.8):
                g.box((x, sy * (hw + 0.02), z), (0.85, 0.08, 0.95), 4)
    for d in range(decks - 1):                                                    # outside stairs aft
        z = 9.9 + d * dh
        s = 1 if d % 2 else -1
        g.stair((hx0 - 1.3, s * 2.2, z), (hx0 - 1.3, -s * 2.2, z + dh), (1, 0, 0), 0.8, 2, rise=0.4)
    for sy in (-1, 1):                                                            # lifeboats in their davits
        Y.loft(g, [(-87.4, 17.4, 18.6, 0.3, 0.35, 0.25), (-86.4, 16.6, 19.6, 0.9, 1.05, 0.5), (-82.6, 16.4, 20.1, 1.15, 1.2, 0.6), (-79.4, 16.6, 19.5, 0.9, 1.05, 0.5), (-78.4, 17.4, 18.6, 0.3, 0.35, 0.25)], 6)
        off = len(g.v) - 5 * 20
        for i in range(off, len(g.v)):
            x, y, z = g.v[i]
            g.v[i] = (x, y + sy * 15.4, z)
        for x in (-86.0, -80.0):
            g.beam((x, sy * 13.2, 21.8), (x, sy * 15.6, 21.2), 0.3, 0)
            g.beam((x, sy * 13.2, 16.0), (x, sy * 14.6, 16.2), 0.3, 0)
            g.tube((x, sy * 15.4, 21.2), (x, sy * 15.4, 19.6), 0.04, 1, 6)
    wheelhouse(g, bz)
    # funnel house
    g.box((-96.0, 0, 21.0), (7.0, 11.0, 22.0), 0)
    Y.loft(g, [(-99.0, 32.0, 40.5, 2.6, 2.4, 1.2), (-98.4, 32.0, 41.2, 3.2, 3.0, 1.5), (-93.6, 32.0, 41.8, 3.2, 3.0, 1.5), (-92.9, 32.0, 41.0, 2.6, 2.4, 1.2)], 8)
    for y in (-1.3, 0.0, 1.3):
        g.tube((-96.0, y, 41.0), (-96.4, y, 43.6), 0.42, 1, 14)
    for z in (20.0, 26.0):
        for s in (-1, 1):
            g.box((-96.0, s * 5.52, z), (4.4, 0.08, 2.2), 1)
    mats = [M("white"), M("dark"), M("galv"), M("lash"), M("ports"), M("pane"), M("orange"), M("deck"), painted(f"{name}_funnel", (0.10, 0.12, 0.14), 0.3), M("lino")]
    g.finish("ship_house", col, mats, smooth=True, angle=30, parent=root)
    boxes("ship_boxes40", col, src40, a40, root)
    boxes("ship_boxes20", col, src20, a20, root)
    return {"root": root, "hull_mat": hm}


WH = {"x0": -87.0, "x1": -77.6, "hw": 11.0, "lo": 1.02, "hi": 2.75, "top": 3.15}      # the wheelhouse (heights over its deck)


def wheelhouse(g, z):
    """Open inside, with real panes all round and wings out to the ship's sides."""
    x0, x1, hw, lo, hi, top = (WH[k] for k in ("x0", "x1", "hw", "lo", "hi", "top"))
    g.box(((x0 + x1) / 2 - 0.2, 0, z - 0.08), (x1 - x0 + 2.4, 2 * 17.2, 0.20), 0)
    g.box(((x0 + x1) / 2, 0, z + 0.03), (x1 - x0 - 0.2, 2 * hw - 0.2, 0.02), 9)
    for a, b in ((0, lo), (hi, top)):
        for x in (x0, x1):
            g.box((x, 0, z + (a + b) / 2), (0.14, 2 * hw, b - a), 0)
        for sy in (-1, 1):
            g.box(((x0 + x1) / 2, sy * hw, z + (a + b) / 2), (x1 - x0, 0.14, b - a), 0)
    n = 12
    for i in range(n + 1):
        y = -hw + 2 * hw * i / n
        for x in (x0, x1):
            g.box((x, y, z + (lo + hi) / 2), (0.15, 0.13, hi - lo), 0)
    for i in range(6):
        x = x0 + (x1 - x0) * i / 5
        for sy in (-1, 1):
            g.box((x, sy * hw, z + (lo + hi) / 2), (0.13, 0.15, hi - lo), 0)
    for x in (x0, x1):
        g.quad((x, -hw, z + lo), (x, hw, z + lo), (x, hw, z + hi), (x, -hw, z + hi), 5)
    for sy in (-1, 1):
        g.quad((x0, sy * hw, z + lo), (x1, sy * hw, z + lo), (x1, sy * hw, z + hi), (x0, sy * hw, z + hi), 5)
    g.box(((x0 + x1) / 2 + 0.3, 0, z + top + 0.12), (x1 - x0 + 1.8, 2 * hw + 1.2, 0.24), 0)
    for sy in (-1, 1):                                       # wings: bulwark and rail
        y0, y1 = sy * hw, sy * 17.1
        g.box((x1 + 0.7, (y0 + y1) / 2, z + 0.55), (0.10, abs(y1 - y0), 1.1), 0)
        g.box(((x0 + x1) / 2 + 2.0, y1, z + 0.55), (x1 - x0 - 2.4, 0.10, 1.1), 0)
        g.rail([(x0 + 1.0, y0, z), (x0 + 1.0, y1, z)], 2, post=1.5, w=0.05)
    # the roof: mast, two radar bars, white domes
    r = z + top + 0.24
    g.rail([(x1 + 0.9, -hw, r), (x1 + 0.9, hw, r), (x0, hw, r), (x0, -hw, r), (x1 + 0.9, -hw, r)], 2, post=2.0, w=0.05)
    g.tube((-83.0, 0, r), (-83.0, 0, r + 9.5), 0.34, 0, 12, r2=0.18)
    for zz, L in ((3.0, 4.6), (5.6, 3.4)):
        g.box((-82.2, 0, r + zz - 0.25), (2.0, 1.6, 0.12), 0)
        g.box((-81.8, 0, r + zz + 0.10), (0.5, 0.5, 0.55), 0)
        g.box((-81.8, 0, r + zz + 0.55), (0.22, L, 0.30), 0)
    for s in (-1, 1):
        g.beam((-83.0, s * 0.1, r + 7.4), (-83.0, s * 2.2, r + 7.4), 0.12, 0)
        g.tube((-83.0, s * 2.1, r + 7.4), (-83.0, s * 2.1, r + 10.0), 0.03, 2, 6)
        g.tube((-85.0, s * 6.5, r), (-85.0, s * 6.5, r + 1.0), 0.25, 0, 10)
        g.ball((-85.0, s * 6.5, r + 1.7), 0.95, 0, 24)


# ----------------------------------------------------------------------------- inside the bridge


def mat_radar():
    """A round radar picture in amber-green: range rings, bearing line, coast and ship echoes that light up as the
    sweep passes and fade behind it. Value node "sweep" is in turns, clockwise."""
    mat, nd, b = e2f.material("radar_screen", Roughness=0.10, **{"Base Color": rgba(0.004, 0.010, 0.008)})
    s = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    x = nd.math("SUBTRACT", nd.math("MULTIPLY", s["X"], 2.0), 1.0)
    y = nd.math("SUBTRACT", nd.math("MULTIPLY", s["Y"], 2.0), 1.0)
    r = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", x, x), nd.math("MULTIPLY", y, y)))
    ang = nd.math("DIVIDE", nd.math("ARCTAN2", x, y), 2 * math.pi)
    age = nd.math("FRACT", nd.math("SUBTRACT", SP.value(nd, "sweep", 0.12), ang))
    trail = nd.math("POWER", nd.math("SUBTRACT", 1.0, age), 5.0)
    beam = nd.math("LESS_THAN", age, 0.006)
    line = lambda v, w: nd.math("LESS_THAN", nd.math("ABSOLUTE", v), w)
    rings = 0.0
    for q in (0.24, 0.48, 0.72, 0.94):
        rings = nd.math("MAXIMUM", line(nd.math("SUBTRACT", r, q), 0.005), rings)
    head = nd.math("MULTIPLY", line(x, 0.004), nd.math("GREATER_THAN", y, 0.0))
    tick = nd.math("MULTIPLY", nd.math("GREATER_THAN", r, 0.90), nd.math("LESS_THAN", nd.math("FRACT", nd.math("ADD", nd.math("MULTIPLY", ang, 36.0), 0.03)), 0.06))
    uv = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(x, uv.inputs[0])
    nd.l.new(y, uv.inputs[1])
    side = nd.math("ADD", nd.math("MULTIPLY", x, 0.9), nd.math("MULTIPLY", y, 0.35))
    coast = nd.math("ADD", side, nd.math("MULTIPLY", nd.noise(2.4, 6.0, 0.65, uv.outputs[0]), 0.9))
    echo = nd.math("MULTIPLY", smooth(nd, coast, 1.02, 1.10), smooth(nd, nd.noise(9.0, 4.0, 0.7, uv.outputs[0]), 0.40, 0.55))
    for ex, ey in ((-0.42, 0.50), (-0.15, -0.60), (0.10, 0.36), (-0.66, -0.12)):
        d = nd.math("ADD", nd.math("ABSOLUTE", nd.math("SUBTRACT", x, ex)), nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", y, ey)), 1.6))
        echo = nd.math("MAXIMUM", echo, nd.math("LESS_THAN", d, 0.034))
    glow = nd.math("ADD", nd.math("MULTIPLY", trail, 0.16), nd.math("MULTIPLY", beam, 1.6))
    glow = nd.math("ADD", glow, nd.math("MULTIPLY", echo, nd.math("ADD", 0.35, nd.math("MULTIPLY", trail, 2.2))))
    glow = nd.math("ADD", glow, nd.math("MULTIPLY", nd.math("MAXIMUM", nd.math("MAXIMUM", rings, head), tick), 0.42))
    glow = nd.math("ADD", glow, 0.030)
    inside = nd.math("LESS_THAN", r, 0.97)
    nd.set(b, "Emission Color", rgba(0.10, 0.95, 0.42))
    nd.set(b, "Emission Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", glow, inside), SP.value(nd, "power", 2.6)))
    mat.cycles.emission_sampling = "NONE"
    return mat


def mat_chart():
    """A paper sea chart (no words): pale sea, buff land, depth contours, soundings, a grid, a compass rose, a pencil course."""
    mat, nd, b = e2f.material("sea_chart", Roughness=0.75)
    s = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    uv = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("MULTIPLY", s["X"], 1.5), uv.inputs[0])
    nd.l.new(s["Y"], uv.inputs[1])
    n = nd.noise(2.2, 8.0, 0.55, uv.outputs[0])
    f = nd.math("ADD", nd.math("MULTIPLY", s["X"], 0.55), nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 1.1))
    c = nd.mix(smooth(nd, f, 0.16, 0.17), rgba(0.62, 0.50, 0.26), rgba(0.36, 0.55, 0.64))
    c = nd.mix(smooth(nd, f, 0.25, 0.255), c, rgba(0.52, 0.66, 0.70))
    c = nd.mix(smooth(nd, f, 0.36, 0.365), c, rgba(0.72, 0.73, 0.68))
    ln = lambda v, w: nd.math("LESS_THAN", nd.math("ABSOLUTE", v), w)
    con = ln(nd.math("SUBTRACT", f, 0.165), 0.0035)
    for q in (0.253, 0.363, 0.46, 0.56):
        con = nd.math("MAXIMUM", con, ln(nd.math("SUBTRACT", f, q), 0.0016))
    grid = nd.math("MAXIMUM", nd.math("LESS_THAN", nd.math("FRACT", nd.math("MULTIPLY", s["X"], 6.0)), 0.012), nd.math("LESS_THAN", nd.math("FRACT", nd.math("MULTIPLY", s["Y"], 4.0)), 0.012))
    vo = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 26.0})
    nd.l.new(uv.outputs[0], vo.inputs["Vector"])
    dots = nd.math("MULTIPLY", nd.math("LESS_THAN", vo.outputs["Distance"], 0.13), nd.math("GREATER_THAN", f, 0.19))
    dx = nd.math("MULTIPLY", nd.math("SUBTRACT", s["X"], 0.70), 1.5)
    dy = nd.math("SUBTRACT", s["Y"], 0.68)
    r = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", dx, dx), nd.math("MULTIPLY", dy, dy)))
    an = nd.math("FRACT", nd.math("MULTIPLY", nd.math("ADD", nd.math("DIVIDE", nd.math("ARCTAN2", dx, dy), 2 * math.pi), 1.0), 36.0))
    rose = nd.math("MAXIMUM", ln(nd.math("SUBTRACT", r, 0.17), 0.0018), nd.math("MULTIPLY", nd.math("LESS_THAN", an, 0.14), nd.math("MULTIPLY", nd.math("GREATER_THAN", r, 0.145), nd.math("LESS_THAN", r, 0.17))))
    rose = nd.math("MAXIMUM", rose, nd.math("MULTIPLY", nd.math("LESS_THAN", r, 0.14), nd.math("MAXIMUM", ln(dx, 0.0015), ln(dy, 0.0015))))
    ink = nd.math("MAXIMUM", nd.math("MAXIMUM", con, nd.math("MULTIPLY", grid, 0.55)), nd.math("MULTIPLY", dots, 0.6))
    c = nd.mix(nd.math("MULTIPLY", ink, 0.75), c, rgba(0.10, 0.12, 0.14))
    c = nd.mix(rose, c, rgba(0.36, 0.06, 0.20))
    course = ln(nd.math("SUBTRACT", s["Y"], nd.math("ADD", 0.12, nd.math("MULTIPLY", s["X"], 0.62))), 0.0035)
    course = nd.math("MULTIPLY", course, nd.math("GREATER_THAN", s["X"], 0.36))
    c = nd.mix(course, c, gray(0.03))
    edge = nd.math("MAXIMUM", nd.math("GREATER_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", s["X"], 0.5)), 0.480), nd.math("GREATER_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", s["Y"], 0.5)), 0.470))
    c = nd.mix(edge, c, rgba(0.74, 0.72, 0.65))
    nd.set(b, "Base Color", c)
    nd.set(b, "Normal", nd.bump(nd.noise(3.0, 3.0, 0.5, uv.outputs[0]), strength=0.15, distance=0.02))
    return mat


def _uv_quad(name, col, w, h, mat, n=1, warp=None):
    vs = [(w * (i / n - 0.5), h * (j / n - 0.5), warp(i / n, j / n) if warp else 0.0) for j in range(n + 1) for i in range(n + 1)]
    fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        x, y, _ = vs[lp.vertex_index]
        uv.data[lp.index].uv = (x / w + 0.5, y / h + 0.5)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return e2f.link(bpy.data.objects.new(name, me), col)


def _uv_disc(name, col, r, mat, n=72):
    vs = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0.0) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [tuple(range(n))])
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        x, y, _ = vs[lp.vertex_index]
        uv.data[lp.index].uv = (x / (2 * r) + 0.5, y / (2 * r) + 0.5)
    me.materials.append(mat)
    return e2f.link(bpy.data.objects.new(name, me), col)


def bridge_inside(col, root):
    """Consoles with the radar, the steering compass, the chart table. Local ship coordinates; the bow is +X."""
    z = SHIP["bridge_z"] + 0.04
    gm = painted("console_gray", (0.17, 0.19, 0.19), 0.12, 0.45, 0.0)
    wood, nd, b = e2f.material("table_wood", Roughness=0.35)
    co = e2f.object_coords(nd)
    nd.set(b, "Base Color", nd.mix(nd.noise(3.0, 6.0, 0.6, P._map(nd, co, (14.0, 1.0, 1.0))), rgba(0.16, 0.070, 0.028), rgba(0.33, 0.165, 0.070)))
    brass = e2f.mat_plain("brass", (0.62, 0.40, 0.13), 0.26, 1.0)
    card = e2f.mat_plain("card_white", (0.70, 0.69, 0.63), 0.5)
    ink = e2f.mat_plain("card_ink", (0.02, 0.02, 0.022), 0.6)
    soft = e2f.mat_plain("button_glow", (0.95, 0.62, 0.25), 0.4, 0.0, 0.7)
    soft.cycles.emission_sampling = "NONE"
    g = P.Geo()                                                   # 0 console, 1 dark, 2 wood, 3 brass, 4 glow, 5 rubber
    # front consoles under the windows
    for y0, y1 in ((-8.5, -3.4), (3.6, 8.5)):
        Y.slab(g, [(-78.0, y0, z), (-79.3, y0, z), (-79.3, y0, z + 0.85), (-78.6, y0, z + 1.12), (-78.0, y0, z + 1.12)], (0, y1 - y0, 0), 0)
        for i in range(9):
            y = y0 + 0.4 + (y1 - y0 - 0.8) * i / 8
            g.box((-78.97, y, z + 1.0), (0.10, 0.10, 0.03), 4 if i % 3 == 0 else 1)
    # the radar: a big round screen on a pedestal, tilted toward the aft windows
    ry, rx = -0.6, -80.2
    g.box((rx, ry, z + 0.45), (0.9, 1.0, 0.9), 0)
    c, n = Vector((rx - 0.02, ry, z + 1.37)), Vector((-0.80, 0, 0.60)).normalized()
    Y.rev(g, c - n * 0.42, n, [(0, 0.42), (0.10, 0.56), (0.42, 0.60), (0.47, 0.60), (0.48, 0.52)], 48, 0)
    Y.rev(g, c + n * 0.045, n, [(0, 0.535), (0.03, 0.53), (0.035, 0.495)], 48, 1, caps=False)
    for i in range(5):
        g.box((rx - 0.47, ry - 0.36 + 0.18 * i, z + 0.80), (0.05, 0.09, 0.09), 4 if i in (0, 3) else 1)
    # the compass: a wooden binnacle with a brass bowl, card facing aft and up
    kx, ky = -81.6, 1.25
    Y.rev(g, (kx, ky, z), (0, 0, 1), [(0, 0.34), (0.08, 0.34), (0.12, 0.25), (0.86, 0.22), (0.95, 0.30)], 28, 2)
    cn = Vector((-0.62, 0, 0.78)).normalized()
    cc = Vector((kx, ky, z + 1.17))
    Y.rev(g, cc - cn * 0.24, cn, [(0, 0.12), (0.06, 0.25), (0.20, 0.33), (0.29, 0.345), (0.295, 0.300), (0.262, 0.295)], 40, 3, caps=False)
    for s in (-1, 1):
        g.ball((kx + 0.05, ky + s * 0.43, z + 1.06), 0.10, 5, 18)
        g.beam((kx, ky + s * 0.20, z + 0.92), (kx + 0.05, ky + s * 0.43, z + 1.0), 0.05, 3)
    # the chart table by the aft windows
    tx, ty = -84.1, -0.35
    g.box((tx, ty, z + 0.90), (1.35, 2.3, 0.07), 2)
    g.box((tx, ty, z + 0.62), (1.15, 2.1, 0.46), 2)
    for i in range(3):
        g.box((tx - 0.585, ty, z + 0.76 - 0.14 * i), (0.012, 1.9, 0.11), 2)
        for s in (-1, 1):
            g.box((tx - 0.60, ty + s * 0.5, z + 0.76 - 0.14 * i), (0.02, 0.14, 0.02), 3)
    for sy in (-1, 1):
        g.box((tx, ty + sy * 0.95, z + 0.2), (1.0, 0.10, 0.42), 2)
    # an empty helmsman's chair, right of the radar
    hx, hy = -81.3, -3.1
    g.tube((hx, hy, z), (hx, hy, z + 0.62), 0.07, 1, 12)
    g.tube((hx, hy, z), (hx, hy, z + 0.05), 0.32, 1, 24)
    g.box((hx, hy, z + 0.70), (0.52, 0.54, 0.13), 5)
    g.box((hx - 0.27, hy, z + 1.12), (0.11, 0.50, 0.74), 5)
    g.finish("bridge_inside", col, [gm, M("dark"), wood, brass, soft, M("rubber")], smooth=True, angle=35, parent=root)
    # overhead: a lamp strip and ceiling
    ce = P.Geo()
    ce.box((-82.3, 0, z + 3.04), (9.0, 21.6, 0.06), 0)
    ce.finish("bridge_ceiling", col, [e2f.mat_plain("ceiling", (0.42, 0.42, 0.40), 0.8)], parent=root)
    rm = mat_radar()
    scr = _uv_disc("radar_face", col, 0.505, rm)
    scr.parent = root
    scr.location = c + n * 0.070
    q = n.to_track_quat("Z", "Y")
    scr.rotation_euler = q.to_euler()
    # the compass card
    k = P.Geo()
    Y.rev(k, (0, 0, 0), (0, 0, 1), [(0, 0.285), (0.006, 0.285)], 48, 0)
    for i in range(72):
        a = 2 * math.pi * i / 72
        r0 = 0.225 if i % 6 == 0 else 0.25
        d = Vector((math.sin(a), math.cos(a), 0))
        k.beam(d * r0 + Vector((0, 0, 0.007)), d * 0.275 + Vector((0, 0, 0.007)), 0.006 if i % 6 == 0 else 0.003, 1, h=0.002)
    for i in range(8):
        a = math.pi / 4 * i
        L, w = (0.15, 0.026) if i % 2 == 0 else (0.105, 0.018)
        d, e = Vector((math.sin(a), math.cos(a), 0)), Vector((math.cos(a), -math.sin(a), 0))
        o = Vector((0, 0, 0.0085))
        k.add([tuple(o), tuple(o + d * 0.03 + e * w), tuple(o + d * L)], [(0, 1, 2)], 1)
        k.add([tuple(o), tuple(o + d * 0.03 - e * w), tuple(o + d * L)], [(0, 1, 2)], 2)
    cp = e2f.empty("compass_card", cc + cn * 0.030, col)
    cp.parent = root
    cp.rotation_mode = "XYZ"
    tilt = e2f.empty("compass_turn", (0, 0, 0), col)
    cp.rotation_euler = cn.to_track_quat("Z", "Y").to_euler()
    tilt.parent = cp
    k.finish("compass_face", col, [card, ink, e2f.mat_plain("card_red", (0.42, 0.05, 0.03), 0.6)], parent=tilt, recalc=False)
    for ch, a in (("N", 0), ("E", 90), ("S", 180), ("W", 270)):
        t = e2f.text(f"card_{ch}", ch, 0.062, (0, 0, 0), 0, col, ink, extrude=0.0008)
        t.data.bevel_depth = 0
        t.data.align_y = "CENTER"
        t.parent = tilt
        r = math.radians(a)
        t.location = (0.188 * math.sin(r), 0.188 * math.cos(r), 0.009)
        t.rotation_euler = (0, 0, -r)
    # the chart, its corners curling, with brass dividers and a pencil
    wv = lambda u, v: 0.004 + 0.030 * max(0.0, (u + v) - 1.72) ** 1.2 + 0.035 * max(0.0, (1 - u) + v - 1.78)
    ch = _uv_quad("chart", col, 1.62, 1.08, mat_chart(), 24, wv)
    ch.parent = root
    ch.location = (tx - 0.02, ty, z + 0.937)
    ch.rotation_euler = (0, 0, math.radians(-90))
    d = P.Geo()
    top = Vector((0.0, 0.0, 0.225))
    for s in (-1, 1):
        ft = Vector((0.0, s * 0.105, 0.006))
        m = top.lerp(ft, 0.55)
        d.tube(top + Vector((0, s * 0.012, 0)), m, 0.0085, 0, 10, r2=0.007)
        d.tube(m, ft, 0.0055, 1, 8, r2=0.0012)
    d.tube(top - Vector((0.013, 0, 0)), top + Vector((0.013, 0, 0)), 0.019, 0, 18)
    d.tube(top, top + Vector((0, 0, 0.035)), 0.007, 0, 10)
    dv = d.finish("dividers", col, [brass, M("steel")], smooth=True, parent=root)
    dv.scale = (1.45, 1.45, 1.45)
    dv.location = (tx + 0.10, ty - 0.18, z + 0.942)
    dv.rotation_euler = (0, 0, math.radians(28))
    pn = P.Geo()
    pn.tube((0, 0, 0.012), (0.19, 0, 0.012), 0.006, 0, 6)
    pn.tube((0.19, 0, 0.012), (0.215, 0, 0.008), 0.006, 1, 6, r2=0.001)
    pe = pn.finish("pencil", col, [e2f.mat_plain("pencil_paint", (0.45, 0.24, 0.02), 0.4), card], parent=root)
    pe.location = (tx - 0.25, ty + 0.30, z + 0.945)
    pe.rotation_euler = (0, 0, math.radians(-50))
    return {"radar_mat": rm, "compass": tilt, "dividers": dv}


# ----------------------------------------------------------------------------- the clipboard


def clipboard(col, w=0.23, h=0.32):
    """A clipboard with a hand-ticked list (boxes and strokes, no words), leaning back on an orange gear box. Origin on the
    surface it stands on; it faces -Y (turn the root to aim it)."""
    root = e2f.empty("clipboard", (0, 0, 0), col)
    board = e2f.mat_plain("hardboard", (0.17, 0.085, 0.040), 0.55)
    paper = e2f.mat_plain("form_paper", (0.66, 0.65, 0.60), 0.8)
    ink, pen = e2f.mat_plain("form_ink", (0.05, 0.055, 0.06), 0.7), e2f.mat_plain("pen_ink", (0.012, 0.035, 0.19), 0.6)
    g = P.Geo()
    g.box((0, 0, h / 2), (w, 0.004, h), 0)
    g.box((0, -0.0032, h / 2 - 0.012), (w * 0.93, 0.0016, h * 0.90), 1)
    y = -0.0043
    g.box((-0.045, y, h - 0.056), (0.09, 0.0004, 0.006), 2)
    for i in range(9):
        z = h - 0.082 - i * 0.0225
        for a, b in (((-0.090, z - 0.0055), (-0.079, z - 0.0055)), ((-0.079, z - 0.0055), (-0.079, z + 0.0055)), ((-0.079, z + 0.0055), (-0.090, z + 0.0055)), ((-0.090, z + 0.0055), (-0.090, z - 0.0055))):
            g.beam((a[0], y, a[1]), (b[0], y, b[1]), 0.0011, 2, h=0.0004)
        g.box((0.015, y, z - 0.007), (0.155, 0.0004, 0.0009), 2)
        if i < 6:
            x = -0.066
            rng = random.Random(i)
            while x < -0.066 + (0.09 + 0.055 * rng.random()):          # pen strokes, like quick handwriting
                dx = rng.uniform(0.003, 0.006)
                g.beam((x, y, z - 0.004 + rng.uniform(0, 0.002)), (x + dx, y, z + rng.uniform(0.0005, 0.0055)), 0.0019, 3, h=0.0004)
                g.beam((x + dx, y, z + 0.003), (x + dx * 1.6, y, z - 0.004), 0.0017, 3, h=0.0004)
                x += dx * 1.6 + (0.006 if rng.random() < 0.18 else 0.0)
            g.beam((-0.0915, y - 0.0003, z), (-0.086, y - 0.0003, z - 0.0065), 0.0034, 3, h=0.0004)
            g.beam((-0.086, y - 0.0003, z - 0.0065), (-0.074, y - 0.0003, z + 0.0115), 0.0034, 3, h=0.0004)
    g.box((0, -0.007, h - 0.016), (0.115, 0.011, 0.020), 4)
    g.tube((-0.050, -0.014, h - 0.008), (0.050, -0.014, h - 0.008), 0.005, 4, 12)
    g.box((0, -0.010, h + 0.004), (0.045, 0.004, 0.022), 4)
    b = g.finish("clipboard_board", col, [board, paper, ink, pen, M("steel")], parent=root)
    b.rotation_euler = (math.radians(-33), 0, 0)
    b.location = (0, -0.055, 0.004)
    k = P.Geo()
    k.box((0, 0.16, 0.085), (0.34, 0.16, 0.17), 0)
    k.box((0, 0.16, 0.180), (0.355, 0.175, 0.022), 0)
    k.beam((-0.09, 0.16, 0.225), (0.09, 0.16, 0.225), 0.022, 1)
    for s in (-1, 1):
        k.beam((s * 0.09, 0.16, 0.19), (s * 0.09, 0.16, 0.236), 0.02, 1)
        k.box((s * 0.10, 0.075, 0.165), (0.03, 0.01, 0.045), 2)
    kk = k.finish("gear_box", col, [M("orange"), M("dark"), M("steel")], parent=root)
    m = kk.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments = 0.006, 2
    return root
