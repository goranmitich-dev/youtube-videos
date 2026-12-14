"""Stretch the one-word list captions ("One." to "Four.") up to the next word, so they don't flash.
Run after align-script.py: python3 narration/molasses-alt/caption-fixes.py public/molasses-alt/voiceover.captions.json"""
import json, sys
p = sys.argv[1]
c = json.load(open(p))
for i, x in enumerate(c[:-1]):
    if x["text"].strip() in ("One.", "Two.", "Three.", "Four."):
        x["endMs"] = max(x["endMs"], min(x["startMs"] + 600, c[i + 1]["startMs"] - 40))
        x["timestampMs"] = (x["startMs"] + x["endMs"]) // 2
        print(x)
json.dump(c, open(p, "w"), indent=1)
