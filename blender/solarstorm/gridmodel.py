"""Solar Superstorm (video 16, photoreal remake): set TABLE, the model power grid (shots 36-38, 40, 78, 79, 103, 128).

An architect's-model diorama (1.2 x 0.6 m) on New Glenn's bright model table (used unchanged): plants at the -X end,
three long lines on lattice towers, a substation with a transformer at each end of them, a town at +X, a river and
roads, an old telegraph line along the front edge, and two rock slices on stands beside the board.

    "$B" -b --factory-startup -P blender/solarstorm/gridmodel.py -- out/solarstorm/r3d/sets/gridmodel/grid.blend --state GRID
  States: GRID CONES EXTRA GAUGES OPEN RIBBONS TELEGRAPH_EDGE ROCKS (one camera per frame, see VIEWS).
  `--state ALL` puts every view in one file and keys each state on its frame (used for the stills sheet).

In a chapter file:
    import table, gridmodel as gm
    G = gm.build_gridmodel("GRID")            # builds the room and everything; the state only sets what shows
    cam = table.camera("cam", *gm.view("board"))        # (target, az, dist, height, lens, fstop); names in VIEWS
Every function below takes frame=None (set now) or a frame number (key it there; call twice to animate):
    gm.value(G, name, v, frame)   name in "extra" (0..1 the two extra plants: lit windows + steam), "town" (0..1 town
                                  windows), "ground_current" (0..1 gold glow creeping from the middle of each line to
                                  the blockers), "ac" (0..1 blue sine ribbon draws itself along the front line, -X to
                                  +X), "ac_phase" (any number: the bright band running along it, 1 = one wavelength),
                                  "dc" (0..1 flat gold ribbon rises from the ground and fades in)
    gm.cones(G, t, frame)         0 = standing, 1 = lifted up and away (hidden)
    gm.show(G, part, on, frame)   part in "cones", "gauges", "blockers", "ribbons", "rocks", "telegraph"
    gm.load(G, i, v, frame)       gauge of line i (0 front, 1 middle, 2 back), v 0..1 (0.35 comfortable, 0.85 high)
    gm.open_line(G, i, t, frame)  0 = live (copper wires with a faint glow) .. 1 = gray, switch blades swung open at
                                  both ends (gap of 24 mm)
  Key values with a linear or eased pair, e.g. gm.open_line(G, 0, 0, 30); gm.open_line(G, 0, 1, 60).
  For a slow ramp of cones/open_line between two keys the intermediate positions interpolate correctly.

Coordinates (m, table top z = 0, land surface z = LAND = 0.022): lines run along X at y = LINE_Y = (-0.10, 0.035,
0.165), wires about z = 0.085, from x = -0.27 to 0.27; substations at x = -+0.31; town x 0.40..0.58; plants x
-0.58..-0.36; telegraph along y = -0.262; rocks at (0.79, -0.17) and (0.99, -0.17).
No printed words anywhere (the paper tags on the rocks are blank).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "lib"), os.path.join(HERE, "..", "newglenn")):
    sys.path.insert(0, os.path.abspath(_p))
import e2f  # noqa: E402
import table  # noqa: E402
import table_models as tm  # noqa: E402
from pad import bars, lattice, vlathe  # noqa: E402

rad = math.radians
LAND = 0.022
LINE_Y = (-0.10, 0.035, 0.165)
TOWER_X = (-0.165, -0.065, 0.035, 0.170)
TOWER_H = 0.068
SW_X, BUS_X, XF_X, XF_Y = 0.228, 0.268, 0.322, 0.035
BLOCK_X, BLOCK_Y = 0.300, -0.062
GAUGE_X = (-0.115, -0.015, 0.105)
ROOM = dict(lamp=False, fill=1.0, rim=1.2, soft=0.7, back=("jars", "cup", "books", "rolls"), front=False)

# water, flat pads
RIVER_W = 0.017


def river_x(y):
    return 0.100 + 0.024 * math.sin(11.0 * y + 0.8) + 0.006 * math.sin(31.0 * y)


PADS = [(-0.31, 0.033, 0.062, 0.175), (0.31, 0.033, 0.062, 0.175),          # substations (cx, cy, hx, hy)
        (-0.475, 0.185, 0.095, 0.070), (-0.480, 0.040, 0.095, 0.058), (-0.505, -0.120, 0.070, 0.052),
        (-0.385, -0.185, 0.062, 0.045), (0.490, 0.020, 0.100, 0.215)]


def _pad_mask(x, y):
    m = 0.0
    for i, (cx, cy, hx, hy) in enumerate(PADS):
        d = max(abs(x - cx) - hx, abs(y - cy) - hy)
        m = max(m, (0.55 if i == 6 else 1.0) * (1.0 - tm.smoothstep(-0.006, 0.006, d)))
    return m


def height(x, y):
    hills = 0.030 * tm.smoothstep(0.215, 0.295, y) * (0.55 + 0.9 * max(0.0, noise.noise(Vector((x * 9, y * 9, 2.0))) + 0.35))
    d = abs(x - river_x(y))
    hills *= tm.smoothstep(RIVER_W * 1.2, RIVER_W * 3.0, d)
    dip = 0.012 * (1.0 - tm.smoothstep(RIVER_W * 0.7, RIVER_W * 1.6, d))
    bumps = 0.0012 * tm.fbm(x * 18, y * 18, 5.0) * (1.0 - _pad_mask(x, y))
    return LAND + hills + bumps - dip


# ----------------------------------------------------------------------------- materials


def _value_node(nd, name, v):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def _land_mat():
    mat, nd, bsdf = e2f.material("grid_land", Roughness=0.95)
    co = e2f.object_coords(nd)
    r, g, b = tm.mat_mask_nodes(nd)
    n1 = nd.noise(14.0, 5.0, 0.6, co)
    n2 = nd.noise(120.0, 5.0, 0.65, co)
    n3 = nd.noise(600.0, 3.0, 0.6, co)
    n = nd.math("ADD", nd.math("MULTIPLY", n1, 0.45), nd.math("ADD", nd.math("MULTIPLY", n2, 0.35), nd.math("MULTIPLY", n3, 0.20)))
    green = nd.ramp(n, [(0.36, e2f.rgba(0.030, 0.062, 0.014)), (0.47, e2f.rgba(0.070, 0.125, 0.028)), (0.56, e2f.rgba(0.135, 0.180, 0.045)), (0.66, e2f.rgba(0.250, 0.230, 0.095))])
    gravel = nd.ramp(n3, [(0.38, e2f.gray(0.17)), (0.52, e2f.gray(0.28)), (0.66, e2f.gray(0.40))])
    col = nd.mix(g, green, gravel)
    col = nd.mix(r, col, nd.mix(n3, e2f.rgba(0.22, 0.17, 0.10), e2f.rgba(0.36, 0.30, 0.19)))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", n2, n3), strength=0.55, distance=0.0012))
    return mat


def _water_mat():
    mat, nd, bsdf = e2f.material("grid_water", Roughness=0.08, **{"Coat Weight": 0.3, "Specular IOR Level": 0.3, "Base Color": e2f.rgba(0.015, 0.085, 0.120)})
    co = e2f.object_coords(nd)
    nd.set(bsdf, "Normal", nd.bump(nd.noise(260.0, 3.0, 0.6, co), strength=0.18, distance=0.0008))
    return mat


def _window_mat(name, value_name, color=(1.0, 0.66, 0.30), strength=5.0, dark=(0.030, 0.045, 0.065)):
    """Glass that lights up with the Value node `value_name`; each object (window) gets its own brightness."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.12, **{"Base Color": e2f.rgba(*dark), "Emission Color": e2f.rgba(*color)})
    v = _value_node(nd, value_name, 1.0)
    oi = nd.new("ShaderNodeObjectInfo")
    k = nd.math("ADD", 0.45, nd.math("MULTIPLY", oi.outputs["Random"], 0.75))
    on = nd.math("GREATER_THAN", nd.math("ADD", v, -0.001), nd.math("MULTIPLY", oi.outputs["Random"], 0.6))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", on, v), nd.math("MULTIPLY", k, strength)))
    return mat


