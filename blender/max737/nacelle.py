"""737 MAX (video 14, photoreal remake), set HANGAR: two engine fans on wheeled stands, and the wing rig. Shots 25, 26.

The room is New Glenn's lab (engine.build_room) without its rocket-engine gear. In it: the OLD engine (fan 1.55 m, 24
narrow titanium blades, blue-gray housing, flattened bottom) and the NEW one (fan 1.76 m, 18 wide swept composite blades
with titanium leading edges, white housing, saw-tooth edge at the back), side by side, facing -Y; and to their right a rig:
a short section of swept wing on two stands over a raised deck marked GROUND, with a whole engine hung under the wing over
an open bay in the deck, so that the part of it that would be under the ground can be seen.

    import nacelle
    N = nacelle.build_nacelle("FANS", scene, old=False)     # or "RIG"; room, lights and engines, no cameras
    cam = nacelle.camera("c", target, az, dist, height, lens, fstop)       # an e2f.Rig, or
    cam = seq.shot_cam(scene, shot, nacelle.view_pose("FANS", "quarter"), push=0.05)

N  "state" "col" "M" "room" "lights"; "fans" {"old": unit, "new": unit} (FANS, else None); "rig" R (both states)
unit  "root" (empty at the middle of the intake lip; local -X is forward), "fan" (object, turns about local X), "cowl"
R  "root" (empty with the custom properties fit and mark), "engine" (unit), "pylon", "old" (unit or None), "old_pylon"

Everything that changes (v and t are eased between keys; give two keys a few frames apart):
    spin(N, f0, f1, rps=0.15)        all fans turn steadily
    key_ring(N, frame, v)            FANS: a thin white circle the size of the OLD fan draws itself on the NEW one (built at 0)
    key_fit(R, frame, t)             0 = old position, the keel 0.22 m below the ground line; 1 = forward 1.3 m and up 0.68 m,
                                     clear by 0.46 m. One property drives the engine, the pylon and the dimension mark.
    key_mark(R, frame, v)            the dimension mark ahead of the intake, keel to ground: 0 none, 1 drawn (built at 1)
    key_clear(R, frame, v)           its color, 0 red to 1 green (Value node "clear" in the material nc_mark; built at 0)
    key_clip(R, frame, v)            the red outline and tint on whatever is below the ground line (Value node "clip" in the
                                     nc_*_rig materials; built at 1). It follows the engine by itself: nothing is left at t > 0.33
    show_engine(R, frame, which)     "old" or "new" hangs in the rig from this frame on; a hard switch, so only on a cut.
                                     Needs old=True; then "old" is what is shown before the first key.

Where things are (meters; lab floor z = 0; az 90 = camera on -Y): see the constants below.
Build and render: bash blender/max737/podset.sh nacelle.py FANS out/max737/r3d/sets/nacelle/fans 0,1,2,3,4 50 16
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq  # noqa: E402  (sets the import path)
import e2f  # noqa: E402
import engine  # noqa: E402
import engine_lab  # noqa: E402
import engine_parts as ep  # noqa: E402
import words  # noqa: E402

seq.fix_path()
TAU = 2 * math.pi

# size: R outer radius, f fan radius, L length of the housing, D fan plane behind the lip, flat = how much the bottom is flattened
ENG = {"new": dict(R=1.16, f=0.88, L=4.05, D=1.0, flat=0.02, chev=0.055, blades=18),
       "old": dict(R=1.06, f=0.775, L=3.55, D=1.0, flat=0.16, chev=0.0, blades=24)}
FAN_X = {"old": -4.0, "new": -1.05}            # the two stands; intake lips at y = FAN_Y, axis FAN_Z high
FAN_Y, FAN_Z = -0.60, 1.78
SHORT = 0.50                                   # the fans on stands have a shorter intake, so that the blades are seen
G = 0.50                                       # the rig's ground: the top of the deck
LE = 8.1                                       # the wing's leading edge at the engine (y = 0)
LIP0, AX0 = LE - 3.2, G + 0.92                 # t = 0: intake lip x and axis height (big engine, old position)
LIP1, AX1 = LE - 4.5, G + 1.60                 # t = 1
AX_OLD = G + 1.47                              # the old engine's axis (its lip is at LIP0)
WING_Y = (-1.20, 2.35)
ZW = G + 2.80                                  # the wing's chord line
SWEEP = math.tan(math.radians(25))
BAY = (LE - 5.1, LE + 2.65)                    # the open bay in the deck, along X


# ----------------------------------------------------------------------------- mesh helper

class Mesh:
    def __init__(self):
        self.v, self.f, self.m, self.a = [], [], [], []

    def add(self, verts, faces, mat=0, attr=None):
        b = len(self.v)
        self.v += [tuple(p) for p in verts]
        self.a += list(attr) if attr is not None else [0.0] * len(verts)
        self.f += [tuple(b + i for i in q) for q in faces]
        self.m += [mat] * len(faces)

    def loft(self, rings, mat=0, closed=True, attr=None):
        """Skin a list of rings; mat may be a list (one per band)."""
        n = len(rings[0])
        b = len(self.v)
        for r in rings:
            self.v += [tuple(p) for p in r]
            self.a += list(attr) if attr is not None else [0.0] * n
        for i in range(len(rings) - 1):
            for k in range(n if closed else n - 1):
                k2 = (k + 1) % n
                self.f.append((b + i * n + k, b + i * n + k2, b + (i + 1) * n + k2, b + (i + 1) * n + k))
                self.m.append(mat[i] if isinstance(mat, (list, tuple)) else mat)

    def finish(self, name, col, mats, parent=None, angle=35):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        at = me.attributes.new("cf", "FLOAT", "POINT")
        at.data.foreach_set("value", self.a)
        me.update()
        me.set_sharp_from_angle(angle=math.radians(angle))
        o = bpy.data.objects.new(name, me)
        o.parent = parent
        return e2f.link(o, col)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def spline(pts, sub=6):
    """A Catmull-Rom curve (centripetal enough for these profiles) through (t, r) points."""
    P = np.array(pts, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    T = np.gradient(P, d, axis=0)
    out = []
    for i in range(len(P) - 1):
        h = d[i + 1] - d[i]
        for s in np.linspace(0, 1, sub, endpoint=False):
            a, b = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s
            out.append(a * P[i] + b * h * T[i] + (1 - a) * P[i + 1] + (s**3 - s**2) * h * T[i + 1])
    return [tuple(p) for p in out] + [tuple(P[-1])]


# ----------------------------------------------------------------------------- materials

def val_node(nd, name, v):
    n = nd.new("ShaderNodeValue", name=name, label=name)
    n.outputs[0].default_value = v
    return n.outputs[0]


def clip_mark(mat, nd, bsdf):
    """Mix in the red mark on what is below the ground line (world z < G): a line at the crossing, a line round the silhouette,
    a tint between them."""
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    geo = nd.new("ShaderNodeNewGeometry")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(geo.outputs["Position"], sep.inputs[0])
    z = sep.outputs["Z"]
    below = nd.math("LESS_THAN", z, G + 0.006)
    line = nd.math("MULTIPLY", below, nd.math("GREATER_THAN", z, G - 0.020))
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    rim = nd.math("MULTIPLY", below, nd.math("GREATER_THAN", lw.outputs["Facing"], 0.80))
    fac = nd.math("MAXIMUM", nd.math("MULTIPLY", below, 0.58), nd.math("MAXIMUM", line, rim))
    fac = nd.math("MULTIPLY", fac, nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"])      # a flat mark: no red light on the floor
    fac = nd.math("MULTIPLY", fac, val_node(nd, "clip", 1.0))
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*words.RED), "Strength": 0.6})
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(fac, mix.inputs[0])
    nd.l.new(bsdf.outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])


def _lines(nd, v, at, w):
    """1 on thin lines at the values `at` of v."""
    out = None
    for a in at:
        k = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", v, a)), w / 2)
        out = k if out is None else nd.math("MAXIMUM", out, k)
    return out


def mat_cowl(name, color, seams, grime=0.25):
    """Glossy painted housing: joints round it at the distances `seams` behind the lip, a split along the bottom, latches."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": 0.5, "Coat Roughness": 0.05})
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    x, y, z = (sep.outputs[i] for i in range(3))
    ang = nd.math("ARCTAN2", y, nd.math("MULTIPLY", z, -1.0))              # 0 at the bottom, +-pi at the top
    aft = nd.math("MULTIPLY", nd.math("GREATER_THAN", x, seams[0]), nd.math("LESS_THAN", x, seams[-1]))
    seam = nd.math("MAXIMUM", _lines(nd, x, seams, 0.009), nd.math("MULTIPLY", aft, _lines(nd, ang, (0.0,), 0.009)))
    # an access door on each side: a thin outline
    ax, aa = nd.math("ABSOLUTE", nd.math("SUBTRACT", x, (seams[0] + seams[1]) / 2)), nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("ABSOLUTE", ang), 1.15))
    d = nd.math("MAXIMUM", nd.math("SUBTRACT", ax, 0.17), nd.math("SUBTRACT", aa, 0.13))
    seam = nd.math("MAXIMUM", seam, nd.math("LESS_THAN", nd.math("ABSOLUTE", d), 0.0035))
    dirt = nd.noise(1.6, 7.0, 0.6, co)
    low = nd.math("MULTIPLY", dirt, grime)
    base = nd.mix(low, e2f.rgba(*color), e2f.rgba(*(c * 0.55 for c in color)))
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", seam, 0.85), base, e2f.gray(0.02)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.26, nd.math("MULTIPLY", dirt, 0.16)))
    nd.set(bsdf, "Normal", nd.bump(seam, strength=0.5, distance=-0.002))
    return mat, nd, bsdf


