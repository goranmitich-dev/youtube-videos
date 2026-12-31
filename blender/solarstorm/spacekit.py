"""Solar Superstorm: what every SPACE scene shares (used by sun.py, earth.py, craft.py). Signatures are stable.

space_world(scene, stars=1.0) -> bpy.types.World
    Black space with a procedural star field: many faint stars, a few brighter ones, slightly tinted, no nebula.
    `stars` scales their brightness (0 = plain black; 0.3 beside a bright subject, 1.0 for a night view). Stars are seen
    by the camera only: they light nothing and add no noise. To key it: world.node_tree.nodes["stars"].outputs[0]
    (a Value node). The sky does not move with the scene: turning the camera sweeps the stars, moving it does not.

sunlight(col, direction, strength=4.0, color=(1.0, 0.96, 0.90), angle=0.53, name="sunlight") -> light object
    A hard sun lamp. `direction` is the vector from the subject TOWARD the Sun (any length): (1, 0, 0) lights the side
    that faces +X. `strength` is the lamp's own (W/m2): 3 to 5 suits the usual exposure of 0. `angle` is the Sun's
    width in degrees (soft edge of its shadows).

aim_sun(light, direction)      point a sunlight() lamp again (key light.rotation_euler after it)
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
_lib = os.path.abspath(os.path.join(HERE, "..", "lib"))
if _lib not in sys.path:
    sys.path.append(_lib)
import e2f  # noqa: E402


def space_world(scene, stars=1.0):
    w = bpy.data.worlds.new("space")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    nd = e2f.Nodes(nt)
    out = nd.new("ShaderNodeOutputWorld")
    direction = nd.new("ShaderNodeTexCoord").outputs["Generated"]
    amount = nd.new("ShaderNodeValue")
    amount.name = amount.label = "stars"
    amount.outputs[0].default_value = stars

    def layer(scale, radius, gain, power):
        """Stars where the unit sphere passes within `radius` of a random point of a 3D grid."""
        vo = nd.new("ShaderNodeTexVoronoi", voronoi_dimensions="3D", feature="F1", inputs={"Scale": scale, "Randomness": 1.0})
        nd.l.new(direction, vo.inputs["Vector"])
        d = nd.math("DIVIDE", vo.outputs["Distance"], radius * scale)       # the node's distance is in cells
        core = nd.math("SUBTRACT", 1.0, d, clamp=True)
        core = nd.math("MULTIPLY", core, core)
        sep = nd.new("ShaderNodeSeparateColor")
        nd.l.new(vo.outputs["Color"], sep.inputs[0])
        lum = nd.math("ADD", 0.05, nd.math("POWER", sep.outputs[0], power))
        tint = nd.ramp(sep.outputs[1], [(0.0, (1.0, 0.74, 0.52)), (0.25, (1.0, 0.92, 0.84)), (0.6, (0.95, 0.97, 1.0)), (1.0, (0.68, 0.80, 1.0))])
        sc = nd.new("ShaderNodeVectorMath", operation="SCALE")
        nd.l.new(tint, sc.inputs[0])
        nd.l.new(nd.math("MULTIPLY", nd.math("MULTIPLY", core, lum), gain), sc.inputs["Scale"])
        return sc.outputs[0]

    a, b, c = layer(120.0, 0.0009, 1.3, 4.0), layer(47.0, 0.0011, 3.6, 4.0), layer(15.0, 0.0015, 11.0, 3.0)
    s1 = nd.new("ShaderNodeVectorMath", operation="ADD")
    nd.l.new(a, s1.inputs[0]), nd.l.new(b, s1.inputs[1])
    s2 = nd.new("ShaderNodeVectorMath", operation="ADD")
    nd.l.new(s1.outputs[0], s2.inputs[0]), nd.l.new(c, s2.inputs[1])
    bg = nd.new("ShaderNodeBackground")
    nd.l.new(s2.outputs[0], bg.inputs["Color"])
    cam = nd.new("ShaderNodeLightPath").outputs["Is Camera Ray"]
    nd.l.new(nd.math("MULTIPLY", cam, amount.outputs[0]), bg.inputs["Strength"])
    nd.l.new(bg.outputs[0], out.inputs["Surface"])
    try:
        w.cycles.sampling_method = "NONE"
    except (AttributeError, TypeError):
        pass
    return w


def aim_sun(light, direction):
    light.rotation_euler = Vector(direction).normalized().to_track_quat("Z", "Y").to_euler()


def sunlight(col, direction, strength=4.0, color=(1.0, 0.96, 0.90), angle=0.53, name="sunlight"):
    li = bpy.data.lights.new(name, "SUN")
    li.energy = strength
    li.color = color
    li.angle = math.radians(angle)
    ob = bpy.data.objects.new(name, li)
    (col or bpy.context.scene.collection).objects.link(ob)
    aim_sun(ob, direction)
    return ob
