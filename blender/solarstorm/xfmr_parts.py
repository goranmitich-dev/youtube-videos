"""Solar Superstorm: the inside of the cut-open transformer, its effects, and the voltage gauge. Used by xfmr.py.

build_inside(T, blocker) is called by xfmr.build_transformer(..., cutaway=True) and adds to T:
  "core", "coils" [three HV winding objects at local x -2.1, 0, 2.1], "flow" {"in", "rest"}, "ribbon", "smoke",
  "heat_lights" [(light, full power)], "joints_ok" / "joints_melted" [objects], "blocked" (True with the blocker).

Effects: set_fx(T, name, value) for a still, key_fx(T, name, [(frame, value), ...], linear=False) to animate. Names:
  "dc"        0..1  the gold current's front: 0 nothing, .28 at the neutral bushing's terminal, .55 along the bus over
                    the windings, 1.0 it has run down through all three windings. With the blocker the front stops at the
                    underside of the box (reached at dc = .10) and the windings stay dark, whatever dc says.
  "dc_phase"  meters the beads have moved (use linear=True; 0.9 a second looks right)
  "heat"      0..1  the core and the inner windings: .3 a dull red at the legs, .6 red, 1 orange-hot at the legs and the
                    winding ends; it also brings up the warm lights on the tank, the floor and the cut faces, and the smoke
  "smoke_phase" how far the smoke has risen (linear, 0.25 a second)
  "burn"      0..1  scorched patches on the windings with a glowing rim; above 0 the three crimped joints are swapped
                    for melted ones that glow
  "ac"        0..1  brightness of the blue ribbon (0 = gone);  "ac_phase" waves that have left (linear, 0.8 a second)
  "distort"   0..1  0 a clean sine, 1 lopsided (tops flattened, bottoms deep and kinked)
run_fx(T, name, a, b, per_second, start=0): a phase running steadily from frame a to b.
build_gauge(name, col, M, loc, yaw, stand=1.35, r=.24, value=.74) -> {"root", "needle", "face"}: an analog dial marked
  VOLTAGE on a stand. gauge_set(G, v) / gauge_key(G, [(frame, v), ...]): v 0..1 of the scale; normal .74, the red zone
  is everything under .45.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import e2f
import engine_parts as ep
import xfmr as X
from engine_parts import PI, Parts

LEGS = X.HV_X
YOKE_LO, YOKE_HI = 0.93, 3.77           # middle heights of the two yokes
STEPS = ((0.00, 0.13, 0.38), (0.13, 0.22, 0.335), (0.22, 0.295, 0.27), (0.295, 0.35, 0.19), (0.35, 0.385, 0.11))   # y from, y to, half width
Z_LO, Z_HI = 1.44, 3.26                 # the windings
HV_TOPS = (Z_HI, Z_HI, 2.32)            # the +X leg's layers are stepped down so that each one shows
BUS_Y, BUS_Z = -0.82, 3.82
F_LEAD, F_BUS = 0.28, 0.55


# ----------------------------------------------------------------------------- materials


def _bsdf(nd):
    return next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")


def _xyz(nd, v):
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(v, s.inputs[0])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _hot(nd, t):
    """Emission color of hot metal for a temperature 0..1 (black, dull red, red-orange, orange)."""
    return nd.ramp(t, [(0.0, (0, 0, 0)), (0.22, (0.045, 0.0009, 0.0002)), (0.45, (0.30, 0.009, 0.0008)), (0.70, (0.95, 0.095, 0.004)), (0.86, (1.9, 0.42, 0.018)), (1.0, (3.4, 1.25, 0.10))])


def _add(nd, a, b):
    n = nd.new("ShaderNodeVectorMath", operation="ADD")
    nd.set(n, 0, a)
    nd.set(n, 1, b)
    return n.outputs[0]


def _scale(nd, a, k):
    n = nd.new("ShaderNodeVectorMath", operation="SCALE")
    nd.set(n, 0, a)
    nd.set(n, "Scale", k)
    return n.outputs[0]


def _gauss(nd, d, s):
    q = nd.math("DIVIDE", d, s)
    return nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MULTIPLY", q, q), -1.0))


def _smooth(nd, v, a, b):
    n = nd.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP", inputs={"From Min": a, "From Max": b})
    nd.set(n, "Value", v)
    return n.outputs[0]


def _emissive_mat(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    nd.n.remove(_bsdf(nd))
    return mat, nd


def _see_through(nd, alpha, shader):
    mx = nd.new("ShaderNodeMixShader")
    nd.set(mx, 0, alpha)
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    nd.l.new(shader, mx.inputs[2])
    nd.l.new(mx.outputs[0], ep._output(nd).inputs["Surface"])


def mat_core():
    """Stacked silicon-steel sheets: every sheet its own tone, a dark hairline between them."""
    mat, nd, b = e2f.material("xi_core", Metallic=0.75)
    co = e2f.object_coords(nd)
    x, y, z = _xyz(nd, co)
    t = nd.math("DIVIDE", y, 0.0165)
    line = nd.math("LESS_THAN", nd.math("FRACT", t), 0.24)
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    nd.set(wn, "W", nd.math("FLOOR", t))
    tone = nd.math("ADD", 0.62, nd.math("MULTIPLY", wn.outputs["Value"], 0.38))
    grain = nd.noise(2.0, 5.0, 0.6, co)
    c = nd.mix(nd.math("MULTIPLY", grain, 0.5), e2f.rgba(0.60, 0.62, 0.66), e2f.rgba(0.40, 0.42, 0.47))
    nd.set(b, "Base Color", nd.mix(line, _scale(nd, c, tone), e2f.rgba(0.03, 0.03, 0.034)))
    nd.set(b, "Roughness", nd.math("ADD", 0.30, nd.math("MULTIPLY", wn.outputs["Value"], 0.16)))
    nd.set(b, "Normal", nd.bump(nd.math("SUBTRACT", 1.0, line), strength=0.5, distance=0.004))
    heat = ep._value(nd, "heat", 0.0)
    leg = _gauss(nd, nd.math("PINGPONG", x, 1.05), 0.52)
    zz = nd.math("ABSOLUTE", nd.math("DIVIDE", nd.math("SUBTRACT", z, 2.35), 1.80))
    away = nd.math("MULTIPLY", nd.math("POWER", zz, 5.0), 0.30)
    k = nd.math("SUBTRACT", nd.math("ADD", 0.27, nd.math("MULTIPLY", leg, 0.66)), away)
    k = nd.math("ADD", k, nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(2.6, 4.0, 0.6, co), 0.5), 0.34))
    k = nd.math("SUBTRACT", k, nd.math("MULTIPLY", line, 0.16))
    nd.set(b, "Emission Color", _hot(nd, nd.math("MULTIPLY", k, heat, clamp=True)))
    nd.set(b, "Emission Strength", 1.0)
    return mat


def _burn_mask(nd, co, burn):
    """Ragged scorched patches in leg coordinates, different on each leg: (mask 0..~1, its noise)."""
    at = _xyz(nd, nd.new("ShaderNodeObjectInfo").outputs["Location"])[0]
    rag = nd.new("ShaderNodeTexNoise", noise_dimensions="4D", inputs={"Scale": 3.4, "Detail": 8.0, "Roughness": 0.70, "W": nd.math("MULTIPLY", at, 3.7)})
    nd.l.new(co, rag.inputs["Vector"])
    m = 0.0
    for c, s in (((0.45, -0.80, 2.98), 0.52), ((-0.12, -0.92, 1.80), 0.40)):
        v = nd.new("ShaderNodeVectorMath", operation="DISTANCE")
        nd.set(v, 0, co)
        nd.set(v, 1, c)
        m = nd.math("MAXIMUM", m, _gauss(nd, v.outputs["Value"], s))
    k = _smooth(nd, rag.outputs[0], 0.34, 0.68)
    return nd.math("MULTIPLY", nd.math("MULTIPLY", m, nd.math("ADD", 0.12, nd.math("MULTIPLY", k, 0.95))), burn), rag.outputs[0]


def mat_coil(name, z_top, heat_mid, heat_end, flow=True, pitch=0.070):
    """Copper disc winding (object coordinates: the leg's axis is the object's z axis): turns, tarnish, gold current
    running round it, heat, burn marks."""
    mat, nd, b = e2f.material(name, Metallic=1.0)
    co = e2f.object_coords(nd)
    x, y, z = _xyz(nd, co)
    r = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", x, x), nd.math("MULTIPLY", y, y)))
    ang = nd.math("DIVIDE", nd.math("ARCTAN2", y, x), 2 * PI)
    disc = nd.math("FLOOR", nd.math("DIVIDE", nd.math("SUBTRACT", z, Z_LO), pitch))
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    nd.set(wn, "W", disc)
    n = nd.noise(4.0, 6.0, 0.62, co)
    base = nd.mix(nd.math("MULTIPLY", n, 0.75), e2f.rgba(0.80, 0.31, 0.135), e2f.rgba(0.36, 0.115, 0.05))
    base = _scale(nd, base, nd.math("ADD", 0.74, nd.math("MULTIPLY", wn.outputs["Value"], 0.26)))
    # turns: fine grooves round the disc's edge and across its faces
    g = nd.math("ABSOLUTE", nd.math("SINE", nd.math("MULTIPLY", nd.math("ADD", r, z), PI / 0.0175)))
    groove = nd.math("LESS_THAN", g, 0.30)
    base = nd.mix(nd.math("MULTIPLY", groove, 0.55), base, e2f.rgba(0.10, 0.03, 0.015))
    # burn: scorched patches around two points of the winding
    burn = ep._value(nd, "burn", 0.0)
    m, rag = _burn_mask(nd, co, burn)
    char = _smooth(nd, m, 0.34, 0.47)
    tint = _smooth(nd, m, 0.10, 0.33)
    base = nd.mix(nd.math("MULTIPLY", tint, 0.85), base, e2f.rgba(0.105, 0.045, 0.060))
    nd.set(b, "Base Color", nd.mix(char, base, e2f.gray(0.010)))
    nd.set(b, "Metallic", nd.math("SUBTRACT", 1.0, char))
    nd.set(b, "Roughness", nd.mixf(char, nd.math("ADD", 0.22, nd.math("MULTIPLY", n, 0.20)), 0.92))
    nd.set(b, "Normal", nd.bump(nd.math("ADD", nd.math("MULTIPLY", g, 0.5), nd.math("MULTIPLY", nd.math("MULTIPLY", rag, char), 3.0)), strength=0.45, distance=0.004))
    rim = _gauss(nd, nd.math("SUBTRACT", m, 0.42), 0.035)
    rim = nd.math("MULTIPLY", rim, nd.math("MULTIPLY", _smooth(nd, nd.noise(7.0, 3.0, 0.6, co), 0.50, 0.66), burn))
    # heat
    heat = ep._value(nd, "heat", 0.0)
    e = nd.math("ABSOLUTE", nd.math("DIVIDE", nd.math("SUBTRACT", z, (Z_LO + z_top) / 2), (z_top - Z_LO) / 2))
    k = nd.math("ADD", heat_mid, nd.math("MULTIPLY", nd.math("POWER", e, 3.0), heat_end - heat_mid))
    k = nd.math("ADD", k, nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(2.2, 4.0, 0.6, co), 0.5), 0.30))
    k = nd.math("SUBTRACT", k, nd.math("MULTIPLY", groove, 0.07))
    em = _hot(nd, nd.math("MULTIPLY", k, heat, clamp=True))
    em = _add(nd, em, _scale(nd, (2.2, 0.36, 0.02), rim))
    if flow:
        # the current: it enters at the top; bright runs of light follow each other round the discs
        dc = ep._value(nd, "dc", 0.0)
        ph = ep._value(nd, "dc_phase", 0.0)
        front = nd.math("SUBTRACT", Z_HI + 0.05, nd.math("MULTIPLY", nd.math("DIVIDE", nd.math("SUBTRACT", dc, F_BUS), 1.0 - F_BUS), Z_HI - Z_LO + 0.25))
        on = _smooth(nd, nd.math("SUBTRACT", z, front), 0.0, 0.16)
        s = nd.math("FRACT", nd.math("SUBTRACT", nd.math("ADD", nd.math("MULTIPLY", ang, 2.0), nd.math("MULTIPLY", disc, 0.23)), nd.math("MULTIPLY", ph, 0.60)))
        bead = nd.math("MULTIPLY", nd.math("POWER", s, 6.0), _smooth(nd, nd.math("SUBTRACT", 1.0, s), 0.0, 0.10))
        q = nd.math("ADD", 0.035, nd.math("MULTIPLY", bead, 2.6))
        q = nd.math("MULTIPLY", nd.math("MULTIPLY", q, on), nd.math("GREATER_THAN", r, 0.80))
        q = nd.math("MULTIPLY", q, nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", groove, 0.6)))
        em = _add(nd, em, _scale(nd, (1.0, 0.40, 0.030), q))
    nd.set(b, "Emission Color", em)
    nd.set(b, "Emission Strength", 1.0)
    return mat


def mat_board(name, color, rough=0.75, heat=0.0, burn=False):
    """Pressboard: tan, fibrous. heat > 0: it browns and glows a little from behind when the core is hot."""
    mat, nd, b = e2f.material(name, Roughness=rough)
    co = e2f.object_coords(nd)
    mp = nd.new("ShaderNodeMapping")
    nd.l.new(co, mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (30.0, 30.0, 3.0)
    f = nd.noise(1.0, 6.0, 0.7, mp.outputs[0])
    slow = nd.noise(3.0, 4.0, 0.6, co)
    c = nd.mix(nd.math("MULTIPLY", nd.math("ADD", f, slow), 0.42), e2f.rgba(*color), e2f.rgba(color[0] * 0.55, color[1] * 0.46, color[2] * 0.38))
    if heat:
        h = ep._value(nd, "heat", 0.0)
        c = nd.mix(nd.math("MULTIPLY", h, 0.75), c, e2f.rgba(0.05, 0.022, 0.010))
        t = nd.math("MULTIPLY", nd.math("MULTIPLY", h, heat), nd.math("ADD", 0.70, nd.math("MULTIPLY", slow, 0.6)), clamp=True)
        nd.set(b, "Emission Color", _hot(nd, t))
        nd.set(b, "Emission Strength", 1.0)
    if burn:
        m, _ = _burn_mask(nd, co, ep._value(nd, "burn", 0.0))
        c = nd.mix(_smooth(nd, m, 0.15, 0.42), c, e2f.gray(0.012))
    nd.set(b, "Base Color", c)
    nd.set(b, "Normal", nd.bump(f, strength=0.25, distance=0.002))
    return mat


def mat_wrap():
    """Crepe paper tape wound round a lead (UV.x = meters along it)."""
    mat, nd, b = e2f.material("xi_wrap", Roughness=0.78)
    u, _, _ = _xyz(nd, nd.new("ShaderNodeUVMap").outputs["UV"])
    t = nd.math("DIVIDE", u, 0.052)
    fr = nd.math("FRACT", t)
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    nd.set(wn, "W", nd.math("FLOOR", t))
    c = nd.mix(wn.outputs["Value"], e2f.rgba(0.50, 0.33, 0.165), e2f.rgba(0.38, 0.235, 0.105))
    nd.set(b, "Base Color", nd.mix(nd.math("LESS_THAN", fr, 0.12), c, e2f.rgba(0.17, 0.095, 0.04)))
    nd.set(b, "Normal", nd.bump(nd.math("ADD", fr, nd.math("MULTIPLY", nd.noise(90.0, 3.0), 0.5)), strength=0.55, distance=0.008))
    return mat


def mat_gold(name, u_front):
    """The steady current along a lead: a gold sheath with slow bright runs; clear beyond its front.
    UV.x = meters from the ground plate; u_front(nd, dc) gives how far the front is."""
    mat = ep.mat_flow(name, (1.0, 0.42, 0.045), base=0.62, peak=1.7, spacing=0.62, bead=0.55, hot=(1.0, 0.60, 0.14), whiten=0.7)
    nd = e2f.Nodes(mat.node_tree)
    nd.n["phase"].name = "dc_phase"
    em = ep._output(nd).inputs["Surface"].links[0].from_socket
    u, _, _ = _xyz(nd, nd.new("ShaderNodeUVMap").outputs["UV"])
    _see_through(nd, _smooth(nd, nd.math("SUBTRACT", u_front(nd, ep._value(nd, "dc", 0.0)), u), 0.0, 0.35), em)
    return mat


def mat_melt():
    """Copper that has run and set again: scorched outside, still glowing in the folds."""
    mat, nd, b = e2f.material("xi_melt", Metallic=0.8)
    n = nd.noise(14.0, 6.0, 0.65, e2f.object_coords(nd))
    nd.set(b, "Base Color", nd.mix(n, e2f.rgba(0.30, 0.10, 0.045), e2f.rgba(0.02, 0.014, 0.012)))
    nd.set(b, "Roughness", nd.math("ADD", 0.22, nd.math("MULTIPLY", n, 0.5)))
    nd.set(b, "Normal", nd.bump(n, strength=0.6, distance=0.012))
    k = nd.math("MULTIPLY", nd.math("ADD", 0.02, nd.math("MULTIPLY", _smooth(nd, n, 0.30, 0.72), 0.92)), ep._value(nd, "burn", 0.0), clamp=True)
    nd.set(b, "Emission Color", _hot(nd, k))
    nd.set(b, "Emission Strength", 1.0)
    return mat


def mat_ribbon():
    mat, nd = _emissive_mat("xi_ribbon")
    u, v, _ = _xyz(nd, nd.new("ShaderNodeUVMap").outputs["UV"])
    ac = ep._value(nd, "ac", 1.0)
    ends = nd.math("MULTIPLY", nd.math("MULTIPLY", u, 40.0, clamp=True), nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, u), 2.6, clamp=True))
    c = nd.math("SUBTRACT", 1.0, nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("MULTIPLY", v, 2.0), 1.0)))         # 1 in the middle, 0 at the edges
    edge = nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", c, 5.0, clamp=True))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", nd.mix(nd.math("MULTIPLY", c, 0.30), e2f.rgba(0.008, 0.10, 1.0), e2f.rgba(0.05, 0.34, 1.0)))
    nd.set(em, "Strength", nd.math("ADD", 1.5, nd.math("MULTIPLY", edge, 1.5)))
    _see_through(nd, nd.math("MULTIPLY", nd.math("MULTIPLY", ends, ac), nd.math("ADD", 0.72, nd.math("MULTIPLY", edge, 0.28))), em.outputs[0])
    return mat


def mat_smoke():
    """Thin smoke on an upright card (UV 0..1): drawn-out noise that climbs, lit orange from below."""
    mat, nd = _emissive_mat("xi_smoke")
    u, v, _ = _xyz(nd, nd.new("ShaderNodeUVMap").outputs["UV"])
    heat, ph = ep._value(nd, "heat", 0.0), ep._value(nd, "smoke_phase", 0.0)
    info = nd.new("ShaderNodeObjectInfo")

    def vec(a, b, c):
        n = nd.new("ShaderNodeCombineXYZ")
        for i, q in enumerate((a, b, c)):
            nd.set(n, i, q)
        return n.outputs[0]

    seed = nd.math("MULTIPLY", info.outputs["Random"], 40.0)
    climb = nd.math("SUBTRACT", v, ph)
    warp = nd.noise(1.0, 2.0, 0.5, vec(nd.math("MULTIPLY", u, 1.6), nd.math("MULTIPLY", climb, 2.0), seed))
    uu = nd.math("ADD", u, nd.math("MULTIPLY", nd.math("SUBTRACT", warp, 0.5), nd.math("ADD", 0.15, nd.math("MULTIPLY", v, 0.75))))
    a = _smooth(nd, nd.noise(1.0, 5.0, 0.55, vec(nd.math("MULTIPLY", uu, 7.0), nd.math("MULTIPLY", climb, 2.2), seed)), 0.40, 0.72)
    side = _gauss(nd, nd.math("SUBTRACT", uu, 0.5), 0.20)
    margin = nd.math("MULTIPLY", nd.math("MULTIPLY", u, 8.0, clamp=True), nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, u), 8.0, clamp=True))
    fade = nd.math("MULTIPLY", nd.math("MULTIPLY", v, 8.0, clamp=True), nd.math("POWER", nd.math("SUBTRACT", 1.0, v, clamp=True), 1.4))
    al = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", a, side), nd.math("MULTIPLY", fade, margin)), nd.math("MULTIPLY", heat, 1.15), clamp=True)
    em = nd.new("ShaderNodeEmission")
    up = nd.math("POWER", v, 0.45)
    nd.set(em, "Color", nd.mix(up, e2f.rgba(1.0, 0.24, 0.06), e2f.rgba(0.30, 0.29, 0.30)))
    nd.set(em, "Strength", nd.mixf(up, 1.1, 0.62))
    _see_through(nd, al, em.outputs[0])
    return mat


def _materials(M):
    lead_len = _length(_lead_path())
    bus_len = _length(_bus_path())

    def front(nd, dc):
        a = nd.math("MULTIPLY", nd.math("DIVIDE", dc, F_LEAD, clamp=True), lead_len)
        b = nd.math("MULTIPLY", nd.math("DIVIDE", nd.math("SUBTRACT", dc, F_LEAD), F_BUS - F_LEAD, clamp=True), bus_len + 1.0)
        return nd.math("ADD", a, b)

    M.update({
        "xi_core": mat_core(),
        "xi_hv": mat_coil("xi_hv", Z_HI, 0.15, 0.56),
        "xi_hv_cut": mat_coil("xi_hv_cut", HV_TOPS[2], 0.24, 0.66),
        "xi_lv": mat_coil("xi_lv", 2.98, 0.58, 0.86, flow=False, pitch=0.050),
        "xi_board": mat_board("xi_board", (0.33, 0.205, 0.095), burn=True),
        "xi_barrier": mat_board("xi_barrier", (0.38, 0.245, 0.12), heat=0.34),
        "xi_wood": mat_board("xi_wood", (0.36, 0.215, 0.10), 0.6),
        "xi_wrap": mat_wrap(),
        "xi_clamp": X._paint("xi_clamp", (0.055, 0.075, 0.085), 0.42),
        "xi_inside": e2f.mat_plain("xi_inside", (0.50, 0.50, 0.47), rough=0.45),
        "xi_cut": e2f.mat_plain("xi_cut", (0.74, 0.73, 0.69), rough=0.40),
        "xi_band": e2f.mat_plain("xi_band", (0.22, 0.13, 0.05), rough=0.35),
        "xi_melt": mat_melt(),
        "xi_gold_in": mat_gold("xi_gold_in", front),
        "xi_gold_rest": mat_gold("xi_gold_rest", front),
        "xi_ribbon": mat_ribbon(),
        "xi_smoke": mat_smoke(),
    })


# ----------------------------------------------------------------------------- paths


def _length(pts):
    return sum((Vector(b) - Vector(a)).length for a, b in zip(pts, pts[1:]))


def _lead_path():
    return ep.fillet(X.LEAD, 0.30, 12)


def _bus_path():
    nx, ny = X.NEUTRAL[0], X.NEUTRAL[1]
    return ep.fillet([(nx, ny, X.ZT), (nx, ny, 4.27), (nx, BUS_Y, 4.12), (nx, BUS_Y, BUS_Z), (LEGS[0] + 0.40, BUS_Y, BUS_Z)], 0.16, 8)


def _tap_path(i):
    """From the bus down to the top of a winding."""
    x = LEGS[i] + 0.40
    return ep.fillet([(x, BUS_Y, BUS_Z), (x, BUS_Y - 0.03, HV_TOPS[i] + 0.16), (x + 0.02, BUS_Y + 0.02, HV_TOPS[i] - 0.03)], 0.10, 6)


def _hv_path(i):
    """From the top of a winding, over the yoke, to the high-voltage bushing."""
    x, zt = LEGS[i], HV_TOPS[i]
    return ep.fillet([(x - 0.36, -0.79, zt - 0.03), (x - 0.36, -0.76, zt + 0.22), (x - 0.34, -0.62, 3.62), (x - 0.20, -0.50, 4.24), (x, 0.10, 4.31), (x, X.HV_Y, 4.31), (x, X.HV_Y, X.ZT)], 0.16, 8)


# ----------------------------------------------------------------------------- building


def _core(T):
    P = Parts()
    k = "xi_core"
    for y0, y1, h in STEPS:
        for s in ((1,) if y0 == 0 else (1, -1)):
            yy = (-y1, y1) if y0 == 0 else ((y0, y1) if s > 0 else (-y1, -y0))
            size_y, cy = yy[1] - yy[0], (yy[0] + yy[1]) / 2
            for z in (YOKE_LO, YOKE_HI):
                P.box(k, (2 * (LEGS[2] + h), size_y, 2 * h), (0, cy, z))
            a, b = YOKE_LO + h + 0.003, YOKE_HI - h - 0.003
            for x in LEGS:
                P.box(k, (2 * h, size_y, b - a), (x, cy, (a + b) / 2))
    T["core"] = P.finish(T["name"] + "_core", T["col"], T["M"], T["root"], bevel={k: 0.003})[k]
    # clamps, tie bolts, feet
    P = Parts()
    for s in (-1, 1):
        for z in (YOKE_LO - 0.27, YOKE_HI + 0.27):
            y = s * 0.43
            P.box("xi_clamp", (5.35, 0.028, 0.20), (0, y, z))
            for q in (-0.10, 0.10):
                P.box("xi_clamp", (5.35, 0.10, 0.024), (0, y + s * 0.045, z + q))
            P.box("xi_wood", (5.20, 0.10, 0.15), (0, s * 0.366, z))
            for i in range(9):
                x = -2.56 + i * 0.64
                P.cyl("xf_steel", (x, y, z), (x, y + s * 0.060, z), 0.028, 6)
                if i < 8:
                    P.box("xi_clamp", (0.018, 0.09, 0.18), (x + 0.32, y + s * 0.05, z))
        for x in (-2.30, -0.75, 0.75, 2.30):
            P.box("xi_clamp", (0.16, 0.16, 0.20), (x, s * 0.47, 0.46))
    P.finish(T["name"] + "_frame", T["col"], T["M"], T["root"], bevel={"xi_clamp": 0.004, "xi_wood": 0.004})


def _disc(P, key, z, h, r0, r1, seg=80):
    e = min(0.008, h * 0.3)
    P.lathe(key, [(z, r0), (z, r1 - e), (z + e, r1), (z + h - e, r1), (z + h, r1 - e), (z + h, r0)], (0, 0, 0), seg=seg)


def _winding(T, i):
    """One leg's windings. The object's origin is on the leg's axis, so its materials work in leg coordinates."""
    M, name = T["M"], f"{T['name']}_leg{i}"
    zt = HV_TOPS[i]
    step = i == 2
    rnd = random.Random(i + 3)
    P = Parts()
    pitch = 0.070
    n = round((zt - Z_LO) / pitch)
    key = "xi_hv_cut" if step else "xi_hv"
    for k in range(n):
        _disc(P, key, Z_LO + k * pitch, 0.054, 0.74, 0.93 + rnd.uniform(-0.002, 0.002))
    for k in range(0, n - 1):                                                   # crossovers from disc to disc
        t = math.radians((-62 if k % 2 else -76) + rnd.uniform(-2, 2))
        d = Vector((math.cos(t), math.sin(t), 0))
        P.beam(key, d * 0.934 + Vector((0, 0, Z_LO + k * pitch + 0.030)), d * 0.934 + Vector((0.05, 0.02, Z_LO + (k + 1) * pitch + 0.024)), 0.030, 0.010)
    S = Parts()
    for k in range(n - 1):                                                      # pressboard spacers in the oil gaps
        for q in range(16):
            t = 2 * PI * (q + 0.5) / 16
            S.box("xi_board", (0.205, 0.045, 0.0156), (math.cos(t) * 0.845, math.sin(t) * 0.845, Z_LO + k * pitch + 0.062), rot=(0, 0, t))
    for q in range(16):                                                         # the sticks they hang on
        t = 2 * PI * (q + 0.5) / 16
        S.box("xi_board", (0.022, 0.05, zt - Z_LO + 0.05), (math.cos(t) * 0.722, math.sin(t) * 0.722, (zt + Z_LO) / 2 + 0.015), rot=(0, 0, t))
    S.lathe("xi_board", [(Z_LO - 0.052, 0.42), (Z_LO - 0.052, 0.97), (Z_LO - 0.012, 0.97), (Z_LO - 0.012, 0.42)], seg=80)
    lv_top, bar_top = (2.98, 2.66) if step else (Z_HI - 0.02, Z_HI + 0.03)
    S.lathe("xi_barrier", [(Z_LO - 0.01, 0.672), (Z_LO - 0.01, 0.700), (bar_top, 0.700), (bar_top, 0.672)], seg=80)
    if not step:
        for q in range(16):
            t = 2 * PI * (q + 0.5) / 16
            S.box("xi_board", (0.24, 0.07, 0.030), (math.cos(t) * 0.845, math.sin(t) * 0.845, zt + 0.006), rot=(0, 0, t))
        S.lathe("xi_board", [(zt + 0.021, 0.45), (zt + 0.021, 0.95), (zt + 0.070, 0.95), (zt + 0.070, 0.45)], seg=80)
    else:                                                                       # pressboard sleeve round the bare leg's foot
        S.lathe("xi_barrier", [(Z_LO - 0.01, 0.405), (Z_LO - 0.01, 0.425), (3.07, 0.425), (3.07, 0.405)], seg=64)
        for q in range(14):
            t = 2 * PI * (q + 0.5) / 14
            S.box("xi_board", (0.028, 0.04, bar_top - Z_LO), (math.cos(t) * 0.655, math.sin(t) * 0.655, (bar_top + Z_LO) / 2), rot=(0, 0, t))
        for z in (3.14, 3.29):                                                  # resin bands on the bare steel
            S.lathe("xi_band", [(z, 0.36), (z, 0.402), (z + 0.045, 0.402), (z + 0.045, 0.36)], seg=48)
    lp = 0.050
    L = Parts()
    for k in range(round((lv_top - Z_LO) / lp)):
        _disc(L, "xi_lv", Z_LO + k * lp, 0.042, 0.445, 0.632, 64)
    objs = []
    for Q, tail in ((P, "_hv"), (S, "_board"), (L, "_lv")):
        objs += list(Q.finish(name + tail, T["col"], M, T["root"]).values())
    for o in objs:
        o.location = (LEGS[i], 0, 0)
    return objs[0]


