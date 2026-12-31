import commentWords from "../../public/newglenn/comment.words.json";
import words from "../../public/newglenn/remind.words.json";
import timeline from "../../public/newglenn/timeline.json";
import { FPS, sentences } from "./data";

/**
 * Video 18 (New Glenn): where the two reminders and the two comment cards sit, on the video's clock.
 * The 2D holds are the storyboard's "pause" shots of type 2D: the first is the mid-video hold (shot 63),
 * the last is the hold before the closing like-and-subscribe line (shot 154).
 */
type RawShot = { n: number; kind: string; type: string; from: number; durationInFrames: number };
const raw = timeline.shots as unknown as RawShot[];
/** A shot with its real length: it runs to the next shot's first frame. */
const withLength = (s: RawShot) => {
  const next = raw[raw.indexOf(s) + 1];
  return { n: s.n, from: s.from, durationInFrames: next ? next.from - s.from : s.durationInFrames };
};
const holds = raw.filter((s) => s.kind === "pause" && s.type === "2D");

/** Shot 63: the 13.2 s music-only hold with the like-and-subscribe card, then the comment card. */
export const MID_HOLD = withLength(holds[0]);
/** Shot 154: the 8.5 s music-only hold with the comment card. */
export const END_HOLD = withLength(holds[holds.length - 1]);
/** Shot 155: "If this was worth your time, please like and subscribe. It helps more than you'd think." */
export const END_LIKE = withLength(raw[raw.indexOf(holds[holds.length - 1]) + 1]);

/**
 * The mid-video like-and-subscribe line (public/newglenn/remind.mp3, 5.12 s) plays in the hold after
 * "…the best engineering decision in this whole story." That sentence ends a quarter second before
 * the hold, so the clip starts 14 frames in.
 */
export const REMIND_FROM = MID_HOLD.from;
export const REMIND_VO_DELAY = 14;
export const REMIND_WORDS = words as [string, number, number][];
export const REMIND_FRAMES = Math.round(5.15 * FPS);

/** Click frames (relative to REMIND_FROM) on "like", "subscribe" and "support". */
export const remindClicks = (): [number, number, number] => {
  const w = REMIND_WORDS.map((x) => x[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (s: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[w.indexOf(s)][1] * FPS);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};

/**
 * The comment line (public/newglenn/comment.mp3, 6.16 s; since 2026-12-31 the recording made for Solar
 * Superstorm, with the owner's new ending; Titan uses the same file):
 * "Have a question about this video, or an idea for our next video? Drop me a comment! I'd love to hear
 * from you!" It plays twice: right after the mid-video reminder, and in the hold before the
 * closing like-and-subscribe line, one second in (the storyboard's short breath on the dark shore).
 */
export const COMMENT_WORDS = commentWords as [string, number, number][];
export const COMMENT_FRAMES = Math.round(6.16 * FPS);
/** The breath before the closing comment card, in frames. */
export const COMMENT_END_BREATH = 30;
/** Video frames where the comment clip starts. */
export const COMMENT_MID_FROM = REMIND_FROM + REMIND_VO_DELAY + REMIND_FRAMES + 14;
export const COMMENT_END_FROM = END_HOLD.from + COMMENT_END_BREATH;
export const COMMENT_STARTS = [COMMENT_MID_FROM, COMMENT_END_FROM];
/** Frame (from the clip start) where a word of the comment line begins. */
export const commentWord = (w: string) => Math.round(COMMENT_WORDS.find((x) => x[0].toLowerCase().replace(/[^a-z]/g, "") === w)![1] * FPS);

/** Video frame where the narration says a word, at or after a frame. */
const spoken = (word: string, after: number): number => {
  for (const s of sentences) {
    for (const c of s) {
      const f = Math.round((c.startMs / 1000) * FPS);
      if (f >= after && c.text.toLowerCase().replace(/[^a-z]/g, "") === word) return f;
    }
  }
  throw new Error(`New Glenn: the narration has no "${word}" after frame ${after}`);
};

/** Video frames of the closing clicks: LIKE on "like", SUBSCRIBE on "subscribe", the bell on "helps". */
export const endClicks = (): [number, number, number] => {
  const like = spoken("like", END_LIKE.from);
  const subscribe = spoken("subscribe", like);
  return [like, subscribe, spoken("helps", subscribe)];
};

/** Every cursor click, on the video's clock, with its volume (the levels the earlier videos use). */
export const cardClicks = (): { name: string; from: number; volume: number }[] => [
  ...remindClicks().map((k, i) => ({ name: `Reminder click ${i + 1}`, from: REMIND_FROM + k, volume: 0.35 })),
  ...COMMENT_STARTS.map((k, i) => ({ name: `Comment posted ${i + 1}`, from: k + commentWord("comment") + 4, volume: 0.3 })),
  ...endClicks().map((k, i) => ({ name: `End click ${i + 1}`, from: k, volume: 0.35 })),
];
