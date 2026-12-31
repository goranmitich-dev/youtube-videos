"""Solar Superstorm (video 16, photoreal remake), set TOWN part 2 (key "land"): the farm field, and the ground cut open.
Sizes in meters. No people, no lettering, no brands.

Stills:
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/land.py -- out/solarstorm/r3d/sets/land/ground.blend --state GROUND
  bash blender/solarstorm/podrender.sh out/solarstorm/r3d/sets/land/ground.blend out/solarstorm/r3d/sets/land/ground 0,1,2,3,4 50 24

In a chapter (seq.start() has already made the scene):
    import land
    S = land.build_land("GROUND")
    cam = seq.shot_cam(scene, shot, land.view_pose("GROUND", "wide"), push=0.05, clip=land.CLIP)

build_land(state="GROUND", passes=11, active=None, wander=1.7, wander_from=-8.0, others="planted", planted_to=None,
           wire=0.0, current=1.0) -> S
    One state to a scene. It sets the world, the sun and the bounces
    (and in FIELD_DAWN the exposure, +0.35).
    FIELD_TOP, FIELD_DAWN:
      passes       how many passes of the planter (each 8 rows, 6.08 m wide) lie side by side
      active       index of the pass the tractor is on, counted from the +Y side (default: 3 in FIELD_TOP, the middle
                   one in FIELD_DAWN); its middle line is y = 0
      wander       how far (about, in m) the active pass strays off line: 0 = ruler-straight, 1.7 = clearly crooked, 2.5 = wild
      wander_from  world x where it begins to stray; it builds up over 16 m (FIELD_DAWN default: -34)
      others       "planted": every other pass is there already, ruler-straight; "above": only those on the +Y side; "none"
      planted_to   world x the planter has reached (default -8; FIELD_DAWN 18)
    GROUND: wire, current: starting values of those two controls (below)
    S keys, all: "state", "col", "air", "fade"(material): gives a material added later the set's haze (not for labels).
    S keys, fields: "tractor" (tractor()'s dict), "active", "rows_y" (middle of each pass), "planted" (one Value socket
      per pass), "passes" (objects), "track_y", "ground", "clods", "grass", "trees" (FIELD_DAWN).
    S keys, GROUND: "ctl" (name -> sockets), "face", "ends", "poles", "wire", "rods", "sparks", "stones", "trees",
      "current_path" (n x 3 points of the seam), "wire_path" (n x 3), "rock_length" (about 85), "wire_length" (about 80).

Moving the field
    plant(S, f0, x0, f1, x1, step=2)   drives the tractor along its pass so that the planter goes from world x0 to x1 over
                                       frames f0..f1 at a steady speed: it steers, the planter trails, the wheels turn,
                                       the rows appear behind it. Real planting speed is about 2.5 m/s; 6-8 m/s looks
                                       brisk but fine from high up. Call it once per scene (one unbroken run).
    place(S, x, frame=None)            the same for one moment (keyed when a frame is given)
    path_y(S, i, x)                    y of the middle of pass i at x
    Each pass's material (land_pass_00 ...) has the Value node "planted": the world x its rows reach.
    FIELD_TOP: rows run along X from -78 to 82; soil is detailed for x -62..66, y -44..60. FIELD_DAWN: rows run from
    x -45 to 420; the soil is detailed only for x -19..14 (keep a low camera's foreground there) and |y| < 9.

Moving the current (GROUND)
    ground_keys(S, name, [(frame, value), ...], linear=False)    name is one of
        "current"  0..1 brightness of everything gold (above 1 = brighter)
        "reach"    0..1 how far the current has got through the rock, from the left end (0 = not begun)
        "wire"     0..1 the jump: up the left rod and pole, along the wire, down the right pole and rod. The front runs at
                   an even speed along wire_length: the wire proper is lit from about 0.16 to 0.84. While it rises, the
                   seam in the rock between the rods and its dead ends fade to a tenth
        "phase"    meters the packets and grains have run
    run_current(S, first, last, speed=5.0, start=0.0)    keys "phase"; without it the current stands still
    The Value nodes of these names sit in the node group "land_gold" (all materials) and in the geometry node groups
    "sparks_rock" and "sparks_wire": key them only through ground_keys().

Where things are (GROUND): the block is x -31..31, y 0 (cut face, toward the camera) .. 17, z about 0 (grass) .. -15.
    Layers from the top: turf, brown subsoil with roots, stony till, tan sandstone, dark shale, gray limestone, red
    siltstone, pale sandstone, dark bedrock; a small fault crosses them at x about 9.
    Poles at x = -25, -15, -5, 5, 15, 25, y = 1.7, 6.6 m high; the wire hangs at z about 6.2-7. Rods in the cut face at
    x = -25 (foot z -4.9) and x = 25 (foot z -5.3). Clear for a scale bar: x -25..25, z 1.5..5.5, at y about 0..1.5 (small
    trees stand behind it at y 13-15, up to 4.6 m high).

tractor(col, at=(0,0,0), yaw=0.0, scale=1.0, planter=True), roll(T, meters, frame=None): see land_parts.py.
VIEWS[state] = [(name, target, az, dist, height, lens, fstop)]; view_pose(state, name) gives the seq pose; camera(...) an
e2f.Rig. Cameras need clip=land.CLIP. GROUND's f-stops are tiny (0.08) on purpose: that is what blurs at 90 m.
How it is cheap: no volumes, no light from the current's own surfaces: its glow on the rock is computed into the cut
face's mesh (attributes m_d, b_d, r_d = distance to the seam, the dead ends, the rods).
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib"), HERE):
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import land_parts as LP  # noqa: E402
from land_parts import tractor, roll, tree, tree_mats, ROW, ROWS, PASS, SEED_X, HITCH  # noqa: E402,F401
from land_parts import smooth, attr, mul, value, fbm  # noqa: E402,F401

GOLD, GOLD_HOT = (1.0, 0.43, 0.045), (1.0, 0.64, 0.17)
CLIP = (0.05, 6000.0)

# state: [(name, target, az, dist, height, lens, fstop)]; az 90 = camera on the -Y side looking toward +Y
VIEWS = {
    "FIELD_TOP": [("start", (-10.0, 1.0, 0.0), 90, 9.0, 47.0, 35, None), ("wander", (12.0, 1.0, 0.0), 90, 11.0, 52.0, 35, None), ("pulled", (6.0, -1.5, 0.0), 86, 46.0, 88.0, 35, None)],
    "FIELD_DAWN": [("low", (24.0, -0.6, 0.4), 180, 37.0, 3.1, 35, None), ("side", (19.5, -0.8, 1.0), 112, 21.0, 1.3, 35, None)],
    "GROUND": [("wide", (0.0, 0.0, -3.6), 90, 93.0, 5.0, 50, 0.08), ("slice", (4.0, 3.0, -3.6), 57, 88.0, 13.0, 50, 0.08), ("rock", (-3.0, 0.0, -5.0), 97, 26.0, 1.5, 50, 0.12),
               ("jump", (-22.5, 0.0, -1.0), 72, 30.0, 3.0, 50, 0.12), ("top", (0.0, 5.0, -2.0), 78, 84.0, 34.0, 50, 0.08)],
}
STATES = list(VIEWS)


def view_pose(state, name=None):
    """A view of VIEWS as a seq pose (for seq.shot_cam() or Cam.key()); the state's first view by default."""
    v = next(v for v in VIEWS[state] if name in (None, v[0]))
    return dict(zip(("target", "az", "dist", "height", "lens", "fstop"), v[1:]))


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = P.camera(name, target, az, dist, height, lens, fstop)
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    return rig


# ----------------------------------------------------------------------------- sky, haze, sun


def _air(nd, d, A, plain=False):
    """The sky in direction d. A: stops [(sine of the elevation, rgb)], sun (elevation, azimuth: 0 = +X, 90 = +Y),
    glow (low, wide) and halo (tight) round the sun. plain = the horizon's color in that direction (for the haze)."""
    s = P._sep(nd, d)
    up = nd.math("MAXIMUM", s["Z"], 0.0)
    base = nd.ramp(up, [(p, (*c, 1)) for p, c in A["stops"]]) if not plain else (*A["stops"][0][1], 1)
    sv = sun_vec(*A["sun"])
    if not A.get("glow"):
        return base
    flat = Vector((sv.x, sv.y, 0)).normalized()
    n = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nd.l.new(d, n.inputs[0])
    n.inputs[1].default_value = flat
    near = nd.math("POWER", nd.math("MAXIMUM", n.outputs["Value"], 0.0), A.get("glow_pow", 6.0))
    low = nd.math("POWER", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", up, 2.6), clamp=True), 2.0) if not plain else 1.0
    add = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="ADD")
    nd.set(add, "Factor", nd.math("MULTIPLY", near, low))
    nd.set(add, "A", base)
    nd.set(add, "B", (*A["glow"], 1))
    c = add.outputs["Result"]
    if A.get("halo") and not plain:
        n = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        nd.l.new(d, n.inputs[0])
        n.inputs[1].default_value = sv
        h = nd.math("POWER", nd.math("MAXIMUM", n.outputs["Value"], 0.0), A.get("halo_pow", 300.0))
        add = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="ADD")
        nd.set(add, "Factor", h)
        nd.set(add, "A", c)
        nd.set(add, "B", (*A["halo"], 1))
        c = add.outputs["Result"]
    if A.get("cloud") and not plain:                     # thin streaks low in the sky
        uv = nd.new("ShaderNodeCombineXYZ")
        den = nd.math("ADD", up, 0.08)
        nd.l.new(nd.math("DIVIDE", s["X"], den), uv.inputs["X"])
        nd.l.new(nd.math("MULTIPLY", nd.math("DIVIDE", s["Y"], den), 0.35), uv.inputs["Y"])
        m = smooth(nd, nd.noise(0.55, 7.0, 0.58, uv.outputs[0]), 0.50, 0.72)
        k = nd.math("MULTIPLY", nd.math("MULTIPLY", m, nd.math("MULTIPLY", up, 9.0, clamp=True)), 0.75)
        c = nd.mix(k, c, (*A["cloud"], 1))
    return c


def sun_vec(elevation, azimuth):
    e, a = math.radians(elevation), math.radians(azimuth)
    return Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))


def _world(scene, A):
    w = e2f.world(scene, (0, 0, 0), 1.0)
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    nd.set(bg, "Color", _air(nd, nd.new("ShaderNodeTexCoord").outputs["Generated"], A))
    return w


