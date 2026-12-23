import React from "react";
import { useCurrentFrame } from "remotion";
import { colors } from "../theme";
import { ramp, Typewriter } from "./common";
import { INK, mono, OUT, serif } from "./kit";

/** Date typed in a black box, top-left. */
export const DateType: React.FC<{ text: string; from?: number; y?: number }> = ({ text, from = 4, y = 80 }) => {
  const f = useCurrentFrame();
  const p = ramp(f, from - 4, from + 4);
  return (
    <div style={{ position: "absolute", top: y, left: 80, opacity: p, background: "rgba(0,0,0,0.75)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text={text} from={from} perChar={2} style={{ fontSize: 44, letterSpacing: 4 }} />
    </div>
  );
};

/** A framed window onto a full-frame (1920×1080) layer: shows the w×h area around (cx, cy) of the child at (x, y). */
export const Inset: React.FC<{ x: number; y: number; w: number; h: number; p?: number; cx?: number; cy?: number; children: React.ReactNode; label?: string }> = ({ x, y, w, h, p = 1, cx = 960, cy = 540, children, label }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, overflow: "hidden", border: `4px solid ${INK}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.4)", opacity: p, translate: `${(1 - p) * 40}px 0px`, background: colors.navy }}>
    <div style={{ position: "absolute", left: w / 2 - cx, top: h / 2 - cy, width: 1920, height: 1080 }}>{children}</div>
    {label ? <div style={{ position: "absolute", left: 0, bottom: 0, background: "rgba(0,0,0,0.75)", color: colors.white, padding: "4px 14px", ...mono, fontSize: 22, letterSpacing: 2 }}>{label}</div> : null}
  </div>
);

/** A parchment card (div) at a point. */
export const PCard: React.FC<{ x: number; y: number; w?: number; p?: number; rot?: number; children: React.ReactNode; pad?: string; s?: number }> = ({ x, y, w, p = 1, rot = 0, children, pad = "26px 44px", s = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", rotate: `${rot}deg`, scale: String(s * (0.94 + 0.06 * p)), opacity: p, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: pad, boxSizing: "border-box", textAlign: "center" }}>{children}</div>
);

/** A numbered symptom card for the diagnosis chapter. */
export const SymptomCard: React.FC<{ n: number; text: string; p?: number; textP?: number; y?: number; s?: number; x?: number }> = ({ n, text, p = 1, textP = 1, y = 470, s = 1, x = 960 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 1320, translate: "-50% -50%", scale: String(s * (0.95 + 0.05 * p)), opacity: p, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", display: "flex", alignItems: "center", boxSizing: "border-box" }}>
    <div style={{ ...serif, fontSize: 190, width: 220, textAlign: "center", color: colors.redBright, borderRight: `4px solid ${OUT}`, lineHeight: 1.15, flexShrink: 0 }}>{n}</div>
    <div style={{ padding: "20px 44px" }}>
      <div style={{ ...mono, fontSize: 24, letterSpacing: 5, color: "#5a4a30" }}>THE EXPERIMENTAL SYNDROME · SYMPTOM {n} OF 4</div>
      <div style={{ ...serif, fontSize: 68, lineHeight: 1.08, marginTop: 10, opacity: textP }}>{text}</div>
    </div>
  </div>
);

/** A kinetic card: one big line on parchment, centered. */
export const Big: React.FC<{ text: React.ReactNode; sub?: string; from?: number; y?: number; size?: number; w?: number }> = ({ text, sub, from = 2, y = 470, size = 110, w }) => {
  const f = useCurrentFrame();
  return (
    <PCard x={960} y={y} w={w} p={ramp(f, from, from + 9)} rot={-1} pad="34px 80px">
      <div style={{ ...serif, fontSize: size, letterSpacing: 3, lineHeight: 1.06, whiteSpace: "pre-line" }}>{text}</div>
      {sub ? <div style={{ ...mono, fontSize: 34, letterSpacing: 5, color: "#5a4a30", marginTop: 12 }}>{sub}</div> : null}
    </PCard>
  );
};
