"""GPS Down (video 17, photoreal remake), set BENCH, part CLOCKS: the time instruments on the lab bench.

Build a state and render its stills (Git Bash, from the repo root); --state ALL builds all nine beside each other:
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/clocks.py -- out/gpsdown/r3d/sets/clocks/WEEK.blend --state WEEK [--anim]
  bash blender/gpsdown/podrender.sh out/gpsdown/r3d/sets/clocks/WEEK.blend out/gpsdown/r3d/sets/clocks/WEEK 0,1 50 24

CLOCKS (BENCH) -- blender/gpsdown/clocks.py (room, bench, lights, states, cameras) + clocks_parts.py (the instruments)
Sheet: out/gpsdown/r3d/sets/clocks_sheet.png (19 tiles). Full: clocks_full_1 (week counter), _2 (backup clock), _3 (clock and crystal).

    import clocks, clocks_parts as cp
    C = clocks.build_clocks(STATE)      -> {"M", "col", "room", "lights", "state", "top"} + the state's props; room=False leaves the room and shelves out
    cam = clocks.camera(name, target, az, dist, height, lens, fstop)     e2f.Rig; az 0 = camera on +X, 90 = on -Y
    clocks.VIEWS[STATE] = [(view, target, az, dist, height, lens, fstop), ...];  clocks.settings(scene);  clocks.key_dim(C, [(frame, level), ...]) lamps, 1 = full
    clocks.demo(C) keys each state's movement over frames 10-50 (build with --anim to see it): copy from it.
In a chapter start the scene as set "ENGINE" (dark world, 32 see-through layers).

Bench top 2.4 x .9 m centered on (0, 0), z .90, front edge y -.45, shelves behind at y 2.05. Props face -Y at yaw 0. Small things: keep f/8 to f/16.

STATE     shot  props                                  key it with                                                            views (sheet tile)
CLOCKS    105   C["atomic"], C["crystal"]              cp.text_steps(C["atomic"]["display"], [(0, "10:24:36"), (30, "10:24:37")])   pair 1, atomic 2, crystal 3
                clock at (-.10, .12); crystal board at (.262, -.215) on a small mat
SLIDE     126   C["racks"] = K                         cp.slide_in(K, a, b); cp.key_glow(K["module"], [(b, 0), (b+10, 1)]); cp.blink(K, a, b, rate=6)   wide 4, module 5
BACKUP    113   C["racks"] = K, module in, green       cp.key_glow(K["module"], ...), cp.blink                                  wide 6, module 7
                three cabinets, fronts at y 0, the module's face centered at (0, 0, 1.32). No bench in these two states.
CABINET   164   C["cabinet"] = B                       cp.swap(B, a, b): crystal lifts out to the upper left (gone by 60%), clock module comes from the right,
                                                       lands on b; its lamps and the tray lamp go amber -> green b..b+5           tray 8, board 9
                build_cabinet(done=1) = already swapped. Use `tray` for the swap (paths are planned to leave that frame).
WEEK      140   C["week"] = W                          cp.roll_over(W, a, b): 1023 -> 0000, reads 0000 on b (click settles by b+5); cp.set_week(W, n)     front 10, macro 11
COUNTER   35    C["counter"] = N                       cp.text_steps(N["display"], [(0, "13"), (f, "0.000013")]); cp.unit_steps(N, [(0, "MICROSECONDS"), (f, "SECONDS")])   front 12, angle 13
RULER     16    C["ruler"] = R, C["counter"] (small)   cp.pulse(R, a, b) (steady; unseen before a and after b); cp.set_pulse(R, 0..1) for a still;
                                                       cp.text_steps(C["counter"]["display"], [(0, "0.000000000"), (b, "0.000000001")])   front 14, low 15
DIAL      20    C["dial"] = D                          cp.sweep_day(D, a, b): hand once around, 30 lamps light as it passes; cp.set_day(D, 0..1)   front 16, angle 17
STOPWATCH 135   C["watch"] = S                         cp.key_minutes(S, [(a, 0), (b, 90)]): long hand 60 minutes a turn, small dial hours; cp.set_minutes   front 18, angle 19
                90 minutes = one and a half turns, small hand at 1 1/2.
State defaults (nothing keyed): SLIDE module out and dark; DIAL at .62; STOPWATCH at 29 min; pulse at .6; counters "13" and "0.000000001".

MODELS ALONE: cp.build_X(name, col, M, loc, yaw, ...), M = clocks.materials(); each returns "root" (an empty: move/turn/scale). Use a new name for each copy.
  build_atomic .45 x .52 x .236 h | build_crystal 46 x 34 mm board, can 11 x 13 mm | build_better same board size | build_module(color=cp.GOLD or cp.GREEN, plate=..., glow=) 3U, front at y 0
  build_server_racks(color, inside, glow, n=3, at_u=26) each .60 x .84 x 2.06 | build_cabinet .52 x .40 x .47, tray runs .30 toward -Y | build_week .28 x .13 x .17
  build_counter(text, mask="8.888888", h=.062, units=(...), unit=0) -> "size" | build_ruler | build_dial .32 across, n=30 lamps | build_stopwatch(scale=1.6)
  cp.display(kit, tag, text, mask, h, loc) any seven-segment window: digits . : - space E, right-aligned.
Value nodes (each model has its own material copies): "glow" module mats and cabinet lamp, "phase" K["blink"], "swept" D["lamps"], "power" every display's D["mat"] and R["mats"].

CAUTIONS
  - text_steps once per display. Everything animated is a child of its model's root, so moving the root is safe.
  - crystal in `pair` is tiny on screen: cut or push in to `crystal` on "Most towers".
  - `low` crops the counter's digits: use `front` when the digits matter.
COST  build <1 s a state (all nine 6 s); full size 24 samples 1.8-2.5 s a frame measured with several jobs on one RTX 4090; peak faces 66,000 plus texts.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in [os.path.join(HERE, "..", d) for d in ("lib", "newglenn", "titan", "solarstorm")] + [HERE]:
    _p = os.path.abspath(_p)
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import engine  # noqa: E402
import engine_lab as elab  # noqa: E402
import engine_parts as ep  # noqa: E402
import clocks_parts as cp  # noqa: E402

TOP = 0.90
STATES = ("CLOCKS", "SLIDE", "BACKUP", "CABINET", "WEEK", "COUNTER", "RULER", "DIAL", "STOPWATCH")
RACKS = ("SLIDE", "BACKUP")


def materials():
    """The lab room's materials plus the clocks'."""
    M = engine.materials()
    M.update(cp.part_materials())
    return M


def build_room(col, M):
    """New Glenn's lab without its engine test gear."""
    keep = (ep.build_chain, engine._ladder, elab.daq_cart)
    ep.build_chain = lambda *a, **k: None
    engine._ladder = lambda *a, **k: None
    elab.daq_cart = lambda *a, **k: None
    try:
        out = engine.build_room(col, M, pit=False, old_engines=False)
    finally:
        ep.build_chain, engine._ladder, elab.daq_cart = keep
    ep.build_bench(col, M, engine.BENCH, lamp=False)
    return out


