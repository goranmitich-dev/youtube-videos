"""Titan (video 15, photoreal remake), set SEA: the pieces sea.py puts together. Sizes in meters.

  shading   air_group / water_group   the sky (or the murk) as one function of direction, used by the world and by
                                      every material's distance fade, so far things melt into exactly what is behind
            add_fade(mat, ...)        the cheap distance fade itself: no volume, no noise, no extra samples
            clock(nd)                 a Value node "clock" (seconds) that all moving textures use
  water     ocean(...), mat_water(...), mat_surface_below(...)
  models    support_ship, launch_platform, tow_line, bow, sea_floor, motes, flakes, car, container, house
Everything is generic: no names, no numbers, no flags, no people.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Vector
from mathutils import noise as mnoise

import e2f
import pad as P

CLOCKS = []            # (node tree, socket) of every clock; sea.animate() keys them


# ----------------------------------------------------------------------------- shading helpers


def smooth(nd, x, a, b):
    """Smoothstep from 0 at a to 1 at b (a may be larger than b)."""
    n = nd.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    nd.set(n, "Value", x)
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
    return n.outputs["Result"]


def _v3(c):
    return c[:3] if isinstance(c, tuple) else c


def vscale(nd, col, k):
    n = nd.new("ShaderNodeVectorMath", operation="SCALE")
    nd.set(n, 0, _v3(col))
    nd.set(n, "Scale", k)
    return n.outputs[0]


def vadd(nd, a, b):
    n = nd.new("ShaderNodeVectorMath", operation="ADD")
    nd.set(n, 0, _v3(a))
    nd.set(n, 1, _v3(b))
    return n.outputs[0]


def dot(nd, a, b):
    n = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nd.set(n, 0, a)
    nd.set(n, 1, b)
    return n.outputs["Value"]


def noise4(nd, vec, scale, w, detail=3.0, rough=0.55):
    n = nd.new("ShaderNodeTexNoise", noise_dimensions="4D", inputs={"Scale": scale, "Detail": detail, "Roughness": rough})
    nd.l.new(vec, n.inputs["Vector"])
    nd.set(n, "W", w)
    return n.outputs[0]


def value(nd, name, v=0.0):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def clock(nd):
    if "clock" in nd.n:
        return nd.n["clock"].outputs[0]
    s = value(nd, "clock")
    CLOCKS.append((nd.tree, s))
    return s


def _group(name):
    g = bpy.data.node_groups.new(name, "ShaderNodeTree")
    g.interface.new_socket("Dir", in_out="INPUT", socket_type="NodeSocketVector")
    g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Plain", in_out="OUTPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Thick", in_out="OUTPUT", socket_type="NodeSocketFloat")
    nd = e2f.Nodes(g)
    return g, nd, nd.new("NodeGroupInput").outputs["Dir"], nd.new("NodeGroupOutput")


def sun_vector(elevation, azimuth):
    """Unit vector toward the sun; azimuth in degrees from +X toward +Y."""
    e, a = math.radians(elevation), math.radians(azimuth)
    return (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))


def air_group(stops, sun=(20.0, 90.0), glow=(0, 0, 0), glow_pow=8.0, halo=(0, 0, 0), halo_pow=250.0, cover=0.5, lit=(1, 1, 1),
              dark=(0.5, 0.5, 0.5), cloud=0.0, cloud_scale=1.0, soft=0.10, stretch=(1.0, 1.0)):
    """The sky as a function of direction. stops = [(sine of the elevation, color)]. Outputs: Color (with clouds) and
    Plain (the haze at the horizon in that direction: what a far-off thing fades to). Directions below the horizon
    give the horizon, so the edge of the sea never shows."""
    g, nd, d, out = _group("air")
    s = P._sep(nd, d)
    up = nd.math("MAXIMUM", s["Z"], 0.0)
    flat = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(s["X"], flat.inputs["X"])
    nd.l.new(s["Y"], flat.inputs["Y"])
    nz = nd.new("ShaderNodeVectorMath", operation="NORMALIZE")
    nd.l.new(flat.outputs[0], nz.inputs[0])
    sv = Vector(sun_vector(*sun))
    near = nd.math("MAXIMUM", dot(nd, d, tuple(sv)), 0.0)
    near_h = nd.math("MAXIMUM", dot(nd, nz.outputs[0], tuple(Vector((sv.x, sv.y, 0)).normalized())), 0.0)
    low = nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", up, 3.2), clamp=True)
    base = nd.ramp(up, stops)
    g_h = vscale(nd, e2f.rgba(*glow)[:3], nd.math("POWER", near_h, glow_pow))
    col = vadd(nd, base, vscale(nd, g_h, nd.math("POWER", low, 2.0)))
    col = vadd(nd, col, vscale(nd, halo, nd.math("POWER", near, halo_pow)))
    plain = vadd(nd, stops[0][1][:3], g_h)
    if cloud:
        den = nd.math("ADD", up, 0.11)
        uv = nd.new("ShaderNodeCombineXYZ")
        nd.l.new(nd.math("MULTIPLY", nd.math("DIVIDE", s["X"], den), stretch[0]), uv.inputs["X"])
        nd.l.new(nd.math("MULTIPLY", nd.math("DIVIDE", s["Y"], den), stretch[1]), uv.inputs["Y"])
        nd.l.new(nd.math("MULTIPLY", clock(nd), 0.004), uv.inputs["Z"])
        n1 = nd.noise(0.8 * cloud_scale, 8.0, 0.56, uv.outputs[0])
        sh = nd.new("ShaderNodeVectorMath", operation="ADD")
        nd.l.new(uv.outputs[0], sh.inputs[0])
        sh.inputs[1].default_value = (sv.x * 0.13, sv.y * 0.13, 0)
        n2 = nd.noise(0.8 * cloud_scale, 8.0, 0.56, sh.outputs[0])
        m = smooth(nd, n1, 1 - cover - soft, 1 - cover + soft)
        shade = nd.math("ADD", 0.5, nd.math("MULTIPLY", nd.math("SUBTRACT", n1, n2), 5.0), clamp=True)
        body = nd.mix(shade, e2f.rgba(*dark), e2f.rgba(*lit))
        k = nd.math("MULTIPLY", nd.math("MULTIPLY", m, nd.math("MULTIPLY", up, 7.0, clamp=True)), cloud)
        col = nd.mix(k, col, body)
    nd.l.new(col, out.inputs["Color"])
    nd.l.new(plain, out.inputs["Plain"])
    return g


def water_group(stops, light=(0.0, 0.0, 1.0), tight=6.0, shafts=0.8, depth=0.0, shaft_scale=4.0):
    """The murk as a function of direction and of the Value node "depth" (0 at the surface, 1 at the sea floor).
    stops = [(depth, level color, up color, down color, light patch color)]. `light` points at the brightest spot;
    shafts of light fan out from it (they turn slowly with the clock)."""
    g, nd, d, out = _group("water")
    dep = value(nd, "depth", depth)
    pos = [s[0] for s in stops]
    ramps = []
    for i in range(1, 5):
        if len(stops) == 1:
            ramps.append(tuple(stops[0][i]))
        else:
            ramps.append(nd.ramp(dep, [(p, s[i]) for p, s in zip(pos, stops)]))
    level, upc, down, patch = ramps
    s = P._sep(nd, d)
    up = nd.math("POWER", nd.math("MAXIMUM", s["Z"], 0.0), 1.15)
    dn = nd.math("POWER", nd.math("MAXIMUM", nd.math("MULTIPLY", s["Z"], -1.0), 0.0), 0.62)
    col = nd.mix(up, level, upc)
    col = nd.mix(dn, col, down)
    L = Vector(light).normalized()
    a = L.cross(Vector((0, 1, 0))).normalized()
    b = L.cross(a).normalized()
    c = nd.math("MAXIMUM", dot(nd, d, tuple(L)), 0.0)
    ab = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(dot(nd, d, tuple(a)), ab.inputs["X"])
    nd.l.new(dot(nd, d, tuple(b)), ab.inputs["Y"])
    r = nd.new("ShaderNodeVectorMath", operation="LENGTH")
    nd.l.new(ab.outputs[0], r.inputs[0])
    unit = nd.new("ShaderNodeVectorMath", operation="NORMALIZE")
    nd.l.new(ab.outputs[0], unit.inputs[0])
    n1 = noise4(nd, unit.outputs[0], shaft_scale, nd.math("MULTIPLY", clock(nd), 0.10), 2.0, 0.6)
    n2 = noise4(nd, unit.outputs[0], shaft_scale * 3.1, nd.math("MULTIPLY", clock(nd), 0.17), 1.0, 0.5)
    ray = nd.math("MULTIPLY", smooth(nd, n1, 0.42, 0.72), nd.math("ADD", 0.35, smooth(nd, n2, 0.35, 0.7)))
    body = nd.math("POWER", c, tight)
    wide = nd.math("POWER", nd.math("MULTIPLY", nd.math("ADD", dot(nd, d, tuple(L)), 0.45), 0.69, clamp=True), max(1.5, tight * 0.35))
    off = smooth(nd, r.outputs["Value"], 0.02, 0.45)            # no spokes in the middle of the patch
    k = nd.math("ADD", body, nd.math("MULTIPLY", nd.math("MULTIPLY", ray, nd.math("MULTIPLY", wide, off)), shafts))
    col = vadd(nd, col, vscale(nd, patch, k))
    nd.l.new(col, out.inputs["Color"])
    nd.l.new(col, out.inputs["Plain"])
    # in the descent the sea floor stays hidden until the camera is nearly there
    if len(stops) > 1:
        nd.l.new(nd.math("ADD", 1.0, nd.math("MULTIPLY", smooth(nd, dep, 0.86, 0.60), 7.0)), out.inputs["Thick"])
    else:
        out.inputs["Thick"].default_value = 1.0
    return g


def use_group(nd, g, d, out="Color"):
    n = nd.new("ShaderNodeGroup")
    n.node_tree = g
    nd.l.new(d, n.inputs["Dir"])
    return n.outputs[out]


def world_from(scene, g, strength=1.0):
    w = e2f.world(scene, (0, 0, 0), strength)
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    tc = nd.new("ShaderNodeTexCoord")
    nd.set(bg, "Color", use_group(nd, g, tc.outputs["Generated"]))
    w.cycles.sampling_method = "MANUAL"
    w.cycles.sample_map_resolution = 512
    return w


def view_dir(nd):
    geo = nd.new("ShaderNodeNewGeometry")
    return vscale(nd, geo.outputs["Incoming"], -1.0)


def add_fade(mat, g, density, limit=1.0, start=0.0, thick=False):
    """Fade a finished material into group g with distance from the camera: 1 - exp(-density * meters)."""
    if mat.get("faded"):
        return mat
    mat["faded"] = True
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    if not out.inputs["Surface"].links:
        return mat
    old = out.inputs["Surface"].links[0].from_socket
    cd = nd.new("ShaderNodeCameraData")
    lp = nd.new("ShaderNodeLightPath")
    dist = nd.math("MAXIMUM", nd.math("SUBTRACT", cd.outputs["View Distance"], start), 0.0)
    if thick:
        dist = nd.math("MULTIPLY", dist, use_group(nd, g, view_dir(nd), "Thick"))
    f = nd.math("SUBTRACT", 1.0, nd.math("EXPONENT", nd.math("MULTIPLY", dist, -density)))
    f = nd.math("MULTIPLY", nd.math("MULTIPLY", f, limit), lp.outputs["Is Camera Ray"])
    em = nd.new("ShaderNodeEmission")
    nd.l.new(use_group(nd, g, view_dir(nd), "Plain"), em.inputs["Color"])
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(f, mx.inputs[0])
    nd.l.new(old, mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat


def add_snow(mat, g):
    """Cover a finished material's upward faces with snow by the group's Value node "snow"."""
    if mat.get("snowed"):
        return mat
    mat["snowed"] = True
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    old = out.inputs["Surface"].links[0].from_socket
    n = nd.new("ShaderNodeGroup")
    n.node_tree = g
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(n.outputs["Mask"], mx.inputs[0])
    nd.l.new(old, mx.inputs[1])
    nd.l.new(n.outputs["Snow"], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


def snow_group(level=0.0):
    g = bpy.data.node_groups.new("lot_snow", "ShaderNodeTree")
    g.interface.new_socket("Mask", in_out="OUTPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Snow", in_out="OUTPUT", socket_type="NodeSocketShader")
    nd = e2f.Nodes(g)
    out = nd.new("NodeGroupOutput")
    snow = value(nd, "snow", level)
    geo = nd.new("ShaderNodeNewGeometry")
    nz = P._sep(nd, geo.outputs["Normal"])["Z"]
    pos = geo.outputs["Position"]
    big = nd.noise(0.35, 4.0, 0.6, pos)
    fine = nd.noise(14.0, 4.0, 0.7, pos)
    n = nd.math("ADD", nd.math("MULTIPLY", big, 0.55), nd.math("MULTIPLY", fine, 0.45))
    face = smooth(nd, nd.math("ADD", nz, nd.math("MULTIPLY", nd.math("SUBTRACT", fine, 0.5), 0.35)), 0.45, 0.80)
    grow = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("ADD", nd.math("MULTIPLY", snow, 1.0), 0.22), n), 4.0, clamp=True)
    grow = nd.math("MULTIPLY", grow, nd.math("MULTIPLY", snow, 12.0, clamp=True))
    nd.l.new(nd.math("MULTIPLY", face, grow), out.inputs["Mask"])
    b = nd.new("ShaderNodeBsdfDiffuse")
    nd.set(b, "Color", nd.mix(big, e2f.rgba(0.56, 0.59, 0.64), e2f.rgba(0.80, 0.82, 0.86)))
    nd.l.new(nd.bump(nd.noise(3.0, 6.0, 0.6, pos), strength=0.35, distance=0.05), b.inputs["Normal"])
    nd.l.new(b.outputs[0], out.inputs["Snow"])
    return g


def glow_mat(name, color, strength, alpha=None):
    """Light added over what is behind (a transparent emitter); returns (mat, nd, emission node)."""
    mat, nd, out = _bare(name)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color), "Strength": strength})
    tr = nd.new("ShaderNodeBsdfTransparent")
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], ad.inputs[0])
    nd.l.new(tr.outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    mat["faded"] = True
    return mat, nd, em


def _bare(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    return mat, nd, next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")


# ----------------------------------------------------------------------------- the sea surface


def _rest_group():
    g = bpy.data.node_groups.get("sea_rest")
    if g:
        return g
    g = bpy.data.node_groups.new("sea_rest", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(g)
    i, o = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    st = nd.new("GeometryNodeStoreNamedAttribute", data_type="FLOAT_VECTOR", domain="POINT")
    st.inputs["Name"].default_value = "rest"
    pos = nd.new("GeometryNodeInputPosition")
    nd.l.new(i.outputs[0], st.inputs["Geometry"])
    nd.l.new(pos.outputs[0], st.inputs["Value"])
    nd.l.new(st.outputs[0], o.inputs[0])
    return g


def _calm_group(a, b):
    """Waves die out between a and b meters from the grid's middle: farther out the mesh is too coarse for them."""
    g = bpy.data.node_groups.new("sea_calm", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(g)
    i, o = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    at = nd.new("GeometryNodeInputNamedAttribute", data_type="FLOAT_VECTOR")
    at.inputs["Name"].default_value = "rest"
    pos = nd.new("GeometryNodeInputPosition")
    ln = nd.new("ShaderNodeVectorMath", operation="LENGTH")
    nd.l.new(at.outputs["Attribute"], ln.inputs[0])
    k = smooth(nd, ln.outputs["Value"], b, a)
    mx = nd.new("ShaderNodeMix", data_type="VECTOR")
    nd.l.new(k, mx.inputs[0])
    vi = [s for s in mx.inputs if s.type == "VECTOR" and s.enabled]
    nd.l.new(at.outputs["Attribute"], vi[0])
    nd.l.new(pos.outputs[0], vi[1])
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(i.outputs[0], sp.inputs["Geometry"])
    nd.l.new([s for s in mx.outputs if s.enabled][0], sp.inputs["Position"])
    st = nd.new("GeometryNodeStoreNamedAttribute", data_type="FLOAT_VECTOR", domain="POINT")
    st.inputs["Name"].default_value = "rest"
    nd.l.new(sp.outputs[0], st.inputs["Geometry"])
    nd.l.new(pos.outputs[0], st.inputs["Value"])
    nd.l.new(st.outputs[0], o.inputs[0])
    return g


def ocean(col, mat, focus=(0.0, 0.0), z=0.0, layers=(), n=560, near=0.25, reach=9000.0):
    """The sea: one square grid, `near` meters fine at `focus` and coarser with distance out to `reach`, moved by
    Ocean modifiers. layers = [dict(size, height, wind, chop, min, dir, align, seed, foam, res, fade=(a, b), depth)].
    Returns (object, [modifiers])."""
    half = n // 2
    # x = a sinh(b u): spacing near the middle a*b/half, reach at u = 1
    lo, hi = 1.0, 14.0
    for _ in range(60):
        b = (lo + hi) / 2
        a = near * half / b
        lo, hi = (b, hi) if a * math.sinh(b) < reach else (lo, b)
    u = np.linspace(-1, 1, 2 * half + 1)
    xs = a * np.sinh(b * u)
    m = len(xs)
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    co = np.stack([X, Y, np.zeros_like(X)], -1).reshape(-1, 3).astype(np.float32)
    idx = np.arange(m * m).reshape(m, m)
    quads = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4).astype(np.int32)
    me = bpy.data.meshes.new("sea")
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co.ravel())
    me.loops.add(quads.size)
    me.loops.foreach_set("vertex_index", quads.ravel())
    me.polygons.add(len(quads))
    me.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(quads), dtype=bool))
    me.update(calc_edges=True)
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new("sea", me), col)
    o.location = (focus[0], focus[1], z)
    mods = []
    if layers:
        gm = o.modifiers.new("rest", "NODES")
        gm.node_group = _rest_group()
    for i, L in enumerate(layers):
        md = o.modifiers.new(f"waves_{i}", "OCEAN")
        md.geometry_mode = "DISPLACE"
        md.resolution = md.viewport_resolution = L.get("res", 14)
        md.spatial_size = int(L["size"])
        md.spectrum = L.get("spectrum", "PHILLIPS")
        md.wave_scale = L["height"]
        md.wind_velocity = L["wind"]
        md.choppiness = L.get("chop", 1.0)
        md.wave_scale_min = L.get("min", 0.1)
        md.wave_direction = math.radians(L.get("dir", 0.0))
        md.wave_alignment = L.get("align", 0.3)
        md.damping = L.get("damping", 0.5)
        md.depth = L.get("depth", 200.0)
        md.random_seed = L.get("seed", i + 1)
        if L.get("foam") is not None:
            md.use_foam = True
            md.foam_coverage = L["foam"]
            md.foam_layer_name = f"foam_{i}"
        fm = o.modifiers.new(f"calm_{i}", "NODES")
        fm.node_group = _calm_group(*L.get("fade", (90.0, 320.0)))
        mods.append(md)
    return o, mods


