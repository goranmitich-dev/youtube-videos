"""737 MAX (video 14, photoreal remake), set TABLE: the models of chapters 2 and 3 (shots 12-15, 17-20, 24, 31, 130), on New
Glenn's model table (blender/newglenn/table.py, unchanged). Everything is procedural and generic: no people, logos or real liveries.
Compact notes with sizes: out/max737/r3d/briefs/api_maxtable.txt.

    import maxtable as mt
    T = mt.build_models("SIM", scene)                     # the table room and the state; room=False: only the models
    rig = mt.camera("cam", *mt.view("SIM", "sim"))        # or seq.shot_cam with the same numbers

The table top is z = 0, the camera stands on -Y (az 90 = straight in front). build_models returns a dict: "col", "room", "state"
and the state's models, each a dict with "root" (an empty on the table top: move, turn, hide it). As built, every state shows its
FINISHED picture (book open, bar full, X drawn ...) except where noted; a key_...() call puts the thing in its start position before
its frame and plays the action from there.

STATES (shots), models, options (keyword arguments of build_models) and keying
  RACE (12, 13)   old, rival (+ "wheels"), badge, gauge (+ "needle").       badge_text="NEW ENGINE"
                  key_roll(T, a, b, dist=1.5)          the rival rolls in from the right, frames a..b; hidden before a
                  key_gauge(T, frame, dur=24, to=0.833)   the needle falls from full by a sixth
  ORDER (14)      book (+ "cover"), tray, rival.                              page_text="ORDER BOOK", cover_text="ORDER BOOK"
                  key_open(T, frame, dur=18)   key_slide(T, a, b, dx=0.27)    the tray ends where it is built, next to the rival
  DOORS (15)      door_a, door_b (+ "leaf"), blueprint, calendar.             pages=("YEAR 1" .. "YEAR 10")
                  key_door(T, frame, dur=20, which="a", deg=112)   key_calendar(T, a, b)   all pages but the last flip over in a..b (built: unflipped)
  CAPS (17)       caps (a list of 360 objects sharing one mesh).
  COURSE (18)     laptop (+ "bar"), tag, sim, x (+ "strokes").                tag_text="SAME TYPE RATING", screen_text="COMPUTER COURSE"
                  key_bar(T, a, b, v0=0, v1=1)   key_x(T, frame, dur=12)      stroke one, then stroke two
  SIM (19, 130)   sim, price, calendar (+ "crosses").                         price_text="$ MILLIONS", props=True (False: no tag or calendar)
                  key_motion(T, frame, pitch, roll, yaw, heave, surge, sway)  degrees (up to about 6) and meters (up to about 0.008)
                  key_light(T, frame, v, fade=8)   0 off, 1 green (reached at frame + fade)     as built: off
                  key_cross(T, i, frame, dur=4)    the i-th of ten days is crossed off            as built: all crossed
  PROMISE (20)    plaque, lines [3].                                          lines=("SAME PLANE", "SAME PILOTS", "NO SIMULATOR")
                  key_line(T, i, frame)            line i is fully struck at `frame` (grows in over the 5 frames before, with a small knock)
  SIXTIES (24)    base, jet, stairs, cart.
  FIXES (31)      card_a, card_b, side_b (the empty that carries B and its things), blueprint, coins [3], calendar, chip, coin, check.
                  text_a="FIX A", text_b="FIX B"
                  key_check(T, frame, dur=12)      key_b(T, a, b)   B's side slides in from off frame right
Value node: the material of T["sim"]["light"] ("mt_sim_light"), node "light" 0..1.

--state <STATE>_ANIM plays all of a state's key functions in frames 0..40 (RACE ORDER DOORS COURSE SIM PROMISE FIXES): see demo_anim.

Build one state (one camera per frame), from the project folder:
  blender -b --factory-startup -P blender/max737/maxtable.py -- out/max737/r3d/sets/maxtable/SIM.blend --state SIM
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import maxtable_parts as mp  # noqa: E402
from maxtable_parts import e2f, tb, tm  # noqa: E402

rad = math.radians
ROOM = dict(lamp=False, key=16.0, key_from=(-1.7, -2.0, 1.9), key_aim=(0.0, -0.05, 0.12), rim=1.6, rim_aim=(0, 0, 0.12), front=False, back=("jars", "books", "rolls"))
ROOM_OVER = {"CAPS": dict(back=()), "ORDER": dict(back=("jars", "rolls")), "SIM": dict(back=("books", "rolls")), "COURSE": dict(back=("jars", "rolls"))}


def _mark(color_name):
    """A flat mark in one of this video's meaning colors (words.glow)."""
    import words
    return words.glow(getattr(words, color_name))


