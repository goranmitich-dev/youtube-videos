"""Solar Superstorm: the northern lights and the night sky (used by town.py, land.py and any outdoor night scene).

    import aurora
    A = aurora.build_aurora(col, scene=scene, level=1.0, reach=1.0, red=0.0)
    A["key"]("aurora", [(f0, 0.0), (f1, 1.0)])          # any control, see below; linear=True for a steady change

build_aurora(col, scene=None, level=1.0, reach=1.0, red=0.0, seed=0, north=0.0, sky=True, stars=1.0, speed=1.0, start=40.0,
             light=1.0, fringe=1.0, base=(0.0016, 0.0028, 0.0062), quality=1.0) -> dict
    Hangs the curtains in collection `col` and (sky=True) sets the scene's world: a night sky with stars, a soft diffuse
    glow behind the curtains, and the aurora's light on the ground. Raises scene.cycles.transparent_max_bounces to 128
    (the curtains are see-through sheets; with fewer they turn black where many overlap).
    level, reach, red, stars, light   start values of the controls below
    seed     another arrangement of the curtains (whole number)
    north    degrees: turns the whole display about the vertical (0 = the arcs lie across +Y)
    speed, start   the display's own time in seconds: it runs by itself at `speed` x real time over the whole scene
    base     the night sky's color overhead
Controls (named Value nodes; A["key"](name, [(frame, value), ...], linear=False) keys every copy of one, A["set"](name, v) sets it)
    "aurora" brightness 0..1 (up to about 1.6 for a flare)       "reach" how far south it stands: 0 = a low arc on the
    northern horizon, 0.5 = up to halfway, 1 = overhead and past it   "red" 0..1 turns the whole display deep red (1859)
    "time"   seconds of the display's own motion (already keyed linearly over the scene; run(first, last, speed, start) changes it)
    "fringe" 0..1 (or more) the red and purple tops; 0 = a plain green display
    "stars"  brightness of the stars       "light" the aurora's light on the ground (follows aurora, red and reach by itself)
A keys: "obj" (the curtains), "mat", "world", "gn" (the geometry node group), "key", "set", "run".

The curtains are 1 to 3.4 km up and out to 14 km (the real thing at 1:100), so a camera near the origin sees no
parallax: keep it within about 300 m of the origin and set its clip end to 40000 (aurora.CLIP).
How it is cheap: about 72 000 faces of additive emission, no volumes. Curtains light nothing themselves; the world does.

picture_mat(name, strength=1.0) -> a flat emissive picture of green curtains for a screen (UV or Generated coordinates 0..1).

Stills: "$B" -b --factory-startup -P blender/solarstorm/aurora.py -- out/.../aurora.blend      (frames: see VIEWS)
"""
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib"), HERE):
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402

CLIP = (0.05, 40000.0)
KM = 1000.0                       # one unit of the display (100 km of real sky) in scene meters
TOP = 3.4                         # curtains reach from 1.0 to TOP units up
LAYERS = 8                        # thin sheets to a curtain: together they are soft where one sheet would show a hard fold
# (distance north, how early `reach` brings it in, brightness, arch, slant)
CURTAINS = [(9.5, -0.30, 0.80, 0.030, 0.03), (6.8, 0.10, 0.95, 0.022, -0.10), (4.6, 0.34, 1.00, 0.0, 0.26), (2.5, 0.56, 1.05, 0.0, -0.34), (0.6, 0.72, 0.80, 0.0, 0.22), (-2.0, 0.80, 0.65, 0.0, -0.10)]


# ------------------------------------------------------------------ small node helpers

def smooth(nd, x, a, b):
    n = nd.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    nd.set(n, "Value", x)
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
    return n.outputs["Result"]


def value(nd, name, v):
    if name in nd.n:
        return nd.n[name].outputs[0]
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def vec(nd, x=0.0, y=0.0, z=0.0):
    n = nd.new("ShaderNodeCombineXYZ")
    for k, v in zip("XYZ", (x, y, z)):
        nd.set(n, k, v)
    return n.outputs[0]


def sep(nd, v):
    n = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(v, n.inputs[0])
    return n.outputs


