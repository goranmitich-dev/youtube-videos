import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { GridCaptions } from "./Captions";
import { GridSfx } from "./Sfx";
import { FPS, timeline, voToVideo } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY } from "./remind";
import { Shot1, Shot2, Shot3, Shot4, Shot5, Shot6, Shot7, Shot8, Shot9, Shot10, Shot11 } from "./shots/Chapter1";
import { Shot12, Shot13, Shot14, Shot15, Shot16, Shot17, Shot18, Shot19, Shot20, Shot21, Shot22, Shot23 } from "./shots/Chapter2";
import { Shot24, Shot25, Shot26, Shot27, Shot28, Shot29, Shot30, Shot31, Shot32, Shot33, Shot34, Shot35, Shot36, Shot37, Shot38, Shot39, Shot40, Shot41, Shot42 } from "./shots/Chapter3";
import { Shot43, Shot44, Shot45, Shot46, Shot47, Shot48, Shot49, Shot50, Shot51, Shot52, Shot53, Shot54, Shot55, Shot56, Shot57, Shot58 } from "./shots/Chapter4";
import { Shot59, Shot60, Shot61, Shot62, Shot63, Shot64, Shot65, Shot66, Shot67, Shot68, Shot69, Shot70, Shot71, Shot72, Shot73, Shot74, Shot75, Shot76, Shot77, Shot78, Shot79 } from "./shots/Chapter5";
import { Shot80, Shot81, Shot82, Shot83, Shot84, Shot85, Shot86, Shot87, Shot88, Shot89, Shot90, Shot91 } from "./shots/Chapter6";
import { Shot92, Shot93, Shot94, Shot95, Shot96, Shot97, Shot98, Shot99, Shot100, Shot101, Shot102, Shot103, Shot104, Shot105, Shot106 } from "./shots/Chapter7";
import { Shot107, Shot108, Shot109, Shot110, Shot111, Shot112, Shot113, Shot114, Shot115, Shot116, Shot117, Shot118, Shot119, Shot120 } from "./shots/Chapter8";
import { Shot121, Shot122, Shot123, Shot124, Shot125, Shot126, Shot127, Shot128, Shot129, Shot130, Shot131, Shot132, Shot133 } from "./shots/Chapter9";
import { Shot134, Shot135, Shot136, Shot137, Shot138, Shot139, Shot140, Shot141, Shot142, Shot143, Shot144, Shot145, Shot146, Shot147, Shot148, Shot149, Shot150, Shot151, Shot152, Shot153 } from "./shots/Chapter10";
import { Shot154, Shot155, Shot156, Shot157, Shot158, Shot159, Shot160, Shot161, Shot162, Shot163, Shot164, Shot165, Shot166, Shot167, Shot168, Shot169, Shot170, Shot171, Shot172, Shot173 } from "./shots/Chapter10b";
import { Shot174, Shot175, Shot176, Shot177, Shot178, Shot179, Shot180, Shot181, Shot182, Shot183, Shot184, Shot185, Shot186, Shot187, Shot188, Shot189, Shot190, Shot191 } from "./shots/Chapter11";
import { colors, fonts } from "./theme";
import { Finish, GridBackground, ScenarioTag } from "./ui";

/** Shots built so far, by storyboard number. Others show a placeholder card. */
const SHOTS: Record<number, React.FC> = {
  1: Shot1, 2: Shot2, 3: Shot3, 4: Shot4, 5: Shot5, 6: Shot6, 7: Shot7, 8: Shot8, 9: Shot9, 10: Shot10, 11: Shot11,
  12: Shot12, 13: Shot13, 14: Shot14, 15: Shot15, 16: Shot16, 17: Shot17, 18: Shot18, 19: Shot19, 20: Shot20, 21: Shot21, 22: Shot22, 23: Shot23,
  24: Shot24, 25: Shot25, 26: Shot26, 27: Shot27, 28: Shot28, 29: Shot29, 30: Shot30, 31: Shot31, 32: Shot32, 33: Shot33, 34: Shot34, 35: Shot35, 36: Shot36, 37: Shot37, 38: Shot38, 39: Shot39, 40: Shot40, 41: Shot41, 42: Shot42, 43: Shot43, 44: Shot44, 45: Shot45, 46: Shot46, 47: Shot47, 48: Shot48, 49: Shot49, 50: Shot50, 51: Shot51, 52: Shot52, 53: Shot53, 54: Shot54, 55: Shot55, 56: Shot56, 57: Shot57, 58: Shot58,
  59: Shot59, 60: Shot60, 61: Shot61, 62: Shot62, 63: Shot63, 64: Shot64, 65: Shot65, 66: Shot66, 67: Shot67, 68: Shot68, 69: Shot69, 70: Shot70, 71: Shot71, 72: Shot72, 73: Shot73, 74: Shot74, 75: Shot75, 76: Shot76, 77: Shot77, 78: Shot78, 79: Shot79,
  80: Shot80, 81: Shot81, 82: Shot82, 83: Shot83, 84: Shot84, 85: Shot85, 86: Shot86, 87: Shot87, 88: Shot88, 89: Shot89, 90: Shot90, 91: Shot91, 92: Shot92, 93: Shot93, 94: Shot94, 95: Shot95, 96: Shot96, 97: Shot97, 98: Shot98, 99: Shot99, 100: Shot100, 101: Shot101, 102: Shot102, 103: Shot103, 104: Shot104, 105: Shot105, 106: Shot106, 107: Shot107, 108: Shot108, 109: Shot109, 110: Shot110, 111: Shot111, 112: Shot112, 113: Shot113, 114: Shot114, 115: Shot115, 116: Shot116, 117: Shot117, 118: Shot118, 119: Shot119, 120: Shot120,
  121: Shot121, 122: Shot122, 123: Shot123, 124: Shot124, 125: Shot125, 126: Shot126, 127: Shot127, 128: Shot128, 129: Shot129, 130: Shot130, 131: Shot131, 132: Shot132, 133: Shot133,
  134: Shot134, 135: Shot135, 136: Shot136, 137: Shot137, 138: Shot138, 139: Shot139, 140: Shot140, 141: Shot141, 142: Shot142, 143: Shot143, 144: Shot144, 145: Shot145, 146: Shot146, 147: Shot147, 148: Shot148, 149: Shot149, 150: Shot150, 151: Shot151, 152: Shot152, 153: Shot153,
  154: Shot154, 155: Shot155, 156: Shot156, 157: Shot157, 158: Shot158, 159: Shot159, 160: Shot160, 161: Shot161, 162: Shot162, 163: Shot163, 164: Shot164, 165: Shot165, 166: Shot166, 167: Shot167, 168: Shot168, 169: Shot169, 170: Shot170, 171: Shot171, 172: Shot172, 173: Shot173,
  174: Shot174, 175: Shot175, 176: Shot176, 177: Shot177, 178: Shot178, 179: Shot179, 180: Shot180, 181: Shot181, 182: Shot182, 183: Shot183, 184: Shot184, 185: Shot185, 186: Shot186, 187: Shot187, 188: Shot188, 189: Shot189, 190: Shot190, 191: Shot191,
};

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

