import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { project, US_PATH } from "../../grid/map";
import { rand } from "../../gimli/three/toon";
import { colors, fonts } from "../theme";
import { ramp } from "./common";

/*
 * Key Bridge 2D kit: schematic harbor map, bridge line drawings (elevation and top-down),
 * the ship's electrical one-line and fuel diagrams, the terminal-block macro and its thermal view,
 * comparison bars, ship silhouettes, the post-mortem form, work lights and the U.S. bridge map.
 * Everything draws in 1920×1080 video pixels.
 */

export { Navy, Big, Mark, INK, OUT, Struck } from "../../soyuz11/shots/parts";
export { Checklist, Calendar, Stamp } from "../../surfside/shots/cards";
export { Doc } from "../../surfside/shots/cards";
export { TimelineBar } from "../../surfside/shots/cards";
export { StatBox, PinLabel, ChapterOpen } from "../../soyuz11/shots/kit";

const INKC = "#e9f1fb";
const OUTC = "#14161c";
const GRAY = "#4a5570";
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;

export const Svg: React.FC<{ children: React.ReactNode; opacity?: number; style?: React.CSSProperties }> = ({ children, opacity = 1, style }) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, opacity, overflow: "visible", ...style }}>
    {children}
  </svg>
);

/** Mono label in SVG. */
export const T: React.FC<{ x: number; y: number; children: React.ReactNode; size?: number; color?: string; anchor?: "start" | "middle" | "end"; opacity?: number; weight?: number; serif?: boolean }> = ({ x, y, children, size = 28, color = INKC, anchor = "middle", opacity = 1, weight = 600, serif }) => (
  <text x={x} y={y} fontFamily={serif ? "EB Garamond" : "IBM Plex Mono"} fontWeight={weight} fontSize={size} fill={color} textAnchor={anchor} letterSpacing={serif ? 1 : 3} opacity={opacity}>
    {children}
  </text>
);

/** Black data tag (top-left by default), like the clock tags. */
export const DataTag: React.FC<{ text: string; sub?: string; from?: number; x?: number; y?: number; color?: string; red?: boolean }> = ({ text, sub, from = 0, x = 80, y = 70, color = colors.gold, red }) => {
  const p = useEnter(from);
  return (
    <div style={{ position: "absolute", top: y, left: x, opacity: p, translate: `${(1 - p) * -30}px 0px`, background: "rgba(0,0,0,0.78)", border: `2px solid ${red ? colors.redBright : "rgba(255,255,255,0.3)"}`, padding: "12px 26px" }}>
      <div style={{ ...mono, fontSize: 50, color: red ? "#ff8a7a" : color, letterSpacing: 3 }}>{text}</div>
      {sub ? <div style={{ ...mono, fontSize: 24, color: colors.white, letterSpacing: 3, opacity: 0.85 }}>{sub}</div> : null}
    </div>
  );
};

/** A stroked path that draws on with p (0..1). */
export const Draw: React.FC<{ d: string; p: number; color?: string; w?: number; dash?: string; opacity?: number; fill?: string }> = ({ d, p, color = INKC, w = 5, dash, opacity = 1, fill = "none" }) =>
  dash ? (
    <path d={d} fill={fill} stroke={color} strokeWidth={w} strokeDasharray={dash} opacity={opacity * Math.min(1, p * 3)} strokeLinecap="round" strokeLinejoin="round" />
  ) : (
    <path d={d} fill={fill} stroke={color} strokeWidth={w} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} opacity={opacity} strokeLinecap="round" strokeLinejoin="round" />
  );

// =====================================================================
// Schematic Baltimore harbor (not to scale): Inner Harbor top-left, the Patapsco widening
// to the southeast, Chesapeake Bay off the right edge.
// =====================================================================

export const MAP = {
  innerHarbor: [330, 372] as [number, number],
  fort: [736, 556] as [number, number],
  tunnel1: ["M 1010 440 L 975 668", [992, 556]] as const, // Harbor Tunnel (1957)
  tunnel2: ["M 860 392 L 812 600", [836, 496]] as const, // Fort McHenry Tunnel (1985)
  bridge: "M 1478 472 L 1372 868",
  bridgeMid: [1425, 670] as [number, number],
  swPier: [1398, 768] as [number, number],
  neEnd: [1478, 472] as [number, number],
  swEnd: [1372, 868] as [number, number],
  berth: [1130, 548] as [number, number],
  bay: [1760, 820] as [number, number],
  /** Outbound channel: from the berth, down the river, under the bridge's main span. */
  channel: "M 1130 560 C 1240 590 1330 630 1412 676 S 1600 790 1760 860",
};
const WATER =
  "M 250 340 L 420 330 L 560 330 L 700 372 L 880 404 L 1060 436 L 1250 470 L 1460 470 L 1640 440 L 1920 400 L 1920 1080 L 1560 1080 L 1440 920 L 1340 860 L 1180 760 L 1000 690 L 860 640 L 760 590 L 660 520 L 560 470 L 430 430 L 250 420 Z";
const MIDDLE_BRANCH = "M 560 470 L 520 560 L 470 640 L 430 700 L 470 712 L 560 640 L 640 560 L 660 520 Z";

/** Point at t (0..1) along the outbound channel (cubic + smooth segment). */
export const channelAt = (t: number): [number, number] => {
  const seg = (p0: number[], p1: number[], p2: number[], p3: number[], u: number) => {
    const a = (1 - u) ** 3, b = 3 * u * (1 - u) ** 2, c = 3 * u * u * (1 - u), d = u ** 3;
    return [a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]] as [number, number];
  };
  if (t < 0.5) return seg([1130, 560], [1240, 590], [1330, 630], [1412, 676], t * 2);
  return seg([1412, 676], [1494, 722], [1600, 790], [1760, 860], (t - 0.5) * 2);
};

