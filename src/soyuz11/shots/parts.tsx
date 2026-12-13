import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { colors, fonts } from "../theme";
import { ramp } from "./common";

export { Checklist, Calendar, QuoteCard, Stamp } from "../../surfside/shots/cards";

export const OUT = "#14161c";
export const INK = "#e9f1fb";
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;

/** Dark navy backdrop with a faint grid, for the 2D diagram cards. */
export const Navy: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill
    style={{
      background: "radial-gradient(ellipse at 50% 42%, #18254a 0%, #070b18 78%)",
    }}
  >
    <AbsoluteFill
      style={{
        backgroundImage: "linear-gradient(rgba(233,241,251,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(233,241,251,0.05) 1px, transparent 1px)",
        backgroundSize: "60px 60px",
      }}
    />
    {children}
  </AbsoluteFill>
);

/** Text line that gets struck through in red at `at` (p of the strike 0..1). */
export const Struck: React.FC<{ text: string; strike: number; x?: number; y: number; size?: number; color?: string; p?: number }> = ({ text, strike, x = 960, y, size = 80, color = INK, p = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, ...mono, fontSize: size, letterSpacing: 4, color, whiteSpace: "nowrap" }}>
    {text}
    <div style={{ position: "absolute", left: -12, top: "52%", height: size * 0.09, width: `calc(${strike * 100}% + ${24 * strike}px)`, background: colors.redBright, rotate: "-2deg" }} />
  </div>
);

/** Big mono headline (for kinetic cards). */
export const Big: React.FC<{ text: React.ReactNode; y?: number; x?: number; size?: number; color?: string; p?: number; serif?: boolean }> = ({ text, y = 540, x = 960, size = 110, color = INK, p = 1, serif }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: `-50% ${-50 + (1 - p) * 20}%`, opacity: p, fontFamily: serif ? fonts.serif : fonts.mono, fontWeight: serif ? 700 : 600, fontSize: size, letterSpacing: serif ? 2 : 6, color, whiteSpace: "nowrap", textAlign: "center", lineHeight: 1.1 }}>
    {text}
  </div>
);

/** A check (green) or a cross (red) mark, drawn in. */
export const Mark: React.FC<{ kind: "check" | "cross"; x: number; y: number; s?: number; p: number }> = ({ kind, x, y, s = 1, p }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
    <g transform={`translate(${x} ${y}) scale(${s})`} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeWidth={16}>
      {kind === "check" ? (
        <path d="M -40 0 L -12 28 L 44 -36" stroke={colors.ok} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
      ) : (
        <>
          <path d="M -36 -36 L 36 36" stroke={colors.redBright} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.min(1, p * 2)} />
          <path d="M 36 -36 L -36 36" stroke={colors.redBright} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.max(0, p * 2 - 1)} />
        </>
      )}
    </g>
  </svg>
);

// ---------- Descent module cross-section ----------

/** Geometry of the cutaway (screen px). Bell: shield at the bottom, narrow at the top. */
export const CAP = { cx: 960, base: 800, w: 640, top: 280 };
/** Couch x offsets from CAP.cx. Shifted left: a couch's back rest leans right, and centered couches poked through the right wall. */
export const SEAT_DX3 = [-200, -35, 130];
export const SEAT_DX2 = [-140, 80];
export const VALVES: [number, number][] = [
  [CAP.cx - 210, 742],
  [CAP.cx + 120, 742],
];

