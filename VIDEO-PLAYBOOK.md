# Video playbook

How this channel's videos are made, written after the first one, **"Sweden Spent Years Building a Warship. It Sank in 20 Minutes"** (Vasa, 8:22, December 2026). Read this before starting a new video. The Vasa files are the working template for every step: copy their structure, not their content.

---

## 1. The channel: what we make

- **Format:** 8–10 minute history explainers about famous engineering and project failures, told as a **project post-mortem** by an engineer. Over 8:00 so mid-roll ads are possible.
- **Narrator persona:** first person, a 38-year-old engineer with practical engineering, business and management experience. Calm, dry humor, never preachy. Talks to people who have sat in the meeting that caused the disaster.
- **Structure that worked (Vasa):**
  1. **Hook (~12 s):** date, place, the shock, in three or four short sentences.
  2. **Framing (~15 s):** one line, e.g. "I'm an engineer, and to me it's a project post-mortem. So let's do one." Keep it short (owner's note, video 2).
  3. **Six to eight chapters:** context and the client, the people, the physics, the warning sign that was ignored, the disaster, the inquiry and blame, the aftermath or comeback.
  4. **"The [X] syndrome" chapter:** the lessons as a numbered diagnosis, then a callback to the key image.
  5. **End card:** name and year, "Thanks for watching."
- **Music-only pauses:** five or six pauses of 3–8 s at the big moments (title card, the failed test, the disaster, the aftermath). They add about 30 s and let the visuals breathe. **Update (video 6, owner): keep them short, about 1.5–2.5 s each.**
- **Every video stands alone (owner's note, video 2):** never refer to earlier videos or draw connections to them; assume the viewer has never seen the channel before.
- **Narrator's own experience: sparingly.** One mention in the framing, and at most one or two short personal asides in the whole script. Prefer general lines ("every math teacher tells you…") over "I have been that guy".
- **Language:** **American English** everywhere: script, narration, captions, labels, description (math, center, meter, color, harbor).
- **Captions:** on, burned in, bottom-center. Labels and data boxes stay in the top two-thirds of the frame.
- **Like-and-subscribe reminders (owner's request, every video from now on):** two per video, each spoken by the narrator *and* shown with an animated demo of liking and subscribing.
  - **First: about a third of the way in,** at a natural chapter break (Gimli: end of chapter 4, shot 56). Line: "If you're liking this video, please hit like and subscribe. It's a free way to support this channel."
  - **Second: at the end,** over or just before the end card: a short ask to like and subscribe.
  - **Visual:** reuse `LikeSubscribe` in `src/gimli/shots/Chapter4.tsx`: an "ENJOYING THE STORY?" card, LIKE / SUBSCRIBE / bell buttons, and a cursor that clicks each one on the spoken word ("like", "subscribe", "support"), with bursts and SUBSCRIBE turning to a gray "SUBSCRIBED ✓".
  - **Audio:** record the line as its own clip (`public/<video>/remind.mp3`, same voice and model; about 100 credits) and play it in a `hold_after` gap in shots.json (`hold_seconds` ≈ clip length + 0.4 s), so the main narration doesn't need re-recording. Caption it by adding its word timings as extra caption pages (see `REMIND_WORDS` in Chapter4.tsx and `src/gimli/Captions.tsx`).
  - Plan both reminders in the script and storyboard from the start.
- **End screen space (owner's request, every video):** finish each video with **20 seconds of blank space** after the narration and end card, so YouTube can place its end-screen elements (links to other videos, subscribe button). Keep it visually quiet: a plain background, with the music fading out. No text, captions or graphics where the end-screen elements go. Add it as the last shot in shots.json (a `pause_after` of 20 s on the final sentence) so the timeline and the full render include it.

## 2. Working with the channel owner

- **Workflow:**
  1. Script.
  2. Approval.
  3. Voiceover.
  4. Storyboard.
  5. Build **one chapter at a time**: render each to `out/`, send it for review, fix, commit and push.
  6. Full render.
  7. Description.
  8. Titles.
  9. Thumbnails.
- **Costs: always give ElevenLabs costs in both credits and dollars** (owner's request). Rate on this account: about **$0.20 per 1,000 credits** (a 190-credit image was billed at 3.8 cents). Example: "about 1,200 credits (≈ $0.24)".
- **Credit caps per video (owner, 2026-12-13):** voiceover 12,000; **music and sound effects 2,000** (was 1,000); total 15,000. Ask before going over.
- **Evening check-in (owner's request):** each evening, tell the owner clearly what is still waiting on them before video work can continue, so no time is lost.
- **Ask before spending ElevenLabs credits on sound effects.** Propose the list with where each one goes; generate only after a yes. Voiceover and thumbnail images were requested directly; still give the cost.
- **Sources:** the owner likes real archival photos where they exist. Check licenses and credit every one.
- **Git:**
  - Commit and push to `main` after each approved step.
  - Use `git -c user.name="Claude" -c user.email="noreply@anthropic.com"`.
  - End messages with the session's attribution lines.
  - The stop hook requires a clean, pushed tree.
- **Out folder:** `out/` is gitignored. Rendered videos and thumbnails live only there (and in what was sent to the owner).

## 3. Project layout (per video)

| What | Vasa example | Notes |
|---|---|---|
| Script | `narration/vasa/script.md` | Sections with approximate times; fact-check notes in *[brackets]* |
| Narration text | `narration/vasa/narration-full.txt` | Script stripped of headings and notes (awk command in §5) |
| Voice choice | `narration/vasa/voice.md` | |
| Style guide | `narration/vasa/style-guide.md` | Look, palette, type, motion, sound |
| Extra narration and pauses | `narration/vasa/additions.md` | How the video got past 8:00 |
| Shot list | `narration/vasa/shots.json` | Cues are sentence numbers (`S12` or `S12:word`) |
| Storyboard | `narration/vasa/storyboard.md` | Generated |
| Timeline | `public/vasa/timeline.json` | Generated, frame-accurate, drives Remotion |
| Voiceover | `public/vasa/voiceover.mp3`, `voiceover.json`, `voiceover.captions.json` | |
| Sound effects | `public/vasa/sfx/*.mp3` | |
| Archival photos | `public/vasa/photos/` + `CREDITS.md` | |
| Thumbnail backgrounds | `public/vasa/thumbs/` | |
| Music | `public/music/echoes-of-time-v2.mp3` | Kevin MacLeod, CC BY 4.0 |
| Remotion code | `src/vasa/` | `VasaVideo.tsx`, `data.ts`, `theme.ts`, `ui.tsx`, `map.tsx`, `Captions.tsx`, `three/`, `shots/`, `Thumbnails.tsx` |
| Description | `narration/vasa/youtube-description.md` | |

For a new video, create `narration/<video>/`, `public/<video>/` and `src/<video>/`. Copy `theme.ts`, `ui.tsx`, `three/World.tsx`, `three/toon.ts`, `Captions.tsx`, `data.ts` and the `VasaVideo.tsx` shell, then register the composition in `src/Root.tsx`.

## 4. Script

- **Length:** the owner is fine with longer videos when the story needs it (the grid video runs about 14 minutes; "A longer video is fine. Don't trim."). Mention the length, but don't push to cut.
- Aim for **~1,200–1,350 words** at ~150 wpm for 8:00–9:00 of narration. With pauses that lands at 8:15–9:30.
- Short sentences, one idea each. Numbers written as words in the narration ("sixty-four cannons"), digits on screen.
- Keep to what the main sources agree on; word uncertain points carefully ("at least thirty", "nobody can prove"); leave a fact-check note.
- Add an engineering aside or joke per chapter. For example: "the most expensive press release of the seventeenth century", "that might be the best engineering in this whole story".
- Get the script approved **before** recording.

## 5. Voiceover (ElevenLabs)

- **Voice:** **Davith**, "Conversational, Engaging, Bold" (ElevenLabs library), **voice_id `A1hM8FCa7IxovjG1sySr`**. The owner chose it; reuse it unless told otherwise.
- **Tool:** `mcp__Elevenlabs_MCP__creative_generate_speech` with `model_id: "eleven_v4"`, `voice_id: "A1hM8FCa7IxovjG1sySr"`, `generations_count: 1`. Pass one `flow_id` for all of a video's audio so it stays on one canvas.
- **Recording in parts:**
  - Record in a few long parts (Vasa: `hook.mp3`, `part1.mp3`, `part2.mp3`), split at paragraph boundaries.
  - Audio tags such as `[deadpan]` work with v4; use them sparingly.
  - Poll `creative_get_flow_run_status`, then download with curl from the content URL. Use the **whole signed URL, unchanged**; dropping any query parameter gives 403.
- **Fixing a line:** re-record the paragraph (plus the sentence it joins onto), splice it in with ffmpeg at a pause, then re-run transcription, alignment and storyboard. Vasa did this twice: "maths"→"math", and the gunport line.
- **Cost reference:** about 120 extra words cost 854 credits, including the sentences each splice joins onto.
- **Word timings:**
  - Transcribe: `./transcribe.sh public/<video>/voiceover.wav --model medium --initial_prompt "Vasa, Gustav Adolf, ..."` writes `voiceover.json` with `word_segments`.
  - Script-accurate captions: `.venv-whisperx/bin/python scripts/align-script.py narration/<video>/narration-full.txt public/<video>/voiceover.json public/<video>/voiceover.captions.json`. This uses the approved wording with whisperX timings, and lists differences: check them; mismatches usually mean a misread line to re-record.
  - **Numbers break the timings.** whisperX writes spoken numbers as digits ("7,682", "1.77"), and its aligner can't place digits, so the words around them get squeezed into a fraction of a second. Whisper's segment windows can also end too early in number-heavy passages. Fix (Gimli video): spell the numbers back as words with `scripts/realign-words.py <wav> public/<video>/voiceover.json narration/<video>/numbers.json`, and where a sentence's timing is still too short, set its window from the real pauses (`ffmpeg -af silencedetect=n=-40dB:d=0.25`) in `narration/<video>/segment-fixes.json`. Then check words per second per sentence: anything over ~5 w/s or a gap over 2 s is suspect.
  - **Speech text:** write numbers in the ElevenLabs prompt the way they should be said ("seven-sixty-seven", "Flight one forty-three", "nineteen eighty-three", "C, G, A, U, N"); captions keep the script's wording.
  - Narration text from the script: `awk '/^## 1\. Hook/{f=1} /^## Notes for proofing/{f=0} f' narration/<video>/script.md | grep -v -E '^(##|\*\[|---)' | sed 's/\*//g' > narration/<video>/narration-full.txt`

## 6. Storyboard and timeline

- Write `narration/<video>/shots.json`:
  - Chapters, then one entry per shot.
  - `cue` is a sentence number or `S#:word`; `type` is 3D, 2D, Title card or End card; then `visual` and `text`.
  - `beat: true` marks an event inside the previous shot.
  - `pause_after` (seconds) adds a music-only gap.
  - `end_tail_seconds` sets the tail after the last line.
- Generate: `python3 scripts/storyboard.py narration/<video>/shots.json public/<video>/voiceover.captions.json narration/<video>/storyboard.md public/<video>/timeline.json`.
- **Pacing target:** a new visual every 3–7 s (Vasa averaged 4.7 s over 101 shots and 21 beats).
- The storyboard's chapter times are the YouTube chapter timestamps.
- **Timeline helpers** in `src/vasa/data.ts`:
  - `cueFrame("S94:reaches")` gives the absolute frame of a word;
  - `shotByNumber(n)` gives `{from, durationInFrames, beats}`;
  - `videoCaptions` and `sentences` are caption lists already shifted for the pauses.
- **Timing inside a shot:** `const local = (n, cue) => cueFrame(cue) - shotByNumber(n).from;`. Animate every label to the word that names it.
- **Checking cues:** write a temporary `src/<video>/_c.ts` that imports from `./data` and prints frames, run it with `npx tsx`, then delete it.

## 7. Visual style

The full guide is `narration/vasa/style-guide.md`. In short:

- **Look:**
  - Low-poly 3D with flat cel (toon) shading and dark outlines (`three/toon.ts`).
  - 2D overlays on top: parchment callout labels with a red pin and a line that draws on, a black monospace data box, date boxes and stamps.
  - A navy grid background for 2D cards.
  - Subtle vignette.
- **Palette** (`theme.ts`): navy `#0b1329`, parchment `#dcd3b8`, ink `#1a1a1a`, red `#8b0000` / bright `#c0392b`, orange `#d97706`, gold `#d4a23a`.
- **Fonts:** EB Garamond (titles, labels), IBM Plex Mono (data, dates), Inter (captions, thumbnails).
- **Motion:** eased camera moves (slow orbits, tracking shots, push-ins); everything eases; nothing snaps. Chapter cards are parchment title cards.
- **Reusable building blocks:**
  - `three/World.tsx`:
    - `Scene3D({camera, sky, fog, studio})` (local clipping on);
    - `Water`, `Harbor`;
    - `toScreen(cam, p)`, which projects a 3D point into the 2D overlay to pin labels to objects.
  - `ui.tsx`: `useEnter`, `useProgress`, `GridBackground`, `ParchmentCard`, `DateBox`, `DataBox`, `Label`.
  - `shots/Chapter1_3D.tsx` `ChapterCard`; `shots/Chapter2.tsx` `Stamp` (rubber stamps such as ARRESTED); `shots/Chapter4.tsx` `HeelGauge`; `shots/Opening2D.tsx` `Crown`.
  - `shots/Chapter7.tsx` `ArchivePhoto`: a real photo with a slow zoom and pan, a vignette, an optional parchment date tag and a credit line. Its tag follows the photo's own frame, so a photo can carry across a cut.
  - `map.tsx`: `BalticMap` and `project` (d3-geo and world-atlas) for 2D maps.
  - `three/Ship.tsx`: the Vasa model. A new subject needs its own model, but keep the same toon materials and outline approach.
- **Shot code pattern:** one React component per shot (`Shot42`), registered in a `SHOTS` map. `VasaVideo.tsx` places each in a `<Sequence>` from the timeline, then adds the captions, the SFX cue list and the music.
- **Underwater and depth looks:** fog colors and gradient skies (`UNDERWATER_SKY`, `Silt`). Clip tall geometry at the water surface with a clipping plane (`CutShip`).

## 8. Sound

- **Music:**
  - Kevin MacLeod, "Echoes of Time v2" (incompetech.com), CC BY 4.0.
  - Levels (`musicVolume` in `VasaVideo.tsx`): 0.22 under narration, up to 0.5 for the title card, then 0.12, with a 45-frame fade at the end.
  - **Looping:** the track ends with 8.5 s of silence (276.6–285.15 s). Loop it at 276.4 s (`MUSIC_FRAMES` in `GridVideo.tsx`), not at the file length, or every loop boundary leaves a music gap. The Gimli video still loops at 285.1 s.
  - A second track was offered but never chosen. Scott Buckley (also CC BY 4.0) fits the style.
- **Sound effects (ask first):**
  - Tool: `mcp__Elevenlabs_MCP__creative_generate_in_flow` with `node_type: "sfx"`, `model_id: "eleven_text_to_sound_v3"`, `generations_count: 1`. About 17 credits each.
  - Prompt style: "…, no music, no voices, about 5 seconds".
  - Level each file with ffmpeg `loudnorm=I=-19..-25:TP=-2`, so beds sit about 10 dB under the narration.
- **SFX cue list:**
  - One array of `{name, file, from, dur, vol, fadeIn, fadeOut, loop?}` in `VasaVideo.tsx`, rendered as `<Sequence>` + `<Audio>` with a volume envelope.
  - Place each sound by word cue (`cueFrame(...)`) or by shot (`sh(n).from`).
  - Vasa used: harbor ambience, storm, wax-seal stamp, shipyard, frost, ballast stones, running crew, hull creak, drawer, water gushing, sinking, ink stamp (three times), underwater loop, winch, breaking the surface.
- **Final loudness:** about -14 LUFS, true peak no higher than -1 dBFS. Full renders come out off target (Vasa +0.4 dBFS peak; Gimli -16.9 LUFS), so always finish with `scripts/finish-audio.sh out/<video>-full.mp4`: it adds the gain to reach -14 LUFS and limits peaks at 4x oversampling (a plain 48 kHz limiter let peaks through to +0.9 dBFS).
- **Flicker check on a full render:** `flicker-check.py` streams frames, so it works on the whole video; every hit should be at a shot start or beat in `timeline.json`.

## 9. Archival photos (Wikimedia Commons)

- **Where to look:** a Commons category for the subject (e.g. "Vasa (ship, 1627) - Salvaging of the wreck", "Exterior of the Vasa Museum").
- **Network:** commons.wikimedia.org and upload.wikimedia.org are on this environment's allowlist.
- **Rate limits:** this cloud session shares one outbound address, and anonymous API calls often get **429**. What works:
  - **Licenses:** `https://commons.wikimedia.org/w/index.php?title=File:<name>&action=raw` (not the API) shows the `{{license}}` template, Author and Date.
  - **Listing a category:** the plain HTML page `https://commons.wikimedia.org/wiki/Category:<name>` includes thumbnail URLs.
  - **Thumbnails:** download only at **standard widths: 330, 1280 or 1920 px**. Other widths (400, 2400, 2560) return **400 Bad Request**. A 330 px contact sheet of 58 images downloads without retries.
  - **Originals** are often 429. Use the 1920 px thumbnail (enough for 1080p), with retries spaced 20–30 s apart in a background job.
  - Use a generic User-Agent with no personal details. The owner couldn't get a Wikimedia token, so plan on no token.
- **Licenses:**
  - **PD-Sweden-photo** (ordinary photos older than 50 years) is free to use in Sweden.
  - **CC BY / CC BY-SA:** credit the author, name and link the license, link the source, and say if it was edited. BY-SA is share-alike; mention that to the owner.
  - Record every file in `public/<video>/photos/CREDITS.md`, show a small credit line on screen, and list them in the description with timestamps.
- **Placement that worked:** music-only beats (a three-photo montage at the raising), a dissolve from a historical photo to a modern one on "Today…", and a photo under the end card.

## 10. Building, rendering and QA

- **Studio:** `npm run dev` (port 3000).
- **Typecheck:** `npx tsc --noEmit -p .`
- **Stills:** `npx remotion still <Comp> <out.png> --frame=N --gl=angle --scale=0.5 --log=error`.
  - Run stills **one at a time**.
  - Look at them before rendering: put a few frames in a grid with PIL.
  - Check label overlaps, text clipping, and objects hidden by props or the camera.
- **Chapter render:** `npx remotion render <Comp> out/<video>-chapterN.mp4 --frames=A-B --gl=angle --log=error --concurrency=4`. A 2,600-frame chapter takes about 8–10 min.
- **Full render:** `npx remotion render <Comp> out/<video>-full.mp4 --gl=angle --log=error --concurrency=4`.
  - Expect about 5 fps: Vasa's 15,074 frames took about 52 min.
  - Run it in the background with a long timeout.
  - Estimate progress from the size of `/tmp/react-motion-render*/pre-encode.mp4` at about 12.7 KB per frame.
- **Audio-only fixes:** render with `--codec=wav`, then remux with ffmpeg `-map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k`.
- **Flicker check after every render:** `python3 scripts/flicker-check.py out/<clip>.mp4 <first_frame>`. Hits should be shot cuts only.
- **Before sending the full video:**
  - Check the frame count and duration with ffprobe.
  - Decode it end to end (`ffmpeg -v error -i … -f null -`).
  - Run `scripts/finish-audio.sh`.
- **Remotion downloads:** CLI commands that download need `NODE_USE_ENV_PROXY=1`. Rendering uses the preinstalled headless Chrome (set in `remotion.config.ts`).

## 11. Publishing

- **Titles:** the owner wants it unmistakable that a ship (or the thing) failed, how long it took to build, how fast it failed, and that it was a blunder. Chosen formula: **"[Who] Spent Years Building [a Thing]. It [Failed] in [Time]."** Alternatives: "Years to Build, 20 Minutes to Sink: The [X] Disaster". Avoid profanity in titles and thumbnails: it limits ads.
- **Description:**
  - Template: `narration/vasa/youtube-description.md`.
  - Contents: a hook paragraph, the chapters (from the storyboard), sources and further reading, photo credits with timestamps and license links, the music credit in Kevin MacLeod's exact format, "All other visuals are original 3D animation", and three hashtags.
- **Thumbnails:**
  - The owner chose **photorealistic AI backgrounds** over the video's 3D style.
  - **Generate:** `mcp__Elevenlabs_MCP__creative_generate_image` with `model_id: "gpt-image-2.5-sunburst"`, `generations_count: 1`. About 190 credits (about 4 cents) per image, 1280×720.
  - **Prompts:** "Photorealistic cinematic photo, wide 16:9 landscape…, no text, no lettering". Say where the subject should sit in the frame, so there's room for text.
  - **Text:** add it in Remotion (`src/vasa/Thumbnails.tsx`: `RealWhatHappened`, `RealSankDayOne`, `RealFatalMistake`). Never let the AI draw text.
  - **Render:** `npx remotion still <Comp> out/thumbnails/<Comp>.png --scale=0.6667` gives 1280×720.
  - **Owner's thumbnail rules:**
    - 2–3 words in big white Inter Bold with a thick black outline. **No red letters** (hard to read); use a **thick red underline** instead.
    - **Text must not cover the subject.** Put it in empty sky or water, or in one full-width line along the bottom.
    - The subject must read as a ship (or whatever it is) at **phone size**: check a 160 px-wide copy.
    - Small parchment tags for dates ("10 AUG 1628", "20 MIN LATER" in red).
    - A red ellipse around "the mistake".
    - Brighter is better.
  - **Final Vasa set:** WHAT HAPPENED? (before/after split), SANK ON DAY ONE (mid-capsize; the owner's favorite), FATAL MISTAKE? (gunports circled).
- **AI voice label:** YouTube's "altered or synthetic content" label targets realistic depictions of real people or events. An AI voiceover over animation usually doesn't need it; the owner decides at upload. Realistic AI thumbnails are dramatized, so don't present them as historical images.

## 12. Lessons learned (avoid repeating these)

- **3D staging:**
  - From a side view, a heel is invisible. Use a **bow-quarter chase camera** to show rolling.
  - A model rolled toward the camera shows its deck and hides its hull; roll it away, or move the camera.
  - Props (bollards, pontoons) end up in front of the subject; check stills from the final camera.
  - Masts poke through the water surface in underwater shots; clip them (`CutShip`).
- **Overlays:**
  - Labels collide with data boxes and with each other; clamp x positions and check the stills.
  - Silhouettes or figures meant to stand on land can end up floating on water; check `toScreen` positions.
- **Transitions:**
  - Never stack a darken, a new element and a fade to black on the same line of narration. Do the mood change in the pause before the line, bring the key image in on its word, hold it, and **crossfade straight into the next shot**. Render the previous shot inside the next with `<Sequence from={-prevDuration}>`.
  - When a still image carries across a cut, drive its animation from its own frame counter so it doesn't restart.
- **Flicker:** flags and the build time-lapse strobed (z-fighting, materials changing between frames); see the commits from 5a38e97 to 96ca9cf. Run the flicker check on every chapter.
- **Shell:** `rm` with an unguarded variable glob is blocked by a safety check; use `"${D:?}"` or don't delete.
- **Waiting:** foreground `sleep` is blocked. For long jobs use background commands with `until` loops, and give background jobs a long `timeout` (the default kills them at about 20–30 min).

## 13. Checklist for the next video

1. Pick the subject; research the main sources; write `narration/<video>/script.md` (§4) → **approval**.
2. Write `voice.md` (Davith unless told otherwise) and `style-guide.md` (copy Vasa's, adapt the palette accents and subject models).
3. Record the voiceover in parts (§5) → splice → transcribe → align → check the differences. Narration length plus pauses should be over 8:00.
4. Write `shots.json` → `storyboard.py` → review `storyboard.md` (shot lengths 3–7 s, chapters).
5. Scaffold `src/<video>/` from Vasa's shell; register the composition; build placeholders for every shot.
6. Build chapter by chapter: stills → fixes → chapter render → flicker check → send → **approval** → commit and push.
7. Propose sound effects per chapter → **approval** → generate, level, cue.
8. Find archival photos (§9), check licenses, add them with credits.
9. Full render → `finish-audio.sh` → verify → send. Verify includes `scripts/zfight-check.py` on every 3D shot (with `--heat`) and a short-term loudness scan for steps over 1.5 dB at chapter changes (§18).
10. Description (§11) → title options → thumbnail concepts → generate and lay out thumbnails → check them at phone size.

## 14. Lessons from video 3 (power grid, "what if" scenario, 14:23)

- **Format variant that worked:** a hypothetical scenario told hour by hour ("this night hasn't happened, but every link in it already has"), then the fixes, then the same night replayed with the fixes ("boring is the goal"). Mark it SCENARIO on screen; back every link with a real event in the script notes. Longer than 8–10 min is fine ("Don't trim").
- **Voice fixes:** to add a pause inside a sentence, re-record the line with the pause spoken (e.g. "3:04 a.m. … And then ice"); an inserted silent gap sounds like a cut. Keep such pauses short (about 0.7 s).
- **Music:** loop "Echoes of Time v2" at 276.4 s (see §8); the file ends in 8.5 s of silence.
- **Soundtrack-only re-renders:** after an audio change, render `--codec=wav` for the whole composition (about 5 min) and mux it onto existing video instead of re-rendering the picture.
- **Thumbnails (owner's notes):**
  - Nothing may be pure black: a blacked-out city still needs a visible skyline outline (lift the sky behind it, `mix-blend-mode: lighten` with a dark navy on the silhouettes).
  - Brighter, recognizable at phone size: a neighborhood must read as a winter neighborhood; dark night shots of a tree and line do not.
  - AI ice looks fake when uniform; ask for uneven, chunky ice of mixed sizes.
  - A spark drawn in SVG looks fake, however detailed; use a real-looking event in the photo (an exploding transformer, by AI edit) instead.
  - AI image **edits** (a reference image wired in) cost about 433 credits (~$0.08), more than a new image (~190). Say so before starting one.
- **Final grid set:** LIGHTS OUT (half-dark skyline), NO POWER. (dark frozen street), IT STARTS HERE (exploding transformer on an iced pole).

## 15. Lessons from video 4 (Hyatt Regency walkway collapse, 9:56)

- **Channel status:** first set of five before going live: Vasa, Gimli Glider, power grid (scenario), Hyatt. **One more to make.** The owner posts to YouTube.
- **Unattended mode worked:** after the storyboard, the owner gave standing approvals in `narration/hyatt/approvals.md`: build all chapters without waiting, self-QA, send each for an optional look, fix notes in one batch, with credit caps per item and a spend log. Reuse that file as the template.
- **Disasters with deaths (sensitivity rules):**
  - Humor only about the engineering and paperwork.
  - No victims on screen. In the video, the collapse is a diagram and the rescue is seen from outside; people appear only as faceless silhouettes, and only before the event.
  - Labels must not claim more than the sources say (no invented dates or table numbers); paraphrased defenses are marked "paraphrased".
- **Owner's review notes (fix these up front next time):**
  - A 3D flip (`rotateY`) past 90° shows a mirrored back face for a few frames, which reads as a flicker. Use `backfaceVisibility: "hidden"`, hide the element before it turns edge-on, and don't apply a perspective transform while it is still flat. The flicker check does not catch this; look at stills of every flip.
  - **Archival photos stay up at least ~3 s.** If the shot ends too soon, carry the photo across the cut into the next shot.
  - **No droning sound beds** (a looping projector hum) that don't add to the story. A short effect is fine.
- **Titles:** the owner wants it clear **what kind of place** it was (a hotel) and that **an engineering error** caused it. Chosen set for A/B testing: "The Engineering Mistake That Brought Down a Hotel Walkway", "114 Dead: The Engineering Error Behind the Hyatt Walkway Collapse", "The Engineering Error Nobody Checked: The Hyatt Regency Collapse". Brainstorm grouped title lists, give picks, and let the owner choose.
- **Thumbnails (owner's notes):**
  - **Photorealistic and true to the real place:** it must look like the actual site. Here: the two walkways stacked one directly above the other, **spanning the whole atrium between two buildings**, never cut off at the ends.
  - A dramatized event should show **how it first failed** (as in the video): one connection letting go and the walkway starting to drop in a V. Not a rubble cloud.
  - Dark or evening shots are rejected: "you can't see what's going on".
  - **Workflow: backgrounds first, then a list of text suggestions; render text only when the owner says.** Use the owner's exact words (DEADLY SHORTCUT, not "A DEADLY SHORTCUT").
  - Owner's text rule here: **3 words that make clear it was deadly**.
  - Pure white letters: pass `color="#ffffff"` to `BigText` (its default is the theme's cream).
  - Image edits from a reference: about 433 credits each; the first "subtle" edit needed a second pass. Budget for two.
- **Final Hyatt set:** FATAL FLAW (first failure, break circled), DEADLY SHORTCUT (designed vs. built blueprint), DEADLY DESIGN CHANGE (looking up at the stacked walkways). All in `src/hyatt/Thumbnails.tsx`.
- **Timing:** a full 10-minute render takes about 26 minutes, plus 5–8 minutes for audio finishing and QA; longer if other renders compete for the CPU.
- **Cue gotcha:** hyphenated words are single caption tokens (cue "S93:walkway#2", not "second").

## 16. Lessons from video 5 (orbit chain reaction, "what if" scenario, 11:32)

- **Channel status:** the first set of five is done (Vasa, Gimli Glider, power grid, Hyatt, orbit). The owner posts to YouTube.
- **3D space scenes (three.js via @remotion/three, `src/orbit/three/`):**
  - three r187 treats `IcosahedronGeometry` detail as a **linear** subdivision count: use about 22 for a smooth low-poly Earth, not 5.
  - Debris and satellites as `Points` with `sizeAttenuation` off, a round dot texture and additive blending; plain points vanish against the Earth.
  - For a close-up "in orbit", put the camera in the local frame (east, up, north) at an anchor and set the camera's `up` vector, or the Earth appears sideways.
  - When one camera move spans two shots, pass a frame offset (`f0`) so it doesn't restart at the cut.
  - Pick highlighted objects by their position at that time (facing the camera), not by index: indexed satellites are often on the far side.
  - A trail pointing at the camera is invisible: send it sideways across the frame.
- **Sensitivity (scenario with an attacker):** keep the adversary fictional and unnamed (no flags, no country shapes), no strikes on cities, nobody dies on screen; list every real precedent country by name in the evidence, and blame none of them for the scenario.
- **Headlines:** show headline cards with the outlet name and date as text (no logos), and put the links in the description.
- **ElevenLabs downloads:** use the generation's full `content_url` (with its `response-content-disposition` query); a shortened URL returns an HTML error page.
- **Thumbnail prompts:** words like "struck" or "hit by a missile" can trip the content filter (generation blocked). Describe the result (a satellite shattering, fragments flying) instead of the attack.
- **Archival photos:** a night photo (Crew-5 splashdown) was too dark on screen; a daytime one (Crew-4) worked. Prefer daylight shots.

## 17. Publishing to the channel (owner's rules, from video 6)

- **Never make anything public without the owner's approval.** Every upload (videos, Shorts, anything) goes up as **private** first. Switch it to public, unlisted or scheduled only after the owner says so for that item.
- Uploads go through the vidIQ connector, which is linked to the Engineered to Fail channel (@engineeredtofailucs): `vidiq_video_upload` (localFile) → `vidiq_social_post_draft_create` (YouTube, `privacyStatus: "private"`) → show the draft → `vidiq_social_post_publish` only after the owner says "post it". Record the YouTube video ID in `narration/<video>/youtube-upload.json`.
- **Thumbnails:** from video 6 on, the owner makes thumbnails elsewhere. Don't generate or lay out thumbnails unless asked.
- **Shorts:** cut from the finished video at sentence boundaries, **vertical only** (1080×1920; the owner doesn't use horizontal versions), and send them for review before any upload.
- **3D scenes in a vertical Short:** wrap the 1920×1080 video in `<CanvasSize.Provider value={{ width: 1920, height: 1080 }}>` (from `src/gimli/three/World.tsx`). Without it the 3D canvas takes the composition's 1080×1920 size and the right part of the picture stays blank.
- **Shorts audio:** after rendering a Short, replace its soundtrack with the same span of the finished full video (ffmpeg `-map 0:v -map 1:a`, `-c:v copy`, `afade` in 0.3 s and out 0.8 s). Rendered inside a Sequence shifted by minutes, the voiceover went missing from some clips. Check each Short's mean loudness (`volumedetect`): they should all be within a few dB.

## 18. Lessons from video 7 (Surfside condo collapse, 11:29)

- **Sweep the full render, not just the per-shot stills.** Per-shot contact sheets sample a few points and missed a camera passing through a garage wall (shot 18: dark frames, then a pop). The flicker check caught it as the only hit not on a cut. After every full render, match the flicker hits against `timeline.json` cuts and beats and inspect any hit that isn't on one, then make 4-second sweep sheets (`ffmpeg -vf "fps=1/4,scale=384:-1,tile=5x6"`) and look at all of them.
- **Camera moves near geometry:** a straight `camAt` path into an enclosed space (a garage under a deck) can cross walls. End the move outside, or check every frame of the push-in (render just that range and run the flicker check on it).
- **Reuse sounds:** 22 of 24 effects came from earlier videos (`public/*/sfx`); only two new ones were generated (17 credits).
- **Shorts spans without bundling the video:** compute them with `npx -y tsx` on a script that imports only `data.ts` (importing the Shorts file pulls in three.js and fails under tsx). Run ffmpeg with `-nostdin` inside `while read` loops.
- **Commons:** pre-collapse street views from Mapillary (CC BY-SA 4.0) and a cleared-site photo with exposed rebar (CC BY 2.0) worked; rescue photos were left out by the sensitivity rule.


### Owner review of video 7 (round 1) and what fixed it

- **Z-fighting is invisible to the flicker check.** The owner saw shimmer on the pool deck in six 3D shots; `flicker-check.py` (whole-frame jumps) never flagged it. Cause: garage column and wall tops sat exactly at the deck surface (y = 0). Rule: in 3D scenes, never let two faces share a plane; end hidden parts at least 0.3 units below the surface they sit under. To check, run `python3 scripts/zfight-check.py out/<video>.mp4 <shot start frames> --heat <dir>` (flip pixels: A→B→A over three frames, on 90-frame clips) and look at where the red is. Remaining hits on swaying palms and window grids under a moving camera are normal motion.
- **Don't leave an empty hole.** A see-through cutaway of an empty garage read as a blank pit. Put something in it (parked cars) and make the thing the narration names (columns) appear on its word.
- **Icons must read at a glance.** A rotating three-arc "storm" symbol looked like a fan. Use a labeled card (cloud, rain, wind lines, plus the storm's name and date).
- **Music swells:** "Echoes of Time v2" varies by up to 10 dB inside the track. `SurfsideVideo.tsx` now levels music from a per-second ebur128 profile (`music-loudness.json`; pull down to about -17 LUFS, at most -8 dB, never boost).
- **Narration drift:** ElevenLabs delivery can step up 3-4 dB between sentences (Surfside 10:16, "And for forty years"). Level the voiceover over a 7-second window toward its median (`vo-level.json`, -3 to +2 dB). A 12-second window was too slow. Check: short-term loudness of the mix around each chapter change; flag any step over 1.5 dB.
- **Audio-only fixes don't need a full re-render:** `npx remotion render <Comp> out/audio.wav --codec=wav` (about 6 minutes), then mux with `-c:v copy`. Shorts take their audio from the finished full video, so re-cut them after any audio change.
- **Redesigns: mock-ups first, clearly labeled.** For a diagram the owner calls plain, build 2-3 options as compositions (`Shot2Options.tsx`), render full-size stills (`--scale=1`; the default 0.5 looked soft), put a gold banner with OPTION A / B / C on each, and show start and end frames. The owner picked A, the axonometric drawing (night, lit windows scattered at random, never in rows; nothing decorative on the deck).
- **Release:** the owner schedules the release time manually in YouTube Studio. Leave the vidIQ draft private with no publish time.

## 19. Lessons from video 8 (Boston Molasses Flood, 10:01)

- **Ground layers need real gaps.** Lot, snow patches and street planes 0.01-0.02 m apart shimmered at a distance in every wide shot (zfight-check means of 700-15,000). Spacing them 0.2 m apart (lot -0.5, snow -0.3, street -0.1) brought every shot under 65. Run zfight-check on a 96-frame test render of the worst shots (`--frames=a-b`) before re-rendering the whole video.
- **The flicker check can't see shimmer.** The first full render passed flicker-check (only cuts and beats) yet failed zfight-check. Run both on every full render.
- **Disaster footage:** with the owner's OK, one archival aftermath panorama (a wide view, no identifiable victims or rescue) worked as a framed print held over the dimmed 2D map, after the wave chapter. The wave itself stays 2D (map, diagrams), with no SFX.
- **Humor stays on the paperwork.** The punchlines ("you just make it the same color as the leak", the anarchists "in charge of the leaks") target the company's decisions, never the victims.
- **4-second sweep sheets can miss short holds.** A photo on screen for 4 seconds fell between samples; spot-check every photo and title card at its own time.
- **vidIQ uploads from the cloud:** run the resumable POST/PUT yourself (`curl` POST with `x-goog-resumable: start`, then PUT the file to the `location`); six files went up in under two minutes.
- **Owner's standing OK for private uploads:** when the owner says "send them to YouTube as private when ready", upload the main video and Shorts as private after QA without asking again. Still never public or scheduled.
