"""Solar Superstorm (video 16), set TABLE part 2: the relief maps. Each is a physical model on New Glenn's bright model
table (newglenn/table.py, unchanged): painted plaster land raised about 3 mm (mountains up to 12 mm more), a sea of dark
blue resin, a thin wooden frame, tiny warm town lights. Meters; the table top is z = 0, north is +Y, the camera is on -Y.

Build a state and render its views:
  "$B" -b --factory-startup -P blender/solarstorm/maps.py -- out/solarstorm/r3d/sets/maps/usa.blend --state USA
States: QUEBEC, QUEBEC_DARK, NZ, USA, USA_DARK, USA_HAZARD, SAFRICA, ATLANTIC, BOSTON; one camera per frame (VIEWS).

Data: coastlines and borders are real (Natural Earth 1:10m from world-atlas), cut out by data/bake_maps.mjs into
data/maps/<name>.json. Everything else is in maps_data.py and written by hand: town places and lake shores are approximate,
line routes, hazard areas, patched areas, token places and the tint over Québec are schematic.

In a chapter (TABLE scene):
  import maps
  d = maps.build_maps("QUEBEC", dim=0.62)      # or maps.quebec(...): builds the whole room too; do not call build_table
  mp, t = d["map"], d["t"]                     # t = build_table's dict (t["col"] is the collection)
Builders: quebec(dim=0.62, flags=True, boxes=True, aurora=True), nz(dim=0.72), usa(dim=0.62, pins=(), tokens=False),
  safrica(dim=0.75), atlantic(dim=0.7), boston(dim=0.8); all take loc=(0, -0.07, 0), the middle of the map on the table.
  dim = the room's light (1 = the approved daylight). dim_room(t, k, frame=None) changes or keys it.
For a second map in the same scene: maps.Map(key, t["col"], loc) (land, sea, frame and lights only).

EVERY setter below takes frame=None: with a frame it also inserts a key, so an animation is two calls. t runs 0..1.
Places     mp.place(lat, lon, lift=0) -> table (world) coordinates on the surface (for cameras and labels)
           mp.xy(lat, lon) -> map-local x, y; mp.latlon(x, y) the reverse; mp.z(x, y) map-local height; mp.W, mp.D size
Lights     mp.lights(value, groups=None, frame) 1 on, 0 dark; groups = a name or a list; None = all. Names: mp.groups
           mp.sweep(f0, step, groups=None, dur=5, on=False): the groups go dark (on=True: relight) one after another
           QUEBEC q1 (north) .. q8 (Montréal), others (the neighbors, stay lit) | NZ south, north
           USA northeast upper_midwest midwest southeast south plains northwest southwest canada mexico
           SAFRICA home others | ATLANTIC america europe | BOSTON towns (built dark: it is 1859)
Values     mp.set_value(name, v, frame): "hazard" (USA: the two-tone paint), "patch" (USA: three hatched areas),
           "aurora" (QUEBEC: the band of light on the map and the sheer curtain over it), "g_<group>" (what lights() sets)
Lines      mp.lines[name] = dict(tops, ground, ends, arms, live ...), map-local points
           QUEBEC bay_west bay_mid bay_east churchill river | NZ south_west lakes coast north
           mp.line_live(name, v, frame) 1 copper, 0 dead gray; mp.open_line(name, t, frame) lifts both end arms (NZ only)
           mp.power_line(name, [(lat, lon), ...], switches=False) adds one
Flags      mp.trip(i, t, frame): i = 0..11 in tripping order (four rows north to south; west, middle, east line)
Boxes      mp.box_up(i, t, frame): i = 0..7 (two a line: bay_west, bay_mid, bay_east, churchill), built hidden
Shields    mp.shield_up(i, t, frame): NZ 0..5 = the two ends of south_west, lakes, north; built hidden
Pins       mp.pin(lat, lon, text, h, size, name, color, side); usa(pins=("MAINE", "IDAHO", "WISCONSIN")) places those;
           mp.pin_up(name, t, frame). mp.bar(lat, lon, h, name, color) and mp.bar_up(name, t, frame): a round bar
Tokens     mp.token(lat, lon, size, yaw) -> i; mp.token_up(i, t, frame); mp.damage(i, t, frame) red dot, soot, crooked
           USA (tokens=True) 0..29: 0-11 Northeast, 12-20 Upper Midwest, 21-23 Midwest, 24-27 Northwest, 28 VA, 29 IA/IL
           SAFRICA 0..7
Airliners  ATLANTIC 0..4: mp.fly(i, t, frame); mp.fly_keys(i, t0, t1, f0, f1, every=6); built at t = .30 .66 .36 .38 .60
           mp.radio(i, t, frame) shore thread (built 1, it draws back to the shore); mp.satlink(i, t, frame) satellite
           thread (built 0, it grows from the satellite). Both follow the plane by themselves.
Telegraph  BOSTON: mp.signal(strength=None, phase=None, frame=None): dots and dashes; phase = meters toward Portland, key it
           linearly (about 0.10 to 0.15 a second; val_keys(..., linear=True) or seq.set_linear), the code repeats every 0.11 m
           mp.unplug(name, t, frame): the leads of "boston" / "portland" lift off the terminal block
"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import table  # noqa: E402
import table_models as tm  # noqa: E402
from maps_data import LINES, MAPS, RANGES, SAF_TOKENS, TOWNS, USA_TOKENS  # noqa: E402

DATA = os.path.join(HERE, "data", "maps")
rad = math.radians
SEA_Z = 0.012            # the sea's surface above the table (map-local z)
CELL = 0.0012            # the height field's cell
SHORE_R = 0.015          # how far from the coast the shore distance is known
WARM = (1.0, 0.60, 0.24)
ROOT_LOC = (0.0, -0.07, 0.0)


# ----------------------------------------------------------------------------- small tools


def _smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


_rng = np.random.default_rng(7)
_PERM = _rng.permutation(4096)
_GRAD = _rng.uniform(0, 2 * math.pi, 4096)


def _perlin(x, y, seed=0):
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - xi, y - yi

    def g(ix, iy, dx, dy):
        a = _GRAD[_PERM[(_PERM[(ix + seed * 131) & 4095] + iy) & 4095]]
        return np.cos(a) * dx + np.sin(a) * dy
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    a = g(xi, yi, fx, fy) * (1 - u) + g(xi + 1, yi, fx - 1, fy) * u
    b = g(xi, yi + 1, fx, fy - 1) * (1 - u) + g(xi + 1, yi + 1, fx - 1, fy - 1) * u
    return 1.5 * (a * (1 - v) + b * v)


def _fbm(x, y, seed=0, octaves=4, ridged=False):
    out, amp, f = 0.0, 0.5, 1.0
    for o in range(octaves):
        n = _perlin(x * f, y * f, seed + o)
        out = out + amp * ((1 - 2.2 * np.abs(n)) if ridged else n)
        amp *= 0.5
        f *= 2.07
    return out


def _dense(pts, closed, step=0.8):
    """Longitude/latitude points with no step longer than `step` degrees (long straight edges must bend)."""
    out = []
    n = len(pts)
    for i in range(n if closed else n - 1):
        a, b = pts[i], pts[(i + 1) % n]
        k = max(1, int(math.hypot(a[0] - b[0], a[1] - b[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
    if not closed:
        out.append(tuple(pts[-1]))
    return out


class Soup:
    """Collects simple parts (boxes, rods, balls) into one mesh; every part has a material slot and wires carry the
    distance along them (point attribute 'along')."""

    def __init__(self):
        self.v, self.f, self.m, self.a = [], [], [], []

    def add(self, verts, faces, mat=0, along=0.0):
        k = len(self.v)
        self.v += [tuple(p) for p in verts]
        self.a += list(along) if hasattr(along, "__len__") else [along] * len(verts)
        self.f += [tuple(i + k for i in f) for f in faces]
        self.m += [mat] * len(faces)

    def box(self, c, s, mat=0):
        x, y, z = (q / 2 for q in s)
        vs = [(c[0] + i * x, c[1] + j * y, c[2] + k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        self.add(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)

    @staticmethod
    def _frame(w):
        u = w.cross(Vector((0, 0, 1)) if abs(w.z) < 0.93 else Vector((1, 0, 0))).normalized()
        return u, w.cross(u)

    @staticmethod
    def _ring(p, u, t, r, seg):
        return [p + (u * math.cos(2 * math.pi * k / seg) + t * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)]

    def rod(self, a, b, r, mat=0, seg=6, r1=None):
        a, b = Vector(a), Vector(b)
        u, t = self._frame((b - a).normalized())
        vs = self._ring(a, u, t, r, seg) + self._ring(b, u, t, r if r1 is None else r1, seg)
        fs = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
        self.add(vs, fs + [tuple(reversed(range(seg))), tuple(range(seg, 2 * seg))], mat)

    def tube(self, pts, r, mat=0, seg=5):
        """A round wire through the points."""
        P = [Vector(p) for p in pts]
        vs, al, s = [], [], 0.0
        for i, p in enumerate(P):
            u, t = self._frame((P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized())
            if i:
                s += (p - P[i - 1]).length
            vs += self._ring(p, u, t, r, seg)
            al += [s] * seg
        fs = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(P) - 1) for k in range(seg)]
        n = (len(P) - 1) * seg
        self.add(vs, fs + [tuple(reversed(range(seg))), tuple(range(n, n + seg))], mat, al)

    def ball(self, c, r, mat=0, squash=1.0, nu=10, nv=6):
        vs = [(c[0], c[1], c[2] + r * squash)]
        for j in range(1, nv):
            p = math.pi * j / nv
            vs += [(c[0] + r * math.sin(p) * math.cos(2 * math.pi * i / nu), c[1] + r * math.sin(p) * math.sin(2 * math.pi * i / nu), c[2] + r * squash * math.cos(p)) for i in range(nu)]
        vs.append((c[0], c[1], c[2] - r * squash))
        fs = [(0, 1 + i, 1 + (i + 1) % nu) for i in range(nu)]
        for j in range(nv - 2):
            a, b = 1 + j * nu, 1 + (j + 1) * nu
            fs += [(a + i, b + i, b + (i + 1) % nu, a + (i + 1) % nu) for i in range(nu)]
        a = 1 + (nv - 2) * nu
        fs += [(a + i, len(vs) - 1, a + (i + 1) % nu) for i in range(nu)]
        self.add(vs, fs, mat)

    def mesh(self, name, mats, angle=40):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        me.set_sharp_from_angle(angle=rad(angle))
        me.attributes.new("along", "FLOAT", "POINT").data.foreach_set("value", self.a)
        me.update()
        return me

    def obj(self, name, mats, col, parent=None, loc=(0, 0, 0), angle=40):
        o = e2f.link(bpy.data.objects.new(name, self.mesh(name, mats, angle)), col)
        o.location = loc
        return tm.P(o, parent)


# ----------------------------------------------------------------------------- materials


def _val(nd, name, value=0.0):
    v = nd.new("ShaderNodeValue")
    v.name = v.label = name
    v.outputs[0].default_value = value
    return v.outputs[0]


def _attr3(nd, name):
    a = nd.new("ShaderNodeAttribute", attribute_name=name)
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(a.outputs["Vector"], s.inputs[0])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _step(nd, x, a, b):
    """0 below a, 1 above b, straight in between."""
    return nd.math("MULTIPLY", nd.math("SUBTRACT", x, a), 1.0 / (b - a), clamp=True)


def _inv01(nd, x):
    return nd.math("SUBTRACT", 1.0, x)


def _wobble(nd, noise, amount):
    return nd.math("MULTIPLY", nd.math("SUBTRACT", noise, 0.5), amount)


def _scaled(nd, vec, k):
    s = nd.new("ShaderNodeVectorMath", operation="SCALE")
    nd.set(s, 0, vec if isinstance(vec, bpy.types.NodeSocket) else vec[:3])
    nd.set(s, "Scale", k)
    return s.outputs[0]


def _aurora(nd, d):
    """The band of green and red light across the north of the map: (color, strength before the Value)."""
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    cx = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(sep.outputs["X"], cx.inputs["X"])
    wave, rays = nd.noise(5.0, 2.0, 0.5, cx.outputs[0]), nd.noise(85.0, 3.0, 0.6, cx.outputs[0])
    t = nd.math("DIVIDE", nd.math("SUBTRACT", nd.math("SUBTRACT", sep.outputs["Y"], d * 0.20), _wobble(nd, wave, 0.22)), d * 0.24)
    t = nd.math("ADD", t, _wobble(nd, rays, 0.12))
    body = nd.math("MULTIPLY", _step(nd, t, -0.22, 0.22), _inv01(nd, _step(nd, t, 0.25, 1.15)))
    color = nd.ramp(t, [(0.0, e2f.rgba(0.10, 1.0, 0.36)), (0.42, e2f.rgba(0.10, 0.85, 0.40)), (0.72, e2f.rgba(0.75, 0.10, 0.20)), (1.0, e2f.rgba(0.65, 0.03, 0.16))])
    return color, nd.math("MULTIPLY", body, nd.math("ADD", 0.75, nd.math("MULTIPLY", rays, 0.5)))


def _emit(nd, bsdf, parts):
    """Emission = the sum of color x strength over parts."""
    total = None
    for color, strength in parts:
        v = _scaled(nd, color, strength)
        if total is not None:
            add = nd.new("ShaderNodeVectorMath", operation="ADD")
            nd.l.new(total, add.inputs[0])
            nd.l.new(v, add.inputs[1])
            v = add.outputs[0]
        total = v
    nd.set(bsdf, "Emission Color", total)
    nd.set(bsdf, "Emission Strength", 1.0)


def mat_land(name, groups, spec):
    """Painted plaster. Attributes: m1 = (shore distance, height, border line), m2 = (hazard, patch, tint), m3 = (snow, dryness),
    g0.. = the light pools of three groups each. Values: g_<group>, hazard, patch, aurora."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.93, **{"Specular IOR Level": 0.25})
    co = e2f.object_coords(nd)
    shore, high, border = _attr3(nd, "m1")
    haz, pat, tint = _attr3(nd, "m2")
    snow, dry, _ = _attr3(nd, "m3")
    n1, n2 = nd.noise(38.0, 6.0, 0.62, co), nd.noise(330.0, 4.0, 0.6, co)
    n = nd.math("ADD", nd.math("MULTIPLY", n1, 0.72), nd.math("MULTIPLY", n2, 0.28))
    low = nd.ramp(n, [(0.32, e2f.rgba(0.070, 0.098, 0.050)), (0.50, e2f.rgba(0.125, 0.145, 0.078)), (0.66, e2f.rgba(0.215, 0.200, 0.120))])
    sand = nd.ramp(n, [(0.32, e2f.rgba(0.200, 0.150, 0.085)), (0.66, e2f.rgba(0.350, 0.275, 0.170))])
    low = nd.mix(nd.math("MULTIPLY", dry, 0.85), low, sand)
    hi = nd.ramp(n, [(0.35, e2f.rgba(0.130, 0.112, 0.088)), (0.62, e2f.rgba(0.300, 0.265, 0.210))])
    base = nd.mix(_step(nd, nd.math("ADD", high, _wobble(nd, n1, 0.30)), 0.12, 0.62), low, hi)
    base = nd.mix(nd.math("MULTIPLY", tint, 0.42), base, e2f.rgba(0.33, 0.31, 0.215))
    base = nd.mix(_step(nd, nd.math("ADD", snow, _wobble(nd, n, 0.5)), 0.45, 0.62), base, e2f.rgba(0.56, 0.57, 0.58))
    base = nd.mix(_inv01(nd, _step(nd, shore, 0.05, 0.12)), base, e2f.rgba(0.42, 0.39, 0.32))   # bare plaster at the coast's edge
    if spec.get("hazard"):
        tones = nd.mix(_step(nd, haz, 0.485, 0.515), e2f.rgba(0.50, 0.37, 0.19), e2f.rgba(0.36, 0.075, 0.028))
        base = nd.mix(nd.math("MULTIPLY", _val(nd, "hazard"), 0.86), base, _scaled(nd, tones, nd.math("ADD", 0.70, nd.math("MULTIPLY", n, 0.60))))
    if spec.get("patch"):
        v = _val(nd, "patch")
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(co, sep.inputs[0])
        fr = nd.math("FRACT", nd.math("MULTIPLY", nd.math("ADD", sep.outputs["X"], sep.outputs["Y"]), 1 / 0.0075))
        inside = _step(nd, pat, 0.49, 0.51)
        rim = nd.math("SUBTRACT", inside, _step(nd, pat, 0.535, 0.55))
        mark = nd.math("MAXIMUM", nd.math("MULTIPLY", inside, nd.math("LESS_THAN", fr, 0.34)), rim)
        base = nd.mix(nd.math("MULTIPLY", inside, nd.math("MULTIPLY", v, 0.45)), base, e2f.rgba(0.035, 0.030, 0.026))
        base = nd.mix(nd.math("MULTIPLY", mark, v), base, e2f.rgba(0.62, 0.33, 0.045))
    base = nd.mix(nd.math("MULTIPLY", border, 0.70), base, e2f.rgba(0.050, 0.042, 0.034))
    nd.set(bsdf, "Base Color", base)
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", n2, nd.noise(1100.0, 2.0, 0.5, co)), strength=0.30, distance=0.0007))
    total = None
    for i, g in enumerate(groups):
        if i % 3 == 0:
            trio = _attr3(nd, f"g{i // 3}")
        s = nd.math("MULTIPLY", trio[i % 3], _val(nd, "g_" + g, 1.0))
        total = s if total is None else nd.math("ADD", total, s)
    parts = [(WARM, nd.math("MULTIPLY", total, 0.85))]
    if spec.get("aurora"):
        color, s = _aurora(nd, spec["d"])
        parts.append((color, nd.math("MULTIPLY", s, nd.math("MULTIPLY", _val(nd, "aurora"), 0.34))))
    _emit(nd, bsdf, parts)
    return mat


