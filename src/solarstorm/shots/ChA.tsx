import { Line as Line3 } from "@react-three/drei";
import { geoAzimuthalEquidistant, geoPath } from "d3-geo";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { feature } from "topojson-client";
import land110 from "world-atlas/land-110m.json";
import { toScreen } from "../../gimli/three/World";
import { colors } from "../theme";
import { AuroraRing, Cloud, Earth, FieldLines, flareSite, mul, norm, SpaceCanvas, spinFor, Stars, Sun } from "../three/Space";
import type { V3 } from "../three/Space";
import { at, beatAt, ramp, shotLen, Typewriter } from "./common";
import {
  Cap,
  CloudIcon,
  Console,
  Envelope,
  GIC,
  HelmetIcon,
  INK,
  Layer,
  mono,
  Navy,
  OUT,
  PlaneIcon,
  PostMortem,
  QUEBEC,
  RadioIcon,
  REAL,
  RealBg,
  RealFrame,
  RealTag,
  RED,
  SatIcon,
  ScenarioClock,
  SCN,
  serif,
  Svg,
  T,
  Track,
  TRACK,
  TractorIcon,
  trackX,
  TagAt,
} from "./kit";
import type { Lane } from "./kit";

/*
 * Part A: shots 1–23. "Tomorrow, a little after ten" (1–8, the title card at 8) and "Three things leave the Sun" (9–23).
 * SCENARIO shots (1–5) carry the clock; REAL shots (6, 17, first half of 18) carry the gold tag and frame;
 * the explainer shots (9–16, 19–23) carry neither.
 */

const PROTON = "#ff9d6b";
const lin = (x: number) => x;
const SPACE_BG = "#05070f";

// ---------------------------------------------------------------------
// Small shared pieces
// ---------------------------------------------------------------------

/** A clock box as on the Track lanes, but with its own opacity (SVG). */
const ClockBox: React.FC<{ x: number; y: number; text: string; color?: string; p?: number; w?: number }> = ({ x, y, text, color = "#ffffff", p = 1, w = 192 }) => (
  <g opacity={p}>
    <rect x={x - w / 2} y={y} width={w} height={46} rx={6} fill="#05080d" stroke={color} strokeWidth={3} />
    <text x={x} y={y + 34} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={color} letterSpacing={2}>
      {text}
    </text>
  </g>
);

/** The heading over the three-lane strip. */
const StripTitle: React.FC<{ p?: number; text?: string }> = ({ p = 1, text = "THREE DELIVERIES" }) => (
  <text x={960} y={250} textAnchor="middle" fontFamily="EB Garamond" fontWeight={700} fontSize={70} fill={INK} letterSpacing={4} opacity={p}>
    {text}
  </text>
);

/** Extra words on a lane's label row (to the right of the lane's own label). */
const LaneNote: React.FC<{ lane: 0 | 1 | 2; x?: number; p?: number; color?: string; size?: number; children: React.ReactNode }> = ({ lane, x = 700, p = 1, color = INK, size = 30, children }) => (
  <text x={x} y={TRACK.y[lane] - 54} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={size} fill={color} letterSpacing={3} opacity={p}>
    {children}
  </text>
);

const LANE_LABELS = ["1 · LIGHT", "2 · RADIATION", "3 · THE CLOUD"];
/** Lanes as they stand once a delivery has been explained (complete and dimmed). */
const doneLane = (i: number, dim = 1): Lane => (i === 0 ? { label: LANE_LABELS[0], u: 1, dim } : i === 1 ? { label: LANE_LABELS[1], u: 1, dim } : { label: LANE_LABELS[2], dim });

/** The Sun close-up camera of the opening (shots 1 and 3). k = 0..1 along the slow push-in. */
const sunCam = (k: number) => ({ position: [-9 - 0.6 * k, 2, 35 - 2.2 * k] as V3, target: [-7, 0, 0] as V3, fov: 40 });
const sunSpin = (k: number) => 0.28 + 0.08 * k;
/** A camera that sees the lifting cloud side-on (it travels to screen right). g = 0..1 slow drift. */
const sideCam = (spin: number, d: number, dist: number, up = 0) => {
  const dir = norm(flareSite(10, spin));
  const h = norm([dir[0], 0, dir[2]]);
  const c = mul(dir, d * 0.58);
  c[1] += up;
  return { position: [c[0] - h[2] * dist, c[1] + 5, c[2] + h[0] * dist] as V3, target: c, fov: 40 };
};

/** A soft white bloom at a screen point (the flare seen by the camera). */
const Bloom: React.FC<{ x: number; y: number; o: number; r?: number }> = ({ x, y, o, r = 260 }) =>
  o > 0.01 ? <div style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: r, background: "radial-gradient(circle, rgba(255,250,235,0.95) 0%, rgba(255,236,180,0.45) 22%, rgba(255,220,150,0) 68%)", opacity: o, mixBlendMode: "screen" }} /> : null;

// =====================================================================
// Tomorrow, a little after ten
// =====================================================================

/** 1: the Sun fills the right of frame; a patch by the sunspot group flashes white. The clock appears. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const k = f / 430;
  const fl = at(1, "S1:flashes");
  const flash = ramp(f, fl, fl + 7) * (1 - 0.3 * ramp(f, fl + 12, fl + 40));
  const cam = sunCam(k);
  const spin = sunSpin(k);
  const site = toScreen(cam, flareSite(10, spin));
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 12) }}>
      <SpaceCanvas camera={cam} sun={[0, 0, 1]} bg={SPACE_BG}>
        <Stars />
        <Sun flash={flash} t={f / 30} spin={spin} />
      </SpaceCanvas>
      <Bloom x={site[0]} y={site[1]} o={flash * (0.75 + 0.1 * Math.sin(f / 4))} />
      <ScenarioClock day="TOMORROW" time="10:04 a.m." tplus="T+0:00" a={at(1, "S1:little")} />
    </AbsoluteFill>
  );
};

/** 2: the strip: a white line runs Sun to Earth with a minute counter; a radio icon over the day side goes quiet. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const u = ramp(f, 3, 31, 0, 1, lin);
  const min = Math.round(8 * u);
  const x = trackX(u);
  const radioOn = ramp(f, 24, 34);
  const off = ramp(f, at(2, "S2:quiet"), at(2, "S2:quiet") + 22);
  const pulse = 0.5 + 0.5 * Math.sin(f / 6);
  return (
    <Navy>
      <Track lanes={[]} frame={f} flash={0.55 - 0.25 * ramp(f, 0, 60)}>
        <line x1={TRACK.x0} x2={TRACK.x1} y1={540} y2={540} stroke="rgba(233,241,251,0.22)" strokeWidth={4} strokeDasharray="4 14" strokeLinecap="round" />
        <line x1={TRACK.x0} x2={x} y1={540} y2={540} stroke="#fff" strokeWidth={7} strokeLinecap="round" />
        <line x1={Math.max(TRACK.x0, x - 150)} x2={x} y1={540} y2={540} stroke="#fff" strokeWidth={15} strokeLinecap="round" opacity={0.25 + 0.15 * pulse} />
        <ClockBox x={Math.min(x, 1560)} y={566} text={`${min} MIN`} />
        <g opacity={radioOn}>
          <RadioIcon x={1690} y={392} s={1.5} off={off} color={off > 0.5 ? "#8b93a8" : INK} />
          <g opacity={off} stroke={RED} strokeWidth={9} strokeLinecap="round">
            <line x1={1650} y1={330} x2={1730} y2={430} />
            <line x1={1730} y1={330} x2={1650} y2={430} />
          </g>
        </g>
      </Track>
      <ScenarioClock day="TOMORROW" time={`10:${String(4 + min).padStart(2, "0")} a.m.`} tplus={`T+0:0${min}`} a={-20} />
      <Cap text="8 MINUTES LATER" a={at(2, "S2:Eight") + 4} y={70} color={INK} />
      <Cap text="RADIO BLACKOUT, DAYLIGHT SIDE" a={at(2, "S2:radios")} y={170} red size={38} />
    </Navy>
  );
};

/** The cloud as it lifts off the flare site (shots 3 and 4 share the path). d = distance from the Sun's center. */
const LiftCloud: React.FC<{ spin: number; d: number; scale: number; o: number; t: number }> = ({ spin, d, scale, o, t }) => {
  const dir = norm(flareSite(10, spin));
  return <Cloud position={mul(dir, d)} lookDir={dir} scale={scale} opacity={o} t={t} loops={0.4} />;
};

