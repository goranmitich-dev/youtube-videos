import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { BlackTag } from "../../max737/shots/kit";
import { colors, fonts } from "../theme";
import { ramp } from "./common";

/*
 * Titan 2D kit. Everything draws in 1920×1080 video pixels; SVG parts go inside <Svg>.
 * New for this video: the depth column, the hull-wall cross-section (the only place the failure is
 * drawn, as a line diagram), strain plots, the hit counter with its light, job-title badges with no
 * face and no name, and five empty seats (the only stand-in for the people on board).
 * No people, no wreckage, no logos or seals.
 */

export { Navy, Mark, Struck } from "../../soyuz11/shots/parts";
export { PostMortem, Svg, T, Draw } from "../../keybridge/shots/kb";
export { BlackTag, Line, FadeIn, Layer, Zoom, Box, Arrow, GeoMap, proj, Town } from "../../max737/shots/kit";
export type { MapView } from "../../max737/shots/kit";
export { Stamp } from "../../orbit/ui";
export { ramp };

export const INK = "#e9f1fb";
export const OUT = "#14161c";
export const GRAY = "#4a5570";
export const GOLD = colors.gold;
export const RED = "#e2483b";
export const OK = colors.ok;
export const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
export const serif = { fontFamily: fonts.serif, fontWeight: 700 } as const;
const MONO = "IBM Plex Mono";
const SERIF = "EB Garamond";

/** Tag that eases in at frame a (top-left by default). */
export const TagAt: React.FC<{ a: number; text: React.ReactNode; sub?: string; x?: number; y?: number; red?: boolean; color?: string; size?: number; anchor?: "left" | "center" | "right"; out?: number }> = ({ a, out, ...r }) => {
  const f = useCurrentFrame();
  return <BlackTag p={ramp(f, a, a + 10) * (out === undefined ? 1 : 1 - ramp(f, out, out + 8))} {...r} />;
};
/** The shot's on-screen line: a tag centered at the top. */
export const Cap: React.FC<{ a?: number; text: React.ReactNode; sub?: string; y?: number; red?: boolean; color?: string; size?: number; out?: number }> = ({ a = 4, y = 56, size = 42, ...r }) => <TagAt a={a} x={960} y={y} anchor="center" size={size} {...r} />;

