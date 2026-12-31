"""GPS Down, set CITY (OUTDOORS, night): a made-up big city by the water and its rooftop wireless links (shots 142, 143).

    import city
    S = city.build_city("SKYLINE")        # shot 142: the skyline over the water, 14 hub roofs joined by 24 links
    S = city.build_city("TEN")            # shot 143: ten plain civic buildings, each linked to one central mast

Meters, north is +Y, the cameras stand to the south and look north. No landmark, no name, no sign. Everything glows by
emission; the only lamps are a weak moon and two or three area lamps (S["lamps"]). Clip (0.5, 20000): city.CLIP.

S  state, col, controls (node group "city_ctl"), hubs [{loc, mat}], lamps (SKYLINE moon, roof_warm, roof_cool; TEN moon,
   street, mast, roof),
   links [{name, mat, a, b, hubs (i, j), group}]. TEN: exactly ten, index 0..9 = left to right on the screen (front and
   back row mixed); buildings [{center, size, roof}] in the same order. SKYLINE: groups {0..5: [link indices]}, west to east.

KEYING. Every link has its own material with a Value node "on" (1 lit, 0 dark; a thin gray thread stays, Value "ghost").
The lamp at a hub is blue while any of its links is lit and dim red after the last one is gone (it follows by itself).
    key_link(S, i, [(frame, v), ...])       one link
    link_off(S, i, frame, dur=6)            one link stutters once and is dark at frame + dur
    link_on(S, i, frame, dur=6)
    key_all(S, [(frame, v), ...])           the whole web together
    group_off(S, g, frame, dur=6)           one group of the SKYLINE web
    web_off(S, a, b, by="wave", dur=6)      all links drop between frames a and b: "wave" west to east, "random", "center"
    key_control(S, name, pts, linear=False) "windows" 0..1 (the city's lit windows go out one by one), "street" 0..1
                                            (street glow), "clock" seconds (waves on the water, pulses along the links)
    run_clock(S, a, b, start=0)             the clock at real speed
Key each link once: a second call for the same link replaces the first.

The lines keep nearly the same width on the screen at any distance (geometry nodes, from the active camera), so a scene
needs an active camera. S["width"] is the socket that scales them (1.0).

Demo: "$B" -b --factory-startup -P blender/gpsdown/city.py -- <out.blend> --state SKYLINE|TEN   frames 0..2 the three
views lit, 3 first view half dark, 4 first view dark, 5 another view dark / half dark; --move VIEW: 24 moving frames.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))


def _path():
    for p in ("lib", "newglenn", "titan", "solarstorm", "gpsdown"):
        p = os.path.abspath(os.path.join(HERE, "..", p))
        if p in sys.path:
            sys.path.remove(p)
        sys.path.insert(0, p)


_path()
import e2f  # noqa: E402
import pad as P  # noqa: E402
import town_parts as TP  # noqa: E402
from aurora import noise3, smooth, value, vec, vop  # noqa: E402

_path()                                    # town_parts pushes its own folder to the front

CLIP = (0.5, 20000.0)
CTL = "city_ctl"
CONTROLS = ("windows", "street", "clock")
HAZE = (0.030, 0.028, 0.040)
BLUE = (0.16, 0.52, 1.0)
WARM = (1.0, 0.64, 0.36)

VIEWS = {
    # name, target, az, dist, height, lens, fstop
    "SKYLINE": [("wide", (0, 100, 148), 90, 850, -76, 32, None),
                ("web", (20, 330, 215), 104, 860, 125, 33, None),
                ("roof", (-88.5, 74, 134.6), 101, 16, 1.0, 28, None)],
    "TEN": [("ten", (0, 60, 29), 90, 245, 36, 31, None),
            ("low", (10, 60, 26), 112, 175, 6, 28, None),
            ("dish", (-31, 17, 27.0), 62, 13, 1.5, 30, None)],
}


# ------------------------------------------------------------------ controls

def _controls(**start):
    g = bpy.data.node_groups.get(CTL)
    if g:
        bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new(CTL, "ShaderNodeTree")
    for n in CONTROLS:
        g.interface.new_socket(n, in_out="OUTPUT", socket_type="NodeSocketFloat")
    nd = e2f.Nodes(g)
    out = nd.new("NodeGroupOutput")
    for n in CONTROLS:
        nd.l.new(value(nd, n, start.get(n, 0.0)), out.inputs[n])
    return g


def ctl(nd, name):
    n = nd.new("ShaderNodeGroup")
    n.node_tree = bpy.data.node_groups[CTL]
    return n.outputs[name]


def _key_socket(sock, pts, linear):
    import seq
    for f, v in pts:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
    if linear:
        path = sock.path_from_id()
        seq.set_linear(sock.id_data, {f for f, _ in pts}, path)


def key_control(S, name, pts, linear=False):
    _key_socket(S["controls"].nodes[name].outputs[0], pts, linear or name == "clock")


def run_clock(S, a, b, start=0.0):
    key_control(S, "clock", [(a, start), (b, start + (b - a) / 30.0)], linear=True)


def _at(pts, f):
    if f <= pts[0][0]:
        return pts[0][1]
    for (f0, v0), (f1, v1) in zip(pts, pts[1:]):
        if f <= f1:
            return v0 + (v1 - v0) * (f - f0) / max(1e-6, f1 - f0)
    return pts[-1][1]


def _hub_lamps(S, only):
    for j in only:
        mine = [L.get("keys") for L in S["links"] if j in L["hubs"]]
        if not mine or not any(mine):
            continue
        fr = sorted({f for k in mine if k for f, _ in k})
        nt = S["hubs"][j]["mat"].node_tree
        nt.animation_data_clear()
        _key_socket(nt.nodes["on"].outputs[0], [(f, max((_at(k, f) if k else 1.0) for k in mine)) for f in fr], True)


def key_link(S, i, pts, _lamps=True):
    L = S["links"][i]
    L["mat"].node_tree.animation_data_clear()
    L["keys"] = sorted(pts)
    _key_socket(L["mat"].node_tree.nodes["on"].outputs[0], L["keys"], True)
    if _lamps:
        _hub_lamps(S, L["hubs"])


def _fall(f, dur):
    d = max(3, dur)
    return [(f, 1.0), (f + round(d * 0.3), 0.18), (f + round(d * 0.55), 0.62), (f + d, 0.0)]


def link_off(S, i, frame, dur=6, _lamps=True):
    key_link(S, i, _fall(frame, dur), _lamps)


def link_on(S, i, frame, dur=6):
    key_link(S, i, [(frame, 0.0), (frame + dur, 1.0)])


def key_all(S, pts):
    for i in range(len(S["links"])):
        key_link(S, i, pts, False)
    _hub_lamps(S, range(len(S["hubs"])))


def group_off(S, g, frame, dur=6):
    for i in S["groups"][g]:
        link_off(S, i, frame, dur)


def web_off(S, a, b, by="wave", dur=6, seed=4):
    n = len(S["links"])
    mid = [((Vector(L["a"]) + Vector(L["b"])) / 2).x for L in S["links"]]
    order = list(range(n))
    if by == "wave":
        order.sort(key=lambda i: mid[i])
    elif by == "center":
        order.sort(key=lambda i: abs(mid[i]))
    else:
        random.Random(seed).shuffle(order)
    span = max(0, b - a - dur)
    for k, i in enumerate(order):
        link_off(S, i, a + round(span * k / max(1, n - 1)), dur, False)
    _hub_lamps(S, range(len(S["hubs"])))


# ------------------------------------------------------------------ materials

def _pos(nd):
    return nd.new("ShaderNodeNewGeometry").outputs["Position"]


def _street_wash(nd, color, high=16.0, power=0.55):
    """Street light on a wall: brightest at the pavement, gone some floors up. Returns an emission color."""
    z = P._sep(nd, _pos(nd))["Z"]
    k = nd.math("MULTIPLY", nd.math("EXPONENT", nd.math("DIVIDE", z, -high)), power)
    k = nd.math("MULTIPLY", k, ctl(nd, "street"))
    return vop(nd, "SCALE", vop(nd, "MULTIPLY", color, WARM), scale=k)


def _attr(nd, name, out="Vector"):
    return nd.new("ShaderNodeAttribute", attribute_name=name).outputs[out]


def mat_facade(name="facade", wash=16.0, wash_power=0.55, gain=1.0):
    """Walls with windows. UV = (bays, floors); face attributes tone (wall color), fa (window width, height, share lit), fb (random, glassiness, hue)."""
    mat, nd, bsdf = e2f.material(name)
    uv = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    fa, fb, tone = P._sep(nd, _attr(nd, "fa")), P._sep(nd, _attr(nd, "fb")), _attr(nd, "tone")
    fu, fv = nd.math("FRACT", uv["X"]), nd.math("FRACT", uv["Y"])
    iu, iv = nd.math("FLOOR", uv["X"]), nd.math("FLOOR", uv["Y"])
    ax = nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", fu, 0.5)), 2.0)
    ay = nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", fv, 0.54)), 2.0)
    win = nd.math("MULTIPLY", nd.math("LESS_THAN", ax, fa["X"]), nd.math("LESS_THAN", ay, fa["Y"]))
    # glazing bars in punched windows
    bar = nd.math("MAXIMUM", nd.math("LESS_THAN", ax, 0.055), nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", fv, 0.62)), 0.016))
    glass = nd.math("MULTIPLY", win, nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", bar, 0.85)))

    def rnd(a, b, c):
        n = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        nd.l.new(vec(nd, a, b, c), n.inputs["Vector"])
        return n.outputs["Value"]

    seed = nd.math("MULTIPLY", fb["X"], 971.0)
    r1 = rnd(iu, iv, seed)
    r2 = rnd(iu, iv, nd.math("ADD", seed, 13.7))
    r3 = rnd(iu, iv, nd.math("ADD", seed, 29.1))
    pair = rnd(nd.math("FLOOR", nd.math("DIVIDE", uv["X"], 3.0)), iv, nd.math("ADD", seed, 41.0))      # rooms three windows wide
    floor = rnd(iv, 5.0, seed)                                                                      # whole floors lit or dark
    share = nd.math("MULTIPLY", fa["Z"], nd.math("ADD", 0.35, nd.math("MULTIPLY", nd.math("POWER", floor, 1.6), 1.9)))
    pick = nd.math("ADD", nd.math("MULTIPLY", r1, 0.45), nd.math("MULTIPLY", pair, 0.55))
    on = nd.math("LESS_THAN", pick, share)
    on = nd.math("MULTIPLY", on, nd.math("LESS_THAN", r3, nd.math("MULTIPLY", ctl(nd, "windows"), 1.001)))
    level = nd.math("ADD", 0.16, nd.math("MULTIPLY", nd.math("POWER", r2, 2.2), 1.5))
    room = nd.math("ADD", 0.45, nd.math("MULTIPLY", fv, 0.85))                                      # ceilings brighter than floors
    blind = nd.math("GREATER_THAN", nd.math("ADD", fv, nd.math("MULTIPLY", r3, 0.8)), 1.05)
    room = nd.math("MULTIPLY", room, nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", blind, 0.55)))
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", glass, on), nd.math("MULTIPLY", level, room))
    k = nd.math("MULTIPLY", k, value(nd, "gain", gain))
    hue = nd.math("ADD", nd.math("MULTIPLY", fb["Z"], 0.72), nd.math("MULTIPLY", r3, 0.28))
    c = nd.ramp(hue, [(0.0, (1.0, 0.44, 0.13)), (0.40, (1.0, 0.60, 0.28)), (0.68, (1.0, 0.80, 0.55)), (1.0, (0.66, 0.85, 1.0))])
    wall = nd.math("SUBTRACT", 1.0, win)
    dirt = nd.noise(0.06, 6.0, 0.65, _pos(nd))
    wc = vop(nd, "SCALE", tone, scale=nd.math("ADD", 0.55, nd.math("MULTIPLY", dirt, 0.9)))
    nd.set(bsdf, "Base Color", nd.mix(win, wc, e2f.rgba(0.010, 0.013, 0.018)))
    nd.set(bsdf, "Roughness", nd.mixf(win, 0.85, nd.mixf(fb["Y"], 0.22, 0.10)))
    w = vop(nd, "SCALE", _street_wash(nd, wc, wash, wash_power), scale=wall)
    nd.set(bsdf, "Emission Color", vop(nd, "ADD", w, vop(nd, "SCALE", c, scale=k)))
    nd.set(bsdf, "Emission Strength", 1.0)
    mat.cycles.emission_sampling = "NONE"
    return mat


def mat_solid(name, tone, rough=0.85, metallic=0.0, wash=16.0, power=0.55, grain=0.35):
    mat, nd, bsdf = e2f.material(name, Roughness=rough, Metallic=metallic)
    n = nd.noise(grain, 7.0, 0.68, _pos(nd))
    c = nd.mix(n, e2f.rgba(*[t * 0.55 for t in tone]), e2f.rgba(*[t * 1.4 for t in tone]))
    nd.set(bsdf, "Base Color", c)
    if power:
        nd.set(bsdf, "Emission Color", _street_wash(nd, c, wash, power))
        nd.set(bsdf, "Emission Strength", 1.0)
        mat.cycles.emission_sampling = "NONE"
    return mat


def mat_glow(name, color, strength, control=None):
    mat, nd, bsdf = e2f.material(name, Roughness=0.4, **{"Base Color": e2f.gray(0.05), "Emission Color": e2f.rgba(*color)})
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", ctl(nd, control), strength) if control else strength)
    mat.cycles.emission_sampling = "NONE"
    return mat


def mat_water():
    mat, nd, bsdf = e2f.material("harbor", Roughness=0.07, IOR=1.33, **{"Base Color": e2f.rgba(0.003, 0.006, 0.010)})
    p = _pos(nd)
    t = ctl(nd, "clock")
    drift = vop(nd, "ADD", p, vec(nd, nd.math("MULTIPLY", t, 0.7), nd.math("MULTIPLY", t, -1.3), nd.math("MULTIPLY", t, 0.8)))
    a = noise3(nd, P._map(nd, drift, (0.050, 0.11, 0.3)), 1.0, 4.0)
    b = noise3(nd, P._map(nd, drift, (0.33, 0.62, 0.9)), 1.0, 3.0)
    h = nd.math("ADD", nd.math("MULTIPLY", a, 1.5), nd.math("MULTIPLY", b, 0.35))
    nd.set(bsdf, "Normal", nd.bump(h, strength=0.55, distance=1.0))
    return mat


def mat_link(name):
    """The core of one link. "on" 1..0; pulses run along it with the clock."""
    mat, nd, out = TP.bare(name)
    on = value(nd, "on", 1.0)
    ghost = value(nd, "ghost", 0.10)
    s = _attr(nd, "s", "Fac")
    fr = nd.math("FRACT", nd.math("SUBTRACT", nd.math("DIVIDE", s, 75.0), nd.math("MULTIPLY", ctl(nd, "clock"), 0.9)))
    bead = smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", fr, 0.5)), 0.10, 0.0)
    halo = _attr(nd, "halo", "Fac")
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5}).outputs["Facing"]
    soft = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw), 3.2)
    core = nd.math("ADD", 2.6, nd.math("MULTIPLY", bead, 4.0))
    glow = nd.math("MULTIPLY", soft, nd.math("ADD", 0.15, nd.math("MULTIPLY", bead, 0.30)))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", nd.mix(halo, nd.mix(bead, e2f.rgba(0.20, 0.56, 1.0), e2f.rgba(0.75, 0.92, 1.0)), e2f.rgba(*BLUE)))
    nd.set(em, "Strength", nd.math("MULTIPLY", on, nd.mixf(halo, core, glow)))
    dead = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(0.10, 0.11, 0.13), "Strength": 1.0})
    tr = nd.new("ShaderNodeBsdfTransparent")
    # core: solid while on, a faint thread when dark; halo: only ever added light
    mc = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("MAXIMUM", on, ghost), mc.inputs[0])
    nd.l.new(tr.outputs[0], mc.inputs[1])
    ms = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], ms.inputs[0])
    nd.l.new(dead.outputs[0], ms.inputs[1])
    nd.l.new(ms.outputs[0], mc.inputs[2])
    ad = nd.new("ShaderNodeAddShader")
    nd.l.new(tr.outputs[0], ad.inputs[0])
    nd.l.new(em.outputs[0], ad.inputs[1])
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(halo, mx.inputs[0])
    nd.l.new(mc.outputs[0], mx.inputs[1])
    nd.l.new(ad.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    return mat


def mat_hub(name, strength=5.0, off=1.0):
    mat, nd, bsdf = e2f.material(name, Roughness=0.3, **{"Base Color": e2f.gray(0.03)})
    on = value(nd, "on", 1.0)
    nd.set(bsdf, "Emission Color", nd.mix(on, e2f.rgba(1.0, 0.045, 0.02), e2f.rgba(0.35, 0.70, 1.0)))
    nd.set(bsdf, "Emission Strength", nd.mixf(on, off, strength))
    mat.cycles.emission_sampling = "NONE"
    return mat


# ------------------------------------------------------------------ geometry

class Walls:
    """Wall quads with bays and floors as UV."""

    def __init__(self):
        self.v, self.uv, self.tone, self.fa, self.fb = [], [], [], [], []

    def quad(self, pts, nu, nv, tone, fa, fb):
        self.v += [tuple(p) for p in pts]
        o = 11 * (len(self.fa) % 7)
        self.uv += [o, 0, o + nu, 0, o + nu, nv, o, nv]
        self.tone += tone
        self.fa += [fa] if False else list(fa)
        self.fb += list(fb)

    def block(self, x, y, w, d, z0, z1, bay, fh, tone, fa, fb):
        """Four walls; returns nothing. Windows come out as whole bays and floors."""
        X0, X1, Y0, Y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
        nv = max(1, round((z1 - z0) / fh))
        nx, ny = max(1, round(w / bay)), max(1, round(d / bay))
        for a, b, n in (((X0, Y0), (X1, Y0), nx), ((X1, Y0), (X1, Y1), ny), ((X1, Y1), (X0, Y1), nx), ((X0, Y1), (X0, Y0), ny)):
            self.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], n, nv, tone, fa, fb)

    def finish(self, name, col, mat):
        n = len(self.v) // 4
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [float(q) for q in self.uv])
        for nm, dat in (("tone", self.tone), ("fa", self.fa), ("fb", self.fb)):
            me.attributes.new(nm, "FLOAT_VECTOR", "FACE").data.foreach_set("vector", [float(q) for q in dat])
        me.materials.append(mat)
        return e2f.link(bpy.data.objects.new(name, me), col)


TONES = [(0.20, 0.17, 0.14), (0.15, 0.14, 0.135), (0.17, 0.095, 0.07), (0.24, 0.22, 0.19), (0.10, 0.105, 0.115), (0.13, 0.115, 0.10)]
ROOF, METAL, RED, CROWN, WOOD, DISH, COOL = range(7)


def _style(rng):
    """(bay, floor height, tone, window width, window height, glassiness, hue)"""
    k = rng.random()
    if k < 0.45:                                                                   # masonry with punched windows
        return rng.uniform(2.6, 3.6), 3.5, rng.choice(TONES), rng.uniform(0.42, 0.58), rng.uniform(0.50, 0.62), 0.0, rng.uniform(0.0, 0.50)
    if k < 0.72:                                                                   # ribbon windows
        return rng.uniform(3.2, 4.6), 3.9, rng.choice(TONES), rng.uniform(0.86, 0.96), rng.uniform(0.44, 0.56), 0.5, rng.uniform(0.35, 0.95)
    return rng.uniform(1.8, 3.0), 4.0, (0.035, 0.040, 0.048), 0.90, 0.80, 1.0, rng.uniform(0.35, 1.0)         # curtain wall


def _tower(W, g, rng, x, y, w, d, h, clutter=True, style=None, setbacks=True, lit=None):
    bay, fh, tone, ww, wh, gl, hue = style or _style(rng)
    lit = lit if lit is not None else rng.choice((0.12, 0.20, 0.28, 0.36, 0.48))
    fa, fb = (ww, wh, lit), (rng.random(), gl, hue)
    tiers = [(w, d, h)]
    if setbacks and h > 60 and gl < 0.9 and rng.random() < 0.6:
        a, b = rng.uniform(0.45, 0.62), rng.uniform(0.74, 0.86)
        tiers = [(w, d, h * a), (w * 0.80, d * 0.82, h * b), (w * 0.60, d * 0.64, h)]
    elif setbacks and h > 45 and rng.random() < 0.55:
        tiers = [(w, d, h * rng.uniform(0.12, 0.3)), (w * 0.78, d * 0.80, h)]
    z = 0.0
    for tw, td, top in tiers:
        top = z + max(1, round((top - z) / fh)) * fh
        W.block(x, y, tw, td, z, top, bay, fh, tone, fa, fb)
        ph = 1.3
        W.block(x, y, tw + 0.3, td + 0.3, top - 0.25, top + ph, 1e9, 1e9, tone, (0, 0, 0), fb)
        g.box((x, y, top + 0.05), (tw - 0.2, td - 0.2, 0.6), ROOF)
        z = top
    tw, td = tiers[-1][:2]
    if clutter:
        g.box((x + rng.uniform(-0.12, 0.12) * tw, y + rng.uniform(-0.12, 0.12) * td, z + 2.6), (tw * rng.uniform(0.3, 0.55), td * rng.uniform(0.3, 0.55), 5.2), ROOF)
        for _ in range(3):
            g.box((x + rng.uniform(-0.38, 0.38) * tw, y + rng.uniform(-0.38, 0.38) * td, z + 1.1), (rng.uniform(2, 5), rng.uniform(2, 4), 1.8), METAL)
        if gl < 0.4 and rng.random() < 0.45:                                        # a wooden water tank on legs
            tx, ty = x + rng.choice((-0.3, 0.3)) * tw, y - 0.3 * td
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                g.beam((tx + a * 1.2, ty + b * 1.2, z), (tx + a * 1.2, ty + b * 1.2, z + 3.4), 0.22, METAL)
            g.tube((tx, ty, z + 3.4), (tx, ty, z + 7.2), 1.9, WOOD, 14)
            g.tube((tx, ty, z + 7.2), (tx, ty, z + 8.6), 2.05, ROOF, 14, r2=0.05)
        if h > 110 and rng.random() < 0.28:
            mh = rng.uniform(10, 24)
            g.tube((x, y, z + 5), (x, y, z + 5 + mh), 0.35, METAL, 6, r2=0.12)
            g.ball((x, y, z + 5 + mh), 0.8, RED, 6)
        if h > 70 and rng.random() < 0.22:                                          # a lit band under the parapet
            m = COOL if rng.random() < 0.35 else CROWN
            for sx, sy, lx, ly in ((0, -1, tw, 0.2), (0, 1, tw, 0.2), (-1, 0, 0.2, td), (1, 0, 0.2, td)):
                g.box((x + sx * (tw / 2 + 0.25), y + sy * (td / 2 + 0.25), z - 1.0), (lx, ly, 0.9), m)
    return z


def _dish(g, c, aim, r, body=METAL, face=DISH, arm=None):
    """A shrouded microwave dish: a short drum with a pale domed cover, aimed at a point; arm = the pole's xy to bracket to."""
    c = Vector(c)
    d = (Vector(aim) - c).normalized()
    g.tube(c - d * r * 0.45, c + d * r * 0.35, r, body, 48)
    g.tube(c - d * r * 0.80, c - d * r * 0.45, r * 0.45, body, 48, r2=r)
    for k in range(4):                                                              # the cover bulges a little
        a0, a1 = k / 4, (k + 1) / 4
        g.tube(c + d * r * (0.352 + 0.13 * math.sin(a0 * math.pi / 2)), c + d * r * (0.352 + 0.13 * math.sin(a1 * math.pi / 2)),
               r * 0.985 * math.cos(a0 * math.pi / 2), face, 48, r2=max(0.02, r * 0.985 * math.cos(a1 * math.pi / 2)), caps=False)
    if arm is not None:
        g.beam(c - d * r * 0.7, (arm[0], arm[1], c.z), 0.12, body)
        g.beam(c - d * r * 0.7 - Vector((0, 0, r * 0.4)), (arm[0], arm[1], c.z - r * 0.4), 0.09, body)


