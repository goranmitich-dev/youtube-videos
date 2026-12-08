// 2D diagrams and scenes for the orbit video (SVG, 1920×1080).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { landValue as landValueRef, rng } from "./three/Space";
import { colors, fonts } from "./theme";

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/**
 * Newton's cannonball: a small planet with a mountain and a cannon on top.
 * shots: progress (0..1) of each of up to three shots; the third goes all the way around.
 */
export const CannonDiagram: React.FC<{ shots: number[]; ring?: number }> = ({ shots, ring = 0 }) => {
  const cx = 960;
  const cy = 600;
  const r = 300;
  const top = cy - r - 60; // cannon height
  const path = (k: number, p: number) => {
    // k: 0 short, 1 longer, 2 full orbit
    const pts: string[] = [];
    const n = 120;
    for (let i = 0; i <= n * p; i++) {
      const s = i / n;
      let ang: number;
      let rad: number;
      if (k === 2) {
        ang = s * Math.PI * 2;
        rad = r + 60;
      } else {
        const reach = k === 0 ? 0.35 : 0.9;
        ang = s * reach;
        rad = lerp(r + 60, r, Math.pow(s, 1.6));
      }
      pts.push(`${cx + rad * Math.sin(ang)},${cy - rad * Math.cos(ang)}`);
    }
    return pts.join(" ");
  };
  const ball = (k: number, p: number): [number, number] => {
    let ang: number;
    let rad: number;
    if (k === 2) {
      ang = p * Math.PI * 2;
      rad = r + 60;
    } else {
      const reach = k === 0 ? 0.35 : 0.9;
      ang = p * reach;
      rad = lerp(r + 60, r, Math.pow(p, 1.6));
    }
    return [cx + rad * Math.sin(ang), cy - rad * Math.cos(ang)];
  };
  const colorsK = [colors.gold, colors.orange, colors.frost];
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <circle cx={cx} cy={cy} r={r} fill={colors.ocean} stroke={colors.rim} strokeWidth={4} />
      <path d={`M ${cx - 230} ${cy - 190} Q ${cx - 120} ${cy - 330} ${cx} ${cy - 300} Q ${cx + 90} ${cy - 290} ${cx + 160} ${cy - 250} L ${cx + 120} ${cy - 160} Z`} fill={colors.land} opacity={0.9} />
      <path d={`M ${cx - 70} ${cy - r + 8} L ${cx} ${top + 8} L ${cx + 70} ${cy - r + 8} Z`} fill="#8a96a3" stroke={colors.white} strokeWidth={3} />
      <rect x={cx - 12} y={top - 14} width={54} height={22} rx={6} fill="#20262f" stroke={colors.white} strokeWidth={3} />
      {ring > 0 ? <circle cx={cx} cy={cy} r={r + 60} fill="none" stroke={colors.frost} strokeWidth={4} strokeDasharray="14 12" opacity={ring} /> : null}
      {shots.map((p, k) =>
        p > 0 ? (
          <g key={k}>
            <polyline points={path(k, p)} fill="none" stroke={colorsK[k]} strokeWidth={5} strokeDasharray={k === 2 ? undefined : "2 12"} strokeLinecap="round" />
            {p < 1 || k < 2 ? <circle cx={ball(k, Math.min(1, p))[0]} cy={ball(k, Math.min(1, p))[1]} r={14} fill={colorsK[k]} stroke="#000" strokeWidth={2} /> : null}
          </g>
        ) : null,
      )}
    </svg>
  );
};

