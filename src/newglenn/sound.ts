import timeline from "../../public/newglenn/timeline.json";
// The per-second loudness of echoes-of-time-v2.mp3. Every video's copy is the same file; checked against the
// music file for this video (ebur128 short-term loudness: within 0.5 dB of it everywhere).
import musicLoudness from "../gpsdown/music-loudness.json";
import { DURATION, FPS, sentences } from "./data";
import { COMMENT_END_BREATH, COMMENT_FRAMES, COMMENT_STARTS, END_HOLD, REMIND_FRAMES, REMIND_FROM, REMIND_VO_DELAY } from "./remind";

/**
 * Video 18 (New Glenn): the music and the sound-effect cue list, played by Video.tsx.
 * Every frame number here comes from the timeline (a shot's start, a beat inside a shot, a music-only pause)
 * or from a word of the narration, so the sound follows the picture if the timeline is rebuilt.
 */

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
/** 0 before a, 1 after b. */
const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));
/** 0 → 1 between a0 and a1, 1 until b0, back to 0 at b1. */
const hold = (f: number, a0: number, a1: number, b0: number, b1: number) => Math.min(ramp(f, a0, a1), 1 - ramp(f, b0, b1));

// ───────────────────────────── The timeline ─────────────────────────────

type RawShot = { n: number; type: string; from: number; durationInFrames: number; beats: { at: number }[] };
const raw = timeline.shots as unknown as RawShot[];

const shot = (n: number): RawShot => {
  const s = raw.find((x) => x.n === n);
  if (!s) throw new Error(`New Glenn sound: the timeline has no shot ${n}`);
  return s;
};
/** First video frame of a shot, plus an offset in frames. */
const at = (n: number, offset = 0) => shot(n).from + offset;
/** The frame where a shot ends (the next shot's first frame). */
const endOf = (n: number) => {
  const next = raw[raw.indexOf(shot(n)) + 1];
  return next ? next.from : DURATION;
};
/** Video frame of a beat inside a shot (beats are numbered from 0), plus an offset. */
const beat = (n: number, i: number, offset = 0) => {
  const b = shot(n).beats[i];
  if (!b) throw new Error(`New Glenn sound: shot ${n} has no beat ${i}`);
  return shot(n).from + b.at + offset;
};

const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9]/g, "");
const sentence = (n: number) => {
  const s = sentences[n - 1];
  if (!s) throw new Error(`New Glenn sound: the narration has no sentence ${n}`);
  return s;
};
/** Video frame where a word of the narration starts: "S40:froze" is the word "froze" in sentence 40. */
const word = (cue: string) => {
  const m = cue.match(/^S(\d+):(.+)$/);
  if (!m) throw new Error(`New Glenn sound: bad word cue ${cue}`);
  const hit = sentence(Number(m[1])).find((w) => norm(w.text) === norm(m[2]));
  if (!hit) throw new Error(`New Glenn sound: sentence ${m[1]} has no word "${m[2]}"`);
  return Math.round((hit.startMs / 1000) * FPS);
};
/** Video frame where a sentence of the narration ends. */
const sentenceEnd = (n: number) => {
  const s = sentence(n);
  return Math.round((s[s.length - 1].endMs / 1000) * FPS);
};

/** The music-only pauses of the storyboard, in video frames. */
export const PAUSES: { a: number; b: number }[] = (timeline.pauses as { videoFrame: number; seconds: number }[]).map((p) => ({
  a: p.videoFrame,
  b: Math.min(DURATION, p.videoFrame + Math.round(p.seconds * FPS)),
}));
/** The music-only pause that falls inside a shot. */
const pauseIn = (n: number) => {
  const p = PAUSES.find((x) => x.a >= at(n) - 2 && x.a <= endOf(n));
  if (!p) throw new Error(`New Glenn sound: no music-only pause in shot ${n}`);
  return p;
};

// ───────────────────────────── Music ─────────────────────────────

/** Kevin MacLeod, "Echoes of Time v2" (incompetech.com), CC BY 4.0. */
export const MUSIC_FILE = "music/echoes-of-time-v2.mp3";
/** The file is 285.15 s long but its last 8.5 s are silence: loop at 276.4 s, with a three-second crossfade. */
export const MUSIC_FRAMES = Math.floor(276.4 * FPS);
export const MUSIC_XFADE = 90;

