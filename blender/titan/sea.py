"""Titan (video 15, photoreal remake), set SEA: open water above and below the surface, the support ship, the launch
platform, the sub, and the winter parking lot. Sizes in meters. Everything is generic: no names, no flags, no people.

Stills for the set sheet:
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/titan/sea.py -- out/titan/r3d/sets/sea_blue.blend --state BLUE
  "$B" -b -t 5 out/titan/r3d/sets/sea_blue.blend -P blender/render.py -- --out out/titan/r3d/sets/sea_blue --frames 0,1 --scale 50 --samples 32

In a chapter (seq.start() has already made the scene):
    import sea
    S = sea.build_sea("TOW")
    cam = seq.shot_cam(scene, shot, sea.view_pose("TOW", "low"), push=0.06, clip=sea.CLIP)

build_sea(state="BLUE", beams=True, sub=True, snow=0.0, flakes=1.0, dome_t=0.45, sink=None, quality=1.0) -> S
    Adds one state to the current scene, in a new collection "sea_set", and sets the world, bounces and, for DEEP_UP,
    a light bloom. One state to a scene.
    beams   DEEP_UP, BLUE: the soft cones of light in front of the sub's lamps
    sub     the sub (DEEP_UP, BLUE and LOT always have it). RAMP leaves it off unless sub="yes": the sub model has its
            dome on, so do not show it with the loose dome
    snow, flakes  LOT: snow lying, snow falling, both 0..1 (snow_keys() animates them)
    dome_t  RAMP: where the loose dome lies on the ramp (place_dome())
    sink    TROPIC: how many meters the platform sits below its normal float line (default 0.62: being lowered)
    quality scales the sea grid's fineness (0.7 = about half the points)
    S keys: "state", "col", "sea" (the water object, None in DEEP_UP, BLUE, LOT), "waves" (its Ocean modifiers), "clocks",
    "focus" (where the grid is finest: aim it at the camera's foreground), "sub" (sub.build_sub()'s dict), "platform"
    {"root", "seat", ...}, "ship" {"root", ...}, "dome" (RAMP), "bow" and "floor" (DEEP_UP, DESCENT), "water" (the murk's
    node group), "air" (the sky's node group), "motes_group", "beam_mat" (Value node "beam"), "depth" (DESCENT, a
    socket), "tow_line", "tow_ends", "bridle" (TOW), "cars", "snow", "flake_amount" (LOT, sockets), and "fade".
    S["fade"](material) gives a material added later the same distance fade as the set. Do not fade label materials.

States and where things are (sea level is z = 0, except where noted)
    DEEP_UP      sub at the origin, nose +X and 32 degrees up; sea floor z = -25; the old liner's bow, half size, stem at (8, 42).
                 To climb, key S["sub"]["root"].location along (0.85, 0, 0.53) and let the camera follow
    BLUE         sub at the origin, level, nose +X
    DESCENT      surface z = 0, floor z = FLOOR_Z (-60), stem of the bow at (0, 0); the camera falls at x 17, y -30
    TROPIC       platform at the origin, sub on it
    SHIP_GRAY    ship at the origin, bow +X; platform at (-47.2, 0) against the stern ramp, sub on it
    RAMP         the same ship; empty platform at (-46.6, 0); the loose dome on the ramp
    TOW          platform and sub at the origin, ship at (96, 0): 50 m of water between raft and stern;
                 churned water behind the ship
    MORNING      ship at the origin, 620 m from the camera, raft astern of it
    DUSK, NIGHT_WATER   nothing but water; the horizon runs across the picture
    LOT          ground z = 0; sub at (0.5, 0, 2.04) on its steel frame; cars along y = 12.8, containers at (13, 8) and
                 (14, 12), houses on the hill beyond y = 44
    Ship: 82 m long (x -41..41), 14.4 wide, aft deck at z 4.17, bridge roof 18.8, mast top 30. Ramp: sea_parts.RAMP_TOP
    (-29.0, 4.15) to RAMP_FOOT (-41.0, -0.55) in (x, z), 7 m wide. Platform: 10.4 x 6.2, deck 0.86 above its root,
    S["platform"]["seat"] marks the sub's root. The sub (when there is a platform) is a child of the platform's root.

Things a chapter animates
    animate(S, first=0, speed=1.0, start=20.0, fps=30)     waves, ripples, shafts and clouds. Already running for every frame of
                                             any scene, in real time: call it only to change speed or start
    float_on_sea(S, obj, first, last, length=9, width=5, step=4, ride=0.8, tilt=0.7)      an object rides the real waves
                                             (S["platform"]["root"]; the ship: 70, 12, 8, 0.3, 0.3). Not done by build_sea()
    tow_speed(S, first, last, speed=2.2)     TOW: the sea streams past ship and raft. Call it BEFORE float_on_sea()
    clearance(S, cam, first, last)           how near a low camera comes to the water (keep it above 0.4)
    water_height(S, frame, [(x, y)])         the sea's height at points
    descend(S, first, last, z0=-1.4, z1=-52.5)     DESCENT: camera and depth look for the whole fall; returns an e2f.Rig, then
                                             e2f.cut_to(scene, rig, first)
    key_depth(S, cam_object, first, last)    DESCENT: only the look, for a camera of your own (call it after its keys)
    set_depth(S, d, frame=None)              the look at d = 0 (surface) .. 1 (floor)
    depth_at(z), z_at(meters)                DESCENT: set height to real depth and back, for depth marks
    place_dome(S, t, y=0, spin=0, frame=None)     RAMP: key the dome along the ramp, t 0 (deck) .. RAMP_STOP 0.80
    snow_keys(S, settle=[(f, v)], fall=[(f, v)])     LOT. The flakes drift by the scene's own time, as do the particles under water
    The tow line stays tied to raft and ship while they move.

camera(name, target, az, dist, height, lens=35, fstop=None) -> e2f.Rig; VIEWS[state] = [(name, target, az, dist, height, lens, fstop)];
view_pose(state, view_name) -> the same as a seq pose. Cameras need clip=sea.CLIP (the horizon is kilometers away).

How it is cheap: no volumes. Under water and in haze every material fades by distance into the same function of
direction that draws the background (sea_parts.water_group / air_group), and the light shafts are part of that function.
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
import pad_fx as FX  # noqa: E402
import sea_parts as SP  # noqa: E402
import sub as SUB  # noqa: E402

FLOOR_Z = -60.0            # DESCENT: the sea floor (the surface is z = 0)
FULL_DEPTH = 3840.0        # what those 60 m stand for

# ----------------------------------------------------------------------------- views
# state: [(name, target, az, dist, height, lens, fstop)]; az 0 = camera on +X looking at -X, positive swings it toward -Y
VIEWS = {
    "DEEP_UP": [("climb", (0.3, 0.0, -2.6), 66, 13.0, 0.7, 20, None), ("under", (0.2, 0.0, 0.4), 24, 6.6, -6.4, 24, None)],
    "BLUE": [("side", (-1.0, 0.0, 0.0), 82, 12.5, 0.4, 35, None), ("close", (-0.6, 0.0, 0.0), 62, 9.0, -0.7, 35, None)],
    "DESCENT": [("sunlit", (0, 0, 0), 0, 1, 0, 24, None), ("blue", (0, 0, 0), 0, 1, 0, 24, None), ("dark", (0, 0, 0), 0, 1, 0, 24, None), ("floor", (0, 0, 0), 0, 1, 0, 24, None)],
    "TROPIC": [("lower", (0.2, 0.0, 1.3), 52, 15.0, 2.0, 35, None), ("high", (0.0, 0.0, 0.8), 118, 17.0, 6.5, 35, None)],
    "SHIP_GRAY": [("quarter", (-14, 0, 8.0), 146, 92, 8.0, 35, None), ("side", (-6, 0, 9.0), 92, 118, -5.5, 35, None)],
    "RAMP": [("ramp", (-37.6, 0.2, 1.9), 172, 19.0, 7.0, 32, None), ("dome", (-35.6, 0.0, 1.9), 164, 11.5, 4.6, 35, None)],
    "TOW": [("low", (15.0, 0.6, 3.4), 157, 38, -0.3, 28, None), ("side", (44.0, 0.0, 5.0), 118, 98, 1.5, 28, None)],
    "MORNING": [("far", (0, 0, 9.0), 100, 620, -5.5, 50, None)],
    "DUSK": [("horizon", (0, 0, 6.0), 90, 60, -3.0, 35, None)],
    "NIGHT_WATER": [("water", (0, 0, 2.0), 90, 40, 2.4, 35, None)],
    "LOT": [("wide", (0.5, 0.5, 2.4), 62, 19.0, 0.3, 28, None), ("near", (0.9, 0.0, 1.9), 28, 9.8, 0.5, 32, 2.8)],
}
STATES = list(VIEWS)
CLIP = (0.05, 20000.0)


def view_pose(state, name=None):
    """A view of VIEWS as a seq pose (a dict for seq.shot_cam() or Cam.key()); the state's first view by default."""
    v = next(v for v in VIEWS[state] if name in (None, v[0]))
    return dict(zip(("target", "az", "dist", "height", "lens", "fstop"), v[1:]))