/** 3: back on the Sun: behind the flash, the cloud lifts off the surface and expands toward the camera. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(3);
  const k = (shotLen(1) + f) / 430;
  const pb = ramp(f, 0, L, 0, 1, lin);
  const cam = { position: [-3 + 3 * pb, 2, 40 + 5 * pb] as V3, target: [-2 + 5 * pb, 0, 0] as V3, fov: 40 };
  const spin = sunSpin(k);
  const flash = 0.7 - 0.35 * ramp(f, 0, 90);
  const a = at(3, "S4:real") - 4;
  const g = ramp(f, a, L + 10, 0, 1, lin);
  const site = toScreen(cam, flareSite(10, spin));
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={[0, 0, 1]} bg={SPACE_BG}>
        <Stars />
        <Sun flash={flash} t={(shotLen(1) + f) / 30} spin={spin} />
        {f > a ? <LiftCloud spin={spin} d={10.5 + 7 * g} scale={0.6 + 5 * g} o={ramp(f, a, a + 16)} t={f / 12} /> : null}
      </SpaceCanvas>
      <Bloom x={site[0]} y={site[1]} o={flash * (0.75 + 0.1 * Math.sin(f / 4))} />
      <ScenarioClock day="TOMORROW" time="10:04 a.m." tplus="T+0:00" a={-20} />
      <Cap text="THE WARNING SHOT" a={at(3, "S3:warning")} y={70} out={at(3, "S4:real") - 6} />
      <Cap text="THE REAL PROBLEM" a={at(3, "S4:real")} y={70} color={GIC} />
    </AbsoluteFill>
  );
};

/** 4: the cloud, wide, leaving the Sun, with a data box; then the strip with the cloud on its lane and a countdown. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(4);
  const b = beatAt(4, 0);
  const spin = sunSpin(1);
  const g = ramp(f, -10, b + 14, 0, 1, lin);
  const cam = sideCam(spin, 17.5 + 20 * g, 48 + 18 * g, 2.5);
  const x3 = ramp(f, b, b + 14);
  const a1 = at(4, "S5:billions");
  const a2 = at(4, "S5:five");
  const mph = ramp(f, a2, a2 + 22);
  const u = 0.05 + 0.07 * ramp(f, b, L, 0, 1, lin);
  const cx = trackX(u);
  return (
    <AbsoluteFill style={{ background: SPACE_BG }}>
      <Layer o={1 - x3}>
        <SpaceCanvas camera={cam} sun={[0, 0, 1]} bg={SPACE_BG}>
          <Stars />
          <Sun flash={0.3} t={f / 30} spin={spin} />
          <LiftCloud spin={spin} d={17.5 + 20 * g} scale={5.6 + 8 * g} o={1} t={f / 12} />
        </SpaceCanvas>
        <div style={{ position: "absolute", left: 580, top: 64, width: 560, background: "rgba(3,8,20,0.86)", border: `3px solid ${GIC}`, padding: "16px 28px 18px", boxSizing: "border-box", opacity: ramp(f, a1 - 8, a1 + 2) }}>
          <div style={{ ...mono, fontSize: 26, letterSpacing: 5, color: INK, opacity: 0.8 }}>THE CLOUD · CHARGED GAS</div>
          <div style={{ ...mono, fontSize: 44, letterSpacing: 2, color: GIC, marginTop: 6, opacity: ramp(f, a1, a1 + 8), whiteSpace: "nowrap" }}>BILLIONS OF TONS</div>
          <div style={{ ...mono, fontSize: 44, letterSpacing: 2, color: "#ffffff", marginTop: 2, opacity: ramp(f, a2, a2 + 8), whiteSpace: "nowrap" }}>{mph >= 1 ? "5" : (5 * mph).toFixed(1)} MILLION MPH</div>
        </div>
      </Layer>
      <Layer o={x3}>
        <Navy>
          <Track lanes={[null, null, { label: "THE CLOUD" }]} frame={f}>
            <CloudIcon x={cx} y={TRACK.y[2] + 8} s={1.05} />
            <ClockBox x={cx + 30} y={TRACK.y[2] + 62} text="~18 HOURS" color={GIC} p={ramp(f, at(4, "S6:eighteen"), at(4, "S6:eighteen") + 8)} w={210} />
            <g transform="translate(140 0)"><StripTitle p={ramp(f, at(4, "S6:about"), at(4, "S6:about") + 10)} text="ARRIVAL IN ~18 HOURS" /></g>
            {[0, 1, 2, 3, 4].map((i) => (
              <path key={i} d={`M ${cx + 110 + i * 58} ${TRACK.y[2] - 16} l 18 16 l -18 16`} fill="none" stroke={GIC} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" opacity={ramp(f, b + 10, b + 20) * (0.25 + 0.6 * Math.max(0, Math.sin(f / 5 - i * 0.9)))} />
            ))}
          </Track>
        </Navy>
      </Layer>
      <ScenarioClock day="TOMORROW" time="10:04 a.m." tplus="T+0:00" a={-20} />
    </AbsoluteFill>
  );
};

const YEARS = ["1859", "1989", "2003", "2012", "2022", "2024"];

/** 5: the SCENARIO tag grows to fill a card; a row of empty gold REAL tags fills with years. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(5, 0);
  const p = ramp(f, 0, 22);
  const s = 1 + 2.5 * p;
  const tagW = 204;
  const a2 = at(5, "S7:hasn't");
  const a3 = at(5, "S8:already");
  const step = (a3 - 8 - (b + 4)) / 5;
  return (
    <Navy>
      <Layer o={1 - ramp(f, 0, 10)}>
        <ScenarioClock day="TOMORROW" time="10:04 a.m." tplus="T+0:00" a={-20} />
      </Layer>
      <div style={{ position: "absolute", left: 70 + (960 - (tagW * s) / 2 - 70) * p, top: 60 + 70 * p, transformOrigin: "left top", scale: String(s), ...mono, fontSize: 26, letterSpacing: 6, color: "#06101f", background: SCN, padding: "4px 16px 3px", whiteSpace: "nowrap", boxShadow: `${3 * p}px ${4 * p}px 0 rgba(0,0,0,0.45)` }}>SCENARIO</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 296, textAlign: "center", ...serif, fontSize: 88, letterSpacing: 3, color: "#ffffff", opacity: ramp(f, a2, a2 + 10), translate: `0 ${(1 - ramp(f, a2, a2 + 10)) * 14}px` }}>THIS DAY HASN'T HAPPENED</div>
      {YEARS.map((y, i) => {
        const e = ramp(f, 34 + i * 4, 44 + i * 4);
        const q = ramp(f, b + 4 + i * step, b + 12 + i * step);
        const x = 960 + (i - 2.5) * 290;
        return (
          <div key={y} style={{ position: "absolute", left: x - 130, top: 456, width: 260, opacity: e, translate: `0 ${(1 - e) * 20}px`, scale: String(1 + 0.08 * Math.sin(Math.PI * q)), boxShadow: "8px 10px 0 rgba(0,0,0,0.45)" }}>
            <div style={{ ...mono, fontSize: 30, letterSpacing: 8, textAlign: "center", background: colors.ink, color: REAL, border: `3px solid ${REAL}`, padding: "5px 0 4px" }}>REAL</div>
            <div style={{ position: "relative", height: 96, border: `3px solid ${REAL}`, borderTop: "none", background: "rgba(232,193,90,0.10)" }}>
              <div style={{ position: "absolute", inset: 0, background: REAL, opacity: q }} />
              <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", ...mono, fontSize: 62, letterSpacing: 3, color: colors.ink, opacity: q }}>{y}</div>
            </div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 630, textAlign: "center", ...serif, fontSize: 84, letterSpacing: 3, color: REAL, opacity: ramp(f, a3, a3 + 10), translate: `0 ${(1 - ramp(f, a3, a3 + 10)) * 14}px` }}>EVERY STEP IN IT ALREADY HAS</div>
    </Navy>
  );
};

/** One of shot 6's three panels: a dark card with a REAL tag on its top edge and a line under the drawing. */
const RealPanel: React.FC<{ i: number; year: string; text: string; a: number; children: React.ReactNode }> = ({ i, year, text, a, children }) => {
  const f = useCurrentFrame();
  const x = 110 + i * 580;
  const p = ramp(f, a, a + 10);
  return (
    <>
      <div style={{ position: "absolute", left: x, top: 178, width: 540, height: 540, background: "rgba(10,12,20,0.72)", border: `3px solid rgba(232,193,90,${0.3 + 0.7 * p})`, boxSizing: "border-box", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)" }} />
      <Svg opacity={p}>
        <g transform={`translate(${x} 178)`}>{children}</g>
      </Svg>
      <div style={{ position: "absolute", left: x, top: 610, width: 540, height: 96, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", ...mono, fontSize: 30, letterSpacing: 3, lineHeight: 1.25, color: INK, opacity: p, padding: "0 30px", boxSizing: "border-box" }}>{text}</div>
      <RealTag year={year} a={a} x={x + 270} y={146} anchor="center" size={36} />
    </>
  );
};

const qc = (lon: number, lat: number): [number, number] => [270 + (lon + 68.5) * 11.6, 232 - (lat - 53.6) * 19.3];
const QC_PATH = QUEBEC.map(([lo, la], i) => `${i ? "L" : "M"}${qc(lo, la).map((v) => v.toFixed(1)).join(" ")}`).join(" ") + " Z";
const QC_LIGHTS: [number, number][] = [[-73.6, 45.6], [-71.3, 46.9], [-72.6, 46.4], [-75.6, 45.6], [-71.1, 48.4], [-68.5, 48.5], [-77.8, 48.3], [-66.4, 50.3], [-74.0, 46.2], [-72.0, 45.5]];

/** 6: three panels fill in on the words: a province going dark, satellites arcing down, a tractor's wavy row. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(6);
  const b1 = beatAt(6, 0);
  const b2 = beatAt(6, 1);
  const dark = ramp(f, at(6, "S9:under") - 4, at(6, "S9:minutes") + 8);
  const tr = ramp(f, b2 + 6, L - 4, 0, 1, lin);
  const wave = (x: number) => 196 + (x - 60) * 0.02 + Math.sin((x - 60) / 26) * (6 + (x - 60) * 0.085);
  const tx = 60 + 400 * tr;
  const rowD = Array.from({ length: Math.max(2, Math.round((tx - 60) / 6) + 1) }, (_, i) => {
    const x = Math.min(tx, 60 + i * 6);
    return `${i ? "L" : "M"}${x.toFixed(1)} ${wave(x).toFixed(1)}`;
  }).join(" ");
  return (
    <RealBg>
      <RealPanel i={0} year="1989" text="BLACKOUT IN UNDER 2 MINUTES" a={2}>
        <path d={QC_PATH} fill={`rgb(${Math.round(92 - 74 * dark)},${Math.round(84 - 66 * dark)},${Math.round(52 - 22 * dark)})`} stroke={REAL} strokeWidth={4} strokeLinejoin="round" />
        {QC_LIGHTS.map(([lo, la], i) => {
          const o = 1 - ramp(f, at(6, "S9:under") - 4 + i * 2.2, at(6, "S9:under") + 2 + i * 2.2);
          const [x, y] = qc(lo, la);
          return (
            <g key={i} opacity={o}>
              <circle cx={x} cy={y} r={i < 2 ? 15 : 10} fill={colors.window} opacity={0.3} />
              <circle cx={x} cy={y} r={i < 2 ? 7 : 4.5} fill="#ffe2a0" />
            </g>
          );
        })}
        <text x={410} y={112} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={INK} letterSpacing={5} opacity={0.75 * (0.6 + 0.4 * dark)}>
          QUÉBEC
        </text>
      </RealPanel>
      <RealPanel i={1} year="2022" text="SATELLITES LOST" a={b1}>
        <clipPath id="a6-p2">
          <rect x={4} y={40} width={532} height={390} />
        </clipPath>
        <g clipPath="url(#a6-p2)">
          <circle cx={270} cy={1010} r={640} fill="#2a66b0" stroke={OUT} strokeWidth={5} />
          <circle cx={270} cy={1010} r={664} fill="none" stroke="#7fd3ff" strokeWidth={10} opacity={0.3} />
          <path d="M 60 150 Q 270 80 480 150" fill="none" stroke="rgba(233,241,251,0.3)" strokeWidth={3} strokeDasharray="6 10" />
          {[0, 1, 2, 3].map((i) => {
            const q = ramp(f, b1 + 14 + i * 9, b1 + 70 + i * 11, 0, 1, lin);
            const x0 = 90 + i * 112;
            const y0 = 140 - 34 * Math.sin((Math.PI * (x0 - 60)) / 420);
            const x = x0 + 50 * q;
            const y = y0 + 196 * q * q;
            return (
              <g key={i}>
                <path d={`M ${x0} ${y0} Q ${x0 + 28} ${y0 + 10} ${x} ${y}`} fill="none" stroke="#ff8a3a" strokeWidth={5} strokeLinecap="round" opacity={0.75 * q} strokeDasharray="3 9" />
                <circle cx={x} cy={y} r={20 * q} fill="#ff8a3a" opacity={0.5 * q * (0.7 + 0.3 * Math.sin(f / 3 + i))} />
                <SatIcon x={x} y={y} s={0.62} rot={-12 + 50 * q} p={1 - 0.72 * q} dead={q > 0.45 ? 1 : 0} />
              </g>
            );
          })}
        </g>
      </RealPanel>
      <RealPanel i={2} year="2024" text="TRACTORS OFF COURSE" a={b2}>
        <rect x={24} y={60} width={492} height={356} fill="#3a3122" stroke="#6b5a36" strokeWidth={3} />
        {[0, 1, 2, 3, 4, 5, 6].map((i) => (
          <line key={i} x1={40} x2={500} y1={92 + i * 50 + (i >= 2 ? 6 : 0)} y2={92 + i * 50 + (i >= 2 ? 6 : 0) + 9} stroke={i === 2 ? "transparent" : "#8a7a48"} strokeWidth={5} strokeDasharray="14 8" opacity={0.8} />
        ))}
        <path d={rowD} fill="none" stroke="#e2c86a" strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="14 8" />
        <TractorIcon x={tx + 26} y={wave(tx) - 24} s={0.78} rot={Math.atan(Math.cos((tx - 60) / 26) * (6 + (tx - 60) * 0.085) / 26) * 50} />
      </RealPanel>
      <RealFrame a={-20} />
    </RealBg>
  );
};

/** 7: a blank incident form headed PRE-MORTEM; a pen writes the event and the date. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const a1 = at(7, "S12:failure") - 4;
  const a2 = at(7, "S12:before") - 4;
  const p1 = ramp(f, a1, a1 + 26, 0, 1, lin);
  const p2 = ramp(f, a2, a2 + 16, 0, 1, lin);
  const W1 = 452;
  const W2 = 262;
  const writing = p1 > 0 && p1 < 1 ? 1 : p2 > 0 && p2 < 1 ? 1 : 0;
  const px = p2 > 0 ? 826 + W2 * p2 : 826 + W1 * p1;
  const py = (p2 > 0 ? 449 : 372) + (writing ? 5 * Math.sin(f * 1.9) : 0);
  const penIn = ramp(f, a1 - 12, a1 - 2) * (1 - ramp(f, a2 + 22, a2 + 34));
  const lift = (1 - penIn) * 60 + (p1 >= 1 && p2 <= 0 ? 22 * Math.sin(Math.PI * ramp(f, a1 + 26, a2)) : 0);
  return (
    <Navy>
      <PostMortem
        title="PRE-MORTEM"
        y={430}
        p={ramp(f, 0, 10)}
        underline={ramp(f, 6, 26)}
        fields={[
          { label: "EVENT", value: "SOLAR SUPERSTORM", p: (W1 / 1168) * p1 },
          { label: "DATE", value: "TOMORROW", p: (W2 / 1168) * p2 },
          { label: "WHAT FAILED" },
          { label: "WHAT WE'D FIX" },
        ]}
      />
      <Svg opacity={penIn}>
        <g transform={`translate(${px + lift * 0.5} ${py - lift}) rotate(34)`}>
          <path d="M 0 0 L -9 -26 L 9 -26 Z" fill="#2a2d36" stroke={OUT} strokeWidth={3} strokeLinejoin="round" />
          <rect x={-11} y={-218} width={22} height={192} rx={5} fill="#1d3a8a" stroke={OUT} strokeWidth={4} />
          <rect x={-11} y={-62} width={22} height={14} fill="#c9bd99" stroke={OUT} strokeWidth={3} />
          <rect x={-14} y={-232} width={28} height={22} rx={6} fill="#16233f" stroke={OUT} strokeWidth={4} />
        </g>
      </Svg>
      <Cap text="A FAILURE WE CAN STUDY FIRST" a={at(7, "S12:study")} y={62} />
    </Navy>
  );
};

/** 8: the title card over the Sun's limb (holds 2 s of music after the narration). */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(8);
  const k = f / L;
  const p = ramp(f, 8, 26);
  const p2 = ramp(f, 22, 40);
  return (
    <AbsoluteFill style={{ background: SPACE_BG, opacity: ramp(f, 0, 10) }}>
      <SpaceCanvas camera={{ position: [0.6 * k, 14.2 - 0.5 * k, 30 - 1.2 * k], target: [0, 13.4 - 0.5 * k, 0], fov: 40 }} sun={[0, 0, 1]} bg={SPACE_BG}>
        <Stars />
        <Sun flash={0.12 + 0.05 * Math.sin(f / 9)} t={f / 30} spin={-0.35 + 0.1 * k} />
      </SpaceCanvas>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,7,15,0.55) 0%, rgba(5,7,15,0.15) 55%, rgba(5,7,15,0) 75%)" }} />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 150, textAlign: "center", color: "#ffffff", ...serif, textShadow: "0 6px 0 rgba(0,0,0,0.55), 0 0 40px rgba(5,7,15,0.9)" }}>
        <div style={{ fontSize: 70, letterSpacing: 16, color: colors.sun, opacity: p, translate: `0 ${(1 - p) * 16}px` }}>WHAT IF</div>
        <div style={{ fontSize: 138, letterSpacing: 6, lineHeight: 1.05, marginTop: 4, opacity: p, scale: String(0.96 + 0.04 * p) }}>A SOLAR SUPERSTORM</div>
        <div style={{ fontSize: 138, letterSpacing: 6, lineHeight: 1.05, opacity: p2, scale: String(0.96 + 0.04 * p2) }}>HIT TOMORROW?</div>
        <div style={{ width: 520 * p2, height: 7, background: colors.sun, margin: "22px auto 0", borderRadius: 4 }} />
      </div>
    </AbsoluteFill>
  );
};