def _lattice(g, x, y, z0, z1, w0, w1, mat=METAL, step=3.0, bar=0.16):
    n = max(2, round((z1 - z0) / step))
    cs = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    at = lambda k, c: (x + c[0] * (w0 + (w1 - w0) * k / n) / 2, y + c[1] * (w0 + (w1 - w0) * k / n) / 2, z0 + (z1 - z0) * k / n)
    for k in range(n):
        for i in range(4):
            a, b = cs[i], cs[(i + 1) % 4]
            g.beam(at(k, a), at(k + 1, a), bar * 1.5, mat)
            g.beam(at(k, a), at(k + 1, b) if k % 2 else at(k + 1, b), bar * 0.8, mat)
            g.beam(at(k + 1, a), at(k + 1, b), bar * 0.8, mat)


# ------------------------------------------------------------------ the links

def _width_group():
    """Set each ring's radius from its distance to the active camera."""
    ng = bpy.data.node_groups.new("link_width", "GeometryNodeTree")
    ng.is_modifier = True
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(ng)
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    cam = nd.new("GeometryNodeInputActiveCamera")
    info = nd.new("GeometryNodeObjectInfo", transform_space="ORIGINAL")
    nd.l.new(cam.outputs[0], info.inputs["Object"])
    pos = nd.new("GeometryNodeInputPosition").outputs[0]
    dist = nd.new("ShaderNodeVectorMath", operation="DISTANCE")
    nd.l.new(pos, dist.inputs[0])
    nd.l.new(info.outputs["Location"], dist.inputs[1])
    r = nd.math("MULTIPLY", nd.math("POWER", dist.outputs["Value"], 0.85), 0.00115)
    w = nd.new("ShaderNodeValue")
    w.name = "width"
    w.outputs[0].default_value = 1.0
    r = nd.math("MULTIPLY", r, w.outputs[0])
    off = nd.new("GeometryNodeInputNamedAttribute", data_type="FLOAT_VECTOR")
    off.inputs["Name"].default_value = "off"
    sc = nd.new("ShaderNodeVectorMath", operation="SCALE")
    nd.l.new(off.outputs["Attribute"], sc.inputs[0])
    nd.l.new(r, sc.inputs["Scale"])
    sp = nd.new("GeometryNodeSetPosition")
    nd.l.new(gi.outputs[0], sp.inputs["Geometry"])
    nd.l.new(sc.outputs[0], sp.inputs["Offset"])
    nd.l.new(sp.outputs[0], go.inputs[0])
    return ng


