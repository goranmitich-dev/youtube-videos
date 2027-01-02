"""737 MAX (photoreal remake), set DECK: the pieces of the flight-deck mock-up (see flightdeck.py for the set and its API).

Everything stands on a low platform (top F) in the pilots' own axes: +Y forward, -X the left (captain's) side.
build_* functions take D (the set's dictionary) and put what a chapter keys into it; the key functions are in flightdeck.py.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import e2f
import engine_parts as ep
import racks_parts as rp
import words
from engine_parts import fillet

F = 0.16                                  # the platform's top
CAP = 0.516                               # letter height / Blender's text size (Piece.text uses it)
SEAT_X = 0.53
# the throttle quadrant is a drum: center (y, z), radius; angles lean forward (+) or aft (-) from straight up
QY, QZ, QR = 0.34, F + 0.36, 0.27
TH_FWD, TH_AFT = 46.0, -38.0
SLOPE0 = Vector((0, 0.035, F + 0.475))    # the switch panel behind the drum: its aft edge ...
SLOPE1 = Vector((0, QY + QR * math.sin(math.radians(TH_AFT)), QZ + QR * math.cos(math.radians(TH_AFT))))    # ... and its forward edge
WHEEL_X, WHEEL_C, WHEEL_R = 0.176, (0.34, F + 0.545), 0.127
DETENT = {"UP": 41.0, "1": 33.0, "2": 25.5, "5": 17.5, "10": 9.5, "15": 1.5, "25": -7.0, "30": -15.5, "40": -24.0}
TRIM_TH = (33.0, -27.0)                   # 0 units (nose down) .. 17 units
PANEL_AT, PANEL_TILT = Vector((0, 0.735, F + 0.60)), -9.0      # the main panel: middle of its bottom edge, leaning forward
DISP_X, DISP_Z, DW, DH = 0.56, 0.195, 0.340, 0.260           # the flight displays on the panel (panel axes)
MSG = (0.0, -0.1045, 0.212, 0.030)        # the message area on a display: middle x, z, width, height
STAND_AT = Vector((-1.50, 0.42, 0.0))
BOX_C = Vector((-1.50, 0.36, 1.055))
COL_PIVOT = (0.50, F + 0.03)              # y, z of a column's foot
HUB = (0.395, F + 0.665)                  # y, z of a wheel's middle

G = {}                                    # glyph cache: letter -> (points, faces, advance), size 1


# ----------------------------------------------------------------------------- materials


def tup(m):
    return m[0] if isinstance(m, tuple) else m


def glow(color):
    return tup(words.glow(color))


def em(name, color, s):
    return bpy.data.materials.get(name) or e2f.mat_emission(name, color, s)[0]


def mat_add(name, color, strength=1.2, power=0.0):
    """Light added over what is behind it, so that it is truly invisible when off. Value node "power"."""
    mat, sock = e2f.mat_emission(name, color, 1.0)
    nd = e2f.Nodes(mat.node_tree)
    nd.set(sock.node, "Strength", nd.math("MULTIPLY", ep._value(nd, "power", power), strength))
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(sock.node.outputs[0], add.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], ep._output(nd).inputs["Surface"])
    return mat


def mat_clip(name, color, strength, ref, z0, z1):
    """Self-lit, seen only between heights z0 and z1 of the object `ref` (the display): tapes and number drums."""
    mat, sock = e2f.mat_emission(name, color, strength)
    nd = e2f.Nodes(mat.node_tree)
    tc = nd.new("ShaderNodeTexCoord")
    tc.object = ref
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["Object"], sep.inputs[0])
    on = nd.math("MULTIPLY", nd.math("GREATER_THAN", sep.outputs["Z"], z0), nd.math("LESS_THAN", sep.outputs["Z"], z1))
    mix = nd.new("ShaderNodeMixShader")
    nd.set(mix, 0, on)
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    nd.l.new(sock.node.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], ep._output(nd).inputs["Surface"])
    return mat


def mat_cover():
    """The displays' cover glass: nothing but a faint reflection."""
    mat = bpy.data.materials.new("fd_cover")
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for x in list(nd.n):
        if x.type == "BSDF_PRINCIPLED":
            nd.n.remove(x)
    fr = nd.new("ShaderNodeFresnel", inputs={"IOR": 1.22})
    gl = nd.new("ShaderNodeBsdfGlossy", inputs={"Roughness": 0.09})
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(fr.outputs[0], mix.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    nd.l.new(gl.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], ep._output(nd).inputs["Surface"])
    return mat


def mat_fabric(name, color, scale=420.0):
    mat, nd, bsdf = e2f.material(name, Roughness=0.92, **{"Sheen Weight": 0.25, "Sheen Roughness": 0.5})
    co = e2f.object_coords(nd)
    wv = [nd.new("ShaderNodeTexWave", bands_direction=d, inputs={"Scale": scale / 6.283, "Distortion": 0.25, "Detail": 2.0}) for d in ("X", "Z")]
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    flat = nd.new("ShaderNodeCombineXYZ")              # threads across and along, on level and on upright faces alike
    nd.l.new(sep.outputs["X"], flat.inputs["X"])
    nd.l.new(nd.math("ADD", sep.outputs["Y"], sep.outputs["Z"]), flat.inputs["Z"])
    for w in wv:
        nd.l.new(flat.outputs[0], w.inputs["Vector"])
    h = nd.math("MAXIMUM", wv[0].outputs["Fac"], wv[1].outputs["Fac"])
    slow = nd.noise(9.0, 5.0, 0.6, co)
    c = nd.mix(nd.math("MULTIPLY", slow, 0.55), e2f.rgba(*color), e2f.rgba(*(v * 0.55 for v in color)))
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", h, 0.35), nd.mix(0.5, c, e2f.rgba(*(v * 0.5 for v in color))), c))
    nd.set(bsdf, "Normal", nd.bump(h, strength=0.35, distance=0.0008))
    return mat


def mat_worn(name, color, rough=0.45):
    """Painted panel metal, a little rubbed along its edges (the bare metal shows only there)."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    bev = nd.new("ShaderNodeBevel", samples=2, inputs={"Radius": 0.0022})
    geo = nd.new("ShaderNodeNewGeometry")
    dot = nd.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nd.l.new(bev.outputs[0], dot.inputs[0])
    nd.l.new(geo.outputs["True Normal"], dot.inputs[1])
    edge = nd.math("MULTIPLY", nd.math("SUBTRACT", 0.985, dot.outputs["Value"]), 9.0, clamp=True)
    chip = nd.ramp(nd.noise(60.0, 6.0, 0.7, co), [(0.50, e2f.gray(0)), (0.62, e2f.gray(1))])
    m = nd.math("MULTIPLY", nd.math("MULTIPLY", edge, chip), 0.55, clamp=True)
    slow = nd.noise(5.0, 6.0, 0.62, co)
    nd.set(bsdf, "Base Color", nd.mix(m, nd.mix(nd.math("MULTIPLY", slow, 0.35), e2f.rgba(*color), e2f.rgba(*(c * 0.6 for c in color))), e2f.rgba(0.34, 0.33, 0.32)))
    nd.set(bsdf, "Metallic", m)
    nd.set(bsdf, "Roughness", nd.math("ADD", rough - 0.09, nd.math("MULTIPLY", nd.noise(22.0, 6.0, 0.65, co), 0.2)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(1100.0, 2.0, 0.5, co), strength=0.10, distance=0.0003))
    return mat


def materials(M):
    rp.materials(M)
    M.update({
        "d_panel": mat_worn("d_panel", (0.066, 0.070, 0.076), 0.50),
        "d_mod": mat_worn("d_mod", (0.036, 0.038, 0.042), 0.46),
        "d_body": mat_worn("d_body", (0.070, 0.074, 0.080), 0.50),
        "d_shield": e2f.mat_plain("d_shield", (0.014, 0.014, 0.015), rough=0.78),
        "d_black": mat_worn("d_black", (0.016, 0.016, 0.018), 0.40),
        "d_wheel": rp.mat_powder("d_wheel", (0.022, 0.022, 0.024), 0.36),
        "d_bezel": e2f.mat_plain("d_bezel", (0.022, 0.023, 0.025), rough=0.42),
        "d_screen": em("d_screen", (0.0016, 0.0018, 0.0022), 1.0),
        "d_cover": mat_cover(),
        "d_slot": e2f.mat_plain("d_slot", (0.004, 0.004, 0.004), rough=0.85),
        "d_white": e2f.mat_plain("d_white", (0.58, 0.58, 0.56), rough=0.45),
        "d_mark": e2f.mat_plain("d_mark", (0.62, 0.62, 0.60), rough=0.55, emission=0.10),
        "d_grip": rp.mat_powder("d_grip", (0.030, 0.031, 0.033), 0.52),
        "d_lever": rp.mat_powder("d_lever", (0.15, 0.153, 0.155), 0.40),
        "d_guard": rp.mat_powder("d_guard", (0.155, 0.158, 0.16), 0.38),
        "d_green": e2f.mat_plain("d_green", words.PAINT_GREEN, rough=0.5, emission=0.25),
        "d_fabric": mat_fabric("d_fabric", (0.060, 0.075, 0.100)),
        "d_side": mat_fabric("d_side", (0.022, 0.024, 0.028), 600.0),
        "d_strap": mat_fabric("d_strap", (0.060, 0.058, 0.052), 900.0),
        "d_frame": rp.mat_powder("d_frame", (0.20, 0.205, 0.21), 0.42),
        "d_deck": rp.mat_powder("d_deck", (0.030, 0.032, 0.035), 0.75),
        "d_tag": e2f.mat_plain("d_tag", (0.46, 0.41, 0.30), rough=0.8),
        "d_string": e2f.mat_plain("d_string", (0.42, 0.36, 0.26), rough=0.9),
        "d_lens": e2f.mat_plain("d_lens", (0.030, 0.030, 0.030), rough=0.25, **{"Coat Weight": 0.5}),
        "s_white": em("s_white", (0.86, 0.92, 1.0), 0.95),
        "s_dim": em("s_dim", (0.55, 0.62, 0.70), 0.34),
        "s_cyan": em("s_cyan", (0.16, 0.62, 0.86), 0.75),
        "s_sky": em("s_sky", (0.030, 0.19, 0.62), 0.62),
        "s_ground": em("s_ground", (0.23, 0.095, 0.022), 0.62),
        "s_tape": em("s_tape", (0.055, 0.062, 0.075), 0.62),
        "s_black": em("s_black", (0.002, 0.002, 0.003), 1.0),
        "s_digit": em("s_digit", (0.80, 0.90, 1.0), 0.50),
        "s_wire": em("s_wire", (1.0, 0.90, 0.74), 1.5),
        "s_x": em("s_x", (0.50, 0.52, 0.55), 0.62),
    })
    return M


# ----------------------------------------------------------------------------- flat drawing on a display


def load_glyphs(chars="0123456789AOADISAGREESPDLT,"):
    """The letters as plain meshes, once (number drums and tapes are one mesh each)."""
    G.clear()
    todo = []
    for ch in sorted(set(chars)):
        o = e2f.text(f"glyph_{ord(ch)}", ch, 1.0, extrude=0.0, align="LEFT")
        o.data.bevel_depth = 0.0
        todo.append((ch, o))
    outline = e2f.text("glyph_outline", "AOA DISAGREE", 1.0, extrude=0.0, align="CENTER")
    outline.data.bevel_depth, outline.data.fill_mode = 0.0, "NONE"
    outline.data.align_y = "CENTER"
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for ch, o in todo:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        G[ch] = ([(v.co.x, v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], 0.278 if ch in ",I" else 0.556)
        bpy.data.meshes.remove(me)
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new_from_object(outline.evaluated_get(dg))
    nb = {}
    for e in me.edges:
        a, b = e.vertices
        nb.setdefault(a, []).append(b)
        nb.setdefault(b, []).append(a)
    loops, seen = [], set()
    for s in nb:
        if s in seen:
            continue
        loop, cur, prev = [s], s, None
        seen.add(s)
        while True:
            nx = [n for n in nb[cur] if n != prev and n not in seen]
            if not nx:
                break
            prev, cur = cur, nx[0]
            seen.add(cur)
            loop.append(cur)
        loops.append([(me.vertices[i].co.x, me.vertices[i].co.y) for i in loop + loop[:1]])
    G["outline"] = loops
    bpy.data.meshes.remove(me)
    bpy.data.objects.remove(outline)


class Draw:
    """Flat marks on a display: x right, z up, each layer a hair in front of the one before. One mesh per material."""

    def __init__(self, name, col, parent, layer):
        self.name, self.col, self.parent, self.y, self.bms = name, col, parent, -0.00035 * layer, {}

    def bm(self, mat):
        return self.bms.setdefault(mat.name, (bmesh.new(), mat))[0]

    def poly(self, mat, pts):
        bm = self.bm(mat)
        bm.faces.new([bm.verts.new((x, 0, z)) for x, z in pts])

    def rect(self, mat, x0, x1, z0, z1):
        self.poly(mat, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])

    def line(self, mat, pts, w=0.0010):
        rp._ribbon(self.bm(mat), pts, w)

    def frame(self, mat, x0, x1, z0, z1, w=0.0008):
        self.line(mat, [(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0)], w)

    def num(self, mat, body, cap, x, z, align="C"):
        """Digits `cap` tall, centered on height z; x is the middle, left (L) or right (R) end."""
        s = cap / 0.716 * 1.0
        w = sum(G[c][2] for c in body) * s
        x0 = x - (w / 2 if align == "C" else w if align == "R" else 0)
        bm = self.bm(mat)
        for c in body:
            P, faces, adv = G[c]
            vs = [bm.verts.new((x0 + px * s * K, 0, z - cap / 2 + py * s * K)) for px, py in P]
            for f in faces:
                bm.faces.new([vs[i] for i in f])
            x0 += adv * s

    def finish(self, suffix="", parent=None):
        out = []
        for k, (bm, mat) in self.bms.items():
            o = rp._flat(f"{self.name}{suffix}_{k}", bm, self.col, mat)
            o.location = (0, self.y, 0)
            o.parent = parent or self.parent
            o.visible_shadow = False
            out.append(o)
        self.bms = {}
        return out


K = 1.0                                              # glyph size correction, set by measure()


def measure():
    """Letters come out at 0.72 of Blender's size on some fonts and 0.52 on others: measure the digit 1."""
    global K
    P = G["1"][0]
    h = max(p[1] for p in P) - min(p[1] for p in P)
    K = 0.716 / h
    for ch in G:
        if ch != "outline":
            P, f, a = G[ch]
            G[ch] = (P, f, a)


