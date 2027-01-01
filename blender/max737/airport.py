"""737 MAX remake (video 14), set AIRPORT: apron, gate, runways, storage field, taxiway and the big hangar.

  bash blender/max737/podset.sh airport.py DAWN out/max737/r3d/sets/airport/dawn 0,1,2 50 16

  import airport as AP
  S = AP.build_airport(state, scene)                # aircraft in S["jet"]; no cameras
  seq.shot_cam(scene, shot, AP.view_pose(state, view), push=0.05, clip=AP.CLIP)
Demo of the moves: --state PLATEAU:move (takeoff + pan), PLATEAU:lineup, DAWN:move (roll + follow), TAXI:move, HANGAR:move.

  import airport as AP
  S = AP.build_airport(state, scene=None, jet=True, dawn=False, night=False, letter="B", stamp="CHOSEN", tags=("", ""))
      Builds sky, sun, set and aircraft into the current scene; NO cameras. jet=False: without aircraft. One state per scene.
  cam = seq.shot_cam(scene, shot, AP.view_pose(state, view), push=0.05, clip=AP.CLIP)     ALWAYS clip=AP.CLIP (also HANGAR)
  cam = AP.camera(name, target, az, dist, height, lens, fstop)                            a plain e2f.Rig with this clip range
S: "col", "state", "scene", "val"; "jet" = the jet.build_jet dict (gear down; all jet.key_*, marks work on it), "jets" = list; plus
  "rows" (STORAGE, instances), "turntable", "placard", "stamp" (HANGAR), "cart", "work_lamp" (HANGAR_NIGHT), "sun_dir" (DAWN)
AXES: meters, pavement z 0. Nose tip at x 0, nose to +X, tail x -39.5. az 0 = camera ahead of the nose, 90 = on the plane's right
  (nose at the RIGHT of the picture), -90 = on its left (nose at the LEFT).

STATE (aircraft)              views                 shots   notes
  APRON (NG, WHITE)           low, wide, gap        23      low: whole plane, camera 0.65 m high; gap: the engine and the ground under it, for jet.clearance_dim(S["jet"], side="L")
  APRON_DAWN (2x MAX, WHITE)  two, two_close        147     = state "APRON", dawn=True; second jet at y -48
  GATE (MAX, RED)             side, front, calm     56, 57  calm = the wide view for the 13 s card
  DAWN (MAX, RED)             side, front, lights   72      front: 215 mm down the runway. runway y -22.5..22.5, x -1500..1500; edge lamps every 60 m at y +-24
  PLATEAU (MAX, STRIPES)      lineup, front, far    95, 96  same runway size; taxiway joins at x -52..-29 from -Y; parallel taxiway y -128
  STORAGE (165 MAXes)         drift, low, high      112     pitch 46 m along X, 41 m along Y; apron x -302..302, y -311..311. Drift: add pan=(-25, 12, 0) or orbit=4
  TAXI (MAX, WHITE)           side, front           125     taxiway y -11.5..11.5, runway at y 170
  HANGAR (NG, WHITE)          turn, front, placard  16      room x +-54, y +-42, trusses above z 21; doors on +Y open x 8..32; turntable radius 17 at (0, 0); placard at (18, -15)
  HANGAR_NIGHT (MAX, RED)     cart, bay             71      = state "HANGAR", night=True; cart at (22.3, -3.4), top z 0.92; work light at (20.3, -5.1, 2.2); nose tip at (19, 0)
  tags=("IAS", "ALT") prints words on the two paper tags of the cart; blank ruled lines by default.

MOVES (each keys its own objects; frames as in the timeline; J = S["jet"])
  AP.roll(S, J, f0, f1, x0, x1)          steady along +X (nose from x0 to x1); wheels and fans turn; stays on the ground. 72: about 25 m/s reads as a takeoff roll
  AP.takeoff(S, J, f0, f1, x0=0, v0=58, acc=2)   96: 8 s = 530 m; nose rises from 60%, wheels off at 80%, 8.5 degrees and about 4 m up at the end
  AP.takeoff_at(t, T, x0=0) -> (nose x, height, pitch)
  AP.pan(S, cam, J, f0, f1, at=(x, y, z), aim=(0, 0, 4), lead=0, lens0=None, lens1=None)   a standing camera that pans with the plane; keys the WHOLE
      camera (call it after the move and INSTEAD of a drift). Tested for 96: cam at the "far" view's lens 115, at=(200, -330, 3), aim=(0, 0, 7)
  AP.follow(S, cam, J, f0, f1, lead=0, rise=0.5, base=None)   the camera travels alongside (pivot only); base = the view's target
      pan/follow take an e2f.Rig or a seq.Cam and call scene.frame_set.
  AP.lineup(S, J, f0, f1)                95: the last of the turn onto the centerline, stops with the nose at x 0. It enters from the left of view "lineup"; start
                                         the shot part way (f0 = shot.a - 40) to have the whole plane in frame from the first frame
  AP.taxi(S, J, f0, f1, x0=-30, x1=None) 8 m/s. In view "side" the plane fits the frame for x about -3..3: use follow, or x0=-15, x1=15 with a longer dist
  AP.place(J, x, y=0, z=0, pitch=0, yaw=0, frame=None)   poses the plane (pitch about the main wheels)
  AP.turn(S, f0, f1, deg, start=None)    HANGAR turntable, + = counterclockwise from above; start -20, deg 60 over 9 s looks right from view "turn"
  AP.stamp(S, f, dur=5)                  the CHOSEN mark comes down on the placard, sits at f + dur, hidden before f. Without it the mark is visible from the start;
                                         AP.stamp_show(S, False) hides it
  AP.val(S, name, [(frame, v), ...], linear=False), AP.set_val(S, name, v)   Value nodes, all 0..1, built at 1:
      edge_on (runway edge lamps: DAWN, PLATEAU), lamps_on (GATE: terminal, bridge and mast GLOW; the three apron floods are spot lamps apron_flood_0..2),
      work_on (HANGAR_NIGHT: lens and light together), lights_on (HANGAR: the ceiling panels' glow; the even light is area lamps ceiling_fill_0..2)
J["wheels"]: the wheels are split off the gear legs here (jet.py builds them in one piece), so never call jet.key_gear on a jet of this set.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import airport_parts as A  # noqa: E402
from airport_parts import AF, P, Y, e2f  # noqa: E402

CLIP = (0.1, 60000.0)
RW_L, RW_W = 1500.0, 22.5            # the runway: half length, half width (DAWN, PLATEAU: y 0; TAXI: y RW_TAXI)
TAXI_W = 11.5
RW_TAXI = 170.0                      # TAXI: the runway's y
MAIN_X, CG = -19.6, (-18.3, 0.0, 3.0)   # the main wheels' contact point and the jet's middle, from its root
TURN_X = 19.0                        # HANGAR: the jet's nose at angle 0 (its middle stands on the turntable's center)
NAMES = ("edge_on", "lamps_on", "work_on", "lights_on")

# state: [(name, target, az, dist, height above target, lens, fstop)]; az 0 = camera on +X (ahead of the nose),
# 90 = on the plane's right (nose at the right of the picture), -90 = on its left (nose at the left)
VIEWS = {
    "APRON": [("low", (-19.5, 0.0, 3.5), -90, 54.0, -2.85, 38, None), ("wide", (-17.0, 0.0, 3.4), -58, 50.0, -2.2, 34, None), ("gap", (-14.5, 4.8, 1.5), -78, 15.0, -0.95, 35, None)],
    "APRON_DAWN": [("two", (-20.0, -24.0, 5.5), -34, 150.0, -3.2, 62, None), ("two_close", (-16.0, -23.0, 5.0), -24, 92.0, -2.9, 42, None)],
    "GATE": [("side", (-14.0, 0.0, 5.0), 82, 58.0, -2.6, 32, None), ("front", (-13.0, 2.0, 4.6), 52, 43.0, -2.4, 28, None), ("calm", (-22.0, 6.0, 7.5), 118, 82.0, 2.0, 32, None)],
    "DAWN": [("side", (-18.5, 0.0, 4.6), 90, 62.0, -2.9, 38, None), ("front", (-12.0, 0.0, 5.6), 3.6, 330.0, -3.2, 215, None), ("lights", (-10.0, 0.0, 5.0), 34, 70.0, -4.0, 40, None)],
    "PLATEAU": [("lineup", (-17.0, 0.0, 5.0), 62, 60.0, -2.2, 34, None), ("front", (-12.0, 0.0, 5.2), 20, 190.0, -2.4, 110, None), ("far", (-18.0, 0.0, 7.5), 90, 330.0, -4.0, 115, None)],
    "STORAGE": [("drift", (-120.0, -95.0, 0.0), -36, 507.0, 158.0, 35, None), ("low", (20.0, 0.0, 6.0), -24, 250.0, 42.0, 35, None), ("high", (0.0, 0.0, 0.0), -62, 260.0, 330.0, 32, None)],
    "TAXI": [("side", (-19.0, 0.0, 4.8), 88, 60.0, -2.6, 36, None), ("front", (-12.0, 0.0, 4.6), 24, 120.0, -1.8, 85, None)],
    "HANGAR": [("turn", (0.0, 0.0, 4.6), 68, 37.0, 0.2, 22, None), ("front", (2.0, 0.0, 4.4), 24, 44.0, -1.0, 24, None), ("placard", (17.0, -14.8, 2.1), 101, 8.0, 0.1, 30, 5.6)],
    "HANGAR_NIGHT": [("cart", (22.15, -3.4, 1.10), 66, 2.5, 0.50, 32, 4.0), ("bay", (10.0, 0.0, 3.6), 42, 32.0, -1.0, 26, None)],
}
STATES = list(VIEWS)
LIVERY = {"APRON": ("NG", "WHITE"), "APRON_DAWN": ("MAX", "WHITE"), "GATE": ("MAX", "RED"), "DAWN": ("MAX", "RED"), "PLATEAU": ("MAX", "STRIPES"), "TAXI": ("MAX", "WHITE"), "HANGAR": ("NG", "WHITE"), "HANGAR_NIGHT": ("MAX", "RED")}


def view_pose(state, name=None):
    """A view of the table as a seq.pose() dict."""
    v = next(x for x in VIEWS[state] if name in (None, x[0]))
    return {"target": v[1], "az": v[2], "dist": v[3], "height": v[4], "lens": v[5], "fstop": v[6]}


def camera(name, target, az, dist, height, lens=35, fstop=None):
    rig = e2f.Rig(name, lens=lens, fstop=fstop or 8.0)
    d = rig.cam.data
    d.clip_start, d.clip_end = CLIP
    d.dof.use_dof = fstop is not None
    rig.pose(0, target, az, dist, height)
    return rig


# ----------------------------------------------------------------------------- the aircraft


def _jet(col, variant, livery, name, **kw):
    import jet
    import seq
    seq.fix_path()
    J = jet.build_jet(variant, livery, gear=True, col=col, name=name, **kw)
    if kw.get("lod", "hero") == "hero" and not J.get("wheels"):
        J["wheels"] = split_wheels(J, col)
    return J


def split_wheels(J, col):
    """jet.py builds each gear leg with its wheels as one mesh: take the wheels off into objects of their own (origin on the
    axle, turning about local Y), so that they can roll. Returns them; the legs keep everything else."""
    import bmesh
    out = []
    legs = [o for o in J["root"].children_recursive if o.type == "MESH" and o.name.split(".")[0].endswith("_leg")]
    for leg in legs:
        bm = bmesh.new()
        bm.from_mesh(leg.data)
        seen, isles = set(), []
        for v in bm.verts:
            if v in seen:
                continue
            stack, isle = [v], []
            seen.add(v)
            while stack:
                q = stack.pop()
                isle.append(q)
                for e in q.link_edges:
                    w = e.other_vert(q)
                    if w not in seen:
                        seen.add(w)
                        stack.append(w)
            isles.append(isle)
        low = min(v.co.z for v in bm.verts)
        tires = [i for i in isles if min(v.co.z for v in i) < low + 0.06]
        t = tires[0]
        r = (max(v.co.z for v in t) - min(v.co.z for v in t)) / 2
        c = Vector(((max(v.co.x for v in t) + min(v.co.x for v in t)) / 2, 0.0, min(v.co.z for v in t) + r))
        mine = {v for i in isles if all(math.hypot(v.co.x - c.x, v.co.z - c.z) < r * 1.02 for v in i) for v in i}
        if not mine or r > 0.8:
            print("WHEELS not split on", leg.name)
            bm.free()
            continue
        wb = bm.copy()
        bm.verts.index_update()
        keep = {v.index for v in mine}
        bmesh.ops.delete(bm, geom=list(mine), context="VERTS")
        wb.verts.ensure_lookup_table()
        bmesh.ops.delete(wb, geom=[v for v in wb.verts if v.index not in keep], context="VERTS")
        bmesh.ops.translate(wb, verts=wb.verts, vec=-c)
        me = leg.data.copy()
        wb.to_mesh(me)
        bm.to_mesh(leg.data)
        bm.free()
        wb.free()
        o = e2f.link(bpy.data.objects.new(leg.name + "_wheels", me), col)
        o.parent, o.matrix_parent_inverse = leg.parent, leg.matrix_parent_inverse.copy()
        o.matrix_basis = leg.matrix_basis @ Matrix.Translation(c)
        o["r"] = r
        out.append(o)
    print("WHEELS", [(o.name, round(o["r"], 3)) for o in out])
    return out


# ----------------------------------------------------------------------------- animation


def _key(o, path, frame, v, index=-1):
    if index >= 0:
        getattr(o, path)[index] = v
    else:
        setattr(o, path, v)
    if frame is not None:
        o.keyframe_insert(path, frame=frame, index=index)


_linear = None


def _lin(o, path=""):
    from importlib import import_module
    global _linear
    _linear = _linear or import_module("airfield")._linear      # GPS Down's helper for layered actions
    _linear(o, path)


def val(S, name, pts, linear=False):
    """Key the Value node `name` (edge_on, lamps_on, work_on, lights_on) through [(frame, value), ...]."""
    for sock in S["val"].get(name, []):
        for f, v in pts:
            sock.default_value = v
            sock.keyframe_insert("default_value", frame=f)
        if linear:
            _lin(sock.id_data, f'nodes["{sock.node.name}"]')


def set_val(S, name, v):
    for sock in S["val"].get(name, []):
        sock.default_value = v


def _spin(J, f0, f1, dist, rps):
    for o in J.get("fans", []):
        a = o.rotation_euler[0]
        _key(o, "rotation_euler", f0, a, 0)
        _key(o, "rotation_euler", f1, a + 2 * math.pi * rps * (f1 - f0) / 30.0, 0)
        _lin(o)
    for o in J.get("wheels", []) or []:                         # wheel objects turn about their own Y (the axle)
        r = o.get("r", 0.5)
        a = o.rotation_euler[1]
        _key(o, "rotation_euler", f0, a, 1)
        _key(o, "rotation_euler", f1, a + dist / r, 1)
        _lin(o)


def place(J, x, y=0.0, z=0.0, pitch=0.0, yaw=0.0, frame=None):
    """Put the aircraft with its MAIN WHEELS' contact point over (x + MAIN_X, y) at height z, nose up by `pitch` degrees
    (about the main wheels), heading yaw degrees (0 = +X). On the ground with no pitch, x is the nose tip's x."""
    r = J["root"]
    a, h = math.radians(pitch), math.radians(yaw)
    m = Matrix.Rotation(h, 3, "Z") @ Matrix.Rotation(-a, 3, "Y")
    c = Vector((x + MAIN_X, y, z))
    _key(r, "location", frame, tuple(c - m @ Vector((MAIN_X, 0, 0))))
    _key(r, "rotation_euler", frame, (0.0, -a, h))