def mat_water(name="water", deep=(0.004, 0.016, 0.022), crest=(0.02, 0.075, 0.075), crest_at=(0.1, 1.2), ripple=0.35, ripple_scale=1.0, rough=0.05,
              far_rough=0.22, far=(40.0, 900.0), caps=None, foam_gain=1.0, foam_col=(0.62, 0.66, 0.68), see=0.0, tint=(0.35, 0.80, 0.78), wake=None):
    """Sea water seen from above. deep = its own color, crest = where a wave is thin and light comes through.
    see 0..1 = how far one sees into it (the tropical water: things under the surface show, tinted).
    caps = (low, high): wave heights between which crests break into white foam. wake = (x behind which it runs, half width, length): churned water."""
    mat, nd, bsdf = e2f.material(name, IOR=1.33)
    geo = nd.new("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    s = P._sep(nd, pos)
    co = e2f.object_coords(nd)
    cd = nd.new("ShaderNodeCameraData").outputs["View Distance"]
    t = clock(nd)
    r1 = noise4(nd, P._map(nd, co, (1.0, 0.72, 0.0)), 1.1 * ripple_scale, nd.math("MULTIPLY", t, 0.55), 4.0, 0.62)
    r2 = noise4(nd, P._map(nd, co, (0.30, 0.14, 0.0)), 0.42 * ripple_scale, nd.math("MULTIPLY", t, 0.22), 4.0, 0.6)
    near = smooth(nd, cd, 70.0, 4.0)
    mid = smooth(nd, cd, 1400.0, 40.0)
    h = nd.math("ADD", nd.math("MULTIPLY", nd.math("MULTIPLY", r1, near), 0.16), nd.math("MULTIPLY", nd.math("MULTIPLY", r2, mid), 0.60))
    normal = nd.bump(h, strength=ripple, distance=1.0)
    far_k = smooth(nd, cd, *far)
    lift = smooth(nd, s["Z"], *crest_at)
    slick = nd.noise(0.012, 4.0, 0.6, P._map(nd, co, (1.0, 0.35, 0.0)))        # wind lanes: patches of smoother water
    color = nd.mix(nd.math("MULTIPLY", lift, nd.math("SUBTRACT", 1.0, far_k)), e2f.rgba(*deep), e2f.rgba(*crest))
    foam = None
    lace = nd.noise(2.3, 6.0, 0.72, co)
    if caps:
        where = noise4(nd, P._map(nd, co, (0.16, 0.075, 0.0)), 1.0, nd.math("MULTIPLY", t, 0.10), 5.0, 0.68)
        near_c = nd.math("MULTIPLY", smooth(nd, s["Z"], *caps), smooth(nd, where, 0.44, 0.56))
        far_c = nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, cd, 90.0, 260.0), nd.math("SUBTRACT", 1.0, far_k)), smooth(nd, where, 0.66, 0.72))
        foam = nd.math("MULTIPLY", nd.math("MAXIMUM", near_c, nd.math("MULTIPLY", far_c, 0.7)), foam_gain)
        foam = smooth(nd, nd.math("ADD", nd.math("MULTIPLY", foam, 0.75), nd.math("MULTIPLY", nd.math("SUBTRACT", lace, 0.5), 1.5)), 0.28, 0.72)
        foam = nd.math("MULTIPLY", foam, nd.math("MAXIMUM", near_c, far_c))
    if wake:
        x0, hw, length = wake
        d = nd.math("SUBTRACT", x0, s["X"])
        # the strip widens and thins out behind the ship
        w = nd.math("ADD", hw, nd.math("MULTIPLY", nd.math("MAXIMUM", d, 0.0), 0.045))
        edge = nd.math("DIVIDE", nd.math("ABSOLUTE", s["Y"]), w)
        body = nd.math("MULTIPLY", smooth(nd, edge, 1.15, 0.55), nd.math("MULTIPLY", smooth(nd, d, -1.0, 2.0), smooth(nd, d, length, 0.0)))
        churn = nd.noise(0.55, 7.0, 0.70, P._map(nd, co, (0.55, 1.2, 0.0)))
        wk = smooth(nd, nd.math("ADD", nd.math("MULTIPLY", body, 0.62), nd.math("MULTIPLY", churn, 0.75)), 0.60, 0.95)
        wk = nd.math("MULTIPLY", wk, body)
        foam = wk if foam is None else nd.math("MAXIMUM", foam, wk)
        color = nd.mix(nd.math("MULTIPLY", body, 0.5), color, e2f.rgba(crest[0] * 1.6 + 0.02, crest[1] * 1.5 + 0.02, crest[2] * 1.5 + 0.02))
    rg = nd.math("ADD", nd.mixf(far_k, rough, far_rough), nd.math("MULTIPLY", nd.math("MULTIPLY", slick, mid), 0.06))
    if foam is not None:
        color = nd.mix(foam, color, e2f.rgba(*foam_col))
        rg = nd.mixf(foam, rg, 0.75)
    nd.set(bsdf, "Base Color", color)
    nd.set(bsdf, "Roughness", rg)
    nd.set(bsdf, "Normal", normal)
    if see:
        out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
        fr = nd.new("ShaderNodeFresnel", inputs={"IOR": 1.33})
        nd.l.new(normal, fr.inputs["Normal"])
        k = nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", fr.outputs[0], 1.6), clamp=True), see)
        k = nd.math("MULTIPLY", k, smooth(nd, cd, 90.0, 15.0))
        if foam is not None:
            k = nd.math("MULTIPLY", k, nd.math("SUBTRACT", 1.0, foam))
        tr = nd.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = e2f.rgba(*tint)
        mx = nd.new("ShaderNodeMixShader")
        nd.l.new(k, mx.inputs[0])
        nd.l.new(bsdf.outputs[0], mx.inputs[1])
        nd.l.new(tr.outputs[0], mx.inputs[2])
        nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


