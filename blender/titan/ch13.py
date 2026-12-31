"""Titan (video 15, photoreal remake), chapter 13 "Thanks for watching": shots 149-152, frames 0-1126.

One scene, one camera that never cuts:
  sea_dusk  149-152  SEA, state DUSK: nothing but water and the dusk sky, the horizon level in the upper half.
            149  a very slow push toward the horizon; TITAN / JUNE 18, 2023 / IN MEMORY OF ... come up one at a time
            150, 151  card shots (2D like-and-subscribe and comment cards, drawn later): the sea goes on
            152  THANKS FOR WATCHING comes up, holds 3 s and goes; then the camera rises slowly while the light goes

Added to the set here: a color gain on the sky's node group (dim_sky), so the sky, its reflections on the water and
the haze at the horizon darken together.

    bash blender/titan/slot.sh "$B" -b --factory-startup -P blender/titan/ch13.py -- --list
    bash blender/titan/slot.sh bash blender/titan/previs.sh ch13 --stills --jobs 1
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402

CH = seq.chapter(13)

LENS = 35.0
HORIZON = 0.12          # where the horizon stands: this fraction of the frame height above the middle
TILT = HORIZON * seq.SENSOR_H / LENS      # the tangent of the downward tilt that puts it there


def dim_sky(S, pts):
    """Key a color gain [(frame, (r, g, b)), ...] on both outputs of the sky's node group. The world, the water's
    reflections and the distance haze all read that group, and the dusk state has no lamp, so everything goes down
    together and the horizon never splits."""
    import e2f
    g = S["air"]
    nd = e2f.Nodes(g)
    out = next(n for n in g.nodes if n.type == "GROUP_OUTPUT")
    gain = nd.new("ShaderNodeCombineXYZ")
    for name in ("Color", "Plain"):
        src = out.inputs[name].links[0].from_socket
        mul = nd.new("ShaderNodeVectorMath", operation="MULTIPLY")
        g.links.new(src, mul.inputs[0])
        g.links.new(gain.outputs[0], mul.inputs[1])
        g.links.new(mul.outputs[0], out.inputs[name])
    for f, rgb in pts:
        for sock, v in zip(gain.inputs, rgb):
            sock.default_value = v
            sock.keyframe_insert("default_value", frame=f)


def fade_line(cam, show, body, y, size, name, out=None, cut=None, dur=12):
    """One line of words that appears at its final size and place: seq.labels makes it, then its scale-in is taken
    off and its own copies of the letter and rim materials fade from clear. `out`: faded away by that frame.
    `cut`: hidden from that frame on (a shot boundary)."""
    import bpy
    import e2f
    t = seq.labels(cam, show, [body], show, y=y, size=size, follow=True, depth=6.0, name=name, edge=0.035)[0]
    t.animation_data_clear()
    t.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()
    pts = [(show, 0.0), (show + dur, 1.0)] + ([(out - dur, 1.0), (out, 0.0)] if out else [])
    face, rim = t.data.materials[0].copy(), None
    t.data.materials[0] = face
    for o in t.children:
        rim = rim or o.data.materials[0].copy()
        o.data.materials[0] = rim
    # the rim is a ring of twelve copies, about eight deep where they overlap: each gets the share of the opacity
    # that makes the stack as opaque as the letters, so the outline does not come up ahead of them
    for mat, share in ((face, 1.0), (rim, 8.0)):
        nd = e2f.Nodes(mat.node_tree)
        end = next(n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
        src = end.inputs["Surface"].links[0].from_socket
        a = nd.new("ShaderNodeValue")
        a.name = "fade"
        k = a.outputs[0]
        if share > 1.0:
            k = nd.math("SUBTRACT", 1.0, nd.math("POWER", nd.math("SUBTRACT", 1.0, k, clamp=True), 1.0 / share))
        clear = nd.new("ShaderNodeBsdfTransparent")
        mix = nd.new("ShaderNodeMixShader")
        nd.l.new(k, mix.inputs[0])
        nd.l.new(clear.outputs[0], mix.inputs[1])
        nd.l.new(src, mix.inputs[2])
        nd.l.new(mix.outputs[0], end.inputs["Surface"])
        seq.val_keys(mat, "fade", pts)
    for o in [t] + list(t.children):
        for path in ("hide_render", "hide_viewport"):
            if show > 0:
                e2f.key(o, path, show - 1, True)
            e2f.key(o, path, show, False)
            if cut or out:
                e2f.key(o, path, (cut or out) - 1, False)
                e2f.key(o, path, cut or out, True)


def scene_sea_dusk(scene):
    import sea
    s149, s150, s151, s152 = (CH.shot(n) for n in (149, 150, 151, 152))
    S = sea.build_sea("DUSK")

    def at(y, z):
        """Level horizon, looking out along +Y, tilted down just enough to lift the horizon above the middle."""
        return seq.look((0.0, y, z), (0.0, y + 40.0, z - 40.0 * TILT), lens=LENS)

    cam = seq.Cam(scene, "cam_149", lens=LENS, clip=sea.CLIP)
    cam.cut(s149.a)
    # forward over the water through the words and the cards, then a slow rise as the light goes
    cam.path([(s149.a, at(-61.0, 3.0)), (s152.a, at(-50.0, 3.15)), (s152.last, at(-44.0, 6.4))])

    # dusk: barely changing under the words and cards, then down toward a blue evening (red goes first)
    dim_sky(S, [(s149.a, (1.0, 1.0, 1.0)), (s150.a, (1.0, 1.0, 1.0)), (s152.a, (0.80, 0.80, 0.86)),
                (s152.a + 330, (0.50, 0.52, 0.66)), (s152.last, (0.24, 0.29, 0.46))])

    # 149: the three memorial lines, each as the narrator reaches it, all gone on the cut. The baselines are evenly
    # spaced and the block stands in the sky, from about 12 % to 36 % down the frame (the horizon is at 38 %)
    shows = [CH.W("Titan") + 2, CH.W("June"), CH.W("Five")]
    for i, (body, f, y, size) in enumerate(zip(s149.text.split(" · "), shows, (0.307, 0.224, 0.141), (0.128, 0.086, 0.086))):
        fade_line(cam, f, body, y, size, f"memorial_{i}", cut=s150.a)

    # 152: thanks, up for three seconds, then nothing but the sea
    up = CH.W("Thanks", after=s152.a)
    fade_line(cam, up, s152.text, 0.23, 0.122, "thanks", out=up + 12 + 90 + 12)


SCENES = [seq.Scene("sea_dusk", (149, 150, 151, 152), scene_sea_dusk, "SEA")]

if __name__ == "__main__":
    seq.main(CH, SCENES)
