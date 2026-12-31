"""GPS Down (video 17, photoreal remake), set BENCH: racks, receivers, a chart recorder, a gauge, a generator, a panel.

The room is New Glenn's approved test lab (through Solar Superstorm's xlab.build_room); the subject stands in its open
bay at (0, 0) and faces -Y (camera az 90). The pieces and every key function are in racks_parts.py.

  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/racks.py -- out/gpsdown/r3d/sets/racks/PAIR.blend --state PAIR

In a chapter:
    import racks, racks_parts as rp
    R = racks.build_racks("PAIR")            # -> {"M", "col", "lights", "state", and the state's pieces}
    racks.key_dim(R, [(0, 1.0), (60, .4)])   # the room's lamps (1 = the state's own level)
    cam = racks.camera("c", target, az, dist, height, lens=45, fstop=5.6)

States: PAIR ERRORS PANEL BENCH3 FOUR WALL CHART GAUGE GEN INSTR (what each holds: api_racks.txt and build_racks).
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../lib", "../newglenn", "../titan", "../solarstorm", "."):
    _p = os.path.abspath(os.path.join(HERE, _p))
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import e2f  # noqa: E402
import engine  # noqa: E402
import engine_lab as elab  # noqa: E402
import racks_parts as rp  # noqa: E402
import xlab  # noqa: E402

TOP = 0.90                                       # the bench's top
STATES = ("PAIR", "ERRORS", "PANEL", "BENCH3", "FOUR", "WALL", "CHART", "GAUGE", "GEN", "INSTR")
BENCHED = ("BENCH3", "FOUR", "CHART", "GAUGE", "GEN")
# state: (what the lamps aim at, the subject's half width, lamp level)
AIM = {"PAIR": ((0, -0.4, 1.35), 1.5, 1.0), "ERRORS": ((0, -0.4, 1.35), 1.5, 0.8), "PANEL": ((0, -0.35, 1.35), 0.9, 1.0), "BENCH3": ((0, -0.15, 1.02), 0.7, 1.0),
       "FOUR": ((0, -0.05, 1.10), 0.6, 1.0), "WALL": ((0, -0.1, 1.45), 1.4, 1.15), "CHART": ((0, -0.05, 1.25), 0.8, 0.9), "GAUGE": ((0, -0.1, 1.25), 0.5, 1.0),
       "GEN": ((0, 0, 1.12), 0.8, 1.0), "INSTR": ((0, -0.15, 1.40), 1.1, 0.85)}


def build_bench(col, M):
    """The set's workbench: 2.4 x 0.9 m, a pale gray top on a dark steel frame, and a shelf of gear well behind it."""
    A = rp.Piece("wbench", col, M)
    L, W = 2.4, 0.9
    A.box("r_top", (L, W, 0.036), (0, 0, TOP - 0.018), r=0.005, seg=3)
    A.box("r_frame", (L - 0.10, W - 0.10, 0.060), (0, 0, TOP - 0.068), r=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box("r_frame", (0.060, 0.060, TOP - 0.10), (sx * (L / 2 - 0.09), sy * (W / 2 - 0.09), (TOP - 0.10) / 2 + 0.01), r=0.004)
        A.box("r_frame", (0.040, W - 0.24, 0.040), (sx * (L / 2 - 0.09), 0, 0.20), r=0.003)
    A.box("r_frame", (L - 0.24, 0.040, 0.040), (0, W / 2 - 0.09, 0.20), r=0.003)
    A.finish()
    # the shelves behind (always out of focus)
    lab = elab.Lab(col, M, "shelves")
    S = lab.at((0, 2.35, 0))
    for x in (-1.75, -0.60, 0.60, 1.75):
        S.box("r_frame", (0.04, 0.42, 2.05), (x, 0, 1.025))
    for z in (0.30, 0.86, 1.36, 1.84):
        S.box("r_door", (3.56, 0.44, 0.025), (0, 0, z))
    elab.rack_unit(S, (-1.25, 0, 0.873))
    elab.scope(S, (-0.30, 0, 0.873), "scr_scope_c")
    elab.psu(S, (0.22, 0, 0.873), "digit")
    elab.rack_unit(S, (1.15, 0, 0.873), mat="scr_bars")
    elab.scope(S, (-1.35, 0, 1.373), "scr_scope_g")
    elab.psu(S, (-0.88, 0, 1.373), "digit_c")
    elab.rack_unit(S, (0.0, 0, 1.373), mat="scr_bars")
    elab.scope(S, (1.30, 0, 1.373), "scr_scope_c")
    elab.psu(S, (0.82, 0, 1.373), "digit_g")
    for x, k, w in ((-1.3, "r_blue", 0.5), (-0.1, "r_mid", 0.6), (1.1, "r_light", 0.46)):
        S.box(k, (w, 0.30, 0.20), (x, 0, 1.955))
    for x, k, w in ((-1.2, "r_mid", 0.6), (0.1, "r_blue", 0.7), (1.2, "r_mid", 0.5)):
        S.box(k, (w, 0.32, 0.30), (x, 0, 0.463))
    lab.finish()


def light_set(col, state):
    """The room's washes and the subject's own lamps: {name: (light, full power)}."""
    A = {}
    C, half, k = AIM[state]
    C, s = Vector(C), half                        # the subject's lamps scale with its size
    g = 0.5 + 0.5 * s

    def area(name, loc, aim, size, power, color=(1.0, 0.95, 0.88), spread=None):
        o = e2f.area_light(name, loc, aim, size, power * k, color, col, spread)
        o.visible_camera = False
        A[name] = (o, power * k)

    cool, warm = (0.76, 0.87, 1.0), (1.0, 0.92, 0.82)
    area("wall_wash", (0.0, 6.0, 8.2), (0.0, 8.0, 3.0), (20.0, 0.8), 230, cool)
    area("wall_wash_left", (-13.0, 6.0, 8.2), (-13.0, 8.0, 3.0), (10.0, 0.8), 140, cool)
    area("room_soft", (0.0, -1.0, 8.6), (0.0, 1.0, 0.0), (14.0, 6.0), 130, (0.92, 0.96, 1.0))
    area("key", C + Vector((-2.3, -2.2, 2.3)) * g, C, (1.3 * s, 1.0 * s), 105 * g * g, warm)
    area("rim", C + Vector((1.7, 2.0, 1.7)) * g, C + Vector((0, 0, 0.2)), (2.4 * s, 0.5), 130 * g * g, cool)
    area("front", C + Vector((0.6, -3.4, 1.5)) * g, C, (3.4 * s, 1.0 * s), 58 * g * g, (1.0, 0.97, 0.93))
    area("side", C + Vector((2.8, -1.1, 0.8)) * g, C, (0.5, 1.6 * s), 22 * g * g, cool)
    area("top", C + Vector((0.0, -0.5, 2.6)), C, (2.6 * s, 0.4), 42 * g, (0.95, 0.98, 1.0))
    return A


def key_dim(R, pts):
    """Key the set's lamps: 1 = the state's own level."""
    for o, p in R["lights"].values():
        for f, v in pts:
            e2f.key(o.data, "energy", f, p * v)


def build_racks(state="PAIR"):
    if state not in STATES:
        raise SystemExit(f"unknown state {state}: {STATES}")
    col = e2f.collection("racks_set")
    M = rp.materials(engine.materials())
    xlab.build_room(col, M)
    R = {"M": M, "col": col, "state": state, "lights": light_set(col, state)}
    if state in BENCHED:
        build_bench(col, M)
    if state in ("PAIR", "ERRORS"):
        names = ("MAIN", "SPARE") if state == "PAIR" else ("A", "B")
        err = state == "ERRORS"
        R["racks"] = [rp.build_rack(f"rack{i}", col, M, (s * 1.06, 0, 0), names[i], seed=4 + (0 if err else i), show_year=not err) for i, s in enumerate((-1, 1))]
        R["switch"] = rp.build_transfer("xswitch", col, M, (0, -0.10, 0), names)
        if err:
            for r in R["racks"]:
                rp.val(r["error"], "power", 1.0)
    elif state == "PANEL":
        R["panel"] = rp.build_panel("panel", col, M, (0, 0, 0), fill=0.62)
    elif state == "BENCH3":
        spots = ((-0.39, 8, "ignored"), (0, 0, "position"), (0.39, -8, "frozen"))
        R["recv"] = [rp.build_receiver(f"recv{i}", col, M, (x, -0.12 + (0.03 if i != 1 else 0), TOP), yaw, page) for i, (x, yaw, page) in enumerate(spots)]
    elif state == "FOUR":
        R["recv"] = rp.build_receiver("recv4", col, M, (0, -0.16, TOP), page="position", inputs=4)
        for pair in R["recv"]["inputs"]:
            for m in pair:
                rp.val(m, "power", 1.0)
    elif state == "WALL":
        R["wall"] = rp.build_wall("wall60", col, M, (0, 0, 0))
    elif state == "CHART":
        R["chart"] = rp.build_chart("chart", col, M, (0, -0.05, TOP), progress=0.4)
    elif state == "GAUGE":
        R["gauge"] = rp.build_gauge("gauge", col, M, (0, -0.10, TOP), r=0.22, value=100, lift=0.335)
    elif state == "GEN":
        R["gen"] = rp.build_generator("gen", col, M, (-0.30, -0.06, TOP), scope_at=(0.90, 0.05), scope_yaw=-8)
    elif state == "INSTR":
        R["panel6"] = rp.build_instruments("instr", col, M, (0, 0, 0))
    return R


camera = engine.camera      # camera(name, target, az, dist, height, lens=35, fstop=None) -> e2f.Rig, posed at frame 0

VIEWS = {
    # state: [(camera name, target, az, dist, height, lens, f-stop)]   the target sits in the middle of the frame
    "PAIR": [("pair", (0, -0.4, 1.36), 90, 4.15, 0.10, 40, 5.6), ("main", (-1.02, -0.4, 1.60), 80, 2.35, 0.00, 45, 4.0), ("switch", (0, -0.3, 1.32), 100, 1.95, 0.08, 45, 4.0),
             ("spare_side", (0.75, -0.35, 1.42), 116, 2.6, 0.05, 45, 4.0)],
    "ERRORS": [("pair", (0, -0.4, 1.36), 90, 4.15, 0.10, 40, 5.6), ("low", (0, -0.4, 1.42), 70, 3.9, -0.35, 38, 4.0)],
    "PANEL": [("switch", (-0.02, -0.35, 0.965), 82, 1.38, 0.12, 45, 4.0), ("bar", (0, -0.35, 1.60), 97, 2.00, 0.02, 45, 4.0), ("both", (0, -0.35, 1.32), 76, 2.9, 0.05, 42, 5.6)],
    "BENCH3": [("three", (0, -0.20, 1.09), 90, 1.46, 0.20, 42, 2.8), ("ignored", (-0.39, -0.22, 1.01), 84, 0.85, 0.12, 50, 2.8), ("position", (0, -0.24, 1.00), 92, 0.85, 0.12, 50, 2.8),
               ("frozen", (0.39, -0.22, 1.01), 97, 0.80, 0.09, 50, 2.8)],
    "FOUR": [("hero", (0, -0.05, 1.13), 82, 1.42, 0.20, 45, 2.8), ("inputs", (0.02, -0.10, 1.09), 66, 1.25, 0.26, 45, 2.8)],
    "WALL": [("wall", (0, -0.1, 1.50), 90, 3.75, 0.05, 40, 5.6), ("angle", (0.05, -0.1, 1.46), 58, 3.5, 0.15, 40, 4.0), ("close", (0.35, -0.1, 1.46), 80, 1.10, 0.05, 45, 2.8)],
    "CHART": [("chart", (0, -0.02, 1.29), 90, 2.05, 0.26, 42, 4.0), ("pen", (0.02, -0.02, 1.16), 70, 0.80, 0.18, 45, 2.8), ("wide", (0, 0, 1.26), 66, 2.4, 0.36, 42, 2.8)],
    "GAUGE": [("gauge", (0, -0.12, 1.29), 84, 1.65, 0.06, 45, 2.8), ("near", (0.0, -0.12, 1.26), 68, 1.20, 0.08, 50, 2.8)],
    "GEN": [("gen", (0.06, -0.05, 1.24), 88, 2.40, 0.36, 45, 4.0), ("rotor", (-0.33, -0.08, 1.18), 74, 1.25, 0.34, 45, 4.0), ("scope", (0.45, -0.08, 1.15), 100, 1.35, 0.20, 45, 4.0)],
    "INSTR": [("panel", (0, -0.15, 1.52), 90, 3.15, 0.05, 40, 5.6), ("side", (0, -0.15, 1.48), 64, 2.9, 0.15, 38, 4.0)],
}


def settings(scene):
    """The render settings the stills use."""
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    e2f.world(scene, (0.006, 0.008, 0.012))


def demo(R, state, n):
    """Extra frames at the keyed looks, after the views at the rest look (frames 0..n-1). Returns [(view index, frame)]."""
    f = n + 10
    if state == "PAIR":
        a = R["racks"][0]
        rp.year_power(a["year"], [(0, 1.0), (n - 1, 1.0)])
        rp.year_set(a["year"], [(0, 1994)])
        rp.year_spin(a["year"], n + 1, n + 9)
        rp.switch_throw(R["switch"], n + 1, n + 4, 1.0)
        return [(0, n + 5), (2, f + 2)]
    if state == "PANEL":
        rp.flip_back(R["panel"], n + 1, hold=14)
        rp.bar_key(R["panel"], [(0, 0.62), (n, 0.62), (n + 1, 0.0), (n + 11, 0.10)])
        return [(0, f), (1, n + 11)]
    if state == "BENCH3":
        r = R["recv"][2]
        rp.show_page(r, [(0, "frozen"), (n + 1, "error")])
        rp.blink(r, n + 1, n + 60)
        return [(3, n + 2), (0, n + 3)]
    if state == "WALL":
        rp.freeze_wave(R["wall"], n + 1, n + 6)
        for i in rp.FROZEN[8:]:
            rp.unit_state(R["wall"], i, n + 11, "reset", 2)
        rp.all_state(R["wall"], n + 20, "dark", only=rp.FROZEN)
        return [(0, n + 9), (2, n + 15), (0, n + 25)]
    if state == "CHART":
        rp.chart_key(R["chart"], [(0, 0.40), (n, 0.40), (n + 10, 0.93)])
        return [(0, f), (1, f + 1)]
    if state == "GAUGE":
        rp.gauge_drop(R["gauge"], n + 1, f)
        return [(0, f)]
    if state == "GEN":
        rp.gen_run(R["gen"], 0, 100, 0.8)
    if state == "INSTR":
        rp.instr_out(R["panel6"], [3, 5, 4, 1], n + 1, step=1, fade=2)
        return [(0, f), (1, f + 1)]
    return []


if __name__ == "__main__":
    import time
    T0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    STATE = argv[argv.index("--state") + 1].upper() if "--state" in argv else "PAIR"
    OUT = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.join(os.getcwd(), f"out/gpsdown/r3d/sets/racks/{STATE}.blend")
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views) + 30)
    settings(scene)
    made = build_racks(STATE)
    rigs = [camera(f"cam_{v[0]}", *v[1:]) for v in views]
    for i, r in enumerate(rigs):
        e2f.cut_to(scene, r, i)
    extra = demo(made, STATE, len(views))
    for i, f in extra:
        e2f.cut_to(scene, rigs[i], f)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    fr = list(range(len(views))) + [f for _, f in extra]
    print("SAVED", OUT, "FRAMES", ",".join(map(str, fr)), "views", [v[0] for v in views], "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), f"{time.time() - T0:.1f}s")
