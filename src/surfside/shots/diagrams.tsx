import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import { colors, fonts } from "../theme";

/*
 * The reusable 2D diagrams: a slab-column connection in section, the tower joint,
 * the plan of the tower and deck, demand-vs-capacity bars and the rebar top view.
 * All drawn in 1920×1080 video pixels.
 */

const OUT = "#14161c";
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// ---------- Slab-column section ----------

export const SL = { x0: 180, x1: 1740, top: 380, th: 150, colX0: 860, colX1: 1060, colBottom: 860 };
const BOT = SL.top + SL.th;
/** x where the punching cone meets the slab's top surface (left and right). */
const CONE_L = SL.colX0 - 150;
const CONE_R = SL.colX1 + 150;

export type SlabProps = {
  /** Zoom about a point: scale s, centered on (cx, cy) moved to the frame center. */
  zoom?: { s: number; cx: number; cy: number };
  /** Load arrows over the slab funneling to the column (0..1). */
  loads?: number;
  /** Crack cone drawing on (0..1). */
  crack?: number;
  /** Outer slab sliding down the column, in px. */
  drop?: number;
  /** Top rebar: as drawn (gold dashed, 3/4 in cover), as built (red, ~2 in), or both. */
  rebar?: "none" | "plain" | "drawn" | "built" | "both";
  /** How far the drawn bar is faded (for "both"). */
  drawnFade?: number;
  /** Gold ring at the joint (0..1). */
  ring?: number;
  /** Water on top of the slab (0..1 = puddle depth). */
  puddle?: number;
  /** Rust on the top bar and cracks around it (0..1). */
  rust?: number;
  /** Layers added on top: waterproofing, sand bed, pavers (0..3). */
  layers?: number;
  /** Planter box on top of the slab (0..1). */
  planter?: number;
  /** Slab tint: fresh or stained concrete (0..1). */
  aged?: number;
  /** Cover dimension callouts (0..1). */
  cover?: number;
  /** Planter pulled away from the deck: shift in px (opens a dark gap). */
  planterShift?: number;
  children?: React.ReactNode;
};

