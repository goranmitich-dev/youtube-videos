"""GPS Down, set NIGHTLINE, the parts (see nightline.py for the set and its API): the controls, the lamps and glows, the
ground of both places, the pin, the utility truck, the radio mast, the ring waves, the survey stakes. Meters, z up."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("newglenn", "lib", "titan", "solarstorm"):
    _d = os.path.abspath(os.path.join(HERE, "..", _p))
    if _d not in sys.path:
        sys.path.append(_d)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import land as LA  # noqa: E402
import land_parts as LP  # noqa: E402
import yard_parts as Y  # noqa: E402

sys.path.insert(0, HERE)                    # the older sets push their own folders to the front: this one goes first
rgba, gray, smooth = e2f.rgba, e2f.gray, LP.smooth
CTL = "nightline_ctl"
CONTROLS = ("pin", "search", "head", "beacon", "town", "stars", "lamps", "waves", "phase")


# ----------------------------------------------------------------------------- controls, lamps, glows

def controls(**start):
    g = bpy.data.node_groups.get(CTL)
    if g:
        bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new(CTL, "ShaderNodeTree")
    for c in CONTROLS:
        g.interface.new_socket(c, in_out="OUTPUT", socket_type="NodeSocketFloat")
    nd = e2f.Nodes(g)
    out = nd.new("NodeGroupOutput")
    for c in CONTROLS:
        v = nd.new("ShaderNodeValue")
        v.name = v.label = c
        v.outputs[0].default_value = start.get(c, 0.0)
        nd.l.new(v.outputs[0], out.inputs[c])
    return g


def ctl(nd, name):
    n = nd.new("ShaderNodeGroup")
    n.node_tree = bpy.data.node_groups[CTL]
    return n.outputs[name]


def lamp(col, name, kind, loc, power, color, control, aim=None, radius=0.1, angle=100, blend=0.5, parent=None):
    li = bpy.data.lights.new(name, kind)
    li.energy, li.color, li.shadow_soft_size = power, color, radius
    if kind == "SPOT":
        li.spot_size, li.spot_blend = math.radians(angle), blend
    li.use_nodes = True
    nd = e2f.Nodes(li.node_tree)
    em = next((n for n in nd.n if n.type == "EMISSION"), None) or nd.new("ShaderNodeEmission")
    out = next((n for n in nd.n if n.type == "OUTPUT_LIGHT"), None) or nd.new("ShaderNodeOutputLight")
    nd.l.new(em.outputs[0], out.inputs[0])
    nd.l.new(ctl(nd, control), em.inputs["Strength"])
    o = bpy.data.objects.new(name, li)
    o.location = loc
    if aim is not None:
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.parent = parent
    return e2f.link(o, col)


def bare(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    mat.cycles.emission_sampling = "NONE"
    mat["nofade"] = True
    return mat, nd, next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")


def mat_glow(name, color, strength):
    """Light added to what is behind it (strength: a socket or a number)."""
    mat, nd, out = bare(name)
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", color if isinstance(color, bpy.types.NodeSocket) else rgba(*color))
    s = strength(nd) if callable(strength) else strength
    nd.set(em, "Strength", s)
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[0])
    nd.l.new(em.outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], out.inputs["Surface"])
    return mat


def mat_lens(name, color, strength, control, off=(0.35, 0.34, 0.31)):
    mat, nd, bsdf = e2f.material(name, Roughness=0.25, **{"Base Color": rgba(*off), "Emission Color": rgba(*color)})
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", ctl(nd, control), strength))
    mat.cycles.emission_sampling = "NONE"
    return mat


def unseen(o):
    """A glow: only the camera sees it, it casts no shadow and lights nothing."""
    for a in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(o, a, False)
    return o


def halo(col, name, loc, r, color, strength, control, parent=None):
    """A soft ball of light round a lamp."""
    def s(nd):
        f = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"]
        return nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, f, clamp=True), 5.0), strength), ctl(nd, control))
    mat = bpy.data.materials.get(name + "_glow") or mat_glow(name + "_glow", color, s)
    g = P.Geo()
    g.ball((0, 0, 0), r, 0, 24)
    o = unseen(g.finish(name, col, [mat], smooth=True, angle=180, parent=parent))
    o.location = loc
    return o


def beam(col, name, length, r0, r1, color, strength, control, parent=None, decay=28.0):
    """A searchlight's shaft along local -Z: a shell whose edges and far end melt away."""
    def s(nd):
        f = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"]
        z = nd.math("MULTIPLY", P._sep(nd, e2f.object_coords(nd))["Z"], -1.0)
        e = nd.math("POWER", nd.math("SUBTRACT", 1.0, f, clamp=True), 1.6)
        d = nd.math("DIVIDE", 1.0, nd.math("ADD", 1.0, nd.math("DIVIDE", z, decay)))
        d = nd.math("MULTIPLY", nd.math("POWER", d, 1.5), smooth(nd, z, length, length * 0.35))
        dust = nd.math("ADD", 0.72, nd.math("MULTIPLY", nd.noise(0.35, 3.0, 0.6, e2f.object_coords(nd)), 0.5))
        return nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", e, d), dust), nd.math("MULTIPLY", ctl(nd, control), strength))
    mat = mat_glow(name + "_glow", color, s)
    g = P.Geo()
    n, m = 48, 14
    for i in range(m + 1):
        t = (i / m) ** 1.6
        z, r = -length * t, r0 + (r1 - r0) * t
        g.v += [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    g.f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m) for k in range(n)]
    g.m = [0] * len(g.f)
    return unseen(g.finish(name, col, [mat], smooth=True, recalc=False, angle=180, parent=parent))


