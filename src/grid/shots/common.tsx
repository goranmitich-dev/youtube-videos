import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { LIGHTS, NEIGHBOR_PATHS, project, TEXAS_PATH, US_PATH, WEST_PATH } from "../map";
import { colors, fonts } from "../theme";
import { clamp, useEnter } from "../ui";

/** Duration of shot n (until the next shot starts). */
export const shotLen = (n: number) => shotByNumber(n).durationInFrames;
/** Cue as a frame local to shot n. */
export const at = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;

/** Kinetic text that types in, one character every `cps` frames. */
export const Typewriter: React.FC<{ text: string; from?: number; perChar?: number; style?: React.CSSProperties }> = ({ text, from = 0, perChar = 1.6, style }) => {
  const f = useCurrentFrame();
  const n = clamp(Math.floor((f - from) / perChar), 0, text.length);
  const cursorOn = f >= from && Math.floor(f / 12) % 2 === 0 && n < text.length;
  return (
    <div style={{ fontFamily: fonts.mono, fontWeight: 600, whiteSpace: "pre", ...style }}>
      <span>{text.slice(0, n)}</span>
      <span style={{ opacity: 0 }}>{text.slice(n)}</span>
      <span style={{ position: "relative", opacity: cursorOn ? 1 : 0, marginLeft: -0.6 + "em" }}>▌</span>
    </div>
  );
};