def mat_surface_below(g, sky=(0.75, 0.95, 1.0), strength=3.0, name="surface_below"):
    """The surface seen from under it: bright sky inside the steep cone where light gets through, a mirror of the deep
    outside it. Pure emission, so it costs nothing and never flickers. Value node "sun" scales the sky's brightness."""
    mat, nd, out = _bare(name)
    geo = nd.new("ShaderNodeNewGeometry")
    t = clock(nd)
    co = e2f.object_coords(nd)
    h = nd.math("ADD", nd.math("MULTIPLY", noise4(nd, co, 0.9, nd.math("MULTIPLY", t, 0.5), 3.0, 0.55), 0.35),
                nd.math("MULTIPLY", noise4(nd, co, 3.2, nd.math("MULTIPLY", t, 0.9), 2.0, 0.5), 0.07))
    n = nd.bump(h, strength=0.55, distance=1.0)
    inc = geo.outputs["Incoming"]
    c = nd.math("ABSOLUTE", dot(nd, inc, n))
    win = smooth(nd, c, 0.60, 0.80)
    rf = nd.new("ShaderNodeVectorMath", operation="REFLECT")
    nd.l.new(vscale(nd, inc, -1.0), rf.inputs[0])
    nd.l.new(n, rf.inputs[1])
    deep = use_group(nd, g, rf.outputs[0])
    glint = nd.math("POWER", smooth(nd, c, 0.70, 1.0), 5.0)
    sun = value(nd, "sun", 1.0)
    bright = vscale(nd, sky, nd.math("MULTIPLY", nd.math("ADD", 0.45 * strength, nd.math("MULTIPLY", glint, 1.4 * strength)), sun))
    em = nd.new("ShaderNodeEmission")
    nd.l.new(nd.mix(win, vscale(nd, deep, 1.4), bright), em.inputs["Color"])
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat


# ----------------------------------------------------------------------------- specks


