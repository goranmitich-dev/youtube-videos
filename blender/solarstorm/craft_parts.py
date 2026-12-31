"""Solar Superstorm (video 16): the building blocks of the spacecraft in craft.py (materials, foil blankets, solar
wings, trusses, dishes, tubes, thrusters). craft.py is the file chapters import; its docstring has the public API.

Every mesh here carries the same material list (mats()["list"]), so parts are addressed by the slot numbers below.
All sizes are meters in the model's own space (textures use object coordinates, so a scaled model keeps its look).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import pad as P  # noqa: E402  (New Glenn's pad.py: the Geo mesh collector)

GOLD, BLACK, WHITE, METAL, DARK, SILVER, LENS, CELLS, BACK, MIRROR, AMBER, HOLE = range(12)
SLOTS = ("gold", "black", "white", "metal", "dark", "silver", "lens", "cells", "back", "mirror", "amber", "hole")


# ----------------------------------------------------------------------------- shader helpers


def value(nd, name, v=0.0):
    """A named Value node (key it with seq.val_keys(material, name, ...)); returns its socket."""
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def sep(nd, vec):
    n = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(vec, n.inputs[0])
    return n.outputs


def comb(nd, x=0.0, y=0.0, z=0.0):
    n = nd.new("ShaderNodeCombineXYZ", inputs={"X": x, "Y": y, "Z": z})
    return n.outputs[0]


def seam_mask(nd, coord, pitch, width, offset=0.0):
    """1 on a line `width` wide every `pitch` meters along a coordinate."""
    fr = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", coord, offset), pitch))
    return nd.math("LESS_THAN", nd.math("MINIMUM", fr, nd.math("SUBTRACT", 1.0, fr)), 0.5 * width / pitch)


def emit_over(name, transparent=True):
    """An additive glow material: returns (mat, nd, emission node). Set its Color and Strength."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    em = nd.new("ShaderNodeEmission")
    add = nd.new("ShaderNodeAddShader")
    tr = nd.new("ShaderNodeBsdfTransparent")
    nd.l.new(em.outputs[0], add.inputs[0])
    nd.l.new(tr.outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], out.inputs["Surface"])
    return mat, nd, em


def glow_only(o):
    """A glow shell: seen by the camera only, no shadows, no light on its neighbors."""
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(o, a, False)
    return o


# ----------------------------------------------------------------------------- materials


def mat_foil(name, color, old=(0.16, 0.085, 0.035), rough=0.24, weathered=0.0, size=1.0):
    """Crinkled metallized film: sharp creases over the crumpled mesh, tape seams; "weathered" dulls and browns it."""
    mat, nd, bsdf = e2f.material(name, Metallic=1.0)
    w = value(nd, "weathered", weathered)
    co = e2f.object_coords(nd)
    warp = nd.new("ShaderNodeTexNoise", inputs={"Scale": 3.0 / size, "Detail": 2.0})
    nd.l.new(co, warp.inputs["Vector"])
    mx = nd.new("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nd.l.new(warp.outputs["Color"], mx.inputs[0])
    mx.inputs[1].default_value = (0.12 * size,) * 3
    nd.l.new(co, mx.inputs[2])
    h = None
    for sc, amt in ((8.0, 1.0), (21.0, 0.42)):
        vo = nd.new("ShaderNodeTexVoronoi", feature="F1", inputs={"Scale": sc / size})
        nd.l.new(mx.outputs[0], vo.inputs["Vector"])
        t = nd.math("MULTIPLY", vo.outputs["Distance"], amt)
        h = t if h is None else nd.math("ADD", h, t)
    blot = nd.ramp(nd.noise(1.7 / size, 6.0, 0.62, co), [(0.36, e2f.gray(0)), (0.66, e2f.gray(1))])
    age = nd.math("MULTIPLY", w, nd.math("ADD", 0.45, nd.math("MULTIPLY", blot, 0.5)), clamp=True)
    tone = nd.mix(nd.math("MULTIPLY", blot, 0.25), e2f.rgba(*color), e2f.rgba(*(c * 0.72 for c in color)))
    nd.set(bsdf, "Base Color", nd.mix(age, tone, e2f.rgba(*old)))
    nd.set(bsdf, "Roughness", nd.math("ADD", nd.math("ADD", rough, nd.math("MULTIPLY", blot, 0.08)), nd.math("MULTIPLY", age, 0.30)))
    nd.set(bsdf, "Metallic", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", age, 0.45)))
    nd.set(bsdf, "Normal", nd.bump(h, strength=0.55, distance=0.035 * size))
    return mat


def mat_white(name, color=(0.66, 0.67, 0.68), pitch=0.62, weathered=0.0, rough=0.42):
    """White thermal paint on panels: fine joints, faint soot; it yellows with "weathered"."""
    mat, nd, bsdf = e2f.material(name)
    w = value(nd, "weathered", weathered)
    co = e2f.object_coords(nd)
    s = sep(nd, co)
    seam = nd.math("MAXIMUM", seam_mask(nd, s["X"], pitch, pitch * 0.010, 0.137 * pitch), seam_mask(nd, s["Y"], pitch * 0.8, pitch * 0.010, 0.211 * pitch))
    seam = nd.math("MAXIMUM", seam, seam_mask(nd, s["Z"], pitch, pitch * 0.010, 0.173 * pitch))
    n1 = nd.noise(1.6 / pitch, 7.0, 0.62, co)
    n2 = nd.ramp(nd.noise(5.0 / pitch, 6.0, 0.65, co), [(0.50, e2f.gray(0)), (0.78, e2f.gray(1))])
    base = nd.mix(nd.math("MULTIPLY", n1, 0.22), e2f.rgba(*color), e2f.rgba(*(c * 0.70 for c in color)))
    age = nd.math("MULTIPLY", w, nd.math("ADD", 0.52, nd.math("MULTIPLY", n2, 0.48)), clamp=True)
    base = nd.mix(age, base, e2f.rgba(0.27, 0.175, 0.085))
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", seam, 0.75), base, e2f.gray(0.07)))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", n1, 0.18)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("SUBTRACT", nd.math("MULTIPLY", n1, 0.10), seam), strength=0.30, distance=0.006 * pitch))
    return mat


