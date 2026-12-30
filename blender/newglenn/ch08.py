"""New Glenn (video 18), chapter 8 "Before the end of this year": shots 93-119, video frames 13138-17235.

Frames here are chapter-local (0 = video frame 13138; see seq.py). One .blend per scene:
  desk_june     DESK: the June 2026 calendar page, the pin on the 1st; the quote card        shots 93, 94
  desk_planner  DESK: the year planner and its red string                                   shots 95, 112
  pad_after     PAD, AFTER: the wreckage; the lost machine's outline, struck through         shots 96, 99
  desk_strips   DESK: two paper strips                                                      shot 97
  desk_board    DESK: the plan drawing unrolls; the evidence board                           shots 98, 103
  pad_new       PAD, REBUILD: the simpler way (showpieces, each one unbroken move)           shots 100, 101
  table_replace TABLE: the burnt pad piece out of the coast model, a new one in              shot 102
  table_rocket  TABLE: the marker hoop down the big rocket model (bright room)                     shot 104
  eng_cluster   ENGINE: seven bells from below, the ring of light that never settles         shot 105
  eng_cut       ENGINE: the glass engine: along the oxygen line to the valve; it comes apart shots 106, 107 (showpieces)
  eng_air       ENGINE: the valve in the air, cut open; frost; the gate snaps open           shots 108, 109 (showpieces)
  eng_bench     ENGINE: two valves on the bench; the test rig and the green tag              shots 110, 111
  pad_wet       PAD, REBUILD: gray light and standing water                                  shot 113
  desk_dec      DESK: the December 2026 page; January 2027 behind it                         shot 114
  pad_sunset    PAD, REBUILD: a crane lifts a tower section; the half-rebuilt pad            shots 115 (showpiece), 116
  table_crates  TABLE: the customers' crates and the tray of tokens; the stack of bricks     shots 117, 118
  desk_shelf    DESK: the thin folder among the fat binders                                  shot 119

List the scenes and their frame ranges, build one scene, or run everything (desktop, Git Bash, repo root):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  "$B" -b --factory-startup -P blender/newglenn/ch08.py -- --list
  "$B" -b --factory-startup -P blender/newglenn/ch08.py -- out/newglenn/previs/ch08_blend --scene eng_cut
  bash blender/newglenn/previs.sh ch08                 # build all, render all at previs quality, encode ch08.mp4
  bash blender/newglenn/previs.sh ch08 --shot 107      # rebuild that shot's scene and render the shot again
  bash blender/newglenn/previs.sh ch08 --stills        # half-size stills at every shot's key frames

On-screen words are the storyboard's `text` fields, word for word; " · " in a text starts a new line or the next label.
On the DESK they are printed on paper (slips, cards, the amber tag); on the TABLE, the PAD and in the ENGINE room they
are 3D letters (seq.labels), except the paper tags the storyboard itself names. The corner tags and lines the visuals
name (ILLUSTRATION; GENERIC VALVE, NOT THE REAL DESIGN; AS OF DECEMBER 31, 2026) ride small in a top corner.

The four quotes (shots 94, 104, 106, 110) are copied character for character from `text`. Nothing on screen says why
the valve failed or which engine it was: the valve is the engine set's own generic valve (engine_parts.build_valve,
the one the glass engine carries), never a new design.

The sets are built as their own files build them; nothing in the set files was changed. What this chapter adds is
in this file: the moving pieces of the new way to raise the rocket (two stage halves, the low transporter, two cranes
taken from the set's own crawler crane and given booms that slew and luff, the tail frame, the nose cone), a copy of
chapter 7's outline of the lost machine, the valve's test rig, the thermometer tag and the timing dial, and small
paper props. After the REBUILD pad is built, this chapter takes the set's half-raised rocket out of it (shots 113,
115 and 116 show the pad on December 31, with no rocket; in shots 100 and 101 the moving rocket stands in its place)
and swings the road gate open; the AFTER pad is built without its smoke (shots 96 and 99 are days after the fire).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import e2f  # noqa: E402
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(8)
S = CH.shot
W = CH.W
rad = math.radians
PAD_CLIP = (0.3, 40000.0)
DESK_CLIP = (0.03, 60.0)
GHOST = (0.45, 0.85, 1.0)              # the outlines' color, as pad_fx.ghosts()
CORNER_ILLUSTRATION = "ILLUSTRATION"
CORNER_VALVE = "GENERIC VALVE, NOT THE REAL DESIGN"
CORNER_ASOF = "AS OF DECEMBER 31, 2026"


# ============================================================================= helpers (candidates for seq.py)


def look(cam_at, target, lens=None, fstop=None):
    """A pose from where the camera stands and what it looks at (seq.pose takes orbit numbers). As ch03."""
    dx, dy = cam_at[0] - target[0], cam_at[1] - target[1]
    return pose(target, math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam_at[2] - target[2], lens=lens, fstop=fstop)


def unwound(pts):
    """[(frame, pose), ...] with each azimuth brought within half a turn of the one before, so a camera path that
    passes behind its target (look() gives -180..180) does not swing the long way round."""
    out, prev = [], None
    for f, p in pts:
        p = dict(p)
        if prev is not None:
            while p["az"] - prev > 180.0:
                p["az"] -= 360.0
            while p["az"] - prev < -180.0:
                p["az"] += 360.0
        prev = p["az"]
        out.append((f, p))
    return out


def glide(obj, a, b, offset):
    """Slide an object into its place from `offset` away, frames a..b. Location keys only (seq.slide also keys
    visibility, which fights seq.only when a scene holds several shots): show it with seq.only."""
    end = Vector(obj.location)
    e2f.key(obj, "location", a, tuple(end + Vector(offset)))
    e2f.key(obj, "location", b, tuple(end))


def draw_on(obj, a, b):
    """A line (a curve with a bevel) draws itself from its first point to its last in frames a..b; hidden before a. As ch03."""
    obj.hide_render = obj.hide_viewport = False
    e2f.visible(obj, a, None)
    seq.keys(obj.data, "bevel_factor_end", [(a, 0.0), (b, 1.0)])


def wipe_one(obj, a, b, suffix, soft=0.004, axis="X"):
    """Ink that appears along the object's own X in frames a..b (its own copy of the material, with a reveal wipe)."""
    bpy.context.view_layer.update()
    i = "XYZ".index(axis)
    xs = [v[i] for v in obj.bound_box]
    mat = seq.add_reveal(seq.own_material(obj, suffix), "OBJECT", axis=axis, soft=soft)
    x0, x1 = min(xs) - 2 * soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)
    return mat


def fly_in(obj, cam, a, b, x, y, depth):
    """Bring an object to its place from a point of the picture: at frame a it is at (x, y) of the camera's frame
    (fractions of the frame height from the middle), `depth` meters from the lens; at b it is where it was built.
    Hidden before a. As ch01."""
    start, _, _ = cam.point(a, x, y, depth)
    end = Vector(obj.location)
    bpy.context.view_layer.update()
    if obj.parent is not None:
        start = obj.parent.matrix_world.inverted() @ start
    e2f.visible(obj, a, None)
    e2f.key(obj, "location", a, tuple(start))
    e2f.key(obj, "location", b, tuple(end))


def steady(objs, frame):
    """Labels from seq.labels pop in; these are simply there from `frame` (a corner tag at a cut)."""
    for t in objs:
        e2f.key(t, "scale", frame, (1.0, 1.0, 1.0))


def round_rim(ts, n=16):
    """seq.labels makes a letter's dark rim by pushing the letter's outline outward, and Blender pushes a sharp
    point (the foot of this font's M) out into a long spike: with the wide rim of the pad labels it hangs under
    every M. Here each rim is made again as a ring of n plain copies of its letters, every copy moved sideways by
    the rim's width: a round outline, no spike. The copies take the rim's place in the label (same parent, same
    hide keys, same shadow setting). ts: what seq.labels returned; returns it."""
    for t in ts:
        for r in [c for c in t.children if c.type == "FONT" and c.data.offset > 0.0]:
            w = r.data.offset
            r.data.offset = 0.0
            hides = [(fc.data_path, [(int(round(k.co.x)), k.co.y > 0.5) for k in fc.keyframe_points]) for fc in seq.fcurves(r) if fc.data_path in ("hide_render", "hide_viewport")]
            for k in range(n):
                a = 2.0 * math.pi * k / n
                c = bpy.data.objects.new(f"{r.name}_{k}", r.data)
                for coll in r.users_collection:
                    coll.objects.link(c)
                c.parent = t
                c.location = (r.location.x + w * math.cos(a), r.location.y + w * math.sin(a), r.location.z - 0.002 * (k + 1) * r.data.size)
                c.rotation_euler = (0, 0, 0)
                c.visible_shadow = r.visible_shadow
                for path, pts in hides:
                    for f, v in pts:
                        e2f.key(c, path, f, v)
    return ts


def rim_labels(*args, **kw):
    """seq.labels with round rims (round_rim): for labels with a wide rim."""
    return round_rim(seq.labels(*args, **kw))


def corner_line(cam, text, a, b, col, depth=1.0, dark=False, right=False, size=0.070, y=0.418, name="corner", rider=None, bright=2.0, rim=0.12):
    """The tag or line a visual names for a top corner: letters riding with the camera through frames a..b-1, big
    enough to read in the 480 x 270 previs (capitals 10 px tall there). text: the words, or a list of lines
    that break them (the words stay the same). dark=True: dark ink for a bright wall; otherwise bright thin letter
    plates with a wide dark rim, as the pad labels (padlab). depth: meters from the lens (in a shot with depth of
    field, just in front of what is in focus)."""
    lines = list(text) if isinstance(text, (list, tuple)) else [text]
    mat = (bpy.data.materials.get("corner_ink") or e2f.mat_plain("corner_ink", (0.012, 0.012, 0.014), rough=0.8)) if dark else seq.label_mat(bright)
    ts = seq.labels(cam, a, lines, a, hide=b, cut=True, x=0.845 if right else -0.845, y=y, size=size, small=1.0, gap=1.12, depth=depth,
                    align="RIGHT" if right else "LEFT", col=col, name=name, mat=mat, follow=True, edge=0.0 if dark else rim, thick=0.03)
    round_rim(ts)
    steady(ts, a)
    if rider is not None:                                  # (made with depth=1.0: the rider keeps it in focus)
        ride(ts, rider)
    for t in ts:
        t.visible_shadow = False
        for c in t.children:
            c.visible_shadow = False
    return ts


def focus_rider(cam, a, b, name, step=2):
    """An empty on the camera whose scale is the camera's focus distance (to its target), keyed through frames
    a..b-1. Anything parented to it at depth 1 (local z = -1) keeps its place and size in the picture and stays
    exactly in focus while the camera pushes in or pulls back: seq.labels(..., depth=1.0, follow=True) letters, a
    dial. The lens must not change while they are up. As ch09."""
    r = e2f.empty(name, (0, 0, 0), None)
    r.parent = cam.rig.cam
    pts = []
    for f in sorted(set(list(range(a, b, step)) + [b - 1])):
        m, _ = cam.view(f)
        d = (cam.rig.pivot.matrix_world.translation - m.translation).length
        pts.append((f, (d, d, d)))
    seq.keys(r, "scale", pts, linear=True)
    return r


def ride(objs, rider):
    """Hand seq.labels(..., depth=1.0, follow=True) letters over to a focus_rider. As ch09."""
    for o in objs:
        o.parent = rider
    return objs


def no_mirror(objs):
    """Letters standing over a glossy model (the coast model's sea) are not mirrored in it. As ch07."""
    for o in objs:
        for c in [o] + list(o.children_recursive):
            c.visible_glossy = False
    return objs


def power_node(mat, name="power"):
    """Give a material a Value node `name` (1.0) that multiplies the strength of every Emission node in it. As ch01."""
    import engine_parts as ep
    if name in mat.node_tree.nodes:
        return mat
    nd = e2f.Nodes(mat.node_tree)
    val = ep._value(nd, name, 1.0)
    for n in [n for n in nd.n if n.type == "EMISSION"]:
        s = n.inputs["Strength"]
        src = s.links[0].from_socket if s.is_linked else s.default_value
        nd.l.new(nd.math("MULTIPLY", src, val), s)
    return mat


def aimed_spot(name, loc, power, angle, col, color=(1.0, 0.80, 0.58), blend=0.6, radius=0.02):
    """A spot light that keeps pointing at an empty: key the empty's location to sweep the pool of light. As ch02."""
    li = bpy.data.lights.new(name, "SPOT")
    li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = power, color, rad(angle), blend, radius
    o = e2f.link(bpy.data.objects.new(name, li), col)
    o.location = loc
    aim = e2f.empty(name + "_aim", (0, 0, 0), col)
    con = o.constraints.new("TRACK_TO")
    con.target, con.track_axis, con.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    return o, aim


