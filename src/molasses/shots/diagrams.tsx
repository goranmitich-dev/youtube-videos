import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import { rand } from "../../gimli/three/toon";
import { colors, fonts } from "../theme";

const OUT = "#14161c";
const INK = "#e9f1fb";
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// ---------------------------------------------------------------------------------------------
// Tank side section (blueprint style). 90 ft wide × 50 ft tall: drawn 720 × 400 px.
// ---------------------------------------------------------------------------------------------

export const TS = { cx: 960, base: 860, w: 720, h: 400 };

export type TankSectionProps = {
  /** Liquid level, 0..1 of the height. */
  fill?: number;
  fillColor?: string;
  /** Warm layer on top (0..1 of the liquid), drawn orange. */
  warm?: number;
  /** Ruler on the left with 50 FT. */
  ruler?: number;
  /** Pressure triangle on the right wall (0..1 drawn). */
  pressure?: number;
  /** Hoop-tension arrows on both walls (0..1), longer toward the bottom. */
  hoops?: number;
  /** Highlight of the bottom ring. */
  bottomRing?: number;
  /** Manhole in the bottom ring (0..1). */
  manhole?: number;
  /** Crack running up from the base (0..1 of the height). */
  crack?: number;
  /** Base seam opening (0..1): a gap in the bottom-left wall. */
  open?: number;
  /** Drops at the seams (0..1). */
  drops?: number;
  /** Groan waves pulsing off the walls (phase in frames; undefined = none). */
  groan?: number;
  /** Bubbles rising (phase in frames). */
  bubbles?: number;
  /** Expansion arrows (0..1). */
  expand?: number;
  /** Wall darkens to paint brown (0..1). */
  paint?: number;
  /** Streaks on the wall (0..1). */
  streaks?: number;
  /** Overall drawing opacity. */
  p?: number;
  /** Uniform scale around the base center. */
  scale?: number;
  dx?: number;
  dy?: number;
  children?: React.ReactNode;
};

