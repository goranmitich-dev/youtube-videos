"""Solar Superstorm (video 16, photoreal remake): the parts of the Sun-to-Earth track and the orrery (track.py), and
the three small models of shot 13. Chapters need only `import track`, which re-exports everything here; the API notes
are in track.py's docstring. Everything is procedural and generic: no people, logos, flags or real designs.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402

rad = math.radians
_cache = {}


# ----------------------------------------------------------------------------- helpers


def cached(key, make):
    m = _cache.get(key)
    if m is not None:
        try:
            m.name
            return m
        except ReferenceError:
            pass
    _cache[key] = make()
    return _cache[key]


def pm(name, color, rough=0.45, metallic=0.0, emission=0.0, **kw):
    return cached(name, lambda: e2f.mat_plain("trk_" + name, color, rough, metallic, emission, **kw))


def P(o, parent):
    if parent is not None:
        o.parent = parent
    return o


def bx(name, size, loc, col, mat, parent=None, bevel=0.0008, rot=None):
    o = e2f.box(name, size, loc, col, mat, bevel=bevel)
    if rot:
        o.rotation_euler = tuple(rad(a) for a in rot)
    return P(o, parent)


def key(o, path, frame, index=-1):
    if frame is not None:
        o.keyframe_insert(path, frame=frame, index=index)


def tree_of(x):
    return x.node_tree


def value(nd, name, v):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def set_val(mat, name, v, frame=None):
    s = mat.node_tree.nodes[name].outputs[0]
    s.default_value = v
    if frame is not None:
        s.keyframe_insert("default_value", frame=frame)


def bare(name):
    """An empty node material: (material, Nodes, output node)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    return mat, nd, next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")


def walnut():
    return cached("walnut", lambda: tm.mat_wood("trk_walnut", (0.030, 0.013, 0.006), (0.135, 0.062, 0.028), rough=0.36, coat=0.35, grain=1.6))


def turned():
    """Walnut for turned (lathe) parts: the grain runs level through them."""
    return cached("turned", lambda: tm.mat_wood("trk_turned", (0.030, 0.013, 0.006), (0.135, 0.062, 0.028), rough=0.36, coat=0.35, grain=1.6, along="Y"))


def brass():
    return cached("brass", lambda: e2f.mat_metal("trk_brass", (0.72, 0.49, 0.19), rough=0.22, aniso=0.0))


def plate_brass():
    """Satin brass for engraved plates and rings, a little lighter than the polished parts."""
    return cached("plate_brass", lambda: e2f.mat_metal("trk_plate_brass", (0.74, 0.54, 0.25), rough=0.38, aniso=0.0))


def midnight():
    """Fired midnight-blue enamel."""
    return cached("midnight", lambda: tm.mat_enamel("trk_midnight", (0.0045, 0.0085, 0.026), rough=0.30, coat=0.3))


def multi(name, build, col, mat, parent, smooth=0):
    """One mesh from many small pieces: build(bm) fills it."""
    bm = bmesh.new()
    build(bm)
    return P(e2f._finish(name, bm, col, smooth, 0.0, [mat]), parent)


def bm_box(bm, x0, x1, y0, y1, z0, z1, rot=None):
    v = [bm.verts.new((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    if rot is not None:
        for q in v:
            q.co = rot @ q.co
    for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])


def plate(col, text, w, h, parent, name, loc=(0, 0, 0), tilt=0.0, size=None):
    """An engraved brass plate; its origin is the middle of its lower edge, it faces -Y and leans back by `tilt`."""
    r = tm.root_at(name, loc, 0.0, col, parent)
    r.rotation_euler = (-rad(tilt), 0, 0)
    bx(name + "_brass", (w, 0.0022, h), (0, 0, h / 2), col, plate_brass(), r, 0.0006)
    q = 0.0016
    bx(name + "_line", (w - 2 * q - 0.002, 0.0002, h - 2 * q - 0.002), (0, -0.00112, h / 2), col, tm.mats()["ink"], r, 0)
    bx(name + "_face", (w - 2 * q - 0.0032, 0.0003, h - 2 * q - 0.0032), (0, -0.00118, h / 2), col, plate_brass(), r, 0)
    if text:
        tm.label(name + "_text", text, size or tm.fit(text, w - 0.010, h - 0.004), (0, -0.0014, h / 2), col, tm.mats()["ink"], r, extrude=0.00015)
    return r


def plate_w(text, h):
    lines = text.split("\n")
    size = 0.62 * h / len(lines)
    return size, max(h * 1.1, 0.70 * size * max(len(s) for s in lines) + 0.016)


# ----------------------------------------------------------------------------- the world map (rough outlines, lon/lat)

LAND = [
    [(-168, 66), (-162, 70), (-150, 71), (-128, 70), (-110, 68), (-95, 69), (-85, 69), (-82, 67), (-94, 61), (-94, 58), (-85, 55), (-80, 52), (-79, 55), (-77, 62), (-70, 61), (-64, 58), (-57, 53),
     (-60, 50), (-66, 50), (-65, 46), (-61, 46), (-70, 43), (-74, 40), (-76, 35), (-81, 31), (-80, 26), (-82, 28), (-85, 30), (-90, 29), (-97, 27), (-97, 21), (-94, 18), (-90, 21), (-87, 21), (-88, 16), (-83, 15), (-83, 10), (-78, 9),
     (-80, 7), (-86, 12), (-94, 16), (-105, 20), (-112, 29), (-114.5, 31), (-110, 23), (-117, 33), (-124, 40), (-124, 48), (-132, 55), (-140, 60), (-152, 59), (-160, 55), (-158, 58), (-166, 61)],
    [(-78, 8), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-35, -6), (-39, -14), (-41, -22), (-48, -27), (-58, -35), (-62, -39), (-66, -45), (-69, -52), (-74, -53), (-74, -44), (-72, -30), (-70, -18), (-76, -14), (-81, -5), (-80, 1)],
    [(-6, 35), (10, 37), (11, 33), (20, 31), (32, 31), (35, 27), (39, 17), (43, 12), (51, 12), (47, 4), (40, -4), (40, -15), (35, -20), (33, -27), (27, -34), (19, -34), (15, -26), (12, -17), (13, -8), (9, 0), (9, 4), (4, 6), (-8, 4),
     (-13, 9), (-17, 15), (-17, 21), (-13, 28)],
    [(-9, 37), (-9, 43), (-2, 44), (-4, 48), (2, 51), (8, 54), (8, 57), (11, 56), (12, 54), (20, 55), (23, 59), (30, 60), (22, 61), (25, 65), (21, 64), (17, 61), (18, 58), (13, 55.5), (10, 59), (5, 60), (6, 63), (14, 68), (25, 71),
     (40, 67), (44, 68), (55, 69), (68, 69), (73, 73), (85, 74), (104, 78), (113, 74), (130, 71), (140, 73), (160, 70), (180, 69), (178, 63), (170, 60), (163, 60), (163, 56), (157, 51), (156, 57), (160, 61), (150, 59), (137, 54),
     (141, 48), (133, 43), (128, 40), (129, 35), (126, 35), (125, 39), (121, 39), (118, 38), (122, 37), (119, 34), (122, 30), (118, 24), (110, 21), (106, 20), (109, 13), (105, 9), (100, 13), (103, 2), (99, 8), (98, 16), (94, 16),
     (90, 22), (85, 20), (80, 15), (80, 10), (77, 8), (73, 17), (70, 21), (66, 25), (57, 26), (51, 28), (48, 30), (52, 24), (56, 25), (59, 22), (52, 16), (43, 13), (39, 21), (35, 28), (34, 32), (36, 36), (28, 36), (26, 40), (23, 37),
     (19, 42), (13, 45), (18, 40), (16, 38), (10, 44), (3, 43), (0, 39), (-5, 36)],
    [(-5, 50), (1, 51), (0, 53), (-2, 56), (-3, 58.5), (-6, 57), (-3, 54), (-5, 52)], [(-10, 52), (-6, 52), (-6, 55), (-9, 54)],
    [(114, -22), (122, -18), (130, -12), (136, -12), (140, -17), (142, -11), (146, -19), (153, -26), (150, -37), (144, -38), (138, -34), (131, -32), (124, -33), (115, -34)],
    [(131, 32), (136, 34), (140, 36), (142, 40), (145, 44), (141, 45), (140, 40), (136, 36)], [(109, 1), (117, 7), (118, 1), (115, -4), (110, -3)], [(95, 5), (104, -3), (105, -6), (100, 0)],
    [(131, -1), (141, -3), (150, -10), (142, -9), (138, -7)], [(44, -16), (50, -15), (47, -25), (44, -23)], [(173, -35), (178, -38), (175, -41), (167, -46), (172, -41)],
    [(-62, 66), (-68, 70), (-80, 73), (-88, 73), (-75, 67), (-66, 62)], [(-115, 70), (-105, 72), (-118, 73)], [(52, 71), (57, 71), (68, 77), (60, 76)],
]
ICE = [[(-45, 60), (-40, 65), (-22, 70), (-18, 77), (-30, 83), (-60, 82), (-70, 77), (-55, 70), (-52, 65)], [(-24, 65), (-14, 65), (-19, 63.5)], [(-80, 76), (-65, 82), (-90, 82), (-90, 77)], [(12, 77), (22, 77), (24, 80), (12, 80)]]


