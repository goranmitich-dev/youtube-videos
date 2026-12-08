import React from "react";
import { AbsoluteFill, Easing, interpolate } from "remotion";
import { Tag } from "../../grid/shots/common";
import { cueFrame, shotByNumber } from "../data";
import { colors, fonts } from "../theme";
import { useEnter } from "../../grid/ui";

export { Tag, Typewriter, Center } from "../../grid/shots/common";

/** Duration of shot n (until the next shot starts). */
export const shotLen = (n: number) => shotByNumber(n).durationInFrames;
/** Cue as a frame local to shot n. */
export const at = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
/** Frame of beat i local to shot n. */
export const beatAt = (n: number, i: number) => shotByNumber(n).beats[i].at;

const ease = Easing.inOut(Easing.cubic);
export const ramp = (f: number, a: number, b: number, from = 0, to = 1, easing = ease) =>
  interpolate(f, [a, b], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing });

/** Label centered near the top (stays in the top two-thirds). */
export const TopTag: React.FC<{ children: React.ReactNode; from?: number; color?: string; size?: number; top?: number }> = ({ children, from = 4, color = colors.white, size = 50, top = 100 }) => (
  <div style={{ position: "absolute", top, width: "100%", display: "flex", justifyContent: "center" }}>
    <Tag from={from} size={size} color={color}>
      {children}
    </Tag>
  </div>
);

/** Place and date tag, top-left, for the event chapters. */
export const PlaceTag: React.FC<{ text: string; from?: number }> = ({ text, from = 6 }) => {
  const p = useEnter(from);
  return (
    <div
      style={{
        position: "absolute",
        top: 80,
        left: 80,
        background: "rgba(0,0,0,0.72)",
        border: "1px solid rgba(255,255,255,0.25)",
        padding: "10px 22px",
        fontFamily: fonts.mono,
        fontWeight: 600,
        fontSize: 30,
        letterSpacing: 3,
        color: colors.white,
        opacity: p,
        translate: `${interpolate(p, [0, 1], [-30, 0])}px 0px`,
      }}
    >
      {text}
    </div>
  );
};

/** Blueprint paper: deep blue with a fine white grid. */
export const Blueprint: React.FC<{ children?: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill
    style={{
      backgroundColor: colors.blue,
      backgroundImage: `linear-gradient(rgba(233,241,251,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(233,241,251,0.08) 1px, transparent 1px), linear-gradient(rgba(233,241,251,0.04) 1px, transparent 1px), linear-gradient(90deg, rgba(233,241,251,0.04) 1px, transparent 1px)`,
      backgroundSize: "120px 120px, 120px 120px, 24px 24px, 24px 24px",
      ...style,
    }}
  >
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(5,15,35,0.55) 100%)" }} />
    {children}
  </AbsoluteFill>
);

/** Big centered statement in serif. */
export const Statement: React.FC<{ text: React.ReactNode; color?: string; size?: number; from?: number; style?: React.CSSProperties }> = ({ text, color = colors.white, size = 110, from = 2, style }) => {
  const p = useEnter(from, 200, 16);
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60 }}>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: size, letterSpacing: 3, color, opacity: p, scale: String(0.94 + 0.06 * p), textAlign: "center", lineHeight: 1.12, ...style }}>{text}</div>
    </AbsoluteFill>
  );
};

/** Label in the empty right half (for the rope shots). */
export const SideTag: React.FC<{ children: React.ReactNode; from?: number; color?: string; size?: number; top?: number; left?: number }> = ({ children, from = 4, color = colors.white, size = 50, top = 560, left = 1240 }) => (
  <div style={{ position: "absolute", top, left }}>
    <Tag from={from} size={size} color={color}>
      {children}
    </Tag>
  </div>
);
