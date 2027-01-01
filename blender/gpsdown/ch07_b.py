"""GPS Down (video 17, photoreal remake), chapter 7 "Days 3 and 4: what doesn't break", part b: shots 124-131.

Frames here are chapter-local (0 = the chapter's first video frame; see seq.py). Eight scenes, one .blend each:
  b_ticker     BENCH, the empty trading floor, the LED wall flowing                   shot 124
  b_slip       DESK, the trade slip gets its time stamp                               shot 125
  b_rackclock  BENCH, the atomic clock slides into the rack and glows                 shot 126 (showpiece)
  b_cover      DESK, the report cover, the quote card slides over it                  shot 127
  b_rule       DESK, the limit struck out and loosened, the bell untouched            shot 128
  b_split      DESK, letter and clock, then the free antenna puck: ONE camera         shot 129
  b_day4       PORT, taller stacks, the line of ships offshore: ONE rising move       shot 130 (showpiece)
  b_factory    BENCH, the parts bin runs empty, the arm stops, DAY 1; the hold        shot 131 (showpiece)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch07.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch07 --stills --scene b_factory --jobs 1

On-screen words are the timeline's `text` fields. Shot 127's are printed (gold tag, cover, card); the others are hud.words.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402
from seq import look, pose  # noqa: E402

CH = seq.chapter(7)
S = CH.shot
W = CH.W

DESK_AT = -0.11                 # the papers' middle line on the desk (y)


# ============================================================================= helpers


def desk_pose(x, y, width, elev=60.0, az=90.0, lens=55, fstop=8.0, dz=0.0):
    """A pose that shows `width` meters of the desk at (x, y), seen from `elev` degrees above it."""
    import desk
    d, e = width * lens / 36.0, math.radians(elev)
    return pose((x, y, desk.DESK_Z + dz), az, d * math.cos(e), d * math.sin(e), lens=lens, fstop=fstop)


def desk_cam(scene, s, pts):
    """One camera for a desk shot. Two poses: a steady drift; more: an eased path."""
    cam = seq.Cam(scene, f"cam_{s.n}", lens=55, fstop=8.0, clip=(0.03, 60.0), shift=-0.045).cut(s.a)
    if len(pts) == 2:
        return cam.drift(pts[0][0], pts[1][0], pts[0][1], pts[1][1])
    return cam.path(pts)


def bare_desk(mug_at=(-0.42, 0.14)):
    import desk
    return desk.build_desk(None, dressing="back", calendar=False, planner=False, shelf=False, mug_at=mug_at, daylight=170.0, lamp=1.5)


# ============================================================================= b_ticker: shot 124


def scene_b_ticker(scene):
    import boards
    import hud
    s = S(124)
    boards.room_world(scene, "TICKER")
    T = boards.build_ticker()
    boards.key_ticker(T, s.a, s.b, speed=1.3, start=40.0)
    cam = seq.shot_cam(scene, s, look((-2.6, -6.2, 2.75), (0.1, 9.0, 3.25), 31), look((-1.3, -4.6, 2.65), (0.0, 9.0, 3.35), 31), clip=(0.05, 80.0))
    hud.words(cam, s.a, s.text, W("stock", s.a), hide=s.b, cut=True, edge=0.05)
    hud.check(scene)


# ============================================================================= b_slip: shot 125


def scene_b_slip(scene):
    import e2f
    import forecast as fc
    import gpscharts as gc
    import hud
    s = S(125)
    p = gc.build_gpscharts("TRADE", bare_desk())
    slip = next(v for v in p.values() if isinstance(v, dict) and "stamp" in v and "frame" in v)
    fc.set_shown(slip["frame"], True)                    # the empty red box is printed; only the digits are stamped in
    e2f.key_socket(slip["stamp"][1], W("stamp", s.a) - 2, -0.35)      # (at 0 the set's wipe already shows two digits)
    e2f.key_socket(slip["stamp"][1], W("second", s.a) - 6, 1.0)
    cam = desk_cam(scene, s, [(s.a, desk_pose(0.0, -0.068, 0.56, 62, 97)), (s.last, desk_pose(0.0, -0.070, 0.49, 64, 90))])
    hud.words(cam, s.last, s.text, W("every", s.a), hide=s.b, cut=True, ink=True, edge=0.05, width=0.62)      # two lines at full size
    hud.check(scene)


# ============================================================================= b_rackclock: shot 126


def scene_b_rackclock(scene):
    import clocks
    import clocks_parts as cp
    import hud
    s = S(126)
    C = clocks.build_clocks("SLIDE")
    K = C["racks"]
    home = W("atomic", s.a)
    cp.slide_in(K, s.a - 4, home)
    cp.key_glow(K["module"], [(home - 3, 0.0), (home + 9, 1.0)])
    cp.blink(K, s.a, s.b)
    cam = seq.Cam(scene, "cam_126", lens=42, fstop=8.0).cut(s.a)
    cam.path([(s.a, pose((0.0, -0.16, 1.34), 122, 1.75, 0.20, lens=42, fstop=8.0)), (s.last, pose((0.0, 0.0, 1.35), 103, 1.22, 0.06, lens=42, fstop=8.0))])
    hud.words(cam, s.last, s.text, W("bought", s.a), hide=s.b, cut=True, edge=0.05, follow=True, near=0.5)
    hud.check(scene)


# ============================================================================= b_cover: shot 127


def scene_b_cover(scene):
    """The report cover again; the card with the finding slides over its lower half, a gold REAL tag lies on it."""
    import forecast as fc
    import gpspapers as gp
    s = S(127)
    z = bare_desk((-0.36, 0.10))["top"] + 0.0004
    real, year, line = s.text.split(" · ")
    cv = gp.cover(("REPORT", year)).at(-0.045, -0.105, z, -3)
    fc.tag(f"{real} · {year}", gold=True, w=0.178, h=0.048, size=0.0305, name="real_tag").at(0.160, -0.008, z, -4)
    card = fc.quote_card("\u201c" + line.strip('"\u201c\u201d') + "\u201d", w=0.37, h=0.141, size=0.0262, name="finding").at(0.015, -0.169, z + cv["top"] + 0.0003, 1.5)
    seq.slide(card.root, W("agreed", s.a) - 12, W("agreed", s.a) + 6, (0.52, -0.02, 0.0))
    gp.key_highlight(card, W("trading", s.a), W("on", s.a) + 4)
    desk_cam(scene, s, [(s.a, desk_pose(0.010, -0.112, 0.52, 62, 94)), (s.last, desk_pose(0.014, -0.112, 0.475, 65, 89))])


# ============================================================================= b_rule: shot 128


def scene_b_rule(scene):
    import gpspapers as gp
    import hud
    s = S(128)
    z = bare_desk((-0.40, 0.14))["top"] + 0.0004
    page = gp.rule_page().at(-0.050, -0.142, z, 1.5)
    gp.bell().at(0.150, -0.120, z)
    f0 = W("relax", s.a)
    gp.key_cross(page, f0, W("before", s.a) + 6)
    cam = desk_cam(scene, s, [(s.a, desk_pose(0.035, -0.080, 0.62, 56, 97)), (s.last, desk_pose(0.028, -0.070, 0.56, 58, 88))])
    hud.words(cam, s.last, s.text, f0, hide=s.b, cut=True, ink=True, edge=0.05, width=0.62)
    hud.check(scene)


# ============================================================================= b_split: shot 129


def scene_b_split(scene):
    """Left: the letter, and the clock it made them buy. On the beat the one camera drifts right to the free antenna."""
    import bmesh
    import clocks
    import clocks_parts as cp
    import gpscharts as gc
    import gpspapers as gp
    import hud
    s, beat = S(129), S(129).beats[0]
    D = bare_desk((-0.52, 0.12))
    z = D["top"] + 0.0004
    lx, px = -0.20, 0.34
    gp.letter().at(lx, -0.115, z, -2)
    ck = cp.build_atomic("bought", D["col"], clocks.materials(), (lx + 0.058, -0.190, z + 0.0006), 5)
    ck["root"].scale = (0.31, 0.16, 0.31)                # a small desk unit: the lab instrument, shrunk and shallower
    for o in ck["root"].children_recursive:              # without its long lead, which would end on the paper
        if o.type != "MESH":
            continue
        lead = {i for i, m in enumerate(o.data.materials) if m and m.name.startswith("cable")}
        if lead:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in lead], context="FACES")
            bm.to_mesh(o.data)
            bm.free()
    seq.slide(ck["root"], W("went", s.a), W("bought", s.a) + 4, (0.36, -0.01, 0.0))
    gc.puck_free().at(px, -0.125, z, 0)
    cam = desk_cam(scene, s, [
        (s.a, desk_pose(lx + 0.02, -0.080, 0.57, 56, 96)),
        (beat.f - 2, desk_pose(lx + 0.02, -0.082, 0.52, 47, 90)),
        (W("free", beat.f) - 6, desk_pose(px + 0.045, -0.122, 0.52, 48, 91)),
        (s.last, desk_pose(px + 0.055, -0.128, 0.46, 45, 86)),
    ])
    hud.words(cam, beat.f - 2, s.text, W("told", s.a), hide=beat.f + 2, ink=True, edge=0.05, follow=True)
    hud.words(cam, s.last, beat.text, W("free", beat.f), hide=s.b, cut=True, ink=True, edge=0.05, follow=True)
    hud.check(scene)


# ============================================================================= b_day4: shot 130


def scene_b_day4(scene):
    """Up from the tall stacks until the line of waiting ships shows beyond the cranes."""
    import hud
    import port as PT
    s = S(130)
    P = PT.build_port("DAY4", scene=scene)
    PT.set_lamp(P, None, "amber")
    PT.run_cranes(P, s.a, s.b, 0.5)
    PT.run_trucks(P, s.a, s.b, 0.8)
    PT.run_gantries(P, s.a, s.b, 0.6)
    cam = seq.Cam(scene, "cam_130", lens=30, clip=PT.CLIP).cut(s.a)
    cam.path([(s.a, look((-190, 262, 62), (60, -60, 26), 30)), (s.last, look((-235, 330, 150), (95, -250, 52), 30))])
    hud.daybar(cam, scene, s.a, s.b, 4, tag="SCENARIO", edge=0.05)
    hud.words(cam, s.last, s.text, [s.a, s.a, W("slow", s.a)], hide=s.b, cut=True, bar="SCENARIO", edge=0.05, follow=True)
    hud.check(scene)


# ============================================================================= b_factory: shot 131


def scene_b_factory(scene):
    """One move: close on the bin while the last parts go, back to the whole line for DAY 1, then a slow drift (hold)."""
    import boards
    import hud
    s = S(131)
    boards.room_world(scene, "FACTORY")
    F = boards.build_factory(day=1, picks=4)
    cycle = 38
    out = W("out", s.a)
    K = boards.key_line(F, out - round(3.29 * cycle), cycle)      # the last part leaves the bin on "out"
    print("LINE", K)
    cam = seq.Cam(scene, "cam_131", lens=40, fstop=4.0, clip=(0.05, 80.0)).cut(s.a)
    cam.path([
        (s.a, pose((0.42, 0.55, 1.50), 103, 3.25, 0.60, lens=40, fstop=4.0)),
        (out, pose((0.46, 0.55, 1.50), 97, 2.85, 0.66, lens=40, fstop=4.0)),
        (K["stop"] + 6, pose((0.52, 0.60, 1.60), 90, 4.10, 0.52, lens=38, fstop=5.6)),
        (s.last, pose((0.52, 0.60, 1.60), 86, 3.82, 0.48, lens=38, fstop=5.6)),
    ])
    hud.words(cam, s.last, s.text, [W("british", s.a), W("study", s.a), W("just-in-time", s.a)], hide=s.b, cut=True, edge=0.06, follow=True, tagline=True, align="LEFT", x=-0.32)
    hud.check(scene)


SCENES = [
    seq.Scene("b_ticker", (124,), scene_b_ticker, "BENCH"),
    seq.Scene("b_slip", (125,), scene_b_slip, "DESK"),
    seq.Scene("b_rackclock", (126,), scene_b_rackclock, "BENCH"),
    seq.Scene("b_cover", (127,), scene_b_cover, "DESK"),
    seq.Scene("b_rule", (128,), scene_b_rule, "DESK"),
    seq.Scene("b_split", (129,), scene_b_split, "DESK"),
    seq.Scene("b_day4", (130,), scene_b_day4, "PORT"),
    seq.Scene("b_factory", (131,), scene_b_factory, "BENCH"),
]

if __name__ == "__main__":
    seq.parts_main(7)
