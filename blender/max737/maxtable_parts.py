"""737 MAX (video 14, photoreal remake), set TABLE: the models maxtable.py puts on New Glenn's model table.
Every model is fn(col, loc=(0, 0, 0), yaw=0.0, parent=None, name=...) -> dict with "root" (an empty on the table top).
Helpers come from New Glenn's table_models (tm) and GPS Down's tablebits (tb). See maxtable.py for states and keying.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in ("gpsdown", "solarstorm", "titan", "newglenn", "lib"):
    _p = os.path.abspath(os.path.join(HERE, "..", _d))
    if _p not in sys.path:
        sys.path.append(_p)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402
import tablebits as tb  # noqa: E402
from tablebits import bm_rod, boxes, enamel, pm, rods  # noqa: E402
from track_parts import P, bare, bm_box, brass, bx, cached, multi, plate_brass, set_val, value, walnut  # noqa: E402

rad = math.radians


# ----------------------------------------------------------------------------- materials


def navy_cloth():
    def make():
        mat, nd, b = e2f.material("mt_navy_cloth", Roughness=0.82, **{"Sheen Weight": 0.25})
        co = e2f.object_coords(nd)
        n = nd.noise(900.0, 3.0, 0.6, co)
        nd.set(b, "Base Color", nd.mix(n, e2f.rgba(0.010, 0.017, 0.045), e2f.rgba(0.030, 0.045, 0.095)))
        nd.set(b, "Normal", nd.bump(n, 0.35, 0.0004))
        return mat
    return cached("mt_navy_cloth", make)


def book_cloth():
    def make():
        mat, nd, b = e2f.material("mt_book_cloth", Roughness=0.78)
        co = e2f.object_coords(nd)
        w = nd.noise(700.0, 2.0, 0.7, co)
        big = nd.noise(14.0, 4.0, 0.6, co)
        c = nd.mix(w, e2f.rgba(0.020, 0.050, 0.095), e2f.rgba(0.045, 0.092, 0.150))
        nd.set(b, "Base Color", nd.mix(nd.math("MULTIPLY", big, 0.35), c, e2f.rgba(0.016, 0.034, 0.060)))
        nd.set(b, "Normal", nd.bump(w, 0.5, 0.0005))
        return mat
    return cached("mt_book_cloth", make)


def page():
    return cached("mt_page", lambda: tm.mat_paper("mt_page", (0.66, 0.64, 0.58)))


def edges():
    """The sides of a block of pages: fine level lines."""
    def make():
        mat, nd, b = e2f.material("mt_edges", Roughness=0.85)
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(e2f.object_coords(nd), sep.inputs[0])
        f = nd.math("FRACT", nd.math("MULTIPLY", sep.outputs["Z"], 1500.0))
        nd.set(b, "Base Color", nd.mix(nd.math("LESS_THAN", f, 0.3), e2f.rgba(0.60, 0.57, 0.50), e2f.rgba(0.36, 0.33, 0.28)))
        return mat
    return cached("mt_edges", make)


def blue_paper():
    return cached("mt_blue_paper", lambda: tm.mat_paper("mt_blue_paper", (0.018, 0.075, 0.24), rough=0.75))


def chalk():
    return pm("mt_chalk", (0.62, 0.68, 0.74), 0.8)


def faint():
    return pm("mt_faint", (0.30, 0.30, 0.29), 0.8)


def gold():
    return cached("mt_gold", lambda: e2f.mat_metal("mt_gold", (0.80, 0.55, 0.20), rough=0.24, aniso=0.0))


def pen():
    return pm("mt_pen", (0.012, 0.035, 0.20), 0.5)


def chrome():
    return cached("mt_chrome", lambda: e2f.mat_metal("mt_chrome", (0.72, 0.73, 0.74), rough=0.10, aniso=0.0))


# ----------------------------------------------------------------------------- small shapes


def strip(name, a, b, w, t, col, mat, parent, y=0.0):
    """A flat stroke with round ends from a to b, both (x, z), in the plane that faces -Y. Its origin is at a and it
    lies along its own X: scale X from 0 to 1 draws it."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    pts = []
    for i in range(9):
        q = math.pi / 2 + math.pi * i / 8
        pts.append((w / 2 * math.cos(q), w / 2 * math.sin(q)))
    for i in range(9):
        q = -math.pi / 2 + math.pi * i / 8
        pts.append((L + w / 2 * math.cos(q), w / 2 * math.sin(q)))
    o = tb.xz_solid(name, pts, -t / 2, t / 2, col, mat, parent, 0)
    o.location = (a[0], y, a[1])
    o.rotation_euler = (0, -math.atan2(b[1] - a[1], b[0] - a[0]), 0)
    return o


def hide(objs, frame_on):
    """Hidden before frame_on, seen from it on."""
    for o in objs:
        for p in ("hide_render", "hide_viewport"):
            e2f.key(o, p, frame_on - 1, True)
            e2f.key(o, p, frame_on, False)


