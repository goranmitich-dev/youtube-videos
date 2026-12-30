"""Engineered to Fail: shared Blender helpers for photoreal 3D shots.

Scenes are built by scripts (run with `blender -b --factory-startup -P <build.py>`), so the
source of every shot lives in git and the .blend files and renders can be remade at any time.
Frame numbers are the same as in Remotion: 0-based, 30 fps.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

# Arial Bold on Windows; on Linux (cloud render pods) Liberation Sans Bold, which has the same letter widths.
FONT_BOLD = os.environ.get("E2F_FONT") or next(
    (f for f in ("C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.exists(f)),
    "",
)


# ----------------------------------------------------------------------------- scene


def reset(fps=30, frames=300, width=1920, height=1080):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = fps
    scene.frame_start = 0
    scene.frame_end = frames - 1
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.unit_settings.system = "METRIC"
    return scene


def cycles(scene, samples=64, threshold=0.03):
    """Path-traced render settings tuned for a CPU-only machine."""
    scene.render.engine = "CYCLES"
    c = scene.cycles
    c.device = "CPU"
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = threshold
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 6
    c.diffuse_bounces = 3
    c.glossy_bounces = 4
    c.transmission_bounces = 6
    c.transparent_max_bounces = 6
    c.caustics_reflective = False
    c.caustics_refractive = False
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15
    vs = scene.view_settings
    vs.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            vs.look = look
            break
        except TypeError:
            pass


def collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link(obj, col=None):
    (col or bpy.context.scene.collection).objects.link(obj)
    return obj


def empty(name, loc=(0, 0, 0), col=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    return link(e, col)


# ----------------------------------------------------------------------------- animation


def key(target, path, frame, value=None, index=-1):
    """Set a property and keyframe it."""
    if value is not None:
        if index >= 0:
            getattr(target, path)[index] = value
        else:
            setattr(target, path, value)
    target.keyframe_insert(path, frame=frame, index=index)


def move(obj, path, f0, v0, f1, v1):
    """Ease a vector/float property from v0 at f0 to v1 at f1 (holds before and after)."""
    key(obj, path, f0, v0)
    key(obj, path, f1, v1)


def visible(obj, a=None, b=None, children=True):
    """Render the object only for frames a..b-1 (None = open-ended)."""
    objs = [obj] + (list(obj.children_recursive) if children else [])
    for o in objs:
        if a is not None:
            for path in ("hide_render", "hide_viewport"):
                key(o, path, a - 1, True)
                key(o, path, a, False)
        else:
            o.hide_render = False
        if b is not None:
            for path in ("hide_render", "hide_viewport"):
                if a is None:
                    key(o, path, b - 1, False)
                key(o, path, b, True)


def pop(obj, frame, dur=10, scale=1.0):
    """Scale in from nothing, with the object hidden before."""
    visible(obj, frame, None)
    key(obj, "scale", frame, (0.001, 0.001, 0.001))
    key(obj, "scale", frame + dur, (scale, scale, scale))


def pop_out(obj, frame, dur=8):
    key(obj, "scale", frame, tuple(obj.scale))
    key(obj, "scale", frame + dur, (0.001, 0.001, 0.001))
    for path in ("hide_render", "hide_viewport"):
        key(obj, path, frame + dur, False)
        key(obj, path, frame + dur + 1, True)


# ----------------------------------------------------------------------------- meshes


def _finish(name, bm, col, smooth_angle=40, bevel=0.0, materials=()):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in materials:
        me.materials.append(m)
    obj = bpy.data.objects.new(name, me)
    link(obj, col)
    if smooth_angle:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    if bevel:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(35)
        mod.harden_normals = True
    return obj


def lathe(name, profile, segments=128, col=None, materials=(), edge_mats=None, bevel=0.0, smooth_angle=40):
    """Revolve a closed profile of (x, r) points around the X axis.

    Vertices are (x, r*sin(t), r*cos(t)), so t = 0 is straight up. `edge_mats[i]` is the
    material slot of the band swept by the edge from point i to point i+1.
    """
    bm = bmesh.new()
    rings = []
    for x, r in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((x, 0, 0))])
        else:
            rings.append([bm.verts.new((x, r * math.sin(2 * math.pi * k / segments), r * math.cos(2 * math.pi * k / segments))) for k in range(segments)])
    n = len(profile)
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % n]
        mat = edge_mats[i] if edge_mats else 0
        if len(a) == 1 and len(b) == 1:
            continue
        for k in range(segments):
            k2 = (k + 1) % segments
            if len(a) == 1:
                f = bm.faces.new((a[0], b[k], b[k2]))
            elif len(b) == 1:
                f = bm.faces.new((a[k], b[0], a[k2]))
            else:
                f = bm.faces.new((a[k], b[k], b[k2], a[k2]))
            f.material_index = mat
    return _finish(name, bm, col, smooth_angle, bevel, materials)


def box(name, size, loc=(0, 0, 0), col=None, material=None, bevel=0.006):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    obj = _finish(name, bm, col, 40, bevel, [material] if material else ())
    obj.location = loc
    return obj


def prism(name, outline_yz, x0, x1, col=None, material=None, bevel=0.006):
    """Extrude a closed (y, z) outline along X from x0 to x1."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in outline_yz]
    b = [bm.verts.new((x1, y, z)) for y, z in outline_yz]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], b[i], b[j], a[j]))
    return _finish(name, bm, col, 40, bevel, [material] if material else ())


