"""737 MAX remake: the AIRCRAFT set (first pass)."""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jet_parts as JP  # noqa: E402
from jet_parts import A, P, Y, e2f  # noqa: E402


def build_jet(variant="MAX", livery="WHITE", gear=False, covers=False, lod="hero", col=None, name="jet"):
    col = col or e2f.collection(name)
    root = e2f.empty(name, (0, 0, 0), col)
    skin = JP.mat_skin(livery)
    white = e2f.mat_plain("jet_white", (0.80, 0.805, 0.81), rough=0.24, **{"Coat Weight": 0.35})
    wing = e2f.mat_plain("jet_wing_gray", (0.45, 0.465, 0.48), rough=0.34, **{"Coat Weight": 0.25})
    alu = e2f.mat_plain("jet_bare_metal", (0.74, 0.75, 0.76), rough=0.16, metallic=1.0)
    dark = e2f.mat_plain("jet_dark", (0.03, 0.032, 0.035), rough=0.6)
    hot = e2f.mat_plain("jet_hot_metal", (0.30, 0.27, 0.245), rough=0.34, metallic=1.0)
    blade = e2f.mat_plain("jet_fan_blade", (0.20, 0.205, 0.215), rough=0.33, metallic=0.7)
    tire = e2f.mat_plain("jet_tire", (0.018, 0.018, 0.019), rough=0.8)
    strut = e2f.mat_plain("jet_strut", (0.55, 0.56, 0.57), rough=0.35)
    chrome = e2f.mat_plain("jet_chrome", (0.8, 0.8, 0.8), rough=0.08, metallic=1.0)
    g = P.Geo()
    JP.fuselage(g)
    body = g.finish(name + "_body", col, [skin], smooth=True, parent=root, angle=50)
    w = P.Geo()
    up, lo = JP.TIPS[variant]
    JP.surface(w, JP.WING + up)
    if lo:
        JP.surface(w, lo)
    A.weld(w.finish(name + "_wing", col, [wing, alu, dark], parent=root))
    f = P.Geo()
    JP.fin(f)
    A.weld(f.finish(name + "_fin", col, [white, alu, dark], parent=root))
    st = P.Geo()
    JP.surface(st, JP.STAB)
    A.weld(st.finish(name + "_stab", col, [wing, alu, dark], parent=root))
    fans, nac = [], {}
    for sd, k in ((1, "L"), (-1, "R")):
        r, o, at = JP.nacelle(col, f"{name}_nacelle_{k}", variant, sd, [white, alu, dark, hot], root)
        fans.append(JP.fan(col, f"{name}_fan_{k}", at, JP.ENG[variant]["fan"], [blade, dark, white], r))
        nac[k] = r
    if gear:
        h = P.Geo()
        for sd in (1, -1):
            JP.main_gear(h, sd)
        JP.nose_gear(h)
        h.finish(name + "_gear", col, [tire, strut, strut, chrome, white], smooth=True, parent=root, angle=35)
    return {"root": root, "fans": fans, "nacelle_L": nac["L"], "nacelle_R": nac["R"], "body": body}


def apron(col):
    mat, nd, b = e2f.material("apron", Roughness=0.75)
    co = e2f.object_coords(nd)
    s = P._sep(nd, co)
    c = nd.ramp(nd.noise(0.12, 8.0, 0.6, co), [(0.3, e2f.rgba(0.27,0.265,0.255)), (0.7, e2f.rgba(0.40,0.39,0.375))])
    c = nd.mix(nd.math("MULTIPLY", nd.noise(14.0, 6.0, 0.7, co), 0.35), c, e2f.gray(0.13))
    j = nd.math("MAXIMUM", *[nd.math("LESS_THAN", nd.math("FRACT", nd.math("DIVIDE", s[a], 7.5)), 0.004) for a in "XY"])
    nd.set(b, "Base Color", nd.mix(j, c, e2f.gray(0.05)))
    return e2f.box("apron", (3000, 3000, 0.2), (0, 0, -0.1), col, mat, 0)


def sky(scene):
    w = e2f.world(scene)
    nd = e2f.Nodes(w.node_tree)
    bg = next(n for n in nd.n if n.type == "BACKGROUND")
    s = P._sep(nd, nd.new("ShaderNodeTexCoord").outputs["Generated"])
    nd.set(bg, "Color", nd.ramp(s["Z"], [(0.0, e2f.rgba(0.74, 0.76, 0.77)), (0.12, e2f.rgba(0.50, 0.60, 0.72)), (0.6, e2f.rgba(0.20, 0.33, 0.54))]))
    bg.inputs["Strength"].default_value = 0.9
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.angle, li.color = 5.2, math.radians(1.2), (1.0, 0.93, 0.84)
    o = e2f.link(bpy.data.objects.new("sun", li))
    o.rotation_euler = Vector((-0.50, -0.70, -0.55)).to_track_quat("-Z", "Y").to_euler()


VIEWS = {"MAX": [("front34", (-16.0, 3.0, 3.1), -36, 38, 1.5, 35, 11), ("side", (-19.7, 0, 4.6), -90, 62, 0.2, 50, 11), ("rear34", (-22, 0, 3.6), -140, 40, 3.5, 35, 11), ("nose", (-2.6, 0.6, 3.6), -62, 9.5, 0.3, 50, 11), ("nose0", (-2, 0, 3.4), 0, 13, 0.3, 50, 11), ("eng", (-13.5, 4.8, 1.9), -50, 10, 0.3, 40, 11), ("top", (-19.7, 0, 3), -90, 0.1, 62, 50, 11), ("wing", (-18, 4, 2.2), -100, 14, -0.6, 40, 11)]}

if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:]
    state = av[av.index("--state") + 1]
    sc = e2f.reset(frames=10)
    e2f.cycles(sc, 24)
    build_jet("MAX", gear=True)
    apron(e2f.collection("ground"))
    sky(sc)
    for i, (n, t, az, dist, h, lens, fs) in enumerate(VIEWS[state]):
        r = e2f.Rig(n, lens, fs)
        r.cam.data.clip_end = 4000
        r.pose(i, t, az, dist, h)
        e2f.cut_to(sc, r, i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(av[0]))
    print("SAVED", av[0])
