import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, remindClicks } from "./remind";

/** One sound: file in public/max737/sfx, start frame, length in frames, volume, fades (frames), loop. */
export type SfxCue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

const S = 30;
const sh = shotByNumber;
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;
const len = (n: number) => sh(n).durationInFrames;
/** A cue word's frame, or the fallback if the word isn't in the captions (never throws). */
const q = (cue: string, fb: number) => {
  try {
    return cueFrame(cue);
  } catch {
    return fb;
  }
};
/**
 * ink-stamp's hit is 14 frames into the file. The on-screen stamps (Stamp, Paper's stamp) land 6
 * frames after they start, so a stamp that starts at frame s needs the sound at s + 6 - 14.
 */
const stampAt = (s: number) => s + 6 - 14;
/** trim-stop's final clunk is about 44 frames into the file. */
const CLUNK = 44;

/**
 * The sound-effects cue list, in video order (narration/max737/sfx-plan.md, approved 2026-12-21).
 * Library sounds plus three made for this video: jet-spool, trim-wheel, trim-stop.
 * Sensitivity: no crash, impact, alarm, siren or stick-shaker sounds. Shots 4, 86, 107 (where each
 * flight's line ends), 87 and 108 (the people cards) and the stick-shaker shots 73 and 99 are music only.
 */