def mat_spinner(name, r, color=(0.022, 0.023, 0.026)):
    """A black spinner with one white swirl that widens outward (r = its base radius)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.28, **{"Coat Weight": 0.6, "Coat Roughness": 0.08})
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    y, z = sep.outputs[1], sep.outputs[2]
    rho = nd.math("DIVIDE", nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", y, y), nd.math("MULTIPLY", z, z))), r)
    phi = nd.math("ADD", nd.math("DIVIDE", nd.math("ARCTAN2", z, y), TAU), 0.5)
    mid = nd.math("ADD", 0.16, nd.math("MULTIPLY", phi, 0.60))
    half = nd.math("MULTIPLY", nd.math("SQRT", phi), 0.085)
    on = nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", rho, mid)), half)
    nd.set(bsdf, "Base Color", nd.mix(on, e2f.rgba(*color), e2f.gray(0.62)))
    return mat


def mat_wing(name):
    """Gray wing paint with skin joints at fractions of the chord (point attribute cf: + upper, - lower) and along the span."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": 0.25, "Coat Roughness": 0.12})
    at = nd.new("ShaderNodeAttribute", attribute_name="cf")
    cf = at.outputs["Fac"]
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    seam = _lines(nd, cf, (0.15, 0.62, 0.74, -0.16, -0.62, -0.74), 0.0022)
    ribs = nd.math("MULTIPLY", _lines(nd, sep.outputs[1], (-0.62, 1.55), 0.008), nd.math("LESS_THAN", nd.math("ABSOLUTE", cf), 0.62))
    seam = nd.math("MAXIMUM", seam, ribs)
    dirt = nd.noise(1.3, 7.0, 0.6, co)
    base = nd.mix(nd.math("MULTIPLY", dirt, 0.3), e2f.rgba(0.27, 0.285, 0.30), e2f.rgba(0.16, 0.165, 0.17))
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", seam, 0.8), base, e2f.gray(0.03)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.30, nd.math("MULTIPLY", dirt, 0.16)))
    return mat


def mat_asphalt(name="nc_deck"):
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    fine = nd.noise(90.0, 5.0, 0.7, co)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", nd.noise(0.8, 6.0, 0.6, co), fine), e2f.gray(0.030), e2f.gray(0.17)))
    nd.set(bsdf, "Roughness", 0.82)
    nd.set(bsdf, "Normal", nd.bump(fine, strength=0.35, distance=0.003))
    return mat


def engine_mats(kind, tag="", clip=False):
    """The seven materials of one engine: 0 housing, 1 lip, 2 liner, 3 dark, 4 hot metal, 5 vanes, 6 rub strip."""
    q = ENG[kind]
    seams = {"new": (1.42, 2.55, 3.30), "old": (1.35, 2.20, 2.90)}[kind]
    if tag == "stand":
        seams = tuple(s - (q["D"] - SHORT) for s in seams)
    sfx = f"{kind}_{tag}" if tag else kind
    color = {"new": (0.52, 0.525, 0.53), "old": (0.060, 0.098, 0.145)}[kind]
    trip = [mat_cowl(f"nc_cowl_{sfx}", color, seams, 0.16 if kind == "new" else 0.35)]
    lip = e2f.material(f"nc_lip_{sfx}", Metallic=1.0, Roughness=0.13, **{"Base Color": e2f.rgba(0.76, 0.765, 0.775)})
    lip[1].set(lip[2], "Roughness", lip[1].math("ADD", 0.09, lip[1].math("MULTIPLY", lip[1].noise(3.0, 6.0, 0.6), 0.13)))
    trip.append(lip)
    liner = e2f.material(f"nc_liner_{sfx}", Roughness=0.55)
    ln, co = liner[1], e2f.object_coords(liner[1])
    sp = ln.new("ShaderNodeSeparateXYZ")
    ln.l.new(co, sp.inputs[0])
    splice = _lines(ln, ln.math("ARCTAN2", sp.outputs[1], sp.outputs[2]), (-2.1, 0.0, 2.1), 0.014)     # three splices, a fine even mesh
    base = ln.mix(ln.noise(220.0, 2.0, 0.5, co), e2f.gray(0.17), e2f.gray(0.24))
    ln.set(liner[2], "Base Color", ln.mix(splice, base, e2f.gray(0.09)))
    trip.append(liner)
    trip.append(e2f.material(f"nc_dark_{sfx}", Roughness=0.6, **{"Base Color": e2f.gray(0.02)}))
    hot = e2f.material(f"nc_hot_{sfx}", Metallic=1.0, Roughness=0.34)
    hot[1].set(hot[2], "Base Color", hot[1].ramp(hot[1].noise(1.4, 6.0), [(0.35, (0.26, 0.215, 0.175)), (0.65, (0.42, 0.39, 0.36))]))
    trip.append(hot)
    trip.append(e2f.material(f"nc_vane_{sfx}", Metallic=0.9, Roughness=0.38, **{"Base Color": e2f.gray(0.30)}))
    trip.append(e2f.material(f"nc_rub_{sfx}", Roughness=0.7, **{"Base Color": e2f.rgba(0.055, 0.05, 0.045)}))
    if clip:
        for t in trip:
            clip_mark(*t)
    return [t[0] for t in trip]