export const HarborMap: React.FC<{
  p?: number;
  sepia?: boolean;
  bridge?: number;
  bridgeColor?: string;
  bridgeDash?: boolean;
  tunnel1?: number;
  tunnel2?: number;
  tunnel2Dashed?: boolean;
  fort?: number;
  channel?: number;
  labels?: number;
  children?: React.ReactNode;
}> = ({ p = 1, sepia, bridge = 0, bridgeColor, bridgeDash, tunnel1 = 0, tunnel2 = 0, tunnel2Dashed, fort = 0, channel = 0, labels = 1, children }) => {
  const land = sepia ? "#3a3022" : "#16213f";
  const water = sepia ? "#5c4a30" : "#0d2a4c";
  const line = sepia ? "#e8d9b0" : INKC;
  const accent = sepia ? "#f0c070" : colors.gold;
  return (
    <AbsoluteFill style={{ opacity: p, background: land }}>
      <Svg>
        <path d={WATER} fill={water} stroke={line} strokeWidth={3} opacity={0.95} />
        <path d={MIDDLE_BRANCH} fill={water} stroke={line} strokeWidth={3} />
        {channel > 0 ? <Draw d={MAP.channel} p={channel} color={line} w={3} dash="10 12" opacity={0.6} /> : null}
        {tunnel1 > 0 ? <Draw d={MAP.tunnel1[0]} p={tunnel1} color={accent} w={7} /> : null}
        {tunnel2 > 0 ? <Draw d={MAP.tunnel2[0]} p={tunnel2} color={accent} w={7} dash={tunnel2Dashed ? "16 12" : undefined} /> : null}
        {bridge > 0 ? <Draw d={MAP.bridge} p={bridge} color={bridgeColor ?? accent} w={10} dash={bridgeDash ? "18 14" : undefined} /> : null}
        {fort > 0 ? (
          <g transform={`translate(${MAP.fort[0]} ${MAP.fort[1]}) scale(${0.6 + 0.4 * fort})`} opacity={fort}>
            <path d="M 0 -34 L 10 -11 L 33 -11 L 15 4 L 22 28 L 0 14 L -22 28 L -15 4 L -33 -11 L -10 -11 Z" fill="none" stroke={accent} strokeWidth={5} strokeLinejoin="round" />
          </g>
        ) : null}
        <g opacity={labels}>
          <T x={MAP.innerHarbor[0]} y={MAP.innerHarbor[1] - 60} size={26} color={line} opacity={0.75}>
            INNER HARBOR
          </T>
          <T x={1700} y={960} size={28} color={line} opacity={0.7}>
            CHESAPEAKE BAY →
          </T>
          <T x={1060} y={760} size={24} color={line} opacity={0.6}>
            PATAPSCO RIVER
          </T>
        </g>
        {children}
      </Svg>
    </AbsoluteFill>
  );
};

/** Pin with a label on a map (SVG). */
export const MapPin: React.FC<{ at: [number, number]; text?: string; p: number; color?: string; dx?: number; dy?: number; size?: number }> = ({ at, text, p, color = colors.gold, dx = 0, dy = -60, size = 28 }) => (
  <g opacity={p}>
    <circle cx={at[0]} cy={at[1]} r={12 * (0.6 + 0.4 * p)} fill={color} stroke={OUTC} strokeWidth={4} />
    {text ? (
      <>
        <line x1={at[0]} y1={at[1]} x2={at[0] + dx} y2={at[1] + dy + 10} stroke={color} strokeWidth={3} />
        <rect x={at[0] + dx - (text.length * size * 0.33 + 14)} y={at[1] + dy - size - 8} width={text.length * size * 0.66 + 28} height={size + 22} fill="rgba(0,0,0,0.8)" stroke="rgba(255,255,255,0.3)" />
        <T x={at[0] + dx} y={at[1] + dy + 4} size={size} color={colors.white}>
          {text}
        </T>
      </>
    ) : null}
  </g>
);

// =====================================================================
// Bridge elevation line drawing (truss over the channel). Bridge meters → screen.
// =====================================================================

export const EL = { sx: 1.55, x0: 960, y0: 780, sy: 2.9, deck: 56, pier: 183, side: 403 };
export const ex = (x: number) => EL.x0 + x * EL.sx;
export const ey = (y: number) => EL.y0 - y * EL.sy;
const chordH = (x: number) => {
  const ax = Math.abs(x);
  if (ax <= EL.pier) return 40 + 18 * (1 - (ax / EL.pier) ** 2);
  if (ax <= EL.side) return 40 - 26 * ((ax - EL.pier) / (EL.side - EL.pier));
  return 0;
};
const NODES = (() => {
  const xs: number[] = [];
  const add = (a: number, b: number, n: number) => {
    for (let i = 0; i < n; i++) xs.push(a + ((b - a) * i) / n);
  };
  add(-EL.side, -EL.pier, 11);
  add(-EL.pier, EL.pier, 18);
  add(EL.pier, EL.side, 11);
  xs.push(EL.side);
  return xs;
})();
export type SpanState = "solid" | "dashed" | "hidden";
const spanKey = (x: number) => (x < -EL.pier + 0.5 ? "sw" : x > EL.pier - 0.5 ? "ne" : "main");

const trussPaths = (which: "sw" | "main" | "ne") => {
  let d = "";
  const yd = ey(EL.deck);
  for (let i = 0; i < NODES.length - 1; i++) {
    const xa = NODES[i];
    const xb = NODES[i + 1];
    if (spanKey((xa + xb) / 2) !== which) continue;
    const ha = ey(EL.deck + chordH(xa));
    const hb = ey(EL.deck + chordH(xb));
    d += `M ${ex(xa)} ${yd} L ${ex(xb)} ${yd} M ${ex(xa)} ${ha} L ${ex(xb)} ${hb} M ${ex(xa)} ${yd} L ${ex(xa)} ${ha} `;
    d += i % 2 === 0 ? `M ${ex(xa)} ${yd} L ${ex(xb)} ${hb} ` : `M ${ex(xa)} ${ha} L ${ex(xb)} ${yd} `;
    if (i === NODES.length - 2 || spanKey((NODES[i + 1] + (NODES[i + 2] ?? NODES[i + 1] + 1)) / 2) !== which) d += `M ${ex(xb)} ${yd} L ${ex(xb)} ${hb} `;
  }
  return d;
};
const TRUSS = { sw: trussPaths("sw"), main: trussPaths("main"), ne: trussPaths("ne") };

/**
 * The Key Bridge in elevation: truss, piers, approach spans, water line.
 * Spans and the southwest pier can be solid, dashed (outline only) or hidden. No vehicles, no people, no motion.
 */