def text(name, body, size=0.2, loc=(0, 0, 0), yaw_deg=0.0, col=None, material=None, extrude=None, align="CENTER", line=0.95):
    """Extruded letters standing upright. yaw 0 faces -Y; +90 faces +X."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    try:
        cu.font = bpy.data.fonts.load(FONT_BOLD, check_existing=True)
    except RuntimeError:
        pass
    cu.size = size
    cu.extrude = size * 0.12 if extrude is None else extrude
    cu.bevel_depth = size * 0.006
    cu.bevel_resolution = 2
    cu.align_x = align
    cu.space_line = line
    obj = bpy.data.objects.new(name, cu)
    obj.location = loc
    obj.rotation_euler = (math.radians(90), 0, math.radians(yaw_deg))
    if material:
        cu.materials.append(material)
    return link(obj, col)


# ----------------------------------------------------------------------------- materials


class Nodes:
    """Small wrapper to build a node tree without repeating boilerplate."""

    def __init__(self, tree):
        self.tree = tree
        self.n = tree.nodes
        self.l = tree.links

    def new(self, kind, **props):
        node = self.n.new(kind)
        ins = props.pop("inputs", {})
        for k, v in props.items():
            setattr(node, k, v)
        for k, v in ins.items():
            self.set(node, k, v)
        return node

    def set(self, node, name, value):
        sock = node.inputs[name]
        if isinstance(value, bpy.types.NodeSocket):
            self.l.new(value, sock)
        else:
            sock.default_value = value

    def math(self, op, a, b=None, clamp=False):
        node = self.new("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.set(node, 0, a)
        if b is not None:
            self.set(node, 1, b)
        return node.outputs[0]

    def mix(self, fac, a, b):
        """Mix two colors (or floats promoted to colors)."""
        node = self.new("ShaderNodeMix", data_type="RGBA")
        self.set(node, "Factor", fac)
        self.set(node, "A", a)
        self.set(node, "B", b)
        return node.outputs["Result"]

    def mixf(self, fac, a, b):
        node = self.new("ShaderNodeMix", data_type="FLOAT")
        self.set(node, "Factor", fac)
        self.set(node, "A", a)
        self.set(node, "B", b)
        return node.outputs["Result"]

    def ramp(self, fac, stops):
        node = self.new("ShaderNodeValToRGB")
        self.l.new(fac, node.inputs["Fac"])
        els = node.color_ramp.elements
        while len(els) < len(stops):
            els.new(0.5)
        for el, (pos, col) in zip(els, stops):
            el.position = pos
            el.color = col if len(col) == 4 else (*col, 1)
        return node.outputs["Color"]

    def noise(self, scale, detail=6.0, rough=0.55, vector=None, out="Fac"):
        node = self.new("ShaderNodeTexNoise", inputs={"Scale": scale, "Detail": detail, "Roughness": rough})
        if vector is not None:
            self.l.new(vector, node.inputs["Vector"])
        return node.outputs[out] if out in node.outputs else node.outputs[0]

    def bump(self, height, strength=0.2, distance=0.01, normal=None):
        node = self.new("ShaderNodeBump", inputs={"Strength": strength, "Distance": distance})
        self.l.new(height, node.inputs["Height"])
        if normal is not None:
            self.l.new(normal, node.inputs["Normal"])
        return node.outputs["Normal"]


def gray(v):
    return (v, v, v, 1)


def rgba(r, g, b):
    return (r, g, b, 1)


def material(name, **inputs):
    """A Principled material; returns (material, Nodes helper, principled node)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = Nodes(mat.node_tree)
    bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    for k, v in inputs.items():
        nd.set(bsdf, k, v)
    return mat, nd, bsdf