def mat_sea(name, spec):
    """Poured dark blue resin, a little lighter over the shallows. Attribute m1.x = distance from the coast."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.20, **{"Coat Weight": 0.10, "Coat Roughness": 0.06, "Specular IOR Level": 0.20})
    co = e2f.object_coords(nd)
    t = nd.math("ADD", _attr3(nd, "m1")[0], _wobble(nd, nd.noise(60.0, 4.0, 0.6, co), 0.25))
    deep = nd.mix(nd.noise(7.0, 4.0, 0.6, co), e2f.rgba(0.004, 0.018, 0.046), e2f.rgba(0.010, 0.042, 0.090))
    nd.set(bsdf, "Base Color", nd.mix(_step(nd, t, 0.02, 0.85), e2f.rgba(0.040, 0.135, 0.165), deep))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(260.0, 3.0, 0.55, co), strength=0.07, distance=0.0006))
    if spec.get("aurora"):
        color, s = _aurora(nd, spec["d"])
        _emit(nd, bsdf, [(color, nd.math("MULTIPLY", s, nd.math("MULTIPLY", _val(nd, "aurora"), 0.26)))])
    return mat


def mat_dots(name):
    """The ends of the light fibers: warm and bright with Value 'on' at 1, small gray glass beads at 0."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.25, **{"Base Color": e2f.rgba(0.10, 0.095, 0.085), "Emission Color": e2f.rgba(1.0, 0.70, 0.36)})
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", _val(nd, "on", 1.0), 5.5))
    return mat


def mat_line(name, live=1.0, signal=False):
    """Wire. Value 'live' 1 = bright copper, 0 = dead gray. With signal=True two more Values: 'signal' (0..1, the
    brightness of the dots and dashes) and 'phase' (meters they have traveled along the wire)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.36)
    v = _val(nd, "live", live)
    nd.set(bsdf, "Base Color", nd.mix(v, e2f.rgba(0.20, 0.205, 0.21), e2f.rgba(0.90, 0.46, 0.19)))
    nd.set(bsdf, "Metallic", nd.math("MULTIPLY", v, 0.75))
    glow = nd.math("MULTIPLY", v, 0.20)
    if signal:
        at = nd.new("ShaderNodeAttribute", attribute_name="along")
        u = nd.math("FRACT", nd.math("DIVIDE", nd.math("SUBTRACT", at.outputs["Fac"], _val(nd, "phase")), 0.110))
        on = None
        for a, b in ((0.02, 0.07), (0.16, 0.36), (0.45, 0.50), (0.59, 0.64), (0.73, 0.93)):   # dot dash dot dot dash
            seg = nd.math("MULTIPLY", nd.math("GREATER_THAN", u, a), nd.math("LESS_THAN", u, b))
            on = seg if on is None else nd.math("ADD", on, seg)
        glow = nd.math("ADD", glow, nd.math("MULTIPLY", nd.math("MULTIPLY", on, _val(nd, "signal", 1.0)), 7.0))
    nd.set(bsdf, "Emission Color", e2f.rgba(1.0, 0.50, 0.16))
    nd.set(bsdf, "Emission Strength", glow)
    return mat


def mat_token(name="token_paint"):
    """The transformer tokens' gray enamel; the object's own color scorches it (white = clean, black = burnt)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.42, **{"Coat Weight": 0.12})
    soot = nd.mix(nd.noise(400.0, 4.0, 0.6, e2f.object_coords(nd)), e2f.rgba(0.014, 0.012, 0.011), e2f.rgba(0.060, 0.045, 0.036))
    sep = nd.new("ShaderNodeSeparateColor")
    nd.l.new(nd.new("ShaderNodeObjectInfo").outputs["Color"], sep.inputs[0])
    nd.set(bsdf, "Base Color", nd.mix(sep.outputs[0], soot, e2f.rgba(0.40, 0.43, 0.44)))
    return mat


def _mix_clear(mat, nd, fac, color, strength):
    """Surface = emission where fac is 1, clear where it is 0."""
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    nd.n.remove(next(n for n in nd.n if n.type == "BSDF_PRINCIPLED"))
    em = nd.new("ShaderNodeEmission", inputs={"Color": color, "Strength": strength})
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(fac, mix.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])


