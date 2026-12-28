# Voice

- **Voice:** Davith, "Conversational, Engaging, Bold" (ElevenLabs library), voice_id `A1hM8FCa7IxovjG1sySr`. Same as the earlier videos.
- **Model:** eleven_v4, one take per part, no direction tags.
- **Flow:** `jSDrM7ZLOdno6BUtpbeG` (ElevenLabs, "737 MAX voiceover").
- **Speech text:** `tts/part1.txt`–`part4.txt`, `tts/remind.txt`. Captions keep the script's wording (`narration-full.txt`). Changes for speech only: "737" as "seven thirty-seven", "MAX" as "max", "MCAS" as "em-cass", "AOA DISAGREE" as "A-O-A disagree", "A320" as "A three-twenty", "Flight 610" as "Flight six-ten", "Flight 302" as "Flight three-oh-two", years spelled as said (twenty eleven … twenty twenty-six, nineteen sixty-seven).
- **Parts** (split at section boundaries):
  - part1: sections 1–6, hook to the AOA DISAGREE option package (863 words) — 2,471 credits
  - remind: section 7 (18 words), 5.2 s — 50 credits; played in a hold after section 6. Word timings: `public/max737/remind.words.json`
  - part2: sections 8–10, the night before, Flight 610, the bulletin (504 words) — 1,452 credits
  - part3: sections 11–12, Flight 302 and the grounding (388 words) — 1,156 credits
  - part4: sections 13–15, the fix, the syndrome, the end with the closing reminder (313 words) — 933 credits
- **Cost:** 6,062 credits (≈ $1.21 at $0.20 per 1,000).
- **Voiceover:** part1–part4 joined with 0.65 s gaps: `public/max737/voiceover.wav` / `.mp3`, 707.0 s (11:47). Part durations 289.3, 170.8, 133.1, 112.0 s; part starts 0, 289.96, 461.37, 595.16 s. The reminder clip (`public/max737/remind.mp3`, 5.2 s, word timings in `remind.words.json`) is placed separately.
- **Next:** transcription and alignment on the desktop (`timed.mjs` → `transcribe.ps1 --model medium --initial_prompt "Boeing, MCAS, Lion Air, Ethiopian, Jakarta, Addis Ababa, FAA"`). Note: the speech text says "em-cass"; captions use "MCAS" from `narration-full.txt`, so align-script will list those as expected differences.
- **New opening (2026-12-28, waiting for the owner's OK):** `public/max737/tts/hook-v2.mp3` (take 2), 35.7 s, 292 credits (take 1: 281, not kept); text `tts/hook-v2.txt` (spoken as "twenty eighteen", "seven thirty-seven"). It fixes a factual error: the old opening says the pilots of both planes had never been told about MCAS, but the Ethiopian crew had the November 2018 bulletin.
  - It replaces 0:00–46.22 s of `voiceover.mp3` (cut in the pause before "In 2011, Boeing had a problem"), with about 0.3 s after "approved." The narration gets about 10.2 s shorter.
  - The old opening has 13 numbered sentences and the new one 12. To keep later numbers, split sentence 2 in the captions after "nose". The old shots before S14 must be replaced by the same number of shots.
  - Take 2 says "sensor": in take 1, "vane" sounded like "vein". The rest of the video still says "vane", after it has been explained.
