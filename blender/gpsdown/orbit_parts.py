"""GPS Down, set SPACE: the models and materials of orbit.py (navigation satellites drawn larger than life, and what is
drawn around them). Use orbit.py; nothing here is needed by a chapter.

Every satellite is one object whose state sits in its object color (ob.color), read by its materials:
    [0] amber 0..1    [1] on 0..1 (0 = gray and dark)    [2] pulse 0..1 (a flash on top)    [3] weathered 0..1
Beams use ob.color as [0] reveal, [1] hide, [2] level. Pings use [2] as level.
Satellite frame: +Z away from the Earth (the antennas point down -Z), wings along +-Y, +X roughly along the orbit.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import e2f
import magneto as MG

AMBER_C = (1.0, 0.40, 0.045)
WHITE_C = (0.58, 0.78, 1.0)
BEAM_C = (0.45, 0.80, 1.0)


# ----------------------------------------------------------------------------- materials


def _state(nd):
    oi = nd.new("ShaderNodeObjectInfo")
    s = nd.new("ShaderNodeSeparateColor")
    nd.l.new(oi.outputs["Color"], s.inputs[0])
    return s.outputs[0], s.outputs[1], s.outputs[2], oi.outputs["Alpha"]


def _stateful(nd, bsdf, base, fill=0.07, amber=0.62):
    """Base color and a little self-light (space has no fill light) that follow the satellite's state."""
    am, on, pulse, worn = _state(nd)
    lum = nd.new("ShaderNodeRGBToBW")
    if isinstance(base, bpy.types.NodeSocket):
        nd.l.new(base, lum.inputs[0])
    else:
        lum.inputs[0].default_value = base
    g = lum.outputs[0]
    dull = nd.mix(0.75, base, MG._scale(nd, (1.0, 0.93, 0.82), nd.math("ADD", 0.05, nd.math("MULTIPLY", g, 0.45))))
    c = nd.mix(worn, base, dull)
    c = nd.mix(nd.math("MULTIPLY", am, amber), c, MG._scale(nd, (1.0, 0.34, 0.025), nd.math("ADD", 0.05, nd.math("MULTIPLY", g, 0.95))))
    off = MG._scale(nd, (0.80, 0.88, 1.0), nd.math("ADD", 0.012, nd.math("MULTIPLY", g, 0.16)))
    c = nd.mix(on, off, c)
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Emission Color", c)
    k = nd.math("ADD", fill, nd.math("ADD", nd.math("MULTIPLY", am, 0.16), nd.math("MULTIPLY", pulse, 0.9)))
    nd.set(bsdf, "Emission Strength", k)


