import { Audio } from "@remotion/media";
import React from "react";
import { interpolate, Sequence, staticFile } from "remotion";
import { cueFrame, shotByNumber } from "./data";
import { REMIND, REMIND_VO_DELAY } from "./shots/Chapter4";
import { END_VO_DELAY, endReminderStart } from "./shots/Chapter9";

/** One sound: file in public/gimli/sfx, start frame, length in frames, volume, fades (frames), loop. */
type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

const sh = (n: number) => shotByNumber(n);
const S = 30; // frames per second

/** The sound-effects cue list, in video order. Levels: files are loudness-normalized (beds -25 LUFS, one-shots -21). */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) => c.push({ name, file, from, dur, vol, ...extra });

  // Cold open: cruise hum, both engines wind down
  const left0 = cueFrame("S3:left");
  const right0 = cueFrame("S4") + 4;
  add("Cruise hum", "cruise", 0, left0 + 40, 0.55, { fadeIn: 20, fadeOut: 40 });
  add("Engine spool-down (left)", "spooldown", left0 - 6, 5 * S, 0.7);
  add("Engine spool-down (right)", "spooldown", right0 - 6, 5 * S, 0.7);
  add("Case file", "folder", sh(8).from, 2 * S, 0.6);

  // The paperwork
  const pull = sh(29).from + cueFrame("S36:breaker") - sh(29).from - 2;
  add("Breaker pulled", "breaker", pull, S, 0.7);
  add("Breaker reset", "breaker", cueFrame("S38:reset") - 2, S, 0.7);
  add("Phone rings", "phone", sh(32).from, 3 * S, 0.5, { fadeOut: 10 });
  add("Stamp: checked (Montreal)", "stamp", sh(50).from + 12, S, 0.6);
  add("Stamp: checked (Ottawa)", "stamp", cueFrame("S68:ottawa") - 2, S, 0.6);

  // Like-and-subscribe clicks (first reminder)
  const r1 = sh(56).from + REMIND;
  for (const k of [REMIND_VO_DELAY + 60, REMIND_VO_DELAY + 78, REMIND_VO_DELAY + 128]) add("Click", "click", r1 + k, S, 0.6);

  // 41,000 feet
  add("Caution chime", "chime", sh(60).from + 2, 2 * S, 0.6);
  add("Engine spool-down (left)", "spooldown", cueFrame("S87:stops") - 10, 5 * S, 0.7);
  add("Long tone", "tone", sh(65).from, 4 * S, 0.45, { fadeOut: 15 });
  add("Engine spool-down (right)", "spooldown", cueFrame("S92:stopped") - 10, 5 * S, 0.7);
  const glide0 = sh(67).from;
  add("Wind (glide)", "wind", glide0, sh(71).from - glide0, 0.5, { fadeIn: 30, fadeOut: 30, loop: true });
  add("Ram air turbine", "rat", cueFrame("S95:drops") - 8, 4 * S, 0.6);
  add("Binder pages", "pages", sh(71).from, 3 * S, 0.55);

  // Gimli
  add("Stamp: closed", "stamp", cueFrame("S115:closed") - 1, S, 0.6);
  const race0 = sh(82).from;
  add("Race day", "race", race0, sh(87).from - race0, 0.5, { fadeIn: 20, fadeOut: 40, loop: true });
  const wind1 = sh(85).from;
  add("Wind (approach)", "wind", wind1, cueFrame("S130:hit") - wind1 + 10, 0.45, { fadeIn: 30, fadeOut: 12, loop: true });
  add("Gear drops", "gear", cueFrame("S121:drop") - 6, 3 * S, 0.65);
  add("Tires screech and burst", "tires", cueFrame("S130:hit") - 3, 4 * S, 0.8);
  add("Nose scraping", "scrape", cueFrame("S132:collapses"), 7 * S, 0.75, { fadeOut: 20 });
  add("Extinguishers", "extinguisher", sh(99).from + 50, 3 * S, 0.55, { fadeOut: 10 });
  add("Slides inflate", "slide", sh(100).from + 4, 3 * S, 0.6);

  // The blame
  add("Case file", "folder", sh(104).from + 2, 2 * S, 0.5);
  add("Stamp: demoted", "stamp", cueFrame("S144:demoted") + 4, S, 0.65);
  add("Stamp: suspended", "stamp", cueFrame("S145:suspended") + 4, S, 0.65);
  add("Stamp: suspended", "stamp", cueFrame("S146:suspended") + 4, S, 0.65);
  add("Report", "folder", sh(108).from, 2 * S, 0.5);
  add("Clipboard", "folder", sh(113).from, 2 * S, 0.5);

  // End reminder clicks
  const r2 = sh(120).from + endReminderStart() + END_VO_DELAY;
  for (const t of [1.68, 2.36, 3.68]) add("Click", "click", r2 + Math.round(t * S), S, 0.6);
  return c;
};

export const GimliSfx: React.FC<{ endFrame: number }> = ({ endFrame }) => (
  <>
    {sfxCues()
      .filter((q) => q.from < endFrame)
      .map((q, i) => (
        <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
          <Audio
            src={staticFile(`gimli/sfx/${q.file}.mp3`)}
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
