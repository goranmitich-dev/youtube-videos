"""New Glenn (video 18): shared helpers for the chapter sequences (ch04.py and the chapters after it).

A chapter file (chNN.py) builds a few "scenes": one .blend per set state, so a set is built once and every shot
that plays in it reuses it. All frame numbers inside a chapter are CHAPTER-LOCAL: local = video frame minus the
chapter's first video frame, so frame 0 is the chapter's first frame and the rendered files f_0000.png ... line up
with the chapter clip. A scene's .blend spans the whole chapter (frame_start 0, frame_end chapter length - 1) and
only its own shots' frame ranges are rendered from it.

How a chapter file is laid out (see ch04.py):
    import seq
    CH = seq.chapter(4)                         # the 4th chapter of public/newglenn/timeline.json
    def scene_engine_solid(scene): ...          # builds the set, then calls one function per shot
    SCENES = [seq.Scene("eng_solid", (31, 32, 43), scene_engine_solid, "ENGINE"), ...]
    if __name__ == "__main__":
        seq.main(CH, SCENES)

Command line (what seq.main gives every chapter file):
    blender -b --factory-startup -P blender/newglenn/ch04.py -- --list             prints "PLAN {json}": scenes, ranges, shots
    blender -b --factory-startup -P blender/newglenn/ch04.py -- <outdir> --scene eng_glass      builds <outdir>/eng_glass.blend
The driver blender/newglenn/previs.sh reads the plan, builds, renders and encodes (see its header).

Conventions (playbook 7a):
  - Shots: CH.shot(n) -> Shot with .a (first local frame), .b (first frame of the next shot; cuts land here),
    .beats[i].f (local frame of a storyboard beat) and .text / .beats[i].text (the exact on-screen words).
    CH.W("word", after=frame) is the local frame of a spoken word (from voiceover.captions.json).
  - Cameras: one Cam per shot (shot_cam: cut at shot.a, a slow linear push / orbit / drift to shot.b - 1; no
    locked-off frames), or one Cam with Cam.path([...]) for an unbroken move across several shots (Bezier, eased).
    A pose is pose(target, az, dist, height, lens, fstop): the orbit numbers of e2f.Rig.
  - On-screen text: labels(...) stands 3D letters in the camera's view at a given frame (top part of the frame),
    one line per " · " part, each line scaling in at its own frame; paper props are the sets' own functions, moved
    in with slide(). Nothing appears in one frame: scale in (appear), scale out (vanish), slide, or a reveal wipe
    (add_reveal). The only one-frame changes are on cut frames (cut=True, cut_off, only).
    Where the camera travels while words are up, use labels(..., follow=True): the letters ride with the camera and
    keep their place in the picture (attach() does the same for a dial or a card). Over a busy or bright background
    add edge=0.05 (a dark rim) and put the subject to one side so the words stand over something dark.
    Words and the action stay in the top two-thirds (labels' y is measured from the center: keep it above -0.15);
    the bottom fifth belongs to the captions.
  - start() raises Cycles' transparent bounces (16, ENGINE 32): reveal wipes and see-through layers stack up, and
    with e2f's default of 6 hidden ink shows through as gray ghosts.
  - Value nodes ("glass", "phase", "power", "frost", ...) are keyed with val_keys(); flow beads with run_phase().
  - Blender 5 keys are Bezier with auto-clamped handles (ease in and out). linear=True on the helpers makes a
    segment linear (steady drifts, running beads, spinning shafts).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
VIDEO = "newglenn"
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)

SENSOR_H = 36.0 * 9 / 16      # the frame's height on the 36 mm sensor (16:9)

# ----------------------------------------------------------------------------- timeline (no bpy needed)


class Beat:
    def __init__(self, f, visual, text):
        self.f, self.visual, self.text = f, visual, text


class Shot:
    """One storyboard shot in chapter-local frames: a = first frame, b = the next shot's first frame."""

    def __init__(self, raw, first, b):
        self.n = raw["n"]
        self.a = raw["from"] - first
        self.b = b
        self.frames = self.b - self.a
        self.visual = raw["visual"]
        self.text = raw["text"]
        self.set = raw["visual"].split(".")[0].strip()
        self.beats = [Beat(self.a + bt["at"], bt.get("visual", ""), bt.get("text", "")) for bt in raw.get("beats", [])]   # "at" counts from the shot's start

    @property
    def last(self):
        return self.b - 1

    def keys(self):
        """Frames worth a still: start, middle, end, and each beat (and a little after it)."""
        ks = {self.a, self.a + self.frames // 2, self.last}
        for bt in self.beats:
            ks.update((bt.f, min(self.last, bt.f + 20)))
        return sorted(ks)


class Chapter:
    def __init__(self, timeline, title, key):
        shots = [s for s in timeline["shots"] if s["chapter"] == title]
        after = [s for s in timeline["shots"] if s["from"] > shots[-1]["from"]]
        self.title, self.key = title, key
        self.fps = timeline["fps"]
        self.first = shots[0]["from"]
        end = after[0]["from"] if after else timeline["durationInFrames"]
        self.frames = end - self.first
        self.shots = []
        for i, s in enumerate(shots):
            b = (shots[i + 1]["from"] if i + 1 < len(shots) else end) - self.first
            self.shots.append(Shot(s, self.first, b))
        self.by_n = {s.n: s for s in self.shots}
        self._timeline = timeline
        self._words = None

    def shot(self, n):
        return self.by_n[n]

    def L(self, video_frame):
        return video_frame - self.first

    def cuts(self):
        return [s.a for s in self.shots[1:]]

    def words(self):
        """[(local frame, word)] spoken in this chapter."""
        if self._words is None:
            cap = json.load(open(os.path.join(ROOT, "public", VIDEO, "voiceover.captions.json"), encoding="utf-8"))
            pauses = self._timeline.get("pauses", [])
            out = []
            for w in cap:
                s = w["startMs"] / 1000.0
                f = round(s * self.fps + sum(p["seconds"] * self.fps for p in pauses if p["voiceoverAt"] <= s + 1e-6)) - self.first
                if 0 <= f < self.frames:
                    out.append((f, w["text"].strip()))
            self._words = out
        return self._words

    def W(self, word, after=0, nth=1):
        """Local frame where `word` is spoken (the nth time at or after frame `after`)."""
        clean = lambda t: t.lower().strip(".,:;!?\"'")  # noqa: E731
        hits = [f for f, w in self.words() if f >= after and clean(w) == clean(word)]
        if len(hits) < nth:
            raise KeyError(f"word {word!r} not spoken after frame {after} in {self.key}")
        return hits[nth - 1]


def load_timeline():
    return json.load(open(os.path.join(ROOT, "public", VIDEO, "timeline.json"), encoding="utf-8"))


def chapter(which):
    """A chapter by number (1 = the first chapter in the timeline) or by a piece of its title."""
    tl = load_timeline()
    titles = []
    for s in tl["shots"]:
        if s["chapter"] not in titles:
            titles.append(s["chapter"])
    if isinstance(which, int):
        return Chapter(tl, titles[which - 1], f"ch{which:02d}")
    title = next(t for t in titles if which.lower() in t.lower())
    return Chapter(tl, title, f"ch{titles.index(title) + 1:02d}")


# ----------------------------------------------------------------------------- scenes and the render plan


class Scene:
    """One .blend: `build(scene)` builds the set state and animates the shots `shots` (storyboard numbers)."""

    def __init__(self, name, shots, build, set_name="ENGINE"):
        self.name, self.shots, self.build, self.set = name, tuple(shots), build, set_name


def plan(ch, scenes):
    """The render plan: which local frame ranges (inclusive) each scene's .blend renders, and where each shot is."""
    out = {"chapter": ch.key, "title": ch.title, "first": ch.first, "frames": ch.frames, "fps": ch.fps, "cuts": ch.cuts(), "scenes": [], "shots": []}
    owner = {}
    for sc in scenes:
        ranges = []
        for n in sorted(sc.shots, key=lambda n: ch.shot(n).a):
            s = ch.shot(n)
            owner[n] = sc.name
            if ranges and ranges[-1][1] + 1 == s.a:
                ranges[-1][1] = s.last
            else:
                ranges.append([s.a, s.last])
        out["scenes"].append({"name": sc.name, "set": sc.set, "blend": sc.name + ".blend", "shots": list(sc.shots), "ranges": ranges})
    for s in ch.shots:
        if s.n not in owner:
            raise SystemExit(f"shot {s.n} is in no scene")
        out["shots"].append({"n": s.n, "from": s.a, "to": s.last, "scene": owner[s.n], "keys": s.keys(), "text": s.text, "beats": [{"f": b.f, "text": b.text} for b in s.beats]})
    covered = sorted(r for sc in out["scenes"] for r in map(tuple, sc["ranges"]))
    at = 0
    for a, b in covered:
        if a != at:
            raise SystemExit(f"render plan has a gap or overlap at frame {at} (next range starts at {a})")
        at = b + 1
    if at != ch.frames:
        raise SystemExit(f"render plan ends at {at}, chapter has {ch.frames} frames")
    return out


def main(ch, scenes):
    """The command line of a chapter file (see the module docstring)."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--list" in argv or not argv:
        print("PLAN " + json.dumps(plan(ch, scenes)))
        return
    outdir = os.path.abspath(argv[0])
    name = argv[argv.index("--scene") + 1]
    sc = next(s for s in scenes if s.name == name)
    scene = start(ch, sc.set)
    sc.build(scene)
    check_cuts(scene, ch, sc)
    os.makedirs(outdir, exist_ok=True)
    import bpy
    path = os.path.join(outdir, sc.name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("SAVED", path, "shots", list(sc.shots), "frames", ch.frames)
    if os.environ.get("E2F_LABEL_FRAMES"):               # which frames show crisp mid-air words (to re-render only those)
        with open(os.path.join(outdir, sc.name + ".labels.json"), "w") as f:
            json.dump(label_frames(scene), f)


def label_frames(scene):
    """The frames on which a crisp label (seq.labels) is in the render: not hidden and scaled in. Read from the
    labels' own keys, so no frame has to be evaluated."""
    import bpy
    out = set()
    for o in bpy.data.objects:
        if not o.get("e2f_label"):
            continue
        fc = {(c.data_path, c.array_index): c for c in fcurves(o)}
        hide, scale = fc.get(("hide_render", 0)), fc.get(("scale", 0))
        for f in range(scene.frame_start, scene.frame_end + 1):
            hidden = (hide.evaluate(f) > 0.5) if hide else o.hide_render
            size = scale.evaluate(f) if scale else o.scale.x
            if not hidden and abs(size) > 0.002:
                out.add(f)
    return sorted(out)


# ----------------------------------------------------------------------------- everything below needs bpy


def start(ch, set_name):
    """A fresh scene as long as the chapter, with the render settings the set's own stills used."""
    import e2f
    scene = e2f.reset(fps=ch.fps, frames=ch.frames)
    e2f.cycles(scene, samples=48, threshold=0.03)
    scene.cycles.transparent_max_bounces = 16          # wipes (add_reveal) are see-through layers; too few and they cast shadows
    if set_name == "ENGINE":
        scene.cycles.transparent_max_bounces = 32      # the glass shell and the flames are stacks of see-through surfaces
        scene.cycles.max_bounces = 8
        e2f.world(scene, (0.006, 0.008, 0.012))
    elif set_name == "DESK":
        import desk
        desk.daylight_world(scene)
    return scene                                       # TABLE: table.build_table() sets its own world


def check_cuts(scene, ch, sc):
    """Every shot of the scene must start under a camera marker or continue the camera of the shot before it."""
    marks = sorted(m.frame for m in scene.timeline_markers)
    for n in sc.shots:
        s = ch.shot(n)
        if not any(m <= s.a for m in marks):
            raise SystemExit(f"shot {n} (frame {s.a}) has no camera")
    for m in marks:
        if m not in [s.a for s in ch.shots]:
            raise SystemExit(f"camera cut at frame {m} is not on a shot boundary")


# ---- keyframes


def fcurves(idblock):
    """All F-curves of a datablock (Blender 5 keeps them in the action's channel bags)."""
    ad = getattr(idblock, "animation_data", None)
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "layers"):
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                bag = strip.channelbag(ad.action_slot)
                if bag:
                    out += list(bag.fcurves)
        return out
    return list(act.fcurves)


