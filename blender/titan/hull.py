"""Titan (video 15, photoreal remake): the pressure hull and everything cut from it, as reusable functions.

Ported from the approved pilot (blender/titan_pilot/build.py), same dimensions. Generic: no logos, no names, nobody
inside, nothing broken. Sizes in meters. The hull's axis is world X; +X is the front (window) end; angles `th` around
the hull are measured from straight up toward +Y, so the usual camera side (-Y) is th < 0.

    import hull
    H = hull.materials()                      # {key: material}; pass it as H to every function here
    A = hull.build_hull("hull", col, H)       # the finished hull on its two cradles, axis at (0, 0, AXIS_Z)

Glows and states are Value nodes: hull.val(mat, "glow") returns the socket, or key them with seq.val_keys(mat, "glow", ...).

HULL
  build_cylinder(name, col, H, loc=(0,0,AXIS_Z), parent=None) -> object. Materials H["h_carbon"], H["h_cut"]; both have the
      Value node "glass" (0 solid .. 1 clear): set_glass(H, v), or key both materials (GLASS_KEYS).
  build_end(name, col, H, sign=+1, parent=None, loc=(HALF*sign,0,0), window=None) -> dict: "root" (empty on the
      cylinder's end; its local +X points outward at both ends), "ring" (home x 0), "glue" (the bright line at the
      joint), "dome" (home x RING_W), "bolts" [18 objects, child of dome, home x FLANGE, k = 0..17 clockwise from the
      top], "holes", "trim" [window ring, window, black disc behind it] (front only).
  explode_end(end, ring=0, dome=0, bolts=0, window=0): put the parts that far (m) outward of home. To animate, key
      ring.location.x from ring to 0, dome.location.x from RING_W+dome to RING_W, bolt.location.x from FLANGE+d to FLANGE.
  show_bolts(end, which): only these bolts render (static; key hide_render to animate). FOUR_BOLTS = 4 spread ones.
  build_hull(name, col, H, loc=(0,0,AXIS_Z), cradles=True, seats=False, rear=True) -> dict: "root" (move the hull
      without its cradles, shot 96), "cyl", "front", "rear" (build_end dicts), "cradles" (objects), "seats".
  build_cradles(name, col, H, loc, xs=(-.72,.72)) -> [objects]; saddle(...) makes one of any radius.
  build_seats(name, col, H, parent) -> {key: object}: five plain empty seats and a floor, for the clear wall.
SECOND HULL
  build_shells(name, col, H, loc=(0,0,AXIS_Z), apart=0.0) -> {"root", "shells" [5, inner first], "films" [4]}. Shell k is
      moved by its location.x; apart=d telescopes them (inner ones toward +X). Curing glow: H["h_shell_k"] node "cure"
      0..1. Film k (glue on the outside of shell k, its child) grows from the -X end with scale.x 0..1; its material
      H["h_film_k"] has the node "glow".
SENSORS
  build_sensors(name, col, H, loc=(0,0,AXIS_Z), rack_at=None, parent=None) -> {"root", "acoustic" [8], "strain" [16],
      "cables", "loom"}. Lights: H["h_ac_1".."h_ac_8"], H["h_sg_1".."h_sg_16"], node "glow". rack_at = world point
      where the cable loom ends (it drops behind the hull and crosses the floor to there; pass the rack's "cable_in").
THE WALL
  build_slice(name, col, H, loc=(0,0,AXIS_Z), cradle=True, arrows=True) -> {"root", "layers" [5], "bow" [2 shape keys, key
      .value], "gap", "arrows", "cradle"}. Gap glow: H["h_gap"] node "glow". Its cut face looks along +X. The bow is
      at th = +50 degrees (+Y side, up): point (loc.x+SLICE_HALF, .56, loc.z+.47).
  build_arrows(name, col, H, center, dirs, tip_r) -> [objects]; arrow_to(a, tip_r) or arrow_at(a, tip_r) for a location.
  build_sample(name, col, H, loc, defects=ALL_DEFECTS) -> dict: a clean lab block of the five-layer wall, layers lying flat,
      layer 1 (inner) at the bottom. loc = middle of its underside. Front (cut) face at y = loc.y - SAMPLE_D/2.
      "layers" [5], "films" [4], "open" [shape keys: set/key all with open_joints(S, v)], "ice", "stand", and "spots"
      {defect: world point to look at}. H["h_block"] nodes "wrinkle"; H["h_blocktop"] node "ground"; H["h_rub"] node "rub";
      H["h_ice"] node "freeze" (0 water, 1 ice; S["ice"] is hidden until you show it). Voids and pores are real holes:
      leave them out with `defects`.
  build_swiss(name, col, H, loc, yaw=-90, cradle_top=None) -> {"root", "ring", "spots"}: a sawn-off end ring of the cylinder,
      standing on edge, holes between its layers. loc = its center; the holed face looks along local +X (yaw -90: to -Y).
OTHERS
  build_model(name, col, H, loc, scale=1/3) -> build_hull dict in its own materials (H["h_m_*"]); set_outline(H, v) or key node
      "glass" in MODEL_KEYS turns it into a red outline.
  build_sphere(name, col, H, loc, az=40, stand=True) -> {"root", "sphere", "arrows" [], "trim"}: radius SPHERE_R, window
      turned toward orbit azimuth az. sphere_dirs(n) gives evenly spread directions for build_arrows.
  build_tube(name, col, H, loc) -> {"root", "rotor"}: plain carbon tube on a turntable (spin rotor.rotation_euler.z);
      loc = the floor point under it; the disc top is TURN_Z above it.
  build_prepreg(name, col, H, loc) -> {"root", "roll", "tape"}: tape roll on a stand; loc = the bench top under the roll.
      Spin roll.rotation_euler.y; tape.scale.x (0..1) is how much lies unspooled toward -X (1.45 m at 1).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
import e2f  # noqa: E402
import engine_parts as ep  # noqa: E402
from engine_parts import PI, Parts, fillet  # noqa: E402

R_IN, R_OUT, HALF = 0.71, 0.84, 1.2            # the carbon cylinder: 5 in wall, 2.4 m long
LAYER = (R_OUT - R_IN) / 5
AXIS_Z = 1.15
RING_W, LIP = 0.12, 0.10
FLANGE, DOME_R, DOME_RI, WIN_R = 0.07, 0.72, 0.64, 0.24
BOLT_R, N_BOLTS = 0.79, 18
FOUR_BOLTS = (2, 6, 11, 15)
XW = FLANGE + DOME_R * math.cos(math.asin(WIN_R / DOME_R))   # window ring seat, from the dome's own origin
POLE_X = HALF + RING_W + FLANGE + DOME_R       # the front of the hull (2.11)
SLICE_HALF = 0.175
BOW_AT, BOW_SIGMA = math.radians(50), math.radians(13)
SPHERE_R = 0.95
TURN_Z = 0.80
SAMPLE_X0, SAMPLE_X1, TONGUE, SAMPLE_D = -0.30, 0.30, 0.09, 0.14
S_LAY, S_FILM = 0.0240, 0.0022                 # sample: layer and glue thickness (the glue is drawn thick to be seen)
SAMPLE_H = 5 * S_LAY + 4 * S_FILM
ALL_DEFECTS = ("voids", "pores", "wrinkles", "joints", "rub")
X_VOIDS, X_PORES, X_WRINKLE = -0.215, -0.075, 0.045
GLASS_KEYS = ("h_carbon", "h_cut")
MODEL_KEYS = ("h_m_carbon", "h_m_cut", "h_m_ti", "h_m_bolt")


# ----------------------------------------------------------------------------- materials


def val(mat, name="glow"):
    """The socket of a material's Value node (set .default_value, or key it)."""
    return mat.node_tree.nodes[name].outputs[0]


def glowable(mat, name="glow", color=(1.0, 0.5, 0.1), strength=5.0, value=0.0):
    """Add an emission to a Principled material, scaled by a Value node (0..1)."""
    nd = e2f.Nodes(mat.node_tree)
    bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    nd.set(bsdf, "Emission Color", e2f.rgba(*color))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", ep._value(nd, name, value), strength))
    return mat


