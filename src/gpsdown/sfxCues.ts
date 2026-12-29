import { cueFrame, shotByNumber } from "./data";
import { COMMENT_STARTS, commentWord, REMIND_FROM, remindClicks } from "./remind";

/** One sound: file in public/gpsdown/sfx, start frame, length in frames, volume, fades (frames), loop. */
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

/** The sound-effects cue list, in video order. Library sounds only so far. No alarm sounds anywhere, no stamp.mp3. */
export const sfxCues = (): SfxCue[] => {
  const c: SfxCue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<SfxCue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });

  const len = (n: number) => sh(n).durationInFrames;
  const beat = (n: number, i: number) => sh(n).from + (sh(n).beats[i]?.at ?? 30);
  const card = (n: number, name: string, off = 1, vol = 0.13) => add(`${name} (${n})`, "flap", sh(n).from + off, S, vol, { fadeOut: 8 });
  const paper = (n: number, name: string, off = 2, file = "folder") => add(`${name} (${n})`, file, sh(n).from + off, 2 * S, 0.13, { fadeOut: 12 });
  const room = (n: number, to = n) => add(`Control room (${n})`, "controlroom", sh(n).from, sh(to).from + len(to) - sh(n).from, 0.05, { fadeIn: 20, fadeOut: 25, loop: true });
  const type = (n: number, name: string, off = 6) => add(`${name} (${n})`, "typewriter", sh(n).from + off, 36, 0.1, { fadeOut: 12 });
  const blips = (n: number, name: string, off = 8, dur = 50, vol = 0.06) => add(`${name} (${n})`, "blips", sh(n).from + off, Math.min(dur, len(n) - off), vol, { fadeOut: 20 });
  const hiss = (n: number, name: string, off = 20, dur = 45, vol = 0.05) => add(`${name} (${n})`, "static", sh(n).from + off, Math.min(dur, len(n) - off), vol, { fadeIn: 8, fadeOut: 22 });
  const down = (n: number, name: string, off = 10, vol = 0.06) => add(`${name} (${n})`, "spooldown", sh(n).from + off, Math.min(3 * S, len(n) - off), vol, { fadeIn: 10, fadeOut: 40 });
  const click = (n: number, name: string, at: number, vol = 0.18) => add(`${name} (${n})`, "click", at, S, vol);
  const harbor = (n: number, to = n, vol = 0.06) => add(`Harbor (${n})`, "harbor", sh(n).from, sh(to).from + len(to) - sh(n).from, vol, { fadeIn: 20, fadeOut: 30, loop: true });

  // Monday, 4:30 p.m.
  add("Evening air (1)", "wind", sh(1).from, len(1), 0.04, { fadeIn: 20, fadeOut: 30 });
  type(1, "Day counter types", 10);
  blips(2, "Upload goes up", 20, 70);
  room(4);
  card(6, "Scenario card");
  card(7, "Panel 2", sh(7).beats[0]?.at ?? 120, 0.1);
  card(7, "Panel 3", sh(7).beats[1]?.at ?? 280, 0.1);
  card(7, "Panel 4", sh(7).beats[2]?.at ?? 380, 0.1);
  add("Pen: pre-mortem (8)", "pen", sh(8).from + 16, 2 * S, 0.15, { fadeOut: 10 });
  // How GPS really works
  blips(14, "Signal", 20, 60, 0.05);
  click(17, "Clock nudged", q("S24:off", sh(17).from + 60));
  room(19);
  paper(21, "Sheets", 20, "pages");
  // Day 0
  type(26, "Day 0");
  hiss(27, "Signal off", 50);
  click(28, "Software trips", q("S43:trips", sh(28).from + 40), 0.16);
  blips(30, "Uploads", 10, 100);
  card(31, "Real card", 12);
  hiss(32, "Old satellite fades", 60, 60);
  paper(33, "Statement");
  type(35, "Thirteen microseconds", 8);
  room(38);
  paper(39, "Review page");
  card(41, "Real card", 30);
  hiss(43, "All at once", q("S66:bad", sh(43).from + 40) - sh(43).from, 50, 0.06);
  paper(46, "Blank statement");
  paper(47, "Briefing slide");
  // Day 1: switched off
  type(48, "Day 1");
  hiss(49, "Map drifts", 6, 30);
  click(50, "Receiver locks", beat(50, 1), 0.2);
  room(52);
  click(53, "Flag up", q("S80:flagged", sh(53).from + 50), 0.2);
  down(54, "All flagged", 4);
  click(57, "Switch to backup", q("S88:California", sh(57).from + 70));
  card(59, "Real card", 14);
  add("Rack restarts (60)", "servo", sh(60).from + 10, 45, 0.07, { fadeIn: 4, fadeOut: 14 });
  click(61, "Switch to spare", sh(61).from + 14);
  card(66, "Real card", 10);
  down(67, "System down", 20);
  [0, 1, 2].forEach((k) => click(68, `Block ${k + 1}`, sh(68).from + 14 + k * 20, 0.14));
  click(69, "Switch springs back", sh(69).from + 30);
  // Day 1: where am I?
  add("Phone wakes (74)", "chime", beat(74, 0), 2 * S, 0.08, { fadeOut: 20 });
  add("Cabin (78)", "cruise", sh(78).from, len(78) + len(79), 0.05, { fadeIn: 20, fadeOut: 30 });
  hiss(80, "Jamming", 40, 60);
  card(81, "Arrivals board", 4);
  paper(83, "Chart stacks", 20, "pages");
  hiss(85, "Jamming", 30, 60);
  add("Sea (87)", "harbor", sh(87).from, len(87), 0.06, { fadeIn: 20, fadeOut: 30 });
  harbor(88, 89);
  add("Cranes stop (89)", "breaker", sh(89).from + 50, S, 0.13);
  harbor(91, 91, 0.05);
  add("Gauge drops (92)", "servo", sh(92).from + 8, 40, 0.07, { fadeIn: 4, fadeOut: 12 });
  add("Morning field (93)", "dawn", sh(93).from, Math.min(len(93) + len(94), 175), 0.06, { fadeIn: 20, fadeOut: 40 });
  add("Call connects (97)", "chime", beat(97, 0), 2 * S, 0.08, { fadeOut: 20 });
  room(97, 99);
  // Day 2: time
  type(100, "Day 2");
  [0, 30, 60, 90].forEach((k, i) => click(101, `Tick ${i + 1}`, sh(101).from + 20 + k, 0.08));
  down(104, "Antenna goes quiet", 10, 0.05);
  paper(106, "Report cover");
  add("Calls drop (108)", "static", sh(108).from + 50, 45, 0.05, { fadeIn: 8, fadeOut: 22 });
  paper(110, "Report page");
  card(111, "Real card", 8);
  blips(112, "Alarm lights", 30, 90, 0.05);
  // Days 3 and 4
  type(116, "Day 3");
  paper(118, "Report covers");
  add("Generator (120)", "generator", sh(120).from + 6, Math.min(70, len(120) - 6), 0.05, { fadeIn: 12, fadeOut: 24 });
  add("Night (122)", "wind", sh(122).from, len(122) + len(123), 0.04, { fadeIn: 20, fadeOut: 30 });
  blips(124, "Ticker", 6, 50, 0.05);
  add("Time stamp (125)", "ink-stamp", q("S186:stamp", sh(125).from + 40) - 14, 46, 0.2);
  click(126, "Clock slides in", sh(126).from + 30);
  add("Pencil (128)", "pen", sh(128).from + 60, 2 * S, 0.13, { fadeOut: 10 });
  harbor(130);
  // Days 5 to 7
  type(132, "Day 6");
  room(132, 133);
  click(133, "One value changes", sh(133).from + 36, 0.16);
  blips(134, "Uploads", 6, 50);
  blips(136, "Last uploads", 6, 60);
  add("GPS is back (137)", "chime", q("S205:back", sh(137).from + 60), 2 * S, 0.09, { fadeOut: 20 });
  add("Counter rolls (140)", "flap", q("S211:rolled", sh(140).from + 70), S, 0.16, { fadeOut: 8 });
  down(142, "Network goes dark", 30);
  add("Calendar (144)", "pages", sh(144).from + 6, 50, 0.12, { fadeOut: 14 });
  paper(145, "City review");
  click(147, "Laptop plugged in", q("S219:laptop", sh(147).from + 80), 0.16);
  // The bill
  paper(148, "Invoice", 2, "pages");
  add("Cost (149)", "coins", sh(149).from + 20, 2 * S, 0.09, { fadeOut: 15 });
  add("Cost (151)", "coins", beat(151, 0), 2 * S, 0.09, { fadeOut: 15 });
  add("Pencil (153)", "pen", beat(153, 0), 2 * S, 0.14, { fadeOut: 10 });
  // Five fixes
  add("Tick 1 (156)", "pen", q("S235:One", sh(156).from + 6), 40, 0.13, { fadeOut: 10 });
  paper(157, "Review page");
  click(158, "Check holds it", sh(158).from + 40, 0.16);
  room(159);
  add("Canceled (160)", "ink-stamp", sh(160).from + len(160) - 60, 46, 0.22);
  add("Tick 2 (161)", "pen", sh(161).from + 6, 40, 0.13, { fadeOut: 10 });
  add("Tick 3 (164)", "pen", sh(164).from + 6, 40, 0.13, { fadeOut: 10 });
  add("Tick 4 (166)", "pen", sh(166).from + 6, 40, 0.13, { fadeOut: 10 });
  down(168, "Masts switch off", 20);
  paper(169, "Law page");
  add("Empty field (171)", "wind", sh(171).from, len(171), 0.05, { fadeIn: 10, fadeOut: 20 });
  add("Cost (172)", "coins", sh(172).from + 40, 2 * S, 0.08, { fadeOut: 15 });
  add("Tick 5 (173)", "pen", sh(173).from + 6, 40, 0.13, { fadeOut: 10 });
  // Replay
  add("Rewind (175)", "servo", sh(175).from + 4, 45, 0.08, { fadeIn: 4, fadeOut: 14 });
  click(176, "Software trips", beat(176, 0), 0.16);
  click(177, "Check holds it", q("S268:refuses", sh(177).from + 120), 0.2);
  harbor(181, 181, 0.05);
  add("Back (182)", "chime", sh(182).from + 20, 2 * S, 0.08, { fadeOut: 20 });

  remindClicks().forEach((k, i) => add(`Reminder click ${i + 1}`, "click", REMIND_FROM + k, S, 0.35));
  const end = sh(187);
  const sub = q("S284:subscribe", end.from + 40);
  [q("S284:like", end.from + 20), sub, sub + 16].forEach((k, i) => add(`End click ${i + 1}`, "click", k, S, 0.35));
  COMMENT_STARTS.forEach((k, i) => add(`Comment posted ${i + 1}`, "click", k + commentWord("comment") + 4, S, 0.3));
  return c;
};