def object_coords(nd):
    tc = nd.new("ShaderNodeTexCoord")
    return tc.outputs["Object"]


def radial_tangent(nd, axis="X"):
    node = nd.new("ShaderNodeTangent", direction_type="RADIAL", axis=axis)
    return node.outputs["Tangent"]


def mat_carbon(name="carbon", radius=0.84, cell=0.024):
    """Wound carbon fiber under clear coat: diamond bands that catch the light differently."""
    mat, nd, bsdf = material(name, **{"Coat Weight": 1.0, "Coat Roughness": 0.06, "Anisotropic": 0.45})
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(object_coords(nd), sep.inputs[0])
    u = nd.math("MULTIPLY", nd.math("ARCTAN2", sep.outputs["Y"], sep.outputs["Z"]), radius)
    comb = nd.new("ShaderNodeCombineXYZ")
    nd.l.new(nd.math("ADD", u, sep.outputs["X"]), comb.inputs["X"])
    nd.l.new(nd.math("SUBTRACT", u, sep.outputs["X"]), comb.inputs["Y"])
    chk = nd.new("ShaderNodeTexChecker", inputs={"Scale": 1.0 / cell})
    nd.l.new(comb.outputs[0], chk.inputs["Vector"])
    fac = chk.outputs["Fac"]
    # fine tows inside each band
    wave = nd.new("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", inputs={"Scale": 55.0, "Distortion": 0.4})
    nd.l.new(comb.outputs[0], wave.inputs["Vector"])
    grain = nd.noise(900.0, 2.0)
    nd.set(bsdf, "Base Color", nd.mix(fac, gray(0.012), gray(0.017)))
    nd.set(bsdf, "Roughness", nd.math("ADD", nd.mixf(fac, 0.27, 0.32), nd.math("MULTIPLY", grain, 0.05)))
    nd.set(bsdf, "Anisotropic Rotation", nd.mixf(fac, 0.0, 0.25))
    nd.set(bsdf, "Tangent", radial_tangent(nd))
    nd.set(bsdf, "Normal", nd.bump(wave.outputs["Fac"], strength=0.06, distance=0.002))
    return mat


def mat_cutface(name="cutface", r_in=0.71, layer=0.0254):
    """A sawn cross-section of the wall: matte, with ply lines and a line at each layer joint."""
    mat, nd, bsdf = material(name, Roughness=0.72)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(object_coords(nd), sep.inputs[0])
    r = nd.math("SQRT", nd.math("ADD", nd.math("POWER", sep.outputs["Y"], 2.0), nd.math("POWER", sep.outputs["Z"], 2.0)))
    t = nd.math("DIVIDE", nd.math("SUBTRACT", r, r_in), layer)
    fr = nd.math("FRACT", t)
    joint = nd.math("LESS_THAN", nd.math("MINIMUM", fr, nd.math("SUBTRACT", 1.0, fr)), 0.035)
    plies = nd.math("FRACT", nd.math("MULTIPLY", t, 9.0))
    ply = nd.math("LESS_THAN", plies, 0.3)
    speck = nd.noise(260.0, 3.0)
    base = nd.mix(ply, gray(0.040), gray(0.018))
    base = nd.mix(nd.math("MULTIPLY", speck, 0.35), base, gray(0.06))
    nd.set(bsdf, "Base Color", nd.mix(joint, base, rgba(0.20, 0.15, 0.09)))
    nd.set(bsdf, "Normal", nd.bump(plies, strength=0.25, distance=0.001))
    return mat


