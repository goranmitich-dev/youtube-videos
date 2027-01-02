"""737 MAX remake, set AIRCRAFT: the places the airliner is seen flying, and the empty dawn sea of the last shots.

  bash blender/max737/podset.sh sky.py DAWN_SEA out/max737/r3d/sets/sky/dawn_sea 0,1,2,3,4,5 50 16

  import sky, jet
  S = sky.build_sky("DAWN_SEA", scene)          world, sun, sea or cloud; no aircraft, no cameras; one state to a scene
  J = jet.build_jet("MAX")                      leave it where it is built: the world lies under it
  sky.fly(S, J, f0, f1, climb_deg=0)
  seq.shot_cam(scene, shot, sky.view_pose("DAWN_SEA", "side"), push=0.05, clip=sky.CLIP)
  ALWAYS pass clip=sky.CLIP: the horizon is tens of kilometers away.

World: as jet.py: nose toward +X with its tip at x 0, tail at x -39.5, left wing = +Y, tires at z 0. Rig azimuth 0 = the
camera ahead of the nose, -90 = on the plane's left (nose at the LEFT of the picture), 90 = on its right.

States and views (VIEWS holds the numbers)
  DAWN_SEA   calm sea 300 m below, sun low ahead and to the right of the nose, horizon haze
             side (3, 5)  close_side  nose_left (1, 2)  nose_front (9)  nose_top  title (11: small, low, flying away, sun low right)
  DAWN_LOW   the same dawn with the sea at z = 0 and the camera 3 m above it; nothing else there     empty (148, 149)
  CLOUD      a deck of cloud with a few openings, 450 m and more below, calm daylight
             side (27, 28, 33)  engines (29)  flaps (75)  nose_left (35)  nose_front  nose_top (white on white: use HIGH for 36, 126)
  HIGH       deep-blue sky, a hint of horizon     nose_front (9)  nose_top (36, 126)  side

S keys: "state", "scene", "col", "ground" (the sea or cloud object, None in HIGH), "sun" (lamp object), "waves", "val"
  {node name: [sockets]}, "path" (after fly(): the empty that carries the jet).

Moves
  fly(S, J, f0, f1, speed=None, climb_deg=0, sway=1.0, fans=True)   the world slides back under the jet at `speed` m/s
      (DAWN_SEA 75, CLOUD 110; HIGH has nothing to slide). The jet's root is hung on an empty at its center of gravity,
      which sways by a fraction of a degree and, with climb_deg (8 at most), is tilted nose up while the ground drops
      away. The jet's own root stays free for jet.key_pitch() and the like. J may be None.
      Call it once a scene, with the scene's whole frame range. The motion is linear.
  dawn(S, [(frame, v), ...], linear=False)   DAWN_SEA, DAWN_LOW: the light, 0 (gray-violet, the sun still under the
      horizon) .. 1 (golden, the sun's disk just clear of the water); set_dawn(S, v) without a key. It is the Value node
      "dawn" in the sky's node group, and it also keys the sun lamp. Built at DAWN0[state].
  animate(S, first=0, speed=1.0)   the waves; already running on every frame.
view_pose(state, name=None) -> pose for seq.shot_cam;  camera(name, target, az, dist, height, lens, fstop) -> e2f.Rig.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in ("lib", "newglenn", "titan", "solarstorm", "gpsdown", "max737"):
    _p = os.path.abspath(os.path.join(HERE, "..", _d))
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import pad as P  # noqa: E402
import sea_parts as SP  # noqa: E402
import airfield_parts as A  # noqa: E402
import yard_parts as Y  # noqa: E402

CLIP = (0.05, 150000.0)
ALTITUDE = 300.0                        # DAWN_SEA: the sea is at z = -300
CG = Vector((-18.6, 0.0, 3.3))          # the jet turns and sways about this point
SUN_AZ = -25.0                          # dawn: where the sun comes up, degrees from +X toward +Y
DAWN0 = {"DAWN_SEA": 0.80, "DAWN_LOW": 0.45}
SPEED = {"DAWN_SEA": 75.0, "DAWN_LOW": 0.0, "CLOUD": 110.0, "HIGH": 0.0}

# state: [(name, target, az, dist, height above target, lens, fstop)]
_NOSE = [("nose_left", (-4.2, 0.6, 3.1), -74, 14.5, 0.2, 50, None), ("nose_front", (-2.0, 0.0, 3.0), 0, 17.0, 0.1, 50, None), ("nose_top", (-4.2, 0.0, 3.5), 90, 0.5, 17.0, 50, None)]
VIEWS = {
    "DAWN_SEA": [("side", (-19.7, 0.0, 2.2), -90, 76.0, -3.4, 50, None), ("close_side", (-12.0, 0.0, 3.0), -68, 36.0, -1.2, 40, None)] + _NOSE
    + [("title", (-20.0, 0.0, 40.0), -172, 300.0, -60.0, 35, None)],
    "DAWN_LOW": [("empty", (0.0, 0.0, 4.4), -174, 40.0, -1.4, 35, None)],
    "CLOUD": [("side", (-19.7, 0.0, 2.2), -90, 76.0, 1.5, 50, None), ("engines", (-13.0, 4.0, 2.7), -40, 14.0, 1.3, 35, None), ("flaps", (-20.6, 6.3, 2.7), -158, 11.5, 4.6, 28, None)] + _NOSE,
    "HIGH": [_NOSE[1], _NOSE[2], ("side", (-19.7, 0.0, 2.2), -90, 76.0, -1.0, 50, None)],
}
STATES = list(VIEWS)


def view_pose(state, name=None):
    """A view of the table as a seq.pose() dict; the state's first view by default."""
    v = next(x for x in VIEWS[state] if name in (None, x[0]))
    return dict(zip(("target", "az", "dist", "height", "lens", "fstop"), v[1:]))


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8.0)
    d = rig.cam.data
    d.clip_start, d.clip_end = CLIP
    d.dof.use_dof = fstop is not None
    rig.pose(0, target, az, dist, height)
    return rig