export const TankSection: React.FC<TankSectionProps> = ({
  fill = 0,
  fillColor = colors.molassesLight,
  warm = 0,
  ruler = 0,
  pressure = 0,
  hoops = 0,
  bottomRing = 0,
  manhole = 0,
  crack = 0,
  open = 0,
  drops = 0,
  groan,
  bubbles,
  expand = 0,
  paint = 0,
  streaks = 0,
  p = 1,
  scale = 1,
  dx = 0,
  dy = 0,
  children,
}) => {
  const { cx, base, w, h } = TS;
  const x0 = cx - w / 2;
  const x1 = cx + w / 2;
  const top = base - h;
  const lvl = base - h * fill;
  const ring = h / 7;
  const wallColor = paint > 0 ? interpolateColor("#8d949b", colors.paintBrown, paint) : INK;
  return (
    <AbsoluteFill style={{ opacity: p, transform: `translate(${dx}px, ${dy}px) scale(${scale})`, transformOrigin: `${cx}px ${base}px` }}>
      <svg width={1920} height={1080} style={{ position: "absolute", overflow: "visible" }}>
        <defs>
          <clipPath id="tankInside">
            <rect x={x0} y={top} width={w} height={h} />
          </clipPath>
        </defs>
        {/* ground line */}
        <line x1={x0 - 220} y1={base} x2={x1 + 220} y2={base} stroke={INK} strokeOpacity={0.5} strokeWidth={3} />
        {/* liquid */}
        {fill > 0 ? (
          <g clipPath="url(#tankInside)">
            <rect x={x0} y={lvl} width={w} height={base - lvl} fill={fillColor} />
            {warm > 0 ? <rect x={x0} y={lvl} width={w} height={(base - lvl) * warm} fill={colors.molassesWarm} /> : null}
            {bubbles !== undefined
              ? Array.from({ length: 14 }, (_, i) => {
                  const bx = x0 + 40 + rand(i + 5) * (w - 80);
                  const speed = 1.4 + rand(i + 9) * 1.2;
                  const yy = lvl + 20 + (((bubbles * speed + rand(i) * 300) % 300) / 300) * (base - lvl - 40);
                  const y = base - (yy - lvl);
                  return <circle key={i} cx={bx} cy={y} r={5 + rand(i + 2) * 6} fill="none" stroke="#f3c48a" strokeWidth={3} opacity={0.8} />;
                })
              : null}
          </g>
        ) : null}
        {/* wall streaks (outside face, drawn as dark runs on the wall band) */}
        {streaks > 0
          ? Array.from({ length: 9 }, (_, i) => {
              const sx = x0 + 60 + rand(i + 21) * (w - 120);
              const sy = top + ring * Math.ceil(1 + rand(i + 3) * 4);
              return <line key={i} x1={sx} y1={sy} x2={sx} y2={sy + streaks * (60 + rand(i) * 120)} stroke={colors.molasses} strokeWidth={8} strokeLinecap="round" opacity={0.9} />;
            })
          : null}
        {/* ring seams */}
        {Array.from({ length: 6 }, (_, i) => (
          <line key={i} x1={x0} y1={base - ring * (i + 1)} x2={x1} y2={base - ring * (i + 1)} stroke={wallColor} strokeOpacity={0.35} strokeWidth={2} strokeDasharray="10 8" />
        ))}
        {/* bottom ring highlight */}
        {bottomRing > 0 ? <rect x={x0} y={base - ring} width={w} height={ring} fill={colors.redBright} opacity={0.35 * bottomRing} /> : null}
        {/* walls and roof */}
        <path
          d={`M ${x0} ${base} L ${x0} ${top} L ${cx} ${top - 34} L ${x1} ${top} L ${x1} ${base}`}
          fill="none"
          stroke={wallColor}
          strokeWidth={8}
          strokeLinejoin="round"
          strokeDasharray={open > 0 ? `0.01 ${4 + 110 * open} 6000` : undefined}
        />
        {/* manhole: a 20 in. opening in the bottom ring (exaggerated for legibility) */}
        {manhole > 0 ? (
          <g opacity={manhole}>
            <rect x={cx - 150} y={base - ring + 12} width={300} height={ring - 24} fill="none" stroke="none" />
            <circle cx={cx - 120} cy={base - ring / 2} r={22} fill={colors.navy} stroke={colors.gold} strokeWidth={5} />
          </g>
        ) : null}
        {/* crack up from the base, left wall */}
        {crack > 0 ? (
          <path
            d={`M ${x0 + 4} ${base} L ${x0 + 18} ${base - h * 0.08} L ${x0 + 6} ${base - h * 0.16} L ${x0 + 22} ${base - h * 0.26} L ${x0 + 8} ${base - h * 0.36} L ${x0 + 20} ${base - h * 0.46}`}
            fill="none"
            stroke={colors.redBright}
            strokeWidth={7}
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray={400}
            strokeDashoffset={400 * (1 - crack)}
          />
        ) : null}
        {/* drops at the seams */}
        {drops > 0
          ? [0, 1, 2, 3].map((i) => {
              const side = i % 2 ? x1 : x0;
              const y = base - ring * (1 + i);
              const t = (drops * 3 + i * 0.37) % 1;
              return (
                <g key={i} opacity={Math.min(1, drops * 3)}>
                  <path d={`M ${side} ${y + t * 80} q -8 14 0 20 q 8 -6 0 -20 Z`} fill={colors.molassesWarm} />
                </g>
              );
            })
          : null}
        {/* hoop tension arrows */}
        {hoops > 0
          ? Array.from({ length: 6 }, (_, i) => {
              const y = top + 40 + i * ((h - 70) / 5);
              const len = (30 + (i / 5) * 110) * hoops;
              return (
                <g key={i}>
                  <Arrow x1={x0 + 30} y1={y} x2={x0 + 30 - len} y2={y} color={colors.gold} />
                  <Arrow x1={x1 - 30} y1={y} x2={x1 - 30 + len} y2={y} color={colors.gold} />
                </g>
              );
            })
          : null}
        {/* pressure triangle on the right wall */}
        {pressure > 0 ? (
          <g>
            <path d={`M ${x1 + 14} ${top} L ${x1 + 14 + 200 * pressure} ${base} L ${x1 + 14} ${base} Z`} fill={colors.redBright} opacity={0.35} />
            <path d={`M ${x1 + 14} ${top} L ${x1 + 14 + 200 * pressure} ${base}`} stroke={colors.redBright} strokeWidth={5} />
          </g>
        ) : null}
        {/* expansion arrows */}
        {expand > 0
          ? [-1, 0, 1].map((k) => <Arrow key={k} x1={cx + k * 220} y1={lvl + 6} x2={cx + k * 220} y2={lvl - 70 * expand} color={colors.molassesWarm} />)
          : null}
        {/* groan waves */}
        {groan !== undefined
          ? [0, 1, 2].map((k) => {
              const t = ((groan + k * 15) % 45) / 45;
              return (
                <g key={k} opacity={1 - t} fill="none" stroke={INK} strokeWidth={5}>
                  <path d={`M ${x0 - 30 - t * 120} ${top + 60} Q ${x0 - 60 - t * 140} ${(top + base) / 2} ${x0 - 30 - t * 120} ${base - 40}`} />
                  <path d={`M ${x1 + 30 + t * 120} ${top + 60} Q ${x1 + 60 + t * 140} ${(top + base) / 2} ${x1 + 30 + t * 120} ${base - 40}`} />
                </g>
              );
            })
          : null}
        {/* ruler */}
        {ruler > 0 ? (
          <g opacity={ruler}>
            <line x1={x0 - 70} y1={base} x2={x0 - 70} y2={top} stroke={INK} strokeWidth={4} />
            {Array.from({ length: 11 }, (_, i) => (
              <line key={i} x1={x0 - 70 - (i % 5 === 0 ? 22 : 12)} y1={base - (h * i) / 10} x2={x0 - 70} y2={base - (h * i) / 10} stroke={INK} strokeWidth={3} />
            ))}
            <text x={x0 - 104} y={top + 10} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={32} fill={INK}>
              50 FT
            </text>
            <text x={x0 - 104} y={base} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={32} fill={INK}>
              0
            </text>
          </g>
        ) : null}
      </svg>
      {children}
    </AbsoluteFill>
  );
};

