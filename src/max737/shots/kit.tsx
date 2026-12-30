import { geoBounds, geoEquirectangular, geoPath } from "d3-geo";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";
import world50 from "world-atlas/countries-50m.json";
import world110 from "world-atlas/countries-110m.json";
import { useEnter } from "../../grid/ui";
import { colors, fonts } from "../theme";
import { ramp } from "./common";

/*
 * 737 MAX 2D kit. Everything draws in 1920×1080 video pixels.
 * Maps (Java, Ethiopia, the world), the angle-of-attack vane, the trim gauge, the MCAS
 * trace chart, the cockpit display with its message area, the cutout switches, the trim
 * wheel and tail cutaway, and small line icons (pilot cap, robot, wrench, simulator...).
 * No people: pilots are cap icons only.
 */

export { Navy, Big, Mark, INK, OUT, Struck } from "../../soyuz11/shots/parts";
export { Checklist, Calendar, Stamp, Doc, TimelineBar } from "../../surfside/shots/cards";
export { StatBox, PinLabel } from "../../soyuz11/shots/kit";
export { DataTag, Draw, Svg, T, PostMortem, MapPin, Timer, NoSign, HBars } from "../../keybridge/shots/kb";

export const INKC = "#e9f1fb";
export const OUTC = "#14161c";
export const GRAY = "#4a5570";
export const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
export const serif = { fontFamily: fonts.serif, fontWeight: 700 } as const;

const SvgBox: React.FC<{ children: React.ReactNode; opacity?: number }> = ({ children, opacity = 1 }) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, opacity, overflow: "visible" }}>
    {children}
  </svg>
);

// =====================================================================
// Maps: an equirectangular base in degrees, panned and zoomed with an SVG transform.
// =====================================================================

type Countries = Feature<Geometry, { name: string }>[];
const toFeatures = (w: unknown) => {
  const topo = w as Topology<{ countries: GeometryCollection<{ name: string }> }>;
  return (feature(topo, topo.objects.countries) as FeatureCollection<Geometry, { name: string }>).features as Countries;
};
const BASE = geoEquirectangular().scale(180 / Math.PI).translate([0, 0]); // 1 unit per degree, y down
const basePath = geoPath(BASE);

let regionCache: { name: string; d: string }[] | null = null;
/** Countries from 50m data between lon 20–135 and lat -25–40 (Indonesia to Ethiopia). */
const regionPaths = () => {
  if (!regionCache) {
    regionCache = toFeatures(world50)
      .filter((f) => {
        const [[x0, y0], [x1, y1]] = geoBounds(f);
        return x1 > 20 && x0 < 135 && y1 > -25 && y0 < 40;
      })
      .map((f) => ({ name: f.properties.name, d: basePath(f) ?? "" }));
  }
  return regionCache;
};
let worldCache: { name: string; d: string }[] | null = null;
const worldPaths = () => {
  if (!worldCache) worldCache = toFeatures(world110).filter((f) => f.properties.name !== "Antarctica").map((f) => ({ name: f.properties.name, d: basePath(f) ?? "" }));
  return worldCache;
};

export type MapView = { lon: number; lat: number; scale: number };
/** Screen position of a lon/lat point in a view. */
export const proj = (v: MapView, lon: number, lat: number): [number, number] => [960 + (lon - v.lon) * v.scale, 540 - (lat - v.lat) * v.scale];
export const mixView = (a: MapView, b: MapView, t: number): MapView => {
  // zoom in log space so it feels even
  const s = Math.exp(Math.log(a.scale) + (Math.log(b.scale) - Math.log(a.scale)) * t);
  return { lon: a.lon + (b.lon - a.lon) * t, lat: a.lat + (b.lat - a.lat) * t, scale: s };
};

export const VIEWS = {
  java: { lon: 109.5, lat: -6.6, scale: 120 } as MapView,
  javaClose: { lon: 107.0, lat: -5.9, scale: 330 } as MapView,
  indonesia: { lon: 112, lat: -3, scale: 55 } as MapView,
  ethiopia: { lon: 39.4, lat: 8.9, scale: 150 } as MapView,
  addisClose: { lon: 39.0, lat: 8.95, scale: 520 } as MapView,
  wide: { lon: 75, lat: 5, scale: 14 } as MapView,
  world: { lon: 10, lat: 18, scale: 5.6 } as MapView,
};

export const PLACES = {
  jakarta: [106.66, -6.13] as [number, number],
  bali: [115.17, -8.75] as [number, number],
  lni610End: [107.12, -5.81] as [number, number],
  pangkal: [106.14, -2.16] as [number, number],
  addis: [38.8, 8.98] as [number, number],
  et302End: [39.25, 8.88] as [number, number],
  nairobi: [36.82, -1.29] as [number, number],
};

export const GeoMap: React.FC<{ view: MapView; world?: boolean; fills?: Record<string, string>; p?: number; children?: (v: MapView) => React.ReactNode; dim?: number }> = ({ view, world, fills = {}, p = 1, children, dim = 0 }) => {
  const paths = useMemo(() => (world ? worldPaths() : regionPaths()), [world]);
  const tf = `translate(${960 - view.lon * view.scale} ${540 + view.lat * view.scale}) scale(${view.scale})`;
  return (
    <AbsoluteFill style={{ background: colors.sea, opacity: p }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute" }}>
        <defs>
          <pattern id="seagrid" width={60} height={60} patternUnits="userSpaceOnUse">
            <path d="M 60 0 L 0 0 0 60" fill="none" stroke="rgba(233,241,251,0.06)" strokeWidth={1} />
          </pattern>
        </defs>
        <rect width={1920} height={1080} fill="url(#seagrid)" />
        <g transform={tf}>
          {paths.map((c, i) => (
            <path key={i} d={c.d} fill={fills[c.name] ?? colors.land} stroke={colors.landEdge} strokeWidth={1.2} vectorEffect="non-scaling-stroke" strokeLinejoin="round" />
          ))}
        </g>
        <rect width={1920} height={1080} fill="#000" opacity={dim} />
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(4,10,24,0.55) 100%)" }} />
      {children ? <SvgBox>{children(view)}</SvgBox> : null}
    </AbsoluteFill>
  );
};

/** A flight line on a map: solid up to p, then (dash 0..1) it turns dashed and fades. No aircraft, no impact. */
export const FlightLine: React.FC<{ v: MapView; pts: [number, number][]; p: number; dash?: number; color?: string; w?: number; id: string }> = ({ v, pts, p, dash = 0, color = colors.gold, w = 7, id }) => {
  const s = pts.map(([lo, la]) => proj(v, lo, la));
  const d = s.map((q, i) => `${i ? "L" : "M"}${q[0].toFixed(1)} ${q[1].toFixed(1)}`).join(" ");
  return (
    <g>
      <mask id={id} maskUnits="userSpaceOnUse" x={-2000} y={-2000} width={6000} height={6000}>
        <path d={d} stroke="#fff" strokeWidth={w + 12} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} strokeLinecap="round" />
      </mask>
      <path d={d} stroke={color} strokeWidth={w} fill="none" mask={`url(#${id})`} strokeLinecap="round" strokeLinejoin="round" opacity={1 - dash} />
      <path d={d} stroke={color} strokeWidth={w * 0.8} fill="none" mask={`url(#${id})`} strokeDasharray="14 14" strokeLinecap="round" opacity={dash * 0.55} />
    </g>
  );
};

