"""Titan (video 15, photoreal remake): the LAB set's own equipment (the hull itself is in hull.py).

M is the merged dictionary lab.materials() returns (room + hull + these). Local frame of every piece: x to its right,
-y out of its front, z up; yaw 0 faces -Y, +90 faces +X.

  build_monitor_rack(col, M, loc, yaw, name="monrack") -> dict
      The monitoring cabinet: hit counter on top, eight channel traces, a strain bar chart, a signal tower on the roof.
      "lamps" {"green","yellow","red"}: Value node "glow" (0..1) in M["sig_green"/"sig_yellow"/"sig_red"].
      "digits": the text object now showing; set_count(R, 12) changes it; count_steps(R, [(frame, number), ...]) makes
      one text per number and keys which one renders. Channels: M["ch_1".."ch_8"], nodes "live" (1 running, 0 flat and
      gray), "phase", "power". "cable_in": world point where the hull's cable loom arrives.
      "counter", "channels", "tower": world points to aim a camera at.
  build_gauge(name, col, M, loc, yaw, r=.24, top=6000, step=1000, value=0) -> {"root", "needle"}
      needle.rotation_euler.y = gauge_angle(value, top) (clockwise, -135 to +135 degrees).
  build_chamber(name, col, M, loc, ...) -> {"gauge", "model", "axis"}: a steel test vessel cut open toward the camera side (-Y,
      up), with the one-third scale model inside and the dial on a riser.
  build_ring_light(name, col, M, loc, aim, r=.15, power=25) -> {"root", "light"}; brightness M["ringled"] node "power".
  mat_strain_time(name) / mat_strain_depth(name): plots for a screen's UV map. Nodes: "reveal" (0..1 draws them left to
      right), "power", and on the depth plot "bent" (0..1 fades in the bent trace), on the time plot "second" (0..1, the
      second dive's hump).
  build_plot_monitor(name, col, M, loc, mat_key, w, h, yaw) -> screen object: a large monitor on a foot.
"""
import math

import bpy
from mathutils import Vector

import e2f
import engine_lab as elab
import engine_parts as ep
import hull
from engine_parts import PI, Parts
from hull import _vec, _xyz, lamp_mat


# ----------------------------------------------------------------------------- screens


def _screen_mat(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    u, v, _ = _xyz(nd, nd.new("ShaderNodeUVMap").outputs["UV"])
    return mat, nd, u, v


def _screen_out(nd, col, strength):
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", col)
    nd.set(em, "Strength", nd.math("MULTIPLY", ep._value(nd, "power", 1.0), strength))
    nd.l.new(em.outputs[0], ep._output(nd).inputs["Surface"])


def _line(nd, v, y, w):
    d = nd.math("DIVIDE", nd.math("ABSOLUTE", nd.math("SUBTRACT", v, y)), w)
    return nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, d, clamp=True), 2.0, clamp=True)


def _box(nd, x, a, b):
    return nd.math("MULTIPLY", nd.math("GREATER_THAN", x, a), nd.math("LESS_THAN", x, b))


def _smin(nd, a, b, k):
    n = nd.new("ShaderNodeMath", operation="SMOOTH_MIN")
    nd.set(n, 0, a)
    nd.set(n, 1, b)
    n.inputs[2].default_value = k
    return n.outputs[0]


def _plot_base(nd, u, v):
    """Dark ground, a faint grid and two axes. The plot's area is u .09-.95, v .13-.92."""
    gu = nd.math("LESS_THAN", nd.math("FRACT", nd.math("MULTIPLY", nd.math("SUBTRACT", u, 0.09), 10.0)), 0.022)
    gv = nd.math("LESS_THAN", nd.math("FRACT", nd.math("MULTIPLY", nd.math("SUBTRACT", v, 0.13), 6.3)), 0.026)
    inside = nd.math("MULTIPLY", _box(nd, u, 0.09, 0.95), _box(nd, v, 0.13, 0.92))
    grid = nd.math("MULTIPLY", nd.math("MAXIMUM", gu, gv), inside)
    col = nd.mix(nd.math("MULTIPLY", grid, 0.55), e2f.rgba(0.006, 0.012, 0.020), e2f.rgba(0.05, 0.13, 0.17))
    ax = nd.math("MAXIMUM", nd.math("MULTIPLY", _box(nd, u, 0.086, 0.091), _box(nd, v, 0.122, 0.93)), nd.math("MULTIPLY", _box(nd, v, 0.122, 0.130), _box(nd, u, 0.086, 0.955)))
    return nd.mix(ax, col, e2f.rgba(0.55, 0.66, 0.72))


