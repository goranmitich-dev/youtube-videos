"""Splice re-recorded passages into a voiceover and patch its timings (playbook: "Changing one line after the proof").

Usage (needs numpy; on the desktop run it through scripts/venv-run.py):
  python scripts/splice-patch.py public/<video> <spec.json>

<spec.json> is a list of patches. Each take holds the new passage with a sentence of context on each side:
  {"wav": "tts/patchA.wav",                       # the take, same sample rate as voiceover.wav, mono
   "captions": "tts/words/patchA.captions.json",  # align-script.py output for the take
   "words": "tts/words/patchA.json",              # whisperX output for the take
   "old": ["S161", "S163"],                       # first and last sentence to replace in voiceover.captions.json
   "new": [2, 4]}                                 # first and last sentence of the passage inside the take

Cuts are made in the middle of the quiet between sentences (found in the audio, not taken from word times),
the passage is leveled to the narration around it, and everything after it is shifted by the change in length.
Rewrites voiceover.wav, voiceover.captions.json and voiceover.json in place: keep a copy first. Prints the
shifts, which caption-fixes.json and any hand-made timings after a patch need too.
"""
import json
import os
import sys
import wave

import numpy as np

vdir, spec_path = sys.argv[1], sys.argv[2]
spec = json.load(open(spec_path, encoding="utf-8"))
P = lambda *a: os.path.join(vdir, *a)


def read_wav(path):
    with wave.open(path, "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, path
        return w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)


def sentences(caps):
    out, cur = [], []
    for i, c in enumerate(caps):
        cur.append(i)
        if c.get("pageBreakAfter"):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def db(x):
    return 20 * np.log10(max(x, 1e-9) / 32768)


