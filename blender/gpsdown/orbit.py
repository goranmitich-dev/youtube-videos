"""GPS Down, set SPACE: the Earth and its navigation satellites. The photoreal globe of blender/solarstorm/earth.py
(radius 10, 1 unit = 637 km, north +Z, longitude 0 on +X, east toward +Y) with a constellation at its true distance;
the satellites are drawn far larger than life. Models and materials: orbit_parts.py.

In a chapter (seq.start() has already made the scene):
    import orbit
    C = orbit.build_orbit("GPS")
    cam = seq.shot_cam(scene, shot, orbit.view_pose("GPS", "whole"), orbit.orbit_pose("GPS", "whole", 8), clip=orbit.CLIP)
    orbit.face(C, [(shot.a, cam)])                      only needed for flags and sheets (they turn to the camera)
    orbit.spread(C, C["up"], shot.a + 10, shot.last - 20, orbit.AMBER)

build_orbit(state="GPS", light="DAY", stars=0.8, speed=0.4, start="WHITE", size=1.0, sun=None, t0=0) -> C
    state    "GPS" 31 satellites, 6 rings, 55 degrees, radius 41.7;  "GLONASS" 24, 3 rings, 64.8, 40.0 (seen over Asia);
             "GALILEO" 24, 3 rings, 56, 46.5 (seen over Europe and Africa). Different bodies, wings and ring tints.
    light    "DAY" (the country in view in full light, night at one edge), "DUSK" (the night edge crosses it, city lights on the
             dark part), "NIGHT" (a dark globe with city lights and a thin lit edge);  sun=(lat, lon) overrides
    speed    degrees a second along the rings (0.4 = 9 units in half a minute); start = the state before any key;  size of the satellites
    t0       the frame at which the satellites stand where the VIEWS were composed for (nobody close in front of the lens, C["up"]
             high over Colorado). Give the first frame of the scene's shot: build_orbit("GPS", t0=shot.a). Good for about 15 s after it
    C keys: "sats" [objects], "n", "plane" [ring of each], "rings" (object), "rings_mat", "earth" (earth.py's dict: earth.put,
    set_sun ... work on it), "site" (Vector, Colorado), "up" (index of the satellite high over Colorado at t0), "kind", "viewer"

Frames: every function takes scene frames. Call the functions for one satellite in time order.
STATE  key_state(C, i, frame, state, fade=8)    WHITE healthy, soft white glow; AMBER bad data; GRAY dark, no glow
       all_state(C, frame, state, fade=8)       all_state(C, 0, GRAY, 0) sets a start
       spread(C, i, a, b, state, fade=8, which=None) -> [(index, frame)]     out from satellite i, first at a, last done at b
       one_by_one(C, order, a, b, state, fade=8) -> [(index, frame)]
       pulse(C, i, frame, dur=16)   one flash;    weathered(C, i, v)  0..1 faded and dull
       near_order(C, i, frame=0), ring_order(C, start=0) (round one ring, then the next), above(C, frame=0, min_el=12) (indices seen
       from Colorado, highest first): index lists
BEAM   beam(C, i, on, off=None, rise=10, fall=8) -> object     GPS. Climbs from Colorado from frame `on`, arrives at on + rise; at `off`
       it lets go of the ground and runs out upward. Only satellites in above(C, frame) can be reached without crossing the globe
       beams(C, order, a, b, hold=10, rise=8, state=None, fade=5) -> [(index, arrival frame)]  one after another between a and b;
       a flash on each arrival, and the satellite takes `state`
       site_glow(C, [(frame, 0..1)])   the point of light in Colorado (beam() lights it itself)
FLAGS  flag(C, i, up, down=None);  flags_up(C, a, b, order=None, state=None) / flags_down(...) -> [(index, frame)]: clicks up in 9 frames
       beside the satellite, `state` with it (fade 6)
GHOSTS ghosts(C, a, b, deg=11)  every satellite's copy slides `deg` ahead along its ring (11 = 8 units), a dashed line between;
       ghosts_off(C, a, b) slides them home
PAPER  papers(C, a, b, order=None, dur=12) a sheet drops out under each;  papers_off(C, a, b)
       threads(C, a, b, last)  thin lines run from every satellite (its sheet) down to Colorado from a to b; `last` = last frame shown
       (they follow the satellites until then); the orbit lines dim to 0.35 meanwhile.  threads_off(C, a, b)
PINGS  pings(C, [(frame, 0..1)], which=None)    small rings of signal leaving toward the Earth (amber when the satellite is)
RINGS  rings_level(C, [(frame, v)])             the orbit lines, 1 = as built

VIEWS  GPS: whole (all rings, a slow orbit works), near (Earth large, rings run out of the frame at top and bottom), beam (Colorado
       and satellite C["up"]), edge (in the plane of a ring, a satellite close by), pole (from above the north), title (Earth low,
       the top third empty), end (Earth left, the right upper half empty).  GLONASS, GALILEO: whole, near, edge
       view_pose(state, name=None);  orbit_pose(state, name, degrees): the same view walked `degrees` eastward round the Earth
       sat_pose(C, i, frame, dist=17, x=-0.62, earth_x=0.60, y=0.12, rise=0, lens=35)  a camera `dist` from satellite i, looking past it at
       the Earth: the satellite stands at x, the Earth's middle at earth_x (half frame heights from the middle, 1.78 = the edge), both
       y higher. The satellite moves 0.29 units a second: make the end pose with the shot's last frame.  sat_at(C, i, frame) -> Vector
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))


def _path():
    for d in ("../lib", "../newglenn", "../titan", "../solarstorm", "."):
        p = os.path.abspath(os.path.join(HERE, d))
        if p in sys.path:
            sys.path.remove(p)
        sys.path.insert(0, p)


_path()
import e2f  # noqa: E402
import earth as EA  # noqa: E402
import magneto as MG  # noqa: E402
_path()
import orbit_parts as OP  # noqa: E402

RE, FPS = 10.0, 30.0
CLIP = (0.1, 3000.0)
WHITE, AMBER, GRAY = "WHITE", "AMBER", "GRAY"
LEVELS = {WHITE: (0.0, 1.0), AMBER: (1.0, 1.0), GRAY: (0.0, 0.0)}
COLORADO = (39.0, -104.5)
SITE = EA.latlon(*COLORADO, 0.03)

_JIT = [0, 4, -5, 7, -3, 6, 2, -6]
KINDS = {
    # radius, inclination, first node, slots per ring, phase of each ring's first satellite, ring tint
    "GPS": dict(r=41.7, inc=55.0, node=-148.6, slots=[(0, 78, 142, 214, 262, 311), (22, 96, 160, 238, 305), (5, 70, 148, 226, 290), (34, 104, 178, 246, 322), (12, 88, 155, 232, 300), (46, 118, 190, 262, 334)], phase=[63.2] * 6, ring=(0.42, 0.68, 1.0)),
    "GLONASS": dict(r=40.0, inc=64.8, node=20.0, slots=[tuple(range(0, 360, 45))] * 3, phase=[8, 23, 38], ring=(0.74, 0.86, 0.94)),
    "GALILEO": dict(r=46.5, inc=56.0, node=-35.0, slots=[tuple(range(0, 360, 45))] * 3, phase=[4, 19, 34], ring=(0.52, 0.84, 0.82)),
}
EDGE = {"GLONASS": 19, "GALILEO": 19}
LOOK_LON = {"GPS": -95.0, "GLONASS": 82.0, "GALILEO": 30.0}
# the point under the Sun: latitude, degrees east of the longitude in view
LIGHT = {"DAY": (12.0, 44.0), "DUSK": (6.0, -78.0), "NIGHT": (-14.0, 158.0)}
STATES = list(KINDS)


# ----------------------------------------------------------------------------- where things are


def _ring_frame(kind, k):
    K = KINDS[kind]
    n = len(K["slots"])
    a, b = math.radians(K["node"] + 360.0 / n * k), math.radians(K["inc"])
    P = Vector((math.cos(a), math.sin(a), 0))
    Q = Vector((-math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)))
    return Matrix((P, Q, P.cross(Q))).transposed()


def _table(kind):
    """[(ring, angle at frame 0 in degrees)] of every satellite."""
    K = KINDS[kind]
    return [(k, K["phase"][k] + s) for k, row in enumerate(K["slots"]) for s in row]


def _at(kind, i, frame=0, speed=0.4, r=None):
    """`frame` counted from t0 here."""
    k, u = _table(kind)[i]
    a = math.radians(u + speed * frame / FPS)
    return _ring_frame(kind, k) @ (Vector((math.cos(a), math.sin(a), 0)) * (r or KINDS[kind]["r"]))


def sat_at(C, i, frame=None):
    return _at(C["kind"], i, 0 if frame is None else frame - C["t0"], C["speed"])


def _pose(at, target, lens=35, fstop=None):
    d = Vector(at) - Vector(target)
    return dict(target=tuple(target), az=math.degrees(math.atan2(-d.y, d.x)), dist=math.hypot(d.x, d.y), height=d.z, lens=lens, fstop=fstop)


def _beside(p, dist=17.0, x=-0.62, earth_x=0.60, y=0.12, rise=0.0, lens=35, fstop=None):
    """A camera `dist` from a satellite at p, on the side away from the Earth: the satellite at x, the Earth at earth_x (in half
    frame heights from the middle: 1.78 is the edge), both raised by y; rise = degrees the camera stands above the satellite."""
    k = 10.125 / lens
    u = p.normalized()
    side = Vector((0, 0, 1)).cross(u).normalized() * (1 if earth_x > x else -1)
    out = (u * math.cos(math.radians(rise)) + u.cross(Vector((0, 0, 1)).cross(u).normalized()) * math.sin(math.radians(rise))).normalized()
    want = abs(math.atan(earth_x * k) - math.atan(x * k))
    lo, hi = 0.0, math.radians(85)
    for _ in range(40):
        f = (lo + hi) / 2
        at = p + (out * math.cos(f) + side * math.sin(f)) * dist
        if (p - at).angle(-at) < want:
            lo = f
        else:
            hi = f
    a, b = (p - at).normalized(), (-at).normalized()
    t = abs(math.atan(x * k)) / want
    d = (a * (1 - t) + b * t).normalized() if x * earth_x < 0 else a
    tgt = at + d * dist
    r = d.cross(Vector((0, 0, 1))).normalized()
    return _pose(at, tgt - r.cross(d) * (y * k * dist), lens, fstop)


def sat_pose(C, i, frame=None, **kw):
    return _beside(sat_at(C, i, frame), **kw)


def _screen(lat, lon, dist, lens, right=0.0, up=0.0):
    """Above (lat, lon), with the Earth moved off the middle: the camera looks `right`, `up` units beside the center."""
    at = EA.latlon(lat, lon, dist - RE)
    f = -at.normalized()
    r = f.cross(Vector((0, 0, 1))).normalized()
    tgt = r * right + r.cross(f) * up
    return _pose(at + tgt * 0.35, tgt, lens)


UP = 0                                                    # GPS: ring 0's first satellite stands over 47 N 100 W at frame 0


def _views():
    V = {"GPS": [("whole", _screen(12, -92, 150, 35, 0, -1.5)), ("near", _screen(25, -88, 88, 35, 0, -2.0))]}
    mid = (SITE + _at("GPS", UP)) * 0.55 - Vector((0, 0, 3.5))
    V["GPS"] += [("beam", _pose(EA.latlon(12, -48, 94), mid, 35)),
                 ("edge", _beside(_at("GPS", 22))),
                 ("pole", _pose(EA.latlon(78, -98, 140), (0, 0, 0), 35)),
                 ("title", _screen(16, -65, 66, 32, 0, 11.0)),
                 ("end", _screen(8, -72, 108, 35, 34.0, 3.0))]
    for kind, lat in (("GLONASS", 24), ("GALILEO", 18)):
        L = LOOK_LON[kind]
        V[kind] = [("whole", _screen(lat, L, 146 if kind == "GLONASS" else 160, 35, 0, -1.5)), ("near", _screen(lat, L, 88, 35, 0, -2.0)), ("edge", _beside(_at(kind, EDGE[kind])))]
    return V


VIEWS = _views()


def view_pose(state, name=None):
    return dict(next(p for n, p in VIEWS[state] if name in (None, n)))


def orbit_pose(state, name, degrees):
    p = view_pose(state, name)
    a = math.radians(degrees)
    x, y, z = p["target"]
    p["target"] = (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
    p["az"] -= degrees
    return p


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = MG.camera(name, target, az, dist, height, lens, fstop)
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    return rig


# ----------------------------------------------------------------------------- building


def _linear(idblock):
    for fc in MG._curves(idblock):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def _constellation(C, start, size, sun):
    kind, K, col = C["kind"], KINDS[C["kind"]], C["col"]
    C["spins"], C["sats"], C["plane"], C["angle"], C["log"], loops = [], [], [], [], [], []
    t = np.radians(np.linspace(0, 360, 361))
    for k in range(len(K["slots"])):
        R = _ring_frame(kind, k)
        base = e2f.empty(f"ring_{k}", col=col)
        base.rotation_euler = R.to_euler()
        spin = e2f.empty(f"ring_{k}_spin", col=col)
        spin.parent = base
        for f in (0, 60000):
            e2f.key(spin, "rotation_euler", f, math.radians(C["speed"] * (f - C["t0"]) / FPS), 2)
        _linear(spin)
        C["spins"].append(spin)
        loops.append(np.stack([np.cos(t), np.sin(t), 0 * t], 1) @ np.array(R.transposed()) * K["r"])
    s = Vector(sun).normalized()
    see = EA.sun_vector(15, LOOK_LON[kind])
    if s.dot(see) < 0.6:                                  # DUSK, NIGHT: the wings turn half way to the viewer, or they are seen edge-on
        s = (s + see * 1.3).normalized()
    a0, o0 = LEVELS[start]
    for i, (k, u) in enumerate(_table(kind)):
        R = _ring_frame(kind, k)
        z = _at(kind, i).normalized()
        y = z.cross(s)                                    # the wing axis: square to the Sun, as the real ones steer
        y = y.normalized() if y.length > 0.05 else R.col[2].copy()
        if y.dot(R.col[2]) < 0:
            y = -y
        x = y.cross(z)
        me = OP.sat_mesh(f"nav_sat_{i}", kind, math.atan2(s.dot(x), s.dot(z)))
        ob = e2f.link(bpy.data.objects.new(f"nav_sat_{i}", me), col)
        ob.parent = C["spins"][k]
        local = R.transposed() @ Matrix((x, y, z)).transposed()
        ob.matrix_local = Matrix.LocRotScale(R.transposed() @ _at(kind, i), local, Vector((size,) * 3))
        ob.color = (a0, o0, 0.0, 0.0)
        C["sats"].append(ob), C["plane"].append(k), C["angle"].append(u), C["log"].append({0: [(-1e9, a0)], 1: [(-1e9, o0)]})
    C["n"] = len(C["sats"])
    m = OP.ring_material("nav_rings", K["ring"], 0.42, (K["r"] * 1.2, K["r"] * 4.6, 0.45))
    C["rings_mat"], C["rings_base"] = m, 0.42
    C["rings"] = MG.lines("nav_rings", np.stack(loops), OP.RING_R, m, col, seed=np.full(len(loops), 0.1), sides=8)


def build_orbit(state="GPS", light="DAY", stars=0.8, speed=0.4, start=WHITE, size=1.0, sun=None, t0=0):
    scene = bpy.context.scene
    col = e2f.collection("orbit_set")
    la, dl = LIGHT[light]
    sun = sun or (la, LOOK_LON[state] + dl)
    E = EA.build_earth("DAY_EAST" if light == "DAY" else "NIGHT_NA", col=col, sun=sun, aurora=False, stars=stars)
    C = {"kind": state, "state": state, "col": col, "earth": E, "speed": speed, "size": size, "t0": t0, "site": SITE.copy(), "up": UP, "extras": {}}
    _constellation(C, start, size, E["sun_dir"])
    v = view_pose(state)
    C["viewer"] = e2f.empty("nav_viewer", col=col)
    a = math.radians(-v["az"])
    C["viewer"].location = Vector(v["target"]) + Vector((v["dist"] * math.cos(a), v["dist"] * math.sin(a), v["height"]))
    scene.cycles.transparent_max_bounces = max(scene.cycles.transparent_max_bounces, 48)      # lines, beams and halos are see-through layers
    return C


# ----------------------------------------------------------------------------- states


def _chan(ob, ch, frame, v):
    ob.color[ch] = v
    ob.keyframe_insert("color", index=ch, frame=frame)


def _now(log, frame):
    """The value a channel has at `frame`, from the keys so far (eased the way Blender eases them, near enough)."""
    prev = log[0]
    for p in log[1:]:
        if p[0] > frame:
            if prev[0] < 0 and prev[0] < -1e8:
                return prev[1]
            t = (frame - prev[0]) / (p[0] - prev[0])
            return prev[1] + (p[1] - prev[1]) * t * t * (3 - 2 * t)
        prev = p
    return prev[1]


def key_state(C, i, frame, state, fade=8):
    ob, frame = C["sats"][i], int(round(frame))
    for ch, v in enumerate(LEVELS[state]):
        log = C["log"][i][ch]
        v0 = _now(log, frame)
        if fade > 0:
            _chan(ob, ch, frame, v0)
            _chan(ob, ch, frame + fade, v)
            log += [(frame, v0), (frame + fade, v)]
        else:
            _chan(ob, ch, frame - 1, v0)
            _chan(ob, ch, frame, v)
            log += [(frame - 1, v0), (frame, v)]
        log.sort(key=lambda p: p[0])


def all_state(C, frame, state, fade=8):
    for i in range(C["n"]):
        key_state(C, i, frame, state, fade)


def pulse(C, i, frame, dur=16, level=1.0):
    ob = C["sats"][i]
    for f, v in ((frame - 1, 0.0), (frame + 2, level), (frame + dur, 0.0)):
        _chan(ob, 2, int(round(f)), v)


def weathered(C, i, v):
    C["sats"][i].color[3] = v


def near_order(C, i, frame=None):
    p = sat_at(C, i, frame).normalized()
    return sorted(range(C["n"]), key=lambda j: -p.dot(sat_at(C, j, frame).normalized()))


def ring_order(C, start=0):
    k0, a0 = C["plane"][start], C["angle"][start]
    n = len(C["spins"])
    return sorted(range(C["n"]), key=lambda j: ((C["plane"][j] - k0) % n, (C["angle"][j] - a0 + 1e-6) % 360))


def above(C, frame=None, min_el=12.0):
    u = SITE.normalized()
    el = {j: math.degrees(math.asin((sat_at(C, j, frame) - SITE).normalized().dot(u))) for j in range(C["n"])}
    return sorted((j for j in el if el[j] >= min_el), key=lambda j: -el[j])


def _times(n, a, b, tail):
    """n start frames from a so that the last one is done (tail frames later) at b."""
    last = max(a, b - tail)
    return [int(round(a + (last - a) * k / max(1, n - 1))) for k in range(n)]


def one_by_one(C, order, a, b, state, fade=8):
    out = list(zip(order, _times(len(order), a, b, fade)))
    for i, f in out:
        key_state(C, i, f, state, fade)
    return out


def spread(C, i, a, b, state, fade=8, which=None):
    order = [j for j in near_order(C, i, a) if which is None or j in which]
    return one_by_one(C, order, a, b, state, fade)


def rings_level(C, pts):
    MG._pts(C["rings_mat"].node_tree.nodes["level"].outputs[0], [(f, v * C["rings_base"]) for f, v in pts])


# ----------------------------------------------------------------------------- the beam


def _site(C):
    X = C["extras"]
    if "site" not in X:
        m, nd, em = MG.light_material("nav_site")
        lev = OP._state(nd)[2]
        c = MG._facing(nd)
        nd.set(em, "Color", (*OP.BEAM_C, 1))
        nd.set(em, "Strength", MG._mul(nd, nd.math("ADD", nd.math("MULTIPLY", nd.math("POWER", c, 3.0), 0.35), nd.math("MULTIPLY", nd.math("POWER", c, 40.0), 2.2)), lev, MG._front_only(nd)))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.55, location=SITE)
        o = bpy.context.object
        for c_ in list(o.users_collection):
            c_.objects.unlink(o)
        C["col"].objects.link(o)
        o.name = "nav_site"
        o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        o.data.materials.append(m)
        o.color = (0, 0, 0, 0)
        X["site"] = MG.ghost(o)
    return X["site"]


def site_glow(C, pts):
    o = _site(C)
    for f, v in pts:
        _chan(o, 2, f, v)


def beam(C, i, on, off=None, rise=10, fall=8, glow=True):
    X = C["extras"]
    if "beam_mesh" not in X:
        X["beam_mesh"] = OP.beam_mesh(OP.beam_material(units=C["sats"][i].parent and KINDS[C["kind"]]["r"] - RE))
    o = MG.ghost(e2f.link(bpy.data.objects.new(f"nav_beam_{i}_{on}", X["beam_mesh"]), C["col"]))
    o.location = SITE
    con = o.constraints.new("STRETCH_TO")
    con.target, con.rest_length, con.volume, con.keep_axis = C["sats"][i], 1.0, "NO_VOLUME", "SWING_Y"
    o.color = (0, 0, 1, 1)
    _chan(o, 0, on, 0.0), _chan(o, 0, on + rise, 1.0)
    if off is not None:
        _chan(o, 1, off, 0.0), _chan(o, 1, off + fall, 1.0)
    e2f.visible(o, on if on > 0 else None, None if off is None else off + fall + 1)
    if glow:
        s = _site(C)
        if not MG._curves(s):
            site_glow(C, [(on - 3, 0.0)])
        site_glow(C, [(on + 1, 1.0)] + ([] if off is None else [(off + 2, 0.75)]))
    return o


def beams(C, order, a, b, hold=10, rise=8, state=None, fade=5):
    out = []
    for i, f in zip(order, _times(len(order), a, b, rise + fade)):
        beam(C, i, f, f + rise + hold, rise, rise)
        pulse(C, i, f + rise)
        if state:
            key_state(C, i, f + rise, state, fade)
        out.append((i, f + rise))
    return out


# ----------------------------------------------------------------------------- flags, sheets: they stand upright, facing the camera


def face(C, cams):
    """cams: a camera (seq.Cam, e2f.Rig or object) or [(frame, camera), ...] in time order: flags and sheets turn to it."""
    if not isinstance(cams, (list, tuple)):
        cams = [(0, cams)]
    v = C["viewer"]
    for k, (f, c) in enumerate(cams):
        c = getattr(c, "rig", c)
        c = getattr(c, "cam", c)
        con = v.constraints.new("COPY_LOCATION")
        con.target = c
        con.name = f"cam_{len(v.constraints)}"
        if len(cams) > 1:
            pts = [(f - 1, 0.0), (f, 1.0)] if k else [(f, 1.0)]
            if k + 1 < len(cams):
                pts += [(cams[k + 1][0], 0.0)]
            for fr, x in pts:
                con.influence = x
                con.keyframe_insert("influence", frame=fr)
    for fc in MG._curves(v):
        for q in fc.keyframe_points:
            q.interpolation = "CONSTANT"


def _holder(C, name, i):
    h = e2f.empty(f"{name}_{i}", col=C["col"])
    c = h.constraints.new("COPY_LOCATION")
    c.target = C["sats"][i]
    c = h.constraints.new("LOCKED_TRACK")
    c.target, c.track_axis, c.lock_axis = C["viewer"], "TRACK_NEGATIVE_Y", "LOCK_Z"
    return h


FLAG_DOWN = 1.95


def flag(C, i, up, down=None):
    X = C["extras"].setdefault("flags", {})
    if "flag_mesh" not in C["extras"]:
        C["extras"]["flag_mesh"] = OP.flag_mesh()
    if i not in X:
        h = _holder(C, "nav_flag", i)
        o = e2f.link(bpy.data.objects.new(f"nav_flag_{i}_cloth", C["extras"]["flag_mesh"]), C["col"])
        o.parent, o.location = h, (0.55, -0.15, 0.55)
        o.rotation_euler = (0, FLAG_DOWN, 0)
        o.visible_shadow = False
        X[i] = o
        e2f.visible(o, None if up is None else up, None)
        if up is None:                                    # already standing when the shot begins
            o.rotation_euler = (0, 0, 0)
    o = X[i]
    s = C["size"]
    if up is not None:
        for f, r, z in ((up, FLAG_DOWN, 0.3), (up + 4, -0.20, 1.0), (up + 7, 0.07, 1.0), (up + 9, 0.0, 1.0)):
            e2f.key(o, "rotation_euler", f, r, 1), e2f.key(o, "scale", f, (z * s,) * 3)
    if down is not None:
        for f, r, z in ((down, 0.0, 1.0), (down + 2, -0.10, 1.0), (down + 8, FLAG_DOWN, 0.3)):
            e2f.key(o, "rotation_euler", f, r, 1), e2f.key(o, "scale", f, (z * s,) * 3)
        for p in ("hide_render", "hide_viewport"):
            e2f.key(o, p, down + 8, False), e2f.key(o, p, down + 9, True)
    return o


def flags_up(C, a, b, order=None, state=None):
    order = ring_order(C) if order is None else order
    out = list(zip(order, _times(len(order), a, b, 9)))
    for i, f in out:
        flag(C, i, f)
        if state:
            key_state(C, i, f, state, 6)
    return out


def flags_down(C, a, b, order=None, state=None):
    order = ring_order(C) if order is None else order
    out = list(zip(order, _times(len(order), a, b, 9)))
    for i, f in out:
        flag(C, i, None, f)
        if state:
            key_state(C, i, f, state, 6)
    return out


def papers(C, a, b, order=None, dur=12):
    X = C["extras"].setdefault("papers", {})
    order = near_order(C, C["up"]) if order is None else order
    if "paper_mesh" not in C["extras"]:
        C["extras"]["paper_mesh"] = OP.paper_mesh()
    s, out = C["size"], list(zip(order, _times(len(order), a, b, dur)))
    for i, f in out:
        h = _holder(C, "nav_paper", i)
        o = e2f.link(bpy.data.objects.new(f"nav_paper_{i}_sheet", C["extras"]["paper_mesh"]), C["col"])
        o.parent, o.visible_shadow = h, False
        for g, z, k, r in ((f, -0.4, 0.05, 0.0), (f + int(dur * .7), -2.15, 1.0, 0.10), (f + dur, -1.95, 1.0, -0.06), (f + dur + 14, -1.95, 1.0, 0.03), (f + dur + 34, -1.95, 1.0, 0.0)):
            e2f.key(o, "location", g, (0, -0.2, z * s)), e2f.key(o, "scale", g, (k * s,) * 3), e2f.key(o, "rotation_euler", g, r, 1)
        e2f.visible(o, f, None)
        X[i] = o
    return out


def papers_off(C, a, b):
    X = C["extras"].get("papers", {})
    for (i, o), f in zip(X.items(), _times(len(X), a, b, 8)):
        e2f.key(o, "scale", f, (C["size"],) * 3), e2f.key(o, "scale", f + 8, (0.01,) * 3)
        for p in ("hide_render", "hide_viewport"):
            e2f.key(o, p, f + 8, False), e2f.key(o, p, f + 9, True)


def _thread_path(p, n=110):
    """From a satellite's sheet down to Colorado: it swings round the globe while still high and comes down from above."""
    u0, u1 = p.normalized(), SITE.normalized()
    ang = u0.angle(u1)
    ax = u0.cross(u1).normalized() if ang < 3.1 else Vector((0, 0, 1))
    r0 = p.length
    out = []
    for t in np.linspace(0, 1, n):
        turn = 1 - (1 - t) ** 2.4
        r = RE + 0.05 + (r0 - RE) * (1 - t) ** 1.25
        v = Matrix.Rotation(ang * turn, 3, ax) @ u0 * r
        if t < 0.22:
            q = t / 0.22
            v = v + Vector((0, 0, -3.4 * (1 - q * q * (3 - 2 * q))))      # from the sheet, which hangs below the satellite
        out.append(v)
    return out


