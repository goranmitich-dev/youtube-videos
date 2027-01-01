"""737 MAX (video 14, photoreal remake), set BENCH: the instrument bench.

Build and render a state's stills (all views, one per frame):
    bash blender/max737/podset.sh maxbench.py REC out/max737/r3d/sets/maxbench/rec 0,1,2 50 16

maxbench.py (+ maxbench_parts.py): the instrument BENCH. FINAL (names as in the draft)
World: New Glenn's lab room (GPS Down's bench and shelves); bench top z .90, centered on (0,0), props face -Y (azimuth 90 = straight on). Scene set "BENCH".
    import maxbench as mb
    B = mb.build_bench(STATE, scene, **opts)   -> {"M","col","state","top","lights","room"} + the state's props.  opts are named per state below; room=False = no room
    mb.view_pose(STATE, view) -> pose for seq.shot_cam;   mb.VIEWS[STATE] = [(view, target, az, dist, height, lens, fstop)];   mb.key_dim(B, [(frame, level)]) lamps
key_x(prop, frame, value) sets one key; give two or more. Every prop has "root" (an empty: move, turn), and can be built alone: mb.build_box(name, col, M, loc, yaw, ...), M = mb.materials().

STATE    shots                views                          props in B (with what the camera sees at the start if nothing is keyed)
REC      6 65 83 84 101 127   front pen low                  "rec" (1.1 m bed, pen at x +.35), "trim" (neutral), "box" (lamp off, flag down)
LEVEL    80                   front binder                   "rec" (.86 m bed), "binder"
TAPE     76-79 106            start reset five count long    "rec" (2.5 m bed); behind it at x: "trim" -.86, "box" -.50, "countdown" -.10 (reads 5), "count" +.42 (reads 00)
NEEDLES  4                    front angle                    "needles" (both needles and the gap's plate showing: key them from the first frame)
PLOT     30 32 34             front angle wide               "plot" (axes printed, no curve, pen parked right).  wide = 32: no shelves behind, calm and dark for the long name
FORCE    85                   front close                    "force" (0 lb; the limit mark is away until key_limit)
BARS     104                  front                          "force", "force2", "timer" (0:00)
CAP      128                  front                          "force" (gold, PILOT), "mcas" (red, MCAS; its stop is at 60 on the scale), scales without numbers
WATCH    45 46 141            cap robot watch                "watch" (0 s), "cap" and "robot" BOTH at home in the same place: key_slide one of them away
WORD     81                   front                          "word" (X showing until key_cross)

RECORDER   T = mb.trace(R, events, f0, x0=None, speed=.0012, drive="paper", run=None, y0=None, f1=None, w=.0044)      ONCE per recorder, all events in one list
             events = [(frame, "down"|"up"|"mark", size[, frames it takes]), ...]   size 1.0 = a full push, 60 mm of the 196 mm the paper has; default 14 frames x size;
             "down" red, "up" gold, "mark" a dark spike. Events before f0 are already on the paper at f0. Left = older; the pen is always at the newest point.
             mb.pushes(n, f0, every=30, gap=12, down=1, up=1) makes n red steps, each answered by gold (up=0: red only).
             Red alone sinks 60 mm a push: three pushes of 1.0 fill the paper (it prints WARNING when a line leaves the print); use size .5 for shot 65. y0 = height of the start line (m, 0 = middle).
             drive="paper": the pen stands at x0, the paper runs left.  drive="pen": the paper lies still, the pen carriage travels RIGHT from x0 (shots 76-79; start x0 -1.05).
             run = [(frame, meters from the start), ...] changes the speed (either drive); .0012 m a frame = 36 mm a second.
             mb.pen_at(R, T, frame) -> world (x, y, z) of the pen tip, to aim or move a camera with it
MCAS BOX   opts box="MCAS".  key_box(B["box"], frame, 0..1) red lamp;  key_reset(B["box"], f0) flag up: moves f0, upright f0+4, still f0+7;  up=False = down again
TRIM       key_trim(B["trim"], frame, v)   v -1 NOSE DOWN (red band) .. 0 .. +1 NOSE UP (gold band)
COUNTER    key_count(B["count"], [(frame, n), ...])   one call; reads n ON that frame, the drums turn in the 3 frames before.  set_count(S, n) for a still
COUNTDOWN  key_countdown(B["countdown"], f0, step=30, start=5)   5 until f0+step, then one less every `step` frames, 0 at f0+5*step  (78 and 106 are 72 and 84 frames: step 12-15)
BINDER     opts pages=4 (loose sheets).  key_pages(B["binder"], a, b, n=3)   each sheet turns once
NEEDLES    opts gap="21°", sensor=25, actual=4 (the gap arc is built between these two).  key_sensor(N, f, deg);  key_actual(N, f, deg, grow=0..1);  key_gap(N, f, 0..1)   deg above level
PLOT       opts x="PULL", y="COLUMN FORCE".  mb.draw(P, curve, f0, f1, color=None)   in time order; the pen moves to the start in the 14 frames before f0; f1 <= f0 = already drawn.
             curve = mb.REQUIRED | mb.MAX | mb.MATCH (lies on REQUIRED) | [(u, v) 0..1 ...];  color = None (dark ink) | mb.RED | mb.GREEN | [(u, color), ...];  mb.MAX_COLORS = dark, red from u .56
FORCE      key_force(F, frame, pounds 0..150);  key_limit(F, frame, 0..1) the 75 LB mark grows from the case's right edge;  key_cap(F, frame, 0..1) the steel stop (CAP state)
             opts plate="COLUMN FORCE", limit="75 LB", plates=(left, right) for BARS and CAP.  Small unit for 82: mb.build_force("small", B["col"], B["M"], loc, yaw, scale=.5)
TIMER      key_timer(B["timer"], [(frame, seconds), ...])   once; m:ss up to 9:59
WATCH      key_watch(W, f0, seconds=3) real time, stops dead on 3;  key_slide(prop, a, b, "in"|"out", side=1) side 1 = right, -1 = left
WORD       opts word="MCAS", cross=None (dark ink; or a words color).  key_cross(W, a, b) two strokes, nothing before a

SIZES  recorder: bed x length, .36 deep, slope 16 deg, root (0, -.215, .90), paper .24 wide | trim .18 w x .20 h | box .156 w | drum case 1 digit .14, 2 digits .18 w | needles .58 x .40 | plotter .72 x .46
       force .24 w x .43 h | timer .20 w | watch .16 w x .22 h | cap .24 | robot .20 h | word .30 w x .32 h
Value nodes: B["box"]["lamp"] "glow"; rec["paper"] "feed"; rec["barrel"] / plot["barrel"] "red","gold" (the pen shows its ink); needles["gap"] "limit".
NOTES  trace/draw ink is a see-through-until-drawn strip: nothing to key. Colored parts are words' paint colors with a little light of their own (they stay true in the dim room).
       The watch's dial is 12 seconds a turn, so that 3 s is a quarter turn. Every move can be seen with `--state REC_ANIM` (any state + _ANIM), frames 0-90: anim() in maxbench.py is the example to copy.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
import clocks  # noqa: E402  (GPS Down's bench: the room, the shelves, the lights)
import clocks_parts as cp  # noqa: E402
import engine  # noqa: E402

seq.fix_path()
import maxbench_parts as mp  # noqa: E402
import words  # noqa: E402
from maxbench_parts import (GOLD, GREEN, MATCH, MAX, MAX_COLORS, RED, REQUIRED, SPEED, STEP, build_binder, build_box, build_cap, build_drums, build_force, build_needles, build_plotter,  # noqa: E402,F401
                            build_recorder, build_riser, build_robot, build_timer, build_trim, build_watch, build_word, draw, key_actual, key_box, key_cap, key_count, key_countdown,
                            key_cross, key_force, key_gap, key_limit, key_pages, key_reset, key_sensor, key_slide, key_timer, key_trim, key_watch, pen_at, set_count, set_force, set_watch, trace)

TOP = clocks.TOP
STATES = ("REC", "LEVEL", "TAPE", "NEEDLES", "PLOT", "FORCE", "BARS", "CAP", "WATCH", "WORD")
YR = -0.215                                   # the recorder stands here; the riser with the small instruments behind it
YI = 0.085


def materials():
    M = clocks.materials()
    M.update(mp.part_materials())
    return M


def _lights(col, state):
    """GPS Down's bench lights, spread along the recorder for the long props: {name: (light, full power)}."""
    A = clocks.light_set(col, state)
    cool, warm = (0.78, 0.88, 1.0), (1.0, 0.94, 0.86)

    def area(name, loc, aim, size, power, color):
        o = e2f.area_light(name, loc, aim, size, power, color, col)
        o.visible_camera = False
        A[name] = (o, power)

    def drop(*names):
        for n in names:
            o, _ = A.pop(n)
            bpy.data.objects.remove(o, do_unlink=True)

    if state in ("REC", "LEVEL"):
        drop("key", "rim", "fill")
        area("key", (-1.15, -0.55, TOP + 1.20), (0.0, -0.15, TOP + 0.10), (0.80, 0.60), 32, warm)
        area("rim", (0.85, 1.05, TOP + 1.00), (0.0, 0.0, TOP + 0.10), (1.20, 0.30), 22, cool)
        area("fill", (0.5, -1.55, TOP + 0.55), (0.0, 0.0, TOP + 0.15), (1.20, 0.40), 9, (0.90, 0.95, 1.0))
    elif state == "TAPE":
        drop("key", "rim", "fill")
        area("key", (0.0, -0.50, TOP + 1.35), (0.0, -0.15, TOP + 0.10), (3.0, 0.45), 40, warm)
        area("rim", (0.0, 1.10, TOP + 1.00), (0.0, 0.0, TOP + 0.10), (3.0, 0.30), 42, cool)
        area("fill", (0.0, -1.65, TOP + 0.50), (0.0, 0.0, TOP + 0.15), (3.0, 0.40), 20, (0.90, 0.95, 1.0))
    elif state in ("FORCE", "BARS", "CAP", "WORD", "NEEDLES"):
        drop("key")
        area("key", (-1.05, -1.05, TOP + 1.00), (0, -0.05, TOP + 0.20), (0.80, 0.60), 36, warm)
    return A


