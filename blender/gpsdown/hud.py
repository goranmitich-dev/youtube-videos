"""GPS Down (video 17, photoreal remake): the day bar and the on-screen words, as crisp mid-air graphics.

Both are New Glenn's approved label style (thin, flat, self-lit, seen only by the camera: seq.labels, "crisp"), with
the size, the depth and the riding with the camera worked out here, so a chapter only says what and when.

    import seq, hud
    cam = seq.shot_cam(scene, s, P0, push=0.06)          # 1. key the camera's WHOLE move first ...
    hud.daybar(cam, scene, s.a, s.b, 1)                   # 2. ... then the bar and the words
    hud.words(cam, s.a, s.text, [f0, f1, f2], bar=True)
    hud.check(scene)                                      # 3. at the end of the scene: prints HUD HIDDEN / HUD OUTSIDE

Positions are fractions of the frame HEIGHT from the middle of the picture (y 0.5 = top edge, x +-0.889 = the sides);
`cap` is the height of a capital letter in the same unit (0.045 = 49 px at 1080p). See each function's docstring.

How it stays sharp and in front: everything hangs on an empty whose scale is the frame's height at its depth. That
depth follows the camera's focus distance frame by frame, as near to the camera as the aperture allows (blur under
about 1 px), so on a wide aperture (f/2 close up) the words stand almost at the target and a tall prop in front can
hide them: that is what check() is for.

Demo:  blender -b --factory-startup -P blender/gpsdown/hud.py -- out/gpsdown/r3d/sets/hud/table.blend --state TABLE
States TABLE, DESK, SPACE; the frames worth a still are printed as "FRAMES ..." (table DEMO).
"""
import math
import os
import re
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402

SENSOR_H = seq.SENSOR_H
ASPECT = 16 / 9
CAP = 0.045                    # a capital letter, of the frame height (49 px at 1080p)
CAP_MIN = 0.036                # a long line may shrink to this (39 px) before it is split
WIDTH = 0.88                   # of the frame width
BLUR_PX = 1.2                  # the most the lens may blur the letters, at 1920 wide
CHECK_POINTS = 41              # rays check() sends to each line

GOLD = (1.0, 0.40, 0.0)        # REAL (deep: AgX washes a bright pale color out to gray on a sky; test 17:45)
PALE = (0.05, 0.27, 1.0)       # SCENARIO, REPLAY (reads as a clear light blue once rendered)
INK = (0.008, 0.012, 0.025)
INK_GOLD = (0.32, 0.07, 0.0)    # the same two on a bright wall, where the pale ones would vanish (burnt orange: test 18:50)
INK_BLUE = (0.012, 0.085, 0.36)
TAGS = {"REAL": (GOLD, INK_GOLD), "SCENARIO": (PALE, INK_BLUE), "REPLAY": (PALE, INK_BLUE)}
DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY", "MONDAY"]


# ----------------------------------------------------------------------------- measuring

_measured = {}


def measure(body):
    """(width, capital height) of one line of crisp letters at Blender letter size 1. Measured in a scene of its own,
    so a heavy set is not evaluated for it."""
    if body not in _measured:
        sc = bpy.data.scenes.new("hud_measure")
        dims = []
        for s in (body, "H"):
            cu = bpy.data.curves.new("hud_measure", "FONT")
            cu.body = s
            cu.font = bpy.data.fonts.load(e2f.FONT_BOLD, check_existing=True)
            cu.size, cu.space_character = 1.0, 1.05
            ob = bpy.data.objects.new("hud_measure", cu)
            sc.collection.objects.link(ob)
            dims.append((ob, cu))
        sc.view_layers[0].update()
        _measured[body] = (dims[0][0].dimensions.x, dims[1][0].dimensions.y)
        for ob, cu in dims:
            bpy.data.objects.remove(ob)
            bpy.data.curves.remove(cu)
        bpy.data.scenes.remove(sc)
    return _measured[body]


def line_width(body, cap):
    """The width of a line, in the unit of `cap`."""
    w, h = measure(body)
    return w * cap / h


def fit(body, cap, room):
    """Break one part into lines and choose its size: ([lines], cap). Whole at `cap` if it fits in `room`; smaller,
    down to CAP_MIN, if that is enough; otherwise in two (then three ...) at the space that leaves the lines most even."""
    tokens = body.split(" ")
    for n in range(1, len(tokens) + 1):
        lines = _split(tokens, n)
        widest = max(line_width(s, 1.0) for s in lines)
        c = min(cap, room / widest)
        if c >= CAP_MIN - 1e-6:
            return lines, c
    print("HUD TOO LONG", repr(body))
    return lines, c


