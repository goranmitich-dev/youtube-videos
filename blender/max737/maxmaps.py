"""737 MAX remake (video 14), set TABLE: the relief maps. The look and the room are Solar Superstorm's maps.py and GPS Down's
gpsmaps.py (imported, unchanged). Meters; table top z = 0, north +Y, camera on -Y.

  "$B" -b --factory-startup -P blender/max737/maxmaps.py -- out/max737/r3d/sets/maxmaps/java.blend --state JAVA
States JAVA, ETHIOPIA, TWO, WORLD; one camera per frame (VIEWS). Data: data/bake_maxmaps.mjs (real coasts and borders) and
maxmaps_data.py (written by hand, approximate).

In a chapter (TABLE scene):
    import maxmaps
    M = maxmaps.build_map("JAVA", clock="06:31")      # the whole room too: do not call build_table
    maxmaps.key_line(M, f0, f1); maxmaps.key_stop(M, f1)
M = dict(state, t (build_table's dict, t["col"] = the collection), map (the Map), maps {"JAVA": .., "ETHIOPIA": ..}, at {place:
world xyz}, ...). Map methods work too: map.place(lat, lon, lift) -> world xyz, map.pin(lat, lon, TEXT, h, size, name, side),
map.pin_up(name, t, frame), map.towns(v, frame).

build_map(state, scene=None, **kw)
  JAVA      pins=("JAKARTA", "BALI"), line=True, route=False (64), jet=False (58), tag="2 MONTHS OLD" (58), clock=None (86: "06:31"),
            light=0.0 (1 = evening), dim=0.80
  ETHIOPIA  pins=("ADDIS ABABA",), line=True, dim=0.80
  TWO       both, side by side (Java left at x -0.49, Ethiopia right at x +0.49); text pins as above
  WORLD     jets=True, pins=True, bulletin=False (True or dict(title=, word=)), progress=False (True or a text), dim=0.80
Lines are built undrawn; the operator pins, the marker and the bar are at 0 until keyed.

KEYS (each inserts its own keyframes; before the first one the thing is in its start pose)
  key_line(M, f0, f1, which=None)            the line draws on from the city. which = "JAVA" | "ETHIOPIA", needed in TWO only
  key_stop(M, frame, dur=16, which=None, fade=0.45)   it has stopped: gaps open in it (dashed) over dur frames, then the dashes grow
                                             faint, most at the far end, over 2 x dur. fade=1: gone. Nothing marks the end
  key_route(M, f0, f1)                       Bali -> Jakarta, over the map in a low arc (needs route=True)
  evening(M, v, frame=None)                  0 day .. 1 evening: the room dims, a low warm light, the towns light up
  key_ground(M, frame, group, dur=18, canada=True)   "CHINA" | "EUROPE" | "REST" | "USA" | "CANADA": its countries turn red one after
                                             another over dur frames. REST ends with Canada; canada=False leaves it out (Canada
                                             grounded the airplane on March 13, hours before the United States)
  key_fly(M, f0, f1, t0=0, t1=0.25)          the jets move along their ways (linear), pins under them
  key_settle(M, f0, f1)                      they come down and stand on the map, one a little after another
  key_pins(M, f0, f1)                        the operator pins grow out of the map, west to east
  key_jets_up(M, f0, f1)                     the jets with their pins grow out of the map (only if they must appear in a shot)
  key_highlight(M, f0, f1)                   the marker passes over the word on the bulletin
  key_progress(M, f0, f1, v0=0, v1=0.62)     the bar fills from v0 to v1 and sticks there
Values (M["map"].set_value(name, v, frame)): line_draw, line_dash, line_fade (0..1); route_draw; ground_CHINA, _EUROPE, _REST, _USA,
  _CANADA (0..1). On materials: "maxmaps_marker" Value "sweep", "maxmaps_bar" Value "progress".
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, *(os.path.join(HERE, "..", d) for d in ("gpsdown", "solarstorm", "titan", "newglenn", "lib"))):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import maps  # noqa: E402
import table  # noqa: E402
import table_models as tm  # noqa: E402
import gpsmaps  # noqa: E402
import maxmaps_data as md  # noqa: E402
from maps import SEA_Z, Soup, _cm, _plain, _step, _val, _wobble  # noqa: E402

rad = math.radians
LOC = maps.ROOT_LOC
GROUPS = ("CHINA", "EUROPE", "REST", "USA", "CANADA")
PAINT_RED = (0.55, 0.018, 0.012)          # words.PAINT_RED
LINE_WHITE = (0.86, 0.84, 0.78)
JET_LEN = 39.4

maps.MAPS.update(md.MAPS)
maps.RANGES.update(md.RANGES)
maps.TOWNS.update(md.TOWNS, MAX_WORLD={})


# ----------------------------------------------------------------------------- materials


def mat_line(name, prefix, length, dash=0.0062, emission=0.35):
    """A thin flight line. Attribute 'along' = meters from its start. Values <prefix>_draw / _dash / _fade."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.45, **{"Base Color": e2f.rgba(*LINE_WHITE), "Emission Color": e2f.rgba(*LINE_WHITE)})
    nd.set(bsdf, "Emission Strength", emission)
    a = nd.new("ShaderNodeAttribute", attribute_name="along").outputs["Fac"]
    draw, dsh, fade = _val(nd, prefix + "_draw"), _val(nd, prefix + "_dash"), _val(nd, prefix + "_fade")
    on = nd.math("LESS_THAN", a, nd.math("MULTIPLY", draw, length * 1.001))
    on = nd.math("MULTIPLY", on, nd.math("GREATER_THAN", draw, 0.0005))
    n = max(3, round(length / dash))
    u = nd.math("FRACT", nd.math("MULTIPLY", a, (n - 0.50) / length))
    gap = nd.math("GREATER_THAN", u, nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", dsh, 0.50)))
    on = nd.math("MULTIPLY", on, nd.math("SUBTRACT", 1.0, gap))
    far = nd.math("DIVIDE", a, length)
    faint = nd.math("MULTIPLY", fade, nd.math("ADD", 0.55, nd.math("MULTIPLY", far, 1.15)))
    on = nd.math("MULTIPLY", on, nd.math("SUBTRACT", 1.0, faint, clamp=True))
    out = next(q for q in nd.n if q.type == "OUTPUT_MATERIAL")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(on, mix.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    nd.l.new(bsdf.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def _ivory():
    return _plain("pin_ivory", (0.74, 0.71, 0.62), 0.16, **{"Coat Weight": 0.8})


def _sweep(nd, axis="X"):
    s = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), s.inputs[0])
    return s.outputs[axis]


# ----------------------------------------------------------------------------- the small jet


def _jet_collection():
    """The aircraft builder's own airliner (jet.py, far version) in a collection of its own, to be instanced at any size."""
    c = bpy.data.collections.get("maxmaps_jet")
    if c:
        return c
    c = bpy.data.collections.new("maxmaps_jet")
    try:
        import jet
        jet.build_jet("MAX", "WHITE", gear=False, covers=False, lod="far", col=c, name="mapjet")
    except Exception as e:                          # jet.py is being worked on: the older videos' small airliner instead
        print("JET FALLBACK", type(e).__name__, e)
        for o in list(c.all_objects):
            bpy.data.objects.remove(o)
        o = bpy.data.objects.new("mapjet_plain", maps.Map._airliner_mesh(None))
        o.scale = (JET_LEN / 0.046,) * 3
        o.location = (-JET_LEN / 2, 0, 3.0)
        c.objects.link(o)
    flat = {}
    for o in c.all_objects:          # the paint's fine waviness is made for a 39 m airplane: on a model this small it reads as crumpled paper
        for sl in o.material_slots:
            if sl.material and sl.material.use_nodes:
                if sl.material.name not in flat:
                    m = sl.material.copy()
                    for n in m.node_tree.nodes:
                        if n.type == "BUMP":
                            n.mute = True
                            n.inputs["Strength"].default_value = 0.0
                            for li in list(n.inputs["Strength"].links):
                                m.node_tree.links.remove(li)
                    flat[sl.material.name] = flat[m.name] = m
                sl.material = flat[sl.material.name]
    c.instance_offset = (-JET_LEN / 2, 0, 0)
    return c


def small_jet(name, length, col, parent):
    """An instance: the middle of the airplane on the origin, nose +X, the belly of the engines at about z 0."""
    o = bpy.data.objects.new(name, None)
    o.instance_type, o.instance_collection = "COLLECTION", _jet_collection()
    o.scale = (length / JET_LEN,) * 3
    return tm.P(e2f.link(o, col), parent)


# ----------------------------------------------------------------------------- the maps


class MaxMap(gpsmaps.GpsMap):
    def __init__(self, key, col, loc=LOC, cell=0.0010, **kw):
        keep = maps.CELL
        maps.CELL = cell
        try:
            super().__init__(key, col, loc, **kw)
        finally:
            maps.CELL = keep

    def flight_line(self, prefix, pts, arc=0.0, lift=0.0055, r=0.00085, emission=0.55, dash=0.0054):
        """A thin round line over the map through (lat, lon) points: level over the relief, or a low arc."""
        P = self.path(pts, 0.0014)
        n = len(P) - 1
        z = np.array([p.z for p in P])
        for _ in range(40):                                  # a calm line: over the ground, never following its bumps
            z = np.maximum(z, np.convolve(np.pad(z, 3, "edge"), np.ones(7) / 7, "valid"))
        if arc:                                              # high over the relief: a clean arc between its two ends
            z = np.linspace(z[0], z[-1], n + 1)
        up = np.minimum(1.0, np.arange(n + 1) * 0.0014 / 0.016)
        P = [Vector((p.x, p.y, z[i] + 0.0012 + (lift - 0.0012) * maps._smooth(up[i]) + arc * (1 - abs(2 * i / n - 1) ** 2.2))) for i, p in enumerate(P)]
        sp = Soup()
        sp.tube(P, r, 0, 10)
        L = max(sp.a)
        mt = mat_line(f"{self.low}_{prefix}", prefix, L, dash, emission)
        o = self._obj(prefix, sp, [mt], angle=180)
        for v in ("draw", "dash", "fade"):
            self._reg(mt, f"{prefix}_{v}")
        o["length"] = L
        return o

    def jet_on_pin(self, lat, lon, length=0.105, h=0.070, yaw=35.0, tag=None, size=0.0135, name="jet"):
        """58: a small airliner on a steel pin, a paper tag on the needle below it. Returns its root (scale it to raise it)."""
        m = tm.mats()
        r = tm.root_at(name + "_pin", self.local(lat, lon), 0.0, self.col, self.root)
        tm.rod(name + "_needle", (0, 0, -0.003), (0, 0, h + length * 0.036), 0.0010, self.col, m["steel"], r, 12)
        tm.cyl(name + "_collar", 0.0036, 0.0, 0.0022, self.col, m["brass"], parent=r, seg=28, r1=0.0026)
        a = tm.root_at(name + "_turn", (0, 0, h), yaw, self.col, r)
        small_jet(name + "_model", length, self.col, a)
        if tag:
            t = tm.label(name + "_tag_text", tag, size, (0, -0.00135, h * 0.42), self.col, m["ink"], r, extrude=0.00004)
            bpy.context.view_layer.update()
            w = t.dimensions.x + size * 1.1
            t.location.x = w / 2 + 0.001
            tm.P(e2f.box(name + "_tag", (w, 0.0005, size * 1.75), (w / 2 + 0.001, -0.0010, h * 0.42), self.col, m["white_paper"], bevel=0), r)
        return r

    def clock(self, lat, lon, text, yaw=0.0, w=0.066):
        """86: a small desk clock standing on the map, its display reading `text`."""
        k = w / 0.066
        r = tm.root_at("clock", self.local(lat, lon, 0.0002), yaw, self.col, self.root)
        tip = tm.root_at("clock_lean", (0, 0, 0.0008 * k), 0.0, self.col, r)
        tip.rotation_euler = (rad(-14), 0, 0)
        case = _plain("clock_case", (0.52, 0.52, 0.51), 0.38, **{"Coat Weight": 0.25})
        tm.P(e2f.box("clock_case", (0.066 * k, 0.019 * k, 0.032 * k), (0, 0.0105 * k, 0.0175 * k), self.col, case, bevel=0.0035 * k), tip)
        tm.P(e2f.box("clock_bezel", (0.0595 * k, 0.0012 * k, 0.0255 * k), (0, 0.0008 * k, 0.0175 * k), self.col, _plain("clock_glass", (0.006, 0.007, 0.008), 0.16), bevel=0.0005 * k), tip)
        for sx in (-1, 1):
            tm.P(e2f.box(f"clock_foot{sx}", (0.007 * k, 0.014 * k, 0.003 * k), (sx * 0.024 * k, 0.0110 * k, 0.0008 * k), self.col, tm.mats()["matte_black"], bevel=0.0005 * k), tip)
        tm.rod("clock_button", (0.016 * k, 0.0105 * k, 0.033 * k), (0.016 * k, 0.0105 * k, 0.0352 * k), 0.0032 * k, self.col, tm.mats()["matte_black"], tip, 24)
        lit, _ = e2f.mat_emission("clock_digits", (1.0, 0.93, 0.80), 1.6)
        t = tm.label("clock_text", text, 0.0190 * k, (0, -0.00002, 0.0175 * k), self.col, lit, tip, extrude=0.00008)
        bpy.context.view_layer.update()
        if t.dimensions.x > 0.053 * k:
            t.data.size *= 0.053 * k / t.dimensions.x
        return r


class World(MaxMap):
    """The world, Miller projection; every country is a piece of its own, parted by a groove."""

    def xy(self, lat, lon):
        R = self.W / (2 * math.pi)
        y = [1.25 * math.log(math.tan(math.pi / 4 + 0.4 * rad(v))) for v in (lat, *md.WORLD_LAT)]
        return R * rad(lon - self.spec["lon0"]), R * (y[0] - (y[1] + y[2]) / 2)

    def latlon(self, x, y):
        R = self.W / (2 * math.pi)
        a, b = (1.25 * math.log(math.tan(math.pi / 4 + 0.4 * rad(v))) for v in md.WORLD_LAT)
        return math.degrees(2.5 * (math.atan(math.exp((y / R + (a + b) / 2) / 1.25)) - math.pi / 4)), self.spec["lon0"] + math.degrees(x / R)

    def _terrain(self):
        s, W, D, mm = self.spec, self.W, self.D, 0.001
        self.nx, self.ny = int(W / maps.CELL) + 1, int(D / maps.CELL) + 1
        self.dx, self.dy = W / (self.nx - 1), D / (self.ny - 1)
        self.gx, self.gy = np.linspace(-W / 2, W / 2, self.nx), np.linspace(-D / 2, D / 2, self.ny)
        self.X, self.Y = X, Y = np.meshgrid(self.gx, self.gy)
        with open(s["file"]) as f:
            data = json.load(f)
        self.countries = data["countries"]
        idx = np.zeros((self.ny, self.nx), np.int32)
        for i, c in enumerate(self.countries):
            r = self._rings(c["rings"])
            if r:
                idx[self._inside(r)] = i + 1
        lakes = [self._shore(p) for p in self._rings(s["lakes"])]
        land = idx > 0
        for lake in lakes:
            land &= ~self._inside([lake])
        R = 7 * mm
        d = self._dist(self._rings(data["coast"], closed=False) + lakes, R)
        sd = np.where(land, d, -d)
        line = np.clip(1.45 - self._dist(self._rings(data["borders"], closed=False), 3 * mm) / (0.62 * mm), 0, 1) * (sd > 0.3 * mm)
        H = np.where(sd > 0, 0.9 * mm + 2.3 * mm * maps._smooth(sd / (1.3 * mm)), -4 * mm * maps._smooth(-sd / (1.6 * mm)))
        H += maps._smooth(sd / (6 * mm)) * (0.2 * mm + 0.9 * mm * maps._fbm(X / 0.022, Y / 0.022, 3, 5))
        mount = np.zeros_like(H)
        ridge = np.maximum(0.45 + 0.75 * maps._fbm(X / 0.0085, Y / 0.0085, 21, 4, ridged=True), 0)
        for pts, w, hgt in maps.RANGES[self.key]:
            q = self._dist([np.array([self.xy(la, lo) for lo, la in maps._dense(pts, False, 2.0)])], w * 2.6)
            mount += hgt * np.maximum(np.exp(-(q / w) ** 2) - math.exp(-2.6 ** 2), 0) * ridge
        H += 0.62 * mount * maps._smooth(sd / (4 * mm)) - 1.1 * mm * line
        self.H = H
        zero = np.zeros_like(H)
        snow = np.maximum(np.clip(mount / 0.0105, 0, 1) * s["snow"] * 1.6, maps._smooth((self._region(md.WORLD_ICE, R=0.01, wobble=0.002) - 0.47) / 0.06))
        # which piece: spread two cells out over the coast, so that a red piece is red to its very edge
        for _ in range(3):
            for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
                idx = np.where(idx == 0, np.roll(idx, st, ax), idx)
        start = {"CHINA": (104, 35), "EUROPE": (4, 50), "REST": (40, 9), "USA": (-96, 39), "CANADA": (-100, 56)}
        rank = {g: [] for g in GROUPS}
        for i, c in enumerate(self.countries):
            a = start[c["group"]]
            rank[c["group"]].append((math.hypot(c["c"][0] - a[0], c["c"][1] - a[1]) * (0.75 + 0.5 * ((i * 37) % 19) / 18), i))
        order, which = np.zeros(len(self.countries) + 1), np.zeros((len(self.countries) + 1, 5))
        for g, q in rank.items():
            for j, (_, i) in enumerate(sorted(q)):
                order[i + 1], which[i + 1, GROUPS.index(g)] = j / max(1, len(q) - 1) if len(q) > 1 else 0.0, 1
        w = which[idx]
        attrs = {"m1": np.stack([np.clip(sd / (5 * mm), 0, 1), np.clip(mount / 0.0065, 0, 1), line], -1), "m2": np.stack([zero] * 3, -1),
                 "m3": np.stack([snow, maps._smooth((self._region(md.WORLD_DRY, R=0.02, wobble=0.012) - 0.25) / 0.5), zero], -1),
                 "w1": w[..., :3], "w2": np.stack([w[..., 3], w[..., 4], order[idx]], -1)}
        self.groups, self.dots = [], {}
        lm, sm = self._world_land(s), maps.mat_sea(self.low + "_sea", s)
        self._mesh(self.low + "_land", H, 1, attrs, lm).location.z = SEA_Z
        self._mesh(self.low + "_sea", zero, 3, {"m1": np.stack([np.clip(-sd / R, 0, 1), zero, zero], -1)}, sm).location.z = SEA_Z
        for nn in lm.node_tree.nodes:
            if nn.type == "VALUE":
                self.values.setdefault(nn.name, []).append(nn.outputs[0])
        wood = maps._wood("frame_wood", (0.20, 0.115, 0.055), (0.33, 0.205, 0.105), 0.45, 1.6)
        tm.P(e2f.box(self.low + "_board", (W, D, 0.006), (0, 0, 0.0035), self.col, tm.mats()["matte_black"], bevel=0), self.root)
        ft, fh = 0.011, 0.0225
        for sy in (-1, 1):
            tm.P(e2f.box(f"{self.low}_frame_x{sy}", (W + 2 * ft, ft, fh), (0, sy * (D + ft) / 2, fh / 2), self.col, wood, bevel=0.0012), self.root)
        for sx in (-1, 1):
            o = tm.P(e2f.box(f"{self.low}_frame_y{sx}", (D, ft, fh), (sx * (W + ft) / 2, 0, fh / 2), self.col, wood, bevel=0.0012), self.root)
            o.rotation_euler = (0, 0, math.pi / 2)

    def _world_land(self, s):
        """The plaster of the other maps without town lights, and the red paint over each piece (Values ground_<group>)."""
        g = ["none"]
        mat = maps.mat_land(self.low + "_land", g, s)
        nd = e2f.Nodes(mat.node_tree)
        bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
        for k in ("Emission Color", "Emission Strength"):
            for li in list(bsdf.inputs[k].links):
                nd.l.remove(li)
        bsdf.inputs["Emission Strength"].default_value = 0.0
        nd.n["g_none"].outputs[0].default_value = 0.0
        a, b = maps._attr3(nd, "w1"), maps._attr3(nd, "w2")
        red = None
        for name, mine in zip(GROUPS, (*a, b[0], b[1])):
            v = nd.math("DIVIDE", nd.math("SUBTRACT", nd.math("MULTIPLY", _val(nd, "ground_" + name), 1.14), b[2]), 0.14, clamp=True)
            v = nd.math("MULTIPLY", v, _step(nd, mine, 0.35, 0.65))
            red = v if red is None else nd.math("MAXIMUM", red, v)
        co = e2f.object_coords(nd)
        n = nd.math("ADD", nd.math("MULTIPLY", nd.noise(60.0, 6.0, 0.62, co), 0.6), nd.math("MULTIPLY", nd.noise(400.0, 4.0, 0.6, co), 0.4))
        paint = nd.ramp(n, [(0.32, e2f.rgba(*(c * 0.46 for c in PAINT_RED))), (0.66, e2f.rgba(*(c * 0.74 for c in PAINT_RED)))])
        self._over(nd, bsdf, nd.math("MULTIPLY", red, 0.97), paint)
        line = maps._attr3(nd, "m1")[2]
        self._over(nd, bsdf, nd.math("MULTIPLY", line, 0.80), e2f.rgba(0.030, 0.022, 0.018))
        return mat

    # -- the operators' pins

    def add_pins(self, h=0.030):
        sp = Soup()
        sp.rod((0, 0, -0.003), (0, 0, h), 0.00055, 0, 8)
        sp.ball((0, 0, h + 0.0020), 0.0034, 1, 1.0, 20, 12)
        me = sp.mesh("operator_pin", [tm.mats()["steel"], _ivory()], 50)
        self.ops = []
        for i, (la, lo) in enumerate(sorted(md.OPERATORS, key=lambda p: p[1])):
            o = tm.P(e2f.link(bpy.data.objects.new(f"op_pin{i}", me), self.col), self.root)
            o.location = self.local(la, lo)
            o.rotation_euler = (rad(-7 + (i * 5) % 9), rad(-6 + (i * 7) % 13), 0)
            self.ops.append(o)

    # -- the jets

    def add_jets(self, length=0.050, h=0.046):
        self.jets, self.jet_h = [], h
        for i, (a, b) in enumerate(md.JETS):
            r = tm.root_at(f"wjet{i}", (0, 0, 0), 0.0, self.col, self.root)          # slides over the map
            body = tm.root_at(f"wjet{i}_up", (0, 0, h), 0.0, self.col, r)            # goes up and down
            small_jet(f"wjet{i}_model", length, self.col, body)
            sp = Soup()
            sp.rod((0, 0, 0), (0, 0, 1), 0.00055, 0, 8)
            needle = self._obj(f"wjet{i}_needle", sp, [tm.mats()["steel"]], r, (0, 0, SEA_Z - 0.003))
            self.jets.append({"root": r, "up": body, "needle": needle, "a": Vector(self.xy(*a)), "b": Vector(self.xy(*b)), "t": 0.0, "size": length})
            self.jet_at(i, 0.0)
            self.jet_height(i, 1.0)

    def _way(self, i, t):
        j = self.jets[i]
        v = j["b"] - j["a"]
        side = Vector((-v.y, v.x)) * (0.10 if i % 2 else -0.10)
        return j["a"] + v * t + side * (4 * t * (1 - t)), v + side * (4 - 8 * t)

    def jet_at(self, i, t, frame=None):
        p, v = self._way(i, t)
        r = self.jets[i]["root"]
        r.location = (p.x, p.y, 0)
        r.rotation_euler = (0, 0, math.atan2(v.y, v.x))
        self.jets[i]["t"] = t
        if frame is not None:
            r.keyframe_insert("location", frame=frame)
            r.keyframe_insert("rotation_euler", frame=frame)

    def jet_height(self, i, k, frame=None):
        """k 1 = up on its pin, 0 = standing on the map where it is now."""
        j = self.jets[i]
        p, v = self._way(i, j["t"])
        u, L = v.normalized(), j["size"]
        side = Vector((-u.y, u.x))
        ground = max(self.z(*(p + u * (x * L) + side * (y * L))) for x in (-0.45, -0.2, 0, 0.15, 0.3, 0.45) for y in (-0.13, 0, 0.13)) - L * 0.010
        top = SEA_Z + 0.004 + self.jet_h
        z = ground + (top - ground) * k
        j["up"].location = (0, 0, z)
        n = max(0.001, z + L * 0.035 - (SEA_Z - 0.003))
        j["needle"].scale = (1, 1, n)
        if frame is not None:
            j["up"].keyframe_insert("location", frame=frame)
            j["needle"].keyframe_insert("scale", frame=frame)


# ----------------------------------------------------------------------------- props in front of the world map


def add_bulletin(col, loc=(-0.290, -0.430, 0.0), yaw=7.0, title="BULLETIN", word="MCAS", w=0.150, h=0.190):
    """A printed sheet on a small oak easel. The word can be marked (key_highlight)."""
    m = tm.mats()
    r = tm.root_at("easel", loc, yaw, col)
    lean = rad(-13)
    wood = m["oak"]
    face = tm.root_at("easel_face", (0, 0, 0.026), 0.0, col, r)
    face.rotation_euler = (lean, 0, 0)
    for sx in (-1, 1):
        tm.P(e2f.box(f"easel_leg{sx}", (0.009, 0.009, h + 0.050), (sx * 0.050, 0.0085, (h + 0.050) / 2 - 0.0262), col, wood, bevel=0.0012), face)
    tm.P(e2f.box("easel_board", (w + 0.012, 0.0030, h + 0.010), (0, 0.0025, h / 2 + 0.003), col, _plain("easel_board", (0.30, 0.31, 0.32), 0.6), bevel=0.0008), face)
    tm.P(e2f.box("easel_ledge", (w + 0.024, 0.0170, 0.0065), (0, -0.0035, -0.0033), col, wood, bevel=0.0012), face)
    tm.P(e2f.box("easel_bar", (0.112, 0.008, 0.010), (0, 0.0155, h * 0.72), col, wood, bevel=0.0010), face)
    top, foot = Vector((0, 0.064, 0.026 + h * 0.70)), Vector((0, 0.125, 0.0035))
    tm.rod("easel_back", top, foot, 0.0042, col, wood, r, 12)
    tm.P(e2f.box("bulletin_sheet", (w, 0.0005, h), (0, 0.0005, h / 2), col, tm.mat_paper("bulletin_paper", (0.68, 0.67, 0.63)), bevel=0), face)
    gray, ink = _plain("print_gray", (0.30, 0.30, 0.30), 0.7), m["ink"]
    y = 0.00018
    L = -w / 2 + 0.013
    t = tm.label("bulletin_title", title, 0.0205, (L, y, h - 0.021), col, ink, face, extrude=0.00003, align="LEFT")
    bpy.context.view_layer.update()
    if t.dimensions.x > w - 0.026:
        t.data.size *= (w - 0.026) / t.dimensions.x
    tm.P(e2f.box("bulletin_rule", (w - 0.026, 0.0001, 0.0010), (0, y, h - 0.0365), col, ink, bevel=0), face)
    sp = Soup()

    def bar(zz, a=0.0, b=1.0):
        W = w - 0.026
        sp.box((L + W * (a + b) / 2, y, zz), (W * (b - a), 0.0001, 0.0028))
    for i, b in enumerate((1.0, 0.94, 0.70)):
        bar(h - 0.048 - i * 0.0076, 0, b)
    wz = h - 0.0885
    for i, b in enumerate((0.97, 1.0, 0.90, 1.0, 0.95, 0.52)):
        bar(wz - 0.021 - i * 0.0076, 0, b)
    for i, b in enumerate((1.0, 0.62)):
        bar(wz - 0.073 - i * 0.0076, 0, b)
    sp.obj("bulletin_lines", [gray], col, face)
    t = tm.label("bulletin_word", word, 0.0215, (L + 0.002, y, wz), col, ink, face, extrude=0.00003, align="LEFT")
    bpy.context.view_layer.update()
    ww = t.dimensions.x + 0.008
    mat, nd, bsdf = e2f.material("maxmaps_marker", Roughness=0.75, **{"Base Color": e2f.rgba(0.86, 0.72, 0.10)})
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    mix = nd.new("ShaderNodeMixShader")
    x = nd.math("ADD", nd.math("DIVIDE", _sweep(nd), ww), 0.5)
    nd.l.new(nd.math("LESS_THAN", nd.math("ADD", x, _wobble(nd, nd.noise(300.0, 2.0, 0.5, e2f.object_coords(nd)), 0.05)), nd.math("SUBTRACT", nd.math("MULTIPLY", _val(nd, "sweep"), 1.10), 0.05)), mix.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    nd.l.new(bsdf.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    o = tm.P(e2f.box("bulletin_mark", (ww, 0.00008, 0.0235), (L - 0.002 + ww / 2, 0.00021, wz - 0.0004), col, mat, bevel=0), face)
    o.visible_shadow = False
    return {"root": r, "face": face, "sweep": mat.node_tree.nodes["sweep"].outputs[0]}


def add_progress(col, text="IN WORK", loc=(0.0, -0.455, 0.0), w=0.230):
    """A small display on a stand: a word and a bar that fills (key_progress)."""
    m = tm.mats()
    r = tm.root_at("progress", loc, 0.0, col)
    tm.P(e2f.box("progress_foot", (0.100, 0.052, 0.006), (0, 0.010, 0.003), col, m["dark"], bevel=0.0018), r)
    tm.rod("progress_post", (0, 0.016, 0.005), (0, 0.016, 0.050), 0.0045, col, m["steel"], r, 20)
    f = tm.root_at("progress_face", (0, 0, 0.030), 0.0, col, r)
    f.rotation_euler = (rad(-16), 0, 0)
    hh = 0.074
    tm.P(e2f.box("progress_case", (w, 0.014, hh), (0, 0.0075, hh / 2), col, m["iron"], bevel=0.0035), f)
    tm.P(e2f.box("progress_glass", (w - 0.012, 0.0012, hh - 0.012), (0, 0.0003, hh / 2), col, _plain("progress_glass", (0.006, 0.008, 0.011), 0.20), bevel=0.0004), f)
    white, _ = e2f.mat_emission("progress_white", (0.92, 0.95, 1.0), 1.25)
    t = tm.label("progress_text", text, 0.0235, (0, -0.00042, hh * 0.68), col, white, f, extrude=0.00006)
    bpy.context.view_layer.update()
    if t.dimensions.x > w - 0.034:
        t.data.size *= (w - 0.034) / t.dimensions.x
    bw, bh, bz = w - 0.040, 0.0125, hh * 0.29
    for nm, sz, c in (("t", (bw + 0.0040, 0.0002, 0.0009), (0, bh / 2 + 0.0016)), ("b", (bw + 0.0040, 0.0002, 0.0009), (0, -bh / 2 - 0.0016)), ("l", (0.0009, 0.0002, bh + 0.0041), (-bw / 2 - 0.0016, 0)), ("r", (0.0009, 0.0002, bh + 0.0041), (bw / 2 + 0.0016, 0))):
        tm.P(e2f.box("progress_rim_" + nm, sz, (c[0], -0.00042, bz + c[1]), col, white, bevel=0), f)
    mat, nd, bsdf = e2f.material("maxmaps_bar", Roughness=0.3, **{"Base Color": e2f.rgba(0.02, 0.025, 0.03), "Emission Color": e2f.rgba(0.30, 0.62, 1.0)})
    x = nd.math("ADD", nd.math("DIVIDE", _sweep(nd), bw), 0.5)
    nd.set(bsdf, "Emission Strength", nd.math("ADD", 0.02, nd.math("MULTIPLY", nd.math("LESS_THAN", x, _val(nd, "progress")), 1.15)))
    tm.P(e2f.box("progress_bar", (bw, 0.0002, bh), (0, -0.00042, bz), col, mat, bevel=0), f)
    return {"root": r, "face": f, "value": mat.node_tree.nodes["progress"].outputs[0]}


# ----------------------------------------------------------------------------- the states


def _region_map(name, t, loc, pins):
    key = "MAX_" + name
    mp = MaxMap(key, t["col"], loc, cell=0.0010, towns=0.0)
    mp.towns(0.10)
    for i, (w, pts) in enumerate(md.RIVERS[key]):
        mp.river(i, pts, w)
    where = {"JAKARTA": (md.JAKARTA, -1), "BALI": (md.BALI, -1), "ADDIS ABABA": (md.ADDIS, -1)}
    for p in pins:
        la, lo = where[p][0]
        mp.pin(la, lo, p, h=0.046, size=0.0135, name=p, side=where[p][1])
        bpy.data.objects[f"pin_{p}_head"].data.materials[0] = _ivory()          # not red: red has a meaning in this video
    mp.flight_line("line", md.LINES[name])
    return mp


def _evening_light(M):
    o = e2f.area_light("evening_sun", (-1.9, 0.9, 0.62), (0.0, -0.05, 0.0), (0.55, 0.40), 0.0, (1.0, 0.50, 0.22), M["t"]["col"])
    M["evening_light"] = o.data


def java(pins=("JAKARTA", "BALI"), line=True, route=False, jet=False, tag="2 MONTHS OLD", clock=None, light=0.0, dim=0.80):
    t = maps._table(dim)
    mp = _region_map("JAVA", t, LOC, pins)
    M = {"t": t, "map": mp, "maps": {"JAVA": mp}, "dim": dim}
    if route:
        mp.flight_line("route", [md.BALI, (-7.45, 112.6), (-6.35, 109.4), md.JAKARTA], arc=0.034, lift=0.006, r=0.0012, emission=0.55)
    if jet:
        M["jet"] = mp.jet_on_pin(-5.05, 110.2, tag=tag)
    if clock:
        M["clock"] = mp.clock(-5.32, 108.05, clock, yaw=3.0)
    M["at"] = {"JAKARTA": mp.place(*md.JAKARTA), "BALI": mp.place(*md.BALI), "line_end": mp.place(*md.LINES["JAVA"][-1])}
    _evening_light(M)
    if light:
        evening(M, light)
    return M


def ethiopia(pins=("ADDIS ABABA",), line=True, dim=0.80):
    t = maps._table(dim)
    mp = _region_map("ETHIOPIA", t, LOC, pins)
    return {"t": t, "map": mp, "maps": {"ETHIOPIA": mp}, "dim": dim, "at": {"ADDIS ABABA": mp.place(*md.ADDIS), "line_end": mp.place(*md.LINES["ETHIOPIA"][-1])}}


TWO_X = 0.49


def two(pins=("JAKARTA", "BALI", "ADDIS ABABA"), dim=0.80):
    t = maps._table(dim)
    a = _region_map("JAVA", t, (-TWO_X, LOC[1], 0), [p for p in pins if p in ("JAKARTA", "BALI")])
    b = _region_map("ETHIOPIA", t, (TWO_X, LOC[1], 0), [p for p in pins if p == "ADDIS ABABA"])
    return {"t": t, "map": a, "maps": {"JAVA": a, "ETHIOPIA": b}, "dim": dim, "at": {"JAKARTA": a.place(*md.JAKARTA), "BALI": a.place(*md.BALI), "ADDIS ABABA": b.place(*md.ADDIS)}}


def world(jets=True, pins=True, bulletin=False, progress=False, dim=0.80):
    t = maps._table(dim)
    mp = World("MAX_WORLD", t["col"], LOC, cell=0.00085, towns=0.0)
    M = {"t": t, "map": mp, "maps": {"WORLD": mp}, "dim": dim, "at": {}}
    if jets:
        mp.add_jets()
    if pins:
        mp.add_pins()
        for o in mp.ops:
            o.scale = (0.0001,) * 3
    if bulletin:
        M["bulletin"] = add_bulletin(t["col"], **(bulletin if isinstance(bulletin, dict) else {}))
    if progress:
        M["progress"] = add_progress(t["col"], *([progress] if isinstance(progress, str) else []))
    return M


BUILD = {"JAVA": java, "ETHIOPIA": ethiopia, "TWO": two, "WORLD": world}


def build_map(state, scene=None, **kw):
    """Build the table room with the map(s) of a state. See the module docstring for the arguments and the returned dict."""
    M = BUILD[state](**kw)
    M["state"] = state
    return M


# ----------------------------------------------------------------------------- keys


def _ease(u):
    return u * u * (3 - 2 * u)


def _line(M, which):
    return M["maps"][which] if which else M["map"]


def key_line(M, f0, f1, which=None, name="line"):
    mp = _line(M, which)
    mp.set_value(name + "_draw", 0.0, f0)
    mp.set_value(name + "_draw", 1.0, f1)


def key_stop(M, frame, dur=16, which=None, fade=0.45):
    mp = _line(M, which)
    mp.set_value("line_dash", 0.0, frame)
    mp.set_value("line_dash", 1.0, frame + dur)
    mp.set_value("line_fade", 0.0, frame + dur // 2)
    mp.set_value("line_fade", fade, frame + dur // 2 + 2 * dur)


def key_route(M, f0, f1):
    key_line(M, f0, f1, name="route")


def evening(M, v, frame=None):
    maps.dim_room(M["t"], M["dim"] * (1 - v) + 0.27 * v, frame)
    for mp in M["maps"].values():
        mp.towns(0.10 + 0.90 * v, frame)
    li = M.get("evening_light")
    if li:
        li.energy = 26.0 * v
        if frame is not None:
            li.keyframe_insert("energy", frame=frame)


def key_ground(M, frame, group, dur=18, canada=True):
    mp = M["map"]
    mp.set_value("ground_" + group, 0.0, frame)
    mp.set_value("ground_" + group, 1.0, frame + dur)
    if group == "REST" and canada:
        key_ground(M, frame + round(dur * 0.8), "CANADA", max(4, round(dur * 0.3)))


def key_fly(M, f0, f1, t0=0.0, t1=0.25, every=8):
    mp = M["map"]
    n = max(1, round((f1 - f0) / every))
    for i in range(len(mp.jets)):
        for k in range(n + 1):
            mp.jet_at(i, t0 + (t1 - t0) * k / n, round(f0 + (f1 - f0) * k / n))
        _linear(mp.jets[i]["root"])


def _linear(o):
    import seq
    seq.set_linear(o)


def key_settle(M, f0, f1):
    """Call it after key_fly (they settle where the flight ended)."""
    mp = M["map"]
    n = len(mp.jets)
    one = max(6, round((f1 - f0) * 0.6))
    for i in range(n):
        a = f0 + round((f1 - f0 - one) * ((i * 7) % n) / max(1, n - 1))
        mp.jet_height(i, 1.0, a)
        mp.jet_height(i, 0.0, a + one)


def key_jets_up(M, f0, f1, dur=10):
    mp = M["map"]
    for i, j in enumerate(mp.jets):
        a = f0 + round((f1 - f0 - dur) * i / max(1, len(mp.jets) - 1))
        for s, f in ((0.0001, a), (1.0, a + dur)):
            j["root"].scale = (s, s, s)
            j["root"].keyframe_insert("scale", frame=f)


def key_pins(M, f0, f1, dur=7):
    ops = M["map"].ops
    for i, o in enumerate(ops):
        a = f0 + round((f1 - f0 - dur) * i / max(1, len(ops) - 1))
        for s, f in ((0.0001, a), (1.0, a + dur)):
            o.scale = (s, s, s)
            o.keyframe_insert("scale", frame=f)


def key_highlight(M, f0, f1):
    for v, f in ((0.0, f0), (1.0, f1)):
        maps.Map._sock(M["bulletin"]["sweep"], v, f)


def key_progress(M, f0, f1, v0=0.0, v1=0.62):
    for v, f in ((v0, f0), (v1, f1)):
        maps.Map._sock(M["progress"]["value"], v, f)


# ----------------------------------------------------------------------------- views and the demo

camera = table.camera
WHOLE = (0.0, -0.145, 0.0)
FLAT = (0.0, -0.090, 0.0)                 # the world: seen from higher, it is a wide, shallow map
_JAK = (-0.262, -0.078, 0.020)            # the Jakarta corner and its line (JAVA: map at x 0)
_ADD = (-0.050, -0.066, 0.020)
VIEWS = {
    # state: [(name, target, az, dist, height above target, lens, fstop)]; the target is in table coordinates
    "JAVA": [("drawing", _JAK, 96, 0.25, 0.20, 36, 6.3), ("line", _JAK, 96, 0.25, 0.20, 36, 6.3), ("whole", WHOLE, 90, 0.80, 0.80, 36, 4.0), ("jet", (0.0, -0.075, 0.066), 80, 0.38, 0.16, 40, 5.6), ("clock", (-0.238, -0.062, 0.020), 92, 0.28, 0.22, 36, 6.3), ("evening", (0.0, -0.165, 0.0), 90, 0.72, 0.62, 36, 4.0)],
    "ETHIOPIA": [("line", _ADD, 96, 0.25, 0.20, 36, 6.3), ("whole", WHOLE, 90, 0.80, 0.80, 36, 4.0)],
    # shot 8: one slide from "java" to "ethiopia" (same height and lens, the target moves along the table)
    "TWO": [("java", (_JAK[0] - TWO_X, _JAK[1], 0.020), 96, 0.27, 0.22, 36, 5.6), ("between", (0.0, -0.10, 0.015), 93, 0.50, 0.44, 36, 5.6), ("ethiopia", (_ADD[0] + TWO_X, _ADD[1], 0.020), 90, 0.27, 0.22, 36, 5.6), ("both", (0.0, -0.145, 0.0), 90, 1.35, 1.05, 36, 4.0)],
    "WORLD": [("china", FLAT, 90, 0.60, 1.03, 36, 4.0), ("all_but_us", FLAT, 90, 0.60, 1.03, 36, 4.0), ("all", FLAT, 90, 0.60, 1.03, 36, 4.0), ("low", (0.08, -0.06, 0.03), 78, 0.52, 0.24, 40, 5.6),
              ("bulletin", (-0.12, -0.33, 0.105), 86, 0.62, 0.25, 34, 5.6), ("progress", (0.0, -0.36, 0.060), 90, 0.52, 0.22, 36, 5.6)],
}


def demo(state):
    """The poses of the sheet, one a frame (0, 1, 2 ...)."""
    if state == "JAVA_KEYS":
        M = build_map("JAVA", route=True)
        key_line(M, 0, 20)
        key_stop(M, 20, 10)
        key_route(M, 30, 60)
        evening(M, 0.0, 30)
        evening(M, 1.0, 50)
        return M
    if state == "WORLD_KEYS":
        M = build_map("WORLD", bulletin=True, progress=True)
        key_jets_up(M, 0, 15)
        key_fly(M, 0, 30)
        key_settle(M, 30, 50)
        key_pins(M, 0, 40)
        key_highlight(M, 0, 20)
        key_progress(M, 0, 20)
        for f, g in ((5, "CHINA"), (20, "EUROPE"), (30, "REST"), (55, "USA")):
            key_ground(M, f, g)
        return M
    if state == "JAVA":
        M = build_map("JAVA", route=True, jet=True, clock="06:31")
        mp = M["map"]
        for f, (draw, dash, fade, jt, ck, rt, ev) in enumerate(((0.55, 0, 0, 0, 0, 0, 0), (1, 1, 0.45, 0, 0, 0, 0), (1, 0, 0, 0, 0, 0, 0), (0, 0, 0, 1, 0, 0, 0), (1, 1, 0.45, 0, 1, 0, 0), (0, 0, 0, 0, 0, 0.72, 1))):
            for n, v in (("line_draw", draw), ("line_dash", dash), ("line_fade", fade), ("route_draw", rt)):
                mp.set_value(n, v, f)
            for o, v in ((M["jet"], jt), (M["clock"], ck)):
                mp._scale(o, v, f)
            evening(M, ev, f)
    elif state in ("ETHIOPIA", "TWO"):
        M = build_map(state)
        for mp in M["maps"].values():
            for n, v in (("line_draw", 1.0), ("line_dash", 1.0), ("line_fade", 0.45)):
                mp.set_value(n, v)
    else:
        M = build_map("WORLD", bulletin=True, progress="IN WORK")
        mp = M["map"]
        rows = ((("CHINA",), 1, 0, 0, 0), (("CHINA", "EUROPE", "REST", "CANADA"), 0, 0, 0, 0), (GROUPS, 0, 0, 0, 0), (("CHINA",), 0.4, 0, 0, 0), ((), 0, 1, 1, 0), ((), 1, 0, 0, 1))
        for f, (red, up, pins, sheet, bar) in enumerate(rows):
            for g in GROUPS:
                mp.set_value("ground_" + g, 1.0 if g in red else 0.0, f)
            for i, j in enumerate(mp.jets):
                mp.jet_at(i, 0.25, f)
                mp.jet_height(i, up if f != 3 else float(i % 2), f)
                j["root"].scale = (0.0001 if pins else 1.0,) * 3
                j["root"].keyframe_insert("scale", frame=f)
            for o in mp.ops:
                o.scale = (1.0 if pins else 0.0001,) * 3
                o.keyframe_insert("scale", frame=f)
            mp._scale(M["bulletin"]["root"], sheet, f)
            mp._scale(M["progress"]["root"], bar, f)
        M["bulletin"]["sweep"].default_value, M["progress"]["value"].default_value = 1.0, 0.62
    return M


if __name__ == "__main__":
    import time
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:]
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "JAVA"
    views = VIEWS[STATE.replace("_KEYS", "")]              # <STATE>_KEYS: the key functions at work, frames 0-79, one camera
    if STATE.endswith("_KEYS"):
        views = views[2:3]
    scene = e2f.reset(frames=80 if STATE.endswith("_KEYS") else len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    demo(STATE)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], f"{time.time() - T0:.1f}s", "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