/** Music levels (linear gain on the leveled track). */
export const MUSIC_LEVEL = {
  /** Under the narration of the cold open, up to the title card. */
  open: 0.2,
  /** Under the narration after the title card. */
  narration: 0.13,
  /** In the music-only pauses: the title card, the short holds, the breath before the last comment card, the end screen. */
  pause: 0.46,
  /** In the long card holds, while the recorded like-and-subscribe and comment lines are speaking. */
  cardLines: 0.22,
};
/** The plain end-screen space at the end of the video: the music fades out across all of it. */
export const END_SPACE = 20 * FPS;

const titleCard = raw.find((s) => s.type === "Title card");
const titlePause = titleCard ? pauseIn(titleCard.n) : PAUSES[0];
/** The recorded lines inside the card holds (remind.mp3, comment.mp3 twice), in video frames. */
const CARD_LINES: { a: number; b: number }[] = [
  { a: REMIND_FROM + REMIND_VO_DELAY, b: REMIND_FROM + REMIND_VO_DELAY + REMIND_FRAMES },
  ...COMMENT_STARTS.map((k) => ({ a: k, b: k + COMMENT_FRAMES })),
]
  .sort((p, q) => p.a - q.a)
  // Lines less than two seconds apart count as one stretch: no music bump in the breath between them.
  .reduce<{ a: number; b: number }[]>((out, c) => {
    const last = out[out.length - 1];
    if (last && c.a - last.b < 2 * FPS) last.b = Math.max(last.b, c.b);
    else out.push({ ...c });
    return out;
  }, []);

/**
 * The music level at a video frame: low under the narration, lifted in every music-only pause of the
 * storyboard (`timeline.pauses`), held lower while a recorded card line speaks, and faded out across the
 * end-screen space.
 */
export const musicVolume = (f: number): number => {
  const L = MUSIC_LEVEL;
  const base = L.open + (L.narration - L.open) * ramp(f, titlePause.b, titlePause.b + 30);
  const lift = Math.max(...PAUSES.map((p) => hold(f, p.a - 12, p.a + 10, p.b - 18, p.b + 8)));
  const speaking = Math.max(...CARD_LINES.map((c) => hold(f, c.a - 10, c.a + 2, c.b - 6, c.b + 10)));
  const top = L.pause + (L.cardLines - L.pause) * speaking;
  const fadeIn = ramp(f, 0, 20);
  const fadeOut = 1 - ramp(f, DURATION - END_SPACE, DURATION);
  return fadeIn * (base + lift * (top - base)) * fadeOut;
};

/**
 * The track's own swells (60–90 s and 205–250 s in) are up to 10 dB louder than its quiet passages. Level
 * them: per-second short-term loudness, smoothed over ±4 s, pulled down to about -17 LUFS (at most -8 dB,
 * never boosted).
 */
const MUSIC_GAIN: number[] = (() => {
  const L = musicLoudness as number[];
  return L.map((_, i) => {
    const win = L.slice(Math.max(0, i - 4), i + 5).filter((v) => v > -60);
    const avg = win.length ? win.reduce((a, b) => a + b, 0) / win.length : -70;
    const db = Math.max(-8, Math.min(0, -17 - avg));
    return Math.pow(10, db / 20);
  });
})();
/** The leveling gain at a frame of the music file. */
export const musicGain = (trackFrame: number): number => {
  const t = trackFrame / FPS;
  const i = Math.floor(t);
  const a = MUSIC_GAIN[Math.min(i, MUSIC_GAIN.length - 1)] ?? 1;
  const b = MUSIC_GAIN[Math.min(i + 1, MUSIC_GAIN.length - 1)] ?? 1;
  return a + (b - a) * (t - i);
};

/** The passes of the track that cover the video: each starts one crossfade before the one before it ends. */
export const musicPasses = (): { from: number; frames: number }[] => {
  const step = MUSIC_FRAMES - MUSIC_XFADE;
  return Array.from({ length: Math.ceil(DURATION / step) }, (_, k) => ({ from: k * step, frames: Math.min(MUSIC_FRAMES, DURATION - k * step) })).filter((p) => p.frames > 0);
};
/** Volume of one pass at its own frame f: the level, the leveler and the loop crossfade. */
export const musicPassVolume = (pass: { from: number }, f: number): number => {
  const crossIn = pass.from === 0 ? 1 : clamp01(f / MUSIC_XFADE);
  const crossOut = clamp01((MUSIC_FRAMES - f) / MUSIC_XFADE);
  return musicVolume(pass.from + f) * musicGain(f) * crossIn * crossOut;
};

