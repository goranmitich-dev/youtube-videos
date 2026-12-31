"""GPS Down (video 17), set OUTDOORS: the parts of towers.py (cell towers, clocks, cabinets, the service van, the laptop,
the fork's road and signs). See towers.py for the set and its API. Meters; everything is generic and unlettered.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
_d = os.path.abspath(os.path.join(HERE, "..", "solarstorm"))
if _d not in sys.path:
    sys.path.append(_d)
import yard_parts as Y  # noqa: E402
from yard_parts import M, P, e2f, gray, rgba  # noqa: E402

BLUE = (0.05, 0.36, 1.0)
GREEN = (0.004, 0.62, 0.045)
GOLD = (1.0, 0.56, 0.10)
SLOT_COLORS = [(0.03, 0.30, 0.95), (1.0, 0.42, 0.02), (0.03, 0.62, 0.20), (0.90, 0.10, 0.36)]


def value(nd, name, v=0.0):
    """The material's Value node `name` (made on first use); returns its output socket."""
    n = nd.n.get(name)
    if n is None:
        n = nd.new("ShaderNodeValue")
        n.name = n.label = name
        n.outputs[0].default_value = v
    return n.outputs[0]


def attr(nd, name, out="Fac"):
    return nd.new("ShaderNodeAttribute", attribute_name=name).outputs[out]


def surface(nd):
    return next(n for n in nd.n if n.type == "OUTPUT_MATERIAL").inputs["Surface"]


def see_through(mat, alpha):
    """Mix what the material shows with nothing, by the socket alpha."""
    nd = e2f.Nodes(mat.node_tree)
    s = surface(nd)
    src = s.links[0].from_socket
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(alpha, mx.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    nd.l.new(src, mx.inputs[2])
    nd.l.new(mx.outputs[0], s)
    mat.cycles.emission_sampling = "NONE"


def set_attr(me, name, vals):
    a = me.attributes.new(name, "FLOAT", "POINT")
    a.data.foreach_set("value", np.asarray(vals, np.float32))


def round_path(pts, r=0.25, n=5):
    """The points with their corners rounded."""
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        d0, d1 = a - b, c - b
        k = min(r, d0.length * 0.45, d1.length * 0.45)
        p, q = b + d0.normalized() * k, b + d1.normalized() * k
        for i in range(n + 1):
            t = i / n
            out.append(p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t ** 2)
    return out + [pts[-1]]


def tube_path(name, col, pts, r, mat, n=10):
    """A smooth tube along the points, with the attribute "u" = meters from its start."""
    pts = [Vector(p) for p in pts]
    vs, us, fs, u = [], [], [], 0.0
    side = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is None:
            side = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
        side = (side - d * side.dot(d)).normalized()
        up = d.cross(side)
        u += (p - pts[i - 1]).length if i else 0.0
        for k in range(n):
            a = 2 * math.pi * k / n
            vs.append(tuple(p + side * (r * math.cos(a)) + up * (r * math.sin(a))))
            us.append(u)
    for i in range(len(pts) - 1):
        for k in range(n):
            fs.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    me.materials.append(mat)
    set_attr(me, "u", us)
    return e2f.link(bpy.data.objects.new(name, me), col), u


# ----------------------------------------------------------------------------- glowing materials


def mat_cable():
    """The GPS cable: blue light with brighter pulses running along it (gps = 1), dead gray (gps = 0)."""
    mat, nd, bsdf = e2f.material("gps_cable", Roughness=0.45, **{"Emission Color": rgba(*BLUE)})
    on, ph = value(nd, "gps", 1.0), value(nd, "flow", 0.0)
    fr = nd.math("FRACT", nd.math("DIVIDE", nd.math("SUBTRACT", attr(nd, "u"), ph), 1.5))
    pulse = nd.math("POWER", fr, 5.0)
    nd.set(bsdf, "Base Color", nd.mix(on, rgba(0.20, 0.205, 0.21), rgba(0.02, 0.12, 0.40)))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", on, nd.math("ADD", 0.9, nd.math("MULTIPLY", pulse, 5.0))))
    mat.cycles.emission_sampling = "NONE"
    return mat


def mat_lamp(name, color, vname, strength, v=0.0, dark=0.05):
    """A lens that glows with the Value node `vname`; at 0 it is dark tinted plastic."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.2, **{"Emission Color": rgba(*color), "Coat Weight": 0.6})
    on = value(nd, vname, v)
    nd.set(bsdf, "Base Color", nd.mix(on, rgba(*[0.02 + dark * c for c in color]), rgba(*[0.5 * c for c in color])))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", on, strength))
    return mat


def mat_slots(spans):
    """The transmission blocks: colored light, seen only between the towers (spans = [(x0, x1)], world x)."""
    out = []
    for i, c in enumerate(SLOT_COLORS):
        mat, nd, bsdf = e2f.material(f"slot_{i}", Roughness=0.6, **{"Specular IOR Level": 0.15, "Base Color": rgba(*[0.60 * k for k in c]), "Emission Color": rgba(*c)})
        nd.set(bsdf, "Emission Strength", 0.42)
        x = P._sep(nd, nd.new("ShaderNodeNewGeometry").outputs["Position"])["X"]
        a = 0.0
        for x0, x1 in spans:
            k = nd.math("MULTIPLY", Y.smooth(nd, x, x0, x0 + 0.9), nd.math("SUBTRACT", 1.0, Y.smooth(nd, x, x1 - 0.9, x1)))
            a = k if a == 0.0 else nd.math("MAXIMUM", a, k)
        see_through(mat, nd.math("MULTIPLY", nd.math("MULTIPLY", a, 0.94), value(nd, "slots", 0.0)))
        out.append(mat)
    return out


def mat_waves(center, reach, wavelength=26.0):
    """Rings of light spreading over the ground from `center`; "wave_phase" in meters."""
    mat, _ = e2f.mat_emission("long_waves", (1.0, 0.44, 0.075), 1.25)
    nd = e2f.Nodes(mat.node_tree)
    s = P._sep(nd, nd.new("ShaderNodeNewGeometry").outputs["Position"])
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", nd.math("SUBTRACT", s["X"], center[0]), 2.0), nd.math("POWER", nd.math("SUBTRACT", s["Y"], center[1]), 2.0)))
    fr = nd.math("FRACT", nd.math("DIVIDE", nd.math("SUBTRACT", r, value(nd, "wave_phase")), wavelength))
    d = nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", fr, 0.5)), wavelength)     # meters from the crest
    crest = nd.math("SUBTRACT", 1.0, Y.smooth(nd, d, 0.35, 1.3))
    glow = nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, Y.smooth(nd, d, 0.5, 8.0)), 0.30)
    a = nd.math("MAXIMUM", nd.math("MULTIPLY", crest, 0.9), glow)
    a = nd.math("MULTIPLY", a, nd.math("MULTIPLY", Y.smooth(nd, r, 4.0, 14.0), nd.math("SUBTRACT", 1.0, Y.smooth(nd, r, reach - 26.0, reach))))
    see_through(mat, nd.math("MULTIPLY", a, value(nd, "waves", 0.0)))
    return mat


def mat_screen():
    """The laptop's picture: a dark window with plain bars; a green progress bar fills with "progress"."""
    mat, nd, bsdf = e2f.material("laptop_screen", Roughness=0.12, **{"Base Color": gray(0.006)})
    s = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["UV"])
    u, v = s["X"], s["Y"]

    def rect(u0, u1, v0, v1):
        a = nd.math("MULTIPLY", nd.math("GREATER_THAN", u, u0), nd.math("LESS_THAN", u, u1))
        return nd.math("MULTIPLY", a, nd.math("MULTIPLY", nd.math("GREATER_THAN", v, v0), nd.math("LESS_THAN", v, v1)))

    c = nd.mix(rect(0.0, 1.0, 0.0, 1.0), gray(0), rgba(0.020, 0.050, 0.095))
    c = nd.mix(rect(0.0, 1.0, 0.90, 1.0), c, rgba(0.10, 0.20, 0.32))
    c = nd.mix(rect(0.06, 0.94, 0.34, 0.82), c, rgba(0.008, 0.020, 0.040))
    for i, w in enumerate((0.52, 0.70, 0.40, 0.62)):
        c = nd.mix(rect(0.10, 0.10 + w, 0.72 - i * 0.10, 0.755 - i * 0.10), c, rgba(0.30, 0.55, 0.75))
    c = nd.mix(rect(0.06, 0.94, 0.13, 0.24), c, rgba(0.05, 0.07, 0.09))
    fill = nd.math("ADD", 0.06, nd.math("MULTIPLY", value(nd, "progress", 0.0), 0.88))
    c = nd.mix(nd.math("MULTIPLY", rect(0.06, 0.94, 0.13, 0.24), nd.math("LESS_THAN", u, fill)), c, rgba(0.04, 0.85, 0.20))
    nd.set(bsdf, "Emission Color", c)
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", value(nd, "laptop", 1.0), 1.5))
    mat.cycles.emission_sampling = "NONE"
    return mat


