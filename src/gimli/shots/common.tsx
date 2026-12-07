import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { GridBackground, ParchmentCard, useEnter } from "../ui";

export { clamp, lerp, local, mix3, PlaneIcon } from "./Chapter1";
export type { V3 } from "./Chapter1";

/** Chapter title card over the first frames of a chapter's first shot. */
export const ChapterCard: React.FC<{ number: number; title: string; outAt: number }> = ({ number, title, outAt }) => {
  const f = useCurrentFrame();
  const p = useEnter(0, 200, 16);
  const out = interpolate(f, [outAt, outAt + 10], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (out <= 0) return null;
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <GridBackground>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          <div style={{ opacity: p, scale: String(interpolate(p, [0, 1], [0.94, 1])) }}>
            <ParchmentCard style={{ textAlign: "center", padding: "30px 80px" }}>
              <div style={{ fontFamily: fonts.mono, fontSize: 34, letterSpacing: 8, opacity: 0.7 }}>CHAPTER {number}</div>
              <div style={{ fontSize: 96, fontWeight: 700, letterSpacing: 6, marginTop: 6 }}>{title}</div>
            </ParchmentCard>
          </div>
        </AbsoluteFill>
      </GridBackground>
    </AbsoluteFill>
  );
};

/** A unit chip: kilograms teal, pounds orange. */
export const Unit: React.FC<{ u: "kg" | "lb" | string; size?: number; style?: React.CSSProperties }> = ({ u, size = 40, style }) => {
  const c = u === "kg" || u === "KILOGRAMS" ? colors.kg : u === "lb" || u === "POUNDS" ? colors.lb : colors.ink;
  return (
    <span
      style={{
        display: "inline-block",
        background: c,
        color: "#fff",
        fontFamily: fonts.mono,
        fontWeight: 600,
        fontSize: size,
        padding: `${size * 0.08}px ${size * 0.35}px`,
        borderRadius: size * 0.15,
        border: `2px solid ${colors.ink}`,
        lineHeight: 1.15,
        ...style,
      }}
    >
      {u}
    </span>
  );
};
