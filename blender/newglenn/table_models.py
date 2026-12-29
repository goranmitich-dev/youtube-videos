"""New Glenn (video 18), set TABLE: the scale models, dioramas and small props that stand on the model table (a
light oak table in the same bright modern room as the DESK set).

Every model is a function that builds under a root empty (so a sequence can place, move or hide it) and returns
a dict with that root and the parts a shot may want to animate. Sizes are real: meters, tabletop scale.
All designs are our own and generic. Text is real geometry (thin extruded letters) on brass plates or paper tags.

The room, the lights, the states and the stills are in table.py, which imports everything from here.
The look is the DESK set's: light oak, white and light gray, slim black steel, daylight. The models keep their own
colors (flight tags, pins and strings, brass plates and markers, the sea and the land, the dusk backdrop); the
stands, frames, the lamp, the turntable and the cutting mat are light neutrals or matte black, never dark wood or green.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import desk_props as dp  # noqa: E402  (only its wood and plaster shaders: the same oak, wall and floor as the DESK set)
from pad import bars, build_rocket, lattice, spot, vlathe  # noqa: E402

ROCKET_H = 98.0   # the rocket in pad.py, meters
ROCKET_R = 3.5
rad = math.radians
_cache = {}


# ----------------------------------------------------------------------------- small helpers


def P(o, parent):
    if parent is not None:
        o.parent = parent
    return o


def root_at(name, loc, yaw, col, parent=None):
    r = e2f.empty(name, tuple(loc), col)
    r.rotation_euler = (0, 0, rad(yaw))
    r.empty_display_size = 0.02
    return P(r, parent)


def cyl(name, r, z0, z1, col, mat, loc=(0, 0, 0), seg=32, parent=None, r1=None):
    """A vertical cylinder (or cone, with r1 the top radius)."""
    return vlathe(name, [(z0, 0.0), (z0, r), (z1, r if r1 is None else r1), (z1, 0.0)], seg, col, [mat], loc=loc, parent=parent)


def tube(name, r_in, r_out, z0, z1, col, mat, loc=(0, 0, 0), seg=48, parent=None):
    return vlathe(name, [(z0, r_in), (z0, r_out), (z1, r_out), (z1, r_in)], seg, col, [mat], loc=loc, parent=parent)


def rod(name, a, b, r, col, mat, parent=None, seg=12):
    """A round bar from a to b."""
    a, b = Vector(a), Vector(b)
    length = (b - a).length
    o = e2f.lathe(name, [(0, 0), (0, r), (length, r), (length, 0)], seg, col, [mat])
    o.location = a
    o.rotation_euler = (b - a).to_track_quat("X", "Z").to_euler()
    return P(o, parent)


def ball(name, r, loc, col, mat, seg=24, parent=None, squash=1.0):
    n = max(6, seg // 2)
    prof = [(-r * math.cos(math.pi * i / n) * squash, r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    prof[0], prof[-1] = (prof[0][0], 0.0), (prof[-1][0], 0.0)
    o = e2f.lathe(name, prof, seg, col, [mat])
    o.location = loc
    return P(o, parent)


def wire(name, pts, r, col, mat, parent=None, smooth=True):
    """A round wire or string through the points (a smooth curve, or straight runs)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 2
    cu.resolution_u = 10
    sp = cu.splines.new("NURBS" if smooth and len(pts) > 2 else "POLY")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    if sp.type == "NURBS":
        sp.order_u = min(3, len(pts))
        sp.use_endpoint_u = True
    cu.materials.append(mat)
    return P(e2f.link(bpy.data.objects.new(name, cu), col), parent)


def string(name, a, b, col, mat, sag=0.02, r=0.0007, parent=None):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2 - Vector((0, 0, sag))
    return wire(name, [a, a.lerp(mid, 0.5) - Vector((0, 0, sag * 0.25)), mid, b.lerp(mid, 0.5) - Vector((0, 0, sag * 0.25)), b], r, col, mat, parent)


def slab(name, pts, z0, z1, col, mat, bevel=0.0, parent=None):
    """Extrude a closed (x, y) outline from z0 up to z1."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for x, y in pts]
    b = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return P(e2f._finish(name, bm, col, 40, bevel, [mat]), parent)


def label(name, body, size, loc, col, mat, parent=None, yaw=0.0, pitch=90.0, extrude=0.0003, align="CENTER", line=1.0):
    """Thin printed or engraved letters. pitch 90 = upright facing -Y, pitch 0 = lying flat, read from -Y."""
    o = e2f.text(name, body, size, loc, yaw, col, mat, extrude=extrude, align=align, line=line)
    o.data.bevel_depth = 0.0
    o.data.align_y = "CENTER"
    o.rotation_euler = (rad(pitch), 0, rad(yaw))
    return P(o, parent)


def fit(text, w, h, k=0.62):
    """Letter size that fits the text (lines split by \\n) in a w x h field."""
    lines = text.split("\n")
    return min(0.92 * w / (k * max(len(s) for s in lines)), 0.80 * h / (len(lines) * 1.0))


def grid(name, x0, x1, y0, y1, nx, ny, zfun, col, mat, maskfun=None, parent=None):
    """A height field; maskfun(x, y, z) -> (r, g, b) is stored per point as the attribute 'mask' for the shader."""
    verts, faces = [], []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            verts.append((x, y, zfun(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    if maskfun:
        ca = me.color_attributes.new("mask", "FLOAT_COLOR", "POINT")
        flat = []
        for x, y, z in verts:
            flat.extend((*maskfun(x, y, z), 1.0))
        ca.data.foreach_set("color", flat)
    me.update()
    return P(e2f.link(bpy.data.objects.new(name, me), col), parent)


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def fbm(x, y, seed=0.0, octaves=4):
    v, amp, f = 0.0, 0.5, 1.0
    for _ in range(octaves):
        v += amp * noise.noise(Vector((x * f, y * f, seed)))
        amp *= 0.5
        f *= 2.03
    return v


# ----------------------------------------------------------------------------- materials


def mat_wood(name, dark, light, plank=0.0, grain=1.0, rough=0.5, coat=0.0, wear=0.0, along="X"):
    """Wood with the grain running along one object axis; `plank` = board width; `wear` adds stains and paint spots."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": coat, "Coat Roughness": 0.12})
    sep = nd.new("ShaderNodeSeparateXYZ")
    co = e2f.object_coords(nd)
    nd.l.new(co, sep.inputs[0])
    a, b, c = {"X": ("X", "Y", "Z"), "Y": ("Y", "X", "Z"), "Z": ("Z", "X", "Y")}[along]
    A, B, C = sep.outputs[a], sep.outputs[b], sep.outputs[c]
    shift, seam, tone = 0.0, None, None
    if plank:
        t = nd.math("DIVIDE", nd.math("ADD", B, 7.03), plank)
        fr = nd.math("FRACT", t)
        seam = nd.math("LESS_THAN", nd.math("MINIMUM", fr, nd.math("SUBTRACT", 1.0, fr)), 0.0022 / plank)
        wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
        nd.l.new(nd.math("FLOOR", t), wn.inputs["W"])
        tone = wn.outputs["Value"]
        shift = nd.math("MULTIPLY", tone, 13.0)
    comb = nd.new("ShaderNodeCombineXYZ")
    nd.set(comb, "X", nd.math("ADD", nd.math("MULTIPLY", A, 2.2 * grain), shift))
    nd.set(comb, "Y", nd.math("MULTIPLY", B, 45.0 * grain))
    nd.set(comb, "Z", nd.math("ADD", nd.math("MULTIPLY", C, 45.0 * grain), shift))
    big = nd.noise(1.0, 5.0, 0.6, comb.outputs[0])
    fine = nd.noise(9.0, 3.0, 0.6, comb.outputs[0])
    g = nd.math("ADD", nd.math("MULTIPLY", big, 0.65), nd.math("MULTIPLY", fine, 0.35))
    col = nd.ramp(g, [(0.30, e2f.rgba(*dark)), (0.50, e2f.rgba(*[(d + l) / 2 for d, l in zip(dark, light)])), (0.70, e2f.rgba(*light))])
    if tone is not None:
        col = nd.mix(nd.math("MULTIPLY", tone, 0.45), col, e2f.rgba(*dark))
    rgh = nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", big, 0.5), 0.25))
    if wear:
        stain = nd.ramp(nd.noise(2.6, 7.0, 0.65, co), [(0.52, e2f.gray(0)), (0.72, e2f.gray(1))])
        col = nd.mix(nd.math("MULTIPLY", stain, 0.6 * wear), col, e2f.rgba(dark[0] * 0.5, dark[1] * 0.5, dark[2] * 0.5))
        spots = nd.ramp(nd.noise(55.0, 2.0, 0.5, co), [(0.735, e2f.gray(0)), (0.75, e2f.gray(1))])
        area = nd.ramp(nd.noise(1.3, 3.0, 0.5, co), [(0.50, e2f.gray(0)), (0.62, e2f.gray(1))])
        spots = nd.math("MULTIPLY", spots, area)
        col = nd.mix(nd.math("MULTIPLY", spots, 0.45 * wear), col, e2f.rgba(0.16, 0.15, 0.13))
        rgh = nd.mixf(stain, rgh, 0.38)
    if seam is not None:
        col = nd.mix(seam, col, e2f.gray(0.004))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Roughness", rgh)
    h = nd.math("SUBTRACT", nd.math("MULTIPLY", fine, 0.6), seam if seam is not None else 0.0)
    nd.set(bsdf, "Normal", nd.bump(h, strength=0.18, distance=0.0012))
    return mat


def mat_enamel(name, color, rough=0.32, unit=1.0, coat=0.35, soot=0.0, top=57.6):
    """Brushed-on model paint. `unit` = meters per object unit (for parts built big and scaled down).
    `soot` darkens the lower part of a rocket stage (object X is its axis, 0..top)."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": coat, "Coat Roughness": 0.10})
    co = e2f.object_coords(nd)
    cloud = nd.noise(16.0 * unit, 5.0, 0.6, co)
    fine = nd.noise(700.0 * unit, 2.0, 0.5, co)
    base = nd.mix(nd.math("MULTIPLY", cloud, 0.28), e2f.rgba(*color), e2f.rgba(color[0] * 0.55, color[1] * 0.55, color[2] * 0.55))
    rgh = nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", cloud, 0.5), 0.16))
    if soot:
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(co, sep.inputs[0])
        comb = nd.new("ShaderNodeCombineXYZ")
        nd.set(comb, "X", nd.math("MULTIPLY", sep.outputs["X"], 0.03))
        nd.set(comb, "Y", nd.math("MULTIPLY", sep.outputs["Y"], 0.9))
        nd.set(comb, "Z", nd.math("MULTIPLY", sep.outputs["Z"], 0.9))
        streak = nd.noise(1.0, 4.0, 0.6, comb.outputs[0])
        t = nd.math("DIVIDE", sep.outputs["X"], top)
        low = nd.ramp(nd.math("ADD", t, nd.math("MULTIPLY", nd.math("SUBTRACT", streak, 0.5), 0.5)), [(0.02, e2f.gray(1)), (0.62, e2f.gray(0))])
        k = nd.math("MULTIPLY", low, soot, clamp=True)
        base = nd.mix(k, base, e2f.rgba(0.020, 0.017, 0.014))
        rgh = nd.mixf(k, rgh, 0.75)
    nd.set(bsdf, "Base Color", base)
    nd.set(bsdf, "Roughness", rgh)
    nd.set(bsdf, "Normal", nd.bump(fine, strength=0.03, distance=0.0004))
    return mat


def mat_paper(name, color, rough=0.82):
    mat, nd, bsdf = e2f.material(name, Roughness=rough)
    co = e2f.object_coords(nd)
    fib = nd.noise(900.0, 3.0, 0.6, co)
    cloud = nd.noise(25.0, 4.0, 0.6, co)
    c = nd.mix(nd.math("MULTIPLY", cloud, 0.25), e2f.rgba(*color), e2f.rgba(color[0] * 0.7, color[1] * 0.66, color[2] * 0.6))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(fib, strength=0.05, distance=0.0003))
    return mat


def mat_flock(name, stops, scale=70.0, rough=0.95, bump=0.25):
    """Scenic flock and painted plaster: mottled color from a noise ramp."""
    mat, nd, bsdf = e2f.material(name, Roughness=rough)
    co = e2f.object_coords(nd)
    n = nd.math("ADD", nd.math("MULTIPLY", nd.noise(scale, 6.0, 0.65, co), 0.7), nd.math("MULTIPLY", nd.noise(scale * 9, 3.0, 0.6, co), 0.3))
    nd.set(bsdf, "Base Color", nd.ramp(n, stops))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(scale * 14, 3.0, 0.6, co), strength=bump, distance=0.0008))
    return mat


def mat_mask_nodes(nd):
    attr = nd.new("ShaderNodeAttribute", attribute_name="mask")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(attr.outputs["Vector"], sep.inputs[0])
    return sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]


def mat_coast_land(name="coast_land"):
    """mask.r = 0 at the waterline to 1 well inland, mask.g = burn, mask.b = wet ground by the lagoon."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.95)
    co = e2f.object_coords(nd)
    r, g, b = mat_mask_nodes(nd)
    n1 = nd.noise(55.0, 6.0, 0.65, co)
    n2 = nd.noise(260.0, 4.0, 0.6, co)
    n = nd.math("ADD", nd.math("MULTIPLY", n1, 0.7), nd.math("MULTIPLY", n2, 0.3))
    scrub = nd.ramp(n, [(0.30, e2f.rgba(0.020, 0.040, 0.012)), (0.47, e2f.rgba(0.045, 0.075, 0.022)), (0.60, e2f.rgba(0.11, 0.11, 0.045)), (0.74, e2f.rgba(0.26, 0.22, 0.13))])
    sand = nd.mix(n2, e2f.rgba(0.36, 0.30, 0.20), e2f.rgba(0.50, 0.44, 0.31))
    edge = nd.math("ADD", r, nd.math("MULTIPLY", nd.math("SUBTRACT", n1, 0.5), 0.10))
    col = nd.mix(nd.ramp(edge, [(0.09, e2f.gray(0)), (0.17, e2f.gray(1))]), sand, scrub)
    col = nd.mix(nd.math("MULTIPLY", b, 0.75), col, e2f.rgba(0.018, 0.030, 0.016))
    burn = nd.math("MULTIPLY", g, nd.math("ADD", 0.55, nd.math("MULTIPLY", n1, 0.9)), clamp=True)
    burn = nd.ramp(burn, [(0.18, e2f.gray(0)), (0.55, e2f.gray(1))])
    col = nd.mix(burn, col, e2f.rgba(0.010, 0.009, 0.008))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", n2, nd.noise(900.0, 2.0, 0.5, co)), strength=0.35, distance=0.0010))
    return mat


