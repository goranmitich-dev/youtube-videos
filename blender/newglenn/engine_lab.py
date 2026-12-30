"""New Glenn (video 18), set ENGINE: the modern test-lab dressing for the room that engine.py builds.

Nothing here is built on its own; engine.py calls lab_materials() and dress_lab(). Everything is generic: instrument
racks with status lights, benches with running test gear, a pressure-test rig, a data cart, a glazed control room.
Screens show abstract traces, bars and blocks only (no words, no logos). Their materials have two Value nodes:
"phase" (slides the traces, so a sequence build can make them run) and "power" (brightness).

Local frame of every piece of equipment: x to its right, -y out of its front, z up; `yaw` (degrees) turns it around
Z, so yaw 0 faces -Y (toward the usual camera side), +90 faces +X, -90 faces -X.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import e2f
import engine_parts as ep
from engine_parts import PI, Parts, fillet

Z = (0, 0, 1)


# ----------------------------------------------------------------------------- materials


def mat_epoxy(name="epoxy", color=(0.150, 0.155, 0.160)):
    """A smooth light-gray poured floor with a soft sheen (the pattern is in object coordinates, meters)."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    slow = nd.noise(0.30, 4.0, 0.55, co)
    fine = nd.noise(7.0, 4.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.mix(slow, e2f.rgba(*(c * 0.84 for c in color)), e2f.rgba(*(c * 1.12 for c in color))))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.20, nd.math("MULTIPLY", fine, 0.24)))
    nd.set(bsdf, "Coat Weight", 0.25)
    nd.set(bsdf, "Coat Roughness", 0.10)
    return mat


