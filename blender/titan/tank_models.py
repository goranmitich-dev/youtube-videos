"""Titan (video 15, photoreal remake): the small models that stand on New Glenn's model table, apart from the
water column (that is tank.py, which also re-exports everything here: chapter files need only `import tank`).

Every model is a function that builds under one root empty (move, turn, scale or hide that) and returns a dict with
"root" and the parts a shot may animate. Sizes are real meters on the table top (z = 0); fronts face -Y (the camera).
Nothing here has people, logos, company or ship names, or flags.

Animated parts: functions set_*(dict, ..., frame=None) set a state and, with a frame, key it. Glows and fades are
Value nodes (key them with these functions or with seq.val_keys(mat, name, [(frame, v), ...])).

mini_sub(col, loc=(0,0,0), yaw=0, parent=None, name="mini", size=1.0, lamp=1.0, outline=False)
    The tiny white Titan, 56 mm long at size 1, nose +X, origin at the hull's middle (underside of the skids 17 mm
    below, top of the hump 17 mm above). dict(root, solid=[objects], solid_mats, ghost=[objects], ghost_mat,
    lamp_mat). set_mini(d, solid=None, ghost=None, lamp=None, frame=None): solid 0..1 (Value "solid" in each solid
    material), ghost 0..1 (Value "ghost" in the wire outline's material), lamp 0..1 (Value "lamp").

pressure(col, loc, yaw=0, name="pressure", tags=True, arrows=True)
    The one-inch steel cube on a plate under a platen with calibrated weights on guide posts, and a dial gauge to
    its right. dict(root, cube, weights=[roots, bottom first], arrows=[4 roots], gauge, tags=[...]).
    set_gauge(d, psi, frame=None): needle 0..5500 psi.  set_arrows(d, t, frame=None): 0 = drawn back, 1 = at the cube.
thumb_truck(col, loc, yaw=0, name="thumb", tags=True)
    A 12 x 15 mm oval pad on a post, a generic pickup above it on a cord from a brass hoist.
    dict(root, truck, cord, pad, tag). set_truck(d, t, frame=None): 0 = lifted 55 mm, 1 = resting on the pad.
sub_row(col, loc, name="subs", spacing=0.102, tags=True)
    Nine generic research submersibles on bases ("≥ 4,000 m" on each). dict(root, subs=[9 roots],
    stamps=[9 roots: CLASSED / MILITARY STANDARD], seats=[9 roots: empty seat and "0"]). x = (i-4)*spacing.
    Stamps and seats are built visible; hide or pop them in the chapter (seq.visible / seq.pop on the root).
race_car(col, loc, yaw=0, name="car") -> dict(root); fishing_rod(col, loc, yaw=0, name="rod") -> dict(root)
sport_pair(col, loc, name="sport", tags=True) -> dict(root, car, rod, tags): both, with "RACE CARS"/"FISHING RODS"
scale_hulls(col, loc, name="hulls", tags=True)
    Stands MODEL 1, MODEL 2 (carbon cylinders with end domes) and an empty third with a dashed outline and
    "NEVER BUILT". dict(root, hulls=[2 roots], wrinkles=[objects on MODEL 1], dashes=root, never=tag root).
    set_wrinkles(d, t, frame=None): 0..1 (Value "alpha").
transport(col, loc, name="transport", tags=True)
    Two sea bases side by side (x = -0.17 / +0.17): the sub in a cradle on the ship's deck; the sub on a platform
    towed behind. dict(root, deck=dict, tow=dict, tags). Each holds ship, sub (mini_sub dict), and tow also
    platform (root) and lines.
chart(col, loc, yaw=0, name="chart", labels=True)
    Paper chart of the North Atlantic, 0.60 x 0.48 m, lying flat. dict(root, st_johns=(x,y), site=(x,y) local,
    pin_port, pin_site, tracks=[curve objects, port<->site], tokens=[dict(root, start, end, kind)]).
    set_tracks(d, t, frame=None): 0..1, tracks draw in one after another. set_tokens(d, t, frame=None):
    0 = at the chart's edges, 1 = around the dive site.
sea_chart(col, loc, yaw=0, name="seachart")
    0.34 x 0.26 m sheet: the Titanic's bow outline and one pin a short distance from it. dict(root, pin).
dive_life(col, loc, yaw=0, name="life", tags=True)
    A dial with no scale and a question-mark card. dict(root, needle, card).
    set_needle(d, turn, frame=None): needle angle in degrees from straight up.
bars(col, loc, yaw=0, name="bars", tags=True)
    Two wooden blocks, "2.25" (200 mm) and "about 1.1" (98 mm). dict(root, goal, shown, tags).
    set_bars(d, t_goal, t_shown, frame=None): 0..1 rise of each block.
signal_light(col, loc, yaw=0, name="signal", on="green")
    A small three-lamp signal. dict(root, mats={"red","amber","green"}). set_signal(d, on, frame=None).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402

rad = math.radians
_cache = {}


# ----------------------------------------------------------------------------- helpers


def P(o, parent):
    if parent is not None:
        o.parent = parent
    return o


def M():
    return tm.mats()


def root(name, loc, yaw, col, parent=None):
    return tm.root_at(name, loc, yaw, col, parent)


def bx(name, size, loc, col, mat, parent=None, bevel=0.0008, rot=None):
    o = e2f.box(name, size, loc, col, mat, bevel=bevel)
    if rot:
        o.rotation_euler = tuple(rad(a) for a in rot)
    return P(o, parent)


def xz_prism(name, pts, y0, y1, col, mat, parent=None, bevel=0.0006):
    """Extrude a closed (x, z) outline along Y."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    return P(e2f._finish(name, bm, col, 40, bevel, [mat]), parent)


def vcyl(name, r, z0, z1, col, mat, parent=None, seg=10, loc=(0, 0, 0)):
    """A vertical cylinder whose object axes stay the world's (scale.z stretches it along Z)."""
    bm = bmesh.new()
    a = [bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z0)) for k in range(seg)]
    b = [bm.verts.new((v.co.x, v.co.y, z1)) for v in a]
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new((a[k], a[j], b[j], b[k]))
    o = e2f._finish(name, bm, col, 40, 0.0, [mat])
    o.location = loc
    return P(o, parent)