def mat_thread(name, color, strength=2.0, reach=1.0):
    """A glowing thread; Value 'reach' 0..1 is how much of it is there, measured from its first end."""
    mat, nd, _ = e2f.material(name)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    _mix_clear(mat, nd, nd.math("LESS_THAN", sep.outputs["Y"], _val(nd, "reach", reach)), e2f.rgba(*color), strength)
    return mat


def mat_curtain(name, h):
    """The sheer standing curtain of the aurora (Value 'aurora')."""
    mat, nd, _ = e2f.material(name)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    t = nd.math("DIVIDE", sep.outputs["Z"], h)
    cx = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(sep.outputs["X"], cx.inputs["X"])
    rays, slow = nd.noise(48.0, 3.0, 0.55, cx.outputs[0]), nd.noise(9.0, 2.0, 0.5, cx.outputs[0])
    color = nd.ramp(t, [(0.0, e2f.rgba(0.08, 1.0, 0.34)), (0.42, e2f.rgba(0.10, 0.80, 0.42)), (0.70, e2f.rgba(0.75, 0.08, 0.22)), (1.0, e2f.rgba(0.55, 0.02, 0.18))])
    a = nd.math("MULTIPLY", _step(nd, t, 0.0, 0.14), _inv01(nd, _step(nd, nd.math("ADD", t, _wobble(nd, slow, 0.5)), 0.12, 0.95)))
    a = nd.math("MULTIPLY", a, nd.math("ADD", 0.25, nd.math("MULTIPLY", _step(nd, rays, 0.25, 0.80), 0.75)))
    a = nd.math("MULTIPLY", a, _inv01(nd, _step(nd, nd.math("ABSOLUTE", sep.outputs["X"]), 0.30, 0.40)))
    _mix_clear(mat, nd, nd.math("MULTIPLY", a, nd.math("MULTIPLY", _val(nd, "aurora"), 0.50)), color, 0.75)
    return mat


_mcache = {}


def _cm(key, make):
    m = _mcache.get(key)
    if m is not None:
        try:
            m.name
            return m
        except ReferenceError:
            pass
    _mcache[key] = make()
    return _mcache[key]


def _plain(name, color, rough=0.45, **kw):
    return _cm(name, lambda: e2f.mat_plain("map_" + name, color, rough, **kw))


def _porcelain():
    return _plain("porcelain", (0.50, 0.47, 0.42), 0.25)


def _steel():
    return _plain("token_steel", (0.30, 0.31, 0.32), 0.4, metallic=0.7)


def _wood(name, dark, light, rough=0.5, grain=2.0, along="X"):
    return _cm(name, lambda: tm.mat_wood("map_" + name, dark, light, rough=rough, grain=grain, along=along))


# ----------------------------------------------------------------------------- the relief map


