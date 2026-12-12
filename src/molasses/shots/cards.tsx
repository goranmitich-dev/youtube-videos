import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { ParchmentCard, useEnter } from "../../grid/ui";
import { colors, fonts } from "../theme";

export { Doc, Person, Bubble, Mark, PriceTag } from "../../ariane5/parts";
export { Stamp } from "../../orbit/ui";

const OUT = "#14161c";
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Night clock, top-left: "−9 MIN" or "1:16:27 A.M.". */
export const Clock: React.FC<{ text: string; sub?: string; from?: number; red?: boolean }> = ({ text, sub, from = 0, red }) => {
  const p = useEnter(from);
  return (
    <div style={{ position: "absolute", top: 70, left: 80, opacity: p, translate: `${(1 - p) * -30}px 0px`, background: "rgba(0,0,0,0.75)", border: `2px solid ${red ? colors.redBright : "rgba(255,255,255,0.3)"}`, padding: "12px 26px" }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 54, color: red ? "#ff8a7a" : colors.garage, letterSpacing: 3 }}>{text}</div>
      {sub ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 24, color: colors.white, letterSpacing: 3, opacity: 0.8 }}>{sub}</div> : null}
    </div>
  );
};

/** A maintenance work-order card. */
export const Ticket: React.FC<{ title: string; no: string; note?: string; x: number; y: number; rot?: number; p?: number }> = ({ title, no, note, x, y, rot = 0, p = 1 }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: 560,
      translate: `-50% ${-50 - (1 - p) * 40}%`,
      rotate: `${rot}deg`,
      opacity: p,
      background: "#f6f1df",
      border: "2px solid #b8ab84",
      boxShadow: "12px 14px 0 rgba(0,0,0,0.45)",
      fontFamily: fonts.mono,
      color: colors.ink,
    }}
  >
    <div style={{ background: "#e5b84c", padding: "8px 22px", fontWeight: 600, fontSize: 24, letterSpacing: 3, display: "flex", justifyContent: "space-between" }}>
      <span>WORK ORDER</span>
      <span>#{no}</span>
    </div>
    <div style={{ padding: "18px 22px 22px" }}>
      <div style={{ fontWeight: 600, fontSize: 40, letterSpacing: 1 }}>{title}</div>
      {note ? <div style={{ fontSize: 24, marginTop: 8, color: "#5a4a30" }}>{note}</div> : null}
      <div style={{ display: "flex", gap: 18, marginTop: 14, fontSize: 22, color: "#5a4a30" }}>
        <span>PRIORITY: ROUTINE</span>
      </div>
    </div>
  </div>
);

/** Month calendar (June 2021 starts on a Tuesday). `marks` maps a day to an icon/label. */
export const Calendar: React.FC<{ month?: string; first?: number; days?: number; marks?: Record<number, { text: string; p: number; color?: string }>; ring?: number; ringP?: number; x?: number; y?: number; scale?: number; p?: number }> = ({
  month = "JUNE 2021",
  first = 2,
  days = 30,
  marks = {},
  ring,
  ringP = 1,
  x = 960,
  y = 500,
  scale = 1,
  p = 1,
}) => {
  const cw = 150;
  const ch = 104;
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", scale: String(scale * (0.96 + 0.04 * p)), opacity: p, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "20px 26px 26px" }}>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, color: colors.ink, textAlign: "center", marginBottom: 8 }}>{month}</div>
      <div style={{ display: "grid", gridTemplateColumns: `repeat(7, ${cw}px)`, fontFamily: fonts.mono, fontWeight: 600, fontSize: 22, color: "#5a4a30", textAlign: "center", letterSpacing: 2 }}>
        {["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"].map((d) => (
          <div key={d}>{d}</div>
        ))}
      </div>
      <div style={{ display: "grid", gridTemplateColumns: `repeat(7, ${cw}px)`, gridAutoRows: `${ch}px`, marginTop: 6 }}>
        {Array.from({ length: first }, (_, i) => (
          <div key={`e${i}`} />
        ))}
        {Array.from({ length: days }, (_, i) => {
          const d = i + 1;
          const m = marks[d];
          return (
            <div key={d} style={{ position: "relative", border: "1px solid rgba(26,26,26,0.25)", fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: colors.ink, padding: "4px 10px" }}>
              {d}
              {m ? (
                <div style={{ position: "absolute", left: 8, right: 8, bottom: 8, background: m.color ?? colors.redBright, color: "#fff", fontSize: 16, letterSpacing: 1, padding: "3px 6px", opacity: m.p, scale: String(0.8 + 0.2 * m.p), textAlign: "center", whiteSpace: "nowrap", overflow: "hidden" }}>{m.text}</div>
              ) : null}
              {ring === d ? <div style={{ position: "absolute", inset: -6, border: `6px solid ${colors.redBright}`, borderRadius: "50%", opacity: ringP }} /> : null}
            </div>
          );
        })}
      </div>
    </div>
  );
};