def camera(name, target, az, dist, height, lens=35, fstop=None):
    """An e2f.Rig with this set's clip range (0.05 m to 20 km); depth of field only when fstop is given."""
    rig = P.camera(name, target, az, dist, height, lens, fstop)
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    return rig


# ----------------------------------------------------------------------------- time


def _curves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            if bag:
                out += list(bag.fcurves)
    return out


def _steady(idblock, path):
    """Straight-line keys that go on for ever on both sides."""
    for fc in _curves(idblock):
        if path in fc.data_path:
            fc.extrapolation = "LINEAR"
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
            fc.update()


def animate(S, first=0, speed=1.0, start=20.0, fps=30.0):
    """Run the waves, ripples, light shafts and clouds: `start` seconds at frame `first`, then `speed` seconds of sea
    for each second of video, for ever (two keys, extended in a straight line). build_sea() has already called this
    with the defaults, so a chapter calls it only for another speed or start. Call it before float_on_sea()."""
    last = first + 3000
    for md in S["waves"]:
        for f in (first, last):
            md.time = start + speed * (f - first) / fps
            md.keyframe_insert("time", frame=f)
    if S["sea"]:
        _steady(S["sea"], "time")
    for tree, sock in S["clocks"]:
        for f in (first, last):
            sock.default_value = start + speed * (f - first) / fps
            sock.keyframe_insert("default_value", frame=f)
        _steady(tree, '"clock"')


def water_height(S, frame, points, radius=0.7):
    """The sea's height at each world (x, y) in points on `frame` (the mean of the surface within `radius`)."""
    scene = bpy.context.scene
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = S["sea"].evaluated_get(dg)
    me = ev.data
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    off = S["sea"].matrix_world.translation
    out = []
    for x, y in points:
        dx, dy = co[:, 0] + off.x - x, co[:, 1] + off.y - y
        d2 = dx * dx + dy * dy
        r = radius
        near = d2 < r * r
        while near.sum() < 4:
            r *= 1.6
            near = d2 < r * r
        out.append(float(co[near, 2].mean() + off.z))
    return out


def float_on_sea(S, obj, first, last, length=9.0, width=5.0, step=4, ride=0.8, tilt=0.7):
    """Key obj (S["platform"]["root"] or S["ship"]["root"]) to ride the real waves on frames first..last: height,
    pitch and roll from the water under a length x width footprint, sampled every `step` frames (about half a second
    of build time a sample). ride and tilt scale the motion (a ship: ride=0.25, tilt=0.25, length=70, width=12)."""
    z0 = obj.get("rest_z", obj.location.z)
    obj["rest_z"] = z0
    frames = list(range(first, last + 1, step))
    if frames[-1] != last:
        frames.append(last)
    for f in frames:
        bpy.context.scene.frame_set(f)
        m = obj.matrix_world.copy()
        yaw = m.to_euler().z
        c, s = math.cos(yaw), math.sin(yaw)
        x, y = m.translation.x, m.translation.y
        at = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
        a, b = length / 2, width / 2
        r = max(0.8, width * 0.25)
        n, e, w, q, mid = water_height(S, f, [at(a * 0.8, 0), at(-a * 0.8, 0), at(0, b * 0.8), at(0, -b * 0.8), at(0, 0)], r)
        e2f.key(obj, "location", f, z0 + ride * (n + e + w + q + mid) / 5, 2)
        e2f.key(obj, "rotation_euler", f, -tilt * math.atan2(n - e, 1.6 * a), 1)
        e2f.key(obj, "rotation_euler", f, tilt * math.atan2(w - q, 1.6 * b), 0)


def clearance(S, cam, first, last, step=5):
    """The least height (m) of a camera object above the sea on frames first..last (negative = it goes under). Check it
    for every low camera: the swell of TOW rises about 1.5 m over the mean level."""
    low = 1e9
    for f in range(first, last + 1, step):
        bpy.context.scene.frame_set(f)
        p = cam.matrix_world.translation.copy()
        low = min(low, p.z - water_height(S, f, [(p.x, p.y)], 1.0)[0])
    return low


def tow_speed(S, first, last, speed=2.2, fps=30.0):
    """TOW: the ship and the raft stay where they are and the sea runs past them toward -X at `speed` m/s."""
    for f in (first, last):
        e2f.key(S["sea"], "location", f, S["focus"][0] - speed * (f - (first + last) / 2) / fps, 0)
    _steady(S["sea"], "location")


# ----------------------------------------------------------------------------- the descent


def depth_at(z):
    """DESCENT: the depth in meters (0..3840) that a height in the set stands for."""
    return FULL_DEPTH * max(0.0, min(1.0, z / FLOOR_Z)) ** 1.35


def z_at(meters):
    """DESCENT: the height in the set where a given real depth sits (for a depth mark)."""
    return FLOOR_Z * (max(0.0, min(FULL_DEPTH, meters)) / FULL_DEPTH) ** (1 / 1.35)


