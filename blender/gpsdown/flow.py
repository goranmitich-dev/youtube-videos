"""GPS Down (video 17, photoreal remake): set TABLE, "the upload line". A bench-top machine of brass, walnut and enamel on
New Glenn's bright model table (table.py, used unchanged): a CONSTELLATION LIST board feeds a punched tape into the
GROUND SOFTWARE box (gears turn behind its window); the box puts out UPLOAD cards on a belt that carries them into the
reader under a model dish, and the dish flashes. With check=True a CHECK gate stands on the belt.
Shots 28, 33, 58, 156, 158, 176 (beat), 177.

Build one state (one camera per frame 0, 1, ...; STATES / VIEWS at the end of this file):
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/flow.py -- out/gpsdown/r3d/sets/flow/LINE.blend --state LINE
  bash blender/gpsdown/podrender.sh out/gpsdown/r3d/sets/flow/LINE.blend out/gpsdown/r3d/sets/flow/LINE 0,1,2,3,4 50 24
  --demo N   instead of the stills builds a moving test (frames 0..N-1): --state LINE = shot 28, --state CHECKED = shot 158

In a chapter file:
    table.build_table(**flow.ROOM);  col = e2f.collection("flow")
    M = flow.machine(col)                                    # check=True adds the CHECK gate
    flow.run(M, a, b);  flow.strike_row(M, a + 10);  flow.jolt(M, a + 50);  flow.emit(M, 0, a + 60, a + 120, bad=1.0)
    cam = table.camera("cam", *flow.view("full"))            # target, az, dist, height, lens, fstop

GEOMETRY. Root at FLOW_AT (0, -0.12, 0), facing -Y; local sizes in meters: walnut base x -0.59..0.59, y -0.105..0.105, top
z 0.030; list board center x -0.475, w 0.185, up to z 0.26; box x -0.31..-0.06, z 0.030..0.215, window center z 0.150; belt
top z 0.075 from x -0.06 to 0.40; gate center x 0.17, w 0.125, top 0.295, its lamp 0.31; reader x 0.40..0.53, top 0.172; dish
r 0.085 at (0.465, 0, 0.243), top about 0.33. Cards 0.085 x 0.074, standing, leaning back 12 degrees.
Card position t: x_of(t) = -0.12 + 0.5775 t; 0 = inside the box (hidden), 1 = inside the reader (hidden),
GATE_T = 0.502 = in the gate; T_OUT = 0.20 = just clear of the box; fully in the reader from 0.90 on.
world_at(M, t, dz=0) -> world point on the belt (for labels).

machine(col, loc=FLOW_AT, parent=None, name="flow", check=False, reference=True, letter=None, cards=3, retired=2) -> M, a dict:
    root, box (the empty that shakes), dish (root), gate (dict or None), cards [dict(root, mat, good, bad)], mats {name: material}
    retired = which of the five rows (0..4) gets struck; letter = "A" / "B": a brass medallion on the box;
    reference = yesterday's card in the gate's upper bay. Cards start hidden in the box.
twin(col, name="twin") -> dict(A=M, B=M)     two identical machines, A behind on a walnut riser, B in front; key both alike.

FUNCTIONS. set_* sets a state and keys it when frame= is given. The others key a whole action.
  set_strike(M, v, frame=None)           red bar across the retired row 0..1 (its lamp goes out and its print fades with it)
  strike_row(M, a, dur=10)
  run(M, a, b, rate=0.25)                gears and tape run steadily from a to b (rate = turns of the big gear a second)
  set_mark(M, v, frame=None)             a red mark on the tape between list and box: 0 = hidden behind the list, 1 = in the box
  jolt(M, frame, strength=1.0)           the box jumps (about 14 frames), the gears stop, kick back and slip, the box lamp goes
                                         amber. Call run() first: jolt uses its rate. May be called several times.
  set_box_lamp(M, "green"|"amber"|"off", frame=None)
  set_card(M, i, t, frame=None)
  feed(M, i, [(frame, t), ...], belt=True)   card i rides at constant speed between the points and the belt moves with it
                                         (when two cards ride at once, give belt=False for the second)
  emit(M, i, a, b, t1=1.0, bad=0.0, flash=True)     card i leaves the box at a and is at t1 at b; at t1 = 1 the dish flashes. A
                                         card may be emitted again later: it jumps back into the box unseen.
  set_bad(M, i, v, frame=None) / turn_bad(M, i, a, dur=10)   0 = cream, 1 = amber (its middle row reads other numbers then)
  set_flag(M, i, v, frame=None)          the middle row lit red (i = "ref": on yesterday's card)
  flash(M, frame, dur=18); set_flash(M, v, frame=None); set_beam(M, v, frame=None)      the dish; the short beam leaving it
  set_gate(M, closed, frame=None)        1 = barrier down and signal arm level, 0 = barrier up and arm raised
  set_gate_lamp(M, "green"|"amber"|"off", frame=None);  set_scan(M, v, frame=None)   light bar 0..1 across both cards, else out
  check_hold(M, i, a, ride=36, look=24)  amber card i rides from the box into the gate (belt stops), is compared with
                                         yesterday's, the row flags, lamp amber, barrier stays down. -> dict(arrive, verdict)
  check_pass(M, i, a, ride=36, look=16, leave=36)    a good one: lamp green, barrier up, on to the dish, flash, barrier
                                         down again. -> dict(arrive, verdict, sent, end)
  send_back(M, i, a, dur=30)             the held card goes back into the box, so that the next can come
Value nodes (M["mats"]): "bad", "flag" (cards), "flash" (dish, feed), "glow" (beam, scan), "belt", "tape", "mark",
"green", "amber" (box_lamp, gate_lamp), "lit" (row_lamp), "out" (row_ink). Linear motion is set by the functions.

view(name): full, wide, list, box, out, belt, dish, gate, gate_wide, twin, twin_b, twin_box.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in ("solarstorm", "newglenn", "lib"):
    _p = os.path.abspath(os.path.join(HERE, "..", _d))
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402
import track_parts as tp  # noqa: E402
from track_parts import bm_box, brass, bx, midnight, multi, plate, plate_brass, pm, set_val, value, walnut  # noqa: E402

rad = math.radians
P = tm.P

FLOW_AT = (0.0, -0.12, 0.0)
ROOM = dict(lamp=False, key=14.0, key_from=(-1.7, -2.0, 1.9), key_aim=(0.0, 0.0, 0.1), rim=1.4, rim_aim=(0, 0, 0.1), front=False, back=("jars", "cup", "books", "rolls"))
BASE_H, BASE_L, BASE_Y = 0.030, 1.18, 0.105
LIST_X, BOX_X0, BOX_X1, GATE_X, READ_X0, READ_X1 = -0.475, -0.31, -0.06, 0.17, 0.40, 0.53
BOX_CX = (BOX_X0 + BOX_X1) / 2
BELT_Z = 0.075
CARD_W, CARD_H, LEAN = 0.085, 0.074, 12.0
CX0, CDX = -0.12, 0.5775
GATE_T, T_OUT = (GATE_X - CX0) / CDX, 0.20
ROWS_GOOD = ("07  0.218", "12  1.064", "19  0.973")
ROW_BAD = "12  7.391"
AMBER, GREEN, RED = (1.0, 0.24, 0.001), (0.012, 0.80, 0.075), (0.55, 0.012, 0.010)


def x_of(t):
    return CX0 + CDX * t


def world_at(M, t, dz=0.0):
    bpy.context.view_layer.update()
    return M["root"].matrix_world @ Vector((x_of(t), 0, BELT_Z + dz))


# ----------------------------------------------------------------------------- keys


def _curves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            if bag:
                out += list(bag.fcurves)
    return out


def _interp(idb, path, frame, kind):
    """Interpolation of the segment that starts at `frame` (None = at the last key)."""
    for fc in _curves(idb):
        if path in fc.data_path and len(fc.keyframe_points):
            ks = fc.keyframe_points
            for k in ([max(ks, key=lambda q: q.co[0])] if frame is None else [q for q in ks if abs(q.co[0] - frame) < 0.5]):
                k.interpolation = kind
            fc.update()


def _key(o, path, frame, kind=None, index=-1):
    if frame is not None:
        o.keyframe_insert(path, frame=frame, index=index)
        if kind:
            _interp(o, path, frame, kind)


def _val(mat, name, v, frame=None, kind=None):
    set_val(mat, name, v, frame)
    if frame is not None and kind:
        _interp(mat.node_tree, f'nodes["{name}"]', frame, kind)


def _prop(o, name, v, frame=None, kind=None):
    o[name] = float(v)
    o.update_tag()
    if frame is not None:
        _key(o, f'["{name}"]', frame, kind)


# ----------------------------------------------------------------------------- materials


def hammertone():
    """Gray-blue hammered machine enamel."""
    def make():
        mat, nd, b = e2f.material("flow_hammer", Roughness=0.34, **{"Coat Weight": 0.5, "Coat Roughness": 0.12})
        co = e2f.object_coords(nd)
        v = nd.new("ShaderNodeTexVoronoi", feature="SMOOTH_F1", inputs={"Scale": 230.0, "Smoothness": 0.8})
        nd.l.new(co, v.inputs["Vector"])
        d = v.outputs["Distance"]
        cloud = nd.noise(14.0, 4.0, 0.6, co)
        c = nd.mix(nd.math("MULTIPLY", d, 0.9, True), e2f.rgba(0.060, 0.105, 0.128), e2f.rgba(0.030, 0.056, 0.071))
        nd.set(b, "Base Color", nd.mix(nd.math("MULTIPLY", cloud, 0.35), c, e2f.rgba(0.030, 0.055, 0.070)))
        nd.set(b, "Normal", nd.bump(d, strength=0.22, distance=0.0007))
        return mat
    return tp.cached("flow_hammer", make)


def ivory_enamel():
    return tp.cached("flow_ivory", lambda: tm.mat_enamel("flow_ivory", (0.60, 0.56, 0.46), rough=0.30, coat=0.4))


def dark_panel():
    return tp.cached("flow_dark", lambda: tm.mat_enamel("flow_dark", (0.018, 0.026, 0.032), rough=0.42, coat=0.2))


def black():
    return pm("flow_black", (0.006, 0.006, 0.007), 0.7)


def steel():
    return tp.cached("flow_steel", lambda: e2f.mat_metal("flow_steel", (0.55, 0.56, 0.58), rough=0.26, aniso=0.0))


def window_glass():
    """A thin pane: see-through with a faint reflection (no refraction, cheap)."""
    def make():
        mat, nd, out = tp.bare("flow_pane")
        fr = nd.new("ShaderNodeFresnel", inputs={"IOR": 1.30})
        gl = nd.new("ShaderNodeBsdfGlossy", inputs={"Roughness": 0.02})
        mix = nd.new("ShaderNodeMixShader")
        nd.set(mix, 0, fr.outputs[0])
        nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
        nd.l.new(gl.outputs[0], mix.inputs[2])
        nd.l.new(mix.outputs[0], out.inputs["Surface"])
        return mat
    return tp.cached("flow_pane", make)


def mat_card(name):
    """Card stock: Values "bad" (cream to amber) and "flag" (the middle row lit red)."""
    mat, nd, b = e2f.material(name, Roughness=0.78)
    co = e2f.object_coords(nd)
    bad, flag = value(nd, "bad", 0.0), value(nd, "flag", 0.0)
    cloud = nd.noise(30.0, 4.0, 0.6, co)
    c = nd.mix(bad, e2f.rgba(0.66, 0.60, 0.47), e2f.rgba(0.84, 0.275, 0.006))
    c = nd.mix(nd.math("MULTIPLY", cloud, 0.20), c, nd.mix(bad, e2f.rgba(0.46, 0.40, 0.29), e2f.rgba(0.60, 0.170, 0.004)))
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    row = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", sep.outputs["Z"], ROW_Z[1] - CARD_H / 2)), 0.0077)
    edge = nd.math("LESS_THAN", nd.math("ABSOLUTE", sep.outputs["X"]), CARD_W / 2 - 0.004)
    k = nd.math("MULTIPLY", nd.math("MULTIPLY", row, edge), flag)
    nd.set(b, "Base Color", nd.mix(k, c, e2f.rgba(0.62, 0.012, 0.007)))
    nd.set(b, "Emission Color", nd.mix(k, e2f.rgba(1.0, 0.20, 0.002), e2f.rgba(1.0, 0.02, 0.008)))
    nd.set(b, "Emission Strength", nd.math("ADD", nd.math("MULTIPLY", bad, 0.06), nd.math("MULTIPLY", k, 0.10)))
    nd.set(b, "Normal", nd.bump(nd.noise(900.0, 3.0, 0.6, co), strength=0.05, distance=0.0003))
    return mat


def mat_jewel(name):
    """A faceted signal lamp: Values "green" and "amber" (0 = off)."""
    mat, nd, b = e2f.material(name, Roughness=0.12, **{"Coat Weight": 1.0, "Coat Roughness": 0.03})
    g, a = value(nd, "green", 0.0), value(nd, "amber", 0.0)
    s = nd.math("ADD", g, a)
    f = nd.math("DIVIDE", a, nd.math("MAXIMUM", s, 0.001))
    col = nd.mix(f, e2f.rgba(*GREEN), e2f.rgba(*AMBER))
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.4})
    core = nd.math("ADD", 0.45, nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 0.9))
    nd.set(b, "Base Color", nd.mix(nd.math("MINIMUM", s, 1.0), e2f.rgba(0.045, 0.045, 0.042), nd.mix(f, e2f.rgba(0.01, 0.22, 0.04), e2f.rgba(0.35, 0.09, 0.004))))
    nd.set(b, "Emission Color", col)
    nd.set(b, "Emission Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", s, core), 0.80))
    return mat


def mat_belt(name):
    """Ribbed dark rubber; Value "belt" = how far it has moved, in meters."""
    mat, nd, b = e2f.material(name, Roughness=0.62)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    fr = nd.math("FRACT", nd.math("ADD", nd.math("DIVIDE", nd.math("SUBTRACT", sep.outputs["X"], value(nd, "belt", 0.0)), 0.0125), 100.0))
    rib = nd.ramp(nd.math("ABSOLUTE", nd.math("SUBTRACT", fr, 0.5)), [(0.10, e2f.gray(1)), (0.20, e2f.gray(0))])
    nd.set(b, "Base Color", nd.mix(rib, e2f.rgba(0.016, 0.017, 0.018), e2f.rgba(0.085, 0.085, 0.082)))
    nd.set(b, "Normal", nd.bump(rib, strength=0.5, distance=0.001))
    return mat


def mat_tape(name):
    """Punched paper tape; Values "tape" = travel in meters, "mark" = where the red mark is (meters, object X)."""
    mat, nd, b = e2f.material(name, Roughness=0.8)
    M = nd.math
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    pitch = 0.0052
    u = M("ADD", M("DIVIDE", M("SUBTRACT", sep.outputs["X"], value(nd, "tape", 0.0)), pitch), 1000.0)
    w = M("ADD", M("DIVIDE", sep.outputs["Z"], pitch), 100.0)
    fu, fw = M("SUBTRACT", M("FRACT", u), 0.5), M("SUBTRACT", M("FRACT", w), 0.5)
    r = M("SQRT", M("ADD", M("MULTIPLY", fu, fu), M("MULTIPLY", fw, fw)))
    cell = nd.new("ShaderNodeCombineXYZ")
    nd.set(cell, 0, M("FLOOR", u))
    nd.set(cell, 1, M("FLOOR", w))
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    nd.l.new(cell.outputs[0], wn.inputs["Vector"])
    hole = M("MULTIPLY", M("LESS_THAN", r, 0.31), M("GREATER_THAN", wn.outputs["Value"], 0.42))
    red = M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", sep.outputs["X"], value(nd, "mark", -1.0))), 0.0075)
    c = nd.mix(red, e2f.rgba(0.66, 0.58, 0.40), e2f.rgba(0.62, 0.020, 0.014))
    nd.set(b, "Base Color", nd.mix(hole, c, e2f.rgba(0.010, 0.009, 0.008)))
    return mat


def mat_dish(name):
    """White dish enamel that lights up from its middle: Value "flash"."""
    mat, nd, b = e2f.material(name, Roughness=0.32, **{"Base Color": e2f.rgba(0.62, 0.61, 0.58), "Coat Weight": 0.3, "Coat Roughness": 0.1})
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep.outputs["Y"], 2.0), nd.math("POWER", sep.outputs["Z"], 2.0)))
    glow = nd.ramp(nd.math("DIVIDE", r, DISH_R), [(0.0, e2f.gray(1.0)), (0.45, e2f.gray(0.42)), (1.0, e2f.gray(0.10))])
    nd.set(b, "Emission Color", e2f.rgba(0.50, 0.78, 1.0))
    nd.set(b, "Emission Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", glow, value(nd, "flash", 0.0)), 3.2))
    return mat


def mat_beam(name, length):
    """A soft beam along object X that fades out toward its end: Value "glow"."""
    mat, nd, out = tp.bare(name)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    fade = nd.ramp(nd.math("DIVIDE", sep.outputs["X"], length), [(0.0, e2f.gray(1.0)), (0.5, e2f.gray(0.45)), (1.0, e2f.gray(0.0))])
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    core = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 1.6)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(0.50, 0.78, 1.0)})
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", fade, core), value(nd, "glow", 0.0)), 1.6))
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], add.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], out.inputs["Surface"])
    return mat


def mat_row(name, on, off, node, v, strength=0.0):
    """A color that goes from `on` to `off`: Value `node` 1 = on for lamps ("lit"), 1 = off for print ("out")."""
    mat, nd, b = e2f.material(name, Roughness=0.35)
    k = value(nd, node, v)
    f = k if node == "lit" else nd.math("SUBTRACT", 1.0, k)
    nd.set(b, "Base Color", nd.mix(f, e2f.rgba(*off), e2f.rgba(*on)))
    if strength:
        nd.set(b, "Emission Color", e2f.rgba(*on))
        nd.set(b, "Emission Strength", nd.math("MULTIPLY", f, strength))
    return mat


def mat_stripes(name):
    mat, nd, b = e2f.material(name, Roughness=0.4)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    s = nd.math("ADD", nd.math("ADD", nd.math("ADD", sep.outputs["X"], sep.outputs["Y"]), sep.outputs["Z"]), 1.0)
    f = nd.math("GREATER_THAN", nd.math("FRACT", nd.math("DIVIDE", s, 0.026)), 0.5)
    nd.set(b, "Base Color", nd.mix(f, e2f.rgba(0.58, 0.018, 0.012), e2f.rgba(0.62, 0.60, 0.55)))
    return mat


# ----------------------------------------------------------------------------- pieces


def _framed(name, w, h, win_w, win_h, corner, y0, y1, col, mat, parent, dz=0.0, bevel=0.0012):
    """A slab w x h (centered, in XZ, from y0 back to y1) with a rounded rectangular window whose middle is dz above."""
    n, win = 8, []
    a, b = win_w / 2 - corner, win_h / 2 - corner
    for sx, sz, s0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            t = rad(s0 + 90 * i / n)
            win.append((sx * a + corner * math.cos(t), sz * b + corner * math.sin(t)))
    out = []
    for i, (x, z) in enumerate(win):       # the same number of points on the outer rectangle; its corners are at i % 9 == 4
        k = i % (n + 1)
        sx, sz = ((1, 1), (-1, 1), (-1, -1), (1, -1))[i // (n + 1)]
        X, Z = sx * w / 2, sz * h / 2
        side_first = (i // (n + 1)) % 2 == 0
        if k == n // 2:
            out.append((X, Z))
        elif (k < n // 2) == side_first:   # on the vertical edge
            out.append((X, z + dz))
        else:
            out.append((x, Z))
    bm = bmesh.new()
    V = [[bm.verts.new((x, y, z + (dz if q else 0))) for x, z in ring] for y in (y0, y1) for q, ring in ((0, out), (1, win))]
    m = len(win)
    for i in range(m):
        j = (i + 1) % m
        for ring in ((V[0], V[1]), (V[1], V[3]), (V[3], V[2]), (V[2], V[0])):
            bm.faces.new((ring[0][i], ring[0][j], ring[1][j], ring[1][i]))
    return P(e2f._finish(name, bm, col, 40, bevel, [mat]), parent)


def _gear(name, teeth, r, thick, col, mat, parent, loc, spokes=5):
    """A spoked gear in the XZ plane (axis Y), a tooth pointing at angle 0 (+X). Turn it with rotation_euler.y = -angle."""
    m = 2 * r / teeth
    outline = []
    for i in range(teeth):
        for q, k in ((-0.32, r - 1.15 * m), (-0.24, r - 0.1 * m), (-0.12, r + 0.85 * m), (0.12, r + 0.85 * m), (0.24, r - 0.1 * m), (0.32, r - 1.15 * m)):
            a = 2 * math.pi * (i + q) / teeth
            outline.append((k * math.cos(a), k * math.sin(a), a))
    ri, hub = r - 2.3 * m, max(0.0045, r * 0.20)
    bm = bmesh.new()
    y0, y1 = -thick / 2, thick / 2
    R = [[bm.verts.new((x, y, z)) for x, z, _ in outline] for y in (y0, y1)] + [[bm.verts.new((ri * math.cos(a), y, ri * math.sin(a))) for _, _, a in outline] for y in (y0, y1)]
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        for a, b in ((R[0], R[1]), (R[2], R[0]), (R[1], R[3]), (R[3], R[2])):
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for k in range(spokes):
        bm_box(bm, 0, ri + 0.4 * m, y0 * 0.75, y1 * 0.75, -r * 0.055, r * 0.055, Matrix.Rotation(2 * math.pi * k / spokes, 3, "Y"))
    for hr, hy in ((hub, 0.75), (hub * 0.62, 1.35)):
        seg = 20
        c = [[bm.verts.new((hr * math.cos(2 * math.pi * i / seg), y * hy, hr * math.sin(2 * math.pi * i / seg))) for i in range(seg)] for y in (y0 * 1.4, y1)]
        bm.faces.new(c[0])
        bm.faces.new(c[1])
        for i in range(seg):
            bm.faces.new((c[0][i], c[0][(i + 1) % seg], c[1][(i + 1) % seg], c[1][i]))
    o = P(e2f._finish(name, bm, col, 32, 0.0003, [mat]), parent)
    o.location = loc
    return o


def _screws(name, pts, y, col, parent, r=0.0032):
    """Round-headed brass screws facing -Y, with their slots."""
    for i, (x, z) in enumerate(pts):
        s = tm.ball(f"{name}{i}", r, (x, y, z), col, brass(), 16, parent, 0.5)
        s.rotation_euler = (0, 0, rad(90))
        bx(f"{name}_s{i}", (r * 1.7, 0.0006, r * 0.28), (x, y - r * 0.48, z), col, black(), parent, 0, (0, 35 + 50 * i, 0))


def _lamp(name, r, loc, col, mat, parent):
    tm.vlathe(name + "_ring", [(0, 0), (0, r * 1.45), (r * 0.28, r * 1.45), (r * 0.50, r * 1.12), (r * 0.50, 0)], 40, col, [brass()], loc=loc, parent=parent)
    n = 10
    prof = [(r * 0.45, 0.0), (r * 0.45, r)] + [(r * 0.75 + r * math.sin(math.pi / 2 * i / n), r * math.cos(math.pi / 2 * i / n)) for i in range(n)] + [(r * 1.75, 0.0)]
    tm.vlathe(name + "_jewel", prof, 40, col, [mat], loc=loc, parent=parent)


ROW_Z = (0.0480, 0.0328, 0.0176)      # the three rows of numbers, above the card's lower edge
DISH_R, DISH_F = 0.085, 0.050
_shared = {}


def _card(col, parent, name, carrier=True):
    """A standing card; its origin is on the belt under its middle."""
    r = tm.root_at(name, (0, 0, 0), 0.0, col, parent)
    lean = tm.root_at(name + "_lean", (0, -0.004, 0.0045 if carrier else 0.001), 0.0, col, r)
    lean.rotation_euler = (-rad(LEAN), 0, 0)
    mat = mat_card(name + "_m")
    bx(name + "_stock", (CARD_W, 0.0016, CARD_H), (0, 0, CARD_H / 2), col, mat, lean, 0.0004)
    ink = tm.mats()["ink"]

    def txt(n, s, size, x, z, align="CENTER"):
        return tm.label(f"{name}_{n}", s, size, (x, -0.0009, z), col, ink, lean, extrude=0.00008, align=align)
    txt("head", "UPLOAD", 0.0115, 0, CARD_H - 0.0095)
    bx(name + "_rule", (CARD_W - 0.010, 0.0001, 0.0007), (0, -0.00085, CARD_H - 0.0172), col, ink, lean, 0)
    rows = [txt(f"r{k}", s, 0.0142, 0, ROW_Z[k]) for k, s in enumerate(ROWS_GOOD)]
    bad = txt("rb", ROW_BAD, 0.0142, 0, ROW_Z[1])
    if carrier:
        bx(name + "_foot", (0.050, 0.019, 0.0050), (0, -0.0015, 0.0026), col, brass(), r, 0.0009)
        for s in (-1, 1):
            bx(f"{name}_clip{s}", (0.007, 0.0034, 0.0095), (s * 0.018, -0.0005, 0.0045), col, brass(), lean, 0.0006)
    C = {"root": r, "mat": mat, "good": rows[1], "bad": bad}
    _swap(C, 0.0)
    return C


def _swap(C, v, frame=None):
    for o, on in ((C["good"], v < 0.5), (C["bad"], v >= 0.5)):
        o.scale = (1, 1, 1) if on else (0.0001, 0.0001, 0.0001)
        _key(o, "scale", frame, "CONSTANT")


def _base(col, r, name):
    wal = walnut()
    bx(name + "_foot", (BASE_L - 0.03, 2 * BASE_Y - 0.03, 0.007), (0, 0, 0.0035), col, pm("shadow_gap", (0.01, 0.01, 0.01), 0.7), r, 0)
    bx(name + "_base", (BASE_L, 2 * BASE_Y, BASE_H - 0.006), (0, 0, 0.006 + (BASE_H - 0.006) / 2), col, wal, r, 0.0030)
    bx(name + "_inlay", (BASE_L - 0.03, 0.0012, 0.0022), (0, -BASE_Y - 0.0001, 0.0185), col, brass(), r, 0.0002)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tm.cyl(f"{name}_stud{sx}{sy}", 0.0052, BASE_H - 0.0005, BASE_H + 0.0022, col, brass(), loc=(sx * (BASE_L / 2 - 0.013), sy * (BASE_Y - 0.013), 0), parent=r, seg=28, r1=0.0040)


def _list(M, retired):
    col, name = M["col"], M["name"] + "_list"
    w, h = 0.185, 0.226
    r = tm.root_at(name, (LIST_X, -0.045, BASE_H + 0.004), 0.0, col, M["root"])
    r.rotation_euler = (-rad(9), 0, 0)
    bx(name + "_board", (w, 0.014, h), (0, 0.007, h / 2), col, walnut(), r, 0.0025)
    bx(name + "_field", (w - 0.016, 0.0016, h - 0.016), (0, -0.0004, h / 2), col, dark_panel(), r, 0.0005)
    plate(col, "CONSTELLATION\nLIST", w - 0.022, 0.046, r, name + "_title", (0, -0.0016, h - 0.058), 0.0, 0.0182)
    ivory, dim = tp.cached("flow_print", lambda: e2f.mat_plain("flow_print", (0.62, 0.58, 0.48), 0.6)), mat_row(name + "_ink", (0.62, 0.58, 0.48), (0.13, 0.12, 0.11), "out", 0.0)
    lit, own = tp.cached("flow_rowlit", lambda: mat_row("flow_rowlit", (0.012, 0.42, 0.050), (0.03, 0.04, 0.03), "lit", 1.0, 0.45)), mat_row(name + "_lamp", (0.012, 0.42, 0.050), (0.030, 0.036, 0.030), "lit", 1.0, 0.45)
    pitch, z0 = 0.0296, h - 0.0785
    for k in range(5):
        z = z0 - pitch * k
        ink, lamp = (dim, own) if k == retired else (ivory, lit)
        bx(f"{name}_row{k}", (w - 0.026, 0.0022, 0.0248), (0, -0.0020, z), col, midnight(), r, 0.0006)
        tm.label(f"{name}_n{k}", f"{k + 1:02d}", 0.0195, (-0.061, -0.0033, z), col, ink, r, extrude=0.00015)

        def sat(bm, z=z):          # a small satellite: a body and two ribbed wings
            bm_box(bm, -0.0045, 0.0045, -0.0037, -0.0030, z - 0.0072, z + 0.0072)
            bm_box(bm, -0.0275, 0.0275, -0.0035, -0.0030, z - 0.0006, z + 0.0006)
            for s in (-1, 1):
                for q in range(3):
                    x = s * (0.0110 + 0.0066 * q)
                    bm_box(bm, x - 0.0028, x + 0.0028, -0.0036, -0.0030, z - 0.0042, z + 0.0042)
        multi(f"{name}_sat{k}", sat, col, ink, r)
        bx(f"{name}_lamp{k}", (0.026, 0.0030, 0.0125), (0.0610, -0.0032, z), col, lamp, r, 0.0012)
    z = z0 - pitch * retired
    s = tm.root_at(name + "_strike", (-0.077, -0.0062, z), 0.0, col, r)
    red = e2f.mat_plain(name + "_red", RED, 0.28, **{"Coat Weight": 0.6})
    bx(name + "_bar", (1.0, 0.0024, 0.0052), (0.5, 0, 0), col, red, s, 0.0)
    for sx in (-1, 1):
        bx(f"{name}_bracket{sx}", (0.012, 0.030, 0.012), (LIST_X + sx * 0.070, -0.034, BASE_H + 0.0055), col, brass(), M["root"], 0.0015)
    M.update(strike=s)
    M["mats"].update(row_ink=dim, row_lamp=own)


def _tape(M):
    col, name, r = M["col"], M["name"] + "_tape", M["root"]
    x0, x1, z, y = -0.400, -0.300, 0.152, 0.012
    mat = mat_tape(name + "_m")
    bx(name, (x1 - x0, 0.0008, 0.026), ((x0 + x1) / 2, y, z), col, mat, r, 0)
    M["mats"]["tape"] = mat
    for k, x in enumerate((-0.366, -0.327)):       # two guide posts with rollers, in front of and behind the tape
        yy = y + (-0.0052 if k else 0.0052)
        tm.cyl(f"{name}_post{k}", 0.0028, BASE_H, z + 0.022, col, brass(), loc=(x, yy, 0), parent=r, seg=18)
        tm.cyl(f"{name}_pf{k}", 0.0085, BASE_H, BASE_H + 0.004, col, brass(), loc=(x, yy, 0), parent=r, seg=30, r1=0.0055)
        tm.vlathe(f"{name}_rol{k}", [(z - 0.0165, 0), (z - 0.0165, 0.0065), (z - 0.0140, 0.0065), (z - 0.0132, 0.0044), (z + 0.0132, 0.0044), (z + 0.0140, 0.0065), (z + 0.0165, 0.0065), (z + 0.0165, 0)], 28, col, [brass()], loc=(x, yy, 0), parent=r)
    b = M["box"]
    bx(name + "_slot", (0.0014, 0.010, 0.032), (BOX_X0 - BOX_CX - 0.0002, y, z - BASE_H), col, black(), b, 0)
    for s in (-1, 1):
        bx(f"{name}_lip{s}", (0.0050, 0.018, 0.0035), (BOX_X0 - BOX_CX - 0.0018, y, z - BASE_H + s * 0.0178), col, brass(), b, 0.0006)


GEARS = (18, 10, 13)


def _box(M, letter):
    col, name, b = M["col"], M["name"] + "_box", M["box"]
    w, h, yf, yb, ys = BOX_X1 - BOX_X0, 0.185, -0.078, 0.070, -0.040
    ham = hammertone()
    zc = 0.118                       # the window's middle above the box's floor
    bx(name + "_rear", (w, yb - ys, h - 0.004), (0, (yb + ys) / 2, 0.004 + (h - 0.004) / 2), col, ham, b, 0.0050)
    o = _framed(name + "_front", w, h - 0.004, 0.196, 0.098, 0.014, yf, ys - 0.0012, col, ham, b, zc - (0.004 + (h - 0.004) / 2), 0.0020)
    o.location = (0, 0, 0.004 + (h - 0.004) / 2)
    bx(name + "_skirt", (w + 0.008, yb - yf + 0.008, 0.005), (0, (yb + yf) / 2, 0.0025), col, brass(), b, 0.0012)
    f = _framed(name + "_bezel", 0.212, 0.114, 0.194, 0.096, 0.013, yf - 0.0036, yf + 0.004, col, brass(), b, 0.0, 0.0009)
    f.location = (0, 0, zc)
    _screws(name + "_bz", [(sx * 0.1008, zc + sz * 0.0518) for sx in (-1, 1) for sz in (-1, 1)], yf - 0.0036, col, b, 0.0024)
    pane = bx(name + "_pane", (0.198, 0.0006, 0.100), (0, yf + 0.0030, zc), col, window_glass(), b, 0)
    pane.visible_shadow = False
    back, _ = e2f.mat_emission(name + "_back_m", (0.55, 0.62, 0.70), 0.022)
    bx(name + "_back", (0.200, 0.0008, 0.102), (0, ys - 0.0016, zc), col, back, b, 0)
    strip, _ = e2f.mat_emission(name + "_strip_m", (1.0, 0.72, 0.42), 16.0)
    for s in (1,):                   # a hidden light strip above the gears
        bx(f"{name}_strip{s}", (0.176, 0.004, 0.0008), (0, yf + 0.009, zc + s * 0.0478), col, strip, b, 0)
    # the train: big brass, steel pinion, copper; a dim steel wheel behind on the pinion's shaft
    m = 0.00455
    r1, r2, r3 = (m * n / 2 for n in GEARS)
    t12, t23 = rad(24), rad(-52)
    c1 = Vector((-0.044, 0, zc - 0.002))
    c2 = c1 + (r1 + r2) * Vector((math.cos(t12), 0, math.sin(t12)))
    c3 = c2 + (r2 + r3) * Vector((math.cos(t23), 0, math.sin(t23)))
    y1, y2 = -0.063, -0.052
    copper = tm.mats()["copper"]
    n1, n2, n3 = GEARS
    a2 = t12 + math.pi + math.pi / n2 + t12 * n1 / n2                       # the pinion's angle when the big gear is at 0
    k3 = t23 + math.pi + math.pi / n3 + t23 * n2 / n3
    specs = [("g1", n1, r1, c1, y1, brass(), 1.0, 0.0, 0.0), ("g2", n2, r2, c2, y1, steel(), -n1 / n2, a2, 1.0),
             ("g3", n3, r3, c3, y1, copper, n1 / n3, k3 - a2 * n2 / n3, 5 / 13), ("g4", 18, 0.036, c2, y2, tm.mats()["dark_steel"], -n1 / n2, 0.1, 1.0)]
    for tag, n, rr, c, y, mat, ratio, a0, skip in specs:
        g = _gear(f"{name}_{tag}", n, rr, 0.0070, col, mat, b, (c.x, y, c.z), 5 if n > 11 else 4)
        d = g.driver_add("rotation_euler", 1).driver
        for v, prop in (("s", "spin"), ("k", "slip"), ("j", "skip")):
            q = d.variables.new()
            q.name = v
            q.targets[0].id = b
            q.targets[0].data_path = f'["{prop}"]'
        d.expression = f"-({a0:.6f}+{ratio * 2 * math.pi:.6f}*(s+k)+{skip * 2 * math.pi:.6f}*j)"
    for c in (c1, c2, c3):
        tm.rod(f"{name}_ax{c.x:.3f}", (c.x, y1 - 0.006, c.z), (c.x, ys, c.z), 0.0022, col, steel(), b, 14)
    plate(col, "GROUND SOFTWARE", w - 0.022, 0.036, b, name + "_plate", (0, yf - 0.0011, 0.014), 0.0, 0.0205)
    _screws(name + "_ps", [(s * (w / 2 - 0.0165), 0.032) for s in (-1, 1)], yf - 0.0026, col, b, 0.0017)
    # the way out: a dark slot with a brass lip
    xo, y0, y9, z0, z9 = w / 2, -0.024, 0.030, BELT_Z - BASE_H - 0.004, BELT_Z - BASE_H + 0.082
    _mouth(name + "_mouth", xo, 1, y0, y9, z0, z9, col, b)
    jew = mat_jewel(name + "_jewel")
    _lamp(name + "_lamp", 0.0125, (w / 2 - 0.040, 0.0, h), col, jew, b)
    M["mats"]["box_lamp"] = jew
    for i in range(6):               # cooling slots on the lid
        bx(f"{name}_vent{i}", (0.052, 0.0034, 0.0006), (-0.062, -0.030 + 0.011 * i, h + 0.0001), col, black(), b, 0)
    if letter:
        d = tm.root_at(name + "_medal", (0.010, -0.040, h), 0.0, col, b)
        tm.cyl(name + "_mpost", 0.0026, 0, 0.014, col, brass(), parent=d, seg=16)
        tm.cyl(name + "_mfoot", 0.0090, 0, 0.0036, col, brass(), parent=d, seg=30, r1=0.006)
        for q, (rr, y, mt) in enumerate(((0.029, 0.0, brass()), (0.0255, -0.0022, midnight()))):
            o = e2f.lathe(f"{name}_disc{q}", [(0, 0), (0, rr), (0.0045, rr), (0.0045, 0)], 72, col, [mt], bevel=0.0006)
            o.rotation_euler = (0, 0, rad(90))
            o.location = (0, y - 0.0022, 0.040)
            P(o, d)
        tm.label(name + "_letter", letter, 0.046, (0, -0.0048, 0.040), col, plate_brass(), d, extrude=0.0008)


def _mouth(name, x, side, y0, y9, z0, z9, col, parent):
    bx(name, (0.0012, y9 - y0, z9 - z0), (x + side * 0.0002, (y0 + y9) / 2, (z0 + z9) / 2), col, black(), parent, 0)
    t = 0.0045
    for tag, s, c in (("t", (0.0060, y9 - y0 + 2 * t, t), (x + side * 0.002, (y0 + y9) / 2, z9 + t / 2)), ("a", (0.0060, t, z9 - z0), (x + side * 0.002, y0 - t / 2, (z0 + z9) / 2)), ("b", (0.0060, t, z9 - z0), (x + side * 0.002, y9 + t / 2, (z0 + z9) / 2))):
        bx(f"{name}_{tag}", s, c, col, brass(), parent, 0.0010)


def _belt(M, check):
    col, name, r = M["col"], M["name"] + "_belt", M["root"]
    x0, x1 = BOX_X1 - 0.004, READ_X0 + 0.004
    L, xc = x1 - x0, (x0 + x1) / 2
    mat = mat_belt(name + "_m")
    M["mats"]["belt"] = mat
    bx(name, (L, 0.050, 0.0030), (xc, 0.002, BELT_Z - 0.0015), col, mat, r, 0)
    bx(name + "_bed", (L, 0.058, 0.026), (xc, 0.002, BELT_Z - 0.0175), col, dark_panel(), r, 0.0010)
    for s in (-1, 1):
        y = 0.002 + s * 0.0315
        bx(f"{name}_side{s}", (L, 0.0050, 0.034), (xc, y, BELT_Z - 0.0165), col, hammertone(), r, 0.0010)
        bx(f"{name}_rail{s}", (L, 0.0066, 0.0032), (xc, y, BELT_Z + 0.0020), col, brass(), r, 0.0008)
    n = 7
    for i in range(n):
        x = x0 + 0.030 + (L - 0.060) * i / (n - 1)
        o = tm.rod(f"{name}_ax{i}", (x, -0.0330, BELT_Z - 0.0100), (x, -0.0350, BELT_Z - 0.0100), 0.0036, col, brass(), r, 20)
        o.name = f"{name}_axle{i}"
    for x in (x0 + 0.045, xc, x1 - 0.045):
        bx(f"{name}_leg{x:.2f}", (0.020, 0.052, BELT_Z - 0.032 - BASE_H), (x, 0.002, (BELT_Z - 0.032 + BASE_H) / 2), col, brass(), r, 0.0010)
    px = 0.027 if check else GATE_X
    plate(col, "UPLOAD", 0.112, 0.035, r, name + "_plate", (px, -0.0375, BASE_H + 0.0045), 0.0, 0.0225)


def _dish(M):
    col, name, r = M["col"], M["name"] + "_dish", M["root"]
    w, xc, top = READ_X1 - READ_X0, (READ_X0 + READ_X1) / 2, 0.172
    iv = ivory_enamel()
    bx(name + "_reader", (w, 0.110, top - BASE_H - 0.005), (xc, 0, (top + BASE_H + 0.005) / 2), col, iv, r, 0.0060)
    bx(name + "_skirt", (w + 0.008, 0.118, 0.005), (xc, 0, BASE_H + 0.0025), col, brass(), r, 0.0012)
    bx(name + "_band", (w + 0.0012, 0.1112, 0.0026), (xc, 0, top - 0.018), col, brass(), r, 0.0004)
    for i in range(5):              # a small grille on its face
        bx(f"{name}_gr{i}", (0.064, 0.0010, 0.0030), (xc, -0.0552, 0.066 + 0.0085 * i), col, black(), r, 0)
    _mouth(name + "_mouth", READ_X0, -1, -0.024, 0.030, BELT_Z - 0.004, BELT_Z + 0.082, col, r)
    tm.vlathe(name + "_pedestal", [(top, 0), (top, 0.030), (top + 0.005, 0.030), (top + 0.009, 0.018), (top + 0.020, 0.0115), (top + 0.036, 0.0100), (top + 0.036, 0)], 56, col, [brass()], loc=(xc, 0, 0), parent=r)
    d = tm.root_at(name, (xc, 0, 0.243), 0.0, col, r)
    d.rotation_euler = Vector((0.30, -0.55, 0.62)).to_track_quat("X", "Z").to_euler()
    mat, feed = mat_dish(name + "_m"), tp.mat_glow(name + "_feed_m", (0.62, 0.84, 1.0), 9.0, v=0.0)
    prof = [(q * q / (4 * DISH_F), q) for q in (DISH_R * i / 22 for i in range(23))]
    back = [(x - 0.0022, q) for x, q in reversed(prof)]
    o = P(e2f.lathe(name + "_bowl", prof + [(prof[-1][0] + 0.0012, DISH_R + 0.0016), (prof[-1][0] - 0.0028, DISH_R + 0.0016)] + back, 112, col, [mat]), d)
    o.location = (0, 0, 0)
    tm.rod(name + "_hub", (-0.020, 0, 0), (0.0, 0, 0), 0.0170, col, brass(), d, 40)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        q = 0.80 * DISH_R
        tm.rod(f"{name}_strut{k}", (q * q / (4 * DISH_F), q * math.cos(a), q * math.sin(a)), (DISH_F * 1.02, 0.003 * math.cos(a), 0.003 * math.sin(a)), 0.0011, col, brass(), d, 10)
    tm.rod(name + "_horn", (DISH_F * 0.90, 0, 0), (DISH_F * 1.22, 0, 0), 0.0058, col, brass(), d, 28)
    tm.ball(name + "_tip", 0.0062, (DISH_F * 0.86, 0, 0), col, pm("flow_feed", (0.55, 0.56, 0.58), 0.3), 24, d)
    g = tm.ball(name + "_glow", 0.0068, (DISH_F * 0.86, 0, 0), col, feed, 24, d)
    g.visible_shadow = False
    Lb = 0.42
    bm_ = mat_beam(name + "_beam_m", Lb)
    be = P(e2f.lathe(name + "_beam", [(0, 0), (0, 0.0045), (Lb, 0.013), (Lb, 0)], 40, col, [bm_]), d)
    be.location = (DISH_F * 1.22, 0, 0)
    be.visible_shadow = False
    for s in (-1, 1):               # the fork that carries it
        bx(f"{name}_fork{s}", (0.012, 0.0045, 0.040), (xc, s * 0.0150, top + 0.050), col, brass(), r, 0.0010)
    M["dish"] = d
    M["mats"].update(dish=mat, feed=feed, beam=bm_)


def _gate(M, reference):
    col, name = M["col"], M["name"] + "_gate"
    g = tm.root_at(name, (GATE_X, 0.002, 0), 0.0, col, M["root"])
    w, head0, head1, shelf = 0.125, 0.246, 0.294, 0.1635
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 - 0.0035), sy * 0.041
            bx(f"{name}_post{sx}{sy}", (0.0070, 0.0070, head0 - BASE_H), (x, y, (head0 + BASE_H) / 2), col, brass(), g, 0.0009)
            bx(f"{name}_pf{sx}{sy}", (0.016, 0.016, 0.004), (x, y, BASE_H + 0.002), col, brass(), g, 0.0008)
    bx(name + "_back", (w - 0.014, 0.0030, head0 - BELT_Z), (0, 0.041, (head0 + BELT_Z) / 2), col, midnight(), g, 0.0004)
    bx(name + "_head", (w + 0.006, 0.096, head1 - head0), (0, 0, (head0 + head1) / 2), col, hammertone(), g, 0.0045)
    bx(name + "_trim", (w + 0.009, 0.099, 0.0030), (0, 0, head0 + 0.0005), col, brass(), g, 0.0006)
    plate(col, "CHECK", w - 0.014, 0.034, g, name + "_plate", (0, -0.0491, head0 + 0.0075), 0.0, 0.0235)
    bx(name + "_shelf", (w - 0.018, 0.034, 0.0030), (-0.003, 0.004, shelf), col, brass(), g, 0.0006)
    jew = mat_jewel(name + "_jewel")
    _lamp(name + "_lamp", 0.0150, (0, 0, head1), col, jew, g)
    G = {"root": g, "ref": None}
    if reference:
        G["ref"] = _card(col, g, name + "_ref", carrier=False)
        G["ref"]["root"].location = (-0.003, 0.002, shelf + 0.0012)
    # the barrier: a striped blade that drops behind the card's way out, and the signal arm that tells its state
    stripes = tp.cached("flow_stripes", lambda: mat_stripes("flow_stripes"))
    b = tm.root_at(name + "_blade", (w / 2 - 0.0035, 0, BELT_Z + 0.002), 0.0, col, g)
    bx(name + "_bladep", (0.0026, 0.072, 0.074), (0, 0, 0.0375), col, stripes, b, 0.0006)
    bx(name + "_bladet", (0.0050, 0.072, 0.0040), (0, 0, 0.0755), col, brass(), b, 0.0008)
    xm = w / 2 + 0.016
    tm.cyl(name + "_mast", 0.0030, head0 + 0.012, head1 + 0.030, col, brass(), loc=(xm, -0.030, 0), parent=g, seg=20)
    for z in (head0 + 0.016, head1 - 0.010):
        bx(f"{name}_mb{z:.2f}", (0.018, 0.008, 0.005), (xm - 0.0080, -0.030, z), col, brass(), g, 0.0008)
    a = tm.root_at(name + "_arm", (xm, -0.036, head1 + 0.018), 0.0, col, g)
    bx(name + "_armp", (0.082, 0.0026, 0.0155), (0.036, 0, 0), col, stripes, a, 0.0008)
    o = tm.rod(name + "_armh", (0, -0.0035, 0), (0, 0.006, 0), 0.0058, col, brass(), a, 28)
    o.visible_shadow = True
    scan = tp.mat_glow(name + "_scan_m", (0.70, 0.90, 1.0), 5.0, v=0.0)
    s = tm.root_at(name + "_scan", (0, -0.030, 0), 0.0, col, g)
    e = bx(name + "_scanbar", (0.0016, 0.0016, head0 - BELT_Z - 0.010), (0, 0, (head0 + BELT_Z) / 2), col, scan, s, 0)
    e.visible_shadow = False
    G.update(blade=b, arm=a, scan=s, blade_z=b.location.z)
    M["mats"].update(gate_lamp=jew, scan=scan)
    M["gate"] = G


def machine(col, loc=FLOW_AT, parent=None, name="flow", check=False, reference=True, letter=None, cards=3, retired=2):
    r = tm.root_at(name, loc, 0.0, col, parent)
    b = tm.root_at(name + "_boxroot", (BOX_CX, 0, BASE_H), 0.0, col, r)
    for p in ("spin", "slip", "skip"):
        b[p] = 0.0
    M = {"root": r, "col": col, "name": name, "box": b, "mats": {}, "gate": None, "rate": 0.25, "belt_end": -1e9}
    _base(col, r, name)
    _list(M, retired)
    _box(M, letter)
    _tape(M)
    _belt(M, check)
    _dish(M)
    if check:
        _gate(M, reference)
        set_gate(M, 1.0)
    M["cards"] = [_card(col, r, f"{name}_card{i}") for i in range(cards)]
    for i in range(cards):
        set_card(M, i, 0.0)
    set_strike(M, 0.0)
    set_box_lamp(M, "green")
    return M


def twin(col, name="twin"):
    ax, ay, z = 0.0, 0.165, 0.150
    m = tm.root_at(name, (0, 0, 0), 0.0, col)
    bx(name + "_riser", (BASE_L + 0.05, 0.250, z), (ax, ay, z / 2), col, walnut(), m, 0.0040)
    bx(name + "_rline", (BASE_L + 0.02, 0.0012, 0.0022), (ax, ay - 0.1251, z - 0.016), col, brass(), m, 0.0002)
    return {"A": machine(col, (ax, ay, z), m, name + "_A", letter="A"), "B": machine(col, (0.0, -0.215, 0.0), m, name + "_B", letter="B")}


# ----------------------------------------------------------------------------- state and action


def set_strike(M, v, frame=None):
    s = M["strike"]
    s.scale.x = max(0.0001, 0.154 * v)
    s.scale.y = s.scale.z = 1.0 if v > 0.001 else 0.0001
    _key(s, "scale", frame)
    _val(M["mats"]["row_ink"], "out", v, frame)
    _val(M["mats"]["row_lamp"], "lit", 1.0 - v, frame)


def strike_row(M, a, dur=10):
    set_strike(M, 0.0, a - 1)
    set_strike(M, 0.002, a)
    set_strike(M, 1.0, a + dur)


def run(M, a, b, rate=0.25):
    M["rate"] = rate
    turns = rate * (b - a) / 30.0
    s0 = M.get("spun", 0.0)
    for f, s in ((a, s0), (b, s0 + turns)):
        _prop(M["box"], "spin", s, f, "LINEAR")
        _val(M["mats"]["tape"], "tape", 0.13 * s, f, "LINEAR")
    M["spun"] = s0 + turns


def set_mark(M, v, frame=None):
    _val(M["mats"]["tape"], "mark", -0.040 + 0.080 * v, frame, "LINEAR")


def jolt(M, frame, strength=1.0):
    b, k = M["box"], strength
    z = BASE_H
    for f, dx, dz, ry, rx in ((0, 0, 0, 0, 0), (2, 0.004, 0.007, 2.2, 0.8), (4, -0.003, 0.0, -1.6, -0.6), (6, 0.002, 0.004, 1.1, 0.4), (9, -0.0012, 0.0, -0.6, 0), (11, 0.0006, 0.0012, 0.3, 0), (14, 0, 0, 0, 0)):
        b.location = (BOX_CX + dx * k, 0, z + dz * k)
        b.rotation_euler = (rad(rx * k), rad(ry * k), 0)
        _key(b, "location", frame + f)
        _key(b, "rotation_euler", frame + f)
    # the train: blocked, kicked back, blocked again, then on; the pinion jumps two teeth on its own
    per = M["rate"] / 30.0
    s0, j0 = M.get("slipped", 0.0), M.get("skipped", 0.0)
    for f, kick in ((0, 0.0), (2, 0.0), (4, -0.030), (7, 0.012), (10, -0.014), (14, 0.0), (20, 0.0)):
        _prop(b, "slip", s0 - per * f + kick * k, frame + f, "LINEAR")
    for f, j in ((2, 0.0), (4, 0.65), (7, 0.9), (8, 1.6), (12, 2.0)):
        _prop(b, "skip", j0 + j / GEARS[1], frame + f, "LINEAR")
    M["slipped"], M["skipped"] = s0 - per * 20, j0 + 2.0 / GEARS[1]
    set_box_lamp(M, M.get("box_lamp", "green"), frame + 1)
    set_box_lamp(M, "amber", frame + 4)


def _jewel(mat, state, frame):
    _val(mat, "green", 1.0 if state == "green" else 0.0, frame)
    _val(mat, "amber", 1.0 if state == "amber" else 0.0, frame)


def set_box_lamp(M, state, frame=None):
    M["box_lamp"] = state
    _jewel(M["mats"]["box_lamp"], state, frame)


def set_card(M, i, t, frame=None, kind="LINEAR"):
    o = M["cards"][i]["root"]
    o.location = (x_of(t), 0.002, BELT_Z)
    _key(o, "location", frame, kind)


def feed(M, i, pts, belt=True):
    pts = sorted(pts)
    o = M["cards"][i]["root"]
    if _curves(o):
        _interp(o, "location", None, "CONSTANT")
    for f, t in pts:
        set_card(M, i, t, f)
    if belt and pts[0][0] >= M["belt_end"]:
        d0 = M.get("belt_at", 0.0)
        for f, t in pts:
            _val(M["mats"]["belt"], "belt", d0 + x_of(t) - x_of(pts[0][1]), f, "LINEAR")
        M["belt_at"], M["belt_end"] = d0 + x_of(pts[-1][1]) - x_of(pts[0][1]), pts[-1][0]


def emit(M, i, a, b, t1=1.0, bad=0.0, flash=True):
    set_bad(M, i, bad, a, "CONSTANT")
    feed(M, i, [(a, 0.0), (b, t1)])
    if flash and t1 >= 0.999:
        globals()["flash"](M, b - round((b - a) * 0.06))


def set_bad(M, i, v, frame=None, kind=None):
    C = M["cards"][i]
    _val(C["mat"], "bad", v, frame, kind)
    _swap(C, v, frame)


def turn_bad(M, i, a, dur=10):
    set_bad(M, i, 0.0, a)
    _val(M["cards"][i]["mat"], "bad", 1.0, a + dur)
    _swap(M["cards"][i], 1.0, a + dur // 2)


def set_flag(M, i, v, frame=None):
    C = M["gate"]["ref"] if i == "ref" else M["cards"][i]
    if C:
        _val(C["mat"], "flag", v, frame)


def set_flash(M, v, frame=None):
    _val(M["mats"]["dish"], "flash", v, frame)
    _val(M["mats"]["feed"], "glow", v, frame)


def set_beam(M, v, frame=None):
    _val(M["mats"]["beam"], "glow", v, frame)


def flash(M, frame, dur=18):
    for f, v in ((frame, 0.0), (frame + 3, 1.0), (frame + 7, 0.8), (frame + dur, 0.0)):
        set_flash(M, v, f)
        set_beam(M, v, f)


def set_gate(M, closed, frame=None):
    G = M["gate"]
    G["blade"].location.z = G["blade_z"] + 0.0835 * (1.0 - closed)
    G["arm"].rotation_euler = (0, -rad(58 * (1.0 - closed)), 0)
    _key(G["blade"], "location", frame)
    _key(G["arm"], "rotation_euler", frame)


def set_gate_lamp(M, state, frame=None):
    M["gate_lamp"] = state
    _jewel(M["mats"]["gate_lamp"], state, frame)


def set_scan(M, v, frame=None):
    G = M["gate"]
    G["scan"].location.x = -0.048 + 0.094 * min(1.0, max(0.0, v))
    _key(G["scan"], "location", frame, "LINEAR")
    _val(M["mats"]["scan"], "glow", 1.0 if 0.0 < v < 1.0 else 0.0, frame)


def _compare(M, a, look):
    set_scan(M, 0.0, a)
    set_scan(M, 0.02, a + 1)
    set_scan(M, 0.98, a + look - 3)
    set_scan(M, 1.0, a + look - 2)


def check_hold(M, i, a, ride=36, look=24):
    f1, f2 = a + ride, a + ride + look
    emit(M, i, a, f1, GATE_T, bad=1.0)
    set_gate(M, 1.0, a)
    set_gate_lamp(M, "off", a)
    set_gate_lamp(M, "off", f2 - 1)
    _compare(M, f1 + 1, look)
    for w in (i, "ref"):
        set_flag(M, w, 0.0, f2 - 2)
        set_flag(M, w, 1.0, f2 + 2)
    set_gate_lamp(M, "amber", f2 + 2)
    return {"arrive": f1, "verdict": f2}


def check_pass(M, i, a, ride=36, look=16, leave=36):
    f1, f2 = a + ride, a + ride + look
    f3 = f2 + 6 + leave
    set_bad(M, i, 0.0, a, "CONSTANT")
    feed(M, i, [(a, 0.0), (f1, GATE_T), (f2 + 6, GATE_T), (f3, 1.0)])
    for w in (i, "ref"):
        set_flag(M, w, 0.0, a)
    set_gate(M, 1.0, a)
    set_gate_lamp(M, "off", a)
    set_gate_lamp(M, "off", f2 - 1)
    _compare(M, f1 + 1, look)
    set_gate_lamp(M, "green", f2 + 2)
    set_gate(M, 1.0, f2)
    set_gate(M, 0.0, f2 + 6)
    set_gate(M, 0.0, f2 + 6 + round(leave * 0.55))
    set_gate(M, 1.0, f3)
    flash(M, f3 - 3)
    set_gate_lamp(M, "green", f3 + 6)
    set_gate_lamp(M, "off", f3 + 12)
    return {"arrive": f1, "verdict": f2, "sent": f2 + 6, "end": f3}


def send_back(M, i, a, dur=30):
    for w in (i, "ref"):
        set_flag(M, w, 1.0, a - 1)
        set_flag(M, w, 0.0, a + 5)
    set_gate_lamp(M, "amber", a)
    set_gate_lamp(M, "off", a + 6)
    o = M["cards"][i]["root"]
    if _curves(o):
        _interp(o, "location", None, "CONSTANT")
    feed(M, i, [(a, GATE_T), (a + dur, 0.0)])


# ----------------------------------------------------------------------------- views


def view(name):
    x, y, _ = FLOW_AT
    return {
        "full": ((x, y, 0.105), 93, 1.86, 0.52, 50, 3.2),
        "wide": ((x - 0.02, y, 0.100), 112, 1.95, 0.60, 50, 3.2),
        "list": ((x - 0.40, y - 0.03, 0.140), 104, 0.68, 0.14, 50, 5.0),
        "box": ((x - 0.17, y - 0.05, 0.135), 82, 0.66, 0.17, 50, 5.0),
        "out": ((x - 0.02, y, 0.115), 70, 0.60, 0.20, 50, 5.0),
        "belt": ((x + 0.16, y, 0.110), 99, 0.92, 0.27, 50, 4.0),
        "dish": ((x + 0.38, y, 0.215), 106, 1.08, 0.20, 50, 4.0),
        "gate": ((x + GATE_X, y - 0.01, 0.190), 101, 0.98, 0.17, 50, 5.0),
        "gate_wide": ((x + 0.17, y, 0.165), 100, 1.36, 0.33, 50, 4.0),
        "twin": ((0.0, -0.03, 0.200), 91, 2.28, 0.74, 50, 4.0),
        "twin_b": ((-0.02, -0.06, 0.205), 116, 2.05, 0.66, 50, 4.0),
        "twin_box": ((-0.15, -0.06, 0.235), 86, 1.45, 0.46, 50, 4.5),
    }[name]


# ----------------------------------------------------------------------------- states


def _room(**over):
    from table import build_table
    args = dict(ROOM)
    args.update(over)
    build_table(**args)
    return e2f.collection("flow")


def _pose(M, *cards):
    for i, (t, bad) in enumerate(cards):
        set_card(M, i, t)
        set_bad(M, i, bad)


def state_line():
    M = machine(_room())
    _pose(M, (0.72, 0), (0.42, 0))
    return M


def state_flash():
    M = machine(_room())
    _pose(M, (1.0, 0), (0.62, 0), (0.30, 0))
    set_flash(M, 1.0)
    set_beam(M, 1.0)
    return M


def state_tripped():
    M = machine(_room())
    set_strike(M, 1.0)
    set_mark(M, 0.55)
    set_box_lamp(M, "amber")
    _pose(M, (0.72, 1), (0.42, 1))
    return M


def state_checked():
    M = machine(_room(), check=True)
    set_strike(M, 1.0)
    set_box_lamp(M, "amber")
    _pose(M, (GATE_T, 1))
    set_flag(M, 0, 1.0)
    set_flag(M, "ref", 1.0)
    set_gate_lamp(M, "amber")
    return M


def state_passed():
    M = machine(_room(), check=True)
    _pose(M, (0.71, 0), (0.24, 0))
    set_gate(M, 0.0)
    set_gate_lamp(M, "green")
    return M


def state_twin():
    T = twin(_room())
    for M in T.values():
        set_strike(M, 1.0)
        set_box_lamp(M, "amber")
        _pose(M, (0.72, 1), (0.42, 1))
    return T


STATES = {"LINE": state_line, "FLASH": state_flash, "TRIPPED": state_tripped, "CHECKED": state_checked, "PASSED": state_passed, "TWIN": state_twin}
VIEWS = {
    "LINE": ("full", "wide", "list", "box", "belt"),
    "FLASH": ("dish", "out"),
    "TRIPPED": ("full", "list", "box"),
    "CHECKED": ("full", "gate_wide", "gate"),
    "PASSED": ("full", "gate_wide", "gate"),
    "TWIN": ("twin", "twin_b", "twin_box"),
}


def demo(state, n):
    """A moving test of the keyed actions."""
    if state == "CHECKED":
        M = machine(_room(), check=True)
        run(M, 0, n)
        h = check_hold(M, 0, 0, 24, 14)
        send_back(M, 0, h["verdict"] + 14, 20)
        check_pass(M, 1, h["verdict"] + 36, 20, 10, 24)
        return "full"
    M = machine(_room())
    run(M, 0, n)
    emit(M, 0, 0, 60)
    strike_row(M, 14)
    set_mark(M, 0.0, 22)
    set_mark(M, 1.0, 44)
    jolt(M, 46)
    emit(M, 1, 62, 130, bad=1.0)
    return "full"


if __name__ == "__main__":
    import time

    import table
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.abspath(os.path.join(HERE, "..", "..", "out", "gpsdown", "r3d", "sets", "flow", "LINE.blend"))
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "LINE"
    N = int(argv[argv.index("--demo") + 1]) if "--demo" in argv else 0
    views = VIEWS[STATE]
    scene = e2f.reset(frames=N or len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    if N:
        e2f.cut_to(scene, table.camera("cam_demo", *view(demo(STATE, N))), 0)
    else:
        STATES[STATE]()
        for i, name in enumerate(views):
            e2f.cut_to(scene, table.camera(f"cam_{name}", *view(name)), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", list(views), f"objects {len(bpy.data.objects)}", f"build {time.time() - t0:.1f}s", flush=True)
