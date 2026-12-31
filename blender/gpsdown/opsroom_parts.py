"""GPS Down (video 17, photoreal remake): the parts of opsroom.py (screen pictures, screen shaders, furniture).

Screen pictures are drawn at build time into packed images (numpy + Blender's own text drawing, its bundled mono
font, so they look the same on every machine). An image's four channels are four INKS, colored by the shader:
  R status (green, amber in the alarm)   G neutral (white-blue)   B structure (dim blue lines, land)   A accent (cyan)
The keyable values are Value nodes of ONE node group, "OPS_CTL" (CTL_DEFAULTS), which every screen material and the
room's lights read; opsroom.Ctl wraps it. Furniture is modeled once (Proto) and placed as linked copies.
Local frames: x to the right, -y toward the person sitting at it, z up; yaw 0 faces -Y.
"""
import json
import math
import os
import random

import blf
import bmesh
import bpy
import imbuf
import numpy as np
from mathutils import Euler, Matrix, Vector

import e2f
from engine_parts import PI, Parts, _output, _value

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

GREEN, AMBER, RED = (0.05, 0.80, 0.20), (1.0, 0.36, 0.02), (1.0, 0.05, 0.015)
LAMP_AMBER, LAMP_RED = (1.0, 0.33, 0.004), (1.0, 0.018, 0.004)         # small bright lamps: deeper, or they wash out
WHITE, BLUE, CYAN = (0.62, 0.78, 0.90), (0.035, 0.12, 0.22), (0.07, 0.55, 0.95)

CTL_DEFAULTS = {"alarm": 0.0, "track": 1.0, "predict": 1.0, "drift": 1.0, "page": 0.0, "rows": 1.0, "row_amber": 0.0, "wrong_row": 1.0,
                "hero_page": 0.0, "hl": 0.0, "fix": 0.0, "phase": 0.0, "wave": 0.0}


def ctl_group():
    """The node group that holds every keyable value (made anew for each scene)."""
    g = bpy.data.node_groups.new("OPS_CTL", "ShaderNodeTree")
    out = g.nodes.new("NodeGroupOutput")
    for i, (k, v) in enumerate(CTL_DEFAULTS.items()):
        g.interface.new_socket(k, in_out="OUTPUT", socket_type="NodeSocketFloat")
        n = g.nodes.new("ShaderNodeValue")
        n.name = n.label = k
        n.location = (-300, -100 * i)
        n.outputs[0].default_value = v
        g.links.new(n.outputs[0], out.inputs[k])
    return g


# ----------------------------------------------------------------------------- drawing pictures

_FONT = {}


def _font():
    if "mono" not in _FONT:
        _FONT["mono"] = blf.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "fonts", "DejaVuSansMono.woff2"))
    return _FONT["mono"]


INK = {"R": 0, "G": 1, "B": 2, "A": 3}


class Pic:
    """A picture in four inks. Pixels from the TOP LEFT corner, as on paper."""

    def __init__(self, w, h):
        self.w, self.h = int(w), int(h)
        self.a = np.zeros((self.h, self.w, 4), np.float32)          # row 0 = top
        self.texts = []

    def text(self, ink, s, x, y, size, align="l", val=1.0, bold=True):
        """y = the middle of the capitals."""
        self.texts.append((ink, s, x, y, size, align, val, bold))

    def rect(self, ink, x0, y0, x1, y1, val=1.0, line=0):
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        c = self.a[:, :, INK[ink]]
        if not line:
            c[y0:y1, x0:x1] = np.maximum(c[y0:y1, x0:x1], val)
            return
        for r in ((x0, y0, x1, y0 + line), (x0, y1 - line, x1, y1), (x0, y0, x0 + line, y1), (x1 - line, y0, x1, y1)):
            self.rect(ink, *r, val=val)

    def _stamp(self, ink, x0, y0, x1, y1, fn, val):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(self.w, int(x1) + 2), min(self.h, int(y1) + 2)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
        c = self.a[y0:y1, x0:x1, INK[ink]]
        np.maximum(c, np.clip(fn(xx, yy), 0, 1) * val, out=c)

    def line(self, ink, pts, width=3.0, val=1.0, dash=None):
        run = 0.0
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, by - ay)
            on = dash is None or (run % (dash[0] + dash[1])) < dash[0]
            run += L
            if not on or L < 1e-6:
                continue
            dx, dy, r = (bx - ax) / L, (by - ay) / L, width / 2

            def f(x, y):
                t = np.clip((x - ax) * dx + (y - ay) * dy, 0, L)
                return r + 0.5 - np.hypot(x - ax - dx * t, y - ay - dy * t)
            self._stamp(ink, min(ax, bx) - r - 1, min(ay, by) - r - 1, max(ax, bx) + r + 1, max(ay, by) + r + 1, f, val)

    def disc(self, ink, x, y, r, val=1.0, ring=None):
        def f(xx, yy):
            d = np.hypot(xx - x, yy - y)
            return r + 0.5 - d if ring is None else ring / 2 + 0.5 - np.abs(d - r)
        m = r + (ring or 0) + 1
        self._stamp(ink, x - m, y - m, x + m, y + m, f, val)

    def image(self, name):
        fid = _font()
        for ink in {t[0] for t in self.texts}:
            ib = imbuf.new((self.w, self.h))
            with blf.bind_imbuf(fid, ib):
                for k, s, x, y, size, align, val, bold in self.texts:
                    if k != ink:
                        continue
                    blf.size(fid, size)
                    blf.color(fid, val, val, val, 1.0)
                    w = blf.dimensions(fid, s)[0]
                    x0 = x - {"l": 0, "c": w / 2, "r": w}[align]
                    for d in ((0, size * 0.018, size * 0.036) if bold else (0,)):
                        blf.position(fid, x0 + d, self.h - y - size * 0.365, 0)
                        blf.draw_buffer(fid, s)
            with ib.with_buffer() as buf:
                px = np.asarray(buf)
                c = self.a[:, :, INK[ink]]
                np.maximum(c, px[::-1, :, 0].astype(np.float32) / 255.0, out=c)
        img = bpy.data.images.new(name, self.w, self.h, alpha=True)
        img.colorspace_settings.name = "Non-Color"
        img.alpha_mode = "CHANNEL_PACKED"
        img.pixels.foreach_set(np.clip(self.a[::-1], 0, 1).ravel())
        img.update()
        img.pack()
        return img


def _gray_file(path):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[::-1, :, 0].copy()
    bpy.data.images.remove(im)
    return a


# the wall's three panels, meters
WALL_H = 2.80
WALL_W = (4.70, 2.35, 2.35)
PXM = 640                                                              # pixels per meter on the wall

# GPS tracking stations (approximate places, public knowledge), lat, lon; the first is Colorado
STATIONS = [(38.8, -104.5), (21.6, -158.2), (28.5, -80.6), (-7.9, -14.4), (-7.3, 72.4), (8.7, 167.7), (64.8, -147.7), (-0.2, -78.5), (-34.6, -58.5),
            (51.5, -1.0), (26.2, 50.6), (-25.7, 28.2), (37.1, 127.0), (-34.7, 138.6), (-41.3, 174.8), (38.9, -77.0)]
LAT0, LAT1 = -62.0, 82.0


def _header(p, title, sub=None, x=60, y=74, s=74):
    p.text("G", title, x, y, s)
    if sub:
        p.text("G", sub, p.w - x, y, s * 0.46, "r", 0.45)
    p.rect("B", x, y + s * 0.78, p.w - x, y + s * 0.78 + 5, 1.0)


def pic_map():
    p = Pic(WALL_W[0] * PXM, WALL_H * PXM)
    _header(p, "TRACK")
    x0, x1, y0 = 60, p.w - 60, 190
    mh = int((x1 - x0) * (LAT1 - LAT0) / 360)
    y1 = y0 + mh

    def at(lat, lon):
        return x0 + (lon + 180) / 360 * (x1 - x0), y0 + (LAT1 - lat) / (LAT1 - LAT0) * mh
    land = _gray_file(os.path.join(DATA, "ops_world.png"))
    H, W = land.shape
    yy = (90 - (LAT1 - (np.arange(mh) + 0.5) / mh * (LAT1 - LAT0))) / 180 * H - 0.5
    xx = (np.arange(x1 - x0) + 0.5) / (x1 - x0) * W - 0.5
    xi, yi = np.clip(xx.astype(int), 0, W - 2), np.clip(yy.astype(int), 0, H - 2)
    fx, fy = np.clip(xx - xi, 0, 1), np.clip(yy - yi, 0, 1)[:, None]
    s = (land[yi][:, xi] * (1 - fx) + land[yi][:, xi + 1] * fx) * (1 - fy) + (land[yi + 1][:, xi] * (1 - fx) + land[yi + 1][:, xi + 1] * fx) * fy
    d = (s - 128 / 255) * 255 / 128 * 24 * (W / 8192) * (x1 - x0) / W     # distance to the coast in our pixels
    fill = np.clip(d + 0.5, 0, 1) * 0.50 + np.clip(1.8 - np.abs(d), 0, 1) * 0.5
    p.a[y0:y1, x0:x1, 2] = np.maximum(p.a[y0:y1, x0:x1, 2], fill)
    for lon in range(-180, 181, 30):
        X = at(0, lon)[0]
        p.rect("B", X - 1, y0, X + 1, y1, 0.30)
    for lat in range(-60, 81, 30):
        Y = at(lat, 0)[1]
        p.rect("B", x0, Y - 1, x1, Y + 1, 0.30 if lat else 0.6)
    p.rect("B", x0, y0, x1, y1, 0.8, 3)
    # ground tracks: twelve-hour orbits, 55 degrees
    for k, (lon0, v) in enumerate(((-150, 1.0), (-20, 0.75), (75, 0.5))):
        seg, last = [], None
        for i in range(0, 721):
            u = math.radians(i)
            lat = math.degrees(math.asin(math.sin(math.radians(55)) * math.sin(u)))
            lon = math.degrees(math.atan2(math.cos(math.radians(55)) * math.sin(u), math.cos(u))) + lon0 - math.degrees(u) / 2
            lon = (lon + 180) % 360 - 180
            if last is not None and abs(lon - last) > 90:
                p.line("A", seg, 5, v)
                seg = []
            seg.append(at(lat, lon))
            last = lon
            if i % 120 == 40:
                X, Y = seg[-1]
                p.rect("G", X - 11, Y - 11, X + 11, Y + 11)
                p.rect("G", X - 31, Y - 5, X - 15, Y + 5)
                p.rect("G", X + 15, Y - 5, X + 31, Y + 5)
        p.line("A", seg, 5, v)
    for i, (lat, lon) in enumerate(STATIONS):
        X, Y = at(lat, lon)
        p.disc("R", X, Y, 13 if i else 20)
        p.disc("R", X, Y, 30 if i else 44, 0.8, 4)
        if i == 0:
            p.disc("R", X, Y, 66, 0.6, 4)
    # contact bars, one line per station
    rnd = random.Random(5)
    yb, rows = y1 + 44, 9
    rh = (p.h - 50 - yb) / rows
    for r in range(rows):
        y = yb + r * rh
        p.rect("B", x0, y + rh * 0.5 - 1, x1, y + rh * 0.5 + 1, 0.4)
        x = x0 + rnd.uniform(0, 160)
        while x < x1 - 60:
            w = rnd.uniform(110, 420)
            p.rect("R", x, y + rh * 0.18, min(x1, x + w), y + rh * 0.82, rnd.choice((0.30, 0.45, 0.45, 0.8)))
            x += w + rnd.uniform(24, 160)
    return p.image("ops_map")


