"""737 MAX (video 14, photoreal remake), set BENCH: the instruments (room, states, cameras and the API notes: maxbench.py)."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import seq
import e2f
import clocks_parts as cp
import engine_parts as ep
import words
from clocks_parts import Kit
from engine_parts import PI, Parts

seq.fix_path()
Y = (0, -1, 0)
X = (1, 0, 0)
RED, GOLD, GREEN = words.RED, words.GOLD, words.GREEN
STEP = 0.060                      # one full push (size 1.0) in meters across the recorder's paper
SPEED = 0.0012                    # meters of paper a frame


# ----------------------------------------------------------------------------- materials


def mark_mat(name, color, emit=0.30, rough=0.42):
    """A painted or inked part in a meaning color: the paint version plus a little of its own light, so the color holds in the dim room."""
    base = words._PAINT.get(tuple(color), color)
    return bpy.data.materials.get(name) or e2f.mat_plain(name, base, rough=rough, **{"Emission Color": e2f.rgba(*color), "Emission Strength": emit})


def mat_fabric(name, color):
    mat, nd, bsdf = e2f.material(name, Roughness=0.9, **{"Sheen Weight": 0.06, "Sheen Roughness": 0.4})
    co = e2f.object_coords(nd)
    n = nd.noise(900.0, 2.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.mix(n, e2f.rgba(*(c * 0.6 for c in color)), e2f.rgba(*(c * 1.3 for c in color))))
    nd.set(bsdf, "Normal", nd.bump(n, strength=0.35, distance=0.0006))
    return mat


def part_materials():
    em = {"Emission Color": e2f.rgba(1.0, 0.93, 0.80)}
    return {
        "shell": cp.mat_enamel("shell", (0.026, 0.031, 0.036), rough=0.46, grain=1500.0, bump=0.5),
        "platen": cp.mat_enamel("platen", (0.05, 0.053, 0.056), rough=0.38, bump=0.03),
        "brass_plate": cp.mat_brushed("brass_plate", (0.33, 0.215, 0.075), 0.40, "X", 1300.0),
        "paper_roll": e2f.mat_plain("paper_roll", (0.38, 0.36, 0.31), rough=0.85),
        "ink_dark": e2f.mat_plain("ink_dark", (0.010, 0.014, 0.030), rough=0.5),
        "mk_red": mark_mat("mk_red", RED),
        "mk_gold": mark_mat("mk_gold", GOLD),
        "mk_green": mark_mat("mk_green", GREEN),
        "white_mark": e2f.mat_plain("white_mark", (0.72, 0.69, 0.60), rough=0.5, **em, **{"Emission Strength": 0.25}),
        "seg_white": cp.mat_seg("seg_white", (1.0, 0.86, 0.66)),
        "navy": mat_fabric("navy", (0.012, 0.018, 0.048)),
        "band": mat_fabric("band", (0.008, 0.008, 0.010)),
        "patent": e2f.mat_plain("patent", (0.008, 0.008, 0.009), rough=0.16, **{"Coat Weight": 1.0, "Coat Roughness": 0.05}),
        "braid": cp.mat_brushed("braid", (0.66, 0.43, 0.13), 0.34, "Z", 2600.0),
        "tin": cp.mat_enamel("tin", (0.13, 0.25, 0.30), rough=0.24, grain=60.0, bump=0.05, coat=0.7),
        "tin_light": cp.mat_enamel("tin_light", (0.50, 0.50, 0.46), rough=0.24, grain=60.0, bump=0.05, coat=0.7),
        "tin_red": cp.mat_enamel("tin_red", (0.42, 0.022, 0.014), rough=0.24, grain=60.0, bump=0.05, coat=0.7),
        "card": e2f.mat_plain("card", (0.62, 0.59, 0.51), rough=0.75),
        "binder": cp.mat_enamel("binder", (0.016, 0.030, 0.060), rough=0.42, grain=700.0, bump=0.25),
        "checklist": mat_checklist(),
    }


def _lines(nd, c, cell, w):
    """1 on thin lines every `cell` meters of the coordinate c."""
    f = nd.math("FRACT", nd.math("ADD", nd.math("DIVIDE", c, cell), 0.5))
    return nd.math("LESS_THAN", nd.math("ABSOLUTE", nd.math("SUBTRACT", f, 0.5)), w / cell / 2)


def mat_chart(name, minor=0.005, major=0.025, half=None, color=(0.43, 0.41, 0.355), ink=(0.10, 0.30, 0.34), holes=True):
    """Chart paper: a fine printed grid; `half` = half the printed width (margins, sprocket holes). Value node "feed" shifts the print along X."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.82)
    sep = nd.new("ShaderNodeSeparateXYZ")
    co = e2f.object_coords(nd)
    nd.l.new(co, sep.inputs[0])
    x, y = nd.math("ADD", sep.outputs["X"], ep._value(nd, "feed", 0.0)), sep.outputs["Y"]
    a = nd.math("MAXIMUM", _lines(nd, x, minor, 0.00022), _lines(nd, y, minor, 0.00022))
    b = nd.math("MAXIMUM", _lines(nd, x, major, 0.00055), _lines(nd, y, major, 0.00055))
    g = nd.math("MAXIMUM", nd.math("MULTIPLY", a, 0.30), nd.math("MULTIPLY", b, 0.62))
    if half:
        inside = nd.math("LESS_THAN", nd.math("ABSOLUTE", y), half)
        g = nd.math("MULTIPLY", g, inside)
        mid = nd.math("MULTIPLY", nd.math("LESS_THAN", nd.math("ABSOLUTE", y), 0.0006), 0.9)
        g = nd.math("MAXIMUM", g, mid)
    n = nd.noise(30.0, 5.0, 0.6, co)
    col = nd.mix(nd.math("MULTIPLY", n, 0.25), e2f.rgba(*color), e2f.rgba(*(c * 0.80 for c in color)))
    col = nd.mix(g, col, e2f.rgba(*ink))
    if holes and half:
        hx = nd.math("MULTIPLY", nd.math("SUBTRACT", nd.math("FRACT", nd.math("DIVIDE", x, 0.0127)), 0.5), 0.0127)
        hy = nd.math("SUBTRACT", nd.math("ABSOLUTE", y), half + 0.0085)
        r2 = nd.math("ADD", nd.math("MULTIPLY", hx, hx), nd.math("MULTIPLY", hy, hy))
        col = nd.mix(nd.math("LESS_THAN", r2, 0.0021 ** 2), col, e2f.gray(0.012))
    nd.set(bsdf, "Base Color", col)
    nd.set(bsdf, "Normal", nd.bump(nd.noise(500.0, 3.0, 0.6, co), strength=0.05, distance=0.0002))
    return mat


def mat_ink(name, color, emit, pen=None, deck=None, xmin=None):
    """Ink that exists only to the left of the object `pen` (X > 0 in its space is see-through: not drawn yet) and right of xmin on `deck`.
    Without pen: a Value node "x" holds the limit in the mesh's own X."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.8, **{"Specular IOR Level": 0.08, "Base Color": e2f.rgba(*color[0]), "Emission Color": e2f.rgba(*color[1]), "Emission Strength": emit})
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["Object"], sep.inputs[0])
    if pen is not None:
        tc.object = pen
        hide = nd.math("GREATER_THAN", sep.outputs["X"], 0.0)
        t2 = nd.new("ShaderNodeTexCoord")
        t2.object = deck
        s2 = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(t2.outputs["Object"], s2.inputs[0])
        hide = nd.math("MAXIMUM", hide, nd.math("LESS_THAN", s2.outputs["X"], xmin))
    else:
        hide = nd.math("GREATER_THAN", sep.outputs["X"], ep._value(nd, "x", -10.0))
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(hide, mx.inputs[0])
    nd.l.new(bsdf.outputs[0], mx.inputs[1])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], ep._output(nd).inputs["Surface"])
    return mat


def mat_checklist(name="checklist"):
    """A printed checklist page in UV: a title bar, rows with a tick box, a line of print and dots (no words)."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.7)
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["UV"], sep.inputs[0])
    back = nd.new("ShaderNodeNewGeometry").outputs["Backfacing"]                # a turned sheet is printed on its back too, not mirrored
    u, v = nd.mixf(back, sep.outputs["X"], nd.math("SUBTRACT", 1.0, sep.outputs["X"])), sep.outputs["Y"]
    rv = nd.math("MULTIPLY", v, 17.0)
    row, f = nd.math("FLOOR", rv), nd.math("FRACT", rv)
    wn = nd.new("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    nd.l.new(row, wn.inputs["W"])

    def between(c, a, b):
        return nd.math("MULTIPLY", nd.math("GREATER_THAN", c, a), nd.math("LESS_THAN", c, b))

    body = between(row, 0.5, 14.5)
    words_ = nd.noise(160.0, 1.0, 0.5, tc.outputs["UV"])
    ends = nd.math("ADD", 0.45, nd.math("MULTIPLY", wn.outputs["Value"], 0.25))
    line = nd.math("MULTIPLY", nd.math("MULTIPLY", between(f, 0.36, 0.60), between(u, 0.20, ends)), nd.math("GREATER_THAN", words_, 0.40))
    ans = nd.math("MULTIPLY", nd.math("MULTIPLY", between(f, 0.36, 0.60), between(u, 0.80, 0.93)), nd.math("GREATER_THAN", words_, 0.42))
    dots = nd.math("MULTIPLY", nd.math("MULTIPLY", between(f, 0.38, 0.44), between(u, ends, 0.79)), nd.math("LESS_THAN", nd.math("FRACT", nd.math("MULTIPLY", u, 60.0)), 0.3))
    bo = nd.math("MULTIPLY", between(f, 0.25, 0.75), between(u, 0.115, 0.160))
    bi = nd.math("MULTIPLY", between(f, 0.32, 0.68), between(u, 0.121, 0.154))
    ink = nd.math("MAXIMUM", nd.math("MAXIMUM", line, ans), nd.math("MAXIMUM", dots, nd.math("SUBTRACT", bo, bi)))
    ink = nd.math("MULTIPLY", ink, body)
    title = nd.math("MULTIPLY", between(v, 0.90, 0.955), between(u, 0.10, 0.93))
    ink = nd.math("MAXIMUM", ink, title)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("MULTIPLY", ink, 0.9), e2f.rgba(0.56, 0.54, 0.48), e2f.gray(0.02)))
    return mat


# ----------------------------------------------------------------------------- small helpers


def prism_x(P, key, yz, x0, x1):
    """A solid with the outline `yz`, from x0 to x1."""
    bm = P.bm(key)
    a = [bm.verts.new((x0, y, z)) for y, z in yz]
    b = [bm.verts.new((x1, y, z)) for y, z in yz]
    n = len(yz)
    bm.faces.new(a)
    bm.faces.new(b)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))


def loft(bm, rings, cap0=True, cap1=True):
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if cap0:
        bm.faces.new(vs[0])
    if cap1:
        bm.faces.new(vs[-1])