export const SlabSection: React.FC<SlabProps> = ({ zoom, loads = 0, crack = 0, drop = 0, rebar = "plain", drawnFade = 0, ring = 0, puddle = 0, rust = 0, layers = 0, planter = 0, aged = 0, cover = 0, planterShift = 0, children }) => {
  const tf = zoom ? `translate(960 470) scale(${zoom.s}) translate(${-zoom.cx} ${-zoom.cy})` : undefined;
  const conc = aged > 0 ? mix(colors.concrete, colors.concreteOld, aged) : colors.concrete;
  // the plug (stays on the column) and the outer slab (drops by `drop`)
  const plug = `M ${CONE_L} ${SL.top} L ${CONE_R} ${SL.top} L ${SL.colX1} ${BOT} L ${SL.colX0} ${BOT} Z`;
  const leftOuter = `M ${SL.x0} ${SL.top} L ${CONE_L} ${SL.top} L ${SL.colX0} ${BOT} L ${SL.x0} ${BOT} Z`;
  const rightOuter = `M ${CONE_R} ${SL.top} L ${SL.x1} ${SL.top} L ${SL.x1} ${BOT} L ${SL.colX1} ${BOT} Z`;
  const drawnY = SL.top + 14; // 3/4 in
  const builtY = SL.top + 36; // about 2 in
  const barY = rebar === "built" || rebar === "both" ? builtY : drawnY;
  const rustC = mix(colors.rebar, colors.rust, rust);
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <pattern id="hatch" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <line x1="0" y1="0" x2="0" y2="18" stroke="rgba(0,0,0,0.08)" strokeWidth="4" />
          </pattern>
        </defs>
        <g transform={tf}>
          {/* column */}
          <rect x={SL.colX0} y={BOT - 2} width={SL.colX1 - SL.colX0} height={SL.colBottom - BOT} fill={conc} stroke={OUT} strokeWidth={5} />
          <rect x={SL.colX0} y={BOT - 2} width={SL.colX1 - SL.colX0} height={SL.colBottom - BOT} fill="url(#hatch)" />
          {/* column bars */}
          {[SL.colX0 + 36, SL.colX1 - 36].map((x) => (
            <line key={x} x1={x} y1={SL.top + 50} x2={x} y2={SL.colBottom} stroke={colors.rebar} strokeWidth={8} opacity={0.85} />
          ))}
          {/* slab pieces */}
          {drop > 0.5 ? (
            <>
              <g transform={`translate(0 ${drop})`}>
                <path d={leftOuter} fill={conc} stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
                <path d={rightOuter} fill={conc} stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
              </g>
              <path d={plug} fill={conc} stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
            </>
          ) : (
            <rect x={SL.x0} y={SL.top} width={SL.x1 - SL.x0} height={SL.th} fill={conc} stroke={OUT} strokeWidth={5} />
          )}
          {/* rebar: one long top bar and dots for the crossing bars */}
          {rebar !== "none" ? (
            <g>
              {rebar === "drawn" || rebar === "both" ? (
                <g opacity={1 - drawnFade}>
                  <line x1={SL.x0 + 20} y1={drawnY} x2={SL.x1 - 20} y2={drawnY} stroke={colors.drawn} strokeWidth={7} strokeDasharray="22 12" />
                </g>
              ) : null}
              {rebar === "plain" || rebar === "built" || rebar === "both" ? (
                <g transform={`translate(0 ${drop * 0.6})`}>
                  <line x1={SL.x0 + 20} y1={barY} x2={SL.x1 - 20} y2={barY} stroke={rebar === "plain" ? rustC : colors.built} strokeWidth={8} />
                  {Array.from({ length: 13 }, (_, i) => SL.x0 + 80 + i * 118).map((x) => (
                    <circle key={x} cx={x} cy={barY + 12} r={7} fill={rebar === "plain" ? rustC : colors.built} />
                  ))}
                </g>
              ) : null}
              {/* bottom bars */}
              <g transform={`translate(0 ${drop})`}>
                <line x1={SL.x0 + 20} y1={BOT - 22} x2={SL.colX0 - 20} y2={BOT - 22} stroke={colors.rebar} strokeWidth={6} opacity={0.8} />
                <line x1={SL.colX1 + 20} y1={BOT - 22} x2={SL.x1 - 20} y2={BOT - 22} stroke={colors.rebar} strokeWidth={6} opacity={0.8} />
              </g>
            </g>
          ) : null}
          {/* rust cracks around the bar */}
          {rust > 0.3
            ? [520, 1320, 1500].map((x, i) => (
                <path key={x} d={`M ${x} ${barY} l ${-10 + i * 6} ${-(barY - SL.top) * ((rust - 0.3) / 0.7)}`} stroke={OUT} strokeWidth={3} fill="none" />
              ))
            : null}
          {rust > 0
            ? [460, 760, 1240, 1460].map((x) => <ellipse key={x} cx={x} cy={BOT + 8} rx={18 * rust} ry={30 * rust} fill={colors.rust} opacity={0.55 * rust} />)
            : null}
          {/* crack cone */}
          {crack > 0 ? (
            <g stroke={OUT} strokeWidth={5} fill="none" strokeLinecap="round">
              <path d={`M ${SL.colX0} ${BOT} L ${lerp(SL.colX0, CONE_L, crack)} ${lerp(BOT, SL.top, crack)}`} transform={`translate(0 ${drop * 0.5})`} />
              <path d={`M ${SL.colX1} ${BOT} L ${lerp(SL.colX1, CONE_R, crack)} ${lerp(BOT, SL.top, crack)}`} transform={`translate(0 ${drop * 0.5})`} />
            </g>
          ) : null}
          {/* layers on top: membrane, sand, pavers */}
          {layers > 0 ? <Layers n={layers} drop={drop} /> : null}
          {/* planter */}
          {planter > 0 ? (
            <g opacity={planter} transform={`translate(${planterShift} ${(1 - planter) * -40 + drop}) rotate(${planterShift * 0.04} 560 ${SL.top})`}>
              <rect x={200} y={SL.top - 150 - layerH(layers)} width={360} height={150} fill="#cbbfa6" stroke={OUT} strokeWidth={5} />
              <rect x={212} y={SL.top - 150 - layerH(layers)} width={336} height={22} fill="#5a4632" />
              <path d={`M 380 ${SL.top - 150 - layerH(layers)} l -6 -100`} stroke="#8a6a48" strokeWidth={14} />
              {[-60, -20, 25, 65].map((a) => (
                <path key={a} d={`M 374 ${SL.top - 250 - layerH(layers)} q ${a * 1.3} -24 ${a * 2} 26`} stroke={colors.palm} strokeWidth={14} fill="none" strokeLinecap="round" />
              ))}
            </g>
          ) : null}
          {planterShift > 0 ? <rect x={200} y={SL.top - layerH(layers) - 150} width={planterShift} height={150} fill="#0b0d12" opacity={0.85} /> : null}
          {/* puddle */}
          {puddle > 0 ? (
            <g transform={`translate(0 ${drop})`}>
              <path d={`M 260 ${SL.top - layerH(layers)} Q 760 ${SL.top - layerH(layers) - 26 * puddle} 1600 ${SL.top - layerH(layers)} Z`} fill={colors.water} opacity={0.75} />
            </g>
          ) : null}
          {/* gold ring at the joint */}
          {ring > 0 ? <ellipse cx={(SL.colX0 + SL.colX1) / 2} cy={BOT} rx={260 * (0.7 + 0.3 * ring)} ry={150 * (0.7 + 0.3 * ring)} fill="none" stroke={colors.gold} strokeWidth={8} opacity={ring} /> : null}
          {/* cover dimensions */}
          {cover > 0 ? (
            <g opacity={cover} fontFamily={fonts.mono} fontWeight={600} fontSize={Math.round(40 / (zoom?.s ?? 1))}>
              <Dim x={1180} y1={SL.top} y2={drawnY} color={colors.drawn} label="3/4 IN (2 CM)" side="right" />
              {rebar === "both" || rebar === "built" ? <Dim x={1380} y1={SL.top} y2={builtY} color={colors.built} label="~2 IN (5 CM)" side="right" /> : null}
            </g>
          ) : null}
          {/* load arrows */}
          {loads > 0 ? <LoadArrows p={loads} /> : null}
          {children}
        </g>
      </svg>
    </AbsoluteFill>
  );
};

