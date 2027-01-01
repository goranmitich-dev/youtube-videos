"""737 MAX (video 18, photoreal remake): the airliner, the object the whole video is about.

    import jet
    J = jet.build_jet("MAX", "WHITE", gear=True)              # MAX, NG, CLASSIC, RIVAL; see LIVERIES
    J["root"].location = (x, y, 0); J["root"].rotation_euler.z = ...

Axes: the nose points along +X, +Y is the plane's left, z = 0 the ground under the tires; the root sits under the nose
tip. In an e2f.Rig view az -90 is the plane's left side with the nose at the left of the picture, az 0 straight ahead.
Every moving part hangs on its own empty or object, and every key function below only sets keys (Bezier; use
seq.set_linear if a steady move is wanted). Nothing here makes cameras or lights except the demo.

KEYS
    key_stab(J, frame, deg)        the whole horizontal tail; + = leading edge UP (nose-down trim)
    key_elev(J, frame, deg)        both elevators; + = trailing edge down
    key_flaps(J, frame, t)         1 = takeoff setting, 0 = in
    key_vane(J, "L"|"R", frame, deg)   + = air from below (the vane's tail rises)
    spin_fans(J, f0, f1, rps=3)    linear
    key_pitch(J, frame, deg)       the aircraft about its center of gravity; + = nose up, at most 12
    key_gear(J, frame, t)          1 = down, 0 = up (wheels flush in the belly, no doors over them)
    slide_engine(J, frame, t)      MAX: 0 = the big engine in the old under-wing place (reaches below the ground), 1 = real
MARKS (flat, words.glow colors, seen by the camera only; each returns a dict and is built fully grown)
    lift_arrows(J), pitch_arrow(J, up=False, color=None), clearance_dim(J, side="L")      key_mark(m, frame, t) 0..1
    key_ok(m, frame, v)            the clearance mark's color: 0 red .. 1 green (Value node "ok")
    key_clear(m, frame, h)         the clearance mark's height in meters (to follow a sliding engine)
    aoa_arc(J, deg=12)             key_aoa(m, frame, deg): the arc between the flight path (level) and the nose line
MODEL
    T = table_model(variant, livery, length=0.40, stand=True)     T["root"] stands on the table under the model's middle

Demo: blender -b --factory-startup -P blender/max737/jet.py -- <file.blend> --state <STATE>      (states: VIEWS)
"""
import math
import os
import sys
import time

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jet_parts as JP  # noqa: E402
from jet_parts import A, P, Y, e2f, rgba  # noqa: E402

VARIANTS = ("MAX", "NG", "CLASSIC", "RIVAL")
LIVERIES = ("WHITE", "RED", "STRIPES", "BLUE", "RIVAL")
CG = Vector((-18.3, 0, 3.0))
TAIL_HINGE = Vector((-36.0, 0, 4.47))
VANE_D, VANE_A = 3.75, math.pi / 2
RED, GREEN, GOLD = (1.0, 0.045, 0.02), (0.03, 0.80, 0.16), (1.0, 0.40, 0.0)     # = words.RED, GREEN, GOLD


def _empty(name, loc, col, parent):
    e = e2f.empty(name, loc, col)
    e.parent = parent
    e.empty_display_size = 0.2
    return e


def _mats():
    p = lambda n, c, **k: JP.mat_once(n, lambda m: e2f.mat_plain(m, c, **k))
    return dict(
        white=p("jet_white", (0.75, 0.755, 0.76), rough=0.27, **{"Coat Weight": 0.3}), pale=p("jet_pale", (0.52, 0.55, 0.575), rough=0.27, **{"Coat Weight": 0.3}),
        gray=p("jet_gray", (0.46, 0.475, 0.49), rough=0.40), alu=p("jet_bare_metal", (0.70, 0.71, 0.72), rough=0.24, metallic=1.0),
        dark=p("jet_dark", (0.022, 0.023, 0.025), rough=0.7), hot=p("jet_hot_metal", (0.30, 0.27, 0.245), rough=0.36, metallic=1.0),
        liner=p("jet_liner", (0.20, 0.205, 0.21), rough=0.5), duct=p("jet_duct", (0.62, 0.63, 0.64), rough=0.6), seam=p("jet_seam", (0.30, 0.30, 0.30), rough=0.6),
        blade=p("jet_fan_blade", (0.17, 0.175, 0.185), rough=0.36, metallic=0.55), spin=p("jet_spinner", (0.05, 0.052, 0.056), rough=0.35),
        tire=p("jet_tire", (0.016, 0.016, 0.017), rough=0.82), rim=p("jet_rim", (0.52, 0.53, 0.54), rough=0.38, metallic=0.3),
        strut=p("jet_strut", (0.50, 0.51, 0.52), rough=0.38), chrome=p("jet_chrome", (0.8, 0.8, 0.8), rough=0.10, metallic=1.0),
        cover=p("jet_cover_red", (0.42, 0.018, 0.016), rough=0.85))


def _hinged(name, col, mats, st, sd, hinge, u, parent, n, **kw):
    """The rear part of a surface, turning about its hinge line: returns the object to key (local y = the hinge line)."""
    a, b = st[0], st[-1]
    p = lambda s: Vector((-(s[0] + u * s[3]), sd * s[1], s[2] - 0.01 * s[3]))
    lo, hi = (p(a), p(b)) if sd > 0 else (p(b), p(a))
    y = (hi - lo).normalized()
    x = y.cross(Vector((0, 0, 1))).normalized()
    M = Matrix((x, y, x.cross(y))).transposed().to_4x4()
    M.translation = p(a)
    frame = _empty(name + "_line", (0, 0, 0), col, parent)
    frame.matrix_local = M
    o = JP.panel(name, col, mats, st, "rear", sd, n, hinge, **kw)
    o.data.transform(M.inverted())
    o.parent = frame
    return o