def _link(S, col, name, a, b, hubs):
    a, b = Vector(a), Vector(b)
    z = (b - a).normalized()
    x = z.cross(Vector((0, 0, 1))).normalized()
    y = z.cross(x).normalized()
    L = (b - a).length
    vs, off, s, halo, fs = [], [], [], [], []
    n = 40
    for hl, rad, sides in ((0.0, 1.0, 8), (1.0, 6.5, 16)):
        base = len(vs)
        for i in range(n + 1):
            t = (i / n) ** 1.0
            t = t * t * (3 - 2 * t)                                                 # finer near the ends, where a camera may stand
            for k in range(sides):
                q = 2 * math.pi * k / sides
                vs.append(tuple(a + (b - a) * t))
                off += list((x * math.cos(q) + y * math.sin(q)) * rad)
                s.append(L * t)
                halo.append(hl)
        fs += [(base + i * sides + k, base + i * sides + (k + 1) % sides, base + (i + 1) * sides + (k + 1) % sides, base + (i + 1) * sides + k)
               for i in range(n) for k in range(sides)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.attributes.new("off", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", off)
    me.attributes.new("s", "FLOAT", "POINT").data.foreach_set("value", s)
    me.attributes.new("halo", "FLOAT", "POINT").data.foreach_set("value", halo)
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    mat = mat_link(name)
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, me), col)
    m = o.modifiers.new("width", "NODES")
    m.node_group = S["width_group"]
    o.visible_shadow = o.visible_diffuse = False
    S["links"].append({"name": name, "mat": mat, "a": tuple(a), "b": tuple(b), "hubs": tuple(hubs), "obj": o, "group": 0})


