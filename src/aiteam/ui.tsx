import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { HappenedTag, useEnter } from "../grid/ui";
import { colors, fonts } from "./theme";

export { HappenedTag };

const clampOpts = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Dark space backdrop for 2D shots: deep navy, faint grid, a few stars. */
export const SpaceBg: React.FC<{ children?: React.ReactNode; tint?: string }> = ({ children, tint }) => (
  <AbsoluteFill
    style={{
      backgroundColor: tint ?? colors.navy,
      backgroundImage: `radial-gradient(ellipse at 50% 40%, rgba(60,90,160,0.18) 0%, rgba(0,0,0,0) 60%), linear-gradient(${colors.grid} 1px, transparent 1px), linear-gradient(90deg, ${colors.grid} 1px, transparent 1px)`,
      backgroundSize: "100% 100%, 60px 60px, 60px 60px",
    }}
  >
    {children}
  </AbsoluteFill>
);

/** A plain news headline card: outlet and date in small type, headline in serif. No logos. */
export const HeadlineCard: React.FC<{ outlet: string; date: string; headline: string; from?: number; x?: number; y?: number; w?: number; rot?: number; size?: number }> = ({ outlet, date, headline, from = 0, x = 960, y = 470, w = 1300, rot = -1, size = 66 }) => {
  const p = useEnter(from, 200, 16);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w,
        translate: `-50% -50%`,
        rotate: `${rot}deg`,
        background: "#f7f5ef",
        color: colors.ink,
        padding: "34px 52px 42px",
        boxShadow: "16px 18px 0 rgba(0,0,0,0.45)",
        opacity: p,
        transform: `translateY(${interpolate(p, [0, 1], [40, 0])}px)`,
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: fonts.mono, fontSize: 26, letterSpacing: 3, color: "#555", borderBottom: "3px solid #1a1a1a", paddingBottom: 12, marginBottom: 22 }}>
        <span style={{ fontWeight: 600 }}>{outlet}</span>
        <span>{date}</span>
      </div>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: size, lineHeight: 1.1 }}>{headline}</div>
    </div>
  );
};

/** Evidence card for a real event: "THIS REALLY HAPPENED" stamp, year, title, a detail line. */
export const EvidenceCard: React.FC<{ year: string; title: React.ReactNode; detail?: string; from?: number; detailFrom?: number; children?: React.ReactNode; x?: number; y?: number; w?: number }> = ({ year, title, detail, from = 0, detailFrom, children, x = 960, y = 470, w = 1180 }) => {
  const p = useEnter(from, 200, 16);
  const d = useEnter(detailFrom ?? from + 20, 200, 14);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", opacity: p, scale: String(0.95 + 0.05 * p) }}>
      <div style={{ background: "rgba(10,16,34,0.92)", border: `2px solid rgba(255,255,255,0.25)`, padding: "36px 46px 40px", boxShadow: "14px 16px 0 rgba(0,0,0,0.4)" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 30 }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 84, color: colors.gold }}>{year}</div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: colors.white, lineHeight: 1.05 }}>{title}</div>
        </div>
        {children ? <div style={{ marginTop: 26 }}>{children}</div> : null}
        {detail ? <div style={{ fontFamily: fonts.mono, fontSize: 36, color: colors.white, opacity: 0.9 * d, marginTop: 24, letterSpacing: 1 }}>{detail}</div> : null}
      </div>
      <div style={{ position: "absolute", top: -34, right: 30 }}>
        <HappenedTag text="THIS REALLY HAPPENED" from={from + 8} />
      </div>
    </div>
  );
};

/** Time tag top-left for the scenario chapters ("DAY 3"). */
export const TimeTag: React.FC<{ text: string; from?: number; sub?: string }> = ({ text, from = 4, sub }) => {
  const p = useEnter(from);
  return (
    <div
      style={{
        position: "absolute",
        top: 76,
        left: 80,
        background: "rgba(0,0,0,0.78)",
        border: "1px solid rgba(255,255,255,0.25)",
        padding: "12px 26px",
        fontFamily: fonts.mono,
        color: colors.white,
        opacity: p,
        translate: `${interpolate(p, [0, 1], [-30, 0])}px 0px`,
      }}
    >
      <div style={{ fontWeight: 600, fontSize: 46, letterSpacing: 4 }}>{text}</div>
      {sub ? <div style={{ fontSize: 28, color: colors.frost, letterSpacing: 2 }}>{sub}</div> : null}
    </div>
  );
};

/** Number that counts up from 0 between frames a and b. */
export const CountUp: React.FC<{ to: number; a: number; b: number; prefix?: string; suffix?: string; style?: React.CSSProperties; decimals?: number }> = ({ to, a, b, prefix = "", suffix = "", style, decimals = 0 }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [a, b], [0, 1], clampOpts);
  const e = 1 - Math.pow(1 - t, 3);
  const v = to * e;
  const s = decimals ? v.toFixed(decimals) : Math.round(v).toLocaleString("en-US");
  return <span style={style}>{prefix + s + suffix}</span>;
};