def key_depth(S, cam, first, last, step=1):
    """DESCENT: key the water's color and light to the height of `cam` (a camera object, or a seq.Cam's rig.cam) on
    frames first..last. Call it after the camera's own keys are in."""
    scene = bpy.context.scene
    keep = scene.frame_current
    for f in range(first, last + 1, step):
        scene.frame_set(f)
        set_depth(S, cam.matrix_world.translation.z / FLOOR_Z, f)
    scene.frame_set(keep)


def set_depth(S, d, frame=None):
    """DESCENT: the look at depth d (0 = just under the surface, 1 = the sea floor); keyed when a frame is given."""
    d = max(0.0, min(1.0, d))
    sock = S["depth"]
    sock.default_value = d
    lights = S["descent_lights"]
    k = max(0.0, 1 - d / 0.42) ** 2
    for li, full in lights["day"]:
        li.energy = full * k
    b = max(0.0, (d - 0.72) / 0.28) ** 1.5
    for li, full in lights["floor"]:
        li.energy = full * b
    if frame is not None:
        sock.keyframe_insert("default_value", frame=frame)
        for li, _ in lights["day"] + lights["floor"]:
            li.keyframe_insert("energy", frame=frame)


def descend(S, first, last, z0=-1.4, z1=-52.5, y=-30.0, x=17.0, lens=24, name="cam_descent"):
    """DESCENT: a ready-made camera for the whole fall: from just under the surface, looking up a little at the rippling
    light, straight down to the sea floor, ending on the bow. Returns the Rig (cut to it yourself)."""
    rig = camera(name, (0, 0, 0), 0, 1, 0, lens)
    n = 24
    for i in range(n + 1):
        t = i / n
        f = first + (last - first) * t
        e = t * t * (3 - 2 * t) * 0.65 + t * 0.35
        _descent_pose(rig, f, z0 + (z1 - z0) * e, x, y)
    key_depth(S, rig.cam, first, last)
    return rig


def _descent_pose(rig, frame, z, x=17.0, y=-30.0):
    """The camera at height z in the shaft, facing the bow; it looks up near the surface and level at the bottom."""
    d = z / FLOOR_Z
    pitch = 20.0 * max(0.0, 1 - d / 0.30) ** 1.5 - 7.0 * max(0.0, (d - 0.55) / 0.45)
    aim = Vector((-11.0, 0.0, 0.0))
    dx, dy = x - aim.x, y - aim.y
    dist = math.hypot(dx, dy)
    az = math.degrees(math.atan2(-dy, dx))
    drop = dist * math.tan(math.radians(pitch))
    rig.pose(frame, (aim.x, aim.y, z + drop), az, dist, -drop)


# ----------------------------------------------------------------------------- small scene pieces


def sun(col, elevation, azimuth, energy, color=(1, 1, 1), angle=0.6, name="sun", glossy=False):
    li = bpy.data.lights.new(name, "SUN")
    li.energy, li.color, li.angle = energy, color, math.radians(angle)
    o = bpy.data.objects.new(name, li)
    o.rotation_euler = Vector(SP.sun_vector(elevation, azimuth)).to_track_quat("Z", "Y").to_euler()
    o.visible_glossy = glossy                   # a wide soft sun would be a white slab on the water
    return e2f.link(o, col)


def caustic_spot(col, loc, aim, power, angle, color, scale=9.0, contrast=2.4, name="ripple_light"):
    """Light from the surface, broken up by its waves: a spot with a moving web of bright lines in it."""
    o = P.spot(name, loc, aim, power, angle, 0.9, color, col, radius=0.05)
    li = o.data
    li.use_nodes = True
    nd = e2f.Nodes(li.node_tree)
    em = next(n for n in nd.n if n.type == "EMISSION")
    tc = nd.new("ShaderNodeTexCoord")
    s = P._sep(nd, tc.outputs["Normal"])
    uv = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("DIVIDE", s["X"], s["Z"]), uv.inputs["X"])
    nd.l.new(nd.math("DIVIDE", s["Y"], s["Z"]), uv.inputs["Y"])
    t = SP.clock(nd)
    a = SP.noise4(nd, uv.outputs[0], scale, nd.math("MULTIPLY", t, 0.35), 1.5, 0.5)
    b = SP.noise4(nd, uv.outputs[0], scale * 1.7, nd.math("ADD", nd.math("MULTIPLY", t, 0.45), 7.0), 1.0, 0.5)
    web = lambda n: nd.math("POWER", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", n, 0.5)), 5.0), clamp=True), 2.5)
    k = nd.math("ADD", 0.35, nd.math("MULTIPLY", nd.math("ADD", web(a), nd.math("MULTIPLY", web(b), 0.6)), contrast))
    nd.set(em, "Strength", k)
    return o


def lamp_beams(col, S, length=9.0, strength=0.5, spread=0.16):
    """Soft cones of light in front of the sub's top lamps (see-through surfaces, not a volume). They follow the sub;
    the Value node "beam" in the returned material sets their strength."""
    mat, nd, em = SP.glow_mat("lamp_beam", (0.30, 0.70, 1.0), 1.0)
    co = P._sep(nd, e2f.object_coords(nd))
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    core = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), 2.2)
    along = nd.math("DIVIDE", co["X"], length)
    fall = nd.math("DIVIDE", nd.math("POWER", nd.math("SUBTRACT", 1.0, along, clamp=True), 1.6), nd.math("ADD", 0.12, nd.math("MULTIPLY", along, 3.0)))
    beam = SP.value(nd, "beam", strength)
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", core, fall), beam), 0.10))
    out = []
    for i, y in enumerate((-0.45, -0.15, 0.15, 0.45)):
        g = P.Geo()
        g.tube((0.0, 0.0, 0.0), (length, 0.0, 0.0), 0.052, 0, 48, r2=0.052 + spread * length, caps=False)
        o = g.finish(f"beam_{i}", col, [mat], smooth=True, angle=180)
        o.parent = S["root"]
        o.location = (1.145, y, 1.10)
        o.rotation_euler = (0, math.radians(5), 0)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        out.append(o)
    return out, mat


def _finish(S, group, density, limit=1.0, start=0.0, only=None):
    """Fade every material of the scene into `group`; S["fade"](mat) does the same for a material a chapter adds."""
    S["fade"] = lambda mat, k=1.0: SP.add_fade(mat, group, density * k, limit, start, thick=mat.name in ("silt", "old_iron"))
    for mat in list(bpy.data.materials):
        if mat.users and mat.node_tree and mat.name not in ("surface_below",):
            S["fade"](mat, (only or {}).get(mat.name, 1.0))


# ----------------------------------------------------------------------------- the skies