class Map:
    """One relief map lying on the table. See the module docstring for its methods."""

    def __init__(self, key, col, loc=ROOT_LOC, aurora=False, seed=5):
        self.key, self.col, self.low = key, col, key.lower()
        s = self.spec = dict(MAPS[key], aurora=aurora)
        self.W, self.D, self.k = s["w"], s["d"], s["k"]
        self.loc = Vector(loc)
        self.root = tm.root_at(self.low + "_map", loc, 0.0, col)
        self.values = {}          # Value name -> its sockets (set_value)
        self.lines, self.tokens, self.shields, self.flags, self.boxes, self.pins, self.planes, self.jars = {}, [], [], [], [], {}, [], {}
        self.rng = random.Random(seed)
        # equidistant conic projection around the middle of the map
        half = s["d"] / s["k"] / 3.2
        p1, p2 = rad(s["lat0"] - half), rad(s["lat0"] + half)
        self.n = (math.cos(p1) - math.cos(p2)) / (p2 - p1)
        self.G = math.cos(p1) / self.n + p1
        self._terrain()

    # -- coordinates

    def xy(self, lat, lon):
        """Map-local x, y in meters."""
        r = math.degrees(self.G - rad(lat)) * self.k
        r0 = math.degrees(self.G - rad(self.spec["lat0"])) * self.k
        a = self.n * rad(lon - self.spec["lon0"])
        return r * math.sin(a), r0 - r * math.cos(a)

    def latlon(self, x, y):
        """(lat, lon) of a map-local point."""
        r0 = math.degrees(self.G - rad(self.spec["lat0"])) * self.k
        sg = 1 if self.n > 0 else -1
        r = sg * math.hypot(x, r0 - y)
        a = math.atan2(sg * x, sg * (r0 - y))
        return math.degrees(self.G - rad(r / self.k)), self.spec["lon0"] + math.degrees(a / self.n)

    def z(self, x, y):
        """Map-local height of the surface (land or sea) at x, y."""
        fx, fy = (x + self.W / 2) / self.dx, (y + self.D / 2) / self.dy
        i, j = int(min(max(fx, 0), self.nx - 1.001)), int(min(max(fy, 0), self.ny - 1.001))
        u, v = min(max(fx - i, 0), 1), min(max(fy - j, 0), 1)
        H = self.H
        h = (H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - v) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * v
        return SEA_Z + max(0.0, float(h))

    def local(self, lat, lon, lift=0.0):
        x, y = self.xy(lat, lon)
        return Vector((x, y, self.z(x, y) + lift))

    def place(self, lat, lon, lift=0.0):
        """Table (world) coordinates of a place, `lift` meters above the surface."""
        return tuple(self.local(lat, lon, lift) + self.loc)

    # -- the ground

    def _rings(self, rings, closed=True):
        out = []
        for r in rings:
            p = np.array([self.xy(la, lo) for lo, la in _dense(r, closed)])
            if p[:, 0].min() > self.W / 2 + 0.02 or p[:, 0].max() < -self.W / 2 - 0.02 or p[:, 1].min() > self.D / 2 + 0.02 or p[:, 1].max() < -self.D / 2 - 0.02:
                continue
            out.append(np.vstack([p, p[:1]]) if closed else p)
        return out

    @staticmethod
    def _shore(p):
        """A hand-drawn lake outline made natural: rounded corners, then small bays (sized to the lake)."""
        q = p[:-1]
        for _ in range(3):
            n = np.roll(q, -1, axis=0)
            q = np.stack([0.75 * q + 0.25 * n, 0.25 * q + 0.75 * n], 1).reshape(-1, 2)
        a = min(0.0022, 0.10 * float(np.sqrt(np.prod(np.ptp(q, axis=0)))))
        q = q + a * np.stack([_fbm(q[:, 0] / 0.006, q[:, 1] / 0.006, 31, 3), _fbm(q[:, 0] / 0.006, q[:, 1] / 0.006, 57, 3)], -1) * 2
        return np.vstack([q, q[:1]])

    def _inside(self, rings):
        """Even-odd fill of closed rings on the grid."""
        cnt = np.zeros((self.ny, self.nx + 1), np.int32)
        for p in rings:
            for (xa, ya), (xb, yb) in zip(p[:-1], p[1:]):
                if ya == yb:
                    continue
                lo, hi = (ya, yb) if ya < yb else (yb, ya)
                j0 = max(0, int(math.ceil((lo + self.D / 2) / self.dy)))
                j1 = min(self.ny - 1, int(math.ceil((hi + self.D / 2) / self.dy)) - 1)
                if j1 < j0:
                    continue
                js = np.arange(j0, j1 + 1)
                xs = xa + (xb - xa) * (js * self.dy - self.D / 2 - ya) / (yb - ya)
                cnt[js, np.clip(np.ceil((xs + self.W / 2) / self.dx), 0, self.nx).astype(np.int64)] += 1
        return (np.cumsum(cnt, axis=1)[:, :-1] % 2).astype(bool)

    def _dist(self, lines, R):
        """Distance to the nearest line, up to R."""
        d2 = np.full((self.ny, self.nx), R * R)
        for p in lines:
            for (xa, ya), (xb, yb) in zip(p[:-1], p[1:]):
                i0 = max(0, int((min(xa, xb) - R + self.W / 2) / self.dx))
                i1 = min(self.nx, int((max(xa, xb) + R + self.W / 2) / self.dx) + 2)
                j0 = max(0, int((min(ya, yb) - R + self.D / 2) / self.dy))
                j1 = min(self.ny, int((max(ya, yb) + R + self.D / 2) / self.dy) + 2)
                if i1 <= i0 or j1 <= j0:
                    continue
                X, Y = self.gx[None, i0:i1], self.gy[j0:j1, None]
                ex, ey = xb - xa, yb - ya
                L = ex * ex + ey * ey
                t = np.clip(((X - xa) * ex + (Y - ya) * ey) / L, 0, 1) if L > 0 else 0.0
                w = d2[j0:j1, i0:i1]
                np.minimum(w, (X - xa - t * ex) ** 2 + (Y - ya - t * ey) ** 2, out=w)
        return np.sqrt(d2)

    def _region(self, polys, R=0.02, wobble=0.004):
        """0..1 mask of hand-drawn polygons (lon, lat), 0.5 on the outline."""
        m = np.zeros((self.ny, self.nx))
        for poly in polys or ():
            r = self._rings([poly])
            if r:
                d = self._dist(r, R)
                sd = np.where(self._inside(r), d, -d) + wobble * _fbm(self.X / 0.025, self.Y / 0.025, 9, 3) * 2
                m = np.maximum(m, np.clip(0.5 + sd / (2 * R), 0, 1))
        return m

    def _terrain(self):
        s, W, D, mm = self.spec, self.W, self.D, 0.001
        self.nx, self.ny = int(W / CELL) + 1, int(D / CELL) + 1
        self.dx, self.dy = W / (self.nx - 1), D / (self.ny - 1)
        self.gx, self.gy = np.linspace(-W / 2, W / 2, self.nx), np.linspace(-D / 2, D / 2, self.ny)
        self.X, self.Y = X, Y = np.meshgrid(self.gx, self.gy)
        with open(os.path.join(DATA, s["file"] + ".json")) as f:
            data = json.load(f)
        coast, lakes = self._rings(data["land"]), [self._shore(p) for p in self._rings(s["lakes"])]
        land = self._inside(coast)
        for lake in lakes:
            land &= ~self._inside([lake])
        d = self._dist(coast + lakes, SHORE_R)
        sd = np.where(land, d, -d)
        H = np.where(sd > 0, 3.0 * mm * _smooth(sd / (2.4 * mm)), -4 * mm * _smooth(-sd / (3 * mm)))
        H += _smooth(sd / (12 * mm)) * (0.7 * mm + 2.2 * mm * _fbm(X / 0.040, Y / 0.040, 3, 5))
        mount = np.zeros_like(H)
        ridge = np.maximum(0.40 + 0.75 * _fbm(X / 0.020, Y / 0.020, 21, 4, ridged=True), 0)
        bend = 1.5 * _fbm(X / 0.050, Y / 0.050, 77, 3)       # the ranges widen, narrow and send out spurs
        for pts, w, hgt in RANGES[self.key]:
            dist = self._dist([np.array([self.xy(la, lo) for lo, la in _dense(pts, False, 2.0)])], w * 2.6)
            dist = np.clip(dist + bend * w, 0, w * 2.6)
            mount += hgt * np.maximum(np.exp(-(dist / w) ** 2) - math.exp(-2.6 ** 2), 0) * ridge
        H += mount * _smooth(sd / (9 * mm))
        self.H = H
        zero = np.zeros_like(H)
        border = self._rings(data["borders"], closed=False)
        b = np.clip(1.5 - self._dist(border, 3 * mm) / (0.8 * mm), 0, 1) * (sd > 1.5 * mm) if border else zero
        snow = np.clip(mount / 0.0125 * 1.1, 0, 1) * s["snow"] * 1.6
        if s.get("ice"):
            snow = np.maximum(snow, _smooth((self._region(s["ice"], wobble=0.002) - 0.47) / 0.06))
        attrs = {"m1": np.stack([np.clip(sd / SHORE_R, 0, 1), np.clip(mount / 0.009, 0, 1), b], -1),
                 "m2": np.stack([self._region(s.get("hazard")), self._region(s.get("patch"), wobble=0.0015), _smooth((self._region(s.get("tint"), wobble=0.0) - 0.47) / 0.06)], -1),
                 "m3": np.stack([snow, _smooth((self._region(s.get("dry"), R=0.06, wobble=0.03) - 0.15) / 0.7), zero], -1)}
        # the pools of light around the towns
        self.groups = list(TOWNS[self.key])
        glow = {g: np.zeros_like(H) for g in self.groups}
        self.dots = {g: [] for g in self.groups}
        for g in self.groups:
            for la, lo, size in TOWNS[self.key][g]:
                x, y = self.xy(la, lo)
                if abs(x) > W / 2 - 0.006 or abs(y) > D / 2 - 0.006:
                    continue
                self.dots[g].append((x, y, size))
                sg = (0.0, 0.0038, 0.0058, 0.0090)[size]
                self._pool(glow[g], x, y, sg, (0, 0.55, 0.75, 1.0)[size])
                for _ in range((0, 1, 4, 9)[size]):       # the small places around it
                    a, r = self.rng.uniform(0, 2 * math.pi), sg * self.rng.uniform(0.9, 2.3)
                    xx, yy = x + r * math.cos(a), y + r * math.sin(a)
                    if abs(xx) < W / 2 - 0.004 and abs(yy) < D / 2 - 0.004 and self.z(xx, yy) > SEA_Z + 0.0022:
                        self.dots[g].append((xx, yy, 0))
                        self._pool(glow[g], xx, yy, 0.0025, 0.25)
        for i in range(0, len(self.groups), 3):
            attrs[f"g{i // 3}"] = np.stack(([glow[g] for g in self.groups[i:i + 3]] + [zero] * 2)[:3], -1)
        lm, sm = mat_land(self.low + "_land", self.groups, s), mat_sea(self.low + "_sea", s)
        self._mesh(self.low + "_land", H, 1, attrs, lm).location.z = SEA_Z
        self._mesh(self.low + "_sea", zero, 3, {"m1": np.stack([np.clip(-sd / SHORE_R, 0, 1), zero, zero], -1)}, sm).location.z = SEA_Z
        for mat in (lm, sm):
            for nn in mat.node_tree.nodes:
                if nn.type == "VALUE":
                    self.values.setdefault(nn.name, []).append(nn.outputs[0])
        for g in self.groups:
            sp = Soup()
            for x, y, size in self.dots[g]:
                r = (0.00065, 0.0011, 0.0015, 0.0020)[size]
                sp.ball((x, y, self.z(x, y) + r * 0.35), r, 0, 0.8, 8, 5)
            mt = mat_dots(f"{self.low}_lights_{g}")
            sp.obj(f"{self.low}_lights_{g}", [mt], self.col, self.root, angle=180)
            self.values.setdefault("g_" + g, []).append(mt.node_tree.nodes["on"].outputs[0])
        # the board and the thin wooden frame
        wood = _wood("frame_wood", (0.20, 0.115, 0.055), (0.33, 0.205, 0.105), 0.45, 1.6)
        tm.P(e2f.box(self.low + "_board", (W, D, 0.006), (0, 0, 0.0035), self.col, tm.mats()["matte_black"], bevel=0), self.root)
        ft, fh = 0.011, 0.0225
        for sy in (-1, 1):
            tm.P(e2f.box(f"{self.low}_frame_x{sy}", (W + 2 * ft, ft, fh), (0, sy * (D + ft) / 2, fh / 2), self.col, wood, bevel=0.0012), self.root)
        for sx in (-1, 1):
            o = tm.P(e2f.box(f"{self.low}_frame_y{sx}", (D, ft, fh), (sx * (W + ft) / 2, 0, fh / 2), self.col, wood, bevel=0.0012), self.root)
            o.rotation_euler = (0, 0, math.pi / 2)

    def _pool(self, G, x, y, sg, amp):
        R = 3.2 * sg
        i0, i1 = max(0, int((x - R + self.W / 2) / self.dx)), min(self.nx, int((x + R + self.W / 2) / self.dx) + 2)
        j0, j1 = max(0, int((y - R + self.D / 2) / self.dy)), min(self.ny, int((y + R + self.D / 2) / self.dy) + 2)
        r2 = (self.X[j0:j1, i0:i1] - x) ** 2 + (self.Y[j0:j1, i0:i1] - y) ** 2
        w = G[j0:j1, i0:i1]
        w += amp * (0.75 * np.exp(-r2 / (0.45 * sg * sg)) + 0.25 * np.exp(-r2 / (2.2 * sg * sg)))
        np.minimum(w, 1.3, out=w)

    def _mesh(self, name, H, stride, attrs, mat):
        ix = np.unique(np.append(np.arange(0, self.nx, stride), self.nx - 1))
        iy = np.unique(np.append(np.arange(0, self.ny, stride), self.ny - 1))
        g = np.ix_(iy, ix)
        nx, ny = len(ix), len(iy)
        co = np.stack([self.X[g], self.Y[g], H[g]], -1).reshape(-1, 3).astype(np.float32)
        a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None, :]).ravel()
        quads = np.stack([a, a + 1, a + nx + 1, a + nx], -1)
        if stride == 1:           # leave out the sea bed: nothing sees it under the opaque resin
            quads = quads[H.reshape(-1)[quads].max(axis=1) > -0.0025]
        nq = len(quads)
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(co))
        me.vertices.foreach_set("co", co.ravel())
        me.loops.add(nq * 4)
        me.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
        me.polygons.add(nq)
        me.polygons.foreach_set("loop_start", np.arange(0, nq * 4, 4, dtype=np.int32))
        me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(nq, dtype=bool))
        for k, v in attrs.items():
            me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", v[g].reshape(-1).astype(np.float32))
        me.materials.append(mat)
        return tm.P(e2f.link(bpy.data.objects.new(name, me), self.col), self.root)

    # -- Values

    @staticmethod
    def _sock(s, v, frame):
        s.default_value = v
        if frame is not None:
            s.keyframe_insert("default_value", frame=frame)

    def set_value(self, name, value, frame=None):
        """Set (and with a frame, key) the Value `name` in every material that has it: hazard, patch, aurora, g_<group>."""
        for s in self.values[name]:
            self._sock(s, value, frame)

    def lights(self, value, groups=None, frame=None):
        """The town lights of the named groups (None = all): 1 on, 0 dark."""
        for g in ([groups] if isinstance(groups, str) else self.groups if groups is None else groups):
            self.set_value("g_" + g, value, frame)

    def sweep(self, f0, step, groups=None, dur=5, on=False):
        """The groups go dark one after another (on=True: relight): group i changes from frame f0 + i*step, over dur frames."""
        for i, g in enumerate(groups or [q for q in self.groups if q != "others"]):
            self.lights(0.0 if on else 1.0, g, f0 + i * step)
            self.lights(1.0 if on else 0.0, g, f0 + i * step + dur)

    # -- power lines

    def path(self, pts, step=0.022):
        """Map-local ground points every `step` meters along a smooth line through (lat, lon) points."""
        c = [Vector((*self.xy(*p), 0)) for p in pts]
        c = [c[0] * 2 - c[1]] + c + [c[-1] * 2 - c[-2]]
        fine = []
        for i in range(1, len(c) - 2):
            a, b, d, e = c[i - 1:i + 3]
            for j in range(40):
                t = j / 40
                fine.append(0.5 * ((2 * b) + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
        fine.append(c[-2])
        s = [0.0]
        for a, b in zip(fine[:-1], fine[1:]):
            s.append(s[-1] + (b - a).length)
        n = max(3, round(s[-1] / step))
        out, k = [], 0
        for i in range(n + 1):
            q = s[-1] * i / n
            while k < len(s) - 2 and s[k + 1] < q:
                k += 1
            p = fine[k].lerp(fine[k + 1], (q - s[k]) / max(1e-9, s[k + 1] - s[k]))
            out.append(Vector((p.x, p.y, self.z(p.x, p.y))))
        return out

    def power_line(self, name, pts, h=0.0125, arm=0.0023, step=0.022, switches=False, live=1.0):
        """A long line: tiny steel lattice pylons with two copper wires. pts = [(lat, lon), ...].
        switches=True ends both ends in a switch arm that lifts to leave a gap (open_line)."""
        base = self.path(pts, step)
        nm = f"{self.low}_{name}"
        mt = mat_line(nm + "_wire", live)
        py, wi = Soup(), Soup()
        n = len(base)
        tops = []
        up = Vector((0, 0, h))
        for i, p in enumerate(base):
            w = base[min(i + 1, n - 1)] - base[max(i - 1, 0)]
            w.z = 0
            w.normalize()
            u = Vector((-w.y, w.x, 0))
            if switches and i in (0, n - 1):       # the terminal: two insulator posts on a pad
                py.box((p.x, p.y, p.z + 0.0006), (0.009, 0.009, 0.0016), 0)
                for sd in (-1, 1):
                    py.rod(p + u * arm * sd, p + u * arm * sd + up * 0.97, 0.0007, 1, 8)
            else:
                b, c = 0.0019, 0.0006
                sq = ((-1, -1), (1, -1), (1, 1), (-1, 1))
                q = [p + u * b * a + w * b * d for a, d in sq]
                t = [p + up * 0.80 + u * c * a + w * c * d for a, d in sq]
                for k in range(4):
                    j = (k + 1) % 4
                    mid = q[k].lerp(t[k], 0.42)
                    py.rod(q[k] - Vector((0, 0, 0.001)), t[k], 0.00028, 0, 4)
                    py.rod(mid, q[j].lerp(t[j], 0.42), 0.00020, 0, 3)
                    py.rod(mid, t[j], 0.00018, 0, 3)
                py.rod(p + up * 0.78, p + up * 1.14, 0.0005, 0, 4, 0.0002)
                py.rod(p + up * 1.03 - u * arm * 1.08, p + up * 1.03 + u * arm * 1.08, 0.00036, 0, 4)
                for sd in (-1, 1):
                    py.rod(p + up * 0.80, p + up * 1.03 + u * arm * sd, 0.00020, 0, 3)
            tops.append((p + up, u, w))
        lo, hi = (1, n - 2) if switches else (0, n - 1)
        for sd in (-1, 1):
            run = []
            for i in range(lo, hi):
                a, b = tops[i][0] + tops[i][1] * arm * sd, tops[i + 1][0] + tops[i + 1][1] * arm * sd
                run += [a.lerp(b, t) - Vector((0, 0, 0.0080 * t * (1 - t))) for t in (0, 0.2, 0.4, 0.6, 0.8)]
            run.append(tops[hi][0] + tops[hi][1] * arm * sd)
            wi.tube(run, 0.00036, 0, 5)
        o1 = py.obj(nm + "_pylons", [_plain("pylon", (0.33, 0.34, 0.35), 0.45, metallic=0.6), _porcelain()], self.col, self.root)
        o2 = wi.obj(nm + "_wires", [mt], self.col, self.root)
        arms = []
        if switches:
            for e, (i, j) in enumerate(((1, 0), (n - 2, n - 1))):
                a, v = tops[i][0], tops[j][0] - tops[i][0]
                L = v.length
                hinge = tm.root_at(f"{nm}_switch{e}", a, 0.0, self.col, self.root)
                hinge.rotation_euler = (0, -math.asin(v.z / L), math.atan2(v.y, v.x))
                hinge["shut"] = hinge.rotation_euler.y
                sp = Soup()
                for sd in (-1, 1):
                    sp.rod((0, arm * sd, 0), (L, arm * sd, 0), 0.00062, 0, 8)
                    for x in (0, L):
                        sp.ball((x, arm * sd, 0), 0.0011, 0)
                for x in (L * 0.12, L * 0.88):
                    sp.rod((x, -arm, 0), (x, arm, 0), 0.0006, 0, 6)
                sp.obj(f"{nm}_arm{e}", [mt], self.col, hinge)
                arms.append(hinge)
        d = {"pylons": o1, "wires": o2, "mat": mt, "live": mt.node_tree.nodes["live"].outputs[0], "arms": arms, "tops": [t[0] for t in tops], "dirs": [t[2] for t in tops],
             "ground": base, "ends": (base[0], base[-1])}
        self.lines[name] = d
        return d

    def line_live(self, name, value, frame=None):
        """1 = bright copper, 0 = dead gray."""
        self._sock(self.lines[name]["live"], value, frame)

    def open_line(self, name, t, frame=None, angle=62.0):
        """Switch a line (built with switches=True) out: t 0 = closed, 1 = both end arms lifted, a gap at each end."""
        for a in self.lines[name]["arms"]:
            a.rotation_euler.y = a["shut"] - rad(angle) * t
            if frame is not None:
                a.keyframe_insert("rotation_euler", frame=frame)

    # -- things that stand on the map

    def _scale(self, o, t, frame):
        s = max(0.0001, t) * o.get("size", 1.0)
        o.scale = (s, s, s)
        if frame is not None:
            o.keyframe_insert("scale", frame=frame)

    def pin(self, lat, lon, text, h=0.066, size=0.0145, name=None, color="white_paper", side=1):
        """A steel map pin with a small paper flag (letters `size` m high, facing the front; side -1 = flag to the left).
        Returns its root; pin_up(name, t) raises it."""
        name = name or text.lower().replace(" ", "_")
        m = tm.mats()
        r = tm.root_at(f"pin_{name}", self.local(lat, lon), 0.0, self.col, self.root)
        tm.rod(f"pin_{name}_needle", (0, 0, -0.003), (0, 0, h + 0.004), 0.0007, self.col, m["steel"], r, seg=8)
        tm.ball(f"pin_{name}_head", 0.0036, (0, 0, h + 0.006), self.col, m["pin_red"], 20, r)
        w, fh, N = size * (0.72 * len(text) + 1.0), size * 1.75, 16
        vs = []
        for i in range(N + 1):     # the paper: glued to the needle, very slightly wavy
            t = i / N
            y = -0.0009 + 0.0016 * math.sin(t * 5.2) * t
            vs += [(side * t * w, y, h - fh), (side * t * w, y, h)]
        sp = Soup()
        sp.add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)])
        sp.obj(f"pin_{name}_paper", [m[color]], self.col, r, angle=180)
        tm.label(f"pin_{name}_text", text, size, (side * w * 0.52, -0.0027, h - fh / 2), self.col, m["ink"], r, extrude=0.0001)
        self.pins[name] = r
        return r

    def pin_up(self, name, t, frame=None):
        self._scale(self.pins[name], t, frame)

    def bar(self, lat, lon, h, name, color="pin_red", r=0.006, dx=0.0):
        """A round bar standing on the map; bar_up(name, t) grows it from 0 to its height h."""
        p = self.local(lat, lon)
        sp = Soup()
        sp.rod((0, 0, 0), (0, 0, 1.0), r, 0, 32)
        o = sp.obj(f"bar_{name}", [tm.mats()[color]], self.col, self.root, (p.x + dx, p.y, p.z))
        o["h"] = h
        o.scale = (1, 1, h)
        self.pins["bar_" + name] = o
        return o

    def bar_up(self, name, t, frame=None):
        o = self.pins["bar_" + name]
        o.scale = (1, 1, max(0.0002, t * o["h"]))
        if frame is not None:
            o.keyframe_insert("scale", frame=frame)

    def _token_mesh(self):
        me = bpy.data.meshes.get("transformer_token")
        if me:
            return me
        sp = Soup()
        sp.box((0, 0, 0.0005), (0.0115, 0.0080, 0.0010), 2)
        sp.box((0, 0, 0.0040), (0.0088, 0.0050, 0.0062), 0)
        sp.box((0, 0, 0.0073), (0.0094, 0.0056, 0.0005), 0)
        for sy in (-1, 1):
            for i in range(7):
                sp.box((-0.0033 + i * 0.0011, sy * 0.0032, 0.0040), (0.0004, 0.0016, 0.0048), 0)
        sp.rod((-0.0030, 0.0016, 0.0100), (0.0030, 0.0016, 0.0100), 0.0011, 0, 14)
        for x in (-0.0018, 0.0018):
            sp.rod((x, 0.0016, 0.0074), (x, 0.0016, 0.0092), 0.0003, 0, 6)
        for x in (-0.0028, 0.0, 0.0028):
            for k in range(3):
                sp.rod((x, -0.0011, 0.0075 + k * 0.0011), (x, -0.0011, 0.0085 + k * 0.0011), 0.00075, 1, 10, 0.00040)
            sp.rod((x, -0.0011, 0.0107), (x, -0.0011, 0.0116), 0.0002, 2, 6)
        return sp.mesh("transformer_token", [_cm("token", mat_token), _plain("bushing", (0.34, 0.12, 0.06), 0.22, **{"Coat Weight": 0.6}), _steel()], 35)

    def token(self, lat, lon, size=1.0, yaw=0.0):
        """A tiny transformer (about 12 mm wide at size 1). Returns its index for damage() and token_up()."""
        i = len(self.tokens)
        r = tm.root_at(f"token{i}", self.local(lat, lon, -0.0003), yaw, self.col, self.root)
        r.scale = (size,) * 3
        r["size"] = size
        b = tm.P(e2f.link(bpy.data.objects.new(f"token{i}_body", self._token_mesh()), self.col), r)
        b.color = (1, 1, 1, 1)
        me = bpy.data.meshes.get("token_dot")
        if not me:
            sp = Soup()
            sp.ball((0, 0, 0), 0.0025, 0, 1.0, 20, 12)
            me = sp.mesh("token_dot", [_plain("red_dot", (0.70, 0.012, 0.008), 0.35, emission=0.55)], 180)
        dot = tm.P(e2f.link(bpy.data.objects.new(f"token{i}_dot", me), self.col), r)
        dot.location = (0, 0, 0.0155)
        dot.scale = (0.0001,) * 3
        self.tokens.append({"root": r, "body": b, "dot": dot})
        return i

    def token_up(self, i, t, frame=None):
        self._scale(self.tokens[i]["root"], t, frame)

    def damage(self, i, t, frame=None):
        """t 0 = sound, 1 = failed: the red dot grows above it, the paint goes to soot, it settles crooked."""
        k = self.tokens[i]
        k["dot"].scale = (max(0.0001, t),) * 3
        k["body"].color = (1 - t, 1 - t, 1 - t, 1)
        k["body"].rotation_euler = (rad(-3) * t, rad(7 if i % 2 else -7) * t, 0)
        if frame is not None:
            k["dot"].keyframe_insert("scale", frame=frame)
            k["body"].keyframe_insert("color", frame=frame)
            k["body"].keyframe_insert("rotation_euler", frame=frame)

    def shield(self, x, y, size=1.0, lean=22.0):
        """A small enamel shield at map-local x, y (about 21 mm high at size 1). shield_up(i, t) raises it."""
        i = len(self.shields)
        r = tm.root_at(f"shield{i}", (x, y, self.z(x, y)), 0.0, self.col, self.root)
        r["size"] = size
        r.scale = (size,) * 3
        brass = tm.mats()["brass"]
        half = [(0.0, 0.0), (0.0032, 0.0028), (0.0058, 0.0064), (0.0068, 0.0105), (0.0068, 0.0148), (0.0034, 0.0152), (0.0, 0.0170)]
        pts = half + [(-a, b) for a, b in reversed(half[1:-1])]

        def outline(k):
            return [(a * k, (b - 0.0095) * k) for a, b in pts]
        face = tm.root_at(f"shield{i}_face", (0, 0, 0.0125), 0.0, self.col, r)
        face.rotation_euler = (rad(90 - lean), 0, 0)
        tm.slab(f"shield{i}_rim", outline(1.0), -0.0012, 0.0, self.col, brass, 0.0003, face)
        tm.slab(f"shield{i}_blue", outline(0.80), -0.0002, 0.0007, self.col, _plain("shield_blue", (0.015, 0.13, 0.36), 0.22, **{"Coat Weight": 0.8}), 0.0003, face)
        tm.rod(f"shield{i}_stem", (0, 0.0010, -0.001), (0, 0.0014, 0.009), 0.0007, self.col, brass, r, 8)
        tm.cyl(f"shield{i}_foot", 0.0045, 0.0, 0.0012, self.col, brass, parent=r, seg=24)
        self.shields.append(r)
        return i

    def shield_up(self, i, t, frame=None):
        self._scale(self.shields[i], t, frame)

    def trip_flag(self, line, frac, side=1, size=1.0):
        """A small metal flag beside a line (side 1 = east of it), `frac` of the way along, lying flat; trip(i, t) flips it up."""
        g, dirs = self.lines[line]["ground"], self.lines[line]["dirs"]
        k = min(len(g) - 1, round(frac * (len(g) - 1)))
        u = Vector((-dirs[k].y, dirs[k].x, 0))
        q = g[k] + u * (0.013 * side * (1 if u.x >= 0 else -1))
        i = len(self.flags)
        z = max(self.z(q.x + a, q.y + b) for a in (-0.007, 0, 0.007) for b in (-0.018, -0.009, 0))
        r = tm.root_at(f"flag{i}", (q.x, q.y, z), 0.0, self.col, self.root)
        r.scale = (size,) * 3
        sp = Soup()
        sp.box((0, 0, -0.0004), (0.0150, 0.0042, 0.0032), 0)
        sp.rod((-0.0078, 0, 0.0022), (0.0078, 0, 0.0022), 0.0010, 0, 10)
        sp.obj(f"flag{i}_base", [tm.mats()["brass"]], self.col, r)
        hinge = tm.root_at(f"flag{i}_hinge", (0, 0, 0.0024), 0.0, self.col, r)
        tm.P(e2f.box(f"flag{i}_back", (0.0128, 0.0170, 0.0006), (0, -0.0090, 0.0002), self.col, _plain("flag_steel", (0.42, 0.43, 0.44), 0.35, metallic=0.8), bevel=0.0002), hinge)
        tm.P(e2f.box(f"flag{i}_face", (0.0128, 0.0170, 0.0005), (0, -0.0090, -0.00035), self.col, _plain("flag_red", (0.62, 0.030, 0.014), 0.30, emission=0.25), bevel=0.0002), hinge)
        self.flags.append(hinge)
        return i

    def trip(self, i, t, frame=None):
        """0 = lying flat (gray steel), 1 = standing (red face to the front)."""
        h = self.flags[i]
        h.rotation_euler = (rad(-76.0) * t, 0, 0)
        if frame is not None:
            h.keyframe_insert("rotation_euler", frame=frame)

    def line_box(self, line, frac, size=1.0):
        """New protection: a small blue box on legs under the line with a green lamp. box_up(i, t) makes it appear."""
        ln = self.lines[line]
        k = min(len(ln["ground"]) - 2, max(0, int(frac * (len(ln["ground"]) - 1))))
        g = (ln["ground"][k] + ln["ground"][k + 1]) / 2
        w = ln["dirs"][k]
        i = len(self.boxes)
        r = tm.root_at(f"box{i}", (g.x, g.y, self.z(g.x, g.y)), math.degrees(math.atan2(w.y, w.x)), self.col, self.root)
        r["size"] = size
        r.scale = (size,) * 3
        sp = Soup()
        for sx in (-1, 1):
            for sy in (-1, 1):
                sp.rod((sx * 0.0042, sy * 0.0030, -0.001), (sx * 0.0042, sy * 0.0030, 0.0050), 0.0005, 1, 6)
        sp.box((0, 0, 0.0052), (0.0118, 0.0092, 0.0008), 1)
        sp.box((0, 0, 0.0092), (0.0104, 0.0080, 0.0074), 0)
        for j in range(4):
            sp.box((-0.0036 + j * 0.0024, 0, 0.0092), (0.0009, 0.0086, 0.0058), 0)
        for sy in (-1, 1):
            sp.rod((0, sy * 0.0034, 0.0129), (0, sy * 0.0034, 0.0160), 0.0008, 1, 8, 0.0004)
        sp.ball((0, 0, 0.0138), 0.0015, 2, 1.0, 14, 8)
        sp.obj(f"box{i}_body", [_plain("box_paint", (0.17, 0.33, 0.44), 0.4, **{"Coat Weight": 0.2}), _steel(), _plain("box_lamp", (0.10, 0.95, 0.30), 0.3, emission=2.2)], self.col, r)
        self.boxes.append(r)
        return i

    def box_up(self, i, t, frame=None):
        self._scale(self.boxes[i], t, frame)

    def curtain(self, h=0.085, y=0.30):
        """The aurora's standing curtain over the north of the map (with aurora=True). Same Value: 'aurora'."""
        N = 160
        vs = []
        for i in range(N + 1):
            x = -0.41 + 0.82 * i / N
            yy = self.D * y + 0.020 * math.sin(x * 17) + 0.011 * math.sin(x * 41 + 1.3)
            vs += [(x, yy, 0.0), (x, yy + 0.016, h)]
        sp = Soup()
        sp.add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)])
        mt = mat_curtain(self.low + "_curtain", h)
        o = sp.obj(self.low + "_curtain", [mt], self.col, self.root, (0, 0, SEA_Z + 0.010), 180)
        o.visible_shadow = False
        self.values.setdefault("aurora", []).append(mt.node_tree.nodes["aurora"].outputs[0])
        return o

    # -- airliners

    def _airliner_mesh(self):
        me = bpy.data.meshes.get("airliner")
        if me:
            return me
        sp = Soup()
        L, R, seg = 0.046, 0.0023, 18
        prof = [(-0.5, 0.05, 0.55), (-0.44, 0.35, 0.42), (-0.30, 0.80, 0.14), (-0.16, 1.0, 0), (0.30, 1.0, 0), (0.40, 0.88, -0.05), (0.46, 0.60, -0.14), (0.49, 0.28, -0.22), (0.5, 0.03, -0.25)]
        vs = [(x * L, R * r * math.sin(2 * math.pi * k / seg), R * (r * math.cos(2 * math.pi * k / seg) + lift)) for x, r, lift in prof for k in range(seg)]
        fs = [(i * seg + k, (i + 1) * seg + k, (i + 1) * seg + (k + 1) % seg, i * seg + (k + 1) % seg) for i in range(len(prof) - 1) for k in range(seg)]
        sp.add(vs, fs)

        def wing(xr, xt, cr, ct, y0, y1, z0, z1, th, mat, vert=False):
            v = []
            for x, c, y, z, h in ((xr, cr, y0, z0, th), (xt, ct, y1, z1, th * 0.45)):
                for dx, dz in ((0.5, 0.0), (0.15, 0.5), (-0.5, 0.05), (0.15, -0.35)):
                    v.append((x + dx * c, dz * h, z) if vert else (x + dx * c, y, z + dz * h))
            sp.add(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], mat)
        for s in (-1, 1):
            wing(0.0015, -0.0085, 0.0098, 0.0026, s * 0.0012, s * 0.0215, -0.0010, 0.0012, 0.0012, 0)
            wing(-0.0195, -0.0235, 0.0046, 0.0019, s * 0.0004, s * 0.0078, 0.0010, 0.0015, 0.0006, 0)
            sp.rod((0.0052, s * 0.0076, -0.0024), (-0.0006, s * 0.0076, -0.0022), 0.00135, 1, 14, 0.00095)
            sp.box((0.0010, s * 0.0076, -0.0008), (0.0036, 0.0004, 0.0020), 0)
            sp.box((0.003, s * 0.00226, 0.0006), (0.027, 0.0002, 0.00042), 2)
        wing(-0.0185, -0.0232, 0.0066, 0.0030, 0, 0, 0.0014, 0.0092, 0.0007, 1, True)
        sp.box((0.0205, 0, 0.0011), (0.0014, 0.0024, 0.0006), 2)
        return sp.mesh("airliner", [_plain("jet_white", (0.62, 0.62, 0.61), 0.25, **{"Coat Weight": 0.5}), _plain("jet_blue", (0.05, 0.13, 0.24), 0.3, **{"Coat Weight": 0.5}), _plain("jet_window", (0.015, 0.018, 0.022), 0.2)], 35)

    def track(self, a, b, h=0.055, t=0.5, back=False, size=1.0):
        """An airliner on a thin wire arc from a to b (lat, lon), h meters above the sea at its highest; back=True
        flies from b to a. fly(i, t) puts it t of the way along. Its radio thread runs to the nearer shore."""
        i = len(self.planes)

        def unit(p):
            la, lo = rad(p[0]), rad(p[1])
            return Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
        A, B = unit(a), unit(b)
        w = A.angle(B)
        za, zb = self.local(*a).z, self.local(*b).z
        pts = []
        for k in range(61):
            q = k / 60
            v = (A * math.sin((1 - q) * w) + B * math.sin(q * w)) / math.sin(w)
            x, y = self.xy(math.degrees(math.asin(v.z)), math.degrees(math.atan2(v.y, v.x)))
            pts.append(Vector((x, y, za * (1 - q) + zb * q + 0.004 + h * (1 - (2 * q - 1) ** 4))))
        sp = Soup()
        sp.tube(pts, 0.00035, 0, 6)
        for p in (pts[0], pts[-1]):
            sp.rod((p.x, p.y, p.z - 0.006), (p.x, p.y, p.z + 0.0012), 0.0009, 0, 10)
            sp.rod((p.x, p.y, p.z - 0.006), (p.x, p.y, p.z - 0.0025), 0.0028, 0, 16, 0.0022)
        sp.obj(f"track{i}", [tm.mats()["brass"]], self.col, self.root)
        if back:
            pts = pts[::-1]
        r = tm.root_at(f"plane{i}", pts[0], 0.0, self.col, self.root)
        r.scale = (size,) * 3
        body = tm.P(e2f.link(bpy.data.objects.new(f"plane{i}_body", self._airliner_mesh()), self.col), r)
        body.location = (0, 0, 0.0030)
        shore = self.local(*(a if (t < 0.5) != back else b), 0.006)
        self.planes.append({"root": r, "pts": pts, "radio": self._thread(f"radio{i}", shore, r, (1.0, 0.30, 0.06), 2.2, 1.0), "sat": None})
        self.fly(i, t)
        return i

    def _thread(self, name, start, target, color, strength, reach):
        """A straight thread from a fixed point to a moving object (it follows by itself)."""
        mt = mat_thread(f"{self.low}_{name}", color, strength, reach)
        sp = Soup()
        sp.rod((0, 0, 0), (0, 1, 0), 0.00032, 0, 6)
        o = sp.obj(name, [mt], self.col, self.root, start)
        c = o.constraints.new("STRETCH_TO")
        c.target = target
        c.rest_length = 1.0
        c.volume = "NO_VOLUME"
        o.visible_shadow = False
        return mt.node_tree.nodes["reach"].outputs[0]

    def fly(self, i, t, frame=None):
        """Put airliner i at t (0..1) of its way. For a flight use fly_keys."""
        p = self.planes[i]
        q = min(max(t, 0.0), 1.0) * (len(p["pts"]) - 1)
        k = min(int(q), len(p["pts"]) - 2)
        a, b = p["pts"][k], p["pts"][k + 1]
        r = p["root"]
        r.location = a.lerp(b, q - k)
        r.rotation_euler = (0, -math.atan2((b - a).z, (b - a).xy.length), math.atan2((b - a).y, (b - a).x))
        if frame is not None:
            r.keyframe_insert("location", frame=frame)
            r.keyframe_insert("rotation_euler", frame=frame)

    def fly_keys(self, i, t0, t1, f0, f1, every=6):
        """Key a flight from t0 to t1 between the frames f0 and f1."""
        n = max(1, round((f1 - f0) / every))
        for k in range(n + 1):
            self.fly(i, t0 + (t1 - t0) * k / n, round(f0 + (f1 - f0) * k / n))

    def satellite(self, lat, lon, h=0.27):
        """A small satellite model on a tall thin stand, and a thread from it to every airliner built so far."""
        m = tm.mats()
        p = self.local(lat, lon)
        r = tm.root_at("satellite", p, 0.0, self.col, self.root)
        tm.cyl("sat_foot", 0.016, 0.0, 0.004, self.col, m["brass"], parent=r, seg=40, r1=0.013)
        tm.rod("sat_rod", (0, 0, 0.003), (0, 0, h), 0.0011, self.col, m["brass"], r, 10)
        top = tm.root_at("sat_top", (0, 0, h), 24.0, self.col, r)
        tm.P(e2f.box("sat_body", (0.020, 0.018, 0.026), (0, 0, 0.012), self.col, m["foil"], bevel=0.0008), top)
        tm.P(e2f.box("sat_deck", (0.021, 0.019, 0.0016), (0, 0, 0.0258), self.col, m["white"], bevel=0.0003), top)
        for s in (-1, 1):
            tm.rod(f"sat_boom{s}", (s * 0.010, 0, 0.012), (s * 0.020, 0, 0.012), 0.0007, self.col, m["alu"], top, 8)
            for k in range(3):
                o = tm.P(e2f.box(f"sat_panel{s}{k}", (0.0165, 0.0008, 0.022), (s * (0.0285 + k * 0.0175), 0, 0.012), self.col, m["solar"], bevel=0.0002), top)
                o.rotation_euler = (rad(-28), 0, 0)
        dish = tm.vlathe("sat_dish", [(0.0, 0.0), (0.0008, 0.004), (0.0030, 0.0085), (0.0034, 0.0085), (0.0012, 0.004), (0.0004, 0.0)], 32, self.col, [m["white"]], loc=(0, -0.0100, 0.010), parent=top)
        dish.rotation_euler = (rad(125), 0, 0)
        start = p + Vector((0, -0.008, h + 0.004))
        for i, pl in enumerate(self.planes):
            pl["sat"] = self._thread(f"satlink{i}", start, pl["root"], (0.12, 0.95, 0.55), 2.2, 0.0)
        self.sat = r
        return r

    def radio(self, i, t, frame=None):
        """The radio thread of airliner i: 1 = shore to plane, 0 = gone (it drops back to the shore)."""
        self._sock(self.planes[i]["radio"], t, frame)

    def satlink(self, i, t, frame=None):
        """The satellite thread of airliner i: 0 = none, 1 = satellite to plane (it grows from the satellite)."""
        self._sock(self.planes[i]["sat"], t, frame)

    # -- the telegraph line

    def telegraph(self, pts, h=0.024, step=0.034):
        """A copper wire on tiny wooden poles through (lat, lon) points."""
        base = self.path(pts, step)
        po, wi = Soup(), Soup()
        tops = []
        for i, p in enumerate(base):
            w = base[min(i + 1, len(base) - 1)] - base[max(i - 1, 0)]
            u = Vector((-w.y, w.x, 0)).normalized()
            po.rod(p - Vector((0, 0, 0.002)), p + Vector((0, 0, h)), 0.00100, 0, 9, 0.00075)
            c = p + Vector((0, 0, h * 0.88))
            po.rod(c - u * 0.0048, c + u * 0.0048, 0.00058, 0, 6)
            for s in (-1, 1):
                po.rod(c + u * 0.0040 * s, c + u * 0.0040 * s + Vector((0, 0, 0.0017)), 0.00075, 1, 10, 0.0005)
            tops.append(c + u * 0.0040 + Vector((0, 0, 0.0018)))
        run = []
        for a, b in zip(tops[:-1], tops[1:]):
            run += [a.lerp(b, k / 8) - Vector((0, 0, 0.0136 * (k / 8) * (1 - k / 8))) for k in range(8)]
        run.append(tops[-1])
        mt = mat_line("telegraph_wire", 1.0, signal=True)
        wi.tube(run, 0.00050, 0, 7)
        po.obj("telegraph_poles", [_wood("pole_wood", (0.085, 0.052, 0.028), (0.165, 0.105, 0.060), 0.8, 2.5, "Z"), _porcelain()], self.col, self.root)
        wi.obj("telegraph_wire", [mt], self.col, self.root)
        nn = mt.node_tree.nodes
        self.wire = {"mat": mt, "tops": tops, "ground": base, "signal": nn["signal"].outputs[0], "phase": nn["phase"].outputs[0]}
        return self.wire

    def signal(self, strength=None, phase=None, frame=None):
        """The dots and dashes on the telegraph wire: strength 0..1; phase = meters traveled (key it linearly)."""
        if strength is not None:
            self._sock(self.wire["signal"], strength, frame)
        if phase is not None:
            self._sock(self.wire["phase"], phase, frame)

    def battery(self, name, at, pole, side=1):
        """A pair of small glass battery jars at map-local (x, y), with a terminal block (side 1 = at the right end) and
        two leads. `pole` = the top of the wire's last pole: a drop wire runs from there to the block."""
        m = tm.mats()
        x, y = at
        z = max(self.z(x + a, y + b) for a in (-0.034, 0, 0.034) for b in (-0.014, 0, 0.014))
        nm = f"battery_{name}"
        r = tm.root_at(nm, (x, y, z), 0.0, self.col, self.root)
        tm.P(e2f.box(nm + "_tray", (0.070, 0.030, 0.0060), (0, 0, 0.0010), self.col, _wood("tray_wood", (0.12, 0.070, 0.036), (0.21, 0.130, 0.070)), bevel=0.0008), r)
        glass = _cm("jar_glass", lambda: e2f.mat_glass("jar_glass", (0.90, 0.97, 0.95), 1.45))
        acid = _plain("jar_acid", (0.50, 0.84, 0.90), 0.05, **{"Transmission Weight": 0.92, "IOR": 1.33})
        mats = [_plain("zinc", (0.42, 0.44, 0.46), 0.45, metallic=0.9), m["copper"], m["brass"]]
        z0, hj, rj, t0 = 0.0040, 0.024, 0.0095, 0.0008
        bx = 0.0265 * side
        block = Soup()
        block.box((bx, 0, 0.0062), (0.0110, 0.0200, 0.0048), 0)
        for sy in (-1, 1):
            block.rod((bx, sy * 0.0058, 0.0085), (bx, sy * 0.0058, 0.0140), 0.0012, 1, 12)
            block.ball((bx, sy * 0.0058, 0.0146), 0.0019, 1, 0.7, 14, 8)
        block.obj(nm + "_block", [m["matte_black"], m["brass"]], self.col, r)
        near, far = 0.0020 * side, -0.0215 * side
        for j, jx in enumerate((far, near)):
            j0 = tm.root_at(f"{nm}_jar{j}", (jx, 0, z0), 0.0, self.col, r)
            tm.vlathe(f"{nm}_glass{j}", [(0, 0), (0, rj), (hj * 0.90, rj), (hj * 0.95, rj * 0.93), (hj, rj * 1.02), (hj, rj * 1.02 - t0), (hj * 0.95, rj * 0.93 - t0), (hj * 0.90, rj - t0), (0.0015, rj - t0), (0.0015, 0)], 40, self.col, [glass], parent=j0)
            tm.vlathe(f"{nm}_acid{j}", [(0.0017, 0), (0.0017, rj - t0 - 0.0002), (hj * 0.72, rj - t0 - 0.0002), (hj * 0.72, 0)], 32, self.col, [acid], parent=j0)
            sp = Soup()
            for sx, mt in ((-1, 0), (1, 1)):
                sp.box((sx * 0.0036, 0, hj * 0.60), (0.0012, 0.0090, hj * 0.92), mt)
                sp.rod((sx * 0.0036, 0, hj * 1.04), (sx * 0.0036, 0, hj * 1.16), 0.0009, 2, 10)
                sp.ball((sx * 0.0036, 0, hj * 1.18), 0.0014, 2, 0.8, 12, 7)
            sp.obj(f"{nm}_plates{j}", mats, self.col, j0)
        ztop = z0 + hj * 1.18
        leads = []

        def lead(k, a, b, up, mat):
            """A stiff bent wire: hinged at a, its plug sits on b."""
            v = Vector(b) - Vector(a)
            hinge = tm.root_at(f"{nm}_lead{k}", a, 0.0, self.col, r)
            c1, c2 = Vector((0, 0, up)), v + Vector((0, 0, up))
            sp = Soup()
            sp.tube([(3 * (1 - t) ** 2 * t) * c1 + (3 * (1 - t) * t * t) * c2 + t ** 3 * v for t in [q / 18 for q in range(19)]], 0.00075, 0, 8)
            sp.rod(v, v + Vector((0, 0, 0.0042)), 0.0014, 1, 12)
            sp.obj(f"{nm}_leadwire{k}", [mat, m["matte_black"]], self.col, hinge)
            leads.append(hinge)
        a, b = Vector((far + 0.0036 * side, 0, ztop)), Vector((near - 0.0036 * side, 0, ztop))   # the strap between the jars stays
        link = Soup()
        link.tube([a.lerp(b, q / 12) + Vector((0, 0, 0.020 * (q / 12) * (1 - q / 12))) for q in range(13)], 0.0007, 0, 8)
        link.obj(nm + "_strap", [m["copper"]], self.col, r)
        lead(0, (near + 0.0036 * side, 0, ztop), (bx, 0.0058, 0.0155), 0.012, _plain("lead_red", (0.42, 0.035, 0.020), 0.55))
        lead(1, (far - 0.0036 * side, 0, ztop), (bx, -0.0058, 0.0155), 0.021, _plain("lead_black", (0.02, 0.02, 0.022), 0.55))
        e, pole = Vector((x + bx, y, z + 0.0090)), Vector(pole)
        sp = Soup()
        sp.tube([pole.lerp(e, q / 14) - Vector((0, 0, 0.016 * (q / 14) * (1 - q / 14))) for q in range(15)], 0.00050, 0, 7)
        sp.obj(nm + "_drop", [m["copper"]], self.col, self.root)
        self.jars[name] = {"root": r, "leads": leads, "side": side}
        return self.jars[name]

    def unplug(self, name, t, frame=None):
        """0 = the leads sit on the terminal block, 1 = both lifted off and swung aside."""
        side = self.jars[name]["side"]
        for k, h in enumerate(self.jars[name]["leads"]):
            s = side if k == 0 else -side
            h.rotation_euler = (0, rad(-38 - 6 * k) * side * min(1.0, 1.6 * t), rad(s * 52) * max(0.0, 1.6 * t - 0.6))
            if frame is not None:
                h.keyframe_insert("rotation_euler", frame=frame)