def roll(S, J, f0, f1, x0, x1, rps=3.3):
    """The aircraft rolls along +X from nose x0 at frame f0 to x1 at f1, steady; wheels and fans turn. It stays down."""
    y = J["root"].location.y
    place(J, x0, y, frame=f0)
    place(J, x1, y, frame=f1)
    _lin(J["root"])
    _spin(J, f0, f1, x1 - x0, rps)


def takeoff_at(t, T=8.0, x0=0.0, v0=58.0, acc=2.0):
    """(nose x, main wheels' height, pitch in degrees) t seconds into a takeoff shot T seconds long: already rolling fast,
    the nose comes up from 60% of the time at under 4 degrees a second, the wheels leave at about 80%, a shallow climb."""
    x = x0 + v0 * t + acc * t * t / 2
    u = min(1.0, max(0.0, (t / T - 0.60) / 0.40))
    pitch = 8.5 * (u * u * (3 - 2 * u) * 0.6 + u * 0.4 * u)
    h = max(0.0, t - 0.80 * T)
    return x, 1.5 * h * h, pitch


def takeoff(S, J, f0, f1, x0=0.0, v0=58.0, acc=2.0):
    """PLATEAU: a normal takeoff seen from the side (see takeoff_at), x0 = the nose at f0. About 530 m in 8 s."""
    T = (f1 - f0) / 30.0
    for f in sorted(set(list(range(f0, f1, 3)) + [f1])):
        x, z, p = takeoff_at((f - f0) / 30.0, T, x0, v0, acc)
        place(J, x, 0.0, z, p, frame=f)
    _lin(J["root"])
    _spin(J, f0, f1, v0 * T + acc * T * T / 2, 3.7)


