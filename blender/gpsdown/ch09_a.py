"""GPS Down (video 17, photoreal remake), chapter 9 "What a week costs": shots 148-154, video frames 19213-20479.

Frames here are chapter-local (0 = video frame 19213; see seq.py). Five scenes, one .blend each:
  a_invoice   DESK, one camera: the blank invoice, line 1 fills in (planting line), the glass reads the fine print
                                                                                              shots 148, 149, 150
  a_invoice2  DESK, line 2 writes on beside a small map of Britain, the figure on its beat     shot 151
  a_shares    TABLE, road, container crane and light bar (tablebits' models, without plates)   shot 152
  a_invoice3  DESK, line 3 (ours), the pencil writes the amount                                shot 153
  a_dusk      PORT at dusk, the ships waiting offshore, two lines of words                     shot 154

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch09.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch09 --stills --scene a_invoice --jobs 1

The invoice is built here (gpscharts' helpers, but not its invoice()): larger type, and every printed string is the
timeline's own, so nothing has to be repeated in mid-air letters. "THE BILL", "THE FINE PRINT", the share labels
and the closing two lines are hud.words.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
import hud  # noqa: E402
from seq import pose  # noqa: E402

seq.fix_path()

CH = seq.chapter(9)
S = CH.shot
W = CH.W
rad = math.radians

AT = -0.11          # the paper's middle on the desk (y)
PW, PH = 0.300, 0.360
L, R = -PW / 2 + 0.018, PW / 2 - 0.018
INK = (0.010, 0.009, 0.010)
GREEN_INK = (0.012, 0.13, 0.030)
SMALL_Y = (-0.127, -0.144, -0.161)


def parts_of(text):
    return text.split(" \u00b7 ")


# ============================================================================= the invoice


def _tag(gc, parent, text, color, ink, x, y, z, name, size=0.0145):
    """A colored tag with its word; returns (empty, its right edge)."""
    e = gc.emp(name, parent, (x, y, z + 0.0002))
    w = gc.fc.measure(text, size) + 0.010
    gc._rect(e, 0, -0.0054, w, 0.0158, 0.0, color)
    gc.T(e, text, size, 0.005, -0.0001, 0.00002, ink, align="LEFT")
    return e, x + w


def invoice(gc):
    """The invoice, blank. p["line"][0..2] = {"show": [objects], "reveal": [sockets]} in writing order."""
    fc, T, mat = gc.fc, gc.T, gc.mat
    p = fc.sheet("invoice", PW, PH, "paper", 0.0004)
    z = p["top"]
    root = p.root

    def wr(body, size, x, y, color=INK, align="LEFT", font="bold", max_w=None, rough=0.85):
        t = gc.write_text(root, body, size, x, y, z, color, rough, align, font, max_w, reveal=0.0)
        fc.set_shown(t[0], False)
        return t

    T(root, "INVOICE", 0.0100, L, 0.158, z, mat("ink_gray"), align="LEFT")
    T(root, "ONE WEEK WITHOUT GPS", 0.0225, L, 0.133, z, mat("ink"), align="LEFT", font="serif", max_w=R - L)
    fc.rule(root, L, R, 0.122, z, 0.0016)
    for y in (0.029, -0.029):
        fc.rule(root, L, R, y, z, 0.0006, mat("ink_gray"))
    fc.rule(root, L, R, -0.113, z, 0.0016)

    # line 1: the American estimate
    real, est, amount = parts_of(S(149).text)
    up = S(149).beats[0].text
    cut = up.index(" IN ")
    t1, x = _tag(gc, root, real, gc.gold(), mat("ink"), L, 0.102, z, "tag1")
    a = wr(est, 0.0185, x + 0.008, 0.102, max_w=R - x - 0.008)
    b = wr(amount, 0.0200, L, 0.076, font="serif", max_w=R - L - 0.010)
    bpy.context.view_layer.update()
    end = b[0].location.x + max(v[0] for v in b[0].bound_box) * b[0].scale.x
    star = T(root, "*", 0.0200, end + 0.0135, 0.079, z, gc.red())
    c = wr(up[:cut], 0.0175, L + 0.022, 0.056, GREEN_INK, max_w=R - L - 0.022)
    d = wr(up[cut + 1:], 0.0175, L + 0.022, 0.039, GREEN_INK, max_w=R - L - 0.022)
    seed = gc.emp("seedling", root, (L + 0.008, 0.038, z + 0.0002))
    g = gc.green()
    gc.Ink().seg((0.0, 0.0), (0.0, 0.017), 0.0017).build("seed_stem", g, seed, 0.0)
    for k, (cx, cy, ang) in enumerate(((-0.0058, 0.0188, -28), (0.0062, 0.0215, 30))):
        ca, sa = math.cos(rad(ang)), math.sin(rad(ang))
        pts = [(0.0068 * math.cos(t), 0.0033 * math.sin(t)) for t in [2 * math.pi * i / 20 for i in range(20)]]
        _flat(f"seed_leaf{k}", [(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in pts], g, seed, 0.00003 * (k + 1))
    gc.Ink().seg((-0.008, 0.0), (0.008, 0.0), 0.0016).build("seed_soil", mat("ink_gray"), seed, 0.00001)

    # line 2: the British one
    real2, est2, days = parts_of(S(151).text)
    fig = S(151).beats[0].text
    t2, x = _tag(gc, root, real2, gc.gold(), mat("ink"), L, 0.008, z, "tag2")
    e = wr(est2, 0.0185, x + 0.008, 0.008, max_w=R - x - 0.008)
    f = wr(days, 0.0180, L, -0.017)
    h = wr(fig, 0.0230, R, -0.018, align="RIGHT", font="serif", max_w=R - L - (f[0]["x1"] - f[0]["x0"]) - 0.014)

    # line 3: ours
    scen, ours = parts_of(S(153).text)
    amt, guess = parts_of(S(153).beats[0].text)
    t3, x = _tag(gc, root, scen, gc.blue(), gc.white_ink(), L, -0.050, z, "tag3")
    i3 = wr(ours, 0.0185, x + 0.008, -0.050, max_w=R - x - 0.008)
    arcs = gc.emp("arcs", root, (L + 0.010, -0.077, z + 0.0002))
    for i in range(5):
        m = gc.gray() if i == 0 else gc.gold()
        px = i * 0.0200
        gc.Ink().circle(px, -0.004, 0.0082, 0.0017, 16, 25, 155).build(f"arc{i}", m, arcs, 0.0)
        gc._rect(arcs, px - 0.0026, 0.0054, px + 0.0026, 0.0106, 0.00002, m)
    pencil_ink = (0.050, 0.050, 0.062)
    j = wr(amt, 0.0260, R, -0.079, pencil_ink, "RIGHT", "italic", 0.130, 0.35)
    k = wr(guess, 0.0170, R, -0.102, pencil_ink, "RIGHT", "italic", 0.190, 0.35)
    pencil = gc._pencil("pencil")
    pencil.root.parent = root
    fc.set_shown(pencil.root, False)

    # the small print
    beats = S(150).beats
    smalls, stars = [], []
    for i, bt in enumerate(beats):
        stars.append(T(root, "*", 0.0095, L, SMALL_Y[i] - 0.0012, z, gc.red(), align="LEFT"))
        smalls.append(T(root, bt.text, 0.0085, L + 0.0085, SMALL_Y[i], z, mat("ink"), align="LEFT", max_w=0.200))
    small = stars + smalls
    fc.set_shown([star, seed, t1, t2, t3, arcs] + small, False)

    p["line"] = [
        {"show": [t1, star], "reveal": [a, b], "planting": [c, d], "seed": seed},
        {"show": [t2], "reveal": [e, f, h]},
        {"show": [t3, arcs], "reveal": [i3], "amount": j, "guess": k},
    ]
    p["small"], p["smalls"], p["pencil"] = small, smalls, pencil
    return p


def _flat(name, pts, m, parent, z):
    """A filled flat polygon in the parent's plane."""
    vs = [(x, y, z) for x, y in pts]
    tris = tessellate_polygon([[Vector(v) for v in vs]])
    me = bpy.data.meshes.new(name)
    fs = []
    for t in tris:
        a, b, c = (Vector(vs[i]) for i in t)
        fs.append(t if (b - a).cross(c - a).z > 0 else (t[0], t[2], t[1]))
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def filled(gc, p, n):
    """The first n lines are there already (with the small print)."""
    for i, ln in enumerate(p["line"][:n]):
        gc.fc.set_shown(ln["show"] + ([ln["seed"]] if "seed" in ln else []), True)
        for t in ln["reveal"] + ln.get("planting", []):
            gc.fc.set_shown(t[0], True)
            t[1].default_value = 1.0
    if n:
        gc.fc.set_shown(p["small"], True)