def set_linear(idblock, frames=None, path=None):
    """Make the segments that START at `frames` (all keys if None) linear, on the curves whose path contains `path`."""
    for fc in fcurves(idblock):
        if path and path not in fc.data_path:
            continue
        for k in fc.keyframe_points:
            if frames is None or round(k.co[0]) in frames:
                k.interpolation = "LINEAR"
        fc.update()


def keys(target, path, pts, linear=False, index=-1):
    """Key a property through [(frame, value), ...]: eased (Bezier) or linear segments."""
    import e2f
    for f, v in pts:
        e2f.key(target, path, f, v, index)
    if linear:
        set_linear(target.id_data, {f for f, _ in pts}, path)


def node(mat, name):
    """The output socket of a material's Value node (the sets name theirs: glass, phase, power, frost, ...)."""
    return mat.node_tree.nodes[name].outputs[0]


def val_keys(mat, name, pts, linear=False):
    """Key a material's Value node `name` through [(frame, value), ...]."""
    sock = node(mat, name)
    for f, v in pts:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
    if linear:
        set_linear(mat.node_tree, {f for f, _ in pts}, f'nodes["{name}"]')


def run_phase(mat, a, b, speed, start=0.0, name="phase"):
    """Run a flow material's beads from frame a to b at `speed` (the node's units per second), steadily."""
    fps = 30.0
    val_keys(mat, name, [(a, start), (b, start + speed * (b - a) / fps)], linear=True)


