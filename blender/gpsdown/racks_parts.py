"""GPS Down (video 17, photoreal remake), set BENCH: the racks, receivers, recorder, gauges and generator (see racks.py).

Every build_* makes one piece whose front faces -Y, stands it at `loc` under one root empty (R["root"]: move or turn it
to place the piece) and returns a dict. M is racks.materials(). Units: meters. pts = [(frame, value), ...].
Each piece has its own copies of the materials that change, so two pieces never share a glow.

Key functions (all may be called several times on the same piece):
  year_spin year_set year_power rack_power rack_blink error_lamp switch_throw flip_back bar_key show_page blink
  input_key unit_state freeze_wave all_state wall_run chart_key gauge_key gauge_drop gen_run instr_key instr_out
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import e2f
import engine_lab as elab
import engine_parts as ep
from engine_parts import PI, Parts, fillet

GREEN, AMBER, RED = (0.03, 1.0, 0.16), (1.0, 0.27, 0.004), (1.0, 0.010, 0.004)      # deep: AgX pales bright colors
ICE, CYAN = (0.62, 0.90, 1.0), (0.10, 0.70, 1.0)
CAP = 0.516                      # letter height / Blender's text size


# ----------------------------------------------------------------------------- keys


def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    return [fc for la in ad.action.layers for st in la.strips for bag in [st.channelbag(ad.action_slot)] if bag for fc in bag.fcurves]


def _interp(idb, path, frames, mode):
    for fc in fcurves(idb):
        if path in fc.data_path:
            for k in fc.keyframe_points:
                if round(k.co[0]) in frames:
                    k.interpolation = mode
            fc.update()


def val(mat, name, value):
    mat.node_tree.nodes[name].outputs[0].default_value = value


def val_keys(mat, name, pts, mode="LINEAR"):
    """Key a material's Value node. mode: LINEAR, BEZIER or CONSTANT."""
    sock = mat.node_tree.nodes[name].outputs[0]
    for f, v in pts:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
    _interp(mat.node_tree, f'nodes["{name}"]', {round(f) for f, _ in pts}, mode)


def obj_keys(o, path, pts, index=-1, mode="BEZIER"):
    for f, v in pts:
        e2f.key(o, path, f, v, index)
    _interp(o, path, {round(f) for f, _ in pts}, mode)


# ----------------------------------------------------------------------------- materials


def mat_glow(name, color, strength=1.4, power=1.0):
    """Flat light (letters, icons, display segments). Value node "power"."""
    mat, sock = e2f.mat_emission(name, color, 1.0)
    nd = e2f.Nodes(mat.node_tree)
    nd.set(sock.node, "Strength", nd.math("MULTIPLY", ep._value(nd, "power", power), strength))
    return mat


def mat_lamp(name, base, color, strength=2.5, power=0.0, rough=0.2, blink=False):
    """A colored plastic lens that can light up. Value nodes "power", and with blink=True "phase" (moving it makes a
    field of small lamps flicker, each on its own)."""
    mat, nd, bsdf = e2f.material(name, Roughness=rough, **{"Base Color": e2f.rgba(*base), "Emission Color": e2f.rgba(*color)})
    s = nd.math("MULTIPLY", ep._value(nd, "power", power), strength)
    if blink:
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(e2f.object_coords(nd), sep.inputs[0])
        cell = nd.new("ShaderNodeCombineXYZ")
        nd.set(cell, "X", nd.math("FLOOR", nd.math("MULTIPLY", sep.outputs["X"], 45.0)))
        nd.set(cell, "Y", nd.math("FLOOR", nd.math("MULTIPLY", sep.outputs["Z"], 30.0)))
        nd.set(cell, "Z", nd.math("FLOOR", ep._value(nd, "phase", 0.0)))
        wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        nd.l.new(cell.outputs[0], wn.inputs["Vector"])
        s = nd.math("MULTIPLY", s, nd.mixf(nd.math("GREATER_THAN", wn.outputs["Value"], 0.22), 0.06, 1.0))
    nd.set(bsdf, "Emission Strength", s)
    return mat