def sat_materials(kind="GPS"):
    """[foil, white panel, dark metal, cells, wing back, antenna, halo]"""
    if "nav_foil_" + kind in bpy.data.materials:
        return [bpy.data.materials[n + kind] for n in ("nav_foil_", "nav_white_", "nav_metal_", "nav_cells_", "nav_back_", "nav_horn_", "nav_halo_")]
    out = []
    tint = {"GPS": (0.74, 0.60, 0.36), "GLONASS": (0.62, 0.63, 0.64), "GALILEO": (0.78, 0.50, 0.17)}[kind]
    m, nd, b = e2f.material("nav_foil_" + kind, Roughness=0.42, Metallic=0.25)
    p = e2f.object_coords(nd)
    n = nd.noise(3.2, 5.0, 0.65, p)
    _stateful(nd, b, nd.mix(n, (tint[0] * .62, tint[1] * .60, tint[2] * .55, 1), (*tint, 1)))
    vo = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 4.5})
    nd.l.new(p, vo.inputs["Vector"])
    nd.set(b, "Normal", nd.bump(nd.math("ADD", vo.outputs["Distance"], n), strength=0.55, distance=0.06))
    out.append(m)
    m, nd, b = e2f.material("nav_white_" + kind, Roughness=0.5)
    _stateful(nd, b, (0.74, 0.76, 0.78, 1))
    out.append(m)
    m, nd, b = e2f.material("nav_metal_" + kind, Roughness=0.45, Metallic=0.3)
    _stateful(nd, b, (0.075, 0.08, 0.09, 1))
    out.append(m)
    # solar cells: deep blue tiles in a silver grid (UV in cells)
    m, nd, b = e2f.material("nav_cells_" + kind, Roughness=0.42, **{"Specular IOR Level": 0.10})
    uv = MG._sepxyz(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    grid = None
    for ax in ("X", "Y"):
        f = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", uv[ax]), 0.5))
        g = MG._smooth(nd, f, 0.44, 0.475)
        grid = g if grid is None else nd.math("MAXIMUM", grid, g)
    fine = None                                           # and a finer, fainter one that shows when the camera is close
    for ax, q in (("X", 3.0), ("Y", 6.0)):
        f = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("MULTIPLY", uv[ax], q)), 0.5))
        g = MG._smooth(nd, f, 0.42, 0.47)
        fine = g if fine is None else nd.math("MAXIMUM", fine, g)
    grid = nd.math("MAXIMUM", grid, nd.math("MULTIPLY", fine, 0.30))
    cell = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    fl = MG._vm(nd, "FLOOR", nd.new("ShaderNodeTexCoord").outputs["UV"])
    nd.l.new(fl, cell.inputs["Vector"])
    blue = nd.mix(cell.outputs[0], (0.004, 0.014, 0.080, 1), (0.008, 0.026, 0.128, 1))
    _stateful(nd, b, nd.mix(grid, blue, (0.15, 0.21, 0.33, 1)), amber=0.97)
    out.append(m)
    m, nd, b = e2f.material("nav_back_" + kind, Roughness=0.6)
    _stateful(nd, b, (0.30, 0.31, 0.33, 1), fill=0.12)
    out.append(m)
    m, nd, b = e2f.material("nav_horn_" + kind, Roughness=0.4, Metallic=0.2)
    _stateful(nd, b, (0.80, 0.62, 0.34, 1) if kind != "GALILEO" else (0.7, 0.7, 0.7, 1))
    out.append(m)
    # the halo: the far half of a ball of light, so that it glows behind the satellite and never veils it
    m, nd, em = MG.light_material("nav_halo_" + kind)
    am, on, pulse, _ = _state(nd)
    c = MG._facing(nd)
    prof = nd.math("ADD", nd.math("MULTIPLY", nd.math("POWER", c, 6.0), 0.42), nd.math("POWER", c, 26.0))
    back = nd.new("ShaderNodeNewGeometry").outputs["Backfacing"]
    cam = nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"]
    lev = nd.new("ShaderNodeValue")
    lev.name = lev.label = "level"
    lev.outputs[0].default_value = 1.0
    k = nd.mixf(am, 0.30, 0.62)
    k = nd.math("ADD", nd.math("MULTIPLY", k, on), nd.math("MULTIPLY", pulse, 1.3))
    nd.set(em, "Color", nd.mix(am, (*WHITE_C, 1), (*AMBER_C, 1)))
    nd.set(em, "Strength", MG._mul(nd, prof, back, cam, k, lev.outputs[0]))
    out.append(m)
    return out


RING_R = 0.065


def ring_material(name, color, level, near):
    """The orbit lines: a tube whose bright core is kept about two pixels wide (1080p, 35 mm) however close the camera is,
    in a very faint sleeve. Value "level". near = (distance a, distance b, brightness at b)."""
    m, nd, em = MG.light_material(name)
    lev = nd.new("ShaderNodeValue")
    lev.name = lev.label = "level"
    lev.outputs[0].default_value = level
    geo = nd.new("ShaderNodeNewGeometry")
    side = MG._vm(nd, "NORMALIZE", MG._vm(nd, "CROSS_PRODUCT", MG._attr(nd, "dir").outputs["Vector"], geo.outputs["Incoming"]))
    x = nd.math("ABSOLUTE", MG._vm(nd, "DOT_PRODUCT", side, geo.outputs["Normal"], out="Value"))
    z = nd.new("ShaderNodeCameraData").outputs["View Distance"]
    w = nd.math("MINIMUM", nd.math("MULTIPLY", z, 0.00055 / RING_R), 1.0)
    core = MG._smooth(nd, nd.math("DIVIDE", x, w), 1.0, 0.45)
    k = nd.math("ADD", core, nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, x), 0.05))
    nd.set(em, "Color", (*color, 1))
    nd.set(em, "Strength", MG._mul(nd, k, lev.outputs[0], MG._linear(nd, z, near[0], near[1], 1.0, near[2])))
    return m