# ------------------------------------------------------------------ sky and light

def _world(scene, glow=1.6, fill=5.0):
    w = bpy.data.worlds.new("city_night")
    w.use_nodes = True
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    d = nd.new("ShaderNodeTexCoord").outputs["Generated"]
    z = P._sep(nd, d)["Z"]
    e = nd.math("MAXIMUM", z, 0.0)
    h = HAZE
    c = nd.ramp(e, [(0.0, h), (0.10, (h[0] * 0.75, h[1] * 0.85, h[2] * 1.0)), (0.30, (0.010, 0.014, 0.030)), (1.0, (0.004, 0.006, 0.016))])
    # low cloud, faintly lit by the city
    flat = vop(nd, "MULTIPLY", d, (1.0, 1.0, 3.2))
    n = noise3(nd, vop(nd, "ADD", flat, (3.1, 0.0, 0.7)), 2.3, 6.0)
    cl = nd.math("MULTIPLY", smooth(nd, n, 0.46, 0.76), smooth(nd, e, 0.62, 0.10))
    c = nd.mix(nd.math("MULTIPLY", cl, 0.75), c, e2f.rgba(0.040 * glow, 0.033 * glow, 0.041 * glow))
    nd.set(bg, "Color", c)
    # the glow of a whole city from below and around: diffuse surfaces get more of the sky than the camera and mirrors see
    nd.set(bg, "Strength", nd.mixf(nd.new("ShaderNodeLightPath").outputs["Is Diffuse Ray"], 1.0, fill))
    scene.world = w


def _sun(col, power=0.22):
    li = bpy.data.lights.new("moon", "SUN")
    li.energy, li.color, li.angle = power, (0.62, 0.76, 1.0), math.radians(3)
    o = bpy.data.objects.new("moon", li)
    o.rotation_euler = Vector((0.55, 0.62, -0.60)).to_track_quat("-Z", "Y").to_euler()
    return e2f.link(o, col)


def _parts_mats():
    return [mat_solid("roofing", (0.085, 0.085, 0.09), grain=1.4), mat_solid("roof_metal", (0.17, 0.175, 0.18), rough=0.5, metallic=0.3),
            mat_glow("beacon", (1.0, 0.05, 0.03), 5.0), mat_glow("crown", (1.0, 0.70, 0.40), 1.5, "windows"), mat_solid("tank_wood", (0.10, 0.065, 0.04), grain=2.0),
            mat_solid("dish_cover", (0.42, 0.43, 0.44), rough=0.55, power=0), mat_glow("crown_cool", (0.55, 0.78, 1.0), 1.1, "windows")]


# ------------------------------------------------------------------ SKYLINE

HUBS = [(-540, 330, 148), (-385, 95, 104), (-250, 420, 252), (-90, 72, 131), (30, 335, 212), (170, 115, 142), (330, 385, 276), (425, 95, 108),
        (590, 300, 186), (-690, 560, 206), (800, 500, 214), (120, 720, 292), (-420, 800, 262), (450, 790, 250)]
