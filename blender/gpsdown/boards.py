"""GPS Down (video 17, photoreal remake), set BENCH: three rooms with a board or a line in each. Meters, floor at z 0,
X right, the camera on the -Y side. Everything is built by script; the only file read is data/boards_glyphs.png (a
sheet of letters, packed into the .blend).

    B = boards.build_boards(state)          state = ARRIVALS | TICKER | FACTORY   (or build_arrivals / _ticker / _factory)
    boards.room_world(scene, state)         the ambient light; call it as well
    rig = boards.camera(name, target, az, dist, height, lens, fstop, shift)      az 90 looks at +Y; VIEWS has the numbers

ARRIVALS (shot 81): a split-flap arrivals board hanging in a daylight terminal hall. Built, every row reads ON TIME.
    A = build_arrivals(rows=ROWS, clock="10:02")
    A: col, board (empty in the middle of the board's face; the letters are its children), cells {(row, col): cell},
       fields, rows, lights {key, board, fill}, mats
    key_flip(A, row, text, frame, field="status", before=None, flaps=5, stagger=2, hold=3) -> frame it comes to rest
        The field ("time", "flight", "gate", "status"; row "clock" for the clock) rattles through `flaps` other
        letters and lands on `text`. One flap takes `hold` frames; each letter starts `stagger` frames after the one on
        its left. `before` is what it showed earlier (None = what it shows now).
    key_wave(A, frame, before="", row_step=4, **flip) -> frame it is all at rest     every row's status, from `before`
        to ON TIME, top row first. With before="ON TIME" the board just refreshes itself and says the same thing again.
    The letters are the object properties "glyph_a" and "glyph_b" of a cell's two objects (index into CHARS), so a
    flip is plain keyframes, no hidden letters.

TICKER (shot 24, third beat; shot 124): an empty trading floor at night in front of an LED wall of prices.
    T = build_ticker()
    T: col, mats {"wall", "ribbon"}, screens (material), lights
    key_ticker(T, a, b, speed=1.0, start=0.0)    a steady scroll from frame a to b, in dots a frame (one dot is 42 mm)
    Value nodes in mats "wall" and "ribbon": "scroll" (dots, key it linearly) and "glow" (1 = normal, 0 = dark);
    in "screens": "glow".

FACTORY (shot 131): a line in side view. The belt runs to the left, one step a cycle; the arm stands in front of the
parts bin and sets an amber part into each gray housing.
    F = build_factory(day=1, picks=4)
    F: col, arm {j1, j2, j3, j5, tool, jaws}, parts (list), line (empty that carries the housings), bin (empty),
       calendar (empty), mats {"belt", "green", "amber", ...}, lights
    key_line(F, a, cycle=38) -> {"picked": [...], "placed": [...], "empty", "dip", "stop"}     frames
        `picks` parts are taken, one a cycle. "empty": the last part leaves the bin. "dip": the arm reaches in once
        more and closes on nothing. "stop": it stands still over the empty bin; the belt stopped at a + picks * cycle.
        The stack light goes from green to amber at "stop". The last frame needed is "stop" (a + (picks + 0.8) * cycle).
    pose_line(F, t, frame=None)     the same movement at `t` cycles (0 = start, picks + 0.8 = stopped), as one still pose
    Value node "stop" (0 green .. 1 amber) in mats "green" and "amber".

Stills:  "$B" -b --factory-startup -P blender/gpsdown/boards.py -- <out>.blend --state ARRIVALS     (frames 0, 1, 2 ...)
Motion:  the same with --motion <first view's name>: frames 0.. of the state's movement from that view.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../newglenn", "../lib"):
    _p = os.path.abspath(os.path.join(HERE, _p))
    if _p not in sys.path:
        sys.path.append(_p)

import desk_props as dp  # noqa: E402
import e2f  # noqa: E402

CHARS = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:.-+%/"
SHEET = (8, 6)                      # the letter sheet: columns, rows
PX = (96, 148)                      # one letter's cell in pixels
COL = None


# ----------------------------------------------------------------------------- small builders


def box(name, size, loc, mat, bevel=0.0, parent=None):
    o = e2f.box(name, size, loc, COL, mat, bevel=bevel)
    if parent is not None:
        o.parent = parent
    return o


def inst(obj, loc, rot=None, parent=None):
    """A copy that shares the mesh."""
    o = obj.copy()
    o.location = loc
    if rot is not None:
        o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    return e2f.link(o, COL)


def cyl(name, r, h, loc, mat, axis="Z", seg=32, bevel=0.0, parent=None, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = e2f._finish(name, bm, COL, 40, bevel, [mat])
    o.location = loc
    o.rotation_euler = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    if parent is not None:
        o.parent = parent
    return o


def plate_xz(name, pts, y0, y1, mat, bevel=0.0, parent=None):
    """An (x, z) outline, extruded along Y."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    o = e2f._finish(name, bm, COL, 40, bevel, [mat])
    if parent is not None:
        o.parent = parent
    return o


def hose(name, pts, r, mat, parent=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_endpoint_u = True
    sp.order_u = 3
    cu.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, cu), COL)
    if parent is not None:
        o.parent = parent
    return o


def emp(name, loc=(0, 0, 0), parent=None):
    e = e2f.empty(name, loc, COL)
    if parent is not None:
        e.parent = parent
    return e


def value(nd, name, v):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def linear(idblock, constant=False):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            for fc in (bag.fcurves if bag else ()):
                for k in fc.keyframe_points:
                    k.interpolation = "CONSTANT" if constant else "LINEAR"


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def glyph_image():
    img = bpy.data.images.get("boards_glyphs.png")
    if img is None:
        img = bpy.data.images.load(os.path.join(HERE, "data", "boards_glyphs.png"))
        img.colorspace_settings.name = "Non-Color"
        img.pack()                  # stills travel to the pod as a single .blend
    return img


