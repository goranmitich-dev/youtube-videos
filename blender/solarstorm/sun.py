"""Solar Superstorm (video 16, photoreal remake), set SPACE part 1: the Sun, the flare and the cloud.
Units: the Sun's radius is 10 and it stands at the origin. Everything glows by itself; there are no lamps (except DISK's).

Stills for the set sheet (one camera per frame, see VIEWS and SHOW):
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/sun.py -- out/solarstorm/r3d/sets/sun/flash.blend --state FLASH

In a chapter (seq.start() has already made the scene):
    import sun
    S = sun.build_sun("LIFT")
    cam = seq.shot_cam(scene, shot, sun.view_pose("LIFT", "swell"), push=0.04, clip=sun.CLIP)
    sun.set_value(S, "flare", 1.0, shot.a)
    for f in range(shot.a, shot.b + 1, 6): sun.cloud_grow(S, (f - shot.a) / (shot.b - shot.a), f)

build_sun(state="FLASH", center=(0, 0, 0), radius=10.0, stars=1.0, bloom=True, world=True, kind=None) -> S
    Adds one state to the current scene in a new collection "sun_set". One Sun to a scene.
    stars   handed to spacekit.space_world(scene, stars=...); world=False leaves the world alone
    bloom   a soft glow round anything bright (compositor); switch it off if the chapter sets its own
    kind    "active" or "calm": which surface; by default "calm" for CALM and "active" for the others
    S keys: "state", "col", "ctl" (the node group with all values), "value" {name: socket}, "R", "center",
    "root" (an empty: its rotation turns the Sun with its loops and the cloud's foot), "sun", "corona", "loops" [objects],
    "cloud" {"root", "axis", "foot", "parts"} or None, "front" (FRONT: cloud_front()'s dict), "disk" (DISK)

States
    FLASH    shot 1. The Sun fills the right two-thirds; the spot group is left of the middle of the frame
    LIFT     shot 3. The same Sun; the cloud leaves the group toward the camera and to the left
    CLOUD    shot 4. Far back: the cloud clear of the Sun
    PROFILE  shot 14. The spot group on the left edge, the cloud standing out to the left
    LOOPS    shot 15. Close to the cloud, with more threads in it
    CALM     shot 133. The quiet surface, a small new spot group near the left edge
    LIMB     shot 8. The edge low in the frame, loops standing on it, dark space above
    DISK     shot 30. The coronagraph's picture: look along +Y from y = -90 (the view's own camera) or the disk is off center
    FRONT    cloud_front() alone, for stills. In other scenes call cloud_front() yourself
    HERO (a unit vector) times 10 is the middle of the spot group while the Sun is not turned.

Values a chapter keys: set_value(S, name, value, frame=None), or seq.socket_keys(S["value"][name], [(frame, v), ...])
    flare    0..1  the flash beside the spots (white-hot ribbons, a bloom, the loops above light up)
    surface  1     brightness of the Sun's face          corona  1   the glow outside the edge
    loops    1     the loops and the haze round them (0.8 where there is a cloud; LOOPS starts with cloud 0.35, core 0.32, lines 1.7)
    cloud, core, lines   0..1   the cloud's shell, its twisted core, its field lines (cloud_grow() sets all three)
    legs     1     the cloud's feet: 0 cuts it loose from the Sun
    halo     0..1  DISK: the cloud's halo, from hidden behind the disk (0) to nearly out of the frame (1)
    size           the cloud's height; set by cloud_grow(), leave it alone
    clock          runs by itself with the frame number (driver, 30 fps): the surface seethes, the gas churns slowly

cloud_grow(S, t, frame=None, away=0.0)   the cloud's growth. t = 0 nothing, 1 = 0.8 Sun radii high, 3 = 3 radii; no upper limit.
             away moves it off the surface (set units, use with legs = 0). With `frame` it keys size, place and brightness:
             key it every few frames, not only at the ends (the size follows a curve in t).
             It also sets cloud, core and lines (to 1 once t > 0.16): in LOOPS set your own values after it, or leave t alone.
cloud_height(S, t) -> its height in set units.   turn(S, first, last, deg_per_s=0.6)   the Sun turns steadily.
view_pose(state, view=None) -> a seq pose.   camera(name, target, az, dist, height, lens, fstop) -> e2f.Rig.   CLIP: use it.

cloud_front(col, at=(0, 0, 0), size=(60, 40), direction=(1, 0, 0), depth=None, glow=1.0, seed=4.0, steps=72) -> F
    The cloud arriving, for any scene: a rolling wall of thin gold gas, `size` wide and high, bulging toward `direction`,
    its foremost face near `at`, torn gas trailing `depth` behind it. It has no edge: it fades out toward its sides.
    F["root"]: key its location to move it (the gas moves with it); F["glow"]: the brightness socket
    (seq.socket_keys(F["glow"], [(a, 0.0), (b, 1.0)])); F["clock"] runs by itself; F["ctl"], F["gas"], F["depth"].
    Objects may stand in it and the camera may pass through it. It casts no light: add a warm lamp if a craft should glow.
    It switches the scene's volumes to even steps (gas_settings(scene, steps)): fewer steps are faster and softer.

How it is made: sun_parts.py. The surface maps are drawn once from a computed magnetic field and kept in data/sun_*.jpg.
The cloud is a real volume (glow and a little shadow) in a close-fitting room, with thin curves in it.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib"), HERE):
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import sun_parts as SP  # noqa: E402

RADIUS = 10.0
CLIP = (0.05, 5000.0)
HERO = SP.HERO
FLARE_AT = SP.unit(HERO + SP.frame_of(HERO)[0] * -0.012 + SP.frame_of(HERO)[1] * 0.004)       # between the two spot groups

# state: [(name, target, az, dist, height, lens, fstop)], in units of the set (Sun radius 10); az 0 = camera on +X, positive toward -Y
VIEWS = {
    "FLASH": [("wide", (-7.4, 0.0, 1.0), 90, 25.0, 1.0, 50, None), ("flash", (-7.4, 0.0, 1.0), 90, 25.0, 1.0, 50, None), ("near", (-6.6, -6.8, 1.6), 100, 10.5, 1.2, 50, None)],
    "LIFT": [("start", (-8.4, 0.0, 2.0), 90, 28.0, 1.0, 45, None), ("rise", (-8.4, 0.0, 2.0), 90, 28.0, 1.0, 45, None), ("swell", (-8.4, 0.0, 2.0), 90, 28.0, 1.0, 45, None)],
    "CLOUD": [("wide", (-13.0, -10.0, 6.5), 72, 98.0, 4.0, 45, None)],
    "PROFILE": [("edge", (-9.4, -9.4, 2.6), 47, 33.0, 0.6, 42, None)],
    "LOOPS": [("close", (-15.0, -15.0, 4.6), 52, 13.0, 1.5, 40, None), ("inside", (-17.5, -17.5, 5.2), 72, 7.5, 0.6, 35, None)],
    "CALM": [("turn", (-4.6, 0.0, 0.4), 90, 33.0, 1.0, 50, None)],
    "LIMB": [("title", (0.0, 0.0, 13.0), 90, 21.0, 0.6, 40, None)],
    "DISK": [("early", (0.0, 0.0, 0.0), 90, 90.0, 0.0, 50, None), ("late", (0.0, 0.0, 0.0), 90, 90.0, 0.0, 50, None)],
    "FRONT": [("side", (0.0, 0.0, 0.0), 62, 62.0, 6.0, 40, None), ("ahead", (0.0, 0.0, 0.0), 18, 46.0, 3.0, 35, None)],
}
STATES = list(VIEWS)
# what each still of the set sheet shows: {view: {control: value}}; "grow" is cloud_grow's t
SHOW = {
    "FLASH": {"wide": {"flare": 0.0}, "flash": {"flare": 1.0}, "near": {"flare": 0.25}},
    "LIFT": {"start": {"flare": 0.8, "grow": 0.22}, "rise": {"flare": 0.45, "grow": 0.55}, "swell": {"flare": 0.25, "grow": 1.0}},
    "CLOUD": {"wide": {"flare": 0.05, "grow": 3.0, "legs": 0.0, "away": 4.0}},
    "PROFILE": {"edge": {"flare": 0.35, "grow": 1.35}},
    "LOOPS": {"close": {"flare": 0.2, "grow": 2.0, "cloud": 0.35, "core": 0.32, "lines": 1.7}, "inside": {"flare": 0.2, "grow": 2.0, "cloud": 0.35, "core": 0.32, "lines": 1.7}},
    "DISK": {"early": {"halo": 0.25}, "late": {"halo": 0.85}},
}


def view_pose(state, name=None):
    v = next(v for v in VIEWS[state] if name in (None, v[0]))
    return dict(zip(("target", "az", "dist", "height", "lens", "fstop"), v[1:]))


def camera(name, target, az, dist, height, lens=50, fstop=None):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8.0)
    rig.cam.data.dof.use_dof = bool(fstop)
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    rig.pose(0, target, az, dist, height)
    return rig


# ----------------------------------------------------------------------------- the world


def _world(scene, stars):
    try:
        import spacekit
        spacekit.space_world(scene, stars=stars)
    except Exception as err:
        print("no spacekit yet, black world:", err)
        e2f.world(scene, (0.0, 0.0, 0.0), 0.0)


def _bloom(scene, threshold, strength, size):
    import pad_fx as FX
    FX.bloom(scene, threshold, strength, size)


# ----------------------------------------------------------------------------- build


def build_sun(state="FLASH", center=(0, 0, 0), radius=RADIUS, stars=1.0, bloom=True, world=True, kind=None):
    scene = bpy.context.scene
    col = e2f.collection("sun_set")
    ctl = SP.controls()
    S = {"state": state, "col": col, "ctl": ctl, "radius": radius, "R": radius, "center": tuple(center), "cloud": None, "sun": None}
    S["value"] = {n.name: n.outputs[0] for n in ctl.nodes if n.type == "VALUE"}
    if world:
        _world(scene, stars)
    scene.cycles.transparent_max_bounces = 64
    if state in ("LIFT", "CLOUD", "PROFILE", "LOOPS"):
        gas_settings(scene)
    scene.cycles_curves.shape = "RIBBONS"
    scene.cycles_curves.subdivisions = 2
    if bloom:
        _bloom(scene, 1.6, 0.32, 0.55)
    root = e2f.empty("sun_root", center, col)
    S["root"] = root
    if state == "DISK":
        _coronagraph(S)
        return S
    if state == "FRONT":
        S["front"] = cloud_front(col, center, size=(76.0, 46.0), direction=(1, 0, 0))
        return S
    kind = kind or ("calm" if state == "CALM" else "active")
    _sun(S, kind)
    if state == "LIMB":                                  # the active region turned up to the top edge
        root.rotation_mode = "QUATERNION"
        root.rotation_quaternion = Vector(HERO).rotation_difference(Vector(SP.unit((-0.20, -0.17, 1.0))))
    if state == "CALM":
        root.rotation_euler = (0, 0, math.radians(-19))
    if state in ("LIFT", "CLOUD", "PROFILE", "LOOPS"):
        S["cloud"] = _cloud(S, dense=1.2 if state == "LOOPS" else 1.0)
        S["value"]["loops"].default_value = 0.8
        cloud_grow(S, {"CLOUD": 3.0, "LOOPS": 2.0}.get(state, 1.0))
        for k, v in {"LOOPS": {"cloud": 0.35, "core": 0.32, "lines": 1.7}, "CLOUD": {"legs": 0.0}}.get(state, {}).items():
            S["value"][k].default_value = v
    return S


def calm_surface(mat, rate=0.9):
    """Slow the seething of the Sun's face (found in chapter 1's motion check). The clock goes into the fourth coordinate
    of 4D textures, and Blender multiplies that coordinate by the texture's Scale: the finest grain (Scale 210) ran
    through about 105 noise cells a second, a new pattern on every frame, so the surface boiled. Here no texture of the
    surface runs faster than `rate` cells a second. build_sun() calls it; returns how many textures it slowed."""
    done = 0
    for n in mat.node_tree.nodes:
        if n.type not in ("TEX_NOISE", "TEX_VORONOI") or not n.inputs["W"].is_linked:
            continue
        m = n.inputs["W"].links[0].from_node
        if m.type != "MATH" or m.operation != "MULTIPLY" or not m.inputs[0].is_linked or m.inputs[1].is_linked:
            continue
        top = rate / n.inputs["Scale"].default_value
        if m.inputs[1].default_value > top:
            m.inputs[1].default_value = top
            done += 1
    print("sun: calm_surface slowed", done, "textures")
    return done


def gas_settings(scene, steps=96):
    """The cloud's gas is marched in even steps (cheap and calm); its noise is taken away by the denoiser."""
    c = scene.cycles
    for k, v in (("volume_biased", True), ("volume_step_rate", 1.0), ("volume_max_steps", steps), ("volume_bounces", 0)):
        try:
            setattr(c, k, v)
        except AttributeError as err:
            print("volume setting", k, err)