// ───────────────────────────── Sound effects ─────────────────────────────

/** One sound: file in public/newglenn/sfx, first video frame, length in frames, volume, fades in frames, loop. */
export type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

export const SFX_DIR = "newglenn/sfx";
/** One trim for every effect at once (1 = as listed). */
export const SFX_TRIM = 1;

/** Volume of a cue at its own frame f. */
export const cueVolume = (q: Cue, f: number): number =>
  SFX_TRIM * q.vol * (q.fadeIn ? clamp01(f / q.fadeIn) : 1) * (q.fadeOut ? clamp01((q.dur - f) / q.fadeOut) : 1);

/**
 * The library files this video uses (copies of the channel's sounds, see ASSETS.md): length in frames, and
 * `lead`, the frames from the start of the file to its hit or to where the sound sets in (measured from the
 * files' loudness envelopes).
 */
const FILES: Record<string, { frames: number; lead?: number }> = {
  wind: { frames: 300 },
  surf: { frames: 240 },
  dawn: { frames: 180 },
  rain: { frames: 180 },
  generator: { frames: 240 },
  construction: { frames: 240 },
  launch: { frames: 180, lead: 10 },
  burnup: { frames: 150 },
  boom: { frames: 150, lead: 15 },
  "jet-spool": { frames: 180 },
  rat: { frames: 120 },
  spooldown: { frames: 150 },
  servo: { frames: 84 }, // the whir only: the file ends in a clunk at frame 87
  groan: { frames: 150, lead: 42 },
  "creak-slow": { frames: 176 },
  winch: { frames: 240 },
  breaker: { frames: 30, lead: 2 },
  frost: { frames: 90 },
  weld: { frames: 90 },
  whoosh: { frames: 60, lead: 20 },
  click: { frames: 30, lead: 14 },
  "ink-stamp": { frames: 44, lead: 13 },
  folder: { frames: 60, lead: 46 },
  drawer: { frames: 60, lead: 35 },
  pages: { frames: 90 },
  flap: { frames: 90 },
  pen: { frames: 60 },
  // Made for this video (ElevenLabs, 2026-12-29; leveled to the library sound each one replaces):
  "night-coast": { frames: 300 }, // crickets, frogs, far surf: steady
  "static-fire": { frames: 240, lead: 4 }, // ignition, a five-second roar, then the decay
  "blast-far": { frames: 180 }, // the boom is on the file's first frame; a long rolling tail
  "window-rattle": { frames: 120, lead: 16 }, // a low thump, then glass rattling for about two seconds
  "cryo-vent": { frames: 150 }, // a steady hiss, no fade of its own
  "transporter-hum": { frames: 141 }, // motor hum with a slow hydraulic whine
  "brass-tap": { frames: 30, lead: 8 },
};
const file = (name: string) => {
  const f = FILES[name];
  if (!f) throw new Error(`New Glenn sound: ${name} is not in the file list`);
  return f;
};
const lead = (name: string) => file(name).lead ?? 0;

type Extra = Partial<Pick<Cue, "dur" | "fadeIn" | "fadeOut">>;