def threads(C, a, b, last=None):
    last = last or b + 90
    P0, P1 = ([_thread_path(sat_at(C, i, f)) for i in range(C["n"])] for f in (a, last))
    m = MG.line_material("nav_threads", (1.0, 0.80, 0.46), level=0.42, beads=1.0, spacing=9.0, speed=11.0, toward=1, sharp=14.0, even=True)
    o = MG.lines("nav_threads", P0, 0.06, m, C["col"], sides=6, shapes={"last": P1})
    k = o.data.shape_keys.key_blocks["last"]
    for f, v in ((a, 0.0), (last, 1.0)):
        k.value = v
        k.keyframe_insert("value", frame=f)
    _linear(o.data.shape_keys)
    MG._pts(m.node_tree.nodes["reveal"].outputs[0], [(a, 0.0), (b, 1.0)])
    e2f.visible(o, a if a > 0 else None, last + 1)
    site_glow(C, [(b - 8, 0.0), (b, 1.0)])
    rings_level(C, [(a, 1.0), (b, 0.35)])                 # the orbit lines step back, or the picture is a tangle
    C["extras"]["threads"] = o
    C["extras"]["threads_mat"] = m
    return o


def threads_off(C, a, b):
    MG._pts(C["extras"]["threads_mat"].node_tree.nodes["hide"].outputs[0], [(a, 0.0), (b, 1.0)])
    rings_level(C, [(a, 0.35), (b, 1.0)])


