import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { commentWord } from "../remind";
import { colors, fonts } from "../theme";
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

/**
 * The comment call to action. g = frames since comment.mp3 started. A comment box types itself from
 * "Drop", the COMMENT button is clicked on "comment", and a heart pops on "love". word = where a word of the
 * clip starts, in frames; it defaults to Titan's clip (since 2026-12-31 the "I'd love to hear from you!"
 * recording), so a video with its own recording passes its own.
 */
export const CommentCard: React.FC<{ g: number; word?: (w: string) => number }> = ({ g, word = commentWord }) => {
  const cl = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const pop = (a: number) => interpolate(g, [a, a + 8], [0, 1], { ...cl, easing: Easing.out(Easing.back(2)) });
  const DROP = word("drop");
  const POST = word("comment") + 4;
  const LOVE = word("love");
  const IDEA = word("idea");
  const text = "What should the next video be?";
  const typed = text.slice(0, Math.round(interpolate(g, [DROP - 34, POST - 8], [0, text.length], cl)));
  const posted = g >= POST;
  const press = 1 - 0.1 * interpolate(g, [POST - 2, POST, POST + 4], [0, 1, 0], cl);
  const cx = interpolate(g, [0, POST - 16, POST - 2, POST + 40], [1560, 1500, 1440, 1620], { ...cl, easing: Easing.inOut(Easing.quad) });
  const cy = interpolate(g, [0, POST - 16, POST - 2, POST + 40], [940, 800, 700, 900], { ...cl, easing: Easing.inOut(Easing.quad) });
  const chip = (t: string, a: number, x: number) => (
    <div style={{ position: "absolute", left: x, top: 250, translate: "-50% -50%", scale: String(pop(a)), opacity: pop(a) > 0 ? 1 : 0, background: colors.parchment, color: colors.ink, border: `4px solid ${colors.ink}`, boxShadow: "8px 10px 0 rgba(0,0,0,0.4)", padding: "16px 34px", fontFamily: fonts.serif, fontWeight: 700, fontSize: 46, letterSpacing: 4, whiteSpace: "nowrap" }}>{t}</div>
  );
  return (
    <AbsoluteFill>
      {chip("A QUESTION?", 2, 470)}
      {chip("AN IDEA FOR THE NEXT VIDEO?", Math.max(10, IDEA - 14), 1230)}
      <div style={{ position: "absolute", left: 960, top: 560, width: 1240, translate: "-50% -50%", scale: String(0.9 + 0.1 * pop(DROP - 44)), opacity: pop(DROP - 44) > 0 ? 1 : 0, background: "#f4efe2", border: `4px solid ${colors.ink}`, borderRadius: 18, boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", padding: "30px 36px 28px" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 26, letterSpacing: 4, color: "#5a4a30" }}>{posted ? "1 COMMENT" : "COMMENTS"}</div>
        <div style={{ marginTop: 18, minHeight: 78, borderBottom: `4px solid ${posted ? "#b8ab84" : "#1f6fd1"}`, fontFamily: fonts.sans, fontWeight: 600, fontSize: 50, color: typed ? colors.ink : "#9a8f76", paddingBottom: 10, whiteSpace: "nowrap" }}>
          {typed || "Add a comment…"}
          {!posted && g > DROP - 40 && Math.floor(g / 8) % 2 === 0 ? <span style={{ color: "#1f6fd1" }}>|</span> : null}
        </div>
        <div style={{ display: "flex", justifyContent: "flex-end", alignItems: "center", gap: 26, marginTop: 22 }}>
          <div style={{ fontSize: 60, scale: String(pop(LOVE) * (1 + 0.15 * Math.sin(Math.max(0, g - LOVE) / 4) * (g > LOVE ? 1 : 0))), opacity: g >= LOVE ? 1 : 0, color: "#d6262e" }}>♥</div>
          <div style={{ scale: String(press), background: posted ? "#4a4e55" : "#1f6fd1", color: "#fff", borderRadius: 40, padding: "14px 40px", fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, letterSpacing: 3, border: `4px solid ${colors.ink}` }}>{posted ? "POSTED ✓" : "COMMENT"}</div>
        </div>
      </div>
      <svg width={70} height={84} viewBox="0 0 70 84" style={{ position: "absolute", left: cx, top: cy, opacity: interpolate(g, [DROP - 40, DROP - 30], [0, 1], cl) }}>
        <path d="M 6 4 L 6 66 L 22 52 L 34 78 L 46 72 L 34 47 L 56 47 Z" fill="#fff" stroke="#111" strokeWidth={5} strokeLinejoin="round" />
      </svg>
    </AbsoluteFill>
  );
};