def ghost_material(name="nav_ghost", color=AMBER_C):
    m, nd, em = MG.light_material(name)
    lev = nd.new("ShaderNodeValue")
    lev.name = lev.label = "level"
    lev.outputs[0].default_value = 0.0
    rim = nd.math("SUBTRACT", 1.0, MG._facing(nd))
    uv = MG._sepxyz(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    grid = nd.math("MAXIMUM", *[MG._smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", uv[a]), 0.5)), 0.40, 0.46) for a in ("X", "Y")])
    nd.set(em, "Color", (*color, 1))
    nd.set(em, "Strength", MG._mul(nd, nd.math("ADD", 0.022, nd.math("ADD", nd.math("MULTIPLY", rim, 0.10), nd.math("MULTIPLY", grid, 0.13))), lev.outputs[0]))
    return m


def dash_material(name="nav_dash", color=(1.0, 0.66, 0.25), dashes=8.0):
    m, nd, em = MG.light_material(name)
    vals = {}
    for k, v in (("reveal", 0.0), ("level", 1.0)):
        n = nd.new("ShaderNodeValue")
        n.name = n.label = k
        n.outputs[0].default_value = v
        vals[k] = n.outputs[0]
    al = MG._attr(nd, "along").outputs["Fac"]
    f = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("MULTIPLY", al, dashes)), 0.5))
    on = MG._smooth(nd, f, 0.31, 0.27)
    show = MG._smooth(nd, nd.math("SUBTRACT", nd.math("MULTIPLY", vals["reveal"], 1.02), al), 0.0, 0.015)
    nd.set(em, "Color", (*color, 1))
    nd.set(em, "Strength", MG._mul(nd, on, show, MG._smooth(nd, MG._facing(nd), 0.35, 0.8), vals["level"], 0.95))
    return m


def beam_material(name="nav_beam", color=BEAM_C, units=32.0):
    """A fine bright core in a soft sleeve, solid little packets riding up it. Attributes: along 0..1, layer 0 core / 1 sleeve / 2 packets."""
    m, nd, em = MG.light_material(name)
    rev, hid, lev, _ = _state(nd)
    clock = MG._clock(nd)
    al, layer = MG._attr(nd, "along").outputs["Fac"], MG._attr(nd, "layer").outputs["Fac"]
    c = MG._facing(nd)
    is1 = nd.math("COMPARE", layer, 1.0)
    is2 = nd.math("COMPARE", layer, 2.0)
    for q in (is1, is2):
        q.node.inputs[2].default_value = 0.4
    is0 = nd.math("SUBTRACT", 1.0, nd.math("ADD", is1, is2))
    x = nd.math("FRACT", nd.math("ADD", nd.math("SUBTRACT", nd.math("MULTIPLY", al, units / 4.2), nd.math("MULTIPLY", clock, 1.5)), 400.0))
    pk = MG._mul(nd, MG._smooth(nd, x, 0.38, 0.43), MG._smooth(nd, x, 0.62, 0.57), MG._smooth(nd, c, 0.05, 0.45))
    k = MG._add(nd, MG._mul(nd, is0, MG._smooth(nd, c, 0.3, 0.9), 0.95), MG._mul(nd, is1, nd.math("POWER", c, 3.0), 0.17), MG._mul(nd, is2, pk, 1.5))
    k = MG._mul(nd, k, lev, MG._smooth(nd, nd.math("SUBTRACT", nd.math("MULTIPLY", rev, 1.02), al), 0.0, 0.02),
                MG._smooth(nd, nd.math("SUBTRACT", al, nd.math("SUBTRACT", nd.math("MULTIPLY", hid, 1.02), 0.02)), 0.0, 0.02))
    nd.set(em, "Color", nd.mix(is2, nd.mix(is0, (*color, 1), (0.72, 0.92, 1.0, 1)), (1.0, 0.97, 0.88, 1)))
    nd.set(em, "Strength", k)
    return m


def ping_material(name="nav_ping", color=(0.45, 0.78, 1.0)):
    m, nd, em = MG.light_material(name)
    am, _, lev, _ = _state(nd)
    clock = MG._clock(nd)
    al = MG._attr(nd, "along").outputs["Fac"]
    x = nd.math("FRACT", nd.math("ADD", nd.math("SUBTRACT", nd.math("MULTIPLY", al, 3.0), nd.math("MULTIPLY", clock, 0.75)), 400.0))
    band = MG._mul(nd, MG._smooth(nd, x, 0.80, 0.92), MG._smooth(nd, x, 1.0, 0.95))
    fade = nd.math("POWER", nd.math("SUBTRACT", 1.0, al, clamp=True), 1.2)
    nd.set(em, "Color", nd.mix(am, (*color, 1), (*AMBER_C, 1)))
    nd.set(em, "Strength", MG._mul(nd, band, fade, lev, 0.85))
    return m


