"""GPS Down (video 17, photoreal remake), chapter 12 "Thanks for watching", part a: shots 185-189, all of the chapter
(1271 frames, video frames 24050-25320).

Frames here are chapter-local (0 = video frame 24050; see seq.py). Three scenes, one .blend each:
  a_calm      SPACE, the healthy constellation, slowly turning                             shot 185 (showpiece)
  a_threads   TABLE, six everyday models, each on a thread to one satellite                shot 186 (showpiece)
  a_end       SPACE, the Earth and its ring under the 2D cards: like and subscribe, the
              comment card, then the end card with the Earth on the left                   shots 187, 188, 189 (one move)

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/gpsdown/slot.sh "$B" -b --factory-startup -P blender/gpsdown/ch12.py -- --list
  bash blender/gpsdown/slot.sh bash blender/gpsdown/previs.sh ch12 --stills --scene a_threads --jobs 1

On-screen words are the timeline's `text` fields (hud.words). The words of 187-189 are drawn over the picture in
Remotion (src/gpsdown/Remake.tsx): the end card's lettering stands at x 830-1860 of 1920, so by shot 189 the whole ring
is left of it.
"""
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402

CH = seq.chapter(12)
S = CH.shot
W = CH.W


# ============================================================================= helpers


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


def earth_pose(lat, lon, dist, right=0.0, up=0.0, lens=35):
    """Above (lat, lon) at `dist` from the Earth's center; the camera looks `right`, `up` units beside the center, so the
    Earth stands left of and below the picture's middle (orbit.py composes its own views the same way)."""
    a, b = math.radians(lat), math.radians(lon)
    at = Vector((math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a))) * dist
    f = -at.normalized()
    r = f.cross(Vector((0, 0, 1))).normalized()
    tgt = r * right + r.cross(f) * up
    return seq.look(tuple(at + tgt * 0.35), tuple(tgt), lens)


def thicken(threads, k):
    """Everyday threads k times as thick (tablebits.thread: rings of six vertices), to read on a phone before a light wall."""
    for th in threads:
        v = th["obj"].data.vertices
        for i in range(0, len(v), 6):
            c = sum((v[i + j].co for j in range(6)), Vector()) / 6
            for j in range(6):
                v[i + j].co = c + (v[i + j].co - c) * k


def sampled(cam, a, b, fn, step=10):
    """Key the camera through fn(frame) every `step` frames, linear between: an exact path in the numbers of fn."""
    frames = list(range(a, b, step)) + [b]
    for f in frames:
        cam.key(f, fn(f))
    for idb in cam._ids():
        seq.set_linear(idb, set(frames))
    return cam


# ============================================================================= a_calm: shot 185


def scene_a_calm(scene):
    import orbit
    import hud
    s = S(185)
    orbit.build_orbit("GPS", t0=s.a)
    cam = seq.Cam(scene, "cam_185", lens=35, clip=orbit.CLIP).cut(s.a)
    n = s.last - s.a

    def at(f):                                   # walks round the Earth and backs away until the whole ring is in the picture
        t = (f - s.a) / n
        return earth_pose(mix(20, 13, t), mix(-104, -84, t), mix(104, 130, t), -mix(23.0, 27.0, t), mix(3.0, 1.0, t))
    sampled(cam, s.a, s.last, at, 6)
    hud.words(cam, s.a, s.text, [W("free", s.a), W("everywhere", s.a)], hide=s.b, cut=True, edge=0.05, x=-0.82, y=0.27, cap=0.052, align="LEFT")
    hud.check(scene)


# ============================================================================= a_threads: shot 186


def scene_a_threads(scene):
    import tablebits as tb
    import hud
    s = S(186)
    d = tb.build_tablebits("EVERYDAY")
    cam = seq.Cam(scene, "cam_186", lens=40, fstop=2.8).cut(s.a)
    # low beside the phone, looking down the row; up along the threads as they climb; the whole web while "Nobody ..." is said
    wide = W("nobody", s.a)
    cam.path([(s.a, seq.pose((-0.34, -0.06, 0.135), 140, 0.80, 0.02, 40, 4.0)),
              (wide + 8, seq.pose((-0.03, -0.05, 0.245), 110, 1.70, 0.09, 42, 4.0)),
              (s.last + 24, seq.pose((0.012, -0.05, 0.250), 88, 1.70, 0.18, 42, 4.0))])
    thicken(d["threads"], 1.9)
    tb.key_threads(d, s.a + 4, each=6, dur=24)
    tb.key_pulses(d, s.a, s.last, 0.35)
    tb.key_flash(d["models"]["lightbar"], s.a, s.last, 14)
    hud.words(cam, wide + 20, s.text, wide, hide=s.b, cut=True, ink=True, edge=0.05, follow=True, cap=0.047)
    hud.check(scene)


# ============================================================================= a_end: shots 187, 188, 189 (one move)


def scene_a_end(scene):
    import orbit
    s0, s1, s2 = S(187), S(188), S(189)
    orbit.build_orbit("GPS", t0=s0.a)
    cam = seq.Cam(scene, "cam_187", lens=35, clip=orbit.CLIP).cut(s0.a)
    a, b, z = s0.a, s2.a, s2.last

    def at(f):                                   # aside to the end card's framing under the two cards, then a very slow drift
        t = smooth((f - a) / (b - a))
        u = (f - a) / (z - a)
        return earth_pose(mix(16, 6, u), mix(-98, -66, u), mix(150, 176, t) + 8 * u, mix(6.0, 60.0, t), mix(-2.0, -4.0, t))
    sampled(cam, a, z, at)
    for card in (s0, s1, s2):
        seq.hold(scene, s0, card)


SCENES = [
    seq.Scene("a_calm", (185,), scene_a_calm, "SPACE"),
    seq.Scene("a_threads", (186,), scene_a_threads, "TABLE"),
    seq.Scene("a_end", (187, 188, 189), scene_a_end, "SPACE"),
]

if __name__ == "__main__":
    seq.parts_main(12)