export type CapsuleCutProps = {
  p?: number;
  /** Number of couches drawn (3, or 2 after the redesign). */
  seats?: number;
  /** Couch glow (gold) and dimming to gray (0..1 each seat). */
  seatGold?: number;
  seatDim?: [number, number, number];
  /** Flight suit (0..1) or pressure suit (0..1) on the couches. */
  suits?: number;
  pressure?: number;
  /** Valves: shown (0..1), open (0..1), highlight (0..1). */
  valves?: number;
  valveOpen?: number;
  valveHi?: number;
  /** Air flow arrows: +1 in, -1 out, magnitude 0..1. */
  air?: number;
  /** Air haze inside (0..1), for the pressure falling. */
  cabinAir?: number;
  /** Shock ring from the separation plane (0..1). */
  shock?: number;
  /** Gold marker by the valve (0..1). */
  marker?: number;
  /** Highlight the hull outline in green (sealed) or red. */
  hull?: "green" | "red" | null;
  hullP?: number;
  /** Second barrier (dashed suit outline) 0..1, and whether it's missing (red). */
  barrier?: number;
  scale?: number;
  x?: number;
  y?: number;
  f?: number;
  children?: React.ReactNode;
};

const bellPath = () => {
  const { cx, base, w, top } = CAP;
  const hw = w / 2;
  const tw = hw * 0.62;
  const shoulder = top + 120;
  return `M ${cx - hw} ${base} L ${cx - tw} ${shoulder} Q ${cx - tw} ${top} ${cx} ${top} Q ${cx + tw} ${top} ${cx + tw} ${shoulder} L ${cx + hw} ${base} Z`;
};

const Couch: React.FC<{ x: number; y: number; gold: number; dim: number; suit: number; pressure: number; s?: number }> = ({ x, y, gold, dim, suit, pressure, s = 1 }) => {
  const col = interpolate(dim, [0, 1], [0, 1]);
  const fill = gold > 0 ? `rgba(212,162,58,${0.35 + 0.55 * gold * (1 - col)})` : "rgba(233,241,251,0.12)";
  const stroke = col > 0.5 ? "#8a8f99" : gold > 0 ? colors.gold : INK;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {/* reclined couch: seat pan, back rest, head rest */}
      <path d="M -70 40 L 40 40 L 70 -10 L 90 -120 L 60 -126 L 40 -20 L -60 -20 Z" fill={fill} stroke={stroke} strokeWidth={5} strokeLinejoin="round" />
      {suit > 0 ? (
        <g opacity={suit}>
          <path d="M -50 18 L 30 18 L 52 -16 L 66 -96" fill="none" stroke="#8b95a8" strokeWidth={22} strokeLinecap="round" />
          <circle cx={74} cy={-112} r={16} fill="none" stroke="#8b95a8" strokeWidth={6} />
        </g>
      ) : null}
      {pressure > 0 ? (
        <g opacity={pressure}>
          <path d="M -54 16 L 30 16 L 54 -18 L 68 -96" fill="none" stroke="#f1f1ec" strokeWidth={30} strokeLinecap="round" />
          <circle cx={76} cy={-114} r={26} fill="#f1f1ec" stroke={OUT} strokeWidth={4} />
          <circle cx={80} cy={-114} r={14} fill="#2b3a55" />
          <path d="M 40 -40 Q 0 -60 -10 -10" fill="none" stroke="#3a6fd8" strokeWidth={6} />
        </g>
      ) : null}
    </g>
  );
};