const layerH = (n: number) => Math.min(1, n) * 10 + Math.min(1, Math.max(0, n - 1)) * 34 + Math.min(1, Math.max(0, n - 2)) * 26;

const Layers: React.FC<{ n: number; drop: number }> = ({ n, drop }) => {
  const a = Math.min(1, n);
  const b = Math.min(1, Math.max(0, n - 1));
  const c = Math.min(1, Math.max(0, n - 2));
  const y0 = SL.top;
  return (
    <g transform={`translate(0 ${drop})`}>
      {a > 0 ? <rect x={SL.x0} y={y0 - 10 * a} width={SL.x1 - SL.x0} height={10 * a} fill="#2c2f36" /> : null}
      {b > 0 ? <rect x={SL.x0} y={y0 - 10 - 34 * b} width={SL.x1 - SL.x0} height={34 * b} fill={colors.sand} stroke={OUT} strokeWidth={2} /> : null}
      {c > 0
        ? Array.from({ length: 13 }, (_, i) => (
            <rect key={i} x={SL.x0 + i * 120} y={y0 - 44 - 26 * c} width={118} height={26 * c} fill="#d9c9a8" stroke={OUT} strokeWidth={3} />
          ))
        : null}
    </g>
  );
};

const LoadArrows: React.FC<{ p: number }> = ({ p }) => {
  const xs = [300, 460, 620, 1300, 1460, 1620];
  return (
    <g>
      {xs.map((x, i) => {
        const q = interpolate(p, [i * 0.08, i * 0.08 + 0.45], [0, 1], C);
        return (
          <g key={x} opacity={q}>
            <line x1={x} y1={SL.top - 150} x2={x} y2={SL.top - 30} stroke={colors.demand} strokeWidth={10} />
            <path d={`M ${x - 18} ${SL.top - 50} L ${x} ${SL.top - 20} L ${x + 18} ${SL.top - 50} Z`} fill={colors.demand} />
          </g>
        );
      })}
      {/* funnel along the slab to the column */}
      {[-1, 1].map((s) => {
        const q = interpolate(p, [0.45, 1], [0, 1], C);
        const xA = s < 0 ? SL.x0 + 120 : SL.x1 - 120;
        const xB = s < 0 ? SL.colX0 - 30 : SL.colX1 + 30;
        const y = SL.top + SL.th / 2;
        const x = lerp(xA, xB, q);
        return (
          <g key={s} opacity={q > 0 ? 1 : 0}>
            <line x1={xA} y1={y} x2={x} y2={y} stroke={colors.demand} strokeWidth={10} strokeDasharray="26 14" />
            <path d={`M ${x} ${y - 18} L ${x + 30 * -s * -1} ${y} L ${x} ${y + 18} Z`} fill={colors.demand} />
          </g>
        );
      })}
      {p > 0.9 ? (
        <g opacity={interpolate(p, [0.9, 1], [0, 1], C)}>
          <line x1={960} y1={BOT + 30} x2={960} y2={SL.colBottom - 60} stroke={colors.demand} strokeWidth={12} />
          <path d={`M 936 ${SL.colBottom - 80} L 960 ${SL.colBottom - 40} L 984 ${SL.colBottom - 80} Z`} fill={colors.demand} />
        </g>
      ) : null}
    </g>
  );
};

