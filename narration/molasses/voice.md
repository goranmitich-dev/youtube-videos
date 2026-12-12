# Voice

- **Voice:** Davith, "Conversational, Engaging, Bold" (ElevenLabs library), voice_id `A1hM8FCa7IxovjG1sySr`. Same as the earlier videos.
- **Model:** eleven_v4, one take per part.
- **Flow:** `oKMmKdyAQQPMsHW4c5yW` (ElevenLabs, "Molasses flood voiceover").
- **Speech text:** `tts/part1.txt`–`part4.txt`. Captions keep the script's wording (`narration-full.txt`). Changes for speech only: years spelled as said ("nineteen nineteen", "nineteen fifteen", "twenty sixteen"), "January 15, 1919" → "January fifteenth, nineteen nineteen".
- **Parts** (split at section boundaries):
  - part1: sections 1–4, hook to "will it hold?" (386 words) — 1,112 credits, 136.40 s
  - part2: section 5, the physics (310 words) — 809 credits, 95.68 s
  - part3: sections 7–8, the leaks and January 15 (296 words) — 842 credits, 101.76 s
  - part4: sections 9–13, rescue, blame, diagnosis, aftermath, end card (566 words) — 1,611 credits, 201.44 s
  - `remind.mp3`: the mid-video like-and-subscribe line ("If you're finding this video useful…"), reused from the Surfside/Hyatt videos (no cost), played in a hold after section 5.
- **Cost:** 4,374 credits (≈ $0.80 at ElevenLabs' quoted price; ≈ $0.87 at the playbook's $0.20 per 1,000).
- **Splice:** parts joined with 0.65 s of silence → `public/molasses/voiceover.wav` / `.mp3` (537.23 s = 8:57).

## Timing
- whisperX medium; numbers re-aligned with `numbers.json` (symbols "$", "%" and "12.30" spelled out in the transcript first; raw transcript kept in `voiceover.raw.json`); one segment window reset from the real pauses (`segment-fixes.json`: "About a hundred and fifty were injured" had 0.6 s).
- Captions from `align-script.py`: 172 sentences, 1,551 words. Leveler profile: `src/molasses/vo-level.json` (`node scripts/vo-level.mjs`).
- **To confirm by ear:** 5:48 (voiceover), S109: whisperX heard "Rescuers **waited** in up to their waists" (script: "waded"). Probably a mishearing.