/** A town dot with a label. */
export const Town: React.FC<{ v: MapView; at: [number, number]; text: string; p?: number; dx?: number; dy?: number; size?: number; color?: string; anchor?: "start" | "middle" | "end" }> = ({ v, at, text, p = 1, dx = 22, dy = 10, size = 32, color = INKC, anchor = "start" }) => {
  const [x, y] = proj(v, at[0], at[1]);
  return (
    <g opacity={p}>
      <circle cx={x} cy={y} r={11} fill={colors.gold} stroke={OUTC} strokeWidth={3} />
      <text x={x + dx} y={y + dy} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={size} fill={color} letterSpacing={3} textAnchor={anchor} stroke={OUTC} strokeWidth={6} paintOrder="stroke">
        {text}
      </text>
    </g>
  );
};

// =====================================================================
// Black tag with text (top-left), and a centered kinetic card.
// =====================================================================

export const BlackTag: React.FC<{ text: React.ReactNode; sub?: string; p: number; x?: number; y?: number; color?: string; size?: number; red?: boolean; anchor?: "left" | "center" | "right" }> = ({ text, sub, p, x = 80, y = 80, color = colors.gold, size = 46, red, anchor = "left" }) => (
  <div
    style={{
      position: "absolute",
      top: y,
      left: x,
      translate: anchor === "center" ? `-50% ${(1 - p) * 20}px` : anchor === "right" ? `-100% ${(1 - p) * 20}px` : `${(1 - p) * -30}px 0px`,
      opacity: p,
      background: "rgba(0,0,0,0.8)",
      border: `2px solid ${red ? colors.redBright : "rgba(255,255,255,0.3)"}`,
      padding: "12px 26px",
      whiteSpace: "nowrap",
    }}
  >
    <div style={{ ...mono, fontSize: size, color: red ? "#ff8a7a" : color, letterSpacing: 3 }}>{text}</div>
    {sub ? <div style={{ ...mono, fontSize: size * 0.5, color: colors.white, letterSpacing: 3, opacity: 0.85, marginTop: 4 }}>{sub}</div> : null}
  </div>
);

/** Big centered line(s) for kinetic cards. */
export const Line: React.FC<{ text: React.ReactNode; p: number; y?: number; size?: number; color?: string; font?: "serif" | "mono" }> = ({ text, p, y = 540, size = 96, color = INKC, font = "serif" }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      width: 1920,
      top: y,
      translate: `0 -50%`,
      textAlign: "center",
      ...(font === "serif" ? serif : mono),
      fontSize: size,
      color,
      opacity: p,
      scale: String(0.95 + 0.05 * p),
      letterSpacing: font === "mono" ? 4 : 2,
      lineHeight: 1.15,
    }}
  >
    {text}
  </div>
);

/** Fade a whole shot in from black. */
export const FadeIn: React.FC<{ n?: number; children: React.ReactNode }> = ({ n = 10, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: interpolate(f, [0, n], [0, 1], C) }}>{children}</AbsoluteFill>;
};
export const Zoom: React.FC<{ s: number; ox?: number; oy?: number; children: React.ReactNode }> = ({ s, ox = 960, oy = 540, children }) => (
  <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: `${ox}px ${oy}px` }}>{children}</AbsoluteFill>
);
export const Layer: React.FC<{ o: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ o, children, style }) => (o > 0.001 ? <AbsoluteFill style={{ opacity: o, ...style }}>{children}</AbsoluteFill> : null);

// =====================================================================
// Angle-of-attack vane: the vane on a round base, and a needle readout.
// =====================================================================

/** The vane seen side-on on the nose skin, rotated by deg. */
export const VaneIcon: React.FC<{ x: number; y: number; s?: number; deg?: number; color?: string; glow?: number }> = ({ x, y, s = 1, deg = 0, color = INKC, glow = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {glow > 0 ? <circle r={120} fill={colors.gold} opacity={0.18 * glow} /> : null}
    <circle r={34} fill="#9aa1a8" stroke={OUTC} strokeWidth={5} />
    <g transform={`rotate(${-deg})`}>
      <path d="M -10 -14 L 120 -40 L 150 -22 L 150 10 L -10 14 Z" fill={color} stroke={OUTC} strokeWidth={5} strokeLinejoin="round" />
    </g>
    <circle r={10} fill={OUTC} />
  </g>
);

/** Round readout: a needle from 0° to 90°, with an optional ghost needle for the true value. */
export const VaneDial: React.FC<{ x?: number; y?: number; r?: number; deg: number; truth?: number; label?: string; red?: boolean; p?: number }> = ({ x = 960, y = 500, r = 300, deg, truth, label = "ANGLE OF ATTACK", red, p = 1 }) => {
  const a = (d: number) => Math.PI - (Math.min(90, Math.max(-10, d)) / 90) * (Math.PI / 2) - Math.PI / 2; // 0° pointing right, 90° up
  const pt = (d: number, rr: number) => [x + Math.cos(-a(d) + Math.PI) * rr * -1, y - Math.sin(-a(d) + Math.PI) * rr * -1] as const;
  const needle = (d: number) => {
    const t = (d / 90) * (Math.PI / 2);
    return [x + Math.cos(t) * r * 0.85, y - Math.sin(t) * r * 0.85] as const;
  };
  void pt;
  const [nx, ny] = needle(deg);
  const ticks = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90];
  return (
    <g opacity={p}>
      <path d={`M ${x} ${y} L ${x + r} ${y} A ${r} ${r} 0 0 0 ${x} ${y - r} Z`} fill="#0c1326" stroke={INKC} strokeWidth={5} />
      {ticks.map((t) => {
        const q = (t / 90) * (Math.PI / 2);
        return (
          <g key={t}>
            <line x1={x + Math.cos(q) * r * 0.9} y1={y - Math.sin(q) * r * 0.9} x2={x + Math.cos(q) * r} y2={y - Math.sin(q) * r} stroke={INKC} strokeWidth={4} />
            {t % 30 === 0 ? (
              <text x={x + Math.cos(q) * r * 1.12} y={y - Math.sin(q) * r * 1.12 + 12} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} textAnchor="middle">
                {t}°
              </text>
            ) : null}
          </g>
        );
      })}
      {truth !== undefined ? (
        <line x1={x} y1={y} x2={x + Math.cos((truth / 90) * (Math.PI / 2)) * r * 0.85} y2={y - Math.sin((truth / 90) * (Math.PI / 2)) * r * 0.85} stroke={colors.ok} strokeWidth={8} strokeDasharray="14 10" opacity={0.85} />
      ) : null}
      <line x1={x} y1={y} x2={nx} y2={ny} stroke={red ? colors.redBright : colors.gold} strokeWidth={12} strokeLinecap="round" />
      <circle cx={x} cy={y} r={18} fill={red ? colors.redBright : colors.gold} />
      <text x={x + r * 0.55} y={y + 64} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={INKC} textAnchor="middle" letterSpacing={3}>
        {label}
      </text>
      <text x={x + r * 0.62} y={y - r * 0.25} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={64} fill={red ? "#ff8a7a" : colors.gold} textAnchor="middle">
        {Math.abs(deg - Math.round(deg)) < 0.05 || deg < 20 ? Math.round(deg) : deg.toFixed(1)}°
      </text>
    </g>
  );
};

// =====================================================================
// Side view of the airplane (line drawing), for the 2D shots.
// =====================================================================

/**
 * Turbofan nacelle seen from the side, intake to the right: a rounded front lip, a straight
 * barrel, then a short taper to the exhaust. (cx, cy) is its center, L half its length, H half
 * its height.
 */