def follow(S, rig, J, f0, f1, lead=0.0, rise=0.5, base=None, step=3):
    """A camera (an e2f.Rig or a seq.Cam) that goes along with the aircraft: its pivot is keyed on `base` (default: the
    view's target it has now) moved by the aircraft's travel since f0, `rise` of its climb, and `lead` meters ahead by f1.
    Use after roll / takeoff / taxi. The background slides by: for a camera that stands still and pans, use pan()."""
    rig = getattr(rig, "rig", rig)
    sc = S["scene"]
    b = Vector(base or rig.pivot.location)
    sc.frame_set(f0)
    p0 = J["root"].matrix_world @ Vector(CG)
    for f in sorted(set(list(range(f0, f1, step)) + [f1])):
        sc.frame_set(f)
        d = J["root"].matrix_world @ Vector(CG) - p0
        u = (f - f0) / max(1, f1 - f0)
        _key(rig.pivot, "location", f, (b.x + d.x + lead * u, b.y + d.y, b.z + d.z * rise))
    _lin(rig.pivot)


def pan(S, rig, J, f0, f1, at, aim=(0.0, 0.0, 4.0), lead=0.0, step=3, lens0=None, lens1=None):
    """A camera standing still at the world point `at`, panning with the aircraft (what a person by the runway films).
    aim = offset of the picture's middle from the aircraft's middle on the ground. Keys the Rig's whole pose."""
    rig = getattr(rig, "rig", rig)
    sc = S["scene"]
    last = None
    for f in sorted(set(list(range(f0, f1, step)) + [f1])):
        sc.frame_set(f)
        u = (f - f0) / max(1, f1 - f0)
        c = J["root"].matrix_world @ Vector((CG[0], 0, 0))
        t = Vector((c.x + aim[0] + lead * u, c.y + aim[1], c.z * 0.5 + aim[2]))
        d = Vector(at) - t
        az = math.degrees(math.atan2(-d.y, d.x))
        if last is not None:
            az += 360.0 * round((last - az) / 360.0)
        last = az
        rig.pose(f, tuple(t), az, math.hypot(d.x, d.y), d.z, lens=None if lens0 is None else lens0 + ((lens1 or lens0) - lens0) * u)
    for o in (rig.pivot, rig.cam, rig.cam.data):
        _lin(o)