/** Music level: lower under narration, up for the title card (the first pause). */
// echoes-of-time-v2.mp3 is 285.15 s, but the last 8.5 s (from 276.6 s) are silence: loop before it.
const MUSIC_FRAMES = Math.floor(276.4 * FPS);
const MUSIC_XFADE = 90;
const title = timeline.shots.find((s) => s.kind === "pause")!;

const musicVolume = (f: number, end: number) => {
  const base = interpolate(
    f,
    [0, 20, title.from - 15, title.from + 10, title.from + title.durationInFrames - 20, title.from + title.durationInFrames + 10],
    [0, 0.22, 0.22, 0.5, 0.5, 0.12],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
  const fadeOut = interpolate(f, [end - 150, end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return base * fadeOut;
};

/** SCENARIO tag throughout, hidden on the title card and the end card. */
const Scenario: React.FC = () => {
  const f = useCurrentFrame();
  const endCard = timeline.shots.find((s) => s.chapter === "End")?.from ?? timeline.durationInFrames;
  const o = Math.min(
    interpolate(f, [24, 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    interpolate(f, [title.from - 8, title.from, title.from + title.durationInFrames, title.from + title.durationInFrames + 8], [1, 0, 0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }),
    interpolate(f, [endCard - 8, endCard], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
  );
  return <ScenarioTag opacity={o} />;
};

export const GridVideo: React.FC<{ endFrame: number; noCaptions?: boolean; noScenarioTag?: boolean }> = ({ endFrame, noCaptions, noScenarioTag }) => {
  return (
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
      {noScenarioTag ? null : <Scenario />}
      {noCaptions ? null : (
        <Sequence name="Captions" layout="none">
          <GridCaptions />
        </Sequence>
      )}
      {voiceoverSegments
        .filter((s) => s.from < endFrame)
        .map((s, i) => (
          <Sequence key={i} name={`Voiceover ${i + 1}`} from={s.from} layout="none">
            <Audio src={staticFile("grid/voiceover.mp3")} trimBefore={s.trimBefore} trimAfter={s.trimAfter} />
          </Sequence>
        ))}
      <GridSfx endFrame={endFrame} />
      {REMIND_FROM < endFrame ? (
        <Sequence name="Voiceover: like and subscribe" from={REMIND_FROM + REMIND_VO_DELAY} layout="none">
          <Audio src={staticFile("grid/remind.mp3")} />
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
};

/** First frame of a chapter (by its title in shots.json). */
export const chapterStart = (t: string) => timeline.shots.find((s) => s.chapter === t)!.from;

const CHAPTERS = Array.from(new Set(timeline.shots.map((s) => s.chapter)));

export const GridCompositions: React.FC = () => (
  <>
    <Composition id="Grid" component={GridVideo} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ endFrame: timeline.durationInFrames }} />
    {CHAPTERS.map((c, i) => {
      const end = i + 1 < CHAPTERS.length ? chapterStart(CHAPTERS[i + 1]) : timeline.durationInFrames;
      return <Composition key={c} id={`GridChapter${i + 1}`} component={GridVideo} durationInFrames={end} fps={FPS} width={1920} height={1080} defaultProps={{ endFrame: end }} />;
    })}
  </>
);