def mat_screen(name, kind="scope", color=(0.15, 1.0, 0.45), color2=(1.0, 0.55, 0.08), strength=2.0, bg=0.03, waves=3.0):
    """A glowing display drawn from the mesh's UV map (0..1 across the screen). kind: "scope" (one sine trace on a
    grid), "plot" (two wandering traces), "bars" (a bar chart), "data" (rows of small blocks, like readouts)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = ep._output(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(nd.new("ShaderNodeUVMap").outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    phase = ep._value(nd, "phase", 0.0)
    power = ep._value(nd, "power", 1.0)

    def line(y, w):
        return nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", nd.math("ABSOLUTE", nd.math("SUBTRACT", v, y)), w), clamp=True)

    def between(x, a, b):
        return nd.math("MULTIPLY", nd.math("GREATER_THAN", x, a), nd.math("LESS_THAN", x, b))

    def cell(x, n):
        return nd.math("FRACT", nd.math("MULTIPLY", x, n)), nd.math("FLOOR", nd.math("MULTIPLY", x, n))

    def vec(x, y=0.0):
        c = nd.new("ShaderNodeCombineXYZ")
        nd.set(c, "X", x)
        nd.set(c, "Y", y)
        return c.outputs[0]

    c1, c2 = e2f.rgba(*color), e2f.rgba(*color2)
    col = e2f.rgba(*(c * bg for c in color))
    if kind in ("scope", "plot"):
        fu, _ = cell(u, 8.0)
        fv, _ = cell(v, 6.0)
        grid = nd.math("MAXIMUM", nd.math("LESS_THAN", fu, 0.03), nd.math("LESS_THAN", fv, 0.04))
        col = nd.mix(nd.math("MULTIPLY", grid, 0.10), col, c1)
    if kind == "scope":
        y = nd.math("ADD", 0.5, nd.math("MULTIPLY", nd.math("SINE", nd.math("ADD", nd.math("MULTIPLY", u, 2 * PI * waves), phase)), 0.30))
        col = nd.mix(line(y, 0.045), col, c1)
    elif kind == "plot":
        ya = nd.math("ADD", 0.32, nd.math("MULTIPLY", nd.noise(3.0, 3.0, 0.6, vec(nd.math("ADD", u, phase), 0.3)), 0.62))
        yb = nd.math("ADD", 0.05, nd.math("MULTIPLY", nd.noise(1.6, 1.0, 0.5, vec(nd.math("ADD", u, phase), 7.7)), 0.62))
        col = nd.mix(line(yb, 0.04), col, c2)
        col = nd.mix(line(ya, 0.04), col, c1)
    elif kind == "bars":
        fu, iu = cell(u, 9.0)
        h = nd.math("ADD", 0.14, nd.math("MULTIPLY", nd.noise(1.9, 0.0, 0.5, vec(nd.math("ADD", iu, phase), 2.2)), 0.95))
        bar = nd.math("MULTIPLY", between(fu, 0.2, 0.8), between(v, 0.10, h))
        col = nd.mix(bar, col, nd.mix(v, c1, c2))
        col = nd.mix(between(v, 0.065, 0.085), col, c1)
    else:
        fu, iu = cell(u, 7.0)
        fv, iv = cell(v, 9.0)
        on = nd.math("GREATER_THAN", nd.noise(1.7, 0.0, 0.5, vec(nd.math("ADD", iu, phase), iv)), 0.44)
        blk = nd.math("MULTIPLY", nd.math("MULTIPLY", between(fu, 0.10, 0.84), between(fv, 0.24, 0.70)), on)
        col = nd.mix(blk, col, nd.mix(nd.math("GREATER_THAN", nd.noise(0.9, 0.0, 0.5, vec(3.1, iv)), 0.56), c1, c2))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", col)
    nd.set(em, "Strength", nd.math("MULTIPLY", power, strength))
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    return mat


def lab_materials():
    """The room's and the equipment's materials, to merge into engine.py's dictionary."""
    em = lambda name, color, s: e2f.mat_emission(name, color, s)[0]  # noqa: E731
    cyan, green, amber = (0.10, 0.80, 1.0), (0.12, 1.0, 0.35), (1.0, 0.50, 0.06)
    return {
        "floor": mat_epoxy(),
        "line_yellow": e2f.mat_plain("line_yellow", (0.50, 0.33, 0.02), rough=0.35),
        "wall": e2f.mat_plain("wall", (0.020, 0.026, 0.040), rough=0.6),
        "wall_lo": e2f.mat_plain("wall_lo", (0.27, 0.28, 0.29), rough=0.42),
        "band": e2f.mat_plain("band", (0.075, 0.08, 0.085), rough=0.45),
        "trim": e2f.mat_plain("trim", (0.035, 0.037, 0.040), rough=0.4, metallic=0.6),
        "ceiling": e2f.mat_plain("ceiling", (0.016, 0.017, 0.019), rough=0.8),
        "led": em("led", (1.0, 0.975, 0.95), 2.6),
        "led_dim": em("led_dim", (1.0, 0.975, 0.95), 0.25),
        "lab_white": e2f.mat_plain("lab_white", (0.40, 0.41, 0.42), rough=0.38, **{"Coat Weight": 0.15}),
        "lab_dark": e2f.mat_plain("lab_dark", (0.028, 0.030, 0.034), rough=0.38, metallic=0.3),
        "lab_panel": e2f.mat_plain("lab_panel", (0.075, 0.08, 0.085), rough=0.32, metallic=0.7),
        "lab_mid": e2f.mat_plain("lab_mid", (0.15, 0.16, 0.17), rough=0.4),
        "lab_face": e2f.mat_plain("lab_face", (0.30, 0.31, 0.32), rough=0.35, metallic=0.5),
        "esd": e2f.mat_plain("esd", (0.034, 0.048, 0.054), rough=0.62),
        "stainless": e2f.mat_metal("stainless", (0.62, 0.62, 0.63), rough=0.16, aniso=0.0),
        "cable": e2f.mat_plain("cable", (0.014, 0.014, 0.016), rough=0.55),
        "cable_blue": e2f.mat_plain("cable_blue", (0.02, 0.09, 0.30), rough=0.5),
        "cable_gray": e2f.mat_plain("cable_gray", (0.20, 0.20, 0.21), rough=0.5),
        "accent": e2f.mat_plain("accent", (0.42, 0.25, 0.015), rough=0.4),
        "scr_off": e2f.mat_plain("scr_off", (0.006, 0.007, 0.008), rough=0.12),
        "win_dark": e2f.mat_plain("win_dark", (0.010, 0.012, 0.016), rough=0.5),
        "win_glass": e2f.mat_glass("win_glass", tint=(0.72, 0.80, 0.84)),
        "clear": e2f.mat_glass("clear_cover", tint=(0.90, 0.95, 0.96)),
        "led_green": em("led_green", green, 8.0),
        "led_amber": em("led_amber", amber, 8.0),
        "led_cyan": em("led_cyan", cyan, 6.0),
        "led_off": e2f.mat_plain("led_off", (0.05, 0.02, 0.02), rough=0.3),
        "lamp_green": em("lamp_green", green, 5.0),
        "lamp_amber_off": e2f.mat_plain("lamp_amber_off", (0.20, 0.10, 0.01), rough=0.25),
        "lamp_red_off": e2f.mat_plain("lamp_red_off", (0.18, 0.015, 0.01), rough=0.25),
        "digit": em("digit", amber, 3.5),
        "digit_g": em("digit_g", green, 3.0),
        "digit_c": em("digit_c", cyan, 3.0),
        "bar_on": em("bar_on", (0.15, 0.95, 0.60), 4.0),
        "bar_tick": e2f.mat_plain("bar_tick", (0.30, 0.31, 0.32), rough=0.5),
        "scr_scope_g": mat_screen("scr_scope_g", "scope", green, amber, 1.3),
        "scr_scope_c": mat_screen("scr_scope_c", "scope", cyan, amber, 1.3, waves=5.0),
        "scr_plot": mat_screen("scr_plot", "plot", cyan, amber, 1.3),
        "scr_plot_g": mat_screen("scr_plot_g", "plot", green, cyan, 1.3),
        "scr_bars": mat_screen("scr_bars", "bars", cyan, amber, 1.2),
        "scr_data": mat_screen("scr_data", "data", (0.55, 0.85, 1.0), amber, 1.1),
        "scr_dim": mat_screen("scr_dim", "plot", (0.25, 0.55, 1.0), cyan, 0.7),
        "scr_dim2": mat_screen("scr_dim2", "data", (0.30, 0.60, 1.0), green, 0.6),
    }


