"""New Glenn (video 18), set DESK: the paper props and desk objects. Sizes are in meters.

Imported by desk.py (the room, the lamp, the layouts and the stills sheet) and later by the sequence builds.

Every prop function returns a P (a dict): P.root is an empty that the caller places, and the other keys are the
parts a sequence may want to animate (ticks, stamp, tabs, pins, string...). Flat props are built in the "paper
frame": X to the right, Y up the page, Z out of the paper, origin at the middle of the underside. Lay one on the
desk with P.at(x, y, z, turn) and hang one on the wall with P.on_wall(x, z, wall_y, roll).

Text is real geometry (a text curve with a hair of thickness) lying 0.16 mm above the paper, so it stays crisp at
any size. Stacking inside a prop: paper, then printed rules and gray bars (+0.10 mm), letters (+0.16 mm), pen marks
and stamps (+0.3 mm). Nothing is coplanar.

No logos, no seals. Wording comes from the storyboard's "On-screen text" column and is always a parameter.
"""
import calendar as _calendar
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import e2f  # noqa: E402

T_SHEET = 0.0002     # a sheet of paper
T_CARD = 0.0005      # card stock
Z_PRINT = 0.00010    # printed rules and gray bars, above the paper's top face
Z_INK = 0.00016      # letters
Z_PEN = 0.00030      # pen marks and stamps
LETTER = (0.216, 0.279)

MONTHS = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]


def _font(*paths):
    return next((p for p in paths if os.path.exists(p)), e2f.FONT_BOLD)


_LIB = "/usr/share/fonts/truetype/liberation/"
# Windows fonts on the desktop; the Liberation fonts on the render pod have the same letter widths.
FONTS = {
    "bold": e2f.FONT_BOLD,
    "regular": _font("C:/Windows/Fonts/arial.ttf", _LIB + "LiberationSans-Regular.ttf"),
    "italic": _font("C:/Windows/Fonts/arialbi.ttf", _LIB + "LiberationSans-BoldItalic.ttf"),
    "serif": _font("C:/Windows/Fonts/timesbd.ttf", _LIB + "LiberationSerif-Bold.ttf"),
    "mono": _font("C:/Windows/Fonts/courbd.ttf", _LIB + "LiberationMono-Bold.ttf"),
}

COL = None  # the collection new objects go into


def use_collection(col):
    global COL
    COL = col


class P(dict):
    """A prop: a dict of its parts. P.root is the empty to place and animate."""

    @property
    def root(self):
        return self["root"]

    def at(self, x, y, z, turn=0.0):
        """Lay it flat with its underside at height z, turned `turn` degrees counterclockwise."""
        self.root.location = (x, y, z)
        self.root.rotation_euler = (0, 0, math.radians(turn))
        return self

    def on_wall(self, x, z, wall_y, roll=0.0):
        """Hang it on a wall that faces -Y (the camera side); `roll` tilts it in the wall's plane."""
        self.root.location = (x, wall_y, z)
        self.root.rotation_euler = (Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Z")).to_euler()
        return self


# ----------------------------------------------------------------------------- materials


MATTE = {"Specular IOR Level": 0.08}   # the lamp is behind the papers: without this, ink and paper glare to gray


def mat_paper(name, color, rough=0.85, fiber=0.10):
    """Uncoated paper: clean, fibers visible only up close. Albedo stays near 0.7 so it does not clip in daylight."""
    mat, nd, bsdf = e2f.material(name, Roughness=rough, **{"Specular IOR Level": 0.2})
    co = e2f.object_coords(nd)
    fine = nd.noise(1400.0, 3.0, 0.6, co)
    big = nd.noise(9.0, 4.0, 0.55, co)
    c = e2f.rgba(*color)
    d = e2f.rgba(color[0] * 0.80, color[1] * 0.79, color[2] * 0.76)
    col = nd.mix(nd.math("MULTIPLY", fine, fiber), c, d)
    col = nd.mix(nd.math("MULTIPLY", big, 0.07), col, d)
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Normal", nd.bump(fine, strength=0.05, distance=0.0002))
    return mat


def mat_wood(name, light=(0.115, 0.050, 0.020), dark=(0.020, 0.008, 0.004), scale=1.0, coat=0.35, rough=0.36):
    """Varnished wood with the grain along the object's X axis."""
    mat, nd, bsdf = e2f.material(name, **{"Coat Weight": coat, "Coat Roughness": 0.14})
    mp = nd.new("ShaderNodeMapping")
    nd.l.new(e2f.object_coords(nd), mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (0.35 * scale, 7.0 * scale, 7.0 * scale)
    v = mp.outputs["Vector"]
    rings = nd.new("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y", inputs={"Scale": 0.45, "Distortion": 14.0, "Detail": 3.0, "Detail Scale": 0.8})
    nd.l.new(v, rings.inputs["Vector"])
    big = nd.noise(2.2, 8.0, 0.70, v)       # broad streaks
    fiber = nd.noise(26.0, 5.0, 0.65, v)    # fine fibers
    pores = nd.noise(160.0, 2.0, 0.5, v)
    fac = nd.math("ADD", nd.math("ADD", nd.math("MULTIPLY", big, 0.50), nd.math("MULTIPLY", rings.outputs["Fac"], 0.22)), nd.math("MULTIPLY", fiber, 0.28))
    mid = tuple((a + b) * 0.5 for a, b in zip(light, dark))
    col = nd.ramp(fac, [(0.32, e2f.rgba(*dark)), (0.50, e2f.rgba(*mid)), (0.70, e2f.rgba(*light))])
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("ADD", pores, fiber), 0.11)))
    nd.set(bsdf, "Normal", nd.bump(nd.math("ADD", nd.math("MULTIPLY", pores, 0.6), fiber), strength=0.10, distance=0.0005))
    return mat


def mat_leather(name, color):
    mat, nd, bsdf = e2f.material(name)
    co = e2f.object_coords(nd)
    vor = nd.new("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", inputs={"Scale": 700.0})
    nd.l.new(co, vor.inputs["Vector"])
    worn = nd.noise(4.0, 6.0, 0.6, co)
    c = e2f.rgba(*color)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", worn, 0.5), c, e2f.rgba(color[0] * 2.0, color[1] * 1.8, color[2] * 1.8)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.42, nd.math("MULTIPLY", worn, 0.2)))
    nd.set(bsdf, "Normal", nd.bump(vor.outputs["Distance"], strength=0.35, distance=0.0004))
    return mat


def mat_mottled(name, color, rough=0.7, scale=300.0, contrast=0.5, bump=0.2):
    """A speckled matte surface: cork, plaster, felt, cardboard."""
    mat, nd, bsdf = e2f.material(name, Roughness=rough)
    co = e2f.object_coords(nd)
    n = nd.noise(scale, 4.0, 0.7, co)
    big = nd.noise(scale / 60.0, 5.0, 0.6, co)
    c = e2f.rgba(*color)
    d = e2f.rgba(color[0] * (1 - contrast), color[1] * (1 - contrast), color[2] * (1 - contrast))
    col = nd.mix(nd.ramp(n, [(0.35, e2f.gray(0)), (0.65, e2f.gray(1))]), d, c)
    col = nd.mix(nd.math("MULTIPLY", big, 0.4), col, d)
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Normal", nd.bump(n, strength=bump, distance=0.0006))
    return mat


def mat_clear(name, tint, ior, rough=0.0):
    """Glass or water that lets the lamp's light through (caustics are off, so shadow rays pass)."""
    mat, nd, bsdf = e2f.material(name, Roughness=rough, IOR=ior, **{"Base Color": e2f.rgba(*tint), "Transmission Weight": 1.0})
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    lp = nd.new("ShaderNodeLightPath")
    tr = nd.new("ShaderNodeBsdfTransparent", inputs={"Color": e2f.rgba(0.86, 0.90, 0.90)})
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    nd.l.new(bsdf.outputs[0], mx.inputs[1])
    nd.l.new(tr.outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], out.inputs["Surface"])
    return mat


def mat_stamp(name, color):
    """Rubber-stamp ink: patchy, with the paper showing through."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.8, **{"Base Color": e2f.rgba(*color), **MATTE})
    n = nd.noise(380.0, 4.0, 0.75, e2f.object_coords(nd))
    nd.set(bsdf, "Alpha", nd.ramp(n, [(0.33, e2f.gray(0.15)), (0.50, e2f.gray(1))]))
    return mat


def mat_globe(name="globe"):
    """A modern matte desk globe: one flat color for the sea, one for the land (made-up continents, not a map of
    anywhere) and a faint grid."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.62, **{"Specular IOR Level": 0.3})
    co = e2f.object_coords(nd)
    land = nd.ramp(nd.noise(11.0, 7.0, 0.6, co), [(0.50, e2f.gray(0)), (0.515, e2f.gray(1))])
    col = nd.mix(land, e2f.rgba(0.085, 0.150, 0.230), e2f.rgba(0.60, 0.59, 0.55))
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    lon = nd.math("ARCTAN2", sep.outputs["Y"], sep.outputs["Z"])
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep.outputs["Y"], 2.0), nd.math("POWER", sep.outputs["Z"], 2.0)))
    lat = nd.math("ARCTAN2", sep.outputs["X"], r)
    step = math.radians(30)

    def grid(a):
        fr = nd.math("FRACT", nd.math("ADD", nd.math("DIVIDE", a, step), 100.0))
        return nd.math("LESS_THAN", nd.math("MINIMUM", fr, nd.math("SUBTRACT", 1.0, fr)), 0.012)

    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", nd.math("MAXIMUM", grid(lon), grid(lat)), 0.5), col, e2f.rgba(0.66, 0.68, 0.70)))
    return mat


def mat_photo(path):
    """A photographic print of an image file. A path that does not exist stops the build: on the first full-size
    run the pictures were missing on the pod and every print quietly rendered as a plain dusk gradient (video 18).
    Only path=None gives that gradient."""
    if path and not os.path.exists(path):
        raise FileNotFoundError(f"photo print: no picture at {path}")
    key = "photo:" + str(path)
    if key in _MATS:
        return _MATS[key]
    mat, nd, bsdf = e2f.material("photo", Roughness=0.22, **{"Coat Weight": 0.4, "Coat Roughness": 0.08})
    if path and os.path.exists(path):
        tex = nd.new("ShaderNodeTexImage", extension="EXTEND")
        tex.image = bpy.data.images.load(os.path.abspath(path), check_existing=True)
        uv = nd.new("ShaderNodeTexCoord")
        nd.l.new(uv.outputs["UV"], tex.inputs["Vector"])
        nd.set(bsdf, "Base Color", nd.mix(0.25, tex.outputs["Color"], e2f.gray(0.0)))
        mat["aspect"] = tex.image.size[0] / max(1, tex.image.size[1])
    else:
        uv = nd.new("ShaderNodeTexCoord")
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(uv.outputs["UV"], sep.inputs[0])
        nd.set(bsdf, "Base Color", nd.ramp(sep.outputs["Y"], [(0.0, e2f.rgba(0.01, 0.01, 0.012)), (0.35, e2f.rgba(0.30, 0.12, 0.04)), (1.0, e2f.rgba(0.02, 0.04, 0.10))]))
        mat["aspect"] = 16 / 9
    _MATS[key] = mat
    return mat


