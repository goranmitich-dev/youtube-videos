"""Solar Superstorm (video 16), set SPACE, part 4: the spacecraft.

All craft are generic: no logos, flags, lettering or real designs, no windows with anything inside. Sizes in meters.
In every solar craft local +X points at the Sun; the station, the satellite and the flat satellites fly toward +X with
the Earth below (-Z). Parts, foil, wings and materials come from craft_parts.py.

    import craft, seq
    S = craft.station(col)                                   # every model: f(col=None, name="...", ...) -> dict S
    S["root"].location = (x, y, z)                           # one empty carries the whole model: move, turn, scale it
    craft.sun_track(S, 42)
    craft.key_value(S, "shelter", [(a, 0.0), (a + 15, 1.0)])

MODELS. Each returns a dict with "root" (empty), "objects" [meshes], "mats" {name: material} and "value_mats" {Value
name: [materials]}, plus the parts named below. `col` is a collection (None makes one). Use a new `name` per copy.
Values: set_value(S, name, v) or key_value(S, name, [(frame, v), ...]) reach every material that has the Value node.
Every craft has "weathered" (0..1).
  observatory(col, name, weathered=0.0)   4.2 m tall (z -1.8..2.1, whip antenna to 2.35), wings to y = +-6.0. Parts:
        wings [2 pivots: turn about their local Y], dish, coronagraph (pivot; the disk is 2.57 m ahead of it on local
        +X: world (1.97, 0.26, 1.83) at rest, radius 0.148; the tube's mouth is at x = 1.35).
  lookout(kind, col, name, weathered=0.12)   0 = a drum 2.3 m across with booms (part "spin": turn it about Z; its
        booms reach x +-4.3 and y +-5.8), 1 = a box with a 5.5 m boom up and back (tip at -4.6, 0, 3.2), 2 = a small
        six-sided body with wings (y +-2.9). Value "wake" 0..1: five small green lamps on the shaded side (-X) come
        on one after another. Part "readout" = the lamps.
  new_lookout(col, name)   an eight-sided craft, 5 m across the wing panels. Value "wake"; parts readout, dish,
        coronagraph.
  weather_sat(col, name)   body 2.2 x 2.2 x 3.1 m, one wing out to y = -10.4, Earth telescopes below. Parts wings [1],
        dish, coronagraph (pivot at (-1.05, 0.05, 2.42), mouth at x = 1.10, the disk at x = 1.95, radius 0.27).
  station(col, name)   truss 96 m along Y at z = 5.2, modules in a row along X (x -30..27, z 0), four pairs of solar
        arrays at y = +-33, +-46 reaching x +-32. Value "shelter" 0..1 lights one module softly (the middle one,
        x -4.6..4.6, radius 2.35, centered on the root) with a halo. Parts modules {shelter, fore_node, fore, aft_node,
        aft, tail, port, starboard, below: pivots}, shelter (mesh), halo, arrays [8 pivots], radiators [2].
        sun_track(S, beta) turns the arrays beta degrees from cells-up toward -Y.
  satellite(col, name, weathered=0.0)   body 2.3 x 1.45 x 1.35 m, wings to y = +-6.8, cells up. Parts wings, dish.
  flat_sat(col, name, deployed=False)   one flat satellite, 2.8 (Y) x 1.5 (Z) x 0.16 m (X).
  stack(n=49, col, name, gap=0.26, ...)   n of them in a line along X, number 0 in front, standing like cards; parts
        holders [empties], sats [meshes, one shared mesh], trails [streaks, hidden until key_outcome]. set_gap(S, gap);
        key_gap(S, [(frame, gap), ...]): 0.26 = a tight stack, 2 to 3 = a drifting, slightly tumbling line.
  key_outcome(S, a, b, gap=3.0, lost=38, fall=(ahead, down), climb=(ahead, up), trail=22, width=9, seed=3)
        -> (indices lost, indices that climb, burn frames in order: for a counter). Keys frames a..b from a line `gap`
        apart (the gap that key_gap ended on): 38 sink and burn up as short streaks, 11 climb with a faint blue plume.
        Do not key key_gap at frames after a.

AIR AND ORBIT (shot 58), in the satellite's space (craft at the origin, flying +X):
  drag(col, name, ...)  -> dict; Values "drag" (0..1 how visible) and "phase" (meters the air has moved; key it
        steadily, about 14 a second). A faint cushion glows in front of the body.
  orbit_line(col, name, radius=140, sag=26, ghost=True, ...)  -> dict; the line runs ahead along +X and down with the
        Earth; key_sag(S, [(frame, 0..1), ...]) lets it fall (a shape key, S["sag"], not a node). The dashed ghost
        stays on the old orbit. Value "line" (0..1) is the brightness of both.

LIGHT AND STAND-INS
  light_rig(col, center, size, sun, power=5.2, fill=1.0, fill_dir=(0,0,-1), rim=0.0, card=1.0, fill_color) -> {name: light}
        hard Sun from the direction `sun` (vector toward it), a blue fill from fill_dir, and "cards" only metal and
        foil reflect (gold needs something to reflect in black space; use card=0 for the station). size = the craft's
        rough radius. The lamps do not follow the craft: rig them where it is. Only one Sun per scene: if another set
        file already made it, delete L["sun"].
  earth_standin(col, altitude, radius=4000, below=(0,0,0)) + set_earth_sun(E, sun)   the simple blue Earth; it lights
        itself, so the craft cast no shadows on it. Its center is at below - (0, 0, radius + altitude).
        hide_earth(R) takes it out for the real globe: put that at the same center and radius, with visible_shadow
        off (else it blocks the fill light), and keep the craft's shadows off it (the scale is not real).
  sun_standin(col, direction, dist=900, size=1.0, at=(0,0,0), strength=1.0)   a hot disk with a glare, camera only;
        Value "sun".

DEMO SCENES. build_craft(state, scene=None, earth=True, sun_disk=True, stars=0.6, col=None) -> dict with craft (or
crafts), lights, earth, sun_disk, sun_dir (and air, orbit for DRAG). States: STATES, cameras: VIEWS, near and far clip:
CLIP (the Earth needs clip=(0.5, 12000) on a seq.Cam). camera(scene, state, i, frame, at) cuts one in.
The scene needs transparent_max_bounces 24 (build_craft sets it): glow shells lie many deep.

    blender -b --factory-startup -P blender/solarstorm/craft.py -- out.blend --state STATION
"""
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import craft_parts as K  # noqa: E402  (puts blender/newglenn and blender/lib on the path)
from craft_parts import AMBER, BACK, BLACK, CELLS, DARK, GOLD, HOLE, LENS, METAL, MIRROR, SILVER, WHITE  # noqa: E402
import e2f  # noqa: E402
import pad as P  # noqa: E402
import spacekit  # noqa: E402

HALF = math.pi / 2


def _col(col, name):
    return col or e2f.collection(name)


def _key(sock, pts, linear=False):
    for f, v in pts:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)


def set_value(S, name, v):
    """Set a Value node ("weathered", "wake", "shelter", "drag", "phase") on every material of a model that has it."""
    for m in S["value_mats"].get(name, []):
        m.node_tree.nodes[name].outputs[0].default_value = v


def key_value(S, name, pts):
    """Key it through [(frame, value), ...] on every material that has it."""
    for m in S["value_mats"].get(name, []):
        _key(m.node_tree.nodes[name].outputs[0], pts)


def _pack(kit, value_mats=None, **parts):
    vm = {"weathered": kit.M["aging"]}
    vm.update(value_mats or {})
    return {"root": kit.root, "objects": kit.objects, "mats": kit.M, "value_mats": vm, **parts}


# ----------------------------------------------------------------------------- the old observatory


def observatory(col=None, name="observatory", weathered=0.0):
    col = _col(col, name)
    M = K.mats(weathered, name, cell=0.072)
    k = K.Kit(col, name, M)
    r = k.rnd
    # the service module: a foil box on a machined frame
    g = P.Geo()
    K.foil_box(g, (0, 0, -1.00), (1.80, 2.00, 1.25), GOLD, r, cell=0.075, amp=0.012, puff=0.022, skip="Xy")
    K.foil_patch(g, (0.90, -1.00, -1.625), (0.90, 1.00, -1.625), (0.90, 1.00, -0.375), (0.90, -1.00, -0.375), SILVER, r, 0.085, 0.009, 0.012)
    K.foil_patch(g, (-0.90, -1.00, -1.625), (0.90, -1.00, -1.625), (0.90, -1.00, -0.375), (-0.90, -1.00, -0.375), GOLD, r)
    # the payload module: a dark foil core, gold on its back and top
    K.foil_box(g, (-0.05, 0, 0.62), (1.50, 1.12, 1.66), BLACK, r, cell=0.075, amp=0.012, puff=0.02, skip="xZ")
    K.foil_patch(g, (-0.80, 0.56, -0.21), (-0.80, -0.56, -0.21), (-0.80, -0.56, 1.45), (-0.80, 0.56, 1.45), GOLD, r)
    K.foil_patch(g, (-0.80, -0.56, 1.45), (0.70, -0.56, 1.45), (0.70, 0.56, 1.45), (-0.80, 0.56, 1.45), GOLD, r)
    k.geo(g, "foil", smooth=False, recalc=False)
    g = P.Geo()
    for z in (-1.63, -0.37):                                  # the frame's rails and posts, standing just off the foil
        for s in (-1, 1):
            g.box((0, s * 1.012, z), (1.86, 0.045, 0.055), METAL)
            g.box((s * 0.912, 0, z), (0.045, 2.02, 0.055), METAL)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((sx * 0.912, sy * 1.012, -1.0), (0.05, 0.05, 1.28), METAL)
    # the deck between the two modules, and the payload's corner posts
    g.box((0.06, 0, -0.285), (2.05, 2.10, 0.055), WHITE)
    for sy in (-1, 1):
        for x in (-0.84, 0.74):
            g.box((x, sy * 0.60, 0.60), (0.045, 0.045, 1.74), METAL)
        g.box((-0.05, sy * 0.60, 1.475), (1.62, 0.045, 0.045), METAL)
        g.beam((-0.84, sy * 0.60, -0.25), (0.74, sy * 0.60, 1.46), 0.028, METAL)
    for x in (-0.84, 0.74):
        g.box((x, 0, 1.475), (0.045, 1.20, 0.045), METAL)
    # equipment panels on the service module
    g.box((0.10, -1.034, -1.00), (0.92, 0.026, 0.80), MIRROR)
    g.box((0.10, 1.034, -1.00), (0.92, 0.026, 0.80), MIRROR)
    g.box((-0.62, -1.050, -0.82), (0.30, 0.09, 0.36), WHITE)
    g.box((-0.62, -1.045, -1.30), (0.24, 0.07, 0.26), DARK)
    g.box((0.935, 0.52, -0.78), (0.06, 0.52, 0.34), WHITE)
    g.box((0.935, -0.42, -1.18), (0.06, 0.66, 0.42), WHITE)
    g.box((0.945, -0.52, -0.68), (0.07, 0.30, 0.22), DARK)
    # the launch ring underneath
    g.ring((0, 0), 0.62, 0.74, -1.80, -1.63, METAL, 64)
    g.ring((0, 0), 0.60, 0.78, -1.82, -1.795, METAL, 64)
    for sx in (-1, 1):                                        # thruster pairs on the lower corners
        for sy in (-1, 1):
            K.thruster(g, (sx * 0.93, sy * 0.86, -1.52), (sx, 0, -0.25))
            K.thruster(g, (sx * 0.80, sy * 1.05, -1.52), (0, sy, -0.25))
    # cable looms, purge pipes, a whip antenna
    for s in (-1, 1):
        g.pipe([(-0.70, s * 1.045, -0.40), (-0.70, s * 1.06, -0.25), (-0.62, s * 0.64, -0.21), (-0.62, s * 0.64, 0.90)], 0.018, AMBER, 8)
        g.pipe([(-0.60, s * 1.045, -0.40), (-0.60, s * 1.06, -0.24), (-0.55, s * 0.65, -0.20), (-0.55, s * 0.65, 0.55), (0.10, s * 0.65, 0.55)], 0.012, DARK, 8)
    g.tube((-0.78, 0.50, 1.47), (-0.78, 0.50, 2.35), 0.009, METAL, 8, r2=0.005)
    g.tube((-0.78, 0.50, 1.47), (-0.78, 0.50, 1.56), 0.03, WHITE, 12)
    # brackets under the instruments
    for x in (-0.35, 0.45):
        g.box((x, 0, 1.56), (0.10, 0.98, 0.13), METAL)
        for s in (-1, 1):
            g.box((x, s * 0.73, 0.98), (0.09, 0.22, 0.05), METAL)
            g.box((x, s * 0.73, 0.32), (0.09, 0.22, 0.05), METAL)
    k.geo(g, "frame", bevel=0.005)
    # the instruments, every one looking along +X at the Sun
    K.tube_scope(k, "scope_a", (-0.60, -0.27, 1.83), 0.205, 1.85, WHITE)
    K.tube_scope(k, "scope_b", (-0.55, -0.84, 1.13), 0.135, 1.62, SILVER)
    K.tube_scope(k, "scope_c", (-0.45, -0.86, 0.45), 0.165, 1.40, WHITE)
    K.tube_scope(k, "scope_d", (-0.55, 0.84, 1.13), 0.150, 1.70, GOLD)
    K.tube_scope(k, "scope_e", (-0.45, 0.86, 0.45), 0.120, 1.55, WHITE, door=False)
    K.tube_scope(k, "scope_f", (0.60, 0.22, 1.05), 0.125, 0.55, METAL, door=False)
    K.tube_scope(k, "scope_g", (0.60, -0.24, 0.62), 0.095, 0.48, WHITE, door=False)
    g = P.Geo()
    g.box((0.78, 0.22, 0.42), (0.22, 0.42, 0.34), WHITE)
    g.box((0.90, 0.22, 0.42), (0.03, 0.30, 0.10), HOLE)
    g.box((0.77, -0.26, 1.12), (0.18, 0.34, 0.26), DARK)
    k.geo(g, "boxes", bevel=0.008)
    # the coronagraph: the longest tube, with a small disk held in front of its mouth
    cor = _coronagraph(k, "coronagraph", (-0.60, 0.26, 1.83), 0.185, 1.95, 0.62)
    # the wings
    wl = K.wing(k, "wing_left", None, (0.0, 1.02, -0.98), (0, HALF, 0), 3, 1.55, 1.30, yoke=0.75)
    wr = K.wing(k, "wing_right", None, (0.0, -1.02, -0.98), (0, -HALF, math.pi), 3, 1.55, 1.30, yoke=0.75)
    # the dish, on an arm behind, looking back at the Earth (away from the Sun)
    g = P.Geo()
    g.pipe([(-0.85, 0, -1.50), (-1.25, 0, -1.78), (-1.45, 0, -1.62)], 0.045, WHITE, 14)
    g.box((-1.45, 0, -1.62), (0.18, 0.22, 0.20), METAL)
    k.geo(g, "arm", bevel=0.006)
    d = K.dish(k, "dish", (-1.70, 0, -1.55), (-1, 0, 0.12), 0.58)
    return _pack(k, wings=[wl, wr], dish=d, coronagraph=cor)