export const BridgeElevation: React.FC<{
  draw?: number;
  spans?: { sw?: SpanState; main?: SpanState; ne?: SpanState };
  swPier?: SpanState;
  color?: string;
  highlightPier?: number;
  approaches?: boolean;
  water?: boolean;
  opacity?: number;
  children?: React.ReactNode;
}> = ({ draw = 1, spans = {}, swPier = "solid", color = INKC, highlightPier = 0, approaches = true, water = true, opacity = 1, children }) => {
  const st = (s?: SpanState): SpanState => s ?? "solid";
  const yd = ey(EL.deck);
  const style = (s: SpanState) => (s === "dashed" ? { strokeDasharray: "10 10", opacity: 0.45 } : s === "hidden" ? { opacity: 0 } : {});
  const pier = (x: number, s: SpanState, big: boolean) => {
    const w = big ? 26 : 16;
    return (
      <g key={x} style={style(s)}>
        <rect x={ex(x) - w / 2} y={yd + 4} width={w} height={ey(0) - yd - 4} fill={s === "solid" ? "rgba(233,241,251,0.08)" : "none"} stroke={color} strokeWidth={4} />
        <rect x={ex(x) - w} y={ey(4)} width={w * 2} height={ey(-2) - ey(4)} fill="none" stroke={color} strokeWidth={4} />
      </g>
    );
  };
  return (
    <Svg opacity={opacity}>
      <defs>
        <clipPath id="elev-draw">
          <rect x={0} y={0} width={1920 * draw} height={1080} />
        </clipPath>
      </defs>
      <g clipPath="url(#elev-draw)" fill="none" strokeLinecap="round">
        {water ? <line x1={0} y1={ey(0)} x2={1920} y2={ey(0)} stroke={color} strokeWidth={3} opacity={0.5} strokeDasharray="30 18" /> : null}
        {approaches
          ? [-1, 1].map((s) => (
              <g key={s} stroke={color} strokeWidth={4}>
                <line x1={ex(s * EL.side)} y1={yd} x2={ex(s * 640)} y2={ey(EL.deck - 18)} />
                {[460, 520, 580].map((x) => (
                  <line key={x} x1={ex(s * x)} y1={ey(EL.deck - ((x - EL.side) / (640 - EL.side)) * 18) + 2} x2={ex(s * x)} y2={ey(0)} />
                ))}
              </g>
            ))
          : null}
        {(["sw", "main", "ne"] as const).map((k) => (
          <path key={k} d={TRUSS[k]} stroke={color} strokeWidth={3.5} style={style(st(spans[k]))} />
        ))}
        {pier(-EL.pier, swPier, true)}
        {pier(EL.pier, "solid", true)}
        {pier(-EL.side, st(spans.sw) === "solid" ? "solid" : "solid", false)}
        {pier(EL.side, "solid", false)}
        {highlightPier > 0 ? <rect x={ex(-EL.pier) - 26} y={yd - 4} width={52} height={ey(-3) - yd + 8} fill="none" stroke={colors.redBright} strokeWidth={6} opacity={highlightPier} /> : null}
      </g>
      {children}
    </Svg>
  );
};

/** Head-on (bow) outline of Dali for the elevation drawing, centered at bridge x (m). */
export const ShipBow: React.FC<{ x: number; p?: number; color?: string; dashed?: boolean }> = ({ x, p = 1, color = colors.gold, dashed }) => {
  const w = 48 * EL.sx;
  const cx = ex(x);
  const yw = ey(0);
  const d = `M ${cx - w / 2} ${yw - 16 * EL.sy} L ${cx + w / 2} ${yw - 16 * EL.sy} L ${cx + w / 2 - 8} ${yw + 20} L ${cx - w / 2 + 8} ${yw + 20} Z M ${cx - w / 2 + 6} ${yw - 16 * EL.sy} L ${cx - w / 2 + 6} ${yw - 30 * EL.sy} L ${cx + w / 2 - 6} ${yw - 30 * EL.sy} L ${cx + w / 2 - 6} ${yw - 16 * EL.sy}`;
  return <path d={d} fill="rgba(212,162,58,0.08)" stroke={color} strokeWidth={4} opacity={p} strokeDasharray={dashed ? "10 10" : undefined} strokeLinejoin="round" />;
};

/** Horizontal force arrow pointing at the southwest pier (from the channel side). */
export const ForceArrow: React.FC<{ x?: number; y?: number; len: number; color?: string; label?: string; p?: number; thick?: number }> = ({ x = ex(-EL.pier) + 20, y = ey(10), len, color = colors.redBright, label, p = 1, thick = 18 }) => (
  <g opacity={p}>
    <line x1={x + len} y1={y} x2={x + 34} y2={y} stroke={color} strokeWidth={thick} strokeLinecap="round" />
    <path d={`M ${x} ${y} L ${x + 46} ${y - thick * 1.4} L ${x + 46} ${y + thick * 1.4} Z`} fill={color} />
    {label ? (
      <T x={x + len / 2 + 20} y={y - thick - 16} size={30} color={color}>
        {label}
      </T>
    ) : null}
  </g>
);

// =====================================================================
// Top-down bridge: deck along x, ship channel along screen y (ship comes up from below).
// =====================================================================

export const TD = { x0: 960, sx: 1.9, y0: 470, laneW: 26, lanes: 4 };
export const tx = (x: number) => TD.x0 + x * TD.sx;
const deckTop = TD.y0 - (TD.laneW * TD.lanes) / 2;
const deckBot = TD.y0 + (TD.laneW * TD.lanes) / 2;
/** Screen y for lane 0..3 (0 = top). */
export const laneY = (l: number) => deckTop + TD.laneW * (l + 0.5);

export const CarIcon: React.FC<{ x: number; y: number; color?: string; p?: number; w?: number; dir?: 1 | -1 }> = ({ x, y, color = "#9fb0c8", p = 1, w = 26, dir = 1 }) => (
  <g opacity={p} transform={`translate(${x} ${y}) scale(${dir} 1)`}>
    <rect x={-w / 2} y={-8} width={w} height={16} rx={4} fill={color} stroke={OUTC} strokeWidth={2} />
    <rect x={w / 2 - 9} y={-6} width={5} height={12} fill={OUTC} opacity={0.5} />
  </g>
);

export const PoliceIcon: React.FC<{ x: number; y: number; frame: number; p?: number }> = ({ x, y, frame, p = 1 }) => {
  const ph = Math.floor(frame / 6) % 2;
  return (
    <g opacity={p} transform={`translate(${x} ${y})`}>
      <circle r={30} fill={ph ? colors.police : colors.redBright} opacity={0.22} />
      <rect x={-17} y={-10} width={34} height={20} rx={4} fill="#eef1f4" stroke={OUTC} strokeWidth={2} />
      <rect x={-4} y={-10} width={4} height={20} fill={ph ? colors.police : "#24365e"} />
      <rect x={0} y={-10} width={4} height={20} fill={ph ? "#5a1010" : colors.redBright} />
    </g>
  );
};

export const TruckIcon: React.FC<{ x: number; y: number; frame: number; p?: number; mark?: number }> = ({ x, y, frame, p = 1, mark = 0 }) => {
  const on = 0.5 + 0.5 * Math.max(0, Math.sin(frame * 0.35));
  return (
    <g opacity={p} transform={`translate(${x} ${y})`}>
      <circle r={26} fill={colors.amber} opacity={0.18 * on} />
      <rect x={-18} y={-9} width={22} height={18} fill="#5a5e66" stroke={OUTC} strokeWidth={2} />
      <rect x={4} y={-9} width={14} height={18} fill="#e8c23a" stroke={OUTC} strokeWidth={2} />
      <circle cx={11} cy={0} r={4} fill={colors.amber} opacity={on} />
      {mark > 0 ? <circle r={34} fill="none" stroke={colors.amber} strokeWidth={4} opacity={mark} strokeDasharray="6 6" /> : null}
    </g>
  );
};