/**
 * The sound-effect cue list, in video order. Library sounds, plus seven made for this video (the night
 * coast, the static fire, the far blast, the window rattle, the cryogenic vent, the transporter, the brass tap).
 *
 * Levels: wind, water and engine sounds sit under the narration; the two blasts seen from across the water
 * arrive late, in the narration pause after the flash, as they would at that distance. Explosion and fire
 * sounds are allowed here because nobody was hurt (research.md: "Injuries: None"); they stay short.
 * Stamps use ink-stamp, only in a pause of the narration: INVESTIGATED (shot 26) lands as its sentence
 * ends; ACCEPTED (shot 29) appears in the middle of a sentence, so it has no sound.
 * The 2D card shots have their own clips and clicks (NewGlennCardAudio).
 */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, f: string, from: number, dur: number, vol: number, extra: Extra = {}) => {
    const start = Math.max(0, Math.round(from));
    c.push({ name, file: f, from: start, vol, ...extra, dur: Math.max(1, Math.min(Math.round(dur), file(f).frames, DURATION - start)) });
  };
  /** A sound from one frame to another (cut to the file's length). */
  const span = (name: string, f: string, from: number, to: number, vol: number, extra: Extra = {}) => add(name, f, from, to - from, vol, extra);
  /** A sound whose hit (or onset) lands on a frame. */
  const hit = (name: string, f: string, frame: number, vol: number, extra: Extra = {}) => add(name, f, frame - lead(f), extra.dur ?? file(f).frames, vol, extra);
  /** An ambience from one frame to another: longer than the file, it continues with a one-second crossfade. */
  const bed = (name: string, f: string, from: number, to: number, vol: number, fadeIn: number, fadeOut: number) => {
    const X = 30;
    const len = file(f).frames;
    for (let a = from, k = 0; a < to; a += len - X, k++) {
      const b = Math.min(to, a + len);
      const last = b === to;
      add(k ? `${name} (continued)` : name, f, a, b - a, vol, { fadeIn: k ? X : fadeIn, fadeOut: last ? fadeOut : X });
      if (last) break;
    }
  };

  // Levels by kind.
  const BED = 0.3; // wind and water under narration
  const PAPER = 0.24; // paper rustle
  const SET_DOWN = 0.36; // a print, a card or a tray set down on the desk (quiet files)
  const CLICK = 0.3;
  const PEN = 0.4;

  // ── May 28, 2026: a rocket that wasn't going anywhere
  bed("Night on the coast at the pad (shots 1–3)", "night-coast", at(1), beat(3, 0, 6), BED, 25, 20);
  span("Engines light (3)", "static-fire", beat(3, 0, 3) - lead("static-fire"), at(4, 8), 0.3, { fadeOut: 14 });
  hit("Blast reaches the shore, after \"exploded\" (4)", "blast-far", sentenceEnd(6) + 3, 0.22, { dur: 75, fadeOut: 45 });
  hit("Photo print slid to the edge of the desk (7)", "folder", beat(7, 0, 6), SET_DOWN);
  add("Folder fans open (8)", "pages", at(8, 8), 66, 0.2, { fadeOut: 15 });
  hit("Amber tag clipped on (9)", "click", beat(9, 0, 14), CLICK);

  // ── Three flights, one of them clean
  add("Height gauge slides up (12)", "servo", at(12, 6), 52, 0.25, { fadeIn: 5, fadeOut: 12 });
  add("Timeline strip unrolls (14)", "pages", at(14, 2), 46, PAPER, { fadeOut: 14 });
  add("First mark inked (14)", "pen", at(14, 50), 28, PEN, { fadeIn: 2, fadeOut: 8 });
  add("Two more marks (14)", "pen", beat(14, 0, 6), 34, PEN, { fadeIn: 2, fadeOut: 8 });
  [15, 16, 17].forEach((n, i) => hit(`Lamp moves to flight ${i + 1} (${n})`, "click", at(n, 2), 0.22));
  hit("Crates open (22)", "drawer", at(22, 10), SET_DOWN);
  span("Sea at the launch complex (25)", "surf", at(25), endOf(25), BED, { fadeIn: 15, fadeOut: 30 });
  hit("Pin drops on the pad (25)", "click", beat(25, 0), CLICK);

  // ── Cleared to fly again
  add("Folder opens (26)", "pages", at(26, 6), 50, PAPER, { fadeOut: 15 });
  hit("INVESTIGATED stamp, in the gap after \"failure\" (26)", "ink-stamp", sentenceEnd(39) - 2, 0.3);
  hit("Cold leak (27)", "cryo-vent", word("S40:leak") - 12, 0.2, { dur: 74, fadeIn: 5, fadeOut: 25 });
  add("Hydraulic line freezes (27)", "frost", word("S40:froze") - 12, 80, 0.3, { fadeOut: 20 });
  add("Engine loses thrust (27)", "spooldown", beat(27, 0, 4), 70, 0.2, { fadeIn: 4, fadeOut: 30 });
  add("Nine boxes ticked (28)", "pen", at(28, 8), 58, PEN, { fadeOut: 10 });
  span("Transporter rolls the rocket out (30)", "generator", at(30), endOf(30), 0.32, { fadeIn: 20, fadeOut: 30 });

  // ── The engine: elegant and slightly terrifying
  span("Engine fires on its stand (32)", "launch", at(32) - 8, at(33, 20), 0.3, { fadeOut: 25 });
  span("Seven engines together (33)", "burnup", at(33) - 6, endOf(33) + 4, 0.3, { fadeIn: 10, fadeOut: 20 });
  add("Pumps spin up (34)", "jet-spool", beat(34, 0), 110, 0.25, { fadeIn: 10, fadeOut: 35 });
  add("Preburner lights (36)", "burnup", word("S55:oxygen") - 6, 90, 0.2, { fadeIn: 4, fadeOut: 30 });
  add("Turbine spins (38)", "rat", at(38, 4), 80, 0.22, { fadeIn: 8, fadeOut: 20 });
  add("Main chamber burns (39)", "burnup", at(39, 30), 120, 0.25, { fadeIn: 15, fadeOut: 30 });
  span("Bolt burns like a sparkler (41)", "weld", word("S61:stop"), endOf(41) - 4, 0.2, { fadeIn: 6, fadeOut: 20 });
  add("Timeline strip unrolls again (44)", "pages", at(44, 2), 46, PAPER, { fadeOut: 14 });
  add("Mark: promised 2017 (44)", "pen", beat(44, 0), 28, PEN, { fadeIn: 2, fadeOut: 8 });
  add("Mark: first flight 2024 (44)", "pen", beat(44, 1), 28, PEN, { fadeIn: 2, fadeOut: 8 });
  bed("Desert wind at the test stand (45)", "wind", at(45), at(46, 6), 0.28, 20, 8);
  hit("Timer starts (45)", "click", beat(45, 0), 0.22);
  hit("Test stand explosion on the model (46)", "boom", at(46, 8), 0.14, { dur: 70, fadeOut: 30 });
  hit("Amber tag on the empty tray (47)", "click", beat(47, 0, 4), CLICK);
  bed("Desert wind, the pull-back and the hold (48–49)", "wind", at(48), endOf(49), 0.28, 25, 30);

  // ── The hotfire: a dress rehearsal with real fire
  bed("Evening wind at the pad (50–52)", "wind", at(50), endOf(52), 0.24, 20, 20);
  add("Hydraulic cylinders extend (50)", "transporter-hum", at(50, 2), 130, 0.3, { fadeIn: 6, fadeOut: 30 });
  hit("Arm lifts the rocket (51)", "groan", at(51, 8), 0.2, { dur: 110, fadeOut: 25 });
  hit("Hold-down clamps close (51)", "breaker", at(51, 86), 0.3);
  add("Frost spreads over the tanks (52)", "frost", at(52, 2), 80, 0.25, { fadeOut: 20 });
  add("Vapor vents (52)", "cryo-vent", at(52, 8), 76, 0.12, { fadeIn: 8, fadeOut: 20 });
  span("Hotfire: seven engines light (53)", "static-fire", at(53, 19) - lead("static-fire"), at(54, 10), 0.32, { fadeOut: 25 });
  span("Hotfire, seen wide (54)", "burnup", at(54) - 8, endOf(54), 0.32, { fadeIn: 10, fadeOut: 14 });
  bed("Evening wind, up the rocket to the empty nose cone (58–59)", "wind", at(58), endOf(59), 0.26, 20, 25);
  add("Photo print pulled from a folder (60)", "pages", at(60, 1), 50, PAPER, { fadeOut: 12 });
  hit("2016: explosion on the model pad (61)", "boom", word("S93:exploded") + 1, 0.12, { dur: 60, fadeOut: 25 });

  // ── Nine p.m.: the anomaly
  bed("Night on the coast before the test (64–66)", "night-coast", at(64), at(66, 32), BED, 25, 14);
  span("Engines appear to light (66)", "static-fire", at(66, 30) - lead("static-fire"), at(67, 12), 0.35, { fadeOut: 20 });
  span("Flames climb the rocket (67)", "burnup", at(67) - 8, at(68, 8), 0.35, { fadeIn: 10, fadeOut: 12 });
  span("Water at night (68)", "surf", at(68), endOf(68), 0.22, { fadeIn: 20, fadeOut: 30 });
  hit("Fireball, heard across the water in the music-only hold (68)", "blast-far", pauseIn(68).a + 3, 0.4, { dur: 130, fadeOut: 70 });
  hit("A house shakes: windows rattle (70)", "window-rattle", at(70, 15), 0.3, { dur: 120, fadeOut: 20 });
  bed("Water under the statement (71–72)", "surf", at(71), endOf(72), 0.18, 20, 30);
  hit("The letters go dark (72)", "breaker", at(72, 28), 0.28);
  hit("Second quote card laid down (74)", "folder", beat(74, 0, 8), SET_DOWN);
  add("Third card on top (75)", "flap", at(75) - 14, 75, 0.2, { fadeOut: 10 });
  hit("FAA statement slides in (76)", "folder", at(76, 10), SET_DOWN);

  // ── One pad: what was gone, what survived
  bed("First light over the burnt pad (81–82)", "wind", at(81), endOf(82), 0.28, 25, 40);
  add("Sunrise on the far side (84–85)", "dawn", at(84), 180, 0.34, { fadeIn: 30, fadeOut: 45 });
  add("Chain under load (91)", "creak-slow", at(91, 2), 110, 0.15, { fadeOut: 25 });
  bed("The burnt pad from above, the hold (92)", "wind", at(92), endOf(92), BED, 20, 30);

  // ── "Before the end of this year"
  hit("Pin on June 1 (93)", "click", at(93, 14), CLICK);
  bed("Wreckage still on the pad (96)", "wind", at(96), endOf(96), 0.28, 10, 15);
  add("Bracket drawn (97)", "pen", beat(97, 0, 6), 34, PEN, { fadeIn: 2, fadeOut: 8 });
  add("Plan drawing unrolled (98)", "pages", at(98, 2), 70, PAPER, { fadeOut: 15 });
  add("Stages slide together (100)", "servo", at(100, 8), 80, 0.25, { fadeIn: 6, fadeOut: 15 });
  hit("The joint closes (100)", "breaker", at(100, 100), 0.28);
  span("A crane stands the rocket up (100)", "winch", beat(100, 1), endOf(100), 0.2, { fadeIn: 8, fadeOut: 30 });
  hit("The old machine blows away (101)", "whoosh", beat(101, 0, 6), 0.3);
  hit("New pad piece set in place (102)", "click", at(102, 133), 0.28);
  add("The valve comes apart (107)", "servo", at(107, 38), 44, 0.25, { fadeIn: 5, fadeOut: 12 });
  add("The valve closes up and the gate turns (108)", "servo", at(108, 2), 50, 0.25, { fadeIn: 5, fadeOut: 12 });
  add("Frost races over the valve (109)", "frost", at(109, 6), 80, 0.28, { fadeOut: 20 });
  hit("The gate snaps open (109)", "breaker", beat(109, 1, 1), 0.3);
  span("The engines light behind it (109)", "launch", beat(109, 1, 3) - lead("launch"), beat(109, 1, 43), 0.15, { fadeOut: 22 });
  add("Pin moved to January 2027 (112)", "pages", beat(112, 0) - 4, 50, PAPER, { fadeOut: 14 });
  span("Bad weather at the pad (113)", "rain", at(113), endOf(113), 0.24, { fadeIn: 20, fadeOut: 30 });
  add("Rebuilding the pad (115–116)", "construction", at(115), 240, BED, { fadeIn: 20, fadeOut: 60 });
  add("Crane lifts a tower section (115)", "winch", at(115, 6), 120, 0.15, { fadeIn: 8, fadeOut: 30 });
  hit("Tray of launches slides in (117)", "drawer", beat(117, 0, 18), SET_DOWN);
  hit("Stack of paper bricks set down (118)", "folder", at(118, 60), SET_DOWN);

  // ── What we still don't know
  add("Heading written: what we don't know (120)", "pen", at(120, 58), 54, 0.45, { fadeIn: 2, fadeOut: 8 });
  hit("Checklist laid on the desk (130)", "folder", beat(130, 0, 3), SET_DOWN);

  // ── The one pad syndrome
  add("Diagnosis written in (134)", "pen", at(134, 13), 50, 0.45, { fadeIn: 2, fadeOut: 8 });
  [135, 137, 142, 145].forEach((n, i) => hit(`Symptom marker ${i + 1} set down (${n})`, "brass-tap", at(n, 12), CLICK));
  span("The pad by the sea, the pull-back (136)", "surf", at(136), endOf(136), 0.25, { fadeIn: 20, fadeOut: 30 });
  bed("The burnt pad from above (141)", "wind", at(141), endOf(141), 0.28, 20, 25);
  hit("Green sheet laid on top (148)", "folder", at(148, 39), SET_DOWN);
  bed("Empty road at night (149)", "night-coast", at(149), endOf(149), 0.28, 12, 15);
  span("Rebuild time-lapse (151)", "construction", beat(151, 0) - 4, endOf(151), 0.28, { fadeIn: 10, fadeOut: 15 });
  span("The dark shore, into the breath before the comment card (153–154)", "surf", at(153), END_HOLD.from + COMMENT_END_BREATH + 10, 0.25, { fadeIn: 15, fadeOut: 30 });
  bed("Night pad, the end card (156)", "night-coast", at(156), at(156, 240), 0.25, 30, 120);

  return c.sort((p, q) => p.from - q.from);
};
