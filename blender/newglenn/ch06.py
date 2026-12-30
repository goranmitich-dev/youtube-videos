"""New Glenn (video 18), chapter 6 "Nine p.m.: the anomaly": shots 64-80, video frames 9445-11436 (1,992 frames).

Frames here are chapter-local (0 = video frame 9445; see seq.py). Eleven scenes, one .blend each:
  pad_night     PAD NIGHT, the rocket from the sea side; the closed gate          shots 64, 65
  pad_fire      PAD NIGHT, the engines light; flames climb the tank wall          shots 66, 67
  pad_far       PAD NIGHT from across the water: the explosion, the smoke column  shots 68 (showpiece), 71, 72
                and the statement as lit letters along the shore
  table_florida TABLE, the relief of Florida with the ring of light               shot 69
  desk_night    DESK at night: the glass, the lamp, the window pane               shot 70
  desk_ruler    DESK, the ruler from the sensor to the photo                      shot 73
  desk_cards    DESK, the three cards, then the FAA's sheet                       shots 74, 75, 76, 77
  table_bolted  TABLE, the model bolted down                                      shot 78
  desk_shelf    DESK, the shelf with the empty slot                               shot 79
  desk_case     DESK, the case folder                                             shot 80

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/ch06.py -- --list
  bash blender/newglenn/previs.sh ch06 --stills        # half-size stills at every shot's key frames
  bash blender/newglenn/previs.sh ch06 --jobs 3        # build all, render all at previs quality, encode ch06.mp4
  bash blender/newglenn/previs.sh ch06 --shot 68       # rebuild that shot's scene and render the shot again

On-screen words are the storyboard's `text` fields, word for word; " · " in a text starts a new line or a second
label. On the PAD and the TABLE they are 3D letters that ride with the camera (seq.labels); the statement of shot 71
stands on the far shore as lit letters, in the storyboard's own upper and lower case, and the word left burning in
shot 72 is that same word. On the DESK they are printed on paper props (shot 70, at night, has letters on the dark
wall). The photo print of shot 73 is a still of this chapter's own shot 68, the smoke column at the end of the hold
(PHOTO below), cut closer and printed lighter. Make it once with
    bash blender/newglenn/previs.sh ch06 --stills --scene pad_far --frames 592
    ffmpeg -y -i out/newglenn/previs/ch06_stills/f_0592.png -vf "crop=480:270:250:100,eq=gamma=1.9:contrast=1.08,scale=960:540:flags=lanczos" -frames:v 1 blender/newglenn/photos/ch06_photo.png
before desk_ruler is built. The file is kept with the scripts and committed, so a rented pod has it too.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(6)
S = CH.shot
W = CH.W
rad = math.radians
PAD_CLIP = (0.5, 40000.0)       # the pad is hundreds of meters across (pad.camera uses the same)
PHOTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "photos", "ch06_photo.png")   # kept with the scripts, so a pod has it


# ============================================================================= helpers (candidates for seq.py)


def look(cam_at, target, lens=None, fstop=None):
    """A pose from where the camera stands and what it looks at (seq.pose takes orbit numbers). As ch03.look."""
    dx, dy = cam_at[0] - target[0], cam_at[1] - target[1]
    return pose(target, math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam_at[2] - target[2], lens=lens, fstop=fstop)


def value_node(nd, name, value):
    """A named Value node (key it with seq.val_keys)."""
    v = nd.new("ShaderNodeValue")
    v.name = v.label = name
    v.outputs[0].default_value = value
    return v.outputs[0]


def power_node(mat, name="power"):
    """Give a material a Value node `name` (1.0) that multiplies the strength of every Emission node in it, so a
    glow the set built with a fixed strength can be keyed with seq.val_keys(mat, "power", ...). As ch01.power_node."""
    if name in mat.node_tree.nodes:
        return mat
    nd = e2f.Nodes(mat.node_tree)
    val = value_node(nd, name, 1.0)
    for n in [n for n in nd.n if n.type == "EMISSION"]:
        s = n.inputs["Strength"]
        src = s.links[0].from_socket if s.is_linked else s.default_value
        nd.l.new(nd.math("MULTIPLY", src, val), s)
    return mat


def mat_light(name, color, strength, power=2.0, taper=0.0):
    """A soft ball of light that only ever adds light (pad_fx.mat_glow turns black when its strength is keyed to
    zero, and hides what is behind it): bright through its middle, nothing at its edge. Value node "power" (1.0)
    scales it. taper > 0 fades it from its foot to its top (for a column: a ball stretched along Z). As ch01.mat_light."""
    import pad_fx as FX
    mat, nd, out = FX._bare(name)
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    core = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), power)
    val = value_node(nd, "power", 1.0)
    if taper:
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(e2f.object_coords(nd), sep.inputs[0])
        up = nd.math("MULTIPLY", nd.math("ADD", sep.outputs["Z"], 1.0), 0.5, clamp=True)       # 0 at the foot, 1 at the top
        core = nd.math("MULTIPLY", core, nd.math("POWER", nd.math("SUBTRACT", 1.0, up, clamp=True), taper))
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(*color)})
    nd.l.new(nd.math("MULTIPLY", nd.math("MULTIPLY", core, strength), val), em.inputs["Strength"])
    tr = nd.new("ShaderNodeBsdfTransparent")
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(tr.outputs[0], add.inputs[0])
    nd.l.new(em.outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "FRONT_BACK"            # see steady_lights()
    return mat


def grow_from(objs, at, col, name):
    """An empty at `at` holding the objects (they keep their places): scale it to grow them out of that point."""
    e = e2f.empty(name, tuple(at), col)
    bpy.context.view_layer.update()
    for o in objs:
        seq.reparent(o, e)
    return e


def drift_noise(mat, a, b, offset):
    """Let a noise-driven volume or surface drift: slide its (first) Mapping node by `offset` (in the noise's own
    units) steadily from frame a to b. The pattern moves the opposite way. As ch01.drift_noise."""
    mp = next(n for n in mat.node_tree.nodes if n.type == "MAPPING")
    sock = mp.inputs["Location"]
    base = tuple(sock.default_value)
    for f, k in ((a, 0.0), (b, 1.0)):
        sock.default_value = tuple(v + k * o for v, o in zip(base, offset))
        sock.keyframe_insert("default_value", frame=f)
    seq.set_linear(mat.node_tree, {a})


def steady_lights(scene, mats):
    """Glows whose strength is keyed: Cycles decides by a glow's strength whether to sample it as a light, and its
    light tree regroups the glowing meshes as their strengths change; both make the haze they light jump from one
    frame to the next (ch01 measured it). Sample them always the same way, and without the tree."""
    for m in mats:
        m.cycles.emission_sampling = "FRONT_BACK"
    scene.cycles.use_light_tree = False


def flicker(rnd, a, b, lo, hi, every=3):
    """[(frame, value)] wandering between lo and hi from a to b (firelight)."""
    return [(f, rnd.uniform(lo, hi)) for f in range(a, b + 1, every)]


def lamp_keys(light, pts):
    """Key a lamp's watts through [(frame, watts)], linear."""
    seq.keys(light.data, "energy", pts, linear=True)


def quake(f, f0, attack=5.0, hold=30.0, decay=40.0):
    """How hard things shake at frame f (0..1): it starts at f0, builds over `attack` frames, holds, then dies away."""
    if f < f0:
        return 0.0
    if f < f0 + attack:
        return (f - f0) / attack
    if f < f0 + attack + hold:
        return 1.0
    return math.exp(-(f - f0 - attack - hold) / decay)


def wipe_text(obj, a, b, suffix, soft=0.004):
    """Words that write themselves from left to right in frames a..b (one text object; its own copy of its ink
    with a reveal wipe along its X)."""
    bpy.context.view_layer.update()
    xs = [v[0] for v in obj.bound_box]
    mat = seq.add_reveal(seq.own_material(obj, suffix), "OBJECT", soft=soft)
    x0, x1 = min(xs) - 2 * soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)
    return mat


# ============================================================================= the PAD at night


def pad_night(scene):
    """The NIGHT state of the PAD set, as pad_states.build("NIGHT") dresses it. Returns the pad dict."""
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24          # as pad_states.build (seq.start set 16)
    pad = P.build_pad("NIGHT", te="back")
    FX.dressing(pad, night=True)
    P.light_state(scene, "NIGHT", pad)
    FX.haze(pad["col"], 0.00055, (0.85, 0.9, 1.0))
    FX.night_vapor(pad)
    FX.bloom(scene)
    return pad


def vapor_drift(a, b):
    """The cold vapor drifts downwind (+X) and climbs a little (as in chapter 1)."""
    k = (b - a) / 330.0
    drift_noise(bpy.data.materials["vapor"], a, b, (-13.0 * k, 2.0 * k, -2.5 * k))
    drift_noise(bpy.data.materials["vapor_vent"], a, b, (-17.0 * k, 3.0 * k, -3.0 * k))


# ============================================================================= pad_night: shots 64, 65

BAYS = (137.0, 162.2, 5.6, 11.1, 9)     # shot 65: the empty parking bays on the road's north edge: x0, x1, y0, y1, how many
BEACON = (133.5, 17.5, 4.42)            # the amber beacon on the gate post (pad_fx.dressing)
BEAM_W = 9000.0                         # watts of the beam the turning beacon throws


