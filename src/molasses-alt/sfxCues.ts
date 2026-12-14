import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, remindClicks } from "./remind";

/** One sound: file in public/molasses-alt/sfx, start frame, length in frames, volume, fades (frames), loop. */
export type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

const S = 30;
const sh = shotByNumber;
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;

/**
 * The sound-effects cue list, in video order. Short sounds and light ambiences only.
 * Sensitivity: no crash, burst, siren or rescue sounds anywhere near the disaster; the wave chapter is music and voice.
 */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) => c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });
  const q = cueFrame;

  // Hook
  add("Harbor", "harbor-long", 0, sh(2).from + 10, 0.2, { fadeIn: 30, fadeOut: 20, loop: true });
  add("Date typed", "typewriter", 6, 2 * S, 0.12, { fadeOut: 10 });
  add("Street under the el", "eltrain", sh(3).from, sh(3).durationInFrames, 0.08, { fadeIn: 15, fadeOut: 20 });
  add("Clock", "click", sh(4).from + 36, S, 0.3);
  add("Accident crossed", "pen", sh(8).from + 30, S, 0.3);
  add("PROJECT", "stamp", q("S13"), S, 0.4);
  add("Project sheet", "pages", sh(9).from + 2, S, 0.3);
  add("Post-mortem form", "pages", sh(10).from + 2, S, 0.3);
  add("Pen", "pen", sh(10).from + 40, 2 * S, 0.25, { fadeOut: 10 });
  add("Title", "chime", sh(11).from + 4, 2 * S, 0.22);

  // Why Boston needed a tank
  add("Chapter card", "flap", sh(12).from + 2, S, 0.4);
  add("Drum", "whoosh", q("S18") - 6, 2 * S, 0.18);
  add("Fuel", "click", q("S21"), S, 0.3);
  add("Chemicals", "click", q("S22"), S, 0.3);
  add("Munitions", "click", q("S23:munitions"), S, 0.3);
  add("Shipping line", "shiphorn", sh(14).from + 20, 4 * S, 0.12, { fadeOut: 30 });
  add("Footprint", "pen", sh(15).from + 20, 2 * S, 0.2, { fadeOut: 10 });
  add("Tank rises", "creak-slow", sh(17).from, 2 * S, 0.2, { fadeOut: 15 });
  add("Fills", "pump", sh(18).from + 4, sh(18).durationInFrames - 10, 0.15, { fadeIn: 10, fadeOut: 15 });
  add("Labels", "click", q("S30:elevated"), S, 0.25);
  add("Labels", "click", q("S30:firehouse"), S, 0.25);
  add("Labels", "click", q("S30:homes"), S, 0.25);

  // The treasurer builds a tank
  add("Org chart", "pages", sh(21).from + 2, S, 0.3);
  add("TREASURER", "stamp", beat(22, 0), S, 0.4);
  add("Engineer ✗", "pen", sh(23).from + 6, S, 0.25);
  add("Architect ✗", "pen", q("S35"), S, 0.25);
  add("Ledger", "coins", sh(25).from + 20, 2 * S, 0.18, { fadeOut: 15 });
  add("Rivet drops", "ping", beat(25, 0), 2 * S, 0.25);
  add("Calendar", "pages", q("S41") - 10, 2 * S, 0.3);
  add("DEADLINE", "stamp", q("S42:finished"), S, 0.4);
  add("Harbor", "harbor-long", sh(27).from, sh(27).durationInFrames, 0.12, { fadeIn: 15, fadeOut: 20, loop: true });

  // Six inches of water
  add("Chapter card", "flap", sh(30).from + 2, S, 0.4);
  add("Fill with water", "pump", sh(31).from + 4, 2 * S, 0.12, { fadeOut: 15 });
  add("Leak?", "drip-long", beat(31, 0), 3 * S, 0.25, { fadeOut: 15 });
  add("Six inches", "drip-long", sh(32).from + 6, S, 0.2, { fadeOut: 10 });
  add("1%", "click", beat(33, 0), S, 0.3);
  add("Scale tips", "creak-slow", sh(35).from + 30, S, 0.15, { fadeOut: 10 });
  add("PASSED?", "stamp", sh(36).from + 24, S, 0.4);
  add("Note", "pen", q("S62") + 4, S, 0.25);

  // Leaks, groans, and brown paint
  add("Chapter card", "flap", sh(37).from + 2, S, 0.4);
  add("Leaks", "drip-long", sh(37).from + 50, sh(37).durationInFrames - 50, 0.18, { fadeIn: 20, fadeOut: 20, loop: true });
  add("Seam", "drip-long", sh(38).from + 20, 4 * S, 0.15, { fadeOut: 20 });
  add("Buckets", "drip-long", sh(39).from, sh(39).durationInFrames, 0.15, { fadeIn: 10, fadeOut: 15, loop: true });
  add("Pump", "pump", sh(40).from + 10, 3 * S, 0.12, { fadeIn: 10, fadeOut: 15 });
  add("Groan", "groan", q("S70:groan") - 8, 4 * S, 0.3, { fadeOut: 20 });
  add("Memo", "pages", sh(41).from + 40, S, 0.3);
  add("Memo", "pages", sh(42).from + 2, S, 0.3);
  add("Paint roller", "roller", beat(42, 0) + 4, 4 * S, 0.3, { fadeOut: 15 });
  add("Leak fixed ✗", "pen", beat(43, 0), S, 0.25);
  add("Leak hidden ✓", "pen", q("S78:same"), S, 0.25);
  remindClicks().forEach((k, i) => add(`Reminder click ${i + 1}`, "click", REMIND_FROM + k, S, 0.35));

  // Steel, rivets, and a hole
  add("Chapter card", "flap", sh(45).from + 2, S, 0.4);
  add("Sheet", "whoosh", sh(45).from + 30, 2 * S, 0.18);
  add("Hoop tension", "creak-slow", sh(47).from + 20, 2 * S, 0.15, { fadeOut: 15 });
  add("Bottom ring", "ping", q("S84"), 2 * S, 0.2);
  add("Manhole", "click", q("S86"), S, 0.3);
  add("Rivet holes", "ping", q("S88:rivet"), 2 * S, 0.2);
  add("Factor of safety", "click", q("S91:factor"), S, 0.3);
  add("Margin red", "click", sh(54).from + 40, S, 0.3);
  add("Report", "pages", sh(55).from + 2, S, 0.3);
  add("Wrong 1", "pen", q("S98"), S, 0.22);
  add("Wrong 2", "pen", q("S99"), S, 0.22);
  add("Wrong 3", "pen", q("S100"), S, 0.22);
  add("Wrong 4", "pen", q("S101"), S, 0.22);

  // The warm day
  add("Chapter card", "flap", sh(59).from + 2, S, 0.4);
  add("Harbor and ship", "harbor-long", sh(60).from, sh(60).durationInFrames, 0.15, { fadeIn: 15, fadeOut: 20, loop: true });
  add("Ship horn", "shiphorn", sh(60).from + 20, 4 * S, 0.1, { fadeOut: 30 });
  add("Pumping", "pump", sh(61).from, sh(61).durationInFrames, 0.1, { fadeIn: 10, fadeOut: 20 });

  // The wave: voice and music only.

  // Why molasses
  add("Chapter card", "flap", sh(71).from + 2, S, 0.4);
  add("Gauge", "click", sh(73).from + 4, S, 0.25);
  add("Gauge", "creak-slow", sh(75).from + 4, S, 0.15, { fadeOut: 10 });

  // The anarchist defense
  add("Chapter card", "flap", sh(78).from + 2, S, 0.4);
  add("Folders", "folder", sh(79).from + 60, 2 * S, 0.3);
  add("Class action", "stamp", beat(79, 0), S, 0.4);
  add("Newspaper", "pages", sh(81).from + 2, S, 0.3);
  add("Leaks", "click", q("S139:leaks"), S, 0.25);
  add("Groaning", "click", q("S139:groaning"), S, 0.25);
  add("Paint", "click", q("S139:paint"), S, 0.25);
  add("Auditor", "gavel", sh(83).from + 16, 2 * S, 0.25);
  add("Bomb ✗", "pen", sh(84).from + 24, S, 0.25);
  add("Weak ✓", "pen", q("S143:weak") - 4, S, 0.22);
  add("Warned ✓", "pen", q("S143:warned") - 2, S, 0.22);
  add("Looked ✓", "pen", q("S143:looked") - 2, S, 0.22);
  add("Settlement", "coins", sh(86).from + 6, 2 * S, 0.18, { fadeOut: 15 });

  // The no-engineer syndrome
  add("Chapter card", "flap", sh(88).from + 2, S, 0.4);
  for (const n of [89, 90, 91, 92, 93]) add(`Symptom ${n - 88}`, "pages", sh(n).from + 2, S, 0.25);
  add("Note", "pen", beat(89, 0), S, 0.22);
  add("Ceremony", "chime", beat(90, 1), 2 * S, 0.2);
  add("Plates", "click", q("S159:plates"), S, 0.22);
  add("Steel", "click", q("S159:brittle"), S, 0.22);
  add("Hole", "click", q("S159:hole"), S, 0.22);
  add("Warm day", "click", q("S159:warm"), S, 0.22);
  add("Groan", "groan", beat(92, 0), 3 * S, 0.15, { fadeOut: 20 });
  add("Paint swipe", "roller", beat(92, 1) + 8, 2 * S, 0.25, { fadeOut: 10 });

  // What changed
  add("Signature", "pen", sh(94).from + 8, S, 0.3);
  add("Seal", "stamp", sh(94).from + 42, S, 0.4);
  add("Calculations ✓", "pen", q("S168:calculations"), S, 0.22);
  add("Signed ✓", "pen", q("S168:signed"), S, 0.22);
  add("Filed ✓", "pen", q("S168:filed"), S, 0.22);
  add("Permit", "stamp", q("S168:permit"), S, 0.35);
  add("P.E. stamp", "stamp", q("S170:stamps"), S, 0.4);
  add("Folder", "folder", beat(97, 0), 2 * S, 0.3);
  add("Harbor", "harbor-long", sh(98).from, sh(98).durationInFrames + sh(99).durationInFrames, 0.12, { fadeIn: 20, fadeOut: 20, loop: true });
  add("Recap 1", "click", beat(99, 0), S, 0.22);
  add("Recap 2", "click", beat(99, 1), S, 0.22);

  // End
  add("Like", "click", q("S176:like"), S, 0.35);
  add("Subscribe", "click", q("S176:subscribe"), S, 0.35);
  add("Bell", "click", q("S177:helps"), S, 0.35);
  add("End card", "chime", sh(101).from + 4, 2 * S, 0.22);
  add("Harbor", "harbor-long", sh(101).from, sh(101).durationInFrames, 0.1, { fadeIn: 30, fadeOut: 120, loop: true });

  return c.sort((a, b) => a.from - b.from);
};
