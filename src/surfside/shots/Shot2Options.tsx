import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { Blueprint, ramp, TopTag } from "./common";

/*
 * Shot 2 options (0:04.6, 7.8 s): "a twelve-story condominium on the beach partially collapses
 * while most of its residents are asleep." The collapse is shown only as a change of state:
 * the middle and east parts turn into dashed outlines. Nothing falls.
 * West, middle and east proportions match PLAN in diagrams.tsx (430 / 390 / 380 of 1200).
 */

type P2 = [number, number];
const LEN = 2; // frames of the shot: 234 at 30 fps
export const SHOT2_FRAMES = 234;

const PARTS = [
  { key: "west", x0: 0, x1: 21.5 },
  { key: "middle", x0: 21.5, x1: 41 },
  { key: "east", x0: 41, x1: 60 },
] as const;
const LEVELS = 13; // 12 stories + penthouse

const lab: React.CSSProperties = { fontFamily: fonts.mono, fontWeight: 700, letterSpacing: 3 };
const pts = (p: P2[]) => p.map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(" ");

/** Collapse state over the shot: middle goes first, then east. */
const useStates = () => {
  const f = useCurrentFrame();
  return {
    f,
    draw: ramp(f, 0, 24),
    lost: { west: 0, middle: ramp(f, 60, 110), east: ramp(f, 115, 165) } as Record<string, number>,
    labels: ramp(f, 150, 175),
    names: ramp(f, 20, 40),
  };
};

const Legend: React.FC<{ x: number; y: number; o: number }> = ({ x, y, o }) => (
  <g transform={`translate(${x} ${y})`} opacity={o}>
    <rect x={0} y={0} width={330} height={112} rx={10} fill="#0b1329" fillOpacity={0.85} stroke={colors.white} strokeOpacity={0.25} />
    <rect x={22} y={22} width={44} height={26} fill="#8e9bb8" stroke={colors.white} strokeWidth={2} />
    <text x={84} y={44} fill={colors.white} fontSize={22} style={lab}>
      STOOD
    </text>
    <rect x={22} y={66} width={44} height={26} fill={colors.lost} fillOpacity={0.35} stroke={colors.white} strokeWidth={2} strokeDasharray="7 5" />
    <text x={84} y={88} fill={colors.white} fontSize={22} style={lab}>
      COLLAPSED
    </text>
  </g>
);

const NorthArrow: React.FC<{ x: number; y: number; dx: number; dy: number; o?: number }> = ({ x, y, dx, dy, o = 1 }) => {
  const l = Math.hypot(dx, dy);
  const ux = dx / l;
  const uy = dy / l;
  return (
    <g opacity={o}>
      <circle cx={x} cy={y} r={44} fill="none" stroke={colors.white} strokeOpacity={0.35} strokeWidth={2} />
      <line x1={x - ux * 30} y1={y - uy * 30} x2={x + ux * 30} y2={y + uy * 30} stroke={colors.white} strokeWidth={4} />
      <polygon points={pts([[x + ux * 36, y + uy * 36], [x + ux * 18 - uy * 9, y + uy * 18 + ux * 9], [x + ux * 18 + uy * 9, y + uy * 18 - ux * 9]])} fill={colors.white} />
      <text x={x + ux * 62} y={y + uy * 62 + 9} textAnchor="middle" fill={colors.white} fontSize={26} style={lab}>
        N
      </text>
    </g>
  );
};

