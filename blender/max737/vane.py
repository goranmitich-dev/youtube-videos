"""737 MAX (video 18, photoreal remake): the angle-of-attack vane, its marks on the nose, and the bench pieces about it.
Shots 1, 2, 5, 9, 35, 36 (AIRCRAFT), 60-62, 97 (HANGAR), 126, 147.

World as jet.py: meters, the nose toward +X, the plane's left = +Y, up +Z. A vane's own frame (V["root"]): +Z straight
out of the skin, +X forward; the fin trails toward -X. Angles are degrees; more than 0 = air from below = the fin's tail rises.

    import jet, vane, seq
    J = jet.build_jet("MAX");  V = vane.fit(J, "L")            # the close-up vane on the jet, its small one hidden
    cam = seq.shot_cam(scene, s1, vane.view_pose("NOSE", "shot1"), vane.view_pose("NOSE", "left"), clip=vane.CLIP)

THE VANE
build_vane(name="vane", side="L", col=None, gold=1.0) -> V    V: root, fin (empty that turns), plate, hub, blade, screws [8], mats, side
fit(J, side="L", gold=1.0) -> V     on J["vane_L"] / ["vane_R"], hiding the jet's own small vane there; adds rivets, a fine seam and
    paint texture to the jet's skin within 0.6 m of it (the pitot probes on the nose are the jet's own)
key_angle(V, frame, deg) / set_angle(V, deg)     V may also be a list of vanes
key_gold(V, frame, v)     the fin: 0 bare metal .. 1 gold anodized
nose_patch(col=None) -> {"V", "nose"}     a plain white nose without a jet (state CLOSE); the vane at (0, 1.36, 0)

MARKS: flat words.py colors, seen by the camera only. All are built switched off. `dur` = frames the change takes from `frame`.
ring(V, r=0.15, width=0.007, face=None) -> R     flat ring round the vane, lying on the skin; face=<camera object>: it turns to
    that camera and floats toward it, so the nose never hides part of it (use it from ahead and from above)
  key_ring(R, frame, on, gray=None, dur=8);  pulse_ring(R, a, b, period=30)     a soft beat, 1 .. 1.12 times the size
hand(V, at=(-0.040, 0.142), turn=180) -> H       dashed outline of an open hand, 19 cm, lying on the skin below the vane; `at` = its
    middle, meters aft(-) and down in the vane's frame, `turn` = where the fingers point (0 forward, 180 aft)
  key_hand(H, a, b)  the dashes draw in;  key_hand_off(H, a, b)
airflow(J or V, vanes=None, n=9|12) -> F           streamlines past the nose (with a V alone: small ones round the vane)
  key_flow(F, frame, deg)  tilts the lines AND turns the vanes in F["vanes"];  key_flow_on(F, frame, v, dur=10);  run_flow(F, a, b, speed=2.0)
wires(J, view="front"|"top", text="MCAS", compare=False) -> W     lines along the skin from both vanes to a box: "front": it hangs
    under the nose, read from ahead; "top": it lies over the crown behind the cockpit, read from above with the nose to the right
  key_wire(W, "L"|"R", frame, grow=None, state=None, dur=10)     grow 0..1 draws the line from the vane; state "GOLD" "GRAY" "RED"
  key_box(W, frame, "ON"|"OFF"|"DARK", dur=8)     ON = red and named; OFF = gray, the word becomes OFF; DARK = not there
  key_compare(W, frame, v, dur=8)     the comparator ("=" in a ring; compare=True only);  key_disagree(W, frame, v)  "=" becomes a red "not equal"
signal(J) -> P                                   shot 5, side view: vane -> box amidships -> tail along the left side
  key_signal(P, frame, t)  the light's place 0..1 (linear; P["t_box"] = at the box, gold before it, red after);  key_signal_on(P, frame, v, dur=8);
  key_signal_box(P, frame, v, dur=8)

HANGAR PIECES: each has a "root" (center of its foot; front toward -Y; z 0 = what it stands on). Build them on lab.BENCH at lab.BENCH_TOP.
fixture(name="fixture", true_deg=0.0, col=None, light=True) -> X     0.44 m wide, 0.50 high: the vane on a dial, 0 to the right, 90 at the top
  key_needle(X, frame, deg, dur=None)  needle, vane and the red arc from the TRUE mark together (deg counts on the scale);  spin_needle(X, a, b, deg0, deg1)
  key_needle_red(X, frame, v, dur=8);  key_true(X, frame, v, dur=8)  the green mark grows in (built at 1)
parts_box(text="REPAIRED", col=None) -> B        carton 0.34 x 0.26 x 0.13, foam, spare vane B["V"], tag on a string B["tag"]
swap(col=None) -> S                              nose section on stands, 3.4 m long, nose toward -X, its left side to the camera; S["V"], S["mount"]
  key_swap(S, a, b)  the vane flies in from the lower front right, seats at 45%, the eight screws follow and turn in, one after the other
readout(stand=True, col=None) -> D               round dial, 0.20 m wide, -20..100 degrees;  key_readout(D, frame, deg);  key_readout_red(D, frame, v)

VIEWS[state] = [(name, target, azimuth, distance, height, lens, f-stop)]; view_pose(state, name); camera(scene, state, name, frame); CLIP.
build(state, scene) -> dict     the demo of each state (CLOSE, NOSE, FIXTURE, BOX, SWAP, READOUT)

    blender -b --factory-startup -P blender/max737/vane.py -- out.blend --state CLOSE
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
import vane_parts as VP  # noqa: E402
import words  # noqa: E402

CLIP = (0.02, 60000.0)
VANE_AT = (-3.75, 1.762, 3.222)                 # the left mount on the jet (api_jet.txt)
JET_SEAMS = [("x", -0.150, -0.42, 0.42), ("y", -0.098, -0.15, 0.45), ("x", 0.45, -0.40, 0.40)]


# ----------------------------------------------------------------------------- keys

def _sock(mat, name):
    return mat.node_tree.nodes[name].outputs[0]


def _ease(mat, name, frame, v, dur):
    """From the value it has now to v, over dur frames from `frame`."""
    s = _sock(mat, name)
    if dur:
        s.keyframe_insert("default_value", frame=frame)
    s.default_value = v
    s.keyframe_insert("default_value", frame=frame + (dur or 0))


def set_angle(V, deg):
    for v in V if isinstance(V, (list, tuple)) else [V]:
        v["fin"].rotation_euler[2] = math.radians(deg) * (1 if v["side"] == "L" else -1)


def key_angle(V, frame, deg):
    for v in V if isinstance(V, (list, tuple)) else [V]:
        set_angle(v, deg)
        v["fin"].keyframe_insert("rotation_euler", frame=frame, index=2)


def key_gold(V, frame, v):
    _ease(V["mats"]["fin"], "gold", frame, v, 0)


# ----------------------------------------------------------------------------- the vane and where it sits

def build_vane(name="vane", side="L", col=None, gold=1.0):
    V = VP.vane_body(name, col, gold)
    V["side"] = side
    return V


def nose_patch(col=None, gold=1.0):
    V = build_vane("vane", "L", col, gold)
    V["root"].matrix_world = VP.nose_frame()
    nose = VP.nose_mesh("nose_patch", col, VP.mat_skin("vane_skin", V["root"]))
    nose_pitots(V, [(560, -250)], col)
    return {"V": V, "nose": nose}


def nose_pitots(V, at, col):
    """Pitot probes on the stand-in nose, at (x, y) mm in the vane's frame."""
    F = VP.nose_frame()
    for i, (x, y) in enumerate(at):
        pw = F @ Vector((x * 0.001, y * 0.001, 0))
        a = math.atan2(pw.z, pw.y)
        r = VP.nose_r(pw.x)
        p = F.inverted() @ Vector((pw.x, r * math.cos(a), r * math.sin(a)))
        out = F.to_3x3().inverted() @ Vector((0, math.cos(a), math.sin(a)))
        o = VP.pitot(f"{V['name']}_pitot{i}", col, V["root"], p * 1000, V["mats"])
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(out).to_euler()