def _wing(col, name, variant, craft, lod, M):
    v, n = JP.V[variant], 22 if lod == "hero" else 5
    W = JP.shifted(v["wing"], v["s1"])
    (a0, a1), (b0, b1) = v["flap"]
    skin, nr = JP.mat_wing(variant), (-0.108, 0.994)
    plain = JP.mat_plain_foil("jet_tip", (0.52, 0.53, 0.54))

    def cut(y0, y1):
        return [JP.at_span(W, y0)] + [s for s in W if y0 + 0.05 < s[1] < y1 - 0.05] + [JP.at_span(W, y1)]
    flaps = []
    for sd, k in ((1, "L"), (-1, "R")):
        put = lambda i, st, part="full", **kw: JP.panel(f"{name}_wing_{k}{i}", col, [skin], st, part, sd, n, parent=craft, **kw)
        put(0, cut(1.0, a0), normal=nr)
        put(1, cut(a0, a1), "front", normal=nr)
        put(2, cut(a1, b0), normal=nr)
        put(3, cut(b0, b1), "front", normal=nr)
        put(4, cut(b1, 14.6 if variant != "CLASSIC" else 12.4), normal=nr)
        tips = JP.shifted(JP.TIP[variant][0], v["s1"])
        e = 14.6 if variant != "CLASSIC" else 12.4
        put(5, JP.smooth_tip([JP.at_span(W, e), W[-1]] + tips, 26 if lod == "hero" else 9) if variant in ("MAX", "NG") else [JP.at_span(W, e), W[-1]] + tips)
        for i, t in enumerate(JP.TIP[variant][1:]):
            JP.panel(f"{name}_tip_{k}{i}", col, [plain], JP.smooth_tip(JP.shifted(t, v["s1"]), 14 if lod == "hero" else 4), "full", sd, n, parent=craft)
        for i, (y0, y1) in enumerate(((a0 + 0.02, a1 - 0.02), (b0 + 0.02, b1 - 0.02))):
            o = _hinged(f"{name}_flap_{k}{i}", col, [skin], cut(y0, y1), sd, (JP.CU, JP.CL), 0.70, craft, n, normal=nr)
            o["aft"], o["down"], o["deg"] = (0.42, 0.10, 16.0) if i == 0 else (0.34, 0.07, 15.0)
            flaps.append(o)
        # the flap-track fairings
        g = P.Geo()
        for yy, L in ((0.5 * (a0 + a1) - 0.25, 3.0), (b0 + 0.27 * (b1 - b0), 2.7), (b0 + 0.74 * (b1 - b0), 2.2)):
            d, _, z, c, t = JP.at_span(W, yy)
            m1, m2 = (22, 20) if lod == "hero" else (5, 6)
            rings = []
            for i in range(m1):
                q = i / (m1 - 1)
                r = max(0.02, math.sin(math.pi * q ** 0.75)) ** 0.75
                x = d + c * 0.48 + L * q
                zc = z + (-0.045 * c if q < 0.35 else -0.045 * c + 0.03 * (q - 0.35) * c) - 0.16
                rings.append([(-x, sd * yy + 0.15 * r * math.cos(w), zc + 0.24 * r * math.sin(w)) for w in [JP.TAU * j / m2 for j in range(m2)]])
            A.tube_rings(g, rings, 0)
        g.finish(f"{name}_tracks_{k}", col, [M["gray"]], smooth=True, parent=craft, angle=50)
    return flaps


def _tail(col, name, variant, craft, lod, body_mat):
    v, n = JP.V[variant], 20 if lod == "hero" else 5
    k, s2, z0 = v["stab"], v["s2"], 4.37
    st = [(37.75 + (d - 37.75) * k + s2, y * k, z0 + (z - z0) * k, c * k, t) for d, y, z, c, t in JP.STAB]
    hinge = (TAIL_HINGE.x - s2 + (0.0 if k == 1 else -0.35), 0, TAIL_HINGE.z)
    stab = _empty(name + "_stab", hinge, col, craft)
    inner = _empty(name + "_stab_in", -Vector(hinge), col, stab)   # so that the parts inside keep plane coordinates
    mat = JP.mat_plain_foil("jet_stab", (0.50, 0.51, 0.52))
    elev, h = [], (0.725, 0.665)
    cut = lambda y0, y1: [JP.at_span(st, y0)] + [s for s in st if y0 + 0.05 < s[1] < y1 - 0.05] + [JP.at_span(st, y1)]
    for sd, q in ((1, "L"), (-1, "R")):
        e0, e1 = 1.15 * k, 6.72 * k
        kw = dict(parent=inner, normal=(-0.117, 0.993), cam=0.0)
        JP.panel(f"{name}_stab_{q}0", col, [mat], cut(st[0][1], e0), "full", sd, n, **kw)
        JP.panel(f"{name}_stab_{q}1", col, [mat], cut(e0, e1), "front", sd, n, h, **kw)
        JP.panel(f"{name}_stab_{q}2", col, [mat], cut(e1, st[-1][1]), "full", sd, n, **kw)
        elev.append(_hinged(f"{name}_elev_{q}", col, [mat], cut(e0 + 0.015, e1 - 0.015), sd, h, 0.69, inner, n, normal=kw["normal"], cam=0.0))
    return stab, elev


def _cover(col, name, lip, M, parent, variant, lod):
    """A red cloth cover over one intake, with its rim strap and a streamer."""
    (at, (r, fl)), g = lip, P.Geo()
    n = 72 if lod == "hero" else 16
    c = Vector((0, at.y, at.z))
    ring = lambda t, q: JP.nac_ring(c, -at.x + t, q, n, fl)
    JP.loft(g, [ring(t, q) for t, q in ((0.20, r + 0.128), (0.05, r + 0.078), (-0.014, r + 0.025), (-0.03, r - 0.03), (-0.045, r * 0.7), (-0.035, r * 0.35), (-0.03, 0.01))], 0)
    if lod == "hero":
        JP.loft(g, [ring(t, q) for t, q in ((0.12, r + 0.118), (0.12, r + 0.128), (0.16, r + 0.136), (0.16, r + 0.122))], 1)
    return g.finish(name, col, [M["cover"], M["dark"]], smooth=True, parent=parent, angle=50)


