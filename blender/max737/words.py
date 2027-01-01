"""737 MAX (video 14, photoreal remake): the on-screen words and the colors that carry a meaning.

A thin layer over GPS Down's hud.py (blender/gpsdown/hud.py: read its docstring; sizes, depth, riding with the camera
and check() are all there). What this video adds:

    import seq, words
    cam = seq.shot_cam(scene, s, P0, push=0.06)            # 1. key the camera's WHOLE move first ...
    words.say(cam, s.a, s.text, [f0, f1], hide=s.b, cut=True)   # 2. ... then the words
    words.check(scene)                                     # 3. last line of every scene function

THE RULES (fixed before any builder started; do not change them in a part file):
  Size     capitals 4.5% of the frame height (49 px at 1080p); a long part shrinks to 39 px at the least, then breaks
           in two. Never pass cap= below 0.045. Top two-thirds of the frame only.
  Plain    warm white in the dark sets (HANGAR, DECK, BENCH) and on sky (with edge=0.05 on sky, cloud or a white
           aircraft); ink=True in the bright TABLE and DESK rooms (edge=0.05 over wood grain or paper).
  Date tag a first part that is a date, a year or a clock time ("2011", "MARCH 2016", "OCT 26, 2018", "06:31") is this
           video's tag: gold (a burnt orange with ink), on one line with the part after it. say() does it by itself.
  Numbers  a lone number never stands alone above its line: "1" + "THE REQUIREMENT WROTE THE DESIGN" is one line,
           shown when the line is spoken. Pass them as two parts; hud joins them.
  Colors   words are never red, green or amber. Those belong to the THINGS in the picture:
             RED    the software, MCAS, nose down, the bad sensor
             GOLD   the pilots, nose up, and the vane when it is singled out
             GREEN  true, fixed, within limits
             AMBER  the AOA DISAGREE message on a display, nothing else
           glow(color) is a flat self-lit material for a mark in a dark set or on sky (emission 1.2: it does not bloom);
           paint(color) is the matte version for the bright rooms. Use these two, not your own materials, for every
           trace, needle, arrow, ring, outline, wire and highlight that carries one of the four meanings.

Demo (swatches of every color on every kind of background, and each kind of line):
    blender -b --factory-startup -P blender/max737/words.py -- out/max737/r3d/sets/words/sky.blend --state SKY
States SKY, DARK, TABLE, DESK; one frame each (frame 0).
"""
import os
import re
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import seq  # noqa: E402
import e2f  # noqa: E402
import hud  # noqa: E402  (GPS Down's)

CAP = hud.CAP

RED = (1.0, 0.045, 0.02)
GOLD = hud.GOLD                      # (1.0, 0.40, 0.0): tested under AgX on black, on sky and on a bright desk
GREEN = (0.03, 0.80, 0.16)
AMBER = (1.0, 0.62, 0.0)
PAINT_RED = (0.55, 0.018, 0.012)
PAINT_GOLD = (0.78, 0.36, 0.015)
PAINT_GREEN = (0.02, 0.32, 0.07)
PAINT_AMBER = (0.80, 0.45, 0.02)
GRAY = (0.16, 0.17, 0.19)            # switched off, not connected
_PAINT = {RED: PAINT_RED, GOLD: PAINT_GOLD, GREEN: PAINT_GREEN, AMBER: PAINT_AMBER}
_NAME = {RED: "red", GOLD: "gold", GREEN: "green", AMBER: "amber", GRAY: "gray"}

_MONTH = r"(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)[A-Z]*\.?"
_DATE = re.compile(rf"(?:{_MONTH} \d{{1,2}}(?:, \d{{4}})?|{_MONTH} \d{{4}}|\d{{4}}|\d{{1,2}}:\d{{2}})")


def is_tag(part):
    """A date ("MARCH 2016", "OCT 26, 2018", "MARCH 13"), a year ("2011") or a clock time ("06:31")."""
    return bool(_DATE.fullmatch(part.strip()))


def glow(color, strength=0.6, name=None):
    """A flat self-lit material for a mark with a meaning, in a dark set or against sky. Key its strength through the
    returned material's "Emission" node (inputs["Strength"]) to switch a mark on or off.
    Strength 0.6 is the swatch test's result (2027-01-01, AgX): at 0.9 red turns orange, at 1.2 every color washes out
    to a pastel; 0.3 is the dim "standing by" level. Do not raise it to make a mark brighter: make the mark bigger."""
    name = name or f"mark_{_NAME.get(tuple(color), 'c')}_{int(strength * 100)}"
    m = bpy.data.materials.get(name)
    if m is None:
        m = e2f.mat_emission(name, color, strength)
        m = m[0] if isinstance(m, tuple) else m
    return m


