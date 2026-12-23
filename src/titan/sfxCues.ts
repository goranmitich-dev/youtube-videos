import { cueFrame, sentenceEndFrame, shotByNumber } from "./data";
import { COMMENT_STARTS, commentWord, REMIND_FROM, remindClicks } from "./remind";

/** One sound: file in public/titan/sfx, start frame, length in frames, volume, fades (frames), loop. */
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

/**
 * The sound-effects cue list, in video order (narration/titan/sfx-plan.md). Library sounds plus four made
 * for this video (approved 2026-12-23): msg-tick, deep-hum (one 8 s swell, not a loop), grinder, tow.
 * Sensitivity: no implosion, alarm, cracking, bang or impact sounds anywhere. Shots 4 and 6 (the message
 * that got no reply), 91 (the 2021 dome incident), 95 (the bang on dive 80), 115–124 (the last dive from
 * the last message on), 134 (the wall diagram) and the end cards are music only.
 * ink-stamp is used once, at shot 147, in the pause after "That's not a test plan."; its hit is 14 frames in.
 */
export const sfxCues = (): SfxCue[] => {
  const c: SfxCue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<SfxCue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });
  const card = (n: number, name: string, vol = 0.16) => add(`${name} (${n})`, "flap", sh(n).from + 1, S, vol, { fadeOut: 8 });
  const paper = (n: number, name: string, off = 0) => add(`${name} (${n})`, "pages", sh(n).from + off, 2 * S, 0.16, { fadeOut: 12 });

  // A message with no reply
  add("Sea wind (1)", "wind", 0, sh(2).from + 10, 0.07, { fadeIn: 30, fadeOut: 30, loop: true });
  add("Date types (1)", "typewriter", sh(1).from + 6, 40, 0.14, { fadeOut: 12 });
  add("Underwater (2-3)", "underwater", sh(2).from, sh(4).from - sh(2).from - 20, 0.09, { fadeIn: 30, fadeOut: 60, loop: true });
  add("Deep hum (2)", "deep-hum", sh(2).from + 20, 8 * S, 0.14);
  add("Message tick (3)", "msg-tick", q("S4:dropping", sh(3).from + 60), S, 0.3);
  card(7, "Two cards");
  paper(8, "Documents slide in");
  add("Pen: PROJECT (9)", "pen", sh(9).from + 14, 2 * S, 0.18, { fadeOut: 10 });

  // The physics, the company
  card(22, "Company card");
  paper(24, "Quote card");
  add("Ring slides on (28)", "servo", sh(28).from + 30, 50, 0.1, { fadeIn: 4, fadeOut: 15 });
  add("Dome closes (29)", "servo", sh(29).from + 8, 50, 0.1, { fadeIn: 4, fadeOut: 15 });
  add("Pinned (33)", "click", q("S49:pinned", sh(33).from + 40), S, 0.22);

  // The warnings
  paper(37, "Inspection report");
  add("Signatures (40)", "pen", sh(40).from + 20, 3 * S, 0.14, { fadeIn: 4, fadeOut: 20 });
  add("Price tag (42)", "coins", sh(42).from + 20, 2 * S, 0.12, { fadeOut: 15 });
  add("Calm water (43)", "surf", sh(43).from, len(43), 0.06, { fadeIn: 20, fadeOut: 30 });

  // The second hull, the paperwork
  card(54, "New method card");
  card(56, "Card");
  remindClicks().forEach((k, i) => add(`Reminder click ${i + 1} (64)`, "click", REMIND_FROM + k, S, 0.35));
  card(65, "Rule card");
  add("Product line retypes (69)", "typewriter", beat(69, 0), 2 * S, 0.14, { fadeOut: 15 });
  card(74, "NTSB cover");
  add("Rule book slides in (76)", "folder", sh(76).from, 2 * S, 0.16, { fadeOut: 10 });

  // The safety system, dive 80
  add("Counter resets (82)", "click", q("S104:zero", sh(82).from + 60), S, 0.2);
  card(85, "A subtler problem");
  add("Gray sea (89)", "wind", sh(89).from, len(89), 0.07, { fadeIn: 20, fadeOut: 30, loop: true });
  add("Underwater (93-94)", "underwater", sh(93).from, sh(95).from - sh(93).from - 10, 0.07, { fadeIn: 30, fadeOut: 60, loop: true });
  add("Deep hum (93)", "deep-hum", sh(93).from + 10, 7 * S, 0.12, { fadeOut: 40 });
  paper(97, "Quote card", 10);
  add("Folder (103)", "folder", sh(103).from + 4, 2 * S, 0.16, { fadeOut: 10 });

  // A winter outside
  add("Winter wind (104)", "wind", sh(104).from, len(104), 0.1, { fadeIn: 20, fadeOut: 30, loop: true });
  add("Water freezes (105)", "frost", q("S132:freezes", sh(105).from + 60), 3 * S, 0.1, { fadeIn: 4, fadeOut: 30 });
  add("Tow at sea: wind (107)", "wind", sh(107).from, len(107), 0.05, { fadeIn: 20, fadeOut: 30, loop: true });
  add("Tow rope and chop (107)", "tow", sh(107).from, Math.min(len(107), 8 * S - 4), 0.2, { fadeIn: 15, fadeOut: 30 });
  add("Empty folder (109)", "folder", sh(109).from + 2, 2 * S, 0.16, { fadeOut: 10 });

  // The last dive: a quiet morning, then music only from the last message on
  add("Morning sea (112)", "wind", sh(112).from, len(112), 0.05, { fadeIn: 30, fadeOut: 40, loop: true });
  add("Underwater (113-114)", "underwater", sh(113).from, sh(115).from - sh(113).from - 30, 0.06, { fadeIn: 30, fadeOut: 90, loop: true });

  add("Deep hum (113)", "deep-hum", sh(113).from + 20, 8 * S, 0.1);
  add("Message tick (114)", "msg-tick", q("S144:dropping", sh(114).from + 60), S, 0.25);

  // What the hull showed, the diagnosis
  paper(125, "Report opens", 6);
  add("Grinder (129)", "grinder", q("S164:ground", sh(129).from + 60), 50, 0.16, { fadeIn: 3, fadeOut: 20 });
  paper(132, "Probable cause");
  add("Pen: diagnosis (135)", "pen", beat(135, 0), 2 * S, 0.16, { fadeOut: 10 });
  [136, 139, 141, 143].forEach((n, i) => card(n, `Symptom ${i + 1}`));
  add("Label 1 (137)", "flap", q("S175", sh(137).from + 10), S, 0.14, { fadeOut: 8 });
  add("Label 2 (137)", "flap", q("S176", sh(137).from + 50), S, 0.14, { fadeOut: 8 });
  add("NOT A TEST PLAN (147)", "ink-stamp", sentenceEndFrame(191) + 2 + 6 - 14, S + 14, 0.26);

  // Like and subscribe
  const sub = q("S197:subscribe", sh(150).from + 40);
  [q("S197:like", sh(150).from + 20), sub, sub + 16].forEach((k, i) => add(`End click ${i + 1} (150)`, "click", k, S, 0.35));
  // The comment card (after the reminder, and before "Thanks for watching"): the COMMENT button click
  COMMENT_STARTS.forEach((k, i) => add(`Comment posted ${i + 1}`, "click", k + commentWord("comment") + 4, S, 0.3));
  return c;
};