def _vane(col, name, side, craft, M, variant):
    p, nr = JP.skin_frame(VANE_D, VANE_A if side == "L" else -VANE_A, variant)
    z = nr.normalized()
    x = (Vector((1, 0, 0)) - z * z.x).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = p
    mount = _empty(f"{name}_vane_{side}", (0, 0, 0), col, craft)
    mount.matrix_local = m
    turn = _empty(f"{name}_vane_turn_{side}", (0, 0, 0), col, mount)
    g = P.Geo()
    Y.rev(g, (0, 0, -0.004), (0, 0, 1), [(0, 0.062), (0.007, 0.060), (0.009, 0.056)], 40, 1)
    b = g.finish(f"{name}_vane_base_{side}", col, [M["strut"], M["seam"]], smooth=True, parent=mount, angle=35)
    g = P.Geo()
    Y.rev(g, (0, 0, 0.0), (0, 0, 1), [(0, 0.030), (0.016, 0.028), (0.020, 0.022)], 32, 0)
    outline = [(0.022, 0.012), (-0.060, 0.105), (-0.118, 0.110), (-0.062, 0.012)]
    vs = [(x0, s * w, z0) for s in (-1, 1) for (x0, z0), w in zip(outline, (0.002, 0.0015, 0.001, 0.001))]
    vs += [(-0.018, s * 0.008, 0.012) for s in (-1, 1)] + [(-0.085, s * 0.004, 0.107) for s in (-1, 1)]
    g.add(vs, [(0, 8, 10, 1), (8, 3, 2, 10), (4, 5, 11, 9), (9, 11, 6, 7), (1, 10, 2, 6, 11, 5), (0, 4, 9, 7, 3, 8), (0, 1, 5, 4), (3, 7, 6, 2)], 0)
    o = g.finish(f"{name}_vane_blade_{side}", col, [M["alu"]], smooth=True, parent=turn, angle=25)
    return mount, turn, [b, o]


def _bits(col, name, craft, M, variant):
    """Antennas, probes, wipers, wicks and lamps: what makes a close view real."""
    v, g = JP.V[variant], P.Geo()
    s1, s2 = v["s1"], v["s2"]
    for d, h in ((7.9, 0.24), (13.4 + s1, 0.22)):                  # blade antennas on the crown
        Y.slab(g, [(-d, -0.012, 5.23), (-d - 0.15, -0.006, 5.23 + h), (-d - 0.25, -0.006, 5.23 + h), (-d - 0.28, -0.012, 5.23)], (0, 0.024, 0), 0)
    for d, h in ((9.0, 0.22), (25.3 + s2, 0.20)):
        Y.slab(g, [(-d, -0.012, 1.27), (-d - 0.15, -0.006, 1.27 - h), (-d - 0.25, -0.006, 1.27 - h), (-d - 0.28, -0.012, 1.27)], (0, 0.024, 0), 0)
    # the satellite antenna's low hump on the crown
    rings = []
    for i in range(20):
        q = i / 19
        r = max(0.0, math.sin(math.pi * q)) ** 0.5
        rings.append([(-(22.0 + s2 * 0.6 + 2.2 * q), 0.42 * r * math.cos(w), 5.17 + 0.24 * r * max(0, math.sin(w)) - 0.05) for w in [JP.TAU * j / 24 for j in range(24)]])
    if variant == "MAX":
        A.tube_rings(g, rings, 0)
    for sd in (1, -1):
        for d, a in ((2.35, 1.62), (2.35, 1.80)):                  # pitot tubes ahead of and below the side windows
            p, nr = JP.skin_frame(d, sd * a, variant)
            e = p + nr * 0.085
            Y.slab(g, [p - nr * 0.01 + Vector((-0.10, 0, 0)), p - nr * 0.01 + Vector((-0.03, 0, 0)), e + Vector((0.03, 0, 0)), e + Vector((-0.02, 0, 0))], (0, 0, 0.012), 0)
            JP.rod(g, e + Vector((-0.03, 0, 0.006)), e + Vector((0.13, 0, 0.006)), 0.009, 2, 12)
        # the wiper, parked along the sill of the front pane
        a = [JP.PANES[0][0], JP.PANES[0][1]]
        pts = []
        for t in (0.30, 0.95):
            an, zz = a[0][0] + t * (a[1][0] - a[0][0]), 3.775
            pts.append(_on_skin(an, zz, variant))
        q0, q1 = [Vector((p.x, sd * p.y, p.z)) + Vector((0.012, 0, 0.010)) for p in pts]
        if variant != "RIVAL":
            g.beam(q0, q1, 0.014, 3, 0.020)
        for i in range(4):                                         # static wicks on the wing tips and the tail
            d, y, z, c, _ = JP.at_span(JP.shifted(v["wing"], s1), (13.4 + 0.8 * i) * (1 if variant != "CLASSIC" else 0.8))
            JP.rod(g, (-(d + c), sd * y, z), (-(d + c) - 0.14, sd * y, z - 0.01), 0.004, 3, 6)
    g.finish(name + "_bits", col, [M["white"], M["strut"], M["alu"], M["dark"]], smooth=True, parent=craft, angle=35)
    em = lambda n, c, s: JP.mat_once(n, lambda m: e2f.mat_emission(m, c, s)[0])
    h = P.Geo()
    tip = JP.shifted(v["wing"], s1)[-1]
    for sd, m in ((1, 0), (-1, 1)):
        h.ball((-(tip[0] + 0.25), sd * (tip[1] + 0.25), tip[2] + 0.05), 0.05, m, 12)
    h.ball((-(17.2 + s1), 0, 5.26), 0.075, 2, 16)
    h.ball((-(16.0 + s1), 0, 1.08), 0.07, 2, 16)
    h.finish(name + "_lamps", col, [em("jet_nav_red", (1.0, 0.05, 0.03), 3.0), em("jet_nav_green", (0.05, 1.0, 0.35), 3.0), JP.mat_once("jet_beacon", lambda m: e2f.mat_plain(m, (0.30, 0.012, 0.010), rough=0.12, **{"Coat Weight": 1.0}))],
             smooth=True, parent=craft)