EARTH_C = (0.40, 0.655)                                                 # u, v of the Earth on the predict panel
SPLIT = 0.36                                                            # v below which the drift plot stands


def pic_predict():
    p = Pic(WALL_W[1] * PXM, WALL_H * PXM)
    _header(p, "PREDICT")
    cx, cy = EARTH_C[0] * p.w, (1 - EARTH_C[1]) * p.h
    for r in (0.16, 0.24, 0.32, 0.40):
        p.disc("B", cx, cy, r * p.w, 0.45, 3)
    p.disc("B", cx, cy, 0.105 * p.w, 0.9)
    p.disc("A", cx, cy, 0.105 * p.w, 0.8, 5)
    A, B, tilt = 0.40 * p.w, 0.275 * p.w, math.radians(24)

    def orb(t):
        x, y = A * math.cos(t), B * math.sin(t)
        return cx + 0.05 * p.w + x * math.cos(tilt) - y * math.sin(tilt), cy - (x * math.sin(tilt) + y * math.cos(tilt))
    P = [orb(math.radians(a)) for a in range(-168, 181)]
    p.line("R", P[:196], 9)
    p.line("R", P[195:], 7, 0.9, dash=(26, 20))
    X, Y = P[195]
    p.rect("G", X - 17, Y - 17, X + 17, Y + 17)
    p.rect("G", X - 52, Y - 9, X - 23, Y + 9)
    p.rect("G", X + 23, Y - 9, X + 52, Y + 9)
    for i in range(0, 190, 13):
        rnd = random.Random(i)
        p.disc("G", P[i][0] + rnd.uniform(-9, 9), P[i][1] + rnd.uniform(-9, 9), 6, 0.8)
    p.text("G", "ORBIT", p.w - 60, 190, 44, "r", 0.75)
    # the clock-drift line
    x0, x1, y0, y1 = 110, p.w - 60, (1 - SPLIT) * p.h + 60, p.h - 70
    p.text("G", "CLOCK", x1, y0 + 6, 44, "r", 0.75)
    for k in range(9):
        x = x0 + (x1 - x0) * k / 8
        p.rect("B", x - 1, y0, x + 1, y1, 0.5)
    for k in range(5):
        y = y0 + (y1 - y0) * k / 4
        p.rect("B", x0, y - 1, x1, y + 1, 0.5)
    p.rect("G", x0 - 3, y0, x0 + 3, y1, 0.6)
    p.rect("G", x0, y1 - 3, x1, y1 + 3, 0.6)

    def dr(s):
        return x0 + (x1 - x0) * s, y1 - (y1 - y0) * (0.12 + 0.60 * s + 0.05 * math.sin(s * 5))
    rnd = random.Random(2)
    for i in range(30):
        X, Y = dr(i / 48)
        p.disc("G", X, Y + rnd.gauss(0, 13), 6.5, 0.85)
    p.line("R", [dr(i / 100) for i in range(63)], 9)
    p.line("R", [dr(i / 100) for i in range(62, 101)], 7, 0.9, dash=(24, 18))
    return p.image("ops_predict")