# ----------------------------------------------------------------------------- the room, dimmed


def dim_room(t, k, frame=None):
    """Turn the whole room's light to k (1 = the approved daylight, 0.35 = evening, so the town lights glow).
    t = what build_table returned."""
    lights = [t[key].data for key in ("daylight", "key", "fill", "rim", "soft") if t.get(key) is not None] + [o.data for o in t["washes"]]
    for li in lights:
        li["full"] = li.get("full", li.energy)
        li.energy = li["full"] * k
        if frame is not None:
            li.keyframe_insert("energy", frame=frame)
    w = bpy.context.scene.world
    s = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Strength"]
    w["full"] = w.get("full", s.default_value)
    Map._sock(s, w["full"] * k, frame)


# ----------------------------------------------------------------------------- the six maps


def _table(dim=1.0, back=("jars", "cup", "rolls")):
    t = table.build_table(lamp=False, fill=0.9, rim=0.8, rim_from=(-1.2, 1.3, 1.1), rim_aim=(0, 0, 0), soft=0.0, practicals=0.8, back=back, front=False)
    dim_room(t, dim)
    return t


def quebec(dim=0.62, flags=True, boxes=True, aurora=True, loc=ROOT_LOC):
    """Shots 82-84 and 123. Groups q1 (north) .. q8 (Montréal), others (the neighbors). Flags lie flat, boxes hidden, aurora 0."""
    t = _table(dim)
    mp = Map("QUEBEC", t["col"], loc, aurora=aurora)
    for n, pts in LINES["QUEBEC"].items():
        mp.power_line(n, pts)
    if flags:      # in tripping order, north to south
        for frac in (0.12, 0.27, 0.42, 0.57):
            for n, off in (("bay_west", 0.0), ("bay_mid", 0.03), ("bay_east", 0.05)):
                mp.trip_flag(n, frac + off)
    if boxes:
        for n, fr in (("bay_west", (0.20, 0.50)), ("bay_mid", (0.24, 0.54)), ("bay_east", (0.28, 0.62)), ("churchill", (0.22, 0.52))):
            for f in fr:
                mp.box_up(mp.line_box(n, f), 0.0)
    if aurora:
        mp.curtain()
    return {"t": t, "map": mp}


