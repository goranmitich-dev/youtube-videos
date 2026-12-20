import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import chart from "../../../public/millennium/chart-data.json";
import { ParchmentCard } from "../../grid/ui";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { Navy } from "../../soyuz11/shots/parts";
import { remindClicks } from "../remind";
import { colors, fonts } from "../theme";

/*
 * Millennium Tower 2D kit. Everything draws in 1920×1080 video pixels and is driven by
 * frame/progress props (0..1), so a shot animates it with ramp(f, a, b).
 * Rules: no names, logos or seals; any drawn lean is exaggerated and labeled; numbers from research.md.
 */

// ---- reused parts (import from here in the chapter files) ----
export { PostMortem, Timer, StatusPanel, Svg, Draw, DataTag } from "../../keybridge/shots/kb";
export { Doc, SourceTag, Gauge, VBar, Icon, Quote, BigQuote } from "../../airace/shots/parts";
export { ChapterOpen, Panel, Toggle, LineChart, Gavel } from "../../airace/shots/kit";
export { Stamp, Checklist, Calendar, Ticket } from "../../surfside/shots/cards";
export { Navy, Big, Mark, Struck } from "../../soyuz11/shots/parts";
export { StatBox, PinLabel } from "../../soyuz11/shots/kit";
export { DataBox, DateBox, Label } from "../../grid/ui";

export const INK = "#e9f1fb";
const OUT = "#14161c";
const PAPER = colors.parchment;
const MONO = "IBM Plex Mono";
const SERIF = "EB Garamond";
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const cl = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;

/** Approximate width of mono text in px. */
const tw = (s: string, size: number, ls = 3) => s.length * (size * 0.6 + ls);

/** Full-frame SVG layer with a translated/scaled group. */
const Layer: React.FC<{ x?: number; y?: number; s?: number; opacity?: number; children: React.ReactNode }> = ({ x = 0, y = 0, s = 1, opacity = 1, children }) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, overflow: "visible", opacity }}>
    <g transform={`translate(${x} ${y}) scale(${s})`}>{children}</g>
  </svg>
);

/** SVG text (mono by default). */
export const Tx: React.FC<{ x: number; y: number; children: React.ReactNode; size?: number; color?: string; anchor?: "start" | "middle" | "end"; opacity?: number; weight?: number; serif?: boolean; ls?: number; italic?: boolean }> = ({
  x,
  y,
  children,
  size = 28,
  color = INK,
  anchor = "middle",
  opacity = 1,
  weight = 600,
  serif,
  ls,
  italic,
}) => (
  <text x={x} y={y} fontFamily={serif ? SERIF : MONO} fontWeight={weight} fontSize={size} fill={color} textAnchor={anchor} letterSpacing={ls ?? (serif ? 1 : 3)} opacity={opacity} fontStyle={italic ? "italic" : undefined}>
    {children}
  </text>
);

/** Black label box in SVG, centered on (x, y). */
export const BoxTag: React.FC<{ x: number; y: number; text: string; sub?: string; size?: number; color?: string; border?: string; p?: number; bg?: string }> = ({ x, y, text, sub, size = 30, color = INK, border = "rgba(255,255,255,0.35)", p = 1, bg = "rgba(0,0,0,0.82)" }) => {
  const w = Math.max(tw(text, size), sub ? tw(sub, size * 0.72, 2) : 0) + 40;
  const h = size * 1.5 + (sub ? size * 0.95 : 0);
  return (
    <g opacity={cl(p * 1.5)} transform={`translate(${x} ${y}) scale(${0.9 + 0.1 * cl(p)})`}>
      <rect x={-w / 2} y={-h / 2} width={w} height={h} fill={bg} stroke={border} strokeWidth={2.5} />
      <Tx x={0} y={-h / 2 + size * 1.12} size={size} color={color}>
        {text}
      </Tx>
      {sub ? (
        <Tx x={0} y={h / 2 - size * 0.45} size={size * 0.72} color={INK} opacity={0.9} ls={2}>
          {sub}
        </Tx>
      ) : null}
    </g>
  );
};

/** Arrow from (x1,y1) to (x2,y2), drawn on with p. */
export const ArrowLine: React.FC<{ x1: number; y1: number; x2: number; y2: number; p?: number; color?: string; w?: number; head?: number; dash?: string }> = ({ x1, y1, x2, y2, p = 1, color = INK, w = 6, head = 22, dash }) => {
  if (p <= 0) return null;
  const ex = lerp(x1, x2, p);
  const ey = lerp(y1, y2, p);
  const a = Math.atan2(ey - y1, ex - x1);
  const hx = (d: number) => ex - head * Math.cos(a + d);
  const hy = (d: number) => ey - head * Math.sin(a + d);
  return (
    <g>
      <line x1={x1} y1={y1} x2={ex - Math.cos(a) * head * 0.5} y2={ey - Math.sin(a) * head * 0.5} stroke={color} strokeWidth={w} strokeLinecap="round" strokeDasharray={dash} />
      <path d={`M ${ex} ${ey} L ${hx(0.45)} ${hy(0.45)} L ${hx(-0.45)} ${hy(-0.45)} Z`} fill={color} />
    </g>
  );
};

const Check: React.FC<{ x: number; y: number; s?: number; p: number; color?: string }> = ({ x, y, s = 1, p, color = colors.ok }) =>
  p <= 0 ? null : (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={cl(p * 3)}>
      <circle r={44} fill="rgba(0,0,0,0.6)" stroke={color} strokeWidth={6} />
      <path d="M -22 2 L -6 18 L 24 -16" fill="none" stroke={color} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cl(p * 1.4)} />
    </g>
  );

const Cross: React.FC<{ x: number; y: number; s?: number; p: number; color?: string }> = ({ x, y, s = 1, p, color = colors.bad }) =>
  p <= 0 ? null : (
    <g transform={`translate(${x} ${y}) scale(${s})`} strokeLinecap="round" stroke={color} strokeWidth={10} opacity={cl(p * 3)}>
      <line x1={-20} y1={-20} x2={lerp(-20, 20, cl(p * 2))} y2={lerp(-20, 20, cl(p * 2))} />
      {p > 0.5 ? <line x1={20} y1={-20} x2={lerp(20, -20, cl(p * 2 - 1))} y2={lerp(-20, 20, cl(p * 2 - 1))} /> : null}
    </g>
  );

