# Voice

- **Voice:** Davith, "Conversational, Engaging, Bold" (ElevenLabs library), voice_id `A1hM8FCa7IxovjG1sySr`. Same as the earlier videos.
- **Model:** eleven_v4, one take per part.
- **Flow:** `yYwSHyrChe2zrdJ8ga4b` ("AI teamed up: voiceover").
- **Speech text:** `tts/part1.txt`–`part4.txt` (numbers spelled as said). Captions keep the script's wording (`narration-full.txt`).
- **Parts:**
  - part1: sections 1–3 (154.04 s)
  - part2: sections 4–6 (194.77 s)
  - part3: sections 7–8 (99.00 s)
  - part4: sections 9–11, with the end like-and-subscribe line (118.36 s)
  - `remind.mp3`: the mid-video like-and-subscribe line, reused from the orbit video (no cost), played in a hold after section 6.
- **Splice:** parts joined with 0.65 s of silence → `public/aiteam/voiceover.wav` / `.mp3` (567.95 s = 9:28). About 167 words a minute. With the four music pauses (8.5 s), the remind hold and the 20 s end screen, the video runs about 10:05.
- **Alignment:** whisperX medium; numbers re-aligned with `numbers.json`; captions from `align-script.py` (201 sentences). Remaining differences are whisper misreads of connected speech, not voice errors: "An AI doing" (0:45, heard "And AI"), "in every quarterly" (2:51, heard "an"), "Every one" (heard "Everyone"). Owner to confirm by ear.
- **Cost:** 9,196 credits (≈ $1.67): 2,433 + 3,210 + 1,572 + 1,981.