def glyph_array():
    """The letter sheet as {char: 2D array, top row first}."""
    img = glyph_image()
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    a = px.reshape(h, w, 4)[::-1, :, 0]
    return {c: a[(i // 8) * PX[1]:(i // 8 + 1) * PX[1], (i % 8) * PX[0]:(i % 8 + 1) * PX[0]] for i, c in enumerate(CHARS)}


# ----------------------------------------------------------------------------- ARRIVALS

CW, CH_, CX, RZ = 0.108, 0.158, 0.120, 0.186    # a flap cell's width and height; the pitch across and down
ROWS = [("10:05", "204", "B12"), ("10:12", "517", "A31"), ("10:20", "088", "C24"), ("10:26", "1432", "B7"),
        ("10:31", "660", "A18"), ("10:40", "375", "C9"), ("10:48", "921", "B22")]
FIELDS = {"time": (0, 5), "flight": (5, 4), "gate": (9, 3), "status": (12, 7)}    # first cell, number of cells
GAP = 0.20
BOARD_AT = (0.0, 0.0, 3.05)


def mat_flap(name, prop, ink=(0.80, 0.77, 0.68), lift=0.10):
    """A black plastic flap printed with the letter whose number is the object's property `prop`."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.5, **{"Specular IOR Level": 0.3})
    at = nd.new("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name=prop)
    uv = nd.new("ShaderNodeUVMap")
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(uv.outputs[0], s.inputs[0])
    idx = nd.math("ROUND", at.outputs["Fac"])
    cx = nd.math("MODULO", idx, 8.0)
    ry = nd.math("FLOOR", nd.math("DIVIDE", nd.math("ADD", idx, 0.1), 8.0))
    u = nd.math("DIVIDE", nd.math("ADD", cx, s.outputs["X"]), 8.0)
    v = nd.math("SUBTRACT", 1.0, nd.math("DIVIDE", nd.math("SUBTRACT", nd.math("ADD", ry, 1.0), s.outputs["Y"]), 6.0))
    c = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(u, c.inputs[0])
    nd.l.new(v, c.inputs[1])
    tex = nd.new("ShaderNodeTexImage", image=glyph_image(), extension="CLIP")
    nd.l.new(c.outputs[0], tex.inputs["Vector"])
    fac = tex.outputs["Color"]
    dust = nd.noise(30.0, 4.0, 0.6, e2f.object_coords(nd))
    base = nd.mix(dust, e2f.gray(0.010), e2f.gray(0.020))
    col = nd.mix(fac, base, e2f.rgba(*ink))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Emission Color", nd.mix(fac, e2f.gray(0), e2f.rgba(*ink)))
    nd.set(bsdf, "Emission Strength", value(nd, "lift", lift))
    return mat


def cell_mesh(name, quads, mats):
    """quads: [(z0, z1, y, v0, v1, material index)], each as wide as a cell."""
    me = bpy.data.meshes.new(name)
    vs, fs, uvs, mi = [], [], [], []
    for z0, z1, y, v0, v1, m in quads:
        k = len(vs)
        w = CW / 2
        vs += [(-w, y, z0), (w, y, z0), (w, y, z1), (-w, y, z1)]
        fs.append((k, k + 1, k + 2, k + 3))
        uvs += [(0, v0), (1, v0), (1, v1), (0, v1)]
        mi.append(m)
    me.from_pydata(vs, [], fs)
    lay = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(uvs):
        lay.data[i].uv = c
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mi)
    me.update()
    return me


def set_cell(cell, a, b, deg, frame=None):
    """The letters before (a) and after (b) the flap falls, and how far it has fallen (0..180)."""
    for o in (cell["body"], cell["flap"]):
        o["glyph_a"], o["glyph_b"] = float(CHARS.index(a)), float(CHARS.index(b))
        o.update_tag()
        if frame is not None:
            o.keyframe_insert('["glyph_a"]', frame=frame)
            o.keyframe_insert('["glyph_b"]', frame=frame)
    cell["flap"].rotation_euler[0] = math.radians(deg)
    if frame is not None:
        cell["flap"].keyframe_insert("rotation_euler", index=0, frame=frame)
    cell["shows"] = b if deg >= 90 or a == b else a


def build_arrivals(rows=None, clock="10:02", header=True):
    global COL
    rows = rows or ROWS
    dp.reset_materials()
    COL = col = e2f.collection("arrivals")
    dp.use_collection(col)
    rnd = random.Random(5)
    # ---- the hall: polished floor, white slatted ceiling, a glass front far behind, columns, rows of empty seats
    floor, nd, bs = e2f.material("terrazzo", **{"Specular IOR Level": 0.5})
    co = e2f.object_coords(nd)
    chips = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 55.0})
    nd.l.new(co, chips.inputs["Vector"])
    nd.set(bs, "Base Color", nd.mix(nd.ramp(chips.outputs["Color"], [(0.25, e2f.gray(0)), (0.9, e2f.gray(1))]), e2f.rgba(0.19, 0.185, 0.175), e2f.rgba(0.36, 0.35, 0.33)))
    nd.set(bs, "Roughness", nd.ramp(nd.noise(0.7, 5.0, 0.6, co), [(0.3, e2f.gray(0.10)), (0.7, e2f.gray(0.24))]))
    white = e2f.mat_plain("hall_white", (0.55, 0.55, 0.53), rough=0.7)
    slat = e2f.mat_plain("hall_slat", (0.42, 0.30, 0.18), rough=0.6)
    dark = e2f.mat_plain("hall_dark", (0.030, 0.032, 0.036), rough=0.45)
    steel = e2f.mat_metal("hall_steel", (0.42, 0.42, 0.42), rough=0.34, aniso=0.0)
    box("floor", (40, 34, 0.1), (0, 6, -0.05), floor)
    H = 5.4
    box("ceiling", (40, 34, 0.1), (0, 6, H + 0.55), e2f.mat_plain("ceil_dark", (0.10, 0.09, 0.08), rough=0.9))
    s0 = box("slat", (0.05, 30, 0.22), (-13, 5, H + 0.11), slat)
    for i in range(1, 105):
        inst(s0, (-13 + 0.25 * i, 5, H + 0.11))
    strip, _ = e2f.mat_emission("ceil_strip", (1.0, 0.95, 0.88), 3.0)
    for x in (-6.0, 6.0):
        box("strip", (0.16, 26, 0.03), (x, 6, H + 0.02), strip)
    # the glass front, 13 m behind the board: a sky gradient, a hazy ground line, mullions
    sky = bpy.data.materials.new("hall_sky")
    sky.use_nodes = True
    nd = e2f.Nodes(sky.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    tc = nd.new("ShaderNodeTexCoord")
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["Generated"], s.inputs[0])
    em = nd.new("ShaderNodeEmission", inputs={"Strength": 1.15})
    nd.l.new(nd.ramp(s.outputs["Z"], [(0.0, e2f.rgba(0.16, 0.17, 0.17)), (0.13, e2f.rgba(0.24, 0.26, 0.27)), (0.17, e2f.rgba(0.82, 0.84, 0.84)),
                                      (0.45, e2f.rgba(0.56, 0.69, 0.86)), (1.0, e2f.rgba(0.27, 0.45, 0.74))]), em.inputs["Color"])
    nd.l.new(em.outputs[0], next(n for n in nd.n if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    box("sky", (34, 0.02, H), (0, 13.2, H / 2), sky)
    m0 = box("mullion", (0.09, 0.22, H), (-16, 13.0, H / 2), dark)
    for i in range(1, 17):
        inst(m0, (-16 + 2.0 * i, 13.0, H / 2))
    for z in (0.10, 2.55, H - 0.1):
        box("transom", (34, 0.18, 0.09 if z > 1 else 0.20), (0, 13.0, z), dark)
    for x in (-4.9, 4.9):
        for y in (3.4, 10.0):
            cyl("column", 0.30, H, (x, y, H / 2), white, seg=48)
            cyl("column_foot", 0.315, 0.16, (x, y, 0.08), steel, seg=48)
    # seats: beams of five, backs to the glass
    pad = e2f.mat_plain("seat_pad", (0.045, 0.055, 0.070), rough=0.55)
    for r, y in enumerate((3.0, 4.4, 7.2, 8.6)):
        for gx in (-2.35, 2.35):
            box("seat_beam", (3.3, 0.06, 0.06), (gx, y, 0.36), steel, bevel=0.004)
            for lx in (-1.3, 1.3):
                box("seat_leg", (0.05, 0.06, 0.33), (gx + lx, y, 0.165), steel, bevel=0.004)
                box("seat_foot", (0.06, 0.62, 0.03), (gx + lx, y, 0.015), steel, bevel=0.004)
            for k in range(5):
                x = gx + (k - 2) * 0.64
                b = box("seat", (0.56, 0.50, 0.07), (x, y - 0.03, 0.43), pad, bevel=0.02)
                b.rotation_euler[0] = math.radians(-4)
                b = box("seat_back", (0.56, 0.06, 0.48), (x, y + 0.27, 0.72), pad, bevel=0.02)
                b.rotation_euler[0] = math.radians(-14)
            for k in range(6):
                box("seat_arm", (0.04, 0.36, 0.03), (gx + (k - 2.5) * 0.64, y, 0.63), steel, bevel=0.006)
    # ---- the board
    xs, x = [], 0.0
    for f, (c0, n) in FIELDS.items():
        xs += [x + CX * (k + 0.5) for k in range(n)]
        x += n * CX + GAP
    wide = x - GAP
    xs = [q - wide / 2 for q in xs]
    n = len(rows)
    tall = n * RZ
    head = 0.40
    W, T_ = wide + 0.24, tall + head + 0.16
    board = emp("board", BOARD_AT)
    zc = (T_ / 2) - head - 0.02            # top of the first row, from the board's middle
    case = e2f.mat_paint("board_case", (0.030, 0.032, 0.036), rough=0.42, wear=0.15)
    well = e2f.mat_plain("board_well", (0.006, 0.006, 0.007), rough=0.7)
    box("board_back", (W, 0.34, T_), (0, 0.20, 0), case, 0.008, board)
    box("board_well", (W - 0.10, 0.004, T_ - 0.10), (0, 0.020, 0), well, 0, board)
    for sx in (-1, 1):
        box("board_side", (0.055, 0.09, T_), (sx * (W / 2 - 0.0275), 0.0, 0), case, 0.006, board)
        cyl("board_rod", 0.022, H + 0.5 - BOARD_AT[2] - T_ / 2, (sx * W * 0.33, 0.2, (H + 0.5 - BOARD_AT[2] + T_ / 2) / 2), steel, parent=board)
        cyl("board_flange", 0.055, 0.03, (sx * W * 0.33, 0.2, T_ / 2 + 0.015), steel, parent=board)
    box("board_top", (W, 0.09, 0.055), (0, 0, T_ / 2 - 0.0275), case, 0.006, board)
    box("board_bot", (W, 0.09, 0.055), (0, 0, -T_ / 2 + 0.0275), case, 0.006, board)
    rail = e2f.mat_plain("board_rail", (0.040, 0.042, 0.046), rough=0.4)
    r0 = box("board_rail", (W - 0.11, 0.022, RZ - CH_ - 0.004), (0, 0.004, zc), rail, 0, board)
    for r in range(1, n + 1):
        inst(r0, (0, 0.004, zc - r * RZ), parent=board)
    amber = e2f.mat_plain("board_amber", (0.80, 0.46, 0.09), rough=0.5, emission=0.22)
    cream = e2f.mat_plain("board_cream", (0.72, 0.70, 0.62), rough=0.6, emission=0.10)

    def words(body, size, x, z, mat, align="LEFT"):
        t = e2f.text("w_" + body, body, size, (x, 0.012, z), 0, COL, mat, extrude=0.002, align=align)
        t.parent = board
        return t
    left = xs[0] - CW / 2
    words("ARRIVALS", 0.215, left, T_ / 2 - 0.235, amber)
    if header:
        for f, (c0, k) in FIELDS.items():
            words(f.upper(), 0.080, xs[c0] - CW / 2, zc + 0.030, cream)
    plain = [mat_flap("flap_a", "glyph_a"), mat_flap("flap_b", "glyph_b")]
    green = [mat_flap("status_a", "glyph_a", (0.24, 0.80, 0.36), 0.16), mat_flap("status_b", "glyph_b", (0.24, 0.80, 0.36), 0.16)]
    h, g = CH_ / 2, 0.0009
    body = [(g, h, 0.006, 0.5, 1.0, 1), (-h, -g, 0.006, 0.0, 0.5, 0)]
    flap = [(g, h, -0.004, 0.5, 1.0, 0), (g, h, -0.003, 0.5, 0.0, 1)]
    meshes = {k: (cell_mesh(k + "_body", body, ms), cell_mesh(k + "_flap", flap, ms)) for k, ms in (("plain", plain), ("status", green))}
    A = {"col": col, "board": board, "cells": {}, "fields": FIELDS, "rows": rows, "mats": {"plain": plain, "status": green}, "lights": {},
         "size": (W, T_), "row_z": [BOARD_AT[2] + zc - (r + 0.5) * RZ for r in range(n)], "col_x": xs}

    def cell(key, x, z, kind, ch):
        c = {}
        for part, me in zip(("body", "flap"), meshes[kind]):
            o = bpy.data.objects.new(f"cell_{key[0]}_{key[1]}_{part}", me)
            o.location = (x, 0, z)
            o.parent = board
            c[part] = e2f.link(o, col)
        set_cell(c, ch, ch, 0)
        A["cells"][key] = c
    for r, row in enumerate(rows):
        for (f, (c0, k)), txt in zip(FIELDS.items(), list(row) + ["ON TIME"]):
            for i, ch in enumerate(txt.ljust(k)):
                cell((r, c0 + i), xs[c0 + i], zc - (r + 0.5) * RZ, "status" if f == "status" else "plain", ch)
    for i, ch in enumerate(clock):
        cell(("clock", i), xs[-1] - (4 - i) * CX, T_ / 2 - 0.165, "plain", ch)
    # ---- light: soft daylight from the camera's left, a wash on the board, sky light from the glass front
    L = A["lights"]
    L["key"] = e2f.area_light("hall_key", (-6.0, -6.5, 4.6), (0, 0, 2.6), (4.0, 3.0), 520, (1.0, 0.97, 0.93), col).data
    L["board"] = e2f.area_light("board_wash", (0.6, -2.6, 4.9), (0, 0, 2.9), (3.2, 0.3), 60, (1.0, 0.95, 0.88), col).data
    L["back"] = e2f.area_light("hall_back", (0, 12.5, 3.4), (0, 5, 0), (24, 3.5), 900, (0.82, 0.90, 1.0), col).data
    return A


def key_flip(A, row, text, frame, field="status", before=None, flaps=5, stagger=2, hold=3, seed=0):
    c0, n = (0, 5) if row == "clock" else FIELDS[field]
    rnd = random.Random(f"{row}{field}{frame}{seed}")
    pool = "0123456789" if field in ("time", "flight") or row == "clock" else "BCDFGHJKLMNPRSTVWXZ"        # no vowels: no accidental words
    last = frame
    for i in range(n):
        cell = A["cells"][(row, c0 + i)]
        b = before.ljust(n)[i] if before is not None else cell["shows"]
        e = text.ljust(n)[i]
        if b == e and e in " :":
            continue
        seq = [b] + [rnd.choice(pool) for _ in range(max(0, flaps - 1 + rnd.randint(-1, 1)))] + [e]
        f = frame + i * stagger
        set_cell(cell, b, b, 0, f - 1)
        for p, q in zip(seq, seq[1:]):
            for k in range(hold):
                set_cell(cell, p, q, 180.0 * ease(k / hold) if k else 0, f + k)
            f += hold
        set_cell(cell, e, e, 0, f)
        for o in (cell["body"], cell["flap"]):
            linear(o, constant=True)
        last = max(last, f)
    return last


def key_wave(A, frame, before="", row_step=4, **flip):
    return max(key_flip(A, r, "ON TIME", frame + r * row_step, "status", before, **flip) for r in range(len(A["rows"])))


# ----------------------------------------------------------------------------- TICKER

ROW_DOTS, STRIP = 17, 1200          # a ticker row's height and a strip's length, in dots
WALL_AT, WALL_ROWS, DOT = (0.0, 9.0, 1.85), 5, 0.042          # the LED wall: middle of its lower edge
WALL_DOTS = 320
UP, DOWN, INK = (0.06, 0.85, 0.24), (1.0, 0.085, 0.05), (0.95, 0.80, 0.52)


def ticker_strip(name, n_rows, seed):
    """An image of n_rows strips of prices, ROW_DOTS high, that wrap around."""
    G = glyph_array()
    rnd = random.Random(seed)

    def small(c):
        a = G[c][24:124]                            # 10 dots of capital height (89 px)
        k = PX[1] and 8.9
        h, w = 11, 11
        out = np.zeros((h, w), np.float32)
        for y in range(h):
            for x in range(w):
                out[y, x] = a[int(y * k + 2):int((y + 1) * k + 2), int(x * 96 / w):int((x + 1) * 96 / w)].mean()
        on = np.where(out.max(axis=0) > 0.25)[0]
        return np.clip((out[:, on[0]:on[-1] + 1] - 0.22) * 2.0, 0, 1)
    small_ = {c: small(c) for c in "0123456789.+-"}
    img = np.zeros((n_rows * ROW_DOTS, STRIP, 4), np.float32)
    img[..., 3] = 1
    for r in range(n_rows):
        items, total = [], 0
        while True:
            up = rnd.random() < 0.56
            price = f"{rnd.uniform(12, 480):.2f}"
            diff = ("+" if up else "-") + f"{rnd.uniform(0.02, 1.9):.2f}"
            w = 12 + sum(small_[c].shape[1] + 1 for c in price) + 5 + sum(small_[c].shape[1] + 1 for c in diff) + 16
            if total + w > STRIP:
                break
            items.append((up, price, diff))
            total += w
        slack = (STRIP - total) / len(items)
        x = 0.0
        y0 = r * ROW_DOTS + 3
        for up, price, diff in items:
            p = int(x)
            c = UP if up else DOWN
            for k in range(5):                      # the triangle
                yy = y0 + (2 + k if up else 8 - k)
                yy = y0 + 2 + k if up else y0 + 7 - k
                img[yy, p + 4 - k:p + 5 + k, :3] = c
            p += 12
            for word, cc in ((price, INK), (diff, c)):
                for ch in word:
                    g = small_[ch]
                    img[y0:y0 + 11, p:p + g.shape[1], :3] = np.maximum(img[y0:y0 + 11, p:p + g.shape[1], :3], g[..., None] * np.array(cc, np.float32))
                    p += g.shape[1] + 1
                p += 5
            x += 12 + sum(small_[c].shape[1] + 1 for c in price) + 5 + sum(small_[c].shape[1] + 1 for c in diff) + 16 + slack
    im = bpy.data.images.new(name, STRIP, n_rows * ROW_DOTS, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(img[::-1].ravel())
    im.pack()
    return im


def mat_led(name, n_rows, seed, glow=1.0, strength=2.1, speeds=(1.0, 0.72, 1.2, 0.85, 1.05)):
    """An LED panel. UV is in dots. Each row of prices runs to the left at its own share of "scroll"."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.35, **{"Base Color": e2f.gray(0.006), "Specular IOR Level": 0.25})
    uv = nd.new("ShaderNodeUVMap")
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(uv.outputs[0], s.inputs[0])
    X, Y = s.outputs["X"], s.outputs["Y"]
    scroll = value(nd, "scroll", 0.0)
    row = nd.math("FLOOR", nd.math("DIVIDE", Y, float(ROW_DOTS)))
    sp = 0.0
    for i in range(n_rows):
        hit = nd.math("COMPARE", row, float(i))
        hit.node.inputs[2].default_value = 0.1
        sp = nd.math("ADD", sp, nd.math("MULTIPLY", hit, speeds[i % len(speeds)]))
    cx = nd.math("ADD", nd.math("ADD", nd.math("FLOOR", X), 0.5), nd.math("MULTIPLY", scroll, sp))
    cy = nd.math("ADD", nd.math("FLOOR", Y), 0.5)
    c = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("DIVIDE", cx, float(STRIP)), c.inputs[0])
    nd.l.new(nd.math("DIVIDE", cy, float(n_rows * ROW_DOTS)), c.inputs[1])
    tex = nd.new("ShaderNodeTexImage", image=ticker_strip(name + "_strip", n_rows, seed), extension="REPEAT", interpolation="Linear")
    nd.l.new(c.outputs[0], tex.inputs["Vector"])
    dx = nd.math("SUBTRACT", nd.math("FRACT", X), 0.5)
    dy = nd.math("SUBTRACT", nd.math("FRACT", Y), 0.5)
    d = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", dx, dx), nd.math("MULTIPLY", dy, dy)))
    dot = nd.ramp(d, [(0.30, e2f.gray(1)), (0.50, e2f.gray(0.04))])
    mul = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", inputs={"Factor": 1.0})
    lit = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="ADD", inputs={"Factor": 1.0})
    nd.set(lit, "A", tex.outputs["Color"])
    nd.set(lit, "B", e2f.rgba(0.004, 0.005, 0.007))
    nd.set(mul, "A", lit.outputs["Result"])
    nd.set(mul, "B", dot)
    nd.set(bsdf, "Emission Color", mul.outputs["Result"])
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", value(nd, "glow", glow), strength))
    return mat


def led_panel(name, x0, x1, z0, dots_h, dot, mat, y=0.0, rot=0.0, loc=(0, 0, 0), start=0.0):
    me = bpy.data.meshes.new(name)
    h = dots_h * dot
    me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z0 + h), (x0, y, z0 + h)], [], [(0, 1, 2, 3)])
    lay = me.uv_layers.new(name="UVMap")
    n = (x1 - x0) / dot
    for i, c in enumerate(((start, 0), (start + n, 0), (start + n, dots_h), (start, dots_h))):
        lay.data[i].uv = c
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, me), COL)
    o.location = loc
    o.rotation_euler[2] = rot
    return o


