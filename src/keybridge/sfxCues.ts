import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, remindClicks } from "./remind";

/** One sound: file in public/keybridge/sfx, start frame, length in frames, volume, fades (frames), loop. */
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
/** Stamps land 6 frames after their cue; ink-stamp's hit is 14 frames into the file. */
const STAMP = -8;

/**
 * The sound-effects cue list, in video order. Library sounds only (sfx-plan.md); the two optional new
 * sounds were not made. Sensitivity: nothing from the impact (shot 91) to the end of shot 100: no crash,
 * collapse, impact, alarm or siren sounds anywhere.
 */
export const sfxCues = (): SfxCue[] => {
  const c: SfxCue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<SfxCue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });

  // Hook: night river, the lights go out
  add("Night harbor", "harbor-long", 0, sh(4).from, 0.1, { fadeIn: 20, fadeOut: 30, loop: true });
  add("Lights out (shot 3)", "breaker", beat(3, 0), S, 0.3);
  add("Engine winds down (shot 3)", "spooldown", beat(3, 0) + 4, 4 * S, 0.1, { fadeOut: 30 });
  add("Pen: KEY BRIDGE", "pen", q("S13:postmortem", sh(12).from + 20) - 2, 2 * S, 0.2);

  // The bridge, the ships
  add("Port works", "construction", sh(29).from, len(29), 0.07, { fadeIn: 15, fadeOut: 20 });
  add("REBUILT · SAME DESIGN", "ink-stamp", q("S43:exactly", sh(38).from + 30) + STAMP, S, 0.28);
  add("GRANDFATHERED (43)", "ink-stamp", q("S48:grandfathered", sh(43).from + 30) + STAMP, S, 0.28);
  add("NOT PERFORMED (46)", "ink-stamp", q("S52:never", sh(46).from + 30) + STAMP, S, 0.28);
  add("Pen: THE BRIDGE", "pen", q("S54:first", sh(48).from + 20), 2 * S, 0.2);
  remindClicks().forEach((k, i) => add(`Reminder click ${i + 1}`, "click", REMIND_FROM + k, S, 0.35));

  // The day before
  add("Harbor by day", "harbor", sh(51).from, len(51), 0.08, { fadeIn: 15, fadeOut: 20 });
  add("Blackout: damper", "breaker", q("S59:damper", sh(53).from + 40), S, 0.28);
  add("Generator starves", "sputter", q("S60:fuel", sh(54).from + 20), 3 * S, 0.12, { fadeOut: 20 });
  add("Blackout: generator", "breaker", q("S60:down", sh(54).from + 60), S, 0.28);
  add("Switch transformers", "servo", q("S62:switched", sh(56).from + 20) - 6, 2 * S, 0.12, { fadeOut: 15 });
  add("Breaker closes", "breaker", q("S62:switched", sh(56).from + 20) + 24, S, 0.22);
  add("Pumps running", "pump", sh(60).from, sh(63).from - sh(60).from, 0.06, { fadeIn: 20, loop: true });
  add("Flushing pump", "pump", sh(63).from, q("S69:blackout", sh(63).from + 60) - sh(63).from + 10, 0.06, { fadeOut: 10, loop: true });

  // The night
  add("Tug horn", "shiphorn", sh(72).from + 10, 5 * S, 0.1, { fadeOut: 30 });
  add("Blackout #1", "breaker", beat(74, 0), S, 0.32);
  add("Engine shuts down", "spooldown", q("S85:shuts", sh(75).from + 40) - 10, 4 * S, 0.12, { fadeOut: 30 });
  add("HV breaker closed", "breaker", q("S88:closes", sh(77).from + 30), S, 0.22);
  add("LV breaker closed", "breaker", q("S88:closes", sh(77).from + 30) + 24, S, 0.22);
  add("Radio to tugs", "static", sh(80).from + 6, 2 * S, 0.1, { fadeOut: 10 });
  add("Radio to dispatcher", "static", sh(81).from + 6, 2 * S, 0.1, { fadeOut: 10 });
  add("Fuel runs short", "sputter", q("S94:short", sh(82).from + 30), 3 * S, 0.12, { fadeOut: 20 });
  add("Blackout #2", "breaker", beat(82, 0), S, 0.32);
  add("Anchor ordered", "winch", q("S96:orders", sh(83).from + 20), 2 * S, 0.1, { fadeIn: 6, fadeOut: 20 });
  // Shots 91–100: no sound effects (music only).

  // The investigation
  add("Contact lost", "arc", sh(109).from + 40, S, 0.12, { fadeOut: 10 });
  add("Thermal camera", "blips", beat(112, 0), 2 * S, 0.12, { fadeOut: 10 });
  add("NOT IN THE MAINTENANCE PLAN", "ink-stamp", q("S130:maintenance", sh(113).from + 80) + STAMP, S, 0.28);
  [0, 25, 50].forEach((d, i) => add(`Map dots ${i + 1}`, "ping", sh(129).from + 10 + d, S, 0.08));
  add("Letters go out", "flap", sh(131).from + 6, 2 * S, 0.12, { fadeOut: 10 });

  // Diagnosis
  add("GRANDFATHERED (138)", "ink-stamp", q("S162:grandfathered", sh(138).from + 30) + STAMP, S, 0.28);
  add("AS IT WAS", "ink-stamp", q("S163:as", sh(139).from + 60) + STAMP, S, 0.24);

  // What changed
  add("Salvage", "construction", sh(151).from, len(151), 0.06, { fadeIn: 15, fadeOut: 20 });
  add("Settlements", "coins", q("S182:hundred", sh(152).from + 30), S, 0.14);
  add("Court", "gavel", q("S183:still", sh(153).from + 20) - 10, S, 0.16);
  add("Like", "click", q("S188:like", sh(158).from + 20), S, 0.35);
  add("Subscribe", "click", q("S188:subscribe", sh(158).from + 50), S, 0.35);
  add("Helps", "click", q("S189:helps", sh(158).from + 80), S, 0.35);
  add("Dawn", "dawn", sh(159).from, len(159), 0.1, { fadeIn: 30, fadeOut: 70, loop: true });

  return c.sort((a, b) => a.from - b.from);
};
