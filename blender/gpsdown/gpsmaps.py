"""GPS Down (video 17), set TABLE: the relief maps. The look, frame and room are Solar Superstorm's maps.py (imported,
unchanged); this file adds this video's five maps and what stands on them. Meters; table top z = 0, north +Y, camera on -Y.

Build a state and render its views:
  "$B" -b --factory-startup -P blender/gpsdown/gpsmaps.py -- out/gpsdown/r3d/sets/gpsmaps/usa.blend --state USA
States: USA, PORTS, LORAN, COLORADO, EUROPE, BALTIC, BRITAIN; one camera per frame (VIEWS).

Data: coastlines and borders are real (data/bake_gpsmaps.mjs); lakes, rivers, ranges, towns, mast and port places are
written by hand in gpsmaps_data.py and approximate.

In a chapter (TABLE scene):
  import gpsmaps
  d = gpsmaps.build_gpsmaps("USA")     # builds the whole room too: do not call build_table; dim=, towns= as arguments
  mp = d["map"]; d["t"] = build_table's dict (d["t"]["col"] = the collection); d["at"] = {place: world (x, y, z)}
mp is a maps.Map with more methods, so mp.place(lat, lon, lift) (world coordinates), mp.pin, mp.lights ... work too.
EVERY setter takes frame=None: with a frame it also inserts a key, so an animation is two calls. t and v run 0..1.

Any map   mp.towns(v, frame) town lights | mp.set_value("focus", v, frame) the pale highlight of the country or states
USA       mp.pin_up("MAIN" | "BACKUP", t, frame); mp.station("MAIN" | "BACKUP", v, frame) the glow under the pin;
          mp.arrow(t, frame) the arrow drawn from MAIN (0) to BACKUP (1); mp.arrow_keys(f0, f1, t0=0, t1=1) keys it
PORTS     mp.port(i, v, frame): i = 0..7 or a name of PORTS; 0 = gray stud, 1 = amber with a glow
LORAN     mp.mast_on(i, v, frame): i = 0..19, west to east; mp.masts_off(f0, step, dur=4) one after another;
          mp.mast_up(i, t, frame). Value "wave": the rings on the ground travel outward, 1 = one ring spacing
COLORADO  mp.jam(radius=None, strength=None, frame=None): the shaded circle; JAM_R = 50 nautical miles at map scale.
          Value "jam_phase" (rings inside it, like "wave"); mp.transmitter_on(v, frame); mp.pin_up("DENVER", t, frame)
EUROPE    mp.pin_up("GERMANY" | "ITALY", t, frame) (built hidden); three hoops of eight satellites on a stand:
          mp.rings_up(t, frame), mp.rings_on(v, frame) 1 green, 0 dark, mp.rings_turn(degrees, frame)
BALTIC    mp.solid(t, frame): 0 = dashed amber route, 1 = solid white, filling from Helsinki; mp.route_up(t, frame) lifts the
          route out of the map; mp.stop_up(t, frame) the red X; mp.fly(0, t, frame), mp.fly_keys(0, t0, t1, f0, f1)
          and mp.plane_up(t, frame) the airliner; mp.beacon_up(t, frame), mp.beacon_on(v, frame) the mast at Tartu
BRITAIN   mp.mast_on(0, v, frame), mp.mast_up(0, t, frame), Value "wave"
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, *(os.path.join(HERE, "..", d) for d in ("solarstorm", "titan", "newglenn", "lib"))):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import maps  # noqa: E402
import maps_data  # noqa: E402
import table  # noqa: E402
import table_models as tm  # noqa: E402
import gpsmaps_data as gd  # noqa: E402
from maps import Soup, _cm, _mix_clear, _plain, _step, _val  # noqa: E402

rad = math.radians
ROOT_LOC = maps.ROOT_LOC
JAM_R = 0.8339 * gd.MAPS["COLORADO"]["k"]        # 50 nautical miles in degrees of latitude x scale = 0.096 m
AMBER, BLUE, GREEN = (1.0, 0.40, 0.04), (0.10, 0.42, 1.0), (0.12, 0.95, 0.40)
PORTS = [p[0] for p in gd.PORTS]

_usa = maps_data.MAPS["USA"]
gd.MAPS["GPS_USA"].update(lakes=_usa["lakes"], dry=_usa["dry"])
maps.MAPS.update(gd.MAPS)
maps.RANGES.update(gd.RANGES, GPS_USA=maps_data.RANGES["USA"])
maps.TOWNS.update(gd.TOWNS, GPS_USA={"towns": [p for g in maps_data.TOWNS["USA"].values() for p in g]})


# ----------------------------------------------------------------------------- materials


def _object_color(nd):
    """(color socket, alpha socket) of the object's own color: how one material serves many keyable lamps."""
    o = nd.new("ShaderNodeObjectInfo")
    return o.outputs["Color"], o.outputs["Alpha"]