/** A label with a leader line to a point. */
const Callout: React.FC<{ x: number; y: number; px: number; py: number; o: number; color?: string; size?: number; anchor?: "start" | "end" | "middle"; lines: string[] }> = ({
  x,
  y,
  px,
  py,
  o,
  color = colors.white,
  size = 26,
  anchor = "start",
  lines,
}) => (
  <g opacity={o}>
    <line x1={px} y1={py} x2={x} y2={y + 8} stroke={color} strokeWidth={2.5} />
    <circle cx={px} cy={py} r={6} fill={color} />
    {lines.map((t, i) => {
      const w = t.length * (i === 0 ? size : size - 4) * 0.62 + 24;
      const x0 = anchor === "start" ? x : anchor === "end" ? x - w : x - w / 2;
      return <rect key={`p${i}`} x={x0} y={y + i * (size + 8) - size} width={w} height={size + 10} rx={4} fill="#0b1329" fillOpacity={0.85} />;
    })}
    {lines.map((t, i) => (
      <text key={i} x={x + (anchor === "start" ? 10 : anchor === "end" ? -10 : 0)} y={y + i * (size + 8)} textAnchor={anchor} fill={i === 0 ? color : colors.white} fillOpacity={i === 0 ? 1 : 0.8} fontSize={i === 0 ? size : size - 4} style={lab}>
        {t}
      </text>
    ))}
  </g>
);

// ---------------------------------------------------------------------------
// Option A: axonometric drawing, seen from the south-southeast, at night.
// ---------------------------------------------------------------------------

const A = { ox: 700, oy: 520, s: 12, zf: 1.12, e: [0.94, 0.26] as P2, so: [-0.5, 0.42] as P2 };
const H = 27; // model height of the tower
const iso = (x: number, y: number, z: number): P2 => [A.ox + (x * A.e[0] + y * A.so[0]) * A.s, A.oy + (x * A.e[1] + y * A.so[1]) * A.s - z * A.s * A.zf];

const Face: React.FC<{ p: P2[]; fill: string; lost: number; stroke?: number }> = ({ p, fill, lost, stroke = 2 }) => (
  <>
    <polygon points={pts(p)} fill={fill} opacity={1 - lost} stroke={colors.white} strokeOpacity={0.55 * (1 - lost)} strokeWidth={stroke} strokeLinejoin="round" />
    {lost > 0 ? <polygon points={pts(p)} fill={colors.lost} fillOpacity={0.45 * lost} stroke={colors.white} strokeOpacity={0.8 * lost} strokeWidth={2.5} strokeDasharray="10 7" /> : null}
  </>
);

const TowerPart: React.FC<{ x0: number; x1: number; y0: number; y1: number; lost: number; draw: number; seed: number }> = ({ x0, x1, y0, y1, lost, draw, seed }) => {
  const h = H * draw;
  const lvl = h / LEVELS;
  const solid = 1 - lost;
  // windows: a glass band per level on the south and east faces; a few lit (night)
  const bands: React.ReactNode[] = [];
  for (let k = 0; k < LEVELS && (k + 1) * lvl <= h + 0.01; k++) {
    const za = k * lvl + lvl * 0.3;
    const zb = k * lvl + lvl * 0.8;
    const step = 2;
    for (let x = x0 + 0.5; x < x1 - 0.4; x += step) {
      const lit = (Math.floor(x * 7 + k * 13 + seed * 5) % 9) === 0;
      const xb = Math.min(x1 - 0.4, x + step - 0.6);
      bands.push(<polygon key={`s${k}-${x}`} points={pts([iso(x, y1, za), iso(xb, y1, za), iso(xb, y1, zb), iso(x, y1, zb)])} fill={lit ? colors.window : "#2c3756"} opacity={solid} />);
    }
    for (let y = y0 + 0.5; y < y1 - 0.4; y += step) {
      const yb = Math.min(y1 - 0.4, y + step - 0.6);
      bands.push(<polygon key={`e${k}-${y}`} points={pts([iso(x1, y, za), iso(x1, yb, za), iso(x1, yb, zb), iso(x1, y, zb)])} fill="#263049" opacity={solid} />);
    }
  }
  return (
    <g>
      <Face p={[iso(x0, y1, 0), iso(x1, y1, 0), iso(x1, y1, h), iso(x0, y1, h)]} fill="#7d8aa8" lost={lost} />
      <Face p={[iso(x1, y0, 0), iso(x1, y1, 0), iso(x1, y1, h), iso(x1, y0, h)]} fill="#5d6886" lost={lost} />
      {bands}
      <Face p={[iso(x0, y0, h), iso(x1, y0, h), iso(x1, y1, h), iso(x0, y1, h)]} fill="#b9c2d6" lost={lost} />
    </g>
  );
};