const nacellePath = (cx: number, cy: number, L: number, H: number) => {
  const f = cx + L;
  const r = cx - L;
  return [
    `M ${f - H * 0.25} ${cy - H}`,
    `C ${f + H * 0.12} ${cy - H}, ${f + H * 0.12} ${cy + H}, ${f - H * 0.25} ${cy + H}`,
    `L ${cx - L * 0.3} ${cy + H}`,
    `C ${cx - L * 0.6} ${cy + H}, ${r} ${cy + H * 0.75}, ${r} ${cy + H * 0.62}`,
    `L ${r} ${cy - H * 0.62}`,
    `C ${r} ${cy - H * 0.75}, ${cx - L * 0.6} ${cy - H}, ${cx - L * 0.3} ${cy - H}`,
    "Z",
  ].join(" ");
};

/** Generic narrowbody side view, nose right, centered at (x, y), length 1000 px at s = 1. */
export const PlaneSide: React.FC<{ x?: number; y?: number; s?: number; old?: boolean; bigLow?: boolean; color?: string; fill?: string; stab?: number; vane?: boolean; vaneColor?: string; p?: number; ground?: boolean; airstairs?: boolean; engineColor?: string; gear?: boolean }> = ({
  x = 960,
  y = 540,
  s = 1,
  old = false,
  bigLow = false,
  color = INKC,
  fill = "#16213f",
  stab = 0,
  vane = false,
  vaneColor = colors.gold,
  p = 1,
  ground = false,
  airstairs = false,
  engineColor,
  gear = true,
}) => {
  // fuselage from x -500 (tail) to 500 (nose), radius 48
  const body = "M -500 -40 L -470 -60 L 380 -48 C 440 -46 480 -30 500 0 C 480 24 440 44 380 48 L -360 48 C -420 46 -470 20 -500 -10 Z";
  const fin = "M -330 -48 L -420 -210 L -470 -210 L -470 -55";
  const eng = old ? { cx: 40, cy: 84, rx: 82, ry: 30 } : bigLow ? { cx: 40, cy: 118, rx: 100, ry: 50 } : { cx: 110, cy: 86, rx: 100, ry: 50 };
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
      {ground ? <line x1={-640} y1={150} x2={640} y2={150} stroke={GRAY} strokeWidth={4} /> : null}
      <path d={fin} fill={fill} stroke={color} strokeWidth={5} strokeLinejoin="round" />
      <g transform={`rotate(${-stab} -430 -50)`}>
        <path d="M -380 -50 L -470 -62 L -500 -50 L -470 -40 Z" fill={fill} stroke={color} strokeWidth={5} strokeLinejoin="round" />
      </g>
      <path d={body} fill={fill} stroke={color} strokeWidth={5} strokeLinejoin="round" />
      {/* wing (seen edge-on, a slanted band at the belly) */}
      <path d="M 120 30 L -160 58 L -190 58 L 40 30 Z" fill={fill} stroke={color} strokeWidth={4} strokeLinejoin="round" />
      {/* windows */}
      {Array.from({ length: 26 }, (_, i) => (
        <rect key={i} x={-330 + i * 25} y={-22} width={10} height={14} rx={3} fill={color} opacity={0.6} />
      ))}
      {/* cockpit windows: a side pane and a front pane, set just under the nose's top line */}
      <path d="M 424 -37 L 452 -30 L 452 -23.5 L 424 -26.5 Z" fill={color} opacity={0.6} />
      <path d="M 456 -28 L 471 -20.5 L 469 -15 L 455 -22.5 Z" fill={color} opacity={0.6} />
      {/* engine + pylon */}
      <line x1={eng.cx - 30} y1={eng.cy - eng.ry} x2={eng.cx - 60} y2={40} stroke={color} strokeWidth={5} />
      <path d={nacellePath(eng.cx, eng.cy, eng.rx, eng.ry)} fill={fill} stroke={engineColor ?? color} strokeWidth={5} strokeLinejoin="round" />
      <path d={`M ${eng.cx - eng.rx} ${eng.cy - eng.ry * 0.38} L ${eng.cx - eng.rx - eng.ry * 0.75} ${eng.cy} L ${eng.cx - eng.rx} ${eng.cy + eng.ry * 0.38}`} fill={fill} stroke={engineColor ?? color} strokeWidth={4} strokeLinejoin="round" />
      <line x1={eng.cx + eng.rx - 6} y1={eng.cy - eng.ry + 6} x2={eng.cx + eng.rx - 6} y2={eng.cy + eng.ry - 6} stroke={engineColor ?? color} strokeWidth={4} />
      {gear ? (
        <>
          <line x1={-40} y1={48} x2={-40} y2={128} stroke={color} strokeWidth={6} />
          <circle cx={-40} cy={132} r={18} fill={OUTC} stroke={color} strokeWidth={4} />
          <line x1={400} y1={46} x2={400} y2={124} stroke={color} strokeWidth={5} />
          <circle cx={400} cy={132} r={16} fill={OUTC} stroke={color} strokeWidth={4} />
        </>
      ) : null}
      {vane ? <path d="M 452 -4 L 478 -14 L 482 -6 L 456 2 Z" fill={vaneColor} stroke={OUTC} strokeWidth={2} /> : null}
      {airstairs ? <path d="M 400 0 L 520 150 M 410 12 L 540 150 M 418 30 L 438 30 M 436 52 L 456 52 M 455 76 L 475 76 M 474 100 L 494 100 M 493 124 L 513 124" stroke={color} strokeWidth={4} /> : null}
    </g>
  );
};

/** Generic narrowbody seen from above (icon), nose up. */
export const PlaneTop: React.FC<{ x: number; y: number; s?: number; rot?: number; color?: string; p?: number }> = ({ x, y, s = 1, rot = 0, color = INKC, p = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={p}>
    <path d="M 0 -40 C 5 -36 6 -28 6 -20 L 6 -6 L 38 10 L 38 16 L 6 8 L 5 28 L 14 36 L 14 40 L 0 36 L -14 40 L -14 36 L -5 28 L -6 8 L -38 16 L -38 10 L -6 -6 L -6 -20 C -6 -28 -5 -36 0 -40 Z" fill={color} stroke={OUTC} strokeWidth={2} strokeLinejoin="round" />
  </g>
);

// =====================================================================
// Trim gauge: tail side view with the stabilizer angle, a units scale and a needle.
// =====================================================================

/** nd: nose-down trim amount 0..1 (0 = neutral, 1 = full nose-down); negative = nose-up. */
export const TrimGauge: React.FC<{ x?: number; y?: number; s?: number; nd: number; p?: number; label?: boolean }> = ({ x = 1500, y = 420, s = 1, nd, p = 1, label = true }) => {
  const ang = nd * 14; // visual stabilizer angle, exaggerated
  const needle = -90 + nd * 70; // degrees from straight up: + toward nose-down (right)
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
      <rect x={-250} y={-200} width={500} height={420} rx={18} fill="rgba(5,10,22,0.85)" stroke={INKC} strokeWidth={3} />
      {/* tail cone and fin */}
      <path d="M -220 -40 L 120 -60 L 120 40 L -160 20 Z" fill="#16213f" stroke={INKC} strokeWidth={4} strokeLinejoin="round" />
      <path d="M 40 -55 L -60 -170 L -120 -170 L -150 -36" fill="#16213f" stroke={INKC} strokeWidth={4} strokeLinejoin="round" />
      <g transform={`rotate(${-ang} -140 -20)`}>
        <path d="M -40 -22 L -200 -30 L -230 -20 L -200 -10 Z" fill={nd > 0.05 ? colors.mcas : nd < -0.05 ? colors.pilot : INKC} stroke={OUTC} strokeWidth={3} strokeLinejoin="round" />
      </g>
      {/* scale */}
      <path d="M -160 170 A 160 160 0 0 1 160 170" fill="none" stroke={GRAY} strokeWidth={14} />
      <path d="M 0 10 A 160 160 0 0 1 160 170" fill="none" stroke={colors.mcas} strokeWidth={14} opacity={0.75} transform="translate(0 0)" />
      <path d="M -160 170 A 160 160 0 0 1 0 10" fill="none" stroke={colors.pilot} strokeWidth={14} opacity={0.75} />
      <g transform={`translate(0 170) rotate(${needle + 90})`}>
        <line x1={0} y1={0} x2={0} y2={-150} stroke={INKC} strokeWidth={8} strokeLinecap="round" />
      </g>
      <circle cx={0} cy={170} r={12} fill={INKC} />
      {label ? (
        <>
          <text x={-150} y={205} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={colors.pilot} textAnchor="middle" letterSpacing={2}>
            NOSE UP
          </text>
          <text x={150} y={205} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={colors.mcas} textAnchor="middle" letterSpacing={2}>
            NOSE DOWN
          </text>
          <text x={0} y={-168} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={24} fill={INKC} textAnchor="middle" letterSpacing={3} opacity={0}>
            TRIM
          </text>
        </>
      ) : null}
    </g>
  );
};