def draw_strokes(strokes, frame, dur):
    """Draw the strokes one after the other, all within dur frames."""
    n = len(strokes)
    each = max(2, dur // n)
    for i, s in enumerate(strokes):
        f = frame + i * each
        hide([s], f)
        e2f.key(s, "scale", f, (0.02, 1, 1))
        e2f.key(s, "scale", f + each, (1, 1, 1))


def hang_tag(col, text, loc, string=0.05, w=0.075, h=0.042, parent=None, name="hangtag", yaw=0.0, size=None, color="paper"):
    """A paper tag with clipped top corners hanging on a loop of string; the root is where the string is tied."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    c = h * 0.26
    z1, z0 = -string, -string - h - c
    pts = [(-w / 2, z0), (w / 2, z0), (w / 2, z1 - c), (w / 2 - c, z1), (-w / 2 + c, z1), (-w / 2, z1 - c)]
    tb.xz_solid(name + "_card", pts, -0.0005, 0.0005, col, m[color], r, 0)
    ey = e2f.lathe(name + "_eyelet", [(-0.0009, 0.0015), (-0.0009, 0.0032), (0.0009, 0.0032), (0.0009, 0.0015)], 24, col, [m["brass"]])
    ey.rotation_euler, ey.location = (0, 0, math.pi / 2), (0, 0, z1 - 0.0058)
    P(ey, r)
    tm.label(name + "_text", text, size or tm.fit(text, w * 0.97, h, 0.48), (0, -0.00062, z0 + h / 2 + 0.001), col, m["ink"], r, extrude=0.0001)
    for s in (-1, 1):
        tm.wire(f"{name}_string{s}", [(0, 0, 0), (s * 0.0016, s * 0.0006, -string * 0.4), (s * 0.0009, s * 0.0012, -string - 0.002), (0, s * 0.0011, z1 - 0.0060)], 0.00045, col, m["string"], r)
    tm.ball(name + "_knot", 0.0011, (0, 0, 0), col, m["string"], 10, r)
    return {"root": r, "bottom": z0}


def hook_stand(col, text, loc, height=0.16, w=0.095, h=0.05, yaw=0.0, parent=None, name="hookstand"):
    """A hanging tag on a little brass crook."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    tm.cyl(name + "_foot", 0.022, 0.0, 0.005, col, brass(), parent=r, seg=48, r1=0.019)
    R = 0.018
    pts = [(0, 0.012, 0.004), (0, 0.012, height - R)]
    pts += [(0, 0.012 - R + R * math.cos(q), height - R + R * math.sin(q)) for q in [math.pi * i / 10 for i in range(1, 11)]]
    pts.append((0, 0.012 - 2 * R, height - R - 0.003))
    tm.wire(name + "_crook", pts, 0.0013, col, brass(), r, smooth=False)
    t = hang_tag(col, text, (0, 0.012 - 2 * R, height - R - 0.003), 0.022, w, h, r, name + "_tag")
    return {"root": r, "tag": t["root"]}


# ----------------------------------------------------------------------------- the jets


def calm_bumps(J, k):
    """The jet's paint bumps are in real meters; on a model k times the size they must shrink with it (else it looks hammered)."""
    done = {}
    for o in J["root"].children_recursive:
        for s in o.material_slots:
            m0 = s.material
            if m0 is None or not m0.use_nodes or not any(n.type == "BUMP" for n in m0.node_tree.nodes):
                continue
            if m0.name not in done:
                m1 = m0.copy()
                for n in m1.node_tree.nodes:
                    if n.type == "BUMP" and not n.inputs["Distance"].is_linked:
                        n.inputs["Distance"].default_value *= k
                done[m0.name] = m1
            s.material = done[m0.name]


def jet_model(variant, livery, length, col, name, stand=True):
    """The airliner (jet.py) as a desk model on its stand, nose to +X, its root on the table under its middle; stand=False: on its wheels."""
    import jet
    if stand:
        T = jet.table_model(variant, livery, length=length, stand=True, col=col, name=name)
        calm_bumps(T["jet"], T["scale"])
        return T
    r = e2f.empty(name, (0, 0, 0), col)
    J = jet.build_jet(variant, livery, gear=True, lod="far", col=col, name=name + "_jet")
    k = length / J["dims"]["length"]
    J["root"].parent, J["root"].scale, J["root"].location = r, (k, k, k), (length / 2, 0, 0)
    calm_bumps(J, k)
    return {"root": r, "jet": J, "scale": k, "stand": None}


def display_base(col, parent, name, w=0.30, d=0.15, h=0.030, wheels=False):
    """A walnut display base with a brass line; with wheels it stands on four small brass rollers. Returns (top, wheels)."""
    up = 0.014 if wheels else 0.004
    bx(name + "_block", (w, d, h), (0, 0, up + h / 2), col, walnut(), parent, 0.003)
    boxes(name + "_line", [((w + 0.0008, d + 0.0008, 0.0018), (0, 0, up + h * 0.75))], col, brass(), parent)
    ws = []
    if not wheels:
        bx(name + "_foot", (w - 0.014, d - 0.014, 0.0045), (0, 0, 0.00225), col, tm.mats()["matte_black"], parent, 0)
    else:
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            x, y = sx * (w / 2 - 0.030), sy * (d / 2 - 0.0075)
            o = e2f.lathe(f"{name}_wheel{i}", [(-0.005, 0), (-0.005, 0.0042), (-0.0036, 0.0042), (-0.0036, 0.0125), (0.0036, 0.0125), (0.0036, 0.0042), (0.005, 0.0042), (0.005, 0)], 40, col, [brass()], bevel=0.0005)
            piv = tm.root_at(f"{name}_axle{i}", (x, y, 0.0125), 0, col, parent)
            o.rotation_euler = (0, 0, math.pi / 2)
            P(o, piv)
            spokes = [((a * 0.0070, -0.0040, b * 0.0070), 0.0016) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            rods(f"{name}_holes{i}", [((x0, -0.0042, z0), (x0, 0.0042, z0), r) for (x0, _, z0), r in spokes], col, tm.mats()["ink"], piv, 10)
            rods(f"{name}_pin{i}", [((x, sy * (d / 2 - 0.03), 0.0125), (x, y, 0.0125), 0.002)], col, tm.mats()["steel"], parent, 10)
            ws.append(piv)
    return up + h, ws


def badge(col, text, loc, parent, name="badge", w=0.10, h=0.024):
    """A small engraved brass plate lying on the front face of a base (facing -Y)."""
    return {"root": tm.brass_plate(col, text, loc, w, h, 0, 0, parent, name, size=tm.fit(text, w - 0.016, h * 0.95), screws=True)}


SWEEP = 75.0


def fuel_gauge(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="gauge", r0=0.036):
    """A brass fuel gauge on a short foot: an ivory dial with ticks and a little fuel-pump sign, no letters.
    The needle turns about Y: +SWEEP = full (right), -SWEEP = empty (left)."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    bx(name + "_foot", (0.046, 0.030, 0.006), (0, 0, 0.003), col, walnut(), r, 0.0015)
    zc = 0.006 + 0.008 + r0 + 0.003
    rods(name + "_stem", [((0, 0, 0.005), (0, 0, zc - r0 + 0.002), 0.0045)], col, brass(), r, 20)
    f = tm.root_at(name + "_head", (0, 0, zc), 0, col, r)
    f.rotation_euler = (rad(-8), 0, 0)
    R = r0
    tb.disc_y(name + "_case", [(-0.010, 0), (-0.010, R - 0.004), (-0.006, R), (0.008, R), (0.010, R - 0.0012), (0.010, R - 0.0040), (0.0050, R - 0.0046), (0.0050, 0)], col, [brass()], f, seg=96)
    tb.disc_y(name + "_dial", [(0.0050, 0), (0.0050, R - 0.0048), (0.0056, R - 0.0048), (0.0056, 0)], col, [m["ivory"]], f, seg=96)
    bm = bmesh.new()
    for i in range(13):
        a = rad(-SWEEP + 2 * SWEEP * i / 12)
        big = i % 3 == 0
        r1, r2, w = R * 0.80, R * (0.60 if big else 0.70), 0.0011 if big else 0.0006
        d, n = Vector((math.sin(a), 0, math.cos(a))), Vector((math.cos(a), 0, -math.sin(a)))
        vs = [bm.verts.new(d * q + n * s * w / 2 + Vector((0, -0.00575, -R * 0.10))) for q, s in ((r1, -1), (r1, 1), (r2, 1), (r2, -1))]
        bm.faces.new(vs)
    P(e2f._finish(name + "_ticks", bm, col, 0, 0, [m["ink"]]), f)
    # a fuel pump, drawn flat under the pivot
    k, zz = R / 0.036, -R * 0.60
    boxes(name + "_pump", [((0.0062 * k, 0.0002, 0.0090 * k), (-0.001 * k, -0.0058, zz)), ((0.0084 * k, 0.0002, 0.0012 * k), (-0.001 * k, -0.0058, zz - 0.0050 * k)),
                           ((0.0008 * k, 0.0002, 0.0062 * k), (0.0042 * k, -0.0058, zz + 0.0006 * k)), ((0.0026 * k, 0.0002, 0.0008 * k), (0.0030 * k, -0.0058, zz - 0.0024 * k)),
                           ((0.0016 * k, 0.0002, 0.0016 * k), (0.0036 * k, -0.0058, zz + 0.0036 * k))], col, m["ink"], f)
    boxes(name + "_pumpwin", [((0.0040 * k, 0.0002, 0.0026 * k), (-0.001 * k, -0.0060, zz + 0.0022 * k))], col, m["ivory"], f)
    nd = tm.root_at(name + "_needle", (0, -0.0066, -R * 0.10), 0, col, f)
    tb.xz_solid(name + "_hand", [(-0.0013, -R * 0.20), (0.0013, -R * 0.20), (0.0009, R * 0.5), (0.0002, R * 0.80), (-0.0002, R * 0.80), (-0.0009, R * 0.5)], -0.0004, 0.0004, col, m["ink"], nd, 0)
    tb.disc_y(name + "_hub", [(0, 0), (0, 0.0032), (0.0016, 0.0028), (0.0020, 0)], col, [brass()], nd, seg=24)
    tb.disc_y(name + "_glass", [(0.0090, 0), (0.0090, R - 0.0042), (0.0093, R - 0.0042), (0.0093, 0)], col, [tb.thin_glass()], f, seg=64)
    nd.rotation_euler = (0, rad(SWEEP), 0)
    return {"root": r, "needle": nd}


# ----------------------------------------------------------------------------- ORDER


def order_book(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="book", cover="ORDER BOOK", text="ORDER BOOK"):
    """A cloth-bound book, closed when built; the spine is the root's Y axis, the pages lie to its right.
    "cover" turns about Y from 0 to -OPEN."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    W, D, B, H = 0.205, 0.270, 0.0028, 0.022
    cl = book_cloth()
    bx(name + "_back", (W, D, B), (W / 2, 0, B / 2), col, cl, r, 0.0008)
    bx(name + "_spine", (0.0030, D, H + B), (-0.0012, 0, (H + B) / 2), col, cl, r, 0.0012)
    bx(name + "_pages", (W - 0.010, D - 0.010, H - B), (W / 2 - 0.004, 0, B + (H - B) / 2), col, edges(), r, 0)
    px = W / 2 - 0.004
    bx(name + "_top", (W - 0.0102, D - 0.0102, 0.0003), (px, 0, H + 0.00015), col, page(), r, 0)
    z = H + 0.00040
    lab = tm.label(name + "_head", text, min(0.021, tm.fit(text, W - 0.03, 0.05)), (px, D / 2 - 0.036, z), col, m["ink"], r, pitch=0, extrude=0.00004)
    top = D / 2 - 0.058
    boxes(name + "_rule", [((W - 0.034, 0.0011, 0.00008), (px, top, z))], col, m["ink"], r)
    lines, marks = [], []
    rnd = random.Random(4)
    for i in range(13):
        y = top - 0.0125 * (i + 1)
        lines.append(((W - 0.034, 0.00035, 0.00006), (px, y - 0.0042, z)))
        w = rnd.uniform(0.055, 0.095)
        marks.append(((w, 0.0032, 0.00006), (px - (W - 0.034) / 2 + 0.004 + w / 2, y, z)))
        w = rnd.uniform(0.012, 0.022)
        marks.append(((w, 0.0032, 0.00006), (px + (W - 0.034) / 2 - 0.006 - w / 2, y, z)))
    boxes(name + "_lines", lines, col, faint(), r)
    boxes(name + "_entries", marks, col, pm("mt_entry", (0.16, 0.17, 0.20), 0.8), r)
    c = tm.root_at(name + "_hinge", (0.0, 0, H + 0.0006), 0, col, r)
    bx(name + "_front", (W, D, B), (W / 2, 0, B / 2), col, cl, c, 0.0008)
    bx(name + "_endpaper", (W - 0.008, D - 0.008, 0.0003), (W / 2 - 0.002, 0, -0.00012), col, page(), c, 0)
    t = tm.label(name + "_title", cover, min(0.024, tm.fit(cover, W - 0.03, 0.06)), (W / 2, 0.045, B + 0.0001), col, gold(), c, pitch=0, extrude=0.00005)
    for q, s in ((0.010, 0.0009), (0.0135, 0.0004)):
        x0, x1, y1 = q, W - q, D / 2 - q
        boxes(f"{name}_fillet{s}", [((x1 - x0, s, 0.0001), (W / 2, k * y1, B + 0.00005)) for k in (-1, 1)] + [((s, 2 * y1, 0.0001), (x, 0, B + 0.00005)) for x in (x0, x1)], col, gold(), c)
    rib = tm.wire(name + "_ribbon", [(0.02, D / 2 - 0.004, H), (0.018, -0.02, H + 0.0006), (0.022, -D / 2 + 0.002, H + 0.0004), (0.026, -D / 2 - 0.012, H * 0.6), (0.030, -D / 2 - 0.020, 0.002), (0.036, -D / 2 - 0.040, 0.0016)], 0.0012, col, m["band_stripe"], r)
    rib.data.extrude, rib.data.bevel_depth = 0.0026, 0.0001
    return {"root": r, "cover": c, "text": lab, "title": t, "open_deg": 180.0 + math.degrees(math.asin((H + 0.0006) / W))}


def token_mesh():
    """One tiny generic jet, 1 unit long along +X, standing on its engines; two material slots (paint, dark)."""
    me = bpy.data.meshes.get("mt_token")
    if me:
        return me
    bm = bmesh.new()
    n = 14
    st = [(0.5, 0.004, 0.115), (0.485, 0.022, 0.116), (0.45, 0.040, 0.120), (0.40, 0.050, 0.125), (0.30, 0.053, 0.125), (-0.20, 0.053, 0.125), (-0.36, 0.036, 0.138), (-0.46, 0.016, 0.152), (-0.5, 0.005, 0.158)]
    rings = [[bm.verts.new((x, r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n))) for k in range(n)] for x, r, zc in st]
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))

    def wing(pts, t):
        v0 = [bm.verts.new(Vector(p) - Vector(t)) for p in pts]
        v1 = [bm.verts.new(Vector(p) + Vector(t)) for p in pts]
        bm.faces.new(v0)
        bm.faces.new(list(reversed(v1)))
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((v0[i], v1[i], v1[j], v0[j]))
    for s in (-1, 1):
        wing([(0.15, s * 0.03, 0.098), (-0.10, s * 0.45, 0.130), (-0.145, s * 0.45, 0.130), (-0.09, s * 0.16, 0.108), (-0.10, s * 0.03, 0.098)], (0, 0, 0.0055))
        wing([(-0.37, s * 0.02, 0.148), (-0.47, s * 0.17, 0.158), (-0.505, s * 0.17, 0.158), (-0.48, s * 0.02, 0.148)], (0, 0, 0.004))
    wing([(-0.33, 0, 0.165), (-0.47, 0, 0.315), (-0.525, 0, 0.315), (-0.49, 0, 0.165)], (0, 0.005, 0))
    nf = len(bm.faces)
    for s in (-1, 1):
        bm_rod(bm, (0.16, s * 0.15, 0.052), (0.02, s * 0.15, 0.056), 0.033, 12, 0.024)
        bm.faces.ensure_lookup_table()
        bm.faces[len(bm.faces) - 14].material_index = 1
    del nf
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("mt_token")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=rad(38))
    me.materials.append(enamel("mt_token_white", (0.62, 0.62, 0.60), 0.28, 0.5))
    me.materials.append(tm.mats()["dark"])
    return me


def jet_tray(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="tray", nx=12, ny=10, size=0.035):
    """A stepped beech tray with nx * ny small jets in rows, noses to +X."""
    r = tm.root_at(name, loc, yaw, col, parent)
    dx, dy, step = size * 1.12, size * 0.98, 0.0055
    w, d = nx * dx + 0.014, ny * dy + 0.012
    be = tb.beech()
    floor = tb.flock("mt_tray_felt", (0.045, 0.075, 0.115), (0.055, 0.090, 0.135), (0.070, 0.110, 0.160), 300.0, 0.1)
    me = token_mesh()
    y0 = -d / 2 + 0.006
    for j in range(ny):
        z = 0.005 + j * step
        bx(f"{name}_step{j}", (w, dy, z), (0, y0 + (j + 0.5) * dy, z / 2), col, floor, r, 0.0005)
        for i in range(nx):
            o = e2f.link(bpy.data.objects.new(f"{name}_jet{j}_{i}", me), col)
            o.scale = (size, size, size)
            o.location = (-w / 2 + 0.007 + (i + 0.5) * dx, y0 + (j + 0.5) * dy, z - 0.019 * size)
            o.rotation_euler = (0, 0, rad(((i * 7 + j * 5) % 5 - 2) * 1.1))
            P(o, r)
    top = 0.005 + ny * step
    for s in (-1, 1):
        o = multi(f"{name}_side{s}", lambda bm: _wedge(bm, s * (w / 2 + 0.003), 0.006, -d / 2, d / 2, 0.013, top + 0.010), col, be, r)
    bx(name + "_front", (w + 0.012, 0.006, 0.011), (0, -d / 2 - 0.003, 0.0055), col, be, r, 0.001)
    bx(name + "_rear", (w + 0.012, 0.006, top + 0.010), (0, d / 2 + 0.003, (top + 0.010) / 2), col, be, r, 0.001)
    return {"root": r, "w": w, "d": d, "count": nx * ny}


