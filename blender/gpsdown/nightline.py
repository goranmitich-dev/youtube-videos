"""GPS Down, set NIGHTLINE (OUTDOORS): the power line over the hills at night, the tall radio mast at dawn, the empty field.

import nightline as NL
    S = NL.build_nightline("LINE")               # LINE (122, 123), MAST (166, 168), STAKES (171): one state to a scene
    cam = seq.shot_cam(scene, shot, NL.view_pose("LINE", "break"), clip=NL.CLIP, push=0.05)      # always clip=NL.CLIP
build_nightline(state, bloom=True, words=True, **start) -> S     sets the world, sun or moon, haze, bounces and bloom. start = first
    values of the controls. words=False leaves the words FAULT LOCATED off the pin.
S["key"](name, [(frame, value), ...], linear=False)   keys a control (Value nodes of the same names in the node group "nightline_ctl")
view_pose(state, name=None), VIEWS, STATES, CLIP, camera(...) -> e2f.Rig. In S for every state: "col", "key", "ctl", "ground"(x, y) -> z.

LINE   the line runs along X; towers 37 high at x = -690, -460, -230, 0, 230, 460, 690 ... 1380 (y 0, bending north after 460).
  The broken span is x 0..230; all its wires hang from both towers to the grass. The pin stands over (115, -1), its point 9 above the ground, 17 high.
  Service road at y = S["road_y"](x), about -21 (+-5), all along. Town round (520, 1180) in the valley. Moonlight from behind the camera's left.
  controls (all start at 1): "pin", "search" searchlight, "head" headlights, "beacon" amber roof lamp, "town" (lights go out one by one toward 0), "stars"
  NL.flicker_out(S, f0, f1, name="pin")       pin, its words and its glow on the grass stutter from f0, dark from f1 on
  NL.drive(S, f0, f1, x0, x1, ease=False)     truck along the road toward +X; 12 m/s = 0.4 m a frame (tested 20 -> 93 over 183 frames)
  NL.sweep(S, f0, f1, ahead=(16, 78), up=(9, 25), period=95)    the searchlight searches along the line ahead of the truck; call AFTER drive()
  NL.aim(S, [(frame, (x, y, z)), ...])        or aim it by hand (world point; z above sea, so add S["ground"](x, y)); NL.place(S, x, frame) = one truck position
  S: "truck" {"root", "axles", "aim", "head", "beam"}, "aim", "pin" (empty), "pin_parts" {"body", "words", "light"}, "break_at", "towers" [(x, y, z)], "town_at"
  views: break (both towers, the gap, pin, road, town behind)   truck (truck x 196, beam up the tower at 230: aim (229, -3, ground+25))
         town (from higher up; truck x 150)   along (up the line from the west; truck x -205)
  The truck stands at x 30 until it is placed or driven; the search point stays where it was last put, so always aim() or sweep().
MAST   mast at the origin, 200 high, red at the bottom and top, seven bands; guys to 78 and 128 m out at 90, 210, 330 degrees; hut at (24, -11), fence 14 x 14.
  controls: "lamps" (red lamps and the hut's door lamp), "waves" 0..1, "phase" in rings (already runs over the whole scene at 0.55 a second)
  NL.run_waves(S, f0, f1, speed=0.55, start=0.0)     rekeys the phase; delete nothing, use the same first and last frame as the scene, or key "phase" yourself
  NL.switch_off(S, frame, dur=8)              waves fade over dur frames, lamps out at frame + 4 (168)
  S: "mast", "guys", "waves" (objects), "top" (0, 0, 200)
  views: wide (from 26 m up, mast right of center, room at the left)   land (from 330 m up, the rings over the country)   base (hut and the mast's foot; no rings to speak of)
  The strongest picture of the rings is "land"; in "wide" they are flat ellipses on the ground.
STAKES the same ground without mast, hut and road: meadow, survey stakes with orange tape at the mast's fence, the hut's corners and the lines to the guy anchors.
  controls: none. The tape already flutters over the whole scene; NL.flutter(S, f0, f1, hz=2.3) rekeys it.
  S: "stakes" [(x, y, turn)], "tapes"         views: row (one stake close at the left, f/4)   wide (stakes small, wide sky)
COST   builds 1-4 s. MAST 2.6 s a frame on the 4090 at full size, 48 samples, first-frame load included; LINE and STAKES not timed there (on the desktop they cost about the same as MAST).
CAUTIONS
  - The .blend files are 16-75 MB: on a slow line build on the pod instead of uploading.
  - Wires and guys are about a pixel wide: judge them at full size, not in a quarter-size previs.
  - Keep LINE cameras south of the line (y < -40) and within x -350..500: grass, scrub and road detail are only there.

Stills:  "$B" -b --factory-startup -P blender/gpsdown/nightline.py -- out/.../LINE.blend --state LINE
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import nightline_parts as N  # noqa: E402
from nightline_parts import LA, LP, P, Y, e2f  # noqa: E402
import pad_fx as FX  # noqa: E402

CLIP = (0.1, 14000.0)
BREAK_X, SPAN = 115.0, 230.0
TOWN = (520.0, 1180.0)

NIGHT_AIR = dict(stops=[(0.0, (0.052, 0.064, 0.100)), (0.10, (0.030, 0.042, 0.076)), (0.38, (0.014, 0.022, 0.048)), (1.0, (0.008, 0.013, 0.032))],
                 sun=(0.0, 68.0), glow=(0.080, 0.043, 0.014), glow_pow=16.0)
DAWN_AIR = dict(LA.DAWN_AIR, sun=(3.2, 30.0), lamp=(10.0, -22.0))
FIELD_AIR = dict(stops=[(0.0, (0.47, 0.50, 0.52)), (0.2, (0.33, 0.42, 0.52)), (1.0, (0.18, 0.30, 0.48))], sun=(27.0, 150.0))


# ----------------------------------------------------------------------------- views

def _look(name, cam, t, lens, fstop=None):
    return (name, tuple(t), math.degrees(math.atan2(-(cam[1] - t[1]), cam[0] - t[0])), math.hypot(cam[0] - t[0], cam[1] - t[1]), cam[2] - t[2], lens, fstop)


def _head(name, cam, heading, pitch, lens, fstop=None, dist=100.0):
    """From where the camera stands and the way it looks (heading: degrees from north toward east; pitch up)."""
    h, p = math.radians(heading), math.radians(pitch)
    return _look(name, cam, (cam[0] + math.sin(h) * dist, cam[1] + math.cos(h) * dist, cam[2] + math.tan(p) * dist), lens, fstop)


def _gz(x, y, up, fn=N.line_ground):
    return (x, y, float(fn(x, y)) + up)


VIEWS = {
    "LINE": [_look("break", _gz(96, -176, 30), _gz(113, 10, 25), 24),
             _look("truck", _gz(166, -47, 2.6), _gz(196, -14, 8.5), 26),
             _head("town", _gz(110, -300, 50), 13, -2.5, 34),
             _look("along", _gz(-330, -62, 5), _gz(-60, 0, 19), 30)],
    "MAST": [_head("wide", _gz(-165, -345, 26, N.flat_ground), 10, 9.5, 24),
             _head("land", _gz(-420, -900, 330, N.flat_ground), 14, -10, 28),
             _head("base", _gz(9, -40, 1.7, N.flat_ground), 4, 20, 20)],
    "STAKES": [_head("row", _gz(1.15, -8.9, 1.12, N.flat_ground), -5, -0.5, 28, 4.0, 3.6),
               _head("wide", _gz(-12, -17, 2.0, N.flat_ground), 48, 0.0, 28)],
}
STATES = list(VIEWS)
START = {"LINE": dict(pin=1.0, search=1.0, head=1.0, beacon=1.0, town=1.0, stars=1.0),
         "MAST": dict(lamps=1.0, waves=1.0, phase=0.0),
         "STAKES": {}}


def view_pose(state, name=None):
    """A view of VIEWS as a seq pose (for seq.shot_cam() or Cam.key()); the state's first view by default."""
    v = next(v for v in VIEWS[state] if name in (None, v[0]))
    return dict(zip(("target", "az", "dist", "height", "lens", "fstop"), v[1:]))


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = P.camera(name, target, az, dist, height, lens, fstop)
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    return rig


