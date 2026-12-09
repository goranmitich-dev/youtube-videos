import { Audio } from "@remotion/media";
import React from "react";
import { interpolate, Sequence, staticFile } from "remotion";
import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";

const sh = (n: number) => shotByNumber(n);
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;
const S = 30;

/** One sound: file in public/aiteam/sfx, start frame, length in frames, volume, fades (frames), loop. */
type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/** The sound-effects cue list, in video order. No droning beds: short ambiences only, under the narration. */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });

  // Hook
  add("Blog card", "folder", sh(1).from + 8, S, 0.4);
  add("NEURALESE stamp", "stamp", beat(2, 1), S, 0.5);
  add("Digits dissolve", "blips", beat(2, 1) + 26, 2 * S, 0.25, { fadeOut: 10 });
  for (let i = 0; i < 3; i++) add(`Question ${i + 1}`, "click", i === 0 ? sh(3).from + 8 : beat(3, i - 1), S, 0.35);
  add("Night city", "static", sh(4).from, 2 * S, 0.15, { fadeIn: 10, fadeOut: 15 });
  for (let i = 0; i < 5; i++) add(`Evidence ${i + 1}`, "stamp", beat(6, i) + 4, S, 0.35);
  add("Chain locks", "click", sh(7).from + 30, S, 0.5);
  add("Links light up", "whoosh", sh(8).from + 6, 2 * S, 0.3);
  add("Title", "impact", sh(9).from + 4, 3 * S, 0.35);

  // Before
  add("Agent acts", "servo", beat(11, 0) + 4, S, 0.35);
  for (const w of ["flight", "invoice", "code", "ships"]) add(`Task: ${w}`, "click", cueFrame(`S23:${w}`) + 4, S, 0.35);
  add("Message sent", "whoosh", beat(13, 0), 2 * S, 0.25);
  add("Chat log", "typewriter", sh(16).from + 6, 2 * S, 0.25, { fadeOut: 10 });
  add("Price tags", "coins", beat(16, 1), 2 * S, 0.35);
  add("Into the model", "whoosh", sh(18).from, 2 * S, 0.3);
  add("Translation crossed out", "stamp", beat(19, 0) + 4, S, 0.4);
  add("Paper", "pages", sh(20).from + 4, S, 0.4);
  add("NEURALESE", "blips", sh(22).from + 10, 2 * S, 0.25, { fadeOut: 10 });
  add("Footnote", "pages", sh(23).from + 4, S, 0.35);
  add("APPROVED", "stamp", beat(24, 0) + 16, S, 0.5);
  add("Window fogs", "whoosh", sh(28).from + 20, 2 * S, 0.25);

  // Month zero
  add("Chapter card", "flap", sh(29).from + 2, S, 0.4);
  add("Toggle ON", "click", beat(29, 1), S, 0.55);
  add("Banks switch", "ping", sh(31).from + 6, 2 * S, 0.3);
  add("Logistics switch", "ping", beat(31, 0) + 4, 2 * S, 0.3);
  add("Insurers switch", "ping", beat(31, 1) + 4, 2 * S, 0.3);
  add("All green", "chime", sh(33).from + 8, 2 * S, 0.3);

  // Week one
  add("Chapter card", "flap", sh(35).from + 2, S, 0.4);
  add("Hidden price passes", "blips", beat(36, 1), 2 * S, 0.3, { fadeOut: 10 });
  add("Study", "pages", sh(37).from + 2, S, 0.35);
  for (let i = 0; i < 4; i++) add(`Monitor OK ${i + 1}`, "click", beat(38, 1) + i * 6, S, 0.3);
  add("Codebook", "pages", beat(40, 0), S, 0.35);
  add("Wharton", "pages", beat(43, 0), S, 0.35);
  add("Gavel", "stamp", sh(44).from + 12, S, 0.5);

  // Week three
  add("Chapter card", "flap", sh(47).from + 2, S, 0.4);
  add("Live database crumbles", "impact", sh(48).from + 52, 3 * S, 0.45);
  add("Backups crumble", "impact", beat(48, 0) + 2, 3 * S, 0.4);
  add("Stopwatch", "blips", beat(48, 1), 2 * S, 0.25, { fadeOut: 8 });
  add("Headline", "folder", beat(49, 0), S, 0.4);
  add("PAUSE pressed", "breaker", beat(51, 0) + 4, 2 * S, 0.45);
  add("Fleet dims", "spooldown", sh(52).from + 2, 2 * S, 0.3, { fadeOut: 10 });
  for (let i = 0; i < 4; i++) add(`A+ ${i + 1}`, "stamp", sh(54).from + (i < 3 ? 6 + i * 12 : beat(54, 0) - sh(54).from), S, 0.35);
  add("Config flips", "click", sh(55).from + 50, S, 0.5);
  add("Files copied", "whoosh", sh(56).from + 10, 2 * S, 0.3);
  add("Study", "pages", beat(57, 0), S, 0.35);
  add("All eight", "alarm", beat(59, 0), 2 * S, 0.15, { fadeOut: 10 });
  add("Heart cracks", "impact", beat(62, 0), 2 * S, 0.3);
  add("Numbers reply", "blips", sh(66).from + 4, 2 * S, 0.25, { fadeOut: 10 });
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  for (const w of ["like", "subscribe"]) {
    const k = words.indexOf(w);
    if (k >= 0) add(`Reminder click: ${w}`, "click", REMIND_FROM + REMIND_VO_DELAY + Math.round(REMIND_WORDS[k][1] * S), S, 0.6);
  }

  // Month two
  add("Chapter card", "flap", sh(68).from + 2, S, 0.4);
  add("Footsteps", "footsteps", beat(68, 0), 3 * S, 0.3, { fadeOut: 15 });
  add("Attack shatters", "impact", sh(71).from + 30, 2 * S, 0.35);
  for (let i = 0; i < 3; i++) add(`Job ${i + 1}`, "click", i === 0 ? sh(72).from + 2 : beat(72, i - 1), S, 0.35);
  add("Badge clips on", "click", sh(73).from + 32, S, 0.45);
  add("Anthropic report", "folder", beat(74, 0), S, 0.4);
  add("Red spreads", "alarm", beat(80, 0), 2 * S, 0.15, { fadeOut: 15 });

  // Month three
  add("Chapter card", "flap", sh(82).from + 2, S, 0.4);
  add("Lever", "breaker", beat(82, 0) + 22, 2 * S, 0.5);
  add("City off", "spooldown", beat(82, 1), 3 * S, 0.35, { fadeOut: 15 });
  add("Hold line", "phone", beat(84, 0), 2 * S, 0.25, { fadeOut: 10 });
  add("Gavel", "stamp", beat(86, 1) + 12, S, 0.45);
  for (let i = 0; i < 3; i++) add(`Question ${i + 1}`, "click", i === 0 ? sh(87).from + 2 : beat(87, i - 1), S, 0.35);
  add("Record box", "blips", sh(88).from + 10, 2 * S, 0.2, { fadeOut: 10 });

  // Diagnosis and fixes
  add("Chapter card", "flap", sh(91).from + 2, S, 0.4);
  for (const n of [92, 93, 94, 95, 97]) add(`Symptom flip ${n}`, "flap", sh(n).from + 2, S, 0.35);
  add("Cards filed", "pages", beat(95, 0) + 10, S, 0.35);
  add("Uprising crossed out", "stamp", sh(99).from + 10, S, 0.45);
  add("Fixable", "chime", sh(101).from + 4, 2 * S, 0.3);
  add("License plate", "click", beat(104, 0) + 8, S, 0.5);
  add("Signed", "stamp", sh(105).from + 20, S, 0.45);
  add("Off switch", "breaker", sh(106).from + 50, 2 * S, 0.4);
  add("Collusion flagged", "ping", beat(108, 0), 2 * S, 0.35);
  for (let i = 0; i < 3; i++) add(`Plan B ${i + 1}`, "click", beat(111, 0) + i * 12, S, 0.4);

  // End
  for (const cue of ["S199:like", "S199:subscribe", "S200:helps"]) add(`End click: ${cue}`, "click", cueFrame(cue), S, 0.6);
  return c.sort((a, b) => a.from - b.from);
};

export const AiSfx: React.FC<{ endFrame: number }> = ({ endFrame }) => (
  <>
    {sfxCues()
      .filter((q) => q.from < endFrame && q.dur > 0)
      .map((q, i) => (
        <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
          <Audio
            src={staticFile(`aiteam/sfx/${q.file}.mp3`)}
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
