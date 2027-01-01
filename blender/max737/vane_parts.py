"""737 MAX, vane.py's parts: the vane itself (meshes in millimeters, scaled to meters), its materials, the nose skin.
Used through vane.py (read its docstring). Vane frame: +Z out of the skin, +X forward, the fin trails toward -X."""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq  # noqa: E402,F401  (import path)
import e2f  # noqa: E402

MM = 0.001


# ----------------------------------------------------------------------------- mesh helpers (mm in, meters out)

def obj_from_bm(name, bm, col=None, mats=(), smooth=35, bevel=0.0, seg=2, scale=MM, parent=None, normals=True):
    if normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if scale != 1:
        bmesh.ops.scale(bm, vec=(scale,) * 3, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(name, me)
    e2f.link(o, col)
    if bevel:
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width, md.segments, md.limit_method, md.angle_limit = bevel * scale, seg, "ANGLE", math.radians(35)
        md.harden_normals = True
    if parent is not None:
        o.parent = parent
    return o


def turned(profile, seg=96, mats=None):
    """A closed or axis-to-axis profile [(r, z)] revolved about Z; mats[i] = slot of the band i..i+1."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for i in range(len(profile) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(seg):
            j = (k + 1) % seg
            if len(a) == 1 and len(b) == 1:
                continue
            f = bm.faces.new((a[0], b[k], b[j]) if len(a) == 1 else (a[k], b[0], a[j]) if len(b) == 1 else (a[k], b[k], b[j], a[j]))
            f.material_index = mats[i] if mats else 0
    return bm


def cut(o, cutter):
    """Boolean difference, applied; the cutter is removed."""
    md = o.modifiers.new("cut", "BOOLEAN")
    md.operation, md.solver, md.object = "DIFFERENCE", "EXACT", cutter
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.remove(md)
    o.data = me
    bpy.data.objects.remove(cutter)
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35))


# ----------------------------------------------------------------------------- materials

def value(nd, name, v=0.0):
    n = nd.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def mat_fin(name, gold=1.0):
    """Anodized metal, finely brushed along the chord; Value node "gold" goes from bare to gold."""
    m, nd, b = e2f.material(name, Metallic=1.0)
    g = value(nd, "gold", gold)
    co = e2f.object_coords(nd)
    mp = nd.new("ShaderNodeMapping", inputs={"Scale": (40.0, 900.0, 900.0)})
    nd.l.new(co, mp.inputs["Vector"])
    brush = nd.noise(1.0, 3.0, 0.6, mp.outputs[0])
    blotch = nd.noise(28.0, 6.0, 0.62, co)
    bare = nd.mix(blotch, (0.50, 0.50, 0.51, 1), (0.66, 0.66, 0.66, 1))
    gld = nd.mix(blotch, (0.74, 0.40, 0.085, 1), (0.92, 0.56, 0.16, 1))
    nd.set(b, "Base Color", nd.mix(g, bare, gld))
    r = nd.math("ADD", nd.math("MULTIPLY", blotch, 0.20), nd.math("MULTIPLY", brush, 0.12))
    nd.set(b, "Roughness", nd.math("ADD", r, 0.16))
    nd.set(b, "Normal", nd.bump(brush, 0.10, 0.0001))
    return m


def mat_alu(name="vane_alu", tone=0.46, rough=0.30, turned_=True):
    m, nd, b = e2f.material(name, Metallic=1.0)
    co = e2f.object_coords(nd)
    n = nd.noise(60.0, 6.0, 0.65, co)
    nd.set(b, "Base Color", nd.mix(n, e2f.gray(tone * 0.80), e2f.gray(tone * 1.15)))
    nd.set(b, "Roughness", nd.math("ADD", rough - 0.08, nd.math("MULTIPLY", n, 0.20)))
    if turned_:
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(co, sep.inputs[0])
        rad = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", sep.outputs[0], sep.outputs[0]), nd.math("MULTIPLY", sep.outputs[1], sep.outputs[1])))
        cb = nd.new("ShaderNodeCombineXYZ")
        nd.l.new(nd.math("MULTIPLY", rad, 2600.0), cb.inputs[0])
        nd.set(b, "Normal", nd.bump(nd.noise(1.0, 2.0, 0.5, cb.outputs[0]), 0.10, 0.0001))
        nd.set(b, "Anisotropic", 0.4)
        nd.set(b, "Tangent", e2f.radial_tangent(nd, "Z"))
    return m


def get(name, fn, *a, **k):
    return bpy.data.materials.get(name) or fn(name, *a, **k)


def mat_dark(name="vane_gap"):
    return e2f.mat_plain(name, (0.012, 0.012, 0.013), rough=0.7)


# seams and rivet rows in the vane's frame, meters: ("x", at, from, to) runs along y at x = at
SEAMS = [("x", -0.128, -9, 9), ("x", 0.42, -9, 9), ("x", -0.95, -9, 9), ("y", -0.098, -0.95, 0.42), ("y", 0.30, -0.95, 0.42)]


def _smooth(nd, v, a, c):
    """1 below a, 0 above c."""
    n = nd.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP", inputs={"From Min": a, "From Max": c, "To Min": 1.0, "To Max": 0.0})
    nd.l.new(v, n.inputs["Value"])
    return n.outputs[0]


def _seam_masks(nd, ax, seams):
    """(gap of the seams, rings round the rivets, rivet heads) for the seams, in the coordinates ax["x"], ax["y"]."""
    M = nd.math
    gap, ring, head = None, None, None
    for axis, at, lo, hi in seams:
        other = "y" if axis == "x" else "x"
        u, v = M("SUBTRACT", ax[axis], at), ax[other]
        inside = M("MULTIPLY", M("GREATER_THAN", v, lo), M("LESS_THAN", v, hi))
        g = M("MULTIPLY", _smooth(nd, M("ABSOLUTE", u), 0.0005, 0.0011), inside)
        gap = g if gap is None else M("MAXIMUM", gap, g)
        p = 0.0254
        du = M("SUBTRACT", M("ABSOLUTE", u), 0.0145)
        dv = M("MULTIPLY", M("SUBTRACT", M("FRACT", M("DIVIDE", v, p)), 0.5), p)
        d = M("SQRT", M("ADD", M("MULTIPLY", du, du), M("MULTIPLY", dv, dv)))
        rg = M("MULTIPLY", _smooth(nd, M("ABSOLUTE", M("SUBTRACT", d, 0.0029)), 0.00012, 0.00045), inside)
        hd = M("MULTIPLY", _smooth(nd, d, 0.0008, 0.0030), inside)
        ring = rg if ring is None else M("MAXIMUM", ring, rg)
        head = hd if head is None else M("MAXIMUM", head, hd)
    return gap, ring, head


def mat_skin(name, frame_obj, seams=SEAMS, tone=0.74):
    """White aircraft paint: clear coat, orange peel, panel seams, flush rivets, a little grime blown aft.
    Coordinates are those of `frame_obj` (the vane's root)."""
    m, nd, b = e2f.material(name, Roughness=0.34, **{"Coat Weight": 0.6, "Coat Roughness": 0.07})
    tc = nd.new("ShaderNodeTexCoord", object=frame_obj)
    co = tc.outputs["Object"]
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    ax = {"x": sep.outputs[0], "y": sep.outputs[1]}
    M = nd.math

    gap, ring, head = _seam_masks(nd, ax, seams)
    mp = nd.new("ShaderNodeMapping", inputs={"Scale": (5.0, 70.0, 5.0)})
    nd.l.new(co, mp.inputs["Vector"])
    streak = nd.ramp(nd.noise(1.0, 6.0, 0.6, mp.outputs[0]), [(0.48, e2f.gray(0)), (0.80, e2f.gray(1))])
    dust = nd.noise(9.0, 8.0, 0.65, co)
    c = nd.mix(M("MULTIPLY", streak, 0.34), (tone, tone, tone * 0.985, 1), (0.42, 0.40, 0.37, 1))
    c = nd.mix(M("MULTIPLY", dust, 0.10), c, (0.50, 0.49, 0.47, 1))
    c = nd.mix(M("MULTIPLY", ring, 0.45), c, (0.16, 0.15, 0.14, 1))
    c = nd.mix(M("MULTIPLY", gap, 0.88), c, (0.05, 0.048, 0.045, 1))
    nd.set(b, "Base Color", c)
    nd.set(b, "Roughness", M("ADD", 0.28, M("MULTIPLY", dust, 0.16)))
    peel = nd.noise(330.0, 2.0, 0.5, co)
    h = M("SUBTRACT", M("ADD", M("MULTIPLY", peel, 0.14), M("MULTIPLY", head, 0.20)), M("ADD", gap, M("MULTIPLY", ring, 0.45)))
    nrm = nd.bump(h, 0.55, 0.0009)
    nd.set(b, "Normal", nrm)
    nd.set(b, "Coat Normal", nrm)
    return m


# ----------------------------------------------------------------------------- the vane

def fin_bm():
    """The swept wedge blade: sharp-ish round nose, blunt tail, thinner toward the tip (mm)."""
    bm = bmesh.new()
    rows = []
    N = 14
    for i in range(N + 1):
        t = i / N
        z = 6.0 + 56.0 * t
        le = 13.0 - 77.0 * (t ** 0.92)
        te = -36.0 - 56.0 * (t ** 1.12)
        k = 1.0 - 0.55 * t
        if i == N:
            le, te = le - 3.0, te + 2.0
        a, c = 1.1 * k, 3.5 * k                       # half thickness behind the nose radius, at the tail
        L = le - te
        pts = [(le, 0.0), (le - 0.35 * k, 0.62 * a), (le - 1.3 * k, a), (le - 0.35 * L, a + (c - a) * 0.45), (te + 0.18 * L, c), (te, c * 0.86)]
        sec = pts + [(x, -y) for x, y in reversed(pts[1:])]
        rows.append([bm.verts.new((x, y, z)) for x, y in sec])
    n = len(rows[0])
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(n):
            j2 = (j + 1) % n
            bm.faces.new((r0[j], r0[j2], r1[j2], r1[j]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    return bm


def screw(name, col, parent, loc, yaw, mats, r=3.5):
    """A countersunk cross-recess screw, its head flush at z = loc.z (mm). Returns the object (turn it about Z)."""
    bm = turned([(0, 0.0), (r - 0.35, 0.0), (r, -0.25), (r * 0.55, -2.6), (0, -2.6)], 40)
    o = obj_from_bm(name, bm, col, (mats["steel"], mats["dark"]), scale=1)
    cb = bmesh.new()
    for s in ((4.3, 0.95, 3.4), (0.95, 4.3, 3.4)):
        g = bmesh.ops.create_cube(cb, size=1.0)
        for v in g["verts"]:
            taper = 1.0 if v.co.z > 0 else 0.55
            v.co = Vector((v.co.x * s[0] * taper, v.co.y * s[1] * taper, v.co.z * s[2]))
        cu = obj_from_bm(name + "_c", cb, col, (mats["dark"],), scale=1)
        cut(o, cu)
        cb = bmesh.new()
    cb.free()
    o.data.transform(Matrix.Scale(MM, 4))
    o.parent = parent
    o.location = Vector(loc) * MM
    o.rotation_euler = (0, 0, yaw)
    return o


SCREWS = 8
SCREW_R = 45.5
PLATE_R = 55.0
PLATE_H = 2.6


def vane_mats():
    return {"steel": get("vane_steel", mat_alu, 0.40, 0.26, False), "dark": get("vane_gap", mat_dark),
            "alu": get("vane_alu", mat_alu, 0.42, 0.34), "hub": get("vane_hub", mat_alu, 0.55, 0.24),
            "rim": bpy.data.materials.get("vane_rim") or e2f.mat_plain("vane_rim", (0.66, 0.66, 0.65), rough=0.35)}


def plate(name, col, parent, mats):
    """The round mount: painted edge, bare turned face, eight countersunk holes, a groove round the turning hub."""
    R, H = PLATE_R, PLATE_H
    prof = [(25.2, -6.0), (R, -6.0), (R, H - 1.0), (R - 0.35, H - 0.3), (R - 1.1, H), (30.5, H), (29.8, H - 0.5), (26.0, H - 0.5), (25.2, H - 1.0), (25.2, -6.0)]
    o = obj_from_bm(name, turned(prof, 160, [1, 1, 1, 1, 0, 0, 0, 0, 2]), col, (mats["alu"], mats["rim"], mats["dark"]), scale=1)
    cb = bmesh.new()
    for k in range(SCREWS):
        a = 2 * math.pi * (k + 0.5) / SCREWS
        geo = bmesh.ops.create_cone(cb, cap_ends=True, segments=40, radius1=1.9, radius2=4.05, depth=3.6)
        bmesh.ops.translate(cb, verts=geo["verts"], vec=(SCREW_R * math.cos(a), SCREW_R * math.sin(a), H - 1.55))
    cut(o, obj_from_bm(name + "_holes", cb, col, (mats["steel"],), scale=1))
    o.data.transform(Matrix.Scale(MM, 4))
    o.parent = parent
    return o


def vane_body(name, col, gold=1.0, plate_on=True):
    """root -> plate, screws, collar; root -> fin empty -> hub, blade."""
    mats = vane_mats()
    root = e2f.empty(name, col=col)
    fin = e2f.empty(name + "_fin", col=col)
    fin.parent = root
    mf = mat_fin(name + "_finmat", gold)
    out = {"root": root, "fin": fin, "col": col, "mats": dict(mats, fin=mf), "screws": [], "name": name}
    if plate_on:
        out["plate"] = plate(name + "_plate", col, root, mats)
        for k in range(SCREWS):
            a = 2 * math.pi * (k + 0.5) / SCREWS
            out["screws"].append(screw(f"{name}_screw{k}", col, root, (SCREW_R * math.cos(a), SCREW_R * math.sin(a), PLATE_H - 0.15), 0.7 * k + 0.3, mats))
    hub = [(0, -4.0), (24.6, -4.0), (24.6, 2.4), (24.0, 3.2), (17.5, 3.9), (16.0, 4.6), (14.6, 7.0), (13.2, 8.4), (11.0, 9.2), (0, 9.8)]
    out["hub"] = obj_from_bm(name + "_hub", turned(hub, 128), col, (mats["hub"],), parent=fin, smooth=28)
    out["blade"] = obj_from_bm(name + "_blade", fin_bm(), col, (mf,), smooth=32, bevel=0.5, seg=3, parent=fin)
    return out


def pitot(name, col, parent, at, mats, rot=0.0):
    """An L-shaped pitot probe: a flat base, a swept mast, the tube pointing forward (+X). `at` mm in the vane frame."""
    root = e2f.empty(name, col=col)
    root.parent = parent
    root.location = Vector(at) * MM
    root.rotation_euler = (0, 0, rot)
    bm = bmesh.new()                                 # base: a rounded oblong
    pts = []
    for k in range(48):
        a = 2 * math.pi * k / 48
        pts.append((math.cos(a) * 20 + (28 if math.cos(a) >= 0 else -28), math.sin(a) * 20))
    lo = [bm.verts.new((x, y, -3)) for x, y in pts]
    hi = [bm.verts.new((x, y, 2.2)) for x, y in pts]
    bm.faces.new(lo), bm.faces.new(hi)
    for i in range(48):
        bm.faces.new((lo[i], lo[(i + 1) % 48], hi[(i + 1) % 48], hi[i]))
    obj_from_bm(name + "_base", bm, col, (mats["alu"],), bevel=0.6, parent=root)
    bm = bmesh.new()                                 # mast: lens-shaped sections, swept forward as it rises
    rows = []
    for i in range(9):
        t = i / 8
        z, x0, L, w = 1 + 92 * t, -16 + 34 * t, 50 - 22 * t, 7.5 - 2.5 * t
        rows.append([bm.verts.new((x0 + L / 2 * math.cos(2 * math.pi * k / 20), w * math.sin(2 * math.pi * k / 20), z)) for k in range(20)])
    for a, b in zip(rows, rows[1:]):
        for k in range(20):
            bm.faces.new((a[k], a[(k + 1) % 20], b[(k + 1) % 20], b[k]))
    bm.faces.new(rows[0]), bm.faces.new(rows[-1])
    obj_from_bm(name + "_mast", bm, col, (mats["alu"],), smooth=50, parent=root)
    tube = [(0, -34), (4, -33), (8.2, -26), (9.5, -10), (9.5, 70), (8.0, 118), (6.6, 150), (5.8, 152), (4.0, 152), (3.4, 150), (3.4, 120), (0, 120)]
    o = obj_from_bm(name + "_tube", turned(tube, 40, [0] * 9 + [1, 1]), col, (mats["hub"], mats["dark"]), parent=root)
    o.rotation_euler = (0, math.radians(90), 0)
    o.location = (0.0, 0, 0.095)
    return root


# ----------------------------------------------------------------------------- the stand-in nose

def nose_r(x):
    """Radius of the stand-in nose at x (vane at x = 0, tip at x = 1.7)."""
    if x <= -3.5:
        return 1.88
    return 1.88 * max(0.0, 1.0 - ((x + 3.5) / 5.2) ** 2.2) ** 0.6


def nose_frame():
    """Matrix of the left vane's seat on the stand-in nose: +Z out of the skin, +X forward."""
    e = 1e-3
    slope = (nose_r(e) - nose_r(-e)) / (2 * e)
    fwd = Vector((1, slope, 0)).normalized()
    out = Vector((-slope, 1, 0)).normalized()
    y = out.cross(fwd)
    m = Matrix((fwd, y, out)).transposed().to_4x4()
    m.translation = Vector((0, nose_r(0), 0))
    return m


def nose_mesh(name, col, mat, x0=-7.0, x1=1.6999, a0=0, a1=360, nx=150, na=220):
    bm = bmesh.new()
    rows = []
    full = a1 - a0 >= 360
    for i in range(nx + 1):
        t = i / nx
        x = x1 - (x1 - x0) * t ** 1.6
        r = nose_r(x)
        rows.append([bm.verts.new((x, r * math.cos(a), r * math.sin(a))) for a in (math.radians(a0 + (a1 - a0) * k / na) for k in range(na if full else na + 1))])
    for a, b in zip(rows, rows[1:]):
        n = len(a)
        for k in range(n if full else n - 1):
            bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]))
    return obj_from_bm(name, bm, col, (mat,), smooth=60, scale=1)


# ----------------------------------------------------------------------------- sky and sea in the world shader

def air_world(scene, sun=(0.55, 0.55, 0.45), sun_power=4.6, horizon=-0.02, strength=1.1):
    """Morning sky over a calm sea seen from altitude, all in the world shader (nothing to render), and a sun lamp."""
    w = bpy.data.worlds.new("vane_air")
    w.use_nodes = True
    scene.world = w
    nd = e2f.Nodes(w.node_tree)
    M = nd.math
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["Generated"], sep.inputs[0])
    z = M("SUBTRACT", sep.outputs[2], horizon)
    sky = nd.ramp(M("MULTIPLY", z, 1.0, True), [(0.0, (0.80, 0.66, 0.52)), (0.05, (0.62, 0.66, 0.70)), (0.16, (0.33, 0.50, 0.72)), (0.45, (0.12, 0.27, 0.55)), (1.0, (0.045, 0.13, 0.36))])
    mp = nd.new("ShaderNodeMapping", inputs={"Scale": (2.2, 2.2, 11.0)})
    nd.l.new(tc.outputs["Generated"], mp.inputs["Vector"])
    cl = nd.ramp(nd.noise(1.3, 9.0, 0.58, mp.outputs[0]), [(0.50, e2f.gray(0)), (0.72, e2f.gray(1))])
    band = M("MULTIPLY", M("MULTIPLY", z, 14.0, True), M("SUBTRACT", 1.0, M("MULTIPLY", z, 2.4, True)))
    sky = nd.mix(M("MULTIPLY", M("MULTIPLY", cl, band), 0.75), sky, (0.92, 0.84, 0.78, 1))
    dn = M("MULTIPLY", M("MULTIPLY", z, -1.0), 1.0, True)
    sea = nd.ramp(dn, [(0.0, (0.62, 0.58, 0.54)), (0.04, (0.30, 0.40, 0.50)), (0.16, (0.075, 0.155, 0.25)), (0.6, (0.018, 0.055, 0.11)), (1.0, (0.010, 0.035, 0.08))])
    dv = nd.new("ShaderNodeVectorMath", operation="DIVIDE")         # the flat sea in perspective
    nd.l.new(tc.outputs["Generated"], dv.inputs[0])
    zz = M("MINIMUM", z, -0.01)
    cb = nd.new("ShaderNodeCombineXYZ")
    for i in range(3):
        nd.l.new(zz, cb.inputs[i])
    nd.l.new(cb.outputs[0], dv.inputs[1])
    wv = nd.ramp(nd.noise(95.0, 12.0, 0.78, dv.outputs[0]), [(0.40, e2f.gray(0)), (0.80, e2f.gray(1))])
    sea = nd.mix(M("MULTIPLY", wv, 0.15), sea, (0.34, 0.42, 0.50, 1))
    nd.set(bg, "Color", nd.mix(M("GREATER_THAN", z, 0.0), sea, sky))
    nd.set(bg, "Strength", strength)
    li = bpy.data.lights.new("vane_sun", "SUN")
    li.energy, li.color, li.angle = sun_power, (1.0, 0.90, 0.76), math.radians(0.8)
    o = e2f.link(bpy.data.objects.new("vane_sun", li))
    o.rotation_euler = Vector(sun).to_track_quat("Z", "Y").to_euler()
    return {"world": w, "sun": o}