def lamp_mat(name, base, color, strength=5.0, value=0.0, rough=0.35):
    return glowable(e2f.mat_plain(name, base, rough=rough), "glow", color, strength, value)


def _xyz(nd, vec):
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(vec, sep.inputs[0])
    return sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]


def _vec(nd, x=0.0, y=0.0, z=0.0):
    c = nd.new("ShaderNodeCombineXYZ")
    for k, v in zip("XYZ", (x, y, z)):
        nd.set(c, k, v)
    return c.outputs[0]


def _rest(nd):
    return nd.new("ShaderNodeAttribute", attribute_name="rest").outputs["Vector"]


def _gauss(nd, x, x0, s):
    q = nd.math("DIVIDE", nd.math("SUBTRACT", x, x0), s)
    return nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MULTIPLY", q, q), -1.0))


def _carbon(name):
    """The pilot's wound carbon with a finer, quieter weave (it must not read as a checkerboard close up)."""
    mat = e2f.mat_carbon(name, cell=0.016)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Anisotropic Rotation"].links[0].from_node.inputs["B"].default_value = 0.07
    return mat


def mat_block():
    """The sample's sawn face: plies lying along X, wavy around X_WRINKLE in the top layer (Value "wrinkle")."""
    mat, nd, bsdf = e2f.material("h_block", Roughness=0.55, **{"Specular IOR Level": 0.35})
    co = _rest(nd)
    x, y, z = _xyz(nd, co)
    amp = nd.math("MULTIPLY", ep._value(nd, "wrinkle", 1.0), 0.0034)
    env = nd.math("MULTIPLY", _gauss(nd, x, X_WRINKLE, 0.040), nd.math("DIVIDE", nd.math("SUBTRACT", z, 4 * (S_LAY + S_FILM)), S_LAY, ))
    env = nd.math("MAXIMUM", nd.math("MINIMUM", env, 1.0), 0.0)
    wob = nd.math("MULTIPLY", nd.noise(1.0, 2.0, 0.5, _vec(nd, nd.math("MULTIPLY", x, 30.0))), 3.0)
    wave = nd.math("SINE", nd.math("ADD", nd.math("MULTIPLY", x, 2 * PI / 0.021), wob))
    zz = nd.math("ADD", z, nd.math("MULTIPLY", nd.math("MULTIPLY", amp, env), wave))
    t = nd.math("DIVIDE", zz, S_LAY / 9.0)
    fr = nd.math("FRACT", t)
    ply = nd.math("MULTIPLY", nd.math("GREATER_THAN", fr, 0.62), 1.0)
    each = nd.noise(1.0, 0.0, 0.5, _vec(nd, 3.3, nd.math("MULTIPLY", nd.math("FLOOR", t), 1.7)))
    tow = nd.noise(1.0, 3.0, 0.6, _vec(nd, nd.math("MULTIPLY", x, 90.0), nd.math("MULTIPLY", zz, 5200.0), nd.math("MULTIPLY", y, 90.0)))
    base = nd.mix(ply, e2f.gray(0.020), e2f.gray(0.070))
    base = nd.mix(nd.math("MULTIPLY", each, 0.55), base, e2f.gray(0.045))
    base = nd.mix(nd.math("MULTIPLY", nd.math("SUBTRACT", tow, 0.42, clamp=True), 1.1), base, e2f.gray(0.13))
    nd.set(bsdf, "Base Color", base)
    nd.set(bsdf, "Normal", nd.bump(tow, strength=0.12, distance=0.0004))
    return mat


def _flat_carbon(nd, bsdf, x, y, cell=0.012):
    a, b = nd.math("ADD", x, y), nd.math("SUBTRACT", x, y)
    chk = nd.new("ShaderNodeTexChecker", inputs={"Scale": 1.0 / cell})
    nd.l.new(_vec(nd, a, b, 0.5 * cell), chk.inputs["Vector"])
    tow = nd.noise(1.0, 2.0, 0.6, _vec(nd, nd.math("MULTIPLY", a, 1500.0), nd.math("MULTIPLY", b, 60.0)))
    return chk.outputs["Fac"], tow


def mat_blocktop():
    """The sample's outer skin: woven-looking gloss carbon, with one patch ground flat and dull (Value "ground")."""
    mat, nd, bsdf = e2f.material("h_blocktop", **{"Coat Roughness": 0.08})
    x, y, z = _xyz(nd, _rest(nd))
    fac, tow = _flat_carbon(nd, bsdf, x, y)
    dx = nd.math("DIVIDE", nd.math("SUBTRACT", x, X_WRINKLE), 0.060)
    dy = nd.math("DIVIDE", nd.math("ADD", y, 0.045), 0.052)
    d = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", dx, dx), nd.math("MULTIPLY", dy, dy)))
    d = nd.math("ADD", d, nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(30.0, 3.0, 0.6, _rest(nd)), 0.5), 0.35))
    mask = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, d), 9.0, clamp=True), ep._value(nd, "ground", 1.0))
    rings = nd.math("GREATER_THAN", nd.math("FRACT", nd.math("MULTIPLY", d, 5.0)), 0.55)
    scr = nd.noise(1.0, 2.0, 0.7, _vec(nd, nd.math("MULTIPLY", x, 60.0), nd.math("MULTIPLY", y, 2600.0)))
    ground = nd.mix(rings, e2f.gray(0.030), e2f.gray(0.048))
    ground = nd.mix(nd.math("MULTIPLY", scr, 0.5), ground, e2f.gray(0.075))
    nd.set(bsdf, "Base Color", nd.mix(mask, nd.mix(fac, e2f.gray(0.012), e2f.gray(0.018)), ground))
    nd.set(bsdf, "Roughness", nd.mixf(mask, 0.30, 0.62))
    nd.set(bsdf, "Coat Weight", nd.math("SUBTRACT", 1.0, mask))
    nd.set(bsdf, "Normal", nd.bump(nd.mixf(mask, tow, scr), strength=0.10, distance=0.0005))
    return mat


def mat_rub():
    """The bonded face of layer 1: glue left on the carbon, with polished rub streaks (Value "rub")."""
    mat, nd, bsdf = e2f.material("h_rub")
    co = _rest(nd)
    x, y, z = _xyz(nd, co)
    glue = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(38.0, 5.0, 0.6, co), 0.40), 8.0, clamp=True)
    base = nd.mix(glue, e2f.gray(0.030), e2f.rgba(0.30, 0.205, 0.085))
    streak = nd.noise(1.0, 4.0, 0.65, _vec(nd, nd.math("MULTIPLY", x, 14.0), nd.math("MULTIPLY", y, 480.0)))
    where = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.noise(17.0, 2.0, 0.5, co), 0.36), 5.0, clamp=True)
    m = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("SUBTRACT", streak, 0.46), 9.0, clamp=True), where)
    m = nd.math("MULTIPLY", m, ep._value(nd, "rub", 1.0), clamp=True)
    nd.set(bsdf, "Base Color", nd.mix(m, base, e2f.rgba(0.42, 0.40, 0.36)))
    nd.set(bsdf, "Roughness", nd.mixf(m, 0.62, 0.22))
    nd.set(bsdf, "Normal", nd.bump(nd.math("SUBTRACT", glue, nd.math("MULTIPLY", m, 0.6)), strength=0.35, distance=0.0006))
    return mat


def mat_ice():
    """Water (0) turning to ice (1) in a gap: Value "freeze"."""
    mat, nd, bsdf = e2f.material("h_ice", IOR=1.33)
    f = ep._value(nd, "freeze", 1.0)
    n = nd.noise(260.0, 5.0, 0.7, e2f.object_coords(nd))
    w = nd.math("MULTIPLY", f, nd.ramp(n, [(0.38, e2f.gray(0.10)), (0.66, e2f.gray(0.75))]))
    nd.set(bsdf, "Base Color", nd.mix(f, e2f.rgba(0.45, 0.68, 0.85), e2f.rgba(0.62, 0.80, 0.93)))
    nd.set(bsdf, "Transmission Weight", nd.math("SUBTRACT", 0.95, w))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.03, nd.math("MULTIPLY", w, 0.35)))
    nd.set(bsdf, "Normal", nd.bump(n, strength=0.4, distance=0.0008))
    return mat


