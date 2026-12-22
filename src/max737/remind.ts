import words from "../../public/max737/remind.words.json";
import { FPS, timeline } from "./data";

/**
 * The mid-video like-and-subscribe line (public/max737/remind.mp3, 5.2 s, recorded for this video)
 * plays in the 6.0 s music-only hold after sentence 80 (shot 56), starting 0.4 s in.
 */
const hold = timeline.pauses.find((p) => Math.abs(p.seconds - 6.0) < 0.01)!;
export const REMIND_FROM = Math.round(
  (hold.voiceoverAt + timeline.pauses.filter((p) => p.voiceoverAt < hold.voiceoverAt).reduce((s, p) => s + p.seconds, 0)) * FPS,
);
export const REMIND_VO_DELAY = 12;
export const REMIND_WORDS = (words as { text: string; start: number; end: number }[]).map((w) => [w.text, w.start, w.end] as [string, number, number]);

/** Click frames (relative to REMIND_FROM) on "like", "subscribe" and "support". */
export const remindClicks = (): [number, number, number] => {
  const w = REMIND_WORDS.map((x) => x[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (s: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[w.indexOf(s)][1] * FPS);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};
