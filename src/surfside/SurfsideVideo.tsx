import { Audio } from "@remotion/media";
import musicLoudness from "./music-loudness.json";
import voLevel from "./vo-level.json";
import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, staticFile } from "remotion";
import { Finish, GridBackground } from "../grid/ui";
import { SurfCaptions } from "./Captions";
import { FPS, timeline, voToVideo } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY } from "./remind";
import { SurfSfx } from "./Sfx";
import { CH1 } from "./shots/Chapter1";
import { CH2 } from "./shots/Chapter2";
import { CH3 } from "./shots/Chapter3";
import { CH4 } from "./shots/Chapter4";
import { CH5 } from "./shots/Chapter5";
import { CH6 } from "./shots/Chapter6";
import { CH7 } from "./shots/Chapter7";
import { CH8 } from "./shots/Chapter8";
import { CH9 } from "./shots/Chapter9";
import { CH10 } from "./shots/Chapter10";
import { colors, fonts } from "./theme";

/** Shots built so far, by storyboard number. Others show a placeholder card. */
const SHOTS: Record<number, React.FC> = { ...CH1, ...CH2, ...CH3, ...CH4, ...CH5, ...CH6, ...CH7, ...CH8, ...CH9, ...CH10 };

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

/** Voiceover split at the music-only pauses: each segment starts at its video time. */
const voiceoverSegments = (() => {
  const cuts = [0, ...Array.from(new Set(timeline.pauses.map((p) => p.voiceoverAt))).sort((a, b) => a - b)];
  return cuts.map((a, i) => {
    const b = cuts[i + 1];
    return {
      from: Math.round(voToVideo(a) * FPS),
      trimBefore: Math.round(a * FPS),
      trimAfter: b === undefined ? undefined : Math.round(b * FPS),
    };
  });
})();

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
/**
 * Voiceover leveler: the narration's 12 s average loudness drifts by up to ~2 dB between takes
 * (e.g. quieter around 9:30-10:10, then louder from 10:16). Pull each second toward the median.
 */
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
const pauseShots = timeline.shots.filter((s) => s.kind === "pause");
const title = pauseShots[0];
const outline = timeline.shots.find((s) => s.n === 86)!;

/** Music level: lower under narration, up for the title card and the outline pause after the night. */
const musicVolume = (f: number, end: number) => {
  const T = (s: { from: number; durationInFrames: number }) => [s.from - 15, s.from + 10, s.from + s.durationInFrames - 20, s.from + s.durationInFrames + 10];
  const base = interpolate(f, [0, 20, ...T(title)], [0, 0.22, 0.22, 0.5, 0.5, 0.12], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lift = interpolate(f, T(outline), [0, 0.22, 0.22, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fadeOut = interpolate(f, [end - 150, end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (base + lift) * fadeOut;
};

const chapterFrom = (t: string) => timeline.shots.find((s) => s.chapter === t)!.from;

export const SurfsideVideo: React.FC<{ endFrame: number; noCaptions?: boolean }> = ({ endFrame, noCaptions }) => (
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
        <SurfCaptions />
      </Sequence>
    )}
    {voiceoverSegments
      .filter((s) => s.from < endFrame)
      .map((s, i) => (
        <Sequence key={i} name={`Voiceover ${i + 1}`} from={s.from} layout="none">
          <Audio src={staticFile("surfside/voiceover.mp3")} trimBefore={s.trimBefore} trimAfter={s.trimAfter} volume={(f) => voGain(s.trimBefore + f)} />
        </Sequence>
      ))}
    <SurfSfx endFrame={endFrame} />
    {REMIND_FROM < endFrame ? (
      <Sequence name="Voiceover: like and subscribe" from={REMIND_FROM + REMIND_VO_DELAY} layout="none">
        <Audio src={staticFile("surfside/remind.mp3")} />
      </Sequence>
    ) : null}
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
  </AbsoluteFill>
);

/** First frame of a chapter (by its title in shots.json). */
export const chapterStart = chapterFrom;

const CHAPTERS = Array.from(new Set(timeline.shots.map((s) => s.chapter)));

export const SurfsideCompositions: React.FC = () => (
  <>
    <Composition id="Surfside" component={SurfsideVideo} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ endFrame: timeline.durationInFrames }} />
    {CHAPTERS.map((c, i) => {
      const end = i + 1 < CHAPTERS.length ? chapterStart(CHAPTERS[i + 1]) : timeline.durationInFrames;
      return <Composition key={c} id={`SurfsideChapter${i + 1}`} component={SurfsideVideo} durationInFrames={end} fps={FPS} width={1920} height={1080} defaultProps={{ endFrame: end }} />;
    })}
  </>
);