def vop(nd, op, a, b=None, scale=None):
    n = nd.new("ShaderNodeVectorMath", operation=op)
    nd.set(n, 0, a)
    if b is not None:
        nd.set(n, 1, b)
    if scale is not None:
        nd.set(n, "Scale", scale)
    return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else n.outputs[0]


def noise3(nd, v, scale, detail=2.0, rough=0.5, out="Fac"):
    n = nd.new("ShaderNodeTexNoise", inputs={"Scale": scale, "Detail": detail, "Roughness": rough})
    nd.l.new(v, n.inputs["Vector"])
    return n.outputs["Color"] if out == "Color" else n.outputs[0]


def _bare(tree, kind):
    nd = e2f.Nodes(tree)
    for n in list(nd.n):
        if n.type in ("BSDF_PRINCIPLED",):
            nd.n.remove(n)
    return nd, next(n for n in nd.n if n.type == kind)


# ------------------------------------------------------------------ the curtains

def _curtain_mesh(col, seed, quality):
    """Upright strips, one quad high, with LAYERS thin layers to a curtain. Attributes: u (along, in units), v (0 bottom, 1 top),
    band (which curtain), layer."""
    n = int(1500 * quality)
    xs = np.linspace(-15.0, 15.0, n + 1)
    V, F, U, VV, B, L = [], [], [], [], [], []
    base = 0
    for k, (y0, _, _, arch, slant) in enumerate(CURTAINS):
        for j in range(LAYERS):
            y = y0 - arch * xs * xs + slant * xs
            for top in (0, 1):
                V.append(np.stack([xs, y, np.full(n + 1, 1.0 if not top else TOP)], 1))
                U.append(xs + 37.0 * k)
                VV.append(np.full(n + 1, float(top)))
                B.append(np.full(n + 1, float(k)))
                L.append(np.full(n + 1, 4.4 * (j / (LAYERS - 1) - 0.5)))
            i = np.arange(n)
            F.append(np.stack([base + i, base + i + 1, base + n + 1 + i + 1, base + n + 1 + i], 1))
            base += 2 * (n + 1)
    V, F = np.concatenate(V), np.concatenate(F)
    me = bpy.data.meshes.new("aurora")
    me.from_pydata(V.tolist(), [], F.tolist())
    for name, arr in (("u", U), ("v", VV), ("band", B), ("layer", L)):
        at = me.attributes.new(name, "FLOAT", "POINT")
        at.data.foreach_set("value", np.concatenate(arr).astype(np.float32))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new("aurora", me)
    o.scale = (KM, KM, KM)
    return e2f.link(o, col)


