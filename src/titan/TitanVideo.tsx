import { Audio } from "@remotion/media";
import musicLoudness from "./music-loudness.json";
import voLevel from "./vo-level.json";
import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, staticFile } from "remotion";
import { Finish, GridBackground } from "../grid/ui";
import { TitanCaptions } from "./Captions";
import { FPS, timeline, voToVideo } from "./data";
import { COMMENT_STARTS, REMIND_FROM, REMIND_VO_DELAY } from "./remind";
import { TitanSfx } from "./Sfx";
import { colors, fonts } from "./theme";
import { SHOTS } from "./shots";


const Placeholder: React.FC<{ n: number }> = ({ n }) => {
  const s = timeline.shots[n - 1];
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 200 }}>
        <div style={{ fontFamily: fonts.mono, color: colors.white, fontSize: 34, textAlign: "center", opacity: 0.8 }}>
          SHOT {n} · {s.type}
          <div style={{ fontFamily: fonts.serif, fontSize: 40, marginTop: 20 }}>{s.visual}</div>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/**
 * Voiceover split at the music-only pauses: each segment starts at its video time.
 * Speech that runs past a cut can be given a tail here (seconds, keyed by the cut's voiceover time): the segment before
 * the cut runs on by the tail and the next starts that much later in the recording. None is needed now: the one case,
 * "one point one" (S82), was a wrong word time in the captions (the words end at 284.62 s, not 283.90 s), corrected
 * there on 2026-12-30, so the cut itself now falls after the words.
 */
const CUT_TAIL: Record<string, number> = {};
const tailOf = (t: number) => CUT_TAIL[t.toFixed(3)] ?? 0;
const voiceoverSegments = (() => {
  const cuts = [0, ...Array.from(new Set(timeline.pauses.map((p) => p.voiceoverAt))).sort((a, b) => a - b)];
  return cuts.map((a, i) => {
    const b = cuts[i + 1];
    return {
      from: Math.round((voToVideo(a) + tailOf(a)) * FPS),
      trimBefore: Math.round((a + tailOf(a)) * FPS),
      trimAfter: b === undefined ? undefined : Math.round((b + tailOf(b)) * FPS),
    };
  });
})();

const chapterFrom = (t: string) => timeline.shots.find((s) => s.chapter === t)!.from;

// echoes-of-time-v2.mp3 is 285.15 s, but the last 8.5 s (from 276.6 s) are silence: loop before it.
const MUSIC_FRAMES = Math.floor(276.4 * FPS);
const MUSIC_XFADE = 90;

/**
 * The track's own swells (e.g. 60-90 s and 205-250 s in) are up to 10 dB louder than its quiet parts.
 * Level them: per-second short-term loudness (ebur128, music-loudness.json), smoothed over ±4 s,
 * pulled down to about -17 LUFS (never boosted, at most -8 dB).
 */
const MUSIC_GAIN: number[] = (() => {
  const L = musicLoudness as number[];
  return L.map((_, i) => {
    const win = L.slice(Math.max(0, i - 4), i + 5).filter((v) => v > -60);
    const avg = win.length ? win.reduce((a, b) => a + b, 0) / win.length : -70;
    const db = Math.max(-8, Math.min(0, -17 - avg));
    return Math.pow(10, db / 20);
  });
})();
/** Voiceover leveler: pull each second's 7 s loudness toward the median (scripts/vo-level.mjs). */
const VO_GAIN = (voLevel.gainDb as number[]).map((db) => Math.pow(10, Math.max(-3, Math.min(2, db)) / 20));
const voGain = (voFrame: number) => {
  const t = voFrame / FPS;
  const i = Math.floor(t);
  const a = VO_GAIN[Math.min(i, VO_GAIN.length - 1)] ?? 1;
  const b = VO_GAIN[Math.min(i + 1, VO_GAIN.length - 1)] ?? 1;
  return a + (b - a) * (t - i);
};

const musicGain = (trackFrame: number) => {
  const t = trackFrame / FPS;
  const i = Math.floor(t);
  const a = MUSIC_GAIN[Math.min(i, MUSIC_GAIN.length - 1)] ?? 1;
  const b = MUSIC_GAIN[Math.min(i + 1, MUSIC_GAIN.length - 1)] ?? 1;
  return a + (b - a) * (t - i);
};
const title = timeline.shots.find((s) => s.kind === "pause")!;
const lastDive = { from: chapterFrom("The last dive"), to: chapterFrom("What the hull showed") };
const endCard = timeline.shots[timeline.shots.length - 1];