// =====================================================================
// MCAS trace: a strip chart of nose-down pulses (red), pilot nose-up trim (gold) and the trim line.
// Shapes follow the reports' timelines, not to scale. The chart never shows the end of a flight.
// =====================================================================

export type Pulse = { t: number; kind: "mcas" | "pilot"; len: number; amt: number };

/** Lion Air 610: MCAS pushes, the captain trims back (a bit more), then after the handover shorter bursts. */
export const LNI_PULSES: Pulse[] = (() => {
  const out: Pulse[] = [];
  let t = 0.03;
  for (let i = 0; i < 22; i++) {
    out.push({ t, kind: "mcas", len: 0.012, amt: 1 });
    out.push({ t: t + 0.016, kind: "pilot", len: 0.012, amt: i < 17 ? 1.05 : 0.45 });
    t += 0.043;
  }
  return out;
})();
/** Ethiopian 302: two pushes, cutout, a long flat stretch, back on, one more push. */
export const ET_PULSES: Pulse[] = [
  { t: 0.1, kind: "mcas", len: 0.03, amt: 1.2 },
  { t: 0.16, kind: "pilot", len: 0.02, amt: 0.6 },
  { t: 0.24, kind: "mcas", len: 0.03, amt: 1.2 },
  { t: 0.3, kind: "pilot", len: 0.02, amt: 0.3 },
  { t: 0.82, kind: "pilot", len: 0.015, amt: 0.3 },
  { t: 0.88, kind: "mcas", len: 0.03, amt: 1.3 },
];

/** Trim value (nose-down positive) after the pulses up to time u. */
export const trimAt = (pulses: Pulse[], u: number) =>
  pulses.reduce((s, q) => {
    const k = Math.min(1, Math.max(0, (u - q.t) / q.len));
    return s + (q.kind === "mcas" ? 1 : -1) * q.amt * k;
  }, 0);

export const TraceChart: React.FC<{
  pulses: Pulse[];
  /** How far the chart has drawn (0..1 of its time axis). */
  u: number;
  x?: number;
  y?: number;
  w?: number;
  h?: number;
  p?: number;
  /** Scale of the trim line (units per pulse). */
  k?: number;
  trimLine?: boolean;
  /** Pitch line held level (the captain's). */
  pitchLine?: boolean;
  counter?: boolean;
  title?: string;
  /** Marks (time, label) under the axis. */
  marks?: { t: number; text: string; color?: string; p?: number }[];
}> = ({ pulses, u, x = 960, y = 560, w = 1500, h = 560, p = 1, k = 0.4, trimLine = true, pitchLine = false, counter = false, title = "STABILIZER TRIM", marks = [] }) => {
  const x0 = x - w / 2;
  const yTop = y - h / 2;
  const mid = y - 40;
  const px = (t: number) => x0 + 40 + t * (w - 80);
  const bandH = 90;
  const lane = { mcas: yTop + 90, pilot: yTop + 200 };
  const pts = Array.from({ length: 161 }, (_, i) => i / 160).filter((t) => t <= u + 1e-6);
  const trimY = (t: number) => mid + 60 + Math.min(220, trimAt(pulses, t) * k * 40);
  const n = pulses.filter((q) => q.kind === "mcas" && q.t <= u).length;
  return (
    <g opacity={p}>
      <rect x={x0} y={yTop} width={w} height={h} rx={10} fill="rgba(5,10,22,0.85)" stroke={INKC} strokeWidth={3} />
      <text x={x0 + 30} y={yTop + 44} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={INKC} letterSpacing={3}>
        {title}
      </text>
      <text x={x0 + w - 30} y={yTop + 44} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={20} fill={INKC} opacity={0.55} textAnchor="end" letterSpacing={2}>
        NOT TO SCALE
      </text>
      <text x={x0 + 30} y={lane.mcas + 8} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={colors.mcas} letterSpacing={2}>
        MCAS ▼
      </text>
      <text x={x0 + 30} y={lane.pilot + 8} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={colors.pilot} letterSpacing={2}>
        PILOT ▲
      </text>
      {pulses
        .filter((q) => q.t <= u)
        .map((q, i) => {
          const a = px(q.t);
          const b = px(Math.min(u, q.t + q.len));
          const hh = (q.kind === "mcas" ? bandH * 0.7 : bandH * 0.7 * Math.min(1, q.amt));
          const yy = q.kind === "mcas" ? lane.mcas : lane.pilot;
          return <rect key={i} x={Math.max(a, x0 + 150)} y={yy - hh / 2} width={Math.max(3, b - a)} height={hh} fill={q.kind === "mcas" ? colors.mcas : colors.pilot} rx={2} />;
        })}
      <line x1={x0 + 150} y1={mid + 60} x2={x0 + w - 30} y2={mid + 60} stroke={GRAY} strokeWidth={2} strokeDasharray="8 8" />
      {trimLine && pts.length > 1 ? (
        <>
          <polyline points={pts.map((t) => `${Math.max(px(t), x0 + 150)},${trimY(t)}`).join(" ")} fill="none" stroke={INKC} strokeWidth={5} strokeLinejoin="round" />
          <text x={x0 + 30} y={mid + 68} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={INKC} letterSpacing={2}>
            TRIM
          </text>
          <text x={x0 + 30} y={mid + 96} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={18} fill={colors.mcas} letterSpacing={2}>
            ↓ NOSE DN
          </text>
        </>
      ) : null}
      {pitchLine ? (
        <>
          <line x1={x0 + 150} y1={y + h / 2 - 50} x2={Math.max(x0 + 150, px(u))} y2={y + h / 2 - 50} stroke={colors.ok} strokeWidth={5} />
          <text x={x0 + 30} y={y + h / 2 - 42} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={colors.ok} letterSpacing={2}>
            PITCH
          </text>
        </>
      ) : null}
      {marks.map((m, i) => (
        <g key={i} opacity={m.p ?? 1}>
          <line x1={px(m.t)} y1={yTop + 60} x2={px(m.t)} y2={y + h / 2 - 10} stroke={m.color ?? INKC} strokeWidth={3} strokeDasharray="6 8" />
          <text x={px(m.t) + 10} y={y + h / 2 - 16} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={m.color ?? INKC} letterSpacing={2}>
            {m.text}
          </text>
        </g>
      ))}
      {counter ? (
        <text x={x0 + w - 30} y={yTop + 100} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={52} fill={colors.mcas} textAnchor="end">
          ×{n}
        </text>
      ) : null}
    </g>
  );
};

