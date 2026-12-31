import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, useCurrentFrame } from "remotion";
import { CanvasSize } from "../gimli/three/World";
import { TitanVideo } from "./TitanVideo";
import { TitanRemake } from "./Remake";
import { TitanCaptions } from "./Captions";
import { cueFrame, FPS, sentenceEndFrame } from "./data";
import { fonts } from "./theme";

/**
 * Shorts cut from the finished Titan video at sentence boundaries (sentence numbers S#).
 * Vertical only (1080×1920). After rendering, the soundtrack is replaced with the same span of the
 * finished full video (out/titan-full.mp4), with short fades.
 */
export const TITAN_SHORTS: { id: string; first: number; last: number; title: string[]; tail?: number }[] = [
  { id: "Pressure", first: 16, last: 25, title: ["Three tons on", "every square inch"] },
  { id: "Carbon", first: 31, last: 37, title: ["The problem with a", "carbon fiber submarine"] },
  // S82 ends at the cut into the like-and-subscribe hold: stop before that card comes up (8 frames into its shot) and
  // before its voice starts (12 frames in; the remake shortened both on 2026-12-30)
  { id: "Untested", first: 71, last: 82, title: ["The Titan hull design", "was never tested on a model"], tail: 12 },
  { id: "Renamed", first: 88, last: 96, title: ["There is no", "\"experimental\" submersible"] },
  { id: "Graph", first: 118, last: 128, title: ["The Titan warning", "on the wrong graph"] },
];

/** Clip span in video frames: a little before the first sentence, a little after the last (never into the next one). */
export const shortSpan = (first: number, last: number, tail = 30) => {
  const from = Math.max(0, cueFrame(`S${first}`) - 8);
  const to = Math.min(sentenceEndFrame(last) + tail, cueFrame(`S${last + 1}`) - 4);
  return { from, to };
};

/** `remake`: the picture is the photoreal remake (src/titan/Remake.tsx) in place of the 2026-12 flat version. */
type Props = { from: number; to: number; title: readonly string[]; remake?: boolean };
export const SPANS = TITAN_SHORTS.map((s) => ({ id: s.id, ...shortSpan(s.first, s.last, s.tail) }));

const Fade: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const o = Math.max(interpolate(f, [0, 8], [1, 0], { extrapolateRight: "clamp" }), interpolate(f, [d - 12, d], [0, 1], { extrapolateLeft: "clamp" }));
  return <AbsoluteFill style={{ background: "#000", opacity: o }} />;
};

const VerticalShort: React.FC<Props> = ({ from, to, title, remake }) => {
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
          <CanvasSize.Provider value={{ width: 1920, height: 1080 }}>
            {remake ? (
              <TitanRemake clips="final" from={from} noCaptions />
            ) : (
              <Sequence from={-from} layout="none">
                <TitanVideo endFrame={to + 15} noCaptions />
              </Sequence>
            )}
          </CanvasSize.Provider>
        </div>
      </div>
      <div style={{ position: "absolute", top: 1300, left: 40, width: 1000, height: 300 }}>
        <Sequence from={-from} layout="none">
          <TitanCaptions size={62} maxWidth={980} marginBottom={0} align="flex-start" />
        </Sequence>
      </div>
      <div style={{ position: "absolute", top: 1640, left: 0, right: 0, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: "#c9d0de" }}>
        ENGINEERED TO FAIL · FULL VIDEO ON THE CHANNEL
      </div>
      <Fade d={d} />
    </AbsoluteFill>
  );
};

export const TitanShortCompositions: React.FC = () => (
  <>
    {TITAN_SHORTS.map((s) => {
      const { from, to } = shortSpan(s.first, s.last, s.tail);
      return (
        <React.Fragment key={s.id}>
          <Composition id={`TitanShort${s.id}Vertical`} component={VerticalShort} durationInFrames={to - from} fps={FPS} width={1080} height={1920} defaultProps={{ from, to, title: s.title }} />
          <Composition id={`TitanRemakeShort${s.id}Vertical`} component={VerticalShort} durationInFrames={to - from} fps={FPS} width={1080} height={1920} defaultProps={{ from, to, title: s.title, remake: true }} />
        </React.Fragment>
      );
    })}
  </>
);