def mat_glow(name, rings=0, strength=1.5):
    """Light lying on the map: the object's color, its alpha = how strong. rings > 0: rings that travel outward (Value 'wave')."""
    mat, nd, _ = e2f.material(name)
    color, alpha = _object_color(nd)
    r = nd.new("ShaderNodeAttribute", attribute_name="along").outputs["Fac"]
    fade = nd.math("SUBTRACT", 1.0, r, clamp=True)
    if rings:
        own = nd.new("ShaderNodeObjectInfo").outputs["Random"]
        u = nd.math("FRACT", nd.math("SUBTRACT", nd.math("ADD", nd.math("MULTIPLY", r, rings), own), _val(nd, "wave")))
        band = nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", u, 0.5)), 6.0), clamp=True)
        p = nd.math("MULTIPLY", nd.math("ADD", nd.math("MULTIPLY", band, 0.85), 0.10), nd.math("POWER", fade, 0.7))
    else:
        p = nd.math("POWER", fade, 2.0)
    _mix_clear(mat, nd, nd.math("MULTIPLY", p, alpha), color, strength)
    return mat


def mat_lamp(name, power=6.0, off=0.078):
    """A small lens: lit in the object's color x alpha, dark gray glass at alpha 0."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.22, **{"Coat Weight": 0.4})
    color, alpha = _object_color(nd)
    nd.set(bsdf, "Base Color", nd.mix(alpha, e2f.rgba(off, off, off * 1.03), color))
    nd.set(bsdf, "Emission Color", color)
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", alpha, power))
    return mat


def mat_mast(name, live, dead):
    """Mast paint; the object's alpha runs from dead (0) to live (1)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.42)
    nd.set(bsdf, "Base Color", nd.mix(_object_color(nd)[1], e2f.rgba(*dead), e2f.rgba(*live)))
    return mat


def _mast_mats():
    return [_cm("mast_white", lambda: mat_mast("mast_white", (0.66, 0.65, 0.62), (0.13, 0.135, 0.14))),
            _cm("mast_red", lambda: mat_mast("mast_red", (0.60, 0.035, 0.018), (0.075, 0.060, 0.058))),
            _plain("guy", (0.30, 0.31, 0.32), 0.4, metallic=0.6), _plain("mast_pad", (0.36, 0.355, 0.34), 0.8)]


def _enamel(name, color, emission=0.0):
    return _plain(name, color, 0.30, emission=emission, **{"Coat Weight": 0.5})


# ----------------------------------------------------------------------------- the map