/** A chapter's heading words, big, over the first frames of its first shot. */
export const Hdr: React.FC<{ text: string; until?: number; size?: number }> = ({ text, until = 34, size = 120 }) => {
  const f = useCurrentFrame();
  const o = 1 - ramp(f, until - 10, until);
  if (o < 0.002) return null;
  return (
    <AbsoluteFill style={{ background: `rgba(7,11,24,${0.92 * o})`, justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
      <div style={{ ...serif, fontSize: size, letterSpacing: 6, color: colors.white, opacity: o * ramp(f, 0, 6), borderBottom: `6px solid ${colors.redBright}`, paddingBottom: 6 }}>{text}</div>
    </AbsoluteFill>
  );
};

// =====================================================================
// Depth column
// =====================================================================

export type DV = { m0: number; m1: number; y0?: number; y1?: number; x?: number; w?: number };
export const TITANIC_M = 3840;
const dv = (v: DV) => ({ y0: v.y0 ?? 130, y1: v.y1 ?? 900, x: v.x ?? 620, w: v.w ?? 420 });
/** Screen y of a depth (m) in a view. */
export const dY = (v: DV, m: number) => {
  const { y0, y1 } = dv(v);
  return y0 + ((m - v.m0) / (v.m1 - v.m0)) * (y1 - y0);
};
export const dX = (v: DV, u = 0.5) => dv(v).x - dv(v).w / 2 + dv(v).w * u;
export const mixDV = (a: DV, b: DV, t: number): DV => ({ ...a, m0: a.m0 + (b.m0 - a.m0) * t, m1: a.m1 + (b.m1 - a.m1) * t });
export const FULL: DV = { m0: -330, m1: 4250 };
const fmt = (m: number) => m.toLocaleString("en-US");

/** The Titanic as a plain silhouette (bow to the right), w px long, sitting with its keel at y. */
export const Titanic: React.FC<{ x: number; y: number; w?: number; color?: string; opacity?: number }> = ({ x, y, w = 260, color = "#8fa0b8", opacity = 1 }) => {
  const s = w / 300;
  return (
    <g transform={`translate(${x - w / 2} ${y}) scale(${s})`} opacity={opacity} fill={color}>
      <path d="M 0 -26 L 12 0 L 282 0 L 300 -28 Z" />
      <rect x={52} y={-38} width={188} height={12} />
      {[78, 118, 158, 198].map((fx) => (
        <rect key={fx} x={fx} y={-62} width={15} height={24} transform={`skewX(-6)`} />
      ))}
      <rect x={30} y={-70} width={3} height={44} />
      <rect x={262} y={-70} width={3} height={44} />
    </g>
  );
};

/** The sub as a small white capsule icon (nose to the right). `outline` 0..1 fades it to an empty dashed outline. */
export const Capsule: React.FC<{ x: number; y: number; s?: number; outline?: number; opacity?: number; rot?: number }> = ({ x, y, s = 1, outline = 0, opacity = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={opacity}>
    <path d="M -34 -10 L -52 -4 L -52 4 L -34 10 Z" fill="#eef0ee" fillOpacity={1 - outline} stroke={outline > 0.5 ? "#9fb0c8" : OUT} strokeWidth={2.5} strokeDasharray={outline > 0.5 ? "5 5" : undefined} />
    <rect x={-36} y={-14} width={62} height={28} rx={13} fill="#eef0ee" fillOpacity={1 - outline} stroke={outline > 0.5 ? "#9fb0c8" : OUT} strokeWidth={2.5} strokeDasharray={outline > 0.5 ? "5 5" : undefined} />
    <path d="M 20 -13 A 14 14 0 0 1 20 13 Z" fill={colors.titanium} fillOpacity={1 - outline} stroke={outline > 0.5 ? "#9fb0c8" : OUT} strokeWidth={2.5} strokeDasharray={outline > 0.5 ? "5 5" : undefined} />
    <circle cx={30} cy={0} r={4} fill="#0a0d12" opacity={1 - outline} />
  </g>
);

/** A generic support ship icon sitting on the surface line (bow to the right). */
export const ShipIcon: React.FC<{ x: number; y: number; s?: number; color?: string; opacity?: number }> = ({ x, y, s = 1, color = INK, opacity = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={opacity} fill={color} stroke={OUT} strokeWidth={2}>
    <path d="M -70 -18 L -62 8 L 58 8 L 76 -18 Z" />
    <rect x={8} y={-40} width={40} height={22} />
    <rect x={18} y={-54} width={22} height={14} />
    <rect x={-58} y={-44} width={5} height={26} />
    <rect x={-58} y={-46} width={26} height={5} />
  </g>
);

/** A text-message bubble. */
export const Bubble: React.FC<{ x: number; y: number; text: string; p?: number; color?: string; size?: number; anchor?: "start" | "middle" | "end"; fill?: string }> = ({ x, y, text, p = 1, color = INK, size = 28, anchor = "start", fill = "#101a33" }) => {
  const w = text.length * size * 0.66 + 36;
  const x0 = anchor === "start" ? x : anchor === "end" ? x - w : x - w / 2;
  return (
    <g opacity={p} transform={`translate(0 ${(1 - p) * 10})`}>
      <rect x={x0} y={y - size * 0.95} width={w} height={size * 1.75} rx={size * 0.5} fill={fill} stroke={color} strokeWidth={3} />
      <text x={x0 + 18} y={y + size * 0.3} fontFamily={MONO} fontWeight={600} fontSize={size} fill={color} letterSpacing={1}>
        {text}
      </text>
    </g>
  );
};

/** The water column: surface at 0 m, the sea floor and the Titanic at 3,840 m, a scale on the left. Children draw on top (use dY / dX). */
export const DepthColumn: React.FC<{ v: DV; p?: number; step?: number; titanic?: number; scale?: number; id?: string; children?: React.ReactNode; unit?: "m" | "ft"; titanicW?: number }> = ({ v, p = 1, step = 1000, titanic = 1, scale = 1, id = "dc", children, unit = "m", titanicW }) => {
  const { y0, y1, x, w } = dv(v);
  const xl = x - w / 2;
  const ys = Math.max(y0, dY(v, 0));
  const yf = dY(v, TITANIC_M);
  const ticks: number[] = [];
  const stepM = unit === "ft" ? step * 0.3048 : step;
  for (let k = Math.ceil(Math.max(0, v.m0) / stepM); k * stepM <= v.m1; k++) ticks.push(k);
  const wave = Array.from({ length: 22 }, (_, i) => `${i ? "L" : "M"} ${xl + (w * i) / 21} ${dY(v, 0) + (i % 2 ? -3 : 3)}`).join(" ");
  return (
    <g opacity={p}>
      <defs>
        <linearGradient id={`${id}-g`} gradientUnits="userSpaceOnUse" x1={0} y1={dY(v, 0)} x2={0} y2={dY(v, 4000)}>
          <stop offset="0" stopColor="#2f77a6" />
          <stop offset="0.06" stopColor="#1d4f80" />
          <stop offset="0.28" stopColor="#0f2c52" />
          <stop offset="1" stopColor="#060f20" />
        </linearGradient>
        <clipPath id={`${id}-c`}>
          <rect x={xl} y={y0} width={w} height={y1 - y0} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id}-c)`}>
        <rect x={xl} y={y0} width={w} height={y1 - y0} fill="#16223f" />
        <rect x={xl} y={ys} width={w} height={Math.max(0, y1 - ys)} fill={`url(#${id}-g)`} />
        {yf < y1 ? (
          <>
            <rect x={xl} y={yf} width={w} height={y1 - yf} fill="#2b2a2c" />
            <line x1={xl} x2={xl + w} y1={yf} y2={yf} stroke="#7b705c" strokeWidth={4} />
            <Titanic x={x} y={yf} w={titanicW ?? w * 0.56} opacity={titanic} />
          </>
        ) : null}
        {dY(v, 0) > y0 - 6 ? <path d={wave} fill="none" stroke="#bfe0f2" strokeWidth={4} strokeLinejoin="round" /> : null}
      </g>
      <rect x={xl} y={y0} width={w} height={y1 - y0} fill="none" stroke={INK} strokeWidth={3} opacity={0.6} />
      <g opacity={scale}>
        {ticks.map((k) => {
          const m = k * stepM;
          const y = dY(v, m);
          if (y < y0 - 1 || y > y1 + 1) return null;
          return (
            <g key={k}>
              <line x1={xl - 16} x2={xl} y1={y} y2={y} stroke={INK} strokeWidth={3} opacity={0.7} />
              <text x={xl - 24} y={y + 9} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} opacity={0.8} letterSpacing={1}>
                {k === 0 ? "SURFACE" : unit === "ft" ? `${fmt(k * step)} ft` : `${fmt(m)} m`}
              </text>
            </g>
          );
        })}
      </g>
      {children}
    </g>
  );
};

/** A marker line across the column with a label to the right. */
export const DMark: React.FC<{ v: DV; m: number; label: React.ReactNode; sub?: string; color?: string; p?: number; size?: number; dash?: boolean; dy?: number }> = ({ v, m, label, sub, color = GOLD, p = 1, size = 34, dash = true, dy = 0 }) => {
  const { x, w } = dv(v);
  const y = dY(v, m);
  const xr = x + w / 2;
  if (p < 0.002) return null;
  return (
    <g opacity={p}>
      <line x1={x - w / 2} x2={xr + 34} y1={y} y2={y} stroke={color} strokeWidth={4} strokeDasharray={dash ? "12 8" : undefined} />
      <circle cx={xr + 34} cy={y} r={7} fill={color} />
      <text x={xr + 54} y={y + size * 0.34 + dy} fontFamily={MONO} fontWeight={600} fontSize={size} fill={color} letterSpacing={2} stroke={OUT} strokeWidth={6} paintOrder="stroke">
        {label}
      </text>
      {sub ? (
        <text x={xr + 54} y={y + size * 0.34 + dy + size * 0.95} fontFamily={MONO} fontWeight={600} fontSize={size * 0.68} fill={INK} opacity={0.85} letterSpacing={2}>
          {sub}
        </text>
      ) : null}
    </g>
  );
};

/** A dive track in the column: down from the surface to depth m and back, across u0..u1 of the width. `p` draws it; `upTo` (0..1) stops it part-way. */
export const diveD = (v: DV, u0: number, u1: number, m: number, bottom = 0.25) => {
  const xa = dX(v, u0);
  const xb = dX(v, u1);
  const k = (xb - xa) * (1 - bottom) * 0.5;
  return `M ${xa} ${dY(v, 0)} L ${xa + k} ${dY(v, m)} L ${xb - k} ${dY(v, m)} L ${xb} ${dY(v, 0)}`;
};

// =====================================================================
// The hull wall in cross-section: five 1-inch layers and four glue lines.
// Layers are counted 1..5 from the inside (bottom of the drawing) to the outside (top).
// =====================================================================

export type Gap = { joint: number; open: number; at?: number; sd?: number };
export type WallProps = {
  x?: number;
  y?: number;
  w?: number;
  lh?: number;
  p?: number;
  /** How many layers are drawn (from the inside). */
  layers?: number;
  /** Separations: joint j is the glue line between layers j and j+1; open 0..1. */
  gaps?: Gap[];
  /** Extra inward bow (0..1) of the layers inside the innermost open gap (local buckling). */
  bow?: number;
  /** Voids in the glue (0..1), pores in the layers (0..1), rub marks on open gaps (0..1). */
  voids?: number;
  pores?: number;
  rub?: number;
  /** Outside pressure arrows (0..1). */
  squeeze?: number;
  /** OUTSIDE / INSIDE labels (0..1) and layer numbers (0..1). */
  labels?: number;
  nums?: number;
  /** Highlight of the glue lines (0..1). */
  glueHi?: number;
  frame?: number;
};
const NS = 64;
const gauss = (u: number, at: number, sd: number) => Math.exp(-(((u - at) / sd) ** 2));

export const WallSection: React.FC<WallProps> = ({ x = 960, y = 250, w = 1100, lh = 80, p = 1, layers = 5, gaps = [], bow = 0, voids = 0, pores = 0, rub = 0, squeeze = 0, labels = 1, nums = 0, glueHi = 0, frame = 0 }) => {
  const G = 10;
  const AMP = 44;
  const x0 = x - w / 2;
  const inner = gaps.filter((g) => g.open > 0.01).reduce((m, g) => Math.min(m, g.joint), 99);
  const disp = (i: number, u: number) => gaps.reduce((s, g) => s + (g.joint >= i ? g.open * AMP * gauss(u, g.at ?? 0.5, g.sd ?? 0.17) : 0), 0) + (i <= inner && inner < 99 ? bow * 70 * gauss(u, gaps.find((g) => g.joint === inner)?.at ?? 0.5, 0.2) : 0);
  const yT = (i: number) => y + (5 - i) * (lh + G);
  const edge = (i: number, dyy: number, rev = false) => {
    const pts = Array.from({ length: NS + 1 }, (_, k) => {
      const u = k / NS;
      return `${(x0 + w * u).toFixed(1)} ${(yT(i) + dyy + disp(i, u)).toFixed(1)}`;
    });
    return rev ? pts.reverse() : pts;
  };
  const voidPts = [0.07, 0.19, 0.3, 0.44, 0.58, 0.69, 0.82, 0.93];
  return (
    <g opacity={p}>
      {squeeze > 0.01
        ? Array.from({ length: 9 }, (_, k) => {
            const ax = x0 + 60 + ((w - 120) * k) / 8;
            const yy = y - 26 - 8 * Math.sin(frame / 9 + k);
            return (
              <g key={k} opacity={squeeze}>
                <line x1={ax} x2={ax} y1={yy - 70} y2={yy - 14} stroke="#63c3ff" strokeWidth={7} strokeLinecap="round" />
                <path d={`M ${ax - 14} ${yy - 18} L ${ax} ${yy} L ${ax + 14} ${yy - 18} Z`} fill="#63c3ff" />
              </g>
            );
          })
        : null}
      {Array.from({ length: layers }, (_, k) => {
        const i = k + 1;
        return (
          <g key={i}>
            {/* glue line on top of this layer (stays with the layer above when a gap opens) */}
            {i < 5 && i < layers ? <path d={`M ${edge(i + 1, lh).join(" L ")} L ${edge(i + 1, lh + G, true).join(" L ")} Z`} fill={glueHi > 0.01 ? `rgba(242,194,48,${0.35 + 0.65 * glueHi})` : "#8a7440"} /> : null}
            <path d={`M ${edge(i, 0).join(" L ")} L ${edge(i, lh, true).join(" L ")} Z`} fill={k % 2 ? "#2c313a" : "#262a32"} stroke={INK} strokeWidth={2.5} strokeLinejoin="round" />
            {[0.25, 0.5, 0.75].map((fr) => (
              <path key={fr} d={`M ${edge(i, lh * fr).join(" L ")}`} fill="none" stroke="#5a6475" strokeWidth={2} />
            ))}
            {pores > 0.01
              ? Array.from({ length: 16 }, (_, q) => {
                  const u = ((q * 0.137 + i * 0.31) % 1) * 0.94 + 0.03;
                  const fr = 0.18 + ((q * 0.29 + i * 0.17) % 1) * 0.64;
                  return <circle key={q} cx={x0 + w * u} cy={yT(i) + lh * fr + disp(i, u)} r={2.5 + ((q * 7 + i) % 3)} fill="#0b0e14" stroke="#8fa0b8" strokeWidth={1.2} opacity={pores} />;
                })
              : null}
            {nums > 0.01 ? (
              <text x={x0 - 22} y={yT(i) + lh * 0.62} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={30} fill={INK} opacity={0.8 * nums}>
                {i}
              </text>
            ) : null}
          </g>
        );
      })}
      {/* open gaps: gold outline along both faces, rub marks */}
      {gaps.map((g, q) =>
        g.open > 0.01 && g.joint < layers ? (
          <g key={q}>
            <path d={`M ${edge(g.joint + 1, lh + G).join(" L ")}`} fill="none" stroke="#f2c230" strokeWidth={4} opacity={Math.min(1, g.open * 3)} />
            <path d={`M ${edge(g.joint, 0).join(" L ")}`} fill="none" stroke="#f2c230" strokeWidth={4} opacity={Math.min(1, g.open * 3)} />
            {rub > 0.01
              ? Array.from({ length: 22 }, (_, k) => {
                  const u = (g.at ?? 0.5) - 0.3 + (0.6 * k) / 21;
                  const xx = x0 + w * u;
                  const ya = yT(g.joint) + disp(g.joint, u);
                  const yb = yT(g.joint + 1) + lh + G + disp(g.joint + 1, u);
                  return (
                    <g key={k} opacity={rub} stroke="#ff9d6b" strokeWidth={3} strokeLinecap="round">
                      <line x1={xx - 7} x2={xx + 7} y1={ya + 7} y2={ya + 3} />
                      <line x1={xx - 7} x2={xx + 7} y1={yb - 3} y2={yb - 7} />
                    </g>
                  );
                })
              : null}
          </g>
        ) : null,
      )}
      {voids > 0.01
        ? [1, 2, 3, 4].flatMap((j) =>
            j < layers
              ? voidPts.map((u0, q) => {
                  const u = (u0 + j * 0.043) % 1;
                  const show = ((q * 5 + j * 3) % 8) / 8 < voids;
                  const len = 26 + ((q * 13 + j * 7) % 40);
                  return show ? <ellipse key={`${j}-${q}`} cx={x0 + w * (0.04 + u * 0.92)} cy={yT(j) - G / 2 + disp(j + 1, u)} rx={len} ry={6} fill="#070b18" stroke="#f2c230" strokeWidth={2.5} opacity={Math.min(1, voids * 1.5)} /> : null;
                })
              : [],
          )
        : null}
      {labels > 0.01 ? (
        <g opacity={labels}>
          <text x={x0 + w + 24} y={y + 30} fontFamily={MONO} fontWeight={600} fontSize={26} fill="#63c3ff" letterSpacing={2}>
            OUTSIDE
          </text>
          <text x={x0 + w + 24} y={yT(1) + lh - 6} fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} opacity={0.8} letterSpacing={2}>
            INSIDE
          </text>
        </g>
      ) : null}
    </g>
  );
};

// =====================================================================
// Plots, counter, light, meters
// =====================================================================

/** Plot axes (shapes only: no values on the axes). (x, y) is the top-left of the plot area. */
export const PlotFrame: React.FC<{ x: number; y: number; w: number; h: number; xl: React.ReactNode; yl?: string; p?: number; children?: React.ReactNode; title?: string; color?: string; xlColor?: string }> = ({ x, y, w, h, xl, yl = "STRAIN", p = 1, children, title, color = INK, xlColor }) => (
  <g opacity={p}>
    <rect x={x} y={y} width={w} height={h} fill="#0c1530" opacity={0.85} />
    {[0.25, 0.5, 0.75].map((k) => (
      <g key={k} stroke="rgba(233,241,251,0.1)" strokeWidth={2}>
        <line x1={x + w * k} x2={x + w * k} y1={y} y2={y + h} />
        <line x1={x} x2={x + w} y1={y + h * k} y2={y + h * k} />
      </g>
    ))}
    <path d={`M ${x} ${y} L ${x} ${y + h} L ${x + w} ${y + h}`} fill="none" stroke={color} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
    <text x={x + w / 2} y={y + h + 46} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={xlColor ?? color} letterSpacing={4}>
      {xl}
    </text>
    <text transform={`translate(${x - 22} ${y + h / 2}) rotate(-90)`} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={color} letterSpacing={4}>
      {yl}
    </text>
    {title ? (
      <text x={x + w / 2} y={y - 18} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={color} letterSpacing={3}>
        {title}
      </text>
    ) : null}
    {children}
  </g>
);

/** One dive on a strain-vs-time plot: a hump from xa to xb (strain rises as the sub goes down, falls as it comes up). */
export const humpD = (xa: number, xb: number, yBase: number, amp: number, flat = 0.3) => {
  const n = 40;
  return Array.from({ length: n + 1 }, (_, k) => {
    const u = k / n;
    const e = (1 - flat) / 2;
    const s = u < e ? u / e : u > 1 - e ? (1 - u) / e : 1;
    const v = s * s * (3 - 2 * s);
    return `${k ? "L" : "M"} ${(xa + (xb - xa) * u).toFixed(1)} ${(yBase - amp * v).toFixed(1)}`;
  }).join(" ");
};

/** One dive on a strain-vs-depth plot: a straight line from the origin; `bend` (px) bows it near the surface (start of the descent). */
export const depthLineD = (x: number, y: number, w: number, h: number, slope = 0.78, bend = 0, off = 0) => {
  const n = 40;
  return Array.from({ length: n + 1 }, (_, k) => {
    const u = k / n;
    const b = bend * Math.exp(-((u / 0.16) ** 2)) * (1 - Math.exp(-u * 30));
    return `${k ? "L" : "M"} ${(x + w * 0.96 * u).toFixed(1)} ${(y + h - h * slope * u - b * 4 - bend * 0.9 * (1 - Math.exp(-u * 14)) + off).toFixed(1)}`;
  }).join(" ");
};

/** Green / yellow / red light. state: 0 green, 1 yellow, 2 red. */
export const TrafficLight: React.FC<{ x: number; y: number; state: number; s?: number; p?: number }> = ({ x, y, state, s = 1, p = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
    <rect x={-62} y={-190} width={124} height={380} rx={26} fill="#0c1020" stroke={INK} strokeWidth={5} />
    {[
      { c: "#ff4b3e", yy: -120, on: state === 2 },
      { c: "#ffb000", yy: 0, on: state === 1 },
      { c: "#3ccf6e", yy: 120, on: state === 0 },
    ].map((l) => (
      <g key={l.yy}>
        {l.on ? <circle cx={0} cy={l.yy} r={60} fill={l.c} opacity={0.25} /> : null}
        <circle cx={0} cy={l.yy} r={44} fill={l.on ? l.c : "#232a3d"} stroke={OUT} strokeWidth={4} />
      </g>
    ))}
  </g>
);

/** The acoustic hit counter. */
export const HitCounter: React.FC<{ x: number; y: number; n: number; p?: number; color?: string; label?: string }> = ({ x, y, n, p = 1, color = INK, label = "ACOUSTIC HITS · THIS DIVE" }) => (
  <g opacity={p}>
    <rect x={x - 250} y={y - 130} width={500} height={260} rx={14} fill="#05080d" stroke={INK} strokeWidth={5} />
    <text x={x} y={y - 80} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} opacity={0.75} letterSpacing={3}>
      {label}
    </text>
    <text x={x} y={y + 80} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={170} fill={color} letterSpacing={6}>
      {String(Math.round(n)).padStart(2, "0")}
    </text>
  </g>
);

/** Eight channel meters; dead ones sit flat and gray. */
export const Meters: React.FC<{ x: number; y: number; frame: number; dead?: number[]; deadP?: number; p?: number }> = ({ x, y, frame, dead = [], deadP = 1, p = 1 }) => (
  <g opacity={p}>
    {Array.from({ length: 8 }, (_, i) => {
      const cx = x + (i - 3.5) * 150;
      const isDead = dead.includes(i + 1);
      const live = 0.35 + 0.3 * Math.abs(Math.sin(frame / 7 + i * 1.7)) + 0.2 * Math.abs(Math.sin(frame / 3.1 + i));
      const lvl = isDead ? live * (1 - deadP) + 0.015 * deadP : live;
      const col = isDead ? (deadP > 0.5 ? "#6a7590" : "#3ccf6e") : "#3ccf6e";
      return (
        <g key={i}>
          <rect x={cx - 42} y={y - 300} width={84} height={300} rx={8} fill="#05080d" stroke={isDead && deadP > 0.5 ? "#6a7590" : INK} strokeWidth={4} />
          <rect x={cx - 34} y={y - 8 - 284 * lvl} width={68} height={284 * lvl} fill={col} />
          <text x={cx} y={y + 44} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={34} fill={isDead && deadP > 0.5 ? "#8a94ab" : INK}>
            {i + 1}
          </text>
        </g>
      );
    })}
  </g>
);

// =====================================================================
// People stand-ins and paper
// =====================================================================

/** A job-title ID badge: no face, no name. */
export const Badge: React.FC<{ x: number; y: number; title: string; p?: number; rot?: number; s?: number; dim?: number; org?: string }> = ({ x, y, title, p = 1, rot = -3, s = 1, dim = 0, org = "OCEANGATE · STAFF" }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 560, translate: "-50% -50%", rotate: `${rot}deg`, scale: String(s * (0.94 + 0.06 * p)), opacity: p, filter: dim ? `grayscale(${dim}) brightness(${1 - 0.35 * dim})` : undefined }}>
    <div style={{ width: 90, height: 26, margin: "0 auto -6px", background: "#3a4050", borderRadius: 8, border: `3px solid ${OUT}` }} />
    <div style={{ background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "26px 30px 28px", display: "flex", gap: 26, alignItems: "center", color: colors.ink }}>
      <div style={{ width: 132, height: 160, flexShrink: 0, border: "3px solid #5a4a30", background: "repeating-linear-gradient(45deg, rgba(90,74,48,0.28) 0 6px, transparent 6px 14px)" }} />
      <div>
        <div style={{ ...mono, fontSize: 20, letterSpacing: 4, color: "#5a4a30" }}>{org}</div>
        <div style={{ ...serif, fontSize: 42, lineHeight: 1.05, marginTop: 10, whiteSpace: "pre-line" }}>{title}</div>
        <div style={{ height: 12, width: 210, background: "rgba(26,26,26,0.25)", marginTop: 18 }} />
      </div>
    </div>
  </div>
);