def _on_skin(ang, z, variant="MAX"):
    """The skin point at an angle round the vertical axis 3.6 m behind the nose and a height (how the panes are laid out)."""
    lo, hi = 0.3, 3.59
    for _ in range(40):
        d = (lo + hi) / 2
        t, b, w, c = [float(q[0]) for q in JP.section(JP.np.array([d]), variant)]
        h = (z - c) / ((t - c) if z > c else (c - b))
        y = w * math.sqrt(max(0.0, 1 - h * h)) if abs(h) < 1 else -1.0
        need = (3.6 - d) * math.tan(ang)
        lo, hi = (lo, d) if y > need else (d, hi)
    return Vector((-d, y, z))


def build_jet(variant="MAX", livery="WHITE", gear=False, covers=False, lod="hero", col=None, name="jet"):
    """The whole aircraft; see the module docstring for the keys and api notes for the numbers."""
    col = col or e2f.collection(name)
    v, hero, M = JP.V[variant], lod == "hero", _mats()
    s1, s2, lift = v["s1"], v["s2"], v["lift"]
    root = e2f.empty(name, (0, 0, 0), col)
    at = CG + Vector((-s1, 0, lift))
    cg = _empty(name + "_cg", at, col, root)
    craft = _empty(name + "_craft", (CG + Vector((-s1, 0, 0))) * -1, col, cg)     # children use plane coordinates
    J = {"variant": variant, "livery": livery, "root": root, "cg": cg, "craft": craft, "name": name, "col": col, "lod": lod}
    skin = JP.mat_once(f"jet_skin_{livery}_{variant}_{'down' if gear else 'up'}{'' if hero else '_far'}", lambda n: JP._mat_skin(n, livery, variant, hero))
    skin.node_tree.nodes["nose_well"].outputs[0].default_value = 1.0 if gear else 0.0
    J["skin"] = skin
    g = P.Geo()
    JP.fuselage(g, 128 if hero else 22, 0, variant, 1.0 if hero else 0.28)
    J["body"] = g.finish(name + "_body", col, [skin], smooth=True, parent=craft, angle=50)
    J["flaps"] = _wing(col, name, variant, craft, lod, M)
    J["fin"] = JP.fin_mesh(name + "_fin", col, JP.mat_tail(livery, variant, hero), variant, craft, 16 if hero else 4, 34 if hero else 12)
    J["stab"], J["elev"] = _tail(col, name, variant, craft, lod, skin)
    J["fans"], J["covers"], lips = [], [], {}
    wh = M["pale"] if livery == "RIVAL" else M["white"]
    for sd, k in ((1, "L"), (-1, "R")):
        r, o, f_at, lip = JP.nacelle(col, f"{name}_nacelle_{k}", variant, sd, [wh, M["alu"], M["dark"], M["hot"], M["liner"], M["seam"], M["duct"]], craft, 144 if hero else 18, 72 if hero else 12)
        J["nacelle_" + k], lips[k] = r, lip
        J["fans"].append(JP.fan(col, f"{name}_fan_{k}", f_at, v["eng"]["fan"], [M["blade"], M["spin"], M["white"]], r, 18 if hero else 9, hero))
        if covers:
            J["covers"].append(_cover(col, f"{name}_cover_{k}", lip, M, r, variant, lod))
    gm = [M["tire"], M["rim"], M["strut"], M["chrome"], wh]
    legs = [JP.main_gear(col, f"{name}_gear_{k}", sd, gm, craft, s1, lift, hero)[0] for sd, k in ((1, "L"), (-1, "R"))]
    nose, _, doors = JP.nose_gear(col, f"{name}_gear_N", gm, craft, lift, hero)
    J["gear"], J["doors"] = legs + [nose], doors
    _pose_gear(J, 1.0 if gear else 0.0)
    for s in "LR":
        J["vane_" + s], J["vane_turn_" + s], J["vane_mesh_" + s] = _vane(col, name, s, craft, M, variant)
    if hero:
        _bits(col, name, craft, M, variant)
    e = v["eng"]
    L = lips["L"][0]
    low = e["z"] - e["R"] * (1 - e["flat"]) + lift
    up = Vector((0, 0, lift))
    vl, vr = (JP.skin_frame(VANE_D, a, variant) for a in (VANE_A, -VANE_A))
    J["dims"] = {
        "nose": Vector((0, 0, v["nose"][0][1])) + up, "tail_end": Vector((-(v["tail"][-1][0] + s2), 0, 4.59)) + up, "length": 39.5 + s2, "span": {"MAX": 35.9, "NG": 35.8, "CLASSIC": 28.4, "RIVAL": 34.1}[variant],
        "crown": 5.25 + lift, "belly": 1.25 + lift, "half_width": 1.88, "fin_top": JP.FIN["z0"] + (JP.FIN["z1"] - JP.FIN["z0"]) * v["fin"] + lift,
        "vane_L": vl[0] + up, "vane_R": vr[0] + up, "vane_normal_L": vl[1], "vane_normal_R": vr[1],
        "wing_root": Vector((-(13.75 + s1), 1.9, 1.88)) + up, "inlet_L": L + up, "inlet_R": Vector((L.x, -L.y, L.z)) + up, "nacelle_radius": e["R"], "nacelle_length": e["L"],
        "nacelle_low": Vector((L.x - 0.75, L.y, low)), "clearance": low, "tail_hinge": J["stab"].location.copy() + up, "cg": at.copy(), "main_gear": Vector((-(19.6 + s1), 2.86, 0)), "nose_gear": Vector((-4.05, 0, 0))}
    J["objects"] = [root] + list(root.children_recursive)
    return J