def _fade(mat, A, density, start=0.0):
    """Haze: the material turns into the horizon's color with distance (no volume, no extra samples)."""
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    if not out.inputs["Surface"].links:
        return
    src = out.inputs["Surface"].links[0].from_socket
    neg = nd.new("ShaderNodeVectorMath", operation="SCALE", inputs={"Scale": -1.0})
    nd.l.new(nd.new("ShaderNodeNewGeometry").outputs["Incoming"], neg.inputs[0])
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", _air(nd, neg.outputs[0], A, True))
    dist = nd.math("MAXIMUM", nd.math("SUBTRACT", nd.new("ShaderNodeCameraData").outputs["View Distance"], start), 0.0)
    cam = nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"]
    k = nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, nd.math("EXPONENT", nd.math("MULTIPLY", dist, -density))), cam)
    for n in list(nd.n):                                 # where a material is cut away there is nothing to haze
        if n.type == "BSDF_PRINCIPLED" and n.inputs["Alpha"].links:
            k = nd.math("MULTIPLY", k, n.inputs["Alpha"].links[0].from_socket)
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(k, mx.inputs[0])
    nd.l.new(src, mx.inputs[1])
    nd.l.new(em.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"


def _sun(col, A, energy, color, angle):
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.color, li.angle = energy, color, math.radians(angle)
    o = bpy.data.objects.new("sun", li)
    o.rotation_euler = sun_vec(*A.get("lamp", A["sun"])).to_track_quat("Z", "Y").to_euler()
    return e2f.link(o, col)


DAWN_AIR = dict(stops=[(0.0, (0.50, 0.33, 0.24)), (0.07, (0.44, 0.35, 0.31)), (0.20, (0.27, 0.30, 0.37)), (0.55, (0.13, 0.19, 0.31)), (1.0, (0.08, 0.13, 0.25))], sun=(4.0, 24.0),
                glow=(0.72, 0.36, 0.11), glow_pow=10.0, halo=(5.0, 3.2, 1.6), halo_pow=9000.0, cloud=(0.62, 0.37, 0.27), lamp=(6.5, 24.0))
TOP_AIR = dict(stops=[(0.0, (0.72, 0.70, 0.68)), (0.2, (0.50, 0.58, 0.70)), (1.0, (0.26, 0.38, 0.58))], sun=(20.0, 122.0))
DAY_AIR = dict(stops=[(0.0, (0.43, 0.465, 0.485)), (0.10, (0.35, 0.42, 0.485)), (0.35, (0.25, 0.36, 0.48)), (1.0, (0.17, 0.29, 0.47))], sun=(38.0, 207.0))


# ----------------------------------------------------------------------------- FIELD


def _axis(a, b, f0, f1, h, grow=1.05):
    """Grid lines from a to b: step h between f0 and f1, coarser and coarser outside."""
    mid = np.arange(f0, f1 + h * 0.5, h)
    lo, hi, s = [], [], h
    x = f0
    while x > a:
        s *= grow
        x -= s
        lo.append(max(x, a))
    s, x = h, mid[-1]
    while x < b:
        s *= grow
        x += s
        hi.append(min(x, b))
    return np.concatenate([lo[::-1], mid, hi])


def _zones(S):
    n = len(S["rows_y"])
    return S["rows_y"][0] + PASS / 2 + 1.2, S["rows_y"][n - 1] - PASS / 2 - 1.2


def _mat_soil(S):
    """The whole ground of the field: tilled soil, the grass margin, the farm track, the next field."""
    mat, nd, b = e2f.material("land_soil", Roughness=0.96, **{"Specular IOR Level": 0.10})
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    y1, _ = _zones(S)
    big, mid = nd.noise(0.035, 5.0, 0.6, co), nd.noise(0.45, 6.0, 0.62, co)
    fine, grit = nd.noise(5.0, 6.0, 0.72, co), nd.noise(28.0, 3.0, 0.6, co)
    drag = nd.noise(1.0, 6.0, 0.66, P._map(nd, co, (0.10, 3.2, 1.0)))          # the harrow's streaks along the rows
    c = nd.ramp(nd.math("ADD", nd.math("MULTIPLY", big, 0.55), nd.math("MULTIPLY", mid, 0.45)), [(0.32, e2f.rgba(0.110, 0.066, 0.038)), (0.50, e2f.rgba(0.170, 0.108, 0.064)), (0.68, e2f.rgba(0.225, 0.152, 0.094))])
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, drag, 0.42, 0.66), 0.45), c, e2f.rgba(0.078, 0.047, 0.028))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.54, 0.74), 0.40), c, e2f.rgba(0.300, 0.215, 0.140))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, grit, 0.55, 0.40), 0.35), c, e2f.rgba(0.045, 0.027, 0.017))
    # straw left from the last harvest
    straw = smooth(nd, nd.noise(1.0, 2.0, 0.6, P._map(nd, co, (9.0, 26.0, 1.0))), 0.71, 0.75)
    c = nd.mix(nd.math("MULTIPLY", straw, 0.6), c, e2f.rgba(0.42, 0.33, 0.19))
    # grass margin and beyond it the track and the next field
    wob = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(0.35, 4.0, 0.6, co), 0.5), 1.6)
    yy = nd.math("ADD", s["Y"], wob)
    gr = nd.mix(nd.noise(0.9, 6.0, 0.7, co), e2f.rgba(0.045, 0.072, 0.018), e2f.rgba(0.180, 0.170, 0.070))
    gr = nd.mix(nd.math("MULTIPLY", grit, 0.45), gr, e2f.rgba(0.020, 0.032, 0.010))
    c = nd.mix(smooth(nd, yy, y1 - 0.1, y1 + 0.35), c, gr)
    tr = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("ADD", s["Y"], nd.math("MULTIPLY", wob, 0.35)), S["track_y"]))
    rut = smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", tr, 0.95)), 0.62, 0.40)
    dust = nd.mix(nd.math("ADD", nd.math("MULTIPLY", mid, 0.7), nd.math("MULTIPLY", fine, 0.3)), e2f.rgba(0.20, 0.150, 0.100), e2f.rgba(0.40, 0.325, 0.235))
    c = nd.mix(rut, c, dust)
    crop = nd.mix(nd.math("MULTIPLY", nd.math("ADD", big, nd.noise(1.0, 4.0, 0.6, P._map(nd, co, (0.15, 5.0, 1.0)))), 0.5), e2f.rgba(0.022, 0.046, 0.012), e2f.rgba(0.070, 0.098, 0.030))
    crop = mul(nd, crop, nd.math("ADD", 0.55, nd.math("MULTIPLY", fine, 0.9)))
    c = nd.mix(smooth(nd, yy, S["track_y"] + 3.4, S["track_y"] + 4.0), c, crop)
    if S["state"] == "FIELD_DAWN":
        c = mul(nd, c, nd.mixf(smooth(nd, s["X"], 20.0, 60.0), 0.80, 0.50))
    nd.set(b, "Base Color", c)
    vo = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 6.5, "Randomness": 1.0})
    nd.l.new(co, vo.inputs["Vector"])
    h = nd.math("ADD", nd.math("ADD", nd.math("MULTIPLY", fine, 1.0), nd.math("MULTIPLY", grit, 0.25)), nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, vo.outputs["Distance"]), 0.5))
    nd.set(b, "Normal", nd.bump(h, strength=0.75, distance=0.09))
    return mat


def _mat_pass(i, planted):
    """One pass of the planter: moist dark seed rows with pressed shoulders, the tractor's tread between them. It shows
    only up to the Value node "planted" (world x, in meters)."""
    mat, nd, b = e2f.material(f"land_pass_{i:02d}", Roughness=0.96, **{"Specular IOR Level": 0.12})
    co = e2f.object_coords(nd)
    x, v = attr(nd, "s"), attr(nd, "v")
    mid, fine, grit = nd.noise(0.45, 6.0, 0.62, co), nd.noise(5.0, 6.0, 0.72, co), nd.noise(28.0, 3.0, 0.6, co)
    big = nd.noise(0.035, 5.0, 0.6, co)
    wv = nd.math("ADD", v, nd.math("MULTIPLY", nd.math("SUBTRACT", fine, 0.5), 0.10))
    d = nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("ADD", nd.math("DIVIDE", wv, ROW), 40.0)), 0.5)), ROW)
    c = nd.ramp(nd.math("ADD", nd.math("MULTIPLY", big, 0.55), nd.math("MULTIPLY", mid, 0.45)), [(0.32, e2f.rgba(0.105, 0.063, 0.036)), (0.50, e2f.rgba(0.160, 0.100, 0.060)), (0.68, e2f.rgba(0.205, 0.138, 0.085))])
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, fine, 0.54, 0.74), 0.32), c, e2f.rgba(0.29, 0.205, 0.135))
    row = smooth(nd, d, 0.215, 0.10)
    c = nd.mix(nd.math("MULTIPLY", row, nd.math("ADD", 0.72, nd.math("MULTIPLY", mid, 0.4)), clamp=True), c, e2f.rgba(0.036, 0.021, 0.0125))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, d, 0.035, 0.012), 0.7), c, e2f.rgba(0.012, 0.007, 0.005))      # the closed seed trench
    # tread: chevrons pressed into the soil between the rows
    w = nd.math("SUBTRACT", nd.math("ABSOLUTE", v), ROW)
    tr = smooth(nd, nd.math("ABSOLUTE", w), 0.27, 0.235)
    lug = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", nd.math("ADD", x, 500.0), nd.math("MULTIPLY", nd.math("ABSOLUTE", w), 0.85)), 0.27)), 0.42)
    tr = nd.math("MULTIPLY", tr, smooth(nd, nd.noise(0.7, 4.0, 0.6, co), 0.30, 0.48))
    c = nd.mix(nd.math("MULTIPLY", tr, nd.mixf(lug, 0.22, 0.72)), c, e2f.rgba(0.060, 0.036, 0.022))
    tone = 0.88 + 0.24 * float(_hash(i + 0.5, 2.0))
    patch = nd.noise(0.055, 4.0, 0.6, P._map(nd, co, (0.6, 1.0, 1.0)))
    c = mul(nd, c, nd.math("MULTIPLY", tone, nd.mixf(smooth(nd, patch, 0.36, 0.62), 0.66, 1.14)))
    nd.set(b, "Base Color", c)
    h = nd.math("SUBTRACT", nd.math("ADD", fine, nd.math("MULTIPLY", grit, 0.25)), nd.math("MULTIPLY", nd.math("MULTIPLY", tr, lug), 0.7))
    nd.set(b, "Normal", nd.bump(h, strength=0.7, distance=0.07))
    pv = value(nd, "planted", planted)
    rag = nd.math("MULTIPLY", nd.math("SUBTRACT", fine, 0.5), 0.5)
    front = nd.math("LESS_THAN", nd.math("ADD", x, rag), pv)
    side = nd.math("LESS_THAN", nd.math("ADD", nd.math("ABSOLUTE", v), nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(2.2, 5.0, 0.7, co), 0.5), 0.55)), PASS / 2 - 0.10)
    nd.set(b, "Alpha", nd.math("MULTIPLY", front, side))
    return mat