# ----------------------------------------------------------------------------- animation


def _curves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    return [fc for la in ad.action.layers for st in la.strips for bag in [st.channelbag(ad.action_slot)] if bag for fc in bag.fcurves]


def _linear(idb, path="", on=False):
    """Straight-line keys; on=True lets them run on past both ends."""
    for fc in _curves(idb):
        if path in fc.data_path:
            if on:
                fc.extrapolation = "LINEAR"
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
            fc.update()


def fly(S, J, f0, f1, speed=None, climb_deg=0.0, sway=1.0, fans=True):
    """The world slides back under the jet; see the module docstring."""
    fps = bpy.context.scene.render.fps
    speed = SPEED[S["state"]] if speed is None else speed
    climb = math.radians(max(-3.0, min(8.0, climb_deg)))
    run, rise = speed * math.cos(climb) * (f1 - f0) / fps, speed * math.sin(climb) * (f1 - f0) / fps
    g = S["ground"]
    if g and speed:
        for f, k in ((f0, 0.0), (f1, 1.0)):
            e2f.key(g, "location", f, S["home"][2] - rise * k, 2)
            if "drift" in S["val"]:
                for s in S["val"]["drift"]:
                    s.default_value = run * k
                    s.keyframe_insert("default_value", frame=f)
            else:
                e2f.key(g, "location", f, S["home"][0] + run * (0.5 - k), 0)
        _linear(g, "location", True)
        for s in S["val"].get("drift", []):
            _linear(s.id_data, '"drift"', True)
    if not J:
        return None
    path = S.get("path")
    if not path:
        path = S["path"] = e2f.empty("flight_path", CG, S["col"])
        r = J["root"]
        r.parent = path
        r.matrix_parent_inverse.identity()
        r.location = Vector(r.location) - CG
        for fc in _curves(r):                       # keys made before fly() move along
            if fc.data_path == "location":
                for k in fc.keyframe_points:
                    for h in (k.co, k.handle_left, k.handle_right):
                        h[1] -= CG[fc.array_index]
    for f in list(range(f0, f1, 6)) + [f1]:
        s = f / fps
        path.rotation_euler = (math.radians(0.35 * sway) * math.sin(0.80 * s), -climb - math.radians(0.12 * sway) * math.sin(0.62 * s + 1.0), 0)
        path.location.z = CG.z + 0.08 * sway * math.sin(0.95 * s)
        path.keyframe_insert("rotation_euler", frame=f)
        path.keyframe_insert("location", index=2, frame=f)
    if fans and J.get("fans"):
        try:
            import jet
            jet.spin_fans(J, f0, f1)
        except (ImportError, AttributeError):
            for o in J["fans"]:
                e2f.key(o, "rotation_euler", f0, 0.0, 0)
                e2f.key(o, "rotation_euler", f1, 6 * math.pi * (f1 - f0) / fps, 0)
                _linear(o)
    return path


