"""737 MAX (video 14, photoreal remake), chapter 3, part a: shots 23-29, chapter-local frames 0-916 (see seq.py).

Scenes, one .blend each:
  a_low      AIRPORT, the old 737 on the apron; one long low push from the whole airplane to the gap under its engine   shot 23 (showpiece)
  a_sixties  TABLE, the 1960s diorama: small jet, skinny engines, airstairs                                            shot 24
  a_fans     HANGAR, the two fans, then the wing rig; the big engine moves forward and up                              shots 25-26 (showpiece, ONE camera)
  a_handle   AIRCRAFT, the MAX above cloud: nose high, lift on the engine housings, the nose keeps coming up           shots 27-29 (showpiece, ONE camera)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch03.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch03 --stills --scene a_fans --jobs 1

On-screen words are the timeline's `text` fields, all through words.say.
Added to the sets here: the clearance dimension in white (plain measure, neither red nor green) in shot 23; a white arrow
for the wing's own lift in shot 29; the angle-of-attack marks are drawn on dash by dash in shot 28.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)
import seq  # noqa: E402
from seq import pose  # noqa: E402
import words  # noqa: E402

CH = seq.chapter(3)
S = CH.shot
W = CH.W
LEFT = dict(align="LEFT", x=-0.82, follow=True)
RIGHT = dict(align="RIGHT", x=0.82, follow=True)
SKY = dict(edge=0.05)
Y1, Y2, Y3 = 0.415, 0.335, 0.255          # the lines of words, top down


def white():
    """The plain white of the jet's own level-flight dashes: a measure or a neutral arrow."""
    import e2f
    import jet_parts as JP
    return JP.mat_once("jet_mark_white", lambda m: e2f.mat_emission(m, (1.0, 0.93, 0.82), 1.0)[0])


# ============================================================================= a_low: shot 23


def scene_a_low(scene):
    import airport as AP
    import jet
    s = S(23)
    beat = s.beats[0].f
    A = AP.build_airport("APRON", scene)
    J = A["jet"]
    for o in A["col"].all_objects:                      # the camera's way in leads past the traffic cones: move them out of it
        if o.name.startswith("cones"):
            o.location.x += 15.0
    dim = jet.clearance_dim(J, side="L", width=1.5)
    for o in dim["parts"] + dim["top"] + [dim["shaft"]]:
        o.data.materials[0] = white()
    for o, k in ((dim["parts"][0], (1, 1, 1.8)), (dim["top"][0], (1, 1, 1.8)), (dim["parts"][1], (1.7, 1, 1.5)), (dim["top"][1], (1.7, 1, 1.5))):
        o.scale = k                                     # a little heavier: it is read from 14 m away
    dim["shaft"].scale.x = 2.0
    jet.key_mark(dim, beat, 0.0)
    jet.key_mark(dim, beat + 14, 1.0)
    low = AP.view_pose("APRON", "low")
    p0 = dict(low, az=-84, dist=low["dist"] * 0.96)
    p1 = pose((-13.9, 4.8, 1.75), -72, 14.5, -1.15, low["lens"])
    cam = seq.Cam(scene, "cam_23", lens=low["lens"], clip=AP.CLIP)
    cam.cut(s.a)
    cam.path([(s.a, p0), (beat + 30, p1), (s.last, seq.nudge(p1, push=0.05, orbit=3))])
    # on the right: the fuselage rises into the upper left at the end of the push
    words.say(cam, s.a, s.text, s.a + 4, hide=s.b, cut=True, y=Y1, **RIGHT, **SKY)
    words.say(cam, s.a, s.beats[0].text, W("737", beat), hide=s.b, cut=True, y=Y2, **RIGHT, **SKY)
    words.check(scene)


# ============================================================================= a_sixties: shot 24


def scene_a_sixties(scene):
    import maxtable as mt
    s = S(24)
    mt.build_models("SIXTIES", scene)
    t, az, d, h, lens, fs = mt.view("SIXTIES", "ramp")
    p0 = pose((t[0], t[1], t[2] + 0.02), az - 5, d, h, lens, fs)
    p1 = pose((t[0] - 0.035, t[1], t[2] + 0.02), az + 11, d * 0.84, h * 0.85, lens, fs)
    cam = seq.Cam(scene, "cam_24", lens=lens, fstop=fs)
    cam.cut(s.a)
    cam.drift(s.a, s.last, p0, p1)
    words.say(cam, s.a, s.text, [W("designed", s.a), W("skinny", s.a)], hide=s.b, cut=True, ink=True, edge=0.05, follow=True)
    words.check(scene)