def path_y(S, i, x):
    """The middle line of pass i at world x (numpy or a number)."""
    w, x0 = S["wander"][i]
    x = np.asarray(x, float)
    t = np.clip((x - x0) / 16.0, 0, 1)
    env = t * t * (3 - 2 * t)
    q = x - x0
    return S["rows_y"][i] + w * env * (0.95 * np.sin(q * 0.135 + 0.35) + 0.34 * np.sin(q * 0.31 + 1.1) - 0.30)


def _slope(S, i, x):
    return float(path_y(S, i, x + 0.05) - path_y(S, i, x - 0.05)) / 0.1


def place(S, x, frame=None):
    """Put the tractor on its pass so that the planter is closing the rows at world x, and show the rows up to there.
    Keyed when a frame is given."""
    i, T = S["active"], S["tractor"]
    xa = x - SEED_X * math.cos(math.atan(_slope(S, i, x + 2.0)))
    ya, yaw = float(path_y(S, i, xa)), math.atan(_slope(S, i, xa + 1.2))
    r = T["root"]
    r.location, r.rotation_euler = (xa, ya, 0.035), (0, 0, yaw)
    hx, hy = xa + HITCH * math.cos(yaw), ya + HITCH * math.sin(yaw)
    T["planter"].rotation_euler[2] = math.atan2(hy - float(path_y(S, i, x)), hx - x) - yaw
    sock = S["planted"][i]
    sock.default_value = x
    if frame is not None:
        r.keyframe_insert("location", frame=frame)
        r.keyframe_insert("rotation_euler", frame=frame)
        T["planter"].keyframe_insert("rotation_euler", frame=frame)
        sock.keyframe_insert("default_value", frame=frame)
    roll(T, xa, frame)


def _linear(idb, path=""):
    for fc in _fcurves(idb):
        if path in fc.data_path:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def _fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    return [fc for la in ad.action.layers for st in la.strips for bag in [st.channelbag(ad.action_slot)] if bag for fc in bag.fcurves]


def plant(S, f0, x0, f1, x1, step=2):
    """Drive the tractor from x0 to x1 (where the planter is) over frames f0..f1 at a steady speed: it steers along its
    pass, the planter trails, the wheels turn and the rows appear behind it."""
    fr = list(range(f0, f1, step)) + [f1]
    for f in fr:
        place(S, x0 + (x1 - x0) * (f - f0) / max(1, f1 - f0), f)
    T = S["tractor"]
    for idb in [T["root"], T["planter"], S["planted"][S["active"]].id_data] + [o for o, _ in T["wheels"]]:
        _linear(idb)