def hide_vanes(J, side="LR"):
    """Take the small built-in vanes away (a close-up vane is mounted on J["vane_L"] / J["vane_R"] instead)."""
    for s in side:
        for o in J["vane_mesh_" + s]:
            o.hide_render = o.hide_viewport = True


# ------------------------------------------------------------------ keys


def _key(o, path, frame, value, index=-1):
    if frame is None:
        if index >= 0:
            getattr(o, path)[index] = value
        else:
            setattr(o, path, value)
    else:
        e2f.key(o, path, frame, value, index)


def key_stab(J, frame, deg):
    _key(J["stab"], "rotation_euler", frame, -math.radians(deg), 1)


def key_elev(J, frame, deg):
    for o in J["elev"]:
        _key(o, "rotation_euler", frame, -math.radians(deg), 1)


def key_flaps(J, frame, t):
    for o in J["flaps"]:
        _key(o, "location", frame, (-o["aft"] * t, 0, -o["down"] * t))
        _key(o, "rotation_euler", frame, -math.radians(o["deg"]) * t, 1)


def key_vane(J, side, frame, deg):
    _key(J["vane_turn_" + side], "rotation_euler", frame, math.radians(deg) * (1 if side == "L" else -1), 2)


def key_pitch(J, frame, deg):
    _key(J["cg"], "rotation_euler", frame, -math.radians(deg), 1)


def spin_fans(J, f0, f1, rps=3):
    """Steady turning. At 30 pictures a second 18 blades seem to stand still at multiples of 1.67 turns a second."""
    import seq
    for o in J["fans"]:
        for f, a in ((f0, 0.0), (f1, JP.TAU * rps * (f1 - f0) / 30.0)):
            e2f.key(o, "rotation_euler", f, a, 0)
        seq.set_linear(o, {f0, f1}, "rotation_euler")


def _pose_gear(J, t, frame=None):
    q = 1 - t
    for o, sd in zip(J["gear"][:2], (1, -1)):
        x = -(19.6 + JP.V[J["variant"]]["s1"])
        drop = JP.GEAR_Z + JP.V[J["variant"]]["lift"] - 0.565
        _key(o, "rotation_euler", frame, -sd * math.pi / 2 * q, 0)
        _key(o, "location", frame, (x, sd * (2.86 - (2.86 - drop - 0.62) * q), JP.GEAR_Z + 0.135 * q))
        for b in o.children:
            if "_brace" in b.name:
                for path in ("hide_render", "hide_viewport"):
                    _key(b, path, frame, t <= 0.45)
    _key(J["gear"][2], "rotation_euler", frame, -math.pi / 2 * q, 1)
    _key(J["gear"][2], "location", frame, (-4.05, 0, 1.78 + 0.12 * q))
    for e, s in zip(J["doors"], (1, -1)):
        _key(e, "rotation_euler", frame, -s * math.radians(80) * q, 0)
        for o in e.children:
            for path in ("hide_render", "hide_viewport"):
                _key(o, path, frame, t <= 0.001)


def key_gear(J, frame, t):
    _pose_gear(J, t, frame)
    s = J["skin"].node_tree.nodes["nose_well"].outputs[0]
    s.default_value = 1.0 if t > 0.02 else 0.0
    s.keyframe_insert("default_value", frame=frame)


OLD_PLACE = Vector((-2.0, 0, -0.60))


def slide_engine(J, frame, t):
    """MAX only: 0 = where the smaller engine used to hang (the big one reaches below the ground line), 1 = its real place."""
    for k in "LR":
        _key(J["nacelle_" + k], "location", frame, tuple(OLD_PLACE * (1 - t)))


# ------------------------------------------------------------------ marks


def _glow(color):
    import words
    m = words.glow(color)
    return m[0] if isinstance(m, tuple) else m


def _mark(o):
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow", "visible_volume_scatter"):
        setattr(o, a, False)
    return o


def _plate(name, col, pts, mat, parent, t=0.03):
    """A thin flat shape in the x-z plane (pts = (x, z))."""
    g = P.Geo()
    Y.slab(g, [(x, -t / 2, z) for x, z in pts], (0, t, 0), 0)
    return _mark(g.finish(name, col, [mat], parent=parent))


def lift_arrows(J, color=None, length=1.7):
    """Three upward arrows on each engine housing, ahead of the wing. key_mark grows them out of the cowl."""
    mat, d, out = _glow(color or GOLD), J["dims"], []
    top = d["inlet_L"].z - JP.V[J["variant"]]["lift"] + d["nacelle_radius"]
    for k, sd in (("L", 1), ("R", -1)):
        for i, (dx, h) in enumerate(((0.35, 0.82), (1.35, 1.0), (2.35, 0.82))):
            L = length * h
            o = _plate(f"{J['name']}_lift_{k}{i}", J["col"], [(-0.07, 0), (0.07, 0), (0.07, L - 0.42), (0.24, L - 0.42), (0, L), (-0.24, L - 0.42), (-0.07, L - 0.42)], mat, J["nacelle_" + k])
            o.location = (d["inlet_L"].x - dx, sd * d["inlet_L"].y, top + 0.10)
            out.append(o)
    return {"kind": "grow", "root": J["nacelle_L"], "parts": out}


