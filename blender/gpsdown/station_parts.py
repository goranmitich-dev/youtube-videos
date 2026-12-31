"""GPS Down, set STATION: the parts station.py puts together (controls, dusk sky, land, dish, building, beam, threads).

Every glow reads the shader node group "station_ctl" (ctl(nd, name) in a material, a lamp or the world), so one Value
node drives everything that belongs to it. The +X axis of the dish's own frame (under the "el" empty) is its boresight.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("lib", "newglenn", "titan", "solarstorm", "gpsdown"):
    _p = os.path.abspath(os.path.join(HERE, "..", _p))
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import land_parts as LP  # noqa: E402
import town_parts as TP  # noqa: E402
import yard_parts as Y  # noqa: E402

if HERE in sys.path:                      # the imports above push their own folders forward
    sys.path.remove(HERE)
sys.path.insert(0, HERE)

smooth, rgba, gray = Y.smooth, e2f.rgba, e2f.gray
SUNSET = Vector((-0.42, 0.91, 0.0)).normalized()        # where the sun went down
GROUP = "station_ctl"
CONTROLS = {"feed": 0.0, "beam": 0.0, "front": 1500.0, "amber": 0.0, "threads": 0.0, "thread_front": 1.0, "thread_flow": 0.0,
            "windows": 1.0, "lamps": 1.0, "stars": 1.0}
COOL, AMBER = (0.28, 0.66, 1.0), (1.0, 0.33, 0.015)


# ------------------------------------------------------------------ controls


def controls(**start):
    g = bpy.data.node_groups.get(GROUP)
    if g:
        bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new(GROUP, "ShaderNodeTree")
    for n in CONTROLS:
        g.interface.new_socket(n, in_out="OUTPUT", socket_type="NodeSocketFloat")
    nd = e2f.Nodes(g)
    out = nd.new("NodeGroupOutput")
    for n, v in CONTROLS.items():
        nd.l.new(LP.value(nd, n, start.get(n, v)), out.inputs[n])
    return g


def ctl(nd, name):
    n = nd.new("ShaderNodeGroup")
    n.node_tree = bpy.data.node_groups[GROUP]
    return n.outputs[name]


def signal_color(nd):
    return nd.mix(ctl(nd, "amber"), rgba(*COOL), rgba(*AMBER))


def bare(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    mat.cycles.emission_sampling = "NONE"
    return mat, nd, out


def glow(nd, out, color, strength, alpha):
    """Light over what is behind it: alpha 0 = nothing there."""
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", color)
    nd.set(em, "Strength", strength)
    mx = nd.new("ShaderNodeMixShader")
    nd.set(mx, 0, alpha)
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])


def ghost(o):
    """Seen by the camera (and in glass); lights nothing, casts no shadow."""
    o.visible_shadow = o.visible_diffuse = o.visible_volume_scatter = False
    return o


def lamp(col, name, kind, loc, power, color, control, aim=None, radius=0.1, angle=100, parent=None):
    li = bpy.data.lights.new(name, kind)
    li.energy, li.color, li.shadow_soft_size = power, color, radius
    if kind == "SPOT":
        li.spot_size, li.spot_blend = math.radians(angle), 0.9
    li.use_nodes = True
    nd = e2f.Nodes(li.node_tree)
    em = next((n for n in nd.n if n.type == "EMISSION"), None) or nd.new("ShaderNodeEmission")
    out = next((n for n in nd.n if n.type == "OUTPUT_LIGHT"), None) or nd.new("ShaderNodeOutputLight")
    nd.l.new(em.outputs[0], out.inputs[0])
    nd.l.new(ctl(nd, control), em.inputs["Strength"])
    if control == "feed":
        nd.set(em, "Color", nd.mix(ctl(nd, "amber"), gray(1), rgba(1.0, 0.42, 0.10)))
    o = e2f.link(bpy.data.objects.new(name, li), col)
    o.location = loc
    if aim is not None:
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if parent:
        o.parent = parent
    return o


# ------------------------------------------------------------------ the sky


def dusk(scene, ambient=3.5):
    """A few minutes after sunset: warm band where the sun went down, blue overhead, thin clouds lit from below, first stars.
    A painted gradient (cheap and quiet). It lights the scene `ambient` times as strongly as the camera sees it."""
    w = bpy.data.worlds.new("dusk")
    scene.world = w
    w.use_nodes = True
    w.node_tree.nodes.clear()
    nd = e2f.Nodes(w.node_tree)
    out = nd.new("ShaderNodeOutputWorld")
    d = nd.new("ShaderNodeTexCoord").outputs["Generated"]
    s = P._sep(nd, d)
    z = nd.math("MAXIMUM", s["Z"], 0.0)
    flat = nd.math("SQRT", nd.math("ADD", nd.math("ADD", nd.math("MULTIPLY", s["X"], s["X"]), nd.math("MULTIPLY", s["Y"], s["Y"])), 1e-5))
    dot = nd.math("DIVIDE", nd.math("ADD", nd.math("MULTIPLY", s["X"], SUNSET.x), nd.math("MULTIPLY", s["Y"], SUNSET.y)), flat)
    side = smooth(nd, dot, -0.35, 1.0)
    warm = nd.ramp(z, [(0.0, (0.98, 0.36, 0.10)), (0.075, (0.93, 0.40, 0.15)), (0.14, (0.66, 0.38, 0.24)), (0.23, (0.32, 0.30, 0.33)), (0.36, (0.115, 0.180, 0.300)), (0.60, (0.034, 0.075, 0.170)), (1.0, (0.012, 0.030, 0.085))])
    cold = nd.ramp(z, [(0.0, (0.115, 0.125, 0.205)), (0.07, (0.185, 0.150, 0.220)), (0.15, (0.200, 0.155, 0.235)), (0.27, (0.095, 0.115, 0.215)), (0.55, (0.028, 0.055, 0.135)), (1.0, (0.012, 0.030, 0.085))])
    c = nd.mix(side, cold, warm)
    # thin streaks of high cloud
    den = nd.math("ADD", z, 0.10)
    uv = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("DIVIDE", s["X"], den), uv.inputs["X"])
    nd.l.new(nd.math("DIVIDE", s["Y"], den), uv.inputs["Y"])
    rot = nd.new("ShaderNodeMapping")
    rot.inputs["Rotation"].default_value = (0, 0, math.radians(24))
    rot.inputs["Scale"].default_value = (0.42, 1.5, 1.0)
    nd.l.new(uv.outputs[0], rot.inputs["Vector"])
    n = nd.noise(0.95, 9.0, 0.60, rot.outputs[0])
    m = nd.math("MULTIPLY", smooth(nd, n, 0.50, 0.78), nd.math("MULTIPLY", smooth(nd, z, 0.02, 0.10), smooth(nd, z, 0.75, 0.30)))
    lit = nd.mix(side, rgba(0.17, 0.13, 0.20), nd.ramp(z, [(0.0, (1.0, 0.42, 0.14)), (0.16, (0.92, 0.36, 0.22)), (0.42, (0.26, 0.18, 0.25)), (0.8, (0.06, 0.08, 0.15))]))
    c = nd.mix(nd.math("MULTIPLY", m, 0.72), c, lit)
    c = nd.mix(smooth(nd, s["Z"], 0.0, -0.03), c, rgba(0.045, 0.038, 0.036))
    cam = nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"]

    def stars(scale, radius, gain, power):
        vo = nd.new("ShaderNodeTexVoronoi", voronoi_dimensions="3D", feature="F1", inputs={"Scale": scale, "Randomness": 1.0})
        nd.l.new(d, vo.inputs["Vector"])
        core = nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", vo.outputs["Distance"], radius * scale), clamp=True)
        lum = nd.math("POWER", P._sep(nd, vo.outputs["Color"])["X"], power)
        return nd.math("MULTIPLY", nd.math("MULTIPLY", core, lum), gain)

    st = nd.math("ADD", stars(62.0, 0.00085, 1.5, 3.0), stars(17.0, 0.0011, 3.6, 2.5))
    st = nd.math("MULTIPLY", st, nd.math("MULTIPLY", smooth(nd, z, 0.20, 0.52), nd.math("MULTIPLY", ctl(nd, "stars"), nd.math("SUBTRACT", 1.0, m))))
    sc = nd.new("ShaderNodeVectorMath", operation="SCALE")
    sc.inputs[0].default_value = (0.90, 0.95, 1.0)
    nd.l.new(nd.math("MULTIPLY", st, cam), sc.inputs["Scale"])
    add = nd.new("ShaderNodeVectorMath", operation="ADD")
    nd.l.new(c, add.inputs[0]), nd.l.new(sc.outputs[0], add.inputs[1])
    bg = nd.new("ShaderNodeBackground")
    nd.l.new(add.outputs[0], bg.inputs["Color"])
    nd.l.new(nd.mixf(cam, ambient, 1.0), bg.inputs["Strength"])
    nd.l.new(bg.outputs[0], out.inputs["Surface"])
    return w


def add_air(mat, reach=15000.0, start=250.0):
    """Evening haze painted into a material: far things take the color of the sky low over the horizon behind them."""
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    k = nd.math("SUBTRACT", 1.0, nd.math("EXPONENT", nd.math("DIVIDE", nd.math("MAXIMUM", nd.math("SUBTRACT", Y.cam_dist(nd), start), 0.0), -reach)))
    k = nd.math("MULTIPLY", k, nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"])
    i = P._sep(nd, nd.new("ShaderNodeNewGeometry").outputs["Incoming"])
    dot = nd.math("ADD", nd.math("MULTIPLY", i["X"], -SUNSET.x), nd.math("MULTIPLY", i["Y"], -SUNSET.y))
    em = nd.new("ShaderNodeEmission")
    nd.l.new(nd.mix(smooth(nd, dot, 0.1, 1.0), rgba(0.110, 0.115, 0.190), rgba(0.300, 0.185, 0.215)), em.inputs["Color"])
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(k, mx.inputs[0]), nd.l.new(src, mx.inputs[1]), nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat


# ------------------------------------------------------------------ the land


def _perlin(x, y, seed):
    """Gradient noise, about -0.7..0.7 (ridges made of it run on; value noise makes witch's hats)."""
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy

    def g(a, b):
        t = np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453
        t = (t - np.floor(t)) * 2 * np.pi
        return np.cos(t) * (x - a) + np.sin(t) * (y - b)

    u, v = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)
    return (g(ix, iy) * (1 - u) + g(ix + 1, iy) * u) * (1 - v) + (g(ix, iy + 1) * (1 - u) + g(ix + 1, iy + 1) * u) * v