export const CapsuleCut: React.FC<CapsuleCutProps> = ({
  p = 1,
  seats = 3,
  seatGold = 0,
  seatDim = [0, 0, 0],
  suits = 0,
  pressure = 0,
  valves = 0,
  valveOpen = 0,
  valveHi = 0,
  air = 0,
  cabinAir = 0,
  shock = 0,
  marker = 0,
  hull = null,
  hullP = 0,
  barrier = 0,
  scale = 1,
  x = 0,
  y = 0,
  f = 0,
  children,
}) => {
  const { cx, base, w, top } = CAP;
  const hullColor = hull === "green" ? colors.ok : hull === "red" ? colors.redBright : INK;
  const seatXs = (seats === 3 ? SEAT_DX3 : SEAT_DX2).map((d) => cx + d);
  const arrows = Array.from({ length: 4 }, (_, i) => i);
  return (
    <AbsoluteFill style={{ opacity: p, transform: `translate(${x}px, ${y}px) scale(${scale})`, transformOrigin: `${cx}px ${(base + top) / 2}px` }}>
      <svg width={1920} height={1080} style={{ position: "absolute", overflow: "visible" }}>
        <defs>
          <clipPath id="bell">
            <path d={bellPath()} />
          </clipPath>
        </defs>
        {/* cabin air */}
        <path d={bellPath()} fill={`rgba(111,182,255,${0.05 + 0.18 * cabinAir})`} />
        {/* second barrier (suit) outline */}
        {barrier > 0 ? (
          <path d={bellPath()} transform={`translate(${cx} ${(base + top) / 2}) scale(0.86) translate(${-cx} ${-(base + top) / 2})`} fill="none" stroke={colors.redBright} strokeWidth={5} strokeDasharray="18 14" opacity={barrier} />
        ) : null}
        {/* heat shield */}
        <rect x={cx - w / 2 - 6} y={base} width={w + 12} height={26} rx={6} fill={colors.shield} stroke={OUT} strokeWidth={4} />
        {/* hull */}
        <path d={bellPath()} fill="none" stroke={hullColor} strokeWidth={10 + 6 * hullP} strokeLinejoin="round" opacity={0.9} />
        {hull ? <path d={bellPath()} fill="none" stroke={hullColor} strokeWidth={26} opacity={0.25 * hullP} /> : null}
        {/* hatch on top */}
        <rect x={cx - 70} y={top - 12} width={140} height={16} rx={4} fill={INK} opacity={0.6} />
        {/* couches */}
        {seatXs.map((sx, i) => (
          <Couch key={i} x={sx} y={base - 120} gold={seatGold} dim={seatDim[i] ?? 0} suit={suits} pressure={pressure} />
        ))}
        {/* valves under the couches */}
        {valves > 0
          ? VALVES.map(([vx, vy], i) => {
              const hi = valveHi * (i === 0 ? 1 : 0.25);
              const open = i === 0 ? valveOpen : 0;
              return (
                <g key={i} opacity={valves} transform={`translate(${vx} ${vy})`}>
                  {hi > 0 ? <circle r={38} fill={colors.gold} opacity={0.3 * hi} /> : null}
                  <circle r={20} fill="#2a3048" stroke={hi > 0.5 ? colors.gold : INK} strokeWidth={5} />
                  <line x1={-16} y1={0} x2={16} y2={0} stroke={open > 0.5 ? colors.redBright : colors.ok} strokeWidth={6} transform={`rotate(${open * 90})`} />
                </g>
              );
            })
          : null}
        {/* air arrows through the valve */}
        {air !== 0
          ? arrows.map((i) => {
              const [vx, vy] = VALVES[0];
              const t = ((f / 24 + i / arrows.length) % 1 + 1) % 1;
              const dir = air > 0 ? 1 : -1;
              // out: from inside the cabin, through the valve, out the bottom-left
              const sx = vx + 140 * dir * -1 * (1 - t) * 0;
              const ax = dir > 0 ? vx - 260 + t * 240 : vx + 40 - t * 300;
              const ay = dir > 0 ? vy + 120 - t * 110 : vy - 60 + t * 200;
              return (
                <g key={i} opacity={Math.abs(air) * Math.sin(t * Math.PI)} transform={`translate(${ax + sx} ${ay}) rotate(${dir > 0 ? -25 : 125})`}>
                  <path d="M -30 0 L 18 0 M 6 -12 L 22 0 L 6 12" fill="none" stroke={dir > 0 ? colors.air : colors.redBright} strokeWidth={7} strokeLinecap="round" />
                </g>
              );
            })
          : null}
        {/* shock ring from the base */}
        {shock > 0 && shock < 1 ? (
          <g clipPath="url(#bell)">
            <circle cx={cx} cy={base + 30} r={40 + shock * 560} fill="none" stroke={colors.gold} strokeWidth={14 * (1 - shock) + 2} opacity={1 - shock} />
          </g>
        ) : null}
        {/* marker by the valve */}
        {marker > 0 ? (
          <g transform={`translate(${VALVES[0][0] + 62} ${VALVES[0][1] - 6})`} opacity={marker}>
            <circle r={18 + 6 * marker} fill="none" stroke={colors.gold} strokeWidth={5} />
            <circle r={8} fill={colors.gold} />
          </g>
        ) : null}
      </svg>
      {children}
    </AbsoluteFill>
  );
};

