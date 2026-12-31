"""Titan (video 15, photoreal remake), chapter 7 "A safety system, read the wrong way": shots 79-92, video frames
11064-12939 (1876 frames).

Frames here are chapter-local (0 = video frame 11064; see seq.py). Six scenes, one .blend each:
  lab_monitor   LAB SENSORS, the sensors, the cables and the rack       shots 79-84 (showpiece: ONE camera, no cut)
  desk_subtle   DESK, a card                                            shot 85
  lab_plots     LAB BENCH, two monitors with strain plots               shots 86, 87, 88
  sea_ship      SEA SHIP_GRAY, the support ship and the launch platform shot 89
  lab_bolts     LAB HULL, the front dome: 4 bolts, then all 18          shots 90, 92 (showpiece)
  sea_ramp      SEA RAMP, the loose dome slides down the stern ramp     shot 91 (showpiece)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch07.py -- --list
  bash blender/titan/slot.sh bash blender/titan/previs.sh ch07 --stills --scene lab_monitor --jobs 1

On-screen words are the timeline's `text` strings; a long line may be broken in two, the words stay the same.
Added to the sets here: small lights that run up the sensor cables, sound rings on the hull (83), colored light from the
signal tower, shanks and a brass finish for the dome's bolts, axis words on the plot screens (words of the
storyboard: STRAIN, TIME, DEPTH).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import pose  # noqa: E402
import e2f  # noqa: E402

CH = seq.chapter(7)
S = CH.shot
W = CH.W
rad = math.radians


# ============================================================================= helpers


def split_after(text, *words):
    """Break one line of on-screen text after each of these words (the words themselves stay as they are)."""
    out, rest = [], text
    for w in words:
        i = rest.index(w) + len(w)
        out.append(rest[:i].strip())
        rest = rest[i:].strip()
    return out + ([rest] if rest else [])


def lamp_look(mat, base, color, strength):
    """Set a lamp material's dark color, glow color and full strength (its Value node "glow" still runs 0..1)."""
    nt = mat.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Emission Color"].default_value = (*color, 1)
    mul = b.inputs["Emission Strength"].links[0].from_node
    next(i for i in mul.inputs if not i.is_linked and i.enabled).default_value = strength


def dim_screens(M, keys, k):
    """Turn down displays in the background, so that words can stand in front of them."""
    for key in keys:
        nt = M[key].node_tree
        for n in [n for n in nt.nodes if n.type == "EMISSION"]:
            sock = n.inputs["Strength"]
            if sock.links:
                mul = nt.nodes.new("ShaderNodeMath")
                mul.operation = "MULTIPLY"
                mul.inputs[1].default_value = k
                nt.links.new(sock.links[0].from_socket, mul.inputs[0])
                nt.links.new(mul.outputs[0], sock)
            else:
                sock.default_value *= k


def fade_mat(name, color, strength):
    """An even glow with a see-through amount: returns (material, the 0..1 opacity socket)."""
    m = seq.flat_mat(name, color, strength, alpha=0.5)
    mix = next(n for n in m.node_tree.nodes if n.type == "MIX_SHADER")
    mix.inputs[0].default_value = 0.0
    return m, mix.inputs[0]


# ============================================================================= lab_monitor: shots 79-84, one move