def _ridge(x, y, f, octaves, gain, seed):
    out, a, k, prev = 0.0, 1.0, 1.0, 1.0
    for i in range(octaves):
        n = _perlin((x + 311.0 * i) * f * k, (y - 173.0 * i) * f * k, seed + 2.9 * i) * 1.9
        r = np.clip(1.16 - np.sqrt(n * n + 0.0256), 0.0, 1.0)           # crests worn round, as the Front Range is
        r = r * r
        out = out + a * r * prev
        prev = np.clip(r * 1.25, 0.15, 1.0)
        a, k = a * gain, k * 2.03
    return out


def land_z(x, y):
    """Plain, then foothills from 1.1 km, then the front range from 5 km."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    st = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    foot = st(y + 500 * P._vnoise(x, y, 1 / 700.0, 4.0), 1250, 3200) * (1 - 0.5 * st(y, 4200, 6000))
    h = foot * (70 + 230 * _ridge(x, y, 1 / 1500.0, 5, 0.45, 3.0) * (0.55 + 0.9 * P._vnoise(x, y, 1 / 2600.0, 8.0)))
    r = _ridge(x + 900, y, 1 / 4300.0, 7, 0.47, 11.0)
    env = st(y, 4300, 9500) * (0.62 + 0.62 * P._vnoise(x, y * 0.5, 1 / 5200.0, 21.0))
    return h + env * 1230 * r - 3.0


def land(col):
    # the plain
    m, nd, bsdf = e2f.material("prairie", Roughness=0.95)
    co = e2f.object_coords(nd)
    big, mid, fine = nd.noise(0.0045, 7.0, 0.62, co), nd.noise(0.16, 6.0, 0.68, co), nd.noise(7.0, 5.0, 0.75, co)
    c = nd.mix(smooth(nd, nd.math("ADD", nd.math("MULTIPLY", big, 0.6), nd.math("MULTIPLY", mid, 0.4)), 0.36, 0.64), rgba(0.215, 0.158, 0.082), rgba(0.115, 0.092, 0.055))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.58, 0.32), 0.65), c, rgba(0.040, 0.032, 0.020))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, nd.noise(0.011, 5.0, 0.6, co), 0.56, 0.68), 0.45), c, rgba(0.060, 0.060, 0.034))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", fine, mid), strength=0.6, distance=0.06))
    add_air(m)
    g = P.Geo()
    g.quad((-16000, -1500, -0.05), (16000, -1500, -0.05), (16000, 3000, -0.05), (-16000, 3000, -0.05))
    g.finish("plain", col, [m], recalc=False)
    # hills and mountains in one grid, finer near
    nx, ny = 760, 300
    u, v = np.linspace(-1, 1, nx), np.linspace(0, 1, ny)
    X, W = np.meshgrid(u, v, indexing="ij")
    Yy = 900 + 13500 * W ** 1.45
    X = X * (3600 + Yy * 1.05)
    Z = land_z(X, Yy)
    m, nd, bsdf = e2f.material("range_rock", Roughness=0.95)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    nz = P._sep(nd, nd.new("ShaderNodeNewGeometry").outputs["Normal"])["Z"]
    n1, n2 = nd.noise(0.004, 9.0, 0.66, co), nd.noise(0.030, 6.0, 0.7, co)
    rock = nd.mix(n2, rgba(0.055, 0.046, 0.044), rgba(0.170, 0.135, 0.115))
    scrub = nd.mix(smooth(nd, nd.math("ADD", nd.math("MULTIPLY", n1, 0.5), nd.math("MULTIPLY", n2, 0.5)), 0.44, 0.56), rgba(0.150, 0.112, 0.062), rgba(0.022, 0.030, 0.018))
    pines = nd.mix(n2, rgba(0.012, 0.018, 0.013), rgba(0.045, 0.050, 0.032))
    zz = nd.math("ADD", s["Z"], nd.math("MULTIPLY", nd.math("SUBTRACT", n1, 0.5), 520.0))
    scrub = nd.mix(smooth(nd, s["Z"], 0.0, 55.0), nd.mix(n2, rgba(0.290, 0.220, 0.120), rgba(0.170, 0.135, 0.080)), scrub)
    c = nd.mix(smooth(nd, zz, 60.0, 300.0), scrub, pines)
    c = nd.mix(smooth(nd, zz, 720.0, 980.0), c, rock)
    snow = nd.math("MULTIPLY", smooth(nd, nd.math("ADD", zz, nd.math("MULTIPLY", nd.math("SUBTRACT", n2, 0.5), 330.0)), 800.0, 1080.0), smooth(nd, nd.math("ADD", nz, nd.math("MULTIPLY", nd.math("SUBTRACT", n2, 0.5), 0.45)), 0.62, 0.84))
    nd.set(bsdf, "Base Color", nd.mix(snow, c, rgba(0.62, 0.66, 0.74)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", n1, nd.math("MULTIPLY", n2, 0.35)), strength=0.55, distance=60.0))
    add_air(m)
    LP.mesh_np("range", np.stack([X.ravel(), Yy.ravel(), Z.ravel()], 1), LP.grid_faces(nx, ny), col, [m])
    # a small town's lights at the foot of the hills
    rng = np.random.default_rng(4)
    g = P.Geo()
    for cx, cy, sx, sy, k in ((-1150, 1500, 260, 70, 45), (520, 1620, 300, 60, 34), (2300, 1500, 280, 80, 26)):
        for _ in range(k):
            x, y = rng.normal(cx, sx), rng.normal(cy, sy)
            g.ball((x, y, max(0.0, float(land_z(x, y))) + 5.0), rng.uniform(0.7, 1.5), int(rng.random() < 0.3), 6)
    ms = []
    for nm, cc in (("town_warm", (1.0, 0.52, 0.18)), ("town_white", (1.0, 0.80, 0.58))):
        mt, nd, out = bare(nm)
        em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*cc)})
        nd.l.new(nd.math("MULTIPLY", ctl(nd, "lamps"), 2.6), em.inputs["Strength"])
        nd.l.new(em.outputs[0], out.inputs["Surface"])
        ms.append(mt)
    ghost(g.finish("town_lights_far", col, ms, recalc=False))


def plants(col, keep_out):
    """Dry prairie grass round the site, pines near it and on the first hills."""
    rng = np.random.default_rng(12)
    gm = LP.mat_grass("dry_grass", green=(0.100, 0.092, 0.036), dry=(0.400, 0.290, 0.145), dryness=0.86)
    protos = [LP.grass_tuft(f"dry_tuft_{i}", col, gm, 40 + i, blades=26, height=0.34 + 0.07 * i, spread=0.26, width=0.010) for i in range(5)]
    n = 110000
    x = np.concatenate([rng.uniform(-150, 150, n), rng.uniform(-60, 55, 52000), rng.normal(4, 14, 9000)])
    y = np.concatenate([rng.uniform(-95, 190, n), rng.uniform(-62, 30, 52000), rng.uniform(-52, -38, 9000)])
    v = P._vnoise(x, y, 0.16, 5.0)
    off = np.maximum(np.maximum(np.abs(x) - 45, y - 45), 0.0)               # thinning out away from the site
    ok = (v > 0.12) & ~keep_out(x, y) & (rng.random(len(x)) < np.exp(-off / 42.0) * 1.0)
    x, y = x[ok], y[ok]
    LP.scatter("prairie_grass", col, protos, np.stack([x, y, np.full(len(x), -0.06)], 1), rng.uniform(0.45, 1.15, len(x)) * (0.6 + 0.7 * v[ok]))
    bark = TP.mat_wood("pine_bark", (0.070, 0.045, 0.032), rough=0.95)
    needle = add_air(TP.mat_leaf("pine_needle", (0.010, 0.022, 0.011), (0.034, 0.050, 0.022)))
    near = [TP.pine(col, f"ponderosa_{k}", 31 + k, bark, needle, 9.0 + 2.0 * k, whorls=40, width=0.24) for k in range(3)]
    spots = [(-50, 32, 1.0), (-55, 24, 0.8), (-47, 41, 1.2), (-58, 45, 1.05), (-38, 47, 0.9), (-66, 36, 1.2), (58, 34, 0.9), (66, 47, 1.1), (73, 30, 0.8), (26, 60, 1.0), (33, 66, 1.2), (4, 74, 1.0), (-14, 66, 0.85), (-72, 10, 1.0), (84, 62, 1.2)]
    r = random.Random(3)
    for i, (a, b, k) in enumerate(spots):
        t = near[i % 3]
        if i < 3:
            t.location, t.scale, t.rotation_euler = (a, b, -0.1), (k,) * 3, (0, 0, r.uniform(0, 6))
        else:
            TP.copy_tree(col, t, (a, b, -0.1), k, r.uniform(0, 6))
    far = []
    for k in range(2):
        t = TP.pine(col, f"far_pine_{k}", 51 + k, bark, needle, 11.0, whorls=14, width=0.30)
        far.append(t)
    # join trunk and needles of each far pine so it instances as one object
    done = []
    for t in far:
        nl = t.children[0]
        with bpy.context.temp_override(active_object=t, selected_editable_objects=[t, nl], object=t):
            bpy.ops.object.join()
        done.append(t)
    x, y = rng.uniform(-3600, 3600, 26000), 1000 + 2300 * rng.random(26000) ** 1.3
    d = P._vnoise(x, y, 1 / 300.0, 9.0) * 0.6 + P._vnoise(x, y, 1 / 90.0, 2.0) * 0.4
    ok = d > 0.53
    x, y = x[ok], y[ok]
    x2, y2 = rng.uniform(-900, 900, 260), rng.uniform(150, 1000, 260)
    ok2 = P._vnoise(x2, y2, 1 / 160.0, 6.0) > 0.60
    x, y = np.concatenate([x, x2[ok2]]), np.concatenate([y, y2[ok2]])
    z = np.where(y > 900, np.maximum(land_z(x, y), -0.1), -0.1) - 0.3
    LP.scatter("hill_pines", col, done, np.stack([x, y, z], 1), rng.uniform(0.7, 1.5, len(x)))


# ------------------------------------------------------------------ materials


def mat_dish(name="dish_white", f=4.9, x0=1.5):
    """White reflector panels: thin dark joints on rings and sectors, a hair of tone from panel to panel, rain streaks."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.42)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    r = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", s["Y"], s["Y"]), nd.math("MULTIPLY", s["Z"], s["Z"])))
    a = nd.math("ADD", nd.math("DIVIDE", nd.math("ARCTAN2", s["Y"], s["Z"]), 2 * math.pi), 0.5)
    outer = nd.math("GREATER_THAN", r, 3.05)
    secs = nd.mixf(outer, 12.0, 24.0)
    sec = nd.math("MULTIPLY", a, secs)
    fr = nd.math("FRACT", sec)
    edge = nd.math("MULTIPLY", nd.math("MINIMUM", fr, nd.math("SUBTRACT", 1.0, fr)), nd.math("DIVIDE", nd.math("MULTIPLY", r, 2 * math.pi), secs))
    ringn, ds = 0.0, edge
    for q in (1.15, 3.05, 4.85):
        ringn = nd.math("ADD", ringn, nd.math("GREATER_THAN", r, q))
        ds = nd.math("MINIMUM", ds, nd.math("ABSOLUTE", nd.math("SUBTRACT", r, q)))
    joint = nd.math("SUBTRACT", 1.0, smooth(nd, ds, 0.006, 0.020))
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    cv = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("FLOOR", sec), cv.inputs[0]), nd.l.new(ringn, cv.inputs[1])
    nd.l.new(cv.outputs[0], wn.inputs["Vector"])
    base = nd.mix(wn.outputs["Value"], rgba(0.62, 0.63, 0.63), rgba(0.72, 0.72, 0.71))
    dirt = nd.noise(0.7, 7.0, 0.65, co)
    base = nd.mix(nd.math("MULTIPLY", smooth(nd, dirt, 0.48, 0.78), 0.40), base, rgba(0.40, 0.375, 0.33))
    streak = nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (0.4, 5.0, 0.35)))
    base = nd.mix(nd.math("MULTIPLY", smooth(nd, streak, 0.55, 0.80), 0.28), base, rgba(0.36, 0.33, 0.29))
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", joint, 0.8), base, gray(0.09)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.38, nd.math("MULTIPLY", dirt, 0.25)))
    nd.set(bsdf, "Normal", nd.bump(joint, strength=0.5, distance=-0.01))
    return mat


