import { Line as Line3 } from "@react-three/drei";
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { HeavyHaul, Pickup, Town, Transformer, Yard } from "../three/Ground";
import { Earth, FieldLines, ll, SpaceCanvas, spinFor, Stars } from "../three/Space";
import type { V3 } from "../three/Space";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp } from "./common";
import { AC, Cap, GeoMap, GIC, GRAY, GRID, GridLine, INK, llPath, mono, Navy, OK, OUT, Pin, proj, QDoc, QUEBEC, REAL, RealBg, RealFrame, RealTag, RED, serif, Svg, TagAt, XfmrCut, XfmrIcon } from "./kit";
import type { MapView } from "./kit";

/*
 * Part D, shots 70–91: "The current in the ground". The storm drives a steady current through the ground and
 * into long grounded wires: the 1859 telegraph (REAL), today's grid, the transformer, Québec 1989 (REAL),
 * New Jersey 1989 and South Africa 2003 (REAL), and why a big transformer is hard to replace.
 */

const MONO = "IBM Plex Mono";
const SERIF = "EB Garamond";
const PARCH = colors.parchment;
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

/** Text that opens up inside a RealTag when its word is spoken. */
const Rev: React.FC<{ a: number; w?: number; children: React.ReactNode }> = ({ a, w = 900, children }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 10);
  return <span style={{ display: "inline-block", maxWidth: p * w, opacity: p, overflow: "hidden", whiteSpace: "nowrap", verticalAlign: "bottom" }}>{children}</span>;
};

// =====================================================================
// The ground cross-section with a wire on poles (shots 72, 73, 77, 78)
// =====================================================================

type Geo = { g: number; w: number; x0: number; x1: number; poles: number[]; flow: number };
const GEO_A: Geo = { g: 560, w: 300, x0: 330, x1: 1590, poles: [540, 750, 960, 1170, 1380], flow: 170 };
const GEO_B: Geo = { g: GRID.ground, w: GRID.wire, x0: GRID.t1, x1: GRID.t2, poles: GRID.towers, flow: 120 };

/** The ground band, drawn exactly as GridLine draws it (so the two can cross-fade), with deeper strata below. */
const Band: React.FC<{ g: number; deep?: boolean }> = ({ g, deep }) => (
  <g>
    <rect x={-400} y={g} width={2720} height={1500 - g} fill="#2a2520" />
    <line x1={-400} x2={2320} y1={g} y2={g} stroke="#7b705c" strokeWidth={5} />
    {Array.from({ length: 30 }, (_, i) => (
      <line key={i} x1={20 + i * 66} x2={50 + i * 66} y1={g + 34 + ((i * 37) % 3) * 30} y2={g + 34 + ((i * 37) % 3) * 30} stroke="#4a4136" strokeWidth={4} strokeLinecap="round" />
    ))}
    {deep
      ? Array.from({ length: 44 }, (_, i) => {
          const x = -40 + ((i * 173) % 2000);
          const y = g + 130 + ((i * 59) % 7) * 44;
          return <line key={`d${i}`} x1={x} x2={x + 26 + (i % 3) * 14} y1={y} y2={y} stroke="#4a4136" strokeWidth={4} strokeLinecap="round" />;
        })
      : null}
    {deep ? <path d={`M -400 ${g + 300} Q 400 ${g + 262} 960 ${g + 300} T 2320 ${g + 290}`} stroke="#3a322a" strokeWidth={6} fill="none" /> : null}
  </g>
);

/** y of the meandering ground current at x. */
const flowY = (geo: Geo, x: number, f: number, wav: number) => geo.g + geo.flow + wav * (30 * Math.sin(x / 150 + f / 45) + 14 * Math.sin(x / 61 - f / 30));
const flowPath = (geo: Geo, f: number, wav: number) =>
  Array.from({ length: 81 }, (_, i) => {
    const x = -160 + i * 28;
    return `${i ? "L" : "M"}${x} ${flowY(geo, x, f, wav).toFixed(1)}`;
  }).join(" ");

/** The gold current in the ground; `seek` 0..1 adds tendrils that reach up and pull back. */
const GroundFlow: React.FC<{ geo: Geo; f: number; p?: number; wav?: number; seek?: number; skip?: number[] }> = ({ geo, f, p = 1, wav = 1, seek = 0, skip = [] }) => {
  const d = flowPath(geo, f, wav);
  const dash = -(f * 2.2) % 40;
  return (
    <g opacity={p} fill="none" strokeLinecap="round">
      <path d={d} stroke={GIC} strokeWidth={16} opacity={0.26} />
      <path d={d} stroke={GIC} strokeWidth={7} strokeDasharray="22 18" strokeDashoffset={dash} />
      {seek > 0.01
        ? [150, 420, 700, 1010, 1260, 1520, 1790].map((x, k) => {
            if (skip.includes(k)) return null;
            const y0 = flowY(geo, x, f, wav);
            const reach = (geo.flow - 34) * seek * (0.5 + 0.5 * Math.sin(f / 11 + k * 2.1));
            const lean = 26 * Math.sin(f / 17 + k);
            return (
              <g key={k}>
                <path d={`M ${x} ${y0} Q ${x + lean} ${y0 - reach * 0.5} ${x + lean * 0.4} ${y0 - reach}`} stroke={GIC} strokeWidth={5} strokeDasharray="12 12" strokeDashoffset={dash} opacity={0.85} />
                <circle cx={x + lean * 0.4} cy={y0 - reach} r={6} fill={GIC} />
              </g>
            );
          })
        : null}
    </g>
  );
};

/** The 1859-style line: wooden poles, one sagging wire, a lead down to a ground plate at each end. `wire` 0..1 draws it in. */
const Telegraph: React.FC<{ geo: Geo; p?: number; wire?: number }> = ({ geo, p = 1, wire = 1 }) => {
  const { g, w, x0, x1, poles } = geo;
  const xs = [x0, ...poles, x1];
  const sag = xs.slice(0, -1).map((x, i) => `M ${x} ${w} Q ${(x + xs[i + 1]) / 2} ${w + 22} ${xs[i + 1]} ${w}`).join(" ");
  return (
    <g opacity={p}>
      {poles.map((x, i) => {
        const q = clamp01(wire * 2.4 - i * 0.2);
        return (
          <g key={x} opacity={q} transform={`translate(0 ${(1 - q) * 30})`}>
            <rect x={x - 8} y={w - 30} width={16} height={g - w + 30} fill="#6b4a2b" stroke={OUT} strokeWidth={4} />
            <rect x={x - 46} y={w + 4} width={92} height={12} fill="#6b4a2b" stroke={OUT} strokeWidth={4} />
            <rect x={x - 7} y={w - 12} width={14} height={18} rx={5} fill="#9fd0c8" stroke={OUT} strokeWidth={3} />
          </g>
        );
      })}
      <path d={sag} stroke={INK} strokeWidth={5} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - clamp01(wire * 1.6 - 0.5)} />
      {[x0, x1].map((x, i) => {
        const q = clamp01(wire * 3 - 1.6 - i * 0.3);
        return (
          <g key={x} opacity={q}>
            <path d={`M ${x} ${w} L ${x} ${g + 40}`} stroke={INK} strokeWidth={5} />
            <rect x={x - 34} y={g + 40} width={68} height={14} rx={3} fill="#9fb0c8" stroke={OUT} strokeWidth={3} />
            <circle cx={x} cy={w} r={7} fill={INK} />
          </g>
        );
      })}
    </g>
  );
};

/** Gold current through the wire: up the first lead (a), along the wire (b), down the second lead (c); each 0..1. */
const WireGold: React.FC<{ geo: Geo; f: number; a: number; b: number; c: number; wav?: number; o?: number }> = ({ geo, f, a, b, c, wav = 1, o = 1 }) => {
  const { w, x0, x1 } = geo;
  const dash = -(f * 2.2) % 40;
  const yA = flowY(geo, x0, f, wav);
  const yC = flowY(geo, x1, f, wav);
  const xs = [x0, ...geo.poles, x1];
  const total = x1 - x0;
  const along = xs
    .slice(0, -1)
    .map((x, i) => {
      const nx = xs[i + 1];
      const u = clamp01((b * total - (x - x0)) / (nx - x));
      if (u <= 0) return "";
      // part of the sagging span, cut at u (de Casteljau on the quadratic)
      const cx = (x + nx) / 2;
      const cy = w + 22;
      const ax = x + (cx - x) * u;
      const ay = w + (cy - w) * u;
      const bx = cx + (nx - cx) * u;
      const by = cy + (w - cy) * u;
      return `M ${x} ${w} Q ${ax.toFixed(1)} ${ay.toFixed(1)} ${(ax + (bx - ax) * u).toFixed(1)} ${(ay + (by - ay) * u).toFixed(1)}`;
    })
    .join(" ");
  const d = `${a > 0.01 ? `M ${x0} ${yA} L ${x0} ${yA + (w - yA) * a}` : ""} ${along} ${c > 0.01 ? `M ${x1} ${w} L ${x1} ${w + (yC - w) * c}` : ""}`;
  if (a < 0.01) return null;
  return (
    <g fill="none" strokeLinecap="round" opacity={o}>
      <path d={d} stroke={GIC} strokeWidth={18} opacity={0.28} />
      <path d={d} stroke={GIC} strokeWidth={8} strokeDasharray="22 18" strokeDashoffset={dash} />
    </g>
  );
};

/** Night sky for the cross-section shots (so the ground reads as ground). */
const Sky: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(180deg, #060a18 0%, #0c1530 55%, #16244a 100%)" }}>
    <Svg>
      {Array.from({ length: 70 }, (_, i) => (
        <circle key={i} cx={(i * 397) % 1920} cy={(i * 211) % 620} r={1 + (i % 3) * 0.7} fill="#dfe8ff" opacity={0.25 + ((i * 7) % 5) * 0.1} />
      ))}
    </Svg>
  </AbsoluteFill>
);

const ZOOM = 1.6;
const zoomStyle = (z: number): React.CSSProperties => ({ transform: `scale(${1 + (ZOOM - 1) * z})`, transformOrigin: "960px 930px" });

