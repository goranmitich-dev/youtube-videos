import words from "../../public/airace/remind.words.json";
import { FPS, timeline } from "./data";

/**
 * The mid-video like-and-subscribe line (public/airace/remind.mp3) plays in the
 * 5.6 s music-only hold after sentence 95. Its video frame is computed here
 * because the hold shares its voiceover time with the 2 s pause that follows it.
 */
const hold = timeline.pauses.find((p) => Math.abs(p.seconds - 5.6) < 0.01)!;
export const REMIND_FROM = Math.round(
  (hold.voiceoverAt + timeline.pauses.filter((p) => p.voiceoverAt < hold.voiceoverAt).reduce((s, p) => s + p.seconds, 0)) * FPS,
);
/** Starts after the end of "ninety-one" (about 0.65 s past the hold's start). */
export const REMIND_VO_DELAY = 30;
export const REMIND_WORDS = words as [string, number, number][];
