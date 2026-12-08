"""Re-run whisperX forced alignment after spelling numbers as words.

wav2vec2 alignment can't place digit tokens ("7,682", "1.77"), so whisperX
squeezes them and the words around them into a fraction of a second. This
replaces numbers in each transcribed segment with the words the narrator
actually said, re-aligns, and rewrites the JSON.

Usage:
  .venv-whisperx/bin/python scripts/realign-words.py audio.wav voiceover.json numbers.json [segment-fixes.json]
segment-fixes.json (optional) sets a segment's window from the real pauses:
  [{"match": "words in the segment", "start": 17.46, "end": 19.79}, ...]
numbers.json maps a token as whisper wrote it (e.g. "7,682") to the spoken words.
"""
import json, re, sys
import whisperx

audio_path, json_path, map_path = sys.argv[1:4]
fixes = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else []
nums = json.load(open(map_path))
data = json.load(open(json_path))

def spell(text):
    def rep(m):
        tok = m.group(0)
        key = tok.rstrip(".,")
        tail = tok[len(key):]
        return nums.get(key, key) + tail
    return re.sub(r"\d[\d,.]*\d|\d+s?", rep, text)

segs = []
for s in data["segments"]:
    t = spell(s["text"])
    if re.search(r"\d", t):
        print("unmapped digits:", t)
    seg = {"start": s["start"], "end": s["end"], "text": t}
    for f in fixes:
        if f["match"].lower() in t.lower():
            seg["start"], seg["end"] = f["start"], f["end"]
    segs.append(seg)

audio = whisperx.load_audio(audio_path)
model, meta = whisperx.load_align_model(language_code="en", device="cpu")
out = whisperx.align(segs, model, meta, audio, "cpu", return_char_alignments=False)
json.dump({"segments": out["segments"], "word_segments": out["word_segments"], "language": "en"},
          open(json_path, "w"), ensure_ascii=False)
print("words:", len(out["word_segments"]))