// =====================================================================
// Three things leave the Sun
// =====================================================================

/** 9: the strip, headed THREE DELIVERIES: three empty lanes from Sun to Earth. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(9, "S14:three");
  const a2 = at(9, "S14:three#2");
  const o = (i: number) => ramp(f, a + i * 9, a + 10 + i * 9);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: ramp(f, 0, 10) }}>
        <Track frame={f} flash={0.12 + 0.08 * Math.sin(f / 10)} lanes={[0, 1, 2].map((i) => ({ label: LANE_LABELS[i], o: o(i) }))}>
          <StripTitle p={ramp(f, a, a + 10)} />
          {[0, 1, 2].map((i) => {
            const s = ramp(f, a2 + i * 6, a2 + 26 + i * 6, 0, 1, lin);
            return s > 0 && s < 1 ? <circle key={i} cx={trackX(s)} cy={TRACK.y[i]} r={9} fill={["#ffffff", PROTON, GIC][i]} opacity={Math.sin(Math.PI * s)} /> : null;
          })}
        </Track>
      </AbsoluteFill>
    </Navy>
  );
};

/** 10: lane 1 lights: the flare's X-rays cross at the speed of light; the lane's clock stops at 8 minutes. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(10, 0);
  const dim = ramp(f, at(10, "S15:light") - 14, at(10, "S15:light"));
  const aF = at(10, "S16:flare");
  const aX = at(10, "S16:X-rays");
  const flash = 0.42 * ramp(f, aF, aF + 6) * (1 - 0.6 * ramp(f, aF + 14, aF + 60)) + 0.1;
  const a = at(10, "S16:gets");
  const u = ramp(f, a, b - 6, 0, 1, lin);
  const x = trackX(u);
  const stop = ramp(f, b, b + 8);
  return (
    <Navy>
      <Track frame={f} flash={flash} lanes={[{ label: LANE_LABELS[0], u: f >= a ? u : undefined }, { label: LANE_LABELS[1], dim }, { label: LANE_LABELS[2], dim }]}>
        <StripTitle />
        <LaneNote lane={0}>
          <tspan opacity={ramp(f, aF, aF + 8)}>THE FLARE:</tspan>
          <tspan opacity={ramp(f, aX, aX + 8)}> X-RAYS</tspan>
        </LaneNote>
        <ClockBox x={Math.min(x, 1560)} y={TRACK.y[0] + 22} text={`${Math.round(8 * u)} MIN`} p={ramp(f, a, a + 6)} />
        <LaneNote lane={0} x={1150} p={stop} size={40} color="#ffffff">
          8 MINUTES
        </LaneNote>
        <rect x={1560 - 104} y={TRACK.y[0] + 14} width={208} height={62} rx={9} fill="none" stroke="#ffffff" strokeWidth={4} opacity={stop * (0.55 + 0.35 * Math.sin(f / 5))} />
      </Track>
    </Navy>
  );
};

/** 11: a warning envelope leaves the Sun with the light and arrives beside it: too late. */
const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const aW = at(11, "S18:warn");
  const go = at(11, "S18:warning") - 6;
  const arr = at(11, "S18:speed") + 4;
  const u = ramp(f, go, arr, 0, 1, lin);
  const x = trackX(u);
  const y = TRACK.y[0];
  const eIn = ramp(f, aW, aW + 10);
  const late = ramp(f, arr, arr + 8);
  return (
    <Navy>
      <Track frame={f} flash={0.25 + 0.5 * ramp(f, go - 8, go) * (1 - ramp(f, go + 4, go + 30))} lanes={[{ label: LANE_LABELS[0], u: 1 }, { label: LANE_LABELS[1], dim: 1 }, { label: LANE_LABELS[2], dim: 1 }]}>
        <StripTitle />
        <LaneNote lane={0}>THE FLARE: X-RAYS</LaneNote>
        <LaneNote lane={0} x={1150} size={40} color="#ffffff">
          8 MINUTES
        </LaneNote>
        <ClockBox x={1560} y={y + 22} text="8 MIN" p={1 - ramp(f, 0, 12)} />
        <rect x={1560 - 104} y={y + 14} width={208} height={62} rx={9} fill="none" stroke="#ffffff" strokeWidth={4} opacity={(1 - ramp(f, 0, 12)) * (0.55 + 0.35 * Math.sin((f + shotLen(10)) / 5))} />
        {u > 0 && u < 1 ? (
          <g>
            <line x1={Math.max(TRACK.x0, x - 190)} x2={x} y1={y} y2={y} stroke="#fff" strokeWidth={19} strokeLinecap="round" opacity={0.5} />
            <circle cx={x} cy={y} r={15} fill="#fff" />
          </g>
        ) : null}
        <Envelope x={Math.max(x, TRACK.x0 + 10) - 6} y={y + 66} s={0.8} p={eIn} />
        <g opacity={late}>
          <T x={trackX(1) - 70} y={y + 80} size={34} color={RED} anchor="end">
            TOO LATE
          </T>
        </g>
      </Track>
      <Cap text="NO WARNING POSSIBLE" a={at(11, "S18:same")} y={62} red />
    </Navy>
  );
};

