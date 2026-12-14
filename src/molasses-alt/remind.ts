import words from "../../public/molasses-alt/remind.words.json";
import { FPS, timeline } from "./data";

/**
 * The mid-video like-and-subscribe line (public/molasses-alt/remind.mp3, recorded for this video)
 * plays in the 6 s music-only hold after sentence 78. Its video frame is computed here
 * because the hold shares its voiceover time with the 0.5 s pause that follows it.
 */
const hold = timeline.pauses.find((p) => Math.abs(p.seconds - 6.0) < 0.01)!;
export const REMIND_FROM = Math.round(
  (hold.voiceoverAt + timeline.pauses.filter((p) => p.voiceoverAt < hold.voiceoverAt).reduce((s, p) => s + p.seconds, 0)) * FPS,
);
export const REMIND_VO_DELAY = 8;
export const REMIND_WORDS = words as [string, number, number][];

/** Click frames (relative to REMIND_FROM) on "like", "subscribe" and "support". */
export const remindClicks = (): [number, number, number] => {
  const w = REMIND_WORDS.map((x) => x[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (s: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[w.indexOf(s)][1] * FPS);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};