def mat_screen(name="trade_screen"):
    """A trading screen: a price chart in bars, or a grid of figures too small to read; a new one for every object."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.25, **{"Base Color": e2f.gray(0.01)})
    tc = nd.new("ShaderNodeTexCoord")
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["Generated"], s.inputs[0])
    oi = nd.new("ShaderNodeObjectInfo").outputs["Random"]
    U, V = s.outputs["X"], s.outputs["Z"]

    def white(x, y, z=0.0):
        v = nd.new("ShaderNodeCombineXYZ")
        for i, q in enumerate((x, y, z)):
            nd.set(v, i, q)
        w = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        nd.l.new(v.outputs[0], w.inputs["Vector"])
        return w.outputs["Value"]
    seed = nd.math("MULTIPLY", oi, 91.0)
    ncol = 34.0
    c = nd.math("FLOOR", nd.math("MULTIPLY", U, ncol))
    fu = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("MULTIPLY", U, ncol)), 0.5))
    v1 = nd.new("ShaderNodeCombineXYZ")
    nd.set(v1, 0, nd.math("MULTIPLY", c, 0.09))
    nd.set(v1, 1, seed)
    mid = nd.math("ADD", 0.12, nd.math("MULTIPLY", nd.noise(1.0, 5.0, 0.6, v1.outputs[0]), 0.85))
    half = nd.math("ADD", 0.02, nd.math("MULTIPLY", white(c, seed), 0.06))
    bar = nd.math("MULTIPLY", nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", V, mid)), half), nd.math("LESS_THAN", fu, 0.34))
    updown = nd.math("GREATER_THAN", white(c, seed, 3.0), 0.46)
    chart = nd.mix(bar, e2f.rgba(0.010, 0.018, 0.032), nd.mix(updown, e2f.rgba(0.75, 0.09, 0.06), e2f.rgba(0.08, 0.62, 0.24)))
    r = nd.math("FLOOR", nd.math("MULTIPLY", V, 17.0))
    fr = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("MULTIPLY", V, 17.0)), 0.5))
    cc = nd.math("FLOOR", nd.math("MULTIPLY", U, 7.0))
    fc = nd.math("FRACT", nd.math("MULTIPLY", U, 7.0))
    ln = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("LESS_THAN", fr, 0.22), nd.math("LESS_THAN", fc, nd.math("ADD", 0.35, nd.math("MULTIPLY", white(cc, r, seed), 0.45)))), nd.math("GREATER_THAN", fc, 0.1))
    tint = white(cc, r, nd.math("ADD", seed, 5.0))
    tcol = nd.ramp(tint, [(0.0, e2f.rgba(0.50, 0.46, 0.36)), (0.60, e2f.rgba(0.08, 0.55, 0.22)), (0.82, e2f.rgba(0.68, 0.09, 0.06))])
    tcol.node.color_ramp.interpolation = "CONSTANT"
    table = nd.mix(ln, e2f.rgba(0.012, 0.016, 0.026), tcol)
    nd.set(bsdf, "Emission Color", nd.mix(nd.math("GREATER_THAN", nd.math("FRACT", nd.math("MULTIPLY", oi, 7.0)), 0.5), chart, table))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", value(nd, "glow", 1.0), 1.1))
    return mat


def office_chair(x, y, turn, mats, proto={}):
    """An empty office chair; the first one is built, the others share its meshes."""
    fabric, black = mats
    root = emp("chair", (x, y, 0))
    root.rotation_euler[2] = math.radians(turn)
    key = COL.name
    if key not in proto:
        parts = [box("chair_seat", (0.48, 0.47, 0.08), (0, 0, 0.48), fabric, 0.03, root), box("chair_back", (0.44, 0.05, 0.56), (0, -0.25, 0.86), fabric, 0.022, root),
                 box("chair_spine", (0.06, 0.03, 0.40), (0, -0.285, 0.62), black, 0.006, root), cyl("chair_stem", 0.028, 0.34, (0, 0, 0.27), black, parent=root)]
        parts[1].rotation_euler[0] = math.radians(8)
        for sx in (-1, 1):
            parts.append(box("chair_arm", (0.05, 0.26, 0.025), (sx * 0.27, -0.02, 0.68), black, 0.008, root))
            parts.append(box("chair_post", (0.03, 0.05, 0.20), (sx * 0.27, -0.04, 0.58), black, 0.004, root))
        for k in range(5):
            a = math.radians(72 * k + 18)
            p = box("chair_foot", (0.30, 0.045, 0.03), (0.15 * math.cos(a), 0.15 * math.sin(a), 0.09), black, 0.006, root)
            p.rotation_euler[2] = a
            parts.append(p)
            parts.append(cyl("chair_wheel", 0.032, 0.04, (0.29 * math.cos(a), 0.29 * math.sin(a), 0.032), black, "X", 16, parent=root))
        proto.clear()
        proto[key] = parts
    else:
        for p in proto[key]:
            inst(p, p.location, p.rotation_euler, root)
    return root


def build_ticker():
    global COL
    dp.reset_materials()
    COL = col = e2f.collection("ticker")
    dp.use_collection(col)
    rnd = random.Random(11)
    floor, nd, bs = e2f.material("trade_floor", **{"Specular IOR Level": 0.5})
    co = e2f.object_coords(nd)
    nd.set(bs, "Base Color", nd.mix(nd.noise(1.2, 6.0, 0.6, co), e2f.rgba(0.018, 0.020, 0.024), e2f.rgba(0.040, 0.042, 0.048)))
    nd.set(bs, "Roughness", nd.ramp(nd.noise(0.9, 5.0, 0.6, co), [(0.3, e2f.gray(0.10)), (0.7, e2f.gray(0.28))]))
    wall = e2f.mat_plain("trade_wall", (0.055, 0.060, 0.070), rough=0.6)
    dark = e2f.mat_plain("trade_dark", (0.016, 0.017, 0.020), rough=0.45)
    alu = e2f.mat_metal("trade_alu", (0.35, 0.36, 0.38), rough=0.35, aniso=0.0)
    oak = dp.mat_wood("trade_oak", (0.30, 0.20, 0.12), (0.18, 0.115, 0.065), scale=1.0, coat=0.0, rough=0.5)
    fabric = e2f.mat_plain("trade_fabric", (0.040, 0.044, 0.055), rough=0.85)
    HW, H = 10.0, 7.6
    box("floor", (24, 30, 0.1), (0, 0, -0.05), floor)
    box("back_wall", (24, 0.2, H), (0, WALL_AT[1] + 0.45, H / 2), wall)
    box("ceiling", (24, 30, 0.1), (0, 0, H + 0.05), dark)
    for sx in (-1, 1):
        box("side_wall", (0.2, 30, H), (sx * (HW + 0.1), 0, H / 2), wall)
        for y in (-3.0, 1.0, 5.0):
            box("pilaster", (0.16, 0.5, H), (sx * (HW - 0.08), y, H / 2), oak)
    # the LED wall in its frame
    x, y, z = WALL_AT
    w, h = WALL_DOTS * DOT, WALL_ROWS * ROW_DOTS * DOT
    led = mat_led("led_wall", WALL_ROWS, 3)
    ribbon = mat_led("led_ribbon", 1, 8, strength=1.7)
    led_panel("led_wall", -w / 2, w / 2, 0, WALL_ROWS * ROW_DOTS, DOT, led, loc=(x, y, z))
    box("led_body", (w + 0.20, 0.35, h + 0.20), (x, y + 0.19, z + h / 2), dark, 0.01)
    for k in range(1, WALL_ROWS):
        box("led_seam", (w, 0.012, 0.020), (x, y - 0.004, z + k * ROW_DOTS * DOT), dark)
    for sx in (-1, 1):
        box("led_edge", (0.05, 0.10, h + 0.20), (x + sx * (w / 2 + 0.075), y - 0.02, z + h / 2), alu, 0.004)
    for zz in (z - 0.075, z + h + 0.075):
        box("led_edge_h", (w + 0.20, 0.10, 0.05), (x, y - 0.02, zz), alu, 0.004)
    # a ribbon of the same prices along both side walls
    rd = 0.030
    for sx in (-1, 1):
        led_panel("led_ribbon", -5.4, 5.4, 0, ROW_DOTS, rd, ribbon, loc=(sx * (HW - 0.22), 2.6, 3.4), rot=-sx * math.pi / 2, start=0 if sx > 0 else 500)
        box("ribbon_body", (0.10, 11.0, ROW_DOTS * rd + 0.10), (sx * (HW - 0.165), 2.6, 3.4 + ROW_DOTS * rd / 2), dark, 0.006)
    # rows of trading desks, screens toward the camera, chairs pushed in or left as they stood
    screens = mat_screen()
    M0 = box("mon_body", (0.60, 0.035, 0.36), (0, 0, -50), dark, 0.006)
    S0 = box("mon_screen", (0.575, 0.002, 0.335), (0, 0, -50), screens)
    unit = 1.95
    for r, y in enumerate((-0.6, 2.2, 5.0)):
        for side in (-1, 1):
            n = 3
            x0 = side * 1.15
            xm = x0 + side * n * unit / 2
            box("desk_top", (n * unit, 0.85, 0.035), (xm, y, 0.74), oak, 0.004)
            box("desk_skirt", (n * unit, 0.03, 0.50), (xm, y + 0.38, 0.47), dark, 0.002)
            box("desk_bar", (n * unit - 0.1, 0.04, 0.05), (xm, y + 0.26, 1.12), alu, 0.004)
            for k in range(n + 1):
                box("desk_end", (0.04, 0.80, 0.72), (x0 + side * (k * unit if 0 < k < n else (0.02 if k == 0 else n * unit - 0.02)), y, 0.36), dark, 0.002)
            for k in range(n):
                cx = x0 + side * (k + 0.5) * unit
                box("desk_post", (0.05, 0.04, 0.70), (cx, y + 0.27, 1.10), alu, 0.004)
                for lvl, zz in enumerate((0.98, 1.36)):
                    for m in (-1, 0, 1):
                        rot = math.radians(-m * 13)
                        px, py = cx + m * 0.615, y + 0.20 - abs(m) * 0.06
                        inst(M0, (px, py, zz), (0, 0, rot))
                        inst(S0, (px + 0.0185 * math.sin(rot), py - 0.0185 * math.cos(rot), zz), (0, 0, rot))
                box("keyboard", (0.44, 0.15, 0.02), (cx + rnd.uniform(-0.1, 0.1), y - 0.20, 0.768), dark, 0.004)
                box("notepad", (0.15, 0.21, 0.012), (cx + rnd.choice((-0.5, 0.5)), y - 0.18, 0.764), dp.mat("paper"), 0.001).rotation_euler[2] = rnd.uniform(-0.4, 0.4)
                office_chair(cx + rnd.uniform(-0.25, 0.25), y - 0.78 + rnd.uniform(-0.16, 0.05), rnd.uniform(-35, 35), (fabric, dark))
    for o in (M0, S0):
        bpy.data.objects.remove(o)
    # light: the wall's own glow (a soft lamp in front of it stands in for it), dim cool ceiling light
    L = {}
    L["glow"] = e2f.area_light("wall_glow", (0, y + 3.0, z + h / 2), (0, 0, 0.6), (w, h), 420, (1.0, 0.84, 0.62), col, spread=150).data
    L["top"] = e2f.area_light("trade_top", (0, 1.0, H - 0.3), (0, 1.0, 0), (12, 9), 1150, (0.70, 0.80, 1.0), col).data
    L["front"] = e2f.area_light("trade_front", (-5, -7, 5), (0, 2, 0.8), (3, 2), 420, (0.80, 0.86, 1.0), col).data
    for sx in (-1, 1):
        L["wall_l" if sx < 0 else "wall_r"] = e2f.area_light("wall_wash", (sx * 9.2, 2.0, 7.3), (sx * 9.9, 2.0, 3.0), (0.1, 10), 330, (1.0, 0.80, 0.58), col).data
    return {"col": col, "mats": {"wall": led, "ribbon": ribbon}, "screens": screens, "lights": L}


def key_ticker(T, a, b, speed=1.0, start=0.0):
    for m in T["mats"].values():
        sock = m.node_tree.nodes["scroll"].outputs[0]
        for f, v in ((a, start), (b, start + speed * (b - a))):
            sock.default_value = v
            sock.keyframe_insert("default_value", frame=f)
        linear(m.node_tree)


# ----------------------------------------------------------------------------- FACTORY

BELT_Z, PITCH = 0.80, 0.64
BASE, SHOULDER_Z, L1, L2 = (0.0, 0.62), 1.12, 0.62, 0.62
STATION = (-0.42, 0.0)              # where a housing's pocket stops
POCKET = 0.085                      # the pocket's place on a housing, from its middle
HOUSE_H = 0.105
PART_H = 0.115
BIN_AT, BIN_TILT = (0.86, 0.90, 1.06), 20.0
TOOL = 0.235                        # wrist to finger tips
GRIP = 0.045                        # how far the fingers reach down over a part
WALL_Y = 2.7


def mat_belt():
    mat, nd, bsdf = e2f.material("belt", Roughness=0.62)
    co = e2f.object_coords(nd)
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, s.inputs[0])
    x = nd.math("ADD", s.outputs["X"], value(nd, "belt", 0.0))
    seam = nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", x, 0.32)), 0.035)
    v = nd.new("ShaderNodeCombineXYZ")
    nd.set(v, 0, x)
    nd.set(v, 1, s.outputs["Y"])
    scuff = nd.noise(9.0, 6.0, 0.65, v.outputs[0])
    col = nd.mix(scuff, e2f.gray(0.018), e2f.gray(0.045))
    nd.set(bsdf, "Base Color", nd.mix(seam, col, e2f.gray(0.10)))
    return mat


def tapered(r1, r2, length, n=14):
    """The side of an arm link: a rounded bar from radius r1 at 0 to r2 at `length`, as (x, z) points."""
    pts = []
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n
        pts.append((r1 * math.cos(a), r1 * math.sin(a)))
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        pts.append((length + r2 * math.cos(a), r2 * math.sin(a)))
    return pts


def build_arm(col):
    shell = e2f.mat_paint("arm_shell", (0.60, 0.60, 0.575), rough=0.36, wear=0.12)
    joint = e2f.mat_plain("arm_joint", (0.028, 0.030, 0.034), rough=0.42)
    steel = e2f.mat_metal("arm_steel", (0.50, 0.50, 0.50), rough=0.30, aniso=0.0)
    rubber = e2f.mat_plain("arm_rubber", (0.012, 0.012, 0.013), rough=0.7)
    bx, by = BASE
    box("arm_plinth", (0.42, 0.36, 0.70), (bx, by, 0.35), e2f.mat_paint("plinth", (0.10, 0.11, 0.12), wear=0.25), 0.008)
    cyl("arm_foot", 0.17, 0.05, (bx, by, 0.725), joint, seg=48, bevel=0.006)
    cyl("arm_column", 0.135, 0.18, (bx, by, 0.84), shell, seg=48, bevel=0.012, r2=0.120)
    j1 = emp("arm_j1", (bx, by, SHOULDER_Z))
    cyl("arm_turret", 0.128, 0.09, (0, 0, -0.145), joint, seg=48, bevel=0.008, parent=j1)
    plate_xz("arm_yoke", [(-0.13, -0.10), (0.13, -0.10), (0.105, 0.02), (0.06, 0.085), (-0.06, 0.085), (-0.105, 0.02)], -0.085, 0.085, shell, 0.016, j1)
    cyl("arm_shoulder", 0.082, 0.30, (0, 0, 0), joint, "Y", 48, 0.008, j1)
    j2 = emp("arm_j2", (0, 0, 0), j1)
    for sy in (-1, 1):
        plate_xz("arm_link1", tapered(0.092, 0.070, L1), sy * 0.118 - 0.026, sy * 0.118 + 0.026, shell, 0.010, j2)
    box("arm_link1_web", (L1 - 0.24, 0.19, 0.075), (L1 / 2, 0, 0), shell, 0.012, j2)
    j3 = emp("arm_j3", (L1, 0, 0), j2)
    cyl("arm_elbow", 0.060, 0.31, (0, 0, 0), joint, "Y", 48, 0.008, j3)
    plate_xz("arm_link2", tapered(0.080, 0.046, L2 - 0.03), -0.062, 0.062, shell, 0.018, j3)
    cyl("arm_motor", 0.045, 0.15, (-0.075, 0, 0.055), joint, "X", 32, 0.008, j3)
    hose("arm_hose", [(0.06, 0.02, 0.085), (0.18, 0.05, 0.15), (0.34, 0.04, 0.115), (0.50, 0.02, 0.10), (0.60, 0.0, 0.06)], 0.011, rubber, j3)
    j5 = emp("arm_j5", (L2, 0, 0), j3)
    cyl("arm_wrist", 0.044, 0.15, (0, 0, 0), joint, "Y", 40, 0.006, j5)
    tool = emp("arm_tool", (0, 0, 0), j5)               # turns so that the gripper keeps square to the line
    cyl("tool_neck", 0.034, 0.07, (0, 0, -0.065), steel, seg=32, bevel=0.004, parent=tool)
    box("tool_body", (0.17, 0.075, 0.055), (0, 0, -0.125), joint, 0.006, tool)
    jaws = []
    for sx in (-1, 1):
        j = emp("jaw", (sx * 0.075, 0, 0), tool)
        box("jaw_base", (0.022, 0.05, 0.035), (0, 0, -0.165), steel, 0.003, j)
        box("jaw_finger", (0.013, 0.042, TOOL - 0.165), (sx * 0.003, 0, -(TOOL + 0.165) / 2), steel, 0.002, j)
        jaws.append(j)
    return {"j1": j1, "j2": j2, "j3": j3, "j5": j5, "tool": tool, "jaws": jaws}


def make_part(name, mats, parent=None):
    """The part the arm handles: an amber cast motor block with a steel shaft. Its origin is the middle of its foot."""
    amber, steel, dark = mats
    r = emp(name, (0, 0, 0), parent)
    box("part_block", (0.108, 0.112, 0.066), (0, 0, 0.033), amber, 0.008, r)
    cyl("part_drum", 0.042, 0.034, (0, 0, 0.083), amber, seg=40, bevel=0.004, parent=r)
    cyl("part_shaft", 0.013, 0.018, (0, 0, 0.107), steel, seg=24, parent=r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl("part_bolt", 0.0065, 0.008, (sx * 0.042, sy * 0.044, 0.069), dark, seg=12, parent=r)
    return r


def slots(n):
    """Places in the bin, front row first, in the order they are emptied: (x, y) in the bin's floor."""
    return [(x, y) for y in (0.085, -0.085) for x in (-0.16, 0.0, 0.16)][:n] if n > 4 else [(-0.10, 0.08), (0.10, 0.08), (-0.10, -0.08), (0.10, -0.08)][:n]