def tint_mats(leaf=(1.0, 1.0, 1.0)):
    """The leaf and bark that yard_parts.tufts() and tree_mesh() look up by name, without that set's daytime haze."""
    if not bpy.data.materials.get("leaf"):
        mat, nd, bsdf = e2f.material("leaf", Roughness=0.75)
        c = LP.mul(nd, nd.new("ShaderNodeAttribute", attribute_name="tint").outputs["Color"], rgba(*leaf))
        r = nd.new("ShaderNodeObjectInfo").outputs["Random"]
        c = nd.mix(nd.math("MULTIPLY", r, 0.3), c, rgba(0.075, 0.066, 0.024))
        nd.set(bsdf, "Base Color", c)
        nd.set(bsdf, "Subsurface Weight", 0.0)
    if not bpy.data.materials.get("bark"):
        e2f.mat_plain("bark", (0.070, 0.056, 0.042), rough=0.95)


def trees(col, name, pts, ground, scale, seed=1, leaves=3800, sink=0.0):
    """Broadleaf trees on [(x, y)] as instances of four; `sink` (times the scale) lowers them, so that the crowns reach the ground."""
    scale = np.asarray(scale, float)
    dz = 0.15 + sink * (scale[:, 2] if scale.ndim > 1 else scale)
    tint_mats()
    pr = [e2f.link(bpy.data.objects.new(f"{name}_t{i}", Y.tree_mesh(f"{name}_t{i}", 40 + i, h, leaves)), col) for i, h in enumerate((9.5, 7.5, 11.5, 8.5))]
    p = np.array([(x, y, ground(x, y) - d) for (x, y), d in zip(pts, dz)], float)
    return LP.scatter(name, col, pr, p, scale, seed=seed)


# ----------------------------------------------------------------------------- the ground of LINE

