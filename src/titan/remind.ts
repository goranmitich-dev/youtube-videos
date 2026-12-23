import words from "../../public/titan/remind.words.json";
import { FPS, timeline } from "./data";

/**
 * The mid-video like-and-subscribe line (public/titan/remind.mp3, 5.15 s) plays in the 5.9 s
 * music-only hold after sentence 82 (shot 64). "One point one" (S82) sounds until about 294.94 s,
 * half a second past the cut, so the clip starts 0.75 s into the hold.
 */
const hold = timeline.pauses.find((p) => Math.abs(p.seconds - 5.9) < 0.01)!;
export const REMIND_FROM = Math.round(
  (hold.voiceoverAt + timeline.pauses.filter((p) => p.voiceoverAt < hold.voiceoverAt).reduce((s, p) => s + p.seconds, 0)) * FPS,
);
export const REMIND_VO_DELAY = 22;
export const REMIND_WORDS = words as [string, number, number][];

/** Click frames (relative to REMIND_FROM) on "like", "subscribe" and "support". */
export const remindClicks = (): [number, number, number] => {
  const w = REMIND_WORDS.map((x) => x[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (s: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[w.indexOf(s)][1] * FPS);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};
