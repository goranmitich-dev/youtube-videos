"""Solar Superstorm (video 16, photoreal remake): set TABLE, part 1. The Sun-to-Earth track, the three small models of
shot 13 and the brass orrery, on New Glenn's bright model table (used unchanged). Parts are in track_parts.py,
re-exported here: a chapter needs only `import table, track`.

Build one state (one camera per frame 0, 1, ...; STATES / VIEWS at the end of this file):
  bash blender/solarstorm/slot.sh "$B" -b --factory-startup -P blender/solarstorm/track.py -- out/solarstorm/r3d/sets/track/track.blend --state TRACK
  bash blender/solarstorm/podrender.sh out/solarstorm/r3d/sets/track/track.blend out/solarstorm/r3d/sets/track/track 0,1,2,3 50 24

In a chapter file:
    table.build_table(**track.ROOM);  col = e2f.collection("track")
    T = track.track(col, big_text="USUALLY 2–3 DAYS")
    track.set_cloud(T, 0.0, frame=10);  track.set_cloud(T, 0.6, frame=100)
    cam = table.camera("cam", *track.view("full"))          # target, az, dist, height, lens, fstop
Every set_* / orrery_* function sets a state and, with frame=, keys it (default easing; use seq.set_linear on the
moved object for constant speed). Hide or show a part with seq.visible(<its root>, a, b).
t = 0 is the Sun end, 1 the Earth end; x_of(t) = -0.565 + 1.187 t (local x). world_at(t, lane, dz) gives world points.

TRACK. Root at TRACK_AT (0, -0.10, 0); local sizes in meters: walnut base 1.56 long, y -0.118..0.112, top z 0.035; a
midnight-blue enamel back panel with brass stars up to z 0.205; Sun center (-0.660, 0, 0.128) r 0.070; Earth center
(0.668, 0, 0.108) r 0.026; lanes stepped like stairs, back to front: 1 y 0.060 z 0.130, 2 y 0 z 0.100 (its rail
rises 20 mm and bows 12 mm in the middle), 3 y -0.060 z 0.070 (two rods). Lookout post at t = 0.915, y -0.030, craft
z 0.1315: a cloud on lane 3 washes over it. The rule on the front edge reads 0..93 MILLION MILES from t = 0 to 1.
track(col, loc=TRACK_AT, parent=None, name="track", big_text=None, countdown=True, envelope=True, clouds=True,
      beads=True, question=True) -> T, a dict:
    root, sun (dict for set_sun), earth (dict root, ball), lookout (dict for set_craft), ray (root, tip),
    envelope/beads/cloud/fast/question (each a dict with "root"), bar (dict root, ...), plates {name: root}.
    Parts left out by an argument have no key. Everything starts at t = 0, the ray with no length.
set_ray(T, head, tail=0.0, glow=1.0, frame=None)      the white streak from tail to head (hide T["ray"]["root"] and
    T["ray"]["tip"] while it is not used: at head = tail = 0 a tiny bright bead stays at the Sun end; glow=0 also hides it)
set_envelope(T, t, frame=None)                        rides lane 1 just in front of the ray's tip; same t = side by side
set_beads(T, flow, frame=None)                        lane 2: flow = where the first bead is; at 1 it reaches the Earth, beads
    keep coming (64, spaced 0.021) until flow = 2.33; 0 = none. Keys the custom property "flow" of T["beads"]["root"].
set_cloud(T, t, which="cloud"|"fast", glow=None, size=None, frame=None)   lane 3; swells from 0.45 to full size by
    t = 0.4 unless size is given; glow 0..1 (Value "glow" in T[which]["mats"]). The fast one passes in front.
    At t = 0 it stands at the rail's end beside the Sun: hide it until it leaves.
set_question(T, lift, frame=None)                     the "?" tag on the slow cloud: 0 = riding, 1 = 25 cm up; then hide it
set_countdown(T or bar, v, frame=None)                the slide and its lit inlay, 0 = left end, 1 = right end
lane_plate(T, lane, text, t=0.5, h=0.028, name=None) -> dict(root, w)     engraved plate on two posts behind a lane
    (give a name when one lane gets two plates)
big_plate(T, text, x=0.0, h=0.052, name=None) -> dict(root, w)            on top of the back panel
countdown_bar(col, loc, parent=None, name="bar", w=0.90) -> bar           also usable alone, without the track
set_sun(S, glow=None, flash=None, frame=None)         S = T["sun"] or O["sun"]; flash 0..1: its active region flares white
set_craft(c, lamp, frame=None)                        c = T["lookout"] or O["craft"]; signal lamp 0..1, 2 = a flash

SMALL MODELS. helmet / satellite / airliner(col, loc, yaw=0, parent=None, name) -> dict(root, ...), about 0.15, 0.13 and
0.10 m tall. icons(col, loc, parent=None, name="icons", spacing=0.215) -> dict(root, helmet, satellite, airliner).

ORRERY. orrery(col, loc=ORRERY_AT, parent=None, name="orrery") -> O: root, sun, earth, craft, earth_arm, craft_arm,
eruption (root of the wedge), wedge_mat and fan_mat (its volume and its crisp arc and rays; key both through orrery_cloud). Base 0.53 across; the Sun and the orbit at z 0.122, orbit radius 0.222; the ring of months is at
z 0.034. Angles: degrees counterclockwise from +X seen from above; the Earth on July 23, 2012 is at EARTH_DEG = -150
(front left), the spacecraft 121 degrees ahead of it at -29 (front right), as the real one was.
orrery_days(O, d, frame=None, craft=True)             d days after July 23, 2012 (-7 = a week earlier, 6.9 degrees)
orrery_direction(O, deg, frame=None)                  turns the Sun and the cloud's direction; 0 = at the spacecraft
orrery_cloud(O, reach, glow=1.0, frame=None)          the wedge of light: reach 0.17 = at the Sun, 1.0 = at the orbit, 1.25 = the
    most (it is cut off beyond that); Values "reach" and "glow". reach <= 0 puts it out. To launch it, key 0.17 with glow 0, then 1.
orrery_rewind(O, days, frame=None)                    the whole sky `days` earlier: Earth and craft go back along the ring AND the Sun
    turns back by its own spin (25.4 days), so with 7 the cloud's direction swings 99 degrees and the Earth stands in it.
    Earth's own 7 degrees would not reach the path: it is the Sun's turn that matters.
ring_deg(d), orbit_at(deg) -> world point on the orbit.

view(name, t=0.5): full, sun34, earth34, sun, earth, lookout, lane1, lane2, lane3 (these three follow t), bar, icons,
helmet, satellite, airliner, orrery, orrery_top, orrery_low, orrery_earth, orrery_craft. They assume the default locations.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "newglenn"), os.path.join(HERE, "..", "lib")):
    _p = os.path.abspath(_p)
    if _p not in sys.path:
        sys.path.append(_p)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import e2f  # noqa: E402
import table_models as tm  # noqa: E402
import track_parts as tp  # noqa: E402
from track_parts import *  # noqa: E402,F401,F403
from track_parts import P, bare, bm_box, brass, bx, key, mat_glow, midnight, multi, plate, plate_brass, plate_w, pm, set_val, value, walnut  # noqa: E402

rad = math.radians

TRACK_AT = (0.0, -0.10, 0.0)
SUN_X, SUN_Z, SUN_R = -0.660, 0.128, 0.070
EARTH_X, EARTH_Z, EARTH_R = 0.668, 0.108, 0.026
X0, X1 = -0.565, 0.622            # t = 0 and t = 1
LANE_Y = {1: 0.060, 2: 0.0, 3: -0.060}
LANE_Z = {1: 0.130, 2: 0.100, 3: 0.070}
BASE_H = 0.035
T_LOOKOUT = 0.915
BEAD_ARC, BEAD_BOW = 0.020, -0.012   # the rise and the sideways bow of lane 2 at its middle
N_BEADS, BEAD_GAP = 64, 0.021
BAR_W = 0.90
ORRERY_AT = (0.0, -0.12, 0.0)
RING_IN, RING_OUT, ORBIT_R = 0.196, 0.250, 0.222
RING_Z, ORBIT_Z = 0.034, 0.122
EARTH_DEG, CRAFT_AHEAD = -150.0, 121.0
DAY = 360.0 / 365.25
ROOM = dict(lamp=False, key=14.0, key_from=(-1.7, -2.0, 1.9), key_aim=(0.0, 0.0, 0.1), rim=1.4, rim_aim=(0, 0, 0.1), front=False, back=("jars", "cup", "books", "rolls"))


def x_of(t):
    return X0 + (X1 - X0) * t


def lane2_at(t):
    s = min(1.0, max(0.0, t))
    b = 4 * s * (1 - s)
    return x_of(t), LANE_Y[2] + BEAD_BOW * b, LANE_Z[2] + BEAD_ARC * b


# ----------------------------------------------------------------------------- the track


def track(col, loc=TRACK_AT, parent=None, name="track", big_text=None, countdown=True, envelope=True, clouds=True, beads=True, question=True):
    tp.volumes()
    r = tm.root_at(name, loc, 0.0, col, parent)
    m = tm.mats()
    wal, br, ink = walnut(), brass(), m["ink"]
    # base: a walnut plinth with a brass line, brass feet, the back panel of midnight enamel with brass stars
    L, yf, yb = 1.56, -0.118, 0.112
    bx(name + "_foot", (L - 0.03, yb - yf - 0.03, 0.008), (0, (yf + yb) / 2, 0.004), col, pm("shadow_gap", (0.01, 0.01, 0.01), 0.7), r, 0)
    bx(name + "_base", (L, yb - yf, BASE_H - 0.007), (0, (yf + yb) / 2, 0.007 + (BASE_H - 0.007) / 2), col, wal, r, 0.0025)
    bx(name + "_bed", (L - 0.030, yb - yf - 0.045, 0.0016), (0, (yf + yb) / 2 - 0.006, BASE_H + 0.0004), col, midnight(), r, 0.0004)
    bx(name + "_panel", (L, 0.013, 0.170), (0, yb - 0.0065, BASE_H + 0.083), col, wal, r, 0.0025)
    bx(name + "_enamel", (L - 0.026, 0.0020, 0.146), (0, yb - 0.0136, BASE_H + 0.083), col, midnight(), r, 0.0005)
    ye = yb - 0.0150
    for z in (BASE_H + 0.0095, BASE_H + 0.1565):
        bx(f"{name}_trim{z:.2f}", (L - 0.026, 0.0016, 0.0014), (0, ye, z), col, br, r, 0.0002)
    rnd = random.Random(7)

    def stars(bm):
        for _ in range(230):
            x, z, q = rnd.uniform(-L / 2 + 0.02, L / 2 - 0.02), rnd.uniform(BASE_H + 0.016, BASE_H + 0.150), 0.00035 + 0.0009 * rnd.random() ** 3
            v = [bm.verts.new((x + (q if k % 2 == 0 else q * 0.38) * math.cos(math.pi * k / 4), ye + 0.0002, z + (q if k % 2 == 0 else q * 0.38) * math.sin(math.pi * k / 4))) for k in range(8)]
            bm.faces.new(v)
    multi(name + "_stars", stars, col, pm("star_inlay", (0.80, 0.60, 0.28), 0.30, 0.8, 0.10), r)
    # the distance rule: a brass strip let into the front edge, 0 to 93 million miles from t = 0 to t = 1
    zr, hr = 0.0205, 0.0215
    bx(name + "_rule", (L - 0.10, 0.0022, hr), (0, yf, zr), col, plate_brass(), r, 0.0004)

    def ticks(bm):
        for i in range(94):
            h = 0.0085 if i % 10 == 0 else 0.0060 if i % 5 == 0 else 0.0038
            w = 0.00045 if i % 10 == 0 else 0.0003
            x = x_of(i / 93)
            bm_box(bm, x - w, x + w, yf - 0.0014, yf - 0.0010, zr + hr / 2 - 0.0012 - h, zr + hr / 2 - 0.0012)
    multi(name + "_ticks", ticks, col, ink, r)
    for i in range(0, 94, 10):
        tm.label(f"{name}_n{i}", str(i), 0.0092, (x_of(i / 93), yf - 0.0014, zr - 0.0052), col, ink, r, extrude=0.00015)
    tm.label(name + "_unit", "MILLION MILES", 0.0068, (x_of(95.0 / 93) + 0.0385, yf - 0.0014, zr - 0.0048), col, ink, r, extrude=0.00015)
    # end blocks, rails, number plates
    for e, x in (("a", X0 - 0.010), ("b", X1 + 0.010)):
        for n in (1, 2, 3):
            y, z = LANE_Y[n], LANE_Z[n]
            w = 0.013 if n < 3 else 0.036
            bx(f"{name}_post{e}{n}", (0.014, w, z + 0.008 - BASE_H), (x, y, (z + 0.008 + BASE_H) / 2), col, br, r, 0.0012)
            bx(f"{name}_pfoot{e}{n}", (0.026, w + 0.012, 0.004), (x, y, BASE_H + 0.0028), col, br, r, 0.0008)
            if e == "a":
                plate(col, str(n), 0.024, 0.026, r, f"{name}_num{n}", (x + 0.004, y - w / 2 - 0.0015, z - 0.0165), 0.0, 0.021)
    for y in (0.0,):
        tm.rod(name + "_rail1", (X0 - 0.01, LANE_Y[1], LANE_Z[1]), (X1 + 0.01, LANE_Y[1], LANE_Z[1]), 0.0026, col, br, r, 20)
    tm.wire(name + "_rail2", [(X0 - 0.010, LANE_Y[2], LANE_Z[2])] + [lane2_at(i / 48) for i in range(49)] + [(X1 + 0.010, LANE_Y[2], LANE_Z[2])], 0.0024, col, br, r, smooth=False)
    for s in (-1, 1):
        tm.rod(f"{name}_rail3{s}", (X0 - 0.01, LANE_Y[3] + s * 0.012, LANE_Z[3]), (X1 + 0.01, LANE_Y[3] + s * 0.012, LANE_Z[3]), 0.0021, col, br, r, 20)
    for t in (0.33, 0.67):      # slim pillars under the long rails
        x = x_of(t)
        for n in (1, 2, 3):
            z = LANE_Z[n] if n != 2 else lane2_at(t)[2]
            y = LANE_Y[n] if n != 2 else lane2_at(t)[1]
            tm.cyl(f"{name}_pil{t}{n}", 0.0024, BASE_H, z - 0.002, col, br, loc=(x, y, 0), parent=r, seg=16)
            tm.cyl(f"{name}_pilf{t}{n}", 0.008, BASE_H, BASE_H + 0.004, col, br, loc=(x, y, 0), parent=r, seg=28, r1=0.005)
        bx(f"{name}_yoke{t}", (0.005, 0.030, 0.0034), (x, LANE_Y[3], LANE_Z[3] - 0.0034), col, br, r, 0.0008)
    # the Sun in its cup, the Earth on its stand
    tm.vlathe(name + "_suncup", [(BASE_H, 0), (BASE_H, 0.046), (BASE_H + 0.004, 0.046), (BASE_H + 0.008, 0.030), (BASE_H + 0.012, 0.026), (BASE_H + 0.020, 0.030), (BASE_H + 0.032, 0.044), (BASE_H + 0.034, 0.044), (BASE_H + 0.026, 0.030), (BASE_H + 0.024, 0)],
              72, col, [br], loc=(SUN_X, 0, 0), parent=r)
    sun = sun_globe(col, SUN_R, (SUN_X, 0, SUN_Z), r, name + "_sun", 1.6)
    tm.vlathe(name + "_estand", [(BASE_H, 0), (BASE_H, 0.026), (BASE_H + 0.003, 0.026), (BASE_H + 0.007, 0.013), (BASE_H + 0.012, 0.005), (BASE_H + 0.018, 0.0036), (EARTH_Z - EARTH_R * 1.02, 0.0030), (EARTH_Z - EARTH_R * 1.02, 0)],
              56, col, [br], loc=(EARTH_X, 0, 0), parent=r)
    earth = earth_globe(col, EARTH_R, (EARTH_X, 0, EARTH_Z), r, name + "_earth", face_lon=-80)
    T = {"root": r, "col": col, "name": name, "sun": sun, "earth": earth, "plates": {}}
    # the lookout: a brass post with a tiny spacecraft
    lx = x_of(T_LOOKOUT)
    ly = -0.030
    tm.vlathe(name + "_lfoot", [(BASE_H, 0), (BASE_H, 0.011), (BASE_H + 0.0025, 0.011), (BASE_H + 0.007, 0.004), (BASE_H + 0.007, 0)], 40, col, [br], loc=(lx, ly, 0), parent=r)
    tm.cyl(name + "_lpost", 0.0016, BASE_H + 0.006, 0.1255, col, br, loc=(lx, ly, 0), parent=r, seg=16)
    T["lookout"] = small_craft(col, r, name + "_lookout", 0.046, (lx, ly, 0.1315))
    T["lookout"]["root"].rotation_euler = (0, 0, rad(62))
    # lane 1: the ray and the envelope
    ray = tm.root_at(name + "_ray", (X0, LANE_Y[1], LANE_Z[1] + 0.0135), 0.0, col, r)
    core, halo = mat_glow(name + "_ray_m", (1.0, 0.97, 0.92), 8.0), mat_glow(name + "_rayh_m", (0.55, 0.74, 1.0), 0.55, soft=True)
    tm.rod(name + "_ray_core", (0, 0, 0), (1, 0, 0), 0.0009, col, core, ray, 12)
    h = tm.rod(name + "_ray_halo", (0, 0, 0), (1, 0, 0), 0.0062, col, halo, ray, 32)
    tip = tm.ball(name + "_ray_tip", 0.0021, (X0, LANE_Y[1], LANE_Z[1] + 0.0135), col, core, 20, r)
    for o in (h, tip):
        o.visible_shadow = False
    T["ray"] = {"root": ray, "tip": tip, "mats": (core, halo)}
    set_ray(T, 0.0, 0.0)
    if envelope:
        c = tm.root_at(name + "_env", (X0, LANE_Y[1], LANE_Z[1]), 0.0, col, r)
        tm.rod(name + "_env_slider", (-0.007, 0, 0), (0.007, 0, 0), 0.0050, col, br, c, 24)
        tm.rod(name + "_env_arm", (0, 0, 0), (0, -0.0115, 0.004), 0.0014, col, br, c, 10)
        bx(name + "_env_clip", (0.012, 0.0036, 0.004), (0, -0.0120, 0.0052), col, br, c, 0.0006)
        e = tp.envelope(col, c, name + "_envl")
        e.location = (0, -0.0120, 0.0060)
        e.rotation_euler = (rad(-6), 0, 0)
        T["envelope"] = {"root": c}
        set_envelope(T, 0.0)
    if beads:
        _beads(T)
    if clouds:
        T["cloud"] = _cloud(T, "cloud", (1.0, 0.34, 0.035), 3, 0.0115, 0.024, 1.0)
        T["fast"] = _cloud(T, "fast", (1.0, 0.62, 0.17), 11, -0.019, 0.030, 1.05, 0.78)
        set_cloud(T, 0.0)
        set_cloud(T, 0.0, which="fast")
        if question:
            T["question"] = _question(T, T["cloud"])
            set_question(T, 0.0)
    if countdown:
        T["bar"] = countdown_bar(col, (0.0, -0.205, 0.0), r, name + "_bar")
        set_countdown(T, 0.0)
    if big_text:
        big_plate(T, big_text)
    return T


# lane 1


def set_ray(T, head, tail=0.0, glow=1.0, frame=None):
    R = T["ray"]
    head, tail = max(head, tail + 0.0005), tail
    R["root"].location.x = x_of(tail)
    R["root"].scale.x = (X1 - X0) * (head - tail)
    R["tip"].location.x = x_of(head)
    key(R["root"], "location", frame)
    key(R["root"], "scale", frame)
    key(R["tip"], "location", frame)
    for mt in R["mats"]:
        set_val(mt, "glow", glow, frame)


def set_envelope(T, t, frame=None):
    o = T["envelope"]["root"]
    o.location.x = x_of(t) + 0.010
    key(o, "location", frame)


# lane 2


def _beads(T):
    """One steel bead object per bead; drivers on the stream root's property "flow" place them (no keys of their own)."""
    col, r, name = T["col"], T["root"], T["name"]
    s = tm.root_at(name + "_beads", (0, 0, 0), 0.0, col, r)
    s["flow"] = 0.0
    steel = tp.cached("bead", lambda: e2f.mat_metal("trk_bead", (0.74, 0.77, 0.82), 0.10, 0.0))
    first = tm.ball(name + "_bead", 0.0046, (0, 0, 0), col, steel, 24)
    me = first.data
    rnd = random.Random(5)
    for i in range(N_BEADS):
        o = first if i == 0 else e2f.link(bpy.data.objects.new(f"{name}_bead{i}", me), col)
        P(o, s)
        off = i * BEAD_GAP + rnd.uniform(-0.004, 0.004)
        k = rnd.uniform(0.82, 1.08)
        u = f"min(1,max(0,f-{off:.5f}))"
        for path, idx, ex in (("location", 0, f"{X0 - 0.006:.5f}+{X1 - X0 + 0.012:.5f}*{u}"),
                              ("location", 1, f"{LANE_Y[2]:.5f}+{4 * BEAD_BOW:.5f}*{u}*(1-{u})"),
                              ("location", 2, f"{LANE_Z[2] + 0.0068:.5f}+{4 * BEAD_ARC:.5f}*{u}*(1-{u})"),
                              ("scale", 0, None), ("scale", 1, None), ("scale", 2, None)):
            ex = ex or f"{k:.3f}*min(1,max(0.001,60*{u}))*min(1,max(0.001,60*(1-{u})))"
            d = o.driver_add(path, idx).driver
            v = d.variables.new()
            v.name = "f"
            v.targets[0].id = s
            v.targets[0].data_path = '["flow"]'
            d.expression = ex
    T["beads"] = {"root": s}