export const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; color?: string; w?: number }> = ({ x1, y1, x2, y2, color = INK, w = 6 }) => {
  const a = Math.atan2(y2 - y1, x2 - x1);
  const len = Math.hypot(x2 - x1, y2 - y1);
  if (len < 2) return null;
  const hl = Math.min(22, len * 0.6);
  const p1 = [x2 - hl * Math.cos(a - 0.45), y2 - hl * Math.sin(a - 0.45)];
  const p2 = [x2 - hl * Math.cos(a + 0.45), y2 - hl * Math.sin(a + 0.45)];
  return (
    <g>
      <line x1={x1} y1={y1} x2={x2 - (hl / 2) * Math.cos(a)} y2={y2 - (hl / 2) * Math.sin(a)} stroke={color} strokeWidth={w} strokeLinecap="round" />
      <path d={`M ${x2} ${y2} L ${p1[0]} ${p1[1]} L ${p2[0]} ${p2[1]} Z`} fill={color} />
    </g>
  );
};

export const interpolateColor = (a: string, b: string, t: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  const m = pa.map((v, i) => Math.round(lerp(v, pb[i], Math.min(1, Math.max(0, t)))));
  return `#${m.map((v) => v.toString(16).padStart(2, "0")).join("")}`;
};

// ---------------------------------------------------------------------------------------------
// Plan-view map of the waterfront (simplified, not to survey accuracy). World x (east) / z (south)
// in meters, the same frame as the 3D scene; 4 px per meter, tank at screen (1008, 540).
// ---------------------------------------------------------------------------------------------

const K = 4;
export const mapXY = (x: number, z: number): [number, number] => [960 + (x - 30) * K, 540 + z * K];

/** City blocks west of Commercial Street (x, z, w, d in meters). */
const BLOCKS: [number, number, number, number][] = (() => {
  const out: [number, number, number, number][] = [];
  for (let bx = -170; bx < -10; bx += 42)
    for (let bz = -130; bz < 130; bz += 46) out.push([bx + 4, bz + 4, 32 + rand(bx * 3 + bz) * 4, 36 + rand(bz) * 4]);
  return out;
})();
/** Waterfront buildings between the street and the harbor. */
const WATERFRONT: { x: number; z: number; w: number; d: number; name?: string }[] = [
  { x: 18, z: 28, w: 12, d: 14, name: "FIREHOUSE" },
  { x: 45, z: -67, w: 14, d: 30 },
  { x: 45, z: 39, w: 14, d: 26 },
  { x: 19, z: -49, w: 10, d: 18 },
  { x: 20, z: 60, w: 12, d: 20 },
];

export type MapProps = {
  /** Spread of the molasses (0..1). */
  spread?: number;
  /** The spread stops and goes dark and matte (0..1). */
  dark?: number;
  /** Building footprints hit (0..1). */
  hit?: number;
  /** Elevated-railway support turns red (0..1). */
  support?: number;
  /** Shard of tank wall flying to the support (0..1). */
  shard?: number;
  /** Pipeline / ship route (0..1). */
  route?: number;
  /** Tank footprint outline drawing on (0..1). */
  footprint?: number;
  /** Labels (0..1). */
  labels?: number;
  /** Dim everything (0..1). */
  dim?: number;
  zoom?: number;
  children?: React.ReactNode;
};