def mat_wall(name="precast", c=(0.36, 0.315, 0.25)):
    """Precast panels, 3.1 m wide: joints, a rougher base band, rain streaks from the top."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.88)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    u = nd.math("ADD", s["X"], s["Y"])
    fr = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", u, 100 * 3.1 + 24.65 - 5.85), 3.1))
    j = nd.math("LESS_THAN", nd.math("MULTIPLY", nd.math("MINIMUM", fr, nd.math("SUBTRACT", 1.0, fr)), 3.1), 0.010)
    j = nd.math("MAXIMUM", j, nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", s["Z"], 0.62)), 0.010))
    big, fine = nd.noise(0.5, 7.0, 0.65, co), nd.noise(55.0, 4.0, 0.7, co)
    streak = nd.math("MULTIPLY", smooth(nd, nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (2.6, 2.6, 0.16))), 0.50, 0.78), smooth(nd, s["Z"], 1.0, 4.6))
    b = nd.mix(big, rgba(*[k * 0.82 for k in c]), rgba(*[k * 1.12 for k in c]))
    b = nd.mix(nd.math("MULTIPLY", fine, 0.25), b, rgba(*[k * 0.6 for k in c]))
    b = nd.mix(nd.math("MULTIPLY", streak, 0.50), b, rgba(*[k * 0.42 for k in c]))
    b = nd.mix(nd.math("MULTIPLY", nd.math("LESS_THAN", s["Z"], 0.62), 0.55), b, rgba(0.13, 0.115, 0.10))
    nd.set(bsdf, "Base Color", nd.mix(j, b, gray(0.035)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("SUBTRACT", nd.math("MULTIPLY", fine, 0.3), j), strength=0.35, distance=0.008))
    return mat


def mat_pane(name="pane"):
    """Window glass that lets light through: a clear pane with a mirror on it that grows at a glance."""
    mat, nd, out = bare(name)
    fr = nd.new("ShaderNodeFresnel", inputs={"IOR": 1.62})
    tr = nd.new("ShaderNodeBsdfTransparent", inputs={"Color": rgba(0.80, 0.86, 0.85)})
    gl = nd.new("ShaderNodeBsdfGlossy", inputs={"Color": gray(0.95), "Roughness": 0.015})
    nd.set(gl, "Normal", nd.bump(nd.noise(0.7, 2.0, 0.5, e2f.object_coords(nd)), strength=0.05, distance=0.05))
    mx = nd.new("ShaderNodeMixShader")
    k = nd.math("MULTIPLY", fr.outputs[0], nd.math("SUBTRACT", 1.0, nd.new("ShaderNodeLightPath").outputs["Is Shadow Ray"]))
    nd.l.new(k, mx.inputs[0]), nd.l.new(tr.outputs[0], mx.inputs[1]), nd.l.new(gl.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


def mat_lit(name, color, strength, control, base=0.3, light=False):
    """A lamp face that follows a control; light=True lets it light the room for real."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.35, **{"Base Color": rgba(*[base * (0.4 + 0.6 * c) for c in color]), "Emission Color": rgba(*color)})
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", ctl(nd, control), strength))
    mat.cycles.emission_sampling = "FRONT_BACK" if light else "NONE"
    return mat


