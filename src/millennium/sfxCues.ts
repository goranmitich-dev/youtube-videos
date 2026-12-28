import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, remindClicks } from "./remind";

/** One sound: file in public/millennium/sfx, start frame, length in frames, volume, fades (frames), loop. */
export type SfxCue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

const S = 30;
const sh = shotByNumber;
const len = (n: number) => sh(n).durationInFrames;
/** A cue word's frame, or the fallback if the word isn't in the captions (never throws). */
const q = (cue: string, fb: number) => {
  try {
    return cueFrame(cue);
  } catch {
    return fb;
  }
};
/** Stamps land 6 frames after their cue; ink-stamp's hit is 14 frames into the file. */
const STAMP = -8;

/**
 * The sound-effects cue list, in video order. Library sounds only (copied from earlier videos; see ASSETS.md).
 * Nobody was hurt, so there is no sensitivity gap, but no crash or collapse sounds: the tower never falls.
 */
export const sfxCues = (): SfxCue[] => {
  const c: SfxCue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<SfxCue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });

  // 950 piles, and none reached rock
  add("Piles go in", "construction", sh(1).from + 14, 108, 0.07, { fadeIn: 10, fadeOut: 20 });
  add("Gold line at the tips", "folder", sh(2).from + (sh(2).beats[0]?.at ?? 63) + 2, S, 0.14);
  add("Falling through the clay", "whoosh", sh(3).from + 4, S, 0.07);
  add("Rock", "folder", q("S3:hundred", sh(3).from + 42) + 4, S, 0.16);
  add("Pen: tick", "pen", q("S4:knew", sh(4).from + 15) - 2, S, 0.16, { fadeOut: 12 });
  add("Pen: 1 IN + 5 IN", "pen", q("S5:sink", sh(4).from + 81) - 6, 40, 0.16, { fadeOut: 10 });
  add("Move-in page", "flap", q("S6:moved", sh(5).from + 64) - 10, S, 0.12, { fadeOut: 10 });
  add("Gauge overflows", "whoosh", sh(5).from + (sh(5).beats[0]?.at ?? 95) - 2, 2 * S, 0.12);
  add("Sixteen inches down", "groan", sh(6).from, 50, 0.08, { fadeIn: 6, fadeOut: 20 });
  add("Leaning creak", "creak-slow", sh(6).from + (sh(6).beats[0]?.at ?? 45), 3 * S, 0.1, { fadeOut: 30 });
  add("Faster", "whoosh", q("S10:faster", sh(7).from + 82) - 6, S, 0.1);
  add("SAFE", "ink-stamp", q("S11:safe", sh(8).from + 41) + STAMP, S, 0.28);
  add("City at dusk", "nightstreet", sh(9).from, len(9), 0.08, { fadeIn: 20, fadeOut: 25 });

  // The ground under San Francisco
  add("Old waterfront", "harbor", sh(12).from, len(12), 0.07, { fadeIn: 20, fadeOut: 25 });
  [1830, 1895, 1981, 2124].forEach((f, i) => add(`Layer ${i + 1}`, "whoosh", f - 6, S, 0.07));
  add("Bedrock", "folder", 2289, S, 0.14);
  add("Press", "folder", 2515, S, 0.16);
  add("Water squeezed", "drip", 2650, 3 * S, 0.1, { fadeOut: 20 });
  add("Years flip", "pages", 2815, 2 * S, 0.12, { fadeOut: 10 });
  add("Driving piles A", "construction", 3035, 50, 0.07, { fadeIn: 6, fadeOut: 12 });
  add("Driving piles B", "construction", 3151, 35, 0.07, { fadeIn: 6, fadeOut: 12 });
  [3301, 3324, 3365].forEach((f, i) => add(`Ledger tick ${i + 1}`, "pen", f, S, 0.12, { fadeOut: 12 }));

  // A six-inch promise
  add("Tower goes up", "construction", sh(29).from, len(29), 0.07, { fadeIn: 10, fadeOut: 20 });
  add("Concrete is heavy", "folder", sh(33).from + 34, S, 0.16);
  add("Pile forest", "construction", sh(35).from + 43, 180, 0.07, { fadeIn: 10, fadeOut: 25 });
  add("Report opens", "pages", sh(36).from + 50, S, 0.12);
  add("Calculation", "typewriter", sh(37).from + 2, 3 * S, 0.08, { fadeOut: 15 });
  add("= ~6 INCHES", "ink-stamp", sh(38).from + 47 + STAMP, S, 0.26);
  add("Built to take it", "chime", sh(40).from + 5, 2 * S, 0.08);

  // Six inches before move-in
  add("Survey", "blips", sh(43).from + 18, S, 0.08, { fadeOut: 10 });
  add("Already six", "chime", sh(43).from + 108, 2 * S, 0.1);
  add("Crack gauges", "blips", sh(49).from + 119, 106, 0.07, { fadeOut: 15 });
  add("Letter to the city", "folder", sh(50).from, S, 0.14);
  add("Years go by", "flap", sh(52).from + 6, 2 * S, 0.1, { fadeOut: 10 });
  remindClicks().forEach((k, i) => add(`Reminder click ${i + 1}`, "click", REMIND_FROM + k, S, 0.35));

  // Sinking and leaning
  add("Story breaks", "flap", sh(54).from + 4, S, 0.12);
  add("Slab tips", "creak-slow", q("S70:tilted", sh(56).from + 40), 4 * S, 0.1, { fadeOut: 30 });
  add("Dig next door", "pump", sh(63).from, len(63), 0.07, { fadeIn: 10, fadeOut: 20, loop: true });
  add("Pile wall drilled", "construction", sh(66).from + 20, len(66) - 30, 0.07, { fadeIn: 15, fadeOut: 25 });
  add("To court", "gavel", q("S85:court", sh(69).from + 30) - 6, S, 0.16);
  add("Lawyers", "coins", q("S88:lawyers", sh(70).from + 100), S, 0.12);

  // Is it safe in an earthquake?
  add("Seismic model", "groan", sh(74).from + 40, len(74) - 60, 0.07, { fadeIn: 30, fadeOut: 40 });
  add("YES", "ink-stamp", q("S93:yes", sh(75).from + 40) + STAMP, S, 0.28);
  add("Napa sensors", "blips", sh(78).from + 20, 2 * S, 0.07, { fadeOut: 10 });
  add("Not the piles", "chime", q("S98:piles", sh(79).from + 80), 2 * S, 0.08);
  add("Water out", "drip", sh(82).from + 10, 3 * S, 0.09, { fadeOut: 20 });

  // The fix that made it worse
  add("Years of design", "pages", sh(84).from + 10, 2 * S, 0.12, { fadeOut: 10 });
  add("52 new piles", "blips", sh(86).from + 60, 2 * S, 0.07, { fadeOut: 10 });
  add("Drilling down", "construction", q("S108:all", sh(86).from + 210), 60, 0.07, { fadeIn: 8, fadeOut: 15 });
  add("Jacks", "servo", q("S110:collar", sh(88).from + 40) + 30, 2 * S, 0.1, { fadeOut: 15 });
  add("Clever detail", "chime", q("S112:clever", sh(90).from + 20), 2 * S, 0.08);
  add("Something strange", "ping", q("S116:strange", sh(94).from + 60), S, 0.08);
  add("Dial swings", "servo", q("S119:pace", sh(97).from + 100) - 20, 2 * S, 0.08, { fadeOut: 10 });
  add("Drilling by the slab", "construction", sh(99).from, len(99), 0.08, { fadeIn: 10, fadeOut: 20 });
  add("PAUSED", "ink-stamp", q("S122:paused", sh(100).from + 120) + STAMP, S, 0.28);
  add("City letter", "folder", sh(101).from + 4, S, 0.14);
  add("NOT IN THE BROCHURE", "ink-stamp", q("S127:brochure", sh(104).from + 40) + STAMP, S, 0.24);

  // Eighteen piles
  add("Plan changed", "pen", q("S129:changed", sh(106).from + 20), S, 0.16, { fadeOut: 10 });
  add("Circle 18", "pen", q("S132:eighteen", sh(109).from + 20), S, 0.16, { fadeOut: 10 });
  add("APPROVED", "ink-stamp", q("S134:approved", sh(111).from + 30) + STAMP, S, 0.28);
  add("Jacks load up", "servo", q("S136:loaded", sh(112).from + 30), 3 * S, 0.1, { fadeOut: 20 });
  add("Same on Mission", "servo", q("S138:same", sh(114).from + 20), 2 * S, 0.08, { fadeOut: 15 });
  add("Last load", "folder", q("S140:last", sh(116).from + 20), S, 0.14);
  add("It worked", "chime", q("S141:worked", sh(117).from + 20), 2 * S, 0.1);

  // Where it stands now
  add("Monitoring reports", "pages", sh(119).from + 10, 2 * S, 0.1, { fadeOut: 10 });
  add("Prize", "chime", q("S153:prize", sh(128).from + 20), 2 * S, 0.1);

  // The six-inch syndrome
  add("Pen: syndrome", "pen", q("S155:syndrome", sh(129).from + 20), 2 * S, 0.2);
  [130, 133, 137, 140].forEach((n, i) => add(`Symptom ${i + 1}`, "pen", sh(n).from + 12, 2 * S, 0.16, { fadeOut: 15 }));
  add("FACT", "ink-stamp", q("S160:fact", sh(131).from + 30) + STAMP, S, 0.28);
  add("Lean bar", "whoosh", q("S176:seven", sh(141).from + 30) - 6, S, 0.1);

  // Thanks for watching
  add("Like", "click", q("S181:like", sh(144).from + 20), S, 0.35);
  add("Subscribe", "click", q("S181:subscribe", sh(144).from + 50), S, 0.35);
  add("Helps", "click", q("S182:helps", sh(144).from + 80), S, 0.35);
  add("Night city", "nightstreet", sh(145).from, len(145), 0.06, { fadeIn: 30, fadeOut: 70 });

  return c.sort((a, b) => a.from - b.from);
};