// ---------------------------------------------------------------------
// 70 · THE PART THAT MATTERS MOST (card over the night town's power line)
// ---------------------------------------------------------------------
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 2, 12);
  return (
    <AbsoluteFill>
      <Town frame={f + 900} camera={{ position: [-6 + f * 0.03, 9, 26], target: [0, 15, -96], fov: 40 }} lights={0.55} porch={1} aurora={0.75} />
      <AbsoluteFill style={{ background: "rgba(4,8,20,0.35)", opacity: p }} />
      <div style={{ position: "absolute", left: 960, top: 400, translate: "-50% -50%", rotate: "-1deg", scale: String(0.94 + 0.06 * p + f * 0.0004), opacity: p, background: PARCH, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "30px 76px", textAlign: "center", whiteSpace: "nowrap" }}>
        <div style={{ ...mono, fontSize: 40, letterSpacing: 8, color: "#5a4a30" }}>THE PART THAT</div>
        <div style={{ ...serif, fontSize: 124, letterSpacing: 4, lineHeight: 1.05 }}>MATTERS MOST</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 71 · A SHAKING FIELD DRIVES CURRENT THROUGH THE GROUND (3D Earth)
// ---------------------------------------------------------------------
const GROUND_ARCS: V3[][] = Array.from({ length: 6 }, (_, j) =>
  Array.from({ length: 26 }, (_, i) => {
    const lon = -128 + i * 2.7;
    return ll(lon, 33 + j * 4.6 + 2.6 * Math.sin(lon / 8 + j * 1.3), 10.14);
  }),
);
const SUN71: V3 = [0.75, 0.2, 0.62];
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const shake = ramp(f, at(71, "S107:field"), at(71, "S107:shakes") + 14);
  const cur = ramp(f, at(71, "S107:pushes"), at(71, "S107:current"));
  const inset = ramp(f, at(71, "S107:through") - 4, at(71, "S107:through") + 10);
  const cx = 1500;
  const cy = 430;
  const r = 215;
  const gy = cy - 40;
  const dash = -(f * 2.2) % 40;
  return (
    <AbsoluteFill style={{ background: colors.space }}>
      <SpaceCanvas camera={{ position: [8 - f * 0.004, 6, 43 - f * 0.012], target: [8, 1.6, 0], fov: 40 }} sun={SUN71}>
        <Stars />
        <Earth spin={spinFor(-96) + f * 0.0006} sun={SUN71} lights={0.8}>
          {cur > 0.01
            ? GROUND_ARCS.map((pts, i) => <Line3 key={i} points={pts} color={GIC} lineWidth={5} dashed dashSize={0.55} gapSize={0.4} dashOffset={-t * 1.1 - i * 0.3} transparent opacity={cur * 0.95} />)
            : null}
        </Earth>
        <FieldLines shake={shake} t={t} opacity={0.5 + 0.25 * shake} />
      </SpaceCanvas>
      <Svg>
        <defs>
          <clipPath id="d71-inset">
            <circle cx={cx} cy={cy} r={r} />
          </clipPath>
        </defs>
        <g opacity={inset} transform={`translate(${(1 - inset) * 40} 0)`}>
          <path d={`M 900 440 L ${cx - r} ${cy}`} stroke={INK} strokeWidth={4} strokeDasharray="10 8" />
          <circle cx={900} cy={440} r={12} fill="none" stroke={INK} strokeWidth={4} />
          <g clipPath="url(#d71-inset)">
            <rect x={cx - r} y={cy - r} width={r * 2} height={r * 2} fill="#0c1530" />
            <rect x={cx - r} y={gy} width={r * 2} height={r * 2} fill="#2a2520" />
            <line x1={cx - r} x2={cx + r} y1={gy} y2={gy} stroke="#7b705c" strokeWidth={5} />
            {Array.from({ length: 16 }, (_, i) => (
              <line key={i} x1={cx - r + 10 + ((i * 83) % 400)} x2={cx - r + 40 + ((i * 83) % 400)} y1={gy + 30 + (i % 5) * 38} y2={gy + 30 + (i % 5) * 38} stroke="#4a4136" strokeWidth={4} strokeLinecap="round" />
            ))}
            {[-54, -20, 22].map((k, i) => (
              <path key={k} d={`M ${cx + k * 3} ${gy} l 0 -${24 + i * 10} m -14 ${14 + i * 4} l 14 -12 l 14 12`} stroke="#3d5a48" strokeWidth={5} fill="none" strokeLinecap="round" />
            ))}
            {[0, 1].map((k) => {
              const d = Array.from({ length: 24 }, (_, i) => {
                const x = cx - r - 20 + i * 22;
                return `${i ? "L" : "M"}${x} ${(gy + 92 + k * 76 + 14 * Math.sin(x / 60 + f / 40 + k * 2)).toFixed(1)}`;
              }).join(" ");
              return (
                <g key={k} fill="none" strokeLinecap="round">
                  <path d={d} stroke={GIC} strokeWidth={16} opacity={0.26} />
                  <path d={d} stroke={GIC} strokeWidth={7} strokeDasharray="22 18" strokeDashoffset={dash} />
                </g>
              );
            })}
          </g>
          <circle cx={cx} cy={cy} r={r} fill="none" stroke={INK} strokeWidth={6} />
        </g>
      </Svg>
      <Cap text="A SHAKING FIELD DRIVES CURRENT THROUGH THE GROUND" size={36} a={at(71, "S107:pushes")} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 72 · LOOKING FOR AN EASY PATH   73 · WE BUILT IT ONE
// ---------------------------------------------------------------------
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill style={zoomStyle(1)}>
        <Sky />
        <Svg>
          <Band g={GEO_A.g} deep />
          <GroundFlow geo={GEO_A} f={f} p={ramp(f, 0, 8, 0.4, 1)} seek={ramp(f, 4, 26)} />
        </Svg>
      </AbsoluteFill>
      <Cap text="LOOKING FOR AN EASY PATH" a={at(72, "S108:looking")} />
    </AbsoluteFill>
  );
};

const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + 76; // continues shot 72's motion
  const z = 1 - ramp(f, 0, 26);
  const wire = ramp(f, 4, 44);
  const b = beatAt(73, 0);
  const bar = ramp(f, b, b + 14);
  const up = at(73, "S110:connected");
  const a = ramp(f, up, up + 16);
  const along = ramp(f, up + 12, up + 44);
  const c = ramp(f, up + 40, up + 54);
  const { x0, x1, w, g: gy } = GEO_A;
  const ends = ramp(f, at(73, "S110:ground"), at(73, "S110:ground") + 10);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={zoomStyle(z)}>
        <Sky />
        <Svg>
          <Band g={GEO_A.g} deep />
          <GroundFlow geo={GEO_A} f={g} seek={1 - 0.6 * along} skip={a > 0.01 ? [1, 5] : []} />
          <Telegraph geo={GEO_A} wire={wire} />
          <WireGold geo={GEO_A} f={g} a={a} b={along} c={c} />
          {/* scale bar under the wire */}
          <g opacity={bar}>
            <path d={`M ${x0 + 20} ${w + 96} L ${x0 + 20 + (x1 - x0 - 40) * bar} ${w + 96} M ${x0 + 20} ${w + 80} L ${x0 + 20} ${w + 112} M ${x1 - 20} ${w + 80} L ${x1 - 20} ${w + 112}`} stroke={INK} strokeWidth={5} fill="none" strokeLinecap="round" />
            <rect x={960 - 330} y={w + 68} width={660} height={56} fill="#0c1530" />
            <text x={960} y={w + 110} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={38} fill={INK} letterSpacing={4}>
              HUNDREDS OF MILES OF WIRE
            </text>
          </g>
          {[x0, x1].map((x, i) => {
            const q = i === 0 ? ends : ramp(f, at(73, "S110:both"), at(73, "S110:both") + 10);
            return (
              <g key={x} opacity={q}>
                <circle cx={x} cy={gy + 46} r={58 - 8 * q + 3 * Math.sin(f / 6)} fill="none" stroke={GIC} strokeWidth={5} />
                <text x={x + (i ? 76 : -76)} y={gy - 26} textAnchor={i ? "start" : "end"} fontFamily={MONO} fontWeight={600} fontSize={30} fill={GIC} letterSpacing={3}>
                  GROUNDED
                </text>
              </g>
            );
          })}
        </Svg>
      </AbsoluteFill>
      <Cap text="WE BUILT IT ONE" a={at(73, "S109:built")} out={up - 12} />
      <Cap text="GROUNDED AT BOTH ENDS" a={up} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 1859: the telegraph desk (74), Boston–Portland (75), the reply (76)
// =====================================================================

const MORSE = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 0, 0, 1];

/** A glass battery jar with two plates. ~110 × 170 at s = 1; (x, y) is the middle of its base. `off` grays the liquid. */
const Jar: React.FC<{ x: number; y: number; s?: number; off?: number }> = ({ x, y, s = 1, off = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} strokeLinejoin="round">
    <rect x={-50} y={-160} width={100} height={160} rx={10} fill="rgba(159,208,200,0.2)" stroke={OUT} strokeWidth={5} />
    <rect x={-45} y={-112} width={90} height={107} rx={6} fill={off > 0.5 ? "#5a6470" : "#3f8fb8"} opacity={0.75} />
    <rect x={-30} y={-176} width={16} height={130} fill="#9aa3ad" stroke={OUT} strokeWidth={4} />
    <rect x={14} y={-176} width={16} height={130} fill="#b87333" stroke={OUT} strokeWidth={4} />
    <rect x={-56} y={-166} width={112} height={12} rx={4} fill="#6b4a2b" stroke={OUT} strokeWidth={4} />
  </g>
);

/** A strip of telegraph tape with dots and dashes; `shift` slides the marks, `burn` 0..1 scorches its right end. */
const Tape: React.FC<{ x: number; y: number; len: number; h?: number; shift?: number; burn?: number; id: string; marks?: number }> = ({ x, y, len, h = 44, shift = 0, burn = 0, id, marks = 1 }) => (
  <g>
    <defs>
      <clipPath id={id}>
        <rect x={x} y={y - h / 2} width={len} height={h} />
      </clipPath>
      <linearGradient id={`${id}-b`} x1={0} x2={1}>
        <stop offset={Math.max(0, 0.62 - 0.3 * burn)} stopColor="#2a140a" stopOpacity={0} />
        <stop offset={1} stopColor="#1a0c06" stopOpacity={0.95 * burn} />
      </linearGradient>
    </defs>
    <rect x={x} y={y - h / 2} width={len} height={h} fill="#f1e6c4" stroke={OUT} strokeWidth={4} />
    <g clipPath={`url(#${id})`} opacity={marks}>
      {(() => {
        const out: React.ReactNode[] = [];
        let px = x - 120 + (shift % 120);
        for (let i = 0; i < 80 && px < x + len + 40; i++) {
          const m = MORSE[(i + 320 - Math.floor(shift / 120) * 3) % MORSE.length];
          const w = m ? 40 : 12;
          out.push(<rect key={i} x={px} y={y - 6} width={w} height={12} rx={5} fill="#1a1a1a" />);
          px += w + (i % 3 === 2 ? 40 : 16);
        }
        return out;
      })()}
    </g>
    {burn > 0.01 ? <rect x={x} y={y - h / 2} width={len} height={h} fill={`url(#${id}-b)`} /> : null}
  </g>
);