/** Molasses outline: a lobed blob from the tank, pushed mostly west and along the street. */
const spreadPath = (s: number) => {
  const [cx, cy] = mapXY(42, 0);
  const pts: string[] = [];
  const N = 48;
  for (let i = 0; i <= N; i++) {
    const a = (i / N) * Math.PI * 2;
    const west = Math.max(0, -Math.cos(a)); // toward the street
    const along = Math.abs(Math.sin(a));
    const lobe = 1 + 0.18 * Math.sin(a * 5 + 1.3) + 0.1 * Math.sin(a * 9);
    const r = (14 + s * (60 + 95 * west + 55 * along)) * lobe * K;
    pts.push(`${(cx + Math.cos(a) * r).toFixed(1)},${(cy + Math.sin(a) * r).toFixed(1)}`);
  }
  return `M ${pts.join(" L ")} Z`;
};

export const HarborMap: React.FC<MapProps> = ({ spread = 0, dark = 0, hit = 0, support = 0, shard = 0, route = 0, footprint = 1, labels = 1, dim = 0, zoom = 1, children }) => {
  const [sx] = mapXY(66, 0);
  const [s0] = mapXY(0, 0);
  const [s1] = mapXY(14, 0);
  const [elx] = mapXY(7, 0);
  const [tx, ty] = mapXY(42, 0);
  const [supX, supY] = mapXY(EL_SUPPORT[0], EL_SUPPORT[1]);
  const molColor = interpolateColor(colors.molassesWarm, "#3b1d0b", dark);
  const inSpread = (x: number, z: number) => {
    // rough test: inside the blob radius toward that direction
    const dxm = x - 42;
    const a = Math.atan2(z, dxm);
    const west = Math.max(0, -Math.cos(a));
    const along = Math.abs(Math.sin(a));
    const r = 14 + spread * (60 + 95 * west + 55 * along);
    return Math.hypot(dxm, z) < r * 0.85;
  };
  return (
    <AbsoluteFill style={{ background: "#d9cfb3", transform: `scale(${zoom})`, transformOrigin: `${tx}px ${ty}px` }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <clipPath id="land">
            <rect x={-2000} y={-2000} width={sx + 2000} height={6000} />
          </clipPath>
          <pattern id="waves" width={60} height={30} patternUnits="userSpaceOnUse">
            <path d="M 0 15 q 15 -10 30 0 t 30 0" fill="none" stroke="#6f9bb0" strokeWidth={3} />
          </pattern>
        </defs>
        {/* harbor */}
        <rect x={sx} y={-2000} width={4000} height={6000} fill="#5f8ea3" />
        <rect x={sx} y={-2000} width={4000} height={6000} fill="url(#waves)" opacity={0.6} />
        {/* piers */}
        <rect x={sx} y={mapXY(0, -30.5)[1]} width={60 * K} height={9 * K} fill="#9c8462" stroke={OUT} strokeWidth={3} />
        {/* blocks */}
        {BLOCKS.map(([x, z, w, d], i) => {
          const [bx, by] = mapXY(x, z);
          const isHit = hit > 0 && inSpread(x + w / 2, z + d / 2);
          return <rect key={i} x={bx} y={by} width={w * K} height={d * K} fill={isHit ? interpolateColor("#b9a58a", "#5b4a3a", hit) : "#b9a58a"} stroke={OUT} strokeWidth={2} />;
        })}
        {WATERFRONT.map((b, i) => {
          const [bx, by] = mapXY(b.x - b.w / 2, b.z - b.d / 2);
          const isHit = hit > 0 && inSpread(b.x, b.z);
          return <rect key={`w${i}`} x={bx} y={by} width={b.w * K} height={b.d * K} fill={isHit ? interpolateColor(b.name ? "#b4553f" : "#a99a7c", "#4a2a20", hit) : b.name ? "#b4553f" : "#a99a7c"} stroke={OUT} strokeWidth={3} />;
        })}
        {/* Commercial Street and the elevated railway */}
        <rect x={s0} y={-2000} width={s1 - s0} height={6000} fill="#8f8a7d" />
        <line x1={elx} y1={-2000} x2={elx} y2={4000} stroke="#3f4a4e" strokeWidth={12} strokeDasharray="30 10" />
        {/* the molasses */}
        {spread > 0 ? (
          <g clipPath="url(#land)">
            <path d={spreadPath(spread)} fill={molColor} opacity={0.9} stroke={interpolateColor("#4a230c", "#24110a", dark)} strokeWidth={4} />
          </g>
        ) : null}
        {/* buildings hit: darkened on top of the spread */}
        {hit > 0
          ? [...BLOCKS.map(([x, z, w, d]) => ({ x: x + w / 2, z: z + d / 2, w, d })), ...WATERFRONT].map((b, i) =>
              inSpread(b.x, b.z) ? (
                <rect key={`h${i}`} x={mapXY(b.x - b.w / 2, 0)[0]} y={mapXY(0, b.z - b.d / 2)[1]} width={b.w * K} height={b.d * K} fill="#2a1408" opacity={0.75 * hit} stroke={OUT} strokeWidth={2} />
              ) : null,
            )
          : null}
        {/* route: ship → tank → pipeline */}
        {route > 0 ? (
          <path
            d={`M ${mapXY(110, -30)[0]} ${mapXY(110, -30)[1]} L ${mapXY(68, -28)[0]} ${mapXY(68, -28)[1]} L ${tx + 40} ${ty - 30}`}
            fill="none"
            stroke={colors.molasses}
            strokeWidth={8}
            strokeDasharray="20 12"
            pathLength={1}
            style={{ strokeDasharray: `${route} 1` }}
          />
        ) : null}
        {/* the tank */}
        <circle cx={tx} cy={ty} r={13.7 * K} fill={spread > 0 ? "none" : "#9aa1a8"} stroke={OUT} strokeWidth={5} strokeDasharray={footprint < 1 ? `${footprint * 345} 999` : undefined} />
        {/* elevated-railway support */}
        {support > 0 ? <circle cx={supX} cy={supY} r={16 + 8 * support} fill={colors.redBright} stroke={OUT} strokeWidth={4} opacity={support} /> : null}
        {shard > 0 ? (
          <rect x={lerp(tx - 50, supX, shard) - 14} y={lerp(ty, supY, shard) - 6} width={28} height={12} fill="#8d949b" stroke={OUT} strokeWidth={3} transform={`rotate(${shard * 400} ${lerp(tx - 50, supX, shard)} ${lerp(ty, supY, shard)})`} />
        ) : null}
        {dim > 0 ? <rect x={-2000} y={-2000} width={6000} height={6000} fill="#0b1329" opacity={dim * 0.6} /> : null}
      </svg>
      <AbsoluteFill style={{ opacity: labels * (1 - dim * 0.7) }}>
        <MapText x={(s0 + s1) / 2} y={160} rot={-90}>
          COMMERCIAL ST.
        </MapText>
        <MapText x={sx + 230} y={850}>
          BOSTON HARBOR
        </MapText>
        <MapText x={tx} y={ty + 13.7 * K + 30}>
          TANK
        </MapText>
        <MapText x={mapXY(18, 28)[0]} y={mapXY(18, 28)[1] + 48}>
          FIREHOUSE
        </MapText>
        <MapText x={elx - 26} y={930} rot={-90} size={20}>
          ELEVATED RAILWAY
        </MapText>
        <MapText x={mapXY(-80, 0)[0]} y={1000}>
          NORTH END
        </MapText>
      </AbsoluteFill>
      {children}
    </AbsoluteFill>
  );
};

export const EL_SUPPORT: [number, number] = [11, -14];

const MapText: React.FC<{ x: number; y: number; children: React.ReactNode; rot?: number; size?: number }> = ({ x, y, children, rot = 0, size = 26 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg`, fontFamily: fonts.mono, fontWeight: 600, fontSize: size, letterSpacing: 3, color: OUT, background: "rgba(240,232,210,0.85)", padding: "2px 10px", whiteSpace: "nowrap" }}>{children}</div>
);

// ---------------------------------------------------------------------------------------------
// Small cards and icons
// ---------------------------------------------------------------------------------------------

/** Thermometer with a reading in °F (−10..60 scale). */
export const Thermometer: React.FC<{ x: number; y: number; temp: number; label?: string; p?: number; color?: string; h?: number }> = ({ x, y, temp, label, p = 1, color = colors.redBright, h = 520 }) => {
  const t = interpolate(temp, [-10, 60], [0, 1], C);
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p }}>
      <svg width={180} height={h + 120} viewBox={`0 0 180 ${h + 120}`}>
        <rect x={60} y={10} width={60} height={h} rx={30} fill="#f4efe2" stroke={OUT} strokeWidth={6} />
        <circle cx={90} cy={h + 50} r={55} fill={color} stroke={OUT} strokeWidth={6} />
        <rect x={76} y={10 + (h - 20) * (1 - t)} width={28} height={(h - 20) * t + 40} fill={color} />
        {[0, 20, 40, 60].map((v) => {
          const yy = 10 + (h - 20) * (1 - interpolate(v, [-10, 60], [0, 1]));
          return <line key={v} x1={120} y1={yy} x2={140} y2={yy} stroke={OUT} strokeWidth={4} />;
        })}
      </svg>
      {label ? <div style={{ position: "absolute", left: 160, top: 10 + (h - 20) * (1 - t) - 30, fontFamily: fonts.mono, fontWeight: 600, fontSize: 56, color: colors.white, whiteSpace: "nowrap" }}>{label}</div> : null}
    </div>
  );
};

/** Analog clock face; minutes since 12:00. */
export const ClockFace: React.FC<{ x: number; y: number; r?: number; minutes: number; p?: number }> = ({ x, y, r = 200, minutes, p = 1 }) => {
  const mA = (minutes / 60) * Math.PI * 2 - Math.PI / 2;
  const hA = ((minutes / 60 / 12) * Math.PI * 2) - Math.PI / 2;
  return (
    <svg width={r * 2 + 20} height={r * 2 + 20} style={{ position: "absolute", left: x - r - 10, top: y - r - 10, opacity: p }}>
      <circle cx={r + 10} cy={r + 10} r={r} fill="#f4efe2" stroke={OUT} strokeWidth={10} />
      {Array.from({ length: 12 }, (_, i) => {
        const a = (i / 12) * Math.PI * 2;
        return <line key={i} x1={r + 10 + Math.cos(a) * r * 0.82} y1={r + 10 + Math.sin(a) * r * 0.82} x2={r + 10 + Math.cos(a) * r * 0.94} y2={r + 10 + Math.sin(a) * r * 0.94} stroke={OUT} strokeWidth={8} />;
      })}
      <line x1={r + 10} y1={r + 10} x2={r + 10 + Math.cos(hA) * r * 0.5} y2={r + 10 + Math.sin(hA) * r * 0.5} stroke={OUT} strokeWidth={14} strokeLinecap="round" />
      <line x1={r + 10} y1={r + 10} x2={r + 10 + Math.cos(mA) * r * 0.78} y2={r + 10 + Math.sin(mA) * r * 0.78} stroke={OUT} strokeWidth={9} strokeLinecap="round" />
      <circle cx={r + 10} cy={r + 10} r={12} fill={OUT} />
    </svg>
  );
};

/** Factor-of-safety bars: LOAD (fixed) and STRENGTH (factor × load). */
export const FactorBars: React.FC<{ factor: number; p?: number; x?: number; y?: number; unit?: number; red?: number; label?: boolean; scale?: number; text?: string }> = ({ factor, p = 1, x = 360, y = 560, unit = 300, red = 0, label = true, scale = 1, text }) => {
  const sw = unit * factor;
  const marginColor = interpolateColor(colors.margin, colors.redBright, red);
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: p, transform: `scale(${scale})`, transformOrigin: "0 0" }}>
      <Row label="LOAD" w={unit} color={colors.load} />
      <div style={{ height: 40 }} />
      <div style={{ position: "relative" }}>
        <Row label="STRENGTH" w={sw} color="#8d949b" />
        {sw > unit ? <div style={{ position: "absolute", left: 270 + unit, top: 0, width: sw - unit, height: 90, background: marginColor, opacity: 0.85 }} /> : null}
        {sw > unit ? (
          <div style={{ position: "absolute", left: 270 + unit, top: 100, width: sw - unit, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, letterSpacing: 3, color: marginColor }}>MARGIN</div>
        ) : null}
      </div>
      {label ? (
        <div style={{ position: "absolute", left: 270 + sw + 30, top: 140, fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: red > 0.5 ? "#ff8a7a" : colors.white, whiteSpace: "nowrap" }}>{text ?? `× ${factor.toFixed(1)}`}</div>
      ) : null}
    </div>
  );
};
const Row: React.FC<{ label: string; w: number; color: string }> = ({ label, w, color }) => (
  <div style={{ display: "flex", alignItems: "center" }}>
    <div style={{ width: 270, fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, letterSpacing: 3, color: colors.white }}>{label}</div>
    <div style={{ width: w, height: 90, background: color, border: `4px solid ${OUT}`, boxSizing: "border-box" }} />
  </div>
);

/** Name card on parchment, with an optional title line stamped on. */
export const NameCard: React.FC<{ name: string; role?: string; roleP?: number; x?: number; y?: number; p?: number; w?: number; size?: number; roleSize?: number }> = ({ name, role, roleP = 1, x = 960, y = 470, p = 1, w = 980, size = 96, roleSize = 44 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", opacity: p, scale: String(0.95 + 0.05 * p), background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "40px 60px", textAlign: "center" }}>
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: size, color: colors.ink, letterSpacing: 3 }}>{name}</div>
    {role ? (
      <div style={{ display: "inline-block", marginTop: 18, border: `5px solid ${colors.redBright}`, color: colors.redBright, fontFamily: fonts.mono, fontWeight: 600, fontSize: roleSize, letterSpacing: 8, padding: "6px 24px", rotate: "-4deg", whiteSpace: "nowrap", opacity: roleP, scale: String(1.5 - 0.5 * roleP) }}>{role}</div>
    ) : null}
  </div>
);

/** Ledger page with rows; amounts in mono, right aligned. */
export const Ledger: React.FC<{ title?: string; rows: { text: string; amount?: string; p: number; color?: string; sub?: string }[]; x?: number; y?: number; w?: number; p?: number; size?: number }> = ({ title = "LEDGER", rows, x = 960, y = 480, w = 1280, p = 1, size = 44 }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: w,
      translate: "-50% -50%",
      opacity: p,
      background: "#efe8d2",
      backgroundImage: "linear-gradient(rgba(70,110,160,0.25) 2px, transparent 2px)",
      backgroundSize: "100% 74px",
      backgroundPosition: "0 118px",
      border: "2px solid #b8ab84",
      boxShadow: "16px 18px 0 rgba(0,0,0,0.45)",
      padding: "30px 60px 40px",
    }}
  >
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, color: colors.ink, borderBottom: `4px double ${colors.redBright}`, paddingBottom: 10, marginBottom: 10 }}>{title}</div>
    {rows.map((r, i) => (
      <div key={i} style={{ opacity: r.p, translate: `${(1 - r.p) * 20}px 0px`, padding: "8px 0" }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: fonts.mono, fontWeight: 600, fontSize: size, color: r.color ?? colors.ink }}>
          <span>{r.text}</span>
          {r.amount ? <span>{r.amount}</span> : null}
        </div>
        {r.sub ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: size * 0.62, color: "#5a4a30", textAlign: "right" }}>{r.sub}</div> : null}
      </div>
    ))}
  </div>
);

/** Paint can (side view); `tip` tips it over (0..1). */
export const PaintCan: React.FC<{ x: number; y: number; s?: number; tip?: number; p?: number }> = ({ x, y, s = 1, tip = 0, p = 1 }) => (
  <svg width={200 * s} height={220 * s} viewBox="0 0 200 220" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", rotate: `${tip * 80}deg`, opacity: p, overflow: "visible" }}>
    <path d="M40 60 Q100 -10 160 60" fill="none" stroke={OUT} strokeWidth={8} />
    <rect x={30} y={60} width={140} height={150} rx={8} fill="#b9bec4" stroke={OUT} strokeWidth={8} />
    <rect x={30} y={100} width={140} height={70} fill={colors.paintBrown} stroke={OUT} strokeWidth={6} />
    <text x={100} y={146} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={26} fill="#f4efe2">
      BROWN
    </text>
    <path d="M30 60 Q100 40 170 60" fill="#8d949b" stroke={OUT} strokeWidth={6} />
  </svg>
);

/** Bucket (for the neighbors). */
export const Bucket: React.FC<{ x: number; y: number; s?: number; fill?: number }> = ({ x, y, s = 1, fill = 0 }) => (
  <svg width={120 * s} height={120 * s} viewBox="0 0 120 120" style={{ position: "absolute", left: x, top: y, translate: "-50% -100%" }}>
    <path d="M20 30 Q60 -10 100 30" fill="none" stroke={OUT} strokeWidth={5} />
    <path d="M18 30 L102 30 L90 116 L30 116 Z" fill="#9aa1a8" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
    {fill > 0 ? <path d={`M ${30 - 3 + 0} ${116 - 80 * fill} L ${90 + 3} ${116 - 80 * fill} L 90 116 L 30 116 Z`} fill={colors.molasses} opacity={0.95} /> : null}
  </svg>
);

/** Cartoon bomb with a lit fuse. */
export const Bomb: React.FC<{ x: number; y: number; s?: number; p?: number; f?: number }> = ({ x, y, s = 1, p = 1, f = 0 }) => (
  <svg width={220 * s} height={220 * s} viewBox="0 0 220 220" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, overflow: "visible" }}>
    <circle cx={100} cy={130} r={80} fill="#22252b" stroke={OUT} strokeWidth={6} />
    <ellipse cx={70} cy={100} rx={18} ry={12} fill="#555b64" />
    <rect x={120} y={40} width={36} height={30} rx={4} fill="#3a3d44" stroke={OUT} strokeWidth={5} transform="rotate(35 138 55)" />
    <path d="M150 40 Q170 10 190 20" fill="none" stroke="#8a6a3a" strokeWidth={6} />
    <g transform={`translate(192 18) rotate(${(f * 37) % 360})`}>
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <line key={i} x1={0} y1={0} x2={Math.cos((i * Math.PI) / 3) * 18} y2={Math.sin((i * Math.PI) / 3) * 18} stroke={colors.gold} strokeWidth={5} strokeLinecap="round" />
      ))}
    </g>
  </svg>
);

/** Rivet icon (side). */
export const Rivet: React.FC<{ x: number; y: number; s?: number; rot?: number; p?: number }> = ({ x, y, s = 1, rot = 0, p = 1 }) => (
  <svg width={80 * s} height={80 * s} viewBox="0 0 80 80" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg`, opacity: p }}>
    <path d="M10 30 Q40 0 70 30 Z" fill="#8d949b" stroke={OUT} strokeWidth={5} />
    <rect x={30} y={30} width={20} height={42} fill="#8d949b" stroke={OUT} strokeWidth={5} />
  </svg>
);