# ----------------------------------------------------------------------------- the cell tower


def tower(col, name, x, y, H=26.0, seed=0):
    """A square lattice cell tower: two levels of panel antennas, a microwave drum, a ladder, a lightning rod.
    Its front face is toward -Y; half width at height z = half_width(z, H)."""
    g = P.Geo()
    S_, C_, A_, W_, K_ = range(5)
    zs = [(0.35, 3.0), (6.0, 2.45), (12.0, 1.9), (18.0, 1.4), (H, 1.05)]
    for (a, w0), (b, w1) in zip(zs, zs[1:]):
        Y.lat_mast(g, x, y, a, b, w0, w1, 1.5 if a < 12 else 1.2, 0.13 if a < 12 else 0.10, S_)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((x + sx * 1.5, y + sy * 1.5, 0.12), (0.75, 0.75, 0.5), C_)
            g.box((x + sx * 1.5, y + sy * 1.5, 0.38), (0.34, 0.34, 0.03), S_)
    # ladder and feeder cables on the right-hand side
    for sy in (-0.2, 0.2):
        g.beam((x + 1.52, y + sy, 0.4), (x + 0.58, y + sy, H), 0.045, S_)
    for i in range(int((H - 0.6) / 0.6)):
        z = 0.7 + i * 0.6
        xx = x + 1.52 - 0.94 * (z - 0.4) / (H - 0.4)
        g.beam((xx, y - 0.2, z), (xx, y + 0.2, z), 0.03, S_)
    for i in range(6):
        yy = y + 0.30 + i * 0.055
        g.tube((x + 1.50, yy, 0.5), (x + 0.56, yy, H - 2.5), 0.022, K_, 6)
    for lvl, z in enumerate((H - 1.0, H - 4.6)):
        R = 1.75
        for k in range(3):                                   # three sectors
            a = math.radians(-90 + 120 * k + (18 * lvl))
            u, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            c = Vector((x, y, z))
            for dz in (-0.55, 0.55):
                g.beam(c + u * 0.4 + Vector((0, 0, dz)), c + u * R + Vector((0, 0, dz)), 0.07, S_)
                g.tube(c + u * R - t * 1.45 + Vector((0, 0, dz)), c + u * R + t * 1.45 + Vector((0, 0, dz)), 0.045, S_, 8)
            for j in (-1, 0, 1):
                p = c + u * (R + 0.08) + t * (j * 1.25)
                g.tube(p - Vector((0, 0, 1.15)), p + Vector((0, 0, 1.15)), 0.04, S_, 8)
                h = (2.1, 1.7, 2.1)[j + 1] if lvl == 0 else (1.7, 2.1, 1.7)[j + 1]
                g.box(tuple(p + u * 0.22), (0.17, 0.34, h), A_, yaw=a)
                g.box(tuple(p + u * 0.10 + Vector((0, 0, 0.5))), (0.12, 0.10, 0.12), S_, yaw=a)
                g.box(tuple(p - u * 0.20 - Vector((0, 0, 0.35))), (0.20, 0.32, 0.55), W_, yaw=a)
                g.hose(p + u * 0.20 - Vector((0, 0, h / 2)), p - u * 0.2 - Vector((0, 0, 0.62)), 0.25, 0.014, K_, 6, 5)
        for sx in (-1, 1):                                   # the ring that carries them
            g.beam((x - 0.6, y + sx * 0.6, z - 0.55), (x + 0.6, y + sx * 0.6, z - 0.55), 0.08, S_)
    zd = 17.8 - 0.9 * (seed % 2)
    c, u = Vector((x + (0.75 if seed % 2 else -0.75), y - 0.45, zd)), Vector((0.45 if seed % 2 else -0.45, -0.9, 0)).normalized()
    Y.rev(g, c, u, [(0, 0.20), (0.12, 0.50), (0.16, 0.55), (0.50, 0.55), (0.53, 0.50), (0.56, 0.0)], 28, A_)
    g.tube((x, y, H), (x, y, H + 2.2), 0.03, S_, 8, r2=0.012)
    return g.finish(name, col, [M("galv_far"), M("conc"), Y.add_air(_antenna()), M("gray_paint"), M("black")], smooth=True, angle=35)