def _split(tokens, n):
    if n == 1:
        return [" ".join(tokens)]
    best = None
    for i in range(1, len(tokens) - n + 2):
        rest = _split(tokens[i:], n - 1)
        cand = [" ".join(tokens[:i])] + rest
        w = max(line_width(s, 1.0) for s in cand)
        if best is None or w < best[0]:
            best = (w, cand)
    return best[1]


# ----------------------------------------------------------------------------- the camera, without evaluating the scene


class _Lens:
    """The camera's numbers at any frame, read from its keys (a frame_set on a heavy set takes a second)."""

    def __init__(self, cam):
        self.rig = getattr(cam, "rig", cam)
        self.scene = getattr(cam, "scene", None) or bpy.context.scene
        self.cam, self.data, self.pivot = self.rig.cam, self.rig.cam.data, self.rig.pivot
        self.curves = {}
        for idb in (self.cam, self.data, self.pivot):
            for fc in seq.fcurves(idb):
                self.curves[(idb.name_full, type(idb).__name__, fc.data_path, fc.array_index)] = fc

    def get(self, idb, path, frame, index=0):
        fc = self.curves.get((idb.name_full, type(idb).__name__, path, index))
        if fc:
            return fc.evaluate(frame)
        v = idb.path_resolve(path)
        return v[index] if hasattr(v, "__len__") else v

    def arm(self, frame):
        return Vector([self.get(self.cam, "location", frame, i) for i in range(3)])

    def lens(self, frame):
        return self.get(self.data, "lens", frame)

    def focus(self, frame):
        """Meters to the plane in focus (the pivot's distance on an e2f.Rig)."""
        d = self.data.dof
        if d.use_dof and d.focus_object is None:
            return self.get(self.data, "dof.focus_distance", frame)
        if d.use_dof and d.focus_object is not self.pivot:
            self.scene.frame_set(int(frame))
            m = self.cam.matrix_world
            return max(0.01, -(m.inverted() @ d.focus_object.matrix_world.translation).z)
        return self.arm(frame).length

    def shift(self, frame):
        """How far the picture's middle lies off the lens axis, in frame heights."""
        return Vector((self.get(self.data, "shift_x", frame), self.get(self.data, "shift_y", frame), 0)) * ASPECT

    def near(self, frames, most):
        """How far in front of the focus plane letters may stand (fraction of the distance) and stay sharp."""
        n = most
        for f in frames:
            s = self.focus(f)
            if self.data.dof.use_dof:
                mm, lens = s * 1000, self.lens(f)
                k = lens / self.get(self.data, "dof.aperture_fstop", f) * lens / max(1.0, mm - lens) / 36.0 * 1920
                r = BLUR_PX / max(k, 1e-9)
                n = min(n, r / (1 + r))
            n = min(n, max(0.0, 1 - 4 * self.data.clip_start / s))
        return n

    def matrix(self, frame):
        """The camera's world matrix, from the rig's own geometry (pivot free of parents)."""
        p = Vector([self.get(self.pivot, "location", frame, i) for i in range(3)])
        at = p + Matrix.Rotation(self.get(self.pivot, "rotation_euler", frame, 2), 3, "Z") @ self.arm(frame)
        q = (p - at).to_track_quat("-Z", "Y")
        return Matrix.Translation(at) @ q.to_matrix().to_4x4()

    def place(self, frame, near):
        """(location in the camera's space, frame height there) of the picture's middle, `near` in front of the focus."""
        d = self.focus(frame) * (1 - near)
        fh = d * SENSOR_H / self.lens(frame)
        return self.shift(frame) * fh + Vector((0, 0, -d)), fh


def _samples(a, b, step=3):
    return sorted(set(range(int(a), int(b) + 1, step)) | {int(b)})