/** Empty seats, seen from the front: the only stand-in for the people on board. */
export const Seats: React.FC<{ x: number; y: number; n?: number; gap?: number; s?: number; p?: number; color?: string; fill?: string }> = ({ x, y, n = 5, gap = 170, s = 1, p = 1, color = INK, fill = "#1a2648" }) => (
  <g opacity={p}>
    {Array.from({ length: n }, (_, i) => (
      <g key={i} transform={`translate(${x + (i - (n - 1) / 2) * gap * s} ${y}) scale(${s})`} fill={fill} stroke={color} strokeWidth={5} strokeLinejoin="round">
        <rect x={-46} y={-110} width={92} height={110} rx={22} />
        <rect x={-58} y={-6} width={116} height={34} rx={12} />
        <line x1={-40} x2={-40} y1={28} y2={56} />
        <line x1={40} x2={40} y1={28} y2={56} />
      </g>
    ))}
  </g>
);

/** A paper document with a quote that gets highlighted, and a source line. */
export const QDoc: React.FC<{ title: string; sub?: string; quote: React.ReactNode; source?: string; p?: number; hi?: number; x?: number; y?: number; w?: number; size?: number; before?: number; after?: number; rot?: number; children?: React.ReactNode }> = ({ title, sub, quote, source, p = 1, hi = 1, x = 960, y = 470, w = 1180, size = 54, before = 2, after = 2, rot = -0.8, children }) => {
  const bar = (i: number) => <div key={i} style={{ height: 13, margin: "17px 0", background: "rgba(26,26,26,0.2)", width: `${72 + ((i * 37) % 26)}%` }} />;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, translate: `-50% ${-50 + (1 - p) * 5}%`, rotate: `${rot}deg`, opacity: p, background: colors.parchment, color: colors.ink, padding: "34px 54px 30px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", boxSizing: "border-box" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderBottom: "3px solid #1a1a1a", paddingBottom: 10, gap: 30 }}>
        <div style={{ ...serif, fontSize: 40, lineHeight: 1.05 }}>{title}</div>
        {sub ? <div style={{ ...mono, fontSize: 22, letterSpacing: 3, color: "#5a4a30", whiteSpace: "nowrap" }}>{sub}</div> : null}
      </div>
      <div style={{ marginTop: 14 }}>{Array.from({ length: before }, (_, i) => bar(i))}</div>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontStyle: "italic", fontSize: size, lineHeight: 1.18, margin: "10px 0" }}>
        <span style={{ backgroundImage: "linear-gradient(rgba(242,194,48,0.78), rgba(242,194,48,0.78))", backgroundRepeat: "no-repeat", backgroundSize: `${hi * 100}% 100%`, boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone", padding: "2px 8px" }}>{quote}</span>
      </div>
      <div>{Array.from({ length: after }, (_, i) => bar(i + 5))}</div>
      {children}
      {source ? <div style={{ ...mono, fontSize: 21, letterSpacing: 2, color: "#5a4a30", marginTop: 16, textAlign: "right" }}>{source}</div> : null}
    </div>
  );
};