def write(gc, t, f0, f1):
    """Write a printed text on from left to right in frames f0..f1 (hidden before)."""
    gc.fc.key_show(t[0], f0)
    gc._key_reveal(t[1], f0, f1)


def inked(objs):
    """Dark ink with a pale rim for mid-air words in the bright rooms (hud.words(ink=True) leaves the first line of an
    untagged text in the bright letters)."""
    face = seq.flat_mat("ch09_ink", hud.INK, 1.0)
    pale = seq.flat_mat("lab_rim_pale", (0.86, 0.86, 0.84), 1.0)
    for t in objs:
        t.data.materials.clear()
        t.data.materials.append(face)
        for o in t.children:
            o.data.materials.clear()
            o.data.materials.append(pale)
    return objs


def britain_card(gc, root, x, y, z, turn):
    """A small card with the outline of the United Kingdom (data/gb.json), lying beside the invoice."""
    w, h = 0.088, 0.128
    e = gc.emp("gbcard", root, (x, y, z))
    e.rotation_euler = (0, 0, rad(turn))
    gc.slab("gbcard_board", w, h, 0.0007, gc.mat("ivory"), e)
    zz = 0.0009
    sea = gc._m("sea", (0.33, 0.50, 0.66))
    _flat("gbcard_sea", [(-w / 2 + 0.005, -h / 2 + 0.005), (w / 2 - 0.005, -h / 2 + 0.005), (w / 2 - 0.005, h / 2 - 0.005), (-w / 2 + 0.005, h / 2 - 0.005)], sea, e, zz)
    with open(os.path.join(HERE, "data", "gb.json")) as fh:
        data = json.load(fh)
    lon0, lon1, lat0, lat1 = -8.4, 2.0, 49.8, 59.0
    k = math.cos(rad(54.5))
    s = min((w - 0.014) / ((lon1 - lon0) * k), (h - 0.014) / (lat1 - lat0))

    def prj(ll):
        return ((ll[0] - (lon0 + lon1) / 2) * k * s, (ll[1] - (lat0 + lat1) / 2) * s)

    land = gc._m("gbland", (0.62, 0.36, 0.028), 0.6)
    other = gc._m("gbother", (0.46, 0.47, 0.45))
    n = 0
    for key, m, lift in (("other", other, 0.00008), ("gb", land, 0.00016)):
        for ring in data.get(key, []):
            if len(ring) < 8 or not all(lon0 < q[0] < lon1 and lat0 < q[1] < lat1 for q in ring):
                continue
            pts = []
            for q in ring:
                v = prj(q)
                if not pts or (v[0] - pts[-1][0]) ** 2 + (v[1] - pts[-1][1]) ** 2 > 0.00045 ** 2:
                    pts.append(v)
            if len(pts) > 2:
                _flat(f"gbcard_{key}{n}", pts, m, e, zz + lift + 0.000002 * (n % 20))
                n += 1
    return e