def _sun_at(S, v):
    """The lamp that goes with dawn = v."""
    li, full = S["sun"].data, S["sun_full"]
    k = max(0.0, min(1.0, v))
    li.energy = full * (0.10 + 0.90 * k ** 1.3)
    li.color = (1.0, 0.52 + 0.17 * k, 0.32 + 0.17 * k)


def set_dawn(S, v):
    for s in S["val"]["dawn"]:
        s.default_value = v
    _sun_at(S, v)


def dawn(S, pts, linear=False):
    """Key the light through [(frame, 0..1), ...]."""
    for f, v in pts:
        set_dawn(S, v)
        for s in S["val"]["dawn"]:
            s.keyframe_insert("default_value", frame=f)
        S["sun"].data.keyframe_insert("energy", frame=f)
        S["sun"].data.keyframe_insert("color", frame=f)
    if linear:
        for s in S["val"]["dawn"]:
            _linear(s.id_data, '"dawn"')
        _linear(S["sun"].data)


def animate(S, first=0, speed=1.0, start=20.0):
    """Run the waves: `start` seconds of sea at frame `first`, then `speed` seconds a second, for ever."""
    fps = bpy.context.scene.render.fps
    for f in (first, first + 3000):
        t = start + speed * (f - first) / fps
        for md in S["waves"]:
            md.time = t
            md.keyframe_insert("time", frame=f)
        for s in S["val"].get("clock", []):
            s.default_value = t
            s.keyframe_insert("default_value", frame=f)
    if S["waves"]:
        _linear(S["ground"], "time", True)
    for s in S["val"].get("clock", []):
        _linear(s.id_data, '"clock"', True)


# ----------------------------------------------------------------------------- skies


def _c(*c):
    return (*c, 1.0)


# (sine of the elevation, color): before sunrise, and with the sun just up
EARLY = [(0.0, _c(0.200, 0.170, 0.200)), (0.05, _c(0.170, 0.160, 0.215)), (0.16, _c(0.095, 0.110, 0.190)), (0.42, _c(0.040, 0.060, 0.135)), (1.0, _c(0.016, 0.028, 0.080))]
LATE = [(0.0, _c(0.700, 0.420, 0.330)), (0.035, _c(0.680, 0.440, 0.370)), (0.10, _c(0.430, 0.400, 0.480)), (0.19, _c(0.215, 0.315, 0.530)), (0.40, _c(0.095, 0.200, 0.440)), (1.0, _c(0.040, 0.105, 0.300))]


