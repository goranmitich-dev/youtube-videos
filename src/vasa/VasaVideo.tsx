import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, staticFile } from "remotion";
import { VasaCaptions } from "./Captions";
import { cueFrame, FPS, shotByNumber, timeline, voToVideo } from "./data";
import { Shot5, Shot6, Shot7, Shot8 } from "./shots/Opening2D";
import { Shot1, Shot2, Shot3, Shot4 } from "./shots/Opening3D";
import { Shot10, Shot11, Shot12, Shot13, Shot14 } from "./shots/Chapter1Map";
import { Shot15, Shot16, Shot17, Shot18, Shot19, Shot20, Shot21, Shot9 } from "./shots/Chapter1_3D";
import { Shot22, Shot23, Shot24, Shot25, Shot26, Shot27, Shot28, Shot29, Shot30, Shot31, Shot32, Shot33, Shot34, Shot35 } from "./shots/Chapter2";
import { Shot36, Shot37, Shot38, Shot39, Shot40, Shot41, Shot42, Shot43, Shot44, Shot45, Shot46, Shot47, Shot48, Shot49 } from "./shots/Chapter3";
import { Shot50, Shot51, Shot52, Shot53, Shot54, Shot55, Shot56, Shot57, Shot58, Shot59 } from "./shots/Chapter4";
import { Shot60, Shot61, Shot62, Shot63, Shot64, Shot65, Shot66, Shot67, Shot68, Shot69, Shot70, Shot71, Shot72, Shot73, Shot74, Shot75 } from "./shots/Chapter5";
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

/** Music level: lower under narration, up in the hook's pause/title card. */
const musicVolume = (f: number, end: number) => {
  const title = timeline.shots[3];
  const base = interpolate(
    f,
    [0, 20, title.from - 15, title.from + 10, title.from + title.durationInFrames - 20, title.from + title.durationInFrames + 10],
    [0, 0.22, 0.22, 0.5, 0.5, 0.12],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
  const fadeOut = interpolate(f, [end - 45, end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return base * fadeOut;
};

export const VasaVideo: React.FC<{ endFrame: number }> = ({ endFrame }) => {
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {timeline.shots
        .filter((s) => s.from < endFrame)
        .map((s) => {
          const C = SHOTS[s.n];
          return (
            <Sequence key={s.n} name={`Shot ${s.n}: ${s.visual.slice(0, 40)}`} from={s.from} durationInFrames={s.durationInFrames}>
              {C ? <C /> : <Placeholder n={s.n} />}
            </Sequence>
          );
        })}
      <Finish />
      <Sequence name="Captions" layout="none">
        <VasaCaptions />
      </Sequence>
      {voiceoverSegments
        .filter((s) => s.from < endFrame)
        .map((s, i) => (
          <Sequence key={i} name={`Voiceover ${i + 1}`} from={s.from} layout="none">
            <Audio src={staticFile("vasa/voiceover.mp3")} trimBefore={s.trimBefore} trimAfter={s.trimAfter} />
          </Sequence>
        ))}
      {/* Sound effects (ElevenLabs): timber creaking under the slow-motion roll (shot 54) */}
      <Sequence name="SFX: hull creaking" from={shotByNumber(54).from - 6} durationInFrames={shotByNumber(54).durationInFrames + 6} layout="none">
        <Audio
          src={staticFile("vasa/sfx/creak-slow.mp3")}
          volume={(f) =>
            interpolate(f, [0, 10, shotByNumber(54).durationInFrames - 14, shotByNumber(54).durationInFrames + 6], [0, 0.9, 0.9, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          }
        />
      </Sequence>
      {/* Chapter 5: the sea pours in through the lower gunports (shot 69 into 70) */}
      <Sequence name="SFX: water gushing in" from={cueFrame("S94:reaches") - 6} durationInFrames={150} layout="none">
        <Audio
          src={staticFile("vasa/sfx/gush.mp3")}
          volume={(f) => interpolate(f, [0, 12, 120, 150], [0, 0.85, 0.85, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
        />
      </Sequence>
      {/* Chapter 5: timbers groaning and water churning as she goes over (shot 70, music only) */}
      <Sequence name="SFX: sinking" from={shotByNumber(70).from + 6} durationInFrames={shotByNumber(70).durationInFrames + 14} layout="none">
        <Audio
          src={staticFile("vasa/sfx/sink.mp3")}
          volume={(f) =>
            interpolate(f, [0, 20, shotByNumber(70).durationInFrames - 20, shotByNumber(70).durationInFrames + 14], [0, 1, 1, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          }
        />
      </Sequence>
      <Audio
        name="Music: Echoes of Time v2 (Kevin MacLeod)"
        src={staticFile("music/echoes-of-time-v2.mp3")}
        volume={(f) => musicVolume(f, endFrame)}
      />
    </AbsoluteFill>
  );
};

export const VasaCompositions: React.FC = () => {
  const opening = timeline.shots[8].from; // chapter 1 starts at shot 9
  return (
    <>
      <Composition
        id="Vasa"
        component={VasaVideo}
        durationInFrames={timeline.durationInFrames}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: timeline.durationInFrames }}
      />
      <Composition
        id="VasaOpening"
        component={VasaVideo}
        durationInFrames={opening}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ endFrame: opening }}
      />
    </>
  );
};