export const Shot2Axon: React.FC = () => {
  const { f, draw, lost, labels, names } = useStates();
  const T = { y0: 0, y1: 12 };
  const D = { x0: 0, x1: 55, y0: 12, y1: 30 };
  const ground = (x0: number, x1: number, y0: number, y1: number) => pts([iso(x0, y0, 0), iso(x1, y0, 0), iso(x1, y1, 0), iso(x0, y1, 0)]);
  const wave = (f / 30) * 0.6;
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* site: road, lot, beach, ocean */}
        <polygon points={ground(-34, 64, -14, 40)} fill="#16213f" />
        <polygon points={ground(-30, -24, -40, 60)} fill="#3a3f4b" />
        {[-34, -24, -14, -4, 6, 16, 26, 36, 46].map((y) => (
          <line key={y} x1={iso(-27, y, 0)[0]} y1={iso(-27, y, 0)[1]} x2={iso(-27, y + 5, 0)[0]} y2={iso(-27, y + 5, 0)[1]} stroke="#cfc7a8" strokeWidth={3} opacity={0.7} />
        ))}
        <polygon points={ground(64, 72, -40, 60)} fill="#b8a777" opacity={0.75} />
        <polygon points={ground(72, 120, -40, 60)} fill="#1f5f86" />
        {[0, 1, 2, 3].map((k) => {
          const x = 74 + (((k * 6 + wave * 10) % 24));
          return <line key={k} x1={iso(x, -40, 0)[0]} y1={iso(x, -40, 0)[1]} x2={iso(x, 60, 0)[0]} y2={iso(x, 60, 0)[1]} stroke="#9fd0ea" strokeWidth={2} opacity={0.35} />;
        })}
        {/* pool deck with the garage below: slab edge and a dashed garage outline */}
        <polygon points={pts([iso(D.x0, D.y1, 0), iso(D.x1, D.y1, 0), iso(D.x1, D.y1, -2.4), iso(D.x0, D.y1, -2.4)])} fill="#0e1a33" stroke={colors.white} strokeOpacity={0.45} strokeDasharray="8 6" strokeWidth={2} />
        <polygon points={pts([iso(D.x1, D.y0, 0), iso(D.x1, D.y1, 0), iso(D.x1, D.y1, -2.4), iso(D.x1, D.y0, -2.4)])} fill="#0b1529" stroke={colors.white} strokeOpacity={0.45} strokeDasharray="8 6" strokeWidth={2} />
        <polygon points={ground(D.x0, D.x1, D.y0, D.y1)} fill="#8f8a80" stroke={colors.white} strokeOpacity={0.7} strokeWidth={2} />
        <polygon points={ground(16, 33, 17, 24)} fill={colors.pool} stroke={colors.white} strokeWidth={2} />
        {[
          [4, 26],
          [12, 26],
          [40, 26],
          [50, 18],
        ].map(([x, y], i) => (
          <g key={i}>
            <polygon points={ground(x, x + 4, y, y + 2)} fill="#4f8a4a" />
          </g>
        ))}
        {/* the tower: west, middle, east (drawn back to front) */}
        {PARTS.map((p, i) => (
          <TowerPart key={p.key} x0={p.x0} x1={p.x1} y0={T.y0} y1={T.y1} lost={lost[p.key]} draw={draw} seed={i} />
        ))}
        {/* height dimension on the west end */}
        <g opacity={names}>
          {(() => {
            const a = iso(0, 12, 0);
            const b = iso(0, 12, H);
            return (
              <>
                <line x1={a[0] - 40} y1={a[1]} x2={b[0] - 40} y2={b[1]} stroke={colors.gold} strokeWidth={3} />
                <line x1={a[0] - 52} y1={a[1]} x2={a[0] - 28} y2={a[1]} stroke={colors.gold} strokeWidth={3} />
                <line x1={b[0] - 52} y1={b[1]} x2={b[0] - 28} y2={b[1]} stroke={colors.gold} strokeWidth={3} />
                <rect x={a[0] - 270} y={(a[1] + b[1]) / 2 - 30} width={212} height={76} rx={4} fill="#0b1329" fillOpacity={0.85} />
                <text x={a[0] - 66} y={(a[1] + b[1]) / 2} textAnchor="end" fill={colors.gold} fontSize={26} style={lab}>
                  12 STORIES
                </text>
                <text x={a[0] - 66} y={(a[1] + b[1]) / 2 + 32} textAnchor="end" fill={colors.gold} fontSize={22} style={lab}>
                  + PENTHOUSE
                </text>
              </>
            );
          })()}
        </g>
        {/* part names on the roofs */}
        {PARTS.map((p) => {
          const c = iso((p.x0 + p.x1) / 2, 6, H * draw);
          return (
            <text key={p.key} x={c[0]} y={c[1] + 8} textAnchor="middle" fill={p.key === "west" ? "#0b1329" : colors.white} fillOpacity={p.key === "west" ? 0.85 : 0.9} fontSize={24} style={lab} opacity={names}>
              {p.key.toUpperCase()}
            </text>
          );
        })}
        {/* callouts */}
        <Callout x={200} y={640} px={iso(8, 12, 9)[0]} py={iso(8, 12, 9)[1]} o={labels} lines={["WEST PART · STOOD"]} />
        <Callout x={1420} y={470} px={iso(60, 6, 14)[0]} py={iso(60, 6, 14)[1]} o={labels} color={colors.redBright} lines={["MIDDLE + EAST", "COLLAPSED"]} />
        {(() => {
          const d = iso(48, 29, 0);
          return <Callout x={1080} y={870} px={d[0]} py={d[1]} o={names} lines={["POOL DECK", "parking garage below"]} />;
        })()}
        {(() => {
          const o = iso(82, 16, 0);
          return (
            <text x={o[0]} y={o[1]} fill="#9fd0ea" fontSize={28} style={lab} opacity={names * 0.9}>
              ATLANTIC OCEAN
            </text>
          );
        })()}
        {(() => {
          const c = iso(-27, 14, 0);
          return (
            <text x={c[0] - 10} y={c[1] + 34} textAnchor="middle" fill={colors.white} fillOpacity={0.7} fontSize={22} style={lab} opacity={names}>
              COLLINS AVE
            </text>
          );
        })()}
        <NorthArrow x={1800} y={680} dx={-A.so[0]} dy={-A.so[1]} o={names} />
        <Legend x={1540} y={170} o={labels} />
      </svg>
      <TopTag from={10} size={46} top={50}>
        PARTIAL COLLAPSE · 1:22 A.M.
      </TopTag>
    </Blueprint>
  );
};