# ============================================================================= a_fans: shots 25-26, one move


def scene_a_fans(scene):
    import nacelle as NC
    s25, s26 = S(25), S(26)
    beat = s25.beats[0].f
    N = NC.build_nacelle("FANS", scene)
    R = N["rig"]
    NC.spin(N, s25.a, s26.b)
    # a white circle the size of the old fan, on the new one
    NC.key_ring(N, W("new", s25.a) + 4, 0.0)
    NC.key_ring(N, W("much", s25.a), 1.0)
    # no room: what is under the ground turns red as the camera arrives
    no = W("no", beat)
    NC.key_mark(R, no, 0.0)
    NC.key_mark(R, no + 14, 1.0)
    NC.key_clip(R, no - 4, 0.0)
    NC.key_clip(R, no + 12, 1.0)
    # forward and up
    go, up = W("engineers", s26.a), W("up", s26.a)
    NC.key_fit(R, go, 0.0)
    NC.key_fit(R, up + 6, 1.0)
    fixed = s26.beats[0].f
    NC.key_clear(R, fixed, 0.0)
    NC.key_clear(R, fixed + 4, 1.0)

    q, side = NC.view_pose("FANS", "quarter"), NC.view_pose("FANS", "rig_side")
    q1 = seq.nudge(q, push=0.04, orbit=4, pan=(0.35, 0, 0))
    end = dict(seq.nudge(side, push=0.10, orbit=30, pan=(-0.75, 0, 0.20)))
    cam = seq.Cam(scene, "cam_25", lens=q["lens"], fstop=q["fstop"])
    cam.cut(s25.a)
    cam.path([(s25.a, q), (W("were", s25.a), q1), (no + 32, side), (go, seq.nudge(side, push=0.02, orbit=3)), (s26.last, end)])
    words.say(cam, s25.a, s25.text, s25.a + 6, hide=s26.a, cut=True, y=Y1, **LEFT)
    words.say(cam, s25.a, s25.beats[0].text, beat, hide=s26.a, cut=True, y=Y2, **LEFT)
    words.say(cam, s26.a, s26.text, W("moved", s26.a), hide=s26.b, cut=True, y=Y1, **LEFT)
    words.say(cam, s26.a, s26.beats[0].text, fixed, hide=s26.b, cut=True, y=Y2, **LEFT)
    words.check(scene)


# ============================================================================= a_handle: shots 27-29, one move


def wing_lift(J):
    """A white arrow at the center of lift of the near (left) wing, taller than the housings' arrows, with a dark rim so that
    it stands off the white fuselage. Returns a mark for jet.key_mark."""
    import jet
    cg, parts = J["dims"]["cg"], []

    def shape(L, g=0.0):
        return [(-0.13 - g, -g), (0.13 + g, -g), (0.13 + g, L - 0.85 - g), (0.46 + 2 * g, L - 0.85 - g), (0, L + 2 * g), (-0.46 - 2 * g, L - 0.85 - g), (-0.13 - g, L - 0.85 - g)]

    for nm, g, m in (("", 0.0, white()), ("_rim", 0.07, seq.flat_mat("lift_rim", (0.02, 0.03, 0.05), 1.0))):
        o = jet._plate(f"wing_lift{nm}", J["col"], shape(5.7, g), m, J["cg"])
        o.location = (-17.4 - cg.x, 7.0 - (0.06 if nm else 0.0), 2.25 - cg.z)
        parts.append(o)
    return {"kind": "grow", "root": J["cg"], "parts": parts}