/** 12: lane 2 lights: a stream of fast protons follows a curved path to Earth, within the hour. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(12);
  const sw = ramp(f, at(12, "S19:radiation") - 14, at(12, "S19:radiation"));
  const a = at(12, "S20:Fast");
  const u = ramp(f, a, L - 6, 0, 1, lin);
  const aP = at(12, "S20:protons");
  const aH = at(12, "S20:within");
  const gone = 1 - ramp(f, 0, 10);
  return (
    <Navy>
      <Track frame={f} flash={0.2} lanes={[{ label: LANE_LABELS[0], u: 1, dim: sw }, { label: LANE_LABELS[1], dim: 1 - sw, u: f >= a ? u : undefined }, { label: LANE_LABELS[2], dim: 1 }]}>
        <StripTitle />
        <g opacity={1 - 0.65 * sw}>
          <LaneNote lane={0}>THE FLARE: X-RAYS</LaneNote>
          <LaneNote lane={0} x={1150} size={40} color="#ffffff">
            8 MINUTES
          </LaneNote>
        </g>
        <Envelope x={trackX(1) - 6} y={TRACK.y[0] + 66} s={0.8} p={gone} />
        <g opacity={gone}>
          <T x={trackX(1) - 70} y={TRACK.y[0] + 80} size={34} color={RED} anchor="end">
            TOO LATE
          </T>
        </g>
        <LaneNote lane={1} p={ramp(f, aP, aP + 8)}>
          FAST PROTONS
        </LaneNote>
        <LaneNote lane={1} x={1150} p={ramp(f, aH, aH + 8)} size={40} color={PROTON}>
          WITHIN THE HOUR
        </LaneNote>
      </Track>
      <Cap text="NO WARNING POSSIBLE" a={-20} out={0} y={62} red />
    </Navy>
  );
};

/** North-polar map (land to 42° N) as an SVG path centered on 0,0 with radius r. */
const usePolar = (r: number) =>
  useMemo(() => {
    const topo = land110 as unknown as Parameters<typeof feature>[0];
    const land = feature(topo, (topo as unknown as { objects: { land: Parameters<typeof feature>[1] } }).objects.land);
    const proj = geoAzimuthalEquidistant().rotate([96, -90]).scale(r / ((48 * Math.PI) / 180)).translate([0, 0]).clipAngle(48);
    return geoPath(proj)(land as never) ?? "";
  }, [r]);

