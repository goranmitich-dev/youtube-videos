import { Line as Line3 } from "@react-three/drei";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { Town, Tripod } from "../three/Ground";
import type { CameraSpec } from "../three/Ground";
import { AirStreaks, AuroraRing, Earth, FlatSat, OrbitDots, ORBS, orbPos, rng, SpaceCanvas, spinFor, Stars } from "../three/Space";
import type { V3 } from "../three/Space";
import { colors } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { AC, Cap, GeoMap, GIC, INK, mono, Navy, OK, OUT, Pin, proj, QDoc, RealBg, RealFrame, RealTag, RED, SatIcon, ScenarioClock, SunDisk, Svg, TagAt } from "./kit";
import type { MapView } from "./kit";

/*
 * Part C: shots 51–69. "The sky lights up" (51–56; 56 ends in a 2 s music-only hold on the aurora) and
 * "Satellites and GPS" (57–69). No people: the camp is empty, the yards have tripods. On screen it is
 * "49 new satellites", never a company or product name.
 */

const MONO = "IBM Plex Mono";
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

/** A caption tag at the top right (REAL shots: the gold tag owns the top left). */
const CapR: React.FC<{ a: number; text: React.ReactNode; sub?: string; red?: boolean; size?: number; out?: number; y?: number; color?: string }> = ({ y = 60, size = 40, ...r }) => <TagAt x={1850} y={y} anchor="right" size={size} {...r} />;

/** The scenario clock with a fade-out (the kit's clock has none). */
const Clock: React.FC<{ time: string; tplus: string; a?: number; o?: number }> = ({ time, tplus, a = -20, o = 1 }) =>
  o < 0.01 ? null : (
    <AbsoluteFill style={{ opacity: o }}>
      <ScenarioClock time={time} tplus={tplus} a={a} />
    </AbsoluteFill>
  );

// =====================================================================
// 51, 55, 56 · the town at 4 a.m.
// =====================================================================

/** 51 · the dark town; the first green glow in the north. */
const S51: React.FC = () => {
  const f = useCurrentFrame();
  const cam: CameraSpec = { position: [-14 + f * 0.012, 9, 52 - f * 0.02], target: [0, 8, -30], fov: 42 };
  const g = ramp(f, 10, 70);
  return (
    <AbsoluteFill>
      <Town frame={f} camera={cam} lights={0.3} glow={g} aurora={0.3 * ramp(f, 40, 88)} rise={0.1 + 0.25 * ramp(f, 40, 88)} red={0.1} />
      <Clock time="4:00 a.m." tplus="T+17:56" a={4} />
    </AbsoluteFill>
  );
};

/** The yard camera of shots 55 and 56 (g = frames since shot 55 began): a slow drift, then the tilt up into the aurora. */
const yardCam = (g: number): CameraSpec => {
  const tilt = ramp(g, beatAt(55, 0), beatAt(55, 0) + 120);
  return { position: [6 - g * 0.004, 3.2, 46 - g * 0.006], target: [0, 15 + g * 0.006 + 19 * tilt, -40], fov: 46 };
};
const Yard55: React.FC<{ g: number }> = ({ g }) => {
  const up = ramp(g, 0, 50);
  return (
    <Town frame={g + 200} camera={yardCam(g)} lights={0.7} porch={1} aurora={0.75 + 0.25 * up} red={0.55 + 0.3 * up} rise={0.8 + 0.2 * up} glow={1}>
      {/* phones on tripods in the near yards, pointed up */}
      <Tripod position={[1.5, 0, 33]} scale={1.5} />
      <Tripod position={[10.5, 0, 29]} scale={1.5} />
      <Tripod position={[-7, 0, 27]} scale={1.5} />
      <Tripod position={[17, 0, 22]} scale={1.5} />
    </Town>
  );
};

/** 55 · porch lights, tripods, the curtains overhead; beat: tilt up. */
const S55: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(55, 0);
  return (
    <AbsoluteFill>
      <Yard55 g={f} />
      <Clock time="4:00 a.m." tplus="T+17:56" a={4} o={1 - ramp(f, b - 6, b + 14)} />
      <Cap text="EVERYONE IS LOOKING UP" a={at(55, "S84:looking")} out={b} />
    </AbsoluteFill>
  );
};

/** 56 · the aurora alone (the last 2 s are music only). */
const S56: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Yard55 g={shotLen(55) + f} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 52 · the ring comes south
// =====================================================================

const NIGHT_SUN: V3 = [-0.3, 0.1, -1];

const S52: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const way = at(52, "S81:Way");
  const lat = lerp(lerp(66, 46, ramp(f, 0, way - 6)), 36, ramp(f, way, way + 34));
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={{ position: [0, 27 - f * 0.01, 21 + f * 0.012], target: [0, 2.5, 0], fov: 40 }} sun={NIGHT_SUN}>
        <Stars />
        <Earth spin={spinFor(-97) + f * 0.0004} sun={NIGHT_SUN}>
          <AuroraRing lat={lat} t={t * 2} red={0.25 + 0.6 * ramp(f, 20, way + 30)} south={false} h={1.5} o={ramp(f, 0, 8, 0.7, 1)} />
        </Earth>
      </SpaceCanvas>
      <Clock time="4:00 a.m." tplus="T+17:56" />
      <Cap text="THE NORTHERN LIGHTS COME SOUTH" a={at(52, "S80:northern")} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 53 · REAL 1859 · the miners' camp
// =====================================================================

const CAMP_RAYS = (() => {
  const r = rng(53);
  return Array.from({ length: 22 }, () => ({ x: r() * 1920, w: 40 + r() * 90, h: 380 + r() * 300, ph: r() * 6, k: 0.5 + r() * 0.5 }));
})();
const CAMP_STARS = (() => {
  const r = rng(54);
  return Array.from({ length: 60 }, () => [r() * 1920, r() * 420, 1 + r() * 1.6] as const);
})();

const Tent: React.FC<{ x: number; y: number; s?: number; warm: number; flip?: boolean }> = ({ x, y, s = 1, warm, flip }) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
    {/* side wall (receding), front triangle, the open flap (empty inside) */}
    <path d="M 0 -210 L 250 -150 L 330 0 L 130 0 Z" fill={`rgb(${Math.round(92 + 50 * warm)},${Math.round(70 + 8 * warm)},${Math.round(62 - 6 * warm)})`} />
    <path d="M 0 -210 L 130 0 L -130 0 Z" fill={`rgb(${Math.round(150 + 60 * warm)},${Math.round(122 + 6 * warm)},${Math.round(96 - 10 * warm)})`} />
    <path d="M 0 -150 L 44 0 L -44 0 Z" fill="#0a0709" />
    <path d="M 0 -150 L -44 0 L -70 0 L -18 -120 Z" fill={`rgb(${Math.round(120 + 50 * warm)},${Math.round(98 + 4 * warm)},${Math.round(78 - 8 * warm)})`} />
    <path d="M 0 -210 L 0 -232 M -150 14 L -130 0 M 150 14 L 130 0 M 350 12 L 330 0" fill="none" />
  </g>
);