/** "TILT EXAGGERATED" tag (HTML), for every drawing or 3D shot that shows the lean. */
export const TiltTag: React.FC<{ x?: number; y?: number; p?: number }> = ({ x = 1840, y = 80, p = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-100% 0", opacity: p, ...mono, fontSize: 26, letterSpacing: 4, color: colors.gold, background: "rgba(0,0,0,0.7)", border: `2px solid ${colors.gold}`, padding: "6px 16px", whiteSpace: "nowrap" }}>TILT EXAGGERATED</div>
);

// =====================================================================
// Time charts (settlement, roof lean)
// =====================================================================

type Pt = [number, number];
const S_AVG = chart.settlement_avg_in as Pt[];
const LEAN_W = chart.roof_lean_west_in as Pt[];
const LEAN_N = chart.roof_lean_north_in as Pt[];

/** Linear interpolation in a [year, value] series (held flat outside it). */
export const valueAt = (pts: Pt[], yr: number) => {
  if (yr <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) {
    if (yr <= pts[i][0]) {
      const [a, va] = pts[i - 1];
      const [b, vb] = pts[i];
      return va + ((vb - va) * (yr - a)) / (b - a);
    }
  }
  return pts[pts.length - 1][1];
};
/** Total roof lean (in) = hypot(west, north), sampled every 0.1 yr from 2009.5. */
const LEAN_T: Pt[] = (() => {
  const out: Pt[] = [];
  for (let y = 2009.5; y <= 2026.551; y += 0.1) out.push([Math.round(y * 100) / 100, Math.hypot(valueAt(LEAN_W, y), valueAt(LEAN_N, y))]);
  return out;
})();
export const SERIES = { settlement: S_AVG, leanWest: LEAN_W, leanNorth: LEAN_N, leanTotal: LEAN_T, milestones: chart.milestones };

export type ChartTag = { year: number; text: string; sub?: string; p: number; value?: number; dx?: number; dy?: number; color?: string };
export type ChartMarker = { year: number; label: string; p: number; color?: string };
export type ChartRing = { year: number; value?: number; p: number; text?: string; color?: string; dx?: number; dy?: number };
export type ChartBracket = { from: number; to: number; text: string; p: number; color?: string; value?: number };
export type ChartSeries = { pts: Pt[]; color: string; width?: number; label?: string; p?: number; until?: number; dashed?: boolean };

/**
 * Generic time chart: years on x, inches on y (down = true puts 0 at the top, so settlement reads as sinking).
 * `until` cuts the first series (and any without their own `until`) at that year; a dot marks its head.
 */
export const TimeChart: React.FC<{
  series: ChartSeries[];
  until?: number;
  x?: number;
  y?: number;
  w?: number;
  h?: number;
  x0?: number;
  x1?: number;
  yMax: number;
  yTicks: number[];
  down?: boolean;
  title: string;
  note?: string;
  p?: number;
  tags?: ChartTag[];
  markers?: ChartMarker[];
  rings?: ChartRing[];
  brackets?: ChartBracket[];
  highlight?: { from: number; to: number; p: number; color?: string };
  projection?: { from: number; rate: number; p: number; color?: string; text?: string };
  check?: number;
  checkAt?: [number, number];
  head?: boolean;
  shade?: { from: number; to: number; p: number; color?: string; text?: string };
}> = ({ series, until = 3000, x = 960, y = 470, w = 1500, h = 700, x0 = 2006, x1 = 2027, yMax, yTicks, down, title, note, p = 1, tags = [], markers = [], rings = [], brackets = [], highlight, projection, check = 0, checkAt, head = true, shade }) => {
  const L = x - w / 2 + 130;
  const R = x + w / 2 - 50;
  const T = y - h / 2 + 90;
  const B = y + h / 2 - 100;
  const px = (yr: number) => L + ((yr - x0) / (x1 - x0)) * (R - L);
  const py = (v: number) => (down ? T + (v / yMax) * (B - T) : B - (v / yMax) * (B - T));
  const path = (pts: Pt[], u: number, from = -Infinity) => {
    const sel = pts.filter(([yr]) => yr <= u && yr >= from);
    if (from > pts[0][0]) sel.unshift([from, valueAt(pts, from)]);
    if (u > pts[0][0] && u < pts[pts.length - 1][0]) sel.push([u, valueAt(pts, u)]);
    return sel.map(([yr, v], i) => `${i ? "L" : "M"} ${px(yr).toFixed(1)} ${py(v).toFixed(1)}`).join(" ");
  };
  const main = series[0];
  const mu = Math.min(until, main.until ?? 3000);
  const ptOf = (yr: number, v?: number): [number, number] => [px(yr), py(v ?? valueAt(main.pts, yr))];
  const years: number[] = [];
  for (let yr = Math.ceil(x0); yr <= x1; yr++) years.push(yr);
  return (
    <Layer opacity={p}>
      <rect x={x - w / 2} y={y - h / 2} width={w} height={h} fill="rgba(5,9,22,0.82)" stroke="rgba(233,241,251,0.3)" strokeWidth={2.5} />
      <Tx x={x - w / 2 + 40} y={y - h / 2 + 56} size={34} anchor="start" color={colors.gold}>
        {title}
      </Tx>
      {shade && shade.p > 0 ? (
        <g opacity={shade.p}>
          <rect x={px(shade.from)} y={T} width={px(shade.to) - px(shade.from)} height={B - T} fill={shade.color ?? "rgba(212,162,58,0.16)"} />
          {shade.text ? (
            <Tx x={(px(shade.from) + px(shade.to)) / 2} y={B - 20} size={24} color={shade.color ? INK : colors.gold}>
              {shade.text}
            </Tx>
          ) : null}
        </g>
      ) : null}
      {/* grid + axes */}
      {yTicks.map((v) => (
        <g key={v}>
          <line x1={L} x2={R} y1={py(v)} y2={py(v)} stroke="rgba(233,241,251,0.12)" strokeWidth={2} />
          <Tx x={L - 18} y={py(v) + 9} size={26} anchor="end" opacity={0.85}>
            {`${v} IN`}
          </Tx>
        </g>
      ))}
      {years.map((yr) => (
        <g key={yr}>
          <line x1={px(yr)} x2={px(yr)} y1={B} y2={B + ((yr - 2006) % 4 === 0 ? 16 : 8)} stroke="rgba(233,241,251,0.5)" strokeWidth={2} />
          {(yr - 2006) % 4 === 0 ? (
            <Tx x={px(yr)} y={B + 48} size={26} opacity={0.85}>
              {yr}
            </Tx>
          ) : null}
        </g>
      ))}
      <line x1={L} x2={R} y1={B} y2={B} stroke="rgba(233,241,251,0.6)" strokeWidth={2.5} />
      <line x1={L} x2={L} y1={T} y2={B} stroke="rgba(233,241,251,0.6)" strokeWidth={2.5} />
      {note ? (
        <Tx x={R} y={y + h / 2 - 22} size={22} anchor="end" opacity={0.75} ls={2}>
          {note}
        </Tx>
      ) : null}
      {/* markers */}
      {markers.map((m, i) => {
        const c = m.color ?? colors.orange;
        const mx = px(m.year);
        return (
          <g key={i} opacity={cl(m.p * 2)}>
            <line x1={mx} x2={mx} y1={T} y2={lerp(T, B, cl(m.p))} stroke={c} strokeWidth={4} strokeDasharray="14 10" />
            <BoxTag x={mx} y={T - 4} text={m.label} size={24} color={c} border={c} p={m.p} />
          </g>
        );
      })}
      {/* series */}
      {series.map((s, i) => {
        const u = Math.min(until, s.until ?? 3000);
        if ((s.p ?? 1) <= 0) return null;
        return <path key={i} d={path(s.pts, u)} fill="none" stroke={s.color} strokeWidth={s.width ?? 7} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={s.dashed ? "16 12" : undefined} opacity={s.p ?? 1} />;
      })}
      {series.slice(1).map((s, i) =>
        s.label && (s.p ?? 1) > 0 ? (
          <Tx key={i} x={px(Math.min(until, s.until ?? s.pts[s.pts.length - 1][0])) - 6} y={py(valueAt(s.pts, Math.min(until, s.until ?? 3000))) + 36} size={24} anchor="end" color={s.color} opacity={s.p ?? 1}>
            {s.label}
          </Tx>
        ) : null,
      )}
      {highlight && highlight.p > 0 ? <path d={path(main.pts, Math.min(mu, lerp(highlight.from, highlight.to, highlight.p)), highlight.from)} fill="none" stroke={highlight.color ?? colors.bad} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" /> : null}
      {projection && projection.p > 0
        ? (() => {
            const v0 = valueAt(main.pts, projection.from);
            const span = ((down ? yMax * 1.35 : yMax * 1.25) - v0) / projection.rate;
            const yr = projection.from + span * projection.p;
            const [ax, ay] = ptOf(projection.from, v0);
            const [bx, by] = [px(yr), py(v0 + projection.rate * span * projection.p)];
            const c = projection.color ?? colors.bad;
            return (
              <g>
                <ArrowLine x1={ax} y1={ay} x2={bx} y2={by} color={c} w={7} dash="18 12" head={30} />
                {projection.text ? <BoxTag x={bx - tw(projection.text, 26) / 2 - 40} y={by + 60} text={projection.text} size={26} color={c} border={c} p={cl(projection.p * 2 - 0.6)} /> : null}
              </g>
            );
          })()
        : null}
      {head && mu > main.pts[0][0] ? (
        <g>
          <circle cx={ptOf(Math.min(mu, main.pts[main.pts.length - 1][0]))[0]} cy={ptOf(Math.min(mu, main.pts[main.pts.length - 1][0]))[1]} r={20} fill={main.color} opacity={0.3} />
          <circle cx={ptOf(Math.min(mu, main.pts[main.pts.length - 1][0]))[0]} cy={ptOf(Math.min(mu, main.pts[main.pts.length - 1][0]))[1]} r={10} fill={main.color} stroke={OUT} strokeWidth={3} />
        </g>
      ) : null}
      {/* rings */}
      {rings.map((r, i) => {
        const [cx, cy] = ptOf(r.year, r.value);
        const c = r.color ?? colors.bad;
        return (
          <g key={i}>
            <ellipse cx={cx} cy={cy} rx={54} ry={42} fill="none" stroke={c} strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cl(r.p)} transform={`rotate(-12 ${cx} ${cy})`} />
            {r.text ? (
              <BoxTag x={Math.min(R - tw(r.text, 28) / 2 - 20, Math.max(L + tw(r.text, 28) / 2 + 30, cx + (r.dx ?? 60) + tw(r.text, 28) / 2))} y={cy + (r.dy ?? 110)} text={r.text} size={28} color={c} border={c} p={cl(r.p * 2 - 0.8)} />
            ) : null}
          </g>
        );
      })}
      {/* brackets */}
      {brackets.map((b, i) => {
        const c = b.color ?? colors.gold;
        const by = b.value !== undefined ? py(b.value) : T + 40;
        const a = px(b.from);
        const e = lerp(a, px(b.to), cl(b.p));
        return (
          <g key={i} opacity={cl(b.p * 3)}>
            <path d={`M ${a} ${by + 18} L ${a} ${by} L ${e} ${by} L ${e} ${by + 18}`} fill="none" stroke={c} strokeWidth={5} />
            <BoxTag x={(a + px(b.to)) / 2} y={by - 34} text={b.text} size={26} color={c} border={c} p={cl(b.p * 2 - 0.8)} />
          </g>
        );
      })}
      {/* tags */}
      {tags.map((t, i) => {
        const [ax, ay] = ptOf(t.year, t.value);
        const dx = t.dx ?? 60;
        const dy = t.dy ?? (down ? -100 : -90);
        const c = t.color ?? colors.gold;
        const bw = Math.max(tw(t.text, 30), t.sub ? tw(t.sub, 21.6, 2) : 0) + 40;
        const bx = Math.min(R - bw / 2, Math.max(L + bw / 2 + 10, ax + dx + (dx >= 0 ? 1 : -1) * (bw / 2 - 10)));
        return (
          <g key={i} opacity={cl(t.p * 2)}>
            <line x1={ax} y1={ay} x2={ax + dx * cl(t.p)} y2={ay + dy * cl(t.p)} stroke={c} strokeWidth={3} />
            <circle cx={ax} cy={ay} r={11} fill={c} stroke={OUT} strokeWidth={3} />
            <BoxTag x={bx} y={ay + dy} text={t.text} sub={t.sub} size={30} color={c} border={c} p={t.p} />
          </g>
        );
      })}
      <Check x={checkAt ? checkAt[0] : R - 330} y={checkAt ? checkAt[1] : T + 150} s={1.2} p={check} />
    </Layer>
  );
};

/**
 * Settlement chart (redrawn from chart-data.json; the line is the planar average, 0 at the 2006 start,
 * drawn downward). Put the script's numbers in `tags` (9 IN, ~10 IN, 16 IN) with `value` set where they should sit.
 * `p` reveals 2006.6 → 2026.55 (or pass `until` as a year).
 */
export const SettlementChart: React.FC<Omit<React.ComponentProps<typeof TimeChart>, "series" | "yMax" | "yTicks" | "title"> & { reveal?: number; title?: string }> = ({ reveal = 1, until, title = "SETTLEMENT (INCHES)", note = "REDRAWN FROM CITY MONITORING DATA (APPROXIMATE) · LINE = AVERAGE", ...rest }) => (
  <TimeChart
    series={[{ pts: S_AVG, color: colors.redBright, width: 8 }]}
    until={until ?? lerp(S_AVG[0][0], S_AVG[S_AVG.length - 1][0], reveal)}
    yMax={22}
    yTicks={[0, 5, 10, 15, 20]}
    down
    title={title}
    note={note}
    {...rest}
  />
);

/** Roof-lean chart: total lean at the roof (hypot of west and north), optional west/north parts (parts = 0..1). */
export const RoofLeanChart: React.FC<Omit<React.ComponentProps<typeof TimeChart>, "series" | "yMax" | "yTicks" | "title"> & { reveal?: number; parts?: number; title?: string }> = ({ reveal = 1, until, parts = 0, title = "ROOF LEAN (INCHES, TOTAL)", note = "REDRAWN FROM CITY MONITORING DATA (APPROXIMATE)", ...rest }) => (
  <TimeChart
    series={[
      { pts: LEAN_T, color: colors.gold, width: 8 },
      { pts: LEAN_W, color: "#7fb6e0", width: 4, label: "WEST", p: parts, dashed: true },
      { pts: LEAN_N, color: "#9ad49a", width: 4, label: "NORTH", p: parts, dashed: true },
    ]}
    until={until ?? lerp(2009.5, 2026.55, reveal)}
    yMax={35}
    yTicks={[0, 10, 20, 30]}
    title={title}
    note={note}
    {...rest}
  />
);

/** Horizontal roof-lean bar: total inches, with the repair's share in orange and an optional recovery (green). */
export const LeanBar: React.FC<{ total?: number; repair?: number; back?: number; p?: number; repairP?: number; backP?: number; x?: number; y?: number; k?: number; title?: string }> = ({
  total = 30,
  repair = 7,
  back = 2,
  p = 1,
  repairP = 0,
  backP = 0,
  x = 960,
  y = 430,
  k = 42,
  title = "ROOF LEAN AT THE WORST (INCHES)",
}) => {
  const W = total * k;
  const x0 = x - W / 2;
  const fill = W * cl(p);
  const rx = x0 + (total - repair) * k;
  return (
    <Layer>
      <Tx x={x0} y={y - 110} size={34} anchor="start" color={colors.gold}>
        {title}
      </Tx>
      <rect x={x0} y={y - 50} width={W} height={100} fill="rgba(0,0,0,0.55)" stroke="rgba(233,241,251,0.4)" strokeWidth={3} />
      <rect x={x0} y={y - 50} width={Math.min(fill, (total - repair) * k)} height={100} fill={colors.gold} />
      {fill > (total - repair) * k ? <rect x={rx} y={y - 50} width={fill - (total - repair) * k} height={100} fill={lerp(0, 1, repairP) > 0.5 ? colors.orange : colors.gold} /> : null}
      {repairP > 0 ? (
        <g opacity={repairP}>
          <rect x={rx} y={y - 50} width={repair * k} height={100} fill={colors.orange} stroke={OUT} strokeWidth={3} />
          <path d={`M ${rx} ${y + 112} L ${rx} ${y + 128} L ${rx + repair * k} ${y + 128} L ${rx + repair * k} ${y + 112}`} fill="none" stroke={colors.orange} strokeWidth={5} />
          <BoxTag x={Math.min(x0 + W - 230, rx + (repair * k) / 2)} y={y + 186} text={`${repair} IN: FROM THE REPAIR`} size={30} color={colors.orange} border={colors.orange} p={repairP} />
        </g>
      ) : null}
      {backP > 0 ? (
        <g opacity={backP}>
          <rect x={x0 + (total - back) * k} y={y - 50} width={back * k} height={100} fill="rgba(60,207,110,0.85)" stroke={OUT} strokeWidth={3} />
          <BoxTag x={x0 + (total - back / 2) * k} y={y - 92} text={`BACK ~${back} IN`} size={28} color={colors.ok} border={colors.ok} p={backP} />
        </g>
      ) : null}
      {Array.from({ length: Math.floor(total / 5) + 1 }, (_, i) => (
        <g key={i}>
          <line x1={x0 + i * 5 * k} x2={x0 + i * 5 * k} y1={y + 50} y2={y + 64} stroke={INK} strokeWidth={2} />
          <Tx x={x0 + i * 5 * k} y={y + 96} size={24} opacity={0.8}>
            {i * 5}
          </Tx>
        </g>
      ))}
    </Layer>
  );
};

// =====================================================================
// Ground
// =====================================================================

export const LAYERS = [
  { name: "FILL", depth: "0–~20 FT", top: 0, bot: 20, color: colors.fill },
  { name: "BAY MUD", depth: "~20–40 FT", top: 20, bot: 40, color: colors.bayMud },
  { name: "DENSE SAND", depth: "40–90 FT", top: 40, bot: 90, color: colors.sand },
  { name: "OLD CLAY", depth: "90–220 FT", top: 90, bot: 220, color: colors.clay },
  { name: "BEDROCK", depth: "~220 FT", top: 220, bot: 260, color: colors.rock },
];

const rnd = (i: number) => {
  const s = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};

/** Texture marks for a soil layer inside a rectangle. */
const Texture: React.FC<{ i: number; x: number; y: number; w: number; h: number }> = ({ i, x, y, w, h }) => {
  const n = Math.round((w * h) / 2600);
  const items = Array.from({ length: n }, (_, k) => [x + rnd(i * 1000 + k) * w, y + rnd(i * 1000 + k + 500) * h] as const);
  if (i === 0) return <g>{items.map(([a, b], k) => <rect key={k} x={a} y={b} width={6 + rnd(k) * 10} height={4 + rnd(k + 3) * 6} fill="#5c4f3d" opacity={0.7} transform={`rotate(${rnd(k + 9) * 90} ${a} ${b})`} />)}</g>;
  if (i === 1) return <g>{items.filter((_, k) => k % 3 === 0).map(([a, b], k) => <path key={k} d={`M ${a} ${b} q 8 -6 16 0 t 16 0`} fill="none" stroke="#2f3a2c" strokeWidth={2.5} opacity={0.8} />)}</g>;
  if (i === 2) return <g>{items.map(([a, b], k) => <circle key={k} cx={a} cy={b} r={2.5} fill="#9c8450" opacity={0.8} />)}</g>;
  if (i === 3)
    return (
      <g>
        {items.filter((_, k) => k % 2 === 0).map(([a, b], k) => (
          <line key={k} x1={a} y1={b} x2={Math.min(x + w, a + 30)} y2={b} stroke="#6b5444" strokeWidth={3} opacity={0.7} />
        ))}
      </g>
    );
  return <g>{items.filter((_, k) => k % 4 === 0).map(([a, b], k) => <path key={k} d={`M ${a} ${b} l 14 10 l -6 14 l 12 8`} fill="none" stroke="#3f3f45" strokeWidth={3} />)}</g>;
};

/**
 * 2D soil column under the tower, true to scale in depth (k px per foot).
 * show[i] reveals layer i (fill, bay mud, sand, clay, rock); clayHi outlines the clay in red;
 * tower and piles (0..1) add a small tower and its ~80-ft piles ending in the sand.
 */
export const SoilColumn: React.FC<{ show?: number[]; clayHi?: number; x?: number; y?: number; w?: number; k?: number; tower?: number; piles?: number; labels?: boolean; frame?: number; villain?: number }> = ({
  show = [1, 1, 1, 1, 1],
  clayHi = 0,
  x = 760,
  y = 170,
  w = 560,
  k = 2.9,
  tower = 0,
  piles = 0,
  labels = true,
  frame = 0,
  villain = 0,
}) => {
  const x0 = x - w / 2;
  const pulse = 0.75 + 0.25 * Math.sin(frame * 0.18);
  return (
    <Layer>
      <defs>
        <clipPath id="soilcol">
          <rect x={x0} y={y} width={w} height={260 * k} />
        </clipPath>
      </defs>
      <rect x={x0} y={y} width={w} height={260 * k} fill="rgba(0,0,0,0.45)" stroke="rgba(233,241,251,0.25)" strokeWidth={2} />
      <g clipPath="url(#soilcol)">
        {LAYERS.map((l, i) => {
          const s = show[i] ?? 0;
          if (s <= 0) return null;
          const ly = y + l.top * k;
          const lh = (l.bot - l.top) * k;
          return (
            <g key={i} opacity={cl(s * 1.5)}>
              <rect x={x0} y={ly} width={w * cl(s)} height={lh} fill={l.color} />
              <g opacity={cl(s * 2 - 1)}>
                <Texture i={i} x={x0} y={ly} w={w} h={lh} />
              </g>
              <line x1={x0} x2={x0 + w} y1={ly} y2={ly} stroke={OUT} strokeWidth={3} />
            </g>
          );
        })}
      </g>
      {/* ruler */}
      <line x1={x0 - 30} x2={x0 - 30} y1={y} y2={y + 260 * k} stroke={INK} strokeWidth={3} />
      {[0, 20, 40, 90, 220].map((d) => (
        <g key={d}>
          <line x1={x0 - 44} x2={x0 - 30} y1={y + d * k} y2={y + d * k} stroke={INK} strokeWidth={3} />
          <Tx x={x0 - 54} y={y + d * k + 9} size={26} anchor="end">
            {`${d} FT`}
          </Tx>
        </g>
      ))}
      {labels
        ? LAYERS.map((l, i) => {
            const s = show[i] ?? 0;
            const ly = y + ((l.top + Math.min(l.bot, 245)) / 2) * k;
            return (
              <g key={i} opacity={cl(s * 2 - 0.6)}>
                <line x1={x0 + w} x2={x0 + w + 40} y1={ly} y2={ly} stroke={INK} strokeWidth={2.5} />
                <Tx x={x0 + w + 54} y={ly + 11} size={32} anchor="start" color={i === 3 && clayHi > 0.5 ? "#ff8a7a" : INK}>
                  {l.name}
                  <tspan fontSize={24} fill={INK} opacity={0.8}>{`  ${l.depth}`}</tspan>
                </Tx>
              </g>
            );
          })
        : null}
      {clayHi > 0 ? (
        <rect x={x0 - 6} y={y + 90 * k - 6} width={w + 12} height={130 * k + 12} fill="rgba(192,57,43,0.12)" stroke={colors.bad} strokeWidth={8} opacity={cl(clayHi) * pulse} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cl(clayHi * 1.3)} />
      ) : null}
      {villain > 0 ? <BoxTag x={x0 + w / 2} y={y + 155 * k} text="THE VILLAIN" size={44} color="#ff8a7a" border={colors.bad} p={villain} /> : null}
      {tower > 0 ? (
        <g opacity={cl(tower * 2)}>
          <rect x={x - 90} y={y - 10 * k} width={180} height={10 * k} fill={colors.concrete} stroke={OUT} strokeWidth={3} />
          <path d={`M ${x - 80} ${y - 10 * k} L ${x - 80} ${y - 10 * k - 160 * tower} L ${x - 50} ${y - 10 * k - 190 * tower} L ${x + 50} ${y - 10 * k - 190 * tower} L ${x + 80} ${y - 10 * k - 160 * tower} L ${x + 80} ${y - 10 * k} Z`} fill={colors.glass} stroke={OUT} strokeWidth={3} />
        </g>
      ) : null}
      {piles > 0
        ? Array.from({ length: 9 }, (_, i) => {
            const px = x - 64 + i * 16;
            return <line key={i} x1={px} x2={px} y1={y} y2={y + 80 * k * cl(piles)} stroke={colors.pile} strokeWidth={7} />;
          })
        : null}
      {piles > 0.9 ? <BoxTag x={x + 200} y={y + 52 * k} text="~80-FT PILES" size={22} p={cl((piles - 0.9) * 10)} /> : null}
    </Layer>
  );
};