# ----------------------------------------------------------------------------- states


def _race(col, badge_text="NEW ENGINE", **_):
    old = tm.root_at("race_old", (-0.285, -0.02, 0), 0, col)
    h, _w = mp.display_base(col, old, "race_old_base", 0.34, 0.15)
    a = mp.jet_model("NG", "BLUE", 0.40, col, "race_ng")
    a["root"].parent, a["root"].location, a["root"].rotation_euler = old, (0, 0, h), (0, 0, rad(-24))
    riv = tm.root_at("race_rival", (0.285, -0.02, 0), 0, col)
    h, wheels = mp.display_base(col, riv, "race_rival_base", 0.40, 0.15, wheels=True)
    b = mp.jet_model("RIVAL", "RIVAL", 0.40, col, "race_rv")
    b["root"].parent, b["root"].location, b["root"].rotation_euler = riv, (-0.035, 0, h), (0, 0, rad(-24))
    bd = mp.badge(col, badge_text, (-0.08, -0.0752, h - 0.0150), riv, "race_badge", 0.115, 0.024)
    g = mp.fuel_gauge(col, (0.162, -0.030, h), 0, riv, "race_gauge", 0.031)
    set_gauge(g, 0.833)
    return {"old": {"root": old, "model": a}, "rival": {"root": riv, "model": b, "wheels": wheels, "gauge": g}, "badge": bd, "gauge": g}


def _order(col, page_text="ORDER BOOK", cover_text="ORDER BOOK", **_):
    bk = mp.order_book(col, (-0.360, -0.10, 0), 5, None, "book", cover_text, page_text)
    bk["cover"].rotation_euler = (0, -rad(bk["open_deg"]), 0)
    tr = mp.jet_tray(col, (0.385, -0.13, 0), 0, None, "tray")
    riv = tm.root_at("order_rival", (0.60, 0.24, 0), 0, col)
    h, _w = mp.display_base(col, riv, "order_rival_base", 0.34, 0.15)
    b = mp.jet_model("RIVAL", "RIVAL", 0.40, col, "order_rv")
    b["root"].parent, b["root"].location, b["root"].rotation_euler = riv, (0, 0, h), (0, 0, rad(-24))
    return {"book": bk, "tray": tr, "rival": {"root": riv, "model": b}}


def _doors(col, pages=None, **_):
    d = {}
    for k, x in (("a", -0.215), ("b", 0.215)):
        d["door_" + k] = mp.model_door(col, (x, 0.02, 0), 0, None, "door_" + k, k.upper(), lit=k == "a")
    A = d["door_a"]
    d["blueprint"] = mp.blueprint_roll(col, (-0.066, 0.038, A["floor"]), 0.265, 0.0125, (-5, 2), A["root"])
    d["calendar"] = mp.flip_calendar(col, (0.022, -0.020, A["floor"]), -4, A["root"], "flipcal", pages)
    A["leaf"].rotation_euler = (0, 0, -rad(112))
    return d


