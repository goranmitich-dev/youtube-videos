import { Audio } from "@remotion/media";
import React from "react";
import { interpolate, Sequence, staticFile } from "remotion";
import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";

const sh = (n: number) => shotByNumber(n);
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;
const S = 30;

/** One sound: file in public/ariane5/sfx, start frame, length in frames, volume, fades (frames), loop. */
type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/** The sound-effects cue list, in video order. Only short sounds and ambiences, no droning beds. */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });
  const q = cueFrame;

  // Hook
  add("Dawn air", "wind", 0, sh(2).from + 20, 0.12, { fadeIn: 20, fadeOut: 20 });
  add("Date types", "typewriter", 8, S, 0.2, { fadeOut: 8 });
  add("Ignition and liftoff", "launch", q("S3:lights"), 6 * S, 0.5, { fadeIn: 6, fadeOut: 20 });
  add("Distant climb", "wind", sh(3).from, 2 * S, 0.15, { fadeIn: 10, fadeOut: 10 });
  add("Break-up", "impact", q("S4:breaks"), 2 * S, 0.3);
  add("Blows up", "boom", q("S4:blows"), 4 * S, 0.5, { fadeOut: 30 });
  add("Nobody hurt", "chime", sh(4).from + 8, 2 * S, 0.25);
  add("Price tag", "coins", q("S6:three"), 2 * S, 0.3);
  add("Number overflows", "breaker", sh(5).from + 40, S, 0.35);
  add("Log types", "typewriter", sh(6).from + 2, 2 * S, 0.2, { fadeOut: 10 });
  add("Red line", "ping", sh(6).from + 58, 2 * S, 0.3);
  add("Form", "pages", sh(7).from + 2, S, 0.35);
  add("OPEN stamp", "stamp", beat(7, 0) + 4, S, 0.5);
  add("Title", "impact", sh(8).from + 4, 3 * S, 0.35);

  // A bigger rocket
  add("Chapter card", "flap", sh(9).from + 2, S, 0.4);
  add("Pad air", "wind", sh(10).from, sh(10).durationInFrames, 0.1, { fadeIn: 10, fadeOut: 10 });
  for (const w of ["reliable", "money", "record"]) add(`Tick: ${w}`, "click", q(`S13:${w}`), S, 0.35);
  add("Scale tips", "servo", beat(11, 0) + 6, 2 * S, 0.3, { fadeOut: 10 });
  add("Tilt up", "whoosh", sh(12).from + 6, 2 * S, 0.25);
  add("Main engine", "launch", sh(13).from + 4, 3 * S, 0.25, { fadeOut: 20 });
  add("Booster 1", "impact", q("S17:solid") - 2, S, 0.2);
  add("Booster 2", "impact", q("S17:boosters") - 2, S, 0.2);
  add("Billions", "coins", q("S18:billions") - 20, 2 * S, 0.3);
  add("Climb to fairing", "whoosh", sh(15).from + 4, 2 * S, 0.25);
  add("Formation", "ping", q("S20:built"), 2 * S, 0.25);
  add("Zero flights", "click", q("S21:never"), S, 0.4);
  add("Check 1", "click", sh(18).from + 6, S, 0.35);
  add("Check 2", "click", sh(18).from + 24, S, 0.35);
  add("Confidence", "click", q("S23:confidence") - 4, S, 0.3);
  add("Insurers", "click", q("S24:something") - 4, S, 0.3);

  // The box
  add("Chapter card", "flap", sh(20).from + 2, S, 0.4);
  add("SRI glows", "ping", q("S26:box") - 6, 2 * S, 0.25);
  add("Readings", "blips", q("S27:position") - 6, 2 * S, 0.2, { fadeOut: 10 });
  add("Nozzles swivel", "servo", beat(23, 0) + 6, 3 * S, 0.3, { fadeOut: 15 });
  add("Second box", "whoosh", q("S30:two") - 8, 2 * S, 0.25);
  add("Tags", "click", sh(25).from + 4, S, 0.35);
  add("Same hardware", "click", sh(26).from + 2, S, 0.35);
  add("Same software", "click", beat(26, 0), S, 0.35);
  add("Disk", "folder", sh(27).from + 2, S, 0.35);
  add("Stickers", "chime", beat(27, 0) + 6, 2 * S, 0.25);
  add("IT WORKS", "stamp", sh(29).from + 2, S, 0.45);
  add("PROVEN", "stamp", beat(29, 0), S, 0.45);
  add("DON'T TOUCH IT", "stamp", beat(29, 1), S, 0.45);
  add("Sticky note", "pages", sh(30).from + 6, S, 0.3);
  add("Price ticks", "coins", beat(30, 0), 2 * S, 0.3);

  // The number
  add("Chapter card", "flap", sh(31).from + 2, S, 0.4);
  add("Big numbers", "blips", sh(32).from + 14, 2 * S, 0.2, { fadeOut: 10 });
  add("Small box drops", "impact", sh(33).from + 16, S, 0.2);
  add("Lid", "click", beat(33, 0), S, 0.35);
  add("Box bulges", "breaker", sh(34).from + 50, S, 0.35);
  add("Error", "ping", q("S46:error") - 4, 2 * S, 0.3);
  add("Operand Error", "tone", sh(35).from + 4, 2 * S, 0.25, { fadeOut: 10 });
  add("Code types", "typewriter", sh(36).from + 4, 3 * S, 0.2, { fadeOut: 10 });
  add("Squeezed", "whoosh", beat(36, 0), 2 * S, 0.25);
  add("Seven cards", "flap", sh(37).from + 4, S, 0.3);
  add("Protected", "chime", q("S51:protection") - 6, 2 * S, 0.25);
  add("Three not", "alarm", beat(38, 0), S, 0.12, { fadeOut: 10 });
  add("Two reasons", "click", beat(39, 0), S, 0.35);
  add("Gauge", "servo", beat(40, 0), 3 * S, 0.25, { fadeOut: 15 });
  add("Design note", "pages", sh(41).from + 4, S, 0.35);
  add("Card flips: BH", "flap", q("S59:bh") - 8, S, 0.35);
  add("Sideways", "whoosh", sh(43).from + 6, 2 * S, 0.3);
  add("Link", "click", q("S62:alignment") - 2, S, 0.35);
  add("Compass", "servo", sh(45).from + 10, 2 * S, 0.2, { fadeOut: 15 });
  add("Liftoff", "launch", sh(46).from + 4, 3 * S, 0.3, { fadeOut: 20 });
  add("Quote", "pages", sh(47).from + 2, S, 0.35);
  add("Still running", "blips", sh(48).from + 4, S, 0.2, { fadeOut: 8 });
  add("Hold", "tone", sh(50).from + 30, S, 0.2, { fadeOut: 8 });
  add("Useful", "chime", sh(51).from + 4, 2 * S, 0.25);
  add("Used once", "click", q("S70:once"), S, 0.4);
  add("Not needed", "pages", beat(52, 0) - 4, S, 0.3);
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  for (const w of ["like", "subscribe"]) {
    const k = words.indexOf(w);
    if (k >= 0) add(`Reminder click: ${w}`, "click", REMIND_FROM + REMIND_VO_DELAY + Math.round(REMIND_WORDS[k][1] * S), S, 0.6);
  }

  // The test
  add("Chapter card", "flap", sh(55).from + 2, S, 0.4);
  add("Bars", "whoosh", beat(56, 0) + 34, 2 * S, 0.25);
  add("BH races", "blips", sh(57).from + 6, 2 * S, 0.2, { fadeOut: 10 });
  add("YES", "stamp", beat(58, 0), S, 0.5);
  add("Requirements", "pages", sh(59).from + 2, S, 0.35);
  add("Old code", "typewriter", sh(60).from + 2, S, 0.2, { fadeOut: 8 });
  add("NEVER DONE", "stamp", q("S81:never"), S, 0.5);
  add("Test plan", "pages", sh(62).from + 2, S, 0.35);
  add("1992", "stamp", sh(63).from + 4, S, 0.5);
  add("Boxes swapped", "spooldown", q("S84:model") - 10, 2 * S, 0.25, { fadeOut: 15 });
  add("FULLY QUALIFIED", "stamp", q("S84:qualified"), S, 0.45);
  add("ASSUMED OK", "stamp", q("S85:assumed"), S, 0.5);
  add("Bubble drifts", "whoosh", sh(66).from + 110, 2 * S, 0.25);

  // Thirty-seven seconds
  add("Chapter card", "flap", sh(67).from + 2, S, 0.4);
  add("Cloudy morning", "wind", beat(67, 0), sh(68).from + 140 - beat(67, 0), 0.12, { fadeIn: 15, fadeOut: 20 });
  add("Main engine ignites", "launch", q("S89:ignites"), 6 * S, 0.45, { fadeIn: 4, fadeOut: 15 });
  add("Boosters fire", "boom", beat(68, 0), 4 * S, 0.45, { fadeOut: 30 });
  add("Liftoff", "launch", sh(69).from, 6 * S, 0.5, { fadeOut: 40 });
  add("Climb", "wind", sh(70).from + 60, 2 * S, 0.2, { fadeIn: 10, fadeOut: 15 });
  add("BH overflows", "blips", sh(71).from + 4, 2 * S, 0.2, { fadeOut: 10 });
  add("Backup: Operand Error", "ping", q("S94:operand"), 2 * S, 0.35);
  add("Backup shuts down", "spooldown", q("S94:shuts"), 2 * S, 0.35, { fadeOut: 15 });
  add("Active: Operand Error", "ping", q("S95:exactly"), 2 * S, 0.35);
  add("Active shuts down", "spooldown", q("S95:exactly") + 14, 2 * S, 0.35, { fadeOut: 15 });
  add("FAILED 1", "stamp", beat(74, 0) + 4, S, 0.45);
  add("FAILED 2", "stamp", beat(74, 0) + 8, S, 0.35);
  add("Packet sent", "blips", q("S98:diagnostic") - 10, 2 * S, 0.2, { fadeOut: 10 });
  add("Read as data", "click", sh(76).from + 26, S, 0.35);
  add("Wrong way", "alarm", sh(77).from + 16, 2 * S, 0.18, { fadeOut: 15 });
  add("Correcting", "servo", sh(78).from + 10, 2 * S, 0.3, { fadeOut: 10 });
  add("Nozzles slam over", "servo", sh(79).from + 6, 3 * S, 0.45, { fadeOut: 15 });
  add("Engine roar", "launch", sh(79).from, 6 * S, 0.3, { fadeIn: 10, fadeOut: 20 });
  add("Sideways airflow", "wind", sh(80).from, sh(82).from - sh(80).from + 20, 0.3, { fadeIn: 15, fadeOut: 15 });
  add("Airframe tears", "impact", q("S107:tear") - 4, 2 * S, 0.45);
  add("Self-destruct alarm", "alarm", q("S108:selfdestruct"), 2 * S, 0.3, { fadeOut: 10 });
  add("Self-destruct", "boom", q("S108:selfdestruct") + 10, 5 * S, 0.6, { fadeOut: 40 });
  add("Debris", "impact", sh(83).from + 10, 2 * S, 0.25);
  add("Debris cloud", "wind", sh(83).from + 30, sh(85).from - sh(83).from - 30, 0.18, { fadeIn: 20, fadeOut: 30 });

  // Picking up the pieces
  add("Debris zone", "click", sh(85).from + 14, S, 0.3);
  add("Swamp", "wind", sh(86).from, sh(88).from - sh(86).from, 0.12, { fadeIn: 10, fadeOut: 15 });
  add("Wading", "footsteps", sh(87).from, 2 * S, 0.25, { fadeIn: 6, fadeOut: 15 });
  add("Box lifted", "whoosh", sh(88).from + 10, 2 * S, 0.25);
  add("Bench", "click", sh(89).from + 4, S, 0.35);
  add("Memory readout", "blips", beat(89, 0), 2 * S, 0.2, { fadeOut: 10 });
  add("Operand Error line", "ping", sh(90).from + 20, 2 * S, 0.3);

  // The inquiry
  add("Report", "pages", sh(91).from + 2, S, 0.4);
  add("Calendar", "flap", sh(92).from + 6, 2 * S, 0.3);
  add("Ribbon", "chime", q("S119:clearest") - 4, 2 * S, 0.25);
  for (const w of ["unprotected", "operand", "two"]) add(`Chain: ${w}`, "click", q(`S120:${w}`), S, 0.4);
  add("Deeper", "whoosh", beat(94, 0), 2 * S, 0.3);
  add("Spec", "pages", sh(95).from + 2, S, 0.35);
  add("Chip cracks", "breaker", sh(96).from + 10, S, 0.35);
  add("Backup takes over", "ping", q("S123:switch") - 4, 2 * S, 0.25);
  add("Dice", "click", beat(96, 0), S, 0.3);
  add("Same failure", "spooldown", beat(98, 0) + 6, 2 * S, 0.3, { fadeOut: 15 });
  add("Spotlight swings", "whoosh", sh(99).from + 16, 2 * S, 0.2);
  add("Finding", "pages", sh(100).from + 2, S, 0.35);
  add("Sticky note", "pages", beat(101, 0) + 8, S, 0.3);
  add("Recommendations", "typewriter", sh(102).from + 4, 2 * S, 0.2, { fadeOut: 10 });
  add("R1", "chime", sh(103).from + 6, 2 * S, 0.25);

  // The proven-part syndrome
  add("Chapter card", "flap", sh(104).from + 2, S, 0.4);
  add("Slot 1", "click", beat(104, 1), S, 0.4);
  for (const n of [106, 108, 110, 112]) add(`Slot ${n}`, "click", sh(n).from + 4, S, 0.4);
  add("Certificate", "pages", sh(105).from + 2, S, 0.35);
  add("Sign-off", "pages", sh(107).from + 2, S, 0.35);
  add("Alignment blinking", "blips", sh(109).from + 4, 2 * S, 0.15, { fadeOut: 10 });
  add("SRI 1 dark", "spooldown", beat(111, 0) + 10, 2 * S, 0.3, { fadeOut: 15 });
  add("SRI 2 dark", "spooldown", beat(111, 0) + 40, 2 * S, 0.3, { fadeOut: 15 });
  add("Test price", "coins", sh(113).from + 10, 2 * S, 0.3);
  add("A rocket", "impact", beat(113, 0) + 6, S, 0.3);
  add("32,767 glows", "tone", beat(114, 0), 2 * S, 0.2, { fadeOut: 15 });
  add("Golden hour", "wind", sh(115).from, sh(115).durationInFrames, 0.1, { fadeIn: 15, fadeOut: 15 });

  // What happened next
  add("New dawn", "wind", sh(116).from, sh(116).durationInFrames, 0.1, { fadeIn: 15, fadeOut: 15 });
  add("Lower orbit", "whoosh", beat(117, 0), 2 * S, 0.2);
  add("Counter", "blips", sh(118).from, 2 * S, 0.2, { fadeOut: 10 });
  add("117", "chime", q("S164:seventeen"), 2 * S, 0.3);
  add("Webb liftoff", "launch", sh(120).from, 6 * S, 0.45, { fadeOut: 30 });
  add("Fuel", "chime", q("S166:longer") - 10, 2 * S, 0.2);
  add("Cluster II launches", "launch", beat(122, 0) + 10, 4 * S, 0.2, { fadeOut: 30 });
  add("Formation", "ping", sh(123).from + 6, 2 * S, 0.2);

  // End
  add("Name card", "chime", sh(124).from + 6, 2 * S, 0.25);
  for (const cue of ["S172:like", "S172:subscribe", "S173:help"]) add(`End click: ${cue}`, "click", q(cue), S, 0.6);
  return c.sort((a, b) => a.from - b.from);
};

export const A5Sfx: React.FC<{ endFrame: number }> = ({ endFrame }) => (
  <>
    {sfxCues()
      .filter((q) => q.from < endFrame && q.dur > 0)
      .map((q, i) => (
        <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
          <Audio
            src={staticFile(`ariane5/sfx/${q.file}.mp3`)}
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