def socket_keys(sock, pts, linear=False):
    """Key any node socket (an emission strength, say) through [(frame, value), ...]."""
    for f, v in pts:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
    if linear:
        set_linear(sock.id_data, {f for f, _ in pts})


def step(target, path, frame, before, after):
    """A value that changes on a cut: `before` up to frame - 1, `after` from `frame`."""
    import e2f
    e2f.key(target, path, frame - 1, before)
    e2f.key(target, path, frame, after)
    set_linear(target.id_data, {frame - 1}, path)


def spin(obj, pts, axis=2):
    """Turn an object around one axis with speeds given in degrees per frame: pts = [(frame, speed), ...].
    The speed ramps linearly between the points, so the angle is smooth; it is keyed every 2 frames."""
    import e2f
    pts = sorted(pts)
    ang, f, out = 0.0, pts[0][0], []
    last = pts[-1][0]

    def speed_at(x):
        for (f0, s0), (f1, s1) in zip(pts, pts[1:]):
            if f0 <= x <= f1:
                return s0 + (s1 - s0) * (x - f0) / max(1e-9, f1 - f0)
        return pts[-1][1]

    while f <= last:
        out.append((f, ang))
        ang += speed_at(f) + speed_at(f + 1)          # two frames, trapezoid
        f += 2
    for fr, a in out:
        e2f.key(obj, "rotation_euler", fr, math.radians(a), axis)
    set_linear(obj, None, "rotation_euler")


