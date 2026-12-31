"""GPS Down (video 17, photoreal remake): the parts of phone.py (the phone, its map, the five arcs, the model city, the
satellites, stopwatches and pins). Chapters import only `phone`, which re-exports everything here; the API notes are in
phone.py's docstring. Everything is procedural and generic: no people, logos, names or real designs.
"""
import math
import os
import random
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
from track_parts import P, bx, brass, cached, key, mat_glow, multi, pm, set_val, value, walnut  # noqa: E402

rad = math.radians

# GPS, GLONASS, Galileo, BeiDou, QZSS
SYSTEMS = ("GPS", "GLONASS", "GALILEO", "BEIDOU", "QZSS")
COLORS = ((0.03, 0.27, 0.90), (0.90, 0.13, 0.05), (0.95, 0.50, 0.02), (0.33, 0.10, 0.80), (0.03, 0.56, 0.16))
GRAY = (0.17, 0.175, 0.185)


def prop_driver(o, path, idx, src, prop, expr):
    """Drive o.path[idx] by src["prop"], called v in the expression."""
    d = o.driver_add(path, idx).driver
    v = d.variables.new()
    v.name = "v"
    v.targets[0].id = src
    v.targets[0].data_path = f'["{prop}"]'
    d.expression = expr


def set_prop(o, prop, v, frame=None):
    o[prop] = float(v)
    o.update_tag()
    if frame is not None:
        o.keyframe_insert(f'["{prop}"]', frame=frame)


# ----------------------------------------------------------------------------- the phone


PW, PH, PT, PR = 0.0735, 0.1560, 0.0084, 0.0115     # the phone: width, height, thickness, corner radius (meters)
SW, SH, SR = 34.6, 75.8, 9.6                         # the lit screen: half width, half height, corner radius (mm)
PANEL_Y = -52.0                                      # the map ends here (mm); the panel with the five bars is below
STEP = 4.0e-5                                        # height between two layers of the map


def rounded(w, h, r, n=10, cx=0.0, cy=0.0):
    """A rounded rectangle, counterclockwise."""
    r = min(r, w / 2, h / 2)
    pts = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            a = math.pi / 2 * (k + i / n)
            pts.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (h / 2 - r) + r * math.sin(a)))
    return pts


def loft(name, w, h, r, levels, col, mat, parent, smooth=50):
    """A slab with a shaped edge: levels = [(z, inset), ...] from the bottom up."""
    bm = bmesh.new()
    rings = [[bm.verts.new((x, y, z)) for x, y in rounded(w - 2 * q, h - 2 * q, max(0.0005, r - q))] for z, q in levels]
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return P(e2f._finish(name, bm, col, smooth, 0.0, [mat]), parent)


def clip(poly, region):
    """The part of a polygon inside a convex, counterclockwise region."""
    out = list(poly)
    for i in range(len(region)):
        (ax, ay), (bx_, by) = region[i - 1], region[i]
        ex, ey = bx_ - ax, by - ay
        if ex * ex + ey * ey < 1e-12:
            continue
        side = [ex * (y - ay) - ey * (x - ax) for x, y in out]
        new = []
        for k in range(len(out)):
            p, q, sp, sq = out[k - 1], out[k], side[k - 1], side[k]
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq)
                new.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            if sq >= 0:
                new.append(q)
        out = new
        if len(out) < 3:
            return []
    return out