/** Dali from above, bow up toward the bridge; bowY = screen y of the bow tip; x in bridge meters. */
export const ShipTop: React.FC<{ x?: number; bowY: number; p?: number; color?: string; lit?: boolean }> = ({ x = -183, bowY, p = 1, color = colors.gold, lit = true }) => {
  const cx = tx(x + 20);
  const w = 48 * TD.sx;
  const L = 300 * TD.sx;
  const d = `M ${cx} ${bowY} Q ${cx + w / 2 - 4} ${bowY + 20} ${cx + w / 2} ${bowY + 96} L ${cx + w / 2} ${bowY + L} L ${cx - w / 2} ${bowY + L} L ${cx - w / 2} ${bowY + 96} Q ${cx - w / 2 + 4} ${bowY + 20} ${cx} ${bowY} Z`;
  return (
    <g opacity={p}>
      <path d={d} fill={lit ? "rgba(212,162,58,0.12)" : "rgba(10,12,20,0.85)"} stroke={color} strokeWidth={4} strokeLinejoin="round" />
      <rect x={cx - w / 2 - 6} y={bowY + 100 * TD.sx} width={w + 12} height={14 * TD.sx} fill="none" stroke={color} strokeWidth={3} />
    </g>
  );
};

/** The bridge seen from above: deck (4 lanes), piers, side railings. Children draw on top. */
export const TopDown: React.FC<{ p?: number; children?: React.ReactNode; swPier?: number; label?: boolean; deckDash?: boolean }> = ({ p = 1, children, swPier = 0, label = true, deckDash }) => (
  <AbsoluteFill style={{ opacity: p, background: "radial-gradient(ellipse at 50% 42%, #13213f 0%, #060a16 78%)" }}>
    <Svg>
      <rect x={0} y={0} width={1920} height={1080} fill="#0b2443" opacity={0.6} />
      <rect x={tx(-460)} y={deckTop} width={tx(460) - tx(-460)} height={deckBot - deckTop} fill="#222833" stroke={INKC} strokeWidth={4} strokeDasharray={deckDash ? "14 10" : undefined} />
      {[1, 2, 3].map((l) => (
        <line key={l} x1={tx(-460)} y1={deckTop + l * TD.laneW} x2={tx(460)} y2={deckTop + l * TD.laneW} stroke={l === 2 ? "#e8c23a" : INKC} strokeWidth={l === 2 ? 3 : 2} strokeDasharray={l === 2 ? undefined : "16 14"} opacity={0.55} />
      ))}
      {[-183, 183].map((x) => (
        <rect key={x} x={tx(x) - 14} y={deckBot + 6} width={28} height={30} fill="none" stroke={x === -183 && swPier ? colors.redBright : INKC} strokeWidth={4} opacity={0.8} />
      ))}
      {label ? (
        <>
          <T x={tx(-430)} y={deckTop - 22} size={22} opacity={0.6} anchor="start">
            ← TO SOUTHWEST SHORE
          </T>
          <T x={tx(430)} y={deckTop - 22} size={22} opacity={0.6} anchor="end">
            TO NORTHEAST SHORE →
          </T>
          <T x={tx(-183)} y={deckBot + 64} size={22} opacity={0.7}>
            SW PIER
          </T>
        </>
      ) : null}
      {children}
    </Svg>
  </AbsoluteFill>
);

/** Radio wave rings from a point. */
export const Waves: React.FC<{ x: number; y: number; frame: number; color?: string; p?: number; r?: number }> = ({ x, y, frame, color = colors.gold, p = 1, r = 70 }) => (
  <g opacity={p}>
    {[0, 1, 2].map((k) => {
      const t = ((frame / 30 + k / 3) % 1);
      return <circle key={k} cx={x} cy={y} r={14 + t * r} fill="none" stroke={color} strokeWidth={4} opacity={1 - t} />;
    })}
  </g>
);

/** Crossed-out circle (no signal / not allowed). */
export const NoSign: React.FC<{ x: number; y: number; r?: number; p?: number; color?: string }> = ({ x, y, r = 40, p = 1, color = colors.redBright }) => (
  <g opacity={p}>
    <circle cx={x} cy={y} r={r} fill="none" stroke={color} strokeWidth={7} />
    <line x1={x - r * 0.7} y1={y + r * 0.7} x2={x + r * 0.7} y2={y - r * 0.7} stroke={color} strokeWidth={7} />
  </g>
);

// =====================================================================
// Ship's electrical one-line: 4 generators → HV switchboard → TR1 / TR2 (breakers) → LV switchboard → loads.
// =====================================================================

export type Live = "on" | "off" | "red";
const liveColor = (s: Live, dim = 0) => (s === "on" ? colors.gold : s === "red" ? colors.redBright : GRAY) + (dim ? "" : "");

export const OL = { gens: [660, 860, 1060, 1260], genY: 220, hvY: 340, t1x: 760, t2x: 1160, brA: 410, trY: 510, brB: 610, lvY: 690, loadY: 820, loads: [510, 810, 1110, 1410] };
export const LOADS = ["LIGHTS", "ENGINE COOLING", "STEERING PUMPS", "FUEL PUMP"];

const Breaker: React.FC<{ x: number; y: number; open: number; color: string }> = ({ x, y, open, color }) => (
  <g>
    <rect x={x - 26} y={y - 26} width={52} height={52} fill="#0b1329" stroke={color} strokeWidth={4} />
    <line x1={x} y1={y + 20} x2={x + 18 * Math.sin(open * 1.1)} y2={y - 20 + 10 * (1 - Math.cos(open * 1.1))} stroke={color} strokeWidth={6} strokeLinecap="round" />
    <circle cx={x} cy={y + 20} r={5} fill={color} />
    <circle cx={x} cy={y - 20} r={5} fill={color} />
  </g>
);

