"""Solar Superstorm, set SPACE part 3: what happens around the Earth, drawn as thin light round the photoreal globe of
earth.py (radius 10 units, 1 unit = 637 km, north +Z, longitude 0 on +X, east toward +Y).

In a chapter (seq.start() has already made the scene):
    import magneto
    S = magneto.build_magneto("SOUTH")
    cam = seq.shot_cam(scene, shot, magneto.view_pose("SOUTH", "side"), push=0.05, clip=magneto.CLIP)
One state to a scene. It builds the globe, the stars and the Sun's light itself (S["earth"] is earth.py's dict: use
earth.put / ramp_value / set_sun on it), in the collection "magneto_set".

build_magneto(state="FIELD", stars=0.6, globe=True, earth_state=None, count=0, sun=None) -> S
    globe=False   leave out globe and lamp (you build earth.py yourself, center (0,0,0), radius 10)
    earth_state   another state of earth.py than EARTH_STATE[state]     sun   (lat, lon) under the Sun
    count         SWARM: how many satellites (0 = all, 8,332)
view_pose(state, view=None) -> dict for seq.shot_cam; camera(name, target, az, dist, height, lens, fstop) -> e2f.Rig;
VIEWS[state] = [(name, target, az, dist, height, lens, fstop)]; latlon(lat, lon, alt); mag(x, y, z) -> world place of a point
in the field's own frame (+x toward the Sun, +y toward the camera side, +z north; S["mag"] is that frame's empty).

States and views                                    (BUBBLE, FIELD, SOUTH, NORTH: the Sun is off the left edge, over 8 N 132 W)
    BUBBLE  side, nose      the magnetosphere whole: a blue teardrop, its nose at x = 25, a thin bow shock at x = 32, a long tail
    FIELD   side, wide      the closed field lines, the cloud front coming (S["cloud"], x = 41), its arrow riding in it
    SOUTH   side, pole      the outer lines join the cloud's; gold beads run down them into both polar regions
    NORTH   side, high      the cloud's lines bend round the closed field and slide past
    RADIO   coast, globe    shortwave paths hopping between the ground and a faint layer 0.8 up, from three stations
    SWARM   globe, limb, puffs     satellites as points on many orbits, always moving
    TRACKS  globe, close    tidy orbit lines that smear into shifting bands
    ROUTE   top, plane      from above the north pole: two routes New York - Beijing, a small plain airliner (S["plane"])
    GPS     rays, layer     a navigation satellite, 13 rays, a disturbed layer 2.6 up, a receiver at GPS_AT (6 rays reach it)

What a chapter keys (f = frame; every "pts" is a list of (frame, value)). Nothing below is keyed by the build except slide().
  BUBBLE  slam(S, first, hit, last, x0=66)    the whole blow in one call: the cloud flies in, meets the shock at `hit`, drives
              the nose in within 9 frames, wraps round, a pinch runs down the tail, the lines shake. Do not add the three below
          squeeze(S, pts, wave=None)          0..1: sunward side pressed in, edge flares gold; wave = pts 0..1, the pinch's run
          cloud_keys(S, x=pts, wrap=pts, level=pts)   (also FIELD, SOUTH, NORTH) x = the nose's distance sunward; wrap 0 flat
              .. 1 bent round the bubble; level = share of its brightness
          shake(S, pts)                       (also FIELD, SOUTH, NORTH) 0..1 the lines tremble. Shot 71 is FIELD with this
  FIELD, SOUTH, NORTH    arrow_turn(S, first, settle, to="south"|"north"|None, turns=1, wobble=0.5)   None = undecided. Or key
              S["arrow"].rotation_euler[1] yourself: 0 = north, pi = south. SOUTH and NORTH start settled
  SOUTH   connect(S, v, f)                    0 = lines closed, the cloud's lines upstream .. 1 = joined (built at 1)
          pour(S, v, f)                       0..1 beads, strands and the light round the poles (built at 1)
  NORTH   slide(S, first, last, slot=26)      moves the lines past; already running for frames 0..600 (longer chapters: call
              it with their frames); slot = frames per step, even, smaller = faster
  RADIO   radio_out(S, first, last, wash=1)   the flare's wash crosses the day side, the paths fade out by `last`
  SWARM   swarm_burn(S, first, last)          48% light a thruster puff in the first tenth of the time and climb to a higher shell
          swarm_safe(S, first, last, share=0.38)     that share goes dim and amber one after another
          swarm_lost(S, first, last)          64 orbits end one by one (a dozen in view): the point sinks, streaks orange, is gone
  TRACKS  tracks_smear(S, pts)                0 tidy .. 1 smeared
  ROUTE   reroute(S, polar=(a, b), fade=(a, b), south=(a, b))    draw the polar arc, fade it, draw the southern one
          fly(S, "polar"|"south", first, last, t0=0, t1=1); place_plane(S, route, t, f). Routes run New York -> Beijing
  GPS     gps_disturb(S, v, f)                0 = quiet, a straight sheaf .. 1 = the layer glows, rays bend and scatter (built at 1)

Value nodes for finer work. Line materials (S["earth_mat"], "cloud_line_mat", "stream_mat", "radio_mat", "orbit_mat",
"route_polar_mat", "route_south_mat", "rays_mat"), with seq.val_keys(mat, name, pts): level (the line), beads (the light
running along it), phase (pushes the beads, in units), fade (0..1 over all), reveal (0..1 drawn from its start), hide
(0..1 gone again from its start). S["arrow_mat"], S["layer_mat"] (RADIO), S["cloud_mats"], S["bubble_mats"],
S["receiver_mat"], S["sat_mat"], S["puff_mat"], S["burn_mat"], S["tracks_mat"]: level. Node groups: S["swarm_group"].nodes["size"]
(a satellite's radius, 0.017; make it smaller for a close camera), S["shaker"].nodes["shake"], S["squeeze_group"].nodes["squeeze"].
All motion (beads, gas, satellites, layers) runs by itself in real time from Value nodes named "clock".

How it is cheap: no volumes and no lamps. Everything is thin additive emission seen by the camera only (ghost()).

Stills: B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/solarstorm/magneto.py -- out/solarstorm/r3d/sets/magneto/south.blend --state SOUTH
"""

import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils import noise as mnoise

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib"), HERE):
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402

RE = 10.0                                  # the Earth's radius in scene units (637 km each)
CLIP = (0.05, 3000.0)
FPS = 30.0
UP = Vector((0, 0, 1))

BLUE = (0.30, 0.62, 1.0)
PALE = (0.62, 0.84, 1.0)
GOLD = (1.0, 0.56, 0.14)
PALE_GOLD = (1.0, 0.78, 0.42)

STATES = ["BUBBLE", "FIELD", "SOUTH", "NORTH", "RADIO", "SWARM", "TRACKS", "ROUTE", "GPS"]
SUN_LON = -132.0                           # BUBBLE, FIELD, SOUTH, NORTH: the longitude under the Sun; the Sun is on the left
SWARM_SUN = (10.0, -166.0)
ROUTE_SUN = (20.0, -166.0)
MAG = ("BUBBLE", "FIELD", "SOUTH", "NORTH")
# the globe's own state under each of ours
EARTH_STATE = {"BUBBLE": "FAR", "FIELD": "FAR", "SOUTH": "FAR", "NORTH": "FAR", "RADIO": "DAY_EAST", "SWARM": "FAR", "TRACKS": "NIGHT_NA", "ROUTE": "POLE", "GPS": "NIGHT_NA"}


# ----------------------------------------------------------------------------- small helpers


def latlon(lat, lon, alt=0.0):
    """The point over (lat, lon) in degrees, `alt` scene units above the ground (the same convention as earth.latlon)."""
    a, b, r = math.radians(lat), math.radians(lon), RE + alt
    return Vector((r * math.cos(a) * math.cos(b), r * math.cos(a) * math.sin(b), r * math.sin(a)))


def mag(x, y=0.0, z=0.0):
    """World place of a point given in the field's own frame: +x toward the Sun, +y toward the camera side, +z north."""
    a = math.radians(SUN_LON)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)


def local_axes(lat, lon):
    """(up, east, north) unit vectors at a place."""
    u = latlon(lat, lon).normalized()
    e = UP.cross(u).normalized()
    return u, e, u.cross(e)


def _curves(idblock):
    ad = getattr(idblock, "animation_data", None)
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            if bag:
                out += list(bag.fcurves)
    return out


def _pts(sock, pts, linear=False):
    """Key a node socket through [(frame, value), ...]."""
    for f, v in pts:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
    if linear:
        for fc in _curves(sock.id_data):
            if f'"{sock.node.name}"' in fc.data_path:
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"


def _smooth(nd, x, a, b):
    n = nd.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    for k, v in (("Value", x), ("From Min", a), ("From Max", b), ("To Min", 0.0), ("To Max", 1.0)):
        nd.set(n, k, v)
    return n.outputs[0]


def _linear(nd, x, a, b, c=0.0, d=1.0):
    n = nd.new("ShaderNodeMapRange")
    for k, v in (("Value", x), ("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
        nd.set(n, k, v)
    return n.outputs[0]


def _mul(nd, *xs):
    r = xs[0]
    for x in xs[1:]:
        r = nd.math("MULTIPLY", r, x)
    return r


def _add(nd, *xs):
    r = xs[0]
    for x in xs[1:]:
        r = nd.math("ADD", r, x)
    return r


def _inv(nd, x):
    return nd.math("SUBTRACT", 1.0, x, clamp=True)


def _value(nd, name, v):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def _clock(nd):
    """Scene time in seconds as a keyed Value node "clock": it runs in every frame of any scene."""
    s = _value(nd, "clock", 0.0)
    _pts(s, [(0, 100.0), (60000, 100.0 + 60000 / FPS)], linear=True)
    return s


def _attr(nd, name, kind="GEOMETRY"):
    return nd.new("ShaderNodeAttribute", attribute_name=name, attribute_type=kind)


def _vm(nd, op, a, b=None, out=0, scale=None):
    n = nd.new("ShaderNodeVectorMath", operation=op)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, bpy.types.NodeSocket):
            nd.l.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    if scale is not None:
        nd.set(n, "Scale", scale)
    return n.outputs[out]


def _scale(nd, v, s):
    return _vm(nd, "SCALE", v, scale=s)


def _sepxyz(nd, v):
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(v, s.inputs[0])
    return s.outputs


def _geo_group(name):
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(g)
    return g, nd, nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")


def light_material(name):
    """An additive light: it brightens what is behind it and never darkens it. Returns (mat, nd, emission node)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    nd.n.clear()
    out = nd.new("ShaderNodeOutputMaterial")
    em, tr, ad = nd.new("ShaderNodeEmission"), nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], ad.inputs[0])
    nd.l.new(tr.outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat, nd, em


def flat_light(name, color=(1, 1, 1), strength=1.2):
    """A solid self-lit material, dim enough not to bloom; returns (mat, nd, emission node)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    nd.n.clear()
    out, em = nd.new("ShaderNodeOutputMaterial"), nd.new("ShaderNodeEmission")
    nd.set(em, "Color", (*color, 1)), nd.set(em, "Strength", strength)
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat, nd, em


def ghost(o):
    """Light drawn in space: only the camera sees it (it lights nothing, casts nothing, is in no reflection)."""
    for k in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(o, k, False)
    return o


def _facing(nd):
    """How squarely the surface looks at the camera: 1 head-on, 0 edge-on."""
    return _inv(nd, nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"])


def _front_only(nd):
    return nd.math("SUBTRACT", 1.0, nd.new("ShaderNodeNewGeometry").outputs["Backfacing"])


# ----------------------------------------------------------------------------- lines of light


def line_material(name, color=BLUE, color2=None, level=0.5, beads=0.0, spacing=6.0, speed=5.0, toward=1, sharp=10.0, bead_color=None, near=None, seeds=1.0, solid=False, even=False):
    """The look of every thin line here: a fine bright core in a faint soft halo, added to what is behind it.
    solid=True makes it cover instead of add. Value nodes (seq.val_keys(mat, name, pts)): level, beads, phase, fade, reveal, hide (see the module's docstring).
    Mesh attributes: arc (length along the line, units), along (0..1), seed, fade, tint (0 color .. 1 color2)."""
    mat, nd, em = light_material(name)
    c = _facing(nd)
    if even:                                       # as bright where it runs toward the camera (lines that never change shape)
        geo = nd.new("ShaderNodeNewGeometry")
        side = _vm(nd, "NORMALIZE", _vm(nd, "CROSS_PRODUCT", _attr(nd, "dir").outputs["Vector"], geo.outputs["Incoming"]))
        s = _vm(nd, "DOT_PRODUCT", side, geo.outputs["Normal"], out="Value")
        c = nd.math("SQRT", nd.math("MAXIMUM", nd.math("SUBTRACT", 1.0, _mul(nd, s, s)), 0.0))
    prof = _add(nd, _smooth(nd, c, 0.80, 0.98), _mul(nd, nd.math("POWER", c, 4.0), 0.10))
    clock = _clock(nd)
    phase, lev, bd, fade = _value(nd, "phase", 0.0), _value(nd, "level", level), _value(nd, "beads", beads), _value(nd, "fade", 1.0)
    rev, hid = _value(nd, "reveal", 1.0), _value(nd, "hide", 0.0)
    arc, along, seed = _attr(nd, "arc").outputs["Fac"], _attr(nd, "along").outputs["Fac"], _attr(nd, "seed").outputs["Fac"]
    run = _add(nd, _mul(nd, clock, speed / spacing), nd.math("DIVIDE", phase, spacing))
    pace = _add(nd, 1.0, _mul(nd, nd.math("FRACT", _mul(nd, seed, 7.31)), 0.35))
    x = _add(nd, _mul(nd, arc, toward / spacing), _mul(nd, seed, 17.0 * seeds), 100.0)
    f = nd.math("FRACT", nd.math("SUBTRACT", x, _mul(nd, run, pace)))
    comet = _mul(nd, nd.math("POWER", f, sharp), _smooth(nd, nd.math("SUBTRACT", 1.0, f), 0.0, 0.02))
    base = _mul(nd, lev, _add(nd, 0.65, _mul(nd, nd.math("FRACT", _mul(nd, seed, 3.7)), 0.7)))
    col = nd.mix(_attr(nd, "tint").outputs["Fac"], (*color, 1), (*(color2 or color), 1))
    beadc = nd.mix(0.75, col, (*(bead_color or (1.0, 0.95, 0.85)), 1))
    b = _mul(nd, comet, bd)
    tot = _add(nd, base, b)
    nd.set(em, "Color", nd.mix(nd.math("DIVIDE", b, nd.math("MAXIMUM", tot, 1e-4), clamp=True), col, beadc))
    k = _mul(nd, prof, tot, fade, _attr(nd, "fade").outputs["Fac"])
    k = _mul(nd, k, _smooth(nd, nd.math("SUBTRACT", _mul(nd, rev, 1.02), along), 0.0, 0.02), _smooth(nd, nd.math("SUBTRACT", along, nd.math("SUBTRACT", _mul(nd, hid, 1.02), 0.02)), 0.0, 0.02))
    if near:                                       # the lines nearer the camera are the brighter ones
        k = _mul(nd, k, _linear(nd, nd.new("ShaderNodeCameraData").outputs["View Distance"], near[0], near[1], 1.0, near[2]))
    if solid:                                      # covers what is behind it: for marks that must read over snow and cloud
        mx, out = nd.new("ShaderNodeMixShader"), next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
        nd.set(mx, "Fac", nd.math("MINIMUM", nd.math("DIVIDE", k, level * 0.45), 1.0))
        nd.l.new(next(n for n in nd.n if n.type == "BSDF_TRANSPARENT").outputs[0], mx.inputs[1])
        nd.l.new(em.outputs[0], mx.inputs[2]), nd.l.new(mx.outputs[0], out.inputs["Surface"])
        k = level
    nd.set(em, "Strength", k)
    return mat


def _tube_coords(P, radius, sides):
    """(lines, points, 3) -> (lines*points*sides, 3): round tubes; the frame is carried along so nothing twists."""
    T = np.gradient(P, axis=1)
    T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9
    ref = np.where(np.abs(T[:, 0, 2:3]) > 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 0, 1.0]]))
    N = np.empty_like(P)
    n = ref
    for i in range(P.shape[1]):
        n = n - (n * T[:, i]).sum(1, keepdims=True) * T[:, i]
        n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
        N[:, i] = n
    B = np.cross(T, N)
    a = np.arange(sides) * 2 * np.pi / sides
    V = P[:, :, None] + radius * (np.cos(a)[None, None, :, None] * N[:, :, None] + np.sin(a)[None, None, :, None] * B[:, :, None])
    return V.reshape(-1, 3).astype(np.float32)