GRAY_SKY = dict(stops=[(0.0, (0.40, 0.44, 0.48, 1)), (0.10, (0.44, 0.48, 0.52, 1)), (0.35, (0.36, 0.40, 0.45, 1)), (1.0, (0.28, 0.32, 0.37, 1))], sun=(32, 40),
                glow=(0.10, 0.10, 0.095), glow_pow=2.0, cloud=0.85, cover=0.56, lit=(0.62, 0.65, 0.68), dark=(0.20, 0.225, 0.255), soft=0.22, cloud_scale=0.85, stretch=(1.0, 1.5))
SNOW_SKY = dict(stops=[(0.0, (0.46, 0.48, 0.51, 1)), (0.3, (0.42, 0.45, 0.49, 1)), (1.0, (0.36, 0.39, 0.43, 1))], sun=(35, -60), glow=(0.05, 0.05, 0.05), glow_pow=2.0,
                cloud=0.6, cover=0.55, lit=(0.52, 0.54, 0.57), dark=(0.33, 0.355, 0.39), soft=0.28, cloud_scale=0.6)
TROPIC_SKY = dict(stops=[(0.0, (0.52, 0.66, 0.76, 1)), (0.06, (0.40, 0.58, 0.76, 1)), (0.25, (0.17, 0.35, 0.63, 1)), (1.0, (0.055, 0.15, 0.40, 1))], sun=(48, -35),
                  glow=(0.12, 0.11, 0.08), glow_pow=4.0, halo=(1.2, 1.1, 0.9), halo_pow=60.0, cloud=0.95, cover=0.40, lit=(1.05, 1.03, 1.0), dark=(0.42, 0.50, 0.60), soft=0.07, cloud_scale=1.5)
MORNING_SKY = dict(stops=[(0.0, (0.46, 0.40, 0.38, 1)), (0.07, (0.40, 0.385, 0.40, 1)), (0.25, (0.24, 0.28, 0.35, 1)), (1.0, (0.12, 0.16, 0.24, 1))], sun=(1.5, 75),
                   glow=(0.30, 0.17, 0.09), glow_pow=9.0, cloud=0.8, cover=0.52, lit=(0.50, 0.42, 0.39), dark=(0.20, 0.215, 0.26), soft=0.16, cloud_scale=0.8, stretch=(0.6, 1.8))
DUSK_SKY = dict(stops=[(0.0, (0.42, 0.21, 0.13, 1)), (0.05, (0.36, 0.20, 0.155, 1)), (0.14, (0.18, 0.145, 0.175, 1)), (0.35, (0.070, 0.080, 0.135, 1)), (1.0, (0.020, 0.028, 0.065, 1))],
                sun=(-1.0, 86), glow=(0.42, 0.17, 0.045), glow_pow=16.0, cloud=0.75, cover=0.46, lit=(0.36, 0.17, 0.13), dark=(0.060, 0.058, 0.090), soft=0.14, cloud_scale=0.7, stretch=(0.5, 2.2))
NIGHT_SKY = dict(stops=[(0.0, (0.016, 0.024, 0.038, 1)), (0.12, (0.009, 0.014, 0.025, 1)), (1.0, (0.003, 0.005, 0.011, 1))], sun=(20, 90), glow=(0.012, 0.016, 0.022), glow_pow=6.0)

# (depth, level, up, down, light patch)
C = lambda r, g, b: (r, g, b, 1)
BLUE_WATER = [(0.0, C(0.010, 0.080, 0.150), C(0.060, 0.260, 0.370), C(0.0015, 0.014, 0.042), C(0.10, 0.30, 0.36))]
DEEP_WATER = [(0.0, C(0.0050, 0.0270, 0.0480), C(0.0070, 0.0420, 0.0720), C(0.0016, 0.0085, 0.0160), C(0.13, 0.42, 0.52))]
DESCENT_WATER = [
    (0.00, C(0.040, 0.250, 0.330), C(0.150, 0.520, 0.600), C(0.006, 0.070, 0.150), C(0.30, 0.55, 0.55)),
    (0.13, C(0.012, 0.120, 0.230), C(0.050, 0.290, 0.420), C(0.002, 0.026, 0.080), C(0.14, 0.36, 0.42)),
    (0.32, C(0.0035, 0.040, 0.105), C(0.010, 0.090, 0.190), C(0.0010, 0.0085, 0.032), C(0.03, 0.11, 0.17)),
    (0.55, C(0.0012, 0.0085, 0.026), C(0.0020, 0.0170, 0.048), C(0.0005, 0.0025, 0.009), C(0.004, 0.016, 0.03)),
    (0.78, C(0.0007, 0.0030, 0.0080), C(0.0007, 0.0036, 0.011), C(0.0004, 0.0015, 0.0045), C(0, 0, 0)),
    (1.00, C(0.0170, 0.0880, 0.1150), C(0.0010, 0.0100, 0.0200), C(0.0060, 0.0330, 0.0450), C(0, 0, 0)),
]

CHOP = [dict(size=190, height=2.1, wind=13.0, chop=1.1, min=2.2, dir=25, align=0.6, seed=3, res=18, fade=(350.0, 1500.0)),
        dict(size=43, height=1.0, wind=7.0, chop=1.25, min=0.10, dir=5, align=0.35, seed=8, res=17, fade=(50.0, 200.0))]
GRAY = [dict(size=230, height=1.15, wind=12.0, chop=1.0, min=2.5, dir=30, align=0.6, seed=3, res=18, fade=(350.0, 1500.0)),
        dict(size=47, height=0.48, wind=6.0, chop=1.0, min=0.12, dir=10, align=0.3, seed=8, res=17, fade=(60.0, 240.0))]
CALM = [dict(size=170, height=0.34, wind=9.0, chop=0.7, min=3.0, dir=70, align=0.7, seed=5, res=16, fade=(350.0, 1500.0)),
        dict(size=37, height=0.075, wind=3.6, chop=0.8, min=0.10, dir=40, align=0.2, seed=11, res=16, fade=(50.0, 200.0))]


# ----------------------------------------------------------------------------- the states


def build_sea(state="BLUE", beams=True, sub=True, snow=0.0, flakes=1.0, dome_t=0.45, sink=None, quality=1.0):
    """Build one state into the current scene (see the module docstring for the arguments and what comes back)."""
    if state not in VIEWS:
        raise SystemExit(f"no such SEA state: {state}")
    scene = bpy.context.scene
    SP.CLOCKS.clear()
    col = e2f.collection("sea_set")
    S = {"state": state, "col": col, "sea": None, "waves": [], "clocks": SP.CLOCKS, "focus": (0.0, 0.0), "sub": None, "platform": None, "ship": None, "level": 0.0}
    c = scene.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 4, 2, 3, max(16, c.transparent_max_bounces)
    c.volume_bounces = 0
    c.sample_clamp_indirect = 4.0
    {"DEEP_UP": _deep_up, "BLUE": _blue, "DESCENT": _descent, "TROPIC": _tropic, "SHIP_GRAY": _ship_gray, "RAMP": _ramp, "TOW": _tow, "MORNING": _morning,
     "DUSK": _dusk, "NIGHT_WATER": _night, "LOT": _lot}[state](S, scene, col, dict(beams=beams, sub=sub, snow=snow, flakes=flakes, dome_t=dome_t, sink=sink, q=quality))
    animate(S)
    return S