/** Checklist card: rows tick in (or cross) at given frames. */
export const Checklist: React.FC<{ title: string; rows: { text: string; at: number; mark?: "check" | "cross" | "none"; color?: string }[]; x?: number; y?: number; w?: number; p?: number; size?: number }> = ({ title, rows, x = 960, y = 460, w = 1200, p = 1, size = 42 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", opacity: p, background: colors.parchment, color: colors.ink, padding: "30px 50px 36px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84" }}>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 60, borderBottom: "3px solid #1a1a1a", paddingBottom: 10, marginBottom: 14 }}>{title}</div>
      {rows.map((r, i) => {
        const q = interpolate(f, [r.at, r.at + 10], [0, 1], C);
        const m = r.mark ?? "check";
        return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 26, fontFamily: fonts.mono, fontWeight: 600, fontSize: size, lineHeight: 1.65, opacity: 0.25 + 0.75 * q }}>
            <div style={{ width: 54, height: 54, border: `4px solid ${OUT}`, position: "relative", flex: "none", background: "#f4efe0" }}>
              {m !== "none" ? (
                <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 50, color: m === "check" ? "#1f7a4a" : colors.redBright, opacity: q, scale: String(1.4 - 0.4 * q) }}>{m === "check" ? "✓" : "✗"}</div>
              ) : null}
            </div>
            <span style={{ color: r.color }}>{r.text}</span>
          </div>
        );
      })}
    </div>
  );
};

/** Parchment title card centered (for chapter-like statements and quotes). */
export const QuoteCard: React.FC<{ quote: React.ReactNode; by?: string; from?: number; size?: number }> = ({ quote, by, from = 2, size = 76 }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
    <ParchmentCard from={from} style={{ padding: "40px 80px", textAlign: "center", maxWidth: 1500 }}>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: size, color: colors.ink, lineHeight: 1.15 }}>{quote}</div>
      {by ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: "#5a4a30", letterSpacing: 5, marginTop: 18 }}>{by}</div> : null}
    </ParchmentCard>
  </AbsoluteFill>
);

/** Horizontal timeline with labeled ticks; `marker` slides along it. */
export const TimelineBar: React.FC<{ x0?: number; x1?: number; y?: number; ticks: { at: number; label: string; color?: string; p?: number; above?: boolean }[]; p?: number }> = ({ x0 = 220, x1 = 1700, y = 560, ticks, p = 1 }) => (
  <AbsoluteFill style={{ opacity: p }}>
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <line x1={x0} y1={y} x2={x0 + (x1 - x0) * Math.min(1, p * 1.2)} y2={y} stroke={colors.white} strokeWidth={6} />
      {ticks.map((t, i) => {
        const x = x0 + (x1 - x0) * t.at;
        const q = t.p ?? 1;
        return (
          <g key={i} opacity={q}>
            <line x1={x} y1={y - 24} x2={x} y2={y + 24} stroke={t.color ?? colors.white} strokeWidth={6} />
            <circle cx={x} cy={y} r={14} fill={t.color ?? colors.white} />
            <text x={x} y={t.above ? y - 50 : y + 74} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={32} fill={t.color ?? colors.white} letterSpacing={2}>
              {t.label}
            </text>
          </g>
        );
      })}
    </svg>
  </AbsoluteFill>
);

/** Project board: rows with a status chip that lights up. */
export const Board: React.FC<{ rows: { text: string; status: string; on: number; color: string }[]; title?: string; p?: number }> = ({ rows, title = "BUILDING PROJECTS · SPRING 2021", p = 1 }) => (
  <div style={{ position: "absolute", left: 960, top: 450, translate: "-50% -50%", width: 1400, opacity: p, background: "#101830", border: "2px solid rgba(255,255,255,0.25)", padding: "30px 44px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)" }}>
    <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: colors.white, opacity: 0.7, marginBottom: 18 }}>{title}</div>
    {rows.map((r, i) => (
      <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "18px 0", borderTop: i ? "1px solid rgba(255,255,255,0.15)" : undefined }}>
        <span style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.white }}>{r.text}</span>
        <span style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, letterSpacing: 3, padding: "8px 20px", color: r.on > 0.5 ? "#0b1329" : "rgba(255,255,255,0.4)", background: r.on > 0 ? r.color : "transparent", border: `3px solid ${r.on > 0 ? r.color : "rgba(255,255,255,0.3)"}`, opacity: 0.4 + 0.6 * Math.max(r.on, 0.0001) }}>{r.status}</span>
      </div>
    ))}
  </div>
);
