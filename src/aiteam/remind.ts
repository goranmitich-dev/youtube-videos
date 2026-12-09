import words from "../../public/aiteam/remind.words.json";
import { FPS, timeline } from "./data";

/**
 * The mid-video like-and-subscribe line (public/aiteam/remind.mp3) plays in the
 * 6.2 s music-only hold after sentence 84. Its video frame is computed here
 * because the hold shares its voiceover time with the 2 s pause that follows it.
 */
const hold = timeline.pauses.find((p) => Math.abs(p.seconds - 6.2) < 0.01)!;
export const REMIND_FROM = Math.round(
  (hold.voiceoverAt + timeline.pauses.filter((p) => p.voiceoverAt < hold.voiceoverAt).reduce((s, p) => s + p.seconds, 0)) * FPS,
);
export const REMIND_VO_DELAY = 8;
export const REMIND_WORDS = words as [string, number, number][];