// ---------------------------------------------------------------------------
// Option B: a clearer plan view (top-down) with names, status and a legend.
// ---------------------------------------------------------------------------

export const Shot2Plan: React.FC = () => {
  const { f, lost, labels, names } = useStates();
  const sx = (x: number) => 320 + x * 21; // model x (0..60) to screen
  const sy = (y: number) => 200 + y * 21; // model y (0 = north face of tower)
  const T = { y0: 0, y1: 12 };
  const D = { x0: 0, x1: 55, y0: 12, y1: 33 };
  const wave = (f / 30) * 20;
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* Collins Ave */}
        <rect x={150} y={60} width={90} height={960} fill="#2b303b" />
        {Array.from({ length: 12 }, (_, k) => (
          <rect key={k} x={222} y={70 + k * 80} width={5} height={40} fill="#cfc7a8" opacity={0.6} />
        ))}
        <text x={195} y={560} fill={colors.white} fillOpacity={0.75} fontSize={24} style={lab} transform="rotate(-90 195 560)" textAnchor="middle" dy={8}>
          COLLINS AVENUE
        </text>
        {/* beach and ocean */}
        <rect x={sx(63)} y={60} width={90} height={960} fill="#b8a777" opacity={0.6} />
        <rect x={sx(63) + 90} y={60} width={1920} height={960} fill="#1f5f86" />
        {[0, 1, 2, 3, 4].map((k) => (
          <path key={k} d={`M ${sx(63) + 140 + k * 46} 60 l 0 960`} stroke="#9fd0ea" strokeWidth={2} strokeDasharray="30 22" strokeDashoffset={-wave - k * 17} opacity={0.35} />
        ))}
        <text x={sx(63) + 230} y={560} fill="#cfe8f4" fontSize={30} style={lab} transform={`rotate(90 ${sx(63) + 230} 560)`} textAnchor="middle">
          ATLANTIC OCEAN
        </text>
        <text x={sx(63) + 55} y={560} fill="#0b1329" fillOpacity={0.8} fontSize={20} style={lab} transform={`rotate(90 ${sx(63) + 55} 560)`} textAnchor="middle">
          BEACH
        </text>
        {/* pool deck */}
        <rect x={sx(D.x0)} y={sy(D.y0)} width={sx(D.x1) - sx(D.x0)} height={sy(D.y1) - sy(D.y0)} fill="#5d6474" stroke={colors.white} strokeOpacity={0.6} strokeWidth={2} />
        <rect x={sx(16)} y={sy(18)} width={sx(33) - sx(16)} height={sy(25) - sy(18)} rx={8} fill={colors.pool} stroke={colors.white} strokeWidth={2} />
        <text x={(sx(16) + sx(33)) / 2} y={sy(21.5) + 9} textAnchor="middle" fill="#0b1329" fontSize={22} style={lab}>
          POOL
        </text>
        <text x={sx(D.x0) + 24} y={sy(D.y1) - 26} fill={colors.white} fontSize={26} style={lab} opacity={names}>
          POOL DECK
        </text>
        <text x={sx(D.x0) + 24} y={sy(D.y1) - 26 + 30} fill={colors.white} fillOpacity={0.7} fontSize={20} style={lab} opacity={names}>
          (PARKING GARAGE BELOW)
        </text>
        {/* tower parts */}
        {PARTS.map((p) => {
          const l = lost[p.key];
          const x = sx(p.x0);
          const w = sx(p.x1) - sx(p.x0);
          const y = sy(T.y0);
          const h = sy(T.y1) - sy(T.y0);
          const solid = "#8e9bb8";
          return (
            <g key={p.key}>
              <rect x={x} y={y} width={w} height={h} fill={solid} opacity={1 - l} stroke={colors.white} strokeWidth={3} />
              {l > 0 ? <rect x={x} y={y} width={w} height={h} fill={colors.lost} fillOpacity={0.3 * l} stroke={colors.white} strokeWidth={3} strokeDasharray="12 8" opacity={l} /> : null}
              <text x={x + w / 2} y={y + h / 2 - 6} textAnchor="middle" fill={p.key === "west" ? "#0b1329" : colors.white} fontSize={34} style={lab} opacity={names}>
                {p.key.toUpperCase()}
              </text>
              <text x={x + w / 2} y={y + h / 2 + 34} textAnchor="middle" fill={p.key === "west" ? "#0b1329" : colors.redBright} fontSize={24} style={lab} opacity={labels}>
                {p.key === "west" ? "STOOD" : "COLLAPSED"}
              </text>
            </g>
          );
        })}
        <text x={sx(0)} y={sy(0) - 22} fill={colors.white} fillOpacity={0.85} fontSize={24} style={lab} opacity={names}>
          CHAMPLAIN TOWERS SOUTH · 12 STORIES + PENTHOUSE
        </text>
        <NorthArrow x={sx(60) + 40} y={sy(D.y1) - 60} dx={0} dy={-1} o={names} />
        <Legend x={sx(D.x1) - 330} y={sy(D.y1) - 132} o={labels} />
      </svg>
      <TopTag from={10} size={46} top={30}>
        PARTIAL COLLAPSE · 1:22 A.M.
      </TopTag>
    </Blueprint>
  );
};

