import type { Caption } from "@remotion/captions";
import timeline from "../../public/newglenn/timeline.json";
import words from "../../public/newglenn/voiceover.captions.json";

/** Video 18 (New Glenn): timing shared by the previs and the final video. */
export const FPS = timeline.fps;
export const DURATION = timeline.durationInFrames;

type Pause = { voiceoverAt: number; seconds: number; videoFrame: number };
const pauses = timeline.pauses as Pause[];

/** Stretches of the voiceover between pauses: where each starts in the video and in the audio file. */
export type Segment = { videoFrom: number; voFromSec: number; frames: number };
export const segments: Segment[] = (() => {
  const out: Segment[] = [];
  let videoFrom = 0;
  let voFromSec = 0;
  for (const p of pauses) {
    out.push({ videoFrom, voFromSec, frames: p.videoFrame - videoFrom });
    videoFrom = p.videoFrame + Math.round(p.seconds * FPS);
    voFromSec = p.voiceoverAt;
  }
  out.push({ videoFrom, voFromSec, frames: DURATION - videoFrom });
  return out.filter((s) => s.frames > 0);
})();

/** Voiceover time (ms) → video time (ms): every pause before it pushes the word later. */
export const toVideoMs = (voMs: number): number => {
  let shift = 0;
  for (const p of pauses) if (voMs >= p.voiceoverAt * 1000 - 1) shift += p.seconds * 1000;
  return voMs + shift;
};

/** Caption words on the video's clock, grouped into sentences. */
export const sentences: Caption[][] = (() => {
  const out: Caption[][] = [[]];
  for (const w of words as Caption[]) {
    out[out.length - 1].push({ ...w, startMs: toVideoMs(w.startMs), endMs: toVideoMs(w.endMs) });
    if (/[.?!]["”’)]?$/.test(w.text.trim())) out.push([]);
  }
  return out.filter((s) => s.length > 0);
})();

export type Shot = { n: number; chapter: string; type: string; visual: string; text: string; from: number; durationInFrames: number };
export const shots = timeline.shots as unknown as Shot[];

/** Chapters in order, with their frame ranges (the last shot of each runs to the next chapter's first frame). */
export const chapters: { name: string; from: number; frames: number }[] = (() => {
  const out: { name: string; from: number; frames: number }[] = [];
  for (const s of shots) {
    const last = out[out.length - 1];
    if (!last || last.name !== s.chapter) out.push({ name: s.chapter, from: s.from, frames: 0 });
  }
  out.forEach((c, i) => (c.frames = (i + 1 < out.length ? out[i + 1].from : DURATION) - c.from));
  return out;
})();