def mat_ud(name="h_ud", base=0.016, gloss=0.30):
    """Prepreg tape: all fibers along X, a satin resin sheen."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": 0.35, "Coat Roughness": 0.25})
    x, y, z = _xyz(nd, e2f.object_coords(nd))
    fib = nd.noise(1.0, 3.0, 0.6, _vec(nd, nd.math("MULTIPLY", x, 5.0), nd.math("MULTIPLY", y, 1300.0), 0.0))
    nd.set(bsdf, "Base Color", nd.mix(fib, e2f.gray(base * 0.6), e2f.gray(base * 2.4)))
    nd.set(bsdf, "Roughness", nd.math("ADD", gloss, nd.math("MULTIPLY", fib, 0.2)))
    nd.set(bsdf, "Normal", nd.bump(fib, strength=0.12, distance=0.0004))
    return mat


def mat_rollside():
    """The wound edge of a tape roll: fine rings around the Y axis."""
    mat, nd, bsdf = e2f.material("h_rollside", Roughness=0.6)
    x, y, z = _xyz(nd, e2f.object_coords(nd))
    r = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", x, x), nd.math("MULTIPLY", z, z)))
    n = nd.noise(1.0, 3.0, 0.6, _vec(nd, nd.math("MULTIPLY", r, 420.0)))
    line = nd.math("LESS_THAN", nd.math("FRACT", nd.math("MULTIPLY", r, 210.0)), 0.25)
    nd.set(bsdf, "Base Color", nd.mix(line, nd.mix(n, e2f.gray(0.012), e2f.gray(0.05)), e2f.gray(0.11)))
    return mat


def materials(glass=0.0):
    """All of the hull's materials (keys start with "h_", so they can be merged into the room's dictionary)."""
    plain, metal = e2f.mat_plain, e2f.mat_metal
    H = {
        "h_carbon": ep.ghostable(_carbon("h_carbon"), glass),
        "h_cut": ep.ghostable(e2f.mat_cutface("h_cut"), glass),
        "h_carbon2": _carbon("h_carbon2"),
        "h_cut2": e2f.mat_cutface("h_cut2"),
        "h_adhesive": plain("h_adhesive", (0.30, 0.22, 0.11), rough=0.45),
        "h_ti": metal("h_ti", (0.50, 0.49, 0.47), rough=0.31),
        "h_ti_plain": metal("h_ti_plain", (0.50, 0.49, 0.47), rough=0.30, aniso=0.0),
        "h_steel": metal("h_steel", (0.25, 0.25, 0.26), rough=0.36, aniso=0.0),
        "h_bright": metal("h_bright", (0.56, 0.56, 0.57), rough=0.24, aniso=0.0),
        "h_cradle": e2f.mat_paint("h_cradle", (0.33, 0.072, 0.010), rough=0.42, wear=0.12),
        "h_pad": plain("h_pad", (0.012, 0.012, 0.012), rough=0.8),
        "h_acrylic": e2f.mat_glass("h_acrylic"),
        "h_black": plain("h_black", (0.004, 0.004, 0.004), rough=0.9),
        "h_glue": glowable(plain("h_glue", (0.30, 0.22, 0.11), rough=0.45), "glow", (1.0, 0.50, 0.08), 18.0),
        "h_gap": glowable(plain("h_gap", (0.10, 0.07, 0.03), rough=0.5), "glow", (1.0, 0.50, 0.08), 4.0),
        "h_arrow": plain("h_arrow", (0.50, 0.03, 0.02), rough=0.35, emission=0.10, **{"Coat Weight": 0.6}),
        "h_seat": plain("h_seat", (0.105, 0.125, 0.15), rough=0.75),
        "h_seat_frame": plain("h_seat_frame", (0.05, 0.055, 0.06), rough=0.4, metallic=0.5),
        "h_deck": plain("h_deck", (0.12, 0.125, 0.13), rough=0.55),
        "h_puck": metal("h_puck", (0.58, 0.58, 0.60), rough=0.28, aniso=0.0),
        "h_foil": plain("h_foil", (0.42, 0.20, 0.03), rough=0.35, **{"Coat Weight": 0.5}),
        "h_cable": plain("h_cable", (0.24, 0.25, 0.27), rough=0.5),
        "h_cable2": plain("h_cable2", (0.02, 0.13, 0.34), rough=0.5),
        "h_block": mat_block(),
        "h_blocktop": mat_blocktop(),
        "h_rub": mat_rub(),
        "h_ice": mat_ice(),
        "h_blockfilm": plain("h_blockfilm", (0.46, 0.31, 0.12), rough=0.38, **{"Coat Weight": 0.3}),
        "h_hole": plain("h_hole", (0.010, 0.008, 0.006), rough=1.0, **{"Specular IOR Level": 0.0}),
        "h_stand": metal("h_stand", (0.42, 0.43, 0.45), rough=0.34, aniso=0.0),
        "h_ud": mat_ud(),
        "h_rollside": mat_rollside(),
        "h_core": plain("h_core", (0.30, 0.21, 0.12), rough=0.8),
        "h_white": plain("h_white", (0.40, 0.41, 0.42), rough=0.38, **{"Coat Weight": 0.15}),
        "h_dark": plain("h_dark", (0.028, 0.030, 0.034), rough=0.38, metallic=0.3),
        "h_weld": metal("h_weld", (0.34, 0.33, 0.33), rough=0.45, aniso=0.0),
    }
    warm = (1.0, 0.24, 0.035)
    for k in range(1, 6):
        H[f"h_shell_{k}"] = glowable(_carbon(f"h_shell_{k}"), "cure", warm, 0.9)
        H[f"h_shellcut_{k}"] = e2f.mat_cutface(f"h_shellcut_{k}")
    for k in range(1, 5):
        H[f"h_film_{k}"] = glowable(plain(f"h_film_{k}", (0.23, 0.115, 0.024), rough=0.30, **{"Coat Weight": 0.5}), "glow", (1.0, 0.50, 0.08), 3.0)
    for k in range(1, 9):
        H[f"h_ac_{k}"] = lamp_mat(f"h_ac_{k}", (0.03, 0.10, 0.12), (0.05, 0.62, 1.0), 3.2)
    for k in range(1, 17):
        H[f"h_sg_{k}"] = lamp_mat(f"h_sg_{k}", (0.20, 0.13, 0.03), (1.0, 0.42, 0.04), 2.6)
    # the scale model's own copies: "glass" = 1 turns it into a red outline
    red = dict(tint=(1.0, 0.012, 0.006), rim=0.12, glow=0.75)
    H["h_m_carbon"] = ep.ghostable(_carbon("h_m_carbon"), 0.0, **red)
    H["h_m_cut"] = ep.ghostable(e2f.mat_cutface("h_m_cut"), 0.0, **red)
    H["h_m_ti"] = ep.ghostable(metal("h_m_ti", (0.50, 0.49, 0.47), rough=0.31), 0.0, **red)
    H["h_m_bolt"] = ep.ghostable(metal("h_m_bolt", (0.25, 0.25, 0.26), rough=0.36, aniso=0.0), 0.0, **red)
    return H


def set_glass(H, v):
    for k in GLASS_KEYS:
        val(H[k], "glass").default_value = v


def set_outline(H, v):
    for k in MODEL_KEYS:
        val(H[k], "glass").default_value = v


# ----------------------------------------------------------------------------- mesh helpers


def _put(obj, parent=None, loc=None):
    if parent is not None:
        obj.parent = parent
    if loc is not None:
        obj.location = loc
    return obj


def _obj(name, mesh, col, parent=None, loc=(0, 0, 0)):
    """Another object that shares a mesh."""
    return _put(e2f.link(bpy.data.objects.new(name, mesh), col), parent, loc)


def sector(name, r0, r1, x0, x1, th0, th1, col, mat, seg=24, parent=None, loc=(0, 0, 0)):
    """A curved pad between radii r0..r1, x0..x1 and angles th0..th1 (radians from up toward +Y)."""
    bm = bmesh.new()
    rows = []
    for k in range(seg + 1):
        t = th0 + (th1 - th0) * k / seg
        rows.append([bm.verts.new((x, r * math.sin(t), r * math.cos(t))) for x, r in ((x0, r0), (x0, r1), (x1, r1), (x1, r0))])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    return _put(e2f._finish(name, bm, col, 40, 0.0, [mat]), parent, loc)


def saddle(name, col, H, center, R=R_OUT, thickness=0.18, w=0.75, floor=0.0, mat="h_cradle", pad=0.012):
    """One cradle standing on z = floor under a cylinder of radius R whose axis (along X) passes through `center`.
    Returns [plate, foot, rubber pad]."""
    cx, cy, cz = center
    Rs = R + pad
    n = 40
    pts = [(cy - w, floor + 0.04), (cy + w, floor + 0.04)]
    for k in range(n + 1):
        y = w - 2 * w * k / n
        pts.append((cy + y, cz - math.sqrt(Rs * Rs - y * y)))
    t = thickness
    plate = e2f.prism(name, pts, cx - t / 2, cx + t / 2, col, H[mat], bevel=min(0.008, t * 0.06))
    foot = e2f.box(name + "_foot", (t + 0.25 * R / R_OUT, 2 * w + 0.3 * R / R_OUT, 0.04), (cx, cy, floor + 0.02), col, H[mat], bevel=0.006)
    a = math.asin(w / Rs) * 0.985
    rub = sector(name + "_pad", R + 0.0005, Rs + 0.0015, cx - t / 2 + 0.012, cx + t / 2 - 0.012, PI - a, PI + a, col, H["h_pad"], 40, None, (0, cy, cz))
    return [plate, foot, rub]


def build_cradles(name, col, H, loc=(0, 0, AXIS_Z), xs=(-0.72, 0.72)):
    out = []
    for i, x in enumerate(xs):
        out += saddle(f"{name}_{i}", col, H, (loc[0] + x, loc[1], loc[2]))
    L = max(xs) - min(xs)
    for s in (-1, 1):
        out.append(e2f.box(f"{name}_rail_{s}", (L - 0.18, 0.09, 0.09), (loc[0] + (max(xs) + min(xs)) / 2, loc[1] + s * 0.55, 0.11), col, H["h_cradle"], 0.006))
    return out


# ----------------------------------------------------------------------------- the hull


def build_cylinder(name, col, H, loc=(0, 0, AXIS_Z), parent=None, keys=("h_carbon", "h_cut")):
    return _put(e2f.lathe(name, [(-HALF, R_IN), (-HALF, R_OUT), (HALF, R_OUT), (HALF, R_IN)], 256, col, [H[k] for k in keys], edge_mats=[1, 0, 1, 0]), parent, loc)


RING = [(-LIP, R_OUT + 0.005), (-LIP, 0.88), (RING_W, 0.88), (RING_W, 0.66), (0.0, 0.66), (0.0, R_OUT + 0.005)]


def dome_profile(window):
    pts = [(0.0, DOME_RI), (0.0, 0.86), (FLANGE, 0.86), (FLANGE, DOME_R)]
    lo = math.degrees(math.asin(WIN_R / DOME_R)) if window else 0.0
    lo_in = math.degrees(math.asin(WIN_R / DOME_RI)) if window else 0.0
    n = 30
    for s in range(1, n + 1):
        a = math.radians(90 - (90 - lo) * s / n)
        pts.append((FLANGE + DOME_R * math.cos(a), DOME_R * math.sin(a)))
    for s in range(n, -1, -1):
        a = math.radians(90 - (90 - lo_in) * s / n)
        pts.append((FLANGE + DOME_RI * math.cos(a), DOME_RI * math.sin(a)))
    return pts


def _window(name, col, H, xw, parent, ti="h_ti", r=1.0):
    """Retaining ring, conical acrylic window, black disc behind it."""
    ret = e2f.lathe(name + "_ring", [(xw - 0.03, 0.185 * r), (xw - 0.03, 0.295 * r), (xw + 0.035, 0.295 * r), (xw + 0.05, 0.28 * r), (xw + 0.05, 0.185 * r)], 128, col, [H[ti]], bevel=0.003)
    win = e2f.lathe(name, [(xw - 0.14, 0), (xw - 0.14, 0.13 * r), (xw + 0.04, 0.185 * r), (xw + 0.04, 0)], 128, col, [H["h_acrylic"]], bevel=0.002)
    back = e2f.lathe(name + "_back", [(xw - 0.16, 0), (xw - 0.16, 0.24 * r), (xw - 0.15, 0.24 * r), (xw - 0.15, 0)], 64, col, [H["h_black"]])
    for o in (ret, win, back):
        o.parent = parent
    P = Parts()                                    # small screws around the retaining ring
    for k in range(12):
        t = 2 * PI * (k + 0.5) / 12
        c = Vector((xw + 0.034, 0.272 * r * math.sin(t), 0.272 * r * math.cos(t)))
        P.cyl("s", c, c + Vector((0.020, 0, 0)), 0.0085 * r, 10)
    scr = P.finish(name + "_screws", col, {"s": H["h_steel" if ti == "h_ti" else "h_m_bolt" if ti == "h_m_ti" else "h_steel"]}, parent)["s"]
    return [ret, win, back, scr]


def _bolt_mesh(col, H, key):
    me = bpy.data.meshes.get("bolt_" + key)
    if me is None:
        P = Parts()
        P.lathe("b", [(0, 0), (0, 0.042), (0.006, 0.042), (0.006, 0.0)], axis=(1, 0, 0), seg=24)
        P.lathe("b", [(0.006, 0), (0.006, 0.031), (0.034, 0.031), (0.040, 0.026), (0.040, 0)], axis=(1, 0, 0), seg=6)
        o = P.finish("bolt_tmp", col, {"b": H[key]}, smooth=25)["b"]
        me = o.data
        me.name = "bolt_" + key
        bpy.data.objects.remove(o)
    return me


def build_end(name, col, H, sign=1, parent=None, loc=None, window=None, keys=("h_ti", "h_steel")):
    window = sign > 0 if window is None else window
    ti, bk = keys
    root = _put(e2f.empty(name, (0, 0, 0), col), parent, loc if loc is not None else (sign * HALF, 0, 0))
    if sign < 0:
        root.rotation_euler = (0, 0, PI)           # the whole end turned around
    ring = _put(e2f.lathe(name + "_ring", RING, 256, col, [H[ti]], bevel=0.004), root)
    glue = _put(e2f.lathe(name + "_glue", [(-LIP - 0.004, R_OUT + 0.0004), (-LIP - 0.004, R_OUT + 0.007), (-LIP + 0.004, R_OUT + 0.007), (-LIP + 0.004, R_OUT + 0.0004)], 256, col, [H["h_glue"]]), root)
    dome = _put(e2f.lathe(name + "_dome", dome_profile(window), 256, col, [H[ti]], bevel=0.004), root, (RING_W, 0, 0))
    P = Parts()
    me = _bolt_mesh(col, H, bk)
    bolts = []
    for k in range(N_BOLTS):
        th = 2 * PI * (k + 0.5) / N_BOLTS
        y, z = BOLT_R * math.sin(th), BOLT_R * math.cos(th)
        P.lathe("rim", [(-0.002, 0.021), (-0.002, 0.027), (0.0008, 0.027), (0.0014, 0.021)], (FLANGE, y, z), (1, 0, 0), 24)
        P.lathe("hole", [(-0.002, 0), (-0.002, 0.0215), (0.0007, 0.0215), (0.0007, 0)], (FLANGE, y, z), (1, 0, 0), 24)
        b = _obj(f"{name}_bolt_{k}", me, col, dome, (FLANGE, y, z))
        b.rotation_euler = (-th, 0, 0)
        bolts.append(b)
    holes = list(P.finish(name + "_holes", col, {"rim": H[bk], "hole": H["h_black"]}, dome).values())
    trim = _window(name + "_window", col, H, XW, dome, ti) if window else []
    return {"root": root, "ring": ring, "glue": glue, "dome": dome, "bolts": bolts, "holes": holes, "trim": trim}


def explode_end(end, ring=0.0, dome=0.0, bolts=0.0, window=0.0):
    end["ring"].location.x = ring
    end["dome"].location.x = RING_W + dome
    for b in end["bolts"]:
        b.location.x = FLANGE + bolts
    for o in end["trim"]:
        o.location.x = window


def show_bolts(end, which=FOUR_BOLTS):
    for k, b in enumerate(end["bolts"]):
        b.hide_render = b.hide_viewport = k not in which


def build_seats(name, col, H, parent=None):
    """A flat deck and five plain, empty seats in a row, facing the front."""
    P = Parts()
    fz = -0.44
    P.box("h_deck", (2.2, 1.02, 0.025), (0, 0, fz))
    P.box("h_seat_frame", (2.2, 0.03, 0.05), (0, -0.50, fz + 0.03))
    P.box("h_seat_frame", (2.2, 0.03, 0.05), (0, 0.50, fz + 0.03))
    for i in range(5):
        x = -0.86 + i * 0.43
        P.box("h_seat_frame", (0.22, 0.30, 0.16), (x + 0.02, 0, fz + 0.09))
        P.box("h_seat", (0.32, 0.46, 0.09), (x + 0.03, 0, fz + 0.215))
        P.box("h_seat", (0.08, 0.44, 0.50), (x - 0.135, 0, fz + 0.47), rot=(0, math.radians(-10), 0))
        for s in (-0.06, 0.06):
            P.cyl("h_seat_frame", (x - 0.170, s, fz + 0.66), (x - 0.193, s, fz + 0.79), 0.008, 10)
        P.box("h_seat", (0.07, 0.24, 0.13), (x - 0.195, 0, fz + 0.80), rot=(0, math.radians(-10), 0))
    out = P.finish(name, col, H, parent, bevel={"h_seat": 0.022})
    out["h_seat"].modifiers["Bevel"].segments = 4
    return out


def build_hull(name, col, H, loc=(0, 0, AXIS_Z), cradles=True, seats=False, rear=True, keys=None):
    cy, cu, ti, bk = keys or ("h_carbon", "h_cut", "h_ti", "h_steel")
    root = e2f.empty(name, loc, col)
    out = {"root": root, "cyl": build_cylinder(name + "_cyl", col, H, (0, 0, 0), root, (cy, cu))}
    out["front"] = build_end(name + "_front", col, H, 1, root, keys=(ti, bk))
    out["rear"] = build_end(name + "_rear", col, H, -1, root, keys=(ti, bk)) if rear else None
    out["cradles"] = build_cradles(name + "_cradle", col, H, loc) if cradles else []
    out["seats"] = build_seats(name + "_seats", col, H, root) if seats else None
    return out


def build_model(name, col, H, loc, scale=1 / 3):
    m = build_hull(name, col, H, loc, cradles=False, keys=MODEL_KEYS)
    m["root"].scale = (scale,) * 3
    return m


# ----------------------------------------------------------------------------- the second hull's five shells


def build_shells(name, col, H, loc=(0, 0, AXIS_Z), apart=0.0):
    root = e2f.empty(name, loc, col)
    shells, films = [], []
    for i in range(5):
        r0, r1 = R_IN + i * LAYER + 0.0005, R_IN + (i + 1) * LAYER - 0.0005
        s = e2f.lathe(f"{name}_{i + 1}", [(-HALF, r0), (-HALF, r1), (HALF, r1), (HALF, r0)], 256, col, [H[f"h_shell_{i + 1}"], H[f"h_shellcut_{i + 1}"]], edge_mats=[1, 0, 1, 0])
        _put(s, root, (apart * (2 - i), 0, 0))
        shells.append(s)
        if i < 4:
            L = 2 * HALF - 0.03
            f = e2f.lathe(f"{name}_film_{i + 1}", [(0, r1 + 0.0001), (0, r1 + 0.0009), (L, r1 + 0.0009), (L, r1 + 0.0001)], 256, col, [H[f"h_film_{i + 1}"]])
            _put(f, s, (-HALF + 0.015, 0, 0))
            films.append(f)
    return {"root": root, "shells": shells, "films": films}


# ----------------------------------------------------------------------------- sensors

AC_X, AC_TH = (-0.95, -0.32, 0.32, 0.95), (-58.0, -13.0)
SG_X, SG_TH = tuple(-0.98 + 0.28 * i for i in range(8)), (-31.0, -86.0)


def _surf(x, th, r):
    return Vector((x, r * math.sin(th), r * math.cos(th)))


def build_sensors(name, col, H, loc=(0, 0, AXIS_Z), rack_at=None, parent=None):
    """8 acoustic sensors (round pucks) and 16 strain gauges (foil squares) on the camera side of the cylinder, so that
    all 24 can be counted, with a thin cable from each to a loom on top."""
    root = _put(e2f.empty(name, loc if parent is None else (0, 0, 0), col), parent)
    ac, sg = [], []
    P = Parts()
    R = R_OUT + 0.0015
    trunk = math.radians(24.0)
    spots = [(x, th, "ac") for th in AC_TH for x in AC_X] + [(x, th, "sg") for th in SG_TH for x in SG_X]
    for i, (x, deg, kind) in enumerate(spots):
        th = math.radians(deg)
        if kind == "ac":
            k = len(ac) + 1
            P.lathe("h_puck", [(-0.004, 0), (-0.004, 0.043), (0.018, 0.043), (0.024, 0.037), (0.024, 0.0)], _surf(x, th, R), _surf(0, th, 1), 36)
            o = e2f.lathe(f"{name}_ac_{k}", [(0.023, 0), (0.023, 0.027), (0.0275, 0.024), (0.029, 0.0)], 32, col, [H[f"h_ac_{k}"]])
            o.rotation_euler = _surf(0, th, 1).to_track_quat("X", "Z").to_euler()
            _put(o, root, _surf(x, th, R))
            ac.append(o)
            r0, w = 0.012, 0.0
        else:
            k = len(sg) + 1
            hw = 0.034 / R
            sector(f"{name}_foil_{k}", R - 0.001, R + 0.0010, x - 0.026, x + 0.026, th - hw, th + hw, col, H["h_foil"], 6, root)
            bm = bmesh.new()                       # the measuring grid: seven fine bars joined at the ends
            for j in range(6):
                a, b = th - hw * 0.72, th + hw * 0.72
                xj = x - 0.0165 + j * 0.0066
                n = 4
                for q in range(n):
                    t0, t1 = a + (b - a) * q / n, a + (b - a) * (q + 1) / n
                    bm.faces.new([bm.verts.new(_surf(xx, tt, R + 0.0018)) for xx, tt in ((xj - 0.0021, t0), (xj + 0.0021, t0), (xj + 0.0021, t1), (xj - 0.0021, t1))])
            o = _put(e2f._finish(f"{name}_sg_{k}", bm, col, 0, 0.0, [H[f"h_sg_{k}"]]), root)
            sg.append(o)
            w = 0.0
        # its cable: up around the hull beside the other gauges, into the loom
        xc = x + (0.040 if deg < -70 else 0.0 if kind == "sg" else 0.026 * (1 if deg > -30 else -1))
        lane = trunk + 0.0085 * i / R
        start = th + (0.034 if kind == "sg" else 0.042) / R
        pts = [_surf(x if kind == "sg" else x, start - 0.004, R + 0.004), _surf(xc, start + 0.045, R + 0.004)]
        n = max(4, int((lane - start) / 0.07))
        pts += [_surf(xc, start + 0.045 + (lane - start - 0.045) * q / n, R + 0.004) for q in range(1, n + 1)]
        pts += [_surf(xc - 0.03, lane, R + 0.004), _surf(-1.06, lane, R + 0.004)]
        P.sweep("h_cable2" if kind == "ac" else "h_cable", fillet(pts, 0.02, 3), 0.0028, 6)
    for x in (-0.80, -0.16, 0.48):                  # clips over the loom
        a = trunk - 0.02
        for q in range(8):
            t0 = a + 0.255 * q / 8
            P.beam("h_puck", _surf(x, t0, R + 0.009), _surf(x, t0 + 0.255 / 8, R + 0.009), 0.022, 0.0025)
    out = {"root": root, "acoustic": ac, "strain": sg, "cables": P.finish(name + "_cables", col, H, root), "loom": None}
    if rack_at is not None:
        c = Vector(loc)
        p0 = c + _surf(-1.04, trunk + 0.12, R + 0.016)
        p1 = Vector(rack_at)
        P = Parts()
        P.sphere("h_dark", p0, 0.030, 16)
        fl = 0.022
        pts = [p0, p0 + Vector((-0.02, 0.62, 0.03)), Vector((p0.x - 0.10, c.y + 1.12, fl)), Vector((p1.x + 0.25, p1.y + 0.18, fl)), Vector((p1.x, p1.y, fl)), p1]
        P.sweep("h_dark", fillet(pts, 0.28, 8), 0.020, 14)
        out["loom"] = P.finish(name + "_loom", col, H)
    return out


# ----------------------------------------------------------------------------- arrows


def _arrow_mesh(col, H):
    me = bpy.data.meshes.get("h_arrow")
    if me is None:
        o = e2f.lathe("arrow_tmp", [(-0.25, 0), (-0.25, 0.017), (-0.10, 0.017), (-0.10, 0.048), (0.0, 0.0)], 28, col, [H["h_arrow"]])
        me = o.data
        me.name = "h_arrow"
        bpy.data.objects.remove(o)
    return me


def arrow_at(a, tip_r):
    """Where to put arrow `a` so its tip stands tip_r from the center it points at."""
    return Vector(a["center"]) + Vector(a["dir"]) * tip_r


def arrow_to(a, tip_r):
    a.location = arrow_at(a, tip_r)


def build_arrows(name, col, H, center, dirs, tip_r, scale=1.0):
    """Red pressure arrows pointing at `center` from the unit directions `dirs`; each is 0.25 m long, origin at the tip."""
    out = []
    me = _arrow_mesh(col, H)
    for k, d in enumerate(dirs):
        d = Vector(d).normalized()
        a = _obj(f"{name}_{k}", me, col)
        a["center"], a["dir"] = tuple(center), tuple(d)
        a.rotation_euler = (-d).to_track_quat("X", "Z").to_euler()
        a.scale = (scale,) * 3
        arrow_to(a, tip_r)
        out.append(a)
    return out


# ----------------------------------------------------------------------------- the wall slice (pilot shot 27)


def build_slice(name, col, H, loc=(0, 0, AXIS_Z), cradle=True, arrows=True):
    C = Vector(loc)
    root = e2f.empty(name, loc, col)
    layers, bow = [], []
    for i in range(5):
        r0, r1 = R_IN + i * LAYER + 0.0003, R_IN + (i + 1) * LAYER - 0.0003
        prof = [(-SLICE_HALF, r0), (-SLICE_HALF, r1), (SLICE_HALF, r1), (SLICE_HALF, r0)]
        side = H["h_carbon2"] if i in (0, 4) else H["h_adhesive"]
        lay = e2f.lathe(f"{name}_layer_{i + 1}", prof, 360, col, [side, H["h_cut2"], H["h_adhesive"]], edge_mats=[1, 2 if i < 4 else 0, 1, 2 if i > 0 else 0])
        lay.parent = root
        layers.append(lay)
    for lay in layers[:2]:                          # the two inner layers bow inward at one place
        lay.shape_key_add(name="Basis")
        k = lay.shape_key_add(name="bow")
        for v, kd in zip(lay.data.vertices, k.data):
            th = math.atan2(v.co.y, v.co.z)
            g = math.exp(-(((th - BOW_AT) / BOW_SIGMA) ** 2))
            r2 = math.hypot(v.co.y, v.co.z) - 0.058 * g
            kd.co = (v.co.x, r2 * math.sin(th), r2 * math.cos(th))
        bow.append(k)
    rg = R_IN + 2 * LAYER
    gap = e2f.lathe(name + "_gap", [(-SLICE_HALF, rg - 0.00025), (-SLICE_HALF, rg + 0.00025), (SLICE_HALF, rg + 0.00025), (SLICE_HALF, rg - 0.00025)], 360, col, [H["h_gap"]])
    gap.parent = root
    out = {"root": root, "layers": layers, "bow": bow, "gap": gap, "arrows": [], "cradle": []}
    if cradle:
        out["cradle"] = saddle(name + "_cradle", col, H, loc, thickness=0.30)
    if arrows:
        dirs = [(0, math.sin(math.radians(a)), math.cos(math.radians(a))) for a in range(0, 360, 30) if not 110 < a < 250]
        out["arrows"] = build_arrows(name + "_arrow", col, H, C, dirs, R_OUT + 0.035)
    return out


# ----------------------------------------------------------------------------- holes


def _cut_holes(targets, blobs, slot, col):
    """Cut ellipsoids [(center, (rx, ry, rz), Matrix3 or None)] out of the target objects; the inside of the holes
    gets the targets' material slot `slot`. The result is baked into the meshes."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    unit = [v.co.copy() for v in bm.verts]
    tris = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    verts, faces = [], []
    for c, r, M in blobs:
        n0 = len(verts)
        m = Matrix.Translation(Vector(c)) @ (M.to_4x4() if M else Matrix.Identity(4)) @ Matrix.Diagonal((*r, 1.0))
        verts += [m @ v for v in unit]
        faces += [[n0 + i for i in f] for f in tris]
    me = bpy.data.meshes.new("cutter")
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("material_index", [slot] * len(faces))
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    for m in targets[0].data.materials:
        me.materials.append(m)
    cut = e2f.link(bpy.data.objects.new("cutter", me), col)
    for t in targets:
        mod = t.modifiers.new("holes", "BOOLEAN")
        mod.operation, mod.solver, mod.object = "DIFFERENCE", "MANIFOLD", cut
        mod.material_mode = "INDEX"
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    for t in targets:
        new = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
        t.modifiers.clear()
        n0 = len(t.data.polygons)
        t.data = new
        print("HOLES", t.name, n0, "->", len(new.polygons), "faces")
    bpy.data.objects.remove(cut)