/** A plain cover page (report, rule book): plain type only, no seal or logo. */
export const Cover: React.FC<{ x: number; y: number; w?: number; h?: number; top: string; title: string; sub?: string; p?: number; rot?: number; color?: string; year?: string; yearP?: number; dust?: number }> = ({ x, y, w = 420, h = 540, top, title, sub, p = 1, rot = -2, color = "#2b3d5c", year, yearP = 1, dust = 0 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, translate: `-50% ${-50 + (1 - p) * 6}%`, rotate: `${rot}deg`, opacity: p, background: color, border: `3px solid ${OUT}`, borderLeft: `18px solid rgba(0,0,0,0.35)`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", boxSizing: "border-box", padding: "34px 30px", color: colors.white, filter: dust ? `saturate(${1 - 0.5 * dust})` : undefined }}>
    <div style={{ ...mono, fontSize: 22, letterSpacing: 4, opacity: 0.85 }}>{top}</div>
    <div style={{ ...serif, fontSize: 44, lineHeight: 1.08, marginTop: 26, whiteSpace: "pre-line" }}>{title}</div>
    {sub ? <div style={{ ...mono, fontSize: 22, letterSpacing: 3, marginTop: 20, opacity: 0.85, whiteSpace: "pre-line" }}>{sub}</div> : null}
    {year ? <div style={{ position: "absolute", left: 30, bottom: 30, ...mono, fontSize: 84, letterSpacing: 4, color: colors.gold, opacity: yearP }}>{year}</div> : null}
    {dust ? <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 30% 20%, rgba(220,211,184,0.28), rgba(220,211,184,0.08) 60%)", opacity: dust }} /> : null}
  </div>
);

/** A file folder with a label tab. */
export const Folder: React.FC<{ x: number; y: number; w?: number; h?: number; label: string; p?: number; open?: number; children?: React.ReactNode }> = ({ x, y, w = 620, h = 420, label, p = 1, children }) => (
  <g opacity={p} transform={`translate(${x - w / 2} ${y - h / 2})`}>
    <path d={`M 0 40 L 0 ${h} L ${w} ${h} L ${w} 40 L ${w * 0.46} 40 L ${w * 0.4} 0 L 20 0 L 0 40 Z`} fill="#c9a86a" stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
    <rect x={30} y={8} width={w * 0.34} height={30} fill="#f4efe2" stroke={OUT} strokeWidth={2} />
    <text x={30 + w * 0.17} y={31} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={22} fill={colors.ink} letterSpacing={2}>
      {label}
    </text>
    {children}
  </g>
);

/** A checkbox: empty, checked or crossed (mark 0..1 draws it). */
export const CheckBox: React.FC<{ x: number; y: number; s?: number; kind?: "check" | "cross" | "none"; mark?: number; color?: string; p?: number }> = ({ x, y, s = 1, kind = "none", mark = 0, color = INK, p = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p} fill="none" strokeLinecap="round" strokeLinejoin="round">
    <rect x={-28} y={-28} width={56} height={56} rx={6} stroke={color} strokeWidth={5} fill="#0c1530" />
    {kind === "check" ? <path d="M -16 2 L -4 14 L 20 -16" stroke={OK} strokeWidth={8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - mark} /> : null}
    {kind === "cross" ? (
      <>
        <path d="M -16 -16 L 16 16" stroke={RED} strokeWidth={8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.min(1, mark * 2)} />
        <path d="M 16 -16 L -16 16" stroke={RED} strokeWidth={8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.max(0, mark * 2 - 1)} />
      </>
    ) : null}
  </g>
);

/** A row with a checkbox and text. */
export const Row: React.FC<{ x: number; y: number; text: string; kind?: "check" | "cross" | "none"; p?: number; mark?: number; size?: number; color?: string; value?: string; valueColor?: string; valueP?: number }> = ({ x, y, text, kind = "none", p = 1, mark = 0, size = 44, color = INK, value, valueColor = RED, valueP = 1 }) => (
  <g opacity={p} transform={`translate(${(1 - p) * -24} 0)`}>
    <CheckBox x={x} y={y} kind={kind} mark={mark} />
    <text x={x + 56} y={y + size * 0.34} fontFamily={MONO} fontWeight={600} fontSize={size} fill={color} letterSpacing={2}>
      {text}
      {value ? (
        <tspan fill={valueColor} opacity={valueP}>
          {"  "}
          {value}
        </tspan>
      ) : null}
    </text>
  </g>
);

/** A strip of calendar days; day boxes can be marked. */
export const CalStrip: React.FC<{ x: number; y: number; days: { top: string; n: string; color?: string; p?: number; note?: string }[]; p?: number; w?: number }> = ({ x, y, days, p = 1, w = 190 }) => (
  <g opacity={p}>
    {days.map((d, i) => {
      const cx = x + (i - (days.length - 1) / 2) * (w + 16);
      return (
        <g key={i}>
          <rect x={cx - w / 2} y={y - 110} width={w} height={220} rx={8} fill={colors.parchment} stroke={OUT} strokeWidth={4} />
          <rect x={cx - w / 2} y={y - 110} width={w} height={52} rx={8} fill={d.color ?? "#5a4a30"} opacity={d.p ?? 1} />
          <rect x={cx - w / 2} y={y - 110} width={w} height={52} rx={8} fill="none" stroke={OUT} strokeWidth={4} />
          <text x={cx} y={y - 73} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={26} fill="#f4efe2" letterSpacing={3}>
            {d.top}
          </text>
          <text x={cx} y={y + 62} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={120} fill={colors.ink}>
            {d.n}
          </text>
          {d.note ? (
            <text x={cx} y={y + 152} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={26} fill={d.color ?? INK} letterSpacing={2} opacity={d.p ?? 1}>
              {d.note}
            </text>
          ) : null}
        </g>
      );
    })}
  </g>
);

// =====================================================================
// Hull and sub outlines (2D), bolt ring, generic deep subs, stickers
// =====================================================================

/** The pressure hull in side elevation: carbon cylinder, titanium rings and domes, window at the right. */
export const HullSide: React.FC<{ x: number; y: number; s?: number; p?: number; color?: string; fill?: string; red?: number; domes?: boolean }> = ({ x, y, s = 1, p = 1, color = INK, fill = "#262a32", red = 0, domes = true }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p} stroke={red > 0.5 ? RED : color} strokeWidth={5 / s} strokeLinejoin="round">
    <rect x={-125} y={-84} width={250} height={168} fill={fill} />
    {[-80, -40, 0, 40, 80].map((k) => (
      <line key={k} x1={k} x2={k} y1={-84} y2={84} stroke="#4a5262" strokeWidth={3 / s} />
    ))}
    <rect x={-143} y={-90} width={24} height={180} fill={colors.titanium} />
    <rect x={119} y={-90} width={24} height={180} fill={colors.titanium} />
    {domes ? (
      <>
        <path d="M -143 -80 A 80 80 0 0 0 -143 80 Z" fill={colors.titanium} />
        <path d="M 143 -80 A 80 80 0 0 1 143 80 Z" fill={colors.titanium} />
        <rect x={214} y={-24} width={12} height={48} rx={4} fill="#0a0d12" />
      </>
    ) : null}
  </g>
);

