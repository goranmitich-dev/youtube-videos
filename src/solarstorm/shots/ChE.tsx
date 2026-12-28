import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { CalStrip, Cap, Cover, EarthDisk, GeoMap, GIC, INK, mono, Navy, OK, OUT, PCard, Pin, proj, QDoc, REAL, RealBg, RealFrame, RealTag, RED, SatIcon, ScenarioClock, SCN, serif, Svg, T, TagAt, US_REGIONS, USMap, usXY, XfmrIcon } from "./kit";
import type { MapView } from "./kit";

/*
 * Part E: shots 92–113. "How bad would it get?" (92–108: the range bar, the two studies, May 2024, the hazard map,
 * our pick) and "The storm that missed, 2012" (109–113: the orbit seen from above, the quote, the dial).
 * Looks: 92 and 104–108 are SCENARIO (clock; 104–108 also carry the OUR PICK tag). 99 and 109–112 are REAL.
 * The study shots (93–98, 100–103) and the dial (113) are neither.
 */

const MONO = "IBM Plex Mono";
const SERIF = "EB Garamond";
const AMBER = colors.amber;
const lin = (f: number, a: number, b: number) => Math.min(1, Math.max(0, (f - a) / (b - a)));

/** Inline text that opens up (for a tag whose second half is said later). */
const Rev: React.FC<{ p: number; w?: number; children: React.ReactNode }> = ({ p, w = 1000, children }) => (
  <span style={{ display: "inline-block", maxWidth: p * w, opacity: p, overflow: "hidden", verticalAlign: "bottom", whiteSpace: "pre" }}>{children}</span>
);

/** The scenario's own damage is our pick, and says so (top right, with the clock at top left). */
const PickTag: React.FC<{ a?: number }> = ({ a = -20 }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 10);
  return (
    <div style={{ position: "absolute", right: 70, top: 60, opacity: p, translate: `${(1 - p) * 30}px 0px`, display: "flex", flexDirection: "column", alignItems: "flex-end" }}>
      <div style={{ ...mono, fontSize: 26, letterSpacing: 6, color: "#06101f", background: SCN, padding: "4px 16px 3px" }}>SCENARIO</div>
      <div style={{ ...mono, fontSize: 30, letterSpacing: 3, color: "#ffffff", background: "rgba(3,8,20,0.86)", border: `3px solid ${SCN}`, padding: "8px 20px 9px", whiteSpace: "nowrap" }}>OUR PICK: THE MIDDLE</div>
    </div>
  );
};

/** Two scenario clocks cross-fading (the time string changes inside a shot). */
const ClockX: React.FC<{ a: { time: string; tplus?: string; note?: string }; b: { time: string; tplus?: string; note?: string }; k: number }> = ({ a, b, k }) => (
  <>
    {k < 0.999 ? (
      <AbsoluteFill style={{ opacity: 1 - Math.min(1, k * 2) }}>
        <ScenarioClock {...a} a={-20} />
      </AbsoluteFill>
    ) : null}
    {k > 0.001 ? (
      <AbsoluteFill style={{ opacity: Math.max(0, k * 2 - 1) }}>
        <ScenarioClock {...b} a={-20} />
      </AbsoluteFill>
    ) : null}
  </>
);
const T_COLLAPSE = { time: "4:31 a.m.", tplus: "T+18:27", note: "VOLTAGE COLLAPSE" };
const T_DAYS = { time: "T+2 DAYS" };
const T_MONTHS = { time: "T+MONTHS" };

// =====================================================================
// The range bar: A BAD WEEK … A BAD DECADE
// =====================================================================

const BAR = { x0: 240, x1: 1680, y: 400, h: 44 };
const bx = (u: number) => BAR.x0 + (BAR.x1 - BAR.x0) * u;
/** Positions along the bar (log time, one week = 0, ten years = 1). NERC: hours or days. Lloyd's: 16 days to 1–2 years. */
const U = { nerc: 0.04, lloyd: 0.72, l0: 0.13, l1: 0.74, pick: 0.5, month: 0.23, year: 0.63 };

const BarPin: React.FC<{ u: number; p: number; color: string; label?: string; labelP?: number; q?: number }> = ({ u, p, color, label, labelP = 0, q = 0 }) => {
  const x = bx(u);
  const y = BAR.y - 6;
  if (p < 0.005) return null;
  return (
    <g opacity={Math.min(1, p * 1.6)} transform={`translate(0 ${(1 - p) * -80})`}>
      <path d={`M ${x} ${y} L ${x - 15} ${y - 34} A 18 18 0 1 1 ${x + 15} ${y - 34} Z`} fill={color} stroke={OUT} strokeWidth={4} strokeLinejoin="round" />
      <circle cx={x} cy={y - 41} r={6.5} fill={OUT} />
      {q > 0.01 ? (
        <text x={x} y={y - 76} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={44} fill={INK} opacity={q * 0.85}>
          ?
        </text>
      ) : null}
      {label && labelP > 0.01 ? (
        <text x={x} y={y - 78} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={34} fill={INK} letterSpacing={3} opacity={labelP}>
          {label}
        </text>
      ) : null}
    </g>
  );
};

type BarP = { f: number; p?: number; nerc?: number; nercLabel?: number; lloyd?: number; lloydLabel?: number; q?: number; span?: number; spanDim?: number; longEnd?: number; xf?: number; pick?: number; pickLabel?: number };
const RangeBar: React.FC<BarP> = ({ f, p = 1, nerc = 0, nercLabel = 0, lloyd = 0, lloydLabel = 0, q = 0, span = 0, spanDim = 0, longEnd = 0, xf = 0, pick = 0, pickLabel = 0 }) => {
  const w = BAR.x1 - BAR.x0;
  const sh = BAR.x0 - 200 + ((f * 5) % (w + 400));
  const px = bx(U.pick);
  const py = BAR.y - 6;
  return (
    <Svg opacity={p}>
      <defs>
        <linearGradient id="e-bar" x1="0" x2="1" y1="0" y2="0">
          <stop offset="0" stopColor={OK} />
          <stop offset="0.5" stopColor={AMBER} />
          <stop offset="1" stopColor={RED} />
        </linearGradient>
        <clipPath id="e-barclip">
          <rect x={BAR.x0} y={BAR.y} width={w} height={BAR.h} rx={8} />
        </clipPath>
      </defs>
      <rect x={BAR.x0} y={BAR.y} width={w} height={BAR.h} rx={8} fill="url(#e-bar)" opacity={0.9} />
      <g clipPath="url(#e-barclip)">
        <rect x={sh} y={BAR.y} width={160} height={BAR.h} fill="#fff" opacity={0.16} transform={`skewX(-20)`} style={{ transformOrigin: `${sh}px ${BAR.y}px` }} />
      </g>
      <rect x={BAR.x0} y={BAR.y} width={w} height={BAR.h} rx={8} fill="none" stroke={INK} strokeWidth={4} />
      {[U.month, U.year].map((u, i) => (
        <g key={i}>
          <line x1={bx(u)} x2={bx(u)} y1={BAR.y + BAR.h} y2={BAR.y + BAR.h + 14} stroke={INK} strokeWidth={4} opacity={0.6} />
          <text x={bx(u)} y={BAR.y + BAR.h + 46} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={24} fill={INK} opacity={0.6} letterSpacing={3}>
            {i ? "1 YEAR" : "1 MONTH"}
          </text>
        </g>
      ))}
      <text x={BAR.x0} y={BAR.y + BAR.h + 50} fontFamily={MONO} fontWeight={600} fontSize={34} fill={OK} letterSpacing={4}>
        A BAD WEEK
      </text>
      <text x={BAR.x1} y={BAR.y + BAR.h + 50} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={34} fill="#ff8a7a" letterSpacing={4}>
        A BAD DECADE
      </text>
      {/* Lloyd's range */}
      {span > 0.01 ? (
        <g opacity={1 - 0.55 * spanDim}>
          <rect x={bx(U.l0)} y={BAR.y - 9} width={(bx(U.l1) - bx(U.l0)) * span} height={BAR.h + 18} rx={6} fill="rgba(255,255,255,0.16)" stroke="#fff" strokeWidth={5} />
        </g>
      ) : null}
      {longEnd > 0.01 ? <rect x={bx(U.year)} y={BAR.y - 9} width={bx(U.l1) - bx(U.year)} height={BAR.h + 18} rx={6} fill={`rgba(226,72,59,${0.3 + 0.15 * Math.sin(f / 5)})`} stroke={RED} strokeWidth={7} opacity={longEnd} /> : null}
      {xf > 0.01 ? (
        <g opacity={xf}>
          <path d={`M 1476 322 Q 1400 330 ${bx(0.7) + 22} ${BAR.y - 16}`} fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" strokeDasharray="2 12" />
          <XfmrIcon x={1556} y={300 + (1 - xf) * -24} s={1.05} />
        </g>
      ) : null}
      <BarPin u={U.nerc} p={nerc} color={OK} label="NERC, 2012" labelP={nercLabel} q={q * (1 - nercLabel)} />
      <BarPin u={U.lloyd} p={lloyd} color="#ff8a7a" label="LLOYD'S, 2013" labelP={lloydLabel} q={q * (1 - lloydLabel)} />
      {/* our pick: drawn by hand */}
      {pick > 0.01 ? (
        <g>
          <path d={`M ${px} ${py} C ${px - 6} ${py - 14} ${px - 22} ${py - 30} ${px - 21} ${py - 50} C ${px - 20} ${py - 76} ${px + 22} ${py - 78} ${px + 22} ${py - 50} C ${px + 22} ${py - 32} ${px + 8} ${py - 16} ${px + 1} ${py + 1}`} fill={pick > 0.95 ? SCN : "none"} stroke={pick > 0.95 ? OUT : SCN} strokeWidth={pick > 0.95 ? 4 : 6} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.min(1, pick / 0.95)} />
          {pick > 0.95 ? <circle cx={px} cy={py - 50} r={7} fill={OUT} /> : null}
          <path d={`M ${px - 96} ${py - 96} q 96 14 192 -2`} fill="none" stroke={SCN} strokeWidth={5} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - pickLabel} />
          <text x={px} y={py - 108} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={40} fill="#fff" letterSpacing={4} opacity={pickLabel}>
            OUR PICK
          </text>
        </g>
      ) : null}
    </Svg>
  );
};

