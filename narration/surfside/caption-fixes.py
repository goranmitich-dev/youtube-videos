"""Fixes applied to public/surfside/voiceover.captions.json after align-script.py.

- "One." and "Three." (the diagnosis list) are one-word segments the aligner can't place;
  their times come from silencedetect (-40 dB, 0.12 s) around them.
- The narrator said "It built full-size copies" (not "They built"); the caption follows the audio.
Run: python3 narration/surfside/caption-fixes.py
"""
import json

p = "public/surfside/voiceover.captions.json"
c = json.load(open(p))
fixed = {"One.": (542910, 543230), "Three.": (565370, 565730)}
for x in c:
    w = x["text"].strip()
    if w in fixed and x["endMs"] - x["startMs"] > 1000:
        x["startMs"], x["endMs"] = fixed[w]
        x["timestampMs"] = fixed[w][0]
for i, x in enumerate(c):
    if x["text"].strip() == "They" and c[i + 1]["text"].strip() == "built" and c[i + 2]["text"].strip() == "full-size" and c[i + 3]["text"].strip() == "copies":
        x["text"] = x["text"].replace("They", "It")
json.dump(c, open(p, "w"), indent=2, ensure_ascii=False)
print("fixed")
