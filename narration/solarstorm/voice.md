# Voice

- **Voice:** Davith, "Conversational, Engaging, Bold" (ElevenLabs library), voice_id `A1hM8FCa7IxovjG1sySr`. Same as the earlier videos.
- **Model:** eleven_v4, one take per part, no direction tags.
- **Flow:** `FUWo5GBCQHw8Zxuhf4lA` (ElevenLabs, "Solar superstorm voiceover").
- **Speech text:** `tts/part1.txt`–`part4.txt`. Captions keep the script's wording (`narration-full.txt`). Changes for speech only: years spelled as said ("eighteen fifty-nine", "two thousand three", "twenty twenty-four"), "July twenty-third", "Quebec" without the accent.
- **Parts** (split at section boundaries):
  - part1: sections 1–5, hook to "North or south." (567 words), 201.4 s — 1,650 credits
  - part2: sections 6–9, the warning, the sky, satellites, the ground (645 words), 232.3 s — 1,890 credits
  - part3: sections 10–12, how bad, the near miss, the fixes (478 words), 165.3 s — 1,389 credits
  - part4: sections 13–14, the replay and the end with the closing like-and-subscribe line (145 words), 49.7 s — 393 credits
- **Cost:** 5,322 credits (≈ $1.06 at $0.20 per 1,000).
- **Reused clips (no cost):** the mid-video reminder (`remind.mp3`, 5.15 s) and the comment line (`comment.mp3`, 6.72 s), copied from `public/titan/` with their word timings. The wording is the same in every video.
- **Voiceover:** part1–part4 joined with 0.65 s gaps: `public/solarstorm/voiceover.wav` / `.mp3`, 650.43 s (10:50). Part starts: 0, 202.01, 434.90, 600.75 s.
- **Shorter opening (2026-12-28, no cost):** `public/solarstorm/v2/voiceover.mp3` cuts 36.00–40.07 s ("I'm an engineer, and I like a failure I can study before it happens."), 646.4 s. Not in the video yet: `opening-v2-handoff.md`.
- **Comment line re-recorded (2026-12-31, photoreal remake, owner's request):** "Have a question about this video, or an idea for our next video? Drop me a comment! I'd love to hear from you!" (`tts/comment.txt`). One take, same voice and model, 55 credits (≈ $0.01); asked first, the owner: "Yes, record it". `public/solarstorm/comment.mp3` (6.16 s, raised 0.9 dB to the old clip's −17.4 LUFS) with its own word timings in `comment.words.json`; the clip copied from Titan is kept in `out/solarstorm/tts-new/comment-old.mp3`. This is the comment clip for every later video (playbook §5).
- **Not listened to by ear:** the cloud session can't play audio. The owner's proof of the full render is the listening check.
