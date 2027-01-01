"""GPS Down (video 17, photoreal remake), chapter 10 "Five fixes", part a: shots 155-164 (chapter-local frames 0-1076).

Frames here are chapter-local (0 = the chapter's first video frame; see seq.py). Nine scenes, one .blend each:
  a_fixes      DESK, the checklist THE FIXES with five empty boxes                          shot 155
  a_check      TABLE, the upload line: the CHECK gate comes down onto the belt (156);
               it catches an amber card, holds it, then lets a good one through (158)       shots 156, 158 (showpiece)
  a_recommend  DESK, the 2016 review page, the recommendation is highlighted                shot 157
  a_old        STATION, the control room with the old equipment, the tape reels turning     shot 159
  a_binder     DESK, the binder is stamped CANCELED, the cost counter runs and stops        shot 160
  a_four       BENCH, the receiver with four antennas: one input lit, then all four         shot 161
  a_pins       TABLE, four position pins on the city: three agree, the fourth is crossed    shot 162
  a_five       TABLE, the phone and its five bars; the camera moves on to a small
               equipment cabinet with one bar of five lit (both built here)                 shot 163
  a_swap       BENCH, the crystal board leaves the tray, the clock module comes in          shot 164

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch10.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch10 --stills --scene a_check --jobs 1

On-screen words are the timeline's `text` fields. Shot 157's are printed on the page, with a gold REAL tag; all others
are hud.words: dark ink in the bright rooms, warm white in the control room and on the bench.
Sounds that hang on frames (src/gpsdown/sfxCues.ts): the click "Check holds it" is at 158's start + 40 (the gate's
verdict here); the thump of shot 160 is 60 frames before its end (the counter stops there).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(10)
S = CH.shot
W = CH.W


# ============================================================================= helpers


def desk_pose(x, y, width, elev=66.0, az=90.0, dz=0.0, low=0.055, lens=55, fstop=5.0):
    """A pose over the desk that shows `width` meters across; (x, y) rides `low` of the frame's height above the middle."""
    import desk
    d, e = width * lens / 36.0, math.radians(elev)
    ty = y - low * width * 0.5625 / math.sin(e)
    return pose((x, ty, desk.DESK_Z + dz), az, d * math.cos(e), d * math.sin(e), lens=lens, fstop=fstop)


# ============================================================================= a_fixes: shot 155


def scene_a_fixes(scene):
    import gpspapers as gp
    import hud
    s = S(155)
    gp.OPTS["FIXES"]["mug_at"] = (-0.335, 0.045)         # the words need the space over the card
    gp.build_gpspapers(None, "FIXES")
    cam = seq.shot_cam(scene, s, desk_pose(0.012, -0.11, 0.66, 62, 95, low=-0.030), desk_pose(0.006, -0.11, 0.585, 67, 89, low=-0.035))
    hud.words(cam, s.a, s.text, W("none", s.a) - 4, hide=s.b, cut=True, ink=True, edge=0.05, y=0.40)
    hud.check(scene)


# ============================================================================= a_check: shots 156, 158 (showpiece)


def scene_a_check(scene):
    import e2f
    import flow
    import hud
    import table
    table.build_table(**flow.ROOM)
    M = flow.machine(e2f.collection("flow"), check=True)
    s6, s8 = S(156), S(158)
    flow.run(M, s6.a, s8.last, rate=0.25)
    flow.set_box_lamp(M, "green")

    # ---- 156: the gate comes down over the belt and seats as "check" is said; the first card is tested and goes on
    g = M["gate"]["root"]
    z, land = g.location.z, W("check", s6.a) + 3
    seq.keys(g, "location", [(s6.a - 4, z + 0.36), (land - 5, z + 0.016), (land, z)], index=2)
    flow.check_pass(M, 0, s6.a + 24, ride=26, look=12, leave=24)

    # ---- 158: the amber card arrives, is compared and held (the click is at +40); it goes back; the good one passes
    verdict = s8.a + 40
    flow.check_hold(M, 1, verdict - 56, ride=32, look=24)
    flow.send_back(M, 1, s8.a + 52, dur=11)
    flow.check_pass(M, 2, s8.a + 63, ride=15, look=7, leave=17)

    x, y, _ = flow.FLOW_AT
    cam = seq.Cam(scene, "cam_156", lens=50, fstop=4.0).cut(s6.a)
    cam.path([
        (s6.a, pose((x + 0.02, y, 0.205), 116, 1.42, 0.40, lens=50, fstop=4.0)),
        (s6.last, pose((x + 0.17, y, 0.215), 93, 1.24, 0.25, lens=50, fstop=4.0)),
    ])
    hud.words(cam, s6.a, s6.text, [s6.a + 2, W("check", s6.a)], hide=s6.b, cut=True, ink=True, edge=0.05, y=0.415)

    cam = seq.Cam(scene, "cam_158", lens=50, fstop=4.0).cut(s8.a)
    cam.path([
        (s8.a, pose((x + 0.150, y, 0.188), 108, 1.08, 0.21, lens=50, fstop=4.0)),
        (verdict + 6, pose((x + 0.175, y, 0.184), 97, 0.99, 0.18, lens=50, fstop=4.0)),
        (s8.last, pose((x + 0.265, y, 0.214), 84, 1.14, 0.22, lens=50, fstop=4.0)),
    ])
    hud.words(cam, s8.a, s8.text, W("test", s8.a) + 2, hide=s8.b, cut=True, ink=True, edge=0.05, y=0.415)
    hud.check(scene)