def lineup_at(u, R=34.0):
    """PLATEAU: (x, y, yaw) of the last part of the turn onto the centerline, u 0..1; at u = 1 the nose is at x 0, y 0."""
    a = math.radians(40.0) * (1 - u) ** 1.4
    mx = MAIN_X - 7.0 * (1 - u)
    return mx - R * math.sin(a) - MAIN_X, -R * (1 - math.cos(a)), math.degrees(a)


def lineup(S, J, f0, f1):
    """PLATEAU: the aircraft finishes its turn onto the runway's centerline and rolls to a stop, nose at x 0."""
    for f in sorted(set(list(range(f0, f1, 3)) + [f1])):
        u = (f - f0) / max(1, f1 - f0)
        x, y, yaw = lineup_at(1 - (1 - u) ** 1.6)
        place(J, x, y, yaw=yaw, frame=f)
    _lin(J["root"])
    _spin(J, f0, f1, 30.0, 2.4)


def taxi(S, J, f0, f1, x0=-30.0, x1=None):
    """TAXI: along the taxiway at 8 m/s (or to x1)."""
    roll(S, J, f0, f1, x0, x0 + 8.0 * (f1 - f0) / 30.0 if x1 is None else x1, 2.2)


def turn(S, f0, f1, deg, start=None):
    """HANGAR: the turntable turns the aircraft by deg (+ = counterclockwise from above), steady, from `start` or where it is."""
    o = S["turntable"]
    a = o.rotation_euler[2] if start is None else math.radians(start)
    _key(o, "rotation_euler", f0, a, 2)
    _key(o, "rotation_euler", f1, a + math.radians(deg), 2)
    _lin(o)


def stamp(S, f, dur=5):
    """HANGAR: the stamp mark comes down on the placard: it arrives from in front of the board and sits at frame f + dur."""
    o = S["stamp"]
    y = S["stamp_home"]
    for fr, k, dy in ((f - 1, 0.001, -0.9), (f, 0.25, -0.9), (f + dur, 1.0, 0.0)):
        _key(o, "scale", fr, (k, k, k))
        _key(o, "location", fr, y + dy, 1)
    _lin(o)


def stamp_show(S, on=True):
    k = 1.0 if on else 0.001
    S["stamp"].scale = (k, k, k)


# ----------------------------------------------------------------------------- the states


def _belts(rng, rows, step=9.0):
    out = []
    for a, b in rows:
        out += A.tree_belt(a, b, step, rng)
    return out


def _ring_trees(rng, r0, r1, n, keep=lambda x, y: True):
    out = []
    while len(out) < n:
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(r0, r1)
        cx, cy = d * math.cos(a), d * math.sin(a)
        for _ in range(rng.randrange(6, 20)):
            x, y = cx + rng.gauss(0, 34), cy + rng.gauss(0, 14)
            if keep(x, y):
                out.append((x, y, rng.uniform(0.8, 1.3)))
    return out


def _apron_day(S, col, scene):
    P.sky(scene, 34.0, 38, 0.045, clouds=1.0, cover=0.42)
    A.set_air((0.62, 0.70, 0.80), 0.55, 4200.0)
    A.country(col, A.mat_country("green"), flat=700.0)
    lines = [(-60, 0, 30, 0, 0.11, A.YEL), (-4.05, -2.4, -4.05, 2.4, 0.11, A.YEL), (-60, -42, 30, -42, 0.11, A.YEL), (-60, 42, 30, 42, 0.11, A.YEL), (-170, -66, 190, -66, 0.08, A.WHT)]
    A.rect(col, "apron", -190, 200, -95, 120, 0.0, A.mat_apron("apron_day", 0.21, 7.5, lines, [(-12.5, 4.8, 1.3), (-13, -4.8, 1.0), (-19, 3, 1.8), (-20, -3, 1.4), (14, 9, 2.0), (-40, 18, 2.4)]))
    A.big_hangar(col, "hangar_far_a", -88, -152, math.pi, 74, 50, 19)
    A.big_hangar(col, "hangar_far_b", 2, -158, math.pi, 62, 46, 16, (0.33, 0.39, 0.42))
    A.tower(col, 92, -190, 40.0)
    A.terminal(col, "terminal_far", 130, (190, -150, 0), math.pi, night=False)
    rng = random.Random(3)
    A.trees(col, _belts(rng, [((-420, -260), (420, -270)), ((-700, -420), (700, -450)), ((-420, 230), (420, 250)), ((-330, -240), (-340, 220)), ((330, -240), (350, 230))]) + _ring_trees(rng, 620, 1700, 500))
    A.cones(col, [(-11.2, 19.3), (-17.5, 19.6), (-22, -19.5)])
    A.chocks(col, [(-4.05, 0.0), (MAIN_X, 2.86), (MAIN_X, -2.86)])
    A.pushback(col, (26, -30, 0), 2.7)
    A.baggage_train(col, (-52, -33, 0), 0.25, 2)