def mat_asphalt(name="lot_asphalt"):
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    big, mid, fine = nd.noise(0.13, 6.0, 0.6, co), nd.noise(1.1, 6.0, 0.65, co), nd.noise(70.0, 4.0, 0.75, co)
    c = nd.mix(big, gray(0.045), gray(0.085))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.55, 0.75), 0.5), c, gray(0.17))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, mid, 0.60, 0.72), 0.5), c, gray(0.028))
    vo = nd.new("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", inputs={"Scale": 0.16})
    warp = nd.new("ShaderNodeVectorMath", operation="ADD")
    sc = nd.new("ShaderNodeVectorMath", operation="SCALE", inputs={"Scale": 2.6})
    nd.l.new(nd.noise(0.6, 5.0, 0.6, co, out="Color"), sc.inputs[0])
    nd.l.new(co, warp.inputs[0]), nd.l.new(sc.outputs[0], warp.inputs[1])
    nd.l.new(warp.outputs[0], vo.inputs["Vector"])
    crack = nd.math("LESS_THAN", vo.outputs["Distance"], 0.0035)       # tar-filled cracks
    nd.set(bsdf, "Base Color", nd.mix(crack, c, gray(0.012)))
    nd.set(bsdf, "Roughness", nd.mixf(crack, nd.math("ADD", 0.62, nd.math("MULTIPLY", mid, 0.3)), 0.58))
    nd.set(bsdf, "Normal", nd.bump(fine, strength=0.3, distance=0.006))
    return mat


