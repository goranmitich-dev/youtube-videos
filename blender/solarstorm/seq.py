"""Solar Superstorm (video 16, photoreal remake): the chapter helpers.

This is New Glenn's seq.py (blender/newglenn/seq.py: read its docstring, everything in it applies here) pointed at
this video's timeline and captions (public/solarstorm/timeline.json, public/solarstorm/voiceover.captions.json).
A chapter file here is laid out exactly like New Glenn's:

    import seq
    CH = seq.chapter(3)                       # the 3rd of the 13 chapters
    def scene_space_station(scene): ...
    SCENES = [seq.Scene("space_station", (29,), scene_space_station, "SPACE"), ...]
    if __name__ == "__main__":
        seq.main(CH, SCENES)

    blender -b --factory-startup -P blender/solarstorm/ch03.py -- --list
    blender -b --factory-startup -P blender/solarstorm/ch03.py -- <outdir> --scene space_station
    bash blender/solarstorm/previs.sh ch03 --stills        (results under out/solarstorm/r3d/previs/)

Sets (the Scene's last argument):
  SPACE  blender/solarstorm/sun.py, earth.py, craft.py   the Sun and the cloud, the Earth, the spacecraft
  TOWN   blender/solarstorm/town.py, aurora.py, land.py, yard.py   outdoors: the town under the aurora, the camp,
         the field, the ground cut open, the substation yard
  LAB    blender/newglenn/engine_lab.py (the modern test lab) with the transformer of blender/solarstorm/xfmr.py
  TABLE  blender/newglenn/table.py the bright model table, unchanged (import table, table_models as tm); this
         video's models are in blender/solarstorm/track.py, maps.py, period.py, gridmodel.py
  DESK   blender/newglenn/desk.py the bright office desk, unchanged (import desk, desk_props as dp); this video's
         papers and desk instruments are in blender/solarstorm/forecast.py
  CARD   nothing is built: the 2D cards (title, like and subscribe, comment, end card) are drawn in Remotion over
         the 3D picture; a card shot belongs to the scene of the shot before it, which simply goes on.

New Glenn's folder is on the import path after this one, so its set files import by their plain names. No file
here may share a name with a file there, except seq.py and the chNN.py files (this folder comes first).

Shots that do not cut: the cut frames never change (the sound and the captions hang on them). Where two or more
shots are one unbroken camera move (a showpiece), put them in one Scene and give them one Cam with Cam.path();
seq.check_cuts accepts a shot that continues the camera of the shot before it.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NG = os.path.abspath(os.path.join(HERE, "..", "newglenn"))

_spec = importlib.util.spec_from_file_location("ng_seq", os.path.join(NG, "seq.py"))
_ng = importlib.util.module_from_spec(_spec)
sys.modules["ng_seq"] = _ng
_spec.loader.exec_module(_ng)                 # it puts blender/lib and blender/newglenn on the path
_ng.VIDEO = "solarstorm"
if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)                      # this folder first: its chNN.py and seq.py win over New Glenn's

from ng_seq import *  # noqa: E402,F401,F403
from ng_seq import _crisp_line, _mat_color  # noqa: E402,F401

VIDEO = "solarstorm"
ROOT = _ng.ROOT
SENSOR_H = _ng.SENSOR_H

_ng_start = _ng.start


def start(ch, set_name):
    """A fresh scene as long as the chapter. LAB uses the engine room's settings (deep stacks of see-through
    surfaces, a dark world); DESK gets the daylight world; TABLE, SPACE and TOWN set their own world when built."""
    return _ng_start(ch, {"LAB": "ENGINE"}.get(set_name, set_name))


_ng.start = start                             # seq.main() calls it


def look(cam_at, target, lens=None, fstop=None):
    """A pose from where the camera stands and what it looks at (pose() takes orbit numbers)."""
    import math
    dx, dy = cam_at[0] - target[0], cam_at[1] - target[1]
    return _ng.pose(target, math.degrees(math.atan2(-dy, dx)), math.hypot(dx, dy), cam_at[2] - target[2], lens=lens, fstop=fstop)


def hold(scene, shot_from, shot_card):
    """Nothing to build for a 2D card shot: its frames are rendered from the scene of the shot before it, and
    the camera simply goes on (Remotion draws the card over the picture). Kept as a named no-op so a
    chapter file says where its card shots are."""
    return None