def _coronagraph(k, name, loc, r, length, gap, mat=WHITE, parent=None):
    """A tube along +X with a disk held `gap` in front of its mouth by three thin struts. Returns its pivot; the disk is
    at local x = length + gap."""
    e = K.tube_scope(k, name, loc, r, length, mat, parent, door=False)
    g = P.Geo()
    dr = r * 0.80
    for t in (HALF, HALF + 2 * math.pi / 3, HALF - 2 * math.pi / 3):
        c, s = math.cos(t), math.sin(t)
        g.beam((length - 0.10, r * 1.05 * c, r * 1.05 * s), (length + gap, dr * 0.92 * c, dr * 0.92 * s), r * 0.065, METAL)
        g.box((length - 0.10, r * 1.05 * c, r * 1.05 * s), (0.10, r * 0.16, r * 0.16), METAL)
    g.tube((length + gap - 0.008, 0, 0), (length + gap + 0.008, 0, 0), dr, DARK, 72)
    g.tube((length + gap - 0.05, 0, 0), (length + gap - 0.008, 0, 0), dr * 0.45, DARK, 40)
    k.geo(g, name + "_disk", e, bevel=0.0015)
    return e


# ----------------------------------------------------------------------------- the lookout craft


def lookout(kind=0, col=None, name=None, weathered=0.12):
    name = name or f"lookout_{kind}"
    col = _col(col, name)
    M = K.mats(weathered, name, cell=0.055)
    k = K.Kit(col, name, M)
    r = k.rnd
    parts = {}
    if kind == 0:                                             # a drum that spins about Z, booms and wires all round
        rad, h = 1.15, 1.45
        spin = k.pivot("spin")
        M["cells_drum"] = K.mat_cells(f"{name}_cells_drum", cw=2 * math.pi * rad / 108, ch=0.066, gap=0.004, weathered=weathered, cylinder=rad)
        M["aging"].append(M["cells_drum"])
        body = P.Geo()
        n = 108
        for z0, z1 in ((-h / 2 + 0.03, -0.09), (0.09, h / 2 - 0.03)):
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                body.quad((rad * math.cos(a), rad * math.sin(a), z0), (rad * math.cos(b), rad * math.sin(b), z0),
                          (rad * math.cos(b), rad * math.sin(b), z1), (rad * math.cos(a), rad * math.sin(a), z1))
        o = body.finish(f"{name}_drum_cells", col, [M["cells_drum"]], recalc=False)
        k.own(o, spin)
        g = P.Geo()
        g.tube((0, 0, -h / 2), (0, 0, h / 2), rad - 0.012, DARK, 108)
        for z in (-h / 2, h / 2):
            g.ring((0, 0), rad - 0.05, rad + 0.018, z - 0.03, z + 0.03, METAL, 108)
        g.ring((0, 0), rad - 0.02, rad + 0.010, -0.09, 0.09, GOLD, 108)
        for i in range(12):                                   # instruments let into the belt
            t = 2 * math.pi * (i + 0.5) / 12
            c, s = math.cos(t), math.sin(t)
            g.beam((rad * c, rad * s, 0), ((rad + 0.055) * c, (rad + 0.055) * s, 0), 0.13 if i % 3 else 0.22, WHITE if i % 2 else DARK, h=0.12)
        for s in (-1, 1):                                     # two rigid booms with sensor cans, two long thin ones
            K.truss(g, (s * rad, 0, 0), (s * (rad + 3.1), 0, 0), 0.13, 0.20, 0.0075, METAL, sides=3, n=5)
            g.tube((s * (rad + 3.1), 0, -0.10), (s * (rad + 3.1), 0, 0.10), 0.085, WHITE, 20)
            g.tube((s * (rad + 2.0), 0, -0.075), (s * (rad + 2.0), 0, 0.075), 0.065, GOLD, 20)
            g.tube((0, s * rad, 0), (0, s * (rad + 4.6), 0), 0.010, METAL, 6)
            g.ball((0, s * (rad + 4.6), 0), 0.055, DARK, 14)
        # the antenna mast on top
        g.tube((0, 0, h / 2), (0, 0, h / 2 + 0.34), 0.20, WHITE, 40)
        g.tube((0, 0, h / 2 + 0.34), (0, 0, h / 2 + 0.95), 0.085, WHITE, 28)
        g.tube((0, 0, h / 2 + 0.95), (0, 0, h / 2 + 1.0), 0.11, METAL, 28)
        for i in range(6):
            t = 2 * math.pi * i / 6 + 0.3
            g.box((0.70 * math.cos(t), 0.70 * math.sin(t), h / 2 + 0.10), (0.24, 0.20, 0.14 + 0.05 * (i % 3)), (WHITE, DARK, GOLD)[i % 3], yaw=t)
        for s in (-1, 1):
            K.thruster(g, (0, s * 0.95, h / 2 + 0.05), (0, 0, 1), 0.04, 0.12)
        k.geo(g, "drum", spin, bevel=0.003)
        g = P.Geo()
        K.foil_prism(g, K.ngon(24, rad - 0.10), h / 2 + 0.0, h / 2 + 0.035, GOLD, r, cap=GOLD)
        K.foil_prism(g, K.ngon(24, rad - 0.10), -h / 2 - 0.05, -h / 2, GOLD, r, cap=GOLD)
        k.geo(g, "decks", spin, smooth=False, recalc=False)
        parts["spin"] = spin
        led, lm = K.readout(k, "readout", (-0.205, 0, h / 2 + 0.20), (-1, 0, 0), 0.24)
        parts["back"] = Vector((-rad, 0, 0))
    elif kind == 1:                                           # a box with one long lattice boom
        g = P.Geo()
        K.foil_box(g, (0, 0, 0), (1.15, 1.30, 1.75), SILVER, r, cell=0.075, amp=0.011, puff=0.02, skip="X")
        K.foil_box(g, (-0.30, 0, 1.08), (0.50, 0.80, 0.36), GOLD, r, cell=0.07)
        k.geo(g, "foil", smooth=False, recalc=False)
        g = P.Geo()
        g.box((0.60, 0, 0), (0.05, 1.52, 1.98), WHITE)
        for sy in (-1, 1):
            for sx in (-1, 1):
                g.box((sx * 0.578, sy * 0.655, 0), (0.04, 0.04, 1.80), METAL)
            for z in (-0.88, 0.88):
                g.box((0, sy * 0.655, z), (1.17, 0.04, 0.04), METAL)
        for z in (-0.88, 0.88):
            g.box((-0.578, 0, z), (0.04, 1.32, 0.04), METAL)
        g.box((-0.05, -0.672, 0.30), (0.62, 0.03, 0.66), MIRROR)
        g.box((-0.05, 0.672, 0.30), (0.62, 0.03, 0.66), MIRROR)
        g.box((-0.62, 0.28, 0.42), (0.10, 0.42, 0.34), WHITE)
        g.box((-0.61, -0.30, -0.40), (0.08, 0.36, 0.52), DARK)
        g.box((0.05, -0.70, -0.48), (0.34, 0.12, 0.28), WHITE)
        # the boom, up and away from the Sun, with two field sensors
        tip = Vector((-4.6, 0, 3.2))
        base = Vector((-0.45, 0, 1.20))
        K.truss(g, base, tip, 0.17, 0.25, 0.009, METAL, sides=3, n=6)
        d = (tip - base).normalized()
        for f, m in ((0.62, GOLD), (1.0, WHITE)):
            p = base.lerp(tip, f)
            g.tube(p - Vector((0, 0.10, 0)), p + Vector((0, 0.10, 0)), 0.095, m, 24)
            g.tube(p - d * 0.16, p - d * 0.08, 0.05, METAL, 16)
        for sy in (-1, 1):
            K.thruster(g, (-0.58, sy * 0.52, -0.80), (-1, sy * 0.3, -0.2), 0.04, 0.11)
            g.tube((0.2, sy * 0.45, -0.88), (0.2, sy * 0.45, -1.75), 0.008, METAL, 6)
        k.geo(g, "frame", bevel=0.004)
        c = P.Geo()
        c.quad((-0.94, -0.71, 0.031), (0.94, -0.71, 0.031), (0.94, 0.71, 0.031), (-0.94, 0.71, 0.031), CELLS)
        k.geo(c, "cells", smooth=False, recalc=False, loc=(0.60, 0, 0), rot=(0, HALF, 0))
        K.tube_scope(k, "cup_a", (0.40, -0.32, 1.12), 0.13, 0.42, METAL, door=False)
        K.tube_scope(k, "cup_b", (0.40, 0.30, 1.10), 0.10, 0.36, WHITE, door=False)
        K.dish(k, "dish", (-0.80, 0, -0.12), (-1, 0, 0), 0.42)
        led, lm = K.readout(k, "readout", (-0.672, 0.28, 0.42), (-1, 0, 0), 0.32)
    else:                                                     # a small six-sided body with two wings
        g = P.Geo()
        out = K.ngon(6, 0.62, math.pi / 6)
        K.foil_prism(g, out, -0.50, 0.50, BLACK, r, cap=WHITE, cell=0.06, amp=0.009, puff=0.016)
        k.geo(g, "foil", smooth=False, recalc=False, rot=(0, HALF, 0))
        g = P.Geo()
        for x in (-0.52, 0.52):
            g.ring((0, 0), 0.10, 0.60, x - 0.012, x + 0.012, WHITE, 6, a0=0)
        for t in range(6):
            a = math.pi / 6 + math.pi / 3 * t
            g.beam((0.625 * math.cos(a), 0.625 * math.sin(a), -0.52), (0.625 * math.cos(a), 0.625 * math.sin(a), 0.52), 0.035, METAL)
        g.box((0.0, 0.0, 0.62), (0.52, 0.52, 0.20), GOLD)
        g.tube((0, 0, 0.70), (0, 0, 0.84), 0.18, METAL, 32)
        g.tube((0, 0, 0.84), (0, 0, 0.845), 0.15, HOLE, 32)
        g.box((0.2, -0.28, 0.60), (0.18, 0.20, 0.16), DARK)
        g.tube((0, 0, -0.52), (0, 0, -0.62), 0.24, METAL, 40)
        k.geo(g, "frame", bevel=0.004, rot=(0, HALF, 0))
        g = P.Geo()
        g.tube((0, 0, 0.55), (0, 0, 1.75), 0.016, METAL, 10)
        g.tube((0, 0, 1.75), (0, 0, 1.93), 0.055, WHITE, 20)
        g.tube((-0.25, 0, -0.55), (-0.25, 0, -0.80), 0.05, WHITE, 16)
        for s in (-1, 1):
            K.thruster(g, (-0.54, s * 0.30, -0.36), (-1, 0, 0), 0.035, 0.10)
        k.geo(g, "mast", bevel=0.003)
        parts["wings"] = [K.wing(k, "wing_left", None, (0.18, 0.56, 0), (0, HALF, 0), 2, 0.92, 0.95, yoke=0.38),
                          K.wing(k, "wing_right", None, (0.18, -0.56, 0), (0, -HALF, math.pi), 2, 0.92, 0.95, yoke=0.38)]
        parts["dish"] = K.dish(k, "dish", (-0.66, 0, 0.02), (-1, 0, 0), 0.30)
        led, lm = K.readout(k, "readout", (-0.535, 0, 0.42), (-1, 0, 0), 0.22)
    return _pack(k, {"wake": [lm]}, readout=led, **parts)