def _jet_frame(J, name):
    """An empty whose space is the jet's root space but that moves with the aircraft (pitch, sway)."""
    e = e2f.empty(name, col=J["root"].users_collection[0])
    cg = J.get("cg")
    e.parent = cg or J["root"]
    if cg is not None:
        m = Matrix.Identity(4)
        o = cg
        while o is not None and o is not J["root"]:
            m = o.matrix_parent_inverse @ o.matrix_basis @ m
            o = o.parent
        e.matrix_basis = m.inverted()
    return e


def _skin(d, z, side):
    """(point, outward normal) of the jet's skin at d meters behind the nose tip and height z (root space)."""
    import jet_parts as JP
    lo, hi = 0.02, math.pi - 0.02
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if JP.skin_point(d, m).z > z else (lo, m)
    p, n = JP.skin_frame(d, lo)
    return (p, n) if side == "L" else (Vector((p.x, -p.y, p.z)), Vector((n.x, -n.y, n.z)))


def fit(J, side="L", gold=1.0, pitots=False):
    mount = J["vane_" + side]
    for o in mount.children_recursive:               # the jet's own small vane and its base plate
        o.hide_render = o.hide_viewport = True
    col = J["root"].users_collection[0]
    V = build_vane("vane_" + side, side, col, gold)
    V["root"].parent = mount
    V["jet"] = J
    seen = set()
    sy = 1 if side == "L" else -1
    seams = [(a, c * (sy if a == "y" else 1), lo, hi) for a, c, lo, hi in JET_SEAMS]
    for o in J["root"].children_recursive:
        for m in getattr(o.data, "materials", None) or []:
            if m and m.name.startswith("jet_skin") and m.name not in seen:
                seen.add(m.name)
                VP.add_detail(m, V["root"], seams, paint=(0.80, 0.805, 0.81))
    if pitots:
        at = [(3.16, 3.16)] if side == "L" else [(3.16, 3.16), (3.16, 2.90)]
        F = _jet_frame(J, f"pitots_{side}")
        for i, (d, z) in enumerate(at):
            p, n = _skin(d, z, side)
            o = VP.pitot(f"pitot_{side}{i}", col, F, (0, 0, 0), V["mats"])
            fwd = (Vector((1, 0, 0)) - n * n.x).normalized()
            m = Matrix((fwd, n.cross(fwd), n)).transposed().to_4x4()
            m.translation = p
            o.matrix_basis = m
    return V


# ----------------------------------------------------------------------------- ring and hand

def ring(V, r=0.15, width=0.007, face=None, toward=0.45):
    col = V["root"].users_collection[0]
    name = V["name"] + "_ring"
    m = VP.mark_mat(name, words.GOLD)
    piv = e2f.empty(name, col=col)
    o = VP.flat_ring(name + "_mark", r - width / 2, r + width / 2, col, m, parent=piv)
    if face is None:
        piv.parent = V["root"]
        piv.location = (-0.02, 0, 0.004 + r * r / 2 / 1.5)
    else:                                            # between the vane and the camera, scaled to look the same size
        at = e2f.empty(name + "_at", (-0.02, 0, 0.035), col)
        at.parent = V["root"]
        for tgt, inf in ((at, 1.0), (face, toward)):
            c = piv.constraints.new("COPY_LOCATION")
            c.target, c.influence = tgt, inf
        c = piv.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = face, "TRACK_Z", "UP_Y"
        o.scale = (1 - toward,) * 3
    return {"root": piv, "obj": o, "mat": m, "base": o.scale[0]}


def key_ring(R, frame, on, gray=None, dur=8):
    _ease(R["mat"], "on", frame, on, dur)
    if gray is not None:
        _ease(R["mat"], "gray", frame, gray, dur)


def pulse_ring(R, a, b, period=30):
    k, f = R["base"], a
    while f < b:
        for g, s in ((f, 1.0), (f + period // 4, 1.12), (f + int(period * 0.9), 1.0)):
            e2f.key(R["obj"], "scale", g, (k * s,) * 3)
        f += period


def hand(V, at=(-0.040, 0.142), turn=180):
    """turn: degrees from +X (forward) in the vane's frame that the fingers point to; 180 = aft."""
    col = V["root"].users_collection[0]
    sy = 1 if V["side"] == "L" else -1
    m = VP.mark_mat(V["name"] + "_hand", words.GOLD, on=1.0, grow=0.0, dash=60)
    pts = VP.smooth_path([(x * 0.001, (y - 95) * 0.001, 0) for x, y in VP.HAND], 6)
    a = math.radians(turn - 90)
    rot = Matrix.Rotation(a, 3, "Z")
    pts = [rot @ p for p in pts]
    pts = [Vector((p.x + at[0], (p.y + at[1]) * sy, 0.006 + (p.y + at[1]) ** 2 * -0.28)) for p in pts]
    o = VP.tube_line(V["name"] + "_hand", pts, 0.0011, col, m, parent=V["root"])
    return {"root": o, "mat": m}


def key_hand(H, a, b):
    seq.val_keys(H["mat"], "grow", [(a, 0.0), (b, 1.0)], linear=True)


def key_hand_off(H, a, b):
    _ease(H["mat"], "on", a, 0.0, b - a)


# ----------------------------------------------------------------------------- the air

AIR = (0.04, 0.30, 1.0)


def airflow(X, vanes=None, n=None):
    jetlike = "blade" not in X
    n = n or (9 if jetlike else 12)
    m = VP.mark_mat("vane_air_lines", AIR, dash=7.0 if jetlike else 5.0, run=0.74, fade=0.16)
    rnd = random.Random(3)
    lines = []
    if jetlike:
        import jet_parts as JP
        col = X["root"].users_collection[0]
        vanes = vanes if vanes is not None else []
        piv = e2f.empty("vane_air", VANE_AT, col)
        piv.parent = _jet_frame(X, "vane_air_frame")
        for i in range(n):
            dz = (i - (n - 1) / 2) * 0.36
            pts = []
            for k in range(41):
                x = 3.9 - 9.2 * k / 40
                d = max(0.0, -(VANE_AT[0] + x))
                hw = float(JP.section(__import__("numpy").array([d]))[2][0]) if d > 0 else 0.0
                s = max(0.0, min(1.0, (x - 0.5) / 3.4))          # ahead of the nose the lines come from a flat sheet
                hw = max(hw, 1.45 - 0.25 * s)
                pts.append((x, hw + 0.10 - VANE_AT[1], dz + 0.03 * math.sin(x * 0.7 + i)))
            lines.append(VP.tube_line(f"vane_air{i}", pts, 0.008, col, m, parent=piv, seg=6))
        axis = 1
    else:
        col = X["root"].users_collection[0]
        vanes = vanes if vanes is not None else [X]
        piv = e2f.empty("vane_air", (0, 0, 0), col)
        piv.parent = X["root"]
        for i in range(n):
            y = (i - (n - 1) / 2) * 0.022
            pts = [(0.30 - 0.70 * k / 30, y + 0.0015 * math.sin(k * 0.3 + i), 0.036 + 0.02 * rnd.random() * 0) for k in range(31)]
            lines.append(VP.tube_line(f"vane_air{i}", pts, 0.0007, col, m, parent=piv, seg=6))
        axis = 2
    for o in lines:
        if len(lines) > 1:
            o.visible_shadow = False
    return {"root": piv, "mat": m, "vanes": vanes, "axis": axis, "sign": 1 if axis == 1 or X["side"] == "L" else -1, "lines": lines}


def key_flow(F, frame, deg):
    F["root"].rotation_euler[F["axis"]] = math.radians(deg) * F["sign"]
    F["root"].keyframe_insert("rotation_euler", frame=frame, index=F["axis"])
    key_angle(F["vanes"], frame, deg)


def key_flow_on(F, frame, v, dur=10):
    _ease(F["mat"], "on", frame, v, dur)


def run_flow(F, a, b, speed=2.0):
    """speed = dashes a second."""
    seq.val_keys(F["mat"], "phase", [(a, 0.0), (b, speed * (b - a) / 30.0)], linear=True)


# ----------------------------------------------------------------------------- wires to the software

def _round_rect(w, h, r, n=8):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cy + r * math.sin(math.radians(a0 + 90 * k / n)), 0) for k in range(n + 1)]
    return pts