def mat_powder(name, color, rough=0.5, metallic=0.0):
    """Powder-coated sheet metal: a fine orange-peel surface and faint handling marks."""
    mat, nd, bsdf = e2f.material(name, Metallic=metallic)
    co = e2f.object_coords(nd)
    slow = nd.noise(3.0, 5.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", slow, 0.30), e2f.rgba(*color), e2f.rgba(*(c * 0.62 for c in color))))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough - 0.08, nd.math("MULTIPLY", nd.noise(14.0, 5.0, 0.65, co), 0.18)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(900.0, 2.0, 0.5, co), strength=0.10, distance=0.0004))
    return mat


def mat_brushed(name, color, rough=0.34):
    """Brushed aluminum, the grain running along X."""
    mat, nd, bsdf = e2f.material(name, Metallic=1.0)
    mp = nd.new("ShaderNodeMapping")
    nd.l.new(e2f.object_coords(nd), mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (6.0, 700.0, 700.0)
    g = nd.noise(1.0, 3.0, 0.6, mp.outputs[0])
    nd.set(bsdf, "Base Color", nd.mix(g, e2f.rgba(*(c * 0.82 for c in color)), e2f.rgba(*color)))
    nd.set(bsdf, "Roughness", nd.math("ADD", rough - 0.07, nd.math("MULTIPLY", g, 0.16)))
    return mat


SEG = (63, 6, 91, 79, 102, 109, 125, 7, 127, 111)          # which of the segments a..g each digit lights


def mat_seven(name, color=AMBER, n=4, blank=False, strength=1.05):
    """Seven-segment digits (use with seven()). Value nodes: "number", "power" 0..1, "dash" 1 = dashes. blank=True
    leaves leading zeros dark."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for x in list(nd.n):
        if x.type == "BSDF_PRINCIPLED":
            nd.n.remove(x)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(nd.new("ShaderNodeUVMap").outputs["UV"], sep.inputs[0])
    seg = nd.math("FLOOR", nd.math("MULTIPLY", sep.outputs["X"], 7.0))
    place = nd.math("FLOOR", nd.math("MULTIPLY", sep.outputs["Y"], float(n)))
    num = nd.math("ADD", nd.math("FLOOR", nd.math("ADD", ep._value(nd, "number", 0.0), 0.001)), 0.01)
    ten = nd.math("POWER", 10.0, place)
    digit = nd.math("MODULO", nd.math("FLOOR", nd.math("DIVIDE", num, ten)), 10.0)
    mask = None
    for d, m in enumerate(SEG):
        c = nd.new("ShaderNodeMath", operation="COMPARE")
        nd.set(c, 0, digit)
        c.inputs[1].default_value, c.inputs[2].default_value = d, 0.3
        t = nd.math("MULTIPLY", c.outputs[0], float(m))
        mask = t if mask is None else nd.math("ADD", mask, t)
    mask = nd.mixf(ep._value(nd, "dash", 0.0), mask, 64.0)
    on = nd.math("MODULO", nd.math("FLOOR", nd.math("DIVIDE", nd.math("ADD", mask, 0.01), nd.math("POWER", 2.0, seg))), 2.0)
    if blank:
        on = nd.math("MULTIPLY", on, nd.math("MAXIMUM", nd.math("LESS_THAN", place, 0.5), nd.math("GREATER_THAN", num, ten)))
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color)})
    nd.set(em, "Strength", nd.math("ADD", 0.012, nd.math("MULTIPLY", nd.math("MULTIPLY", on, ep._value(nd, "power", 1.0)), strength)))
    nd.l.new(em.outputs[0], ep._output(nd).inputs["Surface"])
    return mat


def materials(M):
    """This set's own materials, added to the room's dictionary."""
    M.update({
        "r_case": mat_powder("r_case", (0.040, 0.046, 0.054), 0.46),
        "r_door": mat_powder("r_door", (0.062, 0.070, 0.080), 0.44),
        "r_light": mat_powder("r_light", (0.34, 0.345, 0.34), 0.45),
        "r_mid": mat_powder("r_mid", (0.135, 0.145, 0.155), 0.45),
        "r_blue": mat_powder("r_blue", (0.045, 0.085, 0.125), 0.42),
        "r_face": mat_brushed("r_face", (0.56, 0.57, 0.58), 0.42),
        "r_alu": mat_brushed("r_alu", (0.62, 0.63, 0.64), 0.30),
        "r_frame": mat_powder("r_frame", (0.030, 0.033, 0.037), 0.42),
        "r_top": mat_powder("r_top", (0.40, 0.405, 0.40), 0.40),
        "r_black": e2f.mat_plain("r_black", (0.010, 0.010, 0.011), rough=0.42),
        "r_void": e2f.mat_plain("r_void", (0.004, 0.004, 0.005), rough=0.9),
        "r_win": e2f.mat_plain("r_win", (0.0035, 0.004, 0.005), rough=0.10),
        "r_knob": e2f.mat_plain("r_knob", (0.014, 0.014, 0.016), rough=0.35, **{"Coat Weight": 0.3}),
        "r_plate": e2f.mat_plain("r_plate", (0.60, 0.59, 0.55), rough=0.38),
        "r_ink": e2f.mat_plain("r_ink", (0.010, 0.010, 0.012), rough=0.55),
        "r_white": e2f.mat_plain("r_white", (0.70, 0.70, 0.68), rough=0.32, **{"Coat Weight": 0.3}),
        "r_red": e2f.mat_plain("r_red", (0.42, 0.018, 0.012), rough=0.30, **{"Coat Weight": 0.5}),
        "r_orange": e2f.mat_plain("r_orange", (0.60, 0.20, 0.015), rough=0.4),
        "r_copper": e2f.mat_metal("r_copper", (0.72, 0.30, 0.12), rough=0.30, aniso=0.0),
        "r_lam": e2f.mat_metal("r_lam", (0.30, 0.30, 0.32), rough=0.40, aniso=0.0),
        "r_cut": e2f.mat_plain("r_cut", (0.24, 0.026, 0.016), rough=0.55),
        "r_brass": e2f.mat_metal("r_brass", (0.70, 0.50, 0.20), rough=0.26, aniso=0.0),
        "r_paper": e2f.mat_plain("r_paper", (0.62, 0.61, 0.56), rough=0.75),
    })
    return M


# ----------------------------------------------------------------------------- a piece and its helpers


class Piece:
    """One piece in its own frame: x right, -y out of the front, z up; everything hangs from self.root."""

    def __init__(self, name, col, M, loc=(0, 0, 0), yaw=0.0, parent=None):
        self.name, self.col, self.M, self.P = name, col, M, Parts()
        self.root = e2f.empty(name, loc, col)
        self.root.rotation_euler = (0, 0, math.radians(yaw))
        if parent is not None:
            self.root.parent = parent
        self.n = 0

    def own(self, key, mat):
        """Register a material used by this piece only; returns its key."""
        k = f"{self.name}_{key}"
        self.M[k] = mat
        return k

    def box(self, key, size, loc, r=0.0, rot=None, seg=2):
        if not r:
            return self.P.box(key, size, loc, rot)
        bm = self.P.bm(key)
        mx = Matrix.Translation(Vector(loc))
        if rot:
            from mathutils import Euler
            mx = mx @ Euler(rot).to_matrix().to_4x4()
        mx = mx @ Matrix.Diagonal((*size, 1.0))
        vs = bmesh.ops.create_cube(bm, size=1.0, matrix=mx)["verts"]
        es = list({e for v in vs for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=es, offset=min(r, min(size) * 0.45), segments=seg, profile=0.5, affect="EDGES")

    def cyl(self, key, a, b, r, seg=24, r2=None):
        self.P.cyl(key, a, b, r, seg, r2)

    def lathe(self, key, prof, loc, axis=(0, -1, 0), seg=48, **k):
        self.P.lathe(key, prof, loc, axis, seg, **k)

    def tube(self, key, pts, r, rb=0.05, seg=10):
        self.P.sweep(key, fillet(pts, rb, 6), r, seg)

    def screw(self, x, y, z, r=0.0045):
        self.lathe("bright", [(0, 0), (0, r), (0.0015, r), (0.0028, r * 0.7), (0.0028, 0)], (x, y, z), seg=14)
        self.P.box("r_void", (r * 1.3, 0.0006, r * 0.28), (x, y - 0.0029, z), rot=(0, (x * 37 + z * 91) % 3.0, 0))

    def _add(self, o):
        o.parent = self.root
        return o

    def text(self, body, h, loc, mat="r_ink", align="CENTER", rot=None):
        """Letters `h` tall centered on loc, facing -Y."""
        self.n += 1
        m = self.M[mat] if isinstance(mat, str) else mat
        o = e2f.text(f"{self.name}_t{self.n}", body, h / CAP, loc, 0, self.col, m, extrude=0.0003, align=align)
        o.data.align_y = "CENTER"
        o.data.bevel_depth = 0.0
        if rot:
            o.rotation_euler = rot
        return self._add(o)

    def plate(self, body, h, loc, w=None, key="r_plate", ink="r_ink"):
        """An engraved name plate, screwed on; loc is its center on the panel's surface."""
        x, y, z = loc
        w = w or len(body) * h * 0.86 + h * 2.4
        self.box(key, (w, 0.004, h * 2.1), (x, y - 0.002, z), r=0.0015)
        for s in (-1, 1):
            self.screw(x + s * (w / 2 - h * 0.55), y - 0.004, z, min(0.0045, h * 0.22))
        return self.text(body, h, (x, y - 0.0044, z), ink)

    def strokes(self, lines, w, loc, mat):
        """Flat ribbons along polylines [(x, z), ...], facing -Y: icons and drawn traces."""
        self.n += 1
        bm = bmesh.new()
        for pts in lines:
            _ribbon(bm, pts, w)
        o = _flat(f"{self.name}_i{self.n}", bm, self.col, self.M[mat] if isinstance(mat, str) else mat)
        o.location = loc
        return self._add(o)

    def polys(self, polys, loc, mat):
        self.n += 1
        bm = bmesh.new()
        for q in polys:
            bm.faces.new([bm.verts.new((x, 0, z)) for x, z in q])
        o = _flat(f"{self.name}_i{self.n}", bm, self.col, self.M[mat] if isinstance(mat, str) else mat)
        o.location = loc
        return self._add(o)

    def screen(self, mat, loc, w, h):
        self.n += 1
        o = elab.screen(f"{self.name}_s{self.n}", self.col, mat, loc, w, h)
        return self._add(o)

    def seven(self, mat, loc, h, n=4, pitch=0.80):
        """n seven-segment digits h tall centered on loc."""
        self.n += 1
        return self._add(seven(f"{self.name}_d{self.n}", self.col, mat, loc, h, n, pitch))

    def finish(self):
        out = self.P.finish(self.name, self.col, self.M, self.root)
        for o in out.values():
            o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
        self.P = Parts()
        return out


def _flat(name, bm, col, mat):
    """A flat -Y facing mesh (faces are turned to the front)."""
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return e2f.link(bpy.data.objects.new(name, me), col)


def _ribbon(bm, pts, w, uv=None, matidx=0):
    P = [Vector((x, 0, z)) for x, z in pts]
    closed = (P[0] - P[-1]).length < 1e-9
    n, rows = len(P), []
    for i, p in enumerate(P):
        a = P[i - 1] if i else (P[-2] if closed else P[0])
        b = P[i + 1] if i < n - 1 else (P[1] if closed else P[-1])
        d = (b - a).normalized()
        s = Vector((-d.z, 0, d.x)) * w / 2
        rows.append((bm.verts.new(p + s), bm.verts.new(p - s)))
    for (a, b), (c, d) in zip(rows, rows[1:]):
        bm.faces.new((a, b, d, c)).material_index = matidx


def seven(name, col, mat, loc, h, n=4, pitch=0.80):
    """The mesh for mat_seven: every segment's UV says which segment and which place it is."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    w, t, g = h * 0.50, h * 0.115, h * 0.012
    k = t / 2
    H = lambda x0, x1, z: [(x0 + g, z), (x0 + g + k, z + k), (x1 - g - k, z + k), (x1 - g, z), (x1 - g - k, z - k), (x0 + g + k, z - k)]    # noqa: E731
    V = lambda x, z0, z1: [(x, z0 + g), (x - k, z0 + g + k), (x - k, z1 - g - k), (x, z1 - g), (x + k, z1 - g - k), (x + k, z0 + g + k)]    # noqa: E731
    b, m, tp = -h / 2 + k, 0.0, h / 2 - k
    l, r = -w / 2 + k, w / 2 - k
    segs = (H(l, r, tp), V(r, m, tp), V(r, b, m), H(l, r, b), V(l, b, m), V(l, m, tp), H(l, r, m))
    for d in range(n):
        x0 = ((n - 1) / 2 - d) * h * pitch
        for s, poly in enumerate(segs):
            f = bm.faces.new([bm.verts.new((x0 + x + z * 0.09, 0, z)) for x, z in poly])
            for lp in f.loops:
                lp[uv].uv = ((s + 0.5) / 7, (d + 0.5) / n)
    o = _flat(name, bm, col, mat)
    o.location = loc
    return o


def arc(cx, cz, r, a0, a1, n=20):
    """Points on a circle; angles in degrees clockwise from the top."""
    return [(cx + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def dome(r, h, skirt, n=14):
    """A lathe profile: a rounded antenna dome, radius r, `h` high over a skirt."""
    return [(0, 0), (0, r * 0.90), (skirt * 0.25, r * 0.975), (skirt * 0.5, r)] + [(skirt + h * math.sin(PI / 2 * i / n), r * math.cos(PI / 2 * i / n)) for i in range(n)] + [(skirt + h, 0)]


def padlock(h):
    """(body polygons, shackle polylines, shackle width) for a padlock h tall centered on 0, 0."""
    b, w = h * 0.56, h * 0.74
    z0 = -h / 2
    r = w * 0.31
    top = z0 + b
    lift = h - b - r - h * 0.05
    return [[(-w / 2, z0), (w / 2, z0), (w / 2, top), (-w / 2, top)]], [[(-r, top)] + arc(0, top + lift, r, -90, 90, 14) + [(r, top)]], h * 0.11


# ----------------------------------------------------------------------------- racks and the transfer switch

RACK_W, RACK_D, RACK_H = 0.80, 0.80, 2.06
YEAR_Z, LAMP_Z = 1.60, 1.295


def build_rack(name, col, M, loc, label="MAIN", year=1994, seed=1, show_year=True):
    """A closed equipment cabinet: name plate, the big year display, a red error lamp, drawers and running lamps."""
    A = Piece(name, col, M, loc)
    rnd = random.Random(seed)
    w, d, h, fy = RACK_W, RACK_D, RACK_H, -RACK_D / 2
    g = A.own("led_g", mat_lamp(name + "_led_g", (0.02, 0.10, 0.03), GREEN, 1.7, 1.0, blink=True))
    a = A.own("led_a", mat_lamp(name + "_led_a", (0.12, 0.05, 0.01), AMBER, 1.7, 1.0, blink=True))
    err = A.own("err", mat_lamp(name + "_err", (0.16, 0.006, 0.005), RED, 1.5, 0.0, 0.12))
    ym = mat_seven(name + "_year", AMBER, 4)
    # body: base, sides, a frame around the front
    A.box("r_frame", (w - 0.04, d - 0.04, 0.08), (0, 0, 0.04))
    A.box("r_case", (w, d - 0.05, h - 0.08), (0, 0.025, 0.08 + (h - 0.08) / 2), r=0.006)
    for s in (-1, 1):
        A.box("r_door", (0.045, 0.05, h - 0.08), (s * (w / 2 - 0.0225), fy + 0.025, 0.08 + (h - 0.08) / 2), r=0.004)
    A.box("r_door", (w - 0.09, 0.05, 0.05), (0, fy + 0.025, h - 0.025), r=0.004)
    pw, py = w - 0.096, fy + 0.012           # panels sit a little inside the frame

    def panel(z, ph, key="r_face", front=0.0):
        A.box(key, (pw, 0.018, ph - 0.005), (0, py + 0.009 - front, z), r=0.0025)
        for sx in (-1, 1):
            for sz in ((-1, 1) if ph > 0.07 else (0,)):
                A.screw(sx * (pw / 2 - 0.016), py - front, z + sz * (ph / 2 - 0.022))
        return py - front

    y = panel(1.905, 0.17, "r_mid")
    A.plate(label, 0.050, (0, y, 1.905), w=max(0.30, len(label) * 0.046 + 0.12))
    y = panel(YEAR_Z, 0.42, "r_mid")
    A.box("r_black", (0.62, 0.016, 0.300), (0, y - 0.004, YEAR_Z), r=0.006)
    A.box("r_win", (0.590, 0.004, 0.270), (0, y - 0.0125, YEAR_Z))
    A.seven(ym, (0, y - 0.0165, YEAR_Z), 0.205, 4, 0.66)
    y = panel(LAMP_Z, 0.18)
    A.lathe("bright", [(0, 0), (0, 0.062), (0.010, 0.062), (0.014, 0.056), (0.014, 0)], (0, y, LAMP_Z), seg=56)
    A.lathe(err, [(0.014, 0.0), (0.014, 0.047), (0.026, 0.046), (0.038, 0.037), (0.044, 0.022), (0.046, 0)], (0, y, LAMP_Z), seg=48)
    for s in (-1, 1):
        for i in range(4):
            A.cyl(g if (i + s) % 3 else a, (s * (0.15 + i * 0.045), y, LAMP_Z + 0.035), (s * (0.15 + i * 0.045), y - 0.004, LAMP_Z + 0.035), 0.0062, 14)
            A.cyl("r_knob", (s * (0.15 + i * 0.045), y, LAMP_Z - 0.035), (s * (0.15 + i * 0.045), y - 0.010, LAMP_Z - 0.035), 0.011, 18)
    # drawers and modules below
    z = 1.20
    for i, ph in enumerate((0.09, 0.135, 0.135, 0.09, 0.18, 0.135, 0.18, 0.09)):
        zc = z - ph / 2
        kind = ("lamps", "drawer", "drawer", "lamps", "vent", "drawer", "vent", "lamps")[i]
        y = panel(zc, ph, {"lamps": "r_face", "drawer": "r_mid", "vent": "r_door"}[kind])
        if kind == "lamps":
            A.box("r_win", (0.20, 0.003, 0.040), (-0.19, y - 0.001, zc))
            for k in range(8):
                A.box(g, (0.013, 0.002, 0.008 + 0.018 * rnd.random()), (-0.27 + k * 0.022, y - 0.003, zc))
            for k in range(10):
                A.cyl(a if rnd.random() < 0.25 else g, (-0.04 + k * 0.032, y, zc), (-0.04 + k * 0.032, y - 0.003, zc), 0.0052, 12)
        elif kind == "drawer":
            for k in range(6):
                x = -0.245 + k * 0.098
                A.box("r_case", (0.090, 0.012, ph - 0.030), (x, y - 0.005, zc), r=0.003)
                A.box("r_void", (0.060, 0.003, 0.006), (x, y - 0.0115, zc - 0.012))
                A.box("r_void", (0.060, 0.003, 0.006), (x, y - 0.0115, zc - 0.028))
                A.box("r_alu", (0.050, 0.006, 0.010), (x, y - 0.014, zc + ph / 2 - 0.030), r=0.002)
                A.cyl(a if rnd.random() < 0.18 else g, (x + 0.030, y - 0.011, zc + 0.012), (x + 0.030, y - 0.0145, zc + 0.012), 0.0042, 10)
        else:
            for k in range(26):
                A.box("r_void", (0.013, 0.002, ph - 0.05), (-0.275 + k * 0.022, y - 0.0003, zc))
        if ph > 0.1:
            for s in (-1, 1):
                x = s * (pw / 2 - 0.034)
                A.tube("bright", [(x, y, zc - 0.036), (x, y - 0.030, zc - 0.036), (x, y - 0.030, zc + 0.036), (x, y, zc + 0.036)], 0.0048, 0.012, 8)
        z -= ph
    A.finish()
    R = {"root": A.root, "year": ym, "error": M[err], "leds": [M[g], M[a]], "name": name}
    val(ym, "number", year)
    val(ym, "power", 1.0 if show_year else 0.0)
    return R


def year_set(ym, pts):
    """The display shows each number from its frame on."""
    val_keys(ym, "number", pts, "CONSTANT")


def year_power(ym, pts):
    val_keys(ym, "power", pts)


def year_spin(ym, f0, f1, final=1994, start=None, seed=3):
    """From f0 the digits spin; they settle one after another, left to right, and read `final` from f1 on. start=None:
    the display is dark before f0; start=2018 shows that year until f0."""
    rnd = random.Random(seed)
    if start is None:
        year_power(ym, [(f0 - 1, 0.0), (f0, 1.0)])
    else:
        year_set(ym, [(f0 - 1, start)])
    D = [int(c) for c in f"{final:04d}"]
    stop = [f0 + (f1 - f0) * s for s in (0.45, 0.63, 0.82, 1.0)]
    cur = [rnd.randrange(10) for _ in D]
    f = f0
    while f < f1:
        for i in range(4):
            cur[i] = D[i] if f >= stop[i] else (cur[i] + rnd.choice((1, 3, 7))) % 10
        year_set(ym, [(f, int("".join(map(str, cur))))])
        f += 2
    year_set(ym, [(f1, final)])


def rack_power(R, pts):
    for m in R["leds"]:
        val_keys(m, "power", pts)


def rack_blink(R, f0, f1, per_s=3.0):
    """The small lamps flicker between f0 and f1."""
    for i, m in enumerate(R["leds"]):
        val_keys(m, "phase", [(f0, i * 7.3), (f1, i * 7.3 + per_s * (f1 - f0) / 30)])


def error_lamp(R, pts):
    val_keys(R["error"], "power", pts)


THROW = math.radians(48)


def build_transfer(name, col, M, loc, labels=("MAIN", "SPARE"), at=-1.0, reach=0.66):
    """The transfer switch: a floor cabinet with a round plate, a big lever that swings between two lamps, and a cable
    duct to the rack on each side (reach = from the middle to the racks' sides)."""
    A = Piece(name, col, M, loc)
    w, d, h, fy = 0.56, 0.42, 1.62, -0.21
    A.box("r_frame", (w - 0.04, d - 0.04, 0.08), (0, 0, 0.04))
    A.box("r_blue", (w, d, h - 0.08), (0, 0, 0.08 + (h - 0.08) / 2), r=0.012)
    A.box("r_mid", (w - 0.06, 0.012, 0.66), (0, fy - 0.006, 1.245), r=0.004)
    for sx in (-1, 1):
        for sz in (-1, 1):
            A.screw(sx * 0.233, fy - 0.012, 1.245 + sz * 0.312, 0.006)
    y = fy - 0.012
    for i in range(12):
        A.box("r_void", (0.36, 0.002, 0.007), (0, fy - 0.0008, 0.32 + i * 0.026))
    zc = 1.16
    A.lathe("r_alu", [(0, 0), (0, 0.150), (0.006, 0.150), (0.009, 0.146), (0.009, 0)], (0, y, zc), seg=96)
    for s in (-1, 1):                                         # end stops and engraved arc
        a = s * THROW
        A.lathe("r_black", [(0.009, 0), (0.009, 0.010), (0.020, 0.010), (0.020, 0)], (math.sin(a) * 0.128, y, zc + math.cos(a) * 0.128), seg=20)
    A.finish()
    A.strokes([arc(0, 0, 0.118, -40, 40, 24)], 0.005, (0, y - 0.0094, zc), "r_ink")
    lamps = []
    for s, body in zip((-1, 1), labels):
        k = A.own(f"lamp{s}", mat_lamp(f"{name}_lamp{s}", (0.10, 0.055, 0.01), AMBER, 1.5, 1.0 if s == at else 0.0))
        x, z = s * 0.150, 1.430
        A.lathe("bright", [(0, 0), (0, 0.034), (0.008, 0.034), (0.010, 0.030), (0.010, 0)], (x, y, z), seg=40)
        A.lathe(k, [(0.010, 0), (0.010, 0.025), (0.020, 0.023), (0.027, 0.014), (0.029, 0)], (x, y, z), seg=36)
        A.plate(body, 0.026, (x, y, 1.515), w=0.19)
        lamps.append(M[k])
        A.box("r_mid", (reach - w / 2 + 0.02, 0.12, 0.14), (s * (w / 2 + (reach - w / 2) / 2), 0.05, 0.52), r=0.006)      # duct
        A.box("bright", (0.02, 0.15, 0.17), (s * (w / 2 + 0.010), 0.05, 0.52), r=0.003)
        A.box("bright", (0.02, 0.15, 0.17), (s * (reach - 0.010), 0.05, 0.52), r=0.003)
    A.finish()
    L = Piece(name + "_lever", col, M, (0, y - 0.009, zc), parent=A.root)
    L.lathe("bright", [(0, 0), (0, 0.044), (0.022, 0.044), (0.028, 0.036), (0.028, 0)], (0, 0, 0), seg=48)
    L.box("bright", (0.030, 0.013, 0.150), (0, -0.034, 0.070), r=0.004)
    L.cyl("r_red", (0, -0.034, 0.105), (0, -0.034, 0.225), 0.019, 28, 0.024)
    L.lathe("r_red", [(0, 0.024), (0.010, 0.021), (0.016, 0.012), (0.018, 0)] + [(0, 0)], (0, -0.034, 0.225), axis=(0, 0, 1), seg=28)
    L.finish()
    L.root.rotation_euler = (0, at * THROW, 0)
    return {"root": A.root, "lever": L.root, "lamps": lamps, "at": at, "name": name}


def switch_throw(S, f0, f1, to=1.0):
    """The lever swings from where it is to `to` (-1 left, +1 right) with a small bounce; the lamps change on contact."""
    frm = S["at"]
    obj_keys(S["lever"], "rotation_euler", [(f0, frm * THROW), (f1, to * THROW), (f1 + 3, to * THROW * 0.93), (f1 + 6, to * THROW)], 1)
    for s, m in zip((-1, 1), S["lamps"]):
        if s == to:
            val_keys(m, "power", [(f1 - 1, 0.0), (f1 + 2, 1.0)])
        elif s == frm:
            val_keys(m, "power", [(f0, 1.0), (f0 + 4, 0.0)])
    S["at"] = to


# ----------------------------------------------------------------------------- the panel: a switch that springs back, a bar that restarts

DOWN, UP = math.radians(38), math.radians(-38)
SW = (-0.05, 0.88)               # the toggle's x, z
BAR_Z = 1.56


def mat_bar(name, color=AMBER, strength=0.95):
    """Value node "fill" 0..1; UV.x runs along the bar. The filled part is made of blocks."""
    mat, sock = e2f.mat_emission(name, color, 1.0)
    nd = e2f.Nodes(mat.node_tree)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(nd.new("ShaderNodeUVMap").outputs["UV"], sep.inputs[0])
    u = sep.outputs["X"]
    on = nd.math("LESS_THAN", u, ep._value(nd, "fill", 0.0))
    gap = nd.math("GREATER_THAN", nd.math("FRACT", nd.math("MULTIPLY", u, 40.0)), 0.14)
    on = nd.math("MULTIPLY", on, gap)
    nd.set(sock.node, "Strength", nd.math("MULTIPLY", ep._value(nd, "power", 1.0), nd.math("ADD", 0.015, nd.math("MULTIPLY", on, strength))))
    return mat


def build_panel(name, col, M, loc, plate="BACKUP EQUIPMENT", title="REBUILDING THE SYSTEM'S TIME", fill=0.0):
    A = Piece(name, col, M, loc)
    w, d, h, fy = 1.16, 0.70, 2.10, -0.35
    A.box("r_frame", (w - 0.04, d - 0.04, 0.08), (0, 0, 0.04))
    A.box("r_case", (w, d - 0.03, h - 0.08), (0, 0.015, 0.08 + (h - 0.08) / 2), r=0.008)
    for s in (-1, 1):
        A.box("r_door", (0.05, 0.06, h - 0.08), (s * (w / 2 - 0.025), fy + 0.030, 0.08 + (h - 0.08) / 2), r=0.004)
    A.box("r_door", (w - 0.10, 0.06, 0.05), (0, fy + 0.030, h - 0.025), r=0.004)
    pw, y = w - 0.106, fy + 0.012

    def panel(z, ph, key):
        A.box(key, (pw, 0.02, ph - 0.006), (0, y + 0.010, z), r=0.003)
        for sx in (-1, 1):
            for sz in (-1, 1):
                A.screw(sx * (pw / 2 - 0.022), y, z + sz * (ph / 2 - 0.026), 0.0065)

    g = A.own("led", mat_lamp(name + "_led", (0.02, 0.10, 0.03), GREEN, 1.7, 1.0, blink=True))
    panel(1.94, 0.19, "r_door")
    for k in range(38):
        A.box("r_void", (0.014, 0.002, 0.12), (-0.444 + k * 0.024, y - 0.0003, 1.94))
    # the display
    panel(BAR_Z, 0.55, "r_mid")
    A.box("r_black", (0.92, 0.024, 0.44), (0, y - 0.008, BAR_Z), r=0.010, seg=3)
    A.box("r_win", (0.872, 0.004, 0.392), (0, y - 0.0205, BAR_Z))
    ys = y - 0.0235
    glow = mat_glow(name + "_title", ICE, 0.95)
    A.text(title, 0.0290, (0, ys, BAR_Z + 0.115), glow)
    bar = mat_bar(name + "_bar")
    A.screen(bar, (0, ys, BAR_Z), 0.752, 0.070)
    W, H = 0.782, 0.100
    A.strokes([[(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2), (-W / 2, -H / 2)]], 0.0045, (0, ys, BAR_Z), glow)
    pct = mat_seven(name + "_pct", AMBER, 3, blank=True, strength=1.0)
    A.seven(pct, (-0.030, ys, BAR_Z - 0.118), 0.078, 3, 0.74)
    A.text("%", 0.052, (0.098, ys, BAR_Z - 0.128), mat_glow(name + "_pctsign", AMBER, 1.0))
    # the switch
    panel(1.175, 0.22, "r_door")
    for k in range(38):
        A.box("r_void", (0.014, 0.002, 0.13), (-0.444 + k * 0.024, y - 0.0003, 1.175))
    panel(0.84, 0.45, "r_face")
    x, z = SW
    A.plate(plate, 0.036, (0, y, 0.995), w=0.62)
    A.box("r_black", (0.120, 0.010, 0.190), (x, y - 0.005, z - 0.075), r=0.004)
    zc = z - 0.075
    A.lathe("bright", [(0.010, 0), (0.010, 0.040), (0.018, 0.040), (0.018, 0.029), (0.034, 0.027), (0.034, 0.018), (0.020, 0.016), (0.020, 0)], (x, y, zc), seg=6)
    A.lathe("r_alu", [(0.010, 0.018), (0.010, 0.027), (0.036, 0.026), (0.036, 0.018)], (x, y, zc), seg=40)
    for s in (-1, 1):                                       # guard bars
        A.tube("bright", [(x + s * 0.075, y, zc - 0.085), (x + s * 0.075, y - 0.075, zc - 0.085), (x + s * 0.075, y - 0.075, zc + 0.085), (x + s * 0.075, y, zc + 0.085)], 0.0065, 0.030, 12)
    lamp = A.own("lamp", mat_lamp(name + "_lamp", (0.015, 0.10, 0.03), GREEN, 1.5, 0.0))
    fail = A.own("fail", mat_lamp(name + "_fail", (0.16, 0.006, 0.005), RED, 1.5, 1.0))
    for k, xx in ((fail, x - 0.21), (lamp, x + 0.21)):
        A.lathe("bright", [(0, 0), (0, 0.036), (0.008, 0.036), (0.011, 0.031), (0.011, 0)], (xx, y, zc), seg=40)
        A.lathe(k, [(0.011, 0), (0.011, 0.026), (0.021, 0.024), (0.029, 0.015), (0.031, 0)], (xx, y, zc), seg=36)
    A.box("r_win", (0.15, 0.003, 0.05), (0.375, y - 0.001, zc + 0.02))
    for k in range(6):
        A.box(g, (0.014, 0.002, 0.014 + 0.004 * (k % 4)), (0.322 + k * 0.021, y - 0.003, zc + 0.02))
    for k in range(4):
        A.cyl("r_knob", (0.32 + k * 0.036, y, zc - 0.045), (0.32 + k * 0.036, y - 0.012, zc - 0.045), 0.012, 20)
    # below
    for z0, ph in ((0.505, 0.22), (0.245, 0.30)):
        panel(z0, ph, "r_mid" if ph < 0.3 else "r_door")
        if ph < 0.3:
            for k in range(9):
                xx = -0.40 + k * 0.10
                A.box("r_case", (0.092, 0.012, ph - 0.05), (xx, y - 0.005, z0), r=0.003)
                A.box("r_alu", (0.05, 0.006, 0.010), (xx, y - 0.014, z0 + 0.060), r=0.002)
                A.cyl(g, (xx + 0.03, y - 0.011, z0 + 0.035), (xx + 0.03, y - 0.0145, z0 + 0.035), 0.0045, 10)
    A.finish()
    L = Piece(name + "_lever", col, M, (x, y - 0.024, zc), parent=A.root)
    L.P.cyl("bright", (0, 0, 0), (0, -0.100, 0), 0.0105, 28, 0.0155)
    L.P.lathe("bright", [(0, 0.0155), (0.006, 0.0140), (0.011, 0.0085), (0.013, 0), (0, 0)], (0, -0.100, 0), (0, -1, 0), 28)
    L.finish()
    L.root.rotation_euler = (DOWN, 0, 0)
    R = {"root": A.root, "lever": L.root, "lamp": M[lamp], "fail": M[fail], "bar": bar, "pct": pct, "title": glow, "leds": M[g]}
    val(bar, "fill", fill)
    val(pct, "number", round(fill * 100))
    return R


def flip_back(R, f0, hold=14, up=4, back=4):
    """At f0 the switch is thrown up (`up` frames), holds, then springs back down by itself; the green lamp only
    flickers while it is up, the red one goes on again. Returns the frame it is down again."""
    a, b = f0 + up, f0 + up + hold
    obj_keys(R["lever"], "rotation_euler", [(f0, DOWN), (a, UP), (b, UP)], 0)
    obj_keys(R["lever"], "rotation_euler", [(b + back, DOWN * 1.06), (b + back + 2, DOWN * 0.72), (b + back + 5, DOWN), (b + back + 7, DOWN * 0.93), (b + back + 9, DOWN)], 0)
    val_keys(R["fail"], "power", [(a - 1, 1.0), (a, 0.0), (b + back - 1, 0.0), (b + back, 1.0)])
    fl = [(a - 1, 0.0), (a, 0.9)]
    k = a + 2
    while k < b:
        fl += [(k, 0.15 if (k - a) % 4 else 0.8)]
        k += 2
    val_keys(R["lamp"], "power", fl + [(b, 0.0)])
    return b + back


def bar_key(R, pts):
    """The bar and its percent digits; pts 0..1, straight between the keys. For a restart: (f, .62), (f + 1, 0)."""
    val_keys(R["bar"], "fill", pts)
    val_keys(R["pct"], "number", [(f, v * 100) for f, v in pts])


# ----------------------------------------------------------------------------- the bench receivers

PAGES = ("ignored", "position", "frozen", "error", "off")
RW, RH, RD = 0.30, 0.150, 0.230                    # a receiver's case
SCR = (-0.030, 0.088)                               # the screen's center x, z
SCW, SCH = 0.198, 0.096


def build_receiver(name, col, M, loc, yaw=0.0, page="position", lat="36.9417 N", lon="76.3289 W", inputs=1, error="ERROR", words=("GPS: IGNORED", "POSITION OK")):
    """A bench GPS receiver: a rounded case, a recessed screen, keys, a status lamp, antenna(s) on top or cables in."""
    A = Piece(name, col, M, loc, yaw)
    fy = -RD / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.cyl("r_black", (sx * 0.115, sy * 0.080, 0), (sx * 0.115, sy * 0.080, 0.014), 0.013, 20)
    z0 = 0.012
    A.box("r_mid", (RW, RD, RH), (0, 0, z0 + RH / 2), r=0.010, seg=4)
    A.box("r_case", (RW + 0.008, 0.022, RH + 0.008), (0, fy - 0.004, z0 + RH / 2), r=0.009, seg=4)
    y = fy - 0.015
    sx, sz = SCR
    A.box("r_black", (SCW + 0.026, 0.008, SCH + 0.026), (sx, y - 0.002, sz), r=0.0035, seg=3)
    lcd = mat_glow(name + "_lcd", (0.10, 0.32, 0.42), 0.028)
    A.box("r_win", (SCW + 0.006, 0.002, SCH + 0.006), (sx, y - 0.0062, sz))
    A.screen(lcd, (sx, y - 0.0076, sz), SCW, SCH)
    ys = y - 0.0082
    # controls: a knob, three keys, the status lamp
    kx = 0.112
    A.lathe("r_knob", [(0, 0), (0, 0.0175), (0.010, 0.0165), (0.0125, 0.0145), (0.0125, 0)], (kx, y, 0.112), seg=40)
    A.box("r_white", (0.0018, 0.0006, 0.009), (kx, y - 0.0129, 0.121))
    for i in range(3):
        A.box("r_light", (0.026, 0.005, 0.0085), (kx, y - 0.002, 0.080 - i * 0.0145), r=0.0016)
    led = A.own("led", mat_status(name + "_led"))
    A.lathe("bright", [(0, 0), (0, 0.0062), (0.002, 0.0062), (0.002, 0)], (kx, y, 0.034), seg=24)
    A.lathe(led, [(0.002, 0), (0.002, 0.0045), (0.005, 0.003), (0.006, 0)], (kx, y, 0.034), seg=20)
    for sx2 in (-1, 1):
        for zz in (0.022, 0.152):
            A.screw(sx2 * 0.143, y, zz, 0.0032)
    for i in range(9):
        for s in (-1, 1):
            A.box("r_void", (0.0015, 0.010, 0.07), (s * RW / 2, -0.05 + i * 0.018, 0.085))
    top = z0 + RH
    R = {"root": A.root, "name": name, "led": M[led], "lcd": lcd, "mats": {}, "pages": {}, "inputs": [], "top": top}
    if inputs == 1:
        A.lathe("r_black", [(0, 0), (0, 0.022), (0.006, 0.020), (0.006, 0)], (0.06, 0.03, top), axis=(0, 0, 1), seg=36)
        A.cyl("bright", (0.06, 0.03, top), (0.06, 0.03, top + 0.085), 0.0045, 16)
        A.lathe("r_white", dome(0.036, 0.028, 0.012), (0.06, 0.03, top + 0.078), axis=(0, 0, 1), seg=48)
    # the pages
    G = {"ignored": mat_glow(name + "_p_ign", GREEN, 0.95), "position": mat_glow(name + "_p_pos", ICE, 1.0), "frozen": mat_glow(name + "_p_frz", (0.45, 0.60, 0.68), 0.30),
         "lock": mat_glow(name + "_p_lock", AMBER, 1.0), "error": mat_glow(name + "_p_err", RED, 1.25)}
    R["mats"] = G
    pg = {k: [] for k in PAGES}
    p = lambda x, z: (sx + x, ys, sz + z)      # noqa: E731
    fw, fh = SCW * 0.95, SCH * 0.90

    def frame(m):
        return A.strokes([[(-fw / 2, -fh / 2), (fw / 2, -fh / 2), (fw / 2, fh / 2), (-fw / 2, fh / 2), (-fw / 2, -fh / 2)]], 0.0014, p(0, 0), m)

    def bars(m):
        return A.polys([[(x, 0), (x + 0.004, 0), (x + 0.004, h), (x, h)] for x, h in ((0.0, 0.004), (0.006, 0.007), (0.012, 0.010), (0.018, 0.013))], p(0.062, 0.024), m)

    pg["ignored"] = [frame(G["ignored"]), A.text(words[0], 0.0165, p(0, 0.002), G["ignored"])]
    for k, m in (("position", G["position"]), ("frozen", G["frozen"])):
        shift = 0.0 if k == "position" else -0.030
        pg[k] = [A.text(words[1], 0.0085, p(-0.084, 0.030), m, "LEFT"), A.text(lat, 0.0165, p(0.004 + shift, 0.004), m), A.text(lon, 0.0165, p(0.004 + shift, -0.022), m)]
        if k == "position":
            pg[k].append(bars(m))
    for k, m, x, hh in (("frozen", G["lock"], 0.066, 0.044), ("error", G["error"], 0.066, 0.044)):
        body, sh, sw = padlock(hh)
        pg[k] += [A.polys(body, p(x, -0.004), m), A.strokes(sh, sw, p(x, -0.004), m), A.polys([[(-0.0022, -0.013), (0.0022, -0.013), (0.0022, -0.004), (-0.0022, -0.004)]], (sx + x, ys - 0.0003, sz - 0.004), "r_void")]
    pg["error"] += [frame(G["error"]), A.text(error, 0.0225, p(-0.024, 0.0), G["error"])]
    R["pages"] = pg
    if inputs > 1:
        cols = ((0.12, 0.45, 1.0), (1.0, 0.62, 0.08), (0.90, 0.95, 1.0), (0.62, 0.25, 1.0))
        for i in range(inputs):
            x = (i - (inputs - 1) / 2) * 0.062
            ax, ay = (i - (inputs - 1) / 2) * 0.200, 0.17 + 0.02 * (i % 2)
            c = cols[i % 4]
            cab = A.own(f"cab{i}", mat_lamp(f"{name}_cab{i}", tuple(v * 0.16 + 0.004 for v in c), c, 0.55, 0.0, 0.45))
            lam = A.own(f"in{i}", mat_lamp(f"{name}_in{i}", tuple(v * 0.12 + 0.004 for v in c), c, 1.4, 0.0))
            A.lathe("r_brass", [(0, 0), (0, 0.010), (0.004, 0.010), (0.004, 0.0065), (0.018, 0.0065), (0.018, 0)], (x, 0.0, top), axis=(0, 0, 1), seg=6)
            A.lathe("bright", [(0.012, 0), (0.012, 0.0085), (0.028, 0.0085), (0.030, 0.005), (0.030, 0)], (x, 0.0, top), axis=(0, 0, 1), seg=24)
            A.lathe(lam, [(0, 0), (0, 0.0048), (0.003, 0.0035), (0.004, 0)], (x, -0.050, top), axis=(0, 0, 1), seg=16)
            A.tube(cab, [(x, 0, top + 0.029), (x, 0, top + 0.075), (x * 1.6, 0.09, top + 0.095), (ax, ay - 0.0105, 0.200), (ax, ay - 0.0105, 0.362)], 0.0050, 0.040, 12)
            # each antenna on its own weighted foot behind the receiver
            hh = 0.36
            A.lathe("r_black", [(0, 0), (0, 0.048), (0.008, 0.046), (0.014, 0.020), (0.014, 0)], (ax, ay, 0), axis=(0, 0, 1), seg=48)
            A.cyl("bright", (ax, ay, 0.01), (ax, ay, hh), 0.0052, 16)
            A.lathe("r_white", dome(0.049, 0.036, 0.014), (ax, ay, hh), axis=(0, 0, 1), seg=56)
            ring = [(0.006, 0.0478), (0.006, 0.0500), (0.013, 0.0508), (0.013, 0.0486)]
            A.lathe(lam, ring, (ax, ay, hh), axis=(0, 0, 1), seg=56)
            R["inputs"].append((M[cab], M[lam]))
    A.finish()
    set_page(R, page)
    return R


def mat_status(name):
    """The status lamp: Value nodes "power" and "hue" (0 green, 1 amber, 2 red)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.2, **{"Base Color": e2f.rgba(0.05, 0.05, 0.05)})
    hue = ep._value(nd, "hue", 0.0)
    c = nd.mix(nd.math("GREATER_THAN", hue, 0.5), e2f.rgba(*GREEN), e2f.rgba(*AMBER))
    nd.set(bsdf, "Emission Color", nd.mix(nd.math("GREATER_THAN", hue, 1.5), c, e2f.rgba(*RED)))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", ep._value(nd, "power", 1.0), 1.4))
    return mat


_LED = {"ignored": (0, 1), "position": (0, 1), "frozen": (1, 1), "error": (2, 1), "off": (0, 0)}


def set_page(R, page):
    for k, objs in R["pages"].items():
        for o in objs:
            o.hide_render = o.hide_viewport = k != page
    val(R["led"], "hue", _LED[page][0])
    val(R["led"], "power", _LED[page][1])
    val(R["lcd"], "power", 0.0 if page == "off" else 1.0)


def show_page(R, steps):
    """steps = [(frame, page), ...]: the screen shows `page` from that frame on (before the first one too)."""
    for f, page in steps:
        for k, objs in R["pages"].items():
            for o in objs:
                for path in ("hide_render", "hide_viewport"):
                    e2f.key(o, path, f, k != page)
        val_keys(R["led"], "hue", [(f, _LED[page][0])], "CONSTANT")
        val_keys(R["led"], "power", [(f, _LED[page][1])], "CONSTANT")
        val_keys(R["lcd"], "power", [(f, 0.0 if page == "off" else 1.0)], "CONSTANT")


def blink(R, f0, f1, period=14):
    """The error page and the status lamp blink (on first) from f0 to f1, and stay on after."""
    f, on = f0, True
    while f < f1:
        for m in (R["mats"]["error"], R["led"]):
            val_keys(m, "power", [(f, 1.0 if on else 0.05)], "CONSTANT")
        f, on = f + period // 2, not on
    for m in (R["mats"]["error"], R["led"]):
        val_keys(m, "power", [(f1, 1.0)], "CONSTANT")


def input_key(R, k, pts):
    for m in R["inputs"][k]:
        val_keys(m, "power", pts)


# ----------------------------------------------------------------------------- the wall of sixty receivers

ROWS, COLS = 6, 10
UW, UH, UD = 0.215, 0.108, 0.16
PX, PZ, WALL_Z = 0.252, 0.196, 0.86                 # pitch across, pitch up, the lowest shelf
FROZEN = (3, 5, 8, 11, 12, 16, 19, 20, 24, 27, 28, 31, 33, 35, 38, 40, 42, 46, 47, 49, 51, 54, 57, 58)      # 24 of 60
STATE = {"green": (1, 0, 0, 1), "frozen": (0, 1, 0, 1), "reset": (0, 1, 1, 1), "dark": (0, 0, 0, 1)}


def _unit_color(nd):
    oi = nd.new("ShaderNodeObjectInfo")
    sep = nd.new("ShaderNodeSeparateColor")
    nd.l.new(oi.outputs["Color"], sep.inputs[0])
    return sep.outputs[0], sep.outputs[1], sep.outputs[2], oi.outputs["Random"]


def _emit(name):
    mat, sock = e2f.mat_emission(name, (1, 1, 1), 1.0)
    return mat, e2f.Nodes(mat.node_tree), sock.node


def mat_unit_screen():
    """All sixty screens: the object's color says the state (red channel running, green channel frozen, blue channel
    reset arrow). Value node "phase" runs the green traces."""
    mat, nd, em = _emit("unit_screen")
    g, fz, _, rnd = _unit_color(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(nd.new("ShaderNodeUVMap").outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    x = nd.math("ADD", nd.math("MULTIPLY", u, 2.0), nd.math("ADD", ep._value(nd, "phase", 0.0), nd.math("MULTIPLY", rnd, 9.0)))
    fr = nd.math("SUBTRACT", nd.math("FRACT", x), 0.5)
    beat = nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MULTIPLY", fr, fr), -260.0))           # one spike per period
    dip = nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("POWER", nd.math("SUBTRACT", fr, 0.11), 2.0), -300.0))
    y = nd.math("ADD", 0.40, nd.math("SUBTRACT", nd.math("MULTIPLY", beat, 0.42), nd.math("MULTIPLY", dip, 0.20)))
    line = nd.math("SUBTRACT", 1.35, nd.math("DIVIDE", nd.math("ABSOLUTE", nd.math("SUBTRACT", v, y)), 0.075), clamp=True)
    flat = nd.math("MULTIPLY", nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", v, 0.42)), 0.045), nd.math("GREATER_THAN", nd.math("FRACT", nd.math("MULTIPLY", u, 9.0)), 0.45))
    flat = nd.math("MULTIPLY", flat, nd.math("LESS_THAN", u, 0.56))
    gv = nd.math("MULTIPLY", g, nd.math("ADD", 0.055, nd.math("MULTIPLY", line, 1.25)))
    rv = nd.math("MULTIPLY", fz, nd.math("ADD", 0.030, nd.math("MULTIPLY", flat, 0.75)))
    add = nd.new("ShaderNodeCombineColor")
    for i, (a, b) in enumerate(zip(GREEN, RED)):
        nd.set(add, i, nd.math("ADD", 0.0012, nd.math("ADD", nd.math("MULTIPLY", gv, a), nd.math("MULTIPLY", rv, b))))
    nd.l.new(add.outputs[0], em.inputs["Color"])
    return mat


def mat_unit_mark(name, channel, color, strength):
    """Icons and lamps lit by one channel of the object's color. channel 3 = the lamp (green running, red frozen)."""
    mat, nd, em = _emit(name)
    ch = _unit_color(nd)
    if channel == 3:
        nd.set(em, "Color", nd.mix(ch[0], e2f.rgba(*RED), e2f.rgba(*GREEN)))
        nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MAXIMUM", ch[0], ch[1]), strength))
    else:
        nd.set(em, "Color", e2f.rgba(*color))
        nd.set(em, "Strength", strength)
        mx = nd.new("ShaderNodeMixShader")                  # see-through while its channel is off
        nd.set(mx, 0, ch[channel])
        nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
        nd.l.new(em.outputs[0], mx.inputs[2])
        nd.l.new(mx.outputs[0], ep._output(nd).inputs["Surface"])
    return mat


def _unit_mesh(col, M):
    """One small receiver as a single mesh, shared by all sixty."""
    mats = {"u_screen": mat_unit_screen(), "u_lock": mat_unit_mark("unit_lock", 1, AMBER, 1.1), "u_reset": mat_unit_mark("unit_reset", 2, ICE, 1.4), "u_led": mat_unit_mark("unit_led", 3, None, 1.7)}
    M.update(mats)
    A = Piece("unit", col, M)
    fy = -UD / 2
    A.box("r_light", (UW, UD, UH - 0.008), (0, 0, 0.008 + (UH - 0.008) / 2), r=0.007, seg=3)
    A.box("r_door", (UW + 0.004, 0.014, UH - 0.004), (0, fy - 0.003, 0.008 + (UH - 0.008) / 2), r=0.006, seg=3)
    for s in (-1, 1):
        A.box("r_black", (0.03, UD * 0.8, 0.008), (s * 0.075, 0, 0.004))
    y, sx, sz, sw, sh = fy - 0.010, -0.017, 0.061, 0.152, 0.068
    A.box("r_black", (sw + 0.012, 0.004, sh + 0.012), (sx, y - 0.001, sz), r=0.0015)
    A.cyl("u_led", (0.086, y, 0.030), (0.086, y - 0.003, 0.030), 0.0052, 14)
    A.cyl("r_knob", (0.086, y, 0.082), (0.086, y - 0.010, 0.082), 0.0105, 24)
    A.box("r_light", (0.018, 0.004, 0.006), (0.086, y - 0.001, 0.056), r=0.001)
    A.cyl("bright", (0.06, 0.03, UH), (0.06, 0.03, UH + 0.018), 0.003, 10)
    A.lathe("r_white", dome(0.020, 0.015, 0.007, 8), (0.06, 0.03, UH + 0.016), axis=(0, 0, 1), seg=28)
    objs = list(A.finish().values())
    objs.append(A.screen(mats["u_screen"], (sx, y - 0.0034, sz), sw, sh))
    body, shk, w = padlock(0.044)
    lx, ys = sx + 0.022, y - 0.0040
    objs += [A.polys(body, (lx, ys, sz), "u_lock"), A.strokes(shk, w, (lx, ys, sz), "u_lock")]
    ax = sx + 0.056
    objs += [A.strokes([arc(0, 0, 0.0145, 50, 340, 24)], 0.0046, (ax, ys, sz), "u_reset"),
             A.polys([[(-0.0055 + 0.0005, 0.0225), (-0.0055 + 0.0005, 0.0055), (0.0085, 0.0145)]], (ax, ys, sz), "u_reset")]
    # evaluate the modifiers and join into one mesh in the root's frame
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm, slots, order = bmesh.new(), {}, []
    uvl = bm.loops.layers.uv.new("UVMap")
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(Matrix.Translation(o.location))
        m = o.data.materials[0]
        if m.name not in slots:
            slots[m.name] = len(order)
            order.append(m)
        n0 = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            f.material_index = slots[m.name]
        bpy.data.meshes.remove(me)
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new("unit")
    bm.to_mesh(me)
    bm.free()
    for m in order:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(25))
    bpy.data.objects.remove(A.root)
    return me


def build_wall(name, col, M, loc, state="green"):
    """Sixty small receivers on six shelves, over a row of closed cabinets."""
    me = _unit_mesh(col, M)
    A = Piece(name, col, M, loc)
    W = COLS * PX + 0.05
    top = WALL_Z + ROWS * PZ + 0.02
    # the cabinets below, the uprights, the back and the shelves
    A.box("r_frame", (W - 0.06, 0.44, 0.08), (0, 0.04, 0.04))
    strip = A.own("strip", e2f.mat_emission(name + "_strip", (0.85, 0.93, 1.0), 2.2)[0])
    n = 4
    for i in range(n):
        x = (i - (n - 1) / 2) * W / n
        A.box("r_mid", (W / n - 0.004, 0.50, WALL_Z - 0.12), (x, 0.02, 0.08 + (WALL_Z - 0.12) / 2), r=0.004)
        A.box("bright", (0.010, 0.022, 0.16), (x + (0.22 if i % 2 == 0 else -0.22), -0.245, 0.62), r=0.003)
    A.box("r_top", (W + 0.05, 0.54, 0.035), (0, 0.0, WALL_Z - 0.0225), r=0.005)
    A.box("r_light", (W, 0.012, top - WALL_Z), (0, 0.18, (top + WALL_Z) / 2))
    for s in (-1, 1):
        A.box("r_frame", (0.035, 0.32, top - WALL_Z + 0.02), (s * (W / 2 + 0.0175), 0.03, (top + WALL_Z) / 2), r=0.004)
    for r in range(ROWS + 1):
        z = WALL_Z + (ROWS - r) * PZ
        if r < ROWS:
            A.box("r_frame", (W, 0.30, 0.014), (0, 0.03, z - 0.0), r=0.003)
            A.box("r_alu", (W, 0.006, 0.018), (0, -0.122, z), r=0.0015)
        if r < ROWS:                                       # a slim light strip under each shelf
            A.box(strip, (W - 0.06, 0.010, 0.004), (0, -0.106, z - 0.0090))
    A.finish()
    lamp = A.own("cab", e2f.mat_plain(name + "_cab", (0.02, 0.022, 0.026), rough=0.5))
    units = []
    for r in range(ROWS):
        z = WALL_Z + (ROWS - 1 - r) * PZ + (0.007 if r < ROWS - 1 else -0.005)
        for c in range(COLS):
            x = (c - (COLS - 1) / 2) * PX
            o = bpy.data.objects.new(f"{name}_u{r * COLS + c:02d}", me)
            o.location = (x, 0.0, z)
            e2f.link(o, col)
            o.parent = A.root
            o.color = STATE[state]
            units.append(o)
            A.tube(lamp, [(x - 0.06, 0.07, z + 0.05), (x - 0.06, 0.135, z + 0.05), (x - 0.06, 0.15, z + 0.165)], 0.004, 0.02, 6)
    A.finish()
    return {"root": A.root, "units": units, "screen": M["u_screen"], "size": (W, top)}


def unit_state(W, i, frame, state, fade=4):
    """Unit i changes to `state` over `fade` frames from `frame` on."""
    o = W["units"][i]
    old = tuple(o.color)
    obj_keys(o, "color", [(frame, old), (frame + max(1, fade), STATE[state])], mode="LINEAR")


def all_state(W, frame, state, only=None, skip=(), fade=4, spread=0, seed=2):
    """Many units at once; spread = the changes start at random within that many frames."""
    rnd = random.Random(seed)
    for i in (range(len(W["units"])) if only is None else only):
        if i not in skip:
            unit_state(W, i, frame + (rnd.randint(0, spread) if spread else 0), state, fade)


def freeze_wave(W, f0, f1, state="frozen", units=FROZEN, seed=5):
    """The 24 units of FROZEN freeze one after another, in mixed order, between f0 and f1."""
    order = list(units)
    random.Random(seed).shuffle(order)
    for k, i in enumerate(order):
        unit_state(W, i, round(f0 + (f1 - f0) * k / max(1, len(order) - 1)), state, 2)


def wall_run(W, f0, f1, speed=0.6):
    """The green traces run (periods per second)."""
    val_keys(W["screen"], "phase", [(f0, 0.0), (f1, speed * (f1 - f0) / 30)])


# ----------------------------------------------------------------------------- the chart recorder

CW, CH = 0.92, 0.46                                 # the paper on the board
U0, U1, V0, V1 = 0.085, 0.945, 0.135, 0.90            # the plot area in the paper's UV
CURVE_TOP, CURVE_POW, LIMIT = 0.92, 2.3, 0.34
CROSS = (LIMIT / CURVE_TOP) ** (1 / CURVE_POW)         # progress at which the curve passes the dashed limit (0.65)


def curve_uv(s):
    return U0 + (U1 - U0) * s, V0 + (V1 - V0) * CURVE_TOP * max(0.0, s) ** CURVE_POW


def mat_chart(name):
    """The paper: printed grid, two ink axes, the dashed limit and the pen's curve. Value nodes: "progress" 0..1,
    "limit" 0..1 (the dashed line's strength)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.72)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(nd.new("ShaderNodeUVMap").outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    x, y = nd.math("MULTIPLY", u, CW), nd.math("MULTIPLY", v, CH)

    def rule(c, step, w):
        f = nd.math("FRACT", nd.math("ADD", nd.math("DIVIDE", c, step), 0.5))
        return nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", f, 0.5)), w / step / 2)

    def within(c, a, b):
        return nd.math("MULTIPLY", nd.math("GREATER_THAN", c, a), nd.math("LESS_THAN", c, b))

    x0, x1, y0, y1 = U0 * CW, U1 * CW, V0 * CH, V1 * CH
    xx, yy = nd.math("SUBTRACT", x, x0), nd.math("SUBTRACT", y, y0)
    inside = nd.math("MULTIPLY", within(x, x0 - 0.001, x1 + 0.001), within(y, y0 - 0.001, y1 + 0.001))
    fine = nd.math("MAXIMUM", rule(xx, 0.0113, 0.0007), rule(yy, 0.0113, 0.0007))
    bold = nd.math("MAXIMUM", rule(xx, 0.0565, 0.0016), rule(yy, 0.0565, 0.0016))
    paper = nd.mix(nd.math("MULTIPLY", nd.noise(4.0, 5.0, 0.6), 0.25), e2f.rgba(0.66, 0.645, 0.58), e2f.rgba(0.54, 0.52, 0.45))
    ink = e2f.rgba(0.20, 0.42, 0.42)
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", fine, inside), 0.34), paper, ink)
    c = nd.mix(nd.math("MULTIPLY", nd.math("MULTIPLY", bold, inside), 0.80), c, ink)
    ax = nd.math("MAXIMUM", nd.math("MULTIPLY", within(x, x0 - 0.0014, x0 + 0.0014), within(y, y0 - 0.0014, y1 + 0.012)), nd.math("MULTIPLY", within(y, y0 - 0.0014, y0 + 0.0014), within(x, x0 - 0.0014, x1 + 0.012)))
    c = nd.mix(ax, c, e2f.rgba(0.012, 0.014, 0.020))
    yl = y0 + (y1 - y0) * LIMIT
    dash = nd.math("MULTIPLY", within(y, yl - 0.0021, yl + 0.0021), nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", xx, 0.026)), 0.62))
    dash = nd.math("MULTIPLY", nd.math("MULTIPLY", dash, within(x, x0, x1)), ep._value(nd, "limit", 1.0))
    c = nd.mix(dash, c, e2f.rgba(0.62, 0.022, 0.012))
    s = nd.math("DIVIDE", xx, x1 - x0, clamp=True)
    A = (y1 - y0) * CURVE_TOP
    f = nd.math("ADD", y0, nd.math("MULTIPLY", nd.math("POWER", s, CURVE_POW), A))
    slope = nd.math("MULTIPLY", nd.math("POWER", s, CURVE_POW - 1), A * CURVE_POW / (x1 - x0))
    dist = nd.math("DIVIDE", nd.math("ABSOLUTE", nd.math("SUBTRACT", y, f)), nd.math("SQRT", nd.math("ADD", 1.0, nd.math("MULTIPLY", slope, slope))))
    drawn = nd.math("MULTIPLY", nd.math("GREATER_THAN", x, x0), nd.math("LESS_THAN", x, nd.math("ADD", x0, nd.math("MULTIPLY", ep._value(nd, "progress", 0.0), x1 - x0))))
    pen = nd.math("MULTIPLY", nd.math("SUBTRACT", 3.0, nd.math("DIVIDE", dist, 0.0014), clamp=True), drawn)
    c = nd.mix(pen, c, e2f.rgba(0.010, 0.035, 0.30))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Normal", nd.bump(nd.noise(320.0, 3.0), strength=0.05, distance=0.0005))
    return mat


def build_chart(name, col, M, loc, progress=0.0, axis=("ERROR", "TIME"), tilt=14.0):
    """A chart recorder: a paper web runs from one roll to the other over a tilted board; a bar carries the pen."""
    B = Piece(name, col, M, loc)
    B.box("r_mid", (CW + 0.36, 0.40, 0.105), (0, 0.02, 0.0625), r=0.010, seg=3)
    B.box("r_case", (CW + 0.37, 0.018, 0.112), (0, -0.182, 0.0625), r=0.006, seg=3)
    for s in (-1, 1):
        for sy in (-1, 1):
            B.cyl("r_black", (s * 0.56, 0.02 + sy * 0.15, 0), (s * 0.56, 0.02 + sy * 0.15, 0.012), 0.018, 20)
    y = -0.191
    g = B.own("led", mat_lamp(name + "_led", (0.02, 0.10, 0.03), GREEN, 1.5, 1.0))
    for i in range(3):
        B.lathe("r_knob", [(0, 0), (0, 0.024), (0.004, 0.024), (0.006, 0.019), (0.017, 0.017), (0.019, 0.014), (0.019, 0)], (0.36 + i * 0.075, y, 0.064), seg=40)
        B.box("r_white", (0.002, 0.0006, 0.011), (0.36 + i * 0.075, y - 0.0194, 0.073))
    for i in range(5):
        B.box("r_light", (0.030, 0.007, 0.016), (-0.52 + i * 0.042, y - 0.003, 0.064), r=0.002)
    B.cyl(g, (-0.28, y, 0.064), (-0.28, y - 0.004, 0.064), 0.006, 16)
    B.finish()
    T = Piece(name + "_board", col, M, (0, 0.03, 0.112), parent=B.root)
    T.root.rotation_euler = (-math.radians(tilt), 0, 0)
    z0 = 0.060
    zc = z0 + CH / 2
    T.box("r_case", (CW + 0.30, 0.050, CH + 0.15), (0, 0.030, zc), r=0.010, seg=3)
    T.box("r_alu", (CW + 0.03, 0.010, CH + 0.03), (0, 0.004, zc), r=0.002)
    for s in (-1, 1):                                     # the rolls
        x = s * (CW / 2 + 0.062)
        T.cyl("r_paper", (x, -0.004, zc - CH / 2), (x, -0.004, zc + CH / 2), 0.044 if s > 0 else 0.030, 48)
        T.cyl("r_black", (x, -0.004, zc - CH / 2 - 0.040), (x, -0.004, zc + CH / 2 + 0.040), 0.009, 20)
        for sz in (-1, 1):
            T.lathe("r_alu", [(0, 0), (0, 0.054), (0.005, 0.054), (0.005, 0)], (x, -0.004, zc + sz * (CH / 2 + 0.005) - (0.0 if sz > 0 else 0.005)), axis=(0, 0, 1), seg=56)
            T.box("r_case", (0.050, 0.050, 0.020), (x, 0.012, zc + sz * (CH / 2 + 0.035)), r=0.004)
    # the web reaches out to the rolls on both sides
    for s in (-1, 1):
        T.box("r_paper", (0.052, 0.0008, CH), (s * (CW / 2 + 0.0255), -0.0030, zc))
    for k in range(48):                                    # sprocket holes along both edges
        x = -CW / 2 + 0.012 + k * (CW - 0.024) / 47
        for sz in (-1, 1):
            T.cyl("r_void", (x, -0.0032, zc + sz * (CH / 2 - 0.010)), (x, -0.0040, zc + sz * (CH / 2 - 0.010)), 0.0026, 10)
    for sz in (-1, 1):                                     # the bar's rails
        T.box("bright", (CW + 0.06, 0.012, 0.012), (0, -0.022, zc + sz * (CH / 2 + 0.024)), r=0.003)
        for s in (-1, 1):
            T.box("r_case", (0.020, 0.036, 0.022), (s * (CW / 2 + 0.022), -0.012, zc + sz * (CH / 2 + 0.024)), r=0.003)
    T.finish()
    mat = mat_chart(name + "_paper")
    paper = T.screen(mat, (0, -0.0033, zc), CW, CH)
    if axis:
        T.text(axis[0], 0.0150, (-CW / 2 + 0.036, -0.0037, zc + CH / 2 - 0.080), rot=(math.radians(90), math.radians(-90), 0))
        T.text(axis[1], 0.0150, (CW * (U1 - 0.5) - 0.030, -0.0037, zc - CH / 2 + 0.036))
    G = Piece(name + "_bar", col, M, (0, 0, zc), parent=T.root)
    G.box("r_alu", (0.016, 0.010, CH + 0.072), (0.013, -0.031, 0), r=0.003)
    for sz in (-1, 1):
        G.box("r_black", (0.046, 0.026, 0.026), (0.013, -0.030, sz * (CH / 2 + 0.024)), r=0.004)
    G.finish()
    N = Piece(name + "_pen", col, M, (0, 0, 0), parent=G.root)
    N.box("r_black", (0.034, 0.020, 0.034), (0.013, -0.043, 0.012), r=0.004)
    N.cyl("r_red", (0.0, -0.058, 0.010), (0.0, -0.022, 0.004), 0.0062, 20)
    N.cyl("bright", (0.0, -0.022, 0.004), (0.0, -0.0045, 0.0), 0.0030, 14, 0.0008)
    N.finish()
    C = {"root": B.root, "board": T.root, "bar": G.root, "pen": N.root, "paper": mat, "paper_obj": paper}
    val(mat, "progress", progress)
    _pen(C, progress)
    return C


def _pen(C, p, frame=None):
    u, v = curve_uv(p)
    C["bar"].location.x, C["pen"].location.z = (u - 0.5) * CW, (v - 0.5) * CH
    if frame is not None:
        C["bar"].keyframe_insert("location", index=0, frame=frame)
        C["pen"].keyframe_insert("location", index=2, frame=frame)


def chart_key(C, pts):
    """The pen draws: progress 0..1, straight between the keys; bar and pen are keyed on every frame to stay on the ink."""
    val_keys(C["paper"], "progress", pts)
    fr = {round(f) for f, _ in pts}
    for (a, pa), (b, pb) in zip(pts, pts[1:]):
        for f in range(round(a), round(b) + 1):
            fr.add(f)
            _pen(C, pa + (pb - pa) * (f - a) / max(1e-6, b - a), f)
    if len(pts) == 1:
        _pen(C, pts[0][1], pts[0][0])
    _interp(C["bar"], "location", fr, "LINEAR")
    _interp(C["pen"], "location", fr, "LINEAR")


def chart_point(C, p):
    """World point of the curve at progress p (for a camera or a label)."""
    bpy.context.view_layer.update()
    u, v = curve_uv(p)
    return C["paper_obj"].matrix_world @ Vector(((u - 0.5) * CW, 0, (v - 0.5) * CH))


# ----------------------------------------------------------------------------- the round gauge

GA = 125.0                                          # the dial runs from -GA to +GA degrees


def mat_fill_arc(name, color=AMBER, strength=0.75):
    """The colored band behind the needle: Value node "value" 0..1 (how far it reaches)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.45)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    a = nd.math("DIVIDE", nd.math("ADD", nd.math("ARCTAN2", sep.outputs["X"], sep.outputs["Z"]), math.radians(GA)), math.radians(2 * GA))
    on = nd.math("LESS_THAN", a, ep._value(nd, "value", 1.0))
    nd.set(bsdf, "Base Color", nd.mix(on, e2f.rgba(0.30, 0.295, 0.27), e2f.rgba(0.70, 0.22, 0.015)))
    nd.set(bsdf, "Emission Color", e2f.rgba(*color))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", on, strength * 0.25))
    return mat