/** 13: three icons light in turn: an empty-visored helmet, a satellite, an airliner over a polar map. */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(13);
  const polar = usePolar(150);
  const as = [at(13, "S21:astronauts"), at(13, "S21:satellites"), at(13, "S21:flights")];
  const xs = [400, 960, 1520];
  const names = ["ASTRONAUTS", "SATELLITES", "POLAR FLIGHTS"];
  const fly = ramp(f, as[2], L + 30, 0, 1, lin);
  return (
    <Navy>
      <Svg opacity={ramp(f, 0, 10)}>
        {/* the protons, streaming across */}
        {Array.from({ length: 46 }, (_, i) => {
          const sp = 9 + ((i * 37) % 10);
          const x = ((i * 271 + f * sp) % 2200) - 140;
          const y = 130 + ((i * 163) % 640);
          return <circle key={i} cx={x} cy={y + 10 * Math.sin(x / 90 + i)} r={i % 5 === 0 ? 7 : 5} fill={PROTON} opacity={0.2 + 0.25 * ((i * 13) % 3) * 0.5} />;
        })}
        {xs.map((x, i) => {
          const p = ramp(f, as[i], as[i] + 10);
          return (
            <g key={i}>
              <circle cx={x} cy={420} r={170} fill="#0c1326" stroke={INK} strokeWidth={6} opacity={0.96} />
              <circle cx={x} cy={420} r={170} fill="none" stroke={PROTON} strokeWidth={9} opacity={p} />
              <circle cx={x} cy={420} r={184 + 6 * Math.sin(f / 7 + i)} fill="none" stroke={PROTON} strokeWidth={3} opacity={0.5 * p} />
              <text x={x} y={668} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} fill={INK} letterSpacing={4} opacity={p}>
                {names[i]}
              </text>
            </g>
          );
        })}
        <HelmetIcon x={400} y={416 + 5 * Math.sin(f / 16)} s={2.3} p={0.3 + 0.7 * ramp(f, as[0], as[0] + 10)} />
        <SatIcon x={960} y={420} s={2.5} rot={-14 + 4 * Math.sin(f / 20)} p={0.3 + 0.7 * ramp(f, as[1], as[1] + 10)} />
        <g opacity={0.3 + 0.7 * ramp(f, as[2], as[2] + 10)}>
          <clipPath id="a13-pol">
            <circle cx={1520} cy={420} r={150} />
          </clipPath>
          <circle cx={1520} cy={420} r={150} fill={colors.sea} />
          <g clipPath="url(#a13-pol)">
            <path d={polar} transform="translate(1520 420)" fill={colors.land} stroke={colors.landEdge} strokeWidth={2} strokeLinejoin="round" />
            {[50, 100].map((r) => (
              <circle key={r} cx={1520} cy={420} r={r} fill="none" stroke="rgba(233,241,251,0.2)" strokeWidth={2} />
            ))}
            <path d="M 1370 420 L 1670 420 M 1520 270 L 1520 570" stroke="rgba(233,241,251,0.2)" strokeWidth={2} />
            <path d="M 1440 540 Q 1500 410 1600 310" fill="none" stroke="#ffffff" strokeWidth={4} strokeDasharray="10 8" opacity={0.8} />
          </g>
          <PlaneIcon x={1440 + 160 * (0.25 + 0.5 * fly)} y={540 - 230 * (0.25 + 0.5 * fly) - 20 * Math.sin(Math.PI * (0.25 + 0.5 * fly))} s={0.8} rot={36} />
        </g>
      </Svg>
      <Cap text="2 · RADIATION" a={-20} y={62} color={PROTON} />
    </Navy>
  );
};

/** The side-on Sun camera of shots 4 and 14. */
const SIDE_SPIN = sunSpin(1);

/** 14: the cloud erupting in profile, huge against the disk; the label types on. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(14);
  const b = beatAt(14, 0);
  const g = ramp(f, -20, L + 20, 0, 1, lin);
  const cam = sideCam(SIDE_SPIN, 12 + 13 * g, 42 + 16 * g, 4.5);
  const dir = norm(flareSite(10, SIDE_SPIN));
  const d = 12 + 13 * g;
  const tip = toScreen(cam, mul(dir, d + 4.5 + 6.5 * g));
  const aC = at(14, "S24:cloud");
  const tx = Math.min(1660, tip[0] + 30);
  const ty = Math.max(270, tip[1] - 222);
  return (
    <AbsoluteFill style={{ background: SPACE_BG, opacity: ramp(f, 0, 8) }}>
      <SpaceCanvas camera={cam} sun={[0, 0, 1]} bg={SPACE_BG}>
        <Stars />
        <Sun flash={0.35 - 0.2 * g} t={f / 30} spin={SIDE_SPIN} />
        <LiftCloud spin={SIDE_SPIN} d={d} scale={4.5 + 6.5 * g} o={1} t={f / 12} />
      </SpaceCanvas>
      <Cap text="3 · THE BIG ONE" a={at(14, "S22:big")} y={62} color={GIC} />
      <div style={{ position: "absolute", left: 960, top: 162, translate: "-50% 0", background: "rgba(0,0,0,0.8)", border: "2px solid rgba(255,255,255,0.3)", padding: "12px 30px", opacity: ramp(f, b - 4, b + 4) }}>
        <Typewriter text="CORONAL MASS EJECTION" from={b + 2} perChar={1.5} style={{ fontSize: 50, letterSpacing: 4, color: "#ffffff" }} />
      </div>
      <Svg opacity={ramp(f, aC, aC + 8)}>
        <line x1={tx} y1={ty + 78} x2={tip[0] - 10} y2={Math.max(tip[1] - 40, ty + 110)} stroke={GIC} strokeWidth={5} strokeLinecap="round" />
      </Svg>
      <TagAt text="THE CLOUD" a={aC} x={tx} y={ty} anchor="center" color={GIC} size={44} />
    </AbsoluteFill>
  );
};

/** 15: close on the cloud: looped field lines inside the gold shell, an arrow marking its field. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(15);
  const g = f / L;
  const aM = at(15, "S25:own");
  const arrow = ramp(f, aM, aM + 16);
  const cam = { position: [3 - 5 * g, 4 + 1.5 * g, 43 - 3 * g] as V3, target: [3.5, -2.2, 0] as V3, fov: 40 };
  const roll = 0.6 + 0.1 * Math.sin(f / 40);
  const px = -3 + 3 * g;
  // the arrow's place in the scene: the cloud's own (0, 0, 0.68) after the roll about its travel axis (world X)
  const tip = toScreen(cam, [px + 6.8, 4.6 * Math.cos(roll) * arrow, 4.6 * Math.sin(roll) * arrow]);
  return (
    <AbsoluteFill style={{ background: SPACE_BG }}>
      <SpaceCanvas camera={cam} sun={[0, 0, 1]} bg={SPACE_BG}>
        <Stars />
        <group position={[px, 0, 0]} rotation={[roll, 0, 0]}>
          <Cloud lookDir={[1, 0, 0]} scale={10} t={f / 10} loops={0.75 + 0.25 * ramp(f, aM - 10, aM + 6)} dir="undecided" spin={0} arrow={0.001 + 1.25 * arrow} opacity={0.9} />
        </group>
      </SpaceCanvas>
      <Cap text="A PIECE OF THE SUN'S ATMOSPHERE" a={at(15, "S25:piece")} y={62} color={GIC} size={40} />
      <Cap text="ITS OWN MAGNETIC FIELD" a={aM} y={156} color="#ffffff" size={40} />
      <Svg opacity={ramp(f, aM + 10, aM + 20)}>
        <text x={tip[0] + 30} y={tip[1] + 4} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill="#ffffff" letterSpacing={3} stroke={OUT} strokeWidth={7} paintOrder="stroke">
          FIELD
        </text>
      </Svg>
    </AbsoluteFill>
  );
};

/** A cloud icon riding a lane with its own opacity and clock (SVG). */
const Rider: React.FC<{ u: number; y: number; p?: number; s?: number; clock?: string; clockP?: number; color?: string; w?: number }> = ({ u, y, p = 1, s = 1.05, clock, clockP = 1, color = GIC, w = 192 }) => (
  <g opacity={p}>
    <CloudIcon x={trackX(u)} y={y + 8} s={s} />
    {clock ? <ClockBox x={trackX(u)} y={y + 62} text={clock} color={color} p={clockP} w={w} /> : null}
  </g>
);