# ============================================================================= a_recommend: shot 157


def scene_a_recommend(scene):
    import forecast as fc
    import gpspapers as gp
    s = S(157)
    real, when, what = s.text.split(" · ")
    parts = gp.build_gpspapers(None, "PAGE", sentence=what, heading=when, source=" ")
    pg = parts["page"]
    for o in list(pg.root.children_recursive):
        if o.type == "FONT" and o.data.body == when:
            o.location.x += 0.062                       # room for the gold tag in front of it
            o.data.size *= 1.12
    # the first lines of gray text go, and the heading comes down to the sentence: everything fits one close view
    down = 0.042
    for o in list(pg.root.children_recursive):
        if o.type == "FONT" and o.data.body in (when, " ") or o.name.startswith(("rule", "gp_clip")):
            o.location.y -= down
            if o.name.startswith("gp_clip"):
                o.location.x += 0.036
        elif o.name.startswith("body"):
            drop = seq.split_mesh(o, lambda c: c.y > 0.0555, "body_cut")
            drop.hide_render = drop.hide_viewport = True
    tag = fc.tag(real, gold=True, w=0.060, h=0.024, size=0.0140, name="real_157")
    tag.root.parent = pg.root
    tag.root.location = (-0.062, 0.1165 - down, 0.0012)
    gp.key_highlight(pg, W("recommendation", s.a) - 4, W("after", s.a) + 10)
    seq.shot_cam(scene, s, desk_pose(0.004, -0.066, 0.236, 70, 95, low=0.075), desk_pose(0.0, -0.066, 0.209, 75, 89, low=0.075))


# ============================================================================= a_old: shot 159


def scene_a_old(scene):
    import hud
    import opsroom as ops
    s = S(159)
    R = ops.build_opsroom("OLD")
    ops.settings(scene)
    ops.spin_reels(R, s.a, s.last)
    cam = seq.shot_cam(scene, s, pose((-3.75, 5.0, 1.52), 50, 3.3, 0.18, lens=32, fstop=5.6), pose((-3.0, 4.8, 1.60), 60, 4.5, 0.32, lens=32, fstop=5.6))
    hud.words(cam, s.a, s.text, W("ground", s.a) - 4, hide=s.b, cut=True, edge=0.05, x=-0.28)
    hud.check(scene)


# ============================================================================= a_binder: shot 160


def scene_a_binder(scene):
    import gpspapers as gp
    import hud
    s = S(160)
    parts = gp.build_gpspapers(None, "BINDER")
    stamp, stop = W("2026", s.a) + 20, s.b - 60          # the narration pause; the thump in the sound track
    gp.key_canceled(parts["binder"], stamp)
    gp.set_count(parts["counter"], 0.0)
    gp.key_count(parts["counter"], W("after", s.a) - 8, stop, 0.0, 6.27)
    cam = seq.Cam(scene, "cam_160", lens=55, fstop=8.0).cut(s.a)
    cam.path([
        (s.a, desk_pose(0.078, -0.080, 0.76, 56, 97, dz=0.03, fstop=8.0)),
        (stamp + 10, desk_pose(0.078, -0.085, 0.73, 54, 92, dz=0.03, fstop=8.0)),
        (s.last, desk_pose(0.080, -0.095, 0.69, 49, 88, dz=0.03, fstop=8.0)),
    ])
    hud.words(cam, s.a, s.text, [s.a + 4, W("april", s.a), W("canceled", s.a), W("six", s.a)], hide=s.b, cut=True, ink=True, edge=0.05,
              tagline=True, x=-0.155, align="LEFT", y=0.40)
    hud.check(scene)


# ============================================================================= a_four: shot 161


def scene_a_four(scene):
    import hud
    import racks
    import racks_parts as rp
    s = S(161)
    R = racks.build_racks("FOUR")
    racks.settings(scene)
    on = [s.a - 10, W("trust", s.a) - 4, W("one", s.a) - 4, W("voice", s.a)]
    for k, f in enumerate(on):
        rp.input_key(R["recv"], k, [(f, 0.0), (f + 7, 1.0)])
    cam = seq.shot_cam(scene, s, pose((0, -0.06, 1.125), 98, 1.88, 0.27, lens=45, fstop=4.0), pose((0, -0.08, 1.115), 76, 1.64, 0.34, lens=45, fstop=4.0))
    hud.words(cam, s.a, s.text, [s.a + 2, W("don't", s.a)], hide=s.b, cut=True, edge=0.05, y=0.415)
    hud.check(scene)