def _riding_root(L, name, a, b, near, col):
    """An empty on the camera whose unit is the frame height: whatever hangs on it keeps its place in the picture."""
    root = e2f.empty(name, col=col)
    root.parent = L.cam
    moves = [k.co.x for fc in L.curves.values() for k in fc.keyframe_points]          # nothing changes outside the camera's keys
    a, b = max(a, min(moves, default=a)), min(b, max(moves, default=a))
    pts = []
    for f in _samples(min(a, b), b):
        loc, fh = L.place(f, near)
        pts.append((f, tuple(loc), fh))
    loc, fh = pts[0][1:]
    root.location, root.scale = loc, (fh, fh, fh)
    root.rotation_euler = (0, 0, 0)
    if any(abs(p[2] - fh) > 1e-5 * fh or (Vector(p[1]) - Vector(loc)).length > 1e-5 * fh for p in pts):
        for i, (f, p, s) in enumerate(pts):
            if 0 < i < len(pts) - 1 and pts[i - 1][1:] == (p, s) == pts[i + 1][1:]:
                continue
            e2f.key(root, "location", f, p)
            e2f.key(root, "scale", f, (s, s, s))
        seq.set_linear(root)
    return root


# ----------------------------------------------------------------------------- letters


def _paint(color):
    if color is None:
        return seq.label_mat()
    return bpy.data.materials.get("hud_%02x%02x%02x" % tuple(int(255 * c) for c in color)) or \
        e2f.mat_plain("hud_%02x%02x%02x" % tuple(int(255 * c) for c in color), color)


def _letters(name, body, cap, parent, x, y, align, color, edge, col):
    """One crisp line on a frame-height empty; (x, y) is the middle of its capitals' height."""
    _, h = measure(body)
    t = seq._crisp_line(name, body, cap / h, col, _paint(color), align, edge)
    t.parent = parent
    t.location = (x, y - cap / 2, 0)
    t.rotation_euler = (0, 0, 0)
    t["hud"] = 1
    for o in t.children:
        o["hud"] = 1
    return t


def _spans(obj, spans, end):
    """Render obj (and what hangs on it) only in the spans [(first, end), ...]."""
    spans = [s for s in spans if s[1] > s[0]]
    for o in [obj] + list(obj.children_recursive):
        for p in ("hide_render", "hide_viewport"):
            if not spans:
                setattr(o, p, True)
                continue
            if spans[0][0] > 0:
                e2f.key(o, p, spans[0][0] - 1, True)
            for s, e in spans:
                e2f.key(o, p, s, False)
                e2f.key(o, p, e, True)


# ----------------------------------------------------------------------------- the words