def specks(name, col, mat, size, count, r=(0.004, 0.010), fall=(0.0, 0.0, 0.0), sway=0.0, seed=1, center=(0, 0, 0), squash=1.0, amount=1.0, grow=1):
    """A box of drifting specks (snow, particles in water) that never runs out: each moves by `fall` meters a second,
    wraps round the box, and sways. Driven by the scene's own time, nothing to key. The Value node "amount" (0..1) in
    the returned node group is the share that shows. Returns (object, node group)."""
    rng = np.random.default_rng(seed)
    me = bpy.data.meshes.new(name)
    pts = rng.random((count, 3)) * np.array(size)
    me.vertices.add(count)
    me.vertices.foreach_set("co", pts.astype(np.float32).ravel())
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.location = Vector(center) - Vector(size) / 2
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(g)
    i, out = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    sec = nd.new("GeometryNodeInputSceneTime").outputs["Seconds"]
    pos = nd.new("GeometryNodeInputPosition").outputs[0]
    vary = nd.new("FunctionNodeRandomValue", data_type="FLOAT")
    fl = [s for s in vary.inputs if s.enabled]
    fl[0].default_value, fl[1].default_value = 0.7, 1.3
    vv = [s for s in vary.outputs if s.enabled][0]
    p = vadd(nd, pos, vscale(nd, vscale(nd, fall, vv), sec))
    if sway:
        nz = nd.new("ShaderNodeTexNoise", noise_dimensions="4D", inputs={"Scale": 0.35, "Detail": 1.0})
        nd.l.new(pos, nz.inputs["Vector"])
        nd.set(nz, "W", nd.math("MULTIPLY", sec, 0.25))
        off = nd.new("ShaderNodeVectorMath", operation="SUBTRACT")
        nd.l.new(nz.outputs["Color"], off.inputs[0])
        off.inputs[1].default_value = (0.5, 0.5, 0.5)
        p = vadd(nd, p, vscale(nd, off.outputs[0], sway))
    wr = nd.new("ShaderNodeVectorMath", operation="WRAP")
    nd.l.new(p, wr.inputs[0])
    wr.inputs[1].default_value = tuple(size)
    wr.inputs[2].default_value = (0, 0, 0)
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(i.outputs[0], sp.inputs["Geometry"])
    nd.l.new(wr.outputs[0], sp.inputs["Position"])
    ico = nd.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 1.0
    ico.inputs["Subdivisions"].default_value = grow
    sm = nd.new("GeometryNodeSetMaterial")
    nd.l.new(ico.outputs["Mesh"], sm.inputs["Geometry"])
    sm.inputs["Material"].default_value = mat
    big = nd.new("FunctionNodeRandomValue", data_type="FLOAT")
    fl = [s for s in big.inputs if s.enabled]
    fl[0].default_value, fl[1].default_value = r
    big.inputs["Seed"].default_value = 5
    pick = nd.new("FunctionNodeRandomValue", data_type="FLOAT")
    pick.inputs["Seed"].default_value = 9
    am = value(nd, "amount", amount)
    sel = nd.new("FunctionNodeCompare", data_type="FLOAT", operation="LESS_EQUAL")
    ca = [s for s in sel.inputs if s.enabled]
    nd.l.new([s for s in pick.outputs if s.enabled][0], ca[0])
    nd.l.new(am, ca[1])
    ins = nd.new("GeometryNodeInstanceOnPoints")
    nd.l.new(sp.outputs[0], ins.inputs["Points"])
    nd.l.new(sel.outputs[0], ins.inputs["Selection"])
    nd.l.new(sm.outputs[0], ins.inputs["Instance"])
    bs = [s for s in big.outputs if s.enabled][0]
    cx = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(bs, cx.inputs["X"])
    nd.l.new(bs, cx.inputs["Y"])
    nd.l.new(nd.math("MULTIPLY", bs, squash), cx.inputs["Z"])
    nd.l.new(cx.outputs[0], ins.inputs["Scale"])
    nd.l.new(ins.outputs[0], out.inputs[0])
    md = o.modifiers.new(name, "NODES")
    md.node_group = g
    o.visible_shadow = False
    return o, g


# ----------------------------------------------------------------------------- the support ship

RAMP_TOP = (-29.0, 4.15)       # x, z of the ramp's upper edge (the aft deck)
RAMP_FOOT = (-41.0, -0.55)     # x, z of its lower edge, just under the water
RAMP_HALF = 3.5                # half its width
TOW_POINT = (-40.6, 0.0, 6.1)  # the middle of the stern gantry's lower beam... see support_ship()


def ramp_point(t, y=0.0, lift=0.0):
    """A point on the stern ramp in the ship's own space: t = 0 at the deck, 1 at the foot; lift = meters off it."""
    x = RAMP_TOP[0] + (RAMP_FOOT[0] - RAMP_TOP[0]) * t
    z = RAMP_TOP[1] + (RAMP_FOOT[1] - RAMP_TOP[1]) * t
    n = ramp_normal()
    return (x + n[0] * lift, y, z + n[2] * lift)


def ramp_normal():
    dx, dz = RAMP_FOOT[0] - RAMP_TOP[0], RAMP_FOOT[1] - RAMP_TOP[1]
    L = math.hypot(dx, dz)
    return (dz / L, 0.0, -dx / L)


def _stem(z):
    return 34.6 + 0.62 * z


def _breadth(x, z):
    """Half breadth of the ship's hull."""
    b = 7.2 if z > -0.5 else 7.2 - 0.5 * (-0.5 - z)
    x0 = 9.0 + 0.4 * z
    t = max(0.0, min(1.0, (x - x0) / (_stem(z) - x0)))
    return max(0.05, b * (1 - t ** (1.9 + 0.13 * max(0.0, z))))


def _shell(g, xs, rows, breadth, mat_of, stem=None):
    """A ship's skin: stations by rows of height, both sides."""
    for side in (-1, 1):
        n = len(rows)
        vs = []
        for u in xs:
            for z in rows:
                x = xs[0] + (u - xs[0]) / (xs[-1] - xs[0]) * ((stem(z) if stem else xs[-1]) - xs[0])
                vs.append((x, side * breadth(x, z), z))
        for i in range(len(xs) - 1):
            for j in range(n - 1):
                a = i * n + j
                q = (a, a + n, a + n + 1, a + 1)
                g.add([vs[k] for k in q], [(0, 1, 2, 3) if side < 0 else (3, 2, 1, 0)], mat_of(rows[j]))


def _top(x):
    """Height of the forecastle deck: it sweeps up toward the bow."""
    return 7.6 + 1.5 * max(0.0, (x - 6.0) / 34.0) ** 2


def ship_materials():
    return [
        P.mat_steel("ship_hull", (0.014, 0.040, 0.085), rough=0.38, metallic=0.0, rust=0.55),
        P.mat_steel("ship_white", (0.62, 0.64, 0.64), rough=0.42, metallic=0.0, rust=0.16),
        P.mat_steel("ship_deck", (0.050, 0.068, 0.060), rough=0.62, metallic=0.0, rust=0.45),
        e2f.mat_plain("ship_glass", (0.008, 0.012, 0.016), rough=0.06, **{"Coat Weight": 1.0}),
        P.mat_steel("ship_yellow", (0.50, 0.29, 0.025), rough=0.5, metallic=0.0, rust=0.35),
        P.mat_steel("ship_steel", (0.10, 0.105, 0.11), rough=0.5, metallic=0.5, rust=0.45),
        P.mat_steel("ship_boot", (0.13, 0.022, 0.016), rough=0.6, metallic=0.0, rust=0.35),
        e2f.mat_plain("ship_rubber", (0.012, 0.012, 0.012), rough=0.85),
        e2f.mat_plain("ship_orange", (0.60, 0.12, 0.015), rough=0.45),
        P.mat_steel("ship_ramp", (0.105, 0.110, 0.112), rough=0.55, metallic=0.35, rust=0.60),
        e2f.mat_plain("ship_lamp", (1.0, 0.86, 0.62), rough=0.4, emission=5.0),
    ]