def mat_screen(name, color, gray=False, strength=1.0):
    """A lit patch of the screen under its glass. Value "on" lights it; with gray, Value "lit" 1 = color, 0 = gray."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.055, **{"Base Color": e2f.gray(0.004), "Specular IOR Level": 0.25})
    c = e2f.rgba(*color)
    if gray:
        c = nd.mix(value(nd, "lit", 1.0), e2f.rgba(0.105, 0.115, 0.13), c)
    nd.set(bsdf, "Emission Color", c)
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", value(nd, "on", 1.0), strength))
    return mat


MAP = {"land": (0.80, 0.735, 0.60), "lot": (0.62, 0.54, 0.40), "park": (0.20, 0.52, 0.12), "tree": (0.09, 0.33, 0.06), "water": (0.055, 0.30, 0.82), "bank": (0.42, 0.60, 0.28),
       "case": (0.50, 0.46, 0.39), "street": (1.35, 1.32, 1.25), "main": (1.15, 0.52, 0.03), "mcase": (0.66, 0.31, 0.02), "panel": (0.018, 0.026, 0.045), "white": (1.35, 1.35, 1.32),
       "ui": (0.45, 0.48, 0.52)}
TURN = rad(8.0)          # the street grid is turned a little against the screen
MAIN_U = 2.0             # the main road


def uv(u, v):
    """Street-grid coordinates to screen millimeters."""
    return u * math.cos(TURN) - v * math.sin(TURN), u * math.sin(TURN) + v * math.cos(TURN)


def river_v(u):
    return -19.0 + 4.5 * math.sin(u / 17.0) - u * 0.10


DOT_ROAD = uv(MAIN_U, 25.0)
DOT_OFF = uv(-11.5, -36.0)


def map_mesh(col, parent, name, mats_):
    """The street map, the search field and the panel, in flat layers. Drawn in millimeters."""
    names = list(mats_)
    bm = bmesh.new()
    screen = rounded(2 * SW, 2 * SH, SR, 12)
    region = clip(screen, [(-99, PANEL_Y), (99, PANEL_Y), (99, 99), (-99, 99)])
    panel = clip(screen, [(-99, -99), (99, -99), (99, PANEL_Y), (-99, PANEL_Y)])

    def draw(poly, color, layer, reg=region):
        area = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))
        if area < 0:
            poly = poly[::-1]
        c = clip(poly, reg)
        q = []
        for p in c:
            if not q or abs(p[0] - q[-1][0]) + abs(p[1] - q[-1][1]) > 1e-4:
                q.append(p)
        if len(q) > 2 and abs(q[0][0] - q[-1][0]) + abs(q[0][1] - q[-1][1]) < 1e-4:
            q.pop()
        if len(q) < 3:
            return
        f = bm.faces.new([bm.verts.new((x / 1000, y / 1000, layer * STEP)) for x, y in q])
        f.material_index = names.index(color)

    def rect(u0, u1, v0, v1):
        return [uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)]

    def disc(x, y, r, n=28):
        return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

    rnd = random.Random(12)
    draw(screen, "land", 1)
    us = [-62, -44, -24, MAIN_U, 21, 40, 60]
    vs = [-78, -60, -44, 4, 25, 43, 60, 80]
    wide = {MAIN_U: 5.2, 25: 4.2}
    half = lambda q: wide.get(q, 2.7) / 2 + 0.9
    parks = {(1, 4), (4, 3), (3, 6)}
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            u0, u1, v0, v1 = us[i] + half(us[i]), us[i + 1] - half(us[i + 1]), vs[j] + half(vs[j]), vs[j + 1] - half(vs[j + 1])
            if (i, j) in parks:
                draw(rect(u0, u1, v0, v1), "park", 2)
                for _ in range(22):
                    draw(disc(*uv(rnd.uniform(u0 + 1.5, u1 - 1.5), rnd.uniform(v0 + 1.5, v1 - 1.5)), rnd.uniform(0.5, 1.1), 12), "tree", 3)
                if (i, j) == (1, 4):
                    draw([uv((u0 + u1) / 2 + 4.6 * math.cos(a / 14 * math.tau) * (1 + 0.15 * math.sin(a)), (v0 + v1) / 2 + 2.9 * math.sin(a / 14 * math.tau)) for a in range(14)], "water", 4)
                continue
            u = u0 + 0.5
            while u < u1 - 2.5:
                w = min(rnd.uniform(3.2, 6.8), u1 - 0.5 - u)
                v = v0 + 0.5
                while v < v1 - 2.5:
                    h = min(rnd.uniform(3.0, 6.5), v1 - 0.5 - v)
                    if rnd.random() < 0.86 and abs(v + h / 2 - river_v(u + w / 2)) > 9.6 + h / 2:
                        a, b = rnd.uniform(0, 0.5), rnd.uniform(0, 0.5)
                        if rnd.random() < 0.3 and w > 4 and h > 4:      # an L-shaped one
                            draw([uv(*q) for q in ((u + a, v + b), (u + w - 0.7, v + b), (u + w - 0.7, v + h * 0.45), (u + w * 0.45, v + h * 0.45), (u + w * 0.45, v + h - 0.7), (u + a, v + h - 0.7))], "lot", 2)
                        else:
                            draw(rect(u + a, u + w - 0.7, v + b, v + h - 0.7), "lot", 2)
                    v += h
                u += w
    for color, k, layer in (("case", 0.42, 5), ("street", 0.0, 6)):
        for v in vs:
            draw(rect(-90, 90, v - wide.get(v, 2.7) / 2 - k, v + wide.get(v, 2.7) / 2 + k), color, layer)
        for u in us:
            if u != MAIN_U:
                draw(rect(u - 1.35 - k, u + 1.35 + k, -110, 110), color, layer)
    n = 60      # quads, so that the clipping stays exact on the river's bends
    for color, k, layer in (("bank", 9.4, 7), ("water", 7.9, 8)):
        for i in range(n):
            a, b = -60 + 120 * i / n, -60 + 120 * (i + 1) / n
            draw([uv(a, river_v(a) - k), uv(b, river_v(b) - k), uv(b, river_v(b) + k), uv(a, river_v(a) + k)], color, layer)
    draw(rect(40 - 1.8, 40 + 1.8, -40, 0), "case", 9)
    draw(rect(40 - 1.3, 40 + 1.3, -40, 0), "street", 10)
    draw(rect(-44 - 1.8, -44 + 1.8, -40, 0), "case", 9)
    draw(rect(-44 - 1.3, -44 + 1.3, -40, 0), "street", 10)
    draw(rect(MAIN_U - 3.1, MAIN_U + 3.1, -110, 110), "mcase", 11)
    draw(rect(MAIN_U - 2.6, MAIN_U + 2.6, -110, 110), "main", 12)
    v = -108
    while v < 108:
        draw(rect(MAIN_U - 0.2, MAIN_U + 0.2, v, v + 2.2), "white", 13)
        v += 4.4
    # the phone's own controls: a plain search field, a round button, the panel
    draw(rounded(55.0, 8.4, 4.2, 10, 0, 62.0), "case", 14)
    draw(rounded(54.4, 7.8, 3.9, 10, 0, 62.0), "white", 15)
    draw(disc(-22.6, 62.3, 1.7), "ui", 16)
    draw(disc(-22.6, 62.3, 1.15), "white", 17)
    draw([(-21.7, 61.0), (-21.3, 61.4), (-20.3, 60.4), (-20.7, 60.0)], "ui", 16)
    draw(rounded(22, 1.3, 0.65, 6, -5.5, 62.0), "ui", 16)
    draw(disc(26.5, -43.5, 4.5), "case", 14)
    draw(disc(26.5, -43.5, 4.2), "white", 15)
    draw([(26.5, -40.9), (24.6, -45.7), (26.5, -44.6), (28.4, -45.7)], "main", 16)
    draw(panel, "panel", 14, screen)
    draw(rounded(11, 1.0, 0.5, 6, 0, PANEL_Y - 2.2), "ui", 15, screen)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for k in names:
        me.materials.append(mats_[k])
    return P(e2f.link(bpy.data.objects.new(name, me), col), parent)


def flat_disc(name, r0, r1, z, col, mat, parent, n=64, dash=0):
    """A flat ring (r0 > 0) or disc facing +Z; dash = number of dashes."""
    bm = bmesh.new()
    if dash:
        for k in range(dash):
            a = [math.tau * (k + 0.6 * i / 6) / dash for i in range(7)]
            bm.faces.new([bm.verts.new((r1 * math.cos(q), r1 * math.sin(q), z)) for q in a] + [bm.verts.new((r0 * math.cos(q), r0 * math.sin(q), z)) for q in reversed(a)])
    elif r0 <= 0:
        bm.faces.new([bm.verts.new((r1 * math.cos(math.tau * i / n), r1 * math.sin(math.tau * i / n), z)) for i in range(n)])
    else:
        a = [[bm.verts.new((r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z)) for i in range(n)] for r in (r0, r1)]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[0][i], a[1][i], a[1][j], a[0][j]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = P(e2f.link(bpy.data.objects.new(name, me), col), parent)
    o.visible_shadow = False
    return o


def mat_halo(name, face):
    """See-through blue, cut off at the edge of the map (measured in the phone's own space)."""
    mat, nd, out = tp.bare(name)
    tc = nd.new("ShaderNodeTexCoord")
    tc.object = face
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["Object"], sep.inputs[0])
    inside = nd.math("MULTIPLY", nd.math("LESS_THAN", nd.math("ABSOLUTE", sep.outputs["X"]), SW / 1000),
                     nd.math("MULTIPLY", nd.math("GREATER_THAN", sep.outputs["Y"], PANEL_Y / 1000), nd.math("LESS_THAN", sep.outputs["Y"], SH / 1000)))
    ob = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), ob.inputs[0])
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", ob.outputs["X"], 2.0), nd.math("POWER", ob.outputs["Y"], 2.0)))
    a = nd.mixf(nd.math("GREATER_THAN", r, 0.94), 0.30, 0.75)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(0.03, 0.24, 1.0), "Strength": 1.0})
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.set(mix, 0, nd.math("MULTIPLY", nd.math("MULTIPLY", a, inside), value(nd, "on", 1.0)))
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