const Flame: React.FC<{ x: number; y: number; p: number; f: number; s?: number }> = ({ x, y, p, f, s = 1 }) => {
  if (p < 0.01) return null;
  const k = Math.sin(f / 2.3) * 6;
  const k2 = Math.sin(f / 3.1 + 1) * 5;
  return (
    <g transform={`translate(${x} ${y}) scale(${s * p})`}>
      <path d={`M -22 0 Q -34 -34 ${-6 + k} -62 Q ${-2 + k2} -40 ${12 + k} -84 Q 38 -40 24 0 Z`} fill="#f2812e" stroke={OUT} strokeWidth={4} strokeLinejoin="round" />
      <path d={`M -9 0 Q -14 -20 ${2 + k2} -40 Q 16 -20 10 0 Z`} fill="#ffe27a" />
    </g>
  );
};

const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(74, 0);
  const b2 = beatAt(74, 1);
  const sp = ramp(f, b1, b1 + 4) * (1 - ramp(f, b1 + 30, b1 + 44));
  const flick = sp * (0.55 + 0.45 * Math.sin(f * 2.4));
  const burn = ramp(f, b2 - 4, b2 + 22);
  const tick = Math.sin(f / 3.2) > 0.3 ? 1 : 0; // the sounder's bar clicks
  const keyDown = sp > 0.3 ? 1 : 0;
  return (
    <RealBg>
      <Svg style={{ transform: `scale(${1.18 + f * 0.00015})`, transformOrigin: "960px 760px" }}>
        {/* wall: a board with the line coming in */}
        <rect x={0} y={0} width={1920} height={612} fill="rgba(0,0,0,0.18)" />
        <line x1={0} x2={1920} y1={470} y2={470} stroke="rgba(232,193,90,0.16)" strokeWidth={6} />
        <path d="M 1010 622 C 1060 420 1300 240 1920 190" stroke="#1b1a18" strokeWidth={6} fill="none" />
        {/* desk */}
        <path d="M 150 612 L 1770 612 L 1900 800 L 20 800 Z" fill="#6b4a2b" stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
        <rect x={20} y={800} width={1880} height={300} fill="#4a3220" stroke={OUT} strokeWidth={5} />
        {[250, 700, 1150, 1600].map((k) => (
          <path key={k} d={`M ${k} 640 q 120 12 260 0`} stroke="rgba(0,0,0,0.18)" strokeWidth={4} fill="none" />
        ))}
        {/* wires on the desk: jars → sounder → key */}
        <path d="M 1500 520 C 1420 470 1330 560 1290 620 M 1150 690 C 1090 720 1030 720 990 700 M 1640 520 C 1640 440 1560 430 1540 520" stroke="#7a2e22" strokeWidth={6} fill="none" strokeLinecap="round" />
        {/* the paper-tape register */}
        <g>
          <rect x={210} y={690} width={300} height={30} rx={4} fill="#4a3220" stroke={OUT} strokeWidth={5} />
          <path d="M 250 690 L 262 560 M 400 690 L 388 560" stroke="#c9a23c" strokeWidth={10} strokeLinecap="round" />
          <circle cx={325} cy={548} r={74} fill="#f1e6c4" stroke={OUT} strokeWidth={5} />
          <circle cx={325} cy={548} r={50} fill="none" stroke="rgba(26,26,26,0.25)" strokeWidth={3} />
          <g transform={`rotate(${f * 1.4} 325 548)`}>
            <circle cx={325} cy={548} r={20} fill="#c9a23c" stroke={OUT} strokeWidth={5} />
            <path d="M 325 532 L 325 564 M 309 548 L 341 548" stroke={OUT} strokeWidth={4} />
          </g>
          <Tape id="d74-tape" x={372} y={640} len={330} shift={f * 1.6} burn={burn} />
          <rect x={440} y={606} width={46} height={84} rx={6} fill="#c9a23c" stroke={OUT} strokeWidth={5} />
          <Flame x={690} y={626} p={ramp(f, b2 + 4, b2 + 16)} f={f} s={1.15} />
          {burn > 0.3 ? <path d={`M 690 ${540 - (f - b2) * 0.8} q ${10 * Math.sin(f / 6)} -30 0 -60`} stroke="rgba(233,241,251,0.3)" strokeWidth={6} fill="none" strokeLinecap="round" opacity={ramp(f, b2 + 14, b2 + 24)} /> : null}
        </g>
        {/* the key */}
        <g>
          <rect x={790} y={700} width={250} height={26} rx={4} fill="#4a3220" stroke={OUT} strokeWidth={5} />
          <rect x={872} y={652} width={22} height={48} fill="#c9a23c" stroke={OUT} strokeWidth={4} />
          <g transform={`rotate(${-4 + keyDown * 5} 883 652)`}>
            <rect x={806} y={642} width={206} height={16} rx={6} fill="#c9a23c" stroke={OUT} strokeWidth={5} />
            <rect x={990} y={616} width={12} height={28} fill="#1b1a18" />
            <ellipse cx={996} cy={610} rx={30} ry={13} fill="#1b1a18" stroke={OUT} strokeWidth={4} />
          </g>
          <rect x={812} y={678} width={18} height={22} fill="#c9a23c" stroke={OUT} strokeWidth={4} />
        </g>
        {/* the sounder */}
        <g>
          <rect x={1110} y={700} width={220} height={26} rx={4} fill="#4a3220" stroke={OUT} strokeWidth={5} />
          {[1160, 1240].map((k) => (
            <g key={k}>
              <rect x={k - 30} y={600} width={60} height={100} rx={8} fill="#b87333" stroke={OUT} strokeWidth={5} />
              {[618, 636, 654, 672].map((yy) => (
                <line key={yy} x1={k - 30} x2={k + 30} y1={yy} y2={yy} stroke="rgba(20,22,28,0.4)" strokeWidth={3} />
              ))}
            </g>
          ))}
          <rect x={1300} y={560} width={14} height={140} fill="#c9a23c" stroke={OUT} strokeWidth={4} />
          <g transform={`rotate(${-3 + tick * 3} 1307 572)`}>
            <rect x={1120} y={566} width={196} height={14} rx={5} fill="#c9a23c" stroke={OUT} strokeWidth={5} />
          </g>
        </g>
        {/* battery jars */}
        <Jar x={1500} y={700} />
        <Jar x={1640} y={700} />
        {/* the spark at the key */}
        {sp > 0.01 ? (
          <g opacity={sp}>
            <circle cx={1010} cy={590} r={60 + 30 * flick} fill="#fff6c8" opacity={0.25 + 0.3 * flick} />
            <path d="M 1010 596 L 1036 556 L 1018 552 L 1052 500 M 1004 590 L 968 560 L 984 548 L 950 512 M 1020 600 L 1070 590 L 1062 574 L 1104 566" stroke="#fff6c8" strokeWidth={7} fill="none" strokeLinejoin="round" strokeLinecap="round" opacity={0.5 + 0.5 * flick} />
            <path d="M 1010 596 L 1036 556 L 1018 552 L 1052 500" stroke={GIC} strokeWidth={3} fill="none" />
          </g>
        ) : null}
      </Svg>
      <TagAt a={b1} text="OPERATORS SHOCKED" x={1150} y={330} anchor="center" size={40} />
      <TagAt a={b2} text="PAPER SET ALIGHT" x={560} y={330} anchor="center" size={40} />
      <RealTag year="1859" text={<Rev a={at(74, "S111:telegraph")}>THE TELEGRAPH</Rev>} a={2} />
      <RealFrame a={0} />
    </RealBg>
  );
};

const BP: MapView = { lon: -69.6, lat: 42.85, scale: 240 };
const BP_LINE: [number, number][] = [[-71.06, 42.36], [-70.93, 42.62], [-70.88, 42.84], [-70.78, 43.08], [-70.62, 43.3], [-70.45, 43.5], [-70.26, 43.66]];
/** Point at fraction u along the Boston–Portland line (screen px). */
const bpAt = (u: number): [number, number] => {
  const pts = BP_LINE.map(([lo, la]) => proj(BP, lo, la));
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  const total = seg.reduce((a, b) => a + b, 0);
  let d = clamp01(u) * total;
  for (let i = 0; i < seg.length; i++) {
    if (d <= seg[i]) return [pts[i][0] + ((pts[i + 1][0] - pts[i][0]) * d) / seg[i], pts[i][1] + ((pts[i + 1][1] - pts[i][1]) * d) / seg[i]];
    d -= seg[i];
  }
  return pts[pts.length - 1];
};

/** A plain dial (no numerals) for elapsed time: the hands turn `hours` from the top; the hour hand's sweep is shaded. */
const HoursDial: React.FC<{ x: number; y: number; r: number; hours: number; p?: number }> = ({ x, y, r, hours, p = 1 }) => {
  const hd = hours * 30;
  const md = hours * 360;
  const rad = (hd * Math.PI) / 180;
  return (
    <g opacity={p} transform={`translate(${x} ${y})`}>
      <circle r={r} fill={PARCH} stroke={OUT} strokeWidth={8} />
      {hd > 0.5 ? <path d={`M 0 0 L 0 ${-r * 0.82} A ${r * 0.82} ${r * 0.82} 0 0 1 ${Math.sin(rad) * r * 0.82} ${-Math.cos(rad) * r * 0.82} Z`} fill={GIC} opacity={0.6} /> : null}
      {Array.from({ length: 12 }, (_, i) => (
        <line key={i} x1={0} x2={0} y1={-r + 10} y2={-r + (i % 3 === 0 ? 32 : 24)} stroke={OUT} strokeWidth={i % 3 === 0 ? 7 : 4} transform={`rotate(${i * 30})`} />
      ))}
      <line x1={0} x2={0} y1={8} y2={-r * 0.5} stroke={OUT} strokeWidth={10} strokeLinecap="round" transform={`rotate(${hd})`} />
      <line x1={0} x2={0} y1={10} y2={-r * 0.78} stroke={OUT} strokeWidth={6} strokeLinecap="round" transform={`rotate(${md})`} />
      <circle r={9} fill={OUT} />
    </g>
  );
};