def _apron_dawn(S, col, scene):
    sky = [(0.0, (1.0, 0.50, 0.26)), (0.03, (0.94, 0.50, 0.33)), (0.10, (0.62, 0.45, 0.45)), (0.24, (0.28, 0.35, 0.52)), (0.5, (0.11, 0.20, 0.42)), (1.0, (0.05, 0.11, 0.28))]
    A.grad_sky(scene, sky, 0.60, -105, 4.0, (1.0, 0.56, 0.26), 0.9, 16.0, 0.0, 0.5, (1.0, 0.62, 0.50))
    A.sun(scene, -105, 7.0, 3.0, (1.0, 0.62, 0.36), 1.2, col)
    A.set_air((0.96, 0.52, 0.32), 0.50, 4200.0)
    A.country(col, A.mat_country("green"), flat=700.0)
    lines = [(-60, 0, 40, 0, 0.11, A.YEL), (-60, -48, 40, -48, 0.11, A.YEL), (-4.05, -2.4, -4.05, 2.4, 0.11, A.YEL), (-4.05, -50.4, -4.05, -45.6, 0.11, A.YEL)]
    A.rect(col, "apron", -230, 240, -190, 170, 0.0, A.mat_apron("apron_dawn", 0.30, 7.5, lines, [(-12, 4.8, 1.3), (-13, -52.8, 1.2), (-19, 2, 1.8)], wet=0.34))
    rng = random.Random(5)
    A.trees(col, _belts(rng, [((-420, -300), (420, -320)), ((-300, -300), (-330, 320)), ((-620, -520), (-600, 620))]) + _ring_trees(rng, 620, 1700, 420))
    A.haze_low(col, 1900.0, (1.0, 0.54, 0.32), 0.52, 0.30)
    A.tower(col, -420, 60, 38.0)
    A.big_hangar(col, "hangar_far_a", -380, 150, math.pi * 1.5, 72, 50, 18, (0.30, 0.30, 0.32))


def _gate(S, col, scene):
    sky = [(0.0, (0.95, 0.47, 0.24)), (0.05, (0.84, 0.46, 0.34)), (0.14, (0.48, 0.38, 0.47)), (0.34, (0.17, 0.24, 0.43)), (1.0, (0.035, 0.070, 0.18))]
    A.grad_sky(scene, sky, 0.42, 150, 1.0, (1.0, 0.46, 0.18), 0.7, 9.0, 0.0, 0.7, (0.95, 0.42, 0.33))
    A.set_air((0.70, 0.43, 0.36), 0.30, 2300.0)
    A.country(col, A.mat_country("green"), flat=900.0)
    lines = [(-75, 0, 3, 0, 0.11, A.YEL), (-4.05, -1.9, -4.05, 1.9, 0.11, A.YEL), (-46, -22, 8, -22, 0.10, A.RDL), (-46, 21.5, -14, 21.5, 0.10, A.RDL), (-46, -22, -46, 21.5, 0.10, A.RDL),
             (-120, -44, 18, -44, 0.08, A.WHT), (-120, -52, 18, -52, 0.08, A.WHT), (-120, 62, 18, 62, 0.08, A.WHT), (-75, -84, 3, -84, 0.11, A.YEL)]
    A.rect(col, "apron", -330, 60, -260, 120, 0.0, A.mat_apron("apron_gate", 0.27, 7.5, lines, [(-12, 4.8, 1.5), (-12, -4.8, 1.3), (-19, 3, 2.0), (-20, -3, 1.6), (7, -10, 1.8), (-2, 9, 1.4), (-30, -12, 2.6)], wet=0.42))
    A.terminal(col, "terminal_a", 132, (20, -22, 0), -math.pi / 2)
    A.terminal(col, "terminal_b", 168, (-66, 78, 0), 0.0)
    A.jet_bridge(col)
    A.tower(col, -205, 130, 46.0, lamps=True)
    for x, y, aim in ((16.5, -30, (-1, 0.5)), (16.5, 42, (-1, -0.6)), (-62, 72, (0.2, -1)), (-118, 72, (0, -1))):
        A.light_mast(col, x, y, 19.0, aim)
    for i, (loc, aim, p) in enumerate((((15, -30, 18.5), (-16, -8, 0), 15000), ((-60, 66, 18.5), (-30, 8, 2), 13000), ((16, 42, 18.5), (-14, 10, 0), 9000))):
        P.spot(f"apron_flood_{i}", loc, aim, p, 92, 0.9, (1.0, 0.86, 0.66), col, 0.7)
    A.pushback(col, (4.6, 0.0, 0), math.pi)
    A.tow_bar(col, (1.9, 0, 0.55), (-3.5, 0, 0.42))
    A.baggage_train(col, (-24, -15.5, 0), 0.12, 2)
    A.cones(col, [(1.6, -2.6), (-15, -19.6), (-20, -19.2), (-13.5, 19.0), (-38.5, -8.0), (-41.0, 0.0), (-9, -7.5)])
    A.chocks(col, [(-4.05, 0.0), (MAIN_X, 2.86), (MAIN_X, -2.86)])
    rng = random.Random(6)
    A.trees(col, _belts(rng, [((-460, -420), (-470, 420)), ((-400, 300), (300, 330))]))


def _runway_field(col, kind, tone=1.0, wet=0.0, shoulder=7.5):
    A.rect(col, "runway_shoulder", -RW_L - 70, RW_L + 70, -RW_W - shoulder, RW_W + shoulder, 0.0, A.air(AF.mat_tarmac("shoulder")), 200.0)
    A.rect(col, "runway", -RW_L, RW_L, -RW_W, RW_W, 0.018, A.mat_runway(RW_L, RW_W, "runway_" + kind, tone, wet), 200.0)