/** Ship silhouette (side), for maps and the ship-pumps diagram. */
export const ShipIcon: React.FC<{ x: number; y: number; s?: number; p?: number }> = ({ x, y, s = 1, p = 1 }) => (
  <svg width={300 * s} height={140 * s} viewBox="0 0 300 140" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p }}>
    <path d="M10 70 L290 70 L260 120 L40 120 Z" fill="#2e3238" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
    <rect x={170} y={40} width={70} height={30} fill="#e8e2d2" stroke={OUT} strokeWidth={5} />
    <rect x={195} y={10} width={22} height={30} fill="#b0892f" stroke={OUT} strokeWidth={5} />
    <line x1={70} y1={70} x2={70} y2={8} stroke={OUT} strokeWidth={5} />
  </svg>
);

/** Viscosity gauge: needle from RUNNY (0) to THICK (1). */
export const Gauge: React.FC<{ x: number; y: number; v: number; p?: number; color?: string }> = ({ x, y, v, p = 1, color = colors.molassesWarm }) => {
  const a = Math.PI + v * Math.PI;
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p }}>
      <svg width={620} height={360} viewBox="0 0 620 360">
        <path d="M40 320 A270 270 0 0 1 580 320" fill="none" stroke="#3a4a6a" strokeWidth={46} />
        <path d="M40 320 A270 270 0 0 1 580 320" fill="none" stroke={color} strokeWidth={46} pathLength={1} strokeDasharray={`${v} 1`} />
        <line x1={310} y1={320} x2={310 + Math.cos(a) * 230} y2={320 + Math.sin(a) * 230} stroke={colors.white} strokeWidth={12} strokeLinecap="round" />
        <circle cx={310} cy={320} r={22} fill={colors.white} />
      </svg>
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 4, color: colors.white, marginTop: 10 }}>
        <span>RUNNY</span>
        <span>THICK</span>
      </div>
    </div>
  );
};

/** A tiny tank outline icon for summary rows. */
export const TankIcon: React.FC<{ x: number; y: number; s?: number; fill?: number; color?: string; p?: number }> = ({ x, y, s = 1, fill = 0, color = colors.molassesLight, p = 1 }) => (
  <svg width={180 * s} height={120 * s} viewBox="0 0 180 120" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p }}>
    <rect x={10} y={20 + 96 * (1 - fill)} width={160} height={96 * fill} fill={color} />
    <path d="M10 116 L10 20 L90 6 L170 20 L170 116 Z" fill="none" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
  </svg>
);