/** Lloyd's numbers, right-aligned under the bar's long end. */
const LloydNums: React.FC<{ a?: number; b?: number; c?: number; d?: number; dim?: number }> = ({ a = 0, b = 0, c = 0, d = 0, dim = 0 }) => (
  <Svg opacity={1 - 0.55 * dim}>
    <g fontFamily={MONO} fontWeight={600} textAnchor="end" letterSpacing={3}>
      <text x={BAR.x1} y={578 + (1 - a) * 14} fontSize={52} fill={INK} opacity={a}>
        20–40 MILLION PEOPLE
      </text>
      <text x={BAR.x1} y={616} fontSize={26} fill={INK} opacity={b * 0.7}>
        WITHOUT POWER
      </text>
      <text x={BAR.x1} y={680 + (1 - c) * 14} fontSize={52} fill={INK} opacity={c}>
        16 DAYS TO 1–2 YEARS
      </text>
      <text x={BAR.x1} y={746 + (1 - d) * 14} fontSize={52} fill={GIC} opacity={d}>
        $0.6–2.6 TRILLION
      </text>
    </g>
  </Svg>
);

/** A report cover (plain type), placed by its center and scaled. */
const SLOT = { lloyd: [318, 170] as const, nerc: [498, 170] as const, s: 0.34 };
const Rep: React.FC<{ which: "lloyd" | "nerc"; x: number; y: number; s?: number; p?: number }> = ({ which, x, y, s = 1, p = 1 }) => (
  <div style={{ position: "absolute", left: 0, top: 0, transformOrigin: "0 0", transform: `translate(${x}px, ${y}px) scale(${s})` }}>
    {which === "lloyd" ? (
      <Cover x={0} y={0} w={460} h={580} rot={-2} p={p} top="LLOYD'S · REPORT" title={"Solar Storm Risk\nto the North\nAmerican\nElectric Grid"} year="2013" color="#2b3d5c" />
    ) : (
      <Cover x={0} y={0} w={460} h={580} rot={1.5} p={p} top="NERC · INTERIM REPORT" title={"Effects of\nGeomagnetic\nDisturbances on the\nBulk Power System"} year="2012" color="#35473a" />
    )}
  </div>
);

// =====================================================================
// Maps: city lights, dark regions, patches
// =====================================================================

const US_CITIES: [number, number][] = [
  [-74, 40.7], [-71.06, 42.36], [-75.16, 39.95], [-77.04, 38.9], [-76.6, 39.3], [-80, 40.44], [-78.88, 42.89], [-73.76, 42.65], [-70.26, 43.66], [-72.68, 41.76],
  [-81.69, 41.5], [-83.05, 42.33], [-83, 39.96], [-84.51, 39.1], [-86.16, 39.77], [-87.63, 41.88], [-87.91, 43.04], [-93.27, 44.98], [-89.4, 43.07], [-93.6, 41.59],
  [-95.94, 41.26], [-96.79, 46.88], [-92.1, 46.79], [-90.2, 38.63], [-94.58, 39.1], [-86.78, 36.16], [-84.39, 33.75], [-80.84, 35.23], [-78.64, 35.78], [-77.44, 37.54],
  [-81.66, 30.33], [-80.19, 25.76], [-82.46, 27.95], [-90.07, 29.95], [-95.37, 29.76], [-96.8, 32.78], [-98.49, 29.42], [-97.52, 35.47], [-104.99, 39.74], [-106.65, 35.08],
  [-112.07, 33.45], [-111.89, 40.76], [-115.14, 36.17], [-118.24, 34.05], [-117.16, 32.72], [-122.42, 37.77], [-121.49, 38.58], [-122.68, 45.52], [-122.33, 47.61], [-116.2, 43.62],
  [-108.5, 45.78], [-90.05, 35.15], [-85.76, 38.25], [-106.49, 31.76], [-76.15, 43.05], [-73.21, 44.48], [-68.78, 44.8], [-88.02, 44.52], [-96.73, 43.55], [-92.46, 44.02],
  [-71.45, 43.0], [-77.6, 43.16], [-75.9, 41.4], [-94.2, 46.35], [-91.5, 44.8], [-89.6, 44.96], [-97.4, 37.7], [-117.4, 47.66], [-100.78, 46.8], [-86.3, 32.38],
];
const CA_CITIES: [number, number][] = [[-79.38, 43.65], [-73.57, 45.5], [-75.7, 45.42], [-71.21, 46.81], [-97.14, 49.9], [-114.07, 51.05], [-113.49, 53.55], [-123.12, 49.28], [-63.57, 44.65], [-104.6, 50.45], [-106.67, 52.13], [-52.71, 47.56], [-66.06, 45.27], [-89.25, 48.38]];
const inPoly = ([x, y]: [number, number], poly: [number, number][]) => {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
};
/** The regions that stay on a patched grid (our own outlines; generic, not named). */
const PATCHES: [number, number][][] = [
  [[-71.6, 45.3], [-69.0, 47.4], [-67.2, 45.6], [-68.5, 44.3], [-70.8, 43.4], [-72.0, 44.0]],
  [[-79.5, 42.3], [-76.5, 43.4], [-75.0, 42.6], [-75.6, 41.0], [-78.4, 40.6]],
  [[-95.5, 47.6], [-92.0, 47.2], [-90.0, 45.6], [-91.0, 44.0], [-94.5, 44.2], [-96.0, 45.8]],
];
const PATCH_C: [number, number][] = [[-69.6, 45.3], [-77.0, 42.0], [-93.0, 45.8]];
const ring = (pts: [number, number][]) => pts.map(([lo, la], i) => `${i ? "L" : "M"}${usXY(lo, la).map((v) => v.toFixed(1)).join(",")}`).join("") + "Z";
const CITY = US_CITIES.map((c) => ({
  xy: usXY(c[0], c[1]),
  ne: inPoly(c, US_REGIONS.northeast),
  mw: inPoly(c, US_REGIONS.upperMidwest),
  hz: inPoly(c, US_REGIONS.hazardEast) || inPoly(c, US_REGIONS.hazardMidwest),
  patch: PATCHES.some((pp) => inPoly(c, pp)),
}));

