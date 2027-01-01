"""737 MAX (video 14, photoreal remake), chapter 3 "Bigger engines, same short legs", part b: shots 30-36,
chapter-local frames 917-2059 (see seq.py). Six scenes, one .blend each:
  b_plot    BENCH, the pen plotter: the required line, the MAX curve dips in red; later the green line on the rule   shots 30, 34
  b_fixes   TABLE, two fix cards; B rolls in and gets the check                                                      shot 31
  b_name    BENCH, the long name types on in mid-air, then its four initials close up into MCAS                      shot 32
  b_mcas    AIRCRAFT over cloud, seen past the tail: the whole tail turns, the nose eases down; a trim gauge         shot 33 (showpiece)
  b_nose    AIRCRAFT over cloud, one push from both vanes to the left one, with its needle dial                      shot 35 (showpiece)
  b_top     AIRCRAFT in the high sky, the nose from above: two vanes, one wire to the MCAS box                       shot 36

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch03.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch03 --stills --scene b_plot --jobs 1

On-screen words are the timeline's strings: mid-air through words.say, except shot 31 (printed on the cards) and
shot 32 (typed letter by letter here, in hud.py's letters, from the same string).
Added to the sets here: redden() (the tail surface takes the software's red while MCAS drives it), ride() (a dial that
keeps its place in the picture), dolly() (a push over a large range of distances at an even visual speed).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
import words  # noqa: E402
from seq import pose, nudge  # noqa: E402

CH = seq.chapter(3)
S = CH.shot
W = CH.W


# ============================================================================= helpers


def dolly(cam, a, b, p0, p1, hold=0, creep=0.0, step=3):
    """An eased push from p0 to p1 in frames a..b whose distance shrinks by the same share in every frame (a plain keyed
    move over a 20:1 range rushes at its end). Then it creeps `creep` closer over `hold` frames."""
    from mathutils import Vector
    T0, T1 = Vector(p0["target"]), Vector(p1["target"])
    d0, d1 = p0["dist"], p1["dist"]
    fs = sorted(set(list(range(a, b, step)) + [b]))
    for f in fs:
        t = (f - a) / (b - a)
        e = t * t * (3 - 2 * t)
        d = d0 * (d1 / d0) ** e
        far = (d - d1) / (d0 - d1)                         # the target closes in with the distance
        cam.key(f, pose(T1.lerp(T0, far), p0["az"] + (p1["az"] - p0["az"]) * e, d, d * (p0["height"] / d0 * (1 - e) + p1["height"] / d1 * e),
                        p0["lens"] + (p1["lens"] - p0["lens"]) * e, p0.get("fstop")))
    if hold:
        q = nudge(p1, push=creep)
        cam.key(b + hold, dict(q, fstop=p0.get("fstop")))
    return cam


def ride(root, cam, x, y, depth, scale, facing_y=True):
    """Hang a small instrument on the camera at (x, y) of the picture (frame heights from the middle)."""
    fh = depth * seq.SENSOR_H / cam.rig.cam.data.lens
    root.parent = cam.rig.cam
    root.location = (x * fh, y * fh, -depth)
    root.rotation_euler = (math.radians(-90) if facing_y else 0.0, 0, 0)
    root.scale = (scale,) * 3
    return fh


def redden(obj, name="red"):
    """Own copies of an object's materials with a Value node `name`: 0 as painted .. 1 the software's red."""
    import e2f
    import engine_parts as ep
    out = []
    red = words.glow(words.RED).node_tree
    src_em = next(n for n in red.nodes if n.type == "EMISSION")
    for i, slot in enumerate(obj.data.materials):
        if slot is None:
            continue
        m = seq.own_material(obj, name, i)
        nd = e2f.Nodes(m.node_tree)
        o = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
        base = o.inputs["Surface"].links[0].from_socket
        em = nd.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = src_em.inputs["Color"].default_value
        em.inputs["Strength"].default_value = src_em.inputs["Strength"].default_value
        mix = nd.new("ShaderNodeMixShader")
        nd.l.new(ep._value(nd, name, 0.0), mix.inputs[0])
        nd.l.new(base, mix.inputs[1])
        nd.l.new(em.outputs[0], mix.inputs[2])
        nd.l.new(mix.outputs[0], o.inputs["Surface"])
        out.append(m)
    return out


# ============================================================================= b_plot: shots 30 and 34


def scene_b_plot(scene):
    import maxbench as mb
    s30, s34 = S(30), S(34)
    B = mb.build_bench("PLOT", scene)
    P = B["plot"]
    mb.draw(P, mb.REQUIRED, W("has", s30.a) - 22, W("heavier", s30.a) + 8)
    beat = s30.beats[0]
    mb.draw(P, mb.MAX, W("MAX", beat.f) + 2, W("lighter", beat.f) + 8, mb.MAX_COLORS)
    mb.draw(P, mb.MATCH, s34.a + 8, W("normal", s34.a) + 8, mb.GREEN)

    v = mb.view_pose("PLOT", "front")
    p0 = nudge(v, push=-0.30, orbit=9, pan=(0, 0, 0.085))
    cam = seq.shot_cam(scene, s30, p0, nudge(p0, push=0.07, orbit=-14))
    words.say(cam, s30.a, [s30.text, beat.text], [W("pull", s30.a) - 4, beat.f], hide=s30.b, cut=True, y=0.42)

    a = mb.view_pose("PLOT", "angle")
    q0 = nudge(a, push=-0.42, orbit=6, pan=(-0.02, 0, 0.05))
    cam = seq.shot_cam(scene, s34, q0, nudge(q0, push=0.06, orbit=8))
    words.say(cam, s34.a, s34.text, W("feel", s34.a) - 6, hide=s34.b, cut=True, y=0.41)
    words.check(scene)


# ============================================================================= b_fixes: shot 31


CARD_LETTERS = 0.040


def scene_b_fixes(scene):
    import maxtable as mt
    s = S(31)
    bt = s.beats[0]
    brk = lambda t: t.replace(": ", ":\n").replace("THE AIRFRAME", "THE\nAIRFRAME")  # noqa: E731  (the same words, on lines)
    T = mt.build_models("FIXES", scene, text_a=brk(s.text), text_b=brk(bt.text))
    for card, nl in ((T["card_a"], 3), (T["card_b"], 2)):      # the words are longer than the set's "FIX A": larger letters, one size on both
        t = next(o for o in card["card"].children if o.type == "FONT")
        t.data.size = CARD_LETTERS
        t.data.space_line = 0.92
        t.location.z = card["h"] - 0.012 - CARD_LETTERS * 0.92 * nl / 2
    ck = T["check"]["root"]                                    # the check mark under the two lines
    ck.scale, ck.location.z = (0.80,) * 3, T["card_b"]["h"] * 0.30
    mt.key_b(T, bt.f - 14, bt.f + 12)
    mt.key_check(T, W("software", bt.f), 12)
    va, vb = (pose(*v[:4], lens=v[4], fstop=v[5]) for v in (mt.view("FIXES", "a"), mt.view("FIXES", "both")))
    va, vb = (dict(nudge(p, push=k, pan=(x, 0.07, z)), fstop=7.0) for p, k, x, z in ((va, -0.07, 0.0, -0.006), (vb, 0.03, -0.018, 0.0)))     # the cards' faces in focus
    cam = seq.Cam(scene, "cam_31", lens=va["lens"], fstop=va["fstop"]).cut(s.a)
    cam.path([(s.a, nudge(va, orbit=5)), (bt.f - 24, nudge(va, push=0.05, orbit=1)), (bt.f + 16, vb), (s.last, nudge(vb, push=0.03, orbit=-2))])
    words.check(scene)


# ============================================================================= b_name: shot 32


def scene_b_name(scene):
    import bpy
    import e2f
    import hud
    import maxbench as mb
    s = S(32)
    bt = s.beats[0]
    B = mb.build_bench("PLOT", scene)
    mb.draw(B["plot"], mb.REQUIRED, -9, -9)
    mb.draw(B["plot"], mb.MAX, -8, -8, mb.MAX_COLORS)
    v = nudge(mb.view_pose("PLOT", "wide"), push=-0.06, pan=(0, 0, 0.085))       # the plotter stays under the four lines
    cam = seq.shot_cam(scene, s, v, nudge(v, push=0.07, orbit=9, pan=(0, 0, 0.01)))

    depth = v["dist"] * 0.62
    root = e2f.empty("name_root")
    root.parent = cam.rig.cam
    root.location = (0, 0, -depth)
    root.scale = (depth * seq.SENSOR_H / v["lens"],) * 3
    root["hud_cam"] = cam.rig.cam.name
    lines = s.text.split(" ")
    cap, pitch, top = 0.062, 0.102, 0.36
    big, gap = 0.15, 0.035                                   # the four letters at the end
    x0 = -max(hud.line_width(t, cap) for t in lines) / 2
    at = bt.f - 8                                             # the rest of each word goes first, then the initials close up
    ends = [W(t, s.a) for t in lines[1:]] + [W(lines[-1], s.a) + 13]
    initials = []
    for i, (body, f1) in enumerate(zip(lines, ends)):
        f0, y = W(body, s.a), top - i * pitch
        for k, ch in enumerate(body):
            t = hud._letters(f"name_{i}_{k}", ch, cap, root, 0, y, "LEFT", None, 0.0, None)
            bpy.context.view_layer.update()
            lsb, wide = min(c[0] for c in t.bound_box), hud.line_width(ch, cap)
            t.location.x = x0 + hud.line_width(body[:k + 1], cap) - wide - lsb
            t["hud_cap"], t["hud_from"], t["hud_to"] = cap, f1 + 4, at
            seq.appear(t, f0 + round((f1 - f0 - 2) * k / len(body)), 4)
            if k:                                             # the rest of the word runs back into its initial
                end = t.location.copy()
                seq.keys(t, "location", [(at, tuple(end)), (at + 9, (x0 + 0.02, end.y, end.z))])
                seq.vanish(t, at + 7, 7)
            else:
                initials.append((t, lsb, wide))
    grow = big / cap
    total = sum(w * grow for _, _, w in initials) + 3 * gap
    x, mid = -total / 2, top - 1.5 * pitch
    for t, lsb, wide in initials:
        seq.keys(t, "location", [(at + 7, tuple(t.location)), (at + 23, (x - lsb * grow, mid - big / 2, 0.0))])
        sc = t.scale.x
        seq.keys(t, "scale", [(at + 7, (sc,) * 3), (at + 23, (sc * grow,) * 3)])
        seq.cut_off(t, s.b)
        x += wide * grow + gap
    assert "".join(w[0] for w in lines) == bt.text
    words.check(scene)


# ============================================================================= b_mcas: shot 33


def scene_b_mcas(scene):
    import bpy
    import e2f
    import jet
    import maxbench as mb
    import sky
    s = S(33)
    K = sky.build_sky("CLOUD", scene)
    J = jet.build_jet("MAX", "WHITE")
    sky.fly(K, J, s.a, s.b)
    moved, tail, pushed, down = W("moved", s.a), W("tail", s.a), W("pushed", s.a), W("little", s.a)
    HIGH, LOW, TURN = 10.0, 4.0, 9.0                          # the tail's turn is drawn larger than life, to be seen
    for f, d in ((s.a, HIGH), (pushed - 4, HIGH), (down + 8, LOW)):
        jet.key_pitch(J, f, d)
    for f, d in ((moved - 6, 0.0), (tail + 6, TURN)):
        jet.key_stab(J, f, d)
    for o in [J["stab"]] + list(J["stab"].children_recursive):
        if o.type == "MESH":
            for m in redden(o):
                seq.val_keys(m, "red", [(moved - 12, 0.0), (moved, 1.0)])
    arrow = jet.pitch_arrow(J, up=False)
    for f, t in ((pushed - 8, 0.0), (pushed + 8, 1.0)):
        jet.key_mark(arrow, f, t)

    p0 = pose((-20.5, 0.0, 5.4), -124, 52.0, 5.0, 40)
    p1 = pose((-20.0, 0.0, 5.4), -102, 50.0, 3.0, 40)
    cam = seq.shot_cam(scene, s, p0, p1, clip=sky.CLIP)

    col = e2f.collection("trim_gauge")
    G = mb.build_trim("trim33", col, mb.materials())
    for o in G["root"].children:                              # only the dial: its foot has nothing to stand on up here
        if o.type == "MESH":
            o.hide_render = True
    ride(G["root"], cam, 0.10, 0.045, 1.2, 1.0)
    n = 5
    mb.key_trim(G, s.a, 0.0)
    for i in range(n):                                        # it ticks over in steps, with the tail
        f = moved - 4 + round((tail + 8 - moved) * i / (n - 1))
        mb.key_trim(G, f, -0.8 * i / n)
        mb.key_trim(G, f + 4, -0.8 * (i + 1) / n)
    bpy.context.view_layer.update()
    words.say(cam, s.a, s.text, moved - 8, hide=s.b, cut=True, edge=0.05, y=0.41)
    words.check(scene)


# ============================================================================= b_nose: shot 35


def scene_b_nose(scene):
    import jet
    import sky
    import vane
    s = S(35)
    bt = s.beats[0]
    K = sky.build_sky("CLOUD", scene)
    J = jet.build_jet("MAX", "WHITE")
    VL, VR = vane.fit(J, "L"), vane.fit(J, "R")
    sky.fly(K, J, s.a, s.b, sway=0.25)
    at = J["dims"]["vane_L"]
    p0 = pose((-3.0, 0.0, 3.05), -1, 15.0, 0.1, 50)
    p1 = pose((at[0] + 0.02, at[1] + 0.15, at[2] + 0.005), -19, 0.62, -0.30, 42)      # from a little below: sky behind the words
    cam = seq.Cam(scene, "cam_35", lens=50, clip=sky.CLIP).cut(s.a)
    there = bt.f + 18
    dolly(cam, s.a, there, p0, p1, hold=s.b - there, creep=0.07)

    asked = W("know", s.a)
    for V in (VL, VR):
        R = vane.ring(V, r=0.24, width=0.028, face=cam.rig.cam, toward=0.65)     # well clear of the nose's curve
        vane.key_ring(R, s.a + 2, 1.0)
        vane.key_ring(R, asked + 10, 0.0, dur=14)
    D = vane.readout(stand=False)
    for o in D["root"].children_recursive:
        o.visible_shadow = False                              # no second dial on the skin
    ride(D["root"], cam, 0.50, 0.0, 0.60, 0.76)
    show = there - 8
    seq.appear(D["root"], show, 12)
    for f, d in ((s.a, 3.0), (show + 8, 3.0), (show + 34, 14.0), (s.b, 11.0)):
        vane.key_angle(VL, f, d)
        vane.key_angle(VR, f, d)
        vane.key_readout(D, f, d)
    words.say(cam, s.a, [s.text, bt.text], [s.a + 4, W("small", bt.f)], hide=s.b, cut=True, edge=0.05, y=0.41, near=0.72, align="RIGHT", x=0.82)      # over the sky, not the white skin
    words.check(scene)


# ============================================================================= b_top: shot 36


def scene_b_top(scene):
    import e2f
    import jet
    import sky
    import vane
    s = S(36)
    bt = s.beats[0]
    K = sky.build_sky("HIGH", scene)
    J = jet.build_jet("MAX", "WHITE")
    VL, VR = vane.fit(J, "L"), vane.fit(J, "R")
    sky.fly(K, J, s.a, s.b, sway=0.4)
    v = vane.view_pose("NOSE", "top")
    p1 = dict(v, height=16.6, target=(v["target"][0], 0.10, v["target"][2]))
    p0 = nudge(dict(p1, dist=7.5, height=16.6), orbit=-14)
    cam = seq.shot_cam(scene, s, p0, p1, clip=sky.CLIP)
    RL, RR = (vane.ring(V, r=0.24, width=0.05, face=cam.rig.cam) for V in (VL, VR))
    two = W("two", s.a)
    vane.key_ring(RL, two - 4, 1.0)
    vane.key_ring(RR, two + 4, 1.0)
    w = vane.wires(J, view="top", text="MCAS")
    br = w["box"]["root"]                                      # the box larger, so that its name can be read from up here
    big = e2f.empty("mcas_big", br.location, br.users_collection[0])
    big.parent, big.scale = br.parent, (1.7, 1.7, 1.0)
    br.parent, br.location = big, (0, 0, 0)
    vane.key_box(w, s.a - 3, "DARK", dur=1)
    vane.key_ring(RR, bt.f - 4, 1.0, gray=1.0, dur=12)
    vane.key_wire(w, "L", bt.f + 2, grow=1.0, state="GOLD", dur=26)
    vane.key_box(w, bt.f - 6, "ON", dur=10)
    words.say(cam, s.a, [s.text, bt.text], [two - 4, W("read", bt.f)], hide=s.b, cut=True, edge=0.05, y=0.42)
    words.check(scene)


SCENES = [
    seq.Scene("b_plot", (30, 34), scene_b_plot, "BENCH"),
    seq.Scene("b_fixes", (31,), scene_b_fixes, "TABLE"),
    seq.Scene("b_name", (32,), scene_b_name, "BENCH"),
    seq.Scene("b_mcas", (33,), scene_b_mcas, "AIRCRAFT"),
    seq.Scene("b_nose", (35,), scene_b_nose, "AIRCRAFT"),
    seq.Scene("b_top", (36,), scene_b_top, "AIRCRAFT"),
]

if __name__ == "__main__":
    seq.parts_main(3)