def _dawn_group(az=SUN_AZ):
    """The dawn sky as a function of direction and of the Value node "dawn". Outputs as sea_parts.air_group()."""
    g, nd, d, out = SP._group("dawn_air")
    m, v = nd.math, SP.value(nd, "dawn", 0.5)
    s = P._sep(nd, d)
    up = m("MAXIMUM", s["Z"], 0.0)
    ca, sa = math.cos(math.radians(az)), math.sin(math.radians(az))
    el = m("SUBTRACT", m("MULTIPLY", v, 0.062), 0.022)                     # the sun's height (sine): -1.3 to +2.3 degrees
    sun = nd.new("ShaderNodeCombineXYZ", inputs={"X": ca, "Y": sa})
    nd.l.new(el, sun.inputs["Z"])
    unit = nd.new("ShaderNodeVectorMath", operation="NORMALIZE")
    nd.l.new(sun.outputs[0], unit.inputs[0])
    near = m("MAXIMUM", SP.dot(nd, d, unit.outputs[0]), 0.0)
    flat = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(s["X"], flat.inputs["X"])
    nd.l.new(s["Y"], flat.inputs["Y"])
    nz = nd.new("ShaderNodeVectorMath", operation="NORMALIZE")
    nd.l.new(flat.outputs[0], nz.inputs[0])
    side = SP.dot(nd, nz.outputs[0], (ca, sa, 0.0))
    near_h = m("MAXIMUM", side, 0.0)
    wide = m("MULTIPLY", m("ADD", side, 1.0), 0.5)
    # warm round the sun's side of the horizon, widest low down; the far side stays cool and rosy
    lowk = m("EXPONENT", m("MULTIPLY", up, -9.0))
    lowt = m("EXPONENT", m("MULTIPLY", up, -24.0))
    grow = m("ADD", 0.35, m("MULTIPLY", v, 0.65))
    warm = SP.vscale(nd, (0.52, 0.205, 0.030), m("MULTIPLY", m("POWER", wide, 2.0), lowk))
    hot = SP.vscale(nd, (0.95, 0.42, 0.105), m("MULTIPLY", m("POWER", near_h, 9.0), lowt))
    glow = SP.vscale(nd, SP.vadd(nd, warm, hot), grow)
    base = nd.mix(v, nd.ramp(up, EARLY), nd.ramp(up, LATE))
    col = SP.vadd(nd, base, glow)
    # high thin cirrus, only streaks
    den = m("ADD", up, 0.10)
    uv = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(m("DIVIDE", s["X"], den), uv.inputs["X"])
    nd.l.new(m("DIVIDE", s["Y"], den), uv.inputs["Y"])
    rot = nd.new("ShaderNodeMapping")
    rot.inputs["Rotation"].default_value = (0, 0, math.radians(24))
    rot.inputs["Scale"].default_value = (0.22, 1.25, 1.0)
    nd.l.new(uv.outputs[0], rot.inputs["Vector"])
    n = nd.noise(0.9, 9.0, 0.62, rot.outputs[0])
    ci = m("MULTIPLY", SP.smooth(nd, n, 0.50, 0.78), SP.smooth(nd, up, 0.03, 0.12))
    ci = m("MULTIPLY", ci, 0.36)
    lit = nd.mix(wide, e2f.rgba(0.52, 0.40, 0.44), e2f.rgba(1.0, 0.66, 0.46))
    col = nd.mix(ci, col, SP.vscale(nd, lit, m("ADD", 0.28, m("MULTIPLY", v, 0.72))))
    # the sun: a soft halo and the disk (not for light bounced off dull surfaces: the lamp does that, without noise)
    lp = nd.new("ShaderNodeLightPath")
    show = m("SUBTRACT", 1.0, lp.outputs["Is Diffuse Ray"])
    halo = m("ADD", m("MULTIPLY", m("POWER", near, 420.0), 0.75), m("MULTIPLY", m("POWER", near, 6000.0), 3.0))
    halo = m("MULTIPLY", halo, m("ADD", 1.0, m("MULTIPLY", lp.outputs["Is Glossy Ray"], 3.0)))      # a stronger path on the water
    disk = m("MULTIPLY", SP.smooth(nd, near, 0.9999870, 0.9999895), 16.0)
    col = SP.vadd(nd, col, SP.vscale(nd, (1.0, 0.62, 0.30), m("MULTIPLY", m("MULTIPLY", m("ADD", halo, disk), show), SP.smooth(nd, v, 0.05, 0.9))))
    plain = SP.vadd(nd, nd.mix(v, EARLY[0][1], LATE[0][1]), SP.vscale(nd, SP.vadd(nd, SP.vscale(nd, (0.52, 0.205, 0.030), m("POWER", wide, 2.0)), SP.vscale(nd, (0.95, 0.42, 0.105), m("POWER", near_h, 9.0))), grow))
    nd.l.new(col, out.inputs["Color"])
    nd.l.new(plain, out.inputs["Plain"])
    return g