# ----------------------------------------------------------------------------- the arcs


def mat_system(name, color, glow=0.55):
    """Enamel in a system's color; Value "lit": 1 = colored and glowing a little, 0 = gray."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.22, **{"Coat Weight": 0.6, "Coat Roughness": 0.05})
    v = value(nd, "lit", 1.0)
    c = nd.mix(v, e2f.rgba(*GRAY), e2f.rgba(*color))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Emission Color", e2f.rgba(*color))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", v, glow))
    return mat


# ----------------------------------------------------------------------------- the light projected on the city


class Projector:
    """Rings and spots of light that lie on whatever they fall on (ground, lawns, roofs), as from a projector overhead.
    It is one node group shared by every material of the city, so each control is one Value node in one place:
    fx fy (the fix), dim (the model under a lowered room light, 1 = normal), extra (ring 3's error), warn (ring 3 amber), grow0..grow3, dot, agree, ax ay."""

    def __init__(self, name, root, centers, fix, agree_at, agree_r=0.052):
        g = self.g = bpy.data.node_groups.new(name, "ShaderNodeTree")
        g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
        g.interface.new_socket("Fac", in_out="OUTPUT", socket_type="NodeSocketFloat")
        g.interface.new_socket("Dim", in_out="OUTPUT", socket_type="NodeSocketFloat")
        nd = e2f.Nodes(g)
        out = nd.new("NodeGroupOutput")
        tc = nd.new("ShaderNodeTexCoord")
        tc.object = root
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(tc.outputs["Object"], sep.inputs[0])
        x, y = sep.outputs["X"], sep.outputs["Y"]
        val = lambda n, v: value(nd, n, v)
        fx, fy = val("fx", fix[0]), val("fy", fix[1])

        def dist(ax, ay, bx_, by):
            dx, dy = nd.math("SUBTRACT", ax, bx_), nd.math("SUBTRACT", ay, by)
            return nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", dx, dx), nd.math("MULTIPLY", dy, dy)))

        def band(d, r, w, soft):      # 1 inside |d - r| < w, falling to 0 over `soft`
            q = nd.math("ABSOLUTE", nd.math("SUBTRACT", d, r))
            return nd.math("DIVIDE", nd.math("SUBTRACT", w + soft, q), soft, clamp=True)

        def disc(d, r, soft):
            return nd.math("DIVIDE", nd.math("SUBTRACT", nd.math("ADD", r, soft / 2), d), soft, clamp=True)

        color, fac = e2f.rgba(0, 0, 0), 0.0
        blue, amber = e2f.rgba(0.05, 0.42, 1.0), e2f.rgba(1.0, 0.33, 0.01)

        def over(c, a):
            nonlocal color, fac
            color = nd.mix(a, color, c)
            fac = nd.math("SUBTRACT", nd.math("ADD", fac, a), nd.math("MULTIPLY", fac, a))

        for i, (cx, cy) in enumerate(centers):
            r = dist(fx, fy, cx, cy)
            c = blue
            if i == 3:
                r = nd.math("ADD", r, val("extra", 0.0))
                c = nd.mix(val("warn", 0.0), blue, amber)
            grow = val(f"grow{i}", 0.0)
            r = nd.math("MULTIPLY", r, grow)
            d = dist(x, y, cx, cy)
            vis = nd.math("MULTIPLY", nd.math("SUBTRACT", grow, 0.02), 20.0, clamp=True)
            over(c, nd.math("MULTIPLY", nd.math("MAXIMUM", nd.math("MULTIPLY", band(d, r, 0.0015, 0.0100), 0.30), band(d, r, 0.0017, 0.0006)), vis))
        ag = val("agree", 0.0)
        d = dist(x, y, val("ax", agree_at[0]), val("ay", agree_at[1]))
        r = nd.math("MULTIPLY", ag, agree_r)
        vis = nd.math("MULTIPLY", ag, 20.0, clamp=True)
        over(e2f.rgba(0.03, 0.75, 0.16), nd.math("MULTIPLY", nd.math("MAXIMUM", nd.math("MULTIPLY", disc(d, r, 0.001), 0.28), band(d, r, 0.0016, 0.0006)), vis))
        d, k = dist(x, y, fx, fy), val("dot", 1.0)
        over(e2f.rgba(0.03, 0.30, 1.0), nd.math("MULTIPLY", disc(d, nd.math("MULTIPLY", k, 0.021), 0.001), 0.35))
        over(e2f.rgba(1, 1, 1), disc(d, nd.math("SUBTRACT", nd.math("MULTIPLY", k, 0.0132), 0.0004), 0.0006))
        over(e2f.rgba(0.01, 0.17, 1.0), disc(d, nd.math("SUBTRACT", nd.math("MULTIPLY", k, 0.0106), 0.0004), 0.0006))
        geo = nd.new("ShaderNodeNewGeometry")
        n = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(geo.outputs["Normal"], n.inputs[0])
        up = nd.math("ADD", 0.80, nd.math("MULTIPLY", nd.math("GREATER_THAN", n.outputs["Z"], 0.3), 0.20))      # the walls catch it too, a little weaker, so that a ring runs on over the houses
        nd.l.new(color, out.inputs["Color"])
        nd.l.new(val("dim", 1.0), out.inputs["Dim"])
        nd.l.new(nd.math("MULTIPLY", fac, up), out.inputs["Fac"])

    def on(self, nd, bsdf, base, strength=1.15):
        """Give a material this light: base is its own color (a socket or RGBA)."""
        n = nd.new("ShaderNodeGroup")
        n.node_tree = self.g
        nd.set(bsdf, "Base Color", nd.mix(n.outputs["Fac"], self.dimmed(nd, n, base), e2f.gray(0.01)))
        nd.set(bsdf, "Emission Color", n.outputs["Color"])
        nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", n.outputs["Fac"], strength))

    def dimmed(self, nd, n, base):
        s = nd.new("ShaderNodeVectorMath", operation="SCALE")
        nd.set(s, "Scale", n.outputs["Dim"])
        if isinstance(base, bpy.types.NodeSocket):
            nd.l.new(base, s.inputs[0])
        else:
            s.inputs[0].default_value = base[:3]
        return s.outputs[0]

    def set(self, name, v, frame=None):
        s = self.g.nodes[name].outputs[0]
        s.default_value = v
        if frame is not None:
            s.keyframe_insert("default_value", frame=frame)


# ----------------------------------------------------------------------------- the model city


BOARD = (0.70, 0.47)                  # the city's ground
GROUND_Z = 0.020                      # the streets' surface; lots are 1.4 mm higher
LOT = 0.0014
XS = (-0.350, -0.262, -0.172, -0.086, 0.0, 0.088, 0.176, 0.264, 0.350)
YS = (-0.235, -0.150, -0.066, 0.020, 0.106, 0.180, 0.235)
BIG = {0.0: 0.0200, -0.066: 0.0200}   # the two wide streets
SMALL = 0.0135
GREEN = {(2, 1), (5, 3), (0, 3)}      # parks
CORNER = (0.0, -0.066)                # where the two wide streets cross
OFF = (-0.129, -0.108)                # the middle of the lawn two blocks away


def width(q):
    return BIG.get(q, SMALL)


def bm_prism(bm, pts, z0, z1, mat=0, top=None):
    a = [bm.verts.new((x, y, z0)) for x, y in pts]
    b = [bm.verts.new((x, y, z1)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i])).material_index = mat
    bm.faces.new(b).material_index = mat if top is None else top