def _dawn(S, col, scene):
    sky = [(0.0, (1.0, 0.40, 0.12)), (0.018, (1.0, 0.43, 0.17)), (0.045, (0.66, 0.34, 0.24)), (0.08, (0.42, 0.28, 0.30)), (0.21, (0.25, 0.28, 0.41)), (0.45, (0.09, 0.17, 0.36)), (1.0, (0.035, 0.085, 0.22))]
    S["sun_dir"] = A.grad_sky(scene, sky, 0.55, 246.5, 3.0, (1.0, 0.46, 0.15), 1.0, 20.0, 30.0, 0.65, (1.0, 0.45, 0.26))
    A.sun(scene, 246, 5.0, 2.8, (1.0, 0.55, 0.28), 0.8, col)
    A.sun(scene, 62, 24.0, 0.55, (0.80, 0.72, 0.86), 50.0, col)      # the open sky behind the camera, lifting the shaded side
    A.set_air((0.96, 0.42, 0.18), 0.42, 4200.0)
    A.country(col, A.mat_country("green"), flat=900.0)
    _runway_field(col, "dawn", 0.95, 0.5)
    A.runway_lamps(col, RW_L, RW_W)
    A.rect(col, "parallel_taxiway", -RW_L, RW_L, 150, 173, 0.012, A.air(AF.mat_tarmac("dawn_taxi")), 200.0)
    rng = random.Random(8)
    A.trees(col, _belts(rng, [((-900, 330), (900, 350)), ((-1500, 620), (1500, 640)), ((-900, -330), (900, -350)), ((-1760, -300), (-1740, 300))], 10.0) + _ring_trees(rng, 900, 2600, 420, lambda x, y: abs(y) > 320))
    A.grass(col, [(-75, 45, -66, -30.5, 60000), (-100, 60, 31, 60, 26000)])
    A.tower(col, 120, 292, 36.0, lamps=True)
    A.terminal(col, "terminal_dawn", 130, (30, 300, 0), 0.0, night=False)
    A.haze_low(col, 1200.0, (1.0, 0.45, 0.20), 0.48, 0.20)
    A.haze_low(col, 5200.0, (1.0, 0.44, 0.19), 0.54, 0.85)


def _plateau(S, col, scene):
    P.sky(scene, 31.0, 222, 0.050, clouds=0.5, cover=0.22)
    A.set_air((0.50, 0.66, 0.92), 0.50, 33000.0)
    A.country(col, A.mat_country("dry"), flat=1500.0)
    _runway_field(col, "plateau", 1.15)
    A.rect(col, "link_taxiway", -52, -29, -118, -RW_W + 1, 0.012, A.air(AF.mat_tarmac("plateau_taxi")), 80.0)
    o = A.rect(col, "parallel_taxiway", -1500, 1500, -TAXI_W, TAXI_W, 0.0, A.mat_taxiway(TAXI_W, "plateau_taxiway"), 200.0)
    o.location = (0, -128.0, 0.016)
    A.mountains(col, 12000.0, 30000.0, 1700.0, (0.230, 0.165, 0.110), (0.200, 0.185, 0.085), 2.0, 0.30, n_a=2600, n_r=64, soft=True)
    A.runway_lamps(col, RW_L, RW_W, halo=0.01)
    rng = random.Random(12)
    A.trees(col, [(x, y, q * 0.8) for x, y, q in _belts(rng, [((-900, 420), (900, 460)), ((-1500, 900), (1700, 940)), ((-1800, 1500), (1900, 1560))], 13.0) + _ring_trees(rng, 1300, 3800, 420, lambda x, y: abs(y) > 400)])
    A.grass(col, [(-90, -53, -70, -30.5, 26000), (-28, 60, -70, -30.5, 60000), (-75, 60, 31, 62, 26000), (60, 180, -75, -31, 50000), (-100, 480, -328, -235, 60000)], "dry", height=(0.10, 0.34))
    A.terminal(col, "terminal_plateau", 110, (330, 330, 0), 0.0, night=False)
    A.tower(col, 420, 350, 30.0)
    A.big_hangar(col, "hangar_plateau", 210, 345, 0.0, 60, 45, 16, (0.50, 0.47, 0.42))


PITCH_X, PITCH_Y = 46.0, 41.0        # STORAGE: nose to tail, wingtip to wingtip