def _scatter(rnd, n, make, gap=1.12, tries=60):
    """Up to n non-touching ellipsoids; make() returns (center, radii, matrix)."""
    out = []
    for _ in range(n * tries):
        if len(out) >= n:
            break
        b = make()
        rb = max(b[1])
        if all((Vector(b[0]) - Vector(q[0])).length > gap * (rb + max(q[1])) * 0.80 for q in out):
            out.append(b)
    return out


# ----------------------------------------------------------------------------- the laboratory sample of the wall


def _grid_bar(name, x0, x1, z0, z1, col, mats, nx=1):
    """A long bar with nx steps along X. Material slots: 0 sawn faces, 1 top, 2 bottom, 3 inside of holes."""
    bm = bmesh.new()
    d = SAMPLE_D / 2
    rows = [[bm.verts.new((x0 + (x1 - x0) * k / nx, y, z)) for y, z in ((-d, z0), (-d, z1), (d, z1), (d, z0))] for k in range(nx + 1)]
    for a, b in zip(rows, rows[1:]):
        for i, m in enumerate((0, 1, 0, 2)):
            j = (i + 1) % 4
            bm.faces.new((a[i], a[j], b[j], b[i])).material_index = m
    bm.faces.new(rows[0]).material_index = 0
    bm.faces.new(list(reversed(rows[-1]))).material_index = 0
    return e2f._finish(name, bm, col, 0, 0.0, mats)


