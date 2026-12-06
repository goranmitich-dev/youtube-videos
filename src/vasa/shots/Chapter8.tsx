import React from "react";
import { AbsoluteFill, Easing, interpolate, Sequence, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { CameraSpec } from "../three/World";
import { colors, fonts } from "../theme";
import { GridBackground, ParchmentCard, useEnter } from "../ui";
import { ChapterCard } from "./Chapter1_3D";
import { BOW_CAM, HeelGauge, rollAt, runStarts, TestScene } from "./Chapter4";
import { ArchivePhoto, Museum } from "./Chapter7";
import { Crown } from "./Opening2D";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number, e = Easing.inOut(Easing.cubic)) =>
  interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
type V3 = [number, number, number];
const mix3 = (p: number, a: V3, b: V3): V3 => [a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p];

/** Shot 103: chapter card. */
export const Shot103: React.FC = () => <ChapterCard number={8} title="THE VASA SYNDROME" outAt={1000} />;

const Symptom: React.FC<{ n: number; text: string; at: number }> = ({ n, text, at }) => {
  const p = useEnter(at - 4, 14, 14);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 30, opacity: p, translate: `${interpolate(p, [0, 1], [-40, 0])}px 0px` }}>
      <div
        style={{
          width: 70,
          height: 70,
          background: colors.redBright,
          color: colors.white,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 44,
          scale: String(interpolate(p, [0, 1], [1.6, 1])),
        }}
      >
        {n}
      </div>
      <div style={{ fontFamily: fonts.mono, fontSize: 54, fontWeight: 600 }}>{text}</div>
    </div>
  );
};

/** Shot 104: the Vasa syndrome, symptom by symptom. */
export const Shot104: React.FC = () => {
  const head = useEnter(local(104, "S140:vasa") - 8, 200, 16);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 90 }}>
        <div style={{ opacity: head, translate: `0px ${interpolate(head, [0, 1], [60, 0])}px`, rotate: "-1deg" }}>
          <ParchmentCard style={{ padding: "40px 70px 50px", minWidth: 1050 }}>
            <div style={{ fontSize: 34, letterSpacing: 8, opacity: 0.7 }}>DIAGNOSIS</div>
            <div style={{ fontSize: 80, fontWeight: 700, letterSpacing: 3 }}>THE VASA SYNDROME</div>
            <div style={{ height: 3, background: colors.ink, margin: "14px 0 34px" }} />
            <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
              <Symptom n={1} text="CHANGING GOALS" at={local(104, "S140:changing")} />
              <Symptom n={2} text="KEY PERSON LOST" at={local(104, "S140:key")} />
              <Symptom n={3} text="NO MARGIN" at={local(104, "S140:no")} />
              <Symptom n={4} text="FAILED TEST IGNORED" at={local(104, "S140:failed")} />
            </div>
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 105: calm, wide: Vasa in the museum. */
export const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(105);
  const t = (f + shot.from) / 30;
  const k = ramp(f, 0, shot.durationInFrames, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(k, [-17, 3.0, 14], [-14, 2.6, 15]), target: [0, 2.6, 0], fov: 40 };
  return (
    <AbsoluteFill>
      <Museum cam={cam} t={t} />
    </AbsoluteFill>
  );
};

/** Shot 106: callback: the thirty men running across the deck, the gauge swinging; then the king, watching. Fade. */
export const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(106);
  const beat = shot.beats[0].at;
  // Replay the stability test from just before the first run, at normal speed
  const abs = runStarts()[0] - 14 + f;
  const cam = BOW_CAM(0.55 + 0.3 * ramp(f, 0, beat));
  // The mood turns in the pause after "say something", so the king is already there on "Before…"
  const dark = ramp(f, beat - 26, beat + 2, Easing.inOut(Easing.sin));
  const king = ramp(f, beat - 4, beat + 16, Easing.out(Easing.cubic));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill>
        <TestScene cam={cam} absFrame={abs} officer={false} />
        {/* A faded, "memory" look for the callback */}
        <AbsoluteFill style={{ background: "rgba(30,20,10,0.22)", mixBlendMode: "multiply" }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,0.55) 100%)" }} />
        <div style={{ opacity: 1 - dark }}>
          <HeelGauge roll={rollAt(abs)} from={8} />
        </div>
        <AbsoluteFill style={{ background: `rgba(5,8,18,${0.6 * dark})` }} />
        {/* The king at the quay, watching */}
        <div
          style={{
            position: "absolute",
            left: 1640,
            top: 470,
            opacity: king,
            translate: `0px ${interpolate(king, [0, 1], [20, 0])}px`,
            filter: "brightness(0)",
            textAlign: "center",
          }}
        >
          <Crown size={110} />
          <div style={{ width: 90, height: 170, margin: "-6px auto 0", background: "#000", borderRadius: "50px 50px 8px 8px" }} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** How long shot 107 crossfades from the king (shot 106, carried on) to the end card. */
const END_XF = 20;

/** Shot 107: end card over the museum at golden hour. */
export const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(107);
  const fadeIn = ramp(f, 0, END_XF, Easing.inOut(Easing.sin));
  const prev = shotByNumber(106).durationInFrames;
  const card = useEnter(10, 200, 20);
  const fadeOut = ramp(f, shot.durationInFrames - 24, shot.durationInFrames);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {/* Crossfade straight from the king at the quay into the end card */}
      {f < END_XF ? (
        <AbsoluteFill style={{ opacity: 1 - fadeOut }}>
          <Sequence from={-prev} layout="none">
            <Shot106 />
          </Sequence>
        </AbsoluteFill>
      ) : null}
      <AbsoluteFill style={{ opacity: fadeIn * (1 - fadeOut) }}>
        {/* The museum at golden hour (Vasa Museum on the left, Nordic Museum behind) */}
        <ArchivePhoto
          src="vasa/photos/vasa-museum-golden-hour.jpg"
          f={f}
          dur={shot.durationInFrames}
          zoom={[1.04, 1.12]}
          pan={[[0, 0], [3, 1.5]]}
          credit="PHOTO: HOLGER ELLGAARD, 2005 · CC BY-SA 3.0"
        />
        <AbsoluteFill style={{ background: "rgba(0,0,0,0.22)" }} />
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 100 }}>
          <div style={{ opacity: card, scale: String(interpolate(card, [0, 1], [0.94, 1])) }}>
            <ParchmentCard style={{ textAlign: "center", padding: "26px 90px" }}>
              <div style={{ fontSize: 120, fontWeight: 700, letterSpacing: 14 }}>VASA</div>
              <div style={{ fontFamily: fonts.mono, fontSize: 40, letterSpacing: 10, opacity: 0.75 }}>1628</div>
            </ParchmentCard>
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