# ----------------------------------------------------------------------------- LINE

TOWERS = [(x, float(N.line_y(x))) for x in (-690.0, -460.0, -230.0, 0.0, 230.0, 460.0, 690.0, 920.0, 1150.0, 1380.0)]
ARMS = [(19.5, 5.4), (25.0, 6.4), (30.5, 5.0)]
STRING = 2.7


def _night_sky(scene):
    w = LA._world(scene, NIGHT_AIR)
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    out = next(n for n in nd.n if n.type == "OUTPUT_WORLD")
    sky = bg.inputs["Color"].links[0].from_socket
    d = nd.new("ShaderNodeTexCoord").outputs["Generated"]
    up = nd.math("MAXIMUM", P._sep(nd, d)["Z"], 0.0)
    total = None
    for scale, gain, pw, size in ((120.0, 5.0, 12.0, 0.10), (230.0, 0.55, 3.0, 0.15)):      # the bright ones, the many faint ones
        vo = nd.new("ShaderNodeTexVoronoi", feature="F1", inputs={"Scale": scale})
        nd.l.new(d, vo.inputs["Vector"])
        r = P._sep(nd, vo.outputs["Color"])
        pt = nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", vo.outputs["Distance"], size), clamp=True)
        k = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("POWER", pt, 1.4), nd.math("POWER", r["X"], pw)), gain)
        c = LP.mul(nd, nd.mix(r["Y"], e2f.rgba(0.70, 0.82, 1.0), e2f.rgba(1.0, 0.86, 0.70)), k)
        total = c if total is None else _add(nd, total, c)
    k = nd.math("MULTIPLY", N.smooth(nd, up, 0.01, 0.22), N.ctl(nd, "stars"))
    nd.l.new(_add(nd, sky, LP.mul(nd, total, k)), bg.inputs["Color"])
    b2 = nd.new("ShaderNodeBackground", inputs={"Color": e2f.rgba(0.016, 0.024, 0.046)})      # what lights the ground: even, so no noise
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"], mx.inputs[0])
    nd.l.new(b2.outputs[0], mx.inputs[1])
    nd.l.new(bg.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    w.cycles.sampling_method = "NONE"


def _add(nd, a, b):
    n = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="ADD")
    n.inputs["Factor"].default_value = 1.0
    nd.set(n, "A", a)
    nd.set(n, "B", b)
    return n.outputs["Result"]