def _store_rest(o):
    a = o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", [c for v in o.data.vertices for c in v.co])


def _bend(x):
    s = min(1.0, max(0.0, (x - 0.115) / (SAMPLE_X1 - 0.115)))
    return s * s * (3 - 2 * s)


def _open_key(o, down=0.0, up=0.0, only_top=False):
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="open")
    zs = [v.co.z for v in o.data.vertices]
    mid = (min(zs) + max(zs)) / 2
    for v, kd in zip(o.data.vertices, k.data):
        g = _bend(min(v.co.x, SAMPLE_X1))
        dz = (up - down) * g
        if only_top and v.co.z < mid:
            dz = 0.0
        kd.co = (v.co.x, v.co.y, v.co.z + dz)
    return k


def open_joints(S, v):
    """Open the two glue joints at the block's +X end (0 closed .. 1 = 6 mm)."""
    for k in S["open"]:
        k.value = v


def build_sample(name, col, H, loc, defects=ALL_DEFECTS, stand=True, stand_h=0.10, gap=0.0065):
    rnd = random.Random(15)
    root = e2f.empty(name, loc, col)
    pitch = S_LAY + S_FILM
    mats = [H["h_block"], H["h_blocktop"], H["h_adhesive"], H["h_hole"]]
    layers, films = [], []
    for i in range(5):
        m = list(mats)
        m[1] = H["h_blocktop"] if i == 4 else H["h_rub"] if i == 0 else H["h_adhesive"]
        m[2] = H["h_blocktop"] if i == 0 else H["h_adhesive"]
        x1 = SAMPLE_X1 + (TONGUE if i == 0 else 0.0)
        layers.append(_grid_bar(f"{name}_layer_{i + 1}", SAMPLE_X0, x1, i * pitch + 0.0001, i * pitch + S_LAY - 0.0001, col, m, 100))
        if i < 4:
            films.append(_grid_bar(f"{name}_film_{i + 1}", SAMPLE_X0, SAMPLE_X1, i * pitch + S_LAY, (i + 1) * pitch, col, [H["h_blockfilm"]] * 3 + [H["h_hole"]], 100))
    face = -SAMPLE_D / 2
    if "voids" in defects:
        zf = 2 * pitch - S_FILM / 2
        x, blobs = X_VOIDS - 0.062, []
        while x < X_VOIDS + 0.062:
            rx = rnd.uniform(0.0014, 0.0050)
            x += rx
            blobs.append(((x, face + rnd.uniform(-0.0008, 0.0012), zf + rnd.uniform(-0.0004, 0.0004)), (rx, rnd.uniform(0.003, 0.006), min(rx * 0.75, rnd.uniform(0.0014, 0.0030))), None))
            x += rx + rnd.uniform(0.0008, 0.0050)
        _cut_holes([layers[1], films[1], layers[2]], blobs, 3, col)
    if "pores" in defects:
        z0 = 2 * pitch

        def pore():
            r = rnd.choice((0.0003, 0.0004, 0.0006, 0.0006, 0.0010))
            q = rnd.gauss(0, 0.026)
            return ((X_PORES + q, face + rnd.uniform(-0.0003, 0.0004), z0 + rnd.uniform(0.0035, S_LAY - 0.0035)), (r * rnd.uniform(1.0, 2.2), r * 1.5, r), None)
        _cut_holes([layers[2]], _scatter(rnd, 170, pore, 1.15), 3, col)
    for o in layers + films:
        o.parent = root
        _store_rest(o)
    val(H["h_block"], "wrinkle").default_value = float("wrinkles" in defects)
    val(H["h_blocktop"], "ground").default_value = float("wrinkles" in defects)
    val(H["h_rub"], "rub").default_value = float("rub" in defects)
    keys = [_open_key(layers[0], down=gap), _open_key(layers[3], up=gap), _open_key(films[3], up=gap), _open_key(layers[4], up=gap)]
    # water or ice in the gap between layers 3 and 4: a wedge that is flat while the joint is closed
    z = 3 * pitch
    ice = _grid_bar(name + "_ice", 0.13, SAMPLE_X1 - 0.004, z + 0.00005, z + 0.00015, col, [H["h_ice"]] * 3, 40)
    for v in ice.data.vertices:
        v.co.y *= 0.985
    ice.parent = root
    _store_rest(ice)
    keys.append(_open_key(ice, up=gap - 0.0003, only_top=True))
    ice.hide_render = ice.hide_viewport = True
    out = {"root": root, "layers": layers, "films": films, "open": keys, "ice": ice, "stand": None}
    open_joints(out, 1.0 if "joints" in defects else 0.0)
    if stand:
        P = Parts()
        b = -stand_h
        P.box("h_stand", (0.46, 0.20, 0.014), (-0.10, 0, b + 0.007))
        for x in (-0.24, 0.04):
            P.box("h_stand", (0.030, 0.13, stand_h - 0.020), (x, 0, b + 0.012 + (stand_h - 0.020) / 2))
            P.box("h_pad", (0.034, 0.134, 0.008), (x, 0, -0.0042))
            for s in (-1, 1):
                P.cyl("h_steel", (x + s * 0.025, 0.080, b + 0.014), (x + s * 0.025, 0.080, b + 0.022), 0.007, 6)
        out["stand"] = P.finish(name + "_stand", col, H, root, bevel={"h_stand": 0.0015})
    L = Vector(loc)
    out["spots"] = {
        "voids": L + Vector((X_VOIDS, face, 2 * pitch)), "pores": L + Vector((X_PORES, face, 2.5 * pitch)),
        "wrinkles": L + Vector((X_WRINKLE, face, 4.6 * pitch)), "joints": L + Vector((0.255, face, 2.0 * pitch)),
        "rub": L + Vector((SAMPLE_X1 + TONGUE * 0.45, -0.02, S_LAY - gap)), "gap34": L + Vector((0.27, face, 3 * pitch + gap / 2)),
    }
    return out


