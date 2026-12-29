"""New Glenn (video 18), set PAD: effects and state dressing (haze, vapor, fire, steam, smoke, the glowing outlines,
the cranes, the inside of the hangar). pad.py holds the complex; pad_states.py lists the states and their views.

Lessons already paid for:
- big noise-driven volumes seen from far away render for minutes; clouds of steam, smoke and fire here are meshes
  ("billows": lumpy spheres with soft edges that glow in their creases; smoke_plume(): nested lumpy tubes).
  Volumes are kept small or uniform.
- do not overdo light power: the fire's own light on a cloud layer turned the whole frame gray, so that glow is
  painted on the cloud (cloud_deck), and the flames stay bright while the lamps round them stay modest.
- never call a bmesh operator thousands of times; scatters are built with numpy from one template.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import pad as P  # noqa: E402

DECK_Z, R = P.DECK_Z, P.R
Geo = P.Geo


# ----------------------------------------------------------------------------- camera glow


def bloom(scene, threshold=1.5, strength=0.35, size=0.45):
    """A soft glow round anything brighter than white (lamps, fire, the outlines), added after the render."""
    try:
        g = bpy.data.node_groups.new("pad_bloom", "CompositorNodeTree")
        g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = g.nodes.new("CompositorNodeRLayers")
        gl = g.nodes.new("CompositorNodeGlare")
        out = g.nodes.new("NodeGroupOutput")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = threshold
        gl.inputs["Strength"].default_value = strength
        gl.inputs["Size"].default_value = size
        g.links.new(rl.outputs["Image"], gl.inputs["Image"])
        g.links.new(gl.outputs["Image"], out.inputs["Image"])
        scene.compositing_node_group = g
        scene.render.use_compositing = True
    except Exception as err:  # an older or newer Blender: the stills still render, only without the glow
        print("bloom skipped:", err)


# ----------------------------------------------------------------------------- volumes and glows


def _bare(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    return mat, nd, out


def mat_volume(name, density, color=(1, 1, 1), aniso=0.0, emission=0.0, emission_color=(1, 0.5, 0.15), noise=0.0, detail=5.0,
               ball=False, cut=0.45, stretch=(1, 1, 1)):
    """A smoke/steam/haze material. noise > 0 breaks it up (scale in 1/m); ball=True fades it out toward the box's edge."""
    mat, nd, out = _bare(name)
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


def mat_glow(name, color, strength, power=2.0):
    """A soft ball of light: bright where you look through its middle, fading to nothing at its edge."""
    mat, nd, out = _bare(name)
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