def nz(dim=0.72, loc=ROOT_LOC):
    """Shots 39, 40. Lines south_west, lakes, coast, north (all with switches); shields 0..5 at the ends of south_west,
    lakes and north (hidden)."""
    t = _table(dim)
    mp = Map("NZ", t["col"], loc)
    for n, pts in LINES["NZ"].items():
        mp.power_line(n, pts, switches=True, step=0.017, h=0.0115)
    for n in ("south_west", "lakes", "north"):
        for e in mp.lines[n]["ends"]:
            mp.shield_up(mp.shield(e.x + 0.0135, e.y - 0.004), 0.0)
    return {"t": t, "map": mp}


PIN_AT = {"MAINE": (45.4, -69.2), "IDAHO": (44.3, -114.6), "WISCONSIN": (44.5, -89.9)}


def usa(dim=0.62, pins=(), tokens=False, loc=ROOT_LOC):
    """Shots 98, 99, 102, 103, 105-107, 119. pins: any of MAINE, IDAHO, WISCONSIN. tokens: the thirty transformers."""
    t = _table(dim)
    mp = Map("USA", t["col"], loc)
    for p in pins:
        mp.pin(*PIN_AT[p], p, h=0.070, size=0.0175, name=p, side=-1 if p == "MAINE" else 1)
    if tokens:
        for i, (la, lo) in enumerate(USA_TOKENS):
            mp.token(la, lo, 1.15, (i * 37) % 50 - 25)
    return {"t": t, "map": mp}