// =====================================================================
// Severity ladder, wedge, column force.
// =====================================================================

export const SeverityLadder: React.FC<{ at: number; p?: number; x?: number; y?: number; marker?: number; ghost?: number[] }> = ({ at, p = 1, x = 960, y = 420, marker = 1, ghost = [] }) => {
  const rungs = ["MINOR", "MAJOR", "HAZARDOUS", "CATASTROPHIC"];
  const cols = ["#5c8f6a", "#c9a23a", colors.orange, colors.redBright];
  return (
    <g opacity={p} transform={`translate(${x} ${y})`}>
      {rungs.map((r, i) => {
        const xx = -660 + i * 340;
        const on = i === at;
        return (
          <g key={r}>
            <rect x={xx} y={-60} width={300} height={120} rx={10} fill={on ? cols[i] : "#121a33"} stroke={cols[i]} strokeWidth={5} opacity={ghost.includes(i) ? 0.35 : 1} />
            <text x={xx + 150} y={14} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={i === 3 ? 30 : 36} fill={on ? OUTC : cols[i]} letterSpacing={2}>
              {r}
            </text>
          </g>
        );
      })}
      <g transform={`translate(${-660 + at * 340 + 150} ${-90})`} opacity={marker}>
        <path d="M -24 -36 L 24 -36 L 0 0 Z" fill={INKC} />
      </g>
    </g>
  );
};

/** MCAS authority wedge: an angle drawn from a pivot (visually scaled). */
export const Wedge: React.FC<{ x: number; y: number; deg: number; r?: number; color?: string; label?: string; p?: number; scale?: number }> = ({ x, y, deg, r = 300, color = colors.mcas, label, p = 1, scale = 12 }) => {
  const a = (deg * scale * Math.PI) / 180;
  return (
    <g opacity={p}>
      <path d={`M ${x} ${y} L ${x - r} ${y} A ${r} ${r} 0 0 1 ${x - Math.cos(a) * r} ${y - Math.sin(a) * r} Z`} fill={color} opacity={0.35} />
      <line x1={x} y1={y} x2={x - r} y2={y} stroke={INKC} strokeWidth={5} />
      <line x1={x} y1={y} x2={x - Math.cos(a) * r} y2={y - Math.sin(a) * r} stroke={color} strokeWidth={7} />
      <circle cx={x} cy={y} r={10} fill={INKC} />
      {label ? (
        <text x={x - r * 0.62} y={y - Math.sin(a / 2) * r * 0.62 - 24} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={54} fill={INKC} textAnchor="middle">
          {label}
        </text>
      ) : null}
    </g>
  );
};

/** Vertical bar of column force (lb) with a limit line. */
export const ForceBar: React.FC<{ x: number; y?: number; h?: number; lb: number; max?: number; limit?: number; limitP?: number; label?: string; color?: string; p?: number; w?: number }> = ({ x, y = 860, h = 560, lb, max = 130, limit = 75, limitP = 0, label = "PULL", color = colors.gold, p = 1, w = 150 }) => {
  const hh = (Math.min(max, lb) / max) * h;
  const ly = y - (limit / max) * h;
  return (
    <g opacity={p}>
      <rect x={x - w / 2} y={y - h} width={w} height={h} fill="#0c1326" stroke={INKC} strokeWidth={4} />
      <rect x={x - w / 2 + 6} y={y - hh} width={w - 12} height={Math.max(0, hh - 6)} fill={color} />
      <text x={x} y={y + 50} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={3}>
        {label}
      </text>
      <text x={x + w / 2 + 20} y={y - hh + 16} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={color}>
        {Math.round(lb)} LB
      </text>
      <g opacity={limitP}>
        <line x1={x - w / 2 - 40} y1={ly} x2={x + w / 2 + 40} y2={ly} stroke={colors.redBright} strokeWidth={6} strokeDasharray="16 10" />
        <text x={x - w / 2 - 50} y={ly + 12} textAnchor="end" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill="#ff8a7a">
          LIMIT {limit} LB
        </text>
      </g>
    </g>
  );
};

// =====================================================================
// Cockpit: primary flight display (line drawing) with a message area; cutout switches; trim wheel.
// =====================================================================

export const PFD: React.FC<{
  x?: number;
  y?: number;
  s?: number;
  p?: number;
  msg?: string;
  /** 0 = blank, 1 = lit; "ghost" draws it dashed (it should have been there); "x" crosses it out. */
  msgState?: number;
  ghost?: number;
  cross?: number;
  flags?: number;
  pitch?: number;
  spd?: string;
  alt?: string;
  overspeed?: number;
}> = ({ x = 960, y = 500, s = 1, p = 1, msg = "AOA DISAGREE", msgState = 0, ghost = 0, cross = 0, flags = 0, pitch = 0, spd = "", alt = "", overspeed = 0 }) => {
  const W = 760;
  const H = 620;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
      <rect x={-W / 2 - 24} y={-H / 2 - 24} width={W + 48} height={H + 48} rx={20} fill="#20252e" stroke={INKC} strokeWidth={4} />
      <rect x={-W / 2} y={-H / 2} width={W} height={H} fill={colors.display} />
      <clipPath id="adi">
        <rect x={-200} y={-200} width={400} height={360} rx={30} />
      </clipPath>
      <g clipPath="url(#adi)">
        <g transform={`translate(0 ${pitch * 8})`}>
          <rect x={-400} y={-600} width={800} height={600} fill={colors.sky} />
          <rect x={-400} y={0} width={800} height={600} fill={colors.earth} />
          <line x1={-400} y1={0} x2={400} y2={0} stroke="#fff" strokeWidth={4} />
          {[-40, -20, 20, 40].map((d) => (
            <line key={d} x1={-40} y1={d * 2.5} x2={40} y2={d * 2.5} stroke="#fff" strokeWidth={3} />
          ))}
        </g>
      </g>
      <path d="M -120 -20 L -40 -20 L -40 0 M 120 -20 L 40 -20 L 40 0" stroke="#000" strokeWidth={12} fill="none" />
      <path d="M -120 -20 L -40 -20 L -40 0 M 120 -20 L 40 -20 L 40 0" stroke={colors.gold} strokeWidth={6} fill="none" />
      {/* speed tape (left) and altitude tape (right) */}
      <rect x={-W / 2 + 20} y={-220} width={110} height={420} fill="#3a3f48" />
      <rect x={W / 2 - 130} y={-220} width={110} height={420} fill="#3a3f48" />
      {overspeed > 0 ? <rect x={-W / 2 + 112} y={-220} width={18} height={220 * overspeed} fill={colors.redBright} /> : null}
      <text x={-W / 2 + 75} y={-4} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill="#fff">
        {spd}
      </text>
      <text x={W / 2 - 75} y={-4} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill="#fff">
        {alt}
      </text>
      <g opacity={flags}>
        <rect x={-W / 2 + 26} y={-120} width={98} height={46} fill="none" stroke={colors.amber} strokeWidth={4} />
        <text x={-W / 2 + 75} y={-86} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.amber}>
          IAS
        </text>
        <rect x={W / 2 - 124} y={-120} width={98} height={46} fill="none" stroke={colors.amber} strokeWidth={4} />
        <text x={W / 2 - 75} y={-86} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.amber}>
          ALT
        </text>
        <text x={0} y={-236} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.amber} letterSpacing={2}>
          IAS DISAGREE · ALT DISAGREE
        </text>
      </g>
      {/* message area */}
      <rect x={-300} y={218} width={600} height={66} fill="none" stroke={GRAY} strokeWidth={2} strokeDasharray="6 8" />
      <text x={0} y={264} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={42} fill={colors.amber} letterSpacing={3} opacity={msgState}>
        {msg}
      </text>
      <text x={0} y={264} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={42} fill="none" stroke={colors.amber} strokeWidth={1.5} strokeDasharray="6 5" letterSpacing={3} opacity={ghost * 0.8}>
        {msg}
      </text>
      <g opacity={cross} stroke="#9aa1a8" strokeWidth={8} strokeLinecap="round">
        <line x1={-290} y1={226} x2={290} y2={276} />
        <line x1={-290} y1={276} x2={290} y2={226} />
      </g>
    </g>
  );
};