def val_mat(name, color, strength=1.0, value_name="alpha", value=1.0, base=None, rough=0.4, **extra):
    """A material that fades with a Value node: emission (base=None) or a Principled surface of color `base`
    (with its own soft emission of `strength`), mixed with full transparency by the Value node `value_name`."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    if base is None:
        nd.n.remove(bsdf)
        shader = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color), "Strength": strength}).outputs[0]
    else:
        nd.set(bsdf, "Base Color", e2f.rgba(*base))
        nd.set(bsdf, "Roughness", rough)
        nd.set(bsdf, "Emission Color", e2f.rgba(*color))
        nd.set(bsdf, "Emission Strength", strength)
        for k, v in extra.items():
            nd.set(bsdf, k, v)
        shader = bsdf.outputs[0]
    v = nd.new("ShaderNodeValue")
    v.name = v.label = value_name
    v.outputs[0].default_value = value
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(v.outputs[0], mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(shader, mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def set_val(mat, name, value, frame=None):
    sock = mat.node_tree.nodes[name].outputs[0]
    sock.default_value = value
    if frame is not None:
        sock.keyframe_insert("default_value", frame=frame)


def _key(o, path, frame):
    if frame is not None:
        o.keyframe_insert(path, frame=frame)


def cached(key, make):
    m = _cache.get(key)
    if m is not None:
        try:
            m.name
            return m
        except ReferenceError:
            pass
    _cache[key] = make()
    return _cache[key]


def pm(name, color, rough=0.45, metallic=0.0, emission=0.0, **kw):
    return cached(name, lambda: e2f.mat_plain("tk_" + name, color, rough, metallic, emission, **kw))


def carbon():
    return cached("carbon", lambda: e2f.mat_carbon("tk_carbon", radius=0.03, cell=0.0045))


def plate(col, text, loc, w, h, parent, name, size=None, tilt=14.0):
    """A small brass plate leaning back, its lower edge at `loc`."""
    return tm.brass_plate(col, text, (loc[0], loc[1], loc[2] + h / 2), w, h, tilt, 0.0, parent, name, size, screws=False)


def card(col, text, loc, w, h, parent, name, color="white_paper", tilt=10.0, yaw=0.0, size=None):
    return tm.tag(col, text, loc, w, h, color, yaw, tilt, parent, name, size, hole=False)


def stand_tag(col, text, loc, height, w, h, parent, name, color="white_paper", size=None):
    return tm.tag_on_stand(col, text, loc, height, w, h, color, 0.0, 6.0, parent, name, size)["root"]


# ----------------------------------------------------------------------------- the tiny Titan


def mini_sub(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="mini", size=1.0, lamp=1.0, outline=False):
    r = root(name, loc, yaw, col, parent)
    r.scale = (size, size, size)

    def solid(nm, base, rough=0.3, metallic=0.0, glow=0.03):
        return val_mat(f"{name}_{nm}", base, glow, "solid", 0.0 if outline else 1.0, base=base, rough=rough, Metallic=metallic, **({"Coat Weight": 0.4} if not metallic else {}))

    white = solid("white", (0.78, 0.78, 0.75), glow=0.12)
    ti = solid("ti", (0.45, 0.44, 0.42), 0.3, 1.0, 0.0)
    dark = solid("dark", (0.015, 0.018, 0.024), 0.15, 0.0, 0.0)
    gray = solid("gray", (0.22, 0.23, 0.25), 0.4, 0.0, 0.02)
    lamp_mat = val_mat(f"{name}_lamp", (1.0, 0.86, 0.55), 14.0, "lamp", lamp)
    objs = []

    def keep(o):
        objs.append(o)
        return o

    # fairing and tail (revolved about X)
    fair = e2f.lathe(name + "_fair", [(-0.010, 0), (-0.010, 0.0105), (0.016, 0.0105), (0.0185, 0.0098), (0.0185, 0)], 32, col, [white])
    keep(P(fair, r))
    tail = e2f.lathe(name + "_tail", [(-0.030, 0), (-0.030, 0.0032), (-0.028, 0.0042), (-0.0102, 0.0104), (-0.0102, 0)], 32, col, [white])
    keep(P(tail, r))
    ring = e2f.lathe(name + "_ring", [(0.0185, 0), (0.0185, 0.0101), (0.0205, 0.0099), (0.0205, 0)], 32, col, [ti])
    keep(P(ring, r))
    dome = [(0.0205, 0)] + [(0.0205 + 0.0075 * math.sin(a), 0.0090 * math.cos(a)) for a in [rad(k * 15) for k in range(0, 6)]] + [(0.028, 0)]
    keep(P(e2f.lathe(name + "_dome", dome, 32, col, [ti]), r))
    win = e2f.lathe(name + "_window", [(0.0272, 0), (0.0272, 0.0034), (0.0290, 0.0028), (0.0290, 0)], 20, col, [dark])
    keep(P(win, r))
    keep(tm.rod(name + "_hump", (-0.010, 0, 0.0108), (0.012, 0, 0.0108), 0.0042, col, white, r, 20))
    for i, x in enumerate((-0.010, 0.012)):
        keep(tm.ball(f"{name}_humpcap{i}", 0.0042, (x, 0, 0.0108), col, white, 16, r))
    for sy in (-1, 1):
        keep(tm.rod(f"{name}_thr{sy}", (-0.022, sy * 0.0118, 0.001), (-0.0135, sy * 0.0118, 0.001), 0.0030, col, gray, r, 14))
        keep(tm.rod(f"{name}_thrarm{sy}", (-0.018, sy * 0.004, 0.001), (-0.018, sy * 0.0095, 0.001), 0.0008, col, gray, r, 8))
        keep(tm.rod(f"{name}_skid{sy}", (-0.016, sy * 0.0085, -0.0155), (0.019, sy * 0.0085, -0.0155), 0.0012, col, gray, r, 10))
        for i, x in enumerate((-0.006, 0.012)):
            keep(tm.rod(f"{name}_leg{sy}{i}", (x, sy * 0.0065, -0.0078), (x, sy * 0.0085, -0.0155), 0.0009, col, gray, r, 8))
    lamps = [tm.ball(name + "_lampball", 0.0022, (0.0170, -0.0058, 0.0100), col, lamp_mat, 16, r)]
    # the outline: the same shape in thin glowing wire
    ghost_mat = val_mat(f"{name}_ghost", (0.45, 0.85, 1.0), 2.6, "ghost", 1.0 if outline else 0.0)
    prof = [(-0.030, 0.0036), (-0.0102, 0.0106), (0.0185, 0.0106), (0.0205, 0.0100), (0.0245, 0.0080), (0.0283, 0.0022), (0.029, 0.0)]
    ghosts = []
    for i, (dy, dz) in enumerate(((0, 1), (0, -1), (-1, 0), (1, 0))):
        pts = [(x, dy * rr, dz * rr) for x, rr in prof]
        ghosts.append(tm.wire(f"{name}_g{i}", pts, 0.00055, col, ghost_mat, r, smooth=False))
    for i, (x, rr) in enumerate(((-0.030, 0.0036), (-0.0102, 0.0106), (0.0185, 0.0106), (0.0272, 0.0045))):
        pts = [(x, rr * math.cos(2 * math.pi * k / 28), rr * math.sin(2 * math.pi * k / 28)) for k in range(29)]
        ghosts.append(tm.wire(f"{name}_gr{i}", pts, 0.00055, col, ghost_mat, r, smooth=False))
    for sy in (-1, 1):
        ghosts.append(tm.wire(f"{name}_gs{sy}", [(-0.016, sy * 0.0085, -0.0155), (0.019, sy * 0.0085, -0.0155)], 0.0006, col, ghost_mat, r))
    ghosts.append(tm.wire(name + "_gh", [(-0.012, 0, 0.0106), (-0.010, 0, 0.015), (0.012, 0, 0.015), (0.015, 0, 0.0106)], 0.00055, col, ghost_mat, r, smooth=False))
    for o in ghosts + lamps:
        o.visible_shadow = False
    for o in (objs if outline else ghosts):
        o.hide_render = o.hide_viewport = True
    return {"root": r, "solid": objs + lamps, "solid_mats": [white, ti, dark, gray], "ghost": ghosts, "ghost_mat": ghost_mat, "lamp_mat": lamp_mat}


def set_mini(d, solid=None, ghost=None, lamp=None, frame=None):
    for key, level in (("solid", solid), ("ghost", ghost)):
        if level is not None:     # a fully faded part is not rendered at all (fewer see-through layers)
            for o in d[key]:
                o.hide_render = o.hide_viewport = level <= 0.001
                _key(o, "hide_render", frame)
                _key(o, "hide_viewport", frame)
    if solid is not None:
        for m in d["solid_mats"]:
            set_val(m, "solid", solid, frame)
    if ghost is not None:
        set_val(d["ghost_mat"], "ghost", ghost, frame)
    if lamp is not None:
        set_val(d["lamp_mat"], "lamp", lamp, frame)


# ----------------------------------------------------------------------------- pressure: cube, weights, gauge


def dial_face(col, r_parent, name, R, labels=None, ticks=0, unit=None):
    """A round dial facing -Y, centered on r_parent's origin. Returns the needle pivot (turn it about Y)."""
    m = M()
    face = e2f.lathe(name + "_face", [(-0.006, 0), (-0.006, R), (0.0, R), (0.0, 0)], 72, col, [pm("dial_white", (0.66, 0.66, 0.62), 0.6)])
    face.rotation_euler = (0, 0, rad(-90))
    face.location = (0, 0.006, 0)
    P(face, r_parent)
    bez = e2f.lathe(name + "_bezel", [(-0.010, R * 0.99), (-0.010, R * 1.09), (0.012, R * 1.11), (0.012, R * 0.99)], 72, col, [m["brass"]])
    bez.rotation_euler = (0, 0, rad(90))
    P(bez, r_parent)
    if ticks:
        for i in range(ticks + 1):
            a = rad(-135 + 270 * i / ticks)
            major = i % 2 == 0
            l = R * (0.13 if major else 0.08)
            rr = R * 0.88 - l / 2
            bx(f"{name}_tick{i}", (R * (0.022 if major else 0.012), 0.0005, l), (rr * math.sin(a), -0.0003, rr * math.cos(a)), col, m["ink"], r_parent, 0.0, (0, math.degrees(a), 0))
    for i, (frac, text) in enumerate(labels or []):
        a = rad(-135 + 270 * frac)
        rr = R * 0.55
        tm.label(f"{name}_num{i}", text, R * 0.165, (rr * math.sin(a), -0.0005, rr * math.cos(a)), col, m["ink"], r_parent)
    if unit:
        tm.label(name + "_unit", unit, R * 0.16, (0, -0.0005, -R * 0.62), col, m["ink"], r_parent)
    piv = root(name + "_needle", (0, -0.003, 0), 0.0, col, r_parent)
    red = pm("needle_red", (0.45, 0.02, 0.012), 0.35)
    xz_prism(name + "_nd", [(-R * 0.035, -R * 0.14), (R * 0.035, -R * 0.14), (R * 0.008, R * 0.80), (-R * 0.008, R * 0.80)], -0.0012, 0.0, col, red, piv, 0.0)
    hub = e2f.lathe(name + "_hub", [(-0.003, 0), (-0.003, R * 0.075), (0.002, R * 0.085), (0.002, 0)], 32, col, [m["brass"]])
    hub.rotation_euler = (0, 0, rad(90))
    P(hub, piv)
    return piv