def support_ship(col, name="ship"):
    """A generic offshore support ship, about 82 m, bow toward +X, waterline at z = 0: dark hull, white house forward,
    a long open aft deck, a deck crane, a gantry over an open stern with a ramp (RAMP_TOP to RAMP_FOOT, 7 m wide).
    Its root is amidships at the waterline. Returns {"root", "objects", "mats"}."""
    M = ship_materials()
    HULL, WHITE, DECK, GLASS, YEL, STEEL, BOOT, RUB, ORANGE, RAMP, LAMP = range(11)
    root = e2f.empty(name, (0, 0, 0), col)
    s = P.Geo()                                                          # the skin, smooth
    aft = [(-29.0 + i * 1.75) for i in range(37)]                        # to x = 34
    rows = [-3.0, -1.6, -0.5, 0.45, 0.4501, 1.6, 2.9, 4.2]
    _shell(s, aft, rows, _breadth, lambda z: BOOT if z < 0.44 else HULL, _stem)
    fx = [6.0 + i * 1.0 for i in range(32)]
    for side in (-1, 1):                                                 # the raised forward part
        lv = 6
        vs = []
        for u in fx:
            for j in range(lv):
                f = j / (lv - 1)
                xe = 6.0 + (u - 6.0) / 31.0 * (_stem(4.2 + f * (_top(38.0) + 1.0 - 4.2)) - 6.0)
                z = 4.2 + f * (_top(xe) + (1.0 if xe > 26 else 0.0) * min(1.0, (xe - 26) / 1.5) - 4.2)
                vs.append((xe, side * _breadth(xe, z), z))
        for i in range(len(fx) - 1):
            for j in range(lv - 1):
                a = i * lv + j
                s.add([vs[k] for k in ((a, a + lv, a + lv + 1, a + 1) if side < 0 else (a + 1, a + lv + 1, a + lv, a))], [(0, 1, 2, 3)], HULL)
    skin = s.finish(f"{name}_skin", col, M, smooth=True, recalc=False, angle=35, parent=root)
    g = P.Geo()
    # decks
    g.box((-11.4, 0, 4.12), (35.2, 14.3, 0.10), DECK)
    for i in range(30):
        x0, x1 = 6.0 + i * 1.04, 6.0 + (i + 1) * 1.04
        b0, b1 = _breadth(x0, _top(x0)), _breadth(x1, _top(x1))
        g.quad((x0, -b0, _top(x0)), (x1, -b1, _top(x1)), (x1, b1, _top(x1)), (x0, b0, _top(x0)), DECK)
    g.box((6.05, 0, 5.9), (0.14, 14.2, 3.5), WHITE)
    g.box((6.0, -4.0, 5.25), (0.10, 0.95, 2.0), STEEL)
    g.box((6.0, 1.6, 5.25), (0.10, 0.95, 2.0), STEEL)
    # the open stern: two horns with the ramp between them, a sill under it
    for sd in (-1, 1):
        g.box((-35.0, sd * 5.35, 0.6), (12.2, 3.65, 7.1), HULL)
        g.box((-35.0, sd * 5.35, -1.4), (12.24, 3.69, 3.7), BOOT)
        g.box((-35.0, sd * 5.35, 4.17), (12.1, 3.5, 0.05), DECK)
        g.box((-20.0, sd * 7.08, 4.9), (42.0, 0.14, 1.45), HULL)          # bulwark along the aft deck
        g.box((-13.0, sd * 7.26, 3.30), (56.0, 0.22, 0.26), HULL)          # rubbing strakes
        g.box((-13.0, sd * 7.26, 1.55), (56.0, 0.22, 0.26), HULL)
        for k in range(9):                                                # freeing ports
            g.box((-38.0 + k * 4.4, sd * 7.12, 4.42), (1.3, 0.12, 0.28), GLASS)
        g.box((-20.0, sd * 7.08, 5.66), (42.0, 0.30, 0.08), STEEL)
        for k in range(17):
            g.beam((-40.0 + k * 2.6, sd * 6.98, 4.2), (-40.0 + k * 2.6, sd * 6.98, 5.6), 0.10, HULL)
        g.box((-41.05, sd * 5.35, 4.9), (0.14, 3.6, 1.45), HULL)
        g.box((-35.0, sd * 3.60, 4.42), (12.2, 0.16, 0.55), YEL)           # low yellow curb along the ramp's edge
        for z in (1.0, 2.6):                                              # rubber fenders on the stern
            g.tube((-41.28, sd * 3.7, z), (-41.28, sd * 7.0, z), 0.24, RUB, 14)
        g.tube((-41.25, sd * 3.75, -0.5), (-41.25, sd * 3.75, 3.9), 0.22, RUB, 14)
        for k in range(4):                                                # tires hung along the sides
            g.tube((-26.0 + k * 9.0, sd * 7.22, 2.7), (-26.0 + k * 9.0, sd * 7.50, 2.7), 0.62, RUB, 20)
            g.tube((-26.0 + k * 9.0, sd * 7.44, 2.7), (-26.0 + k * 9.0, sd * 7.52, 2.7), 0.30, STEEL, 16)
            g.beam((-26.0 + k * 9.0, sd * 7.30, 3.2), (-26.0 + k * 9.0, sd * 7.26, 5.6), 0.04, STEEL)
    a, b = Vector((RAMP_TOP[0] + 0.3, 0, RAMP_TOP[1])), Vector((RAMP_FOOT[0], 0, RAMP_FOOT[1]))
    nrm = Vector(ramp_normal())
    g.beam(a - nrm * 0.12, b - nrm * 0.12, 2 * RAMP_HALF, RAMP, h=0.24)
    g.box((-34.5, 0, -2.2), (11.0, 7.1, 1.8), BOOT)
    for k in range(5):                                                    # flat wear bars down the ramp
        y = -2.6 + k * 1.3
        g.beam(a + nrm * 0.004 + Vector((0, y, 0)), b + nrm * 0.004 + Vector((0, y, 0)), 0.12, STEEL, h=0.016)
    # stern gantry
    for sd in (-1, 1):
        for x in (-31.0, -28.6):
            g.beam((x, sd * 5.0, 4.2), (-29.8 + (x + 29.8) * 0.45, sd * 4.5, 11.0), 0.55, YEL)
        g.beam((-30.6, sd * 4.86, 6.6), (-29.0, sd * 4.86, 6.6), 0.25, YEL)
        g.tube((-26.0, sd * 5.0, 4.4), (-29.4, sd * 4.6, 9.4), 0.13, STEEL, 12)
    g.beam((-29.8, -5.0, 11.2), (-29.8, 5.0, 11.2), 0.8, YEL, h=0.7)
    g.tube((-29.8, 0, 10.9), (-29.8, 0, 10.1), 0.10, STEEL, 8)
    g.tube((-29.8, -0.22, 9.95), (-29.8, 0.22, 9.95), 0.34, STEEL, 18)
    # tow post at the head of the ramp, with a winch behind it
    g.beam((-26.4, -0.9, 4.1), (-26.4, -0.9, 6.3), 0.4, STEEL)
    g.beam((-26.4, 0.9, 4.1), (-26.4, 0.9, 6.3), 0.4, STEEL)
    g.tube((-26.4, -1.1, 6.1), (-26.4, 1.1, 6.1), 0.16, STEEL, 12)
    g.tube((-21.8, -1.3, 5.2), (-21.8, 1.3, 5.2), 0.55, STEEL, 24)
    for y in (-1.4, 1.4):
        g.tube((-21.8, y - 0.06, 5.2), (-21.8, y + 0.06, 5.2), 0.95, YEL, 28)
        g.box((-21.8, y * 1.15, 4.6), (1.6, 0.2, 0.9), STEEL)
    # deck cargo: two plain workshop containers and a few crates
    for x, y, m in ((-13.0, -4.6, WHITE), (-6.6, -4.6, YEL)):
        g.box((x, y, 5.50), (6.06, 2.44, 2.59), m)
        for k in range(20):
            g.box((x - 2.85 + k * 0.30, y + 1.235, 5.50), (0.13, 0.05, 2.35), m)
            g.box((x - 2.85 + k * 0.30, y - 1.235, 5.50), (0.13, 0.05, 2.35), m)
    for x, y, h in ((-10.0, 1.2, 0.9), (-8.2, 1.5, 1.3), (-16.5, 1.0, 0.8)):
        g.box((x, y, 4.17 + h / 2), (1.3, 1.1, h), STEEL)
    # crane: pedestal to port, the boom resting along the deck
    g.tube((0.8, 5.2, 4.2), (0.8, 5.2, 10.4), 0.85, YEL, 24)
    g.tube((0.8, 5.2, 10.4), (0.8, 5.2, 10.9), 1.15, STEEL, 24)
    g.box((0.9, 5.2, 11.9), (2.4, 1.9, 2.0), YEL)
    g.box((1.2, 3.95, 11.7), (1.6, 0.9, 1.6), WHITE)
    g.box((0.6, 3.6, 11.9), (1.3, 0.22, 1.0), GLASS)
    g.beam((0.4, 5.2, 12.5), (-13.5, 5.2, 15.8), 0.75, YEL, h=0.95)
    g.beam((-13.5, 5.2, 15.8), (-20.5, 5.2, 12.2), 0.5, YEL, h=0.62)
    g.tube((-1.2, 5.2, 11.4), (-7.0, 5.2, 13.7), 0.20, STEEL, 12)
    g.tube((-20.3, 5.2, 12.2), (-20.3, 5.2, 9.2), 0.035, STEEL, 6)
    g.tube((-20.3, 5.2, 9.2), (-20.3, 5.2, 8.6), 0.22, YEL, 12)
    # the house
    tiers = [(8.0, 27.0, 6.3, 7.6, 10.5), (8.6, 25.2, 5.9, 10.5, 13.2), (10.5, 24.4, 5.5, 13.2, 15.9)]
    for x0, x1, hw, z0, z1 in tiers:
        g.box(((x0 + x1) / 2, 0, (z0 + z1) / 2), (x1 - x0, 2 * hw, z1 - z0), WHITE)
        g.box(((x0 + x1) / 2 - 0.2, 0, z1 + 0.06), (x1 - x0 + 1.5, 2 * hw + 1.3, 0.12), DECK)
        e = 0.62
        X0, X1, Y = x0 - 0.85, x1 + 0.45, hw + e
        g.rail([(X0, -Y, z1 + 0.1), (X1, -Y, z1 + 0.1), (X1, Y, z1 + 0.1), (X0, Y, z1 + 0.1), (X0, -Y, z1 + 0.1)], WHITE, h=1.05, post=1.5, w=0.05)
        k = 0
        x = x0 + 1.4
        while x < x1 - 1.0:                                               # cabin windows
            for sd in (-1, 1):
                g.box((x, sd * hw, (z0 + z1) / 2 + 0.25), (0.62, 0.07, 0.72), GLASS)
                g.box((x, sd * hw, (z0 + z1) / 2 + 0.66), (0.78, 0.12, 0.05), WHITE)
            x += 1.9
            k += 1
        for y in np.linspace(-hw + 1.2, hw - 1.2, 5):
            g.box((x1, float(y), (z0 + z1) / 2 + 0.25), (0.07, 0.7, 0.72), GLASS)
            g.box((x0, float(y), (z0 + z1) / 2 + 0.25), (0.07, 0.6, 0.62), GLASS)
    # bridge: a wide wheelhouse with a band of raked windows all round
    g.box((18.6, 0, 16.55), (10.2, 13.6, 1.2), WHITE)
    g.box((18.6, 0, 17.75), (9.8, 13.2, 1.25), GLASS)
    for k in range(13):
        y = -6.6 + k * 1.1
        g.beam((23.55, y, 17.1), (23.55, y, 18.4), 0.13, WHITE)
        g.beam((13.65, y, 17.1), (13.65, y, 18.4), 0.13, WHITE)
    for k in range(10):
        for sd in (-1, 1):
            g.beam((13.7 + k * 1.09, sd * 6.62, 17.1), (13.7 + k * 1.09, sd * 6.62, 18.4), 0.13, WHITE)
    g.box((18.5, 0, 18.62), (11.2, 14.4, 0.42), WHITE)
    g.rail([(13.3, -6.8, 18.8), (23.7, -6.8, 18.8), (23.7, 6.8, 18.8), (13.3, 6.8, 18.8), (13.3, -6.8, 18.8)], WHITE, h=0.9, post=1.7, w=0.045)
    # mast, radar, domes, funnels
    for sd in (-1, 1):
        g.beam((17.0, sd * 0.9, 18.8), (17.5, sd * 0.35, 27.0), 0.22, WHITE)
        g.beam((18.9, sd * 0.9, 18.8), (17.9, sd * 0.35, 27.0), 0.18, WHITE)
        for z, w in ((21.0, 0.7), (23.2, 0.58), (25.2, 0.45)):
            g.beam((17.1, sd * w, z), (18.4, sd * w, z), 0.10, WHITE)
    for z, w in ((21.0, 1.6), (23.6, 2.4), (26.0, 1.3)):
        g.beam((17.6, -w, z), (17.6, w, z), 0.14, WHITE)
    g.box((18.3, 0, 22.3), (0.35, 3.4, 0.22), WHITE)
    g.box((18.3, 0, 24.7), (0.25, 2.2, 0.18), WHITE)
    g.tube((17.7, 0, 27.0), (17.7, 0, 30.2), 0.035, STEEL, 6)
    for x, y, r in ((15.0, 4.4, 0.75), (15.0, -4.4, 0.55), (21.8, 5.0, 0.4)):
        g.tube((x, y, 18.8), (x, y, 19.4), r * 0.5, WHITE, 12)
        g.ball((x, y, 19.4 + r * 0.8), r, WHITE, 18)
    for sd in (-1, 1):
        g.box((9.9, sd * 4.1, 15.1), (2.4, 1.7, 3.9), HULL)
        for k in (-0.45, 0.45):
            g.tube((9.6 + k, sd * 4.1, 17.0), (9.3 + k, sd * 4.1, 18.4), 0.22, STEEL, 12)
        # lifeboat in its davits
        g.tube((13.2, sd * 7.05, 11.9), (18.0, sd * 7.05, 11.9), 0.95, ORANGE, 18)
        g.ball((13.2, sd * 7.05, 11.9), 0.95, ORANGE, 16)
        g.ball((18.0, sd * 7.05, 11.9), 0.95, ORANGE, 16)
        for x in (12.9, 18.3):
            g.beam((x, sd * 6.1, 10.6), (x, sd * 6.5, 13.4), 0.18, WHITE)
            g.beam((x, sd * 6.5, 13.4), (x, sd * 7.3, 13.4), 0.18, WHITE)
    # foredeck: rail, windlass, bollards
    pts = [(x, _breadth(x, _top(x)) - 0.25, _top(x)) for x in (6.6, 10, 14, 18, 22, 25.5)]
    for sd in (-1, 1):
        g.rail([(x, sd * y, z) for x, y, z in pts], WHITE, h=1.05, post=1.6, w=0.05)
        g.tube((31.0, sd * 1.4 - 0.5, 9.1), (31.0, sd * 1.4 + 0.5, 9.1), 0.5, STEEL, 16)
        g.box((31.0, sd * 1.4, 8.6), (1.4, 1.3, 0.7), STEEL)
    for x, y, z in ((8.0, 5.4, 10.2), (8.0, -5.4, 10.2), (-29.6, 3.6, 10.7), (-29.6, -3.6, 10.7)):
        g.box((x - 0.15, y, z), (0.3, 0.5, 0.3), STEEL)
        g.box((x - 0.32, y, z), (0.04, 0.4, 0.2), LAMP)
    parts = g.finish(f"{name}_parts", col, M, parent=root)
    return {"root": root, "objects": [skin, parts], "mats": M}


