"""Solar Superstorm (video 16, photoreal remake), chapter 10 "The storm that missed, 2012": shots 109-113, video
frames 15777-16699 (923 frames).

Frames here are chapter-local (0 = video frame 15777; see seq.py). Two scenes, one .blend each:
  tab_orrery   TABLE, the brass orrery                                              shots 109-112 (showpiece)
                 109  from above: the Earth is cranked along its ring to July 23, 2012; an enamel plate, the date drawn out from under it
                 110  the wedge of light leaves the Sun and crosses the ring; the Earth is a third of the ring away
                 111  the spacecraft takes the light, its lamp flares
                 112  the quote card on a brass stand; the orrery is turned back a week, the Earth is in the path
  desk_dial    DESK, the probability dial and a card with the estimate              shot 113

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/ch10.py -- --list
  bash blender/solarstorm/slot.sh bash blender/solarstorm/previs.sh ch10 --stills --scene tab_orrery --jobs 1

On-screen words are the timeline's `text` fields; " · " starts a new line. Shot 109's are on an enamel plate lying
beside the orrery, 112's on a standing card, 113's on a paper card; 110's and 111's are crisp dark-ink labels.
The cloud is always keyed through track.orrery_cloud. Shot 111 shows the arrival again from close up, so the front
starts short of the ring there.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
from seq import pose  # noqa: E402

CH = seq.chapter(10)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def words(text, *lines):
    """Break one on-screen text into lines without changing it."""
    assert " ".join(lines) == text.replace(" · ", " "), (text, lines)
    return list(lines)


def ink():
    return bpy.data.materials.get("ink_label") or e2f.mat_plain("ink_label", (0.018, 0.020, 0.028), rough=0.8)


def ride_focus(cam, texts, a, b, at):
    """Labels made with follow=True for frame `at` keep their place in the picture; this also keeps them in focus
    while the camera travels: their distance follows the focus distance (every 3 frames, a..b)."""
    def dist(f):
        m, _ = cam.view(f)
        return (cam.rig.pivot.matrix_world.translation - m.translation).length
    d0 = dist(at)
    hold = e2f.empty(texts[0].name + "_hold", (0, 0, 0))
    hold.parent = cam.rig.cam
    for o in texts:
        o.parent = hold
    seq.keys(hold, "scale", [(f, (dist(f) / d0,) * 3) for f in list(range(a, b, 3)) + [b]], linear=True)


def wipe_on(obj, a, b, suffix, soft=0.003):
    """Print a line of ink from left to right in frames a..b (a wipe along the object's own X)."""
    bpy.context.view_layer.update()
    xs = [v[0] for v in obj.bound_box]
    mat = seq.add_reveal(seq.own_material(obj, suffix), "OBJECT", soft=soft)
    x0, x1 = min(xs) - soft, max(xs) + 2 * soft
    seq.val_keys(mat, "reveal", [(a - 1, x0), (a, x0), (b, x1)], linear=True)


def table_cam(scene, shot, pts, lens=50, fstop=4.0):
    cam = seq.Cam(scene, f"cam_{shot.n}", lens=lens, fstop=fstop, clip=(0.02, 60.0)).cut(shot.a)
    return cam.path(pts)


# ============================================================================= tab_orrery: shots 109-112


def date_plate(col, lines, at, a, b, w=0.37, h=0.092):
    """Two brass-edged enamel plates, one line each: REAL in gold on top; the date in warm white lies under it and is
    drawn out toward the viewer in frames a..b. Returns the root."""
    import table_models as tm
    import track
    r = tm.root_at("date_plate", at, 0.0, col, None)
    gold = e2f.mat_plain("plate_gold", (0.86, 0.50, 0.07), rough=0.6, emission=0.10)
    white = e2f.mat_plain("plate_white", (0.86, 0.82, 0.70), rough=0.6, emission=0.15)

    def one(name, body, size, mat, z, wide):
        e = tm.root_at(name, (0, 0, z), 0.0, col, r)
        track.bx(name + "_brass", (wide, h, 0.0060), (0, 0, 0.0030), col, track.brass(), e, 0.0012)
        track.bx(name + "_enamel", (wide - 0.010, h - 0.010, 0.0006), (0, 0, 0.0061), col, track.midnight(), e, 0.0002)
        tm.label(name + "_text", body, size, (0, 0, 0.0066), col, mat, e, pitch=0.0)
        return e
    one("dp_real", lines[0], 0.070, gold, 0.0078, w)
    d = one("dp_date", lines[1], 0.066, white, 0.0, w - 0.004)
    seq.keys(d, "location", [(a, (0, 0, 0)), (b, (0, -h - 0.001, 0))])
    return r


def quote_stand(col, text, rows, at, turn, lean=12.0, w=0.40, h=0.352, size=0.0515):
    """The quote on a stiff card standing in a slotted brass foot (forecast.py's card and inks, larger letters set
    in `rows`). Its root is at table height; it faces -Y turned by `turn` degrees. Returns (foot, line objects, card)."""
    import desk_props as dp
    import forecast as fc
    import table_models as tm
    import track
    dp.use_collection(col)
    body, source = text.split(" · ")
    rows = words(body, *rows)
    rows[0], rows[-1] = fc.LQ + rows[0].lstrip('"'), rows[-1].rstrip('"') + fc.RQ
    q = fc.sheet("baker", w, h, "card", fc.T_CARD)
    y, lines = h / 2 - 0.054, []
    for ln in rows:
        lines.append(fc.T(q.root, ln, size, 0.0, y, fc.T_CARD, max_w=w - 0.030))
        y -= size * 1.26
    fc.rule(q.root, -0.04, 0.04, -h / 2 + 0.066, fc.T_CARD, 0.0012)
    fc.T(q.root, source, 0.0325, 0.0, -h / 2 + 0.029, fc.T_CARD, max_w=w - 0.030)
    foot = tm.root_at("quote_foot", at, turn, col, None)
    track.bx("qf_base", (w * 0.55, 0.060, 0.012), (0, 0, 0.006), col, track.walnut(), foot, 0.002)
    track.bx("qf_lip", (w * 0.52, 0.004, 0.010), (0, -0.008, 0.016), col, track.brass(), foot, 0.0008)
    track.bx("qf_back", (w * 0.30, 0.003, 0.075), (0, 0.012, 0.047), col, track.brass(), foot, 0.0008, rot=(-lean, 0, 0))
    q.root.parent = foot
    q.root.rotation_euler = (rad(90 - lean), 0, 0)
    c = h / 2
    q.root.location = (0, c * math.sin(rad(lean)), 0.012 + c * math.cos(rad(lean)))
    return foot, lines, q


def scene_tab_orrery(scene):
    import forecast as fc
    import track
    s9, s10, s11, s12 = S(109), S(110), S(111), S(112)
    col = track._room(key_aim=(0, -0.1, 0.05), back=("jars", "cup", "rolls"))
    O = track.orrery(col)
    ox, oy, _ = track.ORRERY_AT

    # ---- the clockwork: cranked up to July 23 in 109, turned back a week in 112
    f_date = W("23rd")
    turn0, turn1 = W("happened"), W("Earth", W("happened")) - 2
    for f, d in ((s9.a, -16.0), (f_date, 0.0), (turn0, 0.0)):
        track.orrery_days(O, d, f)
        track.orrery_direction(O, 360.0 * d / 25.4, f)
    track.orrery_rewind(O, 7, turn1)

    # ---- the cloud
    launch, cross = W("left"), W("orbit")
    for f, reach, glow in (
            (s9.a, 0.17, 0.0), (launch - 6, 0.17, 0.0), (launch, 0.19, 1.0), (cross, 1.0, 1.0), (s10.last, 1.16, 1.0),
            (s11.a, 0.66, 1.0), (W("took"), 0.93, 1.0), (W("hit") - 2, 0.955, 1.0), (W("hit") + 5, 1.03, 0.62), (W("hit") + 12, 1.10, 0.32), (s11.last, 1.16, 0.20),
            (s12.a, 1.16, 1.0), (turn0 - 4, 1.16, 1.0), (turn0 + 18, 0.80, 1.0), (turn1 - 8, 0.80, 1.0), (turn1 + 22, 1.14, 0.75), (s12.last, 1.20, 0.65)):
        track.orrery_cloud(O, reach, glow, f)
    for f, v in ((s9.a, 0.0), (launch - 10, 0.0), (launch - 1, 1.0), (launch + 26, 0.25), (s10.last, 0.0)):
        track.set_sun(O["sun"], flash=v, frame=f)

    # ---- the spacecraft's lamp: it flares when the front arrives, then beats while it measures
    hit, meas = W("hit"), W("measured")
    lamp = bpy.data.objects["orrery_craft_lamp"]
    li = bpy.data.lights.new("craft_flash", "POINT")          # added here: the flash lights the craft's near side
    li.color, li.shadow_soft_size = (1.0, 0.86, 0.66), 0.004
    flash = e2f.link(bpy.data.objects.new("craft_flash", li), col)
    flash.parent = O["craft"]["root"]
    flash.location = (0.030, 0.012, 0.026)
    for f, v in ((s9.a, 0.35), (hit + 3, 0.35), (hit + 7, 2.0), (meas - 4, 0.5), (meas + 1, 1.8), (meas + 8, 0.5), (meas + 14, 1.8), (s11.last, 0.6)):
        track.set_craft(O["craft"], v, f)
        k = max(0.0, (v - 0.6) / 1.4)
        seq.keys(lamp, "scale", [(f, (1.0 + 1.3 * k,) * 3)])
        seq.keys(li, "energy", [(f, 0.16 * k + (0.012 if f > hit + 3 else 0.0))])

    # ---- 109: from above
    real, date = s9.text.split(" · ")
    plate = date_plate(col, (real, date), (-0.462, -0.010, 0.0), W("July") - 6, W("2012"))
    seq.only([plate], 0, s10.a)
    table_cam(scene, s9, [
        (s9.a, pose((-0.190, -0.165, 0.03), 88, 0.34, 1.38, lens=50, fstop=5.6)),
        (s9.last, pose((-0.190, -0.165, 0.03), 94, 0.80, 1.06, lens=50, fstop=5.6)),
    ])

    # ---- 110: the wedge crosses the ring, then on to the Earth's side
    f_miss = s10.beats[0].f
    cam = table_cam(scene, s10, [
        (s10.a, pose((-0.01, oy - 0.02, 0.060), 72, 0.80, 0.40, lens=50, fstop=4.0)),
        (cross, pose((0.0, oy - 0.05, 0.055), 88, 0.92, 0.55, lens=50, fstop=4.0)),
        (s10.last, pose((-0.035, oy - 0.05, 0.055), 107, 0.86, 0.50, lens=50, fstop=4.0)),
    ])
    a = seq.labels(cam, s10.a, s10.text, W("least"), hide=f_miss - 2, y=0.385, size=0.090, near=0.0, mat=ink(), follow=True, edge=0.05, name="strong")
    ride_focus(cam, a, s10.a, s10.last, s10.a)
    b = seq.labels(cam, s10.last, s10.beats[0].text, f_miss, hide=s11.a, cut=True, y=0.385, size=0.096, near=0.0, mat=ink(), follow=True, edge=0.05, name="miss")
    ride_focus(cam, b, s10.a, s10.last, s10.last)

    # ---- 111: the spacecraft
    cx, cy, cz = track.orbit_at(track.EARTH_DEG + track.CRAFT_AHEAD)
    cam = table_cam(scene, s11, [
        (s11.a, pose((cx - 0.030, cy, cz - 0.012), 40, 0.46, 0.20, lens=50, fstop=5.6)),
        (s11.last, pose((cx - 0.015, cy, cz + 0.012), 62, 0.315, 0.13, lens=50, fstop=5.6)),
    ])
    a = seq.labels(cam, s11.last, words(s11.text, "A NASA SPACECRAFT", "MEASURED IT"), [W("spacecraft"), meas], hide=s12.a, cut=True,
                   x=0.38, y=0.395, size=0.090, small=1.0, near=0.0, mat=ink(), follow=True, edge=0.05, name="nasa")
    ride_focus(cam, a, s11.a, s11.last, s11.last)

    # ---- 112: the quote, the week turned back
    foot, lines, q = quote_stand(col, s12.text, ['"ONE WEEK EARLIER,', "EARTH WOULD HAVE", "BEEN IN THE", 'LINE OF FIRE"'], (0.445, -0.030, 0.0), 6.0)
    mark = fc.highlight(q, lines[-1])            # the last words get the marker as they are read
    seq.only([foot], s12.a, None)
    mark.animation_data_clear()
    fc.key_wipe(mark, W("line"), W("fire") + 6)
    table_cam(scene, s12, [
        (s12.a, pose((0.330, -0.060, 0.160), 80, 0.98, 0.28, lens=50, fstop=5.6)),
        (turn0 - 14, pose((0.180, -0.090, 0.132), 88, 1.18, 0.48, lens=50, fstop=5.6)),
        (s12.last, pose((0.180, -0.090, 0.138), 95, 1.15, 0.50, lens=50, fstop=5.6)),
    ])


# ============================================================================= desk_dial: shot 113


def scene_desk_dial(scene):
    import desk
    import forecast as fc
    s = S(113)
    bt = s.beats[0]
    z = desk.build_desk(None, dressing="back", calendar=False, planner=False)["top"]
    dial = fc.prob_dial().at(-0.140, -0.110, z + 0.0004, 0)
    one, two = W("one", s.a), W("twelve", s.a)
    # the band: a sliver at 1 % as "one" is said, then it opens to 12 %
    for f, hi in ((s.a, 0.0), (one - 8, 0.0), (one + 4, 1.35), (W("to", one), 1.35), (two + 12, 12.0)):
        fc.shade(dial, 0.0 if hi == 0.0 else 1.0, hi, f)
    for i, fl in enumerate(dial["flags"]):
        paper = next(o for o in fl.children if o.name.startswith("odds_paper"))
        paper.rotation_euler.x = rad(28)         # leaned back: this camera looks down at the dial
        paper.scale = (1.25,) * 3
        paper.location.x *= 0.7
        paper.location.z = 0.068                 # clear of the tip of its pole
        fc.key_drop(fl, bt.f + 2 + 8 * i, height=0.10, dur=10)
    # the estimate, then its second line, on a card beside the dial
    head = words(s.text, "ESTIMATES:", "ABOUT 1% TO 12%", "PER DECADE")
    c = fc.card([(head[0], 1.14), (head[1], 1.10), (head[2], 1.06), (bt.text, 1.0, "ink_red")], w=0.268, h=0.215, size=0.0305, name="est")
    for o in c["bands"]:                     # no marker on this card (slide() would show them)
        bpy.data.objects.remove(o)
    c.at(0.124, -0.106, z + 0.0004, -2)
    cues = [None, (W("about") - 2, two + 14), (W("per", two), W("decade", two) + 10), (W("neither"), W("zero"))]
    assert len(c["lines"]) == 4, [t.data.body for t in c["lines"]]
    for i, (t, cue) in enumerate(zip(c["lines"], cues)):
        if cue:                                  # the heading is printed from the first frame
            wipe_on(t, *cue, f"est{i}")
    cam = seq.Cam(scene, "cam_113", lens=55, fstop=8.0, clip=(0.03, 60.0)).cut(s.a)

    def dp_pose(x, y, width, elev, az):
        d = width * 55 / 36.0
        return pose((x, y, z + 0.01), az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=55, fstop=8.0)
    cam.path([
        (s.a, dp_pose(-0.012, -0.150, 0.590, 71, 98)),
        (s.last, dp_pose(-0.014, -0.146, 0.572, 76, 87)),
    ])


SCENES = [
    seq.Scene("tab_orrery", (109, 110, 111, 112), scene_tab_orrery, "TABLE"),
    seq.Scene("desk_dial", (113,), scene_desk_dial, "DESK"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
