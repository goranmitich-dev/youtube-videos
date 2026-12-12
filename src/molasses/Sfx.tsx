import { Audio } from "@remotion/media";
import React from "react";
import { interpolate, Sequence, staticFile } from "remotion";
import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";

const sh = (n: number) => shotByNumber(n);
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;
const S = 30;

/** One sound: file in public/molasses/sfx, start frame, length in frames, volume, fades (frames), loop. */
type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/** The sound-effects cue list, in video order. Only short sounds and ambiences, no droning beds. */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });
  const q = cueFrame;
  const len = (n: number) => sh(n).durationInFrames;
  const span = (a: number, b: number) => sh(b).from + len(b) - sh(a).from;

  // Hook
  add("Harbor morning", "harbor", 0, span(1, 2), 0.18, { fadeIn: 30, fadeOut: 15, loop: true });
  add("Date tag", "typewriter", 6, 2 * S, 0.15, { fadeOut: 8 });
  add("Crack", "tear", q("S4:splits") - 4, 2 * S, 0.3);
  add("Wave", "gush", q("S5:wave") - 16, 3 * S, 0.3, { fadeOut: 20 });
  add("Treasurer", "stamp", beat(6, 0) + 4, S, 0.4);
  add("Post-mortem form", "pages", sh(8).from + 4, S, 0.3);
  add("Title", "impact", sh(9).from + 4, 3 * S, 0.3);

  // Chapter cards
  for (const n of [10, 24, 32, 52, 62, 79, 88, 99, 112]) add(`Chapter card ${n}`, "flap", sh(n).from + 2, S, 0.4);

  // A sweet business
  for (const w of ["S14:thick", "S14:cheap", "S14:ferments"]) add(`Word ${w}`, "click", q(w), S, 0.3);
  for (const w of ["S15:ferment", "S15:distill", "S15:alcohol"]) add(`Flow ${w}`, "click", q(w), S, 0.25);
  add("Uses branch out", "whoosh", beat(13, 0) - 6, 2 * S, 0.18);
  add("Pin Cambridge", "click", q("S18:distillery"), S, 0.3);
  add("Ship horn", "shiphorn", q("S19:ship") - 10, 4 * S, 0.12, { fadeOut: 20 });
  add("Tank goes up", "construction", sh(16).from + 6, len(16), 0.12, { fadeIn: 10, fadeOut: 20 });
  for (const w of ["S22:tenements", "S22:firehouse", "S22:freight", "S22:elevated"]) add(`Label ${w}`, "click", q(w), S, 0.25);
  add("Gallons counter", "blips", sh(21).from + 4, 2 * S, 0.12, { fadeOut: 10 });

  // The treasurer
  add("Plans flip", "whoosh", q("S31:couldn't") - 6, 2 * S, 0.18);
  add("Skipped", "stamp", q("S32:check"), S, 0.4);
  add("Ship to deadline", "shiphorn", q("S34:ship") - 6, 4 * S, 0.1, { fadeOut: 20 });
  add("Water test", "gush", q("S36:fill") - 4, 3 * S, 0.12, { fadeOut: 20 });
  add("Price tag water", "coins", sh(29).from + 4, 2 * S, 0.2);
  add("Price tag molasses", "coins", q("S38:molasses") - 2, 2 * S, 0.2);
  add("Molasses floods up", "gush", beat(30, 0), 2 * S, 0.15, { fadeOut: 15 });
  for (const w of ["S42:schedule", "S43:budget", "S44:every"]) add(`Tick ${w}`, "click", q(w) + 4, S, 0.3);

  // Physics
  add("Pressure", "ping", q("S47:forty"), 2 * S, 0.2);
  add("30 psi", "ping", q("S48:thirty"), 2 * S, 0.2);
  add("Hoop pulled", "creak-slow", q("S52:two") - 10, 4 * S, 0.3, { fadeOut: 20 });
  add("1.8", "click", q("S58:one"), S, 0.3);
  add("Normal practice", "click", beat(41, 0), S, 0.3);
  for (const w of ["S61:steel", "S61:rivets", "S61:luck", "S61:days"]) add(`Margin tag ${w}`, "click", q(w), S, 0.22);
  add("Margin used up", "creak-slow", beat(42, 1), 3 * S, 0.2, { fadeOut: 20 });
  add("Brittle", "tear", q("S64:brittle"), 2 * S, 0.3);
  add("Cold", "frost", q("S64:cold") - 6, 2 * S, 0.2);
  add("Plate thins", "whoosh", q("S66:half") - 10, 2 * S, 0.15);
  add("Manhole stress", "creak-slow", q("S67:stress") - 12, 3 * S, 0.25, { fadeOut: 20 });
  add("Crack grows", "tear", sh(49).from + 2, 2 * S, 0.22);
  add("Fills leave marks", "tear", beat(50, 0), 2 * S, 0.18);
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  for (const w of ["like", "subscribe"]) {
    const k = words.indexOf(w);
    if (k >= 0) add(`Reminder click: ${w}`, "click", REMIND_FROM + REMIND_VO_DELAY + Math.round(REMIND_WORDS[k][1] * S), S, 0.6);
  }

  // The tank that talked
  add("Harbor by the tank", "harbor", sh(52).from + 30, span(52, 54) - 30, 0.12, { fadeIn: 20, fadeOut: 15, loop: true });
  add("Groaning", "creak-slow", q("S77:groaning") - 6, 5 * S, 0.35, { fadeOut: 20 });
  add("Paint", "whoosh", q("S79:painted") - 4, 2 * S, 0.2);
  for (const w of ["S81:cheap", "S81:fast", "S81:schedule"]) add(`Tick ${w}`, "click", q(w) + 4, S, 0.3);
  add("Choice", "tear", q("S82:became") - 6, 2 * S, 0.2);
  add("Reports", "pages", sh(60).from + 4, S, 0.3);
  add("Tank is fine", "stamp", q("S84:fine"), S, 0.4);

  // January 15, 1919
  add("Cold wind", "wind", sh(62).from + 34, len(62) - 20, 0.15, { fadeIn: 15, fadeOut: 20 });
  add("Weather turns", "whoosh", q("S88:climbed") - 8, 2 * S, 0.15);
  add("Fresh load", "shiphorn", sh(64).from + 4, 4 * S, 0.1, { fadeOut: 20 });
  add("Warm layer", "gush", q("S90:top") - 10, 3 * S, 0.1, { fadeOut: 20 });
  add("12:30 street", "footsteps", sh(67).from, len(67), 0.15, { fadeIn: 10, fadeOut: 10 });
  add("Rumble", "boom", q("S92:rumble") - 4, 5 * S, 0.35, { fadeOut: 30 });
  add("Rivets", "rivets", q("S93:rivets") - 6, 4 * S, 0.5, { fadeOut: 15 });
  add("Split", "burst", q("S94:split") - 4, 3 * S, 0.45);
  add("Panels fly", "impact", sh(70).from + 10, 3 * S, 0.4);
  add("El buckles", "impact", q("S96:buckled") - 4, 3 * S, 0.4);
  add("Molasses rises", "flood", sh(72).from, len(72) + 10, 0.35, { fadeIn: 6 });
  add("Wave", "flood", sh(73).from, len(73), 0.3, { fadeOut: 20 });
  add("Wave crosses street", "gush", sh(74).from, len(74), 0.3, { fadeOut: 10 });
  add("Buildings knocked", "impact", sh(75).from + 8, 3 * S, 0.3);
  add("Firehouse", "impact", q("S100:crushed"), 3 * S, 0.35);

  // Stuck
  add("Gray wind", "wind", sh(81).from, len(81), 0.15, { fadeIn: 15, fadeOut: 15 });
  add("Corn syrup", "gush", q("S110:corn") - 6, 3 * S, 0.1, { fadeOut: 20 });
  add("Trap", "creak-slow", q("S112:trap") - 4, 3 * S, 0.15, { fadeOut: 20 });
  add("Search wind", "wind", sh(85).from, len(85), 0.12, { fadeIn: 15, fadeOut: 15 });
  add("Fireboat hose", "gush", q("S115:fireboat") - 10, 3 * S, 0.15, { fadeOut: 15 });
  add("Brown harbor", "harbor", sh(87).from, len(87), 0.15, { fadeIn: 10, fadeOut: 10 });

  // Who's to blame?
  add("A bomb?", "whoosh", beat(88, 0) - 6, 2 * S, 0.18);
  add("Munitions", "click", q("S119:munitions"), S, 0.25);
  add("Not true", "stamp", q("S120:true"), S, 0.45);
  add("119 dots", "blips", sh(91).from + 2, 2 * S, 0.15, { fadeOut: 10 });
  add("Court papers", "pages", sh(92).from + 4, S, 0.3);
  add("Pages pile up", "pages", sh(95).from + 4, 2 * S, 0.25);
  add("It wasn't", "click", beat(96, 0), S, 0.3);
  add("No bomb", "stamp", beat(97, 0) + 4, S, 0.45);
  add("Damages", "coins", q("S131:six"), 2 * S, 0.25);

  // Diagnosis
  for (const w of ["S135:one", "S140:two", "S144:three", "S147:four", "S153:five"]) add(`Row ${w}`, "typewriter", q(w) + 6, S, 0.15, { fadeOut: 8 });
  add("NO button", "click", beat(101, 0), S, 0.3);
  add("Few days", "click", q("S142:few"), S, 0.25);
  add("Safety bends", "creak-slow", q("S146:bend") - 6, 3 * S, 0.25, { fadeOut: 20 });
  add("Paint roller", "whoosh", beat(107, 0), 2 * S, 0.2);
  add("Warm day", "whoosh", q("S157:warm") - 6, 2 * S, 0.12);
  add("Back at the tank", "harbor", sh(111).from, len(111), 0.12, { fadeIn: 15, fadeOut: 15 });

  // What changed
  add("Seal", "stamp", sh(112).from + 48, S, 0.4);
  add("Filed with the city", "pages", q("S163:city") - 4, S, 0.3);
  add("Approved", "stamp", q("S164:normal"), S, 0.4);

  // Summer park and end
  add("Summer harbor", "surf", sh(115).from, span(115, 118), 0.16, { fadeIn: 30, fadeOut: 30, loop: true });
  for (const cue of ["S170:like", "S170:subscribe", "S171:help"]) add(`End click: ${cue}`, "click", q(cue), S, 0.6);
  return c.sort((a, b) => a.from - b.from);
};

export const MolSfx: React.FC<{ endFrame: number }> = ({ endFrame }) => (
  <>
    {sfxCues()
      .filter((q) => q.from < endFrame && q.dur > 0)
      .map((q, i) => (
        <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
          <Audio
            src={staticFile(`molasses/sfx/${q.file}.mp3`)}
            loop={q.loop}
            volume={(f) =>
              q.vol *
              (q.fadeIn ? interpolate(f, [0, q.fadeIn], [0, 1], { extrapolateRight: "clamp" }) : 1) *
              (q.fadeOut ? interpolate(f, [q.dur - q.fadeOut, q.dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1)
            }
          />
        </Sequence>
      ))}
  </>
);