def sstep(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def line_y(x):
    return 0.00012 * np.maximum(np.asarray(x, float) - 460.0, 0.0) ** 2


def road_y(x):
    return line_y(x) - 21.0 + 5.0 * np.sin(np.asarray(x, float) / 55.0)


def _hill(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = 15.0 * LP.fbm(x, y, 1 / 210.0, 3, 0.42, 4.0) + 9.0 * LP.fbm(x, y, 1 / 520.0, 2, 0.4, 9.0)
    v = sstep(y, 90, 760)
    h = h * (1 - 0.72 * v) - 74.0 * v
    f = sstep(y, 2500, 4900)
    h = h + f * (175.0 + 150.0 * LP.fbm(x, y, 1 / 1500.0, 4, 0.5, 2.0))
    return h


def line_ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ry = road_y(x)
    rough = 0.45 * LP.fbm(x, y, 1 / 26.0, 3, 0.5, 6.0) + 0.10 * LP.fbm(x, y, 1 / 4.0, 2, 0.5, 1.0)
    w = 1 - sstep(np.abs(y - ry), 2.2, 9.0)
    return (_hill(x, y) + rough) * (1 - w) + _hill(x, ry) * w


def mat_wild(name="hill_grass"):
    """Night hills: rough grass, scrub, bare patches, and the two wheel tracks of the service road."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.96)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    big, mid, fine = nd.noise(0.013, 6.0, 0.62, co), nd.noise(0.21, 7.0, 0.72, co), nd.noise(6.5, 6.0, 0.75, co)
    c = nd.mix(smooth(nd, big, 0.38, 0.62), rgba(0.050, 0.068, 0.026), rgba(0.150, 0.128, 0.062))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, mid, 0.50, 0.68), 0.75), c, rgba(0.024, 0.034, 0.014))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.56, 0.34), 0.75), c, rgba(0.012, 0.015, 0.007))
    bend = nd.math("MULTIPLY", nd.math("POWER", nd.math("MAXIMUM", nd.math("SUBTRACT", s["X"], 460.0), 0.0), 2.0), 0.00012)
    ry = nd.math("ADD", nd.math("SUBTRACT", bend, 21.0), nd.math("MULTIPLY", nd.math("SINE", nd.math("DIVIDE", s["X"], 55.0)), 5.0))
    d = nd.math("ABSOLUTE", nd.math("SUBTRACT", s["Y"], ry))
    jag = nd.math("MULTIPLY", nd.math("SUBTRACT", mid, 0.5), 1.3)
    rut = nd.math("ABSOLUTE", nd.math("SUBTRACT", d, 0.95))
    tr = smooth(nd, nd.math("ADD", rut, jag), 0.62, 0.32)
    edge = smooth(nd, nd.math("ADD", d, jag), 2.7, 2.0)
    dirt = nd.mix(fine, rgba(0.115, 0.098, 0.074), rgba(0.33, 0.29, 0.23))
    k = nd.math("MAXIMUM", tr, nd.math("MULTIPLY", edge, 0.45))
    nd.set(bsdf, "Base Color", nd.mix(k, c, dirt))
    h = nd.math("ADD", nd.math("MULTIPLY", fine, 1.0), nd.math("MULTIPLY", mid, 1.6))
    nd.set(bsdf, "Normal", nd.bump(nd.math("SUBTRACT", h, nd.math("MULTIPLY", tr, 0.5)), strength=0.7, distance=0.16))
    return mat


def terrain(col, name, xs, ys, fn, mat):
    X, Yy = np.meshgrid(xs, ys, indexing="ij")
    v = np.stack([X, Yy, fn(X, Yy)], -1).reshape(-1, 3)
    return LP.mesh_np(name, v, LP.grid_faces(len(xs), len(ys)), col, [mat])


# ----------------------------------------------------------------------------- the ground of MAST and STAKES

FIELD_YAW, FIELD_W, FIELD_H = 0.14, 430.0, 270.0
SITE_R = 150.0


def flat_ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.hypot(x, y)
    far = sstep(r, 3800, 7000)
    return 2.2 * LP.fbm(x, y, 1 / 310.0, 2, 0.4, 3.0) * sstep(r, 60, 320) + far * (70.0 + 75.0 * LP.fbm(x, y, 1 / 1500.0, 4, 0.5, 8.0))


def access_y(x):
    return -14.0 - 9.0 * np.sin(np.asarray(x, float) / 60.0)


def mat_country(name="country", site=True):
    """Flat farm country in big rectangular fields, with the station's round mown clearing in the middle of it."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.95)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    big, mid, fine = nd.noise(0.006, 6.0, 0.6, co), nd.noise(0.09, 7.0, 0.7, co), nd.noise(5.0, 6.0, 0.75, co)
    ca, sa = math.cos(FIELD_YAW), math.sin(FIELD_YAW)
    u = nd.math("ADD", nd.math("MULTIPLY", s["X"], ca), nd.math("MULTIPLY", s["Y"], sa))
    v = nd.math("SUBTRACT", nd.math("MULTIPLY", s["Y"], ca), nd.math("MULTIPLY", s["X"], sa))
    fu, fv = nd.math("DIVIDE", u, FIELD_W), nd.math("DIVIDE", v, FIELD_H)
    cell = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("FLOOR", fu), cell.inputs["X"])
    nd.l.new(nd.math("FLOOR", fv), cell.inputs["Y"])
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
    nd.l.new(cell.outputs[0], wn.inputs["Vector"])
    rnd = P._sep(nd, wn.outputs["Color"])
    c = nd.ramp(rnd["X"], [(0.0, (0.055, 0.085, 0.026)), (0.24, (0.090, 0.112, 0.038)), (0.45, (0.185, 0.155, 0.080)), (0.62, (0.070, 0.100, 0.032)), (0.80, (0.125, 0.092, 0.062)), (1.0, (0.215, 0.180, 0.095))])
    rows = nd.math("SINE", nd.math("MULTIPLY", nd.mixf(nd.math("GREATER_THAN", rnd["Y"], 0.5), u, v), 1.05))
    near = smooth(nd, nd.new("ShaderNodeCameraData").outputs["View Distance"], 900.0, 300.0)
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, rows, -0.2, 0.9), 0.30), near), c, rgba(0.045, 0.045, 0.022))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, nd.math("ADD", nd.math("MULTIPLY", big, 0.5), nd.math("MULTIPLY", mid, 0.5)), 0.42, 0.62), 0.45), c, rgba(0.052, 0.060, 0.026))
    eu = nd.math("MULTIPLY", nd.math("SUBTRACT", 0.5, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", fu), 0.5))), FIELD_W)
    ev = nd.math("MULTIPLY", nd.math("SUBTRACT", 0.5, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", fv), 0.5))), FIELD_H)
    c = nd.mix(smooth(nd, nd.math("MINIMUM", eu, ev), 5.5, 3.0), c, rgba(0.040, 0.052, 0.020))
    # the clearing: rough meadow
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", s["X"], 2.0), nd.math("POWER", s["Y"], 2.0)))
    mead = nd.mix(smooth(nd, mid, 0.36, 0.64), rgba(0.075, 0.082, 0.028), rgba(0.150, 0.118, 0.050))
    mead = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.56, 0.34), 0.6), mead, rgba(0.024, 0.030, 0.012))
    c = nd.mix(smooth(nd, nd.math("ADD", r, nd.math("MULTIPLY", mid, 6.0)), SITE_R + 6, SITE_R + 1), c, mead)
    if site:                                                                     # the gravel drive and the yard round the hut
        ry = nd.math("SUBTRACT", -14.0, nd.math("MULTIPLY", nd.math("SINE", nd.math("DIVIDE", s["X"], 60.0)), 9.0))
        d = nd.math("ADD", nd.math("ABSOLUTE", nd.math("SUBTRACT", s["Y"], ry)), nd.math("MULTIPLY", mid, 1.4))
        k = nd.math("MULTIPLY", smooth(nd, d, 3.4, 2.7), nd.math("GREATER_THAN", s["X"], 4.0))
        yx, yy = nd.math("ABSOLUTE", nd.math("SUBTRACT", s["X"], 20.0)), nd.math("ABSOLUTE", nd.math("ADD", s["Y"], 13.0))
        k = nd.math("MAXIMUM", k, nd.math("MULTIPLY", smooth(nd, nd.math("ADD", yx, mid), 15.0, 14.0), smooth(nd, nd.math("ADD", yy, mid), 10.0, 9.0)))
        c = nd.mix(k, c, nd.mix(fine, rgba(0.12, 0.112, 0.10), rgba(0.33, 0.315, 0.285)))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", fine, nd.math("MULTIPLY", mid, 1.2)), strength=0.6, distance=0.12))
    return mat


def hedges(rng, reach=3400, skip=0.45):
    """Trees along the borders of the fields and in a few woods, none on the station's clearing."""
    ca, sa = math.cos(FIELD_YAW), math.sin(FIELD_YAW)
    out = []

    def put(u, v):
        x, y = u * ca - v * sa, u * sa + v * ca
        if math.hypot(x, y) > SITE_R + 90 and math.hypot(x, y) < reach:
            out.append((x, y))

    nu, nv = int(reach / FIELD_W) + 1, int(reach / FIELD_H) + 1
    for i in range(-nu, nu + 1):
        for j in range(-nv, nv + 1):
            u0, v0 = i * FIELD_W, j * FIELD_H
            if rng.random() > skip:
                for t in np.arange(0, FIELD_H, 13.0):
                    if rng.random() < 0.72:
                        put(u0 + rng.normal(0, 1.5), v0 + t + rng.normal(0, 3))
            if rng.random() > skip:
                for t in np.arange(0, FIELD_W, 13.0):
                    if rng.random() < 0.72:
                        put(u0 + t + rng.normal(0, 3), v0 + rng.normal(0, 1.5))
            if rng.random() < 0.10:
                a, b = rng.uniform(0.2, 0.5, 2)
                for _ in range(90):
                    put(u0 + rng.uniform(0, a) * FIELD_W, v0 + rng.uniform(0, b) * FIELD_H)
    return out


# ----------------------------------------------------------------------------- the pin

def pin(col, at, yaw=0.0, h=12.0, words="FAULT LOCATED"):
    """A map pin of light standing over `at` (its point), facing -Y turned by yaw degrees, its words above it."""
    green = (0.10, 1.0, 0.42)
    root = e2f.empty("pin", at, col)
    root.rotation_euler = (0, 0, math.radians(yaw))
    mat, nd, out = bare("pin_light")
    f = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"]
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", nd.mix(nd.math("POWER", f, 1.2), rgba(0.03, 0.62, 0.22), rgba(0.45, 1.0, 0.66)))
    nd.set(em, "Strength", nd.math("MULTIPLY", ctl(nd, "pin"), nd.mixf(f, 0.85, 2.3)))
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("MULTIPLY", smooth(nd, ctl(nd, "pin"), 0.0, 0.25), nd.mixf(f, 0.80, 0.97)), mx.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    # the outline: a round head narrowing to a point, with a hole; a rounded solid
    R, n = h * 0.31, 72
    cz = h - R
    a0 = math.asin(R / cz)
    o = [(0.0, 0.0)]
    for k in range(n + 1):
        t = -a0 + (math.pi + 2 * a0) * k / n
        o.append((R * math.cos(t), cz + R * math.sin(t)))
    cu = bpy.data.curves.new("pin", "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = R * 0.10, R * 0.16, 5
    for pts in (o, [(R * 0.44 * math.cos(2 * math.pi * k / 40), cz + R * 0.44 * math.sin(2 * math.pi * k / 40)) for k in range(40)]):
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, (x, z) in zip(sp.points, pts):
            p.co = (x, z, 0, 1)
        sp.use_cyclic_u = True
    cu.materials.append(mat)
    ob = unseen(e2f.link(bpy.data.objects.new("pin_body", cu), col))
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.parent = root
    S = {"root": root, "body": ob, "light": lamp(col, "pin_lamp", "POINT", (0, -2.0, h * 0.4), 26000.0, green, "pin", radius=1.5, parent=root)}
    if words:
        tm = mat_words("pin_words", (0.62, 1.0, 0.76), "pin")
        t = unseen(e2f.text("pin_words", words, size=h * 0.36, loc=(0, 0, h * 1.12), col=col, material=tm, extrude=0.02))
        t.parent = root
        S["words"] = t
    return S


def mat_words(name, color, control, strength=1.5):
    mat, nd, out = bare(name)
    em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*color), "Strength": strength})
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("MULTIPLY", ctl(nd, control), 1.0, clamp=True), mx.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