const Dim: React.FC<{ x: number; y1: number; y2: number; color: string; label: string; side?: "left" | "right" }> = ({ x, y1, y2, color, label }) => (
  <g>
    <line x1={x - 40} y1={y1} x2={x + 40} y2={y1} stroke={color} strokeWidth={3} />
    <line x1={x - 40} y1={y2} x2={x + 40} y2={y2} stroke={color} strokeWidth={3} />
    <line x1={x} y1={y1 - 70} x2={x} y2={y1} stroke={color} strokeWidth={3} />
    <line x1={x} y1={y2} x2={x} y2={y2 + 10} stroke={color} strokeWidth={3} />
    <rect x={x - 6} y={y1} width={12} height={y2 - y1} fill={color} />
    <text x={x} y={y1 - 82} fill={color} textAnchor="middle">
      {label}
    </text>
  </g>
);

/** Mix two hex colors. */
export const mix = (a: string, b: string, t: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return `rgb(${pa.map((v, i) => Math.round(lerp(v, pb[i], Math.min(1, Math.max(0, t))))).join(",")})`;
};

// ---------- Demand vs. capacity ----------

/** Two bars on a baseline: demand (orange) and capacity (teal); the gap between them is the margin. */
export const MarginBars: React.FC<{
  demand: number;
  capacity: number;
  x?: number;
  base?: number;
  height?: number;
  p?: number;
  gapLabel?: string;
  gapP?: number;
  code?: number;
  codeP?: number;
  labels?: [string, string];
  scale?: number;
}> = ({ demand, capacity, x = 960, base = 800, height = 560, p = 1, gapLabel, gapP = 1, code, codeP = 1, labels = ["LOAD", "STRENGTH"], scale = 1 }) => {
  const bw = 200;
  const dx = x - 150;
  const cx = x + 150;
  const dh = demand * height * p;
  const ch = capacity * height * p;
  const gap = ch - dh;
  return (
    <AbsoluteFill style={{ scale: String(scale), transformOrigin: `${x}px ${base}px` }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={x - 380} y1={base} x2={x + 380} y2={base} stroke={colors.white} strokeWidth={4} opacity={0.7} />
        <rect x={dx - bw / 2} y={base - dh} width={bw} height={dh} fill={colors.demand} stroke={OUT} strokeWidth={4} />
        <rect x={cx - bw / 2} y={base - ch} width={bw} height={ch} fill={colors.capacity} stroke={OUT} strokeWidth={4} />
        {code !== undefined ? (
          <g opacity={codeP}>
            <line x1={x - 360} y1={base - code * height} x2={x + 360} y2={base - code * height} stroke={colors.white} strokeWidth={4} strokeDasharray="18 12" />
            <text x={x + 370} y={base - code * height + 10} fill={colors.white} fontFamily={fonts.mono} fontWeight={600} fontSize={28} letterSpacing={2}>
              CODE
            </text>
          </g>
        ) : null}
        {gapLabel && gap > 4 ? (
          <g opacity={gapP}>
            <line x1={dx} y1={base - dh} x2={cx + bw / 2 + 40} y2={base - dh} stroke={colors.gold} strokeWidth={3} strokeDasharray="10 8" />
            <line x1={cx + bw / 2 + 30} y1={base - ch} x2={cx + bw / 2 + 30} y2={base - dh} stroke={colors.gold} strokeWidth={5} />
            <line x1={cx + bw / 2 + 18} y1={base - ch} x2={cx + bw / 2 + 42} y2={base - ch} stroke={colors.gold} strokeWidth={5} />
            <line x1={cx + bw / 2 + 18} y1={base - dh} x2={cx + bw / 2 + 42} y2={base - dh} stroke={colors.gold} strokeWidth={5} />
            <text x={cx + bw / 2 + 62} y={base - (ch + dh) / 2 + 12} fill={colors.gold} fontFamily={fonts.mono} fontWeight={600} fontSize={34} letterSpacing={2}>
              {gapLabel}
            </text>
          </g>
        ) : null}
        <text x={dx} y={base + 50} fill={colors.demand} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={32} letterSpacing={3}>
          {labels[0]}
        </text>
        <text x={cx} y={base + 50} fill={colors.capacity} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={32} letterSpacing={3}>
          {labels[1]}
        </text>
      </svg>
    </AbsoluteFill>
  );
};

// ---------- Plan view ----------

/*
 * Plan: north up, the ocean to the right (east). The tower is the long bar at the top;
 * the pool deck is south of it, over the garage; the street-level parking area is at the
 * deck's southwest corner, next to the gate.
 */
export const PLAN = {
  tower: { x0: 330, x1: 1530, y0: 170, y1: 400 },
  parts: { west: [330, 760], middle: [760, 1150], east: [1150, 1530] } as Record<"west" | "middle" | "east", [number, number]>,
  deck: { x0: 330, x1: 1430, y0: 400, y1: 800 },
  rows: 4,
  cols: 6,
  parking: { x0: 170, x1: 330, y0: 560, y1: 800 },
};

export type PlanShade = {
  /** Deck rows lost (0..rows, fractional): counted from the south. */
  deck?: number;
  parking?: number;
  middle?: number;
  east?: number;
  west?: number;
  /** Highlight a part (0..1) in gold. */
  hlWest?: number;
  /** Column dots on the deck: colors per column (null = no dots). */
  dots?: (string | null)[];
  dotsP?: number;
  night?: boolean;
  /** Glowing garage lights (night). */
  glow?: number;
  labels?: number;
  /** Fade to outline only. */
  outline?: number;
  /** East part sway angle in degrees. */
  sway?: number;
};

export const PlanView: React.FC<PlanShade & { children?: React.ReactNode; scale?: number; ox?: number; oy?: number }> = ({
  deck = 0,
  parking = 0,
  middle = 0,
  east = 0,
  west = 0,
  hlWest = 0,
  dots,
  dotsP = 1,
  night = false,
  glow = 0,
  labels = 1,
  outline = 0,
  sway = 0,
  children,
  scale = 1,
  ox = 0,
  oy = 0,
}) => {
  const T = PLAN.tower;
  const D = PLAN.deck;
  const lost = night ? "#151c33" : colors.lost;
  const fill = night ? "#26324f" : "#5d6f96";
  const deckFill = night ? "#202a45" : "#7d8aa6";
  const line = night ? "rgba(233,241,251,0.75)" : colors.white;
  const ofill = (base: string, l: number) => (outline > 0 ? mix(toHex(base), toHex(night ? colors.night : colors.navy), outline) : l > 0 ? mix(toHex(base), toHex(lost), l) : base);
  const rowH = (D.y1 - D.y0) / PLAN.rows;
  const colW = (D.x1 - D.x0) / PLAN.cols;
  const part = (k: "west" | "middle" | "east", l: number, hl = 0) => {
    const [a, b] = PLAN.parts[k];
    return (
      <rect
        x={a}
        y={T.y0}
        width={b - a}
        height={T.y1 - T.y0}
        fill={hl > 0 ? mix(toHex(fill), colors.gold, hl * 0.7) : ofill(fill, l)}
        stroke={line}
        strokeWidth={4}
        strokeDasharray={l > 0.99 ? "14 10" : undefined}
        transform={k === "east" && sway ? `rotate(${sway} ${a} ${T.y1})` : undefined}
      />
    );
  };
  return (
    <AbsoluteFill style={{ scale: String(scale), translate: `${ox}px ${oy}px` }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* ocean and street hints */}
        <rect x={1640} y={60} width={280} height={900} fill={night ? "#0c1a33" : "#14406a"} opacity={0.7} />
        <rect x={80} y={60} width={60} height={900} fill={night ? "#121a30" : "#1c2848"} opacity={0.8} />
        {labels > 0 ? (
          <g fontFamily={fonts.mono} fontWeight={600} fontSize={26} letterSpacing={4} fill={colors.white} opacity={0.75 * labels}>
            <text x={1780} y={520} textAnchor="middle" transform="rotate(90 1780 520)">
              ATLANTIC OCEAN
            </text>
            <text x={110} y={520} textAnchor="middle" transform="rotate(-90 110 520)">
              COLLINS AVENUE
            </text>
            <text x={T.x0} y={T.y0 - 24}>
              TOWER (12 STORIES + PENTHOUSE)
            </text>
            <text x={D.x0 + 20} y={D.y1 + 50}>
              POOL DECK · GARAGE BELOW
            </text>
            <text x={1560} y={110} fontSize={30}>
              N ↑
            </text>
          </g>
        ) : null}
        {/* deck rows: row 0 is the southmost */}
        {Array.from({ length: PLAN.rows }, (_, r) => {
          const l = Math.min(1, Math.max(0, deck - r));
          const y = D.y1 - (r + 1) * rowH;
          return <rect key={r} x={D.x0} y={y} width={D.x1 - D.x0} height={rowH} fill={ofill(deckFill, l)} stroke={line} strokeWidth={2} strokeDasharray={l > 0.99 ? "10 8" : undefined} />;
        })}
        {/* deck column grid */}
        {Array.from({ length: PLAN.cols - 1 }, (_, c) => (
          <line key={c} x1={D.x0 + (c + 1) * colW} y1={D.y0} x2={D.x0 + (c + 1) * colW} y2={D.y1} stroke={line} strokeWidth={1} opacity={0.35} />
        ))}
        {/* pool */}
        {deck < PLAN.rows - 1.2 && outline < 0.5 ? <rect x={D.x0 + 330} y={D.y0 + 140} width={360} height={130} rx={10} fill={night ? "#1d4a63" : colors.pool} opacity={Math.max(0, 1 - Math.max(0, deck - 1.5)) * 0.9} /> : null}
        {/* parking area at street level */}
        <rect x={PLAN.parking.x0} y={PLAN.parking.y0} width={PLAN.parking.x1 - PLAN.parking.x0} height={PLAN.parking.y1 - PLAN.parking.y0} fill={ofill(night ? "#2a2f3c" : "#6b6f7c", parking)} stroke={line} strokeWidth={3} strokeDasharray={parking > 0.99 ? "10 8" : undefined} />
        {/* garage glow */}
        {glow > 0 ? <rect x={D.x0} y={D.y0} width={D.x1 - D.x0} height={D.y1 - D.y0} fill={colors.garage} opacity={0.12 * glow * Math.max(0, 1 - deck / PLAN.rows)} /> : null}
        {/* tower parts */}
        {part("west", west, hlWest)}
        {part("middle", middle)}
        {part("east", east)}
        {/* column dots */}
        {dots
          ? dots.map((c, i) => {
              if (!c) return null;
              const cx = D.x0 + ((i % (PLAN.cols + 1)) * (D.x1 - D.x0)) / PLAN.cols;
              const cy = D.y0 + (Math.floor(i / (PLAN.cols + 1)) * (D.y1 - D.y0)) / PLAN.rows;
              const q = interpolate(dotsP, [(i / dots.length) * 0.7, (i / dots.length) * 0.7 + 0.3], [0, 1], C);
              return <circle key={i} cx={cx} cy={cy} r={18 * q} fill={c} stroke={OUT} strokeWidth={4} />;
            })
          : null}
        {children}
      </svg>
    </AbsoluteFill>
  );
};

const toHex = (c: string) => (c.startsWith("#") ? c : "#888888");

// ---------- Rebar over a column, top view ----------

/** Top view of one column with the top bars crossing it each way. */
export const BarsTop: React.FC<{ bars?: number; fade?: number; spread?: number; p?: number; dim?: number }> = ({ bars = 4, fade = 0, spread = 0, p = 1, dim = 0 }) => {
  const c = 960;
  const cy = 480;
  const sp = 46 * (1 + spread * 0.35);
  const pos = (i: number, n: number) => (i - (n - 1) / 2) * sp;
  return (
    <AbsoluteFill style={{ opacity: p }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={c - 420} y={cy - 330} width={840} height={660} fill={colors.concrete} stroke={OUT} strokeWidth={5} />
        <rect x={c - 100} y={cy - 100} width={200} height={200} fill="none" stroke={OUT} strokeWidth={5} strokeDasharray="16 10" />
        <text x={c} y={cy + 140} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={24} fill="#4a463e" letterSpacing={2}>
          COLUMN BELOW
        </text>
        {Array.from({ length: 4 }, (_, i) => {
          const gone = bars === 2 && (i === 0 || i === 3) ? fade : 0;
          const idx = bars === 2 ? (i === 1 ? 0 : i === 2 ? 1 : i) : i;
          const off = bars === 2 && (i === 1 || i === 2) ? pos(idx, 2) * (1 + spread * 0.5) : pos(i, 4);
          return (
            <g key={i} opacity={1 - gone}>
              <line x1={c - 400} y1={cy + off} x2={c + 400} y2={cy + off} stroke={colors.rebar} strokeWidth={14} />
              <line x1={c + off} y1={cy - 310} x2={c + off} y2={cy + 310} stroke={colors.rebar} strokeWidth={14} />
            </g>
          );
        })}
        {dim > 0 ? (
          <g opacity={dim} fontFamily={fonts.mono} fontWeight={600} fontSize={30}>
            <line x1={c + 460} y1={cy - sp * 0.75} x2={c + 460} y2={cy + sp * 0.75} stroke={colors.gold} strokeWidth={5} />
            <text x={c + 490} y={cy + 14} fill={colors.gold} fontSize={44}>
              +20–40%
            </text>
          </g>
        ) : null}
      </svg>
    </AbsoluteFill>
  );
};

// ---------- Tower joint (deck meets tower) ----------

/**
 * Section at the tower's south face: the tower column runs up; the deck beam and slab
 * come in from the right (south). `tear` pulls the deck away; `crush` crushes the joint.
 */
export const JointSection: React.FC<{ tear?: number; crush?: number; stack?: number; weak?: number; ties?: number; p?: number }> = ({ tear = 0, crush = 0, stack = 0, weak = 0, ties = 0, p = 1 }) => {
  const cx = 760;
  const cw = 180;
  const jy0 = 470;
  const jy1 = 620;
  const drop = crush * 70;
  return (
    <AbsoluteFill style={{ opacity: p }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* stories above, as outlines */}
        {Array.from({ length: 13 }, (_, i) => (
          <rect key={i} x={cx - 460} y={jy0 - 30 - (i + 1) * 34 + drop} width={700} height={30} fill="none" stroke={colors.white} strokeWidth={2} opacity={stack * (1 - i * 0.03)} />
        ))}
        {/* column below the joint */}
        <rect x={cx - cw / 2} y={jy1} width={cw} height={300} fill={colors.concrete} stroke={OUT} strokeWidth={5} />
        {/* column above the joint */}
        <rect x={cx - cw / 2} y={jy0 - 120 + drop} width={cw} height={120} fill={colors.concrete} stroke={OUT} strokeWidth={5} />
        {/* the joint (floor concrete), lighter when "weak" is shown */}
        <rect x={cx - cw / 2 - 260} y={jy0 + drop * 0.5} width={cw + 260} height={jy1 - jy0 - drop * 0.5} fill={mix(colors.concrete, "#e8e4da", weak)} stroke={OUT} strokeWidth={5} />
        {/* column bars through the joint */}
        {[cx - 52, cx + 52].map((x) => (
          <path key={x} d={`M ${x} ${jy0 - 120 + drop} L ${x} ${jy0 + drop} Q ${x + (x < cx ? -1 : 1) * 40 * crush} ${(jy0 + jy1) / 2 + drop / 2} ${x} ${jy1} L ${x} ${jy1 + 300}`} stroke={colors.rebar} strokeWidth={10} fill="none" />
        ))}
        {/* missing ties: dashed rectangles */}
        {ties > 0
          ? [0, 1, 2].map((k) => <rect key={k} x={cx - 70} y={jy0 + 20 + k * 40} width={140} height={22} fill="none" stroke={colors.built} strokeWidth={4} strokeDasharray="10 8" opacity={ties} />)
          : null}
        {/* cracks */}
        {crush > 0
          ? [-60, -20, 30, 70].map((dx, i) => <path key={dx} d={`M ${cx + dx} ${jy0 + drop * 0.5} l ${i % 2 ? 26 : -26} ${(jy1 - jy0) * Math.min(1, crush * 1.4)}`} stroke={OUT} strokeWidth={4} />)
          : null}
        {/* deck beam and slab coming in from the south (right) */}
        <g transform={`translate(${tear * 120} ${tear * 160}) rotate(${tear * 12} ${cx + cw / 2} ${jy0})`}>
          <rect x={cx + cw / 2} y={jy0} width={760} height={60} fill={colors.concrete} stroke={OUT} strokeWidth={5} />
          <rect x={cx + cw / 2} y={jy0 + 60} width={140} height={90} fill={colors.concreteShade} stroke={OUT} strokeWidth={5} />
          <text x={cx + cw / 2 + 400} y={jy0 + 42} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={26} fill="#3a362e" letterSpacing={2}>
            POOL DECK
          </text>
        </g>
        <text x={cx - cw / 2 - 250} y={jy1 + 60} fontFamily={fonts.mono} fontWeight={600} fontSize={26} fill={colors.white} letterSpacing={2} opacity={0.8}>
          TOWER
        </text>
      </svg>
    </AbsoluteFill>
  );
};

// ---------- The gate ----------

/** The gate between the deck and the parking area; one side drops by `drop` px. */
export const GateDiagram: React.FC<{ drop?: number; label?: string; labelP?: number }> = ({ drop = 0, label, labelP = 1 }) => {
  const x0 = 620;
  const x1 = 1300;
  const y = 700;
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* ground: left on the deck (dropped), right fixed */}
        <rect x={300} y={y + drop} width={x0 + 160 - 300} height={30} fill={colors.concrete} stroke={OUT} strokeWidth={4} />
        <rect x={x0 + 160} y={y} width={1620 - x0 - 160} height={30} fill={colors.concreteShade} stroke={OUT} strokeWidth={4} />
        {/* posts */}
        <rect x={x0 - 20} y={y - 360 + drop} width={40} height={360} fill="#f2f2ee" stroke={OUT} strokeWidth={4} />
        <rect x={x1 - 20} y={y - 360} width={40} height={360} fill="#f2f2ee" stroke={OUT} strokeWidth={4} />
        {/* gate leaf, hinged on the left post; the latch side catches */}
        <g transform={`rotate(${(drop / (x1 - x0)) * 57.3} ${x0} ${y - 330 + drop})`}>
          <rect x={x0 + 20} y={y - 330 + drop} width={x1 - x0 - 50} height={280} fill="none" stroke="#f2f2ee" strokeWidth={10} />
          {Array.from({ length: 12 }, (_, i) => (
            <line key={i} x1={x0 + 70 + i * 50} y1={y - 330 + drop} x2={x0 + 70 + i * 50} y2={y - 50 + drop} stroke="#f2f2ee" strokeWidth={6} />
          ))}
        </g>
        {label ? (
          <g opacity={labelP}>
            <line x1={x0 - 120} y1={y} x2={x0 - 40} y2={y} stroke={colors.gold} strokeWidth={4} strokeDasharray="8 6" />
            <line x1={x0 - 80} y1={y} x2={x0 - 80} y2={y + drop} stroke={colors.gold} strokeWidth={6} />
            <text x={x0 - 100} y={y - 40} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={colors.gold}>
              {label}
            </text>
          </g>
        ) : null}
        <text x={460} y={y + 90} fontFamily={fonts.mono} fontWeight={600} fontSize={26} fill={colors.white} opacity={0.7}>
          POOL DECK
        </text>
        <text x={1340} y={y + 90} fontFamily={fonts.mono} fontWeight={600} fontSize={26} fill={colors.white} opacity={0.7}>
          PARKING AREA
        </text>
      </svg>
    </AbsoluteFill>
  );
};