/** Bold monospace caption-style label used on maps and explainers. */
export const Tag: React.FC<{ children: React.ReactNode; from?: number; color?: string; size?: number; style?: React.CSSProperties }> = ({
  children,
  from = 0,
  color = colors.white,
  size = 44,
  style,
}) => {
  const p = useEnter(from);
  return (
    <div
      style={{
        fontFamily: fonts.mono,
        fontWeight: 600,
        fontSize: size,
        letterSpacing: size * 0.08,
        color,
        background: "rgba(0,0,0,0.72)",
        border: "1px solid rgba(255,255,255,0.22)",
        padding: `${size * 0.2}px ${size * 0.5}px`,
        opacity: p,
        translate: `0px ${interpolate(p, [0, 1], [16, 0])}px`,
        whiteSpace: "nowrap",
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* US map                                                              */
/* ------------------------------------------------------------------ */

export const USMap: React.FC<{
  /** 0..1 stroke draw-on of the outline */
  draw?: number;
  land?: string;
  /** opacity of each interconnection fill */
  west?: number;
  texas?: number;
  east?: number;
  eastColor?: string;
  children?: React.ReactNode;
  showNeighbors?: boolean;
}> = ({ draw = 1, land = colors.land, west = 0, texas = 0, east = 0, eastColor = colors.east, children, showNeighbors = true }) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
    <defs>
      <clipPath id="us-clip">
        <path d={US_PATH} />
      </clipPath>
    </defs>
    {showNeighbors ? NEIGHBOR_PATHS.map((d, i) => <path key={i} d={d} fill="#121b33" stroke="#24345c" strokeWidth={1.5} />) : null}
    <path d={US_PATH} fill={land} opacity={clamp(draw * 1.4 - 0.4)} />
    <g clipPath="url(#us-clip)">
      {east > 0 ? <rect width={1920} height={1080} fill={eastColor} opacity={east} /> : null}
      {east > 0 ? <path d={WEST_PATH} fill={land} /> : null}
      {east > 0 ? <path d={TEXAS_PATH} fill={land} /> : null}
      {west > 0 ? <path d={WEST_PATH} fill={colors.west} opacity={west} /> : null}
      {texas > 0 ? <path d={TEXAS_PATH} fill={colors.texas} opacity={texas} /> : null}
    </g>
    <path d={US_PATH} fill="none" stroke={colors.landEdge} strokeWidth={2.5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
    {children}
  </svg>
);

/** City lights; `on(light)` returns 0..1. */
export const NightLights: React.FC<{ on?: (l: (typeof LIGHTS)[number]) => number }> = ({ on = () => 1 }) => (
  <g>
    <defs>
      <filter id="lightBlur" x="-50%" y="-50%" width="200%" height="200%">
        <feGaussianBlur stdDeviation="3" />
      </filter>
    </defs>
    <g filter="url(#lightBlur)">
      {LIGHTS.map((l, i) => {
        const o = on(l);
        return o > 0 ? <circle key={i} cx={l.x} cy={l.y} r={l.r * 2.4} fill="#ffb347" opacity={0.55 * o} /> : null;
      })}
    </g>
    {LIGHTS.map((l, i) => {
      const o = on(l);
      return o > 0 ? <circle key={i} cx={l.x} cy={l.y} r={l.r * 0.8} fill="#ffe7b0" opacity={o} /> : null;
    })}
  </g>
);

/** Pulsing city pin at lon/lat. */
export const Pin: React.FC<{ lon: number; lat: number; from?: number; color?: string }> = ({ lon, lat, from = 0, color = colors.ice }) => {
  const f = useCurrentFrame();
  const [x, y] = project(lon, lat);
  const p = clamp((f - from) / 10);
  if (p <= 0) return null;
  const ring = ((f - from) % 40) / 40;
  return (
    <g>
      <circle cx={x} cy={y} r={14 + ring * 40} fill="none" stroke={color} strokeWidth={3} opacity={(1 - ring) * p} />
      <circle cx={x} cy={y} r={12 * p} fill={color} stroke="#fff" strokeWidth={3} />
    </g>
  );
};

/** A label box anchored above a lon/lat point (HTML overlay). */
export const MapLabel: React.FC<{ lon: number; lat: number; from?: number; dx?: number; dy?: number; children: React.ReactNode; color?: string }> = ({
  lon,
  lat,
  from = 0,
  dx = 0,
  dy = -80,
  children,
  color,
}) => {
  const [x, y] = project(lon, lat);
  return (
    <div style={{ position: "absolute", left: x + dx, top: y + dy, translate: "-50% -50%" }}>
      <Tag from={from} color={color} size={40}>
        {children}
      </Tag>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* Icons                                                               */
/* ------------------------------------------------------------------ */

export const PlantIcon: React.FC<{ size?: number; steam?: boolean }> = ({ size = 220, steam = true }) => {
  const f = useCurrentFrame();
  return (
    <svg width={size} height={size} viewBox="0 0 200 200">
      {steam
        ? [0, 1].map((i) => {
            const t = ((f + i * 30) % 60) / 60;
            return <circle key={i} cx={60 + t * 14} cy={40 - t * 34} r={14 + t * 16} fill="#e8eef5" opacity={0.6 * (1 - t)} />;
          })
        : null}
      <path d="M40,190 L50,60 Q60,50 70,60 L80,190Z" fill="#b9c2cf" stroke="#1a1a1a" strokeWidth={5} />
      <rect x={90} y={110} width={100} height={80} fill="#8794a8" stroke="#1a1a1a" strokeWidth={5} />
      <rect x={125} y={70} width={22} height={40} fill="#6a768a" stroke="#1a1a1a" strokeWidth={5} />
      <rect x={105} y={130} width={20} height={20} fill={colors.window} />
      <rect x={150} y={130} width={20} height={20} fill={colors.window} />
    </svg>
  );
};

export const HouseIcon: React.FC<{ size?: number; lit?: number }> = ({ size = 200, lit = 1 }) => (
  <svg width={size} height={size} viewBox="0 0 200 200">
    <rect x={35} y={95} width={130} height={95} fill="#4a5670" stroke="#1a1a1a" strokeWidth={5} />
    <polygon points="20,100 100,30 180,100" fill="#2c3344" stroke="#1a1a1a" strokeWidth={5} />
    <polygon points="20,100 100,30 180,100 165,96 100,44 35,96" fill={colors.snow} />
    <rect x={55} y={115} width={40} height={36} fill={colors.windowDark} stroke="#1a1a1a" strokeWidth={4} />
    <rect x={55} y={115} width={40} height={36} fill={colors.window} opacity={lit} />
    <rect x={115} y={130} width={32} height={60} fill="#1a1414" stroke="#1a1a1a" strokeWidth={4} />
  </svg>
);

export const BatteryIcon: React.FC<{ size?: number; level?: number }> = ({ size = 160, level = 0.15 }) => (
  <svg width={size} height={size * 0.6} viewBox="0 0 200 120">
    <rect x={10} y={10} width={165} height={100} rx={12} fill="#0e1528" stroke={colors.white} strokeWidth={7} />
    <rect x={178} y={40} width={14} height={40} rx={4} fill={colors.white} />
    <rect x={22} y={22} width={141 * level} height={76} rx={6} fill={colors.hzRed} />
  </svg>
);

/** A wire between two points with gold dashes flowing along it. */
export const PowerLine: React.FC<{ x1: number; y1: number; x2: number; y2: number; flow?: number; color?: string; width?: number }> = ({
  x1,
  y1,
  x2,
  y2,
  flow = 1,
  color = colors.gold,
  width = 8,
}) => {
  const f = useCurrentFrame();
  return (
    <g>
      <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="#3a4766" strokeWidth={width} strokeLinecap="round" />
      <line
        x1={x1}
        y1={y1}
        x2={x2}
        y2={y2}
        stroke={color}
        strokeWidth={width}
        strokeLinecap="round"
        strokeDasharray="26 22"
        strokeDashoffset={-f * 4 * flow}
        opacity={flow > 0 ? 1 : 0}
      />
    </g>
  );
};

/* ------------------------------------------------------------------ */
/* Balance scale                                                       */
/* ------------------------------------------------------------------ */

/** SUPPLY (plants, left) vs DEMAND (homes, right). `tilt` in degrees: positive drops the left pan. */
export const BalanceScale: React.FC<{ tilt: number; supply: number; demand: number; y?: number }> = ({ tilt, supply, demand, y = 470 }) => {
  const cx = 960;
  const arm = 470;
  const rad = (tilt * Math.PI) / 180;
  const lx = cx - arm * Math.cos(rad);
  const ly = y + arm * Math.sin(rad);
  const rx = cx + arm * Math.cos(rad);
  const ry = y - arm * Math.sin(rad);
  const pan = (px: number, py: number, label: string, count: number, kind: "plant" | "house", color: string) => (
    <g>
      <line x1={px} y1={py} x2={px - 120} y2={py + 150} stroke={colors.white} strokeWidth={3} />
      <line x1={px} y1={py} x2={px + 120} y2={py + 150} stroke={colors.white} strokeWidth={3} />
      <path d={`M${px - 150},${py + 150} L${px + 150},${py + 150} Q${px},${py + 210} ${px - 150},${py + 150}Z`} fill="#2a3656" stroke={colors.white} strokeWidth={4} />
      {Array.from({ length: Math.ceil(count) }, (_, i) => {
        const col = i % 4;
        const row = Math.floor(i / 4);
        // the last weight may be partial: it drops in from above (or lifts out) and fades
        const p = Math.min(1, count - i);
        const drop = (1 - p) * (1 - p) * 90;
        return (
          <g key={i} transform={`translate(${px - 112 + col * 58}, ${py + 98 - row * 52 - drop})`} opacity={Math.min(1, p * 1.6)}>
            {kind === "plant" ? (
              <g>
                <rect x={0} y={14} width={48} height={36} fill={color} stroke="#1a1a1a" strokeWidth={3} />
                <rect x={6} y={0} width={12} height={20} fill={color} stroke="#1a1a1a" strokeWidth={3} />
              </g>
            ) : (
              <g>
                <rect x={4} y={22} width={40} height={28} fill={color} stroke="#1a1a1a" strokeWidth={3} />
                <polygon points="0,24 24,2 48,24" fill={color} stroke="#1a1a1a" strokeWidth={3} />
              </g>
            )}
          </g>
        );
      })}
      <text x={px} y={py + 260} textAnchor="middle" fill={color} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={46} letterSpacing={4}>
        {label}
      </text>
    </g>
  );
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <polygon points={`${cx - 70},${y + 420} ${cx + 70},${y + 420} ${cx + 14},${y} ${cx - 14},${y}`} fill="#3a4766" stroke={colors.white} strokeWidth={3} />
      <line x1={lx} y1={ly} x2={rx} y2={ry} stroke={colors.white} strokeWidth={12} strokeLinecap="round" />
      <circle cx={cx} cy={y} r={20} fill={colors.gold} stroke="#1a1a1a" strokeWidth={4} />
      {pan(lx, ly, "SUPPLY", supply, "plant", "#9aa6ba")}
      {pan(rx, ry, "DEMAND", demand, "house", colors.window)}
    </svg>
  );
};

export const Center: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", ...style }}>{children}</AbsoluteFill>
);

/**
 * Smooth 0→1 step for the balance scale: a gently damped spring (small overshoot,
 * no jerk) starting at frame `at`.
 */
export const settle = (f: number, at: number, frames = 40) =>
  f <= at ? 0 : spring({ frame: f - at, fps: 30, config: { damping: 16, stiffness: 70, mass: 1.2 }, durationInFrames: frames });

/** Weight count that eases from `a` to `b` starting at frame `at` (for drop-ins and lift-outs). */
export const weights = (f: number, a: number, b: number, at: number, frames = 16) =>
  a + (b - a) * interpolate(f, [at, at + frames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
