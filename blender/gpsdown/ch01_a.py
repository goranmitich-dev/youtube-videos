"""GPS Down (video 17, photoreal remake), chapter 1 "Monday, 4:30 p.m.: a routine upload", part a: all of it, shots 1-11,
video frames 0-1705. Frames here are chapter-local, which is the same as video frames in this chapter.

  a_dusk      STATION, the ground station at dusk, a push toward the dish                       shot 1 (showpiece)
  a_beam      SPACE, the camera rises with the beam from Colorado to one satellite              shot 2 (showpiece)
  a_console   STATION, the upload table on one monitor; the control room and its wall display   shots 3, 4
  a_spread    SPACE, the amber spreads from that satellite to all of them                       shot 5 (showpiece)
  a_scenario  DESK, the SCENARIO card and the six REAL tags                                     shot 6
  a_four      DESK, four small things in a row, one camera moving along them                    shot 7 (built here)
  a_form      DESK, the PRE-MORTEM form fills in                                                shot 8
  a_week      DESK, the week strip, a REAL tag drops on each day                                shot 9
  a_guess     TABLE, power plant and ticker board against two shapes under cloths               shot 10
  a_title     SPACE, the Earth low in the frame, calm (the title is a 2D card over it)          shot 11

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch01.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch01 --stills --scene a_four --jobs 1

On-screen words are the timeline's `text` fields. In STATION and SPACE they are hud.words; at the DESK they are printed on
cards and strips (some appear letter by letter: gpscharts.write_text); on the TABLE hud.words in ink, with the two groups'
names on small standing signs. Added to the sets here: the amber mark over box 17 of the control room's status panel
(a_console), the longer SCENARIO card and its gold strip (a_scenario), all of shot 7's prints, boxes and cards (a_four).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
import hud  # noqa: E402
from seq import look, nudge, pose  # noqa: E402

CH = seq.chapter(1)
S = CH.shot
rad = math.radians


# ============================================================================= helpers


def word(shot):
    """The frame a word is spoken at, counted from this shot on (CH.W looks from the chapter's start)."""
    return lambda t, after=0, nth=1: CH.W(t, max(after, shot.a), nth)


def desk_pose(x, y, width, elev=62.0, az=90.0, lens=55, fstop=8.0):
    """A pose that shows `width` meters of the desk around (x, y)."""
    import desk
    d = width * lens / 36.0
    return pose((x, y, desk.DESK_Z), az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def desk_set(**kw):
    """The bright desk as gpspapers lights it. Returns desk.build_desk's dict."""
    import desk
    opts = dict(dressing="back", calendar=False, planner=False, shelf=False, mug_at=(-0.42, 0.14), daylight=170.0, lamp=1.5)
    opts.update(kw)
    return desk.build_desk(None, **opts)


def strip(name, lines, w, h, size, pitch=0.05, color=(0.010, 0.009, 0.010), paper="card", material=None):
    """A flat card with printed lines that can be written on. Returns the prop; p["reveal"] = one socket per line."""
    import forecast as fc
    import gpscharts as gc
    p = fc.sheet(name, w, h, paper, 0.0006)
    if material is not None:
        p["sheet"].data.materials[0] = material
    p["reveal"], p["text"] = [], []
    y0 = (len(lines) - 1) * pitch / 2 - 0.258 * size
    for i, body in enumerate(lines):
        o, sock = gc.write_text(p.root, body, size, 0.0, y0 - i * pitch, p["top"], color, max_w=w - 0.02)
        p["reveal"].append(sock)
        p["text"].append(o)
    return p


def write(sock, a, b):
    """Print a line from left to right in frames a..b."""
    e2f.key_socket(sock, a, -0.06)
    e2f.key_socket(sock, b, 1.0)


# ============================================================================= a_dusk: shot 1


def scene_a_dusk(scene):
    import station as ST
    s = S(1)
    W = word(S(1))
    G = ST.build_station("DUSK", scene)
    # the feed wakes up just before the cut to the beam seen from space
    ST.ctl_keys(G, "feed", [(s.last - 20, 0.0), (s.last - 4, 0.85)])
    cam = seq.Cam(scene, "cam_1", lens=25, clip=ST.CLIP).cut(s.a)
    cam.drift(s.a, s.last, look((0.0, -53.0, 3.7), (-2.5, 4.0, 10.4), 25), look((7.5, -35.5, 3.6), (3.6, 4.0, 11.4), 25))
    hud.daybar(cam, scene, s.a, s.b, 0, pop=True)
    hud.words(cam, s.a, s.text, [W("monday"), W("four"), W("colorado")], hide=s.b, cut=True, bar=True, align="LEFT", x=-0.82, edge=0.05)
    hud.check(scene)


# ============================================================================= a_beam: shot 2


def scene_a_beam(scene):
    import earth as EA
    import orbit
    s = S(2)
    W = word(S(2))
    # the Sun stands low in the west of Colorado: the East is in the dark, the satellites are lit from the camera's side
    C = orbit.build_orbit("GPS", light="DUSK", sun=(-14, -168), t0=s.a)
    up = C["up"]
    hit = W("thousand") - 6
    orbit.beam(C, up, W("sends") - 6, None, rise=hit - W("sends") + 6)
    orbit.pulse(C, up, hit, 26)
    site = Vector(C["site"])
    sat = orbit.sat_at(C, up, s.last)
    near = look(EA.latlon(17, -112, 15), site * 1.12, 35)
    mid = look(EA.latlon(2, -122, 52), site * 1.9, 35)
    aim = (site + sat) * 0.56 - Vector((0, 0, 1.5))
    end = look(EA.latlon(-10, -130, 88), aim, 35)
    cam = seq.Cam(scene, "cam_2", lens=35, clip=orbit.CLIP).cut(s.a)
    cam.path([(s.a - 14, near), (s.a + 44, mid), (hit + 14, end), (s.b + 30, nudge(end, push=0.05, orbit=-5))])
    hud.words(cam, s.last, s.text, [W("routine"), W("twelve")], hide=s.b, cut=True, align="LEFT", x=-0.82, edge=0.05)
    hud.check(scene)


# ============================================================================= a_console: shots 3, 4


def fade_mat(name, color, strength):
    """An even glow with a Value socket for how much of it shows (0 = see-through)."""
    m = seq.flat_mat(name, color, strength, alpha=0.5)
    return m, next(n for n in m.node_tree.nodes if n.type == "MIX_SHADER").inputs[0]


def status_mark(col, pts):
    """Box 17 of the wall's CONSTELLATION STATUS panel turned amber: the box drawn again a centimeter in front."""
    import desk_props as dp
    import opsroom_parts as op
    px = 1.0 / op.PXM
    pw = op.WALL_W[2] * op.PXM
    k = 16
    cw = (pw - 96) / 5
    x0, y0 = 60 + (k % 5) * cw, 290 + (k // 5) * 178                      # as in opsroom_parts.pic_status
    w, h = (cw - 24) * px, 148 * px
    left, top = sum(op.WALL_W) / 2 - op.WALL_W[2], 2.95 + op.WALL_H / 2
    dp.use_collection(col)
    root = e2f.empty("mark17", (left + x0 * px + w / 2, 5.885, top - y0 * px - h / 2), col)
    root.rotation_euler = (math.pi / 2, 0, 0)
    dark, a = fade_mat("mark17_dark", (0.16, 0.055, 0.004), 1.0)
    lit, b = fade_mat("mark17_lit", (1.0, 0.50, 0.07), 1.5)
    e = 0.004
    dp.Ink().rect(-w / 2 - e, -h / 2 - e, w / 2 + e, h / 2 + e).build("mark17_bg", dark, root, 0.0)
    ink = dp.Ink().frame(-w / 2, -h / 2, w / 2, h / 2, 0.012)
    cy = -h * 0.10
    ink.poly([(-34 * px, cy), (-8 * px, cy - 26 * px), (42 * px, cy + 28 * px)], 0.021)
    ink.build("mark17_ink", lit, root, 0.002)
    for sock in (a, b):
        seq.socket_keys(sock, pts)
    return root


def scene_a_console(scene):
    import opsroom as ops
    s3, s4 = S(3), S(4)
    W = word(S(3))
    R = ops.build_opsroom("CONTROL")
    ops.settings(scene)
    ops.key(R, "phase", [(s3.a, 0.0), (s4.last, 0.05 * (s4.last - s3.a) / 30.0)], linear=True)
    f = W("wrong", s3.a)
    ops.key(R, "row_amber", [(s3.a, 0.0), (f - 2, 0.0), (f + 12, 1.0), (s3.last, 1.0), (s4.a, 0.0)])    # shot 4: every screen green

    p = ops.view("CONTROL", "monitor")
    x, y, z = p["target"]
    p = pose((x, y, z + 0.045), 96, 1.20, 0.05, lens=42, fstop=5.6)
    cam = seq.shot_cam(scene, s3, p, nudge(p, push=0.13, orbit=-6))
    hud.words(cam, s3.a, s3.text, W("is", s3.a), hide=s3.b, cut=True, edge=0.05, y=0.42)

    beat = s4.beats[0]
    status_mark(R["col"], [(beat.f + 4, 0.0), (W("satellite", beat.f) + 8, 0.9)])
    w = ops.view("CONTROL", "wide")
    w["target"] = (0.0, 3.0, 2.15)
    w["lens"] = 32
    wall = pose((2.62, 5.9, 3.12), 97, 5.5, -0.55, lens=32, fstop=8.0)
    cam = seq.Cam(scene, "cam_4", lens=32, fstop=8.0).cut(s4.a)
    cam.path([(s4.a, w), (beat.f - 8, nudge(w, push=0.07, pan=(0.12, 0, 0.02))), (s4.last + 8, wall)])
    hud.words(cam, s4.a, s4.text, W("nobody"), hide=s4.b, cut=True, edge=0.05, y=0.43)
    hud.check(scene)


# ============================================================================= a_spread: shot 5


def scene_a_spread(scene):
    import orbit
    s = S(5)
    W = word(S(5))
    C = orbit.build_orbit("GPS", t0=s.a)
    up = C["up"]
    orbit.key_state(C, up, s.a - 2, orbit.AMBER, 0)
    orbit.spread(C, up, W("tomorrow") + 6, W("satellite", W("every")) + 14, orbit.AMBER, fade=8, which=[i for i in range(C["n"]) if i != up])
    cam = seq.Cam(scene, "cam_5", lens=35, clip=orbit.CLIP).cut(s.a)
    cam.rig.cam.data.shift_x = -0.200                                    # the constellation right, the words left
    cam.rig.cam.data.shift_y = -0.012
    cam.drift(s.a, s.last, nudge(orbit.orbit_pose("GPS", "whole", -9), push=-0.10), nudge(orbit.orbit_pose("GPS", "whole", 9), push=-0.05))
    hud.daybar(cam, scene, s.a, s.b, [(s.a, 0), (W("satellite", W("every")) + 10, 1)])
    a, b = s.text.split(": ")
    hud.words(cam, s.a, [a + ":", b], [W("tomorrow"), W("every")], hide=s.b, cut=True, bar=True, align="LEFT", x=-0.82, y=0.27, edge=0.05)
    hud.check(scene)


# ============================================================================= a_scenario: shot 6


def scene_a_scenario(scene):
    import forecast as fc
    import gpscharts as gc
    import gpspapers as gp
    s, beat = S(6), S(6).beats[0]
    W = word(S(6))
    D = desk_set()
    z = D["top"] + 0.0004
    p = gp.scenario_card().at(0.0, -0.085, z)
    r = p.root
    # SCENARIO is pale blue in this video (REAL is gold)
    band = next(o for o in r.children if o.name.startswith("gp_scen_tagbg"))
    band.data.materials[0] = fc.col_mat("a6_blue", (0.30, 0.50, 0.80), 0.7)
    # room for the sentence under the band: a longer sheet, the band moved up
    tags = {t.root for t in p["tags"]}
    for o in r.children:
        if o in tags:
            o.location.y += 0.008
        elif o is not p["sheet"]:
            o.location.y = o.location.y * 0.84 + 0.047
            o.scale.y *= 0.94
    p["sheet"].scale = (0.468 / 0.34, 0.158 / 0.14, 1.0)
    p["sheet"].location.y += 0.014
    t, sock = gc.write_text(r, s.text, 0.0368, 0.0, -0.041, p["sheet"].dimensions.z, (0.010, 0.009, 0.010), max_w=0.44)
    write(sock, W("this"), W("happened") + 6)
    f0 = W("every", beat.f)
    gp.key_years(p, [f0 + 7 * i for i in range(6)])
    g = strip("piece", [beat.text], 0.43, 0.046, 0.0355, material=gp.gold()).at(0.0, -0.253, z, 0.0)
    write(g["reveal"][0], beat.f, W("has", beat.f) + 4)
    seq.slide(g.root, beat.f - 14, beat.f, (0.60, 0.0, 0.0))
    seq.shot_cam(scene, s, desk_pose(0.0, -0.174, 0.61, 66, 94), desk_pose(0.0, -0.171, 0.580, 66, 88), clip=(0.03, 60.0))


# ============================================================================= a_four: shot 7

PITCH = 0.45
POOL = (8.0, 9.0, 13.0, 16.0)                                 # watts of the light over the thing being named
AT_X = [-1.5 * PITCH, -0.5 * PITCH, 0.5 * PITCH, 1.5 * PITCH]
AT_Y = -0.150
PW, PH = 0.194, 0.152                      # the prints
AMBER = (0.95, 0.40, 0.015)


def night():
    import forecast as fc
    return fc.col_mat("a7_night", (0.0045, 0.0085, 0.021), 0.6)


def glyph(name, parent, x, y, z, s, turn, wing, body, lines=None):
    """A satellite from above, as flat print: body and two wings; s = its span. Returns [objects]."""
    import desk_props as dp
    e = dp.emp(name, parent, (x, y, z), (0, 0, rad(turn)))
    ink = dp.Ink()
    for k in (-1, 1):
        ink.rect(k * s * (0.33 - 0.17), -s * 0.075, k * s * (0.33 + 0.17), s * 0.075)
    ink.seg((-s * 0.18, 0), (s * 0.18, 0), s * 0.02)
    out = [ink.build(name + "_wings", wing, e, 0.0)]
    out.append(dp.Ink().rect(-s * 0.095, -s * 0.12, s * 0.095, s * 0.12).build(name + "_body", body, e, 0.00004))
    if lines:
        g = dp.Ink()
        for k in (-1, 1):
            for c in range(5):
                xx = k * s * (0.16 + 0.34 * c / 4)
                g.seg((xx, -s * 0.075), (xx, s * 0.075), s * 0.008)
            for yy in (-0.075, 0.0, 0.075):
                g.seg((k * s * 0.16, yy * s), (k * s * 0.50, yy * s), s * 0.008)
        out.append(g.build(name + "_cells", lines, e, 0.00004))
    return e, out


def print_sheet(name):
    """A white-bordered dark photographic print, empty. Returns (prop, z of its picture)."""
    import desk_props as dp
    import forecast as fc
    p = fc.sheet(name, PW, PH, "photo_white", 0.0005)
    b = 0.006
    dp.Ink().rect(-PW / 2 + b, -PH / 2 + b, PW / 2 - b, PH / 2 - b).build(name + "_dark", night(), p.root, p["top"] + 0.00004)
    return p, p["top"] + 0.00010


def globe_disc(name, parent, x, y, z, r, lat0, lon0):
    """The Earth as printed: a disc with NASA's picture seen from above (lat0, lon0)."""
    import earth as EA
    img = bpy.data.images.load(os.path.join(EA.DATA, "earth_day.jpg"), check_existing=True)
    if not img.packed_file:
        img.pack()
    m, nd, bsdf = e2f.material(name, Roughness=0.7, **{"Specular IOR Level": 0.08})
    tx = nd.new("ShaderNodeTexImage")
    tx.image = img
    nd.l.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    nr, na = 18, 72
    f = EA.latlon(lat0, lon0).normalized()
    ex = Vector((0, 0, 1)).cross(f).normalized()
    ey = f.cross(ex)
    verts, uvs, faces = [], [], []
    for i in range(nr + 1):
        q = math.sin(math.pi / 2 * i / nr) * 0.9995
        for j in range(na):
            a = 2 * math.pi * j / na
            u, v = q * math.cos(a), q * math.sin(a)
            d = ex * u + ey * v + f * math.sqrt(max(0.0, 1 - q * q))
            verts.append((u * r, v * r, 0))
            uvs.append(((math.degrees(math.atan2(d.y, d.x)) / 360.0 + 0.5) % 1.0, math.degrees(math.asin(max(-1, min(1, d.z)))) / 180.0 + 0.5))
    for i in range(nr):
        for j in range(na):
            a, b = i * na + j, i * na + (j + 1) % na
            faces.append((a, a + na, b + na, b))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        us = [uvs[me.loops[k].vertex_index][0] for k in poly.loop_indices]
        for k, u in zip(poly.loop_indices, us):
            layer.data[k].uv = (u + (1.0 if max(us) - u > 0.5 else 0.0), uvs[me.loops[k].vertex_index][1])
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    parent.users_collection[0].objects.link(o)
    o.parent = parent
    o.location = (x, y, z)
    return o


def print_half(at, z0, f0, f1):
    """Panel 1: the constellation as it stands in shot 5, 15 of its 31 satellites turning amber in f0..f1."""
    import desk_props as dp
    import earth as EA
    import forecast as fc
    import orbit
    p, z = print_sheet("half")
    p.at(at, AT_Y, z0, 1.5)
    f = EA.latlon(12, -92).normalized()
    ex = Vector((0, 0, 1)).cross(f).normalized()
    ey = f.cross(ex)
    k = 0.0625 / 41.7
    line = fc.col_mat("a7_orbit", (0.10, 0.20, 0.32), 0.7)
    white, blue = fc.col_mat("a7_white", (0.80, 0.80, 0.78), 0.7), fc.col_mat("a7_wing", (0.16, 0.34, 0.70), 0.7)
    amber = fc.col_mat("a7_amber", AMBER, 0.7)
    ink = dp.Ink()
    for ring in range(6):
        M = orbit._ring_frame("GPS", ring)
        pts = [M @ Vector((math.cos(rad(a)), math.sin(rad(a)), 0)) * 41.7 for a in range(0, 360, 5)]
        ink.poly([(q.dot(ex) * k, q.dot(ey) * k) for q in pts], 0.0005, closed=True)
    ink.build("half_rings", line, p.root, z)
    globe_disc("half_globe", p.root, 0, 0, z + 0.0001, 10.0 * k * 1.25, 12, -92)
    pos = [orbit._at("GPS", i) for i in range(31)]
    order = sorted(range(31), key=lambda i: (pos[i] - pos[0]).length)
    for n, i in enumerate(order):
        q = pos[i]
        x, y = q.dot(ex) * k, q.dot(ey) * k
        if q.dot(f) < 0 and math.hypot(x, y) < 10.0 * k * 1.3:
            continue
        turn = (i * 47) % 180
        glyph(f"half_sat{i}", p.root, x, y, z + 0.0002, 0.0118, turn, blue, white)
        if n < 15:
            e, obs = glyph(f"half_amb{i}", p.root, x, y, z + 0.0003, 0.0142, turn, amber, amber)
            fc.key_show(obs, int(round(f0 + (f1 - f0) * n / 14.0)))
    return p


def print_ghost(at, z0, f0, f1):
    """Panel 2: a satellite where it is, and the pale copy of it where the message put it; the copy slides out in f0..f1."""
    import desk_props as dp
    import forecast as fc
    p, z = print_sheet("ghost")
    p.at(at, AT_Y, z0, -1.5)
    white, blue = fc.col_mat("a7_white", (0.80, 0.80, 0.78), 0.7), fc.col_mat("a7_wing", (0.16, 0.34, 0.70), 0.7)
    gw, gb = fc.col_mat("a7_ghost_w", (0.34, 0.20, 0.06), 0.7), fc.col_mat("a7_ghost_b", (0.62, 0.38, 0.12), 0.7)
    # the Earth's edge along the bottom of the picture
    b = 0.006
    R, cy = 0.30, -PH / 2 - 0.262
    x1 = PW / 2 - b
    top = [(x, cy + math.sqrt(R * R - x * x)) for x in [(-1 + 2 * k / 40) * x1 for k in range(41)]]
    for nm, dy, c in (("air", 0.0022, (0.10, 0.30, 0.55)), ("sea", 0.0, (0.018, 0.085, 0.24))):
        o = dp.Ink()
        o.polys.append([(-x1, -PH / 2 + b), (x1, -PH / 2 + b)] + [(x, y + dy) for x, y in reversed(top)])
        o.build("ghost_" + nm, fc.col_mat("a7_" + nm, c, 0.7), p.root, z + (0.00003 if nm == "sea" else 0.0))
    a, c = (-0.044, 0.030), (0.046, 0.030)
    e, _ = glyph("ghost_sat", p.root, a[0], a[1], z + 0.0003, 0.070, 24, blue, white, lines=fc.col_mat("a7_cell", (0.55, 0.62, 0.72), 0.7))
    g, _ = glyph("ghost_copy", p.root, c[0], c[1], z + 0.0002, 0.070, 24, gw, gb, lines=gb)
    for f, x in ((f0, a[0]), (f1, c[0])):
        e2f.key(g, "location", f, (x, c[1], z + 0.0002))
    n = 9
    for i in range(n):
        x = a[0] + (c[0] - a[0]) * (i + 0.5) / n
        d = dp.Ink().rect(x - 0.0024, -0.0007, x + 0.0024, 0.0007).build(f"ghost_dash{i}", fc.col_mat("a7_amber", AMBER, 0.7), p.root, z + 0.00015)
        d.location.y = a[1] - 0.020
        fc.key_show(d, int(round(f0 + (f1 - f0) * (0.25 + 0.7 * i / n))))
    return p


def control_box(name, letter, x, y, z0, turn, lamp_pts):
    """A small gray control box with a big letter, a dial, two switches and a red error lamp. lamp_pts = [(frame, 0..1)]."""
    import desk_props as dp
    import forecast as fc
    r = dp.emp(name, None, (x, y, z0), (0, 0, rad(turn)))
    w, d, h = 0.086, 0.112, 0.040
    gray = fc.col_mat("a7_case", (0.30, 0.33, 0.36), 0.42, **{"Specular IOR Level": 0.4})
    dark = fc.col_mat("a7_panel", (0.020, 0.023, 0.028), 0.45)
    dp.slab(name + "_case", w, d, h, gray, r, bevel=0.004)
    dp.slab(name + "_face", w - 0.012, d - 0.012, 0.0014, dark, r, z=h, bevel=0.0005)
    z = h + 0.0014
    fc.T(r, letter, 0.060, -0.018, 0.014, z, dp.mat("ink_white"))
    for i, xx in enumerate((-0.024, 0.0)):                                 # two toggles
        fc.cyl(f"{name}_nut{i}", 0.0052, 0.002, r, dp.mat("steel"), xx, -0.030, z, 24, 0.0004)
        fc.cyl(f"{name}_tog{i}", 0.0021, 0.011, r, dp.mat("steel"), xx, -0.030, z, 16, 0.0006)
    fc.cyl(name + "_knob", 0.0085, 0.009, r, dp.mat("black"), 0.024, -0.030, z, 40, 0.0010)
    fc.cyl(name + "_bezel", 0.0125, 0.0030, r, dp.mat("steel"), 0.022, 0.028, z, 48, 0.0006)
    m = e2f.mat_plain(name + "_lens", (0.30, 0.012, 0.008), rough=0.22, emission=1.0, **{"Coat Weight": 0.5})
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Emission Color"].default_value = (1.0, 0.045, 0.012, 1)
    dome = e2f.lathe(name + "_dome", [(0.0, 0.0098), (0.003, 0.0094), (0.0058, 0.0072), (0.0074, 0.004), (0.0080, 0.0002)], 40, dp.COL, [m])
    dome.parent = r
    dome.rotation_euler = (0, -math.pi / 2, 0)
    dome.location = (0.022, 0.028, z + 0.0028)
    seq.socket_keys(bs.inputs["Emission Strength"], [(f, 2.4 * v) for f, v in lamp_pts])
    li = bpy.data.lights.new(name + "_glow", "POINT")
    li.color, li.shadow_soft_size, li.energy = (1.0, 0.06, 0.02), 0.008, 0.0
    lo = e2f.link(bpy.data.objects.new(name + "_glow", li), dp.COL)
    lo.parent = r
    lo.location = (0.022, 0.028, z + 0.022)
    for f, v in lamp_pts:
        li.energy = 0.045 * v
        li.keyframe_insert("energy", frame=f)
    return r


def silent_week(at, z0, f0, f1):
    """Panel 4: a week of seven blank days, and the flat trace of a week without a signal."""
    import desk_props as dp
    import forecast as fc
    import gpscharts as gc
    p = fc.sheet("silent", PW + 0.016, PH, "ivory", 0.0005)
    p.at(at, AT_Y, z0, 1.2)
    z = p["top"]
    n, bw, gap = 7, 0.0245, 0.0030
    x0 = -(n * bw + (n - 1) * gap) / 2
    for i in range(n):
        x = x0 + bw / 2 + i * (bw + gap)
        fc.box_frame(p.root, x, 0.022, bw, 0.046, z + 0.00005, 0.0011)
        fc.T(p.root, gc.DAYS[i], 0.0112, x, 0.0515, z, dp.mat("ink"), max_w=bw)
    ink = dp.Ink()
    for y in (-0.022, -0.060):
        ink.seg((x0, y), (-x0, y), 0.0006)
    for i in range(n + 1):
        ink.seg((x0 + i * (bw + gap) - gap / 2, -0.060), (x0 + i * (bw + gap) - gap / 2, -0.022), 0.0004)
    ink.build("silent_grid", dp.mat("ink_light"), p.root, z + 0.00005)
    tr = fc.line(p.root, [(x0 + (-2 * x0) * k / 30, -0.041) for k in range(31)], 0.0011, gc.red(), z, "silent_trace")
    fc.key_draw(tr, f0, f1)
    return p


def real_label(name, parts, at, z0, turn):
    """The card beside a thing: the gold REAL, its year, and the words under it, all at reading size."""
    import desk_props as dp
    import forecast as fc
    import gpspapers as gp
    tag, year, body = parts
    lines = {1: [body], 2: body.split(" ")}.get(len(body.split(" ")))
    if lines is None:                                       # break where the two halves are most even
        w = body.split(" ")
        k = min(range(1, len(w)), key=lambda k: abs(len(" ".join(w[:k])) - len(" ".join(w[k:]))))
        lines = [" ".join(w[:k]), " ".join(w[k:])]
    p = fc.sheet(name, 0.222, PH, "card", 0.0006)
    p.at(at, AT_Y, z0, turn)
    z = p["top"]
    size = 0.0304
    x0 = -0.101
    dp.Ink().rect(x0, 0.026, x0 + 0.092, 0.062).build(name + "_band", gp.gold(), p.root, z + 0.00005)
    fc.T(p.root, tag, size, x0 + 0.046, 0.0365, z + 0.0001, max_w=0.080)
    fc.T(p.root, year, size, x0 + 0.104, 0.0365, z, align="LEFT")
    for i, t in enumerate(lines):
        fc.T(p.root, t, size, x0, -0.014 - 0.040 * i, z, align="LEFT", max_w=0.202)
    return p


def scene_a_four(scene):
    s = S(7)
    W = word(S(7))
    b = [s.a] + [x.f for x in s.beats]
    texts = [s.text] + [x.text for x in s.beats]
    D = desk_set(daylight=112.0)
    z = D["top"] + 0.0004
    dx, cx = -0.113, 0.106                                # the thing left, its card right of the station's middle
    print_half(AT_X[0] + dx, z, W("reached"), W("constellation") + 14)
    print_ghost(AT_X[1] + dx, z, W("satellites", b[1]), W("miles", b[1]) + 14)
    xb = AT_X[2] + dx
    fa, fb = W("backup") + 4, W("failed") + 14
    control_box("box_a", "A", xb - 0.049, AT_Y + 0.004, z, 2, [(s.a, 0.0), (fa, 0.0), (fa + 4, 1.0)])
    control_box("box_b", "B", xb + 0.049, AT_Y - 0.002, z, -2, [(s.a, 0.0), (fb, 0.0), (fb + 4, 1.0)])
    silent_week(AT_X[3] + dx - 0.006, z, W("full", b[3]), W("silence") + 12)
    for i, t in enumerate(texts):
        real_label(f"real_{i}", t.split(" · "), AT_X[i] + cx + (0.004 if i == 3 else 0), z, (-1.5, 1.2, -1.0, 1.6)[i])
        # each pool of light comes up as its thing is named and sinks when the next one is
        sp = bpy.data.lights.new(f"pool_{i}", "SPOT")
        sp.spot_size, sp.spot_blend, sp.shadow_soft_size, sp.color = rad(46), 1.0, 0.05, (1.0, 0.93, 0.82)
        li = e2f.link(bpy.data.objects.new(f"pool_{i}", sp), D["col"])
        li.location = (AT_X[i] - 0.10, AT_Y - 0.22, z + 0.85)
        li.rotation_euler = (Vector((AT_X[i], AT_Y, z)) - li.location).to_track_quat("-Z", "Y").to_euler()
        on, off = b[i] - 10, (b[i + 1] if i < 3 else None)
        pts = ([(on, 0.0), (b[i] + 10, POOL[i])] if i else [(s.a, POOL[i])]) + ([(off - 10, POOL[i]), (off + 12, 0.0)] if off else [])
        for f, v in pts:
            li.data.energy = v
            li.data.keyframe_insert("energy", frame=f)
    # one camera: a slow push at each thing, an eased slide to the next
    cam = seq.Cam(scene, "cam_7", lens=55, fstop=8.0, clip=(0.03, 60.0)).cut(s.a)
    y = AT_Y - 0.028
    pts = []
    for i in range(4):
        f0 = s.a if i == 0 else b[i] + 14
        f1 = b[i + 1] - 12 if i < 3 else s.last
        az = (3.0, -3.0) if i % 2 == 0 else (-3.0, 3.0)
        pts += [(f0, desk_pose(AT_X[i] - 0.006, y, 0.520, 61, 90 + az[0])), (f1, desk_pose(AT_X[i] + 0.004, y, 0.478, 64, 90 + az[1]))]
    cam.path(pts)


# ============================================================================= a_form: shot 8


def scene_a_form(scene):
    import gpspapers as gp
    s = S(8)
    W = word(S(8))
    D = desk_set(mug_at=gp.MUG)
    z = D["top"] + 0.0004
    p = gp.premortem().at(0.0, -0.170, z, -1.5)
    f = [W("i'm"), W("engineer") + 12, W("failure")]
    for i in range(3):
        gp.key_write(p, i, f[i] + 4, f[i] + 26)
    gp._at(__import__("desk_props").pen("a8_pen"), D, 0.172, -0.19, 74)
    c = strip("first", [s.text], 0.455, 0.046, 0.0350).at(0.0, -0.030, z, 0.6)
    write(c["reveal"][0], W("failure"), W("before"))
    seq.slide(c.root, W("and") - 4, W("failure") - 1, (-0.62, 0.0, 0.0))
    seq.shot_cam(scene, s, desk_pose(0.0, -0.140, 0.560, 64, 94), desk_pose(0.0, -0.143, 0.530, 66, 87), clip=(0.03, 60.0))


# ============================================================================= a_week: shot 9


def scene_a_week(scene):
    import forecast as fc
    import gpscharts as gc
    s = S(9)
    W = word(S(9))
    D = desk_set()
    z = D["top"] + 0.0004
    p = gc.week_strip().at(0.0, -0.205, z, 0.5)
    f0, f1 = W("day", W("week")), W("step")
    for i, t in enumerate(p["tags"]):
        fc.key_drop(t, int(round(f0 + (f1 - 2 - f0) * i / 7.0)), height=0.07, dur=7)
    a, b = s.text.split(" · ")
    c = strip("daybyday", [a, b], 0.560, 0.112, 0.0440, pitch=0.052).at(0.0, -0.074, z, -0.4)
    seq.slide(c.root, W("run") - 4, f0 - 1, (0.75, 0.0, 0.0))
    write(c["reveal"][0], f0 - 2, W("by", f0) + 14)
    write(c["reveal"][1], W("put"), W("every", f0) + 6)
    seq.shot_cam(scene, s, desk_pose(0.0, -0.172, 0.715, 62, 93), desk_pose(0.0, -0.168, 0.660, 64, 87), clip=(0.03, 60.0))


# ============================================================================= a_guess: shot 10


def scene_a_guess(scene):
    import table_models as tm
    import tablebits as tb
    s = S(10)
    W = word(S(10))
    d = tb.build_tablebits("GUESS")
    col = d["col"]
    size = 0.0630
    tm.tag(col, "WHAT YOU'D GUESS", (-0.215, -0.265, 0.0), 0.495, 0.055, "white_paper", 0.0, 14.0, None, "sign_guess", size, hole=False)
    tm.tag(col, "WHAT BREAKS", (0.372, -0.275, 0.0), 0.380, 0.055, "white_paper", 0.0, 14.0, None, "sign_breaks", size, hole=False)
    f = W("break")
    tb.set_ticker(d["ticker"], draw=0.35, frame=s.a)
    tb.set_ticker(d["ticker"], draw=1.0, frame=f)
    cam = seq.Cam(scene, "cam_10", lens=50, fstop=2.8).cut(s.a)
    cam.path([
        (s.a, pose((-0.250, -0.10, 0.085), 96, 1.32, 0.31, lens=50, fstop=2.8)),
        (f + 6, pose((0.022, -0.10, 0.095), 90, 1.74, 0.37, lens=50, fstop=2.8)),
        (s.last, pose((0.030, -0.10, 0.097), 87, 1.70, 0.36, lens=50, fstop=2.8)),
    ])
    hud.words(cam, s.last, s.text, W("not"), hide=s.b, cut=True, ink=True, edge=0.05, y=0.41, cap=0.049)
    hud.check(scene)


# ============================================================================= a_title: shot 11 (a 2D card over it)


def scene_a_title(scene):
    import orbit
    s = S(11)
    orbit.build_orbit("GPS", light="DUSK", t0=s.a)
    p = orbit.view_pose("GPS", "title")
    seq.shot_cam(scene, s, p, nudge(orbit.orbit_pose("GPS", "title", 8), push=0.03), clip=orbit.CLIP)
    seq.hold(scene, 11, 11)


SCENES = [
    seq.Scene("a_dusk", (1,), scene_a_dusk, "STATION"),
    seq.Scene("a_beam", (2,), scene_a_beam, "SPACE"),
    seq.Scene("a_console", (3, 4), scene_a_console, "STATION"),
    seq.Scene("a_spread", (5,), scene_a_spread, "SPACE"),
    seq.Scene("a_scenario", (6,), scene_a_scenario, "DESK"),
    seq.Scene("a_four", (7,), scene_a_four, "DESK"),
    seq.Scene("a_form", (8,), scene_a_form, "DESK"),
    seq.Scene("a_week", (9,), scene_a_week, "DESK"),
    seq.Scene("a_guess", (10,), scene_a_guess, "TABLE"),
    seq.Scene("a_title", (11,), scene_a_title, "SPACE"),
]

if __name__ == "__main__":
    seq.parts_main(1)