def _leads(T):
    M, col, root, nm = T["M"], T["col"], T["root"], T["name"]
    for i in range(3):
        ep.flow_tube(f"{nm}_hvlead{i}", _hv_path(i), 0.052, col, M["xi_wrap"], 20, root)
    P = Parts()
    P.sweep("xf_copper", _bus_path(), 0.027, 14)
    for i in range(3):
        P.sweep("xf_copper", _tap_path(i), 0.022, 14)
    for x in (-1.05, 1.05, 2.86):                                                # maple cleats that hold the bus off the clamp
        P.box("xi_wood", (0.075, 0.40, 0.065), (x, BUS_Y + 0.155, BUS_Z + 0.062))
        P.box("xi_wood", (0.075, 0.12, 0.050), (x, BUS_Y, BUS_Z - 0.050))
        if x < 2.6:
            P.box("xi_wood", (0.075, 0.055, 0.26), (x, -0.505, BUS_Z + 0.15))
        for s in (-1, 1):
            P.cyl("xf_steel", (x, BUS_Y + s * 0.045, BUS_Z - 0.083), (x, BUS_Y + s * 0.045, BUS_Z + 0.105), 0.010, 8)
    P.box("xi_wood", (0.32, 0.075, 0.065), (2.74, -0.60, BUS_Z + 0.062))
    P.cyl("xf_copper", (*X.NEUTRAL[:2], 4.36), (*X.NEUTRAL[:2], 4.46), 0.055, 20)
    P.finish(nm + "_bus", col, M, root, bevel={"xi_wood": 0.004})
    # the joints: crimped sleeves, and the same joints melted
    T["joints_ok"], T["joints_melted"] = [], []
    for i in range(3):
        c = Vector((LEGS[i] + 0.40, BUS_Y, BUS_Z))
        P = Parts()
        P.cyl("xf_copper", c + Vector((-0.09, 0, 0)), c + Vector((0.09, 0, 0)), 0.044, 24)
        P.cyl("xf_copper", c + Vector((0, 0, -0.12)), c, 0.036, 24)
        for q in (-0.05, 0.05):
            P.cyl("xf_steel", c + Vector((q, -0.055, 0)), c + Vector((q, 0.055, 0)), 0.013, 6)
        T["joints_ok"] += list(P.finish(f"{nm}_joint{i}", col, M, root).values())
        T["joints_melted"].append(_melted(f"{nm}_melt{i}", c, col, M, root, i))
    _show(T["joints_melted"], False)