const S53: React.FC = () => {
  const f = useCurrentFrame();
  const red = ramp(f, 0, at(53, "S82:dawn"), 0.55, 1);
  const lit = ramp(f, at(53, "S82:started"), at(53, "S82:started") + 26);
  const steam = ramp(f, at(53, "S82:breakfast"), at(53, "S82:breakfast") + 24);
  const fl = (k: number) => Math.sin(f / 2.3 + k) * 0.5 + Math.sin(f / 1.3 + k * 2.1) * 0.5;
  const fx = 960;
  const fy = 712;
  return (
    <AbsoluteFill style={{ background: "#07060c" }}>
      <Svg>
        <defs>
          <linearGradient id="c53sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#12060f" />
            <stop offset="0.45" stopColor="#6e1220" />
            <stop offset="0.8" stopColor="#d2402c" />
            <stop offset="1" stopColor="#f08a4a" />
          </linearGradient>
          <linearGradient id="c53ray" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#ff5a4a" stopOpacity="0" />
            <stop offset="0.35" stopColor="#ff4a3a" stopOpacity="0.55" />
            <stop offset="0.85" stopColor="#ff9a5a" stopOpacity="0.5" />
            <stop offset="1" stopColor="#ffc07a" stopOpacity="0" />
          </linearGradient>
          <radialGradient id="c53fire">
            <stop offset="0" stopColor="#ffb85a" stopOpacity="0.55" />
            <stop offset="1" stopColor="#ffb85a" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect width={1920} height={700} fill="#090a18" />
        <rect width={1920} height={700} fill="url(#c53sky)" opacity={red} />
        {CAMP_STARS.map(([x, y, r], i) => (
          <circle key={i} cx={x} cy={y} r={r} fill="#fff" opacity={(0.7 - 0.5 * red) * (0.7 + 0.3 * Math.sin(f / 9 + i))} />
        ))}
        {CAMP_RAYS.map((r, i) => (
          <rect key={i} x={r.x - r.w / 2 + 14 * Math.sin(f / 50 + r.ph)} y={620 - r.h} width={r.w} height={r.h} fill="url(#c53ray)" opacity={red * r.k * (0.45 + 0.4 * Math.sin(f / 16 + r.ph) ** 2)} />
        ))}
        {/* mountains */}
        <path d="M 0 560 L 140 430 L 250 500 L 420 330 L 560 470 L 700 380 L 860 520 L 1010 400 L 1150 300 L 1300 450 L 1450 370 L 1620 480 L 1780 390 L 1920 500 L 1920 720 L 0 720 Z" fill="#2a1420" />
        <path d="M 420 330 L 470 392 L 440 386 L 410 408 L 380 372 Z M 1150 300 L 1206 372 L 1168 362 L 1140 392 L 1100 352 Z M 1450 370 L 1490 412 L 1456 406 L 1424 400 Z" fill="#e9c9c0" opacity={0.75} />
        <path d="M 0 640 L 200 560 L 380 620 L 600 540 L 820 630 L 1100 560 L 1340 630 L 1560 550 L 1760 620 L 1920 580 L 1920 760 L 0 760 Z" fill="#170c14" />
        {/* pines */}
        {[90, 190, 300, 1640, 1740, 1840].map((x, i) => (
          <g key={x} transform={`translate(${x} ${690 + (i % 2) * 12}) scale(${1 + (i % 3) * 0.18})`} fill="#0c0810">
            <path d="M 0 -210 L 34 -130 L 16 -130 L 48 -60 L 22 -60 L 60 10 L -60 10 L -22 -60 L -48 -60 L -16 -130 L -34 -130 Z" />
            <rect x={-7} y={10} width={14} height={30} />
          </g>
        ))}
        {/* ground */}
        <path d="M 0 716 Q 960 676 1920 716 L 1920 1080 L 0 1080 Z" fill="#0e090c" />
        <ellipse cx={fx} cy={fy + 20} rx={520} ry={110} fill="url(#c53fire)" opacity={lit * (0.8 + 0.2 * fl(1))} />
        <Tent x={520} y={716} warm={0.35 * red + 0.5 * lit} />
        <Tent x={1420} y={722} s={0.92} warm={0.35 * red + 0.5 * lit} flip />
        {/* pick, shovel and a gold pan */}
        <g stroke={OUT} strokeWidth={4} strokeLinecap="round">
          <path d="M 742 724 L 790 590" stroke="#7a5a3a" strokeWidth={9} />
          <path d="M 752 606 Q 792 570 834 596" fill="none" stroke="#8a919a" strokeWidth={10} />
          <path d="M 812 728 L 842 604" stroke="#7a5a3a" strokeWidth={8} />
          <path d="M 830 608 L 858 612 L 856 566 Q 846 552 834 562 Z" fill="#8a919a" />
          <ellipse cx={1180} cy={728} rx={52} ry={14} fill="#6a6f76" />
          <ellipse cx={1180} cy={725} rx={34} ry={7} fill="#c9a03a" stroke="none" />
        </g>
        {/* the fire: logs, a tripod, the coffee pot */}
        <g stroke={OUT} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round">
          <path d={`M ${fx - 86} ${fy + 16} L ${fx} ${fy - 190} L ${fx + 86} ${fy + 16} M ${fx} ${fy - 190} L ${fx + 14} ${fy + 4}`} fill="none" stroke="#3a2a22" strokeWidth={8} />
          <path d={`M ${fx} ${fy - 186} L ${fx} ${fy - 128}`} stroke="#8a919a" strokeWidth={4} />
          {/* pot */}
          <g transform={`translate(${fx} ${fy - 84}) rotate(${1.5 * Math.sin(f / 21)})`}>
            <path d="M -8 -46 Q 0 -62 8 -46" fill="none" stroke="#8a919a" />
            <path d="M -24 -40 L 24 -40 L 32 26 L -32 26 Z" fill="#3d5a7a" />
            <path d="M -24 -40 L -40 -20 L -30 -14 L -22 -24 Z" fill="#3d5a7a" />
            <path d="M 26 -26 Q 52 -22 50 0 Q 48 16 30 14" fill="none" stroke="#3d5a7a" strokeWidth={9} />
            <path d="M -27 -46 L 27 -46" stroke="#5a7a9a" strokeWidth={8} />
            {[[-12, -10], [8, 6], [-4, 14], [14, -20]].map(([x, y], i) => (
              <circle key={i} cx={x} cy={y} r={2.5} fill="#e9f1fb" stroke="none" opacity={0.7} />
            ))}
          </g>
          <rect x={fx - 70} y={fy + 2} width={140} height={20} rx={10} fill="#3a241a" transform={`rotate(-8 ${fx} ${fy + 12})`} />
          <rect x={fx - 66} y={fy + 4} width={132} height={20} rx={10} fill="#4a2e20" transform={`rotate(9 ${fx} ${fy + 14})`} />
        </g>
        {lit > 0.01 ? (
          <g transform={`translate(${fx} ${fy + 6}) scale(${0.25 + 0.75 * lit})`}>
            <path d={`M -44 0 Q ${-54 + 6 * fl(0)} -40 ${-18 + 8 * fl(1)} ${-74 + 10 * fl(2)} Q ${-8 + 6 * fl(3)} -44 ${6 + 8 * fl(4)} ${-104 + 14 * fl(5)} Q ${30 + 6 * fl(6)} -54 ${46 + 5 * fl(7)} 0 Z`} fill="#f2812e" stroke={OUT} strokeWidth={4} strokeLinejoin="round" />
            <path d={`M -22 0 Q ${-26 + 5 * fl(2)} -26 ${-4 + 6 * fl(3)} ${-56 + 10 * fl(4)} Q ${14 + 5 * fl(5)} -28 22 0 Z`} fill="#ffd36a" />
          </g>
        ) : null}
        {steam > 0.01
          ? [0, 1, 2].map((k) => {
              const u = ((f / 40 + k / 3) % 1 + 1) % 1;
              return <path key={k} d={`M ${fx - 34 - u * 30} ${fy - 116 - u * 70} q ${-10 + 8 * Math.sin(f / 9 + k)} -16 0 -30 q 10 -14 -2 -30`} fill="none" stroke="#fbe9dc" strokeWidth={5} strokeLinecap="round" opacity={steam * 0.6 * Math.sin(u * Math.PI)} />;
            })
          : null}
      </Svg>
      <RealFrame />
      <RealTag year="1859" text="ROCKY MOUNTAINS" />
      <CapR text="THEY THOUGHT IT WAS DAWN" a={at(53, "S82:thought")} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 54 · REAL May 2024 · the Florida Keys and Mexico
// =====================================================================

const V54A: MapView = { lon: -92, lat: 27, scale: 29 };
const V54B: MapView = { lon: -92.5, lat: 26.4, scale: 31.5 };
const BAND_RAYS = (() => {
  const r = rng(540);
  return Array.from({ length: 46 }, (_, i) => ({ x: i * 42 + r() * 20, w: 10 + r() * 22, ph: r() * 6, k: 0.4 + r() * 0.6 }));
})();

const S54: React.FC = () => {
  const f = useCurrentFrame();
  const q = ramp(f, 0, shotLen(54));
  const v: MapView = { lon: lerp(V54A.lon, V54B.lon, q), lat: lerp(V54A.lat, V54B.lat, q), scale: lerp(V54A.scale, V54B.scale, q) };
  const band = ramp(f, 0, 40, 0.5, 1);
  const pF = ramp(f, at(54, "S83:Florida"), at(54, "S83:Florida") + 10);
  const pM = ramp(f, at(54, "S83:Mexico"), at(54, "S83:Mexico") + 10);
  return (
    <AbsoluteFill>
      <GeoMap view={v} night fills={{ "United States of America": "#1c2a4a", Mexico: "#22324f" }}>
        {(vw) => {
          const edge = proj(vw, -92, 29.5)[1];
          const keys = proj(vw, -81.1, 24.66);
          const mex = proj(vw, -102.5, 23.6);
          const edgeY = (x: number) => edge + 26 * Math.sin(x / 210 + f / 60) + 14 * Math.sin(x / 90 - f / 45);
          const d = `M 0 0 L 1920 0 ${Array.from({ length: 33 }, (_, i) => `L ${1920 - i * 60} ${edgeY(1920 - i * 60).toFixed(1)}`).join(" ")} Z`;
          return (
            <>
              <defs>
                <linearGradient id="c54band" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0" stopColor="#e2483b" stopOpacity="0.62" />
                  <stop offset="0.55" stopColor="#d04a6a" stopOpacity="0.4" />
                  <stop offset="0.86" stopColor="#4be38a" stopOpacity="0.5" />
                  <stop offset="1" stopColor="#4be38a" stopOpacity="0" />
                </linearGradient>
                <clipPath id="c54clip">
                  <path d={d} />
                </clipPath>
              </defs>
              <path d={d} fill="url(#c54band)" opacity={band} />
              <g clipPath="url(#c54clip)">
                {BAND_RAYS.map((r, i) => (
                  <rect key={i} x={r.x + 10 * Math.sin(f / 40 + r.ph)} y={0} width={r.w} height={edge + 40} fill="#fff" opacity={band * 0.1 * r.k * (0.3 + 0.7 * Math.sin(f / 14 + r.ph) ** 2)} />
                ))}
              </g>
              <Pin x={keys[0]} y={keys[1]} text="FLORIDA KEYS" p={pF} size={36} />
              <Pin x={mex[0]} y={mex[1]} text="MEXICO" p={pM} size={36} />
            </>
          );
        }}
      </GeoMap>
      <RealFrame />
      <RealTag year="MAY 2024" />
    </AbsoluteFill>
  );
};

// =====================================================================
// 57 · the upper atmosphere swells (explainer: no clock, no REAL tag)
// =====================================================================

const AIR_DOTS = (() => {
  const r = rng(57);
  return Array.from({ length: 150 }, () => ({ a: (r() - 0.5) * 0.62, h: r(), ph: r() * 6, s: 0.5 + r() }));
})();
const SP_STARS = (() => {
  const r = rng(58);
  return Array.from({ length: 70 }, () => [r() * 1920, r() * 520, 0.8 + r() * 1.4] as const);
})();

const S57: React.FC = () => {
  const f = useCurrentFrame();
  const CX = 960;
  const CY = 2730;
  const R0 = 2000;
  const PXMI = 1.12;
  const heat = ramp(f, at(57, "S87:heating"), at(57, "S87:heating") + 30);
  const sw = ramp(f, at(57, "S87:top"), at(57, "S87:swells") + 22);
  const topMi = lerp(140, 300, sw) + 4 * Math.sin(f / 13) * sw;
  const dense = 46;
  const topPx = topMi * PXMI;
  const pt = (a: number, h: number): [number, number] => [CX + (R0 + h) * Math.sin(a), CY - (R0 + h) * Math.cos(a)];
  const arc = (h: number, a0 = -0.5, a1 = 0.5) => {
    const [x0, y0] = pt(a0, h);
    const [x1, y1] = pt(a1, h);
    return `M ${x0.toFixed(1)} ${y0.toFixed(1)} A ${R0 + h} ${R0 + h} 0 0 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`;
  };
  const satA = -0.2 + f * 0.0022;
  const [sx, sy] = pt(satA, 250 * PXMI);
  const sxAxis = 470;
  const aAxis = Math.asin((sxAxis - CX) / R0);
  const yAxis0 = CY - R0 * Math.cos(aAxis);
  const storm = ramp(f, at(57, "S87:storm"), at(57, "S87:storm") + 14);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 30%, #101a38 0%, #05070f 75%)" }}>
      <Svg>
        {SP_STARS.map(([x, y, r], i) => (
          <circle key={i} cx={x} cy={y} r={r} fill="#dfe8ff" opacity={0.5 + 0.3 * Math.sin(f / 11 + i)} />
        ))}
        {/* the storm's energy arriving from above */}
        {storm > 0.01
          ? Array.from({ length: 13 }, (_, i) => {
              const x = 250 + i * 118;
              const u = ((f / 34 + i * 0.37) % 1 + 1) % 1;
              const y = 150 + u * (CY - Math.sqrt((R0 + topPx) ** 2 - (x - CX) ** 2) - 190);
              return <line key={i} x1={x} x2={x} y1={y} y2={y + 44} stroke={GIC} strokeWidth={5} strokeLinecap="round" opacity={storm * 0.75 * Math.sin(u * Math.PI)} />;
            })
          : null}
        {/* the thin upper atmosphere */}
        <path d={arc((dense + topPx) / 2, -0.6, 0.6)} fill="none" stroke="#63c3ff" strokeWidth={topPx - dense} opacity={0.2 - 0.06 * sw} />
        <path d={arc((dense + topPx) / 2, -0.6, 0.6)} fill="none" stroke="#ff9d6b" strokeWidth={topPx - dense} opacity={0.12 * heat * (0.8 + 0.2 * Math.sin(f / 7))} />
        <path d={arc(topPx, -0.6, 0.6)} fill="none" stroke={heat > 0.5 ? "#ffc9a0" : "#9fd8ff"} strokeWidth={4} opacity={0.8} />
        {AIR_DOTS.map((d, i) => {
          const h = dense + (topPx - dense) * d.h + 5 * Math.sin(f / 10 + d.ph) * (1 + heat);
          const [x, y] = pt(d.a + 0.004 * Math.sin(f / 25 + d.ph), h);
          return <circle key={i} cx={x} cy={y} r={2.2 * d.s} fill={heat > 0.5 && i % 3 === 0 ? "#ffc9a0" : "#bfe6ff"} opacity={0.55 * (1 - 0.6 * d.h)} />;
        })}
        {/* where the top was */}
        <path d={arc(140 * PXMI, -0.6, 0.6)} fill="none" stroke={INK} strokeWidth={3} strokeDasharray="10 12" opacity={0.6 * ramp(sw, 0.1, 0.4)} />
        {/* the dense lower air and the ground */}
        <path d={arc(dense / 2, -0.6, 0.6)} fill="none" stroke="#7fd3ff" strokeWidth={dense} opacity={0.55} />
        <circle cx={CX} cy={CY} r={R0} fill="#1d4f8f" stroke={OUT} strokeWidth={6} />
        <path d={`${arc(-2, -0.2, -0.04)} L ${pt(-0.06, -70).join(" ")} L ${pt(-0.17, -60).join(" ")} Z`} fill="#4f9a55" />
        <path d={`${arc(-2, 0.1, 0.3)} L ${pt(0.27, -80).join(" ")} L ${pt(0.14, -50).join(" ")} Z`} fill="#4f9a55" />
        {/* a satellite passing at its usual height */}
        <SatIcon x={sx} y={sy} s={0.62} rot={(satA * 180) / Math.PI} />
        {/* altitude scale */}
        <g fontFamily={MONO} fontWeight={600} fill={INK} stroke={INK}>
          <line x1={sxAxis} x2={sxAxis} y1={yAxis0} y2={yAxis0 - 330 * PXMI} strokeWidth={4} />
          {[0, 100, 200, 300].map((mi) => (
            <g key={mi}>
              <line x1={sxAxis - 16} x2={sxAxis} y1={yAxis0 - mi * PXMI} y2={yAxis0 - mi * PXMI} strokeWidth={4} />
              <text x={sxAxis - 28} y={yAxis0 - mi * PXMI + 10} textAnchor="end" fontSize={28} letterSpacing={2} stroke={OUT} strokeWidth={6} paintOrder="stroke">
                {mi === 0 ? "GROUND" : `${mi} MILES`}
              </text>
            </g>
          ))}
        </g>
        <text x={1850} y={170} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={22} fill={INK} opacity={0.45} letterSpacing={5}>
          NOT TO SCALE
        </text>
      </Svg>
      <Cap text="THE UPPER ATMOSPHERE SWELLS" a={at(57, "S87:atmosphere#2")} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 58 · more air = more drag (explainer)
// =====================================================================

const DAY_SUN: V3 = [0.5, 0.7, 0.8];
const LOW_C: V3 = [0, -27, 0];
const LOW_R = 27;
/** A big Earth close below (low orbit). */
const LowEarth: React.FC<{ spin: number; y?: number; swell?: number }> = ({ spin, y = LOW_C[1], swell = 0 }) => (
  <group position={[LOW_C[0], y, LOW_C[2]]} scale={2.2} rotation={[0.85, 0, 0]}>
    <Earth spin={spin} sun={DAY_SUN} lights={0} swell={swell} />
  </group>
);

const S58: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const air = ramp(f, at(58, "S88:suddenly"), at(58, "S88:suddenly") + 30);
  const sag = ramp(f, at(58, "S88:suddenly") + 10, shotLen(58) - 6);
  const ideal = useMemo(() => Array.from({ length: 61 }, (_, i) => (i / 60 - 0.5) * 1.3).map((a) => [LOW_R * Math.sin(a), LOW_C[1] + LOW_R * Math.cos(a), 0] as V3), []);
  const real = Array.from({ length: 31 }, (_, i) => (i / 30) * 0.65).map((a) => {
    const r = LOW_R - sag * 26 * a * a;
    return [r * Math.sin(a), LOW_C[1] + r * Math.cos(a) - 0.5 * sag, 0] as V3;
  });
  const back = Array.from({ length: 31 }, (_, i) => (i / 30) * -0.65).map((a) => [LOW_R * Math.sin(a), LOW_C[1] + LOW_R * Math.cos(a) - 0.5 * sag * Math.max(0, 1 + a * 4), 0] as V3);
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={{ position: [3.5 + f * 0.006, 3.2, 15], target: [0.6, -0.8, 0], fov: 40 }} sun={DAY_SUN} bg="radial-gradient(ellipse at 50% 30%, #0c1430 0%, #05070f 75%)">
        <Stars />
        <LowEarth spin={spinFor(-60) - f * 0.0016} swell={air} />
        <Line3 points={ideal} color="#e9f1fb" lineWidth={2} dashed dashSize={0.5} gapSize={0.4} transparent opacity={0.55} />
        <Line3 points={back} color={colors.gic} lineWidth={3.5} transparent opacity={0.9} />
        <Line3 points={real} color={sag > 0.3 ? "#ff9d6b" : colors.gic} lineWidth={3.5} transparent opacity={0.9} />
        <FlatSat position={[0, -0.5 * sag, 0]} rotation={[0.25 + 0.03 * Math.sin(t * 1.3) * air, 0.5, 0.06 * Math.sin(t * 2.1) * air]} scale={0.95} />
        <AirStreaks o={air} t={t} position={[0, -0.5 * sag, 0]} n={34} spread={2.6} />
      </SpaceCanvas>
      <Cap text="MORE AIR = MORE DRAG" a={at(58, "S88:something")} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 59–60 · REAL February 2022 · 49 new satellites, 38 lost
// =====================================================================

const STACK_EULER = new THREE.Euler(0.35, 0.5, 1.05);
const STACK_AXIS = new THREE.Vector3(0, 1, 0).applyEuler(STACK_EULER);
const STACK_EX = new THREE.Vector3(1, 0, 0).applyEuler(STACK_EULER);
const STACK_EZ = new THREE.Vector3(0, 0, 1).applyEuler(STACK_EULER);
/** 38 of the 49 are lost: i*10 mod 49 runs through every index once. */
const isLost = (i: number) => (i * 10) % 49 < 38;
const lostOrder = (i: number) => ((i * 10) % 49) / 38;

/** The 49 flat satellites; g = frames since shot 59 began. Returns how many have burned up. */
const stackState = (g: number) => {
  const L = shotLen(59);
  const spread = 0.34 * ramp(g, 20, L, 0, 1) + 0.1 * ramp(g, L, L + 60);
  const storm = ramp(g, at(59, "S89:storm"), at(59, "S89:storm") + 40);
  const s = 0.6;
  let burned = 0;
  const sats = Array.from({ length: 49 }, (_, i) => {
    const k = (i - 24) * (0.24 + 0.5 * spread) * s;
    const p = STACK_AXIS.clone().multiplyScalar(k).addScaledVector(STACK_EX, spread * Math.sin(i * 2.4) * 3.2 * s).addScaledVector(STACK_EZ, spread * Math.cos(i * 1.7) * 2.2 * s);
    let glow = 0;
    let o = 1;
    let fall = 0;
    if (isLost(i)) {
      const d = L - 8 + lostOrder(i) * 24;
      fall = ramp(g, d, d + 34, 0, 1, (x) => x * x);
      p.y -= 0.35 * storm * (0.4 + lostOrder(i)) + 7.5 * fall;
      p.x -= 2.2 * fall;
      glow = clamp01((fall - 0.12) / 0.3) * 1.6;
      o = 1 - clamp01((fall - 0.62) / 0.38);
      if (fall > 0.25) burned++;
    } else {
      const up = ramp(g, L + 4, L + 60);
      p.y += -0.15 * storm + 1.5 * up;
      p.x += 2.2 * up;
    }
    return { p: [p.x, p.y, p.z] as V3, glow, o, fall, rot: [STACK_EULER.x + spread * Math.sin(i) * 0.5, STACK_EULER.y + spread * i * 0.2, STACK_EULER.z] as V3 };
  });
  return { sats, burned, storm, s };
};

const Stack49: React.FC<{ g: number }> = ({ g }) => {
  const st = stackState(g);
  const t = g / 30;
  return (
    <SpaceCanvas camera={{ position: [2.5 + g * 0.004, 2.2, 17.5], target: [0.4, -0.6, 0], fov: 40 }} sun={DAY_SUN} bg="radial-gradient(ellipse at 50% 30%, #0c1430 0%, #05070f 75%)">
      <Stars />
      <LowEarth spin={spinFor(-80) - g * 0.0012} y={-27.5} swell={st.storm} />
      {st.sats.map((q, i) =>
        q.o > 0.03 ? (
          <group key={i}>
            <FlatSat position={q.p} rotation={q.rot} scale={st.s * q.o} wing={0} glow={q.glow} />
            {q.glow > 0.05 ? <Line3 points={[q.p, [q.p[0] + 0.5 * q.glow, q.p[1] + 1.1 * q.glow, q.p[2]]]} color="#ffb060" lineWidth={3} transparent opacity={Math.min(1, q.glow) * q.o} depthWrite={false} /> : null}
          </group>
        ) : null,
      )}
      <AirStreaks o={0.7 * st.storm} t={t} position={[0, -1, 0]} n={30} spread={4.5} len={1.8} />
    </SpaceCanvas>
  );
};

const S59: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Stack49 g={f} />
      <RealFrame />
      <RealTag year="FEBRUARY 2022" />
      <CapR text="49 NEW SATELLITES" a={at(59, "S89:forty-nine")} />
    </AbsoluteFill>
  );
};

const S60: React.FC = () => {
  const f = useCurrentFrame();
  const g = shotLen(59) + f;
  const n = stackState(g).burned;
  const p = ramp(f, 2, 12);
  return (
    <AbsoluteFill>
      <Stack49 g={g} />
      <RealFrame a={-20} />
      <RealTag year="FEBRUARY 2022" a={-20} />
      <div style={{ position: "absolute", right: 70, top: 60, opacity: p, background: "rgba(0,0,0,0.82)", border: `2px solid ${RED}`, padding: "10px 28px", display: "flex", alignItems: "baseline", gap: 18, whiteSpace: "nowrap" }}>
        <span style={{ ...mono, fontSize: 84, color: "#ff8a7a", letterSpacing: 2, minWidth: 104, textAlign: "right", display: "inline-block" }}>{n}</span>
        <span style={{ ...mono, fontSize: 44, color: INK, letterSpacing: 3 }}>OF 49 LOST</span>
      </div>
    </AbsoluteFill>
  );
};

// =====================================================================
// 61 · REAL · the storm scale: minor, the lowest step
// =====================================================================

const STEPS = [
  { name: "MINOR", c: "#3ccf6e" },
  { name: "MODERATE", c: "#d9c53a" },
  { name: "STRONG", c: "#f2a531" },
  { name: "SEVERE", c: "#e2683b" },
  { name: "EXTREME", c: "#c0392b" },
];

const S61: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(61, 0);
  const minor = at(61, "S91:minor");
  const hi = ramp(f, minor, minor + 10);
  const blink = f > b ? 0.5 + 0.5 * Math.cos(((f - b) / 22) * Math.PI * 2) : 1;
  const X0 = 440;
  const W = 212;
  const BASE = 668;
  const top = (i: number) => 548 - i * 72;
  const ptr = ramp(f, at(61, "S91:storm"), at(61, "S91:storm") + 10);
  const bob = 5 * Math.sin(f / 9);
  return (
    <RealBg>
      <Svg>
        <text x={X0} y={214} fontFamily={MONO} fontWeight={600} fontSize={34} fill={INK} letterSpacing={5} opacity={ramp(f, 2, 12) * 0.9}>
          GEOMAGNETIC STORM SCALE · 5 STEPS
        </text>
        {STEPS.map((s, i) => {
          const p = ramp(f, 2 + i * 3, 12 + i * 3);
          const dim = i === 0 ? 1 : 1 - 0.55 * hi;
          return (
            <g key={i} opacity={p * dim} transform={`translate(0 ${(1 - p) * 30})`}>
              <rect x={X0 + i * W} y={top(i)} width={W} height={BASE - top(i)} fill={s.c} stroke={OUT} strokeWidth={5} opacity={i === 0 ? 0.55 + 0.45 * blink : 1} />
              {i === 0 && hi > 0.01 ? <rect x={X0 - 7} y={top(0) - 7} width={W + 14} height={BASE - top(0) + 14} fill="none" stroke="#fff" strokeWidth={6} opacity={hi * (0.4 + 0.6 * blink)} /> : null}
              <text x={X0 + i * W + W / 2} y={top(i) + 50} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={32} fill={OUT} letterSpacing={2}>
                {s.name}
              </text>
              <text x={X0 + i * W + W / 2} y={BASE - 18} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={44} fill={OUT} opacity={0.55}>
                {i + 1}
              </text>
            </g>
          );
        })}
        {/* the pointer */}
        <g opacity={ptr} transform={`translate(0 ${bob - (1 - ptr) * 30})`}>
          <text x={X0 + W / 2} y={top(0) - 86} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} fill={colors.real} letterSpacing={2} stroke={OUT} strokeWidth={6} paintOrder="stroke">
            THE 2022 STORM
          </text>
          <path d={`M ${X0 + W / 2 - 26} ${top(0) - 68} L ${X0 + W / 2 + 26} ${top(0) - 68} L ${X0 + W / 2} ${top(0) - 22} Z`} fill={colors.real} stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
        </g>
        {/* the beat: the lowest step */}
        <g opacity={ramp(f, b, b + 10)}>
          <path d={`M ${X0 + W / 2} ${BASE + 12} L ${X0 + W / 2} ${BASE + 46} L ${X0 + W + 30} ${BASE + 46}`} fill="none" stroke={INK} strokeWidth={4} />
          <text x={X0 + W + 44} y={BASE + 58} fontFamily={MONO} fontWeight={600} fontSize={38} fill="#fff" letterSpacing={4}>
            THE LOWEST STEP
          </text>
        </g>
      </Svg>
      <RealFrame a={-20} />
      <RealTag year="FEBRUARY 2022" a={-20} />
      <CapR text="STORM RATING: MINOR" a={minor} />
    </RealBg>
  );
};

