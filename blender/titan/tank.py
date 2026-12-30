"""Titan (video 15, photoreal remake): set TABLE. The water column (it replaces every flat depth diagram) on New
Glenn's bright model table, which is used unchanged, plus all of Titan's table models (tank_models.py, re-exported
here, so a chapter needs only `import tank`; its docstring lists those functions).

Build one state and render its views (desktop, Git Bash):
  "$B" -b --factory-startup -P blender/titan/tank.py -- out/titan/r3d/sets/tank_column.blend --state COLUMN
  "$B" -b -t 5 out/titan/r3d/sets/tank_column.blend -P blender/render.py -- --out out/titan/r3d/sets/tank_column --frames 0,1 --scale 50 --samples 32 --overwrite
States and their views (frame 0, 1, ...) are in STATES / VIEWS at the end of this file.

In a chapter file:
    import table, tank
    table.build_table(**tank.ROOM)          # the bright room as this set lights it (any build_table call also works)
    C = tank.column(col)                    # the water column at tank.COLUMN_AT
    tank.set_sub(C, 3300, frame=120)        # the little sub at 3,300 m (its line follows)
    tank.set_outline(C, 1.0, frame=200)     # solid sub cross-fades to the glowing wire outline (and its lamp goes out)
    mk = tank.marker(col, C, 2800, "MODEL 1: WRINKLED\\nFAILED AT 2,800 m")
    tank.set_marker(C, mk, 2500, frame=90)
    cam = table.camera("cam", *tank.view("marker", 2800))     # target, az, dist, height, lens, fstop
Sizes (world meters, table top z = 0; heights are unchanged if the column is moved in x/y):
    water surface (0 m) z = 1.100, sea floor (3,840 m) z = 0.200, z_of(d) = 1.100 - d * 0.9 / 3840
    (4,200 m -> 0.116, 4,500 m -> 0.045). The column: 0.18 m square, rim top 1.155, center at COLUMN_AT (0, 0.05);
    front face y = -0.040. The depth rule: center x = -0.170, y = -0.040, 0.085 wide, z 0.02..1.145.
    Marker tags hang left of the rule (x about -0.25 to -0.42); brackets stand right of the column (x = +0.135).
    The sub's line is at x = +0.040, y = +0.020; dive tracks at y = -0.019; the bow model on the floor, bow toward the camera and right.
    The sub stops 72 mm above the floor (over the bow) however deep it is sent; z_of and the markers are exact.

column(col, loc=COLUMN_AT, name="tank", plate_text=None) -> dict C
    C["root"] (move the whole column with it), C["sub"] (the mini_sub dict; C["sub"]["root"]), C["line"],
    C["ship"] (root), C["bow"] (root), C["rule"] (root), C["message"] (dict root, slip; built hidden), C["ring"]
    (object) and C["ring_mat"], C["col"]. The sub starts at 0 m. Sets cycles.transparent_max_bounces to 24.
z_of(depth_m) -> world z.
set_sub(C, depth_m, frame=None): the sub and its line. Clamped just under the ship and 72 mm above the floor (over
    the bow model): anything deeper than about 3,530 m shows at that height. Likewise set_message stops 40 mm above.
set_outline(C, t, frame=None): 0 = solid sub, 1 = outline only (lamp fades with the solid).
set_lamp(C, level, frame=None): the sub's lamp, 0..1.
set_ring(C, alpha, size=1.0, frame=None): one thin glowing ring round the sub ("a bang"); starts at alpha 0.
message(C, text=None) -> dict: (re)labels the paper slip; show it with seq.visible(C["message"]["root"], a, b).
set_message(C, depth_m, frame=None): the slip's height on the line (3,400 m up to 0 m).
marker(col, C, depth_m, text, icon=None, color="white_paper", line=True, w=0.17, name=None) -> dict
    A brass slider on the rule with a paper tag to the left ("\\n" for two lines; icon "cert" or "stop" adds a
    rosette or a STOP sign left of the tag; line=True draws a thin brass line across the column at that depth).
    dict(root, tag, line). Hide or pop with seq.visible / seq.pop on root.
set_marker(C, mk, depth_m, frame=None): slides it.
bracket(col, C, d1, d2, text=None, w=0.19, name="bracket") -> dict(root, bar, tag): right of the column.
track(col, C, depth_m, x=0.0, dashed=False, color=None, name=None) -> dict: one thin thread from the surface to a
    depth with a bead at its end; x is relative to the column's center (-0.075..0.075). Starts fully drawn.
set_track(t, grow=None, alpha=None, frame=None): grow 0..1 of its depth; alpha fades it.
tracks_13(col, C) -> [13 tracks to 3,840 m];  tracks_4(col, C) -> [4 tracks to about 10 m].
view(name, depth=0) -> (target, az, dist, height, lens, fstop) for table.camera: "full", "full34", "top",
    "bottom", "marker", "bracket" (depth = middle), "sub", "upper" (0..1,900 m), "lower" (1,900 m..floor and below).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402
import tank_models as tkm  # noqa: E402
from tank_models import *  # noqa: E402,F401,F403
from tank_models import P, M, root, bx, val_mat, set_val, vcyl, pm, card, _key  # noqa: E402

rad = math.radians

COLUMN_AT = (0.0, 0.05, 0.0)
SURFACE_Z, FLOOR_Z = 1.100, 0.200
K = (SURFACE_Z - FLOOR_Z) / 3840.0
HW, HI, TOP_Z = 0.090, 0.085, 1.155          # outer half width, water half width, rim top
RULE_X, RULE_Y, RULE_W = -0.170, -0.090, 0.085     # relative to the column's center
SUB_X, SUB_Y, SUB_SIZE = 0.040, -0.030, 1.15
TRACK_Y = -0.069
ROOM = dict(lamp=False, key=16.0, key_from=(-1.7, -2.0, 1.9), key_aim=(0.0, 0.0, 0.45), rim=2.0, rim_aim=(0, 0.05, 0.6), front=False, back=("jars", "cup", "books", "rolls"))


def z_of(depth_m):
    return SURFACE_Z - depth_m * K


# ----------------------------------------------------------------------------- materials of the column


def mat_water(name="tk_water"):
    """Water without refraction (so depths line up with the rule, and it stays cheap): the near face is a tinted
    see-through skin with the room's reflections, the far face carries the water's body color, thin and pale at the
    top, almost opaque and near black at the bottom. Object Z is the height in the column."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    t = nd.math("DIVIDE", nd.math("SUBTRACT", sep.outputs["Z"], FLOOR_Z), SURFACE_Z - FLOOR_Z, clamp=True)
    geo = nd.new("ShaderNodeNewGeometry")
    # far side: body color
    body = nd.ramp(t, [(0.0, e2f.rgba(0.0015, 0.004, 0.010)), (0.22, e2f.rgba(0.002, 0.010, 0.030)), (0.45, e2f.rgba(0.004, 0.035, 0.100)),
                       (0.68, e2f.rgba(0.018, 0.130, 0.270)), (0.86, e2f.rgba(0.085, 0.330, 0.500)), (1.0, e2f.rgba(0.230, 0.560, 0.700))])
    opac = nd.ramp(t, [(0.0, e2f.gray(0.985)), (0.40, e2f.gray(0.955)), (0.70, e2f.gray(0.86)), (1.0, e2f.gray(0.62))])
    edge = nd.math("ABSOLUTE", sep.outputs["X"])
    shade = nd.ramp(nd.math("DIVIDE", edge, HI), [(0.45, e2f.gray(1.0)), (1.0, e2f.gray(0.55))])
    body = nd.new("ShaderNodeVectorMath", operation="MULTIPLY") if False else body
    mul = nd.new("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    nd.set(mul, "Factor", 1.0)
    nd.set(mul, "A", body)
    nd.set(mul, "B", shade)
    em = nd.new("ShaderNodeEmission", inputs={"Strength": 1.0})
    nd.set(em, "Color", mul.outputs["Result"])
    tr_far = nd.new("ShaderNodeBsdfTransparent")
    far = nd.new("ShaderNodeMixShader")
    nd.set(far, 0, opac)
    nd.l.new(tr_far.outputs[0], far.inputs[1])
    nd.l.new(em.outputs[0], far.inputs[2])
    # near side: tint and reflections
    tint = nd.ramp(t, [(0.0, e2f.rgba(0.62, 0.76, 0.90)), (0.55, e2f.rgba(0.70, 0.86, 0.95)), (1.0, e2f.rgba(0.84, 0.97, 1.0))])
    tr_near = nd.new("ShaderNodeBsdfTransparent")
    nd.set(tr_near, "Color", tint)
    gl = nd.new("ShaderNodeBsdfGlossy", inputs={"Roughness": 0.02})
    nd.set(gl, "Color", e2f.gray(0.9))
    fres = nd.new("ShaderNodeFresnel", inputs={"IOR": 1.45})
    near = nd.new("ShaderNodeMixShader")
    nd.set(near, 0, fres.outputs[0])
    nd.l.new(tr_near.outputs[0], near.inputs[1])
    nd.l.new(gl.outputs[0], near.inputs[2])
    both = nd.new("ShaderNodeMixShader")
    nd.set(both, 0, geo.outputs["Backfacing"])
    nd.l.new(near.outputs[0], both.inputs[1])
    nd.l.new(far.outputs[0], both.inputs[2])
    nd.l.new(both.outputs[0], out.inputs["Surface"])
    return mat


def mat_film(name, tint, ior, extra=0.0, ripple=0.0):
    """A thin clear skin (acrylic above the water, the water's surface): see-through with reflections."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = e2f.Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    tr = nd.new("ShaderNodeBsdfTransparent", inputs={"Color": e2f.rgba(*tint)})
    gl = nd.new("ShaderNodeBsdfGlossy", inputs={"Roughness": 0.03, "Color": e2f.gray(0.9)})
    fres = nd.new("ShaderNodeFresnel", inputs={"IOR": ior})
    if ripple:
        h = nd.noise(55.0, 2.0, 0.5, e2f.object_coords(nd))
        normal = nd.bump(h, strength=ripple, distance=0.006)
        nd.l.new(normal, gl.inputs["Normal"])
        nd.l.new(normal, fres.inputs["Normal"])
    mix = nd.new("ShaderNodeMixShader")
    nd.set(mix, 0, nd.math("ADD", fres.outputs[0], extra, clamp=True))
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(gl.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def _mesh(name, verts, faces, col, mat, parent):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    me.update()
    return P(e2f.link(bpy.data.objects.new(name, me), col), parent)


def _walls(name, h, z0, z1, col, mat, parent):
    v = [(sx * h, sy * h, z) for z in (z0, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
    return v, f


# ----------------------------------------------------------------------------- the bow and the ship


def bow_model(col, parent, name="bow"):
    """The forward part of a great liner, intact and upright: plumb stem, forecastle, well deck, foremast. About
    125 mm long, bow toward +X, origin under the keel at the middle."""
    r = root(name, (0, 0, 0), 0.0, col, parent)
    low = pm("bow_low", (0.14, 0.075, 0.055), 0.6, emission=0.04)
    hullm = pm("bow_hull", (0.26, 0.245, 0.225), 0.55, emission=0.05)
    deck = pm("bow_deck", (0.34, 0.25, 0.15), 0.6, emission=0.04)
    white = pm("bow_white", (0.55, 0.54, 0.50), 0.5, emission=0.05)
    dark = pm("bow_dark", (0.05, 0.05, 0.055), 0.5)
    x0, x1, B = -0.062, 0.064, 0.0165

    def beam(x):
        u = (x - 0.000) / (x1 - 0.000)
        return B if u <= 0 else B * max(0.0, 1.0 - u ** 1.9)

    def sheer(x):
        return 0.027 + 0.006 * max(0.0, x / x1) ** 2

    xs = [x0 + (x1 - x0) * i / 40 for i in range(41)]
    levels = [(0.0, 0.0), (0.66, 0.0006), (0.92, 0.0045), (1.0, 0.010), (1.0, None)]   # (beam fraction, height)
    n = len(levels)
    verts, faces = [], []
    for x in xs:
        b = beam(x)
        for side in (-1, 1):
            for fr, z in levels:
                verts.append((x, side * b * fr, sheer(x) if z is None else z))
    for i in range(len(xs) - 1):
        for s in (0, 1):
            for k in range(n - 1):
                a = i * 2 * n + s * n + k
                c = a + 2 * n
                q = (a, c, c + 1, a + 1) if s == 0 else (a, a + 1, c + 1, c)
                faces.append((q, 0 if k < 3 else 1))
        a = i * 2 * n
        c = a + 2 * n
        faces.append(((a + n - 1, c + n - 1, c + 2 * n - 1, a + 2 * n - 1), 2))   # deck
        faces.append(((a, a + n, c + n, c), 0))                                   # keel
    faces.append((tuple([k for k in range(n)][::-1] + [n + k for k in range(n)]), 1))   # the after end
    me = bpy.data.meshes.new(name + "_hull")
    me.from_pydata(verts, [], [f for f, _ in faces])
    for mm in (low, hullm, deck):
        me.materials.append(mm)
    me.polygons.foreach_set("material_index", [k for _, k in faces])
    me.update()
    P(e2f.link(bpy.data.objects.new(name + "_hull", me), col), r)
    # forecastle: a raised deck at the bow
    xf = [0.024 + (x1 - 0.0015 - 0.024) * i / 14 for i in range(15)]
    outline = [(x, -beam(x) * 0.98) for x in xf] + [(x, beam(x) * 0.98) for x in reversed(xf)]
    tm.slab(name + "_fc", outline, sheer(0.03) - 0.001, sheer(0.045) + 0.0050, col, hullm, 0.0, r)
    tm.slab(name + "_fcdeck", [(x, y * 0.93) for x, y in outline], sheer(0.045) + 0.0050, sheer(0.045) + 0.0057, col, deck, 0.0, r)
    zf = sheer(0.045) + 0.0057
    for side in (-1, 1):   # rails along the deck edges
        pts = [(x, side * beam(x) * 0.97, sheer(x) + 0.0032) for x in xs[:28]]
        tm.wire(f"{name}_rail{side}", pts, 0.00035, col, white, r, smooth=False)
        for x in xs[:28:3]:
            tm.rod(f"{name}_st{side}{x:.3f}", (x, side * beam(x) * 0.97, sheer(x)), (x, side * beam(x) * 0.97, sheer(x) + 0.0033), 0.0003, col, white, r, 5)
        tm.wire(f"{name}_frail{side}", [(x, side * beam(x) * 0.93, zf + 0.0028) for x in xf], 0.00035, col, white, r, smooth=False)
        for x in (-0.050, -0.040, -0.030, -0.020, -0.010, 0.000, 0.010, 0.020, 0.030, 0.040):   # portholes
            tm.ball(f"{name}_port{side}{x:.3f}", 0.00085, (x, side * beam(x) * 1.0, 0.019), col, dark, 8, r)
        tm.rod(f"{name}_anchor{side}", (0.052, side * (beam(0.052) + 0.0006), 0.022), (0.052, side * (beam(0.052) + 0.0006), 0.015), 0.0008, col, dark, r, 6)
        tm.rod(f"{name}_fluke{side}", (0.049, side * (beam(0.052) + 0.0008), 0.0155), (0.055, side * (beam(0.055) + 0.0008), 0.0155), 0.0008, col, dark, r, 6)
    # superstructure's forward face at the after end, with the bridge on top
    bx(name + "_house", (0.022, 0.029, 0.010), (-0.051, 0, 0.032), col, white, r, 0.0008)
    bx(name + "_bridge", (0.012, 0.034, 0.005), (-0.047, 0, 0.0395), col, white, r, 0.0006)
    for k in range(9):
        bx(f"{name}_bwin{k}", (0.0005, 0.0022, 0.0022), (-0.0408, -0.0132 + k * 0.0033, 0.0398), col, dark, r, 0.0)
        bx(f"{name}_hwin{k}", (0.0005, 0.0020, 0.0028), (-0.0398, -0.0120 + k * 0.0030, 0.0325), col, dark, r, 0.0)
    for x, s in ((-0.022, 0.012), (0.002, 0.010)):   # cargo hatches
        bx(f"{name}_hatch{x}", (s, s * 1.1, 0.0022), (x, 0, 0.0282), col, dark, r, 0.0004)
    for x, y in ((-0.008, 0.008), (-0.008, -0.008), (0.042, 0.004), (0.042, -0.004)):
        tm.cyl(f"{name}_winch{x}{y}", 0.0016, sheer(x), (zf if x > 0.03 else sheer(x)) + 0.0022, col, dark, loc=(x, y, 0), parent=r, seg=10)
    # foremast with crow's nest and stays
    mx, top = 0.014, 0.092
    tm.rod(name + "_mast", (mx, 0, 0.027), (mx - 0.004, 0, top), 0.0012, col, white, r, 8)
    tm.cyl(name + "_nest", 0.0028, 0.062, 0.067, col, white, loc=(mx - 0.0024, 0, 0), parent=r, seg=14)
    tm.rod(name + "_yard", (mx - 0.0032, -0.008, 0.078), (mx - 0.0032, 0.008, 0.078), 0.0006, col, white, r, 6)
    tm.rod(name + "_stay_f", (mx - 0.0038, 0, top - 0.002), (x1 - 0.003, 0, zf + 0.001), 0.00028, col, white, r, 5)
    for side in (-1, 1):
        tm.rod(f"{name}_shroud{side}", (mx - 0.0034, 0, 0.082), (mx - 0.010, side * 0.0155, 0.028), 0.00026, col, white, r, 5)
    tm.cyl(name + "_vent", 0.0022, 0.027, 0.036, col, white, loc=(-0.034, 0.008, 0), parent=r, seg=12)
    tm.cyl(name + "_vent2", 0.0022, 0.027, 0.036, col, white, loc=(-0.034, -0.008, 0), parent=r, seg=12)
    return r


# ----------------------------------------------------------------------------- the column


def column(col, loc=COLUMN_AT, parent=None, name="tank", plate_text=None):
    m = M()
    sc = bpy.context.scene
    sc.cycles.transparent_max_bounces = max(sc.cycles.transparent_max_bounces, 24)
    sc.cycles.max_bounces = max(sc.cycles.max_bounces, 8)
    r = root(name, loc, 0.0, col, parent)
    z_bot = FLOOR_Z - 0.008
    # the machined base
    satin = pm("base_satin", (0.42, 0.43, 0.44), 0.34, 1.0)
    bx(name + "_plinth", (0.275, 0.262, 0.028), (0, 0, 0.014), col, m["dark_steel"], r, 0.005)
    bx(name + "_base", (0.212, 0.212, z_bot - 0.050), (0, 0, 0.028 + (z_bot - 0.050) / 2), col, satin, r, 0.012)
    bx(name + "_collar", (0.198, 0.198, 0.022), (0, 0, z_bot - 0.011), col, m["brass"], r, 0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tm.cyl(f"{name}_screw{sx}{sy}", 0.007, 0.028, 0.033, col, m["steel"], loc=(sx * 0.118, sy * 0.112, 0), parent=r, seg=20)
    if plate_text:
        tm.brass_plate(col, plate_text, (0, -0.107, 0.095), 0.14, 0.036, 0.0, 0.0, r, name + "_plate", screws=True)
    # water: walls and bottom (one shader for near and far side), the surface, the meniscus
    water = mat_water()
    v, f = _walls(name, HI, z_bot, SURFACE_Z, col, water, r)
    f.append((3, 2, 1, 0))
    w = _mesh(name + "_water", v, f, col, water, r)
    w.visible_shadow = False
    surf = _mesh(name + "_surface", [(-HI, -HI, SURFACE_Z), (HI, -HI, SURFACE_Z), (HI, HI, SURFACE_Z), (-HI, HI, SURFACE_Z)], [(0, 1, 2, 3)], col,
                 mat_film("tk_surface", (0.72, 0.90, 0.97), 1.45, 0.10, 0.45), r)
    surf.visible_shadow = False
    men = pm("meniscus", (0.62, 0.84, 0.92), 0.2, emission=0.75)
    q = HI - 0.0009
    mn = tm.wire(name + "_meniscus", [(-q, -q, SURFACE_Z + 0.0006), (q, -q, SURFACE_Z + 0.0006), (q, q, SURFACE_Z + 0.0006), (-q, q, SURFACE_Z + 0.0006), (-q, -q, SURFACE_Z + 0.0006)], 0.0012, col, men, r, smooth=False)
    mn.visible_shadow = False
    # the acrylic: a clear collar above the water, four polished corners, a rim
    v, f = _walls(name, HW, SURFACE_Z + 0.002, TOP_Z, col, None, r)
    air = _mesh(name + "_acrylic", v, f, col, mat_film("tk_acrylic_film", (0.955, 0.985, 0.985), 1.49, 0.02), r)
    air.visible_shadow = False
    acrylic = e2f.mat_glass("tk_acrylic", tint=(0.88, 0.97, 0.98), ior=1.49)
    glint = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = bx(f"{name}_corner{sx}{sy}", (0.0075, 0.0075, TOP_Z - z_bot), (sx * (HW - 0.0032), sy * (HW - 0.0032), (TOP_Z + z_bot) / 2), col, acrylic, r, 0.0022)
            glint.append(o)
    for s in (-1, 1):
        glint.append(bx(f"{name}_rimx{s}", (2 * HW, 0.0075, 0.0075), (0, s * (HW - 0.0032), TOP_Z - 0.0037), col, acrylic, r, 0.0022))
        glint.append(bx(f"{name}_rimy{s}", (0.0075, 2 * HW - 0.015, 0.0075), (s * (HW - 0.0032), 0, TOP_Z - 0.0037), col, acrylic, r, 0.0022))
    for o in glint:
        o.visible_shadow = False
    # the floor and the bow
    sand = tm.mat_flock("tk_sand", [(0.3, e2f.rgba(0.085, 0.072, 0.050)), (0.55, e2f.rgba(0.155, 0.130, 0.090)), (0.75, e2f.rgba(0.23, 0.20, 0.145))], scale=110.0, rough=0.97, bump=0.4)

    def sand_z(x, y):
        return FLOOR_Z + 0.0035 * tm.fbm(x * 28, y * 28, 5.0, 3) + 0.002

    tm.grid(name + "_sand", -HI + 0.001, HI - 0.001, -HI + 0.001, HI - 0.001, 60, 60, sand_z, col, sand, parent=r)
    bow = bow_model(col, r, name + "_bow")
    bow.location = (0.004, 0.012, FLOOR_Z + 0.0015)
    bow.rotation_euler = (0, 0, rad(-52))
    bow.scale = (1.22, 1.22, 1.22)
    # a soft cool lamp inside the top of the dark part, so the bow reads against black water
    li = e2f.area_light(name + "_bowlight", (-0.02, -0.06, FLOOR_Z + 0.20), (-0.01, 0.035, FLOOR_Z + 0.02), (0.07, 0.04), 0.22, (0.66, 0.82, 1.0), col)
    li.parent = r
    li.visible_camera = False
    li.visible_glossy = False
    li.visible_transmission = False
    # the support ship at the surface, its stern over the sub's line
    L = 0.122
    sh = tkm.support_ship(col, r, name + "_ship", L)
    sh["root"].location = (SUB_X - L * 0.49, SUB_Y, SURFACE_Z + 0.0012)
    sh["root"].rotation_euler = (0, 0, math.pi)
    # the sub, its line, the ring and the message slip
    line_mat = pm("subline", (0.75, 0.72, 0.62), 0.6, emission=0.35)
    line = vcyl(name + "_line", 0.0007, -1.0, 0.0, col, line_mat, r, seg=8, loc=(SUB_X, SUB_Y, SURFACE_Z + 0.006))
    line.visible_shadow = False
    sub = tkm.mini_sub(col, (SUB_X, SUB_Y, SURFACE_Z - 0.03), 0.0, r, name + "_sub", SUB_SIZE)
    for o in sub["solid"]:
        o.visible_shadow = False
    ring_mat = val_mat(name + "_ringm", (1.0, 0.86, 0.45), 3.0, "alpha", 0.0)
    ring = tm.wire(name + "_ring", [(0.050 * math.cos(2 * math.pi * k / 64), 0, 0.050 * math.sin(2 * math.pi * k / 64)) for k in range(65)], 0.0011, col, ring_mat, r, smooth=False)
    ring.location = (SUB_X, SUB_Y, SURFACE_Z - 0.03)
    ring.visible_shadow = False
    rule = _rule(col, r, name + "_rule")
    C = {"root": r, "col": col, "sub": sub, "line": line, "ship": sh["root"], "bow": bow, "rule": rule, "ring": ring, "ring_mat": ring_mat, "water": w, "name": name}
    mroot = root(name + "_msg", (SUB_X, SUB_Y - 0.004, z_of(3000)), 0.0, col, r)
    C["message"] = {"root": mroot}
    message(C)
    for o in [mroot] + list(mroot.children_recursive):
        o.hide_render = o.hide_viewport = True
    set_sub(C, 0)
    return C


def _rule(col, parent, name):
    """The engraved metal depth rule beside the column."""
    m = M()
    r = root(name, (RULE_X, RULE_Y, 0), 0.0, col, parent)
    metal = cached_metal()
    z0, z1 = 0.020, SURFACE_Z + 0.050
    bx(name + "_strip", (RULE_W, 0.006, z1 - z0), (0, 0.003, (z0 + z1) / 2), col, metal, r, 0.0012)
    tm.cyl(name + "_foot", 0.050, 0.0, 0.012, col, m["dark_steel"], loc=(0, 0.006, 0), parent=r, seg=48, r1=0.043)
    tm.cyl(name + "_socket", 0.012, 0.010, 0.026, col, m["brass"], loc=(0, 0.004, 0), parent=r, seg=24)
    ink = m["ink"]
    for i, d in enumerate(range(0, 4501, 500)):
        major = d % 1000 == 0
        L = 0.017 if major else 0.011
        bx(f"{name}_tick{d}", (L, 0.0006, 0.0028 if major else 0.0018), (RULE_W / 2 - 0.002 - L / 2, -0.0002, z_of(d)), col, ink, r, 0.0)
        if major:
            tm.label(f"{name}_n{d}", f"{d:,}", 0.0215, (RULE_W / 2 - 0.023, -0.0005, z_of(d)), col, ink, r, align="RIGHT")
    tm.label(name + "_m", "METERS", 0.0135, (0, -0.0005, SURFACE_Z + 0.033), col, ink, r)
    red = pm("floor_line", (0.40, 0.02, 0.012), 0.45)
    bx(name + "_floorline", (RULE_W - 0.008, 0.0007, 0.0030), (0, -0.0003, FLOOR_Z), col, red, r, 0.0)
    tm.label(name + "_floortext", "SEA FLOOR", 0.0105, (-0.006, -0.0005, FLOOR_Z - 0.0105), col, red, r)
    return r


def cached_metal():
    return tkm.cached("rule_metal", lambda: e2f.mat_metal("tk_rule_metal", (0.66, 0.66, 0.64), rough=0.45, aniso=0.0))


# ----------------------------------------------------------------------------- what a chapter keys


def _sub_z(depth_m):
    return max(FLOOR_Z + 0.072, min(SURFACE_Z - 0.030, z_of(depth_m)))


def set_sub(C, depth_m, frame=None):
    z = _sub_z(depth_m)
    s = C["sub"]["root"]
    s.location.z = z
    _key(s, "location", frame)
    C["line"].scale.z = max(0.001, SURFACE_Z + 0.006 - (z + 0.0172 * SUB_SIZE))
    _key(C["line"], "scale", frame)
    C["ring"].location.z = z
    _key(C["ring"], "location", frame)


def set_outline(C, t, frame=None):
    tkm.set_mini(C["sub"], solid=1.0 - t, ghost=t, lamp=1.0 - t, frame=frame)


def set_lamp(C, level, frame=None):
    tkm.set_mini(C["sub"], lamp=level, frame=frame)


def set_ring(C, alpha, size=1.0, frame=None):
    set_val(C["ring_mat"], "alpha", alpha, frame)
    C["ring"].scale = (size, size, size)
    _key(C["ring"], "scale", frame)


def message(C, text=None):
    """(Re)build the paper slip on the line; its text, or three ruled lines."""
    col, r, name = C["col"], C["message"]["root"], C["name"]
    for o in list(r.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    paper = pm("slip", (0.70, 0.67, 0.55), 0.7, emission=0.30)
    ink = M()["ink"]
    W, H = (0.078, 0.034) if text else (0.042, 0.026)
    slip = bx(name + "_slip", (W, 0.0008, H), (-W / 2 + 0.006, 0, 0), col, paper, r, 0.0)
    if text:
        tm.label(name + "_sliptext", text, tm.fit(text, W - 0.006, H - 0.004), (-W / 2 + 0.006, -0.0006, 0), col, ink, r)
    else:
        for k, (w, dz) in enumerate(((0.030, 0.006), (0.030, 0.0), (0.020, -0.006))):
            bx(f"{name}_slipl{k}", (w, 0.0003, 0.0016), (-W / 2 + 0.006 - (0.030 - w) / 2, -0.0005, dz), col, ink, r, 0.0)
    bx(name + "_slipclip", (0.006, 0.004, 0.008), (0, 0, 0), col, M()["brass"], r, 0.001)
    C["message"]["slip"] = slip
    return C["message"]


def set_message(C, depth_m, frame=None):
    o = C["message"]["root"]
    o.location.z = max(FLOOR_Z + 0.04, min(SURFACE_Z - 0.022, z_of(depth_m)))
    _key(o, "location", frame)


def _tag_w(text, size):
    return max(0.13, 0.655 * size * max(len(s) for s in text.split("\n")) + 0.022)


def marker(col, C, depth_m, text, icon=None, color="white_paper", line=True, w=None, name=None, size=0.019):
    m = M()
    name = name or f"mk_{int(depth_m)}"
    w = w or _tag_w(text, size)
    r = root(name, (RULE_X, RULE_Y, z_of(depth_m)), 0.0, col, C["root"])
    brass = m["brass"]
    for s in (-1, 1):   # clamps on the rule's two edges, the middle stays clear for the numbers
        bx(f"{name}_clamp{s}", (0.009, 0.013, 0.015), (s * (RULE_W / 2), 0.0015, 0), col, brass, r, 0.0015)
    tm.ball(name + "_knob", 0.0042, (-RULE_W / 2 - 0.0035, -0.0085, 0), col, brass, 16, r)
    ln = None
    if line:
        x0 = RULE_W / 2 + 0.004
        x1 = -RULE_X - HW
        tm.rod(name + "_pointer", (x0, -0.002, 0), (x1, -0.002, 0), 0.0011, col, brass, r, 8)
        head = e2f.lathe(name + "_head", [(0, 0), (-0.012, 0.0048), (-0.012, 0)], 20, col, [brass])
        head.location = (x1, -0.002, 0)
        P(head, r)
        q = HW + 0.0012
        ln = tm.wire(name + "_across", [(-RULE_X - q, -0.0016, 0), (-RULE_X + q, -0.0016, 0)], 0.0008, col, brass, r, smooth=False)
        ln.visible_shadow = False
    h = 0.066 if "\n" in text else 0.042
    right = -RULE_W / 2 - 0.022
    tm.rod(name + "_arm", (right - 0.002, 0.002, 0), (-RULE_W / 2, 0.002, 0), 0.0016, col, brass, r, 8)
    bx(name + "_clip", (0.008, 0.005, 0.014), (right - 0.002, 0.0008, 0), col, brass, r, 0.001)
    t = tm.tag(col, text, (right - w / 2, -0.001, -h / 2), w, h, color, 0.0, 0.0, r, name + "_tag", size, hole=False)
    ix = right - w - 0.030
    if icon == "cert":
        ic = root(name + "_cert", (ix, -0.001, 0.004), 0.0, col, r)
        pts = [((0.025 if k % 2 == 0 else 0.0215) * math.cos(math.pi * k / 18), (0.025 if k % 2 == 0 else 0.0215) * math.sin(math.pi * k / 18)) for k in range(36)]
        tkm.xz_prism(name + "_rosette", pts, -0.0008, 0.0012, col, m["brass_plate"], ic, 0.0)
        tm.tube(name + "_rring", 0.0135, 0.0150, -0.0004, 0.0004, col, m["ink"], parent=ic, seg=40).rotation_euler = (rad(90), 0, 0)
        ck = [(-0.008, -0.0015, 0.000), (-0.002, -0.0015, -0.006), (0.009, -0.0015, 0.007)]
        tm.wire(name + "_check", ck, 0.0017, col, m["ink"], ic, smooth=False)
        red = pm("ribbon", (0.38, 0.02, 0.015), 0.6)
        for s in (-1, 1):
            tkm.xz_prism(f"{name}_ribbon{s}", [(s * 0.003, -0.018), (s * 0.014, -0.018), (s * 0.019, -0.046), (s * 0.0125, -0.040), (s * 0.007, -0.046)], 0.0, 0.0008, col, red, ic, 0.0)
    elif icon == "stop":
        ic = root(name + "_stop", (ix, -0.001, 0), 0.0, col, r)
        R = 0.028
        pts = [(R * math.cos(math.pi / 8 + math.pi * k / 4), R * math.sin(math.pi / 8 + math.pi * k / 4)) for k in range(8)]
        tkm.xz_prism(name + "_octw", pts, -0.0006, 0.0014, col, m["white_paper"], ic, 0.0)
        red = pm("stop_red", (0.45, 0.012, 0.008), 0.45)
        tkm.xz_prism(name + "_oct", [(x * 0.88, z * 0.88) for x, z in pts], -0.0014, -0.0006, col, red, ic, 0.0)
        tm.label(name + "_stoptext", "STOP", 0.0160, (0, -0.0018, 0), col, m["white_paper"], ic)
    return {"root": r, "tag": t, "line": ln}


def set_marker(C, mk, depth_m, frame=None):
    mk["root"].location.z = z_of(depth_m)
    _key(mk["root"], "location", frame)


def bracket(col, C, d1, d2, text=None, w=None, name="bracket", size=0.019):
    w = w or _tag_w(text or "", size)
    m = M()
    x = 0.135
    z1, z2 = z_of(min(d1, d2)), z_of(max(d1, d2))
    r = root(name, (x, RULE_Y, 0), 0.0, col, C["root"])
    brass = m["brass"]
    bar = bx(name + "_bar", (0.006, 0.006, z1 - z2), (0, 0, (z1 + z2) / 2), col, brass, r, 0.001)
    for k, z in enumerate((z1, z2)):
        bx(f"{name}_end{k}", (x - HW - 0.006, 0.0055, 0.0050), (-(x - HW - 0.006) / 2, 0, z - (0.0025 if k == 0 else -0.0025)), col, brass, r, 0.0008)
    zm = (z1 + z2) / 2
    t = None
    if text:
        h = 0.066 if "\n" in text else 0.042
        tm.rod(name + "_arm", (0, 0.002, zm), (0.022, 0.002, zm), 0.0016, col, brass, r, 8)
        t = tm.tag(col, text, (0.022 + w / 2, -0.001, zm - h / 2), w, h, "white_paper", 0.0, 0.0, r, name + "_tag", size, hole=False)
    return {"root": r, "bar": bar, "tag": t}


def track(col, C, depth_m, x=0.0, dashed=False, color=None, name=None):
    name = name or f"track_{int(depth_m)}_{int(x * 1000)}"
    color = color or (1.0, 0.40, 0.05)
    mat = val_mat(name + "_m", color, 0.85, "alpha", 1.0)
    length = SURFACE_Z - max(FLOOR_Z + 0.012, z_of(depth_m))
    r = root(name, (x, TRACK_Y, SURFACE_Z - 0.001), 0.0, col, C["root"])
    stem = root(name + "_stem", (0, 0, 0), 0.0, col, r)
    if dashed:
        z = 0.0
        k = 0
        while z < length:
            vcyl(f"{name}_d{k}", 0.0011, -min(length, z + 0.024), -z, col, mat, stem, seg=8).visible_shadow = False
            z += 0.040
            k += 1
    else:
        vcyl(name + "_th", 0.0011, -length, 0.0, col, mat, stem, seg=8).visible_shadow = False
    bead = tm.ball(name + "_bead", 0.0046, (0, 0, -length), col, mat, 16, r)
    bead.visible_shadow = False
    return {"root": r, "stem": stem, "bead": bead, "mat": mat, "length": length}


def set_track(t, grow=None, alpha=None, frame=None):
    if grow is not None:
        t["stem"].scale.z = max(0.0005, grow)
        t["bead"].location.z = -t["length"] * grow
        _key(t["stem"], "scale", frame)
        _key(t["bead"], "location", frame)
    if alpha is not None:
        set_val(t["mat"], "alpha", alpha, frame)


def tracks_13(col, C):
    rnd = random.Random(13)
    return [track(col, C, 3840 - rnd.uniform(0, 75), -0.069 + i * 0.0115, name=f"t13_{i}") for i in range(13)]


def tracks_4(col, C):
    return [track(col, C, d, x, name=f"t4_{i}") for i, (x, d) in enumerate(((-0.048, 55), (-0.018, 80), (0.012, 65), (0.060, 90)))]


def view(name, depth=0.0):
    cx, cy = COLUMN_AT[0], COLUMN_AT[1]
    z = z_of(depth)
    v = {
        "full": ((cx - 0.075, cy - 0.04, 0.585), 90, 3.05, 0.72, 50, 1.1),
        "full34": ((cx - 0.075, cy - 0.04, 0.585), 77, 3.10, 0.68, 50, 1.1),
        "top": ((cx - 0.075, cy - 0.03, 1.050), 97, 1.00, 0.27, 50, 2.0),
        "upper": ((cx - 0.110, cy - 0.04, 0.890), 92, 1.50, 0.42, 50, 1.6),
        "lower": ((cx - 0.110, cy - 0.04, 0.340), 92, 1.55, 0.26, 50, 1.6),
        "bottom": ((cx - 0.050, cy - 0.01, 0.225), 96, 0.95, 0.34, 50, 2.2),
        "marker": ((cx - 0.210, cy - 0.06, z), 93, 1.25, 0.10, 50, 2.0),
        "bracket": ((cx + 0.075, cy - 0.06, z), 87, 1.15, 0.12, 50, 2.0),
        "sub": ((cx + SUB_X * 0.5, cy + SUB_Y, _sub_z(depth)), 92, 0.75, 0.07, 50, 2.2),
    }
    return v[name]


# ----------------------------------------------------------------------------- states


def _room(**over):
    from table import build_table
    args = dict(ROOM)
    args.update(over)
    return build_table(**args)


def _column(**kw):
    t = _room()
    col = e2f.collection("tank")
    C = column(col, **kw)
    return col, C


def state_column():
    col, C = _column()
    set_sub(C, 2100)
    return C


def state_markers():
    col, C = _column()
    set_sub(C, 3840)
    marker(col, C, 1000, "WINDOW CERTIFIED\nTO 1,000 m", icon="cert")
    marker(col, C, 2500, "MODEL 2: TEST STOPPED\nAT 2,500 m", icon="stop")
    marker(col, C, 2800, "MODEL 1: WRINKLED\nFAILED AT 2,800 m")
    marker(col, C, 3840, "TITANIC · 3,840 m", line=True)
    marker(col, C, 4200, "TESTED TO 4,200 m", line=True)
    bracket(col, C, 3840, 4200, "ABOUT 10% DEEPER")
    return C


def state_tracks13():
    col, C = _column()
    set_sub(C, 0)
    tracks_13(col, C)
    marker(col, C, 3840, "TITANIC · 3,840 m")
    return C


def state_tracks4():
    col, C = _column()
    for o in [C["sub"]["root"]] + list(C["sub"]["root"].children_recursive) + [C["line"]]:
        o.hide_render = True
    tracks_4(col, C)
    marker(col, C, 90, "NONE DEEPER THAN\nABOUT 30 FT", line=False)
    return C


def state_events():
    col, C = _column()
    set_sub(C, 3350)
    set_ring(C, 1.0, 1.0)
    message(C, "DROPPING\nTWO WEIGHTS")
    set_message(C, 2200)
    for o in [C["message"]["root"]] + list(C["message"]["root"].children_recursive):
        o.hide_render = o.hide_viewport = False
    track(col, C, 3840, -0.055, dashed=True, color=(0.75, 0.85, 0.95))
    return C


def state_outline():
    col, C = _column()
    set_sub(C, 3350)
    set_outline(C, 1.0)
    return C


def _models(**over):
    t = _room(**{"rim_aim": (0, 0, 0.1), "key_aim": (0, 0, 0.08), "back": ("jars", "cup", "books", "chest", "rolls"), **over})
    return e2f.collection("tank")


def state_pressure():
    col = _models()
    d = tkm.pressure(col, (-0.01, -0.05, 0))
    set_gauge(d, 5500)
    return d


def state_thumb():
    col = _models()
    d = tkm.thumb_truck(col, (-0.05, -0.08, 0))
    set_truck(d, 0.72)
    return d


def state_subs():
    col = _models()
    return tkm.sub_row(col, (0.0, -0.02, 0))


def state_sport():
    col = _models()
    return tkm.sport_pair(col, (0.0, -0.08, 0))


def state_hulls():
    col = _models()
    return tkm.scale_hulls(col, (0.0, -0.08, 0))


def state_transport():
    col = _models(back=("jars", "cup"))
    return tkm.transport(col, (0.0, -0.08, 0))


def state_chart():
    col = _models(back=("jars", "cup", "rolls"))
    d = tkm.chart(col, (0.0, -0.10, 0))
    set_tokens(d, 0.55)
    return d


def state_seachart():
    col = _models(back=("jars", "cup", "rolls"))
    return tkm.sea_chart(col, (0.0, -0.12, 0))


def state_life():
    col = _models()
    return tkm.dive_life(col, (-0.02, -0.08, 0))


def state_bars():
    col = _models()
    return tkm.bars(col, (-0.04, -0.08, 0))


def state_signal():
    col = _models()
    return tkm.signal_light(col, (0.0, -0.12, 0))


STATES = {
    "COLUMN": state_column, "MARKERS": state_markers, "TRACKS13": state_tracks13, "TRACKS4": state_tracks4,
    "EVENTS": state_events, "OUTLINE": state_outline, "PRESSURE": state_pressure, "THUMB": state_thumb, "SUBS": state_subs,
    "SPORT": state_sport, "HULLS": state_hulls, "TRANSPORT": state_transport, "CHART": state_chart,
    "SEACHART": state_seachart, "LIFE": state_life, "BARS": state_bars, "SIGNAL": state_signal,
}
# state: [(view name, (target, az, dist, height above target, lens, fstop))]
VIEWS = {
    "COLUMN": [("full", view("full")), ("top", view("top")), ("bottom", view("bottom")), ("full34", view("full34"))],
    "MARKERS": [("lower", view("lower")), ("upper", view("upper")), ("full", view("full"))],
    "TRACKS13": [("tracks", view("full"))],
    "TRACKS4": [("tracks", view("upper"))],
    "EVENTS": [("events", view("full34")), ("sub", view("sub", 3350))],
    "OUTLINE": [("outline", view("sub", 3350))],
    "PRESSURE": [("pressure", ((0.01, -0.06, 0.085), 90, 0.82, 0.19, 50, 2.8)), ("cube", ((0.0, -0.035, 0.040), 90, 0.40, 0.165, 55, 3.5))],
    "THUMB": [("thumb", ((0.0, -0.08, 0.070), 100, 0.60, 0.085, 50, 3.2)), ("pad", ((-0.05, -0.08, 0.060), 105, 0.34, 0.03, 50, 4.0))],
    "SUBS": [("row", ((0.0, -0.085, 0.040), 90, 1.48, 0.58, 50, 2.8)), ("close", ((-0.20, -0.085, 0.045), 100, 0.68, 0.32, 50, 2.8))],
    "SPORT": [("sport", ((-0.01, -0.09, 0.060), 90, 1.10, 0.36, 50, 2.8)), ("car", ((-0.19, -0.09, 0.040), 98, 0.52, 0.20, 50, 3.2))],
    "HULLS": [("hulls", ((0.045, -0.09, 0.070), 90, 1.26, 0.41, 50, 2.8)), ("model1", ((-0.23, -0.09, 0.070), 96, 0.52, 0.16, 50, 3.2))],
    "TRANSPORT": [("transport", ((0.0, -0.11, 0.035), 90, 1.02, 0.42, 50, 2.8))],
    "CHART": [("chart", ((0.0, -0.11, 0.0), 90, 0.62, 1.05, 50, 4.0)), ("site", ((0.05, -0.19, 0.0), 100, 0.40, 0.50, 50, 4.0))],
    "SEACHART": [("seachart", ((0.0, -0.12, 0.0), 90, 0.36, 0.62, 50, 4.0))],
    "LIFE": [("life", ((-0.02, -0.08, 0.070), 90, 0.75, 0.22, 50, 2.8))],
    "BARS": [("bars", ((0.035, -0.08, 0.100), 90, 0.95, 0.24, 50, 2.8))],
    "SIGNAL": [("signal", ((0.0, -0.12, 0.085), 100, 0.55, 0.12, 50, 3.2))],
}


if __name__ == "__main__":
    import table
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.abspath(os.path.join(HERE, "..", "..", "out", "titan", "r3d", "sets", "tank.blend"))
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "COLUMN"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    STATES[STATE]()
    for i, (name, v) in enumerate(views):
        e2f.cut_to(scene, table.camera(f"cam_{name}", *v), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views])