def _bench(col, M, length=2.40):
    b = clocks.build_bench(col, M)
    b.scale.x = length / 2.40
    return b


def build_bench(state, scene=None, col=None, M=None, room=True, box="MCAS", gap="21°", sensor=25.0, actual=4.0, x="PULL", y="COLUMN FORCE", word="MCAS",
                limit="75 LB", plate="COLUMN FORCE", plates=None, pages=4, cross=None):
    """The set with one state's props (see the module docstring for what comes back)."""
    if state not in STATES:
        raise SystemExit(f"unknown state {state}: {STATES}")
    scene = scene or bpy.context.scene
    scene.cycles.transparent_max_bounces = max(scene.cycles.transparent_max_bounces, 16)
    col = col or e2f.collection("maxbench_set")
    M = M or materials()
    B = {"M": M, "col": col, "state": state, "top": TOP, "lights": _lights(col, state), "room": clocks.build_room(col, M) if room else None}
    _bench(col, M, 3.30 if state == "TAPE" else 2.40)
    if room and state != "PLOT":                # the plotter's wide view carries a long name in mid-air: nothing bright behind it
        clocks.build_shelves(col, M, w=5.4 if state == "TAPE" else 3.6)
    if state == "REC":
        h = build_riser("riser", col, M, (0.0, YI, TOP), 1.10)
        B["rec"] = build_recorder("rec", col, M, (0, YR, TOP), length=1.10)
        B["trim"] = build_trim("trim", col, M, (-0.02, YI, TOP + h), 0)
        B["box"] = build_box("mcasbox", col, M, (0.285, YI, TOP + h), 0, box, 1.25)
    elif state == "LEVEL":
        B["rec"] = build_recorder("rec", col, M, (-0.20, YR, TOP), length=0.86)
        B["binder"] = build_binder("binder", col, M, (0.505, YR + 0.01, TOP), -5, pages)
    elif state == "TAPE":
        h = build_riser("riser", col, M, (0.0, YI, TOP), 2.50)
        B["rec"] = build_recorder("rec", col, M, (0, YR, TOP), length=2.50)
        B["rec"]["x0"] = -1.02
        B["trim"] = build_trim("trim", col, M, (-0.86, YI, TOP + h), 0)
        B["box"] = build_box("mcasbox", col, M, (-0.50, YI, TOP + h), 0, box, 1.25)
        B["countdown"] = build_drums("countdown", col, M, (-0.10, YI - 0.065, TOP + h), 0, 1, 1.55, 5)
        B["count"] = build_drums("count", col, M, (0.42, YI - 0.065, TOP + h), 0, 2, 1.55, 0)
    elif state == "NEEDLES":
        B["needles"] = build_needles("needles", col, M, (0, -0.10, TOP), 0, gap, sensor, actual)
    elif state == "PLOT":
        B["plot"] = build_plotter("plot", col, M, (0, -0.16, TOP), 0, x, y)
    elif state == "FORCE":
        B["force"] = build_force("force", col, M, (0, -0.10, TOP), 0, plate=plate, limit=limit)
    elif state == "BARS":
        p = plates or (plate, plate)
        B["force"] = build_force("force", col, M, (-0.30, -0.10, TOP), 4, plate=p[0], limit=None)
        B["force2"] = build_force("force2", col, M, (-0.03, -0.10, TOP), 0, plate=p[1], limit=None)
        B["timer"] = build_timer("timer", col, M, (0.285, -0.12, TOP), -8, h=0.062)
    elif state == "CAP":
        p = plates or ("PILOT", "MCAS")
        B["force"] = build_force("force", col, M, (-0.15, -0.10, TOP), 3, plate=p[0], numbers=False, limit=None)
        B["mcas"] = build_force("mcas", col, M, (0.15, -0.10, TOP), -3, plate=p[1], color=RED, numbers=False, limit=None, cap_at=60.0)
    elif state == "WATCH":
        B["watch"] = build_watch("watch", col, M, (-0.17, -0.14, TOP), 6)
        B["cap"] = build_cap("cap", col, M, (0.14, -0.10, TOP), -24, 0.95)
        B["robot"] = build_robot("robot", col, M, (0.11, -0.13, TOP), -14, 1.15)
    elif state == "WORD":
        B["word"] = build_word("word", col, M, (0, -0.10, TOP), 0, word, cross)
    return B