/** The Kessler chain: one collision → 2 → 4 → 8 → 16. `p` 0..1 reveals the generations. */
export const ChainDiagram: React.FC<{ p: number; zoom?: number }> = ({ p, zoom = 1 }) => {
  const gens = 5;
  const nodes: { x: number; y: number; g: number; px?: number; py?: number }[] = [];
  for (let g = 0; g < gens; g++) {
    const count = 2 ** g;
    for (let i = 0; i < count; i++) {
      const x = 200 + g * 380;
      const y = 540 + ((i + 0.5) / count - 0.5) * (g === 0 ? 0 : 760);
      const parent = g === 0 ? undefined : nodes.find((nn) => nn.g === g - 1 && Math.floor(i / 2) === nodes.filter((m) => m.g === g - 1).indexOf(nn));
      nodes.push({ x, y, g, px: parent?.x, py: parent?.y });
    }
  }
  const shown = (g: number) => interpolate(p * gens, [g, g + 0.6], [0, 1], cl);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <g transform={`translate(960 540) scale(${zoom}) translate(-960 -540)`}>
        {nodes.map((n, i) =>
          n.px !== undefined ? (
            <line key={`l${i}`} x1={n.px} y1={n.py} x2={lerp(n.px, n.x, shown(n.g))} y2={lerp(n.py!, n.y, shown(n.g))} stroke={colors.dead} strokeWidth={4} opacity={0.8} />
          ) : null,
        )}
        {nodes.map((n, i) => {
          const s = shown(n.g);
          if (s <= 0) return null;
          const r = 30 - n.g * 3;
          return (
            <g key={i} opacity={s}>
              <circle cx={n.x} cy={n.y} r={r * 1.9 * s} fill={colors.hot} opacity={0.25} />
              <path d={`M ${n.x - r} ${n.y} L ${n.x - r * 0.2} ${n.y - r * 0.4} L ${n.x} ${n.y - r} L ${n.x + r * 0.3} ${n.y - r * 0.3} L ${n.x + r} ${n.y} L ${n.x + r * 0.2} ${n.y + r * 0.4} L ${n.x} ${n.y + r} L ${n.x - r * 0.3} ${n.y + r * 0.3} Z`} fill={colors.gold} stroke={colors.hot} strokeWidth={3} />
            </g>
          );
        })}
        {[0, 1, 2, 3, 4].map((g) => (
          <text key={g} x={200 + g * 380} y={1010} textAnchor="middle" fill={colors.white} opacity={shown(g)} fontFamily={fonts.mono} fontWeight={600} fontSize={40}>
            {2 ** g}
          </text>
        ))}
      </g>
    </svg>
  );
};

/** A radar / tracking screen. blips: number of blips shown; lost: fraction fading; sweep from frame. */
export const RadarScreen: React.FC<{ blips: number; lost?: number; seed?: number; x?: number; y?: number; size?: number; haze?: number; color?: string }> = ({ blips, lost = 0, seed = 4, x = 960, y = 560, size = 760, haze = 0, color = colors.ok }) => {
  const f = useCurrentFrame();
  const r = size / 2;
  const ang = (f / 45) * Math.PI * 2;
  const pts = React.useMemo(() => {
    const g = rng(seed);
    return Array.from({ length: 2400 }, () => {
      const a = g() * Math.PI * 2;
      const d = Math.sqrt(g()) * 0.95;
      return { a, d, k: g() };
    });
  }, [seed]);
  const hz = React.useMemo(() => {
    const g = rng(seed + 9);
    return Array.from({ length: 900 }, () => ({ a: g() * Math.PI * 2, d: Math.sqrt(g()) * 0.95 }));
  }, [seed]);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="rg">
          <stop offset="0%" stopColor="#0b2a1a" />
          <stop offset="100%" stopColor="#04110a" />
        </radialGradient>
      </defs>
      <circle cx={x} cy={y} r={r} fill="url(#rg)" stroke={color} strokeWidth={4} />
      {[0.33, 0.66].map((k) => (
        <circle key={k} cx={x} cy={y} r={r * k} fill="none" stroke={color} strokeOpacity={0.3} strokeWidth={2} />
      ))}
      <line x1={x - r} y1={y} x2={x + r} y2={y} stroke={color} strokeOpacity={0.25} strokeWidth={2} />
      <line x1={x} y1={y - r} x2={x} y2={y + r} stroke={color} strokeOpacity={0.25} strokeWidth={2} />
      <path d={`M ${x} ${y} L ${x + r * Math.cos(ang)} ${y + r * Math.sin(ang)} A ${r} ${r} 0 0 0 ${x + r * Math.cos(ang - 0.5)} ${y + r * Math.sin(ang - 0.5)} Z`} fill={color} opacity={0.18} />
      <line x1={x} y1={y} x2={x + r * Math.cos(ang)} y2={y + r * Math.sin(ang)} stroke={color} strokeWidth={3} />
      {haze > 0 ? hz.map((h, i) => <circle key={`h${i}`} cx={x + r * h.d * Math.cos(h.a)} cy={y + r * h.d * Math.sin(h.a)} r={1.6} fill="#c9a57a" opacity={haze * 0.7} />) : null}
      {pts.slice(0, Math.floor(blips)).map((b, i) => {
        const gone = b.k < lost ? 1 : 0;
        const op = gone ? Math.max(0, 1 - (f % 30) / 30) * 0.4 : 0.95;
        return <circle key={i} cx={x + r * b.d * Math.cos(b.a)} cy={y + r * b.d * Math.sin(b.a)} r={i < 60 ? 5 : 3.2} fill={i < 60 ? color : "#ff8a5c"} opacity={op} />;
      })}
    </svg>
  );
};