def _caps(col, nx=24, ny=15, **_):
    out = []
    dx, dy = 0.088, 0.076
    for j in range(ny):
        for i in range(nx):
            x = (i - (nx - 1) / 2 + (0.5 if j % 2 else 0)) * dx
            y = -0.535 + j * dy
            if abs(x) > 1.15:
                continue
            out.append(mp.cap(col, (x, y, 0), 0.068, ((i * 5 + j * 3) % 7 - 3) * 1.6, None, f"cap_{j}_{i}"))
    return {"caps": out}


def _course(col, tag_text="SAME TYPE RATING", screen_text="COMPUTER COURSE", **_):
    lp = mp.laptop(col, (-0.325, -0.06, 0), 9, None, "laptop", screen_text)
    tx = tag_text if "\n" in tag_text else tag_text.replace("SAME TYPE ", "SAME TYPE\n")
    tg = mp.hook_stand(col, tx, (-0.095, -0.125, 0), 0.155, 0.098, 0.052, 4, None, "ratingtag")
    s = mp.simulator(col, (0.315, 0.02, 0), -8, None, "sim")
    s["root"].scale = (0.84,) * 3
    x = mp.cross_out(col, (0.222, -0.200, 0.158), 0.330, 0.240, _mark("RED"), None, "simcross", 0.019, 0)
    return {"laptop": lp, "tag": tg, "sim": s, "x": x}


def _sim(col, price_text="$ MILLIONS", props=True, **_):
    s = mp.simulator(col, (-0.030, 0, 0), 0, None, "sim")
    d = {"sim": s}
    if props:
        x0, x1, y, zr = s["bridge"]
        d["price"] = mp.hang_tag(col, price_text, (x0 + (x1 - x0) * 0.50, y - 0.0018, zr + 0.0012), 0.046, 0.094, 0.040, s["root"], "pricetag", size=min(0.0200, tm.fit(price_text, 0.092, 0.050, 0.44)))
        d["calendar"] = mp.month_block(col, (0.390, -0.105, 0), -12, None, "month")
    return d


def _promise(col, lines=("SAME PLANE", "SAME PILOTS", "NO SIMULATOR"), **_):
    p = mp.plaque_easel(col, (0, -0.06, 0), 0, None, "plaque", lines)
    return {"plaque": p, "lines": p["lines"]}


def _sixties(col, **_):
    r = tm.root_at("sixties", (0, -0.02, 0), 0, col)
    z = tb.board(col, r, "ramp", 0.66, 0.46, 0.022)
    mp.bx("ramp_grass", (0.642, 0.442, 0.003), (0, 0, z + 0.0015), col, tb.grass(), r, 0.0008)
    conc = mp.cached("mt_ramp", _mat_ramp)
    mp.bx("ramp_slab", (0.642, 0.345, 0.0042), (0, -0.0485, z + 0.0021), col, conc, r, 0.0004)
    z += 0.0042
    L = 0.40
    j = mp.jet_model("CLASSIC", "WHITE", L, col, "classic", stand=False)
    jr = j["root"]
    jr.parent, jr.location, jr.rotation_euler = r, (0.030, 0.015, z), (0, 0, rad(180 + 9))
    d = {"base": {"root": r}, "jet": j}
    bpy.context.view_layer.update()
    # the front left door: on the skin, just behind the cockpit
    J = j["jet"]
    jroot = J["root"] if isinstance(J, dict) else J
    rel = r.matrix_world.inverted() @ jroot.matrix_world
    door = rel @ Vector((-5.05, 1.80, 2.66))
    k = rel.to_scale().x
    cheatline(J, col, k)
    d["stairs"] = mp.airstairs(col, (door.x, door.y - 0.0006, z), 9, r, "stairs", door.z - z, 0.020, 0.050)
    tail = rel @ Vector((-22.5, 1.8, 0))
    d["cart"] = mp.baggage_cart(col, (tail.x + 0.004, tail.y - 0.070, z), 16, r, "cart0", 2)
    d["cart2"] = mp.baggage_cart(col, (tail.x + 0.060, tail.y - 0.054, z), 16, r, "cart1", 7)
    for i, (x, y) in enumerate(((-0.290, 0.170), (-0.235, 0.192), (0.265, 0.190), (0.300, 0.165), (0.060, 0.198))):
        tb.tree(col, r, f"ramp_tree{i}", (x, y, z - 0.0012), 0.026 + 0.006 * (i % 3), i)
    return d