def drive(o, path, index, expr, ctl, prop):
    d = o.driver_add(path, index).driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "v"
    v.type = "SINGLE_PROP"
    v.targets[0].id = ctl
    v.targets[0].data_path = f'["{prop}"]'
    d.expression = expr


def drums(name, col, parent, layer, ctl, prop, cap, x_right, z, mat, kind):
    """A rolling number, right-aligned at x_right: kind "speed" (three drums) or "alt" (thousands, then three)."""
    step = cap * 1.55
    adv = 0.556 * cap / 0.716 * 1.0
    out = []
    hundreds_blank = kind == "speed"
    cols = [("fmod(v,10)", [str(k % 10) for k in range(11)]),
            ("fmod(floor(v/10+0.0001),10)+max(0,fmod(v,10)-9)", [str(k % 10) for k in range(11)]),
            ("fmod(floor(v/100+0.0001),10)+max(0,fmod(v,100)-99)", ([""] if hundreds_blank else ["0"]) + [str(k % 10) for k in range(1, 11)])]
    if kind == "alt":                                # the last two places turn together, in tens
        cols[0] = ("0*v", ["0"])
        cols[1] = ("fmod(v/10,10)", [str(k % 10) for k in range(11)])
        cols[2] = ("fmod(floor(v/100+0.0001),10)+max(0,fmod(v,100)-90)/10", [str(k % 10) for k in range(11)])
        cols.append(("floor(v/1000+0.0001)+max(0,fmod(v,1000)-990)/10", [""] + [str(k) for k in range(1, 21)]))
    for i, (expr, labels) in enumerate(cols):
        g = Draw(f"{name}_dr{i}", col, parent, layer)
        for k, s in enumerate(labels):
            if s:
                g.num(mat, s, cap, x_right - i * adv, k * step, "R")
        for o in g.finish():
            drive(o, "location", 2, f"{z}-({expr})*{step}", ctl, prop)
            out.append(o)
    return out


# ----------------------------------------------------------------------------- a flight display

TAPE_Z0, TAPE_Z1 = -0.066, 0.112
TC = (TAPE_Z0 + TAPE_Z1) / 2
KT = 0.00142                                         # meters of tape per knot
FT = 0.000142                                        # and per foot