const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const draw = ramp(f, at(75, "S114:line"), at(75, "S114:Portland") + 6);
  const pB = ramp(f, at(75, "S114:Boston"), at(75, "S114:Boston") + 8);
  const pP = ramp(f, at(75, "S114:Portland"), at(75, "S114:Portland") + 8);
  const jars = ramp(f, at(75, "S114:operators") - 4, at(75, "S114:operators") + 8);
  const un = at(75, "S114:unplugged");
  const off = ramp(f, un, un + 14);
  const b = beatAt(75, 0);
  const dial = ramp(f, b - 8, b + 4);
  const hours = ramp(f, b + 4, at(75, "S114:storm") + 6, 0, 2);
  const B = proj(BP, -71.06, 42.36);
  const P = proj(BP, -70.26, 43.66);
  const jb: [number, number] = [B[0] - 215, B[1] + 30];
  const jp: [number, number] = [P[0] - 215, P[1] + 20];
  const view: MapView = { ...BP, lon: BP.lon + f * 0.00012 };
  const dx = (view.lon - BP.lon) * -BP.scale;
  return (
    <RealBg>
      <GeoMap view={view} land="#3a4a44" sea="#14223c" fills={{ "United States of America": "#44564c" }}>
        {() => (
          <g transform={`translate(${dx} 0)`}>
            <path d={llPath(BP, BP_LINE)} stroke={OUT} strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
            <path d={llPath(BP, BP_LINE)} stroke={INK} strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
            {/* dots and dashes: white on battery power, gold on the storm's current */}
            {draw > 0.98
              ? Array.from({ length: 9 }, (_, i) => {
                  const u = ((f * 0.011 + i / 9) % 1 + 1) % 1;
                  const dir = i % 2 === 0 ? u : 1 - u;
                  const [x, y] = bpAt(dir);
                  const [x2, y2] = bpAt(dir + 0.02);
                  const ang = (Math.atan2(y2 - y, x2 - x) * 180) / Math.PI;
                  const dashM = MORSE[i * 3 + 1];
                  const edge = Math.min(1, u * 12, (1 - u) * 12);
                  return <rect key={i} x={-(dashM ? 15 : 6)} y={-6} width={dashM ? 30 : 12} height={12} rx={5} fill={off > 0.5 ? GIC : "#ffffff"} stroke={OUT} strokeWidth={3} opacity={edge * ramp(f, at(75, "S114:Portland") + 6, at(75, "S114:Portland") + 16)} transform={`translate(${x} ${y - 20}) rotate(${ang})`} />;
                })
              : null}
            {/* battery jars at each end, with a lead that is pulled */}
            {[
              { j: jb, c: B },
              { j: jp, c: P },
            ].map(({ j, c }, i) => (
              <g key={i} opacity={jars}>
                <path d={`M ${j[0] + 62} ${j[1] - 64} L ${j[0] + 62 + (c[0] - j[0] - 62) * (1 - 0.5 * off)} ${j[1] - 64 + (c[1] - j[1] + 64) * (1 - 0.5 * off)}`} stroke="#b8442e" strokeWidth={7} strokeLinecap="round" />
                <circle cx={j[0] + 62 + (c[0] - j[0] - 62) * (1 - 0.5 * off)} cy={j[1] - 64 + (c[1] - j[1] + 64) * (1 - 0.5 * off)} r={9} fill="#c9a23c" stroke={OUT} strokeWidth={3} />
                <Jar x={j[0] - 34} y={j[1]} s={0.62} off={off} />
                <Jar x={j[0] + 34} y={j[1]} s={0.62} off={off} />
              </g>
            ))}
            <Pin x={B[0]} y={B[1]} text="BOSTON" p={pB} size={34} />
            <Pin x={P[0]} y={P[1]} text="PORTLAND" sub="MAINE" p={pP} size={34} />
            {/* two hours */}
            <HoursDial x={1500} y={400} r={130} hours={hours} p={dial} />
            <text x={1500} y={600} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={42} fill={INK} letterSpacing={4} stroke={OUT} strokeWidth={8} paintOrder="stroke" opacity={ramp(f, at(75, "S114:about"), at(75, "S114:about") + 8)}>
              ABOUT 2 HOURS
            </text>
            <text x={1500} y={654} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={34} fill={GIC} letterSpacing={3} stroke={OUT} strokeWidth={8} paintOrder="stroke" opacity={ramp(f, at(75, "S114:current"), at(75, "S114:current") + 8)}>
              ON “AURORAL CURRENT”
            </text>
          </g>
        )}
      </GeoMap>
      <TagAt a={at(75, "S114:batteries")} text="BATTERIES OFF" x={jp[0] - 60} y={jp[1] + 150} anchor="center" size={40} />
      <RealTag year="SEPT 2, 1859" text={<Rev a={at(75, "S114:Boston")}>BOSTON–PORTLAND</Rev>} a={2} />
      <RealFrame a={-20} />
    </RealBg>
  );
};

const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 9);
  const hi = ramp(f, at(76, "S115:worked"), at(76, "S115:batteries") + 8);
  return (
    <RealBg>
      <Svg>
        {/* the register at the left feeding a long tape across the frame */}
        <Tape id="d76-tape" x={250} y={236} len={1700} h={56} shift={f * 3.2} />
        <circle cx={212} cy={236} r={70} fill="#f1e6c4" stroke={OUT} strokeWidth={5} />
        <g transform={`rotate(${f * 2.6} 212 236)`}>
          <circle cx={212} cy={236} r={20} fill="#c9a23c" stroke={OUT} strokeWidth={5} />
          <path d="M 212 220 L 212 252 M 196 236 L 228 236" stroke={OUT} strokeWidth={4} />
        </g>
        <rect x={330} y={196} width={50} height={96} rx={6} fill="#c9a23c" stroke={OUT} strokeWidth={5} />
      </Svg>
      <QDoc title="Portland to Boston, by telegraph" sub="SEPT 2, 1859" quote="“Better than with our batteries on.”" source="BOSTON EVENING TRAVELER, 1859 (QUOTED IN GREEN ET AL., 2006)" p={p} hi={hi} y={520} w={1240} size={76} before={0} after={0} rot={-0.6} />
      <RealTag year="1859" text="BOSTON–PORTLAND" a={-20} />
      <RealFrame a={-20} />
    </RealBg>
  );
};