# ------------------------------------------------------------------ the dish

FOCAL, VERTEX, RADIUS, AXIS_Z = 4.9, 1.5, 6.5, 8.7


def par(r):
    return VERTEX + r * r / (4 * FOCAL)


def dish(col, loc):
    """A 13 m dish on its pedestal. Returns the empties: root, az (turns about Z), el (turns about Y), feed (the focus)."""
    root = e2f.empty("dish", loc, col)
    az = e2f.empty("dish_az", (0, 0, 0), col)
    az.parent = root
    el = e2f.empty("dish_el", (0, 0, AXIS_Z), col)
    el.parent = az
    white = P.mat_steel("dish_paint", (0.56, 0.57, 0.57), rough=0.48, metallic=0.0, rust=0.10)
    grayp = P.mat_steel("dish_gray", (0.30, 0.315, 0.32), rough=0.5, metallic=0.1, rust=0.18)
    dark = e2f.mat_plain("dish_dark", (0.03, 0.031, 0.033), rough=0.5)
    conc = Y.M("conc")
    mats = [white, grayp, dark, Y.M("galv"), conc]
    # ---- fixed: plinth, tower, door, ladder, gallery
    g = P.Geo()
    g.tube((0, 0, -0.3), (0, 0, 0.55), 3.3, 4, 8)
    g.tube((0, 0, 0.55), (0, 0, 0.72), 2.45, 1, 56)
    for k in range(36):
        t = 2 * math.pi * k / 36
        g.tube((2.26 * math.cos(t), 2.26 * math.sin(t), 0.72), (2.26 * math.cos(t), 2.26 * math.sin(t), 0.84), 0.045, 3, 6)
    g.tube((0, 0, 0.72), (0, 0, 5.0), 1.95, 0, 56, r2=1.50)
    g.tube((0, 0, 2.85), (0, 0, 2.97), 1.80, 0, 56)
    g.tube((0, 0, 4.92), (0, 0, 5.06), 1.78, 1, 56)
    g.finish("dish_tower", col, mats, smooth=True, parent=root)
    g = P.Geo()
    ya = -2.02
    g.box((0.0, ya + 0.12, 1.86), (1.04, 0.24, 2.16), 1)                 # the door in the tower, with a step
    g.box((0.0, ya - 0.012, 1.84), (0.84, 0.03, 1.96), 0)
    g.box((0.33, ya - 0.05, 1.80), (0.05, 0.05, 0.16), 2)
    for i in range(3):
        g.box((0.0, -2.75 - 0.30 * i, 0.62 - 0.19 * i), (1.3, 0.34, 0.06), 3)
    for x, w, h in ((-1.25, 0.8, 1.7), (1.45, 1.0, 1.35)):
        g.box((x, -2.55, 0.57 + h / 2), (w, 0.5, h), 1)
        g.box((x, -2.81, 0.57 + h / 2), (w - 0.10, 0.03, h - 0.12), 0)
    g.pipe([(1.45, -2.4, 1.9), (1.45, -1.70, 2.2), (1.30, -1.38, 4.9)], 0.05, 3, 8)
    g.pipe([(1.62, -2.4, 1.9), (1.62, -1.55, 2.2), (1.45, -1.25, 4.9)], 0.035, 2, 8)
    for a0 in (math.radians(200),):                                       # ladder with a cage
        d = Vector((math.cos(a0), math.sin(a0), 0))
        t = Vector((-d.y, d.x, 0))
        for sg in (-1, 1):
            g.tube(d * 2.18 + t * 0.21 * sg + Vector((0, 0, 0.6)), d * 2.18 + t * 0.21 * sg + Vector((0, 0, 6.1)), 0.022, 3, 8)
        for i in range(18):
            z = Vector((0, 0, 0.85 + 0.28 * i))
            g.tube(d * 2.18 - t * 0.21 + z, d * 2.18 + t * 0.21 + z, 0.014, 3, 6)
        for i in range(5):
            z = 2.7 + 0.75 * i
            pts = [d * (2.18 + 0.72 * math.sin(math.pi * q / 8)) + t * 0.36 * -math.cos(math.pi * q / 8) + Vector((0, 0, z)) for q in range(9)]
            g.pipe(pts, 0.012, 3, 5)
    g.ring((0, 0), 1.45, 2.85, 5.06, 5.10, 3, 48)
    g.ring((0, 0), 2.80, 2.88, 5.00, 5.14, 1, 48)
    for k in range(12):
        t = 2 * math.pi * k / 12
        c, s = math.cos(t), math.sin(t)
        g.beam((1.55 * c, 1.55 * s, 4.45), (2.75 * c, 2.75 * s, 5.02), 0.07, 1)
    pts = [(2.82 * math.cos(2 * math.pi * k / 24), 2.82 * math.sin(2 * math.pi * k / 24), 5.10) for k in range(25)]
    for q in (1.08, 0.56):
        g.pipe([(x, y, z + q) for x, y, z in pts], 0.022, 3, 6)
    for x, y, z in pts[:-1]:
        g.tube((x, y, z), (x, y, z + 1.08), 0.022, 3, 6)
    g.finish("dish_tower_parts", col, mats, smooth=True, parent=root)
    # ---- turns in azimuth: bearing, turntable, yoke, drives
    g = P.Geo()
    g.tube((0, 0, 5.12), (0, 0, 5.50), 1.42, 2, 56)
    g.tube((0, 0, 5.50), (0, 0, 5.92), 1.72, 1, 56)
    g.box((-0.15, 0, 6.12), (2.5, 4.5, 0.42), 0)
    g.finish("dish_turntable", col, mats, smooth=True, parent=az)
    for sg in (-1, 1):
        o = e2f.prism(f"dish_yoke_{sg}", [(1.0, 6.25), (-1.0, 6.25), (-0.52, AXIS_Z + 0.35), (-0.30, AXIS_Z + 0.58), (0.30, AXIS_Z + 0.58), (0.52, AXIS_Z + 0.35)], -0.24, 0.24, col, white, bevel=0.03)
        o.rotation_euler = (0, 0, math.radians(90))                       # its outline's y becomes -x
        o.location = (0, sg * 2.0, 0)
        o.parent = az
    g = P.Geo()
    for sg in (-1, 1):
        g.tube((0, sg * 1.70, AXIS_Z), (0, sg * 2.42, AXIS_Z), 0.40, 1, 32)
        g.tube((0, sg * 2.40, AXIS_Z), (0, sg * 2.50, AXIS_Z), 0.30, 2, 32)
        for q in (6.9, 7.6):
            g.box((0, sg * 2.255, q), (0.75 - 0.25 * (q - 6.9), 0.03, 0.42), 1)
    g.box((-1.55, 0.0, 6.62), (0.9, 1.5, 0.85), 1)                         # drive cabinet on the back of the turntable
    g.box((-2.01, 0.0, 6.62), (0.03, 1.36, 0.70), 0)
    g.tube((0.62, 0.55, 6.33), (0.62, 0.55, 7.15), 0.17, 2, 20)
    g.tube((0.62, -0.55, 6.33), (0.62, -0.55, 7.0), 0.15, 2, 20)
    g.pipe([(-1.3, 0.9, 6.4), (-0.6, 1.62, 6.6), (-0.3, 1.70, 8.2)], 0.04, 2, 8)
    g.finish("dish_yoke_parts", col, mats, smooth=True, parent=az)
    # ---- turns in elevation: reflector, ribs, hub, counterweights, gear, feed
    n = 26
    prof = [(par(RADIUS * i / n), RADIUS * i / n) for i in range(n + 1)] + [(par(RADIUS * i / n) - 0.05, RADIUS * i / n) for i in range(n, -1, -1)]
    dm = mat_dish(f=FOCAL, x0=VERTEX)
    refl = e2f.lathe("dish_reflector", prof, 144, col, [dm, white], edge_mats=[0] * n + [1] * (n + 2), smooth_angle=50)
    refl.parent = el
    g = P.Geo()
    R = lambda x, r, t: (x, r * math.sin(t), r * math.cos(t))
    rs = [1.35, 2.35, 3.35, 4.35, 5.35, 6.42]
    dep = lambda r: 0.98 - 0.80 * (r - 1.35) / 5.07
    N = 24
    for k in range(N):
        t, t2 = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N
        up = [R(par(r) - 0.09, r, t) for r in rs]
        lo = [R(par(r) - 0.09 - dep(r), r, t) for r in rs]
        for i in range(len(rs) - 1):
            g.beam(up[i], up[i + 1], 0.060, 0)
            g.beam(lo[i], lo[i + 1], 0.070, 0)
            g.beam(lo[i], up[i + 1], 0.042, 0)
        for i in range(len(rs)):
            g.beam(lo[i], up[i], 0.042, 0)
            r = rs[i]
            g.beam(lo[i], R(par(r) - 0.09 - dep(r), r, t2), 0.045, 0)
            if i % 2 == 1:
                g.beam(up[i], R(par(r) - 0.09, r, t2), 0.045, 0)
        for i in (1, 3):
            g.beam(lo[i], R(par(rs[i + 1]) - 0.09 - dep(rs[i + 1]), rs[i + 1], t2), 0.030, 0)
    rim = [R(par(RADIUS) - 0.03, RADIUS + 0.03, 2 * math.pi * k / 96) for k in range(97)]
    g.pipe(rim, 0.055, 0, 8)
    g.finish("dish_ribs", col, mats, smooth=True, parent=el)
    g = P.Geo()
    g.tube((0.18, 0, 0), (1.42, 0, 0), 1.35, 0, 48)
    g.tube((0.10, 0, 0), (0.18, 0, 0), 1.48, 1, 48)
    g.tube((0, -1.72, 0), (0, 1.72, 0), 0.46, 1, 32)
    g.box((-0.10, 0, 0), (0.9, 2.3, 1.3), 0)
    for sg in (-1, 1):                                                     # counterweights on two arms
        g.beam((0.3, sg * 1.15, 0.15), (-2.25, sg * 1.15, 0.35), 0.26, 0, h=0.42)
        g.box((-2.45, sg * 1.15, 0.36), (0.75, 0.62, 1.25), 1)
        g.box((-2.45, sg * 1.15, 0.36), (0.79, 0.10, 1.29), 2)
    g.beam((-2.15, -1.15, 0.35), (-2.15, 1.15, 0.35), 0.16, 0)
    m = 30                                                                 # the elevation gear: a toothed arc under the axis
    A = [math.radians(178 + 108 * i / m) for i in range(m + 1)]
    for i in range(m):
        c0, s0, c1, s1 = math.cos(A[i]), math.sin(A[i]), math.cos(A[i + 1]), math.sin(A[i + 1])
        v = [(q * c, y, q * s) for y in (-0.09, 0.09) for q, c, s in ((1.62, c0, s0), (1.95, c0, s0), (1.95, c1, s1), (1.62, c1, s1))]
        g.add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 1)
        for q in (0.25, 0.75):
            t = A[i] + (A[i + 1] - A[i]) * q
            g.box((1.99 * math.cos(t), 0, 1.99 * math.sin(t)), (0.05, 0.16, 0.05), 2)
    for i in (0, m // 2, m):
        g.beam((0, 0, 0), (1.7 * math.cos(A[i]), 0, 1.7 * math.sin(A[i])), 0.12, 1)
    # feed legs and the feed itself at the focus, looking back into the bowl
    fx = VERTEX + FOCAL
    for k in range(4):
        t = math.radians(45 + 90 * k)
        g.tube(R(par(4.25), 4.25, t), R(fx + 0.12, 0.30, t), 0.060, 0, 12, r2=0.045)
        g.tube(R(par(4.25) - 0.02, 4.25, t), R(par(4.25) + 0.10, 4.22, t), 0.13, 1, 12)
    g.tube((fx + 0.02, 0, 0), (fx + 0.75, 0, 0), 0.34, 0, 32)
    g.tube((fx + 0.75, 0, 0), (fx + 0.82, 0, 0), 0.37, 1, 32)
    g.tube((fx - 0.02, 0, 0), (fx + 0.06, 0, 0), 0.40, 1, 32)
    g.tube((fx - 0.42, 0, 0), (fx - 0.02, 0, 0), 0.30, 1, 32, r2=0.18, caps=False)
    tt = math.radians(45)
    g.pipe([R(fx + 0.3, 0.34, tt), R(fx + 0.02, 0.45, tt), R(par(4.1) + 0.12, 4.15, tt)], 0.022, 2, 6)
    g.finish("dish_hub", col, mats, smooth=True, parent=el)
    feed = e2f.empty("dish_feed", (fx + 0.82, 0, 0), col)
    feed.parent = el
    # the feed lit: two rings and the horn's mouth, a soft bloom, and light falling into the bowl
    mat, nd, bsdf = e2f.material("feed_glow", Roughness=0.3, **{"Base Color": rgba(0.10, 0.12, 0.13)})
    nd.set(bsdf, "Emission Color", signal_color(nd))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", ctl(nd, "feed"), 5.0))
    mat.cycles.emission_sampling = "NONE"
    g = P.Geo()
    for x in (fx + 0.20, fx + 0.52):
        g.tube((x, 0, 0), (x + 0.09, 0, 0), 0.352, 0, 32)
    g.tube((fx - 0.36, 0, 0), (fx - 0.34, 0, 0), 0.27, 0, 32)
    g.tube((fx + 0.815, 0, 0), (fx + 0.835, 0, 0), 0.26, 0, 32)
    g.finish("feed_rings", col, [mat], smooth=True, parent=el)
    mat, nd, out = bare("feed_bloom")
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"]
    c = nd.math("SUBTRACT", 1.0, lw, clamp=True)                             # 1 in the middle, 0 at the edge of the ball
    rr = nd.math("SQRT", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", c, c), clamp=True))
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("EXPONENT", nd.math("MULTIPLY", rr, -4.6)), c), nd.math("MULTIPLY", ctl(nd, "feed"), 0.62))
    glow(nd, out, signal_color(nd), 1.5, k)
    b = P.Geo()
    b.ball((fx + 0.45, 0, 0), 2.6, 0, 48)
    bo = ghost(b.finish("feed_bloom", col, [mat], smooth=True, parent=el, angle=180))
    lamp(col, "feed_light", "POINT", (fx - 0.75, 0, 0), 420.0, (0.55, 0.80, 1.0), "feed", radius=0.25, parent=el)
    return {"root": root, "az": az, "el": el, "feed": feed, "reflector": refl, "bloom": bo}