EDGES = [(9, 0), (0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (3, 5), (4, 5), (4, 6), (5, 6), (5, 7), (6, 7), (6, 8), (7, 8), (8, 10), (9, 12), (12, 2),
         (12, 11), (11, 4), (11, 13), (13, 6), (13, 10)]
NEAR = 3                                   # the hub whose roof the camera stands on
PX, PY = 104.0, 78.0                       # block pitch


def _street_ground(col, x0, x1, y0, y1):
    """The ground between the towers: glowing avenues with traffic, seen from above down the gaps."""
    mat, nd, bsdf = e2f.material("streets", Roughness=0.8, **{"Base Color": e2f.gray(0.03)})
    p = P._sep(nd, _pos(nd))
    gx = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("DIVIDE", p["X"], PX)), 0.5))
    gy = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("DIVIDE", nd.math("SUBTRACT", p["Y"], 14.0), PY)), 0.5))
    ave = smooth(nd, gx, 0.40, 0.46)
    st = smooth(nd, gy, 0.40, 0.46)
    spots = noise3(nd, P._map(nd, _pos(nd), (0.42, 0.30, 1.0)), 1.0, 2.0)
    k = nd.math("MULTIPLY", nd.math("MAXIMUM", ave, st), nd.math("ADD", 0.16, nd.math("MULTIPLY", smooth(nd, spots, 0.52, 0.80), 1.7)))
    nd.set(bsdf, "Emission Color", e2f.rgba(1.0, 0.60, 0.28))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", k, ctl(nd, "street")))
    mat.cycles.emission_sampling = "NONE"
    e2f.box("streets", (x1 - x0, y1 - y0, 1.0), ((x0 + x1) / 2, (y0 + y1) / 2, 2.0), col, mat, bevel=0)
    return mat


def _skyline(S, scene, col):
    rng = random.Random(41)
    W, g = Walls(), P.Geo()
    pts = [(*h[:2], h[2]) for h in HUBS]
    paths = []
    for i, j in EDGES:
        a, b = Vector(HUBS[i]), Vector(HUBS[j])
        n = int((b - a).length / 15)
        paths += [tuple(a.lerp(b, k / n)) for k in range(n + 1)]
    ups = [(-330, 520, 120), (40, 480, 135), (380, 560, 130), (-60, 900, 110), (760, 760, 90), (-800, 800, 90)]
    nx = 24
    for iy in range(0, 34):
        y0 = 14 + iy * PY
        for ix in range(-nx, nx):
            x0 = ix * PX
            split = rng.choice((1, 2, 2, 3)) if iy < 14 else rng.choice((1, 2))
            bw = (PX - 19) / split
            for s in range(split):
                for r in range(1 if rng.random() < 0.35 or iy > 14 else 2):
                    two = r == 1 or False
                    x = x0 + 9.5 + bw * (s + 0.5)
                    d = (PY - 17) * (0.96 if iy > 14 else 0.47)
                    y = y0 + 8.5 + (PY - 17) * ((0.5 if iy > 14 else 0.25) + (0.5 if two else 0))
                    w = bw * rng.uniform(0.86, 0.98)
                    core = sum(a * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * 230.0 ** 2)) for cx, cy, a in ups)
                    h = 20 + core * rng.uniform(0.35, 1.15) + rng.expovariate(1 / 16.0)
                    h = min(h, (58 + max(0, y) * 0.24) * rng.uniform(0.72, 1.0), 200)
                    if any(abs(x - hx) < w / 2 + 25 and abs(y - hy) < d / 2 + 22 for hx, hy, _ in pts):
                        continue
                    for px, py, pz in paths:
                        if abs(px - x) < w / 2 + 9 and abs(py - y) < d / 2 + 9:
                            h = min(h, pz - 20)
                    if h < 10:
                        continue
                    _tower(W, g, rng, x, y, w, d, h, clutter=iy < 12)
    # the hub towers, each with its mast and dishes
    links = {j: [] for j in range(len(HUBS))}
    for e, (i, j) in enumerate(EDGES):
        links[i].append((e, j))
        links[j].append((e, i))
    ends = {}
    hubmats = []
    for j, (hx, hy, hz) in enumerate(HUBS):
        mast = 3 if j == NEAR else 14
        st = [(3.0, 3.5, TONES[0], 0.50, 0.56, 0.0, 0.25), (2.4, 4.0, (0.035, 0.040, 0.048), 0.90, 0.78, 1.0, 0.8), (4.0, 3.9, TONES[1], 0.92, 0.5, 0.5, 0.6)][j % 3]
        w, d = (46, 38) if j == NEAR else (rng.uniform(38, 48), rng.uniform(34, 42))
        roof = _tower(W, g, rng, hx, hy, w, d, hz - mast, clutter=False, style=st, setbacks=False, lit=0.34)
        m = mat_hub(f"hub_{j}")
        lamp = P.Geo()
        if j == NEAR:
            _near_roof(g, lamp, rng, hx, hy, roof, w, d, links[j], ends)
        else:
            g.box((hx, hy + 5, roof + 2.4), (w * 0.4, d * 0.35, 4.8), ROOF)
            g.tube((hx, hy, roof), (hx, hy, hz + 3.0), 0.55, METAL, 8)
            for e, o in links[j]:
                to = Vector(HUBS[o])
                dr = (to - Vector((hx, hy, hz))).normalized()
                c = Vector((hx, hy, hz)) + dr * 1.8
                _dish(g, c, to, 2.0)
                ends[(e, j)] = tuple(c + dr * 0.9)
            lamp.ball((hx, hy, hz + 4.2), 1.7, 0, 12)
        lamp.finish(f"hub_lamp_{j}", col, [m], smooth=True, recalc=False)
        hubmats.append({"loc": (hx, hy, hz + 4.2), "mat": m})
    S["hubs"] = hubmats
    fac = mat_facade(gain=1.45)
    W.finish("towers", col, fac)
    pm = _parts_mats()
    # quay, promenade lamps
    quay = mat_solid("quay_stone", (0.12, 0.115, 0.105), wash=9.0, power=0.9)
    lampg = mat_glow("quay_lamp", (1.0, 0.66, 0.34), 14.0, "street")
    q = P.Geo()
    q.box((0, 8, 0.4), (5200, 14, 4.4), 0)
    q.box((0, 1.4, 3.1), (5200, 0.4, 0.3), 1)
    for k in range(-85, 86):
        x = k * 17.0
        q.tube((x, 4, 2.4), (x, 4, 8.0), 0.09, 1, 6)
        q.ball((x, 4, 8.3), 0.42, 2, 8)
    q.finish("quay", col, [quay, pm[1], lampg], recalc=False)
    parts = g.finish("roof_parts", col, pm, smooth=True, recalc=False, angle=35)
    ground = _street_ground(col, -2600, 2600, 14, 2700)
    water = mat_water()
    e2f.box("water", (14000, 6000, 1.0), (0, -2995, -0.5), col, water, bevel=0)
    TP.add_haze([fac, ground, quay, water] + pm, HAZE, 1 / 5200.0)
    for e, (i, j) in enumerate(EDGES):
        _link(S, col, f"link_{e:02d}", ends[(e, i)], ends[(e, j)], (i, j))
    order = sorted(range(len(EDGES)), key=lambda e: HUBS[EDGES[e][0]][0] + HUBS[EDGES[e][1]][0])
    S["groups"] = {k: order[4 * k: 4 * k + 4] for k in range(6)}
    for k, v in S["groups"].items():
        for e in v:
            S["links"][e]["group"] = k
    hx, hy, hz = HUBS[NEAR]                                                          # two work lights on the near roof
    S["lamps"] = {"moon": _sun(col),
                  "roof_warm": e2f.area_light("roof_warm", (hx - 17, hy - 9, hz + 7), (hx + 2, hy + 2, hz), (1.2, 0.6), 1500.0, (1.0, 0.72, 0.44), col),
                  "roof_cool": e2f.area_light("roof_cool", (hx + 19, hy + 4, hz + 9), (hx, hy + 1, hz + 1), (2.0, 1.0), 900.0, (0.60, 0.80, 1.0), col)}