def lines(name, P, radius, mat, col, parent=None, seed=None, fade=None, tint=None, sides=8, shapes=None):
    """Many lines as one mesh. P: (lines, points, 3). fade/tint: (lines, points) or None. shapes: {shape key: P2}."""
    P = np.asarray(P, dtype=float)
    L, n, _ = P.shape
    me = bpy.data.meshes.new(name)
    co = _tube_coords(P, radius, sides)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co.ravel())
    i, j, k = np.meshgrid(np.arange(L), np.arange(n - 1), np.arange(sides), indexing="ij")
    k2 = (k + 1) % sides
    at = lambda jj, kk: (i * n + jj) * sides + kk
    F = np.stack([at(j, k), at(j, k2), at(j + 1, k2), at(j + 1, k)], axis=-1).reshape(-1, 4)
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), dtype=bool))
    me.update(calc_edges=True)
    seg = np.linalg.norm(np.diff(P, axis=1), axis=2)
    arc = np.concatenate([np.zeros((L, 1)), np.cumsum(seg, axis=1)], axis=1)
    al = np.broadcast_to(np.linspace(0, 1, n), (L, n))
    sd = np.random.default_rng(len(name)).random(L) if seed is None else np.asarray(seed, dtype=float)
    for key, v in (("arc", arc), ("along", al), ("seed", np.broadcast_to(sd[:, None], (L, n))),
                   ("fade", np.ones((L, n)) if fade is None else fade), ("tint", np.zeros((L, n)) if tint is None else tint)):
        me.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", np.repeat(np.asarray(v, dtype=np.float32).reshape(-1), sides))
    me.attributes.new("dir", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.repeat(np.gradient(P, axis=1).reshape(-1, 3), sides, axis=0).astype(np.float32).ravel())
    me.materials.append(mat)
    o = ghost(e2f.link(bpy.data.objects.new(name, me), col))
    if parent:
        o.parent = parent
    if shapes:
        o.shape_key_add(name="Basis", from_mix=False)
        for key, P2 in shapes.items():
            sk = o.shape_key_add(name=key, from_mix=False)
            sk.data.foreach_set("co", _tube_coords(np.asarray(P2, dtype=float), radius, sides).ravel())
            sk.value = 0.0
    return o


def resample(path, n):
    """One polyline (m, k) as n points evenly spaced along it."""
    path = np.asarray(path, dtype=float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, path[:, k]) for k in range(path.shape[1])], axis=1)


def shaker(objs, name="shaker", amp=1.7, free=(10.5, 19.0), scale=0.085, speed=1.7):
    """Make lines tremble: a geometry-nodes modifier with the Value nodes "shake" (0..1) and "clock" in one group.
    Points at the ground stay put; the effect grows from free[0] to free[1] units from the Earth's center."""
    g, nd, i, out = _geo_group(name)
    sh, clock = _value(nd, "shake", 0.0), _clock(nd)
    pos = nd.new("GeometryNodeInputPosition").outputs[0]
    grow = _smooth(nd, _vm(nd, "LENGTH", pos, out="Value"), *free)
    tot = None
    for sc, sp, am in ((scale, speed, 1.0), (scale * 3.1, speed * 2.3, 0.28)):
        nz = nd.new("ShaderNodeTexNoise", noise_dimensions="4D", inputs={"Scale": sc, "Detail": 0.0})
        nd.l.new(pos, nz.inputs["Vector"])
        nd.set(nz, "W", _mul(nd, clock, sp))
        v = _scale(nd, _vm(nd, "SUBTRACT", nz.outputs["Color"], (0.5, 0.5, 0.5)), am)
        tot = v if tot is None else _vm(nd, "ADD", tot, v)
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(i.outputs[0], sp.inputs["Geometry"])
    nd.l.new(_scale(nd, tot, _mul(nd, sh, grow, amp * 2.6)), sp.inputs["Offset"])
    nd.l.new(sp.outputs[0], out.inputs[0])
    for o in objs:
        o.modifiers.new(name, "NODES").node_group = g
    return g


def shake(S, pts):
    """BUBBLE, FIELD, SOUTH, NORTH: key how hard the field lines tremble, [(frame, 0..1), ...]."""
    _pts(S["shaker"].nodes["shake"].outputs[0], pts)


# ----------------------------------------------------------------------------- the field itself
# The Earth as a dipole in a uniform outside field. That sum has exact field lines: with the outside field pointing
# south the outer lines open and run from the poles into space; pointing north, a closed bubble forms and the outside
# lines bend round it. Then the whole picture is squeezed toward the Sun (+x) and drawn out behind (-x).


def _b(rho, z, M, B0):
    r2 = rho * rho + z * z
    r = math.sqrt(r2)
    r5 = r2 * r2 * r
    return -3 * M * rho * z / r5, -M * (3 * z * z / r5 - 1 / (r2 * r)) + B0


def _trace(rho, z, M, B0, sign, h=0.12, steps=1400, stop=lambda rho, z: False):
    """Follow one field line in the (rho, z) half-plane; returns (m, 2)."""
    out = [(rho, z)]

    def d(a, b):
        p, q = _b(a, b, M, B0)
        m = math.hypot(p, q) + 1e-12
        return sign * p / m, sign * q / m
    for _ in range(steps):
        k = h * (1 + 0.02 * math.hypot(rho, z))
        k1 = d(rho, z)
        k2 = d(rho + k / 2 * k1[0], z + k / 2 * k1[1])
        rho, z = max(1e-4, rho + k * k2[0]), z + k * k2[1]
        out.append((rho, z))
        if stop(rho, z):
            break
    return np.array(out)


def warp(P, day=0.30, night=0.75):
    """Squeeze the day side, stretch the night side; nothing moves near the ground."""
    P = np.array(P, dtype=float)
    r = np.linalg.norm(P, axis=-1)
    w = np.clip((r - 10) / 24, 0, 1)
    w = w * w * (3 - 2 * w)
    x = P[..., 0]
    P[..., 0] = np.where(x > 0, x * (1 - day * w), x * (1 + night * w))
    return P


def spin_z(path2, phi):
    """(m, 2) in the half-plane -> (m, 3) at longitude phi (radians) from the Sun line."""
    return np.stack([path2[:, 0] * math.cos(phi), path2[:, 0] * math.sin(phi), path2[:, 1]], axis=1)


SHELLS = [(14.0, 10), (18.5, 14), (24.5, 16), (32.0, 18)]          # how far each shell of lines reaches, lines in it
NPT = 64
R_JOIN = 25.0                                                      # SOUTH: where the two fields meet on the Sun's side
R_BUBBLE = 25.0                                                    # NORTH: the closed field's radius


def _feet(shells=SHELLS):
    """[(colatitude of the foot, azimuth from the Sun line, reach)] for every Earth line."""
    out = []
    for i, (reach, n) in enumerate(shells):
        th = math.asin(math.sqrt(RE / reach))
        for k in range(n):
            out.append((th, 2 * math.pi * (k + (0.5 if i % 2 else 0.0)) / n, reach))
    return out


def _dipole_half(th, reach):
    """The northern half of a dipole line, foot to equator, (m, 2)."""
    a = np.linspace(th, math.pi / 2, 160)
    r = reach * np.sin(a) ** 2
    return np.stack([r * np.sin(a), r * np.cos(a)], axis=1)


def _open_line(th, M, B0):
    """SOUTH: from a northern foot at colatitude th out to space; (path, index of the joint)."""
    p = _trace(RE * math.sin(th), RE * math.cos(th), M, B0, -1, stop=lambda a, b: b > 78 or math.hypot(a, b) < RE * 0.99)
    r = np.hypot(p[:, 0], p[:, 1])
    j = int(np.argmax(r > 21.0)) if (r > 21.0).any() else len(p) - 2
    return p, j


# ----------------------------------------------------------------------------- the globe, the sky, the Sun's light


def _stand_in(scene, col, sun):
    mat, nd, bsdf = e2f.material("earth_stand_in", Roughness=0.6)
    n = nd.noise(0.22, 8.0, 0.6, e2f.object_coords(nd))
    nd.set(bsdf, "Base Color", nd.mix(_smooth(nd, n, 0.48, 0.54), (0.012, 0.035, 0.09, 1), (0.05, 0.07, 0.05, 1)))
    shell("earth_stand_in", RE, mat, col, lit=True)
    rim, nd, em = light_material("rim_stand_in")
    nd.set(em, "Color", (0.2, 0.5, 1.0, 1))
    nd.set(em, "Strength", _mul(nd, nd.math("POWER", _inv(nd, _facing(nd)), 5.0), 0.25, _front_only(nd)))
    shell("rim_stand_in", RE * 1.012, rim, col)
    return {"stand_in": True, "sun": _lamp(col, sun)}


def _lamp(col, sun, strength=4.0):
    li = bpy.data.lights.new("sunlight", "SUN")
    li.energy, li.angle, li.color = strength, math.radians(0.5), (1.0, 0.96, 0.90)
    o = e2f.link(bpy.data.objects.new("sunlight", li), col)
    o.rotation_euler = Vector(sun).normalized().to_track_quat("Z", "Y").to_euler()
    return o


def _sky(scene, stars):
    try:
        import spacekit
        spacekit.space_world(scene, stars=stars)
    except Exception as err:  # noqa: BLE001
        print("no spacekit yet:", repr(err))
        e2f.world(scene, (0, 0, 0), 0.0)


def _globe(S, scene, col, estate):
    try:
        import earth
        sun = {"RADIO": None, "ROUTE": ROUTE_SUN, "GPS": None, "TRACKS": None, "SWARM": SWARM_SUN}.get(S["state"], (8.0, SUN_LON))
        sun = S["ask_sun"] or sun
        E = earth.build_earth(estate, center=(0, 0, 0), radius=RE, sun=sun, aurora=False)
        if "sun_dir" in E:
            S["sun"] = tuple(E["sun_dir"])
        return E
    except Exception as err:  # noqa: BLE001
        print("no earth.py yet, using the stand-in:", repr(err))
        return _stand_in(scene, col, S["sun"])


# ----------------------------------------------------------------------------- shells of light round the Earth


def shell(name, radius, mat, col, parent=None, seg=160, lit=False):
    """A smooth full sphere, for a layer of light."""
    a, b = np.linspace(0, 2 * np.pi, seg, endpoint=False), np.linspace(0, np.pi, seg // 2 + 1)
    A, B = np.meshgrid(a, b, indexing="ij")
    V = np.stack([np.sin(B) * np.cos(A), np.sin(B) * np.sin(A), np.cos(B)], axis=-1).reshape(-1, 3) * radius
    m = seg // 2 + 1
    F = [(i * m + j, i * m + j + 1, ((i + 1) % seg) * m + j + 1, ((i + 1) % seg) * m + j) for i in range(seg) for j in range(m - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F)
    me.shade_smooth()
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, me), col)
    if not lit:
        ghost(o)
    if parent:
        o.parent = parent
    return o