def _arc(name, col, parent, r, a0, a1, mat, w=0.10):
    """An arc in the x-z plane about its own origin (angles from +x, up = +), as a thin round bar that can be drawn on."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", w / 2, 3
    sp = cu.splines.new("POLY")
    sp.points.add(63)
    for i, p in enumerate(sp.points):
        a = math.radians(a0 + (a1 - a0) * i / 63)
        p.co = (r * math.cos(a), 0, r * math.sin(a), 1)
    cu.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, cu), col)
    o.parent = parent
    return _mark(o)


def pitch_arrow(J, up=False, color=None, radius=20.0, sweep=11.0):
    """A short curved arrow just ahead of the nose, down (red) or up (gold). It turns with the aircraft."""
    mat = _glow(color or (GOLD if up else RED))
    s = 1 if up else -1
    a0, a1 = -s * sweep / 2, s * sweep / 2
    n = f"{J['name']}_pitch_{'up' if up else 'down'}"
    arc = _arc(n, J["col"], J["cg"], radius, a0, a1, mat, 0.15)
    hd = _empty(n + "_turn", (0, 0, 0), J["col"], J["cg"])
    o = _plate(n + "_head", J["col"], [(-0.38, 0), (0.38, 0), (0, s * 0.85)], mat, hd, 0.06)
    o.location.x = radius
    m = {"kind": "arc", "root": J["cg"], "arc": arc, "head": hd, "tip": o, "a0": a0, "a1": a1}
    key_mark(m, None, 1.0)
    return m


def aoa_arc(J, deg=12, r0=19.3, r1=26.0, r=24.3, color=GOLD, most=30.0):
    """Two lines ahead of the nose, the level flight path (dashed, white) and the nose's own line, and the arc between."""
    import words  # noqa: F401
    at, n = J["dims"]["cg"], J["name"] + "_aoa"
    base = _empty(n, (at.x, 0, J["dims"]["nose"].z), J["col"], J["root"])
    white = JP.mat_once("jet_mark_white", lambda m: e2f.mat_emission(m, (1.0, 0.93, 0.82), 1.0)[0])
    gold = _glow(color)
    bar = lambda nm, a, b, mat, par: _plate(nm, J["col"], [(a, -0.045), (b, -0.045), (b, 0.045), (a, 0.045)], mat, par)
    k = int((r1 - r0) / 0.7)
    for i in range(k):
        bar(f"{n}_path{i}", r0 + i * 0.7, r0 + i * 0.7 + 0.42, white, base)
    nose = _empty(n + "_nose", (0, 0, 0), J["col"], base)
    bar(n + "_line", r0, r1, gold, nose)
    m = {"kind": "aoa", "root": base, "nose": nose, "arc": _arc(n + "_arc", J["col"], base, r, 0, most, gold, 0.11), "most": most}
    key_aoa(m, None, deg)
    return m


def key_aoa(m, frame, deg):
    """Key it with the same frames and degrees as key_pitch so that the nose line stays on the nose."""
    _key(m["nose"], "rotation_euler", frame, -math.radians(deg), 1)
    _key(m["arc"].data, "bevel_factor_end", frame, max(0.0, min(1.0, deg / m["most"])))


def clearance_dim(J, side="L", width=0.9):
    """The dimension from the ground to the lowest point of one engine housing, drawn just outboard of it."""
    d, sd = J["dims"], 1 if side == "L" else -1
    n = f"{J['name']}_clear_{side}"
    mat = bpy.data.materials.new(n)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for q in [q for q in nd.n if q.type == "BSDF_PRINCIPLED"]:
        nd.n.remove(q)
    v = nd.new("ShaderNodeValue")
    v.name = v.label = "ok"
    em = nd.new("ShaderNodeEmission", inputs={"Color": nd.mix(v.outputs[0], rgba(*RED), rgba(*GREEN)), "Strength": 0.6})
    nd.l.new(em.outputs[0], next(q for q in nd.n if q.type == "OUTPUT_MATERIAL").inputs["Surface"])
    p = d["nacelle_low"]
    base = _empty(n, (p.x, p.y + sd * (d["nacelle_radius"] * 0.72), 0), J["col"], J["root"])
    w = width / 2
    foot = _plate(n + "_foot", J["col"], [(-w, 0.005), (w, 0.005), (w, 0.035), (-w, 0.035)], mat, base)
    top = _plate(n + "_top", J["col"], [(-w, -0.03), (w, -0.03), (w, 0.0), (-w, 0.0)], mat, base)
    shaft = _plate(n + "_shaft", J["col"], [(-0.014, 0), (0.014, 0), (0.014, 1), (-0.014, 1)], mat, base)
    a1 = _plate(n + "_a1", J["col"], [(-0.055, 0.12), (0, 0.035), (0.055, 0.12)], mat, base)
    a2 = _plate(n + "_a2", J["col"], [(-0.055, -0.12), (0.055, -0.12), (0, -0.03)], mat, base)
    m = {"kind": "dim", "root": base, "parts": [foot, a1], "top": [top, a2], "shaft": shaft, "mat": mat, "h": d["clearance"]}
    key_clear(m, None, m["h"])
    return m


def key_clear(m, frame, h):
    h = max(0.001, h)
    for o in m["top"]:
        _key(o, "location", frame, (0, 0, h))
    _key(m["shaft"], "scale", frame, (1, 1, h))


def key_ok(m, frame, v):
    s = m["mat"].node_tree.nodes["ok"].outputs[0]
    s.default_value = v
    if frame is not None:
        s.keyframe_insert("default_value", frame=frame)


def key_mark(m, frame, t):
    """Grow a mark: 0 = nothing, 1 = full size."""
    e = max(0.0001, t)
    if m["kind"] == "grow":
        for o in m["parts"]:
            _key(o, "scale", frame, (min(1.0, e * 3), 1, e))
    elif m["kind"] == "arc":
        _key(m["arc"].data, "bevel_factor_end", frame, t)
        _key(m["head"], "rotation_euler", frame, -math.radians(m["a0"] + (m["a1"] - m["a0"]) * t), 1)
        k = max(0.0001, min(1.0, t * 4))
        _key(m["tip"], "scale", frame, (k, k, k))
    elif m["kind"] == "dim":
        _key(m["root"], "scale", frame, (min(1.0, e * 3), 1, e))