def _fold_group(seed):
    """Geometry nodes: folds the straight strips by three sizes of drifting noise, then leans them along the field."""
    g = bpy.data.node_groups.new("aurora_folds", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(g)
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    t = value(nd, "time", 0.0)
    p = sep(nd, nd.new("GeometryNodeInputPosition").outputs[0])

    def attr(name):
        n = nd.new("GeometryNodeInputNamedAttribute", data_type="FLOAT")
        n.inputs["Name"].default_value = name
        return n.outputs["Attribute"]

    band, layer = attr("band"), attr("layer")
    off = nd.math("ADD", nd.math("MULTIPLY", band, 5.3), 11.7 * seed + 3.1)
    flat = vec(nd, p["X"], p["Y"], 0.0)

    def push(scale, rate, amp, drift=0.0, detail=0.0):
        q = vec(nd, nd.math("ADD", p["X"], nd.math("MULTIPLY", t, drift)), nd.math("ADD", p["Y"], nd.math("ADD", off, nd.math("MULTIPLY", layer, 0.045))), nd.math("ADD", nd.math("MULTIPLY", t, rate / scale), off))
        c = vop(nd, "SUBTRACT", noise3(nd, q, scale, detail, 0.5, "Color"), (0.5, 0.5, 0.5))
        return vop(nd, "MULTIPLY", c, amp)

    near = nd.math("MINIMUM", nd.math("ADD", 0.12, nd.math("MULTIPLY", band, 0.30)), 1.0)       # far curtains only wave, near ones fold over
    fold = vec(nd, near, nd.math("ADD", 0.45, nd.math("MULTIPLY", near, 0.55)), 1.0)
    d = vop(nd, "ADD", push(0.16, 0.006, (4.4, 6.6, 0.0), 0.010), vop(nd, "MULTIPLY", push(0.55, 0.018, (5.2, 4.0, 0.0), 0.022), fold))
    d = vop(nd, "ADD", d, vop(nd, "MULTIPLY", push(1.7, 0.045, (1.15, 1.05, 0.12), 0.05, 1.0), fold))
    # the layers of one curtain stand a little apart, by an amount that breathes
    lay = nd.math("MULTIPLY", layer, 0.065)
    lean = nd.math("MULTIPLY", nd.math("SUBTRACT", p["Z"], 1.0), -0.22)
    wide = nd.math("MULTIPLY", layer, nd.math("ADD", 0.06, nd.math("MULTIPLY", near, 0.11)))        # near curtains are deeper, so their folds stay soft
    d = vop(nd, "ADD", d, vec(nd, wide, nd.math("ADD", lay, lean), 0.0))
    flat = vop(nd, "ADD", vec(nd, p["X"], p["Y"], p["Z"]), d)
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(gi.outputs[0], sp.inputs["Geometry"])
    nd.l.new(flat, sp.inputs["Position"])
    nd.l.new(sp.outputs[0], go.inputs[0])
    return g


def _curtain_mat(level, reach, red, fringe):
    mat = bpy.data.materials.new("aurora")
    mat.use_nodes = True
    nd, out = _bare(mat.node_tree, "OUTPUT_MATERIAL")
    t, lev, rea, rd = value(nd, "time", 0.0), value(nd, "aurora", level), value(nd, "reach", reach), value(nd, "red", red)
    fr = value(nd, "fringe", fringe)

    def attr(name):
        return nd.new("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]

    u, v, band, layer = attr("u"), attr("v"), attr("band"), attr("layer")
    # far curtains get wider rays, so that all look equally fine from the ground
    wid = nd.math("MINIMUM", nd.math("ADD", 0.34, nd.math("MULTIPLY", band, 0.27)), 1.7)
    ur = nd.math("MULTIPLY", u, wid)
    side = nd.math("ADD", nd.math("MULTIPLY", band, 7.7), nd.math("MULTIPLY", layer, 0.23))

    def along(freq, rate, drift, detail=1.0, rough=0.5, wob=0.0):
        return noise3(nd, vec(nd, nd.math("ADD", nd.math("MULTIPLY", ur, freq), nd.math("MULTIPLY", t, drift)),
                              nd.math("ADD", side, nd.math("MULTIPLY", v, wob)), nd.math("MULTIPLY", t, rate)), 1.0, detail, rough)

    patch = smooth(nd, along(0.75, 0.030, 0.010, 1.0), 0.40, 0.68)                 # where a curtain is bright, where it dies away
    broad = smooth(nd, along(3.4, 0.10, 0.10, 1.0), 0.28, 0.74)                    # bundles of rays
    fine = smooth(nd, along(12.0, 0.22, 0.30, 1.5, 0.5, 0.25), 0.25, 0.80)        # single rays
    rays = nd.math("MULTIPLY", nd.math("ADD", 0.30, nd.math("MULTIPLY", broad, 0.85)), nd.math("ADD", nd.mixf(rd, 0.52, 0.72), nd.math("MULTIPLY", fine, nd.mixf(rd, 0.62, 0.34))))
    tall = nd.math("ADD", 0.45, nd.math("ADD", nd.math("MULTIPLY", broad, 0.45), nd.math("MULTIPLY", fine, 0.32)))   # some rays reach higher
    h = nd.math("DIVIDE", v, tall)
    foot = nd.math("MULTIPLY", along(1.1, 0.05, 0.03, 2.0), 0.05)
    rise = smooth(nd, nd.math("SUBTRACT", v, foot), 0.0, 0.055)
    end = smooth(nd, v, 1.0, 0.62)                                                 # nothing left at the sheet's top edge

    ex = lambda x, k: nd.math("EXPONENT", nd.math("MULTIPLY", x, -k))
    green = nd.math("ADD", nd.math("MULTIPLY", ex(h, 9.5), 1.0), nd.math("MULTIPLY", ex(h, 4.0), 0.10))
    # the top: purple-red, strongest about halfway up
    up = nd.math("MULTIPLY", smooth(nd, h, 0.14, 0.50), ex(h, 1.7))
    base = nd.math("MULTIPLY", smooth(nd, v, 0.075, 0.0), 0.55)                     # the pink lower border of bright curtains
    c = vop(nd, "SCALE", (0.045, 1.0, 0.24), scale=nd.math("MULTIPLY", green, 1.0))
    topc = nd.mix(smooth(nd, h, 0.18, 0.72), e2f.rgba(0.26, 0.07, 0.72), e2f.rgba(0.88, 0.028, 0.26))
    c = vop(nd, "ADD", c, vop(nd, "SCALE", topc, scale=nd.math("MULTIPLY", nd.math("MULTIPLY", up, 0.60), fr)))
    c = vop(nd, "ADD", c, vop(nd, "SCALE", (0.75, 0.10, 0.42), scale=nd.math("MULTIPLY", base, patch)))
    # 1859: deep red all the way, taller and softer
    rprof = nd.math("ADD", nd.math("MULTIPLY", ex(h, 1.9), 0.30), nd.math("MULTIPLY", ex(h, 7.0), 0.07))
    rc = vop(nd, "SCALE", nd.mix(smooth(nd, h, 0.0, 0.25), e2f.rgba(0.95, 0.055, 0.030), e2f.rgba(0.80, 0.006, 0.016)), scale=rprof)
    c = nd.mix(rd, c, rc)

    geo = nd.new("ShaderNodeNewGeometry")
    cosv = nd.math("ABSOLUTE", vop(nd, "DOT_PRODUCT", geo.outputs["Normal"], geo.outputs["Incoming"]))
    thick = nd.math("DIVIDE", nd.math("MULTIPLY", cosv, 1.15), nd.math("ADD", nd.math("MULTIPLY", cosv, cosv), 0.17))   # brighter seen at a slant, gone edge-on (soft folds)
    # turned edge-on (as seen from above: the field lines stay upright), a sheet fades out over a wide angle, so a fold has no hard border
    n2, i2 = vop(nd, "MULTIPLY", geo.outputs["Normal"], (1, 1, 0)), vop(nd, "MULTIPLY", geo.outputs["Incoming"], (1, 1, 0))
    turn = nd.math("ABSOLUTE", vop(nd, "DOT_PRODUCT", vop(nd, "NORMALIZE", n2), vop(nd, "NORMALIZE", i2)))
    thick = nd.math("MULTIPLY", thick, smooth(nd, turn, 0.03, 0.97))
    thick = nd.math("MULTIPLY", thick, nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MULTIPLY", layer, layer), -0.28)))
    el = nd.math("MULTIPLY", sep(nd, geo.outputs["Incoming"])["Z"], -1.0)
    air = nd.math("ADD", nd.math("MULTIPLY", smooth(nd, el, 0.015, 0.22), 0.8), nd.math("MULTIPLY", smooth(nd, el, 0.01, 0.08), 0.2))
    ends = smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("SUBTRACT", u, nd.math("MULTIPLY", band, 37.0)), 0.0)), 15.0, 10.0)
    # which curtains are up: `reach`
    gate, gain = 0.0, 0.0
    for k, (_, at, b, _, _) in enumerate(CURTAINS):
        here = nd.math("COMPARE", band, float(k))
        nd.n[-1].inputs[2].default_value = 0.4
        w = nd.math("MULTIPLY", smooth(nd, rea, at, at + 0.28), b)
        gate = nd.math("ADD", gate, nd.math("MULTIPLY", here, w))
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", rays, nd.math("ADD", 0.03, patch)), nd.math("MULTIPLY", rise, end))
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", k, thick), nd.math("MULTIPLY", nd.math("MULTIPLY", air, ends), gate))
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", k, lev), 0.36)
    k = nd.math("DIVIDE", k, nd.math("ADD", 1.0, nd.math("MULTIPLY", k, 1.1)))      # bright folds do not burn out
    em = nd.new("ShaderNodeEmission")
    nd.l.new(c, em.inputs["Color"])
    nd.l.new(k, em.inputs["Strength"])
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], ad.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    mat["faded"] = True
    return mat