def stroke(name, pts, r, mat, parent, col):
    """A round line through 3D points, in its parent's coordinates (a curve: draw_on() draws it). As ch07."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2], 1.0)
    cu.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, cu), col)
    o.parent = parent
    return o


def stretch_to(obj, target):
    """Make a unit-long part (built along +Y) reach from its own origin to `target`, whatever moves."""
    con = obj.constraints.new("STRETCH_TO")
    con.target = target
    con.rest_length = 1.0
    con.volume = "NO_VOLUME"
    return con


TABLE_INK = (0.006, 0.006, 0.008)      # the letters' color over the bright model room (as ch10's HALL_INK)


def table_words(col, dark=True):
    """Options for seq.labels on the model table. The room is bright (light walls, daylight), so the letters are
    near-black ink there (dark=True; white letters do not read on the light wall). dark=False: the warm-white
    letters with a dark rim, for words that stand over a dark part of a model (the sea, a dusk backdrop)."""
    if dark:
        return dict(col=col, edge=0.0, mat=bpy.data.materials.get("label_ink") or e2f.mat_plain("label_ink", TABLE_INK, rough=0.9))
    return dict(col=col, edge=0.05, mat=seq.label_mat(0.9))


def ink_labels(*args, rim=0.10, **kw):
    """seq.labels in ink for the bright model room (give it table_words(col)), with a rim in the wall's own pale
    color: over the light wall the rim does not show, and where the camera carries a word across something dark
    (a crate's lid, the black aft end of a model) it keeps the dark letters apart from it."""
    ts = seq.labels(*args, **dict(kw, edge=rim))
    pale = bpy.data.materials.get("label_ink_rim") or e2f.mat_plain("label_ink_rim", (0.86, 0.86, 0.84), rough=0.9)
    for t in ts:
        for r in [c for c in t.children if c.type == "FONT" and c.data.offset > 0.0]:
            r.data.materials.clear()
            r.data.materials.append(pale)
            r.visible_shadow = False
        t.visible_shadow = False
    return round_rim(ts)


def padlab():
    """Label settings on the pad: letters riding with the camera. As ch07's skylab(): most of these words stand
    over a bright sky or a light wall, so the letters are thin plates (no fat sides off the lens axis) that glow
    brighter than the sky, with a wide dark rim that reads as an outline at 480 x 270."""
    return dict(follow=True, depth=3.0, edge=0.12, thick=0.03, mat=seq.label_mat(2.0))


# ----------------------------------------------------------------------------- paper on the desk's wall


def hang(root, x, z, wall_y, roll=0.0):
    """Hang a flat prop's root on the wall (as desk_props.P.on_wall)."""
    root.location = (x, wall_y, z)
    root.rotation_euler = (Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(rad(roll), 4, "Z")).to_euler()
    return root


def wall_slip(dp, text, x, z, wall_y, size=0.024, roll=0.0, name="slip", anchor="LEFT"):
    """A slip of card with one line, pinned to the wall; x is its left end, right end or middle (anchor). As ch01."""
    slip = dp.paper_slip(text, size=size, pad=0.012, name=name)
    w, h = slip["size"]
    dp.pushpin(name + "_pin", slip.root, 0.0, h / 2 - 0.0040, dp.T_CARD, scale=1.1)
    cx = {"LEFT": x + w / 2, "RIGHT": x - w / 2}.get(anchor, x)
    slip.on_wall(cx, z, wall_y, roll=roll)
    return slip


def note_card(dp, lines, size, name="note", pad=0.014, pin=True):
    """A card as wide as its lines need, the lines centered (a long label broken in two). Flat: use .at or .on_wall."""
    p = dp.P(root=dp.emp(name))
    pitch = size * 1.30
    y = (len(lines) - 1) * pitch / 2 - 0.36 * size
    wmax = 0.0
    for i, ln in enumerate(lines):
        t = dp.ink_text(f"{name}_line_{i}", ln, size, p.root, 0.0, y - i * pitch, dp.T_CARD + dp.Z_INK, spacing=1.03)
        x0, x1, _, _ = dp.text_box(t)
        wmax = max(wmax, x1 - x0)
    w, h = wmax + 2 * pad, (len(lines) - 1) * pitch + 0.72 * size + 2 * pad
    dp.slab(name + "_card", w, h, dp.T_CARD, dp.mat("card"), p.root)
    if pin:
        dp.pushpin(name + "_pin", p.root, 0.0, h / 2 - 0.0045, dp.T_CARD, scale=1.2)
    p["size"] = (w, h)
    return p


def big_tag(dp, lines, k=2.3, w=0.13, h=0.060, attach="pin", eyelet="LEFT", name="tag"):
    """The set's amber tag, enlarged k times so its words read from across the room, with one or two lines. Returns
    a holder empty whose origin is the eyelet (the pin): hang() it. eyelet="RIGHT" turns the card end for end (the
    words stay upright), for a tag that hangs to the left of its pin."""
    tag = dp.amber_tag("\n".join(lines), attach=attach, w=w, h=h, name=name)
    t = tag["text"]
    t.data.space_line = 1.22
    dp.fit_width(t, w - 0.044)
    _, _, y0, y1 = dp.text_box(t)
    ex = tag["eyelet_at"][0]
    holder = dp.emp(name + "_holder")
    tag.root.parent = holder
    if eyelet == "RIGHT":
        tag.root.rotation_euler = (0, 0, math.pi)
        tag.root.location = (ex, 0, 0)
        t.rotation_euler = (0, 0, math.pi)
        t.location.y = (y0 + y1) / 2
    else:
        tag.root.location = (-ex, 0, 0)
        t.location.y = -(y0 + y1) / 2
    holder.scale = (k, k, k)
    return holder


# ============================================================================= desk_june: shots 93, 94


def scene_desk_june(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=dict(month="JUNE", year=2026, pins=(1,)), planner=False, shelf=False)
    cal, wy = D["calendar"], D["wall_y"]
    cx, cz = desk.CAL_AT
    s93, s94 = S(93), S(94)

    # ---- shot 93: the June page; the pin comes down onto the 1st; two slips slide in beside it
    s = s93
    a_, b_ = s.text.split(" · ")
    assert (a_, b_) == ("JUNE 1", "FOUR DAYS AFTER")
    x1, y1 = cal["cell"](1)
    X1, Z1 = cx + x1, cz + y1
    cam = seq.Cam(scene, "cam_93", lens=50, fstop=4.0, clip=DESK_CLIP).cut(s.a)
    wide = pose((cx - 0.05, wy, cz + 0.01), 90.0, 1.55, 0.0, lens=50, fstop=4.0)
    near = pose((X1 - 0.075, wy, Z1 - 0.035), 93.0, 0.98, 0.0, lens=50, fstop=4.0)
    cam.path([(s.a, wide), (s.a + 80, near), (s.last, seq.nudge(near, push=0.04, orbit=1.0))])
    fly_in(cal["pins"][1], cam, s.a + 3, s.a + 19, 0.20, 0.62, 0.50)
    xr = cx - 0.22                                         # the slips end just left of the page
    sl_a = wall_slip(dp, a_, xr, Z1 + 0.027, wy, size=0.027, roll=0.6, name="slip_june1", anchor="RIGHT")
    sl_b = wall_slip(dp, b_, xr, Z1 - 0.027, wy, size=0.027, roll=-0.5, name="slip_four", anchor="RIGHT")
    glide(sl_a.root, s.a + 5, s.a + 25, (-0.80, 0.0, 0.0))
    glide(sl_b.root, W("days", s.a) + 6, W("days", s.a) + 26, (-0.80, 0.0, 0.0))
    seq.only([sl_a.root, sl_b.root], 0, s.b)

    # ---- shot 94: the quote card, pinned beside the calendar
    s = s94
    q, src = s.text.split(" · ")
    assert q == '"We will fly again before the end of this year."' and src == "THE COMPANY'S CEO, JUNE 1"
    card = dp.quote_card(q, src, name="quote_fly")
    k = 2.4
    w, h = card["size"]
    dp.pushpin("quote_fly_pin", card.root, 0.0, h / 2 - 0.0065, dp.T_CARD, scale=0.9)
    card.root.scale = (k, k, k)
    QX, QZ = cx + 0.20 + 0.045 + k * w / 2, cz + 0.045
    card.on_wall(QX, QZ, wy, roll=0.7)
    glide(card.root, s.a - 8, s.a + 16, (0.95, 0.0, 0.0))
    seq.only([card.root], s.a, s.b)
    p0 = pose((cx + 0.27, wy, cz - 0.01), 88.0, 1.42, 0.0, lens=50, fstop=4.0)
    p1 = pose((QX - 0.10, wy, QZ - 0.045), 85.0, 1.08, 0.0)
    seq.shot_cam(scene, s, p0, p1, clip=DESK_CLIP)


# ============================================================================= desk_planner: shots 95, 112


def scene_desk_planner(scene):
    import desk
    import desk_props as dp
    import pad as P
    D = desk.build_desk(None, calendar=False, shelf=False, dressing="back", planner=dict(pins=((6, 1),), string=None))
    pl, wy, col = D["planner"], D["wall_y"], D["col"]
    px, pz = desk.PLAN_AT
    zt = pl["top"]
    cw = (1.0 - 0.04) / 12

    def at(m, d):                                          # a date's pin point, in the planner's own coordinates
        x, y = dp.planner_cell(m, d)
        return Vector((x + cw * 0.12, y, zt))

    A, B = at(6, 1), at(12, 31)
    # the far pin, and a string that stretches from the June 1 pin to wherever the far pin goes
    far = dp.pushpin("planner_pin_far", pl.root, B.x, B.y, zt, scale=1.7)
    tip = dp.emp("planner_string_tip", far, (0, 0, 0.007))
    g = P.Geo()
    g.tube((0, 0, 0), (0, 1, 0), 0.0017, 0, 10)
    st = g.finish("planner_string_live", col, [dp.mat("string_red")], smooth=True)
    st.parent = pl.root
    st.location = (A.x, A.y, zt + 0.007)
    stretch_to(st, tip)
    bpy.context.view_layer.update()
    Mw = pl.root.matrix_world.copy()
    Aw, Bw = Mw @ A, Mw @ B

    # ---- shot 95: the string runs from June 1 to December 31; the amber tag is pinned at June 1
    s = S(95)
    bt = s.beats[0]
    assert s.text == "LOOK AT THE CALENDAR" and bt.text == "THE CAUSE: NOT KNOWN YET"
    start = A + Vector((0.014, -0.010, 0.0))
    f0, f1 = s.a + 6, W("calendar", s.a) + 24
    seq.keys(far, "location", [(s.a, tuple(start)), (f0, tuple(start)), (f1, tuple(B))])
    sl = wall_slip(dp, s.text, px + 0.04, pz + 0.328 + 0.008 + 0.0235, wy, size=0.032, anchor="CENTER", roll=-0.4, name="slip_look")
    glide(sl.root, s.a - 8, s.a + 14, (0.95, 0.0, 0.0))
    seq.only([sl.root], s.a, s.b)
    tag = big_tag(dp, bt.text.replace(": ", ":\n").split("\n"), k=2.3, eyelet="RIGHT", name="tag_cause")
    hang(tag, Aw.x - 0.030, Aw.z - 0.004, wy - zt - 0.0004, roll=5.0)
    glide(tag, bt.f - 8, bt.f + 14, (-0.85, 0.0, 0.0))
    seq.only([tag], s.a, s.b)
    cam = seq.Cam(scene, "cam_95", lens=50, fstop=4.0, clip=DESK_CLIP).cut(s.a)
    wide = pose((px + 0.02, wy, pz + 0.01), 92.0, 1.95, 0.0, lens=50, fstop=4.0)
    near = pose((Aw.x - 0.07, wy, Aw.z - 0.022), 88.0, 1.12, 0.0, lens=50, fstop=4.0)
    cam.path([(s.a, wide), (bt.f - 14, seq.nudge(wide, push=0.06)), (bt.f + 30, near), (s.last, seq.nudge(near, push=0.03, orbit=-1.5))])

    # ---- shot 112: the far pin at December 31; a January 2027 page slides in beside the planner; the pin is pulled
    #      and moved onto it, and the string goes with it
    s = S(112)
    bt = s.beats[0]
    ma, mb = bt.text.split(" · ")
    assert s.text == "AND THE PROMISE?" and (ma, mb) == ("REPORTED: AN INTERNAL MEMO", "RETURN IN JANUARY 2027")
    f_page = W("memo", s.a) - 6
    sl = wall_slip(dp, s.text, Bw.x - 0.17, pz - 0.328 - 0.008 - 0.024, wy, size=0.030, anchor="CENTER", roll=-0.5, name="slip_promise")
    home = Vector(sl.root.location)
    away = home + Vector((-0.80, 0.0, 0.0))
    seq.keys(sl.root, "location", [(s.a - 6, tuple(away)), (s.a + 16, tuple(home)), (f_page + 2, tuple(home)), (f_page + 26, tuple(away))])
    seq.only([sl.root], s.a, s.b)
    JX, JZ = 0.53, 1.37
    jan = dp.wall_calendar("JANUARY", 2027, name="cal_jan").on_wall(JX, JZ, wy, roll=0.6)
    glide(jan.root, f_page, f_page + 24, (0.95, 0.0, 0.0))
    seq.only([jan.root], s.a, s.b)
    J = Mw.inverted() @ Vector((JX - 0.125, wy, JZ + 0.212))
    J.z = zt
    f_pull = bt.f - 4
    lift = Vector((0.0, 0.0, 0.035))
    seq.keys(far, "location", [(f_pull, tuple(B)), (f_pull + 6, tuple(B + lift)), (f_pull + 22, tuple(J + lift)), (f_pull + 28, tuple(J))])
    nx = JX + 0.20 + 0.035
    n1 = note_card(dp, ["REPORTED:", "AN INTERNAL MEMO"], 0.032, name="note_memo")
    assert " ".join(["REPORTED:", "AN INTERNAL MEMO"]) == ma
    n1.on_wall(nx + n1["size"][0] / 2, JZ + 0.130, wy, roll=-0.6)
    n2 = note_card(dp, ["RETURN IN", "JANUARY 2027"], 0.032, name="note_return")
    assert " ".join(["RETURN IN", "JANUARY 2027"]) == mb
    n2.on_wall(nx + n2["size"][0] / 2, JZ + 0.015, wy, roll=0.5)
    glide(n1.root, bt.f - 6, bt.f + 14, (0.90, 0.0, 0.0))
    f2 = W("2027", bt.f) - 4
    glide(n2.root, f2, f2 + 20, (0.90, 0.0, 0.0))
    seq.only([n1.root, n2.root], s.a, s.b)
    cam = seq.Cam(scene, "cam_112", lens=50, fstop=4.0, clip=DESK_CLIP).cut(s.a)
    A0 = pose((Bw.x - 0.13, wy, Bw.z - 0.05), 90.0, 0.85, 0.0, lens=50, fstop=4.0)
    Bp = pose((0.65, wy, 1.37), 90.0, 1.42, 0.0, lens=50, fstop=4.0)
    cam.path([(s.a, A0), (f_page - 4, seq.nudge(A0, push=0.05, orbit=2.0)), (bt.f + 2, Bp), (s.last, seq.nudge(Bp, push=0.03, orbit=-1.5))])


# ============================================================================= desk_strips: shot 97


def scene_desk_strips(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(0.30, 0.12))
    z = D["top"]
    s = S(97)
    bt = s.beats[0]
    head, rest = s.text.split(": ")
    m0, m1 = rest.split(" \u2192 ")
    assert head == "2016, ANOTHER PAD ON THAT COAST" and (m0, m1) == ("SEPT 2016", "DEC 2017") and bt.text == "ABOUT 15 MONTHS"
    SIZE, LY, T0, T1 = 0.026, -0.155, 0.20, 0.80
    long = dp.timeline_strip([(T0, m0), (T1, m1)], length=0.80, width=0.16, roll=False, bracket=(T0, T1, bt.text), size=SIZE, name="strip_long")
    long.at(0.0, LY, z + 0.0004, turn=0.6)
    yl = -0.16 * 0.20
    bl = long["bracket_label"]
    bl.location.y = yl - 0.012 - 0.007 - 0.72 * 0.9 * SIZE
    # the arrow between the two dates (the storyboard's "\u2192"), drawn in ink
    ya = yl + 0.021 + 0.36 * SIZE
    xa0, xa1 = long["x_of"](T0) + 0.100, long["x_of"](T1) - 0.090
    arrow = dp.Ink().rect(xa0, ya - 0.0014, xa1 - 0.012, ya + 0.0014)
    arrow.polys.append([(xa1, ya), (xa1 - 0.020, ya + 0.0085), (xa1 - 0.020, ya - 0.0085)])
    arrow = arrow.build("strip_long_arrow", dp.mat("ink"), long.root, dp.T_SHEET + dp.Z_INK)
    # the short strip above it: this year's promise, about seven months, to the same scale (two dots, no words)
    span = (T1 - T0) * 0.70 * 7.0 / 15.0
    sx = -0.10
    ta = ((0.0 + long["x_of"](T0)) - (sx - 0.21)) / 0.42
    short = dp.timeline_strip([(ta, ""), (ta + span / 0.42, "")], length=0.52, roll=False, name="strip_short").at(sx, 0.035, z + 0.0004, turn=-1.0)
    slip = dp.paper_slip(head + ":", size=0.024, name="slip_2016").at(-0.10, -0.045, z + 0.0004, turn=1.2)

    glide(long.root, s.a + 4, s.a + 34, (1.05, 0.03, 0.0))
    f = W("coast", s.a) - 14
    glide(slip.root, f, f + 20, (-0.85, 0.03, 0.0))
    f0 = W("2016", s.a) - 2
    f1 = W("took", s.a) - 6
    for (dot, lab), f, key in zip(long["marks"], (f0, f1), ("m0", "m1")):
        wipe_one(dot, f, f + 6, key + "dot", soft=0.002)
        wipe_one(lab, f + 3, f + 17, key + "lab")
    wipe_one(arrow, f0 + 24, f1 + 2, "arrow")
    draw_on(long["bracket"], bt.f - 2, bt.f + 14)
    wipe_one(bl, bt.f + 5, bt.f + 21, "bracket")
    cam = seq.Cam(scene, "cam_97", lens=45, fstop=6.3, clip=DESK_CLIP, shift=-0.04).cut(s.a)
    p0 = pose((-0.04, -0.070, z), 92.0, 0.52, 0.90, lens=45, fstop=6.3)
    p1 = pose((0.0, -0.122, z), 90.0, 0.45, 0.80, lens=45, fstop=6.3)
    cam.path([(s.a, p0), (bt.f - 20, p1), (s.last, seq.nudge(p1, push=0.04, orbit=-2.0))])
    return short


# ============================================================================= desk_board: shots 98, 103


def scene_desk_board(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, board=True, dressing="back")
    z, wy = D["top"], D["wall_y"]
    s98, s103 = S(98), S(103)
    plan = dp.plan_drawing().at(0.0, -0.11, z + 0.0004, turn=0.8)          # as desk.layout_board()
    w, h = plan["size"]

    # ---- shot 98: the drawing unrolls across the desk (the paper and its ink are wiped on, the roll rides the edge)
    s = s98
    assert s.text == "THE PLAN BEHIND THE PROMISE"
    roll = plan["rolls"][1]
    rl = tuple(roll.location)
    x0, x1 = -w / 2 + 0.06, rl[0]
    u0, u1 = s.a + 3, s.a + 44
    parts = [plan["sheet"]] + [bpy.data.objects[f"plan_lines_{i}"] for i in range(3)] + [bpy.data.objects["plan_title_bars"]]
    for i, o in enumerate(parts):
        m = seq.add_reveal(seq.own_material(o, f"unroll{i}"), "OBJECT", soft=0.004)
        seq.val_keys(m, "reveal", [(u0, x0), (u1, x1)])
    seq.keys(roll, "location", [(u0, (x0, rl[1], rl[2])), (u1, rl)])
    lines = ["THE PLAN", "BEHIND THE PROMISE"]
    assert " ".join(lines) == s.text
    card = note_card(dp, lines, 0.045, name="card_plan", pin=False).at(0.17, 0.045, z + 0.0012, turn=-2.0)
    f = W("plan", s.a) - 4
    glide(card.root, f, f + 22, (0.95, 0.04, 0.0))
    seq.only([card.root], 0, s.b)
    p0 = pose((0.0, -0.10, z), 93.0, 0.66, 0.98, lens=40, fstop=8.0)
    p1 = pose((0.03, -0.08, z), 90.0, 0.60, 0.90)
    seq.shot_cam(scene, s, p0, p1, clip=DESK_CLIP, shift=-0.06)

    # ---- shot 103: the evidence board; two more red strings draw themselves from pin to pin
    s = s103
    assert s.text == "MEANWHILE: THE INVESTIGATION"
    board = D["board"]
    bx, bz = desk.PLAN_AT
    slip = wall_slip(dp, s.text, bx, bz + 0.33 + 0.028 + 0.012 + 0.025, wy, size=0.036, anchor="CENTER", roll=-0.4, name="slip_invest")
    glide(slip.root, s.a - 8, s.a + 14, (0.95, 0.0, 0.0))
    seq.only([slip.root], s.a, s.b)
    f = W("investigation", s.a)
    draw_on(board["strings"][4], f - 4, f + 12)
    draw_on(board["strings"][5], f + 12, f + 28)
    p0 = pose((bx + 0.02, wy, bz + 0.07), 93.0, 2.02, 0.0, lens=50, fstop=4.0)
    p1 = pose((bx, wy, bz + 0.09), 90.0, 1.74, 0.0)
    seq.shot_cam(scene, s, p0, p1, clip=DESK_CLIP)


# ============================================================================= desk_dec: shot 114


def scene_desk_dec(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, calendar=False, planner=False, shelf=False)
    wy, col = D["wall_y"], D["col"]
    cx, cz = desk.CAL_AT
    s = S(114)
    b_end, b_tag = s.beats
    ea, eb = b_end.text.split(" · ")
    assert s.text == "THE YEAR ENDED WITHOUT THAT FLIGHT" and (ea, eb) == ("END OF 2026", "LAST FLIGHT: APRIL") and b_tag.text == "LAUNCH DATE: NOT ANNOUNCED"
    # January 2027 hangs on the wall; the December 2026 page lies over it, on a hinge along its top edge
    jan = dp.wall_calendar("JANUARY", 2027, name="cal_jan").on_wall(cx, cz, wy, roll=-0.8)
    dec = dp.wall_calendar("DECEMBER", 2026, rings=(31,), name="cal_dec")
    for part in ("_pad", "_strip", "_nail", "_hanger"):   # one page of the same calendar: no pad, binding or nail of its own
        bpy.data.objects.remove(bpy.data.objects["cal_dec" + part], do_unlink=True)
    w, h = dec["size"]
    hinge = dp.emp("cal_dec_hinge")
    hang(hinge, cx, cz + h / 2 - 0.006, wy, roll=-0.8)
    flip = dp.emp("cal_dec_flip", hinge)
    dec.root.parent = flip
    dec.root.location = (0.0, -(h / 2 - 0.006), 0.0008)
    f_flip = b_tag.f - 10
    seq.keys(flip, "rotation_euler", [(f_flip, 0.0), (f_flip + 28, rad(-176.0))], index=0)
    draw_on(dec["rings"][31], s.a + 6, s.a + 26)
    # the words, on paper to the right of the calendar
    nx = cx + 0.20 + 0.04
    lines = ["THE YEAR ENDED", "WITHOUT THAT FLIGHT"]
    assert " ".join(lines) == s.text
    n1 = note_card(dp, lines, 0.030, name="note_year")
    n1.on_wall(nx + n1["size"][0] / 2, cz + 0.115, wy, roll=-0.5)
    glide(n1.root, s.a - 6, s.a + 16, (0.95, 0.0, 0.0))
    sl2 = wall_slip(dp, ea, nx, cz + 0.015, wy, size=0.030, roll=0.5, name="slip_end")
    glide(sl2.root, b_end.f - 4, b_end.f + 16, (0.95, 0.0, 0.0))
    sl3 = wall_slip(dp, eb, nx, cz - 0.045, wy, size=0.030, roll=-0.4, name="slip_april")
    f = W("flown", b_end.f) - 8
    glide(sl3.root, f, f + 20, (0.95, 0.0, 0.0))
    # the amber tag comes in from the left onto the January page, once December has turned over
    tag = big_tag(dp, b_tag.text.replace(": ", ":\n").split("\n"), k=2.6, name="tag_launch")
    hang(tag, cx - 0.155, cz + 0.02, wy - jan["top"] - 0.0006, roll=-5.0)
    glide(tag, f_flip + 20, f_flip + 42, (-0.95, 0.0, 0.0))
    cam = seq.Cam(scene, "cam_114", lens=50, fstop=4.0, clip=DESK_CLIP).cut(s.a)
    p0 = pose((cx + 0.14, wy, cz - 0.05), 90.0, 1.45, 0.0, lens=50, fstop=4.0)
    p1 = seq.nudge(p0, push=0.05, orbit=1.5)
    p2 = pose((cx + 0.13, wy, cz - 0.03), 89.0, 1.47, 0.0, lens=50, fstop=4.0)
    cam.path([(s.a, p0), (f_flip - 6, p1), (f_flip + 36, p2), (s.last, seq.nudge(p2, push=0.03))])
    corner_line(cam, CORNER_ASOF, s.a, s.b, col, depth=1.33, dark=True, right=True)


# ============================================================================= desk_shelf: shot 119


def wall_card(dp, lines, size, w, h, name="notice"):
    """A card pinned to the wall with two lines of words (use .on_wall). As ch06."""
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
    D = desk.build_desk(None, dressing="back", shelf=dict(empty=None, thin=5))
    s = S(119)
    shelf = D["shelf"]
    thin = shelf["thin"]
    tx = desk.SHELF_AT[0] + thin.location.x
    top = desk.SHELF_AT[1] + shelf["top"]
    lines = ["THE MARKET", "HAS READ WORSE"]
    assert " ".join(lines) == s.text
    card = wall_card(dp, lines, 0.041, 0.52, 0.135).on_wall(tx - 0.02, top + 0.108, D["wall_y"], roll=-0.7)
    seq.slide(card.root, s.a - 12, s.a + 14, (0.0, 0.0, 0.50))          # down the wall from above, already coming at the cut
    # the thin folder slides into its place between the fat binders, and stays a little proud of them
    x, y, zl = thin.location
    seq.keys(thin, "location", [(s.a, (x, y - 0.33, zl + 0.012)), (s.a + 8, (x, y - 0.33, zl + 0.012)), (s.a + 44, (x, y - 0.045, zl + 0.004)), (s.a + 52, (x, y - 0.045, zl))])
    p0 = pose((tx - 0.03, desk.WALL_Y - 0.12, top - 0.070), 80.0, 1.50, 0.10, lens=50, fstop=4.0)
    p1 = pose((tx - 0.005, desk.WALL_Y - 0.12, top - 0.058), 85.0, 1.24, 0.08)
    seq.shot_cam(scene, s, p0, p1, clip=DESK_CLIP, shift=-0.03)


# ============================================================================= the engine set: small helpers

Z = (0, 0, 1)


def room_lights(names=("key", "rim", "front_fill", "wall_wash", "wall_wash_left")):
    """The engine room's lamps: {name: (light, watts)}. As ch04."""
    return {n: (bpy.data.objects[n].data, bpy.data.objects[n].data.energy) for n in names if n in bpy.data.objects}


def dim_lights(lights, pts):
    """Key the room lamps to a fraction of their power: pts = [(frame, fraction), ...]. As ch04."""
    for li, base in lights.values():
        seq.keys(li, "energy", [(f, base * k) for f, k in pts])


def power_keys(mats, pts):
    """Key the Value node "power" of several materials to fractions of what the set gave them."""
    for m in mats:
        base = seq.node(m, "power").default_value
        seq.val_keys(m, "power", [(f, base * k) for f, k in pts])


def flat_card(name, outline, t, col, mat):
    """A card cut from an (x, y) outline, t thick, lying in its own XY plane (its face is +Z, as the label letters)."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y, -t / 2)) for x, y in outline]
    b = [bm.verts.new((x, y, t / 2)) for x, y in outline]
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return e2f._finish(name, bm, col, 40, 0.0, [mat])


def face_tag(col, lines, w, h, size, cord=0.0, paper=(0.72, 0.36, 0.02), ink=(0.05, 0.012, 0.0), name="face_tag", glow=0.0, side=False):
    """A paper tag (amber unless told otherwise) hanging on a cord, built facing +Z so seq.attach() can stand it in
    the camera's picture. Returns the pivot: the top of the cord; the card hangs below it (-Y). Swing it about Z.
    glow: the paper and its ink show their own colors at this strength whatever lamps stand near (a tag that rides
    with the camera passes close to the set's lamps, which bleach it).
    side: the tag streams sideways (-X) from the end of its cord instead, eyelet in its short end, like a label in
    the wind; the pivot is the far end of the cord."""
    if side:
        return _side_tag(col, lines, w, h, size, cord, paper, ink, name, glow)
    pivot = e2f.empty(name, (0, 0, 0), col)
    c = min(0.14 * h, 0.10 * w)
    y0 = -cord
    card = flat_card(name + "_card", [(-w / 2, y0 - h), (w / 2, y0 - h), (w / 2, y0 - c), (w / 2 - c, y0), (-w / 2 + c, y0), (-w / 2, y0 - c)], 0.004 * h, col,
                     e2f.mat_emission(name + "_paper", paper, glow)[0] if glow else e2f.mat_plain(name + "_paper", paper, rough=0.8))
    card.parent = pivot
    eye = y0 - 0.10 * h
    dark = e2f.mat_plain(name + "_cord", (0.03, 0.03, 0.03), rough=0.8)
    ring = e2f.lathe(name + "_eyelet", [(0.0, 0.016 * h), (0.0, 0.036 * h), (0.010 * h, 0.036 * h), (0.010 * h, 0.016 * h)], 24, col,
                     [e2f.mat_metal(name + "_brass", (0.55, 0.42, 0.18), rough=0.3, aniso=0.0)])
    ring.rotation_euler = (0, -math.pi / 2, 0)             # the lathe's axis (X) -> the card's normal (Z)
    ring.parent = pivot
    ring.location = (0, eye, 0.002 * h)
    if cord:
        s = e2f.box(name + "_string", (0.010 * h, cord + 0.10 * h, 0.006 * h), (0, (eye + 0.0) / 2, 0.006 * h), col, dark, bevel=0)
        s.parent = pivot
    pitch = size * 1.34
    top = y0 - 0.20 * h - (h * 0.80 - pitch * (len(lines) - 1) - 0.72 * size) / 2 - 0.72 * size
    inkm = e2f.mat_emission(name + "_ink", ink, glow)[0] if glow else e2f.mat_plain(name + "_ink", ink, rough=0.9)
    for i, body in enumerate(lines):
        t = e2f.text(f"{name}_t{i}", body, size, (0, 0, 0), 0.0, col, inkm, extrude=0.002 * h)
        t.parent = pivot
        t.rotation_euler = (0, 0, 0)
        t.location = (0, top - i * pitch, 0.003 * h)
    return pivot


def _side_tag(col, lines, w, h, size, cord, paper, ink, name, glow):
    pivot = e2f.empty(name, (0, 0, 0), col)
    c = min(0.22 * h, 0.10 * w)
    x1, x0 = -cord, -cord - w
    card = flat_card(name + "_card", [(x0, -h / 2), (x1 - c, -h / 2), (x1, -h / 2 + c), (x1, h / 2 - c), (x1 - c, h / 2), (x0, h / 2)], 0.004 * h, col,
                     e2f.mat_emission(name + "_paper", paper, glow)[0] if glow else e2f.mat_plain(name + "_paper", paper, rough=0.8))
    card.parent = pivot
    eye = x1 - 0.12 * h
    ring = e2f.lathe(name + "_eyelet", [(0.0, 0.016 * h), (0.0, 0.036 * h), (0.010 * h, 0.036 * h), (0.010 * h, 0.016 * h)], 24, col,
                     [e2f.mat_metal(name + "_brass", (0.55, 0.42, 0.18), rough=0.3, aniso=0.0)])
    ring.rotation_euler = (0, -math.pi / 2, 0)
    ring.parent = pivot
    ring.location = (eye, 0, 0.002 * h)
    st = e2f.box(name + "_string", (-eye, 0.012 * h, 0.006 * h), (eye / 2, 0, 0.006 * h), col, e2f.mat_plain(name + "_cord", (0.03, 0.03, 0.03), rough=0.8), bevel=0)
    st.parent = pivot
    pitch = size * 1.34
    inkm = e2f.mat_emission(name + "_ink", ink, glow)[0] if glow else e2f.mat_plain(name + "_ink", ink, rough=0.9)
    for i, body in enumerate(lines):
        t = e2f.text(f"{name}_t{i}", body, size, (0, 0, 0), 0.0, col, inkm, extrude=0.002 * h)
        t.parent = pivot
        t.rotation_euler = (0, 0, 0)
        t.location = ((x0 + eye - 0.05 * h) / 2, (len(lines) - 1) * pitch / 2 - 0.36 * size - i * pitch, 0.003 * h)
    return pivot


def cam_lamp(cam, x, y, depth, off, size, watts, col, name="cam_lamp", spread=60.0):
    """A small soft lamp that rides with the camera and lights a card standing at (x, y, depth) of its picture
    (meters, camera space) from `off` away (an offset from the card in camera space: keep it off the lens axis,
    or the card glares)."""
    li = bpy.data.lights.new(name, "AREA")
    li.shape, li.size, li.energy, li.color, li.spread = "SQUARE", size, watts, (1.0, 0.95, 0.88), rad(spread)
    o = e2f.link(bpy.data.objects.new(name, li), col)
    o.parent = cam.rig.cam
    o.location = (x + off[0], y + off[1], -depth + off[2])
    o.rotation_euler = (-Vector(off)).to_track_quat("-Z", "Y").to_euler()
    return o


def valve_lights(col, at, name, k=1.0):
    """The three lamps on a valve that hangs in the air at `at`: a warm key from the upper left front, a cool rim
    from behind, a little fill from the right. The same in shots 107, 108 and 109."""
    at = Vector(at)
    return [
        e2f.area_light(name + "_key", (at.x - 1.3, at.y - 2.3, at.z + 1.9), tuple(at), (1.4, 1.4), 300 * k, (1.0, 0.95, 0.88), col),
        e2f.area_light(name + "_rim", (at.x + 1.7, at.y + 1.9, at.z + 1.2), tuple(at), (1.8, 0.6), 380 * k, (0.74, 0.86, 1.0), col),
        e2f.area_light(name + "_fill", (at.x + 1.6, at.y - 2.6, at.z - 0.2), tuple(at), (1.5, 1.5), 50 * k, (0.90, 0.95, 1.0), col),
    ]


# ============================================================================= eng_cluster: shot 105


def scene_eng_cluster(scene):
    import engine as eng
    made = eng.build_set("CLUSTER_DARK")                   # seven dark bells and one amber ring (chapter 9 comes back to it)
    cl, col = made["cluster"], made["col"]
    s = S(105)
    date, tagged = s.text.split(" · ")
    assert date == "AUGUST 5" and tagged == "WHICH ENGINE: NOT PUBLIC"
    # the ring and its lamp go from bell to bell and never settle (it is on the move at both cuts)
    ring, lamp = cl["ring"], cl["lights"][-1]
    bells = cl["bells"]
    HOME = 2                                               # the bell the set builds the ring at
    order = [4, 1, 6, 3, 0, 5, 2, 6, 1, 4, 0, 3, 5, 2]
    step = 11
    r0, l0 = Vector(ring.location), Vector(lamp.location)
    pts_r, pts_l = [], []
    f, i = s.a - 16, 0
    while f <= s.last + 2 * step:
        d = bells[order[i % len(order)]] - bells[HOME]
        pts_r.append((f, tuple(r0 + d)))
        pts_l.append((f, tuple(l0 + d)))
        f += step
        i += 1
    seq.keys(ring, "location", pts_r)
    seq.keys(lamp, "location", pts_l)
    cam = seq.shot_cam(scene, s, pose((1.75, 0.0, 8.5), 69, 2.95, -11.3, lens=24), pose((1.75, 0.0, 8.5), 74, 2.8, -10.3), clip=(0.05, 300.0))
    seq.labels(cam, s.a + 34, [date], s.a + 4, hide=s.b, cut=True, x=0.52, y=0.075, size=0.085, near=0.0, col=col, name="aug5", thick=0.04, follow=False)
    # the amber tag hangs beside the cluster, in the dark right half of the picture
    D = 2.0
    fh = D * seq.SENSOR_H / 24.0
    lines = ["WHICH ENGINE:", "NOT PUBLIC"]
    assert " ".join(lines) == tagged
    tag = face_tag(col, lines, 0.50 * fh, 0.215 * fh, 0.050 * fh, cord=0.09 * fh, name="tag_which", glow=0.85)
    seq.attach(tag, cam, s.a, 0.52, 0.52, D)
    seq.keys(tag, "rotation_euler", [(s.a - 20, rad(-5.0)), (s.a + 8, rad(3.2)), (s.a + 30, rad(-2.0)), (s.a + 52, rad(1.0)), (s.b + 6, rad(-0.4))], index=2)


# ============================================================================= eng_cut: shots 106, 107

FLOAT_AT = (5.3, -2.4, 5.35)           # where the valve hangs once it has left the engine (shot 107)


def scene_eng_cut(scene):
    import engine as eng
    made = eng.build_set("CUTAWAY")                        # the glass engine, running, as chapter 4 left it
    col, M, engine = made["col"], made["M"], made["engine"]
    lights = room_lights()
    valve = engine["valve"]
    EZ, TPX = eng.EXIT_Z, eng.TPX
    V = Vector((TPX + 0.52, 0.0, EZ + 3.36))               # the valve, in the oxygen line between the pump and the preburner
    s106, s107 = S(106), S(107)
    A, END = s106.a, s107.b
    valve["parts"]["ball"].rotation_euler = (0, 0, rad(90.0))      # shut, for when it comes apart (nobody sees it before)
    seq.run_phase(M["flow_lox"], A, END, 0.34)
    seq.run_phase(M["flow_fuel"], A, END, 0.30)
    seq.run_phase(M["flow_hot"], A, END, 0.42)

    # ---- shot 106: everything but the blue oxygen line dims; the camera dives along it to the valve
    s = s106
    q, src = s.text.split(" · ")
    assert q == '"The anomaly originated at the main oxygen valve on one of the BE-4 engines."' and src == "THE COMPANY'S CEO, AUG 5"
    others = [M[k] for k in ("flow_fuel", "flow_hot", "glow_hot", "glow_white", "glow_flame", "plume_sheath", "plume_mid")]
    power_keys(others, [(A + 8, 1.0), (A + 46, 0.14)])
    tail = bpy.data.objects["tail_light"].data
    seq.keys(tail, "energy", [(A + 8, tail.energy), (A + 46, tail.energy * 0.14)])
    dim_lights(lights, [(A + 8, 1.0), (A + 46, 0.45)])
    # one lens all the way (the words ride with the camera), the engine kept in the left of the picture: the words
    # stand on the right, over the dark wall
    LENS = 45.0
    cam = seq.Cam(scene, "cam_106", lens=LENS, fstop=None).cut(s.a)
    f_valve = W("valve", s.a) + 8

    def off(az, k):                                        # k meters toward the picture's right for a camera at az
        return Vector((math.sin(rad(az)), math.cos(rad(az)), 0.0)) * k

    end = pose(V + off(78, 0.30) + Vector((0, 0, 0.02)), 78, 1.85, 0.16, lens=LENS)
    cam.path([
        (s.a, pose(Vector((0.45, 0.0, EZ + 2.2)) + off(61, 1.0), 61, 12.8, -1.3, lens=LENS)),
        (s.a + 44, pose(Vector((TPX + 0.16, 0.30, EZ + 3.55)) + off(70, 0.35), 70, 4.5, 0.55, lens=LENS)),
        (s.a + 76, pose(Vector((TPX + 0.24, 0.02, EZ + 2.98)) + off(74, 0.42), 74, 2.72, 0.22, lens=LENS)),
        (f_valve, end),
        (s.last, seq.nudge(end, push=0.07, orbit=3.0)),
    ])
    lines = ['"The anomaly originated', "at the main oxygen valve", "on one of the", 'BE-4 engines."']
    assert " ".join(lines) == q
    f_one = W("one", W("valve", s.a))
    shows = [W("The", s.a) - 3, W("at", s.a) - 3, f_one - 8, W("engines", f_one) - 10]
    words = dict(hide=s.b, cut=True, x=0.075, depth=1.25, align="LEFT", col=col, follow=True, edge=0.06, mat=seq.label_mat(0.9), thick=0.04)
    seq.labels(cam, s.a, lines, shows, y=0.385, size=0.062, small=1.0, gap=1.32, name="quote_106", **words)
    seq.labels(cam, s.a, [src], W("engines", f_one) + 14, y=0.385 - 4 * 0.082 - 0.006, size=0.042, name="source_106", **words)

    # ---- shot 107: the valve floats free of the engine, turns level and comes apart in a line
    s = s107
    assert s.text == "MAIN OXYGEN VALVE"
    root = valve["root"]
    F = Vector(FLOAT_AT)
    f0, f1 = s.a + 3, s.a + 34
    home, away = Vector(root.location), F - Vector((0, 0, EZ))
    seq.keys(root, "location", [(f0, tuple(home)), (f1, tuple(away))])
    seq.keys(root, "scale", [(f0, (eng.VALVE_SCALE,) * 3), (f1, (1.0, 1.0, 1.0))])
    q0 = root.rotation_euler.to_quaternion()
    q1 = Matrix.Identity(3).to_quaternion()
    if q0.dot(q1) < 0:
        q1.negate()
    root.rotation_mode = "QUATERNION"
    seq.keys(root, "rotation_quaternion", [(f0, tuple(q0)), (f1, tuple(q1))])
    e0, e1 = s.a + 27, s.a + 56
    for name, off in valve["offsets"].items():
        seq.keys(valve["parts"][name], "location", [(e0, (0.0, 0.0, 0.0)), (e1, tuple(off))])
    lamps = valve_lights(col, F, "float")
    for li in lamps:
        seq.keys(li.data, "energy", [(s.a - 1, 0.0), (f0, 0.0), (f1, li.data.energy)])
    dim_lights(lights, [(f0, 0.45), (e1, 0.10)])
    power_keys(others + [M["flow_lox"]], [(f0, 1.0), (e1, 0.25)])
    seq.keys(tail, "energy", [(f0, tail.energy), (e1, tail.energy * 0.25)])
    cam = seq.Cam(scene, "cam_107", lens=50, fstop=4.0).cut(s.a)
    T = F + Vector((0.0, 0.0, -0.06))
    there = pose(T, 93, 3.45, 0.42, lens=50, fstop=4.0)
    cam.path([
        (s.a, pose((V.x + 0.1, V.y - 0.1, V.z - 0.05), 74, 3.7, 0.50, lens=50, fstop=4.0)),
        (f1 + 4, there),
        (s.last, seq.nudge(there, push=0.03, orbit=4.0)),
    ])
    seq.labels(cam, s.last, [s.text], f1 - 2, hide=s.b, cut=True, x=-0.10, y=0.345, size=0.074, near=0.0, col=col, name="mov", edge=0.05, mat=seq.label_mat(0.9))
    # three short lines in the corner, dimmer than the label: a note, well clear of the label's end (in one line it
    # lay right over the label like a heading; in two, its long second line ran on from the label's own row)
    tag_lines = ["GENERIC VALVE,", "NOT THE REAL", "DESIGN"]
    assert " ".join(tag_lines) == CORNER_VALVE
    corner_line(cam, tag_lines, s.a, s.b, col, right=True, rider=focus_rider(cam, s.a, s.b, "rider_107"), bright=0.5)


# ============================================================================= eng_air: shots 108, 109


def cue_dial(col, M, r, name="cue"):
    """A timing dial without lettering: a dark face in a bright rim, twelve ticks, one amber cue mark at the top
    and a hand. It lies in its own XY plane facing +Z. Returns (root, hand, the cue mark's strength socket)."""
    import engine_parts as ep
    root = e2f.empty(name, (0, 0, 0), col)
    P = ep.Parts()
    P.lathe("lab_dark", [(-0.25 * r, 0.0), (-0.25 * r, r), (0.0, r), (0.0, 0.0)], seg=64)
    P.torus("bright", (0, 0, 0), Z, r, 0.07 * r, 64, 10)
    P.lathe("bright", [(0.0, 0.0), (0.0, 0.10 * r), (0.07 * r, 0.10 * r), (0.07 * r, 0.0)], seg=24)
    for o in P.finish(name, col, M, parent=root).values():
        o.parent = root
    tick, _ = e2f.mat_emission(name + "_tick", (0.82, 0.90, 1.0), 1.5)
    for k in range(1, 12):
        a = math.pi / 2 - k * math.pi / 6
        ln, wd = 0.16 * r, 0.04 * r
        rr = 0.88 * r - ln / 2
        t = e2f.box(f"{name}_tick{k}", (ln, wd, 0.02 * r), (rr * math.cos(a), rr * math.sin(a), 0.02 * r), col, tick, bevel=0)
        t.rotation_euler = (0, 0, a)
        t.parent = root
    cue, sock = e2f.mat_emission(name + "_cue", (1.0, 0.50, 0.06), 1.6)
    mk = e2f.box(name + "_mark", (0.11 * r, 0.34 * r, 0.03 * r), (0.0, 0.76 * r, 0.02 * r), col, cue, bevel=0)
    mk.parent = root
    hand = e2f.empty(name + "_hand", (0, 0, 0.05 * r), col)
    hand.parent = root
    bar = e2f.box(name + "_hand_bar", (0.84 * r, 0.06 * r, 0.02 * r), (0.34 * r, 0, 0), col, M["bar_on"], bevel=0)
    bar.parent = hand
    return root, hand, sock


def thermo_tag(col, loc, w=0.15, h=0.215, string_to=None, name="thermo"):
    """A paper tag with a thermometer drawn on it (no numbers): the blue column stands low. Faces the -Y cameras."""
    import engine_parts as ep
    root = ep.paper_tag(name, [], col, loc, yaw=-90.0, tilt=(0, 4), w=w, h=h, paper=(0.62, 0.58, 0.48), string_to=string_to)
    ink = e2f.mat_plain(name + "_ink", (0.02, 0.02, 0.025), rough=0.6)
    glass = e2f.mat_plain(name + "_glass", (0.86, 0.88, 0.90), rough=0.3)
    blue = e2f.mat_plain(name + "_blue", (0.04, 0.22, 0.90), rough=0.4, emission=0.5)
    zb, zt = -h + 0.052, -0.052                           # the bulb's middle, the top of the tube
    rb, rt = 0.027, 0.0115
    yc = -0.018

    def disc(nm, r, z, mat, x):
        o = e2f.lathe(f"{name}_{nm}", [(0.0, 0.0), (0.0, r), (0.0004, r), (0.0004, 0.0)], 32, col, [mat])
        o.parent = root
        o.location = (x, yc, z)

    def bar(nm, wd, z0, z1, mat, x, y=None):
        o = e2f.box(f"{name}_{nm}", (0.0004, wd, z1 - z0), (x, yc if y is None else y, (z0 + z1) / 2), col, mat, bevel=0)
        o.parent = root

    for i, (grow, mat) in enumerate(((0.0, ink), (-0.0035, glass))):
        x = 0.0010 + 0.0005 * i
        disc(f"bulb{i}", rb + grow, zb, mat, x)
        bar(f"tube{i}", 2 * (rt + grow), zb, zt, mat, x)
        disc(f"cap{i}", rt + grow, zt, mat, x)
    disc("bulb_blue", rb - 0.0075, zb, blue, 0.0020)
    bar("column", 2 * (rt - 0.0065), zb, zb + 0.046, blue, 0.0020)
    n = 9
    for k in range(n):
        z = zb + 0.050 + (zt - zb - 0.060) * k / (n - 1)
        wd = 0.024 if k % 4 == 0 else 0.014
        bar(f"tick{k}", wd, z - 0.0013, z + 0.0013, ink, 0.0012, y=yc + rt + 0.010 + wd / 2)
    return root


def scene_eng_air(scene):
    import engine as eng
    import engine_parts as ep
    col = e2f.collection("engine_set")
    M = eng.materials()
    V = Vector((0.0, 0.0, 3.0))                           # the valve hangs in the dark
    valve_lights(col, V, "air")
    valve = ep.build_valve("air_valve", col, M, tuple(V), cut=True, flow=True, turn=90.0)
    parts, off, VM = valve["parts"], valve["offsets"], valve["mats"]
    ball = parts["ball"]
    s108, s109 = S(108), S(109)
    b_cue, b_start = s109.beats
    assert s108.text == "THE GATE FOR LIQUID OXYGEN" and s109.text == "ABOUT 300 DEGREES BELOW ZERO (\u00b0F)"
    assert b_cue.text == "EXACTLY ON CUE" and b_start.text == "IT MOVES AT STARTUP"
    A, END = s108.a, s109.b

    # the liquid oxygen in the bore: its own wipe; it waits at the shut gate and runs through when the gate opens
    flow = seq.add_reveal(seq.own_material(valve["flow"], "air"), "UV", soft=0.03)
    seq.run_phase(flow, A, END, 0.36)
    GATE, THROUGH = 0.455, 1.25                           # meters along the bore: the gate's upstream face, past the far end
    c0, c1 = s108.a + 4, s108.a + 30                      # the parts close up
    o0, o1 = W("liquid", s108.a) - 2, W("oxygen", s108.a) + 4      # the gate turns open
    g0 = b_start.f                                        # shot 109: it snaps open
    seq.val_keys(flow, "reveal", [(A, -0.10), (c1 - 8, -0.10), (c1 + 4, GATE), (o0 + 3, GATE), (o1 + 12, THROUGH), (s108.last, THROUGH),
                                  (s109.a, GATE), (g0 + 1, GATE), (g0 + 9, THROUGH)], linear=True)
    seq.keys(ball, "rotation_euler", [(A, rad(90.0)), (o0, rad(90.0)), (o1, 0.0), (s108.last, 0.0), (s109.a, rad(90.0)), (g0, rad(90.0)), (g0 + 4, 0.0)], index=2)
    seq.set_linear(ball, {s108.last}, "rotation_euler")

    # ---- shot 108: the parts close back together, cut open on the camera's side; the gate turns, the oxygen runs
    s = s108
    off = dict(off, body=(0.82, 0.0, 0.0))                # (this body carries its pipe stubs: a little farther out)
    for name, o in off.items():
        seq.keys(parts[name], "location", [(c0, tuple(o)), (c1, (0.0, 0.0, 0.0))])
    cam = seq.Cam(scene, "cam_108", lens=50, fstop=4.0).cut(s.a)
    T = V + Vector((0.0, 0.0, 0.06))
    near = pose(T, 103, 2.78, 0.66, lens=50, fstop=4.0)
    cam.path([(s.a, pose(V + Vector((0.20, 0.0, -0.10)), 99, 3.95, 0.80, lens=50, fstop=4.0)), (o0, near), (s.last, seq.nudge(near, push=0.05, orbit=-4.0))])
    lines = ["THE GATE FOR", "LIQUID OXYGEN"]
    assert " ".join(lines) == s.text
    seq.labels(cam, s.last, lines, [W("gate", s.a) - 4, W("liquid", s.a) - 4], hide=s.b, cut=True, x=-0.56, y=0.36, size=0.058, small=1.0, gap=1.2, depth=2.2,
               col=col, name="gate", follow=True, edge=0.05, mat=seq.label_mat(0.9), thick=0.04)

    # ---- shot 109: frost races over the shut valve; a timing dial; the gate snaps open and seven bells light behind
    s = s109
    f_fr0, f_fr1 = s.a + 3, W("zero", s.a) + 8
    for key, top in (("v_body", 0.90), ("v_pipe", 0.92), ("v_bolt", 0.90), ("v_stem", 0.75), ("v_act", 0.70), ("v_ball", 0.25)):
        seq.val_keys(VM[key], "frost", [(s.a - 1, 0.0), (f_fr0, 0.0), (f_fr1, top)])
    FL = 50.0
    fh = seq.SENSOR_H / FL                                # the frame's height at depth 1: the words and the dial ride in focus
    cam = seq.Cam(scene, "cam_109", lens=FL, fstop=5.6).cut(s.a)
    right0 = Vector((0.995, -0.10, 0.0))                  # the picture's right, near enough, for a camera in front
    T = V + Vector((0.0, 0.0, -0.03)) - right0 * 0.15
    p0 = pose(T, 84, 3.25, 0.40, lens=FL, fstop=5.6)
    p1 = pose(T, 93, 3.02, 0.46, lens=FL, fstop=5.6)
    p2 = pose(T, 97, 3.50, 0.40, lens=FL, fstop=5.6)
    cam.path([(s.a, p0), (g0 - 30, p1), (g0 + 26, p2), (s.last, seq.nudge(p2, push=0.03, orbit=2.0))])
    rider = focus_rider(cam, s.a, s.b, "rider_109")
    riding = dict(depth=1.0, col=col, follow=True, edge=0.05, mat=seq.label_mat(0.9), thick=0.04)
    # the thermometer tag hangs from the downstream pipe, beside the valve
    tag = thermo_tag(col, (V.x + 0.50, V.y - 0.118, V.z - 0.012), string_to=(-0.10, -0.05, 0.075))
    seq.only([tag], s.a, s.b)
    seq.keys(tag, "rotation_euler", [(s.a - 10, rad(9.0)), (s.a + 14, rad(-5.0)), (s.a + 36, rad(3.0)), (s.a + 60, rad(-1.2)), (s.a + 90, rad(0.0))], index=0)
    lines = ["ABOUT 300 DEGREES", "BELOW ZERO (\u00b0F)"]
    assert " ".join(lines) == s.text
    f_gone = W("exactly", s.a) - 10
    ride(seq.labels(cam, s.a, lines, [W("about", s.a) - 3, W("below", s.a) - 3], hide=f_gone, x=-0.845, y=0.37, size=0.052, small=1.0, gap=1.25, align="LEFT",
                    name="cold", **riding), rider)
    # the dial: its hand sweeps round and passes the amber mark exactly on the beat; the mark flashes
    dial, hand, cue = cue_dial(col, M, 0.088 * fh)
    seq.attach(dial, cam, s.a, -0.74, 0.335, 1.0)
    dial.parent = rider
    f_dial = f_gone + 2
    seq.appear(dial, f_dial)
    per = 5.0                                             # degrees a frame, clockwise
    seq.keys(hand, "rotation_euler", [(f_dial - 2, rad(90.0 + per * (b_cue.f - f_dial + 2))), (s.b, rad(90.0 - per * (s.b - b_cue.f)))], linear=True, index=2)
    seq.socket_keys(cue, [(b_cue.f - 2, 1.6), (b_cue.f + 1, 16.0), (b_cue.f + 16, 5.0)])
    ride(seq.labels(cam, s.a, [b_cue.text], b_cue.f, hide=s.b, cut=True, x=-0.62, y=0.315, size=0.046, align="LEFT", name="cue_words", **riding), rider)
    lines = ["IT MOVES", "AT STARTUP"]
    assert " ".join(lines) == b_start.text
    ride(seq.labels(cam, s.a, lines, [g0 + 1, W("startup", g0 - 4) + 2], hide=s.b, cut=True, x=0.845, y=0.37, size=0.052, small=1.0, gap=1.25, align="RIGHT",
                    name="startup", **riding), rider)
    # the seven bells, far behind the valve on the camera's line of sight, dark until the gate moves
    m, _ = cam.view(g0 + 26)
    eye = m.translation
    away = (T - eye).normalized()
    C = T + away * 17.0
    cl = eng.build_cluster(col, M, loc=tuple(C), lit=True, name="behind")
    cl["root"].rotation_euler = (eye - C).to_track_quat("-Z", "Y").to_euler()
    seq.only([cl["root"]], s.a, s.b)
    fire = [M[k] for k in ("cl_glow", "cl_flame", "cl_core")]
    for mt in fire:
        mt.cycles.emission_sampling = "FRONT_BACK"
    power_keys(fire, [(g0 + 1, 0.0), (g0 + 8, 1.5), (g0 + 24, 1.0)])
    for li in cl["lights"]:
        seq.keys(li.data, "energy", [(g0 + 1, 0.0), (g0 + 8, li.data.energy * 1.5), (g0 + 24, li.data.energy)])
    kick = e2f.area_light("bells_kick", tuple(T + away * 4.0 + Vector((0, 0, 0.6))), tuple(T), (3.0, 3.0), 0.0, (0.50, 0.66, 1.0), col)
    seq.keys(kick.data, "energy", [(g0 + 1, 0.0), (g0 + 8, 900.0), (g0 + 24, 600.0)])
    scene.cycles.use_light_tree = False                   # (lamps that fade in step with the light tree on)


# ============================================================================= eng_bench: shots 110, 111

ROOM_DIM = 0.30        # the room lamps in the bench shots, as chapter 9's valve shots: the bench lamp is the one light


def test_rig(col, M, at, k=0.8, axis=0.21, name="rig"):
    """A bench test rig for the valve (built here; the set has none): a base plate and a raised bed, a blind flange
    bolted on each pipe end, hold-down straps, a pressure line from a small pump box with a round gauge (no
    lettering), a bleed cock on the far end. `at` = the point of the bench top under the valve's middle; the
    valve's axis is `axis` above it; k = the valve's scale. Returns (root, the gauge's needle)."""
    import engine_parts as ep
    root = e2f.empty(name, at, col)
    P = ep.Parts()
    X = (1, 0, 0)
    P.box("steel", (1.42, 0.46, 0.018), (0, 0, 0.009))
    bed = axis - 0.19 * k - 0.018
    P.box("stand", (1.02, 0.20, bed), (0, 0, 0.018 + bed / 2))
    xe = 0.56 * k
    for sx in (-1, 1):
        P.cyl("steel", (sx * xe, 0, axis), (sx * (xe + 0.026), 0, axis), 0.165 * k, 48)
        P.bolts("bolt", (sx * (xe + 0.013), 0, axis), X, 0.137 * k, 8, size=0.011, h=0.022)
        xs = sx * 0.43 * k                                # a strap over each pipe stub, bolted to the bed
        P.torus("yellow", (xs, 0, axis), X, 0.092 * k + 0.008, 0.008, 40, 8)
        for sy in (-1, 1):
            P.box("yellow", (0.03, 0.03, axis - 0.018 - bed + 0.0), (xs, sy * (0.092 * k + 0.008), 0.018 + bed + (axis - 0.018 - bed) / 2))
    # the pump box with its gauge, at the left front; the pressure line to the left blind flange
    bx, by = -0.58, -0.13
    P.box("boxgray", (0.17, 0.15, 0.13), (bx, by, 0.018 + 0.065))
    P.sweep("tube", ep.fillet([(bx, by, 0.148), (bx, by, 0.30), (-xe - 0.12, 0, 0.30), (-xe - 0.12, 0, axis), (-xe - 0.026, 0, axis)], 0.04, 5), 0.008, 10)
    gz = 0.018 + 0.13 + 0.075
    P.cyl("bright", (bx + 0.03, by + 0.02, 0.148), (bx + 0.03, by + 0.02, gz - 0.05), 0.010, 12)
    P.cyl("bright", (bx + 0.03, by + 0.045, gz), (bx + 0.03, by - 0.005, gz), 0.062, 40)
    P.cyl("lab_white", (bx + 0.03, by - 0.0055, gz), (bx + 0.03, by - 0.0065, gz), 0.054, 40)
    for kk in range(9):                                    # the gauge's ticks
        a = rad(210.0 - kk * 30.0)
        P.box("rubber", (0.012, 0.001, 0.003), (bx + 0.03 + 0.044 * math.cos(a), by - 0.0072, gz + 0.044 * math.sin(a)), rot=(0, -a, 0))
    # a bleed cock on the right blind flange
    P.cyl("bright", (xe + 0.026, 0, axis), (xe + 0.10, 0, axis), 0.014, 12)
    P.box("bright", (0.035, 0.035, 0.035), (xe + 0.10, 0, axis))
    P.box("yellow", (0.012, 0.012, 0.085), (xe + 0.10, 0, axis + 0.055))
    for o in P.finish(name, col, M, parent=root).values():
        o.parent = root
    needle = e2f.empty(name + "_needle", (bx + 0.03, by - 0.0085, gz), col)
    needle.parent = root
    nb = e2f.box(name + "_needle_bar", (0.046, 0.001, 0.005), (0.018, 0, 0), col, M["rubber"], bevel=0)
    nb.parent = needle
    return root, needle


def scene_eng_bench(scene):
    import engine as eng
    import engine_parts as ep
    col = e2f.collection("engine_set")
    M = eng.materials()
    eng.build_room(col, M, old_engines=False, chain_glow=None)          # as chapter 9's valve shots (engine.build_set("VALVE"))
    eng.light_room(col, "VALVE")
    ep.build_bench(col, M, eng.BENCH)
    eng.build_stand(col, M)
    eng.build_engine(col, M)
    bt = Vector((eng.BENCH[0], eng.BENCH[1], eng.BENCH_TOP))
    e2f.area_light("bench_key", (bt.x + 1.9, bt.y - 2.6, 2.7), (bt.x, bt.y, bt.z + 0.4), (1.6, 1.6), 130, (1.0, 0.95, 0.88), col)
    for name in ("key", "rim", "front_fill", "wall_wash", "wall_wash_left", "old_row"):
        bpy.data.objects[name].data.energy *= ROOM_DIM
    s110, s111 = S(110), S(111)
    K = 0.8

    def buff_tag(name, at):
        """The plain paper tag tied to the modified valve (no words: the shot's words stand above)."""
        return ep.paper_tag(name, [], col, (at.x + 0.10, at.y - 0.118, at.z + 0.235), yaw=-90.0, tilt=(0, 7), w=0.19, h=0.12, string_to=(-0.058, -0.06, 0.075))

    # ---- shot 110: two valves side by side; the right one is tagged
    s = s110
    head, q = s.text.split(": ")
    assert head == "THE FIX" and q == '"small modifications to the valve"'
    va, vb = bt + Vector((-0.50, 0.05, 0.19 * K)), bt + Vector((0.50, 0.05, 0.19 * K))
    old = ep.build_valve("valve_old", col, M, tuple(va), scale=K)
    new = ep.build_valve("valve_new", col, M, tuple(vb), scale=K)
    tag = buff_tag("tag_new", vb)
    seq.only([old["root"], new["root"], tag], 0, s.b)
    T = bt + Vector((0.0, 0.0, 0.24))                     # from above: the words stand over the dark floor behind the bench
    cam = seq.shot_cam(scene, s, pose(T, 99, 3.55, 1.62, lens=50, fstop=4.0), pose(T + Vector((0.08, 0, 0)), 93, 3.20, 1.48))
    seq.labels(cam, s.last, [head + ":", q], [W("fix", s.a) - 3, W("small", s.a) - 4], hide=s.b, cut=True, x=-0.80, y=0.405, size=0.062, small=0.80, gap=1.35, near=0.0,
               align="LEFT", col=col, name="fix", edge=0.05, mat=seq.label_mat(0.9))

    # ---- shot 111: the tagged valve on a test rig; a green tag drops onto it and a tick draws itself
    s = s111
    date, passed = s.text.split(" · ")
    assert date == "NOVEMBER 10" and passed == "QUALIFICATION TESTS PASSED"
    AX = 0.21
    R = bt + Vector((0.05, 0.02, 0.0))
    rig, needle = test_rig(col, M, tuple(R), k=K, axis=AX)
    vr = R + Vector((0, 0, AX))
    on_rig = ep.build_valve("valve_rig", col, M, tuple(vr), scale=K, stubs=True)
    tag2 = buff_tag("tag_rig", vr)
    green = ep.paper_tag("tag_pass", [], col, (vr.x - 0.13, vr.y - 0.122, vr.z + 0.225), yaw=-90.0, tilt=(0, 6), w=0.20, h=0.125, paper=(0.05, 0.36, 0.10),
                         string_to=(-0.06, 0.07, 0.085))
    tick = stroke("tag_pass_tick", [(0.0016, -0.050, -0.070), (0.0016, -0.018, -0.098), (0.0016, 0.052, -0.040)], 0.0065, e2f.mat_plain("tick_ink", (0.90, 0.92, 0.86), rough=0.5, emission=0.25),
                  green, col)
    seq.only([rig, on_rig["root"], tag2, green], s.a, s.b)
    f_tag = W("modified", s.a) - 8
    rest = Vector(green.location)
    seq.keys(green, "location", [(s.a, tuple(rest + Vector((0, 0, 1.6)))), (f_tag, tuple(rest + Vector((0, 0, 1.6)))), (f_tag + 16, tuple(rest))])
    seq.keys(green, "rotation_euler", [(f_tag + 10, rad(0.0)), (f_tag + 18, rad(14.0)), (f_tag + 30, rad(-7.0)), (f_tag + 42, rad(3.0)), (f_tag + 54, rad(0.0))], index=0)
    f_pass = W("passed", s.a)
    draw_on(tick, f_pass - 3, f_pass + 9)
    seq.keys(needle, "rotation_euler", [(s.a, rad(-210.0)), (s.a + 10, rad(-210.0)), (f_pass - 14, rad(-48.0)), (f_pass + 30, rad(-52.0))], index=1)
    T = R + Vector((0.0, 0.0, 0.27))
    cam = seq.shot_cam(scene, s, pose(T, 107, 3.55, 1.72, lens=50, fstop=4.0), pose(T, 99, 3.20, 1.52))
    seq.labels(cam, s.last, [date, passed], [W("November", s.a) - 3, f_pass - 4], hide=s.b, cut=True, x=-0.80, y=0.405, size=0.066, small=0.80, gap=1.35, near=0.0,
               align="LEFT", col=col, name="passed", edge=0.05, mat=seq.label_mat(0.9))


# ============================================================================= table_replace: shot 102


def scene_table_replace(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp_base=(-0.95, 0.42), lamp_head=(-0.30, 0.06, 0.55), lamp_aim=(0.12, 0.0, 0.0), lamp_power=13.0, fill=0.9, rim=0.8, rim_aim=(0.14, 0, 0.02),
                    soft=0.5, back=("jars", "cup", "rolls", "offcuts"))                                        # as table.state_replace()
    col = t["col"]
    coast = tm.coast_model(col, (0.0, 0.0, 0.0), pad=None, pin=False, lamp=False, burn=True)
    px, py, pz = coast["pad_xyz"]
    s = S(102)
    b = s.beats[0]
    assert s.text == "GOOD CRISIS MANAGEMENT" and b.text == "DON'T REBUILD THE OLD THING"
    seat = Vector((px, py, pz - 0.004))                    # a piece sitting in the socket
    # the burnt piece lifts out of its socket and is set aside on the land beside it (where the set's still has it)
    old = tm.pad_piece(col, tuple(seat), "burnt", 0.0, name="old_pad")["root"]
    aside = Vector((px - 0.135, py - 0.004, pz + 0.006))
    f0 = W("good", s.a) - 6
    f_dn = b.f + 8
    seq.keys(old, "location", [(f0, tuple(seat)), (f0 + 22, tuple(seat + Vector((0.0, -0.004, 0.062)))), (f_dn - 12, tuple(aside + Vector((0.0, 0.0, 0.050)))), (f_dn + 8, tuple(aside))])
    seq.keys(old, "rotation_euler", [(f0, (0.0, 0.0, 0.0)), (f0 + 22, (rad(-5), rad(6), rad(-3))), (f_dn - 12, (rad(4), rad(-3), rad(-16))), (f_dn + 8, (rad(3), rad(4), rad(-18)))])
    # the new, simpler piece comes in from above the far side and is set down in its place
    new = tm.pad_piece(col, tuple(seat), "new", 0.0, name="new_pad")["root"]
    f1 = W("already", s.a) - 8
    f_in = W("new", s.a) + 4
    hover = Vector((px + 0.012, py - 0.008, pz + 0.055))
    seq.keys(new, "location", [(s.a, (px + 0.46, py + 0.10, pz + 0.34)), (f1, (px + 0.46, py + 0.10, pz + 0.34)), (f_in - 14, tuple(hover)), (f_in + 4, tuple(seat))])
    seq.keys(new, "rotation_euler", [(f1, (rad(12), rad(-20), rad(28))), (f_in - 14, (rad(7), rad(-9), rad(6))), (f_in + 4, (0.0, 0.0, 0.0))])
    PX, PY = tm.coast_pad_xy()
    cam = seq.shot_cam(scene, s, pose((PX - 0.05, PY - 0.035, 0.020), 87, 0.66, 0.40, lens=50, fstop=4.0), pose((PX - 0.045, PY - 0.035, 0.020), 82, 0.57, 0.35))
    rider = focus_rider(cam, s.a, s.b, "rider_102")
    LW = dict(depth=1.0, follow=True, thick=0.04, **table_words(col))
    # (ink over the pale table top behind the model; a little higher than before, clear of the small box in the back row)
    no_mirror(ride(ink_labels(cam, s.a, [s.text], f0 - 2, hide=b.f - 4, x=0.0, y=0.420, size=0.068, name="crisis", **LW), rider))
    no_mirror(ride(ink_labels(cam, s.a, [b.text], b.f, hide=s.b, cut=True, x=0.0, y=0.420, size=0.064, name="dont", **LW), rider))


# ============================================================================= table_rocket: shot 104


def scene_table_rocket(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp_head=(-0.50, -0.14, 0.50), lamp_aim=(-0.02, -0.14, 0.04), lamp_power=42.0, key=52.0, key_from=(-1.9, -2.1, 1.9), key_aim=(0, 0.05, 0.55),
                    rim=3.2, rim_from=(1.7, 1.5, 1.6), rim_aim=(0, 0.05, 0.6), mat_at=(-0.62, -0.26))          # as table.state_hero()
    col = t["col"]
    AX, AY = 0.0, 0.10                                     # the turntable's axis
    big = tm.big_rocket(col, (AX, AY, 0.0), 0.9, None)     # the plinth without its plate: no other words in this shot
    base_z = big["top"]
    s = S(104)
    b = s.beats[0]
    date, q = s.text.split(" · ")
    assert date == "JUNE 30" and q == '"THE AFT SECTION OF THE FIRST STAGE"' and b.text == "WHERE THE ENGINES ARE"

    # ---- the room stays bright (it used to go dark around a band of light). What points now is a marker: an orange
    #      hoop around the model that slides down it with the camera, from the nose to the aft end, and stays there;
    #      a soft warm band of light goes down with it, weak enough that the white model never clips
    f_top, f_bot = s.a + 10, W("stage", s.a) - 2
    R = tm.ROCKET_R * big["rocket"]["scale"]
    hoop = marker_hoop("aft_hoop", 2.1 * R, 0.0035, col)
    z_top, z_aft = base_z + 0.84, base_z + HOOP_AFT
    seq.keys(hoop, "location", [(s.a, (AX, AY, z_top)), (f_top + 14, (AX, AY, z_top)), (f_bot, (AX, AY, z_aft))])
    band, aim = aimed_spot("band", (AX - 0.25, AY - 1.75, base_z + 0.50), 0.0, 5.2, col, color=(1.0, 0.86, 0.66), blend=0.35, radius=0.01)
    seq.keys(band.data, "energy", [(s.a + 2, 0.0), (f_top + 12, BAND_W)])
    seq.keys(aim, "location", [(s.a, (AX, AY, z_top)), (f_top + 14, (AX, AY, z_top)), (f_bot, (AX, AY, base_z + 0.045))])

    # ---- the seven bells glow (their own copy of the model's bell paint, with a glow added) and light the ring
    bells = [o for o in big["rocket"]["stage1"].children if o.name.startswith("bell_")]
    assert len(bells) == 7, [o.name for o in big["rocket"]["stage1"].children]
    gm = seq.own_material(bells[0], "glow")
    for o in bells[1:]:
        o.data.materials[0] = gm
    bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.40, 0.05, 1.0)
    seq.socket_keys(bsdf.inputs["Emission Strength"], [(b.f - 3, 0.0), (b.f + 9, BELL_GLOW), (b.f + 30, BELL_GLOW * 0.7)])
    import pad as P
    lamp = P.point("bell_lamp", (AX, AY, base_z - 0.012), 0.0, (1.0, 0.50, 0.12), 0.02, col, shadow=False)
    seq.keys(lamp.data, "energy", [(b.f - 3, 0.0), (b.f + 9, BELL_LAMP), (b.f + 30, BELL_LAMP * 0.7)])

    # ---- the camera comes down the model with the band and ends on the aft end
    cam = seq.Cam(scene, "cam_104", lens=50, fstop=2.8, clip=(0.02, 60.0)).cut(s.a)
    high = pose((AX + 0.20, AY, base_z + 0.66), 95, 1.80, 0.10, lens=50, fstop=2.8)
    low = pose((AX + 0.125, AY, base_z + 0.070), 97, 0.92, 0.09, lens=50, fstop=2.8)
    cam.path([(s.a, high), (f_top + 10, seq.nudge(high, push=0.03)), (f_bot + 6, low), (s.last, seq.nudge(low, push=0.05, orbit=-2.0))])
    rider = focus_rider(cam, s.a, s.b, "rider_104")
    LW = dict(depth=1.0, follow=True, thick=0.04, align="LEFT", **table_words(col))     # ink, over the light wall and shelves
    ride(ink_labels(cam, s.a, [date], W("June", s.a) - 3, hide=s.b, cut=True, x=LX104, y=0.365, size=0.074, name="june30", **LW), rider)
    lines = ['"THE AFT SECTION OF', 'THE FIRST STAGE"']
    assert " ".join(lines) == q
    ride(ink_labels(cam, s.a, lines, [W("pointed", s.a) - 2, W("first", s.a) - 6], hide=s.b, cut=True, x=LX104, y=0.265, size=0.062, small=1.0, gap=1.3, name="aft", **LW), rider)
    ride(ink_labels(cam, s.a, [b.text], b.f, hide=s.b, cut=True, x=LX104, y=0.060, size=0.064, name="engines_are", **LW), rider)


BAND_W = 110.0         # shot 104: watts of the narrow warm lamp that goes down the model with the hoop (the room is bright: an accent)
HOOP_AFT = 0.042       # where the hoop stops, above the turntable's top: around the gray aft section
BELL_GLOW = 4.0        # the bells' own glow at the last beat, and
BELL_LAMP = 1.8        # the watts of the small lamp that lights the ring under them (more clips to white in the bright room)
LX104 = 0.02           # the left edge of shot 104's words, right of the hoop


def marker_hoop(name, radius, wire, col):
    """A thin orange hoop lying flat (its axis is +Z), glowing a little so it keeps its color in any light: a marker
    that can be slid along a model."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    n = 72
    sp.points.add(n - 1)
    for i, pt in enumerate(sp.points):
        a = 2.0 * math.pi * i / n
        pt.co = (radius * math.cos(a), radius * math.sin(a), 0.0, 1.0)
    sp.use_cyclic_u = True
    cu.bevel_depth, cu.bevel_resolution = wire, 4
    cu.materials.append(bpy.data.materials.get("marker_orange") or e2f.mat_plain("marker_orange", (0.90, 0.22, 0.02), rough=0.35, emission=0.8))
    o = e2f.link(bpy.data.objects.new(name, cu), col)
    o.visible_shadow = False
    return o


# ============================================================================= table_crates: shots 117, 118


def scene_table_crates(scene):
    import table_models as tm
    from table import build_table
    t = build_table(lamp_head=(-0.95, -0.25, 0.50), lamp_aim=(-0.52, -0.08, 0.05), lamp_power=18.0, key=9.0, key_from=(-1.4, -1.6, 1.3), key_aim=(-0.3, 0, 0.1),
                    lamp_base=(-1.08, 0.30), rim_aim=(-0.3, 0, 0.1), back=("jars", "cup", "books", "rolls"))                  # as table.state_crates()
    col = t["col"]
    s117, s118 = S(117), S(118)
    tm.crate_line(col, (0.10, -0.02, 0.0), 6, (0, 1), 0.245, tag_text=None)       # the line of chapter 2, without its label
    tm.big_rocket(col, (0.55, 0.34, 0.0), 0.9, None, plinth=False)

    # ---- shot 117: the crates again; a long tray of 120 small rocket tokens slides in beside them
    s = s117
    b = s.beats[0]
    month, order = b.text.split(" · ")
    assert s.text == "AND THE CUSTOMERS?" and month == "DECEMBER" and order == "AMAZON: 120 MORE LAUNCHES"
    tray = tm.token_tray(col, (0.14, -0.235, 0.0), 30, 4, yaw=-2.0)
    assert len(tray["tokens"]) == 120
    f = b.f - 8
    glide(tray["root"], f, f + 30, (1.75, -0.05, 0.0))
    cam = seq.Cam(scene, "cam_117", lens=50, fstop=2.8).cut(s.a)
    p0 = pose((0.02, -0.06, 0.0), 116, 2.02, 0.45, lens=50, fstop=2.8)
    p1 = pose((0.06, -0.20, -0.02), 108, 1.80, 0.56, lens=50, fstop=2.8)
    cam.path([(s.a, p0), (b.f - 10, seq.nudge(p0, push=0.03, orbit=-1.5)), (b.f + 34, p1), (s.last, seq.nudge(p1, push=0.03, orbit=-1.5))])
    rider = focus_rider(cam, s.a, s.b, "rider_117")
    LW = dict(depth=1.0, follow=True, thick=0.04, **table_words(col))
    # (ink; left of the middle, clear of the black aft end of the model that stands behind the crates. The question
    #  is gone before DECEMBER comes: the two used to share a few frames)
    f_dec = W("December", s.a) - 2
    ride(ink_labels(cam, s.a, [s.text], W("customers", s.a) - 6, hide=min(b.f - 12, f_dec), x=-0.14, y=0.385, size=0.068, name="customers", **LW), rider)
    ride(ink_labels(cam, s.a, [month, order], [f_dec, b.f], hide=s.b, cut=True, x=-0.14, y=0.395, size=0.064, small=0.95, gap=1.3, name="amazon", **LW), rider)

    # ---- shot 118: a heavy stack of bank-wrapped paper bricks comes down onto the table in front of the crates
    s = s118
    a_, b_ = s.text.split(" · ")
    assert a_ == "MORE THAN $10 BILLION" and b_ == "OUTSIDE INVESTORS"
    MX, MY = -0.44, -0.50
    money = tm.money_stack(col, (MX, MY, 0.0), yaw=14.0)["root"]
    f_dn = W("raised", s.a) - 12
    up = Vector((0.0, 0.0, 0.78))
    home = Vector(money.location)
    seq.keys(money, "location", [(s.a, tuple(home + up)), (f_dn, tuple(home + up)), (f_dn + 15, tuple(home + Vector((0, 0, 0.012)))), (f_dn + 19, tuple(home))])
    seq.set_linear(money, {f_dn + 15}, "location")
    seq.only([money], s.a, s.b)
    cam = seq.shot_cam(scene, s, pose((MX + 0.10, MY + 0.06, 0.0), 104, 1.42, 0.46, lens=50, fstop=2.8), pose((MX + 0.06, MY + 0.03, 0.0), 98, 1.18, 0.40))
    rider = focus_rider(cam, s.a, s.b, "rider_118")
    ride(ink_labels(cam, s.a, [a_, b_], [W("more", s.a) - 4, W("outside", s.a) - 4], hide=s.b, cut=True, x=0.0, y=0.405, size=0.070, small=0.88, gap=1.25, name="billion", **LW), rider)


# ============================================================================= the pad: what the scenes share

HAX = 6.3                  # height of the rocket's axis while it lies on the low transporter
PIVOT_X = 16.0             # where its tail turns, on the road at the foot of the table (pad_fx.rebuild's place)
LIFT_Z = 66.0              # the lift band, meters up the rocket (pad_fx.rebuild's)
CRANE_A = (64.0, 48.0)     # the set's crane (pad_fx.rebuild)
CRANE_C = (34.0, -72.0)    # a second crane on the sea side: it holds the nose cone ready


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def ramp(f, a, b):
    """0 before frame a, 1 after frame b, eased between."""
    return ease((f - a) / float(b - a))


def no_shadow(objs):
    for o in objs:
        for c in [o] + list(o.children_recursive):
            c.visible_shadow = False
    return objs


def after_pad(scene, smoke=True, hangar_roof=True):
    """The AFTER state as pad_states.build() makes it, without its outlines (the chapter brings its own, and only
    where the storyboard has them). As ch07; smoke=False for the days after, when nothing burns any more."""
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24
    pad = P.build_pad("AFTER", te="upright", rocket=False, lightning=False, erector=False, hangar_roof=hangar_roof)
    FX.dressing(pad, night=False)
    P.light_state(scene, "AFTER", pad)
    FX.haze(pad["col"], 0.00011, (0.80, 0.84, 0.95))
    if smoke:
        FX.after_smoke(pad)
    FX.bloom(scene)
    return pad


def rebuild_pad(scene, wet=None, hangar=False, sky=True, lift="none"):
    """The REBUILD state as pad_states.build() makes it. hangar=True: the hall with its roof cut away as well (the
    HANGAR state's hall), for the one move that starts inside it. sky=False: the caller brings another sky.
    lift: what stays of the rocket that pad_fx.rebuild() leaves half raised on the crane:
      "none"  the rocket and its slings are taken away (the crane, the low transporter and the cradles stay): the
              storyboard's shots of the pad as it stood have no rocket in them;
      "clear" the crane and the transporter go too: the scene brings moving ones (shots 100, 101)."""
    import pad as P
    import pad_fx as FX
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 24
    pad = P.build_pad("DAY", te="upright", rocket=False, lightning=False, erector=False, hangar_roof=not hangar, wet=wet)
    FX.dressing(pad, night=False)
    if sky:
        P.sky(scene, 7.0, 285, 0.36, clouds=1.0, cover=0.5, cloud_lit=(1.6, 1.0, 0.6), cloud_dark=(0.28, 0.28, 0.36))
    FX.haze(pad["col"], 0.00007, (0.75, 0.84, 1.0))
    rk = FX.rebuild(pad)
    if hangar:
        FX.hangar_inside(pad, lid_frames=None)
    FX.bloom(scene)

    def gone(o):
        for c in list(o.children_recursive) + [o]:
            bpy.data.objects.remove(c, do_unlink=True)

    gone(rk)                                               # (the lift band is its child)
    # The section on the second crane's hook: pad_fx.rebuild() turns it 14 degrees, but its mesh is in world
    # coordinates, so the turn swings it 18 m away from its hook and slings (the set's own view looks along that
    # swing and hides it). Here it is put back under the hook, turned about its own axis.
    sec = bpy.data.objects["new_section_lifted"]
    LX, LY, _ = P.LIGHTNING
    a = sec.rotation_euler.z
    sec.location.x = LX - (LX * math.cos(a) - LY * math.sin(a))
    sec.location.y = LY - (LX * math.sin(a) + LY * math.cos(a))
    if lift == "clear":
        for n in ("lift_gear", "transporter", "crane_a_body", "crane_a_boom", "crane_a_mast", "crane_a_lines"):
            gone(bpy.data.objects[n])
    else:
        gone(seq.split_mesh(bpy.data.objects["lift_gear"], lambda c: c.z > 12.0, "lift_slings"))
    return pad


def open_gate():
    """The gate across the road (two leaves in the mesh `dressing`, pad_fx.dressing) swung open toward the pad."""
    d = bpy.data.objects["dressing"]
    for sy in (-1, 1):
        leaf = seq.split_mesh(d, lambda c, sy=sy: abs(c.x - 130.0) < 0.6 and 0.05 < sy * c.y < 15.7 and c.z < 3.3, f"gate_leaf_{sy}")
        post = e2f.empty(f"gate_post_{sy}", (130.0, sy * 16.0, 0.0), leaf.users_collection[0])
        seq.reparent(leaf, post)
        post.rotation_euler = (0, 0, rad(-82.0 * sy))


def ghost_handles(mat, soft=5.0):
    """Give a pad_fx outline material (mat_ghost, mat_ghost_wire) two Value nodes to key: "fade" (1 = as built,
    0 = gone) and "rise" (the outline shows only below this world height). As ch07."""
    import engine_parts as ep
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    mix = out.inputs["Surface"].links[0].from_node
    fac = mix.inputs[0]
    base = fac.links[0].from_socket if fac.links else fac.default_value
    geo = nd.new("ShaderNodeNewGeometry")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(geo.outputs["Position"], sep.inputs[0])
    below = nd.math("DIVIDE", nd.math("SUBTRACT", ep._value(nd, "rise", 1.0e6), sep.outputs["Z"]), soft, clamp=True)
    a = nd.math("MULTIPLY", nd.math("MULTIPLY", base, ep._value(nd, "fade", 1.0)), below)
    nd.l.new(a, fac)
    return mat


def vkeys(mats, name, pts, linear=False):
    """Key the same Value node on several materials. As ch07."""
    for m in mats:
        seq.val_keys(m, name, pts, linear=linear)


def ghost_mats():
    """The outlines' materials as pad_fx.ghosts() makes them, with fade handles: (wire, body, cylinders)."""
    import pad_fx as FX
    gw = ghost_handles(FX.mat_ghost_wire("ghost_wire", GHOST, 4.2))
    g = ghost_handles(FX.mat_ghost("ghost", GHOST, 8.0))
    g_ram = ghost_handles(FX.mat_ghost("ghost_ram", GHOST, 13.0, rings=0, fill=0.06))
    return gw, g, g_ram


def telescope(name, col, mat, stages=4, r0=0.80, r1=0.42):
    """A telescoping cylinder one unit long along +Y; a Stretch To constraint pulls it out to its target. As ch07."""
    import pad as P
    g = P.Geo()
    for i in range(stages):
        r = r0 + (r1 - r0) * i / (stages - 1)
        y0, y1 = i / stages, (i + 1) / stages
        g.tube((0, y0, 0), (0, y1, 0), r, 0, 16, caps=False)
        g.tube((0, y1 - 0.014, 0), (0, y1, 0), r + 0.11, 0, 16, caps=False)
    return g.finish(name, col, [mat], smooth=True, recalc=False, shadow=False)


def outline_erector(col, M, wire, ram, name="lost"):
    """The lost transporter-erector as an outline, in the style of pad_fx.ghosts() and to the set's own measures
    (pad.build_pad): the wheeled carriage, the strongback arm on its hinge with the cradles, and the two cylinders,
    which reach from their feet on the carriage to the arm. As ch07's (without the outline rocket: these shots
    show the machine alone). Returns dict(carriage, arm): move `carriage`, turn `arm` about Y (0 = upright)."""
    import pad as P
    HINGE, DECK_Z, R = P.HINGE, P.DECK_Z, P.R
    car = e2f.empty(name + "_carriage", (0, 0, 0), col)
    arm = e2f.empty(name + "_arm", tuple(HINGE), col)
    arm.parent = car
    top = DECK_Z + 0.4
    g = P.Geo()
    for sy in (-1, 1):
        g.beam((10, sy * 5.0, top), (94, sy * 5.0, top), 0.5)
        g.beam((10, sy * 5.0, 2.3), (94, sy * 5.0, 2.3), 0.5)
        for x in range(12, 93, 10):
            g.beam((x, sy * 5.0, 2.3), (x, sy * 5.0, top), 0.4)
            if x < 92:
                g.beam((x, sy * 5.0, 2.6), (x + 10, sy * 5.0, top - 0.2), 0.26)
        for x in range(14, 93, 6):                       # the bogies' twin wheels, as rings
            for dx in (-0.95, 0.95):
                ring = [Vector((x + dx + 0.82 * math.cos(rad(a)), sy * 5.6, 0.85 + 0.82 * math.sin(rad(a)))) for a in range(0, 361, 45)]
                for p, q in zip(ring, ring[1:]):
                    g.beam(p, q, 0.16)
    for x in range(12, 93, 10):
        g.beam((x, -5.0, top), (x, 5.0, top), 0.4)
    g.tube((HINGE.x, -4.8, HINGE.z), (HINGE.x, 4.8, HINGE.z), 0.45, 0, 10)        # the hinge pin
    for sy in (-3.6, 3.6):                                                         # the cylinders' feet
        g.beam((HINGE.x + 25.8, sy, top + 0.5), (HINGE.x + 28.2, sy, top + 0.5), 1.6, 0, h=0.5)
    g.finish(name + "_carriage_frame", col, [wire], recalc=False, shadow=False, parent=car)
    sb = P.lattice(name + "_strongback", lambda z: [Vector((x, y, z)) for x, y in ((-5.0, -2.6), (-1.0, -2.6), (-1.0, 2.6), (-5.0, 2.6))], 1.0, 80.0, 5.0, 0.34, col, wire)
    sb.parent = arm
    sb.visible_shadow = False
    g = P.Geo()
    for z in (8.0, 30.0, 52.0, 68.0):                    # the cradle arms that held the rocket
        for s in (-1, 1):
            pts = [Vector((-9.0 + (R + 0.45) * math.cos(rad(p)), s * (R + 0.45) * math.sin(rad(p)), z)) for p in range(8, 96, 11)]
            for a, b in zip(pts, pts[1:]):
                g.beam(a, b, 0.3)
            g.beam((-5.0, s * 2.6, z), pts[2], 0.3)
    g.finish(name + "_cradles", col, [wire], recalc=False, shadow=False, parent=arm)
    for sy in (-3.6, 3.6):
        tip = e2f.empty(f"{name}_ram_tip{sy:+.0f}", (-1.0, sy, 24.0), col)       # 24 m up the arm, on its road-side face
        tip.parent = arm
        ram_o = telescope(f"{name}_ram{sy:+.0f}", col, ram)
        ram_o.parent = car
        ram_o.location = (HINGE.x + 27.0, sy, top + 0.9)
        stretch_to(ram_o, tip)
    return {"carriage": car, "arm": arm}


def unit_line(name, w, col, mat):
    """A straight line one unit long along +Y from its own origin: stretch_to() makes it reach its target."""
    import pad as P
    g = P.Geo()
    g.beam((0, 0, 0), (0, 1, 0), w, 0)
    return g.finish(name, col, [mat], shadow=False)


class Crane:
    """A crawler crane that works: the set's own crane (pad_fx.crawler_crane: the same tracks, house, mast and
    lattice boom), taken apart so that the house slews on the tracks, the boom luffs about its foot and the hoist
    line follows the hook. track() keys it so the boom's tip stays right above the hook."""

    def __init__(self, col, M, base, name, boom=140.0, mast_h=46.0):
        import pad as P
        import pad_fx as FX
        self.base = Vector((base[0], base[1], 0.0))
        self.L = boom
        self.foot = Vector((3.0, 0.0, 3.2))
        self.el0 = rad(72.0)
        tip0 = self.foot + Vector((boom * math.cos(self.el0), 0.0, boom * math.sin(self.el0)))
        FX.crawler_crane(col, M, (0, 0, 0), 0.0, tip0, tip0 - Vector((0, 0, 30.0)), name, mast_h=mast_h)
        body, boom_o, mast, lines = (bpy.data.objects[f"{name}_{k}"] for k in ("body", "boom", "mast", "lines"))
        bpy.data.objects.remove(lines, do_unlink=True)     # (its pendants and hoist lines were cast for one pose)
        self.slew = e2f.empty(name + "_slew", (0, 0, 0), col)
        upper = seq.split_mesh(body, lambda c: c.z > 2.0, name + "_upper")
        self.luff = e2f.empty(name + "_luff", tuple(self.foot), col)
        self.luff.parent = self.slew
        upper.parent = mast.parent = self.slew
        boom_o.parent = self.luff
        boom_o.location = tuple(-self.foot)
        self.tip = e2f.empty(name + "_tip", tuple(tip0 - self.foot), col)
        self.tip.parent = self.luff
        top = Vector((-8.5, 0.0, mast_h))
        g = P.Geo()
        for sl in (-0.9, 0.9):
            g.beam(top + Vector((0, sl, 0)), Vector((-9.5, sl * 2.0, 7.6)), 0.11, 0)      # backstays to the counterweight
        g.beam(Vector((-0.5, 0, 5.6)), top, 0.07, 0)
        g.finish(name + "_stays", col, [M["soot"]], shadow=False).parent = self.slew
        for i, sl in enumerate((-0.9, 0.9)):                                             # pendants: mast top to boom tip
            pend = unit_line(f"{name}_pendant{i}", 0.11, col, M["soot"])
            pend.parent = self.slew
            pend.location = tuple(top + Vector((0, sl, 0)))
            stretch_to(pend, self.tip)
        self.hook = e2f.empty(name + "_hook", (0, 0, 0), col)                             # the top of the hook block
        line = unit_line(name + "_hoist", 0.10, col, M["soot"])
        line.parent = self.tip
        stretch_to(line, self.hook)
        g = P.Geo()
        g.box((0, 0, -1.0), (1.4, 0.9, 1.9), 1)
        g.tube((0, 0, -1.95), (0, 0, -2.9), 0.16, 0, 8)
        g.ring((0, 0), 0.25, 0.5, -3.45, -3.2, 0, 12)
        g.finish(name + "_block", col, [M["soot"], M["yellow"]]).parent = self.hook
        self.slew.location = self.base
        body.location = self.base
        self.objects = [body, upper, mast, boom_o]

    DROP = 3.0             # from the top of the hook block down to where the slings hang

    def track(self, frames, load_at):
        """Key the crane through `frames` so its hook carries the point load_at(frame) (where the slings meet)."""
        prev = None
        for f in frames:
            h = Vector(load_at(f)) + Vector((0, 0, self.DROP))
            d = h - self.base
            yaw = math.atan2(d.y, d.x)
            if prev is not None:
                while yaw - prev > math.pi:
                    yaw -= 2 * math.pi
                while yaw - prev < -math.pi:
                    yaw += 2 * math.pi
            prev = yaw
            r = max(1.0, math.hypot(d.x, d.y) - self.foot.x)
            el = math.acos(min(0.999, r / self.L))
            assert self.foot.z + self.L * math.sin(el) > h.z + 1.0, (f, "the hook is above the boom's tip")
            self.slew.rotation_euler = (0.0, 0.0, yaw)
            self.slew.keyframe_insert("rotation_euler", index=2, frame=f)
            self.luff.rotation_euler = (0.0, self.el0 - el, 0.0)
            self.luff.keyframe_insert("rotation_euler", index=1, frame=f)
            self.hook.location = h
            self.hook.keyframe_insert("location", frame=f)


def new_way(col, M):
    """The moving pieces of the new way to raise the rocket, built from the set's own builders: the rocket in two
    halves (pad.build_rocket; the upper stage slides along the axis), its nose cone apart, the low transporter
    (pad_fx.transporter) with cradles and a sled for the upper stage, the frame the tail turns in, and the lifting
    gear (a spreader and two slings on the lift band). Returns a dict of handles."""
    import pad as P
    import pad_fx as FX
    R = P.R
    rk = P.build_rocket(col, M, fairing=False)
    rk.name = "new_rocket"
    up2 = e2f.empty("new_upper_stage", (0, 0, 0), col)
    up2.parent = rk
    for c in list(rk.children):
        if c is not up2 and c.name.startswith(("stage2", "fairing_seam")):
            c.parent = up2
    P.vlathe("new_lift_band", [(LIFT_Z - 0.6, R + 0.02), (LIFT_Z - 0.6, R + 0.14), (LIFT_Z + 0.6, R + 0.14), (LIFT_Z + 0.6, R + 0.02)], 64, col, [M["yellow"]], parent=up2)
    g = P.Geo()
    for sy in (-1, 1):
        g.tube((0, sy * (R - 0.1), LIFT_Z), (0, sy * (R + 0.6), LIFT_Z), 0.32, 0, 12)
    g.finish("new_trunnions", col, [M["steel"]], smooth=True, parent=up2)
    # the nose cone, on its own: the profile pad.build_rocket gives the top of the upper stage
    nose = [(24.0 * t, R * math.cos(t * math.pi / 2) ** 0.62) for t in [i / 14 for i in range(15)]]
    prof = [(0.0, 0.0), (0.0, R)] + nose[1:-1] + [(24.0, 0.0)]
    cone = e2f.empty("nose_cone", (0, 0, 0), col)
    P.vlathe("nose_cone_shell", prof, 96, col, [M["white"], M["dark"]], [0] * len(prof), parent=cone)
    g = P.Geo()
    g.beam((0, 0, 23.6), (0, 0, 27.0), 0.12, 0)
    g.finish("nose_cone_sling", col, [M["soot"]], parent=cone)
    # the low transporter (origin: where the rocket's tail is), two cradles under the first stage, a sled with two more
    tr = e2f.empty("low_transporter", (0, 0, 0), col)
    FX.transporter(col, M, 14.0, 90.0, name="low_transporter_bed").parent = tr
    mats = [M["yellow"], M["steel"], M["rubber"]]
    g = P.Geo()
    for x in (24.0, 42.0):
        FX.cradle(g, x, 0, 2.2, HAX, 0)
    g.finish("low_transporter_cradles", col, mats, parent=tr)
    g = P.Geo()
    for x in (61.5, 70.5):
        FX.cradle(g, x, 0, 2.45, HAX, 0)
    g.box((66.0, 0, 2.33), (13.0, 5.2, 0.24), 1)
    sled = g.finish("upper_sled", col, mats, parent=tr)
    # the frame the tail turns in: two A-frames outside the strakes, with pins reaching in to the aft skirt
    g = P.Geo()
    for sy in (-6.0, 6.0):
        g.beam((PIVOT_X - 5.5, sy, 0.5), (PIVOT_X + 6.0, sy, 0.5), 0.9, 0, h=0.9)
        g.beam((PIVOT_X - 4.0, sy, 0.6), (PIVOT_X, sy, HAX - 0.2), 0.7, 0)
        g.beam((PIVOT_X + 4.5, sy, 0.6), (PIVOT_X, sy, HAX - 0.2), 0.7, 0)
        g.tube((PIVOT_X, sy * 0.63, HAX), (PIVOT_X, sy * 1.06, HAX), 0.42, 1, 14)
    g.beam((PIVOT_X - 5.5, -6.0, 0.5), (PIVOT_X - 5.5, 6.0, 0.5), 0.8, 0)
    g.beam((PIVOT_X + 6.0, -6.0, 0.5), (PIVOT_X + 6.0, 6.0, 0.5), 0.8, 0)
    g.finish("tail_frame", col, mats)
    # the lifting gear (origin: the middle of the lift band): two slings up the sides to a spreader, lines to the hook
    rig = e2f.empty("lift_rig", (0, 0, 0), col)
    g = P.Geo()
    g.beam((0, -4.4, 11.0), (0, 4.4, 11.0), 0.5, 0, h=0.7)
    for sy in (-1, 1):
        g.beam((0, sy * 4.05, 0.0), (0, sy * 4.2, 10.8), 0.12, 1)
        g.beam((0, sy * 4.0, 11.2), (0, 0, RIG_H), 0.10, 1)
        g.tube((0, sy * 3.7, 0.0), (0, sy * 4.3, 0.0), 0.5, 0, 12)
    g.finish("lift_rig_gear", col, [M["yellow"], M["soot"]], parent=rig)
    return {"rocket": rk, "upper": up2, "cone": cone, "transporter": tr, "sled": sled, "rig": rig}


RIG_H = 14.0               # from the lift band up to where the rig's two lines meet under the hook
CONE_H = 27.0              # from the nose cone's base up to the top of its sling


# ============================================================================= pad_after: shots 96, 99


STRIKE_RGB, STRIKE_W = (1.0, 0.07, 0.03), 1.25            # shot 99: a flat marker red, too weak to bloom or wash out to pink
STRIKE_Y, STRIKE_WIDTH = 9.0, 3.0                          # ... the strokes' plane, in front of the outline
STRIKE_1 = ((86.0, 68.0), (-9.0, -3.0))                    # ... (x, z) from, to: down from the left, starting under the label
STRIKE_2 = ((-9.0, 84.0), (97.0, -3.0))                    # ... down from above the arm's tip to the carriage's far end


def scene_pad_after(scene):
    import pad as P
    pad = after_pad(scene, smoke=False)                    # days later: nothing burns any more
    col, M = pad["col"], pad["M"]
    s96, s99 = S(96), S(99)

    # ---- shot 96: low across the pad, along the wreckage of the strongback toward the blackened tower
    s = s96
    assert s.text == "THE WRECKAGE: STILL ON THE PAD"
    cam = seq.shot_cam(scene, s, pose((40, 2, 9), -25, 88, -3.0, lens=28), pose((38, 2, 9), -20, 78, -3.6), clip=PAD_CLIP)
    lines = ["THE WRECKAGE:", "STILL ON THE PAD"]          # two lines: one line at this size would run into the water tower
    assert " ".join(lines) == s.text
    rim_labels(cam, s.a + 20, lines, s.a + 3, hide=s.b, cut=True, x=-0.845, y=0.40, size=0.060, small=1.0, gap=1.35, align="LEFT", col=col, name="wreck", **padlab())

    # ---- shot 99: the lost machine's outline stands where it stood, is struck through, and fades
    s = s99
    assert s.text == "NOT REBUILDING WHAT WAS LOST"
    gcol = e2f.collection("ghosts")
    gw, g, g_ram = ghost_mats()
    te = outline_erector(gcol, M, gw, g_ram)
    te["arm"].rotation_euler = (0, rad(14.0), 0)           # leaned back from the table, as pad_fx.ghosts() stands it
    seq.only([te["carriage"]], s.a, s.b)
    f_strike = W("not", s.a) - 5
    f_fade, f_gone = W("lost", s.a) - 6, s.last - 2
    # a cross-out: two flat red strokes, drawn one after the other, across the whole outline
    # (one glowing stroke that began at a floodlight's head read as a beam from the lamp: owner, 2026-12-29)
    red, red_strength = e2f.mat_emission("strike", STRIKE_RGB, STRIKE_W)
    for i, ((pa, pb), f0) in enumerate([(STRIKE_1, f_strike), (STRIKE_2, f_strike + 10)]):
        A_, B_ = Vector((pa[0], STRIKE_Y, pa[1])), Vector((pb[0], STRIKE_Y, pb[1]))
        gg = P.Geo()
        gg.beam((0, 0, 0), (1, 0, 0), STRIKE_WIDTH, 0)
        bar = gg.finish(f"strike{i}", col, [red], shadow=False)
        bar.location = A_
        bar.rotation_euler = (B_ - A_).to_track_quat("X", "Z").to_euler()
        L = (B_ - A_).length
        seq.keys(bar, "scale", [(f0, (0.001, 1.0, 1.0)), (f0 + 8, (L, 1.0, 1.0))])
        seq.only([bar], f0 + 1, f_gone)
    vkeys([gw, g, g_ram], "fade", [(f_fade, 1.0), (f_gone, 0.0)])
    seq.socket_keys(red_strength, [(f_fade, STRIKE_W), (f_gone, 0.0)])
    cam = seq.shot_cam(scene, s, pose((44, 0, 26), -86, 240, -12, lens=35), pose((42, 0, 27), -79, 226, -13), clip=PAD_CLIP)
    rim_labels(cam, s.a + 40, s.text, W("not", s.a) - 3, hide=s.b, cut=True, x=-0.845, y=0.40, size=0.064, align="LEFT", col=col, name="notrebuild", **padlab())


# ============================================================================= pad_new: shots 100, 101 (showpieces)


def scene_pad_new(scene):
    import pad as P
    pad = rebuild_pad(scene, hangar=True, lift="clear")
    col, M = pad["col"], pad["M"]
    open_gate()
    HX, DECK = P.HANGAR_X, P.DECK_Z
    s100, s101 = S(100), S(101)
    nw = new_way(col, M)
    rk, up2, cone, tr, sled, rig = (nw[k] for k in ("rocket", "upper", "cone", "transporter", "sled", "rig"))
    crane_a = Crane(col, M, CRANE_A, "crane_a")
    crane_c = Crane(col, M, CRANE_C, "crane_c")

    # ---- shot 100: one move. The stages join lying down in the hall, the rocket rolls out to the pad on the low
    #      transporter, a crane stands it up and sets it on the table, and the nose cone comes down on top.
    s = s100
    b_roll, b_crane, b_none = s.beats
    title, step1 = s.text.split(" · ")
    assert title == "A SIMPLER WAY" and step1 == "1: JOIN THE STAGES LYING DOWN"
    assert b_roll.text == "2: ROLL IT OUT" and b_crane.text == "3: A CRANE STANDS IT UP" and b_none.text == "NO TRANSPORTER-ERECTOR AT ALL"
    A = s.a
    X0 = HX + 12.0                                         # the tail's place in the hall
    GAP = 14.0                                             # how far apart the two stages start
    f_s0, f_s1 = W("join", A) - 12, W("down", A)           # the upper stage slides home
    f_r0, f_r1 = W("hangar", A) + 2, b_crane.f - 2         # the roll, hall to pad
    f_h0, f_h1 = f_r1 - 16, f_r1 + 4                       # the lifting gear comes down onto the band
    f_l0, f_l1 = f_h1 + 1, b_none.f - 1                    # the rocket swings up about its tail
    f_c0, f_c1 = f_l1, f_l1 + 24                           # up off the frame, over to the table, down onto it
    f_rel = f_c1 + 1                                       # the crane lets go
    f_n0, f_n1, f_n2 = f_rel + 6, f_rel + 22, s.last - 8   # the nose cone swings over and comes down
    assert f_s0 > A and f_r0 > f_s1 and f_n2 > f_n1 + 6, (f_s0, f_s1, f_r0, f_r1, f_n1, f_n2)

    def rocket_at(f):
        """(where the tail's middle is, degrees from upright) at frame f."""
        xt = X0 + (PIVOT_X - X0) * ramp(f, f_r0, f_r1)
        step = 0.37 * min(1.0, max(0.0, (xt - (HX - 90.0)) / 102.0))       # the hall's floor stands that much above the road
        th = 90.0 * (1.0 - ramp(f, f_l0, f_l1))
        up = 4.7 * ramp(f, f_c0, f_c0 + 8)
        over = -PIVOT_X * ramp(f, f_c0 + 5, f_c0 + 19)
        down = (DECK - HAX - 4.7) * ramp(f, f_c0 + 16, f_c1)
        return Vector((xt + over, 0.0, HAX + step + up + down)), th, xt, step

    def band_at(f):
        p, th, _, _ = rocket_at(f)
        return p + Vector((math.sin(rad(th)), 0.0, math.cos(rad(th)))) * LIFT_Z

    def rig_at(f):
        if f <= f_h1:                                      # waiting over the place where the band will stop
            return Vector((PIVOT_X + LIFT_Z, 0.0, HAX + 18.0 * (1.0 - ramp(f, f_h0, f_h1))))
        if f <= f_rel:
            return band_at(f)
        return Vector((0.0, 0.0, DECK + LIFT_Z + 10.5 * ramp(f, f_rel, f_rel + 10))) + Vector((30.0, 22.0, 0.0)) * ramp(f, f_rel + 8, f_rel + 32)

    WAIT, OVER, SEAT = Vector((-10.0, -28.0, 88.0)), Vector((0.0, 0.0, 86.0)), Vector((0.0, 0.0, DECK + 74.0))

    def cone_at(f):
        return WAIT + (OVER - WAIT) * ramp(f, f_n0, f_n1) + (SEAT - OVER) * ramp(f, f_n1 - 2, f_n2)

    frames = range(A - 1, s.b + 1)
    for f in frames:
        p, th, xt, step = rocket_at(f)
        rk.location = p
        rk.rotation_euler = (0.0, rad(th), 0.0)
        rk.keyframe_insert("location", frame=f)
        rk.keyframe_insert("rotation_euler", index=1, frame=f)
        gap = GAP * (1.0 - ramp(f, f_s0, f_s1))
        up2.location = (0.0, 0.0, gap)
        up2.keyframe_insert("location", index=2, frame=f)
        sled.location = (gap, 0.0, 0.0)
        sled.keyframe_insert("location", index=0, frame=f)
        tr.location = (xt, 0.0, step)
        tr.keyframe_insert("location", frame=f)
        rig.location = rig_at(f)
        rig.keyframe_insert("location", frame=f)
        cone.location = cone_at(f)
        cone.keyframe_insert("location", frame=f)
    crane_a.track(frames, lambda f: rig_at(f) + Vector((0, 0, RIG_H)))
    crane_c.track(frames, lambda f: cone_at(f) + Vector((0, 0, CONE_H)))

    # the camera looks away from the low sun all the way (the words stand over the hall's wall and the evening sky
    # in the east): from the door end of the hall along the stages to the joint; out through the door beside the
    # tail as the rocket rolls; across the road ahead of it; and off to the land side of the pad, where it turns to
    # watch the lift with the sun out of the picture on its right
    f_x = b_roll.f + 14                                    # the camera has crossed the road ahead of the rocket

    def beside(f):
        """The camera riding with the rolling rocket: from beside the tail, out through the door (inside the door
        gap), ahead of the tail looking back along the rocket, then up and across the road in front of it."""
        xt = rocket_at(f)[2]
        ahead = 30.0 - 68.0 * ramp(f, f_r0, f_x)
        y = -9.2 - 2.8 * ramp(f, f_r0 + 11, b_roll.f + 2) + 22.0 * ramp(f, b_roll.f, f_x)
        z = 14.5 - 5.5 * ramp(f, f_r0, b_roll.f - 2) + 17.0 * ramp(f, b_roll.f, f_x)
        aim = 58.0 - 18.0 * ramp(f, f_r0, b_roll.f) - 10.0 * ramp(f, b_roll.f, f_x)
        return look((xt + ahead, y, z), (xt + aim, 0.0, 6.5 + 1.5 * ramp(f, b_roll.f, f_x)))

    LENS = 28.0
    cam = seq.Cam(scene, "cam_100", lens=LENS, clip=PAD_CLIP).cut(s.a)
    cam.path(unwound([
        (A - 24, look((HX + 24.0, -27.0, 28.0), (HX + 69.0, 2.0, 6.0), lens=LENS)),
        (A + 56, look((HX + 36.0, -19.0, 19.0), (HX + 72.0, 1.0, 6.5))),
        (f_s1, look((HX + 47.0, -11.0, 15.5), (HX + 72.0, 0.0, 6.5))),
    ] + [(f, beside(f)) for f in list(range(f_r0, f_x, 3)) + [f_x]] + [
        (b_roll.f + 28, look((75.0, 80.0, 30.0), (rocket_at(b_roll.f + 28)[2] + 30.0, 0.0, 8.0))),     # (inside the floodlight mast
        (f_r1, look((75.0, 118.0, 14.0), (38.0, 2.0, 24.0))),                                           #  at (95, 75): it stays out of the picture)
        (f_l1, look((73.0, 134.0, 7.0), (26.0, 4.0, 44.0))),
        (f_c1, look((67.0, 136.0, 6.0), (16.0, 6.0, 50.0))),
        (s.last, look((60.0, 138.0, 5.0), (8.0, 6.0, 54.0))),
    ]))
    kw = dict(align="LEFT", col=col, **dict(padlab(), depth=2.0))
    Y1, Y2 = 0.400, 0.305
    rim_labels(cam, A, [title], W("simpler", A) - 3, hide=s.b, cut=True, x=-0.845, y=Y1, size=0.070, name="simpler", **kw)
    rim_labels(cam, A, [step1], W("join", A) - 2, hide=b_roll.f - 4, x=-0.845, y=Y2, size=0.062, name="step1", **kw)
    rim_labels(cam, A, [b_roll.text], b_roll.f, hide=b_crane.f - 4, x=-0.845, y=Y2, size=0.062, name="step2", **kw)
    rim_labels(cam, A, [b_crane.text], b_crane.f, hide=b_none.f - 4, x=-0.845, y=Y2, size=0.062, name="step3", **kw)
    rim_labels(cam, A, [b_none.text], b_none.f, hide=s.b, cut=True, x=-0.845, y=Y2, size=0.062, name="none", **kw)
    corner_line(cam, CORNER_ILLUSTRATION, s.a, s.b, col, depth=2.0, right=True, name="corner_100")

    # ---- shot 101: one frame, two ways. Left: the old machine as an outline, with its old paper tag. Right: the
    #      new way in solid steel. The outline blows away and the solid side comes to the middle.
    s = s101
    b = s.beats[0]
    assert s.text == "A MACHINE THEY PLANNED TO RETIRE ANYWAY" and b.text == "THEY SKIPPED AHEAD"
    gcol = e2f.collection("ghosts")
    gw, g, g_ram = ghost_mats()
    OLD_X = 106.0                                          # the outline stands on the road beyond the new transporter
    te = outline_erector(gcol, M, gw, g_ram)
    car, arm = te["carriage"], te["arm"]
    car.location = (OLD_X, 0.0, 0.0)
    LEAN = 24.0
    arm.rotation_euler = (0, rad(LEAN), 0)                 # part raised: carriage, arm and cylinders all show
    seq.only([car], s.a, s.b)
    f_blow, f_gone = b.f - 2, b.f + 26
    seq.keys(car, "location", [(f_blow, (OLD_X, 0.0, 0.0)), (f_gone, (OLD_X + 34.0, 0.0, 11.0))])
    seq.set_linear(car, {f_blow}, "location")
    vkeys([gw, g, g_ram], "fade", [(f_blow, 1.0), (f_gone - 2, 0.0)])
    try:                                                   # the outline loses its shape as it goes, like smoke
        tex = bpy.data.textures.new("ghost_smoke", "CLOUDS")
        tex.noise_scale = 16.0
        tex.cloud_type = "COLOR"
        for o in [c for c in car.children_recursive if c.type == "MESH"]:
            m = o.modifiers.new("smoke", "DISPLACE")
            m.texture, m.texture_coords, m.direction, m.mid_level, m.strength = tex, "GLOBAL", "RGB_TO_XYZ", 0.5, 0.0
            m.keyframe_insert("strength", frame=f_blow)
            m.strength = 26.0
            m.keyframe_insert("strength", frame=f_gone)
    except Exception as e:                                 # (it still drifts off and fades)
        print("ch08: no smoke displacement on the outline:", e)
    p0 = look((98.0, 178.0, 34.0), (92.0, 0.0, 44.0), lens=24)
    p1 = look((92.0, 170.0, 32.0), (88.0, 0.0, 45.0))
    p2 = look((34.0, 150.0, 22.0), (22.0, 0.0, 52.0))
    cam = seq.Cam(scene, "cam_101", lens=24, clip=PAD_CLIP).cut(s.a)
    cam.path([(s.a - 30, look((101.0, 182.0, 35.0), (94.0, 0.0, 44.0), lens=24)), (s.a, p0), (b.f - 4, p1), (s.last - 6, p2), (s.last + 10, seq.nudge(p2, push=0.02))])
    # the old paper tag streams from the top of the outline's arm on its cord, clear of the arm; it leaves with
    # the outline, downwind
    D = 3.0
    fh = D * seq.SENSOR_H / 24.0
    tag = face_tag(col, ["TO BE RETIRED"], 0.43 * fh, 0.150 * fh, 0.058 * fh, cord=0.035 * fh, paper=(0.50, 0.40, 0.25), ink=(0.05, 0.03, 0.02), name="retire_tag",
                   side=True)
    tag.parent = cam.rig.cam
    tip_local = Vector((-3.0, 0.0, 80.0))
    th = rad(LEAN)
    tip_w = Vector((OLD_X + P.HINGE.x, 0.0, P.HINGE.z)) + Vector((tip_local.x * math.cos(th) + tip_local.z * math.sin(th), 0.0, -tip_local.x * math.sin(th) + tip_local.z * math.cos(th)))
    for f in range(s.a, s.b):
        m, _ = cam.view(f)
        q = m.inverted() @ tip_w
        q = q * (D / -q.z)
        k = ramp(f, f_blow, f_gone)
        tag.location = (q.x - 1.1 * fh * k * k, q.y + 0.30 * fh * k, -D)
        tag.rotation_euler = (0.0, 0.0, rad(9.0 + 4.0 * math.sin((f - s.a) * 0.085) - 60.0 * k))
        tag.keyframe_insert("location", frame=f)
        tag.keyframe_insert("rotation_euler", index=2, frame=f)
    seq.only([tag], s.a, f_gone)
    no_shadow([tag])
    rim_labels(cam, s.a, [s.text], W("machine", s.a) - 4, hide=b.f - 6, x=-0.845, y=0.405, size=0.060, align="LEFT", col=col, name="retire", **padlab())
    rim_labels(cam, s.a, [b.text], b.f, hide=s.b, cut=True, x=-0.845, y=0.405, size=0.068, align="LEFT", col=col, name="skipped", **padlab())


# ============================================================================= pad_wet: shot 113


def scene_pad_wet(scene):
    import pad as P
    pad = rebuild_pad(scene, wet=1.0, sky=False)
    col = pad["col"]
    # gray light: a high sun behind a closed deck of cloud, its disc switched off (no hard shadows)
    world = P.sky(scene, 32.0, 120.0, 0.050, clouds=1.0, cover=0.97, cloud_lit=(11.5, 11.8, 12.6), cloud_dark=(5.6, 5.9, 6.6))
    for n in world.node_tree.nodes:
        if n.type == "TEX_SKY" and hasattr(n, "sun_disc"):
            n.sun_disc = False
    s = S(113)
    assert s.text == "REPORTED REASON: A SUMMER OF BAD WEATHER"
    lines = ["REPORTED REASON:", "A SUMMER OF BAD WEATHER"]
    assert " ".join(lines) == s.text
    cam = seq.shot_cam(scene, s, pose((16, 18, 34), -60, 158, -30.5, lens=28), pose((16, 18, 35), -55, 146, -31.5), clip=PAD_CLIP)
    rim_labels(cam, s.a + 30, lines, [W("reported", s.a) - 1, W("summer", s.a) - 4], hide=s.b, cut=True, x=-0.845, y=0.405, size=0.062, small=1.0, gap=1.35, align="LEFT",
               col=col, name="weather", **padlab())


# ============================================================================= pad_sunset: shots 115 (showpiece), 116


def scene_pad_sunset(scene):
    import pad as P
    pad = rebuild_pad(scene)
    col = pad["col"]
    s115, s116 = S(115), S(116)
    LX, LY, LH = P.LIGHTNING
    HOOK_Z = 75.0 + 22.5 + 10.0                            # pad_fx.rebuild's hook over the lightning tower

    # ---- shot 115: the crane brings the new section down toward the top of the tower going up again; the camera
    #      stands low to the west, the low sun behind it, and looks up at the lit steel against the evening sky
    s = s115
    assert s.text == "AT THE PAD: NEW TOWER SECTIONS GOING UP"
    sec, slings, lines = (bpy.data.objects[n] for n in ("new_section_lifted", "section_slings", "crane_b_lines"))
    near = lambda c: math.hypot(c.x - LX, c.y - LY) < 3.0                              # noqa: E731
    block = seq.split_mesh(lines, lambda c: near(c) and c.z < HOOK_Z + 2.9, "crane_b_block")
    hoist = seq.split_mesh(lines, lambda c: near(c) and c.z < HOOK_Z + 30.6, "crane_b_hoist")
    TIP_Z = HOOK_Z + 30.0
    top = e2f.empty("crane_b_tip", (0.0, 0.0, TIP_Z), col)                           # the hoist line shortens from the boom's tip
    seq.reparent(hoist, top)
    LEN = TIP_Z - (HOOK_Z + 2.6)
    DZ_A, DZ_B = 4.0, -5.0                                 # from 13 m above the tower's top down to 4 m above it
    f0, f1 = s.a - 20, s.last + 20                         # (already moving at the cut, still moving at the next)
    for o in (sec, slings, block):
        z = o.location.z
        seq.keys(o, "location", [(f0, z + DZ_A), (f1, z + DZ_B)], linear=True, index=2)
    seq.keys(top, "scale", [(f0, (LEN - DZ_A) / LEN), (f1, (LEN - DZ_B) / LEN)], linear=True, index=2)
    cam = seq.shot_cam(scene, s, pose((LX, LY, 72), 150, 106, -62, lens=28), pose((LX, LY, 75), 156, 99, -65), clip=PAD_CLIP)
    lines_ = ["AT THE PAD:", "NEW TOWER SECTIONS GOING UP"]
    assert " ".join(lines_) == s.text
    rim_labels(cam, s.a + 30, lines_, [W("pad", s.a) - 6, W("lifting", s.a) - 4], hide=s.b, cut=True, x=-0.845, y=0.405, size=0.062, small=1.0, gap=1.35, align="LEFT",
               col=col, name="sections", **padlab())
    corner_line(cam, CORNER_ASOF, s.a, s.b, col, depth=3.0, right=True, name="asof_115")

    # ---- shot 116: wide on the half-rebuilt pad in the evening light
    s = s116
    b_fast, b_not = s.beats
    assert s.text == "SEVEN MONTHS" and b_fast.text == "FOR A WRECKED PAD: FAST" and b_not.text == "NOT WHAT WAS PROMISED"
    cam = seq.shot_cam(scene, s, pose((-6, 14, 12), -121, 440, 154, lens=35), pose((-6, 14, 12), -106, 405, 140), clip=PAD_CLIP)
    rim_labels(cam, s.a + 60, [s.text, b_fast.text, b_not.text], [W("seven", s.a) - 1, b_fast.f - 2, b_not.f - 1], hide=s.b, cut=True, x=-0.845, y=0.395, size=0.080,
               small=0.74, gap=1.4, align="LEFT", col=col, name="months", **padlab())
    corner_line(cam, CORNER_ASOF, s.a, s.b, col, depth=3.0, right=True, name="asof_116")


# ============================================================================= the scenes

SCENES = [
    seq.Scene("desk_june", (93, 94), scene_desk_june, "DESK"),
    seq.Scene("desk_planner", (95, 112), scene_desk_planner, "DESK"),
    seq.Scene("pad_after", (96, 99), scene_pad_after, "PAD"),
    seq.Scene("desk_strips", (97,), scene_desk_strips, "DESK"),
    seq.Scene("desk_board", (98, 103), scene_desk_board, "DESK"),
    seq.Scene("pad_new", (100, 101), scene_pad_new, "PAD"),
    seq.Scene("table_replace", (102,), scene_table_replace, "TABLE"),
    seq.Scene("table_rocket", (104,), scene_table_rocket, "TABLE"),
    seq.Scene("eng_cluster", (105,), scene_eng_cluster, "ENGINE"),
    seq.Scene("eng_cut", (106, 107), scene_eng_cut, "ENGINE"),
    seq.Scene("eng_air", (108, 109), scene_eng_air, "ENGINE"),
    seq.Scene("eng_bench", (110, 111), scene_eng_bench, "ENGINE"),
    seq.Scene("pad_wet", (113,), scene_pad_wet, "PAD"),
    seq.Scene("desk_dec", (114,), scene_desk_dec, "DESK"),
    seq.Scene("pad_sunset", (115, 116), scene_pad_sunset, "PAD"),
    seq.Scene("table_crates", (117, 118), scene_table_crates, "TABLE"),
    seq.Scene("desk_shelf", (119,), scene_desk_shelf, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