# ============================================================================= the desk


def desk_scene():
    import desk
    import gpscharts as gc
    seq.fix_path()
    D = desk.build_desk(None, dressing="back", mug_at=(-0.52, 0.16), calendar=False, planner=False, shelf=False)
    p = invoice(gc)
    p.at(0.0, AT, D["top"] + 0.0004, turn=0.8)
    return gc, D, p, D["top"]


def dpose(x, y, z, width, elev=64.0, az=90.0, fstop=8.0, lens=55):
    """A pose that shows `width` meters of the desk around (x, y) (y measured from the paper's middle)."""
    d = width * lens / 36.0
    return pose((x, AT + y, z), az, d * math.cos(rad(elev)), d * math.sin(rad(elev)), lens=lens, fstop=fstop)


def desk_cam(scene, name, at, fstop=8.0):
    return seq.Cam(scene, name, lens=55, fstop=fstop, clip=(0.03, 60.0), shift=-0.045).cut(at)


# ============================================================================= a_invoice: shots 148-150


def scene_a_invoice(scene):
    gc, D, p, z = desk_scene()
    fc = gc.fc
    s1, s2, s3 = S(148), S(149), S(150)
    b1, b2, b3 = (bt.f for bt in s3.beats)
    ln = p["line"][0]

    # line 1 writes on as the figure is said, the planting line on its beat
    billion = W("billion", s2.a)
    fc.key_show(ln["show"][0], s2.a + 10)
    write(gc, ln["reveal"][0], s2.a + 12, s2.a + 36)
    write(gc, ln["reveal"][1], billion - 18, billion + 16)
    fc.key_show(ln["show"][1], billion + 16)
    fc.key_show(p["small"], billion + 20)
    half = s2.beats[0].f
    fc.key_show(ln["seed"], half)
    seq.keys(ln["seed"], "scale", [(half, (0.05, 0.05, 1.0)), (half + 10, (1.15, 1.15, 1.0)), (half + 16, (1.0, 1.0, 1.0))])
    write(gc, ln["planting"][0], half + 4, half + 28)
    write(gc, ln["planting"][1], half + 28, half + 50)

    # the glass: in from the right, then along each line as it is read
    glass = gc.magnifier(radius=0.036, height=0.045)
    gz = z + 0.0008
    cam = desk_cam(scene, "cam_148", s1.a)
    cam.path([
        (s1.a, dpose(0.000, 0.090, z, 0.600, 64, 94)),
        (s1.last, dpose(0.000, 0.088, z, 0.505, 65, 92)),
        (s2.a + 34, dpose(0.000, 0.086, z, 0.412, 66, 90.5)),
        (s2.last - 4, dpose(0.000, 0.078, z, 0.386, 68, 88.5)),
        (b1 - 4, dpose(-0.008, -0.124, z, 0.286, 73, 90.5, fstop=20)),
        (b2 - 6, dpose(-0.002, -0.126, z, 0.278, 74, 90, fstop=20)),
        (s3.last, dpose(-0.008, -0.129, z, 0.262, 75, 88.5, fstop=20)),
    ])

    def over(f, px, py):
        """Where the glass stands so that the paper point (px, py) is under the middle of the lens at frame f."""
        m, _ = cam.view(f)
        c = m.translation
        k = 0.045 / max(0.1, c.z - z)
        t = rad(0.8)
        wx = px * math.cos(t) - py * math.sin(t)
        wy = AT + px * math.sin(t) + py * math.cos(t)
        return (wx + (c.x - wx) * k, wy + (c.y - wy) * k)

    def x_range(i):
        o = p["smalls"][i]
        bpy.context.view_layer.update()
        xs = [v[0] * o.scale.x for v in o.bound_box]
        return o.location.x + min(xs), o.location.x + max(xs)

    bars, path = [], []
    a0 = b1 - 30
    spans = [(b1, b1 + 84), (b2 - 4, b2 + 34), (b3 - 4, b3 + 56)]
    for i, (f0, f1) in enumerate(spans):
        xa, xb = x_range(i)
        path.append((f0, over(f0, xa + 0.018, SMALL_Y[i] + 0.002)))
        path.append((f1, over(f1, xb - 0.016, SMALL_Y[i] + 0.002)))
        bar = fc.band(p.root, xa - 0.0025, xb + 0.0025, SMALL_Y[i] - 0.0032, SMALL_Y[i] + 0.0082, p["top"] - 0.00005, fc.hl(), f"mark{i}")
        fc.hidden(bar)
        fc.key_show(bar, f0 - 2)
        seq.keys(bar, "scale", [(f0 - 2, (0.001, 1, 1)), (f0 + 26, (1, 1, 1))], linear=True)
        bars.append(bar)
    start = over(b1, p["smalls"][0].location.x + 0.34, -0.20)
    path = [(a0, start)] + path + [(s3.last, (path[-1][1][0] + 0.012, path[-1][1][1] - 0.004))]
    glass.at(start[0], start[1], gz)
    for f, (x, y) in path:
        gc.move_glass(glass, x, y, f)
    fc.set_shown(glass.root, False)
    fc.key_show(glass.root, a0)

    # five gray constellations beside the first line, a 30-day strip with its average beside the second
    xa, xb = x_range(0)
    x0 = max(xb, x_range(1)[1]) + 0.010
    arcs = gc.emp("fine_arcs", p.root, (x0, SMALL_Y[0] + 0.002, p["top"] + 0.0002))
    for i in range(5):
        px = i * (R - 0.012 - x0) / 4.6
        gc.Ink().circle(px + 0.004, -0.003, 0.0048, 0.0011, 16, 25, 155).build(f"farc{i}", gc.gray(), arcs, 0.0)
        gc._rect(arcs, px + 0.0024, 0.0030, px + 0.0056, 0.0062, 0.00002, gc.gray())
    strip = gc.emp("fine_days", p.root, (x0, SMALL_Y[1] - 0.001, p["top"] + 0.0002))
    step = (R - 0.008 - x0) / 30.0
    for i in range(30):
        h = 0.0026 + 0.0062 * abs(math.sin(i * 1.7) * 0.7 + math.sin(i * 0.53) * 0.3)
        gc._rect(strip, i * step, 0.0, i * step + step * 0.68, h, 0.0, gc.gray())
    avg = fc.band(strip, 0.0, 30 * step, 0.0048, 0.0060, 0.00012, gc.red(), "fine_avg")
    fc.set_shown([arcs, strip], False)
    fc.key_show(arcs, b1 + 56)
    fc.key_show(strip, b2 + 4)
    seq.keys(avg, "scale", [(b2 + 8, (0.001, 1, 1)), (b2 + 34, (1, 1, 1))])

    inked(hud.words(cam, s1.a + 3, s1.text, s1.a + 3, hide=s1.b, ink=True, edge=0.05, y=0.40, cap=0.066, cut=True))
    inked(hud.words(cam, b1, s3.text, W("print", s3.a), hide=s3.b, ink=True, edge=0.05, y=0.40, cap=0.052, follow=True, cut=True))
    hud.check(scene)