/**
 * Microscope view of clay: flat plates with water between.
 * press (0..1) brings down a weight arrow; squeeze (0..1) pushes water out sideways and thins the stack;
 * clock (0..1) shows a small clock whose hand sweeps (omit for none).
 */
export const ClayParticles: React.FC<{ press?: number; squeeze?: number; clock?: number; x?: number; y?: number; r?: number; frame?: number; p?: number; labels?: boolean }> = ({ press = 0, squeeze = 0, clock, x = 960, y = 470, r = 330, frame = 0, p = 1, labels = true }) => {
  const rows = 7;
  const gap = lerp(60, 30, squeeze);
  const bottom = y + 190;
  const top = bottom - rows * gap;
  const left = x - 240;
  const wid = 480;
  return (
    <Layer opacity={p}>
      <defs>
        <clipPath id="scope">
          <circle cx={x} cy={y} r={r} />
        </clipPath>
      </defs>
      <circle cx={x} cy={y} r={r + 16} fill="#1b2235" stroke="#56607a" strokeWidth={10} />
      <g clipPath="url(#scope)">
        <rect x={x - r} y={y - r} width={2 * r} height={2 * r} fill="#e7e1d3" />
        {/* water between plates */}
        <rect x={left} y={top} width={wid} height={bottom - top} fill={colors.water} opacity={lerp(0.75, 0.35, squeeze)} />
        {Array.from({ length: rows }, (_, i) => {
          const ry = bottom - (i + 0.5) * gap;
          return Array.from({ length: 4 }, (_, j) => {
            const k = i * 4 + j;
            const len = 100 + rnd(k) * 40;
            const px = left + j * 122 + rnd(k + 40) * 20 + (i % 2) * 30 - 10;
            const rot = (rnd(k + 80) - 0.5) * lerp(14, 4, squeeze);
            return <rect key={k} x={px} y={ry - 7} width={Math.min(len, left + wid - px)} height={14} rx={6} fill={colors.clay} stroke={OUT} strokeWidth={2.5} transform={`rotate(${rot} ${px + len / 2} ${ry})`} />;
          });
        })}
        {/* droplets leaving sideways */}
        {Array.from({ length: rows * 2 }, (_, i) => {
          const row = Math.floor(i / 2);
          const dir = i % 2 ? 1 : -1;
          const t = cl(squeeze * 1.8 - rnd(i + 7) * 0.8);
          if (t <= 0) return null;
          const dy = bottom - row * gap - gap;
          const dx = dir > 0 ? left + wid - 20 + t * 220 : left + 20 - t * 220;
          return <path key={i} d={`M ${dx} ${dy - 14} q 12 16 0 24 q -12 -8 0 -24 Z`} fill={colors.water} stroke="#1f4057" strokeWidth={2} opacity={1 - t * 0.6} transform={`rotate(${dir * 90} ${dx} ${dy})`} />;
        })}
      </g>
      {/* weight and arrow */}
      {press > 0 ? (
        <g opacity={cl(press * 2)}>
          <rect x={left + 40} y={top - 22 - lerp(120, 0, cl(press))} width={wid - 80} height={22} fill="#5a6378" stroke={OUT} strokeWidth={3} />
          <ArrowLine x1={x} y1={top - 230 - lerp(120, 0, cl(press))} x2={x} y2={top - 30 - lerp(120, 0, cl(press))} color={colors.gold} w={16} head={44} />
        </g>
      ) : null}
      {labels ? (
        <g>
          <Tx x={x - r - 40} y={top + 20} size={28} anchor="end" color={colors.clay} opacity={1}>
            <tspan fill="#d8b49a">CLAY PLATES</tspan>
          </Tx>
          <line x1={x - r - 30} x2={left + 30} y1={top + 10} y2={bottom - gap * 5.5} stroke="#d8b49a" strokeWidth={2.5} />
          <Tx x={x + r + 40} y={bottom - 10} size={28} anchor="start" color="#8cc4e6">
            WATER
          </Tx>
          <line x1={x + r + 30} x2={left + wid - 40} y1={bottom - 20} y2={bottom - gap * 1.0} stroke="#8cc4e6" strokeWidth={2.5} />
        </g>
      ) : null}
      {clock !== undefined ? <ClockGlyph x={x + r + 160} y={y - r + 80} r={70} t={clock} /> : null}
      {frame < 0 ? null : null}
    </Layer>
  );
};

/** Small analog clock (SVG group). t 0..1 = hand turns (one turn per 0.25 of t). */
const ClockGlyph: React.FC<{ x: number; y: number; r?: number; t: number }> = ({ x, y, r = 70, t }) => {
  const a = t * 4 * 2 * Math.PI - Math.PI / 2;
  const b = t * 0.33 * 2 * Math.PI - Math.PI / 2;
  return (
    <g>
      <circle cx={x} cy={y} r={r} fill={colors.white} stroke={OUT} strokeWidth={6} />
      {Array.from({ length: 12 }, (_, i) => {
        const q = (i / 12) * 2 * Math.PI;
        return <line key={i} x1={x + Math.cos(q) * r * 0.78} y1={y + Math.sin(q) * r * 0.78} x2={x + Math.cos(q) * r * 0.9} y2={y + Math.sin(q) * r * 0.9} stroke={OUT} strokeWidth={4} />;
      })}
      <line x1={x} y1={y} x2={x + Math.cos(b) * r * 0.45} y2={y + Math.sin(b) * r * 0.45} stroke={OUT} strokeWidth={7} strokeLinecap="round" />
      <line x1={x} y1={y} x2={x + Math.cos(a) * r * 0.72} y2={y + Math.sin(a) * r * 0.72} stroke={colors.redBright} strokeWidth={5} strokeLinecap="round" />
      <circle cx={x} cy={y} r={6} fill={OUT} />
    </g>
  );
};

/** Analog clock as its own layer. */
export const ClockDial: React.FC<{ x: number; y: number; r?: number; t: number; p?: number }> = ({ x, y, r = 80, t, p = 1 }) => (
  <Layer opacity={p}>
    <ClockGlyph x={x} y={y} r={r} t={t} />
  </Layer>
);

/** A kitchen sponge under a book, flattening with squash (0..1); a clock beside it (clock 0..1). */
export const Sponge: React.FC<{ squash?: number; clock?: number; x?: number; y?: number; p?: number; s?: number }> = ({ squash = 0, clock = 0, x = 760, y = 660, p = 1, s = 1.5 }) => {
  const h = lerp(150, 70, squash);
  const w = 440;
  const top = y - h;
  return (
    <Layer opacity={p}>
      <g transform={`translate(${x} ${y}) scale(${s}) translate(${-x} ${-y})`}>
      <rect x={x - w / 2 - 80} y={y} width={w + 160} height={16} fill="#3a4258" />
      {/* sponge */}
      <rect x={x - w / 2} y={top} width={w} height={h} rx={18} fill="#f2c94c" stroke={OUT} strokeWidth={4} />
      <rect x={x - w / 2} y={y - Math.min(h, 34)} width={w} height={Math.min(h, 34)} rx={10} fill="#3c9a5f" stroke={OUT} strokeWidth={4} />
      {Array.from({ length: 22 }, (_, i) => {
        const cx = x - w / 2 + 24 + rnd(i) * (w - 48);
        const cy = top + 14 + rnd(i + 30) * Math.max(4, h - 60);
        return <ellipse key={i} cx={cx} cy={cy} rx={lerp(9, 10, squash)} ry={lerp(7, 3, squash)} fill="#c99a22" />;
      })}
      {/* droplets */}
      {Array.from({ length: 6 }, (_, i) => {
        const t = cl(squash * 1.6 - i * 0.12);
        if (t <= 0) return null;
        const side = i % 2 ? 1 : -1;
        const dx = x + side * (w / 2 + 16 + t * 50);
        const dy = top + h * 0.4 + t * (h * 0.6) + i * 4;
        return <path key={i} d={`M ${dx} ${dy - 16} q 12 18 0 26 q -12 -8 0 -26 Z`} fill={colors.water} stroke="#1f4057" strokeWidth={2} opacity={1 - t * 0.4} />;
      })}
      {/* book */}
      <g transform={`translate(${x} ${top})`}>
        <rect x={-270} y={-70} width={540} height={70} rx={6} fill="#8b2e2e" stroke={OUT} strokeWidth={4} />
        <rect x={-256} y={-60} width={516} height={50} fill="#efe8d6" stroke={OUT} strokeWidth={2} />
        {[0, 1, 2, 3].map((i) => (
          <line key={i} x1={-250} x2={254} y1={-50 + i * 11} y2={-50 + i * 11} stroke="#b9ae92" strokeWidth={2} />
        ))}
        <rect x={-270} y={-82} width={540} height={18} rx={6} fill="#a33a3a" stroke={OUT} strokeWidth={4} />
      </g>
      <ClockGlyph x={x + w / 2 + 200} y={y - 120} r={90} t={clock} />
      </g>
    </Layer>
  );
};

// =====================================================================
// Old shoreline map (stylized; not to scale)
// =====================================================================

const SHORE_NOW: Pt[] = [
  [1230, 40],
  [1290, 160],
  [1330, 300],
  [1360, 440],
  [1400, 580],
  [1460, 720],
  [1540, 860],
  [1640, 1080],
];
const SHORE_1850: Pt[] = [
  [1230, 40],
  [1180, 140],
  [1060, 230],
  [960, 330],
  [930, 450],
  [980, 560],
  [1080, 650],
  [1240, 740],
  [1420, 850],
  [1560, 960],
  [1640, 1080],
];
const smooth = (pts: Pt[]) => {
  let d = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let i = 1; i < pts.length - 1; i++) {
    const [x1, y1] = pts[i];
    const [x2, y2] = pts[i + 1];
    d += ` Q ${x1} ${y1} ${(x1 + x2) / 2} ${(y1 + y2) / 2}`;
  }
  const [lx, ly] = pts[pts.length - 1];
  return `${d} L ${lx} ${ly}`;
};
/** Site of the tower on the stylized map (in the old cove). */
export const MAP_SITE: [number, number] = [1210, 640];