def pressure(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="pressure", tags=True, arrows=True):
    m = M()
    r = root(name, loc, yaw, col, parent)
    steel = cached("polished", lambda: e2f.mat_metal("tk_polished", (0.78, 0.78, 0.80), rough=0.20, aniso=0.0))
    IN = 0.0254
    bx(name + "_plate", (0.15, 0.12, 0.014), (0, 0, 0.007), col, m["alu"], r, 0.002)
    bx(name + "_anvil", (0.05, 0.05, 0.008), (0, 0, 0.018), col, m["brass"], r, 0.001)
    cube = bx(name + "_cube", (IN, IN, IN), (0, 0, 0.022 + IN / 2), col, steel, r, 0.0012)
    top = 0.022 + IN
    # guide posts and the platen resting on the cube
    for sx in (-1, 1):
        tm.cyl(f"{name}_post{sx}", 0.0032, 0.014, 0.205, col, m["steel"], loc=(sx * 0.064, 0.012, 0), parent=r, seg=16)
        tm.cyl(f"{name}_postcap{sx}", 0.0055, 0.205, 0.212, col, m["brass"], loc=(sx * 0.064, 0.012, 0), parent=r, seg=24)
        tm.cyl(f"{name}_bush{sx}", 0.0062, top - 0.001, top + 0.011, col, m["brass"], loc=(sx * 0.064, 0.012, 0), parent=r, seg=24)
    bx(name + "_platen", (0.128, 0.040, 0.008), (0, 0.012, top + 0.004), col, m["steel"], r, 0.0012)
    weights, z = [], top + 0.008
    iron = pm("weight_iron", (0.055, 0.058, 0.065), 0.42, 0.6)
    for i, (rr, h) in enumerate(((0.041, 0.028), (0.037, 0.026), (0.033, 0.024), (0.028, 0.022))):
        w = root(f"{name}_w{i}", (0, 0, z), 0.0, col, r)
        tm.vlathe(f"{name}_wd{i}", [(0, 0), (0, rr - 0.002), (0.002, rr), (h - 0.003, rr), (h - 0.0005, rr - 0.003), (h - 0.0005, 0)], 64, col, [iron], parent=w)
        tm.tube(f"{name}_wb{i}", rr * 0.999, rr + 0.0007, h * 0.66, h * 0.76, col, m["brass"], parent=w, seg=64)
        weights.append(w)
        z += h
    tm.cyl(name + "_knob_neck", 0.006, z - 0.001, z + 0.012, col, m["brass"], parent=r, seg=24)
    tm.ball(name + "_knob", 0.010, (0, 0, z + 0.017), col, m["brass"], 32, r)
    # arrows from four sides (the water presses from everywhere): left, right, front, back-left
    red = pm("arrow_red", (0.50, 0.03, 0.02), 0.35, **{"Coat Weight": 0.6})
    arr = []
    if arrows:
        zc = 0.022 + IN / 2
        for i, ang in enumerate((180, 0, 214, 326)):
            a = root(f"{name}_arrow{i}", (0, 0, zc), ang, col, r)
            body = root(f"{name}_arrowb{i}", (IN * 0.75 + 0.004, 0, 0), 0.0, col, a)
            tm.rod(f"{name}_as{i}", (0.012, 0, 0), (0.034, 0, 0), 0.0024, col, red, body)
            head = e2f.lathe(f"{name}_ah{i}", [(0, 0), (0.013, 0.0062), (0.013, 0)], 24, col, [red])
            P(head, body)
            arr.append(body)
    gx, gz = 0.168, 0.098
    g = root(name + "_gauge", (gx, 0.0, gz), 0.0, col, r)
    tm.cyl(name + "_gfoot", 0.038, 0.0, 0.008, col, m["brass"], loc=(gx, 0.008, 0), parent=r, seg=48, r1=0.030)
    tm.cyl(name + "_gstem", 0.006, 0.006, gz - 0.066, col, m["brass"], loc=(gx, 0.008, 0), parent=r, seg=20)
    needle = dial_face(col, g, name + "_dial", 0.064, [(v / 5500, f"{v:,}") for v in range(0, 5001, 1000)], ticks=22, unit="psi")
    t = []
    if tags:
        t.append(stand_tag(col, "1 SQUARE INCH", (-0.125, -0.045, 0), 0.052, 0.105, 0.032, r, name + "_tag_in", size=0.0115))
        t.append(card(col, "ALMOST 3 TONS\nON EVERY SQUARE INCH", (0.005, -0.095, 0), 0.19, 0.046, r, name + "_tag_tons", tilt=18.0, size=0.0125))
    d = {"root": r, "cube": cube, "weights": weights, "arrows": arr, "gauge": g, "needle": needle, "tags": t}
    set_gauge(d, 5500)
    return d


def set_gauge(d, psi, frame=None):
    d["needle"].rotation_euler = (0, rad(-135 + 270 * max(0.0, min(5500.0, psi)) / 5500.0), 0)
    _key(d["needle"], "rotation_euler", frame)


def set_arrows(d, t, frame=None):
    for a in d["arrows"]:
        a.location.x = 0.0254 * 0.5 + 0.002 + (1.0 - t) * 0.040
        _key(a, "location", frame)


# ----------------------------------------------------------------------------- the thumbnail pad and the pickup


def pickup(col, parent, name, paint):
    """A generic pickup, 92 mm long, nose +X, origin at the bottom of its wheels, middle of the length."""
    m = M()
    r = root(name, (0, 0, 0), 0.0, col, parent)
    glass = pm("truck_glass", (0.020, 0.028, 0.040), 0.08)
    tire = pm("tire", (0.010, 0.010, 0.011), 0.7)
    W = 0.018
    bx(name + "_chassis", (0.086, 0.024, 0.004), (0, 0, 0.0105), col, m["dark"], r)
    xz_prism(name + "_hood", [(0.014, 0.011), (0.045, 0.011), (0.046, 0.018), (0.044, 0.0225), (0.014, 0.0245)], -W, W, col, paint, r, 0.0018)
    xz_prism(name + "_cab", [(-0.012, 0.011), (0.016, 0.011), (0.016, 0.0245), (0.007, 0.0365), (-0.012, 0.0375)], -W, W, col, paint, r, 0.0016)
    for sy in (-1, 1):
        xz_prism(f"{name}_side{sy}", [(-0.009, 0.0255), (0.0125, 0.0255), (0.0056, 0.0345), (-0.009, 0.0352)], sy * (W + 0.0002) - 0.0002, sy * (W + 0.0002) + 0.0002, col, glass, r, 0.0)
        bx(f"{name}_bedwall{sy}", (0.034, 0.0022, 0.010), (-0.029, sy * (W - 0.0011), 0.019), col, paint, r)
    xz_prism(name + "_screen", [(0.0156, 0.0258), (0.0164, 0.0262), (0.0078, 0.0368), (0.0070, 0.0364)], -W + 0.002, W - 0.002, col, glass, r, 0.0)
    bx(name + "_bedfloor", (0.034, 2 * W, 0.003), (-0.029, 0, 0.0142), col, m["dark"], r)
    bx(name + "_tailgate", (0.0022, 2 * W, 0.010), (-0.0455, 0, 0.019), col, paint, r)
    bx(name + "_bumper", (0.004, 2 * W, 0.004), (0.0465, 0, 0.0125), col, m["alu"], r)
    bx(name + "_grille", (0.001, W * 1.1, 0.006), (0.0459, 0, 0.0175), col, m["dark"], r, 0.0)
    for sy in (-1, 1):
        bx(f"{name}_light{sy}", (0.001, 0.006, 0.0035), (0.0459, sy * 0.0135, 0.0188), col, pm("headlight", (0.8, 0.78, 0.65), 0.2), r, 0.0)
    for i, x in enumerate((0.029, -0.029)):
        for sy in (-1, 1):
            tm.rod(f"{name}_tire{i}{sy}", (x, sy * 0.0135, 0.0095), (x, sy * 0.0215, 0.0095), 0.0095, col, tire, r, 32)
            tm.rod(f"{name}_hub{i}{sy}", (x, sy * 0.0215, 0.0095), (x, sy * 0.0222, 0.0095), 0.0048, col, m["alu"], r, 24)
    return r