def _build_field(S, scene, col, dawn, passes, active, wander, wander_from, others, planted_to):
    n = passes
    a = S["active"] = (n // 2 if dawn else 3) if active is None else active
    S["rows_y"] = [(a - i) * PASS for i in range(n)]
    S["wander"] = [(0.0, 0.0)] * n
    S["wander"][a] = (wander, wander_from)
    y1, y0 = _zones(S)
    S["track_y"] = y1 + 6.5
    A = DAWN_AIR if dawn else TOP_AIR
    S["air"] = A
    _world(scene, A)
    # ground
    if dawn:
        xs, ys = _axis(-60, 1500, -19, 12, 0.07, 1.022), _axis(-700, 700, -9, 9, 0.07, 1.030)
    else:
        xs, ys = _axis(-420, 420, -62, 66, 0.17, 1.10), _axis(-330, 420, -44, 60, 0.17, 1.10)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    near = np.clip(1.6 - (np.hypot(X - (4 if dawn else 0), Y) / (150 if dawn else 90)), 0, 1)
    soil = 1 / (1 + np.exp(np.clip((Y - y1) * 6, -40, 40)))
    Z = soil * near * (0.030 * fbm(X * 0.12, Y, 2.6, 3, 0.6, 1.0) + 0.042 * fbm(X, Y, 2.2, 4, 0.62, 2.0) + (0.030 * fbm(X, Y, 7.0, 3, 0.62, 3.0) if dawn else 0.0)) - 0.035
    d = np.abs(np.abs(Y - S["track_y"]) - 0.95)
    Z += (1 - soil) * (0.10 + 0.05 * fbm(X, Y, 0.5, 3)) - (1 - soil) * 0.12 * np.clip(1 - d / 0.55, 0, 1)
    if dawn:                                             # the land rises far away
        far = np.clip((np.hypot(X, Y) - 260) / 700, 0, 1)
        Z += far * far * (20 + 26 * fbm(X, Y, 0.0035, 3, 0.5, 5.0))
    S["ground"] = LP.mesh_np("field", np.stack([X, Y, Z], -1).reshape(-1, 3), LP.grid_faces(len(xs), len(ys)), col, [_mat_soil(S)])
    # the passes: strips that lie just over the tilled soil, each with its real ridges
    S["planted"], S["passes"] = [], []
    x0, x1 = (-45.0, 420.0) if dawn else (-78.0, 82.0)
    for i in range(n):
        full = x1 + 5
        to = planted_to if i == a else (full if others in ("planted", True) or (others == "above" and i < a) else x0 - 5)
        close = abs(i - a) <= 1
        if dawn:
            u = _axis(x0, x1, -19, 14, 0.08 if close else 0.16, 1.03)
            v = np.arange(-PASS / 2 - 0.15, PASS / 2 + 0.151, 0.04 if close else 0.08)
        else:
            u, v = np.arange(x0, x1, 0.14 if i == a else 0.25), np.arange(-PASS / 2 - 0.15, PASS / 2 + 0.151, 0.055)
        U, V = np.meshgrid(u, v, indexing="ij")
        cy = path_y(S, i, u)
        sl = np.gradient(cy, u)
        nx, ny = -sl / np.sqrt(1 + sl * sl), 1 / np.sqrt(1 + sl * sl)
        PX, PY = U + nx[:, None] * V, cy[:, None] + ny[:, None] * V
        d = np.abs(np.mod(V / ROW, 1) - 0.5) * ROW
        h = 0.050 * np.exp(-((d - 0.17) / 0.065) ** 2) - 0.022 * np.exp(-((d / 0.05) ** 2)) + 0.020 * fbm(PX, PY, 2.4, 3, 0.6, 3.0 + i)
        w = np.abs(np.abs(V) - ROW)
        h -= 0.045 * np.clip((0.27 - w) / 0.05, 0, 1)
        h += (0.030 if dawn else 0.022) * fbm(PX, PY, 7.5 if dawn else 3.6, 3, 0.62, 5.0 + i) + 0.020 * fbm(PX * 0.5, PY, 1.1, 2, 0.5, 9.0 + i)
        edge = np.clip((np.abs(V) - (PASS / 2 - 0.22)) / 0.30, 0, 1)             # the strip's edges sink into the soil
        Zp = 0.045 + h * (1 - edge) + (0.055 if i == a else 0.0) - (0.16 if i == a else 0.10) * edge
        m = _mat_pass(i, to)
        o = LP.mesh_np(f"pass_{i:02d}", np.stack([PX, PY, Zp], -1).reshape(-1, 3), LP.grid_faces(len(u), len(v)), col, [m], {"s": U.ravel(), "v": V.ravel()})
        S["passes"].append(o)
        S["planted"].append(m.node_tree.nodes["planted"].outputs[0])
    # clods, on the tilled soil and thrown up between the rows
    rng = np.random.default_rng(4)
    cm, nd, b = e2f.material("land_clod", Roughness=0.95)
    r = nd.new("ShaderNodeObjectInfo").outputs["Random"]
    c = nd.mix(r, e2f.rgba(0.080, 0.049, 0.029), e2f.rgba(0.200, 0.132, 0.080))
    nd.set(b, "Specular IOR Level", 0.15)
    nd.set(b, "Base Color", nd.mix(nd.math("MULTIPLY", nd.noise(9.0, 4.0, 0.7, e2f.object_coords(nd)), 0.6), c, e2f.rgba(0.05, 0.03, 0.018)))
    pro = [LP.lump(f"clod{k}", col, cm, 40 + k, 0.55, 2, 0.7) for k in range(6)]
    if dawn:
        k = 120000
        px, py = -20 + 80 * rng.random(k) ** 1.8, rng.normal(0, 8.5, k)
        sz = 0.016 + 0.085 * rng.random(k) ** 3.6
    else:
        k = 110000
        px, py = rng.uniform(-60, 64, k), rng.uniform(y0 - 6, y1, k)
        sz = 0.03 + 0.11 * rng.random(k) ** 4
    keep = np.ones(k, bool)
    pa = path_y(S, a, px)
    off = np.abs(np.mod((py - pa) / ROW, 1) - 0.5) * ROW          # none on top of the active pass's seed rows
    keep &= ~((np.abs(py - pa) < PASS / 2) & (off < 0.16))
    keep &= ~((np.abs(py - pa) < PASS / 2) & (sz > 0.13))
    S["clods"] = LP.scatter("clods", col, pro, np.stack([px, py, np.full(k, 0.055) + sz * 0.12], 1)[keep], sz[keep], rng.uniform(0, 6.28, (k, 3))[keep])
    # grass of the margin
    gm = LP.mat_grass(green=(0.060, 0.098, 0.022), dry=(0.27, 0.225, 0.10), dryness=0.40)
    gp = [LP.grass_tuft(f"tuft{k}", col, gm, 70 + k, 14, 0.42, 0.20, 0.016 if dawn else 0.03) for k in range(4)]
    k = 24000
    gx = rng.uniform(-70, 74, k) if not dawn else -15 + 190 * rng.random(k) ** 1.5
    gy = y1 + 0.2 + rng.random(k) * 9.6
    dt = np.abs(np.abs(gy - S["track_y"]) - 0.95)
    ok = (dt > 0.42) & (fbm(gx, gy, 0.8, 3) > -0.35)
    S["grass"] = LP.scatter("margin_grass", col, gp, np.stack([gx, gy, np.full(k, 0.06)], 1)[ok], rng.uniform(0.5, 1.4, k)[ok])
    # the tractor
    S["tractor"] = tractor(col)
    place(S, planted_to)
    if dawn:
        scene.view_settings.exposure = 0.35
        _far_trees(S, col, rng)
        _sun(col, A, 5.0, (1.0, 0.66, 0.38), 1.2)
        S["fade"] = lambda m: _fade(m, A, 0.0030, 25.0)
        for m in list(bpy.data.materials):
            if m.users and m.node_tree:
                S["fade"](m)
    else:
        _sun(col, A, 12.5, (1.0, 0.82, 0.60), 0.8)
        S["fade"] = lambda m: None


def _far_trees(S, col, rng):
    """Hedges and trees along the far edge of the field and on the rise behind it."""
    bark, leaf = tree_mats((0.030, 0.045, 0.014))
    pr = [tree(f"far_tree{k}", col, bark, leaf, 20 + k, 10.0, 3200) for k in range(5)]
    k = 520
    a = rng.uniform(-0.95, 0.95, k)
    ring = rng.choice([0, 1, 2], k, p=[0.5, 0.3, 0.2])
    r = np.array([330.0, 470.0, 700.0])[ring] + rng.normal(0, 7, k) + 40 * np.sin(a * 5 + ring)
    keep = fbm(a * 9, ring * 5.0, 1.0, 2) > -0.25
    x, y = r * np.cos(a), r * np.sin(a)
    far = np.clip((r - 260) / 700, 0, 1)
    z = far * far * (20 + 26 * fbm(x, y, 0.0035, 3, 0.5, 5.0)) - 1.6
    S["trees"] = LP.scatter("far_trees", col, pr, np.stack([x, y, z], 1)[keep], np.stack([sw_ := rng.uniform(0.9, 1.9, k), sw_, rng.uniform(0.6, 1.25, k)], 1)[keep])


# ----------------------------------------------------------------------------- GROUND

BX, BY, BZ = 31.0, 17.0, -15.0          # half length, depth (y 0..17) and underside of the block
ROD_L, ROD_R = (-25.0, -4.9), (25.0, -5.3)      # (x, z) of the feet of the two copper rods in the cut face
POLES = (-25.0, -15.0, -5.0, 5.0, 15.0, 25.0)
POLE_Y, POLE_H = 1.7, 6.6               # the pole line stands 1.7 m behind the cut face
#         top of the layer (stratigraphic depth), how far it stands out of the face
LAYERS = [(0.0, 0.02), (0.42, -0.06), (1.65, 0.00), (3.05, 0.22), (5.4, -0.10), (6.5, 0.27), (8.8, -0.12), (9.6, 0.20), (11.4, 0.42), (30.0, 0.42)]


def _top(x, y):
    """The lie of the land on the block."""
    return 0.45 * fbm(x, y, 0.055, 3, 0.5, 8.0) + 0.30 * np.sin(np.asarray(x) * 0.10 + 1.0) + 0.05 * fbm(x, y, 0.8, 3) + 0.05 * np.asarray(y) * 0.6


def _strat(x, y, z):
    """Stratigraphic depth: which layer a point is in. Soils follow the ground, rock is folded, tilted and faulted."""
    D = _top(x, y) - z
    k = np.clip((D - 0.9) / 6.0, 0, 1)
    k = k * k * (3 - 2 * k)
    xf = x - 9.0 - 0.42 * (z + 7) + 0.5 * (y - 5)                        # the fault plane
    W = 1.15 * np.sin(x * 0.105 + 0.12 * y + 0.4) + 0.75 * fbm(x, y * 0.7, 0.075, 3, 0.5, 2.0) + 0.030 * x + np.where(xf > 0, 0.85, 0.0)
    return D + k * W + (0.55 * k * fbm(x + 0.6 * y, D * 1.7, 0.085, 3, 0.5, 31.0) + 0.09 * fbm(x + y, z, 0.7, 4, 0.6)) * np.clip(D / 1.2, 0, 1)


def _hash(a, b=0.0):
    v = np.sin(np.asarray(a) * 127.1 + np.asarray(b) * 311.7) * 43758.5453
    return v - np.floor(v)


def _relief(q, z, S_):
    """How far the face stands out at a point; q runs along the face."""
    t, r = np.array([a for a, _ in LAYERS]), np.array([b for _, b in LAYERS])
    idx = np.clip(np.searchsorted(t, S_, side="right") - 1, 0, len(t) - 2)
    nxt = np.clip((S_ - (t[idx + 1] - 0.10)) / 0.10, 0, 1)
    h = r[idx] * (1 - nxt) + r[np.minimum(idx + 1, len(r) - 1)] * nxt
    h = h + 0.10 * fbm(q, z, 0.30, 3, 0.5, 4.0) + 0.028 * fbm(q, z, 2.6, 3, 0.6, 6.0)
    # beds and upright joints in the hard layers; most joints are tight, a few stand open, no two beds alike
    for lo, hi, bed, wide, amp in ((3.05, 5.4, 0.95, 4.6, 0.10), (6.5, 8.8, 1.15, 2.6, 0.14), (9.6, 11.4, 1.3, 5.0, 0.10)):
        m = (S_ > lo) & (S_ < hi)
        sb = (S_ - lo) / bed + 0.42 * fbm(q, S_ * 0.6, 0.13, 3, 0.5, lo)
        b, fb = np.floor(sb), np.mod(sb, 1)
        cx = q / (wide * (0.6 + 0.9 * _hash(b, lo + 3.0))) + 7.3 * _hash(b, lo) + 0.55 * fbm(q, z * 0.5, 0.35, 3, 0.5, lo) + (0.30 * _hash(b, 5.0) - 0.1) * fb
        c, fx = np.floor(cx), np.mod(cx, 1)
        ex, eb = np.minimum(fx, 1 - fx) * wide, np.minimum(fb, 1 - fb) * bed
        near = np.where(fx > 0.5, c + 1, c)
        wide_open = np.clip(_hash(near, b + 0.7) * 1.8 - 0.9, 0, 1) * np.clip(0.5 + 1.5 * fbm(q, z, 0.7, 2, 0.5, 11.0), 0, 1)
        part = np.clip(0.45 + 1.4 * fbm(q, z * 0.3, 0.28, 3, 0.5, 13.0), 0.05, 1)
        blk = amp * (_hash(c + 0.37, b + lo) - 0.5) * 1.5 + amp * 0.5 * (_hash(b, lo + 9.0) - 0.5)
        h = h + np.where(m, blk * np.clip(np.minimum(ex, eb) / 0.16, 0, 1) - 0.10 * wide_open * np.exp(-(ex / 0.05) ** 2) - 0.055 * part * np.exp(-(eb / 0.05) ** 2), 0)
    # bedrock: big broken faces between slanting fractures
    m = S_ > 11.4
    for ang, sp, sd in ((62.0, 3.3, 1.0), (-24.0, 2.7, 2.0), (100.0, 5.2, 3.0)):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        t_ = (q * ca + z * sa) / sp + 0.35 * fbm(q, z, 0.22, 3, 0.55, sd)
        c, f = np.floor(t_), np.mod(t_, 1)
        e = np.minimum(f, 1 - f) * sp
        on = np.clip(0.2 + 2.2 * fbm(q, z, 0.20, 2, 0.5, 20 + sd), 0, 1)
        h = h + np.where(m, 0.22 * (_hash(c, sd) - 0.5) * np.clip(e / 0.2, 0, 1) + 0.16 * (f - 0.5) * (_hash(c, sd + 5) - 0.5) - 0.10 * on * np.exp(-(e / 0.05) ** 2), 0)
    h = h + np.where(S_ > 3.05, 0.05 * fbm(q, z, 1.4, 4, 0.65, 15.0), 0)
    # thin leaves of shale
    m = (S_ > 5.4) & (S_ < 6.5)
    h = h + np.where(m, 0.05 * (_hash(np.floor(S_ / 0.085)) - 0.5) + 0.03 * fbm(q, S_ * 7, 0.6, 2), 0)
    # a bit of soil has slumped and washed: rills in the soft top
    h = h + 0.07 * fbm(q * 1.0, z * 0.18, 1.7, 3, 0.55, 9.0) * np.clip((3.2 - S_) / 1.5, 0, 1)
    return h


def face_y(x, z):
    """The y of the front cut face at (x, z) (numpy arrays): negative = toward the camera."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    k = np.clip((BX - np.abs(x)) / 0.6, 0, 1) * np.clip((_top(x, 0) - z) / 0.25, 0, 1)
    return -_relief(x, z, _strat(x, 0.0, z)) * k


def _gold_ctl():
    """The one node group that holds the current's Value nodes: "current", "wire", "phase", "reach"."""
    g = bpy.data.node_groups.new("land_gold", "ShaderNodeTree")
    nd = e2f.Nodes(g)
    out = nd.new("NodeGroupOutput")
    for n, v in (("current", 1.0), ("wire", 0.0), ("phase", 0.0), ("reach", 1.0)):
        g.interface.new_socket(n, in_out="OUTPUT", socket_type="NodeSocketFloat")
        nd.l.new(value(nd, n, v), out.inputs[n])
    return g


def _ctl(nd, g):
    n = nd.new("ShaderNodeGroup")
    n.node_tree = g
    return n.outputs


def _pulse(nd, u, phase, fine=True):
    """Brightness of the stream at u meters along it: packets of charge running forward, with a steady glow under them."""
    def n1(scale, sp):
        t = nd.new("ShaderNodeTexNoise", noise_dimensions="1D", inputs={"Scale": scale, "Detail": 2.0, "Roughness": 0.6})
        nd.l.new(nd.math("SUBTRACT", u, nd.math("MULTIPLY", phase, sp)), t.inputs["W"])
        return t.outputs[0]
    a = smooth(nd, n1(0.55, 1.0), 0.42, 0.72)
    if not fine:
        return nd.math("ADD", 0.50, nd.math("MULTIPLY", a, 0.75))
    b = smooth(nd, n1(2.6, 1.25), 0.45, 0.75)
    return nd.math("ADD", 0.34, nd.math("ADD", nd.math("MULTIPLY", a, 0.75), nd.math("MULTIPLY", b, 0.45)))


def _level(nd, C, kind, u, total):
    """How bright a part of the current is, before the packets: main / mid (between the rods) / branch / wire."""
    if kind == "wire":
        head = nd.math("MULTIPLY", C["wire"], total + 1.5)
        k = smooth(nd, nd.math("SUBTRACT", head, u), 0.0, 1.2)
        tip = nd.math("MULTIPLY", nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("SUBTRACT", head, 1.0), u)), -1.1)), 1.6)
        on = nd.math("MULTIPLY", smooth(nd, C["wire"], 0.0, 0.01), nd.math("ADD", k, nd.math("MULTIPLY", tip, smooth(nd, C["wire"], 1.0, 0.94))))
        return nd.math("MULTIPLY", on, C["current"])
    k = nd.math("MULTIPLY", C["current"], smooth(nd, nd.math("SUBTRACT", nd.math("MULTIPLY", C["reach"], total + 1.5), u), 0.0, 1.5))
    if kind == "branch":
        k = nd.math("MULTIPLY", k, nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", C["wire"], 0.95)))
    return k


def _gold_mat(name, g, kind, total, halo=False, gain=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    C = _ctl(nd, g)
    u = attr(nd, "u")
    k = _level(nd, C, kind, u, total)
    if kind == "main":
        k = nd.math("MULTIPLY", k, nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", nd.math("MULTIPLY", attr(nd, "mid"), C["wire"]), 0.90)))
    if kind == "branch":
        k = nd.math("MULTIPLY", k, attr(nd, "mid"))
    p = _pulse(nd, u, C["phase"], not halo)
    st = nd.math("MULTIPLY", nd.math("MULTIPLY", k, p), gain)
    face = nd.math("SUBTRACT", 1.0, nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"], clamp=True)
    em = nd.new("ShaderNodeEmission")
    tr = nd.new("ShaderNodeBsdfTransparent")
    if halo and kind == "wire":                          # laid over the pale sky, not added to it, or it would go white
        nd.set(em, "Color", e2f.rgba(*GOLD))
        nd.set(em, "Strength", 1.15)
        mx = nd.new("ShaderNodeMixShader")
        nd.l.new(nd.math("MULTIPLY", st, nd.math("POWER", face, 6.0), clamp=True), mx.inputs[0])
        nd.l.new(tr.outputs[0], mx.inputs[1])
        nd.l.new(em.outputs[0], mx.inputs[2])
        nd.l.new(mx.outputs[0], out.inputs["Surface"])
    elif halo:
        nd.set(em, "Color", e2f.rgba(*GOLD))
        nd.set(em, "Strength", nd.math("MULTIPLY", st, nd.math("POWER", face, 7.0)))
        ad = nd.new("ShaderNodeAddShader")
        nd.l.new(em.outputs[0], ad.inputs[0])
        nd.l.new(tr.outputs[0], ad.inputs[1])
        nd.l.new(ad.outputs[0], out.inputs["Surface"])
    else:
        nd.set(em, "Color", nd.mix(nd.math("MULTIPLY", p, nd.math("POWER", face, 3.0), clamp=True), e2f.rgba(*GOLD), e2f.rgba(*GOLD_HOT)))
        nd.set(em, "Strength", st)
        mx = nd.new("ShaderNodeMixShader")
        nd.l.new(nd.math("MULTIPLY", k, 3.0, clamp=True), mx.inputs[0])
        nd.l.new(tr.outputs[0], mx.inputs[1])
        nd.l.new(em.outputs[0], mx.inputs[2])
        nd.l.new(mx.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat


def _mat_rock(g, totals):
    """The cut face, colored by the "strat" attribute (so the layers stay sharp whatever the mesh), plus the light the
    current throws on the stone round it."""
    mat, nd, b = e2f.material("land_rock", Roughness=0.9)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    n1, n2, n3 = nd.noise(0.5, 6.0, 0.62, co), nd.noise(3.5, 6.0, 0.68, co), nd.noise(17.0, 5.0, 0.70, co)
    st = attr(nd, "strat")

    def tilt(deg):
        m = nd.new("ShaderNodeMapping")
        m.inputs["Rotation"].default_value = (0, math.radians(deg), 0)
        nd.l.new(co, m.inputs["Vector"])
        return m.outputs["Vector"]

    # layer edges are ragged where soft, crisp where hard
    sw = nd.math("ADD", st, nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(1.6, 4.0, 0.55, co), 0.5), 0.16))
    q = nd.math("ADD", s["X"], s["Y"])
    uv = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("MULTIPLY", q, 0.10), uv.inputs["X"])
    nd.l.new(nd.math("MULTIPLY", st, 1.0), uv.inputs["Y"])
    bedA, bedB = nd.noise(3.0, 5.0, 0.65, uv.outputs[0]), nd.noise(13.0, 4.0, 0.6, uv.outputs[0])
    R = 16.0
    edge = lambda d: d / R
    cols = [(0.42, (0.030, 0.019, 0.012)), (1.65, (0.170, 0.092, 0.048)), (3.05, (0.235, 0.180, 0.120)), (5.4, (0.360, 0.240, 0.130)), (6.5, (0.078, 0.073, 0.073)), (8.8, (0.285, 0.265, 0.228)), (9.6, (0.165, 0.076, 0.050)),
            (11.4, (0.340, 0.268, 0.180)), (16.0, (0.115, 0.108, 0.108))]
    stops, prev = [], 0.0
    for d, c in cols:
        stops += [(edge(prev) + (0.0012 if prev else 0), c), (edge(d) - 0.0012, c)]
        prev = d
    base = nd.ramp(nd.math("DIVIDE", sw, R), stops)
    # beds: light and dark bands that follow the folds
    band = nd.math("ADD", nd.math("MULTIPLY", smooth(nd, bedA, 0.30, 0.70), 0.62), nd.math("MULTIPLY", smooth(nd, bedB, 0.30, 0.70), 0.38))
    sed = nd.math("MULTIPLY", smooth(nd, sw, 2.9, 3.2), smooth(nd, sw, 11.5, 11.2))
    c = mul(nd, base, nd.mixf(sed, 1.0, nd.math("ADD", 0.50, nd.math("MULTIPLY", band, 0.95))))
    iron = nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, bedA, 0.58, 0.68), smooth(nd, n1, 0.40, 0.60)), nd.math("MULTIPLY", smooth(nd, sw, 3.0, 3.2), smooth(nd, sw, 5.5, 5.3)))
    c = nd.mix(nd.math("MULTIPLY", iron, 0.65), c, e2f.rgba(0.29, 0.085, 0.022))
    # till: small stones of many colors in a sandy matrix
    vo = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 4.2, "Randomness": 1.0})
    nd.l.new(co, vo.inputs["Vector"])
    till = nd.math("MULTIPLY", smooth(nd, sw, 1.25, 1.9), smooth(nd, sw, 3.12, 3.0))
    peb = nd.math("MULTIPLY", nd.math("LESS_THAN", nd.math("ADD", vo.outputs["Distance"], nd.math("MULTIPLY", n2, 0.2)), 0.47), till)
    pc = P._sep(nd, vo.outputs["Color"])
    pcol = nd.mix(pc["X"], e2f.rgba(0.10, 0.09, 0.085), e2f.rgba(0.40, 0.34, 0.27))
    c = nd.mix(nd.math("MULTIPLY", peb, 0.40), c, pcol)
    # bedrock: speckled, cut by pale veins
    gran = smooth(nd, sw, 11.35, 11.5)
    sp = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 11.0})
    nd.l.new(co, sp.inputs["Vector"])
    spc = P._sep(nd, sp.outputs["Color"])["X"]
    gc = nd.ramp(spc, [(0.0, e2f.rgba(0.035, 0.034, 0.036)), (0.45, e2f.rgba(0.110, 0.100, 0.098)), (0.75, e2f.rgba(0.185, 0.140, 0.120)), (1.0, e2f.rgba(0.30, 0.285, 0.27))])
    c = nd.mix(nd.math("MULTIPLY", gran, 0.75), c, gc)
    vein = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.noise(0.30, 4.0, 0.50, P._map(nd, tilt(35), (0.16, 1.0, 1.0))), 0.5))
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, vein, 0.0080, 0.002), nd.math("MULTIPLY", gran, smooth(nd, n1, 0.42, 0.56))), 0.75), c, e2f.rgba(0.52, 0.48, 0.43))
    calc = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.noise(0.45, 3.0, 0.5, P._map(nd, tilt(-70), (0.22, 1.0, 1.0), (3, 1, 7))), 0.5))
    lime = nd.math("MULTIPLY", smooth(nd, sw, 6.5, 6.6), smooth(nd, sw, 8.8, 8.7))
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, calc, 0.007, 0.001), nd.math("MULTIPLY", lime, smooth(nd, n1, 0.48, 0.60))), 0.6), c, e2f.rgba(0.60, 0.57, 0.51))
    # weathering: blotches, dust on the ledges, damp streaks running down, scratches of the digger
    c = mul(nd, c, nd.math("ADD", 0.40, nd.math("MULTIPLY", n1, 1.20)))
    c = mul(nd, c, nd.math("ADD", 0.62, nd.math("MULTIPLY", n3, 0.76)))
    damp = smooth(nd, nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (0.55, 0.55, 0.05))), 0.53, 0.70)
    c = nd.mix(nd.math("MULTIPLY", damp, 0.42), c, mul(nd, c, 0.36))
    up = P._sep(nd, nd.new("ShaderNodeNewGeometry").outputs["Normal"])["Z"]
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, up, 0.25, 0.75), 0.55), c, e2f.rgba(0.27, 0.20, 0.135))
    ao = smooth(nd, attr(nd, "relief"), -0.20, 0.10)
    c = mul(nd, c, nd.math("ADD", 0.50, nd.math("MULTIPLY", ao, 0.50)))
    nd.set(b, "Base Color", c)
    nd.set(b, "Roughness", nd.mixf(damp, 0.93, 0.62))
    # broken surface: chips of two sizes, longer along the beds, deeper in the hard layers; soft layers stay crumbly
    wob = nd.new("ShaderNodeVectorMath", operation="ADD")
    sv = nd.new("ShaderNodeVectorMath", operation="SCALE", inputs={"Scale": 0.55})
    nd.l.new(nd.noise(1.3, 4.0, 0.6, co, out="Color"), sv.inputs[0])
    bv = nd.new("ShaderNodeCombineXYZ")                 # coordinates that follow the folds
    nd.l.new(q, bv.inputs["X"])
    nd.l.new(st, bv.inputs["Y"])
    nd.l.new(bv.outputs[0], wob.inputs[0])
    nd.l.new(sv.outputs[0], wob.inputs[1])

    def chips(scale, stretch):
        v = nd.new("ShaderNodeTexVoronoi", feature="F1", distance="MANHATTAN", inputs={"Scale": scale, "Randomness": 1.0})
        nd.l.new(P._map(nd, wob.outputs[0], (1.0 / stretch, 1.0, 1.0)), v.inputs["Vector"])
        return v.outputs["Distance"]

    hard = nd.math("MAXIMUM", gran, nd.math("MAXIMUM", lime, nd.math("MULTIPLY", sed, 0.55)))
    h = nd.math("MULTIPLY", nd.math("ADD", nd.math("MULTIPLY", chips(1.7, 2.4), 0.9), nd.math("MULTIPLY", chips(5.5, 1.8), 0.32)), nd.math("ADD", 0.22, nd.math("MULTIPLY", hard, 0.78)))
    crack = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.noise(0.42, 1.5, 0.45, P._map(nd, wob.outputs[0], (0.55, 1.0, 1.0), (5, 2, 0))), 0.5))
    h = nd.math("SUBTRACT", h, nd.math("MULTIPLY", nd.math("MULTIPLY", smooth(nd, crack, 0.007, 0.0), nd.math("MULTIPLY", hard, smooth(nd, n1, 0.46, 0.58))), 0.40))
    h = nd.math("ADD", h, nd.math("ADD", nd.math("MULTIPLY", n2, 0.40), nd.math("MULTIPLY", n3, 0.10)))
    h = nd.math("ADD", nd.math("ADD", h, nd.math("MULTIPLY", nd.math("MULTIPLY", bedB, sed), 0.22)), nd.math("MULTIPLY", peb, 0.35))
    nd.set(b, "Normal", nd.bump(h, strength=0.85, distance=0.10))
    # the current's light on the stone
    C = _ctl(nd, g)
    mid = nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", nd.math("MULTIPLY", attr(nd, "m_mid"), C["wire"]), 0.90))

    slow = nd.math("ADD", 0.55, nd.math("MULTIPLY", nd.noise(0.35, 2.0, 0.5, P._map(nd, co, (1, 1, 1))), 0.6))

    def fall(d, r):
        return nd.math("ADD", nd.math("EXPONENT", nd.math("MULTIPLY", d, -1.0 / r)), nd.math("MULTIPLY", nd.math("EXPONENT", nd.math("MULTIPLY", d, -0.30 / r)), 0.16))

    e = nd.math("MULTIPLY", nd.math("MULTIPLY", _level(nd, C, "main", attr(nd, "m_u"), totals["main"]), mid), nd.math("MULTIPLY", fall(attr(nd, "m_d"), 0.30), slow))
    e = nd.math("ADD", e, nd.math("MULTIPLY", nd.math("MULTIPLY", _level(nd, C, "branch", attr(nd, "b_u"), totals["main"]), attr(nd, "b_k")), nd.math("MULTIPLY", fall(attr(nd, "b_d"), 0.22), 0.45)))
    e = nd.math("ADD", e, nd.math("MULTIPLY", _level(nd, C, "wire", attr(nd, "r_u"), totals["wire"]), nd.math("MULTIPLY", fall(attr(nd, "r_d"), 0.30), slow)))
    lit = nd.mix(0.55, mul(nd, c, 3.2), e2f.gray(0.55))
    nd.set(b, "Emission Color", mul(nd, lit, e2f.rgba(*GOLD)))
    nd.set(b, "Emission Strength", nd.math("MULTIPLY", e, 1.05))
    mat.cycles.emission_sampling = "NONE"
    return mat