/**
 * San Francisco's northeast waterfront, stylized: land to the west, the bay to the east.
 * oldLine draws the dashed 1850s shoreline; fill (0..1) fills the cove out to today's shore;
 * hull shows a buried ship outline in the fill; blocks draws city blocks; pin marks the site.
 */
export const OldShorelineMap: React.FC<{ p?: number; oldLine?: number; fill?: number; hull?: number; blocks?: number; pin?: number; labels?: number; frame?: number }> = ({ p = 1, oldLine = 1, fill = 0, hull = 0, blocks = 0, pin = 1, labels = 1, frame = 0 }) => {
  const land = `${smooth(SHORE_1850)} L 0 1080 L 0 0 L 1230 0 L 1230 40 Z`;
  const now = `${smooth(SHORE_NOW)} L 0 1080 L 0 0 L 1230 0 L 1230 40 Z`;
  const fillX = lerp(900, 1700, fill);
  const blockList: [number, number, number][] = [];
  let n = 0;
  for (let bx = 60; bx < 1640; bx += 92) for (let by = 40; by < 1060; by += 76) blockList.push([bx, by, n++]);
  const order = (bx: number, by: number) => cl((bx + by * 0.4) / 2000);
  const pulse = 1 + 0.12 * Math.sin(frame * 0.2);
  return (
    <Layer opacity={p}>
      <defs>
        <clipPath id="mapNow">
          <path d={now} />
        </clipPath>
        <clipPath id="mapFill">
          <rect x={0} y={0} width={fillX} height={1080} />
        </clipPath>
        <pattern id="fillDots" width="22" height="22" patternUnits="userSpaceOnUse">
          <rect width="22" height="22" fill={colors.fill} />
          <circle cx="5" cy="6" r="2.5" fill="#6f6250" />
          <rect x="13" y="14" width="6" height="3" fill="#a89878" />
        </pattern>
      </defs>
      <rect x={0} y={0} width={1920} height={1080} fill="#16324a" />
      {Array.from({ length: 14 }, (_, i) => (
        <path key={i} d={`M ${1500 + (i % 3) * 120} ${80 + i * 70} q 20 -10 40 0 t 40 0`} fill="none" stroke="#2c5677" strokeWidth={3} />
      ))}
      {/* the fill (cove) between the 1850s shore and today's */}
      <g clipPath="url(#mapNow)">
        <g clipPath="url(#mapFill)">
          <path d={now} fill="url(#fillDots)" />
        </g>
      </g>
      {/* old land */}
      <path d={land} fill="#3b4a3a" />
      {/* city blocks */}
      {blocks > 0 ? (
        <g clipPath="url(#mapNow)">
          {blockList.map(([bx, by, i]) => {
            const t = cl(blocks * 1.6 - order(bx, by) * 0.6);
            if (t <= 0) return null;
            if (bx > fillX - 40 && bx > 900) return null;
            return <rect key={i} x={bx} y={by} width={74} height={58} fill="none" stroke="#e9e1c8" strokeWidth={3} opacity={0.75 * t} />;
          })}
        </g>
      ) : null}
      {/* hull */}
      {hull > 0 ? (
        <g opacity={cl(hull * 2)} transform="translate(1120 420) rotate(-24)">
          <path d="M -110 0 Q -80 -34 0 -38 L 90 -34 Q 130 0 90 34 L 0 38 Q -80 34 -110 0 Z" fill="rgba(0,0,0,0.25)" stroke={colors.gold} strokeWidth={5} strokeDasharray="12 8" />
          {[-60, -20, 20, 60].map((r) => (
            <line key={r} x1={r} x2={r} y1={-30} y2={30} stroke={colors.gold} strokeWidth={3} opacity={0.8} />
          ))}
        </g>
      ) : null}
      {hull > 0.3 ? <BoxTag x={1050} y={330} text="BURIED SHIP" size={26} color={colors.gold} border={colors.gold} p={cl(hull * 2 - 0.6)} /> : null}
      {/* shorelines */}
      <path d={smooth(SHORE_NOW)} fill="none" stroke={INK} strokeWidth={5} />
      <path d={smooth(SHORE_1850)} fill="none" stroke={colors.gold} strokeWidth={6} strokeDasharray="20 14" opacity={cl(oldLine * 3)} strokeDashoffset={0} />
      {/* labels */}
      <g opacity={labels}>
        <BoxTag x={1700} y={200} text="THE BAY" size={34} p={1} />
        <BoxTag x={1640} y={640} text="TODAY'S SHORE" size={28} p={1} />
        <line x1={1508} y1={640} x2={1410} y2={620} stroke={INK} strokeWidth={3} />
        <BoxTag x={640} y={410} text="1850s SHORELINE" size={30} color={colors.gold} border={colors.gold} p={cl(oldLine * 2)} />
        <line x1={800} y1={410} x2={928} y2={440} stroke={colors.gold} strokeWidth={3} opacity={cl(oldLine * 2)} />
        <Tx x={300} y={720} size={40} serif color="#c6d3b8" opacity={0.8} ls={6}>
          SAN FRANCISCO
        </Tx>
        <g transform="translate(140 130)">
          <path d="M 0 -50 L 18 10 L 0 0 L -18 10 Z" fill={INK} />
          <Tx x={0} y={46} size={30}>
            N
          </Tx>
        </g>
        <Tx x={60} y={1050} size={22} anchor="start" opacity={0.7} ls={2}>
          STYLIZED, NOT TO SCALE
        </Tx>
      </g>
      {/* pin */}
      {pin > 0 ? (
        <g transform={`translate(${MAP_SITE[0]} ${MAP_SITE[1]})`} opacity={cl(pin * 2)}>
          <circle r={34 * pulse} fill={colors.bad} opacity={0.25} />
          <path d={`M 0 0 L -18 -40 A 22 22 0 1 1 18 -40 Z`} fill={colors.redBright} stroke={OUT} strokeWidth={4} transform={`translate(0 ${(1 - cl(pin)) * -40})`} />
          <circle cy={-48} r={8} fill={colors.white} transform={`translate(0 ${(1 - cl(pin)) * -40})`} />
          <BoxTag x={0} y={-118} text="THE TOWER'S SITE" size={28} color={colors.white} border={colors.redBright} p={cl(pin * 2 - 0.8)} />
        </g>
      ) : null}
    </Layer>
  );
};

// =====================================================================
// Lean diagrams and gauges
// =====================================================================

/**
 * Lever: a tower drawn tilted (exaggerated) about its base; p grows the triangle between the plumb line
 * and the tower's axis from the base up; labels 2 IN at the base and > 1 FT at the roof.
 */
export const LeverDiagram: React.FC<{ p?: number; x?: number; y?: number; h?: number; tilt?: number; base?: string; roof?: string; enter?: number }> = ({ p = 1, x = 900, y = 860, h = 640, tilt = 7, base = "2 IN", roof = "1 FT+", enter = 1 }) => {
  const a = (tilt * Math.PI) / 180;
  const W = 130;
  const top = (t: number): [number, number] => [x - Math.sin(a) * h * t, y - Math.cos(a) * h * t];
  const [tx, ty] = top(cl(p));
  const [rx, ry] = top(1);
  return (
    <Layer opacity={enter}>
      <line x1={x - 420} x2={x + 420} y1={y} y2={y} stroke={colors.sidewalk} strokeWidth={5} />
      {/* plumb */}
      <line x1={x} x2={x} y1={y} y2={y - h - 40} stroke={INK} strokeWidth={3} strokeDasharray="10 10" opacity={0.7} />
      <Tx x={x + 40} y={y - h * 0.8} size={24} anchor="start" opacity={0.85}>
        PLUMB
      </Tx>
      {/* tower */}
      <g transform={`rotate(${-tilt} ${x} ${y})`}>
        <path d={`M ${x - W / 2} ${y} L ${x - W / 2} ${y - h + 40} L ${x - W / 2 + 30} ${y - h} L ${x + W / 2 - 30} ${y - h} L ${x + W / 2} ${y - h + 40} L ${x + W / 2} ${y} Z`} fill={colors.glass} stroke={OUT} strokeWidth={4} opacity={0.5} />
        <line x1={x - W / 2 - 40} x2={x + W / 2 + 40} y1={y + 6} y2={y + 6} stroke={colors.orange} strokeWidth={9} strokeLinecap="round" />
        {Array.from({ length: 14 }, (_, i) => (
          <line key={i} x1={x - W / 2} x2={x + W / 2} y1={y - 40 - i * 42} y2={y - 40 - i * 42} stroke={colors.glassDark} strokeWidth={2} />
        ))}
        <line x1={x} x2={x} y1={y} y2={y - h} stroke={colors.white} strokeWidth={3} strokeDasharray="6 8" />
      </g>
      {/* triangle */}
      {p > 0 ? <path d={`M ${x} ${y} L ${x} ${ty} L ${tx} ${ty} Z`} fill="rgba(212,162,58,0.55)" stroke={colors.gold} strokeWidth={6} strokeLinejoin="round" /> : null}
      {/* base tag */}
      <line x1={x + W / 2 + 30} y1={y - 4} x2={x + 170} y2={y - 40} stroke={colors.orange} strokeWidth={3} />
      <BoxTag x={x + 290} y={y - 40} text={base} sub="AT THE BASE" size={38} color={colors.orange} border={colors.orange} p={1} />
      {/* roof tag */}
      {p > 0.95 ? (
        <g>
          <path d={`M ${x} ${ry - 30} L ${x} ${ry - 46} L ${rx} ${ry - 46} L ${rx} ${ry - 30}`} fill="none" stroke={colors.gold} strokeWidth={5} />
          <BoxTag x={rx - 190} y={ry + 60} text={roof} sub="AT THE ROOF" size={46} color={colors.gold} border={colors.gold} p={cl((p - 0.95) * 20)} />
        </g>
      ) : null}
    </Layer>
  );
};

/** Roof plan (top view) with movement arrows: west (pW) and north (pN), resultant (pT). Arrows not to scale. */
export const RoofPlanArrows: React.FC<{ pW?: number; pN?: number; pT?: number; west?: number; north?: number; x?: number; y?: number; k?: number; p?: number }> = ({ pW = 1, pN = 1, pT = 0, west = 14, north = 6, x = 1060, y = 520, k = 24, p = 1 }) => {
  const s = 170;
  const c = 50;
  const roof = `M ${x - s + c} ${y - s} L ${x + s - c} ${y - s} L ${x + s} ${y - s + c} L ${x + s} ${y + s - c} L ${x + s - c} ${y + s} L ${x - s + c} ${y + s} L ${x - s} ${y + s - c} L ${x - s} ${y - s + c} Z`;
  return (
    <Layer opacity={p}>
      <path d={roof} fill={colors.glassDark} stroke={INK} strokeWidth={5} />
      <path d={`M ${x - s + c + 40} ${y - s + 40} L ${x + s - c - 40} ${y - s + 40} L ${x + s - 40} ${y - s + c + 40} L ${x + s - 40} ${y + s - c - 40} L ${x + s - c - 40} ${y + s - 40} L ${x - s + c + 40} ${y + s - 40} L ${x - s + 40} ${y + s - c - 40} L ${x - s + 40} ${y - s + c + 40} Z`} fill="none" stroke={INK} strokeWidth={2} opacity={0.5} />
      <Tx x={x + 60} y={y + s - 60} size={26} opacity={0.8}>
        ROOF (TOP VIEW)
      </Tx>
      <ArrowLine x1={x} y1={y} x2={x - west * k} y2={y} p={pW} color={colors.gold} w={14} head={40} />
      <ArrowLine x1={x} y1={y} x2={x} y2={y - north * k} p={pN} color={colors.orange} w={14} head={40} />
      {pT > 0 ? <ArrowLine x1={x} y1={y} x2={x - west * k} y2={y - north * k} p={pT} color={colors.white} w={6} head={30} dash="14 10" /> : null}
      <BoxTag x={x - west * k - 60} y={y + 70} text={`${west} IN WEST`} size={36} color={colors.gold} border={colors.gold} p={cl(pW * 2 - 0.8)} />
      <BoxTag x={x + 60} y={y - s - 50} text={`${north} IN NORTH`} size={36} color={colors.orange} border={colors.orange} p={cl(pN * 2 - 0.8)} />
      <g transform={`translate(${x + 380} ${y + 180})`}>
        <path d="M 0 -50 L 18 10 L 0 0 L -18 10 Z" fill={INK} />
        <Tx x={0} y={46} size={30}>
          N
        </Tx>
      </g>
      <Tx x={x + 380} y={y + 290} size={22} opacity={0.75} ls={2}>
        ARROWS NOT TO SCALE
      </Tx>
    </Layer>
  );
};

