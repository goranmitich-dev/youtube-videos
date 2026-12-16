import { Audio } from "@remotion/media";
import React from "react";
import { interpolate, Sequence, staticFile } from "remotion";
import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";

const sh = (n: number) => shotByNumber(n);
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;
const S = 30;
/** ink-stamp's hit lands about 14 frames into the file. */
const INK = 14;

/** One sound: file in public/airace/sfx, start frame, length in frames, volume, fades (frames), loop. */
type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/** The sound-effects cue list, in video order. All files are reused from earlier videos (0 credits). */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, loop: ["controlroom", "generator", "race", "nightstreet"].includes(file), ...extra });
  const stamp = (name: string, hit: number, vol = 0.3) => add(name, "ink-stamp", hit - INK, 2 * S, vol);

  // Hook
  add("Risk report", "folder", sh(1).from + 6, S, 0.35);
  add("LOW struck out", "pen", beat(2, 0) + 2, S, 0.35);
  add("Curve crosses the line", "ping", sh(3).from + 100, 2 * S, 0.25);
  add("Policy quote", "typewriter", sh(4).from + 30, 3 * S, 0.18, { fadeOut: 12 });
  add("Brake on", "servo", sh(5).from + 18, S, 0.3);
  add("Cables wire up", "whoosh", sh(6).from + 4, 2 * S, 0.25);
  for (let i = 0; i < 3; i++) add(`Start light ${i + 1}`, "click", sh(7).from + i * 18, S, 0.4);
  add("Engines rev", "race", sh(7).from, sh(7).durationInFrames + 2 * S, 0.12, { fadeIn: 15, fadeOut: 30 });
  add("Lights out, launch", "impact", sh(8).from + 2, 3 * S, 0.3);

  // How the brakes work
  add("Inspection sheet", "pages", sh(9).from + 2, S, 0.35);
  for (let i = 0; i < 3; i++) add(`Policy ${i + 1} lifts`, "flap", beat(10, i), S, 0.3);
  add("Pen writes", "pen", beat(12, 0) + 10, 2 * S, 0.3);
  add("Interlock switch", "breaker", cueFrame("S23:off"), S, 0.4);
  stamp("A SUGGESTION", beat(13, 0), 0.3);
  add("Magnifier", "whoosh", beat(14, 0), 2 * S, 0.2);
  for (const w of ["confirms", "publicly", "meaningfully", "careful"]) add(`Condition: ${w}`, "click", cueFrame(`S28:${w}`), S, 0.35);
  add("Rival's foot", "race", sh(18).from + 20, 3 * S, 0.12, { fadeIn: 10, fadeOut: 20 });
  add("RSP v3", "folder", sh(19).from + 2, S, 0.3);
  add("Calendar tears", "pages", sh(22).from + 10, 2 * S, 0.3);
  add("Months to days", "folder", beat(22, 0), S, 0.3);
  add("Car brakes alone", "servo", sh(24).from + 4, S, 0.3);

  // The people
  add("Testimony", "folder", sh(27).from + 4, S, 0.3);
  add("Second statement", "folder", beat(27, 0), S, 0.3);
  add("Blank law", "pages", sh(28).from + 4, S, 0.3);
  add("Hearing room", "controlroom", sh(29).from, sh(29).durationInFrames + sh(30).durationInFrames + sh(31).durationInFrames, 0.06, { fadeIn: 15, fadeOut: 15 });
  add("Hearing room 2", "controlroom", sh(32).from, sh(32).durationInFrames, 0.06, { fadeIn: 10, fadeOut: 15 });
  stamp("NOT A PRODUCT", beat(33, 0), 0.3);
  add("END FINSTA press", "click", sh(34).from + 8, S, 0.45);
  add("Copies appear", "blips", sh(34).from + 18, 2 * S, 0.2, { fadeOut: 10 });
  add("Hearing room 3", "controlroom", sh(35).from, sh(35).durationInFrames + sh(36).durationInFrames, 0.06, { fadeIn: 10, fadeOut: 15 });
  stamp("CLOSED 1995", beat(37, 1) - 2, 0.3);
  add("Coin jar", "coins", beat(37, 2), 2 * S, 0.25);
  add("Fast clock", "typewriter", beat(39, 0), 2 * S, 0.12, { fadeOut: 15 });
  add("Brake lights out", "spooldown", sh(40).from + 18, 3 * S, 0.2, { fadeOut: 20 });

  // Quarter one
  add("Chapter card", "flap", sh(42).from + 2, S, 0.4);
  add("Rumor", "phone", sh(44).from + 2, 2 * S, 0.15, { fadeOut: 20 });
  add("SHIP pressed", "click", sh(46).from + 10, S, 0.5);
  add("$500 billion", "coins", beat(48, 0) + 10, 2 * S, 0.3);
  stamp("NOTHING TO BREAK", beat(50, 0), 0.3);

  // Quarter two
  add("Chapter card", "flap", sh(51).from + 2, S, 0.4);
  add("Clause highlighted", "pen", cueFrame("S82:clause"), S, 0.3);
  for (let i = 0; i < 4; i++) add(`Box ${i + 1} ticked`, "click", beat(52, i) + 8, S, 0.35);
  stamp("APPROVED", beat(53, 0) + 4, 0.3);
  add("Gas turbines", "generator", beat(54, 0) + 10, 3 * S, 0.12, { fadeIn: 10, fadeOut: 20 });
  add("Requested 177 GW", "blips", sh(57).from + 10, 2 * S, 0.2, { fadeOut: 10 });

  // Reminder clicks
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  for (const w of ["like", "subscribe", "support"]) add(`Reminder click: ${w}`, "click", REMIND_FROM + REMIND_VO_DELAY + Math.round(REMIND_WORDS[words.indexOf(w)][1] * S), S, 0.55);

  // Quarter three
  add("Chapter card", "flap", sh(59).from + 2, S, 0.4);
  add("Writes code", "typewriter", sh(60).from + 2, 2 * S, 0.18, { fadeOut: 10 });
  add("Experiments", "blips", beat(60, 0), 2 * S, 0.2, { fadeOut: 10 });
  add("AlphaEvolve", "folder", beat(62, 0), S, 0.3);
  add("Research intern", "folder", sh(63).from + 2, S, 0.3);
  add("NERC alert", "alarm", beat(67, 0), 2 * S, 0.15, { fadeOut: 15 });
  add("AN ALERT", "ping", beat(68, 0), 2 * S, 0.25);

  // Quarter four
  add("Chapter card", "flap", sh(70).from + 2, S, 0.4);
  add("Into orbit", "whoosh", beat(70, 0), 2 * S, 0.25);
  add("Treaty", "pages", sh(72).from + 2, S, 0.3);
  add("Race on", "race", sh(74).from, sh(74).durationInFrames + sh(75).durationInFrames, 0.1, { fadeIn: 15, fadeOut: 20 });
  add("Charter", "pages", beat(77, 0), S, 0.3);
  add("Race into dusk", "race", sh(79).from, sh(79).durationInFrames + sh(80).durationInFrames, 0.12, { fadeIn: 10, fadeOut: 40 });

  // August 2028
  add("Chapter card", "flap", sh(81).from + 2, S, 0.4);
  add("City in the heat", "nightstreet", beat(81, 0), sh(82).from + sh(82).durationInFrames - beat(81, 0), 0.1, { fadeIn: 20, fadeOut: 20 });
  add("Control room", "controlroom", sh(84).from, sh(84).durationInFrames, 0.07, { fadeIn: 15, fadeOut: 15 });
  add("Line fault", "arc", sh(85).from + 18, 2 * S, 0.35, { fadeOut: 15 });
  add("Lab A switches", "breaker", sh(87).from + 40, S, 0.45);
  add("Lab A generators", "generator", sh(88).from + 4, sh(88).durationInFrames, 0.14, { fadeIn: 10, fadeOut: 15 });
  add("Lab B switches", "breaker", sh(89).from + 10, S, 0.4);
  add("Lab C switches", "breaker", beat(89, 0) + 10, S, 0.4);
  add("Demand vanishes", "spooldown", sh(90).from + 12, 3 * S, 0.3, { fadeOut: 20 });
  add("Scale tips", "servo", beat(92, 0), S, 0.3);
  add("Second wave", "alarm", beat(93, 0) + 8, 3 * S, 0.2, { fadeOut: 20 });
  add("No margin", "tone", sh(94).from, sh(94).durationInFrames, 0.15, { fadeIn: 5, fadeOut: 20 });
  add("Plant 1 trips", "breaker", beat(95, 0) + 6, S, 0.5);
  add("Plant 2 trips", "breaker", beat(95, 0) + 20, S, 0.5);
  add("Plants spool down", "spooldown", beat(95, 0) + 8, 4 * S, 0.3, { fadeOut: 30 });
  add("Iberia", "folder", beat(96, 0), S, 0.3);
  add("Region dark", "sputter", sh(98).from + 4, 4 * S, 0.3, { fadeOut: 30 });
  add("Generators in the dark", "generator", sh(99).from, sh(99).durationInFrames + sh(100).durationInFrames, 0.12, { fadeIn: 20, fadeOut: 30 });
  for (let i = 0; i < 4; i++) add(`Protection ${i + 1} OK`, "click", beat(101, 0) + i * 8, S, 0.3);
  stamp("NONE", beat(102, 0) + 20, 0.32);

  // The post-mortem
  add("Chapter card", "flap", sh(104).from + 2, S, 0.4);
  for (const n of [105, 106, 109, 112, 114]) add(`Point ${n}`, "flap", sh(n).from + 2, S, 0.3);
  add("Slowest brake", "servo", sh(107).from + 20, S, 0.3);
  stamp("CLOSED 1995 again", sh(113).from + 8, 0.28);
  for (let i = 0; i < 5; i++) add(`Reasonable ${i + 1}`, "click", sh(116).from + 10 + i * 12, S, 0.3);

  // The fixes
  add("Chapter card", "flap", sh(117).from + 2, S, 0.4);
  add("Every fix exists", "chime", beat(117, 0) + 4, 2 * S, 0.25);
  add("EU", "folder", sh(119).from + 4, S, 0.3);
  add("California", "folder", beat(119, 0), S, 0.3);
  add("Cables come off", "breaker", sh(120).from + 32, S, 0.4);
  add("Grade crossed out", "pen", beat(121, 0) + 8, S, 0.3);
  add("Texas rule", "folder", beat(123, 0), S, 0.3);
  add("Paperwork", "pages", beat(127, 0), S, 0.35);
  add("Right kind of fix", "chime", sh(128).from + 4, 2 * S, 0.22);

  // The replay
  add("Chapter card", "flap", sh(129).from + 2, S, 0.4);
  add("Policy, no clause", "pages", sh(130).from + 4, S, 0.3);
  for (let i = 0; i < 10; i++) add(`Week ${i + 1}`, "click", sh(131).from + 10 + i * 8, S, 0.22);
  add("Line faults again", "arc", beat(132, 0), 2 * S, 0.3, { fadeOut: 15 });
  add("Rides through", "chime", sh(133).from + 20, 2 * S, 0.2);
  add("City carries on", "nightstreet", sh(134).from, sh(134).durationInFrames, 0.09, { fadeIn: 15, fadeOut: 20 });

  // End
  add("Documents", "folder", sh(136).from + 4, S, 0.3);
  add("Brakes on together", "servo", sh(138).from + 80, S, 0.3);
  for (const cue of ["S218:like", "S218:subscribe", "S219:helps"]) add(`End click: ${cue}`, "click", cueFrame(cue), S, 0.6);
  return c.sort((a, b) => a.from - b.from);
};

export const RaceSfx: React.FC<{ endFrame: number }> = ({ endFrame }) => (
  <>
    {sfxCues()
      .filter((q) => q.from < endFrame && q.dur > 0)
      .map((q, i) => (
        <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
          <Audio
            src={staticFile(`airace/sfx/${q.file}.mp3`)}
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