CYAN, GOLD, GREEN = (0.10, 0.80, 1.0), (1.0, 0.50, 0.06), (0.12, 1.0, 0.35)


def mat_strain_time(name="scr_strain_time", strength=1.5):
    """Strain against time: one long hump per dive, each of its own length, so no two line up."""
    mat, nd, u, v = _screen_mat(name)
    col = _plot_base(nd, u, v)
    rev = ep._value(nd, "reveal", 1.0)
    second = ep._value(nd, "second", 1.0)
    shown = nd.math("LESS_THAN", u, nd.math("ADD", 0.09, nd.math("MULTIPLY", rev, 0.87)))
    for a, b, top, c, vis in ((0.11, 0.55, 0.66, CYAN, None), (0.24, 0.90, 0.58, GOLD, second), (0.13, 0.76, 0.50, GREEN, second)):
        s = nd.math("DIVIDE", nd.math("SUBTRACT", u, a), b - a, clamp=True)
        k = _smin(nd, nd.math("MULTIPLY", s, 3.2), nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, s), 2.6), 0.01)
        y = nd.math("ADD", 0.15, nd.math("MULTIPLY", _smin(nd, k, 1.0, 0.35), top))
        m = nd.math("MULTIPLY", nd.math("MULTIPLY", _line(nd, v, y, 0.017), shown), _box(nd, u, a, b))
        if vis is not None:
            m = nd.math("MULTIPLY", m, vis)
        col = nd.mix(m, col, e2f.rgba(*c))
    _screen_out(nd, col, strength)
    return mat


def mat_strain_depth(name="scr_strain_depth", strength=1.5):
    """Strain against depth: many dives on one straight line, and one trace bent near the surface."""
    mat, nd, u, v = _screen_mat(name)
    col = _plot_base(nd, u, v)
    shown = nd.math("LESS_THAN", u, nd.math("ADD", 0.09, nd.math("MULTIPLY", ep._value(nd, "reveal", 1.0), 0.87)))
    bent = ep._value(nd, "bent", 1.0)
    d = nd.math("SUBTRACT", u, 0.09)
    inside = _box(nd, u, 0.092, 0.94)
    for off, c in ((0.0, CYAN), (0.010, (0.10, 0.55, 0.85)), (-0.010, (0.20, 0.95, 0.85))):
        y = nd.math("ADD", 0.15, nd.math("MULTIPLY", d, 0.80 + off))
        col = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", _line(nd, v, y, 0.013), shown), inside), col, e2f.rgba(*c))
    up = nd.math("SUBTRACT", 1.0, nd.math("EXPONENT", nd.math("DIVIDE", d, -0.055)))
    y = nd.math("ADD", nd.math("ADD", 0.15, nd.math("MULTIPLY", d, 0.62)), nd.math("MULTIPLY", up, 0.20))
    m = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", _line(nd, v, y, 0.018), shown), inside), bent)
    col = nd.mix(m, col, e2f.rgba(*GOLD))
    _screen_out(nd, col, strength)
    return mat


def mat_channel(name, seed, strength=1.4):
    """One sensor channel: a trace with short bursts; "live" 0 = a flat gray line."""
    mat, nd, u, v = _screen_mat(name)
    live, phase = ep._value(nd, "live", 1.0), ep._value(nd, "phase", 0.0)
    x = nd.math("ADD", u, phase)
    n = nd.math("SUBTRACT", nd.noise(1.0, 3.0, 0.7, _vec(nd, nd.math("MULTIPLY", x, 55.0), seed * 7.3)), 0.5)
    env = nd.math("POWER", nd.noise(1.0, 1.0, 0.5, _vec(nd, nd.math("MULTIPLY", x, 5.0), seed * 3.1 + 0.4)), 3.0)
    y = nd.math("ADD", 0.5, nd.math("MULTIPLY", nd.math("MULTIPLY", n, nd.math("ADD", 0.10, nd.math("MULTIPLY", env, 7.0))), live))
    c = nd.mix(live, e2f.gray(0.10), e2f.rgba(*GREEN))
    bg = nd.mix(live, e2f.gray(0.010), e2f.rgba(0.005, 0.030, 0.012))
    _screen_out(nd, nd.mix(_line(nd, v, y, 0.075), bg, c), strength)
    return mat