/** Half dial base: angle 180° (left, min) to 0° (right, max). */
const HalfDial: React.FC<{
  x: number;
  y: number;
  r: number;
  min: number;
  max: number;
  value: number;
  bands: { from: number; to: number; color: string; label?: string }[];
  ticks: { v: number; label: string }[];
  title?: string;
  readout?: string;
  readoutColor?: string;
  p?: number;
}> = ({ x, y, r, min, max, value, bands, ticks, title, readout, readoutColor = colors.gold, p = 1 }) => {
  const ang = (v: number) => Math.PI - (cl((v - min) / (max - min)) * Math.PI);
  const pt = (v: number, rr: number): [number, number] => [x + Math.cos(ang(v)) * rr, y - Math.sin(ang(v)) * rr];
  const arc = (a: number, b: number, rr: number) => {
    const [x1, y1] = pt(a, rr);
    const [x2, y2] = pt(b, rr);
    return `M ${x1} ${y1} A ${rr} ${rr} 0 0 1 ${x2} ${y2}`;
  };
  const [nx, ny] = pt(value, r - 30);
  return (
    <Layer opacity={p}>
      <path d={`${arc(min, max, r + 30)} L ${x + r - 60} ${y} A ${r - 60} ${r - 60} 0 0 0 ${x - r + 60} ${y} Z`} fill="rgba(0,0,0,0.6)" />
      {bands.map((b, i) => (
        <path key={i} d={arc(b.from, b.to, r)} fill="none" stroke={b.color} strokeWidth={46} />
      ))}
      {bands.map((b, i) =>
        b.label
          ? (() => {
              const [lx, ly] = pt((b.from + b.to) / 2, r - 90);
              return (
                <Tx key={i} x={lx} y={ly + 8} size={28} color={b.color}>
                  {b.label}
                </Tx>
              );
            })()
          : null,
      )}
      {ticks.map((t, i) => {
        const [a1, b1] = pt(t.v, r + 26);
        const [a2, b2] = pt(t.v, r + 40);
        const [lx, ly] = pt(t.v, r + 76);
        return (
          <g key={i}>
            <line x1={a1} y1={b1} x2={a2} y2={b2} stroke={INK} strokeWidth={4} />
            <Tx x={lx} y={ly + 10} size={30}>
              {t.label}
            </Tx>
          </g>
        );
      })}
      <line x1={x} y1={y} x2={nx} y2={ny} stroke={colors.white} strokeWidth={10} strokeLinecap="round" />
      <circle cx={x} cy={y} r={22} fill={colors.white} stroke={OUT} strokeWidth={4} />
      {title ? (
        <Tx x={x} y={y - r - 130} size={34} color={colors.gold}>
          {title}
        </Tx>
      ) : null}
      {readout ? <BoxTag x={x} y={y + 90} text={readout} size={44} color={readoutColor} border={readoutColor} /> : null}
    </Layer>
  );
};

/** Tolerance gauge: green band up to 6 in (the plumb tolerance); needle at `value` inches. */
export const ToleranceGauge: React.FC<{ value: number; max?: number; x?: number; y?: number; r?: number; readout?: string; p?: number; title?: string }> = ({ value, max = 20, x = 960, y = 640, r = 330, readout, p = 1, title = "LEAN AT THE ROOF (INCHES)" }) => (
  <HalfDial
    x={x}
    y={y}
    r={r}
    min={0}
    max={max}
    value={value}
    p={p}
    title={title}
    readout={readout}
    readoutColor={value > 6 ? "#ff8a7a" : colors.ok}
    bands={[
      { from: 0, to: 6, color: colors.ok, label: "ALLOWED" },
      { from: 6, to: max, color: "rgba(192,57,43,0.55)" },
    ]}
    ticks={[0, 6, 10, 15, 20].filter((v) => v <= max).map((v) => ({ v, label: String(v) }))}
  />
);

/** Settling-rate dial, 0 to 1 in per year. */
export const RateDial: React.FC<{ value: number; x?: number; y?: number; r?: number; readout?: string; p?: number; title?: string }> = ({ value, x = 960, y = 640, r = 330, readout, p = 1, title = "SETTLING RATE (INCHES PER YEAR)" }) => (
  <HalfDial
    x={x}
    y={y}
    r={r}
    min={0}
    max={1}
    value={value}
    p={p}
    title={title}
    readout={readout}
    readoutColor={value > 0.3 ? "#ff8a7a" : colors.gold}
    bands={[
      { from: 0, to: 0.25, color: "rgba(60,207,110,0.8)" },
      { from: 0.25, to: 0.6, color: "rgba(217,119,6,0.75)" },
      { from: 0.6, to: 1, color: "rgba(192,57,43,0.8)" },
    ]}
    ticks={[
      { v: 0, label: "0" },
      { v: 0.125, label: "1/8" },
      { v: 0.5, label: "1/2" },
      { v: 1, label: "1" },
    ]}
  />
);

/** Vertical depth gauge for overlays: a ruler 0..max inches with a red level dropping to `value`. */
export const DepthGauge: React.FC<{ value: number; max?: number; x?: number; y?: number; h?: number; label?: string; p?: number }> = ({ value, max = 20, x = 1600, y = 170, h = 520, label = "SUNK", p = 1 }) => {
  const k = h / max;
  return (
    <Layer opacity={p}>
      <rect x={x - 70} y={y - 20} width={220} height={h + 150} fill="rgba(0,0,0,0.72)" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
      <rect x={x - 20} y={y} width={40} height={h} fill="#1b2235" stroke={INK} strokeWidth={3} />
      <rect x={x - 20} y={y} width={40} height={cl(value / max) * h} fill={colors.redBright} />
      {Array.from({ length: max + 1 }, (_, i) => (
        <g key={i}>
          <line x1={x + 20} x2={x + (i % 5 === 0 ? 46 : 32)} y1={y + i * k} y2={y + i * k} stroke={INK} strokeWidth={i % 5 === 0 ? 3 : 2} />
          {i % 5 === 0 ? (
            <Tx x={x + 56} y={y + i * k + 9} size={24} anchor="start">
              {i}
            </Tx>
          ) : null}
        </g>
      ))}
      <path d={`M ${x - 26} ${y + cl(value / max) * h} l -22 -14 l 0 28 Z`} fill={colors.gold} />
      <Tx x={x + 40} y={y + h + 62} size={52} color={colors.gold}>
        {`${Math.round(value)} IN`}
      </Tx>
      <Tx x={x + 40} y={y + h + 104} size={26} opacity={0.85}>
        {label}
      </Tx>
    </Layer>
  );
};

/** PROMISED vs ACTUAL bars on a card; the actual bar grows to `actual` inches and overflows the card's top edge. */
export const BarCompare: React.FC<{ promised?: number; actual: number; p1?: number; x?: number; y?: number; k?: number; actualLabel?: string; p?: number }> = ({ promised = 6, actual, p1 = 1, x = 960, y = 470, k = 42, actualLabel = "ACTUAL", p = 1 }) => {
  const cw = 900;
  const ch = 560;
  const top = y - ch / 2;
  const base = y + ch / 2 - 90;
  const bar = (bx: number, h: number, color: string) => <rect x={bx - 110} y={base - h} width={220} height={h} fill={color} stroke={OUT} strokeWidth={4} />;
  const ah = actual * k;
  const over = base - ah < top;
  return (
    <Layer opacity={p}>
      <rect x={x - cw / 2} y={top} width={cw} height={ch} fill={PAPER} stroke={OUT} strokeWidth={4} />
      <line x1={x - cw / 2 + 50} x2={x + cw / 2 - 50} y1={base} y2={base} stroke={OUT} strokeWidth={4} />
      {bar(x - 200, promised * k * cl(p1), "#4f7a5a")}
      <Tx x={x - 200} y={base + 50} size={32} color={colors.ink}>
        PROMISED
      </Tx>
      <Tx x={x - 200} y={base - promised * k * cl(p1) - 20} size={40} color={colors.ink} opacity={cl(p1 * 2 - 1)}>
        {`${promised} IN`}
      </Tx>
      <Tx x={x + 200} y={base + 50} size={32} color={colors.ink}>
        {actualLabel}
      </Tx>
      {bar(x + 200, ah, colors.redBright)}
      {over ? <line x1={x + 90} x2={x + 310} y1={top} y2={top} stroke={OUT} strokeWidth={4} strokeDasharray="8 8" /> : null}
      {actual > 0.2 ? <BoxTag x={base - ah - 40 < top + 40 ? x + cw / 2 + 150 : x + 200} y={Math.max(top + 40, base - ah - 40)} text={`~${Math.round(actual)} IN`} size={42} color="#ff8a7a" border={colors.redBright} /> : null}
    </Layer>
  );
};

/** Lifetime settlement budget bar filling to `fill` (0..1 of 6 in), with a timeline below: NOW marker and MOVE-IN still ahead. */
export const BudgetBar: React.FC<{ fill: number; timeline?: number; x?: number; y?: number; nowLabel?: string; p?: number }> = ({ fill, timeline = 1, x = 960, y = 330, nowLabel = "FEB 2008", p = 1 }) => {
  const W = 1300;
  const x0 = x - W / 2;
  const full = fill >= 0.999;
  return (
    <Layer opacity={p}>
      <Tx x={x0} y={y - 90} size={36} anchor="start" color={colors.gold}>
        LIFETIME SETTLEMENT BUDGET: 6 IN
      </Tx>
      <rect x={x0} y={y - 55} width={W} height={110} fill="rgba(0,0,0,0.6)" stroke={INK} strokeWidth={4} />
      <rect x={x0 + 6} y={y - 49} width={(W - 12) * cl(fill)} height={98} fill={full ? colors.redBright : colors.orange} />
      <Tx x={x0 + W - 24} y={y + 18} size={52} anchor="end" color={colors.white}>
        {`${Math.round(cl(fill) * 100)}%`}
      </Tx>
      <g opacity={timeline}>
        <line x1={x0} x2={x0 + W} y1={y + 230} y2={y + 230} stroke={INK} strokeWidth={4} />
        {[
          { t: 0, l: "2006", c: INK },
          { t: 0.55, l: nowLabel, c: colors.redBright },
          { t: 0.86, l: "MOVE-IN", c: colors.ok },
        ].map((m, i) => (
          <g key={i}>
            <circle cx={x0 + m.t * W} cy={y + 230} r={i === 1 ? 16 : 12} fill={m.c} stroke={OUT} strokeWidth={3} />
            <Tx x={x0 + m.t * W} y={y + 290} size={32} color={m.c}>
              {m.l}
            </Tx>
          </g>
        ))}
        <Tx x={x0 + 0.55 * W} y={y + 190} size={26} color={colors.redBright}>
          YOU ARE HERE
        </Tx>
        <path d={`M ${x0 + 0.62 * W} ${y + 210} L ${x0 + 0.8 * W} ${y + 210}`} stroke={colors.ok} strokeWidth={4} strokeDasharray="10 8" />
      </g>
    </Layer>
  );
};

// =====================================================================
// Calendars
// =====================================================================