def words(cam, frame, text, show, hide=None, ink=False, edge=0.0, x=0.0, y=None, cap=CAP, bar=False, tagline=False,
          follow=None, cut=False, align="CENTER", width=WIDTH, gap=1.65, near=None, col=None, name=None):
    """A shot's on-screen words. Returns the text objects, one per line on the screen, top to bottom.

    text: the storyboard's words; " · " starts a new line. Or a list of parts. A first part that is exactly REAL is
      gold, SCENARIO or REPLAY pale blue (deep gold and deep blue with ink).
    show: the frame the words scale in at (10 frames), or a list with one frame per part of `text` (also for the
      parts bar=True leaves out). hide: the frame they are gone by (8 frames to scale out); cut=True: they vanish on that
      frame, for a shot boundary: hide=shot.b, cut=True. None = they stay, also in later shots: give one.
    ink: dark letters, for the bright TABLE and DESK rooms. edge: outline, 0.05 is plenty (bright or busy background).
    x, y: the anchor. y = the middle of the first line's capitals (default 0.40, or 0.30 with bar=True). align LEFT,
      CENTER or RIGHT about x: LEFT x=-0.82, RIGHT x=0.82 are the margins.
    cap: a capital's height, never under 0.045 unless you ask; a part too long for `width` (of the frame width, and
      never past the margins) shrinks to 0.036 at the least, then breaks at a middle space. gap: line pitch in caps.
    bar: a day bar is on screen: start below it and leave out what it says already ("DAY 2", "WEDNESDAY"). Give the
      bar's tag instead of True (bar="REPLAY") to leave that word out too.
    tagline: the colored tag and the next part share the first line ("REAL · 2016"): saves a row on four-part texts.
    frame: where the camera is measured from when the words stand still in the scene.
    follow: True = ride with the camera; False = stand still in the scene; None (default) = stand still if the
      camera's move keeps them in place and in size until `hide`, else ride.
    near: 0..1, how far they stand from the focus plane toward the camera (default: as much as stays sharp)."""
    L = _Lens(cam)
    parts = text.split(" · ") if isinstance(text, str) else list(text)
    shows = list(show) if isinstance(show, (list, tuple)) else [show] * len(parts)
    if len(shows) != len(parts):
        raise ValueError(f"words: {len(parts)} parts but {len(shows)} show frames: {parts}")
    rows = list(zip(parts, shows))
    if bar:
        if isinstance(bar, str) and rows[0][0] == bar:
            rows = rows[1:]
        rows = [r for r in rows if not (re.fullmatch(r"DAY \d", r[0]) or r[0] in DAYS)]
    if len(rows) > 1 and re.fullmatch(r"\d", rows[0][0]):       # "1 · CHECK THE UPLOAD": the fix number leads its line
        rows = [(f"{rows[0][0]} · {rows[1][0]}", rows[1][1])] + rows[2:]
    if not rows:
        return []
    name = name or f"words_{int(frame)}_{re.sub('[^A-Za-z0-9]+', '_', rows[-1][0])[:18]}"
    colors = TAGS.get(rows[0][0])
    tag_color = colors[1 if ink else 0] if colors else None
    base = INK if ink else None
    half = ASPECT * WIDTH / 2
    room = {"CENTER": 2 * (half - abs(x)), "LEFT": half - x, "RIGHT": half + x}[align]
    room = min(room, ASPECT * width)
    y = y if y is not None else (0.30 if bar else 0.40)

    # lay out: (body, x, middle y, cap, align, color, show)
    out_rows, yy, last_cap = [], y, None
    i = 0
    while i < len(rows):
        body, f = rows[i]
        if i == 0 and tagline and tag_color and len(rows) > 1:
            tag, rest, f1 = body, rows[1][0], rows[1][1]
            c = min(cap, room / line_width(f"{tag} · {rest}", 1.0))
            if c >= CAP_MIN:
                wt, w = line_width(tag + " ·", c) + 0.92 * c, line_width(rest, c)
                x0 = {"CENTER": x - (wt + w) / 2, "LEFT": x, "RIGHT": x - wt - w}[align]
                out_rows += [(tag + " ·", x0, yy, c, "LEFT", tag_color, f), (rest, x0 + wt, yy, c, "LEFT", base, f1)]
                last_cap, i = c, 2
                continue
        lines, c = fit(body, cap, room)
        for s in lines:
            if last_cap is not None:
                yy -= gap * (last_cap + c) / 2
            out_rows.append((s, x, yy, c, align, (tag_color or base) if i == 0 else base, f))
            last_cap = c
        i += 1
    if yy < -0.26:
        print("HUD LOW (into the captions)", name, round(yy, 3))

    first = min(f for _, f in rows)
    end = hide if hide is not None else max(first + 150, frame)
    frames = _samples(min(first, frame), end, 6)
    if L.pivot.parent is not None or L.cam.parent is not L.pivot:
        follow = True if follow is None else follow
    n = near if near is not None else L.near(frames, 0.45)
    grow = 1.0
    if follow is None:
        grow = _stands(L, frame, frames, n, out_rows)
        follow = grow is None
        grow = grow or 1.0
    if follow:
        n = near if near is not None else L.near(frames, 0.8)
        last = end if hide is not None else L.scene.frame_end
        root = _riding_root(L, name + "_root", min(first, frame), last, n, col)
    else:
        root = e2f.empty(name + "_root", col=col)
        m, _ = seq.Cam.view(_AsCam(L), frame)
        loc, fh = L.place(frame, n)
        root.matrix_world = Matrix.Translation(m @ loc) @ m.to_quaternion().to_matrix().to_4x4() @ Matrix.Scale(fh, 4)
    root["hud_cam"] = L.cam.name
    out = []
    for k, (body, lx, ly, c, al, color, f) in enumerate(out_rows):
        t = _letters(f"{name}_{k}", body, c * grow, root, lx, ly, al, color, edge, col)
        t["hud_cap"], t["hud_from"], t["hud_to"] = c * grow, int(f) + 10, int(end)
        seq.appear(t, f)
        if hide is not None:
            seq.cut_off(t, hide) if cut else seq.vanish(t, hide)
        out.append(t)
    return out


class _AsCam:
    def __init__(self, L):
        self.scene, self.rig = L.scene, L.rig