def _polyline(p, h=0.10):
    """Points every h meters along a polyline."""
    p = np.asarray(p, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.arange(0, s[-1], h)
    return np.stack([np.interp(t, s, p[:, k]) for k in range(p.shape[1])], 1), t


def _paths():
    """The current's way through the rock (x, z), its dead ends, and the way over the wire (x, y, z)."""
    t = np.linspace(-BX - 1.5, BX + 1.5, 1400)
    e = np.clip((BX - 2.5 - np.abs(t)) / 4.0, 0, 1)
    x = t + e * (1.25 * np.sin(t * 0.92 + 0.6) + 0.45 * np.sin(t * 2.3))
    z = -6.9 + (0.35 + 0.65 * e) * 2.1 * np.sin(0.31 * t + 0.5) + 1.25 * np.sin(0.83 * t + 2.0) + 0.45 * np.sin(2.15 * t) + 0.26 * fbm(t, t * 0, 1.8, 5, 0.68, 1.0)
    for fx, fz in (ROD_L, ROD_R):
        w = np.exp(-((t - fx) / 2.0) ** 2)
        x, z = x * (1 - w) + fx * w, z * (1 - w) + fz * w
    ok = np.abs(x) < BX - 0.02
    main, u = _polyline(np.stack([x, z], 1)[ok])
    rng = np.random.default_rng(12)
    br = []
    for k, t0 in enumerate((-20.5, -14.0, -9.0, -3.2, 2.5, 7.5, 13.0, 18.8)):
        i = int(np.argmin(np.abs(main[:, 0] - t0)))
        up = 1 if main[i, 1] < -7.0 else -1
        if k in (2, 5):
            up = -up
        a, p, pts = math.radians(28 if up > 0 else -32), main[i].copy(), [main[i].copy()]
        for _ in range(int(rng.uniform(26, 48))):
            a += rng.normal(0, 0.30) + (math.radians(35) * up - a) * 0.12
            p = p + 0.14 * np.array([math.cos(a), math.sin(a)])
            if p[1] > -2.2 or p[1] < BZ + 1.2:
                break
            pts.append(p.copy())
        b, bu = _polyline(pts, 0.08)
        br.append((b, bu + u[i], 1 - bu / max(bu[-1], 0.1)))
    return main, u, br


def _wire_path():
    pts = []
    (xl, zl), (xr, zr) = ROD_L, ROD_R
    ez = lambda x, y: float(_top(x, y))
    top = [Vector((x, POLE_Y, ez(x, POLE_Y) + POLE_H)) for x in POLES]
    y0 = lambda x, z: float(face_y(x, z)) - 0.055
    down = lambda xf, zf: [(xf, y0(xf, z), z) for z in np.linspace(zf, ez(xf, 0) - 0.05, 40)] + [(xf, -0.12, ez(xf, 0) + 0.38), (xf, 0.15, ez(xf, 0) + 0.30), (xf, POLE_Y - 0.75, ez(xf, 0.9) + 0.10), (xf, POLE_Y - 0.19, ez(xf, POLE_Y) + 0.12),
                                                                              (xf, POLE_Y - 0.16, ez(xf, POLE_Y) + POLE_H - 0.9), (xf, POLE_Y - 0.10, ez(xf, POLE_Y) + POLE_H - 0.15)]
    pts += down(xl, zl)
    for a, b in zip(top, top[1:]):
        for k in range(24):
            t = k / 24
            p = a.lerp(b, t)
            pts.append((p.x, p.y, p.z - 0.42 * 4 * t * (1 - t)))
    pts.append(tuple(top[-1]))
    pts += down(xr, zr)[::-1]
    return _polyline(pts, 0.12)


def _near(px, pz, path):
    """Distance to, and index of, the nearest point of a path, for arrays of points (in blocks, to spare memory)."""
    d, ix = np.full(len(px), 99.0, np.float32), np.zeros(len(px), int)
    a, b = path[:, 0].astype(np.float32), path[:, 1].astype(np.float32)
    px, pz = px.astype(np.float32), pz.astype(np.float32)
    for k in range(0, len(px), 40000):
        q = (px[k:k + 40000, None] - a) ** 2 + (pz[k:k + 40000, None] - b) ** 2
        i = q.argmin(1)
        ix[k:k + 40000], d[k:k + 40000] = i, np.sqrt(q[np.arange(len(i)), i])
    return d, ix


def _sparks(S, name, col, pts, mat, count, r, spread, kind):
    """Grains of light running along a path (geometry nodes): Value nodes "current", "wire", "phase", "reach" as in the
    shader group; ground_keys() sets both."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [(i, i + 1) for i in range(len(pts) - 1)], [])
    o = e2f.link(bpy.data.objects.new(name, me), col)
    L = float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(g)
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    V = {}
    for n, v in (("current", 1.0), ("wire", 0.0), ("phase", 0.0), ("reach", 1.0)):
        V[n] = value(nd, n, v)
        S["ctl"][n].append(V[n])
    cur = nd.new("GeometryNodeMeshToCurve")
    nd.l.new(gi.outputs[0], cur.inputs[0])
    po = nd.new("GeometryNodePoints")
    po.inputs["Count"].default_value = count

    def rnd(lo, hi, seed, kind="FLOAT"):
        n = nd.new("FunctionNodeRandomValue", data_type=kind)
        e = [s for s in n.inputs if s.enabled]
        e[0].default_value, e[1].default_value = lo, hi
        n.inputs["Seed"].default_value = seed
        return next(s for s in n.outputs if s.enabled)

    f = nd.math("FRACT", nd.math("ADD", rnd(0.0, 1.0, 1), nd.math("DIVIDE", nd.math("MULTIPLY", V["phase"], rnd(0.75, 1.45, 2)), L)))
    sm = nd.new("GeometryNodeSampleCurve", mode="FACTOR")
    nd.l.new(cur.outputs[0], sm.inputs[0])
    nd.l.new(f, sm.inputs["Factor"])
    off = rnd((-spread, -spread * 0.9, -spread), (spread, -0.01, spread), 3, "FLOAT_VECTOR")
    va = nd.new("ShaderNodeVectorMath", operation="ADD")
    nd.l.new(sm.outputs["Position"], va.inputs[0])
    nd.l.new(off, va.inputs[1])
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(po.outputs[0], sp.inputs[0])
    nd.l.new(va.outputs[0], sp.inputs["Position"])
    ico = nd.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 1.0
    ico.inputs["Subdivisions"].default_value = 1
    mt = nd.new("GeometryNodeSetMaterial")
    nd.l.new(ico.outputs["Mesh"], mt.inputs["Geometry"])
    mt.inputs["Material"].default_value = mat
    lim = V["wire"] if kind == "wire" else V["reach"]
    size = nd.math("MULTIPLY", nd.math("MULTIPLY", rnd(r[0], r[1], 4), nd.math("MINIMUM", V["current"], 1.0)), nd.math("LESS_THAN", f, lim))
    if kind == "main":                                   # between the rods the grains thin out when the wire takes over
        x = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(sm.outputs["Position"], x.inputs[0])
        inside = nd.math("LESS_THAN", nd.math("ABSOLUTE", x.outputs["X"]), abs(ROD_L[0]))
        gone = nd.math("MULTIPLY", inside, nd.math("LESS_THAN", rnd(0.0, 0.92, 5), V["wire"]))
        size = nd.math("MULTIPLY", size, nd.math("SUBTRACT", 1.0, gone))
    ip = nd.new("GeometryNodeInstanceOnPoints")
    nd.l.new(sp.outputs[0], ip.inputs["Points"])
    nd.l.new(mt.outputs[0], ip.inputs["Instance"])
    nd.l.new(size, ip.inputs["Scale"])
    nd.l.new(ip.outputs[0], go.inputs[0])
    o.modifiers.new("sparks", "NODES").node_group = g
    o.visible_shadow = o.visible_diffuse = False
    return o


def _build_ground(S, scene, col, wire, current):
    A = S["air"] = DAY_AIR
    _world(scene, A)
    _sun(col, A, 4.3, (1.0, 0.92, 0.80), 3.0)
    rng = np.random.default_rng(6)
    g = _gold_ctl()
    S["gold"] = g
    S["ctl"] = {n: [g.nodes[n].outputs[0]] for n in ("current", "wire", "phase", "reach")}
    main, mu, br = _paths()
    wp, wu = _wire_path()
    S["wire_length"], S["rock_length"] = float(wu[-1]), float(mu[-1])
    tot = {"main": float(mu[-1]), "wire": float(wu[-1])}
    rock = _mat_rock(g, tot)

    # ---- the cut faces: front, and both ends
    def face(name, q, fixed):
        """fixed None: the front (q = x); -1 or 1: the end at x = fixed * BX (q = y)."""
        t = np.linspace(0, 1, 290) ** 1.12
        Q, T = np.meshgrid(q, t, indexing="ij")
        X = Q if fixed is None else np.full_like(Q, fixed * BX)
        Yb = np.zeros_like(Q) if fixed is None else Q
        ZT = _top(X, Yb)
        Z = ZT + T * (BZ - ZT)
        S_ = _strat(X, Yb, Z)
        along = X if fixed is None else 40.0 * fixed + Yb
        rel = _relief(along, Z, S_)
        k = np.clip((ZT - Z) / 0.25, 0, 1) * (np.clip((BX - np.abs(Q)) / 0.6, 0, 1) if fixed is None else np.clip(np.minimum(Q, BY - Q) / 0.6, 0, 1))
        V = np.stack([X, -rel * k, Z], -1) if fixed is None else np.stack([X + fixed * rel * k, Yb, Z], -1)
        V = V.reshape(-1, 3)
        at = {"strat": S_, "relief": rel}
        if fixed is None:
            px, pz = V[:, 0], V[:, 2]
            d, i = _near(px, pz, main)
            at.update(m_d=d, m_u=mu[i], m_mid=1 / (1 + np.exp(np.clip((np.abs(main[i, 0]) - 25.0) * 3, -30, 30))))
            bp, bu, bk = np.concatenate([b for b, _, _ in br]), np.concatenate([b for _, b, _ in br]), np.concatenate([b for _, _, b in br])
            d, i = _near(px, pz, bp)
            at.update(b_d=d, b_u=bu[i], b_k=bk[i])
            buried = wp[:, 1] < 0.0
            d, i = _near(px, pz, wp[buried][:, [0, 2]])
            at.update(r_d=d, r_u=wu[buried][i])
        else:
            for n in ("m_d", "b_d", "r_d"):
                at[n] = np.full(len(V), 99.0)
            for n in ("m_u", "b_u", "r_u", "m_mid", "b_k"):
                at[n] = np.zeros(len(V))
        return LP.mesh_np(name, V, LP.grid_faces(len(q), len(t), flip=(fixed == 1)), col, [rock], at)

    S["face"] = face("cut_face", np.linspace(-BX, BX, 1129), None)
    S["ends"] = [face(f"cut_end_{k}", np.linspace(0, BY, 228), k) for k in (-1, 1)]

    # ---- the land on top
    gx, gy = np.linspace(-BX, BX, 518), np.linspace(0, BY, 143)
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    tm, nd, b = e2f.material("land_turf", Roughness=0.95)
    co = e2f.object_coords(nd)
    c = nd.mix(nd.noise(0.5, 6.0, 0.7, co), e2f.rgba(0.040, 0.050, 0.016), e2f.rgba(0.130, 0.110, 0.050))
    nd.set(b, "Base Color", nd.mix(smooth(nd, nd.noise(6.0, 5.0, 0.7, co), 0.55, 0.70), c, e2f.rgba(0.045, 0.028, 0.016)))
    LP.mesh_np("turf", np.stack([X, Y, _top(X, Y)], -1).reshape(-1, 3), LP.grid_faces(len(gx), len(gy)), col, [tm])
    gm = LP.mat_grass(green=(0.105, 0.150, 0.038), dry=(0.360, 0.300, 0.140), dryness=0.46)
    gp = [LP.grass_tuft(f"g{k}", col, gm, 90 + k, 18, 0.34, 0.15, 0.011) for k in range(6)]
    k = 60000
    x, y = rng.uniform(-BX, BX, k), BY * rng.random(k) ** 1.5
    ok = fbm(x, y, 0.35, 3) + 0.35 * rng.random(k) > -0.12
    x, y = x[ok], y[ok]
    sz = rng.uniform(0.55, 1.25, len(x)) * (0.85 + 0.5 * fbm(x, y, 0.18, 2, 0.5, 3.0))
    P0 = np.stack([x, y, _top(x, y)], 1)
    R0 = np.stack([np.zeros(len(x)), np.zeros(len(x)), rng.uniform(0, 6.28, len(x))], 1)
    # the lip: turf hanging over the cut, on the front and the ends
    k = 5200
    lx, ly = rng.uniform(-BX, BX, k), rng.uniform(-0.07, 0.03, k)
    P1 = np.stack([lx, ly, _top(lx, 0) - rng.uniform(0.0, 0.10, k)], 1)
    R1 = np.stack([rng.uniform(0.2, 1.25, k), np.zeros(k), rng.uniform(-0.6, 0.6, k)], 1)
    k = 1300
    ey, es = rng.uniform(0, BY, k), rng.choice([-1.0, 1.0], k)
    P2 = np.stack([es * (BX + rng.uniform(-0.03, 0.06, k)), ey, _top(es * BX, ey) - rng.uniform(0, 0.10, k)], 1)
    R2 = np.stack([np.zeros(k), es * rng.uniform(0.2, 1.2, k), rng.uniform(-0.6, 0.6, k)], 1)
    S["grass"] = LP.scatter("grass", col, gp, np.concatenate([P0, P1, P2]), np.concatenate([sz, rng.uniform(0.5, 1.0, len(P1)), rng.uniform(0.5, 1.0, len(P2))]), np.concatenate([R0, R1, R2]))
    # a few bushes and small trees toward the back
    bark, leaf = tree_mats((0.070, 0.105, 0.028))
    pr = [tree(f"block_tree{k}", col, bark, leaf, 50 + k, 1.0, 11000) for k in range(4)]
    tx = np.array([-28.5, -20.5, -18.8, -9.5, 0.5, 2.2, 11.0, 19.5, 21.4, 28.0, -13.5, 7.5, 25.0, -24.0, -4.0, 15.5])
    ty = np.array([13.5, 14.8, 12.6, 14.5, 13.2, 15.2, 14.6, 13.0, 15.0, 14.0, 9.5, 10.5, 8.8, 7.5, 8.2, 7.6])
    th = np.array([3.6, 4.4, 3.2, 3.9, 4.6, 3.4, 4.2, 3.5, 4.5, 3.8, 1.0, 0.9, 1.1, 0.8, 0.7, 0.8])
    S["trees"] = LP.scatter("block_trees", col, pr, np.stack([tx, ty, _top(tx, ty) - 0.05], 1), th)

    # ---- roots in the topsoil and subsoil
    V, F, n0 = [], [], 0
    for k in range(420):
        x, z = rng.uniform(-BX + 0.7, BX - 0.7), 0.0
        z = float(_top(x, 0)) - rng.uniform(0.05, 0.35)
        big = rng.random() < 0.12
        a, pts = -math.pi / 2 + rng.normal(0, 0.5), []
        for _ in range(int(rng.uniform(8, 20) * (1.6 if big else 1))):
            pts.append((x, z))
            a += rng.normal(0, 0.35) + (-math.pi / 2 - a) * 0.08
            x += 0.085 * math.cos(a)
            z += 0.085 * math.sin(a)
        pts = np.array(pts)
        p3 = np.stack([pts[:, 0], face_y(pts[:, 0], pts[:, 1]) - 0.012 - 0.05 * np.abs(np.sin(np.arange(len(pts)) * 0.55 + k)), pts[:, 1]], 1)
        v, f, _ = LP.tube_np(p3, np.linspace(0.030 if big else 0.012, 0.004, len(p3)), 5)
        V.append(v)
        F.append(f + n0)
        n0 += len(v)
    LP.mesh_np("roots", np.concatenate(V), np.concatenate(F), col, [e2f.mat_plain("land_root", (0.165, 0.110, 0.066), rough=0.9)])

    # ---- stones: set in the till, a few in the subsoil, and fallen at the foot of the cut
    sm, nd, b = e2f.material("land_stone", Roughness=0.85)
    r = nd.new("ShaderNodeObjectInfo").outputs["Random"]
    c = nd.ramp(r, [(0.0, e2f.rgba(0.090, 0.085, 0.082)), (0.35, e2f.rgba(0.200, 0.180, 0.155)), (0.65, e2f.rgba(0.300, 0.225, 0.150)), (0.85, e2f.rgba(0.180, 0.095, 0.062)), (1.0, e2f.rgba(0.360, 0.340, 0.305))])
    sc = e2f.object_coords(nd)
    c = mul(nd, c, nd.math("ADD", 0.55, nd.math("MULTIPLY", nd.noise(5.0, 6.0, 0.7, sc), 0.9)))
    nd.set(b, "Base Color", c)
    nd.set(b, "Normal", nd.bump(nd.noise(9.0, 5.0, 0.7, sc), strength=0.5, distance=0.05))
    sp = [LP.lump(f"stone{k}", col, sm, 10 + k, 0.30, 3, 0.75) for k in range(5)] + [LP.lump(f"rock{k}", col, sm, 30 + k, 0.30, 2, 0.8, facets=14) for k in range(5)]
    k = 9000
    sx, sz = rng.uniform(-BX + 0.5, BX - 0.5, k), rng.uniform(-5.5, 0.5, k)
    ss = _strat(sx, 0.0, sz)
    prob = np.where((ss > 1.6) & (ss < 3.0), 0.55, np.where((ss > 0.6) & (ss <= 1.6), 0.07, 0.0))
    ok = (rng.random(k) < prob) & (sz < _top(sx, 0) - 0.4)
    sx, sz = sx[ok], sz[ok]
    d = 0.07 + 0.42 * rng.random(len(sx)) ** 3.0
    PF = np.stack([sx, face_y(sx, sz) + d * 0.12, sz], 1)
    k = 5200
    fx, fd = rng.uniform(-BX - 2, BX + 2, k), 0.05 + 0.75 * rng.random(k) ** 5
    fy = -0.35 - np.abs(rng.normal(0, 1.25, k)) - fd * 0.4
    PG = np.stack([fx, fy, BZ + np.maximum(0, 0.75 + 0.62 * fy) * 0.8 + fd * 0.10], 1)
    k = 1500
    es, ed = rng.choice([-1.0, 1.0], k), 0.05 + 0.6 * rng.random(k) ** 5
    ex = 0.35 + np.abs(rng.normal(0, 1.2, k)) + ed * 0.4
    PE = np.stack([es * (BX + ex), rng.uniform(-1, BY, k), BZ + np.maximum(0, 0.75 - 0.62 * ex) * 0.8 + ed * 0.1], 1)
    pts, szs = np.concatenate([PF, PG, PE]), np.concatenate([d, fd, ed])
    pick = np.concatenate([rng.integers(0, 6, len(PF)), rng.integers(4, 10, len(PG)), rng.integers(4, 10, len(PE))])
    S["stones"] = LP.scatter("stones", col, sp, pts, szs, rng.uniform(0, 6.28, (len(pts), 3)), pick)

    # ---- the floor of the dig, with a skirt of loose earth against the cut
    xs, ys = _axis(-900, 900, -36, 36, 0.16, 1.07), _axis(-140, 1500, -9, 19, 0.16, 1.07)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    out = np.maximum(np.maximum(np.maximum(-Y, Y - BY), np.abs(X) - BX), 0.0)
    near = np.clip(1.4 - np.hypot(X * 0.4, Y) / 40, 0, 1)
    Z = BZ - 0.02 + near * (0.10 * fbm(X, Y, 0.5, 4, 0.6)) + np.clip(0.75 - 0.55 * out + 0.35 * fbm(X, Y, 0.45, 3), 0, 1.0) * np.where(out < 2.6, 1, 0)
    fm, nd, b = e2f.material("land_floor", Roughness=0.95)
    co = e2f.object_coords(nd)
    n1, n2, n3 = nd.noise(0.05, 6.0, 0.6, co), nd.noise(0.9, 6.0, 0.65, co), nd.noise(11.0, 5.0, 0.7, co)
    c = nd.mix(n1, e2f.rgba(0.165, 0.125, 0.088), e2f.rgba(0.300, 0.245, 0.185))
    c = mul(nd, c, nd.math("ADD", 0.60, nd.math("MULTIPLY", n2, 0.8)))
    c = nd.mix(nd.math("MULTIPLY", smooth(nd, n3, 0.52, 0.72), 0.45), c, e2f.rgba(0.40, 0.34, 0.27))
    nd.set(b, "Base Color", c)
    nd.set(b, "Normal", nd.bump(nd.math("ADD", nd.math("MULTIPLY", n2, 0.6), nd.math("MULTIPLY", n3, 0.3)), strength=0.6, distance=0.15))
    LP.mesh_np("dig_floor", np.stack([X, Y, Z], -1).reshape(-1, 3), LP.grid_faces(len(xs), len(ys)), col, [fm])

    _pole_line(S, col, wp)

    # ---- the current: a bright seam in the rock, dead ends, the wire's glow, grains of light
    def tube(name, p3, u, r, mat, mid=None, n=8, rr=None):
        v, f, _ = LP.tube_np(p3, r if rr is None else rr, n)
        at = {"u": np.repeat(u, n)}
        at["mid"] = np.repeat(mid, n) if mid is not None else np.zeros(len(v))
        o = LP.mesh_np(name, v, f, col, [mat], at)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        return o

    p3 = np.stack([main[:, 0], _smooth1(face_y(main[:, 0], main[:, 1]), 5) - 0.03, main[:, 1]], 1)
    mid = 1 / (1 + np.exp(np.clip((np.abs(main[:, 0]) - 25.0) * 3, -30, 30)))
    wob = 1 + 0.55 * fbm(mu, mu * 0, 0.8, 3, 0.6, 7.0)
    tube("seam", p3, mu, 0.05, _gold_mat("land_seam", g, "main", tot["main"], gain=2.6), mid, 8, 0.030 * wob)
    for k, (amp, rr) in enumerate(((0.13, 0.013), (0.10, 0.010))):          # finer threads that braid round it
        q3 = p3.copy()
        q3[:, 0] += amp * fbm(mu, mu * 0, 0.9, 3, 0.6, 40.0 + k)
        q3[:, 2] += amp * fbm(mu, mu * 0, 0.9, 3, 0.6, 50.0 + k)
        q3[:, 1] = _smooth1(face_y(q3[:, 0], q3[:, 2]), 3) - 0.03
        tube(f"thread_{k}", q3, mu + 3.0 * k, rr, bpy.data.materials["land_seam"], mid, 6)
    tube("seam_halo", p3, mu, 0.30, _gold_mat("land_seam_halo", g, "main", tot["main"], True, 0.42), mid, 16)
    bm_ = _gold_mat("land_branch", g, "branch", tot["main"], gain=1.6)
    for k, (bp, bu, bk) in enumerate(br):
        q3 = np.stack([bp[:, 0], _smooth1(face_y(bp[:, 0], bp[:, 1]), 5) - 0.02, bp[:, 1]], 1)
        tube(f"dead_end_{k}", q3, bu, 0.03, bm_, bk, 6, 0.034 * (0.25 + 0.75 * bk))
    tube("wire_glow", wp, wu, 0.062, _gold_mat("land_wire_glow", g, "wire", tot["wire"], gain=2.0), None, 8)
    tube("wire_halo", wp, wu, 0.46, _gold_mat("land_wire_halo", g, "wire", tot["wire"], True, 0.62), None, 16)
    grain, _ = e2f.mat_emission("land_grain", GOLD_HOT, 2.2)
    grain.cycles.emission_sampling = "NONE"
    S["sparks"] = [_sparks(S, "sparks_rock", col, p3, grain, 1300, (0.007, 0.024), 0.24, "main"), _sparks(S, "sparks_wire", col, wp, grain, 600, (0.007, 0.022), 0.15, "wire")]
    S["current_path"], S["wire_path"] = p3, wp
    for n, v in (("current", current), ("wire", wire)):
        for so in S["ctl"][n]:
            so.default_value = v
    S["fade"] = lambda m: _fade(m, A, 0.0042, 95.0)
    for nm in ("land_floor",):
        S["fade"](bpy.data.materials[nm])


def _smooth1(a, k):
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    return np.convolve(np.pad(a, k, mode="edge"), ker, mode="valid")


def _pole_line(S, col, wp):
    """Wooden poles with a pin insulator, one heavy wire, and at each end a copper lead down to a copper rod."""
    wood, nd, b = e2f.material("land_pole", Roughness=0.9)
    co = e2f.object_coords(nd)
    gr = nd.noise(1.0, 6.0, 0.65, P._map(nd, co, (9.0, 9.0, 0.35)))
    c = nd.ramp(gr, [(0.30, e2f.rgba(0.050, 0.035, 0.025)), (0.55, e2f.rgba(0.150, 0.112, 0.082)), (0.75, e2f.rgba(0.240, 0.195, 0.150))])
    nd.set(b, "Base Color", c)
    nd.set(b, "Normal", nd.bump(gr, strength=0.6, distance=0.02))
    copper, nd, b = e2f.material("land_copper", Metallic=1.0, Roughness=0.34)
    n = nd.noise(4.0, 5.0, 0.65, e2f.object_coords(nd))
    nd.set(b, "Base Color", nd.mix(smooth(nd, n, 0.45, 0.70), e2f.rgba(0.83, 0.36, 0.18), e2f.rgba(0.36, 0.16, 0.09)))
    steel = e2f.mat_plain("land_pole_steel", (0.30, 0.30, 0.30), rough=0.45, metallic=0.8)
    glass = e2f.mat_plain("land_insulator", (0.085, 0.040, 0.026), rough=0.12)
    wire = e2f.mat_plain("land_wire", (0.115, 0.095, 0.080), rough=0.45, metallic=0.7)
    g = P.Geo()
    for i, x in enumerate(POLES):
        z = float(_top(x, POLE_Y))
        zt = z + POLE_H
        g.tube((x, POLE_Y, z - 0.3), (x, POLE_Y, zt - 0.34), 0.165, 0, 16, r2=0.115)
        g.tube((x, POLE_Y, zt - 0.36), (x, POLE_Y, zt - 0.12), 0.020, 1, 8)
        for k, (r0, h0) in enumerate(((0.085, 0.24), (0.070, 0.15), (0.052, 0.07))):
            g.tube((x, POLE_Y, zt - h0), (x, POLE_Y, zt - h0 + 0.075), r0, 2, 16, r2=r0 * 0.62)
        g.box((x, POLE_Y - 0.13, zt - 0.62), (0.10, 0.05, 0.30), 1)
        if i in (0, len(POLES) - 1):                    # end poles are stayed
            s = -1 if i == 0 else 1
            g.tube((x, POLE_Y, zt - 0.75), (x + s * 3.6, POLE_Y + 0.9, float(_top(x + s * 3.6, POLE_Y + 0.9)) - 0.1), 0.014, 1, 6)
            for h in np.linspace(z + 0.6, zt - 1.1, 6):
                g.box((x, POLE_Y - 0.165, h), (0.09, 0.03, 0.03), 1)
    S["poles"] = g.finish("poles", col, [wood, steel, glass], smooth=True)
    x0, x1 = POLES[0], POLES[-1]
    on = (np.abs(wp[:, 1] - POLE_Y) < 0.02)
    v, f, _ = LP.tube_np(wp[on], 0.040, 8)
    S["wire"] = LP.mesh_np("wire", v, f, col, [wire])
    V, F, n0 = [], [], 0
    idx = np.where(on)[0]
    for seg, r in ((wp[:idx[0] + 1], 0.030), (wp[idx[-1]:], 0.030)):
        rr = np.where(seg[:, 1] < 0.02, 0.052, r)
        v, f, _ = LP.tube_np(seg, rr, 10)
        V.append(v)
        F.append(f + n0)
        n0 += len(v)
    S["rods"] = LP.mesh_np("rods", np.concatenate(V), np.concatenate(F), col, [copper])


def ground_keys(S, name, pts, linear=False):
    """GROUND: key "current", "wire", "phase" or "reach" through [(frame, value), ...] everywhere it is used."""
    for so in S["ctl"][name]:
        for f, v in pts:
            so.default_value = v
            so.keyframe_insert("default_value", frame=f)
        if linear:
            _linear(so.id_data, f'"{name}"')


def run_current(S, first, last, speed=5.0, fps=30.0, start=0.0):
    """GROUND: the packets and grains run along the current at `speed` m/s on frames first..last."""
    ground_keys(S, "phase", [(first, start), (last, start + speed * (last - first) / fps)], linear=True)


# ----------------------------------------------------------------------------- build


def build_land(state="GROUND", passes=11, active=None, wander=1.7, wander_from=-8.0, others="planted", planted_to=None, wire=0.0, current=1.0):
    if state not in VIEWS:
        raise SystemExit(f"no such LAND state: {state}")
    scene = bpy.context.scene
    col = e2f.collection("land_set")
    S = {"state": state, "col": col}
    c = scene.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces, c.transmission_bounces = 4, 2, 2, 12, 2
    c.sample_clamp_indirect = 4.0
    if state == "GROUND":
        _build_ground(S, scene, col, wire, current)
    else:
        dawn = state == "FIELD_DAWN"
        if dawn and wander_from == -8.0:
            wander_from = -34.0
        _build_field(S, scene, col, dawn, passes, active, wander, wander_from, others, planted_to if planted_to is not None else (18.0 if dawn else -8.0))
    return S


def add_views(S, scene):
    """One camera per view, one frame each; the state's moving parts are set so that every frame shows another moment."""
    st = S["state"]
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(VIEWS[st]):
        rig = camera(f"cam_{name}", target, az, dist, height, lens, fstop)
        e2f.cut_to(scene, rig, i)
    if st == "FIELD_TOP":
        for f, x in enumerate((-12.0, 15.0, 41.0)):
            place(S, x, f)
    elif st == "GROUND":
        ground_keys(S, "wire", [(0, 0.0), (1, 1.0), (2, 0.0), (3, 0.13), (4, 1.0)])
        ground_keys(S, "phase", [(0, 0.0), (4, 13.0)], True)


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "land.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "GROUND"
    scene = e2f.reset(frames=max(2, len(VIEWS[STATE])))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_land(STATE)
    add_views(S, scene)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in VIEWS[STATE]], f"built in {time.time() - t0:.0f} s")
