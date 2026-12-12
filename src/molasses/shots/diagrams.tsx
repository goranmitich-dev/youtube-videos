import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";

const OUT = "#14161c";
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const W = colors.white;

/** SVG layer over the whole 1920×1080 frame. */
export const Svg: React.FC<{ children: React.ReactNode; opacity?: number }> = ({ children, opacity = 1 }) => (
  <AbsoluteFill style={{ opacity }}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      {children}
    </svg>
  </AbsoluteFill>
);

/** Mono label drawn in SVG. */
export const T: React.FC<{ x: number; y: number; children: React.ReactNode; size?: number; color?: string; anchor?: "start" | "middle" | "end"; o?: number; weight?: number; font?: "mono" | "serif" }> = ({ x, y, children, size = 34, color = W, anchor = "middle", o = 1, weight = 600, font = "mono" }) => (
  <text x={x} y={y} fontFamily={font === "mono" ? "IBM Plex Mono" : "EB Garamond"} fontWeight={weight} fontSize={size} fill={color} textAnchor={anchor} opacity={o} letterSpacing={font === "mono" ? 3 : 1}>
    {children}
  </text>
);

/** Arrow from (x1,y1) to (x2,y2). */
export const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; color?: string; w?: number; o?: number; head?: number }> = ({ x1, y1, x2, y2, color = colors.pressure, w = 8, o = 1, head = 22 }) => {
  const a = Math.atan2(y2 - y1, x2 - x1);
  const len = Math.hypot(x2 - x1, y2 - y1);
  if (len < 2) return null;
  const hx = x2 - Math.cos(a) * head;
  const hy = y2 - Math.sin(a) * head;
  const p1 = [hx + Math.cos(a + Math.PI / 2) * head * 0.55, hy + Math.sin(a + Math.PI / 2) * head * 0.55];
  const p2 = [hx + Math.cos(a - Math.PI / 2) * head * 0.55, hy + Math.sin(a - Math.PI / 2) * head * 0.55];
  return (
    <g opacity={o}>
      <line x1={x1} y1={y1} x2={hx} y2={hy} stroke={color} strokeWidth={w} strokeLinecap="round" />
      <polygon points={`${x2},${y2} ${p1[0]},${p1[1]} ${p2[0]},${p2[1]}`} fill={color} />
    </g>
  );
};

// ---------- Tank drawings ----------