def new_lookout(col=None, name="new_lookout"):
    """The newer craft: an eight-sided drum behind a sunward cell deck with three flat wing panels, crisp white."""
    col = _col(col, name)
    M = K.mats(0.0, name, cell=0.062, foil=(0.88, 0.60, 0.26), pitch=0.80)
    k = K.Kit(col, name, M)
    r = k.rnd
    g = P.Geo()
    out = K.ngon(8, 1.12, math.pi / 8)
    K.foil_prism(g, out, -0.62, 0.38, BLACK, r, cap=GOLD, cell=0.075, amp=0.008, puff=0.014)
    k.geo(g, "foil", smooth=False, recalc=False, rot=(0, HALF, 0))
    # panels, edge members and decks in the drum's own axes: local Z runs toward the Sun
    e = k.pivot("drum", rot=(0, HALF, 0))
    g = P.Geo()
    ap = 1.12 * math.cos(math.pi / 8)
    for i in range(8):
        a = math.pi / 4 * i
        ca, sa = math.cos(a), math.sin(a)
        if i % 2 == 0:
            g.beam((ap * ca, ap * sa, -0.52), (ap * ca, ap * sa, 0.28), 0.66, WHITE if i % 4 else MIRROR, h=0.05)
        else:
            g.box(((ap + 0.05) * ca, (ap + 0.05) * sa, -0.10), (0.12, 0.40, 0.34), WHITE, yaw=a)
        b = a + math.pi / 8
        g.beam((1.13 * math.cos(b), 1.13 * math.sin(b), -0.64), (1.13 * math.cos(b), 1.13 * math.sin(b), 0.40), 0.05, METAL)
    k.geo(g, "panels", e, bevel=0.005)
    g = P.Geo()
    deck = K.ngon(8, 1.34, math.pi / 8)
    for z0, z1, m in ((0.42, 0.47, WHITE),):
        g.add([(*p, z0) for p in deck] + [(*p, z1) for p in deck],
              [tuple(range(7, -1, -1)), tuple(range(8, 16))] + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)], m)
    # three fixed wing panels on the deck
    c = P.Geo()
    c.add([(p[0] * 0.95, p[1] * 0.95, 0.4725) for p in deck], [tuple(range(8))], CELLS)
    for i in (0, 1, 3):                                       # local -X is up, where the instruments stand
        a = math.pi / 2 * i
        ca, sa = math.cos(a), math.sin(a)
        x0 = 1.34 * math.cos(math.pi / 8) + 0.06
        g.box(((x0 + 0.60) * ca, (x0 + 0.60) * sa, 0.445), (1.20, 1.00, 0.035), WHITE, yaw=a)
        for s in (-0.3, 0.3):
            g.box((x0 * ca - s * sa, x0 * sa + s * ca, 0.445), (0.16, 0.08, 0.06), METAL, yaw=a)
        q = [((x0 + u) * ca - v * sa, (x0 + u) * sa + v * ca, 0.4645) for u, v in ((0.04, -0.46), (1.16, -0.46), (1.16, 0.46), (0.04, 0.46))]
        c.quad(*q, CELLS)
    g.ring((0, 0), 0.40, 0.47, -0.78, -0.62, METAL, 64)
    g.tube((0, 0, -0.62), (0, 0, -0.70), 0.40, DARK, 48)
    for i in range(4):
        a = math.pi / 2 * i + math.pi / 4
        K.thruster(g, (0.86 * math.cos(a), 0.86 * math.sin(a), -0.68), (0, 0, -1), 0.04, 0.12)
    k.geo(g, "deck", e, bevel=0.004)
    k.geo(c, "cells", e, smooth=False, recalc=False)
    # instruments looking past the deck at the Sun, the boom, the dish behind
    K.tube_scope(k, "cup_a", (0.10, -0.62, 1.32), 0.15, 0.72, WHITE, door=False)
    K.tube_scope(k, "cup_b", (0.16, -0.18, 1.30), 0.11, 0.60, METAL, door=False)
    cor = _coronagraph(k, "coronagraph", (-0.45, 0.38, 1.36), 0.155, 1.15, 0.42)
    g = P.Geo()
    g.box((0.10, -0.12, 1.13), (0.90, 1.50, 0.06), WHITE)
    g.box((-0.10, -0.12, 1.06), (0.30, 1.10, 0.10), METAL)
    g.pipe([(-0.60, -0.70, -0.70), (-1.05, -1.10, -1.15)], 0.03, METAL, 10)
    a, b = Vector((-0.55, 0.80, -0.60)), Vector((-3.2, 2.9, -1.9))
    K.truss(g, a, b, 0.15, 0.22, 0.008, METAL, sides=3, n=6)
    for f in (0.66, 1.0):
        p = a.lerp(b, f)
        g.tube(p - Vector((0, 0, 0.10)), p + Vector((0, 0, 0.10)), 0.085, WHITE, 24)
    k.geo(g, "arms", bevel=0.004)
    d = K.dish(k, "dish", (-0.98, 0, 0), (-1, 0, 0), 0.50)
    led, lm = K.readout(k, "readout", (-0.655, 0.0, 0.74), (-1, 0, 0), 0.32)
    return _pack(k, {"wake": [lm]}, readout=led, dish=d, coronagraph=cor)


def weather_sat(col=None, name="weather_sat"):
    """A large weather satellite: gold body, one long wing, Earth-facing instruments below (-Z), and on top a
    coronagraph aimed at the Sun (+X)."""
    col = _col(col, name)
    M = K.mats(0.0, name, cell=0.085, pitch=0.75)
    k = K.Kit(col, name, M)
    r = k.rnd
    g = P.Geo()
    K.foil_box(g, (0, 0, 0), (2.2, 2.2, 3.1), GOLD, r, cell=0.085, amp=0.014, puff=0.026, skip="z")
    K.foil_box(g, (0, 0, -1.72), (2.0, 2.0, 0.34), BLACK, r, cell=0.085, amp=0.012, puff=0.02)
    k.geo(g, "foil", smooth=False, recalc=False)
    g = P.Geo()
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((sx * 1.115, sy * 1.115, 0), (0.06, 0.06, 3.16), METAL)
        for z in (-1.55, 1.55):
            g.box((sx * 1.115, 0, z), (0.06, 2.24, 0.06), METAL)
            g.box((0, sx * 1.115, z), (2.24, 0.06, 0.06), METAL)
    for s in (-1, 1):                                         # radiators on the two sides
        g.box((0, s * 1.145, 0.50), (1.50, 0.04, 1.45), MIRROR)
        g.box((-0.35, s * 1.16, -0.85), (0.70, 0.07, 0.62), WHITE)
        g.box((0.55, s * 1.17, -0.95), (0.42, 0.10, 0.36), DARK)
        K.thruster(g, (-1.12, s * 0.9, 1.30), (-1, s * 0.3, 0.2), 0.05, 0.14)
        K.thruster(g, (1.12, s * 0.9, -1.30), (1, s * 0.3, -0.2), 0.05, 0.14)
    g.box((1.14, 0.35, 0.65), (0.06, 1.10, 1.05), WHITE)
    g.box((1.15, -0.72, -0.70), (0.08, 0.42, 0.62), DARK)
    # the Earth deck: two big telescopes looking down, a horn cluster
    for x, y, rr, h in ((0.45, -0.45, 0.40, 1.05), (-0.45, 0.42, 0.34, 0.85)):
        g.tube((x, y, -1.88), (x, y, -1.88 - h), rr, WHITE, 48, caps=False)
        g.tube((x, y, -1.88), (x, y, -1.88 - h * 0.55), rr * 0.93, HOLE, 48)
        g.ring((x, y), rr * 0.93, rr * 1.04, -1.90 - h, -1.86 - h, METAL, 48)
    for x, y in ((-0.6, -0.6), (0.62, 0.62), (0.2, 0.75)):
        g.tube((x, y, -1.88), (x, y, -2.05), 0.06, METAL, 20)
        g.tube((x, y, -2.05), (x, y, -2.42), 0.07, METAL, 28, r2=0.16, caps=False)
    # the Sun platform on top
    g.box((0.05, 0, 1.66), (1.70, 1.30, 0.07), WHITE)
    for x in (-0.55, 0.55):
        for y in (-0.42, 0.42):
            g.beam((x, y * 0.8, 1.60), (x, y, 1.98), 0.05, METAL)
        g.box((x, 0, 2.00), (0.12, 1.02, 0.10), METAL)
    g.tube((-0.9, -0.85, 1.58), (-0.9, -0.85, 2.75), 0.014, METAL, 8)
    g.ball((-0.9, -0.85, 2.75), 0.05, WHITE, 14)
    k.geo(g, "frame", bevel=0.006)
    cor = _coronagraph(k, "coronagraph", (-1.05, 0.05, 2.42), 0.34, 2.15, 0.85)
    K.tube_scope(k, "sun_scope", (-0.60, -0.50, 2.24), 0.14, 1.45, GOLD)
    K.tube_scope(k, "sun_sensor", (-0.30, 0.52, 2.16), 0.10, 1.00, METAL, door=False)
    w = K.wing(k, "wing", None, (0, -1.15, 0.10), (0, -HALF, math.pi), 4, 2.5, 1.95, yoke=1.3, thick=0.036)
    d1 = K.dish(k, "dish", (0.10, 1.62, -1.30), (0.05, 0.40, -1), 0.72)
    g = P.Geo()
    g.pipe([(0.1, 1.12, -1.0), (0.1, 1.50, -1.02), (0.1, 1.60, -1.16)], 0.045, WHITE, 12)
    k.geo(g, "arm")
    return _pack(k, wings=[w], dish=d1, coronagraph=cor)


def satellite(col=None, name="satellite", weathered=0.0):
    """A generic satellite, flying toward +X (its thrust face at the back), wings along Y with their cells up (+Z)."""
    col = _col(col, name)
    M = K.mats(weathered, name, cell=0.075)
    k = K.Kit(col, name, M)
    r = k.rnd
    g = P.Geo()
    K.foil_box(g, (0, 0, 0), (2.3, 1.45, 1.35), GOLD, r, cell=0.075, amp=0.012, puff=0.022)
    K.foil_box(g, (0.30, 0, 0.83), (1.10, 1.00, 0.30), BLACK, r, cell=0.075)
    k.geo(g, "foil", smooth=False, recalc=False)
    g = P.Geo()
    for sy in (-1, 1):
        for sz in (-1, 1):
            g.box((0, sy * 0.735, sz * 0.685), (2.36, 0.045, 0.045), METAL)
            g.box((sy * 1.165, 0, sz * 0.685), (0.045, 1.49, 0.045), METAL)
            g.box((sy * 1.165, sz * 0.735, 0), (0.045, 0.045, 1.38), METAL)
        g.box((0.42, sy * 0.752, 0.0), (0.98, 0.03, 0.86), MIRROR)
        g.box((-0.72, sy * 0.765, 0.16), (0.36, 0.06, 0.40), WHITE)
        g.box((-0.70, sy * 0.765, -0.36), (0.30, 0.07, 0.26), DARK)
        K.thruster(g, (-1.17, sy * 0.52, 0.48), (-1, sy * 0.2, 0.2), 0.045, 0.13)
        K.thruster(g, (-1.17, sy * 0.52, -0.48), (-1, sy * 0.2, -0.2), 0.045, 0.13)
    g.box((1.19, 0, 0.05), (0.05, 0.95, 0.72), WHITE)
    g.box((1.23, 0.18, 0.18), (0.06, 0.30, 0.24), DARK)
    g.tube((-1.15, 0, 0), (-1.32, 0, 0), 0.16, METAL, 36)
    g.tube((-1.32, 0, 0), (-1.62, 0, 0), 0.09, DARK, 40, r2=0.24, caps=False)
    g.box((0.30, 0.0, 1.01), (0.80, 0.70, 0.06), WHITE)
    g.tube((0.62, -0.36, 0.98), (0.62, -0.36, 1.30), 0.10, WHITE, 28)
    g.tube((0.62, -0.36, 1.30), (0.62, -0.36, 1.302), 0.08, LENS, 28)
    g.tube((-0.55, 0.40, 0.68), (-0.55, 0.40, 1.65), 0.011, METAL, 8)
    # Earth face: horns and a phased-array plate
    g.box((-0.25, 0, -0.72), (1.10, 1.00, 0.06), WHITE)
    for i in range(4):
        for j in range(4):
            g.tube((-0.62 + i * 0.25, -0.36 + j * 0.24, -0.75), (-0.62 + i * 0.25, -0.36 + j * 0.24, -0.79), 0.09, METAL, 20)
    k.geo(g, "frame", bevel=0.005)
    d = K.dish(k, "dish", (0.95, 0, -1.02), (0.45, 0, -1), 0.55)
    g = P.Geo()
    g.pipe([(0.80, 0, -0.68), (0.86, 0, -0.90)], 0.04, METAL, 12)
    k.geo(g, "arm")
    wl = K.wing(k, "wing_left", None, (0, 0.75, 0.1), (0, 0, 0), 3, 1.75, 1.70, yoke=0.85)
    wr = K.wing(k, "wing_right", None, (0, -0.75, 0.1), (0, 0, math.pi), 3, 1.75, 1.70, yoke=0.85)
    return _pack(k, wings=[wl, wr], dish=d)


