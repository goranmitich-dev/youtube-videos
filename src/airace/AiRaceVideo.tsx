import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, staticFile } from "remotion";
import { Finish, GridBackground, ScenarioTag } from "../grid/ui";
import { TimeTag } from "../aiteam/ui";
import { RaceCaptions } from "./Captions";
import { FPS, timeline, voToVideo } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY } from "./remind";
import { RaceSfx } from "./Sfx";
import { colors, fonts } from "./theme";
import { CH1 } from "./shots/Ch1";
import { CH2 } from "./shots/Ch2";
import { CH3 } from "./shots/Ch3";
import { CH4 } from "./shots/Ch4";
import { CH5 } from "./shots/Ch5";
import { CH6 } from "./shots/Ch6";

/** Shots built so far, by storyboard number. Others show a placeholder card. */
const SHOTS: Record<number, React.FC> = { ...CH1, ...CH2, ...CH3, ...CH4, ...CH5, ...CH6 };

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
/**
 * Speech that runs past a cut: whisperX ended "ninety-one" (sentence 95) at 322.95 s, but the word
 * sounds until about 323.6 s. The segment before that cut runs on by the tail, and the next segment
 * starts the same amount later in the recording, so later narration keeps its timing.
 */
const CUT_TAIL: Record<string, number> = { "322.952": 0.8 };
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

// echoes-of-time-v2.mp3 is 285.15 s, but the last 8.5 s (from 276.6 s) are silence: loop before it.
const MUSIC_FRAMES = Math.floor(276.4 * FPS);
const MUSIC_XFADE = 90;
const title = timeline.shots.find((s) => s.kind === "pause")!;
const PAUSES = timeline.shots.filter((s) => s.kind === "pause" && s !== title && s.from > REMIND_FROM + 200 || (s.kind === "pause" && s !== title && s.from < REMIND_FROM));
const lastShot = timeline.shots[timeline.shots.length - 1];
/** The end screen starts once "Thanks for watching" has been said. */
const END_SCREEN = lastShot.from + 75;

/** Music level: lower under narration, up for the title card. */
const musicVolume = (f: number, end: number) => {
  const T = (s: { from: number; durationInFrames: number }) => [s.from - 15, s.from + 10, s.from + s.durationInFrames - 20, s.from + s.durationInFrames + 10];
  const base = interpolate(f, [0, 20, ...T(title)], [0, 0.22, 0.22, 0.5, 0.5, 0.12], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  // Music-only pauses after the title, and the end screen, lift the music.
  const lift = Math.max(
    0,
    ...PAUSES.map((p) => interpolate(f, T(p), [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * 0.26),
    interpolate(f, [END_SCREEN, END_SCREEN + 45], [0, 0.2], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
  );
  const fadeOut = interpolate(f, [end - 150, end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return Math.max(base, f > title.from + title.durationInFrames ? 0.12 + lift : base) * fadeOut;
};

/** The SCENARIO tag shows from Quarter one to the diagnosis, and again in the replay. */
const chapterFrom = (t: string) => timeline.shots.find((s) => s.chapter === t)!.from;
const SCEN: [number, number][] = [
  [chapterFrom("Quarter one: the first exception"), REMIND_FROM],
  [chapterFrom("Quarter three: the machine builds the machine"), chapterFrom("The no-brakes syndrome")],
  [chapterFrom("The replay"), chapterFrom("End")],
];

/** The scenario clock, top-left, from the end of each chapter card to the end of the chapter. */
const CLOCK: [string, string][] = [
  ["Quarter one: the first exception", "Q1 · 2027"],
  ["Quarter two: the rival clause", "Q2 · 2027"],
  ["Quarter three: the machine builds the machine", "Q3 · 2027"],
  ["Quarter four: no off switch", "Q4 · 2027"],
  ["August 2028: the chain reaction", "AUG · 2028"],
  ["The replay", "REPLAY · AUG 2028"],
];
const NEXT: Record<string, string> = {
  "Quarter four: no off switch": "August 2028: the chain reaction",
  "August 2028: the chain reaction": "The no-brakes syndrome",
  "The replay": "End",
};
const clockRanges = CLOCK.map(([ch, text], i) => {
  const first = timeline.shots.find((s) => s.chapter === ch)!;
  const second = timeline.shots[timeline.shots.indexOf(first) + 1];
  const from = first.beats[0] ? first.from + first.beats[0].at : second.from;
  const end = chapterFrom(NEXT[ch] ?? CLOCK[i + 1][0]);
  return { text, from, to: Math.min(end, from < REMIND_FROM && end > REMIND_FROM ? REMIND_FROM : end) };
});

export const AiRaceVideo: React.FC<{ endFrame: number; noCaptions?: boolean; noScenarioTag?: boolean }> = ({ endFrame, noCaptions, noScenarioTag }) => (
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
    {noScenarioTag ? null : (
      SCEN.map(([a, b]) => (
        <Sequence key={a} name="SCENARIO tag" from={a} durationInFrames={b - a} layout="none">
          <ScenarioTag />
        </Sequence>
      ))
    )}
    {noScenarioTag
      ? null
      : clockRanges.map((r) => (
          <Sequence key={r.text} name={`Clock: ${r.text}`} from={r.from} durationInFrames={r.to - r.from} layout="none">
            <TimeTag text={r.text} from={2} />
          </Sequence>
        ))}
    <Finish />
    {noCaptions ? null : (
      <Sequence name="Captions" layout="none">
        <RaceCaptions />
      </Sequence>
    )}
    {voiceoverSegments
      .filter((s) => s.from < endFrame)
      .map((s, i) => (
        <Sequence key={i} name={`Voiceover ${i + 1}`} from={s.from} layout="none">
          <Audio src={staticFile("airace/voiceover.mp3")} trimBefore={s.trimBefore} trimAfter={s.trimAfter} />
        </Sequence>
      ))}
    <RaceSfx endFrame={endFrame} />
    {REMIND_FROM < endFrame ? (
      <Sequence name="Voiceover: like and subscribe" from={REMIND_FROM + REMIND_VO_DELAY} layout="none">
        <Audio src={staticFile("airace/remind.mp3")} />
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
              return musicVolume(start + f, endFrame) * fadeIn * fadeOut;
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

export const AiRaceCompositions: React.FC = () => (
  <>
    <Composition id="AiRace" component={AiRaceVideo} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ endFrame: timeline.durationInFrames }} />
    {CHAPTERS.map((c, i) => {
      const end = i + 1 < CHAPTERS.length ? chapterStart(CHAPTERS[i + 1]) : timeline.durationInFrames;
      return <Composition key={c} id={`AiRaceChapter${i + 1}`} component={AiRaceVideo} durationInFrames={end} fps={FPS} width={1920} height={1080} defaultProps={{ endFrame: end }} />;
    })}
  </>
);