/** Desert launch site at dawn: sky gradient, dunes, a gantry; children draw rockets. */
export const LaunchSite: React.FC<{ children?: React.ReactNode; dawn?: number; clouds?: number }> = ({ children, dawn = 1, clouds = 0 }) => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, #121a38 0%, ${dawn > 0.5 ? "#3d3f6b" : "#2a3352"} 45%, ${dawn > 0.5 ? "#d98b5a" : "#7a7f90"} 78%, ${dawn > 0.5 ? "#f1c27d" : "#9aa0aa"} 100%)` }}>
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      {clouds > 0 ? (
        <g fill="#5b6070" opacity={clouds}>
          <ellipse cx={500} cy={260} rx={420} ry={70} />
          <ellipse cx={1300} cy={200} rx={520} ry={80} />
          <ellipse cx={980} cy={330} rx={380} ry={60} />
        </g>
      ) : null}
      <path d="M0 820 Q300 770 620 805 T1240 790 T1920 810 L1920 1080 L0 1080 Z" fill="#6b4f36" />
      <path d="M0 880 Q420 840 820 870 T1920 860 L1920 1080 L0 1080 Z" fill="#4a3626" />
      {/* gantry */}
      <g stroke="#2a2f38" strokeWidth={8} fill="none">
        <path d="M1240 840 L1240 420 M1300 840 L1300 420 M1240 420 L1300 420" />
        {Array.from({ length: 10 }, (_, i) => (
          <path key={i} d={`M1240 ${840 - i * 42} L1300 ${798 - i * 42}`} />
        ))}
      </g>
      <rect x={1080} y={840} width={320} height={22} fill="#3a3f48" />
    </svg>
    {children}
  </AbsoluteFill>
);