# ------------------------------------------------------------------ the desk model


def table_model(variant="MAX", livery="WHITE", length=0.40, stand=True, col=None, name=None, lod="far"):
    """The same aircraft as a desk model, `length` meters long, wheels up, on a small stand."""
    name = name or f"model_{variant.lower()}"
    col = col or e2f.collection(name)
    root = e2f.empty(name, (0, 0, 0), col)
    J = build_jet(variant, livery, gear=False, lod=lod, col=col, name=name + "_jet")
    k = length / J["dims"]["length"]
    h = length * 0.30 if stand else -J["dims"]["belly"] * k + 0.002
    J["root"].parent = root
    J["root"].scale = (k, k, k)
    J["root"].location = (-J["dims"]["cg"].x * k, 0, h)
    out = {"root": root, "jet": J, "scale": k, "stand": None}
    if stand:
        g = P.Geo()
        Y.rev(g, (0, 0, 0), (0, 0, 1), [(0, length * 0.145), (length * 0.006, length * 0.150), (length * 0.020, length * 0.147), (length * 0.026, length * 0.138)], 72, 0)
        JP.rod(g, (-length * 0.05, 0, length * 0.024), (0.0, 0, h + 1.35 * k), length * 0.010, 1, 24)
        out["stand"] = g.finish(name + "_stand", col, [JP.mat_once("jet_stand_black", lambda m: e2f.mat_plain(m, (0.018, 0.018, 0.020), rough=0.28, **{"Coat Weight": 0.5})), _mats()["chrome"]], smooth=True, parent=root, angle=35)
    return out


# ------------------------------------------------------------------ demo

W34 = (-14.4, 3.6, 3.4)
SIDE = (-19.7, 0, 4.9)
VIEWS = {
    "MAX": [("front34", W34, -36, 38.5, 0.9, 37, 11), ("side", SIDE, -90, 62, 0.0, 50, 11), ("rear34", (-24, 3, 3.9), -142, 42, 4.5, 35, 11), ("top", (-19.7, 0, 3), -90, 0.1, 60, 50, 11), ("gear", (-18.2, 2.6, 1.3), -60, 9.5, -0.5, 35, 11)],
    "FLIGHT": [("side", (-19.7, 0, 4.1), -90, 66, 1.5, 50, 11), ("front", (-15, 0, 4.0), -32, 42, -4.5, 35, 11), ("rear", (-22, 0, 4.0), -140, 42, 10, 35, 11), ("belly", (-17, 0, 1.5), -60, 24, -12, 35, 11)],
    "LIVERIES": [("row", (-16, -42, 4.2), -42, 92, 9.0, 35, 11), ("tails", (-33, -42, 6.5), -140, 90, 7.0, 42, 11), ("stripes", (-24, -62, 4.2), -112, 30, 1.0, 30, 11), ("red", (-27, -24, 4.6), -112, 30, 1.0, 32, 11), ("blue", (-24, -100, 4.2), -112, 30, 1.0, 30, 11)],
    "NOSE": [("left", (-2.35, 0.9, 3.55), -68, 8.6, 0.45, 45, 11), ("front", (-1.5, 0, 3.65), 0, 11.0, 0.3, 45, 11), ("high", (-2.3, 0.3, 3.6), -35, 9.0, 2.2, 45, 11)],
    "ENGINE": [("pair", (-1.0, -19, 3.3), -90, 150, 0.2, 117, 16), ("gap", (-13.4, 4.8, 1.75), -86, 11.5, -0.55, 40, 11), ("quarter", (-12.6, 4.8, 1.9), -42, 9.5, 0.15, 38, 11), ("ng", (4.8, -33.2, 1.8), -42, 9.5, 0.15, 38, 11)],
    "TAIL": [("zero", (-35.2, 0.5, 5.6), -84, 21, 0.3, 45, 11), ("trim", (-35.2, 0.5, 5.6), -84, 21, 0.3, 45, 11)],
}
VIEWS["FLAPS"] = [("in", (-23.5, 7, 2.7), -152, 17, 3.2, 35, 11), ("out", (-23.5, 7, 2.7), -152, 17, 3.2, 35, 11), ("far", (-20, 0, 4), -38, 48, 6, 35, 11), ("over", (-16.5, 6.0, 2.5), -172, 11, 2.4, 35, 11), ("exhaust", (-15.0, 4.83, 1.9), -152, 5.5, 1.5, 40, 11)]
VIEWS["MARKS"] = [("lift", (-12.0, 4.8, 3.6), -78, 26, 1.2, 40, 11), ("nose", (-14, 0, 4.6), -90, 66, 0.5, 45, 11), ("clear", (-13.2, 4.8, 1.6), -84, 10.5, -0.4, 40, 11), ("old", (-13.2, 4.8, 1.6), -84, 10.5, -0.4, 40, 11)]
VIEWS["MODEL"] = [("four", (0, 0, 0.12), -40, 1.45, 0.45, 50, 8), ("one", (-0.28, 0.30, 0.13), -70, 0.62, 0.12, 50, 8)]
for _v in ("NG", "CLASSIC", "RIVAL"):
    VIEWS[_v] = VIEWS["MAX"][:3]