def part_materials():
    M = {
        "sig_green": lamp_mat("sig_green", (0.02, 0.16, 0.05), (0.02, 0.85, 0.10), 1.3, 1.0, 0.25),
        "sig_yellow": lamp_mat("sig_yellow", (0.22, 0.13, 0.01), (1.0, 0.36, 0.0), 1.25, 0.0, 0.25),
        "sig_red": lamp_mat("sig_red", (0.20, 0.015, 0.01), (1.0, 0.012, 0.006), 1.8, 0.0, 0.25),
        "count_digit": lamp_mat("count_digit", (0.2, 0.1, 0.02), (1.0, 0.42, 0.04), 1.5, 1.0),
        "vessel": ep.mat_struct("vessel", (0.10, 0.15, 0.20), rough=0.40),
        "vessel_in": e2f.mat_plain("vessel_in", (0.20, 0.24, 0.27), rough=0.45),
        "vessel_cut": e2f.mat_metal("vessel_cut", (0.52, 0.52, 0.54), rough=0.34, aniso=0.0),
        "dial": e2f.mat_plain("dial", (0.62, 0.62, 0.60), rough=0.5),
        "dial_ink": e2f.mat_plain("dial_ink", (0.012, 0.012, 0.014), rough=0.6),
        "needle": e2f.mat_plain("needle", (0.55, 0.02, 0.012), rough=0.4),
        "dial_glass": e2f.mat_glass("dial_glass", tint=(0.97, 0.99, 1.0)),
        "scr_strain_time": mat_strain_time(),
        "scr_strain_depth": mat_strain_depth(),
    }
    for k in range(1, 9):
        M[f"ch_{k}"] = mat_channel(f"ch_{k}", k)
    ring, sock = e2f.mat_emission("ringled", (1.0, 0.98, 0.95), 1.0)
    nd = e2f.Nodes(ring.node_tree)
    nd.set(sock.node, "Strength", nd.math("MULTIPLY", ep._value(nd, "power", 1.0), 5.0))
    M["ringled"] = ring
    return M


# ----------------------------------------------------------------------------- the monitoring rack


def _count_text(R, n):
    o = e2f.text(f"{R['name']}_count_{n}", str(n), 0.27, R["digit_at"], R["yaw"], R["col"], R["M"]["count_digit"], extrude=0.0008)
    return o


def set_count(R, n):
    R["digits"].data.body = str(n)


def count_steps(R, steps):
    """steps = [(frame, number), ...]: the counter shows `number` from that frame on. Returns the text objects."""
    R["digits"].hide_render = R["digits"].hide_viewport = True
    out = []
    for i, (f, n) in enumerate(steps):
        o = _count_text(R, n)
        o.name = f"{R['name']}_count_{i}"
        e2f.visible(o, f if i else None, steps[i + 1][0] if i + 1 < len(steps) else None)
        out.append(o)
    return out


