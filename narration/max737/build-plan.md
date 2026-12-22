# 737 MAX: build plan (hand-off to the desktop)

Status 2026-12-21 (cloud session): script and voiceover approved; shot list written (`shots.py` → `shots.json`, 149 shots + 60 beats, about 12:21 with pauses and the end screen). The storyboard so far uses **estimated** times (`storyboard-estimate.md`). **Storyboard approved 2026-12-21.** Next: the desktop session (transcription, real storyboard times, then the build).

## 1. On the desktop first (CPU steps, playbook §10a)
```
git pull
ffmpeg -y -i public/max737/voiceover.mp3 -ar 16000 -ac 1 public/max737/voiceover.wav
node scripts/timed.mjs max737 transcribe -- powershell -File transcribe.ps1 public/max737/voiceover.wav --model medium --initial_prompt "Boeing 737 MAX, MCAS, Lion Air, Ethiopian Airlines, Jakarta, Bali, Addis Ababa, Nairobi, Airbus A320, FAA, AOA DISAGREE"
.venv-whisperx\Scripts\python.exe scripts/nosk-run.py scripts/align-script.py narration/max737/narration-full.txt public/max737/voiceover.json public/max737/voiceover.captions.json
python3 scripts/storyboard.py narration/max737/shots.json public/max737/voiceover.captions.json narration/max737/storyboard.md public/max737/timeline.json
```
- **Expected differences** in align-script's list: "em-cass" (spoken) for MCAS, "A-O-A" for AOA, "seven thirty-seven" for 737, spelled years and flight numbers. Anything else may be a misread: listen to it.
- Numbers: add `narration/max737/numbers.json` for any digits whisperX writes (years, 610, 302, 21, 74) and run `scripts/realign-words.py` as in Gimli (playbook §5); then check words per second per sentence (> 5 w/s or gaps > 2 s are suspect).
- The voiceover parts start at 0, 289.96, 461.37, 595.16 s (0.65 s gaps).
- `S153`/`S154`: the caption regex ends a sentence at "U.S."; the shot list already treats them as one shot. Check the caption page doesn't break oddly there; if it does, join the two pages in `Captions.tsx`.
- Compare the real `storyboard.md` with `storyboard-estimate.md`; flag any shot outside 2–10 s.

## 2. Build (after the storyboard is approved)
Scaffold `src/max737/` from the newest video (`src/keybridge/`; see `ASSETS.md`), register it in `src/Root.tsx`. Reminder hold: 6.0 s after S80 (`remind.mp3`, 5.2 s, starts 0.4 s in; word timings in `public/max737/remind.words.json`).

**3D (`src/max737/three/`):**
- `Max737`: start from `Jet767` (`src/gimli/three/Jet767.tsx`) and reshape: narrowbody single aisle, shorter fuselage, low stance (short gear), split-tip winglets, big round LEAP nacelles mounted forward and high ahead of the wing; an `oldEngines` prop for the 1960s/NG look (slim nacelles under the wing). Movable horizontal stabilizer (`stabDeg`, leading edge up = nose-down trim), flaps (`flaps` 0..1), gear. Two AOA vanes on the nose (small fins) for close-ups. Generic liveries only (white; red-and-white; green-yellow-red stripe), **no logos**.
- Scenes: dawn sea (Java Sea, flat toon water), runway at dawn (Jakarta) and on a high plateau (Addis), a desert storage apron with rows of parked MAXes with engine covers (instanced).

**2D (`src/max737/shots/`):** reuse `PostMortem` (keybridge kb.tsx), `Checklist`, `Stamp`, `Doc`, `TimelineBar`, `LikeSubscribe`, gauges (`HeelGauge`, airace `Gauge`, `VBar`). New:
- `Vane`: AOA vane with a needle readout (values 21° offset, 74.5°).
- `TrimGauge`: side-view tail with stabilizer angle, units scale 0–17, nose-down red / nose-up gold.
- `TraceChart`: strip chart of MCAS nose-down pulses (red) vs pilot nose-up trim (gold) and the pitch-trim line; shapes from the KNKT §1.1 timeline (LNI610: activations from 23:22, handover 23:30:48) and EAIB §1.1 (ET302: MCAS 05:40:00, 05:40:22, cutout 05:40:38, back on 05:43:11, MCAS 05:43:21). Not to scale; no "end" of the line shown as an impact.
- `SeverityLadder` (MINOR · MAJOR · HAZARDOUS · CATASTROPHIC), `ColumnForce` (bar with a 75 lb limit line), `Wedge` (MCAS authority 0.6° vs 2.5°), cockpit display line drawing with the AOA DISAGREE message, console with two STAB TRIM CUTOUT switches, trim wheel → jackscrew → tail cutaway.
- Maps: Java (Jakarta, Bali/Denpasar, Java Sea) and Ethiopia (Addis Ababa); world map for the groundings (reuse the projection from `src/grid` / `map.tsx`). Each flight ends as a map line that stops and turns dashed.

## Rules to keep (script header, playbook §12)
No people on screen (pilots as cap icons only); no impacts, wreckage or crash-site photos; no crash, alarm or stick-shaker sounds; generic liveries, no logos; no Boeing or FAA employee named; court case only as the record has it; on-screen numbers must match `research.md`. The "$1M per plane" card carries its source line (House committee report, 2020).

## Then
SFX proposal (reuse first; ask before spending; never `stamp.mp3`) → full render on the desktop (`--concurrency=12`, through `timed.mjs`) → QA (playbook §10) → send.

## Step 1 done (desktop, 2026-12-20)
- whisperX medium: 5.9 min for 11:47 of voice (1.99× realtime), `timings.csv`.
- `numbers.json` (note "60" → "sixtie" for "60s") and `segment-fixes.json`: whisperX had put "It picked the 737" 1.8 s early and squeezed "All 189 people on board died"; windows set from the real pauses.
- align-script differences: only the expected ones (spelled numbers and years, hyphens, "seven thirty-seven", "vein" for vane, "MAXs", "A three twenty", "percent"/"dollars" not written) plus "need" heard as "meet" (S11; the TTS text says "need": a whisper misread).
- Real storyboard: 12:20.8, same as the estimate; shot starts moved by at most 3.5 s (mean 1.1 s). Only #83 is under 2 s (1.9 s) besides the 30 s end card.