def _near_roof(g, lamp, rng, hx, hy, roof, w, d, mine, ends):
    """The roof the camera stands on: true-size dishes on a pipe frame, plant, ducts, a bulkhead."""
    z = roof + 0.35
    zc = z + 3.6
    n = len(mine)
    mine = sorted(mine, key=lambda q: math.atan2(HUBS[q[1]][1] - hy, HUBS[q[1]][0] - hx), reverse=True)            # west to east
    for k, (e, o) in enumerate(mine):
        x = hx + (k - (n - 1) / 2) * 3.7
        y = hy + 1.5
        g.box((x, y, z + 0.15), (1.5, 1.5, 0.3), ROOF)
        g.tube((x, y, z), (x, y, zc + 1.2), 0.085, METAL, 14)
        for a in (0.6, 2.7, 4.8):
            g.tube((x + 0.7 * math.cos(a), y + 0.7 * math.sin(a), z + 0.3), (x, y, z + 1.7), 0.035, METAL, 8)
        to = Vector(HUBS[o])
        dr = (to - Vector((x, y, zc))).normalized()
        c = Vector((x, y, zc)) + dr * 0.85
        _dish(g, c, to, 0.80, arm=(x, y))
        ends[(e, NEAR)] = tuple(c + dr * 0.40)
        g.box((x + 0.02, y - 0.20, z + 1.3), (0.34, 0.20, 0.50), DISH)
        g.hose((x, y - 0.12, z + 1.5), (x + 0.25, y + 0.2, zc - 0.5), 0.25, 0.022, ROOF)
        g.hose((x, y - 0.2, z + 1.05), (x, y - 0.75, z + 0.06), 0.1, 0.025, ROOF)
        lamp.ball((x, y, zc + 1.30), 0.10, 0, 14)
    g.box((hx, hy + 0.75, z + 0.07), (3.7 * n + 1, 0.32, 0.10), METAL)                                               # cable tray
    g.box((hx - 15, hy + 9, z + 1.9), (6.5, 5.5, 3.8), ROOF)
    for x, y in ((14, 8), (18, 8), (14, 13), (18, 13)):
        g.box((hx + x, hy + y, z + 0.95), (2.9, 3.6, 1.6), METAL)
        g.tube((hx + x, hy + y, z + 1.75), (hx + x, hy + y, z + 1.95), 1.1, ROOF, 24)
    g.beam((hx + 11, hy + 10, z + 0.6), (hx - 11, hy + 10, z + 0.6), 0.7, METAL, h=0.5)
    for x in (-9, -5, 5, 9):
        g.tube((hx + x, hy - 6, z), (hx + x, hy - 6, z + 0.8), 0.16, METAL, 12)
        g.tube((hx + x, hy - 6, z + 0.8), (hx + x, hy - 6, z + 0.98), 0.27, METAL, 12, r2=0.10)
    for sx in (-1, 1):
        for zz in (1.45, 1.75):
            g.tube((hx + sx * (w / 2 - 0.4), hy - d / 2, z + zz), (hx + sx * (w / 2 - 0.4), hy + d / 2, z + zz), 0.03, METAL, 6)
    for zz in (1.45, 1.75):
        g.tube((hx - w / 2, hy + d / 2 - 0.4, z + zz), (hx + w / 2, hy + d / 2 - 0.4, z + zz), 0.03, METAL, 6)
    for k in range(17):
        x = hx - w / 2 + 0.4 + k * (w - 0.8) / 16
        g.tube((x, hy + d / 2 - 0.4, z), (x, hy + d / 2 - 0.4, z + 1.75), 0.03, METAL, 6)


# ------------------------------------------------------------------ TEN

STONES = [(0.36, 0.33, 0.28), (0.21, 0.125, 0.098), (0.30, 0.29, 0.27), (0.34, 0.27, 0.19), (0.21, 0.20, 0.195)]
# x, y, width, depth, floors, stone, portico
FRONT_Y, BACK_Y = 22.0, 84.0
CIVIC = [(-142, BACK_Y, 38, 24, 6, 1, 0), (-85, FRONT_Y, 40, 24, 4, 0, 1), (-86, BACK_Y, 36, 24, 7, 4, 0), (-29, FRONT_Y, 38, 24, 5, 1, 0), (-29, BACK_Y, 40, 24, 8, 3, 0),
         (29, BACK_Y, 38, 24, 6, 2, 0), (28, FRONT_Y, 42, 24, 4, 2, 1), (87, BACK_Y, 38, 24, 7, 1, 0), (85, FRONT_Y, 38, 24, 5, 3, 0), (143, BACK_Y, 36, 24, 6, 0, 0)]
MAST = (0.0, 150.0, 66.0)
LAMP_Y = (-31.0, -11.0, 43.0, 62.0, 106.0)
LAMP_DX = 24.0
FLOOR = 4.2


def _pools(nd):
    """Pools of street light on the ground under the lamp rows."""
    p = P._sep(nd, _pos(nd))
    dx = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("FRACT", nd.math("DIVIDE", p["X"], LAMP_DX)), 0.5), LAMP_DX)
    tot = None
    for y in LAMP_Y:
        dy = nd.math("SUBTRACT", p["Y"], y)
        r2 = nd.math("ADD", nd.math("MULTIPLY", dx, dx), nd.math("MULTIPLY", dy, dy))
        k = nd.math("POWER", nd.math("ADD", 1.0, nd.math("DIVIDE", r2, 42.0)), -1.6)
        tot = k if tot is None else nd.math("ADD", tot, k)
    return nd.math("MULTIPLY", tot, ctl(nd, "street"))