def build_monitor_rack(col, M, loc, yaw=0.0, name="monrack", count=12):
    lab = elab.Lab(col, M, name)
    A = lab.at(loc, yaw)
    w, d, h = 0.92, 0.70, 2.0
    fy = -d / 2
    A.box("trim", (w - 0.05, d - 0.05, 0.06), (0, 0, 0.03))
    A.box("lab_dark", (w, d, h), (0, 0, 0.06 + h / 2))
    for s in (-1, 1):
        A.box("bright", (0.010, 0.012, h - 0.10), (s * (w / 2 - 0.016), fy - 0.006, 0.06 + h / 2))
    # the hit counter
    zc = 1.80
    A.box("lab_panel", (w - 0.08, 0.016, 0.40), (0, fy - 0.008, zc))
    A.box("scr_off", (0.52, 0.006, 0.30), (0.10, fy - 0.019, zc))
    A.box("lab_face", (0.17, 0.008, 0.30), (-0.29, fy - 0.019, zc))
    e2f.text(name + "_hits", "HITS", 0.060, A.p(-0.29, fy - 0.0238, zc + 0.05), yaw, col, M["dial_ink"], extrude=0.0004)
    for i in range(3):
        A.box("led_green" if i else "led_amber", (0.016, 0.006, 0.016), (-0.33 + i * 0.04, fy - 0.0255, zc - 0.07))
    # eight channels, two columns
    A.box("lab_panel", (w - 0.08, 0.016, 0.50), (0, fy - 0.008, 1.325))
    chans = []
    for k in range(8):
        x, z = (-0.205, 0.205)[k // 4], 1.510 - (k % 4) * 0.122
        A.box("scr_off", (0.385, 0.006, 0.104), (x, fy - 0.019, z))
        chans.append(A.screen(f"ch_{k + 1}", (x, fy - 0.0235, z), 0.370, 0.090))
    # sixteen gauges as bars
    A.box("lab_panel", (w - 0.08, 0.016, 0.34), (0, fy - 0.008, 0.885))
    A.box("scr_off", (0.76, 0.006, 0.28), (0, fy - 0.019, 0.885))
    A.screen("scr_bars", (0, fy - 0.0235, 0.885), 0.74, 0.26)
    # modules below
    for i, z in enumerate((0.64, 0.52, 0.40)):
        A.box(("lab_mid", "lab_panel", "lab_mid")[i], (w - 0.08, 0.014, 0.110), (0, fy - 0.007, z))
        for j in range(9):
            A.box("led_green" if (j + i) % 4 else "led_cyan", (0.012, 0.006, 0.012), (-0.34 + j * 0.036, fy - 0.017, z))
        for s in (-1, 1):
            A.box("bright", (0.008, 0.018, 0.06), (s * (w / 2 - 0.065), fy - 0.022, z))
    for j in range(18):
        A.box("trim", (0.020, 0.006, 0.16), (-0.34 + j * 0.04, fy - 0.003, 0.22))
    # the signal tower
    x, z = 0.26, 0.06 + h
    A.cyl("bright", (x, -0.10, z), (x, -0.10, z + 0.16), 0.018, 16)
    A.cyl("lab_dark", (x, -0.10, z), (x, -0.10, z + 0.02), 0.05, 24)
    zt, pts = z + 0.16, {}
    for key in ("green", "yellow", "red"):
        A.cyl("lab_dark", (x, -0.10, zt), (x, -0.10, zt + 0.014), 0.060, 32)
        A.lathe("sig_" + key, [(0, 0), (0, 0.055), (0.100, 0.055), (0.100, 0)], (x, -0.10, zt + 0.014), 40)
        pts[key] = A.p(x, -0.10, zt + 0.064)
        zt += 0.114
    A.cyl("lab_dark", (x, -0.10, zt), (x, -0.10, zt + 0.022), 0.060, 32)
    lab.finish()
    R = {"name": name, "M": M, "col": col, "yaw": yaw, "digit_at": A.p(0.10, fy - 0.0232, zc - 0.082), "lamps": pts, "screens": lab.screens, "channel_screens": chans,
         "counter": A.p(0, fy, zc), "channels": A.p(0, fy, 1.325), "tower": pts["yellow"], "cable_in": A.p(0.10, d / 2 + 0.05, 0.42), "body": A.p(0, 0, 1.2)}
    A2 = Parts()
    A2.box("lab_mid", (0.16, 0.10, 0.12), R["cable_in"], rot=(0, 0, math.radians(yaw)))
    A2.finish(name + "_gland", col, M)
    R["digits"] = _count_text(R, count)
    return R


# ----------------------------------------------------------------------------- the dial gauge and the test chamber


def gauge_angle(value, top=6000):
    return math.radians(-135 + 270 * value / top)


def build_gauge(name, col, M, loc, yaw=0.0, r=0.24, top=6000, step=1000, value=0):
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, math.radians(yaw))
    P = Parts()
    ax = (0, -1, 0)
    P.lathe("vessel_cut", [(-0.05, 0), (-0.05, r + 0.012), (-0.03, r + 0.026), (0.030, r + 0.026), (0.036, r + 0.020), (0.036, r + 0.002), (0.0, r + 0.002), (0.0, 0)], (0, 0, 0), ax, 96)
    P.lathe("dial", [(0.0, 0), (0.0, r + 0.001), (0.004, r + 0.001), (0.004, 0)], (0, 0, 0), ax, 96)
    P.lathe("dial_ink", [(0.006, 0), (0.006, 0.020), (0.020, 0.016), (0.020, 0)], (0, 0, 0), ax, 32)
    n = int(top / step) * 5
    for i in range(n + 1):
        a = gauge_angle(top * i / n, top)
        big = i % 5 == 0
        L = 0.034 if big else 0.018
        c = Vector((math.sin(a), 0, math.cos(a))) * (r * 0.93 - L / 2)
        P.box("dial_ink", (0.0055 if big else 0.0028, 0.0010, L), (c.x, -0.0046, c.z), rot=(0, a, 0))
        if big:
            t = e2f.text(f"{name}_n{i}", f"{int(top * i / n):,}", r * 0.115, (0, 0, 0), 0, col, M["dial_ink"], extrude=0.0002)
            q = Vector((math.sin(a), 0, math.cos(a))) * (r * 0.665)
            t.location = (q.x, -0.0047, q.z - r * 0.04)
            t.parent = root
    t = e2f.text(name + "_unit", "METERS", r * 0.115, (0, -0.0047, -r * 0.42), 0, col, M["dial_ink"], extrude=0.0002)
    t.parent = root
    P.finish(name, col, M, root)
    N = Parts()
    N.box("needle", (0.0095, 0.003, r * 0.75), (0, -0.0115, r * 0.175))
    N.lathe("needle", [(0, 0), (0, 0.0066), (r * 0.27, 0.0010), (r * 0.27, 0)], (0, -0.0115, r * 0.549), (0, 0, 1), 4, ref=(1, 0, 1))
    needle = N.finish(name + "_needle", col, M, root)["needle"]
    needle.rotation_euler = (0, gauge_angle(value, top), 0)
    return {"root": root, "needle": needle}