def mat_polar(name="polar_light", level=1.0):
    """Two rings of light round the poles where the stream lands: gold on the poleward side, green below."""
    mat, nd, em = light_material(name)
    clock, lev = _clock(nd), _value(nd, "level", level)
    s = _sepxyz(nd, nd.new("ShaderNodeTexCoord").outputs["Object"])
    lat = nd.math("DIVIDE", nd.math("ABSOLUTE", s["Z"]), RE * 1.012)              # sine of the latitude
    ang = nd.math("ARCTAN2", s["Y"], s["X"])
    cx = nd.new("ShaderNodeCombineXYZ")
    nd.set(cx, "X", nd.math("COSINE", ang)), nd.set(cx, "Y", nd.math("SINE", ang)), nd.set(cx, "Z", _mul(nd, clock, 0.10))
    wob = nd.math("SUBTRACT", nd.noise(1.6, 3.0, 0.5, cx.outputs[0]), 0.5)
    lat = _add(nd, lat, _mul(nd, wob, 0.05))
    ring = _mul(nd, _smooth(nd, lat, 0.895, 0.935), nd.math("SUBTRACT", 1.0, _smooth(nd, lat, 0.940, 0.985)))
    cap = _mul(nd, _smooth(nd, lat, 0.90, 0.985), 0.10)
    rays = nd.noise(26.0, 2.0, 0.6, cx.outputs[0])
    k = _add(nd, _mul(nd, ring, _add(nd, 0.35, _mul(nd, _smooth(nd, rays, 0.35, 0.75), 1.1))), cap)
    nd.set(em, "Color", nd.mix(_smooth(nd, lat, 0.905, 0.955), (0.20, 1.0, 0.45, 1), (*GOLD, 1)))
    nd.set(em, "Strength", _mul(nd, k, lev, _front_only(nd)))
    return mat


# ----------------------------------------------------------------------------- the cloud


CLOUD_SHEETS = ((0.0, 1.0), (4.5, 0.7), (11.0, 0.55), (21.0, 0.50), (34.0, 0.45), (50.0, 0.42))      # (how far behind the nose, brightness)


def mat_gas(name, level=0.5, scale=0.045, seed=0.0, density=0.5):
    """Thin glowing gas on a sheet: filaments drawn out of layered noise, brighter where the sheet is seen edge-on."""
    mat, nd, em = light_material(name)
    clock, lev = _clock(nd), _value(nd, "level", level)
    drift = nd.new("ShaderNodeCombineXYZ")
    nd.set(drift, "X", _mul(nd, clock, -0.9))
    mp = _vm(nd, "ADD", _vm(nd, "ADD", _attr(nd, "rest").outputs["Vector"], (seed * 31.0, seed * 17.0, seed * 5.0)), drift.outputs[0])
    wv = nd.noise(scale * 0.8, 3.0, 0.5, mp, out="Color")
    p = _vm(nd, "ADD", mp, _scale(nd, _vm(nd, "SUBTRACT", wv, (0.5, 0.5, 0.5)), 26.0))
    fil = nd.math("SUBTRACT", 1.0, _mul(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.noise(scale * 1.6, 5.0, 0.58, p), 0.5)), 5.0), clamp=True)
    fil = nd.math("POWER", fil, 2.2)
    big = _smooth(nd, nd.noise(scale * 0.55, 4.0, 0.55, mp), 0.62 - density * 0.4, 0.80 - density * 0.2)
    face = _facing(nd)
    limb = nd.math("DIVIDE", 0.22, _add(nd, face, 0.16))
    soft = _smooth(nd, face, 0.0, 0.10)                             # no hard outline where the sheet turns away
    k = _mul(nd, _add(nd, _mul(nd, fil, 0.75), 0.22), _add(nd, big, 0.06), _add(nd, limb, 0.10), soft)
    k = _mul(nd, k, _attr(nd, "fade").outputs["Fac"], lev)
    nd.set(em, "Color", nd.ramp(k, [(0.0, (0.75, 0.20, 0.035)), (0.25, (1.0, 0.42, 0.08)), (0.8, (1.0, 0.74, 0.34))]))
    nd.set(em, "Strength", k)
    return mat


def cloud(S, col, parent, name="cloud", level=0.55, half=58.0, bulge=0.0042, x=0.0, wrap=0.0):
    """A broad gold front: six wavy sheets one behind the other, bulging toward the Earth (-x); its nose is at the
    object's origin, so key S["cloud"].location.x to bring it in. Shape key "wrap" bends it round the bubble."""
    root = e2f.empty(name, (x, 0, 0), col)
    root.parent = parent
    mats, obs, n = [], [], 90
    y = np.linspace(-half, half, n)
    for q, (dx, lv) in enumerate(CLOUD_SHEETS):
        V, W, fd = [], [], []
        for a in y:
            for b in y:
                r2 = a * a + b * b
                w = mnoise.fractal(Vector((a * 0.035 + q * 7, b * 0.035, q * 3.1)), 1.0, 2.0, 3)
                V.append((dx + bulge * r2 + w * 3.4, a, b))
                W.append((dx * 0.8 - 0.021 * r2 / (1 + r2 / 5200) + w * 1.6, a, b))
                t = min(1.0, max(0.0, (half - math.sqrt(r2)) / (half * 0.55)))
                c = min(1.0, max(0.0, a / 24.0))                         # thinner on the camera side, so it does not veil the Earth
                fd.append(t * t * (3 - 2 * t) * (1 - 0.62 * c * c * (3 - 2 * c)))
        F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
        me = bpy.data.meshes.new(f"{name}_{q}")
        me.from_pydata(V, [], F)
        me.shade_smooth()
        me.attributes.new("fade", "FLOAT", "POINT").data.foreach_set("value", fd)
        me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(V, dtype=np.float32).ravel())
        m = mat_gas(f"{name}_gas_{q}", level * lv, seed=q + 1.0)
        me.materials.append(m)
        o = ghost(e2f.link(bpy.data.objects.new(f"{name}_{q}", me), col))
        o.parent = root
        o.shape_key_add(name="Basis", from_mix=False)
        sk = o.shape_key_add(name="wrap", from_mix=False)
        sk.data.foreach_set("co", np.array(W, dtype=np.float32).ravel())
        sk.value = wrap
        mats.append(m), obs.append(o)
    S["cloud"], S["cloud_mats"], S["cloud_sheets"], S["cloud_full"] = root, mats, obs, [level * v for _, v in CLOUD_SHEETS]
    return root


def cloud_keys(S, x=None, wrap=None, level=None):
    """The cloud front: x = [(frame, units sunward of the Earth's center)], wrap = [(frame, 0 flat .. 1 bent round the
    bubble)], level = [(frame, share of its normal brightness)]."""
    for f, v in x or []:
        S["cloud"].location.x = v
        S["cloud"].keyframe_insert("location", index=0, frame=f)
    for f, v in wrap or []:
        for o in S["cloud_sheets"]:
            kb = o.data.shape_keys.key_blocks["wrap"]
            kb.value = v
            kb.keyframe_insert("value", frame=f)
    for m, full in zip(S["cloud_mats"], S["cloud_full"]):
        _pts(m.node_tree.nodes["level"].outputs[0], [(f, v * full) for f, v in level or []])


def field_arrow(S, col, parent, loc, size=13.0):
    """The cloud's field arrow: a round 3D arrow, evenly self-lit and dim enough not to bloom. It turns about the line to
    the camera: S["arrow"].rotation_euler[1] = 0 points north, pi points south."""
    holder = e2f.empty("arrow_holder", loc, col)
    holder.parent = parent
    holder.rotation_euler = (0, 0, math.radians(74 + 90))          # its -Y looks at the camera of the "side" views
    mat, nd, em = flat_light("field_arrow", (1.0, 0.56, 0.16))
    nrm = nd.new("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="CAMERA")
    nd.l.new(nd.new("ShaderNodeNewGeometry").outputs["Normal"], nrm.inputs[0])
    s = _sepxyz(nd, nrm.outputs[0])
    shade = _add(nd, 0.74, _mul(nd, s["Y"], 0.24), _mul(nd, s["X"], -0.20))
    shade = nd.math("SUBTRACT", shade, _mul(nd, nd.math("POWER", _inv(nd, _facing(nd)), 3.0), 0.25))
    nd.set(em, "Strength", _mul(nd, shade, _value(nd, "level", 1.25)))
    h, r, R, hd = size, size * 0.026, size * 0.085, size * 0.24
    prof = [(-h / 2, 0), (-h / 2, r), (h / 2 - hd, r), (h / 2 - hd, R), (h / 2, 0)]
    a = e2f.lathe("field_arrow", prof, 48, col, (mat,), smooth_angle=35)
    a.data.transform(Matrix.Rotation(-math.pi / 2, 4, "Y"))        # along +Z
    a.parent = holder
    ghost(a)
    S["arrow"], S["arrow_mat"] = a, mat
    return a


# ----------------------------------------------------------------------------- BUBBLE, FIELD, SOUTH, NORTH


def _mag_root(S, col):
    r = e2f.empty("mag_root", (0, 0, 0), col)
    r.rotation_euler = (0, 0, math.radians(SUN_LON))
    S["mag"] = r
    return r


def _earth_lines(S, col, root, south=False, level=0.5, shells=SHELLS, night=0.75, dim=(55, 112, 0.22)):
    """Every Earth line as two halves (north, south) that meet at the equator. With south=True the lines carry the shape
    key "connect": the outer ones let go at the equator and swing out to the cloud's lines."""
    M = 1.0
    B0 = -M / R_JOIN ** 3
    P0, P1, sd, opened = [], [], [], []
    gold0, gold1, gsd, gphi = [], [], [], []
    rng = np.random.default_rng(5)
    for th, phi, reach in _feet(shells):
        half = resample(_dipole_half(th, reach), NPT)
        is_open = south and reach > 16
        s = rng.random()
        inner, outer = half, None
        if is_open:
            p, j = _open_line(th, M, B0)
            inner, outer = resample(p[: j + 1], NPT), resample(p[j:], NPT)
        for m in (1, -1):
            f = np.array([1, m])
            P0.append(spin_z(half * f, phi)), P1.append(spin_z(inner * f, phi)), sd.append((s + 0.37 * (m < 0)) % 1), opened.append(is_open)
            if outer is not None:
                x0 = 47.0 + 9 * (s - 0.5) + 6 * (1 - math.cos(phi))
                gold0.append(np.stack([np.full(NPT, x0), np.full(NPT, outer[0, 0] * math.sin(phi) * 1.35), np.linspace(0, 78, NPT) * m], axis=1))
                gold1.append(spin_z(outer * f, phi)), gsd.append(s), gphi.append(phi)
    P0, P1 = warp(np.array(P0), night=night), warp(np.array(P1), night=night)
    fade = np.ones(P0.shape[:2])
    mat = line_material("earth_lines", BLUE, PALE, level=level, beads=0.0, near=dim, spacing=9.0, speed=6.0, toward=-1, bead_color=PALE_GOLD)
    tint = np.broadcast_to(np.linspace(0.75, 0.0, NPT) ** 1.5, fade.shape).copy()
    S["earth_lines"], S["earth_mat"] = lines("earth_lines", P0, 0.10, mat, col, root, sd, fade, tint, shapes={"connect": P1} if south else None), mat
    if not south:
        return
    g0, g1 = np.array(gold0), warp(np.array(gold1))
    gf = 1 - np.clip((np.abs(g1[..., 2]) - 26) / 40, 0, 1) ** 1.2
    gm = line_material("cloud_lines", GOLD, PALE_GOLD, level=0.42, beads=1.3, bead_color=(1.0, 0.70, 0.30), near=(55, 118, 0.25), spacing=11.0, speed=13.0, toward=-1, sharp=9.0)
    S["cloud_lines"], S["cloud_line_mat"] = lines("cloud_lines", g0, 0.10, gm, col, root, gsd, gf, shapes={"connect": g1}), gm
    # the stream: hair-thin strands scattered round every open line, dark but for the beads that run down to the poles
    ps, ss = [], []
    io = [k for k, o in enumerate(opened) if o]
    for i in range(len(g1)):
        full = resample(np.concatenate([P1[io[i]][:-1], g1[i]]), 110)
        full = resample(full[np.abs(full[:, 2]) < 46], 96)
        for _ in range(3 + int(round(6 * (0.5 + 0.5 * math.cos(gphi[i]))))):
            ps.append(full + rng.normal(0, 1, 3) * np.linspace(0.10, 1.0, 96)[:, None] * 1.15)
            ss.append(rng.random())
    sf = np.broadcast_to(1 - np.clip((np.linspace(0, 1, 96) - 0.55) / 0.45, 0, 1), (len(ps), 96))
    sm = line_material("stream", GOLD, PALE_GOLD, level=0.012, beads=1.7, spacing=8.0, speed=11.0, toward=-1, sharp=13.0, near=(50, 118, 0.35), bead_color=(1.0, 0.58, 0.17))
    S["stream"], S["stream_mat"] = lines("stream", np.array(ps), 0.060, sm, col, root, ss, sf, sides=6), sm


def _revolve(name, xs, rhos, mat, col, parent, fade, seg=128):
    """A surface of revolution about the Sun line, open at its far end; `fade` per ring."""
    n = len(xs)
    a = np.arange(seg) * 2 * np.pi / seg
    V = np.stack([np.repeat(xs, seg), (rhos[:, None] * np.cos(a)).ravel(), (rhos[:, None] * np.sin(a)).ravel()], axis=1)
    F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F)
    me.shade_smooth()
    me.attributes.new("fade", "FLOAT", "POINT").data.foreach_set("value", np.repeat(fade, seg).astype(np.float32))
    me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", V.astype(np.float32).ravel())
    me.materials.append(mat)
    o = ghost(e2f.link(bpy.data.objects.new(name, me), col))
    o.parent = parent
    return o