/** The grid map sits a little lower and smaller, clear of the clock and the tag. */
const MS = 0.92;
const MDY = 45;
/** Screen point -> the map's own coordinates. */
const toMap = (x: number, y: number): [number, number] => [(x - 960 * (1 - MS)) / MS, (y - 500 * (1 - MS) - MDY) / MS];
type MapP = { f: number; ne?: number; mw?: number; wide?: number; relit?: number; patches?: number; flick?: number; neLabel?: number; mwLabel?: number; children?: React.ReactNode };
/** The lower 48 at night with city lights. ne/mw/wide: how dark each area is; relit: the dark lifts except on the patches. */
const GridMap: React.FC<MapP> = ({ f, ne = 0, mw = 0, wide = 0, relit = 0, patches = 0, flick = 0, neLabel = 0, mwLabel = 0, children }) => {
  const k = 1 - relit;
  const NE = usXY(-75.3, 43.2);
  const MW = usXY(-92.6, 45.0);
  return (
    <USMap
      land="#22335a"
      bg="#0a1428"
      s={MS}
      dy={MDY}
      regions={[
        { id: "northeast", fill: "#04060c", o: 0.9 * Math.max(ne, wide) * k },
        { id: "upperMidwest", fill: "#04060c", o: 0.9 * Math.max(mw, wide) * k },
        { id: "hazardEast", fill: "#04060c", o: 0.9 * wide * k },
        { id: "hazardMidwest", fill: "#04060c", o: 0.9 * wide * k },
      ]}
    >
      {patches > 0.01 ? (
        <g opacity={patches}>
          <g clipPath="url(#ss-us)">
            {PATCHES.map((pp, i) => (
              <g key={i}>
                <path d={ring(pp)} fill="#04060c" opacity={0.85} />
                <path d={ring(pp)} fill="url(#ss-hatch)" opacity={0.75 + 0.15 * Math.sin(f / 9 + i)} />
              </g>
            ))}
          </g>
          {PATCHES.map((pp, i) => (
            <path key={i} d={ring(pp)} fill="none" stroke={AMBER} strokeWidth={4} strokeLinejoin="round" clipPath="url(#ss-us)" />
          ))}
        </g>
      ) : null}
      {CITY.map((c, i) => {
        const inDark = Math.max(c.ne ? ne : 0, c.mw ? mw : 0, c.ne || c.mw || c.hz ? wide : 0);
        const dark = inDark * (c.patch ? 1 - relit * (1 - patches) : k);
        const fl = (c.ne || c.mw) && flick > 0.01 ? 1 - flick * 0.8 * (0.5 + 0.5 * Math.sin(f * 1.7 + i * 2.3)) : 1;
        const b = (1 - 0.94 * dark) * fl * (0.86 + 0.14 * Math.sin(f / 8 + i * 1.3));
        return (
          <g key={i} opacity={b}>
            <circle cx={c.xy[0]} cy={c.xy[1]} r={13} fill={colors.window} opacity={0.22} />
            <circle cx={c.xy[0]} cy={c.xy[1]} r={5} fill="#ffe2a0" />
          </g>
        );
      })}
      <g fontFamily={MONO} fontWeight={600} fontSize={30} letterSpacing={4} textAnchor="middle" stroke={OUT} strokeWidth={7} paintOrder="stroke">
        <text x={NE[0]} y={NE[1]} fill="#ff8a7a" opacity={neLabel}>
          NORTHEAST
        </text>
        <text x={MW[0]} y={MW[1]} fill="#ff8a7a" opacity={mwLabel}>
          UPPER MIDWEST
        </text>
      </g>
      {children}
    </USMap>
  );
};

// =====================================================================
// Chapter 9: How bad would it get?
// =====================================================================

const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(92, 0);
  const ex = at(92, "S140:experts");
  return (
    <Navy>
      <RangeBar f={f} p={ramp(f, 6, 22)} nerc={ramp(f, ex - 4, ex + 8)} lloyd={ramp(f, ex + 6, ex + 18)} q={ramp(f, ex + 10, ex + 22)} />
      <ScenarioClock time="4:20 a.m." tplus="T+18:16" a={4} />
      <Cap text="HOW BAD DOES TONIGHT GET?" a={at(92, "S139:how")} />
      <TagAt text="THE EXPERTS DON'T AGREE" a={Math.max(b, ex - 4)} x={960} y={590} anchor="center" size={42} />
    </Navy>
  );
};

const NA_REPORT: MapView = { lon: -128, lat: 40, scale: 15 };
const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const storm = ramp(f, at(93, "S141:storm"), at(93, "S141:storm") + 16);
  const v = { ...NA_REPORT, scale: 15 + 0.6 * lin(f, 0, shotLen(93)) };
  return (
    <AbsoluteFill>
      <GeoMap view={v} night dim={0.25}>
        {(vw) => {
          const [cx, cy] = proj(vw, -96, 50);
          return (
            <g opacity={storm}>
              <ellipse cx={cx} cy={cy} rx={470} ry={150} fill="rgba(242,194,48,0.12)" stroke={GIC} strokeWidth={7} strokeDasharray="26 18" strokeDashoffset={-f * 1.6} />
              <ellipse cx={cx} cy={cy + 8} rx={400 + 8 * Math.sin(f / 9)} ry={112} fill="none" stroke="#fff1b8" strokeWidth={4} opacity={0.6} strokeDasharray="10 22" strokeDashoffset={f * 1.2} />
            </g>
          );
        }}
      </GeoMap>
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(7,11,24,0.92) 0%, rgba(7,11,24,0.8) 38%, rgba(7,11,24,0) 56%)" }} />
      <Rep which="lloyd" x={500} y={410} p={ramp(f, at(93, "S141:insurer"), at(93, "S141:insurer") + 12)} />
      <TagAt text="A CARRINGTON-SIZE STORM" a={at(93, "S141:storm")} x={1410} y={590} anchor="center" size={40} />
      <TagAt text="OVER NORTH AMERICA" a={at(93, "S141:north") - 3} x={1410} y={674} anchor="center" size={40} />
    </AbsoluteFill>
  );
};

const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const lab = ramp(f, 4, 16);
  const w = at(94, "S142:two");
  const y = at(94, "S142:years");
  return (
    <Navy>
      <RangeBar f={f} nerc={1} lloyd={1} q={1} lloydLabel={lab} span={ramp(f, w, y + 6)} />
      <Rep which="lloyd" {...{ x: SLOT.lloyd[0], y: SLOT.lloyd[1] }} s={SLOT.s} p={ramp(f, 2, 14)} />
      <LloydNums a={ramp(f, at(94, "S142:twenty") - 2, at(94, "S142:twenty") + 10)} b={ramp(f, at(94, "S142:without"), at(94, "S142:without") + 10)} c={ramp(f, w - 2, w + 10)} />
    </Navy>
  );
};

const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const c = at(95, "S143:two");
  return (
    <Navy>
      <RangeBar f={f + shotLen(94)} nerc={1} lloyd={1} q={1} lloydLabel={1} span={1} />
      <Rep which="lloyd" x={SLOT.lloyd[0]} y={SLOT.lloyd[1]} s={SLOT.s} />
      <LloydNums a={1} b={1} c={1} d={ramp(f, c - 2, c + 12)} />
    </Navy>
  );
};

const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(96, "S144:transformers");
  return (
    <Navy>
      <RangeBar f={f + shotLen(94) + shotLen(95)} nerc={1} lloyd={1} q={1} lloydLabel={1} span={1} longEnd={ramp(f, at(96, "S144:long"), at(96, "S144:long") + 12)} xf={ramp(f, t - 4, t + 10)} />
      <Rep which="lloyd" x={SLOT.lloyd[0]} y={SLOT.lloyd[1]} s={SLOT.s} />
      <LloydNums a={1} b={1} c={1} d={1} dim={ramp(f, 4, 20)} />
      <Cap text="THE LONG END = TRANSFORMERS" a={t - 6} y={150} />
    </Navy>
  );
};

const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(97, 0);
  const k = ramp(f, b - 8, b + 12);
  const lk = at(97, "S146:likely");
  const qc = at(97, "S146:Québec");
  const mix = (a: number, c: number) => a + (c - a) * k;
  return (
    <Navy>
      <RangeBar f={f} p={k} nerc={ramp(f, b + 10, b + 24)} nercLabel={ramp(f, b + 20, b + 30)} lloyd={1} lloydLabel={1} span={1} spanDim={1} />
      <AbsoluteFill style={{ opacity: Math.max(0, k * 2 - 1) }}>
        <LloydNums a={1} b={1} c={1} d={1} dim={1} />
      </AbsoluteFill>
      <Rep which="lloyd" x={SLOT.lloyd[0]} y={SLOT.lloyd[1]} s={SLOT.s} />
      <Rep which="nerc" x={mix(700, SLOT.nerc[0])} y={mix(420, SLOT.nerc[1])} s={mix(1, SLOT.s)} p={ramp(f, 2, 14)} />
      <TagAt text="NERC, 2012" a={at(97, "S145:grid's") + 4} out={b - 12} x={1310} y={330} anchor="center" size={64} />
      <TagAt text="THE GRID'S RELIABILITY AGENCY" a={at(97, "S145:reliability")} out={b - 12} x={1310} y={450} anchor="center" size={36} />
      <Svg>
        <g fontFamily={MONO} fontWeight={600} letterSpacing={3}>
          <text x={BAR.x0} y={572} fontSize={32} fill={INK} opacity={0.75 * ramp(f, lk - 2, lk + 8)}>
            MOST LIKELY:
          </text>
          <text x={BAR.x0} y={632 + (1 - ramp(f, lk, lk + 12)) * 14} fontSize={52} fill={OK} opacity={ramp(f, lk, lk + 12)}>
            VOLTAGE COLLAPSE
          </text>
          <text x={BAR.x0} y={684} fontSize={32} fill={INK} opacity={0.85 * ramp(f, qc, qc + 10)}>
            THE QUÉBEC KIND
          </text>
        </g>
      </Svg>
    </Navy>
  );
};