CH_R, CH_T, CH_HALF = 0.50, 0.075, 0.98        # chamber: inside radius, wall, half length inside


def build_chamber(name, col, M, loc=(0, 0, 1.15), value=0, gauge_yaw=30.0):
    C = Vector(loc)
    ro = CH_R + CH_T
    X = (1, 0, 0)
    P = Parts()
    a0, a1 = 128.0, 362.0                        # solid from below the front lip, around the back, to just past the top
    # angle 0 is up, positive toward -Y (engine_parts.frame for an X axis)
    P.lathe("vessel", [(-CH_HALF, CH_R + 0.004), (-CH_HALF, ro), (CH_HALF, ro), (CH_HALF, CH_R + 0.004)], C, X, 96, a0=a0, a1=a1, cap_key="vessel_cut")
    P.lathe("vessel_in", [(-CH_HALF, CH_R), (-CH_HALF, CH_R + 0.004), (CH_HALF, CH_R + 0.004), (CH_HALF, CH_R)], C, X, 96, a0=a0, a1=a1, cap_key="vessel_cut")
    for s in (-1, 1):
        x = Vector((s * CH_HALF, 0, 0))
        ax = (s, 0, 0)
        P.lathe("vessel", [(0.0, CH_R * 0.0), (0.0, ro + 0.13), (0.060, ro + 0.13), (0.060, 0)], C + x, ax, 96)          # vessel flange, closed by
        P.lathe("vessel_cut", [(0.064, 0), (0.064, ro + 0.12), (0.150, ro + 0.12), (0.165, ro + 0.10), (0.165, 0)], C + x, ax, 96)   # the blind end plate
        P.lathe("vessel_in", [(-0.004, 0), (-0.004, CH_R - 0.001), (0.001, CH_R - 0.001), (0.001, 0)], C + x, ax, 96)
        for k in range(16):
            t = 2 * PI * (k + 0.5) / 16
            c = C + x + Vector((0, math.cos(t), math.sin(t))) * (ro + 0.065)
            P.cyl("steel", c + Vector((s * -0.035, 0, 0)), c + Vector((s * 0.200, 0, 0)), 0.021, 6)
    # rails that carry the model
    for x in (-0.24, 0.24):
        P.box("vessel_cut", (0.045, 0.30, 0.028), (C.x + x, C.y, C.z - 0.41))
        for y in (-0.10, 0.10):
            P.box("vessel_cut", (0.040, 0.030, 0.145), (C.x + x, C.y + y, C.z - 0.337))
        for y in (-0.10, 0.10):
            P.box("rubber", (0.044, 0.045, 0.012), (C.x + x, C.y + y * 1.0, C.z - 0.264), rot=(math.radians(20 if y > 0 else -20), 0, 0))
    # riser and fittings for the gauge, and the pressure line at the back
    gx, gz = -0.52, C.z + ro + 0.55
    P.cyl("bright", (C.x + gx, C.y + 0.12, C.z + ro - 0.03), (C.x + gx, C.y + 0.12, gz - 0.09), 0.022, 20)
    P.lathe("steel", [(0, 0), (0, 0.06), (0.05, 0.06), (0.07, 0.035), (0.07, 0)], (C.x + gx, C.y + 0.12, C.z + ro - 0.025), (0, 0, 1), 6)
    P.pipe("bright", [(C.x + 0.45, C.y + 0.12, C.z + ro - 0.03), (C.x + 0.45, C.y + 0.12, C.z + ro + 0.28), (C.x + 0.45, C.y + 0.95, C.z + ro + 0.28), (C.x + 0.45, C.y + 0.95, 0.02)], 0.022, rb=0.10)
    P.lathe("steel", [(0, 0), (0, 0.06), (0.05, 0.06), (0.07, 0.035), (0.07, 0)], (C.x + 0.45, C.y + 0.12, C.z + ro - 0.025), (0, 0, 1), 6)
    P.finish(name, col, M, bevel={"vessel_cut": 0.003})
    for i, x in enumerate((-0.60, 0.60)):
        hull.saddle(f"{name}_saddle_{i}", col, M, (C.x + x, C.y, C.z), R=ro, thickness=0.14, w=0.46, mat="h_cradle")
    g = build_gauge(name + "_gauge", col, M, (C.x + gx, C.y + 0.10, gz + 0.16), gauge_yaw, value=value)
    m = hull.build_model(name + "_model", col, M, C)
    return {"gauge": g, "model": m, "axis": C}