def mat_coast_sea(name="coast_sea"):
    """Poured-resin sea: mask.r = depth of the bed below the surface (0..1 = 0..8 mm). The gloss is held down, so
    in the bright room the water stays blue and does not turn into a mirror of the light walls."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.10, **{"Coat Weight": 0.22, "Coat Roughness": 0.05, "Specular IOR Level": 0.25})
    co = e2f.object_coords(nd)
    r, g, b = mat_mask_nodes(nd)
    n = nd.noise(120.0, 4.0, 0.6, co)
    d = nd.math("ADD", r, nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 0.06))
    col = nd.ramp(d, [(0.0, e2f.rgba(0.42, 0.46, 0.40)), (0.05, e2f.rgba(0.14, 0.30, 0.28)), (0.22, e2f.rgba(0.025, 0.13, 0.17)), (0.7, e2f.rgba(0.006, 0.030, 0.065))])
    nd.set(bsdf, "Base Color", col)
    rip = nd.noise(420.0, 3.0, 0.6, co)
    nd.set(bsdf, "Normal", nd.bump(rip, strength=0.10, distance=0.0006))
    return mat


def mat_desert(name="desert"):
    """mask.r = height 0..1, mask.g = road, mask.b = scorch."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.93)
    co = e2f.object_coords(nd)
    r, g, b = mat_mask_nodes(nd)
    n1 = nd.noise(38.0, 7.0, 0.65, co)
    n2 = nd.noise(300.0, 4.0, 0.6, co)
    flat = nd.ramp(nd.math("ADD", nd.math("MULTIPLY", n1, 0.75), nd.math("MULTIPLY", n2, 0.25)),
                   [(0.30, e2f.rgba(0.13, 0.075, 0.040)), (0.50, e2f.rgba(0.21, 0.135, 0.075)), (0.72, e2f.rgba(0.30, 0.215, 0.13))])
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    strata = nd.math("SINE", nd.math("ADD", nd.math("MULTIPLY", sep.outputs["Z"], 150.0), nd.math("MULTIPLY", n1, 9.0)))
    hill = nd.mix(nd.math("MULTIPLY", nd.math("ADD", strata, 1.0), 0.5), e2f.rgba(0.115, 0.058, 0.032), e2f.rgba(0.185, 0.100, 0.054))
    col = nd.mix(nd.ramp(r, [(0.06, e2f.gray(0)), (0.30, e2f.gray(1))]), flat, hill)
    scrub = nd.ramp(nd.noise(210.0, 2.0, 0.5, co), [(0.70, e2f.gray(0)), (0.74, e2f.gray(1))])
    col = nd.mix(nd.math("MULTIPLY", scrub, 0.8), col, e2f.rgba(0.030, 0.034, 0.014))
    col = nd.mix(nd.math("MULTIPLY", g, 0.8), col, e2f.rgba(0.30, 0.23, 0.15))
    burn = nd.ramp(nd.math("MULTIPLY", b, nd.math("ADD", 0.5, n1)), [(0.15, e2f.gray(0)), (0.5, e2f.gray(1))])
    col = nd.mix(burn, col, e2f.rgba(0.010, 0.009, 0.008))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", n2, nd.math("MULTIPLY", n1, 0.5)), strength=0.45, distance=0.0015))
    return mat


def mat_regolith(name="regolith"):
    mat, nd, bsdf = e2f.material(name, Roughness=0.96)
    co = e2f.object_coords(nd)
    n1 = nd.noise(30.0, 7.0, 0.65, co)
    n2 = nd.noise(400.0, 4.0, 0.6, co)
    vor = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 22.0})
    nd.l.new(co, vor.inputs["Vector"])
    crater = nd.ramp(vor.outputs["Distance"], [(0.0, e2f.gray(0.0)), (0.10, e2f.gray(0.0)), (0.19, e2f.gray(1.0)), (0.26, e2f.gray(0.6))])
    nd.set(bsdf, "Base Color", nd.ramp(nd.math("ADD", nd.math("MULTIPLY", n1, 0.7), nd.math("MULTIPLY", n2, 0.3)), [(0.3, e2f.gray(0.045)), (0.5, e2f.gray(0.085)), (0.72, e2f.gray(0.15))]))
    h = nd.math("ADD", nd.math("MULTIPLY", crater, 1.0), nd.math("ADD", nd.math("MULTIPLY", n1, 0.6), nd.math("MULTIPLY", n2, 0.15)))
    nd.set(bsdf, "Normal", nd.bump(h, strength=0.6, distance=0.004))
    return mat


def mat_foil(name="foil"):
    """Crinkled gold blanket."""
    mat, nd, bsdf = e2f.material(name, Metallic=1.0, **{"Base Color": e2f.rgba(0.74, 0.50, 0.17)})
    co = e2f.object_coords(nd)
    vor = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 160.0})
    nd.l.new(co, vor.inputs["Vector"])
    n = nd.noise(60.0, 5.0, 0.7, co)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.20, nd.math("MULTIPLY", n, 0.18)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", vor.outputs["Distance"], nd.math("MULTIPLY", n, 0.8)), strength=0.55, distance=0.0025))
    return mat


def mat_solar(name="solar", cell=0.012):
    mat, nd, bsdf = e2f.material(name, Roughness=0.16, **{"Coat Weight": 0.8, "Coat Roughness": 0.05})
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])

    def line(axis):
        fr = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", sep.outputs[axis], 3.0), cell))
        return nd.math("LESS_THAN", fr, 0.08)

    g = nd.math("MAXIMUM", line("Y"), line("Z"))
    nd.set(bsdf, "Base Color", nd.mix(g, e2f.rgba(0.010, 0.018, 0.070), e2f.rgba(0.20, 0.22, 0.26)))
    return mat


CUTTING_MAT = (0.36, 0.40, 0.44)        # pale blue-gray
CUTTING_MAT_LINE = (0.60, 0.63, 0.66)   # its printed grid, lighter


def mat_cutting_mat(name="cutting_mat"):
    """A pale blue-gray cutting mat with a fine grid (1 cm lines, heavier every 5 cm)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.55)
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])

    def line(axis, step, w):
        fr = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", sep.outputs[axis], 5.0), step))
        return nd.math("LESS_THAN", nd.math("MINIMUM", fr, nd.math("SUBTRACT", 1.0, fr)), w / step)

    thin = nd.math("MAXIMUM", line("X", 0.01, 0.00025), line("Y", 0.01, 0.00025))
    thick = nd.math("MAXIMUM", line("X", 0.05, 0.0005), line("Y", 0.05, 0.0005))
    n = nd.noise(9.0, 6.0, 0.6, co)
    base = nd.mix(nd.math("MULTIPLY", n, 0.35), e2f.rgba(*CUTTING_MAT), e2f.rgba(CUTTING_MAT[0] * 0.90, CUTTING_MAT[1] * 0.90, CUTTING_MAT[2] * 0.91))
    base = nd.mix(nd.math("MULTIPLY", thin, 0.45), base, e2f.rgba(*CUTTING_MAT_LINE))
    base = nd.mix(nd.math("MULTIPLY", thick, 0.80), base, e2f.rgba(*CUTTING_MAT_LINE))
    nd.set(bsdf, "Base Color", base)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.55, nd.math("MULTIPLY", n, 0.15)))
    return mat


def mat_gradient_emit(name, stops, height, strength=1.0):
    """A painted, softly glowing backdrop: color by height (object Z, centered)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    cloud = nd.noise(3.0, 5.0, 0.6, co)
    t = nd.math("ADD", nd.math("ADD", nd.math("DIVIDE", sep.outputs["Z"], height), 0.5), nd.math("MULTIPLY", nd.math("SUBTRACT", cloud, 0.5), 0.10))
    em = nd.new("ShaderNodeEmission", inputs={"Color": nd.ramp(t, stops), "Strength": strength})
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    return mat, em.inputs["Strength"]


def mat_ring(name, base, rough, ctrl, bump=0.0, emit=(1.0, 0.60, 0.24), width=0.10, gain=1.0):
    """A surface with a ring of light on it: the ring is the unit circle of the empty `ctrl`, so scaling that
    empty spreads the ring. Returns (material, glow strength socket)."""
    mat, nd, bsdf = e2f.material(name, Roughness=rough)
    tc = nd.new("ShaderNodeTexCoord")
    tc.object = ctrl
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["Object"], sep.inputs[0])
    d = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep.outputs["X"], 2.0), nd.math("POWER", sep.outputs["Y"], 2.0)))
    t = nd.math("DIVIDE", nd.math("SUBTRACT", d, 1.0), width)
    ring = nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MULTIPLY", t, t), -1.0))
    inside = nd.math("MULTIPLY", nd.ramp(d, [(0.0, e2f.gray(1)), (1.0, e2f.gray(0))]), 0.16)
    ring = nd.math("MULTIPLY", ring, gain)
    glow = nd.new("ShaderNodeValue")
    glow.name = glow.label = "glow"
    glow.outputs[0].default_value = 1.0
    co = e2f.object_coords(nd)
    n = nd.noise(40.0, 6.0, 0.65, co)
    c = nd.mix(nd.math("MULTIPLY", n, 0.5), e2f.rgba(*base), e2f.rgba(base[0] * 0.45, base[1] * 0.45, base[2] * 0.45))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Emission Color", e2f.rgba(*emit))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("ADD", ring, inside), glow.outputs[0]))
    if bump:
        nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", n, nd.math("MULTIPLY", nd.noise(300.0, 3.0, 0.6, co), 0.4)), strength=bump, distance=0.002))
    return mat, glow.outputs[0]


OAK = ((0.56, 0.42, 0.27), (0.42, 0.30, 0.18))   # light oak (light, dark), as the desk in desk.py
WALL = (0.46, 0.46, 0.445)                        # as the DESK set's wall: a touch darker than the white models (0.60)
FLOOR = (0.40, 0.40, 0.385)


def mats():
    """The shared materials, made on first use."""
    m = _cache.get("M")
    if m is not None:
        try:
            m["ink"].name
            return m
        except ReferenceError:
            pass
    m = {}
    # The room's own surfaces are the DESK set's (desk.build_desk): the same oak, and light neutrals in place of the
    # old dark woods and greens. The keys keep their old names, because the chapter builds ask for them by name:
    # "table" = the oak top, "walnut" = stands and plinths (a mid gray lacquer), "frame" = the frames around the
    # dioramas (white), "iron" = turned bases (satin light gray), "felt" = the turntable's top (light gray),
    # "lamp_paint" = the lamp (matte black).
    m["table"] = dp.mat_wood("table_oak", OAK[0], OAK[1], scale=1.0, coat=0.0, rough=0.55)
    m["walnut"] = mat_enamel("stand_gray", (0.25, 0.26, 0.275), rough=0.50, coat=0.10)
    m["beech"] = mat_wood("beech", (0.27, 0.185, 0.105), (0.44, 0.32, 0.195), rough=0.45, coat=0.2, grain=2.0)     # lightened: a pale tray, not brown
    m["pine"] = mat_wood("pine", (0.19, 0.12, 0.060), (0.34, 0.245, 0.135), rough=0.72, grain=1.4)
    m["pine_z"] = mat_wood("pine_z", (0.19, 0.12, 0.060), (0.34, 0.245, 0.135), rough=0.72, grain=1.4, along="Z")
    m["frame"] = e2f.mat_plain("frame_white", (0.60, 0.60, 0.585), rough=0.5)
    m["brass"] = e2f.mat_metal("brass", (0.66, 0.46, 0.19), rough=0.27, aniso=0.0)
    m["brass_plate"] = e2f.mat_metal("brass_plate", (0.62, 0.44, 0.19), rough=0.36, aniso=0.0)
    m["steel"] = e2f.mat_metal("steel_t", (0.36, 0.36, 0.37), rough=0.34, aniso=0.0)
    m["dark_steel"] = e2f.mat_metal("dark_steel_t", (0.10, 0.10, 0.11), rough=0.45, aniso=0.0)
    m["copper"] = e2f.mat_metal("copper", (0.60, 0.33, 0.20), rough=0.30, aniso=0.0)
    m["iron"] = mat_enamel("satin_gray", (0.40, 0.41, 0.42), rough=0.42, coat=0.15)
    m["ink"] = e2f.mat_plain("ink", (0.010, 0.009, 0.008), rough=0.55)
    m["red_ink"] = e2f.mat_plain("red_ink", (0.30, 0.012, 0.010), rough=0.55)
    m["paper"] = mat_paper("paper_manila", (0.56, 0.45, 0.27))
    m["white_paper"] = mat_paper("paper_white", (0.62, 0.60, 0.54))
    m["green"] = mat_paper("paper_green", (0.10, 0.31, 0.09))      # the flight tags: a little deeper than in the dark
    m["amber"] = mat_paper("paper_amber", (0.62, 0.28, 0.022))     # room, so daylight does not wash them out
    m["card"] = mat_paper("cardboard", (0.24, 0.17, 0.10), rough=0.9)
    m["string"] = e2f.mat_plain("string", (0.34, 0.27, 0.17), rough=0.9)
    m["red_string"] = e2f.mat_plain("red_string", (0.42, 0.012, 0.012), rough=0.75)
    m["pin_red"] = e2f.mat_plain("pin_red", (0.50, 0.010, 0.012), rough=0.12, **{"Coat Weight": 1.0})
    m["white"] = mat_enamel("enamel_white", (0.60, 0.59, 0.56), rough=0.30)
    m["dark"] = mat_enamel("enamel_dark", (0.030, 0.032, 0.036), rough=0.38)
    m["gray"] = mat_enamel("enamel_gray", (0.20, 0.21, 0.22), rough=0.45, coat=0.1)
    m["navy"] = mat_enamel("enamel_navy", (0.016, 0.028, 0.060), rough=0.35)
    m["oxide"] = mat_enamel("enamel_oxide", (0.21, 0.045, 0.028), rough=0.5, coat=0.1)
    m["deck"] = mat_enamel("enamel_deck", (0.10, 0.105, 0.11), rough=0.6, coat=0.0)
    m["lamp_paint"] = e2f.mat_plain("lamp_black", (0.014, 0.014, 0.015), rough=0.62)
    m["shade_in"] = e2f.mat_plain("shade_inside", (0.62, 0.60, 0.55), rough=0.5)
    m["concrete"] = mat_flock("model_concrete", [(0.3, e2f.gray(0.13)), (0.5, e2f.gray(0.19)), (0.7, e2f.gray(0.25))], scale=90.0, rough=0.85, bump=0.04)
    m["concrete_new"] = mat_flock("model_concrete_new", [(0.3, e2f.gray(0.26)), (0.5, e2f.gray(0.33)), (0.7, e2f.gray(0.40))], scale=90.0, rough=0.85, bump=0.1)
    m["road"] = e2f.mat_plain("model_road", (0.25, 0.24, 0.22), rough=0.85)
    m["soot"] = mat_flock("soot", [(0.3, e2f.rgba(0.006, 0.006, 0.006)), (0.55, e2f.rgba(0.016, 0.014, 0.012)), (0.75, e2f.rgba(0.045, 0.030, 0.020))], scale=120.0, rough=0.95, bump=0.3)
    m["stand_steel"] = mat_enamel("stand_steel", (0.085, 0.115, 0.135), rough=0.5, coat=0.05)
    m["foil"] = mat_foil()
    m["solar"] = mat_solar()
    m["alu"] = e2f.mat_metal("alu", (0.52, 0.53, 0.54), rough=0.42, aniso=0.0)
    m["regolith"] = mat_regolith()
    m["glass"] = e2f.mat_glass("glass_clear", tint=(0.93, 0.97, 0.96), ior=1.5)
    m["ivory"] = e2f.mat_plain("ivory", (0.56, 0.50, 0.38), rough=0.30, **{"Coat Weight": 0.5, "Coat Roughness": 0.1})
    m["money"] = mat_paper("money_paper", (0.36, 0.42, 0.33))
    m["band"] = mat_paper("band_paper", (0.60, 0.56, 0.46))
    m["band_stripe"] = mat_paper("band_stripe", (0.50, 0.30, 0.06))
    m["felt"] = mat_flock("felt", [(0.3, e2f.rgba(0.36, 0.37, 0.38)), (0.7, e2f.rgba(0.44, 0.45, 0.46))], scale=300.0, rough=1.0, bump=0.1)
    # the room and the tidy things in it (table.py)
    m["wall"] = dp.mat_mottled("wall", WALL, rough=0.88, scale=160.0, contrast=0.035, bump=0.04)
    m["floor"] = dp.mat_mottled("floor", FLOOR, rough=0.55, scale=14.0, contrast=0.10, bump=0.02)
    m["oak"] = m["table"]
    m["white_coat"] = e2f.mat_plain("white_coat", (0.64, 0.64, 0.63), rough=0.45)
    m["box_gray"] = e2f.mat_plain("box_gray", (0.50, 0.51, 0.52), rough=0.6)
    m["box_dark"] = e2f.mat_plain("box_dark", (0.30, 0.31, 0.33), rough=0.6)
    m["box_blue"] = e2f.mat_plain("box_blue", (0.44, 0.52, 0.60), rough=0.6)
    m["matte_black"] = e2f.mat_plain("matte_black", (0.014, 0.014, 0.015), rough=0.62)
    m["leg_steel"] = e2f.mat_plain("table_steel", (0.016, 0.016, 0.018), rough=0.5)
    m["cup_gray"] = dp.mat_mottled("cup_concrete", (0.30, 0.31, 0.32), rough=0.8, scale=500.0, contrast=0.15, bump=0.08)
    m["leaf"] = dp.mat_mottled("leaf", (0.050, 0.170, 0.060), rough=0.42, scale=45.0, contrast=0.35, bump=0.03)
    m["sea_paint"] = mat_enamel("sea_paint", (0.010, 0.030, 0.055), rough=0.18, coat=0.9)
    _cache["M"] = m
    return m