const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const bl = at(98, "S147:blackout");
  const bk = at(98, "S147:back");
  const few = at(98, "S147:few");
  const dark = ramp(f, bl - 6, bl + 10) * (1 - ramp(f, bk + 6, at(98, "S147:days") + 12));
  return (
    <AbsoluteFill>
      <GridMap f={f} wide={dark} flick={ramp(f, 2, bl - 4) * (1 - ramp(f, bl, bl + 10))} />
      <TagAt text="NERC, 2012 · THE LIKELY CASE" a={3} x={70} y={60} size={32} />
      <Cap
        a={at(98, "S147:wide") - 2}
        y={150}
        text={
          <>
            A WIDE BLACKOUT<Rev p={ramp(f, bk - 2, bk + 12)}> · BACK IN HOURS OR DAYS</Rev>
          </>
        }
      />
      <TagAt text="FEW TRANSFORMERS LOST" a={few} x={960} y={676} anchor="center" size={36} color={INK} />
    </AbsoluteFill>
  );
};

const NA_2024: MapView = { lon: -96, lat: 40, scale: 17 };
const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const st = at(99, "S148:strongest");
  const stable = at(99, "S148:stayed");
  const nb = beatAt(99, 0);
  const v = { ...NA_2024, scale: 17 + 0.7 * lin(f, 0, shotLen(99)) };
  const tp = ramp(f, st - 4, st + 12);
  return (
    <AbsoluteFill>
      <GeoMap view={v} night>
        {(vw) => (
          <>
            {/* the aurora that weekend, as a soft band across the north */}
            {[0, 1, 2].map((i) => (
              <path key={i} d={Array.from({ length: 15 }, (_, j) => { const lo = -140 + j * 6.5; const [x, y] = proj(vw, lo, 53 + i * 2.6 - 0.008 * (lo + 96) ** 2 * 0.25 + 0.7 * Math.sin(f / 16 + j * 0.9 + i)); return `${j ? "L" : "M"}${x.toFixed(1)} ${y.toFixed(1)}`; }).join(" ")} fill="none" stroke={i === 2 ? colors.auroraR : colors.auroraG} strokeWidth={26 - i * 6} strokeLinecap="round" opacity={(0.2 + 0.07 * Math.sin(f / 11 + i * 2)) * ramp(f, 0, 14)} style={{ filter: "blur(7px)" }} />
            ))}
            {[...US_CITIES, ...CA_CITIES].map((c, i) => {
              const [x, y] = proj(vw, c[0], c[1]);
              return (
                <g key={i} opacity={0.82 + 0.18 * Math.sin(f / 7 + i * 1.3)}>
                  <circle cx={x} cy={y} r={12} fill={colors.window} opacity={0.22} />
                  <circle cx={x} cy={y} r={4.6} fill="#ffe2a0" />
                </g>
              );
            })}
          </>
        )}
      </GeoMap>
      <RealFrame a={0} />
      <RealTag year="MAY 2024" a={at(99, "S148:May") - 2} text={<Rev p={tp}>STRONGEST STORM IN 20 YEARS</Rev>} />
      <div style={{ position: "absolute", left: 960, top: 640, translate: "-50% 0", opacity: ramp(f, stable - 2, stable + 10), background: "rgba(3,8,20,0.9)", border: `3px solid ${OK}`, padding: "12px 30px", display: "flex", alignItems: "center", gap: 20, whiteSpace: "nowrap", ...mono, fontSize: 44, letterSpacing: 4, color: OK }}>
        <div style={{ width: 26, height: 26, borderRadius: 20, background: OK, opacity: 0.7 + 0.3 * Math.sin(f / 5), boxShadow: `0 0 18px ${OK}` }} />
        <span>
          GRID STABLE<Rev p={ramp(f, nb - 2, nb + 10)}> · NO BLACKOUT</Rev>
        </span>
      </div>
    </AbsoluteFill>
  );
};

const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const less = at(100, "S150:less");
  const y59 = at(100, "S150:1859");
  const base = 650;
  const hA = 205 * ramp(f, 6, 26);
  const gB = ramp(f, y59 - 6, y59 + 16);
  const hB = 450 * gB;
  const wob = 3 * Math.sin(f / 9);
  return (
    <Navy>
      <Svg>
        <line x1={480} x2={1440} y1={base} y2={base} stroke={INK} strokeWidth={5} />
        <text x={440} y={base - 150} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} opacity={0.6} letterSpacing={4}>
          STORM
        </text>
        <text x={440} y={base - 116} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} opacity={0.6} letterSpacing={4}>
          STRENGTH
        </text>
        <rect x={640} y={base - hA} width={180} height={hA} fill={AMBER} stroke={OUT} strokeWidth={5} />
        <rect x={640} y={base - hA} width={180} height={Math.min(hA, 16 + wob)} fill="#ffd27a" opacity={0.6} />
        <text x={730} y={base + 52} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={42} fill={INK} letterSpacing={3} opacity={ramp(f, 6, 16)}>
          MAY 2024
        </text>
        <rect x={1100} y={base - hB} width={180} height={hB} fill={RED} stroke={OUT} strokeWidth={5} opacity={gB > 0.01 ? 1 : 0} />
        <rect x={1100} y={base - hB} width={180} height={Math.min(hB, 16 + wob)} fill="#ff9d8a" opacity={gB > 0.01 ? 0.6 : 0} />
        <text x={1190} y={base + 52} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={42} fill={INK} letterSpacing={3} opacity={ramp(f, y59 - 6, y59 + 4)}>
          1859
        </text>
        <text x={1310} y={base - 450 + 30} fontFamily={MONO} fontWeight={600} fontSize={24} fill={INK} letterSpacing={3} opacity={0.6 * ramp(f, y59 + 10, y59 + 22)}>
          (ESTIMATED)
        </text>
        {/* the half line */}
        <g opacity={ramp(f, less - 2, less + 10)}>
          <line x1={600} x2={600 + 720 * ramp(f, less, less + 16)} y1={base - 225} y2={base - 225} stroke="#fff" strokeWidth={4} strokeDasharray="14 10" strokeDashoffset={-f * 0.8} />
          <text x={840} y={base - 240} fontFamily={MONO} fontWeight={600} fontSize={26} fill="#fff" letterSpacing={3} opacity={gB}>
            HALF OF 1859
          </text>
        </g>
      </Svg>
      <Cap
        a={less - 4}
        text={
          <>
            MAY 2024: LESS THAN HALF<Rev p={ramp(f, y59 - 6, y59 + 6)}> OF 1859</Rev>
          </>
        }
      />
    </Navy>
  );
};

const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const row = (label: string, value: string, p: number, last = false) => (
    <div style={{ display: "flex", alignItems: "center", gap: 24, borderBottom: last ? undefined : "2px solid rgba(26,26,26,0.35)", padding: "12px 0" }}>
      <div style={{ ...mono, fontSize: 28, letterSpacing: 3, color: "#5a4a30", width: 300, flexShrink: 0, textAlign: "left" }}>{label}</div>
      {last ? (
        <div style={{ flex: 1, height: 70, border: `4px dashed rgba(192,57,43,${0.6 + 0.4 * Math.sin(f / 5)})`, boxSizing: "border-box" }} />
      ) : (
        <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 700, fontSize: 52, color: "#1d3a8a", whiteSpace: "nowrap", overflow: "hidden", width: `${p * 100}%`, textAlign: "left", minHeight: 62 }}>{value}</div>
      )}
    </div>
  );
  const md = at(101, "S151:modern");
  return (
    <Navy>
      <PCard x={960} y={450 - 6 * lin(f, 0, shotLen(101))} w={1080} p={ramp(f, 0, 10)} rot={-0.8} pad="30px 56px 34px">
        <div style={{ ...serif, fontSize: 60, textAlign: "left", borderBottom: "3px solid #1a1a1a", paddingBottom: 8 }}>STORM TEST</div>
        {row("STORM", "1859-size", lin(f, 6, 22))}
        {row("TESTED ON", "The modern grid", lin(f, md - 8, md + 10))}
        {row("RESULT", "", 0, true)}
      </PCard>
      <Cap text="THE REAL TEST HASN'T BEEN RUN" a={at(101, "S151:run") - 4} />
    </Navy>
  );
};