# ----------------------------------------------------------------------------- the utility truck

def truck(col, name="utility", color=(0.50, 0.49, 0.45)):
    """A generic utility truck along +X (yard_parts' pickup with a service body, a folded lift with a bucket, a beacon and
    a searchlight on the cab roof). The searchlight looks at the empty in ["aim"], which is not attached to the truck."""
    T = Y.pickup(col, name, color)
    root = T["root"]
    paint = bpy.data.materials[f"{name}_paint"]
    band = e2f.mat_plain("truck_band", (0.85, 0.24, 0.02), rough=0.35)
    lift = P.mat_steel("lift_paint", (0.60, 0.33, 0.030), rough=0.45, metallic=0.0, rust=0.15)
    tub = e2f.mat_plain("lift_bucket", (0.62, 0.61, 0.57), rough=0.5)
    mats = [paint, Y.M("black"), Y.M("chrome"), band, lift, tub]
    g = P.Geo()
    for sd in (-1, 1):                                                           # the service body: two long rows of lockers
        g.box((-1.98, sd * 0.86, 1.22), (1.98, 0.42, 0.98), 0)
        for k in range(3):
            x = -2.62 + 0.64 * k
            g.box((x, sd * 1.075, 1.28), (0.585, 0.02, 0.76), 0)
            g.box((x, sd * 1.09, 1.60), (0.12, 0.02, 0.035), 2)
        g.box((-1.98, sd * 1.076, 0.80), (1.98, 0.018, 0.085), 3)
        g.box((-0.02, sd * 1.012, 0.80), (1.90, 0.014, 0.085), 3)
        g.box((-1.98, sd * 0.86, 1.725), (2.02, 0.46, 0.03), 2)
    g.box((-1.98, 0, 1.0), (1.96, 1.4, 0.5), 1)
    g.box((-1.55, 0, 1.52), (0.62, 0.62, 0.60), 4)                               # the lift: pedestal, turret, two folded arms, bucket
    g.tube((-1.55, 0, 1.8), (-1.55, 0, 2.02), 0.30, 1, 24)
    g.box((-1.62, 0, 2.20), (0.50, 0.44, 0.40), 4)
    g.beam((-1.70, 0, 2.30), (1.30, 0, 2.42), 0.24, 4, h=0.26)
    g.tube((-0.9, 0, 2.14), (0.2, 0, 2.27), 0.055, 2, 12)
    g.box((1.32, 0, 2.52), (0.26, 0.34, 0.42), 4)
    g.beam((1.32, 0, 2.70), (-2.75, 0, 2.72), 0.19, 5, h=0.21)
    g.box((-2.72, 0, 2.62), (0.22, 0.30, 0.34), 4)
    g.box((-3.12, 0.05, 2.28), (0.62, 0.62, 1.02), 5)
    g.box((-3.12, 0.05, 2.80), (0.70, 0.70, 0.06), 1)
    g.beam((0.25, -0.62, 1.93), (0.25, 0.62, 1.93), 0.07, 1)                     # the roof rail that carries the lamps
    for y in (-0.55, 0.55):
        g.box((0.25, y, 1.99), (0.09, 0.09, 0.14), 1)
    g.finish(f"{name}_gear", col, mats, smooth=True, parent=root, angle=30).modifiers.new("Bevel", "BEVEL").width = 0.012
    # lamps that glow
    warm = (1.0, 0.86, 0.64)
    h = P.Geo()
    for sd in (-1, 1):
        h.box((2.975, sd * 0.72, 0.96), (0.02, 0.24, 0.13), 0)
        h.box((-2.945, sd * 0.90, 1.08), (0.03, 0.12, 0.32), 1)
    h.tube((0.25, -0.40, 2.00), (0.25, -0.40, 2.14), 0.085, 2, 18)
    h.finish(f"{name}_lights", col, [mat_lens("head_lens", warm, 26.0, "head"), mat_lens("tail_lens", (1.0, 0.03, 0.015), 5.0, "head", (0.25, 0.01, 0.008)),
                                     mat_lens("beacon_lens", (1.0, 0.36, 0.02), 22.0, "beacon", (0.5, 0.17, 0.01))], smooth=True, parent=root)
    for sd in (-1, 1):
        lamp(col, f"{name}_head_{sd}", "SPOT", (3.05, sd * 0.72, 0.96), 9000.0, warm, "head", aim=(14.0, sd * 0.9, -0.35), radius=0.07, angle=58, blend=0.7, parent=root)
        b = beam(col, f"{name}_head_beam_{sd}", 16.0, 0.10, 3.4, warm, 0.10, "head", parent=root, decay=5.0)
        b.location = (3.0, sd * 0.72, 0.96)
        b.rotation_euler = Vector((11, sd * 0.2, -0.75)).to_track_quat("-Z", "Y").to_euler()
    halo(col, f"{name}_beacon_halo", (0.25, -0.40, 2.08), 0.8, (1.0, 0.36, 0.03), 0.20, "beacon", root)
    lamp(col, f"{name}_beacon", "POINT", (0.25, -0.40, 2.5), 220.0, (1.0, 0.36, 0.03), "beacon", radius=0.1, parent=root)
    # the searchlight
    head = e2f.empty(f"{name}_search", (0.25, 0.42, 2.20), col)
    head.parent = root
    aim = e2f.empty(f"{name}_aim", (40, 0, 20), col)
    con = head.constraints.new("TRACK_TO")
    con.target, con.track_axis, con.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    white = (0.90, 0.95, 1.0)
    q = P.Geo()
    q.tube((0, 0, -0.14), (0, 0, 0.10), 0.165, 0, 28, caps=False)
    q.tube((0, 0, 0.10), (0, 0, 0.20), 0.165, 0, 28, r2=0.08)
    q.tube((0, 0, -0.125), (0, 0, -0.10), 0.150, 1, 28)
    q.finish(f"{name}_search_head", col, [Y.M("black"), mat_lens("search_lens", white, 90.0, "search")], smooth=True, parent=head, angle=35)
    lamp(col, f"{name}_search_lamp", "SPOT", (0, 0, -0.2), 900000.0, white, "search", radius=0.12, angle=7.5, blend=0.55, parent=head)
    T["beam"] = beam(col, f"{name}_beam", 150.0, 0.15, 150.0 * math.tan(math.radians(3.4)), white, 0.42, "search", parent=head)
    halo(col, f"{name}_search_halo", (0, 0, -0.2), 1.0, white, 0.30, "search", head)
    T.update(aim=aim, head=head)
    return T