def _stands(L, frame, frames, near, rows):
    """Can words that stand still in the scene keep their place and size over `frames`? The factor that makes up for the
    smallest they get, or None (they have to ride)."""
    m0 = L.matrix(frame)
    loc, fh = L.place(frame, near)
    corners = []
    for body, lx, ly, c, al, _, _ in rows:
        w = line_width(body, c)
        x0 = {"CENTER": lx - w / 2, "LEFT": lx, "RIGHT": lx - w}[al]
        corners += [(x0, ly), (x0 + w, ly)]
    small = 1.0
    for f in frames:
        inv = L.matrix(f).inverted()
        sh, lens = L.shift(f), L.lens(f)
        for cx, cy in corners:
            p = inv @ (m0 @ (loc + Vector((cx * fh, cy * fh, 0))))
            if p.z > -1e-6:
                return None
            here = -p.z * SENSOR_H / lens
            px, py = p.x / here - sh.x, p.y / here - sh.y
            if abs(px - cx) > 0.05 or abs(py - cy) > 0.035 or abs(px) > ASPECT * 0.47 or py > 0.46:
                return None
            small = min(small, fh / here)
    return 1.0 / small if small > 0.96 else None


# ----------------------------------------------------------------------------- the day bar

PIP_W, PIP_H, PIP_GAP = 1.30, 0.40, 0.32          # in caps


def rewind(a, start=7, end=0, step=3):
    """The `day` list of a rewind (or a fast run): from `start` to `end`, a day every `step` frames, first change at a."""
    k = 1 if end > start else -1
    return [(a + step * i, d) for i, d in enumerate(range(start, end + k, k))]