/** Tank in vertical section (cut through the middle): walls, fill, pressure arrows. */
export const TankSection: React.FC<{
  cx?: number;
  base?: number;
  w?: number;
  h?: number;
  /** Molasses fill 0..1 (of the height). */
  fill?: number;
  /** Water fill 0..1 (drawn under the molasses, blue). */
  water?: number;
  /** Pressure arrows 0..1 (grow with depth). */
  arrows?: number;
  /** Highlight the bottom arrow. */
  bottom?: number;
  /** Wall thickness taper shown (0 = thin lines, 1 = thick at the bottom). */
  taper?: number;
  /** Warm layer on top (0..1 of its thickness). */
  warm?: number;
  /** Leak drops at the seams (0..1). */
  drops?: number;
  /** Crack from the base (0..1). */
  crack?: number;
  /** Fill color override. */
  liquid?: string;
  /** Seams. */
  seams?: boolean;
}> = ({ cx = 960, base = 760, w = 560, h = 520, fill = 0, water = 0, arrows = 0, bottom = 0, taper = 0, warm = 0, drops = 0, crack = 0, liquid = colors.molasses, seams = true }) => {
  const x0 = cx - w / 2;
  const x1 = cx + w / 2;
  const top = base - h;
  const tw = (y: number) => 5 + taper * 22 * ((y - top) / h); // wall thickness at y
  const wall = (side: -1 | 1) => {
    const xe = side < 0 ? x0 : x1;
    const pts = [
      [xe, top],
      [xe + side * tw(top), top],
      [xe + side * tw(base), base],
      [xe, base],
    ];
    return <polygon points={pts.map((p) => p.join(",")).join(" ")} fill="#8d9397" stroke={OUT} strokeWidth={3} />;
  };
  const fy = base - h * fill;
  const wy = base - h * water;
  const rows = 7;
  return (
    <g>
      {/* ground */}
      <line x1={cx - w / 2 - 260} y1={base} x2={cx + w / 2 + 260} y2={base} stroke={W} strokeOpacity={0.5} strokeWidth={4} />
      {/* contents */}
      {water > 0 ? <rect x={x0} y={wy} width={w} height={base - wy} fill="#4aa3df" opacity={0.9} /> : null}
      {fill > 0 ? <rect x={x0} y={fy} width={w} height={base - fy - (water > 0 ? base - wy : 0)} fill={liquid} /> : null}
      {warm > 0 && fill > 0 ? <rect x={x0} y={fy} width={w} height={h * 0.16 * warm} fill={colors.warm} opacity={0.85} /> : null}
      {/* walls and floor */}
      {wall(-1)}
      {wall(1)}
      <line x1={x0} y1={top} x2={x1} y2={top} stroke={W} strokeOpacity={0.35} strokeWidth={3} strokeDasharray="10 10" />
      {seams
        ? Array.from({ length: rows - 1 }, (_, k) => {
            const y = top + ((k + 1) * h) / rows;
            return (
              <g key={k}>
                <line x1={x0 - 14} y1={y} x2={x0} y2={y} stroke={W} strokeOpacity={0.5} strokeWidth={2} />
                <line x1={x1} y1={y} x2={x1 + 14} y2={y} stroke={W} strokeOpacity={0.5} strokeWidth={2} />
              </g>
            );
          })
        : null}
      {/* pressure arrows: longer with depth, on both walls */}
      {arrows > 0
        ? Array.from({ length: 6 }, (_, k) => {
            const y = top + h * fill * 0 + (fy - top) + ((base - fy) * (k + 0.6)) / 6;
            const depth = (y - fy) / (base - fy);
            const len = (30 + 150 * depth) * arrows;
            const hl = k === 5 ? bottom : 0;
            const col = hl > 0.5 ? colors.gold : colors.pressure;
            return (
              <g key={k}>
                <Arrow x1={x1 + 30} y1={y} x2={x1 + 30 + len} y2={y} color={col} w={6 + 6 * depth} />
                <Arrow x1={x0 - 30} y1={y} x2={x0 - 30 - len} y2={y} color={col} w={6 + 6 * depth} />
              </g>
            );
          })
        : null}
      {/* leak drops at seams */}
      {drops > 0
        ? [0.3, 0.55, 0.78].map((u, k) => {
            const y = top + h * u;
            const d = ((drops * 3 + k * 0.37) % 1) * 90;
            return (
              <g key={k} opacity={Math.min(1, drops * 3)}>
                <circle cx={x1 + 12} cy={y + d} r={9} fill={liquid === colors.molasses && water > 0 ? "#4aa3df" : colors.molassesLight} />
                <circle cx={x0 - 12} cy={y + ((d + 40) % 90)} r={9} fill={liquid === colors.molasses && water > 0 ? "#4aa3df" : colors.molassesLight} />
              </g>
            );
          })
        : null}
      {crack > 0 ? (
        <polyline
          points={`${x0 + 1},${base} ${x0 - 6},${base - 60} ${x0 + 8},${base - 130} ${x0 - 4},${base - 210} ${x0 + 6},${base - 300} ${x0 - 2},${base - 400} ${x0 + 4},${top}`}
          fill="none"
          stroke={colors.danger}
          strokeWidth={8}
          strokeDasharray={600}
          strokeDashoffset={600 * (1 - crack)}
        />
      ) : null}
    </g>
  );
};