# ----------------------------------------------------------------------------- placing things


def screen(name, col, mat, loc, w, h, yaw=0.0, tilt=0.0, parent=None):
    """A flat glowing display w x h with a UV map; it faces -Y at yaw 0 and leans back by `tilt` degrees."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    f = bm.faces.new([bm.verts.new((x, 0.0, z)) for x, z in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))])
    for loop, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = c
    o = e2f._finish(name, bm, col, 0, 0.0, [mat])
    o.location = loc
    o.rotation_euler = (-math.radians(tilt), 0.0, math.radians(yaw))
    if parent is not None:
        o.parent = parent
    return o


class Lab:
    """Collects the equipment's solid parts into one Parts builder and makes the screens as separate objects."""

    def __init__(self, col, M, name="lab"):
        self.col, self.M, self.name = col, M, name
        self.P = Parts()
        self.count = 0
        self.screens = []

    def at(self, loc, yaw=0.0):
        return At(self, loc, yaw)

    def finish(self):
        return self.P.finish(self.name, self.col, self.M, bevel={"lab_white": 0.003, "lab_dark": 0.003})


class At:
    """One piece of equipment's local frame (see the module docstring)."""

    def __init__(self, lab, loc, yaw=0.0):
        self.lab, self.P = lab, lab.P
        self.o = Vector(loc)
        self.yaw = yaw
        self.a = math.radians(yaw)
        self.R = Matrix.Rotation(self.a, 3, "Z")

    def p(self, x, y, z):
        return self.o + self.R @ Vector((x, y, z))

    def sub(self, loc, yaw=0.0):
        return At(self.lab, self.p(*loc), self.yaw + yaw)

    def box(self, key, size, loc):
        self.P.box(key, size, self.p(*loc), rot=(0.0, 0.0, self.a))

    def cyl(self, key, a, b, r, seg=14):
        self.P.cyl(key, self.p(*a), self.p(*b), r, seg)

    def beam(self, key, a, b, w, w2=None):
        self.P.beam(key, self.p(*a), self.p(*b), w, w2)

    def tube(self, key, pts, r, rb=0.05, seg=10):
        self.P.sweep(key, fillet([self.p(*q) for q in pts], rb, 5), r, seg)

    def lathe(self, key, prof, loc, seg=24):
        self.P.lathe(key, prof, self.p(*loc), Z, seg)

    def screen(self, mat, loc, w, h, tilt=0.0, yaw=0.0):
        self.lab.count += 1
        o = screen(f"{self.lab.name}_screen_{self.lab.count}", self.lab.col, self.lab.M[mat], self.p(*loc), w, h, self.yaw + yaw, tilt)
        self.lab.screens.append(o)
        return o


# ----------------------------------------------------------------------------- equipment


def signal_tower(A, loc, h=0.30):
    """A stack light on a short pole: red and amber dark, green lit."""
    x, y, z = loc
    A.cyl("bright", (x, y, z), (x, y, z + h), 0.012, 10)
    for i, key in enumerate(("lamp_green", "lamp_amber_off", "lamp_red_off")):
        A.cyl(key, (x, y, z + h + i * 0.062), (x, y, z + h + i * 0.062 + 0.056), 0.034, 20)
    A.cyl("lab_dark", (x, y, z + h + 0.186), (x, y, z + h + 0.20), 0.036, 20)


def rack(A, h=2.0, w=0.6, d=0.8, seed=0, tower=False, scr="scr_data"):
    """A 19-inch instrument cabinet: rows of modules with status lights, small displays and vents."""
    rnd = random.Random(seed)
    z0 = 0.06
    A.box("trim", (w - 0.04, d - 0.04, z0), (0, 0, z0 / 2))
    A.box("lab_dark", (w, d, h), (0, 0, z0 + h / 2))
    U, fy = 0.0445, -d / 2
    z, top, shown = z0 + 0.09, z0 + h - 0.07, False
    while z < top - 2 * U:
        n = rnd.choice((1, 2, 2, 3, 4))
        want = scr and not shown and 0.95 < z < 1.45
        if want:
            n = 5
        hm = min(n * U, top - z)
        zc = z + hm / 2
        A.box(rnd.choice(("lab_panel", "lab_panel", "lab_mid", "lab_face")), (w - 0.07, 0.014, hm - 0.006), (0, fy - 0.007, zc))
        if n >= 2:
            for s in (-1, 1):
                A.box("bright", (0.008, 0.018, hm * 0.55), (s * (w / 2 - 0.055), fy - 0.022, zc))
        k = rnd.random()
        if want:
            A.box("scr_off", (0.36, 0.006, hm - 0.03), (-0.03, fy - 0.016, zc))
            A.screen(scr, (-0.03, fy - 0.021, zc), 0.34, hm - 0.045)
            for i in range(3):
                A.box("led_green" if i else "led_amber", (0.012, 0.006, 0.012), (w / 2 - 0.10, fy - 0.017, zc + (i - 1) * 0.04))
            shown = True
        elif k < 0.55:
            for i in range(rnd.randint(4, 11)):
                key = "led_green" if rnd.random() < 0.72 else ("led_amber" if rnd.random() < 0.5 else "led_off")
                A.box(key, (0.012, 0.006, 0.012), (-w / 2 + 0.10 + i * 0.034, fy - 0.017, zc))
        elif k < 0.80:
            dh = min(0.034, hm * 0.55)
            A.box("scr_off", (0.15, 0.005, dh), (0.07, fy - 0.0165, zc))
            key = rnd.choice(("digit", "digit_g", "digit_c"))
            for i in range(4):
                A.box(key, (0.020, 0.004, dh * 0.62), (0.022 + i * 0.032, fy - 0.020, zc))
            A.box("led_green", (0.012, 0.006, 0.012), (-w / 2 + 0.10, fy - 0.017, zc))
        else:
            for i in range(int((w - 0.22) / 0.03)):
                A.box("trim", (0.014, 0.004, hm * 0.5), (-w / 2 + 0.12 + i * 0.03, fy - 0.0155, zc))
        z += hm
    if tower:
        signal_tower(A, (w / 2 - 0.12, 0.0, z0 + h))


