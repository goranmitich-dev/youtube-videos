"""737 MAX (video 14, photoreal remake), chapter 9, part a: shots 110-116, chapter-local frames 0-1009 (see seq.py).

Scenes, one .blend each:
  a_ground    TABLE, the relief map of the world turns red country by country, the small jets settle   shots 110, 111
  a_storage   AIRPORT, rows of stored MAXes in the desert; a flip calendar counts to 20 months          shot 112 (showpiece)
  a_findings  DESK, the findings form fills line by line; a captain's cap in shadow beside it           shots 113, 114, 115
  a_org       TABLE, the org chart of wooden blocks, the top block goes gray                            shot 116

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch09.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch09 --stills --scene a_ground --jobs 1

On-screen words are the timeline's strings. The findings are printed on the form and "20 MONTHS" on the calendar;
the rest is words.say.
Added to the sets here: fly() and settle() (each jet lands with its own region), flip_calendar() (rides with the
camera), findings_form() (maxdocs' form and pictograms with taller rows, so the timeline's full lines fit at a readable
size) and shade() (an unseen card that puts the cap in shadow).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import words  # noqa: E402
from seq import pose, nudge  # noqa: E402

CH = seq.chapter(9)
S = CH.shot
W = CH.W
INK = dict(ink=True, edge=0.05)


# ============================================================================= a_ground: shots 110, 111


def fly(mp, i, f0, f1, t0, t1, every=8):
    """One jet moves slowly along its way, frames f0..f1 (maxmaps.key_fly moves them all together)."""
    n = max(1, round((f1 - f0) / every))
    for k in range(n + 1):
        mp.jet_at(i, t0 + (t1 - t0) * k / n, round(f0 + (f1 - f0) * k / n))
    seq.set_linear(mp.jets[i]["root"])


def settle(mp, i, f0, f1):
    """The same jet comes down onto the map where its flight ended (call it after fly)."""
    mp.jet_height(i, 1.0, f0)
    mp.jet_height(i, 0.0, f1)


def scene_a_ground(scene):
    import maxmaps
    s, t = S(110), S(111)
    M = maxmaps.build_map("WORLD", scene, pins=False)
    mp = M["map"]
    china, europe, rest, usa = W("China"), W("Europe"), W("almost"), W("FAA", t.a)
    maxmaps.key_ground(M, china, "CHINA", 20)
    maxmaps.key_ground(M, europe, "EUROPE", 18)
    maxmaps.key_ground(M, rest, "REST", 26)
    maxmaps.key_ground(M, usa, "USA", 30)

    # every jet lands as its own region turns red: (region's frame, the part of its way it flies until then)
    when = {11: china, 12: china + 5, 5: europe, 6: europe + 4, 10: europe + 9, 0: usa, 1: usa + 7}
    others = [i for i in range(len(mp.jets)) if i not in when]
    for k, i in enumerate(others):
        when[i] = rest + round(14 * k / max(1, len(others) - 1))
    for i, f in when.items():
        fly(mp, i, 0, f, 0.18, 0.18 + 0.30 * min(1.0, f / s.b))
        settle(mp, i, f, f + 24)

    cam = seq.Cam(scene, "cam_110", lens=36, fstop=5.6)
    cam.cut(s.a)
    cam.path([(s.a, pose((0.17, -0.03, 0.02), 82, 0.60, 0.46, 36, 5.6)),
              (china, pose((0.15, -0.03, 0.02), 83.5, 0.60, 0.52, 36, 5.6)),
              (s.last, pose((0.0, -0.050, 0.0), 90, 0.64, 1.04, 36, 5.6))])
    then, everyone = s.beats[0].text.split(" · ")
    words.say(cam, s.a, s.text, [china - 6, china], hide=s.b, cut=True, follow=True, y=0.415, **INK)
    words.say(cam, s.a, then, europe - 6, hide=s.b, cut=True, follow=True, x=-0.49, y=0.325, **INK)
    words.say(cam, s.a, everyone, rest - 4, hide=s.b, cut=True, follow=True, x=0.31, y=0.325, **INK)

    c2 = seq.shot_cam(scene, t, pose((-0.17, 0.005, 0.0), 96, 0.48, 0.66, 36, 5.6),
                      pose((-0.19, 0.005, 0.0), 92, 0.42, 0.58, 36, 5.6))
    words.say(c2, t.a, t.text, [W("U.S.", t.a), usa], hide=t.b, cut=True, follow=True, y=0.40, **INK)
    words.check(scene)


# ============================================================================= a_storage: shot 112


def flip_calendar(cam, f_in, f0, f1, text, x=0.61, y=0.12, h=0.30, depth=6.0, lens=35):
    """A white desk calendar that rides with the camera: `text` is "20 MONTHS": the pages 1 .. 20 flip over its top
    between f0 and f1. h: its height as a fraction of the frame's. Unit inside: 1 = its height."""
    import bpy
    import e2f
    last, unit = text.split(" ")
    n = int(last)
    fh = depth * seq.SENSOR_H / lens
    col = e2f.collection("calendar")
    root = e2f.empty("cal_root", col=col)
    root.parent = cam.rig.cam
    root.location = (x * fh, y * fh, -depth)
    root.rotation_euler = (math.radians(-4), math.radians(-9), 0)
    root.scale = (h * fh,) * 3
    lit = 0.30
    paper = e2f.mat_plain("cal_paper", (0.80, 0.79, 0.75), rough=0.8, emission=lit)
    board = e2f.mat_plain("cal_board", (0.030, 0.040, 0.060), rough=0.6, emission=0.1)
    ink = seq.flat_mat("cal_ink", (0.012, 0.014, 0.020))
    wire = e2f.mat_plain("cal_wire", (0.55, 0.56, 0.58), rough=0.3, emission=0.1)
    w = 1.06

    def part(name, size, at, mat, parent, bevel=0.0):
        o = e2f.box(name, size, (0, 0, 0), col, mat, bevel=bevel)
        o.parent, o.location = parent, at
        return o

    def letters(name, body, size, at, parent):
        o = e2f.text(name, body, size, (0, 0, 0), 0.0, col, ink, extrude=0.0005)
        o.data.bevel_depth = 0.0
        o.data.align_y = "CENTER"
        o.parent, o.location, o.rotation_euler = parent, at, (0, 0, 0)
        return o
    part("cal_board", (w + 0.06, 1.0, 0.03), (0, 0, -0.030), board, root, 0.01)
    part("cal_foot", (w, 0.25, 0.004), (0, -0.345, 0.0), paper, root)
    letters("cal_unit", unit, 0.29, (0, -0.345, 0.004), root)
    top = 0.44
    for k in range(9):
        part(f"cal_ring{k}", (0.016, 0.07, 0.05), (-0.44 + k * 0.11, top + 0.01, 0.0), wire, root, 0.006)
    ph = 0.64
    for i in range(1, n + 1):
        hinge = e2f.empty(f"cal_page{i}", col=col)
        hinge.parent, hinge.location = root, (0, top, (n - i) * 0.0026 + 0.002)
        part(f"cal_sheet{i}", (w, ph, 0.0006), (0, -ph / 2, 0), paper, hinge)
        letters(f"cal_no{i}", str(i), 0.66, (0, -ph / 2 - 0.01, 0.0008), hinge)
        if i < n:
            f = f0 + (f1 - f0) * (i - 1) / (n - 2)
            seq.keys(hinge, "rotation_euler", [(round(f) - 1, 0.0), (round(f) + 5, math.radians(184))], index=0)
            seq.cut_off(hinge, round(f) + 6)             # behind the board by then
    for o in root.children_recursive:
        o.visible_shadow = False
        o.visible_glossy = o.visible_diffuse = False
    seq.appear(root, f_in)
    return root