def only(objs, a, b, children=True):
    """Render these objects only on frames a..b-1 (a shot's own props in a scene that holds several shots)."""
    import e2f
    for o in objs:
        e2f.visible(o, a if a > 0 else None, b, children=children)


def appear(obj, frame, dur=10):
    """Scale in from nothing (hidden before `frame`)."""
    import e2f
    s = obj.scale.x
    e2f.pop(obj, frame, dur, s)


def vanish(obj, frame, dur=8):
    """Scale out to nothing, gone by `frame`."""
    import e2f
    e2f.pop_out(obj, frame - dur, dur)
    for o in obj.children_recursive:
        for p in ("hide_render", "hide_viewport"):
            e2f.key(o, p, frame, False)
            e2f.key(o, p, frame + 1, True)


def cut_off(obj, frame):
    """Hide from `frame` on (use on a cut)."""
    import e2f
    for o in [obj] + list(obj.children_recursive):
        for p in ("hide_render", "hide_viewport"):
            e2f.key(o, p, frame - 1, False)
            e2f.key(o, p, frame, True)


def slide(obj, a, b, offset, settle=True):
    """Slide an object into its place from `offset` away (start it outside the frame), frames a..b; hidden before a."""
    import e2f
    from mathutils import Vector
    end = Vector(obj.location)
    e2f.visible(obj, a, None)
    e2f.key(obj, "location", a, tuple(end + Vector(offset)))
    e2f.key(obj, "location", b, tuple(end))
    if not settle:
        set_linear(obj, {a}, "location")