/** 16: lane 3: a slow cloud with a 2–3 day clock; then a fast one overtakes it. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(16);
  const b = beatAt(16, 0);
  const aT = at(16, "S26:two");
  const slow = 0.03 + 0.2 * ramp(f, -10, L + 10, 0, 1, lin);
  const aFast = at(16, "S27:fast");
  const fast = ramp(f, aFast, L + 14, 0, 0.96, lin);
  const aD = at(16, "S27:don't");
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: ramp(f, 0, 8) }}>
        <Track frame={f} flash={0.15} lanes={[doneLane(0), doneLane(1), { label: LANE_LABELS[2] }]}>
          <StripTitle />
          <Rider u={slow} y={TRACK.y[2]} p={0.62} s={0.9} clock="2–3 DAYS" clockP={ramp(f, aT, aT + 8)} color={INK} />
          <LaneNote lane={2} p={ramp(f, aT, aT + 8)}>
            USUALLY 2–3 DAYS
          </LaneNote>
          {f >= aFast ? <Rider u={fast} y={TRACK.y[2]} p={ramp(f, aFast, aFast + 8)} clock="UNDER A DAY" clockP={ramp(f, aD, aD + 8)} w={232} /> : null}
          <LaneNote lane={2} x={1090} p={ramp(f, b + 4, b + 12)} color={GIC}>
            THE FAST ONES: UNDER A DAY
          </LaneNote>
        </Track>
      </AbsoluteFill>
    </Navy>
  );
};

/** 17: an 1850s telescope projecting the Sun's disk onto a card; two white patches appear on the drawn sunspots. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const aY = at(17, "S28:1859");
  const aN = at(17, "S28:Richard");
  const aF = at(17, "S28:flare");
  const name = ramp(f, aN, aN + 14);
  const fl = ramp(f, aF, aF + 8);
  const glow = fl * (0.75 + 0.25 * Math.sin(f / 3.5));
  const sway = 0.4 * Math.sin(f / 50);
  const BR = "#b98a3c";
  const BRD = "#7a5a24";
  const WD = "#5b3d22";
  return (
    <RealBg>
      <Svg opacity={ramp(f, 0, 10)}>
        <defs>
          <radialGradient id="a17-g" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#ffffff" stopOpacity={1} />
            <stop offset="45%" stopColor="#fff3c4" stopOpacity={0.7} />
            <stop offset="100%" stopColor="#ffd27a" stopOpacity={0} />
          </radialGradient>
        </defs>
        {/* sunlight from a shutter at the upper left, into the objective */}
        <path d="M 60 170 L 130 110 L 352 284 L 312 348 Z" fill="#ffe9a8" opacity={0.13 + 0.03 * Math.sin(f / 23)} />
        {/* floor line */}
        <line x1={120} x2={1800} y1={846} y2={846} stroke="#6b5a36" strokeWidth={4} opacity={0.6} />
        {/* tripod */}
        <g transform="translate(-56 -38)" stroke={OUT} strokeWidth={5} strokeLinejoin="round" fill={WD}>
          <path d="M 642 432 L 500 884 L 528 884 L 664 452 Z" />
          <path d="M 668 432 L 812 884 L 784 884 L 652 452 Z" />
          <path d="M 648 440 L 640 884 L 668 884 L 664 440 Z" fill="#6f4c2c" />
          <rect x={626} y={404} width={60} height={44} rx={8} fill={BRD} />
        </g>
        {/* the tube */}
        <g transform={`translate(600 380) rotate(${14 + sway})`}>
          <rect x={-250} y={-34} width={470} height={68} rx={8} fill={BR} stroke={OUT} strokeWidth={5} />
          <rect x={-250} y={-34} width={470} height={20} rx={8} fill="#e0b862" opacity={0.55} />
          <rect x={-276} y={-42} width={40} height={84} rx={6} fill={BRD} stroke={OUT} strokeWidth={5} />
          {[-120, 40, 180].map((k) => (
            <rect key={k} x={k} y={-37} width={16} height={74} fill={BRD} stroke={OUT} strokeWidth={4} />
          ))}
          <rect x={220} y={-22} width={86} height={44} rx={4} fill="#d2a94e" stroke={OUT} strokeWidth={5} />
          <rect x={306} y={-14} width={30} height={28} rx={3} fill={BRD} stroke={OUT} strokeWidth={5} />
          <circle cx={262} cy={30} r={11} fill={BRD} stroke={OUT} strokeWidth={4} />
          {/* the rod that holds the card */}
          <path d="M 120 34 L 120 250 L 600 250" fill="none" stroke={BRD} strokeWidth={8} strokeLinecap="round" />
          {/* light from the eyepiece to the card */}
          <path d="M 336 -8 L 720 -196 L 720 196 L 336 8 Z" fill="#ffe9a8" opacity={0.2 + 0.04 * Math.sin(f / 17)} />
        {/* the card with the projected disk */}
        <g transform="translate(720 0)">
          <rect x={-250} y={-250} width={500} height={500} fill={colors.parchment} stroke={OUT} strokeWidth={5} />
          <rect x={-250} y={-250} width={500} height={500} fill="#000" opacity={0.08} />
          <circle r={200} fill="#f1dfa6" stroke="#3a3122" strokeWidth={4} />
          <circle r={200} fill="none" stroke="#3a3122" strokeWidth={2} strokeDasharray="3 9" transform="scale(1.04)" opacity={0.6} />
          {/* the sunspot group, after Carrington's sketch (pencil) */}
          <g transform="translate(8 -52) scale(0.9)" stroke="#2b2620" strokeLinejoin="round">
            <path d="M -150 -18 Q -128 -58 -84 -50 Q -40 -62 -12 -32 Q 6 -4 -22 22 Q -60 44 -104 30 Q -146 22 -150 -18 Z" fill="#b9ab8a" strokeWidth={3} />
            <path d="M -124 -14 Q -106 -40 -80 -28 Q -66 -8 -86 8 Q -112 16 -124 -14 Z" fill="#2b2620" strokeWidth={2} />
            <path d="M -62 -26 Q -40 -42 -26 -24 Q -22 -4 -42 2 Q -60 -4 -62 -26 Z" fill="#2b2620" strokeWidth={2} />
            <path d="M 34 -8 Q 60 -40 104 -28 Q 140 -12 132 22 Q 112 52 70 44 Q 34 36 34 -8 Z" fill="#b9ab8a" strokeWidth={3} />
            <path d="M 62 -6 Q 84 -24 104 -8 Q 110 14 88 22 Q 64 20 62 -6 Z" fill="#2b2620" strokeWidth={2} />
            <circle cx={8} cy={30} r={7} fill="#2b2620" />
            <circle cx={-170} cy={34} r={5} fill="#2b2620" />
            <circle cx={150} cy={-44} r={4} fill="#2b2620" />
            {/* the two patches of white light */}
            <g opacity={fl}>
              <ellipse cx={-52} cy={-58} rx={70} ry={48} fill="url(#a17-g)" opacity={glow} />
              <ellipse cx={72} cy={-44} rx={62} ry={44} fill="url(#a17-g)" opacity={glow} />
              <path d="M -84 -62 Q -62 -84 -30 -66 Q -20 -52 -40 -46 Q -66 -44 -84 -62 Z" fill="#ffffff" stroke="#d9641a" strokeWidth={4} />
              <path d="M 46 -52 Q 68 -66 96 -52 Q 100 -38 78 -34 Q 54 -36 46 -52 Z" fill="#ffffff" stroke="#d9641a" strokeWidth={4} />
            </g>
          </g>
          <text x={-232} y={234} fontFamily="EB Garamond" fontStyle="italic" fontWeight={600} fontSize={30} fill="#3a3122">
            Sept. 1, 1859
          </text>
        </g>
        </g>
        <g opacity={ramp(f, aF + 6, aF + 16)}>
          <T x={1400} y={190} size={32} color="#ffffff">
            TWO PATCHES OF WHITE LIGHT
          </T>
          <path d="M 1340 206 L 1296 372 M 1440 206 L 1414 412" stroke="#ffffff" strokeWidth={4} strokeLinecap="round" fill="none" />
        </g>
      </Svg>
      <RealTag
        year="SEPT 1, 1859"
        a={aY}
        text={
          <span style={{ display: "inline-block", overflow: "hidden", maxWidth: 420 * name, opacity: name, verticalAlign: "bottom", marginLeft: -18 * (1 - name) }}>RICHARD CARRINGTON</span>
        }
      />
      <RealFrame a={0} />
    </RealBg>
  );
};