# ----------------------------------------------------------------------------- the sawn-off end ring


def build_swiss(name, col, H, loc, yaw=-90.0, cradle_top=None, half=0.055):
    """See the module docstring. cradle_top = height of the bench it stands on (adds two small blocks under it)."""
    rnd = random.Random(39)
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, math.radians(yaw))
    ring = e2f.lathe(name + "_ring", [(-half, R_IN), (-half, R_OUT), (half, R_OUT), (half, R_IN)], 256, col, [H["h_carbon2"], H["h_cut2"], H["h_hole"]], edge_mats=[1, 0, 1, 0])
    blobs = []
    for j in range(1, 5):
        r = R_IN + j * LAYER
        t = rnd.uniform(0, 0.05)
        while t < 2 * PI - 0.02:
            big = rnd.random() < 0.35
            a = rnd.uniform(0.008, 0.017) if big else rnd.uniform(0.003, 0.008)
            rr = min(a * rnd.uniform(0.45, 0.8), 0.0085)
            t += a / r
            M = Matrix.Rotation(-t, 3, "X")          # local y = around the ring, local z = outward
            blobs.append(((half, r * math.sin(t), r * math.cos(t)), (rnd.uniform(0.008, 0.02), a, rr), M))
            t += (a + rnd.uniform(0.004, 0.040)) / r
    _cut_holes([ring], blobs, 2, col)
    for p in ring.data.polygons:
        p.use_smooth = True
    ring.data.set_sharp_from_angle(angle=math.radians(40))
    ring.parent = root
    out = {"root": root, "ring": ring, "cradle": []}
    if cradle_top is not None:
        c = Vector((0, 0, 0))
        # a low saddle in the ring's own frame, standing on the bench
        parts = saddle(name + "_cradle", col, H, c, thickness=0.16, w=0.30, floor=cradle_top - loc[2])
        for o in parts:
            o.parent = root
        out["cradle"] = parts
    R = root.rotation_euler.to_matrix()
    out["spots"] = {a: Vector(loc) + R @ Vector((half, 0.775 * math.sin(math.radians(a)), 0.775 * math.cos(math.radians(a)))) for a in (-90, -45, 0, 45, 90)}
    return out