# ----------------------------------------------------------------------------- the station


def _module_mat(name, base=(0.66, 0.66, 0.65), rows=10, bay=1.25):
    """Pressurized module skin: quilted white debris shield in rectangular panels; Value "shelter" lets it glow softly."""
    mat, nd, bsdf = e2f.material(name)
    sh = K.value(nd, "shelter", 0.0)
    co = e2f.object_coords(nd)
    s = K.sep(nd, co)
    ang = nd.math("MULTIPLY", nd.math("ADD", nd.math("DIVIDE", nd.math("ARCTAN2", s["Y"], s["Z"]), 2 * math.pi), 0.5), rows)
    col = nd.math("DIVIDE", s["X"], bay)
    row = nd.math("FLOOR", ang)
    stag = nd.math("ADD", col, nd.math("MULTIPLY", nd.math("MODULO", row, 2.0), 0.5))

    def edge(c, w):
        fr = nd.math("FRACT", c)
        return nd.math("LESS_THAN", nd.math("MINIMUM", fr, nd.math("SUBTRACT", 1.0, fr)), w)

    seam = nd.math("MAXIMUM", edge(ang, 0.018), edge(stag, 0.020))
    quilt = nd.math("MAXIMUM", edge(nd.math("MULTIPLY", ang, 4.0), 0.05), edge(nd.math("MULTIPLY", stag, 4.0), 0.05))
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    nd.l.new(K.comb(nd, nd.math("FLOOR", stag), row), wn.inputs["Vector"])
    n = nd.noise(0.9, 7.0, 0.62, co)
    c = nd.mix(wn.outputs["Value"], e2f.rgba(*base), e2f.rgba(*(v * 0.78 for v in base)))
    c = nd.mix(nd.math("GREATER_THAN", wn.outputs["Value"], 0.90), c, e2f.rgba(0.30, 0.29, 0.27))
    c = nd.mix(nd.math("MULTIPLY", n, 0.30), c, e2f.rgba(0.40, 0.37, 0.32))
    c = nd.mix(nd.math("MULTIPLY", quilt, 0.16), c, e2f.gray(0.22))
    c = nd.mix(nd.math("MULTIPLY", sh, 0.62, clamp=True), c, e2f.rgba(0.40, 0.23, 0.075))
    nd.set(bsdf, "Base Color", nd.mix(seam, c, e2f.gray(0.06)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.45, nd.math("MULTIPLY", n, 0.2)))
    h = nd.math("SUBTRACT", nd.math("MULTIPLY", n, 0.5), nd.math("ADD", nd.math("MULTIPLY", seam, 1.0), nd.math("MULTIPLY", quilt, 0.35)))
    nd.set(bsdf, "Normal", nd.bump(h, strength=0.45, distance=0.03))
    nd.set(bsdf, "Emission Color", nd.mix(seam, e2f.rgba(1.0, 0.62, 0.22), e2f.rgba(1.0, 0.45, 0.10)))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", sh, 0.20))
    return mat


def _module(k, name, x0, x1, r, skin, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), cone=0.9, rails=4, boxes=8):
    """A pressurized module along local X from x0 to x1: skin, end cones, ring frames, docking rings, handrails."""
    e = k.pivot(name, loc, rot, parent)
    mats = k.M["list"] + [skin]
    S = len(mats) - 1
    L = x1 - x0
    rp = 0.95
    prof = [(x0, 0), (x0, rp), (x0 + cone * 0.35, rp), (x0 + cone, r), (x1 - cone, r), (x1 - cone * 0.35, rp), (x1, rp), (x1, 0)]
    em = [METAL, METAL, SILVER, S, SILVER, METAL, METAL, METAL]
    o = e2f.lathe(f"{k.name}_{name}_skin", prof, 72, k.col, mats, edge_mats=em, bevel=0.03)
    k.own(o, e)
    g = P.Geo()
    for x in (x0 + cone, x1 - cone):
        g.tube((x - 0.09, 0, 0), (x + 0.09, 0, 0), r + 0.055, METAL, 72)
    for i in range(1, max(1, int((L - 2 * cone) / 3.6)) + 1):
        x = x0 + cone + (L - 2 * cone) * i / (int((L - 2 * cone) / 3.6) + 1)
        g.tube((x - 0.045, 0, 0), (x + 0.045, 0, 0), r + 0.035, WHITE, 72)
    for x, s in ((x0, 1), (x1, -1)):
        g.tube((x + s * 0.02, 0, 0), (x + s * 0.24, 0, 0), rp + 0.12, METAL, 48)
        for q in range(16):
            t = 2 * math.pi * q / 16
            g.box((x + s * 0.13, (rp + 0.13) * math.sin(t), (rp + 0.13) * math.cos(t)), (0.16, 0.10, 0.10), DARK)
    rnd = k.rnd
    a, b = x0 + cone + 0.3, x1 - cone - 0.3
    for q in range(rails):                                    # handrails: long thin bars on short feet
        t = 2 * math.pi * (q + 0.35) / rails
        c, s = math.sin(t), math.cos(t)
        x = a
        while x < b - 1.2:
            l = rnd.uniform(1.0, 1.9)
            x2 = min(b, x + l)
            g.tube((x, (r + 0.17) * c, (r + 0.17) * s), (x2, (r + 0.17) * c, (r + 0.17) * s), 0.026, AMBER, 6)
            for xx in (x + 0.05, x2 - 0.05):
                g.tube((xx, r * c, r * s), (xx, (r + 0.17) * c, (r + 0.17) * s), 0.022, METAL, 6)
            x = x2 + rnd.uniform(0.3, 1.3)
    for _ in range(boxes):                                    # small equipment on the skin
        t, x = rnd.uniform(0, 2 * math.pi), rnd.uniform(a, b)
        c, s = math.sin(t), math.cos(t)
        w = rnd.uniform(0.25, 0.75)
        g.beam((x, (r - 0.02) * c, (r - 0.02) * s), (x, (r + rnd.uniform(0.08, 0.32)) * c, (r + rnd.uniform(0.10, 0.32)) * s), w, rnd.choice((WHITE, DARK, GOLD, SILVER, WHITE)), h=w * rnd.uniform(0.6, 1.5))
    for q in range(2):                                        # cable trays
        t = rnd.uniform(0, 2 * math.pi)
        c, s = math.sin(t), math.cos(t)
        g.beam((x0 + cone, (r + 0.04) * c, (r + 0.04) * s), (x1 - cone, (r + 0.04) * c, (r + 0.04) * s), 0.16, SILVER, h=0.08)
    k.geo(g, name + "_kit", e, bevel=0.012)
    return e, o


def _array(k, name, loc, rot, L=27.0, w=3.9, parent=None):
    """One station wing: two pleated cell blankets either side of a lattice mast, along local +Y, cells facing +Z."""
    e = k.pivot(name, loc, rot, parent)
    g, f = P.Geo(), P.Geo()
    y0 = 2.2
    g.tube((0, 0, 0), (0, y0, 0), 0.24, WHITE, 20)
    K.truss(g, (0, y0 - 0.6, -0.22), (0, y0 + L + 0.5, -0.22), 0.50, 0.75, 0.030, METAL, sides=3, n=5)
    folds = 26
    for s in (-1, 1):
        xa, xb = s * 0.42, s * (0.42 + w)
        xm = (xa + xb) / 2
        for y in (y0, y0 + L):
            g.box((xm, y, 0), (w + 0.16, 0.34, 0.24), WHITE if y == y0 else METAL)
        for i in range(folds):
            ya, yb = y0 + 0.2 + (L - 0.4) * i / folds, y0 + 0.2 + (L - 0.4) * (i + 1) / folds
            za, zb = (0.045, -0.045) if i % 2 else (-0.045, 0.045)
            p = [(min(xa, xb), ya + 0.02, za), (max(xa, xb), ya + 0.02, za), (max(xa, xb), yb - 0.02, zb), (min(xa, xb), yb - 0.02, zb)]
            f.quad(*p, CELLS)
            f.quad(*[(x, y, z - 0.02) for x, y, z in reversed(p)], AMBER)
            g.tube((min(xa, xb), ya, za - 0.01), (max(xa, xb), ya, za - 0.01), 0.022, METAL, 5)
        for x in (xa, xb):                                    # tension wires at the edges
            g.tube((x, y0, 0.0), (x, y0 + L, 0.0), 0.016, METAL, 5)
    g.box((0, y0 + L, -0.1), (1.0, 0.40, 0.42), METAL)
    k.geo(g, name + "_frame", e)
    k.geo(f, name + "_blanket", e, smooth=False, recalc=False)
    return e


def _radiator(k, name, loc, rot, n=6, w=3.2, pl=2.3, parent=None):
    """A folded-out radiator: n white panels in a shallow zigzag along local +Y."""
    e = k.pivot(name, loc, rot, parent)
    g = P.Geo()
    y = 1.2
    g.tube((0, 0, 0), (0, y, 0), 0.20, METAL, 16)
    tilt = 0.24
    for i in range(n):
        s = 1 if i % 2 else -1
        dy, dz = pl * math.cos(tilt), pl * math.sin(tilt)
        a = Vector((0, y, -s * dz / 2))
        b = Vector((0, y + dy, s * dz / 2))
        for q in (-1, 0, 1):
            off = Vector((q * w / 3, 0, 0))
            g.beam(a + off, b + off, w / 3 - 0.06, WHITE, h=0.07)
        for q in range(-4, 5):                                # the coolant pipes in relief
            off = Vector((q * w / 9, 0, 0.045))
            g.beam(a + off, b + off, 0.035, METAL, h=0.02)
        g.tube(a + Vector((-w / 2, 0, 0)), a + Vector((w / 2, 0, 0)), 0.07, METAL, 10)
        y += dy
    k.geo(g, name + "_panels", e, bevel=0.01)
    return e