def build_bench(col, M, name="clockbench"):
    """The instrument bench: 2.4 x .9 m, pale gray top at z .90, dark steel frame. Front edge at y -.45."""
    k = cp.Kit(name, col, M)
    P = k.P
    M["benchtop"] = M.get("benchtop") or cp.mat_enamel("benchtop", (0.22, 0.225, 0.23), rough=0.40, grain=700.0, bump=0.04)
    k.rects("benchtop", [(2.40, 0.90, 0.012, TOP - 0.036), (2.40, 0.90, 0.012, TOP - 0.003), (2.396, 0.896, 0.011, TOP - 0.0006), (2.392, 0.892, 0.010, TOP)], axis="Z")
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.box("anod", (0.05, 0.05, TOP - 0.036), (sx * 1.12, sy * 0.38, (TOP - 0.036) / 2))
        P.box("anod", (0.04, 0.72, 0.04), (sx * 1.12, 0, 0.16))
    for sy in (-1, 1):
        P.box("anod", (2.20, 0.03, 0.06), (0, sy * 0.38, TOP - 0.070))
    P.box("anod", (2.20, 0.03, 0.04), (0, 0.38, 0.16))
    k.finish()
    return k.root


def build_shelves(col, M, loc=(0, 2.05, 0), name="shelves", w=3.6):
    """Steel shelving with running gear behind the bench; always out of focus."""
    lab = elab.Lab(col, M, name)
    A = lab.at(loc)
    rnd = random.Random(4)
    for x in (-w / 2, -w / 6, w / 6, w / 2):
        for y in (-0.20, 0.20):
            A.box("lab_dark", (0.035, 0.035, 2.15), (x, y, 1.075))
    zs = (0.42, 0.86, 1.30, 1.74)
    for z in zs:
        A.box("lab_dark", (w, 0.44, 0.025), (0, 0, z))
    for j, z in enumerate(zs):
        x = -w / 2 + 0.32
        while x < w / 2 - 0.2:
            t = z + 0.0125
            kind = rnd.choice(("unit", "unit", "scope", "psu", "bins", "readout", "case"))
            if kind == "unit":
                elab.rack_unit(A, (x, 0, t), mat=rnd.choice(("scr_data", "scr_bars", "scr_dim")))
                step = 0.56
            elif kind == "scope":
                elab.scope(A, (x, 0, t), rnd.choice(("scr_scope_g", "scr_scope_c")))
                step = 0.47
            elif kind == "psu":
                elab.psu(A, (x, 0, t))
                step = 0.32
            elif kind == "readout":
                elab.readout_box(A, (x, -0.08, t), rnd.choice(("digit", "digit_g")))
                step = 0.26
            elif kind == "bins":
                for i in range(3):
                    A.box(rnd.choice(("lab_mid", "cable_blue", "lab_white")), (0.12, 0.26, 0.13), (x - 0.13 + i * 0.13, -0.04, t + 0.066))
                step = 0.48
            else:
                A.box("lab_white", (0.36, 0.30, 0.20), (x, 0, t + 0.10))
                A.box("led_green", (0.012, 0.006, 0.012), (x + 0.13, -0.153, t + 0.16))
                step = 0.46
            x += step
    lab.finish()