def build_factory(day=1, picks=4):
    global COL
    dp.reset_materials()
    COL = col = e2f.collection("factory")
    dp.use_collection(col)
    # ---- the hall
    floor, nd, bs = e2f.material("shop_floor", **{"Specular IOR Level": 0.45})
    co = e2f.object_coords(nd)
    big = nd.noise(0.9, 8.0, 0.62, co)
    nd.set(bs, "Base Color", nd.mix(big, e2f.rgba(0.085, 0.088, 0.090), e2f.rgba(0.17, 0.17, 0.165)))
    nd.set(bs, "Roughness", nd.ramp(nd.noise(1.7, 6.0, 0.6, co), [(0.3, e2f.gray(0.18)), (0.7, e2f.gray(0.42))]))
    wall, nd, bs = e2f.material("shop_wall", Roughness=0.85)
    co = e2f.object_coords(nd)
    brick = nd.new("ShaderNodeTexBrick", inputs={"Scale": 1.0, "Mortar Size": 0.006, "Brick Width": 0.40, "Row Height": 0.20, "Color1": e2f.rgba(0.37, 0.37, 0.355),
                                                 "Color2": e2f.rgba(0.33, 0.33, 0.32), "Mortar": e2f.rgba(0.24, 0.24, 0.235)})
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, s.inputs[0])
    v = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(s.outputs["X"], v.inputs[0])
    nd.l.new(s.outputs["Z"], v.inputs[1])
    nd.l.new(v.outputs[0], brick.inputs["Vector"])
    lower = nd.math("LESS_THAN", s.outputs["Z"], -1.25)          # a darker painted band up to 1.15 m
    nd.set(bs, "Base Color", nd.mix(lower, brick.outputs["Color"], e2f.rgba(0.075, 0.115, 0.135)))
    nd.set(bs, "Normal", nd.bump(nd.math("ADD", nd.math("MULTIPLY", brick.outputs["Fac"], -1.0), nd.math("MULTIPLY", nd.noise(60.0, 4.0, 0.6, co), 0.25)), 0.35, 0.004))
    alu = e2f.mat_metal("shop_alu", (0.50, 0.51, 0.52), rough=0.36, aniso=0.0)
    steel = e2f.mat_metal("shop_steel", (0.40, 0.40, 0.40), rough=0.32, aniso=0.0)
    dark = e2f.mat_plain("shop_dark", (0.028, 0.030, 0.034), rough=0.45)
    frame = e2f.mat_paint("shop_frame", (0.075, 0.110, 0.130), rough=0.42, wear=0.3)
    line_y = e2f.mat_paint("floor_line", (0.55, 0.38, 0.05), rough=0.6, wear=0.6)
    box("floor", (18, 12, 0.1), (0, -1.5, -0.05), floor)
    box("wall", (18, 0.2, 4.8), (0, WALL_Y + 0.1, 2.4), wall)
    for y in (-0.95, 1.75):
        box("floor_line", (18, 0.09, 0.002), (0, y, 0.001), line_y)
    # wall furniture: a steel column, conduit and a cable tray, a closed dock door, racks of empty totes
    for x in (-3.1, 1.95):
        box("col_web", (0.03, 0.26, 4.8), (x, WALL_Y - 0.14, 2.4), frame)
        for dy in (0.0, 0.27):
            box("col_flange", (0.26, 0.022, 4.8), (x, WALL_Y - 0.275 + dy, 2.4), frame, 0.002)
    box("tray", (18, 0.22, 0.012), (0, WALL_Y - 0.16, 2.78), alu)
    for dy in (-0.11, 0.11):
        box("tray_side", (18, 0.006, 0.07), (0, WALL_Y - 0.16 + dy, 2.81), alu)
    for i, r in enumerate((0.016, 0.022, 0.013)):
        hose("cable", [(x, WALL_Y - 0.20 + 0.045 * i + 0.012 * math.sin(x * 1.7 + i), 2.80 + r) for x in np.arange(-9, 9.1, 0.6)], r, dark)
    cyl("conduit", 0.016, 1.55, (1.32, WALL_Y - 0.02, 2.0), alu)
    box("switch_box", (0.24, 0.12, 0.32), (1.32, WALL_Y - 0.06, 1.30), e2f.mat_paint("switch_gray", (0.24, 0.25, 0.25), wear=0.2), 0.006)
    box("switch_lever", (0.03, 0.05, 0.11), (1.32, WALL_Y - 0.14, 1.31), dark, 0.004)
    door = e2f.mat_paint("dock_door", (0.26, 0.28, 0.29), rough=0.5, wear=0.15)
    d0 = box("door_slat", (1.9, 0.05, 0.17), (3.35, WALL_Y - 0.03, 0.09), door, 0.012)
    for i in range(1, 14):
        inst(d0, (3.35, WALL_Y - 0.03, 0.09 + 0.18 * i))
    for sx in (-1, 1):
        box("door_jamb", (0.10, 0.14, 2.62), (3.35 + sx * 1.0, WALL_Y - 0.07, 1.31), dark, 0.004)
    box("door_head", (2.1, 0.30, 0.24), (3.35, WALL_Y - 0.15, 2.66), dark, 0.01)
    tote = e2f.mat_plain("tote", (0.030, 0.075, 0.150), rough=0.5)
    for z in (0.15, 0.85, 1.55, 2.2):
        box("rack_shelf", (1.55, 0.50, 0.04), (-2.10, WALL_Y - 0.36, z), alu, 0.003)
        if z < 2:
            for k in range(3):
                box("rack_tote", (0.42, 0.40, 0.24), (-2.60 + 0.50 * k, WALL_Y - 0.38, z + 0.142), tote, 0.014)
                box("tote_lip", (0.45, 0.43, 0.025), (-2.60 + 0.50 * k, WALL_Y - 0.38, z + 0.255), tote, 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("rack_post", (0.045, 0.045, 2.35), (-2.10 + sx * 0.77, WALL_Y - 0.36 + sy * 0.24, 1.175), frame, 0.003)
    # ---- the conveyor
    belt = mat_belt()
    BL = 13.0
    box("belt", (BL, 0.42, 0.020), (0, 0, BELT_Z - 0.010), belt)
    box("belt_under", (BL, 0.42, 0.010), (0, 0, BELT_Z - 0.125), belt)
    for sy in (-1, 1):
        box("belt_rail", (BL, 0.035, 0.115), (0, sy * 0.235, BELT_Z - 0.070), alu, 0.004)
        box("belt_groove", (BL, 0.004, 0.018), (0, sy * 0.2535, BELT_Z - 0.050), dark)
        box("guide", (BL, 0.012, 0.022), (0, sy * 0.225, BELT_Z + 0.060), steel, 0.004)
    b0 = cyl("roller_end", 0.020, 0.012, (-6.4, -0.257, BELT_Z - 0.092), steel, "Y", 20)
    g0 = box("guide_post", (0.018, 0.012, 0.075), (-6.24, -0.240, BELT_Z + 0.024), steel)
    for i in range(1, 81):
        inst(b0, (-6.4 + 0.16 * i, -0.257, BELT_Z - 0.092))
    for i in range(1, 20):
        inst(g0, (-6.24 + 0.64 * i, -0.240, BELT_Z + 0.024))
    for i in range(9):
        x = -6.2 + 1.55 * i
        for sy in (-1, 1):
            box("belt_leg", (0.055, 0.045, BELT_Z - 0.12), (x, sy * 0.21, (BELT_Z - 0.12) / 2 + 0.01), alu, 0.004)
            cyl("belt_foot", 0.045, 0.02, (x, sy * 0.21, 0.01), dark, seg=24)
        box("belt_cross", (0.045, 0.40, 0.045), (x, 0, 0.24), alu, 0.004)
    # the housings: gray cast trays with a dark circuit module on the left and an open pocket on the right
    house = e2f.mat_paint("housing", (0.22, 0.26, 0.25), rough=0.45, wear=0.15)
    module = e2f.mat_plain("module", (0.020, 0.032, 0.060), rough=0.35)
    amber = e2f.mat_paint("part_amber", (0.72, 0.36, 0.025), rough=0.38, wear=0.10)
    pm = (amber, steel, dark)
    line = emp("line", (STATION[0] - POCKET, STATION[1], BELT_Z))
    px, py, pw = POCKET, 0.0, 0.135
    h0 = HOUSE_H
    protos = [box("house_base", (0.40, 0.27, h0 - 0.03), (0, 0, (h0 - 0.03) / 2), house, 0.012),
              box("house_left", (0.40 / 2 + POCKET - pw / 2, 0.27, 0.036), ((-0.20 + POCKET - pw / 2) / 2, 0, h0 - 0.018), house, 0.0025),
              box("house_right", (0.20 - POCKET - pw / 2, 0.27, 0.036), ((0.20 + POCKET + pw / 2) / 2, 0, h0 - 0.018), house, 0.0025),
              box("house_front", (pw + 0.004, 0.064, 0.036), (px, -0.103, h0 - 0.018), house, 0.0015),
              box("house_rear", (pw + 0.004, 0.064, 0.036), (px, 0.103, h0 - 0.018), house, 0.0015),
              box("house_pocket", (pw, 0.142, 0.002), (px, 0, h0 - 0.029), dark),
              box("house_module", (0.115, 0.17, 0.050), (-0.105, 0, h0 + 0.025), module, 0.006),
              box("house_fin", (0.095, 0.010, 0.012), (-0.105, 0.0, h0 + 0.055), steel, 0.002)]
    proto_part = make_part("part_proto", pm)
    part_kids = list(proto_part.children)
    foot = h0 - 0.028                               # a part stands on the pocket's floor
    for j in range(-9, 14):
        root = emp(f"house_{j}", (j * PITCH, 0, 0), line)
        for p in protos:
            inst(p, p.location, p.rotation_euler, root)
        if j < 0:
            e = emp(f"house_part_{j}", (POCKET, 0, foot), root)
            for p in part_kids:
                inst(p, p.location, p.rotation_euler, e)
    # ---- the parts bin on its stand, tilted toward the camera
    bx, by, bz = BIN_AT
    bin_ = emp("bin", BIN_AT)
    bin_.rotation_euler[0] = math.radians(BIN_TILT)
    blue = e2f.mat_plain("bin_blue", (0.022, 0.085, 0.210), rough=0.42)
    BW, BD, BH, bt = 0.60 if picks > 4 else 0.50, 0.42, 0.15, 0.012
    box("bin_floor", (BW, BD, bt), (0, 0, -bt / 2), blue, 0.003, bin_)
    box("bin_back", (BW, bt, BH + 0.05), (0, BD / 2, (BH + 0.05) / 2 - bt), blue, 0.004, bin_)
    box("bin_front", (BW, bt, 0.070), (0, -BD / 2, 0.035 - bt), blue, 0.004, bin_)
    for sx in (-1, 1):
        o = e2f.prism("bin_side", [(-BD / 2, -bt), (BD / 2, -bt), (BD / 2, BH + 0.038), (-BD / 2, 0.058)], sx * BW / 2 - bt / 2, sx * BW / 2 + bt / 2, col, blue, 0.004)
        o.parent = bin_
    mark = e2f.mat_plain("bin_mark", (0.30, 0.34, 0.38), rough=0.6)
    for sx, sy in slots(picks):                     # the outline of each part's place, so an empty bin reads as empty
        w = 0.066
        for a, b, c, d in ((w * 2, 0.005, 0, w), (w * 2, 0.005, 0, -w), (0.005, w * 2, w, 0), (0.005, w * 2, -w, 0)):
            box("bin_mark", (a, b, 0.0012), (sx + c, sy + d, 0.0008), mark, 0, bin_)
    t = math.radians(BIN_TILT)
    for sx in (-1, 1):
        for yy in (-0.17, 0.17):
            top = bz + yy * math.sin(t) - 0.03
            box("bin_leg", (0.040, 0.040, top), (bx + sx * (BW / 2 - 0.04), by + yy * math.cos(t), top / 2), frame, 0.003)
        o = box("bin_bearer", (0.040, BD, 0.03), (sx * (BW / 2 - 0.04), 0, -bt - 0.015), frame, 0.003, bin_)
    box("bin_brace", (BW - 0.08, 0.03, 0.04), (bx, by - 0.16, 0.42), frame, 0.003)
    # ---- parts the arm will take
    parts = []
    for k in range(picks):
        e = emp(f"part_{k}")
        for p in part_kids:
            inst(p, p.location, p.rotation_euler, e)
        parts.append(e)
    for o in protos + part_kids + [proto_part]:
        bpy.data.objects.remove(o)
    # ---- the stack light on the arm's plinth
    lamps = {}
    ax, ay = BASE[0] - 0.40, BASE[1] + 0.35
    cyl("stack_pole", 0.014, 1.62, (ax, ay, 0.81), alu)
    cyl("stack_base", 0.05, 0.02, (ax, ay, 0.01), dark)
    for i, (nm, c) in enumerate((("green", (0.05, 0.75, 0.22)), ("amber", (1.0, 0.42, 0.03)))):
        m, nd, bs = e2f.material("stack_" + nm, Roughness=0.25, **{"Base Color": e2f.rgba(c[0] * 0.35, c[1] * 0.35, c[2] * 0.35), "Emission Color": e2f.rgba(*c)})
        st = value(nd, "stop", 0.0)
        nd.set(bs, "Emission Strength", nd.math("ADD", 0.02, nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, st) if nm == "green" else st, 0.75)))
        lamps[nm] = m
        cyl("stack_" + nm, 0.034, 0.075, (ax, ay, 1.665 + 0.085 * i), m, seg=32, bevel=0.004)
        cyl("stack_ring", 0.036, 0.010, (ax, ay, 1.7075 + 0.085 * i), dark, seg=32)
    # ---- the wall calendar
    cal = emp("calendar", (-1.02, WALL_Y - 0.002, 1.93))
    paper = dp.mat("paper")
    red = e2f.mat_plain("cal_red", (0.42, 0.030, 0.022), rough=0.6)
    ink = e2f.mat_plain("cal_ink", (0.012, 0.012, 0.014), rough=0.8)
    box("cal_back", (0.46, 0.012, 0.58), (0, -0.006, 0), dp.mat_mottled("cal_card", (0.30, 0.24, 0.16), rough=0.9), 0.002, cal)
    box("cal_pad", (0.43, 0.022, 0.55), (0, -0.022, 0), paper, 0.001, cal)
    box("cal_page", (0.43, 0.001, 0.40), (0, -0.0345, -0.075), paper, 0, cal).rotation_euler[0] = math.radians(-0.6)
    box("cal_head", (0.43, 0.003, 0.145), (0, -0.0350, 0.2025), red, 0, cal)
    for body, size, z, m in (("DAY", 0.125, 0.158, paper), (str(day), 0.40, -0.215, ink)):
        tx = e2f.text("cal_" + body, body, size, (0, -0.0385 if m is paper else -0.0385, z), 0, col, m, extrude=0.0003)
        tx.data.bevel_depth = 0
        tx.parent = cal
    for sx in (-1, 1):
        cyl("cal_ring", 0.010, 0.05, (sx * 0.12, -0.034, 0.285), steel, "Z", 16, parent=cal)
    # ---- light: daylight from high on the camera's left, lamps over the line, a wash for the wall
    L = {}
    L["key"] = e2f.area_light("shop_key", (-3.4, -3.6, 4.2), (0.2, 0.4, 1.0), (2.6, 1.8), 330, (1.0, 0.97, 0.92), col).data
    L["over"] = e2f.area_light("shop_over", (0.6, 0.1, 3.7), (0.3, 0.6, 0.9), (4.5, 0.35), 85, (1.0, 0.95, 0.88), col).data
    L["wall"] = e2f.area_light("shop_wall", (-0.8, 0.9, 4.3), (-0.6, WALL_Y, 1.6), (6.0, 0.3), 95, (1.0, 0.94, 0.86), col).data
    L["rim"] = e2f.area_light("shop_rim", (3.4, 2.1, 3.0), (0.3, 0.4, 1.1), (1.0, 1.0), 70, (0.80, 0.89, 1.0), col).data
    F = {"col": col, "arm": build_arm(col), "parts": parts, "line": line, "bin": bin_, "calendar": cal, "picks": picks, "lights": L,
         "mats": {"belt": belt, "green": lamps["green"], "amber": lamps["amber"], "part": amber}, "foot": foot}
    pose_line(F, 0.0)
    return F