def pic_status(bad):
    p = Pic(WALL_W[2] * PXM, WALL_H * PXM)
    p.text("G", "CONSTELLATION", 60, 74, 74)
    p.text("G", "STATUS", 60, 168, 74)
    p.rect("B", 60, 226, p.w - 60, 231)
    nx, ny, x0, y0 = 5, 6, 60, 290
    cw, ch = (p.w - 120 + 24) / nx, 178
    for k in range(nx * ny):
        x, y = x0 + (k % nx) * cw, y0 + (k // nx) * ch
        w, h = cw - 24, ch - 30
        p.rect("R", x, y, x + w, y + h, 0.16)
        p.rect("R", x, y, x + w, y + h, 0.9, 5)
        p.text("G", f"{k + 1:02d}", x + 20, y + 36, 36, val=0.7)
        cx, cy = x + w / 2, y + h * 0.60
        if bad:
            p.rect("R", cx - 17, cy - 20, cx + 17, cy + 20)
            p.rect("R", cx - 62, cy - 11, cx - 24, cy + 11)
            p.rect("R", cx + 24, cy - 11, cx + 62, cy + 11)
        else:
            p.line("R", [(cx - 34, cy), (cx - 8, cy + 26), (cx + 42, cy - 28)], 13)
    y = y0 + ny * ch + 28
    p.rect("R", 60, y, p.w - 60, y + 118, 0.30)
    p.rect("R", 60, y, p.w - 60, y + 118, 1.0, 6)
    p.text("R" if bad else "G", "BAD DATA · ALL SATELLITES" if bad else "UPLOAD COMPLETE", p.w / 2, y + 60, 62 if bad else 74, "c")
    for i in range(4):
        rnd = random.Random(i)
        yy = y + 160 + i * 34
        p.rect("B", 60, yy, p.w - 60, yy + 14, 0.4)
        p.rect("R", 60, yy, 60 + (p.w - 120) * rnd.uniform(0.55, 0.97), yy + 14, 0.5)
    return p.image("ops_status_bad" if bad else "ops_status_ok")


UP_ROWS = [("SAT", "17"), ("ORBIT a", "26 559 710.4 m"), ("ORBIT e", "0.012 204 9"), ("ORBIT i", "55.073 81 deg"), ("CLOCK af0", "-2.184e-05 s"),
           ("CLOCK af1", "+1.1e-12 s/s"), ("WEEK", "2 468"), ("VALID", "4 h")]


def pic_upload(name, w, h, y0, rh, size, title, x=60):
    """The NAV UPLOAD table; the rows start at y0 and are rh high (fractions of the height)."""
    p = Pic(w, h)
    ty = y0 * h * 0.50
    p.text("A", "NAV UPLOAD", x, ty, title)
    p.text("G", "ILLUSTRATIVE VALUES", p.w - x, ty + title * 0.12, title * 0.32, "r", 0.5, False)
    p.rect("A", x, ty + title * 0.85, p.w - x, ty + title * 0.85 + max(3, title * 0.05), 0.8)
    for i, (a, b) in enumerate(UP_ROWS):
        y = (y0 + (i + 0.5) * rh) * h
        p.text("G", a, x + size * 0.4, y, size, val=0.72)
        p.text("G", b, p.w - x - size * 0.4, y, size, "r")
        p.rect("B", x, y + rh * h / 2 - 2, p.w - x, y + rh * h / 2 + 1, 0.7)
    return p.image(name)


LIST_N, LIST_Y0, LIST_HL = 26, 0.105, 10                               # lines, top of the first, the highlighted one
LIST_RH = (0.985 - LIST_Y0) / LIST_N
LIST_CELL = (0.335, 0.500)                                               # u range of the value that changes


def pic_listing(w=3840, h=2176):
    p = Pic(w, h)
    p.text("A", "CONSTELLATION TABLE", 70, LIST_Y0 * h * 0.46, 84)
    p.text("G", "ILLUSTRATIVE", w - 70, LIST_Y0 * h * 0.50, 44, "r", 0.5, False)
    p.rect("A", 70, LIST_Y0 * h * 0.86, w - 70, LIST_Y0 * h * 0.86 + 5, 0.7)
    rnd = random.Random(12)
    s = 58
    for i in range(LIST_N):
        y = (LIST_Y0 + (i + 0.5) * LIST_RH) * h
        n = i + 1 - (LIST_HL - 2)                                      # the highlighted line is SAT 03
        n = (n - 1) % 31 + 1
        p.text("G", f"{118 + i}", 200, y, s * 0.86, "r", 0.32, False)
        p.text("G", f"SAT {n:02d}", 290, y, s)
        p.text("G", f"PLANE {'ABCDEF'[(n - 1) // 2 % 6]}", 760, y, s, val=0.8)
        p.text("G", f"a {rnd.uniform(26559.2, 26560.9):.3f}", 2120, y, s, val=0.55, bold=False)
        p.text("G", f"af0 {rnd.uniform(-9.9, 9.9):+.3f}e-05", 2880, y, s, val=0.55, bold=False)
        p.text("R", "IN USE", LIST_CELL[0] * w + 30, y, s)
        if i == LIST_HL:
            p.text("A", "RETIRED", LIST_CELL[0] * w + 30, y, s)
    p.rect("B", 232, LIST_Y0 * h, 236, h - 30, 0.8)
    return p.image("ops_listing")


def pic_small(kind, w=1280, h=725):
    """The desk monitors' pictures: 0 bars and boxes under running traces, 1 numbers, 2 a satellite plan, 3 a small map."""
    p = Pic(w, h)
    rnd = random.Random(40 + kind)
    p.rect("B", 0, 0, w, 40, 0.75)
    for i in range(6):
        p.rect("G", 20 + i * 90, 14, 20 + i * 90 + rnd.randint(30, 66), 26, 0.35)
    if kind == 0:
        for r in range(3):
            y = 70 + r * 165
            p.rect("B", 30, y, w - 300, y + 145, 0.9, 3)
            for k in range(1, 8):
                p.rect("B", 30 + k * (w - 330) / 8, y, 32 + k * (w - 330) / 8, y + 145, 0.45)
            p.text("G", f"SAT {rnd.randint(1, 31):02d}", w - 270, y + 30, 38)
            p.text("R", f"{rnd.uniform(38, 52):.1f}", w - 270, y + 92, 60)
        for k in range(16):
            x = 30 + k * (w - 60) / 16
            v = rnd.uniform(0.35, 1.0)
            p.rect("R", x, 700 - 120 * v, x + 52, 700, 0.75)
    elif kind == 1:
        for r in range(17):
            y = 72 + r * 38
            p.text("G", f"{rnd.randint(1, 31):02d}", 30, y, 27, val=0.8)
            for c in range(4):
                p.text("G", f"{rnd.uniform(-99, 99):+9.4f}", 110 + c * 225, y, 27, val=0.55, bold=False)
            p.rect("R", 1040, y - 12, 1040 + rnd.uniform(60, 200), y + 12, 0.75)
    elif kind == 2:
        cx, cy = 380, 385
        for r in (90, 190, 290):
            p.disc("B", cx, cy, r, 1.0, 3)
        p.line("B", [(cx - 300, cy), (cx + 300, cy)], 3)
        p.line("B", [(cx, cy - 300), (cx, cy + 300)], 3)
        for k in range(11):
            a, r = rnd.uniform(0, 6.28), rnd.uniform(40, 270)
            X, Y = cx + r * math.cos(a), cy + r * math.sin(a)
            p.disc("R", X, Y, 13)
            p.line("A", [(X + t * 9, Y + t * t * 0.32 * (1 if k % 2 else -1)) for t in range(-7, 1)], 4, 0.6)
        for r in range(9):
            y = 95 + r * 68
            p.text("G", f"SAT {r * 3 + 2:02d}", 740, y, 36)
            p.rect("B", 900, y - 14, 1240, y + 14, 0.7)
            p.rect("R", 900, y - 14, 900 + 340 * rnd.uniform(0.4, 0.97), y + 14, 0.9)
    else:
        p.text("R", "UPLOAD", 40, 96, 56)
        for k in range(30):
            x, y = 40 + (k % 10) * 122, 150 + (k // 10) * 110
            p.rect("R", x, y, x + 104, y + 88, 0.55 if rnd.random() < 0.8 else 0.9)
            p.text("G", f"{k + 1:02d}", x + 52, y + 44, 40, "c")
        for r in range(3):
            p.text("G", f"{rnd.uniform(-9, 9):+.6f}  {rnd.uniform(-9, 9):+.6f}  {rnd.uniform(-9, 9):+.6f}", 40, 530 + r * 66, 42, val=0.7, bold=False)
    return p.image(f"ops_small_{kind}")


def pic_traces(w=2048, h=725):
    """Three endless traces for the first kind of desk picture (slides sideways with "phase")."""
    p = Pic(w, h)
    for r in range(3):
        y, f = 70 + r * 165 + 72, (3, 5, 8)[r]
        P = [(x, y + 46 * math.sin(2 * PI * f * x / w) * (0.75 + 0.25 * math.sin(2 * PI * 2 * x / w + r))) for x in range(-4, w + 8, 4)]
        p.line("R" if r != 1 else "A", P, 5.5)
    return p.image("ops_traces")


def pic_crt(kind, w=1024, h=768):
    """Green tube screens. 0 ground track, 1 text lines, 2 a column of numbers, 3 the big display of the old room."""
    if kind == 3:
        w, h = 2560, 1340
    p = Pic(w, h)
    k = w / 1024
    rnd = random.Random(kind)
    if kind in (0, 3):
        p.text("R", "GROUND TRACK_", 60 * k, 70 * k, 40 * k)
        x0, x1, y0, y1 = 60 * k, w - 60 * k, 110 * k, h - 50 * k
        p.rect("R", x0, y0, x1, y1, 0.6, int(3 * k))
        if kind == 3:
            land = _gray_file(os.path.join(DATA, "ops_world.png"))
            W, H = int(x1 - x0), int(y1 - y0)
            hh, ww = land.shape
            yi = ((90 - (80 - (np.arange(H) + 0.5) / H * 145)) / 180 * hh).astype(int)
            xi = ((np.arange(W) + 0.5) / W * ww).astype(int)
            s = land[yi][:, xi]
            c = p.a[int(y0):int(y0) + H, int(x0):int(x0) + W, 1]
            c[:] = np.clip(1.6 - np.abs(s - 0.502) * 34, 0, 1) * 0.55
        for j in range(1, 8):
            p.rect("G", x0 + (x1 - x0) * j / 8, y0, x0 + (x1 - x0) * j / 8 + 2, y1, 0.22)
            p.rect("G", x0, y0 + (y1 - y0) * j / 8, x1, y0 + (y1 - y0) * j / 8 + 2, 0.22)
        for j in range(3):
            m = (y0 + y1) / 2
            p.line("R", [(x0 + (x1 - x0) * i / 160, m - (y1 - y0) * 0.36 * math.sin(2 * PI * (i / 160 * 2 + j / 3))) for i in range(161)], 3.6 * k, 0.95)
    else:
        for r in range(13):
            y = 60 + r * 52
            if kind == 1:
                p.text("R", f"SAT {rnd.randint(1, 24):02d}  {rnd.uniform(-9, 9):+8.4f}  {rnd.uniform(-9, 9):+8.4f}" if r % 4 else "UPLOAD", 50, y, 40, val=0.9)
            else:
                p.text("R", " ".join(f"{rnd.randint(0, 9999):04d}" for _ in range(6)), 60, y, 42, val=0.85)
    return p.image(f"ops_crt_{kind}")


# ----------------------------------------------------------------------------- screen shaders


class Scr:
    """Builds one screen material: the inks of its picture, colored, on a dark glossy face."""

    def __init__(self, name, G):
        self.mat, self.nd, self.bsdf = e2f.material(name, Roughness=0.22, **{"Base Color": e2f.rgba(0.006, 0.007, 0.009)})
        nd = self.nd
        sep = nd.new("ShaderNodeSeparateXYZ")
        nd.l.new(nd.new("ShaderNodeUVMap").outputs["UV"], sep.inputs[0])
        self.u, self.v = sep.outputs["X"], sep.outputs["Y"]
        self.ctl = nd.new("ShaderNodeGroup")
        self.ctl.node_tree = G

    def c(self, name):
        return self.ctl.outputs[name]

    def alarm(self):
        """The alarm as this screen sees it: the object property "order" (0..1) delays it."""
        nd = self.nd
        at = nd.new("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="order")
        return nd.math("SUBTRACT", nd.math("MULTIPLY", self.c("alarm"), 6.0), nd.math("MULTIPLY", at.outputs["Fac"], 5.0), clamp=True)

    def inks(self, img, u=None, v=None):
        nd = self.nd
        vec = nd.new("ShaderNodeCombineXYZ")
        nd.set(vec, "X", self.u if u is None else u)
        nd.set(vec, "Y", self.v if v is None else v)
        t = nd.new("ShaderNodeTexImage", image=img, interpolation="Linear")
        nd.l.new(vec.outputs[0], t.inputs["Vector"])
        s = nd.new("ShaderNodeSeparateColor")
        nd.l.new(t.outputs["Color"], s.inputs[0])
        return [s.outputs[0], s.outputs[1], s.outputs[2], t.outputs["Alpha"]]

    def within(self, x, a, b):
        nd = self.nd
        return nd.math("MULTIPLY", nd.math("GREATER_THAN", x, a), nd.math("LESS_THAN", x, b))

    def wipe(self, x, val, a=0.0, b=1.0, soft=0.02):
        """1 where x is behind the front that `val` 0..1 carries from a to b."""
        nd = self.nd
        front = nd.math("ADD", a - soft, nd.math("MULTIPLY", val, b - a + 2 * soft))
        return nd.math("DIVIDE", nd.math("SUBTRACT", front, x), soft, clamp=True)

    def paint(self, inks, status, neutral=WHITE, blue=BLUE, accent=CYAN, bg=(0.0022, 0.0050, 0.0095)):
        nd = self.nd

        def col(c):
            return e2f.rgba(*c) if isinstance(c, tuple) else c
        R, G, B, A = inks
        c = nd.mix(B, col(bg), col(blue))
        c = nd.mix(A, c, col(accent))
        c = nd.mix(R, c, col(status))
        return nd.mix(G, c, col(neutral))

    def out(self, color, strength):
        self.nd.set(self.bsdf, "Emission Color", color)
        self.nd.set(self.bsdf, "Emission Strength", strength)
        return self.mat


def _status_colors(s, al):
    nd = s.nd
    return (nd.mix(al, e2f.rgba(*GREEN), e2f.rgba(*AMBER)), nd.mix(al, e2f.rgba(*BLUE), e2f.rgba(0.16, 0.070, 0.018)),
            nd.mix(al, e2f.rgba(*CYAN), e2f.rgba(1.0, 0.50, 0.10)), nd.mix(al, e2f.rgba(0.0022, 0.0050, 0.0095), e2f.rgba(0.010, 0.0045, 0.0015)))


def mat_wall_map(G, strength):
    s = Scr("ops_wall_map", G)
    al = s.alarm()
    R, N, B, A = s.inks(pic_map())
    w = s.wipe(s.u, s.c("track"))
    mapzone = s.nd.math("LESS_THAN", s.v, 0.90)
    N = s.nd.math("MULTIPLY", N, s.nd.math("MAXIMUM", w, s.nd.math("SUBTRACT", 1.0, mapzone)))
    st, bl, ac, bg = _status_colors(s, al)
    return s.out(s.paint([s.nd.math("MULTIPLY", R, w), N, B, s.nd.math("MULTIPLY", A, s.nd.math("MULTIPLY", w, 0.75))], st, blue=bl, accent=ac, bg=bg), strength)


def mat_wall_predict(G, strength):
    s = Scr("ops_wall_predict", G)
    nd, al = s.nd, s.alarm()
    R, N, B, A = s.inks(pic_predict())
    asp = WALL_H / WALL_W[1]
    ang = nd.math("ARCTAN2", nd.math("MULTIPLY", nd.math("SUBTRACT", s.v, EARTH_C[1]), asp), nd.math("SUBTRACT", s.u, EARTH_C[0]))
    t = nd.math("FRACT", nd.math("ADD", nd.math("DIVIDE", ang, 2 * PI), 0.40))          # 0 behind the Earth, once around
    top = nd.math("GREATER_THAN", s.v, SPLIT)
    w = nd.mixf(top, s.wipe(s.u, s.c("drift"), 0.05, 1.0), s.wipe(t, s.c("predict"), soft=0.01))
    head = nd.math("GREATER_THAN", s.v, 0.885)
    w = nd.math("MAXIMUM", w, head)
    st, bl, ac, bg = _status_colors(s, al)
    return s.out(s.paint([nd.math("MULTIPLY", R, w), nd.math("MULTIPLY", N, w), B, A], st, blue=bl, accent=ac, bg=bg), strength)


def _upload_color(s, img, y0, rh, al):
    """The table's color: rows slide in with "rows"; row number "wrong_row" turns amber with "row_amber"."""
    nd = s.nd
    st, bl, ac, bg0 = _status_colors(s, al)
    n = len(UP_ROWS)
    k = nd.math("FLOOR", nd.math("DIVIDE", nd.math("SUBTRACT", 1.0 - y0, s.v), rh))
    inrow = nd.math("MULTIPLY", nd.math("GREATER_THAN", k, -0.5), nd.math("LESS_THAN", k, n - 0.5))
    prog = nd.math("SUBTRACT", nd.math("MULTIPLY", s.c("rows"), float(n)), k, clamp=True)
    prog = nd.mixf(inrow, 1.0, prog)
    ease = nd.math("SUBTRACT", 1.0, nd.math("POWER", nd.math("SUBTRACT", 1.0, prog), 2.0))
    u = nd.math("ADD", s.u, nd.math("MULTIPLY", nd.math("SUBTRACT", 1.0, ease), 0.10))
    R, N, B, A = s.inks(img, u=u)
    N, B = nd.math("MULTIPLY", N, ease), nd.math("MULTIPLY", B, ease)
    wrong = nd.math("MULTIPLY", nd.math("COMPARE", k, s.c("wrong_row")), inrow)
    wrong = nd.math("MULTIPLY", wrong, s.c("row_amber"))
    band = nd.math("MULTIPLY", wrong, s.within(s.u, 0.03, 0.97))
    bg = nd.mix(band, bg0, e2f.rgba(0.115, 0.036, 0.003))
    return s.paint([R, N, B, A], st, blue=bl, accent=ac, neutral=nd.mix(wrong, e2f.rgba(*WHITE), e2f.rgba(1.0, 0.40, 0.03)), bg=bg)


def mat_wall_right(G, strength):
    s = Scr("ops_wall_right", G)
    al = s.alarm()
    st, bl, ac, bg = _status_colors(s, al)
    ok = s.paint(s.inks(pic_status(False)), st, blue=bl, bg=bg)
    bad = s.paint(s.inks(pic_status(True)), st, blue=bl, bg=bg)
    y0, rh = 0.135, 0.095
    up = _upload_color(s, pic_upload("ops_wall_upload", WALL_W[2] * PXM, WALL_H * PXM, y0, rh, 84, 100), y0, rh, al)
    return s.out(s.nd.mix(s.c("page"), s.nd.mix(al, ok, bad), up), strength)


def mat_hero(G, strength):
    s = Scr("ops_hero", G)
    nd = s.nd
    y0, rh = 0.18, 0.096
    up = _upload_color(s, pic_upload("ops_hero_upload", 2560, 1450, y0, rh, 84, 118, x=110), y0, rh, s.alarm())
    R, N, B, A = s.inks(pic_listing())
    top = 1.0 - LIST_Y0 - LIST_HL * LIST_RH
    inline = nd.math("MULTIPLY", s.within(s.v, top - LIST_RH, top), s.within(s.u, 0.066, 0.98))
    cell = nd.math("MULTIPLY", inline, s.within(s.u, *LIST_CELL))
    title = nd.math("GREATER_THAN", s.v, 1.0 - LIST_Y0)
    hl, fix = s.c("hl"), s.c("fix")
    R = nd.math("MULTIPLY", R, nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", cell, fix)))
    A = nd.math("MULTIPLY", A, nd.math("MAXIMUM", title, nd.math("MULTIPLY", cell, fix)))
    dim = nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", nd.math("MULTIPLY", hl, 0.62), nd.math("SUBTRACT", 1.0, nd.math("MAXIMUM", inline, title))))
    R, N = nd.math("MULTIPLY", R, dim), nd.math("MULTIPLY", N, dim)
    lit = nd.math("MULTIPLY", inline, hl)
    bg = nd.mix(lit, e2f.rgba(0.0025, 0.0062, 0.0125), nd.mix(fix, e2f.rgba(0.012, 0.075, 0.150), e2f.rgba(0.006, 0.120, 0.036)))
    li = s.paint([R, N, B, A], GREEN, accent=nd.mix(title, e2f.rgba(0.35, 1.0, 0.50), e2f.rgba(*CYAN)), bg=bg)
    return s.out(nd.mix(s.c("hero_page"), up, li), strength)


def mat_small(G, kind, strength):
    s = Scr(f"ops_desk_{kind}", G)
    nd, al = s.nd, s.alarm()
    inks = s.inks(pic_small(kind))
    if kind == 0:
        t = s.inks(pic_traces(), u=nd.math("ADD", nd.math("MULTIPLY", s.u, 0.62), s.c("phase")))
        gate = s.within(s.u, 0.026, 1 - 300 / 1280)
        inks[0] = nd.math("MAXIMUM", inks[0], nd.math("MULTIPLY", t[0], gate))
        inks[3] = nd.math("MAXIMUM", inks[3], nd.math("MULTIPLY", t[3], gate))
    st, bl, ac, bg = _status_colors(s, al)
    return s.out(s.paint(inks, st, blue=bl, accent=ac, bg=bg), strength)


def mat_crt(G, kind, strength):
    s = Scr(f"ops_tube_{kind}", G)
    nd = s.nd
    R, N, B, A = s.inks(pic_crt(kind))
    glow = nd.math("SUBTRACT", 1.0, nd.math("MULTIPLY", nd.math("ADD", nd.math("POWER", nd.math("ABSOLUTE", nd.math("SUBTRACT", s.u, 0.5)), 2.0),
                                                                nd.math("POWER", nd.math("ABSOLUTE", nd.math("SUBTRACT", s.v, 0.5)), 2.0)), 1.5), clamp=True)
    bg = nd.mix(glow, e2f.rgba(0.001, 0.005, 0.002), e2f.rgba(0.004, 0.026, 0.010))
    nd.set(s.bsdf, "Roughness", 0.10)
    return s.out(s.paint([R, N, B, A], (0.10, 0.95, 0.28), neutral=(0.05, 0.42, 0.14), bg=bg), strength)


def ctl_light(o, G, normal, alarm):
    """Let a light's color follow the alarm."""
    li = o.data
    li.color = (1, 1, 1)
    li.use_nodes = True
    nd = e2f.Nodes(li.node_tree)
    em = next(n for n in nd.n if n.type == "EMISSION")
    g = nd.new("ShaderNodeGroup")
    g.node_tree = G
    nd.set(em, "Color", nd.mix(g.outputs["alarm"], e2f.rgba(*normal), e2f.rgba(*alarm)))


def tiled_screen(name, col, mat, loc, w, h, nx, ny, gap=0.004):
    """A display put together from nx x ny flat units with hairline seams (one mesh, one UV square). It faces -Y."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for i in range(nx):
        for j in range(ny):
            u0, u1, v0, v1 = i / nx, (i + 1) / nx, j / ny, (j + 1) / ny
            c = [((u - 0.5) * w + s * gap / 2, (v - 0.5) * h + t * gap / 2, u, v) for u, v, s, t in ((u0, v0, 1, 1), (u1, v0, -1, 1), (u1, v1, -1, -1), (u0, v1, 1, -1))]
            f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z, _, _ in c])
            for lp, q in zip(f.loops, c):
                lp[uv].uv = q[2:]
    o = e2f._finish(name, bm, col, 0, 0.0, [mat])
    o.location = loc
    return o


def screen_mesh(name, w, h, bulge=0.0, n=1):
    """A screen as a mesh (UV 0..1), facing -Y, its corners at y = 0; `bulge` curves a tube's face toward the viewer."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    V = {}
    for i in range(n + 1):
        for j in range(n + 1):
            a, b = i / n * 2 - 1, j / n * 2 - 1
            V[i, j] = bm.verts.new((a * w / 2, -bulge * (2 - a * a - b * b) / 2, b * h / 2))
    for i in range(n):
        for j in range(n):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            f = bm.faces.new([V[k] for k in q])
            f.smooth = True
            for lp, k in zip(f.loops, q):
                lp[uv].uv = (k[0] / n, k[1] / n)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(None)
    return me


# ----------------------------------------------------------------------------- materials


def _fabric(name, a, b, scale=900.0, rough=0.92, bump=0.35):
    mat, nd, bsdf = e2f.material(name, Roughness=rough, **{"Sheen Weight": 0.25})
    co = e2f.object_coords(nd)
    n = nd.noise(scale, 2.0, 0.6, co)
    big = nd.noise(3.0, 4.0, 0.6, co)
    nd.set(bsdf, "Base Color", nd.mix(nd.math("ADD", nd.math("MULTIPLY", n, 0.7), nd.math("MULTIPLY", big, 0.3)), e2f.rgba(*a), e2f.rgba(*b)))
    nd.set(bsdf, "Normal", nd.bump(n, bump, 0.002))
    return mat


def _shell(name, c, rough=0.45, grain=0.05, **extra):
    """Molded plastic or powder coat: fine grain, a little uneven gloss."""
    mat, nd, bsdf = e2f.material(name, **{"Base Color": e2f.rgba(*c)}, **extra)
    co = e2f.object_coords(nd)
    nd.set(bsdf, "Roughness", nd.math("ADD", rough - 0.06, nd.math("MULTIPLY", nd.noise(9.0, 5.0, 0.6, co), 0.14)))
    nd.set(bsdf, "Normal", nd.bump(nd.noise(1400.0, 2.0, 0.5, co), grain, 0.0006))
    return mat


def _carpet():
    """Carpet tiles, half a meter square, each turned a quarter from its neighbor."""
    mat, nd, bsdf = e2f.material("ops_carpet", Roughness=0.96)
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    chk = nd.new("ShaderNodeTexChecker", inputs={"Scale": 2.0})
    nd.l.new(co, chk.inputs["Vector"])
    n = nd.noise(420.0, 3.0, 0.7, co)
    big = nd.noise(1.1, 5.0, 0.6, co)
    f = nd.math("ADD", nd.math("MULTIPLY", n, 0.65), nd.math("ADD", nd.math("MULTIPLY", big, 0.25), nd.math("MULTIPLY", chk.outputs["Fac"], 0.10)))
    nd.set(bsdf, "Base Color", nd.mix(f, e2f.rgba(0.010, 0.013, 0.018), e2f.rgba(0.060, 0.068, 0.082)))
    nd.set(bsdf, "Normal", nd.bump(n, 0.5, 0.004))
    return mat


def _desk_top(name, a, b):
    mat, nd, bsdf = e2f.material(name)
    co = nd.new("ShaderNodeMapping", inputs={"Scale": (1.2, 22.0, 22.0)})
    nd.l.new(e2f.object_coords(nd), co.inputs["Vector"])
    g = nd.noise(6.0, 7.0, 0.65, co.outputs[0])
    nd.set(bsdf, "Base Color", nd.mix(g, e2f.rgba(*a), e2f.rgba(*b)))
    nd.set(bsdf, "Roughness", nd.math("ADD", 0.30, nd.math("MULTIPLY", g, 0.18)))
    return mat


def materials(old=False):
    lampbase = (0.02, 0.02, 0.02)
    M = {
        "carpet": _carpet(),
        "wallp": _fabric("ops_wallpanel", (0.018, 0.022, 0.030), (0.040, 0.047, 0.060), 500.0),
        "wall": _shell("ops_wall", (0.030, 0.034, 0.042), 0.7),
        "ceil": _fabric("ops_ceiling", (0.012, 0.013, 0.016), (0.030, 0.032, 0.036), 260.0),
        "black": _shell("ops_black", (0.008, 0.008, 0.009), 0.42),
        "plastic": _shell("ops_plastic", (0.020, 0.021, 0.024), 0.46),
        "key": _shell("ops_key", (0.045, 0.047, 0.052), 0.52),
        "desk": _desk_top("ops_desk", (0.050, 0.044, 0.040), (0.120, 0.104, 0.090)),
        "body": _shell("ops_body", (0.075, 0.082, 0.095), 0.50),
        "trim": e2f.mat_metal("ops_trim", (0.42, 0.43, 0.45), rough=0.32, aniso=0.0),
        "chrome": e2f.mat_metal("ops_chrome", (0.60, 0.60, 0.62), rough=0.16, aniso=0.0),
        "fabric": _fabric("ops_chair", (0.012, 0.016, 0.024), (0.045, 0.055, 0.075), 700.0),
        "paper": e2f.mat_plain("ops_paper", (0.62, 0.61, 0.58), rough=0.8),
        "ink": e2f.mat_plain("ops_ink", (0.10, 0.10, 0.11), rough=0.8),
        "mug": e2f.mat_plain("ops_mug", (0.42, 0.43, 0.42), rough=0.22),
        "mug2": e2f.mat_plain("ops_mug2", (0.02, 0.06, 0.13), rough=0.22),
        "coffee": e2f.mat_plain("ops_coffee", (0.012, 0.006, 0.003), rough=0.08),
        "binder": e2f.mat_plain("ops_binder", (0.02, 0.045, 0.10), rough=0.45),
        "beige": _shell("ops_beige", (0.46, 0.40, 0.29), 0.50),
        "beige2": _shell("ops_beige2", (0.33, 0.285, 0.21), 0.52),
        "smoke": e2f.mat_plain("ops_smoke", (0.010, 0.010, 0.011), rough=0.12),
        "tape": e2f.mat_plain("ops_tape", (0.040, 0.020, 0.012), rough=0.28),
        "reel": e2f.mat_plain("ops_reel", (0.55, 0.56, 0.55), rough=0.30),
        "lamp_g": e2f.mat_plain("ops_lamp_g", (0.02, 0.80, 0.12), rough=0.4, emission=1.0),
        "lamp_a": e2f.mat_plain("ops_lamp_a", LAMP_AMBER, rough=0.4, emission=1.1),
        "lamp_r": e2f.mat_plain("ops_lamp_r", LAMP_RED, rough=0.4, emission=1.2),
        "lamp_off": e2f.mat_plain("ops_lamp_off", (0.09, 0.05, 0.03), rough=0.35),
        "lcd": e2f.mat_plain("ops_lcd", (0.10, 0.16, 0.13), rough=0.25, emission=0.35),
        "strip": e2f.mat_plain("ops_strip", (1.0, 0.80, 0.58) if old else (0.70, 0.84, 1.0), rough=0.5, emission=2.2 if old else 1.1),
        "step": e2f.mat_plain("ops_step", (0.30, 0.62, 1.0), rough=0.5, emission=0.8),
    }
    del lampbase
    return M


def phone_lamp(i):
    mat, nd, bsdf = e2f.material(f"ops_phone_{i}", Roughness=0.25, **{"Base Color": e2f.rgba(0.14, 0.02, 0.012)})
    nd.set(bsdf, "Emission Color", e2f.rgba(1.0, 0.030, 0.004))
    glow = _value(nd, "glow", 0.0)
    nd.set(bsdf, "Emission Strength", nd.math("MULTIPLY", glow, 1.7))
    # the lamp's soft halo: a see-through card in the same mesh (UV 0..1; the lamp itself has UV -1)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(nd.new("ShaderNodeUVMap").outputs["UV"], sep.inputs[0])
    dx = nd.math("MULTIPLY", nd.math("SUBTRACT", sep.outputs["X"], 0.5), 2.0)
    dy = nd.math("MULTIPLY", nd.math("SUBTRACT", sep.outputs["Y"], 0.5), 2.0)
    r = nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", dx, dx), nd.math("MULTIPLY", dy, dy)))
    fall = nd.math("POWER", nd.math("SUBTRACT", 1.0, r, clamp=True), 2.0)
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", e2f.rgba(1.0, 0.045, 0.008))
    nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", fall, glow), 0.55))
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], add.inputs[0])
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(nd.math("GREATER_THAN", sep.outputs["X"], -0.5), mix.inputs[0])
    nd.l.new(bsdf.outputs[0], mix.inputs[1])
    nd.l.new(add.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], _output(nd).inputs["Surface"])
    return mat


# ----------------------------------------------------------------------------- furniture


def cushion(P, key, size, loc, rot=(0, 0, 0), e=0.35, n=20, bend=0.0):
    """An upholstered pad: a rounded box (superellipsoid); `bend` curves it around z, wrapping toward -y."""
    bm = P.bm(key)
    R = Euler(rot).to_matrix()
    c = Vector(loc)

    def sp(v, p):
        return math.copysign(abs(v) ** p, v)
    rows = []
    for i in range(1, n):
        t = -PI / 2 + PI * i / n
        row = []
        for j in range(2 * n):
            a = PI * j / n
            x = sp(math.cos(t), e) * sp(math.cos(a), e) * size[0] / 2
            y = sp(math.cos(t), e) * sp(math.sin(a), e) * size[1] / 2
            z = sp(math.sin(t), e) * size[2] / 2
            y -= bend * (2 * x / size[0]) ** 2
            row.append(bm.verts.new(c + R @ Vector((x, y, z))))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(2 * n):
            k = (j + 1) % (2 * n)
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])