/** The hazard map (two tones), shared by 102 and 103. */
const HazardMap: React.FC<{ f: number; tone: number; children?: React.ReactNode }> = ({ f, tone, children }) => (
  <USMap
    land="#2a416e"
    bg="#0a1428"
    regions={[
      { id: "hazardMidwest", fill: AMBER, o: tone * (0.82 + 0.06 * Math.sin(f / 10)) },
      { id: "hazardEast", fill: AMBER, o: tone * (0.82 + 0.06 * Math.sin(f / 10 + 1.5)) },
    ]}
  >
    {children}
  </USMap>
);
const Legend: React.FC<{ p: number }> = ({ p }) => (
  <Svg opacity={p}>
    <rect x={84} y={586} width={420} height={136} rx={6} fill="rgba(3,8,20,0.82)" stroke="rgba(233,241,251,0.3)" strokeWidth={2} />
    <rect x={106} y={606} width={44} height={38} fill={AMBER} stroke={OUT} strokeWidth={3} />
    <rect x={106} y={662} width={44} height={38} fill="#2a416e" stroke={colors.landEdge} strokeWidth={3} />
    <T x={170} y={636} anchor="start" size={28}>
      HIGHER HAZARD
    </T>
    <T x={170} y={692} anchor="start" size={28}>
      LOWER HAZARD
    </T>
  </Svg>
);

const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const src = at(102, "S153:geologists");
  return (
    <AbsoluteFill>
      <HazardMap f={f} tone={ramp(f, 4, 24)} />
      <Legend p={ramp(f, 14, 28)} />
      <Cap text="IT DEPENDS WHERE YOU LIVE" a={at(102, "S152:depends") - 4} />
      <TagAt text="USGS GEOELECTRIC HAZARD MAP" sub="SIMPLIFIED" a={Math.max(beatAt(102, 0), src - 8)} x={1850} y={640} anchor="right" size={32} />
    </AbsoluteFill>
  );
};

const ME = usXY(-69.2, 45.2);
const ID = usXY(-114.5, 44);
const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const th = at(103, "S154:thousand");
  const me = at(103, "S154:Maine");
  const id = at(103, "S154:Idaho");
  const b = beatAt(103, 0);
  const base = 560;
  const gM = ramp(f, me + 4, me + 26);
  const gI = ramp(f, id + 4, id + 16);
  const sl = ramp(f, b, b + 16);
  const dash = -(f * 1.8) % 30;
  const slice = (cx: number, rock: boolean, label: string) => {
    const x0 = cx - 180;
    return (
      <g opacity={sl} transform={`translate(0 ${(1 - sl) * 16})`}>
        <rect x={x0} y={580} width={360} height={164} fill="#0d1830" stroke={INK} strokeWidth={4} />
        <rect x={x0 + 2} y={646} width={356} height={96} fill={rock ? "#6a6e79" : "#8a6f4a"} />
        {rock ? (
          <path d={`M ${x0 + 40} 648 l 30 40 l -14 52 M ${x0 + 150} 648 l -18 50 l 28 44 M ${x0 + 250} 648 l 24 34 l -20 60 M ${x0 + 318} 648 l -10 94`} stroke="#3f434c" strokeWidth={4} fill="none" />
        ) : (
          <>
            <path d={`M ${x0 + 2} 676 q 90 -14 178 0 t 178 0 L ${x0 + 358} 742 L ${x0 + 2} 742 Z`} fill="#5f7fa0" />
            <path d={`M ${x0 + 2} 712 q 90 12 178 0 t 178 0 L ${x0 + 358} 742 L ${x0 + 2} 742 Z`} fill="#a58a5c" />
          </>
        )}
        {/* a line on two towers */}
        <path d={`M ${x0 + 70} 646 l 8 -40 l 8 40 M ${x0 + 274} 646 l 8 -40 l 8 40 M ${x0 + 20} 612 L ${x0 + 78} 606 Q ${x0 + 180} 622 ${x0 + 282} 606 L ${x0 + 340} 612`} stroke="#9fb0c8" strokeWidth={4} fill="none" strokeLinejoin="round" />
        {rock ? (
          <path d={`M ${x0 + 20} 612 L ${x0 + 78} 606 Q ${x0 + 180} 622 ${x0 + 282} 606 L ${x0 + 340} 612`} stroke={GIC} strokeWidth={8} fill="none" strokeDasharray="18 12" strokeDashoffset={dash} strokeLinecap="round" />
        ) : (
          <path d={`M ${x0 + 14} 694 q 84 -12 166 0 t 166 0`} stroke={GIC} strokeWidth={8} fill="none" strokeDasharray="18 12" strokeDashoffset={dash} strokeLinecap="round" />
        )}
        <text x={cx} y={rock ? 708 : 734} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={25} fill="#fff" letterSpacing={2} stroke={OUT} strokeWidth={6} paintOrder="stroke">
          {label}
        </text>
      </g>
    );
  };
  const mx = Math.min(ME[0], 1640);
  return (
    <AbsoluteFill>
      <HazardMap f={f + shotLen(102)} tone={1}>
        <rect x={-200} y={-200} width={2400} height={1500} fill="#050912" opacity={0.3 * ramp(f, me - 10, me + 10)} />
        {/* Maine */}
        <g opacity={ramp(f, me, me + 8)}>
          <line x1={mx} x2={mx} y1={ME[1]} y2={base} stroke={INK} strokeWidth={3} strokeDasharray="4 8" opacity={0.6} />
          <line x1={mx - 80} x2={mx + 80} y1={base} y2={base} stroke={INK} strokeWidth={5} />
          <rect x={mx - 42} y={base - 250 * gM} width={84} height={250 * gM} fill={RED} stroke={OUT} strokeWidth={5} />
        </g>
        <Pin x={ME[0]} y={ME[1]} text="MAINE" p={ramp(f, me - 2, me + 8)} size={40} anchor="end" dx={-26} color="#ff8a7a" />
        {/* Idaho */}
        <g opacity={ramp(f, id, id + 8)}>
          <line x1={ID[0]} x2={ID[0]} y1={ID[1]} y2={base} stroke={INK} strokeWidth={3} strokeDasharray="4 8" opacity={0.6} />
          <line x1={ID[0] - 80} x2={ID[0] + 80} y1={base} y2={base} stroke={INK} strokeWidth={5} />
          <rect x={ID[0] - 42} y={base - 2 - 5 * gI} width={84} height={5 * gI} fill={OK} stroke={OUT} strokeWidth={2} />
        </g>
        <Pin x={ID[0]} y={ID[1]} text="IDAHO" p={ramp(f, id - 2, id + 8)} size={40} color={OK} />
        {slice(Math.max(ID[0], 300), false, "CONDUCTIVE GROUND")}
        {slice(Math.min(mx, 1620), true, "HARD OLD ROCK")}
      </HazardMap>
      <Legend p={1 - ramp(f, b - 16, b - 4)} />
      <TagAt text="USGS GEOELECTRIC HAZARD MAP" sub="SIMPLIFIED" a={-30} out={me - 14} x={1850} y={640} anchor="right" size={32} />
      <Cap text="IT DEPENDS WHERE YOU LIVE" a={-30} out={th - 16} />
      <Cap
        a={th - 6}
        text={
          <>
            <Rev p={ramp(f, id - 2, id + 10)}>MAINE vs IDAHO: </Rev>OVER 1,000× DIFFERENCE
          </>
        }
      />
      <TagAt text="IT'S THE ROCK UNDERNEATH" a={at(103, "S155:rock") - 6} x={960} y={456} anchor="center" size={40} />
    </AbsoluteFill>
  );
};

const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const m = at(104, "S156:pick");
  return (
    <Navy>
      <RangeBar f={f} nerc={1} nercLabel={1} lloyd={1} lloydLabel={1} span={1} spanDim={1} pick={lin(f, m, m + 16)} pickLabel={ramp(f, m + 10, m + 22)} />
      <ScenarioClock time="4:20 a.m." tplus="T+18:16" a={4} />
      <PickTag a={at(104, "S156:middle") - 2} />
    </Navy>
  );
};

const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const col = at(105, "S157:collapses");
  const ne = at(105, "S157:Northeast");
  const mw = at(105, "S157:Upper");
  return (
    <AbsoluteFill>
      <GridMap f={f} ne={ramp(f, ne - 4, ne + 10)} mw={ramp(f, mw - 4, mw + 10)} flick={ramp(f, col - 12, col + 4) * (1 - ramp(f, mw, mw + 12))} neLabel={ramp(f, ne - 2, ne + 8)} mwLabel={ramp(f, mw - 2, mw + 8)} />
      <ScenarioClock {...T_COLLAPSE} a={-20} />
      <PickTag />
    </AbsoluteFill>
  );
};