# ---- cameras


def pose(target, az, dist, height, lens=None, fstop=None):
    """A camera pose in e2f.Rig's orbit numbers: look at `target` from `dist` away (horizontally), `height` above
    it, at azimuth `az` (0 = camera on +X; positive swings it toward -Y)."""
    return {"target": tuple(target), "az": az, "dist": dist, "height": height, "lens": lens, "fstop": fstop}


def nudge(p, push=0.0, orbit=0.0, rise=0.0, pan=(0, 0, 0), lens=None):
    """The pose a slow move ends on: `push` = fraction closer, `orbit` degrees, `rise` meters, `pan` moves the target."""
    q = dict(p)
    q["target"] = tuple(a + b for a, b in zip(p["target"], pan))
    q["az"] = p["az"] + orbit
    q["dist"] = p["dist"] * (1 - push)
    q["height"] = p["height"] * (1 - push) + rise
    if lens:
        q["lens"] = lens
    return q


class Cam:
    """A camera on an e2f.Rig, with the chapter's conventions: cut() on a shot boundary, drift() for a slow steady
    move through one shot, path() for an eased move through many key poses, view() to place things in its picture."""

    def __init__(self, scene, name, lens=35, fstop=None, clip=(0.02, 200.0), shift=0.0, col=None):
        import e2f
        self.scene = scene
        self.rig = e2f.Rig(name, lens=lens, fstop=fstop or 8.0, col=col)
        d = self.rig.cam.data
        d.clip_start, d.clip_end = clip
        d.dof.use_dof = fstop is not None
        d.shift_y = shift
        self.name = name

    def cut(self, frame):
        import e2f
        e2f.cut_to(self.scene, self.rig, frame)
        return self

    def key(self, frame, p):
        self.rig.pose(frame, p["target"], p["az"], p["dist"], p["height"], p.get("lens"), p.get("fstop"))

    def _ids(self):
        return (self.rig.pivot, self.rig.cam, self.rig.cam.data)

    def drift(self, a, b, p0, p1):
        """A steady (linear) move from pose p0 at frame a to p1 at frame b."""
        self.key(a, p0)
        self.key(b, p1)
        for idb in self._ids():
            set_linear(idb, {a})
        return self

    def path(self, pts):
        """An eased move through [(frame, pose), ...] (Bezier: it slows at a pose only where the move turns back)."""
        for f, p in pts:
            self.key(f, p)
        return self

    def view(self, frame):
        """(camera world matrix, lens) at a frame, with the animation evaluated."""
        import bpy
        self.scene.frame_set(frame)
        bpy.context.view_layer.update()
        return self.rig.cam.matrix_world.copy(), self.rig.cam.data.lens

    def point(self, frame, x=0.0, y=0.0, depth=1.0):
        """The world point that sits at (x, y) in the picture at `frame`, `depth` meters in front of the camera.
        x and y are fractions of the frame HEIGHT from the middle (y = +0.5 is the top edge, x = +0.89 the right)."""
        from mathutils import Vector
        m, lens = self.view(frame)
        fh = depth * SENSOR_H / lens
        return m @ Vector((x * fh, y * fh, -depth)), fh, m