def mat_cells(name="craft_cells", cw=0.075, ch=0.075, color=(0.010, 0.028, 0.105), gap=0.0045, weathered=0.0, cylinder=0.0):
    """Solar cells: clipped corners, silver bus lines, each cell a slightly different blue and tilt. Uses the
    object's own X and Y (or, with cylinder=radius, the angle round Z and the height)."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": 1.0, "Coat Roughness": 0.07})
    w = value(nd, "weathered", weathered)
    s = sep(nd, e2f.object_coords(nd))
    if cylinder:
        u, v = nd.math("MULTIPLY", nd.math("ARCTAN2", s["Y"], s["X"]), cylinder), s["Z"]
    else:
        u, v = s["X"], s["Y"]
    cu, cv = nd.math("DIVIDE", u, cw), nd.math("DIVIDE", v, ch)
    fu, fv = nd.math("FRACT", cu), nd.math("FRACT", cv)
    au = nd.math("ABSOLUTE", nd.math("SUBTRACT", fu, 0.5))
    av = nd.math("ABSOLUTE", nd.math("SUBTRACT", fv, 0.5))
    g = nd.math("MAXIMUM", nd.math("GREATER_THAN", au, 0.5 - 0.5 * gap / cw), nd.math("GREATER_THAN", av, 0.5 - 0.5 * gap / ch))
    g = nd.math("MAXIMUM", g, nd.math("GREATER_THAN", nd.math("ADD", au, av), 0.90))
    bus = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", au, 0.18)), 0.016)
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    nd.l.new(comb(nd, nd.math("FLOOR", cu), nd.math("FLOOR", cv)), wn.inputs["Vector"])
    r = wn.outputs["Value"]
    cell = nd.mix(r, e2f.rgba(*color), e2f.rgba(*(c * 1.75 for c in color)))
    dead = nd.math("GREATER_THAN", nd.math("ADD", r, nd.math("MULTIPLY", w, 0.10)), 1.0)
    cell = nd.mix(nd.math("MULTIPLY", w, 0.55), cell, e2f.rgba(0.040, 0.034, 0.040))
    cell = nd.mix(dead, cell, e2f.gray(0.012))
    col = nd.mix(nd.math("MULTIPLY", bus, 0.55), cell, e2f.rgba(0.30, 0.33, 0.38))
    nd.set(bsdf, "Base Color", nd.mix(g, col, nd.mix(w, e2f.rgba(0.26, 0.27, 0.28), e2f.rgba(0.17, 0.13, 0.09))))
    nd.set(bsdf, "Roughness", 0.34)
    nd.set(bsdf, "Coat Weight", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", g, 0.8)))
    # a tiny random tilt per cell: neighbors catch the Sun one after the other
    geo = nd.new("ShaderNodeNewGeometry")
    tl = nd.new("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nd.l.new(wn.outputs["Color"], tl.inputs[0])
    tl.inputs[1].default_value = (0.016, 0.016, 0.016)
    tl.inputs[2].default_value = (-0.008, -0.008, -0.008)
    ad = nd.new("ShaderNodeVectorMath", operation="ADD")
    nd.l.new(geo.outputs["Normal"], ad.inputs[0])
    nd.l.new(tl.outputs[0], ad.inputs[1])
    nm = nd.new("ShaderNodeVectorMath", operation="NORMALIZE")
    nd.l.new(ad.outputs[0], nm.inputs[0])
    nd.l.new(nm.outputs[0], bsdf.inputs["Normal"])
    nd.l.new(nm.outputs[0], bsdf.inputs["Coat Normal"])
    return mat


def mat_mirror(name="craft_mirror", tile=0.04):
    """Radiator tiles: small second-surface mirrors on white."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": 1.0, "Coat Roughness": 0.05, "Metallic": 0.35})
    s = sep(nd, e2f.object_coords(nd))
    m = nd.math("MAXIMUM", nd.math("MAXIMUM", seam_mask(nd, s["X"], tile, tile * 0.05, 0.003), seam_mask(nd, s["Y"], tile, tile * 0.05, 0.003)),
                seam_mask(nd, s["Z"], tile, tile * 0.05, 0.003))
    nd.set(bsdf, "Base Color", nd.mix(m, e2f.rgba(0.62, 0.65, 0.70), e2f.gray(0.25)))
    nd.set(bsdf, "Roughness", 0.22)
    return mat