# ============================================================================= a_pins: shot 162


def scene_a_pins(scene):
    import e2f
    import hud
    import phone
    import table
    s = S(162)
    table.build_table(**phone.ROOM)
    C = phone.city(e2f.collection("phone"), sats=False)
    phone.pins(C)
    phone.set_dim(C, 0.6)
    first = W("receiver", s.a)
    for k, i in enumerate((1, 2, 3, 0)):                 # the three that agree, then the liar
        f = first + 9 * k
        phone.set_pin(C, i, 1.0, f)
        phone.set_pin(C, i, 0.0, f + 14)
    f = W("notice", s.a)
    phone.set_agree(C, 0.0, f - 6)
    phone.set_agree(C, 1.0, f + 12)
    f = W("them", s.a)
    phone.set_cross(C, 0.0, f)
    phone.set_cross(C, 1.0, f + 16)
    phone.set_pin_on(C, 0, 1.0, f + 12)
    phone.set_pin_on(C, 0, 0.0, f + 22)
    cam = seq.shot_cam(scene, s, pose((0.075, -0.120, 0.075), 106, 0.84, 0.46, lens=50, fstop=4.0), pose((0.085, -0.115, 0.075), 90, 0.72, 0.42, lens=50, fstop=4.0))
    head, tail = s.text.split(": ")
    hud.words(cam, s.a, [head + ":", tail], [W("four", s.a) - 2, W("notice", s.a) + 8], hide=s.b, cut=True, ink=True, edge=0.05, y=0.40)
    hud.check(scene)


# ============================================================================= a_five: shot 163


def five_bars(col, name, at, lit, cap=1.0):
    """Five rising bars of colored acrylic on a walnut foot; `lit` = the colors. Returns the bars' materials (Value "lit")."""
    import phone_parts as pp
    import table_models as tm
    root = tm.root_at(name, at, 0.0, col, None)
    pp.bx(name + "_foot", (0.158, 0.040, 0.012), (0, 0, 0.006), col, pp.walnut(), root, 0.002)
    pp.bx(name + "_trim", (0.150, 0.033, 0.002), (0, 0, 0.013), col, pp.brass(), root, 0.0006)
    mats = []
    for i in range(5):
        h = 0.040 + 0.0215 * i
        m = pp.mat_screen(f"{name}_m{i}", lit[i], gray=True, strength=cap)
        pp.bx(f"{name}_b{i}", (0.021, 0.021, h), ((i - 2) * 0.0285, 0, 0.014 + h / 2), col, m, root, 0.0022)
        mats.append(m)
    return mats


def cabinet_model(col, at, yaw):
    """A small painted equipment cabinet: door, louvers, handle, one lamp, one antenna on the roof."""
    import e2f
    import phone_parts as pp
    import table_models as tm
    paint = tm.mat_enamel("eq_paint", (0.30, 0.33, 0.34), rough=0.42, coat=0.15)
    door = tm.mat_enamel("eq_door", (0.36, 0.39, 0.40), rough=0.40, coat=0.15)
    dark = e2f.mat_plain("eq_dark", (0.012, 0.013, 0.015), rough=0.6)
    r = tm.root_at("eqcab", at, yaw, col, None)
    w, d, h = 0.112, 0.076, 0.150
    pp.bx("eq_plinth", (w + 0.006, d + 0.006, 0.012), (0, 0, 0.006), col, dark, r, 0.0015)
    pp.bx("eq_body", (w, d, h), (0, 0, 0.012 + h / 2), col, paint, r, 0.0025)
    pp.bx("eq_roof", (w + 0.010, d + 0.012, 0.006), (0, -0.001, 0.015 + h), col, paint, r, 0.002)
    pp.bx("eq_gap", (w - 0.010, 0.0010, h - 0.012), (0, -d / 2 - 0.0002, 0.012 + h / 2), col, dark, r, 0)
    pp.bx("eq_door", (w - 0.013, 0.0030, h - 0.015), (0, -d / 2 - 0.0015, 0.012 + h / 2), col, door, r, 0.0010)
    for row, z0 in (("lo", 0.030), ("hi", 0.122)):
        for k in range(5):
            pp.bx(f"eq_louver_{row}{k}", (0.062, 0.0022, 0.0022), (0, -d / 2 - 0.0034, z0 + k * 0.0052), col, dark, r, 0.0004)
    pp.bx("eq_handle", (0.0055, 0.0060, 0.026), (0.039, -d / 2 - 0.0055, 0.088), col, pp.brass(), r, 0.0012)
    pp.bx("eq_window", (0.040, 0.0016, 0.020), (-0.012, -d / 2 - 0.0034, 0.092), col, dark, r, 0.0008)
    lamp = pp.mat_glow("eq_lamp_m", (0.012, 0.80, 0.075), 3.0)
    tm.cyl("eq_mast", 0.0022, 0.018 + h, 0.034 + h, col, pp.brass(), parent=r, seg=20)
    tm.cyl("eq_puck", 0.0125, 0.034 + h, 0.040 + h, col, e2f.mat_plain("eq_white", (0.80, 0.80, 0.78), rough=0.35), parent=r, seg=40, r1=0.0085)
    o = tm.rod("eq_lamp", (-0.012, -d / 2 - 0.0036, 0.092), (-0.012, -d / 2 - 0.0062, 0.092), 0.0036, col, lamp, r, 24)
    return r, o