def cable_beads(col, root, waves):
    """Points of light that leave every sensor and run up its cable, over the hull and along the loom toward the rack."""
    import hull
    R = hull.R_OUT + 0.0095
    spots = [(x, th, "ac") for th in hull.AC_TH for x in hull.AC_X] + [(x, th, "sg") for th in hull.SG_TH for x in hull.SG_X]
    mats = {"ac": seq.flat_mat("bead_ac", (0.10, 0.70, 1.0), 5.0), "sg": seq.flat_mat("bead_sg", (1.0, 0.50, 0.08), 4.0)}
    mesh = {}
    for k, m in mats.items():
        o = e2f.lathe("bead_" + k, [(-0.011, 0), (-0.008, 0.008), (0, 0.011), (0.008, 0.008), (0.011, 0)], 12, col, [m])
        mesh[k] = o.data
        bpy.data.objects.remove(o)
    for w, f0 in enumerate(waves):
        for i, (x, deg, kind) in enumerate(spots):
            th0 = rad(deg)
            lane = rad(24.0) + 0.0085 * i / hull.R_OUT
            xc = x + (0.040 if deg < -70 else 0.0 if kind == "sg" else 0.026 * (1 if deg > -30 else -1))
            start = th0 + 0.075
            pts = [hull._surf(xc, start + (lane - start) * q / 8, R) for q in range(9)]
            n = max(1, int(abs(xc + 1.06) / 0.25))
            pts += [hull._surf(xc + (-1.06 - xc) * q / n, lane, R) for q in range(1, n + 1)]
            o = e2f.link(bpy.data.objects.new(f"bead_{w}_{i}", mesh[kind]), col)
            o.parent = root
            seq.camera_only(o)
            f, prev, ks = f0 + (i * 7) % 11, pts[0], []
            for p in pts:
                f += (p - prev).length / 0.030           # 3 cm a frame
                ks.append((f, tuple(p)))
                prev = p
            seq.keys(o, "location", ks, linear=True)
            e2f.visible(o, int(ks[0][0]), int(ks[-1][0]) + 1, children=False)


def sound_rings(col, H, sensors, hits):
    """hits = [(frame, sensor number)]: a thin ring spreads on the hull round that microphone, and its light flares."""
    for j, (f, k) in enumerate(hits):
        o = sensors["acoustic"][k - 1]
        m, a = fade_mat(f"ring_{j}", (0.25, 0.80, 1.0), 2.4)
        for q in range(2):
            r = e2f.lathe(f"ring_{j}_{q}", [(0.016, 0.91), (0.016, 1.0), (0.0165, 1.0), (0.0165, 0.91)], 64, col, [m])
            r.parent = o.parent
            r.location, r.rotation_euler = o.location, o.rotation_euler
            seq.camera_only(r)
            g = f + q * 7
            for fr, s in ((g, 0.050), (g + 24, 0.24)):
                e2f.key(r, "scale", fr, (1.0, s, s))
            e2f.visible(r, g, g + 24, children=False)
        seq.socket_keys(a, [(f - 1, 0.0), (f + 2, 0.95), (f + 12, 0.7), (f + 25, 0.0)])