# ------------------------------------------------------------------ the upload beam

BEAM_LEN = 1500.0


def beam(col, feed):
    """The beam (core and soft sheath) along the feed's +X, and the packets riding it."""
    pts = np.array([[x, 0, 0] for x in np.concatenate([[0.0], np.geomspace(0.6, BEAM_LEN, 60)])])
    d = pts[:, 0]

    def mask(nd):
        x = P._sep(nd, e2f.object_coords(nd))["X"]
        f = ctl(nd, "front")
        edge = nd.math("SUBTRACT", 1.0, smooth(nd, nd.math("DIVIDE", x, nd.math("ADD", f, 0.02)), 0.86, 1.0))
        far = nd.math("EXPONENT", nd.math("DIVIDE", x, -700.0))
        return x, nd.math("MULTIPLY", nd.math("MULTIPLY", edge, nd.math("GREATER_THAN", f, 0.01)), nd.math("MULTIPLY", far, ctl(nd, "beam"), clamp=True))

    v, f, _ = LP.tube_np(pts, 0.032 + 0.00045 * d, 12)
    mat, nd, out = bare("beam_core")
    _, k = mask(nd)
    glow(nd, out, nd.mix(0.22, signal_color(nd), nd.mix(ctl(nd, "amber"), gray(1), rgba(1.0, 0.62, 0.20))), 2.0, k)
    core = ghost(LP.mesh_np("beam_core", v, f, col, [mat]))
    v, f, _ = LP.tube_np(pts, 0.34 + 0.0040 * d, 32)
    mat, nd, out = bare("beam_sheath")
    _, k = mask(nd)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"]
    k = nd.math("MULTIPLY", k, nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", 1.0, lw, clamp=True), 6.0), 0.36))
    glow(nd, out, signal_color(nd), 1.2, k)
    sheath = ghost(LP.mesh_np("beam_sheath", v, f, col, [mat]))
    # packets: small bright blocks, evenly spaced, moved along the beam by the Value node "phase" (meters)
    mat, nd, out = bare("beam_packets")
    x, k = mask(nd)
    k = nd.math("MULTIPLY", k, smooth(nd, x, 0.0, 1.5))
    lay = nd.new("ShaderNodeNewGeometry").outputs["Normal"]
    shade = nd.math("ADD", 0.75, nd.math("MULTIPLY", nd.math("ABSOLUTE", P._sep(nd, lay)["Z"]), 0.5))
    glow(nd, out, nd.mix(0.75, signal_color(nd), nd.mix(ctl(nd, "amber"), gray(1), rgba(1.0, 0.55, 0.12))), nd.math("MULTIPLY", shade, 4.2), k)
    me = bpy.data.meshes.new("packets")
    N, gap = 130, 2.3
    me.from_pydata([(i * gap, 0, 0) for i in range(N)], [], [])
    po = e2f.link(bpy.data.objects.new("beam_packets", me), col)
    ng = bpy.data.node_groups.new("station_packets", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(ng)
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    ph = LP.value(nd, "phase", 0.0)
    px = P._sep(nd, nd.new("GeometryNodeInputPosition").outputs[0])["X"]
    x = nd.math("FLOORED_MODULO", nd.math("ADD", px, ph), N * gap)
    # farther up they stand farther apart, so they stay separate in perspective
    x2 = nd.math("ADD", x, nd.math("MULTIPLY", nd.math("MULTIPLY", x, x), 0.006))
    cx = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(x2, cx.inputs[0])
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(gi.outputs[0], sp.inputs["Geometry"]), nd.l.new(cx.outputs[0], sp.inputs["Position"])
    cu = nd.new("GeometryNodeMeshCube")
    cu.inputs["Size"].default_value = (1.35, 0.9, 0.9)
    ip = nd.new("GeometryNodeInstanceOnPoints")
    nd.l.new(sp.outputs[0], ip.inputs["Points"]), nd.l.new(cu.outputs[0], ip.inputs["Instance"])
    sz = nd.new("ShaderNodeCombineXYZ")
    k = nd.math("ADD", 0.27, nd.math("MULTIPLY", x2, 0.0038))
    for i in range(3):
        nd.l.new(k, sz.inputs[i])
    nd.l.new(sz.outputs[0], ip.inputs["Scale"])
    rl = nd.new("GeometryNodeRealizeInstances")
    nd.l.new(ip.outputs[0], rl.inputs[0])
    sm = nd.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = mat
    nd.l.new(rl.outputs[0], sm.inputs["Geometry"]), nd.l.new(sm.outputs[0], go.inputs[0])
    po.modifiers.new("packets", "NODES").node_group = ng
    ghost(po)
    for o in (core, sheath, po):
        o.parent = feed
    return core, sheath, po, ng.nodes["phase"].outputs[0]


# ------------------------------------------------------------------ the threads

THREAD_LEN = 1100.0


def threads(col, end, count=31, seed=6):
    """Thin lines out of the sky down to one point on the roof, one for each satellite."""
    rng = np.random.default_rng(seed)
    V, F, D, U, base = [], [], [], [], 0
    d = np.concatenate([[0.0], np.geomspace(0.8, THREAD_LEN, 34)])
    for i in range(count):
        a = math.radians(90 + 84 * (2 * (i + 0.5) / count - 1) + rng.uniform(-3, 3))      # spread over the mountain side
        e = math.radians(20 + 46 * ((i * 0.618) % 1.0))
        q = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
        v, f, s = LP.tube_np(np.asarray(end)[None] + d[:, None] * q[None], 0.012 + 0.00042 * d + 0.00010 * 60, 6)
        V.append(v), F.append(f + base), D.append(s), U.append(np.full(len(v), rng.random()))
        base += len(v)
    mat, nd, out = bare("thread_light")
    s, u = LP.attr(nd, "d"), LP.attr(nd, "u")
    tf = nd.math("SUBTRACT", nd.math("MULTIPLY", ctl(nd, "thread_front"), 1.25), nd.math("MULTIPLY", u, 0.25))       # they come down not quite together
    # eased along the length so the last meters over the roof are seen, not flashed through
    away = nd.math("POWER", nd.math("SUBTRACT", 1.0, tf, clamp=True), 2.6)
    come = smooth(nd, nd.math("SUBTRACT", s, nd.math("MULTIPLY", away, THREAD_LEN)), 0.0, 0.6)
    far = nd.math("EXPONENT", nd.math("DIVIDE", s, -420.0))
    on = nd.math("MULTIPLY", nd.math("MULTIPLY", come, far), ctl(nd, "threads"))
    fr = nd.math("FRACT", nd.math("ADD", nd.math("ADD", nd.math("MULTIPLY", nd.math("LOGARITHM", nd.math("ADD", s, 4.0), math.e), 0.95), ctl(nd, "thread_flow")), u))
    bead = nd.math("MULTIPLY", smooth(nd, fr, 0.90, 0.975), smooth(nd, fr, 1.0, 0.985))
    glow(nd, out, nd.mix(bead, rgba(0.50, 0.74, 1.0), gray(1.0)), nd.math("ADD", 0.95, nd.math("MULTIPLY", bead, 3.2)), nd.math("MULTIPLY", on, nd.math("ADD", 0.50, nd.math("MULTIPLY", bead, 0.5))))
    return ghost(LP.mesh_np("threads", np.concatenate(V), np.concatenate(F), col, [mat], {"d": np.concatenate(D), "u": np.concatenate(U)}))
