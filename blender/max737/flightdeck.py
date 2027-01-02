"""737 MAX (photoreal remake), set DECK: a flight-deck mock-up for procedures training, standing in the lab. No windows,
empty seats; it never moves. The pieces are in flightdeck_parts.py.

  import flightdeck as FD
  D = FD.build_deck(state="DECK", scene=None, option_text="OPTIONAL AOA INDICATOR", price_text="EXTRA $", vane_text="LEFT VANE")
  p = FD.view("display")                 a seq pose (all of them are in VIEWS);  cam = seq.shot_cam(scene, shot, p, push=0.05)
  cam = FD.camera(name, target, az, dist, height, lens, fstop)          an e2f.Rig

World (meters, floor z = 0): the pilots look along +Y, left (captain's side) = -X; camera az 90 stands behind the seats.
Platform top z = F = 0.16. See api_flightdeck.txt for where things are.

Key functions. `frame` is the frame on which the new look starts to arrive (with dur=2 it is complete on `frame`); each
remembers the look before it, so call them in time order. Without any call everything is as built:
  key_message(D, frame, state, side="L", dur=2)      "EMPTY" (built) "ON" "GHOST" "X" (the X draws itself over 8 frames)
  key_flags(D, frame, on, side="L")                  SPD and ALT flags over the tapes (3 frames)
  key_tape(D, frame, knots, side="LR", linear=False)     the speed tape and its number (built 250; red-black band from 340 up)
  key_alt(D, frame, feet, side="LR", linear=False)       the altitude tape and its number (built 8000; 0..13000)
  key_readouts(D, frame, left_speed, right_speed, left_alt, right_alt, linear=False)     big numbers; they roll between keys.
                                                     The first call also turns both displays to the big-number page, at `frame`.
  key_page(D, frame, "FLIGHT" | "READOUT", side="LR")
  key_trim_index(D, frame, units, linear=False)      0 = full nose down (forward) .. 17; built 5; green band 3 to 8.5
  key_shaker(D, frame_on, frame_off, side="L", amp=0.22)     degrees at the column's foot, a new position every frame
  key_mark(D, frame, side, dur=24)                   the gold marker: grows in over column `side`; a later call moves it over
  key_mark_off(D, frame)
  key_cutout(D, frame, cutout=True, which=(0, 1))    guards lift from `frame`, the toggles go over at frame + 7..10 (back: toggles
                                                     first, then the guards close); done at frame + 16
  key_wheel(D, f0, f1, turns, strain=False, handle=False)    both wheels; + = nose down (the top moves forward).
                                                     handle=True folds the left handle out over the 10 frames before f0
  key_handle(D, frame, out=True, side="L", dur=10)
  key_lock(D, frame, on=True, dur=10)                the steel plate comes in from above and sits on the left wheel's rim
  key_flap(D, frame, detent, dur=16)                 "UP" "1" "2" "5" (built) "10" "15" "25" "30" "40"
  key_option(D, frame, t)                            0..1: the lit wire grows from the message area to the option box (linear)
  show_option(D, a, b)                               the box, its stand and tag render only on frames a..b-1 (built: always there)
  key_vane_tag(D, frame, t)                          0..0.8 the line grows, 0.8..1 the LEFT VANE tag drops in (linear)
  key_price(D, frame, on=True, dur=8)                the price tag beside the left display; key_price_x(D, frame, on=True) crosses it out
  key_dim(D, [(frame, level), ...])                  the room's lamps, 1 = built
Value nodes: "power" of D["disp"][side]["on"] and ["ghost"] (the two message materials).

  bash blender/max737/podset.sh flightdeck.py DECK out/max737/r3d/sets/flightdeck/deck 0,1,2 50 16
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
import engine  # noqa: E402
import racks_parts as rp  # noqa: E402
import xlab  # noqa: E402

seq.fix_path()
import flightdeck_parts as fp  # noqa: E402

F = fp.F
STATES = ("DECK",)


# ----------------------------------------------------------------------------- keys


def _num(o, prop, pts, linear=False):
    for f, v in pts:
        o[prop] = float(v)
        o.keyframe_insert(f'["{prop}"]', frame=f)
        if linear:
            seq.set_linear(o, {f}, f'["{prop}"]')


def _hide(objs, frame, on):
    """Shown (on) or hidden from `frame`; the first key also holds the other state before it."""
    for o in objs:
        for p in ("hide_render", "hide_viewport"):
            e2f.key(o, p, frame - 1, bool(on))
            e2f.key(o, p, frame, not on)


def _power(mat, frame, v, dur):
    s = mat.node_tree.nodes["power"].outputs[0]
    e2f.key_socket(s, frame - 1, s.default_value)
    e2f.key_socket(s, frame - 2 + max(2, dur), v)
    seq.set_linear(mat.node_tree, {frame - 1}, 'nodes["power"]')


def key_message(D, frame, state, side="L", dur=2):
    for sd in side:
        S = D["disp"][sd]
        was = S["msg"]
        if state == was:
            continue
        if state not in ("EMPTY", "ON", "GHOST", "X"):
            raise SystemExit(f"key_message: unknown state {state}")
        for k, nm in (("on", "ON"), ("ghost", "GHOST")):
            if was == nm or state == nm:
                _power(S[k], frame, 1.0 if state == nm else 0.0, dur)
        if state == "X":
            _strokes(S["x"], frame, True)
        elif was == "X":
            _strokes(S["x"], frame, False)
        S["msg"] = state


def _strokes(two, frame, on):
    for k, o in enumerate(two):
        if on:
            _hide([o], frame, True)
            a = frame + 4 * k
            e2f.key(o, "scale", a, 0.0001, 0)
            e2f.key(o, "scale", a + 4, 1.0, 0)
            seq.set_linear(o, {a}, "scale")
        else:
            _hide([o], frame, False)


def key_flags(D, frame, on, side="L"):
    for sd in side:
        for e in D["disp"][sd]["flags"]:
            v = (1.0,) * 3 if on else (0.0001,) * 3
            e2f.key(e, "scale", frame - 1, tuple(e.scale))
            e2f.key(e, "scale", frame + 2, v)


def key_tape(D, frame, knots, side="LR", linear=False):
    for sd in side:
        _num(D["disp"][sd]["ctl"], "speed", [(frame, knots)], linear)


def key_alt(D, frame, feet, side="LR", linear=False):
    for sd in side:
        _num(D["disp"][sd]["ctl"], "alt", [(frame, feet)], linear)


def key_page(D, frame, page, side="LR"):
    for sd in side:
        S = D["disp"][sd]
        if S["page"] != page:
            _hide(S["flight"], frame, page == "FLIGHT")
            _hide(S["readout"], frame, page == "READOUT")
            S["page"] = page


def key_readouts(D, frame, left_speed, right_speed, left_alt, right_alt, linear=False):
    key_page(D, frame, "READOUT")
    for sd, s, a in (("L", left_speed, left_alt), ("R", right_speed, right_alt)):
        key_tape(D, frame, s, sd, linear)
        key_alt(D, frame, a, sd, linear)


def key_trim_index(D, frame, units, linear=False):
    o = D["trim_ptr"]
    e2f.key(o, "rotation_euler", frame, -math.radians(D["trim_th"](units)), 0)
    if linear:
        seq.set_linear(o, {frame}, "rotation_euler")


def key_shaker(D, frame_on, frame_off, side="L", amp=0.22):
    rnd = random.Random(11)
    for sd in side:
        o = D["col_root"][sd]
        fs = list(range(frame_on, frame_off))
        pts = [(frame_on - 1, 0.0, 0.0)]
        for i, f in enumerate(fs):
            k = min(1.0, (i + 1) / 3, (len(fs) - i) / 3)
            sg = 1 if i % 2 else -1
            pts.append((f, sg * k * amp * rnd.uniform(0.6, 1.0), k * amp * 0.55 * rnd.uniform(-1, 1)))
        pts.append((frame_off, 0.0, 0.0))
        for f, a, b in pts:
            e2f.key(o, "rotation_euler", f, (math.radians(a), math.radians(b), 0))
        seq.set_linear(o, {p[0] for p in pts}, "rotation_euler")


def _mark_x(side):
    return (-1 if side == "L" else 1) * fp.SEAT_X


def key_mark(D, frame, side, dur=24):
    o = D["mark"]
    if D.get("mark_at") is None:
        o.location.x = _mark_x(side)
        e2f.key(o, "location", frame, tuple(o.location))
        e2f.key(o, "scale", frame, (0.0001,) * 3)
        e2f.key(o, "scale", frame + 8, (1, 1, 1))
    elif D["mark_at"] != side:
        y, z = o.location.y, fp.MARK_Z
        x0, x1 = _mark_x(D["mark_at"]), _mark_x(side)
        e2f.key(o, "location", frame, (x0, y, z))
        e2f.key(o, "location", frame + dur, (x1, y, z))
    D["mark_at"] = side


def key_mark_off(D, frame):
    o = D["mark"]
    e2f.key(o, "scale", frame, (1, 1, 1))
    e2f.key(o, "scale", frame + 6, (0.0001,) * 3)
    D["mark_at"] = None


def key_cutout(D, frame, cutout=True, which=(0, 1)):
    t = math.radians(fp.TOGGLE)
    g = math.radians(fp.GUARD)
    for i in which:
        tog, grd = D["switch"][i]
        d = 2 * i                                        # the second one a breath later
        if cutout:
            for f, v in ((frame + d, 0.0), (frame + d + 7, g)):
                e2f.key(grd, "rotation_euler", f, v, 0)
            for f, v in ((frame + d + 7, -t), (frame + d + 10, t)):
                e2f.key(tog, "rotation_euler", f, v, 0)
        else:
            for f, v in ((frame + d, t), (frame + d + 3, -t)):
                e2f.key(tog, "rotation_euler", f, v, 0)
            for f, v in ((frame + d + 6, g), (frame + d + 13, 0.0)):
                e2f.key(grd, "rotation_euler", f, v, 0)


def key_handle(D, frame, out=True, side="L", dur=10):
    """Folded, the handle lies in its pocket toward the hub; out, it stands off the wheel's outer face."""
    for sd in side:
        o = D["handle"][sd]
        v = math.radians(-90 if sd == "L" else 90) if out else 0.0
        e2f.key(o, "rotation_euler", frame, o.rotation_euler.y, 1)
        e2f.key(o, "rotation_euler", frame + dur, v, 1)