# ----------------------------------------------------------------------------- the radio mast

MAST_H, MAST_W = 200.0, 2.6
GUYS = [(40, 78), (80, 78), (120, 128), (158, 128), (194, 128)]                  # height on the mast, distance of the anchor
GUY_AZ = (90.0, 210.0, 330.0)


def mast(col):
    red, white = P.mat_steel("mast_red", (0.62, 0.045, 0.014), rough=0.5, metallic=0.0, rust=0.2), P.mat_steel("mast_white", (0.86, 0.86, 0.83), rough=0.5, metallic=0.0, rust=0.2)
    galv, conc, glaze, wire = Y.mat_galv("mast_galv"), Y.mat_conc("mast_concrete"), Y.mat_porcelain("mast_porcelain", (0.115, 0.036, 0.020)), e2f.mat_plain("guy_wire", (0.30, 0.30, 0.30), rough=0.45, metallic=0.6)
    lens = mat_lens("mast_lamp", (1.0, 0.045, 0.02), 55.0, "lamps", (0.30, 0.012, 0.010))
    g = P.Geo()
    z0 = 3.4
    n = 7
    for k in range(n):
        a, b = z0 + (MAST_H - z0) * k / n, z0 + (MAST_H - z0) * (k + 1) / n
        Y.lat_mast(g, 0, 0, a, b, MAST_W, MAST_W, 2.6, 0.25, k % 2)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                           # the legs gather to one point over the insulator
        g.beam((sx * MAST_W / 2, sy * MAST_W / 2, z0), (0, 0, 2.0), 0.20, 0)
    g.box((0, 0, 2.0), (0.8, 0.8, 0.12), 2)
    Y.rev(g, (0, 0, 1.0), (0, 0, 1), [(0, .36), (.1, .36), (.16, .30), (.24, .42), (.30, .30), (.42, .42), (.48, .30), (.60, .40), (.66, .28), (.86, .32), (.96, .34)], 28, 4)
    g.box((0, 0, 0.35), (2.6, 2.6, 1.3), 3)
    g.box((0, 0, MAST_H + 0.05), (3.0, 3.0, 0.12), 2)
    g.tube((0, 0, MAST_H), (0, 0, MAST_H + 4.0), 0.06, 2, 8)
    for x in (-0.35, 0.35):                                                       # the ladder inside
        g.beam((x, 0.9, z0), (x, 0.9, MAST_H), 0.05, 2)
    w = P.Geo()
    for h, r in GUYS:
        for az in GUY_AZ:
            c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
            a, b = Vector((c * MAST_W * 0.62, s * MAST_W * 0.62, h)), Vector((c * r, s * r, 0.9))
            L = (b - a).length
            sag = L * 0.018
            pts = [a.lerp(b, t / 16) - Vector((0, 0, sag * 4 * (t / 16) * (1 - t / 16))) for t in range(17)]
            w.pipe(pts, 0.050, 0, 6)
            for t in np.arange(0.12, 0.95, max(0.10, 26.0 / L)):                  # egg insulators break up every guy
                i = int(t * 16)
                p = pts[i].lerp(pts[i + 1], t * 16 - i)
                d = (pts[i + 1] - pts[i]).normalized()
                w.tube(p - d * 0.30, p, 0.05, 1, 8, r2=0.17)
                w.tube(p, p + d * 0.30, 0.17, 1, 8, r2=0.05)
    for r in sorted({r for _, r in GUYS}):
        for az in GUY_AZ:
            c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
            g.box((c * r + c, s * r + s, 0.3), (2.6, 2.6, 1.3), 3, math.radians(az))
            g.beam((c * r, s * r, 0.9), (c * r + c * 0.7, s * r + s * 0.7, 0.4), 0.16, 2)
    # obstruction lamps: pairs on the way up, one on top
    pts = [(0, 0, MAST_H + 4.1)] + [(sx * MAST_W * 0.62, 0, z) for z in (51.0, 101.0, 151.0) for sx in (-1, 1)]
    for x, y, z in pts:
        r = 0.34 if x == 0 else 0.24
        g.tube((x, y, z), (x, y, z + r * 1.9), r, 5, 16)
        g.tube((x, y, z + r * 1.9), (x, y, z + r * 2.3), r, 2, 16, r2=r * 0.3)
        if x:
            g.beam((x * 0.8, y, z - 0.05), (x, y, z - 0.05), 0.1, 2)
    for k, z in enumerate((MAST_H + 4.5, 151.2, 101.2, 51.2)):
        halo(col, f"mast_halo_{k}", (0, 0, z), 6.0 if k == 0 else 4.5, (1.0, 0.030, 0.012), 0.55, "lamps").data.materials[0].name = "mast_halo"
    m = g.finish("mast", col, [red, white, galv, conc, glaze, lens], smooth=True, angle=30)
    gy = w.finish("guys", col, [wire, glaze], smooth=True)
    return {"mast": m, "guys": gy}


