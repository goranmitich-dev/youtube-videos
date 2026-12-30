import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, useCurrentFrame } from "remotion";
import { fonts } from "../grid/theme";
import { NewGlennCaptions } from "./Captions";
import { FPS, sentences } from "./data";
import { Picture } from "./Video";

/**
 * Shorts cut from the finished video at sentence boundaries (sentence numbers S#).
 * Vertical only (1080×1920). The picture is the video's own (the chapter clips and cards, without its
 * captions); the captions are set large under it. After rendering, each Short gets the same span of the
 * finished full video's soundtrack (out/newglenn/newglenn-full.mp4), with short fades.
 */
export const NG_SHORTS: { id: string; first: number; last: number; title: string[]; tail?: number }[] = [
  { id: "Oxygen", first: 47, last: 61, title: ["The engine where metal", "can become fuel"] },
  { id: "TestStand", first: 76, last: 88, title: ["The test stand was", "the only launch pad"] },
  { id: "Anomaly", first: 99, last: 107, title: ["The hardest-working word", "in aerospace"] },
  { id: "OnePlace", first: 127, last: 133, title: ["A single point of failure", "is usually a part"] },
  { id: "Production", first: 197, last: 202, title: ["Testing in production,", "with a rocket"] },
];

/** First frame of sentence n (1-based), and the frame its last word ends, on the video's clock. */
const sentenceFrame = (n: number) => Math.round((sentences[n - 1][0].startMs / 1000) * FPS);
const sentenceEndFrame = (n: number) => Math.round((sentences[n - 1][sentences[n - 1].length - 1].endMs / 1000) * FPS);

/** Clip span in video frames: a little before the first sentence, a little after the last (never into the next one). */
export const shortSpan = (first: number, last: number, tail = 30) => {
  const from = Math.max(0, sentenceFrame(first) - 8);
  const to = Math.min(sentenceEndFrame(last) + tail, sentenceFrame(last + 1) - 4);
  return { from, to };
};

type Props = { from: number; to: number; title: readonly string[] };
export const SPANS = NG_SHORTS.map((s) => ({ id: s.id, ...shortSpan(s.first, s.last, s.tail) }));

const Fade: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const o = Math.max(interpolate(f, [0, 8], [1, 0], { extrapolateRight: "clamp" }), interpolate(f, [d - 12, d], [0, 1], { extrapolateLeft: "clamp" }));
  return <AbsoluteFill style={{ background: "#000", opacity: o }} />;
};

const VerticalShort: React.FC<Props> = ({ from, to, title }) => {
  const f = useCurrentFrame();
  const d = to - from;
  const k = 1080 / 1920;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #1b2a4a 0%, #0b1222 70%)" }}>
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
      <div style={{ position: "absolute", top: 580, left: 0, width: 1080, height: 608, overflow: "hidden", boxShadow: "0 20px 60px rgba(0,0,0,0.6)" }}>
        <div style={{ width: 1920, height: 1080, transform: `scale(${k})`, transformOrigin: "0 0", position: "relative" }}>
          <Sequence from={-from} layout="none">
            <Picture />
          </Sequence>
        </div>
      </div>
      <div style={{ position: "absolute", top: 1300, left: 40, width: 1000, height: 300 }}>
        <Sequence from={-from} layout="none">
          <NewGlennCaptions size={62} maxWidth={980} marginBottom={0} align="flex-start" />
        </Sequence>
      </div>
      <div style={{ position: "absolute", top: 1640, left: 0, right: 0, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: "#c9d0de" }}>
        ENGINEERED TO FAIL · FULL VIDEO ON THE CHANNEL
      </div>
      <Fade d={d} />
    </AbsoluteFill>
  );
};

export const NewGlennShortCompositions: React.FC = () => (
  <>
    {NG_SHORTS.map((s) => {
      const { from, to } = shortSpan(s.first, s.last, s.tail);
      return (
        <Composition key={s.id} id={`NewGlennShort${s.id}Vertical`} component={VerticalShort} durationInFrames={to - from} fps={FPS} width={1080} height={1920} defaultProps={{ from, to, title: s.title }} />
      );
    })}
  </>
);
