import { Audio } from "@remotion/media";
import React from "react";
import { interpolate, Sequence, staticFile } from "remotion";
import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";
import { attackTimes } from "./three/attack";

const sh = (n: number) => shotByNumber(n);
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;
const S = 30;

/** One sound: file in public/orbit/sfx, start frame, length in frames, volume, fades (frames), loop. */
type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/** The sound-effects cue list, in video order. No droning beds: short ambiences only, under the narration. */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });

  // Cold open
  add("Satellite dies (static)", "static", sh(4).from + 20, 2 * S, 0.35);
  add("Debris blooms", "impact", sh(5).from + 4, 3 * S, 0.45);
  add("Pull back", "whoosh", sh(6).from, 2 * S, 0.3);
  add("Evidence slot 1", "impact", beat(8, 0), 3 * S, 0.3);
  add("Evidence slot 2", "impact", beat(8, 1), 3 * S, 0.3);
  add("Evidence slot 3", "alarm", beat(8, 2), 2 * S, 0.2, { fadeOut: 10 });
  add("Headline slides in", "folder", sh(9).from + 2, S, 0.45);
  add("One dot flashes", "impact", sh(10).from + 18, 3 * S, 0.35);
  add("Title", "whoosh", sh(11).from, 2 * S, 0.3);

  // A very crowded highway
  add("Cannon", "boom", sh(13).from + 8, 2 * S, 0.3, { fadeOut: 15 });
  add("Cannon, second shot", "boom", beat(13, 0) + 2, 2 * S, 0.25, { fadeOut: 15 });
  add("Chip = car", "stamp", sh(16).from + 20, S, 0.35);
  add("Satellite cracks", "impact", sh(17).from + 40, 3 * S, 0.45);
  add("Radar sweep", "ping", sh(19).from + 4, 3 * S, 0.4);
  add("Headline", "folder", sh(21).from + 2, S, 0.45);
  add("Thruster sidestep", "whoosh", sh(25).from + 30, 2 * S, 0.3);
  add("Counter", "blips", sh(26).from + 4, 3 * S, 0.3, { fadeOut: 10 });
  add("Tick 1", "click", beat(27, 0) + 2, S, 0.5);
  add("Tick 2", "click", beat(27, 1) + 2, S, 0.5);
  add("Photo card", "pages", sh(28).from, S, 0.35, { fadeOut: 10 });
  add("Rain", "rain", sh(32).from, sh(32).durationInFrames, 0.35, { fadeIn: 10, fadeOut: 15 });

  // Hour zero: the attack
  add("Tracking room", "blips", sh(35).from, 2 * S, 0.3, { fadeOut: 10 });
  add("Four launches", "launch", sh(38).from, 6 * S, 0.55, { fadeOut: 30 });
  add("Trails climb", "whoosh", sh(40).from + 10, 2 * S, 0.3);
  const { s40, hit } = attackTimes();
  for (let i = 0; i < hit.length; i++) add(`Hit ${i + 1}`, "impact", s40 + hit[i], 3 * S, i % 2 ? 0.4 : 0.55);
  add("Evidence card", "stamp", beat(44, 0), S, 0.3);
  add("Station alert", "alarm", sh(47).from + 10, 3 * S, 0.3);
  add("Target markers", "ping", beat(48, 0), 3 * S, 0.35);

  // Hours 1–2
  add("Radar floods", "ping", sh(53).from + 4, 3 * S, 0.35);
  add("Counter jumps", "blips", beat(53, 0), 3 * S, 0.35);
  add("Warnings", "alarm", sh(56).from + 6, 3 * S, 0.3);
  add("Countdown drops", "flap", beat(57, 0), 3 * S, 0.35);
  add("Countdown drops again", "flap", beat(57, 1), 3 * S, 0.35);
  add("Hatch closes", "servo", sh(58).from + 20, 4 * S, 0.4, { fadeOut: 10 });

  // Day 1
  add("First bystander", "impact", sh(59).from + 10, 3 * S, 0.45);
  add("Hit icon breaks", "impact", beat(60, 0), 3 * S, 0.3);
  add("Alerts nonstop", "alarm", sh(63).from + 10, 3 * S, 0.25);
  add("Lowering", "whoosh", sh(65).from + 10, 2 * S, 0.25);
  add("Iridium–Cosmos", "impact", sh(68).from + 60, 3 * S, 0.45);
  for (let i = 0; i < 4; i++) add(`Ring flash ${i + 1}`, "impact", sh(69).from + 8 + i * 36, 3 * S, 0.3);
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  for (const w of ["like", "subscribe"]) {
    const k = words.indexOf(w);
    if (k >= 0) add(`Reminder click: ${w}`, "click", REMIND_FROM + REMIND_VO_DELAY + Math.round(REMIND_WORDS[k][1] * S), S, 0.6);
  }

  // Day 3–5
  add("Ship signal out", "static", beat(74, 0), 2 * S, 0.3);
  add("Plane signal out", "static", beat(74, 1), 2 * S, 0.25);
  add("Icons drop out", "static", sh(75).from + 20, 2 * S, 0.3);
  add("Polar crossing", "alarm", beat(78, 0), 2 * S, 0.2, { fadeOut: 10 });
  add("Weather feed greys out", "static", sh(79).from + 30, 2 * S, 0.3);
  add("Splashdown dawn", "wind", sh(80).from, sh(80).durationInFrames + sh(81).durationInFrames, 0.3, { fadeIn: 15, fadeOut: 20 });

  // Week 2
  add("City at dusk", "nightstreet", beat(82, 0), sh(82).durationInFrames - sh(82).beats[0].at, 0.3, { fadeIn: 10, fadeOut: 15 });
  add("Coverage stamp", "stamp", sh(83).from + Math.max(0, cueFrame("S141:stop") - sh(83).from - 2), S, 0.55);
  add("Launch board", "flap", beat(83, 1) + 6, 3 * S, 0.4);
  add("Wind on the pad", "wind", sh(84).from, sh(84).durationInFrames, 0.25, { fadeIn: 15, fadeOut: 15 });
  add("Frost", "wind", beat(85, 1), sh(85).durationInFrames - sh(85).beats[1].at, 0.25, { fadeIn: 10, fadeOut: 15 });
  add("Ship horn", "shiphorn", sh(86).from + 6, 5 * S, 0.35, { fadeOut: 20 });
  add("Coins", "coins", sh(87).from + 4, S, 0.35);
  add("Ledger", "typewriter", sh(88).from + 20, 50, 0.3, { fadeOut: 8 });

  // Year 1+
  add("Burn-up", "burnup", beat(90, 1) - 6, 5 * S, 0.4, { fadeOut: 20 });
  add("Self-feeding", "impact", sh(92).from + 10, 3 * S, 0.3);
  add("Self-feeding 2", "impact", sh(92).from + 50, 3 * S, 0.25);
  add("Pull back", "whoosh", sh(93).from, 2 * S, 0.3);
  add("Cross out station", "stamp", beat(94, 0) + 4, S, 0.35);
  add("Cross out telescope", "stamp", beat(94, 1) + 4, S, 0.35);
  add("Rocket climbs", "launch", sh(95).from, sh(95).durationInFrames, 0.3, { fadeOut: 20 });
  add("Attacker loses too", "impact", beat(96, 0), 3 * S, 0.45);

  // Diagnosis
  add("Clipboard", "pages", sh(97).from + 2, S, 0.4, { fadeOut: 10 });
  for (const n of [98, 99, 100, 101, 102]) add(`Row ${n - 97}`, "typewriter", sh(n).from + 6, 24, 0.3, { fadeOut: 6 });
  add("Box unticks", "click", beat(100, 0) + 2, S, 0.45);
  add("Single point of failure", "stamp", cueFrame("S194:single") - 2, S, 0.6);

  // The fixes
  add("Card flips", "whoosh", sh(104).from + 6, 2 * S, 0.3);
  add("Fixes exist", "chime", sh(104).from + 36, 2 * S, 0.3);
  add("Pledge card", "folder", beat(105, 0), S, 0.4);
  add("Promise stamp", "stamp", cueFrame("S201:treaty") - 2, S, 0.55);
  add("Capture arm", "servo", beat(108, 0) + 20, 4 * S, 0.45, { fadeOut: 10 });
  add("Biggest first", "ping", beat(108, 1) + 6, 3 * S, 0.3);
  add("Deorbit burn-up", "burnup", beat(110, 0) - 30, 3 * S, 0.3, { fadeIn: 10, fadeOut: 20 });
  add("Rule card", "folder", beat(110, 0), S, 0.4);
  add("Make it universal", "stamp", beat(110, 1), S, 0.5);
  add("Open catalog", "blips", beat(111, 0), 3 * S, 0.3);
  add("Air traffic control", "ping", beat(111, 1), 3 * S, 0.35);
  for (let i = 0; i < 3; i++) add(`Plan B ${i + 1}`, "click", beat(112, i), S, 0.4);
  add("Lanes clear", "whoosh", beat(114, 0), 2 * S, 0.25);

  // End
  for (const cue of ["S223:like", "S223:subscribe", "S224:helps"]) add(`End click: ${cue}`, "click", cueFrame(cue), S, 0.6);
  return c.sort((a, b) => a.from - b.from);
};

export const OrbitSfx: React.FC<{ endFrame: number }> = ({ endFrame }) => (
  <>
    {sfxCues()
      .filter((q) => q.from < endFrame && q.dur > 0)
      .map((q, i) => (
        <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
          <Audio
            src={staticFile(`orbit/sfx/${q.file}.mp3`)}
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