// =====================================================================
// 62, 63, 65 · the crowd in low orbit
// =====================================================================

const MAY_SUN: V3 = [0.9, 0.35, 0.45];
const orbitCam = (g: number) => {
  const a = -0.1 + g * 0.0006;
  return { position: [34 * Math.sin(a), 13, 34 * Math.cos(a)] as V3, target: [0, 1.2, 0] as V3, fov: 40 };
};

const Crowd: React.FC<{ g: number; sun: V3; climb?: number; puff?: number; safe?: number; lost?: number; lat: number; red?: number; children?: React.ReactNode }> = ({ g, sun, climb = 0, puff = 0, safe = 0, lost = 0, lat, red = 0.5, children }) => {
  const t = g / 30;
  return (
    <SpaceCanvas camera={orbitCam(g)} sun={sun}>
      <Stars />
      <Earth spin={spinFor(-95) + g * 0.0005} sun={sun}>
        <AuroraRing lat={lat} t={t * 2} red={red} o={0.8} />
      </Earth>
      <OrbitDots t={t * 0.8} climb={climb} puff={puff} safe={safe} lost={lost} size={3.4 + 1.4 * puff} />
      {children}
    </SpaceCanvas>
  );
};

const S62: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Crowd g={f} sun={MAY_SUN} lat={48} />
      <RealFrame />
      <RealTag year="MAY 2024" />
    </AbsoluteFill>
  );
};

