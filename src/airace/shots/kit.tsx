import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { ParchmentCard } from "../../grid/ui";
import { AI } from "../../aiteam/icons";
import { colors, fonts } from "../../aiteam/theme";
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
              <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 120, color: colors.ink, letterSpacing: 4 }}>{title}</div>
              {sub ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: "#5a4a30", letterSpacing: 5, marginTop: 6 }}>{sub}</div> : null}
            </ParchmentCard>
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** A generic SaaS-style dashboard panel (made-up product, no logos). */
export const Panel: React.FC<{ title: string; x?: number; y?: number; w?: number; h?: number; children?: React.ReactNode; p?: number }> = ({ title, x = 960, y = 430, w = 1200, h = 560, children, p = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, translate: "-50% -50%", background: "#eef1f6", border: "4px solid #0c0f18", borderRadius: 14, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: p, overflow: "hidden" }}>
    <div style={{ height: 64, background: "#1d2740", display: "flex", alignItems: "center", padding: "0 28px", gap: 12 }}>
      {["#ff5f57", "#febc2e", "#28c840"].map((c) => (
        <div key={c} style={{ width: 16, height: 16, borderRadius: 8, background: c }} />
      ))}
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 26, color: "#dfe6f3", marginLeft: 16, letterSpacing: 2 }}>{title}</div>
    </div>
    <div style={{ position: "relative", height: h - 64 }}>{children}</div>
  </div>
);

/** Toggle switch (on 0–1). */
export const Toggle: React.FC<{ on: number; size?: number }> = ({ on, size = 120 }) => (
  <div style={{ width: size * 2, height: size, borderRadius: size / 2, background: on > 0.5 ? AI.orange : "#a8b0c0", border: "4px solid #0c0f18", position: "relative" }}>
    <div style={{ position: "absolute", top: size * 0.08, left: interpolate(on, [0, 1], [size * 0.08, size * 1.08]), width: size * 0.84 - 8, height: size * 0.84 - 8, borderRadius: size, background: "#fff", border: "4px solid #0c0f18" }} />
  </div>
);

/** A simple line chart; series values 0–1 by t in [0,1]; reveal p. */
export const LineChart: React.FC<{ series: { color: string; fn: (t: number) => number; label?: string }[]; p: number; x?: number; y?: number; w?: number; h?: number; dark?: boolean }> = ({ series, p, x = 960, y = 440, w = 1200, h = 560, dark = true }) => {
  const N = 60;
  const ink = dark ? "#cfd6e4" : "#0c0f18";
  return (
    <svg width={w} height={h} style={{ position: "absolute", left: x - w / 2, top: y - h / 2, overflow: "visible" }}>
      <line x1={40} y1={h - 30} x2={w} y2={h - 30} stroke={ink} strokeWidth={4} />
      <line x1={40} y1={0} x2={40} y2={h - 30} stroke={ink} strokeWidth={4} />
      {series.map((s, i) => {
        const pts = Array.from({ length: N + 1 }, (_, k) => k / N)
          .filter((t) => t <= p)
          .map((t) => `${40 + t * (w - 60)},${h - 30 - s.fn(t) * (h - 60)}`)
          .join(" ");
        const last = Math.min(p, 1);
        return (
          <g key={i}>
            <polyline points={pts} fill="none" stroke={s.color} strokeWidth={8} strokeLinejoin="round" strokeLinecap="round" />
            {p > 0.02 ? <circle cx={40 + last * (w - 60)} cy={h - 30 - s.fn(last) * (h - 60)} r={12} fill={s.color} stroke="#000" strokeWidth={3} /> : null}
          </g>
        );
      })}
    </svg>
  );
};

/** Gavel icon. */
export const Gavel: React.FC<{ size?: number; hit?: number }> = ({ size = 260, hit = 0 }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <rect x={10} y={80} width={50} height={10} fill="#6b4a2c" stroke="#000" strokeWidth={3} />
    <g transform={`rotate(${-30 + 30 * hit} 60 60)`}>
      <rect x={30} y={30} width={40} height={20} rx={3} fill="#8a5a3a" stroke="#000" strokeWidth={4} />
      <rect x={47} y={48} width={7} height={44} fill="#8a5a3a" stroke="#000" strokeWidth={3} transform="rotate(40 50 50)" />
    </g>
  </svg>
);

/** Dark backdrop for 2D cards in the scenario chapters. */
export const Dark: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 42%, #18254a 0%, #070b18 75%)" }}>{children}</AbsoluteFill>
);