camera = engine.camera      # camera(name, target, az, dist, height, lens=35, fstop=None) -> e2f.Rig, posed at frame 0

VIEWS = {
    # state: [(view name, target, az, dist, height, lens, f-stop)]
    "REC": [("front", (0.04, -0.12, TOP + 0.13), 90, 1.15, 0.66, 45, 8.0), ("pen", (0.20, -0.17, TOP + 0.12), 72, 0.60, 0.36, 45, 8.0), ("low", (0.10, -0.10, TOP + 0.16), 112, 0.95, 0.34, 45, 5.6)],
    "LEVEL": [("front", (0.21, -0.20, TOP + 0.06), 88, 1.14, 0.78, 45, 8.0), ("binder", (0.36, -0.20, TOP + 0.08), 74, 0.72, 0.52, 45, 8.0)],
    "TAPE": [("start", (-0.84, -0.12, TOP + 0.16), 84, 0.98, 0.50, 42, 8.0), ("reset", (-0.52, -0.10, TOP + 0.16), 88, 0.80, 0.46, 42, 8.0), ("five", (-0.12, -0.10, TOP + 0.16), 92, 0.80, 0.46, 42, 8.0),
             ("count", (0.30, -0.12, TOP + 0.14), 100, 1.05, 0.62, 42, 8.0), ("long", (0.05, -0.12, TOP + 0.10), 128, 1.55, 0.62, 40, 11.0)],
    "NEEDLES": [("front", (0.0, -0.10, TOP + 0.155), 90, 1.14, 0.20, 45, 8.0), ("angle", (0.02, -0.10, TOP + 0.155), 64, 1.08, 0.14, 45, 8.0)],
    "PLOT": [("front", (0.0, -0.16, TOP + 0.130), 90, 0.90, 0.66, 45, 8.0), ("angle", (0.05, -0.16, TOP + 0.150), 62, 0.66, 0.36, 45, 8.0), ("wide", (0.0, -0.05, TOP + 0.24), 84, 1.60, 0.52, 38, 4.0)],
    "FORCE": [("front", (0.03, -0.10, TOP + 0.215), 84, 1.02, 0.13, 45, 8.0), ("close", (0.045, -0.10, TOP + 0.250), 66, 0.62, 0.06, 45, 8.0)],
    "BARS": [("front", (-0.02, -0.10, TOP + 0.200), 90, 1.18, 0.14, 45, 8.0)],
    "CAP": [("front", (0.0, -0.10, TOP + 0.200), 88, 1.08, 0.14, 45, 8.0)],
    "WATCH": [("cap", (0.0, -0.12, TOP + 0.085), 88, 0.80, 0.18, 45, 8.0), ("robot", (0.0, -0.12, TOP + 0.085), 88, 0.80, 0.18, 45, 8.0), ("watch", (-0.14, -0.14, TOP + 0.10), 78, 0.58, 0.08, 50, 8.0)],
    "WORD": [("front", (0.0, -0.10, TOP + 0.150), 84, 0.90, 0.10, 45, 8.0)],
}