class Proto:
    """Furniture modeled once at the origin; place() puts linked copies in the room."""

    def __init__(self, name, col, M, P, bevel=None):
        self.name, self.col, self.n = name, col, 0
        objs = P.finish(name, col, M, bevel=bevel or {})
        dg = bpy.context.evaluated_depsgraph_get()
        self.meshes = []
        for key, o in objs.items():
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg) if o.modifiers else o.data
            self.meshes.append((key, me))
            bpy.data.objects.remove(o)

    def place(self, loc, yaw=0.0):
        self.n += 1
        out = []
        for key, me in self.meshes:
            o = bpy.data.objects.new(f"{self.name}_{self.n}_{key}", me)
            o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
            self.col.objects.link(o)
            out.append(o)
        return out


DESK_Z, MON_Z = 0.74, 1.09
MON = [(-0.625, 0.085, 21.0), (0.0, 0.150, 0.0), (0.625, 0.085, -21.0)]    # x, y, yaw of a console's three monitors
MON_W, MON_H = 0.600, 0.340
PHONE_AT = (0.74, -0.215)
PHONE_YAW = -14.0


def console(col, M):
    P = Parts()
    P.box("desk", (1.98, 0.84, 0.032), (0, 0, DESK_Z - 0.016))
    P.box("trim", (1.984, 0.006, 0.020), (0, -0.4225, DESK_Z - 0.016))
    for s in (-1, 1):
        P.box("body", (0.045, 0.78, DESK_Z - 0.032), (s * 0.955, 0.02, (DESK_Z - 0.032) / 2))
    P.box("body", (1.865, 0.030, 0.62), (0, 0.30, 0.38))
    P.box("body", (0.42, 0.56, 0.60), (-0.71, 0.0, 0.33))
    for k in range(3):
        P.box("black", (0.40, 0.004, 0.006), (-0.71, -0.281, 0.16 + k * 0.19))
        P.box("trim", (0.14, 0.012, 0.010), (-0.71, -0.286, 0.23 + k * 0.17))
    P.box("body", (1.98, 0.10, 0.10), (0, 0.375, DESK_Z + 0.05))                       # the raised back edge that carries the arms
    P.box("black", (1.90, 0.004, 0.030), (0, 0.3235, DESK_Z + 0.05))
    for x, y, yaw in MON:
        P.cyl("trim", (x * 0.92, 0.36, DESK_Z + 0.10), (x * 0.92, 0.36, MON_Z), 0.016, 16)
        P.beam("trim", (x * 0.92, 0.36, MON_Z), (x, y + 0.03, MON_Z), 0.034, 0.018)
        a = math.radians(yaw)
        R = Matrix.Rotation(a, 3, "Z")

        def b(key, size, loc):
            P.box(key, size, Vector((x, y, MON_Z)) + R @ Vector(loc), rot=(0, 0, a))
        b("plastic", (MON_W + 0.018, 0.022, MON_H + 0.024), (0, 0.0125, -0.003))
        b("plastic", (0.34, 0.022, 0.20), (0, 0.034, 0))
        for s in (-1, 1):
            b("black", (0.009, 0.006, MON_H + 0.024), (s * (MON_W / 2 + 0.0045), -0.001, -0.003))
        b("black", (MON_W, 0.006, 0.009), (0, -0.001, MON_H / 2 + 0.0045))
        b("black", (MON_W, 0.006, 0.015), (0, -0.001, -MON_H / 2 - 0.0075))
        b("lamp_g", (0.008, 0.002, 0.003), (MON_W / 2 - 0.03, -0.0045, -MON_H / 2 - 0.008))
    # keyboard and mouse
    P.box("plastic", (0.44, 0.135, 0.014), (-0.02, -0.235, DESK_Z + 0.008), rot=(0.05, 0, 0))
    for r in range(5):
        for c in range(15):
            if r == 0 and 3 <= c <= 8:
                continue
            P.box("key", (0.0245, 0.0205, 0.007), (-0.02 - 0.203 + c * 0.029, -0.286 + r * 0.0255, DESK_Z + 0.0165 + r * 0.0012))
    P.box("key", (0.170, 0.0205, 0.007), (-0.02 - 0.203 + 5.5 * 0.029, -0.286, DESK_Z + 0.0165))
    P.box("fabric", (0.21, 0.19, 0.003), (0.36, -0.245, DESK_Z + 0.0015))
    cushion(P, "plastic", (0.062, 0.105, 0.050), (0.36, -0.24, DESK_Z + 0.012), e=0.75, n=12)
    return Proto("console", col, M, P, {"desk": 0.004, "body": 0.004, "plastic": 0.003, "key": 0.0015, "black": 0.001})