export const OneLine: React.FC<{
  p?: number;
  gens?: Live[];
  hv?: Live;
  t1?: Live;
  t2?: Live;
  /** Open fraction of the TR2 upper breaker (0 closed, 1 open). */
  t2Open?: number;
  t1Open?: number;
  lv?: Live;
  loads?: Live[];
  labels?: number;
  /** Highlight ring on TR2's switchboard (for the wire). */
  t2Ring?: number;
  children?: React.ReactNode;
}> = ({ p = 1, gens = ["on", "on", "on", "on"], hv = "on", t1 = "on", t2 = "off", t2Open = 0, t1Open = 0, lv = "on", loads = ["on", "on", "on", "on"], labels = 1, t2Ring = 0, children }) => {
  const c = liveColor;
  const branch = (x: number, s: Live, open: number, name: string) => (
    <g>
      <line x1={x} y1={OL.hvY} x2={x} y2={OL.brA - 26} stroke={c(s)} strokeWidth={6} />
      <Breaker x={x} y={OL.brA} open={open} color={c(s)} />
      <line x1={x} y1={OL.brA + 26} x2={x} y2={OL.trY - 44} stroke={c(open > 0.5 ? "off" : s)} strokeWidth={6} />
      <circle cx={x} cy={OL.trY - 18} r={28} fill="none" stroke={c(open > 0.5 ? "off" : s)} strokeWidth={5} />
      <circle cx={x} cy={OL.trY + 18} r={28} fill="none" stroke={c(open > 0.5 ? "off" : s)} strokeWidth={5} />
      <line x1={x} y1={OL.trY + 46} x2={x} y2={OL.brB - 26} stroke={c(open > 0.5 ? "off" : s)} strokeWidth={6} />
      <Breaker x={x} y={OL.brB} open={0} color={c(open > 0.5 ? "off" : s)} />
      <line x1={x} y1={OL.brB + 26} x2={x} y2={OL.lvY} stroke={c(open > 0.5 ? "off" : s)} strokeWidth={6} />
      <g opacity={labels}>
        <T x={x + (x < 960 ? -60 : 60)} y={OL.trY + 10} size={26} anchor={x < 960 ? "end" : "start"} color={c(s === "off" ? "off" : open > 0.5 ? "off" : "on") === GRAY ? "#8a93ad" : INKC}>
          {name}
        </T>
      </g>
    </g>
  );
  return (
    <Svg opacity={p}>
      {OL.gens.map((x, i) => (
        <g key={x}>
          <circle cx={x} cy={OL.genY} r={44} fill="#0b1329" stroke={c(gens[i])} strokeWidth={6} />
          <T x={x} y={OL.genY + 12} size={36} color={c(gens[i])}>
            G
          </T>
          <line x1={x} y1={OL.genY + 44} x2={x} y2={OL.hvY} stroke={c(gens[i])} strokeWidth={6} />
        </g>
      ))}
      <line x1={560} y1={OL.hvY} x2={1360} y2={OL.hvY} stroke={c(hv)} strokeWidth={12} strokeLinecap="round" />
      {branch(OL.t1x, t1, t1Open, "USUAL TRANSFORMER")}
      {branch(OL.t2x, t2, t2Open, "SECOND TRANSFORMER")}
      <line x1={430} y1={OL.lvY} x2={1490} y2={OL.lvY} stroke={c(lv)} strokeWidth={12} strokeLinecap="round" />
      {OL.loads.map((x, i) => (
        <g key={x}>
          <line x1={x} y1={OL.lvY} x2={x} y2={OL.loadY - 34} stroke={c(loads[i])} strokeWidth={5} />
          <rect x={x - 128} y={OL.loadY - 34} width={256} height={68} fill="#0b1329" stroke={c(loads[i])} strokeWidth={4} />
          <T x={x} y={OL.loadY + 9} size={loads[i] === "on" ? 22 : 22} color={loads[i] === "off" ? "#8a93ad" : loads[i] === "red" ? "#ff8a7a" : INKC}>
            {LOADS[i]}
          </T>
        </g>
      ))}
      <g opacity={labels}>
        <T x={1400} y={OL.hvY - 18} size={22} anchor="start" opacity={0.75}>
          HIGH-VOLTAGE SWITCHBOARD
        </T>
        <T x={1500} y={OL.lvY - 18} size={22} anchor="start" opacity={0.75}>
          LOW-VOLTAGE SWITCHBOARD
        </T>
        <T x={460} y={OL.genY + 10} size={22} anchor="end" opacity={0.75}>
          4 GENERATORS
        </T>
      </g>
      {t2Ring > 0 ? <rect x={OL.t2x - 90} y={OL.brA - 60} width={180} height={OL.brB - OL.brA + 120} fill="none" stroke={colors.gold} strokeWidth={5} strokeDasharray="12 10" opacity={t2Ring} /> : null}
      {children}
    </Svg>
  );
};

/** All four generators in one state. */
export const ALL = (s: Live): Live[] => [s, s, s, s];

// =====================================================================
// Fuel system: tank → pump → generators. The flushing pump feeds them; the supply pumps sit unused.
// =====================================================================

export const FuelDiagram: React.FC<{ p?: number; flushing?: Live; supply?: Live; tags?: number; flushTag?: string; flushTagColor?: string; flow?: number; frame?: number }> = ({ p = 1, flushing = "on", supply = "off", tags = 0, flushTag, flushTagColor = colors.redBright, flow = 1, frame = 0 }) => {
  const c = liveColor;
  const pump = (x: number, y: number, s: Live, label: string) => (
    <g>
      <circle cx={x} cy={y} r={56} fill="#0b1329" stroke={c(s)} strokeWidth={6} />
      <path d={`M ${x - 24} ${y + 24} L ${x} ${y - 30} L ${x + 24} ${y + 24} Z`} fill="none" stroke={c(s)} strokeWidth={5} transform={s === "on" ? `rotate(${(frame * 9) % 360} ${x} ${y})` : undefined} />
      <T x={x} y={y + 100} size={26} color={s === "off" ? "#8a93ad" : INKC}>
        {label}
      </T>
    </g>
  );
  return (
    <Svg opacity={p}>
      {/* tank */}
      <rect x={200} y={430} width={220} height={260} rx={18} fill="#0b1329" stroke={INKC} strokeWidth={5} />
      <rect x={206} y={540} width={208} height={144} fill={colors.gold} opacity={0.22} />
      <T x={310} y={730} size={26}>
        FUEL TANK
      </T>
      {/* supply pumps (unused) */}
      <path d="M 420 500 L 600 500 L 600 330 L 1080 330 L 1080 500" fill="none" stroke={c(supply)} strokeWidth={6} />
      {pump(700, 330, supply, "SUPPLY PUMP 1")}
      {pump(980, 330, supply, "SUPPLY PUMP 2")}
      {/* flushing pump line */}
      <path d="M 420 620 L 860 620 L 1360 620" fill="none" stroke={c(flushing)} strokeWidth={8} strokeDasharray={flushing === "on" && flow ? "26 14" : undefined} strokeDashoffset={-frame * 3} />
      {pump(860, 620, flushing, "FLUSHING PUMP")}
      {/* generators */}
      {[0, 1, 2, 3].map((k) => (
        <g key={k}>
          <circle cx={1420 + (k % 2) * 140} cy={520 + Math.floor(k / 2) * 180} r={48} fill="#0b1329" stroke={c(flushing === "on" ? "on" : flushing)} strokeWidth={6} />
          <T x={1420 + (k % 2) * 140} y={532 + Math.floor(k / 2) * 180} size={34} color={c(flushing === "on" ? "on" : flushing)}>
            G
          </T>
        </g>
      ))}
      <path d="M 1080 500 L 1360 500" fill="none" stroke={c(supply)} strokeWidth={6} />
      <T x={1490} y={820} size={26}>
        GENERATORS
      </T>
      {tags > 0 ? (
        <g opacity={tags}>
          {[700, 980].map((x) => (
            <g key={x}>
              <rect x={x - 100} y={210} width={200} height={44} fill={colors.ok} opacity={0.9} />
              <T x={x} y={241} size={22} color={OUTC}>
                AUTO-RESTART
              </T>
            </g>
          ))}
        </g>
      ) : null}
      {flushTag ? (
        <g>
          <rect x={860 - 150} y={740} width={300} height={48} fill={flushTagColor} />
          <T x={860} y={773} size={24} color={flushTagColor === colors.redBright ? colors.white : OUTC}>
            {flushTag}
          </T>
        </g>
      ) : null}
    </Svg>
  );
};