/** The whole sub in side elevation (white fairing, tail cone, skids). */
export const SubSide: React.FC<{ x: number; y: number; s?: number; p?: number; outline?: number; color?: string }> = ({ x, y, s = 1, p = 1, outline = 0, color = OUT }) => {
  const st = outline > 0.5 ? INK : color;
  const fo = 1 - outline;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p} stroke={st} strokeWidth={5 / s} strokeLinejoin="round">
      <path d="M -150 -100 L -410 -30 L -410 30 L -150 100 Z" fill="#eef0ee" fillOpacity={fo} />
      <rect x={-155} y={-102} width={330} height={204} rx={20} fill="#eef0ee" fillOpacity={fo} />
      <path d="M -180 -102 Q -40 -160 110 -102 Z" fill="#d5d9d8" fillOpacity={fo} />
      <path d="M 175 -86 A 86 86 0 0 1 175 86 Z" fill={colors.titanium} fillOpacity={fo} />
      <rect x={256} y={-24} width={12} height={48} rx={4} fill="#0a0d12" fillOpacity={fo} />
      <rect x={-290} y={128} width={520} height={14} fill="#b9bec4" fillOpacity={fo} />
      {[-240, -30, 150].map((k) => (
        <line key={k} x1={k} x2={k} y1={100} y2={128} />
      ))}
    </g>
  );
};

