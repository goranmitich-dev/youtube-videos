"""737 MAX (video 14, photoreal remake): the chapter helpers.

This is New Glenn's seq.py (blender/newglenn/seq.py: read its docstring, everything in it applies here) pointed at
this video's timeline and captions (public/max737/timeline.json, public/max737/voiceover.captions.json).

A chapter is scripted in PARTS, one file per builder, so that no file holds more than about a dozen shots:

    blender/max737/ch04.py       the driver (three lines; do not edit):   seq.parts_main(4, ["ch04_a", "ch04_b", "ch04_c"])
    blender/max737/ch04_a.py     a part:
        import seq
        CH = seq.chapter(4)                       # the 4th of the 11 chapters
        def scene_a_flags(scene): ...
        SCENES = [seq.Scene("a_flags", (53, 54, 55), scene_a_flags, "SPACE"), ...]
        if __name__ == "__main__":
            seq.parts_main(4)                     # running a part file runs the whole chapter's driver

    blender -b --factory-startup -P blender/max737/ch04.py -- --list
    blender -b --factory-startup -P blender/max737/ch04.py -- <outdir> --scene a_flags
    bash blender/max737/previs.sh ch04 --stills --shot 53       (results under out/max737/r3d/previs/)

Scene names are unique within a chapter: start each with the part's letter and an underscore (a_, b_, c_).
A part that does not import, and any shot no part has claimed yet, is filled by a gray PLACEHOLDER scene so that the
other parts' builders can go on working; `--list` prints "PART FAILED <name>" and "PLACEHOLDER shots [...]" then.
Nothing is finished while either line appears.

Sets (the Scene's last argument):
  AIRCRAFT  jet.py (the airliner, old 737 shape and MAX), vane.py (the nose and its angle-of-attack vanes), in the
            skies of sky.py; Titan's sea.py for the calm dawn sea
  AIRPORT   airport.py (gate, runway, plateau airport, desert storage apron, taxiway) with jet.py
  HANGAR    blender/newglenn/engine_lab.py's room as a maintenance bay, with nacelle.py, trimsys.py, vane.py
  DECK      flightdeck.py: the flight-deck mock-up standing in the same room
  BENCH     the same room with this video's maxbench.py and GPS Down's clocks.py and racks.py
  TABLE     blender/newglenn/table.py the bright model table, unchanged; this video's models are in maxtable.py
            and maxmaps.py
  DESK      blender/newglenn/desk.py the bright office desk, unchanged; this video's papers are in maxpapers.py and maxdocs.py
  CARD      nothing is built: the 2D cards are drawn in Remotion over the 3D picture; a card shot belongs to the
            scene named for it, which simply goes on under it.

On-screen words: words.py (this video's colors and rules) on top of GPS Down's hud.py.

Import path, in this order: blender/max737, blender/gpsdown, blender/solarstorm, blender/titan, blender/newglenn, blender/lib. No
file here may share a name with a file in those folders, except seq.py and the chNN files (this folder comes first).

Shots that do not cut: the cut frames never change (the sound and the captions hang on them). Where two or more
shots are one unbroken camera move (a showpiece), put them in one Scene and give them one Cam with Cam.path();
seq.check_cuts accepts a shot that continues the camera of the shot before it.
"""
import importlib
import importlib.util
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
NG = os.path.abspath(os.path.join(HERE, "..", "newglenn"))
OTHERS = [os.path.abspath(os.path.join(HERE, "..", d)) for d in ("titan", "solarstorm", "gpsdown")]

_spec = importlib.util.spec_from_file_location("ng_seq", os.path.join(NG, "seq.py"))
_ng = importlib.util.module_from_spec(_spec)
sys.modules["ng_seq"] = _ng
_spec.loader.exec_module(_ng)                 # it puts blender/lib and blender/newglenn on the path
_ng.VIDEO = "max737"


def fix_path():
    """This folder first, then GPS Down's, Solar Superstorm's, then Titan's, then New Glenn's and lib (set modules of the older
    videos push their own folder to the front when they are imported: call this again after importing one)."""
    for p in OTHERS + [HERE]:
        if p in sys.path:
            sys.path.remove(p)
        sys.path.insert(0, p)