def _ground_mat(name, color, rough=0.8, scale=0.4, lines=False, power=1.5):
    mat, nd, bsdf = e2f.material(name, Roughness=rough)
    pos = _pos(nd)
    n = nd.noise(scale, 7.0, 0.68, pos)
    f = nd.noise(9.0, 4.0, 0.7, pos)
    c = nd.mix(nd.math("ADD", nd.math("MULTIPLY", n, 0.7), nd.math("MULTIPLY", f, 0.3)), e2f.rgba(*[q * 0.45 for q in color]), e2f.rgba(*[q * 1.5 for q in color]))
    p = P._sep(nd, pos)
    if lines == "road":
        for y0 in (-20.0, 52.5, 115.0):
            dy = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("ABSOLUTE", nd.math("SUBTRACT", p["Y"], y0)), 0.14))
            c = nd.mix(nd.math("MULTIPLY", nd.math("LESS_THAN", dy, 0.06), 0.8), c, e2f.rgba(0.42, 0.26, 0.03))
    elif lines == "slabs":
        for ax in ("X", "Y"):
            c = nd.mix(nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", p[ax], 1.8)), 0.02), c, e2f.gray(0.02))
    nd.set(bsdf, "Base Color", c)
    k = _pools(nd)
    # north of the last lamp row: an even street glow, or the ground there shows only the blue sky fill
    k = nd.math("ADD", k, nd.math("MULTIPLY", smooth(nd, p["Y"], 114.0, 128.0), nd.math("MULTIPLY", ctl(nd, "street"), 0.45 if lines == "road" else 0.16)))
    nd.set(bsdf, "Emission Color", vop(nd, "SCALE", vop(nd, "MULTIPLY", c, WARM), scale=nd.math("MULTIPLY", k, power)))
    nd.set(bsdf, "Emission Strength", 1.0)
    mat.cycles.emission_sampling = "NONE"
    return mat


def _civic(W, g, stone, x, y, w, d, n, k, portico, rng, hue):
    """A plain public office building: raised base, piers between the bays, cornice, parapet, an entrance. Returns the roof height."""
    z0, top = 1.4, 1.4 + n * FLOOR
    tone = tuple(q * 0.95 for q in STONES[k])
    bays = max(5, round(w / 4.0) | 1)                                                # an odd number, so the door sits in the middle
    bay = w / bays
    sb = max(3, round(d / bay))
    W.block(x, y, w, d, z0, top, bay, FLOOR, tone, (0.62, 0.60, 0.44), (rng.random(), 0.0, hue))
    a = stone
    bx = lambda cx, cy, cz, sx, sy, sz, m=a: g.box((x + cx, y + cy, cz), (sx, sy, sz), m)
    bx(0, 0, z0 / 2, w + 0.7, d + 0.7, z0)
    for s in (-1, 1):
        for i in range(bays + 1):
            wide = 1.5 if i in (0, bays) else 0.85
            bx(-w / 2 + i * bay, s * (d / 2 + 0.12), (z0 + top) / 2, wide, 0.55, top - z0)
        for i in range(sb + 1):
            wide = 1.5 if i in (0, sb) else 0.85
            bx(s * (w / 2 + 0.12), -d / 2 + i * d / sb, (z0 + top) / 2, 0.55, wide, top - z0)
        for f in range(1, n):                                                        # sills
            bx(0, s * (d / 2 + 0.06), z0 + f * FLOOR + 0.42, w, 0.40, 0.22)
            bx(s * (w / 2 + 0.06), 0, z0 + f * FLOOR + 0.42, 0.40, d, 0.22)
    bx(0, 0, z0 + FLOOR + 0.05, w + 0.75, d + 0.75, 0.45)                            # string course
    bx(0, 0, top + 0.10, w + 1.5, d + 1.5, 0.50)                                     # cornice
    bx(0, 0, top + 0.45, w + 1.0, d + 1.0, 0.25)
    for sx, sy, lx, ly in ((0, -1, w + .4, .45), (0, 1, w + .4, .45), (-1, 0, .45, d + .4), (1, 0, .45, d + .4)):
        bx(sx * w / 2, sy * d / 2, top + 1.1, lx, ly, 1.3)
    bx(0, 0, top + 0.50, w - 0.4, d - 0.4, 0.26, ROOF)
    # the entrance on the street side
    f = -d / 2
    if portico:
        pw = 3 * bay + 1.6
        bx(0, f - 2.0, z0 / 2, pw, 4.0, z0)
        for i in range(4):
            cx = (i - 1.5) * bay
            g.tube((x + cx, y + f - 3.2, z0), (x + cx, y + f - 3.2, z0 + 2 * FLOOR - 1.0), 0.48, a, 20, r2=0.40)
            bx(cx, f - 3.2, z0 + 0.15, 1.2, 1.2, 0.3)
            bx(cx, f - 3.2, z0 + 2 * FLOOR - 0.9, 1.15, 1.15, 0.3)
        bx(0, f - 1.9, z0 + 2 * FLOOR - 0.2, pw, 4.0, 1.1)
        bx(0, f - 1.9, z0 + 2 * FLOOR + 0.45, pw + 0.6, 4.5, 0.3)
        out = 4.0
    else:
        bx(0, f - 1.0, z0 / 2, bay * 1.6, 2.0, z0)
        bx(0, f - 1.0, z0 + 3.5, bay * 1.5, 2.2, 0.35)
        for s in (-1, 1):
            bx(s * bay * 0.62, f - 0.35, z0 + 1.7, 0.7, 0.8, 3.4)
        out = 2.0
    for i in range(5):
        bx(0, f - out - 0.2 - 0.38 * i, z0 * (0.80 - 0.20 * i) / 2 + 0.05, (3 * bay if portico else bay * 1.6), 0.4, z0 * (0.80 - 0.20 * i) + 0.1)
    bx(0, f - 0.30, z0 + 1.55, bay * 0.62, 0.12, 2.9, len(STONES) + 7)               # a lit lobby door
    bx(0, f - 0.38, z0 + 1.55, 0.10, 0.10, 2.9, METAL)
    # on the roof
    rz = top + 0.62
    bx(w * 0.24, d * 0.18, rz + 1.6, 6.0, 5.0, 3.2)
    for i in range(3):
        cx, cy = -w * 0.33 + i * 4.2, d * 0.20
        bx(cx, cy, rz + 0.85, 3.2, 2.6, 1.7, METAL)
        g.tube((x + cx, y + cy, rz + 1.7), (x + cx, y + cy, rz + 1.95), 0.95, ROOF, 20)
    bx(-w * 0.05, -d * 0.05, rz + 0.35, w * 0.5, 0.6, 0.5, METAL)
    return rz


def _ten(S, scene, col):
    rng = random.Random(7)
    W, g = Walls(), P.Geo()
    pm = _parts_mats()
    stones = [mat_solid(f"stone_{i}", s, wash=11.0, power=0.75, grain=0.5) for i, s in enumerate(STONES)]
    door = mat_glow("lobby", (1.0, 0.68, 0.36), 2.2, "windows")
    mats = pm + stones + [door]
    S["hubs"], S["buildings"] = [], []
    mx, my, mz = MAST
    ends = []
    hues = (0.25, 0.45, 0.15, 0.35, 0.60, 0.30, 0.50, 0.20, 0.40, 0.55)
    # the central building with the network's mast
    hz = _civic(W, g, 7 + 2, mx, my, 44, 26, 9, 2, 0, rng, 0.5)
    _lattice(g, mx, my, hz, mz + 2.0, 4.2, 1.3, METAL, 2.6, 0.17)
    g.tube((mx, my, mz + 2), (mx, my, mz + 7), 0.10, METAL, 8)
    for i, (x, y, w, d, n, k, por) in enumerate(CIVIC):
        rz = _civic(W, g, 7 + k, x, y, w, d, n, k, por, rng, hues[i])
        px, py = x - w * 0.10, y - d * 0.28
        pz = rz + 4.6
        g.tube((px, py, rz), (px, py, pz + 1.4), 0.11, METAL, 12)
        for q in (0.5, 2.6, 4.7):
            g.tube((px + 1.1 * math.cos(q), py + 1.1 * math.sin(q), rz), (px, py, rz + 2.5), 0.045, METAL, 8)
        g.box((px + 0.9, py - 0.1, rz + 0.85), (0.8, 0.6, 1.2), DISH)
        g.box((px + 0.9, py - 0.1, rz + 0.12), (1.1, 0.9, 0.24), ROOF)
        g.box((px + 0.9, py - 0.42, rz + 0.85), (0.62, 0.05, 0.95), METAL)
        g.hose((px + 0.5, py, rz + 1.1), (px + 0.06, py - 0.1, rz + 3.4), 0.12, 0.025, ROOF)
        g.box((px + w * 0.22, py - 0.1, rz + 0.12), (w * 0.38, 0.30, 0.10), METAL)
        g.tube((px, py, pz + 1.3), (px, py, pz + 1.42), 0.16, METAL, 14)
        for vx, vy in ((3.4, 2.2), (6.8, -1.6), (-4.2, 1.8), (10.0, 1.2)):
            g.tube((px + vx, py + vy, rz), (px + vx, py + vy, rz + 0.75), 0.14, METAL, 12)
            g.tube((px + vx, py + vy, rz + 0.75), (px + vx, py + vy, rz + 0.95), 0.26, METAL, 12, r2=0.08)
        g.box((px + 5.0, py + 4.6, rz + 0.45), (2.4, 1.6, 0.8), METAL)
        # the far end: a small dish on the mast, in two rings, on the side that faces the building
        ang = math.atan2(y - my, x - mx)
        fz = mz - 1.6 * (i % 4)
        far = Vector((mx + 1.7 * math.cos(ang), my + 1.7 * math.sin(ang), fz))
        near = Vector((px, py, pz))
        dr = (far - near).normalized()
        c = near + dr * 1.05
        _dish(g, c, far, 1.05, arm=(px, py))
        _dish(g, far, near, 0.80, arm=(mx, my))
        m = mat_hub(f"roof_lamp_{i + 1}", 9.0, 4.5)
        lamp = P.Geo()
        lamp.ball((px, py, pz + 1.62), 0.21, 0, 16)
        lamp.finish(f"roof_lamp_{i + 1}", col, [m], smooth=True, recalc=False)
        S["hubs"].append({"loc": (px, py, pz + 1.75), "mat": m})
        S["buildings"].append({"center": (x, y), "size": (w, d, rz), "roof": rz})
        ends.append((tuple(c + dr * 0.5), tuple(far - dr * 0.4), (i, 10)))
    m = mat_hub("mast_lamp", 7.0, 4.0)
    lamp = P.Geo()
    lamp.ball((mx, my, mz + 7.3), 0.6, 0, 16)
    lamp.finish("mast_lamp", col, [m], smooth=True, recalc=False)
    S["hubs"].append({"loc": (mx, my, mz + 7.3), "mat": m})
    # the city behind
    for iy in range(17):
        for ix in range(-13, 13):
            y = 215 + iy * PY
            for s in range(2):
                x = ix * PX + 26 + s * 45
                if abs(x) < 60 and iy < 2:
                    continue
                h = 18 + rng.expovariate(1 / 20.0) + iy * 4.2 * rng.uniform(0.3, 1.3)
                _tower(W, g, rng, x, y, 40, 58, min(h, 46 + iy * 7.5), clutter=iy < 6, lit=rng.choice((0.10, 0.16, 0.24, 0.32)))
    fac = mat_facade(wash=11.0, wash_power=0.75, gain=0.9)
    W.finish("walls", col, fac)
    g.finish("stonework", col, mats, smooth=True, recalc=False, angle=35)
    # ground: roads, pavements, lawns
    road, walk, lawn = _ground_mat("asphalt", (0.050, 0.050, 0.053), 0.6, lines="road", power=2.6), _ground_mat("pavement", (0.22, 0.21, 0.195), 0.8, lines="slabs"), _ground_mat("grass", (0.035, 0.060, 0.020), 0.95, 1.5, power=1.8)
    e2f.box("road", (6000, 3600, 1.0), (0, 1500, -0.5), col, road, bevel=0)
    gw = P.Geo()
    for y0, y1 in ((-13.0, 45.5), (59.5, 108.0), (122.0, 190.0)):
        gw.box((0, (y0 + y1) / 2, 0.075), (420, y1 - y0, 0.15), 0)
    gw.box((0, -30, 0.075), (420, 6, 0.15), 0)
    gw.box((0, -63, 0.12), (420, 60, 0.24), 1)
    for i, xs in ((FRONT_Y, (-125, -57, 0, 56, 122)), (BACK_Y, (-58, 0, 58, 115, -114))):
        for x in xs:
            gw.box((x, i + 1, 0.12), (13 if abs(x) < 120 else 26, 24, 0.24), 1)
    gw.finish("pavements", col, [walk, lawn], recalc=False)
    # street lamps, trees, parked cars
    lampg = mat_glow("street_lamp", (1.0, 0.70, 0.38), 16.0, "street")
    s = P.Geo()
    for y in LAMP_Y:
        for k in range(-9, 9):
            x = (k + 0.5) * LAMP_DX
            s.tube((x, y, 0.1), (x, y, 5.6), 0.08, 0, 8, r2=0.055)
            s.tube((x, y, 0.1), (x, y, 0.8), 0.14, 0, 10)
            s.ball((x, y, 5.85), 0.26, 1, 10)
    s.finish("street_lamps", col, [pm[1], lampg], recalc=False)
    TP.lights(windows=1.0)
    bark = TP.mat_wood("bark", (0.060, 0.046, 0.034), rough=0.95)
    leaf = TP.mat_leaf("leaf", (0.030, 0.050, 0.012), (0.080, 0.100, 0.026))
    src = [TP.leaf_tree(col, f"street_tree_{k}", 31 + k, bark, leaf, 7.0 + k, leaves=12000, size=0.16) for k in range(2)]
    for o in src:
        o.location = (0, -2500, 0)
    c_half = 23
    for y, xs in ((-8.5, range(-132, 140, 24)), (-35.5, range(-144, 150, 12)), (-47.0, range(-150, 150, 17)), (20.0, (-58, -54, 0, 56, 60)), (82.0, (-58, 0, 58, 114, -114)), (65.0, range(-180, 190, 24))):
        for x in xs:
            if min((abs(x - c[0]) for c in CIVIC if abs(c[1] - y) < 14), default=99) < c_half:
                continue
            TP.copy_tree(col, rng.choice(src), (x + rng.uniform(-1, 1), y + rng.uniform(-0.6, 0.6), 0.1), rng.uniform(1.15, 1.5), rng.uniform(0, 6.28))
    paints = [(0.02, 0.022, 0.025), (0.18, 0.18, 0.185), (0.03, 0.05, 0.10), (0.16, 0.02, 0.018), (0.28, 0.28, 0.27)]
    for k, x in enumerate((-96, -71, -40, -12, -5.5, 23, 41, 66, 92, 110)):
        TP.car(col, f"parked_{k}", paints[k % 5], (x, -14.6, 0.0), 0.0, kind=k % 2)
    S["lamps"] = {"moon": _sun(col, 0.22),
                  "street": e2f.area_light("street", (0, -70, 26), (0, 40, 6), (300, 10), 26000.0, (1.0, 0.78, 0.56), col),
                  "mast": e2f.area_light("mast_light", (mx - 9, my - 16, hz + 3), (mx, my, mz - 6), (1.5, 1.5), 5000.0, (0.80, 0.90, 1.0), col, spread=70),
                  "roof": e2f.area_light("roof_light", (-13.5, 17, 27.5), (-31, 19, 25.0), (0.8, 0.4), 420.0, (1.0, 0.76, 0.50), col)}
    TP.add_haze([fac, road] + mats, HAZE, 1 / 2600.0)
    for i, (a, b, hubs) in enumerate(ends):
        _link(S, col, f"link_{i + 1:02d}", a, b, hubs)
    S["groups"] = {0: list(range(10))}


# ------------------------------------------------------------------ build

def build_city(state="SKYLINE", windows=1.0, street=1.0, clock=0.0):
    scene = bpy.context.scene
    col = e2f.collection("city_set")
    S = {"state": state, "col": col, "controls": _controls(windows=windows, street=street, clock=clock), "links": [], "hubs": []}
    S["width_group"] = _width_group()
    S["width"] = S["width_group"].nodes["width"].outputs[0]
    _world(scene)
    {"SKYLINE": _skyline, "TEN": _ten}[state](S, scene, col)
    scene.cycles.transparent_max_bounces = max(16, scene.cycles.transparent_max_bounces)
    scene.cycles.max_bounces = min(4, scene.cycles.max_bounces)
    return S


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = P.camera(name, target, az, dist, height, lens, fstop)
    rig.cam.data.clip_start, rig.cam.data.clip_end = CLIP
    return rig


def view(state, which):
    v = next(q for i, q in enumerate(VIEWS[state]) if which in (i, q[0]))
    return dict(zip(("name", "target", "az", "dist", "height", "lens", "fstop"), v))


if __name__ == "__main__":
    import time
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "city.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "SKYLINE"
    t = time.time()
    n = len(VIEWS[STATE])
    MOVE = argv[argv.index("--move") + 1] if "--move" in argv else None              # 24 frames of one view, moving, the links failing
    # frames 0..n-1: each view, all lit; then the first view (SKYLINE: and the roof) half dark and dark
    demo = [(v, 1.0) for v in range(n)] + [(0, 0.5), (0, 0.0)] + ([(2, 0.0)] if STATE == "SKYLINE" else [(1, 0.5)])
    scene = e2f.reset(frames=len(demo))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_city(STATE)
    N = len(S["links"])
    if MOVE:
        scene.frame_end = 23
        q = view(STATE, MOVE)
        rig = camera("move", *[q[k] for k in ("target", "az", "dist", "height", "lens", "fstop")])
        rig.pose(23, q["target"], q["az"] + 1.5, q["dist"] * 0.985, q["height"], q["lens"])
        e2f.cut_to(scene, rig, 0)
        run_clock(S, 0, 23)
        web_off(S, 6, 22, "wave")
        demo = []
    order = [] if MOVE else sorted(range(N), key=lambda i: S["links"][i]["a"][0] + S["links"][i]["b"][0])
    for k, i in enumerate(order):
        key_link(S, i, [(f, lv if lv in (0.0, 1.0) else float(k >= N / 2)) for f, (_, lv) in enumerate(demo)], False)
    if not MOVE:
        _hub_lamps(S, range(len(S["hubs"])))
    for f, (v, _) in enumerate(demo):
        q = view(STATE, v)
        rig = camera(f"{q['name']}_{f}", *[q[k] for k in ("target", "az", "dist", "height", "lens", "fstop")])
        e2f.cut_to(scene, rig, f)
    scene.frame_set(0)
    print(f"BUILT {time.time() - t:.0f}s", sum(len(o.data.polygons) for o in S["col"].objects if o.type == "MESH"), "faces")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, [VIEWS[STATE][v][0] for v, _ in demo])