/** 18: the strip with a distance bar and a clock: the 1859 cloud's crossing; then our cloud snaps onto the same lane. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(18);
  const b = beatAt(18, 0);
  const aC = at(18, "S29:crossed");
  const aH = at(18, "S29:hours");
  const u = ramp(f, aC, aH, 0, 1, lin);
  const aM = at(18, "S29:ninety-three");
  const aA = at(18, "S29:about");
  const ours = ramp(f, b + 2, b + 12);
  const sw = ramp(f, b - 4, b + 10);
  const y = TRACK.y[1];
  const uo = 0.1 + 0.05 * ramp(f, b, L, 0, 1, lin);
  const dP = ramp(f, aM - 6, aM + 12);
  return (
    <AbsoluteFill>
      <Navy />
      <Layer o={1 - sw}>
        <RealBg />
      </Layer>
      <Track frame={f} flash={0.12} lanes={[null, { o: 1 }, null]}>
        {/* the distance bar */}
        <g opacity={ramp(f, aM - 6, aM)}>
          <line x1={TRACK.x0} x2={TRACK.x0 + (TRACK.x1 - TRACK.x0) * dP} y1={404} y2={404} stroke={INK} strokeWidth={5} />
          <line x1={TRACK.x0} x2={TRACK.x0} y1={384} y2={424} stroke={INK} strokeWidth={5} />
          <line x1={TRACK.x1} x2={TRACK.x1} y1={384} y2={424} stroke={INK} strokeWidth={5} opacity={ramp(f, aM + 8, aM + 12)} />
        </g>
        <text x={985} y={372} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill="#ffffff" letterSpacing={3}>
          <tspan opacity={ramp(f, aM, aM + 8)}>93 MILLION MILES</tspan>
          <tspan opacity={ramp(f, aA, aA + 8)} fill={REAL}>
            {" "}
            IN ABOUT 17 HOURS
          </tspan>
        </text>
        <Rider u={u} y={y} p={ramp(f, aC - 8, aC) * (1 - 0.4 * sw)} clock={u >= 1 ? "~17 HOURS" : `${Math.round(17 * u)} HOURS`} clockP={ramp(f, aC, aC + 6)} color={REAL} w={214} />
        <g opacity={ramp(f, aH, aH + 8) * (1 - 0.4 * sw)}>
          <T x={trackX(1)} y={y - 78} size={30} color={REAL}>
            1859
          </T>
        </g>
        {/* ours */}
        <g opacity={ours} transform={`translate(${(1 - ours) * -40} 0)`}>
          <Rider u={uo} y={y} clock="~18 HOURS" w={214} />
          <rect x={trackX(uo) - 100} y={y - 128} width={200} height={40} fill={SCN} />
          <text x={trackX(uo)} y={y - 98} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill="#06101f" letterSpacing={6}>
            SCENARIO
          </text>
        </g>
        <g opacity={ramp(f, at(18, "S30:that"), at(18, "S30:that") + 8)}>
          <T x={trackX(uo) + 150} y={y - 96} size={44} color="#ffffff" anchor="start">
            OURS: THAT KIND
          </T>
        </g>
      </Track>
      <RealTag year="1859" text="THE CLOUD BEHIND THE FLARE" a={-20} out={b - 4} />
      <RealFrame p={1 - sw} />
    </AbsoluteFill>
  );
};