// =====================================================================
// Terminal block macro: a row of spring clamps with control wires entering from the left,
// each with a printed label sleeve. Wire `bad` has its sleeve too close to the end and stops short.
// =====================================================================

export const TB = { n: 7, x0: 1080, y0: 300, pitch: 80, bad: 3 };
export const tbY = (i: number) => TB.y0 + i * TB.pitch;

export const TerminalBlock: React.FC<{
  p?: number;
  wires?: number;
  sleeves?: number;
  /** Highlight the bad wire: gap shown (0..1), glow (0..1). */
  gap?: number;
  glow?: number;
  /** Bad wire seated (0) or out by its gap (1). */
  out?: number;
  thermal?: number;
  dim?: number;
  pin?: number;
  spark?: number;
  ruler?: number;
}> = ({ p = 1, wires = 1, sleeves = 1, gap = 0, glow = 0, out = 1, thermal = 0, dim = 0, pin = 0, spark = 0, ruler = 0 }) => {
  const bodyX = TB.x0;
  const shortBy = 34 * out;
  return (
    <AbsoluteFill style={{ opacity: p }}>
      <Svg opacity={1 - dim * 0.6}>
        {/* the plastic block */}
        <rect x={bodyX - 20} y={TB.y0 - 60} width={300} height={TB.n * TB.pitch + 40} rx={10} fill="#3d4f6a" stroke={OUTC} strokeWidth={4} />
        {Array.from({ length: TB.n }, (_, i) => {
          const y = tbY(i);
          const bad = i === TB.bad;
          const tip = bodyX + 120 - (bad ? shortBy : 0);
          const wp = Math.max(0, Math.min(1, wires * 1.4 - i * 0.06));
          const sp = Math.max(0, Math.min(1, sleeves * 1.6 - i * 0.1));
          const sleeveX = bad ? tip - 70 : bodyX - 190;
          return (
            <g key={i}>
              {/* spring clamp */}
              <rect x={bodyX + 60} y={y - 26} width={150} height={52} fill="#22303f" stroke={OUTC} strokeWidth={3} />
              <path d={`M ${bodyX + 120} ${y - 22} q 40 22 0 44`} fill="none" stroke="#b9c3cf" strokeWidth={6} />
              <rect x={bodyX + 214} y={y - 10} width={40} height={20} fill="#c9a227" opacity={0.8} />
              {/* wire */}
              <g opacity={wp}>
                <line x1={200 + (1 - wp) * 700} y1={y} x2={tip - 40} y2={y} stroke={["#d24a3a", "#2f6fb0", "#e0c040", "#c08a3a", "#3e9a5a", "#8a5ab0", "#d0d0d0"][i]} strokeWidth={22} strokeLinecap="round" />
                {/* ferrule (bare end) */}
                <rect x={tip - 44} y={y - 9} width={44} height={18} fill="#d9dde2" stroke={OUTC} strokeWidth={2} />
              </g>
              {/* label sleeve */}
              <g opacity={sp * wp}>
                <rect x={sleeveX} y={y - 17} width={90} height={34} rx={4} fill="#f4f1e6" stroke={OUTC} strokeWidth={2} />
                <T x={sleeveX + 45} y={y + 9} size={20} color={OUTC}>
                  {`X${380 + i}`}
                </T>
              </g>
              {bad && gap > 0 ? (
                <g opacity={gap}>
                  <rect x={tip} y={y - 22} width={shortBy + 2} height={44} fill="none" stroke={colors.redBright} strokeWidth={4} strokeDasharray="6 5" />
                  <line x1={sleeveX + 90} y1={y - 40} x2={bodyX + 60} y2={y - 40} stroke={colors.redBright} strokeWidth={3} />
                </g>
              ) : null}
              {bad && glow > 0 ? <circle cx={tip} cy={y} r={46} fill={colors.thermalHot} opacity={0.35 * glow} /> : null}
              {bad && spark > 0 ? (
                <g opacity={spark}>
                  {[0, 1, 2, 3, 4, 5].map((k) => (
                    <line key={k} x1={tip} y1={y} x2={tip + Math.cos(k) * 46} y2={y + Math.sin(k * 1.7) * 46} stroke="#ffe08a" strokeWidth={4} />
                  ))}
                </g>
              ) : null}
              {bad && pin > 0 ? (
                <g opacity={pin}>
                  <circle cx={tip - 20} cy={y - 30} r={12} fill={colors.redBright} stroke={OUTC} strokeWidth={3} />
                  <line x1={tip - 20} y1={y - 18} x2={tip - 20} y2={y - 4} stroke={OUTC} strokeWidth={4} />
                </g>
              ) : null}
              {bad && ruler > 0 ? (
                <g opacity={ruler}>
                  <rect x={sleeveX - 10} y={y + 36} width={220} height={40} fill="#e8d9a0" stroke={OUTC} strokeWidth={2} />
                  {Array.from({ length: 21 }, (_, k) => (
                    <line key={k} x1={sleeveX + k * 10} y1={y + 36} x2={sleeveX + k * 10} y2={y + 36 + (k % 5 === 0 ? 20 : 11)} stroke={OUTC} strokeWidth={2} />
                  ))}
                  <T x={sleeveX + 100} y={y + 102} size={22} color={colors.white}>
                    MM
                  </T>
                </g>
              ) : null}
            </g>
          );
        })}
      </Svg>
      {thermal > 0 ? <Thermal p={thermal} x={TB.x0 + 120 - 34 * out} y={tbY(TB.bad)} /> : null}
    </AbsoluteFill>
  );
};

/** Thermal camera view (iron palette): cool purples, one hot spot at (x, y). */
export const Thermal: React.FC<{ p: number; x: number; y: number; frame?: number }> = ({ p, x, y }) => (
  <AbsoluteFill style={{ opacity: p, mixBlendMode: "normal" }}>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, #3a1060 0%, #1a0838 60%, #0a0420 100%)", opacity: 0.88 }} />
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at ${x}px ${y}px, #fff7d0 0px, #ffd040 26px, #ff8a10 60px, #d0302a 110px, #7a1a70 190px, rgba(58,16,96,0) 300px)`,
      }}
    />
    <div style={{ position: "absolute", right: 60, top: 140, width: 34, height: 520, background: "linear-gradient(0deg, #12052c, #4a1070, #b02a60, #ff7a10, #ffe060, #fffbe0)", border: "2px solid #fff" }} />
    <div style={{ position: "absolute", right: 104, top: 128, ...mono, fontSize: 24, color: "#fff" }}>HOT</div>
    <div style={{ position: "absolute", right: 104, top: 640, ...mono, fontSize: 24, color: "#fff" }}>COOL</div>
  </AbsoluteFill>
);