def shot_cam(scene, shot, p0, p1=None, lens=35, fstop=None, clip=(0.02, 200.0), shift=0.0, **move):
    """The standard camera of one shot: a cut at shot.a and a slow steady move to its last frame. Give the end
    pose p1, or the move as nudge() words: push=0.08 (8 % closer), orbit=5, rise=0.1, pan=(dx, dy, dz)."""
    cam = Cam(scene, f"cam_{shot.n}", lens=p0.get("lens") or lens, fstop=p0.get("fstop") or fstop, clip=clip, shift=shift)
    if p1 is None:
        p1 = nudge(p0, **(move or {"push": 0.06}))
    cam.cut(shot.a)
    cam.drift(shot.a, shot.last, p0, p1)
    return cam


# ---- on-screen text


def label_mat(strength=0.55):
    """The label letters' material: the sets' own "label" (warm white, glowing a little), or a brighter one."""
    import bpy
    import e2f
    name = "label" if abs(strength - 0.55) < 1e-6 else f"label_{strength:g}"
    return bpy.data.materials.get(name) or e2f.mat_plain(name, (0.80, 0.74, 0.58), rough=0.55, emission=strength)


def edge_mat():
    import bpy
    import e2f
    return bpy.data.materials.get("label_edge") or e2f.mat_plain("label_edge", (0.004, 0.004, 0.005), rough=0.9)


# The look of the mid-air words (the owner's choice for video 18, 2026-12-30, from full-size comparison stills).
#   crisp:   thin flat letters that give off their own even light and are seen only by the camera: they light nothing,
#            cast no shadow and are in no reflection. Bright warm white; where the label's material is dark ink
#            (bright rooms) or a color of its own, that color, flat. `edge` gives a thin outline, dark round bright
#            letters and pale round dark ones.
#   classic: raised cream letters lit by the scene's lamps, as first rendered. Off the lens axis their shaded sides
#            show and the letters run together ("fuzzy", the owner). Kept for chapter 6's statement over the water
#            (shots 71-72), which the owner asked to leave exactly as it is: labels(..., style="classic").
LABEL_STYLE = os.environ.get("E2F_LABEL_STYLE", "crisp")
LABEL_GLOW = float(os.environ.get("E2F_LABEL_GLOW", "2.6"))          # the bright letters' strength
LABEL_WARM = (0.93, 0.88, 0.74)


def flat_mat(name, color, strength=1.0, alpha=1.0):
    """An even color that the scene's lights do not shade (pure emission), see-through if alpha < 1."""
    import bpy
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
    em.inputs["Strength"].default_value = strength
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    for holder in (m, getattr(m, "cycles", None)):
        if holder is not None and hasattr(holder, "emission_sampling"):
            holder.emission_sampling = "NONE"          # never sampled as a lamp
    return m


def camera_only(obj):
    """Seen by the camera and by nothing else: no light on the set, no reflection, no shadow."""
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(obj, a, False)
    return obj


def _mat_color(mat):
    if mat is not None and mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                c = n.inputs["Base Color"].default_value
                return (c[0], c[1], c[2])
    return (0.80, 0.74, 0.58)