// ---------- Mission profile: orbit → burn → separation → entry → parachute ----------

export const PROFILE = { x0: 180, x1: 1690, yOrbit: 300, yGround: 860 };
/** Path from orbit to the ground; t 0..1 → screen point. */
export const profilePoint = (t: number): [number, number] => {
  const { x0, x1, yOrbit, yGround } = PROFILE;
  const x = x0 + (x1 - x0) * t;
  // flat in orbit until 0.18, then a curve down that steepens
  const d = Math.max(0, (t - 0.18) / 0.82);
  const y = yOrbit + (yGround - yOrbit) * Math.pow(d, 1.7);
  return [x, y];
};
export const STAGES = { burn: 0.2, sep: 0.42, entry: 0.62, chute: 0.86, land: 1 };

export const Profile: React.FC<{
  draw?: number;
  marker?: number | null;
  labels?: Partial<Record<keyof typeof STAGES, number>>;
  red?: [number, number] | null;
  redP?: number;
  green?: number;
  valve?: { at: number; open: number; p: number } | null;
  bolts?: number;
  blackout?: number;
  radioCut?: number;
}> = ({ draw = 1, marker = null, labels = {}, red = null, redP = 0, green = 0, valve = null, bolts = 0, blackout = 0, radioCut = 0 }) => {
  const N = 120;
  const pts = Array.from({ length: N + 1 }, (_, i) => profilePoint((i / N) * draw));
  const d = pts.map(([x, y], i) => `${i ? "L" : "M"} ${x} ${y}`).join(" ");
  const seg = (a: number, b: number) =>
    Array.from({ length: 41 }, (_, i) => profilePoint(a + ((b - a) * i) / 40))
      .map(([x, y], i) => `${i ? "L" : "M"} ${x} ${y}`)
      .join(" ");
  const names: Record<keyof typeof STAGES, string> = { burn: "DEORBIT BURN", sep: "SEPARATION", entry: "ENTRY", chute: "PARACHUTE", land: "LANDING" };
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      {/* Earth's surface and the atmosphere band */}
      <path d={`M 0 ${PROFILE.yGround + 20} Q 960 ${PROFILE.yGround - 40} 1920 ${PROFILE.yGround + 20} L 1920 1080 L 0 1080 Z`} fill="#22384f" />
      <path d={`M 0 ${PROFILE.yGround - 210} Q 960 ${PROFILE.yGround - 270} 1920 ${PROFILE.yGround - 210}`} fill="none" stroke={colors.air} strokeWidth={3} strokeDasharray="10 12" opacity={0.6} />
      <text x={70} y={PROFILE.yGround - 228} fontFamily={fonts.mono} fontWeight={600} fontSize={24} fill={colors.air} opacity={0.8} letterSpacing={3}>
        TOP OF THE ATMOSPHERE
      </text>
      {blackout > 0 ? (
        <g opacity={blackout}>
          <path d={seg(0.6, 0.76)} fill="none" stroke="#8a8f99" strokeWidth={26} opacity={0.5} />
          <text x={profilePoint(0.68)[0] + 30} y={profilePoint(0.68)[1] - 30} fontFamily={fonts.mono} fontWeight={600} fontSize={26} fill="#b9bfca" letterSpacing={2}>
            NORMAL RADIO BLACKOUT
          </text>
        </g>
      ) : null}
      <path d={d} fill="none" stroke={INK} strokeWidth={6} strokeDasharray="2 0" />
      {green > 0 ? <path d={seg(0, 1)} fill="none" stroke={colors.ok} strokeWidth={10} opacity={green} /> : null}
      {red ? <path d={seg(red[0], red[0] + (red[1] - red[0]) * Math.min(1, redP * 1.4))} fill="none" stroke={colors.redBright} strokeWidth={16} opacity={Math.min(1, redP * 2)} /> : null}
      {radioCut > 0 ? (
        <g opacity={radioCut}>
          {[0, 1, 2].map((i) => {
            const [x, y] = profilePoint(0.05 + i * 0.12);
            return <path key={i} d={`M ${x - 40} ${y + 50} q 20 -24 40 0 q 20 24 40 0`} fill="none" stroke={colors.ok} strokeWidth={5} />;
          })}
          {(() => {
            const [x, y] = profilePoint(STAGES.sep);
            return <path d={`M ${x - 20} ${y + 24} L ${x + 20} ${y + 64} M ${x + 20} ${y + 24} L ${x - 20} ${y + 64}`} stroke={colors.redBright} strokeWidth={8} />;
          })()}
        </g>
      ) : null}
      {(Object.keys(STAGES) as (keyof typeof STAGES)[]).map((k) => {
        const q = labels[k] ?? 0;
        if (q <= 0) return null;
        const [x, y] = profilePoint(STAGES[k]);
        const above = k === "burn" || k === "sep";
        const side = k === "chute" || k === "land"; // beside the point: above it the steep line runs through the text
        return (
          <g key={k} opacity={q}>
            <circle cx={x} cy={y} r={14} fill={k === "sep" && bolts > 0 ? colors.gold : INK} stroke={OUT} strokeWidth={3} />
            <text x={side ? x + 28 : x} y={side ? y + 10 : above ? y - 40 : y - 34} textAnchor={side ? "start" : "middle"} fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={INK} letterSpacing={2}>
              {names[k]}
            </text>
          </g>
        );
      })}
      {valve && valve.p > 0
        ? (() => {
            const [x, y] = profilePoint(valve.at);
            return (
              <g transform={`translate(${x} ${y + 60})`} opacity={valve.p}>
                <circle r={26} fill="#2a3048" stroke={valve.open > 0.5 ? colors.redBright : colors.ok} strokeWidth={6} />
                <line x1={-20} y1={0} x2={20} y2={0} stroke={valve.open > 0.5 ? colors.redBright : colors.ok} strokeWidth={7} transform={`rotate(${valve.open * 90})`} />
                <text y={64} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={24} fill={INK} letterSpacing={2}>
                  {valve.open > 0.5 ? "VALVE OPEN" : "VALVE SHUT"}
                </text>
              </g>
            );
          })()
        : null}
      {marker !== null
        ? (() => {
            const [x, y] = profilePoint(marker);
            return (
              <g transform={`translate(${x} ${y})`}>
                <circle r={22} fill={colors.gold} opacity={0.35} />
                <path d="M -14 10 L 0 -16 L 14 10 Z" fill={colors.gold} stroke={OUT} strokeWidth={3} />
              </g>
            );
          })()
        : null}
    </svg>
  );
};