class GpsMap(maps.Map):
    def __init__(self, key, col, loc=ROOT_LOC, towns=0.0, focus=0.0):
        super().__init__(key, col, loc)
        self.masts, self.ports, self.stations = [], [], {}
        self.land = bpy.data.objects[self.low + "_land"]
        self._focus(focus)
        self.towns(towns or 0.0)
        if towns is None:          # no towns at all, not even the unlit beads
            bpy.data.objects.remove(bpy.data.objects[self.low + "_lights_towns"])

    def towns(self, v, frame=None):
        self.lights(v, None, frame)

    # -- paint layers added on top of the land's color

    def _land_nodes(self):
        nd = e2f.Nodes(self.land.data.materials[0].node_tree)
        return nd, next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")

    def _over(self, nd, bsdf, fac, color):
        nd.set(bsdf, "Base Color", nd.mix(fac, bsdf.inputs["Base Color"].links[0].from_socket, color))

    def _focus(self, v0):
        s = self.spec
        polys = s.get("focus")
        if polys is None:
            import json
            with open(os.path.join(maps.DATA, s["file"] + ".json")) as f:
                polys = json.load(f)["focus"]
        if not polys:
            return
        m = self._region(polys, wobble=0.0)
        self.land.data.attributes.new("focus", "FLOAT", "POINT").data.foreach_set("value", m.reshape(-1).astype(np.float32))
        nd, bsdf = self._land_nodes()
        a = nd.new("ShaderNodeAttribute", attribute_name="focus").outputs["Fac"]
        v = _val(nd, "focus", v0)
        self.values["focus"] = [v]
        self._over(nd, bsdf, nd.math("MULTIPLY", _step(nd, a, 0.49, 0.51), nd.math("MULTIPLY", v, 0.52)), e2f.rgba(0.47, 0.40, 0.20))
        if self.key in ("GPS_USA", "COLORADO"):       # a drawn state line (coasts need none)
            line = nd.math("SUBTRACT", 1.0, _step(nd, nd.math("ABSOLUTE", nd.math("SUBTRACT", a, 0.5)), 0.012, 0.022))
            self._over(nd, bsdf, nd.math("MULTIPLY", line, nd.math("MULTIPLY", v, 0.75)), e2f.rgba(0.045, 0.035, 0.025))

    # -- small tools

    def _obj(self, name, soup, mats, parent=None, loc=(0, 0, 0), angle=40):
        return soup.obj(f"{self.low}_{name}", mats, self.col, parent or self.root, loc, angle)

    def _color(self, o, color, v, frame):
        o.color = (*color, max(0.0, v))
        if frame is not None:
            o.keyframe_insert("color", frame=frame)

    def _drape(self, name, x, y, R, mat, lift=0.0012, rings=12, seg=48):
        """A round sheet that follows the relief around map-local x, y; attribute 'along' = 0 in the middle, 1 at the rim."""
        def clampz(px, py):
            return self.z(px, py) + lift
        vs, al = [(x, y, clampz(x, y))], [0.0]
        for i in range(1, rings + 1):
            for k in range(seg):
                a = 2 * math.pi * k / seg
                px = min(max(x + R * i / rings * math.cos(a), -self.W / 2 + 0.0005), self.W / 2 - 0.0005)
                py = min(max(y + R * i / rings * math.sin(a), -self.D / 2 + 0.0005), self.D / 2 - 0.0005)
                vs.append((px, py, clampz(px, py)))
                al.append(i / rings)
        fs = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
        for i in range(rings - 1):
            p, q = 1 + i * seg, 1 + (i + 1) * seg
            fs += [(p + k, q + k, q + (k + 1) % seg, p + (k + 1) % seg) for k in range(seg)]
        sp = Soup()
        sp.add(vs, fs, 0, al)
        o = self._obj(name, sp, [mat], angle=180)
        o.visible_shadow = False
        return o

    def _reg(self, mat, name):
        """Make a material's Value node reachable by set_value."""
        s = mat.node_tree.nodes[name].outputs[0]
        if s not in self.values.setdefault(name, []):
            self.values[name].append(s)

    def river(self, i, pts, w):
        """A thin ribbon of the sea's resin along (lon, lat) points."""
        P = self.path([(la, lo) for lo, la in pts], 0.0030)
        vs = []
        for j, p in enumerate(P):
            q = P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]
            p = Vector((p.x + 0.0022 * math.sin(j * 0.9 + i) * math.sin(j * 0.23), p.y + 0.0022 * math.cos(j * 0.7 + i), 0))      # small bends
            u = Vector((-q.y, q.x, 0)).normalized() * (w / 2) * (0.45 + 0.55 * min(1.0, j / 40))
            if max(abs(p.x) - self.W / 2, abs(p.y) - self.D / 2) > -0.003:
                if len(vs) > 2:
                    break
                vs = []
                continue
            z = max(self.z(p.x, p.y), self.z(p.x + u.x, p.y + u.y), self.z(p.x - u.x, p.y - u.y)) + 0.0004
            vs += [(p.x - u.x, p.y - u.y, z), (p.x + u.x, p.y + u.y, z)]
        sp = Soup()
        sp.add(vs, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(len(vs) // 2 - 1)])
        return self._obj(f"river{i}", sp, [_plain("river", (0.012, 0.060, 0.095), 0.22, **{"Coat Weight": 0.3})], angle=180)

    def _curve(self, name, runs, r, mat):
        """A round bar along each run of points (a curve, so bevel_factor_end can draw it)."""
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 4, True
        cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = "SPLINE"
        for run in runs:
            s = cu.splines.new("POLY")
            s.points.add(len(run) - 1)
            for p, q in zip(s.points, run):
                p.co = (*q, 1)
        cu.materials.append(mat)
        return tm.P(e2f.link(bpy.data.objects.new(name, cu), self.col), self.root)

    @staticmethod
    def _factor(o, t, frame):
        o.data.bevel_factor_end = min(1.0, max(0.0, t))
        o.hide_render = False
        if frame is not None:
            o.data.keyframe_insert("bevel_factor_end", frame=frame)

    def _arc(self, a, b, h, n=80, z0=0.0):
        A, B = self.local(*a, z0), self.local(*b, z0)
        return [A.lerp(B, i / n) + Vector((0, 0, h * (1 - abs(2 * i / n - 1) ** 2.1))) for i in range(n + 1)]

    def pin(self, lat, lon, text, h=0.066, size=0.0145, name=None, side=1, lean=24.0, color="white_paper"):
        """maps.Map.pin with a flat paper flag, printed letters and the pin leaning back, so that it reads from above."""
        name, m = name or text, tm.mats()
        r = tm.root_at(f"pin_{name}", self.local(lat, lon), 0.0, self.col, self.root)
        r.rotation_euler = (rad(-lean), 0, 0)
        tm.rod(f"pin_{name}_needle", (0, 0, -0.003), (0, 0, h + 0.004), 0.0008, self.col, m["steel"], r, seg=8)
        tm.ball(f"pin_{name}_head", 0.0042, (0, 0, h + 0.006), self.col, m["pin_red"], 24, r)
        t = tm.label(f"pin_{name}_text", text, size, (0, -0.00125, h - size * 0.85), self.col, m["ink"], r, extrude=0.00004)
        bpy.context.view_layer.update()
        w, fh = t.dimensions.x + size * 0.9, size * 1.65
        t.location.x = side * w * 0.51
        tm.P(e2f.box(f"pin_{name}_paper", (w, 0.0004, fh), (side * w / 2, -0.0009, h - size * 0.85), self.col, m[color], bevel=0), r)
        self.pins[name] = r
        return r

    # -- USA: the two stations and the switch arrow

    def add_stations(self):
        g = _cm("glow", lambda: mat_glow("map_glow"))
        for n, side in (("MAIN", 1), ("BACKUP", -1)):
            la, lo = gd.STATIONS[n]
            self.pin(la, lo, n, h=0.066, size=0.0235, name=n, side=side)
            x, y = self.xy(la, lo)
            self.stations[n] = self._drape("glow_" + n.lower(), x, y, 0.040, g, 0.0016)
            self.station(n, 0.0)
        self._arrow = pts = self._arc(gd.STATIONS["MAIN"], gd.STATIONS["BACKUP"], 0.050, z0=0.006)[3:-3]
        m = _enamel("arrow_blue", (0.030, 0.20, 0.62), 0.22)
        self.arrow_bar = self._curve("switch_arrow", [pts], 0.0024, m)
        sp = Soup()
        sp.rod((-0.004, 0, 0), (0.014, 0, 0), 0.0068, 0, 28, 0.0002)
        self.arrow_tip = self._obj("arrow_tip", sp, [m])
        self.arrow(0.0)

    def station(self, name, v, frame=None):
        self._color(self.stations[name], AMBER if name == "MAIN" else BLUE, v, frame)

    def arrow(self, t, frame=None):
        P = self._arrow
        q = min(max(t, 0.0), 1.0) * 0.945 * (len(P) - 1)       # the bar ends inside the tip
        k = min(int(q), len(P) - 2)
        d = P[k + 1] - P[k]
        self._factor(self.arrow_bar, q / (len(P) - 1), frame)
        o = self.arrow_tip
        o.location = P[k].lerp(P[k + 1], q - k)
        o.rotation_euler = (0, -math.atan2(d.z, d.xy.length), math.atan2(d.y, d.x) % (2 * math.pi))
        s = max(0.0001, min(1.0, t * 8))
        o.scale = (s, s, s)
        for ob in (o, self.arrow_bar):
            ob.hide_render = t <= 0
            if frame is not None:
                ob.keyframe_insert("hide_render", frame=frame)
        if frame is not None:
            for p in ("location", "rotation_euler", "scale"):
                o.keyframe_insert(p, frame=frame)

    def arrow_keys(self, f0, f1, t0=0.0, t1=1.0):
        """Draw the arrow from t0 to t1 between two frames, slow at both ends (a key on every frame)."""
        for f in range(int(f0), int(f1) + 1):
            u = (f - f0) / max(1, f1 - f0)
            self.arrow(t0 + (t1 - t0) * u * u * (3 - 2 * u), f)

    # -- the ports

    def add_ports(self):
        g, lens = _cm("glow", lambda: mat_glow("map_glow")), _cm("lamp", lambda: mat_lamp("map_lamp", 0.75, 0.42))
        for name, la, lo in gd.PORTS:
            p = self.local(la, lo)
            sp = Soup()
            sp.rod((0, 0, -0.002), (0, 0, 0.0030), 0.0074, 0, 32, 0.0066)
            self._obj("port_base_" + name, sp, [tm.mats()["steel"]], loc=p)
            sp = Soup()
            sp.ball((0, 0, 0.0030), 0.0054, 0, 0.85, 28, 14)
            lamp = self._obj("port_" + name, sp, [lens], loc=p, angle=180)
            halo = self._drape("port_glow_" + name, p.x, p.y, 0.028, g, 0.0016)
            self.ports.append((lamp, halo))
            self.port(len(self.ports) - 1, 0.0)

    def port(self, i, v, frame=None):
        i = PORTS.index(i) if isinstance(i, str) else i
        for o in self.ports[i]:
            self._color(o, AMBER, v, frame)

    # -- radio masts

    def _mast_mesh(self, h, w):
        nm = f"radio_mast_{h:.3f}"
        me = bpy.data.meshes.get(nm)
        if me:
            return me
        sp = Soup()
        up = Vector((0, 0, 1))
        cor = [Vector((math.cos(a), math.sin(a), 0)) * w for a in (rad(90), rad(210), rad(330))]
        n = 14
        foot = 0.05 * h
        for i in range(n):
            z0, z1 = foot + (h - foot) * i / n, foot + (h - foot) * (i + 1) / n
            m = 1 if (i // 2) % 2 == 0 else 0
            for k in range(3):
                a, b = cor[k], cor[(k + 1) % 3]
                sp.rod(a + up * z0, a + up * z1, w * 0.17, m, 5)
                sp.rod((a if i % 2 else b) + up * z0, (b if i % 2 else a) + up * z1, w * 0.10, m, 4)
                sp.rod(a + up * z1, b + up * z1, w * 0.10, m, 4)
        sp.rod((0, 0, 0), (0, 0, foot), w * 0.25, 2, 10, w * 1.0)          # the insulator the mast stands on
        sp.rod((0, 0, -0.004), (0, 0, 0.0012), w * 2.6, 3, 24)
        for q, reach in ((0.50, 0.24), (0.96, 0.40)):
            for k in range(3):
                a = rad(90 + 120 * k)
                sp.rod((w * math.cos(a), w * math.sin(a), h * q), (h * reach * math.cos(a), h * reach * math.sin(a), -0.001), max(0.00016, h * 0.0022), 2, 4)
        hut = w * 2.0
        sp.box((w * 5.2, -w * 1.5, hut * 0.35), (hut * 1.5, hut, hut * 1.1), 0)
        sp.box((w * 5.2, -w * 1.5, hut * 0.95), (hut * 1.7, hut * 1.2, hut * 0.14), 3)
        return sp.mesh(nm, _mast_mats(), 35)

    def mast(self, lat, lon, h=0.062, w=0.0017, reach=0.045, rings=3, color=(1.0, 0.62, 0.20), name=None):
        """A guyed radio mast (red and white, a lamp on top, rings on the ground). Returns its index."""
        i = len(self.masts)
        nm = name or f"mast{i}"
        p = self.local(lat, lon)
        r = tm.root_at(nm, p, 0.0, self.col, self.root)
        body = tm.P(e2f.link(bpy.data.objects.new(nm + "_body", self._mast_mesh(h, w)), self.col), r)
        sp = Soup()
        sp.ball((0, 0, h + w * 0.7), min(w * 1.45, 0.0034), 0, 1.0, 16, 10)
        lamp = self._obj(nm + "_lamp", sp, [_cm("mast_lamp", lambda: mat_lamp("mast_lamp", 3.6))], r, angle=180)
        g = _cm(f"rings{rings}", lambda: mat_glow(f"mast_rings{rings}", rings, 0.95))
        self._reg(g, "wave")
        halo = self._drape(nm + "_rings", p.x, p.y, reach, g, 0.0018, 18, 56)
        self.masts.append({"root": r, "body": body, "lamp": lamp, "halo": halo, "color": color})
        self.mast_on(i, 1.0)
        return i

    def mast_on(self, i, v, frame=None):
        k = self.masts[i]
        self._color(k["body"], (1, 1, 1), v, frame)
        self._color(k["lamp"], k["color"], v, frame)
        self._color(k["halo"], k["color"], v, frame)

    def mast_up(self, i, t, frame=None):
        self._scale(self.masts[i]["root"], t, frame)

    def masts_off(self, f0, step, dur=4, order=None):
        """The lamps go out one after another: mast order[i] from frame f0 + i*step, over dur frames."""
        for j, i in enumerate(order or range(len(self.masts))):
            self.mast_on(i, 1.0, round(f0 + j * step))
            self.mast_on(i, 0.0, round(f0 + j * step) + dur)

    # -- COLORADO: the jammed circle and the transmitter

    def add_jam(self, lat, lon):
        x, y = self.xy(lat, lon)
        nd, bsdf = self._land_nodes()
        d = nd.new("ShaderNodeVectorMath", operation="DISTANCE")
        sep, flat = nd.new("ShaderNodeSeparateXYZ"), nd.new("ShaderNodeCombineXYZ")
        nd.l.new(e2f.object_coords(nd), sep.inputs[0])
        nd.l.new(sep.outputs["X"], flat.inputs["X"])
        nd.l.new(sep.outputs["Y"], flat.inputs["Y"])
        nd.l.new(flat.outputs[0], d.inputs[0])
        d.inputs[1].default_value = (x, y, 0)
        d = d.outputs["Value"]
        r, s, ph = _val(nd, "jam_r", JAM_R), _val(nd, "jam", 0.0), _val(nd, "jam_phase", 0.0)
        gap = nd.math("SUBTRACT", r, d)                              # meters inside the rim
        inside = _step(nd, gap, 0.0, 0.0006)
        rim = nd.math("MULTIPLY", inside, nd.math("SUBTRACT", 1.0, _step(nd, gap, 0.0016, 0.0022)))
        u = nd.math("FRACT", nd.math("SUBTRACT", nd.math("DIVIDE", d, 0.024), ph))
        wave = nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", nd.math("ABSOLUTE", nd.math("SUBTRACT", u, 0.5)), 7.0), clamp=True)
        wave = nd.math("MULTIPLY", inside, wave)
        self._over(nd, bsdf, nd.math("MULTIPLY", s, nd.math("MULTIPLY", inside, 0.50)), e2f.rgba(0.60, 0.16, 0.025))
        glow = nd.math("MULTIPLY", s, nd.math("ADD", nd.math("MULTIPLY", rim, 0.95), nd.math("ADD", nd.math("MULTIPLY", wave, 0.16), nd.math("MULTIPLY", inside, 0.05))))
        old = bsdf.inputs["Emission Color"].links[0].from_socket
        add = nd.new("ShaderNodeVectorMath", operation="ADD")
        nd.l.new(old, add.inputs[0])
        nd.l.new(maps._scaled(nd, (1.0, 0.33, 0.04), glow), add.inputs[1])
        nd.l.new(add.outputs[0], bsdf.inputs["Emission Color"])
        for n, k in (("jam_r", r), ("jam", s), ("jam_phase", ph)):
            self.values[n] = [k]

    def jam(self, radius=None, strength=None, frame=None):
        if radius is not None:
            self.set_value("jam_r", radius, frame)
        if strength is not None:
            self.set_value("jam", strength, frame)

    def add_transmitter(self, lat, lon, size=1.0):
        """A small unmarked radio set: a dark ribbed case, two whip aerials, one lamp (transmitter_on)."""
        r = tm.root_at("transmitter", self.local(lat, lon, 0.0002), -16.0, self.col, self.root)
        r.scale = (size,) * 3
        self.tx = r
        r["size"] = size
        case, dark = _plain("tx_case", (0.105, 0.115, 0.120), 0.48, metallic=0.3), tm.mats()["matte_black"]
        tm.P(e2f.box("tx_body", (0.0240, 0.0125, 0.0135), (0, 0, 0.0082), self.col, case, bevel=0.0010), r)
        sp = Soup()
        for x in (-0.0085, 0.0085):
            sp.box((x, 0, 0.0004), (0.0035, 0.0110, 0.0040), 0)
        for k in range(9):
            sp.box((-0.0002 + k * 0.0012, -0.0064, 0.0082), (0.0005, 0.0008, 0.0080), 0)      # the grille
        for x, h in ((-0.0088, 0.044), (0.0088, 0.036)):
            sp.rod((x, 0.0015, 0.0140), (x, 0.0015, 0.0200), 0.0014, 0, 12)
            sp.rod((x, 0.0015, 0.0190), (x * 1.12, 0.0015, h), 0.00055, 1, 8, 0.0004)
            sp.ball((x * 1.12, 0.0015, h), 0.0010, 1)
        sp.rod((-0.0045, -0.0060, 0.0062), (-0.0045, -0.0084, 0.0062), 0.0020, 1, 20)          # the knob
        self._obj("tx_parts", sp, [dark, tm.mats()["steel"]], r)
        sp = Soup()
        sp.ball((-0.0078, -0.0064, 0.0112), 0.0014, 0, 1.0, 16, 10)
        self.tx_lamp = self._obj("tx_lamp", sp, [_cm("mast_lamp", lambda: mat_lamp("mast_lamp", 3.6))], r, angle=180)
        self.transmitter_on(1.0)

    def transmitter_on(self, v, frame=None):
        self._color(self.tx_lamp, (1.0, 0.06, 0.02), v, frame)

    # -- EUROPE: the hoops of satellites

    def add_rings(self, lat, lon, R=0.112, h=0.150):
        """A desk model of a satellite system: a brass stand, a small globe, three tilted hoops of eight satellites."""
        p, m = self.local(lat, lon), tm.mats()
        r = self.rings_root = tm.root_at("sat_rings", p, 0.0, self.col, self.root)
        tm.cyl("rings_foot", 0.015, -0.003, 0.0045, self.col, m["brass"], parent=r, seg=48, r1=0.012)
        tm.rod("rings_post", (0, 0, 0.004), (0, 0, h), 0.0014, self.col, m["brass"], r, 12)
        tm.ball("rings_hub", 0.0062, (0, 0, h), self.col, m["brass"], 28, r)
        paint, lens = _enamel("ring_sat", (0.55, 0.55, 0.53)), _cm("lamp_sat", lambda: mat_lamp("sat_lamp", 5.0))
        self.sat_spin, self.sat_lamps = [], []
        for k in range(3):
            tilt = tm.root_at(f"ring{k}_tilt", (0, 0, h), 0.0, self.col, r)
            tilt.rotation_euler = (rad(56), 0, rad(120 * k + 20))
            n = 96
            loop = [(R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n), 0) for i in range(n + 1)]
            sp = Soup()
            sp.tube(loop, 0.00055, 0, 8)
            for a in (0, math.pi):
                sp.rod((0.004 * math.cos(a), 0.004 * math.sin(a), 0), (R * math.cos(a), R * math.sin(a), 0), 0.00035, 0, 6)
            self._obj(f"ring{k}", sp, [m["brass"]], tilt)
            spin = tm.root_at(f"ring{k}_spin", (0, 0, 0), 15.0 * k, self.col, tilt)
            bod, lam = Soup(), Soup()
            for i in range(8):
                a = 2 * math.pi * i / 8
                c, u, t, z = Vector((R * math.cos(a), R * math.sin(a), 0)), Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)), Vector((0, 0, 1))

                def slab(o, su, st, sz, mt, S):
                    vs = [c + o + u * (i1 * su / 2) + t * (j1 * st / 2) + z * (k1 * sz / 2) for i1 in (-1, 1) for j1 in (-1, 1) for k1 in (-1, 1)]
                    S.add(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mt)
                slab(Vector((0, 0, 0)), 0.0052, 0.0046, 0.0046, 0, bod)
                for s in (-1, 1):
                    slab(z * (s * 0.0075), 0.0005, 0.0040, 0.0085, 1, bod)
                lam.ball(c + u * 0.0038, 0.0021, 0, 1.0, 12, 8)
            self._obj(f"ring{k}_sats", bod, [paint, m["solar"]], spin)
            self.sat_lamps.append(self._obj(f"ring{k}_lamps", lam, [lens], spin, angle=180))
            self.sat_spin.append((spin, 15.0 * k))
        self.rings_on(1.0)

    def rings_on(self, v, frame=None, color=GREEN):
        for o in self.sat_lamps:
            self._color(o, color, v, frame)

    def rings_turn(self, deg, frame=None):
        for o, a in self.sat_spin:
            o.rotation_euler = (0, 0, rad(a + deg))
            if frame is not None:
                o.keyframe_insert("rotation_euler", frame=frame)

    def rings_up(self, t, frame=None):
        self._scale(self.rings_root, t, frame)

    # -- BALTIC: the route

    def add_route(self, a, b, h=0.042):
        pts = self._arc(a, b, h, 120, 0.004)
        r = self.route_root = tm.root_at("route", (0, 0, 0), 0.0, self.col, self.root)
        n, dash = 11, 0.56
        runs = [[pts[min(120, round(120 * (i + dash * j / 6) / (n - 1 + dash)))] for j in range(7)] for i in range(n)]
        self.dashes = tm.P(self._curve("route_dashes", runs, 0.0014, _enamel("route_amber", (0.72, 0.27, 0.025), 0.25)), r)
        self.full = tm.P(self._curve("route_solid", [pts], 0.0018, _enamel("route_white", (0.70, 0.69, 0.64), 0.25)), r)
        self.solid(0.0)
        pr = tm.root_at("route_plane", pts[0], 0.0, self.col, self.root)
        body = tm.P(e2f.link(bpy.data.objects.new("route_plane_body", self._airliner_mesh()), self.col), pr)
        body.location = (0, 0, 0.0056)
        pr["size"] = 1.55
        self.planes.append({"root": pr, "pts": pts, "radio": None, "sat": None})
        self.plane_up(1.0)
        self.fly(0, 0.5)
        mid = pts[60]
        s = self.stop = tm.root_at("route_stop", mid, 0.0, self.col, self.root)
        face = tm.root_at("route_stop_face", (0, 0, 0.0), 0.0, self.col, s)
        face.rotation_euler = (rad(-38), 0, 0)
        sp = Soup()
        sp.rod((0, 0.0016, 0), (0, -0.0016, 0), 0.0150, 0, 48)
        for q in (-1, 1):
            u = Vector((1, 0, q)).normalized()
            v = Vector((-u.z, 0, u.x))
            vs = [u * (i * 0.0098) + v * (j * 0.0017) + Vector((0, -0.0014 - 0.0011 * k - 0.0001 * (q + 1), 0)) for i in (-1, 1) for j in (-1, 1) for k in (0, 1)]
            sp.add(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 1)
        self._obj("route_stop_disc", sp, [_enamel("stop_red", (0.58, 0.020, 0.012), 0.12), _enamel("stop_white", (0.72, 0.71, 0.68), 0.1)], face)

    def solid(self, t, frame=None):
        self._factor(self.full, t, frame)
        self.full.hide_render = t <= 0
        if frame is not None:
            self.full.keyframe_insert("hide_render", frame=frame)

    def route_up(self, t, frame=None):
        o = self.route_root
        o.scale = (1, 1, max(0.001, t))
        o.location = (0, 0, -0.012 * (1 - t))
        if frame is not None:
            o.keyframe_insert("scale", frame=frame)
            o.keyframe_insert("location", frame=frame)

    def stop_up(self, t, frame=None):
        self._scale(self.stop, t, frame)

    def plane_up(self, t, frame=None):
        self._scale(self.planes[0]["root"], t, frame)

    def beacon_up(self, t, frame=None):
        self.mast_up(0, t, frame)
        if t <= 0:
            self.beacon_on(0.0, frame)

    def beacon_on(self, v, frame=None):
        k = self.masts[0]
        self._color(k["lamp"], k["color"], v, frame)
        self._color(k["halo"], k["color"], v, frame)