def _crisp_line(name, body, h, col, mat, align, edge):
    """One line of words in the crisp style. h: letter height in meters. Returns the text object."""
    import bpy
    import e2f
    c = _mat_color(mat)
    dark = (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) < 0.25         # dark ink, for a bright room
    ink = dark or max(abs(c[0] - 0.80), abs(c[1] - 0.74), abs(c[2] - 0.58)) > 0.02      # or a color of the caller's own
    key = "%02x%02x%02x" % tuple(int(255 * min(1.0, v)) for v in c)
    face = flat_mat(f"lab_ink_{key}", c, 1.0) if ink else flat_mat(f"lab_face_{LABEL_GLOW:g}", LABEL_WARM, LABEL_GLOW)
    t = e2f.text(name, body, h, (0, 0, 0), 0.0, col, face, extrude=h * 0.006, align=align)
    t.data.bevel_depth = 0.0
    t.data.space_character = 1.05
    camera_only(t)
    t["e2f_label"] = 1                                    # scripts can find the frames that show these words
    if edge:
        # A ring of plain copies just behind the letters: an even outline with round corners (pushing the letters'
        # outline outward instead grows spikes on M and Y).
        rim = flat_mat("lab_rim_pale", (0.86, 0.86, 0.84), 1.0) if dark else flat_mat("lab_rim_dark", (0.004, 0.004, 0.005), 1.0)
        w = min(edge, 0.06)
        for k in range(12):
            a = 2.0 * math.pi * k / 12
            cu = t.data.copy()
            cu.materials.clear()
            cu.materials.append(rim)
            cu.extrude = h * 0.001
            o = bpy.data.objects.new(f"{name}_rim{k}", cu)
            for coll in t.users_collection:
                coll.objects.link(o)
            o.parent = t
            o.location = (h * w * math.cos(a), h * w * math.sin(a), -h * (0.012 + 0.0005 * k))
            o.rotation_euler = (0, 0, 0)
            camera_only(o)
    return t


def labels(cam, frame, text, show, hide=None, x=0.0, y=0.33, size=0.058, depth=None, near=0.45, col=None, name=None, small=0.78, cut=False,
           align="CENTER", mat=None, follow=False, edge=0.0, gap=1.3, thick=0.12, style=None):
    """Stand the on-screen words in the scene as 3D letters, facing the camera as it is at `frame`.

    text: the storyboard's words. " · " splits them into lines (or give the lines as a list, to break a long line:
    the words stay the same); lines after the first are `small` times the size; `gap` is the line pitch in letter heights.
    show: the frame each line scales in at (one number, or one per line). hide: frame they are gone by (scaled out;
    cut=True hides them on that frame instead, for a shot boundary with a cut). None = they stay.
    x, y: where the first line's middle stands in the picture at `frame`, as fractions of the frame height from the
    center (y = 0.33 is in the top fifth); size: letter height as a fraction of the frame height.
    depth: meters from the camera (default: `near` of the way from the camera's target toward the camera; letters
    near the camera drift across the picture when it moves, letters at the target's depth can be hidden by parts
    in front, and with a wide aperture only letters near the target are sharp).
    follow=True: the letters ride with the camera (they keep their place in the picture): for a camera that travels
    while the words are up. Otherwise they stand still in the scene.
    edge: a rim around the letters (fraction of the letter height, 0.05 is plenty) for busy or bright backgrounds.
    mat: only its color matters in the crisp style: a dark one gives ink letters, anything else the bright letters.
    style: "crisp" or "classic" (see LABEL_STYLE, the default). thick: classic only, how far the letters are raised,
    as a fraction of their height.
    Returns the text objects."""
    import e2f
    from mathutils import Vector
    lines = text.split(" · ") if isinstance(text, str) else list(text)
    shows = list(show) if isinstance(show, (list, tuple)) else [show] * len(lines)
    m, lens = cam.view(frame)
    if depth is None:
        to_target = (cam.rig.pivot.matrix_world.translation - m.translation).length
        depth = to_target * (1 - near)
    fh = depth * SENSOR_H / lens
    name = name or f"label_{frame}"
    out = []
    styled = (style or LABEL_STYLE) != "classic"
    yy = y
    for i, (body, f) in enumerate(zip(lines, shows)):
        s = size * (1.0 if i == 0 else small)
        if i:
            yy -= gap * (size * (1.0 if i == 1 else small) * 0.5 + s * 0.5)
        if styled:
            t = _crisp_line(f"{name}_{i}", body, s * fh, col, mat or label_mat(), align, edge)
        else:
            t = e2f.text(f"{name}_{i}", body, s * fh, (0, 0, 0), 0.0, col, mat or label_mat(), extrude=s * fh * thick, align=align)
        local = Vector((x * fh, yy * fh, -depth))
        if follow:
            t.parent = cam.rig.cam
            t.location = local
            t.rotation_euler = (0, 0, 0)
        else:
            t.location = m @ local
            t.rotation_euler = m.to_euler()
        if edge and not styled:
            r = e2f.text(f"{name}_{i}_edge", body, s * fh, (0, 0, 0), 0.0, col, edge_mat(), extrude=s * fh * 0.01, align=align)
            r.data.offset = edge * s * fh
            r.data.bevel_depth = 0.0
            r.parent = t
            r.location = (0, 0, -(thick + 0.04) * s * fh)
            r.rotation_euler = (0, 0, 0)
        appear(t, f)
        if hide is not None:
            cut_off(t, hide) if cut else vanish(t, hide)
        out.append(t)
    return out