/** Elevation: a five-story tenement beside the tank, with dimension line; an optional wave outline. */
export const Elevation: React.FC<{ p?: number; crack?: number; wave?: number; dims?: number }> = ({ p = 1, crack = 0, wave = 0, dims = 1 }) => {
  const base = 760;
  const sc = 9.2; // px per foot
  const tx = 1130;
  const tw = 90 * sc * 0.62; // squeezed horizontally to fit
  const th = 50 * sc;
  const bx = 520;
  const bw = 230;
  const bh = 52 * sc;
  const crest = 25 * sc;
  // wave outline rolling left from the tank
  const wx = tx - tw / 2 - wave * 700;
  return (
    <g opacity={p}>
      <line x1={120} y1={base} x2={1800} y2={base} stroke={W} strokeOpacity={0.6} strokeWidth={4} />
      {/* tenement */}
      <rect x={bx} y={base - bh} width={bw} height={bh} fill="none" stroke={W} strokeWidth={4} />
      {Array.from({ length: 5 }, (_, fl) =>
        Array.from({ length: 3 }, (_, c) => <rect key={`${fl}${c}`} x={bx + 30 + c * 66} y={base - bh + 30 + fl * (bh / 5)} width={36} height={50} fill="none" stroke={W} strokeOpacity={0.6} strokeWidth={3} />),
      )}
      <T x={bx + bw / 2} y={base + 50} size={28} o={0.85}>
        5-STORY TENEMENT
      </T>
      {/* tank */}
      <rect x={tx - tw / 2} y={base - th} width={tw} height={th} fill="rgba(90,58,38,0.35)" stroke={W} strokeWidth={5} />
      {Array.from({ length: 6 }, (_, k) => (
        <line key={k} x1={tx - tw / 2} x2={tx + tw / 2} y1={base - th + ((k + 1) * th) / 7} y2={base - th + ((k + 1) * th) / 7} stroke={W} strokeOpacity={0.35} strokeWidth={2} />
      ))}
      <T x={tx} y={base + 50} size={28} o={0.85}>
        THE TANK
      </T>
      {/* dimension */}
      <g opacity={dims}>
        <line x1={tx + tw / 2 + 50} y1={base} x2={tx + tw / 2 + 50} y2={base - th} stroke={colors.gold} strokeWidth={4} />
        <line x1={tx + tw / 2 + 36} y1={base - th} x2={tx + tw / 2 + 64} y2={base - th} stroke={colors.gold} strokeWidth={4} />
        <line x1={tx + tw / 2 + 36} y1={base} x2={tx + tw / 2 + 64} y2={base} stroke={colors.gold} strokeWidth={4} />
        <T x={tx + tw / 2 + 80} y={base - th / 2 + 12} size={40} color={colors.gold} anchor="start">
          50 FT
        </T>
      </g>
      {crack > 0 ? (
        <polyline
          points={`${tx - tw / 2 + 40},${base} ${tx - tw / 2 + 52},${base - 80} ${tx - tw / 2 + 36},${base - 170} ${tx - tw / 2 + 58},${base - 270} ${tx - tw / 2 + 44},${base - 380}`}
          fill="none"
          stroke={colors.danger}
          strokeWidth={8}
          strokeDasharray={500}
          strokeDashoffset={500 * (1 - crack)}
        />
      ) : null}
      {wave > 0 ? (
        <g>
          <path
            d={`M ${tx - tw / 2} ${base} L ${tx - tw / 2} ${base - crest * 0.8} Q ${wx + 140} ${base - crest * 1.05} ${wx + 40} ${base - crest} Q ${wx - 30} ${base - crest * 0.6} ${wx - 60} ${base} Z`}
            fill={colors.molasses}
            stroke={colors.amber}
            strokeWidth={4}
            opacity={0.92}
          />
          <line x1={wx + 40} y1={base - crest - 20} x2={wx + 40} y2={base} stroke={colors.gold} strokeWidth={3} strokeDasharray="10 8" opacity={clamp01(wave * 3)} />
          <T x={wx + 40} y={base - crest - 34} size={36} color={colors.gold} o={clamp01(wave * 3)}>
            25 FT
          </T>
        </g>
      ) : null}
    </g>
  );
};

/** A plan sheet's title block with labeled fields; `fields` show values when p > 0. */
export const TitleBlock: React.FC<{ rows: { k: string; v?: React.ReactNode; p?: number; color?: string }[]; x?: number; y?: number; w?: number; title?: string }> = ({ rows, x = 960, y = 420, w = 1100, title = "PURITY DISTILLING CO. · MOLASSES TANK · 1915" }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", border: `4px solid ${W}`, fontFamily: fonts.mono, color: W }}>
    <div style={{ padding: "14px 24px", borderBottom: `3px solid ${W}`, fontWeight: 600, fontSize: 30, letterSpacing: 3 }}>{title}</div>
    {rows.map((r, i) => (
      <div key={i} style={{ display: "flex", borderBottom: i < rows.length - 1 ? `2px solid rgba(244,239,226,0.5)` : undefined }}>
        <div style={{ width: 380, padding: "14px 24px", borderRight: `2px solid rgba(244,239,226,0.5)`, fontSize: 30, letterSpacing: 3, opacity: 0.8 }}>{r.k}</div>
        <div style={{ flex: 1, padding: "14px 24px", fontSize: 40, fontWeight: 600, color: r.color ?? W, opacity: r.p ?? 1, letterSpacing: 2 }}>{r.v}</div>
      </div>
    ))}
  </div>
);

