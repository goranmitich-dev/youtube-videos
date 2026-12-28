import { cueFrame, shotByNumber } from "./data";
import { COMMENT_STARTS, commentWord, REMIND_FROM, remindClicks } from "./remind";

/** One sound: file in public/solarstorm/sfx, start frame, length in frames, volume, fades (frames), loop. */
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

/** The sound-effects cue list, in video order. Library sounds only; no alarm sounds anywhere. */
export const sfxCues = (): SfxCue[] => {
  const c: SfxCue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<SfxCue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });

  remindClicks().forEach((k, i) => add(`Reminder click ${i + 1} (43)`, "click", REMIND_FROM + k, S, 0.35));
  const sub = q("S212:subscribe", sh(135).from + 40);
  [q("S212:like", sh(135).from + 20), sub, sub + 16].forEach((k, i) => add(`End click ${i + 1} (135)`, "click", k, S, 0.35));
  COMMENT_STARTS.forEach((k, i) => add(`Comment posted ${i + 1}`, "click", k + commentWord("comment") + 4, S, 0.3));
  return c;
};