/** The front dome seen head-on: the flange with its 18 bolt positions (gold = in, outline = empty) and the dark window. */
export const BoltRing: React.FC<{ x: number; y: number; r?: number; filled: (i: number) => number; p?: number; broken?: number }> = ({ x, y, r = 250, filled, p = 1, broken = 0 }) => (
  <g opacity={p}>
    <circle cx={x} cy={y} r={r} fill={colors.titanium} stroke={OUT} strokeWidth={6} />
    <circle cx={x} cy={y} r={r * 0.8} fill="#aeb6bf" stroke={OUT} strokeWidth={4} />
    <circle cx={x} cy={y} r={r * 0.3} fill="#7d8792" stroke={OUT} strokeWidth={4} />
    <circle cx={x} cy={y} r={r * 0.21} fill="#0a0d12" stroke={OUT} strokeWidth={3} />
    {Array.from({ length: 18 }, (_, i) => {
      const a = (i / 18) * Math.PI * 2 - Math.PI / 2;
      const bx = x + Math.cos(a) * r * 0.9;
      const by = y + Math.sin(a) * r * 0.9;
      const k = filled(i);
      return (
        <g key={i}>
          <circle cx={bx} cy={by} r={r * 0.062} fill="#2a2f38" stroke={OUT} strokeWidth={3} strokeDasharray={k < 0.5 ? "5 4" : undefined} />
          {k > 0.01 ? <circle cx={bx} cy={by} r={r * 0.062 * Math.min(1, k)} fill={broken > 0.5 ? RED : "#f2c230"} stroke={OUT} strokeWidth={3} /> : null}
        </g>
      );
    })}
  </g>
);
export const FOUR = (i: number) => ([0, 5, 9, 14].includes(i) ? 1 : 0);