// ---------- Bars, gauges, charts ----------

/** Vertical bars with labels (e.g., factor of safety). Height in "units" × scale. */
export const Bars: React.FC<{ bars: { label: string; value: number; color: string; p?: number; text?: string; range?: number }[]; base?: number; scale?: number; x0?: number; gap?: number; bw?: number; unitLine?: number }> = ({ bars, base = 760, scale = 120, x0 = 620, gap = 340, bw = 200, unitLine }) => (
  <g>
    <line x1={x0 - 180} y1={base} x2={x0 + gap * bars.length} y2={base} stroke={W} strokeWidth={4} opacity={0.7} />
    {unitLine !== undefined ? (
      <g>
        <line x1={x0 - 180} y1={base - unitLine * scale} x2={x0 + gap * bars.length} y2={base - unitLine * scale} stroke={colors.danger} strokeWidth={3} strokeDasharray="14 10" />
        <T x={x0 - 190} y={base - unitLine * scale + 10} size={26} color={colors.danger} anchor="end">
          1.0 = FAILS
        </T>
      </g>
    ) : null}
    {bars.map((b, i) => {
      const p = b.p ?? 1;
      const h = b.value * scale * p;
      const x = x0 + i * gap;
      return (
        <g key={i} opacity={clamp01(p * 4)}>
          {b.range ? <rect x={x} y={base - b.range * scale * p} width={bw} height={(b.range - b.value) * scale * p} fill={b.color} opacity={0.35} /> : null}
          <rect x={x} y={base - h} width={bw} height={h} fill={b.color} stroke={OUT} strokeWidth={3} />
          <T x={x + bw / 2} y={base - (b.range ?? b.value) * scale * p - 22} size={52} color={W}>
            {b.text ?? b.value.toFixed(1)}
          </T>
          <T x={x + bw / 2} y={base + 48} size={28} o={0.9}>
            {b.label}
          </T>
        </g>
      );
    })}
  </g>
);

/** Thermometer with a reading in °F. */
export const Thermometer: React.FC<{ x?: number; y?: number; tempF: number; p?: number; h?: number }> = ({ x = 960, y = 440, tempF, p = 1, h = 520 }) => {
  const lo = -10;
  const hi = 60;
  const u = clamp01((tempF - lo) / (hi - lo));
  const top = y - h / 2;
  const bot = y + h / 2 - 60;
  const col = tempF < 20 ? colors.cold : tempF < 38 ? "#c9d6e2" : colors.warm;
  return (
    <svg width={400} height={h + 80} style={{ position: "absolute", left: x - 200, top: top - 20, opacity: p }} viewBox={`0 0 400 ${h + 80}`}>
      <g transform="translate(0,20)">
        <rect x={170} y={0} width={60} height={h - 40} rx={30} fill="#1d2640" stroke={W} strokeWidth={5} />
        <circle cx={200} cy={h - 20} r={52} fill={col} stroke={W} strokeWidth={5} />
        <rect x={182} y={(h - 60) * (1 - u) + 10} width={36} height={(h - 60) * u + 10} fill={col} />
        {[0, 20, 40, 60].map((t) => {
          const yy = (h - 60) * (1 - (t - lo) / (hi - lo)) + 10;
          return (
            <g key={t}>
              <line x1={240} y1={yy} x2={270} y2={yy} stroke={W} strokeWidth={4} />
              <text x={282} y={yy + 10} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={W}>
                {t}°F
              </text>
            </g>
          );
        })}
      </g>
      <text x={150} y={(bot - top) * 0 + 60} />
    </svg>
  );
};