def _wedge(bm, x, t, y0, y1, h0, h1):
    a = [bm.verts.new((x - t / 2, y, z)) for y, z in ((y0, 0), (y1, 0), (y1, h1), (y0, h0))]
    b = [bm.verts.new((x + t / 2, y, z)) for y, z in ((y0, 0), (y1, 0), (y1, h1), (y0, h0))]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((a[i], b[i], b[j], a[j]))


# ----------------------------------------------------------------------------- DOORS


def model_door(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="door", letter="A", lit=True):
    """A paneled door in a white frame, set in the front of a shallow closet. 0.25 wide, 0.47 tall, 0.18 deep.
    "leaf" turns about Z: 0 shut, negative swings it open toward the camera (hinge on the left)."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    wall = enamel("mt_closet", (0.56, 0.565, 0.56), 0.55, 0.05)
    trim = enamel("mt_trim", (0.66, 0.66, 0.645), 0.35, 0.3)
    inside = pm("mt_inside", (0.50, 0.47, 0.42), 0.8)
    blue = enamel("mt_door_blue", (0.030, 0.085, 0.150), 0.34, 0.35)
    OW, OH, DP, T = 0.190, 0.360, 0.180, 0.030
    W, H = OW + 2 * T, OH + 0.100
    b = 0.012
    bx(name + "_sill", (W + 0.012, DP + 0.012, b), (0, 0, b / 2), col, walnut(), r, 0.002)
    fy = -DP / 2
    for s in (-1, 1):
        bx(f"{name}_jamb{s}", (T, DP, H), (s * (OW + T) / 2, 0, b + H / 2), col, wall, r, 0.001)
    bx(name + "_head", (OW, DP, H - OH), (0, 0, b + OH + (H - OH) / 2), col, wall, r, 0.001)
    bx(name + "_backwall", (OW, 0.008, OH), (0, DP / 2 - 0.004, b + OH / 2), col, inside, r, 0)
    cw, ct = 0.017, 0.006
    for s in (-1, 1):
        bx(f"{name}_case{s}", (cw, ct, OH + cw * 0.5), (s * (OW / 2 + cw / 2 - 0.002), fy - ct / 2, b + (OH + cw * 0.5) / 2), col, trim, r, 0.0016)
    bx(name + "_caseh", (OW + 2 * cw + 0.008, ct + 0.002, cw), (0, fy - ct / 2 - 0.001, b + OH + cw / 2), col, trim, r, 0.0016)
    bx(name + "_cap", (W + 0.014, DP + 0.014, 0.008), (0, 0, b + H + 0.004), col, trim, r, 0.002)
    if lit:
        glow, _ = e2f.mat_emission("mt_closet_light", (1.0, 0.86, 0.66), 5.0)
        bx(name + "_light", (OW * 0.7, 0.014, 0.003), (0, fy + 0.045, b + OH - 0.0016), col, glow, r, 0)
    # the letter on a round brass plaque over the door
    zc = b + OH + cw + (H - OH - cw) / 2
    tb.disc_y(name + "_plaque", [(0, 0), (0, 0.0315), (0.0030, 0.0315), (0.0042, 0.0300), (0.0042, 0.0285), (0.0032, 0.0275), (0.0032, 0)], col, [plate_brass()], r, (0, fy, zc), 72)
    tm.label(name + "_letter", letter, 0.044, (0, fy - 0.0034, zc), col, m["ink"], r, extrude=0.0004)
    # the leaf
    L = tm.root_at(name + "_hinge", (-OW / 2 + 0.001, fy + 0.002, b + 0.002), 0, col, r)
    lw, lh, lt = OW - 0.002, OH - 0.004, 0.011
    bx(name + "_leaf", (lw, lt * 0.55, lh), (lw / 2, lt / 2, lh / 2), col, blue, L, 0.0005)
    st = 0.026
    bars = []
    for y in (lt * 0.14, lt * 0.86):
        q = lt * 0.28
        bars += [((st, q, lh), (st / 2, y, lh / 2)), ((st, q, lh), (lw - st / 2, y, lh / 2)), ((lw - 2 * st, q, st), (lw / 2, y, st / 2 + 0.006)),
                 ((lw - 2 * st, q, st), (lw / 2, y, lh - st / 2)), ((lw - 2 * st, q, st), (lw / 2, y, lh * 0.42)), 
                 ((st * 0.8, q, lh * 0.42 - 1.5 * st - 0.006), (lw / 2, y, (lh * 0.42 + st * 0.5 + 0.006) / 2)), ((st * 0.8, q, lh * 0.58 - 1.5 * st), (lw / 2, y, (lh * 1.42 - st * 0.5) / 2))]
    boxes(name + "_rails", bars, col, blue, L, 0.0009)
    for s, y in ((-1, 0), (1, lt)):
        k = e2f.lathe(f"{name}_knob{s}", [(0, 0), (0, 0.0078), (0.0016, 0.0074), (0.0020, 0.0030), (0.0070, 0.0030), (0.0095, 0.0066), (0.0130, 0.0078), (0.0160, 0.0064), (0.0172, 0)], 32, col, [brass()])
        k.rotation_euler, k.location = (0, 0, s * math.pi / 2), (lw - 0.013, y, lh * 0.455)
        P(k, L)
    rods(name + "_hinges", [((0, -0.001, z), (0, -0.001, z + 0.020), 0.0022) for z in (0.035, lh * 0.5, lh - 0.055)], col, brass(), r, 12)
    for o in list(r.children):
        if o.name.startswith(name + "_hinges"):
            o.location = L.location
    return {"root": r, "leaf": L, "inner": (OW, DP - 0.02, OH), "floor": b}


def blueprint_roll(col, loc=(0, 0, 0), length=0.25, radius=0.012, lean=(0, 0), parent=None, name="roll"):
    """A rolled blueprint standing on its end (its root is the bottom), with a paper band."""
    r = tm.root_at(name, loc, 0, col, parent)
    r.rotation_euler = (rad(lean[0]), rad(lean[1]), 0)
    bm = bmesh.new()
    n, turns = 150, 3.4
    for i in range(n + 1):
        a = 2 * math.pi * turns * i / n
        q = radius * (0.62 + 0.38 * i / n)
        v = (bm.verts.new((q * math.cos(a), q * math.sin(a), 0)), bm.verts.new((q * math.cos(a), q * math.sin(a), length)))
        if i:
            bm.faces.new((p[0], v[0], v[1], p[1]))
        p = v
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    me.materials.append(blue_paper())
    P(e2f.link(bpy.data.objects.new(name + "_paper", me), col), r)
    for i, q in enumerate((0.012, 0.016, 0.984, 0.988)):
        tm.tube(f"{name}_ring{i}", radius - 0.0002, radius + 0.00012, length * q - 0.0003, length * q + 0.0003, col, chalk(), parent=r, seg=48)
    tm.tube(name + "_band", radius + 0.0002, radius + 0.0007, length * 0.46, length * 0.54, col, tm.mats()["white_paper"], parent=r, seg=48)
    return {"root": r}


def flip_calendar(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="flipcal", pages=None, w=0.105, h=0.088):
    """A desk calendar: a tent of card with pages on a wire binding. "leaves": empties that turn about X over the top."""
    m = tm.mats()
    pages = list(pages or [f"YEAR {i}" for i in range(1, 11)])
    r = tm.root_at(name, loc, yaw, col, parent)
    a0 = 15.0
    ztop = (h + 0.006) * math.cos(rad(a0)) + 0.002
    for s in (-1, 1):
        t = tm.root_at(f"{name}_tent{s}", (0, 0, ztop), 0, col, r)
        t.rotation_euler = (rad(s * a0), 0, 0)
        bx(f"{name}_card{s}", (w + 0.004, 0.0012, h + 0.006), (0, 0, -(h + 0.006) / 2), col, m["card"], t, 0)
    bx(name + "_foot", (w + 0.004, 2 * (h + 0.006) * math.sin(rad(a0)), 0.0012), (0, 0, 0.0007), col, m["card"], r, 0)
    n = 15
    for i in range(n):
        o = e2f.lathe(f"{name}_ring{i}", [(-0.0004, 0.0036), (-0.0004, 0.0044), (0.0004, 0.0044), (0.0004, 0.0036)], 16, col, [chrome()])
        o.location = (-w / 2 + w * (i + 0.5) / n, 0, ztop)
        P(o, r)
    leaves, N = [], len(pages)
    for i, tx in enumerate(pages):
        L = tm.root_at(f"{name}_leaf{i}", (0, 0, ztop), 0, col, r)
        L.rotation_euler = (rad(-(a0 + 0.6 + 0.35 * (N - i))), 0, 0)
        bx(f"{name}_page{i}", (w, 0.00025, h - 0.003), (0, 0, -0.003 - (h - 0.003) / 2), col, page(), L, 0)
        y = -0.00022
        bx(f"{name}_bar{i}", (w, 0.0001, 0.0100), (0, y, -0.0110), col, pm("mt_header", (0.040, 0.085, 0.150), 0.6), L, 0)
        tm.label(f"{name}_text{i}", tx, tm.fit(tx, w * 0.98, 0.036), (0, y - 0.0001, -0.0360), col, m["ink"], L, extrude=0.00005)
        g = [((w * 0.86, 0.0001, 0.0004), (0, y, -0.058 - 0.0062 * k)) for k in range(5)] + [((0.0004, 0.0001, 0.0248), (-w * 0.43 + w * 0.86 * k / 12, y, -0.0704)) for k in range(13)]
        boxes(f"{name}_grid{i}", g, col, faint(), L)
        leaves.append(L)
    return {"root": r, "leaves": leaves, "a0": a0}


# ----------------------------------------------------------------------------- CAPS


def cap_mesh():
    """A captain's cap, 1 unit wide, standing on its band, front toward -Y. Slots: cloth, band, gold, black gloss, lining."""
    me = bpy.data.meshes.get("mt_cap")
    if me:
        return me
    bm = bmesh.new()
    n = 64

    def ring(rx, ry, zf):
        out = []
        for k in range(n):
            a = 2 * math.pi * k / n
            f = (1 + math.cos(a)) / 2                # 1 at the front (-Y), 0 at the back
            out.append(bm.verts.new((rx * math.sin(a), -ry * math.cos(a), zf(f))))
        return out

    def skin(a, b, mat):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k])).material_index = mat
    s = lambda f: f * f * (3 - 2 * f)  # noqa: E731
    R = [(0.335, 0.365, lambda f: 0.0, 1), (0.338, 0.368, lambda f: 0.004, 1), (0.338, 0.368, lambda f: 0.140 + 0.015 * f, 1), (0.332, 0.362, lambda f: 0.144 + 0.015 * f, 0),
         (0.350, 0.383, lambda f: 0.161 + 0.032 * s(f), 0), (0.397, 0.432, lambda f: 0.192 + 0.065 * s(f), 0), (0.450, 0.476, lambda f: 0.222 + 0.097 * s(f), 0), (0.470, 0.491, lambda f: 0.235 + 0.108 * s(f), 0),
         (0.482, 0.503, lambda f: 0.246 + 0.114 * s(f), 0), (0.486, 0.507, lambda f: 0.259 + 0.115 * s(f), 0), (0.480, 0.501, lambda f: 0.271 + 0.115 * s(f), 0), (0.465, 0.486, lambda f: 0.276 + 0.114 * s(f), 0),
         (0.453, 0.475, lambda f: 0.271 + 0.112 * s(f), 0), (0.375, 0.392, lambda f: 0.285 + 0.094 * s(f), 0), (0.220, 0.230, lambda f: 0.301 + 0.061 * s(f), 0), (0.080, 0.080, lambda f: 0.310 + 0.032 * s(f), 0)]
    prev = None
    for rx, ry, zf, mt in R:
        cur = ring(rx, ry, zf)
        if prev:
            skin(prev, cur, mt)
        else:
            first = cur
        prev = cur
    bm.faces.new(prev).material_index = 0
    inner = ring(0.322, 0.352, lambda f: 0.0)
    skin(inner, first, 1)
    bm.faces.new(list(reversed(ring(0.322, 0.352, lambda f: 0.06)))).material_index = 4

    def band(a0, a1, r0, r1, z0, z1, mat, segs, thick=0.012, zfun=None):
        """a strip that follows the band's front, angles from the front in degrees"""
        pv = None
        for i in range(segs + 1):
            a = rad(a0 + (a1 - a0) * i / segs)
            z = zfun(a) if zfun else 0
            d = Vector((math.sin(a), -math.cos(a), 0))
            p = [Vector((d.x * 0.338, d.y * 0.368, 0)) + d * q + Vector((0, 0, h + z)) for q, h in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
            v = [bm.verts.new(c) for c in p]
            if pv:
                for k in range(4):
                    bm.faces.new((pv[k], pv[(k + 1) % 4], v[(k + 1) % 4], v[k])).material_index = mat
            pv = v
    # the chin cord over the peak (two gold strands) and its two buttons
    band(-82, 82, 0.002, 0.016, 0.026, 0.040, 2, 40)
    band(-82, 82, 0.002, 0.016, 0.046, 0.060, 2, 40)
    for s1 in (-1, 1):
        a = rad(s1 * 84)
        c = Vector((math.sin(a) * 0.345, -math.cos(a) * 0.375, 0.043))
        nn = Vector((math.sin(a), -math.cos(a), 0))
        q = len(bm.faces)
        bm_rod(bm, c, c + nn * 0.022, 0.026, 14, 0.018)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[q:]:
            f.material_index = 2
    # the peak: a crescent that slopes down and forward, with a little thickness and a gold edge cord
    pr, M = None, 30
    for i in range(M + 1):
        a = rad(-66 + 132 * i / M)
        k = math.cos(a * 90 / 66) ** 0.62 if abs(a) < rad(65.99) else 0.0
        d = Vector((math.sin(a), -math.cos(a), 0))
        base = Vector((d.x * 0.336, d.y * 0.366, 0.018))
        cols = []
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            cols.append(base + Vector((d.x * 0.12, d.y * 0.300, 0)) * k * t + Vector((0, 0, -0.100 * k * (0.45 * t + 0.55 * t * t))))
        v = [bm.verts.new(c) for c in cols] + [bm.verts.new(c - Vector((0, 0, 0.012))) for c in reversed(cols)]
        if pr:
            for q in range(len(v)):
                j = (q + 1) % len(v)
                bm.faces.new((pr[q], pr[j], v[j], v[q])).material_index = 3
        pr = v
    pv = None
    for i in range(1, M):
        a = rad(-66 + 132 * i / M)
        k = math.cos(a * 90 / 66) ** 0.62
        d = Vector((math.sin(a), -math.cos(a), 0))
        c = Vector((d.x * 0.336, d.y * 0.366, 0.018)) + Vector((d.x * 0.12, d.y * 0.300, 0)) * k * 0.93 + Vector((0, 0, -0.100 * k * (0.45 * 0.93 + 0.55 * 0.93 ** 2) + 0.004))
        v = [bm.verts.new(c + d * q + Vector((0, 0, h))) for q, h in ((-0.010, 0), (0, 0.010), (0.012, 0), (0, -0.006))]
        if pv:
            for q in range(4):
                bm.faces.new((pv[q], pv[(q + 1) % 4], v[(q + 1) % 4], v[q])).material_index = 2
        pv = v
    # the badge on the raised front: a blank oval in a wreath ring, leaning with the crown
    c0, up = Vector((0, -0.412, 0.224)), Vector((0, -0.62, 0.78)).normalized()
    out, rt = Vector((0, -0.78, -0.62)).normalized(), Vector((1, 0, 0))

    def oval(rx, rz, d0, d1, mat, seg=28, lobes=0):
        a = [bm.verts.new(c0 + rt * (rx * (1 + lobes * math.cos(10 * q)) * math.sin(q)) + up * (rz * (1 + lobes * math.cos(10 * q)) * math.cos(q)) + out * d0) for q in [2 * math.pi * i / seg for i in range(seg)]]
        b = [bm.verts.new(c0 + rt * (rx * 0.9 * math.sin(q)) + up * (rz * 0.9 * math.cos(q)) + out * d1) for q in [2 * math.pi * i / seg for i in range(seg)]]
        bm.faces.new(b).material_index = mat
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], a[j], b[j], b[i])).material_index = mat
    oval(0.092, 0.070, -0.03, 0.012, 2, 40, 0.09)
    oval(0.046, 0.046, 0.0, 0.022, 1, 24)
    oval(0.030, 0.030, 0.0, 0.032, 2, 24)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("mt_cap")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=rad(50))
    def cloth():
        mat, nd, b = e2f.material("mt_cap_cloth", Roughness=0.72, **{"Base Color": e2f.rgba(0.010, 0.016, 0.042), "Specular IOR Level": 0.25})
        nd.set(b, "Normal", nd.bump(nd.noise(60.0, 3.0, 0.7, e2f.object_coords(nd)), 0.15, 0.01))
        return mat
    for q in (cached("mt_cap_cloth", cloth), pm("mt_cap_band", (0.008, 0.009, 0.013), 0.6), gold(), pm("mt_cap_gloss", (0.006, 0.006, 0.008), 0.10, **{"Coat Weight": 1.0, "Coat Roughness": 0.05}), pm("mt_cap_lining", (0.05, 0.05, 0.06), 0.8)):
        me.materials.append(q)
    return me