def build_display(D, side, parent, loc):
    """One flight display. D["disp"][side]: root, ctl (an empty with ["speed"], ["alt"]), flight / readout (object lists),
    msg {state: thing}, flags."""
    col, M = D["col"], D["M"]
    nm = f"disp_{side}"
    root = e2f.empty(nm, loc, col)
    root.parent = parent
    ctl = e2f.empty(f"{nm}_ctl", (0, 0, 0), col)
    ctl.parent = root
    ctl["speed"], ctl["alt"] = 250.0, 8000.0
    S = {"root": root, "ctl": ctl, "flight": [], "readout": [], "page": "FLIGHT", "msg": "EMPTY"}
    fl = S["flight"]
    w, wd = M["s_white"], M["s_dim"]
    # the attitude picture, level
    d = Draw(nm + "_a", col, root, 1)
    ax, a0, a1 = 0.078, -0.046, 0.112
    cz = (a0 + a1) / 2
    d.rect(M["s_sky"], -ax, ax, cz, a1)
    d.rect(M["s_ground"], -ax, ax, a0, cz)
    for x0, x1 in ((-0.160, -0.108), (0.102, 0.152)):
        d.rect(M["s_tape"], x0, x1, TAPE_Z0, TAPE_Z1)
    d.rect(M["s_tape"], -0.078, 0.078, -0.080, -0.060)
    d.poly(M["s_tape"], [(0.155, TC - 0.060), (0.163, TC - 0.060), (0.168, TC - 0.030), (0.168, TC + 0.030), (0.163, TC + 0.060), (0.155, TC + 0.060)])
    fl += d.finish()
    d = Draw(nm + "_b", col, root, 2)
    d.line(w, [(-ax, cz), (ax, cz)], 0.0012)
    for k in (-20, -15, -10, -5, 5, 10, 15, 20):
        h = 0.0028 * k
        if abs(h) < 0.060:
            r = 0.022 if k % 10 == 0 else 0.010
            d.line(w, [(-r, cz + h), (r, cz + h)], 0.0009)
            if k % 10 == 0 and k != 20:                # (the bank marks are where the upper 20 would be)
                for sx in (-1, 1):
                    d.num(w, str(abs(k)), 0.0052, sx * (r + 0.007), cz + h)
    for a in (-45, -30, -20, -10, 0, 10, 20, 30, 45):
        t, r0 = math.radians(a), 0.067
        r1 = r0 + (0.006 if a % 30 == 0 else 0.0035)
        d.line(w, [(r0 * math.sin(t), cz + r0 * math.cos(t)), (r1 * math.sin(t), cz + r1 * math.cos(t))], 0.0009)
    d.poly(w, [(0, cz + 0.0655), (-0.0035, cz + 0.0595), (0.0035, cz + 0.0595)])
    for k in range(-7, 8):                           # the heading strip
        x = k * 0.0105
        d.line(wd, [(x, -0.060), (x, -0.0655 if k % 2 else -0.064)], 0.0008)
        if k % 3 == 0 and k:
            d.num(wd, str((12 + k) % 36), 0.0062, x, -0.0735)
    d.poly(w, [(0, -0.0605), (-0.003, -0.0555), (0.003, -0.0555)])
    for k, h in ((1, 0.022), (2, 0.040), (6, 0.054)):    # climb rate
        for s in (-1, 1):
            d.line(w, [(0.1555, TC + s * h), (0.1595, TC + s * h)], 0.0009)
    d.line(w, [(0.1555, TC), (0.1665, TC)], 0.0013)
    for x in (-0.026, 0.026):                        # the mode row
        d.line(wd, [(x, 0.1155), (x, 0.1265)], 0.0006)
    d.line(wd, [(-0.078, 0.1145), (0.078, 0.1145)], 0.0006)
    for x0, x1 in ((-0.066, -0.040), (-0.014, 0.014), (0.040, 0.064)):
        d.line(M["s_cyan"], [(x0, 0.1205), (x1, 0.1205)], 0.0030)
    fl += d.finish()
    d = Draw(nm + "_c", col, root, 3)                # the fixed airplane symbol
    for s in (-1, 1):
        wing = [(s * 0.052, cz + 0.0022), (s * 0.020, cz + 0.0022), (s * 0.020, cz - 0.0095), (s * 0.0245, cz - 0.0095), (s * 0.0245, cz - 0.0022), (s * 0.052, cz - 0.0022)]
        d.poly(M["s_black"], wing)
        d.line(w, wing + wing[:1], 0.0008)
    d.rect(w, -0.0024, 0.0024, cz - 0.0024, cz + 0.0024)
    fl += d.finish()
    # the tapes, clipped to their windows and driven by ctl
    tw = mat_clip(nm + "_tw", (0.86, 0.92, 1.0), 0.80, root, TAPE_Z0, TAPE_Z1)
    tr = mat_clip(nm + "_tr", words.RED, 0.60, root, TAPE_Z0, TAPE_Z1)
    tb = mat_clip(nm + "_tb", (0.004, 0.004, 0.004), 1.0, root, TAPE_Z0, TAPE_Z1)
    d = Draw(nm + "_spd", col, root, 2)
    for v in range(40, 481, 10):
        d.line(tw, [(-0.1085, v * KT), (-0.1145, v * KT)], 0.0010)
        if v % 20 == 0:
            d.num(tw, str(v), 0.0088, -0.1185, v * KT, "R")
    d.rect(tr, -0.1060, -0.0975, 340 * KT, 480 * KT)
    spd = d.finish()
    d = Draw(nm + "_spk", col, root, 3)
    for k in range(18):
        z = (340 + 8 * k + 4) * KT
        d.rect(tb, -0.1055, -0.0980, z, z + 4 * KT)
    spd += d.finish()
    for o in spd:
        drive(o, "location", 2, f"{TC}-v*{KT}", ctl, "speed")
    d = Draw(nm + "_alt", col, root, 2)
    for v in range(0, 13001, 100):
        d.line(tw, [(0.1025, v * FT), (0.1085, v * FT)], 0.0010)
        if v % 200 == 0:
            d.num(tw, str(v), 0.0072, 0.1105, v * FT, "L")
    alt = d.finish()
    for o in alt:
        drive(o, "location", 2, f"{TC}-v*{FT}", ctl, "alt")
    fl += spd + alt
    # the number windows
    d = Draw(nm + "_win", col, root, 4)
    for x0, x1, tip in ((-0.166, -0.117, -0.111), (0.109, 0.166, 0.103)):
        box = [(x0, TC - 0.0125), (x1, TC - 0.0125), (x1, TC + 0.0125), (x0, TC + 0.0125)]
        d.poly(M["s_black"], box)
        near = x1 if tip > x1 else x0
        d.poly(w, [(tip, TC), (near, TC - 0.005), (near, TC + 0.005)])
        d.line(w, box + box[:1], 0.0010)
    fl += d.finish()
    dw = mat_clip(nm + "_dw", (0.90, 0.95, 1.0), 1.0, root, TC - 0.0118, TC + 0.0118)
    fl += drums(nm + "_s", col, root, 5, ctl, "speed", 0.0130, -0.1205, TC, dw, "speed")
    fl += drums(nm + "_h", col, root, 5, ctl, "alt", 0.0112, 0.1640, TC, dw, "alt")
    # the big-number page
    P = S["readout"]
    d = Draw(nm + "_ro", col, root, 1)
    for z in (0.066, -0.022):
        d.rect(M["s_tape"], -0.160, 0.160, z - 0.039, z + 0.039)
    P += d.finish()
    for z, prop, kind, a, b in ((0.066, "speed", "speed", "IAS", "KT"), (-0.022, "alt", "alt", "ALT", "FT")):
        for body, zz, c in ((a, z + 0.020, 0.0200), (b, z - 0.022, 0.0150)):
            o = flat_text(f"{nm}_{body}", body, c, (-0.150, -0.0010, zz), M["s_cyan"] if c > 0.016 else M["s_dim"], col, root, "LEFT")
            P.append(o)
        m = mat_clip(f"{nm}_r{prop}", (0.90, 0.95, 1.0), 1.05, root, z - 0.036, z + 0.036)
        P += drums(f"{nm}_r{prop}", col, root, 3, ctl, prop, 0.0560 if kind == "speed" else 0.0460, 0.146, z, m, kind)
    for o in P:
        o.hide_render = o.hide_viewport = True
    # the message area: a quiet frame, then the message in its four looks
    mx, mz, mw, mh = MSG
    d = Draw(nm + "_mf", col, root, 2)
    d.frame(M["s_dim"], mx - mw / 2, mx + mw / 2, mz - mh / 2, mz + mh / 2, 0.0007)
    d.finish()
    S["on"] = mat_add(nm + "_msg_on", words.AMBER, 0.62)
    flat_text(nm + "_msg", "AOA DISAGREE", 0.0160, (mx, -0.0030, mz), S["on"], col, root)
    S["ghost"] = mat_add(nm + "_msg_ghost", (0.72, 0.80, 0.90), 0.72)
    g = Draw(nm + "_ghost", col, root, 8)
    s = 0.0160 / CAP_TXT
    for loop in G["outline"]:
        for a, b in dashes([(mx + x * s, mz + y * s) for x, y in loop], 0.0019, 0.0013):
            g.line(S["ghost"], [a, b], 0.00075)
    g.finish()
    S["x"] = []
    hx, hz = mw / 2 - 0.006, mh / 2 - 0.003
    for k, sgn in enumerate((1, -1)):
        g = Draw(f"{nm}_x{k}", col, root, 10 + k)
        L = math.hypot(2 * hx, 2 * hz)
        g.rect(M["s_x"], 0, L, -0.0013, 0.0013)
        o = g.finish()[0]
        o.location = (mx - hx, o.location.y, mz + sgn * hz)
        o.rotation_euler = (0, sgn * math.atan2(hz, hx), 0)
        o.scale = (0.0001, 1, 1)
        o.hide_render = o.hide_viewport = True
        S["x"].append(o)
    # the flags: boxed words over the two tapes
    S["flags"] = []
    for body, x in (("SPD", -0.134), ("ALT", 0.128)):
        e = e2f.empty(f"{nm}_flag_{body}", (x, 0, TC + 0.042), col)
        e.parent = root
        g = Draw(f"{nm}_fl_{body}", col, e, 9)
        g.rect(M["s_black"], -0.021, 0.021, -0.0120, 0.0120)
        g.frame(w, -0.021, 0.021, -0.0120, 0.0120, 0.0012)
        g.finish()
        flat_text(f"{nm}_ft_{body}", body, 0.0125, (0, -0.0040, 0), M["s_white"], col, e)
        e.scale = (0.0001,) * 3
        S["flags"].append(e)
    # the glass, and the dark screen behind everything
    for key, y in (("d_screen", 0.0), ("d_cover", -0.0062)):
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((x * DW / 2, 0, z * DH / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        o = rp._flat(f"{nm}_{key}", bm, col, M[key])
        o.location = (0, y, 0)
        o.parent = root
        o.visible_shadow = False
    D["disp"][side] = S
    return S


CAP_TXT = CAP


def dashes(loop, dash, gap):
    """Cut a closed polyline into short straight dashes."""
    out, pos, on, left, start = [], 0.0, True, dash, loop[0]
    for a, b in zip(loop, loop[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        t = 0.0
        while L - t > left:
            t += left
            p = (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L)
            if on:
                out.append((start, p))
            on, left, start = not on, gap if on else dash, p
        left -= L - t
        if on and L > 1e-7 and math.hypot(b[0] - start[0], b[1] - start[1]) > 2e-4:
            out.append((start, b))
            start = b
    return out


def flat_text(name, body, cap, loc, mat, col, parent, align="CENTER"):
    """Letters `cap` tall facing -Y, centered in height on loc."""
    o = e2f.text(name, body, cap / CAP, loc, 0, col, mat, extrude=0.0, align=align)
    o.data.bevel_depth = 0.0
    o.data.align_y = "CENTER"
    o.parent = parent
    o.visible_shadow = False
    return o


def lay_text(name, body, cap, at, up, normal, mat, col, parent=None, align="CENTER"):
    """Letters lying on any surface: `up` is where their tops point."""
    N = Vector(normal).normalized()
    T = Vector(up)
    T = (T - N * T.dot(N)).normalized()
    X = T.cross(N)
    o = e2f.text(name, body, cap / CAP, (0, 0, 0), 0, col, mat, extrude=0.0, align=align)
    o.data.bevel_depth = 0.0
    o.data.align_y = "CENTER"
    m = Matrix((X, T, N)).transposed().to_4x4()
    m.translation = Vector(at) + N * 0.0006
    o.matrix_local = m
    if parent is not None:
        o.parent = parent
    return o


# ----------------------------------------------------------------------------- the throttle drum's own frame


def arc(theta, x=0.0, lift=0.0):
    """A point on the drum, and the axes there: across (X), forward along the surface, outward."""
    t = math.radians(theta)
    N = Vector((0, math.sin(t), math.cos(t)))
    return Vector((x, QY, QZ)) + N * (QR + lift), Vector((0, math.cos(t), -math.sin(t))), N


def rotm(T, N):
    return Matrix((Vector(T).cross(Vector(N)), T, N)).transposed()


def arc_strip(P, key, x0, x1, a0, a1, lift=0.0006, n=24):
    bm = P.bm(key)
    rows = []
    for k in range(n + 1):
        p, _, _ = arc(a0 + (a1 - a0) * k / n, 0, lift)
        rows.append((bm.verts.new((x0, p.y, p.z)), bm.verts.new((x1, p.y, p.z))))
    for (a, b), (c, d) in zip(rows, rows[1:]):
        bm.faces.new((a, c, d, b))


def slope(x, s, lift=0.0):
    """A point on the switch panel: s meters forward of its aft edge."""
    T = (SLOPE1 - SLOPE0).normalized()
    N = Vector((0, -T.z, T.y))
    return Vector((x, SLOPE0.y, SLOPE0.z)) + T * s + N * lift, T, N


def knob(A, at, n, r, h, key="r_knob", line=True, seg=24):
    """A round knob standing on a surface with normal n."""
    at, n = Vector(at), Vector(n).normalized()
    A.lathe(key, [(0, 0), (0, r * 1.12), (h * 0.25, r * 1.12), (h * 0.3, r), (h * 0.92, r * 0.94), (h, r * 0.84), (h, 0)], at, n, seg)
    if line:
        s = n.cross(Vector((1, 0, 0))).normalized()
        A.P.box("d_white", (r * 0.16, r * 0.9, h * 0.06), at + n * h + s * r * 0.45, rotm(s, n))


def button(A, at, T, N, w, h, key="d_lens"):
    A.P.box("d_slot", (w * 1.16, h * 1.2, 0.0010), Vector(at) + N * 0.0004, rotm(T, N))
    A.P.box(key, (w, h, 0.0045), Vector(at) + N * 0.0022, rotm(T, N))


# ----------------------------------------------------------------------------- soft things


def cushion(name, col, mat, size, loc, rot=(0, 0, 0), puff=0.25, n=5.0, seams=(), parent=None, cuts=30):
    """A stuffed cushion `size` (x, y, z): rounded, fuller in the middle, with sewn channels at the given x (-1..1)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    thin = min(range(3), key=lambda i: size[i])
    o1, o2 = [i for i in range(3) if i != thin]
    for v in bm.verts:
        p = v.co.copy()
        m = max(abs(c) for c in p)
        q = (sum(abs(c) ** n for c in p)) ** (1 / n)
        p = p * (m / q)
        full = (1 - p[o1] ** 2) * (1 - p[o2] ** 2)
        g = sum(math.exp(-((p[0] - s) / 0.035) ** 2) for s in seams)
        p[thin] *= (1 - puff) + puff * full ** 0.6 - 0.10 * g
        v.co = Vector((p[i] * size[i] / 2 for i in range(3)))
    o = e2f._finish(name, bm, col, 60, 0.0, [mat])
    o.location = loc
    o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    return o


def build_seat(D, x, name):
    """A pilot seat: rails, pedestal, cushions, a headrest, two armrests and an open harness."""
    col, M = D["col"], D["M"]
    s = 1 if x > 0 else -1
    A = rp.Piece(name, col, M, (x, 0, F))
    r = A.root
    for sx in (-0.15, 0.15):
        A.box("r_alu", (0.045, 0.86, 0.022), (sx, -0.13, 0.011), r=0.003)
        A.box("d_slot", (0.016, 0.84, 0.003), (sx, -0.13, 0.0225))
        A.box("d_frame", (0.050, 0.40, 0.12), (sx, -0.13, 0.085), r=0.008)
    A.box("d_frame", (0.34, 0.34, 0.16), (0, -0.13, 0.225), r=0.02, seg=3)
    A.box("d_black", (0.20, 0.30, 0.10), (0, -0.13, 0.12), r=0.012)
    A.box("d_frame", (0.47, 0.47, 0.045), (0, -0.115, 0.325), r=0.018, seg=3)
    A.box("d_black", (0.020, 0.10, 0.018), (s * -0.20, 0.10, 0.30), r=0.005)           # the slide handle
    tilt = math.radians(-11)
    up, back = Vector((0, math.sin(tilt), math.cos(tilt))), Vector((0, -math.cos(tilt), math.sin(tilt)))
    base = Vector((0, -0.335, 0.37))
    Rb = Matrix.Rotation(-tilt, 3, "X")
    for h, w in ((0.34, 0.46),):
        A.box("d_frame", (w, 0.035, 0.66), base + up * h + back * 0.062, r=0.016, rot=(-tilt, 0, 0), seg=3)
    for w, h, h0, t, kk in ((0.36, 0.50, 0.36, 0.006, "d_black"), (0.27, 0.20, 0.20, 0.022, "d_side"), (0.285, 0.018, 0.305, 0.026, "d_black")):
        A.box(kk, (w, t, h), base + up * h0 + back * (0.0795 + t / 2), r=min(0.006, t * 0.4), rot=(-tilt, 0, 0), seg=3)
    for sx in (-1, 1):
        for h0 in (0.05, 0.64):
            A.lathe("bolt", [(0, 0), (0, 0.0095), (0.005, 0.0085), (0.005, 0)], base + up * h0 + back * 0.0795 + Vector((sx * 0.205, 0, 0)), back, 20)
    for sx in (-1, 1):
        A.cyl("r_alu", base + up * 0.66 + Vector((sx * 0.07, 0, 0)) + back * 0.045, base + up * 0.80 + Vector((sx * 0.07, 0, 0)) + back * 0.045, 0.008)
        # armrests on their hinges
        q = base + up * 0.24 + Vector((sx * 0.262, 0, 0)) + back * 0.05
        A.cyl("r_alu", q - Vector((sx * 0.035, 0, 0)), q + Vector((sx * 0.022, 0, 0)), 0.020)
        A.box("d_frame", (0.034, 0.30, 0.030), q + Vector((0, 0.15, 0.0)), r=0.008)
        # shoulder belts, hanging down the front of the back cushion, and the lap belt
        belt = [base + up * 0.675 + Vector((sx * 0.060, 0, 0)) + back * 0.06, base + up * 0.690 + Vector((sx * 0.060, 0, 0)) - back * 0.005, base + up * 0.62 + Vector((sx * 0.062, 0, 0)) - back * 0.068,
                base + up * 0.40 + Vector((sx * 0.072, 0, 0)) - back * 0.082, base + up * 0.17 + Vector((sx * 0.088, 0, 0)) - back * 0.078, base + up * 0.135 + Vector((sx * 0.100, 0.03, 0)) - back * 0.085]
        ribbon3(A.P, "d_strap", fillet(belt, 0.05, 6), 0.044, 0.0026, Vector((1, 0, 0)))
        A.box("bright", (0.040, 0.030, 0.008), belt[-1] + Vector((0, 0.012, 0.004)), r=0.003)
        lap = [Vector((sx * 0.225, -0.27, 0.375)), Vector((sx * 0.215, -0.21, 0.475)), Vector((sx * 0.13, -0.15, 0.497)), Vector((sx * 0.045, -0.115, 0.503))]
        ribbon3(A.P, "d_strap", fillet(lap, 0.05, 6), 0.044, 0.0026, Vector((0, 1, 0)))
    A.lathe("bright", [(0, 0), (0, 0.023), (0.008, 0.023), (0.010, 0.020), (0.010, 0.010), (0.008, 0.009), (0.008, 0)], (0, -0.112, 0.504), (0, 0, 1), 32)
    A.finish()
    cushion(name + "_pan", col, M["d_fabric"], (0.455, 0.475, 0.135), (0, -0.105, 0.420), (math.radians(3), 0, 0), 0.22, 5, (-0.58, 0.58), r)
    cushion(name + "_back", col, M["d_fabric"], (0.445, 0.115, 0.62), base + up * 0.36, (-tilt, 0, 0), 0.25, 5, (-0.56, 0.56), r)
    for sx in (-1, 1):
        cushion(f"{name}_bol{sx}", col, M["d_side"], (0.070, 0.135, 0.46), base + up * 0.30 + Vector((sx * 0.205, 0.022, 0)), (-tilt, 0, sx * 0.25), 0.25, 4, (), r, 14)
        cushion(f"{name}_arm{sx}", col, M["d_side"], (0.056, 0.30, 0.042), base + up * 0.24 + Vector((sx * 0.262, 0.115, 0.032)), (0, 0, 0), 0.2, 5, (), r, 14)
    cushion(name + "_head", col, M["d_side"], (0.27, 0.085, 0.165), base + up * 0.785 - back * 0.005, (-tilt, 0, 0), 0.28, 4, (), r, 18)
    return r


def ribbon3(P, key, pts, w, t, side):
    """A flat strap along 3D points, w wide along `side`."""
    bm = P.bm(key)
    pts = [Vector(p) for p in pts]
    rows = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        s = (side - d * side.dot(d)).normalized()
        n = d.cross(s).normalized() * t / 2
        s = s * w / 2
        rows.append([bm.verts.new(q) for q in (p - s - n, p + s - n, p + s + n, p - s + n)])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))


def build_jump(D):
    """The third, fold-down seat behind the console: a pan hinged on a floor-standing frame."""
    col, M = D["col"], D["M"]
    A = rp.Piece("jump", col, M, (0, -1.02, F))
    for sx in (-1, 1):
        A.tube("d_frame", [(sx * 0.19, 0.0, 0.0), (sx * 0.19, 0.0, 0.84), (sx * 0.10, 0.0, 0.90)], 0.014, 0.05)
        A.box("d_frame", (0.07, 0.10, 0.010), (sx * 0.19, 0, 0.005), r=0.003)
        A.cyl("d_frame", (sx * 0.17, 0.0, 0.20), (sx * 0.17, 0.27, 0.395), 0.009)
        A.cyl("bright", (sx * 0.155, 0.0, 0.415), (sx * 0.205, 0.0, 0.415), 0.016)
        lap = [Vector((sx * 0.17, 0.03, 0.47)), Vector((sx * 0.12, 0.09, 0.497)), Vector((sx * 0.025, 0.13, 0.500))]
        ribbon3(A.P, "d_strap", fillet(lap, 0.03, 5), 0.040, 0.0026, Vector((0, 1, 0)))
    A.cyl("d_frame", (-0.10, 0, 0.90), (0.10, 0, 0.90), 0.014)
    A.cyl("d_frame", (-0.19, 0, 0.14), (0.19, 0, 0.14), 0.011)
    A.box("d_frame", (0.35, 0.34, 0.018), (0, 0.175, 0.412), r=0.006)
    A.box("bright", (0.055, 0.040, 0.010), (0, 0.135, 0.503), r=0.004)
    A.finish()
    cushion("jump_pan", col, M["d_fabric"], (0.345, 0.335, 0.075), (0, 0.175, 0.455), (0, 0, 0), 0.25, 5, (), A.root, 18)
    cushion("jump_back", col, M["d_fabric"], (0.335, 0.070, 0.33), (0, 0.030, 0.695), (0, 0, 0), 0.25, 5, (), A.root, 18)


# ----------------------------------------------------------------------------- the control columns


def build_column(D, side):
    """A column on its floor pivot with its W-shaped wheel. D["col_root"][side] rocks it (the pivot is at the floor)."""
    col, M = D["col"], D["M"]
    s = -1 if side == "L" else 1                      # the outboard side
    x = s * SEAT_X
    py, pz = COL_PIVOT
    hy, hz = HUB[0] - py, HUB[1] - pz
    A = rp.Piece(f"column_{side}", col, M, (x, py, pz))
    A.tube("d_body", [(0, 0, 0.0), (0, 0.010, 0.30), (0, 0.000, hz - 0.085), (0, hy + 0.050, hz - 0.008)], 0.027, 0.12, 24)
    A.lathe("d_black", [(0, 0), (0, 0.033), (0.045, 0.033), (0.045, 0)], (0, 0.008, 0.32), (0, 0, 1), 32)
    A.box("d_black", (0.046, 0.060, 0.095), (0, 0.058, 0.40), r=0.010, seg=3)           # the shaker motor on its clamp
    A.cyl("steel", (0, 0.085, 0.37), (0, 0.085, 0.43), 0.019)
    A.cyl("rubber", (0, 0.075, 0.37), (0, 0.040, 0.10), 0.004)
    n = Vector((0, -math.cos(math.radians(24)), math.sin(math.radians(24))))           # the wheel's plane leans away from the pilot
    up = Vector((0, math.sin(math.radians(24)), math.cos(math.radians(24))))
    c = Vector((0, hy, hz))
    A.cyl("d_body", c - n * 0.085, c - n * 0.010, 0.026)
    X = Vector((1, 0, 0))

    def at(u, v, w=0.0):
        return c + X * u + up * v + n * w

    # the W: arms dip away from the hub, then the two horns rise and lean in
    for sx in (-1, 1):
        path = [at(sx * 0.018, 0.004), at(sx * 0.072, -0.020, 0.004), at(sx * 0.128, -0.030, 0.010), at(sx * 0.160, 0.018, 0.016), at(sx * 0.157, 0.086, 0.020), at(sx * 0.134, 0.135, 0.022)]
        A.P.sweep("d_grip", fillet(path, 0.035, 8), 0.0145, 20)
        grip = fillet([at(sx * 0.1585, 0.004, 0.0150), at(sx * 0.1605, 0.018, 0.016), at(sx * 0.157, 0.086, 0.020), at(sx * 0.139, 0.124, 0.022)], 0.02, 8)
        A.P.sweep("d_grip", grip, 0.0178, 20)
        for k in range(4):                              # finger swells
            A.P.sphere("d_grip", at(sx * (0.1595 - 0.0008 * k), 0.022 + 0.021 * k, 0.0105), 0.0175, 20)
        A.P.sphere("d_grip", at(sx * 0.134, 0.136, 0.022), 0.0185, 24)
        # the horn's head: a switch block facing the pilot
        b = at(sx * 0.137, 0.128, 0.036)
        A.box("d_black", (0.030, 0.038, 0.016), b, r=0.005, rot=rotm(up, n).to_euler(), seg=3)
    b = at(s * 0.137, 0.128, 0.044)                     # the thumb trim switch: two small ridged rockers, outboard horn only
    for dx in (-0.0062, 0.0062):
        A.box("d_guard", (0.0100, 0.0215, 0.0085), b + X * dx + n * 0.0030, r=0.003, rot=rotm(up, n).to_euler())
        for k in (-1, 0, 1):
            A.P.box("d_black", (0.0094, 0.0011, 0.0012), b + X * dx + n * 0.0074 + up * 0.0055 * k, rotm(up, n))
    b = at(-s * 0.137, 0.128, 0.044)
    A.lathe("r_mid", [(0, 0), (0, 0.0075), (0.005, 0.0075), (0.006, 0.006), (0.006, 0)], b, n, 20)
    # the hub: a soft-edged boss with a clip plate
    A.box("d_grip", (0.118, 0.084, 0.046), at(0, 0.004, 0.006), r=0.016, rot=rotm(up, n).to_euler(), seg=4)
    A.box("d_black", (0.088, 0.060, 0.006), at(0, 0.004, 0.030), r=0.002, rot=rotm(up, n).to_euler())
    A.box("r_alu", (0.040, 0.010, 0.008), at(0, 0.030, 0.036), r=0.002, rot=rotm(up, n).to_euler())
    for sx in (-1, 1):
        A.lathe("bright", [(0, 0), (0, 0.0032), (0.0016, 0.0026), (0.0016, 0)], at(sx * 0.037, -0.019, 0.033), n, 14)
    A.finish()
    D["col_root"][side] = A.root
    # the rubber boot stays with the floor
    B = rp.Piece(f"boot_{side}", col, M, (x, py, F))
    prof = [(0, 0.0), (0, 0.085), (0.008, 0.085)]
    for k in range(5):
        prof += [(0.012 + 0.016 * k, 0.074 - 0.008 * k), (0.020 + 0.016 * k, 0.062 - 0.008 * k)]
    B.lathe("rubber", prof + [(0.100, 0.029), (0.100, 0)], (0, 0, 0), (0, 0, 1), 40)
    for sx in (-1, 1):                                  # rudder pedals
        for dy, k in ((0.0, "d_black"),):
            B.box("d_black", (0.016, 0.016, 0.26), (sx * 0.115, 0.205, 0.31), r=0.004, rot=(math.radians(-8), 0, 0))
            B.box(k, (0.095, 0.014, 0.125), (sx * 0.115, 0.165 + dy, 0.17), r=0.005, rot=(math.radians(-24), 0, 0))
            for j in range(4):
                B.P.box("r_mid", (0.080, 0.003, 0.005), (sx * 0.115, 0.146 + 0.011 * j, 0.130 + 0.026 * j), (math.radians(-24), 0, 0))
    B.finish()


# ----------------------------------------------------------------------------- the console


def build_lever(D, name, x, theta, build):
    """An arm on the drum's axis; its root turns about X. build(A) draws it pointing straight up."""
    A = rp.Piece(name, D["col"], D["M"], (x, QY, QZ))
    build(A)
    A.finish()
    A.root.rotation_euler = (-math.radians(theta), 0, 0)
    return A.root


def build_wheel(D, side):
    """A trim wheel; +h is its outer face. D["wheel"][side] turns about X, D["handle"][side] folds (rotation about its Y)."""
    col, M = D["col"], D["M"]
    s = -1 if side == "L" else 1
    R = WHEEL_R
    A = rp.Piece(f"trimwheel_{side}", col, M, (s * WHEEL_X, *WHEEL_C))
    ax = Vector((s, 0, 0))
    A.lathe("d_wheel", [(0, 0), (0, R - 0.006), (0.005, R), (0.029, R), (0.034, R - 0.006), (0.034, R - 0.027), (0.031, R - 0.031), (0.026, R - 0.034), (0.026, 0.036), (0.033, 0.031), (0.036, 0.027), (0.036, 0)], (0, 0, 0), ax, 96)
    for k in range(36):                                 # the ribbed rim
        t = 2 * math.pi * k / 36
        A.P.cyl("d_wheel", (s * 0.004, R * math.sin(t), R * math.cos(t)), (s * 0.030, R * math.sin(t), R * math.cos(t)), 0.0026, 8)
    for k in range(6):                                  # lightening recesses in the web
        t = 2 * math.pi * (k + 0.5) / 6
        A.P.cyl("d_slot", (s * 0.0255, 0.063 * math.sin(t), 0.063 * math.cos(t)), (s * 0.0264, 0.063 * math.sin(t), 0.063 * math.cos(t)), 0.0135, 28)
    A.lathe("bright", [(0, 0), (0, 0.011), (0.004, 0.011), (0.006, 0.008), (0.006, 0)], (s * 0.036, 0, 0), ax, 6)
    for t in (0.0,):                                    # the white stripe: web, rim face, and over the edge
        w = 0.0135
        A.P.box("d_white", (0.0012, w, 0.056), (s * 0.0264, 0, 0.065))
        A.P.box("d_white", (0.0012, w, 0.020), (s * 0.0344, 0, R - 0.0165))
        A.box("d_white", (0.031, w, 0.0050), (s * 0.017, 0, R + 0.0020), r=0.0015)
    A.P.box("d_slot", (0.0014, 0.026, 0.086), (s * 0.0262, 0, -0.063))                   # the handle's pocket
    A.finish()
    H = rp.Piece(f"trimhandle_{side}", col, M, (s * 0.030, 0, -0.101), parent=A.root)
    H.cyl("bright", (0, -0.014, 0), (0, 0.014, 0), 0.0050, 14)
    H.cyl("bright", (0, 0, 0), (0, 0, 0.018), 0.0058, 16)
    H.lathe("d_grip", [(0, 0), (0, 0.0085), (0.004, 0.0105), (0.040, 0.0118), (0.052, 0.0108), (0.057, 0.0075), (0.057, 0)], (0, 0, 0.016), (0, 0, 1), 28)
    H.finish()
    D["wheel"][side], D["handle"][side] = A.root, H.root


def module(A, x0, x1, y0, y1, z, rnd, kind, T=Vector((0, 1, 0)), N=Vector((0, 0, 1))):
    """One radio-style panel on the rear console."""
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    A.box("d_mod", (w - 0.003, h - 0.003, 0.008), (cx, cy, z + 0.002), r=0.0015)
    t = z + 0.006
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.lathe("bright", [(0, 0), (0, 0.0030), (0.0012, 0.0026), (0.0012, 0)], (cx + sx * (w / 2 - 0.007), cy + sy * (h / 2 - 0.007), t), N, 10)
    if kind == 0:                                       # two windows, a transfer key, two knobs
        for sx in (-1, 1):
            A.P.box("r_win", (w * 0.30, 0.017, 0.002), (cx + sx * w * 0.26, cy + h * 0.20, t + 0.0005))
            lay_text(f"{A.name}_w{cx:.2f}{cy:.2f}{sx}", f"{rnd.randint(118, 135)}.{rnd.randint(10, 95)}", 0.0085, (cx + sx * w * 0.26, cy + h * 0.20, t + 0.0018), T, N, A.M["s_digit"], A.col, A.root)
            knob(A, (cx + sx * w * 0.26, cy - h * 0.20, t), N, 0.0095, 0.018)
        button(A, (cx, cy + h * 0.20, t), T, N, 0.016, 0.011)
    elif kind == 1:                                     # rows of keys
        for i in range(6):
            for j in range(2):
                button(A, (cx + (i - 2.5) * w * 0.135, cy + (j - 0.5) * h * 0.38, t), T, N, 0.0125, 0.0115, "r_mid" if (i + j) % 5 else "d_lens")
    elif kind == 2:                                     # knobs and toggles
        for i in range(3):
            knob(A, (cx + (i - 1) * w * 0.29, cy + h * 0.14, t), N, 0.0100, 0.016)
            p = Vector((cx + (i - 1) * w * 0.29, cy - h * 0.27, t))
            A.lathe("bright", [(0, 0), (0, 0.0052), (0.003, 0.0052), (0.003, 0)], p, N, 6)
            A.cyl("bright", p, p + N * 0.016 + T * 0.005, 0.0018, 10, 0.0028)
    else:                                               # a keypad and one window
        A.P.box("r_win", (w * 0.38, 0.018, 0.002), (cx - w * 0.22, cy + h * 0.18, t + 0.0005))
        lay_text(f"{A.name}_k{cx:.2f}{cy:.2f}", f"{rnd.randint(2000, 2777)}", 0.0095, (cx - w * 0.22, cy + h * 0.18, t + 0.0018), T, N, A.M["s_digit"], A.col, A.root)
        knob(A, (cx - w * 0.22, cy - h * 0.22, t), N, 0.0105, 0.018)
        for i in range(4):
            for j in range(3):
                button(A, (cx + w * (0.10 + 0.105 * i), cy + (j - 1) * h * 0.27, t), T, N, 0.0105, 0.0125, "r_mid")


def build_console(D):
    """The center console: displays' keyboards, the throttle drum with its levers, the switch panel, radios, trim wheels."""
    col, M = D["col"], D["M"]
    A = rp.Piece("console", col, M)
    side = [(0.745, F), (0.745, F + 0.625), (0.555, F + 0.535)]
    side += [tuple(arc(TH_FWD + (TH_AFT - TH_FWD) * k / 28)[0].yz) for k in range(29)]
    side += [(SLOPE0.y, SLOPE0.z), (-0.455, SLOPE0.z), (-0.455, F)]
    body = e2f.prism("console_body", side, -0.168, 0.168, col, M["d_body"], 0.003)
    body.parent = A.root
    N, T = Vector((0, 0, 1)), Vector((0, 1, 0))
    for sx in (-1, 1):                                  # quiet details on the flanks
        A.box("d_mod", (0.004, 0.40, 0.26), (sx * 0.1695, -0.20, F + 0.24), r=0.0015)
        for y in (-0.38, -0.02):
            for z in (0.13, 0.35):
                A.lathe("bright", [(0, 0), (0, 0.005), (0.002, 0.004), (0.002, 0)], (sx * 0.1715, y, F + z), (sx, 0, 0), 12)
    # the two keyboards in front of the drum
    a, b = Vector((0, 0.570, F + 0.542)), Vector((0, 0.738, F + 0.6215))
    Tc = (b - a).normalized()
    Nc = Vector((0, -Tc.z, Tc.y))
    for sx in (-1, 1):
        c = (a + b) / 2 + Vector((sx * 0.081, 0, 0))
        A.box("d_mod", (0.150, 0.172, 0.014), c + Nc * 0.004, r=0.004, rot=rotm(Tc, Nc).to_euler())
        A.P.box("r_win", (0.104, 0.062, 0.002), c + Tc * 0.046 + Nc * 0.0115, rotm(Tc, Nc))
        for k in range(5):
            wid = (0.050, 0.074, 0.036, 0.066, 0.044)[k]
            A.P.box("s_dim", (wid, 0.0026, 0.0005), c + Tc * (0.068 - 0.011 * k) + Vector((-0.045 + wid / 2, 0, 0)) + Nc * 0.0130, rotm(Tc, Nc))
        for i in range(7):
            for j in range(5):
                button(A, c + Vector(((i - 3) * 0.0190, 0, 0)) + Tc * (-0.002 - 0.0165 * j) + Nc * 0.011, Tc, Nc, 0.0135, 0.0112, "r_mid" if i < 5 else "r_knob")
    # slots on the drum
    for x, w, t0, t1 in ((-0.088, 0.009, 34, -26), (-0.033, 0.010, 40, -24), (0.033, 0.010, 40, -24), (0.101, 0.011, 44, -27)):
        arc_strip(A.P, "d_slot", x - w / 2, x + w / 2, t0, t1)
    arc_strip(A.P, "d_mod", 0.0625, 0.0935, 45, -29, 0.0004)
    arc_strip(A.P, "d_mod", 0.1080, 0.1400, 45, -29, 0.0004)
    for nme, th in DETENT.items():                      # the flap gate: a notch and a number for every stop
        p, t, n = arc(th, 0.1085, 0.0012)
        A.P.box("d_white", (0.0060, 0.0016, 0.0006), p + Vector((0.0025, 0, 0)), rotm(t, n))
        A.box("d_black", (0.0060, 0.0060, 0.0050), arc(th + 3.6, 0.0935, 0.002)[0], r=0.001, rot=rotm(t, n).to_euler())
        p, t, n = arc(th, 0.1300, 0.0008)
        lay_text(f"flap_{nme}", nme, 0.0088, p, t, n, M["d_mark"], col, A.root)
    p, t, n = arc(36.0, 0.078, 0.0008)
    lay_text("flap_word", "FLAP", 0.0066, p, t, n, M["d_mark"], col, A.root)
    # the trim indicator beside the left wheel (and its twin on the right edge)
    a0, a1 = TRIM_TH
    th = lambda u: a0 + (a1 - a0) * u / 17.0            # noqa: E731
    arc_strip(A.P, "d_black", -0.1655, -0.1030, a0 + 7.5, a1 - 7.5, 0.0005)
    arc_strip(A.P, "d_slot", -0.1400, -0.1310, a0 + 2, a1 - 2, 0.0009)
    arc_strip(A.P, "d_green", -0.1305, -0.1268, th(3.0), th(8.5), 0.0010)
    for u in range(0, 18):
        p, t, n = arc(th(u), -0.1228 if u % 5 == 0 else -0.1240, 0.0010)
        A.P.box("d_mark", (0.0080 if u % 5 == 0 else 0.0045, 0.0010, 0.0005), p, rotm(t, n))
        if u % 5 == 0:
            p, t, n = arc(th(u), -0.1105, 0.0008)
            lay_text(f"trim_{u}", str(u), 0.0070, p, t, n, M["d_mark"], col, A.root)
    for body_, u in (("NOSE DN", -1.55), ("NOSE UP", 18.45)):
        p, t, n = arc(th(u), -0.1345, 0.0008)
        lay_text("trim_" + body_, body_, 0.0056, p, t, n, M["d_mark"], col, A.root)
    # the switch panel behind the drum
    L = (SLOPE1 - SLOPE0).length
    p, T1, N1 = slope(0, L / 2, 0.0015)
    A.box("d_mod", (0.325, L - 0.010, 0.005), p, r=0.0015, rot=rotm(T1, N1).to_euler())
    p, _, _ = slope(0.088, L / 2 + 0.002, 0.0042)
    A.box("d_black", (0.146, L - 0.022, 0.003), p, r=0.0012, rot=rotm(T1, N1).to_euler())
    lay_text("lbl_stab", "STAB TRIM", 0.0105, slope(0.088, L - 0.0285, 0.0057)[0], T1, N1, M["d_mark"], col, A.root)
    for body_, s_ in (("NORMAL", 0.088), ("CUTOUT", 0.050)):
        lay_text("lbl_" + body_, body_, 0.0064, slope(0.088, s_, 0.0057)[0], T1, N1, M["d_mark"], col, A.root)
        for sx in (-1, 1):
            A.P.box("d_mark", (0.0035, 0.0009, 0.0004), slope(0.088 + sx * 0.0215, s_, 0.0059)[0], rotm(T1, N1))
    # the two engine start levers and a knob on the panel's left
    for x in (-0.030, -0.068):
        A.P.box("d_slot", (0.009, 0.060, 0.001), slope(x, 0.080, 0.0046)[0], rotm(T1, N1))
        q = slope(x, 0.098, 0.004)[0]
        A.cyl("d_lever", q, q + N1 * 0.034 + T1 * 0.004, 0.0038, 14)
        A.box("d_grip", (0.022, 0.015, 0.017), q + N1 * 0.040 + T1 * 0.005, r=0.005, rot=rotm(T1, N1).to_euler(), seg=3)
    knob(A, slope(-0.120, 0.090, 0.004)[0], N1, 0.0140, 0.020)
    for x in (-0.135, -0.105):
        button(A, slope(x, 0.040, 0.0042)[0], T1, N1, 0.014, 0.012, "r_mid")
    # the rear console's panels
    rnd = random.Random(8)
    ys = (0.022, -0.072, -0.160, -0.248, -0.348, -0.445)
    kinds = ((0, 0), (1, 3), (2, 1), (3, 2), (1, 0))
    for (y1, y0), ks in zip(zip(ys, ys[1:]), kinds):
        for i, k in enumerate(ks):
            module(A, -0.160 + 0.160 * i, 0.160 * i, y0, y1, SLOPE0.z, rnd, k)
    # the wheels' axle housings
    for s in (-1, 1):
        A.lathe("d_body", [(0, 0), (0, 0.050), (0.006, 0.050), (0.007, 0.044), (0.007, 0)], (s * 0.168, *WHEEL_C), (s, 0, 0), 40)
    A.finish()
    D["console"] = A.root

    def thrust(B):
        B.box("d_lever", (0.0075, 0.022, 0.150), (0, 0, QR + 0.030), r=0.002)
        B.box("d_lever", (0.046, 0.030, 0.026), (0, 0.002, QR + 0.114), r=0.010, seg=4)
        B.box("d_grip", (0.047, 0.022, 0.018), (0, -0.0075, QR + 0.114), r=0.007, seg=3)
        B.box("r_mid", (0.0060, 0.012, 0.060), (0, 0.022, QR + 0.086), r=0.002)
        B.box("d_grip", (0.030, 0.012, 0.012), (0, 0.026, QR + 0.060), r=0.004, seg=3)

    def speedbrake(B):
        B.box("d_lever", (0.0065, 0.018, 0.120), (0, 0, QR + 0.010), r=0.002)
        B.box("d_grip", (0.030, 0.017, 0.036), (-0.002, 0, QR + 0.084), r=0.007, seg=4)

    def flap(B):
        B.box("d_lever", (0.0080, 0.017, 0.110), (0, 0, QR + 0.008), r=0.002)
        B.box("r_alu", (0.014, 0.022, 0.012), (0, 0, QR + 0.008), r=0.002)
        o = cushion("flap_knob", B.col, B.M["d_guard"], (0.046, 0.015, 0.032), (0, 0, QR + 0.077), (math.radians(-10), 0, 0), 0.35, 3.2, (), B.root, 14)
        o.visible_shadow = True

    D["lever"] = {"flap": build_lever(D, "lever_flap", 0.101, DETENT["5"], flap), "speedbrake": build_lever(D, "lever_sb", -0.088, 30.0, speedbrake)}
    for i, x in enumerate((-0.033, 0.033)):
        D["lever"][f"thrust{i}"] = build_lever(D, f"lever_t{i}", x, 15.0, thrust)
    # the trim pointer rides on the drum's axis too
    D["trim_ptr"] = build_lever(D, "trim_pointer", -0.1355, th(5.0), lambda B: (B.P.box("d_white", (0.0085, 0.0042, 0.006), (0, 0, QR + 0.0022)), B.P.box("d_white", (0.0125, 0.0020, 0.0012), (0.0030, 0, QR + 0.0050))))
    D["trim_th"] = th
    for side_ in ("L", "R"):
        build_wheel(D, side_)
    build_switches(D)
    build_lock(D)


def build_switches(D):
    """The two guarded switches. D["switch"] = [(toggle root, guard root), ...]: their local X is the hinge."""
    col, M = D["col"], D["M"]
    D["switch"] = []
    _, T, N = slope(0, 0)
    for i, x in enumerate((0.048, 0.128)):
        at = slope(x, 0.069, 0.0057)[0]
        base = e2f.empty(f"cutout{i}", (0, 0, 0), col)
        m = rotm(T, N).to_4x4()
        m.translation = at
        base.matrix_world = m                          # its axes: x across, y forward along the panel, z off it
        B = rp.Piece(f"cutout{i}_base", col, M, parent=base)
        B.box("r_mid", (0.0290, 0.0640, 0.0030), (0, 0, 0.0012), r=0.001)
        B.lathe("bright", [(0, 0), (0, 0.0072), (0.0035, 0.0072), (0.0045, 0.0060), (0.0045, 0)], (0, 0, 0.0027), (0, 0, 1), 6)
        for sx in (-1, 1):
            B.box("d_guard", (0.0022, 0.0090, 0.0120), (sx * 0.0128, 0.0285, 0.0070), r=0.0008)
        B.cyl("bright", (-0.0142, 0.0285, 0.0100), (0.0142, 0.0285, 0.0100), 0.0013, 10)
        B.finish()
        Tg = rp.Piece(f"cutout{i}_toggle", col, M, (0, 0, 0.0060), parent=base)
        Tg.cyl("bright", (0, 0, -0.002), (0, 0, 0.0155), 0.0022, 16, 0.0034)
        Tg.P.sphere("bright", (0, 0, 0.0160), 0.0036, 16)
        Tg.finish()
        Gd = rp.Piece(f"cutout{i}_guard", col, M, (0, 0.0285, 0.0100), parent=base)
        # the cover: an open-fronted channel, closed down over the toggle
        for sx in (-1, 1):
            Gd.box("d_guard", (0.0016, 0.0480, 0.0150), (sx * 0.0104, -0.0230, 0.0070), r=0.0006)
        Gd.box("d_guard", (0.0224, 0.0500, 0.0018), (0, -0.0240, 0.0150), r=0.0007)
        Gd.box("d_guard", (0.0224, 0.0060, 0.0016), (0, -0.0515, 0.0165), r=0.0006, rot=(math.radians(-22), 0, 0))
        Gd.finish()
        Tg.root.rotation_euler = (math.radians(-TOGGLE), 0, 0)
        D["switch"].append((Tg.root, Gd.root))


TOGGLE, GUARD = 21.0, 118.0


def build_lock(D):
    """A steel plate that slides down over the left wheel's rim and clamps it (built out of sight: scale 0)."""
    A = rp.Piece("wheel_lock", D["col"], D["M"], (-WHEEL_X - 0.017, WHEEL_C[0] - 0.088, WHEEL_C[1] + 0.088))
    A.root.rotation_euler = (math.radians(45), 0, 0)
    for sx in (-1, 1):
        A.box("r_light", (0.0050, 0.066, 0.064), (sx * 0.0230, 0, 0.006), r=0.0015)
    A.box("r_light", (0.0510, 0.066, 0.0060), (0, 0, 0.0400), r=0.0015)
    for dy in (-0.020, 0.020):
        A.lathe("bolt", [(0, 0), (0, 0.0075), (0.0060, 0.0075), (0.0060, 0)], (0, dy, 0.0430), (0, 0, 1), 6)
        A.cyl("bolt", (0, dy, 0.042), (0, dy, 0.062), 0.0040, 16)
    A.lathe("bolt", [(0, 0), (0, 0.0090), (0.0070, 0.0090), (0.0070, 0)], (-0.0255, 0, -0.006), (-1, 0, 0), 6)
    A.finish()
    D["lock"] = A.root
    A.root.scale = (0.0001,) * 3


# ----------------------------------------------------------------------------- the main panel and the glareshield


def bezel(A, cx, cz, w, h, b=0.016, d=0.015):
    for sx in (-1, 1):
        A.box("d_bezel", (b, d, h + 2 * b), (cx + sx * (w / 2 + b / 2), -d / 2 + 0.001, cz), r=0.0035, seg=3)
        A.box("d_bezel", (w + 0.004, d - 0.0006, b), (cx, -d / 2 + 0.001, cz + sx * (h / 2 + b / 2)), r=0.0030, seg=3)


def build_panel(D):
    """The main instrument panel (its own frame: x right, z up the panel, -y toward the pilots), the glareshield above it."""
    col, M = D["col"], D["M"]
    A = rp.Piece("mainpanel", col, M, PANEL_AT)
    A.root.rotation_euler = (math.radians(PANEL_TILT), 0, 0)
    D["panel"] = A.root
    bpy.context.view_layer.update()
    A.box("d_panel", (1.88, 0.030, 0.415), (0, 0.016, 0.200), r=0.004)
    for x in (-0.752, -0.368, -0.192, 0.192, 0.368, 0.752):           # the joints between panel sections
        A.P.box("d_slot", (0.0016, 0.0012, 0.395), (x, 0.0008, 0.198))
    for x in (-0.915, -0.765, -0.355, -0.205, 0.205, 0.355, 0.765, 0.915):
        for z in (0.022, 0.378):
            A.screw(x, 0.001, z, 0.0048)
    for x in (-DISP_X, 0, DISP_X):
        bezel(A, x, DISP_Z, DW, DH)
    for side, x in (("L", -DISP_X), ("R", DISP_X)):
        build_display(D, side, A.root, (x, -0.0015, DISP_Z))
    center_display(D, A)
    # left of the middle: a standby instrument, a small round one and keys
    x = -0.280
    A.box("d_mod", (0.150, 0.008, 0.180), (x, -0.003, 0.280), r=0.002)
    bezel(A, x, 0.290, 0.085, 0.085, 0.010, 0.014)
    d = Draw("standby", col, A.root, 20)
    d.rect(M["s_sky"], x - 0.0425, x + 0.0425, 0.290, 0.3325)
    d.rect(M["s_ground"], x - 0.0425, x + 0.0425, 0.2475, 0.290)
    d.finish()
    d = Draw("standby2", col, A.root, 22)
    d.line(M["s_white"], [(x - 0.022, 0.290), (x - 0.008, 0.290), (x, 0.284), (x + 0.008, 0.290), (x + 0.022, 0.290)], 0.0016)
    for k in (-2, -1, 1, 2):
        d.line(M["s_white"], [(x - 0.007, 0.290 + 0.012 * k), (x + 0.007, 0.290 + 0.012 * k)], 0.0009)
    d.finish()
    for o in col.objects:
        if o.name.startswith("standby"):
            o.location.y -= 0.0
    for k in range(3):
        knob(A, (x - 0.045 + 0.045 * k, -0.001, 0.145), (0, -1, 0), 0.0115, 0.018)
    for k in range(4):
        button(A, (x - 0.048 + 0.032 * k, -0.001, 0.085), Vector((0, 0, 1)), Vector((0, -1, 0)), 0.022, 0.018)
    # right of the middle: the landing gear lever (a small wheel for a knob) and the flap gauge
    x = 0.280
    A.box("d_mod", (0.150, 0.008, 0.380), (x, -0.003, 0.198), r=0.002)
    A.P.box("d_slot", (0.014, 0.002, 0.150), (x + 0.028, -0.0075, 0.150))
    A.box("d_lever", (0.010, 0.060, 0.010), (x + 0.028, -0.034, 0.205), r=0.003)
    A.lathe("d_grip", [(0, 0), (0, 0.019), (0.004, 0.024), (0.014, 0.024), (0.018, 0.019), (0.018, 0)], (x + 0.019, -0.068, 0.205), (1, 0, 0), 32)
    A.lathe("d_lever", [(0, 0), (0, 0.010), (0.0195, 0.010), (0.0195, 0)], (x + 0.0183, -0.068, 0.205), (1, 0, 0), 24)
    for k in range(3):
        button(A, (x - 0.045, -0.007, 0.215 - 0.030 * k), Vector((0, 0, 1)), Vector((0, -1, 0)), 0.026, 0.017)
    gauge(D, A, x, 0.318, 0.046)
    # the outer ends: a clock, keys, knobs, an air vent
    for s in (-1, 1):
        x = s * 0.842
        gauge(D, A, x, 0.300, 0.036, clock=True)
        knob(A, (x - 0.036, -0.001, 0.205), (0, -1, 0), 0.0120, 0.018)
        knob(A, (x + 0.036, -0.001, 0.205), (0, -1, 0), 0.0120, 0.018)
        for k in range(3):
            button(A, (x - 0.040 + 0.040 * k, -0.001, 0.150), Vector((0, 0, 1)), Vector((0, -1, 0)), 0.026, 0.016)
        A.lathe("d_black", [(0, 0.028), (0.008, 0.038), (0.014, 0.036), (0.014, 0.030), (0.002, 0.026)], (x, 0.0, 0.075), (0, -1, 0), 40)
        for k in range(5):
            A.P.box("d_black", (0.056, 0.004, 0.0022), (x, -0.006, 0.075 + 0.010 * (k - 2)), (math.radians(28), 0, 0))
    A.finish()
    # below the panel: knee panels and what carries them
    K_ = rp.Piece("knee", col, M)
    for s in (-1, 1):
        K_.box("d_body", (0.760, 0.030, 0.235), (s * 0.560, 0.772, F + 0.478), r=0.006)
        for k in range(5):
            K_.P.box("d_slot", (0.120, 0.002, 0.005), (s * 0.56, 0.7565, F + 0.43 + 0.016 * k))
        K_.box("d_frame", (0.050, 0.050, 0.99), (s * 0.905, 0.905, F + 0.495), r=0.005)
        K_.box("d_frame", (0.120, 0.120, 0.010), (s * 0.905, 0.905, F + 0.005), r=0.002)
        K_.cyl("d_frame", (s * 0.905, 1.17, F + 0.02), (s * 0.905, 0.92, F + 0.80), 0.016)
    for z in (0.32, 0.94):
        K_.box("d_frame", (1.80, 0.045, 0.045), (0, 0.905, F + z), r=0.005)
    K_.box("d_black", (1.50, 0.16, 0.24), (0, 0.935, F + 0.80), r=0.01)
    K_.finish()
    glareshield(D)


def center_display(D, A):
    """Engine-style dials and rows of numbers: quiet, the same all the time."""
    col, M = D["col"], D["M"]
    r = e2f.empty("disp_C", (0, -0.0015, DISP_Z), col)
    r.parent = A.root
    d = Draw("disp_C_a", col, r, 1)
    d.rect(M["d_screen"], -DW / 2, DW / 2, -DH / 2, DH / 2)
    d.finish()
    d = Draw("disp_C_b", col, r, 3)
    w, c, dm = M["s_white"], M["s_cyan"], M["s_dim"]
    for i, x in enumerate((-0.095, 0.005)):
        for j, (z, R, v) in enumerate(((0.072, 0.033, 0.62), (-0.015, 0.033, 0.55))):
            pts = [(x + R * math.sin(math.radians(a)), z + R * math.cos(math.radians(a))) for a in range(90, 311, 8)]
            d.line(w, pts, 0.0012)
            a = math.radians(90 + 215 * v)
            d.line(w, [(x, z), (x + R * 0.95 * math.sin(a), z + R * 0.95 * math.cos(a))], 0.0016)
            pie = [(x + R * 0.9 * math.sin(math.radians(q)), z + R * 0.9 * math.cos(math.radians(q))) for q in range(90, int(90 + 215 * v), 6)]
            d.poly(M["s_tape"], [(x, z)] + pie)
            d.frame(dm, x + 0.002, x + 0.036, z + 0.006, z + 0.021, 0.0007)
            d.num(w, f"{[84, 61][j]}", 0.0095, x + 0.019, z + 0.0135)
    for k in range(3):
        for x in (-0.095, 0.005):
            d.num(dm, str([412, 38, 92][k] + (2 if x > 0 else 0)), 0.0080, x, -0.066 - 0.018 * k)
    for k in range(4):
        z = 0.095 - 0.030 * k
        d.line(c, [(0.072, z + 0.009), (0.098 + 0.008 * (k % 2), z + 0.009)], 0.0026)
        d.num(w, str([2480, 2470, 18, 31][k]), 0.0095, 0.150, z - 0.002, "R")
    d.line(dm, [(0.060, -0.030), (0.158, -0.030)], 0.0007)
    for x in (0.085, 0.130):
        d.line(w, [(x, -0.110), (x, -0.045)], 0.0010)
        d.poly(w, [(x - 0.001, -0.075), (x - 0.009, -0.071), (x - 0.009, -0.079)])
    d.finish()
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x * DW / 2, 0, z * DH / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    o = rp._flat("disp_C_cover", bm, col, M["d_cover"])
    o.location = (0, -0.0062, 0)
    o.parent = r


def gauge(D, A, x, z, r, clock=False):
    """A small round dial set into the panel."""
    M = D["M"]
    A.lathe("d_black", [(0, r * 0.94), (0, r * 1.16), (0.010, r * 1.13), (0.012, r * 1.02), (0.004, r * 0.94)], (x, 0.0, z), (0, -1, 0), 56)
    A.lathe("r_win", [(0, 0), (0, r), (0.0035, r), (0.0035, 0)], (x, 0, z), (0, -1, 0), 48)
    lines = []
    for k in range(12 if clock else 9):
        t = math.radians(k * 30 if clock else -130 + 32.5 * k)
        lines.append([(r * 0.90 * math.sin(t), r * 0.90 * math.cos(t)), (r * 0.74 * math.sin(t), r * 0.74 * math.cos(t))])
    A.strokes(lines, r * 0.045, (x, -0.0042, z), "d_mark")
    t = math.radians(-64)
    hands = [[(0, 0), (r * 0.72 * math.sin(t), r * 0.72 * math.cos(t))]]
    if clock:
        hands.append([(0, 0), (r * 0.44, r * 0.20)])
    A.strokes(hands, r * 0.07, (x, -0.0055, z), "d_white")
    A.lathe("d_white", [(0, 0), (0, r * 0.07), (0.003, r * 0.06), (0.003, 0)], (x, -0.0045, z), (0, -1, 0), 20)


def glareshield(D):
    """The padded shield over the panel, curving toward the pilots at its ends, with the mode panel let into its front."""
    col, M = D["col"], D["M"]
    prof = [(0.000, 0.000), (-0.008, 0.012), (-0.009, 0.040), (0.000, 0.058), (0.022, 0.068), (0.120, 0.078), (0.300, 0.072), (0.330, 0.050), (0.330, 0.030), (0.170, 0.020), (0.030, -0.004)]
    bm = bmesh.new()
    rows = []
    n = 48
    for k in range(n + 1):
        u = -1 + 2 * k / n
        x = 0.955 * u
        y0 = 0.655 - 0.060 * max(0, (abs(u) - 0.38) / 0.62) ** 1.6
        end = max(0.0, (abs(u) - 0.94) / 0.06)
        rows.append([bm.verts.new((x, y0 + y + (0.33 - y) * 0.10 * end, F + 1.018 + z * (1 - 0.35 * end))) for y, z in prof])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(prof)):
            j = (i + 1) % len(prof)
            bm.faces.new((a[i], b[i], b[j], a[j]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    e2f._finish("glareshield", bm, col, 50, 0.0, [M["d_shield"]])
    A = rp.Piece("modepanel", col, M, (0, 0.642, F + 1.052))
    A.box("d_mod", (0.690, 0.060, 0.076), (0, 0.022, 0), r=0.004)
    A.box("d_black", (0.672, 0.004, 0.060), (0, -0.0090, 0), r=0.0015)
    U, N = Vector((0, 0, 1)), Vector((0, -1, 0))
    rnd = random.Random(3)
    for x, body, w in ((-0.290, "118", 0.036), (-0.175, "250", 0.040), (-0.040, "124", 0.036), (0.085, "9000", 0.050), (0.290, "118", 0.036)):
        A.P.box("r_win", (w, 0.002, 0.017), (x, -0.0115, 0.0155))
        A.text(body, 0.0105, (x, -0.0130, 0.0155), "s_digit")
        knob(A, (x, -0.011, -0.014), (0, -1, 0), 0.0098, 0.018)
    for x in (-0.240, -0.222 + 0.1, -0.090, 0.022, 0.030 + 0.106, 0.172, 0.208, 0.240):
        for z in ((-0.014,) if rnd.random() < 0.5 else (-0.014, 0.014)):
            button(A, (x, -0.011, z), U, N, 0.020, 0.014, "r_mid")
    for sx in (-1, 1):                                   # the displays' control boxes and the two dark caution lights
        A.box("d_mod", (0.135, 0.040, 0.066), (sx * 0.430, 0.014, 0), r=0.004)
        for dx in (-0.040, 0.0, 0.040):
            knob(A, (sx * 0.430 + dx, -0.006, 0.010), (0, -1, 0), 0.0090, 0.016)
            button(A, (sx * 0.430 + dx, -0.006, -0.020), U, N, 0.022, 0.011, "r_mid")
        for dx in (0.0, 0.036):
            button(A, (sx * (0.530 + dx), -0.014, 0.004), U, N, 0.030, 0.024)
    A.finish()


# ----------------------------------------------------------------------------- platform, side consoles, stand, tags


def build_platform(D):
    col, M = D["col"], D["M"]
    A = rp.Piece("platform", col, M)
    A.box("d_deck", (2.42, 2.86, F - 0.012), (0, -0.13, (F - 0.012) / 2 + 0.004), r=0.004)
    A.box("rubber", (2.38, 2.82, 0.008), (0, -0.13, F - 0.0045), r=0.002)
    for sx in (-1, 1):
        A.box("r_alu", (0.022, 2.88, 0.030), (sx * 1.212, -0.13, F - 0.014), r=0.003)
    for y in (-1.562, 1.302):
        A.box("r_alu", (2.446, 0.022, 0.030), (0, y, F - 0.014), r=0.003)
    for x in (-0.7, 0.0, 0.7):
        A.P.box("d_slot", (0.003, 2.80, 0.001), (x, -0.13, F))
    N, T = Vector((0, 0, 1)), Vector((0, 1, 0))
    for s in (-1, 1):                                     # the side consoles
        A.box("d_body", (0.185, 1.10, 0.48), (s * 1.010, 0.170, F + 0.24), r=0.008)
        A.box("d_panel", (0.195, 1.11, 0.018), (s * 1.010, 0.170, F + 0.487), r=0.005)
        rnd = random.Random(5 + s)
        for k, y in enumerate((0.60, 0.42, 0.24)):
            module(A, s * 1.010 - 0.080, s * 1.010 + 0.080, y - 0.080, y + 0.080, F + 0.494, rnd, (2, 1, 3)[k])
        A.lathe("d_slot", [(0, 0), (0, 0.038), (0.002, 0.038), (0.002, 0)], (s * 1.010, -0.02, F + 0.4965), N, 32)
        A.lathe("d_black", [(0, 0.037), (0, 0.045), (0.006, 0.045), (0.006, 0.037)], (s * 1.010, -0.02, F + 0.4965), N, 32)
        A.box("d_black", (0.130, 0.20, 0.030), (s * 1.010, -0.235, F + 0.505), r=0.006)
    A.finish()


def build_tag(D, name, body, at, w, cap, drop=0.055, yaw=0.0, swing=6.0):
    """A card tag on a string from the point `at`; facing -Y. Its root is the knot (swing it, scale it)."""
    col, M = D["col"], D["M"]
    A = rp.Piece(name, col, M, at, yaw)
    h = w * 0.50
    A.root.rotation_euler.y = math.radians(swing)
    bm = A.P.bm("d_tag")
    c = h * 0.34
    pts = [(-w / 2, -drop - h), (w / 2, -drop - h), (w / 2, -drop - c), (w / 2 - c, -drop), (-w / 2 + c, -drop), (-w / 2, -drop - c)]
    fr = [bm.verts.new((x, -0.0011, z)) for x, z in pts]
    bk = [bm.verts.new((x, 0.0011, z)) for x, z in pts]
    bm.faces.new(fr)
    bm.faces.new(list(reversed(bk)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((fr[i], bk[i], bk[j], fr[j]))
    hz = -drop - h * 0.15
    A.lathe("r_brass", [(0, h * 0.055), (0, h * 0.095), (0.0009, h * 0.090), (0.0009, h * 0.055)], (0, -0.0011, hz), (0, -1, 0), 24)
    A.lathe("d_slot", [(0, 0), (0, h * 0.055), (0.0002, h * 0.055), (0.0002, 0)], (0, -0.0011, hz), (0, -1, 0), 24)
    for s in (-1, 1):
        A.P.sweep("d_string", fillet([(0, 0, 0), (s * 0.0035, -0.001, -drop * 0.5), (s * 0.0006, -0.0032 * s, hz)], 0.02, 5), 0.0008, 8)
    A.P.sphere("d_string", (0, 0, 0), 0.0024, 12)
    A.finish()
    A.text(body, cap, (0, -0.0017, -drop - h * 0.60), "r_ink")
    A.w, A.h, A.drop = w, h, drop
    return A


def wire(D, name, pts, r, mat, rb=0.03):
    """A lit line that grows along its length: key its curve's bevel_factor_end (0..1)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    P = fillet(pts, rb, 8)
    sp = cu.splines.new("POLY")
    sp.points.add(len(P) - 1)
    for q, p in zip(sp.points, P):
        q.co = (*p, 1)
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    cu.bevel_factor_mapping_end = "SPLINE"
    cu.bevel_factor_end = 0.0
    cu.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, cu), D["col"])
    o.visible_shadow = False
    return o


def on_panel(x, z, lift=0.0):
    """A point of the main panel (panel axes: x right, z up, lift toward the pilots) in the room."""
    return PANEL_AT + Matrix.Rotation(math.radians(PANEL_TILT), 3, "X") @ Vector((x, -lift, z))


def build_option(D, text, price):
    """The separate box on its stand, left of the mock-up, and the lit wire that runs to it from the message area."""
    col, M = D["col"], D["M"]
    A = rp.Piece("optionbox", col, M, BOX_C, yaw=6)
    w, h, d = 0.330, 0.250, 0.110
    A.box("r_light", (w, d, h), (0, 0, 0), r=0.008, seg=3)
    A.box("d_mod", (w - 0.030, 0.004, h - 0.030), (0, -d / 2 - 0.001, 0), r=0.002)
    for sx in (-1, 1):
        for sz in (-1, 1):
            A.screw(sx * (w / 2 - 0.025), -d / 2 - 0.003, sz * (h / 2 - 0.025), 0.0045)
    words_ = text.split()
    lines = [" ".join(words_[:1]), " ".join(words_[1:])] if len(words_) > 1 else words_
    for k, body in enumerate(lines):
        A.text(body, 0.0205 if k == 0 else 0.0185, (0, -d / 2 - 0.0036, 0.078 - 0.033 * k), "d_mark")
    # the indicator: a round face, a scale, one needle
    c = (0, -d / 2 - 0.003, -0.047)
    r = 0.053
    A.lathe("d_black", [(0, r * 0.96), (0, r * 1.14), (0.010, r * 1.12), (0.012, r * 1.02), (0.004, r * 0.96)], c, (0, -1, 0), 64)
    A.lathe("r_win", [(0, 0), (0, r), (0.0025, r), (0.0025, 0)], c, (0, -1, 0), 64)
    ticks = [[(-r * 0.90 * math.cos(t), r * 0.90 * math.sin(t)), (-r * 0.74 * math.cos(t), r * 0.74 * math.sin(t))] for t in (math.radians(-35 + 17.5 * k) for k in range(11))]
    A.strokes(ticks, 0.0022, (c[0], c[1] - 0.0032, c[2]), "d_mark")
    t = math.radians(12)
    A.strokes([[(0, 0), (-r * 0.80 * math.cos(t), r * 0.80 * math.sin(t))]], 0.0036, (c[0], c[1] - 0.0048, c[2]), "d_white")
    A.lathe("d_white", [(0, 0), (0, 0.006), (0.003, 0.005), (0.003, 0)], (c[0], c[1] - 0.0035, c[2]), (0, -1, 0), 24)
    A.lathe("bright", [(0, 0.004), (0, 0.011), (0.016, 0.011), (0.016, 0.004)], (w / 2, -0.01, -0.02), (1, 0, 0), 24)     # the wire's socket
    # the stand
    z0 = -BOX_C.z
    A.cyl("r_alu", (0, 0, z0 + 0.02), (0, 0, -h / 2), 0.016)
    A.cyl("d_black", (0, 0, -h / 2 - 0.05), (0, 0, -h / 2), 0.026)
    A.lathe("d_black", [(0, 0), (0, 0.17), (0.012, 0.17), (0.020, 0.15), (0.026, 0.03), (0.026, 0)], (0, 0, z0), (0, 0, 1), 56)
    A.finish()
    D["option"] = A.root
    tg = build_tag(D, "optiontag", price, (w / 2 - 0.045, -d / 2 - 0.006, -h / 2 + 0.006), 0.135, 0.0185, 0.045, swing=-5)
    tg.root.parent = A.root
    D["option_tag"] = tg.root
    bpy.context.view_layer.update()
    end = A.root.matrix_world @ Vector((w / 2 + 0.018, -0.01, -0.02))
    mz = DISP_Z + MSG[1]
    p0 = on_panel(-DISP_X - MSG[2] / 2, mz, 0.0045)
    q0, q1 = on_panel(-0.960, 0.030, 0.0100), end + Vector((0.035, 0, -0.004))      # the free length hangs in a curve
    sag = [q0.lerp(q1, k / 14) - Vector((0, 0, 0.16 * 4 * (k / 14) * (1 - k / 14))) for k in range(1, 15)]
    pts = [p0, on_panel(-DISP_X - DW / 2 + 0.004, mz, 0.0075), on_panel(-DISP_X - DW / 2 - 0.004, mz, 0.0205), on_panel(-DISP_X - DW / 2 - 0.018, mz, 0.0205), on_panel(-0.765, mz, 0.0040),
           on_panel(-0.765, 0.030, 0.0040), on_panel(-0.935, 0.030, 0.0040), on_panel(-0.960, 0.030, 0.0100), *sag, end]
    D["wire"] = wire(D, "option_wire", pts, 0.0026, M["s_wire"], 0.022)


def build_tags(D, vane_text, price):
    """The LEFT VANE tag and its line, and the price tag beside the left display with its X."""
    col, M = D["col"], D["M"]
    mz = DISP_Z + MSG[1]
    knot = on_panel(-0.840, 0.262, 0.036)
    tg = build_tag(D, "vanetag", vane_text, knot, 0.150, 0.0170, 0.030, swing=4)
    D["vane_tag"] = tg.root
    x0 = -DISP_X - DW / 2
    D["vane_line"] = wire(D, "vane_line", [on_panel(-DISP_X - MSG[2] / 2, mz, 0.0045), on_panel(x0 + 0.004, mz, 0.0075), on_panel(x0 - 0.004, mz, 0.0205), on_panel(x0 - 0.018, mz, 0.0205),
                                            on_panel(-0.767, mz, 0.0040), on_panel(-0.767, 0.262, 0.0040), on_panel(-0.840, 0.262, 0.0040), on_panel(-0.840, 0.262, 0.0360)], 0.0022, M["s_wire"], 0.016)
    tg.root.scale = (0.0001,) * 3
    pt = build_tag(D, "pricetag", price, on_panel(-0.286, 0.352, 0.036), 0.150, 0.0205, 0.040, swing=-4)
    D["price"] = pt.root
    H = rp.Piece("pricehook", col, M)                     # the little hook the tag hangs from
    H.cyl("r_brass", on_panel(-0.286, 0.352, 0.0), on_panel(-0.286, 0.352, 0.038), 0.0022, 12)
    H.lathe("r_brass", [(0, 0), (0, 0.0045), (0.002, 0.0045), (0.002, 0)], on_panel(-0.286, 0.352, 0.037), (0, -1, 0), 16)
    H.finish()
    pt.root.scale = (0.0001,) * 3
    D["price_x"] = []
    hx, hz, zc = pt.w / 2 - 0.006, pt.h / 2 - 0.006, -pt.drop - pt.h * 0.56
    for k, sgn in enumerate((1, -1)):
        d = Draw(f"pricex{k}", col, pt.root, 9 + 2 * k)
        d.rect(tup(M["r_ink"]), 0, 2 * math.hypot(hx, hz), -0.0026, 0.0026)
        o = d.finish()[0]
        o.location = (-hx, o.location.y, zc + sgn * hz)
        o.rotation_euler = (0, sgn * math.atan2(hz, hx), 0)
        o.scale = (0.0001, 1, 1)
        o.hide_render = o.hide_viewport = True
        D["price_x"].append(o)


def build_mark(D):
    """The small lit pointer that hangs over a column: who is flying."""
    A = rp.Piece("mark", D["col"], D["M"], (-SEAT_X, HUB[0] - 0.02, MARK_Z))
    k = A.own("gold", glow(words.GOLD))
    A.lathe(k, [(0, 0), (0.046, 0.024), (0.050, 0.020), (0.050, 0)], (0, 0, 0), (0, 0, 1), 32)
    A.finish()
    for o in A.root.children:
        o.visible_shadow = False
    A.root.scale = (0.0001,) * 3
    D["mark"] = A.root


MARK_Z = F + 0.752