/** Line chart frame with axes and a curve given as points in 0..1 units. */
export const Chart: React.FC<{ x?: number; y?: number; w?: number; h?: number; xLabel: string; yLabel: string; pts: [number, number][]; draw?: number; color?: string; dot?: number }> = ({ x = 460, y = 180, w = 1000, h = 520, xLabel, yLabel, pts, draw = 1, color = colors.amber, dot }) => {
  const path = pts.map(([u, v], i) => `${i ? "L" : "M"} ${x + u * w} ${y + h - v * h}`).join(" ");
  let dotPt: [number, number] | null = null;
  if (dot !== undefined) {
    const i = Math.min(pts.length - 1, Math.max(0, Math.round(dot * (pts.length - 1))));
    dotPt = [x + pts[i][0] * w, y + h - pts[i][1] * h];
  }
  return (
    <g>
      <line x1={x} y1={y + h} x2={x + w} y2={y + h} stroke={W} strokeWidth={4} />
      <line x1={x} y1={y} x2={x} y2={y + h} stroke={W} strokeWidth={4} />
      <T x={x + w / 2} y={y + h + 60} size={30} o={0.9}>
        {xLabel}
      </T>
      <g transform={`translate(${x - 40}, ${y + h / 2}) rotate(-90)`}>
        <T x={0} y={0} size={30} o={0.9}>
          {yLabel}
        </T>
      </g>
      <path d={path} fill="none" stroke={color} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
      {dotPt ? <circle cx={dotPt[0]} cy={dotPt[1]} r={16} fill={colors.gold} stroke={OUT} strokeWidth={4} /> : null}
    </g>
  );
};

// ---------- Maps ----------

/** Schematic map of Boston harbor: the North End peninsula, the Charles, Cambridge. No real coastline. */
export const HarborMap: React.FC<{ pins?: { x: number; y: number; label: string; p: number; color?: string; dx?: number; dy?: number }[]; ship?: number; children?: React.ReactNode }> = ({ pins = [], ship, children }) => {
  const land = "#1d2a4a";
  const edge = "#3d5287";
  const sea = "#0e1a36";
  // ship path from the lower right (Caribbean) into the harbor to the waterfront
  const shipPt = (u: number): [number, number] => {
    const pts: [number, number][] = [
      [1880, 1000],
      [1600, 820],
      [1380, 640],
      [1180, 560],
      [1040, 520],
    ];
    const k = Math.min(pts.length - 2, Math.floor(u * (pts.length - 1)));
    const t = u * (pts.length - 1) - k;
    return [pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t];
  };
  return (
    <Svg>
      <rect x={0} y={0} width={1920} height={1080} fill={sea} />
      {/* mainland and Cambridge (north and west) */}
      <path d="M0 0 L1920 0 L1920 210 Q1500 260 1240 230 Q1000 200 820 300 L620 330 Q420 320 300 380 L0 420 Z" fill={land} stroke={edge} strokeWidth={4} />
      {/* the Charles River mouth */}
      <path d="M0 430 Q300 400 620 345 Q780 330 860 360" fill="none" stroke={sea} strokeWidth={60} />
      {/* Boston peninsula */}
      <path d="M300 470 Q560 380 860 380 Q1020 400 1080 470 Q1120 560 1060 660 Q980 760 820 820 Q600 880 420 860 Q300 820 260 700 Q240 560 300 470 Z" fill={land} stroke={edge} strokeWidth={4} />
      <T x={140} y={360} size={30} o={0.8}>
        CAMBRIDGE
      </T>
      <T x={640} y={660} size={32} o={0.8}>
        BOSTON
      </T>
      <T x={900} y={470} size={28} o={0.9} color={colors.gold}>
        NORTH END
      </T>
      <T x={1500} y={700} size={30} o={0.6}>
        BOSTON HARBOR
      </T>
      <T x={300} y={415} size={22} o={0.6}>
        CHARLES RIVER
      </T>
      {ship !== undefined ? (
        <g>
          <path d="M1880 1000 L1600 820 L1380 640 L1180 560 L1040 520" fill="none" stroke={colors.amber} strokeWidth={5} strokeDasharray="14 12" opacity={0.8} />
          {(() => {
            const [sx, sy] = shipPt(ship);
            return (
              <g transform={`translate(${sx},${sy}) rotate(-28)`}>
                <path d="M-40 0 L40 0 L28 16 L-34 16 Z" fill={W} stroke={OUT} strokeWidth={3} />
                <rect x={-8} y={-16} width={16} height={16} fill={colors.redBright} stroke={OUT} strokeWidth={3} />
              </g>
            );
          })()}
          <T x={1720} y={1050} size={26} color={colors.amber} o={0.9}>
            FROM THE CARIBBEAN
          </T>
        </g>
      ) : null}
      {pins.map((q, i) => (
        <g key={i} opacity={q.p} transform={`translate(${q.x},${q.y - (1 - q.p) * 30})`}>
          <path d="M0 0 L-16 -34 A18 18 0 1 1 16 -34 Z" fill={q.color ?? colors.redBright} stroke={OUT} strokeWidth={3} />
          <circle cx={0} cy={-40} r={7} fill={W} />
          <T x={q.dx ?? 0} y={-70 + (q.dy ?? 0)} size={34} color={W}>
            {q.label}
          </T>
        </g>
      ))}
      {children}
    </Svg>
  );
};