def key_wheel(D, f0, f1, turns, strain=False, handle=False):
    if handle and abs(D["handle"]["L"].rotation_euler.y) < 0.1:
        key_handle(D, f0 - 10, True)
    for sd in "LR":
        o = D["wheel"][sd]
        a0 = o.rotation_euler.x
        if strain:                                       # it gives a few degrees, comes back, and stays where it was
            n = max(1, round((f1 - f0) / 14))
            step = (f1 - f0) / n
            e2f.key(o, "rotation_euler", f0, a0, 0)
            for k in range(n):
                e2f.key(o, "rotation_euler", round(f0 + step * (k + 0.35)), a0 - math.radians(3.2 - 0.5 * (k % 3)), 0)
                e2f.key(o, "rotation_euler", round(f0 + step * (k + 0.55)), a0 - math.radians(2.6 - 0.5 * (k % 3)), 0)
                e2f.key(o, "rotation_euler", round(f0 + step * (k + 1)), a0, 0)
        else:
            a1 = a0 - 2 * math.pi * turns
            e2f.key(o, "rotation_euler", f0, a0, 0)
            if handle:                                   # cranked: every half turn slows at the ends of the stroke
                n = max(1, round(abs(turns) * 2))
                for k in range(1, n + 1):
                    e2f.key(o, "rotation_euler", round(f0 + (f1 - f0) * k / n), a0 + (a1 - a0) * k / n, 0)
                    if k < n:
                        e2f.key(o, "rotation_euler", round(f0 + (f1 - f0) * (k + 0.16) / n), a0 + (a1 - a0) * (k + 0.07) / n, 0)
            else:
                e2f.key(o, "rotation_euler", f1, a1, 0)
                seq.set_linear(o, {f0}, "rotation_euler")


