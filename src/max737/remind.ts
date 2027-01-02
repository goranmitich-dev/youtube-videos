import words from "../../public/max737/remind.words.json";
import commentWords from "../../public/max737/comment.words.json";
import { FPS, timeline } from "./data";

/** Video frame where the music-only hold of the given length starts. */
const holdFrom = (seconds: number) => {
  const hold = timeline.pauses.find((p) => Math.abs(p.seconds - seconds) < 0.01)!;
  return Math.round((hold.voiceoverAt + timeline.pauses.filter((p) => p.voiceoverAt < hold.voiceoverAt).reduce((s, p) => s + p.seconds, 0)) * FPS);
};

/**
 * The mid-video like-and-subscribe line (public/max737/remind.mp3, 5.2 s, recorded for this video)
 * plays in the 12.6 s music-only hold after sentence 80 (shot 56), starting 0.4 s in. The comment
 * line follows it in the same hold.
 */
export const REMIND_FROM = holdFrom(12.6);
export const REMIND_VO_DELAY = 12;
export const REMIND_WORDS = (words as { text: string; start: number; end: number }[]).map((w) => [w.text, w.start, w.end] as [string, number, number]);

/** Click frames (relative to REMIND_FROM) on "like", "subscribe" and "support". */
export const remindClicks = (): [number, number, number] => {
  const w = REMIND_WORDS.map((x) => x[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (s: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[w.indexOf(s)][1] * FPS);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};

/**
 * The comment line (public/max737/comment.mp3, 6.16 s): "Have a question about this video, or an idea for
 * our next video? Drop me a comment! I'd love to hear from you!" It plays twice: 6.0 s into the mid-video
 * hold, and 0.35 s into the 6.9 s hold after S209 (shot 148).
 */
export const COMMENT_WORDS = commentWords as [string, number, number][];
/** Video frames where the comment clip starts. */
export const COMMENT_MID_FROM = REMIND_FROM + Math.round(6.0 * FPS);
export const COMMENT_END_FROM = holdFrom(6.9) + Math.round(0.35 * FPS);
export const COMMENT_STARTS = [COMMENT_MID_FROM, COMMENT_END_FROM];
/** Frame (from the clip start) where a word of the comment line begins. */
export const commentWord = (w: string) => Math.round(COMMENT_WORDS.find((x) => x[0].toLowerCase().replace(/[^a-z]/g, "") === w)![1] * FPS);
