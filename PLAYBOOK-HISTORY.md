# Playbook history: lessons by video

The record of what each video taught us, in order. **Every rule here has been folded into the topic it belongs to in `VIDEO-PLAYBOOK.md`**; read this file only for the background behind a rule. When a video wraps, add its section here *and* put each new rule in its topic in the playbook (see the playbook's "Keeping these notes" section).

## Lessons from video 3 (power grid, "what if" scenario, 14:23)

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

## Lessons from video 4 (Hyatt Regency walkway collapse, 9:56)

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

## Lessons from video 5 (orbit chain reaction, "what if" scenario, 11:32)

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

## Publishing to the channel (owner's rules, from video 6)

- **Never make anything public without the owner's approval.** Every upload (videos, Shorts, anything) goes up as **private** first. Switch it to public, unlisted or scheduled only after the owner says so for that item.
- Uploads go through the vidIQ connector, which is linked to the Engineered to Fail channel (@engineeredtofailucs): `vidiq_video_upload` (localFile) → `vidiq_social_post_draft_create` (YouTube, `privacyStatus: "private"`) → show the draft → `vidiq_social_post_publish` only after the owner says "post it". Record the YouTube video ID in `narration/<video>/youtube-upload.json`.
- **Thumbnails:** from video 6 on, the owner makes thumbnails elsewhere. Don't generate or lay out thumbnails unless asked.
- **Shorts:** cut from the finished video at sentence boundaries, **vertical only** (1080×1920; the owner doesn't use horizontal versions), and send them for review before any upload.
- **3D scenes in a vertical Short:** wrap the 1920×1080 video in `<CanvasSize.Provider value={{ width: 1920, height: 1080 }}>` (from `src/gimli/three/World.tsx`). Without it the 3D canvas takes the composition's 1080×1920 size and the right part of the picture stays blank.
- **Shorts audio:** after rendering a Short, replace its soundtrack with the same span of the finished full video (ffmpeg `-map 0:v -map 1:a`, `-c:v copy`, `afade` in 0.3 s and out 0.8 s). Rendered inside a Sequence shifted by minutes, the voiceover went missing from some clips. Check each Short's mean loudness (`volumedetect`): they should all be within a few dB.

## Lessons from video 7 (Surfside condo collapse, 11:29)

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

## Lessons from video 8 (Boston Molasses Flood, 10:01)

- **Ground layers need real gaps.** Lot, snow patches and street planes 0.01-0.02 m apart shimmered at a distance in every wide shot (zfight-check means of 700-15,000). Spacing them 0.2 m apart (lot -0.5, snow -0.3, street -0.1) brought every shot under 65. Run zfight-check on a 96-frame test render of the worst shots (`--frames=a-b`) before re-rendering the whole video.
- **The flicker check can't see shimmer.** The first full render passed flicker-check (only cuts and beats) yet failed zfight-check. Run both on every full render.
- **Disaster footage:** with the owner's OK, one archival aftermath panorama (a wide view, no identifiable victims or rescue) worked as a framed print held over the dimmed 2D map, after the wave chapter. The wave itself stays 2D (map, diagrams), with no SFX.
- **Humor stays on the paperwork.** The punchlines ("you just make it the same color as the leak", the anarchists "in charge of the leaks") target the company's decisions, never the victims.
- **4-second sweep sheets can miss short holds.** A photo on screen for 4 seconds fell between samples; spot-check every photo and title card at its own time.
- **vidIQ uploads from the cloud:** run the resumable POST/PUT yourself (`curl` POST with `x-goog-resumable: start`, then PUT the file to the `location`); six files went up in under two minutes.
- **Owner's standing OK for private uploads:** when the owner says "send them to YouTube as private when ready", upload the main video and Shorts as private after QA without asking again. Still never public or scheduled.

## Lessons from video 10 (Soyuz 11, 10:29)

- **A sound "glitch" can be the asset itself.** The owner heard a click as a red stamp landed. Moving the stamp into a narration pause didn't fix it. Rendering narration, effects and music separately (`--codec=wav`) showed each layer was clean, and the culprit was `stamp.mp3`: a single 10 ms spike that reads as a digital click. Every stamp now uses `ink-stamp` (its hit is 14 frames into the file), timed into a narration pause.
- **Cutaway contents must stay inside their walls.** Three couches in the descent-module cutaway poked through the capsule wall at 3:01 and in other shots reusing the drawing. Check the extents of every object inside a container (seats, valves) against the walls, in every shot that reuses the part.
- **Never run two `remotion render` jobs at once.** Parallel renders crashed the rspack cache ("Transaction already in progress"). Render one at a time.
- **Owner's wording sets the Shorts step.** Normally Shorts go for review first; for Soyuz the owner said "cut the Shorts then upload", so they were uploaded (private) after QA without a review round.
- **Narration ran faster than planned.** Davith on eleven_v4 reads about 175–180 words per minute, not 150: the script's time estimates came out about 20% long.

## Lessons from video 11 (Key Bridge, 12:08)

- **Check the script against the official final report before approval.** The first draft, built from Wikipedia and news, had six errors that the NTSB report corrected (what failed, impact time and speed, who called whom, whether the road crew could have been warned, a rule's year, the earlier ship's size). Read the primary report first; record corrections in `research.md`.
- **Blocked source sites:** when a primary source's host is blocked (ntsb.gov), propose adding the exact hosts to the environment (`update_environment`) instead of working from secondary sources.
- **Voiceover cost:** about 0.5 credit per character on eleven_v4 (11,934 characters → 5,964 credits).
- **Build:** 159 shots, two full renders at 37 fps on the desktop (about 10 min each). Sound effects came from the library only (0 credits).
- **Names of the dead:** reliable public sources named only 2 of the 6 road-crew members, and one family had asked for privacy. The description carries a memorial line without names. Use names only when all are published and the owner agrees.
- **Check every comparison in the description against `research.md`.** A draft said the ships grew "ten times" bigger; the numbers (about 2–3k TEU then, about 10k TEU for Dali) support "several times bigger".
- **Loops and stdin:** `finish-audio.sh` inside a `while read` loop swallowed the loop's input and garbled two clip names. Give every command in such a loop `</dev/null` (ffmpeg: `-nostdin`).
- **Shorts audio with the full render on disk:** mux the span of `out/<video>-full.mp4` directly (ffmpeg `-ss`/`-t`, `-map 0:v -map 1:a`, fades). `clip-audio-from-master.sh` assumes an end card and doesn't fit.
- **Release:** the main video went up private through vidIQ (Kj7V6YCKoj0). The five Shorts were drafted but never sent: on 2026-12-17 the owner moved to releasing everything by hand, full videos only on YouTube (playbook rule 1). The Shorts went to the release folder for the other platforms.

## Lessons from video 12 (AI race, 11:52)

- **Standing approval worked.** Mid-storyboard the owner said to "operate autonomously" until the final approval of the video and the Shorts. Storyboard, chapters, sound, render, QA and Shorts were decided and logged in `approvals.md` without review rounds; the owner's one review pass gave a short list of fixes.
- **Pause cuts can clip the last word.** whisperX ended "ninety-one" 0.65 s early, so splitting the voiceover at a music pause cut it off. Listen to the last word before every pause and add a per-cut tail (`CUT_TAIL` in `src/airace/AiRaceVideo.tsx`).
- **Exponents:** Unicode superscripts (10²⁵) aren't in our fonts and rendered as "10²" plus a stray 5. Use `<sup>` in JSX.
- **Lists under header boxes:** checklist rows started under the top box at 1:36. Check the first row clears any header in the stills.
- **Heavy 3D renders slower:** the race track and region scenes rendered at 26 fps on the desktop, against 37 for Key Bridge (14 min for the full video).
- **One version per video.** During this video the molasses mix-up surfaced: two sessions built molasses, and the older render was uploaded after the owner's fixes landed in the other. Rule 15: one session per video, and check the render is newer than the last approved change before any upload.
- **Chapter titles are for viewers** (owner, 2026-12-16): no "Hook", "What we're doing" or "End" (rule 14). Approved titles for six older videos are in `narration/chapter-title-drafts.md`; the owner edits them in YouTube Studio.
- **Release:** full video and four Shorts went up private on 2026-12-16, a day before the owner's new rule (YouTube gets full videos only). The Shorts stay private there; the files are in the release folder for the other platforms.

## Lessons from video 14 (737 MAX, 12:20.8)

- **Owner review caught model flaws the stills hadn't:** a 3D windshield lifted 0.8 m off the nose (it floated past the outline in every plane shot), 2D engines drawn as plain ellipses, an old engine hanging far below a wing with dihedral, livery stripes that ran past the fin, and pilot-cap icons too plain to read as caps. Fixes: build decals in the skin's own (x, angle) coordinates and lift them along the normal; draw side-view nacelles as lip, barrel, taper and exhaust cone; clip livery shapes to the surface outline (`clipHalf` in `src/max737/three/Max737.tsx`); a captain's cap with crown, band, badge and peak (`PilotCap` in `src/max737/shots/kit.tsx`).
- **Check details against the real thing at full size**, not only at sheet size: windshields, engines, liveries and icons need a close-up still in every shot that shows them.
- **New ElevenLabs sound effects cost 8 credits each** on eleven_text_to_sound_v3 (not 17). The 3 new sounds cost 24 credits; 61 placements came from the library.
- **Build:** 149 shots; full render 7.1 min at 52 fps on the desktop (concurrency 12); five Shorts rendered one at a time, audio muxed from the finished full video.
- **Release:** full video, description and five Shorts in `Videos\Engineered to Fail\18 737 MAX` (named `14 737 MAX` until the release order changed on 2026-12-30); the owner uploads by hand.

## Lessons from video 15 (Titan submersible, 12:07)

- **Topic to approved video in one day.** The owner approved the script with "move forward as autonomously as possible". Voiceover and storyboard went ahead without separate approvals, all shots were built and self-checked without review rounds, and the owner's first look was the full render ("Looks great!"). The owner made five decisions in all: topic, script, the proof, the comment clip, the Shorts.
- **The cloud can do the timing steps.** whisperX medium ran at 1.85× realtime on the 4-core cloud machine (6.1 min for 11:22 of voice), about the desktop's rate. So the cloud session transcribed, realigned and wrote the storyboard with real times, and the desktop session started straight at the build with nothing to re-time.
- **`segment-fixes.json` matches by substring.** A fix for the one-word sentence "Three." would also have hit "twenty twenty-three." Give one-word sentences their windows directly in `voiceover.json` before realigning, and keep `match` strings long enough to be unique.
- **A primary source can be blocked.** The Coast Guard sites refuse automated requests even with the hosts allowed, so the NTSB final report was the only primary source read. One quoted line that couldn't be confirmed at its source was cut before recording, not kept with a caveat.
- **Storyboard flags clear fastest by merging.** The first pass had 13 shots of 2 s or less, nearly all one-line title cards. Turning each card into a header on the next shot, or into a beat of the shot before, cleared them without changing the script. A `pause_after` on a shot makes that shot the music-only one, so the sentence before it needs its own shot.
- **A hard sensitivity brief held up.** No people, no wreckage, no implosion animation and no impact sounds: the failure is one wall-section line diagram, the people on board are five empty seats, staff are job-title badges, and the silent shots carry music only. The owner asked for no changes to any of it.
- **Comment call to action** (owner, 2026-12-23): a short spoken line asking for questions and video ideas, with a `CommentCard`, after the mid-video reminder and before the end card. It added 15 s (11:52 → 12:07). One clip, 58 credits, used twice. The owner made it standing for every video the same day.
- **Sound:** 17 library sounds and four new ones (msg-tick, deep-hum, grinder, tow) at 8 credits each. `deep-hum` came out as one slow swell, not a steady bed, so it plays once per descent over the underwater loop.
- **Build:** 152 shots; full render 7.3 min at 50–52 fps on the desktop (concurrency 12), four full renders in all; five Shorts rendered in 22–33 s each.
- **Spend:** 5,768 credits (≈ $1.15): voiceover 5,678, comment clip 58, sound effects 32.
- **Release:** full video, description and five Shorts in `Videos\Engineered to Fail\15 Titan`, mirrored to Google Drive; the owner uploads by hand.

## Lessons from video 16 (Solar superstorm, 11:40)

- **First what-if about nature.** The cause is the Sun, so there is no adversary and nobody to blame. Every SCENARIO shot carries a scenario clock; every REAL shot carries a gold REAL tag and frame and never the clock. The pick for the damage is stated on screen ("OUR PICK: THE MIDDLE").
- **Cloud to desktop handoff worked as planned.** The cloud session did research, script, voiceover, timing and the storyboard, and wrote `build-plan.md`. The desktop session started at the build with nothing to re-time.
- **Six parts built in parallel.** After the scaffold, 3D scenes and 2D kit were committed, six subagents each wrote one shots file (`ChA`..`ChF`, 137 shots) from one shared brief. Stills went through a lock script so only one render ran at a time. The brief has to say which kit parts exist and their limits, or each part works around the same gap its own way (here: the clock had no fade, tags could not reveal text later).
- **Owner caught z-fighting the script scored as normal.** The truck cab and its chassis had the same width, so their side faces shared a plane and strobed. zfight-check gave those shots middling scores because other things moved in them. New rule in §13: stacked boxes never share a width; make the lower one narrower.
- **Proof files over 30 MB don't reach the phone.** The full render (221 MB) showed only in the desktop app. Send a 480p copy (about 28 MB for 11:40 at 255 kbit/s video) for proofing away from the desk.
- **Fixes:** the picture fix was a full re-render (8.7 min); the sound change after it was a wav render (5.7 min) muxed onto the picture. A second `finish-audio.sh` pass was needed after the mux (peak -0.9 dBFS, then -1.2).
- **Sound:** library sounds for the first proof, then two new ones on the owner's yes (grid-hum, aurora-shimmer; 16 credits). The owner gave a standing approval the same day: sound effects under $1 need no ask (§2).
- **Build:** 137 shots; full render 8.7 min at 40 fps on the desktop (concurrency 12), two full renders; five Shorts in 19–25 s each.
- **Spend:** 5,338 credits (≈ $1.07): voiceover 5,322, sound effects 16.
- **Release:** full video, description and five Shorts in `Videos\Engineered to Fail\16 Solar Superstorm`, mirrored to Google Drive; the owner uploads by hand.

## Lessons from video 17 (GPS down for a week, 14:04)

- **Second what-if, first with a software cause.** A bad upload from the ground system, no adversary. A day bar (DAY 0 to DAY 7) marks every SCENARIO shot; REAL shots carry the gold tag and never the day bar. The script says out loud where it stacks bad luck ("the record is hours").
- **Run from start to full render without approval stops** (owner, by voice): research, script, voiceover, storyboard and build went ahead; the first owner decision was the full render. Costs were stated before each recording.
- **Seven parts built in parallel** (`ChA`..`ChG`, 189 shots) from one brief. The 5-hour usage limit stopped all seven mid-run; after the reset each was resumed with a message and finished. Before going on, check which shot files and stills really exist.
- **One line re-recorded, not the whole part.** The owner rewrote a joke after the proof. The passage (five sentences, cut at paragraph pauses) was recorded alone, two takes, 280 credits, and spliced into `voiceover.wav`. Timings were patched, not re-transcribed: whisperX on the 17 s take, then every later word shifted by the length change (captions, `voiceover.json`, `caption-fixes.json` indexes and times). About 15 minutes instead of a new part and a full re-time. New rule in §5.
- **Check a joke's arithmetic.** "Tens of thousands of times" thirteen microseconds is still under a second; a billion times is three and a half hours. The owner picked from five options with the numbers worked out.
- **Owner caught a 2D layering error the stills check passed.** A robot arm was drawn before the parts bin, so it reached behind it. Each still looked plausible alone. New rule in §13: whatever reaches into or over another object is drawn after it.
- **Sound:** library sounds only, about 130 cues, no new effects.
- **Build:** 189 shots; full render 9.2–10.1 min at 42–46 fps on the desktop (concurrency 12), two full renders; five Shorts.
- **Spend:** 6,646 credits (≈ $1.33): voiceover 6,366, the re-recorded passage 280.
- **Release:** full video, description and five Shorts in `Videos\Engineered to Fail\17 GPS Down`; the owner uploads by hand.

## Lessons from video 18 (New Glenn pad explosion, 12:28)

- **First video built entirely in the photoreal Blender style, and the first post-mortem with no official report.** The cause is given as the company's own finding (the main oxygen valve on one BE-4). The script has a chapter on what isn't public, and the facts were checked again by web search before the final render.
- **Four sets carried 153 shots:** launch pad, engine lab, model table and desk (`blender/newglenn/`). One script per chapter (`chNN.py`) on a shared `seq.py`, one `.blend` per scene, frames numbered within the chapter. Only the title lettering, the comment and like/subscribe cards and the captions are Remotion.
- **Gates the style added:** set sheets, then a previs clip per chapter, then the pod. The owner sent two sets back at the sheets (the desk was "too old fashioned", the engine shop cluttered). At the previs they read the dark model table as the rejected old desk, although its sheet had been approved alone: 4,793 frames in nine chapters were redone on a bright table. Rule in §7a: all indoor sets share one room look.
- **The previs on the desktop took the longest.** 22,449 quarter-size frames took most of a night and a morning: 0.66 s/frame for a chapter alone, 4–12 s/frame with several chapters at once. Eight Blender processes holding the pad set (7.7 GB each) ran the 31.5 GB desktop out of memory; a limit of three fixed it.
- **Full size on rented GPUs:** two RTX 4090 pods sharing one job list rendered all 22,449 frames in about 3 hours for $4.77 (launch pad 2.5–6.6 s/frame, engine 1.3–2.8, table 1–1.9, desk about 1). The owner gave a standing approval for the video: "RTX 4090 pods up to $1.00 an hour, $10 total".
- **What the previs hid.** At full size the labels of two shots had filled in (thick extruded letters far off a wide lens's axis), and the owner asked about a "red streak": a glowing strike-through that began at a floodlight's head and read as a beam from the lamp. Both were in the approved previs, only smaller. Three shots (385 frames) were re-rendered cut to cut on a third pod for $0.54 and spliced into the chapter clips, then the full video was rendered again. New rules in §7a.
- **Blank photos, found by the owner after approval.** The pictures on the desk's photo prints were read from `out/`, which the pods never got, and the prop quietly drew a gradient instead. Five shots (0:28, 4:21, 5:51, 8:07, 10:24) showed blank prints in the approved video. The previs was right; nothing compared the full-size render with it. Fixed the same evening: pictures moved into `blender/newglenn/photos/`, a missing picture now stops the build, the five shots (732 frames) re-rendered on a pod for $0.13 and spliced in, full video and two Shorts made again. Two new rules in §7a.
- **A false alarm of my own.** Comparing the full video with its clips through ffmpeg's `select` on two inputs paired the frames wrongly and "found" one bad frame in ten. Accurate seeks and numpy showed that every frame matched. Rule in §10.
- **Sound:** 101 cues; 26 library sounds and seven new ones (56 credits). zfight-check scores can't be used on fast camera moves: it can't tell motion from shimmer.
- **Build:** 153 shots; full render 15.1–15.8 min at 24 fps on the desktop (ten 1080p clips through `OffthreadVideo`), three full renders; five Shorts (18–54 s) rendered in under 5 minutes.
- **The mid-air text, changed after approval (version 4, 2026-12-30).** The owner, on watching the approved video again: the words in mid-air were "fuzzy, unclear, and hard to read", while the lit statement over the water at 5:44 was "awesome". The raised cream letters were lit by the scene's lamps; off the lens axis their sides showed and ran together. The owner chose thin, flat, self-lit letters from full-size comparison stills ("Use A, crisp"). 83 of 156 shots carried such text: 10,278 frames rendered again on four pods at once in 74 minutes (about $3.71), spliced into the ten chapter clips, one more full render and five new Shorts. A label style is cheap to compare on stills before the first pod run and costs half a video's render after it. Rule in §7a.
- **Pods from the command line.** RunPod's own tool is unsigned and Smart App Control blocked it; `scripts/runpod.ps1` uses the REST API with the owner's own key. Four pods started, were watched and terminated without the browser. Three renders per card tripled the speed on pad scenes. A careless restart left old renders running beside new ones and one card ran out of memory: kill by an exact pattern and check `nvidia-smi` before starting more.
- **Spend:** 6,128 credits (≈ $1.22): voiceover 5,620, three date patches 452, sound effects 56. Pods: about $9.26 ($5.55 for versions 1 to 3, about $3.71 for the text change).
- **Release:** full video and description in `Videos\Engineered to Fail\14 New Glenn` (named `18 New Glenn` until the release order changed on 2026-12-30), with five Shorts, mirrored to Google Drive; the owner uploads by hand.

## Lessons from the Titan remake (video 15 again, photoreal, 11:56; 2026-12-30)

- **A finished video remade in the photoreal style in one sitting.** Script, voiceover, captions, music and cards stayed; 152 shots were rebuilt in Blender on four sets (sea, lab, model table with a water column, desk), three of them New Glenn's rooms. 14:02 to 20:29 on the desktop: 6 h 27 min, of which about 2 h was waiting for the owner at the five gates (plan, set sheets, previs, full video, Shorts). Stage times: `narration/titan/remake-log.md`.
- **Helpers on cheaper models (owner's request).** The owner stopped the first four set helpers because they ran on Fable ("our Fable use is limited"). Restarted: lab and sea on Opus, table and desk props on Sonnet (44–57 min each, in parallel). Thirteen chapter scripts: ten on Opus, three on Sonnet (5–37 min each, 39 min in all for 152 shots). Each helper had its own scratch folder. The owner's notes named no shot that a cheaper model had built badly.
- **A pod for stills from the first set on.** A full-size still takes about 2 s on the pod against 3–5 min on the desktop CPU, so helpers built scenes on the desktop and rendered check stills on the pod. The first pod's card was faulty: jobs said DONE with noise blocks or black areas in the frames ("Illegal address in CUDA queue" in the log). Replaced after 9 min.
- **Previs on one pod:** all 13 chapters (21,510 quarter-size frames) in 37 min with three render jobs on the card, queued chapter by chapter as scripts passed their stills. The fix round (seven chapters, 11,181 frames) took 19 min. Desktop assembly at half size: 4.3 min.
- **The owner's notes at the previs were mostly not about the 3D:** a sentence of narration, a cut that clipped "one point one" before the reminder card, a pause a second too long, one line to drive home (NEVER in "a rescue was never possible"), the end text checked for sharpness, and the Titanic, twice ("elaborate", then "recognizable as the Titanic"). The wreck was rebuilt twice by an Opus helper (35 and 15 min).
- **The clipped "one point one" was a stale correction.** A table of cut corrections keyed to a time in the first voiceover (294.446 s) had stopped applying when the opening was re-recorded; the approved 2D video had the same fault. And I first measured `voiceover.wav`, which was the first recording, not the `voiceover.mp3` the video plays: the first fix put the pause half a second late. Rules in §5.
- **A sentence re-recorded after the previs** ("The sub had sensors built into its hull.", 143 credits, one take of three paragraphs, one spliced in). The first splice shortened the narration by 167 ms and moved 29 later shots and 7 beats by a frame; redone as exactly 0.2 s (6 frames), every later shot kept its length. Rule in §5. The owner approved the previs with that change pending ("move ahead with the full video once this new narration is spliced in").
- **Full size on four pods:** 21,474 frames in 42 min for $2.78 (0.44–0.49 s a frame per pod with three render jobs a card; all 90 scenes built in under 3 min). Before the run, one full-size frame of every shot (152 frames in 3 min on the first pod) was looked at on 17 contact sheets: it tested the pod, every scene build and every label at once. No fix round was needed after the full render.
- **Assembly:** 16.8 min at 21 fps (13 clips through `OffthreadVideo`); five Shorts with sound and leveling in 5.5 min. Short 3 had to end 0.7 s sooner: the reminder card after it now comes up sooner, and the Short's tail ran into it.
- **Spend:** pods $4.98 of a $10 cap (stills and first previs $1.58, fix round $0.62, full size $2.78); ElevenLabs 143 credits (≈ $0.03).
- **Differences from the storyboard that stand in the approved video:** shot 123 (column plus chart), 102 (no gap opens), 34 (red outline), 54 ("NEW METHOD" card), sentence-case quotes, two drawn pop-ins in chapter 6, a plain desk in chapters 6 and 12.
- **Release:** full video, description (five timestamps a second or two earlier) and five Shorts replaced in `Videos\Engineered to Fail\15 Titan` and on Google Drive, each compared byte for byte; the 2D versions are kept in `out/` (`titan-v2-full.mp4`, `titan-shorts/`, `titan-released-2026-12-28/`).

## Lessons from the Solar Superstorm remake (video 16 again, photoreal, 11:34; 2026-12-30 to 31)

- **Second whole-video remake, same recipe as Titan's.** 137 shots rebuilt in Blender on 13 set modules (Sun and cloud, Earth, effects around the Earth, spacecraft, town and aurora, field and ground, transformer and lab, substation yard, track and orrery, relief maps, 1859 pieces, model grid, desk papers). 20:37 to 02:22 on the desktop: 5 h 45 min against Titan's 6 h 27 min, with 13 min of idle waiting against about 100. Stage times and the comparison table: `narration/solarstorm/remake-log.md`.
- **The time went into the chapter scripts, not the waiting.** 111 min for 13 chapter builders (Titan: 39). They started only as their sets landed (21:33 to 21:55), and the long chapters (2, 8 and 9, with 15 to 22 shots) took 80 to 102 min each while the short ones took 17 to 35. The previs pod spent most of its 100 min waiting for scripts.
- **Word size was the commonest fault in the chapter stills.** Mid-air labels came back too small in most chapters and went back to their builders. A capital letter is 0.516 of Blender's letter size; the brief now needs the wanted height on screen, not a size number.
- **Builders sharing a scratch folder overwrote each other's stills** in the first minutes. One folder per builder from the start.
- **The Sun's surface boiled** in the first previs frames: a 4D noise texture's clock was multiplied by the texture's Scale. Fixed in `sun.py` (`calm_surface`) before the previs went out.
- **The owner's notes at the previs were again mostly not about the 3D:** one shot too dark (the falling satellites), the wording of the comment line, one pause too long. The playbook's rule from Titan (ask at the plan whether any wording or pause should change) would have caught two of the three.
- **The comment line changed for good (owner, 2026-12-31):** "Drop me a comment! I'd love to hear from you!" One new clip (55 credits), with its own word timings; the comment card now takes the word timings as an input instead of Titan's.
- **Use the gate wait.** While the owner had the previs, the pod rendered one full-size frame of every shot (137 frames in 6 min, all looked at) and a rate test (297 consecutive frames of five shots in 8.8 min). The test showed the sustained rate is about 0.8 of the single-frame time and gave an estimate of $5.30 for the run; the run cost $4.43. Then the pod was terminated instead of idling.
- **One go-ahead for the rest.** The owner approved the previs changes from a still and the new audio clip and said to go through to the release files. Gates 4 and 5 cost Titan 16 min of waiting and two stops; here none. The finished files still wait for the owner's own look.
- **Full size cost more than Titan's:** 20,832 frames on four pods in 80 min for $4.43 (Titan: 42 min, $2.78). About 0.92 s a frame per pod against 0.46: Sun volumes (7.3 s a frame alone), the night town (5.6), the Earth with clouds and night lights (4.2). The split by single-frame times was uneven: the first pod finished 31 min before the last, and nothing was moved to it.
- **A stills pod kept for 197 min cost $2.92,** more than the previs it rendered. It was needed in short bursts by 13 set builders and 13 chapter builders over three hours.
- **Phone copy:** files sent to the owner's phone must be under 30 MiB; the 480p previs was 58 MiB, a 360p two-pass copy 27 MiB.
- **`zfight-check` saturates on photoreal shots with a moving camera** (fine wood grain and soil count as flipping pixels). Use it on locked-off shots; for the rest compare consecutive full-size frames.
- **Spend:** pods $7.66 of a $10 limit (stills, previs and check frames $3.23, full size $4.43); ElevenLabs 55 credits (≈ $0.01).
- **Differences from the 2D video that stand:** Québec's night lights doubled; map geography schematic except coasts and borders; telegraph sparks strobe in a dimmed room; shot 130 shows satellites as points in the barn's sky; falling satellites at 0:32 brighter and 1.6 times larger; the pause at 8:43 is 1 s (video 11:34.4, was 11:35.4).
- **Release:** full video, description (NASA credit; three chapter times a second earlier) and five Shorts replaced in `Videos\Engineered to Fail\16 Solar Superstorm` and on Google Drive, each compared byte for byte; the 2D versions are kept in `out/solarstorm-released-2026-12-28/` and `out/solarstorm-v2-full.mp4`.

## Lessons from the 737 MAX remake (video 18 in release order, photoreal, 12:24; 2027-01-01)

- **Fourth whole-video remake and the fastest: 5 h 17 min of work** for 149 shots on 13 sets (Solar 5 h 45 min, Titan 6 h 27 min, GPS Down 6 h 38 min), 4 h 25 min from the restart to the release files. Stage times: `narration/max737/remake-log.md`.
- **The app closed 34 minutes in (02:01, a Microsoft Store update of the Claude app) and nobody noticed for 8 h 41 min.** Every helper stopped with it; the stills pod ran on with nothing to do until its 4-hour timer stopped it ($3.56, more than the full-size render). The timer in `scripts/runpod.ps1` is the only guard that works when the session is gone: start every pod with the shortest timer that covers its job (`--hours`), not the default. The owner has since turned automatic Store updates off.
- **Resuming was cheap:** all 13 set builders picked up from their saved transcripts in five minutes, and the sets were done 46 minutes after the restart.
- **GPS Down's five rules all paid off.** Check stills built on the pod (no queue: 13 sets in 46 min, 18 chapter parts in 86); the word system fixed by a swatch test before any builder started (no chapter rendered twice for words); chapters in parts of about 12 shots; Blender's own fonts; every shot's end state looked at at full size before the run (149 frames, nothing to fix). **No full-size chapter was rendered twice.**
- **The owner saw one thing before leaving: the airliner.** The showpiece object went first (two Opus builders, stills in six minutes), got its yes at 01:51 with a go-ahead through to completion, and everything after it ran without a question. With no owner at the previs gate I checked it myself and wrote down what I would have asked (`remake-log.md`).
- **A waiter that tests for a process over ssh with `pgrep -f` matches itself** and never fires: a pod idled eight minutes. Wait on the `.done` files the render script writes.
- **`pod_video.sh` interleaves the chapters it is given,** so a "waiting" chapter may already have frames. Don't move a chapter to another pod on the strength of an earlier look; check at the moment of the move.
- **RunPod had no free RTX 4090 for seven minutes** at 13:26; a retry every 30 seconds got the pods. Start the full-size pods while the last checks run.
- **Full size:** 22,324 frames on four pods in 73 min for $3.28 (1.8 s a frame per renderer in the rate test).
- **A Short must not run into a music-only card.** The Alarm Short's last sentence is followed by the like-and-subscribe card; `shortSpan` now stops at a following "pause" shot.
- **Helpers:** 33, none on Fable: 29 on Opus, 4 on Sonnet (paper props and the Remotion assembly).
- **Spend:** pods $9.26 of a $13 limit ($3.56 the idle night pod, $2.42 stills and previs, $3.28 full size); ElevenLabs nothing.
- **Release:** full video (628 MiB), description (new chapter times, comment line, map credit) and five Shorts replaced in `Videos\Engineered to Fail\18 737 MAX` and on Google Drive, each compared byte for byte; the 2D versions are kept in `out/max737-v2-full.mp4`, `out/max737-shorts/` and `out/max737-released-2026-12-28/`. Not yet looked at by the owner.

## Lessons from the GPS Down remake (video 17 again, photoreal, 14:04; 2026-12-31)

- **Third whole-video remake, the longest video so far.** 189 shots (186 in Blender, three cards in 2D) on 20 set modules, with 21 showpiece sequences. 15:07 to 21:45 on the desktop: 6 h 38 min against Solar's 5 h 45 min and Titan's 6 h 27 min, for a video a fifth longer with a third more shots. Stage times: `narration/gpsdown/remake-log.md`.
- **Chapters in parts fixed the long pole's shape, not its length.** 22 part files for 12 chapters (no builder had more than about 12 shots): the first part reported after 71 min and the last after 120, where Solar's long chapters took 80 to 102 min each. But 120 min is still the longest stage, and most of each builder's time was waiting for a Blender slot on the desktop or a scene upload to the pod, not writing.
- **Set builders waited an hour for check stills.** Twenty builders were done writing by about 15:50; three GPU slots, 50 MB scene uploads over the home line and eight desktop slots held them to 16:57. Build the stills on the pod (upload the script, not the scene) with five or six slots.
- **The on-screen word system changed three times after the builders started:** tag colors (washed out under AgX on bright skies; four chapters rendered twice), the ink color of REAL on bright desks, and the fix numbers that stood alone above their lines. Decide all three in the brief with a swatch test first.
- **A size default changed in a shared module broke one hand-scaled title.** The day bar went from 0.040 to 0.046 in `hud.py`; chapter 8 scaled its bar by hand with the old number, so the Day 7 title ran off the frame for two seconds. Neither the previs frames I sampled nor the one-frame-per-shot pass (at 60% of each shot) showed it; the full-size clip's frame sheet did. Chapter 8 was rendered again (13 min, about $0.20).
- **One scene lost 72 frames to a graphics-card error** ("Illegal address in CUDA queue") on an otherwise good pod. `pod_video.sh` reports the missing frames and stops short of encoding; running the chapter again renders only what is missing (2 min).
- **The previs went out 13 minutes before the question.** Sent 18:49, asked 19:02 (after the full-size check), answered 19:49: 47 idle minutes, the only idle wait of the day. Ask for the go-ahead in the message that carries the previs.
- **The gate wait was used and then not paid for:** 186 full-size frames and a 360-frame rate test in 20 min, then the pod was terminated. The rate test (2.3 frames a second per pod) put the run at $3 to $4; it cost $3.61.
- **Full size was cheaper per frame than Solar's:** 25,321 frames on four pods in 57 min of rendering (plus the two repairs) for $3.61, about 0.5 s a frame per pod against Solar's 0.92. No volumes; the heaviest scenes were the port and the ship at sea (1.5 to 1.6 s a frame per renderer).
- **Handwriting came out as slanted print:** the Windows handwriting font is not on the pod. Use a font that ships with Blender.
- **The day bar shows only at chapter openings and day changes** (the 2D video kept it through most scenario shots). My choice in the 3D storyboard; told to the owner at the previs, not objected to.
- **Helpers:** 43, none on Fable: 35 on Opus (look-defining sets and showpiece chapters), 8 on Sonnet (paper props, desk chapters, the Remotion assembly).
- **Spend:** pods $6.78 of a $12 limit (stills, previs and check frames $3.17; full size $3.61); ElevenLabs nothing (Solar's comment clip reused).
- **Release:** full video (915 MiB), description (NASA credit, new comment line) and five Shorts replaced in `Videos\Engineered to Fail\17 GPS Down` and on Google Drive, each compared byte for byte; the 2D versions are kept in `out/gpsdown-full.mp4`, `out/gpsdown-shorts/` and `out/gpsdown-released-2026-12-28/`.