def gauge_rad(percent):
    return math.radians(-GA + 2 * GA * percent / 100)


def build_gauge(name, col, M, loc, r=0.22, value=100.0, lift=0.30):
    """A big round gauge, 0 to 100%, on a cast foot. `loc` is where the foot stands; the dial's center is `lift` up."""
    F = Piece(name, col, M, loc)
    F.lathe("r_case", [(0, 0), (0, 0.130), (0.012, 0.130), (0.024, 0.112), (0.034, 0.050), (0.034, 0)], (0, 0.03, 0), axis=(0, 0, 1), seg=72)
    F.cyl("r_alu", (0, 0.045, 0.02), (0, 0.045, lift - r * 0.8), 0.026, 32)
    F.finish()
    A = Piece(name + "_dial", col, M, (0, 0, lift), parent=F.root)
    A.lathe("r_case", [(-0.085, 0), (-0.085, r * 0.92), (-0.070, r + 0.004), (0.0, r + 0.004), (0.0, 0)], (0, 0, 0), seg=96)
    A.lathe("bright", [(-0.012, r), (-0.012, r + 0.022), (0.018, r + 0.024), (0.030, r + 0.016), (0.032, r + 0.004), (0.010, r - 0.002), (0.0, r - 0.002)], (0, 0, 0), seg=128)
    A.lathe("r_plate", [(0.0, 0), (0.0, r - 0.001), (0.003, r - 0.001), (0.003, 0)], (0, 0, 0), seg=96)
    y = -0.0036
    for i in range(101 if r > 0.15 else 51):
        t = gauge_rad(i if r > 0.15 else i * 2)
        big, mid = i % 25 == 0, i % 5 == 0
        L = 0.034 if big else (0.020 if mid else 0.011)
        L *= r / 0.22
        q = r * 0.790 - L / 2
        A.P.box("r_ink", ((0.0056 if big else 0.0030 if mid else 0.0014) * r / 0.22, 0.0009, L), (math.sin(t) * q, y, math.cos(t) * q), rot=(0, t, 0))
    A.lathe("r_brass", [(0, 0), (0, 0.026), (0.016, 0.024), (0.022, 0.016), (0.022, 0)], (0, -0.016, 0), seg=48)
    A.finish()
    for n in (0, 25, 50, 75, 100):
        t = gauge_rad(n)
        q = r * 0.875
        A.text(f"{n}%" if n == 100 else str(n), r * 0.112, (math.sin(t) * q, y - 0.0003, math.cos(t) * q) if n not in (0, 100) else (math.copysign(r * 0.46, n - 50), y - 0.0003, -r * 0.72))
    band = mat_fill_arc(name + "_band")
    A.strokes([arc(0, 0, r * 0.590, -GA, GA, 120)], r * 0.050, (0, y, 0), band)
    N = Piece(name + "_needle", col, M, (0, -0.0125, 0), parent=A.root)
    N.P.lathe("r_red", [(-r * 0.20, 0.0050), (0, 0.0062), (r * 0.74, 0.0010), (r * 0.74, 0), (-r * 0.20, 0)], (0, 0, 0), (0, 0, 1), 4, ref=(1, 0, 1))
    N.lathe("r_red", [(-0.003, 0), (-0.003, 0.021), (0.003, 0.021), (0.003, 0)], (0, 0, 0), seg=40)
    N.finish()
    G = {"root": F.root, "dial": A.root, "needle": N.root, "band": band}
    N.root.rotation_euler = (0, gauge_rad(value), 0)
    val(band, "value", value / 100)
    return G