/** 19: a forecaster's desk (empty chair): a forecast card with one blank field. */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const rows: [string, string][] = [
    ["SPEED", "5 MILLION MPH"],
    ["ARRIVAL", "IN ~18 HOURS"],
    ["HOW BAD?", ""],
  ];
  const pulse = 0.5 + 0.5 * Math.sin(f / 4.5);
  const aB = at(19, "S31:part");
  return (
    <AbsoluteFill>
      <Console frame={f} cup>
        <g opacity={ramp(f, 2, 12)}>
          <rect x={520} y={160} width={880} height={392} fill={colors.parchment} stroke={OUT} strokeWidth={4} />
          <text x={560} y={226} fontFamily="EB Garamond" fontWeight={700} fontSize={56} fill={colors.ink} letterSpacing={2}>
            STORM FORECAST
          </text>
          <line x1={560} x2={1360} y1={244} y2={244} stroke={colors.ink} strokeWidth={3} />
          {rows.map(([k, v], i) => {
            const y = 316 + i * 84;
            const blank = i === 2;
            return (
              <g key={k}>
                <text x={560} y={y} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill="#5a4a30" letterSpacing={3}>
                  {k}
                </text>
                {blank ? (
                  <>
                    <rect x={850} y={y - 46} width={510} height={64} fill="#fff8e0" stroke={RED} strokeWidth={4 + 3 * pulse * ramp(f, aB, aB + 8)} strokeDasharray="14 9" strokeDashoffset={-f * 0.8} />
                    <text x={1105} y={y + 2} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={RED} opacity={ramp(f, aB, aB + 8) * (0.55 + 0.45 * pulse)}>
                      ?
                    </text>
                  </>
                ) : (
                  <>
                    <text x={850} y={y} fontFamily="EB Garamond" fontStyle="italic" fontWeight={700} fontSize={46} fill="#1d3a8a">
                      {v}
                    </text>
                    <path d={`M 1310 ${y - 16} l 14 14 l 26 -30`} fill="none" stroke="#2f8a4c" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
                  </>
                )}
                <line x1={560} x2={1360} y1={y + 26} y2={y + 26} stroke="rgba(26,26,26,0.3)" strokeWidth={2} />
              </g>
            );
          })}
        </g>
      </Console>
      <Cap text="THE PART FORECASTERS HATE" a={at(19, "S31:forecasters")} y={58} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// The cloud meets Earth's field (shots 20–22 share the scene)
// ---------------------------------------------------------------------

const APP_SUN: V3 = [-1, 0.12, 0.35];
const APP_LEN = () => shotLen(20) + shotLen(21) + shotLen(22);
const appCam = (g: number) => ({ position: [-23 + 5 * g, 9 - 1.5 * g, 76 - 3 * g] as V3, target: [-18 + 1.5 * g, 0, 0] as V3, fov: 40 });

/** Small gold beads moving along a curve (s = 0..1). */
const Beads: React.FC<{ curve: (s: number) => V3; n?: number; t: number; o: number; r?: number; color?: string; line?: boolean }> = ({ curve, n = 12, t, o, r = 0.42, color = colors.cloud, line = true }) => {
  const pts = useMemo(() => Array.from({ length: 41 }, (_, i) => curve(i / 40)), [curve]);
  if (o < 0.01) return null;
  return (
    <group>
      {line ? <Line3 points={pts} color={color} lineWidth={2.2} transparent opacity={0.45 * o} depthWrite={false} /> : null}
      {Array.from({ length: n }, (_, i) => {
        const s = (((i / n + t) % 1) + 1) % 1;
        return (
          <mesh key={i} position={curve(s)}>
            <sphereGeometry args={[r, 10, 8]} />
            <meshBasicMaterial color={color} transparent opacity={o * Math.min(1, Math.sin(Math.PI * s) * 2.2)} depthWrite={false} />
          </mesh>
        );
      })}
    </group>
  );
};

const bez = (a: V3, b: V3, c: V3) => (s: number): V3 => [0, 1, 2].map((k) => (1 - s) * (1 - s) * a[k] + 2 * s * (1 - s) * b[k] + s * s * c[k]) as V3;
/** Paths from the cloud's nose into the two poles (the field lines it connects to). */
const CONNECT = [-1, 1].flatMap((sg) => [-5, 0, 5].map((z) => bez([-27, sg * 3.5, z], [-13, sg * 24, z * 1.4], [-1.2 * sg, sg * 10.3, 0])));
/** Paths that drape around Earth's field and carry on downwind. */
const DRAPE = Array.from({ length: 8 }, (_, j) => {
  const ph = (j / 8) * Math.PI * 2 + 0.39;
  return (s: number): V3 => {
    const x = -62 + s * 104;
    const rr = 6 + 21 * Math.exp(-((x + 1) * (x + 1)) / (2 * 19 * 19));
    return [x, rr * Math.sin(ph), rr * Math.cos(ph)];
  };
});

const Approach: React.FC<{ g: number; f: number; cloudX: number; dir: "north" | "south" | "undecided"; spin?: number; shake?: number; connect?: number; drape?: number; cloudO?: number; children?: React.ReactNode }> = ({ g, f, cloudX, dir, spin = 0, shake = 0, connect = 0, drape = 0, cloudO = 1, children }) => {
  const t = f / 30;
  return (
    <AbsoluteFill style={{ background: SPACE_BG }}>
      <SpaceCanvas camera={appCam(g)} sun={APP_SUN} bg={SPACE_BG}>
        <Stars />
        <Earth spin={spinFor(-78) + g * 0.05} sun={APP_SUN} swell={0.7 * connect}>
          <AuroraRing lat={66 - 8 * connect} o={connect} t={t * 3} red={0.4} />
        </Earth>
        <FieldLines shake={shake} t={t} shells={[1.7, 2.5]} n={8} opacity={0.55} width={2} />
        <Cloud position={[cloudX, 0, 0]} lookDir={[1, 0, 0]} scale={9.5} t={f / 10} dir={dir} spin={spin} arrow={1.5} opacity={cloudO} />
        {CONNECT.map((c, i) => (
          <Beads key={i} curve={c} t={t * 0.55 + i * 0.13} o={connect} n={9} />
        ))}
        {DRAPE.map((c, i) => (
          <Beads key={i} curve={c} t={t * 0.3 + i * 0.21} o={drape} n={11} r={0.38} />
        ))}
      </SpaceCanvas>
      {children}
    </AbsoluteFill>
  );
};

/** 20: Earth with its field lines; the cloud approaching with its own field arrow spinning, undecided. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(20);
  const g = f / APP_LEN();
  const cloudX = -66 + 20 * ramp(f, 0, L, 0, 1, lin);
  const q = toScreen(appCam(g), [cloudX + 6.5, 13.5, 0]);
  const aW = at(20, "S32:which");
  const e = toScreen(appCam(g), [0, -13, 0]);
  return (
    <Approach g={g} f={f} cloudX={cloudX} dir="undecided" spin={f * 0.2}>
      <AbsoluteFill style={{ opacity: ramp(f, 0, 8) === 1 ? 1 : 1 }}>
        <div style={{ position: "absolute", left: q[0], top: q[1], translate: "-50% -50%", ...mono, fontSize: 120, color: "#ffffff", textShadow: `0 0 0 ${OUT}, 5px 6px 0 rgba(0,0,0,0.6)`, opacity: ramp(f, aW, aW + 8), scale: String(0.9 + 0.1 * Math.sin(f / 6)) }}>?</div>
        <div style={{ position: "absolute", left: e[0], top: e[1], translate: "-50% 0", ...mono, fontSize: 28, letterSpacing: 4, color: colors.ac, opacity: 0.9 * ramp(f, 4, 14), whiteSpace: "nowrap", textShadow: "3px 4px 0 rgba(0,0,0,0.7)" }}>EARTH'S MAGNETIC FIELD</div>
      </AbsoluteFill>
      <Cap text="WHICH WAY DOES ITS FIELD POINT?" a={aW} y={62} />
    </Approach>
  );
};

/** 21: arrow SOUTH: the cloud's field joins Earth's and energy streams in at the poles. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(21);
  const g = (shotLen(20) + f) / APP_LEN();
  const cloudX = -46 + 9.5 * ramp(f, 0, L, 0, 1, lin);
  const lock = ramp(f, at(21, "S33:locks") - 4, at(21, "S33:locks") + 14);
  const pour = ramp(f, at(21, "S33:pours") - 6, at(21, "S33:pours") + 12);
  const e = toScreen(appCam(g), [0, -13, 0]);
  // the arrow swings from where shot 20 left it to south
  const sp0 = (shotLen(20) * 0.2) % (Math.PI * 2);
  const swing = ramp(f, 0, 12);
  return (
    <Approach g={g} f={f} cloudX={cloudX} dir={swing < 1 ? "undecided" : "south"} spin={sp0 + (Math.PI - sp0) * swing} shake={0.25 * lock + 0.75 * pour} connect={0.45 * lock + 0.55 * pour}>
      <div style={{ position: "absolute", left: e[0], top: e[1], translate: "-50% 0", ...mono, fontSize: 28, letterSpacing: 4, color: colors.ac, opacity: 0.9 * (1 - ramp(f, 0, 12)), whiteSpace: "nowrap", textShadow: "3px 4px 0 rgba(0,0,0,0.7)" }}>EARTH'S MAGNETIC FIELD</div>
      <Cap text="WHICH WAY DOES ITS FIELD POINT?" a={-20} out={0} y={62} />
      <Cap text="SOUTH: IT CONNECTS" a={at(21, "S33:South") + 6} y={62} red />
    </Approach>
  );
};

/** 22: arrow NORTH: the cloud drapes around the field and slides past. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(22);
  const g = (shotLen(20) + shotLen(21) + f) / APP_LEN();
  const k = ramp(f, 0, L, 0, 1, lin);
  const cloudX = -46 + 16 * k;
  const dr = ramp(f, 4, at(22, "S34:slides"));
  return (
    <Approach g={g} f={f} cloudX={cloudX} dir="north" drape={dr} cloudO={1 - 0.45 * ramp(f, at(22, "S34:most"), L)} shake={0.08}>
      <Cap text="NORTH: MOST OF IT SLIDES PAST" a={at(22, "S34:North") + 3} y={62} color="#7fd3ff" />
    </Approach>
  );
};

/** 23: the strip: a question mark rides on the cloud all the way across; it only resolves at the mark near Earth. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(23);
  const u = 0.06 + (TRACK.l1 - 0.06) * ramp(f, 0, L - 14, 0, 1, lin);
  const aU = at(23, "S36:Not");
  const l1 = ramp(f, at(23, "S36:almost") - 4, at(23, "S36:almost") + 8);
  const res = ramp(f, L - 16, L - 6);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: ramp(f, 0, 8) }}>
        <Track frame={f} flash={0.12} lanes={[doneLane(0), doneLane(1), { label: LANE_LABELS[2], u, q: 1 - res }]} l1={l1} l1Label="FIRST MEASURED HERE">
          <LaneNote lane={2} p={ramp(f, at(23, "S35:measure"), at(23, "S35:measure") + 8)}>
            FIELD DIRECTION: UNKNOWN
          </LaneNote>
          <circle cx={trackX(TRACK.l1)} cy={TRACK.y[2]} r={30 + 50 * res} fill="none" stroke={SCN} strokeWidth={5} opacity={res * (1 - res) * 4} />
        </Track>
      </AbsoluteFill>
      <Cap text="UNKNOWN UNTIL IT'S ALMOST HERE" a={aU} y={150} />
    </Navy>
  );
};

/** Shots of part A (see shots/index.ts). */
export const SHOTS_A: Record<number, React.FC> = {
  1: Shot1,
  2: Shot2,
  3: Shot3,
  4: Shot4,
  5: Shot5,
  6: Shot6,
  7: Shot7,
  8: Shot8,
  9: Shot9,
  10: Shot10,
  11: Shot11,
  12: Shot12,
  13: Shot13,
  14: Shot14,
  15: Shot15,
  16: Shot16,
  17: Shot17,
  18: Shot18,
  19: Shot19,
  20: Shot20,
  21: Shot21,
  22: Shot22,
  23: Shot23,
};
