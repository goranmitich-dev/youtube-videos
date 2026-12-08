import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, staticFile } from "remotion";
import { GimliCaptions } from "./Captions";
import { GimliSfx } from "./Sfx";
import { FPS, shotByNumber, timeline, voToVideo } from "./data";
import { Shot1, Shot2, Shot3, Shot4, Shot5, Shot6, Shot7, Shot8, Shot9 } from "./shots/Chapter1";
import { Shot10, Shot11, Shot12, Shot13, Shot14, Shot15, Shot16, Shot17, Shot18, Shot19, Shot20, Shot21 } from "./shots/Chapter2";
import { Shot22, Shot23, Shot24, Shot25, Shot26, Shot27, Shot28, Shot29, Shot30, Shot31, Shot32, Shot33, Shot34, Shot35, Shot36 } from "./shots/Chapter3";
import { Shot37, Shot38, Shot39, Shot40, Shot41, Shot42, Shot43, Shot44, Shot45, Shot46, Shot47, Shot48, Shot49, Shot50, Shot51, Shot52, Shot53, Shot54, Shot55, Shot56, REMIND, REMIND_VO_DELAY } from "./shots/Chapter4";
import { Shot57, Shot58, Shot59, Shot60, Shot61, Shot62, Shot63, Shot64, Shot65, Shot66, Shot67, Shot68, Shot69, Shot70, Shot71 } from "./shots/Chapter5";
import { Shot72, Shot73, Shot74, Shot75, Shot76, Shot77, Shot78, Shot79, Shot80, Shot81, Shot82, Shot83, Shot84, Shot85, Shot86 } from "./shots/Chapter6";
import { Shot87, Shot88, Shot89, Shot90, Shot91, Shot92, Shot93, Shot94, Shot95, Shot96, Shot97, Shot98, Shot99, Shot100, Shot101, Shot102, Shot103 } from "./shots/Chapter7";
import { Shot104, Shot105, Shot106, Shot107, Shot108, Shot109, Shot110, Shot111, Shot112 } from "./shots/Chapter8";
import { END_VO_DELAY, endReminderStart, Shot113, Shot114, Shot115, Shot116, Shot117, Shot118, Shot119, Shot120 } from "./shots/Chapter9";
import { colors, fonts } from "./theme";
import { Finish, GridBackground } from "./ui";

