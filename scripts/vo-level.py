"""Voiceover leveler data: per-second gain (dB) that pulls the narration toward its median loudness.

Usage: python3 scripts/vo-level.py public/<video>/voiceover.wav src/<video>/vo-level.json [window_s=7]

Momentary loudness (ebur128, 0.1 s steps) -> per-second loudness of the speech only (frames above -45 LUFS),
averaged in energy over a centered window (default 7 s; 12 s was too slow) -> gain = median - window.
The video clamps the gain to -3..+2 dB (see voGain in <Video>.tsx).
"""
import json, math, re, statistics, subprocess, sys

wav, out = sys.argv[1], sys.argv[2]
win = float(sys.argv[3]) if len(sys.argv) > 3 else 7.0
log = subprocess.run(["ffmpeg", "-nostdin", "-i", wav, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
pts = [(float(t), float(m)) for t, m in re.findall(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)", log)]
n = int(math.ceil(pts[-1][0]))
sec = [[] for _ in range(n + 1)]
for t, m in pts:
    if m > -45:
        sec[min(n, int(t))].append(10 ** (m / 10))
loud = [10 * math.log10(sum(v) / len(v)) if v else None for v in sec]
active = [x for x in loud if x is not None]
med = statistics.median(active)
h = win / 2
gain = []
for i in range(n + 1):
    vals = [10 ** (loud[j] / 10) for j in range(max(0, int(i - h)), min(n, int(i + h)) + 1) if loud[j] is not None]
    gain.append(round(med - 10 * math.log10(sum(vals) / len(vals)), 2) if vals else 0.0)
json.dump({"median": round(med, 3), "windowS": win, "gainDb": gain}, open(out, "w"))
print(f"median {med:.1f} LUFS, {len(gain)} s, gain range {min(gain):.1f}..{max(gain):.1f} dB")
