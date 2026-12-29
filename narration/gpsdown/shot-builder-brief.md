# Brief for building one file of shots (GPS down, video 17)

You are building the animated shots of one part of a Remotion v4 video (1920x1080, 30 fps) for the YouTube channel "Engineered to Fail": "What If GPS Went Down for a Week?". Work ONLY in the git worktree `C:\Users\goran\youtube-videos\.claude\worktrees\gpsdown` (Git Bash: `/c/Users/goran/youtube-videos/.claude/worktrees/gpsdown`). Other agents are building the other files at the same time.

## Hard limits
- Edit ONLY your own file `src/gpsdown/shots/Ch<X>.tsx`. Do not edit the kit, the 3D files, Root.tsx, the timeline, or any other file. If a shared part is missing or broken, build a local version inside your file and tell me in your report.
- Do not commit, stash, reset or switch branches. Do not run `npx remotion render`, the studio, or anything that spends money or calls outside services. Do not delete files.

## Read first
1. `narration/gpsdown/build-plan.md` (layout, the SCENARIO / REAL states, the rules).
2. Your shots in `narration/gpsdown/storyboard.md` (what each shot shows, its on-screen text, its time) and `public/gpsdown/timeline.json` (each shot's `n`, `from`, `durationInFrames`, `beats`). Sentences are in `narration/gpsdown/sentences.txt`; facts and exact quotes in `narration/gpsdown/script.md` (fact-check table) and `research.md`.
3. `src/gpsdown/shots/kit.tsx`, `src/gpsdown/shots/common.tsx`, `src/gpsdown/three/Orbit.tsx`, `src/gpsdown/three/Port.tsx`, and the kit it builds on, `src/solarstorm/shots/kit.tsx` (maps `GeoMap`/`USMap`/`proj`/`Pin`, `Console`, `QDoc`, `Cover`, `PCard`, `Row`, `PostMortem`, icons...).
4. One finished file from the previous video as the model for structure and quality: `src/solarstorm/shots/ChC.tsx` (read the first 450 lines at least). Copy its pattern: one `const ShotN: React.FC` per shot, `const f = useCurrentFrame()`, cues via `at(n, "S12:word")` (frame local to shot n of the first match of that word in sentence 12; add `#2` for the second match; it throws if the word is not in the sentence, so take words from `sentences.txt`), `beatAt(n, i)`, `shotLen(n)`, `ramp(f, a, b)`; and at the bottom `export const SHOTS_<X>: Record<number, React.FC> = { 1: Shot1, ... }`. Kit preview stills are in `out/gpsdown-kit/sheet1.png` and `sheet2.png`, port stills in `out/gpsdown-port/`: look at them to see what the shared parts look like.

## What good looks like
- Every shot is a small animated scene, not a static card: things draw in, move, change state on the narrator's words (use `at(...)` cues so changes land on the words). Something should be moving or changing for most of every shot; long shots get a slow camera move or progressive build.
- Flat, clean, toon look on dark navy (`Navy`) for scenario and neutral shots; REAL shots on `RealBg` with `RealFrame` and the gold `RealTag` top left. SCENARIO shots carry `<DayBar day={...} />` top left (use `a={-20}` when the previous shot already showed it, so it doesn't re-animate). Never both on one shot. 3D scenario shots put the DayBar over the canvas.
- Consecutive shots that continue one picture (and all `beats` inside a shot) must match exactly where they join: same positions, same state, so the cut is invisible or clearly intended.
- On-screen text: the storyboard's text column is the label for the shot. Show it (it may be split over tags and labels, in caps, monospace, as in the kit). Keep all text and important objects above y = 880 (captions cover the bottom) and inside x 60..1860; top left is reserved for the DayBar / RealTag, so shot labels go top right (`CapR`) or top center (`Cap`). Text must be readable at half size: nothing under about 26 px. Nothing may overlap other text. Quotes must be word for word, with the source line.
- No people (empty chairs, headsets, vehicles with no visible drivers), no logos, seals, liveries or brand names, no alarms, no panic, no death counts. American English.
- Deterministic: everything derives from the frame. No Math.random (use `rng` from `src/orbit/three/Space` if you need noise), no CSS transitions/animations, no useFrame, no timers.
- 3D shots: use `SpaceCanvas` + `Earth` + `Constellation` etc. from `three/Orbit.tsx`, or `Port` from `three/Port.tsx`, with HTML overlays (DayBar, tags) on top inside an `AbsoluteFill`. Keep motion slow and smooth. Avoid coplanar surfaces (z-fighting).
- Music-only holds and the last frames of a shot must still look alive (slow drift), and a shot must fill its whole duration: check its last frame too.

## Check your work (required, iterate until it is right)
1. Types: `npx tsc --noEmit -p . 2>&1 | grep "Ch<X>"` must print nothing. (Other agents' files may show errors while they work; ignore those.)
2. Stills: for every shot render at least two frames (one about a third in, one near the end; more for long shots and for each beat) from composition `GpsDown` at absolute frame = the shot's `from` + local frame. Only one Remotion job may run on this machine at a time, so ALWAYS wrap the run in this lock (Git Bash), and always remove the lock afterwards, also on failure:
   `until mkdir /c/Users/goran/AppData/Local/Temp/remotion-lock 2>/dev/null; do sleep 7; done; node scripts/stills.mjs out/gpsdown-<x> GpsDown:<frame> GpsDown:<frame> ... --scale=0.5; rmdir /c/Users/goran/AppData/Local/Temp/remotion-lock`
   Batch 30 to 60 frames per run (a still takes about 2 s; keep each run under about 3 minutes so others get a turn). If the bundle fails because of a syntax error in someone else's file, wait a minute and retry.
3. LOOK at the stills with the Read tool (make contact sheets with ffmpeg, e.g. 2x2 of half-size stills, to save effort, but look closely enough to read every label). Fix what is wrong: overlaps, clipped or tiny text, empty or dull frames, text in the caption zone, wrong facts, DayBar/RealTag mix-ups, objects popping at joins, 3D framing. Re-render and look again. A shot is done when both its frames look finished to a critical viewer.

## Report (short)
Shots done, any shot you are not happy with and why, any facts or labels you changed from the storyboard and why, any shared part that needs a fix, tsc status. Do not paste code.