const Cal2: React.FC<{ f: number; d1: number; d2: number; p?: number }> = ({ d1, d2, p = 1 }) => (
  <Svg opacity={p}>
    <g transform="translate(350 560) scale(0.7)">
      <CalStrip x={0} y={0} w={170} days={[{ top: "DAY", n: "1", color: OK, p: 0.25 + 0.75 * d1 }, { top: "DAY", n: "2", color: OK, p: 0.25 + 0.75 * d2 }]} />
    </g>
  </Svg>
);

const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const bk = at(106, "S158:back");
  const two = at(106, "S158:two");
  const relit = ramp(f, bk - 6, two + 14);
  return (
    <AbsoluteFill>
      <GridMap f={f + shotLen(105)} ne={1} mw={1} relit={relit} patches={relit} neLabel={1 - ramp(f, 4, 16)} mwLabel={1 - ramp(f, 4, 16)} />
      <Cal2 f={f} p={ramp(f, 2, 12)} d1={ramp(f, 8, 18)} d2={ramp(f, two - 4, two + 8)} />
      <TagAt text="MOST BACK WITHIN 2 DAYS" a={bk - 4} x={350} y={664} anchor="center" size={34} />
      <ClockX a={T_COLLAPSE} b={T_DAYS} k={ramp(f, two - 8, two + 4)} />
      <PickTag />
    </AbsoluteFill>
  );
};

const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const dz = at(107, "S159:dozen");
  const dm = at(107, "S159:damaged");
  const rg = at(107, "S159:regions");
  const mo = at(107, "S159:months");
  const out = ramp(f, 0, 12);
  const pn = ramp(f, 2, 14);
  const lab = ramp(f, mo - 4, mo + 8);
  return (
    <AbsoluteFill>
      <GridMap f={f + shotLen(105) + shotLen(106)} ne={1} mw={1} relit={1} patches={1}>
        <g opacity={ramp(f, rg - 4, rg + 8)}>
          {PATCHES.map((pp, i) => (
            <path key={i} d={ring(pp)} fill="none" stroke="#fff" strokeWidth={5 + 2 * Math.sin(f / 5 + i)} strokeLinejoin="round" opacity={0.75} />
          ))}
        </g>
        <g opacity={lab}>
          {PATCH_C.map(([lo, la], i) => {
            const [x, y] = usXY(lo, la);
            return <line key={i} x1={toMap(1440, 604)[0]} y1={toMap(1440, 604)[1]} x2={x} y2={y + 10} stroke={AMBER} strokeWidth={4} strokeDasharray="3 10" strokeLinecap="round" />;
          })}
        </g>
      </GridMap>
      <Cal2 f={f} p={1 - out} d1={1} d2={1} />
      <TagAt text="MOST BACK WITHIN 2 DAYS" a={-30} out={0} x={350} y={664} anchor="center" size={34} />
      <Svg opacity={pn}>
        <rect x={80} y={428} width={640} height={320} rx={6} fill="rgba(3,8,20,0.9)" stroke={SCN} strokeWidth={3} />
        {Array.from({ length: 36 }, (_, i) => {
          const hot = ramp(f, dz + i * 1.3, dz + i * 1.3 + 8);
          return <XfmrIcon key={i} x={140 + (i % 9) * 65} y={548 + Math.floor(i / 9) * 56} s={0.4} hot={hot > 0.5 ? 1 : 0} p={0.55 + 0.45 * Math.abs(hot - 0.5) * 2} />;
        })}
      </Svg>
      <div style={{ position: "absolute", left: 102, top: 440, opacity: pn, ...mono, fontSize: 28, letterSpacing: 3, color: INK, whiteSpace: "nowrap" }}>
        DOZENS OF TRANSFORMERS
        <Rev p={ramp(f, dm - 2, dm + 8)}>
          <span style={{ color: "#ff8a7a" }}> DAMAGED</span>
        </Rev>
      </div>
      <TagAt text="MONTHS ON A PATCHED GRID" a={mo - 4} x={1440} y={600} anchor="center" size={36} color={AMBER} />
      <ClockX a={T_DAYS} b={T_MONTHS} k={ramp(f, mo - 8, mo + 4)} />
      <PickTag />
    </AbsoluteFill>
  );
};

const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const words = ["A", "VERY", "BAD", "YEAR"];
  const cues = [at(108, "S161:A"), at(108, "S161:very"), at(108, "S161:bad"), at(108, "S161:year")];
  const end = cues[3] + 10;
  const drift = 1 + 0.035 * lin(f, 0, shotLen(108));
  return (
    <Navy>
      <AbsoluteFill style={{ scale: String(drift), transformOrigin: "50% 45%" }}>
        <div style={{ position: "absolute", left: 960, top: 300, translate: "-50% -50%", ...serif, fontSize: 78, letterSpacing: 3, color: INK, opacity: ramp(f, 0, 10) * (1 - 0.35 * ramp(f, cues[0] - 4, cues[0] + 10)), whiteSpace: "nowrap" }}>Not the end of the world.</div>
        <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", ...serif, fontSize: 170, letterSpacing: 6, color: "#fff", whiteSpace: "nowrap", display: "flex", gap: 44 }}>
          {words.map((w, i) => {
            const p = ramp(f, cues[i] - 2, cues[i] + 7);
            return (
              <span key={i} style={{ opacity: p, translate: `0px ${(1 - p) * 34}px`, scale: String(1.12 - 0.12 * p), color: i === 3 ? colors.amber : "#fff" }}>
                {w}
              </span>
            );
          })}
        </div>
        <div style={{ position: "absolute", left: 960, top: 580, translate: "-50% 0", width: 1120 * ramp(f, end, end + 22), height: 8, background: SCN, borderRadius: 4, opacity: 0.75 + 0.2 * Math.sin(f / 9) }} />
      </AbsoluteFill>
      <ScenarioClock {...T_MONTHS} a={-20} />
      <PickTag />
    </Navy>
  );
};

// =====================================================================
// Chapter 10: The storm that missed, 2012 (top view, not to scale)
// =====================================================================

const ORB = { cy: 425, r: 280, earth: 215, craft: 336, cloud: 340 };
const op = (cx: number, deg: number, r: number): [number, number] => [cx + r * Math.cos((deg * Math.PI) / 180), ORB.cy - r * Math.sin((deg * Math.PI) / 180)];

/** The crescent of the cloud, front at radius R from the Sun, heading `deg`. */
const cloudPath = (cx: number, deg: number, R: number) => {
  const hw = 40;
  const a = op(cx, deg - hw, R);
  const b = op(cx, deg + hw, R);
  const c = op(cx, deg, R * 0.5);
  return `M ${a[0].toFixed(1)} ${a[1].toFixed(1)} A ${R.toFixed(1)} ${R.toFixed(1)} 0 0 0 ${b[0].toFixed(1)} ${b[1].toFixed(1)} Q ${c[0].toFixed(1)} ${c[1].toFixed(1)} ${a[0].toFixed(1)} ${a[1].toFixed(1)} Z`;
};