def _mat_ramp():
    """A concrete ramp: pale slabs with joints, oil-darkened patches and one painted lead-in line."""
    mat, nd, b = e2f.material("mt_ramp", Roughness=0.85)
    co = e2f.object_coords(nd)
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    big, fine = nd.noise(9.0, 6.0, 0.6, co), nd.noise(260.0, 3.0, 0.6, co)
    c = nd.ramp(big, [(0.30, e2f.rgba(0.24, 0.237, 0.225)), (0.70, e2f.rgba(0.36, 0.355, 0.34))])
    c = nd.mix(nd.math("MULTIPLY", fine, 0.25), c, e2f.gray(0.18))
    j = None
    for ax in ("X", "Y"):
        f = nd.math("FRACT", nd.math("DIVIDE", nd.math("ADD", sep.outputs[ax], 10.0), 0.064))
        k = nd.math("LESS_THAN", f, 0.014)
        j = k if j is None else nd.math("MAXIMUM", j, k)
    c = nd.mix(j, c, e2f.gray(0.09))
    q = math.tan(rad(9))
    ln = nd.math("ABSOLUTE", nd.math("SUBTRACT", nd.math("SUBTRACT", sep.outputs["Y"], 0.0587), nd.math("MULTIPLY", sep.outputs["X"], q)))
    c = nd.mix(nd.math("LESS_THAN", ln, 0.0011), c, e2f.rgba(0.55, 0.36, 0.05))
    nd.set(b, "Base Color", c)
    nd.set(b, "Normal", nd.bump(j, -0.3, 0.0005))
    return mat


def cheatline(J, col, k):
    """Paint a dark cheatline through the cabin windows on the jet's skin material (a copy of its own)."""
    if not isinstance(J, dict):
        return
    for o in [J["root"]] + list(J["root"].children_recursive):
        if o.type != "MESH" or "body" not in o.name:
            continue
        for s in o.material_slots:
            if not s.material or "skin" not in s.material.name:
                continue
            mat = s.material.copy()
            s.material = mat
            nd = e2f.Nodes(mat.node_tree)
            b = next((n for n in nd.n if n.type == "BSDF_PRINCIPLED"), None)
            if b is None:
                continue
            sep = nd.new("ShaderNodeSeparateXYZ")
            nd.l.new(e2f.object_coords(nd), sep.inputs[0])
            zz = sep.outputs["Z"]
            lo = nd.math("SUBTRACT", zz, 3.42)
            band = nd.math("MULTIPLY", nd.math("GREATER_THAN", lo, 0.0), nd.math("LESS_THAN", lo, 0.22))
            sock = b.inputs["Base Color"]
            old = sock.links[0].from_socket if sock.is_linked else tuple(sock.default_value)
            nd.set(b, "Base Color", nd.mix(band, old, e2f.rgba(0.020, 0.035, 0.085)))


def _fixes(col, text_a="FIX A", text_b="FIX B", **_):
    d = {}
    A = tm.root_at("side_a", (-0.225, -0.04, 0), 0, col)
    B = tm.root_at("side_b", (0.225, -0.04, 0), 0, col)
    d["side_a"], d["side_b"] = {"root": A}, {"root": B}
    d["card_a"] = mp.fix_card(col, text_a, (0, 0.085, 0), 0, A, "card_a", 0.250, 0.165)
    d["card_b"] = mp.fix_card(col, text_b, (0, 0.085, 0), 0, B, "card_b", 0.250, 0.165)
    d["blueprint"] = mp.airframe_sheet(col, (-0.070, -0.055, 0), 7, A, "airframe", 0.155, 0.100)
    d["coins"] = [mp.coins(col, (0.040 + 0.030 * i, -0.082 + 0.014 * (i % 2), 0), n, A, f"coins{i}", i) for i, n in enumerate((15, 20, 11))]
    d["calendar"] = mp.month_block(col, (0.140, -0.020, 0), -14, A, "fixmonth", 0, 0.070, 0.076)
    d["chip"] = mp.chip_board(col, (-0.030, -0.052, 0), -9, B, "chip")
    d["coin"] = mp.coins(col, (0.060, -0.075, 0), 1, B, "onecoin", 5)
    cb = d["card_b"]
    d["check"] = mp.check_mark(col, cb["card"], (0, -0.0022, cb["h"] * 0.38), 0.072, _mark("GREEN"), "check")
    return d