def _sun(S, kind):
    R, col, ctl, root = S["R"], S["col"], S["ctl"], S["root"]
    import bmesh
    me = bpy.data.meshes.new("sun")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=640, v_segments=320, radius=R)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    surface = SP.mat_surface(ctl, kind, R, FLARE_AT)
    calm_surface(surface)
    me.materials.append(surface)
    sun = e2f.link(bpy.data.objects.new("sun", me), col)
    sun.parent = root
    S["sun"] = sun
    # the glow round the edge does not turn with the surface
    reach = 2.6
    cm = bpy.data.meshes.new("corona")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=R * reach)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(cm)
    bm.free()
    cm.materials.append(SP.mat_corona(ctl, R, reach))
    co = SP.unlit(e2f.link(bpy.data.objects.new("corona", cm), col))
    co.location = S["center"]
    S["corona"] = co
    # loops over every active region
    _, _, regs = SP.charges(kind)
    m = SP.mat_thread("sun_loops", ctl, "loops", 0.62, dim=(1.0, 0.30, 0.028), hot=(1.0, 0.56, 0.13), flash=5.0)
    S["loops"] = []
    calm = kind == "calm"
    ob = SP.loops(kind, R, col, m, HERO, SP.SPOTS[kind], 3, bundles=22 if calm else 74, per=9 if calm else 12, bright=0.5 if calm else 1.0, name="loops_0")
    S["loops"].append(ob)
    for i, (d, s) in enumerate(regs[1:], 1):
        sg = 1 if d[2] > 0 else -1
        spots = [(0.06, -0.01 * sg, s), (-0.05, 0, -s), (0.03, 0.02, 0.2 * s), (-0.03, -0.02, -0.2 * s)]
        S["loops"].append(SP.loops(kind, R, col, m, d, spots, 20 + i, bundles=int(12 + 40 * s), per=9, name=f"loops_{i}", bright=0.45 + 0.5 * s))
    S["loops"] = [o for o in S["loops"] if o]
    for o in S["loops"]:
        o.parent = root
    for i, (d, s) in enumerate(regs):
        rb = R * (0.11 + 0.13 * s)
        b = _ball(f"haze_{i}", rb, col, SP.mat_haze_ball(f"haze_{i}", ctl, rb, (1.0, 0.40, 0.055), 0.13 * s + 0.03, flash=2.2 if i == 0 and not calm else 0.0))
        b.location = Vector(d) * R * 1.015
        b.parent = root