def half_width(z, H=26.0):
    zs = [(0.35, 3.0), (6.0, 2.45), (12.0, 1.9), (18.0, 1.4), (H, 1.05)]
    for (a, w0), (b, w1) in zip(zs, zs[1:]):
        if z <= b:
            return (w0 + (w1 - w0) * (z - a) / (b - a)) / 2
    return zs[-1][1] / 2


def _antenna():
    m = bpy.data.materials.get("antenna_radome")
    return m or e2f.mat_plain("antenna_radome", (0.50, 0.51, 0.50), rough=0.5)


# ----------------------------------------------------------------------------- the clock


def clock(col, name, center, R, back=0.6):
    """A big round station clock facing -Y; its back stands `back` m in front of center.y + 0. Hands turn clockwise
    with a positive rotation about Y. Returns {"root", "second", "minute", "hour"} (empties at the hub)."""
    x, y, z = center
    root = e2f.empty(name, center, col)
    f = Vector((0, -1, 0))
    g = P.Geo()
    RIM, FACE, INK, STEEL, GLOW = range(5)
    d = 0.42
    Y.rev(g, (0, 0, 0), f, [(0.0, 0.0), (0.0, R * 0.92), (0.06, R * 1.0), (d, R * 1.0), (d + 0.05, R * 0.985), (d + 0.05, R * 0.935), (d - 0.05, R * 0.925), (d - 0.05, 0.0)], 96, RIM, caps=False)
    Y.rev(g, (0, 0, 0), f, [(d - 0.045, R * 0.925), (d - 0.045, 0.0)], 96, FACE, caps=False)
    yf = -(d - 0.040)
    for i in range(60):
        a = 2 * math.pi * i / 60
        u, t = Vector((math.sin(a), 0, math.cos(a))), Vector((math.cos(a), 0, -math.sin(a)))
        big = i % 5 == 0
        r0, r1, w = (R * 0.68, R * 0.87, R * (0.036 if i % 15 else 0.055)) if big else (R * 0.81, R * 0.87, R * 0.011)
        p = [u * r0 - t * w, u * r0 + t * w, u * r1 + t * w, u * r1 - t * w]
        Y.slab(g, [q + Vector((0, yf, 0)) for q in p], (0, -0.012, 0), INK)
    # the light ring round the rim
    n, k = 96, 10
    vs = [((R * 1.0 + 0.075 + 0.085 * math.cos(b)) * math.sin(a), -d * 0.75 + 0.085 * math.sin(b), (R * 1.0 + 0.075 + 0.085 * math.cos(b)) * math.cos(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False) for b in np.linspace(0, 2 * math.pi, k, endpoint=False)]
    g.add(vs, [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)], GLOW)
    for sz in (-0.55, 0.55):                                 # brackets back to the tower
        for sx in (-0.5, 0.5):
            g.beam((sx, 0.0, sz * R), (sx, back, sz * R), 0.09, STEEL)
        g.beam((-0.62 * R, 0.03, sz * R), (0.62 * R, 0.03, sz * R), 0.10, STEEL)
    face = e2f.mat_plain("clock_face", (0.74, 0.71, 0.63), rough=0.45, emission=0.10)
    face.cycles.emission_sampling = "NONE"
    gold = mat_lamp("clock_gold", GOLD, "better", 2.4)
    for s in next(n for n in gold.node_tree.nodes if n.type == "MIX").inputs:
        if s.type == "RGBA" and not s.is_linked and s.name == "A":
            s.default_value = gray(0.05)
    ink = e2f.mat_plain("clock_ink", (0.004, 0.004, 0.005), rough=0.6, **{"Specular IOR Level": 0.1})
    g.finish(name + "_case", col, [P.mat_steel("clock_rim", (0.045, 0.050, 0.056), rough=0.38, metallic=0.3, rust=0.12), face, ink, M("galv"), gold], smooth=True, parent=root, angle=32)
    out = {"root": root}
    red = e2f.mat_plain("clock_second", (0.62, 0.035, 0.015), rough=0.35)
    red.cycles.emission_sampling = "NONE"

    def hand(key, pts, y0, th, mat):
        h = P.Geo()
        Y.slab(h, [(px * R, y0, pz * R) for px, pz in pts], (0, -th, 0), 0)
        if key == "second":
            Y.rev(h, (0, y0, 0), f, [(0, 0.0), (0, R * 0.055), (0.05, R * 0.055), (0.05, 0.0)], 24, 0)
            Y.rev(h, (0, y0, -0.18 * R), f, [(0, 0.0), (0, R * 0.05), (th, R * 0.05), (th, 0.0)], 24, 0)
        e = e2f.empty(f"{name}_{key}", (0, 0, 0), col)
        e.parent = root
        h.finish(f"{name}_{key}_hand", col, [mat], parent=e)
        out[key] = e

    hand("hour", [(-0.042, -0.12), (0.042, -0.12), (0.032, 0.50), (-0.032, 0.50)], yf - 0.02, 0.03, ink)
    hand("minute", [(-0.030, -0.14), (0.030, -0.14), (0.020, 0.78), (-0.020, 0.78)], yf - 0.06, 0.03, ink)
    hand("second", [(-0.013, -0.18), (0.013, -0.18), (0.009, 0.84), (-0.009, 0.84)], yf - 0.10, 0.02, red)
    return out


