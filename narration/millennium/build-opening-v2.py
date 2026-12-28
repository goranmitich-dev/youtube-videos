"""New opening (2026-12-28): joins hook-v2 onto the approved narration and writes the -v2 captions and shot list.

Run from the repo root: python3 narration/millennium/build-opening-v2.py
Then: python3 scripts/storyboard.py narration/millennium/shots-v2.json public/millennium/v2/voiceover.captions.json \
        narration/millennium/storyboard-v2.md public/millennium/v2/timeline.json
Leaves the approved files (voiceover.mp3, voiceover.captions.json, timeline.json, shots.json) alone.
"""
import json, subprocess

TTS, OUT = "public/millennium/tts", "public/millennium/v2"
CUT = 40.47        # s into part1: the pause between "So let's do one." and "To understand this building"
HOOK_LEN = 37.63   # s: the new opening, padded with silence, so there is a normal pause at the join
GAP = 0.65         # s between parts, as in the first version
SHIFT = HOOK_LEN - CUT

# ---------- audio ----------
f = (f"[0:a]apad,atrim=0:{HOOK_LEN},asetpts=PTS-STARTPTS[h];[1:a]atrim=start={CUT},asetpts=PTS-STARTPTS,apad=pad_dur={GAP}[a];"
     f"[2:a]apad=pad_dur={GAP}[b];[3:a]apad=pad_dur={GAP}[c];[h][a][b][c][4:a]concat=n=5:v=0:a=1[o]")
inputs = sum((["-i", f"{TTS}/{n}.mp3"] for n in ("hook-v2", "part1", "part2", "part3", "part4")), [])
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", f, "-map", "[o]", "-ar", "44100", "-ac", "1",
                "-c:a", "pcm_s16le", f"{OUT}/voiceover.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/voiceover.wav", "-b:a", "192k", f"{OUT}/voiceover.mp3"], check=True)

# ---------- captions: 12 new sentences, then the old ones from S13, shifted ----------
hook = json.load(open(f"{TTS}/hook-v2.captions.json"))
old = json.load(open("public/millennium/voiceover.captions.json"))
ends = [i for i, c in enumerate(old) if c.get("pageBreakAfter")]
rest = old[ends[11] + 1:]
assert rest[0]["text"].strip() == "To"
ms = round(SHIFT * 1000)
for c in rest:
    for k in ("startMs", "endMs", "timestampMs"):
        if c.get(k) is not None:
            c[k] += ms
assert sum(bool(c.get("pageBreakAfter")) for c in hook) == 12
json.dump(hook + rest, open(f"{OUT}/voiceover.captions.json", "w"), indent=1, ensure_ascii=False)

# ---------- shot list: 9 shots + title card, exactly as many as before, so shots 11+ keep their numbers ----------
S = []
def sh(cue, typ, visual, text="", beat=False, **kw):
    d = {"cue": cue, "type": typ, "visual": visual, "text": text}
    if beat: d["beat"] = True
    d.update(kw); S.append(d)

S.append({"chapter": "950 piles, and none reached rock"})
sh("S1", "3D", "NEW. First frame, in daylight: the foot of the tower with the ground already cut away below it, close enough that the slab and piles are the subject (the whole tower makes them tiny). Bedrock stays just out of frame, so shot 3 can reveal it. The forest of piles drops into the sand as the camera eases down; a counter runs 0 to ~950, landing on \"fifty\". Small name tag, since the narration doesn't name the building here.", "MILLENNIUM TOWER · SAN FRANCISCO / ~950 PILES")
sh("S1:each", "3D", "NEW. Close under the slab, looking along the pile tips. One pile lights up and a tape measure runs down it.", "~80 FT")
sh("S2", "3D", "Same shot: a gold line snaps across all the tips where they stop, in the sand.", "THEY STOP HERE: SAND", beat=True)
sh("S3", "3D", "NEW. The camera keeps falling, past the tips and through the thick clay, until it lands on rock. No names on the other layers: the next chapter introduces them. The depth ruler counts down beside it and the empty gap between tips and rock is bracketed in gold.", "ROCK: 220 FT DOWN")
sh("S4", "2D", "NEW, from the kit's report page. Generic foundation report opens (no company names); a pen ticks the line \"PILES END IN SAND\".", "IT WAS IN THE DESIGN")
sh("S5", "2D", "Same page: the settlement line writes itself, 1 IN + 5 IN.", "EXPECTED: ~6 IN, WHOLE LIFE", beat=True)
sh("S6", "2D", "NEW, from the kit's tolerance gauge. A small tower with dark, empty windows next to a gauge marked 0 to 6 IN; the gauge fills to the top, then a MOVE-IN calendar page flips up after it.", "6 OF 6 IN USED · BEFORE MOVE-IN")
sh("S7", "2D", "Same shot: the fill breaks through the top of the gauge and keeps rising.", "AND IT KEPT GOING", beat=True)
sh("S8", "3D", "REWORK of old shot 4, wide view only (no street-level close-up; there's no time for the pull-back). The tower at dusk, the depth gauge dropping to 16.", "16 INCHES DOWN")
sh("S9", "3D", "Same shot: the tower tips to the northwest beside a vertical plumb line.", "AND LEANING · TILT EXAGGERATED", beat=True)
sh("S10", "2D", "REWORK of old shot 8. $100 MILLION FIX tag; the sinking arrow speeds up on \"faster\". No STOP sign: how it ends stays open.", "$100M FIX: SANK FASTER")
sh("S11", "2D", "REWORK of old shot 6. Generic city review card (no real seal) with a SAFE ink stamp.", "CITY ENGINEERS: SAFE")
sh("S11:nobody", "2D", "Same card: check mark.", "NOBODY HURT", beat=True)
sh("S12", "3D", "NEW, mirrors shot 1. Dusk (at full night the ground goes black): the same cutaway, piles in the sand and the rock far below; slow pull back until the whole tower is in frame. On \"people living inside\" the windows light up floor by floor.", "58 STORIES")
sh("S12:inside", "Title card", "Parchment title card. Names the building, which the new narration doesn't do until 1:58.", "THE MILLENNIUM TOWER · SAN FRANCISCO", pause_after="S12", seconds=2)

d = json.load(open("narration/millennium/shots.json"))
i = [k for k, s in enumerate(d["shots"]) if "chapter" in s][1]
cuts = lambda L: sum("chapter" not in s and not s.get("beat") for s in L)
assert cuts(S) == cuts(d["shots"][:i]) == 10
d["shots"] = S + d["shots"][i:]
d["title"] = "This Skyscraper Was Built on 950 Piles. None Reached Bedrock."
json.dump(d, open("narration/millennium/shots-v2.json", "w"), indent=1, ensure_ascii=False)