def paper_material():
    m, nd, b = e2f.material("nav_paper", Roughness=0.85)
    uv = MG._sepxyz(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    row = nd.math("MULTIPLY", uv["Y"], 11.0)
    line = MG._smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", row), 0.5)), 0.24, 0.17)
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    cv = nd.new("ShaderNodeCombineXYZ")
    nd.set(cv, "X", nd.math("FLOOR", nd.math("MULTIPLY", uv["X"], 9.0))), nd.set(cv, "Y", nd.math("FLOOR", row))
    nd.l.new(cv.outputs[0], wn.inputs["Vector"])
    ink = MG._mul(nd, line, nd.math("GREATER_THAN", wn.outputs[0], 0.24), MG._smooth(nd, uv["X"], 0.09, 0.11), MG._smooth(nd, uv["X"], 0.91, 0.89), MG._smooth(nd, uv["Y"], 0.07, 0.09), MG._smooth(nd, uv["Y"], 0.93, 0.91))
    c = nd.mix(nd.math("MULTIPLY", ink, 0.80), (0.80, 0.78, 0.72, 1), (0.06, 0.07, 0.10, 1))
    nd.set(b, "Base Color", c), nd.set(b, "Emission Color", c), nd.set(b, "Emission Strength", 0.42)
    return m


def flag_material():
    m, nd, b = e2f.material("nav_flag", Roughness=0.7)
    c = (0.56, 0.007, 0.008, 1)
    nd.set(b, "Base Color", c), nd.set(b, "Emission Color", c), nd.set(b, "Emission Strength", 0.35)
    return m


# ----------------------------------------------------------------------------- the satellites


def _add(bm, mi, verts_faces):
    verts, faces = verts_faces
    vs = [bm.verts.new(v) for v in verts]
    out = []
    for f in faces:
        try:
            fc = bm.faces.new([vs[i] for i in f])
        except ValueError:
            continue
        fc.material_index = mi
        out.append(fc)
    return out


def _box(cx, cy, cz, sx, sy, sz):
    v = [(cx + sx / 2 * a, cy + sy / 2 * b, cz + sz / 2 * c) for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)]
    return v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def _tube(p0, p1, r0, r1, n=12, cap=True):
    p0, p1 = Vector(p0), Vector(p1)
    q = (p1 - p0).to_track_quat("Z", "Y").to_matrix()
    v = [tuple(p + q @ Vector((r * math.cos(a), r * math.sin(a), 0))) for p, r in ((p0, r0), (p1, r1)) for a in (2 * math.pi * k / n for k in range(n))]
    f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    if cap:
        f += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    return v, f


FOIL, WHITE, METAL, CELLS, BACK, HORN, HALO = range(7)