def _high_group():
    """A plain deep-blue sky all round: pale at the horizon, and below it the blue haze over a sea far down."""
    g, nd, d, out = SP._group("high_air")
    z = P._sep(nd, d)["Z"]
    t = nd.math("ADD", nd.math("MULTIPLY", z, 0.5), 0.5)
    c = nd.ramp(t, [(0.0, _c(0.030, 0.075, 0.145)), (0.30, _c(0.050, 0.110, 0.200)), (0.45, _c(0.150, 0.250, 0.380)), (0.490, _c(0.360, 0.480, 0.620)), (0.505, _c(0.380, 0.540, 0.740)),
                    (0.54, _c(0.175, 0.350, 0.640)), (0.62, _c(0.075, 0.200, 0.480)), (1.0, _c(0.024, 0.075, 0.235))])
    nd.l.new(c, out.inputs["Color"])
    nd.l.new(c, out.inputs["Plain"])
    return g


def _lamp(S, el, az, energy, color, angle=0.6, glossy=False):
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.color, li.angle = energy, color, math.radians(angle)
    o = e2f.link(bpy.data.objects.new("sun", li), S["col"])
    o.rotation_euler = Vector(SP.sun_vector(el, az)).to_track_quat("Z", "Y").to_euler()
    o.visible_glossy = glossy
    S["sun"], S["sun_full"] = o, energy
    return o


# ----------------------------------------------------------------------------- the sea from 300 m


def _mat_sea_high():
    """A calm sea from a few hundred meters up: long low swell, ripples, and wind lanes where it is smoother. Waves too
    small for the picture turn into roughness with distance. The Value node "drift" slides it past (meters)."""
    mat, nd, b = e2f.material("sea_high", IOR=1.33)
    m = nd.math
    geo = nd.new("ShaderNodeNewGeometry")
    s = P._sep(nd, geo.outputs["Position"])
    co = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(m("ADD", s["X"], SP.value(nd, "drift")), co.inputs["X"])
    nd.l.new(s["Y"], co.inputs["Y"])
    co = co.outputs[0]
    cd = nd.new("ShaderNodeCameraData").outputs["View Distance"]
    t = SP.clock(nd)

    def turned(deg, sx, sy):
        r = nd.new("ShaderNodeMapping")
        r.inputs["Rotation"].default_value = (0, 0, math.radians(deg))
        r.inputs["Scale"].default_value = (sx, sy, 1)
        nd.l.new(co, r.inputs["Vector"])
        return r.outputs[0]

    lanes = nd.noise(1.0, 5.0, 0.60, turned(28, 0.00042, 0.0019))
    calm = SP.smooth(nd, lanes, 0.44, 0.60)                                # 1 = a slick, 0 = ruffled by the wind
    swell = SP.noise4(nd, turned(-22, 0.0055, 0.017), 1.0, m("MULTIPLY", t, 0.06), 2.0, 0.5)
    wave = SP.noise4(nd, turned(12, 0.030, 0.075), 1.0, m("MULTIPLY", t, 0.16), 4.0, 0.62)
    rip = SP.noise4(nd, turned(34, 0.20, 0.38), 1.0, m("MULTIPLY", t, 0.45), 3.0, 0.60)
    ruff = m("SUBTRACT", 1.0, m("MULTIPLY", calm, 0.55))
    h = m("ADD", m("MULTIPLY", swell, 4.5), m("MULTIPLY", m("MULTIPLY", wave, SP.smooth(nd, cd, 9000.0, 1500.0)), m("MULTIPLY", ruff, 2.6)))
    h = m("ADD", h, m("MULTIPLY", m("MULTIPLY", rip, SP.smooth(nd, cd, 2200.0, 350.0)), m("MULTIPLY", ruff, 0.55)))
    nd.set(b, "Normal", nd.bump(h, strength=1.0, distance=1.0))
    far = SP.smooth(nd, cd, 400.0, 7000.0)
    nd.set(b, "Roughness", m("ADD", nd.mixf(far, 0.10, 0.23), m("MULTIPLY", ruff, 0.10)))
    nd.set(b, "Base Color", nd.mix(calm, e2f.rgba(0.006, 0.020, 0.032), e2f.rgba(0.010, 0.030, 0.044)))
    # seen at a grazing angle a real sea is darker than the sky over it: its small slopes show the sky higher up, and itself
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    df, mx = nd.new("ShaderNodeBsdfDiffuse"), nd.new("ShaderNodeMixShader")
    df.inputs["Color"].default_value = e2f.rgba(0.012, 0.090, 0.190)
    nd.set(mx, 0, m("ADD", 0.38, m("MULTIPLY", ruff, 0.34)))
    nd.l.new(b.outputs[0], mx.inputs[1])
    nd.l.new(df.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


def _disk(S, mat, z, radius=120000.0, name="sea"):
    g = P.Geo()
    n, rs = 96, [60.0, 600.0, 3000.0, 12000.0, 40000.0, radius]
    g.v = [(0.0, 0.0, 0.0)] + [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0.0) for r in rs for k in range(n)]
    g.f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    g.f += [(1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n) for i in range(len(rs) - 1) for k in range(n)]
    g.m = [0] * len(g.f)
    o = g.finish(name, S["col"], [mat], recalc=False)
    o.location.z = z
    return o