// ---------- Bolt timing chart ----------

export const BoltChart: React.FC<{ staggered: number; together: number; p?: number }> = ({ staggered, together, p = 1 }) => {
  const x0 = 360;
  const x1 = 1560;
  const ys = [400, 560, 720];
  const plan = [0.25, 0.5, 0.75];
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
      <text x={x0} y={300} fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={INK} opacity={0.7} letterSpacing={3}>
        EXPLOSIVE BOLTS · FIRING TIME →
      </text>
      {ys.map((y, i) => {
        const planX = x0 + (x1 - x0) * plan[i];
        const realX = x0 + (x1 - x0) * 0.5;
        const x = planX + (realX - planX) * together;
        const h = 110 * Math.min(1, staggered * 3 - i);
        return (
          <g key={i}>
            <line x1={x0} y1={y} x2={x1} y2={y} stroke={INK} strokeWidth={4} opacity={0.5} />
            <text x={x0 - 30} y={y + 10} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={INK}>
              BOLT {i + 1}
            </text>
            {h > 0 ? <path d={`M ${x - 26} ${y} L ${x} ${y - h} L ${x + 26} ${y} Z`} fill={together > 0.5 ? colors.redBright : colors.gold} stroke={OUT} strokeWidth={3} /> : null}
          </g>
        );
      })}
      {together > 0.5 ? (
        <line x1={x0 + (x1 - x0) * 0.5} y1={250 + 80} x2={x0 + (x1 - x0) * 0.5} y2={760} stroke={colors.redBright} strokeWidth={4} strokeDasharray="12 10" opacity={(together - 0.5) * 2} />
      ) : null}
    </svg>
  );
};