/** A generic deep submersible: a sphere in a frame with a float on top. */
export const SubSil: React.FC<{ x: number; y: number; s?: number; p?: number; color?: string; variant?: number }> = ({ x, y, s = 1, p = 1, color = INK, variant = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p} stroke={color} strokeWidth={5} fill="#16223f" strokeLinejoin="round">
    <rect x={-70 - (variant % 3) * 6} y={-62} width={140 + (variant % 3) * 12} height={44 + (variant % 2) * 8} rx={variant % 2 ? 20 : 8} />
    <circle cx={variant % 2 ? 8 : 0} cy={8} r={40} fill="#22335c" />
    <circle cx={(variant % 2 ? 8 : 0) + 22} cy={8} r={9} fill="#0a0d12" />
    <path d="M -74 52 L 74 52 M -56 52 L -44 30 M 56 52 L 44 30" fill="none" />
    <rect x={-96} y={-10} width={22} height={22} rx={4} />
  </g>
);

/** A label sticker (slaps on at p 0..1). */
export const Sticker: React.FC<{ x: number; y: number; text: string; p: number; rot?: number; size?: number; color?: string }> = ({ x, y, text, p, rot = -6, size = 64, color = "#f2c230" }) =>
  p > 0.001 ? (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg`, scale: String(1.5 - 0.5 * p), opacity: Math.min(1, p * 2), background: color, color: colors.ink, border: `4px solid ${OUT}`, boxShadow: "8px 10px 0 rgba(0,0,0,0.45)", padding: "10px 30px", ...mono, fontSize: size, letterSpacing: 4, whiteSpace: "nowrap" }}>{text}</div>
  ) : null;

/** A dark panel. */
export const Pane: React.FC<{ x: number; y: number; w: number; h: number; p?: number; title?: string; children?: React.ReactNode; color?: string }> = ({ x, y, w, h, p = 1, title, children, color = INK }) => (
  <g opacity={p}>
    <rect x={x - w / 2} y={y - h / 2} width={w} height={h} rx={12} fill="#0f1830" stroke={color} strokeWidth={4} />
    {title ? (
      <text x={x} y={y - h / 2 + 44} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={color} letterSpacing={3}>
        {title}
      </text>
    ) : null}
    {children}
  </g>
);

/** Small sound-wave ticks (cracking sounds) around a point. */
export const Ticks: React.FC<{ x: number; y: number; p: number; color?: string; s?: number }> = ({ x, y, p, color = "#f2c230", s = 1 }) =>
  p > 0.001 ? (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={Math.min(1, p * 2) * (1 - Math.max(0, p - 0.7) / 0.3 * 0.6)} stroke={color} strokeWidth={5} strokeLinecap="round" fill="none">
      <path d="M -10 -22 L -4 -8 L -14 -2 L -6 14" />
      <path d={`M 14 -18 Q ${22 + 10 * p} 0 14 18`} />
      <path d={`M 26 -28 Q ${40 + 14 * p} 0 26 28`} opacity={0.6} />
    </g>
  ) : null;

/** Counting number between frames a and b. */
export const count = (f: number, a: number, b: number, to: number, from = 0) => Math.round(interpolate(f, [a, b], [from, to], C));