# ----------------------------------------------------------------------------- detail added to another set's skin

def add_detail(mat, frame_obj, seams, reach=0.62, paint=None):
    """Work the macro skin detail (orange peel, seams, rivets) into an existing painted material, only within `reach`
    meters of `frame_obj` (a vane's root), fading out toward the rim. The material keeps its own colors."""
    nd = e2f.Nodes(mat.node_tree)
    M = nd.math
    b = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    tc = nd.new("ShaderNodeTexCoord", object=frame_obj)
    co = tc.outputs["Object"]
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    ax = {"x": sep.outputs[0], "y": sep.outputs[1]}
    gap, ring, head = _seam_masks(nd, ax, seams)
    ln = nd.new("ShaderNodeVectorMath", operation="LENGTH")
    nd.l.new(co, ln.inputs[0])
    near = _smooth(nd, ln.outputs["Value"], reach * 0.55, reach)
    gap, ring, head = (M("MULTIPLY", k, near) for k in (gap, ring, head))
    peel = M("MULTIPLY", nd.noise(330.0, 2.0, 0.5, co), near)
    h = M("SUBTRACT", M("ADD", M("MULTIPLY", peel, 0.14), M("MULTIPLY", head, 0.20)), M("ADD", gap, M("MULTIPLY", ring, 0.45)))
    bc = b.inputs["Base Color"]
    old = bc.links[0].from_socket if bc.links else tuple(bc.default_value)
    if paint:                                        # close up, paint over the set's own coarse seams
        far = nd.new("ShaderNodeCameraData").outputs["View Distance"]
        old = nd.mix(M("MULTIPLY", near, _smooth(nd, far, 1.2, 3.5)), old, (*paint, 1))
    c = nd.mix(M("MULTIPLY", ring, 0.45), old, (0.16, 0.15, 0.14, 1))
    nd.set(b, "Base Color", nd.mix(M("MULTIPLY", gap, 0.85), c, (0.05, 0.048, 0.045, 1)))
    for s in ("Normal", "Coat Normal"):
        sk = b.inputs[s]
        nrm = nd.bump(h, 0.55, 0.0009, sk.links[0].from_socket if sk.links else None)
        nd.set(b, s, nrm)