def key_lock(D, frame, on=True, dur=10):
    o = D["lock"]
    home = Vector(D["lock_home"])
    off = home + Vector((0, -0.34, 0.34))
    a, b = (off, home) if on else (home, off)
    e2f.key(o, "scale", frame - 1 if on else frame + dur, (0.0001,) * 3)
    e2f.key(o, "scale", frame if on else frame + dur - 1, (1, 1, 1))
    e2f.key(o, "location", frame, tuple(a))
    e2f.key(o, "location", frame + dur, tuple(b))


def key_flap(D, frame, detent, dur=16):
    o = D["lever"]["flap"]
    e2f.key(o, "rotation_euler", frame, o.rotation_euler.x, 0)
    e2f.key(o, "rotation_euler", frame + dur, -math.radians(fp.DETENT[str(detent)]), 0)


def _grow(o, frame, t):
    cu = o.data
    cu.bevel_factor_end = t
    cu.keyframe_insert("bevel_factor_end", frame=frame)
    seq.set_linear(cu, {frame}, "bevel_factor_end")


def key_option(D, frame, t):
    _grow(D["wire"], frame, t)


def show_option(D, a, b):
    seq.only([D["option"], D["wire"]], a, b)


def key_vane_tag(D, frame, t):
    _grow(D["vane_line"], frame, min(1.0, t / 0.8))
    k = max(0.0001, (t - 0.8) / 0.2)
    e2f.key(D["vane_tag"], "scale", frame, (k,) * 3)