def _apron(col):
    mat, nd, b = e2f.material("apron", Roughness=0.75)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    c = nd.ramp(nd.noise(0.10, 9.0, 0.62, co), [(0.3, rgba(0.245, 0.24, 0.23)), (0.7, rgba(0.36, 0.352, 0.338))])
    c = nd.mix(nd.math("MULTIPLY", nd.noise(14.0, 6.0, 0.7, co), 0.40), c, e2f.gray(0.13))
    c = nd.mix(nd.math("MULTIPLY", A.smooth(nd, nd.noise(0.55, 6.0, 0.65, co), 0.56, 0.74), 0.35), c, e2f.gray(0.10))
    j = nd.math("MAXIMUM", *[nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", s[a], 7.5)), 0.003) for a in "XY"])
    nd.set(b, "Base Color", nd.mix(j, c, e2f.gray(0.05)))
    nd.set(b, "Normal", nd.bump(nd.noise(40.0, 4.0, 0.6, co), 0.15, 0.004))
    return e2f.box("apron", (6000, 6000, 0.2), (0, 0, -0.1), col, mat, 0)


def _sky(scene, flight=False):
    w = e2f.world(scene)
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    z = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["Generated"])["Z"]
    z = nd.math("ADD", nd.math("MULTIPLY", z, 0.5), 0.5)
    lo = rgba(0.50, 0.60, 0.70) if flight else rgba(0.30, 0.30, 0.29)
    nd.set(bg, "Color", nd.ramp(z, [(0.30, lo), (0.5, rgba(0.76, 0.78, 0.78)), (0.56, rgba(0.50, 0.62, 0.75)), (0.80, rgba(0.17, 0.31, 0.54))]))
    co = nd.new("ShaderNodeMapping", inputs={"Scale": (1.0, 1.0, 5.0)})
    nd.l.new(nd.new("ShaderNodeTexCoord").outputs["Generated"], co.inputs["Vector"])
    k = nd.math("MULTIPLY", A.smooth(nd, nd.noise(1.7, 8.0, 0.62, co.outputs[0]), 0.48, 0.72), A.smooth(nd, z, 0.50, 0.56))
    nd.set(bg, "Color", nd.mix(nd.math("MULTIPLY", k, 0.75), bg.inputs["Color"].links[0].from_socket, rgba(0.86, 0.86, 0.85)))
    bg.inputs["Strength"].default_value = 0.82
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.angle, li.color = 3.9, math.radians(0.9), (1.0, 0.93, 0.84)
    o = e2f.link(bpy.data.objects.new("sun", li))
    o.rotation_euler = Vector((-0.46, -0.70, -0.62)).to_track_quat("-Z", "Y").to_euler()


def camera(name, target, az, dist, height, lens=35, fstop=8.0, frame=0):
    r = e2f.Rig(name, lens, fstop)
    r.cam.data.clip_end = 6000
    r.pose(frame, target, az, dist, height)
    return r


NOTE = []


def _demo(state, scene):
    J = None
    _sky(scene, state == "FLIGHT")
    if state != "FLIGHT":
        _apron(e2f.collection("ground"))
    if state in VARIANTS:
        J = build_jet(state, "RIVAL" if state == "RIVAL" else "WHITE", gear=True)
    elif state == "FLIGHT":
        J = build_jet("MAX", gear=False)
        key_pitch(J, None, 3.0)
    elif state == "LIVERIES":
        for i, l in enumerate(("WHITE", "RED", "STRIPES", "BLUE")):
            build_jet("MAX", l, gear=True, covers=i == 1, name=f"jet_{l.lower()}")["root"].location = (0, 14 - 38.0 * i, 0)
    elif state == "NOSE":
        J = build_jet("MAX", gear=True)
    elif state == "ENGINE":
        build_jet("MAX", gear=True)
        build_jet("NG", gear=True, name="old")["root"].location = (18.6, -38, 0)
    elif state == "FLAPS":
        J = build_jet("MAX", gear=True)
        key_flaps(J, 0, 0.0)
        key_flaps(J, 1, 1.0)
        key_flaps(J, 3, 1.0)
        F = build_jet("MAX", "RED", gear=True, lod="far", name="light")
        F["root"].location = (30, -45, 0)
        NOTE.append(("far", sum(len(o.data.polygons) for o in F["objects"] if o.type == "MESH")))
    elif state == "MARKS":
        J = build_jet("MAX", gear=True)
        key_pitch(J, 0, 0.0)
        key_pitch(J, 1, 8.0)
        key_pitch(J, 2, 0.0)
        lift_arrows(J)
        up, dn = pitch_arrow(J, up=True), pitch_arrow(J)
        for f in (0, 1, 2):
            key_mark(dn, f, 0.0)
            key_mark(up, f, 1.0 if f == 1 else 0.0)
        key_aoa(aoa_arc(J, 8), 1, 8.0)
        m = clearance_dim(J)
        key_ok(m, 2, 1.0)
        key_ok(m, 3, 0.0)
        key_clear(m, 2, m["h"])
        slide_engine(J, 2, 1.0)
        slide_engine(J, 3, 0.0)
        key_clear(m, 3, 0.0)
    elif state == "MODEL":
        for i, (v, l) in enumerate((("MAX", "WHITE"), ("NG", "BLUE"), ("CLASSIC", "STRIPES"), ("RIVAL", "RIVAL"))):
            T = table_model(v, l)
            T["root"].location = ((i % 2 - 0.5) * 0.62, (0.5 - i // 2) * 0.60, 0)
            NOTE.append((v, sum(len(o.data.polygons) for o in T["jet"]["objects"] if o.type == "MESH")))
    elif state == "TAIL":
        J = build_jet("MAX", gear=True)
        key_stab(J, 0, 0.0)
        key_stab(J, 1, 2.5)
    return J


if __name__ == "__main__":
    T0 = time.time()
    av = sys.argv[sys.argv.index("--") + 1:]
    st = av[av.index("--state") + 1]
    sc = e2f.reset(frames=10)
    e2f.cycles(sc, 24)
    _demo(st, sc)
    for i, (n, *v) in enumerate(VIEWS[st]):
        e2f.cut_to(sc, camera(n, *v, frame=i), i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(av[0]))
    print("SAVED", av[0], "faces", sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH"), NOTE, f"{time.time() - T0:.1f} s")