def _plate(name, w, h, mat, parent, x, y, z, col):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0, -h / 2, 0), (w, -h / 2, 0), (w, h / 2, 0), (0, h / 2, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(mat)
    o = e2f.link(bpy.data.objects.new(name, me), col)
    o.parent = parent
    o.location = (x, y, z)
    o["hud"] = 1
    return seq.camera_only(o)


def daybar(cam, scene, a, b, day, line=None, tag=None, replay=False, big=False, all_lit=False, pop=None, ink=False, edge=0.0,
           x=-0.82, y=0.435, cap=0.046, near=None, col=None, name=None):
    """The video's day bar, riding with the camera at the top left on frames a .. b-1. One call per shot (per camera):
    the next shot's call carries on where this one stops, without a jump. Returns {"root", "group", "lines", "pips", "tag"}.

    day: 0..7 (the pips before it are pale blue, its own is bright, the rest are dim), or [(frame, day), ...] to change on
      frames (the first entry holds from a); rewind() makes such a list.
    line: the words beside the tag; default "DAY 1 · TUESDAY" (it changes with the day). A given line stays as it is.
    tag: "SCENARIO" or "REPLAY" (or replay=True), pale blue in front of the line.
    big: True = large in the middle, holds to a+30 and is settled top left at a+48; or (hold_until, settled) as frames.
    all_lit: True = all eight pips bright; a frame = they light one after another from that frame, 3 frames apart.
    pop: scale in over 8 frames at a (default: only when big). ink, edge: as in words().
    x, y: the line's left end and the middle of its capitals; cap: its capitals' height (0.046 = 50 px).
    To move the bar otherwise, key "group" (location and scale, in frame heights; its origin is the line's left end)."""
    L = _Lens(cam)
    days = [(a, day)] if isinstance(day, int) else sorted(day)
    days = [(max(a, f), d) for f, d in days]
    days[0] = (a, days[0][1])
    tag = "REPLAY" if replay else tag
    name = name or f"daybar_{a}"
    n = near if near is not None else L.near(_samples(a, b, 6), 0.8)
    root = _riding_root(L, name + "_root", a, b, n, col)
    root["hud_cam"] = L.cam.name
    group = e2f.empty(name + "_group", col=col)
    group.parent = root
    group.location, group.rotation_euler = (x, y, 0), (0, 0, 0)

    base = INK if ink else None
    out = {"root": root, "group": group, "lines": [], "pips": [], "tag": None}
    left = 0.0
    if tag:
        out["tag"] = _letters(name + "_tag", tag, cap, group, 0, 0, "LEFT", TAGS[tag][1 if ink else 0], edge, col)
        left = line_width(tag, cap) + 0.75 * cap
    segs = [(f, days[i + 1][0] if i + 1 < len(days) else b, d) for i, (f, d) in enumerate(days)]
    texts = [(a, b, line)] if line else [(s, e, f"DAY {d} · {DAYS[d]}") for s, e, d in segs]
    for i, (s, e, body) in enumerate(texts):
        out["lines"].append(_letters(f"{name}_line{i}", body, cap, group, left, 0, "LEFT", base, edge, col))
    wide = left + max(line_width(t[2], cap) for t in texts)

    # the pips: a dim plate each, with a pale (past) and a bright (today) one over it
    dim = seq.flat_mat("hud_pip_dim_ink", INK, 1.0, alpha=0.36) if ink else seq.flat_mat("hud_pip_dim", (0.62, 0.72, 0.90), 1.0, alpha=0.30)
    past = seq.flat_mat("hud_pip_past_ink", INK_BLUE, 1.0) if ink else seq.flat_mat("hud_pip_past", PALE, 1.0)
    today = seq.flat_mat("hud_pip_today_ink", INK, 1.0) if ink else seq.flat_mat("hud_pip_today", seq.LABEL_WARM, seq.LABEL_GLOW)
    rim = seq.flat_mat("lab_rim_pale", (0.86, 0.86, 0.84), 1.0) if ink else seq.flat_mat("lab_rim_dark", (0.004, 0.004, 0.005), 1.0)
    w, h, g = PIP_W * cap, PIP_H * cap, PIP_GAP * cap
    py = -1.35 * cap
    lit_at = [None] * 8 if all_lit is False else [a if all_lit is True else all_lit + 3 * i for i in range(8)]
    plates = []
    for i in range(8):
        px = i * (w + g)
        if edge:
            r = edge * cap * 1.6
            plates.append((_plate(f"{name}_rim{i}", w + 2 * r, h + 2 * r, rim, group, px - r, py, -0.03 * cap, col), [(a, b)]))
        plates.append((_plate(f"{name}_pip{i}", w, h, dim, group, px, py, 0, col), [(a, b)]))
        full = lit_at[i] if lit_at[i] is not None else b
        was = [(s, min(e, full)) for s, e, d in segs if i < d]
        now = [(s, min(e, full)) for s, e, d in segs if i == d] + ([(max(a, full), b)] if full < b else [])
        o1 = _plate(f"{name}_past{i}", w, h, past, group, px, py, 0.01 * cap, col)
        o2 = _plate(f"{name}_today{i}", w, h, today, group, px, py, 0.02 * cap, col)
        plates += [(o1, was), (o2, now)]
        out["pips"].append({"past": o1, "today": o2})

    for o, spans in plates:
        _spans(o, _merge(spans), b)
    for t, (s, e, _) in zip(out["lines"], texts):
        _spans(t, [(s, e)], b)
    if out["tag"]:
        _spans(out["tag"], [(a, b)], b)
    for o in out["lines"] + ([out["tag"]] if out["tag"] else []):
        o["hud_cap"], o["hud_from"], o["hud_to"] = cap, int(a) + (0 if not (big or pop) else 30 if big in (True, False) else int(big[0] - a)), int(b)

    S = 1.0
    if big:
        hold_to, settled = (a + 30, a + 48) if big is True else big
        S = min(0.085 / cap, 0.80 * ASPECT / wide)
        top, bottom = 0.5 * cap, py - h / 2
        at = (-wide * S / 2, 0.12 - S * (top + bottom) / 2, 0)
        for f, p, s in ((hold_to, at, S), (settled, (x, y, 0), 1.0)):
            e2f.key(group, "location", f, p)
            e2f.key(group, "scale", f, (s, s, s))
        group.location, group.scale = at, (S, S, S)
    if pop or (pop is None and big):
        if big:                                             # grow about the bar's own middle, not its left end
            mid = (0, 0.12, 0)
            e2f.key(group, "location", a, mid)
            e2f.key(group, "location", a + 8, at)
        e2f.key(group, "scale", a, (0.001,) * 3)
        e2f.key(group, "scale", a + 8, (S, S, S))
    return out


def _merge(spans):
    out = []
    for s, e in sorted(x for x in spans if x[1] > x[0]):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(e, out[-1][1]))
        else:
            out.append((s, e))
    return out


# ----------------------------------------------------------------------------- the check