def view_pose(state, name):
    """A view as a pose for seq.shot_cam / seq.nudge."""
    for v in VIEWS[state]:
        if v[0] == name:
            return seq.pose(v[1], v[2], v[3], v[4], lens=v[5], fstop=v[6])
    raise SystemExit(f"no view {name} in {state}: {[v[0] for v in VIEWS[state]]}")


def settings(scene):
    clocks.settings(scene)


key_dim = clocks.key_dim      # key_dim(B, [(frame, level), ...]): the room's and the bench's lamps, 1 = full


def pushes(n, f0, every=30, gap=12, down=1.0, up=1.0):
    """n red steps `every` frames apart, each answered by a gold one `gap` frames later: events for trace()."""
    out = []
    for i in range(n):
        out.append((f0 + i * every, "down", down))
        if up:
            out.append((f0 + i * every + gap, "up", up))
    return out


def demo(B, state):
    """A still moment of every state (frames 0..9 show nearly the same thing)."""
    if state == "REC":
        ev = pushes(6, -590, 100, 44, 1.0, 1.0)[:-1] + [(-46, "up", 0.55)]
        trace(B["rec"], ev, 0, speed=0.0012)
        key_trim(B["trim"], 0, -0.45)
        key_box(B["box"], 0, 1.0)
        key_reset(B["box"], -20)
    elif state == "LEVEL":
        trace(B["rec"], pushes(9, -600, 66, 28, 0.6, 0.6), 0)
        key_pages(B["binder"], -18, 24, 3)
    elif state == "TAPE":
        trace(B["rec"], pushes(21, -1920, 90, 36), 0, x0=0.96, drive="pen", run=[(-2000, 0.0), (0, 2.08), (900, 2.10)])
        key_trim(B["trim"], 0, -0.8)
        key_box(B["box"], 0, 1.0)
        key_reset(B["box"], -20)
        key_countdown(B["countdown"], -75)
        key_count(B["count"], [(0, 21)])
    elif state == "NEEDLES":
        key_gap(B["needles"], 0, 1.0)
    elif state == "PLOT":
        draw(B["plot"], REQUIRED, 0, 0)
        draw(B["plot"], MAX, -80, 1, MAX_COLORS)
    elif state == "FORCE":
        key_force(B["force"], 0, 107)
        key_limit(B["force"], 0, 1.0)
    elif state == "BARS":
        key_force(B["force"], 0, 96)
        key_force(B["force2"], 0, 101)
        key_timer(B["timer"], [(-30, 100), (0, 128), (30, 128)])
    elif state == "CAP":
        key_force(B["force"], 0, 100)
        key_force(B["mcas"], 0, 59)
        key_cap(B["mcas"], 0, 1.0)
    elif state == "WATCH":
        key_watch(B["watch"], -200)
        key_slide(B["cap"], 0, 1, "out")
        key_slide(B["robot"], 0, 1, "in")


