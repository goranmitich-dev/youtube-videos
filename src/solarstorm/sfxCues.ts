import { cueFrame, shotByNumber } from "./data";
import { COMMENT_STARTS, commentWord, REMIND_FROM, remindClicks } from "./remind";

/** One sound: file in public/solarstorm/sfx, start frame, length in frames, volume, fades (frames), loop. */
export type SfxCue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

const S = 30;
const sh = shotByNumber;
/** A cue word's frame, or the fallback if the word isn't in the captions (never throws). */
const q = (cue: string, fb: number) => {
  try {
    return cueFrame(cue);
  } catch {
    return fb;
  }
};

const beat = (n: number, i: number) => sh(n).from + (sh(n).beats[i]?.at ?? 30);
const len = (n: number) => sh(n).durationInFrames;

/**
 * The sound-effects cue list, in video order. Library sounds plus two made for this video (owner's yes, 2026-12-27):
 * grid-hum (short, under the grid diagrams) and aurora-shimmer (one swell as the aurora arrives). Both are short
 * effects, not beds. No alarm sounds anywhere, no stamp.mp3.
 * The title card (8), the aurora hold (56), "A VERY BAD YEAR" (108), "BORING IS THE GOAL" (132) and the end card are music only.
 */
export const sfxCues = (): SfxCue[] => {
  const c: SfxCue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<SfxCue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });
  const card = (n: number, name: string, off = 1, vol = 0.14) => add(`${name} (${n})`, "flap", sh(n).from + off, S, vol, { fadeOut: 8 });
  const paper = (n: number, name: string, off = 0, file = "pages") => add(`${name} (${n})`, file, sh(n).from + off, 2 * S, 0.14, { fadeOut: 12 });
  const room = (n: number, to = n) => add(`Control room (${n})`, "controlroom", sh(n).from, sh(to).from + len(to) - sh(n).from, 0.05, { fadeIn: 20, fadeOut: 25, loop: true });
  const hum = (n: number, off = 6, dur = 105) => add(`Grid hum (${n})`, "grid-hum", sh(n).from + off, Math.min(dur, len(n) - off), 0.09, { fadeIn: 20, fadeOut: 40 });
  const shimmer = (n: number, off = 0, vol = 0.13) => add(`Aurora shimmer (${n})`, "aurora-shimmer", sh(n).from + off, Math.min(200, len(n) - off), vol, { fadeIn: 10, fadeOut: 40 });
  const type = (n: number, name: string) => add(`${name} (${n})`, "typewriter", sh(n).from + 6, 36, 0.11, { fadeOut: 12 });

  // Tomorrow, a little after ten
  type(1, "Clock types");
  add("Radio fades (2)", "static", sh(2).from + 84, 45, 0.07, { fadeIn: 6, fadeOut: 20 });
  card(5, "Scenario card");
  card(6, "Panel 2", sh(6).beats[0]?.at ?? 59, 0.1);
  add("Pen: pre-mortem (7)", "pen", sh(7).from + 16, 2 * S, 0.16, { fadeOut: 10 });
  // Three things leave the Sun
  card(9, "Three lanes");
  paper(19, "Forecast card", 4, "folder");
  room(19);
  // Hour zero
  type(24, "Clock types");
  add("Shortwave fades (25)", "static", sh(25).from + 50, 50, 0.08, { fadeIn: 8, fadeOut: 24 });
  add("Links switch (26)", "blips", beat(26, 0), 2 * S, 0.06, { fadeOut: 20 });
  add("Calendar flips (32)", "pages", beat(32, 0), 2 * S, 0.13, { fadeOut: 14 });
  paper(33, "Bulletin", 2, "folder");
  // The longest afternoon
  paper(35, "Binder opens", 4, "folder");
  room(35);
  hum(36);
  add("Plants start (37)", "generator", sh(37).from + 8, 50, 0.05, { fadeIn: 12, fadeOut: 24 });
  add("Line opened (40)", "breaker", sh(40).from + 24, S, 0.16);
  add("Checklist ticks (41)", "pen", sh(41).from + 24, 50, 0.12, { fadeOut: 12 });
  // Fifteen minutes of warning
  add("Readout wakes (46)", "blips", sh(46).from + 58, 50, 0.07, { fadeOut: 20 });
  add("Needle swings (47)", "servo", sh(47).from + 6, 40, 0.08, { fadeIn: 4, fadeOut: 12 });
  add("Needle locks (47)", "click", beat(47, 0), S, 0.2);
  // The sky lights up
  add("Night wind (51-55)", "wind", sh(51).from, sh(56).from - sh(51).from, 0.05, { fadeIn: 30, fadeOut: 40, loop: true });
  shimmer(52);
  shimmer(55, 10);
  // Satellites and GPS
  add("Tracking smears (64)", "static", sh(64).from + 40, 50, 0.05, { fadeIn: 10, fadeOut: 24 });
  add("Safe mode (65)", "blips", beat(65, 0), 45, 0.06, { fadeOut: 20 });
  add("GPS scatters (67)", "static", sh(67).from + 30, 45, 0.05, { fadeIn: 10, fadeOut: 24 });
  paper(68, "Dealer notice", 2, "folder");
  // The current in the ground
  [0, 7, 11, 20, 24, 33].forEach((k, i) => add(`Telegraph key ${i + 1} (74)`, "click", sh(74).from + 40 + k, S, 0.12));
  add("Tape prints (76)", "typewriter", sh(76).from + 8, 45, 0.1, { fadeOut: 12 });
  card(77, "Tag falls", Math.round(len(77) * 0.6), 0.12);
  add("Voltage sags (81)", "spooldown", sh(81).from + 70, 3 * S, 0.06, { fadeIn: 10, fadeOut: 40 });
  add("Lights go out (84)", "spooldown", sh(84).from + 10, 3 * S, 0.08, { fadeIn: 10, fadeOut: 40 });
  add("Stopwatch stops (84)", "click", beat(84, 0), S, 0.2);
  card(85, "File card");
  hum(78, 20, 150);
  hum(80, 6, 110);
  card(86, "File card");
  add("Calendar flips (91)", "pages", sh(91).from + 50, 2 * S, 0.13, { fadeOut: 14 });
  // How bad would it get?
  paper(93, "Report cover", 2, "folder");
  add("Cost (95)", "coins", sh(95).from + 10, 2 * S, 0.1, { fadeOut: 15 });
  paper(97, "Report cover", 2, "folder");
  add("Pin drawn (104)", "pen", sh(104).from + 20, 50, 0.14, { fadeOut: 10 });
  add("Regions go dark (105)", "spooldown", sh(105).from + 20, 3 * S, 0.06, { fadeIn: 10, fadeOut: 40 });
  // 2012, four fixes
  paper(112, "Quote card", 2);
  add("Invite (114)", "chime", sh(114).from + 12, 2 * S, 0.1, { fadeOut: 20 });
  room(117);
  add("Blocker in (118)", "click", q("S187:box", sh(118).from + 60), S, 0.18);
  add("Stopwatch stops (121)", "click", sh(121).from + 30, S, 0.2);
  // Replay
  add("Clock rewinds (124)", "servo", sh(124).from + 4, 45, 0.08, { fadeIn: 4, fadeOut: 14 });
  room(126);
  add("Needle locks (127)", "click", sh(127).from + 24, S, 0.18);
  hum(128);
  shimmer(129, 6, 0.11);
  add("Night wind (129)", "wind", sh(129).from, len(129), 0.05, { fadeIn: 20, fadeOut: 30, loop: true });
  add("Morning (131)", "dawn", sh(131).from, Math.min(len(131), 175), 0.07, { fadeIn: 20, fadeOut: 40 });
  room(134);

  remindClicks().forEach((k, i) => add(`Reminder click ${i + 1} (43)`, "click", REMIND_FROM + k, S, 0.35));
  const sub = q("S212:subscribe", sh(135).from + 40);
  [q("S212:like", sh(135).from + 20), sub, sub + 16].forEach((k, i) => add(`End click ${i + 1} (135)`, "click", k, S, 0.35));
  COMMENT_STARTS.forEach((k, i) => add(`Comment posted ${i + 1}`, "click", k + commentWord("comment") + 4, S, 0.3));
  return c;
};
