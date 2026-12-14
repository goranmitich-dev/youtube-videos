import type { Caption } from "@remotion/captions";
import captionsJson from "../../public/molasses-alt/voiceover.captions.json";
import timelineJson from "../../public/molasses-alt/timeline.json";

export const FPS = 30;

export type Beat = { at: number; visual: string; text: string };
export type Shot = {
  n: number;
  kind: "shot" | "pause";
  chapter: string;
  type: string;
  visual: string;
  text: string;
  from: number;
  durationInFrames: number;
  beats: Beat[];
};
export type Pause = {
  voiceoverAt: number;
  seconds: number;
  videoFrame: number;
};

export const timeline = timelineJson as {
  fps: number;
  durationInFrames: number;
  pauses: Pause[];
  shots: Shot[];
};

export const voiceoverCaptions = captionsJson as Caption[];

/** Voiceover time (seconds) -> video time (seconds), accounting for music-only pauses. */
export const voToVideo = (t: number): number =>
  t +
  timeline.pauses
    .filter((p) => p.voiceoverAt <= t)
    .reduce((sum, p) => sum + p.seconds, 0);

/** Captions shifted onto the video timeline. */
export const videoCaptions: Caption[] = voiceoverCaptions.map((c) => ({
  ...c,
  startMs: Math.round(voToVideo(c.startMs / 1000) * 1000),
  endMs: Math.round(voToVideo(c.endMs / 1000) * 1000),
  timestampMs:
    c.timestampMs === null
      ? null
      : Math.round(voToVideo(c.timestampMs / 1000) * 1000),
}));

/** Sentences as arrays of captions (a sentence ends at pageBreakAfter). */
export const sentences: Caption[][] = (() => {
  const out: Caption[][] = [];
  let cur: Caption[] = [];
  for (const c of videoCaptions) {
    cur.push(c);
    if (c.pageBreakAfter) {
      out.push(cur);
      cur = [];
    }
  }
  if (cur.length) out.push(cur);
  return out;
})();

const norm = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");

/**
 * Absolute video frame of a cue: "S12" (sentence start) or "S6:managing"
 * (first word in sentence 6 matching "managing"). Add "#2" for the 2nd match.
 */
export const cueFrame = (cue: string): number => {
  const m = cue.match(/^S(\d+)(?::([^#]+))?(?:#(\d+))?$/);
  if (!m) throw new Error(`Bad cue ${cue}`);
  const words = sentences[Number(m[1]) - 1];
  if (!words) throw new Error(`No sentence ${m[1]}`);
  if (!m[2]) return Math.round((words[0].startMs / 1000) * FPS);
  const target = norm(m[2]);
  const nth = m[3] ? Number(m[3]) : 1;
  const hits = words.filter((w) => norm(w.text) === target);
  const hit = hits[nth - 1];
  if (!hit) throw new Error(`Word "${m[2]}" not in sentence ${m[1]}`);
  return Math.round((hit.startMs / 1000) * FPS);
};

/** End frame of a sentence. */
export const sentenceEndFrame = (n: number): number => {
  const words = sentences[n - 1];
  return Math.round((words[words.length - 1].endMs / 1000) * FPS);
};

export const shotByNumber = (n: number): Shot => {
  const s = timeline.shots.find((x) => x.n === n);
  if (!s) throw new Error(`No shot ${n}`);
  return s;
};