def _melted(name, c, col, M, root, seed):
    """A lump of run copper with drips: blobs fused into one skin."""
    rnd = random.Random(seed + 11)
    bm = bmesh.new()

    def blob(p, r, stretch=1.0):
        out = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
        for v in out["verts"]:
            v.co = Vector((v.co.x, v.co.y, v.co.z * stretch)) + Vector(p)

    for _ in range(9):
        blob((rnd.uniform(-0.13, 0.13), rnd.uniform(-0.065, 0.045), rnd.uniform(-0.05, 0.035)), rnd.uniform(0.045, 0.072))
    for k in range(4):
        x, y, L = -0.10 + 0.066 * k + rnd.uniform(-0.015, 0.015), rnd.uniform(-0.03, 0.03), rnd.uniform(0.09, 0.24)
        for q in range(10):
            blob((x, y, -0.04 - L * q / 9), 0.026 - 0.012 * q / 9, 1.3)
        blob((x, y, -0.05 - L), 0.021, 1.35)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M["xi_melt"])
    o = e2f.link(bpy.data.objects.new(name, me), col)
    r = o.modifiers.new("skin", "REMESH")
    r.mode = "VOXEL"
    r.voxel_size = 0.009
    r.use_smooth_shade = True
    s = o.modifiers.new("soft", "SMOOTH")
    s.factor, s.iterations = 0.5, 6
    o.location = c
    o.parent = root
    return o


