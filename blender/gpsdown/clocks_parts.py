"""GPS Down (video 17, photoreal remake), set BENCH: the clocks and time instruments (the room is in clocks.py)."""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import e2f
import engine_lab as elab
import engine_parts as ep
from engine_parts import PI, Parts

Y = (0, -1, 0)                       # the lathe axis of anything on a front panel (points out of the front)


# ----------------------------------------------------------------------------- materials


def glow_mat(name, base, color, strength=3.0, value=0.0, rough=0.3):
    """A lamp or legend: `base` when dark, plus emission `strength` x the Value node "glow"."""
    mat, nd, bsdf = e2f.material(name, Roughness=rough, **{"Base Color": e2f.rgba(*base), "Emission Color": e2f.rgba(*color)})
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", ep._value(nd, "glow", value), strength))
    return mat


def mat_seg(name, color, strength=1.25):
    mat, sock = e2f.mat_emission(name, color, 1.0)
    nd = e2f.Nodes(mat.node_tree)
    nd.set(sock.node, "Strength", nd.math("MULTIPLY", ep._value(nd, "power", 1.0), strength))
    return mat


def mat_blink(name="blink", strength=6.0):
    """Rack lamps: every lamp (mesh island) flickers on its own as the Value node "phase" runs (1 = one new pattern)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.3, **{"Base Color": e2f.gray(0.02)})
    isl = nd.new("ShaderNodeNewGeometry").outputs["Random Per Island"]
    ph = ep._value(nd, "phase", 0.0)
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    c = nd.new("ShaderNodeCombineXYZ")
    nd.set(c, "X", nd.math("MULTIPLY", isl, 977.0))
    nd.set(c, "Y", nd.math("FLOOR", nd.math("ADD", ph, nd.math("MULTIPLY", isl, 7.0))))
    nd.l.new(c.outputs[0], wn.inputs["Vector"])
    steady = nd.math("GREATER_THAN", nd.math("FRACT", nd.math("MULTIPLY", isl, 53.0)), 0.62)
    on = nd.math("MAXIMUM", steady, nd.math("GREATER_THAN", wn.outputs["Value"], 0.42))
    amber = nd.math("GREATER_THAN", nd.math("FRACT", nd.math("MULTIPLY", isl, 191.0)), 0.86)
    col = nd.mix(amber, e2f.rgba(0.08, 1.0, 0.30), e2f.rgba(1.0, 0.42, 0.04))
    nd.set(bsdf, "Emission Color", col)
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("ADD", nd.math("MULTIPLY", on, 0.97), 0.03), strength))
    return mat


def mat_swept(name="swept", n=30, color=(0.05, 0.42, 1.0), strength=2.4, value=0.0):
    """The day dial's lamps: lamp k of n (clockwise from the top) is lit once the Value node "swept" (0..1) has passed it."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.25, **{"Base Color": e2f.rgba(0.05, 0.08, 0.11), "Emission Color": e2f.rgba(*color)})
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    a = nd.math("DIVIDE", nd.math("ARCTAN2", sep.outputs["X"], sep.outputs["Z"]), 2 * PI)
    k = nd.math("FLOOR", nd.math("MULTIPLY", nd.math("FRACT", nd.math("ADD", a, 1.0)), float(n)))     # lamps sit mid-cell
    f = nd.math("DIVIDE", nd.math("ADD", k, 0.5), float(n))
    on = nd.math("SUBTRACT", ep._value(nd, "swept", value), f)
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", on, 200.0, clamp=True), strength))
    return mat


def mat_enamel(name, color, rough=0.42, grain=900.0, bump=0.10, coat=0.0):
    """Powder-coated or wrinkle-finished instrument metal: fine texture, a little handling wear in the gloss."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": coat, "Coat Roughness": 0.15})
    co = e2f.object_coords(nd)
    big = nd.noise(9.0, 5.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", big, 0.45), e2f.rgba(*color), e2f.rgba(*(c * 0.72 for c in color))))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough - 0.08, nd.math("MULTIPLY", nd.noise(24.0, 6.0, 0.65, co), 0.20)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(grain, 2.0, 0.5, co), strength=bump, distance=0.0006))
    return mat


def mat_brushed(name, color=(0.60, 0.60, 0.61), rough=0.26, axis="X", scale=1500.0):
    """Brushed sheet metal, the grain running along `axis`."""
    mat, nd, bsdf = e2f.material(name, Metallic=1.0)
    mp = nd.new("ShaderNodeMapping")
    nd.l.new(e2f.object_coords(nd), mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = tuple(0.012 if a == axis else 1.0 for a in "XYZ")
    g = nd.noise(scale, 3.0, 0.6, mp.outputs["Vector"])
    big = nd.noise(14.0, 5.0, 0.6, e2f.object_coords(nd))
    nd.set(bsdf, "Base Color", nd.mix(g, e2f.rgba(*(c * 0.80 for c in color)), e2f.rgba(*color)))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough - 0.06, nd.math("ADD", nd.math("MULTIPLY", g, 0.14), nd.math("MULTIPLY", big, 0.10))))
    nd.set(bsdf, "Normal", nd.bump(g, strength=0.06, distance=0.0003))
    return mat


def mat_perf(name="perf", cell=0.0075):
    """A perforated steel front: round holes in a staggered grid (drawn, not cut)."""
    mat, nd, bsdf = e2f.material(name)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    row = nd.math("DIVIDE", sep.outputs["Z"], cell * 0.866)
    odd = nd.math("MULTIPLY", nd.math("FLOORED_MODULO", nd.math("FLOOR", row), 2.0), 0.5)
    fx = nd.math("SUBTRACT", nd.math("FRACT", nd.math("ADD", nd.math("DIVIDE", sep.outputs["X"], cell), odd)), 0.5)
    fz = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("FRACT", row), 0.5), 0.866)
    r = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", fx, fx), nd.math("MULTIPLY", fz, fz)))
    hole = nd.math("LESS_THAN", r, 0.33)
    nd.set(bsdf, "Base Color", nd.mix(hole, e2f.gray(0.055), e2f.gray(0.003)))
    nd.set(bsdf, "Metallic", nd.mixf(hole, 0.5, 0.0))
    nd.set(bsdf, "Roughness", nd.mixf(hole, 0.36, 0.95))
    return mat


def mat_pcb(name="pcb", color=(0.008, 0.062, 0.030)):
    """Green solder mask over a woven board."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.30, **{"Coat Weight": 0.5, "Coat Roughness": 0.12})
    co = e2f.object_coords(nd)
    n = nd.noise(60.0, 4.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.mix(n, e2f.rgba(*color), e2f.rgba(*(c * 0.62 for c in color))))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(2600.0, 1.0, 0.5, co), strength=0.05, distance=0.0002))
    return mat


def mat_pane(name="pane"):
    """Flat instrument glass: see-through with a reflection, no refraction (cheap, and light passes)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    fr = nd.new("ShaderNodeFresnel", inputs={"IOR": 1.35})
    tr = nd.new("ShaderNodeBsdfTransparent", inputs={"Color": e2f.rgba(0.96, 0.98, 0.98)})
    gl = nd.new("ShaderNodeBsdfAnisotropic", inputs={"Roughness": 0.03, "Color": e2f.gray(0.9)})
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(fr.outputs[0], mx.inputs[0])
    nd.l.new(tr.outputs[0], mx.inputs[1])
    nd.l.new(gl.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], ep._output(nd).inputs["Surface"])
    return mat


def mat_pulse(name="pulse", color=(1.0, 0.62, 0.20), strength=7.0, length=0.105):
    """The light pulse's soft body: brightest along its middle and at its head, fading to nothing at the tail (-X)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    t = nd.math("ADD", nd.math("DIVIDE", sep.outputs["X"], length), 1.0, clamp=True)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    f = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 2.5)
    a = nd.math("MULTIPLY", f, nd.math("POWER", t, 2.0))
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color)})
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", a, ep._value(nd, "power", 1.0)), strength))
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], add.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], ep._output(nd).inputs["Surface"])
    return mat


GOLD, GREEN = (1.0, 0.50, 0.08), (0.06, 1.0, 0.24)


def part_materials():
    return {
        "putty": mat_enamel("putty", (0.36, 0.35, 0.31), rough=0.45),
        "case": mat_enamel("case", (0.085, 0.10, 0.115), rough=0.45),
        "wrinkle": mat_enamel("wrinkle", (0.030, 0.036, 0.040), rough=0.46, grain=1500.0, bump=0.55),
        "ivory": mat_enamel("ivory", (0.62, 0.57, 0.46), rough=0.42, bump=0.03),
        "face_white": mat_enamel("face_white", (0.66, 0.64, 0.58), rough=0.45, bump=0.02),
        "ink": e2f.mat_plain("ink", (0.010, 0.010, 0.012), rough=0.5),
        "ink_soft": e2f.mat_plain("ink_soft", (0.10, 0.10, 0.10), rough=0.5),
        "cream": e2f.mat_plain("cream", (0.70, 0.66, 0.54), rough=0.5),
        "plate": e2f.mat_plain("plate", (0.012, 0.012, 0.014), rough=0.32, metallic=0.2),
        "cavity": e2f.mat_plain("cavity", (0.006, 0.006, 0.007), rough=0.9),
        "brass": e2f.mat_metal("brass", (0.62, 0.43, 0.17), rough=0.24, aniso=0.0),
        "chrome": e2f.mat_metal("chrome", (0.74, 0.74, 0.75), rough=0.10, aniso=0.0),
        "brushed": mat_brushed("brushed"),
        "brushed_z": mat_brushed("brushed_z", (0.52, 0.52, 0.53), 0.30, "Z"),
        "ruler": mat_brushed("ruler", (0.66, 0.66, 0.67), 0.27, "X", 2200.0),
        "can": e2f.mat_metal("can", (0.70, 0.69, 0.67), rough=0.19, aniso=0.0),
        "blued": e2f.mat_plain("blued", (0.012, 0.030, 0.11), rough=0.22, metallic=0.7),
        "red_hand": e2f.mat_plain("red_hand", (0.50, 0.025, 0.012), rough=0.35),
        "pane": mat_pane(),
        "pcb": mat_pcb(),
        "pcb_dark": mat_pcb("pcb_dark", (0.010, 0.045, 0.075)),
        "trace": e2f.mat_plain("trace", (0.05, 0.27, 0.115), rough=0.30, **{"Coat Weight": 0.5}),
        "gold_pad": e2f.mat_metal("gold_pad", (0.80, 0.56, 0.22), rough=0.24, aniso=0.0),
        "solder": e2f.mat_metal("solder", (0.62, 0.62, 0.63), rough=0.30, aniso=0.0),
        "ic": e2f.mat_plain("ic", (0.014, 0.014, 0.015), rough=0.55),
        "ceramic": e2f.mat_plain("ceramic", (0.33, 0.21, 0.11), rough=0.45),
        "tantalum": e2f.mat_plain("tantalum", (0.55, 0.27, 0.02), rough=0.4),
        "anod": mat_enamel("anod", (0.020, 0.022, 0.026), rough=0.34, bump=0.04),
        "perf": mat_perf(),
        "seg_off": e2f.mat_plain("seg_off", (0.022, 0.014, 0.010), rough=0.4),
        "seg_amber": mat_seg("seg_amber", (1.0, 0.36, 0.03)),
        "seg_green": mat_seg("seg_green", (0.10, 1.0, 0.36)),
        "blink": mat_blink(),
        "swept": mat_swept(),
        "beam_glass": e2f.mat_plain("beam_glass", (0.02, 0.02, 0.03), rough=0.05, **{"Coat Weight": 1.0}),
        "pulse": mat_pulse(),
        "pulse_core": mat_seg("pulse_core", (1.0, 0.93, 0.78), 14.0),
    }