# ----------------------------------------------------------------------------- ghosts and pings


def ghosts(C, a, b, deg=11.0, which=None):
    X = C["extras"]
    if "ghost_pivots" not in X:
        K, kind = KINDS[C["kind"]], C["kind"]
        gm, dm = OP.ghost_material(), OP.dash_material()
        X["ghost_mat"], X["dash_mat"], X["ghost_pivots"], X["ghost_deg"] = gm, dm, [], deg
        for k, spin in enumerate(C["spins"]):
            piv = e2f.empty(f"nav_ghosts_{k}", col=C["col"])
            piv.parent = spin
            X["ghost_pivots"].append(piv)
            mine = [i for i in range(C["n"]) if C["plane"][i] == k and (which is None or i in which)]
            if not mine:
                continue
            arcs = []
            for i in mine:
                src = C["sats"][i]
                me = src.data.copy()
                hal = [p.index for p in me.polygons if p.material_index == OP.HALO]
                import bmesh
                bm = bmesh.new()
                bm.from_mesh(me)
                bm.faces.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[bm.faces[j] for j in hal], context="FACES")
                bm.to_mesh(me)
                bm.free()
                me.materials.clear()
                me.materials.append(gm)
                me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
                g = MG.ghost(e2f.link(bpy.data.objects.new(f"nav_ghost_{i}", me), C["col"]))
                g.parent, g.matrix_basis = piv, src.matrix_basis.copy()     # (matrix_local is stale until the scene updates)
                t = np.radians(np.linspace(C["angle"][i], C["angle"][i] + deg, 48))
                arcs.append(np.stack([np.cos(t), np.sin(t), 0 * t], 1) * K["r"])
            o = MG.lines(f"nav_dash_{k}", np.stack(arcs), 0.13, dm, C["col"], parent=spin, sides=8)
            e2f.visible(o, a if a > 0 else None, None)
    for piv in X["ghost_pivots"]:
        e2f.key(piv, "rotation_euler", a, 0.0, 2), e2f.key(piv, "rotation_euler", b, math.radians(X["ghost_deg"]), 2)
    MG._pts(X["ghost_mat"].node_tree.nodes["level"].outputs[0], [(a, 0.0), (a + max(2, (b - a) // 4), 1.0)])
    MG._pts(X["dash_mat"].node_tree.nodes["reveal"].outputs[0], [(a, 0.0), (b, 1.0)])


def ghosts_off(C, a, b):
    X = C["extras"]
    for piv in X["ghost_pivots"]:
        e2f.key(piv, "rotation_euler", a, math.radians(X["ghost_deg"]), 2), e2f.key(piv, "rotation_euler", b, 0.0, 2)
    MG._pts(X["ghost_mat"].node_tree.nodes["level"].outputs[0], [(b - max(2, (b - a) // 4), 1.0), (b, 0.0)])
    MG._pts(X["dash_mat"].node_tree.nodes["reveal"].outputs[0], [(a, 1.0), (b, 0.0)])


def pings(C, pts, which=None):
    X = C["extras"].setdefault("pings", {})
    if "ping_mesh" not in C["extras"]:
        C["extras"]["ping_mesh"] = OP.ping_mesh(OP.ping_material())
    for i in (range(C["n"]) if which is None else which):
        if i not in X:
            o = MG.ghost(e2f.link(bpy.data.objects.new(f"nav_ping_{i}", C["extras"]["ping_mesh"]), C["col"]))
            o.parent = C["sats"][i]
            o.color = (0, 0, 0, 0)
            d = o.driver_add("color", 0).driver            # amber when its satellite is
            d.type = "SUM"
            v = d.variables.new()
            v.targets[0].id, v.targets[0].data_path = C["sats"][i], "color[0]"
            X[i] = o
        for f, v in pts:
            _chan(X[i], 2, f, v)


# ----------------------------------------------------------------------------- stills for the set sheet


def add_views(C, scene):
    """GPS (18 frames 40 apart, so that nothing overlaps in time): see DEMO. GLONASS, GALILEO likewise."""
    kind, cams, frames = C["kind"], [], []

    def shot(view, pose=None):
        f = 40 * len(frames)
        p = pose or view_pose(kind, view)
        r = camera(f"cam_{f}_{view}", **p)
        e2f.cut_to(scene, r, f - 20 if f else 0)
        cams.append((max(0, f - 20), r)), frames.append(f)
        return f

    everyone = list(range(C["n"]))
    if kind == "GPS":
        shot("whole"), shot("near")
        f = shot("beam")
        beam(C, C["up"], f - 14, f + 5, 10), pulse(C, C["up"], f - 5)
        shot("edge"), shot("pole"), shot("title"), shot("end")
        f = shot("whole")
        spread(C, C["up"], f - 18, f + 18, AMBER)                                          # half amber
        f = shot("near")
        pings(C, [(f - 20, 0.0), (f - 12, 1.0), (f + 12, 1.0), (f + 18, 0.0)])
        f = shot("whole")
        flags_up(C, f - 18, f + 18, state=GRAY)                                            # half flagged
        shot("near")
        f = shot("beam")
        beams(C, above(C, f)[:6], f - 18, f + 14, hold=5, state=WHITE)
        f = shot("whole")
        spread(C, C["up"], f - 18, f + 6, WHITE, 4)
        flags_down(C, f - 10, f + 18)
        f = shot("whole")
        papers(C, f - 19, f - 5, dur=5)
        f = shot("near")
        threads(C, f - 18, f - 2, f + 14)
        f = shot("sat", sat_pose(C, 10, 40 * len(frames), rise=12))
        papers_off(C, f - 19, f - 11)
        shot("sat", sat_pose(C, 0, 40 * len(frames), dist=11, x=0.7, earth_x=-0.75))
        rings_level(C, [(f + 1, 0.35), (f + 6, 1.0)])
    else:
        shot("whole"), shot("near"), shot("edge")
        f = shot("whole")
        all_state(C, f - 10, AMBER if kind == "GLONASS" else GRAY)
        f = shot("near")
        if kind == "GLONASS":
            ghosts(C, f - 18, f - 2)
            shot("whole")
    face(C, cams)
    print("FRAMES", ",".join(map(str, frames)))
    return frames


if __name__ == "__main__":
    import time
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "orbit.blend")
    opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    t0 = time.time()
    scene = e2f.reset(frames=800)
    e2f.cycles(scene, samples=48, threshold=0.03)
    C = build_orbit(opt("--state", "GPS"), light=opt("--light", "DAY"))
    add_views(C, scene)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, f"built in {time.time() - t0:.0f}s")