STATES = {"RACE": _race, "ORDER": _order, "DOORS": _doors, "CAPS": _caps, "COURSE": _course, "SIM": _sim, "PROMISE": _promise, "SIXTIES": _sixties, "FIXES": _fixes}

VIEWS = {   # state: [(view, target, az, dist, height above target, lens, fstop)]
    "RACE": [("old", (-0.285, -0.02, 0.150), 86, 1.02, 0.12, 50, 3.2), ("both", (0.0, -0.02, 0.150), 92, 1.48, 0.18, 50, 2.8), ("gauge", (0.315, -0.02, 0.105), 100, 0.84, 0.12, 50, 4.0)],
    "ORDER": [("book", (-0.34, -0.14, 0.030), 96, 0.86, 0.52, 50, 3.2), ("wide", (0.045, -0.03, 0.045), 94, 1.80, 0.69, 50, 2.8)],
    "DOORS": [("doors", (0.0, 0.0, 0.225), 91, 1.86, 0.18, 50, 2.8), ("door_a", (-0.215, 0.0, 0.165), 84, 1.10, 0.10, 50, 3.2)],
    "CAPS": [("caps", (-0.02, -0.33, 0.015), 94, 0.66, 0.26, 50, 2.0), ("close", (-0.05, -0.38, 0.015), 101, 0.40, 0.12, 50, 3.2)],
    "COURSE": [("laptop", (-0.255, -0.05, 0.090), 84, 0.98, 0.20, 50, 3.2), ("both", (0.050, -0.03, 0.100), 92, 1.66, 0.32, 50, 2.8)],
    "SIM": [("sim", (0.055, -0.02, 0.125), 96, 1.34, 0.28, 50, 3.2), ("low", (-0.060, -0.04, 0.150), 110, 0.86, 0.07, 50, 4.0), ("orbit_a", (0.010, -0.02, 0.120), 122, 1.18, 0.30, 50, 3.2),
            ("orbit_b", (0.060, -0.02, 0.120), 74, 1.24, 0.26, 50, 3.2), ("ok", (-0.010, -0.02, 0.160), 66, 1.02, 0.20, 50, 3.6)],
    "PROMISE": [("plaque", (0.0, -0.06, 0.150), 95, 0.92, 0.10, 50, 3.2)],
    "SIXTIES": [("ramp", (0.0, -0.03, 0.060), 97, 1.02, 0.20, 50, 3.6), ("stairs", (-0.090, -0.05, 0.060), 112, 0.54, 0.11, 50, 4.5)],
    "FIXES": [("a", (-0.215, -0.04, 0.075), 94, 0.84, 0.24, 50, 3.6), ("both", (0.010, -0.04, 0.075), 91, 1.24, 0.32, 50, 3.2)],
}


def build_models(state, scene=None, room=True, **options):
    """The table room (room=True) and one state's models. Returns the state's dict plus "col", "room" and "state"."""
    rm = None
    if room:
        from table import build_table
        rm = build_table(**{**ROOM, **ROOM_OVER.get(state, {})})
    col = e2f.collection("maxtable_" + state.lower())
    d = dict(STATES[state](col, **options))
    d["col"], d["room"], d["state"] = col, rm, state
    c = (scene or bpy.context.scene).cycles
    c.transparent_max_bounces = max(8, c.transparent_max_bounces)
    return d