def gauge_key(G, pts, mode="BEZIER"):
    """pts in percent: needle and band."""
    obj_keys(G["needle"], "rotation_euler", [(f, gauge_rad(v)) for f, v in pts], 1, mode)
    val_keys(G["band"], "value", [(f, v / 100) for f, v in pts], mode)


def gauge_drop(G, f0, f1, a=100.0, b=50.0):
    """A quick fall from a to b with a small overshoot, settled at f1."""
    d = f1 - f0
    gauge_key(G, [(f0, a), (f0 + d * 0.62, b - (a - b) * 0.07), (f0 + d * 0.82, b + (a - b) * 0.03), (f1, b)])


# ----------------------------------------------------------------------------- the generator and its scope

GZ = 0.235                                          # the shaft's height over the bench


def mat_sine(name, waves=2.5, color=GREEN, strength=1.5):
    """The scope's smooth sine wave: Value nodes "phase" (radians), "power"."""
    mat, nd, em = _emit(name)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(nd.new("ShaderNodeUVMap").outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    A, k = 0.32, 2 * PI * waves
    ph = nd.math("ADD", nd.math("MULTIPLY", u, k), ep._value(nd, "phase", 0.0))
    y = nd.math("ADD", 0.5, nd.math("MULTIPLY", nd.math("SINE", ph), A))
    sl = nd.math("MULTIPLY", nd.math("COSINE", ph), A * k * 0.72)
    d = nd.math("DIVIDE", nd.math("ABSOLUTE", nd.math("SUBTRACT", v, y)), nd.math("SQRT", nd.math("ADD", 1.0, nd.math("MULTIPLY", sl, sl))))
    line = nd.math("SUBTRACT", 2.0, nd.math("DIVIDE", d, 0.0075), clamp=True)
    halo = nd.math("MULTIPLY", nd.math("EXPONENT", nd.math("DIVIDE", d, -0.030)), 0.16)

    def rule(c, n, w):
        f = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("ADD", nd.math("MULTIPLY", c, n), 0.5)), 0.5))
        return nd.math("LESS_THAN", f, w)

    grid = nd.math("MAXIMUM", rule(u, 10.0, 0.018), rule(v, 8.0, 0.022))
    s = nd.math("ADD", nd.math("ADD", 0.010, nd.math("MULTIPLY", grid, 0.050)), nd.math("ADD", line, halo))
    nd.set(em, "Color", e2f.rgba(*color))
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", s, ep._value(nd, "power", 1.0)), strength))
    return mat