def phone(col, M):
    """A plain many-button desk phone; its message lamp is a separate object (phone_lamp_mesh)."""
    P = Parts()
    t = math.radians(16)
    R = Matrix.Rotation(t, 3, "X")

    def b(key, size, loc, extra=0.0):
        P.box(key, size, Vector((0, 0, 0.040)) + R @ Vector(loc), rot=(t + extra, 0, 0))
    b("plastic", (0.250, 0.215, 0.030), (0, 0, 0))
    P.box("black", (0.22, 0.16, 0.040), (0, 0.02, 0.020))
    b("lcd", (0.105, 0.042, 0.002), (0.055, 0.070, 0.0155))
    for r in range(4):
        for c in range(3):
            b("key", (0.0205, 0.0145, 0.006), (-0.004 + c * 0.027, 0.018 - r * 0.0215, 0.0175))
    for r in range(6):
        b("key", (0.028, 0.0095, 0.005), (0.100, 0.033 - r * 0.0162, 0.0165))
        b("lamp_g" if r in (0, 2) else "lamp_off", (0.004, 0.0085, 0.004), (0.081, 0.033 - r * 0.0162, 0.0165))
    # handset in its cradle on the left
    pts = [(-0.088, 0.098, 0.030), (-0.088, 0.070, 0.047), (-0.088, 0.0, 0.053), (-0.088, -0.070, 0.047), (-0.088, -0.098, 0.030)]
    P.sweep("black", [Vector((0, 0, 0.040)) + R @ Vector(p) for p in pts], 0.0155, 16)
    for y in (0.082, -0.082):
        c = Vector((0, 0, 0.040)) + R @ Vector((-0.088, y, 0.028))
        P.cyl("black", c - R @ Vector((0, 0, 0.014)), c + R @ Vector((0, 0, 0.014)), 0.0275, 24)
    # the coiled cord
    cord = []
    for i in range(240):
        s = i / 239
        a = s * 2 * PI * 24
        cord.append((-0.090 - 0.045 * math.sin(s * PI) + 0.005 * math.cos(a), -0.105 - 0.03 * math.sin(s * PI) + s * 0.16, 0.0075 + 0.005 * math.sin(a)))
    P.sweep("black", cord, 0.0014, 5)
    return Proto("phone", col, M, P, {"plastic": 0.006, "key": 0.0015, "lcd": 0.0})