// =====================================================================
// Bars, ship silhouettes, form, lights, U.S. map
// =====================================================================

/** Horizontal comparison bars. value / max sets the length; values past max run off the card's right edge. */
export const HBars: React.FC<{ rows: { label: string; value: number; color?: string; text?: string; p?: number }[]; max: number; x?: number; y?: number; w?: number; gap?: number; h?: number }> = ({ rows, max, x = 560, y = 420, w = 1100, gap = 170, h = 80 }) => (
  <Svg>
    {rows.map((r, i) => {
      const pr = r.p ?? 1;
      const len = (r.value / max) * w * pr;
      return (
        <g key={i}>
          <T x={x - 30} y={y + i * gap + h / 2 + 10} size={32} anchor="end">
            {r.label}
          </T>
          <rect x={x} y={y + i * gap} width={Math.max(4, len)} height={h} fill={r.color ?? colors.gold} />
          {r.text ? (
            <T x={Math.min(x + len + 20, 1850)} y={y + i * gap + h / 2 + 12} size={34} anchor={x + len + 20 > 1700 ? "end" : "start"} color={x + len + 20 > 1700 ? OUTC : colors.white} opacity={pr}>
              {r.text}
            </T>
          ) : null}
        </g>
      );
    })}
  </Svg>
);

/** Side silhouette of a container ship. len in px; kind sets the proportions (1970s: small, few stacks). */
export const ShipSide: React.FC<{ x: number; y: number; len: number; kind?: "1970s" | "dali" | "mid"; p?: number; color?: string; fill?: string; label?: string; dark?: boolean }> = ({ x, y, len, kind = "dali", p = 1, color = colors.gold, fill, label, dark }) => {
  const hh = len * (kind === "1970s" ? 0.1 : 0.075);
  const stackH = len * (kind === "1970s" ? 0.05 : kind === "mid" ? 0.07 : 0.085);
  const bays = kind === "1970s" ? 6 : kind === "mid" ? 12 : 18;
  const houseX = kind === "dali" ? x + len * 0.3 : x - len * 0.32;
  const bayW = (len * 0.78) / bays;
  const deckY = y - hh;
  const hull = `M ${x - len / 2} ${y - hh} L ${x + len / 2 - len * 0.04} ${y - hh} L ${x + len / 2} ${y - hh * 1.15} L ${x + len / 2 - len * 0.07} ${y} L ${x - len / 2 + len * 0.02} ${y} Z`;
  return (
    <g opacity={p}>
      <path d={hull} fill={fill ?? (dark ? "#0a0d16" : "rgba(212,162,58,0.12)")} stroke={color} strokeWidth={Math.max(2, len / 220)} strokeLinejoin="round" />
      {Array.from({ length: bays }, (_, i) => {
        const bx = x - len * 0.42 + i * bayW;
        if (Math.abs(bx + bayW / 2 - houseX) < bayW * 0.9) return null;
        const hgt = stackH * (0.75 + 0.25 * rand(i + len));
        return <rect key={i} x={bx} y={deckY - hgt} width={bayW * 0.92} height={hgt} fill={dark ? "#0a0d16" : "rgba(212,162,58,0.25)"} stroke={color} strokeWidth={Math.max(1.5, len / 400)} />;
      })}
      <rect x={houseX - len * 0.025} y={deckY - stackH * 1.9} width={len * 0.05} height={stackH * 1.9} fill={dark ? "#0a0d16" : "rgba(233,241,251,0.25)"} stroke={color} strokeWidth={Math.max(2, len / 300)} />
      {label ? (
        <T x={x} y={y + 50} size={28} color={color}>
          {label}
        </T>
      ) : null}
    </g>
  );
};

/** The project post-mortem form. Fields fill with their value at p (0..1). */
export const PostMortem: React.FC<{ fields: { label: string; value?: string; p?: number; color?: string }[]; p?: number; underline?: number; x?: number; y?: number; w?: number; title?: string; size?: number }> = ({ fields, p = 1, underline = 0, x = 960, y = 520, w = 1280, title = "PROJECT POST-MORTEM", size = 40 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: `-50% ${-50 + (1 - p) * 6}%`, rotate: "-0.8deg", opacity: p, background: colors.parchment, color: colors.ink, padding: "34px 56px 40px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84" }}>
    <div style={{ position: "relative", fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, lineHeight: 1.1, display: "inline-block" }}>
      {title}
      <div style={{ position: "absolute", left: 0, bottom: -8, height: 7, width: `${underline * 100}%`, background: colors.redBright, borderRadius: 4 }} />
    </div>
    <div style={{ marginTop: 26 }}>
      {fields.map((fl, i) => (
        <div key={i} style={{ display: "flex", alignItems: "baseline", gap: 24, borderBottom: "2px solid rgba(26,26,26,0.35)", padding: "10px 0" }}>
          <div style={{ ...mono, fontSize: size * 0.62, letterSpacing: 3, color: "#5a4a30", width: 420, flexShrink: 0 }}>{fl.label}</div>
          <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 700, fontSize: size * 1.05, color: fl.color ?? "#1d3a8a", whiteSpace: "nowrap", overflow: "hidden", width: `${(fl.p ?? (fl.value ? 1 : 0)) * 100}%`, minHeight: size * 1.1 }}>{fl.value ?? ""}</div>
        </div>
      ))}
    </div>
  </div>
);

/** A row of n small gold work lights (as on a road crew's trucks). lit[i] in 0..1 (0 = dimmed gray). */
export const WorkLights: React.FC<{ n?: number; lit: number[]; y?: number; gap?: number; r?: number; p?: number; x0?: number; frame?: number }> = ({ n = 6, lit, y = 470, gap = 210, r = 34, p = 1, x0, frame = 0 }) => {
  const start = x0 ?? 960 - ((n - 1) * gap) / 2;
  return (
    <Svg opacity={p}>
      {Array.from({ length: n }, (_, i) => {
        const L = lit[i] ?? 0;
        const flick = 0.92 + 0.08 * Math.sin(frame * 0.11 + i * 1.3);
        const x = start + i * gap;
        return (
          <g key={i}>
            <circle cx={x} cy={y} r={r * 3.2} fill={colors.amber} opacity={0.13 * L * flick} />
            <circle cx={x} cy={y} r={r * 1.7} fill={colors.amber} opacity={0.2 * L * flick} />
            <circle cx={x} cy={y} r={r} fill={L > 0.02 ? colors.amber : "#3a4258"} opacity={0.35 + 0.65 * L} stroke={OUTC} strokeWidth={3} />
            <circle cx={x} cy={y} r={r} fill="#4a5168" opacity={1 - L} stroke={OUTC} strokeWidth={3} />
          </g>
        );
      })}
    </Svg>
  );
};