def _sun(col, energy, color, angle, elevation, azimuth):
    return LA._sun(col, dict(sun=(elevation, azimuth)), energy, color, angle)


def _wire(g, p, q, sag, r, steps=26):
    p, q = Vector(p), Vector(q)
    g.pipe([p.lerp(q, t / steps) - Vector((0, 0, sag * 4 * (t / steps) * (1 - t / steps))) for t in range(steps + 1)], r, 0, 5)


def _fallen(g, p, sx, run, tail, r, rng):
    """A broken conductor: it hangs steeply from its string at p, meets the ground `run` meters along sx and trails off across the grass."""
    p = Vector(p)
    gx = p.x + sx * run
    zg = float(N.line_ground(gx, p.y)) + 0.10
    pts = []
    for i in range(23):
        t = i / 22
        x = p.x + sx * run * t
        pts.append(Vector((x, p.y, zg + (p.z - zg) * (1 - t) ** 2.3)))
    y, h = p.y, 0.0
    for i in range(1, 15):
        x = gx + sx * tail * i / 14
        h += rng.uniform(-0.22, 0.22)
        y += h * 0.8
        lift = 0.10 + (1.6 * max(0.0, (i - 11) / 3) ** 2 if i > 11 else 0.0)                 # the end curls up off the ground
        pts.append(Vector((x, y, float(N.line_ground(x, y)) + lift)))
    g.pipe(pts, r, 0, 6)