def _ball(name, r, col, mat):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return SP.unlit(e2f.link(bpy.data.objects.new(name, me), col))


def _cloud(S, dense=1.0, axis=None):
    """The cloud, foot on the active region. Its own units: 1 = its height."""
    col, ctl, R = S["col"], S["ctl"], S["R"]
    root = e2f.empty("cloud_root", (0, 0, 0), col)
    root.parent = S["root"]
    z = Vector(SP.unit(np.array(axis) if axis is not None else HERO + np.array((-0.10, 0.05, 0.14))))
    e, _ = SP.frame_of(np.array(z))
    x = (Vector(e) * 0.86 + z.cross(Vector(e)) * 0.50).normalized()            # the arch stands across the group
    y = z.cross(x)
    root.rotation_mode = "QUATERNION"
    root.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
    C = {"root": root, "axis": tuple(z), "foot": tuple(HERO), "parts": {}}
    rng = np.random.default_rng(8)
    P = C["parts"]
    P["gas"] = SP.gas_box(col, SP.mat_gas(ctl))
    sw = SP.Swirl(21, (3.2, 7.5, 17.0), (1.0, 0.5, 0.22))

    def threads(name, n, rho, turns, amp, thick, mat, glow, K=120, fat=0.20):
        r = rho(n)
        # threads come in strands: a few dozen start angles, each with many followers
        base = rng.uniform(0, 2 * math.pi, max(4, n // 16))
        ph = base[rng.integers(0, len(base), n)] + rng.normal(0, 0.16, n)
        tw = turns + rng.normal(0, 0.10, n)
        pts, s = SP.rope(r, ph, tw, K, fat)
        k = np.sin(np.pi * s)[None, :, None]
        pts = pts + sw(pts) * amp * k + SP.Swirl(33, (30.0,), (1.0,))(pts) * amp * 0.10 * k
        a, b = np.sort(rng.uniform(-0.25, 1.25, (n, 2)), axis=1).T            # each thread is lit over part of its length
        lit = 1 / (1 + np.exp(-(s[None] - a[:, None]) / 0.03)) / (1 + np.exp((s[None] - b[:, None]) / 0.03))
        g = np.exp(rng.normal(-0.4, 0.7, n))[:, None] * lit * glow
        th = thick * (0.6 + 0.8 * rng.random(n))[:, None] * (0.35 + 0.65 * k[..., 0])
        ob = SP.strands(name, pts, th, col, mat, glow=g, z=pts[..., 2])
        P[name] = ob

    core = SP.mat_thread("cloud_core", ctl, "core", 0.20, dim=(1.0, 0.13, 0.010), hot=(1.0, 0.52, 0.10), legs=True)
    line = SP.mat_thread("cloud_lines", ctl, "lines", 0.34, dim=(1.0, 0.28, 0.028), hot=(1.0, 0.62, 0.17), legs=True, flow=0.35)
    threads("core", int(260 * dense), lambda n: 0.52 * np.sqrt(rng.random(n)), 1.7, 0.030, 0.0009, core, 1.0)
    threads("lines", int(90 * dense), lambda n: rng.uniform(0.60, 0.95, n), 2.3, 0.020, 0.0008, line, 0.8)
    skin = SP.mat_thread("cloud_skin", ctl, "cloud", 0.20, dim=(1.0, 0.27, 0.016), hot=(1.0, 0.60, 0.13), legs=True, flow=0.45)
    pts, th = SP.veil(int(900 * dense), rng, 1, 0.90, 0.085)
    s = np.linspace(0, 1, pts.shape[1])[None]
    g = np.exp(rng.normal(-0.5, 0.8, len(pts)))[:, None] * np.sin(np.pi * s)
    P["skin"] = SP.strands("cloud_skin", pts, 0.0007 * (0.5 + 0.9 * rng.random((len(pts), 1))), col, skin, glow=g, z=pts[..., 2])
    for o in P.values():
        o.parent = root
    return C


def cloud_height(S, t):
    return S["R"] * (0.04 + 0.76 * max(t, 0.0) ** 1.25)


def cloud_grow(S, t, frame=None, away=0.0):
    """Set (and with `frame`, key) how far the cloud has grown."""
    c = S["cloud"]
    h = cloud_height(S, t)
    n, z = Vector(c["foot"]), Vector(c["axis"])
    root = c["root"]
    root.scale = (h, h, h)
    root.location = n * S["R"] * 0.998 + z * away
    g = min(1.0, max(0.0, t) / 0.16)
    g = g * g * (3 - 2 * g)
    socks = [S["value"][k] for k in ("cloud", "core", "lines", "size")]
    for s in socks:
        s.default_value = g
    socks[-1].default_value = h
    if frame is not None:
        root.keyframe_insert("scale", frame=frame)
        root.keyframe_insert("location", frame=frame)
        for s in socks:
            s.keyframe_insert("default_value", frame=frame)


def set_value(S, name, v, frame=None):
    s = S["value"][name]
    s.default_value = v
    if frame is not None:
        s.keyframe_insert("default_value", frame=frame)


def turn(S, first, last, deg_per_s=0.6, fps=30.0):
    """The Sun turns steadily from frame first to last (surface toward the right, as seen with north up)."""
    r = S["root"]
    if r.rotation_mode == "QUATERNION":
        q = r.rotation_quaternion.copy()
        r.rotation_mode = "XYZ"
        r.rotation_euler = q.to_euler("XYZ")
    z0 = r.rotation_euler.z
    r.keyframe_insert("rotation_euler", index=2, frame=first)
    r.rotation_euler.z = z0 + math.radians(deg_per_s) * (last - first) / fps
    r.keyframe_insert("rotation_euler", index=2, frame=last)
    r.rotation_euler.z = z0
    import seq
    for fc in seq.fcurves(r):
        if "rotation" in fc.data_path:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


# ----------------------------------------------------------------------------- the cloud's front, for other scenes


def cloud_front(col, at=(0, 0, 0), size=(60.0, 40.0), direction=(1, 0, 0), depth=None, glow=1.0, seed=4.0, steps=72):
    W, H = size
    D = depth or 0.8 * H
    root = e2f.empty("front_root", at, col)
    x = Vector(direction).normalized()
    up = Vector((0, 0, 1)) if abs(x.z) < 0.95 else Vector((0, 1, 0))
    y = up.cross(x).normalized()
    root.rotation_mode = "QUATERNION"
    root.rotation_quaternion = Matrix((x, y, x.cross(y))).transposed().to_quaternion()
    g = bpy.data.node_groups.new("front_ctl", "ShaderNodeTree")
    out = g.nodes.new("NodeGroupOutput")
    for k, v in (("glow", glow), ("clock", 0.0)):
        g.interface.new_socket(k, in_out="OUTPUT", socket_type="NodeSocketFloat")
        n = g.nodes.new("ShaderNodeValue")
        n.name = n.label = k
        n.outputs[0].default_value = v
        g.links.new(n.outputs[0], out.inputs[k])
    SP.clock_driver(g.nodes["clock"].outputs[0])
    box = e2f.box("front_gas", (D * 1.25, W, H), (-0.375 * D, 0, 0), col, SP.mat_front(g, W, H, D, seed), bevel=0)
    SP.unlit(box)
    box.parent = root
    gas_settings(bpy.context.scene, steps)
    return {"root": root, "ctl": g, "glow": g.nodes["glow"].outputs[0], "clock": g.nodes["clock"].outputs[0], "gas": box, "depth": D}


# ----------------------------------------------------------------------------- the coronagraph's picture

DISK_R = 1.05                                             # the dark disk, in solar radii


def _coronagraph(S):
    R, col, ctl = S["R"], S["col"], S["ctl"]
    cx, cy, cz = S["center"]
    # the sky behind: streamers and the growing halo, on one flat card facing -Y
    s = SP.Sh("disk_sky", ctl)
    sep = s.new("ShaderNodeSeparateXYZ")
    s.set(sep, 0, s.v("SCALE", s.obj(), scale=1.0 / R))
    x, z = sep.outputs["X"], sep.outputs["Y"]
    b = s.math("SQRT", s.add(s.mul(x, x), s.mul(z, z)))
    d = s.new("ShaderNodeCombineXYZ")
    s.set(d, 0, s.math("DIVIDE", x, b))
    s.set(d, 1, s.math("DIVIDE", z, b))
    dv, t = d.outputs[0], s.ctl["clock"]
    band = s.expo(s.mul(s.math("POWER", s.math("DIVIDE", s.math("DIVIDE", z, b), 0.55), 2.0), -1.0))         # brightest near the equator
    fan = s.smooth(s.noise4(dv, s.add(2.3, s.mul(b, 0.03)), 2.6, 3.0, 0.5), 0.40, 0.72)
    ray = s.noise4(dv, s.add(5.0, s.mul(b, 0.05), s.mul(t, 0.01)), 15.0, 5.0, 0.65)
    fall = s.math("POWER", s.math("DIVIDE", 1.0, s.math("MAXIMUM", b, 1.0)), 2.0)
    stream = s.mul(fall, s.add(0.045, s.mul(fan, s.add(0.16, s.mul(band, 0.55)), s.add(0.15, s.mul(ray, 1.5)))))
    # the halo: a ragged bright ring with threads trailing inward and a fainter glow within
    h = s.ctl["halo"]
    rad = s.add(0.92, s.mul(h, 2.0))
    wob = s.add(s.mul(s.sub(s.noise4(dv, s.add(1.0, s.mul(h, 0.35)), 1.7, 5.0, 0.55), 0.5), 1.0), s.mul(x, -0.07))
    q = s.math("DIVIDE", b, s.mul(rad, s.add(1.0, s.mul(wob, 0.52))))                      # 1 on the front
    pol = s.new("ShaderNodeCombineXYZ")
    s.set(pol, 0, s.mul(s.math("DIVIDE", x, b), 1.0))
    s.set(pol, 1, s.mul(s.math("DIVIDE", z, b), 1.0))
    s.set(pol, 2, s.mul(q, 0.55))
    fib = s.noise4(pol.outputs[0], s.add(9.0, s.mul(h, 0.5)), 7.0, 7.0, 0.66, 0.6)
    fib2 = s.noise4(pol.outputs[0], s.add(3.0, s.mul(h, 0.5)), 2.4, 4.0, 0.55, 0.5)
    front = s.mul(s.smooth(q, 0.86, 0.985), s.smooth(q, 0.985, 1.05, (1.0, 0.0)), s.math("POWER", s.smooth(fib, 0.30, 0.76), 1.3), 0.75)
    body = s.mul(s.smooth(q, 0.25, 0.95), s.smooth(q, 0.96, 1.04, (1.0, 0.0)))
    lump = s.smooth(fib2, 0.32, 0.68)
    halo = s.add(s.mul(front, s.add(0.18, s.mul(lump, 0.85)), s.add(0.35, s.mul(fib, 1.1))), s.mul(body, s.math("POWER", s.smooth(fib, 0.36, 0.75), 1.5), s.add(0.12, s.mul(lump, 0.60))))
    halo = s.mul(halo, s.smooth(h, 0.0, 0.10), s.math("DIVIDE", 1.0, s.add(0.85, s.mul(h, 0.75))))
    v = s.add(stream, halo)
    c = s.mix(s.smooth(v, 0.05, 0.9), e2f.rgba(1.0, 0.20, 0.010), e2f.rgba(1.0, 0.52, 0.09))
    mat = s.glow(c, s.mul(v, 0.95))
    e = 7.5 * R
    me = bpy.data.meshes.new("disk_sky")
    me.from_pydata([(-e, -e, 0), (e, -e, 0), (e, e, 0), (-e, e, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(mat)
    card = SP.unlit(e2f.link(bpy.data.objects.new("disk_sky", me), col))
    card.rotation_euler = (math.radians(90), 0, 0)
    card.location = (cx, cy, cz)
    # the disk on its arm, out of focus range of nothing: dark metal, a thread of light on its rim
    dark = e2f.mat_plain("disk_metal", (0.030, 0.030, 0.034), rough=0.50, metallic=0.5)
    yk = -14.0
    k = (90.0 + yk) / 90.0                                 # as wide as DISK_R at the Sun's distance from the camera at 90
    r = DISK_R * R * k
    disk = e2f.lathe("disk", [(-0.35, 0.0), (-0.35, r * 0.985), (-0.15, r), (0.15, r), (0.35, r * 0.985), (0.35, 0.0)], 256, col, [dark], smooth_angle=30)
    disk.rotation_euler = (0, 0, math.radians(90))
    disk.location = (cx, cy + yk, cz)
    a = math.radians(222)
    ux, uz = math.cos(a), math.sin(a)
    import pad as PD
    g = PD.Geo()
    g.beam((cx + ux * r * 0.6, cy + yk + 0.8, cz + uz * r * 0.6), (cx + ux * r * 4.0, cy + yk + 1.6, cz + uz * r * 4.0), 0.8, 0)
    g.finish("disk_arm", col, [dark], smooth=False)
    for nm, loc, p in (("rim_a", (cx - 60, cy + 20, cz + 50), 160000.0), ("rim_b", (cx + 50, cy - 70, cz + 60), 60000.0)):
        e2f.area_light(nm, loc, (cx, cy + yk, cz), (20, 20), p, (1.0, 0.72, 0.42), col)
    S["disk"] = disk


# ----------------------------------------------------------------------------- stills for the set sheet


def add_views(S, scene):
    rigs = []
    st = S["state"]
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(VIEWS[st]):
        rig = camera(f"cam_{name}", target, az, dist, height, lens, fstop)
        e2f.cut_to(scene, rig, i)
        rigs.append(rig)
        show = dict(SHOW.get(st, {}).get(name, {}))
        if "grow" in show:
            cloud_grow(S, show.pop("grow"), i, show.pop("away", 0.0))
        for k, v in show.items():
            set_value(S, k, v, i)
    import seq
    for idb in (S["ctl"], S["cloud"]["root"] if S["cloud"] else None):
        for fc in seq.fcurves(idb) if idb else []:
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"
    return rigs


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "sun.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "FLASH"
    import time
    t0 = time.time()
    scene = e2f.reset(frames=max(2, len(VIEWS[STATE])))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_sun(STATE)
    add_views(S, scene)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in VIEWS[STATE]], f"{time.time() - t0:.0f}s")