# ----------------------------------------------------------------------------- the usual answer: a sphere


def sphere_dirs(n=26):
    g = PI * (3 - math.sqrt(5))
    out = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        out.append((r * math.cos(g * i), r * math.sin(g * i), z))
    return out


def build_sphere(name, col, H, loc=(0, 0, 1.40), az=40.0, stand=True, arrows=0):
    root = e2f.empty(name, loc, col)
    root.rotation_euler = (0, 0, -math.radians(az))
    R, Ri, w = SPHERE_R, SPHERE_R - 0.06, 0.20
    a0, a1 = math.asin(w / R), math.asin(w / Ri)
    n = 64
    prof = [(R * math.cos(a0 + (PI - a0) * k / n), R * math.sin(a0 + (PI - a0) * k / n) if k < n else 0.0) for k in range(n + 1)]
    prof += [(Ri * math.cos(a1 + (PI - a1) * k / n), Ri * math.sin(a1 + (PI - a1) * k / n) if k < n else 0.0) for k in range(n, -1, -1)]
    s = _put(e2f.lathe(name + "_shell", prof, 192, col, [H["h_ti"]], smooth_angle=30), root)
    band = _put(e2f.lathe(name + "_weld", [(-0.012, R - 0.01), (-0.010, R + 0.0022), (0.010, R + 0.0022), (0.012, R - 0.01)], 192, col, [H["h_weld"]]), root)
    trim = _window(name + "_window", col, H, R * math.cos(a0), root, r=0.86)
    out = {"root": root, "sphere": s, "band": band, "trim": trim, "arrows": []}
    if stand:
        c = Vector(loc)
        P = Parts()
        dz = -0.68
        rr = math.sqrt(R * R - dz * dz)
        t = 0.028
        P.torus("h_cradle", c + Vector((0, 0, dz - t * 0.72 - 0.004)), (0, 0, 1), rr + t * 0.70, t, 72, 14)
        for k in range(4):
            a = PI / 4 + k * PI / 2
            u = Vector((math.cos(a), math.sin(a), 0))
            top = Vector((c.x, c.y, c.z + dz - 0.03)) + u * (rr + 0.03)
            foot = Vector((c.x, c.y, 0.03)) + u * (rr + 0.17)
            P.beam("h_cradle", top, foot, 0.07, 0.07)
            P.box("h_cradle", (0.20, 0.20, 0.03), (foot.x, foot.y, 0.015), rot=(0, 0, a))
        for k in range(4):
            a, b = PI / 4 + k * PI / 2, PI / 4 + (k + 1) * PI / 2
            rm = rr + 0.135
            P.beam("h_cradle", (c.x + rm * math.cos(a), c.y + rm * math.sin(a), 0.20), (c.x + rm * math.cos(b), c.y + rm * math.sin(b), 0.20), 0.05, 0.05)
        out["stand"] = P.finish(name + "_stand", col, H, bevel={"h_cradle": 0.004})
    if arrows:
        out["arrows"] = build_arrows(name + "_arrow", col, H, loc, [d for d in sphere_dirs(arrows) if d[2] > -0.62], R + 0.05)
    return out


