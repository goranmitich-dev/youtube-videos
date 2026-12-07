import words from "../../public/grid/remind.words.json";
import { FPS, timeline } from "./data";

/**
 * The mid-video like-and-subscribe line (public/grid/remind.mp3) plays in the
 * 5.7 s music-only hold after sentence 110. Its video frame is computed here
 * because the hold shares its voiceover time with the 3 s pause that follows it.
 */
const hold = timeline.pauses.find((p) => Math.abs(p.seconds - 5.7) < 0.01)!;
export const REMIND_FROM = Math.round(
  (hold.voiceoverAt + timeline.pauses.filter((p) => p.voiceoverAt < hold.voiceoverAt).reduce((s, p) => s + p.seconds, 0)) * FPS,
);
export const REMIND_VO_DELAY = 8;
export const REMIND_WORDS = words as [string, number, number][];