const S63: React.FC = () => {
  const f = useCurrentFrame();
  const fired = at(63, "S94:fired");
  const b = beatAt(63, 0);
  // the thruster puff flickers on, then settles while they climb
  const puff = ramp(f, fired, fired + 14) * (1 - 0.45 * ramp(f, fired + 60, fired + 130)) * (0.85 + 0.15 * Math.sin(f / 3));
  const climb = ramp(f, fired + 8, at(63, "S94:up") + 30);
  const n = Math.round(ramp(f, fired + 4, b + 6, 0, 5000, (x) => x) / 10) * 10;
  const cp = ramp(f, fired, fired + 10);
  return (
    <AbsoluteFill>
      <Crowd g={shotLen(62) + f} sun={MAY_SUN} lat={48} climb={climb} puff={puff} />
      <RealFrame a={-20} />
      <RealTag year="MAY 2024" a={-20} />
      <CapR
        a={at(63, "S94:half")}
        size={34}
        text={
          <>
            NEARLY HALF OF ALL ACTIVE
            <br />
            LOW-ORBIT SATELLITES <span style={{ opacity: ramp(f, fired, fired + 8) }}>MANEUVERED</span>
          </>
        }
      />
      <div style={{ position: "absolute", right: 70, top: 196, opacity: cp, background: "rgba(0,0,0,0.82)", border: "2px solid rgba(255,255,255,0.3)", padding: "8px 26px 10px", textAlign: "right", whiteSpace: "nowrap" }}>
        <div style={{ ...mono, fontSize: 24, letterSpacing: 4, color: INK, opacity: 0.85 }}>ORBIT-RAISING BURNS</div>
        <div style={{ ...mono, fontSize: 76, letterSpacing: 2, color: "#ffd27a", lineHeight: 1.05 }}>
          {f >= b + 6 ? "~" : ""}
          {n.toLocaleString("en-US")}
        </div>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 4, color: "#fff", opacity: ramp(f, b, b + 8) }}>THOUSANDS IN ONE DAY</div>
      </div>
    </AbsoluteFill>
  );
};