def _cutfaces(T):
    """The pale painted edge of every sawn plate, and the tank's light inside paint."""
    P = Parts()
    w, e = X.WALL + 0.006, 0.010
    yf, xe, zl = X.TY - X.WALL / 2, X.TX - X.WALL / 2, X.ZT - 0.05
    cx, s = X.CUT_X, X.SILL
    P.box("xi_cut", (e, w, zl - s), (cx + e / 2, -yf, (zl + s) / 2))
    P.box("xi_cut", (X.TX - cx + 0.003, w, e), ((X.TX + cx + 0.003) / 2, -yf, s + e / 2))
    P.box("xi_cut", (w, X.TY - X.WALL, e), (xe, -(X.TY - X.WALL) / 2, s + e / 2))
    P.box("xi_cut", (w, e, zl - s), (xe, -e / 2, (zl + s) / 2))
    F = X.TX + 0.11
    P.box("xi_cut", (F - cx, e, 0.056), ((F + cx) / 2, -e / 2, X.ZT - 0.025))
    P.box("xi_cut", (e, X.TY + 0.11, 0.056), (cx + e / 2, -(X.TY + 0.11) / 2, X.ZT - 0.025))
    t = 0.006
    zb = X.Z0 + 0.08
    P.box("xi_inside", (2 * X.TX - 0.13, t, zl - zb), (0, X.TY - X.WALL - t / 2, (zl + zb) / 2))
    P.box("xi_inside", (t, 2 * X.TY - 0.13, zl - zb), (-X.TX + X.WALL + t / 2, 0, (zl + zb) / 2))
    P.box("xi_inside", (cx + X.TX - 0.07, t, zl - zb), ((cx - X.TX) / 2 + 0.03, -X.TY + X.WALL + t / 2, (zl + zb) / 2))
    P.box("xi_inside", (t, X.TY - 0.07, zl - zb), (X.TX - X.WALL - t / 2, X.TY / 2 - 0.03, (zl + zb) / 2))
    P.box("xi_inside", (2 * X.TX - 0.13, 2 * X.TY - 0.13, t), (0, 0, zb + t / 2))
    P.finish(T["name"] + "_cutface", T["col"], T["M"], T["root"])