def check(scene, verbose=False):
    """Look at every line of the scene from its own camera, once in and once just before it leaves, and print what is
    wrong: HUD HIDDEN (something stands in front of it), HUD OUTSIDE (past the frame's edge), HUD SMALL (capitals under
    3.6% of the frame height). See-through things and volume boxes count as standing in front: judge those by eye.
    Returns the number of complaints. Call it last; it steps through one or two frames a line."""
    items = {}
    for o in scene.objects:
        if "hud_cap" not in o:
            continue
        r = o
        while r.parent is not None and "hud_cam" not in r:
            r = r.parent
        a, b = o["hud_from"], o["hud_to"]
        for f in {min(a, b - 1), max(a, b - 9)}:
            items.setdefault(f, []).append((o, bpy.data.objects[r["hud_cam"]]))
    bad = 0
    for f in sorted(items):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for o, cam in items[f]:
            if o.hide_render:
                continue
            m, inv = cam.matrix_world, cam.matrix_world.inverted()
            box = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo, hi = Vector([min(c[i] for c in o.bound_box) for i in range(3)]), Vector([max(c[i] for c in o.bound_box) for i in range(3)])
            sh = Vector((cam.data.shift_x, cam.data.shift_y)) * ASPECT
            cap_px = 0
            for p in box:
                q = inv @ p
                fh = -q.z * SENSOR_H / cam.data.lens
                u, v = q.x / fh - sh.x, q.y / fh - sh.y
                if abs(u) > ASPECT / 2 or abs(v) > 0.5:
                    bad += 1
                    print(f"HUD OUTSIDE f{f} {o.name} {o.data.body!r} at ({u:.2f}, {v:.2f})")
                    break
            c = measure(o.data.body)[1] * o.data.size * o.matrix_world.to_scale().y / fh
            cap_px = c * 1080
            if c < CAP_MIN - 5e-4:
                bad += 1
                print(f"HUD SMALL f{f} {o.name} {o.data.body!r} capitals {cap_px:.0f} px")
            hidden = {}
            for i in range(CHECK_POINTS):
                p = o.matrix_world @ Vector((lo.x + (hi.x - lo.x) * i / (CHECK_POINTS - 1), (lo.y + hi.y) / 2, hi.z))
                start, d = m.translation.copy(), p - m.translation
                reach, d = d.length * 0.9999, d.normalized()
                start += d * cam.data.clip_start
                reach -= cam.data.clip_start
                for _ in range(8):                          # past the other words and what only the viewport shows
                    ok, at, _, _, ob, _ = scene.ray_cast(dg, start, d, distance=max(reach, 1e-6))
                    if not ok or not ("hud" in ob or ob.hide_render):
                        break
                    step = (at - start).length + 1e-4
                    start, reach = start + d * step, reach - step
                    ok = False
                    if reach <= 0:
                        break
                if ok:
                    hidden[ob.name] = hidden.get(ob.name, 0) + 1
            if hidden:
                bad += 1
                print(f"HUD HIDDEN f{f} {o.name} {o.data.body!r} behind {hidden} (of {CHECK_POINTS} points)")
            elif verbose:
                print(f"HUD ok f{f} {o.name} {o.data.body!r} capitals {cap_px:.0f} px")
    print("HUD CHECK", bad, "complaints")
    return bad


# ----------------------------------------------------------------------------- the demo

DEMO = {"TABLE": [35, 60, 100, 150, 210], "DESK": [40, 100, 150, 210], "SPACE": [20, 39, 60, 110, 170, 230, 290, 350]}


def _demo_table(scene):
    import table
    table.STATES["FLIGHTS"]()
    P = seq.pose((0.07, -0.04, 0.27), 92, 2.05, 0.30, lens=50, fstop=2.0)
    c1 = seq.Cam(scene, "t1", lens=50, fstop=2.0).cut(0).drift(0, 119, P, seq.nudge(P, push=0.10, orbit=6))
    daybar(c1, scene, 0, 120, 1, big=(26, 44), ink=True)
    words(c1, 60, "SCENARIO · DAY 1 · TUESDAY MORNING · PAST WHAT A RECEIVER CAN HIDE", [46, 46, 48, 80], hide=120, cut=True, bar=True, ink=True)
    c2 = seq.Cam(scene, "t2", lens=50, fstop=2.0).cut(120).drift(120, 179, P, seq.nudge(P, push=0.02))
    words(c2, 120, "REAL · 2014 · ABOUT 40% OF ONE NETWORK'S RECEIVERS FROZE", 122, hide=180, cut=True, ink=True, edge=0.05)
    c3 = seq.Cam(scene, "t3", lens=50, fstop=2.0).cut(180).drift(180, 239, P, seq.nudge(P, push=0.15, orbit=20))
    words(c3, 180, "SCENARIO · DAY 7 · MONDAY · GPS IS BACK", 182, hide=240, cut=True, bar=True, edge=0.05)
    daybar(c3, scene, 180, 240, 7, edge=0.05)