def key_price(D, frame, on=True, dur=8):
    o = D["price"]
    e2f.key(o, "scale", frame, tuple(o.scale))
    e2f.key(o, "scale", frame + dur, (1, 1, 1) if on else (0.0001,) * 3)


def key_price_x(D, frame, on=True):
    _strokes(D["price_x"], frame, on)


def key_dim(D, pts):
    for o, p in D["lights"].values():
        for f, v in pts:
            e2f.key(o.data, "energy", f, p * v)


# ----------------------------------------------------------------------------- light and build


def light_set(col):
    A = {}

    def area(name, loc, aim, size, power, color=(1.0, 0.95, 0.88), spread=None):
        o = e2f.area_light(name, loc, aim, size, power, color, col, spread)
        o.visible_camera = False
        A[name] = (o, power)

    cool, warm = (0.76, 0.87, 1.0), (1.0, 0.91, 0.80)
    area("wall_wash", (0.0, 6.0, 8.2), (0.0, 8.0, 3.0), (20.0, 0.8), 190, cool)
    area("wall_wash_left", (-13.0, 6.0, 8.2), (-13.0, 8.0, 3.0), (10.0, 0.8), 110, cool)
    area("room_soft", (0.0, -1.0, 8.6), (0.0, 1.0, 0.0), (14.0, 6.0), 120, (0.92, 0.96, 1.0))
    area("key", (-2.6, -2.4, 3.3), (0.0, 0.1, 0.75), (1.5, 1.1), 105, warm)
    area("rim", (2.6, 2.6, 2.9), (0, 0.1, 0.9), (2.6, 0.5), 120, cool)
    area("fill", (2.5, -2.6, 2.4), (0.1, 0.2, 0.8), (2.0, 1.4), 60, cool)
    area("console", (0.25, -0.35, 2.55), (0.0, 0.10, 0.65), (0.7, 0.5), 11, warm, 90)
    area("side", (-1.75, -0.35, 1.75), (-0.19, 0.34, F + 0.52), (0.9, 0.5), 30, (1.0, 0.95, 0.88), 110)
    area("task", (0.0, 0.600, F + 1.006), (0.0, 0.84, F + 0.68), (1.66, 0.016), 2.6, warm)        # the strip under the shield
    return A


def build_deck(state="DECK", scene=None, option_text="OPTIONAL AOA INDICATOR", price_text="EXTRA $", vane_text="LEFT VANE"):
    if state not in STATES:
        raise SystemExit(f"unknown state {state}: {STATES}")
    col = e2f.collection("flightdeck")
    M = fp.materials(engine.materials())
    xlab.build_room(col, M)
    fp.load_glyphs()
    fp.measure()
    D = {"state": state, "col": col, "M": M, "lights": light_set(col), "disp": {}, "col_root": {}, "wheel": {}, "handle": {}}
    fp.build_platform(D)
    fp.build_panel(D)
    fp.build_console(D)
    for side, s in (("L", -1), ("R", 1)):
        fp.build_column(D, side)
        fp.build_seat(D, s * fp.SEAT_X, f"seat_{side}")
    fp.build_jump(D)
    fp.build_mark(D)
    bpy.context.view_layer.update()
    fp.build_option(D, option_text, price_text)
    fp.build_tags(D, vane_text, price_text)
    D["lock_home"] = tuple(D["lock"].location)
    return D


# ----------------------------------------------------------------------------- cameras

_L = tuple(fp.on_panel(-fp.DISP_X, fp.DISP_Z))
VIEWS = {
    # (name, target, az, dist, height, lens, f-stop)
    "DECK": [
        ("wide", (-0.02, 0.28, 0.80), 79, 2.30, 1.48, 28, 8.0),
        ("display", (_L[0], _L[1], _L[2] - 0.028), 92, 0.78, 0.24, 48, 8.0),
        ("displays", (0.0, 0.74, 0.92), 90, 1.62, 0.50, 30, 8.0),
        ("console", (0.0, 0.20, 0.64), 86, 0.86, 0.86, 30, 8.0),
        ("switches", (0.088, 0.125, 0.668), 86, 0.27, 0.30, 45, 11.0),
        ("wheel", (-0.19, 0.33, 0.705), 158, 0.62, 0.26, 42, 8.0),
        ("trim", (-0.135, 0.435, 0.785), 108, 0.27, 0.33, 45, 11.0),
        ("column", (-0.53, 0.40, 0.80), 62, 0.98, 0.42, 36, 5.6),
        ("columns", (0.0, 0.45, 0.86), 90, 1.00, 0.66, 22, 8.0),
        ("handover", (0.0, 0.36, 0.80), 90, 1.95, 0.92, 30, 8.0),
        ("flap", (0.095, 0.455, 0.785), 80, 0.36, 0.34, 42, 8.0),
        ("option", (-1.04, 0.52, 1.00), 97, 1.75, 0.86, 42, 8.0),
        ("price", (-0.42, 0.76, 0.93), 90, 0.85, 0.20, 42, 8.0),
        ("seats", (0.0, -0.10, 0.70), 40, 3.2, 1.25, 34, 8.0),
    ],
}


