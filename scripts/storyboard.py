"""Turn a shots.json shot list into a timed storyboard and a timeline for Remotion.

Usage:
  python3 scripts/storyboard.py narration/vasa/shots.json public/vasa/voiceover.captions.json \
      narration/vasa/storyboard.md public/vasa/timeline.json

Shot cues name a narration sentence ("S12") or a word inside it ("S58:narrow").
Sentences are numbered from the captions file (a sentence ends where a caption
has pageBreakAfter). Pause entries insert music-only time after a sentence, which
shifts everything after it. Output times are video times (pauses included).
"""

import json
import re
import sys

shots_path, captions_path, md_path, timeline_path = sys.argv[1:5]
data = json.load(open(shots_path, encoding="utf-8"))
caps = json.load(open(captions_path, encoding="utf-8"))

# Sentences: list of (start_s, end_s, [caption words])
sentences, cur = [], []
for c in caps:
    cur.append(c)
    if c.get("pageBreakAfter"):
        sentences.append(cur)
        cur = []
if cur:
    sentences.append(cur)
vo_end = caps[-1]["endMs"] / 1000


def norm(w):
    return re.sub(r"[^\w]", "", w.lower())


def cue_time(cue):
    m = re.fullmatch(r"S(\d+)(?::(.+))?", cue)
    if not m:
        raise SystemExit(f"bad cue {cue!r}")
    words = sentences[int(m.group(1)) - 1]
    if m.group(2):
        target = norm(m.group(2))
        for w in words:
            if norm(w["text"]) == target:
                return w["startMs"] / 1000
        raise SystemExit(f"word {m.group(2)!r} not in sentence {m.group(1)}")
    return words[0]["startMs"] / 1000


def gap_point(n):
    """Where a pause after sentence n is cut into the voiceover: 0.25 s after it ends,
    or halfway to the next sentence if that starts sooner (so no word is cut)."""
    end = sentences[n - 1][-1]["endMs"] / 1000
    if n < len(sentences):
        nxt = sentences[n][0]["startMs"] / 1000
        return min(end + 0.25, (end + nxt) / 2)
    return end + 0.25


# Pauses: (voiceover time they're inserted at, seconds)
pauses = []
for s in data["shots"]:
    if "pause_after" in s:
        n = int(s["pause_after"][1:])
        pauses.append((gap_point(n), s["seconds"]))
    # A held shot: a music-only gap after sentence `hold_after`, inside this shot (no new shot).
    if "hold_after" in s:
        n = int(s["hold_after"][1:])
        pauses.append((gap_point(n), s["hold_seconds"]))
pauses.sort()


def to_video(t):
    return t + sum(sec for at, sec in pauses if at <= t)


# Build entries with video start times.
entries, chapter = [], None
for s in data["shots"]:
    if "chapter" in s:
        chapter = s["chapter"]
        continue
    if "pause_after" in s:
        n = int(s["pause_after"][1:])
        at = gap_point(n)
        start = to_video(at) - s["seconds"]
        kind = "pause"
    else:
        start = to_video(cue_time(s["cue"]))
        kind = "shot"
    entries.append({**s, "kind": kind, "chapter": chapter, "start": round(start, 2)})

entries.sort(key=lambda e: e["start"])
# a hold after the last sentence (e.g. end-screen space) extends the video
total = to_video(vo_end) + sum(sec for at, sec in pauses if at > vo_end) + data.get("end_tail_seconds", 2.0)
entries[0]["start"] = 0.0
# A beat is an event inside the current shot; a shot lasts until the next non-beat entry.
cuts = [e for e in entries if not e.get("beat")]
for i, e in enumerate(cuts):
    nxt = cuts[i + 1]["start"] if i + 1 < len(cuts) else total
    e["duration"] = round(nxt - e["start"], 2)
parent = None
for e in entries:
    if e.get("beat"):
        e["offset"] = round(e["start"] - parent["start"], 2)
        parent.setdefault("beats", []).append(e)
    else:
        parent = e