_MATS = {}
_RECIPES = {
    "paper": lambda: mat_paper("paper", (0.72, 0.72, 0.71)),
    "card": lambda: mat_paper("card", (0.73, 0.73, 0.71), rough=0.8),
    "ivory": lambda: mat_paper("ivory", (0.71, 0.71, 0.69)),        # white stock (report cover, strips, the plan)
    "manila": lambda: mat_paper("manila", (0.43, 0.32, 0.20), rough=0.8, fiber=0.25),   # kraft board
    "manila_dark": lambda: mat_paper("manila_dark", (0.37, 0.27, 0.17), rough=0.8, fiber=0.3),
    "folder": lambda: mat_paper("folder", (0.36, 0.38, 0.41), rough=0.8, fiber=0.12),            # a cool gray card folder
    "folder_back": lambda: mat_paper("folder_back", (0.31, 0.33, 0.36), rough=0.8, fiber=0.12),
    "amber": lambda: mat_paper("amber", (0.76, 0.36, 0.022), rough=0.7, fiber=0.10),
    "green_paper": lambda: mat_paper("green_paper", (0.46, 0.56, 0.46)),
    "blue_paper": lambda: mat_paper("blue_paper", (0.48, 0.56, 0.64)),
    "label": lambda: mat_paper("label", (0.75, 0.75, 0.74), rough=0.6),
    "ink": lambda: e2f.mat_plain("ink", (0.010, 0.009, 0.010), rough=0.9, **MATTE),
    "ink_gray": lambda: e2f.mat_plain("ink_gray", (0.15, 0.15, 0.155), rough=0.9, **MATTE),
    "ink_light": lambda: e2f.mat_plain("ink_light", (0.44, 0.44, 0.43), rough=0.9, **MATTE),
    "ink_blue": lambda: e2f.mat_plain("ink_blue", (0.010, 0.026, 0.20), rough=0.7, **MATTE),
    "ink_red": lambda: e2f.mat_plain("ink_red", (0.45, 0.014, 0.010), rough=0.7, **MATTE),
    "ink_green": lambda: e2f.mat_plain("ink_green", (0.025, 0.28, 0.06), rough=0.7, **MATTE),
    "navy": lambda: e2f.mat_plain("navy", (0.014, 0.024, 0.065), rough=0.9, **MATTE),
    "stamp_red": lambda: mat_stamp("stamp_red", (0.46, 0.02, 0.018)),
    "string_red": lambda: e2f.mat_plain("string_red", (0.50, 0.018, 0.014), rough=0.85),
    "twine": lambda: e2f.mat_plain("twine", (0.020, 0.020, 0.022), rough=0.8),      # a thin black cord
    "pin_red": lambda: e2f.mat_plain("pin_red", (0.55, 0.02, 0.015), rough=0.25, **{"Coat Weight": 0.6}),
    "pin_blue": lambda: e2f.mat_plain("pin_blue", (0.02, 0.07, 0.40), rough=0.25, **{"Coat Weight": 0.6}),
    "brass": lambda: e2f.mat_metal("brass", (0.72, 0.50, 0.17), rough=0.26, aniso=0.0),
    "steel": lambda: e2f.mat_metal("steel_bright", (0.55, 0.55, 0.56), rough=0.24, aniso=0.0),
    "dark_metal": lambda: e2f.mat_plain("dark_metal", (0.018, 0.018, 0.020), rough=0.38, metallic=0.9),
    "enamel": lambda: e2f.mat_plain("enamel", (0.006, 0.006, 0.007), rough=0.25),
    "black": lambda: e2f.mat_plain("black", (0.008, 0.008, 0.009), rough=0.5),
    "ink_white": lambda: e2f.mat_plain("ink_white", (0.80, 0.80, 0.78), rough=0.8, **MATTE),
    "matte_black": lambda: e2f.mat_plain("matte_black", (0.014, 0.014, 0.015), rough=0.62),
    "alu": lambda: e2f.mat_metal("alu", (0.74, 0.74, 0.76), rough=0.36, aniso=0.0),
    "white_coat": lambda: e2f.mat_plain("white_coat", (0.64, 0.64, 0.63), rough=0.45),
    "tray": lambda: e2f.mat_plain("tray", (0.50, 0.51, 0.52), rough=0.5),
    "rubber": lambda: e2f.mat_plain("rubber", (0.012, 0.012, 0.012), rough=0.8),
    "photo_white": lambda: e2f.mat_plain("photo_white", (0.74, 0.74, 0.73), rough=0.35, **{"Coat Weight": 0.3}),
    "cork": lambda: mat_mottled("cork", (0.40, 0.41, 0.42), rough=0.95, scale=2600.0, contrast=0.16, bump=0.3),   # a light gray felt pin board
    "hardboard": lambda: mat_mottled("hardboard", (0.040, 0.041, 0.044), rough=0.6, scale=900.0, contrast=0.2, bump=0.05),   # a charcoal clipboard
    "felt": lambda: e2f.mat_plain("felt", (0.44, 0.45, 0.46), rough=0.6),
    "wood_light": lambda: mat_wood("wood_light", (0.42, 0.27, 0.12), (0.22, 0.12, 0.05), scale=1.6, coat=0.15, rough=0.5),
    "wood_mid": lambda: mat_wood("wood_mid", (0.15, 0.070, 0.028), (0.045, 0.018, 0.008), scale=1.3, coat=0.3),
    "glass": lambda: mat_clear("glass", (1.0, 1.0, 1.0), 1.5),
    "water": lambda: mat_clear("water", (0.96, 0.99, 1.0), 1.33),
    "globe": mat_globe,
    "gold_foil": lambda: e2f.mat_metal("gold_foil", (0.80, 0.56, 0.18), rough=0.35, aniso=0.0),
    "panel_blue": lambda: e2f.mat_plain("panel_blue", (0.010, 0.022, 0.10), rough=0.2, metallic=0.6),
    "fragment": lambda: e2f.mat_paint("fragment", (0.03, 0.03, 0.032), rough=0.6, wear=1.0),
}


def mat(name):
    m = _MATS.get(name)
    if m is None:
        m = _MATS[name] = _RECIPES[name]()
    return m


def reset_materials():
    """Call after e2f.reset(): the old scene's materials are gone."""
    _MATS.clear()


# ----------------------------------------------------------------------------- small builders