def soft_box(name, w, h, text, col, parent, cap, color=words.RED, d=0.10):
    """A dark case with a glowing rim and a word on its face (XY plane, facing +Z). mats: rim, word, off."""
    dark = bpy.data.materials.get("vane_box_dark") or e2f.mat_plain("vane_box_dark", (0.020, 0.022, 0.027), rough=0.32, **{"Coat Weight": 0.4})
    root = e2f.empty(name, col=col)
    root.parent = parent
    bm = bmesh.new()
    pts = _round_rect(w, h, min(w, h) * 0.14)
    a = [bm.verts.new((x, y, -d)) for x, y, _ in pts]
    b = [bm.verts.new((x, y, 0)) for x, y, _ in pts]
    bm.faces.new(a), bm.faces.new(b)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    case = VP.obj_from_bm(name + "_case", bm, col, (dark,), scale=1, parent=root, bevel=0.008)
    mr = VP.mark_mat(name + "_rim", color, on=1.0)
    mo = VP.mark_mat(name + "_off", words.GRAY, on=0.0, strength=3.4)
    VP.tube_line(name + "_rimline", [(x * 0.93, y * 0.90, 0.004) for x, y, _ in pts], min(w, h) * 0.018, col, mr, parent=root, closed=True)
    mw = VP.mark_mat(name + "_wordmat", color, on=1.0)
    VP.mark_obj(VP.letters(name + "_word", text, cap / 0.716, col, mw, root, (0, 0, 0.004)))
    VP.mark_obj(VP.letters(name + "_offword", "OFF", cap / 0.716, col, mo, root, (0, 0, 0.0045)))
    return {"root": root, "case": case, "rim": mr, "word": mw, "off": mo}


def wires(J, view="front", text="MCAS", compare=False):
    import jet_parts as JP
    col = J["root"].users_collection[0]
    F = _jet_frame(J, "vane_wires")
    W = {"root": F, "view": view, "mats": {}, "lines": {}, "state": {}}
    d0 = -VANE_AT[0]
    off = 0.045
    if view == "front":
        B = soft_box("vane_mcas", 1.08, 0.46, text, col, F, 0.205)
        at = Vector((-2.30, 0, 0.90))
        B["root"].location = at
        B["root"].rotation_euler = (math.radians(90), 0, math.radians(90))       # faces +X
        r = 0.027
    else:
        B = soft_box("vane_mcas", 0.98, 0.44, text, col, F, 0.19)
        at = Vector((-6.55 if compare else -5.75, 0, 5.42))
        B["root"].location = at                                                  # faces +Z, read with the nose to the right
        r = 0.020
    for side, sy in (("L", 1), ("R", -1)):
        pts = []
        if view == "front":
            for k in range(41):                      # down the skin at the vane's station, drifting forward, to the chin
                t = k / 40
                a = math.radians(91 + 74 * t)
                d = d0 - 0.10 - 1.05 * t
                p, n = JP.skin_frame(d, a)
                q = p + n * off
                pts.append(Vector((q.x, q.y * sy, q.z)))
            e = pts[-1]
            end = Vector((at.x - 0.05, sy * 0.36, at.z + 0.225))
            pts = pts[:-3] + VP.smooth_path([pts[-3], e.lerp(end, 0.30), end + Vector((0, 0, 0.10)), end], 10)
        else:
            d1 = 5.05 if compare else -at.x
            stop = 0.235 if compare else 0.24
            for k in range(61):                      # up the skin and aft, over the side windows' rear edge, to the crown
                t = k / 60
                a = math.radians(88 * (1 - t) ** 0.9)
                d = d0 + 0.12 + (d1 - d0 - 0.12) * math.sin(math.pi / 2 * min(1.0, t / 0.72))
                p, n = JP.skin_frame(d, max(a, 0.02))
                q = p + n * (off + 0.05 * t)
                if q.y < stop:
                    break
                pts.append(Vector((q.x, q.y * sy, q.z)))
            pts.append(Vector((-d1, sy * stop, pts[-1].z)))
        m = W["mats"][side] = VP.mark_mat(f"vane_wire_{side}", words.GOLD, on=1.0, grow=0.0)
        W["lines"][side] = VP.tube_line(f"vane_wire_{side}", pts, r, col, m, parent=F)
        W["state"][side] = "GOLD"
    W["box"] = B
    if compare:
        m = W["mats"]["cmp"] = VP.mark_mat("vane_cmp", words.GOLD, on=0.0)
        m2 = W["mats"]["ne"] = VP.mark_mat("vane_cmp_ne", words.RED, on=0.0)
        C = e2f.empty("vane_compare", (-5.05, 0, 5.44), col)
        C.parent = F
        dark = bpy.data.materials["vane_box_dark"]
        disc = VP.obj_from_bm("vane_cmp_disc", VP.turned([(0, -0.05), (0.235, -0.05), (0.235, 0), (0, 0)], 64), col, (dark,), scale=1, parent=C)
        W["cmp_disc"] = disc
        VP.flat_ring("vane_cmp_ring", 0.215, 0.240, col, m, parent=C, z=0.002)
        for y in (-0.05, 0.05):
            VP.tube_line(f"vane_cmp_bar{y}", [(-0.10, y, 0.006), (0.10, y, 0.006)], 0.014, col, m, parent=C)
        VP.tube_line("vane_cmp_slash", [(-0.055, -0.13, 0.016), (0.055, 0.13, 0.016)], 0.015, col, m2, parent=C)
        m3 = W["mats"]["link"] = VP.mark_mat("vane_cmp_link", words.GOLD, on=1.0, grow=0.0)
        VP.tube_line("vane_cmp_link", [(-5.29, 0, 5.43), (at.x + 0.49, 0, 5.41)], r, col, m3, parent=F)
        W["compare"] = C
        C.scale = (0.001,) * 3
    return W


def key_wire(W, side, frame, grow=None, state=None, dur=10):
    m = W["mats"][side]
    if grow is not None:
        _ease(m, "grow", frame, grow, dur)
    if state:
        red, gray = {"GOLD": (0, 0), "RED": (1, 0), "GRAY": (0, 1)}[state]
        _ease(m, "red", frame, red, dur)
        _ease(m, "gray", frame, gray, dur)


def key_box(W, frame, state, dur=8):
    B = W["box"]
    on, off, size = {"ON": (1, 0, 1), "OFF": (0, 1, 1), "DARK": (0, 0, 0.001)}[state]
    _ease(B["off"], "on", frame, off, dur)
    _ease(B["word"], "on", frame, on, dur)
    _ease(B["rim"], "on", frame, 0 if state == "DARK" else 1, dur)
    _ease(B["rim"], "gray", frame, off, dur)
    o = B["root"]
    o.keyframe_insert("scale", frame=frame)
    e2f.key(o, "scale", frame + dur, (size,) * 3)