NOSE, SHOCK, TAIL = 25.0, 32.0, 112.0       # BUBBLE: how far the bubble and the bow shock stand off sunward; the tail's length


def _bubble(S, scene, col, o):
    root = _mag_root(S, col)
    _earth_lines(S, col, root, level=0.50, shells=[(13.5, 10), (17.5, 14), (22.5, 16), (27.5, 18)], night=1.35, dim=(85, 165, 0.25))
    # the bubble: round toward the Sun, drawn out behind
    t = np.linspace(0, 1, 90) ** 1.6
    x = NOSE - t * (NOSE + TAIL)
    s = (NOSE - x) / (NOSE + TAIL)
    rho = 34.0 * np.sqrt(np.clip(1 - np.clip(1 - (NOSE - x) / 46.0, 0, 1) ** 2, 0, 1)) * (1 - 0.62 * np.clip((s - 0.28) / 0.72, 0, 1) ** 1.25)
    rho[0] = 0.02
    mats = []

    def skin(name, lev, thin, fill, streak, blue, gold):
        mat, nd, em = light_material(name)
        clock, lv, sq = _clock(nd), _value(nd, "level", lev), _value(nd, "squeeze", 0.0)
        rest = _attr(nd, "rest").outputs["Vector"]
        q = _sepxyz(nd, rest)
        cx = nd.new("ShaderNodeCombineXYZ")                          # streaks run along the flow, toward the tail
        nd.set(cx, "X", _add(nd, _mul(nd, q["X"], 0.022), _mul(nd, clock, 0.10))), nd.set(cx, "Y", _mul(nd, q["Y"], 0.10)), nd.set(cx, "Z", _mul(nd, q["Z"], 0.10))
        nz = _smooth(nd, nd.noise(1.0, 5.0, 0.6, cx.outputs[0]), 0.36, 0.72)
        face = _facing(nd)
        edge = nd.math("POWER", _inv(nd, face), thin)
        day = _smooth(nd, q["X"], -34.0, 24.0)
        hit = _mul(nd, sq, _smooth(nd, q["X"], -30.0, 20.0))         # the pressed side lights up gold
        k = _add(nd, _mul(nd, edge, _add(nd, 0.55, _mul(nd, nz, 0.45)), _add(nd, 0.45, _mul(nd, day, 0.85), _mul(nd, hit, 0.9))), _mul(nd, _add(nd, fill, _mul(nd, nz, streak)), _add(nd, 0.45, _mul(nd, day, 0.55)), nd.math("SUBTRACT", 1.0, _mul(nd, hit, 0.55))))
        nd.set(em, "Color", nd.mix(_smooth(nd, _mul(nd, hit, _add(nd, 0.35, _smooth(nd, edge, 0.0, 0.25))), 0.03, 0.75), (*blue, 1), (*gold, 1)))
        nd.set(em, "Strength", _mul(nd, k, lv, _attr(nd, "fade").outputs["Fac"]))
        mats.append(mat)
        return mat
    m1 = skin("bubble", 0.55, 5.0, 0.026, 0.080, (0.20, 0.50, 1.0), (1.0, 0.46, 0.11))
    S["bubble"] = _revolve("bubble", x, rho, m1, col, root, np.clip((1 - s) / 0.55, 0, 1) ** 1.3)
    # the bow shock: a thin bright edge standing off the sunward side
    t = np.linspace(0, 1, 70) ** 1.7
    xs = SHOCK - t * 74.0
    m2 = skin("bow_shock", 1.25, 20.0, 0.003, 0.010, (0.55, 0.80, 1.0), (1.0, 0.62, 0.22))
    r2 = np.sqrt(np.clip((SHOCK - xs) * 41.0, 0, None)) * (1 + 0.0022 * (SHOCK - xs))
    r2[0] = 0.02
    S["shock"] = _revolve("bow_shock", xs, r2, m2, col, root, np.clip((1 - t) / 0.75, 0, 1) ** 1.6)
    S["bubble_mats"] = mats
    # squeeze: one node group bends bubble, shock and lines alike
    g, nd, i, out = _geo_group("squeeze")
    sq, wv, clock = _value(nd, "squeeze", 0.0), _value(nd, "wave", 0.0), _clock(nd)
    pos = nd.new("GeometryNodeInputPosition").outputs[0]
    p = _sepxyz(nd, pos)
    free = _smooth(nd, _vm(nd, "LENGTH", pos, out="Value"), 10.2, 21.0)
    day = _smooth(nd, p["X"], -14.0, 22.0)
    x2 = _mul(nd, p["X"], nd.math("SUBTRACT", 1.0, _mul(nd, sq, free, day, 0.38)))
    x2 = nd.math("SUBTRACT", x2, _mul(nd, sq, _smooth(nd, _vm(nd, "LENGTH", pos, out="Value"), 21.0, 32.0), _smooth(nd, p["X"], -60.0, 6.0), 2.5))
    at = nd.math("SUBTRACT", 18.0, _mul(nd, wv, 125.0))              # a pinch runs down the tail
    bell = nd.math("DIVIDE", nd.math("SUBTRACT", p["X"], at), 19.0)
    bell = nd.math("EXPONENT", _mul(nd, bell, bell, -1.0))
    env = _mul(nd, _smooth(nd, wv, 0.0, 0.08), nd.math("SUBTRACT", 1.0, _smooth(nd, wv, 0.75, 1.0)))
    nz = nd.new("ShaderNodeTexNoise", noise_dimensions="4D", inputs={"Scale": 0.045, "Detail": 0.5})
    nd.l.new(pos, nz.inputs["Vector"]), nd.set(nz, "W", _mul(nd, clock, 0.8))
    buffet = _mul(nd, nd.math("SUBTRACT", nz.outputs[0], 0.5), sq, 0.16)
    side = _add(nd, 1.0, _mul(nd, free, _add(nd, buffet, _mul(nd, bell, env, -0.15), _mul(nd, sq, day, -0.06))))
    cx = nd.new("ShaderNodeCombineXYZ")
    nd.set(cx, "X", x2), nd.set(cx, "Y", _mul(nd, p["Y"], side)), nd.set(cx, "Z", _mul(nd, p["Z"], side))
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(i.outputs[0], sp.inputs["Geometry"]), nd.l.new(cx.outputs[0], sp.inputs["Position"]), nd.l.new(sp.outputs[0], out.inputs[0])
    S["squeeze_group"] = g
    for ob in (S["bubble"], S["shock"], S["earth_lines"]):
        ob.modifiers.new("squeeze", "NODES").node_group = g
    S["shaker"] = shaker([S["earth_lines"]], amp=1.0)
    cloud(S, col, root, level=0.62, x=62.0, half=66.0)


def squeeze(S, pts, wave=None):
    """BUBBLE: press the sunward side in, [(frame, 0..1), ...]; the edge flares gold with it. wave = [(frame, 0..1), ...]
    sends the pinch down the tail (0 at the nose, 1 gone)."""
    for t in [S["squeeze_group"]] + [m.node_tree for m in S["bubble_mats"]]:
        _pts(t.nodes["squeeze"].outputs[0], pts)
    if wave:
        _pts(S["squeeze_group"].nodes["wave"].outputs[0], wave, linear=True)


def slam(S, first, hit, last, x0=66.0):
    """BUBBLE: the whole blow. The cloud comes in from x0 at `first`, meets the bow shock at `hit`, drives the bubble in
    within a third of a second, wraps round it, and the bubble settles, still pressed, by `last`."""
    cloud_keys(S, x=[(first, x0), (hit, SHOCK + 1.0), (hit + 9, 21.0), (last, 20.0)], wrap=[(first, 0.0), (hit - 2, 0.12), (hit + 26, 1.0)])
    for fc in _curves(S["cloud"]):
        for k in fc.keyframe_points:
            if round(k.co[0]) == first:
                k.interpolation = "LINEAR"
    squeeze(S, [(first, 0.0), (hit - 1, 0.0), (hit + 9, 1.0), (hit + 24, 0.74), (last, 0.80)], [(hit, 0.0), (hit + 60, 1.0)])
    shake(S, [(first, 0.0), (hit, 0.0), (hit + 8, 1.0), (last, 0.45)])


def _field(S, scene, col, o):
    root = _mag_root(S, col)
    _earth_lines(S, col, root, level=0.62)
    c = cloud(S, col, root, level=0.75, x=41.0)
    # the cloud's own field, carried inside it: which way it points is still open
    rng = np.random.default_rng(3)
    L = []
    for y in np.linspace(-40, 40, 9):
        for dx in (5.0, 13.0):
            z = np.linspace(-46, 46, NPT)
            yy = y + (4.0 if dx > 9 else 0.0)
            L.append(np.stack([dx + 0.0042 * (yy * yy + z * z) + 1.2 * np.sin(z * 0.09 + yy), yy + 1.4 * np.sin(z * 0.07 + dx), z], axis=1))
    L = np.array(L)
    fd = 1 - np.clip(np.abs(L[..., 2]) / 46, 0, 1) ** 2
    m = line_material("cloud_lines", GOLD, level=0.34, near=(50, 118, 0.3))
    S["cloud_lines"], S["cloud_line_mat"] = lines("cloud_lines", L, 0.10, m, col, c, rng.random(len(L)), fd), m
    field_arrow(S, col, c, (-3.0, 14.0, 0.0))
    S["shaker"] = shaker([S["earth_lines"]])


def _south(S, scene, col, o):
    root = _mag_root(S, col)
    _earth_lines(S, col, root, south=True, level=0.55)
    cloud(S, col, root, level=0.50, x=37.0)
    S["polar_mat"] = mat_polar(level=1.0)
    S["polar"] = shell("polar_light", RE * 1.012, S["polar_mat"], col, root)
    field_arrow(S, col, root, (36.0, 14.0, 0.0))
    S["arrow"].rotation_euler[1] = math.pi
    S["shaker"] = shaker([S["earth_lines"], S["cloud_lines"], S["stream"]], amp=0.8)
    connect(S, 1.0)


def connect(S, v, frame=None):
    """SOUTH: 0 = the Earth's lines closed and the cloud's lines still upstream; 1 = joined."""
    for k in ("earth_lines", "cloud_lines"):
        kb = S[k].data.shape_keys.key_blocks["connect"]
        kb.value = v
        if frame is not None:
            kb.keyframe_insert("value", frame=frame)


def pour(S, v, frame=None):
    """SOUTH: how strongly the energy streams in (0..1): the beads, the strands and the light round the poles."""
    for mat, name, full in ((S["stream_mat"], "fade", 1.0), (S["polar_mat"], "level", 1.0), (S["cloud_line_mat"], "beads", 1.3), (S["earth_mat"], "beads", 1.2)):
        s = mat.node_tree.nodes[name].outputs[0]
        s.default_value = v * full
        if frame is not None:
            s.keyframe_insert("default_value", frame=frame)


def _drape_line(rho_eq, M, B0):
    """NORTH: the outside line that crosses the equator at rho_eq, from the equator up; (m, 2)."""
    return _trace(rho_eq, 1e-3, M, B0, 1, h=0.3, stop=lambda a, b: b > 62)