def _storage(S, col, scene, jets=True):
    P.sky(scene, 15.0, 128, 0.058)
    A.set_air((0.80, 0.70, 0.60), 0.52, 9000.0)
    A.country(col, A.mat_country("sand"), flat=1500.0, n=200)
    A.mountains(col, 9000.0, 17000.0, 1100.0, (0.26, 0.17, 0.12), (0.36, 0.27, 0.18), 5.0, 0.12)
    n_row, n_col = 12, 14                                         # 12 nose-to-tail files of 14? rows along X, columns along Y
    x1, y1 = PITCH_X * n_row / 2 + 26, PITCH_Y * n_col / 2 + 24
    lines = [(-x1, (j - n_col / 2 + 0.5) * PITCH_Y, x1, (j - n_col / 2 + 0.5) * PITCH_Y, 0.15, A.YEL) for j in range(0, n_col)]
    A.rect(col, "storage_apron", -x1, x1, -y1, y1, 0.02, A.mat_apron("apron_storage", 0.40, 7.6, lines, [], 1.06), 80.0)
    tx = A.mat_taxiway(TAXI_W, "old_taxiway")
    for nm, L, at, yaw in (("old_taxiway_a", 5200, (0, -y1 - 60, 0.012), 0.0), ("old_taxiway_b", 1500, (x1 + 70, 120, 0.016), math.pi / 2), ("old_taxiway_c", 2900, (-x1 - 130, 260, 0.014), math.pi / 2 - 0.35), ("old_taxiway_d", 1900, (100, y1 + 110, 0.013), 0.10)):
        o = A.rect(col, nm, -L / 2, L / 2, -TAXI_W, TAXI_W, 0.0, tx, 100.0)
        o.location, o.rotation_euler = at, (0, 0, yaw)
    for nm, a, b in (("link_a", (-120, -y1 - 62), (-120, -y1 + 2)), ("link_b", (150, -y1 - 62), (150, -y1 + 2)), ("link_c", (x1 - 2, 40), (x1 + 72, 40)), ("link_d", (60, y1 - 2), (60, y1 + 108))):
        x0, x2 = sorted((a[0], b[0]))
        y0, y2 = sorted((a[1], b[1]))
        w = 11.0
        A.rect(col, nm, x0 - (w if x0 == x2 else 0), x2 + (w if x0 == x2 else 0), y0 - (w if y0 == y2 else 0), y2 + (w if y0 == y2 else 0), 0.009, A.air(AF.mat_tarmac(nm)), 80.0)
    S["rows"] = []
    if jets:
        kinds = []
        lay = bpy.context.view_layer
        for i, lv in enumerate(("WHITE", "RED", "BLUE", "STRIPES")):
            src = bpy.data.collections.new(f"stored_{lv}")
            bpy.context.scene.collection.children.link(src)
            _jet(src, "MAX", lv, f"stored_{lv}", covers=True, lod="far")
            lay.layer_collection.children[src.name].exclude = True
            kinds.append(src)
        rng = random.Random(21)
        for i in range(n_row):
            for j in range(n_col):
                if (i, j) in ((0, 3), (11, 9), (7, 13)):          # a few empty stands
                    continue
                k = rng.choices(range(4), (6, 3, 3, 2))[0]
                o = bpy.data.objects.new(f"stored_{i:02d}_{j:02d}", None)
                o.instance_type, o.instance_collection = "COLLECTION", kinds[k]
                o.location = ((i - n_row / 2 + 0.5) * PITCH_X + 19.7 + rng.gauss(0, 0.5), (j - n_col / 2 + 0.5) * PITCH_Y + rng.gauss(0, 0.25), 0.02)
                o.rotation_euler = (0, 0, math.radians(rng.gauss(0, 0.6)))
                e2f.link(o, col)
                S["rows"].append(o)
    for i, (x, y, yaw, c) in enumerate(((x1 - 9, -60, 1.6, (0.62, 0.62, 0.60)), (x1 - 12, 52, 1.5, (0.60, 0.60, 0.58)), (-40, -y1 + 9, 0.05, (0.30, 0.31, 0.32)), (x1 + 74, 190, 1.57, (0.62, 0.62, 0.60)))):
        Y.pickup(col, f"truck_{i}", c, (x, y, 0.03), yaw)
    A.big_hangar(col, "hangar_storage", x1 + 190, 330, -math.pi / 2, 70, 50, 17, (0.52, 0.48, 0.42))


def _taxi(S, col, scene):
    P.sky(scene, 42.0, 210, 0.044, clouds=1.0, cover=0.44)
    A.set_air((0.62, 0.71, 0.82), 0.56, 4800.0)
    A.country(col, A.mat_country("green"), flat=900.0)
    A.rect(col, "taxi_shoulder", -900, 900, -TAXI_W - 5, TAXI_W + 5, 0.0, A.air(AF.mat_tarmac("taxi_shoulder")), 150.0)
    A.rect(col, "taxiway", -900, 900, -TAXI_W, TAXI_W, 0.014, A.mat_taxiway(TAXI_W), 150.0)
    o = A.rect(col, "runway", -RW_L, RW_L, -RW_W, RW_W, 0.0, A.mat_runway(RW_L, RW_W, "runway_taxi"), 200.0)
    o.location = (200, RW_TAXI, 0.014)
    for x in (-210.0, 260.0):
        o = A.rect(col, f"exit_{int(x)}", -TAXI_W, TAXI_W, 0, RW_TAXI - RW_W - TAXI_W + 1, 0.0, A.mat_taxiway(TAXI_W, f"exit_{int(x)}", "X", hold=100.0), 60.0)
        o.location = (x, TAXI_W - 0.5, 0.008)
    rng = random.Random(15)
    A.trees(col, _belts(rng, [((-900, 360), (900, 380)), ((-1400, 640), (1400, 660)), ((-900, -260), (900, -280)), ((-980, -250), (-1000, 330))]) + _ring_trees(rng, 950, 2600, 420, lambda x, y: abs(y) > 380))
    A.grass(col, [(-90, 112, -66, -17.2, 150000), (-90, 70, 17.2, 46, 40000)])
    A.terminal(col, "terminal_taxi", 150, (-120, 318, 0), 0.0, night=False)
    A.tower(col, 20, 335, 42.0)
    A.big_hangar(col, "hangar_taxi", 120, 330, 0.0, 74, 50, 19)
    # blue taxiway edge markers
    g = P.Geo()
    for i in range(-14, 15):
        for sy in (-1, 1):
            g.tube((i * 30.0, sy * (TAXI_W + 3.4), 0), (i * 30.0, sy * (TAXI_W + 3.4), 0.30), 0.03, 0, 8)
            Y.rev(g, (i * 30.0, sy * (TAXI_W + 3.4), 0.30), (0, 0, 1), [(0, 0.05), (0.03, 0.06), (0.11, 0.045), (0.13, 0.01)], 12, 1)
    g.finish("taxi_lamps", col, [Y.M("yellow"), e2f.mat_plain("taxi_lens", (0.02, 0.07, 0.55), rough=0.15, **{"Coat Weight": 1.0})], smooth=True)