def key_compare(W, frame, v, dur=8):
    o = W["compare"]
    o.keyframe_insert("scale", frame=frame)
    e2f.key(o, "scale", frame + dur, (max(v, 0.001),) * 3)
    _ease(W["mats"]["cmp"], "on", frame, min(1.0, v), dur)
    _ease(W["mats"]["link"], "grow", frame + dur // 2, v, dur)


def key_disagree(W, frame, v, dur=6):
    _ease(W["mats"]["ne"], "on", frame, v, dur)
    _ease(W["mats"]["cmp"], "red", frame, v, dur)
    _ease(W["mats"]["link"], "gray", frame, v, dur)


# ----------------------------------------------------------------------------- shot 5: the false reading runs aft

def signal(J, box_d=10.2, text="MCAS"):
    import jet_parts as JP
    col = J["root"].users_collection[0]
    F = _jet_frame(J, "vane_signal")
    pts = []
    tail = (35.6, 4.42)
    N = 120
    for k in range(N + 1):
        t = k / N
        d = 3.78 + (tail[0] - 3.78) * t
        z = 3.222 if d < 31 else 3.222 + (tail[1] - 3.222) * ((d - 31) / (tail[0] - 31)) ** 1.5
        p, n = _skin(d, z, "L")
        pts.append(p + Vector((0, 1, 0)) * 0.11)
    t_box = (box_d - 3.78) / (tail[0] - 3.78)
    m = VP.mark_mat("vane_signal", words.GOLD, on=0.0, pulse=(t_box, words.RED))
    line = VP.tube_line("vane_signal", pts, 0.085, col, m, parent=F)
    B = soft_box("vane_signal_box", 3.5, 1.40, text, col, F, 0.66, d=0.08)
    p, n = _skin(box_d, 3.222, "L")
    B["root"].location = p + Vector((0, 0.20, 0))
    B["root"].rotation_euler = (math.radians(90), 0, math.radians(180))          # faces +Y
    B["root"].scale = (0.001,) * 3
    _sock(B["rim"], "on").default_value = _sock(B["word"], "on").default_value = 0.0
    return {"root": F, "mat": m, "line": line, "box": B, "t_box": t_box}


def key_signal(P, frame, t):
    seq.val_keys(P["mat"], "t", [(frame, t)], linear=True)


def key_signal_on(P, frame, v, dur=8):
    _ease(P["mat"], "on", frame, v, dur)


def key_signal_box(P, frame, v, dur=8):
    o = P["box"]["root"]
    o.keyframe_insert("scale", frame=frame)
    e2f.key(o, "scale", frame + dur, (max(v, 0.001),) * 3)
    for k in ("rim", "word"):
        _ease(P["box"][k], "on", frame, v, dur)


# ----------------------------------------------------------------------------- the bench fixture

def _lab():
    import lab
    seq.fix_path()
    return lab


DIAL_R = 0.165
DIAL_Z = 0.255


def _paint(name, color, rough=0.4, **k):
    return bpy.data.materials.get(name) or e2f.mat_plain(name, color, rough=rough, **k)


def _dial_mat(name):
    """A satin off-white dial, faintly turned, with a little handling grime."""
    m, nd, b = e2f.material(name, Roughness=0.42, **{"Coat Weight": 0.25, "Coat Roughness": 0.25})
    co = e2f.object_coords(nd)
    n = nd.noise(16.0, 7.0, 0.62, co)
    nd.set(b, "Base Color", nd.mix(nd.math("MULTIPLY", n, 0.5), (0.40, 0.40, 0.385, 1), (0.29, 0.285, 0.265, 1)))
    return m


def _needle_mat(name):
    """Gold that turns red with the Value node "red": painted metal with a little light of its own."""
    m, nd, b = e2f.material(name, Roughness=0.65)
    r = VP.value(nd, "red", 0.0)
    nd.set(b, "Base Color", nd.mix(r, (*words.PAINT_GOLD, 1), (0.50, 0.008, 0.005, 1)))
    nd.set(b, "Emission Color", nd.mix(r, (*words.GOLD, 1), (*words.RED, 1)))
    nd.set(b, "Emission Strength", nd.mixf(r, 0.20, 0.30))
    return m


def _bar(name, pts_xy, z0, z1, col, mat, parent, bevel=0.0006):
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for x, y in pts_xy]
    b = [bm.verts.new((x, y, z1)) for x, y in pts_xy]
    bm.faces.new(a), bm.faces.new(b)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return VP.obj_from_bm(name, bm, col, (mat,), scale=1, parent=parent, bevel=bevel)


def _ticks(name, r0, r_minor, r_mid, r_major, a0, a1, step, mid, major, col, mat, parent, z, w=0.0007, turn=lambda a: a):
    bm = bmesh.new()
    a = a0
    while a <= a1 + 1e-6:
        big = abs(a % major) < 1e-6
        r1 = r_major if big else r_mid if abs(a % mid) < 1e-6 else r_minor
        ww = w * (1.9 if big else 1.0)
        t = math.radians(turn(a))
        u, v = Vector((math.cos(t), math.sin(t), 0)), Vector((-math.sin(t), math.cos(t), 0))
        bm.faces.new([bm.verts.new(u * r + v * s + Vector((0, 0, z))) for r, s in ((r0, -ww), (r1, -ww), (r1, ww), (r0, ww))])
        a += step
    return VP.obj_from_bm(name, bm, col, (mat,), scale=1, parent=parent)