def scene_a_handle(scene):
    import e2f
    import jet
    import sky
    from mathutils import Matrix
    s27, s28, s29 = S(27), S(28), S(29)
    K = sky.build_sky("CLOUD", scene)
    J = jet.build_jet("MAX", "WHITE")
    sky.fly(K, J, s27.a, s29.b)

    # 28: the nose comes up; the level path, the nose's line and the arc between them
    nose, high = W("nose", s28.a) - 14, W("high", s28.a) + 26
    deg = 11.0
    aoa = jet.aoa_arc(J, 0)
    for f, d in ((nose, 0.0), (high, deg)):
        jet.key_pitch(J, f, d)
        jet.key_aoa(aoa, f, d)
    gone = s29.a - 4                                    # the marks go as they came, before the camera closes in
    dashes = sorted((o for o in aoa["root"].children if "_path" in o.name), key=lambda o: int(o.name.split("_path")[1].split(".")[0]))
    for i, o in enumerate(dashes):
        e2f.visible(o, W("flaps", s28.a) + 2 * i, gone - 2 * i)
    for o in list(aoa["nose"].children) + [aoa["arc"]]:
        e2f.visible(o, nose, gone - 16)
    thick = 2.2                                         # the set's lines are thin for a camera 70 m away
    for o in dashes:
        o.scale.z = thick
    for o in aoa["nose"].children:                      # the nose's line thickens in and thins out again
        seq.keys(o, "scale", [(nose, 0.001), (nose + 10, thick), (gone - 28, thick), (gone - 17, 0.001)], index=2)
    aoa["arc"].data.bevel_depth *= thick
    jet.key_aoa(aoa, gone - 30, deg)                    # the arc runs back to the level path; the nose's line stays on the nose
    seq.keys(aoa["arc"].data, "bevel_factor_end", [(gone - 17, 0.0)])

    # the housings make lift of their own
    lift = jet.lift_arrows(J, length=2.1)
    for o in lift["parts"]:
        o.data.transform(Matrix.Diagonal((1.6, 1.0, 1.0, 1.0)))
    f = W("making", s28.a)
    jet.key_mark(lift, f, 0.0)
    jet.key_mark(lift, f + 20, 1.0)
    # 29: behind them, the wing's own lift; then the nose goes on coming up
    wing = wing_lift(J)
    f = W("front", s29.a) - 6
    jet.key_mark(wing, f, 0.0)
    jet.key_mark(wing, f + 16, 1.0)
    arrow = jet.pitch_arrow(J, up=True)
    f = W("nose", s29.beats[0].f)
    jet.key_mark(arrow, f - 4, 0.0)
    jet.key_mark(arrow, f + 22, 1.0)
    jet.key_pitch(J, f - 4, deg)
    jet.key_pitch(J, s29.last, 12.0)

    side = sky.view_pose("CLOUD", "side")
    L = side["lens"]
    cam = seq.Cam(scene, "cam_27", lens=L, clip=sky.CLIP)
    cam.cut(s27.a)
    cam.path([
        (s27.a, pose((-19.0, 0, 3.6), -97, 86.0, 2.5, L)),
        (s28.a, pose((-18.4, 0, 3.8), -93, 81.0, -1.0, L)),
        (W("big", s28.a), pose((-16.0, 0, 4.2), -81, 71.0, -6.5, L)),
        (s29.a - 14, pose((-15.4, 0, 4.5), -78, 68.0, -6.5, L)),
        (s29.beats[0].f, pose((-9.6, 2.0, 6.3), -70, 38.5, -4.2, L)),
        (s29.last, pose((-9.4, 2.0, 6.5), -66, 37.0, -4.2, L)),
    ])
    words.say(cam, s27.a, s27.text, W("changed", s27.a), hide=s28.a, cut=True, y=Y1, **LEFT, **SKY)
    words.say(cam, s27.a, "?", W("plane", s27.a), hide=s28.a, cut=True, x=0.55, y=0.40, cap=0.075, follow=True, **SKY)
    words.say(cam, s28.a, s28.text, [W("flaps", s28.a), W("nose", s28.a), W("hand", s28.a)], hide=s29.a, cut=True, y=Y1, **LEFT, **SKY)
    words.say(cam, s29.a, s29.text, W("front", s29.a), hide=s29.b, cut=True, y=Y1, **LEFT, **SKY)
    words.say(cam, s29.a, s29.beats[0].text, f, hide=s29.b, cut=True, y=Y2, **LEFT, **SKY)
    words.check(scene)


SCENES = [
    seq.Scene("a_low", (23,), scene_a_low, "AIRPORT"),
    seq.Scene("a_sixties", (24,), scene_a_sixties, "TABLE"),
    seq.Scene("a_fans", (25, 26), scene_a_fans, "HANGAR"),
    seq.Scene("a_handle", (27, 28, 29), scene_a_handle, "AIRCRAFT"),
]

if __name__ == "__main__":
    seq.parts_main(3)