def ribbon(name, pts, cols, widths, mats, col, z=0.0002):
    """A flat pen line through pts [(x, y)], segment i in material cols[i] and width widths[i]; round joints."""
    bm = bmesh.new()

    def disc(x, y, r, zz, m):
        f = bm.faces.new([bm.verts.new((x + r * math.cos(2 * PI * k / 12), y + r * math.sin(2 * PI * k / 12), zz)) for k in range(12)])
        f.material_index = m

    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-7:
            continue
        m, w = cols[i], widths[i] / 2
        zz = z + (0.00022 if m else 0.0) + 0.00001 * m
        nx, ny = -dy / L * w, dx / L * w
        f = bm.faces.new([bm.verts.new((px, py, zz)) for px, py in ((x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny))])
        f.material_index = m
        disc(x0, y0, w, zz + 0.00002, m)
        disc(x1, y1, w, zz + 0.00002, m)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return e2f.link(bpy.data.objects.new(name, me), col)


def _k(obj, path, pts, index=-1, linear=True):
    """Linear keys by default: [(frame, value), ...]; two keys on one frame keep the later."""
    d = {}
    for f, v in pts:
        d[f] = v
    for f in sorted(d):
        e2f.key(obj, path, f, d[f], index)
    if linear:
        seq.set_linear(obj, None, path)


def _interp(tab, f):
    """Piecewise linear through [(f, v), ...], going on at the end slopes."""
    if len(tab) == 1:
        return tab[0][1]
    for (a, va), (b, vb) in zip(tab, tab[1:]):
        if f <= b:
            break
    return va + (vb - va) * (f - a) / (b - a)


def _grow(obj, frame, v):
    e2f.key(obj, "scale", frame, (max(v, 0.001),) * 3)


def key_glow(mat, frame, v, name="glow"):
    e2f.key_socket(cp.node(mat, name), frame, v)


# ----------------------------------------------------------------------------- the chart recorder


def build_recorder(name, col, M, loc=(0, 0, 0), yaw=0.0, length=1.10, tilt=16.0):
    """A strip-chart recorder in a sloping console, its bed `length` long. Deck frame: x right, y up the slope, z out of
    the paper; paper .240 wide (print +-.098), y 0 = level."""
    L, hz = length, 0.112
    M = dict(M)
    paper = M["paper"] = mat_chart(name + "_paper", half=0.100)
    barrel = M["barrel"] = _mat_barrel(name + "_barrel")
    k = Kit(name, col, M, loc, yaw)
    t = math.radians(tilt)

    def up(y, z):
        return (y * math.cos(t) - z * math.sin(t), hz + y * math.sin(t) + z * math.cos(t))

    fr, bk = up(-0.178, 0.0), up(0.178, 0.0)
    prism_x(k.P, "shell", [(fr[0] + 0.012, 0.010), fr, bk, (bk[0], 0.010)], -L / 2 - 0.085, L / 2 + 0.012)
    k.P.box("rubber", (L - 0.05, 0.28, 0.010), (0, 0, 0.005))
    n = max(2, round(L / 0.55))                                              # front face: brass maker's strip and screws
    for i in range(n + 1):
        x = -L / 2 + 0.02 + (L - 0.04) * i / n
        k.screw(x, 0.030, 0.0042, fr[0] + 0.008, "brass")
    k.finish(bevel={"shell": 0.005})
    d = k.sub("deck", (0, 0, hz), tilt=tilt)
    P = d.P
    P.box("platen", (L, 0.262, 0.006), (0, 0, 0.000))
    for s in (-1, 1):                                                         # rails the gantry rides on
        P.box("brass", (L + 0.02, 0.010, 0.008), (0, s * 0.152, 0.004))
        P.box("plate", (L + 0.02, 0.022, 0.003), (0, s * 0.152, 0.0012))
        m = max(3, round(L / 0.16))
        for i in range(m):
            P.lathe("bolt", [(0, 0), (0, 0.0030), (0.0016, 0.0026), (0.0016, 0)], (-L / 2 + 0.03 + (L - 0.06) * i / (m - 1), s * 0.168, 0.0002), (0, 0, 1), 14)
    zp = 0.0036
    P.box("paper", (L + 0.050, 0.240, 0.0004), (0.025, 0, zp - 0.0002))
    # the supply roll on the right, between two cheeks
    rx, rr = L / 2 + 0.046, 0.034
    P.lathe("paper_roll", [(-0.120, 0.009), (-0.120, rr), (0.120, rr), (0.120, 0.009)], (rx, 0, zp - rr), (0, 1, 0), 72)
    for s in (-1, 1):
        P.lathe("brass", [(0.0, 0), (0.0, 0.020), (0.003, 0.020), (0.006, 0.008), (0.018, 0.008), (0.018, 0)], (rx, s * 0.121, zp - rr), (0, s, 0), 40)
        d.P.box("plate", (0.090, 0.006, 0.050), (rx - 0.010, s * 0.134, zp - rr - 0.006))
    # the take-up roll on the left is under a cover; the paper goes in through a slot
    prof = [(0.0 + 0.046 * math.cos(a), 0.034 * math.sin(a)) for a in [PI * i / 16 for i in range(17)]]
    bm = P.bm("shell")
    ring = [[bm.verts.new((-L / 2 - 0.036 + cx, y, 0.001 + cz)) for cx, cz in prof] for y in (-0.172, 0.172)]
    for i in range(16):
        bm.faces.new((ring[0][i], ring[0][i + 1], ring[1][i + 1], ring[1][i]))
    bm.faces.new(ring[0])
    bm.faces.new(ring[1])
    P.box("brass", (0.005, 0.250, 0.005), (-L / 2 + 0.0125, 0, zp + 0.0032))      # the lip over the slot
    d.finish(bevel={"shell": 0.0})
    # the gantry: two trucks on the rails, two rods, a screw; the carriage slides along them
    g = e2f.empty(name + "_gantry", (0, 0, 0), col)
    g.parent = d.root
    G = Parts()
    for s in (-1, 1):
        G.box("plate", (0.052, 0.020, 0.040), (0.040, s * 0.152, 0.028))
        G.box("brass", (0.046, 0.0215, 0.006), (0.040, s * 0.152, 0.046))
        G.lathe("bright", [(0, 0), (0, 0.006), (0.003, 0.006), (0.003, 0)], (0.040, s * 0.162, 0.026), (0, s, 0), 24)
    for x, z, r, key in ((0.030, 0.036, 0.0030, "chrome"), (0.050, 0.036, 0.0030, "chrome"), (0.040, 0.024, 0.0024, "brass")):
        G.cyl(key, (x, -0.146, z), (x, 0.146, z), r, 18)
    G.finish(name + "_gantry", col, M, g, bevel={"plate": 0.0015})
    c = e2f.empty(name + "_car", (0, 0, 0), col)
    c.parent = g
    C = Parts()
    C.box("plate", (0.036, 0.030, 0.026), (0.040, 0, 0.032))
    C.box("brass", (0.030, 0.0305, 0.0022), (0.040, 0, 0.0462))
    for s in (-1, 1):
        C.lathe("bright", [(0, 0), (0, 0.0024), (0.0012, 0.0020), (0.0012, 0)], (0.040 + s * 0.010, 0, 0.0473), (0, 0, 1), 16)
    C.box("brass", (0.030, 0.008, 0.0030), (0.022, 0, 0.0365))
    ax = Vector((0.32, 0, 1)).normalized()                                    # the pen, leaning back to the right
    tip = Vector((0, 0, zp + 0.0004))
    C.lathe("bright", [(0, 0.0), (0, 0.0007), (0.010, 0.0024), (0.012, 0.0024), (0.012, 0)], tip, ax, 24)
    C.lathe("barrel", [(0.012, 0), (0.012, 0.0042), (0.0125, 0.0046), (0.043, 0.0046), (0.0435, 0.0042), (0.0435, 0)], tip, ax, 28)
    C.lathe("brass", [(0.0435, 0), (0.0435, 0.0050), (0.050, 0.0050), (0.052, 0.0040), (0.052, 0)], tip, ax, 28)
    C.torus("brass", tip + ax * 0.034, ax, 0.0052, 0.0011, 28, 8)
    C.finish(name + "_car", col, M, c, bevel={"plate": 0.0012})
    sheet = e2f.empty(name + "_sheet", (0, 0, zp), col)
    sheet.parent = d.root
    R = {"root": k.root, "deck": d.root, "gantry": g, "car": c, "sheet": sheet, "paper": paper, "barrel": barrel, "L": L, "x0": L / 2 - 0.20, "zp": zp, "col": col, "name": name, "M": M}
    g.location.x = R["x0"]
    return R


def _mat_barrel(name):
    """The pen's ink barrel: Value "red" and "gold" (0..1) tint it; both 0 = dark ink."""
    mat, nd, bsdf = e2f.material(name, Roughness=0.25, **{"Coat Weight": 0.6})
    r, g = ep._value(nd, "red", 0.0), ep._value(nd, "gold", 0.0)
    c = nd.mix(r, e2f.rgba(0.012, 0.016, 0.035), e2f.rgba(*words.PAINT_RED))
    nd.set(bsdf, "Base Color", nd.mix(g, c, e2f.rgba(*words.PAINT_GOLD)))
    nd.set(bsdf, "Emission Color", nd.mix(g, e2f.rgba(*RED), e2f.rgba(*GOLD)))
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", nd.math("ADD", r, g), 0.5))
    return mat