# ----------------------------------------------------------------------------- building helpers


class Kit:
    """One model: a root empty (at loc, turned by yaw), a leaning body under it, and a Parts builder in local axes
    (x right, -y out of the front, z up)."""

    def __init__(self, name, col, M, loc=(0, 0, 0), yaw=0.0, tilt=0.0, parent=None, scale=1.0):
        self.name, self.M = name, M
        self.col = col or e2f.collection(name)
        self.root = e2f.empty(name, loc, self.col)
        self.root.rotation_euler = (math.radians(tilt), 0, math.radians(yaw))
        self.root.scale = (scale,) * 3
        if parent is not None:
            self.root.parent = parent
        self.P = Parts()
        self.n = 0

    def text(self, body, cap, loc, key="ink", flat=False, spin=0.0, align="CENTER"):
        """Print: capital height `cap`, centered on loc; faces -Y, or up (+Z) with flat=True. spin: degrees clockwise."""
        self.n += 1
        size = cap / 0.516                                      # measured: a capital is .516 of the letter size
        o = e2f.text(f"{self.name}_t{self.n}", body, size, (0, 0, 0), 0, self.col, self.M[key], extrude=0.00006, align=align)
        o.data.bevel_depth = 0.0
        o.data.offset_y = -cap / 2
        o.rotation_euler = (0 if flat else PI / 2, 0, 0) if not spin else ((0, 0, -math.radians(spin)) if flat else (PI / 2, math.radians(spin), 0))
        o.location = loc
        o.parent = self.root
        return o

    def rects(self, key, rings, cap0=True, cap1=True, seg=6, axis="Y"):
        """A skin through rounded rectangles [(w, h, corner r, depth[, cx, cz]), ...]: depth along Y (width x, height z)
        or, with axis="Z", up (width x, height y). Bezels, cans, plates and housings are all this."""
        bm = self.P.bm(key)
        loops = []
        for ring in rings:
            w, h, r, d = ring[:4]
            cx, cz = ring[4:6] if len(ring) > 4 else (0.0, 0.0)
            r = max(1e-5, min(r, w / 2 - 1e-6, h / 2 - 1e-6))
            pts = []
            for q, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                for k in range(seg + 1):
                    t = PI / 2 * (q + k / seg)
                    pts.append((cx + sx * (w / 2 - r) + r * math.cos(t), cz + sz * (h / 2 - r) + r * math.sin(t)))
            loops.append([bm.verts.new((x, d, z) if axis == "Y" else (x, z, d)) for x, z in pts])
        n = len(loops[0])
        for a, b in zip(loops, loops[1:]):
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        if cap0:
            bm.faces.new(loops[0])
        if cap1:
            bm.faces.new(loops[-1])

    def slab(self, key, w, h, y0, y1, r=0.003, e=0.001, cx=0.0, cz=0.0, axis="Y"):
        """A rounded plate from depth y0 (its front) to y1, with an eased front edge."""
        s = 1 if y1 > y0 else -1
        self.rects(key, [(w - 2 * e, h - 2 * e, r, y0, cx, cz), (w - 0.6 * e, h - 0.6 * e, r, y0 + s * e * 0.3, cx, cz), (w, h, r, y0 + s * e, cx, cz), (w, h, r, y1, cx, cz)], axis=axis)

    def screw(self, x, z, r=0.004, y=0.0, key="bolt", a=0.4):
        self.P.lathe(key, [(-0.0005, 0), (-0.0005, r), (r * 0.25, r), (r * 0.5, r * 0.72), (r * 0.5, 0)], (x, y, z), Y, 24)
        self.P.box("cavity", (r * 1.5, 0.0004, r * 0.24), (x, y - r * 0.5 - 0.0001, z), rot=(0, a, 0))

    def knob(self, x, z, r=0.012, y=0.0, h=None, key="plate", mark=0.6):
        h = h or r * 1.1
        P = self.P
        P.lathe("bright", [(0, 0), (0, r * 1.25), (0.0012, r * 1.22), (0.0012, 0)], (x, y, z), Y, 40)
        prof = [(0.001, 0), (0.001, r), (h * 0.85, r * 0.94), (h, r * 0.80), (h, 0)]
        P.lathe(key, prof, (x, y, z), Y, 40)
        for k in range(20):
            t = 2 * PI * k / 20
            P.box(key, (r * 0.13, h * 0.75, r * 0.10), (x + math.sin(t) * r * 0.99, y - h * 0.42, z + math.cos(t) * r * 0.99), rot=(0, t, 0))
        P.box("cream", (r * 0.12, 0.0003, r * 0.55), (x + math.sin(mark) * r * 0.45, y - h - 0.0002, z + math.cos(mark) * r * 0.45), rot=(0, mark, 0))

    def bnc(self, x, z, y=0.0, s=1.0):
        P = self.P
        P.lathe("solder", [(0, 0), (0, 0.0085 * s), (0.002 * s, 0.0085 * s), (0.002 * s, 0)], (x, y, z), Y, 6)
        P.lathe("chrome", [(0.002 * s, 0), (0.002 * s, 0.0058 * s), (0.013 * s, 0.0058 * s), (0.0135 * s, 0.0052 * s), (0.0135 * s, 0.0040 * s), (0.004 * s, 0.0040 * s), (0.004 * s, 0)], (x, y, z), Y, 28)
        P.cyl("gold_pad", (x, y - 0.004 * s, z), (x, y - 0.011 * s, z), 0.0010 * s, 10)

    def handle(self, x, z0, z1, y=0.0, out=0.035, r=0.005):
        self.P.sweep("bright", ep.fillet([(x, y, z0), (x, y - out, z0), (x, y - out, z1), (x, y, z1)], 0.012, 6), r, 14)
        for z in (z0, z1):
            self.P.lathe("bright", [(0, 0), (0, r * 1.7), (0.003, r * 1.7), (0.003, 0)], (x, y, z), Y, 20)

    def led(self, x, z, key, r=0.003, y=0.0):
        self.P.lathe("chrome", [(0, r), (0, r * 1.45), (0.0012, r * 1.35), (0.0012, r)], (x, y, z), Y, 20)
        self.P.lathe(key, [(0, 0), (0, r), (0.0015, r * 0.9), (0.0026, r * 0.5), (0.0029, 0)], (x, y, z), Y, 16)

    def child(self, name, loc=(0, 0, 0)):
        e = e2f.empty(f"{self.name}_{name}", loc, self.col)
        e.parent = self.root
        return e

    def sub(self, name, loc=(0, 0, 0), yaw=0.0, tilt=0.0, scale=1.0):
        return Kit(f"{self.name}_{name}", self.col, self.M, loc, yaw, tilt, self.root, scale)

    def finish(self, bevel=None):
        return self.P.finish(self.name, self.col, self.M, self.root, bevel=bevel)


def own(M, key, name):
    """A copy of a material for one model, so its Value nodes are keyed on their own."""
    m = M[key].copy()
    m.name = name
    return m


def _keys(sock, pts, constant=False):
    for f, v in pts:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
    if constant:
        import seq
        for fc in seq.fcurves(sock.id_data):
            if sock.node.name in fc.data_path:
                for k in fc.keyframe_points:
                    k.interpolation = "CONSTANT"


def node(mat, name):
    return mat.node_tree.nodes[name].outputs[0]


# ----------------------------------------------------------------------------- seven-segment displays

SEGS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "", "E": "afged"}
DW, PITCH, COLON = 0.54, 0.80, 0.36           # digit width and spacing, in digit heights


def _segment(bm, x, z, h, which, y):
    w, t, g, sl = DW * h, 0.105 * h, 0.012 * h, 0.10
    a, b = (h - t) / 2, w - t

    def poly(cx, cz, L, vert):
        k = t / 2
        p = [(-L / 2 + g, 0), (-L / 2 + g + k, k), (L / 2 - g - k, k), (L / 2 - g, 0), (L / 2 - g - k, -k), (-L / 2 + g + k, -k)]
        q = [(cx + v, cz + u) if vert else (cx + u, cz + v) for u, v in p]
        bm.faces.new([bm.verts.new((x + u + sl * (v - h / 2), y, z + v)) for u, v in (reversed(q) if vert else q)])

    c = w / 2
    spec = {"a": (c, h - t / 2, b, False), "g": (c, h / 2, b, False), "d": (c, t / 2, b, False), "f": (t / 2, h / 2 + a / 2, a, True), "b": (w - t / 2, h / 2 + a / 2, a, True),
            "e": (t / 2, h / 2 - a / 2, a, True), "c": (w - t / 2, h / 2 - a / 2, a, True)}
    for s in which:
        poly(*spec[s])


def _dot(bm, x, z, r, y):
    bm.faces.new([bm.verts.new((x + r * math.cos(2 * PI * k / 14), y, z + r * math.sin(2 * PI * k / 14))) for k in range(14)])


def _width(cells, h):
    return sum(COLON if c == ":" else PITCH for c, _ in cells) * h - (PITCH - DW) * h


def _cells(s):
    out = []
    for ch in s:
        if ch == ".":
            out[-1] = (out[-1][0], True)
        else:
            out.append((ch, False))
    return out


def _seg_mesh(D, s, name, key, y, ghost=False):
    """Right-aligned in the display's cells, so digits that stay keep their place."""
    h = D["h"]
    cells = _cells(s)
    bm = bmesh.new()
    x = D["x1"] - _width(cells, h)
    for ch, dp in cells:
        if ch == ":":
            for v in (0.30, 0.70):
                _dot(bm, x + 0.05 * h, D["z"] - h / 2 + v * h, 0.055 * h, y)
            x += COLON * h
            continue
        _segment(bm, x, D["z"] - h / 2, h, SEGS["8" if ghost else ch], y)
        if dp or ghost:
            _dot(bm, x + (DW + 0.105) * h, D["z"] - h / 2 + 0.05 * h, 0.055 * h, y)
        x += PITCH * h
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(D["mats"][key])
    o = e2f.link(bpy.data.objects.new(name, me), D["col"])
    o.parent = D["root"]
    return o


def display(kit, tag, text, mask, h, loc, key="seg_amber", pad=0.35):
    """A seven-segment window centered on loc (its front plane at loc y). `mask` = the widest text it holds ("8.888888").
    -> D for set_text / text_steps; D["mat"] has the Value node "power" (brightness; the display's own material)."""
    x, y, z = loc
    w = _width(_cells(mask), h)
    kit.rects("plate", [(w + 2 * pad * h + 0.010, h * (1 + 2 * pad) + 0.010, 0.004, y + 0.001, x, z), (w + 2 * pad * h + 0.008, h * (1 + 2 * pad) + 0.008, 0.004, y - 0.0025, x, z),
                        (w + 2 * pad * h, h * (1 + 2 * pad), 0.003, y - 0.0025, x, z), (w + 2 * pad * h, h * (1 + 2 * pad), 0.003, y, x, z)], cap0=False, cap1=False)
    kit.P.box("scr_off", (w + 2 * pad * h, 0.0010, h * (1 + 2 * pad)), (x, y - 0.0002, z))
    mat = own(kit.M, key, f"{kit.name}_{tag}_{key}")
    D = {"name": f"{kit.name}_{tag}", "h": h, "x1": x + w / 2, "z": z, "y": y, "col": kit.col, "root": kit.root, "mat": mat, "mats": {"lit": mat, "off": kit.M["seg_off"]}, "w": w}
    _seg_mesh(D, mask, D["name"] + "_ghost", "off", y - 0.0009, ghost=True)
    D["lit"] = _seg_mesh(D, text, D["name"] + "_lit", "lit", y - 0.0012)
    return D