/** A rainy forest at dusk; a match that flares and goes out (p 0..1). */
export const RainyForest: React.FC<{ match: number }> = ({ match }) => {
  const f = useCurrentFrame();
  const drops = React.useMemo(() => {
    const g = rng(77);
    return Array.from({ length: 220 }, () => ({ x: g() * 1920, y: g() * 1080, v: 18 + g() * 10 }));
  }, []);
  const trees = React.useMemo(() => {
    const g = rng(78);
    return Array.from({ length: 26 }, (_, i) => ({ x: (i / 26) * 2000 - 40 + g() * 40, h: 380 + g() * 260, w: 120 + g() * 80, dark: g() }));
  }, []);
  const flame = match < 0.15 ? match / 0.15 : Math.max(0, 1 - (match - 0.15) / 0.5);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #2a3442 0%, #3c4757 60%, #2b3328 100%)" }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {trees.map((t, i) => (
          <g key={i}>
            <rect x={t.x - 8} y={900 - 80} width={16} height={80} fill="#2b2118" />
            <path d={`M ${t.x} ${900 - t.h} L ${t.x + t.w / 2} ${830} L ${t.x - t.w / 2} ${830} Z`} fill={t.dark > 0.5 ? "#1f3a2a" : "#28483a"} />
          </g>
        ))}
        <rect x={0} y={890} width={1920} height={190} fill="#22301f" />
        {drops.map((d, i) => {
          const y = (d.y + f * d.v) % 1120 - 40;
          return <line key={i} x1={d.x} y1={y} x2={d.x - 4} y2={y + 26} stroke="#a9c0d6" strokeWidth={2} opacity={0.45} />;
        })}
        {/* the match */}
        <g transform="translate(960 760) rotate(-20)">
          <rect x={-5} y={-10} width={10} height={130} fill="#d8b98a" />
          <ellipse cx={0} cy={-14} rx={9} ry={12} fill={flame > 0.05 ? "#5b2a1a" : "#222"} />
          {flame > 0 ? (
            <g opacity={flame}>
              <ellipse cx={0} cy={-40} rx={60 * flame} ry={70 * flame} fill="#ffb347" opacity={0.25} />
              <path d={`M0 -14 Q ${-16 * flame} ${-40 * flame} 0 ${-70 * flame - 14} Q ${16 * flame} ${-40 * flame} 0 -14`} fill="#ffcf6b" />
            </g>
          ) : (
            <path d={`M0 -26 Q -10 ${-60 - (f % 40)} 6 ${-110 - (f % 40)}`} stroke="#bbb" strokeWidth={3} fill="none" opacity={0.5} />
          )}
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** Horizontal timeline bar between two labels, filled to p. */
export const TimelineBar: React.FC<{ p: number; left: string; right: string; y?: number; color?: string }> = ({ p, left, right, y = 560, color = colors.gold }) => (
  <div style={{ position: "absolute", left: 260, right: 260, top: y }}>
    <div style={{ height: 26, background: "rgba(255,255,255,0.12)", border: "2px solid rgba(255,255,255,0.4)" }}>
      <div style={{ width: `${p * 100}%`, height: "100%", background: color }} />
    </div>
    <div style={{ display: "flex", justifyContent: "space-between", marginTop: 18, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.white }}>
      <span>{left}</span>
      <span>{right}</span>
    </div>
  </div>
);

/** Flat map of the same generic continents as the globe (equirectangular, blocky). */
export const GenericMap: React.FC<{ x?: number; y?: number; w?: number; h?: number; land?: string; ocean?: string; children?: React.ReactNode }> = ({ x = 0, y = 0, w = 1920, h = 1080, land = "#2f4f3a", ocean = "#0b2038", children }) => {
  const cells = React.useMemo(() => {
    const out: { i: number; j: number }[] = [];
    const nx = 96;
    const ny = 48;
    for (let j = 0; j < ny; j++)
      for (let i = 0; i < nx; i++) {
        const lon = (i / nx) * Math.PI * 2 - Math.PI;
        const lat = Math.PI / 2 - ((j + 0.5) / ny) * Math.PI;
        const v: [number, number, number] = [Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon)];
        if (Math.abs(v[1]) > 0.88) continue;
        if (landValueRef(v[0] * 2.2, v[1] * 2.2, v[2] * 2.2) > -0.05) out.push({ i, j });
      }
    return out;
  }, []);
  const cw = w / 96;
  const ch = h / 48;
  return (
    <svg width={w} height={h} style={{ position: "absolute", left: x, top: y }}>
      <rect width={w} height={h} fill={ocean} />
      {cells.map((c, k) => (
        <rect key={k} x={c.i * cw} y={c.j * ch} width={cw + 0.6} height={ch + 0.6} fill={land} />
      ))}
      {children}
    </svg>
  );
};

/** Map cell centers that are land (for city lights), in map pixels. */
export const landPoints = (w: number, h: number, n: number, seed = 3) => {
  const g = rng(seed);
  const out: [number, number][] = [];
  let guard = 0;
  while (out.length < n && guard++ < n * 40) {
    const u = g();
    const vv = g();
    const lon = u * Math.PI * 2 - Math.PI;
    const lat = Math.PI / 2 - vv * Math.PI;
    const v: [number, number, number] = [Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon)];
    if (Math.abs(v[1]) > 0.8) continue;
    if (landValueRef(v[0] * 2.2, v[1] * 2.2, v[2] * 2.2) > 0.1) out.push([u * w, vv * h]);
  }
  return out;
};