def paint(color, rough=0.55, name=None):
    """The matte version of a meaning color, for pens, inks, painted parts and tags in the bright rooms."""
    c = _PAINT.get(tuple(color), color)
    name = name or f"paint_{_NAME.get(tuple(color), 'c')}"
    m = bpy.data.materials.get(name)
    if m is None:
        m = e2f.mat_plain(name, c, rough=rough)
        m = m[0] if isinstance(m, tuple) else m
    return m


def say(cam, frame, text, show, **kw):
    """hud.words with this video's tag rule: a leading date, year or time is gold and shares the first line.
    All of hud.words' arguments pass through (hide, cut, ink, edge, x, y, align, follow, near, ...). ALWAYS give hide."""
    parts = text.split(" · ") if isinstance(text, str) else list(text)
    if len(parts) > 1 and is_tag(parts[0]):
        hud.TAGS[parts[0]] = (hud.GOLD, hud.INK_GOLD)
        kw.setdefault("tagline", True)
    return hud.words(cam, frame, parts, show, **kw)


check = hud.check


# ----------------------------------------------------------------------------- the demo (swatch test)

def _chips(cam_pose, col=None, dark=True):
    """Four meaning colors as a glowing bar and a painted bar each, in front of the camera's target."""
    import math
    x0 = -0.30
    for i, c in enumerate((RED, GOLD, GREEN, AMBER)):
        for j, m in enumerate((glow(c), paint(c))):
            bpy.ops.mesh.primitive_cube_add(size=1)
            o = bpy.context.object
            o.scale = (0.055, 0.004, 0.018)
            o.location = (cam_pose[0] + x0 + i * 0.2, cam_pose[1], cam_pose[2] - 0.02 - j * 0.045)
            o.data.materials.append(m)
    return math.pi


def _demo(scene, state):
    lines = ["OCTOBER 2018 · A BRAND-NEW 737 MAX", ["1", "READS BOTH VANES"], "MCAS MOVES THE TAIL → NOSE DOWN"]
    if state in ("SKY", "DARK"):
        if state == "SKY":
            w = bpy.data.worlds.new("sky")
            scene.world = w
            w.use_nodes = True
            nt = w.node_tree
            sky = nt.nodes.new("ShaderNodeTexSky")
            try:
                sky.sun_elevation = 0.10
                sky.sun_rotation = 2.2
            except Exception:
                pass
            nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0])
            nt.nodes["Background"].inputs[1].default_value = 0.35
        else:
            e2f.world(scene, (0.006, 0.008, 0.012))
        P = seq.pose((0, 0, 1.0), 90, 2.0, 0.1, lens=50, fstop=None)
        c = seq.Cam(scene, "c", lens=50, fstop=None).cut(0).drift(0, 30, P, seq.nudge(P, push=0.01))
        if state == "DARK":
            e2f.area_light("key", (1.5, -2.0, 2.5), (0, 0, 1.0), (2.0, 2.0), 400)
        _chips((0, 0, 1.0))
        edge = 0.05 if state == "SKY" else 0.0
        say(c, 0, lines[0], 0, hide=30, cut=True, edge=edge, y=0.40)
        say(c, 0, lines[1], [0, 0], hide=30, cut=True, edge=edge, y=0.28)
        say(c, 0, lines[2], 0, hide=30, cut=True, edge=edge, y=0.18)
    elif state == "TABLE":
        import table
        table.STATES["FLIGHTS"]()
        P = seq.pose((0.07, -0.04, 0.27), 92, 2.05, 0.30, lens=50, fstop=2.0)
        c = seq.Cam(scene, "c", lens=50, fstop=2.0).cut(0).drift(0, 30, P, seq.nudge(P, push=0.01))
        _chips((0.07, -0.04, 0.42))
        say(c, 0, lines[0], 0, hide=30, cut=True, ink=True, edge=0.05, y=0.40)
        say(c, 0, lines[1], [0, 0], hide=30, cut=True, ink=True, edge=0.05, y=0.28)
    else:
        import desk
        desk.daylight_world(scene)
        desk.build_desk("HERO")
        v = desk.VIEWS["HERO"][1][0]
        P = seq.pose(v[1], v[2], v[3], v[4])
        c = seq.Cam(scene, "c", lens=32, fstop=5.6).cut(0).drift(0, 30, P, seq.nudge(P, push=0.01))
        _chips((v[1][0], v[1][1], v[1][2] + 0.12))
        say(c, 0, lines[0], 0, hide=30, cut=True, ink=True, edge=0.05, y=0.40)
        say(c, 0, lines[1], [0, 0], hide=30, cut=True, ink=True, edge=0.05, y=0.28)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = os.path.abspath(argv[0])
    STATE = argv[argv.index("--state") + 1] if "--state" in argv else "SKY"
    scene = e2f.reset(frames=40)
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16
    _demo(scene, STATE)
    check(scene, verbose=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, STATE, "FRAMES 0")