def fixture(name="fixture", true_deg=0.0, col=None, light=True):
    """Dial space (the empty "face"): X to the right, Y up along the dial, Z out toward the viewer."""
    mats = VP.vane_mats()
    steel = VP.get("vane_fix_steel", VP.mat_alu, 0.34, 0.36, False)
    dialm = bpy.data.materials.get("vane_fix_dial") or _dial_mat("vane_fix_dial")
    ink = _paint("vane_ink", (0.010, 0.010, 0.011), 0.6)
    case = bpy.data.materials.get("vane_fix_case") or e2f.mat_paint("vane_fix_case", (0.055, 0.085, 0.105), rough=0.42, wear=0.35)
    rubber = _paint("vane_rubber", (0.012, 0.012, 0.012), 0.8)
    root = e2f.empty(name, col=col)
    add = lambda o: setattr(o, "parent", root)  # noqa: E731
    add(e2f.box(name + "_base", (0.44, 0.24, 0.030), (0, 0, 0.027), col, case, 0.005))
    add(e2f.box(name + "_bed", (0.36, 0.16, 0.010), (0, 0, 0.047), col, steel, 0.002))
    for x in (-0.19, 0.19):
        for y in (-0.09, 0.09):
            f = VP.obj_from_bm(name + "_foot", VP.turned([(0, 0), (16, 0), (18, 3), (18, 12), (0, 12)], 32), col, (rubber,), parent=root)
            f.location = (x, y, 0)
    for x in (-0.095, 0.095):                        # two cheeks carry the dial
        o = e2f.prism(name + "_cheek", [(0.072, 0.05), (0.058, DIAL_Z + 0.03), (0.088, DIAL_Z + 0.03), (0.106, 0.05)], x - 0.007, x + 0.007, col, steel, 0.0015)
        add(o)
        for z in (0.066,):
            k = VP.obj_from_bm(name + "_lug", VP.turned([(0, 0), (9, 0), (9, 5), (7, 6.5), (0, 6.5)], 24), col, (mats["steel"],), parent=root)
            k.location = (x + 0.022, 0.085, 0.052)
    face = e2f.empty(name + "_face", (0, 0.030, DIAL_Z), col)
    face.parent = root
    face.rotation_euler = (math.radians(90 - 8), 0, 0)                            # leans back 8 degrees
    R = DIAL_R
    prof = [(57.5, -14), (R * 1000 + 9, -14), (R * 1000 + 9, 5.5), (R * 1000 + 7.5, 7), (R * 1000 + 3, 7), (R * 1000 + 1.5, 0.5), (57.5, 0.0), (57.5, -14)]
    VP.obj_from_bm(name + "_dial", VP.turned(prof, 200, [0, 0, 0, 0, 0, 1, 0]), col, (steel, dialm), parent=face)
    _ticks(name + "_ticks", 0.1430, 0.1365, 0.1335, 0.1295, -10, 100, 1, 5, 10, col, ink, face, 0.0008, w=0.00042)
    _ticks(name + "_ticks2", 0.1430, 0.1420, 0.1420, 0.1420, -10, 100, 0.25, 5, 10, col, ink, face, 0.0008, w=0.00036)
    for a in range(0, 91, 10):
        t = math.radians(a)
        VP.letters(f"{name}_n{a}", str(a), 0.0165, col, ink, face, (0.1545 * math.cos(t), 0.1545 * math.sin(t), 0.0009), extrude=0.0002)
    V = build_vane(name + "_vane", "L", col)
    V["root"].parent = face
    V["root"].rotation_euler = (0, math.pi, 0)       # forward = the viewer's left ...
    V["root"].rotation_euler = (math.pi, 0, 0)
    V["root"].matrix_basis = Matrix(((-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    V["root"].location = (0, 0, 0.0005)
    mn = _needle_mat(name + "_needle")
    piv = e2f.empty(name + "_needle", (0, 0, 0), col)
    piv.parent = face
    _bar(name + "_pointer", [(0.0275, -0.0042), (0.115, -0.0021), (0.1400, -0.0003), (0.1400, 0.0003), (0.115, 0.0021), (0.0275, 0.0042)], 0.0046, 0.0068, col, mn, piv)
    VP.obj_from_bm(name + "_collar", VP.turned([(26.0, 3.2), (30.5, 3.2), (30.5, 7.2), (26.0, 7.2), (26.0, 3.2)], 96), col, (mn,), parent=piv)
    # the red arc from the TRUE mark to the needle
    ma = VP.mark_mat(name + "_arc", words.RED, on=0.9, grow=0.0)
    arc = VP.flat_ring(name + "_arc", 0.0995, 0.1035, col, ma, parent=face, a0=true_deg, a1=true_deg + 100, z=0.0012, thick=0.0006, seg=200)
    # the TRUE mark: a green wedge riding on the rim, a line down to the plate, its word outside the dial
    mg = words.glow(words.GREEN)
    mg = mg[0] if isinstance(mg, tuple) else mg
    tp = e2f.empty(name + "_true", col=col)
    tp.parent = face
    tp.rotation_euler = (0, 0, math.radians(true_deg))
    _bar(name + "_trueline", [(0.060, -0.0011), (0.1435, -0.0011), (0.1435, 0.0011), (0.060, 0.0011)], 0.0012, 0.0022, col, mg, tp, 0)
    _bar(name + "_truewedge", [(0.1655, 0), (0.194, -0.011), (0.194, 0.011)], 0.0075, 0.0105, col, mg, tp)
    w = VP.letters(name + "_trueword", "TRUE", 0.024, col, mg, tp, (0.200, 0, 0.009), align="LEFT")
    w.rotation_euler = (0, 0, -math.radians(true_deg))
    _bar(name + "_trueplate", [(0.1945, -0.0155), (0.2585, -0.0155), (0.2585, 0.0155), (0.1945, 0.0155)], 0.0055, 0.0085, col, _paint("vane_plate_black", (0.012, 0.013, 0.015), 0.5), tp, 0.001)
    # a knurled knob that turns the table, and a cable out of the back
    k = VP.obj_from_bm(name + "_knob", VP.turned([(0, 0), (17, 0), (17, 3), (15.5, 4), (15.5, 20), (14, 21.5), (0, 21.5)], 28), col, (mats["hub"],), parent=root, smooth=12)
    k.location, k.rotation_euler = (-0.165, -0.120, 0.030), (math.radians(90), 0, 0)
    cable = VP.smooth_path([(0.06, 0.05, 0.20), (0.10, 0.14, 0.16), (0.16, 0.17, 0.05), (0.26, 0.15, 0.006), (0.40, 0.22, 0.006), (0.60, 0.20, 0.006)], 10)
    o = VP.tube_line(name + "_cable", cable, 0.0042, col, rubber, parent=root)
    for a in ("visible_diffuse", "visible_glossy", "visible_shadow"):
        setattr(o, a, True)
    X = {"root": root, "face": face, "V": V, "needle": piv, "needle_mat": mn, "arc": ma, "arc_obj": arc, "true": tp, "true_deg": true_deg}
    if light:                                        # a soft card for the metal to mirror
        o = e2f.area_light(name + "_card", (-0.35, -0.75, 0.75), (0, 0, DIAL_Z), (0.9, 0.5), 5.0, (1.0, 0.95, 0.88), col)
        o.visible_camera = False
        o.parent = root
    set_needle(X, true_deg)
    return X


def set_needle(X, deg):
    X["needle"].rotation_euler[2] = math.radians(deg)
    set_angle(X["V"], deg)
    _sock(X["arc"], "grow").default_value = max(0.0, (deg - X["true_deg"]) / 100.0)


def _key_needle_now(X, frame):
    X["needle"].keyframe_insert("rotation_euler", frame=frame, index=2)
    X["V"]["fin"].keyframe_insert("rotation_euler", frame=frame, index=2)
    _sock(X["arc"], "grow").keyframe_insert("default_value", frame=frame)


def key_needle(X, frame, deg, dur=None):
    """A key at `frame`; with dur: from where it is now, over dur frames."""
    if dur:
        _key_needle_now(X, frame)
    set_needle(X, deg)
    _key_needle_now(X, frame + (dur or 0))


def spin_needle(X, a, b, deg0, deg1, over=3.0):
    """Swings from deg0 to deg1 over a..b, runs a little past it and settles."""
    d = b - a
    for f, v in ((a, deg0), (a + round(d * 0.62), deg1 + over), (a + round(d * 0.82), deg1 - over * 0.35), (b, deg1)):
        key_needle(X, f, v)


def key_needle_red(X, frame, v, dur=8):
    _ease(X["needle_mat"], "red", frame, v, dur)


def key_true(X, frame, v, dur=8):
    o = X["true"]
    o.keyframe_insert("scale", frame=frame)
    e2f.key(o, "scale", frame + dur, (max(v, 0.001),) * 3)


# ----------------------------------------------------------------------------- the spare's box

def mat_carton(name="vane_carton"):
    m, nd, b = e2f.material(name, Roughness=0.85)
    co = e2f.object_coords(nd)
    mp = nd.new("ShaderNodeMapping", inputs={"Scale": (14.0, 14.0, 160.0)})
    nd.l.new(co, mp.inputs["Vector"])
    fib = nd.noise(6.0, 6.0, 0.7, mp.outputs[0])
    big = nd.noise(9.0, 5.0, 0.6, co)
    c = nd.mix(big, (0.30, 0.185, 0.095, 1), (0.40, 0.255, 0.140, 1))
    nd.set(b, "Base Color", nd.mix(nd.math("MULTIPLY", fib, 0.35), c, (0.22, 0.13, 0.065, 1)))
    nd.set(b, "Normal", nd.bump(fib, 0.15, 0.0008))
    return m


def mat_foam(name="vane_foam"):
    m, nd, b = e2f.material(name, Roughness=0.95)
    co = e2f.object_coords(nd)
    n = nd.noise(900.0, 3.0, 0.7, co)
    nd.set(b, "Base Color", nd.mix(n, (0.020, 0.021, 0.023, 1), (0.055, 0.057, 0.060, 1)))
    nd.set(b, "Normal", nd.bump(n, 0.5, 0.0012))
    return m


def parts_box(text="REPAIRED", col=None):
    W, D, H, T = 0.34, 0.26, 0.13, 0.004
    cm, fm = bpy.data.materials.get("vane_carton") or mat_carton(), bpy.data.materials.get("vane_foam") or mat_foam()
    root = e2f.empty("parts_box", col=col)

    def part(name, size, loc, mat, bevel=0.0012, rot=(0, 0, 0)):
        o = e2f.box(name, size, loc, col, mat, bevel)
        o.parent = root
        o.rotation_euler = rot
        return o
    part("pbox_floor", (W, D, T), (0, 0, T / 2), cm)
    for s in (-1, 1):
        part("pbox_end", (T, D, H), (s * (W / 2 - T / 2), 0, H / 2), cm)
        part("pbox_side", (W, T, H), (0, s * (D / 2 - T / 2), H / 2), cm)
        L = 0.125                                    # the open flaps, hinged on the rim
        for ax, ang in (("x", 34 if s > 0 else 52), ("y", 28 if s > 0 else 58)):
            h = e2f.empty("pbox_hinge", (s * W / 2, 0, H) if ax == "x" else (0, s * D / 2, H), col)
            h.parent = root
            size, loc = ((L, D - 0.006, T), (s * L / 2, 0, 0)) if ax == "x" else ((W - 0.006, L, T), (0, s * L / 2, 0))
            o = e2f.box("pbox_flap", size, loc, col, cm, 0.0012)
            o.parent = h
            h.rotation_euler = (0, math.radians(s * ang), 0) if ax == "x" else (math.radians(-s * ang), 0, 0)
    foam = e2f.box("pbox_foam", (W - 2 * T - 0.002, D - 2 * T - 0.002, 0.072), (0, 0, T + 0.036), col, fm, 0.0)
    cut = VP.obj_from_bm("pbox_cut", VP.turned([(0, -26), (59, -26), (59, 60), (0, 60)], 96), col, (fm,), scale=MM_)
    cut.location = (-0.035, 0.0, 0.076)
    bpy.context.view_layer.update()
    me_cut = cut
    me_cut.data.transform(Matrix.Translation(me_cut.location - foam.location))
    me_cut.location = foam.location
    bpy.context.view_layer.update()
    VP.cut(foam, me_cut)
    foam.parent = root
    V = build_vane("spare_vane", "L", col)
    V["root"].parent = root
    V["root"].location = (-0.035, 0, 0.0575)
    V["root"].rotation_euler = (0, 0, math.radians(200))
    # the tag: manila card with a reinforced hole, hung over the front by a string from the vane's hub
    tm = bpy.data.materials.get("vane_manila") or _manila()
    tag = e2f.empty("parts_tag", (0.060, -D / 2 - 0.052, H - 0.024), col)
    tag.parent = root
    tag.rotation_euler = (math.radians(64), math.radians(0), math.radians(-5))
    w, h = 0.125, 0.062
    _bar("tag_card", [(-w / 2 + 0.014, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2 + 0.014, h / 2), (-w / 2, h / 2 - 0.016), (-w / 2, -h / 2 + 0.016)], -0.0004, 0.0004, col, tm, tag, 0)
    VP.obj_from_bm("tag_eyelet", VP.turned([(2.6, 0.4), (5.8, 0.4), (5.4, 0.9), (3.0, 0.9), (2.6, 0.4)], 40), col, (_paint("vane_eyelet", (0.35, 0.05, 0.025), 0.6),), parent=tag).location = (-w / 2 + 0.011, 0, 0)
    VP.obj_from_bm("tag_hole", VP.turned([(0, 0.5), (2.6, 0.5)], 32), col, (VP.get("vane_gap", VP.mat_dark),), parent=tag).location = (-w / 2 + 0.011, 0, 0)
    ink = _paint("vane_tag_ink", (0.45, 0.020, 0.015), 0.6)
    size = min(0.0205, 0.0205 * 8 / max(1, len(text)))
    VP.letters("tag_word", text, size, col, ink, tag, (0.008, 0.008, 0.0006), extrude=0.0001)
    for y in (-0.010, -0.020):
        _bar("tag_rule", [(-0.036, y), (0.052, y), (0.052, y + 0.0006), (-0.036, y + 0.0006)], 0.0004, 0.0006, col, _paint("vane_ink", (0.01, 0.01, 0.011), 0.6), tag, 0)
    bpy.context.view_layer.update()
    eye = tag.matrix_basis @ Vector((-w / 2 + 0.011, 0, 0.0012))
    hub = Vector((-0.035, 0, 0.0685))
    string = VP.smooth_path([hub + Vector((-0.012, 0.012, 0.0)), hub + Vector((0.016, 0.004, 0.001)), hub + Vector((0.012, -0.030, 0.006)), (-0.010, -0.085, 0.100), (-0.012, -D / 2 + 0.006, H + 0.003), (-0.010, -D / 2 - 0.012, H + 0.002),
                             eye + Vector((-0.010, 0.006, 0.010)), eye], 10)
    o = VP.tube_line("tag_string", string, 0.0009, col, _paint("vane_string", (0.62, 0.58, 0.48), 0.9), parent=root)
    for a in ("visible_diffuse", "visible_glossy", "visible_shadow"):
        setattr(o, a, True)
    return {"root": root, "V": V, "tag": tag, "foam": foam}


MM_ = VP.MM


def _manila():
    m, nd, b = e2f.material("vane_manila", Roughness=0.8)
    co = e2f.object_coords(nd)
    n = nd.noise(60.0, 6.0, 0.6, co)
    nd.set(b, "Base Color", nd.mix(n, (0.62, 0.50, 0.30, 1), (0.74, 0.63, 0.42, 1)))
    nd.set(b, "Normal", nd.bump(nd.noise(700.0, 3.0), 0.1, 0.0003))
    return m


# ----------------------------------------------------------------------------- the nose section on stands

CUT_D = 4.56                                     # the section ends just ahead of the front door
NOSE_AT = (-3.0, 0.0, -0.45)                     # root of the jet's coordinates in the section's own space (turned half round)
_MOUNT = (3.75 + NOSE_AT[0], -1.762, 3.222 + NOSE_AT[2])     # the left mount in that space


def swap(col=None):
    import jet_parts as JP
    import numpy as np
    root = e2f.empty("nose_section", col=col)
    N = e2f.empty("nose_section_body", NOSE_AT, col)
    N.parent = root
    N.rotation_euler = (0, 0, math.pi)               # nose toward -X, the plane's left side toward -Y
    V = build_vane("swap_vane", "L", col)
    mount = e2f.empty("swap_mount", col=col)
    mount.parent = N
    p, n = JP.skin_frame(3.75, math.pi / 2)
    n = Vector((n.x, n.y, 0)).normalized()
    fwd = Vector((n.y, -n.x, 0))
    m = Matrix((fwd, n.cross(fwd), n)).transposed().to_4x4()
    m.translation = Vector(VANE_AT)
    mount.matrix_basis = m
    skin = JP.mat_skin("WHITE").copy()
    skin.name = "swap_skin"
    VP.add_detail(skin, mount, [(a, c, lo, hi) for a, c, lo, hi in JET_SEAMS], paint=(0.80, 0.805, 0.81))
    VP.punch_hole(skin, mount)
    mats = VP.vane_mats()
    green = bpy.data.materials.get("vane_primer") or e2f.mat_paint("vane_primer", (0.20, 0.23, 0.075), rough=0.55, wear=0.25)

    def shell(name, mat, off, ds):
        bm = bmesh.new()
        rows = []
        for d in ds:
            t, bo, w, c = (float(q[0]) for q in JP.section(np.array([float(d)])))
            k = lambda v: max(0.0, v - off)  # noqa: E731
            rows.append([bm.verts.new((-d - (off if d < 0.3 else 0), k(w) * math.sin(a), c + (k(t - c) if math.cos(a) > 0 else k(c - bo)) * math.cos(a))) for a in (2 * math.pi * i / 192 for i in range(192))])
        for a, b in zip(rows, rows[1:]):
            for i in range(192):
                bm.faces.new((a[i], a[(i + 1) % 192], b[(i + 1) % 192], b[i]))
        if off == 0:
            bm.faces.new(rows[0])
        return VP.obj_from_bm(name, bm, col, (mat,), smooth=60, scale=1, parent=N)
    ds = np.linspace(0.05, math.sqrt(CUT_D), 110) ** 2
    nose = shell("swap_nose", skin, 0.0, ds)
    shell("swap_inner", green, 0.045, np.linspace(0.45, math.sqrt(CUT_D - 0.001), 60) ** 2)
    bm = bmesh.new()                                 # the frames: at the cut edge and inside
    for d0, d1, dep in ((CUT_D - 0.03, CUT_D, 0.16), (CUT_D - 0.53, CUT_D - 0.50, 0.14), (CUT_D - 1.03, CUT_D - 1.00, 0.14)):
        rows = []
        for d, off in ((d0, dep), (d0, 0.004), (d1, 0.004), (d1, dep)):
            t, bo, w, c = (float(q[0]) for q in JP.section(np.array([d])))
            rows.append([bm.verts.new((-d, (w - off) * math.sin(a), c + ((t - c) if math.cos(a) > 0 else (c - bo)) * math.cos(a) * (1 - off / 1.9))) for a in (2 * math.pi * i / 120 for i in range(120))])
        for a, b in zip(rows, rows[1:] + rows[:1]):
            for i in range(120):
                bm.faces.new((a[i], a[(i + 1) % 120], b[(i + 1) % 120], b[i]))
    VP.obj_from_bm("swap_frames", bm, col, (green,), scale=1, parent=N)
    fl = e2f.box("swap_floor", (1.3, 2.7, 0.05), (-3.88, 0, 2.55), col, green, 0.0)
    fl.parent = N
    # the empty mount: a seat ring with eight screw holes, a cup behind it and the plug on its cable
    VP.obj_from_bm("swap_cup", VP.turned([(49.0, 0.3), (47.5, -3.0), (47.5, -4.0), (40.0, -4.0), (40.0, -42.0), (0, -42.0)], 96, [0, 0, 0, 1, 1]), col, (mats["alu"], green), parent=mount)
    for k in range(VP.SCREWS):
        a = 2 * math.pi * (k + 0.5) / VP.SCREWS
        h = VP.obj_from_bm(f"swap_hole{k}", VP.turned([(0, -3.9), (2.0, -3.9)], 24), col, (mats["dark"],), parent=mount)
        h.location = (0.0437 * math.cos(a), 0.0437 * math.sin(a), 0)
    VP.obj_from_bm("swap_plug", VP.turned([(0, -12), (9, -12), (10.5, -13.5), (10.5, -40), (0, -40)], 40), col, (mats["hub"],), parent=mount)
    p, n = _skin(3.16, 3.16, "L")
    fwd = (Vector((1, 0, 0)) - n * n.x).normalized()
    m = Matrix((fwd, n.cross(fwd), n)).transposed().to_4x4()
    m.translation = p
    VP.pitot("swap_pitot", col, N, (0, 0, 0), mats).matrix_basis = m
    # two cradles on a wheeled frame
    yel = bpy.data.materials.get("vane_stand") or e2f.mat_paint("vane_stand", (0.42, 0.25, 0.018), rough=0.45, wear=0.5)
    pad = _paint("vane_rubber", (0.012, 0.012, 0.012), 0.8)

    def beam(size, loc, rot=(0, 0, 0), mat=yel):
        o = e2f.box("stand_beam", size, loc, col, mat, 0.006)
        o.parent = root
        o.rotation_euler = rot
    for sd in (2.05, 4.05):
        x = sd + NOSE_AT[0]
        t, bo, w_, c_ = (float(q[0]) for q in JP.section(np.array([sd])))
        cz, r = c_ + NOSE_AT[2], w_
        sk = lambda a, off: (x, (w_ + off) * math.cos(math.radians(a)), cz + (c_ - bo + off) * math.sin(math.radians(a)))  # noqa: E731
        pts = [sk(a, 0.045) for a in range(-142, -37, 4)]
        bm = bmesh.new()
        rows = []
        for p in pts:
            d = Vector((0, p[1], p[2] - cz)).normalized()
            rows.append([bm.verts.new(Vector(p) + Vector((sx, 0, 0)) + d * s) for sx, s in ((-0.06, 0), (0.06, 0), (0.06, 0.09), (-0.06, 0.09))])
        for a, b in zip(rows, rows[1:]):
            for k in range(4):
                bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
        bm.faces.new(rows[0]), bm.faces.new(rows[-1])
        VP.obj_from_bm("stand_cradle", bm, col, (yel,), scale=1, parent=root)
        VP.tube_line("stand_pad", [sk(a, 0.022) for a in range(-142, -37, 4)], 0.024, col, pad, parent=root)
        for s in (-1, 1):
            y = s * r * 0.80
            top = cz - (c_ - bo + 0.12) * 0.60
            beam((0.10, 0.10, top - 0.16), (x, y, (top + 0.16) / 2))
            beam((0.07, 0.07, 0.9), (x, y * 0.72, 0.48), (math.radians(s * 40), 0, 0))
            w = VP.obj_from_bm("stand_wheel", VP.turned([(0, -22), (70, -22), (78, -14), (78, 14), (70, 22), (0, 22)], 40), col, (pad,), parent=root)
            w.location, w.rotation_euler = (x, y, 0.078), (math.radians(90), 0, 0)
        beam((0.10, 2 * r * 0.80 + 0.10, 0.10), (x, 0, 0.21))
    for s in (-1, 1):
        beam((2.0, 0.08, 0.08), (0.05, s * 1.0, 0.21))
    V["root"].parent = mount
    return {"root": root, "V": V, "mount": mount, "nose": nose}


def key_swap(S, a, b):
    V, d = S["V"], b - a
    r = V["root"]
    c = a + round(d * 0.34)
    e = a + round(d * 0.45)
    for f, loc, rot in ((a, (-0.55, 0.42, 0.62), (0.5, -0.9, 0.5)), (c, (0, 0, 0.055), (0, 0, 0)), (e, (0, 0, 0), (0, 0, 0))):
        e2f.key(r, "location", f, loc)
        e2f.key(r, "rotation_euler", f, rot)
    e2f.key(r, "scale", a, (0.001,) * 3)
    e2f.key(r, "scale", a + 8, (1, 1, 1))
    set_angle(V, 0)
    n = len(V["screws"])
    step = (b - e) / (n + 2.0)
    for i, s in enumerate(V["screws"]):
        home, yaw = Vector(s["home"]) if "home" in s else s.location.copy(), s.rotation_euler[2]
        s["home"] = list(home)
        order = (i * 3) % n                          # cross pattern, as a mechanic would
        f0 = e - 4 + order * step * 0.9
        f1, f2 = f0 + step * 1.1, f0 + step * 2.9
        for f, z, turns in ((f0, 0.60, 5.0), (f1, 0.0085, 4.0), (f2, 0.0, 0.0)):
            e2f.key(s, "location", round(f), (home.x + (0.10 if z > 0.1 else 0), home.y + (0.30 if z > 0.1 else 0), home.z + z))
            e2f.key(s, "rotation_euler", round(f), (0, 0, yaw - turns * 2 * math.pi * -1))
        e2f.key(s, "scale", round(f0) - 1, (0.001,) * 3)
        e2f.key(s, "scale", round(f0) + 5, (1, 1, 1))


# ----------------------------------------------------------------------------- the small dial

def readout(stand=True, col=None, name="readout"):
    """Dial space (the empty "face"): X right, Y up, Z to the viewer. 0 degrees to the right, 90 at the top, like the fixture."""
    mats = VP.vane_mats()
    root = e2f.empty(name, col=col)
    face = e2f.empty(name + "_face", (0, 0, 0.19 if stand else 0.0), col)
    face.parent = root
    face.rotation_euler = (math.radians(82 if stand else 90), 0, 0)
    black = _paint("vane_dial_black", (0.010, 0.011, 0.013), 0.55)
    white = bpy.data.materials.get("vane_dial_white") or e2f.mat_plain("vane_dial_white", (0.80, 0.80, 0.76), rough=0.6, emission=0.35)
    body = [(0, -45), (84, -45), (90, -40), (98, -6), (100, 0), (100, 7), (97, 10), (91, 10), (86, 1.5), (0, 1.5)]
    VP.obj_from_bm(name + "_body", VP.turned(body, 160, [0, 0, 0, 1, 1, 1, 1, 1, 2]), col, (_paint("vane_case", (0.035, 0.037, 0.042), 0.4), mats["steel"], black), parent=face)
    _ticks(name + "_ticks", 0.0665, 0.0620, 0.0595, 0.0560, -20, 100, 2, 10, 20, col, white, face, 0.0022, w=0.0005)
    for a in (0, 20, 40, 60, 80, 100):
        t = math.radians(a)
        VP.letters(f"{name}_n{a}", str(a), 0.0125, col, white, face, (0.0770 * math.cos(t), 0.0770 * math.sin(t), 0.0022), extrude=0.0002)
    mn = _needle_mat(name + "_needle")
    piv = e2f.empty(name + "_needle", col=col)
    piv.parent = face
    _bar(name + "_hand", [(-0.020, -0.0034), (0.048, -0.0019), (0.0645, -0.0003), (0.0645, 0.0003), (0.048, 0.0019), (-0.020, 0.0034)], 0.0044, 0.0058, col, mn, piv, 0.0004)
    VP.obj_from_bm(name + "_cap", VP.turned([(9, 3), (9, 8), (7.5, 9.2), (0, 9.5)], 48), col, (mats["hub"],), parent=face)
    if stand:
        VP.obj_from_bm(name + "_foot", VP.turned([(0, 0), (72, 0), (75, 3), (73, 9), (20, 15), (11, 22), (9, 40), (9, 110), (0, 110)], 96), col, (mats["alu"],), parent=root).location = (0, 0.02, 0)
    D = {"root": root, "face": face, "needle": piv, "needle_mat": mn}
    return D


def key_readout(D, frame, deg):
    D["needle"].rotation_euler[2] = math.radians(deg)
    D["needle"].keyframe_insert("rotation_euler", frame=frame, index=2)


def key_readout_red(D, frame, v, dur=8):
    _ease(D["needle_mat"], "red", frame, v, dur)


# ----------------------------------------------------------------------------- views

_A = VANE_AT
_SX, _SY, _SZ = _MOUNT
_BX, _BY, _BZ = -9.0, -2.0, 0.92                     # lab.BENCH, lab.BENCH_TOP
VIEWS = {
    "CLOSE": [("shot1", (-0.012, 1.41, -0.034), -24, 0.275, 0.33, 42, 9.0), ("hand", (-0.030, 1.38, -0.085), -50, 0.56, 0.32, 42, 9.0),
              ("air", (-0.03, 1.40, -0.03), -62, 0.66, 0.06, 42, 11.0), ("back", (-0.05, 1.37, -0.05), -58, 2.6, 0.7, 42, 8.0)],
    "NOSE": [("shot1", (_A[0] - 0.012, _A[1] + 0.05, _A[2] - 0.034), -36, 0.275, 0.33, 42, 9.0), ("left", (_A[0] + 0.10, 1.0, 3.10), -68, 10.0, 0.9, 50, 11.0),
             ("left_air", (_A[0] + 0.10, 1.0, 3.10), -68, 10.0, 0.9, 50, 11.0), ("front", (-3.0, 0.0, 2.35), 0, 15.0, 0.6, 50, 11.0),
             ("top", (-4.55, 0.0, 4.0), 90, 0.9, 11.5, 50, 11.0), ("top_off", (-4.55, 0.0, 4.0), 90, 0.9, 11.5, 50, 11.0), ("side", (-19.7, 0, 4.4), -90, 50, 1.5, 42, 11.0)],
    "FIXTURE": [("high21", (_BX + 0.050, _BY, _BZ + 0.205), 74, 1.22, 0.14, 50, 9.0), ("wide", (_BX + 0.02, _BY, _BZ + 0.20), 60, 1.5, 0.30, 45, 6.3), ("red", (_BX + 0.050, _BY, _BZ + 0.225), 82, 1.14, 0.08, 50, 9.0)],
    "BOX": [("box", (_BX, _BY - 0.03, _BZ + 0.060), 68, 0.80, 0.46, 50, 9.0), ("tag", (_BX + 0.03, _BY - 0.10, _BZ + 0.085), 74, 0.44, 0.22, 50, 11.0)],
    "SWAP": [("wide", (0.05, -0.4, 2.15), 112, 8.8, 0.20, 33, 8.0), ("empty", (_SX - 0.02, _SY, _SZ - 0.03), 72, 0.58, 0.18, 50, 9.0),
             ("coming", (_SX - 0.02, _SY, _SZ - 0.03), 72, 0.58, 0.18, 50, 9.0), ("screws", (_SX - 0.02, _SY, _SZ - 0.03), 72, 0.58, 0.18, 50, 9.0)],
    "READOUT": [("dial", (_BX, _BY, _BZ + 0.16), 76, 0.75, 0.10, 50, 9.0)],
}


def view_pose(state, name):
    n, t, az, d, h, lens, f = next(v for v in VIEWS[state] if v[0] == name)
    return seq.pose(t, az, d, h, lens=lens, fstop=f)


def camera(scene, state, name, frame, at=None):
    v = next(v for v in VIEWS[state] if v[0] == name)
    r = e2f.Rig(f"cam_{name}", v[5], v[6])
    r.pose(0, v[1], v[2], v[3], v[4], v[5], v[6])
    r.cam.data.clip_start, r.cam.data.clip_end = CLIP
    e2f.cut_to(scene, r, frame)
    return r


def _room(state):
    lab = _lab()
    col = e2f.collection("lab_set")
    M = lab.materials()
    lab.build_room(col, M)
    return lab, col, lab.light_lab(col, {"SWAP": "HULL"}.get(state, "BENCH"))


def build(state, scene):
    """A state's demo; frame k belongs to the k-th view."""
    names = [v[0] for v in VIEWS[state]]
    cams = {n: camera(scene, state, n, i) for i, n in enumerate(names)}
    at = names.index
    if state == "CLOSE":
        VP.air_world(scene)
        made = nose_patch()
        H, F = hand(made["V"]), airflow(made["V"])
        seq.val_keys(H["mat"], "grow", [(0, 0), (1, 1), (2, 0)], linear=True)
        seq.val_keys(F["mat"], "on", [(1, 0), (2, 1), (3, 0)], linear=True)
        for f, d in ((1, 0), (2, 14), (3, 0)):
            key_flow(F, f, d)
        return dict(made, hand=H, flow=F)
    if state == "NOSE":
        import jet
        seq.fix_path()
        VP.air_world(scene)
        J = jet.build_jet("MAX")
        VL, VR = fit(J, "L"), fit(J, "R")
        on = lambda m, k, fr: seq.val_keys(m, k, [(i, 1.0 if i in fr else 0.0) for i in range(len(names))], linear=True)  # noqa: E731
        R = ring(VL, r=0.30, width=0.016)
        on(R["mat"], "on", (at("left"), at("left_air")))
        F = airflow(J, vanes=[VL])
        on(F["mat"], "on", (at("left_air"),))
        key_flow(F, at("left"), 0), key_flow(F, at("left_air"), 14), key_flow(F, at("front"), 0)
        for n, vw in (("front", "front"), ("top", "top")):
            c = cams[n].cam
            for V in (VL, VR):
                q = ring(V, r=0.30, width=0.026, face=c)
                on(q["mat"], "on", (at(n),) if n == "front" else (at("top"), at("top_off")))
                if n == "front" and V is VR:
                    _sock(q["mat"], "gray").default_value = 1.0
        for vw, fr in (("front", ("front",)), ("top", ("top", "top_off"))):
            W = wires(J, vw, compare=vw == "top")
            fr = [at(x) for x in fr]
            for o in [x for x in W["root"].children_recursive]:
                seq.only([o], min(fr), max(fr) + 1)
            for s in "LR":
                _sock(W["mats"][s], "grow").default_value = 1.0
            if vw == "front":
                _sock(W["mats"]["R"], "gray").default_value = 1.0
            else:
                W["compare"].scale = (1,) * 3
                _sock(W["mats"]["cmp"], "on").default_value = _sock(W["mats"]["link"], "grow").default_value = 1.0
                a, b = at("top"), at("top_off")
                key_disagree(W, a, 1.0, 1), key_box(W, a, "OFF", 1), key_wire(W, "L", a, state="RED", dur=1)
        P = signal(J)
        on(P["mat"], "on", (at("side"),)), on(P["box"]["rim"], "on", (at("side"),)), on(P["box"]["word"], "on", (at("side"),))
        _sock(P["mat"], "t").default_value = 0.62
        P["box"]["root"].scale = (1,) * 3
        for o in P["root"].children_recursive:
            seq.only([o], at("side"), at("side") + 1)
        return {"jet": J, "L": VL, "R": VR}
    lab, col, lights = _room(state)
    spot = (*lab.BENCH, lab.BENCH_TOP)
    if state == "FIXTURE":
        X = fixture()
        X["root"].location = spot
        for f, d in ((0, 21), (1, 21), (2, 74.5)):
            key_needle(X, f, d)
        seq.val_keys(X["needle_mat"], "red", [(0, 1), (1, 1), (2, 1)])
        return X
    if state == "BOX":
        B = parts_box()
        B["root"].location = spot
        return B
    if state == "READOUT":
        D = readout()
        D["root"].location = spot
        key_readout(D, 0, 21)
        return D
    S = swap()
    key_swap(S, 10, 130)
    return S


SWAP_FRAMES = {"empty": 8, "coming": 46, "screws": 92, "wide": 0}


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    path, state = os.path.abspath(a[0]), a[a.index("--state") + 1].upper()
    scene = e2f.reset(frames=10)
    e2f.cycles(scene, 48)
    scene.cycles.transparent_max_bounces = 16
    if state not in ("CLOSE", "NOSE"):
        scene.cycles.transparent_max_bounces, scene.cycles.max_bounces = 32, 8
        e2f.world(scene, (0.006, 0.008, 0.012))
    made = build(state, scene)
    if state == "SWAP":                              # the demo's four frames are four moments of the swap
        for o in bpy.data.objects:
            for fc in seq.fcurves(o):
                if o.name.startswith("swap_vane"):
                    vals = [fc.evaluate(SWAP_FRAMES[v[0]]) for v in VIEWS[state]]
                    fc.keyframe_points.clear()
                    for i, v in enumerate(vals):
                        fc.keyframe_points.insert(i, v)
    del made
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("SAVED", path, state, "views", [v[0] for v in VIEWS[state]])


if __name__ == "__main__":
    main()