type OrbP = { f: number; cx?: number; p?: number; earth?: number; spot?: number; flash?: number; cloudR?: number; cloudO?: number; craft?: number; hit?: number; aim?: number; ghostR?: number; ghostO?: number; labels?: number; children?: React.ReactNode };
const Orbit: React.FC<OrbP> = ({ f, cx = 960, p = 1, earth = ORB.earth, spot = ORB.cloud, flash = 0, cloudR = 0, cloudO = 0, craft = 0, hit = 0, aim = 0, ghostR = 0, ghostO = 0, labels = 1, children }) => {
  const E = op(cx, earth, ORB.r);
  const S = op(cx, ORB.craft, ORB.r);
  const sp = op(cx, spot, 30);
  return (
    <Svg opacity={p}>
      {Array.from({ length: 46 }, (_, i) => (
        <circle key={i} cx={(i * 397) % 1920} cy={60 + ((i * 263) % 700)} r={1.6 + (i % 3) * 0.6} fill="#f4efe2" opacity={0.18 + 0.14 * Math.sin(f / 10 + i * 1.7)} />
      ))}
      <circle cx={cx} cy={ORB.cy} r={ORB.r} fill="none" stroke="rgba(244,239,226,0.5)" strokeWidth={4} strokeDasharray="6 14" strokeDashoffset={f * 0.5} strokeLinecap="round" />
      {/* the cloud */}
      {cloudO > 0.01 && cloudR > 50 ? (
        <g opacity={cloudO}>
          <path d={cloudPath(cx, ORB.cloud, cloudR)} fill="rgba(242,194,48,0.3)" stroke={GIC} strokeWidth={5} strokeLinejoin="round" />
          <path d={cloudPath(cx, ORB.cloud, cloudR * 0.9)} fill="none" stroke="#fff1b8" strokeWidth={3} opacity={0.7} transform={`scale(1)`} />
        </g>
      ) : null}
      {/* what would have happened: dashed */}
      {aim > 0.01 ? <line x1={cx} y1={ORB.cy} x2={cx + (E[0] - cx) * aim} y2={ORB.cy + (E[1] - ORB.cy) * aim} stroke={RED} strokeWidth={5} strokeDasharray="14 10" strokeDashoffset={-f * 1.2} /> : null}
      {ghostO > 0.01 && ghostR > 50 ? <path d={cloudPath(cx, earth, ghostR)} fill="rgba(226,72,59,0.2)" stroke={RED} strokeWidth={5} strokeDasharray="12 9" strokeLinejoin="round" opacity={ghostO} /> : null}
      {/* Sun */}
      <g>
        {Array.from({ length: 12 }, (_, i) => (
          <line key={i} x1={cx} y1={ORB.cy - 56} x2={cx} y2={ORB.cy - 70} stroke={colors.sun} strokeWidth={6} strokeLinecap="round" transform={`rotate(${i * 30 + f * 0.25} ${cx} ${ORB.cy})`} />
        ))}
        <circle cx={cx} cy={ORB.cy} r={46} fill={colors.sun} stroke={OUT} strokeWidth={5} />
        <circle cx={sp[0]} cy={sp[1]} r={7} fill={colors.spot} />
        <circle cx={sp[0] + 8} cy={sp[1] + 7} r={4} fill={colors.spot} />
        {flash > 0.01 ? <circle cx={sp[0]} cy={sp[1]} r={12 + 26 * flash} fill="#fff" opacity={flash} /> : null}
      </g>
      {/* Earth */}
      <EarthDisk x={E[0]} y={E[1]} s={0.5} night={false} />
      {ghostO > 0.01 ? <circle cx={E[0]} cy={E[1]} r={34 + 6 * Math.sin(f / 4)} fill="none" stroke={RED} strokeWidth={5} opacity={ghostO * lin(ghostR, ORB.r - 60, ORB.r - 10)} /> : null}
      {/* the spacecraft */}
      {craft > 0.01 ? (
        <g opacity={craft}>
          <SatIcon x={S[0]} y={S[1]} s={0.55} rot={-20} />
          {hit > 0.01 ? <circle cx={S[0]} cy={S[1]} r={20 + 40 * hit} fill="none" stroke="#fff" strokeWidth={6} opacity={1 - hit} /> : null}
          <text x={S[0] + 4} y={S[1] + 62} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={24} fill={INK} letterSpacing={3} stroke={OUT} strokeWidth={6} paintOrder="stroke">
            SPACECRAFT
          </text>
        </g>
      ) : null}
      <g opacity={labels} fontFamily={MONO} fontWeight={600} letterSpacing={3} fill="#f4efe2">
        <text x={cx} y={ORB.cy + 104} textAnchor="middle" fontSize={26}>
          SUN
        </text>
        <text x={E[0] - 38} y={E[1] + 10} textAnchor="end" fontSize={28}>
          EARTH
        </text>
        <text x={cx} y={ORB.cy + ORB.r + 34} textAnchor="middle" fontSize={22} opacity={0.6}>
          {"EARTH'S ORBIT · TOP VIEW · NOT TO SCALE"}
        </text>
      </g>
      {children}
    </Svg>
  );
};

/** Radius of the 2012 cloud's front, frames since it left the Sun. */
const cloudR = (g: number) => 50 + 250 * lin(g, 0, 46) + 0.42 * Math.max(0, g - 46);

const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(109, "S163:July");
  return (
    <RealBg>
      <Orbit f={f} p={ramp(f, 4, 24)} />
      <RealFrame a={0} />
      <RealTag year="JULY 23, 2012" a={d - 2} />
    </RealBg>
  );
};

const LEFT_110 = () => at(110, "S164:left");
const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const left = LEFT_110();
  const b = beatAt(110, 0);
  const g = f - left;
  const R = cloudR(g);
  const X = op(960, ORB.craft, ORB.r);
  return (
    <RealBg>
      <Orbit f={f + shotLen(109)} flash={ramp(f, left - 12, left - 2) * (1 - ramp(f, left + 2, left + 20))} cloudR={R} cloudO={ramp(f, left, left + 8)}>
        <g opacity={ramp(f, b - 2, b + 10)}>
          <circle cx={X[0]} cy={X[1]} r={42 + 3 * Math.sin(f / 5)} fill="none" stroke="#fff" strokeWidth={4} strokeDasharray="8 8" />
        </g>
      </Orbit>
      <RealFrame p={1} />
      <RealTag year="JULY 23, 2012" a={-20} />
      <TagAt text="AT LEAST AS STRONG AS 1859" a={at(110, "S164:least") - 6} x={1850} y={60} anchor="right" size={40} />
      <TagAt text="WE WEREN'T THERE" a={b} x={1420} y={640} anchor="center" size={44} />
    </RealBg>
  );
};

const SHIFT = -340;
const Readout: React.FC<{ f: number; p: number; hitAt: number; from: number; to: number }> = ({ f, p, hitAt, from, to }) => {
  const x0 = 1150;
  const w = 640;
  const y0 = 560;
  const uNow = lin(f, from, to);
  const uh = lin(hitAt, from, to);
  const n = 120;
  const pts: string[] = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    if (u > uNow) break;
    const noise = 5 * Math.sin(i * 1.3) + 3 * Math.sin(i * 0.47 + 1);
    const k = u > uh ? (1 - Math.exp(-(u - uh) * 70)) * (0.72 + 0.28 * Math.exp(-(u - uh) * 5)) : 0;
    pts.push(`${i ? "L" : "M"}${(x0 + 30 + (w - 60) * u).toFixed(1)} ${(y0 - 50 - noise - 230 * k - (k > 0 ? 3 * noise : 0)).toFixed(1)}`);
  }
  const hx = x0 + 30 + (w - 60) * uh;
  return (
    <Svg opacity={p}>
      <rect x={x0} y={210} width={w} height={y0 - 210 + 20} rx={8} fill="#0b0f18" stroke={REAL} strokeWidth={4} />
      <text x={x0 + 24} y={254} fontFamily={MONO} fontWeight={600} fontSize={26} fill={REAL} letterSpacing={4}>
        SPACECRAFT READOUT
      </text>
      {[0, 1, 2, 3].map((i) => (
        <line key={i} x1={x0 + 30} x2={x0 + w - 30} y1={y0 - 50 - i * 70} y2={y0 - 50 - i * 70} stroke="rgba(244,239,226,0.14)" strokeWidth={2} />
      ))}
      {pts.length > 1 ? <path d={pts.join(" ")} fill="none" stroke={GIC} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round" /> : null}
      {uNow > uh ? (
        <g opacity={lin(f, hitAt, hitAt + 8)}>
          <line x1={hx} x2={hx} y1={270} y2={y0 - 20} stroke="#fff" strokeWidth={3} strokeDasharray="6 8" />
          <text x={hx - 14} y={300} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={24} fill="#fff" letterSpacing={3}>
            THE CLOUD HITS
          </text>
        </g>
      ) : null}
    </Svg>
  );
};

const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const sl = ramp(f, 0, 26);
  const hit = at(111, "S166:hit");
  const g = f + shotLen(110) - LEFT_110();
  return (
    <RealBg>
      <Orbit f={f + shotLen(109) + shotLen(110)} cx={960 + SHIFT * sl} cloudR={cloudR(g)} cloudO={1} craft={ramp(f, at(111, "S166:NASA"), at(111, "S166:NASA") + 12)} hit={lin(f, hit - 4, hit + 16)} />
      <Readout f={f} p={ramp(f, 16, 30)} hitAt={hit} from={20} to={shotLen(111) + 20} />
      <RealFrame p={1} />
      <RealTag year="JULY 23, 2012" a={-20} />
      <TagAt text="AT LEAST AS STRONG AS 1859" a={-30} out={2} x={1850} y={60} anchor="right" size={40} />
      <TagAt text="WE WEREN'T THERE" a={-30} out={0} x={1420} y={640} anchor="center" size={44} />
      <TagAt text="A NASA SPACECRAFT MEASURED IT" a={at(111, "S166:measured") - 6} x={1850} y={60} anchor="right" size={40} />
    </RealBg>
  );
};

