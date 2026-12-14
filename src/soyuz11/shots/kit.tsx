import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ParchmentCard } from "../../grid/ui";
import { colors, fonts } from "../theme";
import { ramp } from "./common";

/** Chapter card: parchment title over a dark backdrop, then it fades as the shot's content (children) comes in at `until`. */
export const ChapterOpen: React.FC<{ title: string; sub?: string; until: number; children?: React.ReactNode; bg?: React.ReactNode }> = ({ title, sub, until, children, bg }) => {
  const f = useCurrentFrame();
  const out = ramp(f, until - 10, until + 6);
  return (
    <AbsoluteFill>
      {f >= until - 10 ? <AbsoluteFill style={{ opacity: out }}>{children}</AbsoluteFill> : null}
      {out < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - out }}>
          {bg ?? <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #1a2850 0%, #070b18 75%)" }} />}
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
            <ParchmentCard from={2} style={{ padding: "34px 90px", textAlign: "center" }}>
              <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, color: colors.ink, letterSpacing: 4, whiteSpace: "nowrap" }}>{title}</div>
              {sub ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: "#5a4a30", letterSpacing: 5, marginTop: 6 }}>{sub}</div> : null}
            </ParchmentCard>
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
/** Dark backdrop for 2D cards in the scenario chapters. */
export const Dark: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 42%, #18254a 0%, #070b18 75%)" }}>{children}</AbsoluteFill>
);

/** Parchment label pinned to a screen point (from toScreen), with a leader line. */
export const PinLabel: React.FC<{ at: [number, number]; text: string; p: number; dx?: number; dy?: number; size?: number }> = ({ at, text, p, dx = 0, dy = -120, size = 30 }) => {
  const [x, y] = at;
  return (
    <AbsoluteFill style={{ opacity: p }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={x} y1={y} x2={x + dx} y2={y + dy} stroke="#14161c" strokeWidth={4} />
        <circle cx={x} cy={y} r={8} fill={colors.gold} stroke="#14161c" strokeWidth={3} />
      </svg>
      <div style={{ position: "absolute", left: x + dx, top: y + dy, translate: "-50% -100%", scale: String(0.85 + 0.15 * p), background: colors.parchment, border: "2px solid #14161c", padding: "6px 16px", fontFamily: fonts.mono, fontWeight: 600, fontSize: size, letterSpacing: 3, color: colors.ink, whiteSpace: "nowrap", boxShadow: "6px 7px 0 rgba(0,0,0,0.4)" }}>{text}</div>
    </AbsoluteFill>
  );
};

/** Dark data box with a big value. */
export const StatBox: React.FC<{ value: string; label?: string; sub?: string; x: number; y: number; p: number; color?: string }> = ({ value, label, sub, x, y, p, color = colors.gold }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, scale: String(0.9 + 0.1 * p), background: "rgba(0,0,0,0.78)", border: "1px solid rgba(255,255,255,0.25)", padding: "18px 34px", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, color: colors.white }}>
    {label ? <div style={{ fontSize: 28, letterSpacing: 4, opacity: 0.8 }}>{label}</div> : null}
    <div style={{ fontSize: 96, color, lineHeight: 1.1 }}>{value}</div>
    {sub ? <div style={{ fontSize: 30, letterSpacing: 4 }}>{sub}</div> : null}
  </div>
);