def thumb_truck(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="thumb", tags=True):
    m = M()
    r = root(name, loc, yaw, col, parent)
    tm.cyl(name + "_base", 0.045, 0.0, 0.010, col, m["walnut"], parent=r, seg=64, r1=0.040)
    tm.cyl(name + "_post", 0.0028, 0.010, 0.046, col, m["steel"], parent=r, seg=16)
    oval = [(0.006 * math.cos(2 * math.pi * k / 40), 0.0075 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    pad = tm.slab(name + "_pad", oval, 0.046, 0.0505, col, pm("thumb_pad", (0.62, 0.36, 0.28), 0.3, **{"Coat Weight": 0.7}), 0.0012, r)
    zpad = 0.0505
    truck = pickup(col, r, name + "_truck", pm("truck_blue", (0.035, 0.13, 0.33), 0.22, **{"Coat Weight": 1.0}))
    # the hoist: a mast behind, an arm over the pad, a cord to the cab roof
    hz = 0.175
    tm.cyl(name + "_mfoot", 0.018, 0.0, 0.006, col, m["brass"], loc=(0, 0.055, 0), parent=r, seg=40)
    tm.rod(name + "_mast", (0, 0.055, 0.004), (0, 0.055, hz), 0.0028, col, m["brass"], r)
    tm.rod(name + "_arm", (0, 0.057, hz), (0, -0.002, hz), 0.0024, col, m["brass"], r)
    tm.ball(name + "_armend", 0.0038, (0, -0.002, hz), col, m["brass"], 20, r)
    tm.ball(name + "_elbow", 0.0040, (0, 0.055, hz), col, m["brass"], 20, r)
    cord = vcyl(name + "_cord", 0.00055, -1.0, 0.0, col, m["string"], r, loc=(0, 0, hz))
    t = stand_tag(col, "ONE THUMBNAIL\n= ONE PICKUP TRUCK", (0.125, -0.01, 0), 0.040, 0.15, 0.048, r, name + "_tag", size=0.0118) if tags else None
    d = {"root": r, "truck": truck, "cord": cord, "pad": pad, "tag": t, "zpad": zpad, "hz": hz}
    set_truck(d, 1.0)
    return d


def set_truck(d, t, frame=None):
    # the chassis (9.5 mm above the wheels' bottom, underside 8.5 mm) rests on the pad
    z = d["zpad"] - 0.0085 + (1.0 - t) * 0.055
    d["truck"].location.z = z
    _key(d["truck"], "location", frame)
    d["cord"].scale.z = d["hz"] - (z + 0.0368)
    _key(d["cord"], "scale", frame)


# ----------------------------------------------------------------------------- nine research submersibles


def research_sub(col, parent, name, i):
    """A crew sphere in an open tube frame, thrusters, a manipulator arm. Origin under the frame's skids."""
    m = M()
    r = root(name, (0, 0, 0), 0.0, col, parent)
    colors = [(0.62, 0.62, 0.58), (0.75, 0.42, 0.015), (0.62, 0.62, 0.58), (0.60, 0.10, 0.015), (0.55, 0.52, 0.40),
              (0.75, 0.42, 0.015), (0.62, 0.62, 0.58), (0.02, 0.12, 0.30), (0.75, 0.42, 0.015)]
    top = pm(f"rsub_{i}", colors[i], 0.3, **{"Coat Weight": 0.5})
    frame = m["alu"] if i % 3 else m["dark"]
    glass = pm("truck_glass", (0.020, 0.028, 0.040), 0.08)
    sr = 0.0175 + 0.0015 * ((i * 5) % 3)
    zc = sr + 0.006
    ball = pm("sphere_ti", (0.42, 0.41, 0.40), 0.46, 1.0)
    tm.ball(name + "_sphere", sr, (0.008, 0, zc), col, ball, 40, r)
    # the window: a ring and dark glass on the front of the sphere, turned toward the camera side
    d = Vector((0.80, -0.56, 0.05)).normalized()
    c = Vector((0.008, 0, zc)) + d * (sr - 0.0012)
    tm.rod(name + "_winring", c, c + d * 0.0022, sr * 0.48, col, m["dark"], r, 28)
    tm.rod(name + "_win", c + d * 0.0012, c + d * 0.0030, sr * 0.34, col, glass, r, 28)
    # float pack on top
    hx = 0.030 + 0.002 * (i % 3)
    topz = zc + sr
    hh = 0.010 + 0.003 * ((i * 7) % 3)
    xz_prism(name + "_float", [(-hx, topz - 0.001), (0.018, topz - 0.001), (0.022, topz + hh * 0.5), (0.016, topz + hh), (-hx + 0.005, topz + hh), (-hx, topz + hh * 0.55)], -0.016, 0.016, col, top, r, 0.0035)
    if i % 2:
        tm.cyl(name + "_hatch", 0.0065, topz + hh - 0.001, topz + hh + 0.006, col, m["dark"], loc=(0.004, 0, 0), parent=r, seg=24, r1=0.005)
    else:
        bx(name + "_fin", (0.010, 0.002, 0.011), (-hx + 0.012, 0, topz + hh + 0.004), col, top, r, 0.0008)
    # open frame
    for sy in (-1, 1):
        y = sy * (sr + 0.0035)
        pts = [(-hx, y, topz), (-hx, y, 0.006), (-hx + 0.006, y, 0.0015), (0.024, y, 0.0015), (0.030, y, 0.007)]
        tm.wire(f"{name}_skid{sy}", pts, 0.0013, col, frame, r, smooth=False)
        tm.rod(f"{name}_up{sy}", (-0.012, y, 0.0015), (-0.012, sy * 0.015, topz), 0.0011, col, frame, r, 8)
        tm.rod(f"{name}_up2{sy}", (0.018, y, 0.0015), (0.016, sy * 0.014, topz), 0.0011, col, frame, r, 8)
        tm.rod(f"{name}_thr{sy}", (-hx - 0.001, sy * 0.014, zc - 0.002), (-hx + 0.012, sy * 0.014, zc - 0.002), 0.0062, col, m["dark"], r, 24)
        tm.tube(f"{name}_thrring{sy}", 0.0050, 0.0068, -0.0012, 0.0012, col, frame, parent=r, seg=24).location = (-hx - 0.0012, sy * 0.014, zc - 0.002)
    for x in (-hx + 0.006, 0.024):
        tm.rod(f"{name}_cross{x:.3f}", (x, -sr - 0.0035, 0.0015), (x, sr + 0.0035, 0.0015), 0.0010, col, frame, r, 8)
    # manipulator arm and a lamp on the front
    ay = -sr * 0.62
    a0, a1, a2 = (0.022, ay, 0.006), (0.040, ay - 0.004, 0.015), (0.050, ay - 0.004, 0.005)
    tm.rod(name + "_brace", (0.022, -sr - 0.0035, 0.004), a0, 0.0012, col, frame, r, 8)
    tm.rod(name + "_arm1", a0, a1, 0.0018, col, m["gray"], r, 10)
    tm.rod(name + "_arm2", a1, a2, 0.0015, col, m["gray"], r, 10)
    for k, p in enumerate((a0, a1, a2)):
        tm.ball(f"{name}_joint{k}", 0.0026, p, col, m["dark"], 14, r)
    for sz in (-1, 1):
        tm.rod(f"{name}_claw{sz}", a2, (a2[0] + 0.006, a2[1], a2[2] + sz * 0.0028), 0.0007, col, m["dark"], r, 6)
    tm.ball(name + "_lamp", 0.0028, (0.024, sr * 0.7, topz + 0.001), col, pm("rsub_lamp", (0.9, 0.85, 0.65), 0.2, emission=1.5), 14, r)
    return r


def seat_token(col, parent, name, loc):
    """A tiny empty chair and a brass disc with "0"."""
    m = M()
    r = root(name, loc, 0.0, col, parent)
    blue = pm("seat_blue", (0.06, 0.14, 0.28), 0.55)
    bx(name + "_pan", (0.018, 0.018, 0.004), (-0.014, 0, 0.012), col, blue, r, 0.0012)
    bx(name + "_back", (0.018, 0.004, 0.022), (-0.014, 0.0095, 0.024), col, blue, r, 0.0016, (-8, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            tm.rod(f"{name}_leg{sx}{sy}", (-0.014 + sx * 0.007, sy * 0.007, 0), (-0.014 + sx * 0.007, sy * 0.007, 0.011), 0.0009, col, m["alu"], r, 8)
    disc = e2f.lathe(name + "_disc", [(-0.002, 0), (-0.002, 0.014), (0.002, 0.014), (0.002, 0)], 40, col, [m["brass_plate"]])
    disc.rotation_euler = (0, 0, rad(90))
    disc.location = (0.016, 0, 0.014)
    P(disc, r)
    tm.label(name + "_zero", "0", 0.020, (0.016, -0.0024, 0.014), col, m["ink"], r)
    return r


def sub_row(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="subs", spacing=0.102, tags=True):
    m = M()
    r = root(name, loc, yaw, col, parent)
    subs, stamps, seats = [], [], []
    stamp_red = pm("stamp_red", (0.36, 0.012, 0.010), 0.6)
    for i in range(9):
        x = (i - 4) * spacing
        s = root(f"{name}_{i}", (x, 0, 0), 0.0, col, r)
        bx(f"{name}_base{i}", (0.088, 0.060, 0.018), (0, 0, 0.009), col, m["walnut"], s, 0.002)
        bx(f"{name}_saddle{i}", (0.050, 0.046, 0.004), (-0.003, 0, 0.020), col, m["alu"], s, 0.0008)
        sb = research_sub(col, s, f"{name}_boat{i}", i)
        sb.location = (-0.002, 0, 0.0207)
        sb.rotation_euler = (0, 0, rad(-18 + (i % 3) * 3))
        if tags:
            tm.rod(f"{name}_dstem{i}", (-0.004, 0.026, 0.018), (-0.004, 0.026, 0.100), 0.0010, col, m["brass"], s, 8)
            card(col, "≥ 4,000 m", (-0.004, 0.0255, 0.096), 0.086, 0.028, s, f"{name}_depth{i}", tilt=14.0, size=0.0138)
        subs.append(s)
        text = "MILITARY\nSTANDARD" if i in (2, 6) else "CLASSED"
        st = root(f"{name}_stamp{i}", (x, -0.068, 0), 0.0, col, r)
        st.rotation_euler = (rad(-24), 0, 0)
        W, H = 0.086, 0.040
        bx(f"{name}_sc{i}", (W, 0.0007, H), (0, 0, H / 2), col, m["white_paper"], st, 0.0)
        for k, (sw, sh, dx, dz) in enumerate(((W - 0.008, 0.0016, 0, H - 0.004), (W - 0.008, 0.0016, 0, 0.004), (0.0016, H - 0.008, -W / 2 + 0.004, H / 2), (0.0016, H - 0.008, W / 2 - 0.004, H / 2))):
            bx(f"{name}_sb{i}{k}", (sw, 0.0003, sh), (dx, -0.0005, dz), col, stamp_red, st, 0.0)
        tm.label(f"{name}_st{i}", text, 0.0095 if "\n" in text else 0.0135, (0, -0.0007, H / 2), col, stamp_red, st)
        stamps.append(st)
        seats.append(seat_token(col, r, f"{name}_seat{i}", (x, -0.150, 0)))
    return {"root": r, "subs": subs, "stamps": stamps, "seats": seats}


# ----------------------------------------------------------------------------- race car and fishing rod


def race_car(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="car"):
    """A generic open-wheel car, about 170 mm long, nose +X, plain carbon."""
    m = M()
    r = root(name, loc, yaw, col, parent)
    cf = carbon()
    tire = pm("tire", (0.010, 0.010, 0.011), 0.7)
    xz_prism(name + "_floor", [(-0.055, 0.007), (0.050, 0.007), (0.050, 0.010), (-0.055, 0.010)], -0.026, 0.026, col, cf, r, 0.0008)
    xz_prism(name + "_nose", [(0.012, 0.010), (0.078, 0.010), (0.084, 0.013), (0.040, 0.022), (0.012, 0.027)], -0.0095, 0.0095, col, cf, r, 0.004)
    xz_prism(name + "_tub", [(-0.030, 0.010), (0.014, 0.010), (0.014, 0.027), (0.002, 0.030), (-0.030, 0.028)], -0.014, 0.014, col, cf, r, 0.004)
    xz_prism(name + "_engine", [(-0.066, 0.011), (-0.028, 0.010), (-0.028, 0.040), (-0.036, 0.042), (-0.066, 0.022)], -0.009, 0.009, col, cf, r, 0.004)
    for sy in (-1, 1):
        xz_prism(f"{name}_pod{sy}", [(-0.040, 0.010), (0.006, 0.010), (0.006, 0.023), (-0.012, 0.024), (-0.040, 0.016)], sy * 0.0175 - 0.008, sy * 0.0175 + 0.008, col, cf, r, 0.004)
    tm.ball(name + "_seatpad", 0.0065, (-0.014, 0, 0.0285), col, pm("tire", (0.01, 0.01, 0.01), 0.7), 20, r, squash=1.0)
    tm.wire(name + "_halo", [(-0.022, -0.010, 0.029), (-0.004, -0.009, 0.038), (0.008, 0, 0.040), (-0.004, 0.009, 0.038), (-0.022, 0.010, 0.029)], 0.0017, col, m["dark"], r)
    tm.rod(name + "_halopin", (0.008, 0, 0.026), (0.008, 0, 0.040), 0.0015, col, m["dark"], r)
    bx(name + "_fwing", (0.016, 0.082, 0.0022), (0.080, 0, 0.0085), col, cf, r, 0.0008)
    bx(name + "_fflap", (0.009, 0.074, 0.0018), (0.076, 0, 0.0125), col, cf, r, 0.0006, (0, -18, 0))
    bx(name + "_rwing", (0.018, 0.056, 0.0025), (-0.070, 0, 0.046), col, cf, r, 0.0008, (0, 12, 0))
    bx(name + "_rflap", (0.008, 0.056, 0.0018), (-0.077, 0, 0.051), col, cf, r, 0.0006, (0, 28, 0))
    for sy in (-1, 1):
        bx(f"{name}_fplate{sy}", (0.020, 0.0018, 0.012), (0.079, sy * 0.041, 0.012), col, cf, r, 0.0005)
        bx(f"{name}_rplate{sy}", (0.022, 0.0018, 0.022), (-0.072, sy * 0.029, 0.046), col, cf, r, 0.0005)
        tm.rod(f"{name}_rstay{sy}", (-0.062, sy * 0.006, 0.022), (-0.070, sy * 0.012, 0.046), 0.0016, col, cf, r)
    for i, (x, rr, w, y) in enumerate(((0.050, 0.0155, 0.013, 0.036), (-0.050, 0.0170, 0.017, 0.037))):
        for sy in (-1, 1):
            tm.rod(f"{name}_tire{i}{sy}", (x, sy * (y - w / 2), rr), (x, sy * (y + w / 2), rr), rr, col, tire, r, 40)
            tm.rod(f"{name}_rim{i}{sy}", (x, sy * (y + w / 2), rr), (x, sy * (y + w / 2 + 0.001), rr), rr * 0.58, col, m["dark_steel"], r, 32)
            tm.rod(f"{name}_nut{i}{sy}", (x, sy * (y + w / 2), rr), (x, sy * (y + w / 2 + 0.0028), rr), rr * 0.13, col, m["alu"], r, 16)
            for dz in (-0.004, 0.005):
                tm.rod(f"{name}_wish{i}{sy}{dz}", (x - 0.008 * (1 if i == 0 else -1), sy * 0.006, rr + dz * 0.6), (x, sy * (y - w / 2), rr + dz), 0.0009, col, cf, r, 8)
    return {"root": r}


def fishing_rod(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="rod"):
    """A carbon rod, 0.42 m, held by two small forked posts: cork grip, reel, line guides."""
    m = M()
    r = root(name, loc, yaw, col, parent)
    cf = carbon()
    cork = tm.mat_flock("tk_cork", [(0.3, e2f.rgba(0.30, 0.17, 0.07)), (0.7, e2f.rgba(0.50, 0.32, 0.15))], scale=600.0, rough=0.85, bump=0.1)

    def at(t):   # the rod's axis: rising to the right, a little bent at the tip
        return Vector((-0.20 + 0.42 * t, 0, 0.040 + 0.135 * t - 0.035 * t * t * t))

    n = 16
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        tm.rod(f"{name}_blank{k}", at(t0), at(t1), 0.0040 - 0.0031 * t0, col, cf, r, 12)
    tm.rod(name + "_grip", at(0.0), at(0.20), 0.0068, col, cork, r, 24)
    tm.ball(name + "_butt", 0.0072, at(0.0), col, m["dark"], 20, r)
    tm.rod(name + "_seat", at(0.20), at(0.245), 0.0054, col, m["alu"], r, 24)
    c = at(0.222) - Vector((0, 0, 0.022))
    tm.rod(name + "_reelarm", at(0.222), c, 0.0022, col, m["dark_steel"], r)
    for sy in (-1, 1):
        tm.rod(f"{name}_spool{sy}", c + Vector((0, sy * 0.006, 0)), c + Vector((0, sy * 0.0085, 0)), 0.017, col, m["alu"], r, 40)
    tm.rod(name + "_drum", c + Vector((0, -0.006, 0)), c + Vector((0, 0.006, 0)), 0.010, col, m["dark"], r, 32)
    tm.rod(name + "_crank", c + Vector((0, -0.0085, 0)), c + Vector((0.012, -0.016, 0.004)), 0.0012, col, m["alu"], r)
    for k, t in enumerate((0.38, 0.55, 0.70, 0.84, 0.995)):
        p = at(t)
        R = 0.0065 - 0.0035 * t
        ring = [p + Vector((0, R * math.sin(2 * math.pi * j / 20), -0.0025 - R + R * math.cos(2 * math.pi * j / 20))) for j in range(21)]
        tm.wire(f"{name}_guide{k}", ring, 0.0006, col, m["steel"], r, smooth=False)
    line = [c + Vector((0, 0, 0.010))] + [at(t) - Vector((0, 0, 0.0085)) for t in (0.38, 0.55, 0.70, 0.84)] + [at(0.995) - Vector((0, 0, 0.004))]
    tm.wire(name + "_line", line, 0.00022, col, m["string"], r, smooth=False)
    for k, t in enumerate((0.09, 0.50)):
        p = at(t)
        rr = 0.0068 if t < 0.2 else 0.0040 - 0.0031 * t
        h = p.z - rr
        tm.cyl(f"{name}_foot{k}", 0.022, 0.0, 0.006, col, m["walnut"], loc=(p.x, 0, 0), parent=r, seg=40)
        tm.rod(f"{name}_post{k}", (p.x, 0, 0.005), (p.x, 0, h - 0.002), 0.0028, col, m["brass"], r)
        tm.wire(f"{name}_fork{k}", [(p.x, -rr - 0.002, h + rr * 1.3), (p.x, -rr - 0.001, h), (p.x, 0, h - 0.002), (p.x, rr + 0.001, h), (p.x, rr + 0.002, h + rr * 1.3)], 0.0014, col, m["brass"], r, smooth=False)
    return {"root": r}


def sport_pair(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="sport", tags=True):
    m = M()
    r = root(name, loc, yaw, col, parent)
    bx(name + "_cbase", (0.21, 0.115, 0.010), (-0.19, 0, 0.005), col, m["walnut"], r, 0.002)
    car = race_car(col, (-0.19, 0, 0.010), -24.0, r, name + "_car")
    rod = fishing_rod(col, (0.17, 0.02, 0), 0.0, r, name + "_rod")
    t = []
    if tags:
        t.append(card(col, "RACE CARS", (-0.19, -0.105, 0), 0.12, 0.034, r, name + "_t1", tilt=16))
        t.append(card(col, "FISHING RODS", (0.17, -0.105, 0), 0.14, 0.034, r, name + "_t2", tilt=16))
    return {"root": r, "car": car, "rod": rod, "tags": t}


# ----------------------------------------------------------------------------- scale hulls

HULL_R, HULL_HALF = 0.036, 0.062


def scale_hulls(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="hulls", tags=True):
    m = M()
    r = root(name, loc, yaw, col, parent)
    cf = cached("hull_cf", lambda: e2f.mat_carbon("tk_hull_cf", radius=HULL_R, cell=0.008))
    ti = cached("hull_ti", lambda: e2f.mat_metal("tk_hull_ti", (0.46, 0.45, 0.43), rough=0.3))
    zc = 0.078
    hulls, wrinkles = [], []
    wm = val_mat(name + "_wrinkle", (0.9, 0.55, 0.25), 0.25, "alpha", 1.0, base=(0.62, 0.40, 0.20), rough=0.35)

    def stand(i, x, text):
        s = root(f"{name}_stand{i}", (x, 0, 0), 0.0, col, r)
        bx(f"{name}_base{i}", (0.19, 0.105, 0.016), (0, 0, 0.008), col, m["walnut"], s, 0.0025)
        for sx in (-1, 1):
            zb = zc - HULL_R
            pts = [(-0.040, 0.016), (0.040, 0.016), (0.040, zb + 0.015)]
            pts += [(y, zc - math.sqrt(HULL_R ** 2 - y * y)) for y in [0.028 - 0.0056 * k for k in range(11)]]
            pts += [(-0.040, zb + 0.015)]
            e2f.prism(f"{name}_saddle{i}{sx}", pts, sx * 0.038 - 0.005, sx * 0.038 + 0.005, col, m["alu"], bevel=0.0008).parent = s
        if tags:
            plate(col, text, (0, -0.066, 0.0), 0.100, 0.026, s, f"{name}_plate{i}", tilt=22)
        return s

    for i, x in enumerate((-0.23, 0.0)):
        s = stand(i, x, f"MODEL {i + 1}")
        h = root(f"{name}_hull{i}", (0, 0, zc), 0.0, col, s)
        cyl = e2f.lathe(f"{name}_cyl{i}", [(-HULL_HALF, 0), (-HULL_HALF, HULL_R), (HULL_HALF, HULL_R), (HULL_HALF, 0)], 96, col, [cf])
        P(cyl, h)
        for sx in (-1, 1):
            x0 = sx * HULL_HALF
            ring = e2f.lathe(f"{name}_ring{i}{sx}", [(x0 - 0.005, 0), (x0 - 0.005, HULL_R * 1.06), (x0 + 0.005, HULL_R * 1.06), (x0 + 0.005, 0)], 96, col, [ti], bevel=0.0008)
            P(ring, h)
            prof = [(x0 + sx * 0.005, 0)] + [(x0 + sx * (0.005 + 0.028 * math.sin(a)), HULL_R * 0.95 * math.cos(a)) for a in [rad(6 * k) for k in range(15)]] + [(x0 + sx * 0.033, 0)]
            if sx < 0:
                prof = prof[::-1]
            P(e2f.lathe(f"{name}_dome{i}{sx}", prof, 96, col, [ti]), h)
        hulls.append(s)
        if i == 0:   # wrinkle lines on the side that faces the camera
            rnd = random.Random(4)
            for k, phi0 in enumerate((-0.55, -0.20, 0.15, 0.48)):
                pts = []
                for j in range(19):
                    u = j / 18
                    px = -0.040 + 0.080 * u + rnd.uniform(-0.002, 0.002)
                    phi = phi0 + 0.09 * math.sin(u * 19 + k) * math.sin(math.pi * u)
                    pts.append((px, -HULL_R * 1.004 * math.cos(phi), HULL_R * 1.004 * math.sin(phi)))
                wrinkles.append(tm.wire(f"{name}_wr{k}", pts, 0.0008, col, wm, h, smooth=False))
    s3 = stand(2, 0.23, "NEW METHOD")
    ghost = pm("dash_ink", (0.015, 0.03, 0.055), 0.6)
    d = root(name + "_dashes", (0, 0, zc), 0.0, col, s3)

    def dashed(tag, pts, n):
        for k in range(0, n, 2):
            a, b = pts(k / n), pts((k + 1) / n)
            tm.rod(f"{name}_dash_{tag}_{k}", a, b, 0.0010, col, ghost, d, 8)

    L = HULL_HALF + 0.004
    for j, (dy, dz) in enumerate(((0, 1), (-1, 0.0), (1, 0.0))):
        dashed(f"l{j}", lambda t, dy=dy, dz=dz: (-L + 2 * L * t, dy * HULL_R, dz * HULL_R), 13)
    for j, x in enumerate((-L, L)):
        dashed(f"c{j}", lambda t, x=x: (x, HULL_R * math.sin(2 * math.pi * t), HULL_R * math.cos(2 * math.pi * t)), 26)
        sx = 1 if x > 0 else -1
        dashed(f"d{j}", lambda t, x=x, sx=sx: (x + sx * 0.030 * math.sin(math.pi * t), 0, HULL_R * math.cos(math.pi * t)), 13)
    never = stand_tag(col, "NEVER BUILT", (0.400, -0.01, 0), 0.070, 0.14, 0.036, r, name + "_never", size=0.0155) if tags else None
    return {"root": r, "hulls": hulls, "wrinkles": wrinkles, "wrinkle_mat": wm, "dashes": d, "never": never}


def set_wrinkles(d, t, frame=None):
    set_val(d["wrinkle_mat"], "alpha", t, frame)


# ----------------------------------------------------------------------------- the two ways to the dive site


def support_ship(col, parent, name, length=0.20):
    """A generic support ship, bow +X, origin at its waterline: deckhouse forward, working deck aft."""
    m = M()
    r = root(name, (0, 0, 0), 0.0, col, parent)
    L, B, H = length, length * 0.22, length * 0.075
    hull = [(-L / 2, -B / 2 * 0.92), (-L * 0.45, -B / 2), (L * 0.24, -B / 2), (L * 0.40, -B * 0.32), (L / 2, 0), (L * 0.40, B * 0.32), (L * 0.24, B / 2), (-L * 0.45, B / 2), (-L / 2, B / 2 * 0.92)]
    red = pm("boot_red", (0.30, 0.035, 0.022), 0.4)
    navy = m["navy"]
    tm.slab(name + "_under", [(x * 0.985, y * 0.93) for x, y in hull], -H * 0.45, 0.0, col, red, 0.0, r)
    tm.slab(name + "_hull", hull, 0.0, H, col, navy, L * 0.004, r)
    tm.slab(name + "_deck", [(x * 0.97, y * 0.90) for x, y in hull], H, H + L * 0.005, col, m["deck"], 0.0, r)
    top = H + L * 0.005
    bx(name + "_fore", (L * 0.13, B * 0.78, H * 0.6), (L * 0.27, 0, top + H * 0.3), col, m["white"], r, L * 0.004)
    bx(name + "_house", (L * 0.16, B * 0.62, H * 0.9), (L * 0.22, 0, top + H * 1.05), col, m["white"], r, L * 0.004)
    bx(name + "_bridge", (L * 0.10, B * 0.82, H * 0.45), (L * 0.215, 0, top + H * 1.72), col, m["white"], r, L * 0.003)
    bx(name + "_win", (L * 0.102, B * 0.83, H * 0.14), (L * 0.215, 0, top + H * 1.76), col, m["ink"], r, 0.0)
    tm.rod(name + "_mast", (L * 0.20, 0, top + H * 1.9), (L * 0.20, 0, top + H * 3.3), L * 0.006, col, m["gray"], r)
    tm.rod(name + "_yard", (L * 0.20, -B * 0.2, top + H * 2.8), (L * 0.20, B * 0.2, top + H * 2.8), L * 0.004, col, m["gray"], r)
    bx(name + "_funnel", (L * 0.05, B * 0.22, H * 0.9), (L * 0.13, 0, top + H * 1.0), col, m["gray"], r, L * 0.004)
    yellow = pm("crane_yellow", (0.75, 0.42, 0.015), 0.35)
    for sy in (-1, 1):
        tm.rod(f"{name}_aframe{sy}", (-L * 0.45, sy * B * 0.34, top), (-L * 0.49, sy * B * 0.22, top + H * 1.9), L * 0.009, col, yellow, r)
        for k in range(5):
            tm.rod(f"{name}_rail{sy}{k}", (-L * 0.40 + k * L * 0.12, sy * B * 0.43, top), (-L * 0.40 + k * L * 0.12, sy * B * 0.43, top + H * 0.35), L * 0.002, col, m["alu"], r, 6)
        tm.rod(f"{name}_railbar{sy}", (-L * 0.40, sy * B * 0.43, top + H * 0.35), (L * 0.08, sy * B * 0.43, top + H * 0.35), L * 0.002, col, m["alu"], r, 6)
    tm.rod(name + "_abar", (-L * 0.49, -B * 0.22, top + H * 1.9), (-L * 0.49, B * 0.22, top + H * 1.9), L * 0.009, col, yellow, r)
    return {"root": r, "deck_z": top, "L": L, "B": B, "stern": (-L * 0.49, 0.0, top + H * 1.9)}


def sea_base(col, parent, name, w, d):
    mat = cached("sea_resin", tm.mat_coast_sea)
    r = root(name, (0, 0, 0), 0.0, col, parent)
    bx(name + "_frame", (w + 0.016, d + 0.016, 0.014), (0, 0, 0.007), col, M()["frame"], r, 0.002)

    def z(x, y):
        return 0.0158 + 0.0012 * tm.fbm(x * 45, y * 70, 3.0, 3)

    tm.grid(name + "_sea", -w / 2, w / 2, -d / 2, d / 2, 90, 50, z, col, mat, lambda x, y, zz: (0.42 + 0.25 * tm.fbm(x * 9, y * 9, 1.0), 0, 0), r)
    return r


def transport(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="transport", tags=True):
    m = M()
    r = root(name, loc, yaw, col, parent)
    Z = 0.016
    out = {"root": r, "tags": []}
    yellow = pm("crane_yellow", (0.75, 0.42, 0.015), 0.35)
    for key, x, text in (("deck", -0.19, "2021–2022: ON DECK"), ("tow", 0.19, "2023: TOWED BEHIND")):
        base = sea_base(col, r, f"{name}_{key}", 0.33, 0.13)
        base.location = (x, 0, 0)
        d = {"base": base}
        if key == "deck":
            sh = support_ship(col, base, name + "_dship", 0.24)
            sh["root"].location = (0.0, 0, Z + 0.001)
            sx, dz = -0.052, sh["deck_z"]
            for k in (-1, 1):
                bx(f"{name}_cr{k}", (0.008, 0.036, 0.009), (sx + k * 0.016, 0, dz + 0.0045), col, yellow, sh["root"])
            sub = mini_sub(col, (sx, 0, dz + 0.009 + 0.0167 * 0.95), 0.0, sh["root"], name + "_dsub", 0.95)
        else:
            sh = support_ship(col, base, name + "_tship", 0.17)
            sh["root"].location = (0.065, 0, Z + 0.001)
            plat = root(name + "_platform", (-0.095, 0, Z), 0.0, col, base)
            for sy in (-1, 1):
                tm.rod(f"{name}_float{sy}", (-0.038, sy * 0.020, 0.003), (0.038, sy * 0.020, 0.003), 0.0055, col, m["dark"], plat, 20)
                tm.ball(f"{name}_fcap{sy}", 0.0055, (0.038, sy * 0.020, 0.003), col, m["dark"], 16, plat)
                for k in (-1, 0, 1):
                    tm.rod(f"{name}_strut{sy}{k}", (k * 0.026, sy * 0.020, 0.005), (k * 0.026, sy * 0.016, 0.014), 0.0016, col, yellow, plat, 8)
            bx(name + "_pdeck", (0.082, 0.040, 0.004), (0, 0, 0.0155), col, yellow, plat)
            sub = mini_sub(col, (0, 0, 0.0175 + 0.0167 * 0.95), 0.0, plat, name + "_tsub", 0.95)
            stern = Vector((0.065 - 0.17 * 0.50, 0, Z + 0.015))
            lines = [tm.string(f"{name}_tow{k}", (-0.054, k * 0.018, Z + 0.014), tuple(stern + Vector((0, k * 0.012, 0))), col, m["string"], 0.006, 0.0007, base) for k in (-1, 1)]
            foam = pm("foam", (0.55, 0.62, 0.66), 0.8)
            rnd = random.Random(2)
            for k in range(70):
                u = rnd.random()
                tm.ball(f"{name}_wake{k}", 0.0010 + 0.0016 * rnd.random() * (1 - u), (-0.02 - 0.13 * u, rnd.uniform(-1, 1) * (0.012 + 0.022 * u), Z - 0.0002), col, foam, 8, base, squash=1.0)
            d.update(platform=plat, lines=lines)
        d.update(ship=sh["root"], sub=sub)
        out[key] = d
        if tags:
            out["tags"].append(card(col, text, (x, -0.108, 0), 0.20, 0.034, r, f"{name}_t_{key}", tilt=18))
    return out


# ----------------------------------------------------------------------------- the charts

CHART_W, CHART_D = 0.60, 0.48
_LON0, _LAT0, _K = -53.0, 45.2, 0.0340          # chart center (lon, lat) and meters per degree of latitude
_KX = _K * math.cos(rad(46.0))

NEWFOUNDLAND = [(-55.45, 51.60), (-55.90, 51.30), (-56.00, 50.75), (-56.75, 50.05), (-56.00, 49.95), (-55.50, 50.00), (-55.85, 49.60),
                (-55.30, 49.45), (-54.60, 49.55), (-54.10, 49.40), (-53.55, 49.25), (-53.70, 48.85), (-53.05, 48.70), (-53.60, 48.45),
                (-53.35, 48.15), (-53.90, 48.00), (-53.55, 47.75), (-53.20, 48.00), (-52.85, 48.10), (-52.70, 47.57), (-52.88, 47.10),
                (-53.08, 46.66), (-53.60, 46.62), (-53.55, 47.10), (-54.00, 46.85), (-54.18, 46.85), (-53.95, 47.45), (-54.10, 47.85),
                (-54.50, 47.55), (-54.90, 47.35), (-55.35, 46.88), (-55.95, 46.95), (-55.60, 47.30), (-55.15, 47.55), (-55.90, 47.60),
                (-56.80, 47.55), (-57.90, 47.65), (-59.30, 47.62), (-59.40, 47.92), (-58.80, 48.20), (-58.30, 48.55), (-59.00, 48.50),
                (-59.20, 48.62), (-58.45, 49.10), (-58.20, 49.45), (-57.90, 49.70), (-57.40, 50.60), (-56.75, 51.30), (-56.00, 51.55)]
NOVA_SCOTIA = [(-66.0, 45.3), (-64.8, 45.35), (-63.3, 45.75), (-61.95, 45.85), (-61.45, 45.60), (-61.00, 45.30), (-62.20, 44.95),
               (-63.55, 44.55), (-64.65, 43.95), (-65.55, 43.45), (-66.10, 43.75), (-65.75, 44.65), (-64.40, 45.25), (-66.0, 45.0)]
CAPE_BRETON = [(-61.45, 45.70), (-60.95, 46.25), (-60.55, 47.00), (-60.35, 46.55), (-59.85, 46.00), (-60.65, 45.65)]
ANTICOSTI = [(-64.45, 49.85), (-63.20, 49.82), (-61.75, 49.15), (-62.90, 49.10), (-64.20, 49.60)]
MAINLAND = [(-66.0, 50.2), (-64.0, 50.28), (-62.0, 50.22), (-60.0, 50.20), (-58.6, 51.00), (-57.1, 51.45), (-55.8, 52.05), (-55.8, 52.20), (-66.0, 52.20)]
GASPE = [(-66.0, 49.2), (-64.9, 49.20), (-64.2, 48.90), (-64.7, 48.45), (-66.0, 48.0)]
NEW_BRUNSWICK = [(-66.0, 47.85), (-64.75, 47.80), (-65.35, 47.05), (-64.55, 46.25), (-63.8, 45.95), (-64.8, 45.55), (-66.0, 45.45)]
PEI = [(-64.40, 46.65), (-64.00, 47.05), (-63.20, 46.45), (-62.00, 46.45), (-62.55, 46.00), (-63.80, 46.20)]
ST_JOHNS = (-52.71, 47.56)
DIVE_SITE = (-49.95, 41.73)


def proj(lon, lat):
    return ((lon - _LON0) * _KX, (lat - _LAT0) * _K)


def _ink_line(col, parent, name, pts, r, mat, z):
    return tm.wire(name, [(x, y, z) for x, y in pts], r, col, mat, parent, smooth=False)


def chart(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="chart", labels=True):
    m = M()
    r = root(name, loc, yaw, col, parent)
    Z = 0.0016
    paper = cached("chart_paper", lambda: tm.mat_paper("tk_chart_paper", (0.60, 0.565, 0.45)))
    sea = cached("chart_sea", lambda: tm.mat_paper("tk_chart_sea", (0.43, 0.52, 0.55)))
    land = cached("chart_land", lambda: tm.mat_paper("tk_chart_land", (0.56, 0.45, 0.25)))
    ink = pm("chart_ink", (0.035, 0.030, 0.028), 0.6)
    faint = pm("chart_faint", (0.20, 0.27, 0.31), 0.7)
    bx(name + "_paper", (CHART_W + 0.03, CHART_D + 0.03, 0.0010), (0, 0, 0.0005), col, paper, r, 0.0002)
    bx(name + "_water", (CHART_W, CHART_D, 0.0004), (0, 0, 0.0012), col, sea, r, 0.0)
    hw, hd = CHART_W / 2, CHART_D / 2
    for k, (a, b) in enumerate((((-hw, -hd), (hw, -hd)), ((hw, -hd), (hw, hd)), ((hw, hd), (-hw, hd)), ((-hw, hd), (-hw, -hd)))):
        _ink_line(col, r, f"{name}_neat{k}", [a, b], 0.0009, ink, Z)
    for lon in (-60, -55, -50, -45):
        x = proj(lon, 45)[0]
        _ink_line(col, r, f"{name}_mer{lon}", [(x, -hd), (x, hd)], 0.00035, faint, 0.0014)
    for lat in (40, 45, 50):
        y = proj(-53, lat)[1]
        _ink_line(col, r, f"{name}_par{lat}", [(-hw, y), (hw, y)], 0.00035, faint, 0.0014)
    for i, poly in enumerate((NEWFOUNDLAND, NOVA_SCOTIA, CAPE_BRETON, ANTICOSTI, MAINLAND, GASPE, NEW_BRUNSWICK, PEI)):
        raw = [proj(*p) for p in poly]
        pts = []
        for k, a in enumerate(raw):   # small wiggles so the coast reads as a coast
            b = raw[(k + 1) % len(raw)]
            n = max(1, int(math.dist(a, b) / 0.004))
            nx, ny = (b[1] - a[1]), -(b[0] - a[0])
            L = math.hypot(nx, ny) or 1
            for j in range(n):
                u = j / n
                x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                w = 0.0028 * tm.fbm(x * 130, y * 130, 2.0 + i, 3) * (1 if 0 < j else 0.3)
                pts.append((min(hw, max(-hw, x + nx / L * w)), min(hd, max(-hd, y + ny / L * w))))
        tm.slab(f"{name}_land{i}", pts, 0.0013, 0.00185 + i * 0.00001, col, land, 0.0, r)
        _ink_line(col, r, f"{name}_coast{i}", pts + [pts[0]], 0.00065, ink, 0.0020)
    port, site = proj(*ST_JOHNS), proj(*DIVE_SITE)

    def text(nm, body, size, xy, color=ink, yw=0.0):
        return tm.label(f"{name}_{nm}", body, size, (xy[0], xy[1], 0.0024), col, color, r, yaw=yw, pitch=0.0, extrude=0.00005)

    if labels:
        nf = proj(-56.1, 48.75)
        text("nf", "NEWFOUNDLAND", 0.0120, (nf[0] - 0.004, nf[1] - 0.004))
        text("sj", "ST. JOHN'S", 0.0160, (port[0] + 0.064, port[1] + 0.020))
        text("ds", "DIVE SITE", 0.0150, (site[0] + 0.055, site[1] - 0.010))
        text("na", "NORTH ATLANTIC", 0.0210, proj(-57.5, 40.6))
    # scale bar: 500 km
    L = 500 / 111.0 * _K
    x0, y0 = hw - L - 0.025, -hd + 0.028
    for k in range(5):
        bx(f"{name}_sc{k}", (L / 5, 0.0055, 0.0004), (x0 + L / 10 + k * L / 5, y0, 0.0017), col, ink if k % 2 == 0 else m["white_paper"], r, 0.0)
    text("sckm", "500 km", 0.011, (x0 + L / 2, y0 + 0.013))
    pins = [tm.map_pin(col, (p[0], p[1], 0.0018), (-6.0, 5.0 if k else -5.0), 0.016, 0.0058, r, f"{name}_pin{k}", "pin_red") for k, p in enumerate((port, site))]
    # thread tracks, back and forth
    tracks = []
    thread = pm("chart_thread", (0.55, 0.035, 0.020), 0.7)
    dx, dy = site[0] - port[0], site[1] - port[1]
    n = math.hypot(dx, dy)
    nx, ny = -dy / n, dx / n
    for k, bow in enumerate((-0.036, -0.022, -0.008, 0.008, 0.022, 0.036)):
        pts = [(port[0] + dx * u + nx * bow * math.sin(math.pi * u), port[1] + dy * u + ny * bow * math.sin(math.pi * u)) for u in [j / 24 for j in range(25)]]
        if k % 2:
            pts.reverse()
        tracks.append(_ink_line(col, r, f"{name}_track{k}", pts, 0.0008, thread, 0.0032 + k * 0.0002))
    # tokens: ships, aircraft and deep-sea robots, from several directions
    steel, white, orange = m["gray"], m["white"], pm("crane_yellow", (0.75, 0.42, 0.015), 0.35)
    tokens = []
    specs = [("ship", (-0.27, -0.05), (-0.075, -0.012)), ("plane", (-0.24, 0.20), (-0.040, 0.040)), ("ship", (0.27, 0.19), (0.052, 0.038)),
             ("plane", (0.28, -0.03), (0.078, -0.028)), ("ship", (-0.03, -0.22), (-0.020, -0.062)), ("plane", (-0.20, -0.20), (-0.060, -0.050)),
             ("robot", (0.20, -0.21), (0.040, -0.058)), ("ship", (0.22, 0.21), (0.012, 0.062))]
    for k, (kind, start, off) in enumerate(specs):
        end = (site[0] + off[0], site[1] + off[1])
        end = (min(hw - 0.03, max(-hw + 0.03, end[0])), min(hd - 0.03, max(-hd + 0.03, end[1])))
        heading = math.degrees(math.atan2(site[1] - end[1], site[0] - end[0]))
        t = root(f"{name}_tok{k}", (end[0], end[1], 0.0022), heading, col, r)
        if kind == "ship":
            tm.slab(f"{name}_th{k}", [(-0.022, -0.0062), (0.010, -0.0062), (0.022, 0), (0.010, 0.0062), (-0.022, 0.0062)], 0.0, 0.0065, col, steel, 0.0008, t)
            bx(f"{name}_tb{k}", (0.011, 0.008, 0.0055), (0.002, 0, 0.0092), col, white, t)
            bx(f"{name}_tf{k}", (0.004, 0.0045, 0.004), (-0.008, 0, 0.0085), col, orange, t)
        elif kind == "plane":
            tm.cyl(f"{name}_ps{k}", 0.0015, 0.0, 0.009, col, m["brass"], parent=t, seg=12)
            tm.rod(f"{name}_pf{k}", (-0.019, 0, 0.0115), (0.016, 0, 0.0115), 0.0028, col, white, t, 16)
            tm.ball(f"{name}_pn{k}", 0.0028, (0.016, 0, 0.0115), col, white, 14, t)
            tm.slab(f"{name}_pw{k}", [(0.006, 0.001), (-0.004, 0.023), (-0.009, 0.023), (-0.004, 0), (-0.009, -0.023), (-0.004, -0.023), (0.006, -0.001)], 0.0110, 0.0122, col, white, 0.0, t)
            tm.slab(f"{name}_pt{k}", [(-0.013, 0.001), (-0.019, 0.009), (-0.022, 0.009), (-0.019, 0), (-0.022, -0.009), (-0.019, -0.009), (-0.013, -0.001)], 0.0115, 0.0125, col, white, 0.0, t)
            xz_prism(f"{name}_pv{k}", [(-0.013, 0.012), (-0.019, 0.021), (-0.022, 0.021), (-0.020, 0.012)], -0.0006, 0.0006, col, white, t, 0.0)
        else:
            bx(f"{name}_rb{k}", (0.022, 0.015, 0.009), (0, 0, 0.0085), col, orange, t, 0.002)
            for sy in (-1, 1):
                tm.rod(f"{name}_rs{k}{sy}", (-0.012, sy * 0.008, 0.0016), (0.012, sy * 0.008, 0.0016), 0.0016, col, m["dark"], t)
                for sx in (-1, 1):
                    tm.rod(f"{name}_rl{k}{sy}{sx}", (sx * 0.008, sy * 0.008, 0.0016), (sx * 0.008, sy * 0.006, 0.006), 0.0011, col, m["dark"], t)
                tm.rod(f"{name}_rt{k}{sy}", (-0.015, sy * 0.005, 0.009), (-0.010, sy * 0.005, 0.009), 0.003, col, m["dark"], t)
        start = (max(-hw + 0.025, min(hw - 0.025, start[0])), max(-hd + 0.025, min(hd - 0.025, start[1])))
        tokens.append({"root": t, "start": start, "end": end, "kind": kind})
    return {"root": r, "st_johns": port, "site": site, "pin_port": pins[0], "pin_site": pins[1], "tracks": tracks, "tokens": tokens}


def set_tracks(d, t, frame=None):
    n = len(d["tracks"])
    for i, o in enumerate(d["tracks"]):
        o.data.bevel_factor_end = max(0.0, min(1.0, t * n - i))
        _key(o.data, "bevel_factor_end", frame)


def set_tokens(d, t, frame=None):
    for k in d["tokens"]:
        o = k["root"]
        o.location.x = k["start"][0] + (k["end"][0] - k["start"][0]) * t
        o.location.y = k["start"][1] + (k["end"][1] - k["start"][1]) * t
        _key(o, "location", frame)


def sea_chart(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="seachart"):
    """Only the Titanic's bow outline and one pin a short distance from it."""
    r = root(name, loc, yaw, col, parent)
    paper = cached("chart_paper", lambda: tm.mat_paper("tk_chart_paper", (0.60, 0.565, 0.45)))
    sea = cached("chart_sea2", lambda: tm.mat_paper("tk_chart_sea2", (0.33, 0.43, 0.50)))
    ink = pm("chart_ink", (0.035, 0.030, 0.028), 0.6)
    bx(name + "_paper", (0.36, 0.28, 0.0010), (0, 0, 0.0005), col, paper, r, 0.0002)
    bx(name + "_field", (0.33, 0.25, 0.0004), (0, 0, 0.0012), col, sea, r, 0.0)
    a = rad(24)
    ca, sa = math.cos(a), math.sin(a)
    top = [(-0.075, 0.019), (-0.020, 0.0205), (0.025, 0.018), (0.052, 0.011), (0.068, 0.004), (0.074, 0.0)]
    outline = top + [(x, -y) for x, y in top[::-1][1:]]

    def at(x, y):
        return (-0.045 + x * ca - y * sa, -0.012 + x * sa + y * ca)

    pts = [at(*p) for p in outline]
    tm.slab(name + "_bowfill", pts, 0.0013, 0.0017, col, paper, 0.0, r)
    _ink_line(col, r, name + "_bow", pts + [pts[0]], 0.0010, ink, 0.0022)
    _ink_line(col, r, name + "_deckline", [at(*p) for p in [(-0.075, 0.0), (0.040, 0.0)]], 0.0005, ink, 0.0021)
    pin = tm.map_pin(col, (0.088, 0.058, 0.0016), (-8.0, 6.0), 0.022, 0.0065, r, name + "_pin", "pin_red")
    return {"root": r, "pin": pin}


# ----------------------------------------------------------------------------- dive life, bars, signal


def dive_life(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="life", tags=True):
    m = M()
    r = root(name, loc, yaw, col, parent)
    g = root(name + "_g", (-0.085, 0, 0.096), 0.0, col, r)
    tm.cyl(name + "_foot", 0.040, 0.0, 0.009, col, m["walnut"], loc=(-0.085, 0.008, 0), parent=r, seg=48, r1=0.034)
    tm.cyl(name + "_stem", 0.0065, 0.008, 0.033, col, m["brass"], loc=(-0.085, 0.008, 0), parent=r, seg=20)
    needle = dial_face(col, g, name + "_dial", 0.058)
    needle.rotation_euler = (0, rad(18), 0)
    q = card(col, "", (0.075, -0.005, 0), 0.095, 0.125, r, name + "_qcard", tilt=9.0, size=0.05)
    tm.label(name + "_q", "?", 0.090, (0, -0.0006, 0.064), col, m["ink"], q)
    if tags:
        card(col, "DIVE LIFE", (-0.085, -0.052, 0), 0.10, 0.030, r, name + "_tag", tilt=18)
    return {"root": r, "needle": needle, "card": q}


def set_needle(d, turn, frame=None):
    d["needle"].rotation_euler = (0, rad(turn), 0)
    _key(d["needle"], "rotation_euler", frame)


def bars(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="bars", tags=True):
    m = M()
    r = root(name, loc, yaw, col, parent)
    full = 0.200
    bx(name + "_base", (0.31, 0.11, 0.022), (0, 0, 0.011), col, m["walnut"], r, 0.0025)
    out = {"root": r, "full": full}
    for key, x, frac, text, sub in (("goal", -0.072, 1.0, "2.25", "DESIGN GOAL"), ("shown", 0.072, 1.1 / 2.25, "about 1.1", "DEMONSTRATED")):
        g = root(f"{name}_{key}", (x, 0, 0.022), 0.0, col, r)
        h = full * frac
        wood = m["beech"] if key == "goal" else m["pine_z"]
        block = bx(f"{name}_{key}_block", (0.085, 0.060, h), (0, 0, h / 2), col, wood, g, 0.0022)
        num = tm.label(f"{name}_{key}_num", text, 0.028 if key == "goal" else 0.0175, (0, -0.0306, h - 0.022), col, m["ink"], g)
        out[key] = {"root": g, "block": block, "num": num, "h": h}
        if tags:
            tm.label(f"{name}_{key}_sub", sub, 0.0132, (x, -0.0556, 0.011), col, m["ink"], r)
    if tags:
        out["tags"] = stand_tag(col, "TESTED 4,200 m\nNEEDED 3,840 m", (0.235, 0.0, 0), 0.085, 0.150, 0.052, r, name + "_why", size=0.0135)
    return out


def set_bars(d, t_goal=1.0, t_shown=1.0, frame=None):
    for key, t in (("goal", t_goal), ("shown", t_shown)):
        g = d[key]
        h = g["h"]
        hh = max(0.002, h * t)
        g["block"].scale.z = hh / h
        g["block"].location.z = hh / 2
        g["num"].location.z = max(0.014, hh - 0.022)
        _key(g["block"], "scale", frame)
        _key(g["block"], "location", frame)
        _key(g["num"], "location", frame)


def signal_light(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="signal", on="green"):
    m = M()
    r = root(name, loc, yaw, col, parent)
    tm.cyl(name + "_foot", 0.028, 0.0, 0.008, col, m["walnut"], parent=r, seg=40, r1=0.024)
    tm.cyl(name + "_stem", 0.0045, 0.007, 0.050, col, m["alu"], parent=r, seg=16)
    bx(name + "_case", (0.042, 0.028, 0.108), (0, 0, 0.102), col, m["matte_black"], r, 0.008)
    mats = {}
    for k, (key, color) in enumerate((("red", (1.0, 0.03, 0.01)), ("amber", (1.0, 0.45, 0.02)), ("green", (0.05, 1.0, 0.18)))):
        z = 0.135 - k * 0.033
        mat, nd, bsdf = e2f.material(f"{name}_{key}", Roughness=0.15, **{"Base Color": e2f.rgba(color[0] * 0.08, color[1] * 0.08, color[2] * 0.08), "Emission Color": e2f.rgba(*color)})
        v = nd.new("ShaderNodeValue")
        v.name = v.label = "lamp"
        nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", v.outputs[0], 2.6))
        mats[key] = mat
        tm.rod(f"{name}_lens_{key}", (0, -0.0135, z), (0, -0.0165, z), 0.0128, col, mat, r, 32)
        bx(f"{name}_hood_{key}", (0.028, 0.008, 0.003), (0, -0.0175, z + 0.0142), col, m["matte_black"], r, 0.001)
    d = {"root": r, "mats": mats}
    set_signal(d, on)
    return d


def set_signal(d, on, frame=None):
    for key, mat in d["mats"].items():
        set_val(mat, "lamp", 1.0 if key == on else 0.0, frame)