def rect4(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def city_mats(name, proj):
    out = {}

    def windows(nd, co, k=0.55):
        """0..1: rows of window bands on the walls, none on the roofs."""
        s = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(co, s.inputs[0])
        geo = nd.new("ShaderNodeNewGeometry")
        n = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(geo.outputs["Normal"], n.inputs[0])
        wall = nd.math("LESS_THAN", nd.math("ABSOLUTE", n.outputs["Z"]), 0.4)
        fl = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("FRACT", nd.math("DIVIDE", nd.math("SUBTRACT", s.outputs["Z"], GROUND_Z + LOT), 0.0036)), 0.55)), 0.24)
        mu = nd.math("GREATER_THAN", nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", nd.math("ADD", s.outputs["X"], s.outputs["Y"]), 3.0), 0.0034)), 0.30)
        return nd.math("MULTIPLY", nd.math("MULTIPLY", fl, mu), nd.math("MULTIPLY", wall, k))

    for k, c in {"white": (0.50, 0.49, 0.465), "wood": (0.42, 0.315, 0.20), "slate": (0.20, 0.225, 0.26), "brick": (0.33, 0.135, 0.080)}.items():
        mat, nd, bsdf = e2f.material(f"{name}_{k}", Roughness=0.55)
        co = e2f.object_coords(nd)
        w = windows(nd, co)
        c0 = nd.mix(nd.math("MULTIPLY", nd.noise(60.0, 4.0, 0.6, co), 0.35), e2f.rgba(*c), e2f.rgba(*[q * 0.72 for q in c]))
        proj.on(nd, bsdf, nd.mix(w, c0, e2f.rgba(0.035, 0.050, 0.070)))
        nd.set(bsdf, "Roughness", nd.mixf(w, 0.55, 0.12))
        out[k] = mat
    mat, nd, bsdf = e2f.material(f"{name}_asphalt", Roughness=0.80)
    co = e2f.object_coords(nd)
    proj.on(nd, bsdf, nd.mix(nd.noise(220.0, 5.0, 0.65, co), e2f.gray(0.050), e2f.gray(0.105)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(1500.0, 2.0, 0.5, co), 0.10, 0.0003))
    out["asphalt"] = mat
    mat, nd, bsdf = e2f.material(f"{name}_walk", Roughness=0.75)
    co = e2f.object_coords(nd)
    proj.on(nd, bsdf, nd.mix(nd.noise(160.0, 4.0, 0.6, co), e2f.rgba(0.30, 0.29, 0.27), e2f.rgba(0.40, 0.385, 0.355)))
    out["walk"] = mat
    mat, nd, bsdf = e2f.material(f"{name}_lawn", Roughness=0.95)
    co = e2f.object_coords(nd)
    proj.on(nd, bsdf, nd.mix(nd.noise(420.0, 5.0, 0.75, co), e2f.rgba(0.055, 0.125, 0.025), e2f.rgba(0.17, 0.27, 0.065)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(1800.0, 3.0, 0.7, co), 0.5, 0.0008))
    out["lawn"] = mat
    mat, nd, bsdf = e2f.material(f"{name}_paint", Roughness=0.6)
    proj.on(nd, bsdf, e2f.rgba(0.62, 0.61, 0.57))
    out["paint"] = mat
    mat, nd, bsdf = e2f.material(f"{name}_foliage", Roughness=0.95)
    co = e2f.object_coords(nd)
    proj.on(nd, bsdf, nd.mix(nd.noise(330.0, 4.0, 0.7, co), e2f.rgba(0.030, 0.085, 0.018), e2f.rgba(0.13, 0.24, 0.045)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(900.0, 3.0, 0.7, co), 0.9, 0.0015))
    out["foliage"] = mat
    return out


def city_ground(col, root, name, m, seed=4):
    """Streets, sidewalks, lawns, buildings, trees and cars, each kind one mesh."""
    rnd = random.Random(seed)
    W, D = BOARD
    z = GROUND_Z
    bx(name + "_foot", (W - 0.02, D - 0.02, 0.006), (0, 0, 0.003), col, pm("shadow_gap", (0.01, 0.01, 0.01), 0.7), root, 0)
    bx(name + "_tray", (W + 0.026, D + 0.026, 0.0150), (0, 0, 0.0035 + 0.0075), col, walnut(), root, 0.002)
    bx(name + "_street", (W, D, 0.004), (0, 0, z - 0.002), col, m["asphalt"], root, 0.0003)
    names = ["white", "wood", "slate", "brick"]
    B, walks, lawns = bmesh.new(), bmesh.new(), bmesh.new()
    trees, marks, cars = bmesh.new(), bmesh.new(), bmesh.new()

    def tree(x, y, s=1.0):
        s *= rnd.uniform(0.8, 1.2)
        q = Matrix.Translation((x, y, z + LOT + 0.0066 * s)) @ Matrix.Diagonal((1, 1, rnd.uniform(1.0, 1.35), 1))
        r = bmesh.ops.create_icosphere(trees, subdivisions=2, radius=0.0046 * s, matrix=q)
        for v in r["verts"]:
            v.co += Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))) * 0.00028
        bm_prism(trees, rect4(x - 0.0005, x + 0.0005, y - 0.0005, y + 0.0005), z + LOT, z + LOT + 0.004)

    def building(x0, x1, y0, y1, h, back):
        k = rnd.choices((0, 1, 2, 3), (6, 3, 2, 2.2))[0]
        b = z + LOT
        w, d = x1 - x0, y1 - y0
        t = 0.0007
        kind = rnd.random()
        if h > 0.027:                                   # a tower with a setback and a plant room
            h1 = h * rnd.uniform(0.55, 0.75)
            q = rnd.uniform(0.0025, 0.0045)
            bm_prism(B, rect4(x0, x1, y0, y1), b, b + h1, k)
            bm_prism(B, rect4(x0 + q, x1 - q, y0 + q, y1 - q), b + h1, b + h, k)
            bm_prism(B, rect4(x0 + w * 0.35, x1 - w * 0.3, y0 + d * 0.4, y1 - d * 0.3), b + h, b + h + 0.003, 2)
            return
        if kind < 0.22 and h < 0.016 and min(w, d) > 0.010:     # a pitched roof
            bm_prism(B, rect4(x0, x1, y0, y1), b, b + h * 0.75, k)
            zz, top = b + h * 0.75, b + h * 0.75 + min(w, d) * 0.34
            e = 0.0008
            if w > d:
                pts = [(x0 - e, y0 - e, zz), (x1 + e, y0 - e, zz), (x1 + e, y1 + e, zz), (x0 - e, y1 + e, zz), (x0 - e, (y0 + y1) / 2, top), (x1 + e, (y0 + y1) / 2, top)]
                fs = ((0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5))
            else:
                pts = [(x0 - e, y0 - e, zz), (x1 + e, y0 - e, zz), (x1 + e, y1 + e, zz), (x0 - e, y1 + e, zz), ((x0 + x1) / 2, y0 - e, top), ((x0 + x1) / 2, y1 + e, top)]
                fs = ((1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5))
            v = [B.verts.new(p) for p in pts]
            for f in fs:
                B.faces.new([v[i] for i in f]).material_index = 3 if k != 3 else 2
            return
        bm_prism(B, rect4(x0, x1, y0, y1), b, b + h, k)
        for r_ in (rect4(x0, x1, y0, y0 + t), rect4(x0, x1, y1 - t, y1), rect4(x0, x0 + t, y0 + t, y1 - t), rect4(x1 - t, x1, y0 + t, y1 - t)):    # the parapet
            bm_prism(B, r_, b + h, b + h + 0.0010, k)
        if w > 0.012 and d > 0.012:
            for _ in range(rnd.randint(1, 3)):
                px, py, s = rnd.uniform(x0 + 0.003, x1 - 0.006), rnd.uniform(y0 + 0.003, y1 - 0.006), rnd.uniform(0.0015, 0.0032)
                bm_prism(B, rect4(px, px + s, py, py + s * 0.8), b + h, b + h + 0.0014, 2)

    def split(x0, x1, y0, y1, depth):
        w, d = x1 - x0, y1 - y0
        if depth == 0 or max(w, d) < 0.022:
            return [(x0, x1, y0, y1)]
        q = rnd.uniform(0.40, 0.60)
        if w > d:
            return split(x0, x0 + w * q, y0, y1, depth - 1) + split(x0 + w * q, x1, y0, y1, depth - 1)
        return split(x0, x1, y0, y0 + d * q, depth - 1) + split(x0, x1, y0 + d * q, y1, depth - 1)

    for i in range(len(XS) - 1):
        for j in range(len(YS) - 1):
            ex = lambda q, s, lim: q + s * (0.0 if abs(q) >= lim - 1e-6 else width(q) / 2)
            x0, x1 = ex(XS[i], 1, W / 2), ex(XS[i + 1], -1, W / 2)
            y0, y1 = ex(YS[j], 1, D / 2), ex(YS[j + 1], -1, D / 2)
            walk = rounded(x1 - x0, y1 - y0, 0.0035, 4, (x0 + x1) / 2, (y0 + y1) / 2)
            bm_prism(walks, walk, z - 0.0005, z + LOT)
            g = 0.0048                                         # the sidewalk
            if (i, j) in GREEN:
                bm_prism(lawns, rounded(x1 - x0 - 2 * g, y1 - y0 - 2 * g, 0.004, 4, (x0 + x1) / 2, (y0 + y1) / 2), z + LOT - 0.0002, z + LOT + 0.0005)
                n = 0
                while n < 17:                                  # trees around the edge, the middle stays open
                    x, y = rnd.uniform(x0 + g + 0.004, x1 - g - 0.004), rnd.uniform(y0 + g + 0.004, y1 - g - 0.004)
                    if max(abs(x - (x0 + x1) / 2) / (x1 - x0), abs(y - (y0 + y1) / 2) / (y1 - y0)) > 0.31 and not (y < (y0 + y1) / 2 - 0.018):
                        tree(x, y, 1.15)
                        n += 1
                continue
            depth = 3 if rnd.random() < 0.7 else 2
            for a0, a1, b0, b1 in split(x0 + g, x1 - g, y0 + g, y1 - g, depth):
                cy = (b0 + b1) / 2
                far = min(1.0, max(0.0, (cy + 0.02) / 0.22))
                h = rnd.uniform(0.006, 0.0125) + far * rnd.uniform(0.001, 0.024)
                if rnd.random() < 0.10:                        # a small yard
                    tree((a0 + a1) / 2, cy)
                    tree((a0 + a1) / 2 + 0.006, cy + 0.004, 0.8)
                    continue
                q = 0.0009
                building(a0 + q, a1 - q, b0 + q, b1 - q, h, far)
            for _ in range(5):                                 # street trees
                if rnd.random() < 0.6:
                    x, y = rnd.uniform(x0 + 0.008, x1 - 0.008), rnd.choice((y0 + 0.0022, y1 - 0.0022))
                    tree(x, y, 0.55)
    # lane lines, crosswalks and cars
    zl = z + 0.00025
    flat = lambda bm, r_: bm.faces.new([bm.verts.new((x, y, zl)) for x, y in r_])
    colors = [pm("car_white", (0.55, 0.55, 0.54), 0.25), pm("car_red", (0.40, 0.03, 0.025), 0.25), pm("car_dark", (0.03, 0.035, 0.045), 0.25), pm("car_blue", (0.04, 0.12, 0.30), 0.25), pm("car_yellow", (0.65, 0.38, 0.03), 0.25)]

    def street(q, lines, lo, hi, vertical):
        put = (lambda a0, a1, b0, b1: rect4(b0, b1, a0, a1)) if vertical else (lambda a0, a1, b0, b1: rect4(a0, a1, b0, b1))
        cross = sorted(lines)
        w = width(q)
        for a, b in zip([lo] + cross, cross + [hi]):
            s, e = a + (width(a) / 2 if a != lo else 0) + 0.007, b - (width(b) / 2 if b != hi else 0) - 0.007
            t = s
            while t < e - 0.003:
                flat(marks, put(t, t + 0.0035, q - 0.00028, q + 0.00028))
                t += 0.0070
            for end, sgn, edge in ((a, 1, lo), (b, -1, hi)):   # crosswalks
                if end == edge:
                    continue
                c = end + sgn * (width(end) / 2 + 0.0030)
                n = int(w / 0.0024)
                for k in range(n):
                    o = q - w / 2 + (k + 0.5) * w / n
                    flat(marks, put(c - 0.0018, c + 0.0018, o - 0.0006, o + 0.0006))
            for _ in range(2):
                if rnd.random() < 0.62 and e - s > 0.02:
                    t, side = rnd.uniform(s + 0.004, e - 0.006), rnd.choice((-1, 1))
                    if vertical and abs(q) < 1e-6 and abs(t - CORNER[1]) < 0.04:
                        continue
                    o, k = q + side * w * 0.24, rnd.randrange(len(colors))
                    bm_prism(cars, put(t, t + 0.0052, o - 0.0012, o + 0.0012)[::-1 if vertical else 1], z + 0.0003, z + 0.0014, k)
                    bm_prism(cars, put(t + 0.0012, t + 0.0042, o - 0.0010, o + 0.0010)[::-1 if vertical else 1], z + 0.0014, z + 0.0021, 2)
    for x in XS[1:-1]:
        street(x, list(YS[1:-1]), -D / 2, D / 2, True)
    for y in YS[1:-1]:
        street(y, list(XS[1:-1]), -W / 2, W / 2, False)
    P(e2f._finish(name + "_buildings", B, col, 0, 0.0, [m[k] for k in names]), root)
    P(e2f._finish(name + "_walks", walks, col, 0, 0.0, [m["walk"]]), root)
    P(e2f._finish(name + "_lawns", lawns, col, 0, 0.0, [m["lawn"]]), root)
    P(e2f._finish(name + "_trees", trees, col, 60, 0.0, [m["foliage"]]), root)
    P(e2f._finish(name + "_marks", marks, col, 0, 0.0, [m["paint"]]), root)
    P(e2f._finish(name + "_cars", cars, col, 0, 0.0, colors), root)