fix_path()

from ng_seq import *  # noqa: E402,F401,F403
from ng_seq import _crisp_line, _mat_color  # noqa: E402,F401

HERE = os.path.dirname(os.path.abspath(__file__))   # the star import above brought New Glenn's HERE with it
fix_path()
VIDEO = "max737"
ROOT = _ng.ROOT
SENSOR_H = _ng.SENSOR_H

_ng_start = _ng.start


def start(ch, set_name):
    """A fresh scene as long as the chapter. BENCH uses the engine room's settings (deep stacks of see-through
    surfaces, a dark world); DESK gets the daylight world; every other set makes its own world when it is built."""
    return _ng_start(ch, {"BENCH": "ENGINE", "LAB": "ENGINE", "HANGAR": "ENGINE", "DECK": "ENGINE"}.get(set_name, set_name))


_ng.start = start                             # seq.main() calls it


def look(cam_at, target, lens=None, fstop=None):
    """A pose from where the camera stands and what it looks at (pose() takes orbit numbers)."""
    import math
    dx, dy = cam_at[0] - target[0], cam_at[1] - target[1]
    return _ng.pose(target, math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam_at[2] - target[2], lens=lens, fstop=fstop)


def hold(scene, shot_from, shot_card):
    """Nothing to build for a 2D card shot: its frames are rendered from the scene named for it, and the camera
    simply goes on (Remotion draws the card over the picture). A named no-op, so a part says where its cards are."""
    return None


# ----------------------------------------------------------------------------- chapters in parts

PARTS = {
    1: ["ch01_a"],
    2: ["ch02_a"],
    3: ["ch03_a", "ch03_b"],
    4: ["ch04_a", "ch04_b"],
    5: ["ch05_a", "ch05_b"],
    6: ["ch06_a", "ch06_b"],
    7: ["ch07_a"],
    8: ["ch08_a", "ch08_b"],
    9: ["ch09_a", "ch09_b"],
    10: ["ch10_a"],
    11: ["ch11_a", "ch11_b"],
}


def _placeholder(ch, shots):
    def build(scene):
        import e2f
        e2f.world(scene, (0.05, 0.05, 0.06))
        for n in shots:
            _ng.shot_cam(scene, ch.shot(n), _ng.pose((0, 0, 0), 20, 6, 2))
    return build


def parts_main(number, names=None):
    """The command line of a chapter that is scripted in parts (see the module docstring)."""
    ch = _ng.chapter(number)
    scenes = []
    for nm in (names or PARTS[number]):
        if not os.path.exists(os.path.join(HERE, nm + ".py")):
            print("PART MISSING", nm)
            continue
        try:
            mod = sys.modules.get(nm) if nm in sys.modules and hasattr(sys.modules[nm], "SCENES") else importlib.import_module(nm)
            scenes += list(mod.SCENES)
        except Exception:
            traceback.print_exc()
            print("PART FAILED", nm)
        fix_path()
    names_seen = [s.name for s in scenes]
    dup = sorted({n for n in names_seen if names_seen.count(n) > 1})
    if dup:
        raise SystemExit(f"scene names used twice in {ch.key}: {dup}")
    have = {n for sc in scenes for n in sc.shots}
    missing = [s.n for s in ch.shots if s.n not in have]
    if missing:
        print("PLACEHOLDER shots", missing)
        scenes.append(_ng.Scene("placeholder", missing, _placeholder(ch, missing), "SPACE"))
    for sc in scenes:
        sc.build = _packed(sc.build)
    _ng.main(ch, scenes)


def _packed(build):
    """Every picture a scene loads is packed into its .blend: the stills pod gets the .blend alone (podrender.sh,
    previs.sh --stills), and a picture that is only a path on the desktop comes back magenta there."""
    def wrapped(scene):
        out = build(scene)
        import bpy
        try:
            bpy.ops.file.pack_all()
        except Exception as e:                    # a picture that cannot be packed: say so, the build goes on
            print("PACK FAILED", e)
        return out
    return wrapped
