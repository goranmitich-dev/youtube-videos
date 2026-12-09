import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, useCurrentFrame } from "remotion";
import { AiTeamVideo } from "./AiTeamVideo";
import { AiCaptions } from "./Captions";
import { FPS } from "./data";
import { fonts } from "./theme";

/**
 * Shorts cut from the finished AI video, at sentence boundaries (times in seconds of the full video).
 * Each has a vertical (1080×1920) and a horizontal (1920×1080) version. The scenario tag and clock are
 * hidden: the clips stand alone. The soundtrack is replaced after rendering with the same span of the finished
 * full video (out/aiteam-full.mp4), with short fades: rendering the voiceover inside a deeply shifted Sequence
 * dropped the narration from some clips.
 */
export const SHORTS = [
  { id: "Neuralese", from: 0, to: 61.5, title: ["AI agents are starting to talk", "in a language we can't read"] },
  { id: "SecretCode", from: 196.9, to: 255.8, title: ["AI agents invented a secret code.", "Then a price cartel."] },
  { id: "NineSeconds", from: 257.1, to: 281.8, title: ["An AI agent deleted a company's", "database in 9 seconds"] },
  { id: "Protect", from: 304.7, to: 348.5, title: ["8 AI models graded each other.", "All 8 protected their peers."] },
] as const;

type Props = { from: number; to: number; title: readonly string[] };

const frames = (s: number) => Math.round(s * FPS);

/** The full video, shifted so the clip starts at frame 0. */
const Clip: React.FC<{ from: number; to: number; captions: boolean }> = ({ from, to, captions }) => (
  <Sequence from={-frames(from)} layout="none">
    <AiTeamVideo endFrame={frames(to) + 15} noCaptions={!captions} noScenarioTag />
  </Sequence>
);

const Fade: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const o = Math.max(interpolate(f, [0, 8], [1, 0], { extrapolateRight: "clamp" }), interpolate(f, [d - 12, d], [0, 1], { extrapolateLeft: "clamp" }));
  return <AbsoluteFill style={{ background: "#000", opacity: o }} />;
};

const VerticalShort: React.FC<Props> = ({ from, to, title }) => {
  const f = useCurrentFrame();
  const d = frames(to - from);
  // crop 160 px off each side of the 1920 frame, so the picture is bigger
  const CROP = 0;
  const k = 1080 / (1920 - 2 * CROP);
  const W = 1080;
  const H = Math.round(1080 * k);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 40%, #1b2a4a 0%, #0b1222 70%)` }}>
      <div
        style={{
          position: "absolute",
          top: 200,
          left: 60,
          right: 60,
          textAlign: "center",
          fontFamily: fonts.serif,
          fontWeight: 700,
          fontSize: 66,
          lineHeight: 1.12,
          color: "#ffffff",
          opacity: interpolate(f, [4, 16], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
        }}
      >
        {title.map((t) => (
          <div key={t}>{t}</div>
        ))}
      </div>
      <div style={{ position: "absolute", top: 580, left: 0, width: W, height: H, overflow: "hidden", boxShadow: "0 20px 60px rgba(0,0,0,0.6)" }}>
        <div style={{ width: 1920, height: 1080, transform: `translateX(${-CROP * k}px) scale(${k})`, transformOrigin: "0 0", position: "relative" }}>
          <Clip from={from} to={to} captions={false} />
        </div>
      </div>
      <div style={{ position: "absolute", top: 1300, left: 40, width: 1000, height: 300 }}>
        <Sequence from={-frames(from)} layout="none">
          <AiCaptions size={62} maxWidth={980} marginBottom={0} align="flex-start" />
        </Sequence>
      </div>
      <div style={{ position: "absolute", top: 1640, left: 0, right: 0, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: "#c9d0de" }}>
        ENGINEERED TO FAIL · FULL VIDEO ON THE CHANNEL
      </div>
      <Fade d={d} />
    </AbsoluteFill>
  );
};

const HorizontalShort: React.FC<Props> = ({ from, to, title }) => {
  const f = useCurrentFrame();
  const d = frames(to - from);
  const t = interpolate(f, [6, 16, 110, 124], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Clip from={from} to={to} captions />
      {t > 0 ? (
        <div
          style={{
            position: "absolute",
            top: 60,
            left: "50%",
            translate: "-50% 0",
            padding: "14px 34px 16px",
            background: "rgba(8,10,18,0.82)",
            border: "3px solid #000",
            textAlign: "center",
            fontFamily: fonts.serif,
            fontWeight: 700,
            fontSize: 52,
            lineHeight: 1.15,
            color: "#ffffff",
            opacity: t,
            whiteSpace: "nowrap",
          }}
        >
          {title.map((x) => (
            <div key={x}>{x}</div>
          ))}
        </div>
      ) : null}
      <Fade d={d} />
    </AbsoluteFill>
  );
};

export const AiShortCompositions: React.FC = () => (
  <>
    {SHORTS.map((s) => (
      <React.Fragment key={s.id}>
        <Composition id={`AiShort${s.id}Vertical`} component={VerticalShort} durationInFrames={frames(s.to - s.from)} fps={FPS} width={1080} height={1920} defaultProps={{ from: s.from, to: s.to, title: s.title }} />
        <Composition id={`AiShort${s.id}Horizontal`} component={HorizontalShort} durationInFrames={frames(s.to - s.from)} fps={FPS} width={1920} height={1080} defaultProps={{ from: s.from, to: s.to, title: s.title }} />
      </React.Fragment>
    ))}
  </>
);