def _slot_world(F, k):
    """The foot of part k in the bin (k None = the middle of the bin)."""
    x, y = slots(F["picks"])[k] if k is not None else (0.0, 0.0)
    t = math.radians(BIN_TILT)
    return Vector((BIN_AT[0] + x, BIN_AT[1] + y * math.cos(t), BIN_AT[2] + y * math.sin(t)))


def _line_state(F, t):
    """The whole machine at `t` cycles: gripper tip (yaw, reach, z), jaw opening 0..1, belt steps, where the parts are."""
    n = F["picks"]
    t = max(0.0, t)
    drop = Vector((STATION[0], STATION[1], BELT_Z + F["foot"]))

    def cyl_(p, up):                                # the finger tips when they hold a part whose foot is at p
        dx, dy = p.x - BASE[0], p.y - BASE[1]
        a = math.atan2(dy, dx)
        if a > math.pi * 0.75:
            a -= 2 * math.pi
        return Vector((a, math.hypot(dx, dy), p.z + 0.066 - GRIP + up))
    HI = 0.34
    c = min(int(t), n)
    u = t - c

    def lerp(p, q, a, b):
        return p.lerp(q, ease((u - a) / (b - a)))
    held, jaw = None, 1.0
    if c < n:
        b_hi, b_lo = cyl_(_slot_world(F, c), HI), cyl_(_slot_world(F, c), 0)
        d_hi, d_lo = cyl_(drop, 0.20), cyl_(drop, 0)
        nxt = cyl_(_slot_world(F, c + 1 if c + 1 < n else None), HI)
        if u < 0.12:
            tip = lerp(b_hi, b_lo, 0.0, 0.12)
        elif u < 0.17:
            tip, jaw = b_lo, 1 - ease((u - 0.12) / 0.045)
        elif u < 0.29:
            tip, jaw, held = lerp(b_lo, b_hi, 0.17, 0.29), 0.0, c
        elif u < 0.52:
            tip, jaw, held = lerp(b_hi, d_hi, 0.27, 0.52), 0.0, c
        elif u < 0.62:
            tip, jaw, held = lerp(d_hi, d_lo, 0.52, 0.62), 0.0, c
        elif u < 0.67:
            tip, jaw = d_lo, ease((u - 0.62) / 0.045)
        elif u < 0.76:
            tip = lerp(d_lo, d_hi, 0.67, 0.76)
        else:
            tip = lerp(d_hi, nxt, 0.74, 1.0)
        step = c + ease((u - 0.72) / 0.24)
        placed = c + (1 if u >= 0.62 else 0)
    else:                                           # the bin is empty: reach in, close on nothing, come up, stand still
        hi, lo = cyl_(_slot_world(F, None), HI), cyl_(_slot_world(F, None), 0.03)
        rest = cyl_(_slot_world(F, None), 0.24)
        if u < 0.22:
            tip = lerp(hi, lo, 0.02, 0.20)
        elif u < 0.40:
            tip, jaw = lo, 1 - 0.8 * ease((u - 0.24) / 0.10)
        else:
            tip, jaw = lerp(lo, rest, 0.42, 0.80), 0.2
        step, placed = n, n
    ps = []
    for k in range(n):
        if held == k:
            a, r, z = tip
            p = Vector((BASE[0] + r * math.cos(a), BASE[1] + r * math.sin(a), z - 0.066 + GRIP))
            rx = BIN_TILT * (1 - ease((u - 0.17) / 0.12))
        elif k < placed:
            p, rx = drop + Vector((-(step - k) * PITCH, 0, 0)), 0.0
        else:
            p, rx = _slot_world(F, k), BIN_TILT
        ps.append((p, rx))
    return tip, jaw, step, ps