def scene_a_storage(scene):
    import airport as AP
    s = S(112)
    AP.build_airport("STORAGE", scene)
    low, far = AP.view_pose("STORAGE", "low"), AP.view_pose("STORAGE", "drift")

    def mix(u, **kw):
        q = {k: low[k] + (far[k] - low[k]) * u for k in ("az", "dist", "height", "lens")}
        q["target"] = tuple(a + (b - a) * u for a, b in zip(low["target"], far["target"]))
        return dict(q, fstop=None, **kw)
    cam = seq.Cam(scene, "cam_112", lens=low["lens"], clip=AP.CLIP)
    cam.cut(s.a)
    cam.drift(s.a, s.last, mix(0.06), mix(0.52))
    flip_calendar(cam, s.beats[0].f, W("stayed", s.beats[0].f) + 6, W("months", s.beats[0].f) - 2, s.beats[0].text, lens=low["lens"])
    words.say(cam, s.a, s.text, [W("three", s.a), W("sat", s.a)], hide=s.b, cut=True, follow=True, edge=0.05, y=0.40)
    words.check(scene)


# ============================================================================= a_findings: shots 113-115


FORM_W, ROW, HEAD = 0.47, 0.060, 0.066


def findings_form(D, heading, items):
    """maxdocs' FINDINGS form with taller rows, so that a long finding takes two lines at a readable size (its own
    layout prints "CHECKING LEFT TO THE MAKER", not the timeline's line, which shrinks to 33 px there).
    Returns {"rows": [(text objects, icon empty)], "at": [world point of each row's middle]}."""
    import maxdocs as md
    from desk_props import P as Prop, emp, mat, slab, T_SHEET
    from papers import T, rule, measure, wrap
    p = Prop(root=emp("a_find"))
    r, z = p.root, T_SHEET
    h = HEAD + ROW * len(items) + 0.008
    slab("a_find_sheet", FORM_W, h, T_SHEET, mat("paper"), r)
    x0, x1, top = -FORM_W / 2 + 0.018, FORM_W / 2 - 0.014, h / 2
    T(r, heading, 0.0270, x0, top - 0.042, z, align="LEFT", spacing=1.05, max_w=x1 - x0)
    rule(r, x0, x1, top - 0.053, z, 0.0022)
    rows, at = [], []
    size, tx = 0.0265, x0 + 0.106
    for i, body in enumerate(items):
        y = top - HEAD - ROW * (i + 0.5)
        T(r, f"{i + 1}.", 0.0185, x0, y - 0.0066, z, align="LEFT")
        rule(r, tx, x1, y - ROW / 2 + 0.002, z, 0.0006, mat("ink_light"))
        icon = emp(f"a_find_icon{i}", r, (x0 + 0.062, y, 0))
        (md._ladder, md._wedges, md._stamp_icon, md._cap_icon)[i](icon, z)
        icon.scale = (0.88,) * 3 if i == 2 else (1, 1, 1)          # the stamp between its plates is the widest
        room = x1 - tx
        lines = [body] if measure(body, size) <= room else wrap(body, size, room)
        lead = size * 1.0
        ts = [T(r, ln, size, tx, y + (len(lines) - 1) * lead / 2 - k * lead - size * 0.26, z, mat("ink_blue"), align="LEFT")
              for k, ln in enumerate(lines)]
        rows.append((ts, icon))
        at.append((0.0, -0.11 + y, D["top"]))
    md._lay(p, D, 0.0, -0.11, 0.0)
    return {"rows": rows, "at": at}