# ----------------------------------------------------------------------------- the launch platform and the tow

DECK_TOP = 0.86           # platform: top of its deck above its own origin (the float line at rest)
TOW_EYE = (5.55, 0.0, 0.55)


def platform_materials():
    return [
        P.mat_steel("plat_tank", (0.50, 0.52, 0.52), rough=0.42, metallic=0.0, rust=0.30),
        P.mat_steel("plat_frame", (0.46, 0.27, 0.030), rough=0.5, metallic=0.0, rust=0.40),
        P.mat_steel("plat_grate", (0.085, 0.090, 0.095), rough=0.55, metallic=0.5, rust=0.45),
        P.mat_steel("plat_steel", (0.13, 0.135, 0.14), rough=0.5, metallic=0.5, rust=0.35),
        e2f.mat_plain("plat_rubber", (0.012, 0.012, 0.012), rough=0.85),
    ]


def launch_platform(col, name="platform"):
    """A flat raft: an open steel frame on four flotation tanks, a grating deck, low posts at the corners.
    10.4 x 6.2 m, long axis X, origin at the float line; the deck's top is DECK_TOP above it.
    Returns {"root", "seat" (empty where the sub's root goes), "objects", "mats"}."""
    M = platform_materials()
    TANK, FRAME, GRATE, STEEL, RUB = range(5)
    root = e2f.empty(name, (0, 0, 0), col)
    t = P.Geo()
    for y in (-2.45, 2.45):                     # two long tanks each side of the middle, domed ends
        for x0, x1 in ((-4.85, -0.35), (0.35, 4.85)):
            t.tube((x0, y, 0.02), (x1, y, 0.02), 0.55, TANK, 40, caps=False)
            for xe, sg in ((x0, -1), (x1, 1)):
                prev = 0.55
                for k in range(1, 6):
                    a = math.pi / 2 * k / 5
                    r = 0.55 * math.cos(a)
                    t.tube((xe + sg * 0.20 * math.sin(a - math.pi / 10), y, 0.02), (xe + sg * 0.20 * math.sin(a), y, 0.02), prev, TANK, 40, r2=max(0.001, r), caps=False)
                    prev = max(0.001, r)
            for x in (x0 + 0.7, x1 - 0.7):
                t.tube((x - 0.06, y, 0.02), (x + 0.06, y, 0.02), 0.565, STEEL, 40)
    tanks = t.finish(f"{name}_tanks", col, M, smooth=True, parent=root, angle=35)
    g = P.Geo()
    z = 0.70
    for y in (-3.0, -1.9, 1.9, 3.0):
        g.beam((-5.2, y, z), (5.2, y, z), 0.16, FRAME, h=0.20)
    for x in (-5.2, -3.1, -1.05, 1.05, 3.1, 5.2):
        g.beam((x, -2.93, z), (x, 2.93, z), 0.15, FRAME, h=0.188)
    for sx in (-1, 1):
        g.beam((sx * 1.05, -1.9, z), (sx * 3.1, 1.9, z), 0.09, FRAME)
        g.beam((sx * 1.05, 1.9, z), (sx * 3.1, -1.9, z), 0.09, FRAME)
        g.beam((sx * 3.1, -1.9, z), (sx * 5.2, 1.9, z), 0.09, FRAME)
        g.beam((sx * 3.1, 1.9, z), (sx * 5.2, -1.9, z), 0.09, FRAME)
    # two grating walkways and two rails for the sub's skids: the middle stays open to the water
    for y0 in (-2.95, 1.95):
        for k in range(10):
            g.box((0, y0 + 0.02 + k * 0.105, DECK_TOP - 0.022), (10.3, 0.018, 0.044), GRATE)
        for k in range(52):
            g.box((-5.1 + k * 0.2, y0 + 0.5, DECK_TOP - 0.030), (0.015, 1.0, 0.028), GRATE)
    for y in (-0.80, 0.80):
        g.box((0, y, DECK_TOP - 0.03), (10.2, 0.34, 0.06), GRATE)
    for x in (-2.95, 1.9):                      # stops for the skids
        for y in (-0.80, 0.80):
            g.box((x, y, DECK_TOP + 0.10), (0.12, 0.30, 0.20), FRAME)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.beam((sx * 5.1, sy * 2.95, 0.6), (sx * 5.1, sy * 2.95, 1.75), 0.10, FRAME)
            g.ring((sx * 5.1, sy * 2.95), 0.04, 0.10, 1.75, 1.80, STEEL, 14)
            g.beam((sx * 5.1, sy * 2.95, 1.1), (sx * 4.3, sy * 2.95, 0.78), 0.06, FRAME)
        for y in (-2.45, 2.45):                 # saddles from the frame down to the tanks
            for x in (sx * 1.05, sx * 4.15):
                g.box((x, y, 0.58), (0.20, 0.7, 0.16), FRAME)
    g.tube((5.32, -2.9, 0.55), (5.32, 2.9, 0.55), 0.11, RUB, 14)
    g.tube((-5.32, -2.9, 0.55), (-5.32, 2.9, 0.55), 0.11, RUB, 14)
    # tow bridle to one eye ahead of the bow end
    frame = g.finish(f"{name}_frame", col, M, parent=root)
    seat = e2f.empty(f"{name}_seat", (0.55, 0.0, DECK_TOP + 1.42), col)
    seat.parent = root
    return {"root": root, "seat": seat, "objects": [tanks, frame], "mats": M}