def view(state, name):
    return next(v[1:] for v in VIEWS[state] if v[0] == name)


def camera(name, target, az, dist, height, lens=50, fstop=2.8):
    from table import camera as cam
    return cam(name, target, az, dist, height, lens, fstop)


# ----------------------------------------------------------------------------- keying


def set_gauge(g, v, frame=None):
    """The fuel gauge's needle: 1 full (right) .. 0 empty (left)."""
    g["needle"].rotation_euler = (0, rad(mp.SWEEP * (2 * v - 1)), 0)
    if frame is not None:
        g["needle"].keyframe_insert("rotation_euler", frame=frame)


def key_gauge(T, frame, dur=24, to=0.833):
    set_gauge(T["gauge"], 1.0, frame)
    set_gauge(T["gauge"], to, frame + dur)


def key_roll(T, a, b, dist=1.5):
    """The rival rolls in from `dist` meters to the right; its rollers turn with it."""
    r = T["rival"]["root"]
    x = r.location.x
    e2f.visible(r, a, None)
    e2f.key(r, "location", a, x + dist, 0)
    e2f.key(r, "location", b, x, 0)
    for w in T["rival"]["wheels"]:
        e2f.key(w, "rotation_euler", a, dist / 0.0125, 1)
        e2f.key(w, "rotation_euler", b, 0.0, 1)


def key_open(T, frame, dur=18):
    c = T["book"]["cover"]
    e2f.key(c, "rotation_euler", frame, 0.0, 1)
    e2f.key(c, "rotation_euler", frame + dur, -rad(T["book"]["open_deg"]), 1)


def key_slide(T, a, b, dx=0.27):
    r = T["tray"]["root"]
    x = r.location.x
    e2f.key(r, "location", a, x - dx, 0)
    e2f.key(r, "location", b, x, 0)


def key_door(T, frame, dur=20, which="a", deg=112):
    L = T["door_" + which]["leaf"]
    e2f.key(L, "rotation_euler", frame, 0.0, 2)
    e2f.key(L, "rotation_euler", frame + dur, -rad(deg), 2)


def key_calendar(T, a, b):
    """Every page but the last turns over the top between frames a and b, each overlapping the next."""
    L, a0 = T["calendar"]["leaves"], T["calendar"]["a0"]
    n = len(L) - 1
    dur = max(4.0, (b - a) / (1 + (n - 1) * 0.5))
    each = (b - a - dur) / max(1, n - 1)
    for i, leaf in enumerate(L[:n]):
        f = a + i * each
        v = leaf.rotation_euler.x
        e2f.key(leaf, "rotation_euler", f, v, 0)
        e2f.key(leaf, "rotation_euler", f + dur, -rad(360 - a0 - 1.0 - 0.35 * i), 0)


def key_bar(T, a, b, v0=0.0, v1=1.0):
    o = T["laptop"]["bar"]
    e2f.key(o, "scale", a, max(0.0005, v0), 0)
    e2f.key(o, "scale", b, max(0.0005, v1), 0)


def key_x(T, frame, dur=12):
    mp.draw_strokes(T["x"]["strokes"], frame, dur)


def key_motion(T, frame, pitch=0.0, roll=0.0, yaw=0.0, heave=0.0, surge=0.0, sway=0.0):
    """Move the cab: pitch + = nose (the -X end) up. Keep within about 6 degrees and 8 mm, or the rods leave their cylinders."""
    c, p = T["sim"]["cab"], T["sim"]["rest"]
    e2f.key(c, "location", frame, (p[0] - surge, p[1] + sway, p[2] + heave))
    e2f.key(c, "rotation_euler", frame, (rad(roll), rad(pitch), rad(yaw)))


