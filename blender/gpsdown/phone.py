"""GPS Down (video 17, photoreal remake): set TABLE, the phone, the five arcs of satellites and the model city, on New
Glenn's bright model table (used unchanged). Parts are in phone_parts.py, re-exported: a chapter imports `table, phone`.

Build one state (one camera per frame 0, 1, ...; STATES / VIEWS at the end of this file):
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/phone.py -- out/gpsdown/r3d/sets/phone/arcs.blend --state ARCS
  bash blender/gpsdown/podrender.sh out/gpsdown/r3d/sets/phone/arcs.blend out/gpsdown/r3d/sets/phone/arcs 0,1,2,3 50 24

In a chapter:   table.build_table(**phone.ROOM);  col = e2f.collection("phone")
                scene.cycles.transparent_max_bounces = 16
                cam = table.camera("cam", *phone.view("lit"))        # target, az, dist, height, lens, fstop
Every set_* sets a state now and, with frame=, keys it (default easing). All values are plain floats.
Meters, table top z = 0. Hide or show a whole model with seq.visible(<dict>["root"], a, b).

PHONE   phone(col, loc=None, pose="flat"|"stand", yaw=0, parent=None, name="phone") -> P
        73.5 x 156 x 8.4 mm. flat: lies on the table at PHONE_AT (0, -0.20); stand: leans back 15 degrees on an oak block at STAND_AT
        (0, -0.185), top edge at z 0.165. P: root, device, face (an empty on the glass: x right, y up, z out), dot, halo, ghost, bars, mats.
  set_screen(P, v, frame)     0 = black glass, 1 = the lit map (every screen material's Value "on")
  set_drift(P, t, frame)      blue dot: 0 = on the road's middle (a crossing), 1 = in a block across the river; straight line
  set_dot(P, x, y, frame)     the same by hand, millimeters from the middle of the screen; the map is x -34..34, y -52..75
  set_ghost(P, v, frame)      dashed ring where the phone really is (0 = none, the default; 1 = shown, under the dot)
  set_halo(P, r, frame)       accuracy halo, radius in mm: 8 = steady (default), 13 = wide, 0 = none; cut off at the map's edge
  set_bar(P, i, on, frame)    bar i at the foot of the screen, 1 = its color, 0 = gray (Value "lit" of P["bars"][i])
  Systems 0..4: GPS blue, GLONASS red, Galileo amber, BeiDou violet, QZSS green (SYSTEMS, COLORS).
ARCS    arcs(col, loc=ARCS_AT (0, -0.095, 0), parent=None, name="arcs") -> A (root, mats, rolls)
        five wires with little beads-with-wings on a walnut plinth 0.47 wide, to stand behind phone(pose="stand"); arc 0 (GPS)
        is the outermost, radius 0.212, top at z 0.24; arc 4 radius 0.140.
  set_arc(A, i, on, frame)    1 = colored, 0 = gray (Value "lit")
  roll_arc(A, i, deg, frame)  slides the beads along the wire, within -9..9; positive = counterclockwise
COFFEE  coffee(col, loc=COFFEE_AT (0.142, -0.160, 0), parent=None, name="coffee", steam=True, yaw=-28) -> dict(root, steam)
        steam (a material): Value "phase" makes it rise (seq.run_phase(K["steam"], a, b, 0.6)), Value "on" 0..0.3 = how much.

CITY    city(col, loc=CITY_AT (0, -0.13, 0), parent=None, name="city", sats=True, receiver=None) -> C
        board 0.73 x 0.50, streets at z 0.020 (GROUND_Z), houses to about z 0.05. In the city's own space: the receiver (a tiny
        phone, top z 0.056) at CORNER (0, -0.066), the lawn at OFF (-0.129, -0.108), satellites at SATS (z 0.255 and 0.280),
        0..3 from left to right, each with a stopwatch on its post. C: root, light, sats, watches, pulses, threads, thread_mat, receiver.
        The rings, the blue dot and the green ring are LIGHT PROJECTED on ground and houses: one node group, C["light"], with one Value
        node per control; the set_* below key it.
  set_ring(C, i, grow, frame)    range ring i: 0 = none, 1 = grown out from under its satellite until it reaches the blue dot
  set_nudge(C, d, frame)         0..1: ring 3's radius is too big (by 0.055 m) and misses the crossing
  set_warn(C, v, frame)          0..1: ring 3 turns from blue to amber
  set_fix(C, s, frame)           the blue dot: 0 = on the street corner, 1 = on the lawn two blocks away. The four rings always pass
                                 through the dot (plus the nudge), so their crossing slides with it.
                                 Shot 17: set_warn and set_nudge 0 -> 1; then over the same frames set_fix 0 -> 1 and set_nudge 1 -> 0.
  set_fix_dot(C, k, frame)       size of the blue dot, 0 = none (default 1; 0 when sats=False)
  set_dim(C, v, frame)           1 = normal; 0.45 = the houses go darker so that the rings read (use it whenever rings are up)
  set_pulse(C, i, t, frame)      pulse on thread i: 0 = at the satellite, 1 = at the receiver; hidden at both ends
  set_watch(C, i, turns, frame)  stopwatch hand and the blue sector behind it, 0..1 turn
  key_signals(C, start, arrivals, turns_per_frame=None)    everything for shot 15: the pulses leave together at `start` and land at
                                 their own frames; each watch runs at the same speed and stops when its pulse lands. Needs seq (linear keys).
PINS    pins(C) -> C["pins"], C["cross"]     four pins 0.076 tall on city(..., sats=False): 0 GPS (blue, alone at (0.205, 0.020)),
        1 GLONASS, 2 Galileo, 3 BeiDou together round the crossing (PINS_AT, city space)
  set_pin(C, i, lift, frame)     0 = standing, 1 = 0.75 m up, out of frame (drop them in one by one)
  set_pin_on(C, i, on, frame)    1 = colored, 0 = gray
  set_agree(C, grow, frame)      green ring of light round the three, 0..1 (radius 0.052)
  set_cross(C, s, frame)         red X over the GPS pin: 0..0.5 the first stroke, 0.5..1 the second. It faces a camera in front.

view(name): dark, lit, map, drift, coffee (phone flat); arcs, arcs34, bars (phone standing); signals, signals34, rings, corner, watch,
pins (city). They assume the default places.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import phone_parts as pp  # noqa: E402
from phone_parts import *  # noqa: E402,F401,F403
from phone_parts import COLORS, CORNER, GROUND_Z, OFF, P, PH, PT, PW, PANEL_Y, STEP, bx, brass, cached, e2f, key, mat_glow, pm, rad, set_prop, set_val, tm, tp, value, walnut  # noqa: E402

PHONE_AT = (0.0, -0.20, 0.0)
STAND_AT = (0.0, -0.185, 0.0)
ARCS_AT = (0.0, -0.095, 0.0)
COFFEE_AT = (0.142, -0.160, 0.0)
CITY_AT = (0.0, -0.13, 0.0)
LEAN = 15.0                                   # the standing phone leans back this much (degrees)
SEAT = 0.0115                                 # and stands this high above the table
ARC_R0, ARC_DR, ARC_Z = 0.140, 0.0180, 0.024  # the innermost arc, the step between arcs, the plinth's top
SATS = ((-0.285, 0.045, 0.255), (-0.105, 0.205, 0.280), (0.105, 0.205, 0.280), (0.285, 0.045, 0.255))      # in the city's own space
RECEIVER_TOP = (CORNER[0], CORNER[1], GROUND_Z + 0.036)
NUDGE = 0.055                                 # how much too big ring 3 gets at nudge = 1
PINS_AT = ((0.205, 0.020), (-0.022, -0.066), (0.024, -0.070), (0.000, -0.030))     # GPS, then the three that agree
AGREE_AT = (0.001, -0.057)
ROOM = dict(lamp=False, key=12.0, key_from=(-1.7, -2.0, 1.9), key_aim=(0.0, -0.1, 0.1), rim=1.4, rim_aim=(0, -0.1, 0.1), front=False, back=("jars", "cup", "books", "rolls"))


# ----------------------------------------------------------------------------- the phone


def phone(col, loc=None, pose="flat", yaw=0.0, parent=None, name="phone"):
    loc = loc or (PHONE_AT if pose == "flat" else STAND_AT)
    root = tm.root_at(name, loc, yaw, col, parent)
    dev = tm.root_at(name + "_device", (0, 0, 0), 0.0, col, root)
    if pose == "stand":
        a = rad(90 - LEAN)
        dev.rotation_euler = (a, 0, 0)
        dev.location = (0, PH / 2 * math.cos(a), SEAT + PH / 2 * math.sin(a))
        _stand(col, root, name + "_stand")
    alu = cached("phone_alu", lambda: e2f.mat_metal("phone_alu", (0.30, 0.31, 0.33), rough=0.30, aniso=0.0))
    glass = pm("phone_glass", (0.004, 0.004, 0.005), 0.05)
    pp.loft(name + "_frame", PW, PH, pp.PR, [(0.0, 0.0024), (0.0005, 0.0011), (0.0014, 0.0003), (0.0025, 0.0), (0.0058, 0.0), (0.0069, 0.0003), (0.0076, 0.0010), (0.0077, 0.0016)], col, alu, dev)
    pp.loft(name + "_glass", PW - 0.0022, PH - 0.0022, pp.PR - 0.0011, [(0.0070, 0.0), (0.0078, 0.0), (0.0082, 0.0004), (PT, 0.0010)], col, glass, dev)
    dark = pm("phone_seam", (0.05, 0.052, 0.056), 0.5)
    for s, y, ln in ((1, 0.030, 0.0125), (-1, 0.040, 0.0105), (-1, 0.024, 0.0105)):      # the side buttons
        bx(f"{name}_button{s}{y}", (0.0016, ln, 0.0026), (s * PW / 2, y, 0.0042), col, alu, dev, 0.0005)
    for s in (-1, 1):
        for y in (-0.058, 0.058):
            bx(f"{name}_seam{s}{y}", (0.0004, 0.0009, 0.0034), (s * PW / 2, y, 0.0042), col, dark, dev, 0)
    face = tm.root_at(name + "_face", (0, 0, PT), 0.0, col, dev)
    mats_ = {k: pp.mat_screen(f"{name}_scr_{k}", c) for k, c in pp.MAP.items()}
    pp.map_mesh(col, face, name + "_map", mats_)
    # the switched-off screen: one sheet of black glass over everything, see-through when the screen is on
    cover_m = pp.mat_cover(name + "_cover_m")
    cover = tm.slab(name + "_cover", [(x / 1000, y / 1000) for x, y in pp.rounded(2 * pp.SW + 0.6, 2 * pp.SH + 0.6, pp.SR + 0.3, 12)], STEP * 27, STEP * 28, col, cover_m, 0.0, face)
    cover.visible_shadow = False
    lens = tm.root_at(name + "_lens", (0, 0.0708, STEP * 20), 0.0, col, face)
    pp.flat_disc(name + "_hole", 0, 0.0021, 0, col, glass, lens, 32)
    pp.flat_disc(name + "_iris", 0, 0.0008, STEP, col, pm("phone_iris", (0.01, 0.016, 0.04), 0.03), lens, 24)
    # five bars, rising like steps
    bars = []
    for i in range(5):
        mt = pp.mat_screen(f"{name}_bar{i}", COLORS[i], gray=True, strength=1.25)
        h = 6.2 + 2.0 * i
        o = tm.slab(f"{name}_bar{i}", [(x / 1000, y / 1000) for x, y in pp.rounded(7.4, h, 1.3, 6, (i - 2) * 10.6, -72.0 + h / 2)], STEP * 17, STEP * 18, col, mt, 0.0, face)
        o.visible_shadow = False
        bars.append(mt)
    # the dot, its halo, and the dashed ring that stays where the phone really is
    halo_m = pp.mat_halo(name + "_halo_m", face)
    dot = tm.root_at(name + "_dot", (0, 0, STEP * 21), 0.0, col, face)
    halo = pp.flat_disc(name + "_halo", 0, 1.0, 0, col, halo_m, dot, 96)
    white, blue = pp.mat_screen(name + "_dot_white", (1, 1, 1), strength=1.25), pp.mat_screen(name + "_dot_blue", (0.0, 0.075, 1.0), strength=1.0)
    pp.flat_disc(name + "_dot_w", 0, 0.0038, STEP, col, white, dot)
    pp.flat_disc(name + "_dot_b", 0, 0.0029, STEP * 2, col, blue, dot)
    ghost_m = pp.mat_screen(name + "_ghost_m", (0.02, 0.02, 0.03))
    ghost = tm.root_at(name + "_ghost", (pp.DOT_ROAD[0] / 1000, pp.DOT_ROAD[1] / 1000, STEP * 20), 0.0, col, face)
    pp.flat_disc(name + "_ghost_ring", 0.0036, 0.0045, 0, col, ghost_m, ghost, dash=9)
    Q = {"root": root, "device": dev, "face": face, "dot": dot, "halo": halo, "ghost": ghost, "bars": bars, "mats": list(mats_.values()) + bars + [halo_m, white, blue, ghost_m, cover_m], "name": name, "col": col}
    set_drift(Q, 0.0)
    set_halo(Q, 8.0)
    set_ghost(Q, 0.0)
    return Q


def _stand(col, root, name):
    """An oak block with a groove, and a brass back rest."""
    oak = tm.mats()["beech"]
    pts = [(-0.020, 0.0), (0.040, 0.0), (0.040, 0.009), (0.016, 0.0125), (0.0140, 0.0085), (-0.0125, 0.0085), (-0.0125, 0.0150), (-0.0165, 0.0165), (-0.020, 0.0150)]
    P(e2f.prism(name + "_block", pts, -0.045, 0.045, col, oak, 0.0010), root)
    t = rad(LEAN)
    a = Vector((0, 0.0145, 0.010))
    r = tm.root_at(name + "_rest", tuple(a), 0.0, col, root)
    r.rotation_euler = (-t, 0, 0)
    bx(name + "_plate", (0.046, 0.0020, 0.085), (0, 0.0002, 0.0425), col, brass(), r, 0.0008)


def set_screen(Q, v, frame=None):
    for mt in Q["mats"]:
        set_val(mt, "on", v, frame)


def set_dot(Q, x, y, frame=None):
    o = Q["dot"]
    o.location.x, o.location.y = x / 1000, y / 1000
    key(o, "location", frame)


def set_drift(Q, t, frame=None):
    a, b = pp.DOT_ROAD, pp.DOT_OFF
    set_dot(Q, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, frame)


def set_halo(Q, r, frame=None):
    o = Q["halo"]
    s = max(r, 0.01) / 1000
    o.scale = (s, s, 1.0)
    key(o, "scale", frame)


def set_ghost(Q, v, frame=None):
    s = max(v, 0.0001)
    Q["ghost"].scale = (s, s, 1.0)
    key(Q["ghost"], "scale", frame)


def set_bar(Q, i, on, frame=None):
    set_val(Q["bars"][i], "lit", on, frame)


# ----------------------------------------------------------------------------- the five arcs


def arc_radius(i):
    return ARC_R0 + ARC_DR * (4 - i)


def arcs(col, loc=ARCS_AT, parent=None, name="arcs"):
    root = tm.root_at(name, loc, 0.0, col, parent)
    w = 2 * arc_radius(0) + 0.050
    bx(name + "_foot", (w - 0.012, 0.044, 0.005), (0, 0, 0.0025), col, pm("shadow_gap", (0.01, 0.01, 0.01), 0.7), root, 0)
    bx(name + "_plinth", (w, 0.056, ARC_Z - 0.004), (0, 0, 0.004 + (ARC_Z - 0.004) / 2), col, walnut(), root, 0.002)
    rnd = random.Random(3)
    A = {"root": root, "mats": [], "rolls": [], "name": name}
    for i in range(5):
        R = arc_radius(i)
        mt = pp.mat_system(f"{name}_m{i}", COLORS[i], 0.22)
        z0 = ARC_Z + 0.004
        tm.wire(f"{name}_wire{i}", [(R * math.cos(math.pi * k / 64), 0, z0 + R * math.sin(math.pi * k / 64)) for k in range(65)], 0.00075, col, mt, root, smooth=False)
        for s in (-1, 1):
            tm.cyl(f"{name}_socket{i}{s}", 0.0042, ARC_Z - 0.0005, ARC_Z + 0.0050, col, brass(), loc=(s * R, 0, 0), parent=root, seg=24, r1=0.0024)
        roll = tm.root_at(f"{name}_roll{i}", (0, 0, z0), 0.0, col, root)
        n = (8, 7, 7, 7, 5)[i]
        for k in range(n):
            a = rad(22 + 136 * (k + 0.5 + rnd.uniform(-0.12, 0.12)) / n)
            c = tm.root_at(f"{name}_b{i}_{k}", (R * math.cos(a), 0, R * math.sin(a)), 0.0, col, roll)
            c.rotation_euler = (0, -(a - math.pi / 2), 0)
            tm.ball(f"{name}_bead{i}_{k}", 0.0056, (0, 0, 0), col, mt, 28, c)
            for s in (-1, 1):                    # two little wings, seen from the front as a tiny satellite
                bx(f"{name}_wing{i}_{k}{s}", (0.0068, 0.0007, 0.0052), (s * 0.0102, 0, 0), col, mt, c, 0.0002)
        A["mats"].append(mt)
        A["rolls"].append(roll)
    return A


def set_arc(A, i, on, frame=None):
    set_val(A["mats"][i], "lit", on, frame)


def roll_arc(A, i, deg, frame=None):
    A["rolls"][i].rotation_euler = (0, -rad(deg), 0)
    key(A["rolls"][i], "rotation_euler", frame)


# ----------------------------------------------------------------------------- the coffee


def coffee(col, loc=COFFEE_AT, parent=None, name="coffee", steam=True, yaw=-28.0):
    root = tm.root_at(name, loc, yaw, col, parent)
    white = pm("cup_ceramic", (0.62, 0.61, 0.585), 0.22, **{"Coat Weight": 0.5, "Coat Roughness": 0.04})
    tm.vlathe(name + "_saucer", [(0.0, 0), (0.0, 0.030), (0.0022, 0.034), (0.0105, 0.066), (0.0125, 0.0672), (0.0132, 0.0662), (0.0055, 0.038), (0.0045, 0.028), (0.0045, 0)], 96, col, [white], parent=root)
    tm.vlathe(name + "_cup", [(0.0045, 0), (0.0045, 0.0225), (0.0070, 0.0245), (0.0100, 0.0275), (0.0200, 0.0350), (0.0360, 0.0398), (0.0580, 0.0415), (0.0592, 0.0408), (0.0590, 0.0398), (0.0360, 0.0376), (0.0200, 0.0325), (0.0110, 0.0240), (0.0095, 0)],
              96, col, [white], parent=root)
    brew, nd, b = e2f.material(name + "_brew", Roughness=0.06)
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), s.inputs[0])
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", s.outputs["X"], 2.0), nd.math("POWER", s.outputs["Y"], 2.0)))
    nd.set(b, "Base Color", nd.ramp(nd.math("DIVIDE", r, 0.0384), [(0.0, e2f.rgba(0.030, 0.012, 0.005)), (0.88, e2f.rgba(0.036, 0.014, 0.006)), (0.97, e2f.rgba(0.20, 0.085, 0.030))]))
    pp.flat_disc(name + "_top", 0, 0.0388, 0.0480, col, brew, root, 96)
    tm.wire(name + "_handle", [(0.0385, 0, 0.049), (0.0500, 0, 0.0525), (0.0620, 0, 0.0470), (0.0625, 0, 0.0330), (0.0520, 0, 0.0225), (0.0350, 0, 0.0225)], 0.0036, col, white, root).data.bevel_resolution = 6
    out = {"root": root, "steam": None}
    if steam:
        mt, nd, o = tp.bare(name + "_steam_m")
        s = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(e2f.object_coords(nd), s.inputs[0])
        c = nd.new("ShaderNodeCombineXYZ")
        nd.l.new(nd.math("MULTIPLY", s.outputs["X"], 2.6), c.inputs["X"])
        nd.l.new(nd.math("SUBTRACT", s.outputs["Z"], nd.math("MULTIPLY", value(nd, "phase", 0.0), 0.05)), c.inputs["Y"])
        n = nd.noise(26.0, 3.0, 0.5, c.outputs[0])
        wisp = nd.math("POWER", nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", n, 0.5)), 9.0), clamp=True), 2.0)
        up = nd.math("DIVIDE", s.outputs["Z"], 0.09, clamp=True)
        side = nd.math("SUBTRACT", 1.0, nd.math("POWER", nd.math("DIVIDE", nd.math("ABSOLUTE", s.outputs["X"]), 0.026, clamp=True), 2.0), clamp=True)
        env = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", up, 5.0, clamp=True), nd.math("SUBTRACT", 1.0, up)), side)
        em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(0.95, 0.97, 1.0), "Strength": 0.9})
        tr, mix = nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader")
        nd.set(mix, 0, nd.math("MULTIPLY", nd.math("MULTIPLY", wisp, env), value(nd, "on", 0.30)))
        nd.l.new(tr.outputs[0], mix.inputs[1])
        nd.l.new(em.outputs[0], mix.inputs[2])
        nd.l.new(mix.outputs[0], o.inputs["Surface"])
        q = bx(name + "_steam", (0.056, 0.0, 0.09), (0, 0, 0.0), col, mt, None, 0)
        bpy.data.objects.remove(q, do_unlink=True)
        me = bpy.data.meshes.new(name + "_steam")
        me.from_pydata([(-0.028, 0, 0), (0.028, 0, 0), (0.028, 0, 0.09), (-0.028, 0, 0.09)], [], [(0, 1, 2, 3)])
        me.materials.append(mt)
        q = P(e2f.link(bpy.data.objects.new(name + "_steam", me), col), root)
        q.location = (0, 0, 0.049)
        q.rotation_euler = (0, 0, -rad(yaw))
        for a in ("visible_shadow", "visible_diffuse", "visible_glossy"):
            setattr(q, a, False)
        out["steam"] = mt
    return out


# ----------------------------------------------------------------------------- the model city


def city(col, loc=CITY_AT, parent=None, name="city", sats=True, receiver=None):
    root = tm.root_at(name, loc, 0.0, col, parent)
    proj = pp.Projector(name + "_light", root, [s[:2] for s in SATS], CORNER, AGREE_AT)
    m = pp.city_mats(name, proj)
    pp.city_ground(col, root, name, m)
    C = {"root": root, "light": proj, "mats": m, "name": name, "col": col}
    if receiver if receiver is not None else sats:
        C["receiver"] = _receiver(col, root, name + "_receiver")
    if not sats:
        proj.set("dot", 0.0)
        return C
    C.update(sats=[], watches=[], pulses=[], threads=[])
    thread = mat_glow(name + "_thread_m", (0.30, 0.62, 1.0), 0.9)
    glow = mat_glow(name + "_pulse_m", (0.55, 0.85, 1.0), 6.0)
    halo = mat_glow(name + "_pulseh_m", (0.03, 0.26, 1.0), 2.2, soft=True)
    C["thread_mat"] = thread
    for i, (x, y, z) in enumerate(SATS):
        nm = f"{name}_sat{i}"
        # the post stands on the walnut rim and carries the satellite and, lower, the stopwatch
        px, py = ((-1 if x < 0 else 1) * (pp.BOARD[0] / 2 + 0.0065), y) if i in (0, 3) else (x, pp.BOARD[1] / 2 + 0.0065)
        tm.cyl(nm + "_socket", 0.0052, 0.0200, 0.0260, col, brass(), loc=(px, py, 0), parent=root, seg=28, r1=0.0030)
        tm.wire(nm + "_post", [(px, py, 0.021), (px, py, z - 0.040), (px, py, z - 0.010), (x + (px - x) * 0.5, y + (py - y) * 0.5, z - 0.004), (x, y, z - 0.004)], 0.0014, col, brass(), root)
        C["sats"].append(pp.hanging_satellite(col, root, nm, (x, y, z), 0.80, (-16, -7, 9, 18)[i]))
        C["watches"].append(pp.stopwatch(col, root, f"{name}_watch{i}", (px, py - 0.006, z - 0.076)))
        a, b = Vector((x, y - 0.006, z - 0.016)), Vector(RECEIVER_TOP)
        L = (b - a).length
        o = tm.rod(f"{name}_thread{i}", a, b, 0.0006, col, thread, root, 8)
        o.visible_shadow = False
        C["threads"].append(o)
        e = tm.root_at(f"{name}_lane{i}", tuple(a), 0.0, col, root)
        e.rotation_euler = (b - a).to_track_quat("X", "Z").to_euler()
        q = tm.root_at(f"{name}_pulse{i}", (0, 0, 0), 0.0, col, e)
        q["t"] = 0.0
        core = tm.ball(f"{name}_pulse{i}_core", 0.0034, (0, 0, 0), col, glow, 20, q)
        tail = e2f.lathe(f"{name}_pulse{i}_tail", [(-0.050, 0), (-0.030, 0.0007), (0.0, 0.0022), (0.001, 0)], 16, col, [glow])
        ball = tm.ball(f"{name}_pulse{i}_halo", 0.0095, (0, 0, 0), col, halo, 24, q)
        P(tail, q)
        for k in (core, tail, ball):
            k.visible_shadow = False
        pp.prop_driver(q, "location", 0, q, "t", f"{L:.5f}*v")
        for k in range(3):
            pp.prop_driver(q, "scale", k, q, "t", "min(1,max(0.0001,25*v))*(1 if v<0.9995 else 0.0001)")
        C["pulses"].append(q)
    return C


def _receiver(col, parent, name):
    """The receiver: a tiny phone standing on a brass foot, its lit side to the camera."""
    r = tm.root_at(name, (CORNER[0], CORNER[1], GROUND_Z), 0.0, col, parent)
    tm.vlathe(name + "_foot", [(0, 0), (0, 0.0052), (0.0012, 0.0052), (0.0024, 0.0040), (0.0024, 0)], 40, col, [brass()], parent=r)
    d = tm.root_at(name + "_body", (0, 0, 0.0020), 0.0, col, r)
    d.rotation_euler = (rad(-10), 0, 0)
    bx(name + "_case", (0.0165, 0.0026, 0.0330), (0, 0, 0.0165), col, tm.mats()["dark"], d, 0.0010)
    bx(name + "_screen", (0.0142, 0.0004, 0.0298), (0, -0.0014, 0.0165), col, cached("rcv_screen", lambda: pp.mat_screen("rcv_screen", (0.10, 0.42, 0.95), strength=0.9)), d, 0)
    dot = pp.flat_disc(name + "_dot", 0, 0.0032, 0, col, cached("rcv_dot", lambda: pp.mat_screen("rcv_dot", (1, 1, 1), strength=1.2)), d, 28)
    dot.location, dot.rotation_euler = (0, -0.00175, 0.0170), (rad(90), 0, 0)
    return {"root": r}


def set_ring(C, i, grow, frame=None):
    C["light"].set(f"grow{i}", grow, frame)


def set_nudge(C, d, frame=None):
    C["light"].set("extra", NUDGE * d, frame)


def set_warn(C, v, frame=None):
    C["light"].set("warn", v, frame)


def set_fix(C, s, frame=None):
    C["light"].set("fx", CORNER[0] + (OFF[0] - CORNER[0]) * s, frame)
    C["light"].set("fy", CORNER[1] + (OFF[1] - CORNER[1]) * s, frame)


def set_dim(C, v, frame=None):
    C["light"].set("dim", v, frame)


def set_fix_dot(C, v, frame=None):
    C["light"].set("dot", v, frame)


def set_pulse(C, i, t, frame=None):
    set_prop(C["pulses"][i], "t", t, frame)


def set_watch(C, i, turns, frame=None):
    w = C["watches"][i]
    w["hand"].rotation_euler = (0, 0, -math.tau * turns)
    key(w["hand"], "rotation_euler", frame)
    set_val(w["mat"], "turns", turns, frame)


def _linear(idblock, frames):
    from seq import set_linear
    set_linear(idblock, set(frames))


def key_signals(C, start, arrivals, turns_per_frame=None):
    """All four pulses leave at `start` and arrive at their own frames; each stopwatch stops when its pulse lands."""
    k = turns_per_frame or 0.82 / (max(arrivals) - start)
    for i, f in enumerate(arrivals):
        set_pulse(C, i, 0.0, start)
        set_pulse(C, i, 1.0, f)
        set_watch(C, i, 0.0, start)
        set_watch(C, i, k * (f - start), f)
        _linear(C["pulses"][i], (start, f))
        _linear(C["watches"][i]["hand"], (start, f))
        _linear(C["watches"][i]["mat"].node_tree, (start, f))


# ----------------------------------------------------------------------------- the four position pins


def pins(C, name="pins"):
    col, root = C["col"], C["root"]
    colors = (COLORS[0], COLORS[1], COLORS[2], COLORS[3])
    out = []
    for i, (x, y) in enumerate(PINS_AT):
        out.append(pp.position_pin(col, root, f"{name}{i}", colors[i], (x, y, GROUND_Z)))
    C["pins"] = out
    red = mat_glow(name + "_cross_m", (0.85, 0.022, 0.012), 1.2)
    x = tm.root_at(name + "_cross", (0, -0.0240, 0.056), 0.0, col, out[0]["root"])
    x.rotation_euler = (rad(90 - 30), 0, 0)
    x["s"] = 0.0
    L = 0.070
    for k, a in enumerate((-45.0, -135.0)):
        q = tm.root_at(f"{name}_stroke{k}", (-L / 2 * math.cos(rad(a)), -L / 2 * math.sin(rad(a)), 0.0004 * k), a, col, x)
        b = tm.slab(f"{name}_bar{k}", [(0, -0.0024), (L, -0.0024), (L, 0.0024), (0, 0.0024)], 0, 0.0002, col, red, 0.0, q)
        for v in ("visible_shadow", "visible_diffuse", "visible_glossy"):
            setattr(b, v, False)
        pp.prop_driver(q, "scale", 0, x, "s", f"min(1,max(0.0001,2*v-{k}))")
        pp.prop_driver(q, "scale", 1, x, "s", f"1 if 2*v>{k} else 0.0001")
    C["cross"] = x
    return out


def set_pin(C, i, lift, frame=None):
    o = C["pins"][i]["root"]
    o.location.z = GROUND_Z + 0.75 * lift
    key(o, "location", frame)


def set_pin_on(C, i, on, frame=None):
    set_val(C["pins"][i]["mat"], "lit", on, frame)


def set_agree(C, grow, frame=None):
    C["light"].set("agree", grow, frame)


def set_cross(C, s, frame=None):
    set_prop(C["cross"], "s", s, frame)


# ----------------------------------------------------------------------------- views, states


VIEW = {      # target, az, dist, height above target, lens, fstop
    "dark": ((0.025, -0.190, 0.0), 101, 0.40, 0.33, 50, 5.6),
    "lit": ((0.025, -0.190, 0.0), 101, 0.40, 0.33, 50, 5.6),
    "map": ((0.0, -0.213, 0.008), 94, 0.12, 0.40, 50, 8.0),
    "drift": ((0.0, -0.208, 0.008), 98, 0.17, 0.35, 50, 8.0),
    "coffee": ((0.060, -0.170, 0.020), 106, 0.56, 0.36, 50, 4.0),
    "arcs": ((0.0, -0.14, 0.118), 90, 0.98, 0.16, 50, 4.0),
    "arcs34": ((0.0, -0.13, 0.120), 116, 0.92, 0.22, 50, 4.0),
    "bars": ((0.0, -0.172, 0.066), 97, 0.42, 0.12, 50, 5.6),
    "signals": ((0.0, -0.14, 0.115), 90, 1.46, 0.52, 50, 4.0),
    "signals34": ((0.0, -0.13, 0.115), 112, 1.40, 0.48, 50, 4.0),
    "rings": ((0.0, -0.150, 0.020), 91, 0.88, 1.05, 50, 5.6),
    "corner": ((-0.050, -0.205, 0.022), 98, 0.38, 0.50, 50, 5.6),
    "watch": ((-0.355, -0.09, 0.205), 100, 0.40, 0.05, 50, 5.6),
    "pins": ((0.070, -0.145, 0.045), 97, 0.76, 0.45, 50, 4.0),
}


def view(name):
    return VIEW[name]


def _room(**over):
    from table import build_table
    build_table(**dict(ROOM, **over))
    return e2f.collection("phone")


def state_phone(kind):
    col = _room()
    Q = phone(col, pose="flat", yaw=-6.0)
    K = coffee(col)
    set_screen(Q, 0.0, 0)                    # frame 0 is dark, the rest are lit
    set_screen(Q, 1.0, 1)
    set_drift(Q, 0.0, 2)
    set_drift(Q, 1.0, 3)
    set_ghost(Q, 0.0, 2)
    set_ghost(Q, 1.0, 3)
    set_drift(Q, 0.0, 4)
    set_ghost(Q, 0.0, 4)
    return Q, K


def state_arcs():
    col = _room()
    Q = phone(col, pose="stand")
    A = arcs(col)
    for f, on in ((0, 1.0), (1, 0.0), (2, 0.0), (3, 0.0)):
        set_arc(A, 0, on, f)
        set_bar(Q, 0, on, f)
        set_halo(Q, 8.0 if on else 13.0, f)
    return Q, A


def state_cityfix():
    C = city(_room())
    for i, t in enumerate((0.62, 0.74, 0.52, 0.44)):
        set_pulse(C, i, t, 0)
        set_pulse(C, i, 1.0, 2)
        set_watch(C, i, (0.50, 0.50, 0.50, 0.50)[i], 0)
        set_watch(C, i, (0.67, 0.58, 0.74, 0.80)[i], 2)
        set_ring(C, i, 0.0, 1)
        set_ring(C, i, 1.0, 2)
    set_dim(C, 1.0, 1)
    set_dim(C, 0.45, 2)
    set_warn(C, 0.0, 3)
    set_warn(C, 1.0, 4)
    set_nudge(C, 0.0, 3)
    set_nudge(C, 1.0, 4)
    set_nudge(C, 0.0, 5)
    set_fix(C, 0.0, 4)
    set_fix(C, 1.0, 5)
    return C


def state_fourpins():
    C = city(_room(), sats=False)
    pins(C)
    set_dim(C, 0.6)
    set_agree(C, 0.0, 0)
    set_agree(C, 1.0, 1)
    set_cross(C, 0.0, 0)
    set_cross(C, 1.0, 1)
    set_pin_on(C, 0, 1.0, 1)
    set_pin_on(C, 0, 0.0, 2)
    return C


STATES = {"PHONE": lambda: state_phone("all"), "ARCS": state_arcs, "CITYFIX": state_cityfix, "FOURPINS": state_fourpins}
VIEWS = {     # state: [(what the frame shows, view)]; the demo states are keyed so that each frame shows another moment
    "PHONE": [("dark", "dark"), ("lit", "lit"), ("map", "map"), ("drift", "drift"), ("coffee", "coffee")],
    "ARCS": [("five", "arcs"), ("four", "arcs"), ("four34", "arcs34"), ("bars", "bars")],
    "CITYFIX": [("signals", "signals"), ("signals34", "signals34"), ("rings", "rings"), ("cross", "corner"), ("nudged", "rings"), ("slid", "rings"), ("watch", "watch")],
    "FOURPINS": [("pins", "pins"), ("crossed", "pins"), ("gray", "pins")],
}


if __name__ == "__main__":
    import time

    import table
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.abspath(os.path.join(HERE, "..", "..", "out", "gpsdown", "r3d", "sets", "phone", "phone.blend"))
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "PHONE"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    STATES[STATE]()
    for i, (name, v) in enumerate(views):
        e2f.cut_to(scene, table.camera(f"cam_{name}", *view(v)), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], f"build {time.time() - t0:.1f}s", flush=True)