def tow_line(col, a, b, sag, r=0.035, name="tow_line", mat=None):
    """A line from object a's local point to object b's local point: a = (object, (x, y, z)). It sags `sag` meters in
    the middle (keep it above the water or let it dip) and stays tied on both ends while they move: its two end points
    are hooks on small empties parented to the two objects. Returns (curve object, mid-point empty)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.resolution_u = 48
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(1)
    bpy.context.view_layer.update()
    pa, pb = a[0].matrix_world @ Vector(a[1]), b[0].matrix_world @ Vector(b[1])
    d = pb - pa
    k = sag * 4 / 3
    pts = [(pa, pa - d * 0.33 + Vector((0, 0, k)), pa + d * 0.33 - Vector((0, 0, k))), (pb, pb - d * 0.33 - Vector((0, 0, k)), pb + d * 0.33 + Vector((0, 0, k)))]
    for bp, (c, hl, hr) in zip(sp.bezier_points, pts):
        bp.handle_left_type = bp.handle_right_type = "FREE"
        bp.co, bp.handle_left, bp.handle_right = c, hl, hr
    o = e2f.link(bpy.data.objects.new(name, cu), col)
    if mat:
        cu.materials.append(mat)
    ends = []
    for i, (ob, p) in enumerate((a, b)):
        e = e2f.empty(f"{name}_end_{i}", p, col)
        e.parent = ob
        ends.append(e)
    bpy.context.view_layer.update()
    for i, e in enumerate(ends):
        h = o.modifiers.new(f"end_{i}", "HOOK")
        h.object = e
        h.matrix_inverse = e.matrix_world.inverted()
        h.vertex_indices_set([3 * i, 3 * i + 1, 3 * i + 2])
    return o, ends


# ----------------------------------------------------------------------------- the sea floor and the bow


def _floor_height(x, y):
    f = lambda s, k: np.vectorize(lambda a, b: mnoise.noise(Vector((a / s, b / s, k))))(x, y)
    return 0.9 * f(26.0, 1.0) + 0.40 * f(8.0, 2.0) + 0.10 * f(2.5, 3.0)


def sea_floor(col, z=0.0, size=260.0, n=180, center=(0.0, 0.0)):
    """Silt: soft low mounds, dark gray-brown."""
    mat, nd, bsdf = e2f.material("silt", Roughness=0.95)
    co = e2f.object_coords(nd)
    f1, f2 = nd.noise(0.5, 6.0, 0.65, co), nd.noise(7.0, 5.0, 0.7, co)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("ADD", nd.math("MULTIPLY", f1, 0.7), nd.math("MULTIPLY", f2, 0.3)), e2f.rgba(0.040, 0.042, 0.040), e2f.rgba(0.13, 0.13, 0.12)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", f1, nd.math("MULTIPLY", f2, 0.25)), strength=0.6, distance=0.25))
    u = np.linspace(-1, 1, n)
    xs = np.sign(u) * (np.abs(u) ** 1.6) * size / 2
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    Z = _floor_height(X, Y)
    g = P.Geo()
    g.v = [tuple(p) for p in np.stack([X, Y, Z], -1).reshape(-1, 3)]
    g.f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    g.m = [0] * len(g.f)
    o = g.finish("sea_floor", col, [mat], smooth=True, recalc=False, angle=180)
    o.location = (center[0], center[1], z)
    return o, mat


def bow(col, scale=1.0, name="bow"):
    """The front of the old liner, whole and upright in the silt: a tall straight stem, sheer, railings, a foremast,
    the forward well deck and the front of the house, fading off aft. A silhouette, not a wreck: nothing broken, no
    lettering. Stem at the root, running back toward -X; the silt line is z = 0. Real size at scale 1: 28 m wide, the
    forecastle rail 19 m above the silt, 118 m long. Returns {"root", "objects", "mat"}."""
    mat, nd, bsdf = e2f.material("old_iron", Roughness=0.92)
    co = e2f.object_coords(nd)
    run = nd.noise(1.0, 6.0, 0.7, P._map(nd, co, (0.45, 0.45, 0.09)))
    blot = nd.noise(0.35, 6.0, 0.65, co)
    c = nd.mix(blot, e2f.rgba(0.030, 0.026, 0.022), e2f.rgba(0.085, 0.060, 0.040))
    nd.set(bsdf, "Base Color", nd.mix(smooth(nd, run, 0.45, 0.75), c, e2f.rgba(0.14, 0.085, 0.045)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", run, nd.math("MULTIPLY", blot, 0.6)), strength=0.35, distance=0.3))
    root = e2f.empty(name, (0, 0, 0), col)
    B = 14.0

    def breadth(x, z):
        t = max(0.0, min(1.0, 1 + x / 46.0))             # 0 at 46 m aft, 1 at the stem
        flare = 2.0 + 0.055 * max(0.0, z)
        return max(0.14, B * (1 - t ** flare))

    def deck(x):
        k = max(0.0, 1 + x / 60.0)
        return 15.0 + 3.0 * k ** 2

    s = P.Geo()
    xs = [-118 + i * 2.0 for i in range(36)] + [-46 + i * 1.0 for i in range(41)] + [-5 + i * 0.5 for i in range(11)]
    lv = 9
    top = lambda x: deck(x) + (1.1 if x > -32 else 0.0)
    for side in (-1, 1):
        vs = []
        for x in xs:
            for j in range(lv):
                z = -3.0 + (top(x) + 3.0) * j / (lv - 1)
                vs.append((x, side * breadth(x, z), z))
        for i in range(len(xs) - 1):
            for j in range(lv - 1):
                a = i * lv + j
                q = (a, a + lv, a + lv + 1, a + 1)
                s.add([vs[k] for k in (q if side < 0 else q[::-1])], [(0, 1, 2, 3)], 0)
    skin = s.finish(f"{name}_skin", col, [mat], smooth=True, recalc=False, angle=50, parent=root)
    g = P.Geo()
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        drop = lambda x: 2.6 if -50 < x < -33 else 0.0     # the well deck
        d = drop((a + b) / 2)
        g.quad((a, -breadth(a, deck(a)), deck(a) - d), (b, -breadth(b, deck(b)), deck(b) - d), (b, breadth(b, deck(b)), deck(b) - d), (a, breadth(a, deck(a)), deck(a) - d), 0)
    for x in (-33.0, -50.0):
        g.box((x, 0, deck(x) - 1.3), (0.3, 2 * breadth(x, 15.0), 2.6), 0)
    g.beam((0.05, 0, -3), (0.10, 0, 19.2), 0.42, 0)
    rail_pts = lambda sd: [(x, sd * (breadth(x, deck(x)) - 0.1), top(x)) for x in (-0.6, -3, -6, -10, -14, -18, -23, -28, -31.8)]
    for sd in (-1, 1):
        g.rail(rail_pts(sd), 0, h=1.15, post=1.5, w=0.12)
        g.rail([(x, sd * 13.6, deck(x)) for x in (-51, -58, -66, -76)], 0, h=1.15, post=2.0, w=0.12)
        g.box((-13.0, sd * 3.0, deck(-13) + 0.7), (3.0, 1.6, 1.4), 0)
        g.tube((-19.0, sd * 4.2, deck(-19)), (-19.0, sd * 4.2, deck(-19) + 1.7), 0.7, 0, 14)
        # an anchor snug in its place high on the bow
        y = sd * (breadth(-7.0, 13.0) + 0.25)
        g.beam((-7.0, y, 14.4), (-7.0, y, 11.6), 0.45, 0)
        g.beam((-8.2, y, 12.2), (-5.8, y, 12.2), 0.5, 0)
        for x in (-38.0, -45.0):                          # cargo cranes folded on the well deck
            g.tube((x, sd * 6.5, 12.4), (x, sd * 6.5, 19.5), 0.45, 0, 12)
    g.beam((-24.0, -9.0, deck(-24)), (-19.5, 0, deck(-19) + 0.05), 0.25, 0, h=1.6)      # breakwater
    g.beam((-24.0, 9.0, deck(-24)), (-19.5, 0, deck(-19) + 0.05), 0.25, 0, h=1.6)
    g.tube((-1.6, 0, deck(0)), (-1.6, 0, deck(0) + 5.0), 0.12, 0, 8)
    g.tube((-41.5, 0, 12.0), (-47.5, 0, 43.0), 0.55, 0, 16, r2=0.25)                    # foremast, raked aft
    g.tube((-43.9, 0, 26.0), (-43.9, 0, 27.6), 0.95, 0, 14)
    for sd in (-1, 1):
        g.tube((-46.5, 0, 38.0), (-55.0, sd * 13.2, 15.6), 0.07, 0, 5)
        g.tube((-46.5, 0, 38.0), (-51.5, sd * 13.4, 15.6), 0.07, 0, 5)
    g.tube((-47.2, 0, 42.0), (-3.0, 0, deck(-3) + 1.0), 0.07, 0, 5)
    for k, (x1, hw, z0, z1) in enumerate([(-62, 11.5, 15.2, 18.0), (-64, 11.0, 18.0, 20.8), (-66, 10.0, 20.8, 23.6)]):
        g.box(((x1 - 118) / 2, 0, (z0 + z1) / 2), (x1 + 118, 2 * hw, z1 - z0), 0)
        g.rail([(-117, -hw - 0.4, z1), (x1 + 0.6, -hw - 0.4, z1), (x1 + 0.6, hw + 0.4, z1), (-117, hw + 0.4, z1)], 0, h=1.1, post=2.2, w=0.12)
    g.tube((-84, 0, 23), (-86.5, 0, 42), 3.4, 0, 28)                                   # the first funnel
    parts = g.finish(f"{name}_parts", col, [mat], parent=root)
    root.scale = (scale,) * 3
    return {"root": root, "objects": [skin, parts], "mat": mat}


# ----------------------------------------------------------------------------- the parking lot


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


def container(col, name, color, loc, yaw, length=12.19):
    """A plain shipping container: corrugated sides, corner posts, doors with lock rods, no lettering."""
    M = [P.mat_steel(f"{name}_paint", color, rough=0.5, metallic=0.0, rust=0.6), P.mat_steel(f"{name}_steel", (0.16, 0.16, 0.16), rough=0.5, metallic=0.5, rust=0.5)]
    g = P.Geo()
    W, H, L = 2.44, 2.59, length
    n = int(L / 0.28)
    for sd in (-1, 1):                                 # corrugated sides as one folded sheet
        vs = []
        for k in range(n):
            x0 = -L / 2 + 0.1 + (L - 0.2) * k / n
            w = (L - 0.2) / n
            for dx, dy in ((0.0, 0.0), (0.22, -0.04), (0.5, -0.04), (0.72, 0.0)):
                vs += [(x0 + dx * w, sd * (W / 2 - 0.02 + dy), 0.16), (x0 + dx * w, sd * (W / 2 - 0.02 + dy), H - 0.10)]
        vs += [(L / 2 - 0.1, sd * (W / 2 - 0.02), 0.16), (L / 2 - 0.1, sd * (W / 2 - 0.02), H - 0.10)]
        g.add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(vs) // 2 - 1)], 0)
        for z, hh in ((0.09, 0.18), (H - 0.06, 0.12)):
            g.box((0, sd * (W / 2 - 0.05), z), (L, 0.10, hh), 0)
        for x in (-L / 2 + 0.08, L / 2 - 0.08):
            g.box((x, sd * (W / 2 - 0.08), H / 2), (0.16, 0.16, H), 0)
            for z in (0.06, H - 0.06):
                g.box((x, sd * (W / 2 - 0.085), z), (0.18, 0.18, 0.124), 1)
    g.box((0, 0, H - 0.045), (L - 0.1, W - 0.1, 0.03), 0)
    g.box((0, 0, 0.12), (L - 0.1, W - 0.1, 0.10), 1)
    g.box((-L / 2 + 0.06, 0, H / 2), (0.05, W - 0.2, H - 0.2), 0)
    g.box((L / 2 - 0.06, 0, H / 2), (0.05, W - 0.2, H - 0.2), 0)
    g.box((L / 2 - 0.02, 0, H / 2), (0.05, 0.03, H - 0.3), 1)
    for y in (-0.85, -0.35, 0.35, 0.85):
        g.tube((L / 2 + 0.02, y, 0.15), (L / 2 + 0.02, y, H - 0.15), 0.022, 1, 8)
        g.box((L / 2 + 0.03, y + 0.12, 1.15), (0.03, 0.34, 0.04), 1)
    o = g.finish(name, col, M)
    o.location = loc
    o.rotation_euler = (0, 0, yaw)
    return o


def houses(col, spots, name="houses"):
    """Plain wooden harbor houses: colored clapboard, white trim, gable roofs. spots = [(x, y, z, yaw, color index)]."""
    colors = [(0.30, 0.055, 0.040), (0.40, 0.25, 0.06), (0.06, 0.13, 0.22), (0.50, 0.50, 0.47), (0.09, 0.17, 0.12), (0.20, 0.20, 0.21)]
    M = []
    for i, c in enumerate(colors):
        mat, nd, bsdf = e2f.material(f"clapboard_{i}", Roughness=0.7)
        z = P._sep(nd, e2f.object_coords(nd))["Z"]
        ln = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", z, 0.16)), 0.14)
        n = nd.noise(0.6, 5.0, 0.6, e2f.object_coords(nd))
        col0 = nd.mix(nd.math("MULTIPLY", n, 0.5), e2f.rgba(*c), e2f.rgba(c[0] * 0.5, c[1] * 0.5, c[2] * 0.5))
        nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", ln, 0.6), col0, e2f.gray(0.02)))
        M.append(mat)
    trim, glass, roof = len(M), len(M) + 1, len(M) + 2
    M += [e2f.mat_plain("house_trim", (0.55, 0.56, 0.55), rough=0.6), e2f.mat_plain("house_glass", (0.018, 0.022, 0.028), rough=0.12),
          e2f.mat_plain("house_roof", (0.045, 0.046, 0.050), rough=0.85)]
    g = P.Geo()
    rng = random.Random(4)
    for x, y, z, yaw, ci in spots:
        w, d, h, pk = rng.uniform(6.2, 8.4), rng.uniform(8.0, 10.0), rng.choice((5.6, 5.8, 8.0)), rng.uniform(1.6, 3.0)
        c, s = math.cos(yaw), math.sin(yaw)
        at = lambda u, v, t: (x + u * c - v * s, y + u * s + v * c, z + t)
        base = -3.0
        vs = [at(-w / 2, -d / 2, base), at(w / 2, -d / 2, base), at(w / 2, d / 2, base), at(-w / 2, d / 2, base), at(-w / 2, -d / 2, h), at(w / 2, -d / 2, h), at(w / 2, d / 2, h),
              at(-w / 2, d / 2, h), at(0, -d / 2, h + pk), at(0, d / 2, h + pk)]
        g.add(vs, [(0, 1, 5, 8, 4), (1, 2, 6, 5), (2, 3, 7, 9, 6), (3, 0, 4, 7)], ci)
        e = 0.35
        for sd in (-1, 1):
            k = pk / (w / 2)
            p = [at(0, -d / 2 - e, h + pk + 0.05), at(sd * (w / 2 + e), -d / 2 - e, h - e * k + 0.05), at(sd * (w / 2 + e), d / 2 + e, h - e * k + 0.05), at(0, d / 2 + e, h + pk + 0.05)]
            q = [(a, b, t + 0.16) for a, b, t in p]
            g.add(p + q, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], roof)
        for lvl in range(2 if h < 7 else 3):
            zz = 1.6 + lvl * 2.6
            for u in (-w / 4, w / 4):
                if lvl == 0 and u > 0:
                    g.box(at(u, -d / 2, 1.0), (1.05, 0.12, 2.1), trim, yaw)
                    continue
                g.box(at(u, -d / 2, zz), (1.25, 0.10, 1.65), trim, yaw)
                g.box(at(u, -d / 2 - 0.03, zz), (0.95, 0.10, 1.35), glass, yaw)
            for v in (-d / 4, d / 4):
                for sd in (-1, 1):
                    g.box(at(sd * w / 2, v, zz), (0.10, 1.25, 1.65), trim, yaw)
                    g.box(at(sd * (w / 2 + 0.03), v, zz), (0.10, 0.95, 1.35), glass, yaw)
        for u in (-w / 2, w / 2):
            g.box(at(u, -d / 2, h / 2), (0.16, 0.16, h), trim, yaw)
        g.box(at(w * 0.18, d * 0.2, h + pk * 0.8), (0.7, 0.7, 1.9), roof, yaw)
    return g.finish(name, col, M), M


def transport_frame(col, name="transport_frame"):
    """A low steel frame on blocks that carries the sub: 7.6 x 2.7 m, its top 0.62 above the ground."""
    M = [P.mat_steel("tframe", (0.050, 0.062, 0.078), rough=0.5, metallic=0.2, rust=0.6), P.mat_steel("tblock", (0.20, 0.15, 0.10), rough=0.85, metallic=0.0, rust=0.0)]
    g = P.Geo()
    for y in (-1.25, -0.80, 0.80, 1.25):
        g.beam((-3.8, y, 0.47), (3.8, y, 0.47), 0.14, 0, h=0.30)
    for x in (-3.8, -2.2, -0.7, 0.8, 2.3, 3.8):
        g.beam((x, -1.32, 0.45), (x, 1.32, 0.45), 0.14, 0, h=0.24)
    for x in (-3.2, 0.0, 3.2):
        for y in (-1.05, 1.05):
            g.box((x, y, 0.15), (0.35, 0.75, 0.30), 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.ring((sx * 3.55, sy * 1.25), 0.05, 0.11, 0.62, 0.67, 0, 14)
    return g.finish(name, col, M)
