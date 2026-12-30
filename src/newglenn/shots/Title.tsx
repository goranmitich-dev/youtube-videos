import React from "react";
import { AbsoluteFill, interpolate, Sequence, useCurrentFrame } from "remotion";
import { colors, fonts } from "../../gpsdown/theme";
import { shots } from "../data";

/**
 * Video 18 (New Glenn): the title card (shot 10, music only). The picture under it is 3D: the night pad
 * with the rocket in its floodlights in the right third (blender/newglenn/ch01.py, scene pad_title). The
 * words stand on the dark sky to the left of it, in the channel's title lettering.
 */
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], C);
const serif = { fontFamily: fonts.serif, fontWeight: 700 } as const;

export const TITLE_SHOT = (() => {
  const s = shots.find((x) => x.n === 10)!;
  return { n: s.n, from: s.from, durationInFrames: s.durationInFrames };
})();

export const TitleShot: React.FC = () => {
  const f = useCurrentFrame();
  const len = TITLE_SHOT.durationInFrames;
  const a = ramp(f, 8, 28);
  const b = ramp(f, 24, 44);
  const out = 1 - ramp(f, len - 14, len - 2);
  const shadow = "0 5px 0 rgba(0,0,0,0.55), 0 0 44px rgba(0,0,0,0.9)";
  return (
    <AbsoluteFill>
      {/* the sky on the left a little darker, so the letters keep their contrast over the haze */}
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(2,5,12,0.62) 0%, rgba(2,5,12,0.4) 42%, rgba(2,5,12,0) 64%)", opacity: Math.max(a, b) * out }} />
      <div style={{ position: "absolute", left: 132, top: 250, opacity: out }}>
        <div style={{ ...serif, fontSize: 148, lineHeight: 1, letterSpacing: interpolate(a, [0, 1], [20, 9]), color: "#fff", opacity: a, whiteSpace: "nowrap", textShadow: shadow }}>NEW GLENN</div>
        <div style={{ ...serif, marginTop: 24, fontSize: 58, lineHeight: 1, letterSpacing: interpolate(b, [0, 1], [12, 5]), color: colors.gold, opacity: b, whiteSpace: "nowrap", textShadow: shadow }}>ONE VALVE, ONE LAUNCH PAD</div>
        <div style={{ width: 560 * ramp(f, 38, 66), height: 7, background: colors.redBright, marginTop: 30, borderRadius: 4 }} />
      </div>
    </AbsoluteFill>
  );
};

/** The title card at its video frames (put this inside a sequence that is on the video's clock). */
export const NewGlennTitle: React.FC<{ from?: number; to?: number }> = ({ from = 0, to = Infinity }) =>
  TITLE_SHOT.from < to && TITLE_SHOT.from + TITLE_SHOT.durationInFrames > from ? (
    <Sequence name="Shot 10: title card" from={TITLE_SHOT.from} durationInFrames={TITLE_SHOT.durationInFrames}>
      <TitleShot />
    </Sequence>
  ) : null;