def _demo_desk(scene):
    import desk
    desk.daylight_world(scene)
    desk.build_desk("HERO")
    v = desk.VIEWS["HERO"][1][0]
    P = seq.pose(v[1], v[2], v[3], v[4])
    c1 = seq.Cam(scene, "d1", lens=32, fstop=5.6).cut(0).drift(0, 119, P, seq.nudge(P, push=0.08))
    words(c1, 0, "REAL · 2016 REVIEW · CHECK THE DATA \"PRIOR TO THE MOMENT THE DATA ARE UPLOADED\"", [2, 4, 12], hide=119, ink=True, edge=0.05, tagline=True)
    c2 = seq.Cam(scene, "d2", lens=60, fstop=5.6, shift=-0.03).cut(120)
    q = desk.VIEWS["QUOTE"][1][0]
    P = seq.pose(q[1], q[2], q[3] * 1.5, q[4] * 1.5)
    c2.drift(120, 179, P, seq.nudge(P, push=0.06))
    words(c2, 120, "REPLAY · MONDAY, 4:30 p.m.", 122, hide=180, cut=True, ink=True, edge=0.05, bar=True)
    daybar(c2, scene, 120, 180, 0, replay=True, ink=True, edge=0.05)
    c3 = seq.Cam(scene, "d3", lens=60, fstop=5.6, shift=-0.03).cut(180).drift(180, 239, P, seq.nudge(P, push=0.06))
    words(c3, 180, "\"SUCH A CATASTROPHIC FAILURE HAS NEVER HAPPENED BEFORE, MAKING THE OUTCOME UNPREDICTABLE\"", 182, hide=240, cut=True, edge=0.05)


def _demo_space(scene):
    import craft
    seq.fix_path()
    craft.build_craft("STATION", scene)
    v = craft.VIEWS["STATION"][0]
    P = seq.pose(*v[1:5], lens=v[5])
    clip = craft.CLIP["STATION"]

    def cam(n, a, b, **move):
        return seq.Cam(scene, n, lens=v[5], fstop=None, clip=clip).cut(a).drift(a, b - 1, P, seq.nudge(P, **move))
    c = cam("s1", 0, 80, push=0.25, orbit=12)
    daybar(c, scene, 0, 80, 0, big=True, tag="SCENARIO")
    c = cam("s2", 80, 140, push=0.1)
    daybar(c, scene, 80, 140, [(80, 0), (100, 1)])
    words(c, 80, "BY TOMORROW: EVERY GPS SATELLITE", 84, hide=140, cut=True, bar=True)
    c = cam("s3", 140, 200, orbit=25)
    words(c, 140, "REAL · REPORTED 2015 · EAST COAST TERMINAL · 2 CRANES STOPPED, 2 DEGRADED · 7 HOURS", 142, hide=200, cut=True, tagline=True)
    c = cam("s4", 200, 260, push=0.05)
    daybar(c, scene, 200, 260, rewind(206), replay=True)
    words(c, 200, "REPLAY · ALL FIVE FIXES IN PLACE", 202, hide=260, cut=True, bar="REPLAY")
    c = cam("s5", 260, 320, push=0.05)
    daybar(c, scene, 260, 320, 1, all_lit=266)
    words(c, 260, "SCENARIO · CALL IT A WEEK", 262, hide=320, cut=True, bar=True)
    c = cam("s6", 320, 380, push=0.05)
    words(c, 320, "REAL · 2019 · A WEEK OF SILENCE", [322, 324, 330], hide=380, cut=True, align="LEFT", x=-0.78)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "TABLE"
    scene = e2f.reset(frames=400)
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    {"TABLE": _demo_table, "DESK": _demo_desk, "SPACE": _demo_space}[STATE](scene)
    check(scene, verbose=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.file.pack_all()                       # the stills pod gets the .blend alone: pictures must travel inside it
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "FRAMES", ",".join(map(str, DEMO[STATE])))