/** Horizontal strip of years sliding past; `year` (float) is centered and highlighted. */
export const YearStrip: React.FC<{ from: number; to: number; year: number; x?: number; y?: number; p?: number; cell?: number; mark?: Record<number, string> }> = ({ from, to, year, x = 960, y = 300, p = 1, cell = 220, mark = {} }) => (
  <div style={{ position: "absolute", left: x - 900, top: y - 80, width: 1800, height: 160, overflow: "hidden", opacity: p, maskImage: "linear-gradient(90deg, transparent, black 15%, black 85%, transparent)" }}>
    {Array.from({ length: to - from + 1 }, (_, i) => {
      const yr = from + i;
      const cx = 900 + (yr - year) * cell;
      const on = Math.abs(yr - year) < 0.5;
      return (
        <div key={yr} style={{ position: "absolute", left: cx - cell / 2 + 8, top: 10, width: cell - 16, height: 140, background: on ? PAPER : "rgba(220,211,184,0.18)", border: `3px solid ${on ? colors.ink : "rgba(233,241,251,0.3)"}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
          <div style={{ ...mono, fontSize: 56, color: on ? colors.ink : INK, letterSpacing: 2 }}>{yr}</div>
          {mark[yr] ? <div style={{ ...mono, fontSize: 22, color: on ? colors.redBright : colors.gold, letterSpacing: 2 }}>{mark[yr]}</div> : null}
        </div>
      );
    })}
  </div>
);

/** Big tear-off calendar page showing floor(year); the fractional part flips the page. */
export const YearFlip: React.FC<{ year: number; x?: number; y?: number; size?: number; p?: number; label?: string }> = ({ year, x = 960, y = 420, size = 1, p = 1, label }) => {
  const yr = Math.floor(year);
  const t = year - yr;
  const flip = cl((t - 0.6) / 0.4);
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", scale: String(size), opacity: p, width: 420, height: 400, perspective: 1200 }}>
      <div style={{ position: "absolute", inset: 0, top: 30, background: PAPER, border: `4px solid ${colors.ink}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", boxShadow: "12px 14px 0 rgba(0,0,0,0.4)" }}>
        <div style={{ ...mono, fontSize: 130, color: colors.ink }}>{yr + 1}</div>
      </div>
      <div style={{ position: "absolute", inset: 0, top: 30, background: PAPER, border: `4px solid ${colors.ink}`, transformOrigin: "50% 0%", transform: `rotateX(${flip * 100}deg)`, backfaceVisibility: "hidden", opacity: flip > 0.85 ? 0 : 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 70, background: colors.redBright }} />
        <div style={{ ...mono, fontSize: 130, color: colors.ink, marginTop: 50 }}>{yr}</div>
        {label ? <div style={{ ...mono, fontSize: 28, color: "#5a4a30", letterSpacing: 4 }}>{label}</div> : null}
      </div>
      {[110, 310].map((rx) => (
        <div key={rx} style={{ position: "absolute", left: rx, top: 10, width: 18, height: 44, borderRadius: 9, background: "#555c6a", border: `3px solid ${colors.ink}` }} />
      ))}
    </div>
  );
};

// =====================================================================
// People-free argument cards
// =====================================================================

/** Parchment speech card with a tail; quote in serif. */
export const SpeechCard: React.FC<{ text: string; x: number; y: number; w?: number; p?: number; size?: number; tail?: "left" | "right" | "down"; rot?: number }> = ({ text, x, y, w = 640, p = 1, size = 52, tail = "down", rot = -1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", rotate: `${rot}deg`, opacity: cl(p * 1.5), scale: String(0.9 + 0.1 * cl(p)) }}>
    <div style={{ position: "relative", background: PAPER, border: `3px solid ${colors.ink}`, padding: "26px 34px", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", fontFamily: fonts.serif, fontWeight: 700, fontSize: size, color: colors.ink, lineHeight: 1.12, textAlign: "center" }}>
      “{text}”
      <div
        style={{
          position: "absolute",
          width: 40,
          height: 40,
          background: PAPER,
          borderRight: `3px solid ${colors.ink}`,
          borderBottom: `3px solid ${colors.ink}`,
          ...(tail === "down" ? { left: "50%", bottom: -22, rotate: "45deg", translate: "-50% 0" } : tail === "left" ? { left: -22, top: "50%", rotate: "135deg", translate: "0 -50%" } : { right: -22, top: "50%", rotate: "-45deg", translate: "0 -50%" }),
        }}
      />
    </div>
  </div>
);

/** Courthouse icon (SVG group). */
const CourthouseGlyph: React.FC<{ x: number; y: number; s?: number; color?: string }> = ({ x, y, s = 1, color = INK }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} fill="none" stroke={color} strokeWidth={8} strokeLinejoin="round">
    <path d="M -170 -90 L 0 -180 L 170 -90 Z" fill="rgba(233,241,251,0.12)" />
    <line x1={-170} x2={170} y1={-70} y2={-70} />
    {[-130, -65, 0, 65, 130].map((c) => (
      <rect key={c} x={c - 14} y={-60} width={28} height={150} fill="rgba(233,241,251,0.1)" />
    ))}
    <rect x={-190} y={95} width={380} height={22} fill="rgba(233,241,251,0.12)" />
    <rect x={-210} y={120} width={420} height={22} fill="rgba(233,241,251,0.12)" />
  </g>
);
export const Courthouse: React.FC<{ x?: number; y?: number; s?: number; p?: number; color?: string }> = ({ x = 960, y = 440, s = 1, p = 1, color }) => (
  <Layer opacity={p}>
    <CourthouseGlyph x={x} y={y} s={s * (0.85 + 0.15 * cl(p))} color={color} />
  </Layer>
);

/**
 * Two stories, split screen: left (the developer) and right (the transit agency), each with a header and a speech card.
 * leftArt/rightArt render inside each half (full-frame coordinates). toCourt (0..1) slides both cards into a courthouse.
 */
export const TwoStories: React.FC<{
  left: { title: string; quote: string; p: number; cardP?: number };
  right: { title: string; quote: string; p: number; cardP?: number };
  leftArt?: React.ReactNode;
  rightArt?: React.ReactNode;
  toCourt?: number;
}> = ({ left, right, leftArt, rightArt, toCourt = 0 }) => {
  const m = cl(toCourt);
  const card = (s: typeof left, side: -1 | 1) => {
    const x0 = 960 + side * 480;
    const cx = lerp(x0, 960 + side * 70, m);
    const cy = lerp(560, 440, m);
    return (
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, opacity: 1 - cl((m - 0.45) * 2.5) }}>
        <div style={{ position: "absolute", left: cx, top: cy, scale: String(lerp(1, 0.4, m)) }}>
          <SpeechCard text={s.quote} x={0} y={0} w={700} p={s.cardP ?? 0} size={50} rot={side * 1.2} />
        </div>
      </div>
    );
  };
  const header = (s: typeof left, side: -1 | 1) => (
    <div style={{ position: "absolute", left: 960 + side * 480, top: 120, translate: "-50% 0", opacity: cl(s.p * 2) * (1 - m), ...mono, fontSize: 36, letterSpacing: 4, color: side < 0 ? "#9cc9e6" : "#f0b27a", background: "rgba(0,0,0,0.7)", padding: "10px 24px", border: `2px solid ${side < 0 ? "#9cc9e6" : "#f0b27a"}`, whiteSpace: "nowrap" }}>{s.title}</div>
  );
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ width: 960, background: "rgba(80,130,200,0.13)", opacity: cl(left.p * 2) * (1 - m) }} />
      <AbsoluteFill style={{ left: 960, width: 960, background: "rgba(210,130,60,0.13)", opacity: cl(right.p * 2) * (1 - m) }} />
      <div style={{ position: "absolute", left: 958, top: 60, width: 4, height: 760, background: "rgba(233,241,251,0.35)", opacity: 1 - m }} />
      <AbsoluteFill style={{ opacity: cl(left.p * 2) * (1 - m) }}>{leftArt}</AbsoluteFill>
      <AbsoluteFill style={{ opacity: cl(right.p * 2) * (1 - m) }}>{rightArt}</AbsoluteFill>
      {header(left, -1)}
      {header(right, 1)}
      {m > 0 ? <Courthouse x={960} y={440} s={1.1} p={cl(m * 1.6)} /> : null}
      {card(left, -1)}
      {card(right, 1)}
      {m > 0.6 ? (
        <div style={{ position: "absolute", left: 960, top: 690, translate: "-50% 0", opacity: cl((m - 0.6) * 3), ...mono, fontSize: 46, letterSpacing: 6, color: colors.gold }}>TO COURT</div>
      ) : null}
    </AbsoluteFill>
  );
};

const ROLES: { name: string; x: number; y: number }[] = [
  { name: "DEVELOPER", x: 480, y: 220 },
  { name: "DESIGNERS", x: 960, y: 160 },
  { name: "BUILDER", x: 1440, y: 220 },
  { name: "HOMEOWNERS", x: 450, y: 620 },
  { name: "CITY", x: 960, y: 700 },
  { name: "TRANSIT AGENCY", x: 1450, y: 620 },
];
const EDGES: [number, number][] = [
  [3, 0],
  [0, 5],
  [5, 0],
  [3, 1],
  [3, 2],
  [0, 1],
  [1, 2],
  [3, 5],
  [4, 0],
  [2, 5],
  [3, 4],
  [5, 1],
];

/** Briefcase (SVG group). */
const Briefcase: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -40 -70 L -40 -95 Q -40 -105 -30 -105 L 30 -105 Q 40 -105 40 -95 L 40 -70" fill="none" stroke={OUT} strokeWidth={10} />
    <rect x={-120} y={-72} width={240} height={150} rx={16} fill="#7a4a24" stroke={OUT} strokeWidth={6} />
    <line x1={-120} x2={120} y1={-20} y2={-20} stroke="#5a3418" strokeWidth={6} />
    <rect x={-20} y={-34} width={40} height={28} rx={4} fill={colors.gold} stroke={OUT} strokeWidth={4} />
  </g>
);

/** Lawsuit web: generic role boxes (no names), arrows drawing on with `arrows`, a growing briefcase (brief 0..1). */
export const LawsuitWeb: React.FC<{ p?: number; arrows?: number; brief?: number; court?: number }> = ({ p = 1, arrows = 0, brief = 0, court = 0 }) => (
  <Layer>
    {court > 0 ? (
      <g opacity={court * 0.5}>
        <CourthouseGlyph x={960} y={470} s={1.4} />
      </g>
    ) : null}
    {EDGES.map(([a, b], i) => {
      const t = cl(arrows * EDGES.length - i);
      if (t <= 0) return null;
      const A = ROLES[a];
      const B = ROLES[b];
      const mx = (A.x + B.x) / 2 + (B.y - A.y) * 0.18;
      const my = (A.y + B.y) / 2 - (B.x - A.x) * 0.18;
      const q = (u: number) => [(1 - u) * (1 - u) * A.x + 2 * (1 - u) * u * mx + u * u * B.x, (1 - u) * (1 - u) * A.y + 2 * (1 - u) * u * my + u * u * B.y];
      const t0 = 0.16;
      const t1 = lerp(t0, 0.8, t);
      const pts = Array.from({ length: 13 }, (_, j) => q(lerp(t0, t1, j / 12)));
      const d = pts.map(([u, v], j) => `${j ? "L" : "M"} ${u.toFixed(1)} ${v.toFixed(1)}`).join(" ");
      const [ex, ey] = pts[12];
      const [px2, py2] = pts[11];
      const c = i % 2 ? colors.redBright : colors.orange;
      return (
        <g key={i} opacity={0.95}>
          <path d={d} fill="none" stroke={c} strokeWidth={5} strokeLinecap="round" />
          {t > 0.15 ? <ArrowLine x1={px2} y1={py2} x2={ex} y2={ey} color={c} w={5} head={24} /> : null}
        </g>
      );
    })}
    {brief > 0 ? <Briefcase x={960} y={450} s={0.4 + 1.2 * cl(brief)} /> : null}
    {ROLES.map((r, i) => {
      const t = cl(p * ROLES.length - i);
      const w = tw(r.name, 34) + 50;
      return (
        <g key={r.name} opacity={cl(t * 2)} transform={`translate(${r.x} ${r.y}) scale(${0.85 + 0.15 * t})`}>
          <rect x={-w / 2} y={-38} width={w} height={76} fill={PAPER} stroke={OUT} strokeWidth={4} />
          <Tx x={0} y={12} size={34} color={colors.ink}>
            {r.name}
          </Tx>
        </g>
      );
    })}
  </Layer>
);

// =====================================================================
// The fix
// =====================================================================

/** Line drawing: a car with a flat front tire and a scissor jack under the sill. p draws it; lift (0..1) raises the front. */
export const BumperJack: React.FC<{ p?: number; lift?: number; x?: number; y?: number; s?: number; labels?: number }> = ({ p = 1, lift = 0, x = 960, y = 700, s = 1, labels = 1 }) => {
  const theta = lerp(1.6, -1.4, cl(lift));
  const th = (theta * Math.PI) / 180;
  const rot = (px: number, py: number): [number, number] => {
    const dx = px + 280;
    const dy = py + 70;
    return [-280 + dx * Math.cos(th) - dy * Math.sin(th), -70 + dx * Math.sin(th) + dy * Math.cos(th)];
  };
  const [, sillY] = rot(170, -90);
  const jh = -sillY;
  const dp = (q: number) => ({ pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - cl(p * 1.4 - q) });
  const body = "M -460 -90 L -460 -170 Q -455 -205 -390 -210 L -230 -218 L -140 -310 L 120 -310 L 230 -220 L 410 -200 Q 465 -192 465 -140 L 465 -90 L 365 -90 A 85 85 0 0 0 195 -90 L -195 -90 A 85 85 0 0 0 -365 -90 Z";
  const win = "M -205 -224 L -128 -296 L -10 -296 L -10 -224 Z M 10 -224 L 10 -296 L 112 -296 L 196 -224 Z";
  return (
    <Layer x={x} y={y} s={s}>
      <line x1={-620} x2={640} y1={0} y2={0} stroke={colors.sidewalk} strokeWidth={5} opacity={cl(p * 3)} />
      <g transform={`rotate(${theta} -280 -70)`} stroke={INK} strokeWidth={6} fill="none" strokeLinejoin="round">
        <path d={body} {...dp(0)} />
        <path d={win} strokeWidth={4} {...dp(0.15)} />
        <circle cx={-280} cy={-70} r={70} {...dp(0.2)} />
        <circle cx={-280} cy={-70} r={30} strokeWidth={4} {...dp(0.25)} />
        {/* flat front tire: hub 15 px lower relative to the car, flat bottom */}
        <path d="M 237 -15 A 70 70 0 1 1 323 -15 Q 334 -10 336 -4 L 224 -4 Q 226 -10 237 -15 Z" transform="translate(0 -12)" {...dp(0.3)} stroke={colors.orange} />
        <circle cx={280} cy={-70} r={30} strokeWidth={4} {...dp(0.35)} />
      </g>
      {/* scissor jack */}
      <g stroke={colors.gold} strokeWidth={6} fill="none" strokeLinejoin="round" opacity={cl(p * 2 - 0.6)}>
        <rect x={120} y={-10} width={100} height={10} fill={colors.gold} />
        <path d={`M 170 -10 L 120 ${-10 - (jh - 24) / 2} L 170 ${-jh + 14} L 220 ${-10 - (jh - 24) / 2} Z`} />
        <rect x={146} y={-jh + 2} width={48} height={12} fill={colors.gold} />
        <line x1={120} y1={-10 - (jh - 24) / 2} x2={300} y2={-10 - (jh - 24) / 2} strokeWidth={4} />
        <path d={`M 300 ${-10 - (jh - 24) / 2} l 0 -40 l 40 0`} strokeWidth={4} />
      </g>
      {labels > 0 ? (
        <g opacity={labels * cl(p * 2 - 1)}>
          <BoxTag x={330} y={110} text="FLAT TIRE" size={28} color={colors.orange} border={colors.orange} />
          <BoxTag x={-20} y={110} text="JACK" size={28} color={colors.gold} border={colors.gold} />
        </g>
      ) : null}
    </Layer>
  );
};

/**
 * Section through one new pile: a 24-in steel pipe inside a 36-in casing through the top ~100 ft,
 * down ~300 ft into rock (widths not to scale). p draws the pipe; casing (0..1); arrows (0..1) adds
 * soil sliding past the casing, the load arrow to rock and a crossed-out arrow into the clay.
 */
export const CasingSection: React.FC<{ p?: number; casing?: number; arrows?: number; x?: number; y?: number; k?: number; w?: number; labels?: number }> = ({ p = 1, casing = 1, arrows = 0, x = 900, y = 130, k = 2.35, w = 1000, labels = 1 }) => {
  const x0 = x - w / 2;
  const layers = [...LAYERS.slice(0, 4), { ...LAYERS[4], bot: 320 }];
  const dy = (ft: number) => y + ft * k;
  return (
    <Layer>
      {layers.map((l, i) => (
        <g key={i}>
          <rect x={x0} y={dy(l.top)} width={w} height={(l.bot - l.top) * k} fill={l.color} opacity={0.9} />
          <Tx x={x0 + 20} y={dy((l.top + Math.min(l.bot, 300)) / 2) + 10} size={26} anchor="start" color={i === 2 ? colors.ink : INK}>
            {l.name}
          </Tx>
        </g>
      ))}
      <line x1={x0} x2={x0 + w} y1={y} y2={y} stroke={colors.white} strokeWidth={5} />
      {/* depth ruler on the right */}
      {[0, 100, 220, 300].map((d) => (
        <g key={d}>
          <line x1={x0 + w} x2={x0 + w + 20} y1={dy(d)} y2={dy(d)} stroke={INK} strokeWidth={3} />
          <Tx x={x0 + w + 30} y={dy(d) + 9} size={26} anchor="start">
            {d === 100 ? "~100 FT" : d === 300 ? "~300 FT" : `${d} FT`}
          </Tx>
        </g>
      ))}
      {/* casing (36 in) through the top ~100 ft */}
      {casing > 0 ? <rect x={x - 45} y={y} width={90} height={100 * k * cl(casing)} fill="#c9ced6" stroke={OUT} strokeWidth={4} /> : null}
      {casing > 0 ? <rect x={x - 33} y={y} width={66} height={100 * k * cl(casing)} fill="#283247" /> : null}
      {/* pipe (24 in) to ~300 ft */}
      <rect x={x - 26} y={y - 20} width={52} height={(300 * k + 20) * cl(p)} fill={colors.newPile} stroke={OUT} strokeWidth={4} />
      {labels > 0 ? (
        <g opacity={labels}>
          <BoxTag x={x + 300} y={dy(45)} text="36-IN CASING" sub="TOP ~100 FT" size={30} color="#dfe3ea" p={cl(casing * 2 - 0.5)} />
          <line x1={x + 46} x2={x + 160} y1={dy(45)} y2={dy(45)} stroke="#dfe3ea" strokeWidth={3} opacity={cl(casing * 2 - 0.5)} />
          <BoxTag x={x - 300} y={dy(195)} text="24-IN STEEL PIPE" size={30} color={colors.newPile} border={colors.newPile} p={cl(p * 2 - 0.4)} />
          <line x1={x - 140} x2={x - 27} y1={dy(195)} y2={dy(195)} stroke={colors.newPile} strokeWidth={3} opacity={cl(p * 2 - 0.4)} />
          <Tx x={x0 + w - 16} y={dy(316)} size={22} anchor="end" opacity={0.8} ls={2}>
            WIDTHS NOT TO SCALE
          </Tx>
        </g>
      ) : null}
      {arrows > 0 ? (
        <g opacity={cl(arrows * 2)}>
          {[20, 55, 85].map((d, i) => (
            <g key={d}>
              <ArrowLine x1={x - 80} y1={dy(d) - 30} x2={x - 80} y2={dy(d) + 30} p={cl(arrows * 3 - i * 0.3)} color={colors.white} w={5} head={18} />
              <ArrowLine x1={x + 80} y1={dy(d) - 30} x2={x + 80} y2={dy(d) + 30} p={cl(arrows * 3 - i * 0.3)} color={colors.white} w={5} head={18} />
            </g>
          ))}
          <BoxTag x={x + 330} y={dy(78)} text="SOIL SLIDES PAST" size={26} p={cl(arrows * 3 - 0.8)} />
          <ArrowLine x1={x} y1={dy(10)} x2={x} y2={dy(292)} p={cl(arrows * 2 - 0.6)} color="#14213d" w={12} head={34} />
          <ArrowLine x1={x + 30} y1={dy(160)} x2={x + 190} y2={dy(160)} p={cl(arrows * 2 - 0.9)} color={colors.bad} w={10} head={30} />
          <Cross x={x + 110} y={dy(160)} s={1.3} p={cl(arrows * 2 - 1.1)} />
          <BoxTag x={x + 330} y={dy(260)} text="LOAD TO ROCK" size={30} color={colors.gold} border={colors.gold} p={cl(arrows * 2 - 1)} />
          <BoxTag x={x + 400} y={dy(160)} text="NOT TO THE CLAY" size={28} color="#ff8a7a" border={colors.bad} p={cl(arrows * 2 - 1.2)} />
        </g>
      ) : null}
    </Layer>
  );
};

/** Pile-count options: dot rows for 6 … 52 piles; `circle` rings the picked row; others dim. */
export const PileCountOptions: React.FC<{ p?: number; circle?: number; options?: number[]; pick?: number; x?: number; y?: number }> = ({ p = 1, circle = 0, options = [6, 12, 18, 24, 36, 52], pick = 18, x = 960, y = 200 }) => {
  const gap = 17;
  const left = x - 470;
  return (
    <Layer>
      {options.map((n, i) => {
        const t = cl(p * options.length - i);
        const ry = y + i * 92;
        const isPick = n === pick;
        const dim = isPick ? 1 : 1 - 0.6 * cl(circle);
        return (
          <g key={n} opacity={cl(t * 2) * dim}>
            <Tx x={left - 30} y={ry + 12} size={40} anchor="end" color={isPick && circle > 0.5 ? colors.gold : INK}>
              {String(n)}
            </Tx>
            {Array.from({ length: n }, (_, j) => (
              <circle key={j} cx={left + 20 + j * gap} cy={ry} r={7} fill={j < n * t ? (isPick && circle > 0.5 ? colors.newPile : colors.pile) : "none"} />
            ))}
          </g>
        );
      })}
      <Tx x={left - 30} y={y - 70} size={26} anchor="end" opacity={cl(p * 3)}>
        PILES
      </Tx>
      {circle > 0
        ? (() => {
            const i = options.indexOf(pick);
            const ry = y + i * 92;
            const w = pick * gap + 140;
            return (
              <g>
                <rect x={left - 110} y={ry - 40} width={w} height={80} rx={40} fill="none" stroke={colors.gold} strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cl(circle)} />
                <BoxTag x={left - 110 + w + 120} y={ry} text="PICKED" size={34} color={colors.gold} border={colors.gold} p={cl(circle * 2 - 1)} />
              </g>
            );
          })()
        : null}
    </Layer>
  );
};