def safrica(dim=0.75, loc=ROOT_LOC):
    """Shot 88. Tokens 0..7, all sound; damage(i, t) fails one."""
    t = _table(dim)
    mp = Map("SAFRICA", t["col"], loc)
    for i, (la, lo) in enumerate(SAF_TOKENS):
        mp.token(la, lo, 2.3, (-14, 10, 18, -8, 6, -16, 12, -4)[i])
    return {"t": t, "map": mp}


def atlantic(dim=0.7, loc=ROOT_LOC):
    """Shot 26. Airliners 0..4; radio threads on, satellite threads off."""
    t = _table(dim, back=("jars", "cup"))
    mp = Map("ATLANTIC", t["col"], loc)
    for a, b, h, at, back in LINES["ATLANTIC"]:
        mp.track(a, b, h, at, back)
    mp.satellite(47.5, -32.0, 0.205)
    return {"t": t, "map": mp}


def boston(dim=0.8, loc=ROOT_LOC):
    """Shot 75. The wire from Boston (phase 0) to Portland, batteries 'boston' and 'portland'."""
    t = _table(dim)
    mp = Map("BOSTON", t["col"], loc)
    w = mp.telegraph(LINES["BOSTON"])
    a, b = w["ground"][0], w["ground"][-1]
    mp.lights(0.0)                 # 1859: no electric light; the towns are plain beads
    mp.battery("boston", (a.x - 0.062, a.y + 0.004), w["tops"][0])
    mp.battery("portland", (b.x - 0.058, b.y + 0.024), w["tops"][-1])
    return {"t": t, "map": mp}