# ============================================================================= a_invoice2: shot 151


def scene_a_invoice2(scene):
    gc, D, p, z = desk_scene()
    fc = gc.fc
    s = S(151)
    ln = p["line"][1]
    filled(gc, p, 1)
    fc.key_show(ln["show"], s.a + 6)
    britain = W("Britain", s.a)
    write(gc, ln["reveal"][0], britain + 4, britain + 30)
    seven = W("seven", s.a)
    write(gc, ln["reveal"][1], seven - 2, seven + 16)
    beat = s.beats[0].f
    write(gc, ln["reveal"][2], beat + 2, beat + 40)
    card = britain_card(gc, p.root, -0.203, -0.002, -0.0001, -4.0)
    seq.slide(card, s.a - 8, s.a + 20, (-0.16, -0.01, 0.012))
    cam = desk_cam(scene, "cam_151", s.a)
    cam.path([
        (s.a, dpose(-0.068, 0.064, z, 0.505, 62, 95)),
        (s.a + 40, dpose(-0.055, 0.052, z, 0.452, 64, 92)),
        (s.last, dpose(-0.057, 0.045, z, 0.442, 67, 87)),
    ])


# ============================================================================= a_invoice3: shot 153


def scene_a_invoice3(scene):
    gc, D, p, z = desk_scene()
    fc = gc.fc
    s = S(153)
    ln = p["line"][2]
    filled(gc, p, 2)
    fc.key_show(ln["show"][0], s.a + 6)
    fc.key_show(ln["show"][1], W("milder", s.a) + 24)
    write(gc, ln["reveal"][0], W("Ours", s.a), W("milder", s.a) + 14)
    said = W("billions", s.a)
    guess = W("guessing", s.a)
    am, gu = ln["amount"], ln["guess"]
    a0, a1 = said - 8, said + 22
    g0, g1 = guess - 24, guess + 12
    write(gc, am, a0, a1)
    write(gc, gu, g0, g1)
    pen = p["pencil"].root
    zz = p["top"] + 0.0012

    def span(t):
        o = t[0]
        return o.location.x + o["x0"], o.location.x + o["x1"]

    ax0, ax1 = span(am)
    gx0, gx1 = span(gu)

    def at(f, x, y, lift=0.0):
        pen.location = (x, y, zz + lift)
        pen.keyframe_insert("location", frame=f)

    def scribble(f0, f1, x0, x1, y, amp):
        n = max(4, (f1 - f0) // 3)
        for k in range(n + 1):
            at(int(round(f0 + (f1 - f0) * k / n)), x0 + (x1 - x0) * k / n, y + (amp if k % 2 else -amp))

    fc.set_shown(pen, False)
    fc.key_show(pen, s.a + 40)
    at(s.a + 40, 0.245, -0.135, 0.050)
    at(a0 - 10, ax0 - 0.004, -0.076, 0.022)
    scribble(a0, a1, ax0, ax1, -0.078, 0.0050)
    at(a1 + 8, ax1 + 0.004, -0.079, 0.016)
    at(g0 - 6, gx0, -0.100, 0.010)
    scribble(g0, g1, gx0, gx1, -0.101, 0.0028)
    at(g1 + 14, 0.108, -0.120, 0.006)

    beat = s.beats[0].f
    cam = desk_cam(scene, "cam_153", s.a)
    cam.path([
        (s.a, dpose(0.000, -0.032, z, 0.480, 62, 86)),
        (beat, dpose(0.004, -0.062, z, 0.385, 65, 89.5)),
        (s.last, dpose(0.014, -0.072, z, 0.350, 67, 93)),
    ])


# ============================================================================= a_shares: shot 152


def scene_a_shares(scene):
    import tablebits as tb
    from table import build_table
    seq.fix_path()
    build_table(**tb.ROOM)
    col = e2f.collection("ch09_shares")
    s = S(152)
    xs = (-0.300, 0.0, 0.300)
    road = tb.road_model(col, (xs[0], -0.08, 0), 6, None, "road")
    crane = tb.crane_model(col, (xs[1], -0.08, 0), 6, None, "crane")
    bar = tb.light_bar(col, (xs[2], -0.08, 0), -4, None, "lightbar")
    c = scene.cycles
    c.transparent_max_bounces = max(16, c.transparent_max_bounces)

    cam = seq.Cam(scene, "cam_152", lens=50, fstop=16.0, clip=(0.02, 60.0)).cut(s.a)
    cam.path([
        (s.a, pose((-0.016, -0.08, 0.030), 95.5, 1.38, 0.40, lens=50, fstop=16.0)),
        (s.last, pose((0.010, -0.08, 0.036), 86.0, 1.27, 0.34, lens=50, fstop=16.0)),
    ])

    # the light bar flashes, the trolley carries its box out over the barge, the cars drive
    tb.key_flash(bar, s.a, s.last, period=12)
    tr = crane["trolley"]
    x0 = tr.location.x
    seq.keys(tr, "location", [(s.a, (x0 - 0.052, 0, 0)), (s.last, (x0 + 0.022, 0, 0))])
    bpy.context.view_layer.update()
    for o in [o for o in road["root"].children if o.name.startswith("road_car")]:
        i = int(o.name[len("road_car")])
        d = 0.034 if i < 2 else -0.034
        a = o.location.copy()
        seq.keys(o, "location", [(s.a, tuple(a - Vector((d / 2, 0, 0)))), (s.last, tuple(a + Vector((d / 2, 0, 0))))], linear=True)

    # each model gives a small hop as it is named
    said = [W("roads", s.a), W("ports", s.a), W("emergency", s.a)]
    for m, f in zip((road, crane, bar), said):
        r = m["root"]
        a = tuple(r.location)
        up = (a[0], a[1], a[2] + 0.022)
        seq.keys(r, "location", [(f - 3, a), (f + 5, up), (f + 16, a)])

    name1, name2, rest = parts_of(s.text)
    third, share = rest.split(": ")
    two = third.split(" ")
    for i, (lines, f) in enumerate(zip(([name1], [name2], [two[0], two[1] + ":"]), said)):
        mid = (s.a + s.last) // 2
        m, lens = cam.view(mid)
        v = m.inverted() @ Vector((xs[i], -0.08, 0.0))
        x = v.x / -v.z * lens / seq.SENSOR_H
        inked(hud.words(cam, f, lines, [f - 2] * len(lines), hide=s.b, ink=True, edge=0.05, x=x, y=-0.165, cap=0.046, gap=1.45, follow=True, cut=True,
                        near=0.36, name=f"share{i}"))
    inked(hud.words(cam, s.a + 20, share, W("Most", s.a) + 4, hide=s.b, ink=True, edge=0.05, y=0.405, cap=0.072, follow=True, cut=True, name="share_of"))
    hud.check(scene)


# ============================================================================= a_dusk: shot 154


def scene_a_dusk(scene):
    import port as PT
    seq.fix_path()
    s = S(154)
    Q = PT.build_port("DUSK", scene)
    seq.fix_path()
    PT.run_cranes(Q, s.a, s.last, 0.5)
    PT.run_trucks(Q, s.a, s.last, 0.5)
    PT.run_gantries(Q, s.a, s.last, 0.5)
    cam = seq.Cam(scene, "cam_154", lens=32, fstop=None, clip=PT.CLIP).cut(s.a)
    p = PT.view_pose("DUSK", "queue")
    cam.drift(s.a, s.last, seq.nudge(p, orbit=-4.0), seq.nudge(p, push=0.09, orbit=3.0, rise=-6.0))
    hud.words(cam, (s.a + s.last) // 2, s.text, [W("Not", s.a) + 4, W("very", s.a) - 4], edge=0.05, y=0.385, cap=0.064, gap=1.7, follow=True)
    hud.check(scene)


# =============================================================================

SCENES = [
    seq.Scene("a_invoice", (148, 149, 150), scene_a_invoice, "DESK"),
    seq.Scene("a_invoice2", (151,), scene_a_invoice2, "DESK"),
    seq.Scene("a_shares", (152,), scene_a_shares, "TABLE"),
    seq.Scene("a_invoice3", (153,), scene_a_invoice3, "DESK"),
    seq.Scene("a_dusk", (154,), scene_a_dusk, "PORT"),
]

if __name__ == "__main__":
    seq.parts_main(9)