def station(col=None, name="station"):
    col = _col(col, name)
    M = K.mats(0.10, name, cell=0.42, pitch=2.2, size=3.0)
    M["cells"].name = f"{name}_cells"
    k = K.Kit(col, name, M)
    r = k.rnd
    skin = _module_mat(f"{name}_skin")
    skin2 = _module_mat(f"{name}_skin_gray", (0.50, 0.51, 0.52), rows=14, bay=0.9)
    shelter_mat = _module_mat(f"{name}_skin_shelter", (0.68, 0.67, 0.65), rows=12, bay=1.5)
    # the truss
    tz, tw = 5.2, 3.4
    g = P.Geo()
    K.truss(g, (0, -48, tz), (0, 48, tz), tw, 3.0, 0.085, METAL, sides=4, n=8)
    for i in range(32):                                       # equipment inside and on the truss
        y = -46.5 + i * 3.0 + r.uniform(-0.4, 0.4)
        if r.random() < 0.72:
            s = (r.uniform(0.9, 2.2), r.uniform(1.0, 2.2), r.uniform(0.8, 1.7))
            g.box((r.uniform(-0.5, 0.5), y, tz + r.uniform(-0.5, 0.5)), s, r.choice((WHITE, SILVER, WHITE, DARK, GOLD)))
        if r.random() < 0.45:
            g.box((r.choice((-1, 1)) * (tw / 2 + 0.35), y, tz + r.uniform(-0.8, 0.8)), (0.6, r.uniform(0.7, 1.6), r.uniform(0.6, 1.2)), r.choice((WHITE, GOLD, SILVER)))
        if r.random() < 0.35:
            g.tube((0.3, y - 0.6, tz + tw / 2 + 0.45), (0.3, y + 0.6, tz + tw / 2 + 0.45), 0.42, r.choice((WHITE, SILVER)), 24)
    for x in (-tw / 2 - 0.1, tw / 2 + 0.1):                   # cable trays and a rail along the front
        g.beam((x, -46, tz - tw / 2 - 0.05), (x, 46, tz - tw / 2 - 0.05), 0.22, SILVER, h=0.10)
    g.beam((tw / 2 + 0.25, -30, tz + tw / 2), (tw / 2 + 0.25, 30, tz + tw / 2), 0.16, METAL, h=0.16)
    for y in (-46, -33, 33, 46):                     # the wings' turning joints
        g.tube((-1.9, y, tz), (1.9, y, tz), 1.15, WHITE, 32)
        for s in (-1, 1):
            g.tube((s * 1.9, y, tz), (s * 2.3, y, tz), 0.70, METAL, 28)
    # struts from the truss to the modules
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.tube((sx * 1.5, sy * 3.2, tz - tw / 2), (sx * 2.0, sy * 1.5, 1.6), 0.12, METAL, 10)
            g.tube((sx * 1.5, sy * 0.4, tz - tw / 2), (sx * 2.0, sy * 1.5, 1.6), 0.09, METAL, 10)
    k.geo(g, "truss", bevel=0.02)
    # the modules: a row along X, the shelter in the middle, two on the sides, one hanging below
    mods = {}
    mods["shelter"] = _module(k, "shelter", -4.6, 4.6, 2.35, shelter_mat, rails=6, boxes=6)
    mods["fore_node"] = _module(k, "fore_node", 4.7, 9.9, 2.05, skin2, boxes=5)
    mods["fore"] = _module(k, "fore", 10.0, 20.6, 2.15, skin, boxes=9)
    mods["aft_node"] = _module(k, "aft_node", -9.6, -4.7, 1.95, skin2, boxes=5)
    mods["aft"] = _module(k, "aft", -22.4, -9.7, 2.05, skin, boxes=10)
    mods["tail"] = _module(k, "tail", -30.0, -22.5, 1.55, skin2, boxes=6)
    mods["port"] = _module(k, "port", 2.1, 10.8, 2.1, skin, loc=(7.3, 0, 0), rot=(0, 0, HALF), boxes=8)
    mods["starboard"] = _module(k, "starboard", 2.1, 12.6, 2.1, skin, loc=(7.3, 0, 0), rot=(0, 0, -HALF), boxes=8)
    mods["below"] = _module(k, "below", 2.0, 7.6, 1.6, skin2, loc=(-7.1, 0, 0), rot=(0, HALF, 0), boxes=4)
    # a cargo ship docked at the front: a foil drum with two small fans of cells
    g = P.Geo()
    K.foil_prism(g, K.ngon(20, 1.45), 21.0, 25.4, GOLD, r, cap=WHITE, cell=0.24, amp=0.035, puff=0.03)
    k.geo(g, "cargo_foil", smooth=False, recalc=False, rot=(0, HALF, 0))
    g = P.Geo()
    g.tube((20.6, 0, 0), (21.0, 0, 0), 1.10, METAL, 40)
    g.tube((25.4, 0, 0), (26.2, 0, 0), 1.35, WHITE, 40, r2=0.95)
    g.tube((26.2, 0, 0), (26.9, 0, 0), 0.30, DARK, 32, r2=0.62, caps=False)
    for x in (21.05, 23.2, 25.35):
        g.tube((x - 0.06, 0, 0), (x + 0.06, 0, 0), 1.53, METAL, 48)
    for t in range(6):
        a = math.pi / 3 * t + 0.3
        K.thruster(g, (26.0, 1.2 * math.cos(a), 1.2 * math.sin(a)), (1, 0, 0), 0.10, 0.28)
    k.geo(g, "cargo", bevel=0.01)
    for i, s in enumerate((1, -1)):
        K.wing(k, f"cargo_wing_{i}", None, (24.0, s * 1.4, 0), (0, 0, 0 if s > 0 else math.pi), 3, 1.7, 1.5, yoke=0.6, thick=0.05)
    # antennas, a robot arm on the rail, the airlock drum
    g = P.Geo()
    g.pipe([(1.9, -16, tz + 1.8), (3.6, -16, tz + 5.4), (8.6, -11.5, tz + 6.6), (11.0, -9.4, tz + 3.2)], 0.17, WHITE, 14)
    for p in ((1.9, -16, tz + 1.8), (3.6, -16, tz + 5.4), (8.6, -11.5, tz + 6.6), (11.0, -9.4, tz + 3.2)):
        g.ball(p, 0.34, METAL, 18)
    g.tube((0.6, 6.5, tz + 1.7), (0.6, 6.5, tz + 4.4), 0.09, METAL, 10)
    g.tube((-0.6, -7.5, tz + 1.7), (-0.6, -7.5, tz + 4.9), 0.09, METAL, 10)
    g.tube((-7.1, 2.0, 0), (-7.1, 5.0, 0), 1.15, WHITE, 40)
    g.tube((-7.1, 5.0, 0), (-7.1, 5.25, 0), 0.75, DARK, 32)
    for x, l in ((-27, 3.5), (15, 2.6), (-16, 3.0)):
        g.tube((x, 0, 1.6), (x, 0, 2.0 + l), 0.035, METAL, 6)
    k.geo(g, "arm", bevel=0.01)
    K.dish(k, "dish_a", (0.6, 6.5, tz + 4.8), (0.3, 0.2, 1), 0.95)
    K.dish(k, "dish_b", (-0.6, -7.5, tz + 5.2), (-0.4, 0.3, 1), 0.70)
    # the arrays (each turns about its own local Y) and the radiators
    arrays = []
    for y in (-46, -33, 33, 46):
        for s in (1, -1):
            j = k.pivot(f"joint_{y}_{'f' if s > 0 else 'a'}", (s * 2.3, y, tz), (0, 0, -HALF if s > 0 else HALF))
            arrays.append(_array(k, f"array_{y}_{'f' if s > 0 else 'a'}", (0, 0, 0), (0, 0, 0), parent=j))
    rads = [_radiator(k, f"radiator_{i}", (-1.7, y, tz - 0.4), (0, math.radians(-58), HALF), 6) for i, y in enumerate((-11.5, 11.5))]
    # the soft halo round the shelter (a camera-only shell)
    mat, nd, em = K.emit_over(f"{name}_halo")
    sh = K.value(nd, "shelter", 0.0)
    geo = nd.new("ShaderNodeNewGeometry")
    dot = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nd.l.new(geo.outputs["Normal"], dot.inputs[0])
    nd.l.new(geo.outputs["Incoming"], dot.inputs[1])
    f = nd.math("ABSOLUTE", dot.outputs["Value"])
    nd.set(em, "Color", e2f.rgba(1.0, 0.60, 0.20))
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("POWER", f, 2.5), sh), 0.12))
    prof = [(-5.6, 0)] + [(-5.6 + 11.2 * i / 24, 3.6 * math.sqrt(max(0.0, 1 - abs(2 * i / 24 - 1) ** 3.2))) for i in range(1, 24)] + [(5.6, 0)]
    halo = K.glow_only(e2f.lathe(f"{name}_halo", prof, 48, col, [mat]))
    k.own(halo)
    return _pack(k, {"shelter": [shelter_mat, mat]}, modules={n: v[0] for n, v in mods.items()}, shelter=mods["shelter"][1], halo=halo, arrays=arrays, radiators=rads)


def sun_track(S, beta):
    """Turn all the station's arrays: beta degrees from cells-up (+Z) toward -Y (positive) or +Y."""
    for a in S["arrays"]:
        front = a.name.split("_")[-1].startswith("f")
        a.rotation_euler = (0, math.radians(beta if front else -beta), 0)


# ----------------------------------------------------------------------------- thin air and the sagging orbit


def drag(col=None, name="drag", radius=1.0, half=(5.8, 1.7), length=26.0, count=64, strength=1.0, speed_seed=5):
    """Streaks of thin air flowing past a craft at the origin that flies toward +X. Returns root, mat and Values
    "drag" (0..1 how visible) and "phase" (meters the air has moved: key it steadily, about 14 per second)."""
    col = _col(col, name)
    root = e2f.empty(name, (0, 0, 0), col)
    rnd = random.Random(speed_seed)
    mat, nd, em = K.emit_over(f"{name}_air")
    dv, ph = K.value(nd, "drag", strength), K.value(nd, "phase", 0.0)
    s = K.sep(nd, e2f.object_coords(nd))
    at = nd.new("ShaderNodeAttribute", attribute_name="seed")
    sd = at.outputs["Fac"]
    # dashes that run toward -X, each streak with its own offset
    x = nd.math("ADD", nd.math("ADD", s["X"], ph), nd.math("MULTIPLY", sd, 97.0))
    fr = nd.math("FRACT", nd.math("DIVIDE", x, nd.math("ADD", 7.0, nd.math("MULTIPLY", sd, 7.0))))
    body = nd.math("POWER", nd.math("MULTIPLY", fr, nd.math("SUBTRACT", 1.0, fr)), 2.0)       # 0..1/16
    body = nd.math("MULTIPLY", body, 16.0)
    ends = nd.math("SUBTRACT", 1.0, nd.math("POWER", nd.math("DIVIDE", nd.math("ABSOLUTE", s["X"]), length / 2), 2.0), clamp=True)
    amt = nd.math("MULTIPLY", nd.math("MULTIPLY", body, ends), nd.math("ADD", 0.35, nd.math("MULTIPLY", sd, 0.9)))
    nd.set(em, "Color", e2f.rgba(0.50, 0.76, 1.0))
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", amt, dv), 0.30))
    vs, fs, seeds = [], [], []
    hy, hz = half
    for _ in range(count):
        rr, aa = math.sqrt(rnd.random()), rnd.uniform(0, 2 * math.pi)   # an oval bundle, thinning out at its edge
        y, z = hy * 1.1 * rr ** 1.3 * math.cos(aa), hz * 1.35 * rr ** 1.3 * math.sin(aa)
        sd0, w = rnd.random(), rnd.uniform(0.004, 0.010)
        steps = 40
        pts = []
        for i in range(steps + 1):                            # bend round the body, close up slowly behind it
            t = length * (0.5 - i / steps)
            bx = 1.0 / (1.0 + math.exp((t - 1.6) * 2.2)) * (1.0 / (1.0 + math.exp((-t - 7.0) * 0.6)))
            q = max(0.0, 1.0 - math.hypot(y / 1.15, z / 1.15))
            m = 1.0 + 0.0 * bx
            n = Vector((0, y, z)).normalized() if abs(y) + abs(z) > 1e-3 else Vector((0, 0, 1))
            p = Vector((t, y * m, z * m)) + n * (bx * (0.95 * q + 0.10 / (0.6 + abs(z))))
            pts.append(p)
        b = len(vs)
        for p in pts:
            for c in range(3):
                a = 2 * math.pi * c / 3
                vs.append((p.x, p.y + w * math.cos(a), p.z + w * math.sin(a)))
                seeds.append(sd0)
        for i in range(steps):
            for c in range(3):
                fs.append((b + 3 * i + c, b + 3 * i + (c + 1) % 3, b + 3 * i + 3 + (c + 1) % 3, b + 3 * i + 3 + c))
    me = bpy.data.meshes.new(f"{name}_streaks")
    me.from_pydata(vs, [], fs)
    me.attributes.new("seed", "FLOAT", "POINT").data.foreach_set("value", seeds)
    me.materials.append(mat)
    o = K.glow_only(e2f.link(bpy.data.objects.new(f"{name}_streaks", me), col))
    o.parent = root
    # the faint cushion of air in front of the body
    cm, nc, ec = K.emit_over(f"{name}_cushion")
    dv2 = K.value(nc, "drag", strength)
    sc = K.sep(nc, e2f.object_coords(nc))
    geo = nc.new("ShaderNodeNewGeometry")
    dot = nc.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nc.l.new(geo.outputs["Normal"], dot.inputs[0])
    nc.l.new(geo.outputs["Incoming"], dot.inputs[1])
    edge = nc.math("POWER", nc.math("SUBTRACT", 1.0, nc.math("ABSOLUTE", dot.outputs["Value"])), 1.6)
    fade = nc.math("DIVIDE", nc.math("SUBTRACT", sc["X"], -0.9), 2.7, clamp=True)
    nc.set(ec, "Color", e2f.rgba(0.42, 0.70, 1.0))
    nc.set(ec, "Strength", nc.math("MULTIPLY", nc.math("MULTIPLY", nc.math("MULTIPLY", edge, fade), dv2), 0.10))
    prof = [(1.75 - 2.65 * (i / 20) ** 2, 1.75 * i / 20) for i in range(21)]
    bm_pts = P.Geo()
    n = 64
    for i in range(20):
        (x0, r0), (x1, r1) = prof[i], prof[i + 1]
        for q in range(n):
            a, b = 2 * math.pi * q / n, 2 * math.pi * (q + 1) / n
            bm_pts.quad((x0, r0 * math.sin(a), r0 * math.cos(a)), (x0, r0 * math.sin(b), r0 * math.cos(b)), (x1, r1 * math.sin(b), r1 * math.cos(b)), (x1, r1 * math.sin(a), r1 * math.cos(a)))
    c = K.glow_only(bm_pts.finish(f"{name}_cushion", col, [cm], smooth=True))
    c.parent = root
    return {"root": root, "streaks": o, "cushion": c, "mat": mat, "value_mats": {"drag": [mat, cm], "phase": [mat]}, "objects": [o, c]}


