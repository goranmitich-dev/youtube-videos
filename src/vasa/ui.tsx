import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { colors, fonts } from "./theme";

/** 0→1 entrance driven by a spring, starting at local frame `from`. */
export const useEnter = (from = 0, damping = 200, durationInFrames = 18) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({
    frame: frame - from,
    fps,
    config: { damping },
    durationInFrames,
  });
};

/** Linear-ish 0→1 progress between two local frames, eased. */
export const useProgress = (from: number, to: number) => {
  const frame = useCurrentFrame();
  return interpolate(frame, [from, to], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
};

export const GridBackground: React.FC<{ children?: React.ReactNode }> = ({
  children,
}) => (
  <AbsoluteFill
    style={{
      backgroundColor: colors.navy,
      backgroundImage: `linear-gradient(${colors.grid} 1px, transparent 1px), linear-gradient(90deg, ${colors.grid} 1px, transparent 1px)`,
      backgroundSize: "60px 60px",
    }}
  >
    {children}
  </AbsoluteFill>
);

/** Vignette + thin letterbox, drawn over everything except captions. */
export const Finish: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)",
      }}
    />
    <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 36, background: "#000" }} />
    <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: 36, background: "#000" }} />
  </AbsoluteFill>
);

const parchmentBox: React.CSSProperties = {
  backgroundColor: colors.parchment,
  color: colors.ink,
  border: `2px solid ${colors.ink}`,
  boxShadow: "6px 8px 0 rgba(0,0,0,0.35)",
  fontFamily: fonts.serif,
};

/** Parchment date stamp, top-left. */
export const DateBox: React.FC<{ text: string; from?: number }> = ({
  text,
  from = 0,
}) => {
  const p = useEnter(from);
  return (
    <div
      style={{
        ...parchmentBox,
        position: "absolute",
        top: 80,
        left: 80,
        padding: "12px 26px",
        fontSize: 40,
        fontWeight: 600,
        letterSpacing: 3,
        opacity: p,
        translate: `${interpolate(p, [0, 1], [-30, 0])}px 0px`,
      }}
    >
      {text}
    </div>
  );
};

/** Black monospace data box, top-right. */
export const DataBox: React.FC<{
  rows: { label: string; value: React.ReactNode; color?: string }[];
  from?: number;
}> = ({ rows, from = 0 }) => {
  const p = useEnter(from);
  return (
    <div
      style={{
        position: "absolute",
        top: 80,
        right: 80,
        background: "rgba(0,0,0,0.78)",
        border: "1px solid rgba(255,255,255,0.25)",
        padding: "16px 24px",
        fontFamily: fonts.mono,
        color: colors.white,
        fontSize: 32,
        lineHeight: 1.45,
        minWidth: 360,
        opacity: p,
        translate: `${interpolate(p, [0, 1], [30, 0])}px 0px`,
      }}
    >
      {rows.map((r) => (
        <div key={r.label} style={{ display: "flex", justifyContent: "space-between", gap: 32 }}>
          <span style={{ opacity: 0.6 }}>{r.label}</span>
          <span style={{ color: r.color ?? colors.white, fontWeight: 600 }}>{r.value}</span>
        </div>
      ))}
    </div>
  );
};

/**
 * Callout label: parchment box at (x, y) joined to a pin at (pinX, pinY)
 * by a line that draws itself on. Coordinates are in video pixels.
 */
export const Label: React.FC<{
  text: string;
  sub?: string;
  x: number;
  y: number;
  pinX: number;
  pinY: number;
  from?: number;
  fontSize?: number;
}> = ({ text, sub, x, y, pinX, pinY, from = 0, fontSize = 36 }) => {
  const frame = useCurrentFrame();
  const line = interpolate(frame - from, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const box = useEnter(from + 8);
  const len = Math.hypot(pinX - x, pinY - y);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width="100%" height="100%" style={{ position: "absolute" }}>
        <line
          x1={pinX}
          y1={pinY}
          x2={x}
          y2={y}
          stroke={colors.ink}
          strokeWidth={3}
          strokeDasharray={len}
          strokeDashoffset={len * (1 - line)}
        />
        <circle cx={pinX} cy={pinY} r={9 * Math.min(1, line * 3)} fill={colors.redBright} stroke={colors.white} strokeWidth={3} />
      </svg>
      <div
        style={{
          ...parchmentBox,
          position: "absolute",
          left: x,
          top: y,
          translate: "-50% -50%",
          padding: "10px 22px",
          fontSize,
          fontWeight: 700,
          letterSpacing: 2,
          whiteSpace: "nowrap",
          opacity: box,
          scale: String(interpolate(box, [0, 1], [0.9, 1])),
          textAlign: "center",
        }}
      >
        {text}
        {sub ? (
          <div style={{ fontSize: fontSize * 0.6, fontWeight: 500, letterSpacing: 1.5, marginTop: 2 }}>
            {sub}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

/** Centered parchment card for titles, quotes and kinetic text. */
export const ParchmentCard: React.FC<{
  children: React.ReactNode;
  from?: number;
  style?: React.CSSProperties;
}> = ({ children, from = 0, style }) => {
  const p = useEnter(from);
  return (
    <div
      style={{
        ...parchmentBox,
        padding: "28px 48px",
        opacity: p,
        scale: String(interpolate(p, [0, 1], [0.92, 1])),
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** Fade a whole shot in and/or out over a few frames. */
export const Fade: React.FC<{
  children: React.ReactNode;
  durationInFrames: number;
  inFrames?: number;
  outFrames?: number;
}> = ({ children, durationInFrames, inFrames = 0, outFrames = 0 }) => {
  const frame = useCurrentFrame();
  const opIn = inFrames ? interpolate(frame, [0, inFrames], [0, 1], { extrapolateRight: "clamp" }) : 1;
  const opOut = outFrames
    ? interpolate(frame, [durationInFrames - outFrames, durationInFrames], [1, 0], { extrapolateLeft: "clamp" })
    : 1;
  return <AbsoluteFill style={{ opacity: Math.min(opIn, opOut) }}>{children}</AbsoluteFill>;
};