def hut(col, at=(24.0, -11.0), ground=lambda x, y: 0.0):
    """The transmitter hut: a small block building with a flat roof, a steel door, vents, a cooling unit, and the copper pipe to the mast."""
    wall = P.mat_siding("hut_wall", (0.40, 0.39, 0.35), rib=5.0)
    M = [wall, Y.mat_conc("hut_concrete"), Y.M("gray_paint"), Y.M("black"), e2f.mat_plain("copper_pipe", (0.45, 0.20, 0.10), rough=0.4, metallic=0.9),
         mat_lens("hut_lamp", (1.0, 0.70, 0.38), 16.0, "lamps"), Y.mat_galv("hut_galv"), e2f.mat_plain("hut_roof", (0.16, 0.16, 0.155), rough=0.9)]
    g = P.Geo()
    x, y = at
    g.box((x, y, 0.05), (10.4, 7.0, 0.4), 1)
    g.box((x, y, 1.95), (9.4, 6.0, 3.5), 0)
    g.box((x, y, 3.78), (10.0, 6.6, 0.24), 7)
    g.box((x, y, 3.70), (10.1, 6.7, 0.16), 2)
    yf = y - 3.0
    g.box((x - 2.6, yf - 0.03, 1.30), (1.15, 0.10, 2.2), 2)
    g.box((x - 2.6, yf - 0.02, 1.32), (1.35, 0.08, 2.4), 3)
    g.box((x - 2.6, yf - 0.6, 0.22), (1.9, 1.3, 0.20), 1)
    g.box((x - 2.6, yf - 0.16, 2.78), (0.34, 0.26, 0.14), 5)
    for k in range(2):
        g.box((x + 0.6 + 1.9 * k, yf - 0.03, 2.2), (1.2, 0.10, 0.8), 3)
        for j in range(6):
            g.box((x + 0.6 + 1.9 * k, yf - 0.09, 1.87 + 0.13 * j), (1.12, 0.06, 0.05), 2)
    g.box((x + 3.4, yf - 0.9, 0.72), (1.5, 1.0, 1.15), 2)
    g.tube((x + 3.4, yf - 0.9, 1.30), (x + 3.4, yf - 0.9, 1.34), 0.42, 3, 28)
    g.box((x + 7.6, y + 0.5, 0.85), (2.6, 1.3, 1.5), 2)                            # a standby generator in its case
    g.tube((x + 8.4, y + 0.5, 1.6), (x + 8.4, y + 0.5, 2.3), 0.07, 3, 12)
    g.pipe([(x - 4.7, y + 1.2, 2.4), (x - 8.0, y + 2.4, 2.4), (6.0, -3.0, 2.4), (1.4, -0.8, 2.6), (0.6, -0.4, 3.0)], 0.075, 4, 12)
    for px, py in ((x - 8.0, y + 2.4), (11.0, -5.6), (6.0, -3.0)):
        g.tube((px, py, -0.3), (px, py, 2.3), 0.07, 6, 10)
        Y.post(g, (px, py, 2.02), 0.36, 0.09, 4, 6, n=10)
    g.finish("hut", col, M, smooth=True, angle=30)
    # chain-link fence round the mast's foot
    f, q = P.Geo(), P.Geo()
    R = 7.0
    c = [(-R, -R), (R, -R), (R, R), (-R, R)]
    for (ax, ay), (bx, by) in zip(c, c[1:] + c[:1]):
        q.quad((ax, ay, 0.05), (bx, by, 0.05), (bx, by, 2.2), (ax, ay, 2.2), 0)
        for t in np.linspace(0, 1, 6)[:-1]:
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            f.tube((px, py, -0.2), (px, py, 2.35), 0.045, 0, 10)
        f.tube((ax, ay, 2.2), (bx, by, 2.2), 0.028, 0, 8)
    f.finish("mast_fence", col, [M[6]], smooth=True)
    q.finish("mast_mesh", col, [Y.mat_mesh("mast_chain_link")], recalc=False, shadow=False)