# ----------------------------------------------------------------------------- the states


def _start(key, dim, towns, focus, loc, back=("jars", "cup", "rolls")):
    t = maps._table(dim, back=back)
    mp = GpsMap(key, t["col"], loc, towns=towns, focus=focus)
    return {"t": t, "map": mp, "at": {}}


def _at(d, places, lift=0.0):
    for n, (la, lo) in places.items():
        d["at"][n] = d["map"].place(la, lo, lift)
    return d


def usa(dim=0.80, towns=0.30, loc=ROOT_LOC):
    """Shot 57."""
    d = _start("GPS_USA", dim, towns, 1.0, loc)
    d["map"].add_stations()
    return _at(d, gd.STATIONS)


def ports(dim=0.72, towns=None, loc=ROOT_LOC):
    """Shot 90."""
    d = _start("GPS_USA", dim, towns, 0.0, loc)
    d["map"].add_ports()
    return _at(d, {n: (la, lo) for n, la, lo in gd.PORTS})


def loran(dim=0.66, towns=None, loc=ROOT_LOC):
    """Shots 167, 168."""
    d = _start("GPS_USA", dim, towns, 0.0, loc)
    for la, lo in gd.MASTS:
        d["map"].mast(la, lo)
    return _at(d, {f"mast{i}": p for i, p in enumerate(gd.MASTS)})