def anim(B, state):
    """Every key_* in motion over frames 0..90: the motion check (--anim)."""
    if state in ("REC", "LEVEL"):
        trace(B["rec"], [(-60, "down", 1.0), (10, "up", 1.0), (50, "down", 1.0), (75, "mark", 1.0)], 0)
        if state == "REC":
            for f, v in ((0, -1), (10, -1), (24, 0), (50, 0), (64, -1)):
                key_trim(B["trim"], f, v)
            for f, v in ((46, 0), (50, 1)):
                key_box(B["box"], f, v)
            key_reset(B["box"], 30)
        else:
            key_pages(B["binder"], 5, 85, 3)
    elif state == "TAPE":
        trace(B["rec"], [(10, "down", 1), (30, "up", 1)] + pushes(8, 50, 5, 2.5), 0, x0=-1.05, drive="pen", run=[(0, 0), (48, 0.10), (90, 0.9)])
        key_reset(B["box"], 30)
        key_countdown(B["countdown"], 10, 12)
        key_count(B["count"], [(0, 1)] + [(50 + 5 * i, 2 + i) for i in range(8)])
    elif state == "NEEDLES":
        N = B["needles"]
        for f, v in ((0, 4), (20, 26.5), (28, 25)):
            key_sensor(N, f, v)
        for f, g in ((39, 0), (52, 1)):
            key_actual(N, f, 4, g)
        for f, g in ((54, 0), (70, 1)):
            key_gap(N, f, g)
    elif state == "PLOT":
        draw(B["plot"], REQUIRED, 10, 40)
        draw(B["plot"], MAX, 55, 88, MAX_COLORS)
    elif state in ("FORCE", "BARS", "CAP"):
        for f, v in ((0, 20), (50, 107)):
            key_force(B["force"], f, v)
        if state == "FORCE":
            for f, v in ((60, 0), (70, 1)):
                key_limit(B["force"], f, v)
        elif state == "BARS":
            for f, v in ((0, 10), (45, 98)):
                key_force(B["force2"], f, v)
            key_timer(B["timer"], [(0, 0), (90, 135)])
        else:
            for f, v in ((0, 0), (40, 59)):
                key_force(B["mcas"], f, v)
            for f, v in ((20, 0), (30, 1)):
                key_cap(B["mcas"], f, v)
    elif state == "WATCH":
        key_watch(B["watch"], 0)
        key_slide(B["cap"], 20, 40, "out")
        key_slide(B["robot"], 45, 65, "in")
    elif state == "WORD":
        key_cross(B["word"], 20, 40)


if __name__ == "__main__":
    import time
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(os.getcwd(), "out/max737/r3d/sets/maxbench/maxbench.blend")
    STATE = argv[argv.index("--state") + 1].upper() if "--state" in argv else "REC"
    ANIM = STATE.endswith("_ANIM") or "--anim" in argv
    STATE = STATE.replace("_ANIM", "")
    t0 = time.time()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    views = VIEWS[STATE]
    scene = e2f.reset(frames=100 if ANIM else len(views))
    settings(scene)
    B = build_bench(STATE, scene)
    (anim if ANIM else demo)(B, STATE)
    for i, (name, target, az, dist, height, lens, fstop) in enumerate(views[:1] if ANIM else views):
        e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), f"{time.time() - t0:.1f}s")