def _motes(S, col, color, strength, size, center, count, r=(0.005, 0.015), density=0.13, fall=(0.02, 0.01, -0.035)):
    mat, nd, out = SP._bare("motes")
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color), "Strength": strength})
    tr = nd.new("ShaderNodeBsdfTransparent")
    cd = nd.new("ShaderNodeCameraData")
    # fades out with distance, and very near the lens (a speck on the glass would be a big disc)
    k = nd.math("MULTIPLY", nd.math("EXPONENT", nd.math("MULTIPLY", cd.outputs["View Distance"], -density)), SP.smooth(nd, cd.outputs["View Distance"], 0.8, 2.0))
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    k = nd.math("MULTIPLY", k, nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), 1.2))
    ad = nd.new("ShaderNodeAddShader")
    nd.set(em, "Strength", nd.math("MULTIPLY", k, strength))
    nd.l.new(em.outputs[0], ad.inputs[0])
    nd.l.new(tr.outputs[0], ad.inputs[1])
    nd.l.new(ad.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    mat["faded"] = True
    o, g = SP.specks("motes", col, mat, size, count, r, fall, 0.5, 3, center, 1.0, 1.0, 1)
    o.visible_diffuse = o.visible_glossy = False
    S["motes"], S["motes_group"], S["motes_mat"] = o, g, mat
    return o


def _add_sub(S, col, lamps, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    s = SUB.build_sub(col, lamps=lamps)
    s["root"].location = loc
    s["root"].rotation_euler = rot
    if parent is not None:
        s["root"].parent = parent
    S["sub"] = s
    return s


def _deep_up(S, scene, col, o):
    L = Vector((0.42, 0.24, 0.86)).normalized()
    g = SP.water_group(DEEP_WATER, tuple(L), tight=9.0, shafts=0.55, shaft_scale=3.2)
    SP.world_from(scene, g)
    s = _add_sub(S, col, 0.5, rot=(math.radians(4), math.radians(-32), 0))
    if o["beams"]:
        S["beam_objs"], S["beam_mat"] = lamp_beams(col, s, 8.0, 0.30)
    sun(col, math.degrees(math.asin(L.z)), math.degrees(math.atan2(L.y, L.x)), 0.55, (0.36, 0.78, 1.0), 12.0)
    caustic_spot(col, tuple(L * 30), (0, 0, 0), 14000, 24, (0.45, 0.85, 1.0), scale=16.0, contrast=1.6)
    e2f.area_light("belly", (3.0, -9.0, -9.0), (0, 0, 0), (9, 9), 210, (0.25, 0.60, 0.95), col)
    # the sea floor and the bow stand far below and behind; the murk does the rest
    fl, fm = SP.sea_floor(col, -25.0, 320.0, center=(-10.0, 50.0))
    b = SP.bow(col, 0.50)
    b["root"].location = (8.0, 42.0, -25.4)
    b["root"].rotation_euler = (0, 0, math.radians(-32))
    S["bow"], S["floor"] = b, fl
    e2f.area_light("floor_glow", (-20, 70, 0), (-16, 56, -25), (60, 60), 5200, (0.25, 0.65, 0.85), col)
    _motes(S, col, (0.45, 0.80, 1.0), 0.26, (26, 26, 20), (0, 0, 0), 2600)
    S["water"] = g
    _finish(S, g, 0.030, only={"old_iron": 0.62, "silt": 0.80})
    FX.bloom(scene, 1.0, 0.25, 0.4)


def _blue(S, scene, col, o):
    L = Vector((-0.10, 0.34, 0.90)).normalized()
    g = SP.water_group(BLUE_WATER, tuple(L), tight=3.2, shafts=1.0, shaft_scale=4.6)
    SP.world_from(scene, g)
    s = _add_sub(S, col, 0.35)
    if o["beams"]:
        S["beam_objs"], S["beam_mat"] = lamp_beams(col, s, 6.0, 0.25)
    sun(col, 66, 100, 1.1, (0.42, 0.85, 1.0), 10.0)
    caustic_spot(col, (-1.0, 9.0, 26.0), (-1.0, 0, 0), 26000, 30, (0.55, 0.92, 1.0), scale=17.0, contrast=2.2)
    e2f.area_light("face", (-1.0, -14.0, 1.0), (-1, 0, 0), (14, 9), 260, (0.22, 0.62, 0.95), col)
    _motes(S, col, (0.55, 0.88, 1.0), 0.30, (26, 26, 16), (-1, 0, 0), 2200)
    S["water"] = g
    _finish(S, g, 0.020)


def _descent(S, scene, col, o):
    L = Vector((0.12, 0.38, 0.92)).normalized()
    g = SP.water_group(DESCENT_WATER, tuple(L), tight=4.0, shafts=0.9, shaft_scale=4.2)
    SP.world_from(scene, g)
    S["water"], S["depth"] = g, g.nodes["depth"].outputs[0]
    mat = SP.mat_surface_below(g, strength=2.2)
    S["focus"] = (10.0, -10.0)
    S["sea"], S["waves"] = SP.ocean(col, mat, S["focus"], 0.0, [dict(size=90, height=0.55, wind=8.0, chop=1.0, min=1.0, dir=30, align=0.3, seed=3, res=16, fade=(120.0, 500.0)),
                                                          dict(size=23, height=0.14, wind=4.0, chop=1.0, min=0.10, dir=80, align=0.1, seed=6, res=15, fade=(40.0, 120.0))], n=440, near=0.12, reach=700.0)
    SP.add_fade(mat, g, 0.030)
    S["surface_mat"] = mat
    fl, fm = SP.sea_floor(col, FLOOR_Z, 260.0, center=(0.0, 20.0))
    b = SP.bow(col, 0.50)
    b["root"].location = (0.0, 0.0, FLOOR_Z - 0.4)
    b["root"].rotation_euler = (0, 0, math.radians(-14))
    S["bow"], S["floor"] = b, fl
    day = sun(col, 66, 72, 1.5, (0.50, 0.88, 1.0), 8.0)
    glow = e2f.area_light("floor_glow", (-22, 34, FLOOR_Z + 42), (-14, 4, FLOOR_Z), (50, 50), 2600, (0.22, 0.75, 0.90), col)
    S["descent_lights"] = {"day": [(day.data, 1.5)], "floor": [(glow.data, 2600.0)]}
    _motes(S, col, (0.60, 0.88, 1.0), 0.20, (24, 24, 62), (12.0, -21.0, -30.5), 9000, density=0.11)
    _finish(S, g, 0.026, only={"old_iron": 1.0, "silt": 1.1})
    set_depth(S, 0.0)


def _sea(S, col, mat, layers, focus, q, n=600, near=0.22, reach=9000.0):
    S["focus"] = focus
    S["sea"], S["waves"] = SP.ocean(col, mat, focus, 0.0, layers, n=int(n * q), near=near / q, reach=reach)
    S["water_mat"] = mat


def _tropic(S, scene, col, o):
    air = SP.air_group(**TROPIC_SKY)
    SP.world_from(scene, air)
    sun(col, 48, -35, 3.4, (1.0, 0.95, 0.86), 0.55, glossy=True)
    mat = SP.mat_water(deep=(0.004, 0.085, 0.125), crest=(0.02, 0.23, 0.25), crest_at=(0.0, 0.5), ripple=0.30, rough=0.03, see=0.80, tint=(0.50, 0.88, 0.88), far=(60.0, 1200.0), far_rough=0.18)
    _sea(S, col, mat, [dict(size=120, height=0.26, wind=7.0, chop=0.8, min=2.0, dir=60, align=0.6, seed=5, res=16, fade=(300.0, 1200.0)),
                       dict(size=31, height=0.085, wind=3.6, chop=0.9, min=0.08, dir=20, align=0.1, seed=11, res=16, fade=(50.0, 180.0))], (0.0, 0.0), o["q"])
    bot, nd, bsdf = e2f.material("tropic_deep", Roughness=1.0)            # what one sees down there: open blue-green
    bot.node_tree.nodes.remove(bsdf)
    em = nd.new("ShaderNodeEmission", inputs={"Color": (0.004, 0.115, 0.170, 1), "Strength": 1.0})
    nd.l.new(em.outputs[0], next(n for n in nd.n if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    bot["faded"] = True
    bot.cycles.emission_sampling = "NONE"
    e2f.box("tropic_deep", (400, 400, 0.1), (0, 0, -7.0), col, bot, bevel=0)
    p = SP.launch_platform(col)
    S["platform"] = p
    sink = 0.62 if o["sink"] is None else o["sink"]
    p["root"].location = (0, 0, -sink)
    if o["sub"]:
        s = _add_sub(S, col, 0.0, p["root"], tuple(p["seat"].location))
    S["air"] = air
    _finish(S, air, 0.00022)


def _gray_light(S, scene, col, sky=GRAY_SKY, sun_e=0.9, at=None):
    air = SP.air_group(**sky)
    SP.world_from(scene, air)
    S["air"] = air
    sun(col, *(at or sky["sun"]), sun_e, (1.0, 0.97, 0.93), 35.0)
    return air


def _ship_gray(S, scene, col, o):
    air = _gray_light(S, scene, col, sun_e=1.4, at=(35, 215))
    mat = SP.mat_water(deep=(0.010, 0.024, 0.028), crest=(0.030, 0.072, 0.074), crest_at=(0.1, 1.3), ripple=0.45, caps=(0.45, 1.00), far=(80.0, 1200.0))
    _sea(S, col, mat, GRAY, (-38.0, -30.0), o["q"], n=640, near=0.30)
    S["ship"] = SP.support_ship(col)
    p = S["platform"] = SP.launch_platform(col)
    p["root"].location = (-47.2, 0, -0.12)
    if o["sub"]:
        _add_sub(S, col, 0.0, p["root"], tuple(p["seat"].location))
    _finish(S, air, 0.00045)


def _ramp(S, scene, col, o):
    air = _gray_light(S, scene, col, sun_e=2.8, at=(48, 205))
    mat = SP.mat_water(deep=(0.010, 0.024, 0.028), crest=(0.032, 0.076, 0.078), crest_at=(0.1, 1.0), ripple=0.45, caps=(0.35, 0.70), far=(80.0, 1200.0), foam_gain=1.2)
    lay = [dict(L) for L in GRAY]
    lay[0]["height"], lay[1]["height"] = 0.45, 0.32
    _sea(S, col, mat, lay, (-46.0, -5.0), o["q"], n=600, near=0.14)
    S["ship"] = SP.support_ship(col)
    p = S["platform"] = SP.launch_platform(col)
    p["root"].location = (-46.6, 0, -0.12)
    if o["sub"] == "yes":                                # left off unless a chapter asks for it
        _add_sub(S, col, 0.0, p["root"], tuple(p["seat"].location))
    S["dome"] = SUB.build_dome(col)
    place_dome(S, o["dome_t"])
    _finish(S, air, 0.00045)


def place_dome(S, t, y=0.0, spin=0.0, frame=None, lift=0.012):
    """RAMP: lay the loose dome on the ramp, seat down, window up: t = 0 at the deck's edge, 1 at the ramp's foot (stop
    it at RAMP_STOP, before the raft); y across the ramp (-2.5..2.5); spin in degrees about its own axis. Keyed when
    a frame is given."""
    r = S["dome"]["root"]
    n = Vector(SP.ramp_normal())
    r.location = SP.ramp_point(t, y, lift)
    q = Vector((1, 0, 0)).rotation_difference(n)
    from mathutils import Quaternion
    r.rotation_mode = "QUATERNION"
    r.rotation_quaternion = q @ Quaternion((1, 0, 0), math.radians(spin))
    if frame is not None:
        r.keyframe_insert("location", frame=frame)
        r.keyframe_insert("rotation_quaternion", frame=frame)


RAMP_STOP = 0.80


def _tow(S, scene, col, o):
    air = _gray_light(S, scene, col, dict(GRAY_SKY, cover=0.62, dark=(0.17, 0.19, 0.22)), 1.3, at=(35, 215))
    ship_x = 96.0
    mat = SP.mat_water(deep=(0.008, 0.021, 0.026), crest=(0.036, 0.088, 0.088), crest_at=(0.1, 1.7), ripple=0.50, caps=(0.30, 1.00), far=(80.0, 1200.0),
                       wake=(ship_x - 40.0, 5.0, 130.0))
    _sea(S, col, mat, CHOP, (0.0, -8.0), o["q"], n=640, near=0.18)
    sh = S["ship"] = SP.support_ship(col)
    sh["root"].location = (ship_x, 0, 0)
    p = S["platform"] = SP.launch_platform(col)
    p["root"].location = (0, 0, -0.12)
    if o["sub"]:
        _add_sub(S, col, 0.0, p["root"], tuple(p["seat"].location))
    rope = e2f.mat_plain("tow_rope", (0.10, 0.095, 0.080), rough=0.9)
    yoke = (9.2, 0.0, 0.75)                              # the bridle's two legs meet here, ahead of the raft
    S["tow_line"], S["tow_ends"] = SP.tow_line(col, (p["root"], yoke), (sh["root"], (-26.4, 0.0, 6.3)), 2.2, 0.045, mat=rope)
    g = P.Geo()
    for sy in (-1, 1):
        g.hose((5.1, sy * 2.95, 1.6), yoke, 0.10, 0.035, 0, 8, 8)
    g.ball(yoke, 0.13, 0, 12)
    br = g.finish("bridle", col, [rope], smooth=True, parent=p["root"])
    S["bridle"] = br
    _finish(S, air, 0.0008)


def _morning(S, scene, col, o):
    air = SP.air_group(**MORNING_SKY)
    SP.world_from(scene, air)
    S["air"] = air
    sun(col, 3.0, 75, 0.35, (1.0, 0.72, 0.52), 6.0)
    mat = SP.mat_water(deep=(0.010, 0.020, 0.026), crest=(0.020, 0.040, 0.046), crest_at=(0.0, 0.6), ripple=0.26, rough=0.04, far=(120.0, 1600.0), far_rough=0.16)
    az = math.radians(100)
    _sea(S, col, mat, CALM, (620 * math.cos(az), -620 * math.sin(az) + 14.0), o["q"], n=620, near=0.16)
    sh = S["ship"] = SP.support_ship(col)
    sh["root"].rotation_euler = (0, 0, math.radians(12))
    p = S["platform"] = SP.launch_platform(col)
    p["root"].location = (-66, -16, 0.0)
    if o["sub"]:
        _add_sub(S, col, 0.0, p["root"], tuple(p["seat"].location))
    _finish(S, air, 0.0009, only={"water": 0.45, "sea": 1.0})


def _dusk(S, scene, col, o):
    air = SP.air_group(**DUSK_SKY)
    SP.world_from(scene, air)
    S["air"] = air
    mat = SP.mat_water(deep=(0.004, 0.007, 0.012), crest=(0.008, 0.012, 0.018), crest_at=(0.0, 0.6), ripple=0.24, rough=0.035, far=(120.0, 1600.0), far_rough=0.14)
    _sea(S, col, mat, CALM, (0.0, -46.0), o["q"], n=620, near=0.12)
    _finish(S, air, 0.00035)


def _night(S, scene, col, o):
    air = SP.air_group(**NIGHT_SKY)
    SP.world_from(scene, air)
    S["air"] = air
    mat = SP.mat_water(deep=(0.0008, 0.0016, 0.0028), crest=(0.001, 0.002, 0.003), crest_at=(0.0, 0.6), ripple=0.20, rough=0.04, far=(60.0, 900.0), far_rough=0.14)
    lay = [dict(L) for L in CALM]
    lay[0]["height"], lay[1]["height"] = 0.20, 0.05
    _sea(S, col, mat, lay, (0.0, -30.0), o["q"], n=560, near=0.12)
    sun(col, 24, 90, 0.10, (0.55, 0.70, 1.0), 3.0, "moon")
    _finish(S, air, 0.0006)


def _mat_lot():
    """Old asphalt: patched, cracked, damp in the low spots, worn white bay lines along the far edge."""
    mat, nd, bsdf = e2f.material("lot_asphalt")
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    big, fine = nd.noise(0.09, 6.0, 0.6, co), nd.noise(18.0, 5.0, 0.75, co)
    c = nd.mix(big, e2f.gray(0.040), e2f.rgba(0.095, 0.094, 0.090))
    c = nd.mix(nd.math("MULTIPLY", SP.smooth(nd, fine, 0.45, 0.75), 0.45), c, e2f.gray(0.16))
    patch = SP.smooth(nd, nd.noise(0.13, 1.0, 0.3, co), 0.600, 0.606)
    c = nd.mix(nd.math("MULTIPLY", patch, 0.55), c, e2f.gray(0.026))
    vo = nd.new("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", inputs={"Scale": 0.22})
    wob = SP.vadd(nd, co, SP.vscale(nd, nd.noise(0.9, 5.0, 0.6, co, out="Color"), 1.6))
    nd.l.new(wob, vo.inputs["Vector"])
    crack = nd.math("LESS_THAN", vo.outputs["Distance"], 0.0045)
    crack = nd.math("MULTIPLY", crack, SP.smooth(nd, nd.noise(0.11, 3.0, 0.5, co), 0.46, 0.56))
    c = nd.mix(crack, c, e2f.gray(0.010))
    # parking bays: 2.8 m apart along the row behind the sub
    fx = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("DIVIDE", s["X"], 2.8)), 0.5))
    ln = nd.math("MULTIPLY", nd.math("LESS_THAN", fx, 0.05 / 2.8), nd.math("MULTIPLY", nd.math("GREATER_THAN", s["Y"], 10.2), nd.math("LESS_THAN", s["Y"], 15.4)))
    ln = nd.math("MULTIPLY", ln, SP.smooth(nd, nd.noise(2.2, 6.0, 0.7, co), 0.36, 0.52))
    c = nd.mix(nd.math("MULTIPLY", ln, 0.8), c, e2f.gray(0.42))
    wet = SP.smooth(nd, nd.noise(0.16, 5.0, 0.55, co), 0.54, 0.64)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", wet, 0.55), c, e2f.gray(0.018)))
    nd.set(bsdf, "Roughness", nd.mixf(wet, nd.math("ADD", 0.72, nd.math("MULTIPLY", fine, 0.2)), 0.10))
    nd.set(bsdf, "Normal", nd.bump(nd.math("SUBTRACT", nd.math("MULTIPLY", fine, nd.math("SUBTRACT", 1.0, wet)), crack), strength=0.35, distance=0.012))
    return mat


def _lot(S, scene, col, o):
    air = _gray_light(S, scene, col, SNOW_SKY, 0.45)
    e2f.box("lot", (84, 46, 0.3), (0, 0, -0.15), col, _mat_lot(), bevel=0)
    # rough winter grass running up to a low hill with houses
    gm, nd, bsdf = e2f.material("winter_grass", Roughness=0.95)
    co = e2f.object_coords(nd)
    f = nd.noise(0.25, 8.0, 0.7, co)
    c = nd.mix(f, e2f.rgba(0.060, 0.056, 0.032), e2f.rgba(0.19, 0.165, 0.10))
    nd.set(bsdf, "Base Color", nd.mix(SP.smooth(nd, nd.noise(0.07, 5.0, 0.6, co), 0.52, 0.66), c, e2f.rgba(0.060, 0.058, 0.055)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(5.0, 6.0, 0.75, co), strength=0.8, distance=0.15))

    from mathutils import noise as mnoise
    nz = lambda x, y, s: mnoise.noise(Vector((x / s, y / s, 1.7)))

    def hill(x, y):
        r = max(0.0, y - 26.0)
        k = min(1.0, r / 120.0)
        side = max(0.0, abs(x) - 44.0) * 0.02
        return -0.16 + 34.0 * k * k * (3 - 2 * k) * (0.95 + 0.35 * nz(x, y, 80.0)) + 0.5 * nz(x, y, 9.0) * min(1.0, r / 14.0 + side)

    n = 90
    xs, ys = np.linspace(-190, 190, n), np.linspace(-70, 210, n)
    g = P.Geo()
    g.v = [(float(x), float(y), hill(float(x), float(y))) for x in xs for y in ys]
    g.f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    g.m = [0] * len(g.f)
    g.finish("lot_hill", col, [gm], smooth=True, recalc=False, angle=180)
    import random
    rng = random.Random(12)
    spots = []
    for row, (y0, step) in enumerate(((44.0, 9.4), (63.0, 10.0), (84.0, 11.0), (106.0, 12.5))):
        x = -78.0 - row * 12
        while x < 80 + row * 12:
            if rng.random() > 0.10 + 0.05 * row:
                yy = y0 + rng.uniform(-1.5, 1.5)
                spots.append((x, yy, hill(x, yy), rng.uniform(-0.08, 0.08), rng.randrange(6)))
            x += step * rng.uniform(0.95, 1.25)
    SP.houses(col, spots)
    # a chain-link fence along the back, a lamp post, poles with wires
    steel = P.mat_steel("lot_steel", (0.17, 0.175, 0.18), rough=0.5, metallic=0.5, rust=0.4)
    wood = e2f.mat_plain("lot_wood", (0.085, 0.068, 0.052), rough=0.9)
    lens = e2f.mat_plain("lot_lens", (0.45, 0.46, 0.46), rough=0.3)
    g = P.Geo()
    for i in range(29):
        g.tube((-42 + i * 3.0, 22.4, 0), (-42 + i * 3.0, 22.4, 2.1), 0.035, 0, 8)
    g.tube((-42, 22.4, 2.08), (42, 22.4, 2.08), 0.024, 0, 6)
    g.tube((-42, 22.4, 0.12), (42, 22.4, 0.12), 0.012, 0, 5)
    for x in (-19.0, 20.0):
        g.tube((x, 19.6, 0), (x, 19.6, 8.2), 0.10, 0, 12, r2=0.06)
        g.tube((x, 19.6, 8.1), (x, 17.9, 8.5), 0.045, 0, 8)
        g.box((x, 17.6, 8.5), (0.30, 0.75, 0.13), 0)
        g.box((x, 17.6, 8.425), (0.22, 0.6, 0.03), 2)
        g.tube((x, 19.6, 0), (x, 19.6, 0.55), 0.24, 0, 12)
    poles = [(-60, 33.0), (-24, 33.0), (12, 33.0), (48, 33.0)]
    for x, y in poles:
        g.tube((x, y, -1), (x, y, 10.0), 0.15, 1, 10, r2=0.10)
        g.beam((x, y - 0.9, 9.3), (x, y + 0.9, 9.3), 0.12, 1)
    for (x0, y0), (x1, y1) in zip(poles, poles[1:]):
        for dy in (-0.8, 0.0, 0.8):
            g.hose((x0, y0 + dy, 9.45), (x1, y1 + dy, 9.45), 0.9, 0.014, 0, 12, 4)
    g.finish("lot_poles", col, [steel, wood, lens], smooth=True)
    mesh, nd, bsdf = e2f.material("chain_link", Metallic=0.6, Roughness=0.5, **{"Base Color": e2f.gray(0.12)})
    s = P._sep(nd, e2f.object_coords(nd))
    a1 = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("MULTIPLY", nd.math("ADD", s["X"], s["Z"]), 14.0)), 0.5))
    a2 = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("MULTIPLY", nd.math("SUBTRACT", s["X"], s["Z"]), 14.0)), 0.5))
    nd.set(bsdf, "Alpha", nd.math("MAXIMUM", nd.math("LESS_THAN", a1, 0.045), nd.math("LESS_THAN", a2, 0.045)))
    fe = P.Geo()
    fe.quad((-42, 22.4, 0.1), (42, 22.4, 0.1), (42, 22.4, 2.08), (-42, 22.4, 2.08))
    fe.finish("lot_fence", col, [mesh], recalc=False)
    # containers, cars
    SP.container(col, "container_a", (0.20, 0.050, 0.032), (13.2, 8.2, 0.0), math.radians(184))
    SP.container(col, "container_b", (0.045, 0.105, 0.16), (14.2, 11.6, 0.0), math.radians(181))
    cars = [(-15.4, 12.9, 90, 0, (0.33, 0.34, 0.35)), (-9.8, 12.7, -90, 1, (0.030, 0.055, 0.095)), (-4.2, 12.9, 90, 2, (0.23, 0.030, 0.022)), (1.4, 12.8, 90, 0, (0.045, 0.047, 0.050)),
            (-23.8, 12.9, -90, 1, (0.42, 0.42, 0.40))]
    S["cars"] = [SP.car(col, f"car_{i}", c, (x, y, 0.0), math.radians(a), k) for i, (x, y, a, k, c) in enumerate(cars)]
    SP.transport_frame(col)
    s = _add_sub(S, col, 0.0, None, (0.5, 0.0, 0.62 + SUB.FOOT))
    # the snow
    sg = SP.snow_group(o["snow"])
    S["snow"] = sg.nodes["snow"].outputs[0]
    for m in list(bpy.data.materials):
        if m.users and m.node_tree and m.name not in ("chain_link",):
            SP.add_snow(m, sg)
    fm = e2f.mat_plain("flake", (0.85, 0.87, 0.90), rough=0.9, emission=0.10)
    fm.cycles.emission_sampling = "NONE"
    S["flakes"], fg = SP.specks("flakes", col, fm, (56.0, 44.0, 13.0), 30000, (0.007, 0.017), (0.55, 0.15, -1.15), 1.4, 5, (0.0, -1.0, 6.5), 0.6, o["flakes"], 1)
    S["flake_amount"] = fg.nodes["amount"].outputs[0]
    _finish(S, air, 0.0032)