def colorado(dim=0.78, towns=0.45, loc=ROOT_LOC):
    """Shot 80."""
    d = _start("COLORADO", dim, towns, 0.55, loc)
    mp = d["map"]
    for i, (w, pts) in enumerate(gd.RIVERS["COLORADO"]):
        mp.river(i, pts, w)
    mp.add_jam(*gd.DENVER_AIRPORT)
    mp.pin(*gd.DENVER, "DENVER", h=0.064, size=0.0200, name="DENVER", side=-1)
    mp.add_transmitter(*gd.DENVER_AIRPORT, 1.15)
    return _at(d, {"DENVER": gd.DENVER, "transmitter": gd.DENVER_AIRPORT})


def europe(dim=0.70, towns=0.75, loc=ROOT_LOC, rings=True):
    """Shots 59, 66."""
    d = _start("EUROPE", dim, towns, 0.0, loc)
    mp = d["map"]
    for n, p in (("GERMANY", gd.GERMANY), ("ITALY", gd.ITALY)):
        mp.pin(*p, n, h=0.054, size=0.0180, name=n)
        mp.pin_up(n, 0.0)
    if rings:
        mp.add_rings(52.0, 15.5)
    return _at(d, {"GERMANY": gd.GERMANY, "ITALY": gd.ITALY})