/** City skyline at dusk or night with lit windows; `lit` 0..1. */
export const Skyline: React.FC<{ night?: number; lit?: number; children?: React.ReactNode }> = ({ night = 0, lit = 1, children }) => {
  const b = React.useMemo(() => {
    const g = rng(31);
    const out: { x: number; w: number; h: number }[] = [];
    let x = -20;
    while (x < 1940) {
      const w = 70 + g() * 120;
      out.push({ x, w, h: 160 + g() * 420 });
      x += w + 6;
    }
    return out;
  }, []);
  const sky = night > 0.5 ? "linear-gradient(180deg, #050914 0%, #0f1a36 70%, #1d2a4f 100%)" : "linear-gradient(180deg, #1a2550 0%, #6a4a7a 55%, #e08a5a 85%, #f2b36d 100%)";
  return (
    <AbsoluteFill style={{ background: sky }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {b.map((q, i) => (
          <g key={i}>
            <rect x={q.x} y={880 - q.h} width={q.w} height={q.h + 10} fill={night > 0.5 ? "#0b1226" : "#1c2238"} />
            {Array.from({ length: Math.floor(q.h / 34) }, (_, r) =>
              Array.from({ length: Math.floor(q.w / 26) }, (_, c) => ((r * 7 + c * 13 + i * 5) % 5 < 3 ? <rect key={`${r}-${c}`} x={q.x + 8 + c * 26} y={880 - q.h + 14 + r * 34} width={12} height={16} fill={colors.window} opacity={lit * 0.9} /> : null)),
            )}
          </g>
        ))}
        <rect x={0} y={880} width={1920} height={200} fill="#0a0d16" />
        <line x1={0} y1={980} x2={1920} y2={980} stroke="#f2c230" strokeWidth={6} strokeDasharray="60 50" opacity={0.6} />
      </svg>
      {children}
    </AbsoluteFill>
  );
};

/** Altitude-vs-time chart: how long debris stays. low/high: 0..1 drawing progress of the two lines. */
export const DecayChart: React.FC<{ low: number; high: number; highLen?: number }> = ({ low, high, highLen = 1 }) => {
  const X0 = 300;
  const X1 = 1680;
  const Y = (mi: number) => 860 - (mi / 600) * 640;
  const X = (yr: number) => X0 + (yr / 100) * (X1 - X0);
  const lowPath: string[] = [];
  for (let i = 0; i <= 60; i++) {
    const yr = (i / 60) * 6;
    const mi = 340 - 240 * Math.pow(yr / 6, 2.2);
    if (i / 60 <= low) lowPath.push(`${X(yr)},${Y(mi)}`);
  }
  const highPath: string[] = [];
  for (let i = 0; i <= 100; i++) {
    const yr = (i / 100) * 100 * highLen;
    const mi = 500 - 70 * (yr / 100);
    if (i / 100 <= high) highPath.push(`${X(yr)},${Y(mi)}`);
  }
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <rect x={X0} y={Y(100)} width={X1 - X0} height={Y(0) - Y(100)} fill="#e2452f" opacity={0.18} />
      <text x={X1 - 10} y={Y(100) + 40} textAnchor="end" fill={colors.hot} fontFamily={fonts.mono} fontWeight={600} fontSize={28}>
        THICKER AIR: DEBRIS BURNS UP
      </text>
      <line x1={X0} y1={Y(0)} x2={X1} y2={Y(0)} stroke={colors.white} strokeWidth={4} />
      <line x1={X0} y1={Y(0)} x2={X0} y2={Y(600)} stroke={colors.white} strokeWidth={4} />
      {[0, 25, 50, 75, 100].map((yr) => (
        <text key={yr} x={X(yr)} y={Y(0) + 44} textAnchor="middle" fill={colors.white} fontFamily={fonts.mono} fontSize={28}>
          {yr === 0 ? "0" : `${yr} YR`}
        </text>
      ))}
      {[100, 340, 500].map((mi) => (
        <text key={mi} x={X0 - 16} y={Y(mi) + 10} textAnchor="end" fill={colors.white} fontFamily={fonts.mono} fontSize={28}>
          {mi} MI
        </text>
      ))}
      <polyline points={lowPath.join(" ")} fill="none" stroke={colors.shellLow} strokeWidth={8} strokeLinecap="round" />
      <polyline points={highPath.join(" ")} fill="none" stroke={colors.shellHigh} strokeWidth={8} strokeLinecap="round" />
    </svg>
  );
};