def emp(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = e2f.empty(name, loc, COL)
    e.rotation_euler = rot
    e.empty_display_size = 0.02
    if parent is not None:
        e.parent = parent
    return e


def put(obj, parent, loc=None, rot=None):
    obj.parent = parent
    if loc is not None:
        obj.location = loc
    if rot is not None:
        obj.rotation_euler = rot
    return obj


def slab(name, w, h, t, material, parent, x=0.0, y=0.0, z=0.0, bevel=0.0, turn=0.0):
    """A flat box w by h, t thick, its underside at z."""
    o = e2f.box(name, (w, h, t), (x, y, z + t / 2), COL, material, bevel=bevel)
    o.parent = parent
    o.rotation_euler = (0, 0, math.radians(turn))
    return o


def plate(name, outline, t, material, parent, z=0.0, bevel=0.0):
    """A flat piece cut to an (x, y) outline, t thick."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y, 0.0)) for x, y in outline]
    b = [bm.verts.new((x, y, t)) for x, y in outline]
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    o = e2f._finish(name, bm, COL, 0, bevel, [material])
    o.parent = parent
    o.location = (0, 0, z)
    return o


def rounded(w, h, r, n=5):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def vlathe(name, profile_zr, segments, materials, edge_mats=None, parent=None, loc=(0, 0, 0)):
    """Revolve a (z, r) profile around the vertical axis."""
    o = e2f.lathe(name, profile_zr, segments, COL, materials, edge_mats)
    o.rotation_euler = (0, -math.pi / 2, 0)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


def ball_profile(z0, r, n=10):
    return [(z0 + r - r * math.cos(math.pi * k / n), r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def tube(name, pts, radius, material, parent, cyclic=False, smooth=True, res=10):
    """A round wire, string or pen line through 3D points."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    cu.resolution_u = res
    pts = [Vector(p) for p in pts]
    n = len(pts)
    if smooth and n > 2:
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(n - 1)
        for i, bp in enumerate(sp.bezier_points):
            a = pts[(i - 1) % n] if (cyclic or i > 0) else pts[i]
            b = pts[(i + 1) % n] if (cyclic or i < n - 1) else pts[i]
            d = (b - a) / 6.0
            bp.co = pts[i]
            bp.handle_left_type = bp.handle_right_type = "FREE"
            bp.handle_left = pts[i] - d
            bp.handle_right = pts[i] + d
    else:
        sp = cu.splines.new("POLY")
        sp.points.add(n - 1)
        for p, q in zip(sp.points, pts):
            p.co = (q.x, q.y, q.z, 1.0)
    sp.use_cyclic_u = cyclic
    cu.materials.append(material)
    o = e2f.link(bpy.data.objects.new(name, cu), COL)
    o.parent = parent
    return o


def ink_text(name, body, size, parent, x, y, z, material=None, align="CENTER", font="bold", width=0.0, line=1.0, spacing=1.0, turn=0.0):
    """Printed or written words lying on the paper. (x, y) is the baseline: its middle (CENTER), its left end (LEFT)
    or its right end (RIGHT). With `width` the words wrap inside a box that wide, and y is the first line's baseline."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    try:
        cu.font = bpy.data.fonts.load(FONTS.get(font, font), check_existing=True)
    except RuntimeError:
        pass
    cu.size = size
    cu.extrude = 0.00004
    cu.align_x = align
    cu.space_line = line
    cu.space_character = spacing
    if width:
        cu.text_boxes[0].width = width
        x -= {"CENTER": width / 2, "RIGHT": width}.get(align, 0.0)
    cu.materials.append(material or mat("ink"))
    o = e2f.link(bpy.data.objects.new(name, cu), COL)
    o.parent = parent
    o.location = (x, y, z)
    o.rotation_euler = (0, 0, math.radians(turn))
    return o


def text_box(o):
    """(xmin, xmax, ymin, ymax) of a text object in its own coordinates."""
    bpy.context.view_layer.update()
    xs = [v[0] for v in o.bound_box]
    ys = [v[1] for v in o.bound_box]
    return min(xs), max(xs), min(ys), max(ys)


def fit_width(o, max_w):
    """Shrink a one-line text until it is no wider than max_w; returns its width."""
    x0, x1, _, _ = text_box(o)
    if x1 - x0 > max_w:
        o.data.size *= max_w / (x1 - x0)
        x0, x1, _, _ = text_box(o)
    return x1 - x0


def wrapped_text(name, body, size, parent, cx, y_top, y_bottom, z, width, material=None, font="bold", line=1.12, align="CENTER", min_size=0.004):
    """Words wrapped to `width` and centered between y_top and y_bottom; shrinks the type until the block fits."""
    o = ink_text(name, body, size, parent, cx, 0.0, z, material, align=align, font=font, width=width, line=line)
    while True:
        s = o.data.size
        _, _, ymin, _ = text_box(o)
        lines = 1 + int(-ymin / (s * line) + 0.3)
        block = (lines - 1) * s * line + 0.92 * s
        if block <= (y_top - y_bottom) or s <= min_size:
            break
        o.data.size = s * 0.94
    o.location.y = (y_top + y_bottom) / 2 + block / 2 - 0.72 * s
    return o


class Ink:
    """Collects flat shapes (rules, boxes, gray text bars, dots) and builds them as one mesh."""

    def __init__(self):
        self.polys = []

    def rect(self, x0, y0, x1, y1):
        self.polys.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        return self

    def seg(self, a, b, w):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1e-9
        ex, ey = dx / ln * w / 2, dy / ln * w / 2
        nx, ny = -ey, ex
        self.polys.append([(a[0] - ex + nx, a[1] - ey + ny), (a[0] - ex - nx, a[1] - ey - ny), (b[0] + ex - nx, b[1] + ey - ny), (b[0] + ex + nx, b[1] + ey + ny)])
        return self

    def poly(self, pts, w, closed=False):
        for i in range(len(pts) - (0 if closed else 1)):
            self.seg(pts[i], pts[(i + 1) % len(pts)], w)
        return self

    def frame(self, x0, y0, x1, y1, w):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], w, closed=True)

    def circle(self, cx, cy, r, w, n=48, a0=0.0, a1=360.0):
        pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
        return self.poly(pts, w)

    def disc(self, cx, cy, r, n=20):
        self.polys.append([(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)])
        return self

    def words(self, x0, x1, y, h, rnd, short=False):
        """One line of 'body text': gray bars the length of words."""
        end = x0 + (x1 - x0) * rnd.uniform(0.25, 0.7) if short else x1
        x = x0
        while x < end - h:
            xe = min(x + h * rnd.uniform(1.6, 6.5), end)
            self.rect(x, y, xe, y + h)
            x = xe + h * 0.75
        return self

    def build(self, name, material, parent, z):
        bm = bmesh.new()
        for p in self.polys:
            bm.faces.new([bm.verts.new((x, y, 0.0)) for x, y in p])
        o = e2f._finish(name, bm, COL, 0, 0.0, [material])
        o.parent = parent
        o.location = (0, 0, z)
        return o


def tick_mark(name, parent, x, y, z, s=0.012, material=None):
    """A pen tick about s wide."""
    r = s * 0.065
    o = tube(name, [(-0.42 * s, 0.05 * s, 0), (-0.12 * s, -0.36 * s, 0), (0.55 * s, 0.55 * s, 0)], r, material or mat("ink_blue"), parent, smooth=False)
    o.location = (x, y, z + r)
    return o


def ring_mark(name, parent, x, y, z, r, material=None, seed=0, radius=0.0009):
    """A hand-drawn ring: a loop and a bit, not quite round."""
    rnd = random.Random(seed)
    a0 = rnd.uniform(60, 120)
    pts = []
    n = 16
    for k in range(n + 3):
        a = math.radians(a0 + 360.0 * k / n)
        rr = r * (1.06 - 0.10 * k / (n + 2)) * (1 + rnd.uniform(-0.03, 0.03))
        pts.append((rr * 1.05 * math.cos(a), rr * math.sin(a), 0.0))
    o = tube(name, pts, radius, material or mat("ink_red"), parent)
    o.location = (x, y, z + radius)
    return o


def pushpin(name, parent, x, y, z=0.0, color="pin_red", scale=1.0):
    """A map pin pushed into the paper: a ball head on a steel needle."""
    e = emp(name, parent, (x, y, z))
    s = scale
    vlathe(name + "_needle", [(-0.004 * s, 0.0), (-0.004 * s, 0.0005 * s), (0.007 * s, 0.0005 * s), (0.007 * s, 0.0)], 8, [mat("steel")], parent=e)
    vlathe(name + "_head", ball_profile(0.0055 * s, 0.0042 * s), 20, [mat(color)], parent=e)
    return e


def paper_clip(name, parent, x, y, z, turn=0.0, scale=1.4):
    """A wire paper clip lying on the paper."""
    def arc(cx, cy, r, a0, a1, n=6):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

    pts = [(0.008, 0.0045)] + arc(-0.012, 0.0, 0.0045, 90, 270) + arc(0.012, -0.0015, 0.003, -90, 90) + arc(-0.008, -0.0005, 0.002, 90, 270) + [(0.006, -0.0025)]
    r = 0.00045 * scale
    o = tube(name, [(px * scale, py * scale, 0.0) for px, py in pts], r, mat("steel"), parent, smooth=False)
    o.location = (x, y, z + r)
    o.rotation_euler = (0, 0, math.radians(turn))
    return o


def paper_roll(name, width, radius, material, parent, x, y, z):
    """The still-rolled end of a strip or drawing: a paper tube lying across the sheet (its axis along Y)."""
    o = e2f.lathe(name, [(-width / 2, radius * 0.55), (-width / 2, radius), (width / 2, radius), (width / 2, radius * 0.55)], 32, COL, [material])
    o.parent = parent
    o.rotation_euler = (0, 0, math.pi / 2)
    o.location = (x, y, z + radius)
    return o


def stamp(text, parent, x, y, z, size=0.020, turn=-9.0, material="stamp_red"):
    """A rubber stamp: bold capitals in a double frame, a little crooked."""
    e = emp("stamp", parent, (x, y, z), (0, 0, math.radians(turn)))
    t = ink_text("stamp_text", text, size, e, 0, -0.36 * size, 0, mat(material), spacing=1.08)
    x0, x1, _, _ = text_box(t)
    hw, hh = (x1 - x0) / 2 + size * 0.45, size * 0.85
    ink = Ink().frame(-hw, -hh, hw, hh, size * 0.11).frame(-hw + size * 0.2, -hh + size * 0.2, hw - size * 0.2, hh - size * 0.2, size * 0.035)
    ink.build("stamp_frame", mat(material), e, 0)
    return e


def pen(name="pen"):
    """A black ballpoint with brass trim, lying along X with the tip at +X."""
    p = P(root=emp(name))
    r = 0.0048
    body = e2f.lathe(name + "_body", [(-0.07, 0.0), (-0.07, r * 0.8), (-0.066, r), (0.035, r), (0.058, r * 0.55), (0.058, 0.0)], 20, COL, [mat("enamel")])
    tip = e2f.lathe(name + "_tip", [(0.058, 0.0), (0.058, r * 0.55), (0.070, 0.0009), (0.072, 0.0)], 16, COL, [mat("steel")])
    band = e2f.lathe(name + "_band", [(0.006, r), (0.006, r + 0.0004), (0.012, r + 0.0004), (0.012, r)], 20, COL, [mat("steel")])
    clip = e2f.box(name + "_clip", (0.045, 0.0028, 0.0012), (-0.042, 0, r + 0.0012), COL, mat("steel"), bevel=0.0004)
    for o in (body, tip, band, clip):
        o.parent = p.root
        o.location.z += r
    p["body"] = body
    return p


# ----------------------------------------------------------------------------- printed paper


def _body_lines(ink, x0, x1, y_top, y_bottom, pitch, h, rnd, para=(4, 7), skip=()):
    """Paragraphs of gray bars between y_top and y_bottom; `skip` is a list of (y_hi, y_lo) bands to leave empty."""
    y = y_top
    left = rnd.randint(*para)
    while y - h > y_bottom:
        if not any(lo - pitch < y < hi + pitch * 0.2 for hi, lo in skip):
            if left == 0:
                left = rnd.randint(*para)
            else:
                ink.words(x0, x1, y - h, h, rnd, short=(left == 1))
                left -= 1
        y -= pitch


def paper_slip(text, size=0.012, pad=0.008, paper="card", font="bold", name="slip"):
    """A small strip of card with one line of words, as wide as the words need."""
    p = P(root=emp(name))
    t = ink_text(name + "_text", text, size, p.root, 0, -0.36 * size, T_CARD + Z_INK, font=font)
    x0, x1, _, _ = text_box(t)
    w, h = (x1 - x0) + 2 * pad, size * 0.72 + 2 * pad
    p["card"] = slab(name + "_card", w, h, T_CARD, mat(paper), p.root)
    p["text"] = t
    p["size"] = (w, h)
    return p


def quote_card(quote, source="", w=0.21, h=0.13, size=0.0185, font="bold", paper="card", name="quote_card"):
    """A printed card: the quote in large type, and under a short rule the small source line (who said it, and when)."""
    p = P(root=emp(name))
    p["card"] = slab(name, w, h, T_CARD, mat(paper), p.root)
    m = 0.014
    low = -h / 2 + (0.034 if source else m)
    p["quote"] = wrapped_text(name + "_quote", quote, size, p.root, 0.0, h / 2 - m, low, T_CARD + Z_INK, w - 2 * m, font=font)
    if source:
        s = min(0.0084, (w - 2 * m) / max(8, len(source)) / 0.64)
        p["source"] = ink_text(name + "_source", source, s, p.root, 0.0, -h / 2 + 0.013, T_CARD + Z_INK, spacing=1.06)
        fit_width(p["source"], w - 2 * m)
        p["rule"] = Ink().rect(-0.02, -h / 2 + 0.0265, 0.02, -h / 2 + 0.0273).build(name + "_rule", mat("ink"), p.root, T_CARD + Z_PRINT)
    p["size"] = (w, h)
    return p


def document_sheet(heading="", lines=18, stamp_text=None, body_text=None, w=LETTER[0], h=LETTER[1], paper="paper", seed=1, heading_size=0.0115,
                   body_font="regular", body_size=0.0088, signature=False, second_line=False, stamp_at=(0.036, -0.052), name="sheet"):
    """A typed sheet: a heading, gray bars for the body text, and optionally a stamp (e.g. ACCEPTED), one real typed
    line in the body (`body_text`), a signed line and an empty second line under it."""
    rnd = random.Random(seed)
    p = P(root=emp(name))
    p["sheet"] = slab(name, w, h, T_SHEET, mat(paper), p.root)
    m = 0.024
    x0, x1 = -w / 2 + m, w / 2 - m
    zt = T_SHEET
    ink = Ink()
    y = h / 2 - 0.030
    if heading:
        p["heading"] = ink_text(name + "_heading", heading, heading_size, p.root, x0, y - heading_size * 0.72, zt + Z_INK, align="LEFT")
        fit_width(p["heading"], x1 - x0)
        y -= heading_size * 0.72 + 0.008
        ink.rect(x0, y, x1, y + 0.0008)
    else:  # a plain letterhead: two short bars and a date bar
        ink.rect(x0, y - 0.006, x0 + 0.07, y)
        ink.rect(x0, y - 0.015, x0 + 0.045, y - 0.011)
        ink.rect(x1 - 0.04, y - 0.006, x1, y - 0.002)
        y -= 0.022
    y -= 0.014
    pitch, bh = 0.0106, 0.0040
    skip = []
    bottom = -h / 2 + (0.075 if signature else m)
    if body_text:
        hi = y - 3 * pitch
        t = ink_text(name + "_typed", body_text, body_size, p.root, x0, 0, zt + Z_INK, align="LEFT", font=body_font, width=x1 - x0, line=1.25)
        _, _, ymin, _ = text_box(t)
        t.location.y = hi - pitch * 0.4 - body_size * 0.72
        lo = t.location.y + ymin
        skip.append((hi, lo - pitch * 0.2))
        p["typed"] = t
    y_end = max(bottom, y - lines * pitch)
    _body_lines(ink, x0, x1, y, y_end, pitch, bh, rnd, skip=skip)
    if signature:
        ys = -h / 2 + 0.058
        ink.rect(x0, ys, x0 + 0.095, ys + 0.0007)
        pts = [(x0 + 0.006 + 0.0075 * k, ys + 0.004 + (0.007 if k % 2 else 0.0) + rnd.uniform(-0.002, 0.002), 0.0) for k in range(11)]
        sig = tube(name + "_signature", pts, 0.00045, mat("ink_blue"), p.root)
        sig.location = (0, 0, zt + Z_PEN)
        p["signature"] = sig
        if second_line:
            ink.rect(x0, ys - 0.026, x0 + 0.095, ys - 0.026 + 0.0007)
    p["print"] = ink.build(name + "_print", mat("ink_gray"), p.root, zt + Z_PRINT)
    if stamp_text:
        p["stamp"] = stamp(stamp_text, p.root, stamp_at[0], stamp_at[1], zt + Z_PEN)
    p["size"] = (w, h)
    return p


def checklist(heading="", n=9, ticked=(), w=LETTER[0], h=LETTER[1], paper="paper", seed=2, name="checklist"):
    """A page with n boxes, each followed by a line of gray bars. p["ticks"] holds all n pen ticks; those not in
    `ticked` (0-based) are hidden, so a sequence can pop them in one after another."""
    rnd = random.Random(seed)
    p = P(root=emp(name))
    p["sheet"] = slab(name, w, h, T_SHEET, mat(paper), p.root)
    m = 0.024
    x0, x1 = -w / 2 + m, w / 2 - m
    zt = T_SHEET
    ink, boxes = Ink(), Ink()
    y = h / 2 - 0.030
    if heading:
        p["heading"] = ink_text(name + "_heading", heading, 0.0150, p.root, x0, y - 0.0105, zt + Z_INK, align="LEFT")
        fit_width(p["heading"], x1 - x0)
    y -= 0.017
    ink.rect(x0, y, x1, y + 0.0008)
    pitch = min(0.026, (y - (-h / 2 + m)) / n)
    b = min(0.0125, pitch * 0.55)
    p["ticks"], p["boxes_at"] = [], []
    for i in range(n):
        cy = y - pitch * (i + 0.62)
        boxes.frame(x0, cy - b / 2, x0 + b, cy + b / 2, 0.0009)
        ink.words(x0 + b + 0.008, x1, cy + 0.0008, 0.0040, rnd, short=rnd.random() < 0.3)
        if pitch > 0.02:
            ink.words(x0 + b + 0.008, x1, cy - 0.0062, 0.0036, rnd, short=True)
        t = tick_mark(f"{name}_tick_{i}", p.root, x0 + b * 0.55, cy + b * 0.1, zt + Z_PEN, s=b * 1.35)
        t.hide_render = t.hide_viewport = i not in ticked
        p["ticks"].append(t)
        p["boxes_at"].append((x0 + b / 2, cy))
    p["print"] = ink.build(name + "_print", mat("ink_gray"), p.root, zt + Z_PRINT)
    p["boxes"] = boxes.build(name + "_boxes", mat("ink"), p.root, zt + Z_PRINT)
    p["size"] = (w, h)
    return p


def two_column_sheet(left="", right="", rows=8, ticked_left=True, w=LETTER[0], h=LETTER[1], paper="paper", seed=3, name="columns"):
    """Two columns under two headings: the left one full of ticked lines, the right one blank."""
    rnd = random.Random(seed)
    p = P(root=emp(name))
    p["sheet"] = slab(name, w, h, T_SHEET, mat(paper), p.root)
    m = 0.02
    zt = T_SHEET
    ink, rules = Ink(), Ink()
    y = h / 2 - 0.034
    cols = [(-w / 2 + m, -0.006), (0.006, w / 2 - m)]
    for (a, b), head, key in zip(cols, (left, right), ("left", "right")):
        if head:
            p[key] = ink_text(f"{name}_{key}", head, 0.0085, p.root, (a + b) / 2, y, zt + Z_INK)
            fit_width(p[key], b - a)
    rules.rect(-w / 2 + m, y - 0.008, w / 2 - m, y - 0.0072).rect(-0.0004, -h / 2 + m, 0.0004, y + 0.012)
    pitch = (y - 0.012 - (-h / 2 + m)) / rows
    p["ticks"] = []
    for i in range(rows):
        cy = y - 0.012 - pitch * (i + 0.5)
        rules.rect(-w / 2 + m, cy - pitch / 2, w / 2 - m, cy - pitch / 2 + 0.0004)
        if ticked_left:
            a, b = cols[0]
            ink.words(a + 0.014, b - 0.004, cy - 0.002, 0.0040, rnd, short=rnd.random() < 0.4)
            p["ticks"].append(tick_mark(f"{name}_tick_{i}", p.root, a + 0.006, cy, zt + Z_PEN, s=0.010))
    p["print"] = ink.build(name + "_print", mat("ink_gray"), p.root, zt + Z_PRINT)
    p["rules"] = rules.build(name + "_rules", mat("ink"), p.root, zt + Z_PRINT)
    p["size"] = (w, h)
    return p


def bar_chart_sheet(heading="", bars=((0.35, "ink_red"), (0.55, "ink_red"), (0.9, "ink_green")), w=LETTER[1], h=LETTER[0], paper="paper", name="slide"):
    """A printed presentation slide, landscape: one short bar chart. bars = (height 0..1, ink name) for each bar."""
    p = P(root=emp(name))
    p["sheet"] = slab(name, w, h, T_SHEET, mat(paper), p.root)
    zt = T_SHEET
    x0, x1, y0, y1 = -w / 2 + 0.05, w / 2 - 0.05, -h / 2 + 0.04, h / 2 - 0.06
    ink = Ink().rect(x0, y0, x1, y0 + 0.001).rect(x0, y0, x0 + 0.001, y1)
    if heading:
        p["heading"] = ink_text(name + "_heading", heading, 0.011, p.root, -w / 2 + 0.03, h / 2 - 0.034, zt + Z_INK, align="LEFT")
        fit_width(p["heading"], w - 0.06)
    else:
        ink.rect(-w / 2 + 0.03, h / 2 - 0.034, -w / 2 + 0.13, h / 2 - 0.027)
    p["rules"] = ink.build(name + "_axes", mat("ink"), p.root, zt + Z_PRINT)
    step = (x1 - x0) / len(bars)
    p["bars"] = []
    for i, (v, color) in enumerate(bars):
        cx = x0 + step * (i + 0.5)
        b = Ink().rect(cx - step * 0.28, y0 + 0.001, cx + step * 0.28, y0 + 0.001 + (y1 - y0 - 0.006) * v)
        p["bars"].append(b.build(f"{name}_bar_{i}", mat(color), p.root, zt + Z_INK))
    p["size"] = (w, h)
    return p


def _form(p, name, w, h, zt, heading, fields, seed, top=0.03, filler=True):
    """A form printed on a sheet: a big heading, then fields = [(label, value)]: a small printed label and a ruled
    line; `value` is written on the line in pen (empty = a blank line). p["values"] has the written values."""
    rnd = random.Random(seed)
    m = 0.022
    x0, x1 = -w / 2 + m, w / 2 - m
    ink, rules = Ink(), Ink()
    y = h / 2 - top
    if heading:
        p["heading"] = ink_text(name + "_heading", heading, 0.017, p.root, x0, y - 0.0125, zt + Z_INK, align="LEFT")
        fit_width(p["heading"], x1 - x0)
        y -= 0.021
        rules.rect(x0, y, x1, y + 0.0012)
    p["values"], p["lines_at"] = [], []
    for i, (label, value) in enumerate(fields):
        y -= 0.036
        xs = x0
        if label:
            t = ink_text(f"{name}_label_{i}", label, 0.0062, p.root, x0, y + 0.0015, zt + Z_INK, mat("ink_gray"), align="LEFT", spacing=1.05)
            xs = x0 + (text_box(t)[1] - text_box(t)[0]) + 0.006
        rules.rect(xs, y, x1, y + 0.0008)
        p["lines_at"].append((xs, x1, y))
        if value:
            v = ink_text(f"{name}_value_{i}", value, 0.0125, p.root, xs + 0.004, y + 0.0035, zt + Z_PEN, mat("ink_blue"), align="LEFT", font="italic")
            fit_width(v, x1 - xs - 0.008)
            p["values"].append(v)
        else:
            p["values"].append(None)
    if filler:
        _body_lines(ink, x0, x1, y - 0.03, -h / 2 + 0.03, 0.0106, 0.0040, rnd)
    p["print"] = ink.build(name + "_print", mat("ink_gray"), p.root, zt + Z_PRINT)
    p["rules"] = rules.build(name + "_rules", mat("ink"), p.root, zt + Z_PRINT)


def form_sheet(heading="", fields=(("", ""),), w=LETTER[0], h=LETTER[1], paper="paper", seed=4, name="form"):
    """A loose form page (a case sheet, a status sheet); see _form for the fields."""
    p = P(root=emp(name))
    p["sheet"] = slab(name, w, h, T_SHEET, mat(paper), p.root)
    _form(p, name, w, h, T_SHEET, heading, fields, seed)
    p["size"] = (w, h)
    return p


def clipboard(heading="DIAGNOSIS", answer="", fields=None, seed=5, name="clipboard"):
    """A hardboard clipboard with a form: the heading, and under it a ruled line that is blank or carries `answer`
    in pen. Pass `fields` for more than one line."""
    p = P(root=emp(name))
    bw, bh, bt = 0.232, 0.330, 0.003
    p["board"] = plate(name + "_board", rounded(bw, bh, 0.008), bt, mat("hardboard"), p.root)
    w, h = 0.210, 0.275
    sheet = emp(name + "_form", p.root, (0, -0.016, bt + 0.0002))
    p["sheet"] = slab(name + "_sheet", w, h, T_SHEET, mat("paper"), sheet)
    form = P(root=sheet)
    _form(form, name, w, h, T_SHEET, heading, fields or (("", answer),), seed, top=0.045)
    p.update({k: v for k, v in form.items() if k != "root"})
    p["answer"] = form["values"][0]
    # the spring clip
    zc = bt + T_SHEET + 0.0004
    slab(name + "_clip_plate", 0.105, 0.030, 0.0016, mat("steel"), p.root, 0, bh / 2 - 0.022, zc, bevel=0.0005)
    bar = e2f.lathe(name + "_clip_bar", [(-0.05, 0.0), (-0.05, 0.006), (0.05, 0.006), (0.05, 0.0)], 20, COL, [mat("steel")])
    put(bar, p.root, (0, bh / 2 - 0.011, zc + 0.0065))
    slab(name + "_clip_lip", 0.085, 0.012, 0.0014, mat("steel"), p.root, 0, bh / 2 - 0.041, zc + 0.0005, bevel=0.0004)
    p["size"] = (bw, bh)
    return p


def report_cover(title="", box_label="REPORT NO.", number="", w=LETTER[0], h=LETTER[1], thickness=0.007, name="report"):
    """A bound report seen from above. The title is gray bars unless `title` is given; `box_label` sits beside an
    empty box where the report number should be (`number` fills it)."""
    p = P(root=emp(name))
    p["pages"] = slab(name + "_pages", w - 0.003, h - 0.003, thickness, mat("paper"), p.root)
    zt = thickness + T_CARD
    p["cover"] = slab(name + "_cover", w, h, T_CARD, mat("ivory"), p.root, z=thickness)
    slab(name + "_binding", 0.016, h, 0.0012, mat("navy"), p.root, -w / 2 + 0.008, 0, zt - 0.0004)
    ink = Ink()
    x0, x1 = -w / 2 + 0.036, w / 2 - 0.024
    y = h / 2 - 0.05
    band = Ink().rect(x0, y + 0.012, x1, y + 0.018)
    band.build(name + "_band", mat("navy"), p.root, zt + Z_PRINT)
    if title:
        p["title"] = wrapped_text(name + "_title", title, 0.016, p.root, (x0 + x1) / 2, y, y - 0.06, zt + Z_INK, x1 - x0, align="LEFT")
    else:
        ink.rect(x0, y - 0.016, x0 + 0.125, y - 0.004).rect(x0, y - 0.034, x0 + 0.085, y - 0.022)
        ink.rect(x0, y - 0.052, x0 + 0.105, y - 0.047)
    # the report-number box, in the top two-thirds of the cover
    by = y - 0.105
    lab = ink_text(name + "_box_label", box_label, 0.0085, p.root, x0, by - 0.003, zt + Z_INK, align="LEFT", spacing=1.05)
    lw = text_box(lab)[1] - text_box(lab)[0]
    bx0, bx1 = x0 + lw + 0.008, x1
    box = Ink().frame(bx0, by - 0.012, bx1, by + 0.012, 0.0012)
    p["box"] = box.build(name + "_box", mat("ink"), p.root, zt + Z_PRINT)
    p["box_at"] = ((bx0 + bx1) / 2, by)
    p["box_label"] = lab
    if number:
        p["number"] = ink_text(name + "_number", number, 0.012, p.root, (bx0 + bx1) / 2, by - 0.0043, zt + Z_INK, font="bold")
    ink.rect(x0, -h / 2 + 0.05, x0 + 0.07, -h / 2 + 0.054).rect(x0, -h / 2 + 0.04, x0 + 0.05, -h / 2 + 0.044).rect(x0, -h / 2 + 0.03, x0 + 0.06, -h / 2 + 0.034)
    p["print"] = ink.build(name + "_print", mat("ink_gray"), p.root, zt + Z_PRINT)
    p["top"] = zt
    p["size"] = (w, h)
    return p


def amber_tag(text="NOT PUBLIC", attach="string", w=0.108, h=0.054, name="tag"):
    """The amber paper tag that marks every unknown. attach: 'string' (a loop of thin black cord through the eyelet), 'clip'
    (a wire paper clip over the eyelet end), 'pin' (a map pin through the eyelet) or None. The eyelet is at -X."""
    p = P(root=emp(name))
    c = h * 0.30
    outline = [(-w / 2 + c, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)]
    p["card"] = plate(name, outline, T_CARD, mat("amber"), p.root)
    zt = T_CARD
    k = 0.0035
    inner = [(-w / 2 + c + k * 0.4, -h / 2 + k), (w / 2 - k, -h / 2 + k), (w / 2 - k, h / 2 - k), (-w / 2 + c + k * 0.4, h / 2 - k), (-w / 2 + k, h / 2 - c - k * 0.4), (-w / 2 + k, -h / 2 + c + k * 0.4)]
    Ink().poly(inner, 0.0007, closed=True).build(name + "_border", mat("ink"), p.root, zt + Z_PRINT)
    ex = -w / 2 + 0.012
    t = ink_text(name + "_text", text, h * 0.24, p.root, 0.009, 0, zt + Z_INK, spacing=1.03)
    fit_width(t, w - 0.040)
    t.location.y = -0.36 * t.data.size
    p["text"] = t
    vlathe(name + "_eyelet", [(0.0, 0.0030), (0.0, 0.0058), (0.0006, 0.0058), (0.0006, 0.0030)], 24, [mat("steel")], parent=p.root, loc=(ex, 0, zt))
    Ink().disc(ex, 0, 0.0030).build(name + "_hole", mat("black"), p.root, zt + Z_PRINT)
    p["eyelet_at"] = (ex, 0.0, zt)
    if attach == "string":
        z = zt + 0.0016
        pts = [(ex + 0.001, 0.0005, z), (ex - 0.016, 0.006, z), (ex - 0.045, 0.016, 0.0012), (ex - 0.074, 0.006, 0.0012), (ex - 0.070, -0.014, 0.0012),
               (ex - 0.040, -0.017, 0.0012), (ex - 0.015, -0.006, z), (ex + 0.001, -0.0005, z)]
        p["string"] = tube(name + "_string", pts, 0.0008, mat("twine"), p.root)
    elif attach == "clip":
        p["clip"] = paper_clip(name + "_clip", p.root, ex - 0.004, 0.0, zt + 0.0002, turn=0.0)
    elif attach == "pin":
        p["pin"] = pushpin(name + "_pin", p.root, ex, 0.0, zt, color="pin_red")
    p["size"] = (w, h)
    return p


def photo_print(image=None, w=0.17, border=0.007, caption="", tick=False, name="photo"):
    """A white-bordered photographic print of an image file. `caption` is written on a wider bottom border;
    `tick` adds a pen tick in the corner (p["tick"])."""
    p = P(root=emp(name))
    m = mat_photo(image)
    iw = w - 2 * border
    ih = iw / m["aspect"]
    foot = 0.022 if caption else border
    h = ih + border + foot
    p["print"] = slab(name, w, h, 0.0003, mat("photo_white"), p.root)
    cy = (foot - border) / 2
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    f = bm.faces.new([bm.verts.new(v) for v in ((-iw / 2, -ih / 2, 0), (iw / 2, -ih / 2, 0), (iw / 2, ih / 2, 0), (-iw / 2, ih / 2, 0))])
    for loop in f.loops:
        loop[uv].uv = (loop.vert.co.x / iw + 0.5, loop.vert.co.y / ih + 0.5)
    img = e2f._finish(name + "_image", bm, COL, 0, 0.0, [m])
    put(img, p.root, (0, cy, 0.0003 + Z_PRINT))
    p["image"] = img
    if caption:
        p["caption"] = ink_text(name + "_caption", caption, 0.0095, p.root, 0, -h / 2 + 0.0065, 0.0003 + Z_INK, mat("ink_blue"), font="italic")
        fit_width(p["caption"], w - 0.03)
    t = tick_mark(name + "_tick", p.root, w / 2 - 0.018, h / 2 - 0.018, 0.0003 + Z_PEN, s=0.022, material=mat("ink_green"))
    t.hide_render = t.hide_viewport = not tick
    p["tick"] = t
    p["size"] = (w, h)
    return p


# ----------------------------------------------------------------------------- folder


def fan_pose(i, n, fan, h=0.235):
    """Where tabbed section i of n sits for fan = 0 (stacked in the folder) .. 1 (fanned out of its top edge).
    The lowest section slides out farthest and each one above it a step less, so every tab and its label stays
    in view. Returns ((x, y), turn in degrees) for the section's own origin."""
    k = i - (n - 1) / 2
    return (0.042 * k * fan, (0.050 + 0.019 * (n - 1 - i)) * fan), -3.2 * k * fan


def folder(label="POST-MORTEM", tabs=5, fan=0.0, open_deg=0.0, tab_labels=None, w=0.300, h=0.235, name="folder"):
    """A gray card folder: a cover label, and `tabs` tabbed sections inside that can fan out (fan 0..1). The cover
    hinges on the left edge (open_deg 0 = closed, 180 = lying open). p["tabs"] are the sections (animate them with
    fan_pose), p["hinge"] turns the cover. tab_labels default to 1..n."""
    p = P(root=emp(name))
    tw = 0.085
    back = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 + 0.012), (w / 2 - tw, h / 2 + 0.012), (w / 2 - tw - 0.008, h / 2), (-w / 2, h / 2)]
    p["back"] = plate(name + "_back", back, T_CARD, mat("folder_back"), p.root)
    labels = tab_labels or [str(i + 1) for i in range(tabs)]
    p["tabs"] = []
    sw, sh = w - 0.014, h - 0.010
    tab_w = (sw - 0.01) / tabs
    for i in range(tabs):
        sec = emp(f"{name}_section_{i}", p.root)
        a = -sw / 2 + 0.005 + tab_w * i
        outline = [(-sw / 2, -sh / 2), (sw / 2, -sh / 2), (sw / 2, sh / 2), (a + tab_w - 0.004, sh / 2), (a + tab_w - 0.008, sh / 2 + 0.017),
                   (a + 0.008, sh / 2 + 0.017), (a + 0.004, sh / 2), (-sw / 2, sh / 2)]
        plate(f"{name}_divider_{i}", outline, 0.0004, mat("card"), sec)
        ink = Ink()
        _body_lines(ink, -sw / 2 + 0.02, sw / 2 - 0.02, sh / 2 - 0.02, -sh / 2 + 0.02, 0.0106, 0.004, random.Random(40 + i))
        ink.build(f"{name}_divider_print_{i}", mat("ink_gray"), sec, 0.0004 + Z_PRINT)
        if labels[i]:
            t = ink_text(f"{name}_tab_{i}", labels[i], 0.0125, sec, a + tab_w / 2, sh / 2 + 0.0035, 0.0004 + Z_INK, font="bold")
            fit_width(t, tab_w - 0.02)
        (x, y), turn = fan_pose(i, tabs, fan, h)
        sec.location = (x, y, T_CARD + 0.0004 + 0.0007 * i)
        sec.rotation_euler = (0, 0, math.radians(turn))
        p["tabs"].append(sec)
    ztop = T_CARD + 0.0004 + 0.0007 * tabs + 0.0006
    hinge = emp(name + "_hinge", p.root, (-w / 2, 0, ztop), (0, -math.radians(open_deg), 0))
    p["hinge"] = hinge
    p["cover"] = slab(name + "_cover", w, h, T_CARD, mat("folder"), hinge, x=w / 2)
    if label:
        lw, lh = 0.150, 0.040
        ly = h / 2 - 0.058
        slab(name + "_label", lw, lh, 0.00015, mat("label"), hinge, w / 2, ly, T_CARD)
        Ink().frame(w / 2 - lw / 2 + 0.004, ly - lh / 2 + 0.004, w / 2 + lw / 2 - 0.004, ly + lh / 2 - 0.004, 0.0006).build(name + "_label_rule", mat("ink_red"), hinge, T_CARD + 0.00015 + Z_PRINT)
        t = ink_text(name + "_label_text", label, 0.0155, hinge, w / 2, ly, T_CARD + 0.00015 + Z_INK, spacing=1.04)
        fit_width(t, lw - 0.02)
        t.location.y = ly - 0.36 * t.data.size
        p["label"] = t
    p["top"] = ztop + T_CARD
    p["size"] = (w, h)
    return p


