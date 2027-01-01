"""737 MAX (video 14, photoreal remake), chapter 9 "Grounded", part b: shots 117-124, chapter-local frames 1010-2113 (see seq.py).

Scenes, one .blend each:
  b_court   DESK, the court papers: the money card slides in beside them (117); the red BREACHED? tag lands (120)   shots 117, 120
  b_coins   TABLE, $2.5 billion in coins: the camera leans from the airlines' tower to the families' stack          shot 118
  b_plug    TABLE, the cabin section with the door plug a little proud of its frame; the OREGON tag                 shot 119
  b_line    DESK, the paper timeline: flags stand up as they are named                                              shots 121, 122, 124
  b_quote   DESK, the judge's words on a card, marked as paraphrased; a highlighter goes over the last of them      shot 123

  B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
  bash blender/max737/slot.sh "$B" -b --factory-startup -P blender/max737/ch09.py -- --list
  bash blender/max737/slot.sh bash blender/max737/previs.sh ch09 --stills --scene b_line --jobs 1

On-screen words are the timeline's `text` fields, in ink in mid-air, except: shots 121 and 122 are printed on the
timeline's flags, and shot 123 is printed on the quote card (the whole string).
Added to the sets here: land() (calmer arrivals than the sets' own), big_flags() (larger print on the flags),
the quote card's own line breaks (b_quote), a larger OREGON tag (b_plug).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402
import words  # noqa: E402
from seq import nudge, pose  # noqa: E402

CH = seq.chapter(9)
S = CH.shot
W = CH.W


# ============================================================================= helpers


def view_pose(P, name, **over):
    """A view of maxdocs (name, target, az, dist, height, lens, fstop) as a seq pose."""
    v = next(v for v in P["views"] if v[0] == name)
    p = pose(v[1], v[2], v[3], v[4], lens=v[5], fstop=v[6])
    p.update(over)
    return p


def texts(root):
    """{printed text: object} of a paper prop."""
    return {o.data.body: o for o in root.children_recursive if o.type == "FONT"}


def land(obj, a, b, offset):
    """A prop comes in calmly from `offset` away and lies still from frame b on; hidden before a. It travels first
    and settles at the end, so it never cuts through the paper it lands on."""
    import e2f
    from mathutils import Vector
    end = Vector(obj.location)
    off = Vector(offset)
    e2f.visible(obj, a, None)
    n = 12
    for k in range(n + 1):
        t = k / n
        go = (1 - t) ** 3                                  # across: fast first, then slower and slower
        down = (1 - t) ** 2
        e2f.key(obj, "location", a + (b - a) * t, tuple(end + Vector((off.x * go, off.y * go, off.z * down))))


def fit_text(o, size, width):
    """Print as large as `size` if it stays within `width`."""
    import desk_props as dp
    o.data.size = size
    dp.fit_width(o, width)


def big_flags(P, flags):
    """The flags' print as large as their cards allow (the words of shots 121 and 122 are read from them)."""
    for (root, _), (date, body) in zip(P["flags"], flags):
        t = texts(root)
        fit_text(t[date], 0.0215, 0.160)
        t[date].location.y = 0.0168
        fit_text(t[body], 0.0265, 0.164)
        t[body].location.y = -0.0135 - 0.36 * t[body].data.size


# ============================================================================= 117, 120: the court papers


def scene_b_court(scene):
    import maxdocs as md
    import papers as pp
    P = md.build_docs("COURT", scene)
    pp.set_shown(P["quote"].root, False)

    # 117: the papers; the card with the admission slides in on "two employees", its figure comes up on "billion"
    s = S(117)
    p0 = view_pose(P, "stack")
    p0 = nudge(p0, push=-0.10, orbit=3, pan=(0.005, 0.066, 0))
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.09, orbit=-6, pan=(0.008, -0.004, 0)))
    two = W("two", s.a)
    money = P["money"].root
    figure = texts(money)["$2.5 BILLION"]
    land(money, two - 14, two + 8, (0.42, 0.02, 0.03))
    seq.appear(figure, W("billion", s.a) - 4)
    words.say(cam, s.a, s.text, [W("2021", s.a), W("2021", s.a), W("billion", s.a)], hide=s.b, cut=True, ink=True, edge=0.05)

    # 120: the same papers, closer; the red tag lands on "broken"
    s = S(120)
    pp.key_hide(money, s.a)
    p0 = view_pose(P, "stack")
    p0 = nudge(p0, push=0.04, orbit=-5, pan=(-0.115, 0.050, 0))
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.07, orbit=4))
    hit = W("broken", s.a)
    land(P["tag"].root, hit - 14, hit + 4, (-0.24, -0.13, 0.10))
    words.say(cam, s.a, s.text, W("said", s.a), hide=s.b, cut=True, ink=True, edge=0.05)
    words.check(scene)


# ============================================================================= 118: where the money went