def orbit_line(col=None, name="orbit", radius=140.0, back=-0.012, ahead=1.05, sag=26.0, width=0.014, color=(1.0, 0.70, 0.28), ghost=True):
    """A thin orbit line through the origin, along +X and curving down with the Earth (center at z = -radius). Its shape
    key "sag" (0..1; key_sag) lets the part ahead fall by up to `sag` meters. The ghost is the old orbit, fainter."""
    col = _col(col, name)
    root = e2f.empty(name, (0, 0, 0), col)
    steps, n = 220, 6

    def make(nm, w, col3, strength, dashed):
        mat, nd, em = K.emit_over(nm)
        v = K.value(nd, "line", 1.0)
        at = nd.new("ShaderNodeAttribute", attribute_name="t")
        t = at.outputs["Fac"]
        a = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("SUBTRACT", t, 0.004), 14.0, clamp=True), nd.math("POWER", nd.math("SUBTRACT", 1.0, t), 0.55))
        if dashed:
            a = nd.math("MULTIPLY", a, nd.math("LESS_THAN", nd.math("FRACT", nd.math("MULTIPLY", t, 62.0)), 0.5))
        nd.set(em, "Color", e2f.rgba(*col3))
        nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", a, v), strength))
        vs, down, fs, ts = [], [], [], []
        for i in range(steps + 1):
            u = i / steps
            th = -back + (ahead + back) * u
            f = max(0.0, th / ahead) ** 1.7
            ww = w * (1.0 + 9.0 * max(0.0, th))               # a little thicker far away, so it does not thin out
            for q in range(n):
                b = 2 * math.pi * q / n
                for lst, rr in ((vs, radius), (down, radius - sag * f)):
                    rq = rr + ww * math.cos(b)
                    lst.append((rq * math.sin(th), ww * math.sin(b), rq * math.cos(th) - radius))
                ts.append(u)
        for i in range(steps):
            for q in range(n):
                fs.append((i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q))
        me = bpy.data.meshes.new(nm)
        me.from_pydata(vs, [], fs)
        me.attributes.new("t", "FLOAT", "POINT").data.foreach_set("value", ts)
        me.materials.append(mat)
        o = K.glow_only(e2f.link(bpy.data.objects.new(nm, me), col))
        o.parent = root
        if not dashed:
            o.shape_key_add(name="Basis")
            kb = o.shape_key_add(name="sag")
            for i, p in enumerate(down):
                kb.data[i].co = p
        return o, mat

    line, m1 = make(name, width, color, 1.5, False)
    objs, vm = [line], [m1]
    if ghost:
        gh, m2 = make(name + "_ghost", width * 0.7, (0.55, 0.75, 1.0), 0.50, True)
        objs.append(gh)
        vm.append(m2)
    return {"root": root, "line": line, "ghost": objs[-1] if ghost else None, "objects": objs, "value_mats": {"line": vm}, "sag": line.data.shape_keys.key_blocks["sag"]}


def key_sag(S, pts):
    """Key the orbit line's sag through [(frame, 0..1), ...]."""
    for f, v in pts:
        S["sag"].value = v
        S["sag"].keyframe_insert("value", frame=f)


# ----------------------------------------------------------------------------- the 49 flat satellites