/** Two STAB TRIM CUTOUT switches on the center console; state 0 = NORMAL, 1 = CUTOUT. */
export const Cutout: React.FC<{ x?: number; y?: number; s?: number; state: number; p?: number }> = ({ x = 960, y = 520, s = 1, state, p = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
    <rect x={-380} y={-260} width={760} height={520} rx={22} fill="#1d222a" stroke={INKC} strokeWidth={4} />
    <text x={0} y={-190} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} fill={INKC} letterSpacing={4}>
      STAB TRIM
    </text>
    {[-170, 170].map((dx, i) => (
      <g key={dx} transform={`translate(${dx} 20)`}>
        <rect x={-110} y={-130} width={220} height={260} rx={14} fill="#11151b" stroke={GRAY} strokeWidth={3} />
        <text x={0} y={-90} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={INKC}>
          {i ? "AUTO PILOT" : "MAIN ELECT"}
        </text>
        <text x={0} y={-52} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={24} fill={state > 0.5 ? GRAY : colors.ok}>
          NORMAL
        </text>
        <text x={0} y={112} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={24} fill={state > 0.5 ? colors.redBright : GRAY}>
          CUTOUT
        </text>
        {/* guard + toggle */}
        <rect x={-46} y={-30} width={92} height={110} rx={10} fill="none" stroke={colors.redBright} strokeWidth={5} />
        <g transform={`translate(0 25) rotate(${-38 + 76 * state})`}>
          <rect x={-14} y={-90} width={28} height={90} rx={8} fill="#d6d9de" stroke={OUTC} strokeWidth={3} transform="rotate(180)" />
          <circle r={18} fill="#9aa1a8" stroke={OUTC} strokeWidth={3} />
        </g>
      </g>
    ))}
  </g>
);

/** Manual trim wheel (side view of the wheel with a handle), turning by rot; locked shows a padlock. */
export const TrimWheel: React.FC<{ x: number; y: number; r?: number; rot: number; locked?: number; strain?: number; p?: number; color?: string }> = ({ x, y, r = 170, rot, locked = 0, strain = 0, p = 1, color = INKC }) => (
  <g opacity={p} transform={`translate(${x + Math.sin(strain * 40) * strain * 3} ${y})`}>
    <g transform={`rotate(${rot})`}>
      <circle r={r} fill="none" stroke={color} strokeWidth={22} />
      {[0, 60, 120, 180, 240, 300].map((a) => (
        <line key={a} x1={0} y1={0} x2={Math.cos((a * Math.PI) / 180) * r} y2={Math.sin((a * Math.PI) / 180) * r} stroke={color} strokeWidth={8} />
      ))}
      {Array.from({ length: 24 }, (_, i) => (
        <rect key={i} x={r - 6} y={-5} width={14} height={10} fill={OUTC} transform={`rotate(${i * 15})`} />
      ))}
      <circle cx={r * 0.72} cy={0} r={22} fill={colors.gold} stroke={OUTC} strokeWidth={4} />
    </g>
    <circle r={30} fill={GRAY} stroke={color} strokeWidth={5} />
    <g opacity={locked} transform={`translate(${r * 0.95} ${-r * 0.95}) scale(${0.8 + 0.2 * locked})`}>
      <rect x={-50} y={-20} width={100} height={80} rx={10} fill={colors.redBright} stroke={OUTC} strokeWidth={5} />
      <path d="M -30 -20 L -30 -50 A 30 30 0 0 1 30 -50 L 30 -20" fill="none" stroke={colors.redBright} strokeWidth={14} />
      <circle cx={0} cy={18} r={10} fill={OUTC} />
    </g>
  </g>
);

/** Control column (side view) that can shake. */
export const Column: React.FC<{ x: number; y: number; s?: number; shake?: number; frame?: number; p?: number; pull?: number }> = ({ x, y, s = 1, shake = 0, frame = 0, p = 1, pull = 0 }) => {
  const j = shake * Math.sin(frame * 2.7) * 7;
  return (
    <g transform={`translate(${x + j} ${y}) scale(${s})`} opacity={p}>
      <rect x={-140} y={180} width={280} height={40} rx={8} fill={GRAY} stroke={INKC} strokeWidth={4} />
      <g transform={`rotate(${-pull * 12} 0 200)`}>
        <rect x={-18} y={-160} width={36} height={360} rx={10} fill="#2a2f38" stroke={INKC} strokeWidth={5} />
        <path d="M -120 -200 L 120 -200 L 140 -150 L 70 -150 L 50 -180 L -50 -180 L -70 -150 L -140 -150 Z" fill="#2a2f38" stroke={INKC} strokeWidth={5} strokeLinejoin="round" />
      </g>
      {shake > 0.05
        ? [-1, 1].map((sd) => (
            <path key={sd} d={`M ${sd * 170} -190 q ${sd * 20} 20 0 40 q ${sd * -20} 20 0 40 q ${sd * 20} 20 0 40`} fill="none" stroke={colors.amber} strokeWidth={6} opacity={shake * (0.6 + 0.4 * Math.sin(frame * 0.9))} />
          ))
        : null}
    </g>
  );
};

/** Tail cutaway: trim wheel (cockpit) → cable → jackscrew → stabilizer, with air-load arrows. */
export const TailCutaway: React.FC<{ p?: number; draw?: number; load?: number; frame?: number; stab?: number; wheelRot?: number; locked?: number; strain?: number }> = ({ p = 1, draw = 1, load = 0, frame = 0, stab = 0, wheelRot = 0, locked = 0, strain = 0 }) => {
  const q = (a: number, b: number) => Math.min(1, Math.max(0, (draw - a) / (b - a)));
  return (
    <g opacity={p}>
      {/* fuselage outline from the cockpit (right) to the tail (left) */}
      <path d="M 120 520 L 1560 470 C 1700 470 1800 520 1830 560 C 1800 600 1700 640 1560 640 L 260 640 C 200 640 140 600 120 560 Z" fill="#101a33" stroke={INKC} strokeWidth={5} />
      <path d="M 360 470 L 230 230 L 150 230 L 130 500" fill="#101a33" stroke={INKC} strokeWidth={5} strokeLinejoin="round" />
      <TrimWheel x={1500} y={560} r={60} rot={wheelRot} locked={locked} strain={strain} p={q(0, 0.25)} />
      <path d="M 1440 560 L 560 560" stroke={colors.gold} strokeWidth={5} strokeDasharray="1" pathLength={1} strokeDashoffset={1 - q(0.2, 0.6)} />
      {/* jackscrew */}
      <g opacity={q(0.55, 0.8)}>
        <rect x={420} y={460} width={34} height={160} fill={GRAY} stroke={INKC} strokeWidth={4} />
        {Array.from({ length: 12 }, (_, i) => (
          <line key={i} x1={420} y1={470 + i * 13} x2={454} y2={478 + i * 13} stroke={INKC} strokeWidth={3} />
        ))}
        <line x1={454} y1={560} x2={560} y2={560} stroke={colors.gold} strokeWidth={5} />
      </g>
      {/* stabilizer */}
      <g opacity={q(0.75, 1)} transform={`rotate(${-stab} 330 470)`}>
        <path d="M 470 465 L 160 450 L 110 470 L 160 488 Z" fill={colors.mcas} stroke={OUTC} strokeWidth={4} strokeLinejoin="round" />
      </g>
      {load > 0
        ? [160, 230, 300, 370].map((xx, i) => {
            const L = 40 + load * 120 * (0.8 + 0.2 * Math.sin(frame / 6 + i));
            return (
              <g key={xx} opacity={Math.min(1, load * 2)}>
                <line x1={xx} y1={380 - L} x2={xx} y2={440} stroke={colors.orange} strokeWidth={10} />
                <path d={`M ${xx - 18} 425 L ${xx + 18} 425 L ${xx} 452 Z`} fill={colors.orange} />
              </g>
            );
          })
        : null}
      {load > 0 ? (
        <g opacity={Math.min(1, load * 2)}>
          <path d={`M 437 ${450 - load * 50} L 437 ${620 + load * 50}`} stroke={colors.redBright} strokeWidth={12 + load * 10} strokeLinecap="round" />
        </g>
      ) : null}
    </g>
  );
};