const LOST_ORBS = [ORBS[31], ORBS[407], ORBS[1203]];
const S65: React.FC = () => {
  const f = useCurrentFrame();
  const g = 900 + f;
  const t = (g / 30) * 0.8;
  const safeAt = at(65, "S98:safe");
  const b = beatAt(65, 0);
  const safe = ramp(f, safeAt - 10, safeAt + 20);
  const lost = ramp(f, b, b + 30);
  return (
    <AbsoluteFill>
      <Crowd g={g} sun={NIGHT_SUN} lat={40} red={0.85} safe={safe} lost={lost}>
        {LOST_ORBS.map((o, i) => {
          // a highlighted satellite with its trail; at the beat the trail stops being drawn and fades
          const tEnd = Math.min(t, ((900 + b + 6 + i * 7) / 30) * 0.8);
          const o2 = { ...o, r: 12.2 + i * 0.5 };
          const pts = Array.from({ length: 40 }, (_, k) => orbPos(o2, tEnd - k * 0.32));
          const fade = 1 - ramp(f, b + 10 + i * 7, b + 34 + i * 7);
          return fade > 0.02 ? (
            <group key={i}>
              <Line3 points={pts} color="#bfe0ff" lineWidth={2.4} transparent opacity={0.85 * fade} depthWrite={false} />
              <mesh position={pts[0]}>
                <sphereGeometry args={[0.14, 10, 8]} />
                <meshBasicMaterial color={f > b + i * 7 ? "#ff6b4a" : "#ffffff"} transparent opacity={fade} />
              </mesh>
            </group>
          ) : null;
        })}
      </Crowd>
      <Clock time="4:20 a.m." tplus="T+18:16" a={4} />
      <Cap text="WORSE THAN BOTH" a={at(65, "S97:worse")} />
      <TagAt x={1850} y={210} anchor="right" size={36} color="#f2a531" text="SAFE MODE" a={safeAt} />
      <TagAt x={1850} y={300} anchor="right" size={36} red text="SOME ARE LOST" a={b} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 64 · REAL May 2024 · tracking a moving crowd
// =====================================================================

const TRACKS = (() => {
  const r = rng(64);
  return Array.from({ length: 11 }, (_, i) => ({ rx: 250 + i * 34 + r() * 10, ry: 70 + i * 13 + r() * 8, rot: -24 + r() * 10 + (i % 2) * 34, u: r() * Math.PI * 2, w: 0.5 + r() * 0.8, ph: r() * 6 }));
})();

const S64: React.FC = () => {
  const f = useCurrentFrame();
  const sm = ramp(f, at(64, "S96:track"), at(64, "S96:tracking") + 20);
  const CX = 960;
  const CY = 440;
  return (
    <RealBg>
      <Svg>
        <defs>
          <clipPath id="c64clip">
            <rect x={300} y={168} width={1320} height={566} rx={10} />
          </clipPath>
        </defs>
        <rect x={286} y={154} width={1348} height={594} rx={16} fill="#1b2233" stroke={OUT} strokeWidth={6} />
        <rect x={300} y={168} width={1320} height={566} rx={10} fill="#050b16" stroke="#3d4a6b" strokeWidth={4} />
        <g clipPath="url(#c64clip)">
          {Array.from({ length: 21 }, (_, i) => (
            <line key={`v${i}`} x1={300 + i * 66} x2={300 + i * 66} y1={168} y2={734} stroke="rgba(99,195,255,0.08)" strokeWidth={2} />
          ))}
          {Array.from({ length: 9 }, (_, i) => (
            <line key={`h${i}`} x1={300} x2={1620} y1={168 + i * 66} y2={168 + i * 66} stroke="rgba(99,195,255,0.08)" strokeWidth={2} />
          ))}
          <text x={326} y={212} fontFamily={MONO} fontWeight={600} fontSize={24} fill={AC} letterSpacing={4} opacity={0.8}>
            ORBIT TRACKING
          </text>
          <circle cx={CX} cy={CY} r={92} fill="#173f73" stroke="#63c3ff" strokeWidth={4} />
          <path d={`M ${CX - 50} ${CY - 40} q 30 -24 56 -6 q 8 30 -20 44 q -30 2 -36 -38 Z M ${CX + 6} ${CY + 20} q 30 -10 40 18 q -14 30 -34 16 Z`} fill="#2f7a4a" />
          {TRACKS.map((k, i) => {
            const wob = sm * (10 * Math.sin(f / 7 + k.ph) + 7 * Math.sin(f / 4.3 + k.ph * 2));
            const rot = k.rot + sm * 5 * Math.sin(f / 11 + k.ph);
            const a = k.u + (f / 30) * k.w;
            // where the catalog expects it (box) and where it is (dot)
            const lag = sm * (0.5 + 0.5 * Math.sin(k.ph * 3)) * 0.5;
            const bx = k.rx * Math.cos(a);
            const by = k.ry * Math.sin(a);
            const dx = (k.rx + wob) * Math.cos(a + lag);
            const dy = (k.ry + wob * 0.5) * Math.sin(a + lag);
            const behind = (y: number) => y < 0 && Math.hypot(bx, by) < 60;
            return (
              <g key={i} transform={`translate(${CX} ${CY}) rotate(${rot})`}>
                <ellipse rx={k.rx + wob} ry={k.ry + wob * 0.5} fill="none" stroke="#63c3ff" strokeWidth={lerp(2.5, 20, sm)} opacity={lerp(0.75, 0.13, sm)} />
                <ellipse rx={k.rx + wob * 0.4} ry={k.ry + wob * 0.2} fill="none" stroke="#63c3ff" strokeWidth={2} opacity={0.5 * sm} strokeDasharray="3 9" />
                {behind(by) ? null : (
                  <>
                    <rect x={bx - 13} y={by - 13} width={26} height={26} fill="none" stroke={sm > 0.5 ? "#f2a531" : OK} strokeWidth={3} />
                    <circle cx={dx} cy={dy} r={6} fill="#fff" />
                  </>
                )}
              </g>
            );
          })}
        </g>
      </Svg>
      <RealFrame a={-20} />
      <RealTag year="MAY 2024" a={-20} />
      <CapR text="TRACKING A MOVING CROWD" a={at(64, "S96:tracking")} />
    </RealBg>
  );
};

// =====================================================================
// 66 · positions get fuzzy (scenario)
// =====================================================================

const V66: MapView = { lon: -97, lat: 37.5, scale: 30 };

const S66: React.FC = () => {
  const f = useCurrentFrame();
  const fz = ramp(f, at(66, "S100:fuzzy") - 6, at(66, "S100:fuzzy") + 18);
  const mine = ramp(f, at(66, "S101:yours") - 12, at(66, "S101:yours") + 22);
  const v: MapView = { ...V66, scale: V66.scale + f * 0.012 };
  return (
    <AbsoluteFill>
      <GeoMap view={v} night fills={{ "United States of America": "#1c2a4a" }}>
        {(vw) => {
          const [x, y] = proj(vw, -98.5, 39.2);
          const jx = mine * (16 * Math.sin(f / 5) + 9 * Math.sin(f / 2.7));
          const jy = mine * (12 * Math.cos(f / 6) + 7 * Math.sin(f / 3.1));
          const R = lerp(26, 210, mine) + 8 * mine * Math.sin(f / 6);
          return (
            <>
              <defs>
                <filter id="c66blur" x="-50%" y="-50%" width="200%" height="200%">
                  <feGaussianBlur stdDeviation={0.1 + 9 * mine} />
                </filter>
                <filter id="c66sat" x="-80%" y="-80%" width="260%" height="260%">
                  <feGaussianBlur stdDeviation={0.1 + 7 * fz} />
                </filter>
              </defs>
              {/* the navigation satellites overhead, and their signals */}
              {[720, 1110, 1500].map((sx, i) => {
                const wx = fz * 12 * Math.sin(f / 6 + i * 2);
                return (
                  <g key={sx}>
                    <line x1={sx} y1={250} x2={x + jx} y2={y + jy} stroke={AC} strokeWidth={3} strokeDasharray="6 12" strokeDashoffset={-f * 2} opacity={0.5} />
                    {fz > 0.01 ? (
                      <g filter="url(#c66sat)" opacity={fz * 0.8}>
                        <SatIcon x={sx + wx} y={220 + i * 8} s={1.1} />
                      </g>
                    ) : null}
                    <SatIcon x={sx} y={220 + i * 8} s={1.1} p={1 - 0.55 * fz} />
                    <circle cx={sx} cy={220 + i * 8} r={lerp(46, 84, fz) + 4 * Math.sin(f / 5 + i)} fill="none" stroke={fz > 0.5 ? "#f2a531" : AC} strokeWidth={3} strokeDasharray="5 8" opacity={0.3 + 0.6 * fz} />
                  </g>
                );
              })}
              {/* the fix on the map */}
              <circle cx={x} cy={y} r={R} fill="rgba(99,195,255,0.2)" stroke="#63c3ff" strokeWidth={4} filter="url(#c66blur)" />
              <circle cx={x + jx} cy={y + jy} r={15} fill="#2f8fff" stroke="#fff" strokeWidth={5} filter="url(#c66blur)" opacity={1 - 0.35 * mine} />
            </>
          );
        }}
      </GeoMap>
      <Clock time="4:20 a.m." tplus="T+18:16" />
      <Cap text="POSITIONS GET FUZZY" a={at(66, "S100:fuzzy")} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 67 · GPS crosses the same disturbed air (explainer)
// =====================================================================

const cutPoly = (pts: [number, number][], p: number) => {
  const segs = pts.slice(1).map((b, i) => Math.hypot(b[0] - pts[i][0], b[1] - pts[i][1]));
  let left = segs.reduce((a, b) => a + b, 0) * clamp01(p);
  const out: [number, number][] = [pts[0]];
  for (let i = 0; i < segs.length && left > 0; i++) {
    const k = Math.min(1, left / segs[i]);
    out.push([lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k)]);
    left -= segs[i];
  }
  return out.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(1)} ${y.toFixed(1)}`).join(" ");
};

const S67: React.FC = () => {
  const f = useCurrentFrame();
  const SAT: [number, number] = [470, 250];
  const RX: [number, number] = [1330, 706];
  const L0 = 400;
  const L1 = 520;
  const cross = at(67, "S102:cross");
  const p = ramp(f, 6, at(67, "S102:air") + 4, 0, 1, (x) => x);
  const layer = ramp(f, cross - 16, cross + 6);
  const wave = (y0: number, amp: number, ph: number) => `M 0 ${y0} ${Array.from({ length: 49 }, (_, i) => `L ${i * 40} ${(y0 + amp * Math.sin(i * 0.55 + f / 9 + ph) + amp * 0.5 * Math.sin(i * 1.3 - f / 6 + ph)).toFixed(1)}`).join(" ")}`;
  const hit = ramp(f, at(67, "S102:air"), at(67, "S102:air") + 12);
  return (
    <Navy>
      <Svg>
        {/* the disturbed layer */}
        <g opacity={layer}>
          <rect x={0} y={L0} width={1920} height={L1 - L0} fill="rgba(140,110,255,0.16)" />
          {[0, 1, 2, 3, 4].map((k) => (
            <path key={k} d={wave(L0 + (k * (L1 - L0)) / 4, 13, k * 1.7)} fill="none" stroke={k === 0 || k === 4 ? "#b9a8ff" : "#8f7cf0"} strokeWidth={k === 0 || k === 4 ? 5 : 3} opacity={k === 0 || k === 4 ? 0.9 : 0.5} />
          ))}
          <text x={110} y={L0 - 26} fontFamily={MONO} fontWeight={600} fontSize={28} fill="#cfc4ff" letterSpacing={4}>
            DISTURBED AIR
          </text>
        </g>
        {/* ground */}
        <line x1={0} x2={1920} y1={740} y2={740} stroke="#7b705c" strokeWidth={5} />
        <rect x={0} y={742} width={1920} height={340} fill="#221d18" />
        {/* the rays */}
        {[-2, -1, 0, 1, 2].map((k) => {
          const inX = lerp(SAT[0], RX[0], (L0 - SAT[1]) / (RX[1] - SAT[1])) + k * 34;
          const w = (n: number) => 34 * Math.sin(f / 6 + k * 2.1 + n * 1.9) + 16 * Math.sin(f / 3.4 + k + n);
          const m1: [number, number] = [inX + 30 + w(1), L0 + 40];
          const m2: [number, number] = [inX + 70 + w(2) * 1.2, L0 + 80];
          const outX = lerp(SAT[0], RX[0], (L1 - SAT[1]) / (RX[1] - SAT[1])) + k * 60 + w(3) * 1.3;
          const end: [number, number] = [RX[0] + k * 125 + w(4) * 1.6, 736];
          const pts: [number, number][] = [[SAT[0] + 20, SAT[1] + 26], [inX, L0], m1, m2, [outX, L1], end];
          const d = cutPoly(pts, p);
          const dClean = cutPoly(pts.slice(0, 2), p / 0.3);
          return (
            <g key={k} fill="none" strokeLinecap="round" strokeLinejoin="round">
              <path d={d} stroke="#ffb46b" strokeWidth={4} strokeDasharray="14 12" strokeDashoffset={-f * 3} opacity={0.9} />
              <path d={dClean} stroke="#fff" strokeWidth={5} strokeDasharray="14 12" strokeDashoffset={-f * 3} />
            </g>
          );
        })}
        <SatIcon x={SAT[0]} y={SAT[1]} s={1.5} rot={-20} />
        {/* the receiver: a small antenna on a tripod */}
        <g stroke={OUT} strokeWidth={4} strokeLinejoin="round" strokeLinecap="round">
          <path d={`M ${RX[0]} ${RX[1] - 30} L ${RX[0] - 26} 740 M ${RX[0]} ${RX[1] - 30} L ${RX[0] + 26} 740 M ${RX[0]} ${RX[1] - 30} L ${RX[0] + 4} 740`} stroke="#9fb0c8" strokeWidth={6} fill="none" />
          <path d={`M ${RX[0] - 34} ${RX[1] - 34} Q ${RX[0]} ${RX[1] - 78} ${RX[0] + 34} ${RX[1] - 34} Z`} fill="#e6e9ee" />
          <rect x={RX[0] - 38} y={RX[1] - 36} width={76} height={10} rx={4} fill="#9aa3ad" />
        </g>
        <ellipse cx={RX[0]} cy={740} rx={lerp(20, 250, hit) + 10 * Math.sin(f / 5) * hit} ry={lerp(4, 26, hit)} fill="rgba(242,165,49,0.22)" stroke="#f2a531" strokeWidth={4} strokeDasharray="8 8" opacity={hit} />
      </Svg>
      <Cap text="GPS CROSSES THE SAME DISTURBED AIR" a={cross} size={40} />
    </Navy>
  );
};

// =====================================================================
// 68–69 · REAL May 2024 · the dealer notice and the crooked rows
// =====================================================================

const SOIL = "#3f2c1e";
const PLANT = "#79c45e";
/** A tractor from above, facing +X, centered on its rear axle. */
const TractorTop: React.FC<{ x: number; y: number; rot?: number; s?: number }> = ({ x, y, rot = 0, s = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} stroke={OUT} strokeWidth={3} strokeLinejoin="round">
    <rect x={-58} y={-7} width={30} height={14} fill="#59616c" />
    <rect x={-66} y={-20} width={12} height={40} rx={3} fill="#8a919a" />
    <rect x={-18} y={-34} width={34} height={16} rx={5} fill="#16181d" />
    <rect x={-18} y={18} width={34} height={16} rx={5} fill="#16181d" />
    <rect x={50} y={-25} width={20} height={10} rx={3} fill="#16181d" />
    <rect x={50} y={15} width={20} height={10} rx={3} fill="#16181d" />
    <rect x={-24} y={-17} width={98} height={34} rx={6} fill="#3f9a4a" />
    <rect x={-20} y={-19} width={38} height={38} rx={5} fill="#9fb8d0" />
    <rect x={-12} y={-12} width={22} height={24} rx={3} fill="#dfe8ef" stroke="none" opacity={0.6} />
    <circle cx={-1} cy={0} r={4.5} fill="#fff" />
    <rect x={60} y={-5} width={8} height={10} fill="#3a3f46" stroke="none" />
  </g>
);

const S68: React.FC = () => {
  const f = useCurrentFrame();
  const card = ramp(f, at(68, "S103:dealers") - 8, at(68, "S103:dealers") + 6);
  const q = at(68, "S103:extremely");
  const tx = 420 + f * 2.1;
  return (
    <RealBg>
      <Svg opacity={1 - 0.62 * card}>
        <rect x={150} y={250} width={1620} height={420} rx={8} fill={SOIL} stroke={OUT} strokeWidth={6} />
        {Array.from({ length: 7 }, (_, i) => {
          const y = 292 + i * 56;
          return (
            <g key={i}>
              <line x1={170} x2={1750} y1={y + 18} y2={y + 18} stroke="#33241a" strokeWidth={6} />
              {i <= 3 ? <line x1={176} x2={i === 3 ? tx - 70 : 1744} y1={y} y2={y} stroke={PLANT} strokeWidth={9} strokeDasharray="3 19" strokeLinecap="round" /> : null}
            </g>
          );
        })}
        <line x1={tx} x2={1744} y1={460} y2={460} stroke={GIC} strokeWidth={3} strokeDasharray="12 10" opacity={0.8} />
        <TractorTop x={tx} y={460} s={1.25} />
      </Svg>
      <TagAt x={960} y={170} anchor="center" size={38} text="PLANTING SEASON" a={at(68, "S103:planting")} out={at(68, "S103:dealers") - 8} />
      <QDoc
        p={card}
        y={452}
        w={1240}
        size={84}
        title="Notice to customers"
        sub="FARM EQUIPMENT DEALER · MAY 2024"
        quote={<span style={{ opacity: ramp(f, q - 2, q + 8) }}>“extremely compromised”</span>}
        hi={ramp(f, q + 10, at(68, "S103:compromised") + 16)}
        source="DEALER NOTICE ON TRACTOR GPS GUIDANCE, MAY 2024 · VIA 404 MEDIA"
      />
      <RealFrame />
      <RealTag year="MAY 2024" />
    </RealBg>
  );
};

const S69: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(69, 0);
  const q = ramp(f, b, b + 56);
  const ROW = 470;
  const tx = lerp(640, 1560, f / shotLen(69));
  const wy = (x: number) => ROW + clamp01((x - 330) / 330) * 38 * (0.7 * Math.sin(x / 78) + 0.3 * Math.sin(x / 31 + 1));
  const z = lerp(2.3, 1, q);
  const fx = lerp(tx - 60, 960, q);
  const fy = lerp(ROW, 540, q);
  const ax = 960;
  const ay = lerp(440, 540, q);
  const row = Array.from({ length: Math.max(2, Math.ceil((tx - 60 + 40) / 10)) }, (_, i) => -40 + i * 10)
    .filter((x) => x <= tx - 58)
    .map((x, i) => `${i ? "L" : "M"}${x} ${wy(x).toFixed(1)}`)
    .join(" ");
  const slope = (wy(tx + 6) - wy(tx - 6)) / 12;
  const sun = ramp(f, at(69, "S105:Sun") - 4, at(69, "S105:Sun") + 10);
  return (
    <AbsoluteFill style={{ background: SOIL }}>
      <Svg>
        <g transform={`translate(${ax} ${ay}) scale(${z}) translate(${-fx} ${-fy})`}>
          <rect x={-800} y={-600} width={3600} height={2400} fill={SOIL} />
          {Array.from({ length: 31 }, (_, i) => {
            const y = ROW - 15 * 60 + i * 60;
            return (
              <g key={i}>
                <line x1={-800} x2={2800} y1={y + 30} y2={y + 30} stroke="#33241a" strokeWidth={7} />
                {y === ROW ? null : <line x1={-800} x2={2800} y1={y} y2={y} stroke={PLANT} strokeWidth={9} strokeDasharray="3 19" strokeLinecap="round" opacity={0.95} />}
              </g>
            );
          })}
          {/* where the guidance line says the row should be, and where it went */}
          <line x1={-800} x2={2800} y1={ROW} y2={ROW} stroke={GIC} strokeWidth={3} strokeDasharray="12 10" opacity={0.75} />
          <path d={row} fill="none" stroke={PLANT} strokeWidth={9} strokeDasharray="3 19" strokeLinecap="round" />
          <path d={row} fill="none" stroke="#e2483b" strokeWidth={3.5} opacity={0.7 * q} />
          <TractorTop x={tx} y={wy(tx)} rot={(Math.atan(slope) * 180) / Math.PI} s={1.05} />
        </g>
        <SunDisk x={1700} y={250} s={1.15} p={sun} />
      </Svg>
      <RealFrame a={-20} />
      <RealTag year="MAY 2024" a={-20} />
      <CapR text="SOME ROWS WENT IN CROOKED" a={at(69, "S104:crooked")} />
    </AbsoluteFill>
  );
};

/** Shots of part C (see shots/index.ts). */
export const SHOTS_C: Record<number, React.FC> = {
  51: S51,
  52: S52,
  53: S53,
  54: S54,
  55: S55,
  56: S56,
  57: S57,
  58: S58,
  59: S59,
  60: S60,
  61: S61,
  62: S62,
  63: S63,
  64: S64,
  65: S65,
  66: S66,
  67: S67,
  68: S68,
  69: S69,
};