def set_beads(T, flow, frame=None):
    s = T["beads"]["root"]
    s["flow"] = float(flow)
    s.update_tag()
    if frame is not None:
        s.keyframe_insert('["flow"]', frame=frame)


# lane 3


def _cloud(T, which, color, seed, dy, dz, size, tight=1.0):
    col, name = T["col"], f"{T['name']}_{which}"
    c = tm.root_at(name, (X0, LANE_Y[3], LANE_Z[3]), 0.0, col, T["root"])
    y0 = math.copysign(0.012, dy)
    tm.rod(name + "_slider", (-0.009, y0, 0), (0.009, y0, 0), 0.0044, col, brass(), c, 24)
    tm.rod(name + "_stem", (0, y0, 0.002), (0, dy, dz), 0.0011, col, brass(), c, 10)
    puff = tm.root_at(name + "_puff", (0, dy, dz + 0.010), 0.0, col, c)
    tf = tuft(col, puff, name + "_tuft", color, seed, tight=tight)
    tf["root"].location = (-0.030, 0, 0)
    tf["root"].scale = (size, size, size)
    return {"root": c, "puff": puff, "mats": (tf["mat"], tf["core_mat"])}


def set_cloud(T, t, which="cloud", glow=None, size=None, frame=None):
    C = T[which]
    s = size if size is not None else 0.45 + 0.55 * min(1.0, max(0.0, t) / 0.40)
    C["root"].location.x = x_of(t)
    C["puff"].scale = (s, s, s)
    key(C["root"], "location", frame)
    key(C["puff"], "scale", frame)
    if glow is not None:
        for mt in C["mats"]:
            set_val(mt, "glow", glow, frame)