def baltic(dim=0.78, towns=0.45, loc=ROOT_LOC):
    """Shots 84, 174."""
    d = _start("BALTIC", dim, towns, 0.85, loc)
    mp = d["map"]
    mp.pin(*gd.HELSINKI, "HELSINKI", h=0.062, size=0.0200, name="HELSINKI", side=-1)
    mp.pin(*gd.TARTU, "TARTU", h=0.062, size=0.0200, name="TARTU", side=1)
    mp.add_route(gd.HELSINKI, gd.TARTU)
    mp.mast(*gd.BEACON, h=0.058, w=0.0018, reach=0.062, rings=3, color=GREEN, name="beacon")
    mp.beacon_up(0.0)
    mp.stop_up(0.0)
    return _at(d, {"HELSINKI": gd.HELSINKI, "TARTU": gd.TARTU, "beacon": gd.BEACON})


def britain(dim=0.74, towns=0.55, loc=ROOT_LOC):
    """Shots 151, 172."""
    d = _start("BRITAIN", dim, towns, 0.85, loc)
    d["map"].mast(*gd.UK_MAST, h=0.135, w=0.0034, reach=0.105, rings=4, name="uk_mast")
    return _at(d, {"mast": gd.UK_MAST})


BUILD = {"USA": usa, "PORTS": ports, "LORAN": loran, "COLORADO": colorado, "EUROPE": europe, "BALTIC": baltic, "BRITAIN": britain}