def phone_lamp_mesh():
    """The wide message lamp along the phone's top edge."""
    P = Parts()
    t = math.radians(16)
    R = Matrix.Rotation(t, 3, "X")
    P.box("x", (0.118, 0.012, 0.016), Vector((0, 0, 0.040)) + R @ Vector((0.052, 0.1030, 0.0160)), rot=(t, 0, 0))
    bm = P.bms["x"]
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.004, segments=3, affect="EDGES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (-1.0, -1.0)
    c = Vector((0, 0, 0.040)) + R @ Vector((0.052, 0.080, 0.045))
    up = Vector((0, math.sin(math.radians(35)), math.cos(math.radians(35))))
    q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    f = bm.faces.new([bm.verts.new(c + Vector((s * 0.17, 0, 0)) + up * (t * 0.13)) for s, t in q])
    for lp, (s, t) in zip(f.loops, q):
        lp[uv].uv = (0.5 + s / 2, 0.5 + t / 2)
    me = bpy.data.meshes.new("phone_lamp")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(None)
    return me


def chair(col, M, seat="fabric"):
    P = Parts()
    cushion(P, seat, (0.51, 0.49, 0.095), (0, 0, 0.475), e=0.42)
    cushion(P, seat, (0.47, 0.075, 0.56), (0, -0.265, 0.80), rot=(0.17, 0, 0), e=0.45, bend=-0.055)
    cushion(P, "plastic", (0.42, 0.030, 0.48), (0, -0.313, 0.795), rot=(0.17, 0, 0), e=0.45, bend=-0.055)
    P.box("plastic", (0.075, 0.020, 0.36), (0, -0.300, 0.60), rot=(0.17, 0, 0))
    P.box("plastic", (0.075, 0.30, 0.022), (0, -0.140, 0.420))
    P.box("plastic", (0.26, 0.24, 0.030), (0, 0, 0.412))
    P.cyl("chrome", (0, 0, 0.17), (0, 0, 0.41), 0.017, 16)
    P.cyl("plastic", (0, 0, 0.09), (0, 0, 0.26), 0.030, 18)
    for k in range(5):
        a = 2 * PI * (k + 0.3) / 5
        d = Vector((math.cos(a), math.sin(a), 0))
        P.beam("plastic", Vector((0, 0, 0.115)) + d * 0.02, Vector((0, 0, 0.078)) + d * 0.31, 0.045, 0.030)
        n = Vector((-d.y, d.x, 0))
        for s in (-1, 1):
            c = Vector((0, 0, 0.029)) + d * 0.31 + n * s * 0.016
            P.cyl("black", c - n * 0.010, c + n * 0.010, 0.029, 18)
        P.cyl("plastic", Vector((0, 0, 0.03)) + d * 0.31, Vector((0, 0, 0.075)) + d * 0.31, 0.010, 10)
    for s in (-1, 1):
        P.pipe("plastic", [(s * 0.17, 0.02, 0.415), (s * 0.295, 0.02, 0.415), (s * 0.295, 0.02, 0.655)], 0.014, rb=0.05, seg=12)
        cushion(P, "plastic", (0.075, 0.25, 0.032), (s * 0.295, 0.0, 0.668), e=0.5, n=12)
    return Proto("chair", col, M, P, {"plastic": 0.0})


def headset(P, loc, yaw=0.0):
    a = math.radians(yaw)
    R = Matrix.Rotation(a, 3, "Z")
    o = Vector(loc)

    def q(x, y, z):
        return o + R @ Vector((x, y, z))
    P.sweep("black", [q(0.078 * math.cos(t * PI / 16), 0.10 * math.sin(t * PI / 16), 0.024 + 0.010 * math.sin(t * PI / 16)) for t in range(17)], 0.0055, 10)
    for s in (-1, 1):
        P.cyl("fabric", q(s * 0.058, -0.008, 0.032), q(s * 0.079, -0.008, 0.032), 0.032, 24)
        P.cyl("plastic", q(s * 0.079, -0.008, 0.032), q(s * 0.091, -0.008, 0.032), 0.027, 24)
    P.sweep("black", [q(-0.085, -0.03, 0.026), q(-0.075, -0.085, 0.014), q(-0.045, -0.125, 0.010)], 0.0028, 8)
    P.sphere("black", q(-0.040, -0.128, 0.010), 0.0075, 12)


def mug(P, loc, key="mug", yaw=0.0):
    o = Vector(loc)
    P.lathe(key, [(0.0, 0.0), (0.0, 0.036), (0.004, 0.040), (0.094, 0.041), (0.096, 0.0395), (0.094, 0.037), (0.008, 0.035), (0.008, 0.0)], o, seg=40)
    P.cyl("coffee", o + Vector((0, 0, 0.074)), o + Vector((0, 0, 0.0755)), 0.0368, 32)
    a = math.radians(yaw)
    d = Vector((math.cos(a), math.sin(a), 0))
    P.sweep(key, [o + d * (0.038 + 0.030 * math.sin(t * PI / 12)) + Vector((0, 0, 0.022 + 0.052 * t / 12)) for t in range(13)], 0.0052, 10)