# ------------------------------------------------------------------ the sky

def _night_world(scene, base, level, reach, red, stars, light, north):
    w = e2f.world(scene, (0, 0, 0), 1.0)
    w.name = "aurora_sky"
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    out = next(n for n in nd.n if n.type == "OUTPUT_WORLD")
    t, lev, rea, rd = value(nd, "time", 0.0), value(nd, "aurora", level), value(nd, "reach", reach), value(nd, "red", red)
    st, li = value(nd, "stars", stars), value(nd, "light", light)
    rot = nd.new("ShaderNodeVectorRotate", rotation_type="Z_AXIS")
    nd.l.new(nd.new("ShaderNodeTexCoord").outputs["Generated"], rot.inputs["Vector"])
    rot.inputs["Angle"].default_value = math.radians(north)
    d = rot.outputs[0]
    s = sep(nd, d)
    up = nd.math("MAXIMUM", s["Z"], 0.0)
    # the sky itself: a little lighter toward the horizon
    low = nd.math("POWER", nd.math("SUBTRACT", 1.0, up, clamp=True), 5.0)
    sky = nd.mix(low, e2f.rgba(*base), e2f.rgba(base[0] * 2.6, base[1] * 2.3, base[2] * 1.8))
    # stars: round points of many brightnesses, a few warm, thinning out low down
    vo = nd.new("ShaderNodeTexVoronoi", feature="F1", inputs={"Scale": 120.0})
    nd.l.new(d, vo.inputs["Vector"])
    rnd = sep(nd, vo.outputs["Color"])
    mag = nd.math("ADD", nd.math("MULTIPLY", nd.math("POWER", rnd["X"], 14.0), 5.0), nd.math("MULTIPLY", nd.math("POWER", rnd["X"], 5.0), 0.34))
    size = nd.math("ADD", 0.085, nd.math("MULTIPLY", nd.math("POWER", rnd["X"], 14.0), 0.07))
    pt = nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", vo.outputs["Distance"], size), clamp=True)
    pt = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("POWER", pt, 1.4), mag), nd.math("MULTIPLY", smooth(nd, up, 0.02, 0.35), st))
    sky = vop(nd, "ADD", sky, vop(nd, "SCALE", nd.mix(rnd["Y"], e2f.rgba(0.70, 0.82, 1.0), e2f.rgba(1.0, 0.86, 0.70)), scale=pt))
    # the diffuse glow behind the curtains: stronger to the north, patchy
    north_k = nd.math("ADD", nd.math("MULTIPLY", s["Y"], 0.5), 0.5)
    lowband = nd.math("MULTIPLY", smooth(nd, s["Z"], -0.03, 0.07), nd.math("EXPONENT", nd.math("MULTIPLY", up, -3.6)))
    patch = noise3(nd, vop(nd, "ADD", vop(nd, "MULTIPLY", d, (1.6, 1.6, 0.9)), vec(nd, nd.math("MULTIPLY", t, 0.010), 0.0, nd.math("MULTIPLY", t, 0.012))), 1.0, 2.0)
    patch = smooth(nd, patch, 0.32, 0.72)
    far = nd.math("MULTIPLY", nd.math("MULTIPLY", lowband, nd.math("POWER", north_k, 5.0)), 0.034)
    over = nd.math("MULTIPLY", nd.math("MULTIPLY", patch, smooth(nd, rea, 0.35, 1.0)), nd.math("MULTIPLY", smooth(nd, up, 0.02, 0.35), 0.055))
    gc = nd.mix(smooth(nd, up, 0.20, 0.75), e2f.rgba(0.05, 0.85, 0.27), e2f.rgba(0.36, 0.20, 0.34))
    gc = nd.mix(rd, gc, e2f.rgba(0.95, 0.030, 0.020))
    amt = nd.math("MULTIPLY", nd.math("ADD", far, over), nd.math("MULTIPLY", lev, nd.math("ADD", 1.0, nd.math("MULTIPLY", rd, 1.1))))
    cam = vop(nd, "ADD", sky, vop(nd, "SCALE", gc, scale=amt))
    nd.l.new(cam, bg.inputs["Color"])
    # what lights the ground: smooth, so it brings no noise
    bg2 = nd.new("ShaderNodeBackground")
    wide = nd.math("ADD", nd.math("MULTIPLY", nd.math("POWER", north_k, 3.0), nd.math("EXPONENT", nd.math("MULTIPLY", up, -2.0))), nd.math("MULTIPLY", smooth(nd, rea, 0.3, 1.0), 0.9))
    lc = nd.mix(rd, e2f.rgba(0.24, 0.78, 0.44), e2f.rgba(0.95, 0.060, 0.035))
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", wide, 0.20), lev), nd.math("MULTIPLY", li, smooth(nd, s["Z"], -0.02, 0.06)))
    amb = vop(nd, "SCALE", (0.0062, 0.0092, 0.0170), scale=nd.math("ADD", 0.35, nd.math("MULTIPLY", smooth(nd, s["Z"], -0.2, 0.3), 0.65)))
    nd.l.new(vop(nd, "ADD", amb, vop(nd, "SCALE", lc, scale=k)), bg2.inputs["Color"])
    lp = nd.new("ShaderNodeLightPath")
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nd.l.new(bg2.outputs[0], mx.inputs[1])
    nd.l.new(bg.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    w.cycles.sampling_method = "MANUAL"
    w.cycles.sample_map_resolution = 256
    return w


# ------------------------------------------------------------------ putting it together

def _linear(idb):
    import seq
    seq.set_linear(idb)


def build_aurora(col, scene=None, level=1.0, reach=1.0, red=0.0, seed=0, north=0.0, sky=True, stars=1.0, speed=1.0, start=40.0,
                 light=1.0, fringe=1.0, base=(0.0016, 0.0028, 0.0062), quality=1.0):
    scene = scene or bpy.context.scene
    o = _curtain_mesh(col, seed, quality)
    o.rotation_euler = (0, 0, -math.radians(north))
    mat = _curtain_mat(level, reach, red, fringe)
    o.data.materials.append(mat)
    gn = _fold_group(seed)
    o.modifiers.new("folds", "NODES").node_group = gn
    o.visible_diffuse = o.visible_shadow = o.visible_volume_scatter = o.visible_transmission = False
    w = _night_world(scene, base, level, reach, red, stars, light, north) if sky else None
    scene.cycles.transparent_max_bounces = max(128, scene.cycles.transparent_max_bounces)
    trees = [mat.node_tree, gn] + ([w.node_tree] if w else [])

    def socks(name):
        found = [t.nodes[name].outputs[0] for t in trees if name in t.nodes]
        if not found:
            raise KeyError(f"aurora has no control {name!r}")
        return found

    def set_(name, v):
        for s in socks(name):
            s.default_value = v

    def key(name, pts, linear=False):
        for s in socks(name):
            for f, v in pts:
                s.default_value = v
                s.keyframe_insert("default_value", frame=f)
            if linear or name == "time":
                import seq
                seq.set_linear(s.id_data, {f for f, _ in pts}, f'nodes["{name}"]')

    def run(first, last, speed=1.0, start=40.0):
        import seq
        for s in socks("time"):                           # replaces the running keys
            for fc in seq.fcurves(s.id_data):
                if f'nodes["time"]' in fc.data_path:
                    fc.keyframe_points.clear()
        fps = scene.render.fps
        key("time", [(first, start), (max(last, first + 1), start + speed * (max(last, first + 1) - first) / fps)])

    key("time", [(0, start), (max(1, scene.frame_end), start + speed * max(1, scene.frame_end) / scene.render.fps)])
    return {"obj": o, "mat": mat, "world": w, "gn": gn, "key": key, "set": set_, "run": run}


def picture_mat(name="aurora_picture", strength=1.0):
    """A small emissive picture of green curtains over a dark skyline, for a TV or a phone screen (UV 0..1 if the mesh has
    a UV map, else Generated: x across, z up)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd, out = _bare(mat.node_tree, "OUTPUT_MATERIAL")
    p = sep(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    x, y = p["X"], p["Y"]
    st = value(nd, "strength", strength)
    c = nd.mix(y, e2f.rgba(0.010, 0.030, 0.035), e2f.rgba(0.006, 0.008, 0.030))
    for k, (y0, a, f, g) in enumerate(((0.42, 0.55, 1.6, 0.7), (0.30, 0.42, 2.3, 1.0), (0.24, 0.20, 3.4, 0.8))):
        edge = nd.math("ADD", y0, nd.math("MULTIPLY", nd.math("SUBTRACT", noise3(nd, vec(nd, x, 3.7 * k, 0.0), f, 2.0), 0.5), a))
        dy = nd.math("SUBTRACT", y, edge)
        ray = nd.math("ADD", 0.35, nd.math("MULTIPLY", smooth(nd, noise3(nd, vec(nd, x, nd.math("MULTIPLY", dy, 0.05), 9.0 * k), 26.0, 2.0), 0.3, 0.75), 1.1))
        i = nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, dy, 0.0, 0.04), nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MAXIMUM", dy, 0.0), -5.5))), nd.math("MULTIPLY", ray, g))
        cc = nd.mix(smooth(nd, dy, 0.10, 0.45), e2f.rgba(0.06, 1.0, 0.28), e2f.rgba(0.55, 0.06, 0.50))
        c = vop(nd, "ADD", c, vop(nd, "SCALE", cc, scale=i))
    hill = nd.math("ADD", 0.13, nd.math("MULTIPLY", noise3(nd, vec(nd, x, 5.5, 0.0), 5.0, 4.0), 0.10))
    c = nd.mix(smooth(nd, nd.math("SUBTRACT", y, hill), 0.006, 0.0), c, e2f.rgba(0.003, 0.006, 0.006))
    em = nd.new("ShaderNodeEmission")
    nd.l.new(c, em.inputs["Color"])
    nd.l.new(st, em.inputs["Strength"])
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    mat["faded"] = True
    return mat


# (name, look elevation, look azimuth from north, lens, {controls})
VIEWS = [("north", 24, 0, 24, dict(aurora=1.0, reach=1.0, red=0.0, time=40)), ("up", 62, 0, 20, dict(aurora=1.0, reach=1.0, red=0.0, time=60)),
         ("glow", 9, 0, 28, dict(aurora=0.8, reach=0.05, red=0.0, time=40)), ("red", 20, 0, 24, dict(aurora=1.0, reach=1.0, red=1.0, time=90)),
         ("half", 18, -20, 28, dict(aurora=1.0, reach=0.5, red=0.0, time=140))]

if __name__ == "__main__":
    import seq
    OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
    scene = e2f.reset(frames=len(VIEWS))
    e2f.cycles(scene, samples=24)
    col = e2f.collection("aurora_test")
    A = build_aurora(col, scene)
    g = e2f.box("ground", (400, 400, 1), (0, 0, -0.5), col, e2f.mat_plain("dirt", (0.05, 0.05, 0.05), rough=0.9), bevel=0)
    A["run"](0, 1)
    for i, (nm, el, az, lens, ctl) in enumerate(VIEWS):
        cam = bpy.data.objects.new("cam_" + nm, bpy.data.cameras.new(nm))
        cam.data.lens, cam.data.clip_end = lens, CLIP[1]
        cam.location = (0, 0, 1.7)
        cam.rotation_euler = (math.radians(90 + el), 0, -math.radians(az))
        e2f.link(cam, col)
        m = scene.timeline_markers.new(nm, frame=i)
        m.camera = cam
        scene.camera = scene.camera or cam
        for k, v in ctl.items():
            A["key"](k, [(i, v)])
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT)
