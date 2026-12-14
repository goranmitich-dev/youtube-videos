import React from "react";
import { geoMercator, geoPath } from "d3-geo";
import type { FeatureCollection, Geometry } from "geojson";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";
import world from "world-atlas/countries-50m.json";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { project, US_PATH } from "../../grid/map";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { shotByNumber } from "../data";
import { remindClicks, REMIND_FROM } from "../remind";
import { colors, fonts } from "../theme";
import { Dali, HarborScene, Terminal, camAt, useMat } from "../three/Harbor";
import { at, beatAt, ramp, shotLen, Tag, TopTag, Typewriter } from "./common";
import { Checklist, DataTag, Draw, HarborMap, MAP, MapPin, Mark, Navy, OUT, PostMortem, ShipSide, Stamp, Svg, T, TopDown, tx } from "./kb";

/*
 * Chapter "The ships got bigger" (shots 27–50): ships grow, Panama, the port, Dali's numbers,
 * the 1980 strike and the fender, the Sunshine Skyway, the 1991 rules and the grandfather clause,
 * the vulnerability assessment, the first half of the post-mortem, and the like-and-subscribe card.
 */

const INKC = "#e9f1fb";
const DIM = "#8a93ad";
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Fade in from black over n frames (for a shot that follows a different look). */
const FadeIn: React.FC<{ n?: number; children: React.ReactNode }> = ({ n = 10, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: ramp(f, 0, n) }}>{children}</AbsoluteFill>;
};

