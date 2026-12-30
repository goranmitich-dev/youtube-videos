"""New opening (2026-12-28): joins hook-v2 onto the approved narration and writes the -v2 captions and shot list.

Run from the repo root: python3 narration/max737/build-opening-v2.py
Then: python3 scripts/storyboard.py narration/max737/shots-v2.json public/max737/v2/voiceover.captions.json \
        narration/max737/storyboard-v2.md public/max737/v2/timeline.json
Leaves the approved files (voiceover.mp3, voiceover.captions.json, timeline.json, shots.json) alone.
"""
import json, os, subprocess

TTS, OUT = "public/max737/tts", "public/max737/v2"
CUT = 46.22        # s into part1: the pause between "So let's do one." and "In 2011, Boeing had a problem."
HOOK_LEN = 36.01   # s: the new opening, padded with silence, so there is a normal pause at the join
GAP = 0.65         # s between parts, as in the first version
SHIFT = HOOK_LEN - CUT

# ---------- audio ----------
f = (f"[0:a]apad,atrim=0:{HOOK_LEN},asetpts=PTS-STARTPTS[h];[1:a]atrim=start={CUT},asetpts=PTS-STARTPTS,apad=pad_dur={GAP}[a];"
     f"[2:a]apad=pad_dur={GAP}[b];[3:a]apad=pad_dur={GAP}[c];[h][a][b][c][4:a]concat=n=5:v=0:a=1[o]")
inputs = sum((["-i", f"{TTS}/{n}.mp3"] for n in ("hook-v2", "part1", "part2", "part3", "part4")), [])
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", f, "-map", "[o]", "-ar", "44100", "-ac", "1",
                "-c:a", "pcm_s16le", f"{OUT}/voiceover.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/voiceover.wav", "-b:a", "192k", f"{OUT}/voiceover.mp3"], check=True)
os.remove(f"{OUT}/voiceover.wav")

# ---------- captions: 13 new "sentences", then the old ones from S14, shifted ----------
# The new opening has 12 sentences; S2/S3 is one sentence split at "nose", so S14 onward keep their numbers.
hook = json.load(open(f"{TTS}/hook-v2.captions.json"))
old = json.load(open("public/max737/voiceover.captions.json"))
ends = [i for i, c in enumerate(old) if c.get("pageBreakAfter")]
rest = old[ends[12] + 1:]
assert rest[0]["text"].strip() == "In" and rest[1]["text"].strip().startswith("2011")
ms = round(SHIFT * 1000)
for c in rest:
    for k in ("startMs", "endMs", "timestampMs"):
        if c.get(k) is not None:
            c[k] += ms
assert sum(bool(c.get("pageBreakAfter")) for c in hook) == 13
json.dump(hook + rest, open(f"{OUT}/voiceover.captions.json", "w"), indent=1, ensure_ascii=False)

# ---------- shot list: 10 shots + title card, exactly as many as before, so shots 12+ keep their numbers ----------
S = []
def sh(cue, typ, visual, text="", beat=False, **kw):
    d = {"cue": cue, "type": typ, "visual": visual, "text": text}
    if beat: d["beat"] = True
    d.update(kw); S.append(d)

S.append({"chapter": "A sensor the size of your hand"})
sh("S1", "3D", "NEW. First frame: the left angle-of-attack vane up close, a gold fin on its round, screwed-down mount, seen from above and ahead with sky below the fuselage. Needs the new close-up model (the existing one is a plain block). A dark dashed hand outline draws beside it on \"hand\".", "THE SIZE OF YOUR HAND")
sh("S2", "3D", "NEW. The camera pulls straight back from the vane until the whole nose and cockpit windows are in frame, in flight, seen from the plane's left. The vane stays gold and ringed so the eye keeps it.", "ON THE NOSE")
sh("S3", "3D", "Same shot: thin airflow lines stream past; they tilt to come from below, and the vane turns to stay in line with them.", "MEASURES THE ANGLE OF THE AIR", beat=True)
sh("S4", "3D", "From old shots 1 and 3: the white MAX climbing over a calm sea at dawn, side-on, still flying left like shot 2. Generic livery.", "OCTOBER 2018 · A BRAND-NEW 737 MAX")
sh("S4:that", "2D", "NEW. Two needles from one point, no scale: the red SENSOR SAYS needle swings up.", "\"NOSE TOO HIGH\"")
sh("S5", "2D", "Same drawing: a dashed green ACTUAL needle shows the true angle; the gap is marked 21°. Only the difference is sourced, so no other angles on screen.", "IT WASN'T", beat=True)
sh("S6", "2D", "REWORK of old shot 6. Line drawing of the plane: a pulse runs from the vane to the glowing software block, then on to the tail, which tilts on \"pushed\"; a short curved arrow points nose-down.", "THE SOFTWARE BELIEVED IT")
sh("S7", "2D", "NEW, from the kit's trace chart: one MCAS push already drawn, then the pilots' correction in the other color.", "PILOTS: UP")
sh("S8", "2D", "Same chart: the software pushes again; the trace keeps repeating.", "SOFTWARE: DOWN, AGAIN", beat=True)
sh("S9", "2D", "REWORK of old shot 4. Map of the Java Sea: the flight line stops and turns dashed. No aircraft, no impact, no sound effect.", "189 PEOPLE")
sh("S10", "2D", "REWORK of old shot 5, shorter: the map slides to Ethiopia and a second line stops and turns dashed. No sound effect.", "4½ MONTHS LATER · ETHIOPIA")
sh("S11", "3D", "NEW. The nose from straight ahead: a sensor on each side, both ringed in gold, with a line from each down to the MCAS block.", "TWO SENSORS")
sh("S12", "3D", "Same shot: on \"one\", the plane's left sensor (right side of the frame) stays lit and the other goes gray. The left one was the bad one on both flights.", "ONE CONNECTED", beat=True)
sh("S13", "2D", "NEW, from the kit's paper page. A generic certification form (no agency seal, no names) gets an ink stamp on \"approved\".", "APPROVED")
sh("S13:approved", "Title card", "Parchment title card, unchanged. It names the 737 MAX, which the new opening only calls a \"brand-new Boeing 737\".", "ONE SENSOR, TWO CRASHES: THE BOEING 737 MAX", pause_after="S13", seconds=2)

d = json.load(open("narration/max737/shots.json"))
i = [k for k, s in enumerate(d["shots"]) if "chapter" in s][1]
cuts = lambda L: sum("chapter" not in s and not s.get("beat") for s in L)
assert cuts(S) == cuts(d["shots"][:i]) == 11
d["shots"] = S + d["shots"][i:]
d["title"] = "The 737 MAX Had Two Sensors. The Software Listened to One."
json.dump(d, open("narration/max737/shots-v2.json", "w"), indent=1, ensure_ascii=False)