def punch_hole(mat, frame_obj, r=0.049):
    """A round hole in a skin at `frame_obj`, cut by the material (what is behind it shows)."""
    nd = e2f.Nodes(mat.node_tree)
    M = nd.math
    tc = nd.new("ShaderNodeTexCoord", object=frame_obj)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["Object"], sep.inputs[0])
    d = M("SQRT", M("ADD", M("MULTIPLY", sep.outputs[0], sep.outputs[0]), M("MULTIPLY", sep.outputs[1], sep.outputs[1])))
    hole = M("MULTIPLY", M("LESS_THAN", d, r), M("LESS_THAN", M("ABSOLUTE", sep.outputs[2]), 0.08))
    _see_through(nd, hole)


def _see_through(nd, clear):
    """Make the material transparent where `clear` is 1."""
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    mx = nd.new("ShaderNodeMixShader")
    tr = nd.new("ShaderNodeBsdfTransparent")
    nd.l.new(clear, mx.inputs[0])
    nd.l.new(src, mx.inputs[1])
    nd.l.new(tr.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])


# ----------------------------------------------------------------------------- flat marks

def mark_mat(name, color, on=0.0, grow=1.0, dash=0.0, strength=0.6, pulse=None, run=0.0, fade=0.0):
    """A flat self-lit line or plate. Value nodes: "on" 0..1 (opacity), "grow" 0..1 (drawn so far, along the mesh's
    "s" attribute), "red" and "gray" 0..1 (color). dash = dashes along the whole line; run: the dashes run with the
    Value node "phase"; pulse=(t_box, color2): a bright spot at the Value node "t", color2 after t_box."""
    import words
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nd = e2f.Nodes(m.node_tree)
    M = nd.math
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    vo, vg, vr, vy = value(nd, "on", on), value(nd, "grow", grow), value(nd, "red", 0.0), value(nd, "gray", 0.0)
    s = nd.new("ShaderNodeAttribute", attribute_name="s").outputs["Fac"]
    a = M("MULTIPLY", vo, M("LESS_THAN", s, vg))
    if dash:
        f = M("MULTIPLY", s, float(dash))
        if run:
            f = M("SUBTRACT", M("ADD", f, M("MULTIPLY", nd.new("ShaderNodeObjectInfo").outputs["Random"], 3.0)), value(nd, "phase", 0.0))
        a = M("MULTIPLY", a, M("LESS_THAN", M("FRACT", f), run or 0.58))
    if fade:
        e = M("MINIMUM", M("DIVIDE", s, fade), M("DIVIDE", M("SUBTRACT", 1.0, s), fade))
        a = M("MULTIPLY", a, M("MINIMUM", e, 1.0, True))
    c = nd.mix(vr, (*color, 1), (*words.RED, 1))
    st = strength
    if pulse:
        tb, c2 = pulse
        t = value(nd, "t", 0.0)
        c = nd.mix(M("GREATER_THAN", s, tb), c, (*c2, 1))
        d = M("DIVIDE", M("SUBTRACT", s, t), 0.020)
        spot = M("EXPONENT", M("MULTIPLY", M("MULTIPLY", d, d), -1.0))
        behind = M("MULTIPLY", M("LESS_THAN", s, t), 0.42)
        lit = M("MAXIMUM", M("MAXIMUM", spot, behind), 0.10)
        st = M("ADD", M("MULTIPLY", lit, strength * 1.25), M("MULTIPLY", spot, 2.2))
        c = nd.mix(M("MULTIPLY", M("POWER", spot, 3.0), 0.75), c, (1.0, 0.93, 0.80, 1))
        a = M("MULTIPLY", a, M("ADD", M("MULTIPLY", lit, 1.6), 0.10), True)
    c = nd.mix(vy, c, (*words.GRAY, 1))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", c)
    nd.set(em, "Strength", st)
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    _see_through(nd, M("SUBTRACT", 1.0, a))
    return m