def _dawn_sea(S, scene, q):
    air = _dawn_group()
    SP.world_from(scene, air)
    # the key light comes from nearer the plane's left than the glow does, so that the side we see is lit
    _lamp(S, 11.0, 42.0, 7.5, (1.0, 0.7, 0.5), 1.5)
    mat = _mat_sea_high()
    S["ground"] = _disk(S, mat, -ALTITUDE)
    SP.add_fade(mat, air, 0.000020)


def _dawn_low(S, scene, q):
    air = _dawn_group()
    SP.world_from(scene, air)
    _lamp(S, 4.0, SUN_AZ, 0.5, (1.0, 0.7, 0.5), 2.0)
    mat = SP.mat_water(deep=(0.006, 0.016, 0.024), crest=(0.016, 0.034, 0.042), crest_at=(0.0, 0.6), ripple=0.30, rough=0.07, far=(120.0, 1600.0), far_rough=0.15)
    lay = [dict(size=170, height=0.30, wind=9.0, chop=0.7, min=3.0, dir=70, align=0.7, seed=5, res=16, fade=(350.0, 1500.0)),
           dict(size=37, height=0.065, wind=3.6, chop=0.8, min=0.10, dir=40, align=0.2, seed=11, res=16, fade=(50.0, 200.0))]
    look = Vector((math.cos(math.radians(-6)), math.sin(math.radians(-6))))
    at = -28.0 * look                                                      # the fine water lies just in front of the camera
    S["ground"], S["waves"] = SP.ocean(S["col"], mat, tuple(at), 0.0, lay, n=int(620 * q), near=0.14 / q, reach=12000.0)
    SP.add_fade(mat, air, 0.00030)


# ----------------------------------------------------------------------------- cloud