# ----------------------------------------------------------------------------- cabinets


def puck(col, name, at, r=0.20, stem=0.55):
    """A GPS antenna: a white dome on a short pipe, with a ring lamp under its edge ("gps"). `at` = the pipe's foot."""
    x, y, z = at
    g = P.Geo()
    g.tube((x, y, z), (x, y, z + stem), 0.028, 1, 14)
    g.tube((x, y, z), (x, y, z + 0.03), 0.075, 1, 18)
    zz = z + stem
    Y.rev(g, (x, y, zz), (0, 0, 1), [(0, 0.04), (0.0, r * 0.62), (0.03, r * 0.92)], 40, 1)
    Y.rev(g, (x, y, zz + 0.03), (0, 0, 1), [(0, r * 0.93), (0.0, r * 0.985), (0.025, r * 0.985), (0.025, r * 0.93)], 40, 2, caps=False)
    Y.rev(g, (x, y, zz + 0.055), (0, 0, 1), [(0, r * 0.9), (0, r), (0.03, r), (0.075, r * 0.93), (0.115, r * 0.78), (0.145, r * 0.52), (0.16, r * 0.22), (0.163, 0.0)], 40, 0)
    white = bpy.data.materials.get("puck_white") or e2f.mat_plain("puck_white", (0.70, 0.70, 0.67), rough=0.38, **{"Coat Weight": 0.3})
    lamp = bpy.data.materials.get("puck_lamp") or mat_lamp("puck_lamp", BLUE, "gps", 4.0, 1.0)
    g.finish(name, col, [white, M("galv"), lamp], smooth=True, angle=32)
    return Vector((x, y, zz))


def mat_cabinet(name="cabinet_paint", color=(0.235, 0.270, 0.295)):
    """Gray powder-coated steel left outdoors: sun-chalked top, rain streaks, road dust low down, a few scratches."""
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    a = nd.noise(1.6, 6.0, 0.62, co)
    run = Y.smooth(nd, nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (9.0, 9.0, 0.5))), 0.50, 0.75)
    c = nd.mix(nd.math("MULTIPLY", a, 0.6), rgba(*color), rgba(*[k * 0.68 for k in color]))
    c = nd.mix(nd.math("MULTIPLY", run, 0.28), c, rgba(0.13, 0.12, 0.10))
    dust = nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, Y.smooth(nd, s["Z"], 0.10, 0.75)), nd.math("ADD", 0.25, a), clamp=True)
    c = nd.mix(nd.math("MULTIPLY", dust, 0.75), c, rgba(0.21, 0.175, 0.13))
    scr = Y.smooth(nd, nd.noise(1.0, 3.0, 0.7, P._map(nd, co, (3.0, 3.0, 60.0))), 0.74, 0.77)
    c = nd.mix(nd.math("MULTIPLY", scr, 0.25), c, gray(0.5))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Metallic", 0.15)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.38, nd.math("MULTIPLY", a, 0.25)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(160.0, 3.0, 0.6, co), strength=0.05, distance=0.001))
    return mat


CAB = {"w": 1.30, "d": 0.72, "h": 1.20, "base": 0.16}      # the steel box; its flat top is at base + h + 0.05