def key_light(T, frame, v, fade=8):
    s = T["sim"]["light"].node_tree.nodes["light"].outputs[0]
    e2f.key_socket(s, frame, s.default_value)
    e2f.key_socket(s, frame + fade, v)


def key_cross(T, i, frame, dur=4):
    mp.draw_strokes(T["calendar"]["crosses"][i], frame, dur)


def key_line(T, i, frame):
    """Line i is struck: it grows in over 5 frames, lands at `frame`, and the plaque gives a small knock."""
    e = T["lines"][i]
    mp.hide([e] + list(e.children_recursive), frame - 5)
    for f, s in ((frame - 5, 0.02), (frame - 1, 1.16), (frame, 1.0)):
        e2f.key(e, "scale", f, (s, s, s))
    p = T["plaque"]["plaque"]
    for f, v in ((frame - 1, 0.0), (frame + 1, -0.9), (frame + 4, 0.25), (frame + 7, 0.0)):
        e2f.key(p, "rotation_euler", f, rad(v), 0)


def key_check(T, frame, dur=12):
    mp.draw_strokes(T["check"]["strokes"], frame, dur)


def key_b(T, a, b, dist=1.1):
    r = T["side_b"]["root"]
    x = r.location.x
    check = T["check"]["strokes"]              # the check mark keeps its own times (key_check)
    mp.hide([o for o in r.children_recursive if o not in check], a)
    e2f.key(r, "location", a, x + dist, 0)
    e2f.key(r, "location", b, x, 0)


# ----------------------------------------------------------------------------- the demo


def demo(state, T):
    """What each view (frame) of the test .blend shows besides the camera."""
    if state == "SIM":
        key_motion(T, 0)
        key_motion(T, 1, pitch=4.5, roll=2.5, heave=0.004)
        key_motion(T, 2)
        key_light(T, 3, 1.0, 1)
    elif state == "DOORS":
        key_calendar(T, -7, 9)
    elif state == "RACE":                      # shot 12's view: the rival has not rolled in yet
        e2f.visible(T["rival"]["root"], 1, None)


def demo_anim(state, T):
    """--state <STATE>_ANIM: every keying function of the state, played in frames 0..40 under the state's ANIM_VIEW."""
    if state == "RACE":
        key_roll(T, 2, 24)
        key_gauge(T, 26, 12)
    elif state == "ORDER":
        key_open(T, 2, 18)
        key_slide(T, 14, 38)
    elif state == "DOORS":
        key_door(T, 2, 16)
        key_calendar(T, 16, 38)
    elif state == "COURSE":
        key_bar(T, 2, 22)
        key_x(T, 24, 12)
    elif state == "SIM":
        key_motion(T, 0)
        key_motion(T, 12, pitch=6, roll=3, heave=0.006)
        key_motion(T, 24, pitch=-5, roll=-4, yaw=3, surge=0.006)
        key_motion(T, 38)
        key_light(T, 26, 1.0)
        for i in range(10):
            key_cross(T, i, 3 + 3 * i)
    elif state == "PROMISE":
        for i, f in enumerate((8, 20, 32)):
            key_line(T, i, f)
    elif state == "FIXES":
        key_b(T, 2, 22)
        key_check(T, 26, 12)


ANIM_VIEW = {"RACE": "both", "ORDER": "wide", "DOORS": "doors", "COURSE": "both", "SIM": "sim", "PROMISE": "plaque", "FIXES": "both"}


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "SIM"
    ANIM = STATE.endswith("_ANIM")
    STATE = STATE.replace("_ANIM", "")
    views = [v for v in VIEWS[STATE] if not ANIM or v[0] == ANIM_VIEW[STATE]]
    scene = e2f.reset(frames=41 if ANIM else len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    D = build_models(STATE, scene)
    (demo_anim if ANIM else demo)(STATE, D)
    for i, v in enumerate(views):
        e2f.cut_to(scene, camera("cam_" + v[0], *v[1:]), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], f"build {time.time() - t0:.1f}s", "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), flush=True)