def _flat_mesh(k, name, deployed):
    """One flat-panel satellite as a single mesh, 2.8 (Y) x 1.5 (Z) x 0.16 (X) m; flat faces look along X."""
    r = random.Random(4)
    g = P.Geo()
    w, h, t = 2.8, 1.5, 0.13
    g.box((0, 0, 0), (t * 0.75, w, h), METAL)
    # front (+X): the antenna face, four phased-array tiles and two dishes' covers
    for i in range(4):
        y = -w / 2 + 0.36 + i * 0.52
        g.box((t * 0.42, y, 0.16), (0.035, 0.48, 0.92), WHITE)
        g.box((t * 0.42 + 0.019, y, 0.16), (0.006, 0.42, 0.86), MIRROR)
    g.box((t * 0.42, w / 2 - 0.34, 0.30), (0.04, 0.46, 0.60), SILVER)
    g.tube((t * 0.40, w / 2 - 0.34, -0.36), (t * 0.40 + 0.07, w / 2 - 0.34, -0.36), 0.20, WHITE, 32)
    g.tube((t * 0.40, w / 2 - 0.34, -0.36), (t * 0.40 + 0.09, w / 2 - 0.34, -0.36), 0.07, DARK, 24)
    for i in range(5):
        g.box((t * 0.42, -w / 2 + 0.30 + i * 0.42, -0.55), (0.05, 0.30, 0.20), (DARK, WHITE, METAL, DARK, GOLD)[i])
    for y in (-0.9, 0.0, 0.7):
        g.tube((t * 0.45, y, -0.40), (t * 0.45, y + 0.35, -0.40), 0.014, AMBER, 6)
    # edges: rails, latch blocks, the thruster
    for s in (-1, 1):
        g.box((0, 0, s * h / 2), (t, w + 0.03, 0.035), METAL)
        g.box((0, s * w / 2, 0), (t, 0.035, h + 0.03), METAL)
        g.box((0, s * (w / 2 + 0.019), 0.10), (t * 0.55, 0.012, h * 0.62), GOLD if s < 0 else SILVER)
        g.box((0, -0.35, s * (h / 2 + 0.019)), (t * 0.55, 1.0, 0.012), GOLD if s > 0 else SILVER)
        for y in (-0.95, 0.95):
            g.box((0, y, s * (h / 2 + 0.03)), (t * 1.15, 0.16, 0.07), DARK)
    g.tube((0, -w / 2 - 0.02, -0.45), (0, -w / 2 - 0.13, -0.45), 0.05, METAL, 20)
    cells = P.Geo()
    if deployed:                                              # the wing opened upward like a book
        n = 5
        for i in range(n):
            z = h / 2 + 0.10 + i * 1.30
            g.box((0, 0, z + 0.62), (0.022, w * 0.98, 1.25), BACK)
            g.box((0, 0, z + 0.62), (0.030, 0.05, 1.27), METAL)
            cells.quad((0.0125, -w * 0.47, z + 0.03), (0.0125, w * 0.47, z + 0.03), (0.0125, w * 0.47, z + 1.21), (0.0125, -w * 0.47, z + 1.21), 0)
    else:                                                     # folded on the back
        g.box((-t * 0.44, 0, 0.04), (0.045, w * 0.95, h * 0.88), BACK)
        for y in (-0.8, 0.8):
            g.box((-t * 0.44 - 0.024, y, 0.04), (0.012, 0.05, h * 0.88), METAL)
        cells.quad((-t * 0.44 - 0.0245, w * 0.46, -0.58), (-t * 0.44 - 0.0245, -w * 0.46, -0.58), (-t * 0.44 - 0.0245, -w * 0.46, 0.66), (-t * 0.44 - 0.0245, w * 0.46, 0.66), 0)
    # one mesh: the hardware plus the cells (their material reads Y and Z)
    v0 = len(g.v)
    g.v += cells.v
    g.f += [tuple(v0 + i for i in f) for f in cells.f]
    g.m += [CELLS] * len(cells.f)
    mats = list(k.M["list"])
    mats[CELLS] = k.M["cells_yz"]
    o = g.finish(name, k.col, mats, smooth=True)
    b = o.modifiers.new("Bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = 0.006, 1, "ANGLE", math.radians(50)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))  # bake the bevel so all the copies share one mesh
    bpy.data.objects.remove(o)
    me.name = name
    return me


def _cells_yz(name):
    """mat_cells on the object's Y and Z."""
    mat = K.mat_cells(name, cw=0.10, ch=0.10, gap=0.006)
    nt = mat.node_tree
    s = next(n for n in nt.nodes if n.type == "SEPXYZ")
    for a, b in (("X", "Y"), ("Y", "Z")):
        links = [l.to_socket for l in s.outputs[a].links] if a == "X" else hold  # noqa: F821
        if a == "X":
            hold = [l.to_socket for l in s.outputs["Y"].links]
        for t in links:
            nt.links.new(s.outputs[b], t)
    return mat


def _flat_kit(col, name):
    M = K.mats(0.0, name, cell=0.10, pitch=0.9)
    M["cells_yz"] = _cells_yz(f"{name}_cells_yz")
    return K.Kit(col, name, M)


def flat_sat(col=None, name="flat_sat", deployed=False):
    """One flat-panel satellite, 2.8 m (Y) x 1.5 m (Z) x 0.16 m thick (X). deployed=True opens its single wing upward (+Z, 6.6 m)."""
    col = _col(col, name)
    k = _flat_kit(col, name)
    k.own(e2f.link(bpy.data.objects.new(f"{name}_body", _flat_mesh(k, f"{name}_body", deployed)), col))
    return _pack(k)


def _trail_mats(name):
    """The burn-up streak: a white-hot core and a wide soft glow, along the trail mesh's X (0 = head, 1 = tail).
    Each object's own color alpha is its brightness."""
    out = []
    for nm, core in ((f"{name}_core", True), (f"{name}_glow", False)):
        mat, nd, em = K.emit_over(nm)
        s = K.sep(nd, e2f.object_coords(nd))
        oi = nd.new("ShaderNodeObjectInfo")
        geo = nd.new("ShaderNodeNewGeometry")
        dot = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        nd.l.new(geo.outputs["Normal"], dot.inputs[0])
        nd.l.new(geo.outputs["Incoming"], dot.inputs[1])
        f = nd.math("ABSOLUTE", dot.outputs["Value"])
        x = nd.math("MULTIPLY", s["X"], 1.0, clamp=True)
        fall = nd.math("POWER", nd.math("SUBTRACT", 1.0, x), 2.2 if core else 2.8)
        if core:
            c = nd.ramp(x, [(0.0, (1.0, 0.93, 0.80)), (0.12, (1.0, 0.72, 0.36)), (0.45, (1.0, 0.36, 0.09)), (1.0, (0.7, 0.12, 0.03))])
            k = nd.math("MULTIPLY", nd.math("MULTIPLY", fall, nd.math("POWER", f, 0.8)), 7.0)
        else:
            c = nd.ramp(x, [(0.0, (1.0, 0.62, 0.28)), (0.4, (1.0, 0.33, 0.08)), (1.0, (0.6, 0.10, 0.03))])
            k = nd.math("MULTIPLY", nd.math("MULTIPLY", fall, nd.math("POWER", f, 3.0)), 0.55)
        cs = nd.new("ShaderNodeSeparateColor")                 # a bluish object color = a thruster's plume instead
        nd.l.new(oi.outputs["Color"], cs.inputs[0])
        nd.set(em, "Color", nd.mix(nd.math("LESS_THAN", cs.outputs[0], 0.5), c, e2f.rgba(0.22, 0.55, 1.0)))
        nd.set(em, "Strength", nd.math("MULTIPLY", k, oi.outputs["Alpha"]))
        out.append(mat)
    return out


def _trail_mesh(name, mats, r=0.012, glow=0.075):
    """A streak of length 1 along local +X (behind the head at 0): scale X by its length, Y and Z by its width."""
    g = P.Geo()
    n = 14
    for m, rr in ((0, r), (1, glow)):
        pts = [(-0.35 * rr, 0.0), (-0.22 * rr, 0.55 * rr), (0.02, rr)] + [(i / 12, rr * (1 - 0.82 * (i / 12) ** 0.8)) for i in range(1, 13)]
        for (x0, r0), (x1, r1) in zip(pts, pts[1:]):
            for q in range(n):
                a, b = 2 * math.pi * q / n, 2 * math.pi * (q + 1) / n
                g.quad((x0, r0 * math.cos(a), r0 * math.sin(a)), (x1, r1 * math.cos(a), r1 * math.sin(a)), (x1, r1 * math.cos(b), r1 * math.sin(b)), (x0, r0 * math.cos(b), r0 * math.sin(b)), m)
    o = g.finish(name, None, mats, smooth=True, angle=180)
    me = o.data
    bpy.data.objects.remove(o)
    return me


def stack(n=49, col=None, name="stack", gap=0.26, gap1=None, tumble=1.0, deployed=False, seed=11):
    """n flat satellites in a line along X (the way they fly, +X in front), standing like cards in a deck. `gap` is the
    distance between neighbors: 0.26 = still a tight stack, 2 to 4 = a drifting line. Number 0 is at the front."""
    col = _col(col, name)
    k = _flat_kit(col, name)
    me = _flat_mesh(k, f"{name}_sat", deployed)
    tm = _trail_mesh(f"{name}_trail", _trail_mats(name))
    rnd = random.Random(seed)
    holders, sats, trails, spread = [], [], [], []
    for i in range(n):
        h = e2f.empty(f"{name}_{i:02d}", (0, 0, 0), col)
        h.parent = k.root
        s = e2f.link(bpy.data.objects.new(f"{name}_sat_{i:02d}", me), col)
        s.parent = h
        t = K.glow_only(e2f.link(bpy.data.objects.new(f"{name}_trail_{i:02d}", tm), col))
        t.parent = h
        t.hide_render = t.hide_viewport = True
        holders.append(h), sats.append(s), trails.append(t)
        spread.append((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.uniform(-0.38, 0.38), rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
    S = _pack(k, holders=holders, sats=sats, trails=trails, spread=spread, n=n, tumble=tumble)
    set_gap(S, gap)
    return S


def _slot(S, i, gap):
    """Where satellite i is, and how it is turned, when neighbors are `gap` apart."""
    y, z, j, a, b, c = S["spread"][i]
    loose = max(0.0, min(1.0, (gap - 0.28) / 2.2))
    x = ((S["n"] - 1) / 2 - i + j * loose) * gap
    t = S["tumble"] * loose
    return Vector((x, y * (0.022 + 0.30 * loose), z * (0.018 + 0.24 * loose))), (a * 0.10 * t, b * 0.13 * t, c * 0.16 * t)


def set_gap(S, gap):
    for i, h in enumerate(S["holders"]):
        p, rot = _slot(S, i, gap)
        h.location = p
        S["sats"][i].rotation_euler = rot


def key_gap(S, pts):
    """Key the line's spacing through [(frame, gap), ...]: the stack comes apart and drifts into a line."""
    for f, gap in pts:
        for i, h in enumerate(S["holders"]):
            p, rot = _slot(S, i, gap)
            e2f.key(h, "location", f, p)
            e2f.key(S["sats"][i], "rotation_euler", f, rot)


def key_outcome(S, a, b, gap=3.0, lost=38, fall=(46.0, 30.0), climb=(26.0, 11.0), trail=22.0, width=9.0, seed=3):
    """The outcome between frames a and b, from a line `gap` apart: `lost` satellites sink forward and down
    (fall = meters ahead, meters down) and burn up as short bright streaks, one after another; the others climb away
    (climb = ahead, up). At b every streak is out. Returns (indices lost, indices that climb, [(burn frame), ...])
    with the burn frames in order, for a counter."""
    n = S["n"]
    rnd = random.Random(seed)
    # the survivors are spread along the line, not bunched
    keep = sorted(min(n - 1, int((i + rnd.uniform(0.25, 0.75)) * n / (n - lost))) for i in range(n - lost))
    keep = list(dict.fromkeys(keep))
    while len(keep) < n - lost:
        q = rnd.randrange(n)
        if q not in keep:
            keep.append(q)
    sink = [i for i in range(n) if i not in keep]
    order = sink[:]
    rnd.shuffle(order)
    T = b - a
    burns = []
    for q, i in enumerate(order):
        h, s, t = S["holders"][i], S["sats"][i], S["trails"][i]
        p0, rot = _slot(S, i, gap)
        t0 = a + T * 0.02 * rnd.random()
        t1 = a + T * (0.20 + 0.42 * q / max(1, len(order) - 1))          # it lights up here
        t2 = t1 + T * rnd.uniform(0.28, 0.36)                            # and is gone here
        fwd, down = fall[0] * rnd.uniform(0.85, 1.15), fall[1] * rnd.uniform(0.80, 1.20)
        side = rnd.uniform(-5, 5)
        mid = p0 + Vector((fwd * 0.30, side * 0.3, -down * 0.34))
        end = p0 + Vector((fwd, side, -down))
        for f, p in ((t0, p0), (t1, mid), (t2, end)):
            e2f.key(h, "location", f, p)
        for f, turn in ((t0, 0.0), (t1, 1.0), (t2, 4.0)):
            e2f.key(s, "rotation_euler", f, (rot[0] + turn * rnd.uniform(-0.8, 0.8), rot[1] + 0.9 * turn, rot[2] + turn * rnd.uniform(-0.6, 0.6)))
        t.rotation_euler = (mid - end).to_track_quat("X", "Z").to_euler()
        L, w = trail * rnd.uniform(0.7, 1.25), width * rnd.uniform(0.8, 1.2)
        tm = t1 + (t2 - t1) * 0.45
        for f, sc in ((t1 - 1, (0.3, w * 0.2, w * 0.2)), (tm, (L, w, w)), (t2, (L * 0.75, w * 0.30, w * 0.30))):
            e2f.key(t, "scale", f, sc)
        for f, br in ((t1 - 1, 0.0), (t1 + (t2 - t1) * 0.25, 1.0), (tm, 1.0), (t2, 0.0)):
            e2f.key(t, "color", f, (1, 1, 1, br))
        for path in ("hide_render", "hide_viewport"):
            for f, hid in ((a - 1, True), (int(t1) - 1, True), (int(t1), False), (int(t2) + 1, True)):
                e2f.key(t, path, f, hid)
            e2f.key(s, path, int(t1), False)
            e2f.key(s, path, int(tm), True)                               # broken up: only the streak is left
        burns.append(t1)
    for i in keep:
        h, s = S["holders"][i], S["sats"][i]
        p0, rot = _slot(S, i, gap)
        e2f.key(h, "location", a, p0)
        e2f.key(h, "location", b, p0 + Vector((climb[0] * rnd.uniform(0.8, 1.2), rnd.uniform(-3, 3), climb[1] * rnd.uniform(0.75, 1.25))))
        e2f.key(s, "rotation_euler", a, rot)
        e2f.key(s, "rotation_euler", a + T * 0.4, (0, 0, 0))
        t = S["trails"][i]                                                # a faint blue plume while it climbs
        t.rotation_euler = Vector((-climb[0], 0, -climb[1])).to_track_quat("X", "Z").to_euler()
        t.scale = (4.5, 5.0, 5.0)
        for f, br in ((a + T * 0.12, 0.0), (a + T * 0.30, 0.55), (b, 0.55)):
            e2f.key(t, "color", f, (0.2, 0.5, 1.0, br))
        for path in ("hide_render", "hide_viewport"):
            e2f.key(t, path, a - 1, True)
            e2f.key(t, path, int(a + T * 0.12), False)
    return sink, sorted(keep), sorted(burns)


# ----------------------------------------------------------------------------- light and stand-ins


def light_rig(col, center, size, sun, power=5.2, fill=1.0, fill_dir=(0, 0, -1), rim=0.0, card=1.0, fill_color=(0.30, 0.52, 1.0)):
    """Hard sunlight from `sun` (vector toward the Sun), a faint blue fill from the Earth's side, and soft cards only
    metal and foil can see (so gold reads as gold against black space). `size` is the craft's rough radius in meters."""
    c = Vector(center)
    L = {"sun": spacekit.sunlight(col, sun, power, name="craft_sun")}

    def soft(nm, d, dist, sz, watts, color, glossy_only=False):
        o = e2f.area_light(nm, c + Vector(d).normalized() * dist * size, c, (sz * size, sz * size), watts * size * size, color, col)
        o.visible_camera = False
        if glossy_only:
            o.visible_diffuse = False
        L[nm] = o
        return o

    if fill:
        soft("craft_fill", fill_dir, 3.2, 4.5, 34.0 * fill, fill_color)
    if card:
        s = Vector(sun).normalized()
        side = s.cross(Vector((0, 0, 1))).normalized()
        soft("craft_card_a", s * 0.6 + side * 0.8 + Vector((0, 0, 0.55)), 3.0, 2.6, 95.0 * card, (1.0, 0.93, 0.84), True)
        soft("craft_card_b", s * 0.5 - side * 0.9 + Vector((0, 0, 0.25)), 3.0, 1.8, 60.0 * card, (1.0, 0.95, 0.90), True)
        soft("craft_card_c", -s * 0.8 + Vector((0, 0, 0.6)), 3.2, 2.2, 16.0 * card, (0.55, 0.72, 1.0), True)
    if rim:
        soft("craft_rim", rim_dir(sun), 3.0, 1.6, 60.0 * rim, (0.80, 0.90, 1.0))
    return L


def rim_dir(sun):
    s = Vector(sun).normalized()
    return -s * 0.55 + Vector((0, 0, 0.85))


def earth_standin(col, altitude=132.0, radius=4000.0, below=(0, 0, 0), name="earth_standin"):
    """A simple blue Earth under `below`: ocean and cloud, lit by the scene's Sun, with a soft rim of air. Returns its root;
    hide or delete it (hide_earth) and put earth.build_earth(state, center, radius) at the same center."""
    root = e2f.empty(name, Vector(below) - Vector((0, 0, radius + altitude)), col)
    mat = bpy.data.materials.new(f"{name}_ground")            # self-lit from sun_dir: the craft cast no shadows on it
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    nd.n.clear()
    out, em = nd.new("ShaderNodeOutputMaterial"), nd.new("ShaderNodeEmission")
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    geo = nd.new("ShaderNodeNewGeometry")
    nrm = geo.outputs["Normal"]
    warp = nd.new("ShaderNodeTexNoise", inputs={"Scale": 16.0, "Detail": 5.0})
    nd.l.new(nrm, warp.inputs["Vector"])
    ma = nd.new("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nd.l.new(warp.outputs["Color"], ma.inputs[0])
    ma.inputs[1].default_value = (0.09, 0.09, 0.09)
    nd.l.new(nrm, ma.inputs[2])
    big = nd.noise(7.0, 5.0, 0.55, ma.outputs[0])
    fine = nd.noise(48.0, 13.0, 0.64, ma.outputs[0])
    cover = nd.math("ADD", nd.math("MULTIPLY", big, 0.55), nd.math("MULTIPLY", fine, 0.55))
    cloud = nd.ramp(cover, [(0.53, e2f.gray(0)), (0.60, e2f.gray(0.22)), (0.70, e2f.gray(0.75)), (0.80, e2f.gray(1))])
    sea = nd.mix(big, e2f.rgba(0.006, 0.030, 0.100), e2f.rgba(0.012, 0.058, 0.160))
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    graze = nd.math("POWER", lw.outputs["Facing"], 5.0)
    ground = nd.mix(cloud, sea, e2f.rgba(0.50, 0.55, 0.62))
    sv = nd.new("ShaderNodeCombineXYZ")
    sv.name = "sun_dir"
    lam = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nd.l.new(nrm, lam.inputs[0])
    nd.l.new(sv.outputs[0], lam.inputs[1])
    lit = nd.math("ADD", 0.004, nd.math("MULTIPLY", nd.math("ADD", lam.outputs["Value"], 0.05), 1.0, clamp=True))
    nd.set(em, "Color", nd.mix(nd.math("MULTIPLY", graze, 0.70), ground, e2f.rgba(0.16, 0.34, 0.74)))
    nd.set(em, "Strength", nd.math("MULTIPLY", lit, 1.25))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=512, ring_count=256, radius=radius)
    s = bpy.context.object
    s.name = f"{name}_ground"
    for c in list(s.users_collection):
        c.objects.unlink(s)
    col.objects.link(s)
    s.data.polygons.foreach_set("use_smooth", [True] * len(s.data.polygons))
    s.data.materials.append(mat)
    # the air: a shell whose glow is thickest just above the limb, on the day side only
    am, na, em = K.emit_over(f"{name}_air")
    ge = na.new("ShaderNodeNewGeometry")
    dt = na.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    na.l.new(ge.outputs["Normal"], dt.inputs[0])
    na.l.new(ge.outputs["Incoming"], dt.inputs[1])
    # the same ray's closest distance to the center, 0 at the shell's edge, 1 at the ground's limb
    th = 0.020
    mu2 = na.math("MULTIPLY", dt.outputs["Value"], dt.outputs["Value"])
    lim = 1.0 - (1.0 / (1.0 + th)) ** 2
    q = na.math("DIVIDE", mu2, lim, clamp=True)
    sun_v = na.new("ShaderNodeCombineXYZ")
    sun_v.name = "sun_dir"
    sd = na.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    na.l.new(ge.outputs["Normal"], sd.inputs[0])
    na.l.new(sun_v.outputs[0], sd.inputs[1])
    day = na.math("ADD", 0.02, na.math("MULTIPLY", na.math("ADD", sd.outputs["Value"], 0.12), 2.2, clamp=True))
    na.set(em, "Color", na.ramp(q, [(0.0, (0.05, 0.16, 0.60)), (0.55, (0.14, 0.38, 1.0)), (1.0, (0.55, 0.80, 1.0))]))
    thin = na.math("MINIMUM", 1.0, na.math("DIVIDE", lim * 1.15, na.math("MAXIMUM", mu2, 1e-4)))   # thinner looking down
    day = na.math("MULTIPLY", day, na.math("POWER", thin, 1.15))
    front = na.math("SUBTRACT", 1.0, ge.outputs["Backfacing"])
    na.set(em, "Strength", na.math("MULTIPLY", na.math("MULTIPLY", na.math("MULTIPLY", na.math("POWER", q, 2.6), 0.85), day), front))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=512, ring_count=256, radius=radius * (1.0 + th))
    air = bpy.context.object
    air.name = f"{name}_air"
    for c in list(air.users_collection):
        c.objects.unlink(air)
    col.objects.link(air)
    air.data.polygons.foreach_set("use_smooth", [True] * len(air.data.polygons))
    air.data.materials.append(am)
    K.glow_only(air)
    for o in (s, air):
        o.parent = root
    s.visible_shadow = s.visible_diffuse = False              # the fill light comes up through it
    return {"root": root, "ground": s, "air": air, "mats": [mat, am]}


def set_earth_sun(E, sun):
    for m in E["mats"]:
        for a, v in zip("XYZ", Vector(sun).normalized()):
            m.node_tree.nodes["sun_dir"].inputs[a].default_value = v


def sun_standin(col, direction, dist=900.0, size=1.0, at=(0, 0, 0), strength=1.0, name="sun_standin"):
    """The Sun as a small hot disk with a soft glare, `dist` meters off toward `direction` (camera only)."""
    mat, nd, em = K.emit_over(name)
    v = K.value(nd, "sun", strength)
    s = K.sep(nd, e2f.object_coords(nd))
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", s["X"], 2.0), nd.math("POWER", s["Y"], 2.0)))
    R = dist * 0.42 * size
    x = nd.math("DIVIDE", r, R)
    disk = nd.math("MULTIPLY", nd.math("LESS_THAN", x, 0.030), 30.0)
    g1 = nd.math("DIVIDE", 0.0011, nd.math("ADD", 0.0011, nd.math("POWER", x, 2.0)))
    edge = nd.math("POWER", nd.math("SUBTRACT", 1.0, x, clamp=True), 2.0)
    nd.set(em, "Color", nd.ramp(x, [(0.0, (1.0, 0.97, 0.90)), (0.10, (1.0, 0.90, 0.72)), (0.5, (1.0, 0.72, 0.46)), (1.0, (0.9, 0.55, 0.35))]))
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("ADD", disk, nd.math("MULTIPLY", nd.math("MULTIPLY", g1, edge), 3.2)), v))
    g = P.Geo()
    g.quad((-R, -R, 0), (R, -R, 0), (R, R, 0), (-R, R, 0))
    o = g.finish(name, col, [mat])
    d = Vector(direction).normalized()
    o.location = Vector(at) + d * dist
    o.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler()
    return K.glow_only(o)