def cabinet(col, name, at, panel=False):
    """A roadside equipment cabinet facing -Y on a concrete base. panel=True adds the status light and the window with
    five signal bars. Returns the empty it stands on (at = middle of its foot on the ground)."""
    root = e2f.empty(name, at, col)
    w, d, h, b = CAB["w"], CAB["d"], CAB["h"], CAB["base"]
    paint = bpy.data.materials.get("cabinet_paint") or mat_cabinet()
    body = P.Geo()
    body.box((0, 0, b + h / 2), (w, d, h), 0)
    body.box((0, 0, b + h + 0.025), (w + 0.10, d + 0.10, 0.05), 0)
    dw = w / 2 - 0.045
    for sx in (-1, 1):
        body.box((sx * (dw / 2 + 0.008), -d / 2 - 0.012, b + h / 2), (dw, 0.024, h - 0.10), 0)
    o = body.finish(name + "_body", col, [paint], parent=root)
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments = 0.009, 2
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(50))
    g = P.Geo()
    BK, ST, CO, LN = 0, 1, 2, 3
    yf = -d / 2 - 0.024
    g.box((0, 0, b / 2 - 0.05), (w + 0.36, d + 0.36, b + 0.10), CO)
    for sx in (-1, 1):
        for z in (0.30, 0.72, 1.18):                         # hinges
            g.tube((sx * (w / 2 - 0.022), yf - 0.005, b + z - 0.05), (sx * (w / 2 - 0.022), yf - 0.005, b + z + 0.05), 0.012, ST, 10)
        for i in range(9):                                   # louvers
            z = b + 0.16 + i * 0.036
            g.box((sx * 0.31, yf - 0.002, z), (0.40, 0.006, 0.014), BK)
            g.box((sx * 0.31, yf - 0.008, z + 0.012), (0.42, 0.018, 0.006), ST)
        for i in range(8):                                   # vents in the sides
            g.box((sx * (w / 2 + 0.003), 0, b + h - 0.32 + i * 0.030), (0.008, 0.42, 0.012), BK)
    g.box((0.055, yf - 0.014, b + 0.78), (0.036, 0.028, 0.20), ST)      # swing handle
    g.box((0.055, yf - 0.040, b + 0.75), (0.026, 0.030, 0.15), BK)
    for sx in (-1, 1):
        g.tube((sx * 0.45, 0.0, b + h + 0.05), (sx * 0.45, 0.0, b + h + 0.075), 0.022, ST, 10)
    g.tube((w / 2 + 0.14, 0.15, 0.0), (w / 2 + 0.14, 0.15, 0.62), 0.032, ST, 12)                    # conduit into the side
    g.tube((w / 2 + 0.14, 0.15, 0.62), (w / 2 - 0.02, 0.15, 0.62), 0.032, ST, 12)
    g.ball((w / 2 + 0.14, 0.15, 0.62), 0.034, ST, 12)
    mats = [M("black"), M("galv"), M("conc"), M("lens")]
    if panel:
        zc = b + h - 0.30
        g.box((-0.31, yf - 0.006, zc), (0.42, 0.016, 0.24), BK)                                     # the window
        g.tube((0.33, yf, zc + 0.02), (0.33, yf - 0.022, zc + 0.02), 0.084, ST, 28)                 # the lamp's bezel
        n = len(mats)
        mats += [mat_lamp("status_lamp", GREEN, "status", 2.0, 0.0, dark=0.03)] + [mat_lamp(f"bar_{i}", GREEN, f"bar_{i}", 1.1, 0.0, dark=0.035) for i in range(1, 6)]
        Y.rev(g, (0.33, yf - 0.020, zc + 0.02), (0, -1, 0), [(0, 0.071), (0.016, 0.069), (0.036, 0.054), (0.048, 0.028), (0.052, 0.0)], 28, n)
        for i in range(5):
            hh = 0.05 + 0.030 * i
            g.box((-0.31 - 0.144 + i * 0.072, yf - 0.018, zc - 0.088 + hh / 2), (0.046, 0.010, hh), n + 1 + i)
        g.box((0.33, yf - 0.006, zc - 0.13), (0.085, 0.014, 0.055), BK)                             # the service port
    g.finish(name + "_parts", col, mats, smooth=True, parent=root, angle=34)
    return root