def set_text(D, text):
    """Show `text` (digits, ".", ":", "-", space, E) from the start."""
    old = D["lit"]
    D["lit"] = _seg_mesh(D, text, D["name"] + "_lit", "lit", D["y"] - 0.0012)
    bpy.data.objects.remove(old, do_unlink=True)


def text_steps(D, steps):
    """steps = [(frame, text), ...]: each text shows from its frame on (the first one from the start). Call it once per display."""
    D["lit"].hide_render = D["lit"].hide_viewport = True
    out = []
    for i, (f, s) in enumerate(steps):
        o = _seg_mesh(D, s, f"{D['name']}_s{i}", "lit", D["y"] - 0.0012)
        e2f.visible(o, f if i else None, steps[i + 1][0] if i + 1 < len(steps) else None)
        out.append(o)
    return out


# ----------------------------------------------------------------------------- the lab atomic clock and the clock module


def _porthole(kit, x, z, r, mat_key, y=0.0):
    """A round window with a glowing glass cell behind it (the part that makes it an atomic clock)."""
    P = kit.P
    P.lathe("chrome", [(-0.001, r), (-0.001, r * 1.28), (0.003, r * 1.24), (0.0045, r * 1.12), (0.0040, r * 1.0)], (x, y, z), Y, 56)
    P.lathe("cavity", [(0.0004, 0), (0.0004, r * 1.05), (0.0, r * 1.05), (0.0, 0)], (x, y, z), Y, 40)
    P.lathe(mat_key, [(0.0008, 0), (0.0008, r * 0.50), (0.0016, r * 0.46), (0.0020, 0)], (x, y, z), Y, 40)
    P.torus("brass", (x, y - 0.0012, z), Y, r * 0.62, r * 0.045, 40, 8)
    P.torus("brass", (x, y - 0.0012, z), Y, r * 0.82, r * 0.030, 40, 8)
    for k in range(3):
        t = 2 * PI * k / 3
        P.box("brass", (r * 0.07, 0.0012, r * 0.42), (x + math.sin(t) * r * 0.74, y - 0.0012, z + math.cos(t) * r * 0.74), rot=(0, t, 0))
    P.lathe("pane", [(0.0036, 0), (0.0036, r)], (x, y, z), Y, 40, closed=False)


def _legend_plate(kit, body, cap, x, z, y=0.0, w=None, h=None, screws=True):
    w = w or cap * (0.98 * len(body) + 2.2)
    h = h or cap * 2.1
    kit.slab("brass", w, h, y - 0.0012, y + 0.0005, r=0.002, e=0.0003, cx=x, cz=z)
    kit.slab("plate", w - 0.0016, h - 0.0016, y - 0.0016, y - 0.0008, r=0.0015, e=0.0001, cx=x, cz=z)
    kit.text(body, cap, (x, y - 0.00172, z), "cream")
    if screws:
        for s in (-1, 1):
            kit.screw(x + s * (w / 2 - h * 0.18), z, h * 0.10, y - 0.0016, "brass", 0.5 * s)


def build_atomic(name, col, M, loc=(0, 0, 0), yaw=0.0, time="10:24:36", glow=1.0):
    """The lab atomic clock, .45 w x .52 d x .236 h: front at y -.26. -> {"root", "display", "glow_mat"}"""
    M = dict(M)
    M["cell"] = glow_mat(name + "_cell", (0.20, 0.10, 0.03), (1.0, 0.27, 0.02), 0.95, glow)
    M["ok"] = glow_mat(name + "_ok", (0.01, 0.06, 0.02), GREEN, 5.0, 1.0)
    k = Kit(name, col, M, loc, yaw)
    P, f, zc, w, h = k.P, -0.26, 0.127, 0.45, 0.215
    k.rects("case", [(w - 0.012, h - 0.008, 0.006, f + 0.006, 0, zc), (w - 0.012, h - 0.008, 0.006, 0.26, 0, zc)])
    k.slab("putty", w, h, f, f + 0.010, r=0.005, e=0.0015, cz=zc)
    for s in (-1, 1):
        k.handle(s * (w / 2 - 0.018), zc - 0.070, zc + 0.070, f, 0.040, 0.0058)
        for z in (-1, 1):
            k.screw(s * (w / 2 - 0.018), zc + z * 0.094, 0.0045, f, "bolt", 0.3 + s + z * 0.7)
        for i in range(16):              # louvers in the sides
            P.box("cavity", (0.0006, 0.007, 0.120), (s * (w / 2 - 0.0059), -0.15 + i * 0.020, zc))
        for y in (-0.21, 0.21):
            P.cyl("rubber", (s * 0.18, y, 0.0), (s * 0.18, y, 0.022), 0.014, 20)
    D = display(k, "time", time, "88:88:88", 0.034, (-0.045, f, zc + 0.045), "seg_green")
    _porthole(k, 0.140, zc + 0.043, 0.030, "cell", f)
    _legend_plate(k, "ATOMIC CLOCK", 0.0095, -0.085, zc - 0.022, f)
    for i in range(4):
        k.bnc(-0.150 + i * 0.036, zc - 0.066, f, 1.05)
    for i in range(3):
        k.led(0.022 + i * 0.018, zc - 0.022, "ok", 0.0030, f)
    k.knob(0.112, zc - 0.056, 0.0135, f)
    k.P.lathe("chrome", [(0, 0), (0, 0.011), (0.004, 0.010), (0.004, 0)], (0.160, f, zc - 0.056), Y, 32)      # key lock
    P.box("cavity", (0.0022, 0.0006, 0.010), (0.160, f - 0.0043, zc - 0.056))
    for x, z in ((0.012, -0.066), (0.050, -0.066)):                                                            # two rocker switches
        k.slab("plate", 0.020, 0.028, f - 0.003, f, r=0.002, e=0.0008, cx=x, cz=zc + z)
        P.box("wrinkle", (0.014, 0.004, 0.011), (x, f - 0.0035, zc + z + 0.005), rot=(0.18, 0, 0))
        P.box("wrinkle", (0.014, 0.004, 0.011), (x, f - 0.0035, zc + z - 0.005), rot=(-0.18, 0, 0))
    P.sweep("cable", ep.fillet([(-0.150, f - 0.012, zc - 0.066), (-0.150, f - 0.070, zc - 0.066), (-0.165, f - 0.075, 0.004), (-0.42, f + 0.05, 0.004), (-0.60, f + 0.45, 0.004)], 0.04, 8), 0.0028, 10)
    P.cyl("chrome", (-0.150, f - 0.008, zc - 0.066), (-0.150, f - 0.030, zc - 0.066), 0.0072, 20)
    k.finish()
    return {"root": k.root, "display": D, "glow_mat": M["cell"], "col": k.col}


def build_module(name, col, M, loc=(0, 0, 0), yaw=0.0, color=GOLD, plate="ATOMIC CLOCK", glow=0.0, parent=None, time="10:24:36", seg="seg_amber"):
    """A 3U rack clock module, .444 w x .46 d x .131 h: front plane at y 0, body behind it, z centered on 0."""
    M = dict(M)
    M["rim"] = glow_mat(name + "_rim", tuple(c * 0.06 for c in color), color, 3.4, glow)
    M["cell"] = glow_mat(name + "_cell", tuple(c * 0.10 for c in color), color, 1.15, glow)
    k = Kit(name, col, M, loc, yaw, parent=parent)
    P = k.P
    k.rects("brushed_z", [(0.430, 0.122, 0.003, 0.006), (0.430, 0.122, 0.003, 0.46)])
    k.slab("anod", 0.482, 0.131, 0.0, 0.008, r=0.003, e=0.0012)
    # the light line around the face
    k.rects("rim", [(0.424, 0.112, 0.008, -0.0002), (0.424, 0.112, 0.008, -0.0014), (0.416, 0.104, 0.006, -0.0014), (0.416, 0.104, 0.006, -0.0002)], cap0=False, cap1=False)
    _porthole(k, -0.150, 0.0, 0.032, "cell")
    D = display(k, "time", time, "88:88:88", 0.028, (0.045, 0.0, 0.020), seg)
    _legend_plate(k, plate, 0.0095, 0.045, -0.029)
    for i in range(3):
        k.led(0.168, 0.026 - i * 0.026, "cell", 0.0036)
    for s in (-1, 1):
        k.handle(s * 0.222, -0.042, 0.042, 0.0, 0.034, 0.0048)
        for z in (-0.054, 0.054):
            k.screw(s * 0.231, z, 0.0040, 0.0, "bolt", s + z * 9)
        P.box("bright", (0.007, 0.46, 0.034), (s * 0.2195, 0.235, 0.0))                   # its slide rails
    k.finish()
    li = e2f.area_light(name + "_light", (0, -0.10, 0), (0, 0.0, 0), (0.44, 0.12), 0.0, color, k.col)
    li.data["full"] = 1.0
    li.parent = k.root
    li.visible_camera = False
    li.visible_glossy = False
    S = {"root": k.root, "display": D, "mats": [M["rim"], M["cell"]], "light": li, "light_full": 0.9}
    set_glow(S, glow)
    return S


def set_glow(S, v):
    for m in S["mats"]:
        node(m, "glow").default_value = v
    S["light"].data.energy = S["light_full"] * v


def key_glow(S, pts):
    """The module's light line, cell and lamps, and the light it throws on its neighbors: [(frame, 0..1), ...]."""
    for m in S["mats"]:
        _keys(node(m, "glow"), pts)
    for f, v in pts:
        e2f.key(S["light"].data, "energy", f, S["light_full"] * v)


# ----------------------------------------------------------------------------- the server racks

U = 0.04445
SLIDE_OUT = 0.34