def scene_a_five(scene):
    import e2f
    import hud
    import phone
    import phone_parts as pp
    import table
    s = S(163)
    turn = s.beats[0].f
    table.build_table(**phone.ROOM)
    col = e2f.collection("phone")
    Q = phone.phone(col, loc=(-0.335, -0.185, 0), pose="stand", yaw=6)
    phone.set_screen(Q, 1.0)
    phone.set_halo(Q, 8.0)
    big = five_bars(col, "bars_phone", (-0.185, -0.170, 0), pp.COLORS)
    f0, f1 = W("phone", s.a), W("five", s.a)
    for i in range(5):
        f = round(f0 + (f1 - f0) * i / 4)
        for m in (big[i], Q["bars"][i]):
            seq.val_keys(m, "lit", [(f - 2, 0.0), (f + 5, 1.0)])
    cabinet_model(col, (0.180, -0.165, 0), 8)
    one = five_bars(col, "bars_cab", (0.335, -0.170, 0), pp.COLORS)
    for i, m in enumerate(one):
        seq.val_keys(m, "lit", [(s.a, 0.0)])
    f = W("critical", turn)
    seq.val_keys(one[0], "lit", [(f, 0.0), (f + 8, 1.0)])

    cam = seq.Cam(scene, "cam_163", lens=50, fstop=5.6).cut(s.a)
    A = pose((-0.248, -0.175, 0.105), 99, 0.72, 0.17, lens=50, fstop=5.6)
    B = pose((0.262, -0.170, 0.110), 94, 0.72, 0.18, lens=50, fstop=5.6)
    cam.path([(s.a, A), (turn - 6, seq.nudge(A, push=0.06, orbit=-5)), (turn + 26, B), (s.last, seq.nudge(B, push=0.07, orbit=-8))])
    hud.words(cam, s.a, s.text, W("phone", s.a) - 2, hide=turn + 2, ink=True, edge=0.05, y=0.40, follow=True)
    hud.words(cam, turn + 26, s.beats[0].text, W("critical", turn) - 4, hide=s.b, cut=True, ink=True, edge=0.05, y=0.40)
    hud.check(scene)


# ============================================================================= a_swap: shot 164


def scene_a_swap(scene):
    import clocks
    import clocks_parts as cp
    import hud
    s = S(164)
    C = clocks.build_clocks("CABINET")
    clocks.settings(scene)
    clocks.key_dim(C, [(s.a, 1.6)])                      # the green board is dark at the room's own level
    cp.swap(C["cabinet"], s.a + 4, W("clock", s.a) + 2)
    T = clocks.TOP
    cam = seq.shot_cam(scene, s, pose((0.030, -0.16, T + 0.165), 84, 0.60, 0.47, lens=42, fstop=11.0), pose((0.042, -0.18, T + 0.150), 74, 0.36, 0.33, lens=42, fstop=11.0))
    hud.words(cam, s.a, s.text, [s.a + 2, W("buy", s.a)], hide=s.b, cut=True, edge=0.05, y=0.415)
    hud.check(scene)


SCENES = [
    seq.Scene("a_fixes", (155,), scene_a_fixes, "DESK"),
    seq.Scene("a_check", (156, 158), scene_a_check, "TABLE"),
    seq.Scene("a_recommend", (157,), scene_a_recommend, "DESK"),
    seq.Scene("a_old", (159,), scene_a_old, "STATION"),
    seq.Scene("a_binder", (160,), scene_a_binder, "DESK"),
    seq.Scene("a_four", (161,), scene_a_four, "BENCH"),
    seq.Scene("a_pins", (162,), scene_a_pins, "TABLE"),
    seq.Scene("a_five", (163,), scene_a_five, "TABLE"),
    seq.Scene("a_swap", (164,), scene_a_swap, "BENCH"),
]

if __name__ == "__main__":
    seq.parts_main(10)
