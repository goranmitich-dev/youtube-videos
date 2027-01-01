"""draft"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq, e2f, words
import vane_parts as VP
VIEWS = {"CLOSE": [("shot1", (-0.012, 1.41, -0.034), -24, 0.275, 0.33, 42, 9.0), ("back", (-0.05, 1.37, -0.05), -62, 2.6, 0.9, 42, 8.0)]}
def build_vane(name="vane", side="L", col=None, gold=1.0):
    V = VP.vane_body(name, col, gold); V["side"] = side; return V
def nose_patch(col=None, gold=1.0):
    V = build_vane("vane", "L", col, gold)
    V["root"].matrix_world = VP.nose_frame()
    bpy.context.view_layer.update()
    sk = VP.mat_skin("vane_skin", V["root"])
    nose = VP.nose_mesh("nose_patch", col, sk)
    m = V["mats"]
    for i, (x, y) in enumerate(((230, -330), (-60, -360), (150, 200))):
        # seat each probe on the curved skin
        pw = V["root"].matrix_world @ Vector((x * .001, y * .001, 0))
        r = VP.nose_r(pw.x); a = math.atan2(pw.z, pw.y)
        p = V["root"].matrix_world.inverted() @ Vector((pw.x, r * math.cos(a), r * math.sin(a)))
        VP.pitot(f"pitot{i}", col, V["root"], p * 1000, m)
    return {"V": V, "nose": nose}
def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    path, state = os.path.abspath(a[0]), a[a.index("--state") + 1]
    scene = e2f.reset(frames=10); e2f.cycles(scene, 48)
    VP.air_world(scene)
    nose_patch()
    for i, (n, t, az, d, h, L, f) in enumerate(VIEWS[state]):
        r = e2f.Rig(f"cam{i}", L, f); r.pose(i, t, az, d, h, L, f); r.cam.data.clip_start = .01; e2f.cut_to(scene, r, i)
    bpy.ops.wm.save_as_mainfile(filepath=path); print("SAVED", path)
if __name__ == "__main__":
    main()
