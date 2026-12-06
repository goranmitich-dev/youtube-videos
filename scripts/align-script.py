"""Make Remotion captions from the approved script, timed by whisperX.

Usage:
  .venv-whisperx/bin/python scripts/align-script.py SCRIPT.txt WHISPERX.json OUT.captions.json

The caption text comes from the script (exact wording, spelling, numbers written
out), and the timing from whisperX's word_segments. Words are matched with a
diff; where they differ (e.g. "Thirty" vs "30"), the script words share the
time span of the whisperX words they replace. Mismatches are printed so they
can be checked. A page break is added after each sentence end.
"""

import difflib
import json
import re
import sys


def norm(word: str) -> str:
    return re.sub(r"[^\w]", "", word.lower())


script_path, whisper_path, out_path = sys.argv[1:4]
script_words = open(script_path, encoding="utf-8").read().split()
segs = json.load(open(whisper_path, encoding="utf-8"))["word_segments"]

# Fill any missing whisperX timings from neighbours.
for i, w in enumerate(segs):
    if "start" not in w:
        w["start"] = segs[i - 1]["end"] if i else 0.0
    if "end" not in w:
        nxt = next((s["start"] for s in segs[i + 1 :] if "start" in s), w["start"] + 0.2)
        w["end"] = nxt

a = [norm(w) for w in script_words]
b = [norm(w["word"]) for w in segs]
timed = [None] * len(script_words)
mismatches = []

for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1):
            timed[i1 + k] = (segs[j1 + k]["start"], segs[j1 + k]["end"])
        continue
    if i2 == i1:  # extra words only in whisperX: ignore
        mismatches.append((tag, "", " ".join(w["word"] for w in segs[j1:j2])))
        continue
    if j2 > j1:
        start, end = segs[j1]["start"], segs[j2 - 1]["end"]
    else:  # script words whisperX missed: squeeze between neighbours
        start = segs[j1 - 1]["end"] if j1 else 0.0
        end = segs[j1]["start"] if j1 < len(segs) else start + 0.3 * (i2 - i1)
    n = i2 - i1
    for k in range(n):
        timed[i1 + k] = (start + (end - start) * k / n, start + (end - start) * (k + 1) / n)
    mismatches.append(
        (tag, " ".join(script_words[i1:i2]), " ".join(w["word"] for w in segs[j1:j2]))
    )

captions = []
for i, (word, (s, e)) in enumerate(zip(script_words, timed)):
    cap = {
        "text": ("" if i == 0 else " ") + word,
        "startMs": round(s * 1000),
        "endMs": round(e * 1000),
        "timestampMs": round((s + e) / 2 * 1000),
        "confidence": None,
    }
    if re.search(r"[.!?][\"')\]]?$", word) and not word.endswith("..."):
        cap["pageBreakAfter"] = True
    captions.append(cap)

json.dump(captions, open(out_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(captions)} caption words written to {out_path}")
print(f"{len(mismatches)} places where the script and whisperX differ:")
for tag, s_txt, w_txt in mismatches:
    print(f"  [{tag}] script: {s_txt!r}  heard: {w_txt!r}")