def mats(weathered=0.0, tag="craft", cell=0.075, foil=(0.86, 0.53, 0.17), pitch=0.62, size=1.0):
    """Every material of one craft: {slot name: material} plus "list" (in slot order) and "aging" (those that have
    a Value node "weathered")."""
    M = {
        "gold": mat_foil(f"{tag}_gold", foil, weathered=weathered, size=size),
        "black": mat_foil(f"{tag}_black", (0.055, 0.055, 0.062), old=(0.050, 0.044, 0.038), rough=0.34, weathered=weathered, size=size),
        "white": mat_white(f"{tag}_white", weathered=weathered, pitch=pitch),
        "metal": e2f.mat_metal(f"{tag}_metal", (0.56, 0.56, 0.57), rough=0.36, aniso=0.0),
        "dark": e2f.mat_plain(f"{tag}_dark", (0.030, 0.031, 0.034), rough=0.45),
        "silver": mat_foil(f"{tag}_silver", (0.72, 0.73, 0.76), old=(0.30, 0.26, 0.20), rough=0.26, weathered=weathered, size=size),
        "lens": e2f.mat_plain(f"{tag}_lens", (0.006, 0.008, 0.016), rough=0.05, **{"Coat Weight": 1.0, "Coat Roughness": 0.02}),
        "cells": mat_cells(f"{tag}_cells", cw=cell, ch=cell, gap=cell * 0.06, weathered=weathered),
        "back": mat_white(f"{tag}_back", (0.40, 0.40, 0.39), pitch=0.9, weathered=weathered, rough=0.55),
        "mirror": mat_mirror(f"{tag}_mirror"),
        "amber": e2f.mat_plain(f"{tag}_amber", (0.42, 0.17, 0.035), rough=0.30, metallic=0.35),
        "hole": e2f.mat_plain(f"{tag}_hole", (0.004, 0.004, 0.005), rough=0.9),
    }
    M["list"] = [M[s] for s in SLOTS]
    M["aging"] = [M[s] for s in ("gold", "black", "white", "silver", "cells", "back")]
    return M


# ----------------------------------------------------------------------------- meshes


