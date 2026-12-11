import { Audio } from "@remotion/media";
import React from "react";
import { interpolate, Sequence, staticFile } from "remotion";
import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";

const sh = (n: number) => shotByNumber(n);
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;
const S = 30;

/** One sound: file in public/surfside/sfx, start frame, length in frames, volume, fades (frames), loop. */
type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/** The sound-effects cue list, in video order. Only short sounds and ambiences, no droning beds. */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });
  const q = cueFrame;

  // Hook
  add("Dawn surf", "surf", 0, sh(2).from + 10, 0.22, { fadeIn: 30, fadeOut: 20, loop: true });
  add("Plan card", "whoosh", sh(2).from + 2, 2 * S, 0.2);
  add("Timeline runs back", "whoosh", sh(5).from + 4, 2 * S, 0.2);
  add("Bars", "click", beat(5, 0), S, 0.35);
  add("Report", "pages", sh(7).from + 4, S, 0.35);
  add("Form", "pages", sh(8).from + 2, S, 0.3);
  add("Pen", "typewriter", beat(8, 0), S, 0.15, { fadeOut: 8 });
  add("Title", "impact", sh(9).from + 4, 3 * S, 0.3);

  // A building on columns
  add("Chapter card", "flap", sh(10).from + 2, S, 0.4);
  add("Floors go up", "construction", sh(10).from + 30, sh(10).durationInFrames, 0.12, { fadeIn: 10, fadeOut: 20 });
  add("Labels", "click", sh(11).from + 20, S, 0.3);
  add("No beams", "stamp", beat(12, 0) + 4, S, 0.35);
  add("Bubble 1", "click", sh(14).from + 6, S, 0.3);
  add("Bubble 2", "click", beat(14, 0), S, 0.3);
  add("Bubble 3", "click", beat(14, 1), S, 0.3);
  add("Pool deck", "surf", sh(15).from, sh(15).durationInFrames, 0.12, { fadeIn: 15, fadeOut: 15 });
  add("Push in", "whoosh", sh(18).from + 6, 2 * S, 0.2);
  add("Section", "ping", beat(18, 0) + 4, 2 * S, 0.2);

  // The safety margin
  add("Cracks", "tear", sh(20).from + 10, 2 * S, 0.2);
  add("Failure label", "click", beat(21, 0), S, 0.3);
  add("Not +10%", "stamp", sh(23).from + 6, S, 0.4);
  add("Icons drop", "click", sh(24).from + 20, S, 0.3);
  add("Design check", "stamp", sh(25).from + 30, S, 0.4);
  add("Dots", "blips", sh(26).from + 6, 2 * S, 0.15, { fadeOut: 10 });
  add("Blueprint", "pages", sh(28).from + 2, S, 0.3);
  add("Gauge drops", "servo", beat(30, 0), 2 * S, 0.2, { fadeOut: 10 });
  add("Bars fade", "click", beat(31, 0), S, 0.3);
  add("APPROVED?", "pages", sh(33).from + 2, S, 0.3);
  add("Empty drawer", "drawer", sh(34).from, 2 * S, 0.4);
  add("Rule card", "pages", sh(35).from + 2, S, 0.3);
  add("Quote", "chime", sh(37).from + 4, 2 * S, 0.2);

  // Forty years of small additions
  add("Chapter card", "flap", sh(38).from + 2, S, 0.4);
  add("Planters", "stones", sh(39).from + 4, 2 * S, 0.25, { fadeOut: 15 });
  add("NOT ON THE DRAWINGS", "stamp", sh(40).from + 8, S, 0.45);
  add("Calendar", "flap", sh(41).from + 2, S, 0.3);
  add("Layers", "stones", sh(42).from + 4, 2 * S, 0.2, { fadeOut: 15 });
  add("Water drop", "drip", sh(44).from, 2 * S, 0.5, { fadeOut: 10 });
  add("Cycle 1", "click", sh(45).from + 4, S, 0.3);
  add("Cycle 2", "click", sh(46).from + 4, S, 0.3);
  add("Cycle 3", "click", sh(47).from + 4, S, 0.3);
  add("2018 report", "pages", sh(49).from + 4, S, 0.35);
  add("Rain pools", "drip", beat(49, 0), 3 * S, 0.35, { fadeOut: 15 });
  add("Exponentially", "ping", q("S71:exponentially"), 2 * S, 0.25);
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  for (const w of ["like", "subscribe"]) {
    const k = words.indexOf(w);
    if (k >= 0) add(`Reminder click: ${w}`, "click", REMIND_FROM + REMIND_VO_DELAY + Math.round(REMIND_WORDS[k][1] * S), S, 0.6);
  }

  // The repair that was coming
  add("Chapter card", "flap", sh(53).from + 2, S, 0.4);
  add("Price tag", "coins", sh(53).from + 40, 2 * S, 0.3);
  add("Checklist", "pages", sh(54).from + 2, S, 0.3);
  add("Agenda", "pages", sh(55).from + 2, S, 0.3);
  add("Next year", "whoosh", sh(56).from + 60, 2 * S, 0.2);
  add("NOT YET", "stamp", sh(57).from + 40, S, 0.5);
  add("Letter", "pages", sh(58).from + 2, S, 0.35);
  add("$15 million", "coins", beat(58, 0), 2 * S, 0.3);
  add("Roof", "click", sh(60).from + 10, S, 0.3);
  add("Recertification", "click", beat(60, 0), S, 0.3);
  add("NOT STARTED", "stamp", beat(60, 1) + 6, S, 0.4);

  // Three weeks
  add("Chapter card", "flap", sh(61).from + 2, S, 0.4);
  add("Planter crack", "tear", sh(63).from + 20, 2 * S, 0.15);
  add("Gate", "servo", sh(64).from + 30, 2 * S, 0.2, { fadeOut: 10 });
  add("Neighbors", "click", beat(67, 0), S, 0.3);
  add("Garage water", "gush", sh(69).from + 10, sh(69).durationInFrames - 10, 0.15, { fadeIn: 20, fadeOut: 25, loop: true });
  add("Drip", "drip", sh(72).from + 10, beat(72, 0) - sh(72).from - 10, 0.45, { fadeOut: 10 });
  add("Faucet", "gush", beat(72, 0), sh(72).durationInFrames - (beat(72, 0) - sh(72).from), 0.18, { fadeIn: 10, fadeOut: 20 });
  add("Ticket 1", "pages", sh(73).from + 4, S, 0.3);
  add("Ticket 2", "pages", beat(73, 0), S, 0.3);
  add("Ticket 3", "pages", beat(73, 1), S, 0.3);

  // The night and the search: kept nearly silent on purpose (music only, a few soft card sounds)
  add("Night air", "nightstreet", sh(75).from, sh(75).durationInFrames, 0.08, { fadeIn: 30, fadeOut: 30 });
  add("Map pins", "ping", sh(88).from + 20, 2 * S, 0.15);
  add("Calendar", "flap", sh(89).from + 4, S, 0.25);

  // The investigation
  add("Chapter card", "flap", sh(93).from + 2, S, 0.4);
  add("Scenarios", "blips", sh(94).from + 4, 2 * S, 0.15, { fadeOut: 10 });
  add("Jacks", "servo", sh(95).from + 20, 3 * S, 0.2, { fadeOut: 15 });
  add("Salt bath", "drip", sh(96).from, 2 * S, 0.3, { fadeOut: 10 });
  add("Press", "servo", q("S133:six") - 6, 3 * S, 0.25, { fadeOut: 15 });
  add("Tear", "tear", q("S133:tore"), 2 * S, 0.25);
  add("Ruled out", "pages", sh(99).from + 2, S, 0.3);
  for (const n of [100, 101, 102]) add(`Cross ${n}`, "stamp", sh(n).from + 8, S, 0.35);
  add("No trigger", "stamp", sh(104).from + 14, S, 0.35);

  // The thin-margin syndrome
  add("Chapter card", "flap", sh(106).from + 2, S, 0.4);
  for (const n of [107, 109, 111, 114, 116]) add(`Slot ${n}`, "click", sh(n).from + 4, S, 0.4);
  add("2 in", "click", sh(110).from + 4, S, 0.3);
  add("2 bars", "click", q("S151") - 2, S, 0.3);
  add("No records", "drawer", q("S152") - 2, 2 * S, 0.3);
  add("Planters", "stones", sh(112).from, S, 0.2, { fadeOut: 8 });
  add("Palms", "click", q("S156") - 2, S, 0.3);
  add("Pavers", "stones", q("S157") - 2, S, 0.2, { fadeOut: 8 });
  add("Stain", "drip", sh(115).from, 2 * S, 0.3, { fadeOut: 10 });
  add("Ticket gate", "pages", q("S168:gate") - 2, S, 0.25);
  add("Ticket planter", "pages", q("S168:planter") - 2, S, 0.25);
  add("Ticket leak", "pages", q("S168:leak") - 2, S, 0.25);
  add("Code line", "ping", beat(118, 0), 2 * S, 0.2);

  // What changed
  add("Law", "pages", sh(120).from + 2, S, 0.35);
  add("Inspections", "click", q("S173:thirty"), S, 0.3);
  add("Jar fills", "coins", sh(122).from + 20, 2 * S, 0.25);
  add("PAID", "stamp", q("S174:report") + 12, S, 0.4);
  add("IN PROGRESS", "stamp", sh(123).from + 14, S, 0.4);

  // End
  add("Sunrise surf", "surf", sh(124).from, sh(125).from + sh(125).durationInFrames - sh(124).from, 0.2, { fadeIn: 30, fadeOut: 30, loop: true });
  for (const cue of ["S179:like", "S179:subscribe", "S180:help"]) add(`End click: ${cue}`, "click", q(cue), S, 0.6);
  return c.sort((a, b) => a.from - b.from);
};

export const SurfSfx: React.FC<{ endFrame: number }> = ({ endFrame }) => (
  <>
    {sfxCues()
      .filter((q) => q.from < endFrame && q.dur > 0)
      .map((q, i) => (
        <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
          <Audio
            src={staticFile(`surfside/sfx/${q.file}.mp3`)}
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
