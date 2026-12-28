"""New opening (2026-12-28): joins hook-v2 onto the approved narration and writes the -v2 captions and shot list.

Run it only before the v2 files are copied over the approved ones (it reads those), from the repo root:
  python3 narration/titan/build-opening-v2.py
  python3 scripts/storyboard.py narration/titan/shots-v2.json public/titan/v2/voiceover.captions.json \
        narration/titan/storyboard-v2.md public/titan/v2/timeline.json
Leaves the approved files alone.
"""
import json, os, subprocess

TTS, OUT = "public/titan/tts", "public/titan/v2"
CUT = 44.90        # s into part1: the pause between "So let's do one." and "Start with the physics."
HOOK_LEN = 34.60   # s: the new opening, padded with silence; the join is a 0.6 s pause. 10.3 s shorter = exactly 309 frames
GAP = 0.65         # s between parts, as in the first version
SHIFT = HOOK_LEN - CUT

f = (f"[0:a]apad,atrim=0:{HOOK_LEN},asetpts=PTS-STARTPTS[h];[1:a]atrim=start={CUT},asetpts=PTS-STARTPTS,apad=pad_dur={GAP}[a];"
     f"[2:a]apad=pad_dur={GAP}[b];[3:a]apad=pad_dur={GAP}[c];[h][a][b][c][4:a]concat=n=5:v=0:a=1[o]")
inputs = sum((["-i", f"{TTS}/{n}.mp3"] for n in ("hook-v2", "part1", "part2", "part3", "part4")), [])
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", f, "-map", "[o]", "-ar", "44100", "-ac", "1",
                "-c:a", "pcm_s16le", f"{OUT}/voiceover.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/voiceover.wav", "-b:a", "128k", f"{OUT}/voiceover.mp3"], check=True)
os.remove(f"{OUT}/voiceover.wav")

# Captions: the new opening's 9 sentences are split into 14 caption pages, so S15 onward keep their numbers.
hook = json.load(open(f"{TTS}/hook-v2.captions.json"))
old = json.load(open("public/titan/voiceover.captions.json"))
ends = [i for i, c in enumerate(old) if c.get("pageBreakAfter")]
rest = old[ends[13] + 1:]
assert "".join(c["text"] for c in rest[:4]).strip() == "Start with the physics."
for c in rest:
    for k in ("startMs", "endMs", "timestampMs"):
        if c.get(k) is not None:
            c[k] += round(SHIFT * 1000)
assert sum(bool(c.get("pageBreakAfter")) for c in hook) == 14
json.dump(hook + rest, open(f"{OUT}/voiceover.captions.json", "w"), indent=1, ensure_ascii=False)

# Shots: 9 plus the title card, as before, so shots 11+ keep their numbers.
S = []
def sh(cue, typ, visual, text="", beat=False, **kw):
    d = {"cue": cue, "type": typ, "visual": visual, "text": text}
    if beat: d["beat"] = True
    d.update(kw); S.append(d)

S.append({"chapter": "A bang on the way up"})
sh("S1", "3D", "NEW. First frame: the sub large in frame, seen from below, nose up and climbing toward the light. Far below, the Titanic's silhouette on a dark sea floor, sinking away as the sub rises.", "JULY 2022 · ON THE WAY UP FROM THE TITANIC")
sh("S2", "2D", "From old shots 94-95. Depth column with the dive's track: down to the wreck and back up. The capsule climbs; on 'bang', one plain ring around it. No sound effect.", "HEARD INSIDE: A LOUD BANG")
sh("S3", "3D", "From old shot 79. The bare pressure hull in the dark studio, turning slowly; the sensor dots light up along it.", "SENSORS BUILT TO LISTEN TO THE HULL")
sh("S4", "2D", "NEW, from the kit's plot. Two traces draw in together, strain and sound; on 'jumped' the strain steps up and a burst of sound marks appears at the same moment. Shapes only, no values.", "THE READINGS JUMPED")
sh("S5", "2D", "From old shot 97. The printout of that same plot on a desk.", "THE CEO LOOKED AT THE DATA")
sh("S6", "2D", "The quote card slides over it, word for word from the NTSB report, with its source line. No name.", "\"LET'S DIVE AGAIN AND SEE WHAT HAPPENS\"", beat=True)
sh("S7", "2D", "Depth column again. The July track fades back; a new one starts down from the ship beside it.", "11 MONTHS LATER")
sh("S8:down", "2D", "Same shot: the capsule goes down toward the same wreck.", "JUNE 18, 2023 · SAME WRECK", beat=True)
sh("S9", "2D", "From old shots 4 and 6. Same column: the capsule fades to a dashed outline and the frame holds still. No impact, no sound effect.", "THE HULL FAILED")
sh("S10", "2D", "Nothing moves. One line of text.", "5 PEOPLE ON BOARD", beat=True)
sh("S11", "3D", "From old shot 2. The sub, whole, hanging still in blue water, side-on. Slow push in.", "SUBMERSIBLE TITAN")
sh("S12:wasn't", "3D", "Same shot.", "NOT THE FIRST WARNING", beat=True)
sh("S13", "2D", "Rework of old shot 8. Documents drop onto a timeline from the newest back to the oldest: 2022, 2020, 2019, 2018, 2016.", "THE WARNINGS WENT BACK YEARS")
sh("S14", "2D", "Each document turns to show its kind: report, letter, data file.", "ALMOST EVERY ONE IN WRITING", beat=True)
sh("S14:down", "Title card", "Parchment title card, unchanged.", "THE TITAN SUBMERSIBLE: EVERY WARNING WAS IN WRITING", pause_after="S14", seconds=2)

d = json.load(open("narration/titan/shots.json"))
i = next(k for k, s in enumerate(d["shots"]) if s.get("chapter") == "Two and a half miles of water")
d["shots"] = S + d["shots"][i:]
json.dump(d, open("narration/titan/shots-v2.json", "w"), indent=1, ensure_ascii=False)
