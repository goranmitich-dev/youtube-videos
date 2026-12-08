import { Audio } from "@remotion/media";
import React from "react";
import { interpolate, Sequence, staticFile } from "remotion";
import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";

/** One sound: file in public/grid/sfx, start frame, length in frames, volume, fades (frames), loop. */
type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

const sh = (n: number) => shotByNumber(n);
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;
const S = 30; // frames per second

/**
 * The sound-effects cue list, in video order. Files are loudness-normalized
 * (beds -25 LUFS, one-shots -21), so volumes stay between about 0.35 and 0.8.
 * Event frames match the animation in the shot files (e.g. Shot60's `hit`).
 */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });

  // Cold open
  add("Wind (street)", "wind", 0, sh(2).from + 20, 0.5, { fadeIn: 30, fadeOut: 30 });
  add("Control room hum", "controlroom", sh(3).from, sh(3).durationInFrames, 0.45, { fadeIn: 15, fadeOut: 15 });
  add("Alarm (60 starts to fall)", "alarm", cueFrame("S4:fall") + 10, sh(4).from - cueFrame("S4:fall") - 10, 0.3, { fadeIn: 10, fadeOut: 12 });
  add("Typewriter", "typewriter", sh(5).from + 2, 36, 0.55, { fadeOut: 6 });
  add("Typewriter", "typewriter", sh(5).from + 52, 20, 0.55, { fadeOut: 6 });
  add("Stamp: real events", "stamp", sh(6).from + 4, S, 0.4);
  add("Clock spins back", "pages", sh(10).from, 2 * S, 0.35, { fadeOut: 15 });

  // 6 p.m.
  add("Thermostat click", "click", cueFrame("S20:turn"), S, 0.6);
  add("Stamp: EXACTLY", "stamp", beat(16, 1) - 2, S, 0.6);
  add("Control room hum", "controlroom", sh(17).from, sh(17).durationInFrames, 0.4, { fadeIn: 10, fadeOut: 10 });

  // 8 p.m.
  add("Thermostat click", "click", cueFrame("S41:clicks"), S, 0.6);
  for (const k of [1, 2, 3]) add("Thermostat click", "click", cueFrame("S41:clicks") + 20 + k * 14, S, 0.4);
  add("Light switch", "click", sh(32).from + 8, S, 0.65);
  add("Frost on the window", "frost", sh(33).from + 20, 3 * S, 0.5);
  add("Wind (quiet sky)", "wind", sh(38).from, sh(41).from - sh(38).from, 0.55, { fadeIn: 30, fadeOut: 30, loop: true });
  add("Control room hum", "controlroom", sh(41).from, sh(43).from - sh(41).from, 0.45, { fadeIn: 12, fadeOut: 12 });

  // 11 p.m.
  add("Frost creeping", "frost", sh(43).from, 3 * S, 0.45);
  add("Frost on the valve", "frost", sh(44).from + 20, 3 * S, 0.4);
  add("Ice grows in the tube", "frost", beat(47, 0) - 4, 3 * S, 0.5);
  add("Trip alarm", "alarm", sh(48).from + 30, 2 * S, 0.35, { fadeOut: 10 });
  add("Reserve alarm", "tone", sh(52).from + 40, 70, 0.35, { fadeOut: 20 });
  add("Phone", "phone", sh(53).from, sh(53).durationInFrames + 10, 0.45, { fadeOut: 10 });
  add("Breaker (block off)", "breaker", sh(55).from + 20, S, 0.45);

  // 3:04 a.m.
  add("Ice storm", "storm", sh(59).from, sh(60).from - sh(59).from + 10, 0.4, { fadeIn: 20, fadeOut: 15 });
  add("Arc: line into the tree", "arc", cueFrame("S78:trips") - 6, 3 * S, 0.75);
  add("Alarm 59.30", "alarm", beat(62, 0), sh(63).from - beat(62, 0), 0.35, { fadeOut: 10 });
  add("Breaker opens", "breaker", cueFrame("S88:disconnect"), S, 0.65);
  add("Turbine spins down", "spooldown", cueFrame("S88:disconnect") + 4, 5 * S, 0.5);
  add("Stamp: word slams in", "stamp", beat(68, 0) - 2, S, 0.6);
  add("Domino tap", "dominoes", sh(69).from + 125 - 4, 24, 0.55, { fadeOut: 8 });
  add("Dominoes falling", "dominoes", sh(70).from, sh(70).durationInFrames, 0.55, { fadeOut: 15 });
  add("Dominoes branching", "dominoes", sh(72).from, sh(72).durationInFrames, 0.55, { fadeIn: 8, fadeOut: 15 });
  add("Dominoes blur", "dominoes", sh(74).from, sh(74).durationInFrames, 0.6, { fadeIn: 8, fadeOut: 20 });
  add("Control room alarm", "alarm", sh(76).from, sh(76).durationInFrames, 0.3, { fadeOut: 15 });
  add("Wind (dark street)", "wind", sh(79).from, REMIND_FROM - sh(79).from + 10, 0.6, { fadeIn: 20, fadeOut: 20, loop: true });

  // Like-and-subscribe clicks (first reminder)
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  for (const w of ["like", "subscribe", "support"]) add("Click", "click", REMIND_FROM + REMIND_VO_DELAY + Math.round(REMIND_WORDS[words.indexOf(w)][1] * S), S, 0.6);

  // Hour one / day two
  add("Wind (cold house)", "wind", sh(80).from, sh(82).from - sh(80).from, 0.35, { fadeIn: 20, fadeOut: 20 });
  add("Generator at the tower", "generator", sh(85).from, sh(85).durationInFrames, 0.4, { fadeIn: 10, fadeOut: 15, loop: true });
  add("Wind (bedroom)", "wind", sh(88).from, sh(89).from - sh(88).from, 0.35, { fadeIn: 30, fadeOut: 30 });
  add("Backup generator", "generator", sh(94).from, sh(94).beats[0].at, 0.45, { fadeIn: 10, fadeOut: 6 });
  add("Generator sputters", "sputter", beat(94, 0) - 30, 4 * S, 0.55, { fadeIn: 6, fadeOut: 20 });
  add("Ice in the pipe", "frost", sh(96).from, sh(96).durationInFrames, 0.45, { fadeOut: 10 });
  add("Pipe bursts", "burst", cueFrame("S137:burst") - 6, 3 * S, 0.7);
  add("Hospital generator", "generator", sh(101).from, sh(101).durationInFrames, 0.35, { fadeIn: 15, fadeOut: 15, loop: true });

  // Day three: black start
  add("Control room hum", "controlroom", sh(107).from, sh(107).durationInFrames, 0.4, { fadeIn: 15, fadeOut: 10 });
  add("Switch flipped, nothing", "click", sh(108).from + 14, S, 0.7);
  add("Spillway", "gush", sh(112).from, sh(112).beats[0].at + 10, 0.35, { fadeIn: 10, fadeOut: 12 });
  add("Island collapses", "breaker", cueFrame("S159:crash"), S, 0.6);
  add("Island spins down", "spooldown", cueFrame("S159:crash") + 2, 40, 0.4, { fadeOut: 15 });
  add("Islands synchronize", "breaker", cueFrame("S160:closing"), S, 0.6);
  add("Wind (street light)", "wind", sh(120).from, sh(120).durationInFrames, 0.5, { fadeIn: 20, fadeOut: 25 });

  // Why it would happen
  add("Case file", "folder", sh(121).from + 2, 2 * S, 0.5);
  add("Frost on the sensing line", "frost", sh(126).from, sh(126).durationInFrames, 0.4, { fadeOut: 10 });
  add("Reports land", "pages", sh(131).from + 10, 3 * S, 0.5);

  // Making sure it never happens
  add("Stamp: fine", "stamp", cueFrame("S193:fines") - 2, S, 0.6);
  add("Stamp: DONE", "stamp", sh(140).from + 30, S, 0.6);
  add("Control room drill", "controlroom", sh(146).from, sh(148).from - sh(146).from, 0.4, { fadeIn: 10, fadeOut: 15 });
  add("Stamp: deal", "stamp", beat(162, 1) - 2, S, 0.6);
  for (const cue of ["S225:older", "S225:rural", "S225:families"]) add("Coins", "coins", cueFrame(cue) - 4, 2 * S, 0.45);
  add("Knock (neighbor)", "knock", sh(171).from + 20 - 8, 2 * S, 0.65);
  add("Control room calm", "controlroom", sh(172).from, sh(174).from - sh(172).from, 0.4, { fadeIn: 15, fadeOut: 20, loop: true });

  // The same night, done right
  add("Clock spins back", "pages", sh(174).from, 2 * S, 0.35, { fadeOut: 15 });
  add("Thermostat click (preheat)", "click", sh(178).from + 28, S, 0.5);
  add("Thermostat click (ease off)", "click", cueFrame("S248:ease") - 4 + 22, S, 0.5);
  add("Arc: line into the tree again", "arc", cueFrame("S252:tree") + 4, 3 * S, 0.6);
  add("Control room", "controlroom", sh(185).from, sh(185).durationInFrames, 0.4, { fadeIn: 10, fadeOut: 10 });
  add("Back to 60", "chime", beat(185, 1), 2 * S, 0.4);
  add("Knock (door opens)", "knock", sh(186).from + 12 - 8, 2 * S, 0.65);

  // End reminder clicks
  for (const cue of ["S267:like", "S267:subscribe", "S268:helps"]) add("Click", "click", cueFrame(cue), S, 0.6);
  return c.filter((q) => q.dur > 0);
};

export const GridSfx: React.FC<{ endFrame: number }> = ({ endFrame }) => (
  <>
    {sfxCues()
      .filter((q) => q.from < endFrame)
      .map((q, i) => (
        <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
          <Audio
            src={staticFile(`grid/sfx/${q.file}.mp3`)}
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