// =====================================================================
// Small icons.
// =====================================================================

/**
 * Pilot represented by a cap only (no faces): an airline captain's peaked cap, seen from the
 * front and a little above. A wide crown over a braided band, a gold wings badge, a gold chin
 * cord and a glossy black peak with gold leaf. Spans about x ±72, y -80..34 at s = 1, sitting on
 * (x, y) at the band's lower edge. `shadow` grays it out.
 */
export const PilotCap: React.FC<{ x: number; y: number; s?: number; color?: string; p?: number; shadow?: number }> = ({ x, y, s = 1, color = INKC, p = 1, shadow = 0 }) => {
  const gold = shadow ? GRAY : colors.gold;
  const crown = shadow ? "#2a3044" : "#1b2440";
  const top = shadow ? "#323a52" : "#25305a";
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p} strokeLinejoin="round">
      {/* crown: flares out from the band to a wide, flat top */}
      <path d="M -46 -16 C -54 -34 -74 -50 -70 -62 C -64 -78 64 -78 70 -62 C 74 -50 54 -34 46 -16 Z" fill={crown} stroke={color} strokeWidth={5} />
      {/* top of the crown, seen a little from above */}
      <path d="M -66 -62 C -60 -74 60 -74 66 -62 C 50 -56 -50 -56 -66 -62 Z" fill={top} stroke={color} strokeWidth={3} />
      {/* band with gold piping */}
      <path d="M -48 -18 C -20 -12 20 -12 48 -18 L 48 2 C 20 8 -20 8 -48 2 Z" fill="#0e1322" stroke={color} strokeWidth={5} />
      <path d="M -46 -13 C -20 -7 20 -7 46 -13" stroke={gold} strokeWidth={2.5} fill="none" />
      {/* wings badge */}
      <path d="M 0 -40 L -10 -30 L 0 -20 L 10 -30 Z" fill={gold} />
      <path d="M -8 -32 C -18 -40 -34 -40 -44 -36 C -34 -32 -20 -28 -8 -27 Z" fill={gold} />
      <path d="M 8 -32 C 18 -40 34 -40 44 -36 C 34 -32 20 -28 8 -27 Z" fill={gold} />
      {/* chin cord */}
      <path d="M -46 -3 C -20 3 20 3 46 -3" stroke={gold} strokeWidth={5} fill="none" strokeLinecap="round" />
      <circle cx={-46} cy={-3} r={4} fill={gold} />
      <circle cx={46} cy={-3} r={4} fill={gold} />
      {/* peak (visor), glossy black, with gold leaf along its edge */}
      <path d="M -50 2 C -30 10 30 10 50 2 C 52 22 26 34 0 34 C -26 34 -52 22 -50 2 Z" fill="#0a0c10" stroke={color} strokeWidth={5} />
      <path d="M -42 16 C -20 27 20 27 42 16" stroke={gold} strokeWidth={3} fill="none" strokeDasharray="7 5" />
      <path d="M -24 9 C -10 12 10 12 24 9" stroke="#ffffff" strokeOpacity={0.25} strokeWidth={3} fill="none" strokeLinecap="round" />
    </g>
  );
};

export const Robot: React.FC<{ x: number; y: number; s?: number; p?: number }> = ({ x, y, s = 1, p = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p} stroke={INKC} strokeWidth={5} fill="#1b2440">
    <rect x={-56} y={-70} width={112} height={90} rx={12} />
    <circle cx={-22} cy={-28} r={12} fill={colors.gold} />
    <circle cx={22} cy={-28} r={12} fill={colors.gold} />
    <line x1={0} y1={-70} x2={0} y2={-100} />
    <circle cx={0} cy={-106} r={8} fill={colors.redBright} />
    <rect x={-26} y={0} width={52} height={8} fill={INKC} stroke="none" />
  </g>
);

export const Wrench: React.FC<{ x: number; y: number; s?: number; rot?: number; p?: number; color?: string }> = ({ x, y, s = 1, rot = -45, p = 1, color = INKC }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={p}>
    <path d="M -12 -90 L 12 -90 L 12 50 L -12 50 Z" fill={color} stroke={OUTC} strokeWidth={3} />
    <path d="M -36 50 A 40 40 0 1 0 36 50 L 18 70 L 18 50 L -18 50 L -18 70 Z" fill={color} stroke={OUTC} strokeWidth={3} />
  </g>
);

/** Full-motion simulator: a box on six legs. */
export const Simulator: React.FC<{ x: number; y: number; s?: number; p?: number; cross?: number; check?: number; color?: string }> = ({ x, y, s = 1, p = 1, cross = 0, check = 0, color = INKC }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
    <path d="M -150 -160 L 150 -160 L 170 -20 L -170 -20 Z" fill="#1b2440" stroke={color} strokeWidth={6} strokeLinejoin="round" />
    <path d="M -110 -130 L 110 -130 L 120 -70 L -120 -70 Z" fill="#0c1326" stroke={color} strokeWidth={4} />
    {[-130, -60, 60, 130].map((dx) => (
      <line key={dx} x1={dx} y1={-20} x2={dx * 0.7} y2={120} stroke={color} strokeWidth={8} />
    ))}
    <line x1={-200} y1={124} x2={200} y2={124} stroke={color} strokeWidth={6} />
    <g opacity={cross}>
      <line x1={-210} y1={-190} x2={210} y2={150} stroke={colors.redBright} strokeWidth={18} strokeLinecap="round" />
    </g>
    <g opacity={check}>
      <circle cx={170} cy={-170} r={60} fill={colors.ok} stroke={OUTC} strokeWidth={5} />
      <path d="M 140 -170 L 162 -146 L 202 -196" stroke={OUTC} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </g>
  </g>
);