def mark_obj(o):
    import seq as sq
    sq.camera_only(o)
    return o


def tube_line(name, pts, r, col, mat, parent=None, closed=False, seg=8):
    """A tube along points (meters) with the vertex attribute "s" = 0..1 along its length."""
    pts = [Vector(p) for p in pts]
    if closed:
        pts = pts + [pts[0]]
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + (b - a).length)
    bm = bmesh.new()
    lay = bm.verts.layers.float.new("s")
    rows, up = [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if up is None:
            up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized()
        w = t.cross(up)
        row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v = bm.verts.new(p + (up * math.cos(a) + w * math.sin(a)) * r)
            v[lay] = L[i] / L[-1]
            row.append(v)
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    if not closed:
        bm.faces.new(rows[0]), bm.faces.new(rows[-1])
    return mark_obj(obj_from_bm(name, bm, col, (mat,), smooth=80, scale=1, parent=parent))


def smooth_path(pts, n=8, closed=False):
    """Catmull-Rom through the points."""
    P = [Vector(p) for p in pts]
    N = len(P)
    out = []
    for i in range(N if closed else N - 1):
        a, b, c, d = (P[(i + k) % N] if closed else P[max(0, min(N - 1, i + k))] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(P[-1])
    return out


def flat_ring(name, r0, r1, col, mat, parent=None, a0=0.0, a1=360.0, seg=128, thick=0.0015, z=0.0):
    """A flat annulus (or an arc of one) in the XY plane, facing +Z, "s" running round it."""
    bm = bmesh.new()
    lay = bm.verts.layers.float.new("s")
    rows = []
    for k in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * k / seg)
        row = [bm.verts.new((r * math.cos(a), r * math.sin(a), h)) for r, h in ((r0, z), (r1, z), (r1, z + thick), (r0, z + thick))]
        for v in row:
            v[lay] = k / seg * 0.9999
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    return mark_obj(obj_from_bm(name, bm, col, (mat,), smooth=30, scale=1, parent=parent))


HAND = [(-29, 0), (-31, 25), (-42, 48), (-60, 72), (-77, 96), (-86, 110), (-85, 119), (-77, 121), (-68, 113), (-55, 97), (-46, 89), (-42, 96),
        (-43, 118), (-45, 150), (-43, 166), (-36, 172), (-29, 167), (-26, 150), (-23.5, 122), (-22, 107), (-20.5, 122), (-20, 150), (-18, 180), (-10, 190), (-2, 181),
        (0, 150), (1, 122), (2, 106), (4.5, 122), (8.5, 150), (11.5, 171), (19, 178), (26, 170), (25.5, 148), (23, 120), (22.5, 101), (27.5, 112), (35, 134), (40, 146), (47, 150),
        (52.5, 142), (48.5, 120), (42.5, 95), (41.5, 68), (35, 35), (29, 0)]


def letters(name, body, size, col, mat, parent, loc, rot=(0, 0, 0), extrude=0.0004, align="CENTER"):
    """Text in the XY plane of its parent, facing +Z, centered on loc."""
    o = e2f.text(name, body, size, (0, 0, 0), 0, col, mat, extrude, align)
    o.data.align_y = "CENTER"
    o.data.bevel_depth = 0
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o
