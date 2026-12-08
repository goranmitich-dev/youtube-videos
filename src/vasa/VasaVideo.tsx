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
import { Shot76, Shot77, Shot78, Shot79, Shot80, Shot81, Shot82, Shot83 } from "./shots/Chapter6";
import { Shot84, Shot85, Shot86, Shot87, Shot88, Shot89, Shot90, Shot91, Shot92, Shot93, Shot94, Shot95, Shot96, Shot97, Shot98, Shot99, Shot100, Shot101, Shot102 } from "./shots/Chapter7";
import { Shot103, Shot104, Shot105, Shot106, Shot107 } from "./shots/Chapter8";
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

/** Sound effects (ElevenLabs), placed by shot or narration cue. */
type SfxCue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn: number; fadeOut: number; loop?: boolean };
const sfxCues: SfxCue[] = (() => {
  const sh = shotByNumber;
  const span = (a: number, b: number) => sh(b).from + sh(b).durationInFrames - sh(a).from;
  return [
    // Opening: harbor ambience under the first three shots, out before the title card
    { name: "harbor ambience", file: "harbor.mp3", from: 0, dur: sh(4).from + 10, vol: 0.9, fadeIn: 30, fadeOut: 30 },
    // Chapter 1: storm off Riga under the sinking ship icons
    { name: "storm", file: "storm.mp3", from: sh(12).from, dur: sh(12).durationInFrames + 10, vol: 0.9, fadeIn: 15, fadeOut: 25 },
    // Chapter 1: wax seal stamps down (hit at 0.67 s into the file)
    { name: "seal stamp", file: "stamp.mp3", from: cueFrame("S19:fast") + 4 - 20, dur: 60, vol: 1, fadeIn: 1, fadeOut: 8 },
    // Chapter 1: shipyard work under the build time-lapse
    { name: "shipyard", file: "shipyard.mp3", from: sh(15).from, dur: span(15, 16), vol: 0.9, fadeIn: 20, fadeOut: 30 },
    // Chapter 2: frost creeping over the rulers
    { name: "frost", file: "frost.mp3", from: sh(35).from, dur: sh(35).durationInFrames, vol: 0.9, fadeIn: 4, fadeOut: 15 },
    // Chapter 3: stone ballast dropping into the hold
    { name: "ballast stones", file: "stones.mp3", from: sh(44).from + 20, dur: 240, vol: 0.9, fadeIn: 8, fadeOut: 30 },
    // Chapter 4: 30 men running across the deck
    { name: "running crew", file: "footsteps.mp3", from: sh(52).from + 10, dur: 180, vol: 0.9, fadeIn: 10, fadeOut: 30 },
    // Chapter 4: timber creaking under the slow-motion roll
    { name: "hull creaking", file: "creak-slow.mp3", from: sh(54).from - 6, dur: sh(54).durationInFrames + 6, vol: 0.9, fadeIn: 10, fadeOut: 20 },
    // Chapter 4: the report's drawer slams shut (slam at 1.18 s into the file; drawer closes at local 66)
    { name: "drawer", file: "drawer.mp3", from: sh(58).from + 66 - 35, dur: 61, vol: 1, fadeIn: 1, fadeOut: 8 },
    // Chapter 5: the sea pours in through the lower gunports (shot 69 into 70)
    { name: "water gushing in", file: "gush.mp3", from: cueFrame("S94:reaches") - 6, dur: 150, vol: 0.85, fadeIn: 12, fadeOut: 30 },
    // Chapter 5: timbers groaning and water churning as she goes over (shot 70, music only)
    { name: "sinking", file: "sink.mp3", from: sh(70).from + 6, dur: sh(70).durationInFrames + 14, vol: 1, fadeIn: 20, fadeOut: 34 },
    // Chapter 6: the big stamps (hit at 0.46 s into the file; the stamp lands ~7 frames after it starts)
    { name: "stamp: arrested", file: "ink-stamp.mp3", from: cueFrame("S101:arrested") + 7 - 14, dur: 45, vol: 1, fadeIn: 1, fadeOut: 8 },
    { name: "stamp: nobody punished", file: "ink-stamp.mp3", from: cueFrame("S113:nobody") + 7 - 14, dur: 45, vol: 1, fadeIn: 1, fadeOut: 8 },
    // Chapter 7: underwater ambience at the wreck and the diving bell
    { name: "underwater (salvage)", file: "underwater.mp3", from: sh(84).from + 20, dur: sh(89).from - sh(84).from - 20, vol: 1, fadeIn: 30, fadeOut: 20, loop: true },
    { name: "underwater (rediscovery)", file: "underwater.mp3", from: sh(92).from, dur: sh(94).from - sh(92).from, vol: 1, fadeIn: 20, fadeOut: 20, loop: true },
    { name: "underwater (raising)", file: "underwater.mp3", from: sh(96).from, dur: sh(99).from - sh(96).from + 10, vol: 0.9, fadeIn: 20, fadeOut: 20, loop: true },
    // Chapter 7: winch and cables lifting her (shots 97–98)
    { name: "winch", file: "winch.mp3", from: sh(97).from, dur: sh(99).from - sh(97).from + 10, vol: 0.9, fadeIn: 10, fadeOut: 25 },
    // Chapter 7: she breaks the surface (shot 99, music only)
    { name: "breaking the surface", file: "surface.mp3", from: sh(99).from, dur: sh(99).durationInFrames, vol: 1, fadeIn: 3, fadeOut: 30 },
    { name: "stamp: better than most", file: "ink-stamp.mp3", from: cueFrame("S138:projects") - 2 + 7 - 14, dur: 45, vol: 0.9, fadeIn: 1, fadeOut: 8 },
  ];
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

export const VasaVideo: React.FC<{ endFrame: number; noCaptions?: boolean }> = ({ endFrame, noCaptions }) => {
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
      {noCaptions ? null : (
        <Sequence name="Captions" layout="none">
          <VasaCaptions />
        </Sequence>
      )}
      {voiceoverSegments
        .filter((s) => s.from < endFrame)
        .map((s, i) => (
          <Sequence key={i} name={`Voiceover ${i + 1}`} from={s.from} layout="none">
            <Audio src={staticFile("vasa/voiceover.mp3")} trimBefore={s.trimBefore} trimAfter={s.trimAfter} />
          </Sequence>
        ))}
      {sfxCues.map((c) => (
        <Sequence key={c.name} name={`SFX: ${c.name}`} from={c.from} durationInFrames={c.dur} layout="none">
          <Audio
            src={staticFile(`vasa/sfx/${c.file}`)}
            loop={c.loop}
            volume={(f) =>
              interpolate(f, [0, c.fadeIn, Math.max(c.fadeIn + 1, c.dur - c.fadeOut), c.dur], [0, c.vol, c.vol, 0], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              })
            }
          />
        </Sequence>
      ))}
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