# ----------------------------------------------------------------------------- bench gear


def build_ring_light(name, col, M, loc, aim, r=0.15, power=25.0, foot=None):
    """An LED ring on an arm. foot = (x, y, z) of its base on the bench."""
    c, a = Vector(loc), Vector(aim)
    d = (a - c).normalized()
    P = Parts()
    P.lathe("lab_white", [(-0.028, r - 0.030), (-0.028, r + 0.030), (0.004, r + 0.030), (0.004, r + 0.024), (-0.006, r + 0.022), (-0.006, r - 0.022), (0.004, r - 0.024), (0.004, r - 0.030)], c, d, 72)
    P.lathe("ringled", [(-0.005, r - 0.021), (-0.005, r + 0.021), (-0.002, r + 0.021), (-0.002, r - 0.021)], c, d, 72)
    if foot is not None:
        f = Vector(foot)
        top = Vector((f.x, f.y, c.z + 0.05))
        P.cyl("lab_dark", f, f + Vector((0, 0, 0.022)), 0.075, 40)
        P.cyl("bright", f, top + Vector((0, 0, 0.05)), 0.009, 14)
        h = c - d * 0.015 + (Vector((f.x, f.y, c.z)) - c).normalized() * (r + 0.026)
        P.cyl("bright", top, h, 0.007, 12)
        P.box("lab_dark", (0.035, 0.035, 0.045), tuple(top))
    P.finish(name, col, M)
    li = e2f.area_light(name + "_light", tuple(c + d * 0.002), aim, (2 * r, 2 * r), power, (1.0, 0.98, 0.95), col)
    li.data.shape = "DISK"
    li.visible_camera = False
    return {"root": None, "light": li}


def build_plot_monitor(name, col, M, loc, mat_key, w=1.00, h=0.58, yaw=0.0, stand=0.13):
    lab = elab.Lab(col, M, name)
    S = lab.at(loc, yaw)
    zc = stand + h / 2
    S.box("lab_dark", (0.34, 0.22, 0.014), (0, 0.03, 0.007))
    S.box("lab_dark", (0.07, 0.03, zc), (0, 0.055, zc / 2))
    S.box("lab_dark", (w + 0.024, 0.030, h + 0.024), (0, 0.012, zc))
    o = S.screen(mat_key, (0, -0.0040, zc), w, h)
    lab.finish()
    return o