def light_set(col, state):
    """The room's washes and the subject's softboxes: {name: (light object, full power)}."""
    A = {}
    cool, warm = (0.78, 0.88, 1.0), (1.0, 0.94, 0.86)

    def area(name, loc, aim, size, power, color=warm, spread=None):
        o = e2f.area_light(name, loc, aim, size, power, color, col, spread)
        o.visible_camera = False
        A[name] = (o, power)

    area("wall_wash", (0.0, 6.0, 8.2), (0.0, 8.0, 3.0), (20.0, 0.8), 260, cool)
    area("wall_wash_left", (-13.0, 6.0, 8.2), (-13.0, 8.0, 3.0), (10.0, 0.8), 160, cool)
    area("room_soft", (-4.0, -2.0, 8.6), (-4.0, 0.0, 0.0), (14.0, 6.0), 120, (0.95, 0.97, 1.0))
    if state in RACKS:
        c = Vector((0, 0, 1.25))
        area("key", (-1.9, -2.6, 2.9), c, (1.2, 0.9), 150, warm)
        area("fill", (2.4, -2.2, 1.6), c, (0.8, 1.6), 45, cool)
        area("top", (0.0, -0.9, 3.2), (0, 0.0, 1.0), (2.2, 0.3), 85, cool)
        return A
    c = Vector((0, -0.08, TOP + 0.10))
    area("key", (-0.95, -0.95, TOP + 1.05), c, (0.70, 0.50), 30, warm)
    area("rim", (0.75, 1.00, TOP + 0.95), c, (0.90, 0.30), 26, cool)
    area("fill", (1.25, -1.00, TOP + 0.45), c, (0.50, 0.80), 7.0, (0.90, 0.95, 1.0))
    area("shelf", (0.0, 1.0, 2.9), (0, 2.0, 1.1), (3.0, 0.3), 26, cool)
    return A


def set_dim(C, v):
    for o, p in C["lights"].values():
        o.data.energy = p * v


