import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, remindClicks } from "./remind";

/** One sound: file in public/soyuz11/sfx, start frame, length in frames, volume, fades (frames), loop. */
export type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

const S = 30;
const sh = shotByNumber;
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;

/**
 * The sound-effects cue list, in video order (approved 2026-12-13, library sounds only).
 * Sensitivity: nothing from the bolts firing (shot 67) to touchdown (86) except the entry burn and the parachute;
 * no explosion, alarm or hiss-of-escaping-air sounds anywhere.
 */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) => c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });
  const q = cueFrame;

  // Hook
  add("Steppe wind", "wind", 0, 8 * S, 0.12, { fadeIn: 20, fadeOut: 40 });
  add("Steppe wind (capsule)", "wind", sh(7).from, 5 * S, 0.1, { fadeIn: 15, fadeOut: 30 });

  // Second place, crew
  // All stamps use ink-stamp (its hit is 14 frames in; the short "stamp" file read as a digital click): each lands with its picture, in a pause in the narration.
  add("FIRST TO LIVE IN SPACE", "ink-stamp", beat(16, 0) - 2, S, 0.25); // no pause nearby: quieter
  add("LATE", "ink-stamp", sh(20).from + 22, S, 0.3);
  add("EARLY", "ink-stamp", beat(20, 0) + 14, S, 0.3);

  // Three seats
  add("AS DESIGNED", "ink-stamp", beat(42, 0) - 20, S, 0.3);
  add("TWICE = STANDARD", "ink-stamp", beat(46, 0) - 1, S, 0.3);
  add("NO ROOM", "ink-stamp", sh(48).from + 32, S, 0.3);

  // Twenty-three days
  add("Night launch", "launch", sh(50).from, 5 * S, 0.22, { fadeIn: 10, fadeOut: 30 });
  add("Docking", "servo", beat(51, 0) - 40, 2 * S, 0.18, { fadeOut: 15 });
  add("Hard dock", "click", beat(51, 0), S, 0.3);
  add("NO", "ink-stamp", beat(60, 0) + 14, S, 0.3);
  remindClicks().forEach((k, i) => add(`Reminder click ${i + 1}`, "click", REMIND_FROM + k, S, 0.35));

  // The ride home (no sounds at the accident)
  add("Deorbit burn", "launch", sh(65).from + 10, 3 * S, 0.1, { fadeIn: 10, fadeOut: 25 });
  add("Control room", "controlroom", sh(84).from, beat(84, 0) - sh(84).from, 0.12, { fadeIn: 10 });
  add("Entry", "burnup", sh(85).from + 4, 2 * S, 0.14, { fadeIn: 8, fadeOut: 20 });
  add("Parachute", "flap", beat(85, 1), S, 0.25);

  // The investigation
  add("Cause typed", "typewriter", q("S122:loss") - 4, 2 * S, 0.14, { fadeOut: 10 });
  add("Paperwork", "pages", sh(98).from + 2, S, 0.3);
  add("CLASSIFIED", "ink-stamp", sh(98).from + 31, S, 0.3);
  add("SECRET", "ink-stamp", q("S138:secret") - 2, S, 0.3);

  // The missing-margin syndrome
  add("Symptom 1", "pen", beat(105, 0) + 4, S, 0.25);
  add("1971: NOBODY ASKED", "ink-stamp", q("S145:1971") + 14, S, 0.3);
  [106, 107, 108, 109].forEach((n, i) => add(`Symptom ${i + 2}`, "pen", sh(n).from + 6, S, 0.25));

  // End
  add("Like", "click", q("S180:like"), S, 0.35);
  add("Subscribe", "click", q("S180:subscribe"), S, 0.35);
  add("Bell", "click", q("S181:helps"), S, 0.35);

  return c;
};