def rocket_mats(scale, soot=0.0):
    key = ("rk", round(scale, 6), round(soot, 2))
    d = _cache.get(key)
    if d is not None:
        try:
            d["white"].name
            return d
        except ReferenceError:
            pass
    m = mats()
    d = {
        "white": mat_enamel("rk_white", (0.60, 0.59, 0.56), rough=0.30, unit=scale, soot=soot),
        "dark": mat_enamel("rk_dark", (0.030, 0.032, 0.036), rough=0.38, unit=scale, soot=soot * 0.4),
        "bell": m["copper"],
        "steel": m["steel"],
    }
    _cache[key] = d
    return d


# ----------------------------------------------------------------------------- paper tags, plates, markers


def tag(col, text, loc=(0, 0, 0), w=0.07, h=0.04, color="paper", yaw=0.0, tilt=0.0, parent=None, name="tag", size=None, hole=True, ink="ink"):
    """A paper tag standing on its bottom edge (tilt leans it back), printed on the -Y face.
    Returns the root (its origin is the bottom center of the card)."""
    m = mats()
    r = root_at(name, loc, yaw, col, parent)
    r.rotation_euler = (-rad(tilt), 0, rad(yaw))
    P(e2f.box(name + "_card", (w, 0.0007, h), (0, 0, h / 2), col, m[color], bevel=0), r)
    margin = 0.012 if hole else 0.0
    size = size or fit(text, w - margin - 0.004, h)
    label(name + "_text", text, size, (margin / 2, -0.00036, h / 2), col, m[ink], r, extrude=0.00012)
    if hole:
        ey = e2f.lathe(name + "_eyelet", [(-0.0006, 0.0016), (-0.0006, 0.0032), (0.0006, 0.0032), (0.0006, 0.0016)], 20, col, [m["brass"]])
        ey.location = (-w / 2 + 0.007, 0, h / 2)
        ey.rotation_euler = (0, 0, math.pi / 2)
        P(ey, r)
    return r


def tag_on_stand(col, text, loc=(0, 0, 0), height=0.18, w=0.085, h=0.05, color="paper", yaw=0.0, tilt=8.0, parent=None, name="tagstand", size=None):
    """A tag held up by a brass wire on a small round foot. Returns dict(root, tag)."""
    m = mats()
    r = root_at(name, loc, yaw, col, parent)
    cyl(name + "_foot", 0.014, 0.0, 0.004, col, m["brass"], parent=r, seg=32, r1=0.011)
    rod(name + "_wire", (0, 0.002, 0.004), (0, 0.002, height + 0.004), 0.0010, col, m["brass"], r, seg=8)
    P(e2f.box(name + "_clip", (0.012, 0.004, 0.007), (0, 0.0006, height + 0.0015), col, m["brass"], bevel=0.0006), r)
    t = tag(col, text, (0, 0, height), w, h, color, 0.0, tilt, r, name + "_tag", size, hole=False)
    return {"root": r, "tag": t}


def tent_label(col, text="TEST STAND", loc=(0, 0, 0), w=0.085, h=0.032, yaw=0.0, parent=None, name="tent", color="white_paper"):
    """A folded paper label that stands like a tent; text on the front."""
    m = mats()
    r = root_at(name, loc, yaw, col, parent)
    lean = 24.0
    front = tag(col, text, (0, -h * math.sin(rad(lean)), 0), w, h, color, 0.0, lean, r, name + "_front", hole=False)
    back = P(e2f.box(name + "_back", (w, 0.0007, h), (0, 0, h / 2), col, m[color], bevel=0), None)
    hinge = root_at(name + "_hinge", (0, h * math.sin(rad(lean)), 0), 0.0, col, r)
    hinge.rotation_euler = (rad(lean), 0, 0)
    back.parent = hinge
    return {"root": r, "front": front}


def brass_plate(col, text, loc=(0, 0, 0), w=0.2, h=0.05, tilt=0.0, yaw=0.0, parent=None, name="plate", size=None, screws=True):
    """An engraved brass plate; origin at its center, facing -Y, leaned back by `tilt` degrees."""
    m = mats()
    r = root_at(name, loc, yaw, col, parent)
    r.rotation_euler = (-rad(tilt), 0, rad(yaw))
    P(e2f.box(name + "_brass", (w, 0.0024, h), (0, -0.0012, 0), col, m["brass_plate"], bevel=0.0006), r)
    label(name + "_text", text, size or fit(text, w - (0.03 if screws else 0.006), h), (0, -0.0025, 0), col, m["ink"], r, extrude=0.00015)
    if screws:
        for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            s = e2f.lathe(f"{name}_screw{i}", [(0, 0), (0, 0.0028), (0.0008, 0.0022), (0.0008, 0)], 12, col, [m["steel"]])
            s.location = (sx * (w / 2 - 0.007), -0.0024, sz * (h / 2 - 0.007))
            s.rotation_euler = (0, 0, -math.pi / 2)
            P(s, r)
    return r


def brass_marker(col, n, loc=(0, 0, 0), yaw=0.0, parent=None, name=None, size=1.0):
    """A numbered brass marker: a round plaque on a short stem. Returns the root."""
    m = mats()
    name = name or f"marker_{n}"
    r = root_at(name, loc, yaw, col, parent)
    k = size
    vlathe(name + "_foot", [(0, 0), (0, 0.021 * k), (0.003 * k, 0.021 * k), (0.008 * k, 0.012 * k), (0.012 * k, 0.005 * k), (0.012 * k, 0)], 40, col, [m["brass"]], parent=r)
    rod(name + "_stem", (0, 0, 0.011 * k), (0, 0, 0.034 * k), 0.003 * k, col, m["brass"], r)
    head = root_at(name + "_head", (0, 0, 0.058 * k), 0.0, col, r)
    head.rotation_euler = (-rad(20), 0, 0)
    disc = e2f.lathe(name + "_disc", [(-0.0025 * k, 0), (-0.0025 * k, 0.024 * k), (-0.0015 * k, 0.026 * k), (0.0015 * k, 0.026 * k), (0.0025 * k, 0.024 * k), (0.0025 * k, 0)], 48, col, [m["brass_plate"]])
    disc.rotation_euler = (0, 0, math.pi / 2)
    P(disc, head)
    label(name + "_num", str(n), 0.034 * k, (0, -0.0026 * k, 0), col, m["ink"], head, extrude=0.00015)
    return r


def map_pin(col, loc=(0, 0, 0), lean=(8.0, -6.0), length=0.05, head=0.0048, parent=None, name="pin", mat="pin_red"):
    """A map pin stuck in at `loc`; the head is up."""
    m = mats()
    r = root_at(name, loc, 0.0, col, parent)
    r.rotation_euler = (rad(lean[0]), rad(lean[1]), 0)
    rod(name + "_needle", (0, 0, -0.004), (0, 0, length), 0.00055, col, m["steel"], r, seg=8)
    ball(name + "_head", head, (0, 0, length + head * 0.6), col, m[mat], 24, r)
    return r


# ----------------------------------------------------------------------------- rocket models


def rocket_model(col, loc=(0, 0, 0), height=0.9, name="rocket_model", yaw=0.0, split=0.0, clear_nose=False, soot=0.0, upper=True, parent=None):
    """The video's rocket (pad.build_rocket) as a painted model `height` tall. The origin is the base of the aft
    skirt; the seven bells hang 0.026 x height below it, so stand it on a ring (see turntable, numbered_model).

    split: the gap between the stages, in meters (the upper stage is raised; both stage empties are returned
    so a shot can move either). clear_nose: a clear nose cone with a payload inside. upper=False: booster only.
    Returns dict(root, stage1, stage2, scale)."""
    s = height / ROCKET_H
    M = rocket_mats(s, soot)
    m = mats()
    root = build_rocket(col, M)
    root.name = name
    root.location = tuple(loc)
    root.rotation_euler = (0, 0, rad(yaw))
    root.scale = (s, s, s)
    P(root, parent)
    s1 = e2f.empty(name + "_stage1", (0, 0, 0), col)
    s2 = e2f.empty(name + "_stage2", (0, 0, split / s), col)
    for e in (s1, s2):
        e.parent = root
        e.empty_display_size = 2.0
    for o in list(root.children):
        if o in (s1, s2):
            continue
        o.parent = s2 if o.name.startswith(("stage2", "fairing_seam")) else s1
    if not upper:
        for o in list(s2.children):
            bpy.data.objects.remove(o, do_unlink=True)
        return {"root": root, "stage1": s1, "stage2": s2, "scale": s}
    R = ROCKET_R
    # the upper stage's own engine, hidden inside the interstage until the stages part
    vlathe(name + "_s2_bell", [(57.4, 0.0), (57.4, 0.7), (56.6, 0.55), (55.6, 1.0), (54.2, 1.55), (53.0, 1.8), (53.0, 1.72), (54.2, 1.47), (55.6, 0.92), (56.6, 0.45), (57.2, 0.0)],
           48, col, [M["bell"]], parent=s2)
    if clear_nose:
        for o in list(s2.children):
            if o.name.startswith("stage2"):
                bpy.data.objects.remove(o, do_unlink=True)
        vlathe(name + "_s2_body", [(57.6, 0.0), (57.6, R - 0.03), (58.0, R), (74.0, R), (74.0, 0.0)], 96, col, [M["white"], M["dark"]], [1, 1, 0, 0, 0], parent=s2)
        ts = [i / 16 for i in range(17)]
        outer = [(74.0 + 24.0 * t, R * math.cos(t * math.pi / 2) ** 0.62) for t in ts]
        inner = [(74.0 + 23.6 * t, (R - 0.16) * math.cos(t * math.pi / 2) ** 0.62) for t in ts]
        shell = [(74.0, R - 0.16)] + outer[:-1] + [(98.0, 0.0), (97.6, 0.0)] + list(reversed(inner[1:-1]))
        vlathe(name + "_clear_nose", shell, 96, col, [m["glass"]], parent=s2)
        # payload: an adapter cone and a foil-wrapped box with folded panels
        vlathe(name + "_adapter", [(74.02, 0.0), (74.02, 2.6), (76.0, 1.3), (76.0, 0.0)], 48, col, [m["alu"]], parent=s2)
        P(e2f.box(name + "_payload", (3.0, 3.0, 8.0), (0, 0, 80.2), col, m["foil"], bevel=0.12), s2)
        for sx in (-1, 1):
            P(e2f.box(f"{name}_panel{sx}", (0.18, 2.8, 7.4), (sx * 1.72, 0, 80.2), col, m["solar"], bevel=0.02), s2)
        vlathe(name + "_dish", [(84.2, 0.0), (84.25, 0.3), (84.9, 1.25), (85.0, 1.25), (84.4, 0.3), (84.38, 0.0)], 32, col, [m["alu"]], parent=s2)
    return {"root": root, "stage1": s1, "stage2": s2, "scale": s}


def rocket_ring(col, scale, loc=(0, 0, 0), parent=None, name="ring", posts=3):
    """A brass ring on short posts that a rocket model stands on, so the bells hang free and can be seen.
    Returns (root, height of the ring's top)."""
    m = mats()
    r = root_at(name, loc, 0.0, col, parent)
    h = 2.75 * scale + 0.004
    r_in, r_out = 3.46 * scale, 4.35 * scale
    tube(name + "_ring", r_in, r_out, h - max(0.0025, 0.35 * scale), h, col, m["brass"], parent=r, seg=64)
    for k in range(posts):
        a = rad(90 + 360 * k / posts)
        rr = (r_in + r_out) / 2
        cyl(f"{name}_post{k}", (r_out - r_in) * 0.36, 0.0, h - 0.001, col, m["brass"], loc=(rr * math.cos(a), rr * math.sin(a), 0), parent=r, seg=16)
    return r, h


def turntable(col, loc=(0, 0, 0), plate_text="NEW GLENN", yaw=0.0, plinth=True, radius=0.16, rocket_height=0.9, parent=None, name="turntable"):
    """A walnut plinth with an engraved brass plate on its sloped front, a turntable on top and a brass ring for
    the rocket. Returns dict(root, spin, mount_z, plate): parent the rocket to `spin` at z = mount_z."""
    m = mats()
    root = root_at(name, loc, yaw, col, parent)
    z = 0.0
    plate = None
    if plinth:
        W, D, H, slope = 0.50, 0.42, 0.105, 0.050
        P(e2f.prism(name + "_plinth", [(-D / 2 - slope, 0.0), (D / 2, 0.0), (D / 2, H), (-D / 2, H)], -W / 2, W / 2, col, m["walnut"], bevel=0.0025), root)
        tilt = math.degrees(math.atan2(slope, H))
        if plate_text:
            face = math.hypot(slope, H)
            plate = brass_plate(col, plate_text, (0, -D / 2 - slope / 2 - 0.0004, H / 2), 0.40, face - 0.028, tilt, 0.0, root, name + "_plate")
        z = H
    spin = root_at(name + "_spin", (0, 0, z), 0.0, col, root)
    vlathe(name + "_disc", [(0.0, 0.0), (0.0, radius + 0.006), (0.005, radius + 0.006), (0.007, radius), (0.020, radius), (0.022, radius - 0.002), (0.022, 0.0)],
           96, col, [m["iron"]], parent=spin)
    vlathe(name + "_top", [(0.0222, 0.0), (0.0222, radius - 0.012), (0.0232, radius - 0.012), (0.0232, 0.0)], 96, col, [m["felt"]], parent=spin)
    tube(name + "_rim", radius - 0.012, radius - 0.004, 0.0222, 0.0240, col, m["brass"], parent=spin, seg=96)
    s = rocket_height / ROCKET_H
    ring, rh = rocket_ring(col, s, (0, 0, 0.0232), spin, name + "_ring")
    return {"root": root, "spin": spin, "mount_z": 0.0232 + rh, "plate": plate, "top": z + 0.0232 + rh}