/** Big centered stat with a small caption line. */
export const BigStat: React.FC<{ value: React.ReactNode; caption?: string; from?: number; color?: string; y?: number; size?: number; capFrom?: number }> = ({ value, caption, from = 0, color = colors.white, y = 440, size = 170, capFrom }) => {
  const p = useEnter(from, 200, 16);
  const c = useEnter(capFrom ?? from + 10, 200, 14);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y, translate: "0 -50%", textAlign: "center", opacity: p }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: size, color, letterSpacing: 2, lineHeight: 1 }}>{value}</div>
      {caption ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.white, letterSpacing: 4, marginTop: 24, opacity: c }}>{caption}</div> : null}
    </div>
  );
};

/** Icon with a label underneath, popping in at `from`. */
export const IconTile: React.FC<{ icon: React.ReactNode; label: string; from?: number; x: number; y: number; dim?: number; badge?: React.ReactNode; size?: number }> = ({ icon, label, from = 0, x, y, dim = 0, badge, size = 34 }) => {
  const p = useEnter(from, 14, 16);
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", display: "flex", flexDirection: "column", alignItems: "center", opacity: Math.min(1, p * 1.4) * (1 - dim * 0.55), scale: String(0.7 + 0.3 * p), filter: dim > 0 ? `grayscale(${dim})` : undefined }}>
      <div style={{ position: "relative" }}>
        {icon}
        {badge ? <div style={{ position: "absolute", right: -20, top: -10 }}>{badge}</div> : null}
      </div>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: size, letterSpacing: 3, color: colors.white, marginTop: 10, whiteSpace: "nowrap" }}>{label}</div>
    </div>
  );
};

/** Checkbox row that ticks at `tick` (or crosses out with `fail`). */
export const CheckRow: React.FC<{ text: string; from: number; tick?: number; fail?: number; y: number; x?: number; size?: number }> = ({ text, from, tick, fail, y, x = 400, size = 50 }) => {
  const f = useCurrentFrame();
  const p = useEnter(from);
  const t = tick === undefined ? 0 : interpolate(f, [tick, tick + 8], [0, 1], clampOpts);
  const x2 = fail === undefined ? 0 : interpolate(f, [fail, fail + 8], [0, 1], clampOpts);
  const box = size * 1.3;
  return (
    <div style={{ position: "absolute", left: x, top: y, display: "flex", alignItems: "center", gap: 30, opacity: p, translate: `${interpolate(p, [0, 1], [-20, 0])}px -50%` }}>
      <svg width={box} height={box} viewBox="0 0 100 100">
        <rect x={6} y={6} width={88} height={88} fill="rgba(0,0,0,0.4)" stroke={colors.white} strokeWidth={6} />
        <path d="M22 52 L42 72 L80 28" fill="none" stroke={colors.ok} strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={90} strokeDashoffset={90 * (1 - t * (1 - x2))} />
        {x2 > 0 ? <path d="M24 24 L76 76 M76 24 L24 76" stroke={colors.alert} strokeWidth={12} strokeLinecap="round" opacity={x2} /> : null}
      </svg>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: size, color: x2 > 0.5 ? colors.alert : colors.white, letterSpacing: 2 }}>{text}</div>
    </div>
  );
};

/** Section title card on the grid. */
export const SectionCard: React.FC<{ text: string; sub?: string; from?: number }> = ({ text, sub, from = 4 }) => {
  const p = useEnter(from, 200, 20);
  const s = useEnter(from + 12, 200, 16);
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", paddingBottom: 80 }}>
      <div style={{ width: interpolate(p, [0, 1], [0, 520]), height: 4, background: colors.gold, marginBottom: 34 }} />
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: colors.white, letterSpacing: 3, opacity: p }}>{text}</div>
      {sub ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: colors.frost, letterSpacing: 6, marginTop: 24, opacity: s }}>{sub}</div> : null}
    </AbsoluteFill>
  );
};

/** Red stamp (rotated box) that slams in at `at`. */
export const Stamp: React.FC<{ text: string; at: number; x?: number; y?: number; size?: number; rot?: number; color?: string }> = ({ text, at, x = 960, y = 540, size = 80, rot = -8, color = colors.alert }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + 6], [0, 1], clampOpts);
  if (f < at) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg`, scale: String(1.6 - 0.6 * p), opacity: p, border: `${size / 10}px solid ${color}`, color, fontFamily: fonts.mono, fontWeight: 600, fontSize: size, letterSpacing: 6, padding: `${size / 6}px ${size / 3}px`, background: "rgba(255,245,240,0.06)", whiteSpace: "nowrap" }}>
      {text}
    </div>
  );
};