def monitor(A, loc, mat="scr_plot", w=0.56, h=0.33, yaw=0.0, stand=0.14):
    """A flat monitor on a slim foot; loc is where the foot stands."""
    S = A.sub(loc, yaw)
    zc = stand + h / 2
    S.box("lab_dark", (0.20, 0.16, 0.012), (0, 0.02, 0.006))
    S.box("lab_dark", (0.04, 0.02, zc), (0, 0.035, zc / 2))
    S.box("lab_dark", (w + 0.02, 0.022, h + 0.02), (0, 0.0, zc + 0.005))
    S.screen(mat, (0, -0.013, zc + 0.005), w, h)


def scope(A, loc, mat="scr_scope_g", yaw=0.0):
    """A bench oscilloscope: a screen at the left, knobs at the right."""
    S = A.sub(loc, yaw)
    S.box("lab_mid", (0.38, 0.17, 0.21), (0, 0, 0.12))
    S.box("lab_dark", (0.36, 0.01, 0.19), (0, -0.088, 0.12))
    S.screen(mat, (-0.07, -0.095, 0.125), 0.20, 0.15)
    for i in range(2):
        for j in range(3):
            S.cyl("lab_face", (0.085 + i * 0.055, -0.093, 0.075 + j * 0.05), (0.085 + i * 0.055, -0.108, 0.075 + j * 0.05), 0.013, 12)
    for sx in (-1, 1):
        S.box("lab_dark", (0.03, 0.14, 0.015), (sx * 0.15, 0, 0.0075))


def psu(A, loc, key="digit", yaw=0.0):
    """A bench power supply: two small windows of glowing digits (plain blocks), two knobs, two terminals."""
    S = A.sub(loc, yaw)
    S.box("lab_face", (0.22, 0.28, 0.14), (0, 0, 0.08))
    S.box("lab_dark", (0.20, 0.008, 0.12), (0, -0.142, 0.08))
    for k, zc in enumerate((0.115, 0.075)):
        S.box("scr_off", (0.105, 0.004, 0.032), (-0.035, -0.147, zc))
        for i in range(4):
            S.box(key if k == 0 else "digit_g", (0.014, 0.004, 0.021), (-0.071 + i * 0.024, -0.150, zc))
    for i, zc in enumerate((0.115, 0.075)):
        S.cyl("lab_face", (0.065, -0.146, zc), (0.065, -0.162, zc), 0.013, 12)
    for sx, k in ((-0.03, "lamp_red_off"), (0.03, "cable")):
        S.cyl(k, (sx, -0.146, 0.035), (sx, -0.160, 0.035), 0.008, 10)
    for sx in (-1, 1):
        S.box("lab_dark", (0.025, 0.22, 0.01), (sx * 0.08, 0, 0.005))


def rack_unit(A, loc, yaw=0.0, mat="scr_data"):
    """A small rack-mount unit on a bench, with a lit display strip and status lights."""
    S = A.sub(loc, yaw)
    S.box("lab_panel", (0.44, 0.30, 0.13), (0, 0, 0.075))
    S.box("lab_dark", (0.48, 0.008, 0.132), (0, -0.154, 0.076))
    S.box("scr_off", (0.20, 0.004, 0.075), (-0.09, -0.159, 0.078))
    S.screen(mat, (-0.09, -0.1625, 0.078), 0.19, 0.065)
    for i in range(5):
        S.box("led_green" if i != 3 else "led_amber", (0.012, 0.006, 0.012), (0.05 + i * 0.034, -0.160, 0.105))
    for i in range(3):
        S.cyl("lab_face", (0.07 + i * 0.05, -0.158, 0.055), (0.07 + i * 0.05, -0.172, 0.055), 0.012, 12)
    for sx in (-1, 1):
        S.box("bright", (0.008, 0.02, 0.08), (sx * 0.225, -0.166, 0.076))
        S.box("lab_dark", (0.03, 0.24, 0.01), (sx * 0.17, 0, 0.005))


