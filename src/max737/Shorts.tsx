import React from "react";
import { AbsoluteFill, Composition, interpolate, Sequence, useCurrentFrame } from "remotion";
import { CanvasSize } from "../gimli/three/World";
import { Max737Video } from "./Max737Video";
import { MaxCaptions } from "./Captions";
import { MaxRemake } from "./Remake";
import { cueFrame, FPS, sentenceEndFrame, timeline } from "./data";
import { fonts } from "./theme";

/**
 * Shorts cut from the finished 737 MAX video at sentence boundaries (sentence numbers S#).
 * Vertical only (1080×1920). After rendering, the soundtrack is replaced with the same span of the
 * finished full video (out/max737-full.mp4), with short fades.
 */
export const MAX_SHORTS = [
  { id: "Why", first: 30, last: 48, title: ["Why the 737 MAX", "needed MCAS"] },
  { id: "Grew", first: 53, last: 68, title: ["The software fix that got", "four times stronger"] },
  { id: "Alarm", first: 72, last: 80, title: ["The 737 MAX alarm", "airlines had to pay for"] },
  { id: "Promise", first: 21, last: 29, title: ["The promise that", "shaped the 737 MAX"] },
  { id: "Fixed", first: 172, last: 181, title: ["What Boeing changed", "to fix the 737 MAX"] },
] as const;

/** Clip span in video frames: a little before the first sentence, a little after the last (never into the next one or a card). */
export const shortSpan = (first: number, last: number) => {
  const from = Math.max(0, cueFrame(`S${first}`) - 8);
  const end = sentenceEndFrame(last);
  const to = Math.min(end + 30, cueFrame(`S${last + 1}`) - 4);
  // never into a music-only card that follows (the like-and-subscribe card after sentence 80)
  const card = timeline.shots.find((x) => x.kind === "pause" && x.from >= end && x.from < to);
  return { from, to: card ? card.from : to };
};

/**
 * `remake`: the picture is the photoreal remake (./Remake.tsx) in place of the flat version. After rendering, the
 * soundtrack is replaced with the same span (SPANS) of the finished remake full video (out/max737-remake-full.mp4).
 */
type Props = { from: number; to: number; title: readonly string[]; remake?: boolean };
export const SPANS = MAX_SHORTS.map((s) => ({ id: s.id, ...shortSpan(s.first, s.last) }));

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
              <MaxRemake clips="final" from={from} noCaptions />
            ) : (
              <Sequence from={-from} layout="none">
                <Max737Video endFrame={to + 15} noCaptions />
              </Sequence>
            )}
          </CanvasSize.Provider>
        </div>
      </div>
      <div style={{ position: "absolute", top: 1300, left: 40, width: 1000, height: 300 }}>
        <Sequence from={-from} layout="none">
          <MaxCaptions size={62} maxWidth={980} marginBottom={0} align="flex-start" />
        </Sequence>
      </div>
      <div style={{ position: "absolute", top: 1640, left: 0, right: 0, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: "#c9d0de" }}>
        ENGINEERED TO FAIL · FULL VIDEO ON THE CHANNEL
      </div>
      <Fade d={d} />
    </AbsoluteFill>
  );
};

export const MaxShortCompositions: React.FC = () => (
  <>
    {MAX_SHORTS.map((s) => {
      const { from, to } = shortSpan(s.first, s.last);
      return (
        <React.Fragment key={s.id}>
          <Composition id={`MaxShort${s.id}Vertical`} component={VerticalShort} durationInFrames={to - from} fps={FPS} width={1080} height={1920} defaultProps={{ from, to, title: s.title }} />
          <Composition id={`MaxRemakeShort${s.id}Vertical`} component={VerticalShort} durationInFrames={to - from} fps={FPS} width={1080} height={1920} defaultProps={{ from, to, title: s.title, remake: true }} />
        </React.Fragment>
      );
    })}
  </>
);
