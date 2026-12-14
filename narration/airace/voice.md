# Voice

**Recorded 2026-12-14** on flow `lb41Ru8phIAU79BCwBBU` ("AI race: voiceover"), one take each. Credits: 1,832 + 1,252 + 1,198 + 1,198 = **5,480 (≈ $1.10)**.

| Part | Length | File |
|---|---|---|
| part1 | 225.12 s | `public/airace/part1.mp3` |
| part2 | 153.92 s | `public/airace/part2.mp3` |
| part3 | 148.24 s | `public/airace/part3.mp3` |
| part4 | 144.32 s | `public/airace/part4.mp3` |

- **Joined** with 0.65 s gaps → `public/airace/voiceover.wav` and `.mp3`: **673.55 s (11:14)**, about 167 words a minute.
- With the music pauses, the reminder hold and the 20 s end screen, the video runs about **11:45**.
- `remind.mp3` and `remind.words.json` are copied from the Key Bridge video.
- **Next:** transcribe on the desktop through `timed.mjs` (whisperX medium), realign numbers, align to `narration-full.txt`, check the differences, then get the owner's voiceover approval.

## Plan (as written before recording)

- **Voice:** Davith, voice_id `A1hM8FCa7IxovjG1sySr`, model eleven_v4, one take per part, all parts on one flow.
- **Speech text:** `tts/part1.txt`–`part4.txt`, with years spelled as said ("twenty twenty-five", "nineteen ninety-five"). Captions keep the script's wording (`narration-full.txt`, 1,871 words).
- **Parts:**

  | Part | Sections | Characters |
  |---|---|---|
  | part1 | 1–3: cold open, brakes, lawmakers | 3,666 |
  | part2 | 4–6: quarters one to three | 2,506 |
  | part3 | 7–8: quarter four, chain reaction | 2,397 |
  | part4 | 9–12: diagnosis, fixes, replay, end line | 2,398 |
  | **Total** | | **10,967** |

- **Estimated cost:** about 0.5 credit per character, so **about 5,500 credits (≈ $1.10)**. The voiceover cap is 12,000.
- **Mid-video like-and-subscribe line:** not in the parts. Reuse the existing `remind.mp3` (same voice and wording, no cost), played in a hold after section 5.
- **After recording:** join with 0.65 s gaps → `public/airace/voiceover.wav`; transcribe on the desktop through `timed.mjs`; realign numbers; align to the script.

## Transcription and alignment (2026-12-14, desktop)

- whisperX medium through `timed.mjs`: 674 s of audio in 4.5 min (2.49× realtime). Raw output → `public/airace/voiceover.json`.
- Hand fix before realigning: whisper wrote "Q2." for "Quarter two." (the narrator said "Quarter two").
- Numbers realigned with `narration/airace/numbers.json` (it adds 442/444 → "four forty two/four forty four"; whisper wrote the clock times as "442").
- `align-script.py` → `public/airace/voiceover.captions.json`: 1,871 caption words, script wording. **32 differences, all spelling or homophones:**
  - brakes/breaks (×8)
  - "a rival"/"Arrival" (×2)
  - numbers written as digits vs. words
  - heat wave/heatwave
  - "dollars" and "percent" dropped where whisper wrote "$500" and "1%"
  
  No misread lines, so nothing needs re-recording.
- Sanity check: 220 sentences, no gap over 2 s, and no number sentence squeezed. Only very short sentences ("One.", "Not a rule.") read above 5 words a second, which is normal.
- "Long pause." is read aloud as written (at 2:57). It's for the owner to judge.