def view(name, state="DECK"):
    n, t, az, d, h, lens, f = next(v for v in VIEWS[state] if v[0] == name)
    return seq.pose(t, az, d, h, lens=lens, fstop=f)


camera = engine.camera                          # camera(name, target, az, dist, height, lens=35, fstop=None) -> e2f.Rig


def settings(scene):
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    e2f.world(scene, (0.006, 0.008, 0.012))


# the stills: 0.. = every view as built, then the keyed looks. (view, what is keyed for it)
def demo(D):
    """Keys the looks one after another on widely spaced frames and returns [(view, frame)] after the plain views."""
    out = []
    n = len(VIEWS["DECK"])
    f = n + 20
    key_alt(D, 0, 8000); key_tape(D, 0, 250)
    show_option(D, 1, None)
    key_message(D, f - 15, "ON"); out += [("display", f), ("wide", f + 1)]                                         # noqa: E702
    for t, fr in ((0.0, f + 1), (1.0, f + 9)):
        key_vane_tag(D, fr, t)
    out.append(("display_tag", f + 10))
    key_option(D, f + 1, 0.0); key_option(D, f + 11, 1.0); out.append(("option", f + 12))                              # noqa: E702
    key_price(D, f); key_price_x(D, f + 2); out.append(("price", f + 13))                                          # noqa: E702
    f += 30
    key_message(D, f, "GHOST"); key_flags(D, f, True); out.append(("display", f + 5))                              # noqa: E702
    key_message(D, f + 8, "X"); out.append(("display", f + 20))                                                    # noqa: E702
    key_cutout(D, f - 10); key_wheel(D, f - 10, f, -0.5, handle=True); out += [("console", f + 8), ("switches", f + 9)]                 # noqa: E702
    key_lock(D, f + 10); key_flap(D, f, "UP"); key_trim_index(D, f - 1, 5); key_trim_index(D, f + 10, 1.2)              # noqa: E702
    out += [("wheel", f + 22), ("flap", f + 23), ("trim", f + 24)]
    f += 40
    key_flags(D, f - 8, False)
    key_tape(D, f - 10, 250); key_tape(D, f, 352); out.append(("display", f))                                      # noqa: E702
    key_alt(D, f + 24, 8000); key_shaker(D, f, f + 20); key_mark(D, f - 10, "L"); out += [("column", f + 6), ("columns", f + 7)]             # noqa: E702
    key_readouts(D, f + 25, 215, 236, 900, 1180); out.append(("displays", f + 26))                                 # noqa: E702
    f += 40
    key_page(D, f, "FLIGHT"); key_message(D, f, "EMPTY"); key_cutout(D, f, False); key_mark(D, f, "R")            # noqa: E702
    key_price(D, f, False); key_wheel(D, f, f + 28, 0, strain=True); key_lock(D, f, False)                          # noqa: E702
    out += [("switches", f + 4), ("wheel", f + 5), ("handover", f + 12), ("handover", f + 26), ("switches", f + 27), ("display", f + 28)]
    return out


EXTRA_VIEWS = {"display_tag": ((-0.63, 0.76, 0.93), 84, 0.95, 0.30, 42, 8.0)}

if __name__ == "__main__":
    import time
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    STATE = argv[argv.index("--state") + 1].upper() if "--state" in argv else "DECK"
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(os.getcwd(), "out/max737/r3d/sets/flightdeck/deck.blend")
    scene = e2f.reset(frames=200)
    settings(scene)
    D = build_deck(STATE, scene)
    names = [v[0] for v in VIEWS[STATE]]
    shots = [(nm, i) for i, nm in enumerate(names)] + demo(D)
    rigs = {v[0]: camera(f"cam_{v[0]}", *v[1:]) for v in VIEWS[STATE]}
    rigs.update({k: camera(f"cam_{k}", *v) for k, v in EXTRA_VIEWS.items()})
    for nm, f in shots:
        e2f.cut_to(scene, rigs[nm], f)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, "FRAMES", ",".join(str(f) for _, f in shots), shots, "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), f"{time.time() - T0:.1f}s")