# ----------------------------------------------------------------------------- carbon tube and prepreg roll


def build_tube(name, col, H, loc=(0, 0, 0), length=0.95, r=0.30, wall=0.05):
    L = Vector(loc)
    P = Parts()
    P.lathe("h_white", [(0, 0), (0, 0.36), (0.05, 0.36), (0.07, 0.33), (TURN_Z - 0.10, 0.33), (TURN_Z - 0.10, 0)], L, (0, 0, 1), 72)
    P.lathe("h_dark", [(TURN_Z - 0.10, 0), (TURN_Z - 0.10, 0.31), (TURN_Z - 0.05, 0.31), (TURN_Z - 0.05, 0)], L, (0, 0, 1), 72)
    P.finish(name + "_base", col, H, bevel={"h_white": 0.004})
    root = e2f.empty(name, loc, col)
    rotor = _put(e2f.empty(name + "_rotor", (0, 0, TURN_Z), col), root)
    P = Parts()
    P.lathe("h_stand", [(-0.045, 0), (-0.045, 0.45), (-0.010, 0.45), (0.0, 0.442), (0.0, 0)], (0, 0, 0), (0, 0, 1), 96)
    for k in range(24):
        a = 2 * PI * k / 24
        P.cyl("h_dark", (0.42 * math.cos(a), 0.42 * math.sin(a), -0.002), (0.42 * math.cos(a), 0.42 * math.sin(a), 0.0015), 0.007, 12)
    for k in range(3):                              # three small jaws hold the tube
        a = 2 * PI * k / 3 + 0.5
        P.box("h_steel", (0.07, 0.035, 0.035), ((r + 0.036) * math.cos(a), (r + 0.036) * math.sin(a), 0.018), rot=(0, 0, a))
    P.finish(name + "_table", col, H, rotor, bevel={"h_steel": 0.003})
    t = e2f.lathe(name + "_tube", [(0, r - wall), (0, r), (length, r), (length, r - wall)], 192, col, [H["h_carbon2"], H["h_tubecut"] if "h_tubecut" in H else _tubecut(H, r, wall)], edge_mats=[1, 0, 1, 0], bevel=0.002)
    t.rotation_euler = (0, -PI / 2, 0)
    _put(t, rotor, (0, 0, 0.0005))
    return {"root": root, "rotor": rotor, "tube": t}


def _tubecut(H, r, wall):
    H["h_tubecut"] = e2f.mat_cutface("h_tubecut", r - wall, wall / 2)
    return H["h_tubecut"]


def build_prepreg(name, col, H, loc=(0, 0, 0), R=0.25, W=0.30, unspool=1.0):
    """The roll's axle runs along Y, 0.31 m above `loc`; the tape leaves the bottom of the roll toward -X."""
    root = e2f.empty(name, loc, col)
    zc = R + 0.06
    P = Parts()
    for s in (-1, 1):
        y = s * (W / 2 + 0.05)
        P.beam("h_white", (-0.16, y, 0.02), (0, y, zc), 0.045, 0.022)
        P.beam("h_white", (0.16, y, 0.02), (0, y, zc), 0.045, 0.022)
        P.box("h_white", (0.42, 0.05, 0.02), (0, y, 0.010))
        P.cyl("h_bright", (0, y - 0.022, zc), (0, y + 0.022, zc), 0.034, 24)
    P.cyl("h_bright", (0, -W / 2 - 0.08, zc), (0, W / 2 + 0.08, zc), 0.016, 20)
    P.finish(name + "_stand", col, H, root, bevel={"h_white": 0.002})
    roll = _put(e2f.empty(name + "_roll", (0, 0, zc), col), root)
    P = Parts()
    y0 = (0, -W / 2, 0)
    P.lathe("h_core", [(-0.012, 0.045), (-0.012, 0.062), (W + 0.012, 0.062), (W + 0.012, 0.045)], y0, (0, 1, 0), 64)
    P.lathe("h_dark", [(0.02, 0.012), (0.02, 0.046), (0.035, 0.046), (0.035, 0.012)], y0, (0, 1, 0), 40)
    P.lathe("h_dark", [(W - 0.035, 0.012), (W - 0.035, 0.046), (W - 0.02, 0.046), (W - 0.02, 0.012)], y0, (0, 1, 0), 40)
    for a, b in ((0.0, 0.0008), (W - 0.0008, W)):
        P.lathe("h_rollside", [(a, 0.0615), (a, R - 0.0006), (b, R - 0.0006), (b, 0.0615)], y0, (0, 1, 0), 128)
    P.lathe("h_rollskin", [(0.0004, 0.10), (0.0004, R), (W - 0.0004, R), (W - 0.0004, 0.10)], y0, (0, 1, 0), 160)
    if "h_rollskin" not in H:
        # fibers run around the roll: fine lines across its width
        mat, nd, bsdf = e2f.material("h_rollskin", **{"Coat Weight": 0.35, "Coat Roughness": 0.25})
        x, y, z = _xyz(nd, e2f.object_coords(nd))
        ang = nd.math("ARCTAN2", x, z)
        fib = nd.noise(1.0, 3.0, 0.6, _vec(nd, nd.math("MULTIPLY", ang, 1.2), nd.math("MULTIPLY", y, 1300.0)))
        nd.set(bsdf, "Base Color", nd.mix(fib, e2f.gray(0.010), e2f.gray(0.040)))
        nd.set(bsdf, "Roughness", nd.math("ADD", 0.30, nd.math("MULTIPLY", fib, 0.2)))
        H["h_rollskin"] = mat
    P.finish(name + "_rollparts", col, H, roll)
    # the tape: down from the roll's underside, then flat on the bench
    bm = bmesh.new()
    path = [(0.0, zc - R + 0.0004)]
    for k in range(1, 15):
        t = k / 14
        path.append((-0.42 * t, (zc - R + 0.0004) * (1 - t * t * (3 - 2 * t)) + 0.0022))
    path.append((-1.45, 0.0022))
    rows = [[bm.verts.new((x, y, z + dz)) for y, dz in ((-W / 2, 0), (W / 2, 0), (W / 2, -0.0009), (-W / 2, -0.0009))] for x, z in path]
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    tape = _put(e2f._finish(name + "_tape", bm, col, 40, 0.0, [H["h_ud"]]), root)
    tape.scale.x = max(unspool, 0.001)
    return {"root": root, "roll": roll, "tape": tape}