// ---------------------------------------------------------------------
// 77 · FREE ELECTRICITY FROM SPACE (a sales tag on the wire; it falls off)
// ---------------------------------------------------------------------
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  const fall0 = at(77, "S117:never");
  const t = Math.max(0, f - fall0);
  const drop = 0.9 * t * t;
  const swing = t > 0 ? -3 - t * 1.3 : 2.2 * Math.sin(f / 13);
  const hang = ramp(f, 0, 9);
  const hx = 884;
  const w1 = ramp(f, at(77, "S116:Free"), at(77, "S116:Free") + 6);
  const w2 = ramp(f, at(77, "S116:electricity"), at(77, "S116:electricity") + 6);
  const w3 = ramp(f, at(77, "S116:from"), at(77, "S116:from") + 6);
  return (
    <Navy>
      <Svg>
        <Band g={GEO_B.g} />
        <GroundFlow geo={GEO_B} f={f} wav={0} />
        <Telegraph geo={GEO_B} />
        <WireGold geo={GEO_B} f={f} a={1} b={1} c={1} wav={0} />
        {/* the string */}
        <path d={`M ${hx} ${GEO_B.w + 14} L ${hx + Math.sin((swing * Math.PI) / 180) * -40} ${GEO_B.w + 62}`} stroke={INK} strokeWidth={4} opacity={hang * (1 - ramp(f, fall0, fall0 + 3))} />
      </Svg>
      {drop < 900 ? (
        <div style={{ position: "absolute", left: hx, top: GEO_B.w + 56 + drop - (1 - hang) * 30, opacity: hang, translate: "-50% 0", rotate: `${swing}deg`, transformOrigin: "50% 0", width: 760, background: "#f2c230", color: colors.ink, border: `5px solid ${OUT}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", clipPath: "polygon(12% 0, 88% 0, 100% 22%, 100% 100%, 0 100%, 0 22%)", padding: "58px 30px 26px", boxSizing: "border-box", textAlign: "center" }}>
          <div style={{ position: "absolute", left: "50%", top: 16, width: 30, height: 30, borderRadius: 20, translate: "-50% 0", background: "#0c1326", border: `4px solid ${OUT}` }} />
          <div style={{ ...serif, fontSize: 150, lineHeight: 0.95, letterSpacing: 6, color: "#b3261c", opacity: w1 }}>FREE</div>
          <div style={{ ...serif, fontSize: 84, lineHeight: 1.05, letterSpacing: 3, opacity: w2 }}>ELECTRICITY</div>
          <div style={{ ...mono, fontSize: 44, letterSpacing: 8, marginTop: 4, opacity: w3 }}>FROM SPACE</div>
        </div>
      ) : null}
    </Navy>
  );
};

// ---------------------------------------------------------------------
// 78 · TODAY THE WIRE IS THE POWER GRID   79 · BUILT FOR ALTERNATING CURRENT
// ---------------------------------------------------------------------
/** Names under the grid diagram's parts (the kit's own labels run into the towers and the AC ribbon). */
const GridNames: React.FC<{ p: number }> = ({ p }) => (
  <Svg opacity={p}>
    <g fontFamily={MONO} fontWeight={600} fontSize={24} fill={INK} letterSpacing={3} stroke="#101a36" strokeWidth={10} paintOrder="stroke">
      <text x={GRID.plant} y={GRID.y + 76} textAnchor="middle">POWER PLANT</text>
      <text x={GRID.town} y={GRID.y + 76} textAnchor="middle">TOWN</text>
      <text x={GRID.t1 + 30} y={GRID.y + 110}>TRANSFORMER</text>
      <text x={GRID.t2 - 30} y={GRID.y + 110} textAnchor="end">TRANSFORMER</text>
    </g>
  </Svg>
);

const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + 145;
  const m = ramp(f, at(78, "S118:the"), at(78, "S118:power") + 4);
  return (
    <Navy>
      <Svg opacity={1 - m}>
        <Band g={GEO_B.g} />
        <GroundFlow geo={GEO_B} f={g} wav={0} p={1 - ramp(f, 0, 20)} />
        <Telegraph geo={GEO_B} />
        <WireGold geo={GEO_B} f={g} a={1} b={1} c={1} wav={0} o={1 - ramp(f, 0, 20)} />
      </Svg>
      <GridLine p={m} frame={f} ac={0} />
      <GridNames p={ramp(f, at(78, "S118:power"), at(78, "S118:power") + 12)} />
      <Cap text="TODAY THE WIRE IS THE POWER GRID" a={at(78, "S118:is")} />
    </Navy>
  );
};

const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(79, 0);
  const ac = ramp(f, at(79, "S119:runs"), at(79, "S119:alternating") + 8);
  const gic = ramp(f, b, b + 34);
  return (
    <Navy>
      <GridLine frame={f + 75} ac={ac} gic={gic} />
      <GridNames p={1} />
      <Svg>
        <text x={960} y={GRID.wire - 152} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={AC} letterSpacing={4} opacity={ramp(f, at(79, "S119:alternating"), at(79, "S119:alternating") + 8)}>
          ALTERNATING: BACK AND FORTH
        </text>
        <text x={960} y={GRID.ground + 84} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={GIC} letterSpacing={4} opacity={ramp(f, at(79, "S120:steady"), at(79, "S120:steady") + 8)}>
          STEADY: ONE WAY
        </text>
      </Svg>
      <Cap text="BUILT FOR ALTERNATING CURRENT" a={at(79, "S119:alternating")} out={b - 4} />
      <Cap text="THE STORM'S CURRENT IS STEADY" a={at(79, "S120:current")} color={GIC} />
    </Navy>
  );
};

// ---------------------------------------------------------------------
// 80 · IT ENTERS THROUGH THE BIG TRANSFORMERS   81 · OVERHEATING · DISTORTED POWER · SAGGING VOLTAGE
// ---------------------------------------------------------------------
const XS = 0.8;
const XY = 462;
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <XfmrCut frame={f} s={XS} y={XY} p={ramp(f, 0, 8)} gic={ramp(f, at(80, "S121:leaks"), at(80, "S121:through") + 14)} labels={ramp(f, 4, 16)} />
      <Cap text="IT ENTERS THROUGH THE BIG TRANSFORMERS" size={38} a={at(80, "S121:through")} />
      <TagAt a={at(80, "S121:not")} text="NOT BUILT FOR IT" red x={1500} y={520} anchor="center" size={40} />
    </Navy>
  );
};

const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const a1 = at(81, "S122:overheat");
  const a2 = at(81, "S122:distort");
  const a3 = at(81, "S122:pulling");
  const heat = ramp(f, a1, a1 + 40);
  const wave = ramp(f, a2, a2 + 30);
  const gp = ramp(f, a3 - 10, a3 + 2);
  const sag = ramp(f, a3 + 4, at(81, "S122:tire") + 10);
  const needle = 8 - 74 * sag + (1 - sag) * 2 * Math.sin(f / 5) + sag * 3 * Math.sin(f / 3);
  const gx = 1530;
  const gyy = 560;
  const part = (text: string, a: number, color: string) => <span style={{ opacity: 0.14 + 0.86 * ramp(f, a, a + 8), color }}>{text}</span>;
  return (
    <Navy>
      <XfmrCut frame={f + 119} s={XS} y={XY} gic={1} heat={heat} wave={wave} labels={1 - ramp(f, a1, a1 + 12)} />
      <TagAt a={at(80, "S121:not") - 119} out={0} text="NOT BUILT FOR IT" red x={1500} y={520} anchor="center" size={40} />
      <Svg>
        <g opacity={gp} transform={`translate(${gx} ${gyy})`}>
          <path d="M -150 40 A 156 156 0 1 1 150 40 Z" fill="#0c1326" stroke={INK} strokeWidth={7} strokeLinejoin="round" />
          <path d={`M ${-130 * Math.sin(1.9)} ${-130 * Math.cos(1.9)} A 130 130 0 0 1 ${-130 * Math.sin(0.5)} ${-130 * Math.cos(0.5)}`} stroke={RED} strokeWidth={16} fill="none" />
          <path d={`M ${-130 * Math.sin(0.2)} ${-130 * Math.cos(0.2)} A 130 130 0 0 1 ${130 * Math.sin(0.5)} ${-130 * Math.cos(0.5)}`} stroke={OK} strokeWidth={16} fill="none" />
          {Array.from({ length: 11 }, (_, i) => (
            <line key={i} x1={0} x2={0} y1={-108} y2={-96} stroke={INK} strokeWidth={4} transform={`rotate(${-100 + i * 20})`} />
          ))}
          <g transform={`rotate(${needle})`}>
            <path d="M -7 0 L 0 -116 L 7 0 Z" fill={sag > 0.5 ? "#ff6b4a" : INK} stroke={OUT} strokeWidth={3} strokeLinejoin="round" />
          </g>
          <circle r={12} fill={INK} stroke={OUT} strokeWidth={4} />
          <text x={0} y={92} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={INK} letterSpacing={4}>
            GRID VOLTAGE
          </text>
        </g>
      </Svg>
      <div style={{ position: "absolute", left: 960, top: 56, translate: "-50% 0", background: "rgba(0,0,0,0.8)", border: "2px solid rgba(255,255,255,0.3)", padding: "12px 26px", whiteSpace: "nowrap", ...mono, fontSize: 36, letterSpacing: 3, opacity: ramp(f, a1 - 4, a1 + 6) }}>
        {part("OVERHEATING", a1, "#ff9d6b")}
        <span style={{ color: GRAY }}>{" · "}</span>
        {part("DISTORTED POWER", a2, "#ff9d6b")}
        <span style={{ color: GRAY }}>{" · "}</span>
        {part("SAGGING VOLTAGE", a3, "#ff6b4a")}
      </div>
    </Navy>
  );
};

// =====================================================================
// Québec, March 13, 1989 (82–86)
// =====================================================================

const QV: MapView = { lon: -75.6, lat: 50.3, scale: 40 };
const Q_LINES: [number, number][][] = [
  [[-77.6, 53.8], [-76.6, 51.6], [-76.0, 49.5], [-76.2, 47.4], [-74.0, 45.6]],
  [[-77.0, 53.75], [-75.0, 51.2], [-74.4, 49.9], [-73.9, 47.6], [-73.6, 45.6]],
  [[-76.2, 53.6], [-73.7, 51.1], [-72.7, 48.9], [-71.3, 46.9]],
  [[-64.2, 53.4], [-66.3, 50.6], [-69.4, 48.9], [-71.2, 46.9], [-73.4, 45.6]],
];
const Q_TOWNS: [number, number, number][] = [
  [-73.6, 45.5, 13], [-73.9, 45.75, 8], [-73.3, 45.6, 8], [-71.2, 46.8, 10], [-72.5, 46.35, 7], [-71.9, 45.4, 7], [-75.7, 45.5, 8], [-71.1, 48.4, 7], [-79.0, 48.2, 6], [-77.8, 48.1, 6],
  [-66.4, 50.2, 6], [-68.5, 48.45, 6], [-74.4, 49.9, 5], [-68.2, 49.2, 6], [-77.6, 53.8, 5], [-68.4, 58.1, 4], [-64.5, 48.8, 5], [-66.9, 54.8, 4], [-72.2, 48.5, 5], [-74.6, 46.0, 6], [-72.9, 45.9, 6], [-70.7, 46.2, 6], [-78.1, 58.5, 4], [-75.6, 60.0, 4],
];
/** The seven trips of the compensators (NERC 2012 §6.7.2): station position, and the log line they belong to. */
const Q_FLAGS: { ll: [number, number]; dx: number; line: number }[] = [
  { ll: [-74.4, 49.9], dx: -13, line: 0 },
  { ll: [-74.4, 49.9], dx: 13, line: 1 },
  { ll: [-75.0, 51.2], dx: -13, line: 2 },
  { ll: [-75.0, 51.2], dx: 13, line: 2 },
  { ll: [-76.6, 51.6], dx: -13, line: 2 },
  { ll: [-76.6, 51.6], dx: 13, line: 2 },
  { ll: [-76.2, 47.4], dx: 0, line: 3 },
];
const Q_LOG = ["2:44:17", "2:44:19", "2:44:33 – 2:44:46", "2:45:16"];
const Q_LOG_N = ["1 TRIP", "1 TRIP", "4 TRIPS", "1 TRIP"];

/**
 * The Québec map. `dark` 0..1: the lights go out from north to south (and the lines go gray); `lines` 0..1 draws the
 * long lines; `flags(i)` 0..1 shows trip flag i; `tagText` is the RealTag's place text.
 */
const QcMap: React.FC<{ f: number; dark?: number; lines?: number; flags?: (i: number) => number; names?: number; jb?: number; children?: React.ReactNode }> = ({ f, dark = 0, lines = 1, flags, names = 1, jb = 1, children }) => {
  const frontLat = 63.5 - 19.5 * dark;
  const frontY = proj(QV, 0, frontLat)[1];
  return (
    <GeoMap view={QV} night fills={{ Canada: "#1d2a48", "United States of America": "#131c33" }} clips={["Canada"]}>
      {(v) => (
        <>
          <defs>
            <clipPath id="d-qc-front">
              <rect x={0} y={0} width={1920} height={Math.max(0, frontY)} />
            </clipPath>
          </defs>
          <g clipPath="url(#ss-clip-Canada)">
            <path d={llPath(v, QUEBEC, true)} fill="rgba(232,193,90,0.2)" stroke={REAL} strokeWidth={5} strokeLinejoin="round" />
            <g clipPath="url(#d-qc-front)">
              <path d={llPath(v, QUEBEC, true)} fill="#05070f" opacity={0.86} stroke="#59627a" strokeWidth={5} />
            </g>
          </g>
          {Q_LINES.map((ln, i) => (
            <g key={i} fill="none" strokeLinecap="round" strokeLinejoin="round">
              <path d={llPath(v, ln)} stroke={OUT} strokeWidth={9} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - clamp01(lines * 1.4 - i * 0.1)} />
              <path d={llPath(v, ln)} stroke={colors.window} strokeWidth={4} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - clamp01(lines * 1.4 - i * 0.1)} />
              {lines > 0.99 ? <path d={llPath(v, ln)} stroke="#fff" strokeWidth={4} strokeDasharray="4 44" strokeDashoffset={-(f * 1.5) % 48} opacity={0.8} /> : null}
              <g clipPath="url(#d-qc-front)">
                <path d={llPath(v, ln)} stroke="#4a5570" strokeWidth={5} />
              </g>
            </g>
          ))}
          {Q_TOWNS.map(([lo, la, r], i) => {
            const [x, y] = proj(v, lo, la);
            const on = clamp01((frontLat - la) * 0.9) * (0.82 + 0.18 * Math.sin(f / 7 + i * 1.7));
            return (
              <g key={i}>
                <circle cx={x} cy={y} r={r * 2.4} fill={colors.window} opacity={0.22 * on} />
                <circle cx={x} cy={y} r={r} fill={on > 0.05 ? colors.window : "#2a3350"} opacity={0.25 + 0.75 * on} stroke={OUT} strokeWidth={2} />
              </g>
            );
          })}
          {flags
            ? Q_FLAGS.map((fl, i) => {
                const q = flags(i);
                if (q < 0.01) return null;
                const [x, y] = proj(v, fl.ll[0], fl.ll[1]);
                return (
                  <g key={i} opacity={Math.min(1, q * 2)} transform={`translate(${x + fl.dx} ${y - (1 - q) * 18})`}>
                    <line x1={0} x2={0} y1={0} y2={-40} stroke={OUT} strokeWidth={6} />
                    <line x1={0} x2={0} y1={0} y2={-40} stroke={INK} strokeWidth={3} />
                    <path d="M 0 -42 L 24 -33 L 0 -24 Z" fill={RED} stroke={OUT} strokeWidth={3} strokeLinejoin="round" />
                    <circle r={5} fill={RED} stroke={OUT} strokeWidth={2} />
                  </g>
                );
              })
            : null}
          <g opacity={names}>
            <Pin x={proj(v, -73.6, 45.5)[0]} y={proj(v, -73.6, 45.5)[1]} text="MONTRÉAL" size={30} dx={26} dy={14} />
            <Pin x={proj(v, -77.6, 53.8)[0]} y={proj(v, -77.6, 53.8)[1]} text="JAMES BAY" size={30} dx={-24} anchor="end" p={jb} />
          </g>
          {children}
        </>
      )}
    </GeoMap>
  );
};

/** A round wall clock showing 2:44; the second hand ticks. */
const WallClock: React.FC<{ x: number; y: number; r: number; f: number; p?: number }> = ({ x, y, r, f, p = 1 }) => {
  const sec = Math.floor(f / 30);
  const kick = ramp(f % 30, 0, 4);
  return (
    <g opacity={p} transform={`translate(${x} ${y}) scale(${0.92 + 0.08 * p})`}>
      <circle r={r + 14} fill="#2b2118" stroke={OUT} strokeWidth={6} />
      <circle r={r} fill={PARCH} stroke={OUT} strokeWidth={5} />
      {Array.from({ length: 60 }, (_, i) => (
        <line key={i} x1={0} x2={0} y1={-r + 8} y2={-r + (i % 5 === 0 ? 30 : 16)} stroke={OUT} strokeWidth={i % 5 === 0 ? 6 : 2} transform={`rotate(${i * 6})`} />
      ))}
      {[12, 3, 6, 9].map((n, i) => (
        <text key={n} x={Math.sin((i * Math.PI) / 2) * r * 0.66} y={-Math.cos((i * Math.PI) / 2) * r * 0.66 + r * 0.1} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={r * 0.3} fill={colors.ink}>
          {n}
        </text>
      ))}
      <line x1={0} x2={0} y1={r * 0.1} y2={-r * 0.48} stroke={OUT} strokeWidth={r * 0.07} strokeLinecap="round" transform={`rotate(${(2 + 44 / 60) * 30})`} />
      <line x1={0} x2={0} y1={r * 0.12} y2={-r * 0.76} stroke={OUT} strokeWidth={r * 0.045} strokeLinecap="round" transform={`rotate(${44 * 6 + sec * 0.1})`} />
      <line x1={0} x2={0} y1={r * 0.18} y2={-r * 0.8} stroke={RED} strokeWidth={3} strokeLinecap="round" transform={`rotate(${(sec - 1 + kick) * 6})`} />
      <circle r={r * 0.05} fill={RED} stroke={OUT} strokeWidth={2} />
    </g>
  );
};

/** A stopwatch with a 120-second dial. */
const Watch: React.FC<{ x: number; y: number; r: number; sec: number; p?: number; done?: number }> = ({ x, y, r, sec, p = 1, done = 0 }) => {
  const a = sec * 3;
  const rad = (a * Math.PI) / 180;
  return (
    <g opacity={p} transform={`translate(${x} ${y}) scale(${0.92 + 0.08 * p})`}>
      <rect x={-22} y={-r - 46} width={44} height={36} rx={6} fill="#9aa3ad" stroke={OUT} strokeWidth={5} />
      <circle r={r + 12} fill="#9aa3ad" stroke={OUT} strokeWidth={6} />
      <circle r={r} fill="#0c1326" stroke={OUT} strokeWidth={5} />
      {a > 0.5 ? <path d={`M 0 0 L 0 ${-r + 14} A ${r - 14} ${r - 14} 0 ${a > 180 ? 1 : 0} 1 ${Math.sin(rad) * (r - 14)} ${-Math.cos(rad) * (r - 14)} Z`} fill={done > 0.5 ? RED : GIC} opacity={0.45} /> : null}
      {Array.from({ length: 24 }, (_, i) => (
        <line key={i} x1={0} x2={0} y1={-r + 8} y2={-r + (i % 6 === 0 ? 28 : 18)} stroke={INK} strokeWidth={i % 6 === 0 ? 6 : 3} transform={`rotate(${i * 15})`} />
      ))}
      {[30, 60, 90].map((n) => (
        <text key={n} x={Math.sin((n * 3 * Math.PI) / 180) * r * 0.62} y={-Math.cos((n * 3 * Math.PI) / 180) * r * 0.62 + r * 0.08} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={r * 0.2} fill={INK}>
          {n}
        </text>
      ))}
      <line x1={0} x2={0} y1={r * 0.14} y2={-r * 0.82} stroke={done > 0.5 ? "#ff6b4a" : "#fff"} strokeWidth={6} strokeLinecap="round" transform={`rotate(${a})`} />
      <circle r={9} fill={INK} stroke={OUT} strokeWidth={3} />
    </g>
  );
};

const CLK = { x: 400, y: 440, r: 150 };
const QTag: React.FC<{ a?: number; placeAt?: number }> = ({ a = -20, placeAt }) => (
  <>
    <RealTag year="MARCH 13, 1989" text={placeAt === undefined ? "QUÉBEC" : <Rev a={placeAt}>QUÉBEC</Rev>} a={a} />
    <RealFrame a={-20} />
  </>
);
/** The time under the clock. */
const TimeLabel: React.FC<{ p: number }> = ({ p }) => (
  <div style={{ position: "absolute", left: CLK.x, top: CLK.y + CLK.r + 34, translate: "-50% 0", opacity: p, background: "rgba(0,0,0,0.8)", border: "2px solid rgba(255,255,255,0.3)", padding: "6px 26px", ...mono, fontSize: 60, letterSpacing: 3, color: "#fff", whiteSpace: "nowrap" }}>2:44 a.m.</div>
);

const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <QcMap f={f} lines={ramp(f, 6, 60)} names={ramp(f, at(82, "S124:Québec") + 6, at(82, "S124:Québec") + 16)} />
      <QTag a={2} placeAt={at(82, "S124:Québec")} />
    </AbsoluteFill>
  );
};

const flagAt83 = (i: number) => {
  const b = beatAt(83, 0);
  const t0 = at(83, "S126:tripped") - 6;
  return [t0, t0 + 9, t0 + 20, t0 + 27, t0 + 34, t0 + 41, t0 + 54].map((v) => Math.max(v, b))[i];
};
const LogPanel: React.FC<{ f: number; out?: number }> = ({ f, out = 0 }) => {
  const b = beatAt(83, 0);
  const p = ramp(f, b, b + 10) * (1 - out);
  const lineAt = [flagAt83(0), flagAt83(1), flagAt83(2), flagAt83(6)];
  if (p < 0.01) return null;
  return (
    <div style={{ position: "absolute", left: 1270, top: 170, width: 560, opacity: p, translate: `${(1 - p) * 30}px 0`, background: "rgba(3,8,20,0.9)", border: `3px solid ${REAL}`, padding: "18px 26px 20px", boxSizing: "border-box" }}>
      <div style={{ ...mono, fontSize: 30, letterSpacing: 3, color: REAL, lineHeight: 1.25 }}>
        SAFETY SYSTEMS TRIP,
        <br />
        <span style={{ opacity: ramp(f, at(83, "S126:one"), at(83, "S126:one") + 8) }}>ONE AFTER ANOTHER</span>
      </div>
      <div style={{ borderTop: "2px solid rgba(232,193,90,0.5)", marginTop: 12, paddingTop: 8 }}>
        {Q_LOG.map((t, i) => (
          <div key={i} style={{ display: "flex", justifyContent: "space-between", ...mono, fontSize: 30, letterSpacing: 1, color: INK, margin: "9px 0", opacity: ramp(f, lineAt[i], lineAt[i] + 6) }}>
            <span>{t}</span>
            <span style={{ color: "#ff6b4a" }}>{Q_LOG_N[i]}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const cp = ramp(f, 0, 10);
  return (
    <AbsoluteFill>
      <QcMap f={f + 84} flags={(i) => ramp(f, flagAt83(i), flagAt83(i) + 7)}>
        <WallClock x={CLK.x} y={CLK.y} r={CLK.r} f={f} p={cp} />
      </QcMap>
      <TimeLabel p={ramp(f, at(83, "S125:two"), at(83, "S125:two") + 8)} />
      <LogPanel f={f} />
      <QTag />
    </AbsoluteFill>
  );
};

const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const sw = ramp(f, 0, 10);
  const stop = at(84, "S127:dark") + 4;
  const sec = ramp(f, 4, stop, 0, 90, (t) => t);
  const done = f >= stop ? 1 : 0;
  const dark = ramp(f, at(84, "S127:the") - 14, stop);
  const b = beatAt(84, 0);
  const d1 = ramp(f, b, b + 9);
  const d2 = ramp(f, at(84, "S129:Nine"), at(84, "S129:Nine") + 9);
  return (
    <AbsoluteFill>
      <QcMap f={f + 283} dark={dark} flags={() => 1 - 0.5 * ramp(f, 0, 20)}>
        <WallClock x={CLK.x} y={CLK.y} r={CLK.r} f={f + 199} p={1 - sw} />
        <Watch x={CLK.x} y={CLK.y} r={CLK.r} sec={sec} p={sw} done={done} />
      </QcMap>
      <TimeLabel p={1 - ramp(f, 0, 8)} />
      <div style={{ position: "absolute", left: CLK.x, top: CLK.y + CLK.r + 34, translate: "-50% 0", opacity: ramp(f, at(84, "S127:about"), at(84, "S127:about") + 9), background: "rgba(0,0,0,0.8)", border: `2px solid ${done ? colors.redBright : "rgba(255,255,255,0.3)"}`, padding: "8px 24px", ...mono, fontSize: 42, letterSpacing: 3, color: done ? "#ff8a7a" : colors.gold, whiteSpace: "nowrap" }}>ABOUT 90 SECONDS</div>
      <LogPanel f={f + 199} out={ramp(f, 0, 10)} />
      <div style={{ position: "absolute", left: 1290, top: 190, width: 520, opacity: d1, translate: `${(1 - d1) * 30}px 0`, background: "rgba(3,8,20,0.9)", border: `3px solid ${REAL}`, padding: "16px 30px 20px", boxSizing: "border-box" }}>
        <div style={{ ...serif, fontSize: 96, lineHeight: 1.0, color: "#fff" }}>6 MILLION</div>
        <div style={{ ...mono, fontSize: 36, letterSpacing: 8, color: INK }}>PEOPLE</div>
        <div style={{ opacity: d2, borderTop: "2px solid rgba(232,193,90,0.5)", marginTop: 14, paddingTop: 8 }}>
          <span style={{ ...serif, fontSize: 96, lineHeight: 1.0, color: REAL }}>9</span>
          <span style={{ ...mono, fontSize: 36, letterSpacing: 8, color: INK, marginLeft: 18 }}>HOURS</span>
        </div>
      </div>
      <QTag />
    </AbsoluteFill>
  );
};

/** An index card for a failure mode. */
const FileCard: React.FC<{ n: number; title: string; p: number; titleP?: number; x: number; y: number; rot?: number; dim?: number; children?: React.ReactNode; h?: number }> = ({ n, title, p, titleP = 1, x, y, rot = -1.5, dim = 0, children, h = 440 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 640, height: h, translate: `-50% ${-50 + (1 - p) * 8}%`, rotate: `${rot}deg`, opacity: p, background: PARCH, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", boxSizing: "border-box", padding: "0 0 20px", filter: dim ? `brightness(${1 - 0.4 * dim})` : undefined, backgroundImage: "repeating-linear-gradient(180deg, transparent 0 51px, rgba(60,90,140,0.25) 51px 53px)" }}>
    <div style={{ borderBottom: "4px solid #b3261c", padding: "18px 34px 8px", display: "flex", alignItems: "baseline", gap: 18, background: PARCH }}>
      <span style={{ ...mono, fontSize: 34, letterSpacing: 6, color: "#b3261c" }}>FAILURE</span>
      <span style={{ ...serif, fontSize: 84, lineHeight: 0.9, color: "#b3261c" }}>{n}</span>
    </div>
    <div style={{ ...serif, fontSize: 68, lineHeight: 1.02, padding: "16px 34px 0", opacity: titleP, whiteSpace: "pre-line" }}>{title}</div>
    {children}
  </div>
);
const CARD = { x: 420, y: 440 };

const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const out = ramp(f, 0, 9);
  const cp = ramp(f, 2, 12);
  const relit = ramp(f, at(85, "S132:You"), at(85, "S132:on") + 14);
  const words: [string, string][] = [["FAST", "S131:Fast"], ["WIDE", "S131:wide"], ["FIXABLE", "S131:fixable"]];
  return (
    <AbsoluteFill>
      <QcMap f={f + 490} dark={1 - relit} flags={() => 0.5 * (1 - relit)} jb={1 - ramp(f, 0, 8)}>
        <g opacity={1 - out}>
          <Watch x={CLK.x} y={CLK.y} r={CLK.r} sec={90} done={1} />
        </g>
      </QcMap>
      <div style={{ position: "absolute", left: CLK.x, top: CLK.y + CLK.r + 34, translate: "-50% 0", opacity: 1 - out, background: "rgba(0,0,0,0.8)", border: `2px solid ${colors.redBright}`, padding: "8px 24px", ...mono, fontSize: 42, letterSpacing: 3, color: "#ff8a7a", whiteSpace: "nowrap" }}>ABOUT 90 SECONDS</div>
      <div style={{ position: "absolute", left: 1290, top: 190, width: 520, opacity: 1 - out, background: "rgba(3,8,20,0.9)", border: `3px solid ${REAL}`, padding: "16px 30px 20px", boxSizing: "border-box" }}>
        <div style={{ ...serif, fontSize: 96, lineHeight: 1.0, color: "#fff" }}>6 MILLION</div>
        <div style={{ ...mono, fontSize: 36, letterSpacing: 8, color: INK }}>PEOPLE</div>
        <div style={{ borderTop: "2px solid rgba(232,193,90,0.5)", marginTop: 14, paddingTop: 8 }}>
          <span style={{ ...serif, fontSize: 96, lineHeight: 1.0, color: REAL }}>9</span>
          <span style={{ ...mono, fontSize: 36, letterSpacing: 8, color: INK, marginLeft: 18 }}>HOURS</span>
        </div>
      </div>
      <FileCard n={1} title={"VOLTAGE\nCOLLAPSE"} p={cp} titleP={ramp(f, at(85, "S130:one") - 12, at(85, "S130:one"))} x={CARD.x} y={CARD.y}>
        <div style={{ display: "flex", gap: 26, padding: "22px 34px 0" }}>
          {words.map(([w, cue]) => {
            const q = ramp(f, at(85, cue), at(85, cue) + 8);
            return (
              <div key={w} style={{ opacity: q, display: "flex", alignItems: "center", gap: 8, ...mono, fontSize: 32, letterSpacing: 2 }}>
                <svg width={34} height={34} viewBox="-20 -20 40 40">
                  <path d="M -14 0 L -4 11 L 15 -13" stroke="#1f8a48" strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - q} />
                </svg>
                {w}
              </div>
            );
          })}
        </div>
      </FileCard>
      <QTag />
    </AbsoluteFill>
  );
};

const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const cp = ramp(f, 0, 10);
  return (
    <AbsoluteFill>
      <QcMap f={f + 641} jb={0} />
      <AbsoluteFill style={{ background: "rgba(4,8,20,0.45)", opacity: cp }} />
      <FileCard n={1} title={"VOLTAGE\nCOLLAPSE"} p={1} x={CARD.x} y={CARD.y} dim={cp}>
        <div style={{ display: "flex", gap: 26, padding: "22px 34px 0" }}>
          {["FAST", "WIDE", "FIXABLE"].map((w) => (
            <div key={w} style={{ display: "flex", alignItems: "center", gap: 8, ...mono, fontSize: 32, letterSpacing: 2 }}>
              <svg width={34} height={34} viewBox="-20 -20 40 40">
                <path d="M -14 0 L -4 11 L 15 -13" stroke="#1f8a48" strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              {w}
            </div>
          ))}
        </div>
      </FileCard>
      <FileCard n={2} title={"COOKED\nTRANSFORMERS"} p={cp} titleP={ramp(f, at(86, "S133:two"), at(86, "S133:two") + 8)} x={1040 - (1 - cp) * 60 + f * 0.15} y={430} rot={1.2} h={400}>
        <div style={{ ...mono, fontSize: 34, letterSpacing: 6, padding: "20px 34px 0", color: "#b3261c", opacity: ramp(f, at(86, "S133:slower"), at(86, "S133:slower") + 8) }}>SLOWER</div>
      </FileCard>
      <QTag />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 87 · REAL · 1989 · NUCLEAR PLANT, NEW JERSEY
// ---------------------------------------------------------------------
const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const cook = at(87, "S134:cooked");
  const heat = ramp(f, cook - 30, cook + 24, 0.15, 1);
  const spots = ramp(f, at(87, "S134:inside") - 12, at(87, "S134:inside") + 22);
  const note = (text: string, a: number, x: number, y: number, x2: number, y2: number) => {
    const q = ramp(f, a, a + 9);
    return (
      <g opacity={q}>
        <line x1={x - 14} y1={y - 10} x2={x2} y2={y2} stroke={INK} strokeWidth={3} />
        <text x={x} y={y} fontFamily={MONO} fontWeight={600} fontSize={32} fill="#ff9d6b" letterSpacing={3}>
          {text}
        </text>
      </g>
    );
  };
  return (
    <RealBg>
      <XfmrCut frame={f} s={XS} y={XY + 14} p={ramp(f, 0, 9)} gic={ramp(f, 4, 30)} heat={heat} wave={ramp(f, cook - 20, cook + 20)} spots={spots} />
      <Svg>
        {note("SEVERE OVERHEATING", cook, 1110, 470, 960, 500)}
        {note("MELTED CONNECTIONS", at(87, "S134:inside"), 1110, 600, 912, 566)}
      </Svg>
      <RealTag year="1989" text={<Rev a={at(87, "S134:nuclear") - 4}>NUCLEAR PLANT, NEW JERSEY</Rev>} a={2} />
      <RealFrame a={0} />
    </RealBg>
  );
};

// ---------------------------------------------------------------------
// 88 · REAL · 2003 · SOUTH AFRICA · OVER THE FOLLOWING WEEKS
// ---------------------------------------------------------------------
const SAV: MapView = { lon: 18.6, lat: -28.0, scale: 46 };
const SA_UNITS: [number, number][] = [[28.0, -26.4], [30.6, -24.6], [25.4, -29.2], [30.2, -28.9], [21.6, -31.6]];
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const show = at(88, "S135:several");
  const fail0 = at(88, "S135:failed");
  const failAt = SA_UNITS.map((_, i) => fail0 + i * 12);
  const strip = ramp(f, fail0 - 8, fail0 + 2);
  const wk = ramp(f, fail0, fail0 + 56, 0, 1, (t) => t);
  const sx0 = 130;
  const sx1 = 760;
  const sy = 380;
  return (
    <RealBg>
      <GeoMap view={{ ...SAV, lon: SAV.lon - f * 0.0006 }} fills={{ "South Africa": "#4a5f4c", Lesotho: "#3a4a44" }} land="#2c3848" sea="#14223c">
        {(v) => (
          <>
            <text x={proj(v, 23.2, -33.2)[0]} y={proj(v, 23.2, -33.2)[1]} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={INK} opacity={0.55 * ramp(f, at(88, "S135:South"), at(88, "S135:South") + 10)} letterSpacing={10}>
              SOUTH AFRICA
            </text>
            {SA_UNITS.map(([lo, la], i) => {
              const [x, y] = proj(v, lo, la);
              const q = ramp(f, show + i * 5, show + i * 5 + 8);
              const h = ramp(f, failAt[i], failAt[i] + 7);
              return (
                <g key={i} opacity={q}>
                  {h > 0.01 ? <circle cx={x} cy={y - 8} r={62 + 6 * Math.sin(f / 5 + i)} fill="#ff6a2a" opacity={0.26 * h} /> : null}
                  <XfmrIcon x={x} y={y} s={0.78} hot={h} />
                  {h > 0.4 ? <path d={`M ${x - 8} ${y - 66} q ${8 * Math.sin(f / 7 + i)} -22 0 -44 M ${x + 14} ${y - 62} q ${-8 * Math.sin(f / 6 + i)} -20 0 -40`} stroke="rgba(233,241,251,0.45)" strokeWidth={5} fill="none" strokeLinecap="round" opacity={h} /> : null}
                </g>
              );
            })}
          </>
        )}
      </GeoMap>
      <Svg>
        <g opacity={strip}>
          <rect x={sx0 - 40} y={sy - 96} width={sx1 - sx0 + 80} height={190} rx={8} fill="rgba(3,8,20,0.88)" stroke={REAL} strokeWidth={3} />
          <text x={sx0 - 14} y={sy - 50} fontFamily={MONO} fontWeight={600} fontSize={30} fill={REAL} letterSpacing={3} opacity={ramp(f, at(88, "S135:over"), at(88, "S135:over") + 8)}>
            OVER THE FOLLOWING WEEKS
          </text>
          <line x1={sx0} x2={sx1} y1={sy} y2={sy} stroke={INK} strokeWidth={5} strokeLinecap="round" />
          <text x={sx0 - 16} y={sy + 58} fontFamily={MONO} fontWeight={600} fontSize={24} fill={INK} opacity={0.85} letterSpacing={2}>WEEK</text>
          {Array.from({ length: 9 }, (_, i) => {
            const x = sx0 + ((sx1 - sx0) * i) / 8;
            return (
              <g key={i}>
                <line x1={x} x2={x} y1={sy - 14} y2={sy + 14} stroke={INK} strokeWidth={4} />
                <text x={x} y={sy + 58} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={INK} opacity={0.85}>
                  {i === 0 ? "" : i}
                </text>
              </g>
            );
          })}
          <rect x={sx0} y={sy - 6} width={(sx1 - sx0) * wk} height={12} rx={5} fill="#ff6a2a" />
          <path d={`M ${sx0 + (sx1 - sx0) * wk} ${sy - 12} l -12 -20 l 24 0 Z`} fill="#ff6a2a" stroke={OUT} strokeWidth={3} strokeLinejoin="round" />
        </g>
      </Svg>
      <RealTag year="2003" text={<Rev a={at(88, "S135:South")}>SOUTH AFRICA</Rev>} a={at(88, "S135:2003") - 6} />
      <RealFrame a={0} />
    </RealBg>
  );
};

// ---------------------------------------------------------------------
// 89 · NOT A PART YOU KEEP ON A SHELF   90 · CUSTOM BUILT · UP TO 400 TONS   91 · AVERAGE WAIT: OVER 2 YEARS
// ---------------------------------------------------------------------
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(89, "S136:isn't");
  const sh = ramp(f, a, a + 10) * (1 - ramp(f, 88, 99));
  return (
    <AbsoluteFill>
      <Yard camera={{ position: [22 - f * 0.03, 9 + f * 0.004, 26 + f * 0.02], target: [0.5, 3.6, 0], fov: 36 }}>
        <Transformer live={1} />
        <Pickup position={[2, 0, 7.5]} />
      </Yard>
      <Svg>
        {/* an empty warehouse shelf */}
        <g opacity={sh} transform={`translate(${1480 + (1 - sh) * 24} 330)`}>
          <rect x={-250} y={-190} width={500} height={380} rx={10} fill="rgba(7,11,24,0.9)" stroke={INK} strokeWidth={5} />
          {[-196, 196].map((x) => (
            <rect key={x} x={x - 8} y={-150} width={16} height={310} fill="#59627a" stroke={OUT} strokeWidth={3} />
          ))}
          {[-70, 30, 130].map((y) => (
            <g key={y}>
              <rect x={-210} y={y} width={420} height={16} fill="#8d949d" stroke={OUT} strokeWidth={3} />
              <ellipse cx={0} cy={y - 6} rx={150} ry={6} fill="rgba(233,241,251,0.07)" />
            </g>
          ))}
          <path d="M -196 -150 L 196 -70 M 196 -150 L -196 -70" stroke="#59627a" strokeWidth={4} opacity={0.6} />
          <rect x={-150} y={-60} width={300} height={84} rx={4} fill="none" stroke={INK} strokeWidth={3} strokeDasharray="12 10" opacity={0.5} />
        </g>
      </Svg>
      <Cap text="NOT A PART YOU KEEP ON A SHELF" a={a} />
    </AbsoluteFill>
  );
};

const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(90, "S137:four");
  const n = Math.round(ramp(f, a, at(90, "S137:tons") + 4, 0, 400) / 5) * 5;
  const rp = ramp(f, at(90, "S137:largest") + 4, at(90, "S137:largest") + 14);
  return (
    <AbsoluteFill>
      <Yard pad={false} substation={false} camera={{ position: [28 + f * 0.02, 11, 44 - f * 0.03], target: [4.5, 4.4, 0], fov: 36 }}>
        <HeavyHaul position={[-3 + f * 0.012, 0, 0]}>
          <Transformer />
        </HeavyHaul>
      </Yard>
      <div style={{ position: "absolute", left: 1210, top: 170, width: 600, opacity: rp, translate: `${(1 - rp) * 30}px 0`, background: "rgba(3,8,20,0.9)", border: `3px solid ${INK}`, padding: "14px 30px 16px", boxSizing: "border-box" }}>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 6, color: INK, opacity: 0.85 }}>WEIGHT · UP TO</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 20 }}>
          <span style={{ ...mono, fontSize: 130, lineHeight: 1.05, color: colors.gold, minWidth: 250, textAlign: "right" }}>{n}</span>
          <span style={{ ...mono, fontSize: 56, letterSpacing: 6, color: "#fff" }}>TONS</span>
        </div>
      </div>
      <Cap text="CUSTOM BUILT" a={at(90, "S137:custom")} />
    </AbsoluteFill>
  );
};

const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 9);
  const d0 = at(91, "S138:wait");
  const dp = ramp(f, d0, d0 + 9);
  const flip0 = at(91, "S138:is") - 14;
  const flip1 = at(91, "S138:years") + 8;
  const mf = ramp(f, flip0, flip1, 0, 28, (t) => t);
  const month = Math.min(28, Math.floor(mf));
  const fr = mf - Math.floor(mf);
  const row = (k: string, v: React.ReactNode, o = 1) => (
    <div style={{ display: "flex", gap: 18, alignItems: "baseline", borderBottom: "2px solid rgba(26,26,26,0.25)", padding: "13px 0 7px", opacity: o }}>
      <span style={{ ...mono, fontSize: 26, letterSpacing: 4, color: "#5a4a30", width: 190, flexShrink: 0 }}>{k}</span>
      <span style={{ ...mono, fontSize: 32, letterSpacing: 2 }}>{v}</span>
    </div>
  );
  const y1 = ramp(f, flip0 + ((flip1 - flip0) * 12) / 28, flip0 + ((flip1 - flip0) * 12) / 28 + 5);
  const y2 = ramp(f, flip0 + ((flip1 - flip0) * 24) / 28, flip0 + ((flip1 - flip0) * 24) / 28 + 5);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 610, top: 440, width: 860, translate: `-50% ${-50 + (1 - p) * 5}%`, rotate: "-1deg", opacity: p, background: PARCH, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "26px 44px 30px", boxSizing: "border-box" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderBottom: "4px solid #1a1a1a", paddingBottom: 8 }}>
          <span style={{ ...serif, fontSize: 58 }}>ORDER FORM</span>
          <span style={{ ...mono, fontSize: 24, letterSpacing: 4, color: "#5a4a30" }}>QTY: 1</span>
        </div>
        {row("ITEM", "LARGE POWER TRANSFORMER")}
        {row("BUILD", "CUSTOM, TO ORDER")}
        <div style={{ display: "flex", gap: 18, alignItems: "center", padding: "20px 0 0" }}>
          <span style={{ ...mono, fontSize: 26, letterSpacing: 4, color: "#5a4a30", width: 190, flexShrink: 0 }}>DELIVERY</span>
          <span style={{ ...mono, fontSize: 66, letterSpacing: 2, color: "#b3261c", border: "5px solid #b3261c", padding: "0 22px", rotate: "-2deg", opacity: dp, scale: String(1.25 - 0.25 * dp), whiteSpace: "nowrap" }}>120 WEEKS</span>
          <span style={{ ...mono, fontSize: 24, letterSpacing: 3, color: "#5a4a30", opacity: dp }}>AVERAGE</span>
        </div>
      </div>
      {/* the calendar flips through the months */}
      <div style={{ position: "absolute", left: 1480, top: 400, translate: "-50% -50%", opacity: ramp(f, flip0 - 10, flip0), width: 340 }}>
        <div style={{ background: "#b3261c", border: `4px solid ${OUT}`, borderBottom: "none", ...mono, fontSize: 34, letterSpacing: 8, color: "#fff", textAlign: "center", padding: "10px 0 8px" }}>MONTH</div>
        <div style={{ background: PARCH, border: `4px solid ${OUT}`, height: 230, display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)" }}>
          <span style={{ ...serif, fontSize: 190, lineHeight: 1, color: colors.ink, display: "inline-block", transform: `translateY(${month < 28 ? (fr < 0.5 ? 0 : (fr - 0.5) * -90) : 0}px) scaleY(${month < 28 && fr > 0.5 ? 1 - (fr - 0.5) * 1.2 : 1})`, transformOrigin: "50% 0" }}>{Math.max(1, month)}</span>
        </div>
        <div style={{ display: "flex", gap: 14, marginTop: 26, justifyContent: "center" }}>
          {[["1 YEAR", y1], ["2 YEARS", y2]].map(([t, q]) => (
            <div key={t as string} style={{ ...mono, fontSize: 30, letterSpacing: 2, padding: "6px 16px", border: `3px solid ${colors.gold}`, color: (q as number) > 0.5 ? colors.ink : colors.gold, background: `rgba(242,194,48,${q as number})`, whiteSpace: "nowrap" }}>{t}</div>
          ))}
        </div>
      </div>
      <Cap text="AVERAGE WAIT: OVER 2 YEARS" sub="WOOD MACKENZIE, 2024" a={at(91, "S138:average")} />
    </Navy>
  );
};

void fonts;
void AC;

/** Shots of part D (see shots/index.ts). */
export const SHOTS_D: Record<number, React.FC> = {
  70: Shot70,
  71: Shot71,
  72: Shot72,
  73: Shot73,
  74: Shot74,
  75: Shot75,
  76: Shot76,
  77: Shot77,
  78: Shot78,
  79: Shot79,
  80: Shot80,
  81: Shot81,
  82: Shot82,
  83: Shot83,
  84: Shot84,
  85: Shot85,
  86: Shot86,
  87: Shot87,
  88: Shot88,
  89: Shot89,
  90: Shot90,
  91: Shot91,
};