/** Container ship seen from above, bow at (x, y), pointing at angle rot (degrees, 0 = right). */
const HullTop: React.FC<{ x: number; y: number; len: number; beam: number; rot?: number; color?: string; p?: number; stacks?: number }> = ({ x, y, len, beam, rot = 0, color = colors.gold, p = 1, stacks = 8 }) => {
  const b = beam / 2;
  const d = `M 0 0 Q ${-beam * 0.15} ${-b} ${-beam * 1.1} ${-b} L ${-len} ${-b} L ${-len} ${b} L ${-beam * 1.1} ${b} Q ${-beam * 0.15} ${b} 0 0 Z`;
  const bayW = (len - beam * 1.6) / stacks;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot})`} opacity={p}>
      <path d={d} fill="rgba(212,162,58,0.16)" stroke={color} strokeWidth={4} strokeLinejoin="round" />
      {Array.from({ length: stacks }, (_, i) => (
        <rect key={i} x={-len + beam * 0.3 + i * bayW} y={-b + beam * 0.16} width={bayW * 0.84} height={beam * 0.68} fill="rgba(212,162,58,0.28)" stroke={color} strokeWidth={1.5} />
      ))}
      <rect x={-len + beam * 0.1} y={-b + 3} width={Math.max(6, beam * 0.16)} height={beam - 6} fill={INKC} opacity={0.75} />
    </g>
  );
};

/** Smooth SVG path through points (Catmull-Rom). */
const smooth = (pts: [number, number][]) => {
  let d = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[Math.min(pts.length - 1, i + 2)];
    d += ` C ${p1[0] + (p2[0] - p0[0]) / 6} ${p1[1] + (p2[1] - p0[1]) / 6} ${p2[0] - (p3[0] - p1[0]) / 6} ${p2[1] - (p3[1] - p1[1]) / 6} ${p2[0]} ${p2[1]}`;
  }
  return d;
};

/** Small truss-arch bridge icon (elevation): deck at y, width w, centered at cx. */
const MiniBridge: React.FC<{ cx: number; y: number; w: number; color?: string; p?: number; water?: boolean }> = ({ cx, y, w, color = INKC, p = 1, water = true }) => {
  const half = w * 0.4;
  const H = w * 0.16;
  const n = 14;
  const top = (x: number) => y - H * Math.max(0, 1 - (x / half) ** 2) - w * 0.02;
  let d = `M ${cx - w / 2} ${y} L ${cx + w / 2} ${y} `;
  for (let i = 0; i < n; i++) {
    const xa = -half + (2 * half * i) / n;
    const xb = -half + (2 * half * (i + 1)) / n;
    d += `M ${cx + xa} ${top(xa)} L ${cx + xb} ${top(xb)} M ${cx + xb} ${y} L ${cx + xb} ${top(xb)} `;
    d += i % 2 ? `M ${cx + xa} ${top(xa)} L ${cx + xb} ${y} ` : `M ${cx + xa} ${y} L ${cx + xb} ${top(xb)} `;
  }
  const yw = y + w * 0.22;
  return (
    <g opacity={p} fill="none" stroke={color} strokeLinecap="round" strokeLinejoin="round">
      <path d={d} strokeWidth={4} />
      {[-0.27, 0.27].map((k) => (
        <rect key={k} x={cx + k * w - 12} y={y + 4} width={24} height={yw - y - 4} strokeWidth={4} fill="rgba(233,241,251,0.06)" />
      ))}
      {[-0.44, 0.44].map((k) => (
        <line key={k} x1={cx + k * w} y1={y} x2={cx + k * w} y2={yw} strokeWidth={4} />
      ))}
      {water ? <line x1={cx - w * 0.6} y1={yw} x2={cx + w * 0.6} y2={yw} strokeWidth={3} strokeDasharray="22 14" opacity={0.5} /> : null}
    </g>
  );
};

// =====================================================================
// 27: ship silhouettes grow, decade by decade
// =====================================================================

const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const ships: { len: number; kind: "1970s" | "mid" | "dali" }[] = [
    { len: 170, kind: "1970s" },
    { len: 270, kind: "mid" },
    { len: 390, kind: "mid" },
    { len: 560, kind: "dali" },
  ];
  let x = 200;
  const xs = ships.map((s) => {
    const c = x + s.len / 2;
    x += s.len + 60;
    return c;
  });
  const y = 660;
  return (
    <Navy>
      <Svg>
        <line x1={120} y1={y} x2={1800} y2={y} stroke={INKC} strokeWidth={3} strokeDasharray="26 16" opacity={0.45} />
        {ships.map((s, i) => {
          const p = ramp(f, 2 + i * 9, 14 + i * 9);
          return (
            <g key={i} transform={`translate(${xs[i]} ${y}) scale(${0.85 + 0.15 * p}) translate(${-xs[i]} ${-y})`}>
              <ShipSide x={xs[i]} y={y} len={s.len} kind={s.kind} p={p} />
            </g>
          );
        })}
        <g opacity={ramp(f, 30, 44)}>
          <line x1={200} y1={y + 80} x2={1720} y2={y + 80} stroke={colors.gold} strokeWidth={4} />
          <path d={`M 1740 ${y + 80} L 1712 ${y + 66} L 1712 ${y + 94} Z`} fill={colors.gold} />
          <T x={200} y={y + 130} anchor="start" size={28} color={DIM}>
            1970s
          </T>
          <T x={1740} y={y + 130} anchor="end" size={28} color={DIM}>
            2010s
          </T>
        </g>
      </Svg>
      <TopTag from={at(27, "S30:kept")}>THE SHIPS KEPT GROWING</TopTag>
    </Navy>
  );
};

// =====================================================================
// 28: Panama locks, then the arrow up to the East Coast and Baltimore
// =====================================================================

const topo = world as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>;
const COUNTRIES = (feature(topo, topo.objects.countries) as FeatureCollection<Geometry, { name: string }>).features;
const AMER = geoMercator().fitExtent(
  [
    [900, 270],
    [1860, 870],
  ],
  { type: "Feature", properties: {}, geometry: { type: "MultiPoint", coordinates: [[-92, 7.5], [-66, 40.5]] } },
);
const amPath = geoPath(AMER);
const AM_LAND = COUNTRIES.map((c) => ({ name: c.properties.name, d: amPath(c) ?? "" })).filter((c) => c.d.length > 0);
const am = (lon: number, lat: number) => AMER([lon, lat]) as [number, number];
const PANAMA = am(-79.7, 9.1);
const BALT = am(-76.6, 39.29);
const ROUTE: [number, number][] = [PANAMA, am(-78.2, 13.5), am(-74.6, 19.0), am(-72.6, 24.5), am(-73.2, 31.5), am(-75.2, 36.6), am(-76.25, 38.3), BALT];
const ROUTE_D = smooth(ROUTE);

/** The two lock flights, schematic, from above (1920×1080 space). */
const Locks: React.FC<{ f: number }> = ({ f }) => {
  const newP = ramp(f, at(28, "S31:opened") - 4, at(28, "S31:opened") + 14);
  const wider = ramp(f, at(28, "S31:wider"), at(28, "S31:wider") + 14);
  const big = ramp(f, at(28, "S31:bigger") - 12, shotLen(28), 0, 1);
  const bigX = interpolate(big, [0, 1], [60, 1500]);
  const chamber = (x0: number, x1: number, y0: number, h: number, color: string) => (
    <g>
      <rect x={x0} y={y0} width={x1 - x0} height={h} fill="#0d2a4c" stroke={color} strokeWidth={5} />
      {[x0, (x0 + x1) / 2, x1].map((gx) => (
        <g key={gx}>
          <line x1={gx - 10} y1={y0} x2={gx + 10} y2={y0 + h / 2} stroke={color} strokeWidth={6} />
          <line x1={gx - 10} y1={y0 + h} x2={gx + 10} y2={y0 + h / 2} stroke={color} strokeWidth={6} />
        </g>
      ))}
    </g>
  );
  return (
    <Svg>
      <defs>
        <clipPath id="chb-newlock">
          <rect x={200} y={540} width={1520} height={190} />
        </clipPath>
      </defs>
      <T x={260} y={300} anchor="start" size={30} color={DIM}>
        ORIGINAL LOCKS
      </T>
      {chamber(260, 1660, 330, 90, INKC)}
      <HullTop x={900} y={375} len={460} beam={62} stacks={7} color={INKC} />
      <g opacity={newP}>
        <T x={200} y={510} anchor="start" size={30} color={colors.gold}>
          NEW LOCKS · 2016
        </T>
        {chamber(200, 1720, 550, 170, colors.gold)}
        <g clipPath="url(#chb-newlock)">
          <HullTop x={bigX} y={635} len={980} beam={128} stacks={14} />
        </g>
        <g opacity={wider}>
          <line x1={1790} y1={550} x2={1790} y2={720} stroke={colors.gold} strokeWidth={4} />
          <path d="M 1790 548 L 1778 572 L 1802 572 Z M 1790 722 L 1778 698 L 1802 698 Z" fill={colors.gold} />
          <T x={1790} y={770} size={28} color={colors.gold}>
            WIDER
          </T>
        </g>
      </g>
    </Svg>
  );
};

const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(28, 0);
  const b2 = beatAt(28, 1);
  const shrink = ramp(f, b1 - 26, b1 - 4);
  const s = interpolate(shrink, [0, 1], [1, 0.42]);
  const ox = interpolate(shrink, [0, 1], [0, 50]);
  const oy = interpolate(shrink, [0, 1], [0, 300]);
  const map = ramp(f, b1 - 22, b1);
  const arrow = ramp(f, b1, b1 + 26);
  const end = ROUTE[ROUTE.length - 1];
  const prev = ROUTE[ROUTE.length - 2];
  const ang = (Math.atan2(end[1] - prev[1], end[0] - prev[0]) * 180) / Math.PI;
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: map }}>
        <Svg>
          {AM_LAND.map((c) => (
            <path key={c.name} d={c.d} fill={c.name === "United States of America" ? "#1d2b52" : "#16213f"} stroke={INKC} strokeWidth={1.6} strokeOpacity={0.7} />
          ))}
          <circle cx={PANAMA[0]} cy={PANAMA[1]} r={11} fill={colors.gold} stroke={OUT} strokeWidth={3} />
          <T x={PANAMA[0] + 22} y={PANAMA[1] + 46} anchor="start" size={24} color={colors.gold}>
            PANAMA CANAL
          </T>
          <Draw d={ROUTE_D} p={arrow} color={colors.gold} w={7} />
          <g opacity={ramp(f, b1 + 20, b1 + 26)} transform={`translate(${end[0]} ${end[1]}) rotate(${ang})`}>
            <path d="M 4 0 L -22 -14 L -22 14 Z" fill={colors.gold} />
          </g>
          <g opacity={ramp(f, b1 + 2, b1 + 14)}>
            <T x={am(-68, 30.5)[0]} y={am(-68, 30.5)[1]} size={26} color={INKC}>
              U.S. EAST COAST
            </T>
          </g>
          <MapPin at={BALT} text="BALTIMORE" p={ramp(f, b2 - 2, b2 + 10)} dx={190} dy={10} size={28} />
          {f > b2 ? <circle cx={BALT[0]} cy={BALT[1]} r={14 + ((f - b2) % 30) * 1.6} fill="none" stroke={colors.gold} strokeWidth={3} opacity={1 - ((f - b2) % 30) / 30} /> : null}
        </Svg>
      </AbsoluteFill>
      <div
        style={{
          position: "absolute",
          left: ox,
          top: oy,
          width: 1920,
          height: 1080,
          transformOrigin: "0 0",
          scale: String(s),
          overflow: "hidden",
          background: shrink > 0 ? "#0b1329" : undefined,
          outline: shrink > 0 ? `${4 / s}px solid rgba(233,241,251,${0.5 * shrink})` : undefined,
        }}
      >
        <Locks f={f} />
      </div>
      <AbsoluteFill style={{ opacity: 1 - ramp(f, b2 - 10, b2 - 2) }}>
        <TopTag from={at(28, "S31:2016")}>2016 · NEW PANAMA LOCKS</TopTag>
      </AbsoluteFill>
      {f >= b2 - 4 ? <TopTag from={b2}>BALTIMORE WANTED THEM</TopTag> : null}
    </Navy>
  );
};

// =====================================================================
// 29: the port terminal: the berth darkens as it is dredged, the cranes rise; a green check
// =====================================================================

const SHALLOW = [0x4f, 0x8a, 0xa6];
const DEEP = [0x1a, 0x40, 0x5e];
/** The berth strip, shaded from shallow to deep (quantized so the material cache stays small). */
const Berth: React.FC<{ deep: number }> = ({ deep }) => {
  const q = Math.round(deep * 12) / 12;
  const hex = "#" + SHALLOW.map((c, i) => Math.round(c + (DEEP[i] - c) * q).toString(16).padStart(2, "0")).join("");
  const m = useMat(hex);
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.15, 40]} material={m}>
      <planeGeometry args={[800, 80]} />
    </mesh>
  );
};

/** Container stacks in the terminal yard (blocks of boxes behind the quay). */
const YARD_COLORS = ["#c94a2e", "#2f6fb0", "#d4a23a", "#3e8a5a", "#8a8f99"];
const YardBlock: React.FC<{ x: number; z: number; h: number; color: string }> = ({ x, z, h, color }) => {
  const m = useMat(color);
  return (
    <mesh position={[x, h / 2 + 0.6, z]} material={m}>
      <boxGeometry args={[36, h, 22]} />
    </mesh>
  );
};
const Yard: React.FC = () => (
  <group>
    {Array.from({ length: 4 }, (_, r) =>
      Array.from({ length: 14 }, (_, c) => {
        const k = r * 14 + c;
        return <YardBlock key={k} x={-340 + c * 52} z={-70 - r * 50} h={5 + ((k * 7) % 4) * 2.6} color={YARD_COLORS[(k * 3 + r) % 5]} />;
      }),
    )}
  </group>
);

const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const deep = ramp(f, at(29, "S33:dredged"), at(29, "S33:berths") + 8);
  const craneH = ramp(f, at(29, "S33:installed"), at(29, "S33:cranes") + 10, 0.35, 1);
  const cam = camAt({ position: [-330, 130, 380], target: [0, 18, 10], fov: 40 }, { position: [-290, 118, 340], target: [0, 22, 10], fov: 40 }, shotLen(29), f);
  const ok = at(29, "S34:it");
  return (
    <FadeIn>
      <HarborScene mood="day" bridge={false} camera={cam}>
        <Terminal deep={0} craneH={craneH} />
        <Berth deep={deep} />
        <Yard />
      </HarborScene>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center", gap: 24 }}>
        <Tag from={at(29, "S33:deeper")} size={46}>
          DEEPER BERTHS
        </Tag>
        <Tag from={at(29, "S33:bigger")} size={46}>
          BIGGER CRANES
        </Tag>
      </div>
      {f >= ok - 2 ? (
        <>
          <Mark kind="check" x={1360} y={600} s={1.5} p={ramp(f, ok, ok + 12)} />
          <div style={{ position: "absolute", left: 1450, top: 562 }}>
            <Tag from={ok + 2} size={46} color={colors.ok}>
              IT WORKED
            </Tag>
          </div>
        </>
      ) : null}
    </FadeIn>
  );
};

// =====================================================================
// 30: U.S. ports by cars handled, Baltimore on top
// =====================================================================

const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const grow = (i: number) => ramp(f, 6 + i * 4, 34 + i * 4);
  const top = at(30, "S35:busiest");
  const lens = [1080, 800, 680, 560, 450];
  const y0 = 330;
  const gap = 96;
  const h = 64;
  return (
    <FadeIn n={8}>
      <Navy>
        <Svg>
          <T x={520} y={280} anchor="start" size={28} color={DIM}>
            AUTOS & LIGHT TRUCKS HANDLED · U.S. PORTS
          </T>
          {lens.map((L, i) => {
            const y = y0 + i * gap;
            const p = grow(i);
            const first = i === 0;
            return (
              <g key={i}>
                <rect x={520} y={y} width={Math.max(4, L * p)} height={h} fill={first ? colors.gold : "#4a5570"} />
                {first ? (
                  <T x={490} y={y + h / 2 + 11} anchor="end" size={32} color={colors.gold}>
                    BALTIMORE
                  </T>
                ) : null}
              </g>
            );
          })}
          <g opacity={ramp(f, 30, 42)}>
            <path d={`M 490 ${y0 + gap} L 470 ${y0 + gap} L 470 ${y0 + 4 * gap + h} L 490 ${y0 + 4 * gap + h}`} fill="none" stroke={DIM} strokeWidth={3} />
            <T x={450} y={y0 + 2.5 * gap + h / 2 - 2} anchor="end" size={28} color={DIM}>
              OTHER PORTS
            </T>
          </g>
          <g opacity={ramp(f, at(30, "S35:cars"), at(30, "S35:cars") + 10)}>
            <T x={520 + 1080 - 24} y={y0 + h / 2 + 11} anchor="end" size={28} color={OUT}>
              847,000 IN 2023
            </T>
          </g>
          <T x={520} y={y0 + 4 * gap + h + 50} anchor="start" size={20} color={DIM} opacity={ramp(f, 30, 42) * 0.8}>
            OTHER BARS ILLUSTRATIVE
          </T>
        </Svg>
        <TopTag from={top}>#1 U.S. PORT FOR CARS</TopTag>
      </Navy>
    </FadeIn>
  );
};

// =====================================================================
// 31: Dali side-on in open water (3D, day)
// =====================================================================

const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-40, 30, 500], target: [-20, 28, 0], fov: 36 }, { position: [-5, 28, 470], target: [10, 30, 0], fov: 36 }, shotLen(31), f);
  return (
    <FadeIn>
      <HarborScene mood="day" bridge={false} camera={cam}>
        <Dali position={[-30 + f * 0.4, 0, 0]} heading={0} lit={0} nav={0} />
      </HarborScene>
      <TopTag from={4}>DALI</TopTag>
    </FadeIn>
  );
};

// =====================================================================
// 32–33: Dali's numbers
// =====================================================================

/** Black data box: rows of key (small) and value (big, typed). */
const SpecBox: React.FC<{ x: number; y: number; w: number; rows: { k: string; v: string; at: number }[] }> = ({ x, y, w, rows }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, background: "rgba(0,0,0,0.78)", border: "2px solid rgba(255,255,255,0.3)", padding: "22px 34px" }}>
      {rows.map((r, i) => (
        <div key={i} style={{ opacity: ramp(f, r.at - 2, r.at + 6), borderTop: i ? "1px solid rgba(255,255,255,0.18)" : undefined, padding: "12px 0" }}>
          <div style={{ ...mono, fontSize: 24, letterSpacing: 4, color: DIM }}>{r.k}</div>
          <Typewriter text={r.v} from={r.at} perChar={1.4} style={{ fontSize: 48, color: colors.gold, letterSpacing: 3 }} />
        </div>
      ))}
    </div>
  );
};

const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const ship = ramp(f, 0, 16);
  const len = at(32, "S37:thousand");
  const dim = ramp(f, len - 4, len + 12);
  const x0 = 140;
  const x1 = 1060;
  const y = 620;
  return (
    <FadeIn n={8}>
      <Navy>
        <Svg>
          <line x1={80} y1={y} x2={1120} y2={y} stroke={INKC} strokeWidth={3} strokeDasharray="26 16" opacity={0.4} />
          <ShipSide x={(x0 + x1) / 2} y={y} len={x1 - x0} p={ship} />
          <T x={(x0 + x1) / 2} y={y + 64} size={30} color={colors.gold} opacity={ship}>
            DALI
          </T>
          <g opacity={dim}>
            <line x1={x0} y1={y + 110} x2={x0 + (x1 - x0) * dim} y2={y + 110} stroke={INKC} strokeWidth={3} />
            <line x1={x0} y1={y + 92} x2={x0} y2={y + 128} stroke={INKC} strokeWidth={3} />
            <line x1={x1} y1={y + 92} x2={x1} y2={y + 128} stroke={INKC} strokeWidth={3} opacity={dim > 0.95 ? 1 : 0} />
            <rect x={(x0 + x1) / 2 - 90} y={y + 88} width={180} height={44} fill="#0b1329" />
            <T x={(x0 + x1) / 2} y={y + 121} size={30}>
              ~980 FT
            </T>
          </g>
        </Svg>
        <SpecBox
          x={1180}
          y={230}
          w={640}
          rows={[
            { k: "BUILT", v: "2015", at: at(32, "S37:2015") },
            { k: "LENGTH", v: "~980 FT", at: len },
            { k: "CAPACITY", v: "~10,000 CONTAINERS", at: at(32, "S37:ten") },
          ]}
        />
      </Navy>
    </FadeIn>
  );
};

const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const c0 = at(33, "S38:fortyseven");
  const c1 = at(33, "S38:ones");
  const fill = ramp(f, c0, c1);
  const filled = fill * 47;
  const w0 = at(33, "S38:weighed");
  const w1 = at(33, "S38:tons") + 8;
  const wt = ramp(f, w0, w1);
  const cols = 20;
  const rows = 5;
  const cw = 40;
  const ch = 30;
  const gx = 6;
  const gy = 8;
  const X0 = 130;
  const Y0 = 390;
  const gaugeP = ramp(f, w0 - 14, w0);
  const GX = 1460;
  const GY = 620;
  const R = 230;
  const a = Math.PI * (1 - 0.8 * wt); // from left (pi) toward the right (0); full scale is not labeled
  return (
    <Navy>
      <Svg>
        <T x={X0} y={Y0 - 30} anchor="start" size={26} color={DIM}>
          DALI · ROOM FOR ~10,000 CONTAINERS
        </T>
        {Array.from({ length: cols * rows }, (_, i) => {
          const col = Math.floor(i / rows);
          const row = i % rows;
          const on = Math.max(0, Math.min(1, filled - i));
          return (
            <g key={i}>
              <rect x={X0 + col * (cw + gx)} y={Y0 + row * (ch + gy)} width={cw} height={ch} fill="none" stroke={INKC} strokeWidth={2} opacity={0.35} />
              {on > 0 ? <rect x={X0 + col * (cw + gx)} y={Y0 + row * (ch + gy)} width={cw} height={ch} fill={["#c94a2e", "#2f6fb0", colors.gold, "#3e8a5a", "#8a5ab0"][(i * 7) % 5]} opacity={on} stroke={OUT} strokeWidth={2} /> : null}
            </g>
          );
        })}
        <T x={X0} y={Y0 + rows * (ch + gy) + 26} anchor="start" size={20} color={DIM}>
          1 BOX = 100 CONTAINERS
        </T>
        <g opacity={ramp(f, c0 - 2, c0 + 6)}>
          <T x={X0} y={Y0 + rows * (ch + gy) + 130} anchor="start" size={84} color={colors.gold}>
            {Math.round(fill * 4700).toLocaleString("en-US")}
          </T>
          <T x={X0 + 300} y={Y0 + rows * (ch + gy) + 130} anchor="start" size={34}>
            CONTAINERS THAT NIGHT
          </T>
        </g>
        <g opacity={gaugeP}>
          <path d={`M ${GX - R} ${GY} A ${R} ${R} 0 0 1 ${GX + R} ${GY}`} fill="rgba(0,0,0,0.35)" stroke={INKC} strokeWidth={6} />
          {wt > 0.001 ? <path d={`M ${GX} ${GY} L ${GX - R} ${GY} A ${R} ${R} 0 0 1 ${GX + Math.cos(a) * R} ${GY - Math.sin(a) * R} Z`} fill={colors.gold} opacity={0.5} /> : null}
          {Array.from({ length: 11 }, (_, i) => {
            const b = Math.PI * (1 - i / 10);
            return <line key={i} x1={GX + Math.cos(b) * (R - (i % 5 ? 16 : 30))} y1={GY - Math.sin(b) * (R - (i % 5 ? 16 : 30))} x2={GX + Math.cos(b) * R} y2={GY - Math.sin(b) * R} stroke={INKC} strokeWidth={4} />;
          })}
          <line x1={GX} y1={GY} x2={GX + Math.cos(a) * (R - 40)} y2={GY - Math.sin(a) * (R - 40)} stroke={colors.redBright} strokeWidth={9} strokeLinecap="round" />
          <circle cx={GX} cy={GY} r={16} fill={OUT} stroke={INKC} strokeWidth={3} />
          <T x={GX} y={GY - R - 30} size={28} color={DIM}>
            WEIGHT
          </T>
          <T x={GX} y={GY + 80} size={60} color={colors.gold}>
            {`~${(Math.round(wt * 100) * 1000).toLocaleString("en-US")}`}
          </T>
          <T x={GX} y={GY + 124} size={30}>
            TONS
          </T>
        </g>
      </Svg>
    </Navy>
  );
};

// =====================================================================
// 34: back on the harbor map; a marker on the southwest pier
// =====================================================================

const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const hit = at(34, "S39:hit");
  const z = interpolate(f, [0, shotLen(34)], [1, 1.08], C);
  return (
    <FadeIn n={8}>
      <AbsoluteFill style={{ scale: String(z), transformOrigin: `${MAP.swPier[0]}px ${MAP.swPier[1]}px` }}>
        <HarborMap bridge={1} channel={1}>
          <MapPin at={MAP.swPier} text="SW PIER" p={ramp(f, hit - 4, hit + 8)} dx={190} dy={10} color={colors.redBright} />
          {f > hit ? <circle cx={MAP.swPier[0]} cy={MAP.swPier[1]} r={14 + ((f - hit) % 26) * 1.8} fill="none" stroke={colors.redBright} strokeWidth={3} opacity={1 - ((f - hit) % 26) / 26} /> : null}
        </HarborMap>
      </AbsoluteFill>
      <TopTag from={hit}>HIT ONCE BEFORE</TopTag>
    </FadeIn>
  );
};

// =====================================================================
// 35, 37, 38: the southwest pier from above: pier, fender, dolphins; the 1980 ship
// =====================================================================

const PIER = { x0: 705, x1: 815, y0: 265, y1: 495 };
const FEN = { x0: 665, x1: 855, y0: 225, y1: 535, hitY: 400 };
const CONTACT: [number, number] = [FEN.x1 + 7, FEN.hitY];
const START: [number, number] = [1300, 700];
const DIR = (() => {
  const dx = CONTACT[0] - START[0];
  const dy = CONTACT[1] - START[1];
  const l = Math.hypot(dx, dy);
  return [dx / l, dy / l] as [number, number];
})();
const DIR_DEG = (Math.atan2(DIR[1], DIR[0]) * 180) / Math.PI;
const SHIP80 = { len: 230, beam: 38 };

/** Fender outline; crush (0..1) dents the face the ship hits. */
const fenderPath = (crush: number) => {
  let d = `M ${FEN.x0} ${FEN.y0} L ${FEN.x1} ${FEN.y0}`;
  const n = 22;
  for (let i = 0; i <= n; i++) {
    const y = FEN.y0 + ((FEN.y1 - FEN.y0) * i) / n;
    const bump = Math.max(0, 1 - Math.abs(y - FEN.hitY) / 110);
    const zig = (i % 2 ? 1 : -1) * 8 * crush * Math.min(1, bump * 2);
    d += ` L ${FEN.x1 - crush * 34 * bump + zig} ${y}`;
  }
  d += ` L ${FEN.x0} ${FEN.y1} Z`;
  return d;
};
const FENDER_RECT = `M ${FEN.x0} ${FEN.y0} L ${FEN.x1} ${FEN.y0} L ${FEN.x1} ${FEN.y1} L ${FEN.x0} ${FEN.y1} Z`;

const PierPlan: React.FC<{ fender?: React.ReactNode; children?: React.ReactNode }> = ({ fender, children }) => (
  <Svg>
    {/* deck overhead */}
    <g opacity={0.3}>
      <rect x={-20} y={350} width={1960} height={100} fill="none" stroke={INKC} strokeWidth={3} strokeDasharray="18 14" />
      <T x={1700} y={338} anchor="end" size={20}>
        BRIDGE DECK ABOVE
      </T>
    </g>
    {/* dolphins */}
    {[
      [560, 170],
      [560, 630],
      [960, 170],
      [960, 630],
    ].map(([x, y]) => (
      <circle key={`${x}${y}`} cx={x} cy={y} r={34} fill="rgba(233,241,251,0.08)" stroke={INKC} strokeWidth={4} />
    ))}
    <T x={560} y={700} size={22} color={DIM}>
      DOLPHIN
    </T>
    {fender}
    <rect x={PIER.x0} y={PIER.y0} width={PIER.x1 - PIER.x0} height={PIER.y1 - PIER.y0} fill="#2a3550" stroke={INKC} strokeWidth={4} />
    <T x={(PIER.x0 + PIER.x1) / 2} y={PIER.y0 + 40} size={22}>
      SW
    </T>
    <T x={(PIER.x0 + PIER.x1) / 2} y={PIER.y0 + 66} size={22}>
      PIER
    </T>
    <T x={FEN.x0 - 20} y={FEN.y1 + 40} anchor="end" size={22} color={colors.gold}>
      FENDER
    </T>
    <T x={1500} y={260} size={24} color={DIM}>
      SHIP CHANNEL →
    </T>
    {children}
  </Svg>
);

const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const arrive = at(35, "S40:pier");
  const t = ramp(f, 4, arrive);
  const bow: [number, number] = [START[0] + (CONTACT[0] - START[0]) * t, START[1] + (CONTACT[1] - START[1]) * t];
  const yaw = Math.sin(f * 0.09) * 5 * (1 - t);
  const steer = at(35, "S40:steering");
  return (
    <FadeIn n={8}>
      <Navy>
        <PierPlan fender={<path d={fenderPath(0)} fill="rgba(212,162,58,0.16)" stroke={colors.gold} strokeWidth={10} strokeLinejoin="round" />}>
          <HullTop x={bow[0]} y={bow[1]} rot={DIR_DEG + yaw} len={SHIP80.len} beam={SHIP80.beam} stacks={6} p={ramp(f, 0, 8)} />
        </PierPlan>
        <DataTag text="1980" from={at(35, "S40:1980")} />
        <div style={{ position: "absolute", left: 1180, top: 760 }}>
          <Tag from={steer} size={36} color="#ff8a7a">
            STEERING LOST
          </Tag>
        </div>
      </Navy>
    </FadeIn>
  );
};

// 36: scale comparison, 1980 ship vs Dali (lengths to scale, weight about a tenth)
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const tenth = at(36, "S41:tenth");
  const dali = 1240;
  const x0 = 340;
  const nag = dali * (390 / 980);
  const wDali = ramp(f, tenth - 16, tenth + 6);
  return (
    <FadeIn n={8}>
      <Navy>
        <Svg>
          <ShipSide x={x0 + dali / 2} y={500} len={dali} p={ramp(f, 0, 12)} />
          <T x={x0 - 30} y={480} anchor="end" size={30} color={colors.gold}>
            DALI
          </T>
          <ShipSide x={x0 + nag / 2} y={680} len={nag} kind="mid" p={ramp(f, 4, 16)} color={INKC} />
          <T x={x0 - 30} y={660} anchor="end" size={30}>
            1980
          </T>
          <T x={x0 + nag + 30} y={666} anchor="start" size={24} color={DIM} opacity={ramp(f, 4, 16)}>
            BLUE NAGOYA · 390 FT
          </T>
          <g opacity={ramp(f, tenth - 20, tenth - 8)}>
            <T x={x0 - 30} y={805} anchor="end" size={24} color={DIM}>
              WEIGHT
            </T>
            <rect x={x0} y={750} width={dali * wDali} height={30} fill={colors.gold} />
            <rect x={x0} y={790} width={dali * 0.1 * wDali} height={30} fill={INKC} />
          </g>
        </Svg>
        <TopTag from={tenth}>~1/10 OF DALI</TopTag>
      </Navy>
    </FadeIn>
  );
};

const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const c0 = at(37, "S42:crushed");
  const crush = ramp(f, c0, c0 + 26);
  const bow: [number, number] = [CONTACT[0] + DIR[0] * 28 * crush, CONTACT[1] + DIR[1] * 28 * crush];
  const stop = at(37, "S42:stopped");
  return (
    <FadeIn n={8}>
      <Navy>
        <PierPlan fender={<path d={fenderPath(crush)} fill="rgba(212,162,58,0.16)" stroke={colors.gold} strokeWidth={10} strokeLinejoin="round" />}>
          <HullTop x={bow[0]} y={bow[1]} rot={DIR_DEG} len={SHIP80.len} beam={SHIP80.beam} stacks={6} />
        </PierPlan>
        {f >= stop - 2 ? <Mark kind="check" x={1100} y={640} s={1.2} p={ramp(f, stop, stop + 12)} /> : null}
        <div style={{ position: "absolute", left: 1170, top: 605 }}>
          <Tag from={stop} size={40} color={colors.ok}>
            THE FENDER DID ITS JOB
          </Tag>
        </div>
      </Navy>
    </FadeIn>
  );
};

const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const away = ramp(f, 2, 26);
  const reb = at(38, "S43:rebuilt");
  const ghost = ramp(f, 8, 22);
  const draw = ramp(f, reb, reb + 34);
  const bow: [number, number] = [CONTACT[0] + DIR[0] * 28 - DIR[0] * 160 * away, CONTACT[1] + DIR[1] * 28 - DIR[1] * 160 * away];
  return (
    <Navy>
      <PierPlan
        fender={
          <>
            <path d={fenderPath(1)} fill="rgba(212,162,58,0.16)" stroke={colors.gold} strokeWidth={10} strokeLinejoin="round" opacity={1 - ramp(f, reb - 8, reb + 6)} />
            <path d={FENDER_RECT} fill="none" stroke={INKC} strokeWidth={3} strokeDasharray="10 10" opacity={0.6 * ghost} />
            <Draw d={FENDER_RECT} p={draw} color={colors.gold} w={10} />
          </>
        }
      >
        <HullTop x={bow[0]} y={bow[1]} rot={DIR_DEG} len={SHIP80.len} beam={SHIP80.beam} stacks={6} p={1 - away} />
        <g opacity={ghost * (1 - draw)}>
          <T x={FEN.x0 + 95} y={FEN.y0 - 24} size={22} color={DIM}>
            ORIGINAL DESIGN
          </T>
        </g>
      </PierPlan>
      <Stamp text="REBUILT · SAME DESIGN" at={at(38, "S43:exactly")} x={1380} y={600} size={54} rot={-7} color={colors.redBright} />
    </Navy>
  );
};

// =====================================================================
// 39–40: Sunshine Skyway, Tampa Bay, 1980 (line drawing in rain; one span to a static dashed gap)
// =====================================================================

const SKY = { water: 740, low: 640, high: 430 };
/** Deck height of the Skyway drawing at screen x. */
const skyDeck = (x: number) => {
  if (x <= 520) return SKY.low;
  if (x <= 760) return SKY.low + ((SKY.high - SKY.low) * (x - 520)) / 240;
  if (x <= 1160) return SKY.high;
  if (x <= 1400) return SKY.high + ((SKY.low - SKY.high) * (x - 1160)) / 240;
  return SKY.low;
};
const SKY_PIERS = [120, 220, 320, 420, 520, 640, 760, 1160, 1280, 1400, 1500, 1600, 1700, 1800];
/** Deck + piers + main truss for x in [a, b]. */
const skySeg = (a: number, b: number) => {
  let d = "";
  for (let x = a; x < b; x += 20) d += `M ${x} ${skyDeck(x)} L ${Math.min(b, x + 20)} ${skyDeck(Math.min(b, x + 20))} `;
  for (const px of SKY_PIERS) if (px > a && px < b) d += `M ${px} ${skyDeck(px) + 4} L ${px} ${SKY.water} `;
  // cantilever truss over the main span (760..1160)
  const t0 = Math.max(a, 700);
  const t1 = Math.min(b, 1220);
  if (t1 > t0) {
    const top = (x: number) => SKY.high - 30 - 70 * Math.max(0, 1 - ((x - 960) / 260) ** 2);
    for (let x = t0; x < t1; x += 40) {
      const xb = Math.min(t1, x + 40);
      d += `M ${x} ${top(x)} L ${xb} ${top(xb)} M ${xb} ${skyDeck(xb)} L ${xb} ${top(xb)} `;
      d += (x / 40) % 2 ? `M ${x} ${top(x)} L ${xb} ${skyDeck(xb)} ` : `M ${x} ${skyDeck(x)} L ${xb} ${top(xb)} `;
    }
  }
  return d;
};
const GAP = [540, 700] as const;
const SKY_LEFT = skySeg(80, GAP[0]);
const SKY_GAP = skySeg(GAP[0], GAP[1]);
const SKY_RIGHT = skySeg(GAP[1], 1840);

const Rain: React.FC<{ g: number; p?: number }> = ({ g, p = 1 }) => (
  <Svg opacity={p}>
    {Array.from({ length: 90 }, (_, i) => {
      const x0 = (i * 211) % 1980;
      const sp = 26 + (i % 5) * 4;
      const y = ((g * sp + i * 137) % 1200) - 100;
      const x = x0 - (y * 0.25) % 1980;
      return <line key={i} x1={x} y1={y} x2={x - 12} y2={y + 46} stroke="#9fb2cc" strokeWidth={2} opacity={0.35} />;
    })}
  </Svg>
);

const FL = (() => {
  const pts = [project(-87.7, 31.1), project(-79.9, 31.1), project(-87.7, 24.4), project(-79.9, 24.4)];
  const xs = pts.map((q) => q[0]);
  const ys = pts.map((q) => q[1]);
  const minx = Math.min(...xs);
  const miny = Math.min(...ys);
  const s = Math.min(320 / (Math.max(...xs) - minx), 300 / (Math.max(...ys) - miny));
  return { minx, miny, s };
})();
const TAMPA = project(-82.65, 27.62);

/** Florida inset, top-right, with Tampa Bay marked. */
const FloridaInset: React.FC<{ p: number }> = ({ p }) => (
  <div style={{ position: "absolute", left: 1490, top: 180, width: 360, height: 340, opacity: p, background: "#0b1329", border: "2px solid rgba(233,241,251,0.5)", overflow: "hidden" }}>
    <svg width={360} height={340}>
      <g transform={`translate(${20 - FL.minx * FL.s} ${20 - FL.miny * FL.s}) scale(${FL.s})`}>
        <path d={US_PATH} fill="#16213f" stroke={INKC} strokeWidth={2} vectorEffect="non-scaling-stroke" />
        <circle cx={TAMPA[0]} cy={TAMPA[1]} r={10 / FL.s} fill={colors.gold} stroke={OUT} strokeWidth={2} vectorEffect="non-scaling-stroke" />
      </g>
      <text x={20} y={322} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={20} fill={INKC} letterSpacing={2}>
        TAMPA BAY, FLORIDA
      </text>
    </svg>
  </div>
);

const Skyway: React.FC<{ gap: number; color?: string }> = ({ gap, color = "#b9c4d6" }) => (
  <Svg>
    <line x1={0} y1={SKY.water} x2={1920} y2={SKY.water} stroke={color} strokeWidth={3} strokeDasharray="30 18" opacity={0.5} />
    <path d={SKY_LEFT + SKY_RIGHT} fill="none" stroke={color} strokeWidth={4} strokeLinecap="round" />
    <path d={SKY_GAP} fill="none" stroke={color} strokeWidth={4} strokeLinecap="round" opacity={1 - gap} />
    <path d={SKY_GAP} fill="none" stroke={color} strokeWidth={3} strokeDasharray="10 10" opacity={0.45 * gap} />
  </Svg>
);

const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(39).from;
  const fr = at(39, "S44:freighter");
  return (
    <FadeIn>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #1a2238 0%, #070a14 80%)" }}>
        <Skyway gap={0} />
        <Svg>
          <g opacity={ramp(f, fr - 4, fr + 10)} transform={`translate(${interpolate(ramp(f, fr - 4, at(39, "S44:hit")), [0, 1], [-60, 0])} 0)`}>
            <ShipSide x={590} y={SKY.water} len={260} kind="mid" color={colors.gold} />
          </g>
        </Svg>
        <Rain g={g} />
        <FloridaInset p={ramp(f, at(39, "S44:florida") - 4, at(39, "S44:florida") + 10)} />
        <TopTag from={at(39, "S44:florida")}>1980 · SUNSHINE SKYWAY, FLORIDA</TopTag>
      </AbsoluteFill>
    </FadeIn>
  );
};

const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(40).from;
  const fell = at(40, "S45:fell");
  const died = at(40, "S45:thirtyfive");
  const p = useEnter(died, 200, 20);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #1a2238 0%, #070a14 80%)" }}>
      <Skyway gap={ramp(f, fell, fell + 14)} />
      <Svg>
        <ShipSide x={590} y={SKY.water} len={260} kind="mid" color={colors.gold} p={1 - 0.6 * ramp(f, fell, fell + 14)} />
      </Svg>
      <Rain g={g} p={1 - 0.4 * ramp(f, died - 10, died + 10)} />
      <div style={{ position: "absolute", left: 0, top: 120, width: 1920, textAlign: "center", opacity: p, fontFamily: fonts.serif, fontWeight: 700, fontSize: 120, letterSpacing: 6, color: "#a9b0bd" }}>35 DIED</div>
    </AbsoluteFill>
  );
};

// =====================================================================
// 41: the national bridge design guide gets a new tab
// =====================================================================

const Binder: React.FC<{ newTab: number }> = ({ newTab }) => {
  const tabs = ["LOADS", "STEEL", "CONCRETE", "FOUNDATIONS"];
  return (
    <div style={{ position: "absolute", left: 960, top: 500, translate: "-50% -50%", width: 860, height: 600 }}>
      {/* page block (thickness) */}
      <div style={{ position: "absolute", left: 30, top: 18, width: 820, height: 590, background: "#e9e2cc", border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)" }} />
      {/* tabs */}
      {tabs.map((t, i) => (
        <div key={t} style={{ position: "absolute", left: 790, top: 60 + i * 90, width: 210, height: 64, background: ["#c9a227", "#5a86b0", "#8aa36a", "#b0705a"][i], border: `2px solid ${OUT}`, display: "flex", alignItems: "center", justifyContent: "flex-end", paddingRight: 14, ...mono, fontSize: 20, letterSpacing: 2, color: OUT }}>
          {t}
        </div>
      ))}
      <div style={{ position: "absolute", left: 790 + 240 * (1 - newTab), top: 60 + 4 * 90 + 20, width: 380, height: 76, opacity: Math.min(1, newTab * 2), background: colors.redBright, border: `3px solid ${OUT}`, display: "flex", alignItems: "center", justifyContent: "flex-end", paddingRight: 16, ...mono, fontSize: 26, letterSpacing: 2, color: colors.white, boxShadow: "6px 7px 0 rgba(0,0,0,0.4)" }}>
        VESSEL COLLISION
      </div>
      {/* cover */}
      <div style={{ position: "absolute", left: 0, top: 0, width: 820, height: 590, background: "#1d2b52", border: `3px solid ${OUT}`, boxShadow: "inset 70px 0 0 #16213f" }}>
        <div style={{ position: "absolute", left: 140, top: 150, right: 60, borderTop: `3px solid ${colors.gold}`, borderBottom: `3px solid ${colors.gold}`, padding: "26px 0", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: colors.gold, lineHeight: 1.05 }}>Bridge Design Guide</div>
          <div style={{ ...mono, fontSize: 24, letterSpacing: 5, color: colors.white, marginTop: 14, opacity: 0.85 }}>NATIONAL SPECIFICATIONS</div>
        </div>
      </div>
    </div>
  );
};

const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(2, 200, 16);
  const tab = ramp(f, at(41, "S46:rules") - 4, at(41, "S46:rules") + 14);
  return (
    <FadeIn n={8}>
      <Navy>
        <AbsoluteFill style={{ opacity: p, translate: `0px ${(1 - p) * 30}px`, scale: "0.92" }}>
          <Binder newTab={tab} />
        </AbsoluteFill>
        <TopTag from={at(41, "S46:added")}>NEW RULES: SHIP COLLISIONS</TopTag>
      </Navy>
    </FadeIn>
  );
};

// =====================================================================
// 42–43: 1991: new bridges get a shield; old bridges are grandfathered
// =====================================================================

const SHIELD = "M 0 -70 L 56 -48 L 56 6 C 56 46 26 70 0 82 C -26 70 -56 46 -56 6 L -56 -48 Z";

const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const icon = ramp(f, at(42, "S47:new") - 6, at(42, "S47:new") + 10);
  const sh = ramp(f, at(42, "S47:survive") - 4, at(42, "S47:survive") + 16);
  return (
    <FadeIn n={8}>
      <Navy>
        <Svg>
          <g transform={`translate(0 ${(1 - icon) * 20})`}>
            <MiniBridge cx={900} y={520} w={900} p={icon} />
            <T x={900} y={790} size={28} color={DIM} opacity={icon}>
              NEW BRIDGE
            </T>
          </g>
          <g transform={`translate(1460 520) scale(${1.6 + 0.2 * (1 - sh)})`}>
            <path d={SHIELD} fill={colors.gold} opacity={0.22 * sh} />
            <Draw d={SHIELD} p={sh} color={colors.gold} w={6} />
            <path d="M -24 4 L -6 22 L 28 -16" fill="none" stroke={colors.ok} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, at(42, "S47:survive") + 8, at(42, "S47:survive") + 20)} />
          </g>
          <T x={1460} y={700} size={26} color={colors.gold} opacity={sh}>
            DESIGNED FOR SHIP IMPACT
          </T>
        </Svg>
        <DataTag text="1991" from={at(42, "S47:1991")} />
        <TopTag from={at(42, "S47:new")} size={44}>
          FROM 1991: NEW BRIDGES DESIGNED FOR IT
        </TopTag>
      </Navy>
    </FadeIn>
  );
};

const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const beat = beatAt(43, 0);
  const move = ramp(f, beat - 8, beat + 12);
  return (
    <Navy>
      <AbsoluteFill style={{ translate: `${-430 * move}px ${30 * move}px`, scale: String(1 - 0.2 * move) }}>
        <Svg>
          <MiniBridge cx={960} y={500} w={900} color="#9aa6bd" />
          <T x={960} y={770} size={28} color={DIM}>
            BUILT BEFORE 1991
          </T>
        </Svg>
        <Stamp text="GRANDFATHERED" at={at(43, "S48:grandfathered")} x={960} y={470} size={84} rot={-8} color={colors.redBright} />
      </AbsoluteFill>
      {f >= beat - 6 ? (
        <AbsoluteFill style={{ opacity: ramp(f, beat - 4, beat + 10) }}>
          <Checklist
            title="Re-check old bridges"
            x={1360}
            y={460}
            w={820}
            size={34}
            rows={[
              { text: "SHIPS USING THE CHANNEL", at: 99999, mark: "none" },
              { text: "SHIP SIZES TODAY", at: 99999, mark: "none" },
              { text: "PIER PROTECTION", at: 99999, mark: "none" },
            ]}
          />
        </AbsoluteFill>
      ) : null}
      {f >= beat ? <TopTag from={beat + 4}>NO RE-CHECK REQUIRED</TopTag> : null}
    </Navy>
  );
};

// =====================================================================
// 44: guide page: VULNERABILITY ASSESSMENT
// =====================================================================

const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(2, 200, 16);
  const head = at(44, "S50:vulnerability");
  const lines = [0.92, 0.86, 0.95, 0.6, 0.9, 0.78, 0.88, 0.5];
  return (
    <FadeIn n={8}>
      <Navy>
        <div style={{ position: "absolute", left: 960, top: 480, width: 1120, height: 640, translate: `-50% ${-50 + (1 - p) * 4}%`, rotate: "-0.8deg", opacity: p, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "36px 60px" }}>
          <div style={{ ...mono, fontSize: 22, letterSpacing: 4, color: "#5a4a30", borderBottom: "2px solid rgba(26,26,26,0.4)", paddingBottom: 10 }}>BRIDGE DESIGN GUIDE · VESSEL COLLISION</div>
          <div style={{ marginTop: 30, minHeight: 70 }}>
            <Typewriter text="VULNERABILITY ASSESSMENT" from={head} perChar={1.2} style={{ fontSize: 56, color: colors.ink, letterSpacing: 3 }} />
          </div>
          <div style={{ height: 6, width: `${ramp(f, head + 24, head + 40) * 100}%`, background: colors.redBright, marginTop: 4, borderRadius: 3 }} />
          <div style={{ marginTop: 34 }}>
            {lines.map((w, i) => (
              <div key={i} style={{ height: 14, width: `${w * 100}%`, background: "rgba(26,26,26,0.22)", marginBottom: 22, borderRadius: 3 }} />
            ))}
          </div>
          <div style={{ position: "absolute", right: 60, bottom: 60, opacity: ramp(f, at(44, "S50:simple"), at(44, "S50:simple") + 10), rotate: "4deg", ...mono, fontSize: 24, letterSpacing: 2, color: "#1d3a8a", border: "2px solid #1d3a8a", padding: "4px 12px" }}>A SIMPLE EXERCISE</div>
        </div>
      </Navy>
    </FadeIn>
  );
};

// =====================================================================
// 45: channel diagram: ship tracks under the bridge; SHIPS × CHANCE → RISK
// =====================================================================

const TRACKS = [-120, -60, 0, 50, 110, 150].map((x, i) => ({ x: tx(x), drift: [10, -14, 6, -8, 12, -6][i] }));

const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const ships = at(45, "S51:ships");
  const chance = at(45, "S51:chance");
  const down = at(45, "S51:down");
  const risk = at(45, "S51:bridge");
  const red = ramp(f, chance, chance + 22);
  const part = (from: number) => ({ opacity: ramp(f, from - 2, from + 8), display: "inline-block" });
  return (
    <FadeIn n={8}>
      <TopDown swPier={red > 0.5 ? 1 : 0}>
        {TRACKS.map((t, i) => {
          const d = `M ${t.x + t.drift} 1040 C ${t.x + t.drift} 820 ${t.x - t.drift} 640 ${t.x} 470 S ${t.x + t.drift} 300 ${t.x} 210`;
          const p = ramp(f, ships + i * 5, ships + i * 5 + 30);
          return <Draw key={i} d={d} p={p} color={INKC} w={3} opacity={0.55} />;
        })}
        {TRACKS.map((t, i) => {
          const u = ((f - ships - i * 5) / 90 + i * 0.17) % 1;
          if (f < ships + i * 5 + 10) return null;
          const y = 1000 - u * 780;
          return <path key={`s${i}`} d={`M ${t.x} ${y - 22} L ${t.x + 10} ${y + 12} L ${t.x - 10} ${y + 12} Z`} fill={colors.gold} opacity={0.9} />;
        })}
        <Draw d={`M ${tx(-90)} 1040 C ${tx(-100)} 820 ${tx(-160)} 660 ${tx(-183) + 18} 545`} p={red} color={colors.redBright} w={5} dash="14 10" />
        <circle cx={tx(-183)} cy={540} r={34 * red} fill="none" stroke={colors.redBright} strokeWidth={5} opacity={red} />
      </TopDown>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
        <div style={{ ...mono, fontSize: 52, letterSpacing: 4, color: colors.white, background: "rgba(0,0,0,0.78)", border: "1px solid rgba(255,255,255,0.25)", padding: "10px 32px", whiteSpace: "nowrap", opacity: ramp(f, ships - 2, ships + 8) }}>
          <span style={part(ships)}>SHIPS</span>
          <span style={{ ...part(chance), color: colors.gold }}>&nbsp;× CHANCE</span>
          <span style={{ ...part(Math.min(down, risk + 4)), color: "#ff8a7a" }}>&nbsp;→ RISK</span>
        </div>
      </div>
    </FadeIn>
  );
};

// =====================================================================
// 46: the assessment form for the Key Bridge, empty; NOT PERFORMED
// =====================================================================

const Shot46: React.FC = () => {
  const p = useEnter(2, 200, 16);
  const never = at(46, "S52:never");
  return (
    <FadeIn n={6}>
      <Navy>
        <PostMortem
          title="VULNERABILITY ASSESSMENT"
          p={p}
          y={540}
          w={1240}
          size={36}
          fields={[{ label: "BRIDGE", value: "FRANCIS SCOTT KEY" }, { label: "SHIP TRAFFIC" }, { label: "CHANCE OF COLLAPSE" }, { label: "RISK vs. ACCEPTABLE" }]}
        />
        <Stamp text="NOT PERFORMED" at={never} x={1210} y={650} size={84} rot={-9} color={colors.redBright} />
        <TopTag from={never + 6}>NEVER DONE</TopTag>
      </Navy>
    </FadeIn>
  );
};

// =====================================================================
// 47: risk bars: acceptable vs the Key Bridge (~30×, runs off the card)
// =====================================================================

const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const U = 40;
  const base = 790;
  const acc = ramp(f, 6, 26);
  const g0 = at(47, "S53:risk");
  const g1 = at(47, "S53:times") + 14;
  const kb = ramp(f, g0, g1);
  const hKB = 30 * U * kb;
  const thirty = at(47, "S53:thirty");
  const accept = at(47, "S53:acceptable");
  return (
    <FadeIn n={8}>
      <Navy>
        <Svg>
          {/* the card */}
          <rect x={300} y={170} width={1320} height={720 - 50} fill="rgba(11,19,41,0.6)" stroke={INKC} strokeWidth={3} opacity={0.5} />
          <line x1={360} y1={base} x2={1560} y2={base} stroke={INKC} strokeWidth={4} />
          {/* acceptable level */}
          <line x1={360} y1={base - U} x2={1560} y2={base - U} stroke={colors.ok} strokeWidth={3} strokeDasharray="14 10" opacity={acc} />
          <rect x={440} y={base - U * acc} width={200} height={U * acc} fill={colors.ok} />
          <T x={540} y={base + 44} size={28} opacity={acc}>
            ACCEPTABLE
          </T>
          {/* Key Bridge */}
          <rect x={780} y={base - hKB} width={200} height={hKB} fill={colors.redBright} />
          <T x={880} y={base + 44} size={28} opacity={ramp(f, g0 - 6, g0 + 4)}>
            KEY BRIDGE
          </T>
          <g opacity={ramp(f, g0 + 6, g0 + 16)}>
            <line x1={760} y1={base - 10 * U} x2={1000} y2={base - 10 * U} stroke={INKC} strokeWidth={3} opacity={kb > 1 / 3 ? 0.8 : 0} />
            <T x={1014} y={base - 10 * U + 10} anchor="start" size={24} opacity={kb > 1 / 3 ? 0.8 : 0}>
              10×
            </T>
            <line x1={760} y1={base - 20 * U} x2={1000} y2={base - 20 * U} stroke={INKC} strokeWidth={3} opacity={kb > 2 / 3 ? 0.8 : 0} />
            <T x={1014} y={base - 20 * U + 30} anchor="start" size={24} opacity={kb > 2 / 3 && base - 20 * U > 0 ? 0.8 : 0}>
              20×
            </T>
          </g>
        </Svg>
        <div style={{ position: "absolute", left: 1110, top: 300, opacity: ramp(f, thirty - 2, thirty + 10) }}>
          <div style={{ ...mono, fontSize: 150, color: "#ff8a7a", lineHeight: 1 }}>~30×</div>
          <div style={{ ...mono, fontSize: 36, letterSpacing: 4, color: colors.white, marginTop: 14, opacity: ramp(f, accept - 6, accept + 6) }}>THE ACCEPTABLE RISK</div>
        </div>
      </Navy>
    </FadeIn>
  );
};

// =====================================================================
// 48: post-mortem: contributing factor 1 fills in
// =====================================================================

const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(0, 200, 14);
  const fill = ramp(f, at(48, "S54:first"), at(48, "S54:half") + 10);
  return (
    <FadeIn n={6}>
      <Navy>
        <PostMortem
          p={p}
          y={560}
          size={38}
          fields={[
            { label: "PROJECT", value: "KEY BRIDGE" },
            { label: "ROOT CAUSE" },
            { label: "CONTRIBUTING FACTOR 1", value: "THE BRIDGE", p: fill, color: colors.redBright },
            { label: "CONTRIBUTING FACTOR 2" },
          ]}
        />
        <TopTag from={at(48, "S54:half")}>HALF ONE: THE BRIDGE</TopTag>
      </Navy>
    </FadeIn>
  );
};

// =====================================================================
// 49: split card: 1977 ship vs 2024 ship under the same arch
// =====================================================================

const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const left = ramp(f, at(49, "S55:designed") - 6, at(49, "S55:designed") + 8);
  const right = ramp(f, at(49, "S55:standing") - 6, at(49, "S55:standing") + 8);
  const nobody = at(49, "S55:nobody");
  const half = (cx: number, year: string, title: string, len: number, kind: "1970s" | "dali", p: number, color: string) => (
    <g opacity={p}>
      <T x={cx} y={190} size={60} color={color}>
        {year}
      </T>
      <T x={cx} y={250} size={32}>
        {title}
      </T>
      <MiniBridge cx={cx} y={450} w={800} color="#9aa6bd" water={false} />
      <line x1={cx - 440} y1={626} x2={cx + 440} y2={626} stroke={INKC} strokeWidth={3} strokeDasharray="22 14" opacity={0.5} />
      <ShipSide x={cx} y={626} len={len} kind={kind} color={color} />
    </g>
  );
  return (
    <FadeIn n={8}>
      <Navy>
        <Svg>
          {half(480, "1977", "DESIGNED FOR ONE WORLD", 240, "1970s", left, INKC)}
          {half(1440, "2024", "STANDING IN ANOTHER", 560, "dali", right, colors.gold)}
          <line x1={960} y1={130} x2={960} y2={700} stroke={INKC} strokeWidth={2} opacity={0.35} />
        </Svg>
        <div style={{ position: "absolute", left: 960, top: 770, translate: "-50% -50%", opacity: ramp(f, nobody - 2, nobody + 10), display: "flex", alignItems: "center", gap: 22, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "8px 10px 0 rgba(0,0,0,0.4)", padding: "10px 26px", ...mono, fontSize: 32, letterSpacing: 3, color: colors.ink }}>
          <div style={{ width: 40, height: 40, border: `4px solid ${OUT}`, background: "#f4efe0" }} />
          RE-RUN THE NUMBERS
        </div>
      </Navy>
    </FadeIn>
  );
};

// =====================================================================
// 50: like and subscribe (music only; remind.mp3 is placed by KeyBridgeVideo)
// =====================================================================

const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(50).from - REMIND_FROM;
  const d = shotLen(50);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: interpolate(f, [d - 10, d], [1, 0], C) }}>
        <LikeSubscribe g={g} clicks={remindClicks()} title="LIKING THIS VIDEO?" />
      </AbsoluteFill>
    </Navy>
  );
};

/** Shots for this chapter group, by storyboard number. */
export const CHB: Record<number, React.FC> = {
  27: Shot27,
  28: Shot28,
  29: Shot29,
  30: Shot30,
  31: Shot31,
  32: Shot32,
  33: Shot33,
  34: Shot34,
  35: Shot35,
  36: Shot36,
  37: Shot37,
  38: Shot38,
  39: Shot39,
  40: Shot40,
  41: Shot41,
  42: Shot42,
  43: Shot43,
  44: Shot44,
  45: Shot45,
  46: Shot46,
  47: Shot47,
  48: Shot48,
  49: Shot49,
  50: Shot50,
};