def quiet_mid(a, sr, t0, t1):
    """Middle of the longest quiet run between two words (t0 = end of one, t1 = start of the next)."""
    lo, hi = max(0, int((t0 - 0.05) * sr)), min(len(a), int((t1 + 0.05) * sr))
    n = int(0.010 * sr)
    frames = [(lo + k * n, np.sqrt(np.mean(a[lo + k * n: lo + (k + 1) * n] ** 2))) for k in range(max(1, (hi - lo) // n))]
    floor = min(r for _, r in frames)
    limit = max(floor * 2.5, 32768 * 10 ** (-48 / 20))
    best, run = None, []
    for pos, r in frames + [(None, 1e12)]:
        if r <= limit:
            run.append(pos)
        else:
            if run and (best is None or len(run) > len(best)):
                best = run
            run = []
    mid = (best[0] + best[-1] + n) // 2
    return mid, len(best) * 0.010


def speech_rms(a, sr):
    n = int(0.05 * sr)
    r = np.array([np.sqrt(np.mean(a[k: k + n] ** 2)) for k in range(0, max(1, len(a) - n), n)])
    r = r[r > 32768 * 10 ** (-45 / 20)]
    return float(np.sqrt(np.mean(r ** 2))) if len(r) else 1.0


def fade(seg, sr, ms=8):
    n = int(sr * ms / 1000)
    seg = seg.copy()
    ramp = np.linspace(0, 1, n)
    seg[:n] *= ramp
    seg[-n:] *= ramp[::-1]
    return seg


sr, vo = read_wav(P("voiceover.wav"))
caps = json.load(open(P("voiceover.captions.json"), encoding="utf-8"))
words = json.load(open(P("voiceover.json"), encoding="utf-8"))

# Work out every patch on the untouched voiceover, then apply from the last one back so earlier times stay valid.
plans = []
sents = sentences(caps)
for p in spec:
    psr, take = read_wav(P(p["wav"]))
    assert psr == sr, (psr, sr)
    pcaps = json.load(open(P(p["captions"]), encoding="utf-8"))
    pwords = json.load(open(P(p["words"]), encoding="utf-8"))
    ps = sentences(pcaps)
    ia, ib = sents[int(p["old"][0][1:]) - 1][0], sents[int(p["old"][1][1:]) - 1][-1]
    ja, jb = ps[p["new"][0] - 1][0], ps[p["new"][1] - 1][-1]
    t_in, q1 = quiet_mid(vo, sr, caps[ia - 1]["endMs"] / 1000, caps[ia]["startMs"] / 1000)
    t_out, q2 = quiet_mid(vo, sr, caps[ib]["endMs"] / 1000, caps[ib + 1]["startMs"] / 1000)
    p_in, q3 = quiet_mid(take, sr, pcaps[ja - 1]["endMs"] / 1000, pcaps[ja]["startMs"] / 1000)
    p_out, q4 = quiet_mid(take, sr, pcaps[jb]["endMs"] / 1000, pcaps[jb + 1]["startMs"] / 1000)
    around = np.concatenate([vo[max(0, t_in - 10 * sr): t_in], vo[t_out: t_out + 10 * sr]])
    seg = take[p_in:p_out]
    gain = speech_rms(around, sr) / speech_rms(seg, sr)
    gain = min(max(gain, 10 ** (-4 / 20)), 10 ** (4 / 20))
    peak = np.max(np.abs(seg)) * gain
    if peak > 32768 * 10 ** (-1 / 20):
        gain *= 32768 * 10 ** (-1 / 20) / peak
    plans.append(dict(p=p, ia=ia, ib=ib, ja=ja, jb=jb, t_in=t_in, t_out=t_out, p_in=p_in, p_out=p_out, gain=gain,
                      seg=fade(seg * gain, sr), pcaps=pcaps, pwords=pwords, quiet=(q1, q2, q3, q4),
                      old_text=" ".join(c["text"].strip() for c in caps[ia: ib + 1]),
                      new_text=" ".join(c["text"].strip() for c in pcaps[ja: jb + 1])))

for pl in sorted(plans, key=lambda x: -x["t_in"]):
    t_in, t_out, p_in, p_out = (pl[k] / sr for k in ("t_in", "t_out", "p_in", "p_out"))
    delta = (p_out - p_in) - (t_out - t_in)
    off = t_in - p_in
    # audio
    head, tail = vo[: pl["t_in"]].copy(), vo[pl["t_out"]:].copy()
    n = int(sr * 0.008)
    head[-n:] *= np.linspace(1, 0, n)
    tail[:n] *= np.linspace(0, 1, n)
    vo = np.concatenate([head, pl["seg"], tail])
    # captions
    def shift_cap(c, d):
        c = dict(c)
        for k in ("startMs", "endMs", "timestampMs"):
            if c.get(k) is not None:
                c[k] = int(round(c[k] + d * 1000))
        return c
    new_caps = [shift_cap(c, off) for c in pl["pcaps"][pl["ja"]: pl["jb"] + 1]]
    caps = caps[: pl["ia"]] + new_caps + [shift_cap(c, delta) for c in caps[pl["ib"] + 1:]]
    # whisperX words and segments, by time
    def shift_w(w, d):
        w = dict(w)
        for k in ("start", "end"):
            if w.get(k) is not None:
                w[k] = round(w[k] + d, 3)
        if "words" in w:
            w["words"] = [shift_w(x, d) for x in w["words"]]
        return w
    def rebuild(old, new):
        t = lambda w, last: w.get("start", last)
        out, last = [], 0.0
        keep_before, keep_after = [], []
        for w in old:
            s = t(w, last); last = s
            (keep_before if s < t_in else keep_after if s >= t_out else []).append(w)
        mid, last = [], 0.0
        for w in new:
            s = t(w, last); last = s
            if p_in <= s < p_out:
                mid.append(shift_w(w, off))
        return keep_before + mid + [shift_w(w, delta) for w in keep_after]
    words["word_segments"] = rebuild(words["word_segments"], pl["pwords"]["word_segments"])
    words["segments"] = rebuild(words["segments"], pl["pwords"]["segments"])
    print(f"{pl['p']['wav']}: replaced {pl['p']['old'][0]}-{pl['p']['old'][1]} (caption index {pl['ia']}-{pl['ib']}, "
          f"{pl['ib'] - pl['ia'] + 1} words -> {pl['jb'] - pl['ja'] + 1})")
    print(f"  old: {pl['old_text']}\n  new: {pl['new_text']}")
    print(f"  cut voiceover {t_in:.3f}-{t_out:.3f} s, take {p_in:.3f}-{p_out:.3f} s; quiet at the four cuts "
          + ", ".join(f"{q:.2f}" for q in pl["quiet"]) + " s")
    print(f"  gain {db(32768 * pl['gain']):+.1f} dB; later times shift {delta:+.3f} s; later caption indexes shift "
          f"{(pl['jb'] - pl['ja']) - (pl['ib'] - pl['ia']):+d}")

vo = np.clip(np.round(vo), -32768, 32767).astype("<i2")
with wave.open(P("voiceover.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(vo.tobytes())
json.dump(caps, open(P("voiceover.captions.json"), "w", encoding="utf-8"))
json.dump(words, open(P("voiceover.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(f"voiceover.wav: {len(vo) / sr:.2f} s, {len(caps)} caption words")
