# Voice

- **Voice:** Davith, "Conversational, Engaging, Bold" (ElevenLabs library), voice_id `A1hM8FCa7IxovjG1sySr`. Same as the earlier videos.
- **Model:** eleven_v4, one take per part, no direction tags.
- **Flow:** `2Ko0zAYJ76f1VNMDl3H0` (ElevenLabs, "Titan voiceover").
- **Speech text:** `tts/part1.txt`–`part4.txt`, `tts/remind.txt`. Captions keep the script's wording (`narration-full.txt`). Changes for speech only: years spelled as said ("twenty twenty-three"), "ten forty-seven" for 10:47.
- **Parts** (split at section boundaries):
  - part1: sections 1–6, hook to "about one point one" (833 words), 295.2 s — 2,443 credits
  - remind: section 7, the like-and-subscribe line (18 words), 5.15 s — 50 credits; played in a 5.9 s hold after S82
  - part2: sections 8–10, the paperwork to "the wrong graph" (501 words), 179.3 s — 1,489 credits
  - part3: sections 11–13, the winter, the last dive, the investigation (433 words), 148.8 s — 1,243 credits
  - part4: sections 14–15, the diagnosis and the end with the closing like-and-subscribe line (152 words), 56.6 s — 452 credits
- **Comment line** (owner, 2026-12-23): `tts/comment.txt` → `public/titan/comment.mp3`, 6.72 s, 58 credits; word timings from whisperX (`comment.words.json`, script wording). Plays after the reminder in the hold after S82 (now 13.2 s) and in a new 7.5 s hold after S197. whisperX heard "I'd love" where the script says "I love": the owner should listen.
- **Cost:** 5,678 credits (≈ $1.14 at $0.20 per 1,000).
- **Voiceover:** part1–part4 joined with 0.65 s gaps: `public/titan/voiceover.wav` / `.mp3`, 681.71 s (11:22). Part starts: 0, 295.81, 475.79, 625.28 s. The reminder clip (`public/titan/remind.mp3`, word timings in `remind.words.json`, from ElevenLabs) is placed separately.
- **Timings:** whisperX medium in the cloud (6.1 min, 1.85× realtime, `timings.csv`), then `realign-words.py` with `numbers.json` and `segment-fixes.json`. Two windows were set from the real pauses ("Nearly two and a half miles", "Titan made it to the Titanic thirteen times…"), and the one-word segments "Three." and "Four." were given their windows directly in `voiceover.json` before realigning (a `match` of "three." would also hit "twenty twenty-three."). align-script differences: only spelled numbers and hyphens, plus "crewed" heard as "crude" and "percent" not written; no misreads.
- **Not listened to by ear:** the cloud session can't play audio. The owner's proof of the full render is the listening check.
- **New opening (2026-12-28, voice approved):** `public/titan/tts/hook-v2.mp3`, 34.5 s, one take, 276 credits (≈ $0.06), same voice, model and flow. Text `tts/hook-v2.txt` (spoken as "twenty twenty-two"). It replaces S1–S14, up to "So let's do one."; "Start with the physics." follows. Transcription (Whisper medium): every word as written. -19.0 LUFS, the same as part1. Facts checked against `research.md` (dive 80 row). Joined narration: `public/titan/v2/voiceover.mp3`, 671.4 s, built by `build-opening-v2.py`; from S15 on it matches the approved one exactly, 10.3 s earlier. Next steps: `opening-v2-handoff.md`.