def pose_line(F, t, frame=None):
    """Set (and key, if a frame is given) the arm, belt and parts at `t` cycles."""
    tip, jaw, step, ps = _line_state(F, t)
    A = F["arm"]

    def put(o, path, val, i=-1):
        if i >= 0:
            getattr(o, path)[i] = val
        else:
            setattr(o, path, val)
        if frame is not None:
            o.keyframe_insert(path, index=i, frame=frame)
    yaw, r, z = tip
    h = z + TOOL - SHOULDER_Z
    d = min(math.hypot(r, h), L1 + L2 - 0.001)
    lift = math.atan2(h, r)
    e1 = lift + math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
    bend = math.pi - math.acos((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2))
    put(A["j1"], "rotation_euler", yaw, 2)
    put(A["j2"], "rotation_euler", -e1, 1)
    put(A["j3"], "rotation_euler", bend, 1)
    put(A["j5"], "rotation_euler", e1 - bend, 1)
    put(A["tool"], "rotation_euler", -yaw, 2)
    for sx, j in zip((-1, 1), A["jaws"]):
        put(j, "location", sx * (0.0545 + 0.022 * jaw), 0)
    put(F["line"], "location", STATION[0] - POCKET - step * PITCH, 0)
    for e, (p, rx) in zip(F["parts"], ps):
        put(e, "location", p)
        put(e, "rotation_euler", math.radians(rx), 0)
    sock = F["mats"]["belt"].node_tree.nodes["belt"].outputs[0]
    sock.default_value = step * PITCH
    stop = 1.0 if t >= F["picks"] + 0.79 else 0.0
    socks = [F["mats"][k].node_tree.nodes["stop"].outputs[0] for k in ("green", "amber")]
    for s in socks:
        s.default_value = stop
    if frame is not None:
        sock.keyframe_insert("default_value", frame=frame)
        for s in socks:
            s.keyframe_insert("default_value", frame=frame)