/** Plan view of the blocks around the tank, for the flood extent. */
export const FloodPlan: React.FC<{ spread?: number }> = ({ spread = 0 }) => {
  const cx = 1060;
  const cy = 560;
  const blocks: [number, number, number, number][] = [
    [380, 200, 220, 170],
    [640, 200, 240, 170],
    [920, 200, 200, 170],
    [1160, 200, 260, 170],
    [1460, 200, 220, 170],
  ];
  return (
    <Svg>
      <rect x={0} y={0} width={1920} height={1080} fill="#121c38" />
      {/* harbor */}
      <rect x={0} y={760} width={1920} height={320} fill="#0b1630" />
      <T x={1600} y={860} size={30} o={0.6}>
        HARBOR
      </T>
      {/* Commercial Street */}
      <rect x={0} y={400} width={1920} height={70} fill="#2a3352" />
      <T x={260} y={448} size={24} o={0.7}>
        COMMERCIAL STREET
      </T>
      {blocks.map(([x, y, w, h], i) => (
        <rect key={i} x={x} y={y} width={w} height={h} fill="#26355e" stroke="#3d5287" strokeWidth={3} />
      ))}
      {/* the flood */}
      <ellipse cx={cx} cy={cy - 40} rx={700 * spread} ry={320 * spread} fill={colors.molassesLight} opacity={0.75} />
      <circle cx={cx} cy={cy + 60} r={70} fill="none" stroke={W} strokeWidth={4} strokeDasharray="10 8" />
      <T x={cx} y={cy + 160} size={26} o={0.9}>
        TANK SITE
      </T>
    </Svg>
  );
};

/** A few big words that drop in one by one at given frames. */
export const WordDrops: React.FC<{ words: { text: string; at: number; color?: string }[]; y?: number; size?: number; gap?: number }> = ({ words, y = 440, size = 110, gap = 90 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 1080 - y * 2 }}>
      <div style={{ display: "flex", gap }}>
        {words.map((w, i) => {
          const p = interpolate(f, [w.at, w.at + 10], [0, 1], C);
          return (
            <div key={i} style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: size, color: w.color ?? W, opacity: p, translate: `0px ${(1 - p) * -40}px`, letterSpacing: 3 }}>
              {w.text}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Steel plate seen edge-on, as a thick bar with hatch, plus a label. */
export const Plate: React.FC<{ x: number; y: number; t: number; w?: number; label?: string; color?: string; cracked?: number; p?: number }> = ({ x, y, t, w = 520, label, color = "#8d9397", cracked = 0, p = 1 }) => (
  <g opacity={p}>
    <rect x={x - w / 2} y={y - t / 2} width={w} height={t} fill={color} stroke={OUT} strokeWidth={3} />
    {cracked > 0 ? (
      <polyline points={`${x - 20},${y - t / 2} ${x + 6},${y - t / 6} ${x - 14},${y + t / 8} ${x + 10},${y + t / 2}`} fill="none" stroke={colors.danger} strokeWidth={6} strokeDasharray={200} strokeDashoffset={200 * (1 - cracked)} />
    ) : null}
    {label ? (
      <T x={x} y={y + t / 2 + 50} size={30}>
        {label}
      </T>
    ) : null}
  </g>
);