def laptop(col, name, parent, at, turn=0.0, port=None):
    """An open laptop (0.40 wide) facing -Y, its screen leaning back, and a cable from it to `port` (in parent space)."""
    root = e2f.empty(name, at, col)
    root.parent = parent
    root.rotation_euler = (0, 0, turn)
    g = P.Geo()
    g.box((0, 0, 0.011), (0.40, 0.27, 0.018), 0)
    for r in range(5):
        for c in range(13):
            g.box((-0.162 + c * 0.027, 0.075 - r * 0.026, 0.0215), (0.022, 0.021, 0.004), 1)
    g.box((0, -0.090, 0.0206), (0.12, 0.070, 0.0012), 2)
    tilt = math.radians(108)
    u, nrm = Vector((0, -math.cos(tilt), math.sin(tilt))), Vector((0, -math.sin(tilt), -math.cos(tilt)))
    hinge = Vector((0, 0.132, 0.020))
    c0 = [hinge + Vector((sx * 0.20, 0, 0)) + u * h for sx, h in ((-1, 0.0), (1, 0.0), (1, 0.265), (-1, 0.265))]
    Y.slab(g, c0, nrm * -0.009, 0)
    Y.slab(g, [hinge + Vector((sx * 0.195, 0, 0)) + u * h + nrm * 0.0002 for sx, h in ((-1, 0.006), (1, 0.006), (1, 0.26), (-1, 0.26))], nrm * 0.0008, 1)
    g.tube((-0.15, 0.134, 0.018), (0.15, 0.134, 0.018), 0.008, 1, 12)
    alu = e2f.mat_plain("laptop_shell", (0.34, 0.35, 0.36), rough=0.38, metallic=0.7)
    g.finish(name + "_body", col, [alu, M("black"), e2f.mat_plain("laptop_pad", (0.22, 0.225, 0.23), rough=0.4, metallic=0.5)], parent=root)
    me = bpy.data.meshes.new(name + "_screen")
    q = [hinge + Vector((sx * 0.186, 0, 0)) + u * h + nrm * 0.0022 for sx, h in ((-1, 0.018), (1, 0.018), (1, 0.250), (-1, 0.250))]
    me.from_pydata([tuple(p) for p in q], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(mat_screen())
    o = e2f.link(bpy.data.objects.new(name + "_screen", me), col)
    o.parent = root
    if port is not None:                                    # out of the right-hand side, over the front edge, into the port
        co, si = math.cos(turn), math.sin(turn)
        a = Vector(at) + Vector((0.20 * co, 0.20 * si, 0.012))
        px, py, pz = port
        front = -CAB["d"] / 2 - 0.075
        pts = [a, a + Vector((0.10, 0.0, -0.004)), (a.x + 0.12, -0.20, a.z - 0.004), (px + 0.10, front, a.z - 0.004), (px + 0.12, front - 0.05, a.z - 0.16), (px + 0.09, front - 0.05, pz - 0.10), (px, py - 0.10, pz - 0.02), (px, py - 0.02, pz)]
        c, _ = tube_path(name + "_cable", col, round_path(pts, 0.12, 8), 0.0075, e2f.mat_plain("laptop_cable", (0.60, 0.22, 0.015), rough=0.5), 10)
        c.parent = parent
        k = P.Geo()
        k.box((px, py - 0.022, pz), (0.032, 0.045, 0.022), 0)
        k.finish(name + "_plug", col, [M("black")], parent=parent)
    return root


# ----------------------------------------------------------------------------- the service van


def van(col, name, loc=(0, 0, 0), yaw=0.0, color=(0.62, 0.63, 0.62)):
    """A plain white cargo van, 5.6 m long, 2.5 high, nose at +X. No badges, blank plates, dark glass, empty."""
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, yaw)
    GL, BK, CH, LE, AM, RD, FR, RI, RU = range(1, 10)
    mats = [Y.mat_vehicle(f"{name}_paint", color, dirt=0.7)] + [M(k) for k in Y.VM]
    b = P.Geo()
    Y.loft(b, [(2.80, 0.56, 0.96, 0.78, 0.74, 0.10), (2.74, 0.48, 1.06, 0.90, 0.84, 0.12), (2.52, 0.44, 1.15, 0.97, 0.90, 0.12), (2.10, 0.43, 1.30, 1.0, 0.93, 0.09), (2.02, 0.43, 1.34, 1.0, 0.94, 0.08),
               (1.28, 0.43, 2.24, 1.0, 0.86, 0.14), (1.06, 0.43, 2.38, 1.0, 0.86, 0.17), (0.70, 0.43, 2.46, 1.0, 0.87, 0.18), (-0.5, 0.43, 2.50, 1.0, 0.88, 0.18), (-2.62, 0.43, 2.48, 1.0, 0.88, 0.18), (-2.78, 0.47, 2.44, 0.98, 0.86, 0.16)], 0, 5)
    body = b.finish(f"{name}_body", col, mats, smooth=True, parent=root, angle=30)
    m = body.modifiers.new("Bevel", "BEVEL")
    m.width, m.limit_method = 0.012, "ANGLE"

    def side(x, z):                                          # half width of the body's side at height z
        w1, z1, r = (0.87, 2.44, 0.18) if x < 1.1 else (0.90, 2.0, 0.12)
        z0, r0 = 0.43 + min(r, 0.18), z1 - r
        return 1.0 + (w1 - 1.0) * max(0.0, min(1.0, (z - z0) / (r0 - z0)))

    g = P.Geo()
    # windshield: the slope from (2.02, 1.34) to (1.28, 2.24)
    n = Vector((0.90, 0, 0.74)).normalized()
    p0, p1 = Vector((2.02, 0, 1.34)), Vector((1.28, 0, 2.24))
    lo, hi = p0.lerp(p1, 0.05), p0.lerp(p1, 0.93)
    Y.slab(g, [lo + Vector((0, -0.85, 0)) + n * 0.002, lo + Vector((0, 0.85, 0)) + n * 0.002, hi + Vector((0, 0.70, 0)) + n * 0.002, hi + Vector((0, -0.70, 0)) + n * 0.002], n * 0.012, GL)
    for sy in (-0.45, 0.30):                                 # wipers
        q = lo + n * 0.022
        g.beam(q + Vector((0, sy, 0)), q + (hi - lo) * 0.42 + Vector((0, sy + 0.40, 0)), 0.016, BK)
    g.box((2.05, 0, 1.335), (0.10, 1.62, 0.03), BK)
    for sd in (-1, 1):
        Y.slab(g, [(x, sd * (side(0.5, z) + 0.004), z) for x, z in ((1.72, 1.42), (1.30, 1.97), (1.16, 2.06), (0.50, 2.06), (0.50, 1.40))], (0, sd * 0.012, 0), GL)
        for x, z0, z1 in ((0.42, 0.55, 2.22), (1.86, 0.98, 1.38), (-1.02, 0.60, 2.22)):              # door shuts
            zz = np.linspace(z0, z1, 5)
            for a, c in zip(zz, zz[1:]):
                g.beam((x, sd * (side(0.5, a) + 0.001), a), (x, sd * (side(0.5, c) + 0.001), c), 0.012, BK)
        g.beam((0.36, sd * (side(0, 1.22) + 0.004), 1.22), (-2.55, sd * (side(0, 1.22) + 0.004), 1.22), 0.020, BK, h=0.035)      # sliding door's rail
        g.beam((1.44, sd * 1.004, 0.70), (-1.24, sd * 1.004, 0.70), 0.03, BK, h=0.13)                  # rub strip
        for x in (0.62, 0.22):
            g.box((x, sd * (side(0, 1.08) + 0.012), 1.08), (0.17, 0.03, 0.035), BK)
        g.box((1.50, sd * 1.14, 1.50), (0.12, 0.20, 0.34), BK)                                       # mirrors
        g.beam((1.52, sd * 0.94, 1.42), (1.50, sd * 1.08, 1.45), 0.06, BK)
        Y.slab(g, [(2.80, sd * 0.47, 0.74), (2.775, sd * 0.875, 0.74), (2.725, sd * 0.915, 0.985), (2.80, sd * 0.50, 0.945)], (0.036, sd * 0.012, 0.004), GL)
        for lx, ly, lr in ((2.836, 0.60, 0.066), (2.812, 0.765, 0.052)):
            Y.rev(g, (lx, sd * ly, 0.852), (1, sd * 0.25, 0.05), [(0, lr * 1.12), (0.016, lr * 1.12), (0.016, lr)], 28, CH, caps=False)
            Y.rev(g, (lx, sd * ly, 0.852), (1, sd * 0.25, 0.05), [(0, lr), (0.010, lr), (0.020, lr * 0.6), (0.023, 0.0)], 28, LE, caps=False)
        g.box((-2.762, sd * 0.875, 1.25), (0.05, 0.12, 0.55), RD)
        g.box((-2.765, sd * 0.885, 0.88), (0.045, 0.12, 0.14), AM)
        Y.slab(g, [(-2.79, sd * 0.10, 1.50), (-2.79, sd * 0.72, 1.50), (-2.79, sd * 0.68, 2.05), (-2.79, sd * 0.10, 2.05)], (-0.012, 0, 0), GL)
        for x in (1.92, -1.72):                              # wheel openings
            Y.rev(g, (x, sd * 0.80, 0.42), (0, sd, 0), [(0, 0.44), (0.198, 0.44), (0.204, 0.425)], 36, BK)
        g.box((0.10, sd * 0.97, 0.42), (2.7, 0.10, 0.07), BK)
    g.box((-2.79, 0, 1.35), (0.02, 0.014, 1.75), BK)
    g.box((2.80, 0, 0.62), (0.12, 1.64, 0.24), BK)           # bumpers, grille, plates
    g.box((-2.82, 0, 0.55), (0.14, 1.84, 0.17), BK)
    g.box((2.81, 0, 0.86), (0.05, 0.90, 0.14), BK)
    for z in (0.83, 0.89):
        g.box((2.838, 0, z), (0.012, 0.86, 0.014), CH)
    g.box((2.866, 0, 0.62), (0.008, 0.31, 0.15), LE)
    g.box((-2.895, 0, 0.58), (0.008, 0.31, 0.12), LE)
    # roof rack with a ladder, and an amber work light
    for x in (0.55, -0.55, -1.65, -2.45):
        g.beam((x, -0.80, 2.62), (x, 0.80, 2.62), 0.045, RI)
        for sd in (-1, 1):
            g.beam((x, sd * 0.78, 2.40), (x, sd * 0.78, 2.63), 0.04, RI)
    for sd in (-1, 1):
        g.beam((0.75, sd * 0.80, 2.66), (-2.60, sd * 0.80, 2.66), 0.04, RI)
    for yy in (-0.55, -0.15):
        g.beam((0.95, yy, 2.68), (-2.65, yy, 2.68), 0.03, RI, h=0.075)
    for i in range(12):
        g.tube((0.80 - i * 0.30, -0.55, 2.68), (0.80 - i * 0.30, -0.15, 2.68), 0.015, RI, 8)
    g.tube((0.92, 0.35, 2.40), (0.92, 0.35, 2.50), 0.075, BK, 18)
    g.tube((0.92, 0.35, 2.50), (0.92, 0.35, 2.62), 0.065, AM, 18, r2=0.055)
    g.box((0, 0, 0.38), (4.4, 0.9, 0.16), FR)
    g.finish(f"{name}_trim", col, mats, smooth=True, parent=root, angle=30)
    ax = [Y.axle(col, f"{name}_axle_{i}", root, x, 0.36, 1.035, False, 0.24) for i, x in enumerate((1.92, -1.72))]
    return {"root": root, "axles": ax, "length": 5.6}