/** 68 pre-1991 bridges over navigable channels, in 19 states (positions illustrative, one cluster per state). */
const STATES: [number, number, number][] = [
  // lon, lat, count
  [-76.5, 39.2, 4], // MD
  [-76.3, 37.0, 6], // VA
  [-74.0, 40.7, 6], // NY
  [-74.6, 40.1, 4], // NJ
  [-75.1, 39.9, 3], // PA
  [-75.5, 39.6, 2], // DE
  [-82.0, 28.0, 6], // FL
  [-90.5, 30.0, 5], // LA
  [-95.0, 29.6, 5], // TX
  [-122.3, 37.8, 4], // CA
  [-122.4, 47.5, 3], // WA
  [-122.8, 45.6, 3], // OR
  [-87.9, 41.8, 2], // IL
  [-90.2, 38.6, 3], // MO
  [-85.8, 38.2, 2], // KY
  [-88.0, 30.7, 3], // AL
  [-81.1, 32.1, 3], // GA
  [-79.9, 32.8, 2], // SC
  [-71.4, 41.7, 2], // RI
];
export const BRIDGE_DOTS: [number, number][] = (() => {
  const out: [number, number][] = [];
  let k = 1;
  for (const [lon, lat, n] of STATES) {
    for (let i = 0; i < n; i++) {
      const [x, y] = project(lon + (rand(k++) - 0.5) * 1.6, lat + (rand(k++) - 0.5) * 1.1);
      out.push([x, y]);
    }
  }
  return out;
})();

export const USBridges: React.FC<{ p?: number; dots?: number; envelopes?: number; calc?: number; frame?: number }> = ({ p = 1, dots = 0, envelopes = 0, calc = 0, frame = 0 }) => {
  const shown = Math.round(dots * BRIDGE_DOTS.length);
  return (
    <Svg opacity={p}>
      <path d={US_PATH} fill="#16213f" stroke={INKC} strokeWidth={2.5} opacity={0.95} />
      {BRIDGE_DOTS.slice(0, shown).map(([x, y], i) => (
        <circle key={i} cx={x} cy={y} r={9} fill={colors.gold} stroke={OUTC} strokeWidth={2.5} />
      ))}
      {envelopes > 0
        ? BRIDGE_DOTS.map(([x, y], i) => {
            const t = Math.max(0, Math.min(1, envelopes * 1.6 - (i / BRIDGE_DOTS.length) * 0.6));
            if (t <= 0 || t >= 1) return null;
            const [x0, y0] = project(-77.0, 38.9);
            const px = x0 + (x - x0) * t;
            const py = y0 + (y - y0) * t - Math.sin(t * Math.PI) * 60;
            return (
              <g key={`e${i}`} transform={`translate(${px} ${py})`}>
                <rect x={-14} y={-10} width={28} height={20} fill={colors.white} stroke={OUTC} strokeWidth={2} />
                <path d="M -14 -10 L 0 2 L 14 -10" fill="none" stroke={OUTC} strokeWidth={2} />
              </g>
            );
          })
        : null}
      {calc > 0
        ? BRIDGE_DOTS.map(([x, y], i) => (
            <g key={`c${i}`} transform={`translate(${x + 12} ${y - 22})`} opacity={Math.max(0, Math.min(1, calc * 2 - (i / BRIDGE_DOTS.length)))}>
              <rect x={-9} y={-12} width={18} height={24} rx={2} fill={colors.white} stroke={OUTC} strokeWidth={2} />
              <rect x={-6} y={-9} width={12} height={6} fill="#3a4a6a" />
              {[0, 1].map((r) => [0, 1, 2].map((c) => <rect key={`${r}${c}`} x={-6 + c * 4.5} y={0 + r * 5} width={3} height={3} fill={OUTC} />))}
            </g>
          ))
        : null}
      {frame < 0 ? null : null}
    </Svg>
  );
};

/** Simple countdown / timer box. */
export const Timer: React.FC<{ x: number; y: number; text: string; label?: string; color?: string; p?: number; size?: number }> = ({ x, y, text, label, color = colors.gold, p = 1, size = 96 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, background: "rgba(0,0,0,0.8)", border: `3px solid ${color}`, padding: "14px 36px", textAlign: "center" }}>
    {label ? <div style={{ ...mono, fontSize: 28, letterSpacing: 4, color: colors.white, opacity: 0.85 }}>{label}</div> : null}
    <div style={{ ...mono, fontSize: size, color, lineHeight: 1.1 }}>{text}</div>
  </div>
);

/** A green / red status row (status panel). */
export const StatusPanel: React.FC<{ rows: { label: string; state: "ok" | "bad" | "off"; text: string; p?: number }[]; x?: number; y?: number; w?: number; title?: string; p?: number }> = ({ rows, x = 960, y = 520, w = 1000, title, p = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", opacity: p, background: "#0b1120", border: "3px solid #3a4560", padding: "28px 40px", boxShadow: "14px 16px 0 rgba(0,0,0,0.5)" }}>
    {title ? <div style={{ ...mono, fontSize: 30, letterSpacing: 5, color: "#8a93ad", marginBottom: 18 }}>{title}</div> : null}
    {rows.map((r, i) => (
      <div key={i} style={{ display: "flex", alignItems: "center", gap: 26, padding: "14px 0", opacity: r.p ?? 1, borderTop: i ? "1px solid #24304a" : undefined }}>
        <div style={{ width: 40, height: 40, borderRadius: 20, background: r.state === "ok" ? colors.ok : r.state === "bad" ? colors.redBright : "#4a5168", boxShadow: r.state === "off" ? undefined : `0 0 22px ${r.state === "ok" ? colors.ok : colors.redBright}` }} />
        <div style={{ ...mono, fontSize: 40, color: colors.white, letterSpacing: 3, flex: 1 }}>{r.label}</div>
        <div style={{ ...mono, fontSize: 36, letterSpacing: 3, color: r.state === "ok" ? colors.ok : r.state === "bad" ? "#ff8a7a" : "#8a93ad" }}>{r.text}</div>
      </div>
    ))}
  </div>
);

/** Fade helper for crossfading a shot's start (frame-local). */
export const useFadeIn = (n = 10) => {
  const f = useCurrentFrame();
  return interpolate(f, [0, n], [0, 1], C);
};

/** Ramp re-export for chapter files. */
export { ramp };