def _question(T, C, text="?"):
    col, name = T["col"], T["name"] + "_question"
    q = tm.root_at(name, (0.004, 0.0115, 0.060), 0.0, col, C["root"])
    tm.rod(name + "_pin", (0, 0, -0.016), (0, 0, 0.004), 0.0008, col, brass(), q, 8)
    bx(name + "_clip", (0.008, 0.0036, 0.005), (0, 0, 0.003), col, brass(), q, 0.0006)
    tm.tag(col, text, (0, 0, 0.004), 0.030, 0.036, "white_paper", 0.0, 6.0, q, name + "_tag", 0.036, hole=False)
    return {"root": q}


def set_question(T, lift, frame=None):
    q = T["question"]["root"]
    q.location.z = 0.060 + 0.25 * lift
    key(q, "location", frame)


# plates and the countdown bar


def lane_plate(T, lane, text, t=0.5, h=0.028, name=None):
    name = name or f"{T['name']}_lp{lane}"
    size, w = plate_w(text, h)
    x, y, z = (x_of(t), LANE_Y[lane], LANE_Z[lane]) if lane != 2 else lane2_at(t)
    y += {1: 0.017, 2: 0.020, 3: 0.030}[lane]
    z0 = z + (0.0215 if lane == 1 else 0.012)
    r = tm.root_at(name, (x, y, 0), 0.0, T["col"], T["root"])
    for s in (-1, 1):
        px = s * (w / 2 - 0.012)
        tm.cyl(f"{name}_post{s}", 0.0013, BASE_H, z0 + h * 0.7, T["col"], brass(), loc=(px, 0.0028, 0), parent=r, seg=12)
        tm.cyl(f"{name}_pf{s}", 0.006, BASE_H, BASE_H + 0.003, T["col"], brass(), loc=(px, 0.0028, 0), parent=r, seg=24, r1=0.004)
    plate(T["col"], text, w, h, r, name + "_plate", (0, 0, z0), 0.0, size)
    T["plates"][name] = r
    return {"root": r, "w": w}