/** Shots built so far, by storyboard number. Others show a placeholder card. */
const SHOTS: Record<number, React.FC> = {
  1: Shot1,
  2: Shot2,
  3: Shot3,
  4: Shot4,
  5: Shot5,
  6: Shot6,
  7: Shot7,
  8: Shot8,
  9: Shot9,
  10: Shot10,
  11: Shot11,
  12: Shot12,
  13: Shot13,
  14: Shot14,
  15: Shot15,
  16: Shot16,
  17: Shot17,
  18: Shot18,
  19: Shot19,
  20: Shot20,
  21: Shot21,
  22: Shot22,
  23: Shot23,
  24: Shot24,
  25: Shot25,
  26: Shot26,
  27: Shot27,
  28: Shot28,
  29: Shot29,
  30: Shot30,
  31: Shot31,
  32: Shot32,
  33: Shot33,
  34: Shot34,
  35: Shot35,
  36: Shot36,
  37: Shot37,
  38: Shot38,
  39: Shot39,
  40: Shot40,
  41: Shot41,
  42: Shot42,
  43: Shot43,
  44: Shot44,
  45: Shot45,
  46: Shot46,
  47: Shot47,
  48: Shot48,
  49: Shot49,
  50: Shot50,
  51: Shot51,
  52: Shot52,
  53: Shot53,
  54: Shot54,
  55: Shot55,
  56: Shot56,
  57: Shot57,
  58: Shot58,
  59: Shot59,
  60: Shot60,
  61: Shot61,
  62: Shot62,
  63: Shot63,
  64: Shot64,
  65: Shot65,
  66: Shot66,
  67: Shot67,
  68: Shot68,
  69: Shot69,
  70: Shot70,
  71: Shot71,
  72: Shot72,
  73: Shot73,
  74: Shot74,
  75: Shot75,
  76: Shot76,
  77: Shot77,
  78: Shot78,
  79: Shot79,
  80: Shot80,
  81: Shot81,
  82: Shot82,
  83: Shot83,
  84: Shot84,
  85: Shot85,
  86: Shot86,
  87: Shot87,
  88: Shot88,
  89: Shot89,
  90: Shot90,
  91: Shot91,
  92: Shot92,
  93: Shot93,
  94: Shot94,
  95: Shot95,
  96: Shot96,
  97: Shot97,
  98: Shot98,
  99: Shot99,
  100: Shot100,
  101: Shot101,
  102: Shot102,
  103: Shot103,
  104: Shot104,
  105: Shot105,
  106: Shot106,
  107: Shot107,
  108: Shot108,
  109: Shot109,
  110: Shot110,
  111: Shot111,
  112: Shot112,
  113: Shot113,
  114: Shot114,
  115: Shot115,
  116: Shot116,
  117: Shot117,
  118: Shot118,
  119: Shot119,
  120: Shot120,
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
  const cuts = [0, ...timeline.pauses.map((p) => p.voiceoverAt)];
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
const MUSIC_FRAMES = Math.floor(285.1 * FPS); // echoes-of-time-v2.mp3 is 285.15 s
const MUSIC_XFADE = 90;

const musicVolume = (f: number, end: number) => {
  const title = timeline.shots.find((s) => s.kind === "pause")!;
  const base = interpolate(
    f,
    [0, 20, title.from - 15, title.from + 10, title.from + title.durationInFrames - 20, title.from + title.durationInFrames + 10],
    [0, 0.22, 0.22, 0.5, 0.5, 0.12],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
  const fadeOut = interpolate(f, [end - 150, end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return base * fadeOut;
};

export const GimliVideo: React.FC<{ endFrame: number; noCaptions?: boolean }> = ({ endFrame, noCaptions }) => {
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {timeline.shots
        .filter((s) => s.from < endFrame)
        .map((s) => {
          const C = SHOTS[s.n];
          // Run each shot until the next one starts: the timeline's rounding otherwise leaves
          // one-frame gaps (black frames) or overlaps between some shots.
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
          <GimliCaptions />
        </Sequence>
      )}
      {voiceoverSegments
        .filter((s) => s.from < endFrame)
        .map((s, i) => (
          <Sequence key={i} name={`Voiceover ${i + 1}`} from={s.from} layout="none">
            <Audio src={staticFile("gimli/voiceover.mp3")} trimBefore={s.trimBefore} trimAfter={s.trimAfter} />
          </Sequence>
        ))}
      <Sequence name="Voiceover: like and subscribe" from={shotByNumber(56).from + REMIND + REMIND_VO_DELAY} layout="none">
        <Audio src={staticFile("gimli/remind.mp3")} />
      </Sequence>
      <GimliSfx endFrame={endFrame} />
      <Sequence name="Voiceover: end reminder" from={shotByNumber(120).from + endReminderStart() + END_VO_DELAY} layout="none">
        <Audio src={staticFile("gimli/remind-end.mp3")} />
      </Sequence>
      {/* The track is 4:45; play it again with a 3 s crossfade until the video ends. */}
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
const chapterStart = (title: string) => timeline.shots.find((s) => s.chapter === title)!.from;

export const GimliCompositions: React.FC = () => {
  const ch2 = chapterStart("A new jet, a new unit");
  const ch3 = chapterStart("The gauges go blank");
  const ch4 = chapterStart("The math");
  const ch5 = chapterStart("41,000 feet");
  const ch6 = chapterStart("Glider math");
  const ch7 = chapterStart("The landing");
  const ch8 = chapterStart("The blame");
  const ch9 = chapterStart("The unit syndrome");
  return (
    <>
      <Composition
        id="Gimli"
        component={GimliVideo}
        durationInFrames={timeline.durationInFrames}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: timeline.durationInFrames }}
      />
      <Composition
        id="GimliChapter1"
        component={GimliVideo}
        durationInFrames={ch2}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: ch2 }}
      />
      <Composition
        id="GimliChapter2"
        component={GimliVideo}
        durationInFrames={ch3}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: ch3 }}
      />
      <Composition
        id="GimliChapter3"
        component={GimliVideo}
        durationInFrames={ch4}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: ch4 }}
      />
      <Composition
        id="GimliChapter4"
        component={GimliVideo}
        durationInFrames={ch5}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: ch5 }}
      />
      <Composition
        id="GimliChapter5"
        component={GimliVideo}
        durationInFrames={ch6}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: ch6 }}
      />
      <Composition
        id="GimliChapter6"
        component={GimliVideo}
        durationInFrames={ch7}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: ch7 }}
      />
      <Composition
        id="GimliChapter7"
        component={GimliVideo}
        durationInFrames={ch8}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: ch8 }}
      />
      <Composition
        id="GimliChapter8"
        component={GimliVideo}
        durationInFrames={ch9}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: ch9 }}
      />
      <Composition
        id="GimliChapter9"
        component={GimliVideo}
        durationInFrames={timeline.durationInFrames}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: timeline.durationInFrames }}
      />
    </>
  );
};