export const Stopwatch: React.FC<{ x: number; y: number; r?: number; sec: number; p?: number; label?: string; color?: string }> = ({ x, y, r = 170, sec, p = 1, label = "3 S", color = colors.gold }) => {
  const a = (sec / 3) * 360 * 0.5; // a 6-second dial
  return (
    <g transform={`translate(${x} ${y})`} opacity={p}>
      <rect x={-24} y={-r - 50} width={48} height={34} rx={6} fill={INKC} />
      <circle r={r} fill="#0c1326" stroke={INKC} strokeWidth={10} />
      <path d={`M 0 0 L 0 ${-r + 16} A ${r - 16} ${r - 16} 0 ${a > 180 ? 1 : 0} 1 ${Math.sin((a * Math.PI) / 180) * (r - 16)} ${-Math.cos((a * Math.PI) / 180) * (r - 16)} Z`} fill={color} opacity={0.45} />
      {Array.from({ length: 12 }, (_, i) => (
        <line key={i} x1={0} y1={-r + 12} x2={0} y2={-r + 34} stroke={INKC} strokeWidth={5} transform={`rotate(${i * 30})`} />
      ))}
      <line x1={0} y1={0} x2={Math.sin((a * Math.PI) / 180) * (r - 30)} y2={-Math.cos((a * Math.PI) / 180) * (r - 30)} stroke={color} strokeWidth={10} strokeLinecap="round" />
      <circle r={14} fill={color} />
      <text x={0} y={r + 76} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={60} fill={color}>
        {label}
      </text>
    </g>
  );
};

/** A paper document with a title, filler lines, optional highlighted line and stamp text. */
export const Paper: React.FC<{
  x: number;
  y: number;
  w?: number;
  h?: number;
  title: string;
  sub?: string;
  lines?: number;
  hi?: { row: number; text: string; color?: string; p?: number }[];
  rot?: number;
  p?: number;
  stamp?: { text: string; p: number; color?: string };
  children?: React.ReactNode;
}> = ({ x, y, w = 520, h = 680, title, sub, lines = 10, hi = [], rot = 0, p = 1, stamp, children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, translate: "-50% -50%", rotate: `${rot}deg`, opacity: p, background: colors.parchment, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", padding: "34px 40px", boxSizing: "border-box", color: colors.ink, overflow: "hidden" }}>
    <div style={{ ...serif, fontSize: 40, lineHeight: 1.05, borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>{title}</div>
    {sub ? <div style={{ ...mono, fontSize: 20, letterSpacing: 2, marginTop: 8, opacity: 0.75 }}>{sub}</div> : null}
    <div style={{ marginTop: 20 }}>
      {Array.from({ length: lines }, (_, i) => {
        const h2 = hi.find((q) => q.row === i);
        return h2 ? (
          <div key={i} style={{ ...mono, fontSize: 24, padding: "4px 8px", margin: "6px -8px", background: `rgba(242,194,48,${0.75 * (h2.p ?? 1)})`, color: h2.color ?? colors.ink, letterSpacing: 1 }}>
            {h2.text}
          </div>
        ) : (
          <div key={i} style={{ height: 12, margin: "16px 0", background: "rgba(26,26,26,0.22)", width: `${70 + ((i * 37) % 28)}%` }} />
        );
      })}
    </div>
    {children}
    {stamp ? (
      <div style={{ position: "absolute", right: 30, bottom: 40, rotate: "-12deg", opacity: stamp.p, scale: String(1.5 - 0.5 * stamp.p), border: `6px solid ${stamp.color ?? colors.redBright}`, color: stamp.color ?? colors.redBright, padding: "6px 18px", ...mono, fontSize: 40, letterSpacing: 4 }}>{stamp.text}</div>
    ) : null}
  </div>
);

/** A price tag. */
export const PriceTag: React.FC<{ x: number; y: number; text: string; p?: number; rot?: number; s?: number; cross?: number }> = ({ x, y, text, p = 1, rot = -10, s = 1, cross = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={p}>
    <path d="M -110 -44 L 80 -44 L 120 0 L 80 44 L -110 44 Z" fill={colors.gold} stroke={OUTC} strokeWidth={5} strokeLinejoin="round" />
    <circle cx={84} cy={0} r={10} fill={OUTC} />
    <text x={-20} y={14} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={38} fill={OUTC}>
      {text}
    </text>
    <line x1={-120} y1={40} x2={120} y2={-40} stroke={colors.redBright} strokeWidth={10} opacity={cross} strokeLinecap="round" />
  </g>
);

/** A box with a label (system diagrams: MCAS, comparator...). */
export const Box: React.FC<{ x: number; y: number; w?: number; h?: number; text: string; color?: string; fill?: string; p?: number; size?: number; sub?: string }> = ({ x, y, w = 280, h = 120, text, color = INKC, fill = "#121a33", p = 1, size = 40, sub }) => (
  <g opacity={p}>
    <rect x={x - w / 2} y={y - h / 2} width={w} height={h} rx={12} fill={fill} stroke={color} strokeWidth={5} />
    <text x={x} y={y + (sub ? 0 : size * 0.36)} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={size} fill={color} letterSpacing={3}>
      {text}
    </text>
    {sub ? (
      <text x={x} y={y + 38} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={size * 0.55} fill={color} opacity={0.8} letterSpacing={2}>
        {sub}
      </text>
    ) : null}
  </g>
);

/** Arrow from a to b that draws with p. */
export const Arrow: React.FC<{ a: [number, number]; b: [number, number]; p?: number; color?: string; w?: number; head?: number; dash?: string }> = ({ a, b, p = 1, color = INKC, w = 6, head = 22, dash }) => {
  const x = a[0] + (b[0] - a[0]) * p;
  const y = a[1] + (b[1] - a[1]) * p;
  const ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
  if (p <= 0.001) return null;
  return (
    <g>
      <line x1={a[0]} y1={a[1]} x2={x - Math.cos(ang) * head * 0.6} y2={y - Math.sin(ang) * head * 0.6} stroke={color} strokeWidth={w} strokeDasharray={dash} strokeLinecap="round" />
      <path d={`M ${x} ${y} L ${x - Math.cos(ang - 0.45) * head} ${y - Math.sin(ang - 0.45) * head} L ${x - Math.cos(ang + 0.45) * head} ${y - Math.sin(ang + 0.45) * head} Z`} fill={color} />
    </g>
  );
};

/** A little chip (software) icon. */
export const Chip: React.FC<{ x: number; y: number; s?: number; p?: number; color?: string; text?: string }> = ({ x, y, s = 1, p = 1, color = colors.gold, text }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
    {[-45, -15, 15, 45].map((d) => (
      <g key={d}>
        <line x1={d} y1={-90} x2={d} y2={-70} stroke={color} strokeWidth={6} />
        <line x1={d} y1={70} x2={d} y2={90} stroke={color} strokeWidth={6} />
        <line x1={-90} y1={d} x2={-70} y2={d} stroke={color} strokeWidth={6} />
        <line x1={70} y1={d} x2={90} y2={d} stroke={color} strokeWidth={6} />
      </g>
    ))}
    <rect x={-70} y={-70} width={140} height={140} rx={12} fill="#121a33" stroke={color} strokeWidth={6} />
    {text ? (
      <text x={0} y={12} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill={color}>
        {text}
      </text>
    ) : null}
  </g>
);

/** A hand outline (for scale next to the vane): a simple mitten. */
export const HandOutline: React.FC<{ x: number; y: number; s?: number; p?: number; color?: string }> = ({ x, y, s = 1, p = 1, color = INKC }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
    <path
      d="M -60 120 L -70 10 C -72 -10 -50 -14 -46 4 L -40 40 L -40 -80 C -40 -100 -14 -100 -14 -80 L -12 20 L -10 -110 C -10 -130 16 -130 16 -110 L 16 20 L 22 -90 C 24 -110 48 -108 46 -88 L 42 30 L 52 -50 C 56 -70 78 -66 74 -46 L 64 60 C 60 100 40 130 0 130 Z"
      fill="none"
      stroke={color}
      strokeWidth={5}
      strokeDasharray="12 8"
      strokeLinejoin="round"
    />
  </g>
);

/** World map highlight sets for the grounding sequence. */
export const EUROPE = ["Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden", "United Kingdom", "Norway", "Iceland", "Switzerland"];

export { ramp, useEnter };