def key_dim(C, pts):
    """Key the set's lamps: [(frame, level), ...], 1 = full."""
    for o, p in C["lights"].values():
        for f, v in pts:
            e2f.key(o.data, "energy", f, p * v)


def build_clocks(state="CLOCKS", col=None, M=None, room=True):
    """The set with one state's props. room=False: only the bench (or racks), the props and the lights."""
    if state not in STATES:
        raise SystemExit(f"unknown state {state}: {STATES}")
    col = col or e2f.collection("clocks_set")
    M = M or materials()
    C = {"M": M, "col": col, "state": state, "top": TOP, "room": build_room(col, M) if room else None, "lights": light_set(col, state)}
    if state in RACKS:
        g = state == "BACKUP"
        C["racks"] = cp.build_server_racks("racks", col, M, (0, 0, 0), 0, cp.GREEN if g else cp.GOLD, inside=g, glow=1.0 if g else 0.0, seg="seg_green" if g else "seg_amber",
                                           plate="BACKUP CLOCK" if g else "ATOMIC CLOCK")
        return C
    build_bench(col, M)
    if room:
        build_shelves(col, M)
    if state == "CLOCKS":
        C["atomic"] = cp.build_atomic("atomic", col, M, (-0.10, 0.12, TOP), 8)
        C["crystal"] = cp.build_crystal("crystal", col, M, (0.262, -0.215, TOP + 0.003), -14)
        k = cp.Kit("crystalmat", col, M, (0.262, -0.210, TOP), -14)
        k.rects("esd", [(0.17, 0.125, 0.006, 0.0), (0.17, 0.125, 0.006, 0.0024), (0.168, 0.123, 0.006, 0.003)], axis="Z")
        k.finish()
    elif state == "CABINET":
        C["cabinet"] = cp.build_cabinet("cabinet", col, M, (0, 0.02, TOP), 0)
    elif state == "WEEK":
        C["week"] = cp.build_week("week", col, M, (0, -0.12, TOP), 0)
    elif state == "COUNTER":
        C["counter"] = cp.build_counter("counter", col, M, (0, 0.0, TOP), 0)
    elif state == "RULER":
        k = cp.Kit("rulermat", col, M, (0, -0.10, TOP))
        k.rects("rubber", [(0.62, 0.40, 0.010, 0.0), (0.62, 0.40, 0.010, 0.0015), (0.618, 0.398, 0.010, 0.002)], axis="Z")
        k.finish()
        C["ruler"] = cp.build_ruler("ruler", col, M, (0, -0.16, TOP + 0.002), 0)
        C["counter"] = cp.build_counter("billionth", col, M, (0.0, 0.30, TOP), 0, text="0.000000001", mask="8.888888888", h=0.024, units=("SECONDS",))
    elif state == "DIAL":
        C["dial"] = cp.build_dial("dial", col, M, (0, -0.10, TOP), 0, at=0.62)
    elif state == "STOPWATCH":
        C["watch"] = cp.build_stopwatch("watch", col, M, (0, -0.18, TOP), 0, minutes=29)
    return C


camera = engine.camera      # camera(name, target, az, dist, height, lens=35, fstop=None) -> e2f.Rig, posed at frame 0