def _cloud_mesh(S, mat, base, L, H, depth, seed, rows, spokes, r0=260.0, reach=70000.0, cover=0.50):
    """The tops of a broken deck, as a closed skin round an even mist: cells grow with distance, so heaps stay finely
    drawn out to the horizon. Where the deck breaks, the skin closes to nothing and the sea shows through."""
    lr = np.linspace(math.log(r0), math.log(reach), rows)
    step = lr[1] - lr[0]
    mid = np.linspace(1.0, r0, 64, endpoint=False)                         # an even middle: nobody sees it closer than 500 m
    th = np.linspace(0, 2 * math.pi, spokes, endpoint=False)
    R, T = np.meshgrid(np.concatenate([mid, np.exp(lr)]), th, indexing="ij")
    X, Y_ = R * np.cos(T), R * np.sin(T)
    rows += len(mid)
    px = np.maximum(R * step, 4.5 * (R < r0))
    z = A.cloud_height(X, Y_, L, H, seed, px, 1.6)
    u, w = X / (L * 3.1), Y_ / (L * 2.3)
    gap = 0.5 + 0.30 * A._soft(u * 2.1, w * 2.1, seed + 11) + 0.17 * A._soft(u * 5.3 + 3, w * 5.3, seed + 23) + 0.09 * A._soft(u * 13, w * 13, seed + 31) + 0.55 * (z / H - 0.62)
    k = np.clip((gap - (1 - cover) + 0.14) / 0.34, 0, 1)
    k = k * k * (3 - 2 * k)
    # seen along the deck the gaps close up by themselves; far out it is one sheet
    far = np.clip((R - 9000) / 16000, 0, 1)
    k = k + (1 - k) * far
    top = (z + depth) * np.sqrt(k) - depth - 6.0 * (1 - k)
    rise = 1500.0 * np.minimum(1.0, R / reach) ** 2
    v = np.stack([X, Y_, np.maximum(top, -depth) + rise], 2).reshape(-1, 3)
    low = np.stack([X[::8, ::8], Y_[::8, ::8], np.full_like(X[::8, ::8], -depth - 1.0) + rise[::8, ::8]], 2)
    nr, ns = low.shape[:2]
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(spokes), indexing="ij")
    a, c = (i * spokes + j).ravel(), (i * spokes + (j + 1) % spokes).ravel()
    f = np.stack([a, a + spokes, c + spokes, c], 1)
    N = len(v)
    i, j = np.meshgrid(np.arange(nr - 1), np.arange(ns), indexing="ij")
    a, c = N + (i * ns + j).ravel(), N + (i * ns + (j + 1) % ns).ravel()
    f2 = np.stack([a, c, c + ns, a + ns], 1)
    v = np.concatenate([v, low.reshape(-1, 3)])
    me = Y._raw_mesh("cloud_deck", v, np.concatenate([f, f2]), np.ones((len(v), 3)), [mat])
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = e2f.link(bpy.data.objects.new("cloud_deck", me), S["col"])
    o.location.z = base
    return o


def _cloud(S, scene, q):
    P.sky(scene, 23.0, 68, 0.056)                                          # the sky's own sun: ahead and to the left
    for n in scene.world.node_tree.nodes:                                  # seen from high up: thinner, bluer air
        if n.type == "TEX_SKY":
            n.altitude = 5000.0
            n.aerosol_density = 0.7
    scene.cycles.volume_bounces = 2
    mat = A.mat_cloud_volume("deck_mist", density=0.040, glow=0.07)
    S["ground"] = _cloud_mesh(S, mat, -900.0, 1150.0, 430.0, 190.0, 2.0, int(1000 * q), int(1448 * q) // 8 * 8)
    sea, nd, out = SP._bare("sea_far_below")
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(0.100, 0.200, 0.335), "Strength": 0.75})
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    sea.cycles.emission_sampling = "NONE"
    _disk(S, sea, -2600.0, name="sea_far_below")
    A.haze_ring(S["col"], "haze_near", 11000.0, 0.0, (0.60, 0.70, 0.84), 0.80, 0.16, up=0.02, down=0.07)
    A.haze_ring(S["col"], "haze_far", 26000.0, 0.0, (0.66, 0.74, 0.85), 0.85, 0.60, up=0.03, down=0.045)


def _high(S, scene, q):
    SP.world_from(scene, _high_group())
    _lamp(S, 34.0, 28.0, 4.8, (1.0, 0.93, 0.84), 0.6)