export const sfxCues = (): SfxCue[] => {
  const c: SfxCue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<SfxCue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });

  // Two new airplanes
  add("Dawn wind (1-3)", "wind", 0, sh(4).from, 0.08, { fadeIn: 30, fadeOut: 30, loop: true });
  add("Climb-out engines (3)", "jet-spool", sh(3).from, len(3), 0.06, { fadeIn: 20, fadeOut: 30 });
  add("Pen: PROJECT (10)", "pen", sh(10).from + 14, 2 * S, 0.2, { fadeOut: 10 });
  add("Order book (14)", "pages", sh(14).from, 2 * S, 0.2, { fadeOut: 10 });
  add("CHOSEN (16)", "ink-stamp", stampAt(beat(16, 0) + 4), S + 14, 0.28);

  // The promise
  [q("S26:same", sh(20).from + 20), q("S26:same#2", sh(20).from + 60), q("S26:no", sh(20).from + 100)].forEach((k, i) =>
    add(`Promise line ${i + 1} (20)`, "flap", k, S, 0.18, { fadeOut: 8 }),
  );
  add("Contract page (21)", "folder", sh(21).from, 2 * S, 0.2, { fadeOut: 10 });
  add("Nacelle slides (26)", "servo", sh(26).from + 8, 62, 0.15, { fadeIn: 4, fadeOut: 15 });
  add("FIX A $$$ (31)", "coins", sh(31).from + 2, 2 * S, 0.18);
  add("FIX B $ (31)", "coins", beat(31, 0), 2 * S, 0.14);
  add("Long name types (32)", "typewriter", q("S45:maneuvering", sh(32).from + 10), 3 * S, 0.18, { fadeOut: 15 });
  add("Trim moves (33)", "servo", q("S47:moved", sh(33).from + 20), S, 0.12, { fadeOut: 10 });
  add("Trim wheel turns (33)", "trim-wheel", q("S47:moved", sh(33).from + 20) + 4, 40, 0.08, { fadeIn: 4, fadeOut: 14 });
  add("Small wedge (37)", "servo", sh(37).from + 8, S, 0.12, { fadeOut: 10 });
  add("v1 → v2 (39)", "flap", beat(39, 0), S, 0.2, { fadeOut: 8 });
  add("Wedge grows (39)", "servo", beat(39, 0) + 4, 40, 0.12, { fadeOut: 12 });
  add("v1 stamp (41)", "ink-stamp", stampAt(beat(41, 0) + 6), S + 14, 0.28);
  add("MCAS page slides out (47)", "pages", q("S69:leave", sh(47).from + 30), 2 * S, 0.2, { fadeOut: 10 });
  add("APPROVED (47)", "ink-stamp", stampAt(beat(47, 0) + 4), S + 14, 0.28);
  add("AOA DISAGREE (49)", "blips", beat(49, 0), S, 0.12, { fadeOut: 10 });
  add("CAN WAIT (53)", "ink-stamp", stampAt(q("S78:decided", sh(53).from + 40) + 6), S + 14, 0.26);
  remindClicks().forEach((k, i) => add(`Reminder click ${i + 1} (56)`, "click", REMIND_FROM + k, S, 0.35));

  // Lion Air 610
  add("Parts box (61)", "drawer", sh(61).from + 2, 2 * S, 0.18, { fadeOut: 10 });
  const fl = q("S91:flipped", sh(66).from + 60);
  add("CUTOUT switch 1 (66)", "breaker", fl + 2, S, 0.2);
  add("CUTOUT switch 2 (66)", "breaker", fl + 7, S, 0.18);
  add("Trimming by hand (67)", "trim-wheel", sh(67).from + 6, 4 * S, 0.07, { fadeIn: 10, fadeOut: 30 });
  add("Logbook written (68)", "pen", sh(68).from + 10, 2 * S, 0.2, { fadeOut: 10 });
  add("Night hangar (71)", "construction", sh(71).from, Math.min(len(71), 6 * S), 0.06, { fadeIn: 15, fadeOut: 30 });
  add("Takeoff roll, Jakarta (72)", "jet-spool", sh(72).from, len(72), 0.12, { fadeIn: 10, fadeOut: 20 });
  // 73 (stick shaker): no sound.
  // 86, 87: music only.

  // Between the crashes
  add("Bulletin slides out (88)", "folder", sh(88).from + 2, 2 * S, 0.2, { fadeOut: 10 });
  add("Operators on the map (88)", "ping", sh(88).from + 30, 2 * S, 0.12, { fadeOut: 15 });
  add("IN WORK (90)", "blips", sh(90).from + 4, 2 * S, 0.1, { fadeOut: 15 });
  add("Trim wheel, cutaway (92)", "trim-wheel", sh(92).from + 4, Math.min(len(92), 4 * S), 0.07, { fadeIn: 10, fadeOut: 30 });
  add("Wheel strains and stops (94)", "trim-stop", sh(94).from + 50 - CLUNK, 2 * S, 0.14, { fadeOut: 6 });

  // Ethiopian 302
  add("Takeoff roll, Addis Ababa (96)", "jet-spool", sh(96).from, Math.min(len(96), 174), 0.12, { fadeIn: 10, fadeOut: 40 });
  // 99 (stick shaker): no sound.
  add("CUTOUT switches (101)", "breaker", beat(101, 0) + 6, S, 0.2);
  add("Wheel won't move (103)", "trim-stop", beat(103, 0) - CLUNK + 4, 2 * S, 0.14, { fadeOut: 6 });
  add("Switches back to NORMAL (105)", "breaker", q("S145:switched", sh(105).from + 30) + 2, S, 0.2);
  // 107, 108: music only.

  // Grounded, and the courts
  add("Report covers (109)", "folder", sh(109).from + 2, 2 * S, 0.2, { fadeOut: 10 });
  add("Countries turn red: China (110)", "flap", sh(110).from + 6, S, 0.12, { fadeOut: 8 });
  add("Countries turn red: Europe (110)", "flap", beat(110, 0), S, 0.12, { fadeOut: 8 });
  add("US turns red (111)", "flap", q("S154:march", sh(111).from + 30), S, 0.12, { fadeOut: 8 });
  add("Desert storage (112)", "wind", sh(112).from, len(112), 0.08, { fadeIn: 20, fadeOut: 25, loop: true });
  add("Top box goes gray (116)", "breaker", sh(116).from + 30, S, 0.15);
  add("Court (117)", "gavel", sh(117).from + 4, 2 * S, 0.22);
  add("$2.5 billion (117)", "coins", q("S163:billion", sh(117).from + 90) - 4, 2 * S, 0.18);
  add("BREACHED? (120)", "ink-stamp", stampAt(sh(120).from + 24), S + 14, 0.24);
  add("Plea rejected (121)", "flap", q("S168:threw", sh(121).from + 30), S, 0.15, { fadeOut: 8 });
  add("New deal (121)", "flap", q("S168:new", sh(121).from + 60), S, 0.15, { fadeOut: 8 });
  add("Dismissed (122)", "flap", q("S169:dismissed", sh(122).from + 30), S, 0.15, { fadeOut: 8 });
  add("Appeal denied (124)", "flap", q("S171:appeals", sh(124).from + 30), S, 0.15, { fadeOut: 8 });

  // What changed
  add("Taxi back into service (125)", "jet-spool", sh(125).from, len(125), 0.06, { fadeIn: 20, fadeOut: 30 });
  add("$ tags (131)", "coins", sh(131).from + 2, 2 * S, 0.15);
  add("DIAGNOSIS title (133)", "typewriter", beat(133, 0), 40, 0.15, { fadeOut: 10 });
  add("SPEC (135)", "ink-stamp", stampAt(beat(135, 0) + 4), S + 14, 0.28);
  add("Signature 1 (145)", "pen", beat(145, 0) + 6, 40, 0.2, { fadeOut: 10 });
  add("Signature 2 (145)", "pen", beat(145, 0) + 20, 40, 0.2, { fadeOut: 10 });
  [q("S208:like", sh(148).from + 30), q("S208:subscribe", sh(148).from + 60), q("S209:helps", sh(148).from + 120)].forEach((k, i) =>
    add(`End click ${i + 1} (148)`, "click", k, S, 0.35),
  );
  add("Dawn sea (149)", "surf", sh(149).from, len(149) - 10, 0.06, { fadeIn: 30, fadeOut: 60, loop: true });

  return c.sort((a, b) => a.from - b.from);
};