def build_gpsmaps(state, **kw):
    """Build the table room with one map on it: dict(t = build_table's dict, map = GpsMap, at = {place: world point})."""
    return BUILD[state](**kw)


camera = table.camera
WHOLE = (0.0, -0.145, 0.0)
VIEWS = {
    # state: [(name, target, az, dist, height above target, lens, fstop)]; the target is in table coordinates
    "USA": [("start", WHOLE, 90, 0.84, 0.84, 36, 4.0), ("whole", WHOLE, 90, 0.84, 0.84, 36, 4.0), ("pins", (-0.17, -0.09, 0.02), 82, 0.50, 0.34, 40, 5.6)],
    "PORTS": [("gray", WHOLE, 90, 0.84, 0.84, 36, 4.0), ("whole", WHOLE, 90, 0.84, 0.84, 36, 4.0), ("east", (0.20, -0.10, 0.01), 118, 0.44, 0.27, 40, 5.6)],
    "LORAN": [("whole", WHOLE, 90, 0.84, 0.80, 36, 4.0), ("half", WHOLE, 90, 0.84, 0.80, 36, 4.0), ("low", (0.02, -0.12, 0.03), 78, 0.62, 0.26, 40, 5.6), ("east", (0.21, -0.07, 0.03), 118, 0.36, 0.15, 40, 6.3)],
    "COLORADO": [("whole", WHOLE, 90, 0.80, 0.80, 36, 4.0), ("denver", (0.03, -0.01, 0.02), 106, 0.38, 0.24, 40, 5.6)],
    "EUROPE": [("whole", (0, -0.125, 0.03), 90, 0.92, 0.76, 36, 4.0), ("low", (0.01, -0.05, 0.095), 80, 0.84, 0.34, 38, 5.6), ("centers", (0.0, -0.10, 0.03), 90, 0.60, 0.46, 38, 5.6)],
    "BALTIC": [("dashed", WHOLE, 90, 0.80, 0.80, 36, 4.0), ("route", (0.02, -0.08, 0.03), 112, 0.46, 0.27, 40, 5.6), ("solid", WHOLE, 90, 0.80, 0.80, 36, 4.0), ("tartu", (0.080, -0.125, 0.025), 82, 0.42, 0.25, 40, 6.3)],
    "BRITAIN": [("whole", WHOLE, 90, 0.80, 0.78, 36, 4.0), ("mast", (0.06, -0.09, 0.05), 104, 0.52, 0.24, 40, 5.6), ("top", (0.0, -0.10, 0.0), 90, 0.40, 1.05, 36, 5.6)],
}


