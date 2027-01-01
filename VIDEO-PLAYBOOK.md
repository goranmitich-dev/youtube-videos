# Video playbook

How this channel's videos are made, written after the first one, **"Sweden Spent Years Building a Warship. It Sank in 20 Minutes"** (Vasa, 8:22, December 2026). Read this before starting a new video. The Vasa files are the working template for every step: copy their structure, not their content; for code, copy from the newest video (see `ASSETS.md`).

**The other notes:**
- `VIDEO-CHECKLIST.md`: every step from idea to release. Copy it to `narration/<video>/checklist.md` and tick it off.
- `CHANNEL-LOG.md`: every video with its status, YouTube IDs and credits.
- `PERFORMANCE.md`: how the videos do on YouTube, and what we're learning from it.
- `ASSETS.md`: reusable sound effects, music, 3D models, 2D components and scripts.
- `PLAYBOOK-HISTORY.md`: the lessons video by video, with the background behind each rule.

---

## Rules at a glance

The ones that cost us a redo when forgotten. Details are in the sections below.

1. **The owner releases everything by hand (2026-12-17).** YouTube gets **full videos only, no Shorts**; Shorts go on the other platforms as promos for the full video. We don't upload or post anything: we hand over each video's full MP4, its paste-ready description and its vertical Shorts on the desktop (§11).
2. **Ask before spending:** give ElevenLabs costs in credits and dollars (about $0.20 per 1,000); stay under the per-video caps (voiceover 12,000, music and SFX 2,000, total 15,000); ask before any sound effects (§2).
3. **Get approvals in order:** script → voiceover → storyboard → chapters → full render; record each in `narration/<video>/approvals.md` with the owner's words (§2).
4. **Check facts against the primary source** (the official investigation report) before the script goes for approval (§4).
5. **Every video stands alone:** never refer to earlier videos (§1).
6. **Disasters with deaths:** follow the sensitivity rules (§12).
7. **Two like-and-subscribe reminders** (each its own clip), **a comment call to action after each**, and **20 s of end-screen space** in every video (§1).
8. **No thumbnails unless asked**; the owner makes them (§11). Every upload is tagged **"Engineered to Fail"** (exact spelling); tags stay under 500 characters (§11).
9. **American English** everywhere.
10. **QA every full render** with flicker-check, zfight-check, sweep sheets, a loudness scan and `finish-audio.sh` (§10). Render one job at a time.
11. **Sound files:** never use `stamp.mp3` (a 10 ms click); stamps use `ink-stamp`, placed in a narration pause (§8).
12. **Run each step where it's fastest:** renders, stills and audio renders go on the desktop; whisperX runs about as fast in the cloud, so a cloud session times the voiceover and writes the real storyboard, then pushes and hands off at the build unless the owner says the desktop is off. Wrap every slow step in `scripts/timed.mjs` (§10a).
13. **Keep the notes current:** update `CHANNEL-LOG.md` at each milestone, and fold each video's lessons into this playbook when it wraps (§15).
14. **Chapter titles are for viewers:** name what happens in each chapter; never production labels such as "Hook", "What we're doing" or "End" (§11).
15. **One version per video, and upload only the latest:** one session builds a video. Before any upload, check that the file was rendered after the last approved change to `src/<video>`; never send a draft prepared before the owner's notes (§11).
16. **Photoreal 3D hero shots are built in Blender and rendered on a rented GPU** (owner approved the look 2026-12-28). Stills run on the desktop. The **previs video** and the full-size frames are rendered on a RunPod RTX 4090 (previs on the pod: owner's decision, 2026-12-29); full-size frames **only after the owner approves the previs**. **Ask the owner before starting a pod** (it spends their balance), and terminate it when the clip is downloaded (§7a). Before the pod run, look at one full-size still of every label style: the small previs hides letters that fill in.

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
- **Comment call to action (owner, 2026-12-23: every video from Titan on):** one spoken clip, played twice: right after the mid-video reminder and just before the end card, with the `CommentCard` (`src/titan/shots/bits.tsx`). Line (owner, 2026-12-31: speak to the one viewer, not about "our viewers"; for every call to action from Solar Superstorm on, mid-video and at the end): "Have a question about this video, or an idea for our next video? Drop me a comment! I'd love to hear from you!" The clip with this wording is `public/solarstorm/comment.mp3` (6.16 s, 55 credits) with `comment.words.json`; copy it at no cost. It adds about 15 s to the video. The older clip (`public/titan/comment.mp3`, 6.72 s) ends "I love to hear from our viewers!": don't use it in a new video. `CommentCard` takes a `word` function, so pass the video's own word timings (see `src/solarstorm/shots/kit.tsx`). The description's written line follows the same rule (owner, 2026-12-31): "Have a question about this video, or an idea for the next one? Drop me a comment. I'd love to hear from you."
  - **Visual:** reuse `LikeSubscribe` in `src/gimli/shots/Chapter4.tsx`: an "ENJOYING THE STORY?" card, LIKE / SUBSCRIBE / bell buttons, and a cursor that clicks each one on the spoken word ("like", "subscribe", "support"), with bursts and SUBSCRIBE turning to a gray "SUBSCRIBED ✓".
  - **Audio:** record the line as its own clip (`public/<video>/remind.mp3`, same voice and model; about 100 credits) and play it in a `hold_after` gap in shots.json (`hold_seconds` ≈ clip length + 0.4 s), so the main narration doesn't need re-recording. Caption it by adding its word timings as extra caption pages (see `REMIND_WORDS` in Chapter4.tsx and `src/gimli/Captions.tsx`).
  - Plan both reminders in the script and storyboard from the start.
- **End screen space (owner's request, every video):** finish each video with **20 seconds of blank space** after the narration and end card, so YouTube can place its end-screen elements (links to other videos, subscribe button). Keep it visually quiet: a plain background, with the music fading out. No text, captions or graphics where the end-screen elements go. Add it as the last shot in shots.json (a `pause_after` of 20 s on the final sentence) so the timeline and the full render include it.
- **Format variant: the "what if" scenario** (grid, orbit, AI): a hypothetical night or event told hour by hour ("this night hasn't happened, but every link in it already has"), then the fixes, then the same events replayed with the fixes ("boring is the goal"). Mark it SCENARIO on screen; back every link with a real event in the script notes. Keep any adversary fictional and unnamed (no flags or country shapes), no strikes on cities; list real precedents by country in the evidence and blame none of them for the scenario.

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
  9. Shorts, upload (private) and the wrap-up notes. Thumbnails only if the owner asks. Full list: `VIDEO-CHECKLIST.md`.
- **Costs: always give ElevenLabs costs in both credits and dollars** (owner's request). Rate on this account: about **$0.20 per 1,000 credits** (a 190-credit image was billed at 3.8 cents). Example: "about 1,200 credits (≈ $0.24)".
- **Credit caps per video (owner, 2026-12-13):** voiceover 12,000; **music and sound effects 2,000** (was 1,000); total 15,000. Ask before going over.
- **Evening check-in (owner's request):** each evening, tell the owner clearly what is still waiting on them before video work can continue, so no time is lost.
- **Ask before spending ElevenLabs credits on sound effects.** Propose the list with where each one goes; generate only after a yes. **Standing approval (owner, by voice, 2026-12-27):** sound effects costing less than $1 (about 5,000 credits) need no ask; go ahead, log the spend in the video's `approvals.md`, and stay under the caps (the 2,000-credit music and SFX cap still applies). Voiceover and thumbnail images were requested directly; still give the cost.
- **Sources:** the owner likes real archival photos where they exist. Check licenses and credit every one.
- **Git:**
  - Commit and push to the session's working branch after each approved step.
  - Use `git -c user.name="Claude" -c user.email="noreply@anthropic.com"`.
  - End messages with the session's attribution lines.
  - The stop hook requires a clean, pushed tree.
- **Out folder:** `out/` is gitignored. Rendered videos and thumbnails live only there (and in what was sent to the owner).
- **Unattended mode:** after the storyboard, the owner often gives standing approvals (build all chapters without waiting, self-QA, send each for an optional look, fix notes in one batch). Write them in `narration/<video>/approvals.md` with caps per item and a spend log; `narration/hyatt/approvals.md` is the template.
- **Standing OK for private uploads:** when the owner says "send them to YouTube as private when ready", upload the main video and Shorts as private after QA without asking again. Shorts normally go for review first, unless the owner says otherwise for that video ("cut the Shorts then upload").
- **Network:** if a primary source's host is blocked, propose adding the exact hosts to the environment (`update_environment`); don't settle for secondary sources. Some sites refuse automated requests even when allowed (the Coast Guard's, Titan video): then use the other primary report, and cut any quote that can't be confirmed at its source.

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
- **Pace:** Davith on eleven_v4 reads about **175–180 words per minute** (Soyuz 1,749 words → 9:55; Key Bridge 2,092 → 11:36). For 8:00–9:00 of narration, aim for about **1,450–1,600 words**; pauses, reminders and the end screen add about 30–50 s. (The first videos assumed 150 wpm; their time estimates ran long.)
- Short sentences, one idea each. Numbers written as words in the narration ("sixty-four cannons"), digits on screen.
- Keep to what the main sources agree on; word uncertain points carefully ("at least thirty", "nobody can prove"); leave a fact-check note.
- Add an engineering aside or joke per chapter. For example: "the most expensive press release of the seventeenth century", "that might be the best engineering in this whole story".
- Get the script approved **before** recording.
- **Fact-check against the primary source before approval.** Use the official final report (NTSB, NIST, the inquiry) and record every correction in `narration/<video>/research.md`. The Key Bridge draft built from Wikipedia had six errors the NTSB report fixed.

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
  - **Changing one line after the proof (video 17):** record only the passage (whole sentences, cut at paragraph pauses, with a sentence of context on each side inside the take), match its level, splice it into `voiceover.wav`, and rebuild the mp3 and `vo-level.json`. Patch the timings instead of re-transcribing: whisperX on the short take, replace those words in the captions and `voiceover.json`, shift every later time by the length change, and shift `caption-fixes.json` (indexes and times). Then `storyboard.py`, `check-cues.mjs`, full render. **Make the length change a whole number of frames** (cut the take so the narration ends up shorter or longer by a multiple of 1/30 s): every later shot then keeps its length and only moves; a 167 ms change moved 29 shots and 7 beats by a frame on the Titan remake. **Measure sound on the file the video plays** (Titan's `voiceover.wav` was the first recording, `voiceover.mp3` the current one), and search the video's code for corrections keyed to a voice time (a `CUT_TAIL` table): they go stale without an error when the narration changes. The session can't hear the join: ask the owner to listen there.
  - **Numbers break the timings.** whisperX writes spoken numbers as digits ("7,682", "1.77"), and its aligner can't place digits, so the words around them get squeezed into a fraction of a second. Whisper's segment windows can also end too early in number-heavy passages. Fix (Gimli video): spell the numbers back as words with `scripts/realign-words.py <wav> public/<video>/voiceover.json narration/<video>/numbers.json`, and where a sentence's timing is still too short, set its window from the real pauses (`ffmpeg -af silencedetect=n=-40dB:d=0.25`) in `narration/<video>/segment-fixes.json`. Then check words per second per sentence: anything over ~5 w/s or a gap over 2 s is suspect.
  - **`segment-fixes.json` matches by substring**, on every segment. Keep each `match` long enough to be unique: "three." also hits "twenty twenty-three." For a one-word sentence ("Three."), set its window directly in `voiceover.json` before realigning (Titan video).
  - **Speech text:** write numbers in the ElevenLabs prompt the way they should be said ("seven-sixty-seven", "Flight one forty-three", "nineteen eighty-three", "C, G, A, U, N"); captions keep the script's wording.
  - Narration text from the script: `awk '/^## 1\. Hook/{f=1} /^## Notes for proofing/{f=0} f' narration/<video>/script.md | grep -v -E '^(##|\*\[|---)' | sed 's/\*//g' > narration/<video>/narration-full.txt`
- **Cost:** about **0.5 credit per character** on eleven_v4 (Soyuz 10,048 characters → 5,021 credits; Key Bridge 11,934 → 5,964).
- **Downloads:** use the generation's full `content_url` (with its `response-content-disposition` query) or the full media URL; a shortened URL returns 403 or an HTML error page.
- **A pause inside a sentence:** re-record the line with the pause spoken (e.g. "3:04 a.m. … And then ice"), about 0.7 s; an inserted silent gap sounds like a cut.
- **Numbers with suffixes in `numbers.json`:** the regex splits "1960s" into "1960" + "s", so map "1960" to "nineteen sixtie"; "25th" maps as its own key.
- **Narration drift:** ElevenLabs delivery can step up 3–4 dB between sentences. Level the voiceover over a 7-second window toward its median (`vo-level.json`, -3 to +2 dB); 12 s was too slow.

## 6. Storyboard and timeline

- Write `narration/<video>/shots.json`:
  - Chapters, then one entry per shot.
  - `cue` is a sentence number or `S#:word`; `type` is 3D, 2D, Title card or End card; then `visual` and `text`.
  - `beat: true` marks an event inside the previous shot.
  - `pause_after` (seconds) adds a music-only gap. On a shot entry, that shot becomes the music-only one, so the sentence before it needs its own shot.
  - **Clearing short-shot flags:** a one-line title card under 2 s becomes a header on the next shot or a beat of the shot before (Titan: 13 flags cleared this way).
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
- **3D space scenes** (three.js via @remotion/three, `src/orbit/three/`): `IcosahedronGeometry` detail is a linear subdivision count in three r187 (about 22 for a smooth low-poly Earth). Draw debris and satellites as `Points` with `sizeAttenuation` off, a round dot texture and additive blending. For a close-up in orbit, use the local frame (east, up, north) and set the camera's `up`. When one camera move spans two shots, pass a frame offset (`f0`). Pick highlighted objects by position at that time, not by index. A trail pointing at the camera is invisible: send it across the frame.
- **Headlines:** show headline cards with the outlet name and date as text (no logos); put the links in the description.
- **Icons must read at a glance.** A rotating three-arc "storm" symbol looked like a fan; use a labeled card instead.
- **Don't leave an empty hole.** A see-through cutaway of an empty space reads as a blank pit; put something in it, and make the thing the narration names appear on its word.
- **Redesigns: mock-ups first.** For a diagram the owner calls plain, build 2–3 labeled options (OPTION A/B/C banners) as full-size stills (`--scale=1`), with start and end frames.

## 7a. Photoreal 3D hero shots (Blender)

**Approved by the owner on 2026-12-28** ("Approve the look") after a pilot of Titan shots 27–30. The reference for the look is Tivano's "The Deadly Rooms Under the World's Great Bridges" (YouTube `Id0A5zC_t90`): photoreal materials, soft lighting, shallow depth of field, labels standing in the scene. The owner's condition: **scripts, approvals and the rest of the workflow stay as they are**; only the animation changes. The approval covers 3D hero shots. Which shots of a video get this treatment is decided at the storyboard, with the owner.

**Whole videos (owner, by voice, 2026-12-28):** after the pod test showed a full pass costs about $3–4, the owner decided that **the next new video (video 18, a postmortem of the Blue Origin explosion of May 2026; topic chosen by the owner the same evening) is built entirely in this style**. Titan and the other finished videos, including video 17 (GPS Down), stay as they are. Plan for a whole video:

- **A few reusable sets carry the whole video,** as in the reference. Sized on Titan's 151 shots: a workshop (objects and cross-sections, about 38 shots), an investigator's desk (documents, quotes, forms, badges, calendars, stamps, maps as paper charts; about 63), a depth or scale diorama (about 19), an instrument bench (plots, counters, meters; about 12) and an outdoor set (about 12). Only the title card, the reminders, the comment card and the end screen stay 2D.
- **The script, voiceover and timing steps don't change.** At the storyboard, each shot's visual line names its set. Build the sets first and send a stills sheet of each for approval; then go chapter by chapter (stills, previs video, the owner's notes) and render the final on the pod only after the previs is approved.
- **Expect the build, not the render, to take the time:** estimated 4–6 sessions for the first whole video (not measured). Convincing water and small text on paper are the known hard parts, so a topic with hard-surface objects and little water suits the first one.
- **Each pod start needs the owner's yes,** or a standing approval for that video with a price and a total (video 18: "RTX 4090 pods up to $1.00 an hour, $10 total"). Log every pod's minutes and cost in `approvals.md`.

- **How it fits:** Remotion still assembles the video (captions, sound, 2D shots, timeline). Blender renders the photoreal shots to a clip, and the shot plays that clip with `OffthreadVideo` under the usual captions (`src/pilot/TitanPilot.tsx` is the example).
- **Scenes are built by script, never by hand.** Each sequence has a folder `blender/<video>_<name>/` with `build.py` (builds the whole scene and saves a `.blend` in `out/`) and `cues.json` (the word frames it animates to, exported from the video's `data.ts`). Frame numbers are the video's own, minus `cues.first`, so a move lands on its word exactly as in Remotion.
- **Shared parts:** `blender/lib/e2f.py` (Cycles settings, lathe/box/prism/text meshes, procedural carbon, metal, paint, concrete and glass materials, lights, the orbit camera rig, pop-in helpers) and `blender/render.py` (frames or a range, scale, samples, CPU or GPU; skips frames that exist).
- **Commands (desktop, Git Bash):**
  - `B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"`
  - Build: `"$B" -b --factory-startup -P blender/<seq>/build.py -- out/<seq>/<seq>.blend`
  - Stills: `"$B" -b out/<seq>/<seq>.blend -P blender/render.py -- --out out/<seq>/stills --frames 20,120,300 --scale 50 --samples 16 --overwrite`
- **Work in this order:** (1) stills at half size, tiled into one sheet, until the look is right (about 3–6 s each on the desktop); (2) stills at every animation key moment, because a wrong pose only shows there; (3) **the previs video, rendered small on a GPU pod and approved by the owner** (next bullet); (4) the full range at full size on a GPU pod; (5) flicker-check on the assembled clip. The only jumps should be cuts.
- **Previs before any pod render (owner's request, by voice, 2026-12-28):** the owner wants to see and look over what the video will look like before time is spent on a rented GPU. The previs is the real scene rendered small and assembled in Remotion with the narration and captions, so it shows the true cameras, timing, lighting and materials, only softer.
  - **Where the previs renders: on a rented GPU pod, not the desktop** (owner, by voice, 2026-12-29: "I like the suggestion of doing the previs on the rented GPU as well. That's a huge time savings, and the cost is only a buck or two. That's a no brainer. Let's do that."). The set stills are approved on the desktop first, so the look is settled before any pod time. On the pod: `SCALE=25 SAMPLES=8 THRESHOLD=0.1 bash blender/cloud/pod_video.sh <video> run`; a scaled run keeps its own work folder (`work/<video>-s25`), so a later full-size run never picks up previs frames. A pod start still needs the owner's yes or a standing approval for that video (above). Estimate for a whole 12-minute video: about an hour and $1–2. **Not measured yet:** on the first use, `bench` one range per set first and put the s/frame in §10a; the `SCALE` option was added with this rule and has not run on a pod. Why: video 18's previs took about 29 hours of desktop computer time over 72 runs (re-renders after the owner's notes, and several chapters at once, which drops the desktop to 4–12 s/frame) and tied up the desktop. If no pod can be had, render on the desktop one chapter at a time (0.5–0.66 s/frame alone; a clean pass of a 12-minute video is about 4 hours).
  - Desktop command (single test frames, and the fallback): `"$B" -b out/<seq>/<seq>.blend -P blender/render.py -- --out out/<seq>/previs --range <a-b> --scale 25 --samples 8 --threshold 0.1`, then encode the frames and play them in the video's composition (the Remotion side enlarges the clip).
  - Measured on the desktop (pilot scene): **0.5 s per frame**, so a 90-second chapter takes about 23 minutes and a 12-minute video about 3 hours. One step up (`--scale 33 --samples 12`) is 1.2 s per frame and a little sharper.
  - A gray "clay" pass (`--engine BLENDER_WORKBENCH --scale 50`, 0.2 s per frame) shows only layout, camera and timing: no lighting, colors or glows. Use it for a quick timing check, not as the previs the owner reviews.
  - **Send the previs as one full-length video (owner's choice, 2026-12-29; on video 18 it went chapter by chapter). Nothing is rendered at full size until the owner has approved the previs for those frames;** record the approval in `approvals.md`. Fixes after the previs are re-rendered as previs first.
- **Rendering:** the desktop has no graphics card, so Cycles runs on the CPU there: 5.0 s per half-size frame, 18.7 s per full-size frame. A RunPod RTX 4090 pod renders the same full-size frame in **0.61 s** (24 samples, OptiX) at $0.90 an hour: the 670-frame pilot took 6 min 52 s and cost $0.13 with setup.
- **Running a pod:** `blender/cloud/pod_render.sh <seq> <range>` does everything on the pod (installs Blender, builds, renders, encodes an mp4, logs times). Upload only the `blender/` folder (a few small files), and download the mp4 and logs. The SSH key is `~/.ssh/runpod_ed25519` on the desktop; its public half is saved in the owner's RunPod account. Connect with the "SSH over exposed TCP" line from the pod's Connect tab.
- **Pods spend the owner's money.** Before deploying, show the owner the exact pod and hourly price and wait for a yes. When the clip is downloaded, **Stop** the pod and then **Terminate** it (a running pod has no Terminate button), and check that the Pods page is empty. The owner signs in to RunPod themselves; never type their password or payment details.
  - **Starting pods from the command line (since 2026-12-30):** `.\scripts\runpod.ps1 check | pods | start <name> | ssh <id> | stop <id> | terminate <id>` (it runs `scripts/runpod.py`, which talks to RunPod's REST API). The owner made the API key and stored it themselves with `.\scripts\runpod.ps1 set-key`; it lives in `<home>\.runpod\api-key`, outside the project. Never print it, copy it or put it in a command line, and never create a key yourself. RunPod's own `runpodctl.exe` is unsigned and Smart App Control blocks it on the desktop; don't use it there. The helper only starts RTX 4090 pods, refuses a price above $1.00 an hour, allows at most four pods at once and tells each pod to stop itself after a few hours. It does not replace the owner's yes: a start still needs the owner's approval or a standing approval with money left under its cap. After the downloads, `terminate` every pod and check that `pods` prints "No pods."
  - **Several pods at once (owner, by voice, 2026-12-30):** "you can do multiple pods if it correspondingly cuts the time. For example, you can use two pods if it cuts the time in approximately half... or you can use three pods if it cuts the amount of time to a third", and then "allow up to four pods at once". Split the chapters so each pod has about the same number of frames. The price cap per pod and the total cap do not change.
- **Look rules learned on the pilot:**
  - Everything is procedural: no downloaded models or textures so far. Ask before adding an asset library.
  - Keep exposure moody: a dark floor (albedo about 0.03–0.09) and modest light power. The first pass clipped to white and looked like plastic.
  - Floor joints are straight saw cuts. Voronoi cracks read as giant tiles.
  - Carbon weave must be fine and low-contrast, or it reads as a checkerboard.
  - Labels are 3D text standing in the scene, in the top part of the frame (captions own the bottom), with the script's wording only. Small print works better as a physical object, such as the inspection tag on the Titan window, than as floating letters.
  - Parts enter from outside the frame. A part that appears in view is a one-frame pop, and flicker-check flags it.
  - Put out-of-focus set dressing behind the subject so the background isn't empty.
  - Fonts: Arial Bold on Windows and Liberation Sans Bold on the pod (same letter widths). The sensitivity rules in §12 apply as always.
- **Whole-video rules learned on video 18 (New Glenn):**
  - **Layout:** `blender/<video>/seq.py` (shots, cameras and labels from the timeline) and one `chNN.py` per chapter. `chNN.py -- <outdir> --scene <name>` builds one scene's `.blend`; `--list` prints the chapter's plan (scenes, frame ranges, cuts). Frames are numbered within the chapter.
  - **All indoor sets share one room look** (light walls, the same wood, the same lamp color). The owner read a dark model table as the rejected dark desk, although its sheet had been approved alone. Show the set sheets side by side.
  - **Memory on the desktop:** a Blender process with a large outdoor set held 7.7 GB. Run at most three at a time (31.5 GB).
  - **Mid-air words are thin, flat and self-lit** (`seq.labels`, style "crisp", the owner's choice on 2026-12-30 from full-size comparison stills: "Use A, crisp"). Video 18 was first rendered with raised cream letters lit by the scene's lamps, and the owner called that text "fuzzy, unclear, and hard to read": off the lens axis the letters' shaded sides showed and ran together. Crisp letters give off their own even light and are seen only by the camera, so they light nothing and are in no reflection. Bright warm white by default; a dark label material gives ink letters for a bright room, and any other color is kept as it is; `edge` gives a thin outline for bright or busy backgrounds (a pale sky needs it). The statement over the water in video 18 (lit letters with a soft bloom, shots 71-72) is the look the owner liked best and was left as it was. **Before a pod run, render one full-size still of every kind of label** (dark scene, bright room, sky); the quarter-size previs hides label problems. A label style changed after the full render costs a re-render of about half the video.
  - **Graphic marks in a photoreal scene** (a cross-out, a ring, an arrow) are flat and too dim to bloom (emission about 1.2), and never start at a lamp: one glowing red bar from a floodlight's head read as a laser. A cross-out is an X drawn in two strokes.
  - **Pod run for a whole video:** `blender/cloud/pod_video.sh <video> setup|bench|run` on the pod and `blender/cloud/fetch_pod.sh` on the desktop (it downloads each chapter clip when it is encoded and checks the frame count). Upload `blender/`, `public/<video>/timeline.json` and `voiceover.captions.json` as one tar and unpack it with `--no-same-owner`. Two pods can share one job list.
  - **Three renders per card:** on the launch-pad scenes a frame is mostly CPU work (one core) and the 4090 sits at about a third. `RENDERERS=3` runs three Blender processes on the one card (about 6 GB of its 24 GB each) and roughly triples the frames a minute for the same price; measured on video 18's label re-render (2026-12-30). Check with `nvidia-smi` that the card is near 100% and not out of memory.
  - **Re-rendering parts of many shots:** `ONLY_FILE=<list>` with lines `ch08 372 427` renders just those frame ranges and encodes each as `work/<video>/seg/<ch>_<a>_<b>.mp4`; download the segments (small) rather than the PNGs and splice them into the finished chapter clips with `scripts/splice-segments.py <video> <chNN> <segdir> <keep>` (one encode per chapter; it keeps the old clip and checks every joint). To restart a run on a pod, kill the old one by an exact pattern (`pkill -f '[p]od_video.sh <video> run'`, then `'[b]lender -b'`): a plain `pkill -f pod_video.sh` inside an ssh command kills its own shell, the old renders live on, and the card runs out of memory.
  - **Measured** (RTX 4090, 24 samples, 1080p): desk about 1 s/frame, model table 1–1.9, engine 1.3–2.8, launch pad 2.5–6.6 (up to 19.4 GB of the card's 24 GB). 22,449 frames: two pods, about 5.4 pod-hours, $4.77. The desktop CPU needs about 32 s for a full-size pad frame.
  - **RunPod's site:** the 4090 is often out of capacity for a few minutes; reload the deploy page and try again (don't subscribe to "Deploy when available", which could start a pod unattended). Type into the form's fields, and click the GPU card's body until the price panel shows the card. A notice can cover the Terminate button: dismiss it first.
  - **Small fixes after the full render:** change the script, show the owner full-size stills from the desktop, then render only those shots on a pod with `bench "chNN:<scene>:<a>-<b>"` (it keeps the PNGs). Download them with checksums and splice them into the chapter clip between its old frames (one encode at `-crf 10 -g 15`; check the frames outside the shot against the old clip). Replace whole shots, cut to cut, then render the full video again.
  - **Everything a scene reads travels with the scripts.** Pictures for photo prints, textures and any other input live under `blender/<video>/` and are committed; a scene never reads from `out/`, which is not uploaded to a pod. A missing input stops the build: no quiet stand-in. On video 18 the photo prints' pictures were in `out/`, the pod drew a blank gradient on every print, and five shots went into the approved video that way; the owner found it after release files were made.
  - **Compare the full-size clips with the approved previs before the full video is sent:** every shot, small and blurred, largest local difference first (`scripts/previs-compare.py <video>`: about a minute for the whole video). Look at the top of the list side by side. Comparing the full video with its own chapter clips only proves the assembly.
  - **Clips for Remotion:** the chapter clips are encoded with `-g 15`, which `OffthreadVideo` reads without the "No frame found at position" error (all-keyframe previs clips work too).
- **Faster and cheaper (owner asked for this by voice, 2026-12-29, and said to add these):** video 18 cost about $6.77 (pods $5.55, ElevenLabs $1.22), so the saving to look for is time.
  - **Previs on a pod** (above).
  - **Reuse the approved sets.** The desk, launch pad, engine workshop and model table of video 18 are built and approved (`ASSETS.md`). Write the storyboard for them first; build a new set only when the story needs one. Sets that are reused go to the owner as one combined stills sheet, dressed for the new video, not a round per set.
  - **A still camera where nothing moves.** For a shot with no moving parts and no need for parallax (a typed line in close-up, a print on the desk), render one frame and make the slow push-in in Remotion: one frame in place of a hundred or more. Mark these shots in the storyboard; if the move looks flat in the previs, render the shot as 3D after all.
  - **One previs video, one round of notes.** Send the previs as one full-length video with the narration and captions (480p fits the 30 MiB send limit). Re-send only the shots that changed, as short clips.
  - **Catch mistakes before the full render,** because each correction round costs a pod, a 16-minute full render, new Shorts and new release files (video 18 needed two): the full-size label stills, the inputs rule and the previs comparison above.
  - **On the desktop, one Blender render at a time.** Several at once dropped the previs from 0.66 to 4–12 s per frame.
  - **RunPod balance:** read it when the storyboard is approved and tell the owner if it is under twice the estimate for the video (video 18 used $5.55; the balance after it was $4.29). The owner adds funds themselves.
- **Fastest way so far, measured on the Titan remake (video 15, 2026-12-30; scripts in `blender/titan/`):**
  - **Stills on a pod from the first set on.** Build the `.blend` on the desktop and render the still on the pod (`podrender.sh`; `previs.sh --stills` uses it when `out/<video>/r3d/pod.env` exists): about 2 s at full size against 3–5 min on the desktop CPU. One pod serves all the helpers; `slot.sh` keeps the desktop's Blender builds within memory.
  - **Test every new pod and look at the frames.** One card returned frames with noise blocks and black areas and called the jobs done ("Illegal address in CUDA queue" in the log). Terminate such a pod and start another.
  - **Previs queue** (`podprevis.sh chNN ...`, `--redo`, `--status`, `--fetch`): chapters render at quarter size as their scripts pass the stills check. 21,510 frames in 37 min on one pod with `RENDERERS=3`.
  - **Before the full-size run, one full-size frame of every shot** (`podfinal.sh 1 stills <list>`: `ONLY_FILE` with one line per shot, about 78% through it; 152 frames in 3 min). It tests the pod, builds every scene and shows every label at full size. Tile them nine to a sheet and look at all of them. A tiny label on a sheet can be the frame landing on a label change: compare with the previs before calling it a fault.
  - **Full size on four pods** (`podfinal.sh N setup|run|status|fetch`): split the chapters by estimated time (frames × the s/frame of the check frames), not by frame count. 21,474 frames in 42 min for $2.78. Terminate each pod as soon as its clips are down and counted; keep one until `clipcheck.sh final` has passed.
  - **Helper models (owner, 2026-12-30):** Opus for look-defining sets and showpiece chapters, Sonnet for pattern-following ones (paper props, desk chapters); not Fable by default. Give each helper its own scratch folder under `out/`.
  - **The showpiece object gets its own full-size stills and its own yes before the previs.** The Titanic went back twice ("elaborate", then "recognizable").
  - **Remaking a finished video:** the words and timing stay, but the owner hears them again at the previs and may want changes. Ask at the plan whether any wording or pause should change, and check every `pause_after` and `hold_after` cut against the file the video plays (§5).
  - **Second remake, Solar Superstorm (video 16, 2026-12-31; scripts in `blender/solarstorm/`): 5 h 45 min, pods $7.66.** What it adds to the list above:
    - **Chapter scripts are the long pole** (111 min against Titan's 39). Give no builder more than about 12 shots: split a long chapter between two builders by shot range. Start a chapter builder as soon as its sets have their function names fixed, not when their stills pass. Tell each builder to report at 30 minutes with what is left.
    - **Word sizes in the brief as a height on screen.** A capital letter is 0.516 of Blender's letter size; too-small mid-air labels were the commonest fault in chapter stills. One scratch folder per builder.
    - **Use the previs wait:** render the one-frame-per-shot check and a rate test (about 300 consecutive frames of four or five heavy shots) while the owner watches the previs, then terminate the pod. The sustained rate is about 0.8 of the single-frame time; quote the full-size cost from it before the run.
    - **Don't keep a pod idle.** A stills pod kept 197 min cost $2.92. Terminate it when the last set still is in, and start a fresh one for the previs when the first chapter script is ready (start to first frame is about 2 min).
    - **Heavy frames double the full-size cost** (0.92 s a frame per pod against Titan's 0.46; $4.43 against $2.78): volumes (the Sun, 7.3 s a frame), a night town with many lamps (5.6), the Earth with clouds and night lights (4.2). Find them in the check frames and cut their cost before the run, or budget for them. When one pod finishes well ahead, move a waiting chapter to it.
    - **Ask for one go-ahead through to the release files** when the owner approves the previs changes; the finished video and Shorts then wait for a look instead of stopping the work twice.
    - **Files for the owner's phone stay under 30 MiB** (a 360p two-pass copy of an 11-minute previs is 27 MiB).
    - **`zfight-check` is for locked-off shots.** Under a moving camera fine texture scores as flipping pixels; compare consecutive full-size frames instead.
  - **Third remake, GPS Down (video 17, 2026-12-31; scripts in `blender/gpsdown/`): 6 h 38 min for 14:04 and 189 shots, pods $6.78.** What it adds:
    - **Script a chapter in parts** (`chNN_a.py`, `_b`, `_c`; `seq.parts_main(N)`; a missing part renders as a gray placeholder): no builder over about 12 shots, and the long chapters finish with the short ones. Give each part its own plan file.
    - **Build the check stills on the pod, not the desktop.** Upload the script and build the scene there; five or six slots. Twenty set builders otherwise queue for an hour behind three GPU slots and 50 MB uploads. Test the pod through a private address file before publishing `pod.env` to the builders.
    - **Fix the on-screen word system in the brief before any builder starts** (`blender/gpsdown/hud.py` is the model): capital height on screen (4.5% of the frame), tag colors from a swatch test under AgX on black, on sky and on a bright desk, when the day bar shows, numbers that lead their line. A changed default in the shared module needs a search for hand-copied values in the chapter scripts.
    - **Look at every animated title at its end state at full size** before the run: the one-frame-per-shot pass at a fixed point in the shot misses a title that grows late.
    - **Ask for the go-ahead through release in the message that carries the previs.**
    - **A chapter that stops short with "SEGMENT MISSING FRAMES"** (a graphics-card error in one scene): run the chapter again on the same pod; only the missing frames render.
    - **Use fonts that ship with Blender;** the pod has no Windows fonts.
  - **Fourth remake, 737 MAX (2027-01-01; scripts in `blender/max737/`): 5 h 17 min of work for 12:24 and 149 shots, pods $9.26 ($3.56 of it a pod that idled overnight).** What it adds:
    - **Every pod gets the shortest timer that covers its job** (`runpod.ps1 start NAME --hours N`). The app closed 34 minutes into the session (a Store update) and the stills pod ran idle until its 4-hour timer stopped it. Nothing in a session can stop a pod once the session is gone.
    - **Show the owner the showpiece object first** (here the airliner: stills six minutes after the builders started) and ask for the go-ahead through release with it if they are leaving. When the owner is away at the previs gate, do the gate's checks yourself and list in the log what you would have asked.
    - **Wait on the render script's `.done` files, never on `pgrep -f` over ssh** (the pattern matches the ssh command that carries it). `out/max737/r3d/waitdone.sh` is the model.
    - **`pod_video.sh` interleaves its chapters:** check a chapter's frame folder at the moment you move it to another pod, and never give one chapter to two pods.
    - **If RunPod has no free 4090, retry every 30 seconds** (it took seven minutes); start the full-size pods while the last gate checks run.
    - **A Short's span stops before a music-only card** (`shortSpan` in `src/max737/Shorts.tsx`).
  - **RunPod's billing page** counts its number up for a few seconds after loading: read the balance only when it has settled.
- **Model use, measured on video 18 (not decided by the owner):** the helper agents that built the sets, chapters and previs used about five sixths of the video's model usage, all on Fable 5.2; the main session used the rest. At list prices the same work comes to about $750–950 on Fable, about a third less with the helpers on Opus 5.6, and nearly 60% less with them on Sonnet 5.6. Whether a cheaper helper builds a chapter as well is untested. Proposed test for video 19: build the first chapter with an Opus 5.6 helper and compare its stills with video 18's; ask the owner before changing the model for the rest. Whatever the model, a helper starts long renders in the background and stops until it is notified, not in a waiting loop.
- **Not decided yet:** buying a graphics card for the desktop. An RTX 5060 was estimated (not measured) at 2–3 s per frame, and Dell allows at most a 165 W card and only with the 360 W power supply.

## 8. Sound

- **Music:**
  - Kevin MacLeod, "Echoes of Time v2" (incompetech.com), CC BY 4.0.
  - Levels (`musicVolume` in `VasaVideo.tsx`): 0.22 under narration, up to 0.5 for the title card, then 0.12, with a 45-frame fade at the end.
  - **Looping:** the track ends with 8.5 s of silence (276.6–285.15 s). Loop it at 276.4 s (`MUSIC_FRAMES` in `GridVideo.tsx`), not at the file length, or every loop boundary leaves a music gap. The Gimli video still loops at 285.1 s.
  - A second track was offered but never chosen. Scott Buckley (also CC BY 4.0) fits the style.
- **Sound effects (ask first):**
  - Tool: `mcp__Elevenlabs_MCP__creative_generate_in_flow` with `node_type: "sfx"`, `model_id: "eleven_text_to_sound_v3"`, `generations_count: 1`. About 8 credits each (737 MAX, Dec 2026; earlier quotes said 17).
  - Prompt style: "…, no music, no voices, about 5 seconds".
  - Level each file with ffmpeg `loudnorm=I=-19..-25:TP=-2`, so beds sit about 10 dB under the narration.
- **SFX cue list:**
  - One array of `{name, file, from, dur, vol, fadeIn, fadeOut, loop?}` in `VasaVideo.tsx`, rendered as `<Sequence>` + `<Audio>` with a volume envelope.
  - Place each sound by word cue (`cueFrame(...)`) or by shot (`sh(n).from`).
  - Vasa used: harbor ambience, storm, wax-seal stamp, shipyard, frost, ballast stones, running crew, hull creak, drawer, water gushing, sinking, ink stamp (three times), underwater loop, winch, breaking the surface.
- **Final loudness:** about -14 LUFS, true peak no higher than -1 dBFS. Full renders come out off target (Vasa +0.4 dBFS peak; Gimli -16.9 LUFS), so always finish with `scripts/finish-audio.sh out/<video>-full.mp4`: it adds the gain to reach -14 LUFS and limits peaks at 4x oversampling (a plain 48 kHz limiter let peaks through to +0.9 dBFS).
- **Flicker check on a full render:** `flicker-check.py` streams frames, so it works on the whole video; every hit should be at a shot start or beat in `timeline.json`.
- **Reuse sounds first:** most effects already exist in `public/*/sfx` (see `ASSETS.md`); Surfside reused 22 of 24.
- **Known-bad file:** `stamp.mp3` is a single 10 ms spike that sounds like a digital click. Stamps use **`ink-stamp`** (the hit is 14 frames into the file), placed in a narration pause, not on a word.
- **No droning beds** (a looping projector hum) that don't add to the story. A short effect is fine. No crash, collapse, explosion or alarm sounds at a deadly accident.
- **Music swells:** the track varies by up to 10 dB inside itself. Level music from a per-second ebur128 profile (`music-loudness.json`; pull down to about -17 LUFS, at most -8 dB, never boost), as in `SurfsideVideo.tsx`.
- **Finding a sound glitch:** render narration, effects and music separately (`--codec=wav`, the other layers muted) and inspect each; the fault may be in the asset itself.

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
- **Public-domain U.S. government photos** (Coast Guard, Army Corps of Engineers, NTSB, NASA) are the safest choice for modern American subjects.
- **Prefer daylight shots:** a night photo was too dark on screen.
- **Hold each photo at least ~3 s;** if the shot ends sooner, carry the photo across the cut.
- **Disaster photos:** with the owner's OK, a wide aftermath view with no identifiable victims or rescuers works as a framed print over a dimmed 2D map after the event. Rescue photos stay out.

## 10. Building, rendering and QA

- **Studio:** `npm run dev` (port 3000).
- **Typecheck:** `npx tsc --noEmit -p .`
- **Stills:** batch them with `node scripts/stills.mjs <outDir> <Comp>:<frame> ...` (one bundle, one browser, ≈ 2.4 s per still on the desktop). A single `npx remotion still <Comp> <out.png> --frame=N --gl=angle --scale=0.5 --log=error` re-bundles every time (≈ 13 s each): use it only for one-off frames.
  - Run stills **one at a time** (never two stills jobs at once).
  - Look at them before rendering: put a few frames in a grid with PIL.
  - Check label overlaps, text clipping, and objects hidden by props or the camera.
- **Concurrency:** `--concurrency=12` on the desktop, `--concurrency=4` in the cloud; on the laptop, measure first (§10a).
- **Chapter render:** `npx remotion render <Comp> out/<video>-chapterN.mp4 --frames=A-B --gl=angle --log=error --concurrency=<n>`. A 2,600-frame chapter takes about 70 s on the desktop, 8–10 min in the cloud.
- **Full render:** `npx remotion render <Comp> out/<video>-full.mp4 --gl=angle --log=error --concurrency=<n>`.
  - Expect about 40 fps on the desktop (Molasses: 17,087 frames in 7 min) and about 5–12 fps in the cloud (Vasa: 15,074 frames in about 52 min).
  - Run it in the background with a long timeout.
  - Estimate progress from the size of `/tmp/react-motion-render*/pre-encode.mp4` at about 12.7 KB per frame.
- **Audio-only fixes:** render with `--codec=wav`, then remux with ffmpeg `-map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k`.
- **Flicker check after every render:** `python3 scripts/flicker-check.py out/<clip>.mp4 <first_frame>`. Hits should be shot cuts only.
- **Before sending the full video:**
  - Check the frame count and duration with ffprobe.
  - Decode it end to end (`ffmpeg -v error -i … -f null -`).
  - Run `scripts/finish-audio.sh`.
- **Remotion downloads:** CLI commands that download need `NODE_USE_ENV_PROXY=1`. Rendering uses the preinstalled headless Chrome (set in `remotion.config.ts`).
- **One render at a time.** Two `remotion render` jobs at once crash the rspack cache ("Transaction already in progress"). Same for stills.
- **Render times:** see the table in §10a. A 10-minute video takes about 7–9 min on the desktop and 26–60 min in the cloud, plus audio and QA.
- **Full-render QA, every time:**
  - `flicker-check.py`: match every hit against the cuts and beats in `timeline.json`; inspect any hit that isn't on one.
  - `zfight-check.py out/<video>.mp4 <shot start frames> --heat <dir>`: shimmer on flat 3D surfaces, which the flicker check can't see. Test the worst shots on a 96-frame render (`--frames=a-b`) before re-rendering everything.
  - Sweep sheets every 4 s (`ffmpeg -vf "fps=1/4,scale=384:-1,tile=5x6"`) and look at all of them; also spot-check every photo and title card at its own time (short holds fall between samples).
  - Loudness: short-term loudness around each chapter change; flag any step over 1.5 dB.
- **Audio-only fixes:** `npx remotion render <Comp> out/audio.wav --codec=wav` (about 6 minutes), then mux with `-c:v copy`. Re-cut the Shorts after any audio change (they take their audio from the full video).
- **Shorts spans without bundling the video:** compute them with `npx -y tsx` on a script that imports only `data.ts`. Run ffmpeg with `-nostdin`, and every other command (`finish-audio.sh`, `npx remotion`) with `</dev/null`, inside `while read` loops.
- **Comparing two videos frame by frame:** read each with an accurate `-ss` seek and compare the frames in numpy. ffmpeg's `select` on two inputs with `psnr` pairs frames wrongly and reports mismatches that aren't there (video 18). zfight-check scores are not usable on fast camera moves: look at the heat maps for a fixed patch on a flat surface.
- **Waiting:** foreground `sleep` is blocked; use background commands with `until` loops and a long `timeout`.

## 10a. Where each step runs, and the fastest way to run it

A Claude session runs every step on the machine it was started on: a cloud session can't use the desktop's CPU, and a desktop session can't use the cloud's. So "where it runs" is decided by **which session does the step**, and the hand-off between them is git (commit and push, then `git pull` on the other side; `public/*/voiceover.wav` is remade from the `.mp3`, see `WINDOWS-SETUP.md`).

**At the start of every session, check the machine** (`hostname`, and the core count: `nproc` in Git Bash or Linux). `Mitich_Home` with 20 cores is the desktop; another Windows name is the laptop; Linux is a cloud session. Say which one it is when the session starts.

**Where each step goes:**

| Step | Best place | Fastest method | Measured |
|---|---|---|---|
| Research, script, fact check | Anywhere (the cloud is fine, and works while the desktop is off) | Read the primary report first (§4) | — |
| Voiceover | Anywhere: ElevenLabs does the work | ElevenLabs MCP, one flow, all parts at once | parts arrive in seconds |
| Transcription and alignment | Anywhere: the cloud is about as fast | whisperX medium (`transcribe.sh`; on the desktop through `scripts/nosk-run.py`, `transcribe.ps1`) | desktop: 9.5 min of voice in 4.9 min (≈ 1.9× realtime); AI race 11.2 min in 4.5 min (2.5×). Cloud (4 cores): Titan 11.4 min in 6.1 min (1.85×) |
| Storyboard and timeline | Anywhere | `storyboard.py` | seconds |
| 3D/2D build | Desktop | Batch stills after each chapter (`stills.mjs`) | ≈ 2.4 s per still (Key Bridge: 3.6 s) |
| Photoreal 3D shots (Blender, §7a) | Stills: desktop. Previs (quarter size) and full-size frames: **RunPod RTX 4090 pod** (full size only after the previs is approved; ask the owner first) | `blender/render.py`; `blender/cloud/pod_render.sh` (one clip) or `pod_video.sh` (a whole video) on the pod | desktop CPU: previs (quarter size, 8 samples) 0.5 s/frame, 5.0 s/frame at half size, 18.7 s at full size; RTX 4090 pod: 0.61 s/frame at full size ($0.90/hr; 670 frames in 6 min 52 s for $0.13). Video 18 (whole video): previs 0.66 s/frame for a chapter alone, 4–12 s with several at once; pod at full size: desk ≈ 1 s/frame, table 1–1.9, engine 1.3–2.8, launch pad 2.5–6.6; 22,449 frames on two pods for $4.77; a full-size pad frame on the desktop CPU ≈ 32 s. Video 15 remake: a full-size still on a pod ≈ 2 s; previs 21,510 frames in 37 min on one pod; full size 21,474 frames on four pods in 42 min for $2.78 (0.44–0.49 s/frame per pod, three render jobs a card) |
| Chapter and full renders | **Desktop** | `--concurrency=12`, one job at a time | 36–41 fps; 737 MAX and Titan (light toon 3D, mostly 2D) 50–52 fps; heavy 3D (AI race track and region) 26 fps; ten 1080p Blender clips through `OffthreadVideo` (video 18) 24 fps, thirteen (video 15 remake) 21 fps (cloud: 4.8–11.5 fps) |
| Fixes after review | Desktop | Re-render only the changed `--frames` range; audio-only changes as `--codec=wav` + mux | wav for a whole video: 3 min 49 s (cloud: 5–6 min) |
| QA scripts | Where the render is | flicker-check and zfight-check on the render; zfight test on 96 frames before a full re-render | 19 heat maps in ≈ 40 s |
| Audio finishing | Where the render is | `finish-audio.sh` (Git Bash on Windows) | seconds |
| Shorts | Desktop | Render all clips in one session; sound from the finished video | 20–28 fps (3D: 11–18); 5 Key Bridge Shorts in 4.5 min; 5 Titan Shorts (mostly 2D) in 22–33 s each; 10 Shorts with audio and finishing in 9.7 min; 5 Shorts over Blender clips (video 15 remake) with audio and finishing in 5.5 min |
| Release files | Desktop | Copy the full video, `description.txt` and Shorts into the release folder (§11), then mirror it to the Google Drive folder; the owner uploads by hand (2026-12-17) | 961 MB for 12 videos in about a minute |

**The rule:** thinking steps (research, script, voiceover, storyboard, description, upload) run wherever the session is. **Render steps (stills, every render, the QA on a render) run on the desktop.** whisperX is the exception: the cloud runs it at about the desktop's rate (Titan: 1.85× realtime), so a cloud session transcribes, realigns and writes the storyboard with real times, and the desktop has nothing to re-time. When a cloud session reaches the build (storyboard approved), it commits and pushes, writes `narration/<video>/build-plan.md` for the hand-off, and tells the owner to start a desktop session. It keeps going in the cloud only if the owner says the desktop is off or busy. Then it plans for about 5 fps: tell the owner the expected time first (frames ÷ 5).

**The laptop (8 cores):** no timing yet; the owner asked for a benchmark the next time a session runs on it. Plug it in and close other apps, then run (about 10–20 min):

```
node scripts/timed.mjs molasses benchmark -- npx remotion benchmark Molasses --frames=0-899 --concurrencies=2,4,6,8 --runs=1 --gl=angle --log=error
node scripts/timed.mjs molasses chapter-render -- npx remotion render Molasses out/bench-laptop.mp4 --frames=0-899 --gl=angle --log=error --concurrency=<best from the benchmark>
```

The second line gives the fps in `narration/molasses/timings.csv`. For a like-for-like desktop number, run the same two lines on the desktop with concurrencies `8,12,16` when no other render is running. Then add a laptop row to the table (best concurrency and fps) and decide what the laptop does: renders, if it reaches about 15 fps or more; thinking steps only, if it's nearer the cloud's 5. Until then, use it for thinking steps only.

**Measure every slow step.** Run it through the timer, which works out the machine and the rate and appends a line to `narration/<video>/timings.csv`:

```
node scripts/timed.mjs <video> full-render -- npx remotion render <Comp> out/<video>-full.mp4 --gl=angle --log=error --concurrency=12
node scripts/timed.mjs <video> stills -- node scripts/stills.mjs out/<video>/stills <Comp>:120 <Comp>:480
node scripts/timed.mjs <video> transcribe -- powershell -File transcribe.ps1 public/<video>/voiceover.wav --model medium
```

Steps: `transcribe`, `stills`, `chapter-render`, `full-render`, `audio-render`, `shorts`, `qa`, `finish-audio`, `upload`. When a video wraps (§15), compare its `timings.csv` with the table above and update the table if a rate moved by more than about 20%, or if a faster method turned up.

## 11. Publishing

- **Titles:** the owner wants it unmistakable that a ship (or the thing) failed, how long it took to build, how fast it failed, and that it was a blunder. Chosen formula: **"[Who] Spent Years Building [a Thing]. It [Failed] in [Time]."** Alternatives: "Years to Build, 20 Minutes to Sink: The [X] Disaster". Avoid profanity in titles and thumbnails: it limits ads.
- **Description:**
  - Template: `narration/vasa/youtube-description.md`.
  - Contents: a hook paragraph, the chapters (from the storyboard), sources and further reading, photo credits with timestamps and license links, the music credit in Kevin MacLeod's exact format, "All other visuals are original 3D animation", and three hashtags.
  - **Chapter titles** (owner, 2026-12-16): viewers see them in the progress bar and in search ("key moments"), so each one names what happens there, never a production label.
    - **0:00:** name the opening moment, e.g. "Boston, 1919: a wave of molasses", "37 seconds after liftoff". Not "Hook".
    - **The intro line** ("I'm an engineer… let's do one"): fold it into the 0:00 chapter. If it gets its own chapter, name the promise ("An engineer's post-mortem"), not "What we're doing".
    - **The outro** (like and subscribe, memorial line): no chapter of its own; let the last real chapter run to the end. If it carries real content, name that.
    - YouTube's rules: the first chapter at 0:00, at least three chapters, each at least 10 s.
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

### Publishing to the channel (owner's rules)

- **Release strategy (owner, 2026-12-17):** the owner uploads and schedules every release by hand. **YouTube: full videos only. No Shorts on YouTube.** Shorts are made for the other platforms (Instagram, TikTok, LinkedIn and so on) as promotions of the full YouTube video. Our job ends with the files on the desktop: the finished full MP4 (after `finish-audio.sh`), `description.txt` (title, description, tags) and the approved vertical Shorts. Don't upload, draft or publish through vidIQ unless the owner asks for that item. The vidIQ notes below are kept for reference only.
- **Release folder (desktop):** `C:\Users\goran\Videos\Engineered to Fail\<NN> <Name>\` (`<NN>` is the release number, which the owner can change: since 2026-12-30 New Glenn, production 18, is `14 New Glenn` and the 737 MAX, production 14, is `18 737 MAX`; keep the desktop and Google Drive names the same before mirroring): `<Name> - full video.mp4`, `description.txt`, and `shorts\` with numbered Shorts named by title plus `captions.txt` (title and the full video's YouTube link for each). `README.md` at the top lists every video and what's missing. Copies only; the originals stay in `out/`. **Then mirror it to Google Drive** (owner, 2026-12-20): `robocopy "C:\Users\goran\Videos\Engineered to Fail" "G:\My Drive\Engineered To Fail Youtube Channel" /E /XD .tmp.driveupload` (add files, never `/MIR` or `/PURGE`; `/XD` skips Google Drive's own temporary upload folder, which shows up in the source while files are uploading and was copied along as junk until video 18). Google Drive for desktop syncs `G:` to the owner's Drive, so the files reach the Drive website on their own while the desktop is on.

- **Never make anything public without the owner's approval.** Every upload (videos, Shorts, anything) goes up as **private** first. Switch it to public, unlisted or scheduled only after the owner says so for that item.
- Uploads go through the vidIQ connector, which is linked to the Engineered to Fail channel (@engineeredtofailucs): `vidiq_video_upload` (localFile) → `vidiq_social_post_draft_create` (YouTube, `privacyStatus: "private"`) → show the draft → `vidiq_social_post_publish` only after the owner says "post it". Record the YouTube video ID in `narration/<video>/youtube-upload.json`.
- **Tags (owner's rule, Dec 2026):** every upload, long videos and Shorts alike, carries the tag **"Engineered to Fail"**, spelled exactly like that (15 early videos had "Engineered to Fall" and had to be fixed). Add 15–25 topic tags taken from what the narration actually covers. YouTube allows at most 500 characters of tags in total, so check the total before uploading. Don't tag a long video "shorts", and give every Short a real title, never a placeholder like "Gimli Short 1".
- **Thumbnails:** from video 6 on, the owner makes thumbnails elsewhere. Don't generate or lay out thumbnails unless asked.
- **Proofs for the phone:** a file over 30 MB is only visible in the desktop app. Send a 480p copy for proofing (`ffmpeg -vf scale=854:480 -b:v 255k -maxrate 400k -b:a 64k`; about 28 MB for 11:40) and name the full file's path.
- **Shorts:** cut from the finished video at sentence boundaries, **vertical only** (1080×1920; the owner doesn't use horizontal versions), and send them for review before any upload.
- **3D scenes in a vertical Short:** wrap the 1920×1080 video in `<CanvasSize.Provider value={{ width: 1920, height: 1080 }}>` (from `src/gimli/three/World.tsx`). Without it the 3D canvas takes the composition's 1080×1920 size and the right part of the picture stays blank.
- **Shorts audio:** after rendering a Short, replace its soundtrack with the same span of the finished full video (ffmpeg `-map 0:v -map 1:a`, `-c:v copy`, `afade` in 0.3 s and out 0.8 s). Rendered inside a Sequence shifted by minutes, the voiceover went missing from some clips. Check each Short's mean loudness (`volumedetect`): they should all be within a few dB. **No full render on this machine?** Render just the clip's span of the full video's audio: `npx remotion render <Video> out/social/audio/<Clip>.wav --codec=wav --frames=<start>-<end-1>` (a few seconds), then `scripts/clip-audio-from-master.sh <raw> <that.wav> 0 <end-start> <out>`. Used for the 11 social clips (Dec 2026): about 30 minutes for all 11 on the desktop.
- **vidIQ uploads from the cloud:** `vidiq_video_upload` (localFile) returns the resumable POST/PUT; run it yourself (six files in under two minutes). Then `vidiq_social_post_draft_create` (YouTube, private, `categoryId 28`) → `vidiq_social_post_publish` → `vidiq_social_post_status`. Leave the release time empty; the owner schedules it in YouTube Studio.
- **Record every ID** in `narration/<video>/youtube-upload.json` **and** `CHANNEL-LOG.md`.
- **Upload the right version (molasses, Dec 2026):** two sessions built the molasses video at once. One sent its Dec 11 draft after the other had made all of the owner's Dec 12 fixes, so the older video was released. Before `vidiq_video_upload` or `vidiq_social_post_publish`, compare the render's time with `git log -1 -- src/<video> public/<video>` and the latest note in `approvals.md`; if the render is older, re-render first. Record which composition and commit the file came from in `youtube-upload.json`.
- **Keep the final file on the desktop:** the owner may want to upload by hand. A video rendered in the cloud isn't on the desktop; re-render it there (`out/<video>-final/`, plus a paste-ready `description.txt`) and run `finish-audio.sh`.
- **Description limit:** 5,000 bytes, counted in UTF-8 (en dashes and middle dots count 2–3 each). vidIQ refuses the draft above it; check with `wc -c` before drafting.
- **vidIQ gotchas:** after a local upload, call `vidiq_video_upload` with the `uploadId` until it says ready before `vidiq_social_post_draft_create` (otherwise "video has not finished rendering"). `vidiq_social_post_draft_update` with partial settings emptied the destinations list; always resend the full YouTube destination.
- **Titles (owner's notes):** make clear what kind of place or thing it was and that an engineering error caused it. Brainstorm grouped title lists, give picks, and let the owner choose. Thumbnail prompts: words like "struck" can trip the content filter; describe the result instead.

## 12. Disasters with deaths: sensitivity rules

- Humor only about the engineering, the rules and the paperwork; never the victims, the crew or the moment of the disaster.
- No victims on screen. The failure itself is a diagram or line drawing; people appear only as faceless silhouettes or parked vehicles, and only before the event. Rescue is seen from outside, if at all.
- Labels never claim more than the sources say (no invented dates or numbers); paraphrased defenses are marked "paraphrased".
- Names of the dead only where the owner agrees (usually the description's memorial line or the end card). If reliable sources don't name everyone, or a family asked for privacy, use a memorial line without names (Key Bridge).
- Nobody blamed by name beyond what the official report says; open legal cases only as "still in court".
- No crash, collapse or alarm sound effects at the event.
- Write the video's own rules in its script header and its `approvals.md`.

## 13. Visual pitfalls (check stills for these)

- **2D draw order (video 17):** in an SVG shot, whatever reaches into or over another object (a robot arm into a bin, a hand onto a desk) is drawn after it. Drawn before, it passes behind, and a single still can still look fine. Check the frame where the two overlap.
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
- **3D surfaces never share a plane:** keep hidden parts at least 0.3 units below the surface they sit under, and ground layers (lots, snow, streets) about 0.2 m apart; layers 0.01–0.02 m apart shimmer at a distance.
- **Objects inside cutaways stay inside their walls** (seats in a capsule, columns in a garage); check their extents in every shot that reuses the part.
- **Camera moves near geometry:** a straight path into an enclosed space can cross walls; end the move outside, or flicker-check that range.
- **3D flips** (`rotateY`) past 90° show a mirrored back face: use `backfaceVisibility: "hidden"` and hide the element before it turns edge-on. The flicker check misses this; look at stills of every flip.
- **Cue gotcha:** hyphenated words are single caption tokens (cue `S93:walkway#2`, not `second`).
- **Pause cuts clip words:** whisperX can end a word early (AI race: "ninety-one" ended 0.65 s after its timestamp), so a voiceover split at a music pause cut it off. Listen to the last word before every pause; extend the cut with a per-cut tail (`CUT_TAIL` in `src/airace/AiRaceVideo.tsx`) and start any reminder clip after it.
- **Exponents:** Unicode superscripts (10²⁵) are missing from our fonts and showed as "10²" plus a stray 5. Use `<sup>` in JSX (see Ch6 in `src/airace/shots`).
- **Lists under header boxes:** checklist rows started under the top box (AI race 1:36). Check the first row clears any header in the stills.
- **Decals on curved 3D bodies** (windshields, stripes, logos-free liveries): build them in the body's own surface coordinates and lift them along the normal; never offset them in world space (the 737 MAX windshield floated past the nose outline). Clip livery bands to the outline of the surface they sit on. Check a full-size close-up of the nose, tail and engines in every shot that shows the vehicle.
- **Stacked boxes never share a width** (solar storm, owner's catch): a cab on a chassis of the same width has coplanar side faces where they overlap, and they strobe. Make the lower box narrower and don't let the upper one sink into it. zfight-check can score this as normal motion when other things move in the shot, so look at a close crop of every vehicle.
- **Side-view engines are not ellipses:** draw a nacelle (rounded lip, straight barrel, taper, exhaust cone), and keep engines tucked under the wing, allowing for dihedral.

## 14. Checklist

The step-by-step list lives in **`VIDEO-CHECKLIST.md`**. Copy it to `narration/<video>/checklist.md` at the start of each video and tick each step as it's done.

## 15. Keeping these notes

- **At each milestone** (script approved, voiceover, storyboard, uploaded, released): update `CHANNEL-LOG.md` and the video's `approvals.md` and `checklist.md`.
- **When a video wraps** (after upload), as a fixed step:
  1. Add a "Lessons from video N" section to `PLAYBOOK-HISTORY.md`.
  2. Fold each new rule into its topic in this playbook (not at the end); add it to "Rules at a glance" if forgetting it cost a redo.
  3. Add any new reusable part or sound to `ASSETS.md`.
  4. Compare `narration/<video>/timings.csv` with the speed table in §10a; update the table and the method if something got faster or slower.
- **At each release and about 7 and 28 days later:** refresh `PERFORMANCE.md` and write one line on what it suggests.
- Keep this playbook short: rules and how-tos only. Stories go to the history file.