def mat_metal(name, color=(0.50, 0.49, 0.47), rough=0.28, aniso=0.5, lathe_axis="X"):
    """Machined metal with turned-on-a-lathe highlights."""
    mat, nd, bsdf = material(name, Metallic=1.0, **{"Base Color": rgba(*color), "Anisotropic": aniso})
    n = nd.noise(7.0, 5.0)
    nd.set(bsdf, "Roughness", nd.math("ADD", rough, nd.math("MULTIPLY", nd.math("SUBTRACT", n, 0.5), 0.07)))
    if aniso:
        nd.set(bsdf, "Tangent", radial_tangent(nd, lathe_axis))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(500.0, 2.0), strength=0.03, distance=0.0005))
    return mat


def mat_paint(name, color, rough=0.42, wear=1.0):
    """Painted steel, chipped to bare metal on edges (Cycles pointiness) and scuffed."""
    mat, nd, bsdf = material(name)
    geo = nd.new("ShaderNodeNewGeometry")
    edge = nd.ramp(geo.outputs["Pointiness"], [(0.50, gray(0)), (0.56, gray(1))])
    patch = nd.ramp(nd.noise(5.0, 8.0, 0.65), [(0.66, gray(0)), (0.74, gray(1))])
    chip_noise = nd.ramp(nd.noise(40.0, 6.0, 0.7), [(0.48, gray(0)), (0.62, gray(1))])
    mask = nd.math("MULTIPLY", nd.math("MAXIMUM", nd.math("MULTIPLY", edge, chip_noise), nd.math("MULTIPLY", patch, 0.5)), wear, clamp=True)
    dirt = nd.noise(2.2, 8.0, 0.6)
    painted = nd.mix(nd.math("MULTIPLY", dirt, 0.30), rgba(*color), rgba(color[0] * 0.35, color[1] * 0.3, color[2] * 0.3))
    nd.set(bsdf, "Base Color", nd.mix(mask, painted, rgba(0.32, 0.30, 0.28)))
    nd.set(bsdf, "Metallic", mask)
    nd.set(bsdf, "Roughness", nd.mixf(mask, nd.math("ADD", rough, nd.math("MULTIPLY", dirt, 0.2)), 0.38))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(120.0, 4.0), strength=0.04, distance=0.001))
    return mat


def mat_concrete(name="concrete", scale=1.0):
    """Sealed workshop floor: mottled, slightly glossy in patches, hairline cracks."""
    mat, nd, bsdf = material(name)
    co = object_coords(nd)
    big = nd.noise(0.35 * scale, 9.0, 0.6, co)
    fine = nd.noise(45.0 * scale, 6.0, 0.7, co)
    # saw-cut slab joints every `joint` meters (straight lines, as in a real poured floor)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    joint = 3.2

    def line(axis):
        fr = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", sep.outputs[axis], 0.9), joint))
        return nd.math("LESS_THAN", fr, 0.006 / joint)

    crack = nd.math("MAXIMUM", line("X"), line("Y"))
    col = nd.ramp(big, [(0.30, gray(0.035)), (0.50, gray(0.055)), (0.72, gray(0.085))])
    col = nd.mix(nd.math("MULTIPLY", fine, 0.35), col, gray(0.025))
    nd.set(bsdf, "Base Color", nd.mix(crack, col, gray(0.008)))
    gloss = nd.ramp(nd.noise(0.8 * scale, 7.0, 0.6, co), [(0.35, gray(0.12)), (0.65, gray(0.45))])
    nd.set(bsdf, "Roughness", gloss)
    h = nd.math("SUBTRACT", nd.math("MULTIPLY", fine, 0.4), nd.math("MULTIPLY", crack, 1.0))
    nd.set(bsdf, "Normal", nd.bump(h, strength=0.12, distance=0.004))
    return mat