// ---------- Dials and gauges ----------

/** Countdown dial: sweeps from 0 to `sec` of `max` seconds. */
export const Dial: React.FC<{ x: number; y: number; r?: number; t: number; max: number; label: string; color?: string; p?: number }> = ({ x, y, r = 200, t, max, label, color = colors.gold, p = 1 }) => {
  const a = Math.min(1, t / max) * Math.PI * 2;
  const ex = x + Math.sin(a) * r;
  const ey = y - Math.cos(a) * r;
  const large = a > Math.PI ? 1 : 0;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
      <circle cx={x} cy={y} r={r} fill="rgba(0,0,0,0.35)" stroke={INK} strokeWidth={6} opacity={0.8} />
      {a > 0.001 ? <path d={`M ${x} ${y} L ${x} ${y - r} A ${r} ${r} 0 ${large} 1 ${ex} ${ey} Z`} fill={color} opacity={0.55} /> : null}
      {Array.from({ length: 12 }, (_, i) => {
        const b = (i / 12) * Math.PI * 2;
        return <line key={i} x1={x + Math.sin(b) * (r - 18)} y1={y - Math.cos(b) * (r - 18)} x2={x + Math.sin(b) * r} y2={y - Math.cos(b) * r} stroke={INK} strokeWidth={4} />;
      })}
      <text x={x} y={y + 30} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={r * 0.42} fill={INK}>
        {Math.round(Math.min(t, max))}
      </text>
      <text x={x} y={y + r + 70} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={INK} letterSpacing={3}>
        {label}
      </text>
    </svg>
  );
};

/** Cabin pressure gauge: v 0..1 of normal. */
export const PressureGauge: React.FC<{ x: number; y: number; v: number; r?: number; p?: number }> = ({ x, y, v, r = 220, p = 1 }) => {
  const a0 = -Math.PI * 0.75;
  const a1 = Math.PI * 0.75;
  const a = a0 + (a1 - a0) * v;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
      <circle cx={x} cy={y} r={r} fill="#f1ede2" stroke={OUT} strokeWidth={10} />
      {Array.from({ length: 11 }, (_, i) => {
        const b = a0 + ((a1 - a0) * i) / 10;
        return <line key={i} x1={x + Math.sin(b) * (r - 34)} y1={y - Math.cos(b) * (r - 34)} x2={x + Math.sin(b) * (r - 12)} y2={y - Math.cos(b) * (r - 12)} stroke={OUT} strokeWidth={i % 5 ? 4 : 8} />;
      })}
      <path d={`M ${x + Math.sin(a0) * (r - 50)} ${y - Math.cos(a0) * (r - 50)} A ${r - 50} ${r - 50} 0 0 1 ${x + Math.sin(a0 + 0.5) * (r - 50)} ${y - Math.cos(a0 + 0.5) * (r - 50)}`} fill="none" stroke={colors.redBright} strokeWidth={14} />
      <text x={x} y={y + r + 60} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={INK} letterSpacing={3}>
        CABIN PRESSURE
      </text>
      <line x1={x} y1={y} x2={x + Math.sin(a) * (r - 40)} y2={y - Math.cos(a) * (r - 40)} stroke={colors.redBright} strokeWidth={10} strokeLinecap="round" />
      <circle cx={x} cy={y} r={18} fill={OUT} />
    </svg>
  );
};

// ---------- Crew cards ----------

