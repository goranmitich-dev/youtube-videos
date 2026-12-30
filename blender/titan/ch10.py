"""Titan (video 15, photoreal remake), chapter 10 "The last dive": shots 112-124, video frames 15712-17533 (1822 frames).

Kept plain, quiet and exact: slow small camera moves, nothing dramatic, nothing failing on screen. The lost sub is only
ever a thin outline that holds still. Frames here are chapter-local (0 = video frame 15712; see seq.py).

Scenes (one .blend each):
  sea_morning   SEA MORNING      112 the ship and its raft far off on a calm sea, the date and the time in the sky
  tank_last     TABLE            113 the small sub starts down the water column; 114 it reaches the marker and a paper slip
                                 rises along its line; 115 nothing more: it fades to an outline and the picture holds (still)
  desk_comms    DESK             116 the communications log, a pen question mark, earlier dropouts; 117 the plan card
  desk_clock    DESK             118 the clock runs to 3:00, the line under it stays empty; 119 6:55, two call slips
  desk_standby  DESK             120 the empty standby tray; 121 the guidance sheet
  tab_search    TABLE            122 the North Atlantic chart, ships, aircraft and robots gather over the days
  tab_floor     TABLE            123 the sea-floor chart with its one pin, before the column's bottom and the still outline
  sea_dark      SEA NIGHT_WATER  124 dark calm water, one line of words with NEVER driven home, on through the 1 s music-only pause

Run (Git Bash, from the repository root):
  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch10.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch10 --stills --scene tank_last --jobs 1

On-screen words are the timeline's strings; on the DESK and the TABLE they are printed on paper, at SEA they are
mid-air labels. Made here, not in the sets: the large message slip (big_slip), the soft label fade (fade_up), ink that
wipes on (wipe), a round pen question mark (pen_question), the paper word strips of 122 and the leaning panel of 123.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402

CH = seq.chapter(10)
S = CH.shot
W = CH.W
LOST = 3353          # meters: about 11,000 ft, where the last message was sent


# ----------------------------------------------------------------------------- helpers


def V(x, y, z, width, elev=58.0, az=90.0, lens=55, fstop=5.0):
    """A camera pose that fills the frame with `width` meters around (x, y, z), looking down at `elev` degrees."""
    d = width * lens / 36.0
    return seq.pose((x, y, z), az, d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev)), lens=lens, fstop=fstop)


def desk_cam(scene, shot, p0, p1, shift=-0.05):
    return seq.shot_cam(scene, shot, p0, p1, clip=(0.03, 60.0), shift=shift)


def desk_room(mug_at=(-0.44, 0.10)):
    """The desk and its room, nothing with words on the wall."""
    import desk
    return desk.build_desk(None, calendar=False, planner=False, dressing="back", mug_at=mug_at)


def two_lines(text, at):
    """The same words broken into two lines before the word(s) `at`."""
    i = text.index(at)
    return text[:i].strip() + "\n" + text[i:]


def texts(root):
    return [o for o in root.children_recursive if o.type == "FONT"]


def find_text(root, starts):
    return next(o for o in texts(root) if o.data.body.startswith(starts))


def remove(o):
    """Take a printed part off a prop for good (hiding it is undone when the whole prop is keyed to show or hide)."""
    import bpy
    bpy.data.objects.remove(o, do_unlink=True)


def wipe(objs, a, b, soft=0.004):
    """Ink on a sheet appears from left to right in frames a..b (all the objects share the sheet's X direction)."""
    import bpy
    import e2f
    import papers as pp
    objs = [o for r in objs for o in [r] + list(r.children_recursive) if o.type in ("MESH", "FONT", "CURVE")]
    for o in objs:
        pp.set_shown(o, True)
    bpy.context.view_layer.update()
    ext = {o: (min(v[0] for v in o.bound_box) + o.location.x, max(v[0] for v in o.bound_box) + o.location.x) for o in objs}
    x0, x1 = min(e[0] for e in ext.values()) - 2 * soft, max(e[1] for e in ext.values()) + 2 * soft
    for i, o in enumerate(objs):
        mat = seq.add_reveal(seq.own_material(o, f"wipe{a}_{i}"), "OBJECT", soft=soft)
        seq.val_keys(mat, "reveal", [(a, x0 - o.location.x), (b, x1 - o.location.x)], linear=True)
        e2f.visible(o, a, None, children=False)


def fade_up(objs, a, b):
    """Mid-air words come up softly in place (no scaling): their material goes from clear to full in frames a..b."""
    import e2f
    for i, o in enumerate(objs):
        o.animation_data_clear()
        o.scale = (1, 1, 1)
        e2f.visible(o, a, None)
        mat = seq.own_material(o, f"fade{a}_{i}")
        nt = mat.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        src = out.inputs["Surface"].links[0].from_socket
        tr, mix = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(src, mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        seq.socket_keys(mix.inputs[0], [(a, 0.0), (b, 1.0)])


def tint(root, name, color):
    """Give the paper card of a set's tag its own color, so it stands off the white furniture behind it."""
    import e2f
    mat = e2f.mat_plain(name, color, rough=0.8)
    for o in root.children_recursive:
        if o.name.endswith("_card"):
            o.data.materials[0] = mat


def pen_question(log):
    """A rounded pen question mark in the place of comms_log()'s angular one (its dot stays)."""
    import papers as pp
    cx, cy, r = 0.0925, 0.0905, 0.0085
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(170, -51, -10)]
    pts += [(cx + 0.0022, cy - 0.0095), (cx + 0.0006, cy - 0.0120), (cx, cy - 0.0155)]
    return pp.hidden(pp.line(log.root, pts, 0.0012, pp.mat("ink_blue"), pp.T_SHEET, "q2"))


def big_slip(C, text, w=0.156, h=0.058, size=0.0215):
    """The message slip on the sub's line, large enough to read (tank.message() makes it 78 mm wide)."""
    import bpy
    import tank
    import table_models as tm
    r = C["message"]["root"]
    for o in list(r.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    cx = -tank.SUB_X                      # centered in the column
    paper = tank.pm("slip", (0.70, 0.67, 0.55), 0.7, emission=0.30)
    tank.bx("bigslip", (w, 0.0008, h), (cx, 0, 0), C["col"], paper, r, 0.0)
    tm.label("bigslip_text", text, size, (cx, -0.0006, 0), C["col"], tank.M()["ink"], r)
    tank.bx("bigslip_clip", (0.007, 0.004, 0.010), (0, 0, h / 2 - 0.002), C["col"], tank.M()["brass"], r, 0.001)
    return r


def strip(col, text, x, y, z, size, turn=0.0, pad=0.012, name="strip", color="white_paper"):
    """A strip of paper lying flat, printed with `text`. Returns its root."""
    import bpy
    import tank
    import table_models as tm
    r = tank.root(name, (x, y, z), turn, col)
    t = tm.label(name + "_text", text, size, (0, 0, 0.0010), col, tm.mats()["ink"], r, pitch=0.0, extrude=0.00005)
    bpy.context.view_layer.update()
    w, h = t.dimensions.x + 2 * pad, t.dimensions.y + 1.6 * pad
    tank.bx(name + "_paper", (w, h, 0.0007), (0, 0, 0.0004), col, tm.mats()[color], r, 0.0)
    return r


# ============================================================================= 112


def scene_sea_morning(scene):
    import sea
    ST = sea.build_sea("MORNING")
    s = S(112)
    p0 = sea.view_pose("MORNING", "far")
    p0["target"] = (-14.0, 0.0, 22.0)
    cam = seq.shot_cam(scene, s, p0, seq.nudge(p0, push=0.07, pan=(8.0, 0, 0)), clip=sea.CLIP)
    sea.float_on_sea(ST, ST["platform"]["root"], s.a, s.last)
    bt = s.beats[0]
    seq.labels(cam, s.a, s.text, s.a + 2, y=0.34, size=0.075, depth=20, follow=True, edge=0.05, name="date")
    seq.labels(cam, s.a, bt.text, [bt.f, W("bolted") - 4], y=0.215, size=0.056, small=1.0, depth=20, follow=True, edge=0.05, name="dome")


# ============================================================================= 113 114 115


def scene_tank_last(scene):
    import table
    import tank
    import e2f
    table.build_table(**tank.ROOM)
    col = e2f.collection("tank")
    C = tank.column(col)
    a, b, c = S(113), S(114), S(115)

    # the sub: down from the surface, then near 11,000 ft, where it stays
    tank.set_sub(C, 0, a.a)
    tank.set_sub(C, 0, W("left"))
    tank.set_sub(C, 1050, a.last)
    tank.set_sub(C, 2620, b.a)
    tank.set_sub(C, LOST, W("sent"))
    tank.set_outline(C, 0.0, a.a)
    tank.set_outline(C, 0.0, c.a + 10)
    tank.set_outline(C, 1.0, c.a + 50)

    # 113: the time on the rule
    m1 = tank.marker(col, C, 420, a.text.replace(" · ", "\n"), line=False, name="mk_nine", w=0.235, size=0.0260)
    seq.only([m1["root"]], a.a, b.a)
    cx, cy = tank.COLUMN_AT[0], tank.COLUMN_AT[1]
    p = seq.pose((cx - 0.180, cy - 0.04, 1.010), 95, 1.06, 0.20, lens=50, fstop=2.8)
    seq.shot_cam(scene, a, p, seq.nudge(p, push=0.03, pan=(0.004, 0, -0.050)))

    # 114: the marker, the slip, the note that this was normal
    clock, depth, said = b.text.split(" · ")
    m2 = tank.marker(col, C, LOST, clock + "\n" + depth, name="mk_1047", w=0.172, size=0.0262)
    seq.only([m2["root"]], b.a, c.a)
    slip = big_slip(C, two_lines(said, "TWO"))
    f = W("message")
    tank.set_message(C, 3190, f - 8)
    tank.set_message(C, 2230, b.last)
    slip.scale = (1, 1, 1)
    seq.appear(slip, f - 8, 10)
    for o in slip.children_recursive:
        e2f.visible(o, f - 8, c.a, children=False)
    e2f.visible(slip, f - 8, c.a, children=False)
    bt = b.beats[0]
    note = tank.bracket(col, C, LOST - 110, LOST + 110, two_lines(bt.text, "AT THAT"), w=0.222, name="note", size=0.0262)
    tint(note["root"], "tag_blue", (0.50, 0.60, 0.68))
    seq.slide(note["root"], bt.f - 8, bt.f + 12, (0.50, 0, 0))
    seq.cut_off(note["root"], c.a)
    p = seq.pose((cx - 0.015, cy - 0.04, 0.425), 92, 1.23, 0.14, lens=50, fstop=2.8)
    seq.shot_cam(scene, b, p, seq.nudge(p, push=0.035, orbit=-2.5, pan=(0, 0, 0.006)))

    # 115: still. The words are on the marker from the cut; the sub becomes its outline and stays
    m3 = tank.marker(col, C, LOST, two_lines(c.text, "MESSAGES"), name="mk_none", w=0.200, size=0.0262)
    seq.only([m3["root"]], c.a, None)
    p = seq.pose((cx - 0.160, cy - 0.04, 0.345), 93, 0.98, 0.10, lens=50, fstop=2.8)
    seq.shot_cam(scene, c, p, p)


# ============================================================================= 116 117


def scene_desk_comms(scene):
    import papers as pp
    D = desk_room()
    z = D["top"]
    s, t = S(116), S(117)
    log = pp.comms_log().at(0.0, -0.12, z + 0.0004, -1.5)
    remove(find_text(log.root, "EXPECTED"))                      # that line belongs to 118
    f = W("communications")
    remove(log["q"])
    q = pen_question(log)
    pp.key_draw(q, f, f + 16)
    pp.key_show(log["q_dot"], f + 18)
    bt = s.beats[0]
    wipe([log["heading2"]], bt.f, bt.f + 14)
    for i, d in enumerate(log["dropouts"]):
        wipe([d], bt.f + 10 + 8 * i, bt.f + 20 + 8 * i)
    desk_cam(scene, s, V(-0.004, -0.062, z, 0.35, 64, 93), V(0.0, -0.074, z, 0.315, 67, 90))

    pp.key_hide(log.root, t.a)
    card = pp.plan_card().at(0.0, -0.115, z + 0.0004, -1.5)
    pp.key_show(card.root, t.a)
    a, ar, b = card["parts"]
    wipe([a], W("contact", t.a) - 4, W("hour") + 4)
    wipe([ar], W("Titan", t.a) - 2, W("Titan", t.a) + 8)
    wipe([b], W("come", t.a) - 4, W("up", t.a) + 6)
    desk_cam(scene, t, V(-0.006, -0.112, z, 0.385, 56, 94), V(0.0, -0.115, z, 0.345, 59, 90))


# ============================================================================= 118 119


def scene_desk_clock(scene):
    import papers as pp
    D = desk_room(mug_at=(0.30, 0.12))
    z = D["top"]
    s, t = S(118), S(119)
    clock = pp.desk_clock(1, 0).at(-0.130, -0.085, z, 8)
    pp.key_clock(clock, s.a, 1, 0)
    pp.key_clock(clock, W("three"), 3, 0)
    pp.key_clock(clock, s.last, 3, 0)
    pp.key_clock(clock, t.a, 6, 25)
    pp.key_clock(clock, t.a + 26, 6, 55)
    log = pp.comms_log(name="log2").at(0.082, -0.062, z + 0.0004, -3)
    remove(log["q"])
    pp.set_shown(pen_question(log), True)
    remove(find_text(log.root, "EXPECTED"))                      # the same words, larger, in two lines over the empty line
    for k, words in enumerate(two_lines(s.text, "~3").split("\n")):
        pp.T(log.root, words, 0.0142, -0.104, -0.045 - 0.0195 * k, pp.T_SHEET, align="LEFT", max_w=0.212)
    desk_cam(scene, s, V(-0.016, -0.094, z + 0.030, 0.430, 48, 93), V(-0.014, -0.096, z + 0.030, 0.405, 50, 91), shift=0.02)

    pp.key_hide(log.root, t.a)
    for n, (x, y, turn, f) in enumerate(((0.034, -0.038, -4, t.a - 6), (0.050, -0.124, 3, t.a + 4)), 1):
        c = pp.call_slip(n).at(x, y, z + 0.0004 + 0.0008 * (n - 1), turn)
        pp.key_show(c.root, t.a)
        seq.keys(c.root, "location", [(f, (x + 0.34, y - 0.03, c.root.location.z)), (f + 16, (x, y, c.root.location.z))])
    desk_cam(scene, t, V(-0.040, -0.100, z + 0.035, 0.400, 47, 92), V(-0.038, -0.102, z + 0.035, 0.380, 48, 91), shift=-0.01)


# ============================================================================= 120 121


def scene_desk_standby(scene):
    import papers as pp
    D = desk_room()
    z = D["top"]
    s, t = S(120), S(121)
    tray = pp.standby_tray().at(0.0, 0.0, z, 0)
    pp.set_shown(tray["none"], True)
    tray["none"].location.y -= 0.085
    desk_cam(scene, s, V(0.004, -0.125, z + 0.015, 0.42, 54, 94), V(0.0, -0.127, z + 0.015, 0.385, 56, 91))

    pp.key_hide(tray.root, t.a)
    head, rest = t.text.split(": ")
    body, note = rest[:rest.index("(")].strip(), rest[rest.index("("):]
    g = pp.quote_sheet(body, "", head, marked=False, size=0.0160, name="guidance").at(0.0, -0.12, z + 0.0004, 1.5)
    g["heading"].data.size = 0.0130
    pp.T(g.root, note, 0.0125, 0.0, -0.062, pp.T_SHEET, pp.mat("ink_gray"))
    pp.key_show(g.root, t.a)
    for b in g["bands"]:
        pp._hide_key(b, t.a, True)                               # each stays off until its own wipe
    pp.key_wipe(g["bands"], W("operators"), W("ready"))
    pp.key_show(g["bands"][0], W("operators") + 1)
    desk_cam(scene, t, V(-0.004, -0.116, z, 0.355, 58, 95), V(0.004, -0.120, z, 0.300, 64, 89))


# ============================================================================= 122


def scene_tab_search(scene):
    import table
    import tank
    import e2f
    table.build_table(**{**tank.ROOM, "rim_aim": (0, 0, 0.1), "key_aim": (0, 0, 0.08), "back": ("jars", "cup", "rolls")})
    col = e2f.collection("tank")
    s = S(122)
    d = tank.chart(col, (0.120, -0.10, 0))
    for o in d["tracks"]:
        o.hide_render = o.hide_viewport = True                  # the tow routes are another chapter's
    tank.set_tokens(d, 0.0, s.a - 20)
    tank.set_tokens(d, 1.0, s.last + 10)
    ships, planes, robots = s.text.split(" · ")
    for i, (text, y, f) in enumerate(((ships, 0.095, s.a - 6), (planes, 0.010, W("planes") - 6), (two_lines(robots, "FROM").replace("SEVERAL ", "SEVERAL\n"), -0.115, W("deep-sea", s.a) - 6))):
        r = strip(col, text, -0.355, y, 0.0004, 0.042 if i < 2 else 0.034, (1.5, -1.5, 1.0)[i], name=f"word{i}")
        seq.keys(r, "location", [(f, (-0.355 - 0.62, y, 0.0004)), (f + 18, (-0.355, y, 0.0004))])
    p = V(-0.040, -0.115, 0, 1.05, 58, 92, lens=50, fstop=5.6)
    seq.shot_cam(scene, s, p, seq.nudge(p, push=0.045, orbit=-2), shift=-0.05)


# ============================================================================= 123


def scene_tab_floor(scene):
    import bpy
    import table
    import tank
    import table_models as tm
    import e2f
    table.build_table(**{**tank.ROOM, "back": ("jars", "cup")})
    col = e2f.collection("tank")
    s = S(123)
    C = tank.column(col, loc=(-0.222, -0.07, 0))                # near the camera, so the old ship's bow on its floor is seen well
    bpy.data.objects["tank_bowlight"].data.energy *= 3.0
    C["bow"].rotation_euler.z = math.radians(-42)
    tank.set_sub(C, LOST)
    tank.set_outline(C, 1.0)
    for o in [C["rule"]] + list(C["rule"].children_recursive):
        o.hide_render = o.hide_viewport = True                  # it would stand half in the frame
    # a white panel leaning beside the column: the words, and under them the chart with its one pin
    m = tm.mats()
    r = tank.root("panel", (0.105, 0.02, 0.0), 0.0, col)
    r.rotation_euler = (-math.radians(10), 0, math.radians(-3))
    tank.bx("panel_board", (0.45, 0.006, 0.425), (0, 0.003, 0.2125), col, m["white_paper"], r, 0.001)
    date, rest = s.text.split(" · ")
    words = date + "\n" + rest.replace(" HUNDRED METERS ", " HUNDRED METERS\n")
    tm.label("found", words, 0.0262, (0, -0.0004, 0.356), col, m["ink"], r, extrude=0.00005)
    d = tank.sea_chart(col, (0, -0.0002, 0.178), parent=r)
    d["root"].rotation_euler = (math.radians(90), 0, 0)
    d["root"].scale = (0.86, 0.86, 0.86)
    p = seq.pose((-0.005, 0.0, 0.262), 92, 1.03, 0.10, lens=50, fstop=5.6)
    seq.shot_cam(scene, s, p, seq.nudge(p, push=0.04, orbit=-2.0))


# ============================================================================= 124


def scene_sea_dark(scene):
    import sea
    sea.build_sea("NIGHT_WATER")
    s = S(124)
    p0 = sea.view_pose("NIGHT_WATER", "water")
    f = W("a", W("thing"))
    fn = W("never", f)                                       # the word the owner wants driven home (2026-12-30)
    # the camera drifts in, then pushes on the word and keeps closing through the one-second hold
    cam = seq.Cam(scene, "cam_124", lens=p0.get("lens") or 35, fstop=p0.get("fstop"), clip=sea.CLIP).cut(s.a)
    cam.path([(s.a, p0), (fn - 3, seq.nudge(p0, push=0.03)), (fn + 10, seq.nudge(p0, push=0.11)), (s.last, seq.nudge(p0, push=0.16))])
    never_line(cam, s, f, fn)


def never_line(cam, s, f, fn, y=0.17, size=0.085, depth=8.0, grow=1.9):
    """Shot 124's one line, "A RESCUE WAS NEVER POSSIBLE", fades up as one line; on the spoken "never" that word grows to
    `grow` times its size (a short overshoot), the words beside it slide apart to make room, a red line is drawn under
    it from left to right, and the whole line then keeps growing a little to the cut (a slow zoom on the words)."""
    import bpy
    import e2f
    left, word, right = s.text.partition(" NEVER ")
    assert word, s.text
    parts = []
    for i, (body, align) in enumerate(((left, "RIGHT"), ("NEVER", "CENTER"), (right, "LEFT"))):
        parts.append(seq.labels(cam, s.a, [body], f, y=y, size=size, depth=depth, follow=True, name=f"never_{i}", align=align)[0])
    fade_up(parts, f - 4, f + 22)                             # (takes the scale-in off: the words come up in place)
    bpy.context.view_layer.update()
    tl, tn, tr = parts
    h = tn.data.size
    wl, wn, wr = (t.dimensions.x for t in parts)
    gap = 0.34 * h
    y0, z0 = tn.location.y, tn.location.z

    def layout(k):                                            # x of: left part's right end, NEVER's middle, right part's left end
        total = wl + wr + k * wn + 2 * gap * (1 + 0.5 * (k - 1))
        x = -total / 2 + wl
        g = gap * (1 + 0.5 * (k - 1))
        return x, x + g + k * wn / 2, x + g + k * wn + g

    a, b = layout(1.0), layout(grow)
    end = s.last
    zoom = 1.12                                               # the line's slow growth from the pop to the cut
    for t, i in ((tl, 0), (tn, 1), (tr, 2)):
        seq.keys(t, "location", [(fn - 3, (a[i], y0, z0)), (fn + 4, (b[i] + (b[i] - a[i]) * 0.10, y0, z0)), (fn + 9, (b[i], y0, z0)),
                                 (end, (b[i] * zoom, y0, z0))])
        seq.set_linear(t, {fn + 9}, "location")
    seq.keys(tn, "scale", [(fn - 3, (1, 1, 1)), (fn + 4, (grow * 1.10,) * 3), (fn + 9, (grow,) * 3), (end, (grow * zoom,) * 3)])
    seq.set_linear(tn, {fn + 9}, "scale")
    for t in (tl, tr):
        seq.keys(t, "scale", [(fn + 9, (1, 1, 1)), (end, (zoom,) * 3)], linear=True)
    # the red line under the word: a flat bar that grows from its left end
    red = seq.flat_mat("never_red", (0.78, 0.012, 0.008), 1.0)
    w, th = grow * wn * 1.06, 0.12 * h * grow
    me = bpy.data.meshes.new("never_rule")
    me.from_pydata([(0, -th / 2, 0), (w, -th / 2, 0), (w, th / 2, 0), (0, th / 2, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(red)
    bar = bpy.data.objects.new("never_rule", me)
    for c in tn.users_collection:
        c.objects.link(bar)
    seq.camera_only(bar)
    bar.parent = cam.rig.cam
    yb = y0 - 0.30 * h * grow
    x0 = b[1] - w / 2
    bar.location = (x0, yb, z0)
    e2f.visible(bar, fn + 3, None)
    seq.keys(bar, "scale", [(fn + 3, (0.001, 1, 1)), (fn + 13, (1, 1, 1)), (end, (zoom, zoom, 1))])
    seq.set_linear(bar, {fn + 13}, "scale")
    seq.keys(bar, "location", [(fn + 13, (x0, yb, z0)), (end, (x0 * zoom, y0 - 0.30 * h * grow * zoom, z0))], linear=True)
    return parts, bar


SCENES = [
    seq.Scene("sea_morning", (112,), scene_sea_morning, "SEA"),
    seq.Scene("tank_last", (113, 114, 115), scene_tank_last, "TABLE"),
    seq.Scene("desk_comms", (116, 117), scene_desk_comms, "DESK"),
    seq.Scene("desk_clock", (118, 119), scene_desk_clock, "DESK"),
    seq.Scene("desk_standby", (120, 121), scene_desk_standby, "DESK"),
    seq.Scene("tab_search", (122,), scene_tab_search, "TABLE"),
    seq.Scene("tab_floor", (123,), scene_tab_floor, "TABLE"),
    seq.Scene("sea_dark", (124,), scene_sea_dark, "SEA"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