BUILD = {"QUEBEC": quebec, "NZ": nz, "USA": usa, "SAFRICA": safrica, "ATLANTIC": atlantic, "BOSTON": boston}


def build_maps(name, **kw):
    """Build the table room with one map on it. Returns dict(t = build_table's dict, map = Map)."""
    return BUILD[name](**kw)


camera = table.camera


# ----------------------------------------------------------------------------- the states of the sheet


def st_quebec_dark():
    d = quebec()
    mp = d["map"]
    for f, ndark, nflags, boxes, aur in ((0, 4, 7, 0, 0), (1, 8, 12, 0, 0), (2, 0, 6, 0, 0), (3, 0, 0, 1, 1), (4, 0, 0, 1, 1)):
        for i in range(8):
            mp.lights(0.0 if i < ndark else 1.0, f"q{i + 1}", f)
        for i in range(len(mp.flags)):
            mp.trip(i, 1.0 if i < nflags else 0.0, f)
        for i in range(len(mp.boxes)):
            mp.box_up(i, boxes, f)
        mp.set_value("aurora", aur, f)


def st_nz():
    mp = nz()["map"]
    for f, on in ((0, 0), (1, 1), (2, 1)):
        for n in ("south_west", "lakes", "north"):
            mp.open_line(n, on, f)
            mp.line_live(n, 1 - on, f)
        for i in range(len(mp.shields)):
            mp.shield_up(i, on, f)


def st_usa_dark():
    mp = usa(tokens=True)["map"]
    for f, dark, tok, pat in ((0, ("northeast", "upper_midwest"), 0, 0), (1, mp.groups, 0, 0), (2, (), 1, 1), (3, (), 1, 1)):
        for g in mp.groups:
            mp.lights(0.0 if g in dark else 1.0, g, f)
        for i in range(len(mp.tokens)):
            mp.token_up(i, tok, f)
            mp.damage(i, tok if i % 5 else 0, f)
        mp.set_value("patch", pat, f)


def st_usa_hazard():
    mp = usa(dim=0.7, pins=tuple(PIN_AT))["map"]
    for f, pins, hz in ((0, (), 1), (1, ("MAINE", "IDAHO"), 1), (2, ("WISCONSIN",), 0)):
        for p in PIN_AT:
            mp.pin_up(p, 1.0 if p in pins else 0.0, f)
        mp.set_value("hazard", hz, f)


def st_safrica():
    mp = safrica()["map"]
    for f, n in ((0, 3), (1, 6)):
        for i in range(8):
            mp.damage(i, 1.0 if i < n else 0.0, f)


def st_atlantic():
    mp = atlantic()["map"]
    for f, r in ((0, 1), (1, 0), (2, 0)):
        for i in range(len(mp.planes)):
            mp.radio(i, r, f)
            mp.satlink(i, 1 - r, f)


def st_boston():
    mp = boston()["map"]
    for f, u in ((0, 0), (1, 1), (2, 1)):
        for n in ("boston", "portland"):
            mp.unplug(n, u, f)


STATES = {"QUEBEC": quebec, "QUEBEC_DARK": st_quebec_dark, "NZ": st_nz, "USA": usa, "USA_DARK": st_usa_dark, "USA_HAZARD": st_usa_hazard,
          "SAFRICA": st_safrica, "ATLANTIC": st_atlantic, "BOSTON": st_boston}

WHOLE = (0.0, -0.145, 0.0)
VIEWS = {
    # state: [(name, target, az, dist, height above target, lens, fstop)]; the target is in table coordinates
    "QUEBEC": [("whole", WHOLE, 90, 0.80, 0.84, 36, 4.0), ("lines", (-0.17, 0.10, 0.02), 128, 0.30, 0.13, 40, 5.6), ("south", (-0.12, -0.20, 0.015), 70, 0.36, 0.20, 40, 5.6)],
    "QUEBEC_DARK": [("half", WHOLE, 90, 0.80, 0.84, 36, 4.0), ("dark", WHOLE, 90, 0.80, 0.84, 36, 4.0), ("flags", (-0.19, 0.08, 0.02), 104, 0.24, 0.12, 40, 6.3),
                    ("after", WHOLE, 90, 0.84, 0.74, 36, 4.0), ("boxes", (-0.16, 0.06, 0.02), 112, 0.28, 0.12, 40, 5.6)],
    "NZ": [("whole", WHOLE, 90, 0.78, 0.80, 36, 4.0), ("open", (-0.05, -0.20, 0.015), 96, 0.42, 0.30, 40, 5.6), ("gap", (-0.02, -0.17, 0.02), 110, 0.19, 0.11, 40, 8.0)],
    "USA": [("whole", WHOLE, 90, 0.84, 0.84, 36, 4.0), ("east", (0.22, -0.03, 0.01), 118, 0.40, 0.24, 40, 5.6)],
    "USA_DARK": [("regions", WHOLE, 90, 0.84, 0.84, 36, 4.0), ("all", WHOLE, 90, 0.84, 0.84, 36, 4.0), ("patched", WHOLE, 90, 0.84, 0.84, 36, 4.0), ("tokens", (0.25, 0.04, 0.02), 104, 0.24, 0.15, 40, 6.3)],
    "USA_HAZARD": [("hazard", WHOLE, 90, 0.84, 0.84, 36, 4.0), ("pins", (0.0, -0.12, 0.02), 90, 0.96, 0.62, 36, 4.0), ("wisconsin", (0.08, 0.02, 0.03), 98, 0.36, 0.20, 40, 5.6)],
    "SAFRICA": [("whole", WHOLE, 90, 0.80, 0.80, 36, 4.0), ("tokens", (0.12, -0.02, 0.02), 112, 0.34, 0.18, 40, 5.6)],
    "ATLANTIC": [("radio", (0.0, -0.09, 0.03), 90, 1.02, 0.70, 36, 4.0), ("satellite", (0.0, -0.09, 0.05), 90, 1.06, 0.55, 36, 4.0), ("plane", (-0.05, -0.04, 0.07), 112, 0.32, 0.10, 40, 5.6)],
    "BOSTON": [("whole", WHOLE, 90, 0.78, 0.70, 36, 4.0), ("line", (-0.03, -0.16, 0.03), 118, 0.36, 0.14, 40, 5.6), ("jars", (-0.105, -0.225, 0.018), 96, 0.21, 0.07, 45, 8.0)],
}

if __name__ == "__main__":
    import time
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:]
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "QUEBEC"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    STATES[STATE]()
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], f"{time.time() - T0:.1f}s", "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