/** Crew name card; optional portrait from the 1971 stamp. */
export const CrewCard: React.FC<{ name: string; role?: string; x: number; y: number; p?: number; gray?: number; w?: number; img?: string; tag?: string; tagP?: number; lift?: number }> = ({ name, role, x, y, p = 1, gray = 0, w = 470, img, tag, tagP = 0, lift = 0 }) => (
  <div style={{ position: "absolute", left: x, top: y - lift * 30, width: w, translate: `-50% ${-50 + (1 - p) * 30}%`, opacity: p, scale: String(1 + lift * 0.06), filter: gray ? `grayscale(${gray}) brightness(${1 - 0.35 * gray})` : undefined }}>
    <div style={{ background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "22px 26px", textAlign: "center" }}>
      {img ? <Img src={staticFile(img)} style={{ width: "100%", height: 300, objectFit: "cover", display: "block", marginBottom: 16, border: `3px solid ${OUT}` }} /> : null}
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 46, color: colors.ink, lineHeight: 1.05 }}>{name}</div>
      {role ? <div style={{ ...mono, fontSize: 22, color: "#5a4a30", letterSpacing: 3, marginTop: 8 }}>{role}</div> : null}
    </div>
    {tag ? (
      <div style={{ marginTop: 14, display: "flex", justifyContent: "center", opacity: tagP }}>
        <div style={{ ...mono, fontSize: 24, letterSpacing: 2, color: colors.ink, background: colors.gold, padding: "6px 14px" }}>{tag}</div>
      </div>
    ) : null}
  </div>
);

/** Spec sheet card (design document). */
export const SpecSheet: React.FC<{ title: string; rows: { k: string; v: string; hi?: number }[]; x?: number; y?: number; w?: number; p?: number }> = ({ title, rows, x = 960, y = 470, w = 1100, p = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", opacity: p, background: "#f4efe0", border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "30px 46px" }}>
    <div style={{ ...mono, fontSize: 26, color: "#5a4a30", letterSpacing: 4, borderBottom: `3px solid ${OUT}`, paddingBottom: 10, marginBottom: 12 }}>{title}</div>
    {rows.map((r, i) => (
      <div key={i} style={{ display: "flex", justifyContent: "space-between", ...mono, fontSize: 40, color: colors.ink, padding: "10px 12px", background: r.hi ? `rgba(212,162,58,${0.45 * r.hi})` : undefined }}>
        <span>{r.k}</span>
        <span>{r.v}</span>
      </div>
    ))}
  </div>
);

/** Simple gear (for the crew-as-machine beat). */
export const Gear: React.FC<{ x: number; y: number; r: number; rot: number; color?: string; teeth?: number; p?: number }> = ({ x, y, r, rot, color = colors.gold, teeth = 10, p = 1 }) => {
  const pts: string[] = [];
  for (let i = 0; i < teeth * 2; i++) {
    const a = (i / (teeth * 2)) * Math.PI * 2;
    const rr = i % 2 ? r : r * 1.18;
    const a2 = a + Math.PI / (teeth * 2);
    pts.push(`${Math.cos(a) * rr},${Math.sin(a) * rr}`, `${Math.cos(a2) * rr},${Math.sin(a2) * rr}`);
  }
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
      <g transform={`translate(${x} ${y}) rotate(${rot})`}>
        <polygon points={pts.join(" ")} fill={color} stroke={OUT} strokeWidth={5} />
        <circle r={r * 0.3} fill="#0b1329" stroke={OUT} strokeWidth={4} />
      </g>
    </svg>
  );
};

/** Pop-in progress helper (spring-like). */
export const usePop = (from: number) => useEnter(from, 200, 14);

/** Generic two-line card label under a diagram. */
export const Caption2: React.FC<{ text: string; y?: number; p?: number; color?: string; size?: number }> = ({ text, y = 700, p = 1, color = INK, size = 40 }) => (
  <div style={{ position: "absolute", left: 960, top: y, translate: "-50% -50%", opacity: p, ...mono, fontSize: size, letterSpacing: 4, color, whiteSpace: "nowrap" }}>{text}</div>
);

export const useF = () => useCurrentFrame();
export { C, ramp };