def parking_bays(col):
    """White lines and concrete wheel stops for a row of empty parking bays just outside the gate."""
    import pad as P
    x0, x1, y0, y1, n = BAYS
    line = bpy.data.materials.get("line_white") or e2f.mat_plain("line_white", (0.55, 0.55, 0.52), rough=0.6)
    stop = e2f.mat_plain("wheel_stop", (0.34, 0.34, 0.33), rough=0.85)
    g = P.Geo()
    w = (x1 - x0) / n
    for k in range(n + 1):
        g.box((x0 + w * k, (y0 + y1) / 2, 0.062), (0.14, y1 - y0, 0.02), 0)
    for k in range(n):
        g.box((x0 + w * (k + 0.5), y1 - 0.55, 0.13), (1.9, 0.30, 0.17), 1)
    return g.finish("parking_bays", col, [line, stop], smooth=False)


def scene_pad_night(scene):
    import pad as P
    pad = pad_night(scene)
    col = pad["col"]
    s64, s65 = S(64), S(65)
    vapor_drift(s64.a, s65.b)

    # ---- shot 64: the whole complex from the sea side, the rocket in its floodlights; a very slow push, nothing moves
    s = s64
    bt = s.beats[0]
    T = (44.0, 0.0, 50.0)
    cam = seq.shot_cam(scene, s, pose(T, 80.0, 334.0, -46.0, lens=35), pose(T, 80.5, 320.0, -46.0), clip=PAD_CLIP)
    assert (s.text, bt.text) == ("THURSDAY, MAY 28", "ABOUT 9 P.M.")
    seq.labels(cam, s.a + 70, [s.text, bt.text], [s.a + 3, bt.f], hide=s.b, cut=True, x=0.44, y=0.37, size=0.064, small=0.80, near=0.93, col=col, name="date", thick=0.06,
               follow=True, mat=seq.label_mat(0.9))

    # ---- shot 65: outside the closed gate. Empty parking bays under a road lamp, the amber beacon on the gate post
    #      turning (its beam sweeps the wet road and the gate), the pad behind. The camera comes down and in on the gate.
    s = s65
    bays = parking_bays(col)
    seq.only([bays], s.a, s.b)
    bx, by, bz = BEACON
    piv = e2f.empty("beacon_turn", BEACON, col)
    beam = P.spot("beacon_beam", BEACON, (bx + 10.0, by, bz - 1.6), BEAM_W, angle=46, blend=0.7, color=(1.0, 0.45, 0.05), col=col, radius=0.15)
    seq.reparent(beam, piv)
    RATE = 8.0                                             # degrees a frame: one turn in a second and a half
    seq.spin(piv, [(s.a, RATE), (s.b, RATE)])
    lamp_keys(beam, [(s.a - 1, 0.0), (s.a, BEAM_W), (s.b - 1, BEAM_W), (s.b, 0.0)])
    c0, c1 = (155.0, -6.5, 3.4), (143.0, -2.5, 1.8)
    cam = seq.shot_cam(scene, s, look(c0, (132.0, 6.0, 2.0), lens=24), look(c1, (130.0, 7.0, 3.4), lens=24), clip=PAD_CLIP)
    # the beacon's lens flares each time the beam comes round to the camera
    em = next(n for n in bpy.data.materials["beacon_amber"].node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
    base = em.default_value
    to_cam = math.degrees(math.atan2(c0[1] - by, c0[0] - bx))
    pts = [(s.a - 1, base)]
    for f in range(s.a, s.b):
        d = rad(RATE * (f - s.a) - to_cam)
        pts.append((f, base * (0.5 + 7.0 * max(0.0, math.cos(d)) ** 8)))
    seq.socket_keys(em, pts + [(s.b, base)], linear=True)
    assert s.text == "THE AREA: CLEARED, AS ALWAYS"
    seq.labels(cam, s.a + 70, ["THE AREA:", "CLEARED, AS ALWAYS"], [W("area", s.a) - 6, W("cleared", s.a) - 6], hide=s.b, cut=True, x=0.40, y=0.38, size=0.064, small=1.0,
               near=0.90, col=col, name="cleared", thick=0.06, follow=True, mat=seq.label_mat(0.9))


# ============================================================================= pad_fire: shots 66, 67

FIRE = [(0.0, (0.25, 0.015, 0.0, 1)), (0.30, (1.2, 0.20, 0.02, 1)), (0.55, (3.2, 0.95, 0.10, 1)), (0.80, (6.5, 2.8, 0.5, 1)), (1.0, (11.0, 7.0, 2.6, 1))]
CLIMB = (2.2, 1.5, 0.9)                 # shot 67: strengths of the three sheets of flame on the tank wall, inside out
PREVIS_VOLUMES = True                   # march through the volumes in fixed steps (Cycles' "biased" volumes): a third faster
                                        # here and the same picture at previs size; look at it again before the full-size render
CLIMB_W = 6.0e4                         # ... and the watts of each of the two lights that climb with them


def mat_climb(name, strength, front=6.0, scale=(0.22, 0.22, 0.085), seed=0.0, soft=7.0, face_pow=0.8, streak=0.8):
    """Fire that climbs a wall, as a see-through surface: tongues (noise stretched along Z) that run upward when the
    Mapping node "scroll" is keyed (its Location Z, downward), colored from dark red where the flame is thin to pale
    yellow in its thick middle. The flame exists only BELOW the Value node "front" (a height in the object's own
    coordinates) and is hottest just under it; "power" scales it. (After ch04.mat_fire, which runs down a nozzle.)"""
    import pad_fx as FX
    mat, nd, out = FX._bare(name)
    co = e2f.object_coords(nd)
    mp = nd.new("ShaderNodeMapping")
    mp.name = mp.label = "scroll"
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Location"].default_value = (seed, 0.7 * seed, 0.0)
    nd.l.new(co, mp.inputs["Vector"])
    tongues = nd.noise(1.0, 4.0, 0.6, mp.outputs["Vector"])
    lw = nd.new("ShaderNodeLayerWeight", inputs={"Blend": 0.5})
    core = nd.math("POWER", nd.math("SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), face_pow)
    st = nd.ramp(tongues, [(0.36, e2f.gray(0)), (0.62, e2f.gray(1))])
    body = nd.math("MULTIPLY", core, nd.math("ADD", 1.0 - streak, nd.math("MULTIPLY", st, streak)))
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    z = sep.outputs["Z"]
    power = value_node(nd, "power", 1.0)
    under = nd.math("SUBTRACT", value_node(nd, "front", front), nd.math("ADD", z, nd.math("MULTIPLY", nd.math("SUBTRACT", tongues, 0.5), 14.0)))   # a ragged top edge
    reach = nd.math("DIVIDE", under, soft, clamp=True)
    head = nd.math("ADD", 0.55, nd.math("MULTIPLY", nd.math("EXPONENT", nd.math("MULTIPLY", nd.math("MAXIMUM", under, 0.0), -1.0 / 16.0)), 1.3))   # hottest at the front
    alpha = nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("MULTIPLY", body, 1.5), reach), power, clamp=True)
    heat = nd.math("MULTIPLY", nd.math("MULTIPLY", core, nd.math("ADD", 0.30, nd.math("MULTIPLY", tongues, 0.95))), head, clamp=True)
    em = nd.new("ShaderNodeEmission")
    nd.l.new(nd.ramp(heat, FIRE), em.inputs["Color"])
    nd.l.new(nd.math("MULTIPLY", nd.math("MULTIPLY", power, strength), head), em.inputs["Strength"])
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(alpha, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "FRONT_BACK"
    return mat


def wall_sheet(name, r0, z0, z1, toward, span, col, mat, wave=0.25, seed=0.0, rings=70, segs=40):
    """A sheet standing off a round wall: part of a tube of radius about r0 from z0 to z1, `span` degrees wide,
    its middle facing `toward` (degrees from +X), bulging in and out a little. Casts no shadow."""
    verts, faces = [], []
    for i in range(rings + 1):
        z = z0 + (z1 - z0) * i / rings
        for k in range(segs + 1):
            a = rad(toward - span / 2 + span * k / segs)
            r = r0 * (1.0 + wave * 0.5 * (math.sin(z * 0.31 + seed + 3.0 * a) + 0.6 * math.sin(z * 0.83 + 2.1 * seed - 5.0 * a)) * (r0 - 3.5) / r0)
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(rings):
        for k in range(segs):
            p = i * (segs + 1) + k
            faces.append((p, p + 1, p + segs + 2, p + segs + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.visible_shadow = False
    return o


def scene_pad_fire(scene):
    import pad as P
    import pad_fx as FX
    pad = pad_night(scene)
    scene.cycles.volume_biased = PREVIS_VOLUMES            # the deluge's spray on top of the haze and the vapor: see PREVIS_VOLUMES
    col = pad["col"]
    DZ, R = P.DECK_Z, P.R
    s66, s67 = S(66), S(67)
    A, END = s66.a, s67.last
    vapor_drift(A, s67.b)
    rnd = random.Random(66)
    ob, mt = bpy.data.objects, bpy.data.materials

    # ---- the hotfire, as the set's HOTFIRE state builds it, brought on in time: the deluge's spray, then the seven
    #      flames (the middle one first), the jet down the trench, the steam rolling out toward the sea
    ig = W("engines", s66.a) - 4
    FX.hotfire(pad)
    for name in ("flame", "flame_core", "flame_jet", "steam", "steam_collar"):
        power_node(mt[name])
    steady_lights(scene, [mt[n] for n in ("flame", "flame_core", "flame_jet", "steam", "steam_collar")])
    spray = grow_from([ob["spray"]], (0.0, 0.0, DZ - 2.0), col, "spray_grow")
    e2f.visible(spray, ig - 40, None)
    seq.keys(spray, "scale", [(ig - 40, (0.10, 0.10, 0.05)), (ig - 6, (1.0, 1.0, 1.0))])
    for i, (x, y) in enumerate(P.ENGINES):
        e = grow_from([ob[f"flame_{i}"], ob[f"flame_core_{i}"]], (x, y, DZ - 0.25 - 2.25), col, f"flame_grow_{i}")
        f0 = ig + (0 if i == 0 else 1 + (i * 3) % 4)
        e2f.visible(e, ig, None)
        seq.keys(e, "scale", [(ig, (0.10, 0.10, 0.02)), (f0, (0.10, 0.10, 0.02)), (f0 + 3, (0.55, 0.55, 0.30)), (f0 + 8, (1, 1, 1.07)), (f0 + 14, (1, 1, 0.97)),
                              (f0 + 22, (1, 1, 1.03)), (END, (1, 1, 1.0))])
    jet = ob["flame_jet"]
    e2f.visible(jet, ig + 3, None)
    seq.keys(jet, "scale", [(ig + 3, (0.04, 0.5, 0.5)), (ig + 12, (0.45, 0.9, 0.9)), (ig + 30, (1.0, 1.0, 1.0)), (END, (1.03, 1.0, 1.0))])
    for name, lag in (("fire_key", 0), ("fire_trench", 4), ("fire_far", 12)):
        li = ob[name]
        w = li.data.energy
        lamp_keys(li, [(ig - 1, 0.0), (ig + lag, 0.0), (ig + lag + 6, w * 1.15)] + [(f, w * v) for f, v in flicker(rnd, ig + lag + 9, END, 0.88, 1.10)])
    for name in ("flame", "flame_core", "flame_jet"):
        seq.val_keys(mt[name], "power", [(ig, 0.5), (ig + 5, 1.2)] + flicker(rnd, ig + 8, END, 0.90, 1.10))
    cloud = grow_from([ob["steam_cloud"], ob["steam_buds"]], (0.0, -84.0, 1.0), col, "steam_grow")
    e2f.visible(cloud, ig + 8, None)
    seq.keys(cloud, "scale", [(ig + 8, (0.03, 0.02, 0.03)), (s66.last, (0.16, 0.20, 0.20)), (END, (0.36, 0.46, 0.44))])
    collar = grow_from([ob["steam_collar"]], (0.0, -2.0, 0.0), col, "collar_grow")
    e2f.visible(collar, ig + 3, None)
    seq.keys(collar, "scale", [(ig + 3, (0.10, 0.10, 0.05)), (ig + 30, (0.75, 0.75, 0.6)), (END, (1.0, 1.0, 1.0))])
    for name in ("steam", "steam_collar"):
        seq.val_keys(mt[name], "power", [(ig, 0.0), (ig + 14, 1.0)] + flicker(rnd, ig + 18, END, 0.90, 1.10, 4))

    # ---- shot 66: the base of the rocket from the sea side, looking into the trench; a slow push as they light
    s = s66
    T = (0.0, -1.0, 0.6)
    cam = seq.shot_cam(scene, s, pose(T, 68.5, 41.5, 6.4, lens=24), pose((0.0, -1.0, 0.2), 67.0, 35.0, 5.9), clip=(0.1, 40000.0))
    lines = ["IN THE VIDEO:", "THE ENGINES", "APPEAR TO LIGHT"]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.a + 50, lines, [W("In", s.a) + 2, W("engines", s.a) - 6, W("appear", s.a) - 6], hide=s.b, cut=True, x=0.60, y=0.435, size=0.052, small=1.0, near=0.80,
               col=col, name="video", thick=0.06, follow=True, edge=0.06, gap=1.15, mat=seq.label_mat(1.6))   # kept in the dark sky above the steam

    # ---- shot 67: fire on the outside of the tank wall, on the side the camera sees, climbing fast; two lights climb
    #      with it and paint the hull, the tower and the strongback orange. The camera tilts up after it.
    s = s67
    eye0, eye1 = (64.0, 54.0, 3.2), (61.0, 51.5, 3.4)
    toward = math.degrees(math.atan2(eye0[1], eye0[0]))
    f_lick = s.a - 10                                      # it starts at the foot in the last frames of shot 66
    Z0, Z1 = DZ + 1.0, 96.0
    front = [(f_lick, Z0 + 1.0), (s.a, 15.0), (s.a + 24, 33.0), (s.a + 48, 55.0), (s.last, 84.0)]
    sheets = []
    for k, (dr, span, seed, power) in enumerate(((0.35, 230.0, 0.0, CLIMB[0]), (1.0, 190.0, 3.7, CLIMB[1]), (1.9, 150.0, 7.1, CLIMB[2]))):
        m = mat_climb(f"climb_{k}", power, seed=seed, face_pow=0.7 + 0.25 * k)
        o = wall_sheet(f"climb_{k}", R + dr, Z0, Z1, toward + (-8.0, 10.0, -4.0)[k], span, col, m, seed=seed)
        e2f.visible(o, f_lick, None)
        seq.val_keys(m, "front", [(f, z + 2.5 * k) for f, z in front], linear=True)
        seq.val_keys(m, "power", [(f_lick, 0.0), (s.a, 1.0)] + flicker(rnd, s.a + 3, s.last, 0.85, 1.15))
        sock = m.node_tree.nodes["scroll"].inputs["Location"]          # the tongues run up at about 25 m/s
        for f, v in ((f_lick, 0.0), (s.b, -(s.b - f_lick) * (25.0 / 30.0) * 0.085 * (1.0 + 0.2 * k))):
            sock.default_value = (seed, 0.7 * seed, v)
            sock.keyframe_insert("default_value", frame=f)
        seq.set_linear(m.node_tree, {f_lick})
        sheets.append(o)
    out = Vector((math.cos(rad(toward)), math.sin(rad(toward)), 0.0))
    for k, (side, lag) in enumerate(((-38.0, 4.0), (34.0, 9.0))):
        d = Vector((math.cos(rad(toward + side)), math.sin(rad(toward + side)), 0.0))
        li = P.point(f"climb_light_{k}", (0, 0, 0), 0.0, (1.0, 0.50, 0.16), 2.5, col)
        seq.keys(li, "location", [(f, tuple(d * (R + 9.0) + Vector((0, 0, max(Z0, z - lag))))) for f, z in front], linear=True)
        lamp_keys(li, [(f_lick - 1, 0.0), (f_lick, 0.0), (s.a, CLIMB_W * 0.5)] + [(f, CLIMB_W * v) for f, v in flicker(rnd, s.a + 4, s.last, 0.8, 1.2)])
    cam = seq.shot_cam(scene, s, look(eye0, tuple(out * 1.0 + Vector((0, 0, 25.0))), lens=24), look(eye1, tuple(out * 1.0 + Vector((0, 0, 45.0))), lens=24), clip=PAD_CLIP)
    assert s.text == "FLAMES CLIMB THE OUTSIDE"
    seq.labels(cam, s.a + 40, ["FLAMES CLIMB", "THE OUTSIDE"], [W("Flames", s.a) + 2, W("outside", s.a) - 8], hide=s.b, cut=True, x=-0.50, y=0.36, size=0.066, small=1.0,
               near=0.85, col=col, name="climb", thick=0.06, follow=True, edge=0.05, mat=seq.label_mat(0.9))


# ============================================================================= pad_far: shots 68, 71, 72

FAR_T = (0.0, 0.0, 190.0)               # what chapter 1's shot 4 looks at from the far bank, and from how far (the same place)
FAR_AZ, FAR_DIST, FAR_H = 104.0, 2700.0, -186.0
MOON_W = 3.0                            # the moon on the smoke (a sun lamp that lights only the smoke; see moon_on)
SMOKE = (0.36, 0.37, 0.40)              # the smoke's color in that light
SIGN_Y = -446.0                         # shots 71-72: the letters stand at the pad's waterline
SIGN_EM = 115.0                         # ... this many meters to the em (capitals about 82 m tall)
SIGN_GLOW = 5.0                         # ... and glow this strongly
SIGN_DIM = 0.02                         # ... a word whose lamps are not on yet glows this much of that


def pad_far(scene, cam_xy):
    """The complex at night as the witnesses across the water saw it: the set's FIREBALL state (pad_states.build),
    but with the rocket still standing in its floodlights (the shot starts before the explosion).
    Returns the pad dict; pad["flood_lamps"] are the flood lamps."""
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24
    pad = P.build_pad("NIGHT", te="back")
    col = pad["col"]
    FX.dressing(pad, night=True)
    P.night_sky(scene, (0.004, 0.006, 0.014), stars=0.6, clouds=0.0)
    P.practicals(pad, 1.0)
    lamps = [P.spot(f"flood_{i}", (x * 0.97, y * 0.97, z), (0, 0, 40), 2.6e5, angle=62, blend=0.6, color=(1.0, 0.95, 0.86), col=col, radius=1.5)
             for i, (x, y, z) in enumerate(pad["floods"])]                                    # as pad.light_state("NIGHT")
    lamps.append(P.spot("tower_light", (-22, 0, 112), (-6, 0, 40), 5.0e4, angle=50, color=(0.85, 0.92, 1.0), col=col, radius=1.0))
    pad["flood_lamps"] = lamps
    FX.haze(col, 0.00003, (0.9, 0.9, 1.0))
    FX.fireball(pad)
    FX.cloud_deck(col, color=(0.05, 0.05, 0.055), glow_at=(0.0, 0.0), glow=1.0, reach=400.0, glow_color=(1.0, 0.32, 0.07))
    FX.far_shore(col, cam_xy, (0.0, 0.0), pad["M"])
    FX.bloom(scene)
    return pad


def moon_on(objs, col, watts=MOON_W):
    """Moonlight for the smoke only: a sun lamp, low in the west (from the left of the far bank's view and a little
    from behind the smoke), that lights nothing but these objects (light linking), so the night around them stays
    as dark as the set made it. Returns the lamp object."""
    sun = bpy.data.lights.new("moon", "SUN")
    sun.energy, sun.color, sun.angle = watts, (0.62, 0.74, 1.0), rad(1.0)
    o = e2f.link(bpy.data.objects.new("moon", sun), col)
    o.rotation_euler = (rad(62), 0, rad(-112))
    only = bpy.data.collections.new("moonlit")
    for ob in objs:
        only.objects.link(ob)
    o.light_linking.receiver_collection = only
    return o


def cool_and_fade(mat):
    """Two more handles on a pad_fx.mat_billow fire: "cool" is taken off its heat before the color ramp (the crowns
    of the billows go dark first, the creases last), "alpha" thins the whole surface. (After ch04.model_fireball.)"""
    nd = e2f.Nodes(mat.node_tree)
    least = next(n for n in nd.n if n.type == "MATH" and n.operation == "MINIMUM")
    nd.l.new(nd.math("SUBTRACT", least.inputs[0].links[0].from_socket, value_node(nd, "cool", 0.0)), least.inputs[0])
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    mix = out.inputs["Surface"].links[0].from_node
    nd.l.new(nd.math("MULTIPLY", mix.inputs[0].links[0].from_socket, value_node(nd, "alpha", 1.0)), mix.inputs[0])
    return mat


def fade_node(mat, name="alpha"):
    """A Value node that thins a pad_fx.mat_smoke or mat_billow surface (1 = as built)."""
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    mix = out.inputs["Surface"].links[0].from_node
    nd.l.new(nd.math("MULTIPLY", mix.inputs[0].links[0].from_socket, value_node(nd, name, 1.0)), mix.inputs[0])
    return mat


def flash_card(cam, col, name="flash"):
    """A sheet of light in front of the lens (the camera sees it; it lights nothing): the Value node "power" is the
    light it adds to the whole picture. About 20 is a white frame."""
    import pad_fx as FX
    mat, nd, out = FX._bare(name)
    em = nd.new("ShaderNodeEmission", inputs={"Color": e2f.rgba(1.0, 0.97, 0.90)})
    nd.l.new(value_node(nd, "power", 0.0), em.inputs["Strength"])
    tr = nd.new("ShaderNodeBsdfTransparent")
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(tr.outputs[0], add.inputs[0])
    nd.l.new(em.outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "NONE"
    o = e2f.box(name, (6.0, 4.0, 0.001), (0, 0, 0), col, mat, bevel=0)
    o.parent = cam.rig.cam
    o.location = (0, 0, -1.2)
    for attr in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(o, attr, False)
    return o, mat


def sea_motion(sea, a, b, shake_at=None):
    """The far water is never still: its chop and swell slide slowly from frame a to b. From shake_at the surface
    shudders (the chop jumps back and forth by a fraction of a wave, and stands a little steeper), so the reflections
    lying on it shake; it dies away over a few seconds."""
    nodes = sea.node_tree.nodes
    maps = {round(n.inputs["Scale"].default_value[0], 3): n for n in nodes if n.type == "MAPPING"}
    chop, swell = maps[0.1].inputs["Location"], maps[0.01].inputs["Location"]
    bump = next(n for n in nodes if n.type == "BUMP").inputs["Strength"]
    b0 = 0.4
    for f in range(a, b + 1):
        k = quake(f, shake_at, 3.0, 22.0, 26.0) if shake_at is not None else 0.0
        chop.default_value = (0.34 * k * math.sin(f * 1.9) + 0.004 * f, -0.011 * f + 0.30 * k * math.sin(f * 2.6 + 1.0), 0.0)
        chop.keyframe_insert("default_value", frame=f)
        swell.default_value = (0.03 * k * math.sin(f * 0.9), -0.0012 * f, 0.0)
        swell.keyframe_insert("default_value", frame=f)
        bump.default_value = b0 * (1.0 + 0.9 * k)
        bump.keyframe_insert("default_value", frame=f)


def mat_sign(name, strength):
    """The lit letters: plain light. Value nodes: "power" (0 = the lamps are off and the letter is a black shape,
    1 = lit) and "fire" (0 = warm white lamps, 1 = orange, lit by fire)."""
    import pad_fx as FX
    mat, nd, out = FX._bare(name)
    fire = value_node(nd, "fire", 0.0)
    em = nd.new("ShaderNodeEmission")
    nd.l.new(nd.mix(fire, e2f.rgba(1.0, 0.86, 0.62), e2f.rgba(1.0, 0.27, 0.03)), em.inputs["Color"])
    nd.l.new(nd.math("MULTIPLY", value_node(nd, "power", 0.0), strength), em.inputs["Strength"])
    nd.l.new(em.outputs[0], out.inputs["Surface"])
    mat.cycles.emission_sampling = "FRONT_BACK"
    return mat


def text_width(body, em):
    """How wide a line of the bold font is at `em` meters to the em."""
    cu = bpy.data.curves.new("measure", "FONT")
    cu.body = body
    try:
        cu.font = bpy.data.fonts.load(e2f.FONT_BOLD, check_existing=True)
    except RuntimeError:
        pass
    cu.size = em
    o = e2f.link(bpy.data.objects.new("measure", cu))
    bpy.context.view_layer.update()
    w = o.dimensions.x
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    return w


def lit_sign(col, rows, em, x_left, y, z0, pitch=1.14, name="sign"):
    """Rows of words as standing letters that face -Y, each word with its own lamp material (mat_sign), the last
    row on the ground at z0 and the others above it. rows = [[word, ...], ...]. Returns (objects, [material per
    word, in reading order])."""
    objs, mats = [], []
    for r, words in enumerate(rows):
        body = " ".join(words)
        t = e2f.text(f"{name}_{r}", body, em, (x_left, y, z0 + (len(rows) - 1 - r) * em * pitch), 0.0, col, None, extrude=em * 0.045, align="LEFT")
        t.visible_shadow = False
        cu = t.data
        i = 0
        for w in words:
            m = mat_sign(f"{name}_{len(mats)}", SIGN_GLOW)
            cu.materials.append(m)
            slot = len(cu.materials) - 1
            for _ in w:
                cu.body_format[i].material_index = slot
                i += 1
            i += 1                                         # the space after the word
            mats.append(m)
        objs.append(t)
    return objs, mats


def scene_pad_far(scene):
    import numpy as np
    import pad as P
    import pad_fx as FX
    s68, s71, s72 = S(68), S(71), S(72)
    CX, CY = FAR_T[0] + FAR_DIST * math.cos(rad(FAR_AZ)), FAR_T[1] - FAR_DIST * math.sin(rad(FAR_AZ))
    EYE = (CX, CY, FAR_T[2] + FAR_H)                       # on the far bank, 4 m above the water
    pad = pad_far(scene, (CX, CY))
    col = pad["col"]
    ob, mt = bpy.data.objects, bpy.data.materials
    rnd = random.Random(68)
    A, END = s68.a, s72.last
    pause = next(p for p in CH._timeline["pauses"] if s68.a <= CH.L(p["videoFrame"]) < s68.b)
    H0 = CH.L(pause["videoFrame"])                         # the music-only hold: the glow dims to a smoke column
    H1 = H0 + round(pause["seconds"] * CH.fps)
    t0 = W("goes", s68.a) - 3                              # the frame the sky goes white
    GONE = s68.b + 44                                      # the last of the fireball's smoke has thinned away (off screen, during shots 69-70)

    # ---- shot 68 (SHOWPIECE): one slow push from the bank
    cam = seq.shot_cam(scene, s68, pose(FAR_T, FAR_AZ, FAR_DIST, FAR_H, lens=45), pose(FAR_T, FAR_AZ + 0.10, FAR_DIST - 6.0, FAR_H + 0.6, lens=48.5), clip=PAD_CLIP)

    # before: the rocket stands in its floodlights, small on the far shore; fire is already climbing it and the
    # test's steam rolls toward the water, lit from inside (what shots 66-67 showed from close by)
    seq.cut_off(pad["rocket"], t0)
    for li in pad["flood_lamps"]:
        w = li.data.energy
        lamp_keys(li, [(A, w), (t0 - 1, w), (t0, 0.0)])
    climb_m = mat_light("far_climb", (1.0, 0.50, 0.16), 26.0, 1.4, taper=0.6)
    climb = FX.glow_ball("far_climb", (2.0, -3.0, 44.0), 8.5, climb_m, col, 4.6)
    seq.only([climb], A, t0)
    seq.keys(climb, "scale", [(A, (7.0, 7.0, 10.0)), (t0 - 1, (9.5, 9.5, 46.0))], linear=True)
    seq.keys(climb, "location", [(A, (2.0, -3.0, 16.0)), (t0 - 1, (2.0, -3.0, 50.0))], linear=True)
    seq.val_keys(climb_m, "power", flicker(rnd, A, t0, 0.75, 1.25, 2))
    rng = np.random.default_rng(11)
    stops = [(0.0, (0.0, 0.0, 0.0)), (0.25, (0.25, 0.07, 0.015)), (0.55, (1.0, 0.42, 0.12)), (1.0, (1.0, 0.85, 0.6))]
    c1, r1, t1 = FX.plume(rng, (0, -80, 3), (0, -1, 0.10), 230, 9, 44, 70, spread=0.55, rise=64, curl=0.35)
    c1[:, 2] = np.maximum(c1[:, 2], r1 * 0.25)
    steam_m = FX.mat_billow("far_steam", (0.80, 0.80, 0.80), glow=1.9, glow_stops=stops, src=(0, -78, 6), reach=85.0, soft=0.22, through=0.55, valley_w=0.55,
                            heat_w=0.75, grain=0.035)
    steam = grow_from([FX.billows("far_steam", c1, r1, col, steam_m, seed=3, heat=np.clip(1.0 - t1 * 1.5, 0.0, 1.0))], (0.0, -84.0, 1.0), col, "far_steam_grow")
    seq.only([steam], A, t0)
    seq.keys(steam, "scale", [(A, (0.62, 0.70, 0.66)), (t0 - 1, (0.80, 0.94, 0.88))], linear=True)
    test = P.point("far_test_fire", (0, -100, 14.0), 0.0, (1.0, 0.60, 0.30), 10.0, col)
    lamp_keys(test, [(f, 6.0e5 * v) for f, v in flicker(rnd, A, t0 - 1, 0.85, 1.15)] + [(t0, 0.0)])

    # the flash: one white frame (a real one-frame jump: frame t0 - 1 is the night, frame t0 is white), then the
    # white drains away over half a second and the fireball is there
    card, flash = flash_card(cam, col)
    seq.only([card], t0, t0 + 20)
    seq.val_keys(flash, "power", [(t0 - 1, 0.0), (t0, 24.0), (t0 + 1, 7.0), (t0 + 2, 3.2), (t0 + 3, 1.8), (t0 + 4, 1.1), (t0 + 6, 0.5), (t0 + 9, 0.18), (t0 + 13, 0.04),
                                  (t0 + 17, 0.0)], linear=True)

    # the fireball: the set's own (pad_fx.fireball), with handles to bring it on and let it die. Its halos and its
    # white-hot heart become lights that only add (the set's hide what is behind their middle once they dim).
    fire = cool_and_fade(power_node(mt["fire"]))
    for n in fire.node_tree.nodes:                         # once it has cooled it is smoke, not soot
        if n.type in ("BSDF_DIFFUSE", "BSDF_TRANSLUCENT"):
            n.inputs["Color"].default_value = (*[c * 0.55 for c in SMOKE], 1.0)
    for name in ("spark", "cloud_deck"):
        power_node(mt[name])
    glows = {}
    for name, color, strength, power in (("fire_heart", (1.0, 0.88, 0.64), 40.0, 1.6), ("fire_halo_a", (1.0, 0.36, 0.08), 0.14, 3.2), ("fire_halo_b", (1.0, 0.30, 0.07), 0.022, 3.0)):
        glows[name] = mat_light("far_" + name, color, strength, power)
        ob[name].data.materials[0] = glows[name]
    col_m = mat_light("fire_column", (1.0, 0.62, 0.32), 0.6, 5.0, taper=1.6)
    column = FX.glow_ball("fire_column", (0.0, 0.0, 345.0), 120.0, col_m, col, 3.0)
    rise = grow_from([column], (0.0, 0.0, 0.0), col, "column_rise")
    grow = grow_from([ob["fireball"], ob["fire_halo_a"], ob["fire_halo_b"], ob["fire_scraps"]], (0.0, 0.0, 0.0), col, "blast_grow")
    heart = ob["fire_heart"]
    for o in (grow, rise, heart):
        e2f.visible(o, t0, None)
    # it bursts out, then swells and rises (it stretches upward, and its bright heart climbs through it)
    seq.keys(grow, "scale", [(t0, (0.30, 0.30, 0.26)), (t0 + 5, (0.56, 0.56, 0.52)), (t0 + 16, (0.80, 0.80, 0.82)), (t0 + 44, (0.98, 0.98, 1.12)), (H0, (1.06, 1.06, 1.34)),
                             (H1, (1.15, 1.15, 1.62)), (GONE, (1.24, 1.24, 1.80))])
    seq.keys(heart, "location", [(t0, (0.0, 0.0, 30.0)), (t0 + 16, (0.0, 0.0, 52.0)), (H0, (6.0, 0.0, 190.0)), (H1, (16.0, 0.0, 330.0))])
    seq.keys(heart, "scale", [(t0, (40.0,) * 3), (t0 + 10, (64.0,) * 3), (H0, (52.0,) * 3), (H1, (34.0,) * 3)])
    seq.keys(rise, "scale", [(t0, (0.5, 0.5, 0.05)), (t0 + 12, (0.9, 0.9, 0.34)), (H0 - 8, (1.0, 1.0, 1.0)), (H1, (1.1, 1.1, 1.16))])
    K = {   # brightness against the set's still (1.0): the flash, the burn, the fade through the hold, the embers after
        fire: [(t0, 3.0), (t0 + 10, 1.9), (t0 + 40, 1.0), (H0, 0.62), (H0 + 38, 0.26), (H1, 0.09), (GONE, 0.0)],
        glows["fire_heart"]: [(t0, 4.0), (t0 + 12, 2.0), (t0 + 40, 1.0), (H0, 0.40), (H0 + 30, 0.05), (H0 + 50, 0.0)],
        glows["fire_halo_a"]: [(t0, 26.0), (t0 + 5, 30.0), (t0 + 16, 6.0), (t0 + 44, 1.5), (H0, 0.9), (H0 + 38, 0.34), (H1, 0.10), (GONE, 0.03)],
        glows["fire_halo_b"]: [(t0, 34.0), (t0 + 5, 40.0), (t0 + 16, 7.0), (t0 + 44, 1.5), (H0, 0.9), (H0 + 38, 0.34), (H1, 0.10), (GONE, 0.03)],
        mt["spark"]: [(t0, 0.0), (t0 + 10, 1.5), (t0 + 44, 1.0), (H0, 0.15), (H0 + 20, 0.0)],
        mt["cloud_deck"]: [(t0, 7.0), (t0 + 5, 9.0), (t0 + 16, 2.6), (t0 + 44, 1.1), (H0, 0.7), (H0 + 38, 0.30), (H1, 0.10), (GONE, 0.03)],
        col_m: [(t0, 0.5), (t0 + 6, 6.0), (t0 + 30, 4.2), (t0 + 52, 2.4), (H0, 1.3), (H0 + 38, 0.40), (H1, 0.07), (GONE, 0.0)],
    }
    for m, pts in K.items():
        seq.val_keys(m, "power", [(A, 0.0), (t0 - 1, 0.0)] + pts, linear=True)
    seq.val_keys(fire, "cool", [(t0, 0.0), (t0 + 40, 0.06), (H0, 0.30), (H0 + 38, 0.62), (H1, 0.95), (GONE, 1.3)])
    seq.val_keys(fire, "alpha", [(t0, 1.0), (H0, 1.0), (H0 + 40, 0.50), (H1, 0.12), (s68.b, 0.07), (GONE, 0.0)])
    seq.cut_off(grow, GONE + 1)
    seq.cut_off(ob["fire_scraps"], H0 + 21)
    steady_lights(scene, [fire, mt["spark"], mt["cloud_deck"], steam_m])
    for name in ("blast", "blast_low"):
        w = ob[name].data.energy
        lamp_keys(ob[name], [(A, 0.0), (t0 - 1, 0.0), (t0, w * 9.0), (t0 + 5, w * 9.0), (t0 + 16, w * 2.6), (t0 + 44, w), (H0, w * 0.55), (H0 + 38, w * 0.2), (H1, w * 0.05),
                             (GONE, w * 0.012)] + [(f, w * 0.012 * v) for f, v in flicker(rnd, s71.a, END, 0.7, 1.4, 4)])

    # what is left: a column of smoke climbing out of the pad, pale where the moon catches it, and fires on the
    # ground at its foot. It is growing all through the hold and stands there in shots 71-72.
    smoke_m = fade_node(FX.mat_smoke("far_smoke", SMOKE, alpha=0.94, soft=0.5, tear=0.016, thin=0.30))
    plume = FX.smoke_plume("far_smoke", (0.0, -2.0, 2.0), 690.0, 22.0, 128.0, col, smoke_m, drift=(175.0, -40.0), seed=5, rings=120, segs=32, wobble=0.45, lump=0.5)
    moon = moon_on([plume, ob["fireball"]], col)
    lamp_keys(moon, [(s68.b, MOON_W), (s71.a, MOON_W * 0.6)])      # less of it behind the letters (it changes off screen)
    smoke = grow_from([plume], (0.0, -2.0, 2.0), col, "smoke_grow")
    e2f.visible(smoke, t0 + 12, None)
    seq.keys(smoke, "scale", [(t0 + 12, (0.9, 0.9, 0.10)), (t0 + 44, (1.0, 1.0, 0.30)), (H0, (1.0, 1.0, 0.52)), (H1, (1.0, 1.0, 0.80)), (GONE, (1.0, 1.0, 0.97)),
                              (s71.a, (1.0, 1.0, 1.0)), (END, (1.01, 1.01, 1.03))])
    seq.val_keys(smoke_m, "alpha", [(t0 + 12, 0.0), (t0 + 40, 0.75), (H0, 1.0)])
    drift_noise(smoke_m, t0, END + 1, (0.0, 0.0, -(END + 1 - t0) * 0.20))          # its texture climbs through it
    ember_m = mat_light("far_embers", (1.0, 0.42, 0.10), 2.2, 3.2)
    embers = FX.glow_ball("far_embers", (0.0, -6.0, 22.0), 84.0, ember_m, col, 0.55)
    e2f.visible(embers, H0 - 30, None)
    seq.val_keys(ember_m, "power", [(H0 - 30, 0.0), (H0 + 20, 0.5), (H1, 1.0)] + flicker(rnd, H1 + 3, END, 0.75, 1.25))
    burn = P.point("far_embers_light", (0.0, -10.0, 26.0), 0.0, (1.0, 0.50, 0.18), 14.0, col)
    lamp_keys(burn, [(H0 - 30, 0.0), (H1, 2.6e5)] + [(f, 2.6e5 * v) for f, v in flicker(rnd, H1 + 3, END, 0.75, 1.25)])

    # the water: always moving a little; the blast makes the reflections on it shake
    for a, b, at in ((s68.a, s68.b, t0 + 2), (s71.a, s72.b, None)):
        sea_motion(pad["M"]["sea"], a, b, at)

    # ---- shots 71-72: the statement stands along the pad's shore as two rows of lit letters; "anomaly" ends the
    #      upper row, in front of the pad. Each word's lamps come on as it is spoken.
    s = s71
    quote, who = s.text.split(" · ")
    words = quote.split(" ")
    rows = [words[:4], words[4:]]
    KEEP = 3                                               # the word that stays lit in shot 72
    assert who == "BLUE ORIGIN, MAY 28" and words[KEEP].upper() == S(72).text == "ANOMALY" and " ".join(rows[0] + rows[1]) == quote
    w_row, w_word = text_width(" ".join(rows[0]), SIGN_EM), text_width(words[KEEP], SIGN_EM)
    x_fire = CX + (0.0 - CX) * (SIGN_Y - CY) / (0.0 - CY)   # where the line of sight to the pad crosses the letters' row
    x_left = x_fire + w_word / 2 - w_row                   # so the word that ends the upper row stands in front of the fire
    signs, sign_m = lit_sign(col, rows, SIGN_EM, x_left, SIGN_Y, 0.5)
    seq.only(signs, s71.a, s72.b)
    w_all = max(w_row, text_width(" ".join(rows[1]), SIGN_EM))
    mid_x = x_left + w_all / 2
    at = s.a
    for i, (wd, m) in enumerate(zip(words, sign_m)):
        at = W(wd, at)
        f = at - 2
        seq.val_keys(m, "power", [(s.a, SIGN_DIM), (f, SIGN_DIM), (f + 2, 1.35), (f + 5, 0.9), (f + 8, 1.0)], linear=True)
    cam71 = seq.shot_cam(scene, s, look(EYE, (mid_x, SIGN_Y, 112.0), lens=45), look((EYE[0] + 4.0, EYE[1] + 1.0, EYE[2] + 0.3), (mid_x + 8.0, SIGN_Y, 118.0), lens=48.5), clip=PAD_CLIP)
    seq.labels(cam71, s.a + 100, who, W("statement", s.a) - 6, hide=s.b, cut=True, x=-0.50, y=0.37, size=0.056, near=0.93, col=col, name="who", thick=0.06, follow=True,
               mat=seq.label_mat(0.9), style="classic")      # shots 71-72 stay exactly as rendered (the owner, 2026-12-30)

    # ---- shot 72: closer. The lamps go out word by word; one word is left, orange in the light of the fire behind it
    s = s72
    bt = s.beats[0]
    order = [i for i in range(len(words)) if i != KEEP]
    rnd.shuffle(order)
    for n, i in enumerate(order):
        f = s.a + 9 + 3 * n
        seq.val_keys(sign_m[i], "power", [(f, 1.0), (f + 1, 0.45), (f + 2, 0.7), (f + 4, 0.0)], linear=True)
    f_or = s.a + 12
    seq.val_keys(sign_m[KEEP], "fire", [(f_or, 0.0), (f_or + 24, 1.0)])
    seq.val_keys(sign_m[KEEP], "power", [(f_or, 1.0), (f_or + 24, 0.22)] + flicker(rnd, f_or + 27, s.last, 0.17, 0.27))   # dimmer, so the orange keeps its color
    row_z = 0.5 + SIGN_EM * 1.14 + SIGN_EM * 0.36           # the middle of the upper row's letters
    cam72 = seq.shot_cam(scene, s, look(EYE, (x_fire - 24.0, SIGN_Y, row_z - 4.0), lens=92), look((EYE[0] + 3.0, EYE[1], EYE[2] + 0.2), (x_fire - 4.0, SIGN_Y, row_z + 6.0), lens=102),
                         clip=PAD_CLIP)
    assert bt.text == "THE HARDEST-WORKING WORD IN AEROSPACE"
    seq.labels(cam72, s.last - 8, ["THE HARDEST-WORKING WORD", "IN AEROSPACE"], [bt.f, bt.f + 8], hide=s.b, cut=True, x=-0.42, y=0.38, size=0.058, small=1.0, near=0.93, col=col,
               name="hardest", thick=0.06, follow=True, edge=0.05, mat=seq.label_mat(0.9), style="classic")


# ============================================================================= table_florida: shot 69


def scene_table_florida(scene):
    import table
    fl = table.state_florida()                             # the bright room, the relief on its dark board, the point of light at the Cape
    col = bpy.data.collections["table"]
    s = S(69)
    ring, (g_sea, g_land, bead), cape = fl["ring"], fl["glows"], fl["light"]
    f0 = s.a + 3
    # the ring starts at the Cape and spreads across the peninsula (0.1 m on the model is about 110 km), fading as it goes
    seq.keys(ring, "scale", [(s.a, (0.010,) * 3), (f0, (0.010,) * 3), (s.last, (0.30,) * 3)], linear=True)
    for g in (g_sea, g_land):
        seq.socket_keys(g, [(s.a, 0.0), (f0, 0.0), (f0 + 8, 0.80), (f0 + 40, 0.55), (s.last, 0.34)])
    seq.socket_keys(bead, [(s.a, 40.0), (f0, 40.0), (f0 + 4, 260.0), (f0 + 26, 70.0), (s.last, 50.0)])
    seq.keys(cape.data, "energy", [(s.a, 0.5), (f0, 0.5), (f0 + 4, 3.0), (f0 + 26, 0.9), (s.last, 0.7)])
    cam = seq.shot_cam(scene, s, pose((0.04, -0.12, 0.0), 90.0, 0.97, 1.24, lens=32, fstop=2.8), pose((0.06, -0.10, 0.0), 88.0, 0.88, 1.13))
    lines = ["SEEN ACROSS", "A WIDE STRETCH", "OF FLORIDA"]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.a + 50, lines, [W("seen", s.a) - 3, W("wide", s.a) - 5, W("Florida", s.a) - 5], hide=s.b, cut=True, x=-0.27, y=0.08, size=0.058, small=1.0, near=0.10,
               col=col, name="seen", thick=0.06, follow=True, mat=seq.label_mat(0.9))   # warm white, and all of it over the board's dark sea (the room around it is bright)


# ============================================================================= desk_night: shot 70

NIGHT = dict(lamp=3.2, moon=7.0, sky=0.10, world=0.07)     # the desk at night: lamp watts, moonlight watts, the window's glow, the room's ambient light (of daylight's)


def mat_ripple(dp, level=0.068, name="water_rippled"):
    """The glass's water, with rings standing on its surface: Value nodes "ripple" (how high, 0..1) and "phase"
    (key it upward and the rings run outward)."""
    mat = dp.mat("water").copy()
    mat.name = name
    nd = e2f.Nodes(mat.node_tree)
    bsdf = next(n for n in nd.n if n.type == "BSDF_PRINCIPLED")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    d = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", sep.outputs["X"], sep.outputs["X"]), nd.math("MULTIPLY", sep.outputs["Y"], sep.outputs["Y"])))
    wave = nd.math("SINE", nd.math("SUBTRACT", nd.math("MULTIPLY", d, 2 * math.pi / 0.0110), value_node(nd, "phase", 0.0)))
    top = nd.math("GREATER_THAN", sep.outputs["Z"], level - 0.0005)        # only its top face: the sides stay smooth
    nd.set(bsdf, "Normal", nd.bump(nd.math("MULTIPLY", nd.math("MULTIPLY", wave, top), value_node(nd, "ripple", 0.0)), strength=1.0, distance=0.0012))
    return mat


def scene_desk_night(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, planner=False, dressing="back", mug_at=(0.62, 0.06), lamp=NIGHT["lamp"], daylight=NIGHT["moon"])   # no year planner: the words stand on that wall
    col, z = D["col"], D["top"]
    # night, with the handles the set has: the big soft window light becomes moonlight, the sky in the window goes
    # dark, the room's ambient light drops
    D["lights"]["window"].color = (0.50, 0.64, 1.0)
    sky = next(n for n in bpy.data.materials["window_sky"].node_tree.nodes if n.type == "EMISSION")
    sky.inputs["Strength"].default_value = NIGHT["sky"]
    sky.inputs["Color"].default_value = (0.16, 0.26, 0.60, 1)
    bg = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Strength"].default_value = desk.WORLD[1] * NIGHT["world"]
    s = S(70)
    GX, GY = -0.52, -0.16
    glass = dp.water_glass().at(GX, GY, z)
    water = glass["water"]
    ripple = mat_ripple(dp)
    water.data.materials[0] = ripple

    # the shaking arrives as "homes shook" is said, and dies away
    f0 = W("homes", s.a) - 5
    q = lambda f: quake(f, f0, 5.0, 34.0, 30.0)  # noqa: E731
    seq.val_keys(ripple, "phase", [(s.a, 0.0), (s.b, (s.b - s.a) * 0.75)], linear=True)
    seq.val_keys(ripple, "ripple", [(f, q(f)) for f in range(s.a, s.b, 2)], linear=True)
    lamp, arm, pane = D["lamp"], bpy.data.objects["lamp_arm"], bpy.data.objects["window_pane"]
    yaw0, y0 = arm.rotation_euler.z, pane.location.y
    for f in range(s.a, s.b):
        k = q(f)
        t = f - f0
        # the lamp rocks on its foot and its arm swings (slow), the pane buzzes in its frame (fast), the glass creeps
        e2f.key(lamp, "rotation_euler", f, (rad(2.0) * k * math.sin(t * 0.52), rad(1.5) * k * math.sin(t * 0.43 + 1.0), 0.0))
        e2f.key(arm, "rotation_euler", f, yaw0 + rad(2.4) * k * math.sin(t * 0.37 + 0.5), 2)
        e2f.key(pane, "rotation_euler", f, (rad(0.5) * k * math.sin(t * 2.3), 0.0, rad(0.35) * k * math.sin(t * 1.9 + 0.7)))
        e2f.key(pane, "location", f, y0 + 0.0016 * k * math.sin(t * 2.3), 1)
        e2f.key(glass.root, "location", f, (GX + 0.0009 * k * math.sin(t * 1.7), GY + 0.0007 * k * math.sin(t * 2.1 + 0.4), z))
    # from a little above the desk, so the water's surface shows: the glass in the lamp's pool, the lamp over it,
    # the window behind to the left; a slow push toward the glass
    eye0, eye1 = (0.020, -0.660, z + 0.240), (-0.088, -0.560, z + 0.225)
    cam = seq.shot_cam(scene, s, look(eye0, (-0.57, 0.02, z + 0.080), lens=24, fstop=4.0), look(eye1, (-0.57, 0.02, z + 0.085), lens=24, fstop=4.0), clip=(0.03, 60.0))
    lines = ["NEARBY:", "HOMES SHOOK,", "WINDOWS RATTLED"]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.a + 50, lines, [W("Nearby", s.a) + 2, W("homes", s.a) - 5, W("windows", s.a) - 5], hide=s.b, cut=True, x=0.56, y=0.435, size=0.052, small=1.0, near=0.12,
               col=col, name="nearby", thick=0.06, follow=True, edge=0.05, gap=1.15, mat=seq.label_mat(1.5))   # above the plant's leaves


# ============================================================================= desk_ruler: shot 73


def tiny_sensor(dp, name="sensor"):
    """A pressure sensor about as long as a thumb joint, lying along X: a hex body, a threaded stub (+X), a round
    can and a plug with a short tail of wire."""
    p = dp.P(root=dp.emp(name))
    r = 0.0056
    zc = r * math.cos(rad(30))                             # it lies on a flat of the hex
    parts = [
        e2f.lathe(name + "_hex", [(-0.0045, 0.0), (-0.0045, r), (0.0045, r), (0.0045, 0.0)], 6, dp.COL, [dp.mat("steel")], smooth_angle=20),
        e2f.lathe(name + "_thread", [(0.0045, 0.0), (0.0045, 0.0034), (0.0125, 0.0034), (0.0135, 0.0024), (0.0135, 0.0)], 24, dp.COL, [dp.mat("brass")]),
        e2f.lathe(name + "_can", [(-0.024, 0.0), (-0.024, 0.0042), (-0.023, 0.0049), (-0.0045, 0.0049), (-0.0045, 0.0)], 32, dp.COL, [dp.mat("steel")]),
        e2f.lathe(name + "_plug", [(-0.033, 0.0), (-0.033, 0.0034), (-0.024, 0.0036), (-0.024, 0.0)], 24, dp.COL, [dp.mat("black")]),
    ]
    for o in parts:
        dp.put(o, p.root, (0, 0, zc), (rad(30), 0, 0))
    dp.tube(name + "_wire", [(-0.033, 0.0, zc), (-0.046, 0.003, 0.004), (-0.066, -0.006, 0.0016), (-0.092, 0.004, 0.0016), (-0.110, 0.018, 0.0016)], 0.0013, dp.mat("rubber"), p.root)
    return p


def scene_desk_ruler(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(0.05, 0.17))
    z = D["top"]
    s = S(73)
    cut = s.text.index("TO THIS")
    a_, b_ = s.text[:cut].rstrip(), s.text[cut:]
    assert a_.startswith("FROM A STICKY SENSOR") and f"{a_} {b_}" == s.text
    dp.ruler().at(0.0, -0.215, z, turn=1.0)
    XS, XP = -0.405, 0.385                                 # the two ends
    tiny_sensor(dp).at(XS, -0.166, z, turn=10)
    picture = PHOTO
    photo = dp.photo_print(picture, w=0.160).at(XP, -0.137, z + 0.0004, turn=-3)
    bpy.data.objects.remove(photo.pop("tick"))             # the print's (hidden) pen tick: slide() would show it
    sa = dp.paper_slip(a_, size=0.0180, name="slip_from")
    sb = dp.paper_slip(b_, size=0.0220, name="slip_to")
    sa.at(XS + 0.085, -0.104, z + 0.0004, turn=1.5)
    sb.at(XP - 0.010, -0.068, z + 0.0012, turn=-2.0)
    seq.slide(sa.root, s.a - 12, s.a + 12, (-0.55, 0.03, 0.0))          # it is already coming in at the cut
    f_to = W("to", W("sensor", s.a))
    seq.slide(photo.root, f_to - 20, f_to + 4, (0.60, -0.03, 0.0))
    seq.slide(sb.root, f_to - 4, f_to + 18, (0.60, 0.04, 0.0))
    # the camera rides along the ruler, from the sensor at one end to the photo at the other
    cam = seq.Cam(scene, "cam_73", lens=50, fstop=5.6, clip=(0.03, 60.0), shift=-0.04).cut(s.a)
    cam.path([
        (s.a, pose((XS + 0.070, -0.160, z), 86.0, 0.405, 0.365, lens=50, fstop=5.6)),
        (W("sensor", s.a) + 6, pose((XS + 0.085, -0.160, z), 87.0, 0.390, 0.350, lens=50, fstop=5.6)),
        (f_to + 22, pose((XP - 0.045, -0.188, z), 92.0, 0.430, 0.390, lens=50, fstop=5.6)),
        (s.last, pose((XP - 0.037, -0.188, z), 93.0, 0.410, 0.370, lens=50, fstop=5.6)),
    ])


# ============================================================================= desk_cards: shots 74, 75, 76, 77


def name_card(dp, who, said, w=0.235, h=0.135, name="statement"):
    """A card with a name over a short rule and what was said under it (as chapter 4's statement card)."""
    card = dp.P(root=dp.emp(name))
    dp.slab(name + "_card", w, h, dp.T_CARD, dp.mat("card"), card.root)
    dp.ink_text(name + "_who", who, 0.0165, card.root, 0.0, h / 2 - 0.031, dp.T_CARD + dp.Z_INK, spacing=1.06)
    dp.Ink().rect(-0.02, h / 2 - 0.0395, 0.02, h / 2 - 0.0387).build(name + "_rule", dp.mat("ink"), card.root, dp.T_CARD + dp.Z_PRINT)
    dp.wrapped_text(name + "_said", said, 0.0195, card.root, 0.0, h / 2 - 0.050, -h / 2 + 0.014, dp.T_CARD + dp.Z_INK, w - 0.030)
    card["size"] = (w, h)
    return card


def typed_sheet(dp, heading, typed, name="faa"):
    """A plain typed sheet: the heading (a list of lines) in large type, a rule, gray bars for the body, and one
    real passage typed in the middle of it (p["typed"]; p["typed_at"] is its middle on the sheet). No letterhead,
    no signature, no stamp."""
    w, h = dp.LETTER
    p = dp.P(root=dp.emp(name))
    p["sheet"] = dp.slab(name, w, h, dp.T_SHEET, dp.mat("paper"), p.root)
    m = 0.024
    x0, x1 = -w / 2 + m, w / 2 - m
    zt = dp.T_SHEET
    y = h / 2 - 0.026
    size = 0.0225
    for i, ln in enumerate(heading):
        t = dp.ink_text(f"{name}_heading_{i}", ln, size, p.root, x0, y - size * 0.72, zt + dp.Z_INK, align="LEFT")
        dp.fit_width(t, x1 - x0)
        y -= size * 1.22
    y -= 0.001
    ink = dp.Ink().rect(x0, y, x1, y + 0.0008)
    pitch, bh = 0.0106, 0.0040
    hi = y - 0.012 - 4 * pitch
    ts = 0.0205                                            # the largest type that sets the passage in two lines
    t = dp.ink_text(name + "_typed", typed, ts, p.root, x0, 0, zt + dp.Z_INK, align="LEFT", font="mono", width=x1 - x0, line=1.30)
    while True:
        _, _, ymin, _ = dp.text_box(t)
        if 1 + int(-ymin / (ts * 1.30) + 0.3) <= 2 or ts < 0.008:
            break
        ts -= 0.0005
        t.data.size = ts
    t.location.y = hi - pitch * 0.5 - ts * 0.72
    lo = t.location.y + ymin
    dp._body_lines(ink, x0, x1, y - 0.012, -h / 2 + m, pitch, bh, random.Random(76), skip=[(hi, lo - pitch * 0.3)])
    ink.build(name + "_print", dp.mat("ink_gray"), p.root, zt + dp.Z_PRINT)
    p["typed"], p["typed_at"] = t, (0.0, (t.location.y + ts * 0.72 + lo) / 2)
    p["size"] = (w, h)
    return p


def scene_desk_cards(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.19, 0.11))
    z = D["top"]
    s74, s75, s76, s77 = S(74), S(75), S(76), S(77)

    # ---- shot 74: the first card slides in; at the beat the second is laid beside it, over its corner
    s = s74
    bt = s.beats[0]
    who, said = s.text.split(": ", 1)
    assert who == "JEFF BEZOS"
    c1 = name_card(dp, who + ":", said).at(-0.160, -0.055, z + 0.0004, turn=3.0)
    seq.slide(c1.root, s.a - 14, s.a + 10, (-0.55, 0.02, 0.0))          # it is already coming in at the cut
    c2 = dp.quote_card(bt.text, w=0.225, h=0.125, size=0.0200, name="card_early").at(0.052, -0.128, z + 0.0012, turn=-3.5)
    seq.slide(c2.root, bt.f - 8, bt.f + 16, (-0.62, -0.06, 0.0))
    # ---- shot 75: the third card, on top; the camera pushes in on it
    s = s75
    c3 = dp.quote_card(s.text, w=0.225, h=0.125, size=0.0200, name="card_rebuild").at(-0.072, -0.218, z + 0.0020, turn=2.0)
    seq.slide(c3.root, s.a - 4, s.a + 20, (-0.60, -0.10, 0.0))
    cam = seq.Cam(scene, "cam_74", lens=58, fstop=5.6, clip=(0.03, 60.0), shift=-0.035).cut(s74.a)
    one = pose((-0.150, -0.052, z), 85.0, 0.50, 0.425, lens=58, fstop=5.6)
    two = pose((-0.050, -0.100, z), 88.0, 0.60, 0.51, lens=58, fstop=5.6)
    three = pose((-0.068, -0.205, z), 91.0, 0.46, 0.40, lens=58, fstop=5.6)
    cam.path([
        (s74.a, one),
        (bt.f - 12, seq.nudge(one, push=0.05)),
        (bt.f + 20, two),
        (s75.a - 2, seq.nudge(two, push=0.05, pan=(0.012, -0.006, 0.0))),
        (s75.a + 34, three),
        (s75.last, seq.nudge(three, push=0.07)),
    ])

    # ---- shot 76: the FAA's statement, a plain typed sheet, slides in from the other side
    s = s76
    heading = ["A STATEMENT", "FROM THE FAA"]
    assert " ".join(heading) == s.text
    SX, SY, TURN = 0.335, -0.105, -2.5
    sh = typed_sheet(dp, heading, s77.text).at(SX, SY, z + 0.0004, turn=TURN)
    seq.slide(sh.root, s.a - 6, s.a + 16, (0.40, 0.02, 0.0))
    top = pose((SX + 0.004, SY + 0.055, z), 91.0, 0.47, 0.44, lens=50, fstop=5.6)
    seq.shot_cam(scene, s, top, seq.nudge(top, push=0.08, orbit=1.5), clip=(0.03, 60.0), shift=-0.04)

    # ---- shot 77: the typed line, close; the camera reads along it
    s = s77
    tx, ty = sh["typed_at"]
    c, sn = math.cos(rad(TURN)), math.sin(rad(TURN))
    T = (SX + tx * c - ty * sn, SY + tx * sn + ty * c, z)
    p0 = pose((T[0] - 0.012, T[1] - 0.022, z), 88.0, 0.270, 0.270, lens=58, fstop=5.6)
    seq.shot_cam(scene, s, p0, pose((T[0] + 0.012, T[1] - 0.022, z), 92.0, 0.245, 0.245), clip=(0.03, 60.0), shift=-0.02)


# ============================================================================= table_bolted: shot 78


def scene_table_bolted(scene):
    import table
    table.state_bolted()                                   # the big model, its base bolted down, the paper tag on the front bolt
    s = S(78)
    assert s.text == "NOT A LAUNCH"                         # the tag's words (table.state_bolted)
    # the front bolt turns itself the last half turn home
    bolt = bpy.data.objects["bolts_0_hex"]
    x, y, _ = bolt.location
    f1 = W("launch", s.a) - 4
    seq.keys(bolt, "location", [(s.a, (x, y, 0.0035)), (f1, (x, y, 0.0))])
    seq.keys(bolt, "rotation_euler", [(s.a, -math.pi), (f1, 0.0)], index=0)
    p0 = pose((0.0, -0.22, 0.03), 96.0, 0.85, 0.30, lens=50, fstop=2.4)
    p1 = pose((0.035, -0.225, 0.034), 94.0, 0.56, 0.19, lens=50, fstop=2.8)
    seq.shot_cam(scene, s, p0, p1)


# ============================================================================= desk_shelf: shot 79


def wall_card(dp, lines, size, w, h, name="notice"):
    """A card pinned to the wall with two lines of words (use .on_wall)."""
    p = dp.P(root=dp.emp(name))
    dp.slab(name + "_card", w, h, dp.T_CARD, dp.mat("card"), p.root)
    pitch = size * 1.28
    y = (len(lines) - 1) * pitch / 2 - 0.36 * size
    for i, ln in enumerate(lines):
        t = dp.ink_text(f"{name}_line_{i}", ln, size, p.root, 0.0, y - i * pitch, dp.T_CARD + dp.Z_INK, spacing=1.03)
        dp.fit_width(t, w - 0.05)
    for sx in (-1, 1):
        dp.pushpin(f"{name}_pin_{sx}", p.root, sx * (w / 2 - 0.016), h / 2 - 0.016, dp.T_CARD, scale=1.5)
    p["size"] = (w, h)
    return p


def scene_desk_shelf(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back")
    s = S(79)
    shelf = D["shelf"]
    sx = desk.SHELF_AT[0] + shelf["slot_at"][0]            # the empty slot
    top = desk.SHELF_AT[1] + shelf["top"]                  # the binders' tops
    lines = ["NO FEDERAL", "ACCIDENT INVESTIGATION"]
    assert " ".join(lines) == s.text
    card = wall_card(dp, lines, 0.041, 0.66, 0.135).on_wall(sx - 0.035, top + 0.118, D["wall_y"], roll=-0.7)
    seq.slide(card.root, s.a - 12, s.a + 14, (0.0, 0.0, 0.50))          # down the wall from above, already coming at the cut
    # the binder beside the gap leans a little further into it
    lean = next(b for b in shelf["binders"] if abs(b.rotation_euler.y) > 1e-4)
    r0 = lean.rotation_euler.y
    seq.keys(lean, "rotation_euler", [(s.a, r0 * 0.3), (s.a + 30, r0 * 0.3), (s.a + 52, r0 * 1.25), (s.a + 60, r0)], index=1)
    p0 = pose((sx - 0.03, desk.WALL_Y - 0.12, top - 0.060), 80.0, 1.46, 0.10, lens=50, fstop=4.0)
    p1 = pose((sx - 0.01, desk.WALL_Y - 0.12, top - 0.070), 84.0, 1.30, 0.08)
    seq.shot_cam(scene, s, p0, p1, clip=(0.03, 60.0), shift=-0.03)


# ============================================================================= desk_case: shot 80


def scene_desk_case(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(0.30, 0.12))
    z = D["top"]
    s = S(80)
    name_, verb = "BLUE ORIGIN", "WOULD INVESTIGATE"
    assert f"{name_} {verb} {name_}" == s.text
    tabs = 3
    FX_, FY = 0.010, -0.135
    fo = dp.folder("", tabs=tabs, tab_labels=("",) * tabs, name="case").at(FX_, FY, z + 0.0004, turn=-1.5)
    pw, ph = 0.272, 0.212
    page = dp.emp("case_page", fo.root, (0.0, -0.003, dp.T_CARD + 0.0004 + 0.0007 * (tabs - 1) + 0.0007), (0, 0, rad(0.6)))
    dp.slab("case_page_sheet", pw, ph, dp.T_SHEET, dp.mat("paper"), page)
    zt = dp.T_SHEET
    x0, x1 = -pw / 2 + 0.020, pw / 2 - 0.020
    rules = dp.Ink()
    texts = []
    for i, (y, body, size, ink, font) in enumerate(((0.046, name_, 0.0300, "ink_blue", "italic"), (0.003, verb, 0.0215, "ink", "bold"), (-0.050, name_, 0.0300, "ink_blue", "italic"))):
        if font == "italic":                               # the two lines of the form, the same name written on both
            rules.rect(x0, y, x1, y + 0.0009)
        t = dp.ink_text(f"case_line_{i}", body, size, page, x0 + 0.006, y + (0.0055 if font == "italic" else 0.0), zt + dp.Z_PEN, dp.mat(ink), align="LEFT", font=font)
        dp.fit_width(t, x1 - x0 - 0.012)
        texts.append(t)
    rules.build("case_rules", dp.mat("ink"), page, zt + dp.Z_PRINT)
    # the cover is already swinging open at the cut; then the three lines write themselves as they are said
    seq.keys(fo["hinge"], "rotation_euler", [(s.a - 16, (0, 0, 0)), (s.a + 8, (0, -rad(178.6), 0))])
    f1 = s.a + 7
    f2 = W("would", s.a)
    f3 = W("Blue", f2)
    wipe_text(texts[0], f1, f1 + 16, "a", soft=0.006)
    wipe_text(texts[1], f2 - 2, W("investigate", s.a) + 14, "b", soft=0.006)
    wipe_text(texts[2], f3 - 2, f3 + 18, "c", soft=0.006)
    p0 = pose((FX_ - 0.004, FY - 0.012, z), 91.0, 0.43, 0.50, lens=50, fstop=5.6)
    seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.10, orbit=-2.0), clip=(0.03, 60.0), shift=-0.045)


# ============================================================================= the scenes

SCENES = [
    seq.Scene("pad_night", (64, 65), scene_pad_night, "PAD"),
    seq.Scene("pad_fire", (66, 67), scene_pad_fire, "PAD"),
    seq.Scene("pad_far", (68, 71, 72), scene_pad_far, "PAD"),
    seq.Scene("table_florida", (69,), scene_table_florida, "TABLE"),
    seq.Scene("desk_night", (70,), scene_desk_night, "DESK"),
    seq.Scene("desk_ruler", (73,), scene_desk_ruler, "DESK"),
    seq.Scene("desk_cards", (74, 75, 76, 77), scene_desk_cards, "DESK"),
    seq.Scene("table_bolted", (78,), scene_table_bolted, "TABLE"),
    seq.Scene("desk_shelf", (79,), scene_desk_shelf, "DESK"),
    seq.Scene("desk_case", (80,), scene_desk_case, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