# ----------------------------------------------------------------------------- satellites, stopwatches, pins


def hanging_satellite(col, parent, name, loc, scale=0.72, turn=0.0):
    """Solar Superstorm's small satellite model without its stand; its middle is at loc."""
    s = tp.satellite(col, (0, 0, 0), 0.0, None, name)
    b = s["body"]
    for o in [q for q in s["root"].children_recursive if q is not b and q not in b.children_recursive]:
        bpy.data.objects.remove(o, do_unlink=True)
    b.parent = parent
    b.location, b.scale = loc, (scale,) * 3
    b.rotation_euler = (rad(14), rad(turn * 0.35), rad(turn))
    bpy.data.objects.remove(s["root"], do_unlink=True)
    return b


def mat_dial(name):
    """A white enamel dial; Value "turns" (0..1) fills it with pale blue behind the hand."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.30, **{"Coat Weight": 0.5, "Coat Roughness": 0.05})
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), s.inputs[0])
    a = nd.math("DIVIDE", nd.math("ARCTAN2", s.outputs["X"], s.outputs["Y"]), math.tau)
    a = nd.math("FRACT", nd.math("ADD", a, 1.0))
    f = nd.math("LESS_THAN", a, value(nd, "turns", 0.0))
    c = nd.mix(f, e2f.rgba(0.66, 0.655, 0.63), e2f.rgba(0.10, 0.36, 0.80))
    nd.set(bsdf, "Base Color", c)
    return mat


def stopwatch(col, parent, name, loc, r=0.020, tilt=16.0):
    """A small stopwatch facing -Y; dict(root, hand, mat). The hand turns clockwise."""
    root = tm.root_at(name, loc, 0.0, col, parent)
    root.rotation_euler = (rad(90 - tilt), 0, 0)              # local z looks at the camera, y is up
    m = tm.mats()
    tm.vlathe(name + "_case", [(-0.0040, 0), (-0.0040, r * 0.86), (-0.0020, r * 1.06), (0.0016, r * 1.08), (0.0026, r * 1.02), (0.0026, r * 0.94), (0.0008, r * 0.92), (0.0008, 0)], 64, col, [brass()], parent=root)
    mat = mat_dial(name + "_dial")
    flat_disc(name + "_face", 0, r * 0.93, 0.0010, col, mat, root).visible_shadow = True

    def ticks(bm):
        for i in range(60):
            a, big = math.tau * i / 60, i % 5 == 0
            q = Matrix.Rotation(-a, 4, "Z")
            w, h = (0.00042, 0.0032) if big else (0.00018, 0.0016)
            bm.faces.new([bm.verts.new(q @ Vector((x, y, 0.00115))) for x, y in ((-w, r * 0.89 - h), (w, r * 0.89 - h), (w, r * 0.89), (-w, r * 0.89))])
    multi(name + "_ticks", ticks, col, m["ink"], root)
    hand = tm.root_at(name + "_hand", (0, 0, 0.0016), 0.0, col, root)
    red = pm("watch_red", (0.55, 0.025, 0.012), 0.35)
    tm.slab(name + "_needle", [(-0.00055, -r * 0.22), (0.00055, -r * 0.22), (0.00030, r * 0.80), (-0.00030, r * 0.80)], 0.0, 0.0003, col, red, 0.0, hand)
    tm.cyl(name + "_hub", 0.0013, 0.0, 0.0008, col, red, parent=hand, seg=20)
    tm.rod(name + "_stem", (0, r * 1.04, -0.0005), (0, r * 1.24, -0.0005), r * 0.10, col, brass(), root, 16)
    tm.rod(name + "_crown", (0, r * 1.22, -0.0005), (0, r * 1.42, -0.0005), r * 0.19, col, brass(), root, 20)
    return {"root": root, "hand": hand, "mat": mat}


def position_pin(col, parent, name, color, loc, h=0.076, r=0.0160):
    """A turned map pin: a round head running down to a point, a white disc on its face. dict(root, mat)."""
    root = tm.root_at(name, loc, 0.0, col, parent)
    mat = mat_system(name + "_m", color, 0.18)
    zc = h - r
    s = math.sqrt(zc * zc - r * r) / zc                      # the cone touches the ball without a crease
    pts = [(0.0, 0.0), (0.0007, 0.00055)]
    n = 26
    a0 = -math.asin(r / zc)
    pts += [(zc + r * math.sin(a), r * math.cos(a)) for a in [a0 + (math.pi / 2 - a0) * i / n for i in range(n)]] + [(h, 0.0)]
    del s
    tm.vlathe(name + "_body", pts, 64, col, [mat], parent=root)
    white = pm("pin_white", (0.70, 0.69, 0.66), 0.35)
    q = tm.root_at(name + "_eye", (0, 0, zc), 0.0, col, root)
    q.rotation_euler = (rad(90 - 30), 0, 0)                   # turned up a little, toward the camera
    zr = 0.0068
    k = math.sqrt(r * r - zr * zr)
    tm.vlathe(name + "_disc", [(k - 0.001, 0), (k - 0.001, zr), (r + 0.0001, zr), (r + 0.0005, zr - 0.0005), (r + 0.0005, 0)], 40, col, [white], parent=q)
    return {"root": root, "mat": mat}


def mat_cover(name):
    """Black glass that clears as Value "on" goes from 0 to 1."""
    mat, nd, out = tp.bare(name)
    b = nd.new("ShaderNodeBsdfPrincipled", inputs={"Base Color": e2f.gray(0.004), "Roughness": 0.05})
    tr, mix = nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader")
    nd.set(mix, 0, nd.math("MINIMUM", value(nd, "on", 1.0), 1.0))
    nd.l.new(b.outputs[0], mix.inputs[1])
    nd.l.new(tr.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat
