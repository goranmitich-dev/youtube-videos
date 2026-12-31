import words from "../../public/solarstorm/remind.words.json";
import commentWords from "../../public/solarstorm/comment.words.json";
import { FPS, timeline } from "./data";

/**
 * The mid-video like-and-subscribe line (public/solarstorm/remind.mp3, 5.15 s) plays in the 13.2 s
 * music-only hold after sentence 66 (shot 43), followed by the comment line.
 */
const hold = timeline.pauses.find((p) => p.seconds === 13.2)!;
export const REMIND_FROM = Math.round(
  (hold.voiceoverAt + timeline.pauses.filter((p) => p.voiceoverAt < hold.voiceoverAt).reduce((s, p) => s + p.seconds, 0)) * FPS,
);
export const REMIND_VO_DELAY = 14;
export const REMIND_WORDS = words as [string, number, number][];

/** Click frames (relative to REMIND_FROM) on "like", "subscribe" and "support". */
export const remindClicks = (): [number, number, number] => {
  const w = REMIND_WORDS.map((x) => x[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (s: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[w.indexOf(s)][1] * FPS);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};

/**
 * The comment line (public/solarstorm/comment.mp3, 6.16 s, recorded 2026-12-31 with the owner's new ending): "Have a
 * question about this video, or an idea for our next video? Drop me a comment! I'd love to hear from you!" It plays twice: right after the
 * like-and-subscribe line (shot 43), and in its own hold after S212 (shot 136).
 */
export const COMMENT_WORDS = commentWords as [string, number, number][];
/** Video frames where the comment clip starts. */
export const COMMENT_MID_FROM = REMIND_FROM + REMIND_VO_DELAY + Math.round(5.15 * FPS) + 14;
const endHold = timeline.shots.filter((s) => s.kind === "pause").pop()!;
export const COMMENT_END_FROM = endHold.from + 8;
export const COMMENT_STARTS = [COMMENT_MID_FROM, COMMENT_END_FROM];
/** Frame (from the clip start) where a word of the comment line begins. */
export const commentWord = (w: string) => Math.round(COMMENT_WORDS.find((x) => x[0].toLowerCase().replace(/[^a-z]/g, "") === w)![1] * FPS);