/** Load steps chart: all 18 piles from 500 to 1,000 kips, 100 kips a day (June 15–19, 2023). p 0..1 over the five days. */
export const LoadStepsChart: React.FC<{ p?: number; x?: number; y?: number; w?: number; h?: number; enter?: number; dateTag?: number }> = ({ p = 1, x = 900, y = 470, w = 1300, h = 620, enter = 1, dateTag = 0 }) => {
  const L = x - w / 2 + 150;
  const R = x + w / 2 - 60;
  const T = y - h / 2 + 110;
  const B = y + h / 2 - 90;
  const days = ["JUN 15", "JUN 16", "JUN 17", "JUN 18", "JUN 19"];
  const dx = (R - L - 120) / 5;
  const X = (d: number) => L + 120 + d * dx;
  const Y = (k: number) => B - (k / 1000) * (B - T);
  const prog = cl(p) * 5;
  const pts: string[] = [`M ${L} ${Y(500)}`, `L ${X(0)} ${Y(500)}`];
  for (let d = 0; d < 5; d++) {
    const t = cl(prog - d);
    if (t <= 0) break;
    const ramp1 = cl(t / 0.35);
    pts.push(`L ${X(d) + dx * 0.35 * ramp1} ${Y(500 + 100 * d + 100 * ramp1)}`);
    if (t > 0.35) pts.push(`L ${X(d) + dx * t} ${Y(500 + 100 * (d + 1))}`);
  }
  const done = Math.floor(prog + 0.65 - 0.35);
  return (
    <Layer opacity={enter}>
      <rect x={x - w / 2} y={y - h / 2} width={w} height={h} fill="rgba(5,9,22,0.82)" stroke="rgba(233,241,251,0.3)" strokeWidth={2.5} />
      <Tx x={x - w / 2 + 40} y={y - h / 2 + 56} size={34} anchor="start" color={colors.gold}>
        LOAD ON EACH PILE · ALL 18 TOGETHER
      </Tx>
      {[0, 250, 500, 750, 1000].map((k) => (
        <g key={k}>
          <line x1={L} x2={R} y1={Y(k)} y2={Y(k)} stroke="rgba(233,241,251,0.12)" strokeWidth={2} />
          <Tx x={L - 16} y={Y(k) + 9} size={24} anchor="end" opacity={0.85}>
            {k === 1000 ? "1,000" : String(k)}
          </Tx>
        </g>
      ))}
      <Tx x={L + 14} y={T - 18} size={22} anchor="start" opacity={0.8}>
        KIPS
      </Tx>
      {days.map((d, i) => (
        <Tx key={d} x={X(i) + dx / 2} y={B + 44} size={24} opacity={0.85}>
          {d}
        </Tx>
      ))}
      <line x1={L} x2={R} y1={B} y2={B} stroke="rgba(233,241,251,0.6)" strokeWidth={2.5} />
      <line x1={L} x2={L} y1={T} y2={B} stroke="rgba(233,241,251,0.6)" strokeWidth={2.5} />
      <Tx x={L + 60} y={Y(500) - 18} size={22} opacity={0.8}>
        500
      </Tx>
      <path d={pts.join(" ")} fill="none" stroke={colors.newPile} strokeWidth={9} strokeLinejoin="round" strokeLinecap="round" />
      {/* survey sheet each morning */}
      {days.map((d, i) =>
        i < done ? (
          <g key={d} transform={`translate(${X(i) + dx * 0.7} ${T - 4})`}>
            <rect x={-22} y={-30} width={44} height={56} fill={PAPER} stroke={OUT} strokeWidth={3} />
            {[0, 1, 2].map((r) => (
              <line key={r} x1={-14} x2={14} y1={-18 + r * 10} y2={-18 + r * 10} stroke="#8a7d5c" strokeWidth={2} />
            ))}
            <path d="M -10 14 L -2 22 L 14 4" fill="none" stroke={colors.ok} strokeWidth={6} strokeLinecap="round" />
          </g>
        ) : null,
      )}
      {prog > 0.5 ? <BoxTag x={X(1.2)} y={Y(880)} text="+100 KIPS A DAY" size={28} color={colors.newPile} border={colors.newPile} p={cl(prog - 0.5)} /> : null}
      {prog >= 4.95 ? <BoxTag x={X(4.5)} y={Y(1000) + 70} text="1,000 KIPS" size={32} color={colors.gold} border={colors.gold} p={cl((prog - 4.95) * 20)} /> : null}
      {dateTag > 0 ? <BoxTag x={X(4.5) - 80} y={Y(1000) + 150} text="JUNE 19, 2023" sub="LAST LOAD ON" size={36} p={dateTag} /> : null}
    </Layer>
  );
};

const CarGlyph: React.FC<{ x: number; y: number; s?: number; color?: string }> = ({ x, y, s = 1, color = "#9fb0c8" }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -40 0 L -40 -14 L -24 -16 L -14 -30 L 16 -30 L 28 -16 L 40 -12 L 40 0 Z" fill={color} stroke={OUT} strokeWidth={3} />
    <circle cx={-22} cy={0} r={8} fill={OUT} />
    <circle cx={22} cy={0} r={8} fill={OUT} />
  </g>
);

/** Kip card: 1 KIP = 1,000 LB (p1), 500 KIPS = 500,000 LB PER PILE (p2), a heap of car icons for scale (cars 0..1). */
export const KipCard: React.FC<{ p?: number; p1?: number; p2?: number; cars?: number; x?: number; y?: number }> = ({ p = 1, p1 = 1, p2 = 1, cars = 0, x = 960, y = 420 }) => {
  const n = 24;
  return (
    <AbsoluteFill style={{ opacity: p }}>
      <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", width: 1240, background: PAPER, border: `3px solid ${colors.ink}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "40px 60px", rotate: "-0.8deg" }}>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 6, color: "#5a4a30" }}>WHAT'S A KIP?</div>
        <div style={{ ...mono, fontSize: 78, color: colors.ink, marginTop: 10, opacity: p1, letterSpacing: 2 }}>1 KIP = 1,000 LB</div>
        <div style={{ height: 3, background: "rgba(26,26,26,0.3)", margin: "20px 0" }} />
        <div style={{ ...mono, fontSize: 56, color: colors.redBright, opacity: p2, letterSpacing: 1 }}>500 KIPS = 500,000 LB</div>
        <div style={{ ...mono, fontSize: 32, color: colors.ink, opacity: p2, letterSpacing: 4, marginTop: 6 }}>ON EACH PILE</div>
        <svg width={1120} height={150} style={{ display: "block", marginTop: 20 }}>
          {Array.from({ length: n }, (_, i) => {
            const t = cl(cars * n - i);
            if (t <= 0) return null;
            const row = Math.floor(i / 12);
            const col = i % 12;
            return <CarGlyph key={i} x={60 + col * 88 + (row % 2) * 44} y={135 - row * 62 - (1 - t) * 30} s={1} color={["#9fb0c8", "#c9a36a", "#a8c49a", "#d68a7a"][i % 4]} />;
          })}
        </svg>
      </div>
    </AbsoluteFill>
  );
};

// =====================================================================
// Paperwork
// =====================================================================