def _sd(lon, lat, polys):
    """Signed distance in degrees to the outlines (positive inside), longitudes shrunk by cos(lat)."""
    inside = np.zeros(lon.shape, bool)
    best = np.full(lon.shape, 1e9)
    k = np.cos(np.radians(np.clip(lat, -84, 84)))
    for poly in polys:
        hit = np.zeros(lon.shape, bool)
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if y1 != y2:
                hit ^= ((y1 > lat) != (y2 > lat)) & (lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1)
            ax, ay, bx_, by = (x1 - lon) * k, y1 - lat, (x2 - x1) * k, y2 - y1
            t = np.clip(-(ax * bx_ + ay * by) / (bx_ * bx_ + by * by + 1e-9), 0, 1)
            best = np.minimum(best, np.hypot(ax + t * bx_, ay + t * by))
        inside |= hit
    return np.where(inside, best, -best)


def _wobble(lon, lat):
    return 0.9 * np.sin(lon * 0.41 + 1.3 * np.sin(lat * 0.33)) * np.sin(lat * 0.52 + 0.7) + 0.6 * np.sin(lon * 1.13 + lat * 0.7)


def land_mask(lon, lat):
    """(land, ice) as signed distances mapped to 0..1 (0.5 = the coast)."""
    w = _wobble(lon, lat)
    land = np.clip(0.5 + (_sd(lon, lat, LAND) + w * 0.8) / 8.0, 0, 1)
    ice = np.maximum(_sd(lon, lat, ICE) + w * 0.6, -(lat + 70 + 3.5 * np.sin(np.radians(lon * 2 + 40))))
    return land, np.clip(0.5 + ice / 8.0, 0, 1)


def _write_mask(me, land, ice, lat):
    ca = me.color_attributes.new("mask", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.stack([land, ice, np.abs(lat) / 90.0, np.ones_like(land)], 1).astype(np.float32).ravel())