# ----------------------------------------------------------------------------- build


def build_sky(state="DAWN_SEA", scene=None, quality=1.0):
    """Build one state into the scene (see the module docstring). quality scales the meshes' fineness."""
    if state not in VIEWS:
        raise ValueError(f"no such sky state: {state}")
    scene = scene or bpy.context.scene
    SP.CLOCKS.clear()
    S = {"state": state, "scene": scene, "col": e2f.collection("sky_set"), "ground": None, "sun": None, "waves": [], "val": {}, "path": None}
    c = scene.cycles
    c.transparent_max_bounces = max(c.transparent_max_bounces, 24)
    c.sample_clamp_indirect = 4.0
    {"DAWN_SEA": _dawn_sea, "DAWN_LOW": _dawn_low, "CLOUD": _cloud, "HIGH": _high}[state](S, scene, quality)
    S["home"] = tuple(S["ground"].location) if S["ground"] else (0, 0, 0)
    trees = [g for g in bpy.data.node_groups if g.name.startswith("dawn_air")] + [m.node_tree for m in bpy.data.materials if m.name.startswith(("sea_high", "water")) and m.node_tree]
    for t in trees:
        for name in ("dawn", "drift", "clock"):
            if name in t.nodes:
                S["val"].setdefault(name, []).append(t.nodes[name].outputs[0])
    if "dawn" in S["val"]:
        set_dawn(S, DAWN0[state])
    animate(S)
    bpy.context.view_layer.update()
    return S


if __name__ == "__main__":
    import time
    t0 = time.time()
    av = sys.argv[sys.argv.index("--") + 1:]
    STATE = av[av.index("--state") + 1] if "--state" in av else "DAWN_SEA"
    BASE = STATE.split("+")[0]                      # CLOUD+motion etc.: 24 frames of the first view, flying
    views = VIEWS[BASE]
    sc = e2f.reset(frames=max(24, len(views)))
    e2f.cycles(sc, samples=48, threshold=0.03)
    S = build_sky(BASE, sc)
    print("sky built in %.1f s" % (time.time() - t0))
    J = None
    if BASE != "DAWN_LOW" and "--nojet" not in av:
        try:
            import jet
            J = jet.build_jet("MAX")
        except Exception as e:                      # jet.py is being worked on: GPS Down's airliner stands in
            print("STAND-IN JET", repr(e))
            for o in [o for o in bpy.data.objects if o.name.startswith("jet")]:
                bpy.data.objects.remove(o)
            J = A.airliner(S["col"], at=(-19.5, 0, 3.3))
    if "+" in STATE:
        fly(S, J, 0, 23, climb_deg=8 if BASE == "DAWN_SEA" else 0)
        e2f.cut_to(sc, camera("cam", *views[0][1:]), 0)
    else:
        for i, (name, *v) in enumerate(views):
            e2f.cut_to(sc, camera(f"cam_{name}", *v), i)
        if J:
            fly(S, J, 0, 0, speed=0)
        if BASE == "DAWN_LOW":                      # the one view at four strengths of the light
            dawn(S, [(0, 0.0), (1, 0.35), (2, 0.7), (3, 1.0)], linear=True)
    if BASE == "CLOUD" and "+" not in STATE and J and J.get("flaps"):    # the flaps view shows them out
        try:
            for f, v in ((1, 0.0), (2, 1.0), (3, 0.0)):
                jet.key_flaps(J, f, v)
        except Exception as e:
            print("NO FLAPS", repr(e))
    if BASE == "DAWN_SEA" and "+" not in STATE and J:    # the side view climbs, as in shot 3
        for f, a in ((0, -8.0), (1, 0.0)):
            e2f.key(S["path"], "rotation_euler", f, math.radians(a), 1)
        _linear(S["path"])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(av[0]), compress=True)
    print("SAVED", av[0], STATE, [v[0] for v in views], "build %.0f s" % (time.time() - t0), "faces", sum(len(m.polygons) for m in bpy.data.meshes), "values", sorted(S["val"]))