def write_row(F, i, f0, f1):
    """Row i: its pictogram grows in, then its words are written from left to right, line after line."""
    texts, icon = F["rows"][i]
    seq.appear(icon, f0, 9)
    step = (f1 - f0) / len(texts)
    for k, t in enumerate(texts):
        m = seq.add_reveal(seq.own_material(t, f"row{i}_{k}"), coord="OBJECT", axis="X", soft=0.004, start=-0.01)
        a = round(f0 + k * step)
        seq.val_keys(m, "reveal", [(a, -0.01), (round(a + step), max(v[0] for v in t.bound_box) + 0.01)], linear=True)


def shade(D, at, size, lift=0.35):
    """An unseen card between the window light and the point `at`: what stands there is in shadow."""
    import bpy
    import desk
    import e2f
    from mathutils import Vector
    to = (Vector(desk.DAYLIGHT_AT) - Vector(at)).normalized()
    o = e2f.box("shade", (size[0], size[1], 0.002), (0, 0, 0), D["col"], e2f.mat_plain("shade", (0.02, 0.02, 0.02)), bevel=0)
    o.location = Vector(at) + to * lift
    o.rotation_euler = to.to_track_quat("Z", "Y").to_euler()
    for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission"):
        setattr(o, a, False)
    bpy.context.view_layer.update()
    return o