def _server(k, x0, z, n, kind, rnd):
    """One unit, n rack units high, bottom at z, its face at y 0."""
    P, h, w = k.P, n * U, 0.482
    zc = z + h / 2
    P.box("case", (0.434, 0.70, h - 0.003), (x0, 0.362, zc))
    for s in (-1, 1):
        P.box("anod", (0.022, 0.012, h - 0.002), (x0 + s * (w / 2 - 0.011), 0.006, zc))
        if n > 1:
            P.box("bright", (0.005, 0.016, h * 0.5), (x0 + s * (w / 2 - 0.011), -0.008, zc))
    if kind == "drives":
        cols, rows = (12, 1) if n > 1 else (4, 1)
        cw = 0.430 / cols
        for i in range(cols):
            x = x0 - 0.215 + cw * (i + 0.5)
            P.box("perf", (cw - 0.003, 0.012, h - 0.010), (x, 0.006, zc))
            P.box("lab_mid", (cw - 0.012 if n > 1 else 0.010, 0.006, 0.008 if n > 1 else h - 0.016), (x if n > 1 else x + cw * 0.38, -0.003, zc - h / 2 + 0.014 if n > 1 else zc))
            P.box("blink", (0.0035, 0.002, 0.0035), (x - cw * 0.26, -0.001, zc + h / 2 - 0.011))
    elif kind == "switch":
        P.box("anod", (0.430, 0.010, h - 0.004), (x0, 0.005, zc))
        for i in range(24):
            x = x0 - 0.180 + i * 0.0142 + (i // 8) * 0.006
            P.box("cavity", (0.0115, 0.002, 0.0105), (x, -0.0004, zc - 0.005))
            for s in (-1, 1):
                P.box("blink", (0.0026, 0.002, 0.0026), (x + s * 0.0032, -0.0006, zc + 0.0075))
        for i in rnd.sample(range(24), 9):
            x = x0 - 0.180 + i * 0.0142 + (i // 8) * 0.006
            d = rnd.choice((-1, 1))
            key = rnd.choice(("cable_blue", "cable_blue", "cable_gray", "cable"))
            P.box(key, (0.0100, 0.018, 0.0085), (x, -0.008, zc - 0.005))
            P.sweep(key, ep.fillet([(x, -0.014, zc - 0.005), (x, -0.040 - rnd.random() * 0.012, zc - 0.008), (x0 + d * 0.200, -0.040, zc - 0.022), (x0 + d * 0.262, -0.020, zc - 0.05), (x0 + d * 0.268, 0.02, zc - 0.30)], 0.02, 5), 0.0024, 7)
    else:
        P.box("perf", (0.430, 0.010, h - 0.004), (x0, 0.005, zc))
        P.box("anod", (0.070, 0.012, h - 0.004), (x0 + 0.180, 0.005, zc))
        for i in range(4):
            P.box("blink", (0.0040, 0.002, 0.0040), (x0 + 0.157 + i * 0.014, -0.002, zc))


def build_server_racks(name, col, M, loc=(0, 0, 0), yaw=0.0, color=GOLD, inside=False, glow=0.0, n=3, at_u=26, seed=5, seg="seg_amber", plate="ATOMIC CLOCK"):
    """n open cabinets .62 apart (each .60 w x .84 d x 2.06 h, fronts at y 0); the middle one has a 3U gap whose module
    slides in on rails. -> {"root", "module" (key_glow), "slide" (the empty that moves: 0 = home), "module_at" (local center), "blink"}"""
    rnd = random.Random(seed)
    M = dict(M)
    M["blink"] = own(M, "blink", name + "_blink")
    k = Kit(name, col, M, loc, yaw)
    P = k.P
    zg = 0.10 + at_u * U
    for i in range(n):
        x0 = (i - (n - 1) / 2) * 0.62
        mid = i == n // 2
        P.box("plate", (0.60, 0.84, 0.08), (x0, 0.39, 0.04))
        P.box("plate", (0.60, 0.84, 0.05), (x0, 0.39, 2.035))
        P.box("cavity", (0.58, 0.01, 1.94), (x0, 0.80, 1.05))
        for s in (-1, 1):
            P.box("plate", (0.018, 0.84, 1.95), (x0 + s * 0.291, 0.39, 1.045))
            P.box("anod", (0.030, 0.020, 1.93), (x0 + s * 0.2585, 0.022, 1.045))                      # mounting posts, with holes
            for j in range(43):
                P.box("cavity", (0.007, 0.001, 0.007), (x0 + s * 0.2590, 0.0116, 0.12 + j * U))
        u = 0
        while u < 42:
            if mid and u == at_u:
                u += 3
                continue
            left = (at_u if mid and u < at_u else 42) - u
            nu, kind = rnd.choice(((2, "drives"), (2, "drives"), (1, "switch"), (1, "perf"), (1, "drives"), (2, "perf")))
            nu = min(nu, left)
            _server(k, x0, 0.10 + u * U, nu, kind if nu > 1 or kind != "drives" else "drives", rnd)
            u += nu
    zc = zg + 1.5 * U
    P.box("cavity", (0.50, 0.01, 3 * U), (0, 0.70, zc))
    for s in (-1, 1):
        P.box("solder", (0.006, 0.62, 0.046), (s * 0.2275, 0.32, zc))
    k.finish(bevel={"lab_mid": 0.0008})
    slide = k.child("slide", (0, 0, 0))
    mod = build_module(name + "_module", k.col, M, (0, -0.001, zc), 0, color, glow=glow, parent=slide, seg=seg, plate=plate)
    slide.location.y = 0.0 if inside else -SLIDE_OUT
    return {"root": k.root, "module": mod, "slide": slide, "module_at": (0, 0, zc), "blink": M["blink"]}


def slide_in(K, a, b):
    """The module runs home on its rails between frames a and b, with a small firm stop."""
    y = K["slide"].location
    for f, v in ((a, -SLIDE_OUT), (b - 4, -0.006), (b, 0.0)):
        e2f.key(K["slide"], "location", f, (y.x, v, y.z))


def blink(K, a, b, rate=6.0):
    """Run the rack lamps from frame a to b, `rate` new patterns a second."""
    import seq
    seq.val_keys(K["blink"], "phase", [(a, 0.0), (b, rate * (b - a) / 30.0)], linear=True)


# ----------------------------------------------------------------------------- small boards: the crystal and the better clock


def _chip(P, x, y, z, w=0.0050, d=0.0040, pins=4, h=0.0015):
    P.box("ic", (w, d, h), (x, y, z + h / 2 + 0.0002))
    for i in range(pins):
        px = x - w / 2 + w * (i + 0.5) / pins
        for s in (-1, 1):
            P.box("solder", (0.00045, 0.0011, 0.00025), (px, y + s * (d / 2 + 0.0005), z + 0.0002))
            P.box("solder", (0.00045, 0.0003, 0.0008), (px, y + s * (d / 2 + 0.0001), z + 0.0005))
    P.cyl("lab_mid", (x - w * 0.36, y - d * 0.28, z + h + 0.0002), (x - w * 0.36, y - d * 0.28, z + h + 0.00024), 0.0003, 10)


def _smd(P, x, y, z, turn=False, key="ic", L=0.0020, W=0.00125, h=0.0006):
    s = lambda a, b: (b, a, h) if turn else (a, b, h)  # noqa: E731
    P.box(key, s(L * 0.62, W), (x, y, z + h / 2))
    for e in (-1, 1):
        o = e * L * 0.40
        P.box("solder", s(L * 0.22, W * 1.04), (x + (0 if turn else o), y + (o if turn else 0), z + h / 2 + 0.00003))


def _trace(P, pts, z, w=0.00035, key="trace"):
    for a, b in zip(pts, pts[1:]):
        P.beam(key, (*a, z), (*b, z), w, 0.00008)


def _header(P, x, y, z, nx, ny=2, p=0.00254):
    P.box("ic", (nx * p, ny * p, 0.0025), (x, y, z + 0.00125))
    for i in range(nx):
        for j in range(ny):
            P.box("gold_pad", (0.0006, 0.0006, 0.0085), (x + (i - (nx - 1) / 2) * p, y + (j - (ny - 1) / 2) * p, z + 0.0043))


def _via(P, x, y, z, r=0.0006):
    P.lathe("gold_pad", [(0, r * 0.45), (0, r), (0.00006, r), (0.00006, r * 0.45)], (x, y, z), (0, 0, 1), 14)
    P.cyl("cavity", (x, y, z), (x, y, z + 0.00002), r * 0.45, 10)


def build_crystal(name, col, M, loc=(0, 0, 0), yaw=0.0, parent=None):
    """The cheap crystal: a drawn metal can 11 mm wide and 13 mm high on a 46 x 34 mm board on four short standoffs.
    The board's top is at z .0056; the can stands at local (.006, -.004). -> {"root", "can_at"}"""
    k = Kit(name, col, M, loc, yaw, parent=parent)
    P, z = k.P, 0.0056
    k.rects("pcb", [(0.046, 0.034, 0.002, z - 0.0016), (0.046, 0.034, 0.002, z)], axis="Z", seg=5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * 0.0200, sy * 0.0140)
            P.lathe("brass", [(0, 0), (0, 0.0024), (z - 0.0016, 0.0024), (z - 0.0016, 0)], (*c, 0), (0, 0, 1), 6)
            P.lathe("gold_pad", [(0, 0), (0, 0.0028), (0.00008, 0.0028), (0.00008, 0)], (*c, z), (0, 0, 1), 28)
            P.lathe("bolt", [(0, 0), (0, 0.0021), (0.0009, 0.0020), (0.0014, 0.0012), (0.0014, 0)], (*c, z), (0, 0, 1), 24)
            for a in (0.4, 0.4 + PI / 2):
                P.box("cavity", (0.0022, 0.0004, 0.00006), (*c, z + 0.00143), rot=(0, 0, a))
    cx, cy = 0.006, -0.004
    k.rects("can", [(0.0114, 0.0050, 0.0025, z + 0.0002, cx, cy), (0.0114, 0.0050, 0.0025, z + 0.0009, cx, cy), (0.0104, 0.0042, 0.0021, z + 0.0013, cx, cy), (0.0102, 0.0040, 0.0020, z + 0.0020, cx, cy),
                    (0.0102, 0.0040, 0.0020, z + 0.0121, cx, cy), (0.0099, 0.0037, 0.00185, z + 0.0127, cx, cy), (0.0090, 0.0028, 0.0014, z + 0.0130, cx, cy)], axis="Z", seg=12)
    k.text("10.000", 0.0017, (cx, cy - 0.00203, z + 0.0082), "ink")
    _chip(P, -0.0085, -0.0030, z, 0.0098, 0.0060, 8)
    _chip(P, -0.0095, 0.0085, z, 0.0050, 0.0040, 4)
    for i, (x, y, t, key) in enumerate(((0.0155, -0.0045, True, "ceramic"), (0.0155, 0.0010, True, "ceramic"), (0.0010, 0.0045, False, "ic"), (0.0050, 0.0045, False, "ic"), (0.0095, 0.0045, False, "ceramic"),
                                        (-0.0010, -0.0110, False, "ic"), (0.0040, -0.0115, False, "ic"), (0.0090, -0.0115, False, "ceramic"), (-0.0165, -0.0030, True, "ceramic"), (-0.0165, 0.0030, True, "ic"),
                                        (-0.0030, 0.0085, True, "ceramic"))):
        _smd(P, x, y, z, t, key)
    P.box("tantalum", (0.0060, 0.0032, 0.0025), (-0.0100, -0.0115, z + 0.0013))
    P.box("cream", (0.0008, 0.0033, 0.0001), (-0.0078, -0.0115, z + 0.0026))
    _header(P, 0.0075, 0.0125, z, 6)
    zt = z + 0.00003
    for pts in (((0.0035, -0.004), (0.0005, -0.004), (-0.0010, -0.0055), (-0.0032, -0.0055)), ((0.0085, -0.004), (0.0125, -0.004), (0.0150, -0.0065)), ((-0.0125, 0.0005), (-0.0125, 0.0035), (-0.0110, 0.0050), (-0.0110, 0.0060)),
                ((-0.0075, 0.0108), (-0.0050, 0.0132), (0.0005, 0.0132)), ((0.0010, 0.0055), (0.0010, 0.0090), (0.0025, 0.0105)), ((0.0095, 0.0055), (0.0095, 0.0090), (0.0088, 0.0100)), ((-0.0060, 0.0005), (-0.0045, 0.0020), (-0.0010, 0.0020), (0.0005, 0.0035)),
                ((0.0090, -0.0105), (0.0090, -0.0090), (0.0140, -0.0060)), ((-0.0040, -0.0115), (-0.0020, -0.0115)), ((-0.0185, -0.0090), (-0.0150, -0.0125), (-0.0135, -0.0125)), ((0.0155, 0.0022), (0.0155, 0.0060), (0.0130, 0.0085), (0.0130, 0.0100))):
        _trace(P, pts, zt)
    for x, y in ((-0.0125, 0.0045), (0.0010, 0.0095), (0.0190, 0.0060), (0.0190, -0.0040), (-0.0190, 0.0075), (-0.0020, 0.0132), (0.0125, -0.0020), (0.0140, -0.0125), (-0.0040, -0.0145)):
        _via(P, x, y, z)
    k.finish(bevel={"ic": 0.0001, "tantalum": 0.0003})
    return {"root": k.root, "can_at": (cx, cy, z + 0.007), "col": k.col}


def build_better(name, col, M, loc=(0, 0, 0), yaw=0.0, parent=None, glow=0.0):
    """The better clock module on the same size of board: a finned black block with a small gold window and a green lamp."""
    M = dict(M)
    M["cell"] = glow_mat(name + "_cell", (0.12, 0.06, 0.02), GOLD, 3.0, glow)
    M["ok"] = glow_mat(name + "_ok", (0.01, 0.06, 0.02), GREEN, 7.0, glow)
    k = Kit(name, col, M, loc, yaw, parent=parent)
    P, z = k.P, 0.0056
    k.rects("pcb_dark", [(0.046, 0.034, 0.002, z - 0.0016), (0.046, 0.034, 0.002, z)], axis="Z", seg=5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * 0.0200, sy * 0.0140)
            P.lathe("brass", [(0, 0), (0, 0.0024), (z - 0.0016, 0.0024), (z - 0.0016, 0)], (*c, 0), (0, 0, 1), 6)
            P.lathe("bolt", [(0, 0), (0, 0.0021), (0.0009, 0.0020), (0.0014, 0.0012), (0.0014, 0)], (*c, z), (0, 0, 1), 24)
    k.rects("anod", [(0.0335, 0.0300, 0.0016, z), (0.0335, 0.0300, 0.0016, z + 0.0100), (0.0327, 0.0292, 0.0014, z + 0.0106)], axis="Z")
    for i in range(9):
        P.box("anod", (0.0012, 0.0285, 0.0050), (-0.0150 + i * 0.0024, 0, z + 0.0130))
    # its window faces up, beside the fins
    c = (0.0105, 0.0035, z + 0.0106)
    P.lathe("brass", [(0, 0.0042), (0, 0.0054), (0.0012, 0.0052), (0.0012, 0.0042)], c, (0, 0, 1), 40)
    P.lathe("cell", [(0.0002, 0), (0.0002, 0.0042), (0.0008, 0.0030), (0.0009, 0)], c, (0, 0, 1), 32)
    P.lathe("ok", [(0, 0), (0, 0.0014), (0.0010, 0.0010), (0.0012, 0)], (0.0105, -0.0085, z + 0.0106), (0, 0, 1), 18)
    k.finish(bevel={"anod": 0.0002})
    return {"root": k.root, "mats": [M["cell"], M["ok"]], "col": k.col}


# ----------------------------------------------------------------------------- the roadside cabinet with its tray out


def build_cabinet(name, col, M, loc=(0, 0, 0), yaw=0.0, done=0.0):
    """A tower's equipment cabinet, .52 w x .40 d x .46 h, door open to the left, one tray run out .27 toward -Y with
    the clock board on it. -> {"root", "crystal", "better", "socket" (local point), "lamp" (Value "glow" 0 amber .. 1 green)}"""
    M = dict(M)
    lamp, nd, bsdf = e2f.material(name + "_lamp", Roughness=0.3, **{"Base Color": e2f.gray(0.03)})
    nd.set(bsdf, "Emission Color", nd.mix(ep._value(nd, "glow", done), e2f.rgba(1.0, 0.33, 0.02), e2f.rgba(*GREEN)))
    nd.set(bsdf, "Emission Strength", 6.0)
    M["state"] = lamp
    M["blink"] = own(M, "blink", name + "_blink")
    k = Kit(name, col, M, loc, yaw)
    P = k.P
    w, h, t = 0.52, 0.46, 0.012
    y0, y1 = -0.02, 0.38
    for s in (-1, 1):
        P.box("putty", (t, y1 - y0, h), (s * (w - t) / 2, (y0 + y1) / 2, 0.012 + h / 2))
        for y in (0.04, 0.32):
            P.cyl("rubber", (s * 0.21, y, 0), (s * 0.21, y, 0.013), 0.016, 18)
    for z in (0.012 + t / 2, 0.012 + h - t / 2):
        P.box("putty", (w - 2 * t, y1 - y0, t), (0, (y0 + y1) / 2, z))
    P.box("case", (w - 2 * t, 0.008, h - 2 * t), (0, y1 - 0.004, 0.012 + h / 2))
    P.box("rubber", (w - 2 * t, 0.004, 0.006), (0, y0 + 0.004, h - 0.003))
    dw = w - 0.006                                                           # the door, hinged at the left front, open 115 degrees
    d = k.sub("door", (-w / 2, y0 - 0.004, 0.012 + h / 2), yaw=-112)
    d.rects("putty", [(dw - 0.004, h - 0.004, 0.004, -0.018, dw / 2, 0), (dw, h, 0.004, -0.016, dw / 2, 0), (dw, h, 0.004, 0.0, dw / 2, 0), (dw - 0.024, h - 0.024, 0.003, 0.0, dw / 2, 0), (dw - 0.024, h - 0.024, 0.003, -0.012, dw / 2, 0)])
    for i in range(7):
        d.P.box("cavity", (0.26, 0.001, 0.006), (dw / 2, -0.0115, 0.10 + i * 0.013))
    d.P.box("bright", (0.018, 0.012, 0.09), (dw - 0.035, -0.006, 0.0))
    d.P.box("cream", (0.16, 0.001, 0.10), (dw / 2, -0.0112, -0.09))
    d.finish(bevel={"bright": 0.002})
    # two radio units above, with connectors and lamps
    for i, z in enumerate((0.385, 0.285)):
        k.slab("lab_mid" if i else "anod", w - 0.034, 0.088, 0.030, 0.34, r=0.004, e=0.0015, cz=z)
        for j in range(26):
            P.box("cavity", (0.0045, 0.001, 0.050), (-0.205 + j * 0.0085, 0.0296, z))
        for j in range(4):
            k.bnc(0.055 + j * 0.042, z - 0.016, 0.030, 1.1)
            P.box("blink", (0.005, 0.002, 0.005), (0.055 + j * 0.042, 0.0292, z + 0.022))
            P.sweep("cable", ep.fillet([(0.055 + j * 0.042, 0.018, z - 0.016), (0.055 + j * 0.042, -0.016, z - 0.018), (0.215, -0.010, z - 0.050 - j * 0.004), (0.236, 0.05, z - 0.09)], 0.02, 5), 0.0033, 8)
    # the tray, run out on its slides
    ty, tz, tw, tl = -0.29, 0.120, 0.44, 0.52
    P.box("brushed", (tw, tl, 0.003), (0, ty + tl / 2, tz))
    for s in (-1, 1):
        P.box("brushed", (0.003, tl, 0.034), (s * tw / 2, ty + tl / 2, tz + 0.0155))
        P.box("bright", (0.008, 0.34, 0.018), (s * (tw / 2 + 0.009), ty + 0.30, tz + 0.016))
        P.box("solder", (0.009, 0.36, 0.030), (s * (tw / 2 + 0.018), 0.18, tz + 0.016))
    k.slab("putty", 0.486, 0.064, ty - 0.006, ty, r=0.003, e=0.0012, cz=tz + 0.016)
    for s in (-1, 1):
        k.handle(s * 0.19, tz - 0.002, tz + 0.034, ty - 0.006, 0.026, 0.004)
    # the carrier board
    zb = tz + 0.0085
    k.rects("pcb", [(0.40, 0.27, 0.004, zb - 0.0016, 0, ty + 0.152), (0.40, 0.27, 0.004, zb, 0, ty + 0.152)], axis="Z", seg=4)
    rnd, used = random.Random(3), set()
    for sx in (-1, 0, 1):
        for sy in (0.030, 0.274):
            P.cyl("brass", (sx * 0.19, ty + sy, tz), (sx * 0.19, ty + sy, zb), 0.004, 6)
            P.lathe("bolt", [(0, 0), (0, 0.0035), (0.002, 0.0030), (0.002, 0)], (sx * 0.19, ty + sy, zb), (0, 0, 1), 20)
    sock = Vector((0.045, ty + 0.085, zb))
    P.box("ic", (0.084, 0.008, 0.004), (sock.x, sock.y + 0.0235, zb + 0.002))                 # the socket's two strips
    P.box("ic", (0.084, 0.008, 0.004), (sock.x, sock.y - 0.0235, zb + 0.002))
    for (cx, cy, cw, cd, n) in ((-0.060, 0.095, 0.028, 0.028, 14), (-0.125, 0.070, 0.018, 0.012, 9), (-0.125, 0.105, 0.018, 0.012, 9), (0.140, 0.080, 0.016, 0.010, 8), (-0.050, 0.190, 0.022, 0.012, 10), (-0.100, 0.215, 0.012, 0.009, 7), (-0.100, 0.165, 0.012, 0.009, 7), (0.160, 0.125, 0.012, 0.008, 6), (0.100, 0.135, 0.014, 0.009, 7), (0.000, 0.250, 0.016, 0.009, 8), (0.060, 0.250, 0.016, 0.009, 8), (-0.075, 0.050, 0.014, 0.008, 7)):
        _chip(P, cx, ty + cy, zb, cw, cd, n, 0.0022)
    P.box("anod", (0.060, 0.050, 0.004), (0.055, ty + 0.195, zb + 0.004))                      # a heat sink
    for i in range(11):
        P.box("anod", (0.0016, 0.050, 0.018), (0.055 - 0.0275 + i * 0.0055, ty + 0.195, zb + 0.014))
    for i in range(4):
        P.lathe("ic", [(0, 0), (0, 0.008), (0.022, 0.008), (0.0225, 0.0072)], (-0.170, ty + 0.165 + i * 0.022, zb), (0, 0, 1), 28)
        P.lathe("solder", [(0.0221, 0), (0.0221, 0.0073), (0.0222, 0.0073), (0.0222, 0)], (-0.170, ty + 0.165 + i * 0.022, zb), (0, 0, 1), 28)
    P.box("can", (0.060, 0.042, 0.009), (0.145, ty + 0.195, zb + 0.0045))                      # a shield can
    for i in range(420):
        x, y = round(rnd.uniform(-0.185, 0.185) / 0.006) * 0.006, round(rnd.uniform(0.024, 0.27) / 0.006) * 0.006
        if (x, y) in used or any(abs(x - a) < 0.012 and abs(y - b) < 0.010 for a, b in ((-0.1, 0.215), (-0.1, 0.165), (0.16, 0.125), (0.1, 0.135), (0, 0.25), (0.06, 0.25), (-0.075, 0.05), (0.108, 0.1))):
            continue
        used.add((x, y))
        if (abs(x - 0.045) < 0.046 and abs(y - 0.085) < 0.034) or (abs(x - 0.055) < 0.036 and abs(y - 0.195) < 0.031) or (abs(x - 0.145) < 0.035 and abs(y - 0.195) < 0.027) or (abs(x + 0.06) < 0.021 and abs(y - 0.095) < 0.021) \
                or (abs(x + 0.125) < 0.015 and abs(y - 0.0875) < 0.030) or (x < -0.155 and y > 0.15) or (abs(x - 0.14) < 0.014 and abs(y - 0.08) < 0.011) or (abs(x + 0.05) < 0.016 and abs(y - 0.19) < 0.012):
            continue
        _smd(P, x, ty + y, zb, rnd.random() < 0.5, rnd.choice(("ic", "ceramic", "ceramic")), 0.0034, 0.0020, 0.0012)
    for i in range(16):                                                                        # bus traces to the socket
        o = i * 0.0016
        _trace(P, [(-0.043, ty + 0.083 + o), (-0.010 - o * 0.5, ty + 0.083 + o), (0.000 - o * 0.5, ty + 0.073 + o), (0.004, ty + 0.073 + o)], zb + 0.00004, 0.0006)
        _trace(P, [(-0.072 + o, ty + 0.113), (-0.072 + o, ty + 0.150 + o), (-0.062 + o * 0.5, ty + 0.180)], zb + 0.00004, 0.0006)
    for i in range(60):                                                                        # signal traces and vias between the parts
        x, y = rnd.uniform(-0.18, 0.15), rnd.uniform(0.03, 0.25)
        L, s, d = rnd.uniform(0.012, 0.05), rnd.choice((-1, 1)), rnd.uniform(0.004, 0.014)
        q = [(x, ty + y), (min(x + L, 0.19), ty + y), (min(x + L + d, 0.195), ty + min(max(y + s * d, 0.022), 0.275))]
        for j in range(rnd.choice((1, 2, 3))):
            _trace(P, [(a, b + j * 0.0014) for a, b in q], zb + 0.00003, 0.0005)
            _via(P, q[0][0], q[0][1] + j * 0.0014, zb, 0.0007)
    P.lathe("chrome", [(0, 0.0036), (0, 0.0052), (0.0014, 0.0048), (0.0014, 0.0036)], (0.108, ty + 0.100, zb), (0, 0, 1), 24)
    P.lathe("state", [(0, 0), (0, 0.0036), (0.0026, 0.0032), (0.0042, 0.0018), (0.0046, 0)], (0.108, ty + 0.100, zb), (0, 0, 1), 20)
    k.finish(bevel={"putty": 0.0025, "can": 0.0012, "ic": 0.0003})
    X = build_crystal(name + "_crystal", k.col, M, sock + Vector((0, 0, 0.0005)), parent=k.root)
    B = build_better(name + "_better", k.col, M, sock + Vector((0, 0, 0.0005)), parent=k.root)
    X["root"].scale = B["root"].scale = (1.7,) * 3
    S = {"root": k.root, "crystal": X, "better": B, "socket": tuple(sock), "lamp": lamp, "blink": M["blink"], "home": tuple(sock + Vector((0, 0, 0.0005)))}
    if done < 0.5:
        B["root"].location = Vector(S["home"]) + Vector(BETTER_FROM)
    else:
        X["root"].location = Vector(S["home"]) + Vector(CRYSTAL_TO)
        for m in B["mats"]:
            node(m, "glow").default_value = 1.0
    return S


CRYSTAL_TO, BETTER_FROM = (-0.36, -0.30, 0.46), (0.42, -0.10, 0.30)          # outside the frame of the tray view


def swap(B, a, b):
    """The crystal board lifts out and leaves to the left, the clock module comes in from the right and seats; its lamps
    and the tray's lamp turn green as it lands (frame b)."""
    h, n = Vector(B["home"]), b - a
    up = Vector((0, 0, 0.045))
    X, G = B["crystal"]["root"], B["better"]["root"]
    for f, p in ((a, h), (a + round(n * 0.22), h + up), (a + round(n * 0.60), h + Vector(CRYSTAL_TO))):
        e2f.key(X, "location", f, tuple(p))
    for f, p in ((a + round(n * 0.12), h + Vector(BETTER_FROM)), (a + round(n * 0.70), h + up), (b, h)):
        e2f.key(G, "location", f, tuple(p))
    for m in B["better"]["mats"]:
        _keys(node(m, "glow"), [(b, 0.0), (b + 5, 1.0)])
    _keys(node(B["lamp"], "glow"), [(b, 0.0), (b + 5, 1.0)])


# ----------------------------------------------------------------------------- the mechanical week counter

DR, DWID, DP = 0.036, 0.0262, 0.0300           # drum radius, width, spacing
DIGIT_H = 0.0172


def _wrapped_digit(bm, body, x0, phi, r, height, mat_index=0):
    """Print a digit on a drum about the X axis: centered on angle phi (0 = front, + = up)."""
    cu = bpy.data.curves.new("tmp_digit", "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(e2f.FONT_BOLD, check_existing=True)
    cu.size = height / 0.516
    cu.align_x = "CENTER"
    cu.resolution_u = 8
    o = bpy.data.objects.new("tmp_digit", cu)
    bpy.context.scene.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    t = bmesh.new()
    t.from_mesh(me)
    bmesh.ops.remove_doubles(t, verts=t.verts, dist=height * 1e-4)
    n = 14
    for i in range(1, n):
        bmesh.ops.bisect_plane(t, geom=list(t.verts) + list(t.edges) + list(t.faces), plane_co=(0, height * i / n, 0), plane_no=(0, 1, 0))
    vm = {}
    for v in t.verts:
        a = phi + (v.co.y - height / 2) / r
        vm[v] = bm.verts.new((x0 + v.co.x * 1.06, -r * math.cos(a), r * math.sin(a)))
    for f in t.faces:
        try:
            bm.faces.new([vm[v] for v in f.verts])
        except ValueError:
            pass
    t.free()
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)


def build_week(name, col, M, loc=(0, 0, 0), yaw=0.0, value=1023, tilt=0.0):
    """The four-drum counter, .28 w x .13 d x .178 h, its window centered at local z .080; front face at y 0.
    -> {"root", "drums" (left to right), "value"}"""
    k = Kit(name, col, M, loc, yaw, tilt)
    P = k.P
    w, h, zc = 0.262, 0.150, 0.093
    ww, wh, zw = 4 * DP + 0.004, 0.0350, 0.080
    # one skin: back, sides, eased front edge, face, window chamfer, window walls
    k.rects("wrinkle", [(w, h, 0.014, 0.112, 0, zc), (w, h, 0.014, 0.006, 0, zc), (w - 0.0035, h - 0.0035, 0.0125, 0.0018, 0, zc), (w - 0.012, h - 0.012, 0.010, 0.0, 0, zc),
                        (ww + 0.021, wh + 0.021, 0.006, 0.0, 0, zw)], cap1=False, seg=8)
    k.rects("brushed", [(ww + 0.022, wh + 0.022, 0.0065, 0.0005, 0, zw), (ww + 0.021, wh + 0.021, 0.006, -0.0024, 0, zw), (ww + 0.017, wh + 0.017, 0.005, -0.0032, 0, zw), (ww + 0.013, wh + 0.013, 0.004, -0.0032, 0, zw),
                        (ww, wh, 0.0015, 0.0055, 0, zw), (ww, wh, 0.0015, 0.0105, 0, zw)], cap0=False, cap1=False, seg=8)
    k.rects("cavity", [(ww + 0.004, wh + 0.044, 0.002, 0.0102, 0, zw), (ww + 0.004, wh + 0.044, 0.002, 0.100, 0, zw)], cap0=False)
    k.rects("wrinkle", [(w + 0.018, 0.128, 0.008, 0.0, 0, 0.054), (w + 0.018, 0.128, 0.008, 0.012, 0, 0.054), (w + 0.008, 0.118, 0.008, 0.019, 0, 0.054)], axis="Z", seg=8)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.screw(sx * (w / 2 - 0.0135), zc + sz * (h / 2 - 0.0135), 0.0046, 0.0, "bright", 0.5 + sx * 0.9 + sz * 0.4)
    _legend_plate(k, "GPS WEEK", 0.0118, 0.0, 0.1355, 0.0, w=0.128, h=0.0255)
    # the shaft and the reset knob on the right side
    ay = 0.0105 + DR + 0.0012
    X = (1, 0, 0)
    P.lathe("brushed", [(0, 0), (0, 0.016), (0.004, 0.015), (0.004, 0.0055), (0.018, 0.0055), (0.018, 0)], (w / 2, ay, zw), X, 40)
    P.lathe("brass", [(0.014, 0), (0.014, 0.0165), (0.0155, 0.018), (0.029, 0.018), (0.0305, 0.0165), (0.0305, 0)], (w / 2, ay, zw), X, 60)
    for j in range(48):
        t = 2 * PI * j / 48
        P.box("brass", (0.0125, 0.0011, 0.0011), (w / 2 + 0.02225, ay + math.cos(t) * 0.018, zw + math.sin(t) * 0.018), rot=(t + PI / 4, 0, 0))
    k.P.cyl("bright", (-ww / 2 - 0.01, ay, zw), (ww / 2 + 0.01, ay, zw), 0.006, 20)
    # the transfer gears between the drums
    for i in range(5):
        x = (i - 2) * DP
        P.lathe("brass", [(-0.0009, 0), (-0.0009, DR - 0.0040), (0.0009, DR - 0.0040), (0.0009, 0)], (x, ay, zw), X, 80)
        if 0 < i < 4:
            for j in range(40):
                t = 2 * PI * j / 40
                P.box("brass", (0.0017, 0.0024, 0.0040), (x, ay - math.cos(t) * (DR - 0.0028), zw + math.sin(t) * (DR - 0.0028)), rot=(PI / 2 - t, 0, 0))
    k.finish()
    drums = []
    for i in range(4):
        x = (i - 1.5) * DP
        e = k.child(f"drum{i}", (x, ay, zw))
        D = Parts()
        hw = DWID / 2
        D.lathe("ivory", [(-hw, 0.008), (-hw, DR - 0.0006), (-hw + 0.0006, DR), (hw - 0.0006, DR), (hw, DR - 0.0006), (hw, 0.008)], (0, 0, 0), X, 120)
        for d in range(10):
            _wrapped_digit(D.bm("ink"), str(d), 0.0, -2 * PI * d / 10, DR + 0.00008, DIGIT_H)
        D.finish(f"{name}_drum{i}", k.col, M, e)
        drums.append(e)
    W = {"root": k.root, "drums": drums, "value": value, "window": (0, 0, zw), "col": k.col}
    set_week(W, value)
    return W


def _drum(d):
    return -2 * PI * d / 10


def set_week(W, value):
    """Show a number (0..9999); fractions turn the last drum part of the way."""
    n = int(value)
    for e, d in zip(W["drums"], f"{n:04d}"):
        e.rotation_euler.x = _drum(int(d))
    W["drums"][3].rotation_euler.x = _drum(int(f"{n:04d}"[3]) + value - n)
    W["value"] = value


def roll_over(W, a, b, start="1023", end="0000"):
    """All four drums roll forward from `start` at frame a to `end` at frame b: the last drum starts first, each overshoots
    a little and clicks into place. The number holds before a and after b + 5."""
    lag = max(1, round((b - a) * 0.09))
    for i, e in enumerate(W["drums"]):
        d0, d1 = int(start[i]), int(end[i])
        s = (d1 - d0) % 10 or 10
        fa = a + lag * (3 - i)
        for f, v in ((fa, d0), (b, d0 + s + 0.07), (b + 5, d0 + s)):
            e2f.key(e, "rotation_euler", f, _drum(v), 0)


# ----------------------------------------------------------------------------- the interval counter


def build_counter(name, col, M, loc=(0, 0, 0), yaw=0.0, text="13", mask="8.888888", h=0.062, units=("MICROSECONDS", "SECONDS"), unit=0, key="seg_amber", plate=None):
    """A bench counter with a big seven-segment window; lit unit plates under it. The digits are right-aligned.
    -> {"root", "display" (set_text / text_steps), "units" {word: material, Value "glow"}, "size" (w, d, h)}"""
    M = dict(M)
    wd = _width(_cells(mask), h)
    W, H, dep = wd + 1.0 * h + 0.115 + 0.036, h * 1.9 + 0.075, 0.30
    k = Kit(name, col, M, loc, yaw)
    P, zc, f = k.P, H / 2 + 0.018, -dep / 2
    k.rects("case", [(W - 0.010, H - 0.008, 0.006, f + 0.008, 0, zc), (W - 0.010, H - 0.008, 0.006, dep / 2, 0, zc)])
    k.rects("wrinkle", [(W - 0.006, H - 0.006, 0.008, f + 0.0012, 0, zc), (W, H, 0.010, f - 0.005, 0, zc), (W + 0.002, H + 0.002, 0.011, f - 0.004, 0, zc), (W + 0.002, H + 0.002, 0.011, f + 0.014, 0, zc)], cap0=False, cap1=False)   # the bezel's lip
    k.slab("putty", W - 0.004, H - 0.004, f, f + 0.010, r=0.007, e=0.0008, cz=zc)
    dx, dz = -W / 2 + 0.020 + wd / 2 + 0.42 * h, zc + H / 2 - 0.016 - h * 0.85
    D = display(k, "digits", text, mask, h, (dx, f, dz), key)
    lit, zl = {}, zc - H / 2 + 0.030
    cap = 0.0125 if len(units) > 1 or h > 0.04 else 0.0085
    uw = [cap * (1.0 * len(u) + 1.8) for u in units]
    x = dx + wd / 2 + 0.35 * h - sum(uw) - 0.012 * (len(units) - 1)
    for i, u in enumerate(units):
        m = lit[u] = M["unit_" + u] = glow_mat(f"{name}_{u}", (0.045, 0.040, 0.034), (1.0, 0.62, 0.20), 2.6, 1.0 if i == unit else 0.0)
        cx = x + uw[i] / 2
        k.slab("plate", uw[i], cap * 2.3, f - 0.0024, f, r=0.002, e=0.0006, cx=cx, cz=zl)
        P.box("scr_off", (uw[i] - 0.004, 0.0006, cap * 2.3 - 0.004), (cx, f - 0.0024, zl))
        k.text(u, cap, (cx, f - 0.0029, zl), "unit_" + u)
        x += uw[i] + 0.012
    # the controls on the right
    rx = W / 2 - 0.060
    k.knob(rx, dz + h * 0.22, min(0.021, h * 0.40), f, mark=-0.7)
    k.knob(rx - 0.024, dz - h * 0.72, 0.0085, f, mark=0.9)
    k.knob(rx + 0.024, dz - h * 0.72, 0.0085, f, mark=-0.2)
    for i in range(2):
        k.bnc(rx - 0.024 + 0.048 * i, zl, f, 1.05)
    M["on"] = glow_mat(name + "_on", (0.01, 0.06, 0.02), GREEN, 6.0, 1.0)
    k.led(dx - wd / 2 - 0.10 * h + 0.004, zl, "on", 0.0032, f)
    for s in (-1, 1):
        for y in (f + 0.04, -f - 0.04):
            P.cyl("rubber", (s * (W / 2 - 0.05), y, 0), (s * (W / 2 - 0.05), y, 0.024), 0.012, 18)
        for i in range(12):
            P.box("cavity", (0.0006, 0.006, H * 0.55), (s * (W / 2 - 0.0049), f + 0.06 + i * 0.016, zc))
    k.finish()
    return {"root": k.root, "display": D, "units": lit, "size": (W, dep, H + 0.018), "col": k.col, "window": (dx, f, dz)}


def unit_steps(N, steps):
    """steps = [(frame, word), ...]: the unit plate that is lit from that frame on."""
    for w, m in N["units"].items():
        _keys(node(m, "glow"), [(f, 1.0 if u == w else 0.0) for f, u in steps], constant=True)


# ----------------------------------------------------------------------------- the ruler and the pulse of light

FOOT = 0.3048


def build_ruler(name, col, M, loc=(0, 0, 0), yaw=0.0, tilt=38.0, at=0.6):
    """A one-foot steel rule leaning toward the camera on two blocks, a light source at its left end and a detector at
    its right; the pulse runs in the air just above its top edge. -> {"root", "body" (leaning), "pulse", "light", "mats"}"""
    M = dict(M)
    M["pulse"], M["pulse_core"] = own(M, "pulse", name + "_pulse"), own(M, "pulse_core", name + "_core")
    k = Kit(name, col, M, loc, yaw)
    b = k.sub("rule", (0, 0, 0.034), tilt=tilt)
    P, hw, t = b.P, 0.0190, 0.0012
    x0 = -FOOT / 2
    b.rects("ruler", [(FOOT + 0.0010, 2 * hw, 0.0008, 0.0), (FOOT + 0.0010, 2 * hw, 0.0008, t * 0.8), (FOOT + 0.0004, 2 * hw - 0.0006, 0.0007, t)], axis="Z", seg=3)
    z = t + 0.00002
    for i in range(12 * 16 + 1):
        L = 0.0125 if i % 16 == 0 else 0.0090 if i % 8 == 0 else 0.0066 if i % 4 == 0 else 0.0048 if i % 2 == 0 else 0.0033
        x = min(max(x0 + FOOT * i / 192, x0 + 0.0003), -x0 - 0.0003)
        P.box("ink", (0.00034 if i % 16 else 0.00050, L, 0.00003), (x, hw - 0.0004 - L / 2, z))
    for i in range(1, 12):
        b.text(str(i), 0.0072, (x0 + FOOT * i / 12, hw - 0.0192, z), "ink", flat=True)
    for s in (-1, 1):                                                       # dark blocks under it
        P.box("anod", (0.020, 0.030, 0.014), (s * 0.100, -0.001, -0.0071))
    yb, zb = hw + 0.0062, 0.0062                                             # the beam's line
    for s in (-1, 1):                                                       # source and detector: small barrels in clamps
        c = Vector((s * (FOOT / 2 + 0.0015), yb, zb))
        P.lathe("anod", [(0, 0.0036), (0, 0.0066), (0.0006, 0.0072), (0.034, 0.0072), (0.035, 0.0066), (0.035, 0)], c, (s, 0, 0), 40)
        P.lathe("brass", [(0.0002, 0.0034), (-0.0008, 0.0040), (-0.0008, 0.0056), (0.0002, 0.0062)], c, (s, 0, 0), 40)
        P.lathe("beam_glass", [(0.0012, 0), (0.0012, 0.0038), (0.0020, 0.0038), (0.0020, 0)], c, (s, 0, 0), 30)
        P.lathe("brushed", [(0.011, 0.0072), (0.011, 0.0105), (0.023, 0.0105), (0.023, 0.0072)], c, (s, 0, 0), 40)
    b.finish()
    for s in (-1, 1):
        # posts from the clamps down to the bench
        c = b.root.matrix_basis @ Vector((s * (FOOT / 2 + 0.0185), yb, zb))
        g = b.root.matrix_basis @ Vector((s * (FOOT / 2 + 0.0355), yb, zb))
        k.P.sweep("cable", ep.fillet([g, g + Vector((s * 0.035, 0, 0)), (g.x + s * 0.060, g.y + 0.02, 0.0024), (g.x + s * 0.075, 0.22, 0.0024), (g.x + s * 0.10, 0.62, 0.0024)], 0.035, 8), 0.0022, 10)
        k.P.cyl("bright", (c.x, c.y, 0.004), (c.x, c.y, c.z - 0.006), 0.0040, 20)
        k.P.lathe("anod", [(0, 0), (0, 0.017), (0.006, 0.017), (0.007, 0.016), (0.007, 0)], (c.x, c.y, 0), (0, 0, 1), 40)
        k.P.box("anod", (0.016, 0.030, 0.026), (s * 0.100, 0.010, 0.012))
    k.finish(bevel={"anod": 0.0008})
    e = b.child("pulse", (0, yb, zb))
    Q = Parts()
    X = (1, 0, 0)
    prof = [(-0.105 + 0.111 * i / 24, 0.0027 * math.sin(PI * (i / 24) ** 1.9) ** 0.6 if 0 < i < 24 else 0.0) for i in range(25)]
    Q.lathe("pulse", prof, (0, 0, 0), X, 32)
    Q.lathe("pulse_core", [(-0.030 + 0.034 * i / 12, 0.00085 * math.sin(PI * (i / 12) ** 1.7) if 0 < i < 12 else 0.0) for i in range(13)], (0, 0, 0), X, 16)
    objs = Q.finish(name + "_pulse", b.col, M, e)
    for o in objs.values():
        o.visible_shadow = False
    li = ep.point_light(name + "_pulse_light", (0, 0.001, 0.004), 0.05, (1.0, 0.82, 0.50), 0.003, b.col, e)
    R = {"root": k.root, "body": b.root, "pulse": e, "light": li, "light_full": 0.05, "mats": [M["pulse"], M["pulse_core"]], "x0": x0, "x1": -x0, "beam": (yb, zb), "col": k.col}
    set_pulse(R, at)
    return R


def set_pulse(R, u):
    R["pulse"].location.x = R["x0"] + (R["x1"] - R["x0"]) * u


def pulse(R, a, b):
    """The pulse leaves the source at frame a and reaches the detector at frame b, at a steady speed; unseen before and after."""
    import seq
    p = R["pulse"].location
    seq.keys(R["pulse"], "location", [(a, (R["x0"] + 0.004, p.y, p.z)), (b, (R["x1"] - 0.001, p.y, p.z))], linear=True)
    e2f.visible(R["pulse"], a, b + 1)


# ----------------------------------------------------------------------------- the 24-hour dial


def build_dial(name, col, M, loc=(0, 0, 0), yaw=0.0, at=0.0, n=30, r=0.125):
    """A 24-hour dial on a heavy foot, n small lamps (one per satellite) around the face. Center at local z .185, leaning
    back 8 degrees. -> {"root", "body", "hand", "lamps" (material, Value "swept" 0..1), "center"}"""
    M = dict(M)
    M["swept"] = mat_swept(name + "_swept", n, value=at)
    k = Kit(name, col, M, loc, yaw)
    zc, R = 0.185, r + 0.034
    b = k.sub("head", (0, 0, zc), tilt=-8.0)
    P = b.P
    P.lathe("wrinkle", [(-0.085, 0), (-0.085, R * 0.80), (-0.070, R * 0.96), (-0.010, R), (0.004, R), (0.010, R - 0.003), (0.0125, R - 0.008), (0.0125, r + 0.021), (0.006, r + 0.0195), (0.006, r + 0.004), (0.0, r + 0.004), (0.0, 0)], (0, 0, 0), Y, 144)
    P.lathe("chrome", [(0.004, r - 0.001), (0.0105, r + 0.0008), (0.0115, r + 0.0035), (0.0095, r + 0.0058), (0.0058, r + 0.0062)], (0, 0, 0), Y, 144, closed=False)
    P.lathe("face_white", [(0.0, 0), (0.0, r + 0.003), (0.0016, r + 0.003), (0.0016, 0)], (0, 0, 0), Y, 128)
    y = -0.00164
    for i in range(96):
        t = 2 * PI * i / 96
        big, hr = i % 12 == 0, i % 4 == 0
        L, W = (0.0135, 0.0026) if big else (0.0095, 0.0014) if hr else (0.0045, 0.0006)
        q = r * 0.965 - L / 2
        P.box("ink", (W, 0.00006, L), (math.sin(t) * q, y, math.cos(t) * q), rot=(0, t, 0))
    for hnum in range(0, 24, 3):
        t = 2 * PI * hnum / 24
        q = r * 0.755
        b.text(str(hnum), 0.0165 if hnum % 6 == 0 else 0.0130, (math.sin(t) * q, y - 0.00005, math.cos(t) * q), "ink")
    for i in range(n):                                                     # the lamps in the dark ring
        t = 2 * PI * (i + 0.5) / n
        q = r + 0.0122
        c = (math.sin(t) * q, -0.006, math.cos(t) * q)
        P.lathe("chrome", [(0, 0.0032), (0, 0.0052), (0.0016, 0.0048), (0.0016, 0.0032)], c, Y, 20)
        P.lathe("swept", [(0, 0), (0, 0.0034), (0.0018, 0.0031), (0.0034, 0.0018), (0.0038, 0)], c, Y, 18)
    P.lathe("pane", [(0.0088, 0), (0.0086, r * 0.6), (0.0078, r + 0.001)], (0, 0, 0), Y, 96, closed=False)
    b.finish()
    for s in (-1, 1):                                                       # the fork and foot
        k.P.box("wrinkle", (0.020, 0.040, 0.150), (s * 0.060, 0.060, 0.080), rot=(-0.10, 0, 0))
    k.rects("wrinkle", [(0.250, 0.150, 0.018, 0.0, 0, 0.040), (0.250, 0.150, 0.018, 0.012, 0, 0.040), (0.238, 0.138, 0.016, 0.019, 0, 0.040)], axis="Z", seg=8)
    k.finish()
    h = b.child("hand", (0, 0, 0))
    H = Parts()
    H.lathe("red_hand", [(0, 0), (0, 0.0040), (r * 0.62, 0.0022), (r * 0.90, 0.0004), (r * 0.90, 0)], (0, -0.0048, 0), (0, 0, 1), 4)
    H.box("red_hand", (0.0080, 0.0011, r * 0.20), (0, -0.0048, -r * 0.12))
    H.lathe("red_hand", [(0.0042, 0), (0.0042, 0.0085), (0.0056, 0.0080), (0.0056, 0)], (0, 0, 0), Y, 40)
    H.lathe("brass", [(0.0014, 0), (0.0014, 0.0036), (0.0068, 0.0032), (0.0070, 0)], (0, 0, 0), Y, 28)
    H.finish(name + "_hand", b.col, M, h)
    D = {"root": k.root, "body": b.root, "hand": h, "lamps": M["swept"], "center": (0, 0, zc), "col": k.col}
    set_day(D, at)
    return D


def set_day(D, u):
    """Hand and lamps at a fraction of the day (0 = top, 1 = once around)."""
    D["hand"].rotation_euler.y = 2 * PI * u
    node(D["lamps"], "swept").default_value = u


def sweep_day(D, a, b):
    """Once around between frames a and b, steadily; each satellite's lamp lights as the hand passes it."""
    import seq
    seq.keys(D["hand"], "rotation_euler", [(a, 0.0), (b, 2 * PI)], linear=True, index=1)
    seq.val_keys(D["lamps"], "swept", [(a, 0.0), (b, 1.001)], linear=True)


# ----------------------------------------------------------------------------- the stopwatch


def build_stopwatch(name, col, M, loc=(0, 0, 0), yaw=0.0, minutes=0.0, scale=1.6):
    """A mechanical stopwatch leaning on a small steel stand: the long hand turns once in 60 MINUTES, the small dial
    counts HOURS (0..6). Built .054 across the case, times `scale`. -> {"root", "body", "hand", "small", "center"}"""
    k = Kit(name, col, M, loc, yaw, scale=scale)
    zc, r = 0.0385, 0.0245
    b = k.sub("watch", (0, 0, zc), tilt=-14.0)
    P = b.P
    P.lathe("chrome", [(-0.0100, 0), (-0.0098, 0.014), (-0.0080, 0.0215), (-0.0045, 0.0262), (0.0, 0.0275), (0.0022, 0.0272), (0.0034, 0.0262), (0.0042, 0.0254), (0.0043, 0.0247), (0.0030, r), (0.0, r), (0.0, 0)], (0, 0, 0), Y, 144)
    P.lathe("face_white", [(0.0001, 0), (0.0001, r - 0.0001), (0.0005, r - 0.0001), (0.0005, 0)], (0, 0, 0), Y, 128)
    y = -0.00053
    for i in range(300):
        t = 2 * PI * i / 300
        five, one = i % 25 == 0, i % 5 == 0
        L, W = (0.0030, 0.00050) if five else (0.0021, 0.00020) if one else (0.0011, 0.00009)
        q = r * 0.955 - L / 2
        P.box("ink", (W, 0.00002, L), (math.sin(t) * q, y, math.cos(t) * q), rot=(0, t, 0))
    P.lathe("ink", [(0.00052, r * 0.957), (0.00054, r * 0.957), (0.00054, r * 0.967), (0.00052, r * 0.967)], (0, 0, 0), Y, 128)
    for i in range(12):
        t = 2 * PI * i / 12
        q = r * 0.735
        b.text(str(i * 5 if i else 60), 0.0031, (math.sin(t) * q, y - 0.00002, math.cos(t) * q), "ink")
    b.text("MINUTES", 0.00125, (0, y - 0.00002, -r * 0.30), "ink")
    # the small dial, above the middle
    cs, rs = r * 0.42, r * 0.205
    P.lathe("face_white", [(0.00045, 0), (0.00045, rs), (0.00060, rs + 0.0003), (0.0005, rs + 0.0005)], (0, 0, cs), Y, 64, closed=False)
    P.lathe("ink", [(0.00061, rs), (0.00063, rs), (0.00063, rs + 0.0001), (0.00061, rs + 0.0001)], (0, 0, cs), Y, 64)
    for i in range(12):
        t = 2 * PI * i / 12
        L = 0.0011 if i % 2 == 0 else 0.0006
        q = rs * 0.95 - L / 2
        P.box("ink", (0.00018, 0.00002, L), (math.sin(t) * q, y - 0.00006, cs + math.cos(t) * q), rot=(0, t, 0))
    for i in range(6):
        t = 2 * PI * i / 6
        q = rs * 0.58
        b.text(str(i or 6), 0.00125, (math.sin(t) * q, y - 0.00008, cs + math.cos(t) * q), "ink")
    b.text("HOURS", 0.00085, (0, y - 0.00002, cs - rs - 0.0010), "ink")
    # crown, pusher, bow
    P.cyl("chrome", (0, 0.002, 0.0265), (0, 0.002, 0.0325), 0.0030, 28)
    P.lathe("chrome", [(0, 0), (0, 0.0052), (0.0008, 0.0056), (0.0058, 0.0056), (0.0070, 0.0046), (0.0070, 0)], (0, 0.002, 0.0322), (0, 0, 1), 40)
    for j in range(32):
        t = 2 * PI * j / 32
        P.box("chrome", (0.0006, 0.0006, 0.0048), (math.cos(t) * 0.0056, 0.002 + math.sin(t) * 0.0056, 0.0355), rot=(0, 0, t + PI / 4))
    P.torus("chrome", (0, 0.002, 0.0360), Y, 0.0094, 0.00085, 48, 10)
    d = Vector((math.sin(0.72), 0, math.cos(0.72)))
    P.cyl("chrome", d * 0.0265 + Vector((0, 0.002, 0)), d * 0.0310 + Vector((0, 0.002, 0)), 0.0017, 20)
    P.cyl("chrome", d * 0.0305 + Vector((0, 0.002, 0)), d * 0.0335 + Vector((0, 0.002, 0)), 0.0028, 28)
    P.lathe("pane", [(0.0050, 0), (0.0049, r * 0.5), (0.0045, r * 0.8), (0.0034, r * 0.99)], (0, 0, 0), Y, 96, closed=False)
    b.finish()
    # the stand: a bent steel plate with a lip
    k.rects("anod", [(0.050, 0.044, 0.004, 0.0, 0, 0.006), (0.050, 0.044, 0.004, 0.0040, 0, 0.006), (0.0485, 0.0425, 0.0035, 0.0050, 0, 0.006)], axis="Z", seg=6)
    for sx in (-1, 1):                                                      # two leaning pads the case rests on, and their legs
        t = math.radians(31) * sx
        c = Vector((math.sin(t), 0, -math.cos(t))) * 0.0290
        b2 = b.root.matrix_basis
        k.P.box("rubber", (0.013, 0.013, 0.0018), b2 @ (c + Vector((0, 0.004, 0))), rot=(b2.to_3x3() @ Euler((0, -t, 0)).to_matrix()))
        c2 = b2 @ (Vector((math.sin(t), 0, -math.cos(t))) * 0.0316 + Vector((0, 0.004, 0)))
        k.P.box("brushed_z", (0.014, 0.016, 0.0036), c2, rot=(b2.to_3x3() @ Euler((0, -t, 0)).to_matrix()))
        k.P.box("brushed_z", (0.008, 0.012, c2.z - 0.004), (c2.x, c2.y, 0.004 + (c2.z - 0.004) / 2))
    k.P.box("brushed_z", (0.014, 0.0022, 0.040), (0, 0.0235, 0.024), rot=(-math.radians(14), 0, 0))
    k.finish()
    h, s = b.child("hand"), b.child("small", (0, 0, cs))
    H = Parts()
    H.box("red_hand", (0.00042, 0.0003, r * 0.93), (0, -0.0021, r * 0.465))
    H.box("red_hand", (0.0013, 0.0003, r * 0.15), (0, -0.0021, -r * 0.09))
    H.lathe("red_hand", [(0.0019, 0), (0.0019, 0.0016), (0.0024, 0.0015), (0.0024, 0)], (0, 0, 0), Y, 32)
    H.lathe("brass", [(0.0005, 0), (0.0005, 0.0007), (0.0028, 0.0006), (0.0028, 0)], (0, 0, 0), Y, 20)
    H.finish(name + "_hand", b.col, M, h)
    H = Parts()
    H.box("blued", (0.00034, 0.0002, rs * 0.86), (0, -0.0011, rs * 0.36))
    H.lathe("blued", [(0.0006, 0), (0.0006, 0.0006), (0.0013, 0.0005), (0.0013, 0)], (0, 0, 0), Y, 20)
    H.finish(name + "_small", b.col, M, s)
    S = {"root": k.root, "body": b.root, "hand": h, "small": s, "center": (0, 0, zc * scale), "col": k.col}
    set_minutes(S, minutes)
    return S


def set_minutes(S, m):
    S["hand"].rotation_euler.y = 2 * PI * m / 60.0
    S["small"].rotation_euler.y = 2 * PI * m / 360.0


def key_minutes(S, pts, linear=True):
    """[(frame, minutes), ...]: both hands; 90 = one and a half turns of the long hand, a quarter turn of the small one."""
    import seq
    seq.keys(S["hand"], "rotation_euler", [(f, 2 * PI * m / 60.0) for f, m in pts], linear=linear, index=1)
    seq.keys(S["small"], "rotation_euler", [(f, 2 * PI * m / 360.0) for f, m in pts], linear=linear, index=1)