def clamp_stand(A, loc, h=0.46):
    x, y, z = loc
    A.box("lab_dark", (0.16, 0.11, 0.012), (x, y, z + 0.006))
    A.cyl("bright", (x, y + 0.03, z), (x, y + 0.03, z + h), 0.006, 10)
    A.box("lab_face", (0.03, 0.03, 0.03), (x, y + 0.03, z + h * 0.72))
    A.cyl("bright", (x, y + 0.03, z + h * 0.72), (x, y - 0.07, z + h * 0.72), 0.005, 8)


def torque_tool(A, loc, yaw=0.0):
    """A torque wrench laid flat."""
    S = A.sub(loc, yaw)
    S.cyl("lab_dark", (0, -0.20, 0.016), (0, -0.04, 0.016), 0.016, 14)
    S.cyl("bright", (0, -0.04, 0.016), (0, 0.19, 0.016), 0.008, 10)
    S.box("bright", (0.036, 0.05, 0.022), (0, 0.205, 0.016))
    S.cyl("accent", (0, -0.215, 0.016), (0, -0.20, 0.016), 0.017, 14)


def readout_box(A, loc, key="digit_c", yaw=0.0):
    """A small digital gauge unit with one window of glowing digits."""
    S = A.sub(loc, yaw)
    S.box("lab_face", (0.15, 0.10, 0.07), (0, 0, 0.035))
    S.box("scr_off", (0.11, 0.004, 0.04), (0, -0.052, 0.038))
    for i in range(4):
        S.box(key, (0.016, 0.004, 0.026), (-0.039 + i * 0.026, -0.055, 0.038))


def lab_bench(A, L=2.6, W=0.80, top=0.92, riser=True, drawers=True):
    """A slim white lab bench with an ESD mat; riser=True adds a back shelf on two uprights with a light strip under it.
    Returns the height of the top."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("lab_white", (0.04, 0.04, top - 0.035), (sx * (L / 2 - 0.06), sy * (W / 2 - 0.05), (top - 0.035) / 2))
        A.box("lab_white", (0.03, W - 0.14, 0.03), (sx * (L / 2 - 0.06), 0, 0.14))
    A.box("lab_white", (L - 0.16, 0.03, 0.03), (0, W / 2 - 0.05, 0.14))
    A.box("lab_white", (L, W, 0.031), (0, 0, top - 0.0195))
    A.box("esd", (L - 0.08, W - 0.08, 0.005), (0, 0, top - 0.0025))
    if drawers:
        dx = L / 2 - 0.32
        A.box("lab_white", (0.42, W - 0.16, 0.52), (dx, 0.01, top - 0.035 - 0.26))
        for i in range(3):
            A.box("trim", (0.36, 0.006, 0.008), (dx, -W / 2 + 0.088, top - 0.07 - i * 0.165))
            A.box("bright", (0.14, 0.012, 0.010), (dx, -W / 2 + 0.082, top - 0.12 - i * 0.165))
    if riser:
        for sx in (-1, 1):
            A.box("lab_white", (0.03, 0.03, 0.62), (sx * (L / 2 - 0.06), W / 2 - 0.03, top + 0.31))
        A.box("lab_white", (L - 0.06, 0.26, 0.022), (0, W / 2 - 0.13, top + 0.62))
        A.box("led", (L - 0.4, 0.02, 0.008), (0, W / 2 - 0.20, top + 0.604))
        A.box("lab_mid", (L - 0.12, 0.006, 0.14), (0, W / 2 - 0.02, top + 0.10))       # socket strip
    return top


def daq_cart(A):
    """A data-acquisition cart: two rack units on shelves, a monitor on a pole showing live traces, a neat cable loom."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("lab_white", (0.035, 0.035, 1.0), (sx * 0.32, sy * 0.24, 0.60))
            A.cyl("cable", (sx * 0.32 - 0.02, sy * 0.24, 0.05), (sx * 0.32 + 0.02, sy * 0.24, 0.05), 0.05, 14)
    for z in (0.14, 0.52, 1.09):
        A.box("lab_white", (0.70, 0.54, 0.025), (0, 0, z))
    for z in (0.155, 0.535):
        S = A.sub((0, 0.02, z))
        rack_unit(S, (0, 0, 0), mat="scr_data" if z < 0.3 else "scr_bars")
        S.box("lab_panel", (0.44, 0.30, 0.11), (0, 0, 0.20))
        for i in range(8):
            S.box("led_green" if i % 3 else "led_cyan", (0.012, 0.006, 0.012), (-0.17 + i * 0.045, -0.153, 0.20))
    A.cyl("lab_white", (0.22, 0.20, 1.10), (0.22, 0.20, 1.52), 0.016, 12)
    A.box("lab_dark", (0.58, 0.022, 0.36), (0.0, 0.17, 1.60))
    A.screen("scr_plot", (0.0, 0.157, 1.60), 0.54, 0.32)
    A.box("lab_dark", (0.16, 0.04, 0.04), (0.14, 0.19, 1.52))
    A.box("lab_dark", (0.32, 0.12, 0.012), (-0.05, -0.14, 1.108))        # keyboard
    A.tube("cable", [(-0.30, 0.28, 0.9), (-0.42, 0.34, 0.9), (-0.42, 0.34, 0.03), (-0.9, 0.5, 0.03)], 0.016, rb=0.06)
    A.tube("cable_blue", [(-0.26, 0.28, 0.6), (-0.39, 0.37, 0.6), (-0.39, 0.37, 0.03), (-0.9, 0.56, 0.03)], 0.012, rb=0.06)


def flow_bench(A, L=2.6, W=0.85, top=0.90):
    """A pressure-test rig: a white frame with a back panel of clean stainless tubing, valves and digital gauges, a
    stainless accumulator, a test article clamped in the middle, a stack light."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("lab_white", (0.05, 0.05, top + (1.25 if sy > 0 else 0.0)), (sx * (L / 2 - 0.05), sy * (W / 2 - 0.05), (top + (1.25 if sy > 0 else 0.0)) / 2))
    A.box("lab_white", (L, W, 0.04), (0, 0, top - 0.02))
    A.box("stainless", (L - 0.12, W - 0.14, 0.006), (0, -0.01, top + 0.003))
    A.box("lab_white", (L - 0.1, 0.05, 0.05), (0, W / 2 - 0.05, top + 1.225))
    A.box("lab_mid", (L - 0.14, 0.012, 1.10), (0, W / 2 - 0.05, top + 0.62))
    A.box("lab_white", (L - 0.2, W - 0.2, 0.02), (0, 0, 0.18))
    yb = W / 2 - 0.10
    # manifolds and tubing
    for z, x0, x1 in ((top + 0.95, -L / 2 + 0.25, L / 2 - 0.25), (top + 0.55, -L / 2 + 0.25, L / 2 - 0.55)):
        A.cyl("stainless", (x0, yb, z), (x1, yb, z), 0.018, 14)
        n = 5
        for i in range(n):
            x = x0 + 0.2 + (x1 - x0 - 0.4) * i / (n - 1)
            A.box("lab_face", (0.03, 0.05, 0.06), (x, yb + 0.02, z))
    for i, x in enumerate((-0.85, -0.25, 0.35)):
        A.tube("stainless", [(x, yb, top + 0.95), (x, yb, top + 0.74), (x + 0.16, yb, top + 0.74), (x + 0.16, yb, top + 0.55)], 0.010, rb=0.04)
        A.box("stainless", (0.06, 0.05, 0.05), (x, yb - 0.005, top + 0.83))                 # valve body
        A.box("accent", (0.09, 0.012, 0.018), (x, yb - 0.045, top + 0.83))                   # its handle
        gx, gz = x + 0.33, top + 0.80                                                        # digital gauge
        A.cyl("stainless", (gx, yb + 0.01, gz), (gx, yb - 0.035, gz), 0.062, 28)
        A.cyl("scr_off", (gx, yb - 0.035, gz), (gx, yb - 0.038, gz), 0.054, 28)
        for k in range(3):
            A.box(("digit_c", "digit_g", "digit")[i], (0.016, 0.004, 0.028), (gx - 0.024 + k * 0.024, yb - 0.041, gz))
        A.cyl("stainless", (gx, yb, gz - 0.06), (gx, yb, top + 0.55), 0.007, 8)
    # accumulator and a small pump skid on the table
    A.lathe("stainless", [(0, 0), (0, 0.09), (0.03, 0.11), (0.50, 0.11), (0.55, 0.07), (0.58, 0.02), (0.58, 0)], (-L / 2 + 0.33, 0.05, top + 0.006), 28)
    A.tube("stainless", [(-L / 2 + 0.33, 0.05, top + 0.58), (-L / 2 + 0.33, 0.05, top + 0.70), (-L / 2 + 0.33, yb, top + 0.70), (-L / 2 + 0.33, yb, top + 0.95)], 0.010, rb=0.05)
    A.box("lab_face", (0.30, 0.22, 0.16), (L / 2 - 0.42, 0.08, top + 0.086))
    A.cyl("lab_dark", (L / 2 - 0.42, -0.03, top + 0.09), (L / 2 - 0.42, -0.10, top + 0.09), 0.06, 20)
    A.tube("stainless", [(L / 2 - 0.42, 0.08, top + 0.166), (L / 2 - 0.42, 0.08, top + 0.36), (L / 2 - 0.42, yb, top + 0.36), (L / 2 - 0.55, yb, top + 0.55)], 0.010, rb=0.05)
    # the test article: a small flanged body between two clamps, fed by two lines
    A.lathe("stainless", [(0, 0), (0, 0.035), (0.02, 0.035), (0.02, 0.022), (0.05, 0.045), (0.13, 0.045), (0.16, 0.022), (0.16, 0.035), (0.18, 0.035), (0.18, 0)], (0.10, -0.12, top + 0.07), 24)
    for sx in (-1, 1):
        A.box("lab_dark", (0.03, 0.10, 0.07), (0.10 + sx * 0.08, -0.12, top + 0.04))
    A.tube("stainless", [(0.10, -0.12, top + 0.25), (0.10, -0.12, top + 0.40), (0.10, yb, top + 0.40), (0.10, yb, top + 0.55)], 0.008, rb=0.05)
    rack_unit(A, (-0.42, -0.02, top + 0.006), mat="scr_bars")
    monitor(A, (0.80, 0.02, top + 0.006), "scr_plot_g", w=0.48, h=0.29)
    signal_tower(A, (L / 2 - 0.05, W / 2 - 0.05, top + 1.25))


def parts_cart(A):
    """A stainless clean-room cart with a clear cover over a tray of parts."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.cyl("stainless", (sx * 0.40, sy * 0.23, 0.10), (sx * 0.40, sy * 0.23, 0.90), 0.014, 12)
            A.cyl("cable", (sx * 0.40 - 0.018, sy * 0.23, 0.05), (sx * 0.40 + 0.018, sy * 0.23, 0.05), 0.05, 14)
    for z in (0.22, 0.90):
        A.box("stainless", (0.88, 0.54, 0.02), (0, 0, z))
    A.cyl("stainless", (0.46, -0.20, 0.98), (0.46, 0.20, 0.98), 0.012, 10)
    for sy in (-1, 1):
        A.cyl("stainless", (0.42, sy * 0.20, 0.90), (0.46, sy * 0.20, 0.98), 0.012, 10)
    A.box("lab_white", (0.66, 0.40, 0.012), (-0.04, 0, 0.917))
    z = 0.923
    A.lathe("stainless", [(0, 0.03), (0, 0.075), (0.02, 0.075), (0.02, 0.05), (0.07, 0.05), (0.07, 0.03)], (-0.22, 0.0, z), 28)
    A.lathe("lab_white", [(0, 0.045), (0, 0.065), (0.012, 0.065), (0.012, 0.045)], (-0.02, 0.06, z), 28)
    A.lathe("bright", [(0, 0), (0, 0.045), (0.004, 0.047), (0.086, 0.047), (0.09, 0.045), (0.09, 0)], (0.16, -0.03, z), 28)
    for i in range(4):
        A.cyl("bright", (-0.06 + i * 0.035, -0.10, z), (-0.06 + i * 0.035, -0.10, z + 0.045), 0.008, 6)
    t = 0.004        # the cover: five thin clear panels
    w, d, h, zc = 0.72, 0.46, 0.24, 0.91 + 0.01
    A.box("clear", (w, d, t), (-0.04, 0, zc + h))
    for sy in (-1, 1):
        A.box("clear", (w, t, h), (-0.04, sy * (d / 2 - t / 2), zc + h / 2))
    for sx in (-1, 1):
        A.box("clear", (t, d - 2 * t, h), (-0.04 + sx * (w / 2 - t / 2), 0, zc + h / 2))


def control_window(A, w=4.6, h=1.7, z0=1.05):
    """A glazed control-room window set on the wall: dim monitors behind tinted glass, a door beside it."""
    A.box("win_dark", (w, 0.02, h), (0, -0.012, z0 + h / 2))
    A.box("lab_dark", (w - 0.3, 0.30, 0.03), (0, -0.19, z0 + 0.10))                     # the desk edge inside
    n = 5
    for i in range(n):
        x = -w / 2 + 0.55 + (w - 1.1) * i / (n - 1)
        A.box("lab_dark", (0.62, 0.02, 0.38), (x, -0.10, z0 + 0.42))
        A.screen(("scr_dim", "scr_dim2", "scr_dim", "scr_dim2", "scr_dim")[i], (x, -0.112, z0 + 0.42), 0.58, 0.34)
    A.box("lab_dark", (1.9, 0.02, 0.62), (0.3, -0.03, z0 + 1.22))
    A.screen("scr_dim", (0.3, -0.042, z0 + 1.22), 1.84, 0.56)
    A.box("win_glass", (w - 0.04, 0.008, h - 0.04), (0, -0.36, z0 + h / 2))
    for x in (-w / 2, w / 2):
        A.box("trim", (0.07, 0.42, h + 0.07), (x, -0.20, z0 + h / 2))
    for z in (z0, z0 + h):
        A.box("trim", (w + 0.07, 0.42, 0.07), (0, -0.20, z))
    for x in (-w / 6, w / 6):
        A.box("trim", (0.035, 0.03, h), (x, -0.37, z0 + h / 2))
    dx = w / 2 + 0.95        # the door
    A.box("lab_mid", (1.0, 0.05, 2.12), (dx, -0.03, 1.06))
    A.box("trim", (1.12, 0.07, 0.06), (dx, -0.04, 2.15))
    for s in (-1, 1):
        A.box("trim", (0.06, 0.07, 2.15), (dx + s * 0.53, -0.04, 1.075))
    A.box("win_dark", (0.22, 0.012, 0.70), (dx + 0.26, -0.058, 1.55))
    A.box("bright", (0.03, 0.05, 0.14), (dx - 0.38, -0.07, 1.05))
    A.box("lamp_green", (0.16, 0.03, 0.05), (dx, -0.06, 2.28))


