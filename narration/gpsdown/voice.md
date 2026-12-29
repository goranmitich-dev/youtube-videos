# Voice

- **Voice:** Davith, "Conversational, Engaging, Bold" (ElevenLabs library), voice_id `A1hM8FCa7IxovjG1sySr`. Same as the earlier videos.
- **Model:** eleven_v4, one take per part, no direction tags.
- **Flow:** `1rA1iwpqDH3KoOTjeQqO` (ElevenLabs, "GPS down voiceover").
- **Speech text:** `tts/part1.txt`–`part4.txt`. Captions keep the script's wording (`narration-full.txt`). Changes for speech only: years spelled as said ("twenty sixteen", "nineteen ninety-four", "twenty ten"), "GLONASS" written "Glonass".
- **Parts** (split at section boundaries):
  - part1: sections 1–5, hook to "Call it a week." (867 words), 304.5 s — 2,445 credits
  - part2: sections 6–8, where am I, what time is it, what doesn't break (744 words), 258.6 s — 2,094 credits
  - part3: sections 9–11, the fix and the tail, the bill, the fixes (485 words), 172.9 s — 1,397 credits
  - part4: sections 12–13, the replay and the end with the closing like-and-subscribe line (151 words), 53.2 s — 430 credits
- **Cost:** 6,366 credits (≈ $1.27 at $0.20 per 1,000). Stated to the owner before recording.
- **Reused clips (no cost):** the mid-video reminder (`remind.mp3`, 5.15 s) and the comment line (`comment.mp3`, 6.72 s), copied from `public/solarstorm/` with their word timings.
- **Voiceover:** part1–part4 joined with 0.65 s gaps: `public/gpsdown/voiceover.wav` / `.mp3`, 791.07 s (13:11). Part starts: 0, 305.13, 564.34, 737.87 s.
- **Timing:** whisperX medium on the desktop (5.1 min, 2.59× realtime), numbers re-aligned with `numbers.json`, captions aligned to the script: 2,229 words, 285 sentences. 27 differences, all spelling (years, hyphens, "canceled") except three words whisperX did not write: "dollars." (S240), "Two." (S241) and "Three." (S246). They are spoken (each sits between two pauses found with silencedetect); their times are set by hand in `caption-fixes.json`, which must be re-applied if the captions are ever regenerated. "forty percent" (S77) was written "40%": the two words split forty's time.
- **Not listened to by ear:** this session can't play audio. The owner's proof of the full render is the listening check. Listen in particular at the list numbers "One." to "Five." (11:05–12:10 in the voiceover) and at the cuts before each music-only hold.
- **Patch, 2026-12-28 (owner's note on the full render):** the meeting joke was rewritten to "I've sat in meetings that wasted a billion times that, and they could have been an email." The passage "The error was thirteen microseconds … past the limit." (S53–S57) was re-recorded alone, two takes, 280 credits (≈ $0.06); take B is used (it pauses before "and they could have been an email") and kept as `public/gpsdown/tts/patch1-meetings.mp3`. It replaces 159.53–174.45 s of `voiceover.wav` (level matched, −0.4 dB); everything after moves 2.441 s later, so the voiceover is now 793.51 s and part starts are 0, 307.57, 566.78, 740.31 s. `part1.mp3` still holds the old line. Timings were patched, not re-transcribed: whisperX medium on the take alone, then the captions, `voiceover.json` and `caption-fixes.json` shifted (fix indexes +7). **Voiceover total: 6,646 credits (≈ $1.33).**