# ----------------------------------------------------------------------------- the distant mast


def mast(col, x, y, z, H=112.0):
    """A tall guyed radio mast in red and white bands, with its small hut."""
    g = P.Geo()
    n = 9
    for i in range(n):
        a, b = z + 1.0 + (H - 1.0) * i / n, z + 1.0 + (H - 1.0) * (i + 1) / n
        Y.lat_mast(g, x, y, a, b, 2.0, 2.0, 2.4, 0.24, i % 2)
    g.box((x, y, z + 0.4), (3.0, 3.0, 1.6), 2)
    for k in range(3):
        a = math.radians(35 + 120 * k)
        for top, out in ((0.36, 0.42), (0.68, 0.60), (0.97, 0.64)):
            p, q = Vector((x, y, z + H * top)), Vector((x + math.cos(a) * H * out, y + math.sin(a) * H * out, z + 0.6))
            g.hose(p, q, 1.6 * top, 0.055, 3, 12, 4)
            g.box(tuple(q), (1.6, 1.6, 1.4), 2, yaw=a)
    g.box((x + 9, y - 6, z + 1.6), (7.0, 4.5, 3.4), 4)
    g.box((x + 9, y - 6, z + 3.4), (7.6, 5.1, 0.3), 5)
    g.ball((x, y, z + H + 0.6), 0.75, 6, 12)
    red = Y.add_air(e2f.mat_plain("mast_red", (0.42, 0.050, 0.022), rough=0.6))
    white = Y.add_air(e2f.mat_plain("mast_white", (0.62, 0.62, 0.60), rough=0.6))
    lamp, _ = e2f.mat_emission("mast_beacon", (1.0, 0.05, 0.02), 3.0)
    lamp.cycles.emission_sampling = "NONE"
    hut = Y.add_air(e2f.mat_plain("mast_hut", (0.42, 0.40, 0.35), rough=0.8))
    g.finish("ground_mast", col, [red, white, M("conc"), M("wire"), hut, M("gray_paint"), lamp], recalc=True)


# ----------------------------------------------------------------------------- the fork: road, signs


def soft_gravel(name, stains=()):
    """yard_parts' crushed stone with a gentler relief for the low sun."""
    m = Y.mat_gravel(name, stains=stains)
    for n in m.node_tree.nodes:
        if n.type == "BUMP":
            n.inputs["Distance"].default_value = 0.010
    return m