# ----------------------------------------------------------------------------- the long waves

WAVE = 200.0                                                                      # from ring to ring


def waves(col, ground, reach=3600.0, lift=5.0, color=(1.0, 0.62, 0.20)):
    """Rings of light spreading over the land: a sheet that follows the ground and only adds light."""
    na, rs = 180, 6.0 * (reach / 6.0) ** np.linspace(0, 1, 90)
    a = np.linspace(0, 2 * np.pi, na + 1)
    R, A = np.meshgrid(rs, a, indexing="ij")
    x, y = R * np.cos(A), R * np.sin(A)
    v = np.stack([x, y, ground(x, y) + lift], -1).reshape(-1, 3)

    def s(nd):
        q = P._sep(nd, e2f.object_coords(nd))
        r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", q["X"], 2.0), nd.math("POWER", q["Y"], 2.0)))
        t = nd.math("FRACT", nd.math("SUBTRACT", nd.math("DIVIDE", r, WAVE), ctl(nd, "phase")))
        crest = nd.math("ADD", nd.math("POWER", t, 9.0), nd.math("MULTIPLY", nd.math("POWER", t, 2.5), 0.07))     # a bright front with a soft wake behind it
        crest = nd.math("MULTIPLY", crest, smooth(nd, t, 1.0, 0.90))
        k = nd.math("MULTIPLY", smooth(nd, r, 14.0, 110.0), nd.math("EXPONENT", nd.math("DIVIDE", r, -1150.0)))
        k = nd.math("MULTIPLY", k, smooth(nd, r, reach * 0.97, reach * 0.6))
        return nd.math("MULTIPLY", nd.math("MULTIPLY", crest, k), nd.math("MULTIPLY", ctl(nd, "waves"), 1.35))
    mat = mat_glow("wave_light", color, s)
    return unseen(LP.mesh_np("waves", v, LP.grid_faces(len(rs), na + 1), col, [mat], shadow=False))