def _steam_mat(name, value_name=None, density=260.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    sep = nd.new("ShaderNodeSeparateXYZ")
    co = e2f.object_coords(nd)          # a unit cube: -0.5..0.5
    nd.l.new(co, sep.inputs[0])
    h = nd.math("ADD", sep.outputs["Z"], 0.5)
    dx = nd.math("SUBTRACT", sep.outputs["X"], nd.math("SUBTRACT", nd.math("MULTIPLY", h, 0.36), 0.12))
    rr = nd.math("SQRT", nd.math("ADD", nd.math("POWER", dx, 2.0), nd.math("POWER", sep.outputs["Y"], 2.0)))
    rad_ = nd.math("ADD", 0.13, nd.math("MULTIPLY", h, 0.24))
    n = nd.noise(5.5, 4.0, 0.62, co)
    edge = nd.math("ADD", nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", rr, rad_)), nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 3.2))
    d = nd.math("MULTIPLY", edge, 2.2, clamp=True)
    d = nd.math("MULTIPLY", d, nd.math("SUBTRACT", 1.0, nd.math("POWER", h, 2.0), clamp=True))
    d = nd.math("MULTIPLY", d, density)
    if value_name:
        d = nd.math("MULTIPLY", d, _value_node(nd, value_name, 1.0))
    vol = nd.new("ShaderNodeVolumePrincipled")
    nd.set(vol, "Color", e2f.rgba(0.97, 0.97, 0.98))
    nd.set(vol, "Density", d)
    nd.set(vol, "Emission Color", e2f.rgba(0.8, 0.84, 0.9))
    nd.set(vol, "Emission Strength", nd.math("MULTIPLY", d, 0.30))
    nd.l.new(vol.outputs[0], out.inputs["Volume"])
    return mat


def _strip_mat(name, value_name, color, strength, phase_name=None, base_alpha=1.0, reveal=True):
    """An emissive see-through ribbon on UVs (u = 0..1 along it, v = 0..1 across): drawn where u < Value."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    uv = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(uv.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    val = _value_node(nd, value_name, 1.0)
    across = nd.math("SUBTRACT", 1.0, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("MULTIPLY", v, 2.0), 1.0)))
    core = nd.math("POWER", across, 0.6)
    a = nd.math("MULTIPLY", core, base_alpha)
    if reveal:
        a = nd.math("MULTIPLY", a, nd.math("LESS_THAN", u, nd.math("SUBTRACT", val, 0.0005)))
    else:
        a = nd.math("MULTIPLY", a, val, clamp=True)
    s = strength
    if phase_name:
        ph = _value_node(nd, phase_name, 0.0)
        w = nd.math("SINE", nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("MULTIPLY", u, 6.0), ph), 2 * math.pi))
        s = nd.math("MULTIPLY", nd.math("ADD", 1.0, nd.math("MULTIPLY", nd.math("POWER", nd.math("MAXIMUM", w, 0.0), 4.0), 0.9)), strength)
    edge = nd.math("LESS_THAN", across, 0.34)
    s = nd.math("MULTIPLY", nd.math("ADD", 0.75, nd.math("MULTIPLY", edge, 0.8)), s)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color), "Strength": s})
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(a, mix.inputs["Fac"])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def _line_mats(i):
    """Own wire and steel materials per line, with a Value node 'open' (0 live, 1 switched out)."""
    out = []
    for kind, live, off, metal, rough in (("wire", (0.80, 0.36, 0.12), (0.42, 0.43, 0.45), 0.85, 0.28), ("steel", (0.070, 0.078, 0.090), (0.46, 0.47, 0.49), 0.6, 0.38)):
        mat, nd, bsdf = e2f.material(f"line{i}_{kind}")
        v = _value_node(nd, "open", 0.0)
        nd.set(bsdf, "Base Color", nd.mix(v, e2f.rgba(*live), e2f.rgba(*off)))
        nd.set(bsdf, "Metallic", nd.mixf(v, metal, 0.0))
        nd.set(bsdf, "Roughness", nd.mixf(v, rough, 0.75))
        if kind == "wire":
            nd.set(bsdf, "Emission Color", e2f.rgba(1.0, 0.45, 0.12))
            nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, v), 0.45))
        out.append(mat)
    return out


def _rock_mat(kind):
    mat, nd, bsdf = e2f.material("rock_" + kind, Roughness=0.5 if kind == "hard" else 0.9)
    co = e2f.object_coords(nd)
    fine = nd.noise(380.0, 3.0, 0.6, co)
    if kind == "hard":
        vor = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 360.0})
        nd.l.new(co, vor.inputs["Vector"])
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(vor.outputs["Color"], sep.inputs[0])
        col = nd.ramp(sep.outputs["X"], [(0.0, e2f.rgba(0.018, 0.017, 0.018)), (0.17, e2f.rgba(0.018, 0.017, 0.018)), (0.19, e2f.rgba(0.20, 0.17, 0.17)),
                                          (0.52, e2f.rgba(0.30, 0.19, 0.16)), (0.56, e2f.rgba(0.32, 0.31, 0.31)), (0.82, e2f.rgba(0.55, 0.52, 0.49))])
        col = nd.mix(nd.math("MULTIPLY", nd.noise(30.0, 6.0, 0.65, co), 0.35), col, e2f.gray(0.07))
        nd.set(bsdf, "Normal", nd.bump(fine, strength=0.25, distance=0.0008))
    else:
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(co, sep.inputs[0])
        warp = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(14.0, 4.0, 0.6, co), 0.5), 0.020)
        t = nd.math("ADD", nd.math("DIVIDE", nd.math("ADD", sep.outputs["Z"], warp), 0.124), 0.5)
        tan, dk, gr, rd, pale = (0.40, 0.27, 0.13), (0.13, 0.085, 0.050), (0.20, 0.19, 0.17), (0.32, 0.12, 0.055), (0.55, 0.46, 0.30)
        stops, z = [], 0.0
        for c, w in ((dk, .12), (tan, .13), (rd, .07), (pale, .14), (gr, .10), (tan, .09), (dk, .05), (pale, .12), (rd, .06), (tan, .12)):
            stops += [(z + 0.004, e2f.rgba(*c)), (z + w - 0.004, e2f.rgba(*c))]
            z += w
        col = nd.ramp(t, stops[:32])
        col = nd.mix(nd.math("MULTIPLY", fine, 0.45), col, e2f.rgba(0.10, 0.07, 0.04))
        nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", fine, nd.math("SINE", nd.math("MULTIPLY", t, 260.0))), strength=0.35, distance=0.0012))
    nd.set(bsdf, "Base Color", col)
    return mat


# ----------------------------------------------------------------------------- helpers


def _box(name, size, loc, col, mat, parent=None, bevel=0.0006, yaw=0.0):
    o = e2f.box(name, size, loc, col, mat, bevel=bevel)
    o.rotation_euler = (0, 0, rad(yaw))
    return tm.P(o, parent)


def _inst(name, me, loc, col, scale=(1, 1, 1), yaw=0.0, parent=None):
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.location, o.scale = loc, scale
    o.rotation_euler = (0, 0, yaw)
    return tm.P(o, parent)


def _ribbon(name, rows, col, mat):
    """rows = [(a, b)] pairs of edge points; UV u along the ribbon, v across."""
    verts = [p for r in rows for p in r]
    faces = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(rows) - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    lens = [0.0]
    for (a, b), (c, d) in zip(rows, rows[1:]):
        lens.append(lens[-1] + ((Vector(c) + Vector(d)) / 2 - (Vector(a) + Vector(b)) / 2).length)
    uvl = me.uv_layers.new(name="UVMap")
    for f, poly in enumerate(me.polygons):
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = (lens[vi // 2] / lens[-1], vi % 2)
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.visible_shadow = False
    return o


def _trees(col, root, m):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        v.co *= 1.0 + 0.55 * noise.noise(v.co * 2.6)
        v.co.z *= 1.15
    meshes = []
    for i, c in enumerate(((0.030, 0.085, 0.022), (0.052, 0.115, 0.025), (0.085, 0.125, 0.030))):
        me = bpy.data.meshes.new(f"tree{i}")
        bm.to_mesh(me)
        me.materials.append(tm.mat_flock(f"tree_flock{i}", [(0.35, e2f.rgba(c[0] * 0.5, c[1] * 0.5, c[2] * 0.5)), (0.65, e2f.rgba(*c))], scale=2.5, bump=0.0))
        meshes.append(me)
    bm.free()
    rnd = random.Random(5)
    spots = []
    for cx, cy, n, sx, sy in [(-0.56, -0.245, 14, .03, .03), (-0.30, 0.262, 45, .09, .022), (-0.12, 0.255, 40, .08, .03), (0.02, 0.262, 20, .05, .024),
                              (0.20, 0.255, 45, .09, .028), (0.36, 0.265, 30, .06, .022), (-0.20, -0.195, 14, .04, .018), (0.19, -0.19, 18, .045, .022),
                              (0.00, -0.18, 9, .03, .015), (-0.56, 0.272, 16, .03, .018), (0.57, -0.245, 14, .025, .03), (-0.14, 0.10, 7, .02, .012),
                              (0.17, 0.10, 8, .02, .015), (-0.01, -0.035, 6, .018, .01)]:
        spots += [(rnd.gauss(cx, sx * 0.55), rnd.gauss(cy, sy * 0.55)) for _ in range(n)]
    for y in [-0.27 + 0.016 * i for i in range(35)]:      # along the river banks
        for s in (-1, 1):
            if rnd.random() < 0.5 and all(abs(y - ly) > 0.02 for ly in LINE_Y):
                spots.append((river_x(y) + s * rnd.uniform(0.027, 0.038), y))
    k = 0
    for x, y in spots:
        if abs(x) > 0.585 or abs(y) > 0.285 or _pad_mask(x, y) > 0.05 or abs(x - river_x(y)) < 0.022 or abs(y + 0.232) < 0.014 or abs(y + 0.262) < 0.012:
            continue
        r = rnd.uniform(0.0046, 0.0084)
        _inst(f"tree_{k}", meshes[rnd.randrange(3)], (x, y, height(x, y) + r * 0.85), col, (r, r, r), rnd.uniform(0, 6.3), root)
        k += 1


def _house(col, root, mats_, name, x, y, yaw, w, d, h, wall, roof):
    z = height(x, y)
    r = tm.root_at(name, (x, y, z), yaw, col, root)
    _box(name + "_body", (w, d, h), (0, 0, h / 2), col, wall, r, 0.0003)
    rh = d * 0.42
    o = e2f.prism(name + "_roof", [(-d / 2 - 0.0012, h), (d / 2 + 0.0012, h), (0, h + rh)], -w / 2 - 0.001, w / 2 + 0.001, col, roof, bevel=0.0002)
    o.parent = r
    nx = max(2, int(w / 0.0085))
    for side in (-1, 1):
        for i in range(nx):
            wx = -w / 2 + w * (i + 0.5) / nx
            _box(f"{name}_win{side}{i}", (0.0036, 0.0006, 0.0042), (wx, side * (d / 2 + 0.0002), h * 0.52), col, mats_["town"], r, 0)
    for side in (-1, 1):
        _box(f"{name}_end{side}", (0.0006, 0.0036, 0.0042), (side * (w / 2 + 0.0002), 0, h * 0.52), col, mats_["town"], r, 0)


def _town(col, root, m, V):
    rnd = random.Random(9)
    walls = [e2f.mat_plain(f"wall{i}", c, rough=0.75) for i, c in enumerate(((0.62, 0.60, 0.55), (0.50, 0.38, 0.24), (0.36, 0.11, 0.07), (0.33, 0.40, 0.46)))]
    roofs = [e2f.mat_plain(f"roof{i}", c, rough=0.6) for i, c in enumerate(((0.19, 0.045, 0.030), (0.055, 0.060, 0.072), (0.22, 0.11, 0.050)))]
    mats_ = {"town": _window_mat("town_windows", "town")}
    V["town"].append(mats_["town"])
    n = 0
    for gx in (0.414, 0.457, 0.522, 0.566):
        for k, gy in enumerate((-0.170, -0.126, -0.080, -0.010, 0.040, 0.092, 0.140, 0.190)):
            if gx == 0.457 and gy == 0.040:
                continue
            _house(col, root, mats_, f"house{n}", gx + rnd.uniform(-0.004, 0.004), gy + rnd.uniform(-0.004, 0.004), rnd.choice((0, 0, 90, -8, 8)),
                   rnd.uniform(0.022, 0.030), rnd.uniform(0.016, 0.020), rnd.uniform(0.012, 0.022 if gx > 0.5 else 0.017), rnd.choice(walls), rnd.choice(roofs))
            n += 1
    # main street and cross streets
    zr = LAND + 0.0008
    _box("street_main", (0.016, 0.40, 0.0006), (0.490, 0.010, zr), col, m["road"], root, 0)
    for i, gy in enumerate((-0.148, -0.045, 0.115)):
        _box(f"street{i}", (0.180, 0.010, 0.0006), (0.490, gy, zr + 0.0003), col, m["road"], root, 0)
    # a church
    _house(col, root, mats_, "church", 0.457, 0.045, 0, 0.034, 0.017, 0.020, walls[0], roofs[1])
    _box("steeple", (0.010, 0.010, 0.040), (0.437, 0.045, LAND + 0.020), col, walls[0], root)
    vlathe("spire", [(0, 0), (0, 0.0075), (0.024, 0)], 4, col, [roofs[1]], loc=(0.437, 0.045, LAND + 0.040), parent=root)


def _cooling_tower(col, root, m, name, x, y, s=1.0):
    prof = [(0.0, 0.0), (0.0, 0.036), (0.012, 0.032), (0.030, 0.0255), (0.052, 0.0215), (0.068, 0.022), (0.084, 0.0245), (0.084, 0.0225), (0.068, 0.0202), (0.052, 0.0198), (0.052, 0.0)]
    vlathe(name, [(z * s, r * s) for z, r in prof], 64, col, [m["concrete_new"]], loc=(x, y, LAND), parent=root)
    vlathe(name + "_lip", [(0.0838 * s, 0.0225 * s), (0.0838 * s, 0.0252 * s), (0.0862 * s, 0.0252 * s), (0.0862 * s, 0.0225 * s)], 64, col, [m["gray"]], loc=(x, y, LAND), parent=root)


def _stack(col, root, m, name, x, y, h, r=0.0075):
    vlathe(name, [(0, 0), (0, r * 1.25), (h, r * 0.8), (h, r * 0.55), (h - 0.006, r * 0.55), (h - 0.006, 0)], 32, col, [m["white"]], loc=(x, y, LAND), parent=root)
    for i, z in enumerate((h - 0.012, h - 0.028)):
        rr = r * (1.25 - 0.45 * z / h)
        vlathe(f"{name}_band{i}", [(z, rr - 0.0006), (z, rr + 0.0004), (z + 0.007, rr + 0.0002), (z + 0.007, rr - 0.0008)], 32, col, [m["oxide"]], loc=(x, y, LAND), parent=root)


def _hall(col, root, m, win, name, x, y, w, d, h, wall):
    _box(name, (w, d, h), (x, y, LAND + h / 2), col, wall, root)
    _box(name + "_parapet", (w + 0.003, d + 0.003, 0.0025), (x, y, LAND + h), col, m["gray"], root)
    for i in range(int(w / 0.018)):
        _box(f"{name}_vent{i}", (0.008, 0.008, 0.004), (x - w / 2 + 0.014 + i * 0.018, y + d * 0.15, LAND + h + 0.003), col, m["alu"], root)
    n = int(w / 0.0095)
    for i in range(n):
        wx = x - w / 2 + w * (i + 0.5) / n
        _box(f"{name}_win{i}", (0.0052, 0.0006, h * 0.46), (wx, y - d / 2 - 0.0002, LAND + h * 0.48), col, win, root, 0)


def _steam(col, root, name, x, y, z, w, h, mat):
    o = e2f.box(name, (1, 1, 1), (x + 0.12 * w, y, z + h / 2), col, mat, bevel=0)
    o.scale = (w, w, h)
    o.visible_shadow = False
    return tm.P(o, root)


def _plants(col, root, m, V):
    lit = _window_mat("plant_windows", "plant", strength=2.5)
    dim = _window_mat("extra_windows", "extra", strength=6.0)
    steam = _steam_mat("steam_main")
    steam_x = _steam_mat("steam_extra", "extra")
    V["extra"] += [dim, steam_x]
    brick = e2f.mat_plain("plant_brick", (0.30, 0.13, 0.08), rough=0.8)
    clad = e2f.mat_plain("plant_clad", (0.40, 0.45, 0.50), rough=0.55)
    # 1: cooling tower and turbine hall
    _cooling_tower(col, root, m, "cool1", -0.515, 0.190)
    _hall(col, root, m, lit, "turbine", -0.430, 0.170, 0.070, 0.040, 0.030, clad)
    _box("reactor_base", (0.028, 0.028, 0.026), (-0.428, 0.223, LAND + 0.013), col, m["concrete_new"], root)
    tm.ball("reactor_dome", 0.014, (-0.428, 0.223, LAND + 0.026), col, m["concrete_new"], 32, root)
    _steam(col, root, "steam1", -0.515, 0.190, LAND + 0.083, 0.070, 0.085, steam)
    # 2: boiler house and two stacks
    _hall(col, root, m, lit, "boiler", -0.455, 0.030, 0.080, 0.045, 0.038, brick)
    _stack(col, root, m, "stack_a", -0.540, 0.055, 0.120)
    _stack(col, root, m, "stack_b", -0.540, 0.012, 0.120)
    tm.rod("flue", (-0.54, 0.034, LAND + 0.02), (-0.494, 0.034, LAND + 0.02), 0.005, col, m["alu"], root)
    # 3, 4: the extra plants
    _hall(col, root, m, dim, "extra1", -0.488, -0.120, 0.070, 0.036, 0.028, clad)
    _stack(col, root, m, "extra1_stack", -0.548, -0.110, 0.080, 0.0060)
    _hall(col, root, m, dim, "extra2", -0.388, -0.180, 0.064, 0.034, 0.024, e2f.mat_plain("plant_white", (0.55, 0.54, 0.50), rough=0.6))
    for i in range(2):
        vlathe(f"extra2_tank{i}", [(0, 0), (0, 0.011), (0.016, 0.011), (0.020, 0)], 32, col, [m["alu"]], loc=(-0.40 + i * 0.026, -0.148, LAND), parent=root)
    _stack(col, root, m, "extra2_stack", -0.440, -0.198, 0.070, 0.0055)
    _steam(col, root, "steam_e1", -0.548, -0.110, LAND + 0.078, 0.048, 0.062, steam_x)
    _steam(col, root, "steam_e2", -0.440, -0.198, LAND + 0.068, 0.045, 0.058, steam_x)
    # short feeds from the plants to the substation: one pole and three wires each
    wm = m["dark_steel"]
    for i, (px, py) in enumerate(((-0.392, 0.170), (-0.412, 0.030), (-0.452, -0.120), (-0.356, -0.180))):
        ey = max(-0.10, min(0.165, py))
        for k in (-1, 0, 1):
            tm.wire(f"feed{i}_{k}", [(px, py + k * 0.006, LAND + 0.026), ((px - BUS_X - 0.03) / 2, (py + ey) / 2 + k * 0.006, LAND + 0.030), (-BUS_X - 0.03, ey + k * 0.010, LAND + 0.044)],
                    0.00035, col, wm, root)
    _box("plant_road", (0.012, 0.42, 0.0006), (-0.405, -0.02, LAND + 0.0007), col, m["road"], root, 0)


def _insulator(col, root, m, name, x, y, z0, h, r=0.0022):
    prof = [(0.0, 0.0), (0.0, r * 0.6)]
    n = 5
    for i in range(n):
        z = h * (i + 0.15) / n
        prof += [(z, r * 0.6), (z + h * 0.06 / 1, r), (z + h * 0.11, r * 0.6)]
    prof += [(h, r * 0.6), (h, 0.0)]
    vlathe(name, prof, 12, col, [m["oxide"]], loc=(x, y, z0), parent=root)


def _lines(col, root, m, G):
    for i, y in enumerate(LINE_Y):
        wm, sm = _line_mats(i)
        G["line_mats"].append((wm, sm))
        arms_z = LAND + TOWER_H - 0.010
        for k, x in enumerate(TOWER_X):
            z0 = height(x, y) - 0.001
            top = LAND + TOWER_H
            _box(f"foot{i}_{k}", (0.026, 0.026, 0.003), (x, y, LAND + 0.0008), col, m["concrete"], root)

            def corners(z, x=x, y=y, z0=z0, top=top):
                t = (z - z0) / (top - z0)
                w = 0.0100 * (1 - t) + 0.0028 * t
                return [Vector((x + sx * w, y + sy * w, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

            tm.P(lattice(f"tower{i}_{k}", corners, z0, top, 0.0115, 0.00095, col, sm), root)
            _box(f"arm{i}_{k}", (0.0028, 0.050, 0.0022), (x, y, arms_z), col, sm, root, 0)
            tm.P(bars(f"peak{i}_{k}", [((x, y - 0.0028, top), (x, y, top + 0.009), 0.0009), ((x, y + 0.0028, top), (x, y, top + 0.009), 0.0009),
                                       ((x, y - 0.025, arms_z), (x, y, top - 0.001), 0.0007), ((x, y + 0.025, arms_z), (x, y, top - 0.001), 0.0007)], col, sm), root)
            for dy in (-0.022, 0.0, 0.022):
                _insulator(col, root, m, f"ins{i}_{k}_{int(dy * 1000)}", x, y + dy + (0.004 if dy == 0 else 0), arms_z - 0.008, 0.008, 0.0017)
        # conductors, spans with sag
        wz = arms_z - 0.0085
        sz = LAND + 0.040
        for j, dy in enumerate((-0.022, 0.004, 0.022)):
            pts = [(-SW_X + 0.012, y + dy * 0.6, sz)] + [(x, y + dy, wz) for x in TOWER_X] + [(SW_X - 0.012, y + dy * 0.6, sz)]
            for s, (a, b) in enumerate(zip(pts, pts[1:])):
                tm.string(f"cond{i}_{j}_{s}", a, b, col, wm, sag=0.0045 if s not in (0, len(pts) - 2) else 0.001, r=0.00062, parent=root)
            for side in (-1, 1):      # switch end to the substation bus
                tm.string(f"drop{i}_{j}_{side}", (side * (SW_X + 0.012), y + dy * 0.6, sz), (side * BUS_X, y + dy * 0.6, LAND + 0.052), col, wm, sag=0.001, r=0.00062, parent=root)
        tm.string(f"shield{i}", (TOWER_X[0], y, LAND + TOWER_H + 0.009), (TOWER_X[-1], y, LAND + TOWER_H + 0.009), col, sm, sag=0.004, r=0.0003, parent=root)
        # disconnect switches at both ends
        for side in (-1, 1):
            _box(f"swbase{i}_{side}", (0.034, 0.038, 0.003), (side * SW_X, y, LAND + 0.0015), col, m["concrete"], root)
            for j, dy in enumerate((-0.0132, 0.0024, 0.0132)):
                for e in (-1, 1):
                    _insulator(col, root, m, f"swpost{i}_{side}_{j}_{e}", side * SW_X + e * 0.012, y + dy, LAND, 0.040, 0.0026)
                piv = tm.root_at(f"blade{i}_{side}_{j}", (side * (SW_X + 0.012), y + dy, LAND + 0.0408), 0.0, col, root)
                tm.rod(f"blade{i}_{side}_{j}_bar", (0, 0, 0), (-side * 0.024, 0, 0), 0.0011, col, wm, piv, seg=8)
                G["blades"][i].append((piv, side))


def _substations(col, root, m, V, G):
    for side in (-1, 1):
        n = "subA" if side < 0 else "subB"
        x = side * BUS_X
        # gantry
        for k, y in enumerate((-0.128, -0.033, 0.100, 0.195)):
            tm.P(bars(f"{n}_post{k}", [((x - 0.004, y, LAND), (x, y, LAND + 0.058), 0.0016), ((x + 0.004, y, LAND), (x, y, LAND + 0.058), 0.0016)], col, m["steel"]), root)
        _box(f"{n}_beam", (0.004, 0.327, 0.0035), (x, 0.0335, LAND + 0.058), col, m["steel"], root, 0)
        for i, y in enumerate(LINE_Y):
            for j, dy in enumerate((-0.0132, 0.0024, 0.0132)):
                _insulator(col, root, m, f"{n}_hang{i}_{j}", x, y + dy, LAND + 0.049, 0.008, 0.0018)
        for k, dz in enumerate((0.052, 0.049, 0.046)):
            tm.wire(f"{n}_bus{k}", [(x + side * 0.001 * k, -0.11, LAND + dz), (x + side * 0.001 * k, 0.18, LAND + dz)], 0.0005, col, m["copper"], root, smooth=False)
        # transformer
        tx = side * XF_X
        _box(f"{n}_plinth", (0.048, 0.078, 0.006), (tx, XF_Y, LAND + 0.003), col, m["concrete_new"], root)
        _box(f"{n}_tank", (0.034, 0.046, 0.036), (tx, XF_Y, LAND + 0.024), col, m["iron"], root, 0.002)
        _box(f"{n}_lid", (0.037, 0.049, 0.003), (tx, XF_Y, LAND + 0.043), col, m["gray"], root)
        for e in (-1, 1):
            for f in range(8):
                _box(f"{n}_fin{e}_{f}", (0.0016, 0.013, 0.028), (tx - 0.014 + f * 0.004, XF_Y + e * 0.031, LAND + 0.023), col, m["gray"], root, 0.0004)
            tm.rod(f"{n}_pipe{e}", (tx - 0.015, XF_Y + e * 0.031, LAND + 0.038), (tx + 0.015, XF_Y + e * 0.031, LAND + 0.038), 0.0015, col, m["gray"], root, 8)
        for j, dy in enumerate((-0.015, 0.0, 0.015)):
            _insulator(col, root, m, f"{n}_bush{j}", tx - side * 0.007, XF_Y + dy, LAND + 0.044, 0.022, 0.0036)
            tm.string(f"{n}_jump{j}", (tx - side * 0.007, XF_Y + dy, LAND + 0.066), (x, XF_Y + dy, LAND + 0.052), col, m["copper"], sag=-0.006, r=0.0005, parent=root)
        tm.rod(f"{n}_cons", (tx + side * 0.009, XF_Y - 0.018, LAND + 0.056), (tx + side * 0.009, XF_Y + 0.018, LAND + 0.056), 0.0065, col, m["iron"], root, 24)
        for dy in (-0.012, 0.012):
            tm.rod(f"{n}_cleg{int(dy * 1000)}", (tx + side * 0.009, XF_Y + dy, LAND + 0.043), (tx + side * 0.009, XF_Y + dy, LAND + 0.052), 0.0012, col, m["gray"], root, 8)
        # ground lead: from the tank's inner face down to a rod in the gravel, with the blocker box in it
        bx = side * BLOCK_X
        tm.wire(f"{n}_ground", [(tx - side * 0.017, XF_Y - 0.012, LAND + 0.012), (bx, BLOCK_Y, LAND + 0.011), (bx, BLOCK_Y, LAND)], 0.0012, col, m["copper"], root, smooth=False)
        tm.cyl(f"{n}_rod", 0.004, 0.0, 0.003, col, m["brass"], loc=(bx, BLOCK_Y, LAND), parent=root)
        br = tm.root_at(f"{n}_blocker", (bx, BLOCK_Y, LAND), 0.0, col, root)
        br.scale = (1.35, 1.35, 1.35)
        blue_gray = e2f.mat_plain(f"{n}_blockpaint", (0.16, 0.19, 0.23), rough=0.4, metallic=0.3)
        _box(f"{n}_blk", (0.022, 0.024, 0.021), (0, 0, 0.0135), col, blue_gray, br, 0.002)
        _box(f"{n}_blk_lid", (0.025, 0.027, 0.003), (0, 0, 0.0255), col, m["alu"], br)
        for dy in (-0.006, 0.006):
            _insulator(col, br, m, f"{n}_blkins{int(dy * 1000)}", 0, dy, 0.027, 0.008, 0.0022)
        G["blockers"].append(br)
        # fence
        x0, x1, y0, y1 = side * 0.31 - 0.058, side * 0.31 + 0.058, -0.138, 0.204
        segs = []
        for a, b in (((x0, y1), (x1, y1)), ((side * 0.31 + side * 0.058, y0), (side * 0.31 + side * 0.058, y1)), ((x0, y0), (x1, y0))):
            a, b = Vector((*a, 0)), Vector((*b, 0))
            cnt = int((b - a).length / 0.014)
            for k in range(cnt + 1):
                p = a.lerp(b, k / cnt)
                segs.append(((p.x, p.y, LAND), (p.x, p.y, LAND + 0.012), 0.0008))
            for z in (0.006, 0.0115):
                segs.append(((a.x, a.y, LAND + z), (b.x, b.y, LAND + z), 0.0004))
        tm.P(bars(f"{n}_fence", segs, col, m["alu"]), root)
        _box(f"{n}_house", (0.028, 0.030, 0.018), (side * 0.345, 0.165, LAND + 0.009), col, m["white"], root)
    # out to the town from the eastern substation
    for k, y in enumerate((-0.080, 0.110)):
        for x in (0.378, 0.400):
            tm.rod(f"feedpole{k}_{int(x * 1000)}", (x, y, LAND), (x, y, LAND + 0.030), 0.0011, col, m["dark_steel"], root, 8)
        tm.wire(f"townfeed{k}", [(BUS_X, y, LAND + 0.050), (0.378, y, LAND + 0.030), (0.400, y, LAND + 0.030), (0.418, y, LAND + 0.018)], 0.0004, col, m["dark_steel"], root, smooth=False)


def _telegraph(col, m, G):
    root = tm.root_at("telegraph", (0, 0, 0), 0.0, col)
    wood = tm.mat_wood("tele_wood", (0.09, 0.055, 0.030), (0.20, 0.13, 0.070), grain=6.0, rough=0.8, along="Z")
    iron = m["dark_steel"]
    y = -0.262
    xs = [-0.33 + 0.084 * i for i in range(9)]
    for i, x in enumerate(xs):
        z = height(x, y) - 0.001
        tm.rod(f"tpole{i}", (x, y, z), (x, y, LAND + 0.052), 0.0017, col, wood, root, 10)
        for k, (hz, w) in enumerate(((0.049, 0.018), (0.042, 0.014))):
            _box(f"tarm{i}_{k}", (0.0022, w, 0.0018), (x, y, LAND + hz), col, wood, root, 0)
            for s in (-1, 1):
                tm.ball(f"tglass{i}_{k}_{s}", 0.0017, (x, y + s * (w / 2 - 0.0015), LAND + hz + 0.0026), col, m["glass"], 12, root)
    for k, (hz, w) in enumerate(((0.052, 0.015), (0.045, 0.011))):
        for s in (-1, 1):
            for i, (a, b) in enumerate(zip(xs, xs[1:])):
                tm.string(f"twire{k}_{s}_{i}", (a, y + s * w / 2, LAND + hz), (b, y + s * w / 2, LAND + hz), col, iron, sag=0.0028, r=0.00034, parent=root)
    G["parts"]["telegraph"] = [root]


def _roads(col, root, m):
    z = LAND + 0.0012
    _box("road_front", (0.90, 0.015, 0.0012), (0.035, -0.232, z), col, m["road"], root, 0)
    tm.P(bars("road_dashes", [((x, -0.232, z + 0.0008), (x + 0.009, -0.232, z + 0.0008), 0.0006) for x in [-0.40 + 0.022 * i for i in range(40)]], col, m["white"]), root)
    bx = river_x(-0.232)
    for s in (-1, 1):
        tm.P(bars(f"bridge{s}", [((bx - 0.032, -0.232 + s * 0.009, z + 0.006), (bx + 0.032, -0.232 + s * 0.009, z + 0.006), 0.0012)] +
                  [((bx + dx, -0.232 + s * 0.009, z), (bx + dx, -0.232 + s * 0.009, z + 0.006), 0.0012) for dx in (-0.032, -0.016, 0, 0.016, 0.032)], col, m["white"]), root)


def _gauges(col, m, G):
    for i, y in enumerate(LINE_Y):
        x, gy = GAUGE_X[i], y - 0.042
        root = tm.root_at(f"gauge{i}", (x, gy, LAND), 0.0, col)
        vlathe(f"g{i}_foot", [(0, 0), (0, 0.015), (0.004, 0.014), (0.006, 0.006), (0.006, 0)], 40, col, [m["brass"]], parent=root)
        tm.rod(f"g{i}_stem", (0, 0.002, 0.005), (0, 0.002, 0.040), 0.0022, col, m["brass"], root)
        head = tm.root_at(f"g{i}_head", (0, 0, 0.062), 0.0, col, root)
        head.rotation_euler = (rad(-18), 0, 0)

        def disc(name, r, y0, y1, mat, head=head):
            o = e2f.lathe(name, [(y0, 0), (y0, r), (y1, r), (y1, 0)], 64, col, [mat])
            o.rotation_euler = (0, 0, math.pi / 2)
            o.parent = head
            return o

        disc(f"g{i}_case", 0.028, -0.004, 0.006, m["brass_plate"])
        disc(f"g{i}_face", 0.0248, -0.0046, -0.0040, m["white_coat"])

        def arc(name, a0, a1, mat, r0=0.0170, r1=0.0225, head=head):
            verts, faces = [], []
            for k in range(25):
                a = rad(a0 + (a1 - a0) * k / 24)
                for r in (r0, r1):
                    verts.append((r * math.sin(a), -0.0049, r * math.cos(a)))
            faces = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(24)]
            me = bpy.data.meshes.new(name)
            me.from_pydata(verts, [], faces)
            me.materials.append(mat)
            o = e2f.link(bpy.data.objects.new(name, me), col)
            o.parent = head

        arc(f"g{i}_green", -120, 0, e2f.mat_plain(f"g{i}_gm", (0.05, 0.36, 0.09), rough=0.6))
        arc(f"g{i}_amber", 0, 60, e2f.mat_plain(f"g{i}_am", (0.75, 0.40, 0.02), rough=0.6))
        arc(f"g{i}_red", 60, 120, e2f.mat_plain(f"g{i}_rm", (0.55, 0.02, 0.015), rough=0.6))
        for k in range(13):
            a = rad(-120 + 20 * k)
            tm.rod(f"g{i}_tick{k}", (0.0185 * math.sin(a), -0.0052, 0.0185 * math.cos(a)), (0.0232 * math.sin(a), -0.0052, 0.0232 * math.cos(a)), 0.00032, col, m["ink"], head, 6)
        needle = tm.root_at(f"g{i}_needle", (0, -0.0062, 0), 0.0, col, head)
        tm.slab(f"g{i}_blade", [(-0.0017, -0.0006), (0.0017, -0.0006), (0.0017, 0.0006), (-0.0017, 0.0006)], -0.005, 0.0, col, m["matte_black"], parent=needle)
        tm.rod(f"g{i}_point", (0, 0, -0.001), (0, 0, 0.021), 0.00085, col, m["matte_black"], needle, 8)
        disc(f"g{i}_hub", 0.0032, -0.0080, -0.0062, m["brass"])
        G["needles"].append(needle)
        G["parts"]["gauges"].append(root)


def _cones(col, m, G):
    orange = e2f.mat_plain("cone_orange", (0.85, 0.17, 0.008), rough=0.38)
    white = e2f.mat_plain("cone_white", (0.75, 0.75, 0.72), rough=0.35)
    y0 = LINE_Y[0]
    tx = TOWER_X[1]
    spots = [(tx - 0.022, y0 - 0.022), (tx + 0.003, y0 - 0.027), (tx + 0.025, y0 - 0.019), (tx + 0.028, y0 + 0.012),
             (0.262, -0.096), (0.292, -0.108), (0.330, -0.100), (0.358, -0.070)]
    for i, (x, y) in enumerate(spots):
        r = tm.root_at(f"cone{i}", (x, y, height(x, y) + 0.0004), 7.0 * i, col)
        _box(f"cone{i}_base", (0.013, 0.013, 0.0016), (0, 0, 0.0008), col, orange, r, 0.0005)
        for z0, z1, mat in ((0.0016, 0.008, orange), (0.008, 0.012, white), (0.012, 0.022, orange)):
            def rr(z):
                return 0.0050 - (z - 0.0016) * (0.0041 / 0.0204)
            vlathe(f"cone{i}_{int(z0 * 10000)}", [(z0, 0), (z0, rr(z0)), (z1, rr(z1)), (z1, 0)], 24, col, [mat], parent=r)
        G["cones"].append((r, Vector(r.location), i))
        G["parts"]["cones"].append(r)


def _currents(col, root, G, V):
    gold = _strip_mat("ground_current", "ground_current", (1.0, 0.54, 0.04), 2.6, base_alpha=0.88)
    V["ground_current"].append(gold)
    for i, y in enumerate(LINE_Y):
        for side in (-1, 1):
            # from the middle of the line along the ground, then into the substation's ground rod
            path = [(side * t, y - 0.004) for t in [0.205 * k / 40 for k in range(41)]]
            a, b = Vector((side * 0.205, y - 0.004)), Vector((side * (BLOCK_X - 0.016), BLOCK_Y + (y - XF_Y) * 0.04))
            for k in range(1, 21):
                t = k / 20
                path.append((a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * tm.smoothstep(0, 1, t)))
            rows = []
            for k, (x, py) in enumerate(path):
                p, q = Vector(path[max(0, k - 1)]), Vector(path[min(len(path) - 1, k + 1)])
                d = (q - p).normalized()
                nrm = Vector((-d.y, d.x)) * (0.0075 + 0.0016 * math.sin(k * 0.9))
                z = max(height(x, py), LAND - 0.006) + 0.0048
                rows.append(((x + nrm.x, py + nrm.y, z), (x - nrm.x, py - nrm.y, z)))
            tm.P(_ribbon(f"gc{i}_{side}", rows, col, gold), root)


def _ribbons(col, G, V):
    ac = _strip_mat("ribbon_ac", "ac", (0.03, 0.30, 1.0), 2.6, phase_name="ac_phase", base_alpha=0.88)
    dc = _strip_mat("ribbon_dc", "dc", (1.0, 0.55, 0.04), 2.2, base_alpha=0.90, reveal=False)
    V["ac"].append(ac)
    V["ac_phase"].append(ac)
    V["dc"].append(dc)
    y = LINE_Y[0] - 0.036
    rows = []
    for k in range(241):
        x = -0.215 + 0.43 * k / 240
        z = LAND + 0.070 + 0.017 * math.sin(2 * math.pi * x / 0.072)
        yy = y + 0.004 * math.cos(2 * math.pi * x / 0.072)
        rows.append(((x, yy - 0.002, z - 0.0055), (x, yy + 0.002, z + 0.0055)))
    a = _ribbon("ac_ribbon", rows, col, ac)
    rows = [((x, y - 0.014, LAND + 0.030), (x, y - 0.010, LAND + 0.040)) for x in [-0.215 + 0.43 * k / 60 for k in range(61)]]
    d = _ribbon("dc_ribbon", rows, col, dc)
    G["parts"]["ribbons"] += [a, d]
    G["dc_obj"] = d


def _rocks(col, m, G):
    for i, (kind, x) in enumerate((("hard", 0.790), ("soft", 0.995))):
        root = tm.root_at(f"rock_{kind}", (x, -0.170, 0), -6.0 + 12 * i, col)
        _box(f"rock{i}_stand", (0.150, 0.095, 0.020), (0, 0, 0.010), col, m["table"], root, 0.002)
        _box(f"rock{i}_plate", (0.138, 0.083, 0.004), (0, 0, 0.022), col, m["leg_steel"], root, 0.001)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=2.0)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=40, use_grid_fill=True)
        W, D, H = 0.056, 0.027, 0.060
        for v in bm.verts:
            c = v.co.copy()
            p = Vector((c.x * W, c.y * D, c.z * H))
            top = max(0.0, (c.z + 1) / 2)
            rough = noise.fractal(p * 38 + Vector((i * 7, 0, 0)), 0.8, 2.1, 5)
            if kind == "hard":
                k = 0.007 * rough
                p.x += c.x * k
                p.z += max(0.0, c.z) * (k + 0.009 * noise.noise(p * 24))
                if c.y > -0.99:          # the sawn front face stays flat
                    p.y += c.y * k
            else:
                layer = math.sin((p.z + 0.006 * noise.noise(p * 20)) * 330)
                p.x += c.x * (0.0011 * layer + 0.0065 * rough)
                p.z += max(0.0, c.z) * 0.006 * noise.noise(p * 30)
                p.y += c.y * (0.0007 * layer + (0.003 * rough if c.y > -0.99 else 0.0))
            p.x *= 1.0 - 0.10 * top * top
            v.co = p
        o = e2f._finish(f"rock{i}", bm, col, 34 if kind == "hard" else 50, 0.0, [_rock_mat(kind)])
        o.location = (0, 0.002, H + 0.0255)
        o.parent = root
        # a blank paper tag on a string, standing on the table in front
        side = -1 if i == 0 else 1
        t = tm.tag(col, " ", (side * 0.030, -0.085, 0.0), 0.062, 0.036, "white_paper", -8.0 * side, 16.0, root, f"rock{i}_tag", size=0.008)
        tm.string(f"rock{i}_string", (side * 0.030 - 0.024, -0.0855, 0.018), (side * 0.012, -0.030, 0.045), col, m["string"], 0.010, 0.0006, root)
        G["parts"]["rocks"].append(root)


# ----------------------------------------------------------------------------- build and controls


def build_gridmodel(state="GRID", room=True, **room_args):
    """Build the room (room=False: skip it), the board and every piece; `state` sets what is shown.
    Returns G: dict(col, root, values {name: [materials]}, parts {name: [root objects]}, line_mats [(wire, steel)],
    blades, needles, cones, blockers, dc_obj)."""
    if room:
        t = table.build_table(**{**ROOM, **room_args})
        col = t["col"]
    else:
        t, col = None, e2f.collection("gridmodel")
    m = tm.mats()
    V = {k: [] for k in ("extra", "town", "ground_current", "ac", "ac_phase", "dc")}
    G = {"col": col, "room": t, "values": V, "line_mats": [], "blades": {0: [], 1: [], 2: []}, "needles": [], "cones": [], "blockers": [],
         "parts": {k: [] for k in ("cones", "gauges", "blockers", "ribbons", "rocks", "telegraph")}}
    root = tm.root_at("gridboard", (0, 0, 0), 0.0, col)
    G["root"] = root
    # baseboard: a white-lacquered plinth with a slim frame
    _box("base", (1.228, 0.628, 0.010), (0, 0, 0.005), col, m["frame"], root, 0.002)
    for s in (-1, 1):
        _box(f"frame_x{s}", (1.228, 0.012, 0.0235), (0, s * 0.308, 0.01175), col, m["frame"], root, 0.0012)
        _box(f"frame_y{s}", (0.012, 0.604, 0.0235), (s * 0.608, 0, 0.01175), col, m["frame"], root, 0.0012)

    def mask(x, y, z):
        d = abs(x - river_x(y))
        return (1.0 - tm.smoothstep(RIVER_W * 1.15, RIVER_W * 1.75, d), _pad_mask(x, y), 0.0)

    tm.grid("land", -0.6025, 0.6025, -0.3025, 0.3025, 480, 242, height, col, _land_mat(), mask, root)
    water = _water_mat()
    rows = []
    for k in range(121):
        y = -0.302 + 0.604 * k / 120
        rows.append(((river_x(y) - 0.022, y, LAND - 0.0055), (river_x(y) + 0.022, y, LAND - 0.0055)))
    tm.P(_ribbon("river", rows, col, water), root)
    _roads(col, root, m)
    _trees(col, root, m)
    _plants(col, root, m, V)
    _lines(col, root, m, G)
    _substations(col, root, m, V, G)
    _town(col, root, m, V)
    _currents(col, root, G, V)
    _telegraph(col, m, G)
    _gauges(col, m, G)
    _cones(col, m, G)
    _ribbons(col, G, V)
    _rocks(col, m, G)
    G["parts"]["blockers"] = list(G["blockers"])
    apply_state(G, state)
    return G


def _key(obj, path, value, frame):
    setattr(obj, path, value)
    if frame is not None:
        obj.keyframe_insert(path, frame=frame)


def value(G, name, v, frame=None):
    for mat in G["values"][name]:
        sock = mat.node_tree.nodes[name].outputs[0]
        sock.default_value = v
        if frame is not None:
            sock.keyframe_insert("default_value", frame=frame)
    if name == "dc":
        o = G["dc_obj"]
        _key(o, "location", (0, 0, -(1.0 - v) * 0.032), frame)


def show(G, part, on, frame=None):
    for r in G["parts"][part]:
        for o in [r] + list(r.children_recursive):
            _key(o, "hide_render", not on, frame)
            _key(o, "hide_viewport", not on, frame)


def cones(G, t, frame=None):
    """0 = standing; 1 = lifted up, toward the front and away (hidden)."""
    for r, home, i in G["cones"]:
        u = min(1.0, max(0.0, t * 1.3 - 0.04 * i))
        e = u * u * (3 - 2 * u)
        _key(r, "location", home + Vector((0.02 * (i % 3 - 1) * e, -0.10 * e * e, 0.20 * e)), frame)
        _key(r, "rotation_euler", (rad(35) * e, rad(20 * (i % 3 - 1)) * e, rad(7.0 * i)), frame)
        k = 1.0 - tm.smoothstep(0.7, 1.0, u)
        _key(r, "scale", (max(k, 0.001),) * 3, frame)
        for o in [r] + list(r.children_recursive):
            _key(o, "hide_render", u >= 0.999, frame)
            _key(o, "hide_viewport", u >= 0.999, frame)


def load(G, i, v, frame=None):
    _key(G["needles"][i], "rotation_euler", (0, rad(-120 + 240 * min(1.0, max(0.0, v))), 0), frame)


def open_line(G, i, t, frame=None):
    for mat in G["line_mats"][i]:
        sock = mat.node_tree.nodes["open"].outputs[0]
        sock.default_value = t
        if frame is not None:
            sock.keyframe_insert("default_value", frame=frame)
    for piv, side in G["blades"][i]:
        _key(piv, "rotation_euler", (0, side * rad(72) * t, 0), frame)


STATES = {
    "GRID": dict(),
    "CONES": dict(cones=True),
    "EXTRA": dict(extra=1.0),
    "GAUGES": dict(gauges=True, loads=(0.34, 0.30, 0.38)),
    "OPEN": dict(open=(0, 2), blockers=True, ground=1.0),
    "RIBBONS": dict(ribbons=True),
    "TELEGRAPH_EDGE": dict(),
    "ROCKS": dict(),
}


def apply_state(G, state, frame=None):
    s = STATES[state]
    value(G, "extra", s.get("extra", 0.0), frame)
    value(G, "town", 1.0, frame)
    value(G, "ground_current", s.get("ground", 0.0), frame)
    value(G, "ac", 1.0 if s.get("ribbons") else 0.0, frame)
    value(G, "ac_phase", 0.0, frame)
    value(G, "dc", 1.0 if s.get("ribbons") else 0.0, frame)
    cones(G, 0.0, frame)
    show(G, "cones", s.get("cones", False), frame)
    for part, default in (("gauges", False), ("blockers", False), ("ribbons", False), ("rocks", True), ("telegraph", True)):
        show(G, part, s.get(part, default), frame)
    for i in range(3):
        load(G, i, s.get("loads", (0.82, 0.88, 0.76))[i], frame)
        open_line(G, i, 1.0 if i in s.get("open", ()) else 0.0, frame)


# name: (target, az, dist, height above target, lens, fstop); az 90 = straight from the front
VIEWS = {
    "board": ((0.0, -0.025, 0.030), 90, 1.62, 0.92, 50, 4.0),
    "board_q": ((-0.02, -0.02, 0.030), 66, 1.60, 0.72, 50, 3.2),
    "low": ((-0.050, -0.085, 0.070), 17, 0.50, 0.085, 40, 2.8),
    "cones": ((-0.050, -0.110, 0.045), 84, 0.46, 0.20, 50, 3.5),
    "cones_b": ((0.310, -0.050, 0.045), 76, 0.50, 0.24, 50, 3.5),
    "extra": ((-0.445, -0.125, 0.060), 100, 0.66, 0.28, 50, 3.5),
    "gauges": ((-0.010, -0.040, 0.070), 92, 0.74, 0.27, 50, 3.5),
    "open": ((0.130, -0.010, 0.045), 76, 0.98, 0.56, 50, 4.0),
    "blocker": ((0.292, -0.040, 0.040), 101, 0.44, 0.23, 50, 3.5),
    "ribbons": ((-0.020, -0.125, 0.075), 82, 0.56, 0.11, 50, 3.2),
    "telegraph": ((-0.110, -0.235, 0.060), 22, 0.46, 0.070, 40, 2.8),
    "rocks": ((0.892, -0.190, 0.070), 92, 0.74, 0.22, 50, 4.0),
}
STATE_VIEWS = {
    "GRID": ("board", "board_q", "low"),
    "CONES": ("cones", "cones_b"),
    "EXTRA": ("extra",),
    "GAUGES": ("gauges",),
    "OPEN": ("open", "blocker"),
    "RIBBONS": ("ribbons",),
    "TELEGRAPH_EDGE": ("telegraph",),
    "ROCKS": ("rocks",),
}


def view(name):
    return VIEWS[name]


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "gridmodel.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "GRID"
    todo = [(s, v) for s in (STATES if STATE == "ALL" else [STATE]) for v in STATE_VIEWS[s]]
    scene = e2f.reset(frames=len(todo))
    e2f.cycles(scene, samples=48, threshold=0.03)
    G = build_gridmodel(todo[0][0])
    for i, (s, v) in enumerate(todo):
        if STATE == "ALL":
            apply_state(G, s, i)
        e2f.cut_to(scene, table.camera(f"cam_{v}", *VIEWS[v]), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "frames", [f"{i}:{s}/{v}" for i, (s, v) in enumerate(todo)])