def scene_b_coins(scene):
    import maxbits as mb
    s = S(118)
    beat = s.beats[0]
    B = mb.build_bits("COINS", scene)
    p0 = nudge(mb.view_pose("COINS", "coins", B), push=-0.05, orbit=3, pan=(0.045, 0, -0.022))
    p1 = nudge(p0, push=0.10, orbit=-9, pan=(0.022, 0, -0.008))
    cam = seq.shot_cam(scene, s, p0, p1)
    lit = W("hundred", beat.f)
    mb.key_light(B, s.a, 0.0)
    mb.key_light(B, lit - 4, 0.0)
    mb.key_light(B, lit + 24, 1.0, dim=0.35)
    words.say(cam, s.a, s.text, W("went", s.a), hide=s.b, cut=True, ink=True, edge=0.05, x=-0.12, y=0.36, align="LEFT")
    words.say(cam, beat.f, beat.text, beat.f, hide=s.b, cut=True, ink=True, edge=0.05, x=-0.12, y=0.22, align="LEFT")
    words.check(scene)


# ============================================================================= 119: the door plug


def scene_b_plug(scene):
    import maxbits as mb
    s = S(119)
    B = mb.build_bits("PLUG", scene)
    p0 = nudge(mb.view_pose("PLUG", "plug", B), push=-0.04, orbit=-4, pan=(0.010, 0, 0.040))
    cam = seq.shot_cam(scene, s, p0, nudge(p0, push=0.14, orbit=17, pan=(0.018, 0, 0.004)))
    tag = B["tag"]["root"]                                 # larger than the set's, and clear of the stand, so OREGON reads
    tag.scale = (1.75,) * 3
    tag.location.x += 0.048
    seq.appear(tag, W("over", s.a))
    door = W("door", s.a)
    words.say(cam, s.a, s.text, [door, door, W("different", s.a)], hide=s.b, cut=True, ink=True, edge=0.05, y=0.42)
    words.check(scene)


# ============================================================================= 121, 122, 124: the timeline


def scene_b_line(scene):
    import maxdocs as md
    P = md.build_docs("LINE", scene)
    import bpy
    import papers as pp
    pp.set_shown(bpy.data.objects["hard_hat"], False)      # shot 124's words stand where the hat and the folders lie
    pp.key_hide(bpy.data.objects["file_stack"], S(124).a)
    big_flags(P, md.FLAGS)
    s1, s2, s3 = S(121), S(122), S(124)
    for i, f in enumerate((W("guilty", s1.a), W("threw", s1.a), W("new", s1.a), W("dismissed", s2.a), W("turned", s3.a))):
        md.key_flag(P, i, f)

    p0 = nudge(view_pose(P, "deal"), push=-0.03, orbit=5, pan=(-0.03, 0.0, 0.0))
    seq.shot_cam(scene, s1, p0, nudge(p0, push=0.05, orbit=-9, pan=(0.055, 0, 0)))

    p0 = nudge(view_pose(P, "dismissed"), push=-0.06, orbit=4, pan=(-0.03, 0.0, 0.0))
    seq.shot_cam(scene, s2, p0, nudge(p0, push=0.06, orbit=-7, pan=(0.045, 0, 0)))

    p0 = nudge(view_pose(P, "denied"), push=-0.10, orbit=5, pan=(-0.03, 0.030, 0.0))
    cam = seq.shot_cam(scene, s3, p0, nudge(p0, push=0.07, orbit=-8, pan=(0.035, 0, 0)))
    words.say(cam, s3.a, s3.text, [W("2026", s3.a), W("appeals", s3.a)], hide=s3.b, cut=True, ink=True, edge=0.05)
    words.check(scene)


# ============================================================================= 123: the judge


def scene_b_quote(scene):
    import maxdocs as md
    import papers as pp
    s = S(123)
    P = md.build_docs("COURT", scene, source="NOVEMBER 2025")
    q = P["quote"].root
    T = texts(q)
    z = T["NOVEMBER 2025"].location.z - md.Z_INK
    for body, o in T.items():                              # the set's own lines go; a paraphrase carries no quotation mark
        if body != "NOVEMBER 2025":
            pp.set_shown(o, False)
    lines = ("JUDGE:", "NOT IN THE PUBLIC INTEREST,", "BUT NO POWER TO STOP IT", "(paraphrased)")
    assert " ".join(lines) == s.text, s.text
    row = [md.T(q, body, size, 0.0, y, z, max_w=0.268) for body, size, y in zip(lines, (0.0190, 0.0220, 0.0220, 0.0170), (0.053, 0.024, -0.006, -0.030))]
    mark = md._band(P, row[2], z)
    pp.key_wipe(mark, W("but", s.a), W("stop", s.a))
    pp.key_show(mark, W("but", s.a) + 1)
    p0 = nudge(view_pose(P, "quote"), push=0.0, orbit=4)
    seq.shot_cam(scene, s, p0, nudge(p0, push=0.10, orbit=-7))
    words.check(scene)


SCENES = [
    seq.Scene("b_court", (117, 120), scene_b_court, "DESK"),
    seq.Scene("b_coins", (118,), scene_b_coins, "TABLE"),
    seq.Scene("b_plug", (119,), scene_b_plug, "TABLE"),
    seq.Scene("b_line", (121, 122, 124), scene_b_line, "DESK"),
    seq.Scene("b_quote", (123,), scene_b_quote, "DESK"),
]

if __name__ == "__main__":
    seq.parts_main(9)