def _north(S, scene, col, o):
    root = _mag_root(S, col)
    M = 1.0
    B0 = 2 * M / R_BUBBLE ** 3
    # the Earth's own lines, closed inside the bubble
    P, sd = [], []
    rng = np.random.default_rng(5)
    for th, phi, reach in _feet([(13.5, 10), (17.0, 14), (20.5, 16), (24.0, 18)]):
        up = resample(_trace(reach, 1e-3, M, B0, 1, stop=lambda a, b: math.hypot(a, b) < RE), NPT)[::-1]
        full = np.concatenate([up, (up * np.array([1, -1]))[::-1][1:]])
        P.append(spin_z(full, phi)), sd.append(rng.random())
    mat = line_material("earth_lines", BLUE, PALE, level=0.62, near=(55, 112, 0.22), spacing=9.0)
    S["earth_lines"], S["earth_mat"] = lines("earth_lines", warp(np.array(P)), 0.10, mat, col, root, sd), mat
    # the cloud's lines: each one bends round the bubble while it is carried past it. Slot k moves to slot k + 1
    slots, dt, gap = 16, 0.05, 10.5
    step = int(gap / dt)
    a = R_BUBBLE * 1.03
    A0, K1, K2, sds, dim = [], [], [], [], []
    for y0, bright in ((-27.0, 0.45), (-14.0, 0.8), (-5.5, 1.0), (-1.2, 1.0), (1.2, 1.0), (5.5, 1.0), (14.0, 0.6), (27.0, 0.3)):
        x, y, trail = 62.0, y0, []
        for _ in range(step * slots + 1):
            trail.append((x, y))
            r2 = x * x + y * y
            c2, s2 = (x * x - y * y) / r2, 2 * x * y / r2
            x, y = x - (1 - a * a / r2 * c2) * dt, y + a * a / r2 * s2 * dt
        half = []
        for i in range(0, 2 * slots - 1):
            px, py = trail[i * step // 2]
            up = resample(_drape_line(max(R_BUBBLE * 1.004, math.hypot(px, py)), M, B0), NPT)
            full = spin_z(np.concatenate([(up * np.array([1, -1]))[::-1], up[1:]]), math.atan2(py, px))
            w = np.clip((np.abs(full[:, 2]) - 20) / 42, 0, 1)      # held in the middle, the far ends are carried on
            w = w * w * (3 - 2 * w)
            full[:, 0] += w * (62.0 - i * step // 2 * dt - full[:, 0])
            full[:, 1] += w * (y0 - full[:, 1])
            half.append(full)
        for k in range(slots - 1):
            A0.append(half[2 * k]), K1.append(half[2 * k + 1]), K2.append(half[2 * k + 2])
            dim.append(np.full(2 * NPT - 1, bright))
            sds.append((y0 * 0.37) % 1)                             # the same along a row, so a slot change does not show
    gm = line_material("cloud_lines", GOLD, PALE_GOLD, level=0.42, near=(50, 125, 0.22))
    nd = e2f.Nodes(gm.node_tree)                                    # fade by place, so lines come and go softly
    em = next(n for n in nd.n if n.type == "EMISSION")
    q = _sepxyz(nd, nd.new("ShaderNodeTexCoord").outputs["Object"])
    edge = _mul(nd, nd.math("SUBTRACT", 1.0, _smooth(nd, q["X"], 30.0, 43.0)), _smooth(nd, q["X"], -78.0, -30.0),
                nd.math("SUBTRACT", 1.0, _smooth(nd, nd.math("ABSOLUTE", q["Z"]), 24.0, 58.0)))
    nd.set(em, "Strength", _mul(nd, em.inputs["Strength"].links[0].from_socket, edge))
    S["cloud_lines"], S["cloud_line_mat"] = lines("cloud_lines", warp(np.array(A0)), 0.10, gm, col, root, sds, np.array(dim), shapes={"slide_1": warp(np.array(K1)), "slide_2": warp(np.array(K2))}), gm
    # the gas slipping past: thin strands of the flow round the bubble with beads running down them
    F, fs = [], []
    B2 = 2.0 / (R_BUBBLE * 1.05) ** 3
    for ring, m in ((3.0, 6), (9.0, 12), (16.0, 16), (24.0, 18)):
        for k in range(m):
            p = resample(_trace(ring * (1 + 0.25 * rng.random()), 58.0, 1.0, B2, -1, h=0.3, stop=lambda _, w: w < -80), 90)
            phi = 2 * math.pi * (k + rng.random() * 0.6) / m
            F.append(np.stack([p[:, 1], p[:, 0] * math.cos(phi), p[:, 0] * math.sin(phi)], axis=1)), fs.append(rng.random())
    al = np.linspace(0, 1, 90)
    ff = np.broadcast_to(np.clip((al - 0.10) / 0.16, 0, 1) * np.clip((1 - al) / 0.35, 0, 1), (len(F), 90)) * np.where(np.array(F)[..., 1] > 4, 0.25, 1.0)
    fm = line_material("stream", GOLD, PALE_GOLD, level=0.015, beads=1.15, spacing=15.0, speed=16.0, toward=1, sharp=9.0, near=(50, 125, 0.3), bead_color=(1.0, 0.72, 0.32))
    S["stream"], S["stream_mat"] = lines("stream", warp(np.array(F)), 0.060, fm, col, root, fs, ff, sides=6), fm
    cloud(S, col, root, level=0.42, x=37.0)
    field_arrow(S, col, root, (36.0, 14.0, 0.0))
    S["shaker"] = shaker([S["earth_lines"]], amp=0.6)
    slide(S, 0, 600)


def slide(S, first, last, slot=26):
    """NORTH: carry the cloud's lines past the bubble from frame first to last; `slot` (even) = frames for one line to
    reach the next one's place (smaller = faster). The build does it for frames 0..600; call it again to change it."""
    sk = S["cloud_lines"].data.shape_keys
    k1, k2 = sk.key_blocks["slide_1"], sk.key_blocks["slide_2"]
    if sk.animation_data:
        sk.animation_data_clear()
    h = max(2, slot // 2)
    f = first
    while f <= last:
        for b, pts in ((k1, ((0, 0.0), (h, 1.0), (2 * h - 1, 1.0 / h))), (k2, ((0, 0.0), (h, 0.0), (2 * h - 1, 1.0 - 1.0 / h)))):
            for d, v in pts:
                b.value = v
                b.keyframe_insert("value", frame=f + d)
        f += 2 * h
    for fc in _curves(sk):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def arrow_turn(S, first, settle, to="south", turns=1.0, wobble=0.5):
    """FIELD, SOUTH, NORTH: the cloud's field arrow swings undecided from frame `first` and comes to rest at frame `settle`
    pointing "south" or "north"; to=None keeps it swinging all the way."""
    a = S["arrow"]
    n = max(3, int(round((settle - first) / 14)))
    base = {"south": math.pi, "north": 0.0, None: math.pi / 2}[to]
    for i in range(n + 1):
        t = i / n
        ang = base + (0 if to is None else (1 - t) * 2 * math.pi * turns) + (1.0 if to is None else 1 - t) * math.pi * wobble * math.sin(i * 2.4)
        a.rotation_euler[1] = ang
        a.keyframe_insert("rotation_euler", index=1, frame=first + (settle - first) * t)


# ----------------------------------------------------------------------------- RADIO


def hops(lat, lon, bearing, hop=13.0, n=3, height=0.78, pts=36):
    """A shortwave path: from (lat, lon) along a great circle, up to the layer and back to the ground, n times."""
    u, e, nn = local_axes(lat, lon)
    d = (nn * math.cos(math.radians(bearing)) + e * math.sin(math.radians(bearing))).normalized()
    out = []
    for i in range(n * pts + 1):
        a = math.radians(hop) * i / pts
        t = (i / pts) % 1.0
        out.append((u * math.cos(a) + d * math.sin(a)) * (RE + 0.03 + height * (1 - abs(2 * t - 1) ** 1.7)))
    return np.array(out)


def _radio(S, scene, col, o):
    P = []
    for lat, lon, brs in ((40.7, -74.0, (52, 95, 140, 200, 268)), (29.8, -95.4, (20, 150, 235, 290)), (-15.8, -47.9, (345, 40, 300))):
        for b in brs:
            P.append(resample(hops(lat, lon, b, hop=13.0 + (b % 7) * 0.5), 150))
    m = line_material("radio", PALE, level=0.75, beads=2.4, spacing=3.2, speed=2.6, sharp=7.0, bead_color=(0.92, 0.98, 1.0), even=True)
    S["radio"], S["radio_mat"] = lines("radio", np.array(P), 0.032, m, col), m
    # the upper layer: a faint blue skin over the day side
    mat, nd, em = light_material("layer")
    co = nd.new("ShaderNodeTexCoord").outputs["Object"]
    day = _smooth(nd, _vm(nd, "DOT_PRODUCT", _vm(nd, "NORMALIZE", co), tuple(Vector(S["sun"]).normalized()), out="Value"), -0.05, 0.45)
    face = _facing(nd)
    rim = nd.math("POWER", _inv(nd, face), 9.0)
    n = _smooth(nd, nd.noise(0.35, 5.0, 0.6, co), 0.35, 0.75)
    lev, wash = _value(nd, "level", 0.30), _value(nd, "wash", 0.0)
    k = _mul(nd, _add(nd, 0.018, _mul(nd, rim, 0.9)), _add(nd, 0.6, _mul(nd, n, 0.6)), lev, _add(nd, 1.0, _mul(nd, wash, 1.8)))
    nd.set(em, "Color", (0.34, 0.62, 1.0, 1))
    nd.set(em, "Strength", _mul(nd, k, day, _smooth(nd, face, 0.0, 0.20), _front_only(nd)))
    S["layer_mat"], S["layer"] = mat, shell("layer", RE + 0.80, mat, col, seg=224)


def _earth_value(S, name, pts):
    """Key one of the globe's own values (earth.py), when it has it."""
    if S["earth"] and name in S["earth"].get("values", {}):
        import earth
        earth.ramp_value(S["earth"], name, pts)


def radio_out(S, first, last, wash=1.0):
    """RADIO: the flare's light washes over the day side at `first` and the radio paths die by `last`."""
    mid = first + max(4, (last - first) // 3)
    _pts(S["layer_mat"].node_tree.nodes["wash"].outputs[0], [(first, 0.0), (mid, wash), (last, 0.22 * wash)])
    _earth_value(S, "wash", [(first, 0.0), (last, wash)])
    _pts(S["radio_mat"].node_tree.nodes["fade"].outputs[0], [(mid - 2, 1.0), (last, 0.0)])


# ----------------------------------------------------------------------------- SWARM


def _swarm_data(count, seed=4):
    """Orbits: a few big constellations in tidy planes, and everyone else scattered."""
    rng = np.random.default_rng(seed)
    R, I, O, H = [], [], [], []
    for inc, planes, per, r in ((53.0, 72, 22, 0.86), (53.2, 72, 22, 0.80), (43.0, 60, 24, 0.74), (70.0, 36, 20, 0.92), (97.6, 24, 26, 0.96), (87.9, 12, 40, 1.45), (48.0, 20, 20, 1.60)):
        for p in range(planes):
            for k in range(per):
                R.append(RE + r + rng.normal(0, 0.012)), I.append(inc), O.append(360 * p / planes + rng.normal(0, 0.5))
                H.append(360 * k / per + 360 * p / planes / per * 5 + rng.normal(0, 1.6))
    for _ in range(1500):
        R.append(RE + rng.uniform(0.6, 1.9)), I.append(rng.choice([98, 82, 74, 65, 51.6, 35, 28.5]) + rng.normal(0, 1.5)), O.append(rng.uniform(0, 360)), H.append(rng.uniform(0, 360))
    k = rng.permutation(len(R))[: count or len(R)]
    R, I, O, H = (np.array(v)[k] for v in (R, I, O, H))
    return rng, R, np.radians(I), np.radians(O), np.radians(H)


def _gn_attr(nd, name, kind="FLOAT"):
    n = nd.new("GeometryNodeInputNamedAttribute", data_type=kind)
    n.inputs["Name"].default_value = name
    return n.outputs["Attribute"]


def _store(nd, geo, name, val):
    n = nd.new("GeometryNodeStoreNamedAttribute", data_type="FLOAT", domain="POINT")
    n.inputs["Name"].default_value = name
    nd.l.new(geo, n.inputs["Geometry"])
    nd.l.new(val, next(s for s in n.inputs if s.name == "Value" and s.enabled))
    return n.outputs["Geometry"]


def _plume_mesh(name, mat, flare, sides=10):
    """A soft little jet along +Z, one unit long, its nozzle at the origin."""
    prof = [(0.0, 0.03), (0.15, 0.075), (0.4, 0.13), (0.7, 0.17), (1.0, 0.19)] if flare else [(0.0, 0.07), (0.1, 0.10), (0.4, 0.07), (0.7, 0.035), (1.0, 0.0)]
    V, F, a = [], [], []
    for z, r in prof:
        for k in range(sides):
            t = 2 * math.pi * k / sides
            V.append((r * math.cos(t), r * math.sin(t), z)), a.append(z)
    for i in range(len(prof) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            F.append((i * sides + k, i * sides + k2, (i + 1) * sides + k2, (i + 1) * sides + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.shade_smooth()
    me.attributes.new("along", "FLOAT", "POINT").data.foreach_set("value", a)
    me.materials.append(mat)
    return me


def _mat_plume(name, hot, cool, level, falloff):
    mat, nd, em = light_material(name)
    al = _attr(nd, "along").outputs["Fac"]
    c = nd.math("POWER", _facing(nd), 1.6)
    amt = _attr(nd, "amount", "INSTANCER").outputs["Fac"]
    nd.set(em, "Color", nd.mix(_smooth(nd, al, 0.0, 0.6), (*hot, 1), (*cool, 1)))
    nd.set(em, "Strength", _mul(nd, c, nd.math("POWER", _inv(nd, al), falloff), amt, _value(nd, "level", level)))
    return mat


CLIMB = 0.95                               # how far the maneuvering half climbs (drawn far larger than life)
OMEGA = math.radians(3.6)                  # the satellites' pace, radians a second at 10.8 units


def swarm(S, col, count=0, size=0.017, lost=64):
    """The satellites: one mesh of points, moved by geometry nodes."""
    rng, R, I, O, H = _swarm_data(count)
    n = len(R)
    PX = np.stack([np.cos(O), np.sin(O), np.zeros(n)], 1)
    QX = np.stack([-np.sin(O) * np.cos(I), np.cos(O) * np.cos(I), np.sin(I)], 1)
    W = OMEGA * (10.8 / R) ** 1.5
    me = bpy.data.meshes.new("swarm")
    me.vertices.add(n)
    me.vertices.foreach_set("co", (PX * R[:, None]).astype(np.float32).ravel())
    die = np.zeros(n)
    die[rng.permutation(n)[:lost]] = 1
    mover = (rng.random(n) < 0.48) & (die == 0)
    rnd = rng.random(n)
    for k, v in dict(o_r=R, o_h=H, o_w=W, mover=mover, die=die, rnd=rnd, rnd2=rng.random(n), big=rng.random(n) ** 6).items():
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, dtype=np.float32))
    for k, v in (("o_p", PX), ("o_q", QX)):
        me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", v.astype(np.float32).ravel())
    ob = ghost(e2f.link(bpy.data.objects.new("swarm", me), col))
    # materials
    pm, nd, em = flat_light("sat_points")
    nd.set(em, "Color", nd.mix(_attr(nd, "warm").outputs["Fac"], (0.80, 0.90, 1.0, 1), (1.0, 0.40, 0.10, 1)))
    nd.set(em, "Strength", _mul(nd, _attr(nd, "glow").outputs["Fac"], _value(nd, "level", 1.5)))
    puff_mat = _mat_plume("puff", (0.62, 0.84, 1.0), (0.22, 0.50, 1.0), 2.2, 2.0)
    burn_mat = _mat_plume("reentry", (1.0, 0.80, 0.50), (1.0, 0.25, 0.05), 3.0, 1.5)
    puff_ob = bpy.data.objects.new("puff_shape", _plume_mesh("puff_shape", puff_mat, True))
    burn_ob = bpy.data.objects.new("reentry_shape", _plume_mesh("reentry_shape", burn_mat, False))
    # nodes
    g, nd, i, out = _geo_group("swarm")
    clock = _clock(nd)
    bn, sf, ls, share = _value(nd, "burn", 0.0), _value(nd, "safe", 0.0), _value(nd, "lost", 0.0), _value(nd, "safe_share", 0.38)
    r, h, w = _gn_attr(nd, "o_r"), _gn_attr(nd, "o_h"), _gn_attr(nd, "o_w")
    mv, dd, r1, r2, big = (_gn_attr(nd, k) for k in ("mover", "die", "rnd", "rnd2", "big"))
    p, q = _gn_attr(nd, "o_p", "FLOAT_VECTOR"), _gn_attr(nd, "o_q", "FLOAT_VECTOR")
    # burn 0..1 is the whole maneuver; each satellite lights within the first tenth
    t = nd.math("SUBTRACT", _mul(nd, bn, 1.10), _mul(nd, r1, 0.10))
    env = _mul(nd, _smooth(nd, t, 0.0, 0.035), nd.math("SUBTRACT", 1.0, _smooth(nd, t, 0.30, 0.72)), mv)
    rise = _mul(nd, _smooth(nd, t, 0.03, 0.98), mv, _add(nd, 0.75, _mul(nd, r2, 0.5)), CLIMB)
    # lost 0..1: each doomed one goes at its own moment, sinks, flares orange and is gone
    d = _mul(nd, _linear(nd, nd.math("SUBTRACT", _mul(nd, ls, 1.35), r1), 0.0, 0.35), dd)
    sink = _mul(nd, nd.math("POWER", d, 2.2), nd.math("SUBTRACT", r, RE + 0.16))
    fire = _mul(nd, _smooth(nd, d, 0.25, 0.70), nd.math("SUBTRACT", 1.0, _smooth(nd, d, 0.80, 1.0)))
    alive = nd.math("SUBTRACT", 1.0, _smooth(nd, d, 0.86, 1.0))
    rad = nd.math("SUBTRACT", _add(nd, r, rise), sink)
    ang = _add(nd, h, _mul(nd, w, clock))
    cs, sn = nd.math("COSINE", ang), nd.math("SINE", ang)
    pos = _scale(nd, _vm(nd, "ADD", _scale(nd, p, cs), _scale(nd, q, sn)), rad)
    back = _vm(nd, "SUBTRACT", _scale(nd, p, sn), _scale(nd, q, cs))                        # against the motion
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(i.outputs[0], sp.inputs["Geometry"])
    # safe mode: a share of them goes dim and amber, one after another
    dim = _mul(nd, nd.math("LESS_THAN", r2, share), _smooth(nd, nd.math("SUBTRACT", _mul(nd, sf, 1.4), r1), 0.0, 0.4), nd.math("SUBTRACT", 1.0, dd))
    glow = _mul(nd, _add(nd, 0.55, _mul(nd, r2, 0.5), _mul(nd, big, 1.2), _mul(nd, env, 0.7), _mul(nd, fire, 1.6)), nd.math("SUBTRACT", 1.0, _mul(nd, dim, 0.66)))
    # everything is worked out on the resting mesh and stored before the points move
    geo = i.outputs[0]
    siz = _mul(nd, _add(nd, 0.85, _mul(nd, big, 0.9), _mul(nd, env, 0.15)), alive, _value(nd, "size", size))
    for k, v in (("glow", glow), ("warm", nd.math("MAXIMUM", _mul(nd, dim, 1.0), fire)), ("size", siz)):
        geo = _store(nd, geo, k, v)
    nd.l.new(geo, sp.inputs["Geometry"]), nd.l.new(pos, sp.inputs["Position"])
    pt = nd.new("GeometryNodeMeshToPoints")
    nd.l.new(sp.outputs[0], pt.inputs["Mesh"])
    nd.l.new(_gn_attr(nd, "size"), pt.inputs["Radius"])
    sm = nd.new("GeometryNodeSetMaterial")
    nd.l.new(pt.outputs[0], sm.inputs["Geometry"])
    sm.inputs["Material"].default_value = pm

    def jets(amount, length, thick, shape):
        gg = _store(nd, pt.outputs[0], "amount", amount)
        info = nd.new("GeometryNodeObjectInfo")
        info.inputs["Object"].default_value = shape
        ins = nd.new("GeometryNodeInstanceOnPoints")
        rot = nd.new("FunctionNodeAlignRotationToVector", axis="Z")
        nd.l.new(back, rot.inputs["Vector"])
        cx = nd.new("ShaderNodeCombineXYZ")
        for ax, v in (("X", thick), ("Y", thick), ("Z", length)):
            nd.set(cx, ax, v)
        nd.l.new(gg, ins.inputs["Points"]), nd.l.new(nd.math("GREATER_THAN", amount, 0.01), ins.inputs["Selection"]), nd.l.new(info.outputs["Geometry"], ins.inputs["Instance"])
        nd.l.new(rot.outputs[0], ins.inputs["Rotation"]), nd.l.new(cx.outputs[0], ins.inputs["Scale"])
        return ins.outputs[0]
    j1 = jets(env, _mul(nd, _add(nd, 0.25, _mul(nd, env, 0.75)), _add(nd, 0.24, _mul(nd, r2, 0.16))), _mul(nd, _add(nd, 0.25, _mul(nd, env, 0.75)), 0.24), puff_ob)
    j2 = jets(fire, _mul(nd, fire, _add(nd, 1.5, r2)), 0.42, burn_ob)
    jn = nd.new("GeometryNodeJoinGeometry")
    for x in (sm.outputs[0], j1, j2):
        nd.l.new(x, jn.inputs[0])
    nd.l.new(jn.outputs[0], out.inputs[0])
    ob.modifiers.new("swarm", "NODES").node_group = g
    S["swarm"], S["swarm_group"], S["sat_mat"], S["puff_mat"], S["burn_mat"] = ob, g, pm, puff_mat, burn_mat
    S["swarm_count"], S["movers"] = n, int(mover.sum())
    # faint orbit lines, for the shape of the paths
    t = np.linspace(0, 2 * np.pi, 200)
    P = []
    for inc, node, rr in [(53, x, 10.86) for x in range(0, 360, 30)] + [(97.6, x, 10.96) for x in range(10, 360, 60)] + [(70, x, 10.92) for x in range(25, 360, 60)]:
        P.append(rr * orbit(inc, node, t))
    m = line_material("orbit_lines", (0.42, 0.66, 1.0), level=0.10, even=True)
    S["orbits"], S["orbit_mat"] = lines("orbit_lines", np.array(P), 0.022, m, col, sides=6), m
    # the last stretch of path behind each lost craft
    idx = np.nonzero(die)[0]
    mt, nd, em = light_material("lost_tails")
    clock, ls = _clock(nd), _value(nd, "lost", 0.0)
    at = lambda k: _attr(nd, k).outputs["Fac"]
    turn = nd.math("DIVIDE", _add(nd, at("o_h"), _mul(nd, at("o_w"), clock)), 2 * math.pi)
    behind = nd.math("FRACT", _add(nd, nd.math("SUBTRACT", turn, at("along")), 50.0))
    dt = _linear(nd, nd.math("SUBTRACT", _mul(nd, ls, 1.35), at("rnd")), 0.0, 0.35)
    tail = nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", behind, nd.math("MAXIMUM", 0.001, _mul(nd, 0.16, nd.math("SUBTRACT", 1.0, dt)))), clamp=True)
    on = _mul(nd, _smooth(nd, ls, 0.0, 0.03), nd.math("SUBTRACT", 1.0, _smooth(nd, dt, 0.35, 0.8)))
    nd.set(em, "Color", (1.0, 0.62, 0.30, 1))
    nd.set(em, "Strength", _mul(nd, _smooth(nd, _facing(nd), 0.5, 0.95), nd.math("POWER", tail, 1.5), on, 0.5))
    P = np.array([R[k] * (np.cos(t)[:, None] * PX[k] + np.sin(t)[:, None] * QX[k]) for k in idx])
    o2 = lines("lost_tails", P, 0.02, mt, col, sides=5)
    for key, v in (("o_h", H), ("o_w", W), ("rnd", rnd)):
        o2.data.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", np.repeat(v[idx], 200 * 5).astype(np.float32))
    S["tails"], S["tail_mat"] = o2, mt
    return ob


def orbit(inc, node, t):
    """Unit circle of an orbit (degrees) at angles t: (len(t), 3)."""
    a, b = math.radians(node), math.radians(inc)
    p, q = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)])
    return np.cos(t)[:, None] * p + np.sin(t)[:, None] * q


def swarm_burn(S, first, last):
    """SWARM: nearly half of the satellites light their thrusters at `first` and are on the higher shell by `last`."""
    _pts(S["swarm_group"].nodes["burn"].outputs[0], [(first, 0.0), (last, 1.0)], linear=True)


def swarm_safe(S, first, last, share=0.38):
    """SWARM: `share` of the satellites go dim and amber, one after another, between the two frames."""
    S["swarm_group"].nodes["safe_share"].outputs[0].default_value = share
    _pts(S["swarm_group"].nodes["safe"].outputs[0], [(first, 0.0), (last, 1.0)], linear=True)


def swarm_lost(S, first, last):
    """SWARM: a few orbits end between the two frames; each point sinks, streaks orange and is gone."""
    for t in (S["swarm_group"], S["tail_mat"].node_tree):
        _pts(t.nodes["lost"].outputs[0], [(first, 0.0), (last, 1.0)], linear=True)


# ----------------------------------------------------------------------------- TRACKS


def _tracks(S, scene, col, o):
    """Tidy orbit lines, each a narrow ribbon lying on its shell; "smear" widens it into a band of shifting streaks."""
    rng = np.random.default_rng(8)
    n, m = 321, 9
    t, v = np.linspace(0, 2 * np.pi, n), np.linspace(-1, 1, m)
    co, side, along, across, seeds, F = [], [], [], [], [], []
    orbits = [(53, x, 11.0) for x in range(0, 360, 24)] + [(74, x, 11.35) for x in range(8, 360, 45)] + [(97.6, x, 11.2) for x in range(20, 360, 60)] + [(30, x, 11.5) for x in range(0, 360, 90)]
    for k, (inc, node, r) in enumerate(orbits):
        c = r * orbit(inc, node, t)
        nrm = np.cross(c[0], c[n // 4])
        nrm /= np.linalg.norm(nrm)
        base = k * n * m
        co.append(np.repeat(c, m, axis=0)), side.append(np.broadcast_to(nrm, (n * m, 3)))
        along.append(np.repeat(t / (2 * np.pi), m)), across.append(np.tile(v, n)), seeds.append(np.full(n * m, rng.random()))
        F += [(base + i * m + j, base + i * m + j + 1, base + (i + 1) * m + j + 1, base + (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    me = bpy.data.meshes.new("tracks")
    me.from_pydata(np.concatenate(co).tolist(), [], F)
    me.shade_smooth()
    for k, x in (("along", along), ("across", across), ("seed", seeds)):
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.concatenate(x).astype(np.float32))
    me.attributes.new("side", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.concatenate(side).astype(np.float32).ravel())
    ob = ghost(e2f.link(bpy.data.objects.new("tracks", me), col))
    g, nd, i, out = _geo_group("tracks")
    clock, sm = _clock(nd), _value(nd, "smear", 0.0)
    pos = nd.new("GeometryNodeInputPosition").outputs[0]

    def nz(scale, speed, off):
        q = nd.new("ShaderNodeTexNoise", noise_dimensions="4D", inputs={"Scale": scale, "Detail": 1.0})
        nd.l.new(pos, q.inputs["Vector"])
        nd.set(q, "W", _add(nd, _mul(nd, clock, speed), _mul(nd, _gn_attr(nd, "seed"), 40.0), off))
        return nd.math("SUBTRACT", q.outputs[0], 0.5)
    wide = _add(nd, 0.014, _mul(nd, sm, _add(nd, 0.62, _mul(nd, nz(0.16, 0.35, 3.0), 1.6))))
    off = _add(nd, _mul(nd, _gn_attr(nd, "across"), wide), _mul(nd, sm, nz(0.11, 0.45, 9.0), 3.8))
    lift = _mul(nd, sm, nz(0.13, 0.30, 21.0), 0.9)
    mv = _vm(nd, "ADD", _scale(nd, _gn_attr(nd, "side", "FLOAT_VECTOR"), off), _scale(nd, _vm(nd, "NORMALIZE", pos), lift))
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(i.outputs[0], sp.inputs["Geometry"]), nd.l.new(mv, sp.inputs["Offset"]), nd.l.new(sp.outputs[0], out.inputs[0])
    ob.modifiers.new("tracks", "NODES").node_group = g
    mat, nd, em = light_material("tracks")
    clock, sm, lev = _clock(nd), _value(nd, "smear", 0.0), _value(nd, "level", 0.75)
    al, ac, sd = (_attr(nd, k).outputs["Fac"] for k in ("along", "across", "seed"))
    cx = nd.new("ShaderNodeCombineXYZ")
    ta = _mul(nd, al, 2 * math.pi)
    nd.set(cx, "X", _mul(nd, nd.math("COSINE", ta), 1.4)), nd.set(cx, "Y", _mul(nd, nd.math("SINE", ta), 1.4)), nd.set(cx, "Z", _add(nd, _mul(nd, ac, 6.0), _mul(nd, sd, 90.0)))
    q = nd.new("ShaderNodeTexNoise", noise_dimensions="4D", inputs={"Scale": 1.0, "Detail": 3.0})
    nd.l.new(cx.outputs[0], q.inputs["Vector"]), nd.set(q, "W", _mul(nd, clock, 0.5))
    streak = nd.math("POWER", _smooth(nd, q.outputs[0], 0.34, 0.74), 1.5)
    band = _mul(nd, streak, nd.math("SUBTRACT", 1.0, _mul(nd, ac, ac)), 0.42)
    dash = _add(nd, 0.55, _mul(nd, nd.math("POWER", nd.math("FRACT", _add(nd, _mul(nd, clock, 0.05), _mul(nd, sd, 9.0), _mul(nd, al, -3.0), 50.0)), 14.0), 2.0))
    nd.set(em, "Color", nd.ramp(sm, [(0.05, (0.40, 0.72, 1.0)), (0.45, (1.0, 0.76, 0.50)), (0.9, (1.0, 0.62, 0.27))]))
    nd.set(em, "Strength", _mul(nd, nd.mixf(_smooth(nd, sm, 0.0, 0.14), dash, band), lev))
    me.materials.append(mat)
    S["tracks"], S["tracks_group"], S["tracks_mat"] = ob, g, mat


def tracks_smear(S, pts):
    """TRACKS: key "smear" through [(frame, 0..1), ...]; 0 = tidy lines, 1 = a smeared, shifting band."""
    for t in (S["tracks_group"], S["tracks_mat"].node_tree):
        _pts(t.nodes["smear"].outputs[0], pts)


# ----------------------------------------------------------------------------- ROUTE

POLAR = [(40.7, -74.0), (62.0, -76.0), (86.5, -100.0), (68.0, 122.0), (40.1, 116.5)]
SOUTHERN = [(40.7, -74.0), (52.0, -100.0), (57.5, -135.0), (54.5, -172.0), (49.5, 152.0), (43.0, 131.0), (40.1, 116.5)]
ROUTE_ALT = 0.16


def route_path(places, n=160, alt=ROUTE_ALT):
    """A smooth path over the ground through [(lat, lon), ...] as (n, 3); it lifts off and lands at its ends."""
    p = [latlon(a, b).normalized() for a, b in places]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for k in range(1, len(p) - 2):
        a, b, c, d = p[k - 1], p[k], p[k + 1], p[k + 2]
        for i in range(60):
            t = i / 60
            out.append(tuple(((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) * 0.5))
    out.append(tuple(p[-2]))
    out = np.array(out)
    out = resample(out / np.linalg.norm(out, axis=1, keepdims=True), n)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    s = np.linspace(0, 1, n)
    return out * (RE + 0.03 + alt * np.clip(np.minimum(s, 1 - s) / 0.08, 0, 1) ** 0.6)[:, None]


def airliner(name, col, length=1.0):
    """A generic twin-engine airliner, nose +X, belly -Z, a plain red model; returns its root empty."""
    white = e2f.mat_plain("air_body", (0.62, 0.075, 0.030), rough=0.34)
    gray = e2f.mat_plain("air_wing", (0.50, 0.055, 0.024), rough=0.38)
    dark = e2f.mat_plain("air_dark", (0.03, 0.035, 0.045), rough=0.25)
    root = e2f.empty(name, (0, 0, 0), col)
    L = length
    prof = [(-0.5, 0.0), (-0.495, 0.008), (-0.40, 0.030), (-0.26, 0.049), (-0.1, 0.053), (0.34, 0.053), (0.42, 0.046), (0.47, 0.032), (0.495, 0.013), (0.5, 0.0)]
    e2f.lathe(name + "_body", [(x * L, r * L) for x, r in prof], 40, col, (white,), smooth_angle=60).parent = root

    def slab(nm, pts, z, th, mat, rot=None):
        V = [(x * L, y * L, (z(y) + s * th * (0.35 if abs(y) > 0.3 else 1.0)) * L) for s in (-1, 1) for x, y in pts]
        m = len(pts)
        F = [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)]
        me = bpy.data.meshes.new(nm)
        me.from_pydata(V, [], F)
        me.materials.append(mat)
        o = e2f.link(bpy.data.objects.new(nm, me), col)
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width, b.segments, b.limit_method = 0.004 * L, 2, "ANGLE"
        o.parent = root
        if rot:
            o.rotation_euler = rot
        return o
    for s in (1, -1):
        slab(f"{name}_wing{s}", [(0.12, 0.03 * s), (-0.075, 0.03 * s), (-0.085, 0.16 * s), (-0.175, 0.47 * s), (-0.135, 0.475 * s)][::s], lambda y: -0.022 + abs(y) * 0.10, 0.0075, gray)
        slab(f"{name}_tail{s}", [(-0.38, 0.015 * s), (-0.475, 0.015 * s), (-0.505, 0.18 * s), (-0.47, 0.18 * s)][::s], lambda y: 0.018 + abs(y) * 0.08, 0.005, gray)
        e = e2f.lathe(f"{name}_eng{s}", [(-0.055 * L, 0.0), (-0.055 * L, 0.014 * L), (-0.02 * L, 0.024 * L), (0.045 * L, 0.027 * L), (0.055 * L, 0.024 * L), (0.045 * L, 0.0)], 28, col, (white, dark), edge_mats=[1, 0, 0, 0, 1, 1], smooth_angle=50)
        e.location = (0.085 * L, 0.155 * s * L, -0.040 * L)
        e.parent = root
    slab(name + "_fin", [(-0.345, 0.03), (-0.475, 0.03), (-0.515, 0.20), (-0.465, 0.20)], lambda y: 0.0, 0.005, white, rot=(math.pi / 2, 0, 0))
    return root


def _disc(name, col, at, up, radius, mat):
    """A flat round patch lying on the ground at `at`."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(radius * math.cos(k * math.pi / 32), radius * math.sin(k * math.pi / 32), 0) for k in range(64)], [], [tuple(range(64))])
    me.materials.append(mat)
    o = ghost(e2f.link(bpy.data.objects.new(name, me), col))
    o.location, o.rotation_euler = at, up.to_track_quat("Z", "Y").to_euler()
    return o


def _route(S, scene, col, o):
    S["paths"] = {"polar": route_path(POLAR), "south": route_path(SOUTHERN)}
    for key, c, lv in (("polar", (0.10, 0.42, 1.0), 1.2), ("south", (1.0, 0.40, 0.04), 1.2)):
        m = line_material(f"route_{key}", c, level=lv, seeds=0.0, solid=True, even=True)
        S[f"route_{key}"], S[f"route_{key}_mat"] = lines(f"route_{key}", S["paths"][key][None], 0.085, m, col, seed=[0.3]), m
    dm = flat_light("route_dot", (0.95, 0.96, 1.0), 1.1)[0]
    for k, (la, lo) in enumerate((POLAR[0], POLAR[-1])):
        u = latlon(la, lo).normalized()
        _disc(f"route_dot_{k}", col, u * (RE + 0.06), u, 0.13, dm)
    S["plane"] = airliner("airliner", col, 1.5)
    for c in S["plane"].children_recursive:
        c.visible_shadow = False                                   # its shadow on the clouds would read as a second airplane
    S["plane"].rotation_mode = "QUATERNION"
    place_plane(S, "polar", 0.42)


def _plane_pose(path, t):
    x = max(0.0, min(1.0, t)) * (len(path) - 1)
    i = min(len(path) - 2, int(x))
    p = Vector(path[i]).lerp(Vector(path[i + 1]), x - i)
    d = Vector(path[min(len(path) - 1, i + 4)]) - Vector(path[max(0, i - 3)])
    u = p.normalized()
    d = (d - u * d.dot(u)).normalized()
    return p + u * 0.13, Matrix((d, u.cross(d), u)).transposed().to_quaternion()


def place_plane(S, route, t, frame=None):
    """ROUTE: put the airliner at share t (0..1) of route "polar" or "south"."""
    o = S["plane"]
    loc, q = _plane_pose(S["paths"][route], t)
    if S.get("last_q") and S["last_q"].dot(q) < 0:
        q = -q
    S["last_q"] = q
    o.location, o.rotation_quaternion = loc, q
    if frame is not None:
        o.keyframe_insert("location", frame=frame), o.keyframe_insert("rotation_quaternion", frame=frame)


def fly(S, route, first, last, t0=0.0, t1=1.0, step=3):
    """ROUTE: fly the airliner along a route from share t0 to t1 between two frames."""
    n = max(1, (last - first) // step)
    for i in range(n + 1):
        place_plane(S, route, t0 + (t1 - t0) * i / n, first + (last - first) * i / n)


def reroute(S, polar=None, fade=None, south=None):
    """ROUTE: draw the polar arc over frames polar=(a, b), fade it out over fade=(a, b), draw the southern arc over south=(a, b)."""
    n = lambda k, v: S[f"route_{k}_mat"].node_tree.nodes[v].outputs[0]
    if polar:
        _pts(n("polar", "reveal"), [(polar[0], 0.0), (polar[1], 1.0)])
    if fade:
        _pts(n("polar", "fade"), [(fade[0], 1.0), (fade[1], 0.10)])
    if south:
        _pts(n("south", "reveal"), [(south[0], 0.0), (south[1], 1.0)])


# ----------------------------------------------------------------------------- GPS

GPS_AT = (41.6, -93.6)                     # the receiver: farm country
GPS_LAYER = 2.6                            # the disturbed layer's height over the ground (drawn far higher than life)


def navsat(name, col, size=1.0):
    """A generic navigation satellite: foil-wrapped body, antennas facing -Z, two solar wings along +-Y; returns its root."""
    foil, nd, b = e2f.material("nav_foil", Metallic=1.0, Roughness=0.30, **{"Base Color": (0.62, 0.42, 0.17, 1)})
    nd.set(b, "Normal", nd.bump(nd.noise(9.0 / size, 4.0, 0.6, e2f.object_coords(nd)), strength=0.55, distance=0.03 * size))
    white = e2f.mat_plain("nav_white", (0.62, 0.63, 0.64), rough=0.45)
    dark = e2f.mat_plain("nav_dark", (0.05, 0.052, 0.058), rough=0.4)
    cell, nd, b = e2f.material("nav_cells", Metallic=0.35, Roughness=0.16)
    s = _sepxyz(nd, e2f.object_coords(nd))
    gl = lambda ax, k: nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", _add(nd, nd.math("DIVIDE", s[ax], k * size), 50.5)), 0.5)), 0.035)
    nd.set(b, "Base Color", nd.mix(nd.math("MAXIMUM", gl("X", 0.115), gl("Y", 0.17)), (0.010, 0.020, 0.075, 1), (0.30, 0.32, 0.36, 1)))
    root = e2f.empty(name, (0, 0, 0), col)

    wings = e2f.empty(name + "_wings", (0, 0, 0.05 * size), col)   # turn it about its own Y to face the arrays anywhere
    wings.parent, wings.rotation_euler = root, (0, math.radians(58), 0)

    def bx(nm, sz, loc, m, bev=0.012, to=None):
        o = e2f.box(f"{name}_{nm}", tuple(v * size for v in sz), Vector(loc) * size, col, m, bevel=bev * size)
        o.parent = to or root
    bx("body", (0.62, 0.56, 0.80), (0, 0, 0.05), foil)
    bx("deck", (0.70, 0.64, 0.04), (0, 0, -0.38), white)
    for i in range(3):
        for j in range(3):
            c = e2f.lathe(f"{name}_horn{i}{j}", [(0, 0.0), (0, 0.045 * size), (0.17 * size, 0.062 * size), (0.17 * size, 0.0)], 20, col, (dark,))
            c.rotation_euler, c.location, c.parent = (0, math.pi / 2, 0), Vector(((i - 1) * 0.19, (j - 1) * 0.18, -0.40)) * size, root
    bx("top", (0.34, 0.30, 0.10), (0.05, 0, 0.50), dark)
    for s_ in (1, -1):
        bx(f"yoke{s_}", (0.05, 0.30, 0.05), (0, 0.42 * s_, 0.05), dark, 0.004)
        for k in range(3):
            bx(f"panel{s_}{k}", (0.70, 0.66, 0.022), (0, (0.90 + k * 0.69) * s_, 0.0), cell, 0.003, wings)
            bx(f"back{s_}{k}", (0.71, 0.67, 0.012), (0, (0.90 + k * 0.69) * s_, -0.019), dark, 0.002, wings)
    return root


def _gps(S, scene, col, o):
    u, e, n = local_axes(*GPS_AT)
    ground = latlon(*GPS_AT)
    top = ground + u * 7.5 - e * 4.8 + n * 1.2
    S["receiver"], S["sat_at"] = ground, top
    sat = navsat("navsat", col, 1.7)
    sat.location = top
    d = (ground - top).normalized()
    y = e * 0.95 + n * 0.30
    y = (y - d * y.dot(d)).normalized()
    sat.rotation_euler = Matrix((y.cross(-d), y, -d)).transposed().to_euler()
    S["navsat"] = sat
    key = bpy.data.lights.new("navsat_light", "AREA")              # lights the craft only
    key.energy, key.size, key.color = 420.0, 3.0, (1.0, 0.95, 0.87)
    lo = e2f.link(bpy.data.objects.new("navsat_light", key), col)
    lo.location = top - n * 5.5 + e * 4.0 + u * 2.5
    lo.rotation_euler = (lo.location - top).to_track_quat("Z", "Y").to_euler()
    only = bpy.data.collections.new("navsat_only")
    for c in sat.children_recursive:
        only.objects.link(c)
    lo.light_linking.receiver_collection = only
    rng = np.random.default_rng(12)
    A, B, fades, sd = [], [], [], []
    N, K, find = 120, 13, 6                                        # 13 rays; the first 6 still find the receiver
    ln = np.linspace(0, 1, N)
    a, z = top + d * 0.80, ground + u * 0.05
    tl = 1 - GPS_LAYER / ((a - z).dot(u))
    for k in range(K):
        off = (e * rng.normal(0, 1) + n * rng.normal(0, 0.8)) * (0.0 if k == 0 else 0.75)
        A.append(np.array([tuple(a.lerp(z, t) + off * 0.20 * math.sin(math.pi * t)) for t in ln]))
        hit = a.lerp(z, tl) + off * 1.5
        end = z if k < find else (z + (e * rng.normal(0, 1) + n * rng.normal(0, 1)) * 2.0).normalized() * (RE + 0.05)
        pts = []
        for t in ln:
            if t < tl:
                q = a.lerp(hit, t / tl)
            else:
                w = (t - tl) / (1 - tl)
                j = Vector([mnoise.noise(Vector((w * 4.2, k * 3.3, c))) for c in (0.5, 7.5, 13.5)])
                q = hit.lerp(end, w) + (j - u * j.dot(u) * 0.6) * math.sin(math.pi * w) * (1.15 - 0.6 * w) * 1.5
            pts.append(tuple(q))
        B.append(np.array(pts))
        fades.append(np.where((ln < tl) | (k < find), 1.0, np.clip(1 - (ln - tl) / (1 - tl) * 1.15, 0, 1)) * (1.0 if k == 0 else 0.62))
        sd.append(rng.random() * 0.25)
    m = line_material("rays", PALE, PALE_GOLD, level=0.42, beads=2.2, spacing=2.6, speed=3.4, sharp=8.0, bead_color=(0.95, 0.98, 1.0))
    tint = np.broadcast_to(np.clip((ln - tl) / 0.1, 0, 1), (K, N))
    S["rays"], S["rays_mat"] = lines("rays", np.array(A), 0.030, m, col, None, sd, np.array(fades), tint, shapes={"bend": np.array(B)}), m
    # the disturbed layer: three thin skins of glowing knots and folds
    S["layer_mats"] = []
    for q, h in enumerate((-0.28, 0.0, 0.30)):
        mat, nd, em = light_material(f"disturbed_{q}")
        clock, lev = _clock(nd), _value(nd, "level", 1.0)
        co = nd.new("ShaderNodeTexCoord").outputs["Object"]
        w4 = lambda sc, sp, vec, det=4.0: nd.new("ShaderNodeTexNoise", noise_dimensions="4D", inputs={"Scale": sc, "Detail": det, "Roughness": 0.6, "Vector": vec, "W": _add(nd, _mul(nd, clock, sp), q * 9.0)})
        wv = w4(0.45, 0.10, co, 2.0).outputs["Color"]
        p = _vm(nd, "ADD", co, _scale(nd, _vm(nd, "SUBTRACT", wv, (0.5, 0.5, 0.5)), 3.4))
        f = nd.math("SUBTRACT", 1.0, _mul(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", w4(0.75, 0.12, p).outputs[0], 0.5)), 6.0), clamp=True)
        big = _smooth(nd, w4(0.30, 0.06, co, 2.0).outputs[0], 0.36, 0.66)
        face = _facing(nd)
        limb = _mul(nd, nd.math("DIVIDE", 0.20, _add(nd, face, 0.22)), _smooth(nd, face, 0.0, 0.14))
        dist = _vm(nd, "DISTANCE", co, tuple(ground.normalized() * (RE + GPS_LAYER)), out="Value")
        near = nd.math("SUBTRACT", 1.0, _smooth(nd, dist, 3.0, 9.5))
        nd.set(em, "Color", nd.mix(big, (0.42, 0.25, 0.95, 1), (0.95, 0.42, 0.42, 1)))
        nd.set(em, "Strength", _mul(nd, _add(nd, _mul(nd, f, f, 0.55), 0.08), _add(nd, big, 0.15), limb, near, lev, 0.50))
        shell(f"disturbed_{q}", RE + GPS_LAYER + h, mat, col, seg=192)
        S["layer_mats"].append(mat)
    # the receiver: a small ring of light on the ground, widening
    mat, nd, em = light_material("receiver")
    clock, lev = _clock(nd), _value(nd, "level", 1.0)
    r = _vm(nd, "LENGTH", nd.new("ShaderNodeTexCoord").outputs["Object"], out="Value")
    ring = lambda at, w: nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", nd.math("ABSOLUTE", nd.math("SUBTRACT", r, at)), w), clamp=True)
    ph = nd.math("FRACT", _mul(nd, clock, 0.6))
    k = _add(nd, _mul(nd, nd.math("SUBTRACT", 1.0, _smooth(nd, r, 0.05, 0.085)), 1.6), ring(0.20, 0.022), _mul(nd, ring(_add(nd, 0.20, _mul(nd, ph, 0.42)), 0.03), nd.math("SUBTRACT", 1.0, ph), 0.7))
    nd.set(em, "Color", (0.70, 0.90, 1.0, 1)), nd.set(em, "Strength", _mul(nd, k, lev))
    _disc("receiver", col, ground + u * 0.10, u, 0.72, mat)
    S["receiver_mat"] = mat
    gps_disturb(S, 1.0)


def gps_disturb(S, v, frame=None):
    """GPS: 0 = quiet air, a straight sheaf of rays to the receiver; 1 = the glowing layer bends and scatters them."""
    kb = S["rays"].data.shape_keys.key_blocks["bend"]
    kb.value = v
    socks = [m.node_tree.nodes["level"].outputs[0] for m in S["layer_mats"]]
    for s in socks:
        s.default_value = 0.12 + 0.88 * v
    if frame is not None:
        kb.keyframe_insert("value", frame=frame)
        for s in socks:
            s.keyframe_insert("default_value", frame=frame)


# ----------------------------------------------------------------------------- views and build
# state: [(name, target, az, dist, height, lens, fstop)]; az 0 = camera on +X looking at -X, positive swings it toward -Y,
# so the camera hangs over longitude -az


def _gps_views():
    u, e, n = local_axes(*GPS_AT)
    g = latlon(*GPS_AT)
    out = []
    for name, t, c, lens in (("rays", g + u * 3.6 - e * 1.6, g + u * 5.0 - n * 16.0 + e * 1.0, 30), ("layer", g + u * 1.9 - e * 0.4, g + u * 3.6 - n * 8.5 + e * 3.0, 30)):
        d = c - t
        out.append((name, tuple(t), -math.degrees(math.atan2(d.y, d.x)), math.hypot(d.x, d.y), d.z, lens, None))
    return out


VIEWS = {
    "BUBBLE": [("side", mag(-14, 0, -5), 58, 128, 20, 35, None), ("nose", mag(9, 0, -2), 74, 84, 14, 35, None)],
    "FIELD": [("side", mag(9, 0, -3), 58, 88, 14, 35, None), ("wide", mag(10, 0, -4), 40, 108, 24, 35, None)],
    "SOUTH": [("side", mag(8, 0, -3), 58, 84, 12, 35, None), ("pole", (0, 0, 7.0), 74, 44, 20, 32, None)],
    "NORTH": [("side", mag(4, 0, -4), 58, 92, 14, 35, None), ("high", mag(0, 0, -4), 70, 90, 46, 35, None)],
    "RADIO": [("coast", (3.0, -7.4, 5.2), 66, 13.5, -1.0, 28, None), ("globe", (0, 0, -1.0), 62, 36, 8, 35, None)],
    "SWARM": [("globe", (0, 0, -1.0), 80, 43, 12, 35, None), ("limb", (1.5, -7.5, 8.2), 62, 14.0, 3.0, 28, None), ("puffs", (2.0, -8.6, 5.6), 75, 7.5, 1.6, 35, None)],
    "TRACKS": [("globe", (0, 0, -1.0), 84, 43, 14, 35, None), ("close", (1.0, -7.0, 7.0), 70, 17, 4, 32, None)],
    "ROUTE": [("top", (0, 0, 2.6), 158, 9.5, 32.0, 35, None), ("plane", (-0.4, 0.6, 9.4), 158, 6.5, 9.5, 32, None)],
    "GPS": _gps_views(),
}


def view_pose(state, name=None):
    """A view of VIEWS as a seq pose (a dict for seq.shot_cam() or Cam.key()); the state's first view by default."""
    v = next(v for v in VIEWS[state] if name in (None, v[0]))
    return dict(zip(("target", "az", "dist", "height", "lens", "fstop"), v[1:]))


def camera(name, target, az, dist, height, lens=35, fstop=None):
    """An e2f.Rig with this set's clip range; depth of field only when fstop is given."""
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 11)
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    rig.cam.data.dof.use_dof = fstop is not None
    rig.pose(0, target, az, dist, height)
    return rig


def build_magneto(state="FIELD", stars=0.6, globe=True, earth_state=None, count=0, sun=None):
    scene = bpy.context.scene
    col = e2f.collection("magneto_set")
    S = {"state": state, "col": col, "earth": None, "ask_sun": sun}
    S["sun"] = tuple((latlon(8.0, SUN_LON) if state in MAG else latlon(-15.0, -45.0)).normalized())
    _sky(scene, stars)
    if globe:
        S["earth"] = _globe(S, scene, col, earth_state or EARTH_STATE[state])
    o = {"count": count}
    {"BUBBLE": _bubble, "FIELD": _field, "SOUTH": _south, "NORTH": _north, "RADIO": _radio, "SWARM": lambda S, sc, c, o: swarm(S, c, o["count"]),
     "TRACKS": _tracks, "ROUTE": _route, "GPS": _gps}[state](S, scene, col, o)
    scene.cycles.transparent_max_bounces = max(scene.cycles.transparent_max_bounces, 40)      # each line of light is two surfaces
    return S


def add_views(S, scene):
    """One camera per still, one frame each; the animated states show one moment per frame."""
    st = S["state"]
    v = VIEWS[st] + VIEWS[st][-1:]                              # (padded: every row below is read)
    shots = {"BUBBLE": [(v[0], 0.0), (v[0], 0.02), (v[0], 1.0), (v[1], 1.0)], "SOUTH": [(v[0], 0.0), (v[0], 0.5), (v[0], 1.0), (v[1], 1.0)],
             "FIELD": [(v[0], 0.0), (v[1], 1.0)], "NORTH": [(v[0], 0.0), (v[1], 0.0)], "RADIO": [(v[0], 0.0), (v[1], 0.0), (v[0], 1.0)],
             "SWARM": [(v[0], "quiet"), (v[0], "burn"), (v[0], "climbed"), (v[1], "burn"), (v[2], "burn"), (v[1], "lost")],
             "TRACKS": [(v[0], 0.0), (v[0], 0.5), (v[0], 1.0), (v[1], 1.0)], "ROUTE": [(v[0], 0.0), (v[1], 0.0), (v[0], 1.0)],
             "GPS": [(v[0], 0.0), (v[0], 1.0), (v[1], 1.0)]}[st]
    for i, (view, m) in enumerate(shots):
        rig = camera(f"cam_{i}_{view[0]}", *view[1:])
        e2f.cut_to(scene, rig, i)
        if st == "BUBBLE":
            squeeze(S, [(i, m)], [(i, 0.30 * m)])
            cloud_keys(S, x=[(i, {0.0: 90.0, 0.02: 36.0}.get(m, 20.0))], wrap=[(i, m)])
        if st == "SOUTH":
            connect(S, m, i), pour(S, m, i)
            cloud_keys(S, x=[(i, 37.0 - 13.0 * m)], wrap=[(i, 0.45 * m)], level=[(i, 1.0 - 0.35 * m)])
        if st == "FIELD":
            shake(S, [(i, m)])
            S["arrow"].rotation_euler[1] = (0.9, 2.2)[i]
            S["arrow"].keyframe_insert("rotation_euler", index=1, frame=i)
        if st == "RADIO":
            _pts(S["layer_mat"].node_tree.nodes["wash"].outputs[0], [(i, 0.8 * m)])
            _earth_value(S, "wash", [(i, 0.8 * m)])
            _pts(S["radio_mat"].node_tree.nodes["fade"].outputs[0], [(i, 1 - 0.88 * m)])
        if st == "TRACKS":
            tracks_smear(S, [(i, m)])
        if st == "GPS":
            gps_disturb(S, m, i)
        if st == "ROUTE":
            _pts(S["route_polar_mat"].node_tree.nodes["fade"].outputs[0], [(i, 1 - 0.85 * m)])
            _pts(S["route_south_mat"].node_tree.nodes["reveal"].outputs[0], [(i, m)])
            place_plane(S, "south" if m else "polar", 0.42, i)
        if st == "SWARM":
            _pts(S["swarm_group"].nodes["burn"].outputs[0], [(i, {"quiet": 0.0, "burn": 0.20}.get(m, 1.0))])
            for t in (S["swarm_group"], S["tail_mat"].node_tree):
                _pts(t.nodes["lost"].outputs[0], [(i, 0.6 if m == "lost" else 0.0)])
            _pts(S["swarm_group"].nodes["safe"].outputs[0], [(i, 1.0 if m == "lost" else 0.0)])
    return len(shots)


if __name__ == "__main__":
    import time
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "magneto.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "FIELD"
    t0 = time.time()
    scene = e2f.reset(frames=300)
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_magneto(STATE)
    n = add_views(S, scene)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "frames", n, f"built in {time.time() - t0:.0f}s")