def mat_earth(name="trk_earth", chart=False):
    """A hand-painted, varnished globe: blue sea, green and sand land, white ice. `chart` = matte paper colors."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.75 if chart else 0.30, **({} if chart else {"Coat Weight": 0.6, "Coat Roughness": 0.08}))
    at = nd.new("ShaderNodeAttribute", attribute_name="mask")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(at.outputs["Vector"], sep.inputs[0])
    co = e2f.object_coords(nd)
    n = nd.noise(160.0, 5.0, 0.6, co)
    land = nd.ramp(sep.outputs["X"], [(0.485, e2f.gray(0)), (0.515, e2f.gray(1))])
    ice = nd.ramp(sep.outputs["Y"], [(0.485, e2f.gray(0)), (0.515, e2f.gray(1))])
    if chart:
        sea, soil, white = e2f.rgba(0.20, 0.34, 0.45), e2f.rgba(0.52, 0.45, 0.30), e2f.rgba(0.68, 0.69, 0.68)
    else:
        shelf = nd.ramp(sep.outputs["X"], [(0.05, e2f.rgba(0.006, 0.040, 0.165)), (0.40, e2f.rgba(0.010, 0.085, 0.260)), (0.48, e2f.rgba(0.030, 0.190, 0.360))])
        sea = shelf
        t = nd.math("ADD", sep.outputs["Z"], nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 0.35))
        soil = nd.ramp(t, [(0.02, e2f.rgba(0.040, 0.150, 0.030)), (0.18, e2f.rgba(0.16, 0.21, 0.06)), (0.28, e2f.rgba(0.44, 0.33, 0.15)), (0.42, e2f.rgba(0.15, 0.21, 0.065)), (0.62, e2f.rgba(0.050, 0.130, 0.045)), (0.80, e2f.rgba(0.26, 0.27, 0.20))])
        white = e2f.rgba(0.72, 0.74, 0.76)
    c = nd.mix(ice, nd.mix(land, sea, soil), white)
    if chart:
        line = nd.ramp(nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("MAXIMUM", sep.outputs["X"], sep.outputs["Y"]), 0.5)), [(0.020, e2f.gray(1)), (0.035, e2f.gray(0))])
        c = nd.mix(line, c, e2f.rgba(0.09, 0.075, 0.05))
    nd.set(bsdf, "Base Color", c)
    if not chart:
        nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", nd.math("MULTIPLY", land, 0.6), nd.math("MULTIPLY", n, 0.15)), strength=0.25, distance=0.0006))
    return mat


def _earth_mesh():
    nu, nv = 288, 144
    lon = np.linspace(-180, 180, nu, endpoint=False)
    lat = np.linspace(-90, 90, nv + 1)
    LO, LA = np.meshgrid(lon, lat)
    lo, la = LO.ravel(), LA.ravel()
    c = np.cos(np.radians(la))
    v = np.stack([c * np.cos(np.radians(lo)), c * np.sin(np.radians(lo)), np.sin(np.radians(la))], 1)
    faces = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new("trk_earth")
    me.from_pydata(v.tolist(), [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    _write_mask(me, *land_mask(lo, la), la)
    me.materials.append(mat_earth())
    me.update()
    return me


def earth_globe(col, r, loc, parent, name, face_lon=-70.0, tilt=23.4, ring=True):
    """A painted Earth of radius r. face_lon is the longitude turned to -Y. dict(root, ball). ball.rotation_euler.z spins it."""
    root = tm.root_at(name, loc, 0.0, col, parent)
    ax = tm.root_at(name + "_axis", (0, 0, 0), 0.0, col, root)
    ax.rotation_euler = (0, rad(tilt), 0)
    me = cached("earth_mesh", _earth_mesh)
    o = e2f.link(bpy.data.objects.new(name + "_ball", me), col)
    o.scale = (r, r, r)
    o.rotation_euler = (0, 0, rad(-90 - face_lon))
    P(o, ax)
    if ring:   # a brass half meridian from pole to pole, behind the globe, on little bearings
        R = r * 1.13
        pts = [(0, R * math.cos(rad(a)), R * math.sin(rad(a))) for a in range(-90, 91, 9)]
        pts = [(0, abs(y), z) for _, y, z in pts]
        tm.wire(name + "_meridian", pts, r * 0.045, col, brass(), ax, smooth=False)
        for s in (-1, 1):
            tm.rod(f"{name}_pole{s}", (0, 0, s * r * 0.97), (0, 0, s * r * 1.22), r * 0.035, col, brass(), ax, 10)
    return {"root": root, "ball": o, "axis": ax}


# ----------------------------------------------------------------------------- the Sun lamp


def mat_sun(name, glow=1.0):
    """A glowing glass Sun: grains, darker toward its edge, one active region (toward object +X, a little north and
    to the front). Values: "glow" (1 = lit), "flash" (0..1+: the active region flares white)."""
    mat, nd, out = bare(name)
    co = nd.new("ShaderNodeTexCoord").outputs["Object"]
    unit = nd.new("ShaderNodeVectorMath", operation="NORMALIZE")
    nd.l.new(co, unit.inputs[0])
    u = unit.outputs[0]
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    facing = nd.math("SUBTRACT", 1.0, lw.outputs["Facing"])
    base = nd.ramp(facing, [(0.0, e2f.rgba(1.0, 0.11, 0.004)), (0.30, e2f.rgba(1.0, 0.20, 0.010)), (0.70, e2f.rgba(1.0, 0.33, 0.028)), (1.0, e2f.rgba(1.0, 0.41, 0.050))])
    lim = nd.ramp(facing, [(0.0, e2f.gray(0.34)), (0.35, e2f.gray(0.66)), (1.0, e2f.gray(1.0))])
    g1 = nd.noise(9.0, 6.0, 0.62, u)
    g2 = nd.noise(34.0, 4.0, 0.6, u)
    grain = nd.math("ADD", nd.math("MULTIPLY", g1, 0.6), nd.math("MULTIPLY", g2, 0.4))
    gr = nd.ramp(grain, [(0.36, e2f.gray(0.30)), (0.50, e2f.gray(0.80)), (0.64, e2f.gray(1.15))])
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", lim, gr), 1.75)
    # the active region
    d = Vector((0.80, -0.50, 0.33)).normalized()
    dot = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nd.l.new(u, dot.inputs[0])
    dot.inputs[1].default_value = d
    dw = nd.math("ADD", dot.outputs["Value"], nd.math("MULTIPLY", nd.math("SUBTRACT", g2, 0.5), 0.035))
    spot = nd.ramp(dw, [(0.955, e2f.gray(0)), (0.990, e2f.gray(1))])
    dark = nd.ramp(dw, [(0.9925, e2f.gray(0)), (0.9965, e2f.gray(1))])
    k = nd.math("MULTIPLY", k, nd.math("ADD", 1.0, nd.math("SUBTRACT", nd.math("MULTIPLY", spot, 0.55), nd.math("MULTIPLY", dark, 0.95))))
    fl = value(nd, "flash", 0.0)
    f = nd.math("MULTIPLY", spot, fl)
    c = nd.mix(nd.math("MINIMUM", f, 1.0), base, e2f.rgba(1, 0.93, 0.82))
    k = nd.math("ADD", k, nd.math("MULTIPLY", f, 14.0))
    k = nd.math("MULTIPLY", k, value(nd, "glow", glow))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", c)
    nd.set(em, "Strength", k)
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    return mat


def sun_globe(col, r, loc, parent, name, light=2.0, halo=True):
    """dict(root, ball, mat, light, halo_mat). root turns the Sun (its active region) about Z."""
    root = tm.root_at(name, loc, 0.0, col, parent)
    mat = mat_sun(name + "_m")
    b = tm.ball(name + "_ball", r, (0, 0, 0), col, mat, 96, root)
    b.visible_shadow = False
    li = bpy.data.lights.new(name + "_light", "POINT")
    li.energy, li.color, li.shadow_soft_size = light, (1.0, 0.55, 0.22), r
    lo = e2f.link(bpy.data.objects.new(name + "_light", li), col)
    P(lo, root)
    lo.visible_camera = False
    lo.visible_glossy = False
    out = {"root": root, "ball": b, "mat": mat, "light": li, "light_w": light, "halo_mat": None}
    if halo:   # a soft bloom shell, seen by the camera only
        hm, nd, o = bare(name + "_halo_m")
        lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
        fc = nd.math("SUBTRACT", 1.0, lw.outputs["Facing"])
        a = nd.ramp(fc, [(0.0, e2f.gray(0)), (0.25, e2f.gray(0.035)), (0.62, e2f.gray(0.30)), (0.80, e2f.gray(0.55))])
        em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(1.0, 0.42, 0.10)})
        nd.set(em, "Strength", nd.math("MULTIPLY", a, value(nd, "glow", 0.36)))
        add = nd.new("ShaderNodeAddShader")
        nd.l.new(em.outputs[0], add.inputs[0])
        nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
        geo = nd.new("ShaderNodeNewGeometry")   # one skin only: the far side is clear
        mix = nd.new("ShaderNodeMixShader")
        nd.l.new(geo.outputs["Backfacing"], mix.inputs[0])
        nd.l.new(add.outputs[0], mix.inputs[1])
        nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[2])
        nd.l.new(mix.outputs[0], o.inputs["Surface"])
        h = tm.ball(name + "_halo", r * 1.42, (0, 0, 0), col, hm, 64, root)
        for f in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
            setattr(h, f, False)
        out["halo_mat"] = hm
    return out


def set_sun(S, glow=None, flash=None, frame=None):
    """glow 0..1 (the lamp), flash 0..1 (its active region flares white)."""
    if glow is not None:
        set_val(S["mat"], "glow", glow, frame)
        if S["halo_mat"]:
            set_val(S["halo_mat"], "glow", 0.36 * glow, frame)
        S["light"].energy = S["light_w"] * glow
        if frame is not None:
            S["light"].keyframe_insert("energy", frame=frame)
    if flash is not None:
        set_val(S["mat"], "flash", flash, frame)


# ----------------------------------------------------------------------------- things that travel


def mat_glow(name, color, strength, soft=False, v=1.0, camera_only=False):
    """An emitter with a Value "glow"; soft = brighter where the surface faces the eye, see-through at the rim."""
    mat, nd, out = bare(name)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color)})
    g = value(nd, "glow", v)
    tr = nd.new("ShaderNodeBsdfTransparent")
    if soft:
        lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
        fc = nd.math("SUBTRACT", 1.0, lw.outputs["Facing"])
        nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("POWER", fc, 3.0), strength), g))
        add = nd.new("ShaderNodeAddShader")
        nd.l.new(em.outputs[0], add.inputs[0])
        nd.l.new(tr.outputs[0], add.inputs[1])
        nd.l.new(add.outputs[0], out.inputs["Surface"])
    else:
        nd.set(em, "Strength", nd.math("MULTIPLY", strength, g))
        mix = nd.new("ShaderNodeMixShader")
        nd.set(mix, 0, nd.math("MINIMUM", g, 1.0))
        nd.l.new(tr.outputs[0], mix.inputs[1])
        nd.l.new(em.outputs[0], mix.inputs[2])
        nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def mat_spun(name, color):
    """Spun glass lit from inside: Value "glow" (1 = lit)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.18, **{"Base Color": e2f.rgba(min(1, color[0] * 0.85), color[1] * 0.9, color[2] * 0.8 + 0.03), "Specular IOR Level": 0.8})
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    t = nd.math("DIVIDE", sep.outputs["X"], 0.070, clamp=True)
    nd.set(bsdf, "Emission Color", nd.ramp(t, [(0.0, e2f.rgba(color[0], color[1] * 0.45, color[2] * 0.25)), (0.6, e2f.rgba(*color)), (1.0, e2f.rgba(1.0, min(1, color[1] * 1.35), min(1, color[2] * 2.0)))]))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("ADD", 0.03, nd.math("MULTIPLY", nd.math("MULTIPLY", t, t), 0.30)), value(nd, "glow", 1.0)))
    return mat


