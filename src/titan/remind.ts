import words from "../../public/titan/remind.words.json";
import commentWords from "../../public/titan/comment.words.json";
import { FPS, timeline } from "./data";

/**
 * The mid-video like-and-subscribe line (public/titan/remind.mp3, 5.15 s) plays in the 5.9 s
 * music-only hold after sentence 82 (shot 64). "One point one" (S82) sounds until about 294.94 s,
 * half a second past the cut, so the clip starts 0.75 s into the hold.
 */
const hold = timeline.pauses.find((p) => Math.abs(p.voiceoverAt - 294.446) < 0.01)!;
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

/**
 * The comment line (public/titan/comment.mp3, 6.72 s): "Have a question about this video, or an idea for
 * our next video? Drop me a comment! I love to hear from our viewers!" It plays twice: right after the
 * like-and-subscribe line in the hold after S82 (shot 64), and in its own hold after S197 (shot 151).
 */
export const COMMENT_WORDS = commentWords as [string, number, number][];
/** Video frames where the comment clip starts. */
export const COMMENT_MID_FROM = REMIND_FROM + REMIND_VO_DELAY + Math.round(5.15 * FPS) + 14;
const endHold = timeline.shots.filter((s) => s.kind === "pause").pop()!;
export const COMMENT_END_FROM = endHold.from + 8;
export const COMMENT_STARTS = [COMMENT_MID_FROM, COMMENT_END_FROM];
/** Frame (from the clip start) where a word of the comment line begins. */
export const commentWord = (w: string) => Math.round(COMMENT_WORDS.find((x) => x[0].toLowerCase().replace(/[^a-z]/g, "") === w)![1] * FPS);