def demo(state, mp):
    """The poses of the sheet, keyed on frames 0, 1, 2 ..."""
    if state == "USA":
        for f, t in ((0, 0.0), (1, 1.0), (2, 0.62)):
            mp.arrow(t, f)
            mp.station("MAIN", 1.0 - 0.75 * (t > 0), f)
            mp.station("BACKUP", 1.0 if t == 1 else 0.0, f)
    elif state == "PORTS":
        for f, v in ((0, 0), (1, 1), (2, 1)):
            for i in range(len(mp.ports)):
                mp.port(i, v, f)
    elif state == "LORAN":
        for f, off in ((0, 0), (1, 10), (2, 0), (3, 17)):
            for i in range(len(mp.masts)):
                mp.mast_on(i, 0.0 if i < off else 1.0, f)
    elif state == "COLORADO":
        mp.jam(JAM_R, 1.0)
    elif state == "EUROPE":
        for f, r, p in ((0, 1, 0), (1, 1, 0), (2, 0, 1)):
            mp.rings_up(r, f)
            mp.pin_up("GERMANY", p, f)
            mp.pin_up("ITALY", p, f)
    elif state == "BALTIC":
        for f, on in ((0, 0), (1, 0), (2, 1), (3, 1)):
            mp.solid(on, f)
            mp.stop_up(1 - on, f)
            mp.plane_up(on, f)
            mp.beacon_up(on, f)
            mp.beacon_on(on, f)


if __name__ == "__main__":
    import time
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:]
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "USA"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    demo(STATE, build_gpsmaps(STATE)["map"])
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], f"{time.time() - T0:.1f}s", "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