def papers(P, loc, yaw=0.0, seed=0, n=3):
    """A few printed pages: gray text lines, nothing readable."""
    rnd = random.Random(seed)
    o = Vector(loc)
    for k in range(n):
        a = math.radians(yaw + rnd.uniform(-9, 9) * (k < n - 1 or 0.3))
        c = o + Vector((rnd.uniform(-0.012, 0.012), rnd.uniform(-0.012, 0.012), 0.0006 + 0.0011 * k))
        P.box("paper", (0.216, 0.279, 0.0008), c, rot=(0, 0, a))
        if k == n - 1:
            R = Matrix.Rotation(a, 3, "Z")
            for r in range(22):
                w = 0.17 * (1 if r % 6 else 0.45) * rnd.uniform(0.85, 1.0)
                P.box("ink", (w, 0.0032, 0.0003), c + R @ Vector((-0.088 + w / 2, 0.115 - r * 0.0105, 0.0006)), rot=(0, 0, a))


def binder(P, loc, yaw=0.0):
    a = math.radians(yaw)
    o = Vector(loc)
    P.box("binder", (0.27, 0.32, 0.045), o + Vector((0, 0, 0.0225)), rot=(0, 0, a))
    P.box("paper", (0.262, 0.30, 0.036), o + Matrix.Rotation(a, 3, "Z") @ Vector((0.006, -0.012, 0)) + Vector((0, 0, 0.0225)), rot=(0, 0, a))


# ----------------------------------------------------------------------------- the old room


REEL_R = 0.150


def reel_meshes(name, col, M, full=0.8):
    """One tape reel at the origin, its axis along Y, its front toward -Y."""
    P = Parts()
    ax = (0, -1, 0)
    P.lathe("tape", [(0.0, 0.0), (0.0, 0.058 + full * 0.080), (0.013, 0.058 + full * 0.080), (0.013, 0.0)], (0, 0, 0), ax, 72)
    P.lathe("reel", [(-0.003, 0.0), (-0.003, REEL_R), (0.0, REEL_R), (0.0, 0.0)], (0, 0, 0), ax, 72)
    P.lathe("reel", [(0.0135, REEL_R - 0.012), (0.0135, REEL_R), (0.017, REEL_R), (0.017, REEL_R - 0.012)], (0, 0, 0), ax, 72)
    P.lathe("reel", [(0.0135, 0.0), (0.0135, 0.052), (0.017, 0.052), (0.017, 0.0)], (0, 0, 0), ax, 48)
    P.lathe("black", [(0.017, 0.0), (0.017, 0.034), (0.026, 0.031), (0.026, 0.0)], (0, 0, 0), ax, 40)
    P.box("trim", (0.012, 0.010, 0.050), (0, -0.028, 0))
    for k in range(3):
        a = 2 * PI * k / 3
        d = Vector((math.cos(a), 0, math.sin(a)))
        P.box("reel", (0.100, 0.0034, 0.062), d * 0.094 + Vector((0, -0.01525, 0)), rot=(0, -a, 0))
    return Proto(name, col, M, P)


CAB = (0.78, 0.72, 1.92)
REEL_AT = [(-0.176, -0.392, 1.53), (0.176, -0.392, 1.53)]


def tape_cabinet(col, M):
    """A beige tape drive as tall as a person: two reels behind an open black panel, vacuum columns, lamps, a vented foot."""
    P = Parts()
    w, d, h = CAB
    P.box("beige", (w, d, h - 0.08), (0, 0, 0.08 + (h - 0.08) / 2))
    P.box("black", (w - 0.06, d - 0.06, 0.08), (0, 0.02, 0.04))
    f = -d / 2
    P.box("smoke", (w - 0.07, 0.016, 0.88), (0, f - 0.004, 1.30))
    for s in (-1, 1):
        P.box("beige2", (0.020, 0.030, 0.92), (s * (w / 2 - 0.025), f - 0.010, 1.30))
    for z in (0.85, 1.75):
        P.box("beige2", (w - 0.03, 0.030, 0.020), (0, f - 0.010, z))
    # head block and vacuum columns
    P.box("trim", (0.17, 0.045, 0.085), (0, f - 0.030, 1.285))
    P.box("black", (0.10, 0.012, 0.045), (0, f - 0.056, 1.275))
    for s in (-1, 1):
        P.cyl("chrome", (s * 0.125, f - 0.012, 1.315), (s * 0.125, f - 0.050, 1.315), 0.020, 24)
        P.box("trim", (0.095, 0.010, 0.32), (s * 0.12, f - 0.016, 1.045))
        P.box("smoke", (0.075, 0.012, 0.30), (s * 0.12, f - 0.018, 1.045))
        P.sweep("tape", [Vector((s * (0.12 + 0.034 * math.cos(t)), f - 0.0265, 1.00 - 0.034 * math.sin(t))) for t in [PI * i / 12 for i in range(13)]], 0.0035, 6)
        for q in (-1, 1):
            P.box("tape", (0.0045, 0.012, 0.20), (s * 0.12 + q * 0.034, f - 0.0265, 1.10))
        P.beam("tape", (s * 0.225, f - 0.040, 1.40), (s * 0.140, f - 0.040, 1.325), 0.003, 0.012)
    # lamps and switches over the glass
    for k in range(8):
        P.box(("lamp_g", "lamp_g", "lamp_a", "lamp_off", "lamp_g", "lamp_off", "lamp_a", "lamp_off")[k], (0.040, 0.010, 0.022), (-0.26 + k * 0.054, f - 0.004, 1.835))
    P.box("trim", (0.62, 0.006, 0.10), (0, f - 0.0005, 1.835))
    # the lower doors
    P.box("beige2", (w - 0.07, 0.014, 0.66), (0, f - 0.005, 0.48))
    for k in range(9):
        P.box("black", (w - 0.24, 0.006, 0.010), (0, f - 0.012, 0.22 + k * 0.026))
    P.box("trim", (0.10, 0.022, 0.014), (0, f - 0.018, 0.74))
    return Proto("tapecab", col, M, P, {"beige": 0.008, "beige2": 0.003, "trim": 0.002})


def lamp_cabinet(col, M):
    """A beige cabinet with rows of indicator lamps, switches and two round meters."""
    P = Parts()
    w, d, h = CAB
    f = -d / 2
    P.box("beige", (w, d, h - 0.08), (0, 0, 0.08 + (h - 0.08) / 2))
    P.box("black", (w - 0.06, d - 0.06, 0.08), (0, 0.02, 0.04))
    P.box("trim", (w - 0.10, 0.012, 0.40), (0, f - 0.003, 1.62))
    P.box("beige2", (w - 0.10, 0.014, 0.36), (0, f - 0.004, 1.20))
    P.box("beige2", (w - 0.07, 0.014, 0.80), (0, f - 0.005, 0.54))
    rnd = random.Random(9)
    for r in range(6):
        for c in range(14):
            k = rnd.choice(("lamp_a", "lamp_a", "lamp_g", "lamp_off", "lamp_off", "lamp_off", "lamp_off"))
            P.cyl(k, (-0.286 + c * 0.044, f - 0.008, 1.47 + r * 0.060), (-0.286 + c * 0.044, f - 0.017, 1.47 + r * 0.060), 0.0088, 12)
    for s in (-1, 1):
        P.cyl("black", (s * 0.20, f - 0.008, 1.27), (s * 0.20, f - 0.030, 1.27), 0.072, 40)
        P.cyl("paper", (s * 0.20, f - 0.028, 1.27), (s * 0.20, f - 0.032, 1.27), 0.060, 40)
        P.beam("ink", (s * 0.20, f - 0.034, 1.245), (s * 0.20 + 0.026 * s, f - 0.034, 1.312), 0.003)
    for c in range(12):
        x = -0.275 + c * 0.05
        P.cyl("trim", (x, f - 0.010, 1.09), (x, f - 0.016, 1.09), 0.011, 12)
        P.cyl("chrome", (x, f - 0.012, 1.09), (x, f - 0.036, 1.09 + (0.012 if rnd.random() < 0.6 else -0.012)), 0.0042, 10)
    for k in range(12):
        P.box("black", (w - 0.24, 0.006, 0.010), (0, f - 0.012, 0.22 + k * 0.026))
    P.box("trim", (0.10, 0.022, 0.014), (0, f - 0.018, 0.88))
    return Proto("lampcab", col, M, P, {"beige": 0.008, "beige2": 0.003})


CRT = [(-0.52, 0.10, 10.0), (0.52, 0.10, -10.0)]
CRT_W, CRT_H, CRT_Z = 0.375, 0.285, DESK_Z + 0.245