# ----------------------------------------------------------------------------- calendars


def month_facts(month, year):
    """(index 0-11, first weekday with Sunday = 0, number of days)."""
    mi = MONTHS.index(month.upper()) if isinstance(month, str) else month - 1
    wd, days = _calendar.monthrange(year, mi + 1)
    return mi, (wd + 1) % 7, days


def wall_calendar(month="MAY", year=2026, first_weekday=None, days=None, pins=(), rings=(), counted=(), stars=(), w=0.40, h=0.50, name="calendar"):
    """A month page of a wall calendar (weeks start on Sunday). first_weekday (0 = Sunday) and days are worked out
    from the month and year unless given. pins / rings / stars are day numbers; `counted` days get a pen stroke
    (days counted off). p["cell"](day) gives a day's (x, y) on the page; p["pins"], p["rings"], p["strokes"],
    p["stars"] are dicts by day."""
    mi, fw, nd = month_facts(month, year)
    fw = fw if first_weekday is None else first_weekday
    nd = nd if days is None else days
    p = P(root=emp(name))
    pad_t = 0.004
    slab(name + "_pad", w, h - 0.004, pad_t, mat("paper"), p.root, 0, -0.002)
    p["page"] = slab(name + "_page", w, h, T_SHEET, mat("paper"), p.root, z=pad_t + 0.0002)
    zt = pad_t + 0.0002 + T_SHEET
    m = 0.02
    gx0, gx1 = -w / 2 + m, w / 2 - m
    gy1, gy0 = h / 2 - 0.145, -h / 2 + m
    cw, rh = (gx1 - gx0) / 7, (gy1 - gy0) / 6
    t = ink_text(name + "_month", MONTHS[mi], 0.052, p.root, 0, h / 2 - 0.092, zt + Z_INK, spacing=1.02)
    fit_width(t, w - 0.07)
    p["month"] = t
    p["year"] = ink_text(name + "_year", str(year), 0.019, p.root, gx1, h / 2 - 0.048, zt + Z_INK, mat("ink_red"), align="RIGHT")
    grid = Ink().rect(gx0, h / 2 - 0.108, gx1, h / 2 - 0.1065)
    for k in range(8):
        grid.rect(gx0 + cw * k - 0.0003, gy0, gx0 + cw * k + 0.0003, gy1)
    for k in range(7):
        grid.rect(gx0, gy0 + rh * k - 0.0003, gx1, gy0 + rh * k + 0.0003)
    grid.build(name + "_grid", mat("ink_gray"), p.root, zt + Z_PRINT)
    for k, d in enumerate("SMTWTFS"):
        ink_text(f"{name}_wd_{k}", d, 0.0135, p.root, gx0 + cw * (k + 0.5), gy1 + 0.008, zt + Z_INK, mat("ink_red" if k == 0 else "ink_gray"))

    def cell(day):
        k = fw + day - 1
        return gx0 + cw * (k % 7 + 0.5), gy1 - rh * (k // 7 + 0.5)

    p["cell"] = cell
    size = 0.024
    for d in range(1, nd + 1):
        x, y = cell(d)
        ink_text(f"{name}_d{d}", str(d), size, p.root, x, y - 0.36 * size, zt + Z_INK, mat("ink_red" if (fw + d - 1) % 7 == 0 else "ink"))
    # the binding strip and the nail it hangs on
    slab(name + "_strip", w + 0.004, 0.014, 0.006, mat("dark_metal"), p.root, 0, h / 2 - 0.004, 0.0, bevel=0.001)
    vlathe(name + "_nail", [(0.0, 0.0), (0.0, 0.0012), (0.012, 0.0012), (0.012, 0.004), (0.0135, 0.004), (0.0135, 0.0)], 12, [mat("steel")], parent=p.root, loc=(0, h / 2 + 0.012, 0))
    tube(name + "_hanger", [(-0.03, h / 2, 0.006), (0, h / 2 + 0.012, 0.010), (0.03, h / 2, 0.006)], 0.0007, mat("steel"), p.root, smooth=False)
    p["rings"] = {d: ring_mark(f"{name}_ring_{d}", p.root, *cell(d), zt + Z_PEN, min(cw, rh) * 0.46, seed=d, radius=0.0011) for d in rings}
    p["pins"] = {d: pushpin(f"{name}_pin_{d}", p.root, cell(d)[0] + cw * 0.30, cell(d)[1] + rh * 0.30, zt, scale=1.6) for d in pins}
    p["strokes"] = {}
    for d in counted:
        x, y = cell(d)
        s = tube(f"{name}_stroke_{d}", [(-0.008, -0.003, 0), (0.008, 0.003, 0)], 0.0009, mat("ink_blue"), p.root, smooth=False)
        s.location = (x, y - rh * 0.33, zt + Z_PEN + 0.0009)
        p["strokes"][d] = s
    p["stars"] = {}
    for d in stars:
        x, y = cell(d)
        st = emp(f"{name}_star_{d}", p.root, (x, y, zt + 0.0004), (0, 0, math.radians(8)))
        pts = [((0.024 if k % 2 == 0 else 0.0105) * math.sin(math.pi * k / 5), (0.024 if k % 2 == 0 else 0.0105) * math.cos(math.pi * k / 5)) for k in range(10)]
        plate(f"{name}_star_paper_{d}", pts, T_CARD, mat("amber"), st)
        pushpin(f"{name}_star_pin_{d}", st, 0, 0, T_CARD, color="pin_red", scale=0.8)
        p["stars"][d] = st
    p["top"] = zt
    p["size"] = (w, h)
    return p


def planner_cell(month, day, w=1.0, h=0.64):
    """(x, y) of a day's cell on the year planner: months are columns, days run down."""
    x0, cw = -w / 2 + 0.02, (w - 0.04) / 12
    y1, y0 = h / 2 - 0.115, -h / 2 + 0.015
    rh = (y1 - y0) / 31
    return x0 + cw * (month - 0.5), y1 - rh * (day - 0.5)


def year_planner(year=2026, pins=((6, 1), (12, 31)), string=((6, 1), (12, 31)), bracket=None, w=1.0, h=0.64, name="planner"):
    """A wall planner for one year: twelve month columns, the days running down. pins = [(month, day)];
    string = a red string between two dates; bracket = a pen bracket between two dates (e.g. ((6, 1), (8, 5))).
    planner_cell(month, day) gives the place of any date. Parts: p["pins"] (dict by date), p["string"], p["bracket"]."""
    p = P(root=emp(name))
    slab(name + "_board", w + 0.016, h + 0.016, 0.004, mat("alu"), p.root, bevel=0.001)
    p["page"] = slab(name + "_page", w, h, T_CARD, mat("paper"), p.root, z=0.004)
    zt = 0.004 + T_CARD
    x0, cw = -w / 2 + 0.02, (w - 0.04) / 12
    y1, y0 = h / 2 - 0.115, -h / 2 + 0.015
    rh = (y1 - y0) / 31
    p["year"] = ink_text(name + "_year", str(year), 0.048, p.root, x0, h / 2 - 0.062, zt + Z_INK, align="LEFT")
    grid, tint = Ink(), Ink()
    grid.rect(x0, h / 2 - 0.078, w / 2 - 0.02, h / 2 - 0.0765)
    for k in range(13):
        grid.rect(x0 + cw * k - 0.0004, y0, x0 + cw * k + 0.0004, y1 + 0.028)
    for k in range(32):
        grid.rect(x0, y0 + rh * k - 0.00022, x0 + cw * 12, y0 + rh * k + 0.00022)
    s = 0.0088
    for mth in range(1, 13):
        wd, nd = _calendar.monthrange(year, mth)
        cx = x0 + cw * (mth - 0.5)
        ink_text(f"{name}_m{mth}", MONTHS[mth - 1][:3], 0.022, p.root, cx, y1 + 0.008, zt + Z_INK)
        nums = ink_text(f"{name}_days_{mth}", "\n".join(str(d) for d in range(1, nd + 1)), s, p.root, x0 + cw * (mth - 1) + 0.004, y1 - rh / 2 - 0.36 * s, zt + Z_INK,
                        mat("ink_gray"), align="LEFT", line=rh / s)
        for d in range(1, 32):
            ya, yb = y1 - rh * d, y1 - rh * (d - 1)
            if d > nd:
                tint.rect(x0 + cw * (mth - 1) + 0.0004, ya + 0.0002, x0 + cw * mth - 0.0004, yb - 0.0002)
            elif (wd + d - 1) % 7 >= 5:
                tint.rect(x0 + cw * (mth - 1) + 0.016, ya + 0.0002, x0 + cw * mth - 0.0004, yb - 0.0002)
    grid.build(name + "_grid", mat("ink_gray"), p.root, zt + Z_PRINT)
    tint.build(name + "_tint", mat("ink_light"), p.root, zt + Z_PRINT * 0.5)
    p["pins"] = {}
    for (mth, d) in pins:
        x, y = planner_cell(mth, d, w, h)
        p["pins"][(mth, d)] = pushpin(f"{name}_pin_{mth}_{d}", p.root, x + cw * 0.12, y, zt, scale=1.7)
    if string:
        a = Vector((*planner_cell(*string[0], w, h), 0)) + Vector((cw * 0.12, 0, zt + 0.007))
        b = Vector((*planner_cell(*string[1], w, h), 0)) + Vector((cw * 0.12, 0, zt + 0.007))
        mid = (a + b) / 2 + Vector((0, -0.012, 0.002))
        p["string"] = tube(name + "_string", [a, mid, b], 0.0017, mat("string_red"), p.root)
        p["string_ends"] = (a, b)
    if bracket:
        a = Vector(planner_cell(*bracket[0], w, h)) + Vector((cw * 0.12, 0))
        b = Vector(planner_cell(*bracket[1], w, h)) + Vector((cw * 0.12, 0))
        # drawn in the empty band above the month names, so it crosses no printing; its legs point down at the pins
        top, foot = h / 2 - 0.052, h / 2 - 0.073
        pts = [(a.x, foot, 0), (a.x, top, 0), (b.x, top, 0), (b.x, foot, 0)]
        br = tube(name + "_bracket", pts, 0.0016, mat("ink_blue"), p.root, smooth=False)
        br.location = (0, 0, zt + Z_PEN + 0.0016)
        p["bracket"] = br
        p["bracket_at"] = ((a.x + b.x) / 2, top)
    p["top"] = zt
    p["size"] = (w, h)
    return p


# ----------------------------------------------------------------------------- long paper


def timeline_strip(marks=(), length=1.5, width=0.11, bracket=None, roll=True, size=0.014, name="timeline"):
    """A paper strip unrolled across the desk with an inked line. marks = [(t, label)], t = 0..1 along the line; a
    label may have two lines. bracket = (t0, t1, label) draws a pen bracket under the line. The rolled-up rest of
    the strip sits at the +X end. p["marks"] = [(dot-and-stem, label)] in the order given."""
    p = P(root=emp(name))
    p["strip"] = slab(name, length, width, T_SHEET, mat("ivory"), p.root)
    zt = T_SHEET
    xa, xb = -length / 2 + 0.05, length / 2 - (0.07 if roll else 0.05)
    yl = -width * 0.20
    ink = Ink().rect(xa, yl - 0.0006, xb, yl + 0.0006)
    n = int((xb - xa) / 0.025)
    for k in range(n + 1):
        x = xa + (xb - xa) * k / n
        ink.rect(x - 0.0003, yl, x + 0.0003, yl + (0.006 if k % 4 == 0 else 0.003))
    p["line"] = ink.build(name + "_line", mat("ink"), p.root, zt + Z_PRINT)
    p["marks"] = []
    p["x_of"] = lambda t: xa + (xb - xa) * t
    for i, (t, label) in enumerate(marks):
        x = xa + (xb - xa) * t
        dot = Ink().disc(x, yl, 0.0042).rect(x - 0.0007, yl, x + 0.0007, yl + 0.016).build(f"{name}_mark_{i}", mat("ink_red"), p.root, zt + Z_INK)
        rows = label.count("\n")
        lab = ink_text(f"{name}_label_{i}", label, size, p.root, x, yl + 0.021 + rows * size * 1.05, zt + Z_INK, line=1.05)
        p["marks"].append((dot, lab))
    if bracket:
        t0, t1, label = bracket
        x0, x1 = xa + (xb - xa) * t0, xa + (xb - xa) * t1
        yb = yl - 0.012
        br = tube(name + "_bracket", [(x0, yb + 0.007, 0), (x0, yb, 0), (x1, yb, 0), (x1, yb + 0.007, 0)], 0.0009, mat("ink_blue"), p.root, smooth=False)
        br.location = (0, 0, zt + Z_PEN + 0.0009)
        p["bracket"] = br
        if label:
            p["bracket_label"] = ink_text(name + "_bracket_label", label, size * 0.9, p.root, (x0 + x1) / 2, yb - 0.012, zt + Z_INK, mat("ink_blue"))
    if roll:
        p["roll"] = paper_roll(name + "_roll", width, 0.019, mat("ivory"), p.root, length / 2 - 0.019, 0, zt)
    p["curl"] = paper_roll(name + "_curl", width, 0.006, mat("ivory"), p.root, -length / 2 + 0.004, 0, zt)
    p["size"] = (length, width)
    return p


def plan_drawing(w=0.92, h=0.56, scale=1 / 950.0, name="plan"):
    """A large plan drawing of the launch pad, unrolled: the same layout as the PAD set (pad.py), drawn from above
    in ink, with a rolled edge at each end. No lettering; the title block is gray bars."""
    p = P(root=emp(name))
    p["sheet"] = slab(name, w, h, T_SHEET, mat("ivory"), p.root)
    zt = T_SHEET
    ox, oy = -0.13, 0.02       # where the pad's origin (the launch table) sits on the sheet
    lim = (-w / 2 + 0.05, w / 2 - 0.05)

    def S(x, y):               # pad meters -> sheet (the sea side, -Y on the pad, toward the reader)
        return (ox + x * scale, oy + y * scale)

    def R(ink, cx, cy, sx, sy, lw):
        a, b = S(cx - sx / 2, cy - sy / 2), S(cx + sx / 2, cy + sy / 2)
        a = (max(lim[0], a[0]), a[1])
        b = (min(lim[1], b[0]), b[1])
        return ink.frame(a[0], a[1], b[0], b[1], lw)

    thick, thin, hair = Ink(), Ink(), Ink()
    R(thick, -10, 0, 240, 220, 0.0018)                      # apron
    R(thin, 300, 0, 440, 26, 0.0012)                        # road to the hangar
    R(thin, -150, -200, 26, 180, 0.0012)
    R(thick, 0, 0, 22, 22, 0.0018)                          # launch table
    thick.circle(*S(0, 0), 4.6 * scale, 0.0015)
    thin.circle(*S(0, 0), 3.5 * scale, 0.0010)
    for a in range(0, 360, 60):                             # seven engines
        thin.circle(*S(2.42 * math.cos(math.radians(a)), 2.42 * math.sin(math.radians(a))), 0.95 * scale, 0.0007, n=16)
    thin.circle(*S(0, 0), 0.95 * scale, 0.0007, n=16)
    R(thin, 0, -47, 17.5, 70, 0.0012)                       # flame trench, toward the sea
    R(thick, -17, 0, 10.4, 10.4, 0.0015)                    # tower
    thin.poly([S(-22.2, -5.2), S(-11.8, 5.2)], 0.0009).poly([S(-22.2, 5.2), S(-11.8, -5.2)], 0.0009)
    tri = [S(-58 + 6.5 * math.cos(math.radians(a)), 46 + 6.5 * math.sin(math.radians(a))) for a in (90, 210, 330)]
    thin.poly(tri, 0.0012, closed=True)                     # lightning tower
    thin.circle(*S(-118, -78), 12.5 * scale, 0.0013)        # water tower
    for i in range(3):                                      # tank farm
        R(thin, -150, 70 + i * 14, 34, 9, 0.0012)
    for i in range(2):
        thin.circle(*S(-116, 74 + i * 20), 5.5 * scale, 0.0012, n=24)
    thin.circle(*S(-154, 44), 9.2 * scale, 0.0012, n=32)
    thin.poly([S(-130, 84), S(-12, 13)], 0.0009)            # pipe rack
    R(thick, 535, 0, 130, 78, 0.0018)                       # hangar
    R(thin, 510, 62, 60, 40, 0.0012)
    for x, y in [(95, 75), (95, -75), (-70, 100), (-95, -70), (20, 118), (20, -118)]:   # floodlight masts
        thin.circle(*S(x, y), 2.0 * scale, 0.0009, n=12)
        hair.poly([S(x, y), S(x * 0.55, y * 0.55)], 0.0006)
    # shoreline (a wavy line), centerlines, a dimension line, the border and the title block
    shore = [(lim[0] + (lim[1] - lim[0]) * k / 60, oy - 300 * scale + 0.004 * math.sin(k * 0.9) + 0.002 * math.sin(k * 2.3)) for k in range(61)]
    shore = [q for q in shore if q[1] > -h / 2 + 0.03]
    if len(shore) > 1:
        thin.poly(shore, 0.0010)
    for k in range(40):
        x = lim[0] + (lim[1] - lim[0]) * k / 40
        hair.rect(x, oy - 0.0003, x + (lim[1] - lim[0]) / 40 * 0.6, oy + 0.0003)
    for k in range(24):
        y = -h / 2 + 0.04 + (h - 0.08) * k / 24
        hair.rect(ox - 0.0003, y, ox + 0.0003, y + (h - 0.08) / 24 * 0.6)
    da, db = S(-130, 128), S(110, 128)
    hair.poly([da, db], 0.0007).poly([(da[0], da[1] - 0.006), (da[0], da[1] + 0.006)], 0.0007).poly([(db[0], db[1] - 0.006), (db[0], db[1] + 0.006)], 0.0007)
    thick.frame(-w / 2 + 0.03, -h / 2 + 0.025, w / 2 - 0.03, h / 2 - 0.025, 0.0019)
    tx0, ty0 = w / 2 - 0.03 - 0.17, -h / 2 + 0.025
    thin.frame(tx0, ty0, w / 2 - 0.03, ty0 + 0.065, 0.0013).rect(tx0, ty0 + 0.040, w / 2 - 0.03, ty0 + 0.0406).rect(tx0 + 0.10, ty0, tx0 + 0.1006, ty0 + 0.040)
    bars = Ink().rect(tx0 + 0.008, ty0 + 0.047, tx0 + 0.11, ty0 + 0.057).rect(tx0 + 0.008, ty0 + 0.024, tx0 + 0.07, ty0 + 0.029).rect(tx0 + 0.008, ty0 + 0.011, tx0 + 0.085, ty0 + 0.016)
    bars.rect(tx0 + 0.108, ty0 + 0.012, tx0 + 0.16, ty0 + 0.028)
    for i, ink in enumerate((thick, thin, hair)):
        ink.build(f"{name}_lines_{i}", mat("navy"), p.root, zt + Z_PRINT)
    bars.build(name + "_title_bars", mat("ink_gray"), p.root, zt + Z_PRINT)
    p["rolls"] = [paper_roll(name + "_roll_l", h, 0.016, mat("ivory"), p.root, -w / 2 + 0.014, 0, zt), paper_roll(name + "_roll_r", h, 0.021, mat("ivory"), p.root, w / 2 - 0.019, 0, zt)]
    p["pad_at"] = S(0, 0)
    p["to_sheet"] = S
    p["size"] = (w, h)
    return p


# ----------------------------------------------------------------------------- desk objects


def paper_tray(label="", sheets=0, w=0.255, d=0.335, hgt=0.050, name="tray"):
    """A light-gray letter tray, open at the top, with a slim black label holder on its front (tilted back so it reads
    from above). sheets = how many sheets lie in it (0 = empty). p["floor"] is the height to lay a paper at."""
    p = P(root=emp(name))
    t = 0.006
    wood = mat("tray")
    slab(name + "_bottom", w, d, t, wood, p.root, bevel=0.001)
    slab(name + "_felt", w - 2 * t, d - 2 * t, 0.0008, mat("felt"), p.root, z=t)
    for sx in (-1, 1):
        e2f.box(f"{name}_side_{sx}", (t, d, hgt), (sx * (w - t) / 2, 0, hgt / 2), COL, wood, bevel=0.001).parent = p.root
    e2f.box(name + "_backwall", (w, t, hgt), (0, (d - t) / 2, hgt / 2), COL, wood, bevel=0.001).parent = p.root
    e2f.box(name + "_front", (w, t, hgt * 0.5), (0, -(d - t) / 2, hgt * 0.25), COL, wood, bevel=0.001).parent = p.root
    floor = t + 0.0008
    if sheets:
        st = max(0.0006, sheets * 0.0001)
        slab(name + "_stack", LETTER[0], LETTER[1], st, mat("paper"), p.root, 0, 0.004, floor + 0.0002, turn=1.5)
        floor += st + 0.0005
    p["floor"] = floor
    holder = emp(name + "_holder", p.root, (0, -d / 2 - 0.006, hgt * 0.5 + 0.004), (math.radians(52), 0, 0))
    slab(name + "_holder_plate", 0.098, 0.032, 0.0012, mat("matte_black"), holder, bevel=0.0004)
    slab(name + "_holder_card", 0.088, 0.023, 0.0004, mat("label"), holder, z=0.0012)
    if label:
        p["label"] = ink_text(name + "_label", label, 0.0135, holder, 0, -0.0048, 0.0016 + Z_INK, spacing=1.05)
        fit_width(p["label"], 0.078)
    p["holder"] = holder
    p["size"] = (w, d)
    return p


def brass_marker(number=1, size=0.052, name="marker"):
    """A numbered marker: a matte-black block with a white numeral on its sloping face, which leans back so it
    reads both from the front and from above. (The name is kept from the first, brass version of the set.)"""
    name = f"{name}_{number}"
    p = P(root=emp(name))
    w, d, hgt, lip = size, size * 0.95, size * 0.80, size * 0.12
    outline = [(-d / 2, 0.0), (d / 2, 0.0), (d / 2, hgt), (d / 2 - lip, hgt), (-d / 2, lip)]
    p["body"] = put(e2f.prism(name + "_body", outline, -w / 2, w / 2, COL, mat("matte_black"), bevel=0.0015), p.root)
    run, rise = d - lip, hgt - lip
    ang = math.atan2(rise, run)
    face = emp(name + "_face", p.root, (0, -d / 2 + run / 2, lip + rise / 2), (ang, 0, 0))
    fl = math.hypot(run, rise)
    s = fl * 0.62
    p["numeral"] = ink_text(name + "_numeral", str(number), s, face, 0, -0.36 * s, 0.0004 + Z_INK, mat("ink_white"))
    p["size"] = (w, d)
    return p


def desk_globe(r=0.10, incl=34.0, sat_at=130.0, name="globe"):
    """A matte desk globe (made-up continents) on a brushed-metal stand, with a brass ring for the planned orbit and a lower
    wire ring that almost touches the globe; a tiny satellite sits on the lower ring. p["satellite"] can be lifted
    off; p["sphere"] can be spun about its own X axis."""
    p = P(root=emp(name))
    brass = mat("alu")      # the stand is brushed metal; only the planned-orbit ring is brass
    vlathe(name + "_base", [(0.0, 0.0), (0.0, 0.072), (0.007, 0.072), (0.013, 0.058), (0.019, 0.024), (0.03, 0.012), (0.045, 0.010), (0.045, 0.0)], 48, [mat("alu")], parent=p.root)
    C = Vector((0, 0, 0.045 + 0.025 + r))
    tilt = math.radians(23.5)
    a = Vector((math.sin(tilt), 0, math.cos(tilt)))
    u = Vector((math.cos(tilt), 0, -math.sin(tilt)))
    sph = e2f.lathe(name + "_sphere", [(-r * math.cos(math.pi * k / 48), r * math.sin(math.pi * k / 48)) for k in range(49)], 96, COL, [mat("globe")])
    put(sph, p.root, C, a.to_track_quat("X", "Z").to_euler())
    p["sphere"] = sph
    rm = r + 0.009
    arc = [C + rm * (math.sin(math.radians(f)) * a + math.cos(math.radians(f)) * u) for f in range(-96, 97, 8)]
    tube(name + "_meridian", arc, 0.0030, brass, p.root)
    for sgn in (-1, 1):
        tube(f"{name}_axle_{sgn}", [C + a * sgn * (r - 0.002), C + a * sgn * (rm + 0.004)], 0.0022, brass, p.root, smooth=False)
    tube(name + "_post", [(0, 0, 0.040), (0, 0, C.z - rm + 0.001)], 0.0045, brass, p.root, smooth=False)
    # the two orbit rings share a plane; they stand on a brass arm that rises from the base
    inc = math.radians(incl)
    e1 = Vector((math.cos(math.radians(40)), math.sin(math.radians(40)), 0))
    n = Matrix.Rotation(inc, 3, e1) @ Vector((0, 0, 1))
    e2 = n.cross(e1).normalized()

    def ring_pt(rad, deg):
        return C + rad * (math.cos(math.radians(deg)) * e1 + math.sin(math.radians(deg)) * e2)

    r_plan, r_low = r * 1.50, r + 0.0075
    p["ring_planned"] = tube(name + "_ring_planned", [ring_pt(r_plan, k * 10) for k in range(36)], 0.0019, mat("brass"), p.root, cyclic=True)
    p["ring_low"] = tube(name + "_ring_low", [ring_pt(r_low, k * 10) for k in range(36)], 0.0010, mat("steel"), p.root, cyclic=True)
    low = min(range(0, 360, 5), key=lambda g: ring_pt(1.0, g).z)
    foot = ring_pt(r_low, low)
    out = ring_pt(r_plan, low)
    base = Vector((foot.x, foot.y, 0)).normalized() * 0.05 + Vector((0, 0, 0.012))
    tube(name + "_arm", [base, (base + foot) / 2 + Vector((0, 0, -0.01)), foot, out], 0.0020, brass, p.root)
    sat = emp(name + "_satellite", p.root, ring_pt(r_low + 0.004, sat_at))
    sat.rotation_euler = (ring_pt(1.0, sat_at) - C).to_track_quat("Z", "Y").to_euler()
    e2f.box(name + "_sat_body", (0.007, 0.007, 0.009), (0, 0, 0.004), COL, mat("gold_foil"), bevel=0.0005).parent = sat
    for sx in (-1, 1):
        e2f.box(f"{name}_sat_panel_{sx}", (0.014, 0.0065, 0.0006), (sx * 0.0115, 0, 0.004), COL, mat("panel_blue"), bevel=0).parent = sat
    p["satellite"] = sat
    p["center"] = C
    p["ring_pt"] = ring_pt
    p["radii"] = (r_plan, r_low)
    return p


def ruler(length=0.9144, units=36, per_unit=4, width=0.030, name="ruler"):
    """A long aluminum rule (by default a yard long: 36 numbered units, quarter marks, no unit lettering),
    lying along X."""
    p = P(root=emp(name))
    t = 0.0035
    p["stick"] = slab(name, length, width, t, mat("alu"), p.root, bevel=0.0006)
    ink = Ink()
    step = length / units
    for k in range(units * per_unit + 1):
        x = -length / 2 + step * k / per_unit
        tall = 0.011 if k % per_unit == 0 else (0.007 if (k * 2) % per_unit == 0 else 0.0045)
        ink.rect(x - 0.00035, width / 2 - tall, x + 0.00035, width / 2)
    ink.build(name + "_ticks", mat("ink"), p.root, t + Z_PRINT)
    for k in range(1, units):
        ink_text(f"{name}_n{k}", str(k), 0.0085, p.root, -length / 2 + step * k, -width / 2 + 0.0055, t + Z_INK)
    brass_end = [slab(f"{name}_cap_{sx}", 0.012, width + 0.0006, t + 0.0006, mat("steel"), p.root, sx * (length / 2 - 0.006), 0, -0.0002) for sx in (-1, 1)]
    p["caps"] = brass_end
    p["top"] = t
    p["size"] = (length, width)
    return p


def water_glass(level=0.068, name="glass"):
    """A glass tumbler of water. p["water"] is the water (for ripples)."""
    p = P(root=emp(name))
    prof = [(0.0, 0.0), (0.0, 0.033), (0.003, 0.0345), (0.105, 0.039), (0.106, 0.0385), (0.105, 0.0372), (0.010, 0.0328), (0.009, 0.0)]
    p["glass"] = vlathe(name, prof, 64, [mat("glass")], parent=p.root)
    r_at = lambda z: 0.0328 + (0.0372 - 0.0328) * (z - 0.010) / 0.095 + 0.0004
    wprof = [(0.0092, 0.0), (0.0092, r_at(0.0092))] + [(0.0092 + (level - 0.0092) * k / 6, r_at(0.0092 + (level - 0.0092) * k / 6)) for k in range(1, 7)] + [(level, 0.0)]
    p["water"] = vlathe(name + "_water", wprof, 64, [mat("water")], parent=p.root)
    return p


def binder_shelf(n=9, empty=5, thin=None, w=0.84, depth=0.25, seed=7, name="shelf"):
    """A wall shelf of report binders, spines to the room, with one empty slot (index `empty`, or None). `thin` is
    the index of a thin kraft folder standing among the fat binders (or None). Built in room axes: the root is at
    the wall, at the middle of the shelf's top surface; X along the shelf, -Y into the room, Z up."""
    rnd = random.Random(seed)
    p = P(root=emp(name))
    slab(name + "_board", w, depth, 0.024, mat("white_coat"), p.root, 0, -depth / 2, -0.024, bevel=0.002)
    for sx in (-1, 1):
        e2f.prism(f"{name}_bracket_{sx}", [(0.0, -0.024), (-depth * 0.85, -0.024), (-depth * 0.85, -0.036), (-0.012, -0.20), (0.0, -0.20)], sx * w * 0.36 - 0.006, sx * w * 0.36 + 0.006, COL, mat("white_coat"), bevel=0.001).parent = p.root
    colors = [(0.56, 0.57, 0.58), (0.44, 0.50, 0.56), (0.50, 0.54, 0.47), (0.58, 0.55, 0.49), (0.36, 0.38, 0.41), (0.60, 0.60, 0.59)]
    bw_fat, bh, bd = 0.076, 0.315, 0.225
    x = -w / 2 + 0.02
    p["binders"], p["slot_at"] = [], None
    for i in range(n):
        if i == empty:
            p["slot_at"] = (x + bw_fat / 2, -bd / 2 - 0.012, 0.0)
            x += bw_fat + 0.004
            continue
        if i == thin:
            f = emp(f"{name}_thin_{i}", p.root, (x + 0.006, -bd / 2 - 0.012, 0.0))
            e2f.box(f"{name}_thin_folder_{i}", (0.007, bd - 0.01, 0.245), (0, 0, 0.1225), COL, mat("manila"), bevel=0.0008).parent = f
            p["thin"] = f
            x += 0.014
            continue
        bw = bw_fat * rnd.uniform(0.82, 1.05)
        b = emp(f"{name}_binder_{i}", p.root, (x + bw / 2, -bd / 2 - 0.012 + rnd.uniform(-0.006, 0.006), 0.0))
        lean = 0.0
        if empty is not None and i == empty - 1:
            lean = -5.0      # the neighbor leans into the gap
        b.rotation_euler = (0, math.radians(-lean), 0)
        c = colors[rnd.randrange(len(colors))]
        m = mat_mottled(f"binder_{i}", c, rough=0.6, scale=260.0, contrast=0.12, bump=0.10)
        e2f.box(f"{name}_body_{i}", (bw, bd, bh), (0, 0, bh / 2), COL, m, bevel=0.003).parent = b
        yf = -bd / 2 - 0.0004
        lab = emp(f"{name}_spine_{i}", b, (0, yf, bh * 0.66), (math.pi / 2, 0, 0))
        lw, lh = bw * 0.72, 0.105
        slab(f"{name}_spine_label_{i}", lw, lh, 0.0004, mat("label"), lab)
        ink = Ink()
        _body_lines(ink, -lw / 2 + 0.006, lw / 2 - 0.006, lh / 2 - 0.012, -lh / 2 + 0.01, 0.012, 0.0055, rnd, para=(2, 3))
        ink.build(f"{name}_spine_print_{i}", mat("ink_gray"), lab, 0.0004 + Z_PRINT)
        ring = e2f.lathe(f"{name}_pull_{i}", [(0.0, 0.0085), (0.0, 0.0125), (0.0025, 0.0125), (0.0025, 0.0085)], 24, COL, [mat("steel")])
        put(ring, b, (0, yf, bh * 0.20), (0, 0, -math.pi / 2))
        p["binders"].append(b)
        x += bw + 0.004
    p["top"] = bh
    return p


def evidence_board(photos=(), w=1.0, h=0.66, seed=11, name="board"):
    """A light felt pin board in an aluminum frame: photo prints with kraft tags, a few tagged fragments on cards, and red
    string from pin to pin. photos = image paths (the stand-in is used for missing ones). Built in the paper
    frame; hang it with on_wall()."""
    rnd = random.Random(seed)
    p = P(root=emp(name))
    slab(name + "_cork", w, h, 0.008, mat("cork"), p.root)
    fr = 0.028
    wood = mat("alu")
    for sy in (-1, 1):
        slab(f"{name}_frame_h{sy}", w + 2 * fr, fr, 0.018, wood, p.root, 0, sy * (h + fr) / 2, 0, bevel=0.002)
        o = slab(f"{name}_frame_v{sy}", h, fr, 0.018, wood, p.root, sy * (w + fr) / 2, 0, 0, bevel=0.002, turn=90)
    zt = 0.008
    spots = [(-0.33, 0.16, -5), (-0.02, 0.19, 3), (0.31, 0.15, -3), (-0.27, -0.13, 4), (0.08, -0.12, -6), (0.36, -0.15, 5)]
    p["prints"], p["pins"], pin_pts = [], [], []
    photos = list(photos) or [None]
    for i, (x, y, turn) in enumerate(spots):
        if i in (3, 5):   # a tagged fragment on a card
            card = P(root=emp(f"{name}_card_{i}", p.root, (x, y, zt + 0.0003), (0, 0, math.radians(turn))))
            slab(f"{name}_card_paper_{i}", 0.13, 0.10, T_CARD, mat("card"), card.root)
            pts = [((0.030 + rnd.uniform(-0.012, 0.012)) * math.cos(a), (0.022 + rnd.uniform(-0.009, 0.009)) * math.sin(a)) for a in [2 * math.pi * k / 9 for k in range(9)]]
            plate(f"{name}_fragment_{i}", pts, 0.004, mat("fragment"), card.root, z=T_CARD)
            item, hh = card, 0.10
        else:
            item = photo_print(photos[i % len(photos)], w=0.19, name=f"{name}_photo_{i}")
            item.root.parent = p.root
            item.root.location = (x, y, zt + 0.0003)
            item.root.rotation_euler = (0, 0, math.radians(turn))
            hh = item["size"][1]
        p["prints"].append(item)
        px, py = x + 0.004 * math.sin(i), y + hh / 2 - 0.012
        p["pins"].append(pushpin(f"{name}_pin_{i}", p.root, px, py, zt + 0.001, color="pin_red" if i % 2 == 0 else "pin_blue", scale=1.3))
        pin_pts.append(Vector((px, py, zt + 0.009)))
        tag = P(root=emp(f"{name}_tag_{i}", p.root, (x + 0.062, y - hh / 2 - 0.004, zt + 0.0012), (0, 0, math.radians(-90 + rnd.uniform(-14, 14)))))
        c = 0.006
        plate(f"{name}_tag_paper_{i}", [(-0.03 + c, -0.014), (0.03, -0.014), (0.03, 0.014), (-0.03 + c, 0.014), (-0.03, 0.014 - c), (-0.03, -0.014 + c)], T_CARD, mat("manila"), tag.root)
        Ink().rect(-0.012, 0.002, 0.022, 0.006).rect(-0.012, -0.006, 0.012, -0.002).build(f"{name}_tag_print_{i}", mat("ink_gray"), tag.root, T_CARD + Z_PRINT)
    p["strings"] = []
    for a, b in ((0, 1), (1, 2), (1, 4), (3, 4), (4, 5), (0, 3)):
        A, B = pin_pts[a], pin_pts[b]
        mid = (A + B) / 2 + Vector((0, -0.012, 0.001))
        p["strings"].append(tube(f"{name}_string_{a}_{b}", [A, mid, B], 0.0013, mat("string_red"), p.root))
    p["top"] = zt
    p["size"] = (w + 2 * fr, h + 2 * fr)
    return p