def _ribbon(T, length=13.0, width=0.17, n=520):
    """The blue wave: a flat strip along local -X from the left high-voltage terminal, waved by a node group."""
    col, M = T["col"], T["M"]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    rows = [[bm.verts.new((-length * i / n, w * width * 0.80, w * width * 0.60)) for w in (-0.5, 0.0, 0.5)] for i in range(n + 1)]
    for i in range(n):
        for j in range(2):
            f = bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
            f.smooth = True
            for lp, q in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uv].uv = (q[0] / n, q[1] / 2)
    me = bpy.data.meshes.new(T["name"] + "_ribbon")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M["xi_ribbon"])
    o = e2f.link(bpy.data.objects.new(T["name"] + "_ribbon", me), col)
    x, y, z = T["hv"][0]
    o.location = (x - 0.05, y, z - 0.03)
    o.parent = T["root"]
    ng = bpy.data.node_groups.new(T["name"] + "_wave", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = e2f.Nodes(ng)
    gi, go, sp = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput"), nd.new("GeometryNodeSetPosition")
    sx, _, _ = _xyz(nd, nd.new("GeometryNodeInputPosition").outputs[0])
    d = nd.math("MULTIPLY", sx, -1.0)
    ph, dis, amp = ep._value(nd, "ac_phase", 0.0), ep._value(nd, "distort", 0.0), ep._value(nd, "amp", 0.62)
    t = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("DIVIDE", d, 2.3), ph), 2 * PI)
    two = nd.math("MULTIPLY", nd.math("COSINE", nd.math("MULTIPLY", t, 2.0)), 0.40)
    three = nd.math("MULTIPLY", nd.math("SINE", nd.math("ADD", nd.math("MULTIPLY", t, 3.0), 0.7)), 0.20)
    w = nd.math("ADD", nd.math("MULTIPLY", nd.math("SINE", t), nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", dis, 0.22))), nd.math("MULTIPLY", nd.math("ADD", two, three), dis))
    env = nd.math("MULTIPLY", d, 0.75, clamp=True)
    off = nd.new("ShaderNodeCombineXYZ")
    nd.set(off, "Z", nd.math("MULTIPLY", nd.math("MULTIPLY", w, env), amp))
    nd.l.new(gi.outputs[0], sp.inputs["Geometry"])
    nd.l.new(off.outputs[0], sp.inputs["Offset"])
    nd.l.new(sp.outputs[0], go.inputs[0])
    o.modifiers.new("wave", "NODES").node_group = ng
    T["ribbon"], T["wave"] = o, ng


def _smoke(T):
    out = []
    for i, (x, y, z, w, h) in enumerate(((2.10, -0.25, 3.05, 1.5, 4.3), (0.55, -0.75, 3.35, 1.3, 3.6), (1.25, -0.55, 3.2, 1.2, 4.0))):
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        f = bm.faces.new([bm.verts.new(p) for p in ((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h))])
        for lp, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = q
        me = bpy.data.meshes.new(f"{T['name']}_smoke{i}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(T["M"]["xi_smoke"])
        o = e2f.link(bpy.data.objects.new(me.name, me), T["col"])
        o.location, o.rotation_euler = (x, y, z), (0, 0, math.radians(28))      # turned toward the usual camera
        o.parent = T["root"]
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        out.append(o)
    _show(out, False)
    T["smoke"] = out


def _heat_lights(T):
    k = (T["scale"] / 0.5) ** 2
    red = (1.0, 0.20, 0.02)
    out = []
    for i, (p, w, r) in enumerate((((1.05, -0.62, 2.75), 4.5, 0.18), ((-1.05, -0.62, 2.75), 4, 0.18), ((2.95, -0.30, 2.6), 3.5, 0.18), ((1.05, 0.95, 3.2), 5, 0.2), ((3.0, 0.75, 2.2), 3, 0.15))):
        o = ep.point_light(f"{T['name']}_hot{i}", p, 0.0, red, r * T["scale"] * 2, T["col"], T["root"])
        o.visible_camera = o.visible_glossy = False
        out.append((o, w * k))
    # what the open side throws on the floor in front
    o = e2f.area_light(f"{T['name']}_hot_floor", (0.9, -1.35, 2.3), (1.4, -4.2, 0.0), (4.6 * T["scale"], 1.6 * T["scale"]), 0.0, red, T["col"])
    o.parent = T["root"]
    o.visible_camera = o.visible_glossy = False
    out.append((o, 110 * k))
    T["heat_lights"] = out


def build_inside(T, blocker=False):
    M, col, root, nm = T["M"], T["col"], T["root"], T["name"]
    _materials(M)
    T["blocked"] = blocker
    _core(T)
    T["coils"] = [_winding(T, i) for i in range(3)]
    _leads(T)
    _cutfaces(T)
    path = _lead_path()
    if blocker:
        path = [X.LEAD[0], (X.LEAD_X, X.LEAD_Y, X.BLOCK_Z[0])]
    T["flow"] = {"in": [ep.flow_tube(nm + "_gold_in", path, X.LEAD_R + 0.006, col, M["xi_gold_in"], 16, root)], "rest": []}
    if not blocker:
        L, B = _length(path), _length(_bus_path())
        rest = T["flow"]["rest"]
        rest.append(ep.flow_tube(nm + "_gold_bus", _bus_path(), 0.033, col, M["xi_gold_rest"], 14, root, u0=L))
        for i in range(3):
            rest.append(ep.flow_tube(f"{nm}_gold_tap{i}", _tap_path(i), 0.028, col, M["xi_gold_rest"], 14, root, u0=L + B - (LEGS[i] - LEGS[0])))
    _ribbon(T)
    _smoke(T)
    _heat_lights(T)


# ----------------------------------------------------------------------------- effects


_COILS = ("xi_hv", "xi_hv_cut")
FX = {
    "dc": ("xi_gold_in", "xi_gold_rest", *_COILS), "dc_phase": ("xi_gold_in", "xi_gold_rest", *_COILS),
    "heat": ("xi_core", "xi_lv", *_COILS, "xi_barrier", "xi_smoke"), "smoke_phase": ("xi_smoke",),
    "burn": (*_COILS, "xi_board", "xi_melt"), "ac": ("xi_ribbon",), "ac_phase": (), "distort": (),
}


def fx_sockets(T, name):
    """Every node socket that carries an effect (all get the same value)."""
    if name in ("ac_phase", "distort"):
        return [T["wave"].nodes[name].outputs[0]]
    keys = FX[name]
    if T["blocked"] and name == "dc":
        keys = ("xi_gold_in",)
    return [T["M"][k].node_tree.nodes[name].outputs[0] for k in keys]


def _show(objs, on):
    for o in objs:
        o.hide_render = o.hide_viewport = not on


def set_fx(T, name, v):
    for s in fx_sockets(T, name):
        s.default_value = v
    if name == "heat":
        for li, w in T["heat_lights"]:
            li.data.energy = w * v ** 2.2
        _show(T["smoke"], v > 0)
    if name == "burn":
        _show(T["joints_ok"], v <= 0)
        _show(T["joints_melted"], v > 0)


def key_fx(T, name, pts, linear=False):
    pts = sorted(pts)
    socks = fx_sockets(T, name)
    for s in socks:
        for f, v in pts:
            s.default_value = v
            s.keyframe_insert("default_value", frame=f)
    if linear:
        import seq
        for s in socks:
            seq.set_linear(s.id_data, {f for f, _ in pts}, f'nodes["{name}"]')
    if name == "heat":
        for li, w in T["heat_lights"]:
            for f, v in pts:
                e2f.key(li.data, "energy", f, w * v ** 2.2)
    if name in ("heat", "burn"):
        lit = [i for i, (_, v) in enumerate(pts) if v > 0]
        shown = T["smoke"] if name == "heat" else T["joints_melted"]
        gone = [] if name == "heat" else T["joints_ok"]
        if not lit or lit[0] == 0:                                              # one look for the whole range
            _show(shown, bool(lit))
            _show(gone, not lit)
        else:                                                                   # swap as the value leaves zero
            f = pts[lit[0] - 1][0] + 1
            for o in shown:
                e2f.visible(o, f, None)
            for o in gone:
                e2f.visible(o, None, f)


def run_fx(T, name, a, b, per_second, start=0.0):
    """Run a phase steadily from frame a to b (30 fps)."""
    key_fx(T, name, [(a, start), (b, start + per_second * (b - a) / 30.0)], linear=True)


# ----------------------------------------------------------------------------- the voltage gauge


def gauge_angle(v):
    return math.radians(-125 + 250 * v)


def gauge_set(G, v):
    G["needle"].rotation_euler = (0, gauge_angle(v), 0)


def gauge_key(G, pts):
    for f, v in pts:
        e2f.key(G["needle"], "rotation_euler", f, (0, gauge_angle(v), 0))


def build_gauge(name, col, M, loc=(0, 0, 0), yaw=0.0, stand=1.35, r=0.24, value=0.74):
    G = dict(M)
    for k, c, rough in (("g_face", (0.66, 0.65, 0.61), 0.5), ("g_ink", (0.012, 0.012, 0.014), 0.6), ("g_needle", (0.60, 0.02, 0.012), 0.4),
                        ("g_green", (0.03, 0.30, 0.07), 0.5), ("g_red", (0.55, 0.025, 0.015), 0.5), ("g_body", (0.035, 0.038, 0.042), 0.4)):
        G[k] = bpy.data.materials.get(k) or e2f.mat_plain(k, c, rough=rough)
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, math.radians(yaw))
    zc = stand + r
    P = Parts()
    ax = (0, -1, 0)
    c = (0, 0, zc)
    P.lathe("g_body", [(0, 0), (0, 0.23), (0.018, 0.23), (0.030, 0.20), (0.030, 0)], (0, 0.09, 0), seg=64)
    P.cyl("xf_steel", (0, 0.09, 0.02), (0, 0.09, zc), 0.020, 24)
    P.box("g_body", (0.10, 0.09, 0.16), (0, 0.09, zc))
    P.lathe("g_body", [(-0.06, 0), (-0.06, r - 0.01), (-0.02, r + 0.018), (0.034, r + 0.018), (0.034, r + 0.006), (0.0, r + 0.006), (0.0, 0)], c, ax, 96)
    P.lathe("xf_alu", [(0.026, r + 0.004), (0.026, r + 0.028), (0.042, r + 0.022), (0.042, r + 0.004)], c, ax, 96)
    P.lathe("g_face", [(0.0, 0), (0.0, r + 0.005), (0.004, r + 0.005), (0.004, 0)], c, ax, 96)
    P.lathe("xf_steel", [(0.006, 0), (0.006, 0.022), (0.020, 0.017), (0.020, 0)], c, ax, 32)
    sgn = 1 if ep.frame(ax)[1].x > 0 else -1                # which way the lathe's angle turns, seen from the front

    def arc(key, v0, v1, ra, rb):
        a0, a1 = sorted((sgn * math.degrees(gauge_angle(v0)), sgn * math.degrees(gauge_angle(v1))))
        P.lathe(key, [(0.0042, ra), (0.0042, rb), (0.0050, rb), (0.0050, ra)], c, ax, 48, a0=a0, a1=a1)

    arc("g_red", 0.0, 0.45, r * 0.80, r * 0.90)
    arc("g_green", 0.62, 0.86, r * 0.80, r * 0.90)
    for i in range(41):
        a = gauge_angle(i / 40)
        big = i % 5 == 0
        L = r * (0.16 if big else 0.08)
        q = Vector((math.sin(a), 0, math.cos(a))) * (r * 0.965 - L / 2)
        P.box("g_ink", (r * (0.022 if big else 0.011), 0.0010, L), (q.x, -0.0060, zc + q.z), rot=(0, a, 0))
    P.finish(name, col, G, root)
    t = e2f.text(name + "_word", "VOLTAGE", r * 0.17, (0, -0.0052, zc - r * 0.55), 0, col, G["g_ink"], extrude=0.0002)
    t.parent = root
    N = Parts()
    N.box("g_needle", (r * 0.040, 0.003, r * 0.80), (0, -0.0125, r * 0.20))
    N.lathe("g_needle", [(0, 0), (0, r * 0.028), (r * 0.25, 0.0012), (r * 0.25, 0)], (0, -0.0125, r * 0.60), (0, 0, 1), 4, ref=(1, 0, 1))
    needle = N.finish(name + "_needle", col, G, root)["g_needle"]
    needle.location = c
    out = {"root": root, "needle": needle, "face": Vector(loc) + Vector((0, 0, zc))}
    gauge_set(out, value)
    return out