def mat_lane(name="fork_ground"):
    """Rough grass with a gravel country road through it. Attributes: "road" = meters from the nearest road's middle,
    "along" = meters along it."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.95)
    co = e2f.object_coords(nd)
    b, f = nd.noise(0.16, 6.0, 0.68, co), nd.noise(2.6, 6.0, 0.75, co)
    grass = nd.mix(Y.smooth(nd, b, 0.34, 0.66), rgba(0.070, 0.092, 0.030), rgba(0.205, 0.175, 0.082))
    grass = nd.mix(nd.math("MULTIPLY", Y.smooth(nd, f, 0.45, 0.70), 0.6), grass, rgba(0.030, 0.040, 0.014))
    d = nd.math("ADD", attr(nd, "road"), nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(0.9, 6.0, 0.7, co), 0.5), 1.1))
    vo = nd.new("ShaderNodeTexVoronoi", inputs={"Scale": 38.0})
    nd.l.new(co, vo.inputs["Vector"])
    stone = nd.ramp(P._sep(nd, vo.outputs["Color"])["X"], [(0.0, rgba(0.17, 0.145, 0.11)), (0.5, rgba(0.30, 0.26, 0.20)), (1.0, rgba(0.50, 0.45, 0.37))])
    stone = nd.mix(nd.math("MULTIPLY", Y.smooth(nd, vo.outputs["Distance"], 0.45, 0.80), 0.35), stone, rgba(0.12, 0.096, 0.068))
    big = nd.noise(0.45, 6.0, 0.65, co)
    dirt = nd.mix(Y.smooth(nd, big, 0.35, 0.68), rgba(0.27, 0.215, 0.145), rgba(0.18, 0.140, 0.092))
    # packed wheel tracks, loose stones between and beside them, a few weeds down the middle
    rut = nd.math("SUBTRACT", 1.0, Y.smooth(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", d, 0.95)), 0.22, 0.62))
    road = nd.mix(nd.math("MULTIPLY", rut, 0.85), nd.mix(0.35, stone, dirt), dirt)
    mid = nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, Y.smooth(nd, d, 0.10, 0.50)), Y.smooth(nd, nd.noise(1.6, 5.0, 0.7, co), 0.45, 0.60))
    road = nd.mix(nd.math("MULTIPLY", mid, 0.75), road, grass)
    k = nd.math("SUBTRACT", 1.0, Y.smooth(nd, d, 2.0, 2.6))
    nd.set(bsdf, "Base Color", nd.mix(k, grass, road))
    h = nd.math("SUBTRACT", nd.math("ADD", nd.math("MULTIPLY", f, 0.6), nd.math("MULTIPLY", big, 0.5)), nd.math("ADD", nd.math("MULTIPLY", vo.outputs["Distance"], nd.math("MULTIPLY", k, 0.12)), nd.math("MULTIPLY", rut, 0.5)))
    near = nd.math("SUBTRACT", 1.0, Y.smooth(nd, Y.cam_dist(nd), 25.0, 80.0))
    bp = nd.new("ShaderNodeBump", inputs={"Distance": 0.04})
    nd.l.new(nd.math("ADD", 0.15, nd.math("MULTIPLY", near, 0.35)), bp.inputs["Strength"])
    nd.l.new(h, bp.inputs["Height"])
    nd.set(bsdf, "Normal", bp.outputs["Normal"])
    return Y.add_air(mat)


def mat_sign(name, color, dirt=0.35):
    """A painted aluminum sign face: a little faded, rain-streaked, with small chips."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.42, **{"Specular IOR Level": 0.25})
    co = e2f.object_coords(nd)
    a = nd.noise(1.8, 6.0, 0.65, co)
    run = Y.smooth(nd, nd.noise(1.0, 5.0, 0.6, P._map(nd, co, (11.0, 11.0, 0.7))), 0.48, 0.75)
    c = nd.mix(nd.math("MULTIPLY", a, 0.45), rgba(*color), rgba(*[k * 0.72 for k in color]))
    c = nd.mix(nd.math("MULTIPLY", run, dirt), c, rgba(0.20, 0.17, 0.12))
    nd.set(bsdf, "Base Color", c)
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.34, nd.math("MULTIPLY", a, 0.25)))
    return mat


def _rounded(w, h, r, k=6):
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(k + 1):
            a = math.radians(a0 + 90 * i / k)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def signpost(col, name, loc, yaw, kind):
    """kind "arrow": an amber board with a pointed left end and a black arrow; "blank": a white board with nothing on it.
    The board's middle is 2.35 m up; it faces -Y at yaw 0 (radians)."""
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, yaw)
    g = P.Geo()
    FACE, INK, ST, CO = range(4)
    zc = 2.35
    top = zc + 0.50
    for sx in (-0.42, 0.42):
        g.box((sx, 0.045, top / 2 - 0.2), (0.065, 0.045, top + 0.4), ST)
        for i in range(int(top / 0.1)):                      # the punched holes of the post
            g.box((sx, 0.0215, 0.15 + i * 0.10), (0.014, 0.003, 0.014), INK)
    if kind == "arrow":
        W, H_, tip = 1.70, 0.62, 0.34
        out = [(-W / 2 - tip + 0.12, 0.0), (-W / 2 + 0.12, -H_ / 2), (W / 2, -H_ / 2), (W / 2, H_ / 2), (-W / 2 + 0.12, H_ / 2)]
    else:
        W, H_ = 1.70, 0.72
        out = _rounded(W, H_, 0.05)
    Y.slab(g, [(x, 0.018, zc + z) for x, z in out], (0, -0.018, 0), ST)
    cx = sum(x for x, _ in out) / len(out) if kind == "arrow" else 0.0
    Y.slab(g, [(cx + (x - cx) * 0.992, 0.0, zc + z * 0.985) for x, z in out], (0, -0.003, 0), FACE)
    if kind == "arrow":
        s = 0.95
        arrow = [(-0.80, 0.0), (-0.47, -0.22), (-0.47, -0.075), (0.68, -0.075), (0.68, 0.075), (-0.47, 0.075), (-0.47, 0.22)]
        # drawn as two convex pieces
        Y.slab(g, [(x * s, -0.003, zc + z * s) for x, z in (arrow[0], arrow[1], arrow[6])], (0, -0.003, 0), INK)
        Y.slab(g, [(x * s, -0.003, zc + z * s) for x, z in (arrow[2], arrow[3], arrow[4], arrow[5])], (0, -0.003, 0), INK)
    for sx in (-0.42, 0.42):                                 # bolts
        for dz in (-0.21, 0.21):
            g.tube((sx, 0.0, zc + dz), (sx, -0.013, zc + dz), 0.014, ST, 8)
    face = mat_sign("sign_amber", (0.44, 0.135, 0.001)) if kind == "arrow" else mat_sign("sign_white", (0.52, 0.53, 0.52))
    g.finish(name + "_mesh", col, [face, e2f.mat_plain(name + "_ink", (0.004, 0.004, 0.004), rough=0.9, **{"Specular IOR Level": 0.0}), M("galv"), M("conc")], parent=root)
    return root