def big_rocket(col, loc=(0, 0, 0), height=0.9, plate_text="NEW GLENN", yaw=0.0, spin=0.0, plinth=True, split=0.0, clear_nose=False, soot=0.0, parent=None, name="big"):
    """The large rocket model on its turntable. Returns the turntable dict plus rocket=<rocket_model dict>."""
    tt = turntable(col, loc, plate_text, yaw, plinth, rocket_height=height, parent=parent, name=name + "_turntable")
    tt["spin"].rotation_euler = (0, 0, rad(spin))
    tt["rocket"] = rocket_model(col, (0, 0, tt["mount_z"]), height, name + "_rocket", 0.0, split, clear_nose, soot, parent=tt["spin"])
    tt["nose_z"] = tt["top"] + height
    return tt


def height_gauge(col, loc=(0, 0, 0), height=0.9, z0=0.0, slide=1.0, reach=0.3, text="ABOUT 320 FT (98 m)", yaw=0.0, parent=None, name="gauge"):
    """A steel rule on a cast base. The brass slider sits at z0 + slide x height; its pointer reaches `reach`
    toward local -X (to the rocket's axis), and the engraved plate hangs on its other side.
    Returns dict(root, slider): move slider in local Z to slide it."""
    m = mats()
    root = root_at(name, loc, yaw, col, parent)
    top = z0 + height + 0.10
    P(e2f.prism(name + "_base", [(-0.05, 0.0), (0.05, 0.0), (0.035, 0.022), (-0.035, 0.022)], -0.06, 0.06, col, m["iron"], bevel=0.002), root)
    P(e2f.box(name + "_rule", (0.030, 0.005, top - 0.02), (0, 0, 0.02 + (top - 0.02) / 2), col, m["steel"], bevel=0.0006), root)
    ticks = []
    n = 49
    for i in range(n + 1):
        z = z0 + height * i / n
        long = i % 5 == 0
        ticks.append(((-0.015, -0.0026, z), (-0.015 + (0.014 if long else 0.008), -0.0026, z), 0.0009 if long else 0.0006))
    P(bars(name + "_ticks", ticks, col, m["ink"]), root)
    slider = root_at(name + "_slider", (0, 0, z0 + slide * height), 0.0, col, root)
    P(e2f.box(name + "_block", (0.046, 0.022, 0.034), (0, 0, 0.017), col, m["brass"], bevel=0.0015), slider)
    knob = e2f.lathe(name + "_knob", [(0, 0), (0, 0.006), (0.012, 0.006), (0.012, 0)], 20, col, [m["dark_steel"]])
    knob.location = (0, 0.011, 0.017)
    knob.rotation_euler = (0, 0, math.pi / 2)
    P(knob, slider)
    # the pointer: a flat blade whose lower edge is the measuring edge (z = 0 of the slider)
    P(e2f.prism(name + "_arm", [(0.023, 0.0), (reach, 0.0), (reach - 0.03, 0.006), (0.023, 0.016)], -0.0015, 0.0015, col, m["brass"], bevel=0.0004), slider).rotation_euler = (0, 0, math.pi / 2)
    plate = None
    if text:
        w = 0.26
        P(e2f.box(name + "_bracket", (0.02, 0.004, 0.012), (0.03, -0.006, 0.02), col, m["brass"], bevel=0.0005), slider)
        plate = brass_plate(col, text, (0.023 + 0.012 + w / 2, -0.008, 0.02), w, 0.042, 0.0, 0.0, slider, name + "_plate", screws=False)
    return {"root": root, "slider": slider, "plate": plate}


def numbered_model(col, n, loc=(0, 0, 0), height=0.3, tag_text=None, tag_color="amber", soot=0.0, yaw=0.0, rocket=True, parent=None, name=None, tag_side=1):
    """A small rocket model on a wooden stand with a raised brass number, and a paper tag on a wire beside it.
    Returns dict(root, rocket, tag, top)."""
    m = mats()
    name = name or f"flight{n}"
    root = root_at(name, loc, yaw, col, parent)
    W, H = 0.10, 0.058
    P(e2f.box(name + "_stand", (W, W, H), (0, 0, H / 2), col, m["walnut"], bevel=0.003), root)
    P(e2f.box(name + "_numplate", (0.056, 0.002, 0.044), (0, -W / 2 - 0.001, H / 2), col, m["brass_plate"], bevel=0.0006), root)
    label(name + "_num", str(n), 0.040, (0, -W / 2 - 0.002, H / 2), col, m["ink"], root, extrude=0.0002)
    s = height / ROCKET_H
    ring, rh = rocket_ring(col, s, (0, 0, H), root, name + "_ring")
    out = {"root": root, "top": H + rh, "rocket": None, "tag": None}
    if rocket:
        out["rocket"] = rocket_model(col, (0, 0, H + rh), height, name + "_rocket", 0.0, soot=soot, parent=root)
    if tag_text:
        out["tag"] = tag_on_stand(col, tag_text, (tag_side * 0.105, 0.0, 0), 0.150, 0.150, 0.092, tag_color, 0.0, 6.0, root, name + "_tag")
    return out


def plain_rocket(col, loc=(0, 0, 0), height=0.03, parent=None, name="plain_rocket", payload=True):
    """Another company's rocket, kept plain: a white tube with a nose, and a satellite on top (a small box)."""
    m = mats()
    r = root_at(name, loc, 0.0, col, parent)
    h, rr = height, height * 0.045
    vlathe(name + "_body", [(0, 0), (0, rr), (h * 0.80, rr), (h * 0.80, rr * 1.25), (h * 0.93, rr * 1.25), (h, 0)], 20, col, [m["white"]], parent=r)
    if payload:
        P(e2f.box(name + "_sat", (rr * 1.6, rr * 1.6, rr * 2.0), (0, 0, h + rr * 0.9), col, m["foil"], bevel=0), r)
    return r


# ----------------------------------------------------------------------------- ship


def ship_model(col, loc=(0, 0, 0), length=0.36, yaw=0.0, base=True, parent=None, name="ship"):
    """A waterline model of a landing ship: flat deck with a painted ring, a small bridge at the bow.
    Returns dict(root, deck): `deck` is the local point where a booster stands."""
    m = mats()
    root = root_at(name, loc, yaw, col, parent)
    L, B, H = length, length * 0.27, length * 0.085
    z = 0.0
    if base:
        P(e2f.box(name + "_base", (L * 1.22, B * 1.9, 0.008), (0, 0, 0.004), col, m["sea_paint"], bevel=0.0015), root)
        z = 0.008
    hull = [(-L / 2, -B / 2), (L * 0.28, -B / 2), (L * 0.40, -B * 0.36), (L * 0.47, -B * 0.16), (L / 2, 0), (L * 0.47, B * 0.16), (L * 0.40, B * 0.36), (L * 0.28, B / 2), (-L / 2, B / 2)]
    slab(name + "_hull", hull, z, z + H, col, m["navy"], 0.0012, root)
    slab(name + "_boot", [(x * 1.004, y * 1.012) for x, y in hull], z, z + H * 0.22, col, m["oxide"], 0.0, root)
    slab(name + "_deck", [(x * 0.985, y * 0.95) for x, y in hull], z + H, z + H + 0.0012, col, m["deck"], 0.0, root)
    cx = -L * 0.12
    tube(name + "_ring_o", B * 0.36, B * 0.40, z + H + 0.0012, z + H + 0.0016, col, m["white"], loc=(cx, 0, 0), parent=root, seg=64)
    tube(name + "_ring_i", B * 0.10, B * 0.125, z + H + 0.0012, z + H + 0.0016, col, m["white"], loc=(cx, 0, 0), parent=root, seg=32)
    bx = L * 0.34
    P(e2f.box(name + "_house", (L * 0.09, B * 0.55, H * 0.75), (bx, 0, z + H + H * 0.375), col, m["white"], bevel=0.001), root)
    P(e2f.box(name + "_bridge", (L * 0.06, B * 0.66, H * 0.4), (bx - L * 0.005, 0, z + H + H * 0.95), col, m["white"], bevel=0.001), root)
    P(e2f.box(name + "_windows", (L * 0.062, B * 0.60, H * 0.12), (bx - L * 0.006, 0, z + H + H * 1.0), col, m["ink"], bevel=0), root)
    rod(name + "_mast", (bx, 0, z + H + H * 1.15), (bx, 0, z + H + H * 2.3), L * 0.004, col, m["gray"], root, seg=8)
    for sy in (-1, 1):
        P(e2f.box(f"{name}_pod{sy}", (L * 0.07, B * 0.12, H * 0.35), (-L * 0.43, sy * B * 0.38, z + H + H * 0.175), col, m["gray"], bevel=0.0008), root)
    return {"root": root, "deck": (cx, 0.0, z + H + 0.0016)}


# ----------------------------------------------------------------------------- crates and flat satellites


def flat_satellite(col, loc, w, h, parent, name, lean=0.0):
    m = mats()
    r = root_at(name, loc, 0.0, col, parent)
    r.rotation_euler = (0, rad(lean), 0)
    P(e2f.box(name + "_bus", (0.0030, w, h), (0, 0, h / 2), col, m["alu"], bevel=0.0003), r)
    P(e2f.box(name + "_cells", (0.0006, w * 0.92, h * 0.90), (0.0018, 0, h / 2), col, m["solar"], bevel=0), r)
    P(e2f.box(name + "_ant", (0.0012, w * 0.30, h * 0.16), (-0.0020, w * 0.22, h * 0.72), col, m["white"], bevel=0), r)
    return r


def crate(col, loc=(0, 0, 0), size=(0.20, 0.15, 0.10), opened=False, yaw=0.0, lid="lean", tag_text=None, parent=None, name="crate", seed=0):
    """A wooden shipping crate. opened=True shows two rows of flat satellites standing on edge, like plates in
    a rack, and its lid leans on the side (lid='lean'), lies behind ('flat') or is gone (None).
    Returns dict(root, top, lid): `top` is the local point above the crate (where a string can start)."""
    m = mats()
    rnd = random.Random(seed)
    root = root_at(name, loc, yaw, col, parent)
    L, D, H = size
    t = 0.006
    P(e2f.box(name + "_bottom", (L, D, t), (0, 0, t / 2), col, m["pine"], bevel=0.0008), root)
    for sy in (-1, 1):
        P(e2f.box(f"{name}_side{sy}", (L, t, H - t), (0, sy * (D - t) / 2, t + (H - t) / 2), col, m["pine"], bevel=0.0008), root)
        for sx in (-1, 1):  # corner battens
            P(e2f.box(f"{name}_batten{sy}{sx}", (0.016, 0.004, H), (sx * (L / 2 - 0.008), sy * (D / 2 + 0.002), H / 2), col, m["pine_z"], bevel=0.0006), root)
        P(e2f.box(f"{name}_rail{sy}", (L - 0.034, 0.004, 0.014), (0, sy * (D / 2 + 0.002), H - 0.009), col, m["pine"], bevel=0.0006), root)
    for sx in (-1, 1):
        P(e2f.box(f"{name}_end{sx}", (t, D - 2 * t + 0.0004, H - t), (sx * (L - t) / 2, 0, t + (H - t) / 2), col, m["pine"], bevel=0.0008), root)
        P(e2f.box(f"{name}_cleat{sx}", (0.004, D - 0.02, 0.014), (sx * (L / 2 + 0.002), 0, H * 0.5), col, m["pine"], bevel=0.0006), root)

    def make_lid(lname):
        lr = root_at(lname, (0, 0, 0), 0.0, col, root)
        P(e2f.box(lname + "_board", (L + 0.004, D + 0.004, 0.005), (0, 0, 0.0025), col, m["pine"], bevel=0.0008), lr)
        for sx in (-1, 0, 1):
            P(e2f.box(f"{lname}_bar{sx}", (0.016, D + 0.004, 0.004), (sx * (L / 2 - 0.02), 0, 0.007), col, m["pine_z"], bevel=0.0006), lr)
        return lr

    lid_root = None
    if not opened:
        lid_root = make_lid(name + "_lid")
        lid_root.location = (0, 0, H + 0.0002)
        lid_root.rotation_euler = (0, 0, rad(rnd.uniform(-1.2, 1.2)))
    else:
        # two rows of flat satellites standing on edge across the crate, with a board between the rows
        P(e2f.box(name + "_divider", (L - 2 * t, 0.003, H * 0.55), (0, 0, t + H * 0.275), col, m["pine"], bevel=0), root)
        sw, sh = (D - 2 * t) / 2 - 0.007, H - t - 0.012
        step = 0.0085
        n = int((L - 2 * t - 0.012) / step)
        for row, sy in enumerate((-1, 1)):
            for i in range(n):
                x = -(n - 1) * step / 2 + i * step
                flat_satellite(col, (x, sy * ((D - 2 * t) / 4 + 0.0008), t + 0.001), sw, sh, root, f"{name}_sat{row}_{i}", lean=rnd.uniform(-2.0, 2.0) + 5.0)
        if lid == "lean":
            lid_root = make_lid(name + "_lid")
            foot = L / 2 + 0.006 + H / math.tan(rad(74)) + 0.016
            lid_root.location = (foot - (L / 2) * math.cos(rad(74)), 0, (L / 2) * math.sin(rad(74)))
            lid_root.rotation_euler = (0, rad(-106), 0)
        elif lid == "flat":
            lid_root = make_lid(name + "_lid")
            lid_root.location = (0.02, D + 0.03, 0.0)
            lid_root.rotation_euler = (0, 0, rad(7))
    if tag_text:
        tag(col, tag_text, (0, -D / 2 - 0.0046, H * 0.13), L * 0.80, H * 0.62, "white_paper", 0.0, 0.0, root, name + "_tag", hole=False)
    return {"root": root, "top": (0.0, 0.0, H + 0.004), "lid": lid_root, "size": size}


def crate_line(col, loc=(0, 0, 0), n=6, opened=(0, 1), spacing=0.235, size=(0.20, 0.15, 0.10), yaw=0.0, tag_text=None, parent=None, name="crates", jitter=3.0):
    """A line of customer crates along local X, centered on loc; `opened` lists which ones are open.
    Returns dict(root, crates=[crate dicts], tops=[world points for strings])."""
    rnd = random.Random(5)
    root = root_at(name, loc, yaw, col, parent)
    out = {"root": root, "crates": [], "tops": []}
    for i in range(n):
        x = (i - (n - 1) / 2) * spacing
        c = crate(col, (x, rnd.uniform(-0.006, 0.006), 0), size, i in opened, rnd.uniform(-jitter, jitter), "flat" if i in opened else "on",
                  tag_text if (tag_text and i == (opened[0] if opened else 0)) else None, root, f"{name}_{i}", seed=i)
        out["crates"].append(c)
        a = rad(yaw)
        out["tops"].append((loc[0] + x * math.cos(a), loc[1] + x * math.sin(a), loc[2] + size[2] + 0.004))
    return out


def strings(col, starts, end, sag=0.012, parent=None, name="strings", r=0.0008):
    """Red strings from each start point to one end point. Returns the list of string objects."""
    m = mats()
    return [string(f"{name}_{i}", a, end, col, m["red_string"], sag, r, parent) for i, a in enumerate(starts)]


# ----------------------------------------------------------------------------- Moon lander


def moon_lander(col, loc=(0, 0, 0), size=1.0, yaw=0.0, base=True, plate_text=None, parent=None, name="lander"):
    """A generic four-legged Moon lander (foil-wrapped eight-sided base, white cabin, dish, engine bell) on a gray
    base plate. About 0.22 m tall at size 1. Returns dict(root, lander)."""
    m = mats()
    root = root_at(name, loc, yaw, col, parent)
    z = 0.0
    if base:
        vlathe(name + "_base_wood", [(0, 0), (0, 0.185), (0.004, 0.19), (0.018, 0.19), (0.022, 0.183), (0.022, 0)], 96, col, [m["walnut"]], parent=root)
        vlathe(name + "_base_top", [(0.0222, 0), (0.0222, 0.178), (0.0262, 0.176), (0.0262, 0)], 96, col, [m["regolith"]], parent=root)
        z = 0.0262
    out_tag = None
    if plate_text:  # a paper tag on a wire beside the model, high enough to stay clear of the captions
        out_tag = tag_on_stand(col, plate_text, (0.200, -0.05, 0.0), 0.150, 0.15, 0.066, "paper", -10.0, 6.0, root, name + "_tag")
    ld = root_at(name + "_lander", (0, 0, z), 45.0, col, root)
    ld.scale = (size, size, size)
    # descent stage: eight-sided, foil-wrapped
    body = e2f.lathe(name + "_descent", [(0.052, 0.0), (0.052, 0.058), (0.060, 0.066), (0.098, 0.066), (0.106, 0.058), (0.106, 0.0)], 8, col, [m["foil"]], smooth_angle=20)
    body.rotation_euler = (0, -math.pi / 2, rad(22.5))
    P(body, ld)
    vlathe(name + "_bell", [(0.056, 0.0), (0.056, 0.012), (0.046, 0.010), (0.030, 0.022), (0.018, 0.028), (0.018, 0.026), (0.030, 0.020), (0.046, 0.008), (0.054, 0.0)], 40, col, [m["dark_steel"]], parent=ld)
    legs = []
    for k in range(4):
        a = rad(90 * k)
        ca, sa = math.cos(a), math.sin(a)
        foot = Vector((0.150 * ca, 0.150 * sa, 0.010))
        top = Vector((0.064 * ca, 0.064 * sa, 0.102))
        legs.append((top, foot, 0.0052))
        for da in (-28, 28):
            b = a + rad(da)
            legs.append((Vector((0.066 * math.cos(b), 0.066 * math.sin(b), 0.056)), foot.lerp(top, 0.18), 0.0030))
        vlathe(f"{name}_pad{k}", [(0.0, 0.0), (0.0, 0.016), (0.003, 0.021), (0.006, 0.021), (0.006, 0.0)], 24, col, [m["foil"]], loc=(foot.x, foot.y, 0.0), parent=ld)
    P(bars(name + "_legs", legs, col, m["alu"]), ld)
    # ladder on the leg toward the camera (-Y)
    lad = []
    for sx in (-0.007, 0.007):
        lad.append((Vector((sx, -0.070, 0.102)), Vector((sx, -0.140, 0.022)), 0.0014))
    for i in range(7):
        t = (i + 0.5) / 7
        lad.append((Vector((-0.007, -0.070 - 0.070 * t, 0.102 - 0.080 * t)), Vector((0.007, -0.070 - 0.070 * t, 0.102 - 0.080 * t)), 0.0011))
    P(bars(name + "_ladder", lad, col, m["alu"]), ld)
    # ascent stage: a white cabin with a hatch and two windows, tanks, thrusters, a dish
    vlathe(name + "_cabin", [(0.106, 0.0), (0.106, 0.040), (0.112, 0.046), (0.160, 0.046), (0.172, 0.036), (0.176, 0.0)], 48, col, [m["white"]], parent=ld)
    P(e2f.box(name + "_hatch", (0.022, 0.004, 0.026), (0, -0.0455, 0.126), col, m["gray"], bevel=0.0008), ld)
    for sx in (-1, 1):
        w = P(e2f.box(f"{name}_window{sx}", (0.014, 0.003, 0.011), (sx * 0.024, -0.0405, 0.154), col, m["ink"], bevel=0.0006), ld)
        w.rotation_euler = (0, 0, rad(sx * 30))
        ball(f"{name}_tank{sx}", 0.021, (sx * 0.058, 0.012, 0.128), col, m["alu"], 24, ld)
        for sy in (-1, 1):
            # thruster quads on short arms at the cabin's shoulders
            a = math.atan2(sy, sx)
            rod(f"{name}_rcs_arm{sx}{sy}", (0.040 * math.cos(a), 0.040 * math.sin(a), 0.150), (0.056 * math.cos(a), 0.056 * math.sin(a), 0.156), 0.0016, col, m["alu"], ld, seg=6)
            q = P(e2f.box(f"{name}_rcs{sx}{sy}", (0.0065, 0.0065, 0.0065), (0.058 * math.cos(a), 0.058 * math.sin(a), 0.157), col, m["alu"], bevel=0.0006), ld)
            q.rotation_euler = (0, 0, a)
    rod(name + "_mast", (0.012, 0.014, 0.172), (0.012, 0.014, 0.205), 0.0016, col, m["alu"], ld, seg=8)
    dish = e2f.lathe(name + "_dish", [(0.0, 0.0), (0.002, 0.010), (0.010, 0.024), (0.011, 0.024), (0.004, 0.010), (0.003, 0.0)], 32, col, [m["white"]])
    dish.location = (0.012, 0.014, 0.207)
    dish.rotation_euler = (0, rad(-50), rad(-60))
    P(dish, ld)
    rod(name + "_antenna", (-0.020, 0.010, 0.172), (-0.026, 0.010, 0.225), 0.0009, col, m["alu"], ld, seg=6)
    return {"root": root, "lander": ld, "tag": out_tag}


# ----------------------------------------------------------------------------- desk lamp, magnifier


def desk_lamp(col, base, head, aim, power=25.0, size=1.0, color=(1.0, 0.72, 0.46), angle=100.0, gooseneck=False, paint="lamp_paint", parent=None, name="lamp", bulb=10.0):
    """A modern adjustable task lamp in matte black: a flat round foot at `base`, slim arms, and a small tapered
    head at `head` pointing at `aim`; the light is a spot inside the head. In the daylit room it is an accent.
    Returns dict(light, bulb_strength socket, shade)."""
    m = mats()
    base, head, aim = Vector(base), Vector(head), Vector(aim)
    d = (aim - head).normalized()
    k = size
    cyl(name + "_foot", 0.080 * k, 0.0, 0.010 * k, col, m[paint], loc=base, seg=48, r1=0.077 * k, parent=parent)
    p0 = base + Vector((0, 0, 0.010 * k))
    neck = head - d * 0.028 * k
    if gooseneck:
        up = Vector((0, 0, max(0.05, (head.z - p0.z) * 0.9)))
        wire(name + "_neck", [p0, p0 + up * 0.55, p0 + up + (neck - p0 - up) * 0.25, neck - d * 0.05 * k + Vector((0, 0, 0.02 * k)), neck], 0.0045 * k, col, m[paint], parent)
    else:
        flat = Vector((head.x - base.x, head.y - base.y, 0))
        elbow = p0 + flat * 0.22 + Vector((0, 0, max(0.2 * k, (head.z - p0.z) + 0.16 * k)))
        for i, off in enumerate((-0.012 * k, 0.012 * k)):
            side = flat.normalized().cross(Vector((0, 0, 1))) * off if flat.length > 1e-6 else Vector((off, 0, 0))
            rod(f"{name}_arm_a{i}", p0 + side, elbow + side, 0.0035 * k, col, m[paint], parent, seg=10)
            rod(f"{name}_arm_b{i}", elbow + side, neck + side, 0.0035 * k, col, m[paint], parent, seg=10)
        ball(name + "_elbow", 0.011 * k, elbow, col, m[paint], 16, parent)
        ball(name + "_knuckle", 0.011 * k, neck, col, m[paint], 16, parent)
        ball(name + "_pivot", 0.012 * k, p0, col, m[paint], 16, parent)
    prof = [(-0.03, 0.0), (-0.03, 0.034), (-0.026, 0.038), (0.105, 0.052), (0.105, 0.049), (-0.024, 0.035), (-0.027, 0.031), (-0.027, 0.0)]
    shade = e2f.lathe(name + "_shade", [(x * k, r * k) for x, r in prof], 64, col, [m[paint], m["shade_in"]], edge_mats=[0, 0, 0, 0, 1, 1, 1, 1])
    shade.location = head
    shade.rotation_euler = d.to_track_quat("X", "Z").to_euler()
    P(shade, parent)
    glow, strength = e2f.mat_emission(name + "_bulb", color, bulb)
    ball(name + "_bulb", 0.02 * k, head + d * 0.035 * k, col, glow, 16, parent)
    li = spot(name + "_light", head + d * 0.078 * k, aim, power, angle=angle, blend=0.55, color=color, col=col, radius=0.03 * k)
    P(li, parent)
    return {"light": li, "bulb": strength, "shade": shade}


def magnifier(col, base, head, look, r=0.055, parent=None, name="magnifier"):
    """A magnifying glass on a jointed arm: foot at `base`, lens at `head`, looking toward the point `look`."""
    m = mats()
    base, head, look = Vector(base), Vector(head), Vector(look)
    d = (look - head).normalized()
    cyl(name + "_foot", 0.06, 0.0, 0.014, col, m["iron"], loc=base, seg=40, r1=0.052, parent=parent)
    p0 = base + Vector((0, 0, 0.014))
    side = d.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
    rim = head + side * (r + 0.012)
    elbow = p0.lerp(rim, 0.5) + Vector((0, 0, 0.5 * (rim - p0).length))
    rod(name + "_arm_a", p0, elbow, 0.004, col, m["steel"], parent, seg=10)
    rod(name + "_arm_b", elbow, rim, 0.004, col, m["steel"], parent, seg=10)
    ball(name + "_elbow", 0.010, elbow, col, m["dark_steel"], 16, parent)
    ball(name + "_knuckle", 0.009, rim, col, m["dark_steel"], 16, parent)
    ring = e2f.lathe(name + "_ring", [(-0.005, r - 0.001), (-0.005, r + 0.006), (0.005, r + 0.006), (0.005, r - 0.001)], 64, col, [m["alu"]], bevel=0.0008)
    n = 10
    prof = [(-0.007 * math.cos(math.pi / 2 * i / n), r * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    prof += [(0.007 * math.cos(math.pi / 2 * i / n), r * math.sin(math.pi / 2 * i / n)) for i in range(n - 1, -1, -1)]
    prof[0], prof[-1] = (prof[0][0], 0.0), (prof[-1][0], 0.0)
    lens = e2f.lathe(name + "_lens", prof, 64, col, [m["glass"]])
    for o in (ring, lens):
        o.location = head
        o.rotation_euler = d.to_track_quat("X", "Z").to_euler()
        P(o, parent)
    return {"ring": ring, "lens": lens}


# ----------------------------------------------------------------------------- the coast model

COAST_L, COAST_D, SEA_Z = 1.2, 0.5, 0.020
PAD_X = 0.14
PAD2_X = -0.24


def shore(x):
    return -0.060 + 0.028 * math.sin(2.1 * x + 0.6) + 0.009 * math.sin(6.3 * x + 1.0) + 0.030 * math.exp(-((x - PAD_X - 0.03) / 0.16) ** 2)


def lagoon(x):
    return shore(x) + 0.205 + 0.018 * math.sin(4.0 * x + 0.3), 0.036 + 0.010 * math.sin(3.0 * x + 2.0)


def coast_pad_xy(second=False):
    x = PAD2_X if second else PAD_X
    return x, shore(x) + 0.072


def _coast_height(x, y):
    d = y - shore(x)
    beach = smoothstep(-0.006, 0.022, d)
    z = SEA_Z - 0.0040 + 0.0078 * beach + 0.0016 * smoothstep(0.02, 0.10, d)
    yl, wl = lagoon(x)
    z -= 0.0090 * math.exp(-(((y - yl) / wl) ** 2))
    z += 0.0007 * fbm(x * 55, y * 55, 3.0) * beach
    if d < -0.006:
        z = SEA_Z - 0.0040 + 0.10 * (d + 0.006)
    return max(0.0126, z)


def pad_piece(col, loc=(0, 0, 0), kind="lit", yaw=0.0, parent=None, name="pad_piece"):
    """The launch pad as a lift-out piece of the coast model, at about 1:3000 (the rocket is 33 mm tall).
    kind: 'lit' (pad, tower, lightning mast, water tower, tanks, rocket), 'burnt' (blackened, rocket and mast
    gone), 'new' (a fresh, simpler piece), 'plain' (another company's pad: plain rocket with a satellite on top).
    Returns dict(root, rocket)."""
    m = mats()
    rnd = random.Random(11)
    root = root_at(name, loc, yaw, col, parent)
    burnt, new, plain = kind == "burnt", kind == "new", kind == "plain"
    W, D, T = (0.070, 0.060, 0.004) if plain else (0.092, 0.080, 0.004)
    conc = m["soot"] if burnt else m["concrete_new"] if new else m["concrete"]
    P(e2f.box(name + "_tile", (W, D, T), (0, 0, T / 2), col, conc, bevel=0.0006), root)
    out = {"root": root, "rocket": None}
    steel = m["soot"] if burnt else m["gray"]
    # launch table and flame trench toward the sea (-Y)
    P(e2f.box(name + "_table", (0.011, 0.011, 0.003), (0, 0, T + 0.0015), col, conc, bevel=0.0003), root)
    P(e2f.box(name + "_trench", (0.006, 0.026, 0.0006), (0, -0.018, T + 0.0003), col, m["soot"] if burnt else m["ink"], bevel=0), root)
    if plain:
        out["rocket"] = plain_rocket(col, (0, 0, T + 0.003), 0.024, root, name + "_rocket")
        P(bars(name + "_strongback", [((-0.004, 0, T), (-0.004, 0, T + 0.020), 0.0012), ((-0.004, 0, T + 0.018), (-0.0015, 0, T + 0.018), 0.0008)], col, steel), root)
        return out
    TX, TS = -0.0125, 0.0030
    th = 0.020 if burnt else 0.030 if new else 0.045
    tw = lattice(name + "_tower", lambda z: [Vector((TX + sx * TS, sy * TS, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], T, T + th, 0.0042, 0.00060, col, steel)
    P(tw, root)
    if burnt:
        tw.rotation_euler = (rad(4), rad(-7), 0)
        deb = []
        for _ in range(46):
            r = rnd.uniform(0.004, 0.040) * rnd.uniform(0.4, 1.0)
            a = rnd.uniform(0, 2 * math.pi)
            p = Vector((r * math.cos(a), r * math.sin(a), T + 0.0003))
            dv = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 0.3))).normalized() * rnd.uniform(0.002, 0.007)
            deb.append((p, p + dv, rnd.uniform(0.0004, 0.0009)))
        P(bars(name + "_debris", deb, col, m["soot"]), root)
        P(e2f.box(name + "_scorch", (W * 0.97, D * 0.97, 0.0003), (0, 0, T + 0.00015), col, m["soot"], bevel=0), root)
    else:
        P(e2f.box(name + "_tower_top", (0.0076, 0.0076, 0.0007), (TX, 0, T + th + 0.00035), col, steel, bevel=0), root)
    if not burnt and not new:
        r, k = 0.0021, 1.25  # a little bolder than true scale, so the rocket reads from across the table
        prof = [(0.0, 0.0), (0.0, r * 1.08), (0.0008 * k, r), (0.0185 * k, r), (0.0200 * k, r), (0.0245 * k, r)] + [((0.0245 + 0.0085 * t) * k, r * math.cos(t * math.pi / 2) ** 0.62) for t in (0.3, 0.6, 0.85)] + [(0.033 * k, 0.0)]
        out["rocket"] = vlathe(name + "_rocket", prof, 24, col, [m["white"], m["dark"]], [1, 1, 0, 1, 0, 0, 0, 0, 0, 0], loc=(0, 0, T + 0.003), parent=root)
        rod(name + "_mast", (-0.026, 0.020, T), (-0.026, 0.020, T + 0.064), 0.00040, col, steel, root, seg=6)
        P(bars(name + "_arms", [((TX + TS, 0, T + z), (-0.0014, 0, T + z), 0.0005) for z in (0.015, 0.030, 0.039)], col, steel), root)
    if not new:
        tank = m["soot"] if burnt else m["white"]
        vlathe(name + "_water", [(0, 0), (0, 0.0016), (0.0008, 0.0011), (0.024, 0.0010), (0.028, 0.0032), (0.031, 0.0040), (0.034, 0.0030), (0.035, 0.0)], 20, col, [tank], loc=(-0.036, -0.026, T), parent=root)
        for i in range(3):
            tk = e2f.lathe(f"{name}_tank{i}", [(-0.006, 0), (-0.0052, 0.0013), (0.0052, 0.0013), (0.006, 0)], 14, col, [tank])
            tk.location = (-0.034, 0.018 + i * 0.0045, T + 0.0016)
            P(tk, root)
        ball(name + "_sphere", 0.0030, (-0.026, 0.006, T + 0.0034), col, tank, 16, root)
    return out


def coast_model(col, loc=(0, 0, 0), yaw=0.0, pad="lit", second_pad=None, pin=True, lamp=True, lamp_power=5.0, burn=None, parent=None, name="coast"):
    """A scale model of a stretch of coast, 1.2 x 0.5 m in a wooden frame: sea in front (-Y), a barrier island
    with ONE launch pad, a lagoon and a causeway behind it, and a small lamp on a wire over the pad.

    pad: 'lit', 'burnt', 'new' or None (an empty socket in the board). second_pad: None, 'plain' (a rocket with
    a satellite on top) or 'empty' (the bare tile), a little way along the shore. burn: None = follows pad.
    Returns dict(root, pad, second, pin, lamp, pad_xyz (world), second_xyz (world), pin_head (world))."""
    m = mats()
    root = root_at(name, loc, yaw, col, parent)
    L, D = COAST_L, COAST_D
    burn = (pad == "burnt") if burn is None else burn
    px, py = coast_pad_xy()
    qx, qy = coast_pad_xy(True)
    P(e2f.box(name + "_board", (L, D, 0.012), (0, 0, 0.006), col, m["card"], bevel=0), root)
    FT, FH = 0.014, 0.034
    for sy in (-1, 1):
        P(e2f.box(f"{name}_frame_x{sy}", (L + 2 * FT, FT, FH), (0, sy * (D + FT) / 2, FH / 2), col, m["frame"], bevel=0.0015), root)
    for sx in (-1, 1):
        f = P(e2f.box(f"{name}_frame_y{sx}", (D, FT, FH), (sx * (L + FT) / 2, 0, FH / 2), col, m["frame"], bevel=0.0015), root)
        f.rotation_euler = (0, 0, math.pi / 2)

    def land_mask(x, y, z):
        d = y - shore(x)
        yl, wl = lagoon(x)
        wet = math.exp(-(((y - yl) / (wl * 1.7)) ** 2))
        g = 0.0
        if burn:
            rr = math.hypot(x - px, (y - py) * 1.15)
            g = math.exp(-((rr / 0.105) ** 2)) * (1.0 + 0.7 * fbm(x * 30, y * 30, 9.0))
        return (min(1.0, max(0.0, d / 0.10)), max(0.0, g), wet)

    x0, x1, y0, y1 = -L / 2 + 0.0005, L / 2 - 0.0005, -D / 2 + 0.0005, D / 2 - 0.0005
    grid(name + "_land", x0, x1, y0, y1, 300, 125, _coast_height, col, mat_coast_land(name + "_land"), land_mask, root)
    grid(name + "_sea", x0, x1, y0, y1, 150, 62, lambda x, y: SEA_Z, col, mat_coast_sea(name + "_sea"),
         lambda x, y, z: (min(1.0, max(0.0, (SEA_Z - _coast_height(x, y)) / 0.008)), 0.0, 0.0), root)

    # roads: along the island, from the pad back over a causeway to a hangar on the mainland
    zr = SEA_Z + 0.0046
    segs = []
    xs = [-0.58 + 0.04 * i for i in range(30)]
    for xa, xb in zip(xs, xs[1:]):
        segs.append(((xa, shore(xa) + 0.125, zr), (xb, shore(xb) + 0.125, zr), 0.0042))
    yl, _ = lagoon(px + 0.03)
    segs.append(((px + 0.03, py + 0.03, zr), (px + 0.03, yl + 0.075, zr), 0.0042))
    if second_pad:
        segs.append(((qx, qy + 0.02, zr), (qx, shore(qx) + 0.125, zr), 0.0036))
    P(bars(name + "_roads", segs, col, m["road"]), root)
    hx, hy = px + 0.03, yl + 0.085
    hz = _coast_height(hx, hy)
    P(e2f.box(name + "_hangar", (0.045, 0.026, 0.011), (hx + 0.03, hy + 0.012, hz + 0.0045), col, m["gray"], bevel=0.0005), root)
    P(e2f.box(name + "_hangar_roof", (0.047, 0.028, 0.0012), (hx + 0.03, hy + 0.012, hz + 0.0106), col, m["white"], bevel=0), root)
    rnd = random.Random(8)
    for i in range(9):
        bx = rnd.uniform(-0.55, 0.55)
        by = lagoon(bx)[0] + 0.075 + rnd.uniform(0.0, 0.03)
        if by > D / 2 - 0.02 or abs(bx - hx) < 0.08:
            continue
        s = rnd.uniform(0.008, 0.02)
        P(e2f.box(f"{name}_bldg{i}", (s, s * rnd.uniform(0.5, 0.9), rnd.uniform(0.003, 0.007)), (bx, by, _coast_height(bx, by) + 0.002), col, m["gray"] if i % 2 else m["white"], bevel=0.0004), root)

    out = {"root": root, "pad": None, "second": None, "pin": None, "lamp": None}
    pz = _coast_height(px, py) - 0.0022
    if pad:
        out["pad"] = pad_piece(col, (px, py, pz), pad, 0.0, root, name + "_pad")
    else:
        P(e2f.box(name + "_socket", (0.094, 0.082, 0.001), (px, py, pz + 0.0020), col, m["ink"], bevel=0), root)
    if second_pad:
        out["second"] = pad_piece(col, (qx, qy, _coast_height(qx, qy) - 0.0022), "plain", 0.0, root, name + "_pad2")
        if second_pad == "empty" and out["second"]["rocket"] is not None:
            for o in [out["second"]["rocket"]] + list(out["second"]["rocket"].children_recursive):
                o.hide_render = True
    if pin:
        out["pin"] = map_pin(col, (px + 0.026, py + 0.012, pz + 0.004), (10.0, 9.0), 0.062, 0.0056, root, name + "_pin")
    if lamp:
        base = (px + 0.26, D / 2 + FT + 0.05, 0.0)
        out["lamp"] = desk_lamp(col, base, (px + 0.11, py + 0.07, 0.25), (px - 0.005, py - 0.004, pz), lamp_power, 0.34, (1.0, 0.76, 0.50), 80.0, True, "lamp_paint", root, name + "_lamp", bulb=6.0)
    mw = root.matrix_world.copy()
    bpy.context.view_layer.update()
    mw = root.matrix_world
    out["pad_xyz"] = tuple(mw @ Vector((px, py, pz + 0.004)))
    out["second_xyz"] = tuple(mw @ Vector((qx, qy, pz + 0.004)))
    out["pin_head"] = tuple(mw @ Vector((px + 0.026 + 0.010, py + 0.012 - 0.011, pz + 0.004 + 0.066)))
    return out


# ----------------------------------------------------------------------------- Florida relief

FLORIDA = [(-87.60, 30.99), (-85.00, 31.00), (-84.86, 30.71), (-83.10, 30.63), (-82.22, 30.57), (-82.05, 30.36), (-82.02, 30.78), (-81.45, 30.71),
           (-81.40, 30.30), (-81.27, 29.80), (-81.05, 29.30), (-80.90, 29.00), (-80.72, 28.75), (-80.55, 28.52), (-80.53, 28.42), (-80.60, 28.30),
           (-80.58, 28.05), (-80.40, 27.60), (-80.25, 27.25), (-80.08, 26.95), (-80.03, 26.60), (-80.07, 26.20), (-80.12, 25.80), (-80.25, 25.50),
           (-80.38, 25.25), (-80.65, 25.15), (-81.08, 25.12), (-81.15, 25.35), (-81.35, 25.80), (-81.72, 25.95), (-81.82, 26.35), (-82.05, 26.50),
           (-82.20, 26.85), (-82.45, 27.20), (-82.57, 27.45), (-82.45, 27.65), (-82.40, 27.90), (-82.55, 27.97), (-82.62, 27.72), (-82.75, 27.72),
           (-82.85, 27.95), (-82.80, 28.25), (-82.68, 28.60), (-82.72, 28.95), (-83.02, 29.13), (-83.30, 29.45), (-83.55, 29.75), (-83.95, 30.05),
           (-84.30, 30.07), (-84.38, 29.92), (-84.80, 29.72), (-85.10, 29.63), (-85.38, 29.68), (-85.40, 29.92), (-85.70, 30.12), (-86.15, 30.33),
           (-86.60, 30.39), (-87.20, 30.33), (-87.52, 30.28), (-87.45, 30.50), (-87.60, 30.85)]
CAPE = (-80.58, 28.47)


def florida_relief(col, loc=(0, 0, 0), height=0.70, yaw=0.0, ring=0.22, glow=0.45, point=0.5, parent=None, name="florida"):
    """A relief model of Florida on a dark board (north is +Y), with one point of light at the Cape and a soft ring
    of light around it. `ring` is the ring's radius in meters on the model (0.1 m is about 110 km).
    Returns dict(root, ring=<empty: scale it to spread the ring>, glows=[strength sockets], light, cape (local))."""
    m = mats()
    root = root_at(name, loc, yaw, col, parent)
    k = height / 7.2
    kx = k * 0.88

    def xy(lon, lat):
        return ((lon + 83.8) * kx, (lat - 28.05) * k)

    cx, cy = xy(*CAPE)
    BW, BD, BT = 0.86, height + 0.06, 0.014
    ctrl = root_at(name + "_ring", (cx, cy, BT), 0.0, col, root)
    ctrl.scale = (ring, ring, ring)
    sea_mat, g1 = mat_ring(name + "_sea", (0.004, 0.011, 0.026), 0.26, ctrl, gain=0.30)
    land_mat, g2 = mat_ring(name + "_land", (0.115, 0.135, 0.085), 0.85, ctrl, bump=0.5)
    for g in (g1, g2):
        g.default_value = glow
    P(e2f.box(name + "_board", (BW, BD, BT), (0, 0, BT / 2), col, sea_mat, bevel=0), root)
    FT, FH = 0.016, 0.026
    for sy in (-1, 1):
        P(e2f.box(f"{name}_frame_x{sy}", (BW + 2 * FT, FT, FH), (0, sy * (BD + FT) / 2, FH / 2), col, m["frame"], bevel=0.0015), root)
    for sx in (-1, 1):
        P(e2f.box(f"{name}_frame_y{sx}", (BD, FT, FH), (sx * (BW + FT) / 2, 0, FH / 2), col, m["frame"], bevel=0.0015), root).rotation_euler = (0, 0, math.pi / 2)
    pts = [xy(lon, lat) for lon, lat in FLORIDA]
    slab(name + "_land", pts, BT - 0.001, BT + 0.007, col, land_mat, 0.0016, root)
    # a low central ridge, the lake and the string of islands at the tip
    ridge = [xy(lon, lat) for lon, lat in ((-82.6, 30.3), (-81.9, 30.2), (-81.5, 29.0), (-81.2, 27.9), (-81.2, 27.0), (-81.6, 27.2), (-82.0, 28.3), (-82.4, 29.3))]
    slab(name + "_ridge", ridge, BT + 0.006, BT + 0.0095, col, land_mat, 0.0016, root)
    lx, ly = xy(-80.83, 26.95)
    cyl(name + "_lake", 0.022, BT + 0.006, BT + 0.0073, col, sea_mat, loc=(lx, ly, 0), parent=root, seg=32)
    for i, (lon, lat) in enumerate(((-80.45, 25.05), (-80.75, 24.83), (-81.10, 24.70), (-81.45, 24.63), (-81.78, 24.56))):
        ix, iy = xy(lon, lat)
        cyl(f"{name}_key{i}", 0.0045, BT - 0.001, BT + 0.0045, col, land_mat, loc=(ix, iy, 0), parent=root, seg=12)
    bead, bead_strength = e2f.mat_emission(name + "_bead", (1.0, 0.72, 0.38), 40.0)
    ball(name + "_cape_light", 0.0032, (cx, cy, BT + 0.0085), col, bead, 16, root)
    li = bpy.data.lights.new(name + "_cape", "POINT")
    li.energy = point
    li.color = (1.0, 0.66, 0.34)
    li.shadow_soft_size = 0.004
    lo = P(e2f.link(bpy.data.objects.new(name + "_cape", li), col), root)
    lo.location = (cx, cy, BT + 0.030)
    return {"root": root, "ring": ctrl, "glows": [g1, g2, bead_strength], "light": lo, "cape": (cx, cy, BT + 0.008)}


# ----------------------------------------------------------------------------- desert diorama and test stand

DESERT_W, DESERT_D = 0.90, 0.60
STAND_XY = (0.03, -0.085)


def _desert_height(x, y):
    sx, sy = STAND_XY
    yy = y + 0.045 * math.sin(3.1 * x + 1.0) + 0.02 * math.sin(9.0 * x)
    rise = smoothstep(0.03, 0.27, yy)
    ridge = 1.0 - abs(fbm(x * 5.5, y * 5.5, 1.7, 4)) * 2.2
    far = 0.105 * rise * (0.35 + 0.65 * max(0.0, ridge)) + 0.05 * smoothstep(0.16, 0.29, yy)
    gully = 1.0 - min(1.0, abs(fbm(x * 17, y * 2.5, 8.0, 3)) * 5.0)   # ravines running down the slopes
    far += rise * (0.007 * fbm(x * 19, y * 19, 7.0, 4) - 0.011 * gully)
    rough = 0.0016 * fbm(x * 26, y * 26, 5.0, 3) * smoothstep(0.07, 0.16, math.hypot(x - sx, y - sy))
    # one low butte left of the stand, to break the horizon
    bx, by = x + 0.27, y - 0.05
    butte = 0.045 * smoothstep(0.085, 0.045, math.hypot(bx, by * 1.5) + 0.012 * fbm(x * 30, y * 30, 2.0, 3))
    return 0.020 + far + rough + butte


def test_stand(col, loc=(0, 0, 0), yaw=0.0, scorched=False, engine=True, lights=True, parent=None, name="stand"):
    """A lone engine test stand, about 0.2 m tall: two lattice towers, a deck across them, an engine hanging in
    the gap over a flame deflector, tanks, a blockhouse and two light masts. scorched=True blackens it, drops a
    tank and leaves the mount empty. Returns dict(root, engine, mount (local point), top)."""
    m = mats()
    rnd = random.Random(21)
    root = root_at(name, loc, yaw, col, parent)
    steel = m["soot"] if scorched else m["stand_steel"]
    conc = m["soot"] if scorched else m["concrete"]
    white = m["soot"] if scorched else m["white"]
    P(e2f.box(name + "_slab", (0.22, 0.14, 0.008), (0, 0, 0.004), col, conc, bevel=0.0008), root)
    TW, TH, SP = 0.017, 0.150, 0.052
    for sx in (-1, 1):
        cx = sx * SP
        P(lattice(f"{name}_tower{sx}", lambda z, cx=cx: [Vector((cx + a * TW, b * TW, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.008, TH, 0.0178, 0.0026, col, steel), root)
    DW, DD = 2 * SP + 2 * TW + 0.016, 2 * TW + 0.018
    P(e2f.box(name + "_deck", (DW, DD, 0.010), (0, 0, TH + 0.005), col, steel, bevel=0.0008), root)
    rails = []
    zt = TH + 0.010
    for sy in (-1, 1):
        rails.append(((-DW / 2, sy * DD / 2, zt + 0.009), (DW / 2, sy * DD / 2, zt + 0.009), 0.0009))
        for i in range(9):
            x = -DW / 2 + DW * i / 8
            rails.append(((x, sy * DD / 2, zt), (x, sy * DD / 2, zt + 0.009), 0.0009))
    for sx in (-1, 1):
        rails.append(((sx * DW / 2, -DD / 2, zt + 0.009), (sx * DW / 2, DD / 2, zt + 0.009), 0.0009))
    # zigzag stairs up the outside of the right tower
    xo = SP + TW + 0.004
    for i in range(8):
        za, zb = 0.008 + i * (TH - 0.008) / 8, 0.008 + (i + 1) * (TH - 0.008) / 8
        ya, yb = (-TW, TW) if i % 2 == 0 else (TW, -TW)
        rails.append(((xo, ya, za), (xo, yb, zb), 0.0016))
    P(bars(name + "_rails", rails, col, steel), root)
    # thrust mount under the deck, and the engine hanging from it
    mz = TH - 0.014
    tube(name + "_mount", 0.0085, 0.0145, mz, TH, col, m["dark_steel"] if not scorched else m["soot"], parent=root, seg=40)
    P(bars(name + "_mount_struts", [((sx * 0.013, sy * 0.013, mz + 0.002), (sx * (SP - TW), sy * TW, TH - 0.002), 0.0022) for sx in (-1, 1) for sy in (-1, 1)], col, steel), root)
    out = {"root": root, "engine": None, "mount": (0.0, 0.0, mz), "top": TH + 0.010}
    if engine and not scorched:
        eng = root_at(name + "_engine", (0, 0, mz), 0.0, col, root)
        cyl(name + "_powerhead", 0.0080, -0.015, 0.0, col, m["steel"], parent=eng, seg=24)
        for i, a in enumerate((35, 215)):
            pump = e2f.lathe(f"{name}_pump{i}", [(-0.008, 0), (-0.008, 0.0036), (0.008, 0.0036), (0.008, 0)], 14, col, [m["dark_steel"]])
            pump.location = (0.0095 * math.cos(rad(a)), 0.0095 * math.sin(rad(a)), -0.010)
            pump.rotation_euler = (0, rad(70), rad(a + 90))
            P(pump, eng)
        vlathe(name + "_bell", [(-0.014, 0.0), (-0.014, 0.0050), (-0.022, 0.0036), (-0.032, 0.0082), (-0.044, 0.0120), (-0.056, 0.0138), (-0.056, 0.0130), (-0.044, 0.0112), (-0.032, 0.0074), (-0.022, 0.0028), (-0.016, 0.0)],
               40, col, [m["copper"]], parent=eng)
        out["engine"] = eng
    # flame deflector: a curved chute that turns the flame toward the front (-Y)
    P(e2f.prism(name + "_deflector", [(-0.040, 0.008), (0.026, 0.008), (0.026, 0.060), (0.018, 0.060), (0.012, 0.036), (-0.004, 0.018), (-0.040, 0.012)], -0.022, 0.022, col, conc, bevel=0.0006), root)
    P(e2f.box(name + "_apron", (0.05, 0.05, 0.0008), (0, -0.064, 0.0084), col, m["soot"], bevel=0), root)
    # run tanks on the deck, pipes down to the engine, a mast
    pipes = []
    for i, sx in enumerate((-1, 1)):
        x = sx * SP
        if scorched and sx > 0:
            tk = e2f.lathe(name + "_tank_fallen", [(-0.022, 0), (-0.018, 0.010), (0.018, 0.010), (0.022, 0)], 24, col, [white])
            tk.location = (0.155, -0.035, 0.018)
            tk.rotation_euler = (0, rad(-6), rad(35))
            P(tk, root)
            continue
        vlathe(f"{name}_tank{i}", [(zt, 0.0), (zt, 0.011), (zt + 0.036, 0.011), (zt + 0.043, 0.007), (zt + 0.046, 0.0)], 24, col, [white], loc=(x, 0, 0), parent=root)
        pipes.append(((x * 0.75, 0.006, zt + 0.002), (x * 0.75, 0.006, mz - 0.002), 0.0016))
        pipes.append(((x * 0.75, 0.006, mz - 0.002), (sx * 0.006, 0.004, mz - 0.006), 0.0016))
    P(bars(name + "_pipes", pipes, col, m["soot"] if scorched else m["alu"]), root)
    if not scorched:
        rod(name + "_mast", (0.0, 0.0, zt), (0.0, 0.0, zt + 0.075), 0.0011, col, steel, root, seg=6)
        P(bars(name + "_hoist", [((-0.012, 0, zt + 0.022), (0.030, 0, zt + 0.022), 0.002), ((0.0, 0, zt + 0.022), (0.0, 0, zt), 0.002)], col, steel), root)
    # on the ground: two storage tanks, a blockhouse, two light masts
    for i in range(2):
        tk = e2f.lathe(f"{name}_store{i}", [(-0.040, 0), (-0.034, 0.010), (0.034, 0.010), (0.040, 0)], 24, col, [m["white"]])
        tk.location = (-0.185, 0.01 + i * 0.030, 0.016)
        tk.rotation_euler = (0, 0, rad(8))
        P(tk, root)
        for sx in (-0.02, 0.02):
            P(e2f.box(f"{name}_saddle{i}{sx}", (0.005, 0.016, 0.008), (-0.185 + sx, 0.01 + i * 0.030 + sx * 0.14, 0.004), col, m["concrete"], bevel=0.0004), root)
    P(e2f.box(name + "_blockhouse", (0.055, 0.036, 0.018), (0.215, 0.035, 0.009), col, m["concrete"], bevel=0.001), root)
    P(e2f.box(name + "_slit", (0.030, 0.001, 0.004), (0.215, 0.0165, 0.012), col, m["ink"], bevel=0), root)
    lamp_mat, lamp_strength = e2f.mat_emission(name + "_lamps", (1.0, 0.80, 0.52), 0.0 if scorched else 7.0)
    out["lamps"] = lamp_strength
    for i, (x, y) in enumerate(((-0.105, -0.062), (0.118, -0.058))):
        rod(f"{name}_lmast{i}", (x, y, 0.0), (x, y, 0.105), 0.0012, col, steel, root, seg=6)
        P(e2f.box(f"{name}_lhead{i}", (0.010, 0.003, 0.005), (x, y + 0.002, 0.106), col, lamp_mat if not scorched else m["soot"], bevel=0), root).rotation_euler = (rad(-35), 0, rad(-12 if i else 12))
        if lights and not scorched:
            P(spot(f"{name}_flood{i}", (x, y + 0.004, 0.105), (0, 0.0, 0.07), 0.07, angle=75, blend=0.7, color=(1.0, 0.80, 0.52), col=col, radius=0.004), root)
    if scorched:
        deb = []
        for _ in range(60):
            r = rnd.uniform(0.02, 0.22) * rnd.uniform(0.3, 1.0)
            a = rnd.uniform(0, 2 * math.pi)
            p = Vector((r * math.cos(a), r * math.sin(a) * 0.8 - 0.02, 0.0015))
            dv = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 0.4))).normalized() * rnd.uniform(0.004, 0.02)
            deb.append((p, p + dv, rnd.uniform(0.0009, 0.0024)))
        # a deck girder hanging down, and bent bars where the engine was
        deb.append(((0.02, -0.02, TH), (0.045, -0.05, TH - 0.07), 0.003))
        deb.append(((-0.01, 0.0, mz), (-0.02, -0.012, mz - 0.03), 0.002))
        P(bars(name + "_debris", deb, col, m["soot"]), root)
    return out


def desert_diorama(col, loc=(0, 0, 0), yaw=0.0, scorched=False, engine=True, backdrop=True, backdrop_glow=0.55, lights=True, parent=None, name="desert"):
    """A desert diorama at dusk, 0.9 x 0.6 m in a wooden frame: a dry flat with a dirt road, dry hills behind, a
    lone engine test stand, and a painted dusk sky on a card at the back. scorched=True is the stand after the
    explosion (blackened, mount empty, burnt ground).
    Returns dict(root, stand=<test_stand dict>, sky=<strength socket>, stand_xyz (world), front (world))."""
    m = mats()
    root = root_at(name, loc, yaw, col, parent)
    W, D = DESERT_W, DESERT_D
    sx, sy = STAND_XY
    P(e2f.box(name + "_board", (W, D, 0.012), (0, 0, 0.006), col, m["card"], bevel=0), root)
    FT, FH = 0.014, 0.036
    for s in (-1, 1):
        P(e2f.box(f"{name}_frame_x{s}", (W + 2 * FT, FT, FH), (0, s * (D + FT) / 2, FH / 2), col, m["frame"], bevel=0.0015), root)
        P(e2f.box(f"{name}_frame_y{s}", (D, FT, FH), (s * (W + FT) / 2, 0, FH / 2), col, m["frame"], bevel=0.0015), root).rotation_euler = (0, 0, math.pi / 2)

    def road_d(x, y):
        # a dirt road from the stand to the front left corner
        t = min(1.0, max(0.0, (sy - 0.05 - y) / 0.2))
        xr = sx + 0.02 - 0.30 * t * t - 0.02 * math.sin(t * 5)
        return abs(x - xr) if y < sy - 0.05 else 1.0

    def mask(x, y, z):
        g = 1.0 - smoothstep(0.004, 0.011, road_d(x, y))
        b = 0.0
        if scorched:
            rr = math.hypot(x - sx, (y - sy + 0.03) * 1.2)
            b = math.exp(-((rr / 0.16) ** 2)) * (0.8 + 0.5 * fbm(x * 22, y * 22, 4.0))
        return (min(1.0, max(0.0, (z - 0.020) / 0.11)), g, max(0.0, b))

    grid(name + "_ground", -W / 2 + 0.0005, W / 2 - 0.0005, -D / 2 + 0.0005, D / 2 - 0.0005, 240, 160, _desert_height, col, mat_desert(name + "_ground"), mask, root)
    stand = test_stand(col, (sx, sy, 0.0195), 0.0, scorched, engine, lights, root, name + "_stand")
    out = {"root": root, "stand": stand, "sky": None}
    if backdrop:
        BH, BW = 0.62, 1.9
        sky, strength = mat_gradient_emit(name + "_sky", [(0.10, (0.95, 0.30, 0.06)), (0.24, (0.80, 0.22, 0.10)), (0.40, (0.33, 0.10, 0.16)), (0.62, (0.06, 0.05, 0.14)), (0.95, (0.012, 0.016, 0.05))], BH, backdrop_glow)
        P(e2f.box(name + "_backdrop", (BW, 0.004, BH), (0, D / 2 + FT + 0.10, BH / 2 - 0.01), col, sky, bevel=0), root)
        out["sky"] = strength
    bpy.context.view_layer.update()
    mw = root.matrix_world
    out["stand_xyz"] = tuple(mw @ Vector((sx, sy, 0.02)))
    out["front"] = tuple(mw @ Vector((0, -D / 2 - FT, FH)))
    return out


# ----------------------------------------------------------------------------- dominoes and the valve


def domino(col, loc, h, pips=None, yaw=0.0, parent=None, name="domino"):
    """An ivory domino standing on end, its face toward local -X. pips = (top, bottom) or None for a blank one."""
    m = mats()
    r = root_at(name, loc, yaw, col, parent)
    w, t = 0.5 * h, 0.15 * h
    P(e2f.box(name + "_tile", (t, w, h), (0, 0, h / 2), col, m["ivory"], bevel=h * 0.018), r)
    P(e2f.box(name + "_line", (h * 0.006, w * 0.78, h * 0.012), (-t / 2, 0, h / 2), col, m["ink"], bevel=0), r)
    spots = {0: [], 1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)],
             5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
    if pips:
        for half, n in zip((1, -1), pips):
            for i, (py, pz) in enumerate(spots[n]):
                pip = e2f.lathe(f"{name}_pip{half}{i}", [(-h * 0.004, 0), (-h * 0.004, h * 0.036), (h * 0.004, h * 0.036), (h * 0.004, 0)], 20, col, [m["ink"]])
                pip.location = (-t / 2, py * w * 0.27, h / 2 + half * h * 0.25 + pz * h * 0.135)
                P(pip, r)
    return r