def build_scope(name, col, M, loc, yaw=0.0, mat=None):
    """A bench scope with a large screen (its screen material: R["wave"])."""
    A = Piece(name, col, M, loc, yaw)
    w, h, d, fy = 0.50, 0.330, 0.24, -0.12
    A.box("r_light", (w, d, h), (0, 0, 0.025 + h / 2), r=0.012, seg=4)
    A.box("r_case", (w - 0.016, 0.012, h - 0.016), (0, fy - 0.003, 0.025 + h / 2), r=0.006, seg=3)
    for s in (-1, 1):
        A.box("r_black", (0.03, 0.20, 0.028), (s * 0.19, 0, 0.014), r=0.004)
    y = fy - 0.009
    sx, sz, sw, sh = -0.070, 0.198, 0.312, 0.225
    A.box("r_black", (sw + 0.030, 0.012, sh + 0.030), (sx, y - 0.003, sz), r=0.008, seg=3)
    wave = mat or mat_sine(name + "_wave")
    A.screen(wave, (sx, y - 0.0094, sz), sw, sh)
    for i in range(2):
        for j in range(3):
            x, z = 0.145 + i * 0.062, 0.290 - j * 0.062
            A.lathe("r_knob", [(0, 0), (0, 0.021), (0.004, 0.021), (0.006, 0.016), (0.018, 0.0145), (0.020, 0.012), (0.020, 0)], (x, y, z), seg=36)
            A.box("r_white", (0.0018, 0.0006, 0.009), (x, y - 0.0204, z + 0.006))
    for i in range(6):
        A.box("r_light", (0.017, 0.006, 0.010), (0.122 + i % 3 * 0.054, y - 0.002, 0.118 - i // 3 * 0.022), r=0.002)
    A.lathe("r_brass", [(0, 0), (0, 0.012), (0.004, 0.012), (0.004, 0.009), (0.020, 0.009), (0.020, 0)], (0.176, y, 0.058), seg=28)
    A.lathe("r_brass", [(0, 0), (0, 0.012), (0.004, 0.012), (0.004, 0.009), (0.020, 0.009), (0.020, 0)], (0.120, y, 0.058), seg=28)
    A.finish()
    return {"root": A.root, "wave": wave, "jack": (0.176, y - 0.020, 0.058)}


def build_generator(name, col, M, loc, scope_at=(0.70, 0.02), scope_yaw=0.0):
    """A small generator cut open toward the camera: a bladed wheel drives the shaft, the rotor's four copper-wound
    poles turn inside the stator's coils; two wires run to the scope."""
    A = Piece(name, col, M, loc)
    C = Vector((0, 0, GZ))
    X = (1, 0, 0)
    A.box("r_frame", (0.86, 0.34, 0.026), (-0.05, 0, 0.013), r=0.006, seg=3)
    for sx in (-0.42, 0.32):
        for sy in (-1, 1):
            A.P.cyl("bolt", (sx, sy * 0.135, 0.024), (sx, sy * 0.135, 0.036), 0.012, 6)
    ro, ri, hl = 0.180, 0.118, 0.135
    a0, a1 = 122.0, 368.0                         # 0 = up, positive toward -Y: open from just past the top to the lower front
    k = dict(axis=X, seg=96, a0=a0, a1=a1)
    A.lathe("r_blue", [(-hl - 0.055, ro - 0.012), (-hl - 0.055, ro), (hl + 0.055, ro), (hl + 0.055, ro - 0.012)], C, cap_key="r_cut", **k)
    for i in range(9):                                   # cooling ribs
        x = -hl + i * 2 * hl / 8
        A.lathe("r_blue", [(x - 0.004, ro - 0.002), (x - 0.003, ro + 0.016), (x + 0.003, ro + 0.016), (x + 0.004, ro - 0.002)], C, cap_key="r_cut", **k)
    A.lathe("r_lam", [(-hl, ri), (-hl, ro - 0.012), (hl, ro - 0.012), (hl, ri)], C, cap_key="r_lam", **k)
    n = 24
    for i in range(n):                                   # coils in the stator's slots, bent over at both ends
        t = 360.0 * (i + 0.5) / n
        if not (a0 + 4 <= t <= a1 - 4 or t + 360 <= a1 - 4):
            continue
        tr = math.radians(t)
        u = Vector((0, -math.sin(tr), math.cos(tr)))
        q = C + u * (ri + 0.005)
        A.P.beam("r_copper", q + Vector((-hl - 0.012, 0, 0)), q + Vector((hl + 0.012, 0, 0)), 0.014, 0.014)
    for t in (a0, a1):                                   # one coil side shows in each cut face
        tr = math.radians(t)
        q = C + Vector((0, -math.sin(tr), math.cos(tr))) * (ri + 0.018)
        for dy in (0.0, 0.011):
            A.P.beam("r_copper", q + (q - C).normalized() * dy + Vector((-hl - 0.012, 0, 0)), q + (q - C).normalized() * dy + Vector((hl + 0.012, 0, 0)), 0.009, 0.009)
    for s in (-1, 1):
        for rr, dx in ((ri + 0.012, 0.016), (ri + 0.028, 0.019), (ri + 0.020, 0.032)):
            A.lathe("r_copper", [(0.0095 * math.sin(2 * PI * j / 10) + s * (hl + dx), rr + 0.0095 * math.cos(2 * PI * j / 10)) for j in range(10)], C, cap_key="r_copper", **k)
        A.lathe("r_blue", [(s * (hl + 0.055), 0.030), (s * (hl + 0.055), ro + 0.006), (s * (hl + 0.072), ro + 0.006), (s * (hl + 0.072), 0.030)], C, cap_key="r_cut", **k)
        A.lathe("r_alu", [(s * (hl + 0.045), 0.021), (s * (hl + 0.045), 0.050), (s * (hl + 0.086), 0.046), (s * (hl + 0.086), 0.021)], C, axis=X, seg=48)
        # feet
        for sy in (-1, 1):
            A.P.beam("r_blue", (s * 0.12, sy * 0.105, 0.026), (s * 0.12, sy * 0.080, GZ - 0.150), 0.050, 0.030)
    # terminal box and the bearing stand of the wheel
    A.box("r_case", (0.13, 0.09, 0.055), (0.05, 0.085, GZ + ro + 0.012), r=0.006, seg=3)
    wx = -0.375
    A.box("r_blue", (0.030, 0.090, GZ - 0.020), (-0.285, 0.0, 0.026 + (GZ - 0.020) / 2), r=0.004)
    A.lathe("r_alu", [(-0.022, 0.021), (-0.022, 0.048), (0.022, 0.048), (0.022, 0.021)], C + Vector((-0.285, 0, 0)), axis=X, seg=48)
    A.finish()
    R = Piece(name + "_rotor", col, M, tuple(C), parent=A.root)
    R.P.cyl("bright", (-0.42, 0, 0), (0.245, 0, 0), 0.0205, 40)
    R.lathe("r_lam", [(-hl + 0.004, 0), (-hl + 0.004, 0.046), (hl - 0.004, 0.046), (hl - 0.004, 0)], (0, 0, 0), axis=X, seg=48)
    for i in range(4):
        t = i * 90.0
        T = Matrix.Rotation(math.radians(t), 3, "X")
        rot = (math.radians(t), 0, 0)
        L = 2 * hl - 0.012
        R.P.box("r_lam", (L, 0.044, 0.060), T @ Vector((0, 0, 0.066)), rot=rot)
        for j in range(5):                                 # copper windings around the pole
            R.box("r_copper", (L + 0.030, 0.078 - 0.003 * (j % 2), 0.0076), tuple(T @ Vector((0, 0, 0.053 + j * 0.0084))), r=0.0034, rot=rot)
        R.lathe("r_red" if i == 0 else "r_alu", [(-L / 2, 0.096), (-L / 2, 0.112), (L / 2, 0.112), (L / 2, 0.096)], (0, 0, 0), axis=X, seg=12, a0=-t - 27, a1=-t + 27)
    # the wheel: hub, blades, rim
    R.lathe("r_alu", [(-0.030, 0), (-0.022, 0.030), (0.0, 0.040), (0.026, 0.040), (0.026, 0)], (wx, 0, 0), axis=X, seg=48)
    for i in range(18):
        t = 2 * PI * i / 18
        m = Matrix.Rotation(t, 3, "X") @ Matrix.Rotation(math.radians(38), 3, "Z")
        R.P.box("r_alu", (0.040, 0.0035, 0.092), Matrix.Rotation(t, 3, "X") @ Vector((wx + 0.012, 0, 0.082)), rot=m)
    R.lathe("r_alu", [(-0.012, 0.126), (-0.012, 0.133), (0.036, 0.133), (0.036, 0.126)], (wx, 0, 0), axis=X, seg=72)
    R.finish()
    S = build_scope(name + "_scope", col, M, (loc[0] + scope_at[0], loc[1] + scope_at[1], loc[2]), scope_yaw)
    # wires from the terminal box to the scope's jacks
    W = Piece(name + "_wires", col, M, loc)
    m = Matrix.Rotation(math.radians(scope_yaw), 3, "Z")
    for i, key in enumerate(("r_red", "r_black")):
        j = m @ Vector((S["jack"][0] - i * 0.056, S["jack"][1], S["jack"][2])) + Vector((scope_at[0], scope_at[1], 0))
        out = m @ Vector((0, -0.05, 0))
        x0 = 0.03 + i * 0.045
        W.P.lathe(key, [(0, 0), (0, 0.009), (0.022, 0.007), (0.022, 0)], (x0, 0.085, GZ + ro + 0.039), (0, 0, 1), 20)
        ztop = GZ + ro + 0.10
        pts = [(x0, 0.085, GZ + ro + 0.055), (x0, 0.085, ztop), (0.26 + i * 0.03, 0.06, ztop - 0.03), (0.33 + i * 0.03, -0.10, 0.03 + i * 0.002), (0.42, -0.215 - i * 0.022, 0.0065), (j.x - 0.02, j.y - 0.075, 0.0065), tuple(j + out), tuple(j)]
        W.tube(key, [Vector(q) for q in pts], 0.0042, 0.070, 10)
        W.P.lathe(key, [(0, 0), (0, 0.0075), (0.034, 0.0065), (0.034, 0)], j, tuple(out), 20)
    W.finish()
    return {"root": A.root, "rotor": R.root, "wave": S["wave"], "scope": S}


def gen_run(G, f0, f1, turns_per_s=0.8, start=0.0):
    """The rotor turns evenly from f0 to f1 and the sine wave runs with it (two waves per turn: four poles)."""
    a = start + 2 * PI * turns_per_s * (f1 - f0) / 30
    obj_keys(G["rotor"], "rotation_euler", [(f0, start), (f1, a)], 0, "LINEAR")
    val_keys(G["wave"], "phase", [(f0, -2 * start), (f1, -2 * a)])


# ----------------------------------------------------------------------------- the instrument panel

NAMES = ("VOLTAGE", "FREQUENCY", "LOAD", "WIDE-AREA VIEW", "FAULT LOCATOR", "EVENT RECORDER")
PW, IX, IZ = 1.84, 0.56, (1.62, 1.13)


def mat_dialface(name):
    """A dial face lit from inside: Value node "power"."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.5, **{"Base Color": e2f.rgba(0.085, 0.083, 0.076), "Emission Color": e2f.rgba(1.0, 0.86, 0.62)})
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    rr = nd.math("ADD", nd.math("MULTIPLY", sep.outputs["X"], sep.outputs["X"]), nd.math("MULTIPLY", sep.outputs["Z"], sep.outputs["Z"]))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", ep._value(nd, "power", 1.0), nd.math("SUBTRACT", 0.62, nd.math("MULTIPLY", rr, 9.0))))
    return mat


def build_instruments(name, col, M, loc, names=NAMES):
    """A control panel: three lit dials above, three screens below, each with its own light."""
    A = Piece(name, col, M, loc)
    fy = -0.12
    A.box("r_frame", (PW - 0.06, 0.40, 0.08), (0, 0.12, 0.04))
    A.box("r_light", (PW, 0.42, 1.90), (0, 0.095, 1.03), r=0.012, seg=3)
    A.box("r_mid", (PW - 0.08, 0.014, 1.13), (0, fy - 0.002, 1.355), r=0.004)
    y = fy - 0.009
    for sx in (-1, 0, 1):
        for z in (0.83, 1.88):
            A.screw(sx * (PW / 2 - 0.07) + 0.0, y, z, 0.007)
    # the sloped desk under the instruments
    A.P.box("r_light", (PW, 0.36, 0.030), (0, -0.27, 0.735), rot=(math.radians(10), 0, 0))
    A.box("r_case", (PW - 0.10, 0.26, 0.62), (0, -0.16, 0.39), r=0.006)
    for i in range(14):
        x = -0.72 + i * 0.11
        m = Matrix.Rotation(math.radians(10), 3, "X")
        c = Vector((x, -0.27, 0.735)) + m @ Vector((0, -0.02, 0.018))
        if i % 5 == 4:
            A.P.lathe("r_knob", [(0, 0), (0, 0.024), (0.004, 0.024), (0.006, 0.018), (0.022, 0.016), (0.022, 0)], c, m @ Vector((0, 0, 1)), 32)
        else:
            A.P.box("r_case", (0.046, 0.046, 0.012), c, rot=m)
            A.P.box("r_white", (0.032, 0.032, 0.012), c + m @ Vector((0, 0, 0.006)), rot=m)
    out = []
    for i, body in enumerate(names):
        x, z = (i % 3 - 1) * IX, IZ[i // 3]
        led = A.own(f"led{i}", mat_lamp(f"{name}_led{i}", (0.02, 0.10, 0.03), GREEN, 1.5, 1.0))
        if i < 3:
            r = 0.165
            A.lathe("r_black", [(0, r - 0.006), (0, r + 0.022), (0.022, r + 0.018), (0.026, r + 0.006), (0.010, r - 0.004)], (x, y, z), seg=96)
            face = mat_dialface(f"{name}_face{i}")
            D = Piece(f"{name}_dial{i}", col, M, (x, y - 0.002, z), parent=A.root)
            k = D.own("face", face)
            D.lathe(k, [(0, 0), (0, r), (0.002, r), (0.002, 0)], (0, 0, 0), seg=72)
            for j in range(31):
                t = math.radians(-60 + 120 * j / 30)
                big = j % 5 == 0
                L = 0.026 if big else 0.014
                q = r * 0.84 - L / 2
                D.P.box("r_ink", (0.0040 if big else 0.0020, 0.0008, L), (math.sin(t) * q, -0.0026, 0.020 - r * 0.22 + math.cos(t) * q * 1.12), rot=(0, t, 0))
            D.lathe("r_black", [(0, 0), (0, 0.022), (0.010, 0.020), (0.010, 0)], (0, -0.008, -0.055), seg=36)
            D.finish()
            N = Piece(f"{name}_needle{i}", col, M, (0, -0.0070, -0.055), parent=D.root)
            N.P.box("r_red", (0.0052, 0.0016, r * 1.02), (0, 0, r * 0.51))
            N.finish()
            N.root.rotation_euler = (0, math.radians((14, 1, -12)[i]), 0)
            out.append({"mats": [face, M[led]], "needle": N.root, "rest": math.radians((14, 1, -12)[i])})
            pz = z - 0.225
        else:
            sw, sh = 0.44, 0.27
            A.box("r_black", (sw + 0.034, 0.020, sh + 0.034), (x, y - 0.006, z), r=0.008, seg=3)
            A.box("r_win", (sw + 0.004, 0.002, sh + 0.004), (x, y - 0.0165, z))
            c = (CYAN, AMBER, GREEN)[i - 3]
            m1, m2 = mat_glow(f"{name}_scr{i}", c, 1.15), mat_glow(f"{name}_scr{i}b", tuple(v * 0.5 + 0.08 for v in c), 0.30)
            bg = mat_glow(f"{name}_scr{i}bg", tuple(v * 0.9 + 0.02 for v in c), 0.035)
            A.screen(bg, (x, y - 0.0178, z), sw, sh)
            _instr_picture(A, i, (x, y - 0.0184, z), m1, m2)
            out.append({"mats": [m1, m2, bg, M[led]], "needle": None})
            pz = z - 0.187
        A.plate(body, 0.0205, (x, y, pz), w=0.335)
        A.cyl("bright", (x + 0.200, y, pz), (x + 0.200, y - 0.003, pz), 0.0105, 20)
        A.cyl(led, (x + 0.200, y - 0.003, pz), (x + 0.200, y - 0.008, pz), 0.0078, 20)
    # the room's own light over the panel: it stays on
    A.box("r_frame", (PW - 0.02, 0.16, 0.035), (0, -0.17, 2.005), r=0.005)
    A.box("led", (PW - 0.16, 0.05, 0.006), (0, -0.19, 1.985))
    A.finish()
    return {"root": A.root, "items": out}


def _instr_picture(A, i, loc, m1, m2):
    rnd = random.Random(40 + i)
    if i == 3:                                            # a network of stations
        pts = [(-0.18, 0.05), (-0.12, 0.095), (-0.13, -0.02), (-0.06, 0.04), (-0.05, -0.07), (0.01, 0.09), (0.03, 0.0), (0.08, 0.065), (0.09, -0.06), (0.14, 0.01), (0.175, 0.085), (0.18, -0.05), (-0.17, -0.085)]
        ln = [(0, 1), (0, 2), (1, 3), (2, 3), (2, 4), (3, 5), (3, 6), (4, 6), (5, 7), (6, 7), (6, 8), (7, 9), (8, 9), (7, 10), (9, 10), (9, 11), (8, 11), (12, 2), (12, 4)]
        A.strokes([[pts[a], pts[b]] for a, b in ln], 0.0022, loc, m2)
        A.polys([[(px + 0.0085 * math.cos(2 * PI * j / 14), pz + 0.0085 * math.sin(2 * PI * j / 14)) for j in range(14)] for px, pz in pts], (loc[0], loc[1] - 0.0003, loc[2]), m1)
    elif i == 4:                                          # one long line with a kick
        L = [(-0.20 + 0.40 * j / 160, 0.045 * math.sin(j * 0.55) * math.exp(-((j - 95) / 26.0) ** 2) * 1.9 + 0.012 * math.sin(j * 0.55)) for j in range(161)]
        A.strokes([[(-0.20, 0.10), (-0.20, -0.10), (0.20, -0.10)], [(0.0375, -0.10), (0.0375, 0.105)]], 0.0020, loc, m2)
        A.strokes([L], 0.0032, (loc[0], loc[1] - 0.0003, loc[2]), m1)
    else:                                                 # rows of on/off traces
        rows = []
        for r in range(6):
            z, x, hi, pl = 0.092 - r * 0.036, -0.195, False, []
            pl.append((x, z - 0.012))
            while x < 0.195:
                x = min(0.195, x + rnd.uniform(0.02, 0.10))
                pl += [(x, z - 0.012 + (0.020 if hi else 0)), (x + 0.0015, z - 0.012 + (0 if hi else 0.020))]
                hi = not hi
            rows.append(pl[:-1])
        A.strokes(rows, 0.0030, loc, m1)


def instr_key(R, k, pts):
    """Light of instrument k (0-2 the dials, 3-5 the screens), 0..1; a dial's needle drops to its stop as it goes dark."""
    it = R["items"][k]
    for m in it["mats"]:
        val_keys(m, "power", pts)
    if it["needle"] is not None:
        obj_keys(it["needle"], "rotation_euler", [(f, math.radians(-58) + (it["rest"] + math.radians(58)) * v) for f, v in pts], 1)


def instr_out(R, which, f0, step=8, fade=5):
    """The instruments in `which` go dark one after another from f0."""
    for i, k in enumerate(which):
        a = f0 + i * step
        instr_key(R, k, [(a, 1.0), (a + fade, 0.0)])