def mat_flame(name, x0, x1, hot=(0.75, 0.86, 1.0), cool=(1.0, 0.45, 0.12), strength=60.0, power=1.6, diamonds=0.0, streak=0.0):
    """An exhaust plume on a lathe (object X runs along it from x0 to x1): hot at the nozzle, cooler and thinner
    toward the end, see-through at the edge. diamonds > 0 adds shock diamonds at that spacing in meters; streak
    (0..1) tears it into separate tongues of flame with gaps between them."""
    mat, nd, out = _bare(name)
    sep = P._sep(nd, e2f.object_coords(nd))
    t = nd.math("DIVIDE", nd.math("SUBTRACT", sep["X"], x0), x1 - x0, clamp=True)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    core = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), power)
    k = nd.math("MULTIPLY", core, nd.math("SUBTRACT", 1.0, nd.math("POWER", t, 1.5)))
    s = nd.math("MULTIPLY", strength, nd.math("ADD", 0.25, nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, t), 0.75)))
    if diamonds:
        s = nd.math("MULTIPLY", s, nd.math("ADD", 0.6, nd.math("MULTIPLY", nd.math("POWER", nd.math("ABSOLUTE", nd.math("SINE", nd.math("MULTIPLY", sep["X"], math.pi / diamonds))), 3.0), 1.4)))
    wisp = nd.noise(1.0, 4.0, 0.6, P._map(nd, e2f.object_coords(nd), (0.25, 1.6, 1.6)))
    k = nd.math("MULTIPLY", k, nd.math("ADD", 0.65, nd.math("MULTIPLY", wisp, 0.7)), clamp=True)
    if streak:
        tong = nd.ramp(nd.noise(0.35, 5.0, 0.65, P._map(nd, e2f.object_coords(nd), (0.2, 1.0, 1.0))), [(0.40, e2f.gray(0)), (0.70, e2f.gray(1))])
        k = nd.math("MULTIPLY", k, nd.math("ADD", 1.0 - streak, nd.math("MULTIPLY", tong, streak)))
    em = nd.new("ShaderNodeEmission")
    nd.l.new(nd.mix(nd.math("POWER", t, 0.7), e2f.rgba(*hot), e2f.rgba(*cool)), em.inputs["Color"])
    nd.l.new(s, em.inputs["Strength"])
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(k, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


# ----------------------------------------------------------------------------- billows: steam, smoke and fire as meshes


def _noise3(p, seed=0.0):
    i = np.floor(p)
    f = p - i
    f = f * f * (3 - 2 * f)

    def h(dx, dy, dz):
        v = np.sin((i[..., 0] + dx) * 127.1 + (i[..., 1] + dy) * 311.7 + (i[..., 2] + dz) * 74.7 + seed * 19.19) * 43758.5453
        return v - np.floor(v)

    fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
    a = (h(0, 0, 0) * (1 - fx) + h(1, 0, 0) * fx) * (1 - fy) + (h(0, 1, 0) * (1 - fx) + h(1, 1, 0) * fx) * fy
    b = (h(0, 0, 1) * (1 - fx) + h(1, 0, 1) * fx) * (1 - fy) + (h(0, 1, 1) * (1 - fx) + h(1, 1, 1) * fx) * fy
    return a * (1 - fz) + b * fz


def _fbm3(p, seed=0.0):
    return (_noise3(p, seed) + 0.5 * _noise3(p * 2.1, seed + 3) + 0.25 * _noise3(p * 4.3, seed + 7)) / 1.75


def billows(name, centers, radii, col, mat, seed=1, lump=0.30, heat=None, subdiv=3, shadow=False, others=None):
    """A cloud as one mesh: a lumpy sphere at each center. Every vertex carries two attributes for the material:
    `valley` (1 in the creases where billows meet, 0 on their crowns) and `heat` (given per billow, 0..1)."""
    centers = np.asarray(centers, float)
    radii = np.asarray(radii, float)
    n = len(centers)
    rng = np.random.default_rng(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    tv = np.array([v.co[:] for v in bm.verts])
    tf = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    nv = len(tv)
    q = tv[None] * 1.5 + rng.uniform(0, 100, (n, 1, 3))
    d = _fbm3(q, seed)
    pos = centers[:, None, :] + tv[None] * (radii[:, None] * (1 + lump * (d - 0.5) * 2.4))[:, :, None]
    valley = np.zeros((n, nv))
    oc, orad = (centers, radii) if others is None else (np.concatenate([centers, others[0]]), np.concatenate([radii, others[1]]))
    for i in range(n):
        dist = np.linalg.norm(pos[i][:, None, :] - oc[None], axis=2) / orad[None]
        dist[:, i] = 9.0
        valley[i] = np.clip((1.5 - dist.min(axis=1)) / 0.5, 0.0, 1.0)
    faces = tf[None] + (np.arange(n) * nv)[:, None, None]
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * nv)
    me.vertices.foreach_set("co", pos.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    me.polygons.add(faces.shape[0] * faces.shape[1])
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 3, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(faces.size // 3, 3, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(faces.size // 3, bool))
    me.update(calc_edges=True)
    me.attributes.new("valley", "FLOAT", "POINT").data.foreach_set("value", valley.ravel())
    hv = np.repeat(np.asarray(heat if heat is not None else np.zeros(n), float), nv)
    me.attributes.new("heat", "FLOAT", "POINT").data.foreach_set("value", hv)
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.visible_shadow = shadow
    return o


def mat_billow(name, color=(0.85, 0.85, 0.85), glow=0.0, glow_stops=None, src=None, reach=80.0, soft=0.35, through=0.5, valley_w=0.5,
               heat_w=1.0, grain=0.05, fade_z=None, alpha=1.0):
    """The surface of a billow cloud: matte, letting light through from behind, soft at its outline, and glowing
    from inside. The glow follows `heat` + `valley` (and, with src, distance from that point over `reach` meters)
    through glow_stops (position, color) and is multiplied by `glow`. fade_z=(z0, z1) thins it out with height."""
    mat, nd, out = _bare(name)
    co = e2f.object_coords(nd)
    dif = nd.new("ShaderNodeBsdfDiffuse", inputs={"Color": e2f.rgba(*color)})
    trn = nd.new("ShaderNodeBsdfTranslucent", inputs={"Color": e2f.rgba(*color)})
    body = nd.new("ShaderNodeMixShader")
    body.inputs[0].default_value = through
    nd.l.new(dif.outputs[0], body.inputs[1])
    nd.l.new(trn.outputs[0], body.inputs[2])
    surf = body.outputs[0]
    tex = nd.noise(grain, 5.0, 0.6, co)
    if glow:
        va = nd.new("ShaderNodeAttribute", attribute_name="valley")
        he = nd.new("ShaderNodeAttribute", attribute_name="heat")
        e = nd.math("ADD", nd.math("MULTIPLY", he.outputs["Fac"], heat_w), nd.math("MULTIPLY", va.outputs["Fac"], valley_w))
        e = nd.math("ADD", e, nd.math("MULTIPLY", nd.math("SUBTRACT", tex, 0.5), 0.5))
        if src is not None:
            sub = nd.new("ShaderNodeVectorMath", operation="DISTANCE")
            nd.l.new(co, sub.inputs[0])
            sub.inputs[1].default_value = src
            near = nd.math("DIVIDE", 1.0, nd.math("ADD", 1.0, nd.math("POWER", nd.math("DIVIDE", sub.outputs["Value"], reach), 2.0)))
            e = nd.math("MULTIPLY", e, near)
        stops = glow_stops or [(0.0, (0, 0, 0)), (0.5, (1.0, 0.35, 0.08)), (1.0, (1.0, 0.8, 0.5))]
        em = nd.new("ShaderNodeEmission", inputs={"Strength": glow})
        nd.l.new(nd.ramp(nd.math("MINIMUM", e, 1.0), stops), em.inputs["Color"])
        add = nd.new("ShaderNodeAddShader")
        nd.l.new(surf, add.inputs[0])
        nd.l.new(em.outputs[0], add.inputs[1])
        surf = add.outputs[0]
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    a = nd.ramp(nd.math("ADD", lw.outputs["Facing"], nd.math("MULTIPLY", nd.math("SUBTRACT", tex, 0.5), 0.25)), [(1.0 - soft, e2f.gray(1)), (0.98, e2f.gray(0))])
    if fade_z is not None:
        sep = P._sep(nd, co)
        a = nd.math("MULTIPLY", a, nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", nd.math("SUBTRACT", sep["Z"], fade_z[0]), fade_z[1] - fade_z[0], clamp=True)))
    if alpha != 1.0:
        a = nd.math("MULTIPLY", a, alpha)
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(a, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(surf, mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def plume(rng, start, direction, length, r0, r1, count, spread=0.5, rise=0.0, curl=0.25):
    """Centers and radii for a plume that leaves `start` along `direction`, widening from r0 to r1."""
    start, direction = np.asarray(start, float), np.asarray(direction, float)
    direction = direction / np.linalg.norm(direction)
    t = np.sort(rng.random(count) ** 0.8)
    rad = r0 + (r1 - r0) * t
    side = rng.normal(0, 1, (count, 3)) * (rad * spread)[:, None]
    c = start[None] + direction[None] * (t * length)[:, None] + side
    c[:, 2] += rise * t ** 1.6 + rad * curl
    return c, rad * rng.uniform(0.6, 1.15, count), t


def sprout(rng, centers, radii, heat=None, k=4, size=(0.28, 0.5)):
    """Smaller billows budding from the surface of the big ones (returns centers, radii, heat)."""
    n = len(centers)
    d = rng.normal(0, 1, (n, k, 3))
    d[:, :, 2] = np.abs(d[:, :, 2]) * 0.8 + 0.1
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    c = (centers[:, None, :] + d * (radii[:, None, None] * 0.82)).reshape(-1, 3)
    r = (radii[:, None] * rng.uniform(size[0], size[1], (n, k))).ravel()
    h = None if heat is None else np.repeat(heat, k)
    return c, r, h


def mat_smoke(name, color=(0.035, 0.033, 0.032), alpha=0.85, soft=0.55, tear=0.05, thin=0.5):
    """Smoke as a surface, for smoke_plume(): soft at its outline, torn into holes by noise (more of them with
    height, by `thin`), fading out at the top. Reads the mesh's `t` attribute (0 at the foot, 1 at the top)."""
    mat, nd, out = _bare(name)
    co = e2f.object_coords(nd)
    dif = nd.new("ShaderNodeBsdfDiffuse", inputs={"Color": e2f.rgba(*color)})
    trn = nd.new("ShaderNodeBsdfTranslucent", inputs={"Color": e2f.rgba(*color)})
    body = nd.new("ShaderNodeMixShader")
    body.inputs[0].default_value = 0.35
    nd.l.new(dif.outputs[0], body.inputs[1])
    nd.l.new(trn.outputs[0], body.inputs[2])
    t = nd.new("ShaderNodeAttribute", attribute_name="t").outputs["Fac"]
    tex = nd.noise(tear, 6.0, 0.62, P._map(nd, co, (1.0, 1.0, 0.45)))
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    a = nd.ramp(nd.math("ADD", lw.outputs["Facing"], nd.math("MULTIPLY", nd.math("SUBTRACT", tex, 0.5), 0.5)), [(1.0 - soft, e2f.gray(1)), (0.96, e2f.gray(0))])
    hole = nd.ramp(nd.math("SUBTRACT", tex, nd.math("MULTIPLY", t, thin)), [(0.22, e2f.gray(0)), (0.50, e2f.gray(1))])
    a = nd.math("MULTIPLY", nd.math("MULTIPLY", a, hole), nd.math("SUBTRACT", 1.0, nd.math("POWER", t, 3.0)))
    a = nd.math("MULTIPLY", a, alpha)
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(a, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(body.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def smoke_plume(name, base, height, r0, r1, col, mat, drift=(60.0, -30.0), seed=1, rings=110, segs=30, shells=3, wobble=0.55, lump=0.5):
    """Smoke rising from `base`: a few nested lumpy tubes that climb `height` meters, widen from r0 to r1, lean
    over by `drift` (meters at the top) and wander on the way. Surfaces only, so it renders as fast as steel."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 1.0, rings)
    z = t * height
    rad = r0 + (r1 - r0) * t ** 0.8
    ph = rng.uniform(0, 6.28, 6)
    wl = height / np.array([2.3, 5.1, 3.4, 6.7])
    mx = drift[0] * t ** 1.6 + rad * wobble * (np.sin(z / wl[0] + ph[0]) + 0.5 * np.sin(z / wl[1] + ph[1]))
    my = drift[1] * t ** 1.6 + rad * wobble * (np.sin(z / wl[2] + ph[2]) + 0.5 * np.sin(z / wl[3] + ph[3]))
    ang = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    verts, faces, tt = [], [], []
    for s in range(shells):
        k = 1.0 - 0.27 * s
        off = rng.uniform(-0.25, 0.25, 2) * (s > 0)
        q = np.stack([np.cos(ang)[None, :] * 1.2 + 0 * z[:, None], np.sin(ang)[None, :] * 1.2 + 0 * z[:, None], (z / (6.0 + rad * 1.1))[:, None] + 0 * ang[None, :]], 2)
        d = _fbm3(q + rng.uniform(0, 50, 3), seed + s)
        rr = (rad * k)[:, None] * (1.0 + lump * (d - 0.5) * 2.4)
        x = base[0] + (mx + off[0] * rad)[:, None] + rr * np.cos(ang)[None, :]
        y = base[1] + (my + off[1] * rad)[:, None] + rr * np.sin(ang)[None, :]
        zz = base[2] + z[:, None] + 0 * ang[None, :]
        v0 = len(verts) * rings * segs
        verts.append(np.stack([x, y, zz], 2).reshape(-1, 3))
        tt.append(np.repeat(t, segs))
        i = np.arange(rings - 1)[:, None] * segs
        j = np.arange(segs)[None, :]
        j1 = (j + 1) % segs
        faces.append(np.stack([i + j, i + j1, i + segs + j1, i + segs + j], 2).reshape(-1, 4) + v0)
    verts, faces, tt = np.concatenate(verts), np.concatenate(faces), np.concatenate(tt)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.update(calc_edges=True)
    me.attributes.new("t", "FLOAT", "POINT").data.foreach_set("value", tt)
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.visible_shadow = False
    return o


# ----------------------------------------------------------------------------- the glowing outlines of what was lost


def mat_ghost(name="ghost", color=(0.45, 0.85, 1.0), strength=9.0, rings=9.8, fill=0.035):
    """A glowing outline of something that is gone: a crisp bright line at the silhouette, thin rings along the
    body, and almost nothing in between."""
    mat, nd, out = _bare(name)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    rim = nd.ramp(lw.outputs["Facing"], [(0.80, e2f.gray(0)), (0.90, e2f.gray(1))])
    a = nd.math("ADD", rim, fill)
    if rings:
        sep = P._sep(nd, e2f.object_coords(nd))
        ln = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", sep["X"], 0.2), rings)), 0.16 / rings)
        a = nd.math("ADD", a, nd.math("MULTIPLY", ln, 0.6))
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color), "Strength": strength})
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("MINIMUM", a, 1.0), mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def mat_ghost_wire(name="ghost_wire", color=(0.45, 0.85, 1.0), strength=7.0, alpha=0.8):
    """The same glow for lattice work, where every bar is already a line."""
    mat, nd, out = _bare(name)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color), "Strength": strength})
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = alpha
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


def ghosts(pad, te_angle=14.0, color=(0.45, 0.85, 1.0), strength=1.0):
    """What was lost, as glowing outlines where it stood: the rocket, the lightning tower, the transporter-erector.
    Returns the collection; its objects "ghost_rocket", "ghost_lightning", "ghost_carriage" and "ghost_arm" can be
    moved, turned and faded by a sequence."""
    col = e2f.collection("ghosts")
    M = pad["M"]
    g = mat_ghost("ghost", color, 8.0 * strength)
    gw = mat_ghost_wire("ghost_wire", color, 4.2 * strength)
    rk = P.build_rocket(col, M)
    rk.name = "ghost_rocket"
    ghostify([rk], g)
    for c in list(rk.children):      # keep the outline clean: no small fittings
        if c.name.startswith(("stage1_fittings", "stage2_fittings", "engine_plumbing", "powerhead", "heat_shield")):
            bpy.data.objects.remove(c, do_unlink=True)
    LX, LY, LH = P.LIGHTNING

    def tri(z):
        s = 5.5 * (1 - z / LH) + 1.0
        return [Vector((LX + s * math.cos(a), LY + s * math.sin(a), z)) for a in (math.radians(90), math.radians(210), math.radians(330))]

    lt = P.lattice("ghost_lightning", tri, 0.0, LH + 14.0, 7.5, 0.30, col, gw)
    car = e2f.empty("ghost_carriage", (0, 0, 0), col)
    arm = e2f.empty("ghost_arm", tuple(P.HINGE), col)
    arm.parent = car
    arm.rotation_euler = (0, math.radians(te_angle), 0)
    sb = P.lattice("ghost_strongback", lambda z: [Vector((x, y, z)) for x, y in ((-5.0, -2.6), (-1.0, -2.6), (-1.0, 2.6), (-5.0, 2.6))], 1.0, 80.0, 5.0, 0.34, col, gw)
    sb.parent = arm
    top = DECK_Z + 0.4
    geo = Geo()
    for sy in (-1, 1):
        geo.beam((10, sy * 5.0, top), (94, sy * 5.0, top), 0.5)
        geo.beam((10, sy * 5.0, 2.3), (94, sy * 5.0, 2.3), 0.5)
        for x in range(12, 93, 10):
            geo.beam((x, sy * 5.0, 2.3), (x, sy * 5.0, top), 0.4)
    for x in range(12, 93, 10):
        geo.beam((x, -5.0, top), (x, 5.0, top), 0.4)
    th = math.radians(te_angle)
    for sy in (-3.6, 3.6):
        foot = Vector((P.HINGE.x + 27.0, sy, top + 0.9))
        tip = P.HINGE + Vector((-1.0 * math.cos(th) + 24.0 * math.sin(th), sy, 1.0 * math.sin(th) + 24.0 * math.cos(th)))
        geo.tube(foot, tip, 0.5, 0, 10)
    cf = geo.finish("ghost_carriage_frame", col, [gw], recalc=False, shadow=False, parent=car)
    for o in (lt, sb, cf):
        o.visible_shadow = False
    return col


# ----------------------------------------------------------------------------- dressing shared by every state


def vehicle(g, x, y, yaw, kind=0, mat=0):
    """A parked van or flatbed truck, 6-8 m long (mats: body at `mat`, 3 dark glass, 4 rubber)."""
    c, s = math.cos(yaw), math.sin(yaw)

    def at(dx, dy, z):
        return (x + dx * c - dy * s, y + dx * s + dy * c, z)

    if kind == 0:      # van
        g.box(at(0, 0, 1.35), (5.6, 2.1, 1.9), mat, yaw)
        g.box(at(2.0, 0, 1.9), (1.5, 2.12, 0.7), 3, yaw)
    else:              # truck with a flat bed
        g.box(at(2.2, 0, 1.6), (2.2, 2.3, 2.2), mat, yaw)
        g.box(at(2.9, 0, 2.1), (0.85, 2.32, 0.8), 3, yaw)
        g.box(at(-1.6, 0, 1.15), (5.4, 2.4, 0.35), 5, yaw)
    for dx in (-1.8, 1.8):
        for dy in (-1.0, 1.0):
            a, b = at(dx, dy - 0.15, 0.45), at(dx, dy + 0.15, 0.45)
            g.tube(a, b, 0.45, 4, 10)


def dressing(pad, burnt=False, night=False):
    """Things round the complex that every state shares: painted lines, equipment sheds, the fence and gate, road
    lamps, a parking lot with a few vehicles, a pond and dirt tracks."""
    col, M = pad["col"], pad["M"]
    shed = P.mat_siding("shed_siding", (0.52, 0.52, 0.49))
    g = Geo()   # 0 line yellow, 1 shed, 2 roof, 3 glass, 4 rubber, 5 mast steel, 6 white, 7 dirt, 8 line white, 9 red
    # painted lines round the apron and along the road, a hatched keep-out zone at the foot of the pad
    for (sx, sy, x, y) in ((236, 0.5, -10, 156), (236, 0.5, -10, -106), (0.5, 262, 106, 25), (0.5, 262, -126, 25)):
        g.box((x, y, 0.045), (sx, sy, 0.02), 0)
    for sy in (-11.5, 11.5):
        g.box((300, sy, 0.055), (360, 0.4, 0.02), 8)
    for x in range(125, 480, 14):
        g.box((x, 0, 0.055), (6, 0.3, 0.02), 8)
    for k in range(-9, 10):
        g.box((16.0, k * 1.6, 0.045), (4.0, 0.35, 0.02), 0, math.radians(40))
    # equipment buildings with doors and roof units
    for i, (x, y, sx, sy, h) in enumerate(((85, -92, 22, 12, 6), (-112, 132, 18, 10, 5), (-60, 142, 14, 9, 4.5), (-100, -20, 10, 8, 4), (-96, 150, 12, 8, 4))):
        g.box((x, y, h / 2), (sx, sy, h), 1)
        g.box((x, y, h + 0.15), (sx + 0.8, sy + 0.8, 0.3), 2)
        g.box((x - sx * 0.2, y - sy / 2 - 0.05, 1.2), (1.4, 0.12, 2.4), 2)
        g.box((x + sx * 0.25, y, h + 0.8), (2.0, 2.0, 1.0), 5)
        pad["lamps"].append((x - sx * 0.2, y - sy / 2 - 0.8, 3.0, 0.6))
    # dirt tracks
    g.box((160, 250, 0.0), (9, 520, 0.3), 7)
    g.box((540, 330, 0.0), (900, 9, 0.3), 7)
    # fence round the apron with a gate across the road, a guard booth
    fence = [(-190, -128), (130, -128), (130, -16)]
    fence2 = [(130, 16), (130, 178), (-190, 178), (-190, -128)]
    for line in (fence, fence2):
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            L = math.hypot(bx - ax, by - ay)
            n = int(L / 4)
            for i in range(n + 1):
                px, py = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                g.beam((px, py, 0), (px, py, 2.7), 0.09, 5)
            for z in (0.15, 1.35, 2.6):
                g.beam((ax, ay, z), (bx, by, z), 0.05, 5)
    for sy in (-1, 1):       # the gate: two closed leaves
        g.beam((130, sy * 16, 0), (130, sy * 16, 3.2), 0.3, 5)
        for z in (0.3, 1.4, 2.5):
            g.beam((130, sy * 16, z), (130, sy * 0.15, z), 0.08, 5)
        for k in range(1, 8):
            g.beam((130, sy * k * 2.0, 0.3), (130, sy * k * 2.0, 2.5), 0.05, 5)
        g.beam((130, sy * 16, 0.3), (130, sy * 0.15, 2.5), 0.05, 5)
    g.box((136, 21, 1.5), (3.2, 3.2, 3.0), 6)
    g.box((136, 21, 3.1), (3.8, 3.8, 0.2), 2)
    g.box((136, 19.35, 1.9), (2.2, 0.1, 1.1), 3)
    g.beam((133.5, 17.5, 0), (133.5, 17.5, 4.2), 0.14, 5)
    # road lamps, parking lot by the hangar with a few vehicles
    for x in range(150, 461, 44):
        g.tube((x, 14.5, 0), (x, 14.5, 9.0), 0.11, 5, 6)
        g.beam((x, 14.5, 9.0), (x, 12.0, 9.2), 0.12, 5)
        pad["lamps"].append((x, 12.0, 8.7, 2.2))
    HX = P.HANGAR_X
    e2f.box("parking", (70, 34, 0.3), (HX - 45, -42, -0.1), col, M["road"], bevel=0)
    for k in range(0, 13):
        g.box((HX - 77 + k * 5.4, -36, 0.065), (0.15, 9, 0.02), 8)
    rnd = random.Random(5)
    for k, kind, m in ((0, 0, 6), (1, 0, 5), (3, 1, 6), (4, 0, 6), (7, 0, 9), (8, 1, 5), (11, 0, 6)):
        vehicle(g, HX - 74.3 + k * 5.4, -36 + rnd.uniform(-0.8, 0.8), math.radians(90 + rnd.uniform(-3, 3)), kind, m)
    vehicle(g, 96, 128, math.radians(8), 1, 6)
    vehicle(g, 88, 136, math.radians(12), 0, 6)
    vehicle(g, -96, 118, math.radians(95), 0, 5)
    g.finish("dressing", col, [M["line"], shed, M["roof"], e2f.mat_plain("glass_dark", (0.02, 0.025, 0.03), rough=0.08), M["rubber"], M["mast"],
                               e2f.mat_plain("vehicle_white", (0.55, 0.55, 0.54), rough=0.35), e2f.mat_plain("dirt", (0.26, 0.21, 0.15), rough=0.95),
                               e2f.mat_plain("line_white", (0.55, 0.55, 0.52), rough=0.6), e2f.mat_plain("vehicle_red", (0.35, 0.04, 0.03), rough=0.35)], smooth=False)
    # the fence mesh itself: a faint veil between the posts
    veil, nd, out = _bare("fence_mesh")
    dif = nd.new("ShaderNodeBsdfDiffuse", inputs={"Color": e2f.gray(0.25)})
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.22
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(dif.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    fg = Geo()
    for line in (fence, fence2):
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            fg.quad((ax, ay, 0.15), (bx, by, 0.15), (bx, by, 2.6), (ax, ay, 2.6))
    fg.finish("fence_mesh", col, [veil], recalc=False, shadow=False)
    # the lamps this function added: their lenses, and an amber beacon on the gate post
    lg = Geo()
    for (x, y, z, k) in pad["lamps"][-(5 + 8):]:
        lg.box((x, y, z + 0.28), (0.7, 0.4, 0.14), 0)
        lg.box((x, y, z + 0.19), (0.6, 0.3, 0.05), 1)
    lg.finish("dressing_lamps", col, [M["mast"], M["work_lamp"]], shadow=False)
    amber, _ = e2f.mat_emission("beacon_amber", (1.0, 0.45, 0.03), 80.0 if night else 4.0)
    bg = Geo()
    bg.tube((133.5, 17.5, 4.2), (133.5, 17.5, 4.6), 0.18, 0, 10)
    pad["gate_beacon"] = bg.finish("gate_beacon", col, [amber], shadow=False)
    e2f.box("pond", (150, 70, 0.3), (210, -230, -0.1), col, M["sea"], bevel=0)


# ----------------------------------------------------------------------------- night: vapor


def night_vapor(pad):
    """Cold vapor drifting off the tanks, out of the vents, and along the ground."""
    col = pad["col"]
    m = mat_volume("vapor", 0.055, (0.95, 0.97, 1.0), noise=0.11, detail=6.0, ball=True, cut=0.42)
    volume_box("vapor_low", (70, 46, 14), (14, 4, 7.5), m, col)
    m2 = mat_volume("vapor_vent", 0.13, (0.95, 0.97, 1.0), noise=0.16, detail=6.0, ball=True, cut=0.40, stretch=(1, 1, 0.5))
    volume_box("vapor_vent_a", (34, 14, 12), (17, 2, 60), m2, col, rot=(0, math.radians(-12), 0))
    volume_box("vapor_vent_b", (26, 12, 9), (13, -2, 84), m2, col, rot=(0, math.radians(-10), 0))
    volume_box("vapor_vent_c", (22, 12, 10), (-8, 8, 36), m2, col, rot=(0, math.radians(8), math.radians(60)))


# ----------------------------------------------------------------------------- hotfire


def hotfire(pad, power=1.0):
    """Seven engines burning down into the deflector; the exhaust is turned along the trench and comes out as a
    jet of flame, then a huge cloud of steam rolling toward the sea, lit from inside; water spray at the table."""
    col = pad["col"]
    hw, ty0, ty1, depth = P.TRENCH
    rng = np.random.default_rng(11)
    flame = mat_flame("flame", -11.0, -2.4, hot=(0.55, 0.74, 1.0), cool=(1.0, 0.45, 0.12), strength=6.0 * power, power=1.3, diamonds=1.7)
    core = mat_flame("flame_core", -9.0, -2.2, hot=(1.0, 0.95, 0.88), cool=(0.7, 0.85, 1.0), strength=40.0 * power, power=1.0)
    for i, (x, y) in enumerate(P.ENGINES):
        ze = -(DECK_Z - 0.25 - 2.3) - (2.2 + 4.2 * (y + 4.0) / 8.0)     # down to the deflector's slope
        P.vlathe(f"flame_{i}", [(-2.4, 0.0), (-2.4, 0.90), (-3.4, 1.05), (-5.0, 0.95), (-7.0, 1.10), (ze - 2.3, 1.5), (ze - 2.3, 0.0)], 32, col, [flame], loc=(x, y, DECK_Z - 0.25)).visible_shadow = False
        P.vlathe(f"flame_core_{i}", [(-2.2, 0.0), (-2.2, 0.50), (-5.0, 0.34), (-8.5, 0.16), (-8.5, 0.0)], 24, col, [core], loc=(x, y, DECK_Z - 0.25)).visible_shadow = False
    # the jet along the trench: a lathe lying along -Y, climbing the ramp and leaving it
    jet = mat_flame("flame_jet", 0.0, 120.0, hot=(1.0, 0.52, 0.18), cool=(1.0, 0.28, 0.05), strength=4.0 * power, power=1.2, streak=0.92)
    j = e2f.lathe("flame_jet", [(0.0, 0.0), (0.0, 2.6), (10.0, 3.0), (40.0, 3.4), (80.0, 7.5), (120.0, 12.0), (120.0, 0.0)], 40, col, [jet])
    j.location = (0, -4.0, -4.3)
    j.rotation_euler = (0, math.radians(-3.0), math.radians(-90))
    j.visible_shadow = False
    for name, loc, pw, color, rad in (("fire_key", (0, 0, -3.0), 1.5e4, (1.0, 0.74, 0.46), 3.0), ("fire_trench", (0, -24, -1.0), 1.2e4, (1.0, 0.62, 0.30), 4.0),
                                     ("fire_far", (0, -110, 14.0), 7.0e5, (1.0, 0.60, 0.30), 10.0)):
        P.point(name, loc, pw * power, color, rad, col)
    # steam: rolling out of the trench toward the sea, climbing; a collar of it boiling round the table
    stops = [(0.0, (0.0, 0.0, 0.0)), (0.25, (0.25, 0.07, 0.015)), (0.55, (1.0, 0.42, 0.12)), (1.0, (1.0, 0.85, 0.6))]
    c1, r1, t1 = plume(rng, (0, -80, 3), (0, -1, 0.10), 310, 9, 58, 110, spread=0.55, rise=95, curl=0.35)
    c2, r2, t2 = plume(rng, (0, -72, 0), (0.0, -0.45, 1), 170, 9, 46, 40, spread=0.5)
    c3, r3, t3 = plume(rng, (-20, -84, 0), (-1, -0.5, 0.25), 150, 8, 34, 30, spread=0.5, rise=30)
    c4, r4, t4 = plume(rng, (20, -84, 0), (1, -0.5, 0.25), 150, 8, 34, 30, spread=0.5, rise=30)
    cc, rr = np.concatenate([c1, c2, c3, c4]), np.concatenate([r1, r2, r3, r4])
    cc[:, 2] = np.maximum(cc[:, 2], rr * 0.25)
    heat = np.clip(1.0 - np.concatenate([t1, t2 * 1.4, t3 * 1.6, t4 * 1.6]) * 1.5, 0.0, 1.0)
    steam = mat_billow("steam", (0.80, 0.80, 0.80), glow=1.9 * power, glow_stops=stops, src=(0, -78, 6), reach=85.0, soft=0.22, through=0.55, valley_w=0.55, heat_w=0.75, grain=0.035)
    kc, kr, kh = sprout(rng, cc, rr, heat, k=5)
    kc[:, 2] = np.maximum(kc[:, 2], kr * 0.3)
    billows("steam_cloud", cc, rr, col, steam, seed=3, heat=heat, others=(kc, kr))
    billows("steam_buds", kc, kr, col, steam, seed=4, heat=kh, subdiv=2, others=(cc, rr), lump=0.34)
    # the collar at the table and the spray of the deluge
    a = rng.uniform(0.17, 3.84, 26)        # round the land side; the sea side stays open, so the flame shows
    rad = rng.uniform(10, 22, 26)
    cc = np.stack([rad * np.cos(a), rad * np.sin(a) * 0.8 - 2, rng.uniform(0.5, 5.0, 26)], 1)
    collar = mat_billow("steam_collar", (0.82, 0.82, 0.82), glow=0.9 * power, glow_stops=stops, src=(0, -2, 1), reach=22.0, soft=0.45, through=0.6, valley_w=0.5, heat_w=0.6, grain=0.12, alpha=0.55)
    billows("steam_collar", cc, rng.uniform(2.5, 6.0, 26), col, collar, seed=5, heat=np.clip(1.2 - rad / 20, 0, 1))
    spray = mat_volume("spray", 0.010, (1.0, 0.98, 0.95), noise=0.07, detail=6.0, ball=True, cut=0.36)
    volume_box("spray", (48, 48, 28), (0, 2, 20), spray, col)


# ----------------------------------------------------------------------------- the fireball, seen from across the water


def cloud_deck(col, z=480.0, cover=0.5, size=16000.0, color=(0.34, 0.34, 0.37), glow_at=None, glow=0.0, reach=520.0, glow_color=(1.0, 0.40, 0.12)):
    """A layer of low broken cloud: a flat sheet with holes, so a fire can light it from below. With glow_at
    (x, y) that light is painted on: `glow` right above the fire, falling off over `reach` meters. (Real light
    from the fire lit the whole sheet almost evenly, and the frame went gray.)"""
    mat, nd, out = _bare("cloud_deck")
    co = e2f.object_coords(nd)
    n = nd.noise(1.0, 8.0, 0.62, P._map(nd, co, (0.0011, 0.0022, 1.0)))
    a = nd.ramp(n, [(1.0 - cover - 0.10, e2f.gray(0)), (1.0 - cover + 0.14, e2f.gray(1))])
    dif = nd.new("ShaderNodeBsdfDiffuse", inputs={"Color": e2f.rgba(*color)})
    trn = nd.new("ShaderNodeBsdfTranslucent", inputs={"Color": e2f.rgba(*color)})
    body = nd.new("ShaderNodeMixShader")
    body.inputs[0].default_value = 0.4
    nd.l.new(dif.outputs[0], body.inputs[1])
    nd.l.new(trn.outputs[0], body.inputs[2])
    surf = body.outputs[0]
    if glow_at is not None and glow:
        sep = P._sep(nd, co)
        d2 = nd.math("ADD", nd.math("POWER", nd.math("SUBTRACT", sep["X"], glow_at[0]), 2.0), nd.math("POWER", nd.math("SUBTRACT", sep["Y"], glow_at[1]), 2.0))
        fall = nd.math("POWER", nd.math("DIVIDE", 1.0, nd.math("ADD", 1.0, nd.math("DIVIDE", d2, reach * reach))), 1.5)
        lump = nd.noise(1.0, 6.0, 0.6, P._map(nd, co, (0.004, 0.006, 1.0)))
        em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*glow_color)})
        nd.l.new(nd.math("MULTIPLY", nd.math("MULTIPLY", fall, glow), nd.math("ADD", 0.25, nd.math("MULTIPLY", lump, 1.3))), em.inputs["Strength"])
        add = nd.new("ShaderNodeAddShader")
        nd.l.new(surf, add.inputs[0])
        nd.l.new(em.outputs[0], add.inputs[1])
        surf = add.outputs[0]
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(a, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(surf, mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    g = Geo()
    h = size / 2
    g.quad((-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z))
    o = g.finish("cloud_deck", col, [mat], recalc=False, shadow=False)
    return o


def far_shore(col, cam_xy, toward=(0.0, 0.0), M=None):
    """Where the witnesses stood: a dark bank at the water's edge with a wooden jetty reaching out toward the pad.
    Built round the camera position `cam_xy`; everything is a silhouette against the fire."""
    cx, cy = cam_xy
    d = Vector((toward[0] - cx, toward[1] - cy, 0)).normalized()
    s = Vector((-d.y, d.x, 0))
    dark = e2f.mat_plain("shore_dark", (0.020, 0.020, 0.018), rough=0.9)
    wood = e2f.mat_plain("jetty_wood", (0.045, 0.035, 0.026), rough=0.8)
    rng = np.random.default_rng(4)

    def W(f, l, z=0.0):     # forward of the camera, left of it
        p = Vector((cx, cy, 0)) + d * f + s * l
        return Vector((p.x, p.y, z))

    g = Geo()   # 0 bank, 1 wood
    # the bank: a low mound under and in front of the camera, falling into the water
    n = 40
    pts_top, pts_low = [], []
    for i in range(n + 1):
        l = -90 + 180 * i / n
        edge = 14 + 5 * math.sin(l * 0.07) + 3 * math.sin(l * 0.23 + 1.0)
        pts_top.append(W(edge - 9, l, 0.9 + 0.5 * math.sin(l * 0.11)))
        pts_low.append(W(edge, l, -1.6))
    for i in range(n):
        g.quad(pts_top[i], pts_top[i + 1], pts_low[i + 1], pts_low[i], 0)
        g.quad(W(-40, -90 + 180 * i / n, 1.2), W(-40, -90 + 180 * (i + 1) / n, 1.2), pts_top[i + 1], pts_top[i], 0)
    # rocks at the water's edge
    for k in range(60):
        l = rng.uniform(-70, 70)
        f = 13 + rng.uniform(-3, 6) + 5 * math.sin(l * 0.07)
        g.ball(W(f, l, -0.9 + rng.uniform(0, 0.5)), rng.uniform(0.5, 1.6), 0, 6)
    # the jetty: deck planks on pairs of piles, a few taller mooring posts, a rail on one side
    j0, j1, off = 8.0, 74.0, -11.0
    for f in np.arange(j0, j1, 4.0):
        for sl in (-1.3, 1.3):
            g.tube(W(f, off + sl, -1.6), W(f, off + sl, 0.95 + (0.9 if (int(f) % 12 == 0 and sl > 0) else 0.0)), 0.16, 1, 8)
        g.beam(W(f, off - 1.5, 0.75), W(f, off + 1.5, 0.75), 0.16, 1, h=0.2)
    g.beam(W(j0, off, 0.92), W(j1, off, 0.92), 2.6, 1, h=0.1)
    g.rail([W(j0 + 4, off - 1.25, 0.95), W(j1 - 0.5, off - 1.25, 0.95)], 1, h=1.0, post=4.0, w=0.07)
    g.beam(W(j1 - 1.5, off - 1.3, 0.95), W(j1 - 1.5, off - 1.3, 4.2), 0.12, 1)      # a pole at the end with a dead lamp
    g.box(W(j1 - 1.5, off - 1.0, 4.2), (0.5, 0.5, 0.3), 1)
    o = g.finish("far_shore", col, [dark, wood], smooth=True)
    # reeds along the bank: thin dark blades
    nb = 2600
    l = rng.uniform(-80, 80, nb)
    f = 6 + rng.uniform(-6, 5, nb) + 5 * np.sin(l * 0.07)
    base = np.stack([cx + d.x * f + s.x * l, cy + d.y * f + s.y * l, np.full(nb, 0.7)], 1)
    hgt = rng.uniform(0.6, 2.0, nb)
    lean = rng.normal(0, 0.25, (nb, 2))
    tip = base + np.stack([lean[:, 0] * hgt, lean[:, 1] * hgt, hgt], 1)
    w = np.stack([s.x * np.ones(nb), s.y * np.ones(nb), np.zeros(nb)], 1) * 0.035
    verts = np.stack([base - w, base + w, tip], 1).reshape(-1, 3)
    me = bpy.data.meshes.new("reeds")
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(nb * 3)
    me.loops.foreach_set("vertex_index", np.arange(nb * 3, dtype=np.int32))
    me.polygons.add(nb)
    me.polygons.foreach_set("loop_start", np.arange(0, nb * 3, 3, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(nb, 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.materials.append(dark)
    e2f.link(bpy.data.objects.new("reeds", me), col)
    return o


FIRE_STOPS = [(0.0, (0.0, 0.0, 0.0)), (0.12, (0.05, 0.006, 0.0)), (0.30, (1.2, 0.20, 0.02)), (0.50, (4.5, 1.4, 0.18)), (0.72, (11.0, 5.5, 1.4)), (1.0, (24.0, 19.0, 11.0))]


def fireball(pad, power=1.0, center=(0.0, 0.0, 0.0)):
    """The explosion as people saw it from across the water: no detail of the rocket, only light. A layered ball
    of fire with a white-hot core, darker smoke rolling over its top, burning scraps arcing away, and its light on
    the haze, the low cloud and the water."""
    col = pad["col"]
    rng = np.random.default_rng(3)
    cx, cy, cz = center
    # layers, inside out: core, body, cap of smoke
    n1, n2, n3 = 26, 70, 60
    d1 = rng.normal(0, 1, (n1, 3)) * (26, 26, 30) + (cx, cy, cz + 62)
    d2 = rng.normal(0, 1, (n2, 3)) * (62, 62, 58) + (cx, cy, cz + 105)
    a = rng.uniform(0, 2 * np.pi, n3)
    rr = rng.uniform(40, 150, n3)
    d3 = np.stack([cx + rr * np.cos(a), cy + rr * np.sin(a), cz + 185 + rng.normal(0, 38, n3) - rr * 0.35], 1)
    # a skirt racing out along the ground
    n4 = 46
    a4 = rng.uniform(0, 2 * np.pi, n4)
    r4 = rng.uniform(60, 230, n4)
    d4 = np.stack([cx + r4 * np.cos(a4), cy + r4 * np.sin(a4), cz + rng.uniform(4, 30, n4)], 1)
    cc = np.concatenate([d1, d2, d3, d4])
    cc[:, 2] = np.maximum(cc[:, 2], 6.0)
    rad = np.concatenate([rng.uniform(26, 44, n1), rng.uniform(30, 58, n2), rng.uniform(30, 62, n3), rng.uniform(14, 34, n4)])
    dist = np.linalg.norm((cc - (cx, cy, cz + 80)) / (150, 150, 170), axis=1)
    heat = np.concatenate([np.full(n1, 1.0), np.clip(0.95 - dist[n1:n1 + n2] * 0.55, 0.25, 0.9), np.clip(0.42 - (d3[:, 2] - 150) / 500, 0.05, 0.45), np.clip(0.75 - r4 / 420, 0.2, 0.7)])
    fire = mat_billow("fire", (0.02, 0.018, 0.016), glow=1.0 * power, glow_stops=FIRE_STOPS, soft=0.22, through=0.2, valley_w=0.62, heat_w=1.0, grain=0.02)
    billows("fireball", cc, rad, col, fire, seed=9, lump=0.34, heat=heat)
    # the white-hot heart showing through, and a halo in the air round it
    glow_ball("fire_heart", (cx, cy, cz + 46), 64, mat_glow("fire_hot", (1.0, 0.88, 0.64), 40.0 * power, 1.6), col, 1.0)
    glow_ball("fire_halo_a", (cx, cy, cz + 110), 330, mat_glow("fire_halo_a", (1.0, 0.36, 0.08), 0.14 * power, 3.2), col, 1.0)
    glow_ball("fire_halo_b", (cx, cy, cz + 100), 620, mat_glow("fire_halo_b", (1.0, 0.30, 0.07), 0.022 * power, 3.0), col, 0.8)
    # burning scraps thrown out on arcs, each with a bright head
    spark, _ = e2f.mat_emission("spark", (1.0, 0.42, 0.10), 3.0 * power)
    g = Geo()
    for k in range(7):
        az = rng.uniform(0, 2 * np.pi)
        el = rng.uniform(0.35, 1.3)
        v = rng.uniform(70, 120)
        vx, vy, vz = v * math.cos(el) * math.cos(az), v * math.cos(el) * math.sin(az), v * math.sin(el)
        t1 = rng.uniform(2.2, 5.5)
        t0 = max(0.6, t1 - rng.uniform(0.5, 1.4))
        pts = []
        for i in range(7):
            t = t0 + (t1 - t0) * i / 6
            pts.append((cx + vx * t, cy + vy * t, max(2.0, cz + 60 + vz * t - 4.9 * t * t)))
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            g.tube(p, q, 0.25 + 0.14 * i, 0, 5, caps=False)
        g.ball(pts[-1], 1.5, 0, 6)
    g.finish("fire_scraps", col, [spark], recalc=False, shadow=False)
    P.point("blast", (cx, cy, cz + 150), 5.0e6 * power, (1.0, 0.56, 0.24), 70.0, col)
    P.point("blast_low", (cx, cy, cz + 40), 1.4e6 * power, (1.0, 0.62, 0.30), 40.0, col)


# ----------------------------------------------------------------------------- the morning after


def after_smoke(pad):
    """A thin column of smoke still rising from the table and leaning with the wind, and two wisps from the
    wreckage."""
    col = pad["col"]
    smoke_plume("smoke_column", (2, -4, 3), 560.0, 3.5, 44.0, col, mat_smoke("smoke"), drift=(120.0, -60.0), seed=3)
    wisp = mat_smoke("smoke_wisp", (0.07, 0.066, 0.062), alpha=0.6, tear=0.12, thin=0.6)
    smoke_plume("smoke_wisp_a", (46, 6, 0.5), 150.0, 1.4, 13.0, col, wisp, drift=(40.0, -18.0), seed=5, rings=70, segs=20, shells=2)
    smoke_plume("smoke_wisp_b", (-52, 40, 0.5), 130.0, 1.2, 11.0, col, wisp, drift=(34.0, -20.0), seed=8, rings=70, segs=20, shells=2)


# ----------------------------------------------------------------------------- rebuild: cranes, the low transporter, new steel


def boom(name, a, b, w, col, mat, bays=14):
    """A lattice crane boom from a to b: four chords, laced, tapered at both ends."""
    a, b = Vector(a), Vector(b)
    z = (b - a).normalized()
    x = z.cross(Vector((0, 0, 1))).normalized() * (w / 2)
    y = z.cross(x).normalized() * (w / 2)
    corners = [x + y, x - y, -x - y, -x + y]

    def sc(t):      # section scale along the boom: slim foot, full middle, slim tip
        return 0.35 + 0.65 * min(1.0, t / 0.12, (1 - t) / 0.18 + 0.15)

    g = Geo()
    for k in range(bays):
        t0, t1 = k / bays, (k + 1) / bays
        p0, p1 = a + (b - a) * t0, a + (b - a) * t1
        for i in range(4):
            c0, c1 = corners[i], corners[(i + 1) % 4]
            g.beam(p0 + c0 * sc(t0), p1 + c0 * sc(t1), 0.30, 0)
            g.beam(p0 + c0 * sc(t0), p1 + c1 * sc(t1), 0.14, 0)
            g.beam(p1 + c0 * sc(t1), p1 + c1 * sc(t1), 0.14, 0)
    return g.finish(name, col, [mat])


def crawler_crane(col, M, base, yaw, tip, hook, name="crane", paint=None, mast_h=40.0, load_lines=2):
    """A big crawler crane: two tracks, a house that turns on them, a counterweight, a mast and a long lattice boom
    to `tip`, hoist lines down to `hook`. base is on the ground; yaw turns the house toward the load."""
    paint = paint or M["yellow"]
    base, tip, hook = Vector(base), Vector(tip), Vector(hook)
    c, s = math.cos(yaw), math.sin(yaw)
    fwd, left = Vector((c, s, 0)), Vector((-s, c, 0))

    def at(f, l, z):
        return base + fwd * f + left * l + Vector((0, 0, z))

    g = Geo()    # 0 paint, 1 track rubber/steel, 2 steel, 3 glass, 4 counterweight, 5 chrome
    for sl in (-4.6, 4.6):          # tracks: a long shoe with rounded ends, rollers, track pads
        g.beam(at(-5.8, sl, 1.0), at(5.8, sl, 1.0), 1.5, 1, h=1.5)
        for f in (-5.8, 5.8):
            g.tube(at(f, sl - 0.75, 1.0), at(f, sl + 0.75, 1.0), 0.95, 1, 16)
        for f in np.arange(-6.2, 6.3, 0.62):
            g.beam(at(f, sl - 0.85, 1.9), at(f, sl + 0.85, 1.9), 0.42, 2, h=0.12)
            g.beam(at(f, sl - 0.85, 0.08), at(f, sl + 0.85, 0.08), 0.42, 2, h=0.12)
        for f in np.arange(-4.5, 4.6, 1.5):
            g.tube(at(f, sl - 0.8, 0.55), at(f, sl + 0.8, 0.55), 0.32, 2, 10)
        g.beam(at(-5.0, sl, 1.05), at(5.0, sl, 1.05), 1.7, 0, h=0.55)
    g.beam(at(0, -4.6, 1.3), at(0, 4.6, 1.3), 3.4, 0, h=1.2)      # car body
    g.tube(at(0, 0, 1.9), at(0, 0, 2.5), 2.3, 2, 28)               # slewing ring
    g.box(at(-2.5, 0, 4.3), (12.5, 6.4, 3.4), 0, yaw)               # the house
    g.box(at(-2.5, 0, 6.15), (12.0, 5.9, 0.3), 2, yaw)
    for f in (-6.5, -4.5, -2.5):                                     # louvers
        for sl in (-3.22, 3.22):
            g.box(at(f, sl, 4.6), (1.5, 0.06, 1.6), 2, yaw)
    g.box(at(4.6, 3.6, 4.3), (3.0, 2.0, 2.8), 0, yaw)                # cab
    g.box(at(5.4, 3.6, 4.7), (1.5, 2.04, 1.5), 3, yaw)
    g.box(at(6.12, 3.6, 4.6), (0.06, 1.7, 1.8), 3, yaw)
    for k in range(5):                                               # counterweight slabs
        g.box(at(-10.2, 0, 2.9 + k * 0.95), (3.2, 8.4, 0.85), 4, yaw)
    foot = at(3.0, 0, 3.2)
    top = at(-8.5, 0, mast_h)
    mfoot = at(1.0, 0, 3.2)
    for sl in (-1.6, 1.6):                                           # hoist drums
        g.tube(at(-0.5, sl - 0.9, 5.0), at(-0.5, sl + 0.9, 5.0), 0.8, 2, 14)
    g.finish(name + "_body", col, [paint, M["rubber"], M["steel"], e2f.mat_plain(name + "_glass", (0.03, 0.05, 0.06), rough=0.05), M["soot"], M["chrome"]], smooth=True)
    boom(name + "_boom", foot, tip, 3.4, col, paint, bays=max(10, int((tip - foot).length / 5.5)))
    boom(name + "_mast", mfoot, top, 2.4, col, paint, bays=9)
    lg = Geo()
    for sl in (-0.9, 0.9):
        lg.beam(top + left * sl, tip + left * sl * 0.5, 0.11, 0)                       # pendants
        lg.beam(top + left * sl, at(-9.5, sl * 2.0, 7.6), 0.11, 0)                     # backstays to the counterweight
    for k in range(load_lines):
        o = left * (0.35 * (k - (load_lines - 1) / 2))
        lg.beam(tip + o, hook + o + Vector((0, 0, 2.6)), 0.09, 0)
    lg.beam(at(-0.5, 0, 5.6), top, 0.07, 0)
    lg.box(hook + Vector((0, 0, 1.9)), (1.4, 0.9, 1.9), 1, yaw)                         # hook block
    lg.tube(hook + Vector((0, 0, 1.0)), hook, 0.16, 0, 8)
    lg.ring((hook.x, hook.y), 0.25, 0.5, hook.z - 0.55, hook.z - 0.3, 0, 12)
    lg.finish(name + "_lines", col, [M["soot"], paint])
    return {"tip": tip, "hook": hook}


def transporter(col, M, x0, x1, y=0.0, bed_z=1.75, name="transporter"):
    """The low wheeled transporter: a long flat bed on many small wheels, a power pack at one end, and saddle
    cradles for the rocket."""
    g = Geo()   # 0 paint, 1 rubber, 2 steel, 3 yellow
    L = x1 - x0
    g.box(((x0 + x1) / 2, y, bed_z), (L, 6.4, 0.9), 0)
    g.box(((x0 + x1) / 2, y, bed_z + 0.5), (L, 3.0, 0.12), 2)
    for x in np.arange(x0 + 1.4, x1 - 1.0, 2.4):
        g.beam((x, y - 3.4, 1.05), (x, y + 3.4, 1.05), 0.3, 2)
        for sy in (-3.3, -2.2, 2.2, 3.3):
            g.tube((x, y + sy - 0.38, 0.62), (x, y + sy + 0.38, 0.62), 0.6, 1, 14)
            g.tube((x, y + sy - 0.40, 0.62), (x, y + sy + 0.40, 0.62), 0.22, 2, 8)
    g.box((x1 + 2.2, y, bed_z + 0.5), (4.0, 5.0, 2.2), 3)           # power pack
    g.box((x1 + 2.2, y, bed_z + 1.75), (3.6, 4.6, 0.3), 2)
    g.box((x0 - 1.0, y + 2.0, bed_z + 0.7), (1.6, 1.6, 2.0), 0)      # driver's cab
    return g.finish(name, col, [M["erector"], M["rubber"], M["steel"], M["yellow"]], smooth=True)


def cradle(g, x, y, z0, axis_z, mat=0, width=1.4, radius=None):
    """A saddle for a stage lying along X: two uprights and a curved bed under the body, on a base frame."""
    r = (radius or R) + 0.12
    pts = [Vector((x, y + r * math.sin(math.radians(a)), axis_z - r * math.cos(math.radians(a)))) for a in range(-62, 63, 12)]
    for a, b in zip(pts, pts[1:]):
        g.beam(a, b, width, mat, h=0.35)
    g.beam((x, y - r - 0.3, z0 + 0.25), (x, y + r + 0.3, z0 + 0.25), width + 0.4, mat, h=0.5)
    for s in (-1, 1):
        g.beam((x, y + s * (r + 0.1), z0 + 0.3), pts[0 if s < 0 else -1], width * 0.7, mat, h=0.5)
        g.beam((x, y + s * (r * 0.45), z0 + 0.3), pts[3 if s < 0 else -4], 0.3, mat)


def rebuild(pad):
    """The new way to work: no transporter-erector. A crawler crane stands the rocket up off a low wheeled
    transporter; a second crane lifts new steel onto the lightning tower going up again."""
    col, M = pad["col"], pad["M"]
    new_steel = P.mat_steel("new_steel", (0.36, 0.13, 0.07), rough=0.6, metallic=0.2, rust=0.0)
    galv = P.mat_steel("new_galv", (0.45, 0.47, 0.49), rough=0.45, metallic=0.6, rust=0.0)
    tilt = math.radians(42)
    piv = Vector((16.0, 0.0, 5.2))
    rk = P.build_rocket(col, M, fairing=False)
    rk.location = piv
    rk.rotation_euler = (0, tilt, 0)
    axis = Vector((math.sin(tilt), 0, math.cos(tilt)))
    up = Vector((-math.cos(tilt), 0, math.sin(tilt)))
    hook = piv + axis * 70.0 + up * 6.2
    # tail cradle: a pivot frame the base of the rocket turns in
    g = Geo()   # 0 yellow, 1 steel, 2 rubber
    for sy in (-4.4, 4.4):
        g.beam((10.5, sy, 0.5), (22.0, sy, 0.5), 0.9, 0, h=0.9)
        g.beam((12.0, sy, 0.6), (16.0, sy * 0.92, 5.0), 0.7, 0)
        g.beam((20.5, sy, 0.6), (16.0, sy * 0.92, 5.0), 0.7, 0)
    g.tube((16.0, -4.6, 5.0), (16.0, 4.6, 5.0), 0.45, 1, 14)
    g.beam((10.5, -4.4, 0.5), (10.5, 4.4, 0.5), 0.8, 0)
    g.beam((22.0, -4.4, 0.5), (22.0, 4.4, 0.5), 0.8, 0)
    # a spreader beam and slings round the top of the first stage
    sp = hook + Vector((0, 0, -3.0))
    g.beam(sp + Vector((0, -4.4, 0)), sp + Vector((0, 4.4, 0)), 0.5, 0, h=0.7)
    for sy in (-1, 1):
        g.beam(hook, sp + Vector((0, sy * 4.0, 0.2)), 0.10, 1)
        grab = piv + axis * 66.0 + Vector((0, sy * (R + 0.1), 0))
        g.beam(sp + Vector((0, sy * 4.2, -0.2)), grab, 0.12, 1)
    # cradles left empty on the transporter
    for x in (40, 58, 76):
        cradle(g, x, 0, 2.2, 2.2 + R + 0.6, 0)
    g.finish("lift_gear", col, [M["yellow"], M["steel"], M["rubber"]], smooth=False)
    P.vlathe("lift_band", [(65.4, R + 0.02), (65.4, R + 0.14), (66.6, R + 0.14), (66.6, R + 0.02)], 64, col, [M["yellow"]], parent=rk)
    transporter(col, M, 30.0, 88.0)
    crawler_crane(col, M, (64.0, 48.0, 0.0), math.atan2(hook.y - 48.0, hook.x - 64.0), (hook.x, hook.y + 1.2, hook.z + 40.0), hook, "crane_a")
    # new steel: the lightning tower half built in fresh primer, a section on the hook, more waiting on the ground
    LX, LY, LH = P.LIGHTNING

    def tri(z):
        s = 5.5 * (1 - z / LH) + 1.0
        return [Vector((LX + s * math.cos(a), LY + s * math.sin(a), z)) for a in (math.radians(90), math.radians(210), math.radians(330))]

    P.lattice("new_lightning", tri, 0.0, 75.0, 7.5, 0.42, col, new_steel)
    hook2 = Vector((LX, LY, 75.0 + 22.5 + 10.0))
    sec = P.lattice("new_section_lifted", lambda z: [Vector((LX + (5.5 * (1 - (75 + z) / LH) + 1.0) * math.cos(a), LY + (5.5 * (1 - (75 + z) / LH) + 1.0) * math.sin(a), z)) for a in (math.radians(90), math.radians(210), math.radians(330))],
                    0.0, 22.5, 7.5, 0.42, col, galv)
    sec.location = (0, 0, 75.0 + 9.0)
    sec.rotation_euler = (0, 0, math.radians(14))
    sl = Geo()
    for a in (90, 210, 330):
        s = 5.5 * (1 - 97.5 / LH) + 1.0
        sl.beam(hook2, (LX + s * math.cos(math.radians(a + 14)), LY + s * math.sin(math.radians(a + 14)), 75.0 + 9.0 + 22.5), 0.09, 0)
    sl.finish("section_slings", col, [M["soot"]])
    crawler_crane(col, M, (LX - 38.0, LY + 44.0, 0.0), math.atan2(-44.0, 38.0), (hook2.x - 0.8, hook2.y + 0.8, hook2.z + 30.0), hook2, "crane_b", mast_h=46.0)
    for i in range(3):
        sec = P.lattice(f"tower_section_{i}", lambda z: [Vector((sx * 2.6, sy * 2.6, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.0, 12.0, 4.0, 0.45, col, galv if i else new_steel)
        sec.rotation_euler = (0, math.pi / 2, math.radians(8 * i))
        sec.location = (-96 + i * 2.0, 96 + i * 9.0, 3.0)
    # site clutter: timber mats under the cranes, a stack of steel, a site cabin, barriers
    g = Geo()   # 0 timber, 1 steel, 2 cabin, 3 barrier
    for (bx, by) in ((64.0, 48.0), (LX - 38.0, LY + 44.0)):
        g.box((bx, by, 0.12), (22, 16, 0.24), 0)
    for k in range(6):
        g.beam((-84, 74 + k * 0.9, 0.5 + (k % 2) * 0.5), (-62, 74 + k * 0.9, 0.5 + (k % 2) * 0.5), 0.6, 1, h=0.5)
    g.box((92, 96, 1.5), (9, 3, 3.0), 2)
    g.box((92, 100.5, 1.5), (9, 3, 3.0), 2)
    for k in range(10):
        g.box((30 + k * 3.2, 30, 0.5), (2.6, 0.6, 1.0), 3)
    g.finish("site_clutter", col, [e2f.mat_plain("timber", (0.20, 0.14, 0.08), rough=0.85), new_steel, e2f.mat_plain("cabin", (0.40, 0.42, 0.42), rough=0.5),
                                   e2f.mat_plain("barrier", (0.55, 0.20, 0.03), rough=0.6)])
    return rk


# ----------------------------------------------------------------------------- inside the hangar


def truss(g, x, y0, y1, z, depth=4.0, mat=0, n=12):
    """A roof truss across the hall at station x."""
    g.beam((x, y0, z), (x, y1, z), 0.45, mat, h=0.45)
    g.beam((x, y0, z - depth), (x, y1, z - depth), 0.45, mat, h=0.45)
    for k in range(n + 1):
        y = y0 + (y1 - y0) * k / n
        g.beam((x, y, z - depth), (x, y, z), 0.25, mat)
        if k < n:
            yb = y0 + (y1 - y0) * (k + 1) / n
            g.beam((x, y, z - depth if k % 2 == 0 else z), (x, yb, z if k % 2 == 0 else z - depth), 0.2, mat)


def hangar_inside(pad, roof_from=100.0, lights=1.0, lid_frames=None):
    """The integration hall with its roof cut away as far as `roof_from` meters from the door: the flown booster
    (sooty) and three upper stages on cradles, work platforms, tool carts, a bridge crane, floor markings, warm
    light. Roof trusses and their sheeting stay over the far end, so the cut edge shows how the hall is built.
    lid_frames: frames on which the cut-away roof and wall are put back (objects `hangar_lid_*`, keyed on
    hide_render), for views from the floor; on all other frames the hall is open."""
    col, M = pad["col"], pad["M"]
    HX = P.HANGAR_X
    sooty = P.mat_hull("hull_flown", (0.60, 0.59, 0.56), soot=0.75)
    sooty_dark = P.mat_hull("hull_flown_dark", (0.03, 0.03, 0.032), rough=0.6, soot=0.5)
    floor = e2f.mat_concrete("hall_floor", scale=0.12)
    steel = P.mat_steel("hall_steel", (0.33, 0.36, 0.40), rough=0.5, metallic=0.3, rust=0.0)
    liner = P.mat_siding("hall_liner", (0.50, 0.51, 0.50), rib=5.0)
    e2f.box("hall_floor", (128.6, 76.6, 0.1), (HX + 65, 0, 0.36), col, floor, bevel=0)
    for name, size, loc in (("liner_n", (128.8, 0.15, 30), (HX + 65, 38.4, 16)), ("liner_s", (128.8, 0.15, 6.5), (HX + 65, -38.4, 4.25)), ("liner_e", (0.15, 76.8, 30), (HX + 129.4, 0, 16))):
        e2f.box(name, size, loc, col, liner, bevel=0)
    FZ = 0.41
    g = Geo()   # 0 steel, 1 yellow, 2 line yellow, 3 grating, 4 red, 5 blue, 6 orange, 7 crate, 8 white, 9 rubber, 10 roof
    # columns along the walls, crane rails on them, the bridge crane across the hall
    for x in np.arange(HX + 5, HX + 130, 12.5):
        for sy in (-37.6, 37.6):
            g.beam((x, sy, FZ), (x, sy, 33.6 if (sy > 0 or x > HX + roof_from - 14) else 7.9), 0.7, 0, h=0.9)
            if sy > 0:
                g.beam((x, sy * 0.985, 26.4), (x, sy * 0.94, 27.4), 0.6, 0)
    g.beam((HX + 2, 35.6, 27.8), (HX + 128, 35.6, 27.8), 0.5, 0, h=0.9)
    g.beam((HX + roof_from - 14, -35.6, 27.8), (HX + 128, -35.6, 27.8), 0.5, 0, h=0.9)
    bx = HX + roof_from - 6.0
    for dx in (-1.6, 1.6):
        g.beam((bx + dx, -36.2, 29.0), (bx + dx, 36.2, 29.0), 0.9, 1, h=1.8)
    for sy in (-35.6, 35.6):
        g.box((bx, sy, 28.6), (5.4, 1.4, 1.0), 1)
    g.box((bx, -12.0, 30.2), (3.6, 3.0, 1.2), 0)       # trolley, lines, hook block
    for dy in (-0.4, 0.4):
        g.beam((bx, -12.0 + dy, 29.6), (bx, -12.0 + dy, 19.0), 0.07, 9)
    g.box((bx, -12.0, 18.4), (1.0, 0.7, 1.3), 1)
    # roof trusses: bare ones at the cut, sheeted ones over the far end
    for x in np.arange(HX + roof_from - 12.5, HX + 130, 12.5):
        truss(g, x, -38.0, 38.0, 34.0, 4.2, 0)
    for sy in (-38.0, -19.0, 0.0, 19.0, 38.0):
        g.beam((HX + roof_from - 12.5, sy, 34.0), (HX + 129.5, sy, 34.0), 0.3, 0)
    g.box((HX + (roof_from + 130) / 2, 0, 34.5), (130 - roof_from + 2.5, 80.5, 0.7), 10)
    # floor markings: a center aisle, bays for each stage, hatched keep-clear zones at the door
    for sy in (-3.2, 3.2):
        g.box((HX + 62, sy, FZ + 0.01), (118, 0.22, 0.012), 2)
    for (x0, x1, y0, y1) in ((HX + 26, HX + 94, -23.5, -8.5), (HX + 28, HX + 52, 10.0, 24.0), (HX + 58, HX + 82, 10.0, 24.0), (HX + 88, HX + 112, 10.0, 24.0)):
        for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            g.beam((a[0], a[1], FZ + 0.012), (b[0], b[1], FZ + 0.012), 0.2, 2, h=0.012)
    for k in range(14):
        g.box((HX + 7.0, -9.0 + k * 1.4, FZ + 0.012), (9.0, 0.3, 0.012), 2, math.radians(35))
    # the flown booster on wheeled cradles, with a work stand alongside
    BY, BZ = -16.0, FZ + 1.9 + R + 0.5
    b = e2f.empty("flown_booster", (HX + 31, BY, BZ), col)
    b.rotation_euler = (0, math.pi / 2, 0)
    P.vlathe("flown_stage1", [(0.0, 0.0), (0.0, R + 0.25), (1.2, R + 0.25), (2.2, R), (7.0, R), (52.0, R), (57.6, R), (57.6, 0.0)],
             96, col, [sooty, sooty_dark], [1, 1, 1, 1, 0, 1, 1, 1], parent=b)
    for i, (x, y) in enumerate(P.ENGINES):
        P.vlathe(f"flown_bell_{i}", P.BELL, 48, col, [M["bell"]], loc=(x, y, -0.25), parent=b)
    P.vlathe("flown_heat_shield", [(0.0, 0.0), (0.0, R + 0.2), (0.25, R + 0.2), (0.25, 0.0)], 96, col, [sooty_dark], loc=(0, 0, 0.05), parent=b)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        fin = e2f.prism(f"flown_fin_{k}", [(0.0, 0.0), (2.6, -0.6), (2.6, 2.2), (0.0, 3.6)], -0.12, 0.12, col, sooty_dark, bevel=0.03)
        fin.parent = b
        fin.location = ((R - 0.05) * math.cos(a), (R - 0.05) * math.sin(a), 52.4)
        fin.rotation_euler = (0, 0, a - math.pi / 2)
    for x in (HX + 38, HX + 58, HX + 80):
        cradle(g, x, BY, FZ + 1.3, BZ, 1, 1.8)
        g.box((x, BY, FZ + 0.95), (3.4, 9.0, 0.7), 0)
        for dx in (-1.2, 1.2):
            for dy in (-4.0, 4.0):
                g.tube((x + dx, BY + dy - 0.25, FZ + 0.4), (x + dx, BY + dy + 0.25, FZ + 0.4), 0.4, 9, 12)
    # work stands: a platform at tank height with stairs and rails, on both sides of the booster's tail
    for (x, y, s) in ((HX + 40, BY - 6.2, -1), (HX + 62, BY - 6.2, -1), (HX + 36, BY + 6.2, 1)):
        h = 5.4
        g.box((x, y, FZ + h), (9.0, 2.4, 0.12), 3)
        for dx in (-4.3, 4.3):
            for dy in (-1.05, 1.05):
                g.beam((x + dx, y + dy, FZ), (x + dx, y + dy, FZ + h), 0.14, 1)
        g.beam((x - 4.3, y + s * 1.05, FZ + 0.1), (x + 4.3, y + s * 1.05, FZ + h), 0.07, 1)
        g.rail([(x - 4.4, y - s * 1.15, FZ + h), (x + 4.4, y - s * 1.15, FZ + h)], 1, post=2.2, w=0.05)
        g.rail([(x - 4.4, y + s * 1.15, FZ + h), (x + 4.4, y + s * 1.15, FZ + h)], 1, post=2.2, w=0.05)
        g.stair((x + 10.4, y, FZ), (x + 4.5, y, FZ + h), (0, 1, 0), 1.2, 1)
    # three upper stages on cradles, each with its own engine
    UY = 17.0
    UZ = FZ + 1.5 + R + 0.5
    for i in range(3):
        ux = HX + 32 + i * 30
        u = e2f.empty(f"upper_{i}", (ux, UY, UZ), col)
        u.rotation_euler = (0, math.pi / 2, 0)
        P.vlathe(f"upper_body_{i}", [(0.0, 0.0), (0.0, R - 0.6), (0.6, R), (16.0, R), (16.4, R - 0.4), (16.4, 0.0)], 96, col, [M["white"], M["dark"]], [1, 1, 0, 1, 1, 1], parent=u)
        P.vlathe(f"upper_bell_{i}", [(0.3, 0.0), (0.3, 0.5), (-0.6, 0.7), (-2.2, 1.5), (-3.4, 1.8), (-3.4, 1.72), (-2.2, 1.42), (-0.6, 0.62), (0.1, 0.0)], 48, col, [M["bell"]], parent=u)
        for dx in (3.5, 12.5):
            cradle(g, ux + dx, UY, FZ + 0.9, UZ, 1, 1.5)
            g.box((ux + dx, UY, FZ + 0.6), (3.0, 8.6, 0.55), 0)
        g.box((ux + 8, UY + 6.0, FZ + 1.6), (5.0, 1.6, 0.1), 3)            # a low step platform
        g.stair((ux + 12.5, UY + 6.0, FZ), (ux + 10.5, UY + 6.0, FZ + 1.6), (0, 1, 0), 1.2, 1, rail=False)
    # tool carts, drums, crates and parts racks along the walls and by the work
    rnd = random.Random(12)
    for (x, y) in ((HX + 46, BY + 7.5), (HX + 55, BY - 9.5), (HX + 70, BY + 8.0), (HX + 30, 8.0), (HX + 66, 8.5), (HX + 96, 9.0), (HX + 84, BY - 9.0)):
        yaw = rnd.uniform(-0.3, 0.3)
        g.box((x, y, FZ + 0.75), (1.5, 0.75, 1.0), 4, yaw)
        g.box((x, y, FZ + 1.28), (1.56, 0.8, 0.06), 0, yaw)
        for dx in (-0.6, 0.6):
            g.tube((x + dx, y - 0.3, FZ + 0.12), (x + dx, y + 0.3, FZ + 0.12), 0.12, 9, 8)
    for (x, y, n, m) in ((HX + 100, -30, 5, 5), (HX + 108, -30, 4, 6), (HX + 20, 33, 4, 5), (HX + 116, 30, 5, 6), (HX + 60, -33.5, 3, 6)):
        for k in range(n):
            px, py = x + (k % 3) * 1.0, y + (k // 3) * 1.0
            g.tube((px, py, FZ), (px, py, FZ + 1.25), 0.42, m, 14)
    for (x, y, sx, sy, sz) in ((HX + 112, -22, 3.0, 2.2, 2.0), (HX + 116, -24, 2.2, 2.2, 1.4), (HX + 113, -22.4, 1.8, 1.6, 1.2), (HX + 90, 31, 4.0, 2.4, 2.4), (HX + 95, 32, 2.0, 2.0, 1.2),
                              (HX + 12, -31, 3.2, 2.4, 2.2), (HX + 15, -27.5, 2.0, 2.0, 1.5), (HX + 122, 4, 3.0, 3.0, 2.6)):
        z0 = FZ + (2.0 if (x, y) == (HX + 113, -22.4) else 0.0)
        g.box((x, y, z0 + sz / 2), (sx, sy, sz), 7, rnd.uniform(-0.2, 0.2))
    for x in np.arange(HX + 30, HX + 96, 11.0):       # parts racks along the south wall
        for z in (0.5, 2.0, 3.5):
            g.box((x, -36.3, FZ + z), (8.0, 1.4, 0.1), 0)
            for k in range(3):
                if rnd.random() < 0.8:
                    w = rnd.uniform(1.0, 2.2)
                    g.box((x - 2.8 + k * 2.7, -36.3, FZ + z + 0.45), (w, 1.1, 0.8), rnd.choice((7, 7, 5, 8)))
        for dx in (-4.0, 4.0):
            g.beam((x + dx, -36.3, FZ), (x + dx, -36.3, FZ + 4.6), 0.12, 0)
    # an office and control room built into the far end, with lit windows
    g.box((HX + 124.5, -20, FZ + 4.0), (9.0, 30.0, 8.0), 8)
    g.finish("hall_fittings", col, [steel, M["yellow"], M["line"], M["grating"], e2f.mat_plain("cart_red", (0.42, 0.04, 0.03), rough=0.4), e2f.mat_plain("drum_blue", (0.03, 0.10, 0.30), rough=0.4),
                                    e2f.mat_plain("drum_orange", (0.55, 0.16, 0.02), rough=0.45), e2f.mat_plain("crate", (0.30, 0.22, 0.13), rough=0.8), e2f.mat_plain("office_white", (0.45, 0.45, 0.43), rough=0.6),
                                    M["rubber"], M["roof"]], smooth=True)
    win, _ = e2f.mat_emission("office_window", (1.0, 0.82, 0.55), 6.0 * lights)
    wg = Geo()
    for z in (2.6, 6.4):
        for y in np.arange(-32.0, -8.0, 4.6):
            wg.box((HX + 119.95, y, FZ + z), (0.06, 3.2, 1.5), 0)
    wg.finish("office_windows", col, [win], shadow=False)
    # warm high-bay lamps along both walls and under the remaining roof; the lamps themselves, then the light
    lamp, _ = e2f.mat_emission("highbay", (1.0, 0.80, 0.52), 25.0 * lights)
    lg = Geo()
    spots = []
    for x in np.arange(HX + 11, HX + 128, 12.5):
        for sy in (-34.0, 34.0):
            if sy > 0 or x > HX + roof_from - 14:
                lg.box((x, sy, 25.9), (1.3, 0.9, 0.35), 0)
                lg.box((x, sy, 25.7), (1.1, 0.7, 0.06), 1)
            spots.append((x, sy))
    lg.finish("highbay_lamps", col, [M["mast"], lamp], shadow=False)
    for i, (x, sy) in enumerate(spots):
        P.spot(f"highbay_{i}", (x, sy, 25.4), (x, sy * 0.25, 0.0), 2.6e4 * lights, angle=100, blend=0.7, color=(1.0, 0.80, 0.55), col=col, radius=0.8)
    for i, x in enumerate((HX + 30, HX + 65, HX + 100)):
        e2f.area_light(f"hall_fill_{i}", (x, 0, 31.0), (x, 0, 0), (24, 30), 1.6e4 * lights, (1.0, 0.86, 0.66), col)
    if lid_frames is not None:
        scene = bpy.context.scene
        lid = [e2f.box("hangar_lid_roof", (roof_from + 3.0, 82, 1.0), (HX + roof_from / 2 - 2.0, 0, 34.6), col, M["roof"], bevel=0),
               e2f.box("hangar_lid_wall_s", (130, 1.0, 26.2), (HX + 65, -39, 21.0), col, M["hangar"], bevel=0),
               e2f.box("hangar_lid_liner_s", (128.8, 0.15, 23.0), (HX + 65, -38.4, 19.0), col, liner, bevel=0),
               e2f.box("hangar_lid_wall_w", (1.0, 78, 26.2), (HX, 0, 21.0), col, M["hangar"], bevel=0)]
        lg2 = Geo()
        for x in np.arange(HX + 5, HX + roof_from - 14, 12.5):
            truss(lg2, x, -38.0, 38.0, 34.0, 4.2, 0)
            lg2.beam((x, -37.6, 7.9), (x, -37.6, 33.6), 0.7, 0, h=0.9)
        lid.append(lg2.finish("hangar_lid_steel", col, [steel], smooth=True))
        for o in lid:
            for f in range(scene.frame_start, scene.frame_end + 1):
                o.hide_render = f not in lid_frames
                o.keyframe_insert("hide_render", frame=f)
    return b