def _body(bm, kind):
    if kind == "GPS":
        _add(bm, FOIL, _box(0, 0, 0.05, 1.35, 1.25, 1.65))
        _add(bm, WHITE, _box(0, 0, -0.84, 1.62, 1.50, 0.12))                       # the Earth-facing antenna deck
        for a in (-1, 1):                                                           # radiators, in tiles
            for u in (-1, 1):
                for w in (-1, 0, 1):
                    _add(bm, WHITE, _box(a * 0.70, u * 0.235, 0.12 + w * 0.365, 0.05, 0.445, 0.34))
                _add(bm, METAL, _box(a * 0.36, u * 0.64, 0.42, 0.40, 0.06, 0.55)), _add(bm, WHITE, _box(a * 0.36, u * 0.64, -0.36, 0.44, 0.06, 0.50))
        for k in range(12):                                                         # helix antennas: four inside, eight around
            a = math.pi / 4 + k * math.pi / 2 if k < 4 else (k - 4) * math.pi / 4 + 0.39
            r = 0.21 if k < 4 else 0.54
            x, y = r * math.cos(a), r * math.sin(a)
            _add(bm, HORN, _tube((x, y, -0.90), (x, y, -1.42), 0.115, 0.075, 10))
        _add(bm, METAL, _box(0, 0, 0.93, 0.80, 0.75, 0.12)), _add(bm, HORN, _tube((0, 0, 0.98), (0, 0, 1.42), 0.10, 0.27, 20, cap=False))
        _add(bm, WHITE, _box(-0.46, 0.38, 0.95, 0.26, 0.30, 0.16)), _add(bm, HORN, _box(-0.46, -0.42, 0.94, 0.22, 0.20, 0.12))
        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                           # edge rails
            _add(bm, METAL, _tube((a * 0.68, b * 0.63, -0.78), (a * 0.68, b * 0.63, 0.90), 0.035, 0.035, 6))
        _add(bm, WHITE, _tube((0.52, 0.45, 0.88), (0.52, 0.45, 1.38), 0.05, 0.05, 8))
        _add(bm, METAL, _tube((0.55, -0.45, -0.9), (0.75, -0.60, -1.55), 0.035, 0.035, 8))
    elif kind == "GLONASS":
        _add(bm, FOIL, _tube((0, 0, -0.75), (0, 0, 0.95), 0.62, 0.62, 28)), _add(bm, METAL, _tube((0, 0, 0.95), (0, 0, 1.25), 0.62, 0.30, 28))
        _add(bm, WHITE, _tube((0, 0, -0.95), (0, 0, -0.75), 0.92, 0.92, 28))
        for k in range(10):
            a = k * math.pi / 5
            _add(bm, HORN, _tube((0.62 * math.cos(a), 0.62 * math.sin(a), -0.95), (0.74 * math.cos(a), 0.74 * math.sin(a), -1.40), 0.13, 0.10, 10))
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            _add(bm, WHITE, _box(0.66 * math.cos(a), 0.66 * math.sin(a), 0.1, 0.34, 0.34, 0.9))
    else:
        _add(bm, FOIL, _box(0, 0, 0.0, 1.05, 1.0, 2.1)), _add(bm, METAL, _box(0.54, 0, 0.1, 0.04, 0.8, 1.5))
        _add(bm, WHITE, _box(-0.54, 0, 0.1, 0.04, 0.8, 1.5))
        _add(bm, WHITE, _tube((0, 0, -1.16), (0, 0, -1.05), 0.60, 0.60, 24)), _add(bm, HORN, _tube((0, 0, -1.30), (0, 0, -1.16), 0.42, 0.5, 24))
        _add(bm, METAL, _tube((0.42, 0.36, 1.05), (0.42, 0.36, 1.5), 0.05, 0.05, 8))


WINGS = {"GPS": (0.98, 2, 1.12, 1.52, 5), "GLONASS": (0.92, 1, 2.05, 1.62, 5), "GALILEO": (0.86, 4, 0.72, 1.08, 4)}      # gap to the first panel, panels, length, width, cells across


def _wings(bm, kind, pitch):
    start, count, length, width, cells = WINGS[kind]
    rot = Matrix.Rotation(pitch, 3, "Y")
    uvl = bm.loops.layers.uv.verify()
    for sgn in (1, -1):
        faces = _add(bm, METAL, _tube((0, sgn * 0.5, 0), (0, sgn * (start + 0.1), 0), 0.05, 0.05, 8))
        for j in range(count):
            y0 = start + j * (length + 0.07)
            yc = sgn * (y0 + length / 2)
            v, f = _box(0, yc, 0, width, length, 0.05)
            fs = _add(bm, BACK, ([tuple(rot @ Vector(p)) for p in v], f))
            # the sunny side: a sheet of cells just above the panel, inside its frame
            w, l, z = width / 2 - 0.035, length / 2 - 0.035, 0.031
            q = [(-w, yc - l, z), (w, yc - l, z), (w, yc + l, z), (-w, yc + l, z)]
            fc = _add(bm, CELLS, ([tuple(rot @ Vector(p)) for p in q], [(0, 1, 2, 3)]))[0]
            nl = max(1, round(cells * length / width))
            for lp, uv in zip(fc.loops, ((0, 0), (cells, 0), (cells, nl), (0, nl))):
                lp[uvl].uv = uv
            if j < count - 1:
                _add(bm, METAL, _box(0, sgn * (y0 + length + 0.035), 0, 0.08, 0.10, 0.04))
        del faces, fs


def sat_mesh(name, kind="GPS", pitch=0.0, halo=True):
    """One satellite: body, wings turned by `pitch` about Y (0 = cells facing +Z), and its halo."""
    bm = bmesh.new()
    _body(bm, kind)
    _wings(bm, kind, pitch)
    if halo:
        n0 = len(bm.faces)
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=3.5)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            f.material_index, f.smooth = HALO, True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in sat_materials(kind):
        me.materials.append(m)
    return me


# ----------------------------------------------------------------------------- the extras' meshes