def scene_lab_monitor(scene):
    import hull
    import lab
    import lab_parts as lp
    L = lab.build_lab("SENSORS")
    M, R, col = L["M"], L["rack"], L["col"]
    dim_screens(M, ("scr_dim", "scr_dim2"), 0.16)
    dim_screens(M, [k for k in M if k.startswith("scr_") and k not in ("scr_dim", "scr_dim2", "scr_off", "scr_bars")], 0.45)
    s79, s80, s81, s82, s83, s84 = (S(n) for n in range(79, 85))
    abort = s81.beats[0]

    # ---- the sensors light up from the front of the cylinder to the back, then the kind being named stands out
    lights = [(f"h_ac_{k}", hull.AC_X[(k - 1) % 4], "ac") for k in range(1, 9)] + [(f"h_sg_{k}", hull.SG_X[(k - 1) % 8], "sg") for k in range(1, 17)]
    f8, f16, f_go = W("eight", s80.a), W("sixteen", s80.a), W("measuring", s80.a)
    hits = [(f, k) for f, k in ((W("sounds", s83.a) + 6, 5), (W("surface", s83.a), 1), (W("weren't", s83.a), 2), (W("counted", s83.a) + 4, 5), (W("all", s83.a) - 5, 1))]
    for key, x, kind in lights:
        on = s79.a + 6 + (1.0 - x) / 2.0 * 44
        ks = [(0, 0.0), (on, 0.0), (on + 3, 1.7), (on + 14, 1.0), (f8 - 4, 1.0)]
        mine, other = (f8, f16) if kind == "ac" else (f16, f8)
        order = (1.0 - x) / 2.0 * 30
        if kind == "ac":
            ks += [(f8 + order, 1.0), (f8 + order + 4, 2.4), (f8 + order + 20, 1.5), (f16 - 4, 1.5), (f16 + 12, 0.6)]
        else:
            ks += [(f8 + 10, 0.18), (f16 + order * 0.8, 0.18), (f16 + order * 0.8 + 4, 2.2), (f16 + order * 0.8 + 22, 1.4)]
        ks += [(s81.a, 1.0), (s83.a - 30, 0.5 if kind == "ac" else 0.25)]
        if kind == "ac":
            for f, k in hits:
                if key == f"h_ac_{k}":
                    ks += [(f - 1, 0.5), (f + 2, 3.0), (f + 18, 0.5)]
        seq.val_keys(M[key], "glow", sorted(ks))
    cable_beads(col, L["sensors"]["root"], (f8 + 30, f8 + 62, f16 + 6, f16 + 38))
    sound_rings(col, M, L["sensors"], hits)

    # ---- the wall turns clear while the system is introduced; it is solid again when the hull comes back (83)
    for key in hull.GLASS_KEYS:
        seq.val_keys(M[key], "glass", [(s80.a + 4, 0.0), (s80.a + 44, 0.85), (s81.a + 30, 0.85), (s81.a + 60, 0.0)])

    # ---- the rack: counter, lamps, channels
    f30, f50, f0 = W("yellow", s81.a), W("red", s81.a), W("zero", s82.a) - 4
    steps = [(0, 0), (150, 1), (186, 2), (222, 4), (258, 6), (290, 9)]
    a, n0 = s81.a - 8, 12
    n = 30 - n0
    steps += [(round(a + (f30 - a) * (i / n) ** 0.9), n0 + i) for i in range(n + 1)]
    steps += [(f30 + 13, 31), (f30 + 24, 32)]
    b0 = abort.f + 1
    steps += [(b0 + i * (f50 - b0) // 9, v) for i, v in enumerate((34, 36, 38, 40, 42, 44, 46, 48, 49, 50))]
    steps += [(f50 + 9, 51), (f50 + 17, 52), (f50 + 30, 53), (f0, 0)]
    lp.count_steps(R, steps)
    lamp_look(M["sig_green"], (0.004, 0.05, 0.012), (0.0, 0.62, 0.04), 0.7)
    lamp_look(M["sig_yellow"], (0.09, 0.045, 0.002), (1.0, 0.36, 0.0), 0.75)
    lamp_look(M["sig_red"], (0.07, 0.004, 0.003), (1.0, 0.0, 0.0), 0.9)
    glow = {"green": [(0, 1), (f30 - 1, 1), (f30 + 2, 0), (f0 - 1, 0), (f0 + 2, 1)],
            "yellow": [(0, 0), (f30 - 1, 0), (f30 + 2, 1), (f50 - 1, 1), (f50 + 2, 0)],
            "red": [(0, 0), (f50 - 1, 0), (f50 + 2, 1), (f0 - 1, 1), (f0 + 2, 0)]}
    tint = {"green": (0.05, 1.0, 0.15), "yellow": (1.0, 0.5, 0.03), "red": (1.0, 0.03, 0.015)}
    face = Vector((math.sin(rad(R["yaw"])), -math.cos(rad(R["yaw"])), 0))
    for key, pts in glow.items():
        seq.val_keys(M["sig_" + key], "glow", pts)
        li = bpy.data.lights.new("spill_" + key, "POINT")        # the lamp's color on the cabinet's roof and front
        li.color, li.shadow_soft_size = tint[key], 0.05
        o = e2f.link(bpy.data.objects.new("spill_" + key, li), col)
        o.location = Vector(R["lamps"][key]) + face * 0.30
        o.visible_camera = False
        peak = {"green": 1.5, "yellow": 3.0, "red": 6.0}[key]
        seq.keys(li, "energy", [(f, v * peak) for f, v in pts])
    f3 = W("three", s84.a)
    for k in range(1, 9):
        seq.val_keys(M[f"ch_{k}"], "phase", [(0, 0.0), (CH.frames, CH.frames * 0.0075)], linear=True)
    for i, k in enumerate((3, 5, 8)):
        seq.val_keys(M[f"ch_{k}"], "live", [(f3 + i * 9 - 1, 1.0), (f3 + i * 9 + 9, 0.0)])

    # ---- the camera: along the hull, over to the rack, back for the hull and the counter, in on the channels
    right = Vector((math.sin(rad(60)), math.cos(rad(60)), 0))     # the picture's right-hand side for a camera at az 60
    C, T, B = Vector(R["counter"]), Vector(R["tower"]), Vector(R["channels"])
    at_count = C + Vector((0, 0, 0.17)) - right * 0.80
    at_reset = C + Vector((0, 0, 0.13)) - right * 0.66
    at_chan = B + Vector((0, 0, 0.13)) - right * 0.47
    cam = seq.Cam(scene, "cam_monitor", lens=45, fstop=8.0).cut(0)
    cam.path([
        (0, pose((0.25, 0.0, 1.42), 50, 5.9, 0.9, 45, 8)),
        (s80.a, pose((0.10, -0.1, 1.50), 60, 5.0, 1.05, 45, 8)),
        (f8, pose((0.0, -0.40, 1.50), 74, 4.25, 1.35, 45, 8)),
        (f16, pose((-0.15, -0.40, 1.52), 83, 4.0, 1.30, 45, 8)),
        (f_go, pose((-0.60, -0.30, 1.62), 82, 3.75, 1.10, 45, 8)),
        (s81.a, pose(at_count, 60, 3.75, 0.10, 45, 8)),
        (s81.b, pose(at_count + right * 0.06, 58, 3.35, 0.06, 45, 8)),
        (f0, pose(at_reset, 58, 2.95, 0.05, 45, 8)),
        (f0 + 36, pose(at_reset + right * 0.02, 59, 2.95, 0.07, 45, 8)),
        (s83.a + 22, pose((-1.88, -0.05, 1.72), 66, 4.7, 0.55, 45, 8)),
        (s83.b - 14, pose((-1.92, -0.05, 1.70), 63, 4.45, 0.50, 45, 8)),
        (f3 - 4, pose(at_chan, 60, 2.85, 0.05, 45, 8)),
        (s84.last, pose(at_chan + right * 0.02, 57, 2.62, 0.03, 45, 8)),
    ])

    # ---- the words
    k = dict(follow=True, edge=0.05, cut=True)
    seq.labels(cam, s79.a, s79.text, s79.a - 4, s79.b, x=0.0, y=0.36, size=0.066, depth=3.6, name="t79", **k)
    seq.labels(cam, f16, s80.text, (s80.a, f8, f16), s80.b, x=-0.82, y=0.435, size=0.057, small=1.0, gap=1.22, depth=2.9, align="LEFT", name="t80", **k)
    kl = dict(k, align="LEFT")
    seq.labels(cam, s81.a, split_after(s81.text, "HITS:"), s81.a, abort.f, x=-0.80, y=0.22, size=0.105, small=1.0, depth=3.0, name="t81", **kl)
    l1, l2 = abort.text.split(" · ")
    seq.labels(cam, s81.a, split_after(l1, "HITS:") + [l2], (abort.f, abort.f, W("abort", s81.a)), s81.b, x=-0.80, y=0.22, size=0.105, small=1.0, depth=3.0, name="t81b", **kl)
    seq.labels(cam, s82.a, split_after(s82.text, "RESETS"), s82.a, s82.b, x=-0.80, y=0.20, size=0.084, small=1.0, depth=2.6, name="t82", **kl)
    seq.labels(cam, s83.a, split_after(s83.text, "SURFACE:"), s83.a, s83.b, x=0.40, y=0.38, size=0.072, small=1.0, depth=3.2, name="t83", **k)
    y0, t0 = s84.text.split(" · ")
    seq.labels(cam, s84.a, [y0] + split_after(t0, "SENSORS"), (s84.a, f3, W("recorded", f3)), None, x=-0.82, y=0.22, size=0.080, small=0.86, depth=2.2, name="t84", **kl)


# ============================================================================= desk_subtle: shot 85


def scene_desk_subtle(scene):
    import desk
    import desk_props as dp
    D = desk.build_desk(None, dressing="back", mug_at=(-0.34, 0.13))
    z = D["top"]
    s = S(85)
    card = dp.quote_card(s.text, w=0.25, h=0.125, size=0.030, name="subtle").at(-0.01, -0.095, z + 0.0004, turn=-2.0)
    seq.slide(card.root, s.a - 18, s.a + 7, (0.55, -0.03, 0.0))
    seq.shot_cam(scene, s, pose((-0.01, -0.105, z), 96, 0.33, 0.40, lens=50, fstop=5.6), pose((-0.01, -0.103, z), 91, 0.285, 0.355), clip=(0.03, 60.0), shift=-0.05)


# ============================================================================= lab_plots: shots 86-88


def axis_word(col, root, name, body, x, z, size=0.046, up=False):
    """A word printed on a plot screen (root = the monitor's foot, turned with it)."""
    t = e2f.text(name, body, size, (0, 0, 0), 0.0, col, seq.flat_mat("axis_ink", (0.72, 0.84, 0.90), 1.1), extrude=0.0002)
    t.data.bevel_depth = 0.0
    seq.camera_only(t)
    t.parent = root
    t.location = (x, -0.0062, z)
    t.rotation_euler = (Matrix.Rotation(rad(90), 3, "X") @ Matrix.Rotation(rad(90 if up else 0), 3, "Z")).to_euler()
    return t


def scene_lab_plots(scene):
    import engine_lab as elab
    import lab
    import lab_parts as lp
    L = lab.build_lab("BENCH")
    M, col = L["M"], L["col"]
    dim_screens(M, ("scr_dim", "scr_dim2"), 0.16)
    s86, s87, s88 = S(86), S(87), S(88)
    beat = s88.beats[0]
    y = lab.BENCH[1] + 0.12
    w, h, zc = 1.00, 0.58, 0.13 + 0.58 / 2
    roots = {}
    for key, sx, yaw in (("time", -0.56, 6), ("depth", 0.56, -6)):
        r = e2f.empty("axis_" + key, (lab.BENCH[0] + sx, y, lab.BENCH_TOP), col)
        r.rotation_euler = (0, 0, rad(yaw))
        roots[key] = r
        axis_word(col, r, f"ax_strain_{key}", "STRAIN", -w / 2 + 0.058, zc + 0.02, up=True)
    zx = zc - h / 2 + 0.022
    axis_word(col, roots["time"], "ax_time", "TIME", 0.02, zx)
    old = axis_word(col, roots["depth"], "ax_time_old", "TIME", 0.02, zx)
    new = axis_word(col, roots["depth"], "ax_depth", "DEPTH", 0.02, zx)

    # the right-hand monitor first shows the time plot too (87), on a sheet just in front of the depth plot
    M["scr_time_right"] = lp.mat_strain_time("scr_time_right")
    sheet = elab.screen("time_right", col, M["scr_time_right"], (0, -0.0050, zc), w, h)
    sheet.parent = roots["depth"]

    # 86: the dives draw themselves one over the other, each as long as it was
    seq.val_keys(M["scr_strain_time"], "second", [(s86.a, 1.0)])
    seq.val_keys(M["scr_strain_time"], "reveal", [(s86.a - 8, 0.0), (s86.last - 14, 1.0)], linear=True)
    # 87: the curves run back out, the axis word turns over, and the same dives fall on one line
    f_flip = W("against", s87.a) - 4
    seq.val_keys(M["scr_time_right"], "reveal", [(0, 1.0), (f_flip - 16, 1.0), (f_flip, 0.0)], linear=True)
    e2f.visible(sheet, None, f_flip + 1)
    for o, a, b in ((old, 1.0, 0.0), (new, 0.0, 1.0)):
        g = f_flip if o is old else f_flip + 7
        for f, v in ((g, a), (g + 7, b)):
            e2f.key(o, "scale", f, (1.0, max(v, 0.001), 1.0))
    e2f.visible(old, None, f_flip + 8)
    e2f.visible(new, f_flip + 7, None)
    D = M["scr_strain_depth"]
    seq.val_keys(D, "reveal", [(0, 0.0), (f_flip + 8, 0.0), (W("because", s87.a) + 22, 1.0), (s88.a - 1, 1.0), (s88.a, 0.0), (beat.f + 4, 0.0), (W("depth", beat.f) + 14, 1.0)], linear=True)
    f_ch = W("change", beat.f)
    seq.val_keys(D, "bent", [(0, 0.0), (f_ch - 2, 0.0), (f_ch + 14, 1.0)])

    m0 = Vector((lab.BENCH[0] - 0.56, y, lab.BENCH_TOP + zc))
    m1 = Vector((lab.BENCH[0] + 0.56, y, lab.BENCH_TOP + zc))
    c86 = seq.shot_cam(scene, s86, pose(m0 + Vector((0.05, 0, 0.02)), 95, 1.98, 0.06, 42, 5.6), pose(m0 + Vector((0.0, 0, 0.02)), 85, 1.80, 0.06))
    c87 = seq.shot_cam(scene, s87, pose(m1 + Vector((-0.05, 0, 0.02)), 102, 1.98, 0.06, 42, 5.6), pose(m1 + Vector((0.0, 0, 0.02)), 92, 1.80, 0.05))
    c88 = seq.Cam(scene, "cam_88", lens=42, fstop=8.0).cut(s88.a)
    c88.path([
        (s88.a, pose(m0 + Vector((0.46, 0, 0.02)), 97, 2.84, 0.14, 42, 8)),
        (beat.f - 12, pose(m0 + Vector((0.50, 0, 0.02)), 93, 2.74, 0.12, 42, 8)),
        (f_ch - 8, pose(m1 + Vector((-0.50, 0, 0.02)), 87, 2.70, 0.12, 42, 8)),
        (s88.last, pose(m1 + Vector((-0.50, 0, 0.02)), 84, 2.60, 0.10, 42, 8)),
    ])
    seq.labels(c86, s86.a + 40, s86.text, s86.a, s86.b, y=0.39, size=0.078, near=0.04, cut=True, name="t86")
    seq.labels(c87, s87.a + 60, s87.text, s87.a, s87.b, y=0.39, size=0.068, near=0.04, cut=True, name="t87")
    for shot_text, m, f, nm in ((s88.text, m0, s88.a, "t88"), (beat.text, m1, beat.f, "t88b")):
        lines = split_after(shot_text, ":")
        for i, body in enumerate(lines):
            t = seq._crisp_line(f"{nm}_{i}", body, 0.078, col, seq.label_mat(), "CENTER", 0.0)
            t.location = m + Vector((0, -0.02, 0.505 - i * 0.103))
            t.rotation_euler = (rad(90), 0, 0)
            seq.appear(t, f + i * 4)
            seq.cut_off(t, s88.b)


# ============================================================================= sea_ship: shot 89


def scene_sea_ship(scene):
    import sea
    Q = sea.build_sea("SHIP_GRAY")
    s = S(89)
    a, b = s.a, s.last
    sea.float_on_sea(Q, Q["ship"]["root"], a, b, 70, 12, 8, 0.3, 0.3)
    sea.float_on_sea(Q, Q["platform"]["root"], a, b)
    p = sea.view_pose("SHIP_GRAY", "quarter")
    p0 = dict(p, target=(-22, 0, 10.0), az=150, dist=80, height=3.0)
    p1 = dict(p, target=(-24, 0, 9.4), az=145, dist=70, height=2.0)
    cam = seq.shot_cam(scene, s, p0, p1, clip=sea.CLIP)
    print("CLEARANCE", sea.clearance(Q, cam.rig.cam, a, b, 20))
    seq.labels(cam, a, s.text, a, s.b, y=0.37, size=0.068, depth=30, follow=True, edge=0.05, cut=True, name="t89")


# ============================================================================= lab_bolts: shots 90, 92


def scene_lab_bolts(scene):
    import hull
    import lab
    L = lab.build_lab("HULL")
    M, col, end = L["M"], L["col"], L["hull"]["front"]
    s90, s92 = S(90), S(92)
    brass = e2f.mat_metal("bolt_brass", (0.86, 0.50, 0.13), rough=0.28, aniso=0.0)
    me = end["bolts"][0].data.copy()
    me.materials.clear()
    me.materials.append(brass)
    sh = e2f.lathe("shank", [(-0.085, 0), (-0.085, 0.015), (-0.080, 0.0185), (0.0, 0.0185), (0.0, 0)], 20, col, [brass])
    shank = sh.data
    bpy.data.objects.remove(sh)

    def drive(b, th, a, f, out, turns=1.5):
        """The bolt waits `out` meters off its hole, then goes home by frame f, turning."""
        X = hull.FLANGE
        for fr, d, r in ((a, out, turns), (f - 9, out * 0.20, turns * 0.55), (f, 0.0, 0.0)):
            e2f.key(b, "location", fr, X + d, 0)
            e2f.key(b, "rotation_euler", fr, -th + r * 2 * math.pi, 0)

    fours = list(hull.FOUR_BOLTS)
    at = [W("held", s90.a), W("with", s90.a), W("four", s90.a) + 4, W("its", s90.a) + 2]
    rest = [k for k in range(hull.N_BOLTS) if k not in fours]
    f_a, f_b = W("After", s92.a) + 12, W("eighteen", s92.a) + 2
    for k, b in enumerate(end["bolts"]):
        b.data = me
        o = e2f.link(bpy.data.objects.new(f"shank_{k}", shank), col)
        o.parent = b
        th = 2 * math.pi * (k + 0.5) / hull.N_BOLTS
        if k in fours:
            f = at[fours.index(k)]
            drive(b, th, f - 26, f, 0.34)
        else:
            f = round(f_a + (f_b - f_a) * rest.index(k) / (len(rest) - 1))
            drive(b, th, f - 13, f, 0.26)
            e2f.visible(b, s92.a, None)

    # 90: from the empty holes at the top of the flange, back until the whole dome and its four bolts are in the picture
    X = hull.HALF + hull.RING_W + hull.FLANGE
    top = lambda deg: Vector((X, hull.BOLT_R * math.sin(rad(deg)), hull.AXIS_Z + hull.BOLT_R * math.cos(rad(deg))))   # noqa: E731
    f_dome = W("dome", s90.a)
    cam = seq.Cam(scene, "cam_90", lens=45, fstop=5.6).cut(s90.a)
    whole = (1.40, -0.80, 0.98)                    # the camera stands on the dome's axis, so that no hole is hidden
    cam.path([
        (s90.a, pose(top(-30) + Vector((0, 0.02, 0.02)), 34, 1.15, 0.22, 45, 5.6)),
        (W("save", s90.a), pose(top(-8) + Vector((0, -0.05, 0.0)), 24, 1.35, 0.22, 45, 5.6)),
        (f_dome + 14, pose(whole, -4, 5.15, 0.32, 45, 8)),
        (s90.last, pose(whole, -11, 4.80, 0.20, 45, 8)),
    ])
    y0, t0 = s90.text.split(" · ")
    ls = seq.labels(cam, s90.last - 30, [y0] + split_after(t0, "BOLTS,"), (s90.a, W("four", s90.a) - 9, W("four", s90.a) - 5), s90.b, x=-0.82, y=0.26, size=0.112, small=0.90,
                    depth=3.9, align="LEFT", follow=True, edge=0.05, cut=True, name="t90")
    # 92
    c92 = seq.shot_cam(scene, s92, pose(whole, -5, 5.05, 0.30, 45, 8), pose(whole, -10, 4.85, 0.22, 45, 8))
    seq.labels(c92, s92.a, split_after(s92.text, ":"), (s92.a, W("all", s92.a) - 6), None, x=-0.82, y=0.22, size=0.112, small=1.0, depth=3.8, align="LEFT", follow=True, edge=0.05, name="t92")
    return ls


# ============================================================================= sea_ramp: shot 91


def scene_sea_ramp(scene):
    import sea
    import sea_parts as SP
    Q = sea.build_sea("RAMP")
    scene.view_settings.exposure += 0.35
    s = S(91)
    a, b = s.a, s.last
    beat = s.beats[0]
    raft = Q["platform"]["root"]
    sea.float_on_sea(Q, raft, a, b)
    f_hit, f_dome, f_slid = W("hit", a) + 4, W("dome", a), W("slid", a)
    # the raft rides in on a swell, bumps the ship's stern and falls back
    seq.keys(raft, "location", [(a, -48.3), (f_hit - 12, -46.8), (f_hit, -45.95), (f_hit + 16, -46.55), (f_hit + 60, -46.75), (b, -46.6)], index=0)
    seq.set_linear(raft, {f_hit - 12}, "location")
    # the dome: a small jolt with the bump, loose as the bolts go, then the slide, slowing to a stop on the ramp
    f0, f1 = f_dome - 6, W("inside", a) + 14

    def along(f):
        if f <= f_hit:
            return 0.045, 0.0
        if f < f0:
            u = min(1.0, (f - f_hit) / 8.0)
            j = 0.012 * u * u * (3 - 2 * u)
            return 0.045 + j, 1.5 * u
        u = min(1.0, (f - f0) / (f1 - f0))
        v = u * u * (3 - 2 * u)
        v = 0.55 * v + 0.45 * (1 - (1 - v) ** 1.6)
        return 0.057 + (sea.RAMP_STOP - 0.02 - 0.057) * v, 1.5 + 46.0 * v

    for f in sorted({a, f_hit, *range(f_hit, f0, 3), *range(f0, f1 + 1, 3), f1}):
        t, spin = along(f)
        k = (t - 0.057) / 0.72 if t > 0.057 else 0.0
        sea.place_dome(Q, t, 0.35 - 0.75 * k, spin, f)
    seq.set_linear(Q["dome"]["root"])
    at = lambda t, up=0.0: Vector(SP.ramp_point(t, 0.0, up))   # noqa: E731
    cam = seq.Cam(scene, "cam_91", lens=32, clip=sea.CLIP).cut(a)
    cam.path([
        (a, pose(at(0.74, 0.9), 163, 22.5, 7.6, 32)),
        (f_hit, pose(at(0.70, 0.9), 166, 20.5, 7.0, 32)),
        (f_dome, pose(at(0.30, 0.9), 165, 14.0, 5.0, 32)),
        (f1, pose(at(0.70, 0.8), 157, 10.6, 4.1, 32)),
        (b, pose(at(0.70, 0.8), 152, 9.4, 3.7, 32)),
    ])
    l1, l2 = s.text.split(" · ")
    k = dict(follow=True, edge=0.05, cut=True, depth=6.5)
    seq.labels(cam, a, [l1, l2], (W("bolts", a) - 2, f_dome - 2), beat.f, y=0.40, size=0.082, small=0.82, name="t91", **k)
    seq.labels(cam, a, beat.text, beat.f, s.b, y=0.37, size=0.095, name="t91b", **k)


SCENES = [
    seq.Scene("lab_monitor", (79, 80, 81, 82, 83, 84), scene_lab_monitor, "LAB"),
    seq.Scene("desk_subtle", (85,), scene_desk_subtle, "DESK"),
    seq.Scene("lab_plots", (86, 87, 88), scene_lab_plots, "LAB"),
    seq.Scene("sea_ship", (89,), scene_sea_ship, "SEA"),
    seq.Scene("lab_bolts", (90, 92), scene_lab_bolts, "LAB"),
    seq.Scene("sea_ramp", (91,), scene_sea_ramp, "SEA"),
]

if __name__ == "__main__":
    seq.main(CH, SCENES)