/** Music level: lower under narration, up for the title card, lower still under the last dive (and its 2 s hold), up a little for the end screen. */
const musicVolume = (f: number, end: number) => {
  const T = (s: { from: number; durationInFrames: number }) => [s.from - 15, s.from + 10, s.from + s.durationInFrames - 20, s.from + s.durationInFrames + 10];
  const base = interpolate(f, [0, 20, ...T(title)], [0, 0.22, 0.22, 0.5, 0.5, 0.12], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const dive = interpolate(f, [lastDive.from - 30, lastDive.from + 30, lastDive.to - 20, lastDive.to + 40], [1, 0.55, 0.55, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lift = interpolate(f, [endCard.from + 60, endCard.from + 120], [0, 0.08], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fadeOut = interpolate(f, [end - 150, end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (base * dive + lift) * fadeOut;
};


/** Everything you hear: narration, sound effects, the reminder and comment lines, and the music. Shared by the photoreal remake (Remake.tsx). */
export const TitanSound: React.FC<{ endFrame: number; sfx?: React.ReactNode }> = ({ endFrame, sfx }) => (
  <>
    {voiceoverSegments
      .filter((s) => s.from < endFrame)
      .map((s, i) => (
        <Sequence key={i} name={`Voiceover ${i + 1}`} from={s.from} layout="none">
          <Audio src={staticFile("titan/voiceover.mp3")} trimBefore={s.trimBefore} trimAfter={s.trimAfter} volume={(f) => voGain(s.trimBefore + f)} />
        </Sequence>
      ))}
    {sfx ?? <TitanSfx endFrame={endFrame} />}
    {REMIND_FROM < endFrame ? (
      <Sequence name="Voiceover: like and subscribe" from={REMIND_FROM + REMIND_VO_DELAY} layout="none">
        <Audio src={staticFile("titan/remind.mp3")} />
      </Sequence>
    ) : null}
    {COMMENT_STARTS.filter((k) => k < endFrame).map((k, i) => (
      <Sequence key={k} name={`Voiceover: drop me a comment #${i + 1}`} from={k} layout="none">
        <Audio src={staticFile("titan/comment.mp3")} />
      </Sequence>
    ))}
    {Array.from({ length: Math.ceil(endFrame / (MUSIC_FRAMES - MUSIC_XFADE)) }, (_, k) => {
      const start = k * (MUSIC_FRAMES - MUSIC_XFADE);
      return (
        <Sequence key={k} name={`Music: Echoes of Time v2 (Kevin MacLeod) #${k + 1}`} from={start} durationInFrames={MUSIC_FRAMES} layout="none">
          <Audio
            src={staticFile("music/echoes-of-time-v2.mp3")}
            volume={(f) => {
              const fadeIn = k === 0 ? 1 : Math.min(1, f / MUSIC_XFADE);
              const fadeOut = Math.min(1, Math.max(0, (MUSIC_FRAMES - f) / MUSIC_XFADE));
              return musicVolume(start + f, endFrame) * musicGain(f) * fadeIn * fadeOut;
            }}
          />
        </Sequence>
      );
    })}
  </>
);

export const TitanVideo: React.FC<{ endFrame: number; noCaptions?: boolean }> = ({ endFrame, noCaptions }) => (
  <AbsoluteFill style={{ background: "#000" }}>
    {timeline.shots
      .filter((s) => s.from < endFrame)
      .map((s) => {
        const C = SHOTS[s.n];
        const next = timeline.shots[timeline.shots.indexOf(s) + 1];
        const dur = next ? next.from - s.from : s.durationInFrames;
        return (
          <Sequence key={s.n} name={`Shot ${s.n}: ${s.visual.slice(0, 40)}`} from={s.from} durationInFrames={dur}>
            {C ? <C /> : <Placeholder n={s.n} />}
          </Sequence>
        );
      })}
    <Finish />
    {noCaptions ? null : (
      <Sequence name="Captions" layout="none">
        <TitanCaptions />
      </Sequence>
    )}
    <TitanSound endFrame={endFrame} />
  </AbsoluteFill>
);

/** First frame of a chapter (by its title in shots.json). */
export const chapterStart = chapterFrom;

const CHAPTERS = Array.from(new Set(timeline.shots.map((s) => s.chapter)));

export const TitanCompositions: React.FC = () => (
  <>
    <Composition id="Titan" component={TitanVideo} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ endFrame: timeline.durationInFrames }} />
    {CHAPTERS.map((c, i) => {
      const end = i + 1 < CHAPTERS.length ? chapterStart(CHAPTERS[i + 1]) : timeline.durationInFrames;
      return <Composition key={c} id={`TitanChapter${i + 1}`} component={TitanVideo} durationInFrames={end} fps={FPS} width={1920} height={1080} defaultProps={{ endFrame: end }} />;
    })}
  </>
);