PUFF_C, PUFF_S = (0.20, 0.0, 0.0), (0.98, 1.10, 1.30)     # the volume's box in units of L, W, W (center, half size)


def mat_puff(name, color, seed, tight=1.0):
    """The glowing body of a tuft, a small volume: a hot core in a billowing head, thin streamers trailing back
    toward the Sun (-X). It fills a unit ball scaled by PUFF_S. `tight` < 1 = a slimmer head. Value "glow"."""
    mat, nd, out = bare(name)
    M = nd.math
    co = nd.new("ShaderNodeTexCoord").outputs["Object"]
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    ln = nd.new("ShaderNodeVectorMath", operation="LENGTH")
    nd.l.new(co, ln.inputs[0])
    x = M("ADD", M("MULTIPLY", sep.outputs["X"], PUFF_S[0]), PUFF_C[0])     # in units of L, W, W
    y, z = M("MULTIPLY", sep.outputs["Y"], PUFF_S[1]), M("MULTIPLY", sep.outputs["Z"], PUFF_S[2])

    def vec(a, b_, c):
        n = nd.new("ShaderNodeCombineXYZ")
        for i, v in enumerate((a, b_, c)):
            nd.set(n, i, v)
        return n.outputs[0]

    billow = nd.noise(1.0, 4.0, 0.60, vec(M("ADD", M("MULTIPLY", x, 6.5), seed * 3.1), M("MULTIPLY", y, 2.8), M("MULTIPLY", z, 2.8)))
    hx = M("DIVIDE", M("SUBTRACT", x, 0.56), 0.36)
    d = nd.new("ShaderNodeVectorMath", operation="LENGTH")
    nd.l.new(vec(hx, M("DIVIDE", y, 0.80 * tight), M("DIVIDE", z, 0.98 * tight)), d.inputs[0])
    dist = d.outputs["Value"]
    dn = M("ADD", dist, M("MULTIPLY", M("SUBTRACT", billow, 0.5), 1.5))
    head = nd.ramp(dn, [(0.30, e2f.gray(0.55)), (0.62, e2f.gray(0.30)), (0.80, e2f.gray(0.42)), (0.98, e2f.gray(0.0))])
    core = nd.ramp(M("ADD", dist, M("MULTIPLY", M("SUBTRACT", billow, 0.5), 0.5)), [(0.0, e2f.gray(1.0)), (0.22, e2f.gray(0.75)), (0.55, e2f.gray(0.0))])
    # streamers: noise drawn out along X, in a cone that narrows toward the Sun and fades out
    st = nd.noise(1.0, 2.0, 0.55, vec(M("MULTIPLY", x, 1.1), M("ADD", M("MULTIPLY", y, 5.5), seed * 1.7), M("MULTIPLY", z, 5.5)))
    st = nd.ramp(st, [(0.50, e2f.gray(0.0)), (0.66, e2f.gray(1.0))])
    along = nd.ramp(M("DIVIDE", M("ADD", x, 0.75), 1.5), [(0.02, e2f.gray(0.0)), (0.55, e2f.gray(0.80)), (0.80, e2f.gray(0.0))])
    wide = M("MULTIPLY", M("ADD", M("MULTIPLY", M("ADD", x, 0.75), 0.60), 0.12), tight)
    rr = M("DIVIDE", M("SQRT", M("ADD", M("MULTIPLY", y, y), M("MULTIPLY", z, z))), M("MAXIMUM", wide, 0.05))
    cone = nd.ramp(rr, [(0.55, e2f.gray(1.0)), (1.0, e2f.gray(0.0))])
    tail = M("MULTIPLY", M("MULTIPLY", st, along), M("MULTIPLY", cone, 0.60))
    edge = nd.ramp(ln.outputs["Value"], [(0.86, e2f.gray(1.0)), (0.99, e2f.gray(0.0))])
    g = M("MULTIPLY", value(nd, "glow", 1.0), edge)
    body = M("MULTIPLY", M("ADD", M("MULTIPLY", head, 1.25), M("MULTIPLY", tail, 1.5)), g)
    hot = M("MULTIPLY", core, g)
    tot = M("ADD", body, M("MULTIPLY", hot, 2.6))
    em = nd.new("ShaderNodeEmission")
    white = e2f.rgba(1.0, min(1.0, color[1] * 0.75 + 0.36), min(1.0, color[2] * 1.3 + 0.16))
    nd.set(em, "Color", nd.mix(M("MINIMUM", M("MULTIPLY", hot, 1.6), 1.0), e2f.rgba(*color), white))
    nd.set(em, "Strength", M("MULTIPLY", tot, 42.0))
    ab = nd.new("ShaderNodeVolumeAbsorption", inputs={"Color": e2f.rgba(0.80, 0.35, 0.08)})
    nd.set(ab, "Density", M("MULTIPLY", body, 60.0))
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], add.inputs[0])
    nd.l.new(ab.outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], out.inputs["Volume"])
    return mat