// ---------------------------------------------------------------------------
// Option C: front elevation (seen from the pool deck, looking north) + a key plan.
// ---------------------------------------------------------------------------

export const Shot2Elevation: React.FC = () => {
  const { lost, labels, names, draw } = useStates();
  const X0 = 300;
  const U = 20; // px per model unit (60 units = 1200 px)
  const G = 800; // ground line
  const LV = 45; // px per level
  const sx = (x: number) => X0 + x * U;
  const top = (k: number) => G - k * LV;
  const built = LEVELS * draw;
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* ground, deck, garage */}
        <rect x={160} y={G} width={1500} height={4} fill={colors.white} opacity={0.8} />
        <rect x={sx(0)} y={G + 4} width={sx(55) - sx(0)} height={58} fill="#0e1a33" stroke={colors.white} strokeOpacity={0.5} strokeDasharray="8 6" strokeWidth={2} />
        <text x={sx(27.5)} y={G + 42} textAnchor="middle" fill={colors.white} fillOpacity={0.7} fontSize={22} style={lab} opacity={names}>
          PARKING GARAGE (UNDER THE POOL DECK)
        </text>
        {/* tower parts */}
        {PARTS.map((p) => {
          const l = lost[p.key];
          const x = sx(p.x0);
          const w = sx(p.x1) - sx(p.x0);
          const levels = Math.floor(built);
          const nodes: React.ReactNode[] = [];
          for (let k = 0; k < levels; k++) {
            const pent = k === LEVELS - 1;
            const inset = pent ? 40 : 0;
            const yb = top(k);
            const yt = top(k + 1);
            nodes.push(<rect key={`l${k}`} x={x + inset} y={yt} width={w - inset * 2} height={LV} fill="#7d8aa8" stroke="#0b1329" strokeOpacity={0.5} strokeWidth={1} />);
            // windows and a balcony line
            for (let wx = x + inset + 12; wx < x + w - inset - 30; wx += 34) {
              const lit = (Math.floor(wx * 0.37 + k * 11) % 8) === 0;
              nodes.push(<rect key={`w${k}-${wx}`} x={wx} y={yt + 9} width={24} height={LV - 20} fill={lit ? colors.window : "#2c3756"} />);
            }
            nodes.push(<rect key={`b${k}`} x={x + inset} y={yb - 6} width={w - inset * 2} height={5} fill="#d9dfeb" />);
          }
          const hTop = top(LEVELS);
          return (
            <g key={p.key}>
              <g opacity={1 - l}>{nodes}</g>
              {l > 0 ? (
                <g opacity={l}>
                  <polygon
                    points={pts([
                      [x, G],
                      [x, top(LEVELS - 1)],
                      [x + 40, top(LEVELS - 1)],
                      [x + 40, hTop],
                      [x + w - 40, hTop],
                      [x + w - 40, top(LEVELS - 1)],
                      [x + w, top(LEVELS - 1)],
                      [x + w, G],
                    ])}
                    fill={colors.lost}
                    fillOpacity={0.25}
                    stroke={colors.white}
                    strokeWidth={3}
                    strokeDasharray="12 8"
                  />
                </g>
              ) : null}
              <text x={x + w / 2} y={hTop - 22} textAnchor="middle" fill={colors.white} fontSize={30} style={lab} opacity={names}>
                {p.key.toUpperCase()}
              </text>
              <text x={x + w / 2} y={top(6)} textAnchor="middle" fill={colors.redBright} fontSize={30} style={lab} opacity={l > 0.5 ? labels : 0}>
                COLLAPSED
              </text>
              {p.key === "west" ? (
                <g opacity={labels}>
                  <rect x={x + w / 2 - 70} y={top(6) - 34} width={140} height={46} rx={4} fill="#0b1329" fillOpacity={0.9} />
                  <text x={x + w / 2} y={top(6)} textAnchor="middle" fill={colors.white} fontSize={30} style={lab}>
                    STOOD
                  </text>
                </g>
              ) : null}
            </g>
          );
        })}
        {/* level count */}
        <g opacity={names}>
          <line x1={sx(0) - 40} y1={G} x2={sx(0) - 40} y2={top(LEVELS)} stroke={colors.gold} strokeWidth={3} />
          <line x1={sx(0) - 52} y1={G} x2={sx(0) - 28} y2={G} stroke={colors.gold} strokeWidth={3} />
          <line x1={sx(0) - 52} y1={top(LEVELS)} x2={sx(0) - 28} y2={top(LEVELS)} stroke={colors.gold} strokeWidth={3} />
          <text x={sx(0) - 60} y={top(7)} textAnchor="end" fill={colors.gold} fontSize={26} style={lab}>
            12 STORIES
          </text>
          <text x={sx(0) - 60} y={top(7) + 32} textAnchor="end" fill={colors.gold} fontSize={22} style={lab}>
            + PENTHOUSE
          </text>
        </g>
        {/* key plan: where this view is from */}
        <g transform="translate(1600 150)" opacity={names}>
          <rect x={0} y={0} width={250} height={250} rx={10} fill="#0b1329" fillOpacity={0.9} stroke={colors.white} strokeOpacity={0.3} />
          <text x={125} y={32} textAnchor="middle" fill={colors.white} fillOpacity={0.8} fontSize={18} style={lab}>
            KEY PLAN
          </text>
          <rect x={200} y={44} width={40} height={196} fill="#1f5f86" />
          {PARTS.map((p) => (
            <rect key={p.key} x={20 + p.x0 * 2.8} y={70} width={(p.x1 - p.x0) * 2.8} height={34} fill={p.key === "west" ? "#8e9bb8" : colors.lost} fillOpacity={p.key === "west" ? 1 : 0.5 + 0.5 * (1 - lost[p.key])} stroke={colors.white} strokeWidth={1.5} strokeDasharray={lost[p.key] > 0.5 ? "5 3" : undefined} />
          ))}
          <rect x={20} y={104} width={55 * 2.8} height={58} fill="#5d6474" stroke={colors.white} strokeOpacity={0.5} />
          <text x={20 + 27 * 2.8} y={140} textAnchor="middle" fill={colors.white} fontSize={14} style={lab}>
            DECK
          </text>
          <path d="M 105 225 L 105 178" stroke={colors.gold} strokeWidth={4} />
          <polygon points="105,168 96,184 114,184" fill={colors.gold} />
          <text x={125} y={242} textAnchor="middle" fill={colors.gold} fontSize={14} style={lab}>
            VIEW
          </text>
          <text x={220} y={160} textAnchor="middle" fill="#cfe8f4" fontSize={12} style={lab} transform="rotate(90 220 160)">
            OCEAN
          </text>
        </g>
        <g transform="translate(1600 430)" opacity={labels}>
          <rect x={0} y={0} width={250} height={112} rx={10} fill="#0b1329" fillOpacity={0.9} stroke={colors.white} strokeOpacity={0.25} />
          <rect x={20} y={22} width={44} height={26} fill="#7d8aa8" stroke={colors.white} strokeWidth={2} />
          <text x={80} y={44} fill={colors.white} fontSize={20} style={lab}>
            STOOD
          </text>
          <rect x={20} y={66} width={44} height={26} fill={colors.lost} fillOpacity={0.35} stroke={colors.white} strokeWidth={2} strokeDasharray="7 5" />
          <text x={80} y={88} fill={colors.white} fontSize={20} style={lab}>
            COLLAPSED
          </text>
        </g>
      </svg>
      <TopTag from={10} size={46} top={30}>
        PARTIAL COLLAPSE · 1:22 A.M.
      </TopTag>
    </Blueprint>
  );
};

export const Shot2OptionCompositions: React.FC = () => (
  <>
    {[
      ["A-Axon", Shot2Axon],
      ["B-Plan", Shot2Plan],
      ["C-Elevation", Shot2Elevation],
    ].map(([id, C]) => (
      <Composition key={id as string} id={`SurfShot2-${id}`} component={C as React.FC} durationInFrames={SHOT2_FRAMES * LEN / 2} fps={30} width={1920} height={1080} />
    ))}
  </>
);