def tc(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


lines = [f"# Storyboard: {data['title']}", ""]
lines.append(f"**Running time:** {tc(total)} ({total:.1f} s) · **Shots:** {sum(e['kind']=='shot' for e in cuts)} "
             f"(+ {len(entries) - len(cuts)} beats inside shots) "
             f"· **Music-only pauses:** {sum(e['kind']=='pause' for e in entries)} ({sum(p for _, p in pauses):g} s)")
avg = sum(e["duration"] for e in cuts) / len(cuts)
lines.append(f"**Average shot length:** {avg:.1f} s (reference video: 3–7 s)")
lines.append("")
lines.append("Times are video times (pauses included). Captions run bottom-center throughout; labels and data boxes stay in the top two-thirds.")
lines.append("")

# YouTube chapters
lines.append("## YouTube chapters")
lines.append("")
chapters = []
for e in entries:
    if not chapters or chapters[-1][1] != e["chapter"]:
        chapters.append((e["start"], e["chapter"]))
for t, name in chapters:
    lines.append(f"{int(t // 60)}:{int(t % 60):02d} {name}")
lines.append("")
short_ch = [name for (t, name), nxt in zip(chapters, chapters[1:] + [(total, None)]) if nxt[0] - t < 10]
if short_ch:
    lines.append(f"> Warning: chapters under 10 s (YouTube needs ≥10 s): {short_ch}")
    lines.append("")

flags = []
current = None
n = 0
for e in entries:
    if e["chapter"] != current:
        current = e["chapter"]
        lines += [f"## {current}", "", "| # | Time | Len | Type | What we see | On-screen text | Narration starts |", "|---|---|---|---|---|---|---|"]
    if not e.get("beat"):
        n += 1
    if e["kind"] == "pause":
        said = "*(music only)*"
    else:
        m = re.fullmatch(r"S(\d+)(?::(.+))?", e["cue"])
        words = sentences[int(m.group(1)) - 1]
        texts = [w["text"] for w in words]
        if m.group(2):
            k = next(i for i, w in enumerate(words) if norm(w["text"]) == norm(m.group(2)))
            texts = texts[k:]
        said = "".join(texts).strip()
        if len(said) > 70:
            said = said[:67].rstrip() + "…"
    text = e.get("text") or ""
    if e.get("beat"):
        lines.append(f"| ↳ | {tc(e['start'])} | +{e['offset']:.1f}s | beat | {e['visual']} | {text} | {said} |")
    else:
        lines.append(f"| {n} | {tc(e['start'])} | {e['duration']:.1f}s | {e['type']} | {e['visual']} | {text} | {said} |")
    if not e.get("beat") and e["kind"] == "shot" and (e["duration"] < 2.0 or e["duration"] > 10):
        flags.append(f"#{n} at {tc(e['start'])}: {e['duration']:.1f}s")
    if current != (entries[entries.index(e) + 1]["chapter"] if entries.index(e) + 1 < len(entries) else None):
        lines.append("")

if flags:
    lines += ["## Shots outside 2–10 s", "", *[f"- {f}" for f in flags], ""]

open(md_path, "w", encoding="utf-8").write("\n".join(lines) + "\n")

fps = 30
timeline = {
    "fps": fps,
    "durationInFrames": round(total * fps),
    "pauses": [{"voiceoverAt": round(at, 3), "seconds": sec, "videoFrame": round(to_video(at) * fps) - round(sec * fps)} for at, sec in pauses],
    "shots": [
        {"n": i + 1, "kind": e["kind"], "chapter": e["chapter"], "type": e["type"], "visual": e["visual"],
         "text": e.get("text", ""), "from": round(e["start"] * fps), "durationInFrames": round(e["duration"] * fps),
         "beats": [{"at": round(b["offset"] * fps), "visual": b["visual"], "text": b.get("text", "")} for b in e.get("beats", [])]}
        for i, e in enumerate(cuts)
    ],
}
json.dump(timeline, open(timeline_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(cuts)} shots + {len(entries) - len(cuts)} beats, running time {tc(total)}; avg shot {avg:.1f}s; {len(flags)} flagged; chapters: {len(chapters)}")
for f in flags:
    print("  flag:", f)