def attach(obj, cam, frame, x=0.0, y=0.0, depth=1.0, follow=True):
    """Put any object (a dial, a card) at (x, y) in the camera's picture at `frame`, facing the camera; with follow it
    rides with the camera. Its own +Z must be its face (the label letters' convention). Returns the frame height there."""
    from mathutils import Vector
    m, lens = cam.view(frame)
    fh = depth * SENSOR_H / lens
    local = Vector((x * fh, y * fh, -depth))
    if follow:
        obj.parent = cam.rig.cam
        obj.location, obj.rotation_euler = local, (0, 0, 0)
    else:
        obj.location, obj.rotation_euler = m @ local, m.to_euler()
    return fh


# ---- materials and meshes


def own_material(obj, suffix, slot=0):
    """Give an object its own copy of its material, so its Value nodes can be keyed apart from the others'."""
    mat = obj.data.materials[slot].copy()
    mat.name = f"{obj.data.materials[slot].name}_{suffix}"
    obj.data.materials[slot] = mat
    return mat


def add_reveal(mat, coord="UV", axis="X", soft=0.02, name="reveal", start=1.0e6):
    """Add a wipe to a material: it shows only where the coordinate is below the Value node `name` (see-through
    beyond it, over `soft` units). coord "UV": along a flow tube (UV.x is meters along the path); "OBJECT": along
    an axis of the object. The node starts at `start`, far past the end, so nothing changes until it is keyed."""
    import e2f
    import engine_parts as ep
    nd = e2f.Nodes(mat.node_tree)
    out = next(n for n in nd.n if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    nd.l.new(tc.outputs["UV" if coord == "UV" else "Object"], sep.inputs[0])
    front = ep._value(nd, name, start)
    d = nd.math("DIVIDE", nd.math("SUBTRACT", front, sep.outputs[axis]), soft, clamp=True)       # 1 behind the front, 0 past it
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    nd.l.new(d, mix.inputs[0])
    nd.l.new(tr.outputs[0], mix.inputs[1])
    nd.l.new(src, mix.inputs[2])
    nd.l.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def split_mesh(obj, pred, name, col=None):
    """Move the faces whose middle satisfies pred(Vector, in the object's own coordinates) into a new object with
    the same place, parent and materials (the sets merge many parts into one mesh per material)."""
    import bmesh
    import bpy
    new = obj.copy()
    new.data = obj.data.copy()
    new.name = name
    new.animation_data_clear()
    for c in obj.users_collection:
        c.objects.link(new)
    for o, keep in ((obj, False), (new, True)):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        gone = [f for f in bm.faces if bool(pred(f.calc_center_median())) != keep]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    bpy.context.view_layer.update()
    return new


def reparent(obj, parent):
    """Parent without moving."""
    import bpy
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()
    obj.matrix_world = mw