class Kit:
    """One model under construction: its collection, root, materials and a Geo per call."""

    def __init__(self, col, name, M):
        self.col, self.name, self.M = col, name, M
        self.root = e2f.empty(name, (0, 0, 0), col)
        self.objects = []
        self.rnd = random.Random(name)

    def own(self, o, parent=None, loc=None, rot=None):
        o.parent = parent or self.root
        if loc is not None:
            o.location = loc
        if rot is not None:
            o.rotation_euler = rot
        self.objects.append(o)
        return o

    def geo(self, g, name, parent=None, bevel=0.0, smooth=True, angle=40, loc=None, rot=None, recalc=True):
        o = g.finish(f"{self.name}_{name}", self.col, self.M["list"], smooth=smooth, angle=angle, recalc=recalc)
        if bevel:
            m = o.modifiers.new("Bevel", "BEVEL")
            m.width, m.segments, m.limit_method, m.angle_limit = bevel, 2, "ANGLE", math.radians(50)
        return self.own(o, parent, loc, rot)

    def lathe(self, name, prof, mat, parent=None, loc=None, rot=None, n=64, bevel=0.0, edge_mats=None):
        o = e2f.lathe(f"{self.name}_{name}", prof, n, self.col, self.M["list"], bevel=bevel, edge_mats=edge_mats or [mat] * len(prof))
        return self.own(o, parent, loc, rot)

    def pivot(self, name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
        e = e2f.empty(f"{self.name}_{name}", loc, self.col)
        e.rotation_euler = rot
        e.parent = parent or self.root
        return e


def aim(direction, track="X"):
    """Euler angles that turn local +X (or `track`) to a direction."""
    return Vector(direction).to_track_quat(track, "Z" if track != "Z" else "Y").to_euler()


def foil_patch(g, p0, p1, p2, p3, mat, rnd, cell=0.07, amp=0.011, puff=0.02):
    """A crumpled, slightly puffed foil sheet on the quad (counterclockwise from outside); its edges stay straight."""
    p0, p1, p2, p3 = (Vector(p) for p in (p0, p1, p2, p3))
    lu, lv = (p1 - p0).length, (p3 - p0).length
    nu, nv = max(2, min(64, round(lu / cell))), max(2, min(64, round(lv / cell)))
    n = (p1 - p0).cross(p3 - p0).normalized()
    vs = []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv
            inside = 0 < i < nu and 0 < j < nv
            h = 0.0
            if inside:
                u += rnd.uniform(-0.36, 0.36) / nu
                v += rnd.uniform(-0.36, 0.36) / nv
                h = puff * math.sqrt(max(0.0, math.sin(math.pi * u) * math.sin(math.pi * v))) + amp * rnd.uniform(-1, 1)
            vs.append(tuple(p0.lerp(p1, u).lerp(p3.lerp(p2, u), v) + n * h))
    fs = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            b, c, d = a + 1, a + nu + 2, a + nu + 1
            fs += [(a, b, c), (a, c, d)] if rnd.random() < 0.5 else [(a, b, d), (b, c, d)]
    g.add(vs, fs, mat)


def foil_box(g, c, size, mat, rnd, cell=0.07, amp=0.011, puff=0.02, skip=""):
    """A box wrapped in foil; skip some of its faces with letters: x X y Y z Z (lower case = the minus side)."""
    cx, cy, cz = c
    hx, hy, hz = (s / 2 for s in size)

    def q(*pts):
        return [(cx + a * hx, cy + b * hy, cz + d * hz) for a, b, d in pts]

    faces = {"X": q((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), "x": q((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)),
             "Y": q((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)), "y": q((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
             "Z": q((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), "z": q((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1))}
    for k, f in faces.items():
        if k not in skip:
            foil_patch(g, *f, mat, rnd, cell, amp, puff)


def foil_prism(g, outline, z0, z1, mat, rnd, cap=None, cell=0.07, amp=0.011, puff=0.02):
    """Foil round a closed (x, y) outline (counterclockwise) from z0 to z1, with flat caps in slot `cap`."""
    n = len(outline)
    for i in range(n):
        a, b = outline[i], outline[(i + 1) % n]
        foil_patch(g, (*a, z0), (*b, z0), (*b, z1), (*a, z1), mat, rnd, cell, amp, puff)
    cap = mat if cap is None else cap
    g.add([(*p, z1) for p in outline], [tuple(range(n))], cap)
    g.add([(*p, z0) for p in outline], [tuple(range(n - 1, -1, -1))], cap)


def ngon(n, r, turn=0.0):
    return [(r * math.cos(turn + 2 * math.pi * k / n), r * math.sin(turn + 2 * math.pi * k / n)) for k in range(n)]


def truss(g, a, b, w, bay, r, mat=METAL, sides=4, n=6, h=None):
    """A lattice beam from a to b: 3 or 4 chords, frames and alternating diagonals."""
    a, b = Vector(a), Vector(b)
    z = (b - a).normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))
    x = z.cross(up).normalized()
    y = x.cross(z).normalized()
    h = h or w
    if sides == 4:
        cs = [x * sx * w / 2 + y * sy * h / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    else:
        cs = [x * (w / math.sqrt(3)) * math.cos(t) + y * (w / math.sqrt(3)) * math.sin(t) for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    cnt = max(1, round((b - a).length / bay))
    for c in cs:
        g.tube(a + c, b + c, r, mat, n)
    for i in range(cnt + 1):
        p = a.lerp(b, i / cnt)
        for k in range(len(cs)):
            c, d = cs[k], cs[(k + 1) % len(cs)]
            g.tube(p + c, p + d, r * 0.75, mat, n, caps=False)
            if i < cnt:
                q = a.lerp(b, (i + 1) / cnt)
                g.tube(p + (c if i % 2 else d), q + (d if i % 2 else c), r * 0.55, mat, max(4, n - 2), caps=False)


def wing(kit, name, parent, loc, rot, panels, pw, pl, gap=0.05, yoke=0.8, thick=0.028, hinge=METAL):
    """A folding solar wing: a yoke and `panels` stiff panels (pw along local X, pl along local Y each). It runs along
    local +Y from the pivot, cells facing local +Z. Returns the pivot (turn it about its local Y to track the Sun)."""
    e = kit.pivot(name, loc, rot, parent)
    g = P.Geo()
    y0 = yoke
    g.tube((0, 0, 0), (0, yoke * 0.35, 0), 0.045, METAL, 12)
    g.beam((0, yoke * 0.3, 0), (-pw * 0.36, y0, 0), 0.045, DARK)
    g.beam((0, yoke * 0.3, 0), (pw * 0.36, y0, 0), 0.045, DARK)
    f = P.Geo()
    for i in range(panels):
        a = y0 + i * (pl + gap)
        c = a + pl / 2
        g.box((0, c, 0), (pw, pl, thick), BACK)
        for s in (-1, 1):                                   # the edge members and the hinges
            g.box((s * (pw / 2 - 0.012), c, 0), (0.030, pl + 0.004, thick * 1.35), METAL)
            g.box((0, c + s * (pl / 2 - 0.012), 0), (pw + 0.004, 0.030, thick * 1.30), METAL)
            g.box((s * pw * 0.33, a - gap / 2, 0), (0.09, gap + 0.07, thick * 1.9), hinge)
        for k in (-0.25, 0.25):                             # stiffeners and harness on the back
            g.box((k * pw, c, -thick * 0.8), (0.035, pl * 0.96, thick * 0.8), METAL)
        g.tube((0.06, a, -thick * 0.9), (0.06, a + pl, -thick * 0.9), 0.010, DARK, 6)
        m = 0.045
        z = thick / 2 + 0.0015
        f.quad((-pw / 2 + m, a + m, z), (pw / 2 - m, a + m, z), (pw / 2 - m, a + pl - m, z), (-pw / 2 + m, a + pl - m, z), CELLS)
    kit.geo(g, name + "_frame", e, bevel=0.003)
    kit.geo(f, name + "_cells", e, smooth=False, recalc=False)
    return e


def tube_scope(kit, name, loc, r, length, mat=WHITE, parent=None, rot=None, door=True, lens=True):
    """An instrument tube along local +X (its open end at x = length): baffled mouth, dark lens, bands, a lid."""
    e = kit.pivot(name, loc, rot or (0, 0, 0), parent)
    t = r * 0.09
    kit.lathe(name + "_tube", [(0, 0), (0, r * 0.92), (length * 0.02, r), (length, r), (length, r - t), (length * 0.55, r - t), (length * 0.55, 0)], mat, e, n=48,
              edge_mats=[mat, mat, mat, METAL, HOLE, LENS if lens else HOLE, mat])
    for i, f in enumerate((0.08, 0.50, 0.93)):              # clamp bands (rings: the mouth stays open)
        x = length * f
        kit.lathe(f"{name}_band_{i}", [(x, r * 0.97), (x, r * 1.045), (x + 0.03, r * 1.045), (x + 0.03, r * 0.97)], METAL, e, n=48, bevel=0.002)
    vanes = P.Geo()
    vanes.tube((length * 0.56, 0, 0), (length * 0.56 + 0.012, 0, 0), r * 0.62, METAL, 40)
    vanes.tube((length * 0.56 + 0.010, 0, 0), (length * 0.56 + 0.016, 0, 0), r * 0.52, LENS, 40)
    kit.geo(vanes, name + "_optic", e)
    if door:                                                # an open lid, hinged at the mouth
        lid = P.Geo()
        lid.tube((0, 0, r), (0.018, 0, r), r * 1.02, SILVER, 36)
        lid.box((0.0, 0, 0.0), (0.06, r * 0.5, 0.04), DARK)
        kit.geo(lid, name + "_lid", e, loc=(length, 0, r * 1.06), rot=(0, math.radians(68), 0), bevel=0.002)
    return e


def dish(kit, name, loc, direction, r, mat=WHITE, depth=0.32, parent=None):
    """A dish antenna whose bowl opens toward `direction`; its hub is at loc."""
    e = kit.pivot(name, loc, aim(direction), parent)
    d = depth * r * 1.1
    n = 14
    front = [(d * (i / n) ** 2 + 0.012, r * i / n) for i in range(n + 1)]
    back = [(d * (i / n) ** 2 - 0.012, r * i / n) for i in range(n, -1, -1)]
    kit.lathe(name + "_bowl", front + back, mat, e, n=72)
    g = P.Geo()
    for k in range(8):                                      # ribs behind the bowl
        t = 2 * math.pi * k / 8
        pts = [(d * f * f - 0.030, r * f * math.cos(t), r * f * math.sin(t)) for f in (0.12, 0.35, 0.6, 0.82)]
        for p, q in zip(pts, pts[1:]):
            g.beam(p, q, 0.014, METAL, h=0.035)
    g.tube((-0.16, 0, 0), (0.0, 0, 0), r * 0.16, DARK, 24)
    top = d * 1.9 + 0.02
    for k in range(3):                                      # the feed on its three legs
        t = 2 * math.pi * (k + 0.25) / 3
        g.tube((d * 0.62, r * 0.78 * math.cos(t), r * 0.78 * math.sin(t)), (top, 0.03 * math.cos(t), 0.03 * math.sin(t)), 0.009 + r * 0.004, WHITE, 8)
    g.tube((top - 0.05, 0, 0), (top + 0.07, 0, 0), r * 0.085, METAL, 24)
    g.tube((top - 0.10, 0, 0), (top - 0.05, 0, 0), r * 0.06, DARK, 24, r2=r * 0.085)
    kit.geo(g, name + "_feed", e)
    return e


def thruster(g, p, direction, r=0.035, length=0.10):
    """A small nozzle on a mount at p, firing along `direction`."""
    p, d = Vector(p), Vector(direction).normalized()
    g.tube(p - d * 0.05, p, r * 1.3, METAL, 14)
    g.tube(p, p + d * length * 0.3, r * 0.42, METAL, 14)
    g.tube(p + d * length * 0.3, p + d * length, r * 0.42, DARK, 18, r2=r, caps=False)


def readout(kit, name, loc, normal, size=0.30, color=(0.25, 1.0, 0.62), parent=None):
    """The indicator that wakes up: a dark plate with five small lamps that come on one after another with the Value
    node "wake" (0 = dark, 1 = all lit). Faces `normal`. Returns (object, material)."""
    mat, nd, bsdf = e2f.material(f"{kit.name}_{name}_lamp", Roughness=0.2, **{"Base Color": e2f.rgba(0.03, 0.04, 0.04), "Coat Weight": 1.0})
    w = value(nd, "wake", 0.0)
    s = sep(nd, e2f.object_coords(nd))
    k = nd.math("FLOOR", nd.math("ADD", nd.math("DIVIDE", s["Y"], size / 5), 2.5))   # 0..4 along the plate
    on = nd.math("SUBTRACT", nd.math("MULTIPLY", w, 5.0), k, clamp=True)
    nd.set(bsdf, "Emission Color", e2f.rgba(*color))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", on, 9.0))
    e = kit.pivot(name, loc, aim(normal), parent)
    g = P.Geo()
    g.box((0.010, 0, 0), (0.02, size * 1.18, size * 0.36), DARK)
    kit.geo(g, name + "_plate", e, bevel=0.004)
    lg = P.Geo()
    for i in range(5):
        lg.box((0.024, (i - 2) * size / 5, 0), (0.012, size * 0.13, size * 0.18))
    o = lg.finish(f"{kit.name}_{name}_lamps", kit.col, [mat])
    b = o.modifiers.new("Bevel", "BEVEL")
    b.width = size * 0.012
    kit.own(o, e)
    return o, mat