def mat_plain(name, color, rough=0.6, metallic=0.0, emission=0.0, **extra):
    mat, nd, bsdf = material(name, Roughness=rough, Metallic=metallic, **{"Base Color": rgba(*color)}, **extra)
    if emission:
        nd.set(bsdf, "Emission Color", rgba(*color))
        nd.set(bsdf, "Emission Strength", emission)
    return mat


def mat_glass(name="acrylic", tint=(0.86, 0.95, 0.93), ior=1.49):
    mat, nd, bsdf = material(name, Roughness=0.015, IOR=ior, **{"Base Color": rgba(*tint), "Transmission Weight": 1.0})
    return mat


def mat_emission(name, color=(1, 1, 1), strength=10.0):
    """Pure emitter; returns (material, strength socket) so the glow can be keyframed."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = Nodes(mat.node_tree)
    for n in list(nd.n):
        if n.type == "BSDF_PRINCIPLED":
            nd.n.remove(n)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    em = nd.new("ShaderNodeEmission", inputs={"Color": rgba(*color), "Strength": strength})
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    return mat, em.inputs["Strength"]


def key_socket(sock, frame, value):
    sock.default_value = value
    sock.keyframe_insert("default_value", frame=frame)


# ----------------------------------------------------------------------------- lights, camera


def area_light(name, loc, aim, size, power, color=(1, 1, 1), col=None, spread=None):
    li = bpy.data.lights.new(name, "AREA")
    li.shape = "RECTANGLE"
    li.size, li.size_y = size
    li.energy = power
    li.color = color
    if spread is not None:
        li.spread = math.radians(spread)
    obj = bpy.data.objects.new(name, li)
    obj.location = loc
    d = Vector(aim) - Vector(loc)
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return link(obj, col)


def world(scene, color=(0.010, 0.013, 0.020), strength=1.0):
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength
    scene.world = w
    return w


class Rig:
    """An orbit camera: a pivot at the look-at point, the camera on an arm.

    pose(frame, target, az, dist, height): az in degrees, 0 = camera on +X looking at -X,
    positive az swings the camera toward -Y. `height` is the camera's height above the target.
    """

    def __init__(self, name, lens=50, fstop=4.0, col=None):
        self.pivot = empty(name + "_pivot", col=col)
        cam = bpy.data.cameras.new(name)
        cam.lens = lens
        cam.sensor_width = 36
        cam.clip_start = 0.05
        cam.clip_end = 200
        cam.dof.use_dof = True
        cam.dof.focus_object = self.pivot
        cam.dof.aperture_fstop = fstop
        self.cam = link(bpy.data.objects.new(name, cam), col)
        self.cam.parent = self.pivot
        con = self.cam.constraints.new("TRACK_TO")
        con.target = self.pivot
        con.track_axis = "TRACK_NEGATIVE_Z"
        con.up_axis = "UP_Y"

    def pose(self, frame, target, az, dist, height, lens=None, fstop=None):
        key(self.pivot, "location", frame, tuple(target))
        key(self.pivot, "rotation_euler", frame, (0, 0, -math.radians(az)))
        key(self.cam, "location", frame, (dist, 0, height))
        if lens is not None:
            key(self.cam.data, "lens", frame, lens)
        if fstop is not None:
            key(self.cam.data.dof, "aperture_fstop", frame, fstop)


def cut_to(scene, rig, frame):
    m = scene.timeline_markers.new(rig.cam.name, frame=frame)
    m.camera = rig.cam
    if scene.camera is None:
        scene.camera = rig.cam