# ----------------------------------------------------------------------------- survey stakes

def mat_lath():
    mat, nd, bsdf = e2f.material("stake_lath", Roughness=0.8)
    co = e2f.object_coords(nd)
    z = P._sep(nd, co)["Z"]
    grain = nd.noise(9.0, 6.0, 0.7, P._map(nd, co, (9.0, 9.0, 0.7)))
    c = nd.mix(grain, rgba(0.34, 0.23, 0.125), rgba(0.60, 0.46, 0.29))
    c = nd.mix(smooth(nd, nd.math("ADD", z, nd.math("MULTIPLY", grain, 0.05)), 0.16, 0.02), c, rgba(0.10, 0.075, 0.05))
    c = nd.mix(smooth(nd, nd.math("ADD", z, nd.math("MULTIPLY", grain, 0.02)), 1.118, 1.128), c, rgba(0.90, 0.13, 0.012))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(grain, strength=0.3, distance=0.002))
    return mat


def _ribbon(name, seed, tails=2, L=0.46, w=0.030):
    """Flagging tape: a knot round the lath and two tails that stream along +X; shape keys "c" and "s" are the two halves of a running wave."""
    rng = np.random.default_rng(seed)
    n = 26
    V, F, C, D = [], [], [], []
    for (x0, y0, x1, y1) in ((-.028, -.011, .028, -.011), (.028, -.011, .028, .011), (.028, .011, -.028, .011), (-.028, .011, -.028, -.011)):
        i = len(V)
        for x, y in ((x0, y0), (x1, y1)):
            for z in (-w / 2, w / 2):
                V.append((x, y, z)); C.append((0, 0, 0)); D.append((0, 0, 0))
        F.append((i, i + 2, i + 3, i + 1))
    for q in range(tails):
        ln, droop, side, ph, k = L * rng.uniform(0.75, 1.1), rng.uniform(0.35, 0.9), rng.uniform(-0.25, 0.25), rng.uniform(0, 6.28), rng.uniform(13, 18)
        i0 = len(V)
        for i in range(n):
            t = i / (n - 1)
            s = ln * t
            am = 0.055 * t ** 1.1 * (0.8 + 0.4 * q)
            tw = 0.9 * math.sin(2.2 * t + ph)
            c0 = np.array([0.03 + s * 0.90, side * s + (0.012 if q else -0.012), -droop * s * (0.35 + 0.65 * t)])
            for e in (-1, 1):
                V.append(tuple(c0 + e * w / 2 * np.array([0.25 * math.sin(tw), math.sin(tw) * 0.8, math.cos(tw)])))
                off = 0.7 * e * t * 0.25
                C.append((0, am * math.cos(k * s + ph + off), 0.45 * am * math.sin(k * s + ph)))
                D.append((0, am * math.sin(k * s + ph + off), -0.45 * am * math.cos(k * s + ph)))
        F += [(i0 + 2 * i, i0 + 2 * i + 2, i0 + 2 * i + 3, i0 + 2 * i + 1) for i in range(n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    o = bpy.data.objects.new(name, me)
    o.shape_key_add(name="Basis")
    for nm, off in (("c", C), ("s", D)):
        kb = o.shape_key_add(name=nm)
        kb.slider_min, kb.slider_max = -1.0, 1.0
        kb.data.foreach_set("co", (np.array(V) + np.array(off)).astype(np.float32).ravel())
        kb.value = 1.0 if nm == "c" else 0.0
    return o


def stakes(col, spots, ground, wind=25.0, seed=2):
    """Laths with tape on [(x, y, turn)]; the tails stream toward `wind` (degrees from +X). Returns the four tape meshes' objects."""
    rng = np.random.default_rng(seed)
    g = P.Geo()
    h, a, b = 1.28, 0.027, 0.007
    vs = [(sx * a, sy * b, z) for z in (-0.3, h - 0.02) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    g.add(vs, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 0)
    lath = g.finish("stake_src", col, [mat_lath()])
    tape, nd, bsdf = e2f.material("flagging_tape", Roughness=0.32, **{"Base Color": rgba(1.0, 0.17, 0.015)})
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    tr = nd.new("ShaderNodeBsdfTranslucent", inputs={"Color": rgba(1.0, 0.20, 0.02)})
    mx = nd.new("ShaderNodeMixShader", inputs={0: 0.45})
    nd.l.new(bsdf.outputs[0], mx.inputs[1])
    nd.l.new(tr.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    src = [_ribbon(f"tape_{k}", 5 + k) for k in range(4)]
    for r in src:
        r.data.materials.append(tape)
    for i, (x, y, turn) in enumerate(spots):
        z = float(ground(x, y))
        o = lath if i == 0 else e2f.link(bpy.data.objects.new("stake", lath.data), col)
        lean = rng.normal(0, 0.025, 2)
        o.location, o.rotation_euler = (x, y, z), (lean[0], lean[1], turn)
        r = src[i] if i < 4 else bpy.data.objects.new("tape", src[i % 4].data)
        e2f.link(r, col)
        r.location, r.rotation_euler = (x, y, z + 1.04 + rng.uniform(-0.03, 0.03)), (0, 0, math.radians(wind) + rng.normal(0, 0.16))
    return src