def _line(S, col):
    import yard as YD
    N.sys.path.insert(0, HERE)
    galv, conc = Y.mat_galv("tower_galv", 0.52), Y.mat_conc("tower_concrete")
    wire = e2f.mat_plain("line_wire", (0.52, 0.53, 0.55), rough=0.42, metallic=0.55)
    glass = Y.mat_porcelain("line_glass", (0.36, 0.40, 0.42))
    g = P.Geo()
    YD._tower(g, 0.0, 0.0, 0.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((sx * 3.2, sy * 3.2, -1.2), (0.8, 0.8, 2.4), 1)
    for h, r in ARMS:
        for sd in (-1, 1):
            Y.string(g, (sd * r, 0, h), (sd * r, 0, h - STRING), 2, 0, r=0.17, pitch=0.19)
    src = g.finish("tower_0", col, [galv, conc, glass])
    S["towers"], hang, top = [], [], []
    for i, (x, y) in enumerate(TOWERS):
        o = src if i == 0 else e2f.link(bpy.data.objects.new(f"tower_{i}", src.data), col)
        yaw = math.atan2(float(N.line_y(x + 1) - N.line_y(x - 1)), 2.0) + math.pi / 2
        z = float(min(N.line_ground(x + a, y + b) for a in (-3, 3) for b in (-3, 3)))
        o.location, o.rotation_euler = (x, y, z), (0, 0, yaw)
        S["towers"].append((x, y, z))
        c, s = math.cos(yaw), math.sin(yaw)
        hang.append([Vector((x + sd * r * c, y + sd * r * s, z + h - STRING)) for sd in (1, -1) for h, r in ARMS])
        top.append(Vector((x, y, z + 37)))
    w = P.Geo()
    rng = np.random.default_rng(8)
    for i in range(len(TOWERS) - 1):
        r = 0.062 + 0.016 * min(4, abs(i - 3))                                              # far wires a little thicker, or they would crawl
        if TOWERS[i][0] == 0.0:                                                             # the span that broke
            for k, (p, q) in enumerate(zip(hang[i], hang[i + 1])):
                _fallen(w, p, 1, rng.uniform(26, 44), rng.uniform(16, 30), r, rng)
                _fallen(w, q, -1, rng.uniform(26, 44), rng.uniform(16, 30), r, rng)
            _fallen(w, top[i], 1, 52, 20, r * 0.7, rng)
            _fallen(w, top[i + 1], -1, 47, 14, r * 0.7, rng)
            continue
        for p, q in zip(hang[i], hang[i + 1]):
            _wire(w, p, q, 7.0, r)
        _wire(w, top[i], top[i + 1], 5.0, r * 0.7)
    w.finish("wires", col, [wire], smooth=True, recalc=False)


def _town(S, col):
    """The lit town in the valley: dark blocks with lit windows and rows of streetlights, all plain glowing dots."""
    rng = np.random.default_rng(12)
    cx, cy = TOWN
    mat, nd, out = N.bare("town_dots")
    em = nd.new("ShaderNodeEmission")
    t = LP.attr(nd, "tone")
    nd.set(em, "Color", nd.ramp(t, [(0.0, (1.0, 0.42, 0.10)), (0.45, (1.0, 0.62, 0.26)), (0.75, (1.0, 0.82, 0.58)), (1.0, (0.70, 0.86, 1.0))]))
    # "town" 1..0 puts the dots out one by one (each has its own threshold)
    on = N.smooth(nd, nd.math("SUBTRACT", nd.math("MULTIPLY", N.ctl(nd, "town"), 1.1), LP.attr(nd, "turn")), 0.0, 0.08)
    nd.set(em, "Strength", nd.math("MULTIPLY", LP.attr(nd, "power"), on))
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    ca, sa = math.cos(0.22), math.sin(0.22)
    pts, blocks = [], P.Geo()

    def put(u, v, up, size, tone, power):
        x, y = cx + u * ca - v * sa, cy + u * sa + v * ca
        pts.append((x, y, float(N.line_ground(x, y)) + up, size, tone, power))

    dens = lambda u, v: math.exp(-((u / 520.0) ** 2 + (v / 270.0) ** 2))
    for v in np.arange(-420, 421, 84.0):                                                    # streets
        for u in np.arange(-900, 901, 34.0):
            if rng.random() < dens(u, v) * 1.25 + 0.03:
                put(u + rng.normal(0, 2), v, 8.0, 0.85, rng.uniform(0.10, 0.40), rng.uniform(6.0, 12.0))
    for u in np.arange(-840, 841, 120.0):
        for v in np.arange(-420, 421, 34.0):
            if rng.random() < dens(u, v) * 1.1:
                put(u, v + rng.normal(0, 2), 8.0, 0.85, rng.uniform(0.10, 0.40), rng.uniform(6.0, 12.0))
    for _ in range(1900):                                                                   # houses and shops
        u, v = rng.normal(0, 400), rng.normal(0, 195)
        if abs(((v + 42) % 84) - 42) < 9:
            continue
        d = dens(u, v)
        h = rng.uniform(5, 8) + (rng.uniform(4, 17) if d > 0.62 and rng.random() < 0.5 else 0)
        x, y = cx + u * ca - v * sa, cy + u * sa + v * ca
        w = rng.uniform(8, 15)
        z = float(N.line_ground(x, y))
        blocks.box((x, y, z + h / 2 - 1), (w, rng.uniform(8, 13), h + 2), 0, 0.22)
        for _ in range(rng.integers(1, 4) + int(h > 10) * 6):                               # windows on the side toward the line
            a = rng.uniform(-0.42, 0.42) * w
            pts.append((x + a * ca + 6.6 * sa, y + a * sa - 6.8 * ca, z + rng.uniform(1.5, max(2.0, h - 1.5)), 0.62, rng.uniform(0.35, 0.95), rng.uniform(2.5, 7.0)))
    for _ in range(130):                                                                    # farms and hamlets up the valley
        x, y = rng.uniform(-2600, 3600), rng.uniform(800, 3900)
        for _ in range(rng.integers(1, 6)):
            a, b = x + rng.normal(0, 28), y + rng.normal(0, 28)
            pts.append((a, b, float(N.line_ground(a, b)) + 4, 0.9, rng.uniform(0.2, 0.8), rng.uniform(1.0, 3.0)))
    p = np.array(pts)
    o = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
    f = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
    v = (p[:, None, :3] + o[None] * p[:, None, 3:4]).reshape(-1, 3)
    n = len(p)
    ob = LP.mesh_np("town_lights", v, (f[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3), col, [mat],
                    {"tone": np.repeat(p[:, 4], 6), "power": np.repeat(p[:, 5], 6), "turn": np.repeat(rng.random(n), 6)}, shadow=False)
    N.unseen(ob)
    blocks.finish("town_blocks", col, [e2f.mat_plain("town_wall", (0.10, 0.095, 0.085), rough=0.9)], recalc=False)
    S["town_at"] = (cx, cy, float(N.line_ground(cx, cy)))


def _shapes(rng, n, a, b):
    """Scales for n trees, each wider or taller in its own way."""
    s = rng.uniform(a, b, n)
    return np.stack([s * rng.uniform(0.9, 1.5, n), s * rng.uniform(0.9, 1.5, n), s * rng.uniform(0.75, 1.1, n)], 1)


def _build_line(S, scene, col, words):
    _night_sky(scene)
    N.tint_mats((0.75, 0.85, 0.80))
    xs = LA._axis(-3600, 5200, -150, 420, 1.7, 1.045)
    ys = LA._axis(-1500, 5200, -190, 70, 1.7, 1.045)
    N.terrain(col, "hills", xs, ys, N.line_ground, N.mat_wild())
    _line(S, col)
    _town(S, col)
    rng = np.random.default_rng(3)
    pts = []
    for _ in range(26000):
        x, y = rng.uniform(-1100, 1900), rng.uniform(-420, 1900)
        if abs(y - float(N.line_y(x))) < 34 or (y < 0 and -170 < x < 470) or math.hypot((x - TOWN[0]) / 1.5, y - TOWN[1]) < 330:
            continue
        if float(LP.fbm(x, y, 1 / 150.0, 3, 0.5, 11.0)) > (0.20 if y > 30 else 0.27) and rng.random() < 0.30:
            pts.append((x, y))
    N.trees(col, "woods", pts, N.line_ground, _shapes(rng, len(pts), 0.7, 1.3), leaves=2600, sink=1.6)
    pts = []                                                                                 # low scrub on the near slopes
    for _ in range(5200):
        x, y = rng.uniform(-420, 760), rng.uniform(-420, 60)
        near = min(math.hypot(x - a, y - b) for a, b in ((166, -47), (-330, -62), (96, -176), (110, -300)))
        if abs(y - float(N.road_y(x))) > 7 and near > 17 and float(LP.fbm(x, y, 1 / 60.0, 3, 0.5, 7.0)) > rng.uniform(-0.05, 0.45):
            pts.append((x, y))
    N.trees(col, "scrub", pts, N.line_ground, _shapes(rng, len(pts), 0.10, 0.27), leaves=1500, sink=3.4)
    # rough grass where the cameras come close
    n = 60000
    x = np.concatenate([rng.uniform(120, 262, n), rng.uniform(-40, 130, n // 2)])
    y = np.concatenate([rng.uniform(-52, 16, n), rng.uniform(-150, 12, n // 2)])
    d = np.abs(y - N.road_y(x))
    k = (d > 2.3) | ((d < 0.35) & (rng.random(len(x)) < 0.5))
    k &= LP.fbm(x, y, 1 / 3.5, 2, 0.5, 2.0) > -0.35
    x, y = x[k], y[k]
    Y.tufts(col, x, y, N.line_ground(x, y), "hill_tufts", 4, (0.22, 0.62), 8)
    # moonlight from behind the camera's left shoulder, and a cooler one across the line for the edges
    _sun(col, 3.2, (0.58, 0.74, 1.0), 1.0, 34, 218)
    _sun(col, 0.9, (0.50, 0.68, 1.0), 2.0, 16, 118)
    bz = float(N.line_ground(BREAK_X, 0.0))
    S["break_at"] = (BREAK_X, 0.0, bz)
    p = N.pin(col, (BREAK_X, -1.0, bz + 9.0), yaw=-5.0, h=17.0, words="FAULT LOCATED" if words else None)
    S["pin"], S["pin_parts"] = p["root"], p
    S["truck"] = N.truck(col)
    S["aim"] = S["truck"]["aim"]
    S["ground"] = lambda x, y: float(N.line_ground(x, y))
    S["road_y"] = lambda x: float(N.road_y(x))
    S["_x"] = lambda f: 30.0
    place(S, 30.0)


def place(S, x, frame=None):
    """LINE: put the truck on the service road at x (it heads toward +X); keyed when a frame is given."""
    T, r = S["truck"], S["truck"]["root"]
    y = float(N.road_y(x))
    a, b = x - 1.8, x + 1.8
    za, zb = float(N.line_ground(a, N.road_y(a))), float(N.line_ground(b, N.road_y(b)))
    r.location = (x, y, (za + zb) / 2)
    r.rotation_euler = (0, -math.atan2(zb - za, 3.6), math.atan2(float(N.road_y(b) - N.road_y(a)), 3.6))
    for o, rad in T["axles"]:
        o.rotation_euler = (0, x / rad, 0)
        if frame is not None:
            o.keyframe_insert("rotation_euler", index=1, frame=frame)
    if frame is not None:
        r.keyframe_insert("location", frame=frame)
        r.keyframe_insert("rotation_euler", frame=frame)


def _frames(f0, f1, step):
    return sorted(set(range(int(f0), int(f1), step)) | {int(f1)})


def drive(S, f0, f1, x0, x1, ease=False, step=3):
    """LINE: the truck along the service road from x0 at frame f0 to x1 at f1 (12 m/s looks right; x1 < x0 would be reversing)."""
    import seq

    def at(f):
        t = min(1.0, max(0.0, (f - f0) / max(1, f1 - f0)))
        return x0 + (x1 - x0) * (t * t * (3 - 2 * t) if ease else t)
    fr = _frames(f0, f1, step)
    for f in fr:
        place(S, at(f), f)
    for o in [S["truck"]["root"]] + [a for a, _ in S["truck"]["axles"]]:
        seq.set_linear(o, set(fr))
    S["_x"] = at


def aim(S, pts, linear=False):
    """LINE: the searchlight's target through [(frame, (x, y, z)), ...] in world meters."""
    import seq
    seq.keys(S["aim"], "location", pts, linear)


def sweep(S, f0, f1, ahead=(16.0, 78.0), up=(9.0, 25.0), period=95, step=3, start=0.0):
    """LINE: a searching light: it runs along the wires ahead of the truck and back. Call it after drive()."""
    pts = []
    for f in _frames(f0, f1, step):
        a = 2 * math.pi * ((f - f0) / period + start)
        x = S["_x"](f) + ahead[0] + (ahead[1] - ahead[0]) * (0.5 - 0.5 * math.cos(a))
        z = up[0] + (up[1] - up[0]) * (0.5 + 0.5 * math.sin(a * 0.73 + 0.8))
        y = float(N.line_y(x))
        pts.append((f, (x, y, float(N.line_ground(x, y)) + z)))
    aim(S, pts, True)


def flicker_out(S, f0, f1, name="pin"):
    """The pin (or another control) stutters from f0 and is dark from f1 on."""
    pat = [(0, 1), (0.10, 0.25), (0.16, 0.95), (0.30, 0.85), (0.36, 0.08), (0.46, 0.75), (0.58, 0.60), (0.64, 0.04), (0.76, 0.40), (0.88, 0.0), (1, 0)]
    out = {}
    for t, v in pat:
        out[round(f0 + (f1 - f0) * t)] = float(v)
    S["key"](name, sorted(out.items()), linear=True)


# ----------------------------------------------------------------------------- MAST and STAKES

def _country(col, site):
    xs = LA._axis(-9000, 9000, -160, 160, 4.0, 1.07)
    N.terrain(col, "country", xs, xs, N.flat_ground, N.mat_country(site=site))
    rng = np.random.default_rng(6)
    pts = N.hedges(rng)
    N.trees(col, "hedges", pts, N.flat_ground, _shapes(rng, len(pts), 0.55, 1.15), leaves=2600, sink=2.0)


def _build_mast(S, scene, col, words):
    LA._world(scene, DAWN_AIR)
    N.tint_mats()
    _country(col, True)
    S.update(N.mast(col))
    N.hut(col)
    S["waves"] = N.waves(col, N.flat_ground)
    rng = np.random.default_rng(4)
    x, y = rng.uniform(-28, 44, 26000), rng.uniform(-42, 12, 26000)
    k = (np.abs(y - N.access_y(x)) > 3.4) | (x < 4)
    k &= ~((np.abs(x - 20) < 14.5) & (np.abs(y + 13) < 9.5)) & ~((np.abs(x) < 7.4) & (np.abs(y) < 7.4) & (rng.random(len(x)) < 0.7))
    Y.tufts(col, x[k], y[k], N.flat_ground(x[k], y[k]), "site_tufts", 4, (0.14, 0.42), 9)
    LA._sun(col, DAWN_AIR, 3.6, (1.0, 0.62, 0.36), 1.2)
    S["top"] = (0.0, 0.0, N.MAST_H)
    S["ground"] = lambda x, y: float(N.flat_ground(x, y))


def run_waves(S, f0, f1, speed=0.55, start=0.0):
    """MAST: the rings travel outward over frames f0..f1; speed in rings a second (1 ring = 200 m)."""
    S["key"]("phase", [(f0, start), (f1, start + speed * (f1 - f0) / 30.0)], linear=True)


def switch_off(S, frame, dur=8):
    """MAST: the waves fade over `dur` frames from `frame`, the red lamps go out 3 frames into it."""
    S["key"]("waves", [(frame, 1.0), (frame + dur, 0.0)])
    S["key"]("lamps", [(frame + 2, 1.0), (frame + 4, 0.0)], linear=True)


def _build_stakes(S, scene, col, words):
    P.sky(scene, 27.0, 222.0, 0.090, clouds=0.85, cover=0.44, cloud_lit=(8.6, 8.4, 8.0), cloud_dark=(4.2, 4.6, 5.2), cloud_scale=0.8)
    N.tint_mats((1.42, 1.42, 1.10))
    _country(col, False)
    spots = [(-0.35, -5.6, 0.25)]
    for y in np.arange(4.0, 140.0, 13.0):                                                   # the middle line, north
        spots.append((-0.35, float(y), 0.1))
    for az in (210.0, 330.0):                                                               # the lines to the other two anchors
        for r in np.arange(14.0, 132.0, 13.0):
            spots.append((r * math.cos(math.radians(az)), r * math.sin(math.radians(az)), math.radians(az)))
    for x, y in ((-7, -7), (7, -7), (7, 7), (-7, 7), (15, -17), (29, -17), (29, -7), (15, -7)):       # the mast's fence and the hut
        spots.append((float(x), float(y), 0.4))
    S["tapes"] = N.stakes(col, spots, N.flat_ground)
    S["stakes"] = spots
    g = P.Geo()                                                                             # mason's line between the corners
    z = lambda x, y: float(N.flat_ground(x, y)) + 0.36
    for c in (((-7, -7), (7, -7), (7, 7), (-7, 7)), ((15, -17), (29, -17), (29, -7), (15, -7))):
        for (ax, ay), (bx, by) in zip(c, c[1:] + c[:1]):
            g.hose((ax, ay, z(ax, ay)), (bx, by, z(bx, by)), 0.05, 0.0035, 0, 8, 4)
    g.finish("mason_line", col, [e2f.mat_plain("mason_line", (0.95, 0.10, 0.22), rough=0.6)])
    rng = np.random.default_rng(4)
    m = 90000
    r, a = 62.0 * rng.random(m) ** 0.72, rng.uniform(-0.35 * math.pi, 1.2 * math.pi, m)
    x, y = 1.0 + r * np.cos(a), -9.5 + r * np.sin(a)
    x, y = np.concatenate([x, rng.uniform(-14, 34, 60000)]), np.concatenate([y, rng.uniform(-20, 16, 60000)])
    k = (LP.fbm(x, y, 1 / 2.6, 2, 0.5, 2.0) > -0.75) & (np.hypot(x - 1.15, y + 8.9) > 0.9) & (np.hypot(x + 12, y + 17) > 1.2)
    Y.tufts(col, x[k], y[k], N.flat_ground(x[k], y[k]), "meadow", 4, (0.14, 0.46), 9)
    S["ground"] = lambda x, y: float(N.flat_ground(x, y))
    flutter(S, 0, max(2, scene.frame_end))


def flutter(S, f0, f1, hz=2.3, step=2):
    """STAKES: the flagging tape streams in the wind over frames f0..f1 (already on over the whole scene)."""
    import seq
    for i, o in enumerate(S["tapes"]):
        kb = o.data.shape_keys
        fr = _frames(f0, f1, step)
        for f in fr:
            a = -2 * math.pi * (hz * (1 + 0.07 * i) * (f - f0) / 30.0 + 0.31 * i)
            g = 0.85 + 0.25 * math.sin(0.11 * f + i)                                        # gusts
            for nm, v in (("c", math.cos(a)), ("s", math.sin(a))):
                kb.key_blocks[nm].value = v * g
                kb.key_blocks[nm].keyframe_insert("value", frame=f)
        seq.set_linear(kb, set(fr))


# ----------------------------------------------------------------------------- build

BUILD = {"LINE": _build_line, "MAST": _build_mast, "STAKES": _build_stakes}
HAZE = {"LINE": (NIGHT_AIR, 1 / 5200.0, 60.0), "MAST": (DAWN_AIR, 1 / 9500.0, 250.0), "STAKES": (FIELD_AIR, 1 / 9000.0, 200.0)}


def build_nightline(state="LINE", bloom=True, words=True, **start):
    """See the module docstring."""
    scene = bpy.context.scene
    unknown = set(start) - set(N.CONTROLS)
    if state not in BUILD or unknown:
        raise SystemExit(f"build_nightline: unknown state {state!r} or options {sorted(unknown)}")
    col = e2f.collection("nightline")
    g = N.controls(**dict(START[state], **start))
    S = {"state": state, "col": col, "ctl": g}

    def key(name, pts, linear=False):
        import seq
        s = g.nodes[name].outputs[0]
        for f, v in pts:
            s.default_value = v
            s.keyframe_insert("default_value", frame=f)
        if linear:
            seq.set_linear(g, {round(f) for f, _ in pts}, f'nodes["{name}"]')

    S["key"] = key
    before = set(bpy.data.materials)
    BUILD[state](S, scene, col, words)
    A, dens, near = HAZE[state]
    for m in bpy.data.materials:
        if m not in before and not m.get("nofade") and m.node_tree:
            LA._fade(m, A, dens, near)
    if state == "MAST":
        run_waves(S, 0, max(2, scene.frame_end))
    if bloom:
        FX.bloom(scene, 1.6, 0.20, 0.45)
    c = scene.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 4, 2, 2, 16
    c.sample_clamp_indirect = 2.0
    return S


def add_views(S, scene):
    """One camera per view, one frame each; the moving parts stand where that view wants them."""
    st = S["state"]
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(VIEWS[st]):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    if st == "LINE":
        spots = [(52.0, (108.0, 0.0, 12.0)), (196.0, (229.0, -3.0, 25.0)), (150.0, (210.0, 0.0, 20.0)), (-205.0, (-120.0, 0.0, 22.0))]
        for f, (x, a) in enumerate(spots):
            place(S, x, f)
            e2f.key(S["aim"], "location", f, (a[0], a[1], S["ground"](a[0], a[1]) + a[2]))
        S["key"]("pin", [(0, 1.0), (1, 0.0), (2, 0.0), (3, 0.0)])
        e2f.cut_to(scene, camera("cam_break_off", *VIEWS[st][0][1:]), 4)
        place(S, 78.0, 4)
        e2f.key(S["aim"], "location", 4, (122.0, 0.0, S["ground"](122.0, 0.0) + 3.0))
        S["key"]("pin", [(4, 0.0)])
    if st == "MAST":
        e2f.cut_to(scene, camera("cam_off", *VIEWS[st][0][1:]), 3)
        for c in ("lamps", "waves"):
            S["key"](c, [(0, 1.0), (2, 1.0), (3, 0.0)])


if __name__ == "__main__":
    import time
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "nightline.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "LINE"
    t = time.time()
    scene = e2f.reset(frames={"LINE": 5, "MAST": 4}.get(STATE, 2))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_nightline(STATE)
    add_views(S, scene)
    scene.frame_set(0)
    print(f"BUILT {time.time() - t:.0f}s", sum(len(o.data.polygons) for o in S["col"].objects if o.type == "MESH"), "faces (with copies)")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, "views", [v[0] for v in VIEWS[STATE]])