def snow_keys(S, settle=None, fall=None):
    """LOT: key how much snow lies (settle) and how much falls (fall), each [(frame, 0..1), ...]."""
    for sock, pts in ((S["snow"], settle), (S["flake_amount"], fall)):
        for f, v in pts or []:
            sock.default_value = v
            sock.keyframe_insert("default_value", frame=f)


# ----------------------------------------------------------------------------- stills for the set sheet


def add_views(S, scene):
    """One camera per view of the state, one frame each (frames 0, 1, ...)."""
    rigs = []
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(VIEWS[S["state"]]):
        rig = camera(f"cam_{name}", target, az, dist, height, lens, fstop)
        if S["state"] == "DESCENT":
            z = (-1.6, -9.0, -27.0, -52.5)[i]
            _descent_pose(rig, i, z)
            set_depth(S, z / FLOOR_Z, i)
        e2f.cut_to(scene, rig, i)
        rigs.append(rig)
    if S["state"] == "DESCENT":
        for idb in [S["water"]] + [li for li, _ in S["descent_lights"]["day"] + S["descent_lights"]["floor"]]:
            for fc in _curves(idb):
                if "clock" not in fc.data_path:
                    for k in fc.keyframe_points:
                        k.interpolation = "CONSTANT"
    if S["state"] == "LOT":                               # the second still shows the snow lying
        snow_keys(S, [(0, 0.12), (1, 0.85)])
        for fc in _curves(S["snow"].id_data):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"
    n = len(rigs)
    for key, kw in (("platform", {}), ("ship", dict(length=70.0, width=12.0, ride=0.3, tilt=0.3))):
        if S[key] and S["state"] != "MORNING":
            float_on_sea(S, S[key]["root"], 0, max(1, n - 1), step=1, **kw)
    return rigs


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "sea.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "BLUE"
    scene = e2f.reset(frames=max(2, len(VIEWS[STATE])))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_sea(STATE)
    add_views(S, scene)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in VIEWS[STATE]])