def volumes(scene=None):
    """Settings for the little glowing volumes (called by track() and orrery())."""
    c = (scene or bpy.context.scene).cycles
    if hasattr(c, "volume_biased"):
        c.volume_biased = True
    c.volume_max_steps = 64


def tuft(col, parent, name, color=(1.0, 0.50, 0.08), seed=1, L=0.070, W=0.030, n=130, tight=1.0):
    """A tuft of spun glass shaped like a cloud thrown off the Sun: billows of fine curled threads, widest toward
    +X, trailing threads back to its tail (object origin). dict(root, mat, core_mat)."""
    r = tm.root_at(name, (0, 0, 0), 0.0, col, parent)
    rnd = random.Random(seed)
    mat = mat_spun(name + "_m", color)
    cu = bpy.data.curves.new(name + "_strands", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = 0.000050, 0, 3
    lobes = [(0.70, 0, 0, 0.66, 5), (0.58, 0, 0.62, 0.50, 4), (0.58, 0, -0.62, 0.48, 4), (0.44, 0.10, 0.30, 0.46, 2.5), (0.44, -0.10, -0.28, 0.46, 2.5), (0.60, 0.34, 0.10, 0.46, 2), (0.60, -0.34, 0.05, 0.46, 2),
             (0.30, 0, 0.02, 0.32, 1.6), (0.80, 0, 0.36, 0.34, 2), (0.80, 0, -0.38, 0.32, 2)]
    lobes = [(x * L * rnd.uniform(0.95, 1.05), y * W * tight, z * W * tight * rnd.uniform(0.9, 1.1), q * W * tight * rnd.uniform(0.9, 1.12), k) for x, y, z, q, k in lobes]

    def spline(pts):
        sp = cu.splines.new("NURBS")
        sp.points.add(len(pts) - 1)
        for p, c in zip(sp.points, pts):
            p.co = (*c, 1)
        sp.order_u, sp.use_endpoint_u = 4, True

    for i in range(n):
        x, y, z, q, _ = rnd.choices(lobes, [l_[4] for l_ in lobes])[0]
        ax = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        u = ax.orthogonal().normalized()
        v = ax.cross(u)
        q *= 1.05 - 0.55 * rnd.random() ** 1.8
        a0, da = rnd.uniform(0, 6.28), rnd.uniform(1.6, 4.4)
        off, grow, w1, p1 = rnd.uniform(-0.35, 0.35), rnd.uniform(-0.22, 0.30), rnd.uniform(0.04, 0.14), rnd.uniform(0, 6.28)
        pts = []
        for j in range(12):
            e = j / 11
            a = a0 + da * e
            k = q * (1 + grow * e + w1 * math.sin(a * 2.7 + p1))
            pts.append(Vector((x, y, z)) + (u * math.cos(a) + v * math.sin(a)) * k * math.sqrt(1 - off * off) + ax * (off * q + 0.10 * q * math.sin(a * 1.9 + p1)))
        spline(pts)
    for i in range(34):        # the trailing threads
        x, y, z, q, _ = rnd.choice(lobes[:7])
        end = Vector((x + q * rnd.uniform(-0.2, 0.5), y + q * rnd.uniform(-0.7, 0.7), z + q * rnd.uniform(-0.9, 0.9)))
        s0 = Vector((-L * rnd.uniform(0.10, 0.72), rnd.gauss(0, 0.0026) * tight, rnd.gauss(0, 0.0036) * tight))
        p1 = rnd.uniform(0, 6.28)
        spline([s0.lerp(end, j / 8) + Vector((0, 0.0012 * math.sin(j * 1.1 + p1), 0.0016 * math.sin(j * 0.9 + 2 * p1) - 0.25 * (end.z - s0.z) * math.sin(math.pi * j / 8))) for j in range(9)])
    cu.materials.append(mat)
    P(e2f.link(bpy.data.objects.new(name + "_strands", cu), col), r)
    core = mat_puff(name + "_core_m", color, seed, tight)
    b = tm.ball(name + "_core", 1.0, (PUFF_C[0] * L, 0, 0), col, core, 32, r)
    b.scale = (PUFF_S[0] * L, PUFF_S[1] * W, PUFF_S[2] * W)
    b.visible_shadow = False
    return {"root": r, "mat": mat, "core_mat": core}


def envelope(col, parent, name, w=0.034, h=0.022):
    """A small cream envelope standing up, its flap and a red wax seal toward -Y; origin at the middle of its foot."""
    r = tm.root_at(name, (0, 0, 0), 0.0, col, parent)
    paper = cached("env_paper", lambda: tm.mat_paper("trk_env", (0.66, 0.60, 0.47)))
    flap = cached("env_flap", lambda: tm.mat_paper("trk_env_flap", (0.58, 0.52, 0.40)))
    bx(name + "_body", (w, 0.0016, h), (0, 0, h / 2), col, paper, r, 0.0003)

    def tri(bm):
        f = [bm.verts.new(p) for p in ((-w / 2 + 0.0004, -0.0009, h - 0.0003), (0, -0.0017, h * 0.40), (w / 2 - 0.0004, -0.0009, h - 0.0003), (0, -0.0009, h - 0.0003))]
        g = bmesh.ops.extrude_face_region(bm, geom=[bm.faces.new(f)])
        for v in [e for e in g["geom"] if isinstance(e, bmesh.types.BMVert)]:
            v.co.y -= 0.0004
    multi(name + "_flap", tri, col, flap, r)
    ink = pm("env_line", (0.20, 0.16, 0.10), 0.8)
    for s in (-1, 1):
        tm.rod(f"{name}_fold{s}", (s * (w / 2 - 0.0006), -0.0008, 0.0006), (s * w * 0.07, -0.0008, h * 0.46), 0.00013, col, ink, r, 6)
    seal = e2f.lathe(name + "_seal", [(0, 0), (0, 0.0030), (0.0006, 0.0033), (0.0011, 0.0027), (0.0009, 0.0018), (0.0009, 0)], 20, col, [pm("wax", (0.36, 0.010, 0.008), 0.28, **{"Coat Weight": 0.4})])
    seal.location, seal.rotation_euler = (0, -0.0020, h * 0.43), (0, 0, -math.pi / 2)
    P(seal, r)
    return r


def small_craft(col, parent, name, span=0.040, loc=(0, 0, 0)):
    """A generic science spacecraft: a gold-foil box, two blue panel wings, a dish and a boom; the panels face -X (the
    Sun). dict(root, lamp_mat): Value "glow" of its signal lamp (0 = off)."""
    r = tm.root_at(name, loc, 0.0, col, parent)
    m = tm.mats()
    k = span / 0.040
    r.scale = (k, k, k)
    foil = cached("craft_foil", lambda: e2f.mat_metal("trk_foil", (0.80, 0.52, 0.17), 0.30, 0.0))
    solar = cached("craft_solar", lambda: tm.mat_solar("trk_solar", cell=0.0022))
    bx(name + "_bus", (0.0080, 0.0090, 0.0100), (0, 0, 0), col, foil, r, 0.0005)
    bx(name + "_deck", (0.0012, 0.0104, 0.0114), (-0.0046, 0, 0), col, m["white"], r, 0.0003)
    for s in (-1, 1):
        tm.rod(f"{name}_yoke{s}", (-0.002, s * 0.0045, 0), (-0.002, s * 0.0075, 0), 0.0005, col, m["alu"], r, 8)
        bx(f"{name}_wing{s}", (0.0009, 0.0126, 0.0098), (-0.002, s * 0.0138, 0), col, solar, r, 0.0)
        bx(f"{name}_wingf{s}", (0.0005, 0.0132, 0.0104), (-0.002, s * 0.0138, 0), col, m["alu"], r, 0.0)
    dish = e2f.lathe(name + "_dish", [(0.0, 0), (0.0004, 0.0016), (0.0018, 0.0040), (0.0021, 0.0040), (0.0009, 0.0016), (0.0005, 0)], 28, col, [m["white"]])
    dish.location = (0.0044, 0, 0.001)
    P(dish, r)
    tm.rod(name + "_feed", (0.0044, 0, 0.001), (0.0074, 0, 0.001), 0.0002, col, m["alu"], r, 6)
    tm.rod(name + "_boom", (0.001, 0.001, 0.005), (0.004, 0.003, 0.0165), 0.00025, col, m["alu"], r, 6)
    tm.ball(name + "_tip", 0.0007, (0.004, 0.003, 0.0165), col, m["white"], 10, r)
    lamp = mat_glow(name + "_lamp_m", (1.0, 0.30, 0.10), 9.0, v=0.0)
    tm.ball(name + "_lamp", 0.0012, (-0.0010, -0.0030, 0.0056), col, lamp, 14, r)
    return {"root": r, "lamp_mat": lamp}


def set_craft(c, lamp, frame=None):
    """The craft's signal lamp, 0..1 (above 1 = a flash): its readout spikes."""
    set_val(c["lamp_mat"], "glow", lamp, frame)


# ----------------------------------------------------------------------------- the three small models of shot 13


def round_base(col, parent, name, r=0.050, h=0.016):
    tm.vlathe(name + "_base", [(0, 0), (0, r), (h * 0.35, r), (h * 0.55, r * 0.94), (h, r * 0.88), (h, 0)], 72, col, [turned()], parent=parent)
    tm.tube(name + "_basering", r * 0.60, r * 0.66, h, h + 0.0008, col, brass(), parent=parent, seg=64)
    return h


def helmet(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="helmet", R=0.047):
    """A white space-suit helmet on a turned stand, its dark gold visor empty. dict(root)."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    h = round_base(col, r, name)
    white = cached("suit_white", lambda: e2f.mat_plain("trk_suit_white", (0.70, 0.70, 0.68), 0.26, **{"Coat Weight": 0.5, "Coat Roughness": 0.08}))
    gray = pm("suit_gray", (0.20, 0.21, 0.22), 0.45)
    rubber = pm("suit_rubber", (0.015, 0.015, 0.016), 0.6)
    tm.vlathe(name + "_post", [(h, 0), (h, 0.011), (h + 0.006, 0.006), (h + 0.022, 0.006), (h + 0.027, 0.012), (h + 0.027, 0)], 40, col, [brass()], parent=r)
    z0 = h + 0.027
    tm.vlathe(name + "_neck", [(z0, 0), (z0, 0.037), (z0 + 0.0025, 0.0395), (z0 + 0.0065, 0.0395), (z0 + 0.0075, 0.0365), (z0 + 0.011, 0.0365), (z0 + 0.012, 0.0385), (z0 + 0.0155, 0.0385), (z0 + 0.017, 0.034), (z0 + 0.017, 0)],
              72, col, [m["alu"]], parent=r)
    zc = z0 + 0.017 + R * 0.72
    shell = tm.ball(name + "_shell", R, (0, 0.003, zc), col, white, 72, r)
    shell.scale = (1.0, 1.05, 0.97)     # its lathe axis is X
    # visor: a patch of a slightly larger ball with a rounded outline
    Rv = R * 1.045

    def pt(u, v, k):
        """u, v in the unit disk -> a point of the visor at radius k."""
        az, el = rad(66) * u, rad(5) + rad(37) * v
        return Vector((k * math.cos(el) * math.sin(az), -k * math.cos(el) * math.cos(az) + 0.0015, zc + k * math.sin(el)))

    def edge(a, e=0.62):
        c, s = math.cos(a), math.sin(a)
        return math.copysign(abs(c) ** e, c), math.copysign(abs(s) ** e, s)

    def vis(bm):
        n, rings = 96, 14
        prev = [bm.verts.new(pt(0, 0, Rv))]
        for j in range(1, rings + 1):
            cur = [bm.verts.new(pt(*(q * j / rings for q in edge(2 * math.pi * i / n)), Rv)) for i in range(n)]
            for i in range(n):
                i2 = (i + 1) % n
                bm.faces.new((prev[0], cur[i], cur[i2]) if j == 1 else (prev[i], cur[i], cur[i2], prev[i2]))
            prev = cur
    gold = cached("visor", lambda: e2f.mat_metal("trk_visor", (0.165, 0.092, 0.026), 0.085, 0.0))
    multi(name + "_visor", vis, col, gold, r, 60)
    ring = [pt(*edge(2 * math.pi * i / 96), Rv * 0.997) for i in range(97)]
    tm.wire(name + "_trim", ring, 0.0022, col, white, r, smooth=False)
    tm.wire(name + "_seal", [pt(*(q * 0.955 for q in edge(2 * math.pi * i / 96)), Rv * 1.004) for i in range(97)], 0.0008, col, rubber, r, smooth=False)
    # hinge discs at the ears, a lamp housing on each temple, a crest seam
    for s in (-1, 1):
        d = e2f.lathe(f"{name}_ear{s}", [(0, 0), (0, 0.0125), (0.003, 0.0125), (0.0045, 0.0105), (0.0045, 0.006), (0.0035, 0.0055), (0.0035, 0)], 40, col, [gray])
        d.location, d.rotation_euler = (s * R * 0.955, 0.004, zc + 0.002), (0, 0, 0 if s > 0 else math.pi)
        P(d, r)
        l_ = e2f.lathe(f"{name}_light{s}", [(0, 0), (0, 0.0052), (0.012, 0.0058), (0.012, 0.0046), (0.0105, 0.0042), (0.0105, 0)], 28, col, [white, pm("lens", (0.55, 0.60, 0.62), 0.08, 0.6)], edge_mats=[0, 0, 0, 0, 1, 1])
        l_.location, l_.rotation_euler = (s * R * 0.80, -0.006, zc + R * 0.66), (0, 0, -math.pi / 2)
        P(l_, r)
    return {"root": r}


def satellite(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="satellite"):
    """A small generic satellite on a brass stand. dict(root, body)."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    h = round_base(col, r, name, 0.042)
    tm.rod(name + "_post", (0, 0, h), (0, 0, 0.088), 0.0022, col, brass(), r, 16)
    tm.vlathe(name + "_collar", [(h, 0), (h, 0.007), (h + 0.005, 0.004), (h + 0.005, 0)], 24, col, [brass()], parent=r)
    b = tm.root_at(name + "_body", (0, 0, 0.106), 0.0, col, r)
    b.rotation_euler = (rad(12), rad(-12), rad(-14))
    foil = cached("sat_foil", lambda: tm.mat_foil("trk_sat_foil"))
    bx(name + "_bus", (0.028, 0.026, 0.036), (0, 0, 0), col, foil, b, 0.0012)
    bx(name + "_top", (0.030, 0.028, 0.0025), (0, 0, 0.0190), col, m["white"], b, 0.0005)
    bx(name + "_bottom", (0.030, 0.028, 0.0025), (0, 0, -0.0190), col, m["white"], b, 0.0005)
    bx(name + "_rad", (0.020, 0.0012, 0.024), (0, -0.0134, 0.002), col, m["alu"], b, 0.0003)
    solar = cached("sat_solar", lambda: tm.mat_solar("trk_sat_solar", cell=0.0052))
    solar_tree(solar)
    for s in (-1, 1):
        tm.rod(f"{name}_yoke{s}", (s * 0.014, 0, 0), (s * 0.024, 0, 0), 0.0010, col, m["alu"], b, 10)
        for i in range(3):
            x = s * (0.0345 + i * 0.0215)
            bx(f"{name}_p{s}{i}", (0.0204, 0.0010, 0.030), (x, 0, 0), col, m["alu"], b, 0.0002)
            bx(f"{name}_c{s}{i}", (0.0192, 0.0004, 0.0288), (x, -0.0007, 0), col, solar, b, 0.0)
    dish = e2f.lathe(name + "_dish", [(0.0, 0), (0.0008, 0.005), (0.0045, 0.0125), (0.0052, 0.0125), (0.0018, 0.005), (0.0010, 0)], 48, col, [m["white"]])
    dish.location, dish.rotation_euler = (0.004, -0.018, 0.026), (0, 0, 0)
    dish.rotation_euler = Vector((0.15, -0.75, 0.65)).to_track_quat("X", "Z").to_euler()
    P(dish, b)
    tm.rod(name + "_dpost", (0.004, -0.004, 0.019), (0.004, -0.017, 0.0255), 0.0010, col, m["alu"], b, 8)
    d = Vector((0.15, -0.75, 0.65)).normalized()
    c = Vector((0.004, -0.018, 0.026))
    tm.rod(name + "_feed", c, c + d * 0.011, 0.0004, col, m["alu"], b, 6)
    tm.ball(name + "_horn", 0.0014, c + d * 0.011, col, m["dark"], 12, b)
    for x in (-0.008, 0.012):
        tm.rod(f"{name}_ant{x}", (x, 0.006, 0.020), (x, 0.006, 0.034), 0.0004, col, m["alu"], b, 6)
    return {"root": r, "body": b}


def solar_tree(mat):
    """tm.mat_solar rules its cells along object Y and Z; the satellite's panels lie in XZ, so swap Y for X."""
    for l_ in list(mat.node_tree.links):
        if l_.from_node.type == "SEPXYZ" and l_.from_socket.name == "Y":
            to, src = l_.to_socket, l_.from_node.outputs["X"]
            mat.node_tree.links.remove(l_)
            mat.node_tree.links.new(src, to)


def polar_xy(lon, lat, R, south=50.0):
    """Azimuthal chart of the Arctic: R at `south` degrees; 90 W at the bottom (-Y)."""
    q = R * (90 - lat) / (90 - south)
    a = np.radians(np.asarray(lon) + 0.0)
    return q * np.cos(a), q * np.sin(a)


def polar_chart(col, parent, name, R, z):
    """A round paper chart of the Arctic lying at height z: coasts, latitude rings, meridians, a red route over the pole."""
    n, k = 180, 60
    lon = np.linspace(-180, 180, n, endpoint=False)
    q = np.linspace(0.0, 1.0, k + 1)[1:]
    verts, lo, la = [(0, 0, 0)], [0.0], [90.0]
    for t in q:
        lat = 90 - 40.0 * t
        x, y = polar_xy(lon, lat, R)
        verts += [(a, b, 0) for a, b in zip(x, y)]
        lo += list(lon)
        la += [lat] * n
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    faces += [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(k - 1) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    lo, la = np.array(lo), np.array(la)
    _write_mask(me, *land_mask(lo, la), la)
    me.materials.append(cached("chart_mat", lambda: mat_earth("trk_chart", chart=True)))
    me.update()
    o = P(e2f.link(bpy.data.objects.new(name, me), col), parent)
    o.location = (0, 0, z)
    ink = pm("chart_ink", (0.10, 0.13, 0.17), 0.8)
    for lat in (80, 70, 60):
        rr = R * (90 - lat) / 40.0
        tm.tube(f"{name}_lat{lat}", rr - 0.00016, rr + 0.00016, z, z + 0.00012, col, ink, parent=parent, seg=96)

    def mer(bm):
        for a in range(0, 360, 30):
            bm_box(bm, R * 0.03, R, -0.00012, 0.00012, z, z + 0.00012, Matrix.Rotation(rad(a), 4, "Z"))
    multi(name + "_mer", mer, col, ink, parent)
    return o


def airliner(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="airliner", R=0.070):
    """A generic white airliner on a brass wire over a round chart of the Arctic. dict(root, plane)."""
    r = tm.root_at(name, loc, yaw, col, parent)
    m = tm.mats()
    h = 0.014
    tm.vlathe(name + "_base", [(0, 0), (0, R + 0.008), (h * 0.5, R + 0.008), (h, R + 0.0045), (h, 0)], 96, col, [turned()], parent=r)
    tm.tube(name + "_rim", R - 0.0004, R + 0.0030, h - 0.001, h + 0.0012, col, brass(), parent=r, seg=96)
    polar_chart(col, r, name + "_chart", R, h + 0.0004)
    red = pm("route", (0.50, 0.018, 0.012), 0.5)
    pts = [Vector((-0.050 + 0.1 * t, -0.040 + 0.074 * t - 0.018 * math.sin(math.pi * t), h + 0.0009)) for t in [i / 26 for i in range(27)]]
    for i in range(0, 26, 2):
        tm.rod(f"{name}_dash{i}", pts[i], pts[i + 1], 0.00055, col, red, r, 6)
    a = tm.root_at(name + "_plane", (0.004, -0.004, 0.082), 0.0, col, r)
    a.rotation_euler = (rad(-9), rad(-5), rad(28))
    white = cached("suit_white", lambda: e2f.mat_plain("trk_suit_white", (0.70, 0.70, 0.68), 0.26, **{"Coat Weight": 0.5, "Coat Roughness": 0.08}))
    gray, dark, blue = pm("air_gray", (0.38, 0.39, 0.40), 0.35, 0.3), pm("air_dark", (0.018, 0.022, 0.030), 0.15), pm("air_blue", (0.030, 0.085, 0.20), 0.3, **{"Coat Weight": 0.5})
    rf = 0.0063
    prof = [(-0.058, 0), (-0.0575, 0.0010), (-0.050, 0.0024), (-0.036, 0.0050), (-0.024, rf), (0.036, rf), (0.043, rf * 0.92), (0.048, rf * 0.72), (0.0515, rf * 0.45), (0.0532, rf * 0.18), (0.0536, 0)]
    P(e2f.lathe(name + "_fuse", prof, 48, col, [white], smooth_angle=60), a)
    # the wings: tapered, swept, slightly raised at the tips
    def wing(bm, root_x, chord, tip_x, tip_c, span, th, z, dih, s, y0=0.0):
        sec = [(0.0, 0.0), (0.12, 0.5), (0.35, 0.62), (0.7, 0.35), (1.0, 0.0), (0.6, -0.22), (0.2, -0.38)]
        a_ = [bm.verts.new((root_x - chord * u, s * y0, z + th * w)) for u, w in sec]
        b_ = [bm.verts.new((tip_x - tip_c * u, s * (y0 + span), z + dih + th * 0.35 * w)) for u, w in sec]
        bm.faces.new(a_)
        bm.faces.new(list(reversed(b_)))
        for i in range(len(sec)):
            j = (i + 1) % len(sec)
            bm.faces.new((a_[i], b_[i], b_[j], a_[j]))
    for s in (-1, 1):
        multi(f"{name}_wing{s}", lambda bm: wing(bm, 0.015, 0.024, -0.017, 0.0065, 0.052, 0.0028, -0.0028, 0.0055, s, 0.002), col, white, a, 50)
        multi(f"{name}_stab{s}", lambda bm: wing(bm, -0.043, 0.0115, -0.054, 0.0045, 0.018, 0.0013, 0.0016, 0.0014, s, 0.001), col, white, a, 50)
        e = e2f.lathe(f"{name}_eng{s}", [(-0.0070, 0), (-0.0070, 0.0014), (-0.0050, 0.0022), (0.0040, 0.0030), (0.0058, 0.0028), (0.0060, 0.0024), (0.0044, 0.0021), (0.0044, 0)], 28, col, [gray, dark], edge_mats=[1, 0, 0, 0, 0, 1, 1, 1])
        e.location = (0.0085, s * 0.0185, -0.0058)
        P(e, a)
        bx(f"{name}_pyl{s}", (0.009, 0.0008, 0.0030), (0.0040, s * 0.0185, -0.0026), col, white, a, 0.0002)
        for i in range(26):     # windows
            bx(f"{name}_w{s}{i}", (0.0010, 0.0003, 0.0013), (-0.026 + i * 0.0026, s * rf * 0.985, 0.0013), col, dark, a, 0.0)

    def fin(bm):
        q = [(-0.038, 0.004), (-0.050, 0.0205), (-0.0565, 0.0205), (-0.0535, 0.002)]
        f = [[bm.verts.new((x, s * (0.0006 if z > 0.01 else 0.0009), z)) for x, z in q] for s in (-1, 1)]
        bm.faces.new(f[0])
        bm.faces.new(list(reversed(f[1])))
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((f[0][i], f[1][i], f[1][j], f[0][j]))
    multi(name + "_fin", fin, col, blue, a)
    for s in (-1, 1):     # cockpit glass
        for i, (px, py, w) in enumerate(((0.0479, 0.0024, 0.0030), (0.0459, 0.0045, 0.0026))):
            bx(f"{name}_ck{s}{i}", (0.0006, w, 0.0016), (px, s * py, 0.0031 - i * 0.0002), col, dark, a, 0.0, (0, -38, s * (18 + 42 * i)))
    # the wire that holds it: a brass rod from beside the pole, bent under the belly
    bpy.context.view_layer.update()
    tm.wire(name + "_wire", [(0.004, -0.004, h), (0.004, -0.004, 0.050), (0.004, -0.004, 0.0775)], 0.0011, col, brass(), r, smooth=False)
    tm.vlathe(name + "_foot", [(h, 0), (h, 0.0046), (h + 0.004, 0.0022), (h + 0.004, 0)], 24, col, [brass()], loc=(0.004, -0.004, 0), parent=r)
    return {"root": r, "plane": a}


def icons(col, loc=(0, 0, 0), parent=None, name="icons", spacing=0.215):
    """Helmet, satellite, airliner side by side (x = -spacing, 0, +spacing). dict(root, helmet, satellite, airliner)."""
    r = tm.root_at(name, loc, 0.0, col, parent)
    return {"root": r, "helmet": helmet(col, (-spacing, 0, 0), 14.0, r), "satellite": satellite(col, (0, 0, 0), 0.0, r), "airliner": airliner(col, (spacing, 0, 0), 0.0, r)}