def key_line(F, a, cycle=38):
    n = F["picks"]
    last = a + math.ceil((n + 0.8) * cycle)
    for f in range(a, last + 1):
        pose_line(F, (f - a) / cycle, f)
    A = F["arm"]
    for o in [A[k] for k in ("j1", "j2", "j3", "j5", "tool")] + A["jaws"] + F["parts"] + [F["line"]] + [F["mats"][k].node_tree for k in ("belt", "green", "amber")]:
        linear(o)
    r = lambda c: a + round(c * cycle)  # noqa: E731
    return {"picked": [r(k + 0.17) for k in range(n)], "placed": [r(k + 0.62) for k in range(n)], "empty": r(n - 1 + 0.29), "dip": r(n + 0.2), "stop": last}


# ----------------------------------------------------------------------------- light, cameras, stills

WORLDS = {"ARRIVALS": ((0.80, 0.87, 0.97), 0.30), "TICKER": ((0.30, 0.38, 0.55), 0.035), "FACTORY": ((0.82, 0.87, 0.95), 0.16)}


def room_world(scene, state):
    return e2f.world(scene, *WORLDS[state])


def build_boards(state="ARRIVALS", **opts):
    return {"ARRIVALS": build_arrivals, "TICKER": build_ticker, "FACTORY": build_factory}[state](**opts)