def scene_a_findings(scene):
    import desk
    import maxdocs as md
    import maxtable_parts as mp
    s1, s2, s3 = S(113), S(114), S(115)
    D = desk.build_desk(None, dressing="back", calendar=False, planner=False, mug_at=md.MUG, **dict(md.LIGHT, lamp=0.0))     # the lamp would throw the shade's edge sharply over the page
    F = findings_form(D, s1.text, [s1.beats[0].text, s2.text, s2.beats[0].text, s3.text])
    import desk_props as dp
    pen = md._lay(dp.pen("a_pen"), D, 0.262, -0.10, 80)
    top = D["top"]
    cap_at = (0.268, -0.246, top)
    cap = mp.cap(D["col"], cap_at, 0.135, -24, None, "a_cap")
    gobo = shade(D, (cap_at[0] + 0.05, cap_at[1], top + 0.03), (0.26, 0.26))
    seq.only([gobo, cap, pen.root], s3.a, s3.b)         # in 113 and 114 the frame edge would cut them

    write_row(F, 0, W("hazard", s1.a) - 4, W("low", s1.a) + 2)
    write_row(F, 1, W("design", s2.a) - 2, W("paperwork", s2.a) + 8)
    write_row(F, 2, W("regulator", s2.a) - 3, W("checking", s2.a))
    write_row(F, 3, W("pilots", s3.a) - 3, W("dark", s3.a) + 4)

    def at(row, x=0.0, dy=0.0):
        p = F["at"][row]
        return (x, p[1] + dy, top)
    P1 = pose(at(0, -0.004, -0.012), 92, 0.36, 0.78, 60, 5.6)
    seq.shot_cam(scene, s1, P1, nudge(P1, push=0.05, orbit=-3))
    c2 = seq.Cam(scene, "cam_114", lens=60, fstop=5.6).cut(s2.a)
    beat = s2.beats[0].f
    A, B = pose(at(1, -0.006, -0.006), 95, 0.42, 0.74, 60, 5.6), pose(at(2, -0.006, -0.012), 91.5, 0.40, 0.73, 60, 5.6)
    c2.path([(s2.a, A), (beat - 14, nudge(A, push=0.03, orbit=-1.5)), (beat + 34, B), (s2.last, nudge(B, push=0.03, orbit=-1.5))])
    P3 = pose(at(3, 0.030, -0.016), 85, 0.42, 0.70, 55, 5.6)
    seq.shot_cam(scene, s3, P3, nudge(P3, push=0.045, orbit=3))
    words.check(scene)


# ============================================================================= a_org: shot 116


def scene_a_org(scene):
    import maxbits
    s = S(116)
    B = maxbits.build_bits("ORG", scene)
    fired = W("fired", s.a)
    maxbits.key_top(B, fired - 2, 0.0)
    maxbits.key_top(B, fired + 14, 1.0)
    P = maxbits.view_pose("ORG", "org")
    P = nudge(P, push=0.16, pan=(0, 0, 0.045))
    cam = seq.shot_cam(scene, s, nudge(P, orbit=6), nudge(P, push=0.09, orbit=-3))
    words.say(cam, s.a, s.text, [W("CEO", s.a), fired - 4], hide=s.b, cut=True, follow=True, y=0.33, **INK)
    words.check(scene)


SCENES = [
    seq.Scene("a_ground", (110, 111), scene_a_ground, "TABLE"),
    seq.Scene("a_storage", (112,), scene_a_storage, "AIRPORT"),
    seq.Scene("a_findings", (113, 114, 115), scene_a_findings, "DESK"),
    seq.Scene("a_org", (116,), scene_a_org, "TABLE"),
]

if __name__ == "__main__":
    seq.parts_main(9)