# ----------------------------------------------------------------------------- states

STATES = ("OBSERVATORY", "LOOKOUT", "NEW", "WEATHER", "STATION", "DRAG", "STACK", "BURN")

# per state: (name, target, azimuth, distance, height, lens, f-stop or None)
VIEWS = {
    "OBSERVATORY": [
        ("front", (0.0, 0.0, -0.75), 38, 13.5, 2.6, 40, None),
        ("instruments", (0.75, 0.0, 0.95), 52, 5.4, 1.5, 45, 5.6),
        ("over_shoulder", (0.6, 0.0, 0.30), 207, 10.5, -0.6, 32, None),
        ("pull_back", (0.0, 0.0, -1.5), 56, 18.0, 1.5, 40, None),
    ],
    "LOOKOUT": [
        ("three", (0.0, 0.0, -1.1), 192, 14.0, 0.2, 29, None),
        ("drum", (0.0, 0.0, -0.5), 215, 8.0, 1.8, 38, None),
        ("boom", (-0.8, 0.0, 0.0), 214, 9.5, 0.9, 40, None),
        ("small", (0.0, 0.0, -0.5), 172, 6.4, 0.9, 38, None),
    ],
    "NEW": [("front", (0.0, 0.0, -0.45), 48, 8.4, 1.5, 38, None), ("behind", (-0.3, 0.2, -0.35), 212, 8.4, 1.6, 38, None)],
    "WEATHER": [("wide", (0.0, -2.6, -0.7), 42, 17.0, 3.0, 35, None), ("coronagraph", (0.95, 0.0, 2.10), 58, 5.6, 1.1, 42, 5.6)],
    "STATION": [
        ("wide", (0.0, 0.0, -8.0), 32, 95.0, 21.0, 30, None),
        ("shelter", (0.6, 0.0, -1.6), 103, 25.0, 3.4, 30, None),
        ("low", (-3.0, 0.0, -3.0), 146, 52.0, 9.0, 28, None),
    ],
    "DRAG": [("side", (1.6, 0.0, -1.1), 58, 12.0, 3.0, 32, None), ("sagged", (8.5, 0.0, -3.4), 116, 20.0, 5.0, 28, None)],
    "STACK": [("tight", (0.8, 0.0, -1.5), 31, 14.5, 3.6, 35, None), ("apart", (0.0, 0.0, -2.2), 24, 34.0, 4.4, 35, None),
              ("line", (31.0, 0.0, -4.5), 32, 56.0, 8.0, 33, None)],
    "BURN": [("early", (20.0, 0.0, -15.0), 74, 140.0, 13.0, 32, None), ("middle", (20.0, 0.0, -15.0), 74, 140.0, 13.0, 32, None),
             ("late", (20.0, 0.0, -15.0), 74, 140.0, 13.0, 32, None)],
}
CLIP = {"STATION": (0.5, 12000.0), "STACK": (0.1, 12000.0), "BURN": (0.5, 12000.0), "DRAG": (0.1, 12000.0)}
SUN = {"OBSERVATORY": (1.0, -0.38, 0.30), "LOOKOUT": (1.0, 0.10, 0.12), "NEW": (1.0, -0.45, 0.35), "WEATHER": (1.0, -0.40, 0.35),
       "STATION": (0.55, -0.62, 0.60), "DRAG": (0.35, -0.75, 0.62), "STACK": (0.55, -0.70, 0.42), "BURN": (0.25, -0.80, 0.22)}


def build_craft(state, scene=None, earth=True, sun_disk=True, stars=0.6, col=None):
    """One whole demo scene: models, light, stand-ins, the star field. See the module docstring."""
    scene = scene or bpy.context.scene
    col = col or e2f.collection(f"craft_{state.lower()}")
    spacekit.space_world(scene, stars=stars)
    scene.cycles.transparent_max_bounces = 24
    sun = SUN[state]
    R = {"col": col, "state": state, "sun_dir": sun, "earth": None, "sun_disk": None}
    if state == "OBSERVATORY":
        R["craft"] = observatory(col)
        R["lights"] = light_rig(col, (0, 0, 0), 3.0, sun, fill=0.5, fill_dir=(-1, -0.4, -0.5))
        if sun_disk:
            R["sun_disk"] = sun_standin(col, sun)
    elif state == "LOOKOUT":
        R["crafts"] = [lookout(i, col) for i in range(3)]
        for c, p, rz in zip(R["crafts"], ((2.5, 0.6, 1.0), (-1.6, -3.7, 0.1), (0.2, 4.3, -0.7)), (0.0, 0.10, -0.12)):
            c["root"].location = p
            c["root"].rotation_euler = (0.05, 0, rz)
        R["lights"] = light_rig(col, (0, 0, 0), 5.0, sun, power=6.0, fill=0.8, fill_dir=(-1, -0.5, -0.1), card=1.0, rim=0.5, fill_color=(0.55, 0.70, 1.0))
        if sun_disk:
            R["sun_disk"] = sun_standin(col, sun)
    elif state == "NEW":
        R["craft"] = new_lookout(col)
        R["lights"] = light_rig(col, (0, 0, 0), 2.6, sun, fill=0.6, fill_dir=(-1, -0.4, -0.3), fill_color=(0.5, 0.68, 1.0))
        if sun_disk:
            R["sun_disk"] = sun_standin(col, sun)
    elif state == "WEATHER":
        R["craft"] = weather_sat(col)
        R["lights"] = light_rig(col, (0, 0, 0), 4.5, sun, fill=0.7)
        if sun_disk:
            R["sun_disk"] = sun_standin(col, sun)
    elif state == "STATION":
        R["craft"] = station(col)
        sun_track(R["craft"], 42)
        R["lights"] = light_rig(col, (0, 0, 0), 40.0, sun, fill=0.8, card=0.0)
        if earth:
            R["earth"] = earth_standin(col, 270.0, 4000.0)
    elif state == "DRAG":
        R["craft"] = satellite(col)
        R["air"] = drag(col)
        R["orbit"] = orbit_line(col)
        R["lights"] = light_rig(col, (0, 0, 0), 4.0, sun, fill=0.8, card=0.5)
        if earth:
            R["earth"] = earth_standin(col, 160.0, 4000.0)
    elif state in ("STACK", "BURN"):
        R["craft"] = stack(49, col, gap=0.26 if state == "STACK" else 3.0)
        R["lights"] = light_rig(col, (0, 0, 0), 14.0 if state == "STACK" else 60.0, sun, fill=0.8)
        if earth:
            R["earth"] = earth_standin(col, 132.0, 4000.0)
    if R["earth"]:
        set_earth_sun(R["earth"], sun)
    return R


def hide_earth(R):
    """Take the stand-in Earth out (before putting the real globe there)."""
    if R["earth"]:
        for o in (R["earth"]["ground"], R["earth"]["air"]):
            o.hide_render = o.hide_viewport = True


def camera(scene, state, i, frame, at=(0, 0, 0)):
    """Camera i of VIEWS[state], cut in at `frame`; `at` moves the target. Returns the e2f.Rig."""
    nm, tgt, az, dist, h, lens, fstop = VIEWS[state][i]
    rig = e2f.Rig(f"cam_{state.lower()}_{nm}", lens=lens, fstop=fstop or 8.0)
    d = rig.cam.data
    d.clip_start, d.clip_end = CLIP.get(state, (0.05, 2000.0))
    d.dof.use_dof = fstop is not None
    rig.pose(frame, Vector(tgt) + Vector(at), az, dist, h)
    e2f.cut_to(scene, rig, frame)
    return rig


def _demo(scene, R, state):
    """Keys for the sheet: one frame per view, each showing the state at a different moment."""
    if state == "OBSERVATORY":
        key_value(R["craft"], "weathered", [(0, 0.0), (1, 0.15), (2, 0.15), (3, 0.9)])
    elif state == "LOOKOUT":
        for c in R["crafts"]:
            key_value(c, "wake", [(0, 1.0), (1, 1.0), (2, 0.6), (3, 1.0)])
    elif state == "NEW":
        key_value(R["craft"], "wake", [(0, 1.0), (1, 1.0)])
    elif state == "STATION":
        key_value(R["craft"], "shelter", [(0, 0.0), (1, 1.0), (2, 0.0)])
    elif state == "DRAG":
        key_value(R["air"], "phase", [(0, 0.0), (1, 5.0)])
        key_sag(R["orbit"], [(0, 0.0), (1, 1.0)])
    elif state == "STACK":
        key_gap(R["craft"], [(0, 0.27), (1, 0.75), (2, 2.4)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ST = argv[argv.index("--state") + 1].upper() if "--state" in argv else "OBSERVATORY"
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(HERE, "craft.blend")
    import time
    T0 = time.time()
    scene = e2f.reset(frames=70)
    e2f.cycles(scene, samples=48, threshold=0.03)
    R = build_craft(ST, scene)
    if ST == "BURN":                                          # a real 66-frame outcome; views at frames 18, 34, 50
        lost, kept, burns = key_outcome(R["craft"], 0, 66)
        print("BURN lost", len(lost), "climb", len(kept))
        for i, f in enumerate((18, 34, 50)):
            camera(scene, ST, i, f)
    else:
        _demo(scene, R, ST)
        for i in range(len(VIEWS[ST])):
            camera(scene, ST, i, i)
        if ST == "LOOKOUT":                                   # the close views look at one craft each
            for i, c in enumerate(R["crafts"]):
                t = Vector(VIEWS[ST][i + 1][1]) + c["root"].location
                e2f.key(bpy.data.objects[f"cam_lookout_{VIEWS[ST][i + 1][0]}_pivot"], "location", i + 1, t)
    faces = sum(len(o.data.polygons) for o in scene.objects if o.type == "MESH")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print(f"SAVED {OUT} faces={faces} objects={len(scene.objects)} build={time.time() - T0:.1f}s")
