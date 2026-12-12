import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, useCurrentFrame } from "remotion";
import { CanvasSize } from "../gimli/three/World";
import { SurfsideVideo } from "./SurfsideVideo";
import { SurfCaptions } from "./Captions";
import { cueFrame, FPS, sentenceEndFrame } from "./data";
import { fonts } from "./theme";

/**
 * Shorts cut from the finished Surfside video at sentence boundaries (sentence numbers S#).
 * Vertical only (1080×1920). After rendering, the soundtrack is replaced with the same span of the
 * finished full video (out/surfside-full.mp4), with short fades.
 */
export const SURF_SHORTS = [
  { id: "Punching", first: 29, last: 40, title: ["How a concrete slab", "fails at a column"] },
  { id: "Drawings", first: 41, last: 52, title: ["The condo that didn't match", "its own drawings"] },
  { id: "Budget", first: 72, last: 83, title: ["The repair that kept", "moving to next year"] },
  { id: "Signs", first: 85, last: 105, title: ["Three weeks of warnings that", "didn't look like warnings"] },
  { id: "Diagnosis", first: 142, last: 171, title: ["Why the Surfside condo", "collapsed, in 5 symptoms"] },
] as const;

/** Clip span in video frames: a little before the first sentence, a little after the last (never into the next one). */
export const shortSpan = (first: number, last: number) => {
  const from = Math.max(0, cueFrame(`S${first}`) - 8);
  const to = Math.min(sentenceEndFrame(last) + 30, cueFrame(`S${last + 1}`) - 4);
  return { from, to };
};

type Props = { from: number; to: number; title: readonly string[] };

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
          <CanvasSize.Provider value={{ width: 1920, height: 1080 }}>
            <Sequence from={-from} layout="none">
              <SurfsideVideo endFrame={to + 15} noCaptions />
            </Sequence>
          </CanvasSize.Provider>
        </div>
      </div>
      <div style={{ position: "absolute", top: 1300, left: 40, width: 1000, height: 300 }}>
        <Sequence from={-from} layout="none">
          <SurfCaptions size={62} maxWidth={980} marginBottom={0} align="flex-start" />
        </Sequence>
      </div>
      <div style={{ position: "absolute", top: 1640, left: 0, right: 0, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: "#c9d0de" }}>
        ENGINEERED TO FAIL · FULL VIDEO ON THE CHANNEL
      </div>
      <Fade d={d} />
    </AbsoluteFill>
  );
};

export const SurfShortCompositions: React.FC = () => (
  <>
    {SURF_SHORTS.map((s) => {
      const { from, to } = shortSpan(s.first, s.last);
      return (
        <Composition key={s.id} id={`SurfShort${s.id}Vertical`} component={VerticalShort} durationInFrames={to - from} fps={FPS} width={1080} height={1920} defaultProps={{ from, to, title: s.title }} />
      );
    })}
  </>
);