def cable_tray(P, a, b, width=0.36, n=6, hang=None):
    """A ladder tray from a to b (level) with a neat row of cables; hang = direction to the wall for the brackets."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    s = Vector((-d.y, d.x, 0.0))
    for k in (-1, 1):
        P.beam("bright", a + s * k * width / 2, b + s * k * width / 2, 0.02, 0.07)
    L = (b - a).length
    m = int(L / 0.6)
    for i in range(m + 1):
        c = a + d * (L * i / m)
        P.beam("bright", c - s * width / 2, c + s * width / 2, 0.025, 0.012)
        if hang is not None and i % 5 == 0:
            P.beam("trim", c - Vector((0, 0, 0.05)), c + Vector(hang) - Vector((0, 0, 0.05)), 0.04, 0.03)
    for i in range(n):
        o = s * (-width / 2 + 0.05 + (width - 0.1) * i / (n - 1)) + Vector((0, 0, 0.028))
        P.cyl(("cable", "cable", "cable_blue", "cable", "cable_gray", "cable")[i % 6], a + o, b + o, 0.016 if i % 2 else 0.020, 8)


# ----------------------------------------------------------------------------- the whole dressing


def dress_lab(col, M, room, bench, bench_top, back=True):
    """Put the lab's equipment in the room (`room` = X0, X1, Y0, Y1, H; `bench` = the x, y of the subject bench).
    Returns {"objs", "screens"}."""
    X0, X1, Y0, Y1, H = room
    lab = Lab(col, M)
    P = lab.P
    yw = Y1 - 0.45
    # back wall, left to right: control room, a row of racks, a test bench, the pressure rig, more racks, a bench
    control_window(lab.at((-11.6, Y1, 0)))
    for i in range(5):
        rack(lab.at((-6.9 + i * 0.62, yw, 0)), seed=11 + i, tower=(i == 1), scr=("scr_data", "scr_bars", "scr_plot", None, "scr_data")[i])
    B = lab.at((-2.2, yw + 0.03, 0))
    t = lab_bench(B, L=2.6)
    scope(B, (-0.95, 0.05, t), "scr_scope_g")
    scope(B, (-0.50, 0.05, t), "scr_scope_c")
    psu(B, (-0.10, 0.02, t))
    monitor(B, (0.50, 0.08, t), "scr_plot")
    rack_unit(B, (-0.55, 0.26, t + 0.631), mat="scr_bars")
    readout_box(B, (0.25, 0.28, t + 0.631))
    signal_tower(B, (1.2, 0.34, t + 0.63))
    B.box("lab_dark", (1.66, 0.03, 0.96), (0.1, 0.385, 2.45))             # a wall display over the bench
    B.screen("scr_plot_g", (0.1, 0.367, 2.45), 1.60, 0.90)
    flow_bench(lab.at((1.75, yw + 0.02, 0)))
    for i in range(3):
        rack(lab.at((5.3 + i * 0.62, yw, 0)), seed=31 + i, tower=(i == 2), scr=("scr_plot", None, "scr_data")[i])
    B = lab.at((9.0, yw + 0.03, 0))
    t = lab_bench(B, L=2.4)
    monitor(B, (-0.6, 0.08, t), "scr_data")
    monitor(B, (0.05, 0.08, t), "scr_plot_g")
    scope(B, (0.75, 0.05, t), "scr_scope_c")
    parts_cart(lab.at((11.6, 6.3, 0), -25))
    # right wall: racks facing into the room
    for i in range(3):
        rack(lab.at((X1 - 0.45, 1.6 + i * 0.62, 0), -90), seed=51 + i, scr=("scr_bars", "scr_data", None)[i])
    # by the stand: the data cart, its cables running to the stand under a floor cover
    daq_cart(lab.at((4.9, -1.7, 0), 12))
    # the second bench, right behind the subject bench, with running gear
    B = lab.at((bench[0], bench[1] + 1.50, 0))
    t = lab_bench(B, L=2.8, W=0.80, top=bench_top, riser=False)
    rack_unit(B, (-0.95, 0.05, t))
    scope(B, (-0.33, 0.06, t), "scr_scope_g")
    psu(B, (0.16, 0.06, t), "digit")
    monitor(B, (0.72, 0.12, t), "scr_plot", w=0.50, h=0.30)
    clamp_stand(B, (1.20, 0.05, t))
    # on the subject bench itself, at its ends: a torque tool and a small readout, laid neatly
    S = lab.at((bench[0], bench[1], bench_top))
    torque_tool(S, (1.20, 0.05, 0), 4)
    readout_box(S, (-1.20, 0.26, 0), "digit_c", yaw=-12)
    # cable trays along the back and right walls, with drops to the racks
    zt = 4.35
    cable_tray(P, (X0 + 1.0, Y1 - 0.34, zt), (X1 - 0.6, Y1 - 0.34, zt), hang=(0, 0.34, 0))
    cable_tray(P, (X1 - 0.34, -9.0, zt), (X1 - 0.34, Y1 - 0.7, zt), hang=(0.34, 0, 0))
    for x in [-6.9 + i * 0.62 for i in range(5)] + [5.3 + i * 0.62 for i in range(3)]:
        P.cyl("cable", (x, Y1 - 0.30, 2.06), (x, Y1 - 0.30, zt), 0.030, 10)
    for y in [1.6 + i * 0.62 for i in range(3)]:
        P.cyl("cable", (X1 - 0.30, y, 2.06), (X1 - 0.30, y, zt), 0.030, 10)
    objs = lab.finish()
    return {"objs": objs, "screens": lab.screens}