def trace(R, events, f0, x0=None, speed=SPEED, drive="paper", run=None, y0=None, f1=None, w=0.0044, lead=None):
    """Draw the trim line (see maxbench.py)."""
    x0 = R["x0"] if x0 is None else x0
    ev = sorted([(e[0], e[1], float(e[2]) if len(e) > 2 else 1.0, e[3] if len(e) > 3 else None) for e in events], key=lambda e: e[0])
    f1 = f1 or max([f0 + 900] + [e[0] + 300 for e in ev])
    tab = [(f, v) for f, v in run] if run else [(f0, 0.0), (f1, speed * (f1 - f0))]
    if tab[0][0] > f0:
        tab.insert(0, (f0, tab[0][1]))
    first = min([f0] + [e[0] for e in ev]) - 10
    if first < tab[0][0]:                                                    # what was drawn before the scene began
        tab.insert(0, (first, tab[0][1] - speed * (tab[0][0] - first)))
    base = _interp(tab, f0)
    tab = [(f, v - base) for f, v in tab]
    s_at = lambda f: x0 + _interp(tab, f)  # noqa: E731
    # the line as knots (frame, y, color of the segment that ends here)
    knots, y = [(min(first, tab[0][0]), 0.0, 0)], 0.0
    for i, (f, kind, size, dur) in enumerate(ev):
        room = (ev[i + 1][0] - f) if i + 1 < len(ev) else 1e9
        dur = dur or max(4, round(14 * size))
        dur = min(dur, max(1, room * 0.75))
        f = max(f, knots[-1][0])
        knots.append((f, y, 0))
        if kind == "mark":
            for u, dy in ((0.25, 0.030 * size), (0.75, -0.030 * size), (1.0, 0.0)):
                knots.append((f + dur * u, y + dy, 0))
            continue
        c = {"down": 1, "up": 2}[kind]
        y1 = y + (-STEP if c == 1 else STEP) * size
        for fk, _ in tab:                                                    # the paper changes speed inside a step
            if f < fk < f + dur:
                knots.append((fk, y + (y1 - y) * (fk - f) / dur, c))
        y = y1
        knots.append((f + dur, y, c))
    knots.append((max(f1, knots[-1][0] + 1), y, 0))
    lo, hi = min(q[1] for q in knots), max(q[1] for q in knots)
    if y0 is None:
        y0 = 0.0 if lo > -0.092 and hi < 0.092 else -(lo + hi) / 2
    if lo + y0 < -0.097 or hi + y0 > 0.097:
        print(f"WARNING trace: the line leaves the print ({lo + y0:.3f} .. {hi + y0:.3f}, room is +-.097): use smaller sizes or y0")
    pts = [(s_at(f), y0 + v) for f, v, _ in knots]
    left = -3.0 if lead is None else x0 - lead
    if left < pts[0][0]:
        pts.insert(0, (left, pts[0][1]))
        knots.insert(0, (knots[0][0] - 1, knots[0][1], 0))
    cols = [c for _, _, c in knots[1:]]
    col, L = R["col"], R["L"]
    spec = ((((0.010, 0.014, 0.030),) * 2, 0.0), (((0.42, 0.008, 0.004), RED), 0.16), (((0.66, 0.235, 0.004), GOLD), 0.22))
    mats = [mat_ink(f"{R['name']}_ink{i}", c, e, R["gantry"], R["deck"], -L / 2 + 0.0125) for i, (c, e) in enumerate(spec)]
    o = ribbon(R["name"] + "_trace", pts, cols, [w * (1.0 if c else 0.62) for c in cols], mats, col)
    o.parent = R["sheet"]
    # the motion
    kf = [(f, v) for f, v in tab if f >= first]
    if drive == "pen":
        _k(R["gantry"], "location", [(f, x0 + v) for f, v in kf], 0)
    else:
        R["gantry"].location.x = x0
        _k(R["sheet"], "location", [(f, -v) for f, v in kf], 0)
        seq.val_keys(R["paper"], "feed", kf, linear=True)
    yk = [(f, y0 + v) for f, v, _ in knots]
    _k(R["car"], "location", yk, 1)
    for i, nm in ((1, "red"), (2, "gold")):                                  # the ink barrel shows the ink in use
        pk = []
        for (fa, _, _), (fb, _, c) in zip(knots, knots[1:]):
            pk.append((fa, 1.0 if c == i else 0.0))
        pk = [q for j, q in enumerate(pk) if j == 0 or q[1] != pk[j - 1][1]]
        sock = cp.node(R["barrel"], nm)
        cp._keys(sock, pk, constant=True)
    return {"knots": [(f, y0 + v) for f, v, _ in knots], "tab": tab, "x0": x0, "drive": drive, "obj": o, "y": y0 + y}


def pen_at(R, T, frame):
    """World position of the pen tip at a frame."""
    bpy.context.view_layer.update()
    x = T["x0"] + (_interp(T["tab"], frame) if T["drive"] == "pen" else 0.0)
    kn = T["knots"]
    y = kn[-1][1] if frame >= kn[-1][0] else _interp(kn, max(frame, kn[0][0]))
    return tuple(R["deck"].matrix_world @ Vector((x, y, R["zp"])))


def build_riser(name, col, M, loc, w, h=0.125, d=0.20):
    """The shelf behind the recorder that the small instruments stand on."""
    k = Kit(name, col, M, loc)
    k.P.box("shell", (w, d, h), (0, 0, h / 2))
    k.P.box("brass", (w - 0.01, 0.0015, 0.004), (0, -d / 2 - 0.0006, h - 0.012))
    k.finish(bevel={"shell": 0.004})
    return h


# ----------------------------------------------------------------------------- the small black box, the gauge, the counters, the binder