def old_console(col, M):
    P = Parts()
    P.box("beige2", (1.98, 0.92, 0.045), (0, 0.02, DESK_Z - 0.0225))
    P.box("trim", (1.984, 0.008, 0.030), (0, -0.4425, DESK_Z - 0.0225))
    for s in (-1, 1):
        P.box("beige", (0.42, 0.78, DESK_Z - 0.045), (s * 0.77, 0.04, (DESK_Z - 0.045) / 2))
        for k in range(3):
            P.box("beige2", (0.38, 0.014, 0.19), (s * 0.77, -0.355, 0.13 + k * 0.205))
            P.box("trim", (0.12, 0.018, 0.012), (s * 0.77, -0.368, 0.185 + k * 0.205))
    P.box("beige", (1.12, 0.030, 0.60), (0, 0.38, 0.38))
    for x, y, yaw in CRT:
        a = math.radians(yaw)
        R = Matrix.Rotation(a, 3, "Z")
        o = Vector((x, y, CRT_Z))
        bm = P.bm("beige")
        # housing: a front frame and a body that narrows to the back
        fw, fh = CRT_W + 0.11, CRT_H + 0.105
        rings = []
        for yy, k, up in ((-0.030, 1.0, 0.0), (0.110, 1.0, 0.0), (0.300, 0.72, 0.01), (0.360, 0.66, 0.01)):
            rings.append([bm.verts.new(o + R @ Vector((sx * fw / 2 * k, yy, sz * fh / 2 * k + up - 0.012))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for r0, r1 in zip(rings, rings[1:]):
            for i in range(4):
                bm.faces.new((r0[i], r0[(i + 1) % 4], r1[(i + 1) % 4], r1[i]))
        bm.faces.new(rings[-1])
        inner = [bm.verts.new(o + R @ Vector((sx * CRT_W / 2, -0.030, sz * CRT_H / 2))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        deep = [bm.verts.new(o + R @ Vector((sx * CRT_W / 2 * 0.97, 0.004, sz * CRT_H / 2 * 0.97))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((rings[0][i], rings[0][j], inner[j], inner[i]))
            bm.faces.new((inner[i], inner[j], deep[j], deep[i]))
        for k in range(3):
            c = o + R @ Vector((CRT_W / 2 - 0.02 - k * 0.035, -0.030, -fh / 2 + 0.014))
            P.cyl("black", c, c + R @ Vector((0, -0.012, 0)), 0.0085, 14)
        P.box("beige2", (0.30, 0.26, 0.050), o + Vector((0, 0.11, -fh / 2 - 0.025)), rot=(0, 0, a))
        # a thick keyboard
        kb = Vector((x * 0.92, -0.26, DESK_Z + 0.018))
        P.box("beige", (0.44, 0.17, 0.036), kb, rot=(0.07, 0, 0))
        for r in range(5):
            for c in range(14):
                P.box("ink" if c in (0, 13) or r == 4 else "beige2", (0.0235, 0.0225, 0.012), kb + Vector((-0.1885 + c * 0.029, -0.060 + r * 0.029, 0.0215 + r * 0.0021)), rot=(0.07, 0, 0))
    return Proto("oldconsole", col, M, P, {"beige": 0.006, "beige2": 0.0025, "trim": 0.0015})


# ----------------------------------------------------------------------------- the network wall

GB_C = (-3.3, 55.15)                                                     # lon, lat of the map board's middle
GB_S = 0.262                                                            # meters per degree of latitude
GB_BOARD = (2.75, 3.10)
CITIES = [(51.51, -0.12, 60), (52.48, -1.90, 26), (53.48, -2.24, 26), (53.80, -1.55, 18), (55.86, -4.25, 18), (55.95, -3.19, 13), (51.45, -2.59, 12), (51.48, -3.18, 10),
          (54.97, -1.61, 12), (53.41, -2.98, 10), (52.95, -1.15, 10), (50.91, -1.40, 9), (52.63, 1.30, 7), (50.38, -4.14, 5), (57.15, -2.10, 7), (54.60, -5.93, 8),
          (57.48, -4.22, 3), (52.20, 0.12, 7), (50.82, -0.14, 6), (53.38, -1.47, 9)]


def gb_xy(lon, lat):
    return (lon - GB_C[0]) * math.cos(math.radians(54.5)) * GB_S, (lat - GB_C[1]) * GB_S


def _clip(pts, hw, hh):
    for ax, v, s in ((0, -hw, 1), (0, hw, -1), (1, -hh, 1), (1, hh, -1)):
        out = []
        for i, a in enumerate(pts):
            b = pts[(i + 1) % len(pts)]
            ia, ib = (a[ax] - v) * s >= 0, (b[ax] - v) * s >= 0
            if ia:
                out.append(a)
            if ia != ib:
                t = (v - a[ax]) / (b[ax] - a[ax])
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        pts = out
        if not pts:
            break
    return pts


def gb_land(name, col, key, mat, edge_mat, loc, depth):
    """The land as a raised plate with a glowing coast line; returns its rings in board coordinates."""
    with open(os.path.join(DATA, "gb.json")) as f:
        rings = json.load(f)[key]
    hw, hh = GB_BOARD[0] / 2 - 0.05, GB_BOARD[1] / 2 - 0.05
    R = []
    for r in rings:
        q = _clip([gb_xy(*p) for p in r[:-1]], hw, hh)
        out = []
        for p in q:
            if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.0035:
                out.append(p)
        if len(out) > 4:
            R.append(out)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", depth / 2
    ln = bpy.data.curves.new(name + "_coast", "CURVE")
    ln.dimensions, ln.bevel_depth, ln.bevel_resolution = "3D", 0.0026, 1
    for c in (cu, ln):
        for q in R:
            s = c.splines.new("POLY")
            s.points.add(len(q) - 1)
            z = depth / 2 if c is ln else 0.0
            for p, (x, y) in zip(s.points, q):
                p.co = (x, y, z, 1)
            s.use_cyclic_u = True
    cu.materials.append(mat)
    ln.materials.append(edge_mat)
    for c in (cu, ln):
        o = bpy.data.objects.new(c.name, c)
        o.rotation_euler = (PI / 2, 0, 0)
        o.location = Vector(loc) + Vector((0, -depth / 2, 0))
        e2f.link(o, col)
    return R


def _inside(p, rings):
    c = False
    for r in rings:
        for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
            if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (x1 - x0) * (p[1] - y0) / (y1 - y0):
                c = not c
    return c


def network_sites(rings, n=312):
    """n places on the land, crowded around the cities, none closer together than a lamp."""
    rnd = random.Random(26)
    P, tries = [], 0
    bag = [c for c in CITIES for _ in range(c[2])]
    while len(P) < n and tries < 60000:
        tries += 1
        if rnd.random() < 0.72:
            c = rnd.choice(bag)
            x, y = gb_xy(c[1], c[0])
            s = 0.045 + 0.0016 * c[2] + tries * 2e-6
            q = (x + rnd.gauss(0, s), y + rnd.gauss(0, s))
        else:
            q = (rnd.uniform(-0.85, 0.85), rnd.uniform(-1.42, 1.2))
        if abs(q[1]) < 1.45 and all((q[0] - a) ** 2 + (q[1] - b) ** 2 > 0.026 ** 2 for a, b in P) and _inside(q, rings):
            P.append(q)
    return P


def lamp_field(name, col, G, items, make, strength, halo=False, off=(0.02, 0.10, 0.14), glow_off=0.0):
    """One mesh of many lamps; items = [(x, z, when 0..1 or more, color 0 amber / 1 red, brightness)]. make(bm, x, z)
    -> [(face, [uv of each corner])]. A lamp is lit when "wave" passes its number."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    la = bm.loops.layers.float_color.new("lamp")
    for x, z, when, red, bright in items:
        for f, uvs in make(bm, x, z):
            for lp, q in zip(f.loops, uvs):
                lp[uv].uv = q
                lp[la] = (when / 2, red, bright, 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    mat, nd, bsdf = e2f.material(name, Roughness=0.30, **{"Base Color": e2f.rgba(*off)})
    at = nd.new("ShaderNodeAttribute", attribute_name="lamp")
    s = nd.new("ShaderNodeSeparateColor")
    nd.l.new(at.outputs["Color"], s.inputs[0])
    g = nd.new("ShaderNodeGroup")
    g.node_tree = G
    lit = nd.math("MULTIPLY", nd.math("SUBTRACT", g.outputs["wave"], nd.math("MULTIPLY", s.outputs[0], 2.0)), 70.0, clamp=True)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(nd.new("ShaderNodeUVMap").outputs["UV"], sep.inputs[0])
    dx, dy = nd.math("SUBTRACT", sep.outputs["X"], 0.5), nd.math("SUBTRACT", sep.outputs["Y"], 0.5)
    r = nd.math("MULTIPLY", nd.math("SQRT", nd.math("ADD", nd.math("MULTIPLY", dx, dx), nd.math("MULTIPLY", dy, dy))), 2.0)
    fall = nd.math("SUBTRACT", 1.0, r, clamp=True)
    colr = nd.mix(s.outputs[1], e2f.rgba(*LAMP_AMBER), e2f.rgba(*LAMP_RED))
    if halo:
        em = nd.new("ShaderNodeEmission")
        nd.set(em, "Color", colr)
        nd.set(em, "Strength", nd.math("MULTIPLY", nd.math("MULTIPLY", nd.math("POWER", fall, 2.2), lit), strength))
        add = nd.new("ShaderNodeAddShader")
        nd.l.new(em.outputs[0], add.inputs[0])
        nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
        nd.l.new(add.outputs[0], _output(nd).inputs["Surface"])
        nd.n.remove(bsdf)
    else:
        nd.set(bsdf, "Emission Color", nd.mix(lit, e2f.rgba(*off), colr))
        hot = nd.math("ADD", 0.40, nd.math("MULTIPLY", nd.math("MULTIPLY", fall, fall), 1.5))
        nd.set(bsdf, "Emission Strength", nd.mixf(lit, glow_off, nd.math("MULTIPLY", nd.math("MULTIPLY", hot, s.outputs[2]), strength)))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    if halo:
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return e2f.link(o, col)


def disc_maker(r, y0, y1, n=14):
    """Round lamps: a short cylinder from y0 to y1 (toward the viewer), UV across the face."""
    def make(bm, x, z):
        ring = [(math.cos(2 * PI * k / n), math.sin(2 * PI * k / n)) for k in range(n)]
        a = [bm.verts.new((x + c * r, y1, z + s * r)) for c, s in ring]
        out = [(bm.faces.new(a), [(0.5 + c * 0.5, 0.5 + s * 0.5) for c, s in ring])]
        if abs(y1 - y0) > 1e-5:
            b = [bm.verts.new((x + c * r, y0, z + s * r)) for c, s in ring]
            for k in range(n):
                j = (k + 1) % n
                out.append((bm.faces.new((a[k], b[k], b[j], a[j])), [(0.5 + ring[i][0] * 0.5, 0.5 + ring[i][1] * 0.5) for i in (k, k, j, j)]))
        return out
    return make


def tile_maker(w, h, y0, y1):
    """Square lamp windows with a chamfered edge."""
    def make(bm, x, z):
        q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        a = [bm.verts.new((x + s * (w / 2 - 0.006), y1, z + t * (h / 2 - 0.006))) for s, t in q]
        b = [bm.verts.new((x + s * w / 2, y1 + 0.006, z + t * h / 2)) for s, t in q]
        c = [bm.verts.new((x + s * w / 2, y0, z + t * h / 2)) for s, t in q]
        out = [(bm.faces.new(a), [(0.5 + s * 0.36, 0.5 + t * 0.36) for s, t in q])]
        for u, v, e in ((a, b, 0.42), (b, c, 0.5)):
            for k in range(4):
                j = (k + 1) % 4
                out.append((bm.faces.new((u[k], v[k], v[j], u[j])), [(0.5 + q[i][0] * e, 0.5 + q[i][1] * e) for i in (k, k, j, j)]))
        return out
    return make
