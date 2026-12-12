"""Set the symptom numbers ("One." .. "Five.") from the real pauses (silencedetect -40 dB, 0.12 s);
whisperX gave them about 0.1 s. Run after align-script.py."""
import json
P = "public/soyuz11/voiceover.captions.json"
FIX = {"One.": (478240, 478540), "Two.": (488530, 488820), "Three.": (498130, 498520),
       "Four.": (507040, 507470), "Five.": (514320, 514830)}
c = json.load(open(P))
for x in c:
    k = x["text"].strip()
    if k in FIX and x.get("pageBreakAfter") and abs(x["startMs"] - FIX[k][0]) < 800:
        x["startMs"], x["endMs"] = FIX[k]
        x["timestampMs"] = (x["startMs"] + x["endMs"]) // 2
        print("fixed", k)
json.dump(c, open(P, "w"), indent=1, ensure_ascii=False)
open(P, "a").write("\n")