def domino_row(col, start=(0, 0, 0), n=11, h0=0.034, h1=0.40, gap=0.62, yaw=0.0, faces=((6, 3), (5, 2)), parent=None, name="dominoes"):
    """A row of dominoes along local +X that grow from h0 to h1; the first and last len(faces) carry pips, the
    middle ones are blank. Returns dict(root, dominoes=[roots], end (local x just past the last), heights)."""
    root = root_at(name, start, yaw, col, parent)
    k = (h1 / h0) ** (1 / (n - 1))
    x = 0.0
    out = {"root": root, "dominoes": [], "heights": []}
    for i in range(n):
        h = h0 * k ** i
        pips = faces[i] if i < len(faces) else faces[n - 1 - i] if n - 1 - i < len(faces) else None
        x += 0.075 * h
        out["dominoes"].append(domino(col, (x, 0, 0), h, pips, 0.0, root, f"{name}_{i}"))
        out["heights"].append(h)
        x += 0.075 * h + gap * h
    out["end"] = x
    return out


def valve(col, loc=(0, 0, 0), size=1.0, yaw=0.0, parent=None, name="valve"):
    """A tiny brass valve with a red handwheel, about 4 cm long at size 1, on a short pipe stub."""
    m = mats()
    r = root_at(name, loc, yaw, col, parent)
    r.scale = (size, size, size)
    z = 0.011
    body = e2f.lathe(name + "_pipe", [(-0.021, 0), (-0.021, 0.0095), (-0.017, 0.0095), (-0.017, 0.0058), (-0.008, 0.0058), (-0.006, 0.0085), (0.006, 0.0085), (0.008, 0.0058), (0.017, 0.0058), (0.017, 0.0095), (0.021, 0.0095), (0.021, 0)], 32, col, [m["brass"]])
    body.location = (0, 0, z)
    P(body, r)
    vlathe(name + "_bonnet", [(z + 0.006, 0.0), (z + 0.006, 0.0055), (z + 0.016, 0.0045), (z + 0.016, 0.0065), (z + 0.019, 0.0065), (z + 0.019, 0.002), (z + 0.027, 0.002), (z + 0.027, 0.0)], 24, col, [m["brass"]], parent=r)
    tube(name + "_wheel", 0.0105, 0.0135, z + 0.0245, z + 0.0275, col, m["pin_red"], parent=r, seg=40)
    P(bars(name + "_spokes", [((-0.011, 0, z + 0.026), (0.011, 0, z + 0.026), 0.0018), ((0, -0.011, z + 0.026), (0, 0.011, z + 0.026), 0.0018)], col, m["pin_red"]), r)
    return r


# ----------------------------------------------------------------------------- money, tokens, bolts