VIEWS = {
    # state: [(view name, target, az, dist, height, lens, f-stop)]
    "CLOCKS": [("pair", (0.085, -0.17, TOP + 0.060), 70, 0.80, 0.15, 42, 11.0), ("atomic", (-0.10, -0.12, TOP + 0.10), 104, 1.05, 0.14, 50, 5.6), ("crystal", (0.263, -0.216, TOP + 0.0120), 68, 0.125, 0.036, 50, 16.0)],
    "SLIDE": [("wide", (0.0, -0.1, 1.23), 68, 1.95, 0.12, 40, 5.6), ("module", (0.0, 0.0, 1.29), 112, 1.15, 0.10, 45, 5.6)],
    "BACKUP": [("wide", (0.0, 0.0, 1.23), 110, 1.9, 0.10, 40, 5.6), ("module", (0.0, 0.0, 1.29), 70, 1.05, 0.06, 45, 5.6)],
    "CABINET": [("tray", (0.02, -0.15, TOP + 0.13), 78, 0.80, 0.52, 42, 11.0), ("board", (0.045, -0.185, TOP + 0.133), 74, 0.24, 0.235, 45, 16.0)],
    "WEEK": [("front", (0, -0.12, TOP + 0.075), 80, 0.52, 0.085, 50, 11.0), ("macro", (0.0, -0.11, TOP + 0.093), 68, 0.31, 0.03, 50, 16.0)],
    "COUNTER": [("front", (0, -0.15, TOP + 0.075), 86, 0.95, 0.10, 45, 8.0), ("angle", (0.02, -0.15, TOP + 0.09), 62, 0.75, 0.06, 45, 8.0)],
    "RULER": [("front", (0, -0.12, TOP + 0.060), 88, 0.60, 0.27, 45, 16.0), ("low", (0.04, -0.15, TOP + 0.048), 60, 0.36, 0.15, 45, 16.0)],
    "DIAL": [("front", (0, -0.11, TOP + 0.165), 86, 0.80, 0.07, 45, 8.0), ("angle", (0.02, -0.11, TOP + 0.20), 60, 0.68, 0.06, 45, 8.0)],
    "STOPWATCH": [("front", (0, -0.18, TOP + 0.056), 84, 0.34, 0.055, 50, 11.0), ("angle", (0, -0.18, TOP + 0.064), 58, 0.25, 0.04, 50, 14.0)],
}


def settings(scene):
    """The render settings the stills use (seq.start(ch, "ENGINE") sets the same)."""
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    e2f.world(scene, (0.006, 0.008, 0.012))


def demo(C, a=10, b=50):
    """Every state's movement between frames a and b (the motion check: --anim)."""
    s = C["state"]
    if s == "CLOCKS":
        cp.text_steps(C["atomic"]["display"], [(0, "10:24:36"), (30, "10:24:37")])
    elif s in RACKS:
        cp.blink(C["racks"], 0, 60)
        if s == "SLIDE":
            cp.slide_in(C["racks"], a, b - 10)
            cp.key_glow(C["racks"]["module"], [(b - 10, 0.0), (b, 1.0)])
        else:
            cp.key_glow(C["racks"]["module"], [(a, 0.0), (b, 1.0)])
    elif s == "CABINET":
        cp.swap(C["cabinet"], a, b)
    elif s == "WEEK":
        cp.roll_over(C["week"], a, b)
    elif s == "COUNTER":
        cp.text_steps(C["counter"]["display"], [(0, "13"), (30, "0.000013")])
        cp.unit_steps(C["counter"], [(0, "MICROSECONDS"), (30, "SECONDS")])
    elif s == "RULER":
        cp.pulse(C["ruler"], a, b)
        cp.text_steps(C["counter"]["display"], [(0, "0.000000000"), (b, "0.000000001")])
    elif s == "DIAL":
        cp.sweep_day(C["dial"], a, b)
    else:
        cp.key_minutes(C["watch"], [(a, 0), (b, 90)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(os.getcwd(), "out/gpsdown/r3d/sets/clocks/clocks.blend")
    STATE = argv[argv.index("--state") + 1].upper() if "--state" in argv else "CLOCKS"
    import time
    t0 = time.time()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    for st in (STATES if STATE == "ALL" else (STATE,)):
        views = VIEWS[st]
        scene = e2f.reset(frames=len(views))
        settings(scene)
        C = build_clocks(st)
        if "--anim" in argv:
            demo(C)
            views, scene.frame_end = views[:1], 60
        for i, (name, target, az, dist, height, lens, fstop) in enumerate(views):
            e2f.cut_to(scene, camera(f"cam_{name}", target, az, dist, height, lens, fstop), i)
        out = os.path.join(os.path.dirname(OUT), st + ".blend") if STATE == "ALL" else OUT
        bpy.ops.wm.save_as_mainfile(filepath=out)
        print("SAVED", out, st, "views", [v[0] for v in views], "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), f"{time.time() - t0:.1f}s")
        t0 = time.time()