def beam_mesh(mat):
    """Along +Y from 0 to 1, to be stretched: three sleeves in one mesh."""
    co, faces, along, layer = [], [], [], []
    rows, n = 65, 12
    for k, r in ((0, 0.045), (1, 0.34), (2, 0.15)):
        b = len(co)
        for j in range(rows):
            for a in range(n):
                t = 2 * math.pi * a / n
                co.append((r * math.sin(t), j / (rows - 1), r * math.cos(t)))
                along.append(j / (rows - 1)), layer.append(k)
        faces += [(b + j * n + a, b + j * n + (a + 1) % n, b + (j + 1) * n + (a + 1) % n, b + (j + 1) * n + a) for j in range(rows - 1) for a in range(n)]
    me = bpy.data.meshes.new("nav_beam")
    me.from_pydata(co, [], faces)
    for nm, v in (("along", along), ("layer", layer)):
        me.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", np.array(v, np.float32))
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.materials.append(mat)
    return me


def ping_mesh(mat):
    co, faces, along = [], [], []
    rows, n, z0, z1, r0, r1 = 60, 40, -1.5, -10.5, 0.35, 2.7
    for j in range(rows):
        t = j / (rows - 1)
        for a in range(n):
            q = 2 * math.pi * a / n
            r = r0 + (r1 - r0) * t
            co.append((r * math.cos(q), r * math.sin(q), z0 + (z1 - z0) * t)), along.append(t)
    faces = [(j * n + a, j * n + (a + 1) % n, (j + 1) * n + (a + 1) % n, (j + 1) * n + a) for j in range(rows - 1) for a in range(n)]
    me = bpy.data.meshes.new("nav_ping")
    me.from_pydata(co, [], faces)
    me.attributes.new("along", "FLOAT", "POINT").data.foreach_set("value", np.array(along, np.float32))
    me.materials.append(mat)
    return me


def paper_mesh():
    """A sheet facing -Y, its top edge at z = 0, on two short strings (up to z = 1.1)."""
    W, H, nx, nz = 1.75, 2.25, 6, 8
    me = bpy.data.meshes.new("nav_paper")
    co = [(W * (i / nx - 0.5), -0.10 * math.sin(math.pi * i / nx) + 0.14 * (k / nz) ** 2, -H * k / nz) for k in range(nz + 1) for i in range(nx + 1)]
    fa = [(k * (nx + 1) + i, (k + 1) * (nx + 1) + i, (k + 1) * (nx + 1) + i + 1, k * (nx + 1) + i + 1) for k in range(nz) for i in range(nx)]
    ns = len(fa)
    for s in (-1, 1):
        v, f = _tube((s * W * 0.38, 0, 0), (s * 0.25, 0, 1.1), 0.022, 0.022, 6)
        b = len(co)
        co += v
        fa += [tuple(b + i for i in q) for q in f]
    me.from_pydata(co, [], fa)
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = 0 if p.index < ns else 1
        for li in p.loop_indices:
            x, _, z = co[me.loops[li].vertex_index]
            uv.data[li].uv = (x / W + 0.5, 1 + z / H)
    me.materials.append(paper_material())
    me.materials.append(e2f.mat_plain("nav_string", (0.5, 0.5, 0.5), 0.8, emission=0.0))
    return me


def flag_mesh():
    """A pole from z = 0 to 3.1 with a cloth on +X, in the XZ plane."""
    me = bpy.data.meshes.new("nav_flag")
    v, f = _tube((0, 0, 0), (0, 0, 3.1), 0.055, 0.055, 8)
    co, fa = list(v), list(f)
    ns = len(fa)
    b, nx, nz = len(co), 12, 5
    for i in range(nx + 1):
        t = i / nx
        for k in range(nz + 1):
            co.append((0.05 + 1.65 * t, 0.14 * t * math.sin(5.2 * t + 0.5), 3.05 - 1.10 * k / nz - 0.10 * t * t))
    fa += [(b + i * (nz + 1) + k, b + i * (nz + 1) + k + 1, b + (i + 1) * (nz + 1) + k + 1, b + (i + 1) * (nz + 1) + k) for i in range(nx) for k in range(nz)]
    me.from_pydata(co, [], fa)
    for p in me.polygons:
        p.material_index, p.use_smooth = (1 if p.index < ns else 0), True
    me.materials.append(flag_material())
    m, nd, bs = e2f.material("nav_pole", Roughness=0.4)
    nd.set(bs, "Base Color", (0.75, 0.76, 0.78, 1)), nd.set(bs, "Emission Color", (0.75, 0.76, 0.78, 1)), nd.set(bs, "Emission Strength", 0.25)
    me.materials.append(m)
    return me