def money_stack(col, loc=(0, 0, 0), wide=3, deep=2, high=7, yaw=0.0, parent=None, name="money"):
    """A heavy stack of bank-wrapped bricks of plain paper (no printing). Returns dict(root, top)."""
    m = mats()
    rnd = random.Random(4)
    root = root_at(name, loc, yaw, col, parent)
    BL, BW, BH = 0.156, 0.068, 0.016
    for k in range(high):
        for i in range(wide):
            for j in range(deep):
                if k == high - 1 and i == wide - 1 and j == 0:
                    continue  # one brick short on the top layer
                b = root_at(f"{name}_b{k}{i}{j}", ((i - (wide - 1) / 2) * (BW + 0.003) + rnd.uniform(-0.0015, 0.0015), (j - (deep - 1) / 2) * (BL + 0.003) + rnd.uniform(-0.002, 0.002), k * (BH + 0.0006)), rnd.uniform(-1.5, 1.5), col, root)
                P(e2f.box(b.name + "_paper", (BW, BL, BH), (0, 0, BH / 2), col, m["money"], bevel=0.0009), b)
                P(e2f.box(b.name + "_band", (BW + 0.0008, 0.032, BH + 0.0008), (0, 0, BH / 2), col, m["band"], bevel=0.0004), b)
                P(e2f.box(b.name + "_stripe", (BW + 0.0012, 0.006, BH + 0.0012), (0, 0, BH / 2), col, m["band_stripe"], bevel=0), b)
    return {"root": root, "top": high * (BH + 0.0006)}


def token_tray(col, loc=(0, 0, 0), n=14, rows=2, yaw=0.0, parent=None, name="tokens"):
    """A long wooden tray of small turned rocket tokens. Returns dict(root, tokens=[objects])."""
    m = mats()
    root = root_at(name, loc, yaw, col, parent)
    step = 0.034
    L, D = n * step + 0.03, rows * 0.036 + 0.024
    P(e2f.box(name + "_tray", (L, D, 0.006), (0, 0, 0.003), col, m["beech"], bevel=0.001), root)
    for sy in (-1, 1):
        P(e2f.box(f"{name}_rim_x{sy}", (L, 0.006, 0.014), (0, sy * (D - 0.006) / 2, 0.007), col, m["beech"], bevel=0.001), root)
    for sx in (-1, 1):
        P(e2f.box(f"{name}_rim_y{sx}", (0.006, D - 0.012, 0.014), (sx * (L - 0.006) / 2, 0, 0.007), col, m["beech"], bevel=0.001), root)
    prof = [(0, 0), (0, 0.0062), (0.002, 0.0056), (0.006, 0.0056), (0.024, 0.0056), (0.0245, 0.0060), (0.030, 0.0060), (0.036, 0.0048), (0.041, 0.0022), (0.043, 0.0)]
    toks = []
    for j in range(rows):
        for i in range(n):
            toks.append(vlathe(f"{name}_t{j}_{i}", prof, 20, col, [m["white"], m["dark"]], [1, 1, 1, 0, 1, 0, 0, 0, 0, 0],
                               loc=((i - (n - 1) / 2) * step, (j - (rows - 1) / 2) * 0.036, 0.006), parent=root))
    return {"root": root, "tokens": toks}


def base_bolts(col, loc=(0, 0, 0), radius=0.19, n=4, tag_text=None, parent=None, name="bolts"):
    """Brass angle brackets with hex bolts that hold a model's base down to the table, and a paper tag tied to
    the front bolt. Returns dict(root, tag)."""
    m = mats()
    root = root_at(name, loc, 0.0, col, parent)
    out = {"root": root, "tag": None}
    for k in range(n):
        a = rad(-90 + 360 * k / n)
        b = root_at(f"{name}_{k}", (radius * math.cos(a), radius * math.sin(a), 0), math.degrees(a) + 90, col, root)
        P(e2f.box(b.name + "_foot", (0.05, 0.03, 0.004), (0, -0.015, 0.002), col, m["brass"], bevel=0.0008), b)
        P(e2f.box(b.name + "_up", (0.05, 0.004, 0.03), (0, 0.002, 0.015), col, m["brass"], bevel=0.0008), b)
        hx = e2f.lathe(b.name + "_hex", [(0.004, 0), (0.004, 0.009), (0.010, 0.009), (0.010, 0)], 6, col, [m["steel"]], smooth_angle=20)
        hx.rotation_euler = (0, -math.pi / 2, 0)
        hx.location = (0, -0.016, 0)
        P(hx, b)
        cyl(b.name + "_washer", 0.012, 0.004, 0.005, col, m["steel"], loc=(0, -0.016, 0), parent=b, seg=20)
    if tag_text:
        out["tag"] = tag(col, tag_text, (0.055, -radius - 0.03, 0.0), 0.12, 0.062, "paper", -8.0, 18.0, root, name + "_tag")
        string(name + "_string", (0.0, -radius - 0.016, 0.008), (0.055 - 0.052, -radius - 0.03 - 0.008, 0.028), col, m["string"], 0.004, 0.0006, root)
    return out


# ----------------------------------------------------------------------------- dressing: the tidy things on the table and in the room
# (paint_jar and brush_cup are the old workshop dressing; table.py no longer uses them)


def storage_box(col, loc, size=(0.30, 0.22, 0.12), mat="white_coat", lid=True, yaw=0.0, parent=None, name="box"):
    """A plain lidded storage box standing on `loc` (the middle of its underside)."""
    m = mats()
    w, d, h = size
    r = root_at(name, loc, yaw, col, parent)
    P(e2f.box(name + "_body", (w, d, h), (0, 0, h / 2), col, m[mat], bevel=0.003), r)
    if lid:
        P(e2f.box(name + "_lid", (w + 0.008, d + 0.008, 0.022), (0, 0, h - 0.011), col, m[mat], bevel=0.003), r)
        P(e2f.box(name + "_label", (min(0.09, w * 0.4), 0.0008, 0.030), (0, -d / 2 - 0.0005, h * 0.45), col, m["white_paper"], bevel=0), r)
    return r


def binder_row(col, loc, n=4, mats_=("box_gray", "box_blue", "white_coat"), size=(0.068, 0.26, 0.31), parent=None, name="binders"):
    """A row of upright binders along +X starting at `loc` (the front left corner of the first one's underside)."""
    m = mats()
    w, d, h = size
    r = root_at(name, loc, 0.0, col, parent)
    for i in range(n):
        P(e2f.box(f"{name}_{i}", (w - 0.004, d, h), (w * (i + 0.5), d / 2, h / 2), col, m[mats_[i % len(mats_)]], bevel=0.002), r)
        P(e2f.box(f"{name}_{i}_label", (w * 0.55, 0.0008, 0.085), (w * (i + 0.5), -0.0005, h * 0.66), col, m["white_paper"], bevel=0), r)
    return r


def book_stack(col, loc, yaw=0.0, parent=None, name="books"):
    """Three light books lying squared on top of each other."""
    m = mats()
    r = root_at(name, loc, yaw, col, parent)
    z = 0.0
    for i, (w, d, h, c) in enumerate(((0.27, 0.20, 0.032, "box_gray"), (0.26, 0.195, 0.024, "box_blue"), (0.24, 0.18, 0.020, "white_coat"))):
        P(e2f.box(f"{name}_{i}", (w, d, h), (0, 0, z + h / 2), col, m[c], bevel=0.002), r)
        z += h
    return r


def pen_cup(col, loc, parent=None, name="pen_cup"):
    """A gray concrete cup with four pens (as on the desk of the DESK set)."""
    m = mats()
    loc = Vector(loc)
    vlathe(name + "_body", [(0.0, 0.0), (0.0, 0.040), (0.100, 0.040), (0.100, 0.037), (0.004, 0.037), (0.004, 0.0)], 32, col, [m["cup_gray"]], loc=loc, parent=parent)
    for i, (a, lean, c) in enumerate(((20, 0.022, "matte_black"), (140, 0.026, "alu"), (250, 0.020, "pin_red"), (320, 0.028, "white_coat"))):
        dx, dy = math.cos(rad(a)), math.sin(rad(a))
        rod(f"{name}_pen{i}", loc + Vector((-dx * 0.012, -dy * 0.012, 0.006)), loc + Vector((dx * lean, dy * lean, 0.150 + 0.01 * i)), 0.0038, col, m[c], parent, seg=8)


def drawer_unit(col, loc, size=(0.30, 0.18, 0.16), parent=None, name="chest"):
    """A small white desktop drawer unit with three flat fronts and slim black pulls."""
    m = mats()
    w, d, h = size
    r = root_at(name, loc, 0.0, col, parent)
    P(e2f.box(name, (w, d, h), (0, 0, h / 2), col, m["white_coat"], bevel=0.003), r)
    for i in range(3):
        z = h * (i + 0.5) / 3
        P(e2f.box(f"{name}_drawer{i}", (w - 0.016, 0.004, h / 3 - 0.008), (0, -d / 2 - 0.002, z), col, m["white_coat"], bevel=0.001), r)
        P(e2f.box(f"{name}_pull{i}", (0.07, 0.006, 0.004), (0, -d / 2 - 0.007, z + 0.012), col, m["matte_black"], bevel=0.001), r)
    return r


def drawing_tubes(col, loc, n=2, length=0.42, parent=None, name="tubes"):
    """White drawing tubes lying side by side, parallel to the table's back edge, with black end caps."""
    m = mats()
    r = root_at(name, loc, 0.0, col, parent)
    for i in range(n):
        y = -i * 0.062
        t = e2f.lathe(f"{name}_{i}", [(0, 0), (0, 0.028), (length, 0.028), (length, 0)], 24, col, [m["white_coat"]])
        t.location = (-length / 2, y, 0.028)
        P(t, r)
        for sx in (-1, 1):
            c = e2f.lathe(f"{name}_{i}_cap{sx}", [(0, 0), (0, 0.0295), (0.022, 0.0295), (0.022, 0)], 24, col, [m["matte_black"]])
            c.location = (sx * length / 2 - (0.022 if sx > 0 else 0.0), y, 0.028)
            P(c, r)
    return r


def potted_plant(col, loc, size=1.0, seed=3, parent=None, name="plant"):
    """A small plant with upright leaves in a white pot (as on the desk of the DESK set); about 0.3 m tall at size 1."""
    m = mats()
    rnd = random.Random(seed)
    r = root_at(name, loc, 0.0, col, parent)
    r.scale = (size, size, size)
    vlathe(name + "_pot", [(0.0, 0.0), (0.0, 0.040), (0.004, 0.043), (0.090, 0.052), (0.090, 0.047), (0.078, 0.0465), (0.078, 0.0)], 48, col, [m["white_coat"]], parent=r)
    cyl(name + "_soil", 0.0468, 0.070, 0.0785, col, m["card"], parent=r, seg=32)
    for i in range(11):
        a = rad(i * 137.5)
        rr = 0.006 + 0.0030 * i
        h, wl, lean = rnd.uniform(0.13, 0.25) * (1.0 - 0.03 * i), rnd.uniform(0.024, 0.034), 4.0 + 2.6 * i + rnd.uniform(-3, 3)
        outline = [(-wl * 0.30, 0.0), (-wl * 0.50, h * 0.30), (-wl * 0.42, h * 0.70), (-wl * 0.16, h * 0.94), (0.0, h),
                   (wl * 0.16, h * 0.94), (wl * 0.42, h * 0.70), (wl * 0.50, h * 0.30), (wl * 0.30, 0.0)]
        e = root_at(f"{name}_leaf{i}", (rr * math.cos(a), rr * math.sin(a), 0.076), 0.0, col, r)
        e.rotation_euler = (rad(90 - lean), 0, a - math.pi / 2)
        slab(f"{name}_blade{i}", outline, 0.0, 0.0012, col, m["leaf"], 0.0, e)
    return r


def shelf_rocket(col, loc, height=0.45, parent=None, name="shelf_rocket"):
    """A plain white display rocket on a small gray foot, for the shelves at the back of the room (it goes soft)."""
    m = mats()
    r = root_at(name, loc, 0.0, col, parent)
    h, rr = height, height * 0.040
    cyl(name + "_foot", rr * 2.6, 0.0, 0.014, col, m["walnut"], parent=r, seg=32)
    vlathe(name + "_body", [(0.014, 0), (0.014, rr), (h * 0.62, rr), (h * 0.64, rr * 1.12), (h * 0.80, rr * 1.12), (h * 0.93, rr * 0.75), (h, 0)], 32, col, [m["white"]], parent=r)
    tube(name + "_band", rr * 1.01, rr * 1.03, h * 0.10, h * 0.16, col, m["box_dark"], parent=r, seg=32)
    return r


def shelf_globe(col, loc, radius=0.12, parent=None, name="shelf_globe"):
    """A matte desk globe on a short aluminum stem (made-up continents, as the DESK set's globe)."""
    m = mats()
    g = _cache.get("globe")
    try:
        g.name
    except (AttributeError, ReferenceError):
        g = _cache["globe"] = dp.mat_globe("table_globe")
    r = root_at(name, loc, 0.0, col, parent)
    cyl(name + "_foot", radius * 0.55, 0.0, 0.012, col, m["alu"], parent=r, seg=32, r1=radius * 0.45)
    cyl(name + "_stem", 0.008, 0.012, radius * 0.5, col, m["alu"], parent=r, seg=12)
    b = ball(name + "_ball", radius, (0, 0, radius * 1.45), col, g, 48, r)
    b.rotation_euler = (0, rad(66), rad(20))
    return r


# ----------------------------------------------------------------------------- the old workshop dressing


def paint_jar(col, loc, color, parent=None, name="jar", r=0.016, h=0.036):
    m = mats()
    paint = e2f.mat_plain(name + "_paint", color, rough=0.12, **{"Coat Weight": 1.0})
    vlathe(name + "_body", [(0, 0), (0, r), (h * 0.78, r), (h * 0.86, r * 0.8), (h * 0.86, 0)], 24, col, [paint], loc=loc, parent=parent)
    vlathe(name + "_lid", [(h * 0.86, 0), (h * 0.86, r * 0.86), (h, r * 0.86), (h, 0)], 24, col, [m["dark_steel"]], loc=loc, parent=parent)


def brush_cup(col, loc, parent=None, name="cup", seed=0):
    m = mats()
    rnd = random.Random(seed)
    loc = Vector(loc)
    vlathe(name + "_cup", [(0, 0), (0, 0.034), (0.095, 0.040), (0.095, 0.037), (0.004, 0.031), (0.004, 0)], 32, col, [m["gray"]], loc=loc, parent=parent)
    handles = [m["oxide"], m["navy"], m["walnut"], m["beech"]]
    for i in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        foot = loc + Vector((0.012 * math.cos(a), 0.012 * math.sin(a), 0.006))
        tip = loc + Vector((0.034 * math.cos(a + 2.6), 0.034 * math.sin(a + 2.6), rnd.uniform(0.17, 0.23)))
        d = (tip - foot).normalized()
        rod(f"{name}_handle{i}", foot, tip - d * 0.035, 0.0028, col, handles[i % 4], parent, seg=8)
        rod(f"{name}_ferrule{i}", tip - d * 0.035, tip - d * 0.016, 0.0030, col, m["alu"], parent, seg=8)
        br = e2f.lathe(f"{name}_bristle{i}", [(0, 0), (0, 0.0030), (0.008, 0.0034), (0.018, 0.0)], 8, col, [m["card"]])
        br.location = tip - d * 0.016
        br.rotation_euler = d.to_track_quat("X", "Z").to_euler()
        P(br, parent)