def cap(col, loc, size=0.056, yaw=0.0, parent=None, name="cap"):
    o = e2f.link(bpy.data.objects.new(name, cap_mesh()), col)
    o.scale = (size, size, size)
    o.location = (loc[0], loc[1], loc[2] + 0.094 * size + 0.0002)        # the peak's tip touches the table (the cap rests on its peak and band)
    o.rotation_euler = (0, 0, rad(yaw))
    return P(o, parent)


# ----------------------------------------------------------------------------- COURSE: the laptop


def laptop(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="laptop", title="COMPUTER COURSE"):
    """An open laptop, 0.32 wide. "bar" (an object) is the progress bar's fill: scale X 0..1."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    W, D, T = 0.320, 0.218, 0.011
    alu = cached("mt_laptop", lambda: e2f.mat_metal("mt_laptop", (0.46, 0.47, 0.485), rough=0.40, aniso=0.0))
    blk = pm("mt_keys", (0.020, 0.021, 0.024), 0.5)
    bx(name + "_base", (W, D, T), (0, 0, 0.002 + T / 2), col, alu, r, 0.0028)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tm.cyl(f"{name}_foot{sx}{sy}", 0.005, 0, 0.0022, col, m["matte_black"], loc=(sx * 0.14, sy * 0.09, 0), parent=r, seg=20)
    z = 0.002 + T
    bx(name + "_well", (0.276, 0.100, 0.0003), (0, 0.034, z + 0.0001), col, pm("mt_well", (0.045, 0.046, 0.05), 0.6), r, 0)
    ks, u = [], 0.0180
    for row in range(5):
        y = 0.034 + 0.040 - row * 0.0188
        if row < 4:
            for i in range(15):
                ks.append(((u - 0.0026, 0.0160, 0.0012), ((i - 7) * u, y, z + 0.0009)))
        else:
            for x, w in ((-7, 1), (-6, 1), (-5, 1), (-4, 1), (0, 7), (4, 1), (5, 1), (6, 1), (7, 1)):
                ks.append(((w * u - 0.0026, 0.0160, 0.0012), (x * u if w == 1 else 0.0, y, z + 0.0009)))
    boxes(name + "_keys", ks, col, blk, r, 0.0004)
    bx(name + "_pad", (0.100, 0.060, 0.0004), (0, -0.064, z + 0.0001), col, pm("mt_pad", (0.36, 0.37, 0.385), 0.28, 0.6), r, 0.0001)
    hinge = tm.root_at(name + "_lid", (0, D / 2 - 0.004, z + 0.001), 0, col, r)
    hinge.rotation_euler = (rad(-17), 0, 0)
    rods(name + "_barrel", [((-W * 0.40, D / 2 - 0.004, z - 0.001), (W * 0.40, D / 2 - 0.004, z - 0.001), 0.0042)], col, blk, r, 16)
    LH = 0.206
    bx(name + "_lidback", (W, 0.0048, LH), (0, 0.0030, LH / 2), col, alu, hinge, 0.0018)
    bx(name + "_bezel", (W - 0.005, 0.0008, LH - 0.005), (0, 0.0003, LH / 2), col, pm("mt_bezel", (0.006, 0.006, 0.007), 0.15), hinge, 0)
    sw, sh, zc = W - 0.020, LH - 0.026, LH / 2 + 0.003
    def em(n, c, s):
        return cached("mt_" + n, lambda: e2f.mat_emission("mt_" + n, c, s)[0])
    y = -0.00025
    bx(name + "_screen", (sw, 0.0002, sh), (0, y, zc), col, em("screen", (0.018, 0.050, 0.100), 0.85), hinge, 0)
    bx(name + "_topbar", (sw, 0.0002, 0.016), (0, y - 0.0002, zc + sh / 2 - 0.008), col, em("topbar", (0.050, 0.110, 0.190), 0.9), hinge, 0)
    boxes(name + "_dots", [((0.0046, 0.0002, 0.0046), (-sw / 2 + 0.010 + i * 0.0085, y - 0.0004, zc + sh / 2 - 0.008)) for i in range(3)], col, em("dots", (0.30, 0.42, 0.55), 0.8), hinge)
    white = em("white", (0.92, 0.95, 1.0), 0.95)
    tm.label(name + "_title", title, tm.fit(title, sw * 0.80, 0.05), (0, y - 0.0004, zc + 0.030), col, white, hinge, extrude=0.00003)
    bw, bh, bz = sw * 0.74, 0.0175, zc - 0.022
    q = 0.0014
    boxes(name + "_barframe", [((bw + 4 * q, 0.0002, q), (0, y - 0.0003, bz + s * (bh / 2 + 1.5 * q))) for s in (-1, 1)] + [((q, 0.0002, bh + 4 * q), (s * (bw / 2 + 1.5 * q), y - 0.0003, bz)) for s in (-1, 1)], col, white, hinge)
    bm = bmesh.new()
    bm_box(bm, 0, bw, -0.0001, 0.0001, -bh / 2, bh / 2)
    bar = P(e2f._finish(name + "_bar", bm, col, 0, 0, [em("bar", (0.30, 0.66, 1.0), 0.95)]), hinge)
    bar.location = (-bw / 2, y - 0.0005, bz)
    boxes(name + "_foottext", [((w, 0.0002, 0.0034), (x, y - 0.0003, zc - 0.058)) for w, x in ((0.052, -0.050), (0.034, 0.000), (0.046, 0.046))], col, em("dim", (0.16, 0.25, 0.36), 0.9), hinge)
    return {"root": r, "lid": hinge, "bar": bar}


# ----------------------------------------------------------------------------- SIM


def mat_cab():
    """White gel-coated panels with fine seams (object X runs along the cab)."""
    def make():
        mat, nd, b = e2f.material("mt_cab", Roughness=0.26, **{"Coat Weight": 0.35, "Coat Roughness": 0.08})
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(e2f.object_coords(nd), sep.inputs[0])
        line = None
        for ax, ats in (("X", (-0.108, -0.060, -0.012, 0.030, 0.072, 0.112)), ("Z", (0.030, 0.094))):
            for a in ats:
                k = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", sep.outputs[ax], a)), 0.00042)
                line = k if line is None else nd.math("MAXIMUM", line, k)
        dirt = nd.noise(18.0, 5.0, 0.6, e2f.object_coords(nd))
        w = nd.mix(nd.math("MULTIPLY", dirt, 0.25), e2f.rgba(0.66, 0.665, 0.66), e2f.rgba(0.54, 0.545, 0.545))
        stripe = nd.math("MULTIPLY", nd.math("GREATER_THAN", sep.outputs["Z"], 0.0125), nd.math("LESS_THAN", sep.outputs["Z"], 0.0215))
        w = nd.mix(stripe, w, e2f.rgba(0.045, 0.115, 0.200))
        nd.set(b, "Base Color", nd.mix(line, w, e2f.rgba(0.12, 0.125, 0.13)))
        nd.set(b, "Normal", nd.bump(nd.math("SUBTRACT", 1.0, line), 0.4, 0.0006))
        return mat
    return cached("mt_cab", make)


def _cab_shell(col, parent, name):
    """The windowless cab: a boxy rear compartment that swells into the wide, rounded shell of the visual display.
    Forward is -X; z = 0 is the platform's top."""
    #        x      half width  z low   z high  squareness
    st = [(0.1300, 0.0520, 0.0060, 0.0980, 7), (0.1320, 0.0560, 0.0030, 0.1010, 8), (0.1280, 0.0580, 0.0005, 0.1035, 9), (0.0420, 0.0580, 0.0005, 0.1035, 9), (0.0340, 0.0590, 0.0005, 0.1045, 9),
          (0.0240, 0.0720, 0.0005, 0.1150, 8), (0.0140, 0.0860, 0.0005, 0.1270, 7), (0.0040, 0.0940, 0.0005, 0.1330, 6), (-0.0100, 0.0980, 0.0005, 0.1355, 6), (-0.0450, 0.0980, 0.0005, 0.1355, 6),
          (-0.0750, 0.0940, 0.0020, 0.1345, 5.5), (-0.1000, 0.0850, 0.0060, 0.1310, 5), (-0.1200, 0.0720, 0.0120, 0.1250, 4.5), (-0.1350, 0.0560, 0.0200, 0.1170, 4), (-0.1450, 0.0380, 0.0300, 0.1060, 3.5), (-0.1495, 0.0180, 0.0450, 0.0900, 3)]
    bm = bmesh.new()
    n, rings = 72, []
    for x, hw, z0, z1, e in st:
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            c, s = math.cos(a), math.sin(a)
            ring.append(bm.verts.new((x, hw * math.copysign(abs(c) ** (2 / e), c), (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(s) ** (2 / e), s))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    return P(e2f._finish(name, bm, col, 42, 0, [mat_cab()]), parent)


def rail(items, pts, h, r=0.0011, n_mid=1):
    """Handrail bars into `items`: posts at pts, a top bar and mid bars between them."""
    for p in pts:
        items.append((Vector(p), Vector(p) + Vector((0, 0, h)), r))
    for a, b in zip(pts, pts[1:]):
        for k in range(n_mid + 1):
            z = h * (1 - k / (n_mid + 1))
            items.append((Vector(a) + Vector((0, 0, z)), Vector(b) + Vector((0, 0, z)), r * (1.15 if k == 0 else 0.8)))


def simulator(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="sim"):
    """A full-motion flight simulator on a 0.66 x 0.42 base: windowless cab (forward = -X) on six hydraulic legs, an access
    tower with stairs and a bridge at the cab's rear, cabinets, cable trays. 0.34 tall.
    "cab": the empty that carries the platform and the cab (move and turn it a little; the legs follow by constraint)."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    dark = enamel("mt_sim_dark", (0.055, 0.062, 0.072), 0.42, 0.15)
    gray = enamel("mt_sim_gray", (0.24, 0.255, 0.27), 0.45, 0.1)
    lite = enamel("mt_sim_light", (0.50, 0.51, 0.51), 0.42, 0.1)
    blue = enamel("mt_sim_blue", (0.035, 0.095, 0.170), 0.38, 0.2)
    yel = pm("mt_sim_yellow", (0.58, 0.36, 0.03), 0.55)
    grip = pm("mt_grip", (0.05, 0.052, 0.056), 0.85)
    z0 = tb.board(col, r, name, 0.66, 0.42, 0.018)
    flo = cached("mt_simfloor", lambda: tb.flock("mt_simfloor", (0.34, 0.345, 0.35), (0.38, 0.385, 0.39), (0.42, 0.425, 0.43), 50.0, 0.02))
    bx(name + "_floor", (0.640, 0.400, 0.003), (0, 0, z0 + 0.0015), col, flo, r, 0.0008)
    z = z0 + 0.003
    cx = -0.090                       # the middle of the motion base
    # a painted safety line around the motion base
    w, d, t = 0.400, 0.370, 0.0032
    boxes(name + "_safety", [((w, t, 0.0003), (cx, s * d / 2, z + 0.00015)) for s in (-1, 1)] + [((t, d, 0.0003), (cx + s * w / 2, 0, z + 0.00015)) for s in (-1, 1)], col, yel, r)
    # the base frame: three pads joined by heavy beams
    RL, RU, ZL, ZU = 0.138, 0.090, z + 0.024, z + 0.118
    ang_low = [60 + 120 * i for i in range(3)]
    pads = [Vector((cx + RL * math.cos(rad(a)), RL * math.sin(rad(a)), 0)) for a in ang_low]
    for i, (a, p) in enumerate(zip(ang_low, pads)):
        o = bx(f"{name}_pad{i}", (0.040, 0.082, 0.007), (p.x, p.y, z + 0.0035), col, dark, r, 0.001)
        o.rotation_euler = (0, 0, rad(a))
        u, v = Vector((math.cos(rad(a)), math.sin(rad(a)), 0)), Vector((-math.sin(rad(a)), math.cos(rad(a)), 0))
        rods(f"{name}_bolts{i}", [(p + u * x + v * y + Vector((0, 0, z + 0.006)), p + u * x + v * y + Vector((0, 0, z + 0.0092)), 0.0022) for x in (-0.015, 0.015) for y in (-0.036, 0, 0.036)], col, m["alu"], r, 6)
    for i in range(3):
        a, b = pads[i], pads[(i + 1) % 3]
        mid, dr = (a + b) / 2, (b - a)
        L = dr.length - 0.060
        for q, (hh, ww, zz) in enumerate(((0.003, 0.018, z + 0.0015), (0.010, 0.005, z + 0.008), (0.003, 0.018, z + 0.0145))):
            o = bx(f"{name}_beam{i}{q}", (L, ww, hh), (mid.x, mid.y, zz), col, gray, r, 0.0004)
            o.rotation_euler = (0, 0, math.atan2(dr.y, dr.x))
    # the moving part
    cab = tm.root_at(name + "_cab", (cx, 0, ZU), 0, col, r)
    lows, ups = [], []
    for i, a in enumerate(ang_low):
        v = Vector((-math.sin(rad(a)), math.cos(rad(a)), 0))
        for s in (-1, 1):
            lows.append(pads[i] + v * s * 0.020 + Vector((0, 0, ZL)))
            b = a + s * 60 - s * 10               # the two legs of a foot lean apart to neighboring corners of the platform
            ups.append(Vector((RU * math.cos(rad(b)), RU * math.sin(rad(b)), 0)))
    legs = []
    knuckles = []
    for i, (lo, up) in enumerate(zip(lows, ups)):
        eL = e2f.empty(f"{name}_low{i}", lo, col)
        eU = e2f.empty(f"{name}_up{i}", up, col)
        for e in (eL, eU):
            e.empty_display_size = 0.01
        P(eL, r)
        P(eU, cab)
        for e, tgt in ((eL, eU), (eU, eL)):
            c = e.constraints.new("DAMPED_TRACK")
            c.target, c.track_axis = tgt, "TRACK_X"
        P(e2f.lathe(f"{name}_cyl{i}", [(0.006, 0), (0.006, 0.0066), (0.010, 0.0078), (0.016, 0.0078), (0.016, 0.0070), (0.064, 0.0070), (0.064, 0.0080), (0.071, 0.0080), (0.073, 0.0062), (0.073, 0)], 32, col, [blue], bevel=0.0003), eL)
        P(e2f.lathe(f"{name}_rodend{i}", [(0.004, 0), (0.004, 0.0052), (0.012, 0.0052), (0.014, 0.0040), (0.014, 0)], 24, col, [dark]), eU)
        P(e2f.lathe(f"{name}_rod{i}", [(0.012, 0), (0.012, 0.0036), (0.078, 0.0036), (0.078, 0)], 24, col, [chrome()]), eU)
        rods(f"{name}_port{i}", [((0.014, 0, 0.005), (0.014, 0, 0.0115), 0.0017), ((0.064, 0, 0.005), (0.064, 0, 0.0115), 0.0017), ((0.014, 0, 0.0108), (0.064, 0, 0.0108), 0.0010)], col, m["alu"], eL, 10)
        tm.ball(f"{name}_ballL{i}", 0.0072, (0, 0, 0), col, m["steel"], 20, eL)
        tm.ball(f"{name}_ballU{i}", 0.0062, (0, 0, 0), col, m["steel"], 20, eU)
        knuckles.append(((0.018, 0.018, 0.015), (lo.x, lo.y, z + 0.0125)))
        hub = Vector((cx + (lo.x - cx) * 0.07, lo.y * 0.07, z + 0.009))   # inside the manifold
        st0 = lo + (up + cab.location - lo).normalized() * 0.014 + Vector((0, 0, 0.005))
        q1, q2 = st0.lerp(hub, 0.30), st0.lerp(hub, 0.75)
        tm.wire(f"{name}_hose{i}", [st0, Vector((q1.x, q1.y, z + 0.020)), Vector((q2.x, q2.y, z + 0.004)), hub], 0.0016, col, m["matte_black"], r)
        legs.append((eL, eU))
    boxes(name + "_knuckles", knuckles, col, dark, r, 0.0012)
    # the hydraulic manifold in the middle
    bx(name + "_manifold", (0.050, 0.036, 0.018), (cx, 0, z + 0.009), col, gray, r, 0.0015)
    rods(name + "_accum", [((cx - 0.016 + 0.016 * i, 0, z + 0.016), (cx - 0.016 + 0.016 * i, 0, z + 0.046), 0.0062) for i in range(3)], col, lite, r, 24)
    # the platform: a ring of beams under a deck
    hexa = [(0.100 * math.cos(rad(a)), 0.100 * math.sin(rad(a))) for a in (10, 50, 130, 170, 250, 290)]
    hexa = [(0.100 * math.cos(rad(30 + 60 * i)), 0.096 * math.sin(rad(30 + 60 * i))) for i in range(6)]
    tm.slab(name + "_plat", hexa, 0.0045, 0.0125, col, dark, 0.0008, cab)
    bx(name + "_deck", (0.272, 0.112, 0.006), (-0.004, 0, 0.0155), col, gray, cab, 0.0008)
    bx(name + "_deck2", (0.120, 0.176, 0.006), (-0.046, 0, 0.0155), col, gray, cab, 0.0008)
    boxes(name + "_ribs", [((0.0035, 0.150, 0.010), (-0.096 + 0.024 * i, 0, 0.0105)) for i in range(5)] + [((0.0035, 0.100, 0.010), (0.040 + 0.024 * i, 0, 0.0105)) for i in range(4)], col, dark, cab)
    boxes(name + "_upk", [((0.016, 0.016, 0.010), (u.x, u.y, 0.0035)) for u in ups], col, dark, cab, 0.001)
    top = 0.0185
    c2 = tm.root_at(name + "_shellroot", (0, 0, top), 0, col, cab)
    _cab_shell(col, c2, name + "_shell")
    # rear door (on the cab's back face, toward the bridge), a side hatch, vents, roof units, grab rails
    bx(name + "_doorframe", (0.0030, 0.040, 0.082), (0.1328, 0, 0.044), col, dark, c2, 0.0008)
    bx(name + "_door", (0.0030, 0.034, 0.076), (0.1340, 0, 0.043), col, lite, c2, 0.0006)
    rods(name + "_doorbar", [((0.1365, -0.010, 0.040), (0.1365, 0.006, 0.040), 0.0010)], col, m["steel"], c2, 8)
    for s in (-1, 1):
        bx(f"{name}_hatch{s}", (0.032, 0.0012, 0.062), (0.088, s * 0.0581, 0.060), col, lite, c2, 0.0005)
        boxes(f"{name}_hatchpull{s}", [((0.003, 0.0022, 0.010), (0.0765, s * 0.0590, 0.060))], col, m["dark_steel"], c2)
        boxes(f"{name}_vents{s}", [((0.020, 0.0012, 0.0013), (0.056, s * 0.0584, 0.066 + 0.0032 * i)) for i in range(7)], col, dark, c2)
    bx(name + "_ac", (0.050, 0.062, 0.016), (0.085, 0, 0.111), col, lite, c2, 0.002)
    boxes(name + "_acslots", [((0.0016, 0.050, 0.0006), (0.066 + 0.0042 * i, 0, 0.1192)) for i in range(10)], col, dark, c2)
    bx(name + "_proj", (0.040, 0.110, 0.010), (-0.030, 0, 0.1390), col, lite, c2, 0.003)
    it = []
    for s in (-1, 1):
        rail(it, [(0.040, s * 0.046, 0.1030), (0.080, s * 0.046, 0.1030), (0.122, s * 0.046, 0.1030)], 0.016, 0.0008, 0)
    rods(name + "_roofrail", it, col, yel, c2, 8)
    # the signal light on the roof's rear edge
    lm = cached("mt_sim_light_mat", _mat_light)
    tm.cyl(name + "_lampfoot", 0.0078, 0.1185, 0.1225, col, m["matte_black"], loc=(0.116, 0, 0), parent=c2, seg=32)
    rods(name + "_lamppost", [((0.116, 0, 0.100), (0.116, 0, 0.1195), 0.0035)], col, m["matte_black"], c2, 12)
    lamp = tm.vlathe(name + "_lamp", [(0.1225, 0), (0.1225, 0.0066), (0.1300, 0.0066), (0.1335, 0.0054), (0.1355, 0.0030), (0.1361, 0)], 32, col, [lm], loc=(0.116, 0, 0), parent=c2)
    # the access tower and the bridge behind the cab
    zd = (ZU - z) + top + 0.004                       # the cab's floor above the base's floor
    bx0, bx1 = cx + 0.1335 + 0.007, 0.170               # the bridge: from a small gap behind the door to the tower
    bw = 0.050
    def grate(n, x0, x1, y0, y1, zt, par=r):
        bx(n, (x1 - x0, y1 - y0, 0.0022), ((x0 + x1) / 2, (y0 + y1) / 2, zt - 0.0011), col, grip, par, 0)
        boxes(n + "_edge", [((x1 - x0, 0.0024, 0.0062), ((x0 + x1) / 2, yy, zt - 0.0025)) for yy in (y0, y1)] + [((0.0024, y1 - y0, 0.0062), (xx, (y0 + y1) / 2, zt - 0.0025)) for xx in (x0, x1)], col, gray, par)
    zt = z + zd
    grate(name + "_bridge", bx0, bx1, -bw / 2, bw / 2, zt)
    tx0, tx1, ty = bx1, 0.250, 0.046
    grate(name + "_landing", tx0, tx1, -ty, ty, zt)
    posts = [((0.0052, 0.0052, zd - 0.004), (x, y, z + (zd - 0.004) / 2)) for x in (tx0 + 0.004, tx1 - 0.004) for y in (-ty + 0.004, ty - 0.004)]
    boxes(name + "_posts", posts, col, gray, r)
    br = []
    for y in (-ty + 0.004, ty - 0.004):
        br += [((tx0 + 0.004, y, z + 0.008), (tx1 - 0.004, y, zt - 0.010), 0.0012), ((tx1 - 0.004, y, z + 0.008), (tx0 + 0.004, y, zt - 0.010), 0.0012)]
    rods(name + "_brace", br, col, gray, r, 8)
    it, H = [], 0.034
    for s in (-1, 1):
        rail(it, [(bx0 + 0.003, s * bw / 2, zt), ((bx0 + bx1) / 2, s * bw / 2, zt), (bx1, s * bw / 2, zt)], H)
    rail(it, [(tx0, -bw / 2, zt), (tx0, -ty, zt), (tx1 - 0.030, -ty, zt)], H)
    rail(it, [(tx0, bw / 2, zt), (tx0, ty, zt), ((tx0 + tx1) / 2, ty, zt), (tx1, ty, zt), (tx1, 0, zt), (tx1, -ty, zt)], H)
    # the stairs: down along the front (-Y) side of the tower, toward +X... straight flight away from the landing
    n, run, sw = 11, 0.118, 0.030
    sx0 = tx1 - sw / 2 - 0.0005
    sy0 = -ty
    treads, strg = [], []
    avail = 0.400 / 2 - ty - 0.004
    run = min(run, avail)
    for i in range(n):
        treads.append(((sw, run / n * 1.15, 0.0016), (sx0, sy0 - run * (i + 0.5) / n, zt - zd * (i + 1) / (n + 1))))
    boxes(name + "_treads", treads, col, grip, r)
    for s in (-1, 1):
        a, b = Vector((sx0 + s * sw / 2, sy0, zt - 0.006)), Vector((sx0 + s * sw / 2, sy0 - run, z + 0.003))
        strg.append((a, b, 0.0026))
        pts = [a.lerp(b, q) for q in (0.0, 0.5, 0.97)]
        for p in pts:
            it.append((p, p + Vector((0, 0, H)), 0.0011))
        for k, q in ((1.0, 1.25), (0.5, 0.9)):
            it.append((pts[0] + Vector((0, 0, H * k)), pts[-1] + Vector((0, 0, H * k)), 0.0011 * q))
    rods(name + "_stringers", strg, col, gray, r, 8)
    rods(name + "_rails", it, col, yel, r, 8)
    # electrical cabinets along the back, and the ladder trays that feed the motion base
    for i, (x, hh) in enumerate(((0.045, 0.074), (0.086, 0.074), (0.127, 0.060))):
        y = 0.170
        bx(f"{name}_cabinet{i}", (0.038, 0.034, hh), (x, y, z + hh / 2), col, lite, r, 0.0012)
        boxes(f"{name}_cabdoor{i}", [((0.033, 0.0008, hh - 0.010), (x, y - 0.0172, z + hh / 2))], col, gray, r)
        boxes(f"{name}_cabvent{i}", [((0.022, 0.0012, 0.0011), (x, y - 0.0176, z + hh - 0.014 - 0.003 * k)) for k in range(4)], col, dark, r)
    tray_z = z + 0.006
    tr, cb = [], []
    runs = [((0.060, 0.150), (0.060, 0.050)), ((0.060, 0.050), (cx + 0.030, 0.012))]
    for a, b in runs:
        a, b = Vector((*a, tray_z)), Vector((*b, tray_z))
        q = (b - a).normalized()
        nrm = Vector((-q.y, q.x, 0))
        for s in (-1, 1):
            tr.append((a + nrm * s * 0.011, b + nrm * s * 0.011, 0.0013))
        L = (b - a).length
        for k in range(int(L / 0.010) + 1):
            p = a + q * (k * 0.010)
            tr.append((p - nrm * 0.011, p + nrm * 0.011, 0.0009))
    rods(name + "_tray", tr, col, m["alu"], r, 8)
    for k in range(5):
        o = -0.0072 + 0.0036 * k
        cb.append(tm.wire(f"{name}_cable{k}", [(0.060 + o, 0.152, tray_z + 0.014), (0.060 + o, 0.140, tray_z + 0.0028), (0.060 + o, 0.060, tray_z + 0.0028), (0.052, 0.044 + o, tray_z + 0.0030), (cx + 0.040, 0.014 + o, tray_z + 0.0028), (cx + 0.022, 0.010 + o, z + 0.014)],
                          0.0015, col, (m["matte_black"], blue, m["matte_black"], gray, m["matte_black"])[k], r))
    # the umbilical: cables that hang in a loop from the platform to the floor (fixed to the floor end; the top moves with the cab)
    return {"root": r, "cab": cab, "legs": legs, "light": lm, "lamp": lamp, "cx": cx, "rest": tuple(cab.location), "floor": z, "bridge": (bx0, bx1, -bw / 2, zt + H), "deck_z": zt}


def _mat_light():
    mat, nd, b = e2f.material("mt_sim_light", Roughness=0.22, **{"Coat Weight": 0.6})
    v = value(nd, "light", 0.0)
    nd.set(b, "Base Color", nd.mix(v, e2f.rgba(0.10, 0.12, 0.11), e2f.rgba(0.02, 0.45, 0.10)))
    nd.set(b, "Emission Color", e2f.rgba(0.02, 0.80, 0.12))
    nd.set(b, "Emission Strength", nd.math("MULTIPLY", v, 0.8))
    return mat


def month_block(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="month", n=10, w=0.092, h=0.098):
    """A calendar block: a pad of blank month sheets on a small walnut easel block; "crosses": n pairs of pen strokes, one a day."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    bx(name + "_base", (w + 0.014, 0.044, 0.011), (0, 0.006, 0.0055), col, walnut(), r, 0.0018)
    t = tm.root_at(name + "_pad", (0, -0.002, 0.0105), 0, col, r)
    t.rotation_euler = (rad(-14), 0, 0)
    bx(name + "_backing", (w + 0.006, 0.003, h + 0.006), (0, 0.0125, (h + 0.006) / 2), col, walnut(), t, 0.001)
    bx(name + "_sheets", (w, 0.011, h), (0, 0.0055, h / 2), col, page(), t, 0.0003)
    bx(name + "_header", (w, 0.0003, 0.019), (0, -0.0001, h - 0.0095), col, pm("mt_header", (0.040, 0.085, 0.150), 0.6), t, 0)
    bx(name + "_clip", (w + 0.002, 0.013, 0.0045), (0, 0.0055, h + 0.0005), col, brass(), t, 0.0008)
    gw, gh, top = w * 0.88, h - 0.032, h - 0.026
    nx, ny, lines = 7, 5, []
    for i in range(nx + 1):
        lines.append(((0.00045, 0.0002, gh), (-gw / 2 + gw * i / nx, -0.0001, top - gh / 2)))
    for j in range(ny + 1):
        lines.append(((gw, 0.0002, 0.00045), (0, -0.0001, top - gh * j / ny)))
    boxes(name + "_grid", lines, col, faint(), t)
    for j in range(ny):                         # dates as small gray ticks, not numerals
        boxes(f"{name}_dates{j}", [((0.0022, 0.0002, 0.0012), (-gw / 2 + gw * (i + 0.20) / nx, -0.0001, top - gh * (j + 0.16) / ny)) for i in range(nx)], col, faint(), t)
    cs = []
    for k in range(n):
        i, j = (k + 1) % 7, (k + 1) // 7
        x, zc = -gw / 2 + gw * (i + 0.52) / nx, top - gh * (j + 0.55) / ny
        a, b = gw / nx * 0.30, gh / ny * 0.30
        q = ((k * 37) % 7 - 3) * 0.0002
        cs.append([strip(f"{name}_x{k}a", (x - a, zc + b + q), (x + a, zc - b), 0.0013, 0.0002, col, pen(), t, -0.0004), strip(f"{name}_x{k}b", (x + a, zc + b), (x - a, zc - b - q), 0.0013, 0.0002, col, pen(), t, -0.0005)])
    return {"root": r, "crosses": cs, "size": (w, h)}


def cross_out(col, loc, w, h, mat, parent=None, name="cross", thick=0.017, yaw=0.0):
    """A flat two-stroke X facing -Y, w x h, its root at its middle."""
    r = tm.root_at(name, loc, yaw, col, parent)
    a = strip(name + "_1", (-w / 2, h / 2), (w / 2, -h / 2), thick, 0.0016, col, mat, r, 0.0)
    b = strip(name + "_2", (w / 2, h / 2), (-w / 2, -h / 2), thick, 0.0016, col, mat, r, -0.0022)
    return {"root": r, "strokes": [a, b]}


# ----------------------------------------------------------------------------- PROMISE


def plaque_easel(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="plaque", lines=("SAME PLANE", "SAME PILOTS", "NO SIMULATOR"), w=0.34, h=0.215):
    """A brass plaque on a walnut board, leaning on a small beech easel. "lines": empties at each line's middle (scale them)."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    be = tb.beech()
    T = 12.0
    lz = 0.060                                     # height of the easel's ledge
    t = tm.root_at(name + "_lean", (0, 0, 0), 0, col, r)
    t.rotation_euler = (rad(-T), 0, 0)
    items = []
    for s in (-1, 1):                               # two front legs, splayed
        items.append((Vector((s * 0.120, 0.006, 0.003)), Vector((s * 0.045, 0.006, 0.325)), 0.0058))
    items.append((Vector((-0.052, 0.006, 0.300)), Vector((0.052, 0.006, 0.300)), 0.0050))
    rods(name + "_legs", items, col, be, t, 16)
    bx(name + "_ledge", (0.290, 0.032, 0.010), (0, -0.012, lz - 0.005), col, be, t, 0.0015)
    bx(name + "_lip", (0.290, 0.005, 0.009), (0, -0.0265, lz + 0.0025), col, be, t, 0.0012)
    top = Vector((0, 0.006 * math.cos(rad(T)) + 0.300 * math.sin(rad(T)), 0.300 * math.cos(rad(T))))
    rods(name + "_strut", [(top + Vector((0, 0.004, 0)), Vector((0, 0.205, 0.0055)), 0.0055)], col, be, r, 16)
    pl = tm.root_at(name + "_plaque", (0, -0.0065, lz), 0, col, t)
    bx(name + "_board", (w, 0.012, h), (0, 0.0, h / 2), col, walnut(), pl, 0.003)
    pw, ph = w - 0.030, h - 0.030
    brs = cached("mt_plaque_brass", _mat_plaque)
    bx(name + "_brass", (pw, 0.003, ph), (0, -0.0072, h / 2), col, brs, pl, 0.0008)
    yb = -0.0088
    q = 0.0070
    boxes(name + "_line", [((pw - 2 * q, 0.0002, 0.0008), (0, yb, h / 2 + s * (ph / 2 - q))) for s in (-1, 1)] + [((0.0008, 0.0002, ph - 2 * q), (s * (pw / 2 - q), yb, h / 2)) for s in (-1, 1)], col, m["ink"], pl)
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        tb.disc_y(f"{name}_screw{i}", [(0, 0), (0, 0.0042), (0.0012, 0.0034), (0.0016, 0)], col, [m["steel"]], pl, (sx * (pw / 2 - 0.0135), yb + 0.0002, h / 2 + sz * (ph / 2 - 0.0135)), 24)
    size = min(tm.fit(s, pw - 0.040, 0.08, 0.60) for s in lines)
    size = min(size, 0.040)
    out = []
    for i, s in enumerate(lines):
        e = tm.root_at(f"{name}_l{i}", (0, yb - 0.0001, h / 2 + (1 - i) * ph * 0.275), 0, col, pl)
        tm.label(f"{name}_text{i}", s, size, (0, 0, 0), col, pm("mt_engraved", (0.028, 0.016, 0.008), 0.55), e, extrude=0.0002)
        out.append(e)
    return {"root": r, "lean": t, "plaque": pl, "lines": out}


def _mat_plaque():
    """Brushed brass: fine level scratches, a slight tarnish."""
    mat, nd, b = e2f.material("mt_plaque_brass", Metallic=1.0)
    co = e2f.object_coords(nd)
    mp = nd.new("ShaderNodeMapping", inputs={"Scale": (6.0, 1.0, 900.0)})
    nd.l.new(co, mp.inputs["Vector"])
    s = nd.noise(1.0, 3.0, 0.6, mp.outputs[0])
    big = nd.noise(9.0, 4.0, 0.6, co)
    nd.set(b, "Base Color", nd.mix(big, e2f.rgba(0.66, 0.46, 0.19), e2f.rgba(0.80, 0.60, 0.29)))
    nd.set(b, "Roughness", nd.math("ADD", 0.28, nd.math("MULTIPLY", s, 0.16)))
    nd.set(b, "Normal", nd.bump(s, 0.10, 0.0002))
    return mat


# ----------------------------------------------------------------------------- SIXTIES


def airstairs(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="stairs", top=0.034, width=0.019, run=0.052):
    """Wheeled passenger stairs: they climb toward +Y, whose top step is at height `top` at the root's y = 0."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    wh, bl = enamel("mt_stairs_white", (0.60, 0.60, 0.585), 0.35, 0.2), enamel("mt_stairs_blue", (0.035, 0.095, 0.170), 0.4, 0.2)
    n = 11
    land = 0.010
    tr = [((width, land, 0.0010), (0, -land / 2, top - 0.0005))]
    for i in range(n):
        tr.append(((width * 0.94, run / n * 1.1, 0.0008), (0, -land - run * (i + 0.5) / n, top - (top - 0.004) * (i + 1) / (n + 0.5))))
    boxes(name + "_treads", tr, col, pm("mt_grip", (0.05, 0.052, 0.056), 0.85), r)
    for s in (-1, 1):                               # solid side panels that rise with the steps
        x = s * width / 2
        pts = [(-land - run - 0.001, 0.0036), (-land, top - 0.0050), (0, top - 0.0050), (0, top + 0.0060), (-land, top + 0.0060), (-land - run - 0.001, 0.0125)]
        bm = bmesh.new()
        a, b = [bm.verts.new((x - 0.0004, y, z)) for y, z in pts], [bm.verts.new((x + 0.0004, y, z)) for y, z in pts]
        bm.faces.new(a)
        bm.faces.new(list(reversed(b)))
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((a[i], b[i], b[j], a[j]))
        P(e2f._finish(f"{name}_side{s}", bm, col, 0, 0, [wh]), r)
    it = []
    for s in (-1, 1):
        x = s * width / 2
        a, b, c = Vector((x, -land - run, 0.0125)), Vector((x, -land, top + 0.006)), Vector((x, 0, top + 0.006))
        up = Vector((0, 0, 0.0062))
        it += [(a + up, b + up, 0.0006), (b + up, c + up, 0.0006)] + [(a.lerp(b, q), a.lerp(b, q) + up, 0.0005) for q in (0, 0.33, 0.66, 1)] + [(c, c + up, 0.0005)]
    rods(name + "_handrails", it, col, m["steel"], r, 8)
    # chassis, struts, wheels
    boxes(name + "_chassis", [((width * 0.8, run + land, 0.0030), (0, -(run + land) / 2, 0.0052))], col, bl, r, 0.0004)
    st = [((s * width * 0.36, -0.006, 0.006), (s * width * 0.36, -0.006, top - 0.001), 0.0009) for s in (-1, 1)] + [((s * width * 0.36, -0.040, 0.006), (s * width * 0.36, -0.008, top - 0.004), 0.0008) for s in (-1, 1)]
    rods(name + "_struts", st, col, bl, r, 10)
    rods(name + "_wheels", [((s * width * 0.52 - 0.0011, y, 0.0036), (s * width * 0.52 + 0.0011, y, 0.0036), 0.0036) for s in (-1, 1) for y in (-0.008, -land - run + 0.012)], col, m["matte_black"], r, 24)
    rods(name + "_hubs", [((s * width * 0.52 - 0.0013, y, 0.0036), (s * width * 0.52 + 0.0013, y, 0.0036), 0.0017) for s in (-1, 1) for y in (-0.008, -land - run + 0.012)], col, m["alu"], r, 16)
    rods(name + "_tow", [((0, -land - run, 0.0045), (0, -land - run - 0.014, 0.0022), 0.0008)], col, m["steel"], r, 8)
    return {"root": r}


def baggage_cart(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="cart", seed=2, roof=True):
    """An open four-wheeled baggage cart with a canopy and suitcases, 0.040 long."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    L, W = 0.040, 0.021
    bl = enamel("mt_cart", (0.30, 0.31, 0.32), 0.45, 0.1)
    boxes(name + "_bed", [((L, W, 0.0016), (0, 0, 0.0076)), ((L * 0.9, 0.003, 0.002), (0, 0, 0.0060))], col, bl, r, 0.0003)
    rods(name + "_wheels", [((x, s * W * 0.44 - 0.001, 0.0032), (x, s * W * 0.44 + 0.001, 0.0032), 0.0032) for s in (-1, 1) for x in (-L * 0.33, L * 0.33)], col, m["matte_black"], r, 20)
    rods(name + "_hubs", [((x, s * W * 0.44 - 0.0012, 0.0032), (x, s * W * 0.44 + 0.0012, 0.0032), 0.0014) for s in (-1, 1) for x in (-L * 0.33, L * 0.33)], col, m["alu"], r, 12)
    rods(name + "_bar", [((L / 2, 0, 0.006), (L / 2 + 0.014, 0, 0.003), 0.0007)], col, m["steel"], r, 8)
    if roof:
        rods(name + "_posts", [((sx * L * 0.48, sy * W * 0.46, 0.008), (sx * L * 0.48, sy * W * 0.46, 0.030), 0.0006) for sx in (-1, 1) for sy in (-1, 1)], col, bl, r, 8)
        bx(name + "_roof", (L * 1.02, W * 1.05, 0.0010), (0, 0, 0.0305), col, enamel("mt_cart_roof", (0.58, 0.58, 0.565), 0.4, 0.1), r, 0.0003)
    rnd = random.Random(seed)
    cols = [(0.19, 0.085, 0.035), (0.045, 0.075, 0.110), (0.28, 0.20, 0.12), (0.08, 0.10, 0.09), (0.33, 0.27, 0.19)]
    k = 0
    for lay in range(2):
        x = -L * 0.44
        while x < L * 0.36:
            w = rnd.uniform(0.0055, 0.0085)
            for y in (-W * 0.22, W * 0.22):
                h = rnd.uniform(0.0055, 0.0068)
                z0 = 0.0084 + lay * 0.0069
                mt = enamel(f"mt_case{k % 5}", cols[k % 5], 0.55, 0.05)
                bx(f"{name}_case{k}", (w - 0.0006, W * 0.38, h), (x + w / 2, y, z0 + h / 2), col, mt, r, 0.0006)
                boxes(f"{name}_strap{k}", [((0.0006, W * 0.384, h + 0.0002), (x + w * q, y, z0 + h / 2)) for q in (0.3, 0.7)], col, m["matte_black"], r)
                k += 1
            x += w + 0.0003
    return {"root": r}


# ----------------------------------------------------------------------------- FIXES


def fix_card(col, text, loc=(0, 0, 0), yaw=0.0, parent=None, name="card", w=0.190, h=0.135):
    """A white card in a slotted walnut foot, leaning back a little; its text in the card's upper part."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    bx(name + "_foot", (w * 0.92, 0.030, 0.016), (0, 0.004, 0.008), col, walnut(), r, 0.0022)
    boxes(name + "_footline", [((w * 0.92 + 0.0006, 0.0306, 0.0012), (0, 0.004, 0.0115))], col, brass(), r)
    t = tm.root_at(name + "_card", (0, 0.002, 0.012), 0, col, r)
    t.rotation_euler = (rad(-7), 0, 0)
    bx(name + "_sheet", (w, 0.0018, h), (0, 0, h / 2), col, m["white_paper"], t, 0.0003)
    size = min(0.050, tm.fit(text, w - 0.03, 0.075))
    nl = text.count("\n") + 1
    tm.label(name + "_text", text, size, (0, -0.0011, h - 0.014 - size * 0.5 * nl), col, m["ink"], t, extrude=0.0001)
    q = 0.0055
    boxes(name + "_border", [((w - 2 * q, 0.0002, 0.0006), (0, -0.001, h / 2 + s * (h / 2 - q))) for s in (-1, 1)] + [((0.0006, 0.0002, h - 2 * q), (s * (w / 2 - q), -0.001, h / 2)) for s in (-1, 1)], col, m["ink"], t)
    return {"root": r, "card": t, "w": w, "h": h}


def check_mark(col, parent, loc, size, mat, name="check"):
    r = tm.root_at(name, loc, 0, col, parent)
    a = strip(name + "_1", (-0.42 * size, 0.02 * size), (-0.12 * size, -0.34 * size), size * 0.15, 0.0012, col, mat, r)
    b = strip(name + "_2", (-0.12 * size, -0.34 * size), (0.46 * size, 0.42 * size), size * 0.15, 0.0012, col, mat, r, -0.0001)
    return {"root": r, "strokes": [a, b]}


def coin_mesh():
    me = bpy.data.meshes.get("mt_coin")
    if me:
        return me
    R, T, n = 0.0125, 0.0022, 72
    bm = bmesh.new()
    prof = [(0, 0), (R * 0.84, 0), (R * 0.87, -0.00022), (R * 0.97, -0.00022), (R, 0.0001), (R, T - 0.0001), (R * 0.97, T + 0.00022), (R * 0.87, T + 0.00022), (R * 0.84, T), (0, T)]
    rings = []
    for i, (q, z) in enumerate(prof):
        if q == 0:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            reed = 0.00022 if i in (4, 5) else 0
            rings.append([bm.verts.new(((q - reed * (k % 2)) * math.cos(2 * math.pi * k / n), (q - reed * (k % 2)) * math.sin(2 * math.pi * k / n), z)) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[0], b[j], b[k]) if len(a) == 1 else ((a[k], a[j], b[0]) if len(b) == 1 else (a[k], a[j], b[j], b[k])))
    for z, s in ((T + 0.0001, 1), (-0.0001, -1)):     # a plain raised star in place of any real coin's design
        v = [bm.verts.new((R * (0.52 if i % 2 == 0 else 0.22) * math.sin(math.pi * i / 5), R * (0.52 if i % 2 == 0 else 0.22) * math.cos(math.pi * i / 5), z)) for i in range(10)]
        c = bm.verts.new((0, 0, z + s * 0.0004))
        for i in range(10):
            bm.faces.new((v[i], v[(i + 1) % 10], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("mt_coin")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(gold())
    return me


def coins(col, loc, n, parent=None, name="coins", seed=0):
    r = tm.root_at(name, loc, 0, col, parent)
    rnd = random.Random(seed)
    for i in range(n):
        o = e2f.link(bpy.data.objects.new(f"{name}_{i}", coin_mesh()), col)
        o.location = (rnd.uniform(-1, 1) * 0.0008, rnd.uniform(-1, 1) * 0.0008, 0.0003 + i * 0.00265)
        o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        P(o, r)
    return {"root": r}


def airframe_sheet(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="airframe", w=0.190, d=0.115):
    """A blueprint lying open with both ends curling up into rolls; a generic airliner drawn from above in white lines."""
    r = tm.root_at(name, loc, yaw, col, parent)
    bm = bmesh.new()
    rr, flat, prof = 0.0085, w / 2, []
    for i in range(61):                              # left roll (reversed), then the right one
        a = 2 * math.pi * 1.35 * (60 - i) / 60
        q = rr * (1 - 0.28 * (60 - i) / 60)
        prof.append((-flat - q * math.sin(a), rr - q * math.cos(a) + 0.0006))
    for i in range(61):
        a = 2 * math.pi * 1.35 * i / 60
        q = rr * (1 - 0.28 * i / 60)
        prof.append((flat + q * math.sin(a), rr - q * math.cos(a) + 0.0006))
    p = None
    for x, z in prof:
        v = (bm.verts.new((x, -d / 2, z)), bm.verts.new((x, d / 2, z)))
        if p:
            bm.faces.new((p[0], v[0], v[1], p[1]))
        p = v
    o = e2f._finish(name + "_paper", bm, col, 60, 0, [blue_paper()])
    sol = o.modifiers.new("t", "SOLIDIFY")
    sol.thickness, sol.offset = 0.0003, 0
    P(o, r)
    z = 0.0010
    S = 0.100                                        # the plane's length on the paper
    half = [(0.50, 0.0), (0.485, 0.020), (0.44, 0.038), (0.38, 0.047), (0.13, 0.047), (-0.08, 0.44), (-0.125, 0.44), (-0.055, 0.17), (-0.09, 0.047), (-0.32, 0.040), (-0.41, 0.17), (-0.455, 0.17), (-0.43, 0.022), (-0.50, 0.0)]
    out = [(x * S, y * S) for x, y in half] + [(x * S, -y * S) for x, y in reversed(half[1:-1])]
    it = [((*a, z), (*b, z), 0.00042) for a, b in zip(out, out[1:] + out[:1])]
    for s in (-1, 1):
        en = [(0.150, 0.125), (0.150, 0.180), (0.045, 0.175), (0.045, 0.130)]
        en = [(x * S, s * y * S) for x, y in en]
        it += [((*a, z), (*b, z), 0.00034) for a, b in zip(en, en[1:] + en[:1])]
    it += [((-0.060, 0, z), (0.062, 0, z), 0.00018), ((-0.05, 0.0495, z), (0.05, 0.0495, z), 0.00022), ((-0.05, 0.0470, z), (-0.05, 0.052, z), 0.00022), ((0.05, 0.0470, z), (0.05, 0.052, z), 0.00022)]
    bw, bd = w / 2 - 0.006, d / 2 - 0.0035
    it += [((-bw, -bd, z), (bw, -bd, z), 0.00022), ((bw, -bd, z), (bw, bd, z), 0.00022), ((bw, bd, z), (-bw, bd, z), 0.00022), ((-bw, bd, z), (-bw, -bd, z), 0.00022)]
    it += [((0.060, -bd, z), (0.060, -bd + 0.020, z), 0.00022), ((0.060, -bd + 0.020, z), (bw, -bd + 0.020, z), 0.00022), ((0.060, -bd + 0.010, z), (bw, -bd + 0.010, z), 0.00016)]
    rods(name + "_lines", it, col, chalk(), r, 6)
    return {"root": r}


def chip_board(col, loc=(0, 0, 0), yaw=0.0, parent=None, name="chip", w=0.085, d=0.066):
    """A black chip on a small dark-blue circuit board with gold tracks and a few parts; no lettering."""
    m = tm.mats()
    r = tm.root_at(name, loc, yaw, col, parent)
    pcb = pm("mt_pcb", (0.010, 0.032, 0.075), 0.30, **{"Coat Weight": 0.5})
    rods(name + "_feet", [((sx * (w / 2 - 0.005), sy * (d / 2 - 0.005), 0), (sx * (w / 2 - 0.005), sy * (d / 2 - 0.005), 0.0062), 0.0022) for sx in (-1, 1) for sy in (-1, 1)], col, brass(), r, 16)
    bx(name + "_board", (w, d, 0.0016), (0, 0, 0.0052), col, pcb, r, 0.0003)
    z = 0.0060
    s = 0.030
    bx(name + "_body", (s, s, 0.0042), (0, 0, z + 0.0029), col, pm("mt_chip", (0.014, 0.014, 0.016), 0.42), r, 0.0006)
    tm.cyl(name + "_dot", 0.0011, z + 0.0050, z + 0.00505, col, pm("mt_chipdot", (0.10, 0.10, 0.11), 0.6), loc=(-s / 2 + 0.0035, s / 2 - 0.0035, 0), parent=r, seg=20)
    pins, tracks = [], []
    n = 12
    for i in range(n):
        q = (i - (n - 1) / 2) * 0.0021
        for k in (-1, 1):
            pins += [((0.0011, 0.0030, 0.0005), (q, k * (s / 2 + 0.0018), z + 0.0004)), ((0.0011, 0.0006, 0.0022), (q, k * (s / 2 + 0.0004), z + 0.0014)),
                     ((0.0030, 0.0011, 0.0005), (k * (s / 2 + 0.0018), q, z + 0.0004)), ((0.0006, 0.0011, 0.0022), (k * (s / 2 + 0.0004), q, z + 0.0014))]
            L = 0.004 + 0.0011 * (i % 6)
            tracks += [((0.0006, L, 0.0001), (q, k * (s / 2 + 0.0030 + L / 2), z + 0.00005))]
            L = 0.006 + 0.0022 * ((i * 5) % 7)
            tracks += [((L, 0.0006, 0.0001), (k * (s / 2 + 0.0030 + L / 2), q, z + 0.00005)), ((0.0013, 0.0013, 0.00012), (k * (s / 2 + 0.0030 + L), q, z + 0.00006))]
    boxes(name + "_pins", pins, col, m["alu"], r)
    boxes(name + "_tracks", tracks, col, gold(), r)
    boxes(name + "_caps", [((0.0034, 0.0018, 0.0014), (x, y, z + 0.0007)) for x, y in ((-0.033, 0.024), (-0.027, 0.024), (0.030, -0.025), (0.024, -0.025), (0.033, 0.020))], col, pm("mt_smd", (0.30, 0.22, 0.14), 0.5), r, 0.0002)
    return {"root": r}