def big_plate(T, text, x=0.0, h=0.052, name=None):
    name = name or T["name"] + "_big"
    size, w = plate_w(text, h)
    r = tm.root_at(name, (x, 0.106, BASE_H + 0.168), 0.0, T["col"], T["root"])
    for s in (-1, 1):
        px = s * (w / 2 - 0.022)
        tm.cyl(f"{name}_post{s}", 0.0026, 0.0, 0.018 + h * 0.7, T["col"], brass(), loc=(px, 0.0045, 0), parent=r, seg=16)
        tm.cyl(f"{name}_pf{s}", 0.0062, -0.0005, 0.004, T["col"], brass(), loc=(px, 0.0, 0), parent=r, seg=28, r1=0.004)
    plate(T["col"], text, w, h, r, name + "_plate", (0, 0, 0.016), 5.0, size)
    T["plates"][name] = r
    return {"root": r, "w": w}


def countdown_bar(col, loc=(0, 0, 0), parent=None, name="bar", w=BAR_W):
    r = tm.root_at(name, loc, 0.0, col, parent)
    a, b = (-0.026, 0.011), (0.004, 0.036)
    pts = [(-0.026, 0.0), (0.024, 0.0), (0.024, 0.036), b, a]
    P(e2f.prism(name + "_body", pts, -w / 2 - 0.03, w / 2 + 0.03, col, walnut(), 0.0015), r)
    f = tm.root_at(name + "_face", (0, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 0.0, col, r)
    f.rotation_euler = (math.atan2(b[1] - a[1], b[0] - a[0]), 0, 0)
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    bx(name + "_strip", (w + 0.044, d - 0.008, 0.0016), (0, 0, 0.0004), col, plate_brass(), f, 0.0004)
    bx(name + "_slot", (w + 0.010, 0.0090, 0.0008), (0, -0.0040, 0.0011), col, pm("slot", (0.006, 0.006, 0.007), 0.5), f, 0.0)

    def ticks(bm):
        for i in range(49):
            x = -w / 2 + w * i / 48
            q, hh = (0.0005, 0.0066) if i % 12 == 0 else (0.0004, 0.0048) if i % 4 == 0 else (0.0002, 0.0030)
            bm_box(bm, x - q, x + q, 0.0026, 0.0026 + hh, 0.0012, 0.0014)
    multi(name + "_ticks", ticks, col, tm.mats()["ink"], f)
    lit = mat_glow(name + "_lit_m", (1.0, 0.36, 0.030), 1.25)
    s = tm.root_at(name + "_lit", (-w / 2, -0.0040, 0.0016), 0.0, col, f)
    bx(name + "_litbar", (1.0, 0.0052, 0.0006), (0.5, 0, 0), col, lit, s, 0.0)
    k = tm.root_at(name + "_slide", (-w / 2, 0, 0), 0.0, col, f)
    bx(name + "_carriage", (0.016, d - 0.001, 0.0050), (0, -0.0002, 0.0042), col, brass(), k, 0.0010)
    tm.vlathe(name + "_knob", [(0.006, 0), (0.006, 0.0036), (0.010, 0.0030), (0.013, 0.0052), (0.0165, 0.0052), (0.0175, 0.0044), (0.0175, 0)], 36, col, [brass()], loc=(0, -0.0040, 0), parent=k)
    bx(name + "_index", (0.0008, 0.0080, 0.0004), (0, 0.0072, 0.0068), col, tm.mats()["ink"], k, 0.0)
    return {"root": r, "lit": s, "slide": k, "mat": lit, "w": w}


def set_countdown(T, v, frame=None):
    B = T.get("bar", T)
    B["slide"].location.x = B["w"] * (v - 0.5)
    B["lit"].scale.x = max(0.0005, B["w"] * v)
    key(B["slide"], "location", frame)
    key(B["lit"], "scale", frame)


# ----------------------------------------------------------------------------- the orrery


MONTHS = (("JANUARY", 31), ("FEBRUARY", 29), ("MARCH", 31), ("APRIL", 30), ("MAY", 31), ("JUNE", 30), ("JULY", 31), ("AUGUST", 31), ("SEPTEMBER", 30), ("OCTOBER", 31), ("NOVEMBER", 30), ("DECEMBER", 31))
DOY_ZERO = 205    # July 23, 2012 (a leap year); January 1 is day 1


def ring_deg(d):
    """The angle on the ring (degrees, 0 = +X, counterclockwise from above) of the date d days after July 23, 2012."""
    return EARTH_DEG + d * DAY


def gear(col, parent, name, teeth, r, z0, z1, mat, loc=(0, 0), phase=0.0, hole=True):
    pts = []
    for i in range(teeth):
        for q, k in ((-0.30, r * 0.93), (-0.17, r * 1.03), (0.17, r * 1.03), (0.30, r * 0.93)):
            a = 2 * math.pi * (i + q + phase) / teeth
            pts.append((k * math.cos(a), k * math.sin(a)))
    g = tm.slab(name, pts, z0, z1, col, mat, 0.0, parent)
    g.location = (loc[0], loc[1], 0)
    if hole:
        for k in range(5):
            a = 2 * math.pi * k / 5
            tm.cyl(f"{name}_h{k}", r * 0.17, z1 - 0.0002, z1 + 0.0002, col, pm("gear_hole", (0.02, 0.014, 0.008), 0.6), loc=(r * 0.55 * math.cos(a), r * 0.55 * math.sin(a), 0), parent=g, seg=20)
    tm.cyl(name + "_hub", r * 0.20, z1, z1 + 0.0016, col, tm.mats()["steel"], parent=g, seg=20)
    return g


def _fan_coords(nd):
    """(reach, glow, r, signed angle / half angle, z, u = r / front, radial streaks 0..1) of the wedge, whose front is
    an arc a little behind at its sides."""
    M = nd.math
    co = nd.new("ShaderNodeTexCoord").outputs["Object"]
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(co, sep.inputs[0])
    x, y, z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    reach = M("MAXIMUM", value(nd, "reach", 1.0), 0.02)
    glow = value(nd, "glow", 1.0)
    r = M("SQRT", M("ADD", M("MULTIPLY", x, x), M("MULTIPLY", y, y)))
    ang = M("ARCTAN2", y, x)
    phi = M("DIVIDE", ang, rad(HALF_DEG))
    front = M("SUBTRACT", 1.0, M("MULTIPLY", M("MULTIPLY", phi, phi), 0.10))
    u = M("DIVIDE", r, M("MULTIPLY", M("MULTIPLY", reach, ORBIT_R), front))
    cv = nd.new("ShaderNodeCombineXYZ")          # noise that hardly changes with r: rays from the Sun
    nd.set(cv, 0, M("MULTIPLY", ang, 15.0))
    nd.set(cv, 1, M("MULTIPLY", u, 0.9))
    nd.set(cv, 2, M("MULTIPLY", M("DIVIDE", z, M("ADD", r, 0.01)), 7.0))
    streak = nd.ramp(nd.noise(1.0, 3.0, 0.62, cv.outputs[0]), [(0.38, e2f.gray(0.10)), (0.64, e2f.gray(1.0))])
    return reach, glow, r, phi, z, u, streak


def mat_eruption(name="trk_eruption"):
    """The body of the wedge: a small glowing volume with a denser, brighter front and rays inside. Values: "reach"
    (its front, 1 = the Earth's orbit), "glow"."""
    mat, nd, out = bare(name)
    M = nd.math
    reach, glow, r, phi, z, u, streak = _fan_coords(nd)
    body = nd.ramp(u, [(0.0, e2f.gray(0.03)), (0.35, e2f.gray(0.07)), (0.80, e2f.gray(0.20)), (0.89, e2f.gray(0.30)), (0.955, e2f.gray(1.0)), (1.0, e2f.gray(0.0))])
    rim = nd.ramp(u, [(0.86, e2f.gray(0.0)), (0.95, e2f.gray(1.0))])
    ap = M("ABSOLUTE", phi)
    side = nd.ramp(ap, [(0.90, e2f.gray(1.0)), (1.0, e2f.gray(0.0))])
    nose = M("SQRT", M("SUBTRACT", 1.02, M("POWER", M("MINIMUM", u, 1.0), 9.0)))
    zz = M("DIVIDE", M("ABSOLUTE", z), M("MULTIPLY", M("ADD", M("MULTIPLY", r, 0.16), 0.004), nose))
    lay = nd.ramp(zz, [(0.25, e2f.gray(1.0)), (0.98, e2f.gray(0.0))])
    s_ = nd.mixf(rim, streak, M("ADD", 0.55, M("MULTIPLY", streak, 0.45)))
    k = M("MULTIPLY", M("MULTIPLY", M("MULTIPLY", body, side), M("MULTIPLY", lay, s_)), glow)
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", nd.mix(rim, e2f.rgba(1.0, 0.27, 0.018), e2f.rgba(1.0, 0.56, 0.12)))
    nd.set(em, "Strength", M("MULTIPLY", k, 50.0))
    ab = nd.new("ShaderNodeVolumeAbsorption", inputs={"Color": e2f.rgba(0.72, 0.28, 0.04)})
    nd.set(ab, "Density", M("MULTIPLY", k, 85.0))
    add = nd.new("ShaderNodeAddShader")
    nd.l.new(em.outputs[0], add.inputs[0])
    nd.l.new(ab.outputs[0], add.inputs[1])
    nd.l.new(add.outputs[0], out.inputs["Volume"])
    return mat


def mat_fan(name="trk_fan"):
    """The crisp drawing inside the wedge, on a see-through sheet through its middle: the bright arc of the front, the
    two rays at its sides, fine rays between. The same Values as mat_eruption."""
    mat, nd, out = bare(name)
    M = nd.math
    reach, glow, r, phi, z, u, streak = _fan_coords(nd)
    ap = M("ABSOLUTE", phi)
    arc = nd.ramp(u, [(0.88, e2f.gray(0.0)), (0.955, e2f.gray(0.35)), (0.972, e2f.gray(1.0)), (0.982, e2f.gray(1.0)), (0.998, e2f.gray(0.0))])
    inside = nd.ramp(u, [(0.12, e2f.gray(0.0)), (0.40, e2f.gray(0.35)), (0.95, e2f.gray(1.0)), (0.99, e2f.gray(0.0))])
    side = nd.ramp(ap, [(0.90, e2f.gray(0.0)), (0.965, e2f.gray(1.0)), (0.975, e2f.gray(1.0)), (1.0, e2f.gray(0.0))])
    keep = nd.ramp(ap, [(0.965, e2f.gray(1.0)), (1.0, e2f.gray(0.0))])
    fine = M("MULTIPLY", M("POWER", streak, 2.0), 0.20)
    a = M("MAXIMUM", M("MULTIPLY", arc, 0.95), M("MULTIPLY", inside, M("MAXIMUM", M("MULTIPLY", side, 0.60), fine)))
    a = M("MULTIPLY", M("MULTIPLY", a, keep), M("MINIMUM", glow, 1.0))
    em = nd.new("ShaderNodeEmission")
    nd.set(em, "Color", nd.mix(arc, e2f.rgba(1.0, 0.42, 0.055), e2f.rgba(1.0, 0.80, 0.42)))
    nd.set(em, "Strength", M("MULTIPLY", nd.mixf(arc, 1.6, 3.4), glow))
    mix = nd.new("ShaderNodeMixShader")
    nd.set(mix, 0, a)
    nd.l.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    nd.l.new(em.outputs[0], mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


HALF_DEG = 36.0


def orrery(col, loc=ORRERY_AT, parent=None, name="orrery"):
    r = tm.root_at(name, loc, 0.0, col, parent)
    br, wal, ink = brass(), tp.turned(), tm.mats()["ink"]
    tp.volumes()
    # the turned base, the enamel sky, the engraved ring of the year
    tm.vlathe(name + "_base", [(0.0, 0), (0.0, 0.246), (0.004, 0.252), (0.012, 0.262), (0.022, 0.264), (0.028, 0.258), (0.030, 0.255), (0.030, 0)], 160, col, [wal], parent=r)
    tm.cyl(name + "_sky", RING_IN + 0.001, 0.028, 0.0312, col, midnight(), parent=r, seg=160)
    tm.vlathe(name + "_ring", [(0.029, RING_IN), (RING_Z - 0.0008, RING_IN), (RING_Z, RING_IN + 0.0008), (RING_Z, RING_OUT - 0.0008), (RING_Z - 0.0008, RING_OUT), (0.029, RING_OUT)], 200, col, [plate_brass()], parent=r)
    rnd = random.Random(12)

    def stars(bm):
        for _ in range(170):
            a, q = rnd.uniform(0, 6.283), 0.00045 + 0.0011 * rnd.random() ** 3
            d = math.sqrt(rnd.uniform(0.05 ** 2, 0.190 ** 2))
            x, y = d * math.cos(a), d * math.sin(a)
            bm.faces.new([bm.verts.new((x + (q if k % 2 == 0 else q * 0.38) * math.cos(math.pi * k / 4), y + (q if k % 2 == 0 else q * 0.38) * math.sin(math.pi * k / 4), 0.0314)) for k in range(8)])
    multi(name + "_stars", stars, col, pm("star_inlay", (0.80, 0.60, 0.28), 0.30, 0.8, 0.10), r)
    zt = RING_Z + 0.0001

    def ticks(bm):
        doy, starts = 1, {}
        for mname, n in MONTHS:
            starts[doy] = n
            for k in range(n):
                a = rad(ring_deg(doy + k - DOY_ZERO - 0.0))
                rot = Matrix.Rotation(a, 4, "Z")
                r0, w = (RING_IN + 0.002, 0.00036) if k == 0 else (RING_OUT - 0.0125, 0.00026) if k in (9, 19) else (RING_OUT - 0.0085, 0.00016)
                bm_box(bm, r0, RING_OUT - 0.0022, -w, w, zt, zt + 0.0002, rot)
            doy += n
    multi(name + "_ticks", ticks, col, ink, r)
    for i, q in enumerate((RING_OUT - 0.0020, RING_OUT - 0.0140, RING_IN + 0.0022)):
        tm.tube(f"{name}_line{i}", q - 0.00018, q + 0.00018, zt, zt + 0.0002, col, ink, parent=r, seg=200)
    doy = 1
    for mname, n in MONTHS:      # names bent round the ring, read from outside
        mid = ring_deg(doy + n / 2 - DOY_ZERO)
        size, rr = 0.0132, 0.2095
        step = size * 0.80 / rr
        for j, ch in enumerate(mname):
            a = rad(mid) + step * (j - (len(mname) - 1) / 2)
            tm.label(f"{name}_{mname}{j}", ch, size, (rr * math.cos(a), rr * math.sin(a), zt), col, ink, r, yaw=math.degrees(a) + 90, pitch=0.0, extrude=0.0002)
        doy += n
    # the column, its gears, the Sun
    tm.vlathe(name + "_col", [(0.031, 0), (0.031, 0.030), (0.034, 0.030), (0.037, 0.024), (0.041, 0.012), (0.046, 0.0085), (0.076, 0.0085), (0.080, 0.013), (0.083, 0.021), (0.0845, 0.021), (0.082, 0.011), (0.081, 0)], 64, col, [br], parent=r)
    spin = tm.root_at(name + "_spin", (0, 0, 0), 0.0, col, r)
    gear(col, spin, name + "_g0", 48, 0.034, 0.0430, 0.0455, br)
    gear(col, r, name + "_g1", 20, 0.0145, 0.0430, 0.0455, plate_brass(), (0.049 * math.cos(rad(-62)), 0.049 * math.sin(rad(-62))), 0.35)
    gear(col, r, name + "_g2", 30, 0.0215, 0.0395, 0.0418, br, (0.060 * math.cos(rad(70)), 0.060 * math.sin(rad(70))), 0.2)
    for i, a, q in ((1, -62, 0.049), (2, 70, 0.060)):
        tm.cyl(f"{name}_arbor{i}", 0.0024, 0.031, 0.050, col, tm.mats()["steel"], loc=(q * math.cos(rad(a)), q * math.sin(rad(a)), 0), parent=r, seg=16)
    sun = sun_globe(col, 0.036, (0, 0, ORBIT_Z), r, name + "_sun", 0.55)

    def arm(nm, z, carry):
        a = tm.root_at(f"{name}_{nm}", (0, 0, 0), 0.0, col, r)
        tm.tube(f"{name}_{nm}_sleeve", 0.0085, 0.0130, z - 0.0045, z + 0.0045, col, br, parent=a, seg=40)
        tm.rod(f"{name}_{nm}_rod", (0.011, 0, z), (ORBIT_R - 0.004, 0, z), 0.0024, col, br, a, 16)
        tm.rod(f"{name}_{nm}_tail", (-0.011, 0, z), (-0.052, 0, z), 0.0020, col, br, a, 16)
        tm.ball(f"{name}_{nm}_weight", 0.0068, (-0.054, 0, z), col, br, 28, a)
        tm.vlathe(f"{name}_{nm}_boss", [(z - 0.007, 0), (z - 0.007, 0.0042), (z - 0.004, 0.0056), (z + 0.004, 0.0056), (z + 0.007, 0.0034), (carry, 0.0016), (carry, 0)], 28, col, [br], loc=(ORBIT_R, 0, 0), parent=a)
        blue = pm("blued", (0.018, 0.035, 0.110), 0.22, 0.85)
        tm.cyl(f"{name}_{nm}_drop", 0.0014, RING_Z + 0.0020, z - 0.006, col, br, loc=(ORBIT_R, 0, 0), parent=a, seg=14)
        # the pointer: a blued steel needle just above the day marks
        tm.slab(f"{name}_{nm}_needle", [(ORBIT_R - 0.0025, -0.0022), (ORBIT_R + 0.004, -0.0034), (RING_OUT - 0.0035, -0.0003), (RING_OUT - 0.0035, 0.0003), (ORBIT_R + 0.004, 0.0034), (ORBIT_R - 0.0025, 0.0022)], RING_Z + 0.0010, RING_Z + 0.0022, col, blue, 0.0, a)
        return a
    ea = arm("earth_arm", 0.066, ORBIT_Z - 0.0205)
    earth = earth_globe(col, 0.0185, (ORBIT_R, 0, ORBIT_Z), ea, name + "_earth", face_lon=-80)
    ca = arm("craft_arm", 0.056, ORBIT_Z - 0.0060)
    craft = small_craft(col, ca, name + "_craft", 0.040, (ORBIT_R, 0, ORBIT_Z))
    # the cloud: a wedge of warm light (a small volume), turned with the Sun
    w = tm.root_at(name + "_erupt", (0, 0, ORBIT_Z), 0.0, col, r)

    def wedge(bm):
        r0, r1, n = 0.037, 0.315, 20
        rows = []
        for q in (r0, r1):
            hz = 0.21 * q + 0.006
            rows.append([[bm.verts.new((q * math.cos(rad(HALF_DEG * 1.20 * (2 * i / n - 1))), q * math.sin(rad(HALF_DEG * 1.20 * (2 * i / n - 1))), s * hz)) for i in range(n + 1)] for s in (-1, 1)])
        (ib, it), (ob, ot) = rows
        for i in range(n):
            bm.faces.new((ib[i], ib[i + 1], ob[i + 1], ob[i]))
            bm.faces.new((it[i + 1], it[i], ot[i], ot[i + 1]))
            bm.faces.new((ob[i], ob[i + 1], ot[i + 1], ot[i]))
            bm.faces.new((ib[i + 1], ib[i], it[i], it[i + 1]))
        for i in (0, n):
            bm.faces.new((ib[i], ob[i], ot[i], it[i]))
    vm = mat_eruption()
    vol = multi(name + "_wedge", wedge, col, vm, w)
    vol.visible_shadow = False
    fm = mat_fan()

    def fan(bm):
        n, q0, q1 = 40, 0.037, 0.312
        for tilt in (0.0,):
            e = [[bm.verts.new((q * math.cos(rad(HALF_DEG * (2 * i / n - 1))), q * math.sin(rad(HALF_DEG * (2 * i / n - 1))), q * tilt)) for i in range(n + 1)] for q in (q0, q1)]
            for i in range(n):
                bm.faces.new((e[0][i], e[1][i], e[1][i + 1], e[0][i + 1]))
    sheet = multi(name + "_fan", fan, col, fm, w)
    for f in ("visible_shadow", "visible_diffuse"):
        setattr(sheet, f, False)
    O = {"root": r, "col": col, "fan": sheet, "fan_mat": fm, "sun": sun, "earth": earth, "earth_arm": ea, "craft_arm": ca, "craft": craft, "eruption": w, "wedge": vol, "wedge_mat": vm, "spin": spin}
    orrery_days(O, 0)
    orrery_direction(O, 0)
    orrery_cloud(O, 0.0)
    return O


def orrery_days(O, d, frame=None, craft=True):
    O["earth_arm"].rotation_euler = (0, 0, rad(ring_deg(d)))
    key(O["earth_arm"], "rotation_euler", frame, 2)
    if craft:
        O["craft_arm"].rotation_euler = (0, 0, rad(ring_deg(d) + CRAFT_AHEAD))
        key(O["craft_arm"], "rotation_euler", frame, 2)
    O["spin"].rotation_euler = (0, 0, rad(ring_deg(d) * 1.0))
    key(O["spin"], "rotation_euler", frame, 2)


def orrery_direction(O, deg, frame=None):
    a = EARTH_DEG + CRAFT_AHEAD + deg
    O["eruption"].rotation_euler = (0, 0, rad(a))
    O["sun"]["root"].rotation_euler = (0, 0, rad(a + 32.0))       # the active region sits at -32 degrees on the ball
    key(O["eruption"], "rotation_euler", frame, 2)
    key(O["sun"]["root"], "rotation_euler", frame, 2)


def orrery_cloud(O, reach, glow=1.0, frame=None):
    if reach <= 0:
        glow = 0.0
    for mt in (O["wedge_mat"], O["fan_mat"]):
        set_val(mt, "reach", max(0.02, reach), frame)
        set_val(mt, "glow", glow, frame)


def orrery_rewind(O, days, frame=None):
    """Everything `days` earlier: the Earth and the spacecraft along the ring, and the Sun (with the cloud's
    direction) turned back by its own rotation, once in 25.4 days."""
    orrery_days(O, -days, frame)
    orrery_direction(O, -360.0 * days / 25.4, frame)


# ----------------------------------------------------------------------------- views


def world_at(t, lane=3, dz=0.0):
    """World (x, y, z) of a point on a lane, for a track at TRACK_AT."""
    x, y, z = (x_of(t), LANE_Y[lane], LANE_Z[lane]) if lane != 2 else lane2_at(t)
    return x + TRACK_AT[0], y + TRACK_AT[1], z + TRACK_AT[2] + dz


def orbit_at(deg, radius=ORBIT_R):
    return ORRERY_AT[0] + radius * math.cos(rad(deg)), ORRERY_AT[1] + radius * math.sin(rad(deg)), ORRERY_AT[2] + ORBIT_Z


def view(name, t=0.5):
    """(target, az, dist, height, lens, fstop) for table.camera(). The "token" views follow t."""
    tx, ty, _ = TRACK_AT
    v = {
        "full": ((tx, ty - 0.075, 0.030), 90, 2.10, 0.92, 50, 1.6),
        "sun34": ((tx - 0.30, ty - 0.02, 0.085), 137, 1.05, 0.30, 42, 2.8),
        "earth34": ((tx + 0.36, ty - 0.02, 0.080), 48, 1.02, 0.30, 42, 2.8),
        "sun": ((tx - 0.575, ty - 0.02, 0.095), 100, 0.80, 0.22, 50, 3.2),
        "earth": ((tx + 0.600, ty - 0.02, 0.085), 82, 0.62, 0.17, 50, 4.0),
        "lookout": ((tx + 0.575, ty - 0.025, 0.115), 70, 0.42, 0.10, 50, 5.6),
        "lane1": ((x_of(t) + tx, ty + 0.05, 0.115), 98, 0.78, 0.20, 50, 3.2),
        "lane2": ((x_of(t) + tx, ty, 0.095), 104, 0.72, 0.22, 50, 3.2),
        "lane3": ((x_of(t) + tx, ty - 0.05, 0.090), 100, 0.66, 0.17, 50, 3.2),
        "bar": ((tx, ty - 0.13, 0.050), 94, 1.55, 0.50, 50, 2.0),
        "icons": ((0.0, -0.12, 0.060), 90, 1.02, 0.24, 50, 2.8),
        "helmet": ((-0.215, -0.12, 0.080), 86, 0.50, 0.08, 50, 4.0),
        "satellite": ((0.0, -0.12, 0.085), 96, 0.55, 0.12, 50, 4.0),
        "airliner": ((0.215, -0.12, 0.055), 92, 0.52, 0.22, 50, 4.0),
        "orrery": ((0.0, -0.16, 0.050), 92, 1.02, 0.52, 50, 2.8),
        "orrery_top": ((0.0, -0.165, 0.03), 90, 0.42, 1.24, 50, 4.0),
        "orrery_low": ((0.0, -0.13, 0.085), 97, 1.00, 0.10, 50, 2.8),
        "orrery_earth": ((orbit_at(EARTH_DEG)[0] + 0.02, orbit_at(EARTH_DEG)[1], 0.075), 118, 0.46, 0.20, 50, 5.6),
        "orrery_craft": ((orbit_at(EARTH_DEG + CRAFT_AHEAD)[0] - 0.02, orbit_at(EARTH_DEG + CRAFT_AHEAD)[1], 0.100), 58, 0.48, 0.16, 50, 5.6),
    }
    return v[name]


# ----------------------------------------------------------------------------- states


def _room(**over):
    from table import build_table
    args = dict(ROOM)
    args.update(over)
    build_table(**args)
    return e2f.collection("track")


def state_track():
    T = track(_room(), big_text=None)
    set_ray(T, 0.62, 0.0)
    set_envelope(T, 0.62)
    set_beads(T, 0.80)
    set_cloud(T, 0.34)
    set_cloud(T, 0.16, which="fast")
    set_countdown(T, 0.34)
    return T


def state_lane1():
    T = track(_room(), countdown=False)
    lane_plate(T, 1, "8 MINUTES", 0.18)
    set_ray(T, 0.36, 0.0)
    set_envelope(T, 0.36)
    set_cloud(T, 0.62, glow=0.0)
    for k in ("cloud", "fast"):
        for o in [T[k]["root"]] + list(T[k]["root"].children_recursive):
            o.hide_render = True
    return T


def state_lane2():
    T = track(_room(), countdown=False, clouds=False)
    set_beads(T, 0.72)
    set_envelope(T, 1.0)
    lane_plate(T, 2, "WITHIN THE HOUR", 0.74)
    return T


def state_lane3():
    T = track(_room(), countdown=False)
    big_plate(T, "USUALLY 2–3 DAYS", 0.0)
    set_beads(T, 0.0)
    set_envelope(T, 1.0)
    set_cloud(T, 0.52)
    set_cloud(T, 0.455, which="fast")
    return T


def state_lookout():
    T = track(_room(), countdown=False)
    set_beads(T, 0.0)
    set_envelope(T, 1.0)
    set_cloud(T, 0.80)
    for o in [T["fast"]["root"]] + list(T["fast"]["root"].children_recursive):
        o.hide_render = True
    return T


def state_icons():
    return icons(_room(key_aim=(0, -0.1, 0.05), back=("jars", "cup", "books", "chest", "rolls")), (0.0, -0.12, 0.0))


def state_orrery():
    O = orrery(_room(key_aim=(0, -0.1, 0.05), back=("jars", "cup", "rolls")))
    orrery_cloud(O, 0.0)
    return O


def state_hit():
    O = orrery(_room(key_aim=(0, -0.1, 0.05), back=("jars", "cup", "rolls")))
    orrery_cloud(O, 1.15)
    set_craft(O["craft"], 1.0)
    return O


def state_rewind():
    O = orrery(_room(key_aim=(0, -0.1, 0.05), back=("jars", "cup", "rolls")))
    orrery_rewind(O, 7)
    orrery_cloud(O, 1.15)
    return O


STATES = {"TRACK": state_track, "LANE1": state_lane1, "LANE2": state_lane2, "LANE3": state_lane3, "LOOKOUT": state_lookout, "ICONS": state_icons,
          "ORRERY": state_orrery, "ORRERY_HIT": state_hit, "ORRERY_REWIND": state_rewind}
VIEWS = {     # state: [(view name, (target, az, dist, height above target, lens, fstop))]
    "TRACK": [("full", view("full")), ("sun34", view("sun34")), ("earth34", view("earth34")), ("bar", view("bar"))],
    "LANE1": [("ray", view("lane1", 0.24)), ("sun", view("sun"))],
    "LANE2": [("beads", view("lane2", 0.62)), ("arrive", view("earth"))],
    "LANE3": [("clouds", view("lane3", 0.49)), ("wide", ((0.05, -0.12, 0.09), 104, 1.25, 0.32, 50, 2.4))],
    "LOOKOUT": [("lookout", view("lookout")), ("earth", view("earth"))],
    "ICONS": [("icons", view("icons")), ("helmet", view("helmet")), ("satellite", view("satellite")), ("airliner", view("airliner"))],
    "ORRERY": [("orrery", view("orrery")), ("low", view("orrery_low")), ("earth", view("orrery_earth"))],
    "ORRERY_HIT": [("hit", view("orrery")), ("top", view("orrery_top")), ("low", view("orrery_low")), ("craft", view("orrery_craft"))],
    "ORRERY_REWIND": [("rewind", view("orrery")), ("top", view("orrery_top"))],
}


if __name__ == "__main__":
    import time

    import table
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0]) if argv else os.path.abspath(os.path.join(HERE, "..", "..", "out", "solarstorm", "r3d", "sets", "track", "track.blend"))
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "TRACK"
    views = VIEWS[STATE]
    scene = e2f.reset(frames=len(views))
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    STATES[STATE]()
    for i, (name, v) in enumerate(views):
        e2f.cut_to(scene, table.camera(f"cam_{name}", *v), i)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "views", [v[0] for v in views], f"build {time.time() - t0:.1f}s", flush=True)