def shared_mats():
    """The set's other materials, added to the room's dictionary."""
    M = engine.materials()
    M["nc_ti"] = e2f.mat_metal("nc_ti", (0.50, 0.49, 0.475), rough=0.27, aniso=0.0)
    comp, nd, bsdf = e2f.material("nc_comp", Roughness=0.33, **{"Coat Weight": 0.7, "Coat Roughness": 0.10})
    nd.set(bsdf, "Base Color", nd.mix(nd.noise(9.0, 5.0, 0.6, e2f.object_coords(nd)), e2f.rgba(0.030, 0.032, 0.037), e2f.rgba(0.044, 0.047, 0.054)))
    M["nc_comp"] = comp
    M["nc_ti_edge"] = e2f.mat_metal("nc_ti_edge", (0.66, 0.65, 0.63), rough=0.20, aniso=0.0)
    M["nc_hub"] = e2f.mat_plain("nc_hub", (0.10, 0.10, 0.105), rough=0.4, metallic=0.8)
    for k in ("old", "new"):
        M[f"nc_spin_{k}"] = mat_spinner(f"nc_spin_{k}", 0.285 * ENG[k]["f"])
    M["nc_wing"] = mat_wing("nc_wing")
    M["nc_slat"] = e2f.mat_metal("nc_slat", (0.70, 0.705, 0.715), rough=0.20, aniso=0.0)
    M["nc_rib"] = e2f.mat_metal("nc_rib", (0.36, 0.37, 0.36), rough=0.42, aniso=0.0)
    M["nc_hole"] = e2f.mat_plain("nc_hole", (0.006, 0.006, 0.007), rough=0.9)
    M["nc_deck"] = mat_asphalt()
    M["nc_deckside"] = e2f.mat_plain("nc_deckside", (0.055, 0.058, 0.062), rough=0.6)
    M["nc_bayfloor"] = e2f.mat_plain("nc_bayfloor", (0.028, 0.029, 0.031), rough=0.5)
    M["nc_white"] = e2f.mat_plain("nc_white", (0.58, 0.58, 0.56), rough=0.5)
    M["nc_cord"] = e2f.mat_emission("nc_cord", (1.0, 0.97, 0.90), 0.75)[0]
    M["nc_ring"] = e2f.mat_emission("nc_ring", (1.0, 0.98, 0.93), 1.2)[0]
    M["nc_frame"] = ep.mat_struct("nc_frame", (0.030, 0.075, 0.150), rough=0.42)
    M["nc_pylon"] = e2f.mat_plain("nc_pylon", (0.33, 0.34, 0.35), rough=0.3, **{"Coat Weight": 0.35})
    # the dimension mark: one flat material, red to green by the Value node "clear"
    mk = bpy.data.materials.new("nc_mark")
    mk.use_nodes = True
    nd = e2f.Nodes(mk.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    em = nd.new("ShaderNodeEmission", inputs={"Strength": 0.6})
    nd.set(em, "Color", nd.mix(val_node(nd, "clear", 0.0), e2f.rgba(*words.RED), e2f.rgba(*words.GREEN)))
    nd.l.new(em.outputs[0], next(n for n in nd.n if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    M["nc_mark"] = mk
    return M


# ----------------------------------------------------------------------------- one engine

def ring(t, r, flat=0.0, chev=0.0, n=216, nch=18):
    """One ring of a housing, k = 0 at the top; flat squashes the lower half and bulges its shoulders."""
    out = []
    for k in range(n):
        a = TAU * k / n
        y, z = r * math.sin(a), r * math.cos(a)
        if flat and z < 0:
            y *= 1 + 0.48 * flat * max(0.0, math.sin(math.pi * min(1.0, -math.cos(a)))) ** 2
            z *= 1 - flat
        x = t + (chev * math.asin(0.94 * math.cos(TAU * k * nch / n)) / math.asin(0.94) if chev else 0.0)     # rounded teeth
        out.append((x, y, z))
    return out


def outer_profile(kind, short=False):
    """(distance behind the lip, radius) of the painted housing, without the lip."""
    q = ENG[kind]
    R, L = q["R"], q["L"]
    cut = (q["D"] - SHORT) if short else 0.0
    rh = R * 0.865
    pts = [(0.20, rh + 0.112), (0.42, R * 0.985), (0.85, R), (1.35, R * 1.004), (2.0, R * 0.985), (2.7, R * 0.935), (L * 0.84, R * 0.875), (L - 0.10, R * 0.82), (L, R * 0.80)]
    f = lambda t: t - cut * min(1.0, max(0.0, (t - 0.20) / 1.15))  # noqa: E731
    return [(f(t), r) for t, r in pts]


def build_unit(name, col, M, kind, at, yaw=0.0, short=False, tag="", clip=False):
    """A whole engine: housing, lip, liner, fan, vanes, core and plug. Its root is at the middle of the intake lip; local -X
    is forward."""
    q = ENG[kind]
    R, f = q["R"], q["f"]
    D = SHORT if short else q["D"]
    L = q["L"] - (q["D"] - D)
    rh, thr = R * 0.865, f * 0.958
    root = e2f.empty(name, at, col)
    root.rotation_euler.z = math.radians(yaw)
    em = engine_mats(kind, tag, clip)
    fo = lambda t: q["flat"] * max(0.0, 1 - max(0, t) / (0.78 * L))  # noqa: E731
    fi = lambda t: q["flat"] * max(0.0, 1 - max(0, t) / (0.62 * D))  # noqa: E731
    me = Mesh()
    # the polished lip, from just inside to just outside
    lip = spline([(0.15, thr + 0.022), (0.07, rh - 0.072), (0.022, rh - 0.036), (0.0, rh), (0.018, rh + 0.036), (0.07, rh + 0.074), (0.20, rh + 0.112)], 7)
    k0 = min(range(len(lip)), key=lambda i: lip[i][0])
    me.loft([ring(t, r, fi(t) if i < k0 else fo(t)) for i, (t, r) in enumerate(lip)], 1)
    # intake liner, rub strip round the blades, duct
    lin = spline([(0.15, thr + 0.022), (0.15 + 0.3 * (D - 0.15), thr), (D - 0.17, f * 0.998), (D - 0.13, f * 1.004)], 6)
    me.loft([ring(t, r, fi(t)) for t, r in lin], 2)
    me.loft([ring(t, f * 1.004) for t in (D - 0.13, D + 0.14)], 6)
    re = R * 0.80
    me.loft([ring(t, r) for t, r in spline([(D + 0.14, f * 1.004), (D + 0.6, f * 1.03), (L - 1.2, re * 1.0), (L - 0.35, re - 0.01)], 5)], 2)
    me.loft([ring(L - 0.35, re - 0.01), ring(L - 0.006, re - 0.020, 0, q["chev"]), ring(L, re, 0, q["chev"])], 0)
    # the painted housing; its last stretch takes up the saw-tooth edge
    pro = spline(outer_profile(kind, short), 7)
    me.loft([ring(t, r, fo(t), q["chev"] * max(0.0, 1 - (L - t) / 0.28) ** 1.0 if t > L - 0.28 else 0.0) for t, r in pro], 0)
    # inside: the core behind the fan, the vanes, the core's nozzle and plug
    k = f / 0.88
    core = spline([(D + 0.38, 0.475 * k), (D + 0.50, 0.53 * k), (L - 1.3, 0.62 * k), (L - 0.4, 0.655 * k), (L + 0.15, 0.60 * k), (L + 0.62, 0.49 * k)], 6)
    me.loft([ring(t, r) for t, r in core] + [ring(L + 0.61, 0.470 * k), ring(L + 0.1, 0.46 * k)], 4)
    me.loft([ring(D + 0.38, 0.475 * k), ring(D + 0.40, 0.25 * k), ring(D + 0.40, 0.01)], 3)
    me.loft([ring(t, r) for t, r in spline([(L + 0.1, 0.36 * k), (L + 0.5, 0.35 * k), (L + 0.9, 0.26 * k), (L + 1.25, 0.11 * k), (L + 1.36, 0.01)], 6)], 4)
    me.loft([ring(L + 0.1, 0.47 * k), ring(L + 0.1, 0.35 * k)], 3)
    nv = 44
    for j in range(nv):
        a = TAU * j / nv
        rows = []
        for r in (0.53 * k, f * 1.02):
            rows.append([(D + 0.52 + 0.20 * u, r * math.cos(a + 0.10 * (1 - u) ** 2 / (r / f)), r * math.sin(a + 0.10 * (1 - u) ** 2 / (r / f))) for u in (0, 0.33, 0.67, 1)])
        me.loft(rows, 5, closed=False)
    cowl = me.finish(name + "_cowl", col, em, root, angle=34)
    # a strake on one shoulder and a drain mast under the housing
    tm = 1.05 if short else 1.45
    P = ep.Parts()
    ra = R * 1.0
    for sy in (-1,):
        c, s = math.cos(math.radians(50)), math.sin(math.radians(50)) * sy
        m = Mesh()
        pts = []
        for w in (-0.006, 0.006):
            pts += [(x, s * (ra + h - 0.02) + w * c, c * (ra + h - 0.02) - w * s) for x, h in ((tm, 0.0), (tm + 0.38, 0.15), (tm + 0.60, 0.15), (tm + 0.64, 0.0))]
        m.add(pts, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], 0)
        m.finish(name + "_strake", col, [em[0]], root)
    return {"root": root, "cowl": cowl, "fan": build_fan(name + "_fan", col, M, kind, (D, 0, 0), root), "kind": kind, "D": D, "L": L}


def build_fan(name, col, M, kind, at, parent):
    """The fan and its spinner, turning about local X. Seen from the front it turns counterclockwise (negative about X)."""
    q = ENG[kind]
    f, nb = q["f"], q["blades"]
    new = kind == "new"
    m = Mesh()
    ns, nu = 16, 9
    us = np.array([0, 0.02, 0.07, 0.16, 0.32, 0.5, 0.7, 0.87, 1.0])
    loop = [(u, 1) for u in us] + [(u, -1) for u in us[-2:0:-1]]
    rb = np.linspace(0.262 * f, 0.991 * f, ns)
    pitch_tip = TAU * f / nb
    sect = []
    for r in rb:
        s = (r / f - 0.262) / 0.729
        if new:
            c = np.interp(s, [0, 0.35, 0.75, 1.0], [0.235, 0.300, 0.375, 0.335])
            sweep = -0.055 * math.sin(math.pi * min(1, s * 1.05)) + 0.115 * s**3.2
            lean = -0.055 * math.sin(math.pi * s) + 0.060 * s**3
        else:
            c = np.interp(s, [0, 0.5, 1.0], [0.165, 0.195, pitch_tip * 1.18])
            sweep, lean = 0.020 * s**2, 0.0
        g = math.radians(18 + 43 * s**0.85)
        th, cam = (0.075 - 0.048 * s), (0.105 - 0.080 * s)
        pts = []
        for u, side in loop:
            p = (u - 0.5) * c
            h = 4 * cam * c * u * (1 - u) + side * 5 * th * c * (0.2969 * math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u**3 - 0.1006 * u**4)
            x = p * math.cos(g) - h * math.sin(g) + sweep
            t = -p * math.sin(g) - h * math.cos(g) + lean
            pts.append((x, t, r))
        sect.append(pts)
    nl = len(loop)
    for b in range(nb):
        a0 = TAU * b / nb
        rings = [[(x, r * math.cos(a0 - t / r), r * math.sin(a0 - t / r)) for x, t, r in pts] for pts in sect]
        base = len(m.v)
        for rr in rings:
            m.v += rr
            m.a += [0.0] * nl
        for i in range(ns - 1):
            for k in range(nl):
                k2 = (k + 1) % nl
                m.f.append((base + i * nl + k, base + i * nl + k2, base + (i + 1) * nl + k2, base + (i + 1) * nl + k))
                edge = k in (0, 1, nl - 1, nl - 2)
                m.m.append(1 if new and edge else 0)
        m.f.append(tuple(base + (ns - 1) * nl + k for k in range(nl)))
        m.m.append(1 if new else 0)
    n = 96
    ci = lambda x, r: [(x, r * math.cos(TAU * k / n), r * math.sin(TAU * k / n)) for k in range(n)]  # noqa: E731
    rs, tip = 0.285 * f, (0.50 if new else 0.43)
    x0 = -0.11
    prof = spline([(x0, rs), (x0 - 0.10, rs * 0.93), (x0 - 0.25, rs * 0.66), (x0 - tip + 0.05, rs * 0.17), (x0 - tip, 0.002)], 8)
    m.loft([ci(x, r) for x, r in prof], 2)
    m.loft([ci(x0, rs), ci(x0 + 0.004, rs * 0.985), ci(x0 + 0.012, rs * 0.985), ci(x0 + 0.016, rs), ci(0.16, rs * 1.03), ci(0.40, rs * 1.3)], 3)
    o = m.finish(name, col, [M["nc_comp"] if new else M["nc_ti"], M["nc_ti_edge"], M[f"nc_spin_{kind}"], M["nc_hub"]], parent, angle=40)
    o.location = at
    return o


# ----------------------------------------------------------------------------- the wheeled stands

def build_stand(name, col, M, unit, x0):
    """A wheeled engine stand: a low frame on four casters, two padded saddles that follow the housing."""
    q = ENG[unit["kind"]]
    P = ep.Parts()
    L = unit["L"]
    y0 = FAN_Y
    w = q["R"] * 0.72
    zf = 0.30
    ys = (y0 + 0.62, y0 + L - 1.05)
    for s in (-1, 1):
        P.box("nc_frame", (0.10, L - 0.55, 0.12), (x0 + s * w, y0 + L / 2 - 0.02, zf))
    for y in (y0 + 0.32, *ys, y0 + L - 0.35):
        P.box("nc_frame", (2 * w, 0.10, 0.10), (x0, y, zf))
    pro = outer_profile(unit["kind"], True)
    for y in ys:
        t = y - y0
        r = float(np.interp(t, [p[0] for p in pro], [p[1] for p in pro]))
        fl = q["flat"] * max(0.0, 1 - t / (0.78 * L))
        m = Mesh()
        rin = [(x, z) for _, x, z in ring(0, r + 0.004, fl)]
        rmid = [(x, z) for _, x, z in ring(0, r + 0.030, fl)]
        rout = [(x, z) for _, x, z in ring(0, r + 0.095, fl)]
        n = len(rin)
        idx = [k for k in range(n) if abs(k / n - 0.5) * 360 <= 58]
        for a, b, mi, hw in ((rin, rmid, 1, 0.085), (rmid, rout, 0, 0.065)):
            rows = []
            for k in idx:
                (xa, za), (xb, zb) = a[k], b[k]
                rows.append([(x0 + xa, y - hw, FAN_Z + za), (x0 + xa, y + hw, FAN_Z + za), (x0 + xb, y + hw, FAN_Z + zb), (x0 + xb, y - hw, FAN_Z + zb)])
            m.loft(rows, mi)
            m.add(rows[0], [(0, 1, 2, 3)], mi)
            m.add(rows[-1], [(0, 1, 2, 3)], mi)
        m.finish(f"{name}_saddle_{int(t * 100)}", col, [M["nc_frame"], M["rubber"]], None, angle=40)
        for s in (-1, 1):                                          # posts from the frame to the saddle's ends
            k = idx[6] if s > 0 else idx[-7]
            px, pz = rout[k]
            top = (x0 + px, y, FAN_Z + pz)
            P.beam("nc_frame", (x0 + s * w, y, zf), top, 0.075)
            k2 = min(range(n), key=lambda i: abs(rout[i][0] - s * w * 0.45) + (9 if rout[i][1] > 0 else 0))
            P.beam("nc_frame", (x0 + s * w, y, zf + 0.02), (x0 + rout[k2][0], y, FAN_Z + rout[k2][1]), 0.06)
            P.cyl("bolt", (top[0], y - 0.085, top[2] - 0.05), (top[0], y + 0.085, top[2] - 0.05), 0.018, 8)
    for s in (-1, 1):
        for y in (y0 + 0.36, y0 + L - 0.40):
            x = x0 + s * (w + 0.13)
            P.box("nc_frame", (0.20, 0.16, 0.02), (x, y, zf + 0.01))
            P.cyl("steel", (x, y, zf), (x, y, zf - 0.06), 0.045, 16)
            for d in (-0.045, 0.045):
                P.beam("steel", (x + d, y, zf - 0.05), (x + d, y + 0.03, 0.105), 0.012, 0.07)
            P.cyl("rubber", (x - 0.034, y + 0.03, 0.105), (x + 0.034, y + 0.03, 0.105), 0.105, 32)
            P.cyl("alu", (x - 0.037, y + 0.03, 0.105), (x + 0.037, y + 0.03, 0.105), 0.062, 24)
    # the tow bar, folded down at the front
    P.beam("nc_frame", (x0 - 0.22, y0 + 0.30, zf - 0.02), (x0, y0 - 0.42, 0.10), 0.05)
    P.beam("nc_frame", (x0 + 0.22, y0 + 0.30, zf - 0.02), (x0, y0 - 0.42, 0.10), 0.05)
    P.torus("steel", (x0, y0 - 0.48, 0.10), (0, 0, 1), 0.05, 0.014, 24, 8)
    return P.finish(name, col, M, bevel={"nc_frame": 0.006})


# ----------------------------------------------------------------------------- the wing and its pylon

def chord(y):
    return 4.2 + 0.28 * y


def foil(u, side):
    """Height (in chords) of the section's upper (+1) or lower (-1) side at chord fraction u."""
    yt = 5 * 0.122 * (0.2969 * math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u**3 - 0.1030 * u**4)
    cam = 0.016 * (1 - ((u - 0.55) / 0.55) ** 2) if u < 0.55 else 0.016 * (1 - ((u - 0.55) / 0.45) ** 2)
    return cam + side * yt - 0.018 * (u - 0.3)


def wing_z(x, y=0.0, side=-1):
    c = chord(y)
    u = (x - (LE - SWEEP * y)) / c
    return ZW + c * foil(min(1.0, max(0.0, u)), side)


def build_wing(col, M):
    us = [0.5 * (1 - math.cos(math.pi * k / 46)) for k in range(47)]
    loop = [(u, 1) for u in us[::-1]] + [(u, -1) for u in us[1:]]
    att = [u * s for u, s in loop]
    m = Mesh()

    def sect(y, inset=0.0):
        c, x0 = chord(y), LE - SWEEP * y
        out = []
        for u, s in loop:
            uu = min(1 - inset * 0.9, max(inset * 0.35, u)) if inset else u
            z = foil(uu, s)
            if inset:
                mid = foil(uu, 0)
                z = mid + (z - mid) * max(0.0, 1 - inset * 0.10 / max(0.008, abs(z - mid)))
            out.append((x0 + uu * c, y, ZW + c * z))
        return out

    ya, yb = WING_Y
    n = len(loop)
    ysp = [ya, -0.4, 0.5, 1.4, yb]
    m.loft([sect(y) for y in ysp], 0, closed=True, attr=att)
    for i in range(len(m.f)):                                     # the bare-metal leading edge
        if all(abs(m.a[v]) < 0.062 for v in m.f[i]):
            m.m[i] = 1
    for y, d in ((ya, 1), (yb, -1)):                               # the cut ends: a skin edge, then a rib set back into the wing
        m.loft([sect(y), sect(y, 0.05), [(x, y + 0.07 * d, z) for x, _, z in sect(y, 0.05)]], [2, 2], closed=True)
        s2 = [(x, y + 0.07 * d, z) for x, _, z in sect(y, 0.05)]
        m.add(s2, [(k, k + 1, n - 2 - k, n - 1 - k) for k in range(n // 2 - 1)] + [(n // 2 - 1, n // 2, n // 2 + 1)], 2)
    o = m.finish("wing", col, [M["nc_wing"], M["nc_slat"], M["nc_rib"]], None, angle=38)
    P = ep.Parts()
    y = ya + 0.07
    c, x0 = chord(y), LE - SWEEP * y
    for u, r in ((0.115, 0.085), (0.20, 0.135), (0.305, 0.155), (0.41, 0.150), (0.505, 0.125), (0.585, 0.095)):
        z = ZW + c * foil(u, 0)
        p = (x0 + u * c, y - 0.002, z)
        P.lathe("nc_hole", [(0.0, 0.0), (0.0, r)], p, (0, -1, 0), 40, closed=False)
        P.torus("nc_rib", (p[0], y - 0.006, z), (0, 1, 0), r + 0.006, 0.010, 48, 8)
    for u in (0.155, 0.64):                                       # the spars, and stringer ends along the skins
        za, zb = (ZW + c * foil(u, s) for s in (-1, 1))
        P.box("alu", (0.030, 0.05, zb - za - 0.03), (x0 + u * c, y - 0.02, (za + zb) / 2))
    for k in range(9):
        u = 0.19 + 0.05 * k
        for s in (-1, 1):
            P.box("alu", (0.008, 0.045, 0.045), (x0 + u * c, y - 0.018, ZW + c * foil(u, s) - s * 0.038))
    P.finish("wing_rib", col, M)
    return o


def pylon_rings(kind, lip, ax):
    """The pylon's sections for an engine whose lip is at x = lip and whose axis is at z = ax (same count for every case)."""
    q = ENG[kind]
    pro = outer_profile(kind)
    L, k = q["L"], q["f"] / 0.88
    top = lambda t: ax + float(np.interp(t, [p[0] for p in pro], [p[1] for p in pro]))  # noqa: E731
    low = lambda t: ax + k * float(np.interp(t, [L - 1.3, L - 0.4, L + 0.15, L + 0.62], [0.62, 0.655, 0.60, 0.49]))  # noqa: E731
    xa, xb, xe = lip + 1.0, LE + 2.55, LE + 0.22
    out = []
    lend = lip + L + 0.45
    for s in np.linspace(0, 1, 90):
        x = xa + (xb - xa) * s
        t = x - lip
        if x < xe:
            w1 = ((x - xa) / (xe - xa)) ** 1.5
            up = (top(min(t, L)) - 0.02) * (1 - w1) + (wing_z(xe) + 0.09) * w1
        else:
            up = wing_z(x) + 0.09
        if t < L:
            lo = top(t) - 0.14 + (low(L) - 0.06 - (top(L) - 0.14)) * smooth((t - L + 0.35) / 0.35)
        elif x < lend:
            lo = low(t) - 0.06
        else:
            e = (x - lend) / (xb - lend)
            lo = low(L + 0.45) - 0.06 + (wing_z(xb) + 0.03 - low(L + 0.45) + 0.06) * smooth(e) ** 0.9
        up = max(up, lo + 0.02)
        w = 0.20 * min(1, (x - xa) / 1.3 + 0.03) ** 0.55 * min(1, (xb + 0.04 - x) / 1.5) ** 0.75
        out.append([(x, w * a, lo + (up - lo) * b) for a, b in ((-1, 0), (-1, 0.35), (-1, 0.70), (-0.95, 0.84), (-0.75, 0.94), (-0.4, 0.985), (0, 1), (0.4, 0.985), (0.75, 0.94), (0.95, 0.84), (1, 0.70), (1, 0.35), (1, 0))])
    return out


def build_pylon(name, col, M, kind, lip, ax, to=None):
    m = Mesh()
    m.loft(pylon_rings(kind, lip, ax), 0)
    o = m.finish(name, col, [M["nc_pylon"]], None, angle=45)
    if to:
        o.shape_key_add(name="Basis")
        sk = o.shape_key_add(name="fit")
        co = [c for r in pylon_rings(kind, *to) for p in r for c in p]
        sk.data.foreach_set("co", co)
    return o


def build_deck(col, M, text="GROUND"):
    """The raised ground: two blocks and a strip behind, with an open bay under the engine, and a cord across it at ground level."""
    a, b = BAY
    x0, x1 = a - 1.45, b + 2.35
    y0, y1, y2 = -1.75, 1.75, 2.95
    P = ep.Parts()
    for xa, xb, ya, yb in ((x0, a, y0, y2), (b, x1, y0, y2), (a, b, y1, y2)):
        P.box("nc_deckside", (xb - xa, yb - ya, G - 0.03), ((xa + xb) / 2, (ya + yb) / 2, (G - 0.03) / 2))
        P.box("nc_deck", (xb - xa, yb - ya, 0.03), ((xa + xb) / 2, (ya + yb) / 2, G - 0.015))
    P.box("nc_bayfloor", (b - a, y1 - y0 - 0.02, 0.012), ((a + b) / 2, (y0 + y1) / 2, 0.006))
    e, w = 0.0015, 0.07                                                   # the white line round the bay and along the front
    for size, loc in (((a - x0, w, 0.003), ((a + x0) / 2, y0 + 0.055, G + e)), ((x1 - b, w, 0.003), ((b + x1) / 2, y0 + 0.055, G + e)),
                      ((w, y1 - y0 - 0.1, 0.003), (a - 0.055, (y0 + y1) / 2 + 0.07, G + e)), ((w, y1 - y0 - 0.1, 0.003), (b + 0.055, (y0 + y1) / 2 + 0.07, G + e)),
                      ((b - a + 0.18, w, 0.003), ((a + b) / 2, y1 + 0.055, G + e))):
        P.box("nc_white", size, loc)
    P.box("nc_white", (b - a, 0.004, 0.035), ((a + b) / 2, y1 - 0.002, G - 0.020))       # the same line on the edge of the strip behind
    P.cyl("nc_cord", (a - 0.02, 0, G), (b + 0.02, 0, G), 0.008, 10)
    for x in (a - 0.05, b + 0.05):
        P.cyl("steel", (x, 0, G - 0.01), (x, 0, G + 0.05), 0.022, 16)
    P.finish("deck", col, M, bevel={"nc_deckside": 0.004})
    if text:
        e2f.text("deck_text", text, 0.21, (b - 0.85, y1 - 0.006, 0.15), 0, col, M["nc_white"], extrude=0.001)
    return (x0, x1)


def build_wing_stands(col, M):
    P = ep.Parts()
    for y, xs in ((-0.86, (LE + 2.95, LE + 3.95)), (2.05, (LE + 0.75, LE + 2.35))):
        tops = []
        for x in xs:
            z = wing_z(x, y)
            tops.append(z)
            P.box("nc_frame", (0.34, 0.34, 0.025), (x, y, G + 0.0125))
            P.bolts("bolt", (x, y, G + 0.025), (0, 0, 1), 0.18, 4, 0.016, 0.022)
            P.box("nc_frame", (0.15, 0.15, z - 0.17 - G), (x, y, (z - 0.17 + G) / 2))
            P.cyl("steel", (x, y, z - 0.18), (x, y, z - 0.06), 0.035, 20)
            P.box("nc_frame", (0.30, 0.26, 0.025), (x, y, z - 0.065))
            P.box("rubber", (0.28, 0.24, 0.075), (x, y, z - 0.022))
        za = min(tops) - 0.38
        P.beam("nc_frame", (xs[0], y, za), (xs[1], y, za), 0.10)
        P.beam("nc_frame", (xs[0], y, G + 0.55), (xs[1], y, G + 0.55), 0.08)
        P.beam("nc_frame", (xs[0], y, G + 0.58), (xs[1], y, za - 0.03), 0.055)
    return P.finish("wing_stands", col, M, bevel={"nc_frame": 0.006})


# ----------------------------------------------------------------------------- drivers and the dimension mark

def _drive(target, path, index, expr, root):
    """Drive a property from the rig root's fit (v) and mark (m)."""
    fc = target.driver_add(path, index) if index is not None else target.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    for nm, prop in (("v", "fit"), ("m", "mark")):
        if nm not in expr:
            continue
        var = d.variables.new()
        var.name = nm
        var.type = "SINGLE_PROP"
        var.targets[0].id = root
        var.targets[0].data_path = f'["{prop}"]'
    d.expression = expr


def _lerp(a, b):
    return f"({a:.5f}+({b - a:.5f})*v)"


def build_dim(col, M, root):
    """The dimension mark: a line forward from the lowest point of the housing, an arrow from it to the ground line."""
    keel = ENG["new"]["R"] * 1.004 * (1 - ENG["new"]["flat"] * (1 - 1.35 / (0.78 * 4.05)))
    h = _lerp(AX0 - keel - G, AX1 - keel - G)                       # keel above ground, as an expression of v
    lip = _lerp(LIP0, LIP1)
    mat = M["nc_mark"]
    objs = {}

    def part(name, build):
        P = ep.Parts()
        build(P)
        o = P.finish(name, col, M)["nc_mark"]
        o.visible_shadow = False
        o.visible_diffuse = o.visible_glossy = False
        objs[name] = o
        return o

    assert mat
    DX = -0.34
    w = part("dim_line", lambda P: P.box("nc_mark", (1.0, 0.018, 0.020), (-0.5, 0, 0)))   # from the keel point forward
    _drive(w, "location", 0, f"{lip}+1.35", root)
    _drive(w, "location", 2, f"{G}+{h}-0.010", root)
    _drive(w, "scale", 0, f"max(0.001,m)*{1.35 - DX + 0.16:.4f}", root)
    s = part("dim_shaft", lambda P: P.box("nc_mark", (0.024, 0.024, 1.0), (0, 0, 0.5)))
    _drive(s, "location", 0, f"{lip}+{DX}", root)
    s.location.z = G
    _drive(s, "scale", 2, f"m*{h}", root)
    for nm, flip in (("dim_head_top", 1), ("dim_head_low", -1)):
        o = part(nm, lambda P: P.lathe("nc_mark", [(0.0, 0.0), (-0.12 * flip, 0.052), (-0.12 * flip, 0.0)], (0, 0, 0), (0, 0, 1), 20))
        _drive(o, "location", 0, f"{lip}+{DX}", root)
        if flip > 0:
            _drive(o, "location", 2, f"{G}+m*{h}", root)
        else:
            o.location.z = G
        _drive(o, "scale", 2, f"m*max(-1,min(1,{h}/0.33))", root)      # the heads turn over as the keel passes the ground line
        for i in (0, 1):
            _drive(o, "scale", i, f"max(0.001,m*min(1,abs({h})/0.1))", root)
    return objs


def build_rig(col, M, old=False, text="GROUND"):
    root = e2f.empty("rig", (0, 0, 0), col)
    root["fit"] = 0.0
    root["mark"] = 1.0
    R = {"root": root, "M": M}
    R["wing"] = build_wing(col, M)
    R["stands"] = build_wing_stands(col, M)
    R["deck_x"] = build_deck(col, M, text)
    u = R["engine"] = build_unit("rig_new", col, M, "new", (LIP0, 0, AX0), tag="rig", clip=True)
    _drive(u["root"], "location", 0, _lerp(LIP0, LIP1), root)
    _drive(u["root"], "location", 2, _lerp(AX0, AX1), root)
    p = R["pylon"] = build_pylon("rig_pylon", col, M, "new", LIP0, AX0, (LIP1, AX1))
    _drive(p.data.shape_keys.key_blocks["fit"], "value", None, "v", root)
    R["dim"] = build_dim(col, M, root)
    R["old"] = R["old_pylon"] = None
    if old:
        R["old"] = build_unit("rig_old", col, M, "old", (LIP0, 0, AX_OLD), tag="rig")
        R["old_pylon"] = build_pylon("rig_old_pylon", col, M, "old", LIP0, AX_OLD)
        show_engine(R, None, "old")
    return R


# ----------------------------------------------------------------------------- what a chapter calls

def units(N):
    out = list((N["fans"] or {}).values())
    R = N["rig"]
    return out + [u for u in (R["engine"], R["old"]) if u]


def spin(N, f0, f1, rps=0.15):
    """All fans turn steadily from frame f0 to f1 (30 fps)."""
    for u in units(N):
        o = u["fan"]
        a = o.rotation_euler.x
        seq.keys(o, "rotation_euler", [(f0, a), (f1, a - TAU * rps * (f1 - f0) / 30)], linear=True, index=0)


def key_fit(R, frame, t):
    R["root"]["fit"] = float(t)
    R["root"].keyframe_insert('["fit"]', frame=frame)


def key_mark(R, frame, v):
    R["root"]["mark"] = float(v)
    R["root"].keyframe_insert('["mark"]', frame=frame)


def key_clear(R, frame, v):
    seq.val_keys(R["M"]["nc_mark"], "clear", [(frame, v)])


def key_clip(R, frame, v):
    for m in R["engine"]["cowl"].data.materials:
        seq.val_keys(m, "clip", [(frame, v)])


def key_ring(N, frame, v):
    cu = N["ring"].data
    e2f.key(cu, "bevel_factor_end", frame, float(v))


def show_engine(R, frame, which):
    """Hang the "old" or the "new" engine in the rig from `frame` on (None = without a key)."""
    for w, objs in (("old", [R["old"]["root"], *R["old"]["root"].children_recursive, R["old_pylon"]]),
                    ("new", [R["engine"]["root"], *R["engine"]["root"].children_recursive, R["pylon"], *R["dim"].values()])):
        for o in objs:
            o.hide_render = o.hide_viewport = w != which
            if frame is not None:
                o.keyframe_insert("hide_render", frame=frame)
                o.keyframe_insert("hide_viewport", frame=frame)


# ----------------------------------------------------------------------------- room, lights, the whole set

def build_room(col, M):
    """New Glenn's lab without its rocket-engine gear."""
    keep = (ep.build_chain, engine._ladder, engine_lab.daq_cart)
    ep.build_chain = engine._ladder = engine_lab.daq_cart = lambda *a, **k: None
    try:
        return engine.build_room(col, M, pit=False, old_engines=False)
    finally:
        ep.build_chain, engine._ladder, engine_lab.daq_cart = keep


def light_set(col, state):
    A = {}

    def area(name, loc, aim, size, power, color, spread=None):
        o = e2f.area_light(name, loc, aim, size, power, color, col, spread)
        o.visible_camera = False
        A[name] = o

    cool, warm, soft = (0.78, 0.88, 1.0), (1.0, 0.93, 0.84), (0.95, 0.97, 1.0)
    area("wall_wash", (2.0, 6.0, 8.2), (2.0, 8.0, 3.0), (22.0, 0.8), 330, cool)
    area("wall_wash_left", (-15.0, 6.0, 8.2), (-15.0, 8.0, 3.0), (10.0, 0.8), 160, cool)
    if state == "FANS":
        c = Vector(((FAN_X["old"] + FAN_X["new"]) / 2, FAN_Y, FAN_Z))
        area("fans_key", c + Vector((3.4, -5.6, 3.2)), c, (3.2, 2.2), 520, warm)
        area("fans_fill", c + Vector((-4.0, -6.0, 0.9)), c, (2.0, 3.0), 130, soft)
        area("fans_rim", c + Vector((-0.5, 5.6, 3.6)), c + Vector((0, 1.5, 0.5)), (6.0, 1.0), 700, cool)
        area("fans_top", c + Vector((0, 1.2, 4.4)), c + Vector((0, 1.2, 0)), (5.5, 0.8), 210, soft)
    c = Vector((LE - 1.5, 0.0, G + 1.5))
    area("rig_key", c + Vector((-2.6, -6.4, 3.6)), c, (3.6, 2.4), 720, warm)
    area("rig_low", c + Vector((1.5, -6.6, -1.2)), c + Vector((0, 0, -0.3)), (4.0, 0.8), 90, soft)
    area("rig_intake", c + Vector((-7.6, -2.6, 0.6)), c + Vector((-3.0, 0, 0.1)), (1.6, 1.6), 110, soft)
    area("rig_rim", c + Vector((-0.5, 5.8, 3.4)), c + Vector((0, 0, 0.6)), (7.0, 1.0), 800, cool)
    area("rig_top", c + Vector((0.5, -0.6, 5.0)), c, (6.5, 0.8), 260, soft)
    return A


def build_nacelle(state, scene=None, old=False, text="GROUND"):
    """Build a state into the current scene; see the module docstring for what comes back."""
    if state not in VIEWS:
        raise SystemExit(f"unknown state {state}: {tuple(VIEWS)}")
    col = e2f.collection("nacelle_set")
    M = shared_mats()
    N = {"state": state, "col": col, "M": M, "room": build_room(col, M), "lights": light_set(col, state), "fans": None, "ring": None}
    if state == "FANS":
        N["fans"] = {}
        for k in ("old", "new"):
            u = N["fans"][k] = build_unit(f"fan_{k}", col, M, k, (FAN_X[k], FAN_Y, FAN_Z), yaw=90, short=True, tag="stand")
            build_stand(f"stand_{k}", col, M, u, FAN_X[k])
        cu = bpy.data.curves.new("size_ring", "CURVE")
        cu.dimensions = "3D"
        sp = cu.splines.new("POLY")
        pts = ep.circle((FAN_X["new"], FAN_Y + SHORT - 0.27, FAN_Z), ENG["old"]["f"], (0, 1, 0), 160, a0=math.pi / 2)
        sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts):
            p.co = (*q, 1)
        cu.bevel_depth = 0.009
        cu.bevel_resolution = 2
        cu.bevel_factor_end = 0.0
        cu.materials.append(M["nc_ring"])
        o = N["ring"] = e2f.link(bpy.data.objects.new("size_ring", cu), col)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    N["rig"] = build_rig(col, M, old, text)
    return N


camera = engine.camera      # camera(name, target, az, dist, height, lens=35, fstop=None) -> e2f.Rig, posed at frame 0

_F = ((FAN_X["old"] + FAN_X["new"]) / 2, FAN_Y + 0.4, FAN_Z - 0.28)
_R = (LE - 1.0, 0.0, G + 1.36)
VIEWS = {
    # state: [(camera name, target, az, dist, height, lens, f-stop)]
    "FANS": [
        ("quarter", (_F[0] + 0.1, _F[1], _F[2]), 68, 8.5, 0.35, 40, 5.6),
        ("straight", (_F[0], _F[1], _F[2]), 90, 9.0, 0.25, 42, 5.6),
        ("new_fan", (FAN_X["new"] - 0.1, FAN_Y + 0.2, FAN_Z - 0.10), 70, 3.6, 0.15, 42, 4.0),
        ("rig_side", _R, 90, 10.8, -0.55, 38, 8.0),
        ("rig_low", (_R[0] - 0.8, 0, _R[2] + 0.05), 137, 8.3, -0.70, 36, 8.0),
    ],
    "RIG": [
        ("side", _R, 90, 10.8, -0.55, 38, 8.0),
        ("low", (_R[0] - 0.8, 0, _R[2] + 0.05), 137, 8.3, -0.70, 36, 8.0),
        ("side_t1", _R, 90, 10.8, -0.55, 38, 8.0),
        ("low_t1", (_R[0] - 0.8, 0, _R[2] + 0.05), 137, 8.3, -0.70, 36, 8.0),
        ("old", _R, 90, 10.8, -0.55, 38, 8.0),
        ("half", _R, 90, 10.8, -0.55, 38, 8.0),
        ("aft", (LE - 0.6, 0, G + 1.45), 52, 6.6, -0.3, 40, 8.0),
    ],
}


def view_pose(state, name=None):
    """A view of the table as a seq.pose() dict."""
    v = next(x for x in VIEWS[state] if name in (None, x[0]))
    return seq.pose(v[1], v[2], v[3], v[4], lens=v[5], fstop=v[6])


def settings(scene):
    e2f.cycles(scene, samples=48, threshold=0.03)
    e2f.world(scene, (0.006, 0.008, 0.012))


def dress_stills(state, N):
    """What changes between a state's stills."""
    R = N["rig"]
    if state == "FANS":
        key_ring(N, 0, 0)
        key_ring(N, 1, 1)
        key_ring(N, 2, 0)
        spin(N, 0, 30, 0.15)
        return
    for f, t in enumerate((0, 0, 1, 1, 0, 0.5, 1)):
        key_fit(R, f, t)
        key_clear(R, f, 1.0 if t == 1 else 0.0)
        show_engine(R, f, "old" if f == 4 else "new")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(os.getcwd(), "out/max737/r3d/sets/nacelle/nacelle.blend")
    STATE = argv[argv.index("--state") + 1].upper() if "--state" in argv else "FANS"
    views = VIEWS[STATE]
    scn = e2f.reset(frames=len(views))
    settings(scn)
    made = build_nacelle(STATE, scn, old=STATE == "RIG")
    dress_stills(STATE, made)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
        e2f.cut_to(scn, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views])