def camera(name, target, az, dist, height, lens=40, fstop=None, shift=0.0):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8)
    rig.cam.data.clip_start = 0.05
    rig.cam.data.clip_end = 80
    rig.cam.data.dof.use_dof = fstop is not None
    rig.cam.data.shift_y = shift
    rig.pose(0, target, az, dist, height)
    return rig


BX, BY, BZ = BOARD_AT
VIEWS = {
    # state: [(name, target, az, dist, height, lens, fstop, shift, the movement shown at this still)]
    "ARRIVALS": [
        ("wide", (0.0, 0.0, 2.95), 97, 7.4, -1.15, 36, 2.8, 0.0, None),
        ("board", (0.0, 0.0, 3.0), 84, 5.0, -0.75, 40, 2.8, 0.0, None),
        ("rows", (0.75, 0.0, 2.95), 118, 2.7, -0.45, 45, 2.0, 0.0, "flip"),
    ],
    "TICKER": [
        ("wide", (0.0, 9.0, 3.05), 90, 16.5, 0.10, 34, None, 0.0, None),
        ("wall", (0.8, 9.0, 3.3), 112, 10.5, -0.9, 34, 4.0, -0.02, 60),
        ("floor", (-1.6, 5.0, 2.35), 66, 11.0, 0.75, 30, 4.0, 0.0, 120),
    ],
    "FACTORY": [
        ("wide", (0.0, 0.4, 1.34), 90, 4.9, 0.50, 40, 4.0, 0.0, 1.40),
        ("bin", (0.42, 0.55, 1.22), 101, 3.0, 0.70, 42, 4.0, 0.0, 2.24),
        ("calendar", (-0.72, WALL_Y, 1.62), 97, 3.6, 0.15, 40, 4.0, 0.0, 1.57),
        ("empty", (0.25, 0.6, 1.28), 82, 3.5, 0.85, 36, 4.0, 0.0, 4.8),
    ],
}

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "ARRIVALS"
    MOTION = argv[argv.index("--motion") + 1] if "--motion" in argv else None
    views = VIEWS[STATE]
    scene = e2f.reset(frames=300 if MOTION else len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    room_world(scene, STATE)
    S = build_boards(STATE)
    if MOTION:
        name, target, az, dist, height, lens, fstop, shift, _ = next(v for v in views if v[0] == MOTION)
        e2f.cut_to(scene, camera("cam_" + name, target, az, dist, height, lens, fstop, shift), 0)
        if STATE == "ARRIVALS":
            print("REST", key_wave(S, 10))
        elif STATE == "TICKER":
            key_ticker(S, 0, 300)
        else:
            print("LINE", key_line(S, 10))
    else:
        for i, (name, target, az, dist, height, lens, fstop, shift, pose) in enumerate(views):
            e2f.cut_to(scene, camera("cam_" + name, target, az, dist, height, lens, fstop, shift), i)
            if STATE == "FACTORY":
                pose_line(S, pose, i)
            elif STATE == "TICKER":
                for m in S["mats"].values():
                    e2f.key_socket(m.node_tree.nodes["scroll"].outputs[0], i, float(pose or 0))
            elif pose == "flip":                    # one row caught in the middle of its flaps
                for k in range(7):
                    c, e = S["cells"][(3, 12 + k)], "ON TIME"[k]
                    if e != " ":
                        set_cell(c, e, e, 0, i - 1)
                        set_cell(c, "KRBUSEF"[k], e, (180, 180, 0, 150, 100, 60, 25)[k], i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], "objects", len(bpy.data.objects))