const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const card = at(112, "S167:put");
  const q0 = at(112, "S167:if");
  const wk = at(112, "S167:one#2");
  const lf = at(112, "S167:line");
  const end = at(112, "S167:fire");
  const cx = 960 + SHIFT;
  const g = f + shotLen(110) + shotLen(111) - LEFT_110();
  const rw = ramp(f, wk, wk + 30);
  const R = cloudR(g) * (1 - rw) + 40 * rw;
  return (
    <RealBg>
      <Orbit f={f + shotLen(109) + shotLen(110) + shotLen(111)} cx={cx} cloudR={R} cloudO={1 - ramp(f, wk + 14, wk + 28)} craft={1 - 0.6 * rw} earth={ORB.earth - 7 * rw} spot={ORB.cloud - (ORB.cloud - (ORB.earth - 7)) * rw} aim={ramp(f, lf - 22, lf - 4)} ghostR={50 + (ORB.r - 30) * ramp(f, lf - 6, end + 14)} ghostO={ramp(f, lf - 6, lf + 4)} />
      <Readout f={shotLen(111)} p={1 - ramp(f, 0, 12)} hitAt={at(111, "S166:hit")} from={20} to={shotLen(111) + 20} />
      <TagAt text="A NASA SPACECRAFT MEASURED IT" a={-30} out={2} x={1850} y={60} anchor="right" size={40} />
      <TagAt text="ONE WEEK EARLIER" a={wk - 2} x={cx} y={222} anchor="center" size={30} color="#ff8a7a" />
      <QDoc x={1420} y={420 - 5 * lin(f, card, shotLen(112))} w={820} size={45} before={1} after={1} rot={0.6} p={ramp(f, card - 4, card + 10)} hi={lin(f, q0, end + 6)} title="Near Miss: The Solar Superstorm of July 2012" sub="NASA · 2014" quote="“If the eruption had occurred only one week earlier, Earth would have been in the line of fire.”" source="D. Baker, via NASA (2014)" />
      <RealFrame p={1} />
      <RealTag year="JULY 23, 2012" a={-20} />
    </RealBg>
  );
};

const DIAL = { cx: 960, cy: 540, r: 330, max: 15 };
const dAng = (v: number) => Math.PI * (1 - v / DIAL.max);
const dPt = (v: number, r: number): [number, number] => [DIAL.cx + r * Math.cos(dAng(v)), DIAL.cy - r * Math.sin(dAng(v))];
const dArc = (v0: number, v1: number, r: number) => {
  const a = dPt(v0, r);
  const b = dPt(v1, r);
  return `M ${a[0].toFixed(1)} ${a[1].toFixed(1)} A ${r} ${r} 0 0 1 ${b[0].toFixed(1)} ${b[1].toFixed(1)}`;
};
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const one = at(113, "S169:one");
  const tw = at(113, "S169:twelve");
  const per = at(113, "S169:per");
  const b = beatAt(113, 0);
  const nz = at(113, "S171:Neither");
  const zero = at(113, "S171:zero");
  const hi = 1 + 11 * ramp(f, one + 8, tw + 6);
  const band = ramp(f, one - 2, one + 6);
  const wander = 6.5 + 5 * Math.cos((f - tw - 6) / 34);
  const k = ramp(f, tw + 6, tw + 50);
  const needle = hi * (1 - k) + wander * k;
  const N = dPt(needle, DIAL.r - 70);
  const flag = ramp(f, b, b + 12);
  const pulse = 1 + 0.12 * flag * Math.max(0, Math.sin((f - b) / 6));
  const F1 = dPt(1, DIAL.r + 62);
  const F12 = dPt(12, DIAL.r + 62);
  const Z = dPt(0.5, DIAL.r);
  const zp = ramp(f, zero - 6, zero + 6);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 100, translate: "-50% -50%", ...serif, fontSize: 84, letterSpacing: 4, color: INK, opacity: ramp(f, 2, 12) }}>HOW OFTEN?</div>
      <Svg opacity={ramp(f, 8, 24)}>
        <path d={dArc(0, DIAL.max, DIAL.r)} fill="none" stroke="#1b2748" strokeWidth={56} />
        <path d={dArc(0, DIAL.max, DIAL.r)} fill="none" stroke="rgba(233,241,251,0.25)" strokeWidth={60} strokeDasharray="2 1000" />
        {band > 0.01 ? <path d={dArc(1, hi, DIAL.r)} fill="none" stroke={GIC} strokeWidth={56} opacity={band * (0.85 + 0.1 * Math.sin(f / 8))} /> : null}
        {Array.from({ length: 16 }, (_, v) => {
          const a = dPt(v, DIAL.r - 28);
          const c = dPt(v, DIAL.r + (v % 5 === 0 ? 42 : 28));
          return <line key={v} x1={a[0]} y1={a[1]} x2={c[0]} y2={c[1]} stroke={INK} strokeWidth={v % 5 === 0 ? 5 : 3} opacity={0.75} />;
        })}
        {[0, 5, 10, 15].map((v) => {
          const t = dPt(v, DIAL.r + 78);
          return (
            <text key={v} x={t[0]} y={t[1] + 12} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={32} fill={INK} opacity={0.7} letterSpacing={2}>
              {v}%
            </text>
          );
        })}
        <text x={DIAL.cx} y={DIAL.cy - 150} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} opacity={0.6} letterSpacing={5}>
          CHANCE PER DECADE
        </text>
        {/* the flags */}
        <g opacity={ramp(f, one - 2, one + 8)} transform={`translate(${F1[0]} ${F1[1]}) scale(${pulse})`}>
          <text x={-8} y={-4} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={40} fill={GIC} letterSpacing={2} stroke={OUT} strokeWidth={7} paintOrder="stroke">
            ABOUT 1%
          </text>
        </g>
        <g opacity={ramp(f, tw - 2, tw + 8)} transform={`translate(${F12[0]} ${F12[1]}) scale(${pulse})`}>
          <text x={8} y={0} textAnchor="start" fontFamily={MONO} fontWeight={600} fontSize={40} fill={GIC} letterSpacing={2} stroke={OUT} strokeWidth={7} paintOrder="stroke">
            ABOUT 12%
          </text>
        </g>
        {flag > 0.01
          ? [1, 12].map((v) => {
              const a = dPt(v, DIAL.r - 40);
              const c = dPt(v, DIAL.r + 52);
              return <line key={v} x1={a[0]} y1={a[1]} x2={c[0]} y2={c[1]} stroke="#fff" strokeWidth={7} strokeLinecap="round" opacity={flag} />;
            })
          : null}
        {zp > 0.01 ? <circle cx={Z[0]} cy={Z[1]} r={46 + 4 * Math.sin(f / 5)} fill="none" stroke="#ff8a7a" strokeWidth={6} strokeDasharray="10 8" opacity={zp} /> : null}
        {/* needle */}
        <g opacity={band}>
          <line x1={DIAL.cx} y1={DIAL.cy} x2={N[0]} y2={N[1]} stroke="#fff" strokeWidth={9} strokeLinecap="round" />
          <line x1={DIAL.cx} y1={DIAL.cy} x2={N[0]} y2={N[1]} stroke={OUT} strokeWidth={13} strokeLinecap="round" opacity={0.25} />
        </g>
        <circle cx={DIAL.cx} cy={DIAL.cy} r={22} fill={INK} stroke={OUT} strokeWidth={5} />
        <text x={DIAL.cx} y={DIAL.cy - 190} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={150} fill={INK} opacity={0.5 * (1 - ramp(f, one - 12, one))}>
          ?
        </text>
      </Svg>
      <TagAt text="NEITHER END IS ZERO" a={nz - 2} x={960} y={668} anchor="center" size={40} color="#ff8a7a" />
      <TagAt text="ESTIMATES: ABOUT 1% TO 12% PER DECADE" a={per - 4} x={960} y={588} anchor="center" size={40} />
    </Navy>
  );
};

/** Shots of part E (see shots/index.ts). */
export const SHOTS_E: Record<number, React.FC> = {
  92: Shot92,
  93: Shot93,
  94: Shot94,
  95: Shot95,
  96: Shot96,
  97: Shot97,
  98: Shot98,
  99: Shot99,
  100: Shot100,
  101: Shot101,
  102: Shot102,
  103: Shot103,
  104: Shot104,
  105: Shot105,
  106: Shot106,
  107: Shot107,
  108: Shot108,
  109: Shot109,
  110: Shot110,
  111: Shot111,
  112: Shot112,
  113: Shot113,
};
