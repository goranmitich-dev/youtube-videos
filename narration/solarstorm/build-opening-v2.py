"""Shorter opening (2026-12-28): cuts "I'm an engineer, and I like a failure I can study before it happens."
No new recording. Writes the -v2 narration, captions and shot list; leaves the approved files alone.

Run it only before the v2 files are copied over the approved ones (it reads those).
Run from the repo root: python3 narration/solarstorm/build-opening-v2.py
Then: python3 scripts/storyboard.py narration/solarstorm/shots-v2.json public/solarstorm/v2/voiceover.captions.json \
        narration/solarstorm/storyboard-v2.md public/solarstorm/v2/timeline.json
"""
import json, os, subprocess

TTS, OUT = "public/solarstorm/tts", "public/solarstorm/v2"
A = 36.0                 # s: inside the pause after "...where the field was."
B = 36.0 + 122 / 30      # s: inside the pause before "So let's run the whole storm" (exactly 122 frames later)
GAP = 0.65               # s between parts, as in the first version
SHIFT = A - B

f = (f"[0:a]atrim=0:{A},asetpts=PTS-STARTPTS[h];[0:a]atrim=start={B:.6f},asetpts=PTS-STARTPTS,apad=pad_dur={GAP}[a];"
     f"[1:a]apad=pad_dur={GAP}[b];[2:a]apad=pad_dur={GAP}[c];[h][a][b][c][3:a]concat=n=5:v=0:a=1[o]")
inputs = sum((["-i", f"{TTS}/part{n}.mp3"] for n in (1, 2, 3, 4)), [])
f = f.replace("[0:a]atrim=0", "[0:a]asplit[p][q];[p]atrim=0", 1).replace("[0:a]atrim=start", "[q]atrim=start", 1)
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", f, "-map", "[o]", "-ar", "44100", "-ac", "1",
                "-c:a", "pcm_s16le", f"{OUT}/voiceover.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/voiceover.wav", "-b:a", "128k", f"{OUT}/voiceover.mp3"], check=True)
os.remove(f"{OUT}/voiceover.wav")

# Captions: drop old S12; split old S13 after "storm," so S14 onward keep their numbers.
old = json.load(open("public/solarstorm/voiceover.captions.json"))
sent, cur = [], []
for c in old:
    cur.append(c)
    if c.get("pageBreakAfter"):
        sent.append(cur); cur = []
assert "".join(c["text"] for c in sent[11]).strip().startswith("I'm an engineer") and not cur
for c in sum(sent[12:], []):
    for k in ("startMs", "endMs", "timestampMs"):
        if c.get(k) is not None:
            c[k] += round(SHIFT * 1000)
storm = next(c for c in sent[12] if c["text"].strip() == "storm,")
storm["pageBreakAfter"] = True
json.dump(sum(sent[:11] + sent[12:], []), open(f"{OUT}/voiceover.captions.json", "w"), indent=1, ensure_ascii=False)

# Shots: same count as before (7 shots + title), so shots 9+ keep their numbers.
d = json.load(open("narration/solarstorm/shots.json"))
S = d["shots"]
i = next(k for k, s in enumerate(S) if s.get("cue") == "S11")
assert S[i + 1]["cue"] == "S12" and S[i + 2]["cue"] == "S13"
S[i] = {"cue": "S11", "type": "2D", "visual": "Panel 3 fills in: a tractor icon drawing a wavy row. Carries straight on from shot 6, no visible cut.", "text": "REAL · 2024 · TRACTORS OFF COURSE"}
S[i + 2]["cue"] = "S12"
del S[i + 1]
json.dump(d, open("narration/solarstorm/shots-v2.json", "w"), indent=1, ensure_ascii=False)