def _hangar(S, col, scene, night, letter, stamp_word, tags):
    if night:
        e2f.world(scene, (0.020, 0.034, 0.070), 0.30)
    else:
        P.sky(scene, 40.0, 150, 0.050, clouds=1.0, cover=0.40)
    A.set_air((0.62, 0.70, 0.80), 0.55, 4200.0)
    A.rect(col, "hangar_floor", -A.HX, A.HX, -A.HY, A.HY + 1, 0.0, A.mat_floor(), 200.0)
    A.hangar_inside(col, night, (8.0, 32.0) if not night else (16.0, 18.0))
    tt = e2f.empty("turntable_root", (0, 0, 0), col)
    S["turntable"] = tt
    A.turntable(col, tt)
    if not night:
        A.rect(col, "apron_outside", -220, 260, A.HY + 1, A.HY + 130, -0.02, A.mat_apron("apron_hangar", 0.36))
        A.country(col, A.mat_country("green"), zf=lambda x, y: -0.12)
        rng = random.Random(4)
        A.trees(col, _belts(rng, [((-300, 210), (420, 230)), ((-400, 330), (600, 360))]))
        for i, x in enumerate((-32.0, 0.0, 32.0)):               # soft, even light from the ceiling (not seen by the camera)
            li = e2f.area_light(f"ceiling_fill_{i}", (x, -4, A.HH - 0.5), (x, -4, 0), (22, 60), 4200.0, (1.0, 0.97, 0.92), col)
            li.visible_camera = li.visible_glossy = False
        S["placard"], S["stamp"] = A.placard(col, (18.0, -15.0, 0), math.radians(-12), letter, stamp_word)
        S["stamp_home"] = S["stamp"].location.y
        stamp_show(S, True)
    else:
        S["cart"] = A.tool_cart(col, (22.3, -3.4, 0), math.radians(22), tags)
        o = A.work_light(col, (20.3, -5.1, 2.2), (22.2, -3.3, 0.9))
        o.data.use_nodes = True
        nd = e2f.Nodes(o.data.node_tree)
        em = next(n for n in nd.n if n.type == "EMISSION")
        nd.l.new(A.value(nd, "work_on"), em.inputs["Strength"])
        S["work_lamp"] = o
        li = e2f.area_light("night_fill", (10, -18, A.HH - 1), (12, 0, 2), (30, 30), 2400.0, (0.42, 0.58, 1.0), col)
        li.visible_camera = li.visible_glossy = False
        A.dock_stair(col, 15.2, 5.6, -math.pi / 2, 2.4, "nose_stair")


def _collect(S):
    S["val"] = {}
    trees = [m.node_tree for m in bpy.data.materials if m.use_nodes] + [li.node_tree for li in bpy.data.lights if li.use_nodes and li.node_tree]
    for t in trees:
        for n in t.nodes:
            k = n.name.split(".")[0]
            if n.type == "VALUE" and k in NAMES:
                S["val"].setdefault(k, []).append(n.outputs[0])


def build_airport(state="APRON", scene=None, jet=True, dawn=False, night=False, letter="B", stamp="CHOSEN", tags=("", "")):
    """Build one state into the current scene (sky, sun, set, aircraft; no cameras). Returns S: "col", "state", "scene",
    "val", "jet" (STORAGE: none), and what the state adds ("jets", "rows", "turntable", "placard", "stamp", "cart")."""
    if dawn and state == "APRON":
        state = "APRON_DAWN"
    if night and state == "HANGAR":
        state = "HANGAR_NIGHT"
    if state not in VIEWS:
        raise ValueError(state)
    scene = scene or bpy.context.scene
    col = e2f.collection("airport")
    S = {"col": col, "state": state, "scene": scene}
    scene.cycles.transparent_max_bounces = 24
    {"APRON": _apron_day, "APRON_DAWN": _apron_dawn, "GATE": _gate, "DAWN": _dawn, "PLATEAU": _plateau, "TAXI": _taxi}.get(state, lambda *a: None)(S, col, scene)
    if state == "STORAGE":
        _storage(S, col, scene, jet)
    if state.startswith("HANGAR"):
        _hangar(S, col, scene, state == "HANGAR_NIGHT", letter, stamp, tags)
    if jet and state in LIVERY:
        v, lv = LIVERY[state]
        S["jet"] = J = _jet(col, v, lv, "jet")
        S["jets"] = [J]
        if state == "APRON_DAWN":
            J2 = _jet(col, v, lv, "jet_b")
            J2["root"].location = (0, -48.0, 0)
            S["jets"].append(J2)
        if state.startswith("HANGAR"):
            J["root"].location = (TURN_X, 0, 0.012)
            J["root"].parent = S["turntable"]
    _collect(S)
    bpy.context.view_layer.update()
    return S


if __name__ == "__main__":
    import time
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "airport.blend")
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "APRON"
    base = STATE.split(":")[0]                                    # "PLATEAU:move" etc.: a demo of the state's moves
    views = VIEWS[base]
    scene = e2f.reset(frames=max(300, len(views)))
    e2f.cycles(scene, samples=48, threshold=0.03)
    S = build_airport(base, scene)
    if STATE == "PLATEAU:lineup":
        cam = camera("cam_lineup", *views[0][1:])
        e2f.cut_to(scene, cam, 0)
        lineup(S, S["jet"], 0, 105)
    elif STATE.endswith(":move"):
        J = S.get("jet")
        name, *v = views[-1] if base == "PLATEAU" else views[0]
        cam = camera("cam_move", *v)
        e2f.cut_to(scene, cam, 0)
        if base == "PLATEAU":
            takeoff(S, J, 0, 240)
            pan(S, cam, J, 0, 240, (200.0, -330.0, 3.0), (0, 0, 7.0))
        elif base == "DAWN":
            roll(S, J, 0, 150, -60, 65)
            follow(S, cam, J, 0, 150, lead=3.0, base=(-78.5, 0.0, 4.6))
        elif base == "TAXI":
            taxi(S, J, 0, 145)
        elif base == "HANGAR":
            turn(S, 0, 270, 60, -20)
            globals()["stamp"](S, 150)
    else:
        for i, (name, *v) in enumerate(views):
            e2f.cut_to(scene, camera(f"cam_{name}", *v), i)
        if base == "HANGAR":                                      # the stills: three positions of the turntable
            for i, a in enumerate((-24.0, 30.0, 8.0)):
                _key(S["turntable"], "rotation_euler", i, math.radians(a), 2)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT, STATE, [v[0] for v in views], "build %.0f s" % (time.time() - t0), "faces", sum(len(m.polygons) for m in bpy.data.meshes), "values", sorted(S["val"]))