/** Generic award plaque (no logo). ribbon (0..1) pins a gold ribbon: FOR NO LONGER SINKING. */
export const AwardPlaque: React.FC<{ p?: number; ribbon?: number; x?: number; y?: number; lines?: [string, string, string] }> = ({ p = 1, ribbon = 0, x = 960, y = 420, lines = ["STRUCTURE OF THE YEAR", "2025", "RETROFIT"] }) => (
  <Layer opacity={p}>
    <g transform={`translate(${x} ${y})`}>
      <rect x={-380} y={-280} width={760} height={560} rx={30} fill="#6b3f1f" stroke={OUT} strokeWidth={6} />
      <rect x={-350} y={-250} width={700} height={500} rx={20} fill="none" stroke="#8a5530" strokeWidth={6} />
      <rect x={-290} y={-190} width={580} height={380} rx={8} fill="#d8b45a" stroke="#8a6a20" strokeWidth={5} />
      <rect x={-270} y={-170} width={540} height={340} rx={4} fill="none" stroke="#a88a3a" strokeWidth={3} />
      <Tx x={0} y={-90} size={32} color="#3a2a10" ls={3}>
        {lines[0]}
      </Tx>
      <Tx x={0} y={30} size={110} serif color="#3a2a10" weight={700}>
        {lines[1]}
      </Tx>
      <Tx x={0} y={110} size={36} color="#3a2a10" ls={6}>
        {lines[2]}
      </Tx>
      {[-250, 250].map((sx) => [-150, 150].map((sy) => <circle key={`${sx}${sy}`} cx={sx} cy={sy} r={8} fill="#8a6a20" />))}
    </g>
    {ribbon > 0 ? (
      <g transform={`translate(${x + 380} ${y - 250 - (1 - cl(ribbon)) * 120}) rotate(${(1 - cl(ribbon)) * 30})`} opacity={cl(ribbon * 2)}>
        <path d="M -30 30 L -70 170 L -40 150 L -20 185 L 0 40 Z" fill="#c0392b" stroke={OUT} strokeWidth={4} />
        <path d="M 30 30 L 70 170 L 40 150 L 20 185 L 0 40 Z" fill="#a52a2a" stroke={OUT} strokeWidth={4} />
        {Array.from({ length: 16 }, (_, i) => {
          const a = (i / 16) * Math.PI * 2;
          return <circle key={i} cx={Math.cos(a) * 64} cy={Math.sin(a) * 64} r={22} fill={colors.gold} stroke={OUT} strokeWidth={3} />;
        })}
        <circle r={62} fill="#e8c25a" stroke={OUT} strokeWidth={4} />
        <circle r={44} fill="none" stroke="#a88a3a" strokeWidth={4} />
      </g>
    ) : null}
    {ribbon > 0.4 ? <BoxTag x={x} y={y + 340} text="FOR NO LONGER SINKING" size={34} color={colors.gold} border={colors.gold} p={cl(ribbon * 2 - 0.8)} /> : null}
  </Layer>
);

/** A stack of generic monitoring reports (no letterhead), Report 143 on top. p builds the stack. */
export const ReportStack: React.FC<{ p?: number; x?: number; y?: number; n?: number; top?: number; date?: string }> = ({ p = 1, x = 960, y = 440, n = 7, top = 143, date = "JULY 2026" }) => {
  const shown = cl(p) * n;
  return (
    <Layer>
      {Array.from({ length: n }, (_, i) => {
        const t = cl(shown - i);
        if (t <= 0) return null;
        const isTop = i === n - 1;
        const ox = x - (n - 1 - i) * 14 + (rnd(i) - 0.5) * 16;
        const oy = y + (n - 1 - i) * 12 - (1 - t) * 80;
        return (
          <g key={i} opacity={cl(t * 2)} transform={`translate(${ox} ${oy}) rotate(${(rnd(i + 5) - 0.5) * 5})`}>
            <rect x={-230} y={-300} width={460} height={600} fill={isTop ? PAPER : "#cfc6a8"} stroke={OUT} strokeWidth={4} />
            <rect x={-230} y={-300} width={460} height={70} fill={isTop ? "#2a3d63" : "#4a5a78"} />
            <Tx x={0} y={-252} size={24} color={colors.white} ls={4}>
              RETROFIT MONITORING
            </Tx>
            {isTop ? (
              <g>
                <Tx x={0} y={-120} size={34} color={colors.ink} ls={4}>
                  REPORT
                </Tx>
                <Tx x={0} y={-10} size={120} serif weight={700} color={colors.ink}>
                  {`No. ${top}`}
                </Tx>
                <Tx x={0} y={70} size={32} color="#5a4a30" ls={4}>
                  {date}
                </Tx>
                {[0, 1, 2, 3].map((r) => (
                  <rect key={r} x={-170} y={130 + r * 30} width={r === 3 ? 200 : 340} height={10} fill="#b9ae92" />
                ))}
              </g>
            ) : null}
          </g>
        );
      })}
    </Layer>
  );
};

/** Generic headline cards (no outlet logos) stacking up. Each card: kicker (mono), headline (serif), p. */
export const HeadlineCards: React.FC<{ cards: { kicker: string; head: string; p: number }[]; x?: number; y?: number }> = ({ cards, x = 960, y = 420 }) => {
  const pos = [
    [-440, -150, -3],
    [430, -90, 2.5],
    [-180, 170, 1.5],
    [360, 240, -2],
  ];
  return (
    <AbsoluteFill>
      {cards.map((c, i) => {
        const [dx, dy, r] = pos[i % pos.length];
        return (
          <div key={i} style={{ position: "absolute", left: x + dx, top: y + dy, width: 780, translate: "-50% -50%", rotate: `${r}deg`, opacity: cl(c.p * 2), scale: String(lerp(1.15, 1, cl(c.p))), background: "#f4f1e8", border: "2px solid #1a1a1a", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "22px 34px" }}>
            <div style={{ ...mono, fontSize: 24, letterSpacing: 4, color: colors.redBright, borderBottom: "2px solid #1a1a1a", paddingBottom: 8 }}>{c.kicker}</div>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, color: colors.ink, lineHeight: 1.08, marginTop: 10 }}>{c.head}</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 14 }}>
              {[1, 0.92, 0.6].map((wd, j) => (
                <div key={j} style={{ height: 9, width: `${wd * 100}%`, background: "#c9c2b0" }} />
              ))}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** Generic letter from the city building department (no seal, no names); `line` is highlighted with hi (0..1). */
export const CityLetter: React.FC<{ date: string; re?: string; line: string; hi?: number; p?: number; x?: number; y?: number; w?: number; rot?: number; from?: string }> = ({ date, re = "RE: TOWER FOUNDATION RETROFIT", line, hi = 0, p = 1, x = 960, y = 440, w = 980, rot = -1, from = "CITY BUILDING DEPARTMENT" }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: `-50% ${-50 + (1 - p) * 8}%`, opacity: p, rotate: `${rot}deg`, background: "#f4f1e8", border: "2px solid #1a1a1a", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "40px 60px 50px" }}>
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 46, color: colors.ink, letterSpacing: 3, textAlign: "center" }}>{from}</div>
    <div style={{ height: 3, background: colors.ink, marginTop: 10 }} />
    <div style={{ height: 1, background: colors.ink, marginTop: 4 }} />
    <div style={{ display: "flex", justifyContent: "space-between", marginTop: 26, ...mono, fontSize: 26, color: "#3a3a3a", letterSpacing: 2 }}>
      <div>{re}</div>
      <div>{date}</div>
    </div>
    <div style={{ display: "flex", flexDirection: "column", gap: 14, marginTop: 30 }}>
      {[1, 0.95, 0.7].map((wd, j) => (
        <div key={j} style={{ height: 12, width: `${wd * 100}%`, background: "#cfc8b4" }} />
      ))}
    </div>
    <div style={{ position: "relative", marginTop: 26, display: "inline-block", fontFamily: fonts.serif, fontWeight: 700, fontSize: 48, color: colors.ink, padding: "2px 8px" }}>
      <div style={{ position: "absolute", left: 0, top: 6, bottom: 4, width: `${cl(hi) * 100}%`, background: "rgba(242,201,76,0.75)" }} />
      <span style={{ position: "relative" }}>{line}</span>
    </div>
    <div style={{ display: "flex", flexDirection: "column", gap: 14, marginTop: 26 }}>
      {[0.9, 0.5].map((wd, j) => (
        <div key={j} style={{ height: 12, width: `${wd * 100}%`, background: "#cfc8b4" }} />
      ))}
    </div>
    <div style={{ marginTop: 34, ...mono, fontSize: 24, color: "#3a3a3a", letterSpacing: 3 }}>BUILDING OFFICIAL</div>
  </div>
);

/** Envelope addressed to the city building department, with a postmark year; slides in from the left with p. */
export const Envelope: React.FC<{ p?: number; x?: number; y?: number; year?: string; to?: [string, string]; rot?: number }> = ({ p = 1, x = 960, y = 440, year = "2009", to = ["CITY BUILDING DEPARTMENT", "SAN FRANCISCO, CALIF."], rot = -3 }) => (
  <Layer x={lerp(x - 1200, x, cl(p))} y={y} opacity={cl(p * 2)}>
    <g transform={`rotate(${rot})`}>
      <rect x={-460} y={-260} width={920} height={520} fill="#efe6cf" stroke={OUT} strokeWidth={4} />
      <path d="M -460 -260 L 0 40 L 460 -260" fill="none" stroke="#bfb291" strokeWidth={4} />
      <rect x={300} y={-230} width={120} height={140} fill="#c94a3a" stroke={OUT} strokeWidth={3} strokeDasharray="6 4" />
      <g transform="translate(170 -150)">
        <circle r={90} fill="none" stroke="#2b2b5a" strokeWidth={5} opacity={0.8} />
        <Tx x={0} y={-22} size={17} color="#2b2b5a">
          S.F., CALIF.
        </Tx>
        <Tx x={0} y={30} size={40} color="#2b2b5a">
          {year}
        </Tx>
        {[0, 1, 2].map((i) => (
          <path key={i} d={`M 100 ${-30 + i * 30} q 30 -12 60 0 t 60 0 t 60 0`} fill="none" stroke="#2b2b5a" strokeWidth={4} opacity={0.8} />
        ))}
      </g>
      <Tx x={-60} y={100} size={36} color={colors.ink} ls={2}>
        {to[0]}
      </Tx>
      <Tx x={-60} y={150} size={30} color={colors.ink} ls={2}>
        {to[1]}
      </Tx>
    </g>
  </Layer>
);

// =====================================================================
// Title, end card, like and subscribe
// =====================================================================

/** Parchment title card over a backdrop (children render behind; defaults to the navy grid). */
export const MtTitleCard: React.FC<{ from?: number; title?: [string, string]; children?: React.ReactNode }> = ({ from = 2, title = ["THE LUXURY SKYSCRAPER", "THAT'S SLOWLY SINKING"], children }) => (
  <AbsoluteFill>
    {children ?? <Navy />}
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
      <ParchmentCard from={from} style={{ padding: "38px 80px", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 104, color: colors.ink, letterSpacing: 4, lineHeight: 1.04, whiteSpace: "nowrap" }}>{title[0]}</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 104, color: colors.ink, letterSpacing: 4, lineHeight: 1.04, whiteSpace: "nowrap" }}>{title[1]}</div>
      </ParchmentCard>
    </AbsoluteFill>
  </AbsoluteFill>
);

/**
 * End card: three lines appear at their frames (THE MILLENNIUM TOWER · SAN FRANCISCO · SETTLING SINCE 2006),
 * THANKS FOR WATCHING at `thanks`, all text fades at `out`, leaving the backdrop (children) quiet for the
 * 20-s end screen; the whole frame fades to black over the last 60 frames before `end`.
 */
export const MtEndCard: React.FC<{ f: number; at: [number, number, number]; thanks: number; out: number; end: number; children?: React.ReactNode }> = ({ f, at, thanks, out, end, children }) => {
  const o = interpolate(f, [out, out + 40], [1, 0], C);
  const r = (a: number) => interpolate(f, [a - 2, a + 12], [0, 1], C);
  return (
    <AbsoluteFill style={{ opacity: interpolate(f, [end - 70, end - 10], [1, 0], C) }}>
      {children ?? <Navy />}
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.35)", opacity: 1 - o }} />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 140, opacity: o }}>
        <div style={{ opacity: r(at[0]), scale: String(0.94 + 0.06 * r(at[0])) }}>
          <ParchmentCard style={{ padding: "26px 80px", textAlign: "center" }}>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, color: colors.ink, letterSpacing: 4, whiteSpace: "nowrap" }}>THE MILLENNIUM TOWER</div>
          </ParchmentCard>
        </div>
        <div style={{ ...mono, fontSize: 44, color: colors.white, letterSpacing: 8, marginTop: 40, opacity: r(at[1]), textShadow: "0 4px 18px rgba(0,0,0,0.6)" }}>SAN FRANCISCO</div>
        <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 700, fontSize: 60, color: colors.gold, marginTop: 24, opacity: r(at[2]), textShadow: "0 4px 18px rgba(0,0,0,0.6)" }}>Settling since 2006</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, color: colors.white, marginTop: 50, opacity: r(thanks), textShadow: "0 4px 18px rgba(0,0,0,0.6)" }}>THANKS FOR WATCHING</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * Like-and-subscribe card (the latest videos' pattern: gimli's LikeSubscribe on the navy grid).
 * Mid-video: g = f + shotByNumber(53).from - REMIND_FROM, clicks default to remindClicks().
 * End (S144): pass clicks from cues, e.g. [at(144, "S181:like"), at(144, "S181:subscribe"), at(144, "S182:helps")]; end card: at = S183, S184, S185, thanks = S186.
 */
export const MtLikeSubscribe: React.FC<{ g: number; clicks?: [number, number, number]; title?: string; dur?: number; f?: number }> = ({ g, clicks, title = "LIKING THIS VIDEO?", dur, f }) => (
  <Navy>
    <AbsoluteFill style={{ opacity: dur !== undefined && f !== undefined ? interpolate(f, [dur - 10, dur], [1, 0], C) : 1 }}>
      <LikeSubscribe g={g} clicks={clicks ?? remindClicks()} title={title} />
    </AbsoluteFill>
  </Navy>
);
