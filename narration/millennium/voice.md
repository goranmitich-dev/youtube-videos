# Voice

- **Voice:** Davith, "Conversational, Engaging, Bold" (ElevenLabs library), voice_id `A1hM8FCa7IxovjG1sySr`. Same as the earlier videos.
- **Model:** eleven_v4, one take per part, no direction tags.
- **Flow:** `4yS3nwo6VqTx46hiamcp` (ElevenLabs, "Millennium Tower voiceover").
- **Speech text:** `tts/part1.txt`–`part4.txt`, `tts/remind.txt`. Captions keep the script's wording (`narration-full.txt`). Changes for speech only: years spelled as said ("twenty sixteen", "two thousand six", "two thousand eight", "two thousand nine", "twenty ten", "twenty fourteen", "twenty seventeen", "twenty twenty" to "twenty twenty-six").
- **Parts** (split at section boundaries):
  - part1: sections 1–5, hook to "didn't hear about any of it for seven years" (670 words), 226.7 s — 1,873 credits
  - remind: section 6, "If you're liking this video, please hit like and subscribe. It's a free way to support this channel." (18 words), 5.33 s — 50 credits; played in a hold after section 5
  - part2: sections 7–8, two stories and the safety review (442 words), 149.5 s — 1,252 credits
  - part3: sections 9–10, the bumper jack and the eighteen piles (476 words), 160.4 s — 1,329 credits
  - part4: sections 11–13, where it stands, the diagnosis, the end with the closing like-and-subscribe line (342 words), 124.0 s — 979 credits
- **Cost:** 5,483 credits (≈ $1.10 at $0.20 per 1,000).
- **Voiceover:** part1–part4 joined with 0.65 s gaps: `public/millennium/voiceover.wav` / `.mp3`, 662.35 s (11:02). Part starts: 0, 227.34, 377.46, 538.48 s. The reminder clip (`public/millennium/remind.mp3`, word timings in `remind.words.json`) is placed separately.
- **New opening (2026-12-28, waiting for the owner's OK):** `public/millennium/tts/hook-v2.mp3`, 37.3 s, 298 credits; text `tts/hook-v2.txt`; draft word timings `public/millennium/tts/hook-v2.captions.json` (whisper medium without the alignment model; re-run whisperX on the joined file). Every word checked against the script.
  - It replaces 0:00–40.47 s of `voiceover.mp3` (cut inside the pause before "To understand this building"). Leave about 0.3 s after "inside?". The narration gets about 2.9 s shorter.
  - **Sentence numbers stay the same from S13 on:** the new opening is written as 12 sentences, like the old one ("Sixteen inches down. And leaning." is two). Only the shots cued on S1–S12 need rebuilding.
  - `voiceover.mp3`, its captions and the timeline are unchanged until the hook shots are rebuilt.