def build_box(name, col, M, loc=(0, 0, 0), yaw=0.0, text="MCAS", scale=1.0):
    """The software as a small black box: a plate with `text`, a red lamp, a RESET flag hinged on its back edge."""
    M = dict(M)
    lamp = M["lamp"] = cp.glow_mat(name + "_lamp", (0.10, 0.004, 0.003), RED, 1.7, 0.0)
    k = Kit(name, col, M, loc, yaw, scale=scale)
    w, h, d = 0.125, 0.082, 0.085
    k.rects("wrinkle", [(w - 0.006, h - 0.006, 0.006, -d / 2, 0, 0.006 + h / 2), (w, h, 0.007, -d / 2 + 0.003, 0, 0.006 + h / 2), (w, h, 0.007, d / 2, 0, 0.006 + h / 2)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.P.cyl("rubber", (sx * 0.048, sy * 0.030, 0), (sx * 0.048, sy * 0.030, 0.007), 0.006, 16)
        for sz in (0.014, 0.080):
            k.screw(sx * (w / 2 - 0.009), sz, 0.0028, -d / 2, "bright", sx * 0.7 + sz * 9)
    cp._legend_plate(k, text, 0.0165, 0, 0.034, -d / 2, w=max(0.086, 0.0165 * (0.95 * len(text) + 1.8)), h=0.032)
    k.P.lathe("chrome", [(0, 0.0055), (0, 0.0085), (0.002, 0.0080), (0.0024, 0.0055)], (0, -d / 2, 0.0685), Y, 32)
    k.P.lathe("lamp", [(0, 0), (0, 0.0056), (0.003, 0.0052), (0.0055, 0.0030), (0.0062, 0)], (0, -d / 2, 0.0685), Y, 28)
    zt = 0.006 + h
    for s in (-1, 1):
        k.P.box("brass", (0.004, 0.007, 0.007), (s * 0.033, 0.030, zt + 0.0032))
    k.P.cyl("bright", (-0.035, 0.030, zt + 0.0045), (0.035, 0.030, zt + 0.0045), 0.0012, 12)
    k.P.sweep("rubber", ep.fillet([(0.03, d / 2, 0.03), (0.03, d / 2 + 0.03, 0.03), (0.03, d / 2 + 0.03, 0.004), (0.10, d / 2 + 0.035, 0.004)], 0.012, 6), 0.003, 12)
    k.finish()
    fk = k.sub("flag", (0, 0.030, zt + 0.0045))
    fk.slab("card", 0.060, 0.026, -0.0009, 0.0009, r=0.002, e=0.0003, cz=0.0155)
    fk.text("RESET", 0.0110, (0, -0.00105, 0.0155), "ink")
    fk.finish()
    fk.root.rotation_euler.x = PI / 2
    return {"root": k.root, "lamp": lamp, "flag": fk.root, "size": (w, d, zt), "center": (0, -d / 2, 0.045), "col": col}


def key_box(S, frame, v):
    key_glow(S["lamp"], frame, v)


def key_reset(S, f0, up=True):
    """The flag clicks up from lying forward on the lid (or back down): moves from f0, upright at f0 + 4, settled at f0 + 7."""
    a, b = (PI / 2, 0.0) if up else (0.0, PI / 2)
    over = -0.16 if up else PI / 2
    for f, v in ((f0, a), (f0 + 4, over), (f0 + 7, b)):
        e2f.key(S["flag"], "rotation_euler", f, v, 0)


def build_trim(name, col, M, loc=(0, 0, 0), yaw=0.0, r=0.072, v=0.0):
    """A round trim gauge: needle to the left at neutral; NOSE UP above (gold band), NOSE DOWN below (red band)."""
    M = dict(M)
    M["pane"] = cp.mat_pane(name + "_pane")                                  # weaker glass: a lamp's reflection must not hide NOSE UP
    next(n for n in M["pane"].node_tree.nodes if n.type == "FRESNEL").inputs["IOR"].default_value = 1.10
    k = Kit(name, col, M, loc, yaw)
    R, zc = r + 0.016, r + 0.016 + 0.022
    b = k.sub("head", (0, 0, zc), tilt=-10.0)
    P = b.P
    P.lathe("wrinkle", [(-0.060, 0), (-0.060, R * 0.86), (-0.050, R * 0.96), (0.0, R), (0.006, R), (0.010, R - 0.003), (0.010, r + 0.007), (0.0, r + 0.006), (0.0, 0)], (0, 0, 0), Y, 128)
    P.lathe("brass", [(0.008, r + 0.0002), (0.0118, r + 0.0020), (0.0124, r + 0.0045), (0.0118, r + 0.0070), (0.0098, r + 0.0078), (0.0098, r + 0.0002)], (0, 0, 0), Y, 128)
    P.lathe("plate", [(0.0, 0), (0.0, r + 0.006), (0.0012, r + 0.006), (0.0012, 0)], (0, 0, 0), Y, 112)
    y = -0.0013
    for key, a0, a1 in (("mk_gold", 8, 58), ("mk_red", -58, -8)):
        bm = P.bm(key)
        pts = [[bm.verts.new((-math.cos(math.radians(a)) * q, y, math.sin(math.radians(a)) * q)) for q in (r * 0.80, r * 0.90)] for a in [a0 + (a1 - a0) * i / 24 for i in range(25)]]
        for p, q in zip(pts, pts[1:]):
            bm.faces.new((p[0], p[1], q[1], q[0]))
    for i in range(-6, 7):
        a = math.radians(i * 9.667)
        big = i % 3 == 0
        LL, W = (0.011, 0.0018) if big else (0.006, 0.0010)
        q = r * 0.775 - LL / 2
        P.box("cream", (LL, 0.0002, W), (-math.cos(a) * q, y, math.sin(a) * q), rot=(0, a, 0))
    b.text("NOSE", 0.0098, (r * 0.34, y - 0.0001, r * 0.56), "cream")
    b.text("UP", 0.0098, (r * 0.34, y - 0.0001, r * 0.34), "cream")
    b.text("NOSE", 0.0098, (r * 0.34, y - 0.0001, -r * 0.34), "cream")
    b.text("DOWN", 0.0098, (r * 0.34, y - 0.0001, -r * 0.56), "cream")
    P.lathe("pane", [(0.0100, 0), (0.0098, r * 0.6), (0.0088, r + 0.001)], (0, 0, 0), Y, 80, closed=False)
    b.finish()
    for s in (-1, 1):
        k.P.box("wrinkle", (0.014, 0.030, zc), (s * 0.036, 0.034, zc / 2), rot=(-0.10, 0, 0))
    k.rects("wrinkle", [(0.150, 0.105, 0.012, 0.0, 0, 0.026), (0.150, 0.105, 0.012, 0.009, 0, 0.026), (0.144, 0.099, 0.011, 0.013, 0, 0.026)], axis="Z", seg=6)
    k.finish()
    h = b.child("needle")
    H = Parts()
    H.lathe("white_mark", [(0, 0), (0, 0.0030), (r * 0.70, 0.0016), (r * 0.80, 0.0002), (r * 0.80, 0)], (0, -0.0042, 0), (-1, 0, 0), 4)
    H.box("white_mark", (r * 0.20, 0.0010, 0.0060), (r * 0.12, -0.0042, 0))
    H.lathe("brass", [(0.0012, 0), (0.0012, 0.0070), (0.0058, 0.0066), (0.0062, 0.0050), (0.0062, 0)], (0, 0, 0), Y, 32)
    H.finish(name + "_needle", col, M, h)
    h.rotation_euler.y = math.radians(55) * v
    return {"root": k.root, "needle": h, "body": b.root, "center": (0, 0, zc), "size": (2 * R, 0.1, zc + R), "col": col}


def key_trim(G, frame, v):
    e2f.key(G["needle"], "rotation_euler", frame, math.radians(55) * v, 1)


def build_drums(name, col, M, loc=(0, 0, 0), yaw=0.0, n=2, scale=1.5, value=0):
    """A mechanical drum counter with n digits in a black case with a nickel window. Front face at local y 0."""
    k = Kit(name, col, M, loc, yaw, scale=scale)
    P = k.P
    DP, DR = cp.DP, cp.DR
    ww, wh, zw = n * DP + 0.004, 0.0350, 0.052
    w, h, zc = ww + 0.056, 0.092, 0.052
    k.rects("wrinkle", [(w, h, 0.012, 0.090, 0, zc), (w, h, 0.012, 0.005, 0, zc), (w - 0.003, h - 0.003, 0.0108, 0.0016, 0, zc), (w - 0.010, h - 0.010, 0.009, 0.0, 0, zc), (ww + 0.021, wh + 0.021, 0.006, 0.0, 0, zw)], cap1=False, seg=8)
    k.rects("brass", [(ww + 0.022, wh + 0.022, 0.0065, 0.0005, 0, zw), (ww + 0.021, wh + 0.021, 0.006, -0.0024, 0, zw), (ww + 0.017, wh + 0.017, 0.005, -0.0032, 0, zw), (ww + 0.013, wh + 0.013, 0.004, -0.0032, 0, zw),
                      (ww, wh, 0.0015, 0.0055, 0, zw), (ww, wh, 0.0015, 0.0105, 0, zw)], cap0=False, cap1=False, seg=8)
    k.rects("cavity", [(ww + 0.004, wh + 0.040, 0.002, 0.0102, 0, zw), (ww + 0.004, wh + 0.040, 0.002, 0.086, 0, zw)], cap0=False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.screw(sx * (w / 2 - 0.0105), zc + sz * (h / 2 - 0.0105), 0.0034, 0.0, "bright", 0.5 + sx * 0.9 + sz * 0.4)
        k.P.box("rubber", (0.014, 0.070, 0.007), (sx * (w / 2 - 0.016), 0.045, 0.0035))
    ay = 0.0105 + DR + 0.0012
    P.lathe("brass", [(0, 0), (0, 0.010), (0.006, 0.010), (0.006, 0.0135), (0.0165, 0.0135), (0.018, 0.012), (0.018, 0)], (w / 2, ay, zw), X, 48)
    for j in range(36):
        t = 2 * PI * j / 36
        P.box("brass", (0.0090, 0.0010, 0.0010), (w / 2 + 0.0112, ay + math.cos(t) * 0.0135, zw + math.sin(t) * 0.0135), rot=(t + PI / 4, 0, 0))
    for i in range(n + 1):
        P.lathe("brass", [(-0.0009, 0), (-0.0009, DR - 0.0040), (0.0009, DR - 0.0040), (0.0009, 0)], ((i - n / 2) * DP, ay, zw), X, 72)
    k.finish()
    drums = []
    for i in range(n):
        e = k.child(f"drum{i}", ((i - (n - 1) / 2) * DP, ay, zw))
        D = Parts()
        hw = cp.DWID / 2
        D.lathe("ivory", [(-hw, 0.008), (-hw, DR - 0.0006), (-hw + 0.0006, DR), (hw - 0.0006, DR), (hw, DR - 0.0006), (hw, 0.008)], (0, 0, 0), X, 100)
        for dg in range(10):
            cp._wrapped_digit(D.bm("ink"), str(dg), 0.0, -2 * PI * dg / 10, DR + 0.00008, cp.DIGIT_H * 1.15)
        D.finish(f"{name}_drum{i}", col, M, e)
        drums.append(e)
    S = {"root": k.root, "drums": drums, "center": (0, 0, zw * scale), "size": (w * scale, 0.09 * scale, (zc + h / 2) * scale), "col": col}
    set_count(S, value)
    return S


def _places(S, n):
    m = len(S["drums"])
    return [(n // 10 ** (m - 1 - i)) for i in range(m)]


def set_count(S, n):
    for e, d in zip(S["drums"], _places(S, n)):
        e.rotation_euler.x = cp._drum(d)


def key_count(S, pts):
    """[(frame, n), ...] in order: the drums turn in the 3 frames before each frame and read n ON it."""
    for i, e in enumerate(S["drums"]):
        k, last = [], None
        for f, n in pts:
            v = _places(S, n)[i]
            if last is not None and v != last[1]:
                k.append((max(last[0], f - 3), cp._drum(last[1])))
            k.append((f, cp._drum(v)))
            last = (f, v)
        _k(e, "rotation_euler", k, 0)


def key_countdown(S, f0, step=30, start=5):
    """Reads `start` up to f0 + step, then one less every `step` frames, down to 0."""
    key_count(S, [(f0, start)] + [(f0 + step * (i + 1), start - 1 - i) for i in range(start)])


def build_binder(name, col, M, loc=(0, 0, 0), yaw=0.0, pages=4, tilt=26.0):
    """A checklist binder lying open on a small slanted stand; `pages` loose sheets can turn from right to left."""
    k = Kit(name, col, M, loc, yaw)
    W, H = 0.155, 0.215
    t = math.radians(tilt)
    zb = 0.016 + (H / 2 + 0.012) * math.sin(t)
    yb = 0.0
    hy, hz = (H / 2 + 0.014) * math.cos(t), (H / 2 + 0.014) * math.sin(t)
    prism_x(k.P, "shell", [(-hy, 0.0), (-hy, zb - hz - 0.002), (hy, zb + hz - 0.002), (hy, 0.0)], -0.150, 0.150)
    k.finish(bevel={"shell": 0.003})
    b = k.sub("book", (0, yb, zb), tilt=tilt)
    P = b.P
    for s in (-1, 1):
        b.rects("binder", [(W + 0.010, H + 0.020, 0.006, 0.0, s * (W / 2 + 0.018), 0), (W + 0.010, H + 0.020, 0.006, 0.0030, s * (W / 2 + 0.018), 0)], axis="Z")
        for i in range(5):                                                   # the stack: a few edges, not one slab
            o = 0.0006 * ((i * 7) % 3 - 1)
            P.box("card", (W, H, 0.0016), (s * (W / 2 + 0.008) + o, o, 0.0040 + i * 0.0019))
    P.box("binder", (0.030, H + 0.020, 0.003), (0, 0, 0.0015))
    P.box("bright", (0.014, H * 0.9, 0.003), (0, 0, 0.0040))
    for v in (-0.36, 0.0, 0.36):
        P.torus("chrome", (0, v * H, 0.0085), (0, 1, 0), 0.0135, 0.0013, 32, 10)
    P.box("rubber", (0.30, 0.008, 0.012), (0, -H / 2 - 0.014, 0.004))         # the ledge it rests on
    b.finish()
    ztop = 0.0040 + 4 * 0.0019 + 0.0009

    def sheet(tag, z, side):
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        n = 20
        cols = []
        for i in range(n + 1):
            x = 0.008 + W * i / n
            cols.append([bm.verts.new((x, yy, 0)) for yy in (-H / 2, H / 2)])
        for i in range(n):
            f = bm.faces.new((cols[i][0], cols[i + 1][0], cols[i + 1][1], cols[i][1]))
            for lp, (u, v) in zip(f.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))):
                lp[uv].uv = (u, v)
        me = bpy.data.meshes.new(f"{name}_{tag}")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(M["checklist"])
        o = e2f.link(bpy.data.objects.new(f"{name}_{tag}", me), col)
        o.parent = b.root
        o.location = (0, 0, z)
        if side < 0:                                                          # the left page: shifted, not mirrored
            o.location = (-(W + 0.016), 0, z)
        o.shape_key_add(name="flat")
        s = o.shape_key_add(name="bend")
        for v in s.data:
            u = (v.co.x - 0.008) / W
            v.co.z = -0.045 * u * u
            v.co.x -= 0.020 * u * u
        s.value = 0.0                                                         # Blender 5 adds a key at full strength
        return o

    sheet("left", ztop, -1)
    sheet("right", ztop, 1)
    turn = [sheet(f"page{i}", ztop + 0.0004 * (pages - i), 1) for i in range(pages)]
    return {"root": k.root, "pages": turn, "used": 0, "ztop": ztop, "center": (0, yb, zb), "col": col}


def key_pages(S, a, b, n=3):
    """n sheets turn over one after another between frames a and b (call again for more: each sheet turns once)."""
    left = S["pages"][S["used"]:S["used"] + n]
    if len(left) < n:
        raise SystemExit("key_pages: not enough loose sheets: build_bench('LEVEL', scene, pages=...)")
    step = (b - a) / n
    for i, o in enumerate(left):
        j = S["used"] + i
        f0, f1 = a + step * i, a + step * (i + 0.92)
        z1 = S["ztop"] + 0.0004 * (j + 1)
        e2f.key(o, "rotation_euler", f0, 0.0, 1)
        e2f.key(o, "rotation_euler", f1, -PI, 1)
        e2f.key(o, "location", f0, o.location.z, 2)
        e2f.key(o, "location", f1, z1, 2)
        sk = o.data.shape_keys.key_blocks["bend"]
        for f, v in ((f0, 0.0), (f0 + (f1 - f0) * 0.45, 1.0), (f1, 0.0)):
            sk.value = v
            sk.keyframe_insert("value", frame=f)
    S["used"] += n


# ----------------------------------------------------------------------------- the two needles


def build_needles(name, col, M, loc=(0, 0, 0), yaw=0.0, gap="21°", sensor=25.0, actual=4.0, tags=("SENSOR SAYS", "ACTUAL")):
    """A brass dial plate without numbers in a black frame, leaning back; two needles on one pivot, lower left."""
    M = dict(M)
    k = Kit(name, col, M, loc, yaw)
    W, H = 0.54, 0.330
    b = k.sub("panel", (0, 0, H / 2 + 0.030), tilt=-12.0)
    P = b.P
    b.rects("shell", [(W + 0.040, H + 0.040, 0.014, 0.040), (W + 0.040, H + 0.040, 0.014, -0.004), (W + 0.034, H + 0.034, 0.012, -0.009), (W + 0.006, H + 0.006, 0.006, -0.009), (W + 0.004, H + 0.004, 0.006, 0.0)], cap1=False)
    b.rects("brass_plate", [(W + 0.006, H + 0.006, 0.004, -0.0010), (W + 0.006, H + 0.006, 0.004, 0.003)])   # square edges: an eased one shades the big flat face
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.screw(sx * (W / 2 - 0.016), sz * (H / 2 - 0.016), 0.0055, -0.0010, "brass", sx + sz * 0.3)
    px, pz, LN = -W / 2 + 0.065, -H / 2 + 0.085, 0.315
    y = -0.00106

    def arc(r, a0, a1, w, key):
        bm = P.bm(key)
        n = max(4, int(abs(a1 - a0)))
        pts = [[bm.verts.new((px + math.cos(math.radians(a)) * q, y, pz + math.sin(math.radians(a)) * q)) for q in (r - w / 2, r + w / 2)] for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]
        for p, q in zip(pts, pts[1:]):
            bm.faces.new((p[0], p[1], q[1], q[0]))

    arc(0.350, -8, 42, 0.0010, "ink")                                          # engraved: two arcs, ticks, the level line; no numbers
    arc(0.072, -8, 42, 0.0007, "ink")
    for i in range(-4, 22):
        a = math.radians(i * 2)
        LL = 0.016 if i % 5 == 0 else 0.008
        q = 0.350 + LL / 2
        P.box("ink", (LL, 0.0001, 0.0014 if i % 5 == 0 else 0.0008), (px + math.cos(a) * q, y, pz + math.sin(a) * q), rot=(0, -a, 0))
    for s in (-1, 1):
        k.P.box("shell", (0.030, 0.090, 0.032), (s * 0.20, 0.015, 0.016))
    k.P.box("shell", (0.46, 0.014, 0.20), (0, 0.082, 0.10), rot=(0.20, 0, 0))
    b.finish()
    k.finish(bevel={"shell": 0.003})

    def needle(tag, key, text, dashed, yy):
        e = b.child(tag, (px, yy, pz))
        n = Kit(f"{name}_{tag}", col, M, parent=e)
        Q = n.P
        if dashed:
            Q.box("plate", (LN - 0.02, 0.0012, 0.0022), (LN / 2, 0.0012, 0))
            x = 0.016
            while x + 0.024 < LN - 0.028:
                Q.box(key, (0.024, 0.0026, 0.0078), (x + 0.012, 0, 0))
                x += 0.034
        else:
            bm = Q.bm(key)
            for yf in (0,):
                out = [(-0.045, 0.0070), (0.0, 0.0060), (LN - 0.030, 0.0036)]
                loft(bm, [[(x, -0.0016, -h), (x, 0.0016, -h), (x, 0.0016, h), (x, -0.0016, h)] for x, h in out])
        bm = Q.bm(key)                                                        # the arrow tip
        loft(bm, [[(x, -0.0016, -h), (x, 0.0016, -h), (x, 0.0016, h), (x, -0.0016, h)] for x, h in ((LN - 0.030, 0.0105), (LN, 0.0006))])
        cap = 0.0135
        w = cap * (0.93 * len(text) + 1.5)
        cx = LN - 0.040 - w / 2
        n.slab("brass", w + 0.002, 0.0272, -0.0024, -0.0012, r=0.003, e=0.0003, cx=cx)
        n.slab("plate", w, 0.0252, -0.0030, -0.0022, r=0.0025, e=0.0003, cx=cx)
        n.text(text, cap, (cx, -0.0031, 0), "white_mark")
        for s in (-1, 1):
            n.screw(cx + s * (w / 2 - 0.0045), 0, 0.0020, -0.0030, "brass", 0.4)
        n.finish()
        return e

    ea = needle("actual", "mk_green", tags[1], True, -0.0070)
    es = needle("sensor", "mk_red", tags[0], False, -0.0120)
    hub = Parts()
    hub.lathe("brass", [(0.0, 0), (0.0, 0.020), (0.003, 0.0195), (0.005, 0.014), (0.0165, 0.014), (0.0185, 0.012), (0.0185, 0)], (px, -0.001, pz), Y, 64)
    hub.box("cavity", (0.017, 0.0006, 0.0022), (px, -0.0196, pz), rot=(0, 0.5, 0))
    hub.finish(name + "_hub", col, M, b.root)
    # the gap: an arc with two arrowheads that draws itself from the true angle up, and the plate
    gm = _mat_arc(name + "_gap", (1.0, 0.90, 0.74), 1.0)
    g = b.child("gap", (px, -0.0030, pz))
    bm = bmesh.new()
    rg, hd = 0.333, 2.6
    n = 40
    a0, a1 = actual + 0.4, sensor - 0.4
    pts = [[bm.verts.new((math.cos(math.radians(a)) * q, 0, math.sin(math.radians(a)) * q)) for q in (rg - 0.0017, rg + 0.0017)] for a in [a0 + 1 + (a1 - a0 - 2) * i / n for i in range(n + 1)]]
    for p, q in zip(pts, pts[1:]):
        bm.faces.new((p[0], p[1], q[1], q[0]))
    for a, s in ((a0, 1), (a1, -1)):
        c = lambda aa, q: bm.verts.new((math.cos(math.radians(aa)) * q, 0, math.sin(math.radians(aa)) * q))  # noqa: E731
        bm.faces.new((c(a, rg), c(a + s * hd, rg - 0.0072), c(a + s * hd, rg + 0.0072)))
    o = e2f._finish(name + "_gaparc", bm, col, 0, 0.0, [gm])
    o.parent = g
    gm["a0"], gm["a1"] = a0, a1
    am = math.radians((a0 + a1) / 2)
    gp = Kit(name + "_gapplate", col, M, (px + math.cos(am) * 0.4085, -0.006, pz + math.sin(am) * 0.4085 + 0.004), parent=b.root)
    gw = max(0.090, 0.027 * (0.95 * len(gap) + 0.9))
    gp.slab("brass", gw + 0.004, 0.056, -0.0016, 0.0030, r=0.004, e=0.0004)
    gp.rects("plate", [(gw, 0.052, 0.003, -0.0024), (gw, 0.052, 0.003, -0.0010)])
    gp.text(gap, 0.027, (0, -0.0026, 0), "white_mark")
    gp.finish()
    N = {"root": k.root, "panel": b.root, "sensor": es, "actual": ea, "gap": gm, "gapplate": gp.root, "center": (0, 0, H / 2 + 0.03), "size": (W + 0.04, 0.12, H + 0.07), "col": col}
    es.rotation_euler.y, ea.rotation_euler.y = -math.radians(sensor), -math.radians(actual)
    return N


def _mat_arc(name, color, strength):
    """Self-lit, see-through above the angle a0 + (a1 - a0) x the Value node "on" (degrees about the mesh's origin)."""
    mat, sock = e2f.mat_emission(name, color, strength)
    nd = e2f.Nodes(mat.node_tree)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(e2f.object_coords(nd), sep.inputs[0])
    a = nd.math("MULTIPLY", nd.math("ARCTAN2", sep.outputs["Z"], sep.outputs["X"]), 180 / PI)
    hide = nd.math("GREATER_THAN", a, ep._value(nd, "limit", 90.0))
    mx = nd.new("ShaderNodeMixShader")
    nd.l.new(hide, mx.inputs[0])
    nd.l.new(sock.node.outputs[0], mx.inputs[1])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[2])
    nd.l.new(mx.outputs[0], ep._output(nd).inputs["Surface"])
    return mat


def key_sensor(N, frame, deg):
    e2f.key(N["sensor"], "rotation_euler", frame, -math.radians(deg), 1)


def key_actual(N, frame, deg, grow=1.0):
    e2f.key(N["actual"], "rotation_euler", frame, -math.radians(deg), 1)
    e2f.key(N["actual"], "scale", frame, (max(grow, 0.001),) * 3)


def key_gap(N, frame, v):
    m = N["gap"]
    key_glow(m, frame, m["a0"] - 0.5 + (m["a1"] - m["a0"] + 1.0) * v, "limit")
    _grow(N["gapplate"], frame, v)


# ----------------------------------------------------------------------------- the plotter

REQUIRED = [(0.0, 0.0), (1.0, 0.88)]
MAX = [(0.0, 0.0), (0.56, 0.4928), (0.60, 0.526), (0.64, 0.555), (0.68, 0.579), (0.72, 0.597), (0.76, 0.608), (0.80, 0.611), (0.84, 0.605), (0.88, 0.590), (0.92, 0.567), (0.96, 0.536), (1.0, 0.498)]
MATCH = [(0.0, 0.0), (1.0, 0.88)]
MAX_COLORS = [(0.0, None), (0.56, RED)]


def build_plotter(name, col, M, loc=(0, 0, 0), yaw=0.0, x="PULL", y="COLUMN FORCE", tilt=27.0):
    """A flatbed pen plotter: bed .70 x .46, paper .60 x .40, the axes printed on it with their labels."""
    M = dict(M)
    M["chart"] = mat_chart(name + "_chart", 0.010, 0.050, None, holes=False)
    k = Kit(name, col, M, loc, yaw)
    W, D, hz, t = 0.72, 0.475, 0.155, math.radians(tilt)
    up = lambda yy, z: (yy * math.cos(t) - z * math.sin(t), hz + yy * math.sin(t) + z * math.cos(t))  # noqa: E731
    fr, bk = up(-D / 2, 0), up(D / 2, 0)
    prism_x(k.P, "shell", [(fr[0] + 0.010, 0.008), fr, bk, (bk[0], 0.008)], -W / 2, W / 2)
    k.P.box("rubber", (W - 0.05, 0.34, 0.008), (0, 0, 0.004))
    k.finish(bevel={"shell": 0.005})
    d = k.sub("deck", (0, 0, hz), tilt=tilt)
    P = d.P
    P.box("platen", (W - 0.02, D - 0.060, 0.006), (0, 0, 0.0))
    for s in (-1, 1):
        P.box("brass", (W - 0.01, 0.010, 0.009), (0, s * (D / 2 - 0.014), 0.0045))
    pw, ph, zp = 0.600, 0.375, 0.0036
    P.box("chart", (pw, ph, 0.0004), (0, 0, zp - 0.0002))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.box("brass", (0.022, 0.010, 0.0012), (sx * (pw / 2 - 0.004), sy * (ph / 2 - 0.003), zp + 0.0008), rot=(0, 0, -sx * sy * 0.785))
    ax, ay, aw, ah = -pw / 2 + 0.070, -ph / 2 + 0.055, 0.475, 0.290
    z = zp + 0.0002
    P.box("ink", (aw + 0.022, 0.0022, 0.0001), (ax + aw / 2 + 0.010, ay, z))
    P.box("ink", (0.0022, ah + 0.022, 0.0001), (ax, ay + ah / 2 + 0.010, z))
    for a, b in (((ax + aw + 0.032, ay), (1, 0)), ((ax, ay + ah + 0.032), (0, 1))):
        bm = P.bm("ink")
        u, v = b
        bm.faces.new([bm.verts.new((a[0] + p * u - q * v, a[1] + p * v + q * u, z)) for p, q in ((0, 0), (-0.015, 0.0055), (-0.015, -0.0055))])
    d.text(x, 0.0165, (ax + aw / 2, ay - 0.026, z), "ink", flat=True)
    d.text(y, 0.0165, (ax - 0.026, ay + ah / 2, z), "ink", flat=True, spin=-90)
    for i in range(3):                                                         # buttons on the right end of the front rail
        P.lathe("ivory", [(0, 0), (0, 0.007), (0.004, 0.0066), (0.004, 0)], (W / 2 - 0.030, -0.10 + i * 0.030, 0.0015), (0, 0, 1), 28)
    d.finish()
    g = e2f.empty(name + "_gantry", (0, 0, 0), col)
    g.parent = d.root
    G = Parts()
    yy = D / 2 - 0.014
    G.box("plate", (0.030, 2 * yy, 0.016), (0.040, 0, 0.034))
    G.box("brass", (0.004, 2 * yy - 0.05, 0.004), (0.0245, 0, 0.038))
    for s in (-1, 1):
        G.box("plate", (0.056, 0.022, 0.034), (0.040, s * yy, 0.026))
        G.box("brass", (0.050, 0.0235, 0.004), (0.040, s * yy, 0.042))
    G.finish(name + "_gantry", col, M, g, bevel={"plate": 0.002})
    c = e2f.empty(name + "_car", (0, 0, 0), col)
    c.parent = g
    C = Parts()
    C.box("plate", (0.050, 0.038, 0.024), (0.036, 0, 0.036))
    C.box("brass", (0.044, 0.0385, 0.0025), (0.036, 0, 0.0490))
    C.box("brass", (0.014, 0.014, 0.010), (0.008, 0, 0.036))
    C.lathe("bright", [(0, 0), (0, 0.0008), (0.010, 0.0030), (0.014, 0.0030), (0.014, 0)], (0, 0, zp + 0.0005), (0, 0, 1), 24)
    barrel = M["barrel"] = _mat_barrel(name + "_barrel")
    C.lathe("barrel", [(0.014, 0), (0.014, 0.0058), (0.060, 0.0058), (0.0605, 0.0052), (0.0605, 0)], (0, 0, zp + 0.0005), (0, 0, 1), 28)
    C.lathe("brass", [(0.0605, 0), (0.0605, 0.0062), (0.066, 0.0062), (0.068, 0.0050), (0.068, 0)], (0, 0, zp + 0.0005), (0, 0, 1), 28)
    C.finish(name + "_car", col, M, c, bevel={"plate": 0.0015})
    S = {"root": k.root, "deck": d.root, "gantry": g, "car": c, "barrel": barrel, "axes": (ax, ay, aw, ah), "zp": zp, "n": 0, "col": col, "name": name,
         "park": (ax + aw + 0.012, ay + ah * 0.99), "last": None}
    g.location.x, c.location.y = S["park"]
    return S


def _curve(curve, u):
    return _interp(curve, u)


def plot_xy(S, curve, u):
    ax, ay, aw, ah = S["axes"]
    return ax + u * aw, ay + _curve(curve, u) * ah


def draw(S, curve, f0, f1, color=None, w=0.0046, park=None):
    """Draw a curve left to right between frames f0 and f1 (see maxbench.py)."""
    S["n"] += 1
    i = S["n"]
    cs = color if isinstance(color, list) else [(0.0, color)]
    us = sorted(set([p[0] for p in curve] + [c[0] for c in cs if curve[0][0] <= c[0] <= curve[-1][0]] + [curve[0][0] + (curve[-1][0] - curve[0][0]) * j / 60 for j in range(61)]))
    pts = [plot_xy(S, curve, u) for u in us]
    idx = [max(j for j, c in enumerate(cs) if c[0] <= (a + b) / 2 + 1e-9) for a, b in zip(us, us[1:])]
    mats = []
    for j, (_, c) in enumerate(cs):
        pair = ((0.010, 0.014, 0.030),) * 2 if c is None else (words._PAINT.get(tuple(c), c), c)
        mats.append(mat_ink(f"{S['name']}_ink{i}_{j}", pair, 0.0 if c is None else 0.25))
    o = ribbon(f"{S['name']}_curve{i}", pts, idx, [w] * len(idx), mats, S["col"], z=S["zp"] + 0.0002 + 0.0006 * (i - 1))
    o.parent = S["deck"]
    x0, x1 = pts[0][0], pts[-1][0]
    for m in mats:
        if f1 <= f0:
            cp.node(m, "x").default_value = 10.0
        else:
            seq.val_keys(m, "x", [(f0 - 1, -10.0), (f0, x0), (f1, x1)], linear=True)
    if f1 <= f0:
        return o
    last = S["last"] or (f0 - 16, *S["park"])
    fa = max(last[0], f0 - 14)
    n = max(2, int((f1 - f0) // 2))
    fs = [f0 + (f1 - f0) * j / n for j in range(n + 1)]
    u0, u1 = curve[0][0], curve[-1][0]
    ys = [plot_xy(S, curve, u0 + (u1 - u0) * j / n)[1] for j in range(n + 1)]
    _k(S["gantry"], "location", [(fa, last[1]), (f0, x0), (f1, x1)], 0)
    _k(S["car"], "location", [(fa, last[2])] + list(zip(fs, ys)), 1)
    for (u, c), nxt in zip(cs, cs[1:] + [(u1, None)]):
        f = f0 + (f1 - f0) * (u - u0) / (u1 - u0)
        for nm, cc in (("red", RED), ("gold", GOLD)):
            cp._keys(cp.node(S["barrel"], nm), [(f, 1.0 if c == cc else 0.0)], constant=True)
    S["last"] = (f1, x1, ys[-1])
    return o


# ----------------------------------------------------------------------------- the force bars

LB0, LB1, LBMAX = 0.088, 0.358, 150.0


def build_force(name, col, M, loc=(0, 0, 0), yaw=0.0, scale=1.0, plate="COLUMN FORCE", color=GOLD, numbers=True, limit="75 LB", limit_at=75.0, cap_at=None, lb=0.0):
    """A tall column-force gauge, .20 wide x .45 high: an ivory scale to 150 pounds, a glass tube whose column rises."""
    M = dict(M)
    key = {tuple(RED): "mk_red", tuple(GOLD): "mk_gold", tuple(GREEN): "mk_green"}[tuple(color)]
    M["column"] = mark_mat(name + "_column", color, emit=0.75)
    k = Kit(name, col, M, loc, yaw, scale=scale)
    P = k.P
    W, H, zc = 0.200, 0.400, 0.232
    k.rects("wrinkle", [(W, H, 0.014, 0.085, 0, zc), (W, H, 0.014, -0.002, 0, zc), (W - 0.004, H - 0.004, 0.013, -0.006, 0, zc), (W - 0.018, H - 0.018, 0.009, -0.006, 0, zc), (W - 0.020, H - 0.020, 0.008, 0.0, 0, zc)], cap1=True, seg=8)
    k.rects("face_white", [(W - 0.019, H - 0.019, 0.006, -0.0004, 0, zc), (W - 0.019, H - 0.019, 0.006, 0.002, 0, zc)])
    k.rects("wrinkle", [(0.240, 0.150, 0.014, 0.0, 0, 0.036), (0.240, 0.150, 0.014, 0.018, 0, 0.036), (0.230, 0.140, 0.012, 0.026, 0, 0.036)], axis="Z", seg=8)
    for s in (-1, 1):
        P.box("wrinkle", (0.030, 0.050, 0.030), (s * 0.06, 0.040, 0.030))
    tx = 0.030
    dz = (LB1 - LB0) / LBMAX
    for v in range(0, 151, 5):
        big = v % 25 == 0
        LL, TT = (0.022, 0.0019) if big else (0.011, 0.0010)
        P.box("ink", (LL, 0.0002, TT), (tx - 0.024 - LL / 2, -0.0005, LB0 + v * dz))
        if big and numbers:
            k.text(str(v), 0.0150, (tx - 0.072, -0.0006, LB0 + v * dz), "ink")
    P.box("ink", (0.0014, 0.0002, LB1 - LB0 + 0.0019), (tx - 0.0235, -0.0005, (LB0 + LB1) / 2))
    if numbers:
        k.text("LB", 0.0130, (tx - 0.072, -0.0006, LB1 + 0.034), "ink")
    # the tube: a dark groove, brass end caps, glass
    P.box("plate", (0.036, 0.0010, LB1 - LB0 + 0.030), (tx, -0.0006, (LB0 + LB1) / 2 + 0.004))
    for z, h in ((LB0 - 0.010, 0.014), (LB1 + 0.016, 0.014)):
        P.lathe("brass", [(-h / 2, 0), (-h / 2, 0.0165), (h / 2 - 0.002, 0.0165), (h / 2, 0.0145), (h / 2, 0)], (tx, -0.014, z), (0, 0, 1), 48)
    P.lathe("pane", [(LB0 - 0.004, 0.0140), (LB1 + 0.010, 0.0140)], (tx, -0.014, 0), (0, 0, 1), 48, closed=False)
    if plate:
        cp._legend_plate(k, plate, 0.0098 if len(plate) > 9 else 0.0155, 0, 0.0525, -0.0004, w=0.168, h=0.0235 if len(plate) > 9 else 0.0290)
    k.finish()
    c = k.child("column", (tx, -0.014, LB0 - 0.003))                          # unit height: scaled along z
    C = Parts()
    C.lathe("column", [(0, 0), (0, 0.0108), (1, 0.0108), (1, 0)], axis=(0, 0, 1), seg=40)
    C.finish(name + "_column", col, M, c)
    p = k.child("pointer", (tx, -0.014, LB0))
    Q = Parts()
    Q.lathe("brass", [(-0.0030, 0), (-0.0030, 0.0128), (0.0030, 0.0128), (0.0030, 0)], axis=(0, 0, 1), seg=40)
    Q.lathe("plate", [(-0.0008, 0.0129), (-0.0008, 0.0131), (0.0008, 0.0131), (0.0008, 0.0129)], axis=(0, 0, 1), seg=40)
    Q.finish(name + "_pointer", col, M, p)

    def clamp(tag, v, text):
        """A mark clamped on the right edge: an arm across the tube at v pounds, and a flag outside the case."""
        e = k.child(tag, (W / 2 + 0.002, -0.006, LB0 + v * dz))
        q = Kit(f"{name}_{tag}", col, M, parent=e)
        x1 = tx - 0.022 - W / 2
        q.P.box("plate", (0.018, 0.030, 0.034), (-0.004, 0.010, 0))
        q.P.box("bright", (-x1, 0.0030, 0.0062), (x1 / 2, -0.026, 0.0028 if text else 0))
        q.P.box("bright", (0.0060, 0.030, 0.0100), (-0.008, -0.013, 0))
        q.P.lathe("brass", [(0, 0), (0, 0.007), (0.006, 0.0066), (0.006, 0)], (0.0, -0.005, 0), Y, 24)
        if text:
            cap = 0.0185
            w = cap * (0.90 * len(text) + 1.2)
            q.slab("brass", w + 0.003, 0.039, -0.0014, 0.0022, r=0.003, e=0.0003, cx=0.012 + w / 2)
            q.slab("card", w, 0.036, -0.0022, -0.0010, r=0.002, e=0.0003, cx=0.012 + w / 2)
            q.text(text, cap, (0.012 + w / 2, -0.0024, 0), "ink")
        else:
            q.P.box("bright", (0.046, 0.030, 0.010), (tx - W / 2, -0.014, 0.0052))     # the stop: a steel block over the tube
            for s in (-1, 1):
                q.P.lathe("bolt", [(0, 0), (0, 0.0042), (0.003, 0.0042), (0.003, 0)], (tx - W / 2 + s * 0.016, -0.029, 0.0052), Y, 6)
        q.finish(bevel={"bright": 0.0008})
        return e

    S = {"root": k.root, "column": c, "pointer": p, "center": (0, 0, zc * scale), "size": (0.24 * scale, 0.15 * scale, 0.432 * scale), "dz": dz, "col": col}
    S["limit"] = clamp("limit", limit_at, limit) if limit else None
    S["cap"] = clamp("cap", cap_at, None) if cap_at else None
    if S["limit"]:
        S["limit"].scale = (0.001,) * 3
    set_force(S, lb)
    return S


def _force(S, lb):
    return max(0.0035, 0.003 + lb * S["dz"]), LB0 + max(0.0, lb) * S["dz"]


def set_force(S, lb):
    a, b = _force(S, lb)
    S["column"].scale = (1, 1, a)
    S["pointer"].location.z = b


def key_force(S, frame, lb):
    """Column and pointer at `lb` pounds (0..150)."""
    a, b = _force(S, lb)
    e2f.key(S["column"], "scale", frame, a, 2)
    e2f.key(S["pointer"], "location", frame, b, 2)


def key_limit(S, frame, v):
    _grow(S["limit"], frame, v)


def key_cap(S, frame, v):
    _grow(S["cap"], frame, v)


def build_timer(name, col, M, loc=(0, 0, 0), yaw=0.0, h=0.052, seconds=0):
    """A bench timer: m:ss in warm-white seven-segment digits in a black case."""
    k = Kit(name, col, M, loc, yaw)
    w = cp._width(cp._cells("8:88"), h)
    W, H, d = w + 0.075, h * 1.7 + 0.050, 0.13
    zc = H / 2 + 0.010
    k.rects("wrinkle", [(W - 0.006, H - 0.006, 0.008, -d / 2, 0, zc), (W, H, 0.010, -d / 2 + 0.003, 0, zc), (W, H, 0.010, d / 2, 0, zc)])
    D = cp.display(k, "digits", f"{seconds // 60}:{seconds % 60:02d}", "8:88", h, (0, -d / 2, zc + 0.008), "seg_white")
    for s in (-1, 1):
        k.P.cyl("rubber", (s * W * 0.36, 0, 0), (s * W * 0.36, 0, 0.012), 0.010, 18)
        k.P.lathe("brass", [(0, 0), (0, 0.0095), (0.008, 0.0090), (0.010, 0.0075), (0.010, 0)], (s * W * 0.24, 0.0, zc + H / 2), (0, 0, 1), 32)
        k.screw(s * (W / 2 - 0.011), 0.022, 0.0032, -d / 2, "bright", s * 0.6)
    k.P.box("brass", (W * 0.5, 0.0008, 0.0016), (0, -d / 2 - 0.0003, 0.026))
    k.finish()
    return {"root": k.root, "display": D, "center": (0, 0, zc), "size": (W, d, H + 0.02), "col": col}


def key_timer(S, pts):
    """[(frame, seconds), ...]: runs steadily between the points, showing m:ss. Call it once."""
    steps, last = [], None
    for f in range(int(pts[0][0]), int(pts[-1][0]) + 1):
        s = int(_interp(pts, f) + 1e-6)
        if s != last:
            steps.append((f, f"{s // 60}:{s % 60:02d}"))
            last = s
    return cp.text_steps(S["display"], steps)


# ----------------------------------------------------------------------------- the stopwatch, the cap, the robot


def build_watch(name, col, M, loc=(0, 0, 0), yaw=0.0, scale=2.9, mark=3):
    """GPS Down's stopwatch with a 12-second dial (the long hand turns once in 12 SECONDS, 3 is a quarter turn); a small gold
    mark at `mark` seconds."""
    real = Kit.text

    def text(self, body, cap, loc_, *a, **kw):
        if body == "MINUTES":
            body = "SECONDS"
        elif body == "HOURS":
            body = "MINUTES"
        elif abs(cap - 0.0031) < 1e-9:
            body = str(int(body) // 5)
            cap = 0.0038
        return real(self, body, cap, loc_, *a, **kw)

    Kit.text = text
    try:
        S = cp.build_stopwatch(name, col, M, loc, yaw, 0.0, scale)
    finally:
        Kit.text = real
    if mark:
        r, a = 0.0245, 2 * PI * mark / 12
        e = e2f.empty(name + "_mark", (0, 0, 0), col)
        e.parent = S["body"]
        e.rotation_euler.y = a
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((x, -0.00060, z)) for x, z in ((0, r * 0.955), (-0.0013, r * 0.865), (0.0013, r * 0.865))])
        o = e2f._finish(name + "_markm", bm, col, 0, 0.0, [M["mk_gold"]])
        o.parent = e
    S["scale"] = scale
    return S


def set_watch(S, s):
    S["hand"].rotation_euler.y = 2 * PI * s / 12.0


def key_watch(S, f0, seconds=3.0, fps=30):
    """The hand starts at f0, runs in real time in fifth-second ticks and stops dead at `seconds`."""
    n = round(seconds * 5)
    pts = [(f0, 0.0)]
    for i in range(1, n + 1):
        f = f0 + i * fps / 5
        pts += [(f - 2, 2 * PI * (i - 1) / 60.0), (f, 2 * PI * i / 60.0)]
    _k(S["hand"], "rotation_euler", pts, 1)


def build_cap(name, col, M, loc=(0, 0, 0), yaw=0.0, scale=0.85):
    """A captain's cap: navy crown swept up at the front, black band with gold braid, blank gold badge, patent peak. Front -Y."""
    body = Kit(name, col, M, loc, yaw, scale=scale)
    k = body.sub("tipped", (0, 0, 0.0032), tilt=-4.5)        # it stands on its peak and the back of its band
    P = k.P
    N = 96

    def ring(rx, ry, z, rise=0.0, cy=0.0):
        """An oval ring; rise lifts its front."""
        out = []
        for i in range(N):
            a = 2 * PI * i / N
            x, y = rx * math.cos(a), ry * math.sin(a)
            f = max(0.0, -math.sin(a)) ** 1.5
            out.append((x, cy + y, z + rise * f))
        return out

    loft(P.bm("band"), [ring(0.0800, 0.0960, 0.006), ring(0.0845, 0.1005, 0.0052), ring(0.0850, 0.1010, 0.020), ring(0.0850, 0.1010, 0.046, 0.004), ring(0.082, 0.098, 0.048, 0.004)], cap0=False, cap1=False)
    crown = [(0.0845, 0.1005, 0.0455, 0.004, 0), (0.0885, 0.1040, 0.050, 0.008, 0), (0.1040, 0.1180, 0.064, 0.020, -0.001), (0.1185, 0.1310, 0.0755, 0.032, -0.002), (0.1235, 0.1355, 0.0810, 0.036, -0.002), (0.1248, 0.1368, 0.0835, 0.0375, -0.002),
             (0.1235, 0.1355, 0.0862, 0.0378, -0.002), (0.1180, 0.1300, 0.0885, 0.0360, -0.002), (0.0950, 0.1050, 0.0905, 0.0270, -0.001), (0.0600, 0.0660, 0.0900, 0.0150, 0), (0.0250, 0.0280, 0.0890, 0.0040, 0)]
    loft(P.bm("navy"), [ring(rx, ry, z, rs, cy) for rx, ry, z, rs, cy in crown], cap0=False)
    bm = P.bm("band")                                                         # the piping round the top edge
    pr = ring(0.1250, 0.1370, 0.0838, 0.0376, -0.002)
    P.sweep("band", pr + [pr[0]], 0.0013, 8, caps=False)
    # gold braid round the band: two cords
    for z in (0.020, 0.031):
        pr = ring(0.0858, 0.1018, z, 0.002)
        P.sweep("braid", pr + [pr[0]], 0.0016, 8, caps=False)
    # the peak: a crescent sloping down and out from the band
    bm = P.bm("patent")
    n, m = 48, 8
    top, bot = [], []
    for i in range(n + 1):
        a = math.radians(-90 + (-66 + 132 * i / n))
        w = math.cos(math.radians((-66 + 132 * i / n)) * 90 / 66) ** 0.75 if 0 < i < n else 0.0
        row_t, row_b = [], []
        for j in range(m + 1):
            u = j / m
            q = 0.062 * w * u
            x, y = (0.0845 + q * 0.75) * math.cos(a), (0.1005 + q) * math.sin(a)
            z = 0.0110 - 0.30 * q - 1.5 * q * q
            row_t.append(bm.verts.new((x, y, z + 0.0012)))
            row_b.append(bm.verts.new((x, y, z - 0.0012)))
        top.append(row_t)
        bot.append(row_b)
    for i in range(n):
        for j in range(m):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))
        bm.faces.new((top[i][m], top[i + 1][m], bot[i + 1][m], bot[i][m]))
    # strap and two buttons above the peak
    st = []
    for i in range(33):
        a = math.radians(-90 - 68 + 136 * i / 32)
        st.append((0.0885 * math.cos(a), 0.1048 * math.sin(a), 0.0165))
    P.sweep("braid", st, 0.0030, 10)
    for s in (-1, 1):
        a = math.radians(-90 + s * 68)
        c = Vector((0.0885 * math.cos(a), 0.1048 * math.sin(a), 0.0165))
        P.lathe("brass", [(0, 0), (0, 0.0062), (0.002, 0.0060), (0.0042, 0.0035), (0.0048, 0)], c, (math.cos(a), math.sin(a), 0), 28)
    # the badge blank: an oval boss in a wreath of leaves
    c, ax = Vector((0, -0.1135, 0.062)), Vector((0, -1, -0.62)).normalized()
    ux, uy, uz = ep.frame(ax)
    P.lathe("brass", [(-0.004, 0), (-0.004, 0.0115), (0.0008, 0.0115), (0.0026, 0.0095), (0.0034, 0.0060), (0.0036, 0)], c, ax, 40)
    side = Vector((1, 0, 0))
    upv = ax.cross(side).normalized()
    upv = upv if upv.z > 0 else -upv
    for i in range(18):
        t = math.radians(-90 + (i - 8.5) * 17)
        d = side * math.cos(t) + upv * math.sin(t)
        q = c + d * 0.0165 + ax * 0.0005
        tang = (-side * math.sin(t) + upv * math.cos(t)) * (1 if i > 8 else -1)
        P.lathe("braid", [(-0.0052, 0), (-0.0015, 0.0024), (0.0020, 0.0018), (0.0060, 0)], q, (tang + d * 0.45).normalized(), 10)
    k.finish()
    return {"root": body.root, "center": (0, 0, 0.06 * scale), "size": (0.25 * scale, 0.28 * scale, 0.125 * scale), "col": col}


def build_robot(name, col, M, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    """A tin wind-up robot, .17 tall: printed tin body, riveted seams, a key in its side. Front -Y."""
    M = dict(M)
    eye = M["eye"] = cp.glow_mat(name + "_eye", (0.20, 0.016, 0.010), RED, 1.6, 0.35)
    k = Kit(name, col, M, loc, yaw, scale=scale)
    P = k.P

    def tin(key, w, d, h, z, r=0.005, x=0.0, y=0.0):
        e = 0.0012
        k.rects(key, [(w - 2 * e, d - 2 * e, r, z, x, y), (w, d, r, z + e, x, y), (w, d, r, z + h - e, x, y), (w - 2 * e, d - 2 * e, r, z + h, x, y)], axis="Z", seg=6)

    for s in (-1, 1):
        tin("tin_red", 0.030, 0.046, 0.013, 0.0, 0.006, s * 0.019, -0.004)            # feet
        tin("tin_light", 0.019, 0.022, 0.032, 0.012, 0.004, s * 0.019)                # legs
        for z in (0.020, 0.028, 0.036):
            k.rects("tin", [(0.0202, 0.0232, 0.0045, z, s * 0.019, 0), (0.0202, 0.0232, 0.0045, z + 0.002, s * 0.019, 0)], axis="Z")
    tin("tin", 0.074, 0.046, 0.062, 0.043, 0.007)                                       # body
    k.rects("chrome", [(0.0752, 0.0472, 0.0072, 0.0455), (0.0752, 0.0472, 0.0072, 0.0475)], axis="Z")
    k.rects("chrome", [(0.0752, 0.0472, 0.0072, 0.1000), (0.0752, 0.0472, 0.0072, 0.1020)], axis="Z")
    f = -0.0232
    k.slab("tin_light", 0.050, 0.036, f - 0.0008, f + 0.001, r=0.004, e=0.0003, cz=0.074)
    P.lathe("chrome", [(0, 0.0085), (0, 0.0105), (0.0018, 0.0100), (0.0022, 0.0085)], (-0.010, f - 0.0008, 0.076), Y, 36)
    P.lathe("face_white", [(0.0002, 0), (0.0002, 0.0086), (0.0006, 0.0086), (0.0006, 0)], (-0.010, f - 0.0008, 0.076), Y, 32)
    for i in range(7):
        a = math.radians(-120 + 40 * i)
        P.box("ink", (0.0006, 0.0002, 0.0022), (-0.010 + math.sin(a) * 0.0068, f - 0.0015, 0.076 + math.cos(a) * 0.0068), rot=(0, a, 0))
    P.box("tin_red", (0.0009, 0.0005, 0.0070), (-0.0085, f - 0.0018, 0.0785), rot=(0, 0.55, 0))
    for i, key in enumerate(("tin_red", "brass", "tin")):
        P.lathe(key, [(0, 0), (0, 0.0032), (0.0020, 0.0028), (0.0026, 0)], (0.014, f - 0.0008, 0.085 - i * 0.0095), Y, 20)
    for sx in (-1, 1):
        for z in (0.052, 0.096):
            P.lathe("chrome", [(0, 0), (0, 0.0016), (0.0009, 0.0011), (0.0011, 0)], (sx * 0.031, f, z), Y, 14)
    P.lathe("chrome", [(0.104, 0), (0.104, 0.013), (0.108, 0.013), (0.111, 0.011), (0.111, 0)], seg=40)     # neck
    tin("tin_light", 0.052, 0.040, 0.040, 0.110, 0.007)                                 # head
    fh = -0.0202
    for s in (-1, 1):
        P.lathe("chrome", [(0, 0.0052), (0, 0.0072), (0.0022, 0.0066), (0.0026, 0.0052)], (s * 0.0125, fh, 0.135), Y, 32)
        P.lathe("eye", [(0, 0), (0, 0.0053), (0.0022, 0.0046), (0.0032, 0)], (s * 0.0125, fh, 0.135), Y, 28)
        P.lathe("tin_red", [(0, 0), (0, 0.0075), (0.004, 0.0075), (0.0065, 0.0045), (0.0065, 0)], (s * 0.026, 0, 0.131), (s, 0, 0), 28)   # ears
        P.lathe("chrome", [(0, 0), (0, 0.010), (0.006, 0.0095), (0.009, 0.006), (0.009, 0)], (s * 0.037, 0, 0.093), (s, 0, 0), 32)   # shoulders
        arm = [(s * 0.0465, 0, 0.093), (s * 0.0500, -0.002, 0.074), (s * 0.0500, -0.016, 0.060)]
        P.sweep("tin", ep.fillet([Vector(p) for p in arm], 0.008, 6), 0.0055, 18)
        c = Vector(arm[-1])
        P.lathe("chrome", [(0, 0), (0, 0.0072), (0.006, 0.0072), (0.006, 0)], c, Vector((0, -0.016, -0.014)).normalized(), 24)
        for q in (-1, 1):                                                            # a two-jaw claw
            P.beam("tin_red", c + Vector((q * 0.0052, -0.004, -0.0035)), c + Vector((q * 0.0045, -0.016, -0.014)), 0.0026, 0.0060)
    for i in range(5):                                                              # the grille
        P.box("plate", (0.0016, 0.0006, 0.0070), ((i - 2) * 0.0046, fh - 0.0001, 0.1195))
    P.box("chrome", (0.025, 0.0006, 0.0010), (0, fh - 0.0002, 0.1240))
    P.box("chrome", (0.025, 0.0006, 0.0010), (0, fh - 0.0002, 0.1150))
    P.cyl("chrome", (0, 0, 0.149), (0, 0, 0.166), 0.0011, 12)
    P.sphere("tin_red", (0, 0, 0.168), 0.0042, 20)
    P.lathe("chrome", [(0.1495, 0), (0.1495, 0.006), (0.1525, 0.0035), (0.1525, 0)], seg=28)
    # the wind-up key on its back, showing above the shoulder
    P.cyl("brass", (0.0, 0.022, 0.078), (0.0, 0.040, 0.078), 0.0024, 14)
    for s in (-1, 1):
        P.torus("brass", (s * 0.0085, 0.040, 0.078), Y, 0.0070, 0.0018, 28, 10)
    k.finish()
    return {"root": k.root, "eye": eye, "center": (0, 0, 0.085 * scale), "size": (0.11 * scale, 0.07 * scale, 0.172 * scale), "col": col}


def key_slide(S, a, b, way="in", side=1, dist=1.3):
    """Slide a prop along the bench: "in" from `side` (1 = right, -1 = left) to where it was built, or "out" to that side.
    `dist` meters is past the edge of every view here."""
    o = S["root"]
    home = S.setdefault("home", o.location.x)
    far = home + side * dist
    p = [(a, far), (b, home)] if way == "in" else [(a, home), (b, far)]
    for f, v in p:
        e2f.key(o, "location", f, v, 0)


# ----------------------------------------------------------------------------- the word


def build_word(name, col, M, loc=(0, 0, 0), yaw=0.0, word="MCAS", color=None):
    """An engraved plate on a stand with `word`; above it, on two wires, a blank speech-bubble card; the X (two strokes) crosses it."""
    k = Kit(name, col, M, loc, yaw)
    P = k.P
    k.rects("wrinkle", [(0.230, 0.110, 0.012, 0.0), (0.230, 0.110, 0.012, 0.014), (0.222, 0.102, 0.010, 0.020)], axis="Z", seg=8)
    b = k.sub("plate", (0, -0.012, 0.018), tilt=-9.0)
    w = max(0.20, 0.046 * (0.95 * len(word) + 1.0))
    b.rects("brass_plate", [(w, 0.088, 0.005, -0.0030, 0, 0.046), (w, 0.088, 0.005, 0.0030, 0, 0.046)])
    b.text(word, 0.046, (0, -0.00312, 0.046), "ink")
    for sx in (-1, 1):
        for sz in (0.011, 0.081):
            b.screw(sx * (w / 2 - 0.010), sz, 0.0032, -0.0030, "brass", sx * 0.6 + sz * 8)
    b.finish()
    cz, bw, bh = 0.228, 0.300, 0.150
    for s in (-1, 1):
        P.sweep("bright", ep.fillet([(s * 0.075, 0.032, 0.018), (s * 0.075, 0.032, cz + 0.02)], 0.01, 4), 0.0019, 12)
        P.box("plate", (0.014, 0.006, 0.020), (s * 0.075, 0.031, cz + 0.02))
    k.finish()

    def bubble(grow, y0, y1, key, q):
        r = 0.034 + grow
        W, H = bw / 2 + grow, bh / 2 + grow
        pts = []
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(11):
                t = PI / 2 * (i + j / 10)
                pts.append((sx * (W - r) + r * math.cos(t), sz * (H - r) + r * math.sin(t)))
            if i == 2:                                                       # the tail, pointing down at the plate
                g = grow
                pts += [(-0.052 - g * 0.9, -H), (-0.064 - g * 1.3, -H - 0.036 - g * 1.0), (-0.014 + g * 1.6, -H)]
        bm = q.P.bm(key)
        a = [bm.verts.new((x, y0, z)) for x, z in pts]
        c = [bm.verts.new((x, y1, z)) for x, z in pts]
        bm.faces.new(a)
        bm.faces.new(c)
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], c[j], c[i]))

    c = k.sub("card", (0, 0.022, cz), tilt=-6.0)
    bubble(0.0, 0.0, 0.004, "ink", c)
    bubble(-0.0045, -0.0006, 0.002, "card", c)
    c.finish()
    M = dict(M)
    M["cross"] = M["ink"] if color is None else mark_mat(name + "_cross", color)
    strokes = []
    for i, s in enumerate((1, -1)):                                            # top left -> bottom right, then the other
        x0, z0, x1, z1 = -s * 0.118, 0.056, s * 0.118, -0.056
        L, a = math.hypot(x1 - x0, z1 - z0), math.atan2(z1 - z0, x1 - x0)
        e = c.child(f"stroke{i}", (x0, -0.0035 - 0.0018 * i, z0))
        e.rotation_euler.y = -a
        q = Parts()
        q.box("cross", (L, 0.0016, 0.0135), (L / 2, 0, 0))
        q.finish(f"{name}_stroke{i}", col, M, e, bevel={"cross": 0.0005})
        strokes.append(e)
    return {"root": k.root, "strokes": strokes, "center": (0, 0, 0.16), "col": col}


def key_cross(S, a, b):
    """The X in two strokes between frames a and b (not there before a)."""
    m = (a + b) / 2
    for e, f0, f1 in zip(S["strokes"], (a, m), (m, b)):
        _k(e, "scale", [(f0, 0.001), (f1, 1.0)], 0)
        e2f.visible(e, int(round(f0)), None)
